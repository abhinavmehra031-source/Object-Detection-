import os
import json
import csv
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import StreamingHttpResponse, HttpResponse, FileResponse, JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from collections import Counter

from .models import Detection, DetectionEvent
from .yolo_utils import detect_image, detect_video, live_feed_frames, AVAILABLE_MODELS

COCO_CLASSES = [
    'person','bicycle','car','motorcycle','airplane','bus','train','truck','boat',
    'traffic light','fire hydrant','stop sign','parking meter','bench','bird','cat',
    'dog','horse','sheep','cow','elephant','bear','zebra','giraffe','backpack',
    'umbrella','handbag','tie','suitcase','frisbee','skis','snowboard','sports ball',
    'kite','baseball bat','baseball glove','skateboard','surfboard','tennis racket',
    'bottle','wine glass','cup','fork','knife','spoon','bowl','banana','apple',
    'sandwich','orange','broccoli','carrot','hot dog','pizza','donut','cake','chair',
    'couch','potted plant','bed','dining table','toilet','tv','laptop','mouse',
    'remote','keyboard','cell phone','microwave','oven','toaster','sink',
    'refrigerator','book','clock','vase','scissors','teddy bear','hair drier','toothbrush'
]


@login_required
def upload_file(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        model_name = request.POST.get('model', 'yolov8m')
        conf = float(request.POST.get('conf', 0.4))
        selected_classes = request.POST.getlist('classes')
        class_filter = selected_classes if selected_classes else None

        detection = Detection.objects.create(
            user=request.user,
            file=uploaded_file,
            model_used=model_name,
            conf_threshold=conf,
            source_type='upload'
        )

        input_path = detection.file.path
        results_dir = os.path.join(settings.MEDIA_ROOT, 'results')
        os.makedirs(results_dir, exist_ok=True)

        import uuid
        ext = os.path.splitext(uploaded_file.name)[1]
        output_filename = f"{uuid.uuid4().hex}{ext}"
        output_path = os.path.join(results_dir, output_filename)

        file_name = uploaded_file.name.lower()
        is_video = file_name.endswith(('.mp4', '.avi', '.mov', '.mkv'))
        is_image = file_name.endswith(('.jpg', '.jpeg', '.png'))

        try:
            if is_image:
                labels, counts, events = detect_image(input_path, output_path, model_name, conf, class_filter)
            elif is_video:
                labels, counts, events = detect_video(input_path, output_path, model_name, conf, class_filter)
            else:
                return render(request, 'upload.html', {
                    'error': 'Unsupported file format!',
                    'models': AVAILABLE_MODELS,
                    'coco_classes': COCO_CLASSES,
                })
        except Exception as e:
            return render(request, 'upload.html', {
                'error': f'Error during processing: {str(e)}',
                'models': AVAILABLE_MODELS,
                'coco_classes': COCO_CLASSES,
            })

        detection.result_file = 'results/' + output_filename
        detection.labels = ','.join(labels)
        detection.save()

        # Save per-object events
        DetectionEvent.objects.bulk_create([
            DetectionEvent(detection=detection, **ev) for ev in events
        ])

        return render(request, 'result.html', {
            'file': detection,
            'is_video': is_video,
            'labels': labels,
            'counts': counts,
            'events': events,
        })

    return render(request, 'upload.html', {
        'models': AVAILABLE_MODELS,
        'coco_classes': COCO_CLASSES,
    })


@login_required
def live_page(request):
    return render(request, 'live.html', {
        'models': AVAILABLE_MODELS,
    })


@login_required
def live_feed(request):
    model_name = request.GET.get('model', 'yolov8m')
    conf = float(request.GET.get('conf', 0.4))
    source = request.GET.get('source', '0')
    return StreamingHttpResponse(
        live_feed_frames(model_name=model_name, conf=conf, source=source),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


@login_required
def delete_detection(request, pk):
    detection = get_object_or_404(Detection, pk=pk, user=request.user)
    detection.file.delete(save=False)
    detection.result_file.delete(save=False)
    detection.delete()
    return redirect('history')


@login_required
def download_result(request, pk):
    detection = get_object_or_404(Detection, pk=pk, user=request.user)
    file_path = detection.result_file.path
    return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=os.path.basename(file_path))


@login_required
def download_json(request, pk):
    detection = get_object_or_404(Detection, pk=pk, user=request.user)
    events = list(detection.events.values('class_name', 'confidence', 'x1', 'y1', 'x2', 'y2', 'frame_number'))
    data = {
        'detection_id': detection.pk,
        'uploaded_at': detection.uploaded_at.isoformat(),
        'model_used': detection.model_used,
        'conf_threshold': detection.conf_threshold,
        'labels': detection.get_labels_list(),
        'events': events,
    }
    response = HttpResponse(json.dumps(data, indent=2), content_type='application/json')
    response['Content-Disposition'] = f'attachment; filename="detection_{pk}.json"'
    return response


@login_required
def dashboard(request):
    detections = Detection.objects.filter(user=request.user)
    all_labels = []
    confidences = []
    daily_counts = {}

    for d in detections:
        date_str = d.uploaded_at.strftime('%Y-%m-%d')
        daily_counts[date_str] = daily_counts.get(date_str, 0) + 1
        for ev in d.events.all():
            all_labels.append(ev.class_name)
            confidences.append(ev.confidence)

    counts = Counter(all_labels).most_common(10)
    avg_conf = round(sum(confidences) / len(confidences) * 100, 1) if confidences else 0
    unique_classes = len(set(all_labels))

    # Pie chart: top 8 classes
    pie_counts = Counter(all_labels).most_common(8)

    # Time series: last 14 days
    sorted_days = sorted(daily_counts.items())[-14:]

    return render(request, 'dashboard.html', {
        'chart_labels': json.dumps([c[0] for c in counts]),
        'chart_data': json.dumps([c[1] for c in counts]),
        'pie_labels': json.dumps([c[0] for c in pie_counts]),
        'pie_data': json.dumps([c[1] for c in pie_counts]),
        'time_labels': json.dumps([d[0] for d in sorted_days]),
        'time_data': json.dumps([d[1] for d in sorted_days]),
        'total_detections': detections.count(),
        'total_objects': len(all_labels),
        'unique_classes': unique_classes,
        'avg_conf': avg_conf,
    })


@login_required
def export_csv(request):
    detections = Detection.objects.filter(user=request.user).order_by('-uploaded_at')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="detections.csv"'
    writer = csv.writer(response)
    writer.writerow(['Date', 'File', 'Model', 'Conf Threshold', 'Labels'])
    for d in detections:
        writer.writerow([
            d.uploaded_at.strftime('%Y-%m-%d %H:%M'),
            d.file.name,
            d.model_used,
            d.conf_threshold,
            d.labels
        ])
    return response


@login_required
def history(request):
    query = request.GET.get('q', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    detections = Detection.objects.filter(user=request.user).order_by('-uploaded_at')
    if query:
        detections = detections.filter(labels__icontains=query)
    if date_from:
        detections = detections.filter(uploaded_at__date__gte=date_from)
    if date_to:
        detections = detections.filter(uploaded_at__date__lte=date_to)

    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(detections, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'history.html', {
        'detections': page_obj,
        'query': query,
        'date_from': date_from,
        'date_to': date_to,
        'page_obj': page_obj,
    })


# ── REST API ──────────────────────────────────────────────────────────────────

@csrf_exempt
def api_detect(request):
    """POST /api/detect/ — upload image, get JSON detections back."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    file = request.FILES.get('file')
    if not file:
        return JsonResponse({'error': 'No file provided'}, status=400)

    model_name = request.POST.get('model', 'yolov8m')
    conf = float(request.POST.get('conf', 0.4))

    import uuid, tempfile
    ext = os.path.splitext(file.name)[1]
    tmp_in = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4().hex}{ext}")
    tmp_out = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4().hex}{ext}")

    with open(tmp_in, 'wb') as f:
        for chunk in file.chunks():
            f.write(chunk)

    try:
        labels, counts, events = detect_image(tmp_in, tmp_out, model_name, conf)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
    finally:
        for p in [tmp_in, tmp_out]:
            if os.path.exists(p):
                os.remove(p)

    return JsonResponse({'labels': labels, 'counts': counts, 'detections': events})


def api_models(request):
    return JsonResponse({'models': list(AVAILABLE_MODELS.keys())})


def api_health(request):
    return JsonResponse({'status': 'ok'})

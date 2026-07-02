from ultralytics import YOLO
import cv2
import os
import subprocess
import imageio_ffmpeg
import time

AVAILABLE_MODELS = {
    'yolov8n': 'yolov8n.pt',
    'yolov8m': 'yolov8m.pt',
}

_model_cache = {}


def get_model(model_name='yolov8m'):
    if model_name not in _model_cache:
        pt_file = AVAILABLE_MODELS.get(model_name, 'yolov8m.pt')
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(base_dir, pt_file)
        _model_cache[model_name] = YOLO(model_path)
    return _model_cache[model_name]


def detect_image(input_path, output_path, model_name='yolov8m', conf=0.4, class_filter=None):
    model = get_model(model_name)
    results = model(input_path, conf=conf)
    labels, counts, events = [], {}, []

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            confidence = float(box.conf[0])
            name = model.names[cls]
            if class_filter and name not in class_filter:
                continue
            labels.append(f"{name} ({confidence:.2f})")
            counts[name] = counts.get(name, 0) + 1
            x1, y1, x2, y2 = [float(v) for v in box.xyxy[0]]
            events.append({'class_name': name, 'confidence': confidence,
                           'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2, 'frame_number': 0})
        r.save(filename=output_path)

    return labels, counts, events


def detect_video(input_path, output_path, model_name='yolov8m', conf=0.4, class_filter=None):
    model = get_model(model_name)
    cap = cv2.VideoCapture(input_path)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25

    tmp_path = output_path + '_tmp.mp4'
    out = cv2.VideoWriter(tmp_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))

    counts, seen_labels, events, frame_num = {}, set(), [], 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        result = model(frame, conf=conf, verbose=False)[0]
        for box in result.boxes:
            cls = int(box.cls[0])
            name = model.names[cls]
            if class_filter and name not in class_filter:
                continue
            confidence = float(box.conf[0])
            seen_labels.add(name)
            counts[name] = counts.get(name, 0) + 1
            x1, y1, x2, y2 = [float(v) for v in box.xyxy[0]]
            events.append({'class_name': name, 'confidence': confidence,
                           'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2, 'frame_number': frame_num})
        out.write(result.plot())
        frame_num += 1

    cap.release()
    out.release()

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [ffmpeg_exe, '-y', '-i', tmp_path, '-vcodec', 'libx264', '-crf', '23', '-preset', 'fast', output_path],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    os.remove(tmp_path)

    labels = [f"{name} (seen in video)" for name in seen_labels]
    return labels, {name: 1 for name in seen_labels}, events


def live_feed_frames(model_name='yolov8m', conf=0.4, source=0):
    # source=0 for webcam, or RTSP/HTTP URL string
    try:
        src = int(source)
    except (ValueError, TypeError):
        src = str(source).strip()

    cap = cv2.VideoCapture(src)
    if isinstance(src, str) and src.startswith('http'):
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    else:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    model = get_model(model_name)
    last_annotated = None
    frame_count = 0
    SKIP_FRAMES = 2
    fps_start = time.time()
    fps_display = 0.0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % (SKIP_FRAMES + 1) == 0:
                elapsed = time.time() - fps_start
                fps_display = round((SKIP_FRAMES + 1) / elapsed, 1) if elapsed > 0 else 0
                fps_start = time.time()

                small = cv2.resize(frame, (320, 240))
                result = model(small, conf=conf, verbose=False)[0]
                annotated = result.plot(img=cv2.resize(small, (frame.shape[1], frame.shape[0])))

                # FPS overlay
                cv2.putText(annotated, f"FPS: {fps_display}", (10, 25),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                # Object count overlay
                obj_count = len(result.boxes)
                cv2.putText(annotated, f"Objects: {obj_count}", (10, 55),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2)

                # Model name overlay
                cv2.putText(annotated, f"Model: {model_name}", (10, 85),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

                last_annotated = annotated

            frame_count += 1
            output = last_annotated if last_annotated is not None else frame
            _, jpeg = cv2.imencode('.jpg', output, [cv2.IMWRITE_JPEG_QUALITY, 70])
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
    finally:
        cap.release()

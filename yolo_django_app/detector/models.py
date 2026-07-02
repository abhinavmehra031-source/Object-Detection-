from django.db import models
from django.contrib.auth.models import User


class Detection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='uploads/')
    result_file = models.FileField(upload_to='results/', null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    labels = models.TextField(blank=True, default='')
    model_used = models.CharField(max_length=50, default='yolov8m')
    conf_threshold = models.FloatField(default=0.4)
    source_type = models.CharField(max_length=20, default='upload')  # upload, ipcam

    def get_labels_list(self):
        return [l.strip() for l in self.labels.split(',') if l.strip()]

    def __str__(self):
        return f"Detection #{self.pk} by {self.user.username}"


class DetectionEvent(models.Model):
    detection = models.ForeignKey(Detection, on_delete=models.CASCADE, related_name='events')
    class_name = models.CharField(max_length=100)
    confidence = models.FloatField()
    x1 = models.FloatField()
    y1 = models.FloatField()
    x2 = models.FloatField()
    y2 = models.FloatField()
    frame_number = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.class_name} ({self.confidence:.2f})"

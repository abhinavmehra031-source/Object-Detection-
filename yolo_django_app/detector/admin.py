from django.contrib import admin
from .models import Detection, DetectionEvent


class DetectionEventInline(admin.TabularInline):
    model = DetectionEvent
    extra = 0
    readonly_fields = ('class_name', 'confidence', 'x1', 'y1', 'x2', 'y2', 'frame_number')


@admin.register(Detection)
class DetectionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'model_used', 'conf_threshold', 'source_type', 'uploaded_at')
    list_filter = ('model_used', 'source_type', 'user')
    search_fields = ('labels', 'user__username')
    inlines = [DetectionEventInline]


@admin.register(DetectionEvent)
class DetectionEventAdmin(admin.ModelAdmin):
    list_display = ('id', 'detection', 'class_name', 'confidence', 'frame_number')
    list_filter = ('class_name',)
    search_fields = ('class_name',)

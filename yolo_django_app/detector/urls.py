from django.urls import path
from .views import (
    upload_file, history, live_page, live_feed,
    delete_detection, download_result, download_json,
    dashboard, export_csv,
    api_detect, api_models, api_health,
)

urlpatterns = [
    path('', upload_file, name='upload'),
    path('history/', history, name='history'),
    path('live/', live_page, name='live_feed'),
    path('live/stream/', live_feed, name='live_stream'),
    path('delete/<int:pk>/', delete_detection, name='delete_detection'),
    path('download/<int:pk>/', download_result, name='download_result'),
    path('download/json/<int:pk>/', download_json, name='download_json'),
    path('dashboard/', dashboard, name='dashboard'),
    path('export/csv/', export_csv, name='export_csv'),
    # REST API
    path('api/detect/', api_detect, name='api_detect'),
    path('api/models/', api_models, name='api_models'),
    path('api/health/', api_health, name='api_health'),
]

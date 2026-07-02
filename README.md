# Object Detection using YOLO + Django

A full-stack web application for real-time and file-based object detection using YOLOv8 and Django.

## Features

- Upload images/videos for object detection
- Live webcam detection stream
- Object counts and confidence scores
- Side-by-side original vs detected image view
- Detection history with search and filter
- Export detection history as CSV
- Download annotated results
- Detection dashboard with charts
- User authentication (register/login)

## Tech Stack

- **Backend:** Django 4.2, YOLOv8 (Ultralytics)
- **CV:** OpenCV, imageio-ffmpeg (H.264 re-encoding)
- **Frontend:** Bootstrap 5, Chart.js
- **Model:** YOLOv8m (medium)

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/abhin031/object-detection-using-yolo.git
cd object-detection-using-yolo/yolo_django_app

# 2. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py migrate

# 5. Create superuser (optional)
python manage.py createsuperuser

# 6. Start server
python manage.py runserver
```

Visit `http://127.0.0.1:8000`

## Notes

- YOLOv8m model (`yolov8m.pt`) will auto-download on first run (~50MB)
- For live detection, a webcam must be connected
- Videos are re-encoded to H.264 for browser compatibility

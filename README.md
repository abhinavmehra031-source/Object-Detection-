# Object Detection using YOLOv8 + Django

A full-stack computer-vision web application for real-time and file-based object detection using YOLOv8 and Django.

## 🌐 Live Demo

**[View Live Project](https://object-detection-using-yolo-9xhw.onrender.com)**

## ✨ Features

- 🖼️ Upload images for object detection
- 🎬 Upload videos for detection
- 🎥 Live webcam detection stream
- 📊 Object counts and confidence scores
- 🔍 Side-by-side original/detected results
- 🕘 Detection history with search and filters
- 📁 Export detection history as CSV
- ⬇️ Download annotated results
- 📈 Detection dashboard with charts
- 🔐 User registration and login

## 🛠️ Tech Stack

- **Backend:** Django 4.2, Python
- **Object Detection:** YOLOv8 / Ultralytics
- **Computer Vision:** OpenCV
- **Video Processing:** imageio-ffmpeg
- **Frontend:** Bootstrap 5
- **Charts:** Chart.js
- **Model:** YOLOv8m

## 🚀 Run Locally

```bash
git clone https://github.com/abhinavmehra031-source/Object-Detection-.git
cd Object-Detection-/yolo_django_app

python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000`.

## 🧠 Model

The application uses **YOLOv8m** for object detection. The model is downloaded automatically by Ultralytics when required.

For live detection, connect a webcam and grant the browser/application camera access where applicable.

## 🔮 Future Improvements

- GPU acceleration and optimized inference
- More custom-trained detection classes
- REST API for external clients
- Docker deployment
- Advanced analytics and reporting

## 👨‍💻 Author

**Abhinav Mehra** — B.Tech Computer Science & Engineering

GitHub: https://github.com/abhinavmehra031-source

LinkedIn: https://www.linkedin.com/in/abhinav-mehra-203046362/

---

⭐ If you find this project useful, consider giving it a star.
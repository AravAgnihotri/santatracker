# 🎅 Capture Santa - Web App 🎄

Arav & Sanya's Santa Tracking System - Web Interface

## Installation

1. Install required packages:
```bash
python3 -m pip install -r requirements.txt
```

## Running the Web App

1. Start the Flask server:
```bash
python3 app.py
```

2. Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

## Features

- 🎥 **Live Camera Feed**: Access your webcam through the browser
- 🔴 **Motion Detection**: Automatically detects motion and highlights it with red boxes
- 📹 **Auto-Recording**: Records video when motion is detected, saves automatically
- 📚 **Evidence Library**: View all recorded videos with details
- 🎬 **Video Player**: Playback recorded evidence with Christmas-themed player

## How to Use

1. Click "Start Camera" to begin
2. Allow camera permissions when prompted
3. The system will automatically detect motion
4. When motion is detected, recording starts automatically
5. Videos are saved after motion stops (5 second buffer)
6. View recordings in the Library tab

## Browser Compatibility

Works best in:
- Google Chrome
- Microsoft Edge
- Firefox
- Safari

Requires browser support for:
- getUserMedia API (camera access)
- MediaRecorder API (video recording)
- Canvas API (frame processing)


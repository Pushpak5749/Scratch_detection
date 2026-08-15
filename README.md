# Scratch and Dent Detection System

This repository contains an AI-powered system that uses OpenCV to detect scratches and dents in real-time. It includes both a standalone Python script and a fully functional Flask web application.

## Features
- Real-time scratch detection using Canny Edge Detection
- Real-time dent detection using Adaptive Thresholding
- Connects directly to mobile phone cameras via IP Webcam
- Premium web interface with glassmorphism UI

## How to Run the Web Application
1. Install requirements:
   ```bash
   pip install -r webapp/requirements.txt
   ```
2. Start the server:
   ```bash
   cd webapp
   python app.py
   ```
3. Open `http://localhost:5000` in your browser.

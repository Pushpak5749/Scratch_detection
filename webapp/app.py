from flask import Flask, render_template, Response, request, jsonify
import cv2
import numpy as np
import time

app = Flask(__name__)

# Global variable to hold the video capture object
camera = None

def detect_scratches_and_dents(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY_INV, 11, 2)
    combined = cv2.bitwise_or(edges, thresh)
    
    kernel = np.ones((3,3), np.uint8)
    combined = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel)
    
    contours, _ = cv2.findContours(combined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if 100 < area < 5000:
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = float(w) / h if h != 0 else 0
            
            if aspect_ratio > 3 or aspect_ratio < 0.33:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                cv2.putText(frame, "Scratch", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            else:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 165, 255), 2)
                cv2.putText(frame, "Dent", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 2)
    return frame

def gen_frames():
    global camera
    while camera is not None and camera.isOpened():
        success, frame = camera.read()
        if not success:
            break
        else:
            frame = cv2.resize(frame, (640, 480))
            frame = detect_scratches_and_dents(frame)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        # Tiny sleep to prevent high CPU usage if stream is super fast
        time.sleep(0.01)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/connect', methods=['POST'])
def connect():
    global camera
    data = request.json
    ip_url = data.get('url', '')
    
    if camera is not None:
        camera.release()
        
    if not ip_url.startswith("http://"):
        ip_url = "http://" + ip_url
    if not ip_url.endswith("/video"):
        ip_url = f"{ip_url}/video"
        
    camera = cv2.VideoCapture(ip_url)
    if camera.isOpened():
        return jsonify({"status": "success", "message": "Connected to camera"})
    else:
        camera = None
        return jsonify({"status": "error", "message": "Failed to connect to camera"}), 400

@app.route('/disconnect', methods=['POST'])
def disconnect():
    global camera
    if camera is not None:
        camera.release()
        camera = None
    return jsonify({"status": "success", "message": "Disconnected"})

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

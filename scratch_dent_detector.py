import cv2
import numpy as np

def detect_scratches_and_dents(frame):
    """
    Basic computer vision approach to detect scratches and dents using edge detection
    and thresholding. For production use, a trained Deep Learning model (like YOLO)
    is highly recommended instead.
    """
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # 1. Edge detection for scratches
    # Adjust these thresholds based on lighting and camera quality
    edges = cv2.Canny(blurred, 50, 150)
    
    # 2. Adaptive thresholding for dents
    # Dents often appear as darker or lighter patches due to shading
    thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY_INV, 11, 2)
    
    # Combine edges and thresholded image
    combined = cv2.bitwise_or(edges, thresh)
    
    # Clean up the combined mask
    kernel = np.ones((3,3), np.uint8)
    combined = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel)
    
    # Find contours
    contours, _ = cv2.findContours(combined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for cnt in contours:
        area = cv2.contourArea(cnt)
        # Filter out very small (noise) or very large contours
        if 100 < area < 5000:
            x, y, w, h = cv2.boundingRect(cnt)
            
            # Simple heuristic: if it's long and thin, it might be a scratch
            aspect_ratio = float(w) / h if h != 0 else 0
            
            if aspect_ratio > 3 or aspect_ratio < 0.33:
                # Likely a scratch
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                cv2.putText(frame, "Scratch", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            else:
                # Likely a dent or other defect
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 165, 255), 2)
                cv2.putText(frame, "Dent", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 2)

    return frame, combined

def main():
    print("==================================================")
    print("      Scratch and Dent Detection System           ")
    print("==================================================")
    print("Instructions:")
    print("1. Ensure your phone and PC are on the same Wi-Fi network.")
    print("2. Open 'IP Webcam' app on your phone and start the server.")
    print("3. Note the IP address shown at the bottom of the screen (e.g., 192.168.1.5:8080).")
    print("")
    
    ip_address = input("Enter the IP address and port (e.g., 192.168.1.5:8080): ").strip()
    
    # IP Webcam usually serves video at the /video endpoint
    if not ip_address.startswith("http://"):
        ip_address = "http://" + ip_address
        
    if not ip_address.endswith("/video"):
        video_url = f"{ip_address}/video"
    else:
        video_url = ip_address
    
    print(f"\nConnecting to camera at: {video_url}")
    cap = cv2.VideoCapture(video_url)
    
    if not cap.isOpened():
        print("Error: Could not connect to the camera.")
        print("Please check the IP address, port, and network connection.")
        return

    print("Connected successfully! Press 'q' in the video window to quit.")
    
    # Explicitly create windows to ensure they show up
    cv2.namedWindow("Detection Window", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Analysis Mask (Edges & Shadows)", cv2.WINDOW_NORMAL)
    
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame. The video stream might not be in a format OpenCV expects.")
            break
            
        frame_count += 1
        if frame_count == 1:
            print("Successfully received the first frame! The video window should open now.")
            print("If you don't see the window, check your taskbar for a new Python icon.")
        elif frame_count % 30 == 0:
            print(f"Stream active: Processed {frame_count} frames...")
            
        # Resize frame for faster processing and better display
        frame = cv2.resize(frame, (640, 480))
        
        # Process the frame for detection
        processed_frame, detection_mask = detect_scratches_and_dents(frame.copy())
        
        # Display the results
        cv2.imshow("Detection Window", processed_frame)
        cv2.imshow("Analysis Mask (Edges & Shadows)", detection_mask)
        
        # Press 'q' to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Exiting...")
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

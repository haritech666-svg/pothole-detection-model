import cv2
import torch
import csv
import time
import requests
from ultralytics import YOLO

# 1. SETUP: Hardware & File Paths
# Updated Lines 9 & 10
MOBILE_CAMERA_URL = "http://10.110.90.8:8080/video"
GPS_API_URL = "https://10.110.90.8:8080/sensors.json"
MODEL_PATH = 'best.onnx'

# 2. INITIALIZE: CSV Report
# This creates the 'database' for your municipal dashboard
with open('road_damage_report.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['ID', 'Latitude', 'Longitude', 'Area_Pixels', 'Severity', 'Timestamp'])

# 3. LOAD MODEL
model = YOLO(MODEL_PATH, task='segment')
detected_pothole_ids = set()

def get_live_gps():
    """Fetches real-time coordinates from the smartphone sensor"""
    try:
        response = requests.get(GPS_API_URL, timeout=0.5)
        data = response.json()
        # Navigate the IP Webcam JSON structure for GPS
        lat = data['gps']['data'][0][1][0]
        lon = data['gps']['data'][0][1][1]
        return lat, lon
    except:
        return 10.6385, 78.7495 # Fallback to SRM Trichy coordinates

# 4. START LIVE INFERENCE
results = model.track(source=MOBILE_CAMERA_URL, stream=True, tracker="botsort.yaml", persist=True, conf=0.40)

for result in results:
    if result.masks is not None and result.boxes.id is not None:
        ids = result.boxes.id.cpu().numpy().astype(int)
        masks = result.masks.data
        
        
        for i, track_id in enumerate(ids):
            if track_id not in detected_pothole_ids:
                detected_pothole_ids.add(track_id)
                
                # A. Severity Logic
                pixel_area = torch.sum(masks[i]).item()
                severity = "High" if pixel_area > 8000 else "Low"
                
                # B. Location Fusion
                lat, lon = get_live_gps()
                timestamp = time.ctime()
                
                # C. Log to CSV
                with open('road_damage_report.csv', mode='a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow([track_id, lat, lon, f"{pixel_area:.0f}", severity, timestamp])
                
                print(f"NEW HAZARD LOGGED: ID {track_id} | Loc: {lat}, {lon} | Sev: {severity}")

print(f"Processing complete. {len(detected_pothole_ids)} unique hazards saved to road_damage_report.csv")
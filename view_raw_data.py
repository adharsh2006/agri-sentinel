import requests
import time
import os

API_URL = "http://127.0.0.1:9000/check_trigger"

print("Fetching Live Telemetry from Backend...")
print("If you see numbers here, the Hardware is ONLINE.")
print("-" * 50)

while True:
    try:
        resp = requests.get(API_URL).json()
        status = resp.get('system_status', 'Unknown')
        data = resp.get('telemetry')
        
        if data:
            print(f"[{status}] PPM: {data['ppm']:.1f} | Temp: {data['temp']:.1f}C | Score: {data.get('anomaly_score', 'N/A')}")
        else:
            print(f"[{status}] Waiting for data...")
            
        time.sleep(1)
    except Exception as e:
        print(f"FAILED TO CONNECT TO BACKEND: {e}")
        print("Make sure 'main.py' is running and Port 9000 is open!")
        time.sleep(2)

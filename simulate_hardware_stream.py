import requests
import time
import random

API_URL = "http://localhost:8000/telemetry"

print(f"Starting Hardware Simulation Stream to {API_URL}...")
print("Press Ctrl+C to stop.")

try:
    while True:
        # Generate random "live" data
        ppm = random.uniform(400, 420)
        temp = random.uniform(25, 28)
        hum = random.uniform(50, 60)
        
        payload = {
            "node_id": "sim_node_01",
            "ppm": ppm,
            "temp": temp,
            "hum": hum
        }
        
        try:
            resp = requests.post(API_URL, json=payload, timeout=2)
            print(f"SENT: {payload} | STATUS: {resp.status_code}")
        except Exception as e:
            print(f"ERROR: {e}")
            
        time.sleep(2.0) # Send every 2 seconds matching Arduino

except KeyboardInterrupt:
    print("\nSimulation Stopped.")

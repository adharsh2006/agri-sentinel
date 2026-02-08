import serial
import serial.tools.list_ports
import requests
import time
import json

# CONFIGURATION
API_URL = "http://localhost:9000/telemetry"
BAUD_RATE = 115200

def find_esp32():
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        # Common descriptions for ESP32 drivers
        if "Silicon Labs" in p.description or "CH340" in p.description or "USB" in p.description:
            return p.device
    return None

def main():
    print("--- AGRIV-SENTINEL USB BRIDGE ---")
    
    # Auto-detect Port
    port = find_esp32()
    if not port:
        print("❌ No ESP32 found! Please check connection.")
        # Fallback to manual input if needed
        port = input("Enter COM Port manually (e.g., COM3): ")
    
    print(f"✅ Connecting to {port} @ {BAUD_RATE}...")
    
    try:
        ser = serial.Serial(port, BAUD_RATE, timeout=1)
        time.sleep(2) # Allow connection to stabilize
        print("bridge is active! forward data to server...")
        
        while True:
            if ser.in_waiting > 0:
                try:
                    line = ser.readline().decode('utf-8').strip()
                    
                    # Filter for JSON lines only
                    if line.startswith('{') and line.endswith('}'):
                        print(f"Received: {line}")
                        
                        # Forward to Backend
                        try:
                            # Verify JSON validity
                            json_data = json.loads(line)
                             
                            response = requests.post(API_URL, json=json_data)
                            if response.status_code == 200:
                                print(f"   -> Sent to Backend (200 OK)")
                            else:
                                print(f"   -> Backend Error: {response.status_code}")
                        except json.JSONDecodeError:
                            print("   -> Invalid JSON (Skipped)")
                        except requests.exceptions.ConnectionError:
                            print("   -> Backend Offline! (Is main.py running?)")
                            
                    else:
                        # Print debug info from Arduino
                        if line: print(f"[ESP32]: {line}")
                        
                except Exception as e:
                    print(f"Error reading line: {e}")
                    
            time.sleep(0.01)
            
    except serial.SerialException as e:
        print(f"❌ Serial Error: {e}")
        print("Is the Serial Monitor open? CLOSE IT! Only one app can use the USB at a time.")

if __name__ == "__main__":
    main()

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn
import anomaly
import inference
import gemini_integration
import telegram_bot
import logging
import logging
import base64
import os
import sys

# Standard logging to console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("Backend Static Init...")

app = FastAPI(title="Sentinel Node Backend")

# Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow ALL origins to fix frontend connection
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data Models
# Data Models matching Arduino JSON
class TelemetryData(BaseModel):
    node_id: str
    ppm: float
    hum: float
    temp: float

class DiagnosisRequest(BaseModel):
    image_base64: str 

from datetime import datetime, timedelta

# Global State
ALERT_TRIGGERED = False
ANOMALY_SECTOR = "Sector 4"
# Store latest reading for Dashboard display
LATEST_READING = {"ppm": 0, "temp": 0, "hum": 0, "anomaly_score": 0.0}
LAST_HEARTBEAT = datetime.now() - timedelta(minutes=1) # Assume offline at start

@app.on_event("startup")
async def startup_event():
    # Force train real model now
    anomaly.train_initial_model() 
    inference.load_model() 
    
    # Initialize Gemini
    gemini_integration.configure_gemini()
    print("Gemini Configured.") 

# NEW: Reset Endpoint
@app.post("/reset")
def reset_system():
    global ALERT_TRIGGERED, LATEST_READING
    ALERT_TRIGGERED = False
    # Reset to baseline
    LATEST_READING = {"ppm": 0, "temp": 0, "hum": 0, "anomaly_score": 0.0}
    print("--------------------------------")
    print("SYSTEM RESET BY USER - STATE CLEARED")
    print("--------------------------------")
    return {"status": "Reset"} 

@app.get("/")
def read_root():
    return {"status": "Sentinel Node Online"}

@app.post("/telemetry")
async def receive_telemetry(data: TelemetryData):
    global ALERT_TRIGGERED, LATEST_READING, LAST_HEARTBEAT
    
    # 1. Update Hardware Heartbeat
    LAST_HEARTBEAT = datetime.now()
    
    # 2. Real-Time Anomaly Scoring
    # Feed [PPM, Hum, Temp] into Isolation Forest
    is_anomaly, score = anomaly.check_anomaly([data.ppm, data.hum, data.temp])
    
    # Update global state for Dashboard
    LATEST_READING = {
        "ppm": data.ppm,
        "temp": data.temp,
        "hum": data.hum,
        "anomaly_score": round(score, 3)
    }
    
    # 3. Trigger Logic
    if is_anomaly:
        if not ALERT_TRIGGERED:
            ALERT_TRIGGERED = True
            print(f"ALARM: Anomaly detected! Score: {score:.3f} (PPM: {data.ppm})")
    
    return {"status": "Logged", "alert": ALERT_TRIGGERED, "score": score}

@app.get("/check_trigger")
async def check_trigger():
    """Endpoint for frontend polling"""
    global LAST_HEARTBEAT
    
    time_diff = (datetime.now() - LAST_HEARTBEAT).total_seconds()
    status = "Online"
    
    # Hardware Handshake Logic
    if time_diff > 30:
        status = "Hardware Offline"
        # Reset values to prompt UI
        current_telemetry = None 
    else:
        current_telemetry = LATEST_READING
        
    return {
        "triggered": ALERT_TRIGGERED, 
        "sector": ANOMALY_SECTOR,
        "telemetry": current_telemetry,
        "system_status": status
    }

@app.post("/diagnosis")
async def diagnosis(request: DiagnosisRequest):
    # Perform inference
    try:
        # Decode Base64 image
        try:
            # Handle data:image/jpeg;base64, prefix if present
            img_str = request.image_base64
            if "," in img_str:
                img_str = img_str.split(",")[1]
            
            img_data = base64.b64decode(img_str)
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid Base64 image")

        # Save to temp file
        temp_filename = "temp_capture.jpg"
        with open(temp_filename, "wb") as f:
            f.write(img_data)
            
        result = inference.predict(temp_filename)
        
        # Cleanup
        # os.remove(temp_filename) # Optional: keep for debug
        
        # Hybrid Logic Level 3: Confirmation
        result['explanation'] = "Standard diagnosis complete."
        
        print(f"DEBUG: Diagnosis Result: {result['label']} | Confidence: {result['confidence']:.2f}")

        # GEMINI & TELEGRAM INTEGRATION
        # Trigger if:
        # 1. Disease is detected (Not Healthy)
        # 2. OR Anomaly Score is high (ALERT_TRIGGERED is True) - even if plant looks healthy
        
        should_trigger = (result['label'] != 'Healthy' and result['label'] != 'Unknown') or ALERT_TRIGGERED
        
        print(f"DEBUG: Label={result['label']}, Alert={ALERT_TRIGGERED} -> Trigger={should_trigger}")

        if should_trigger:
             print(f"HIGH PRIORITY ALERT: {result['label']} detected via Field Mode! Triggering Expert Analysis...")
             
             # 1. Get contextual sensor data
             sensor_ctx = LATEST_READING
             
             # 2. Ask Gemini for a "Prescription" (FAIL-SAFE)
             gemini_report = "AI Analysis Unavailable (Quota/Net Error)."
             try:
                 print("Asking Gemini for detailed report...")
                 gemini_report = gemini_integration.analyze_crop_health(temp_filename, sensor_ctx, result['label'])
                 print("Gemini Report Received.")
             except Exception as ai_error:
                 print(f"Gemini Failed: {ai_error}")
                 gemini_report = f"AI Error: {str(ai_error)[:100]}..."

             # Attach to response so Frontend can show it
             result['expert_analysis'] = gemini_report
             
             # 3. Send to Telegram (ALWAYS)
             try:
                 print("Sending Telegram Alert...")
                 telegram_bot.send_telegram_alert(temp_filename, f"🚨 SENTINEL ALERT 🚨\n\nDetected: {result['label']}\nConfidence: {result['confidence']:.2f}\n\n📊 Sensors:\nVOC: {sensor_ctx['ppm']} PPM\nTemp: {sensor_ctx['temp']} C\n\n📝 Expert Report:\n{gemini_report}")
             except Exception as tg_error:
                 print(f"Telegram Failed: {tg_error}")
        
        return result
    except Exception as e:
        print(f"Error in diagnosis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9000)

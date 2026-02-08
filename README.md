# Agri-Sentinel AI: Bio-Hybrid Early Warning System

## 🌍 Overview
Agri-Sentinel AI is a cutting-edge **Bio-Hybrid Early Warning System** designed to protect crops from diseases and environmental anomalies. By combining **real-time hardware telemetry** (ESP32 sensors) with **AI-powered visual diagnosis** (Gemini/TensorFlow), the system provides a holistic health assessment of agricultural fields.

It functions as a **"Digital Immune System"** for plants, detecting invisible chemical stress signals (VOCs) before visible symptoms appear, and confirming issues with computer vision.

## 🚀 Key Features
*   **Real-Time Telemetry:** Live monitoring of Volatile Organic Compounds (VOC/Gas), Temperature, and Humidity via ESP32.
*   **Anomaly Detection:** Isolation Forest algorithm running on the edge/backend to detect statistical deviations in sensor data (e.g., stress spikes).
*   **Visual Diagnosis:** Field Mode camera interface to capture and analyze plant leaves using AI.
*   **Hybrid Intelligence:** Combines sensor data + visual data for a confirmed diagnosis with high confidence.
*   **Expert Analysis:** Integration with **Google Gemini** to generate detailed treatment plans and prescriptions based on multi-modal data.
*   **Instant Alerts:** Automated **Telegram Notifications** sent to farmers with images, sensor context, and treatment advice.
*   **USB Tethering Mode:** Robust data connection via USB Serial Bridge for environments with unstable WiFi.

## 🛠️ Tech Stack
*   **Hardware:** ESP32 (Microcontroller), DHT11 (Temp/Hum), MQ-7 (Gas/VOC).
*   **Backend:** Python, FastAPI, Uvicorn, Scikit-Learn (Isolation Forest).
*   **Frontend:** HTML5, CSS3 (Cyber-Agri Theme), JavaScript (Chart.js integration).
*   **AI/ML:** TensorFlow Lite (Edge Model), Google Gemini API (Cloud Expert), Isolation Forest (Anomaly Detection).
*   **IoT Bridge:** Python Serial Bridge (USB) & WiFi HTTP Client.

## 📦 Installation

### 1. Hardware Setup
1.  Connect DHT11 Data to GPIO 4.
2.  Connect MQ-7 A0 to GPIO 34.
3.  Upload `firmware/sentinel_node.ino` to your ESP32.

### 2. Software Setup
Prerequisites: Python 3.9+, Node.js (Optional for dev).

```bash
# Clone the repository
git clone <repository-url>
cd agro-sentinel

# Install Dependencies
pip install fastapi uvicorn scikit-learn numpy pyserial requests google-generativeai

# Configure Secrets
# Update backend/gemini_integration.py with your Gemini API Key
# Update backend/telegram_bot.py with your Bot Token and Chat ID
```

## ⚡ Usage

### 1. Start the System
You need to run the backend and the frontend server.

**Option A: All-in-One (Recommended)**
Open two terminal windows:

Terminal 1 (Backend):
```bash
python backend/main.py
# Server starts on http://localhost:9000
```

Terminal 2 (Frontend):
```bash
python -m http.server 8080 --directory frontend
# Dashboard accessible at http://localhost:8080/dashboard_v2.html
```

### 2. Connect Hardware (USB Mode)
If WiFi is unstable, use the USB Bridge:
1.  Connect ESP32 via USB.
2.  Run the bridge script:
```bash
python usb_bridge.py
```

## 🎥 Dashboard
Access the dashboard at `http://localhost:8080/dashboard_v2.html`.
*   **Health Panel:** Shows live graph of Anomaly Scores and Sensor readings.
*   **Map:** Visual representation of sensor nodes.
*   **Field Mode:** Activates automatically when an anomaly is detected OR can be used manually to upload/capture plant images.

## 🤝 Contribution
Contributions are welcome! Please fork the repo and submit a PR.

## 📄 License
MIT License.

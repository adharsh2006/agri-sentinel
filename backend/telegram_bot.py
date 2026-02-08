import requests
import os

# Configure Bot Details (User must provide these)
BOT_TOKEN = "8238282869:AAH-OYX9XBy-bEfp3vSM6-wzmgkggceRsK0"
CHAT_ID = "1491563526"

def send_telegram_alert(image_path, report_text):
    """
    Sends an image and a caption (report) to a Telegram Chat.
    """
    if BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN" or CHAT_ID == "YOUR_TELEGRAM_CHAT_ID":
        print("Telegram tokens not set.")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    
    try:
        with open(image_path, 'rb') as img_file:
            payload = {
                'chat_id': CHAT_ID,
                'caption': report_text[:1024], # Telegram caption limit
            }
            files = {
                'photo': img_file
            }
            
            response = requests.post(url, data=payload, files=files)
            
            if response.status_code == 200:
                print("Telegram Alert Sent Successfully.")
                return True
            else:
                print(f"Telegram Failed: {response.text}")
                return False
                
    except Exception as e:
        print(f"Telegram Error: {e}")
        return False

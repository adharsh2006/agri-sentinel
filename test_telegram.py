import requests
import sys

# User provided credentials
BOT_TOKEN = "8238282869:AAH-OYX9XBy-bEfp3vSM6-wzmgkggceRsK0"
CHAT_ID = "1491563526"

def test_telegram():
    print(f"Testing Telegram Bot...")
    print(f"Token: {BOT_TOKEN[:10]}...{BOT_TOKEN[-5:]}")
    print(f"Chat ID: {CHAT_ID}")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": "🚨 **Agri-Sentinel System Test** 🚨\n\nIf you see this, the bot is working!"
    }

    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("\nSUCCESS: Message sent!")
        else:
            print("\nFAILURE: Telegram rejected the request.")

    except Exception as e:
        print(f"\nERROR: Network request failed: {e}")

if __name__ == "__main__":
    test_telegram()

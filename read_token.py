import google.generativeai as genai
from PIL import Image
import os

GEMINI_API_KEY = "AIzaSyDMXY2vQ362LDDSFD6QsCV5cNAOf3RdpAI"
genai.configure(api_key=GEMINI_API_KEY)

def read_token():
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        # Path to the uploaded artifact
        image_path = "C:/Users/hp/.gemini/antigravity/brain/15f720ee-d531-4495-b09e-1992ea93cd05/uploaded_media_1770491128284.png"
        
        if not os.path.exists(image_path):
            print("Image not found at:", image_path)
            return

        img = Image.open(image_path)
        
        prompt = "Extract the Telegram Bot Token from this screenshot. It looks like '123456:ABC-DEF'. Return ONLY the token string, nothing else."
        
        response = model.generate_content([prompt, img])
        print("EXTRACTED_TOKEN:", response.text.strip())
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    read_token()

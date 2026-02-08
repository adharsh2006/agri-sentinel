import google.generativeai as genai
import os

GEMINI_API_KEY = "AIzaSyDMXY2vQ362LDDSFD6QsCV5cNAOf3RdpAI"
genai.configure(api_key=GEMINI_API_KEY)

def test_gemini():
    print("Testing Gemini 2.0 Flash...")
    try:
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content("Hello, can you hear me?")
        print(f"RESPONSE: {response.text}")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_gemini()

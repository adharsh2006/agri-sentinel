import google.generativeai as genai

GEMINI_API_KEY = "AIzaSyDMXY2vQ362LDDSFD6QsCV5cNAOf3RdpAI"
genai.configure(api_key=GEMINI_API_KEY)

try:
    print("Listing models...")
    with open("models.txt", "w") as f:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                line = m.name + "\n"
                f.write(line)
                print(m.name)
    print("Done.")
except Exception as e:
    print(f"Error: {e}")

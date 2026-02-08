import requests

def try_token(name, token):
    print(f"Testing {name}: {token[:15]}...")
    try:
        r = requests.get(f"https://api.telegram.org/bot{token}/getMe")
        if r.status_code == 200:
            print(f"SUCCESS! The correct token is: {token}")
            return True
        else:
            print(f"Failed ({r.status_code})")
    except:
        print("Error connecting")
    return False

# Suspected variations based on OCR confusion (I vs l)
base_start = "8238282869:AAHm2cl2e840"
base_mid = "VLVzX17nTa"
base_end = "TYt8rkvf5Rw"

# 1. I ... l (Original cleaned)
t1 = f"{base_start}IVLVzX17nTal{base_end}"  
# 2. l ... I (User update)
t2 = f"{base_start}lVLVzX17nTaI{base_end}"
# 3. l ... l
t3 = f"{base_start}lVLVzX17nTal{base_end}"
# 4. I ... I
t4 = f"{base_start}IVLVzX17nTaI{base_end}"

tokens = [("IVLV...TalTY", t1), ("lVLV...TaITY", t2), ("lVLV...TalTY", t3), ("IVLV...TaITY", t4)]

found = False
for name, t in tokens:
    if try_token(name, t):
        found = True
        break
        
if not found:
    print("ALL FAIL. Please check the screenshot again.")

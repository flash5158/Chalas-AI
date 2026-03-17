import requests
import time
import json
import os

BASE_URL = "http://localhost:5000"

def log(msg, status="INFO"):
    colors = {
        "INFO": "\033[94m",
        "SUCCESS": "\033[92m",
        "ERROR": "\033[91m",
        "RESET": "\033[0m"
    }
    print(f"{colors.get(status, '')}[{status}] {msg}{colors['RESET']}")

def test_server_up():
    try:
        r = requests.get(BASE_URL + "/")
        if r.status_code == 200:
            log("Server is ONLINE", "SUCCESS")
            return True
    except:
        log("Server is OFFLINE", "ERROR")
        return False

def test_spanish_polyglot():
    payload = {"message": "Hola, ¿puedes explicarme qué eres en pocas palabras?", "chatId": "test-fix-1"}
    try:
        r = requests.post(BASE_URL + "/api/chat", json=payload)
        res = r.json()
        text = res.get("response", "").lower()
        log(f"Response: {text}", "INFO")
        
        # Check for Spanish key words and absence of English "I am"
        if ("soy" in text or "inteligencia" in text or "chalas" in text) and "i am" not in text:
            log("Spanish Constraint: PASSED", "SUCCESS")
            return True
        else:
            log("Spanish Constraint: FAILED", "ERROR")
            return False
    except Exception as e:
        log(f"Polyglot Error: {e}", "ERROR")
        return False

def test_image_generation_offline():
    # This assumes the server is running offline mode
    payload = {"message": "/imagine a red circle", "chatId": "test-fix-1"}
    try:
        start = time.time()
        r = requests.post(BASE_URL + "/api/chat", json=payload)
        res = r.json()
        text = res.get("response", "")
        
        if "![Generated Image]" in text:
            filename = text.split("/outputs/")[1].split(")")[0]
            filepath = f"data/outputs/{filename}"
            if os.path.exists(filepath):
                size = os.path.getsize(filepath)
                log(f"Image Generated: {filename} ({size} bytes)", "SUCCESS")
                if size > 1000: # Ensure it's not a 0 byte empty file
                    return True
                else:
                    log("Image file is empty or too small (Black image?)", "ERROR")
                    return False
            else:
                log("Image file missing on disk", "ERROR")
                return False
        else:
            log(f"Image Generation Failed: {text}", "ERROR")
            return False
            
    except Exception as e:
        log(f"Image Gen Error: {e}", "ERROR")
        return False

def run_tests():
    log("Verifying Fixes (Language & Offline Image Gen)...", "INFO")
    
    # Wait for server warm-up (30s)
    for i in range(30):
        if test_server_up(): break
        time.sleep(2)
    else:
        log("Server failed to start.", "ERROR")
        return

    test_spanish_polyglot()
    test_image_generation_offline()

if __name__ == "__main__":
    run_tests()

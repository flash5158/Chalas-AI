import requests
import time
import json
import sys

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

def test_chat_basic():
    payload = {"message": "Hello, are you online?", "chatId": "test-chat-1"}
    try:
        r = requests.post(BASE_URL + "/api/chat", json=payload)
        res = r.json()
        if "response" in res:
            log(f"Basic Chat Response: {res['response'][:50]}...", "SUCCESS")
            return True
        else:
            log("Basic Chat Failed", "ERROR")
            return False
    except Exception as e:
        log(f"Basic Chat Error: {e}", "ERROR")
        return False

def test_polyglot_spanish():
    payload = {"message": "Hola, ¿cómo estás? Responde solo en español.", "chatId": "test-chat-1"}
    try:
        r = requests.post(BASE_URL + "/api/chat", json=payload)
        res = r.json()
        text = res.get("response", "").lower()
        if "hola" in text or "estoy" in text or "bien" in text:
            log(f"Spanish Test Passed: {res['response'][:50]}...", "SUCCESS")
            return True
        else:
            log(f"Spanish Test Failed (Output seems non-spanish): {text[:50]}...", "ERROR")
            return False
    except Exception as e:
        log(f"Polyglot Error: {e}", "ERROR")
        return False

def test_history_persistence():
    # 1. Check if chat exists
    try:
        r = requests.get(BASE_URL + "/api/chats")
        chats = r.json().get("chats", [])
        test_chat = next((c for c in chats if c["id"] == "test-chat-1"), None)
        if test_chat:
            log("Chat Persistence Verified", "SUCCESS")
            return True
        else:
            log("Chat Persistence Failed (Chat not found in list)", "ERROR")
            return False
    except Exception as e:
        log(f"History Error: {e}", "ERROR")
        return False

def test_training_logs():
    try:
        r = requests.get(BASE_URL + "/api/training")
        logs = r.json()
        if isinstance(logs, list):
            log(f"Training Logs Access Verified ({len(logs)} entries found)", "SUCCESS")
            return True
        else:
            log("Training Logs format incorrect", "ERROR")
            return False
    except Exception as e:
        log(f"Training Logs Error: {e}", "ERROR")
        return False

def run_tests():
    log("Starting Compliance Tests...", "INFO")
    
    # Wait for server warm-up (60s max)
    for i in range(30):
        if test_server_up(): break
        time.sleep(2)
    else:
        log("Server failed to start in time.", "ERROR")
        sys.exit(1)

    steps = [
        test_chat_basic,
        test_polyglot_spanish,
        test_history_persistence,
        test_training_logs
    ]
    
    success_count = 0
    for step in steps:
        if step(): success_count += 1
    
    if success_count == len(steps):
        log("ALL SYSTEMS NOMINAL. CHALAS OS IS READY.", "SUCCESS")
    else:
        log(f"Systems Check Completed with {len(steps) - success_count} errors.", "ERROR")

    # Helper for debugging failed steps
    def debug_request(url):
        try:
            r = requests.get(url)
            print(f"DEBUG {url}: Status {r.status_code}, Body: {r.text[:100]}")
        except Exception as e:
            print(f"DEBUG {url} Error: {e}")

    if success_count < len(steps):
        debug_request(BASE_URL + "/api/chats")
        debug_request(BASE_URL + "/api/training")

if __name__ == "__main__":
    run_tests()

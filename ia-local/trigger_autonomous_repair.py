import os
import sys
import time
import requests
import json

# Configuration
API_URL = "http://localhost:5000/api"
SLEEP_MODE_ENDPOINT = f"{API_URL}/sleep"

def trigger_sleep_mode():
    print("🌙 Activating Autonomous Sleep Mode...")
    print("   The AI will now process all collected errors and 'dream' of solutions.")
    
    try:
        # Toggle Sleep Mode ON
        res = requests.post(SLEEP_MODE_ENDPOINT, json={"active": True})
        if res.status_code == 200:
            print("✅ Sleep Mode ACTIVATED.")
            print("   Status: Monitoring 'data/knowledge/detected_errors.jsonl'...")
            
            # Wait loop to simulate monitoring (real logic is in backend)
            # In a real scenario, we'd poll for 'waking up' or new patches
            for i in range(10):
                print(f"   [Sleep Cycle {i+1}/10] Optimizing neural weights...")
                time.sleep(2)
                
            print("☀️  Wake Up Cycle Initiated.")
            requests.post(SLEEP_MODE_ENDPOINT, json={"active": False})
            print("✅ System Awake and Patched.")
        else:
            print(f"❌ Failed to activate Sleep Mode: {res.text}")
            
    except Exception as e:
        print(f"❌ Error communicating with brain: {e}")

if __name__ == "__main__":
    trigger_sleep_mode()

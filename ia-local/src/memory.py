import json
import os
from datetime import datetime

MEMORY_FILE = "data/history.json"
TRAINING_FILE = "data/training_data.json"

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    try:
        with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        return []

def save_interaction(user_input, ai_response):
    history = load_memory()
    entry = {
        "timestamp": datetime.now().isoformat(),
        "user": user_input,
        "assistant": ai_response
    }
    history.append(entry)
    
    # Save to history
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=2, ensure_ascii=False)
    
    # Append to training data for self-learning
    training_entry = {"text": f"User: {user_input}\nAssistant: {ai_response}"}
    
    training_data = []
    if os.path.exists(TRAINING_FILE):
        try:
            with open(TRAINING_FILE, 'r', encoding='utf-8') as f:
                training_data = json.load(f)
        except Exception as e:
            pass
            
    training_data.append(training_entry)
    with open(TRAINING_FILE, 'w', encoding='utf-8') as f:
        json.dump(training_data, f, indent=2, ensure_ascii=False)

def get_recent_context(limit=5):
    history = load_memory()
    return history[-limit:]
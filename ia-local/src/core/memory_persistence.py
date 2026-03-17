import json
import os
import time

class PersistentMemory:
    def __init__(self, db_path="data/memory/sessions.json"):
        self.db_path = db_path
        self._ensure_dir()
        self.db = self._load_db()

    def _ensure_dir(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        if not os.path.exists(self.db_path):
            with open(self.db_path, 'w') as f:
                json.dump({}, f)

    def _load_db(self):
        try:
            with open(self.db_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            return {}

    def save_session(self, session_id, history):
        self.db[session_id] = {
            "history": history,
            "last_active": time.time()
        }
        self._flush()

    def load_session(self, session_id):
        return self.db.get(session_id, {}).get("history", [])

    def _flush(self):
        with open(self.db_path, 'w') as f:
            json.dump(self.db, f, indent=2)
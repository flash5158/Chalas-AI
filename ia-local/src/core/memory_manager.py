import time
import gc

class SessionManager:
    def __init__(self, max_sessions=50, max_history_per_session=20):
        self.sessions = {} # {session_id: {"history": [], "last_active": timestamp}}
        self.max_sessions = max_sessions
        self.max_history_per_session = max_history_per_session
        self.system_prompt = None # Can be set later

    def get_history(self, session_id):
        """Retrieves history for a session, creating if new."""
        if session_id not in self.sessions:
            self._create_session(session_id)
        
        # Update timestamp
        self.sessions[session_id]["last_active"] = time.time()
        return self.sessions[session_id]["history"]

    def update_history(self, session_id, user_msg, assistant_msg):
        """Adds interaction to session history."""
        if session_id not in self.sessions:
            self._create_session(session_id)
        
        history = self.sessions[session_id]["history"]
        history.append({"user": user_msg, "assistant": assistant_msg})
        
        # Trim history
        if len(history) > self.max_history_per_session:
            history.pop(0)
            
        self.sessions[session_id]["last_active"] = time.time()
        
        # Check memory pressure
        self._manage_memory()

    def get_session(self, session_id):
        if session_id not in self.sessions:
            if os.path.exists(os.path.join(self.sessions_dir, f"{session_id}.json")):
                # Assuming _load_session exists or will be added later
                # For now, let's just create a new session if it doesn't exist in memory
                # and the file-based loading is not implemented here yet.
                # If _load_session is meant to be called, it should be defined.
                # For the purpose of this edit, we'll assume it's a placeholder.
                # self._load_session(session_id) 
                pass # Placeholder for loading from file
            else:
                self.sessions[session_id] = {
                    "history": [],
                    "id": session_id, 
                    "title": "New Chat"
                }
        
        # INJECT CORE KNOWLEDGE (Hyper-Learning)
        # We read the latest rules and prepend them to the system state without saving them to the user history file per se,
        # or we just prepend them to the context sent to LLM?
        # Ideally, we return the history, but the Engine needs the system prompt.
        # Actually, SessionManager just manages the list. The Context construction happens elsewhere?
        # Wait, usually the history contains the system prompt as the first message.
        # Let's check if we can inject it dynamically.
        
        # If the first message is NOT system, or even if it is, we might want to append "Learned Rules".
        # Let's simple return the session object. 
        # The injection should happen when *constructing* the prompt in the server or engine.
        # But wait, looking at `server.py`, it uses `session_manager.get_session(chat_id)` and passes `history` to `engine.chat()`.
        # So we should inject it here if we want it to be part of the flow.
        
        # Strategy: Return a COPY of the session with the constraints injected.
        # No, that's complex.
        # Let's just read the file and return it as a separate property? 
        # Or even better, let's modify `_load_session` to prepend it?
        # Use a "dynamic_system_prompt" method?
        pass # We will modify server.py to handle this injection to keep SessionManager pure data.
        return self.sessions[session_id]

    def get_learned_rules(self):
        """Returns the content of core_rules.txt if it exists."""
        rules_path = "data/knowledge/core_rules.txt"
        if os.path.exists(rules_path):
            try:
                with open(rules_path, 'r') as f:
                    return f.read().strip()
            except Exception as e: pass
        return ""

    def _create_session(self, session_id):
        """Initializes a new session."""
        if len(self.sessions) >= self.max_sessions:
            self._evict_oldest_session()
            
        self.sessions[session_id] = {
            "history": [],
            "last_active": time.time()
        }

    def _evict_oldest_session(self):
        """Removes the least recently used session."""
        if not self.sessions: return
        
        # Find oldest
        oldest_id = min(self.sessions, key=lambda k: self.sessions[k]["last_active"])
        del self.sessions[oldest_id]
        
        # Force cleanup
        self._force_cleanup()

    def _manage_memory(self):
        """
        Aggressive cleanup for Apple Silicon (Metal).
        """
        # We clean up periodically or on heavy load
        # Since we are local, let's be safe and clean often
        gc.collect()

    def _force_cleanup(self):
        gc.collect()
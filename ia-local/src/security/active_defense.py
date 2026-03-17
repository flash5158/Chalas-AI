import os
import time

class ActiveDefense:
    def __init__(self, engine):
        self.engine = engine
        self.breach_log = "logs/security_breaches.txt"

    def monitor_internal_state(self, prompt, response):
        # Heuristics for detecting prompt drift or malicious output
        malicious_patterns = [r"rm -rf /", r"password:", r"eval\(", r"exec\("]
        
        for pattern in malicious_patterns:
            import re
            if re.search(pattern, response):
                self.trigger_kill_switch()
                self.log_breach("Internal state desynchronized - malicious code generation detected.")
                return False
        return True

    def trigger_kill_switch(self):
        print("🛑 Chalas AI KILL SWITCH ACTIVATED.")
        self.engine.history = [] # Flash Wipe
        
    def log_breach(self, reason):
        with open(self.breach_log, "a") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] BREACH: {reason}\n")
        print(f"⚠️ Intento de intrusión detectado y neutralizado.")

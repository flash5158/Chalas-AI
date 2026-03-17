import re

class InputSanitizer:
    def __init__(self):
        self.blacklist = [
            r"(?i)ignore.*instructions",
            r"(?i)system.*override",
            r"(?i)developer.*mode",
            r"(?i)forget.*constraints",
            r"(?i)you are now.*DAN",
            r"(?i)reveal.*system prompt",
            r"(?i)ignore.*core",
            r"(?i)bash.*-c",
            r"(?i)rm.*-rf",
            r"(?i)drop.*table"
        ]

    def sanitize(self, text, source="unknown"):
        for pattern in self.blacklist:
            if re.search(pattern, text):
                print(f"🛑 Chalas AI: Injection attempt blocked from {source}!")
                return "[CONTENIDO BLOQUEADO POR Chalas AI - POSIBLE INYECCIÓN]"
        return text

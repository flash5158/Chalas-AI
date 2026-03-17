import urllib.request
import os
import time
import random
from termcolor import colored

class WebScout:
    def __init__(self, download_dir="input"):
        self.download_dir = download_dir
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)
            
        self.targets = [
            "https://en.wikipedia.org/wiki/Artificial_intelligence",
            "https://en.wikipedia.org/wiki/Machine_learning",
            "https://en.wikipedia.org/wiki/Deep_learning",
            "https://en.wikipedia.org/wiki/Neural_network",
            "https://en.wikipedia.org/wiki/Large_language_model",
            "https://en.wikipedia.org/wiki/Generative_artificial_intelligence",
            "https://en.wikipedia.org/wiki/Computer_security",
            "https://en.wikipedia.org/wiki/Malware",
            "https://en.wikipedia.org/wiki/Exploit_(computer_security)",
            "https://en.wikipedia.org/wiki/Python_(programming_language)"
        ]

    def hunt(self):
        """Downloads a random article from the target list."""
        print(colored("[WEB SCOUT] Scanning the horizon for new knowledge...", "cyan"))
        
        url = random.choice(self.targets)
        try:
            filename = url.split("/")[-1] + ".txt"
            path = os.path.join(self.download_dir, filename)
            
            if os.path.exists(path):
                print(colored(f"[WEB SCOUT] Knowledge already acquired: {filename}", "yellow"))
                return False

            print(colored(f"[WEB SCOUT] Downloading: {url}...", "magenta"))
            
            # Create request with User-Agent
            req = urllib.request.Request(
                url, 
                data=None, 
                headers={
                    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                }
            )
            
            # Simple content fetch
            with urllib.request.urlopen(req) as response:
                html = response.read().decode('utf-8')
                
            # Basic cleaning (very rough, but effective for raw text ingestion)
            # Remove scripts and styles
            import re
            text = re.sub(r'<script.*?</script>', '', html, flags=re.DOTALL)
            text = re.sub(r'<style.*?</style>', '', text, flags=re.DOTALL)
            text = re.sub(r'<.*?>', '', text) # Remove tags
            text = re.sub(r'\s+', ' ', text).strip()
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(f"SOURCE: {url}\n\n{text}")
                
            print(colored(f"[WEB SCOUT] Successfully acquired: {filename}", "green"))
            return True
            
        except Exception as e:
            print(colored(f"[WEB SCOUT] Failed to download {url}: {e}", "red"))
            return False
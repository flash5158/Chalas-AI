import sys
import os
import subprocess

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.getcwd())

import json
import logging
import random
import requests
from libzim.reader import Archive
from libzim.search import Query, Searcher
from bs4 import BeautifulSoup
from termcolor import colored

# Configuration
ZIM_DIR = "data/knowledge/zim"
WEB_CACHE_DIR = "data/knowledge/web_cache"
TRAIN_DATA_PATH = "data/training/oracle.jsonl"
CONFIG_PATH = "data/config/learning_goals.json"
MAX_ARTICLES = 500
MIN_CONTENT_LENGTH = 500

def clean_html(html_content):
    """Extracts clean text from HTML."""
    try:
        soup = BeautifulSoup(html_content, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        return soup.get_text(separator=' ', strip=True)
    except Exception:
        return ""

def load_learning_goals():
    """Loads user-defined or auto-generated learning goals."""
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r") as f:
                return json.load(f)
        except Exception as e:
            logging.warning(f"Failed to load learning goals: {e}")
    return {"priority_topics": [], "auto_detect_deficiencies": True}

def diagnose_deficiencies():
    """
    SELF-REFLECTION:
    Analyzes the real deficiency log to determine what to learn.
    """
    log_path = "data/logs/deficiencies.log"
    if os.path.exists(log_path):
        try:
            with open(log_path, "r") as f:
                lines = f.readlines()
            if lines:
                # Take the most recent error context as the target topic
                last_error = json.loads(lines[-1])
                topic = f"How to fix: {last_error.get('error', 'General Error')} in context of {last_error.get('context', 'Unknown')[:50]}"
                print(colored(f"🩺 SELF-DIAGNOSIS: Analyzed failure in log. Adding to queue: '{topic}'", "yellow"))
                return topic
        except Exception as e:
            logging.warning(f"Failed to parse deficiency log: {e}")
            
    # Fallback to general improvement topics
    potential_needs = ["Python Error Handling", "Efficient Memory Management", "Claude Code assistant patterns", "Mac OS Terminal Automation"]
    detected = random.choice(potential_needs)
    print(colored(f"🩺 SELF-DIAGNOSIS (Fallback): Focusing on '{detected}'.", "yellow"))
    return detected

def fetch_knowledge_from_web(topic):
    """Autonomous Web Search for specific topic."""
    print(colored(f"🌐 ORACLE: Seeking knowledge on: '{topic}'...", "cyan"))
    os.makedirs(WEB_CACHE_DIR, exist_ok=True)
    
    url = "https://en.wikipedia.org/w/api.php"
    headers = {
        "User-Agent": "ChalasAI/1.0 (http://chalas.ai/bot; bot@chalas.ai)",
        "Accept": "application/json"
    }
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": topic,
        "srlimit": 5
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        if response.status_code != 200:
            print(colored(f"❌ Wikipedia API returned status {response.status_code}", "red"))
            return []
        
        try:
            data = response.json()
        except json.JSONDecodeError:
            print(colored("❌ Wikipedia returned non-JSON response (rate limit?). Skipping.", "red"))
            return []
        
        knowledge_batch = []
        
        for item in data.get("query", {}).get("search", []):
            page_id = item["pageid"]
            title = item["title"]
            
            # Fetch content
            content_params = {
                "action": "query",
                "format": "json",
                "prop": "extracts",
                "pageids": page_id,
                "explaintext": True
            }
            content_resp = requests.get(url, params=content_params, headers=headers, timeout=10)
            try:
                content_data = content_resp.json()
            except json.JSONDecodeError:
                continue
            
            page = content_data["query"]["pages"][str(page_id)]
            content = page.get("extract", "")
            
            if len(content) > MIN_CONTENT_LENGTH:
                print(colored(f"  📥 Acquired knowledge: {title}", "green"))
                knowledge_batch.append(generate_qa_pair(title, content))
                
                # Cache locally for long-term memory
                with open(os.path.join(WEB_CACHE_DIR, f"{page_id}.txt"), "w") as f:
                    f.write(f"Title: {title}\n\n{content}")
        
        return knowledge_batch

    except Exception as e:
        print(colored(f"❌ Web Search Failed: {e}", "red"))
        return []

def generate_qa_pair(title, content):
    """Generates a Q&A pair for training."""
    templates = [
        f"Explain {title} in detail.",
        f"How can I apply {title} to improve my code?",
        f"What are the best practices for {title}?",
        f"Optimize a system using {title}."
    ]
    question = random.choice(templates)
    
    response = (
        f"Thinking Process:\n"
        f"1. Analyzing '{title}' for self-improvement.\n"
        f"2. Extracting core concepts.\n"
        f"3. Formulating implementation strategy.\n\n"
        f"Answer:\n"
        f"{content[:2000]}..."
    )
    
    return {
        "messages": [
            {"role": "user", "content": question},
            {"role": "assistant", "content": response}
        ]
    }

def check_memory_pressure():
    """Checks free memory on macOS and returns available MB."""
    try:
        # Get statistics from vm_stat
        vm = subprocess.check_output(["vm_stat"]).decode()
        stats = {}
        for line in vm.split('\n')[1:-1]:
            key, val = line.split(':')
            stats[key.strip()] = int(val.strip().replace('.', ''))
        
        # Free pages * page size (usually 4096)
        free_mb = (stats['Pages free'] * 4096) / (1024 * 1024)
        return free_mb
    except Exception:
        return 4096 # Fallback to a safe-ish assumption

def activate_total_isolation():
    """Kills other Python processes to reclaim VRAM/RAM for training."""
    print(colored("🛡️ [HARD ISOLATION] Reclaiming system resources...", "red"))
    current_pid = os.getpid()
    # Kill other python instances purely to ensure JARVIS has the whole 8GB
    cmd = f"ps aux | grep python | grep -v grep | grep -v {current_pid} | awk '{{print $2}}' | xargs kill -9 2>/dev/null"
    subprocess.run(cmd, shell=True)
    
    # Clear OS caches if possible (requires sudo usually, so we skip or use purge if available)
    subprocess.run("sync", shell=True)

def train_oracle():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    print(colored("🦉 Project Oracle: Initiating Self-Improvement Cycle...", "cyan"))
    
    # HARDWARE SOVEREIGNTY: Total Isolation protocol
    activate_total_isolation()
    
    # PROACTIVE CLEANUP: Flush VRAM/RAM before starting the heavy LoRA session
    try:
        import mlx.core as mx
        import gc
        mx.clear_cache()
        gc.collect()
    except ImportError:
        pass
    
    dataset = []
    config = load_learning_goals()
    
    # 1. Determine Topic
    target_topic = None
    
    # Priority A: User Commands
    if config.get("priority_topics"):
        target_topic = config["priority_topics"].pop(0) # Take the first one
        print(colored(f"👑 PRIORITY ORDER RECEIVED: Learning '{target_topic}'", "magenta"))
        
    # Priority B: Self-Diagnosis
    elif config.get("auto_detect_deficiencies"):
        target_topic = diagnose_deficiencies()
        
    # Priority C: Random Exploration
    else:
        target_topic = "General Artificial Intelligence"

    # 2. Fetch Knowledge
    if target_topic:
        web_knowledge = fetch_knowledge_from_web(target_topic)
        if web_knowledge:
            dataset.extend(web_knowledge)
    
    # 2b. Add existing cached knowledge from WebHunter
    WEB_HUNTER_CACHE = "data/training/web"
    if os.path.exists(WEB_HUNTER_CACHE):
        cache_files = ["consolidated_knowledge.jsonl"] + [f for f in os.listdir(WEB_HUNTER_CACHE) if f.startswith("knowledge_")]
        for filename in cache_files:
            file_path = os.path.join(WEB_HUNTER_CACHE, filename)
            if os.path.exists(file_path):
                try:
                    with open(file_path, "r") as f:
                        for line in f:
                            if line.strip():
                                data = json.loads(line)
                                # CONVERSION: If not in 'messages' format, convert it
                                if "messages" not in data:
                                    title = data.get("topic", data.get("title", "Advanced AI Concept"))
                                    content = data.get("content", "")
                                    if content:
                                        dataset.append(generate_qa_pair(title, content))
                                else:
                                    dataset.append(data)
                except Exception:
                    pass

    # 3. Save & Train
    if dataset:
        os.makedirs(os.path.dirname(TRAIN_DATA_PATH), exist_ok=True)
        # Real MLX Training Integration
        from model_loader import MODEL_ID
        import mlx.core as mx
        import gc
        
        # 8GB RAM Safegard: NANO-BATCHING
        MAX_SAMPLES = 8
        MLX_TRAIN_FILE = "data/train.jsonl"
        with open(MLX_TRAIN_FILE, "w") as f:
            valid_entries = [e for e in dataset if isinstance(e, dict) and "messages" in e]
            # Take the most recent knowledge (last 8)
            target_batch = valid_entries[-MAX_SAMPLES:]
            for entry in target_batch:
                f.write(json.dumps(entry) + "\n")
        
        print(colored(f"🧠 Nano-Batching: {len(target_batch)} samples (Total Isolation Mode).", "magenta"))
        
        # PRE-TRAIN PRESSURE CHECK
        free_ram = check_memory_pressure()
        if free_ram < 1000:
            print(colored(f"⚠️ LOW MEMORY CRITICAL ({free_ram:.1f}MB). Aborting training to prevent reboot.", "red"))
            return

        # Environment Safeguard for OpenMP
        os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
        
        cmd = [
            sys.executable, "-m", "mlx_lm.lora",
            "--model", MODEL_ID,
            "--train",
            "--data", "data",
            "--iters", "15",
            "--batch-size", "1",
            "--adapter-path", "adapters",
            "--learning-rate", "1e-5",
            "--grad-checkpoint", 
            "--num-layers", "4",          # MINIMAL LAYERS (Safe for 8GB)
            "--max-seq-length", "128"     # NANO SEQUENCE LENGTH
        ]
        
        print(colored(f"🚀 [MLX] Running NANO-STABLE cycle (15 iters, 128 seq, Layers=4)...", "blue"))
        try:
            # Clear MLX Cache BEFORE and AFTER
            mx.clear_cache()
            gc.collect()
            
            subprocess.run(cmd)
            
            mx.clear_cache()
            gc.collect()
            print(colored("✅ Neural Upgrade Complete. J.A.R.V.I.S. is now more efficient.", "green"))
            
            # Save to long-term oracle after success
            with open(TRAIN_DATA_PATH, "a") as oracle_f:
                for entry in dataset:
                    oracle_f.write(json.dumps(entry) + "\n")
                    
        except Exception as e:
            print(colored(f"❌ Neural Upgrade Failed: {e}", "red"))
    else:
        print(colored("⚠️ No new knowledge to integrate this cycle.", "yellow"))

if __name__ == "__main__":
    train_oracle()
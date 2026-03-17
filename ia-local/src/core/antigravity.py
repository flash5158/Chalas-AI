import os
import json
import time
import random
import glob
import subprocess
import sys
from termcolor import colored
from mlx_lm import generate

class AntigravityCore:
    def __init__(self, engine):
        self.engine = engine
        self.dream_data_path = "data/dream_data.jsonl"
        self.knowledge_base = "data/knowledge_base"
        self.input_dir = "input" # For WebScout
        self.adapter_path = "adapters"
        self.is_dreaming = False
        
        # Ensure directories
        for d in [self.knowledge_base, self.input_dir, self.adapter_path]:
            if not os.path.exists(d):
                os.makedirs(d)

    def scavenger(self):
        """Scans input and knowledge base for raw text."""
        print(colored("[SCAVENGER] Hunting for knowledge artifacts...", "cyan"))
        found_files = []
        # Scan both input (new downloads) and knowledge_base (long term)
        search_dirs = [self.input_dir, self.knowledge_base]
        
        for d in search_dirs:
            for root, dirs, files in os.walk(d):
                for file in files:
                    if file.endswith(('.txt', '.md', '.py')):
                        found_files.append(os.path.join(root, file))
        return found_files

    def synthesizer(self):
        """Generates synthetic Q&A data with extreme memory awareness."""
        files = self.scavenger()
        if not files:
            print(colored("[SYNTHESIZER] No raw knowledge found.", "yellow"))
            return False

        print(colored(f"[SYNTHESIZER] Found {len(files)} artifacts. Entering Survival Synthesis...", "magenta"))
        
        new_data = []
        import mlx.core as mx
        import gc

        for file_path in files:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                if not content.strip(): continue
                chunks = [content[i:i+1000] for i in range(0, len(content), 1000)]
                
                # SURVIVAL MODE: Only 2 chunks per file, processed one-by-one with cache clearing
                for chunk in chunks[:2]: 
                    prompt = f"[SYSTEM: DATA GENERATION]\nText: \"{chunk[:500]}...\"\nOutput JSON: {{\"text\": \"User: [Q]\\nAssistant: [A]\"}}"
                    
                    response = generate(
                        self.engine.model, 
                        self.engine.tokenizer, 
                        prompt=prompt, 
                        max_tokens=256, # Smaller responses
                        verbose=False
                    )
                    
                    # AGGRESSIVE CLEANUP after every single generation
                    mx.clear_cache()
                    gc.collect()

                    json_str = self._extract_json(response)
                    if json_str:
                         try:
                            entry = json.loads(json_str)
                            if "text" in entry:
                                new_data.append(entry)
                                print(colored(f"[SYNTHESIZER] Extracted wisdom from {os.path.basename(file_path)}", "green"))
                         except Exception as e: pass
            except Exception as e:
                print(colored(f"[SYNTHESIZER] Error: {e}", "red"))

        if new_data:
            with open(self.dream_data_path, 'a', encoding='utf-8') as f:
                for entry in new_data:
                    json.dump(entry, f); f.write('\n')
            return True
        return False

    def _extract_json(self, text):
        """Extracts JSON from a string, handling markdown or raw blocks."""
        if hasattr(text, "text"): text = text.text
        else: text = str(text)
        
        try:
            # Look for JSON block
            if "{" in text and "}" in text:
                start = text.find("{")
                end = text.rfind("}") + 1
                return text[start:end]
        except:
            pass
        return None

    def dream_cycle(self):
        """Triggers LoRA/QLoRA Fine-Tuning with 8GB RAM hard-limits."""
        if not os.path.exists(self.dream_data_path):
             return "No Data."

        print(colored("[DREAM CYCLE] Initiating 8GB RAM survival training...", "blue"))
        
        train_data_dir = "data/lora_feed"
        if not os.path.exists(train_data_dir): os.makedirs(train_data_dir)
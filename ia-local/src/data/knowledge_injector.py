import os
import glob
import numpy as np
from termcolor import colored

class KnowledgeInjector:
    def __init__(self):
        self.input_dir = "input"
        self.kb_dir = "data/knowledge_base"
        self.knowledge_cache = [] # In-memory cache for fast RAG
        
        for d in [self.input_dir, self.kb_dir]:
            if not os.path.exists(d):
                os.makedirs(d)

    def absorb_knowledge(self):
        """
        Moves files from input/ to data/knowledge_base/ and indexes them.
        """
        files = glob.glob(os.path.join(self.input_dir, "*.*"))
        new_count = 0
        
        import shutil
        
        # Also index existing KB on boot
        all_files = files + glob.glob(os.path.join(self.kb_dir, "*.*"))
        
        # Clear cache to avoid duplicates in this session
        self.knowledge_cache = []

        for f in all_files:
            if f.endswith(('.txt', '.md', '.py')):
                try:
                    basename = os.path.basename(f)
                    dest_path = os.path.join(self.kb_dir, basename)
                    
                    # If in input, move to KB
                    if f.startswith(self.input_dir):
                        if not os.path.exists(dest_path):
                            shutil.move(f, dest_path)
                            f = dest_path # Update path to new location
                        else:
                            os.remove(f) # Duplicate in input, delete
                            continue

                    with open(dest_path, 'r', encoding='utf-8', errors='ignore') as file_obj:
                        text = file_obj.read()
                        if text:
                            self.knowledge_cache.append({"text": text, "source": basename})
                            new_count += 1
                except Exception as e:
                    print(colored(f"[KNOWLEDGE] Error processing {f}: {e}", "red"))
        
        if new_count > 0:
            print(colored(f"[KNOWLEDGE] Total knowledge units indexed: {len(self.knowledge_cache)}", "green"))
        return new_count

    def retrieve_context(self, query):
        """
        Retrieves relevant context for a query.
        Simple keyword matching for Zero-Dependency RAG.
        """
        if not self.knowledge_cache:
            return ""
            
        relevant_chunks = []
        keywords = query.lower().split()
        
        # Scoring: Count keyword matches
        for item in self.knowledge_cache:
            score = 0
            text_lower = item["text"].lower()
            for k in keywords:
                if k in text_lower:
                    score += 1
            
            if score > 0:
                relevant_chunks.append((score, item))
        
        # Sort by score
        relevant_chunks.sort(key=lambda x: x[0], reverse=True)
        
        # Return top 2 contexts
        context_str = ""
        for score, item in relevant_chunks[:2]:
            context_str += f"\n--- Source: {item['source']} ---\n{item['text'][:1000]}...\n"
            
        if context_str:
            return f"RELEVANT REAL-TIME CONTEXT:\n{context_str}\n"
        return ""
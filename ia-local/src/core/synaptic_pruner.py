import numpy as np
from termcolor import colored

class SynapticPruner:
    def __init__(self):
        self.decay_rate = 0.5

    def prune_context(self, history, current_query, max_turns=5):
        # Neural Mimicry:
        # 1. Keep "Anchor" Memories (First message / System Prompt - handled by engine)
        # 2. Keep "Recent" Memories (Working Memory)
        # 3. Prune "weak" connections in the middle.
        
        if len(history) <= 2:
            return history
            
        print(colored(f"[SYNAPTIC PRUNER] Analyzing {len(history)} memories for relevance...", "magenta"))
        
        # Calculate 'Attention' (Word Overlap / Relevance Score)
        scored_history = []
        query_words = set(current_query.lower().split())
        
        for idx, turn in enumerate(history):
            # Recent items have high base score (Recency Bias)
            recency_score = (idx + 1) / len(history)
            
            # Text similarity score
            turn_text = (turn['user'] + " " + turn['assistant']).lower()
            turn_words = set(turn_text.split())
            if not turn_words:
                 overlap = 0
            else:
                 overlap = len(query_words.intersection(turn_words)) / len(turn_words)
            
            # Final Synaptic Weight
            synaptic_weight = (overlap * 0.7) + (recency_score * 0.3)
            
            scored_history.append((synaptic_weight, turn))
            
        # Sort by weight and keep top N
        # Always keep the last turn (Immediate Context)
        last_turn = history[-1]
        
        # Filter the rest
        scored_history.pop() # Remove last to add it back later
        
        # Sort descending
        scored_history.sort(key=lambda x: x[0], reverse=True)
        
        # Keep strong connections
        kept_history = [item[1] for item in scored_history[:max_turns-1]]
        
        # Restore chronological order roughly? 
        # Actually standard LLM expects order. We should filter the original list based on 'kept' status.
        
        kept_indices = [history.index(t) for t in kept_history]
        kept_indices.append(len(history)-1) # Add last turn
        kept_indices.sort()
        
        final_history = [history[i] for i in kept_indices]
        
        removed_count = len(history) - len(final_history)
        if removed_count > 0:
            print(colored(f"[SYNAPTIC PRUNER] Evicted {removed_count} weak memories to free capacity.", "yellow"))
            
        return final_history

    def global_autophagy(self, dataset_path="data/training_dataset.jsonl"):
        """Strengthened Autophagy: Prunes the static knowledge dataset for redundancies."""
        import os
        import json
        
        if not os.path.exists(dataset_path):
            return
            
        print(colored(f"[AUTOPHAGY] Ingesting global knowledge for pruning...", "magenta"))
        
        unique_samples = {}
        original_count = 0
        
        try:
            with open(dataset_path, "r") as f:
                for line in f:
                    if not line.strip(): continue
                    original_count += 1
                    try:
                        data = json.loads(line)
                        # Identify by user query to detect duplicates
                        user_query = data['messages'][1]['content'].strip().lower()
                        # Keep the latest version of the same question
                        unique_samples[user_query] = data
                    except Exception as e: continue
            
            # Write back clean data
            with open(dataset_path, "w") as f:
                for sample in unique_samples.values():
                    f.write(json.dumps(sample) + "\n")
            
            removed = original_count - len(unique_samples)
            if removed > 0:
                print(colored(f"[AUTOPHAGY] Neural Optimization: Discarded {removed} redundant knowledge units.", "green"))
            else:
                print(colored(f"[AUTOPHAGY] Internal state is optimal. No redundancy detected.", "cyan"))
                
        except Exception as e:
            print(colored(f"[AUTOPHAGY] Error during global scan: {e}", "red"))

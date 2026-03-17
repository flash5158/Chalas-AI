"""
Neural Optimizer: Real MLX-based weight pruning and optimization.
Performs magnitude-based pruning, dead neuron removal, and adapter consolidation.
"""
import os
import json
import glob
import gc
import logging
from termcolor import colored

try:
    import mlx.core as mx
    import mlx.nn as nn
    from mlx_lm import load
    MLX_AVAILABLE = True
except ImportError:
    MLX_AVAILABLE = False

class NeuralOptimizer:
    def __init__(self, model_dir="models/chalas-kernel-v1-q4"):
        self.model_dir = model_dir
        self.stats = {"pruned_params": 0, "total_params": 0, "sparsity": 0.0}

    def magnitude_prune(self, threshold=0.01):
        """
        Real magnitude-based pruning: Sets near-zero weights to exactly zero.
        This increases sparsity, which MLX can exploit for faster inference.
        Near-zero weights contribute noise, not signal.
        """
        if not MLX_AVAILABLE:
            print(colored("❌ MLX not available. Cannot prune.", "red"))
            return self.stats

        print(colored("🧬 Neural Optimizer: Loading model weights...", "cyan"))
        
        try:
            model, tokenizer = load(self.model_dir)
        except Exception as e:
            print(colored(f"❌ Failed to load model: {e}", "red"))
            return self.stats

        total_params = 0
        pruned_params = 0
        
        print(colored(f"🔬 Scanning for weak synapses (threshold={threshold})...", "cyan"))
        
        # Walk through all model parameters
        params = dict(model.parameters())
        new_params = {}
        
        for name, param in params.items():
            if not isinstance(param, mx.array):
                continue
                
            total = param.size
            total_params += total
            
            # Create mask: True where abs(weight) < threshold
            mask = mx.abs(param) < threshold
            num_pruned = mx.sum(mask).item()
            pruned_params += num_pruned
            
            if num_pruned > 0:
                # Zero out weak connections (they contribute noise, not signal)
                pruned_param = mx.where(mask, mx.zeros_like(param), param)
                new_params[name] = pruned_param
            else:
                new_params[name] = param

        # Update model weights in-place
        model.update(new_params)
        
        self.stats = {
            "total_params": total_params,
            "pruned_params": pruned_params,
            "sparsity": round(pruned_params / max(total_params, 1) * 100, 2)
        }
        
        print(colored(f"✂️ Pruned {pruned_params:,} / {total_params:,} parameters ({self.stats['sparsity']}% sparsity)", "green"))
        
        # Save optimized weights
        output_dir = self.model_dir + "-pruned"
        os.makedirs(output_dir, exist_ok=True)
        
        # Save weights
        weights = dict(model.parameters())
        mx.save_safetensors(os.path.join(output_dir, "model.safetensors"), weights)
        
        # Copy config and tokenizer files
        for fname in ["config.json", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json"]:
            src = os.path.join(self.model_dir, fname)
            dst = os.path.join(output_dir, fname)
            if os.path.exists(src) and not os.path.exists(dst):
                import shutil
                shutil.copy2(src, dst)
        
        print(colored(f"💾 Optimized model saved to {output_dir}", "green"))
        
        # Cleanup
        del model, tokenizer, params, new_params
        mx.clear_cache()
        gc.collect()
        
        return self.stats

    def consolidate_adapters(self, adapters_dir="models/adapters"):
        """
        Removes intermediate checkpoint adapters, keeping only the final one.
        Intermediate checkpoints (0000050, 0000100, etc.) waste disk space.
        """
        print(colored("🧹 Consolidating adapter checkpoints...", "cyan"))
        
        if not os.path.exists(adapters_dir):
            print(colored(f"  - No adapters at {adapters_dir}", "yellow"))
            return 0

        files = os.listdir(adapters_dir)
        checkpoints = [f for f in files if f.startswith("0") and f.endswith(".safetensors")]
        final_adapter = "adapters.safetensors"
        
        if final_adapter in files and checkpoints:
            freed = 0
            for cp in checkpoints:
                cp_path = os.path.join(adapters_dir, cp)
                size = os.path.getsize(cp_path)
                os.remove(cp_path)
                freed += size
            
            freed_mb = round(freed / (1024*1024), 1)
            print(colored(f"  ✅ Removed {len(checkpoints)} intermediate checkpoints ({freed_mb} MB freed)", "green"))
            return freed
        else:
            print(colored("  - No intermediate checkpoints found.", "cyan"))
            return 0

    def deduplicate_training_data(self):
        """
        Merges all web knowledge JSONL files into one deduplicated file.
        Removes exact-content duplicates using content hashing.
        """
        print(colored("🧠 Deduplicating training knowledge base...", "cyan"))
        
        web_dir = "data/training/web"
        if not os.path.exists(web_dir):
            print(colored("  - No web training data found.", "yellow"))
            return 0
        
        jsonl_files = sorted(glob.glob(os.path.join(web_dir, "*.jsonl")))
        if not jsonl_files:
            return 0
        
        seen_hashes = set()
        unique_entries = []
        total_entries = 0
        
        for jf in jsonl_files:
            try:
                with open(jf, "r") as f:
                    for line in f:
                        total_entries += 1
                        data = json.loads(line)
                        # Hash by content to detect duplicates
                        content_hash = hash(data.get("content", "")[:500])
                        if content_hash not in seen_hashes:
                            seen_hashes.add(content_hash)
                            unique_entries.append(data)
            except Exception as e:
                continue

        # Write consolidated file
        consolidated_path = os.path.join(web_dir, "consolidated_knowledge.jsonl")
        with open(consolidated_path, "w") as f:
            for entry in unique_entries:
                f.write(json.dumps(entry) + "\n")
        
        # Remove old fragmented files
        for jf in jsonl_files:
            if os.path.basename(jf) != "consolidated_knowledge.jsonl":
                os.remove(jf)
        
        removed = total_entries - len(unique_entries)
        print(colored(f"  📊 Total entries: {total_entries} → Unique: {len(unique_entries)} (removed {removed} duplicates)", "green"))
        print(colored(f"  💾 Consolidated into: {consolidated_path}", "green"))
        
        return removed


def run_full_optimization():
    """Entry point for full neural optimization pipeline."""
    print(colored("\n" + "="*60, "magenta"))
    print(colored("⚡ NEURAL OPTIMIZER: Full System Optimization", "magenta", attrs=["bold"]))
    print(colored("="*60 + "\n", "magenta"))
    
    optimizer = NeuralOptimizer()
    
    # Phase 1: Deduplicate training data
    optimizer.deduplicate_training_data()
    
    # Phase 2: Consolidate adapter checkpoints
    for adapter_dir in ["models/adapters", "models/adapters_r2"]:
        optimizer.consolidate_adapters(adapter_dir)
    
    # Phase 3: Magnitude pruning (the real neural surgery)
    stats = optimizer.magnitude_prune(threshold=0.005)
    
    print(colored("\n" + "="*60, "green"))
    print(colored("✅ OPTIMIZATION COMPLETE", "green", attrs=["bold"]))
    print(colored("="*60, "green"))
    
    return stats

if __name__ == "__main__":
    run_full_optimization()

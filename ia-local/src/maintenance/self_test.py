
import time
import sys
import os
import gc
from termcolor import colored

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))



class SelfTester:
    """
    Performs autonomous self-diagnostics to ensure system stability and performance.
    Used during Sleep Mode to verify the system is crash-free.
    """
    def __init__(self, engine=None):
        self.engine = engine
        self.metrics = {
            "inference_latency": 0,
            "image_gen_latency": 0,
            "memory_pressure": "low",
            "errors": []
        }

    def run_diagnostics(self):
        print(colored("\n🩺 [SELF-TEST] Starting Diagnostic Cycle...", "cyan"))
        self.metrics["errors"] = []
        
        # 1. Memory Check
        self._check_memory()
        
        # 2. Inference Check (if engine available)
        if self.engine:
            self._check_inference()
        

        
        # Report
        if not self.metrics["errors"]:
            print(colored("✅ [SELF-TEST] All Systems Nominal.", "green"))
            return True, self.metrics
        else:
            print(colored(f"⚠️ [SELF-TEST] Issues Detected: {self.metrics['errors']}", "yellow"))
            return False, self.metrics

    def _check_memory(self):
        # A simple heuristic check
        try:
            import mlx.core as mx
            mx.clear_cache()
            if mx.metal.is_available():
                mx.clear_cache()
            gc.collect()
            print(colored("  🧠 Memory: Cleanup successful.", "green"))
        except Exception as e:
            self.metrics["errors"].append(f"Memory Cleanup Failed: {e}")

    def _check_inference(self):
        try:
            start = time.time()
            if not hasattr(self.engine, 'model') or not hasattr(self.engine, 'tokenizer'):
                self.metrics["errors"].append("Engine Model/Tokenizer not loaded")
                return

            print(colored("  🧠 Synapse Check: Testing raw neural pathways...", "cyan"))
            
            # Use raw generation to test GPU/Weights without RAG/Thinking overhead
            # This prevents OOM during standard maintenance cycles
            from mlx_lm import generate
            
            # Simple prompt, max tokens 10
            _ = generate(
                self.engine.model, 
                self.engine.tokenizer, 
                prompt="ping", 
                max_tokens=10, 
                verbose=False
            )
            
            elapsed = time.time() - start
            self.metrics["inference_latency"] = elapsed
            print(colored(f"  🗣️ Inference: Alive ({elapsed:.2f}s)", "green"))
        except Exception as e:
            self.metrics["errors"].append(f"Inference Failed: {e}")



if __name__ == "__main__":
    # Standalone run
    tester = SelfTester()
    tester.run_diagnostics()

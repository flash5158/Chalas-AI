import sys
import traceback
import os
from src.model_loader import load_model
from mlx_lm import generate

class ImmuneSystem:
    def __init__(self):
        print("Initializing Immune System...")
        try:
            self.model, self.tokenizer = load_model()
            self.enabled = True
        except Exception as e:
            self.enabled = False

    def monitor(self, func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                self.handle_error(e, traceback.format_exc())
                # Optionally restart or retry
                sys.exit(1) # For now, exit safely
        return wrapper

    def handle_error(self, error, traceback_str):
        print(f"CRITICAL ERROR DETECTED: {error}")
        if not self.enabled:
            print("Immune System disabled (no model). Cannot auto-patch.")
            return

        print("Immune System engaging... analyzing traceback.")
        
        # Here we would identify the file from the traceback
        # partial extract for brevity
        prompt = f"Analyze this Python error traceback and write a patch (corrected code for the specific file causing the error). Return ONLY the patched python code.\n\nError: {error}\nTraceback:\n{traceback_str}"
        
        try:
            response = generate(self.model, self.tokenizer, prompt=prompt, max_tokens=2048, verbose=False)
            print("Patch generated.")
            # Application of patch would involve parsing the response to identify the file and applying the diff.
            # For this simplified version, we log the patch suggestions.
            print(f"SUGGESTED PATCH:\n{response}")
            
            # In a full implementation, we would regex the file path from traceback and overwrite.
            # self.apply_patch(response)
            
        except Exception as gen_error:
            print(f"Immune System failed to generate patch: {gen_error}")


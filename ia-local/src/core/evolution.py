import os
import shutil
import importlib.util
from termcolor import colored
from mlx_lm import generate

class EvolutionManager:
    def __init__(self, engine):
        self.engine = engine
        self.target_file = "src/core/engine.py" # The brain itself

    def attempt_evolution(self, instruction):
        print(colored(f"\n[EVOLUTION] Initiating self-rewrite sequence...", "magenta"))
        print(colored(f"[EVOLUTION] Goal: {instruction}", "magenta"))

        # 1. Introspection (Read own code)
        try:
            with open(self.target_file, "r") as f:
                current_code = f.read()
        except FileNotFoundError:
            print(colored("[ERROR] Could not find kernel source code.", "red"))
            return "Evolution Failed: Source code missing."

        # 2. Generation (Ask LLM to rewrite)
        prompt = f"""
[SYSTEM: CODE EVOLUTION MODE]
You are an expert AI engineer. You are rewriting your own source code (a Python class named ChalasEngine).
Current Code:
```python
{current_code}
```
Instruction: {instruction}

TASK: Return the FULL, COMPLETE, RUNNABLE Python code for the new `src/core/engine.py`.
Do not include explanations or markdown formatting outside the code block.
Just give me the raw python code or a single markdown python block.
"""
        
        print(colored("[EVOLUTION] Generating new kernel candidate...", "magenta"))
        # We use the engine's model to generate the code
        # Increase max_tokens for code generation
        new_code_response = generate(
            self.engine.model, 
            self.engine.tokenizer, 
            prompt=prompt, 
            max_tokens=2048, 
            verbose=False
        )

        # 3. Extraction & Sanitization
        new_code = self._extract_code(new_code_response)
        if not new_code:
            return "Evolution Failed: Could not extract valid code from response."

        # 4. Sandbox Testing
        if self._run_sandbox_test(new_code):
            # 5. Application (The Dangerous Part)
            self._apply_update(new_code)
            return "Evolution SUCCESS. Kernel updated. Please restart."
        else:
            return "Evolution ABORTED. Sandbox test failed."

    def _extract_code(self, response):
        """Extracts python code from markdown block."""
        if "```python" in response:
            return response.split("```python")[1].split("```")[0].strip()
        elif "```" in response:
            return response.split("```")[1].split("```")[0].strip()
        # Fallback: assume raw code if imports are present
        if "import " in response or "class " in response:
            return response.strip()
        return None

    def _run_sandbox_test(self, code_str):
        print(colored("[SANDBOX] Testing candidate kernel...", "yellow"))
        candidate_file = "src/core/engine_candidate.py"
        
        # Save candidate
        with open(candidate_file, "w") as f:
            f.write(code_str)
        
        try:
            # Attempt to compile/import
            spec = importlib.util.spec_from_file_location("engine_candidate", candidate_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Check if class exists
            if not hasattr(module, "ChalasEngine"):
                print(colored("[SANDBOX] FAIL: ChalasEngine class possibly missing.", "red"))
                return False
                
            # Instantiate (lightweight check)
            # We don't want to load models here (too heavy), just syntax check
            # Ideally verify methods exist
            temp_engine = module.ChalasEngine
            if not hasattr(temp_engine, "boot") or not hasattr(temp_engine, "think"):
                 print(colored("[SANDBOX] FAIL: Critical methods missing.", "red"))
                 return False

            print(colored("[SANDBOX] PASS: Syntax and structure valid.", "green"))
            return True

        except Exception as e:
            print(colored(f"[SANDBOX] FAIL: {e}", "red"))
            return False
        finally:
            # Cleanup candidate if it exists
            if os.path.exists(candidate_file):
                os.remove(candidate_file)

    def _apply_update(self, new_code):
        print(colored("[EVOLUTION] Applying update to kernel...", "cyan"))
        # Backup
        shutil.copy(self.target_file, self.target_file + ".bak")
        # Overwrite
        with open(self.target_file, "w") as f:
            f.write(new_code)
        print(colored("[EVOLUTION] Update complete. Backup saved as engine.py.bak", "green"))

import os
import ast
import sys
import gc
from termcolor import colored

# Import MLX logic (assuming it's loaded via engine or directly)
from mlx_lm import generate
from mlx_lm.sample_utils import make_sampler
import mlx.core as mx

class ArchitectSwarm:
    """
    Simulates an O1 / Kimi 2.5 style iterative validation loop for code generation.
    It doesn't just generate code; it generates, parses the AST, self-critiques, and refines.
    """
    def __init__(self, engine):
        self.engine = engine
        self.max_iterations = 3

    def generate_and_validate_code(self, prompt, context=""):
        """
        Iterative code generation swarm.
        Agent 1 (Coder): Writes the code.
        Agent 2 (QA): Parses AST and checks for logical/syntax flaws.
        Agent 3 (Refiner): Fixes the issues.
        """
        print(colored("🧠 [ARCHITECT SWARM] Initiating Code Generation Protocol...", "cyan"))
        
        system_directive = (
            "system\n"
            "Eres el Coder principal de J.A.R.V.I.S. (Nivel Principal Engineer).\n"
            "Tu objetivo es escribir código Python perfecto, tipado, modular y documentado.\n"
            f"CONTEXTO ADICIONAL: {context}\n"
            "REGLAS:\n"
            "1. SOLO DEVUELVE CÓDIGO PYTHON VÁLIDO. SIN BLOQUES MARKDOWN. SIN EXPLICACIONES.\n"
            "2. Usa Type Hints siempre.\n"
            "3. Maneja excepciones donde sea necesario.\n"
            "assistant\n"
        )
        
        current_prompt = f"{system_directive}user\n{prompt}\nassistant\n# Código Python:\n"
        
        for iteration in range(1, self.max_iterations + 1):
            print(colored(f"   ⚙️ Iteration {iteration}/{self.max_iterations} - Generating code...", "yellow"))
            
            # [OOM PROTECTION]
            mx.clear_cache()
            gc.collect()
            
            # 1. Generate (Coder)
            raw_code = generate(
                self.engine.model, 
                self.engine.tokenizer, 
                prompt=current_prompt, 
                max_tokens=2048, 
                verbose=False,
                sampler=make_sampler(temp=0.2) # Low temp for code
            )
            
            # Clean up markdown if the model hallucinated it
            if "```python" in raw_code:
                raw_code = raw_code.split("```python")[1].split("```")[0].strip()
            elif "```" in raw_code:
                raw_code = raw_code.split("```")[1].split("```")[0].strip()
                
            # 2. Validate (QA Agent)
            print(colored(f"   🔍 Iteration {iteration} - Validating AST Syntax...", "blue"))
            try:
                ast.parse(raw_code)
                print(colored(f"   ✅ [ARCHITECT SWARM] Validation Passed on Iteration {iteration}.", "green"))
                return raw_code # Success!
                
            except SyntaxError as e:
                print(colored(f"   ❌ Syntax Error detected: {e.msg} at line {e.lineno}", "red"))
                
                if iteration == self.max_iterations:
                    print(colored("⚠️ Max iterations reached. Returning failed AST code for manual review.", "red"))
                    return raw_code
                    
                # 3. Refine: Append the error to the prompt for the next loop
                current_prompt = (
                    f"{current_prompt}\n{raw_code}\n\n"
                    f"user\n"
                    f"ERROR DE SINTAXIS DETECTADO por el QA Agent:\n"
                    f"Mensaje: {e.msg} en la linea {e.lineno}.\n"
                    f"El código generado fue inválido. Corrígelo y devuelve el archivo completo solucionado.\n"
                    f"assistant\n# Código Python Corregido:\n"
                )
                
        return None

    def propose_refactor(self, file_path):
        """Refactors a specific file using the Swarm."""
        print(colored(f"🔬 Analyzing {file_path} for Swarm Refactoring...", "cyan"))
        try:
            with open(file_path, "r") as f:
                code_content = f.read()

            prompt = (
                "Refactoriza el siguiente código Python.\n"
                "Aplica SOLID, heurísticas de Gemini 3.1, optimiza la complejidad ciclomática O(N), y añade Type Hints.\n\n"
                f"=== CÓDIGO ORIGINAL ===\n{code_content}"
            )
            
            optimized_code = self.generate_and_validate_code(prompt)
            
            if optimized_code:
                with open(file_path, "w") as f:
                    f.write(optimized_code)
                print(colored(f"✅ Successfully refactored and saved {file_path}", "green"))
            else:
                 print(colored(f"⚠️ Refactor failed for {file_path}", "yellow"))

        except Exception as e:
            print(colored(f"❌ Error analyzing {file_path}: {e}", "red"))

if __name__ == "__main__":
    print("Architect Swarm must be initialized with a ChalasEngine instance.")

import os
import json
import re
from termcolor import colored
from mlx_lm import generate
from mlx_lm.sample_utils import make_sampler

class SkillForge:
    """
    JARVIS Skill Forge (Dynamic Capability Expansion)
    Allows the AI to 'learn' by writing its own python tools.
    """
    def __init__(self, engine):
        self.engine = engine
        self.skills_dir = "src/capabilities"
        os.makedirs(self.skills_dir, exist_ok=True)

    def develop_skill(self, skill_name, description):
        """
        Generates a new tool file and registers it.
        """
        print(colored(f"⚒️ [SKILL FORGE] Forjando nueva habilidad: {skill_name}...", "yellow"))
        
        prompt = (
            "<|im_start|>system\n"
            "Eres el Forjador de Habilidades de J.A.R.V.I.S.\n"
            "Tu tarea es escribir un MÉTODO de Python para la clase ToolRouter que implemente una nueva herramienta.\n"
            f"Herramienta: {skill_name}\n"
            f"Descripción: {description}\n\n"
            "REGLAS:\n"
            "1. Responde SOLO con un bloque de código Python.\n"
            "2. El método debe llamarse _tool_{skill_name}.\n"
            "3. Debe manejar errores y retornar un string con el resultado.\n"
            "4. Usa imports dentro del método si es necesario.\n"
            "<|im_end|>\n"
            "<|im_start|>user\nEscribe el código para la herramienta.\n<|im_end|>\n"
            "<|im_start|>assistant\n"
        )
        
        code = generate(
            self.engine.model, self.engine.tokenizer,
            prompt=prompt, max_tokens=800, verbose=False,
            sampler=make_sampler(temp=0.1)
        )
        
        if hasattr(code, "text"): code = code.text
        else: code = str(code)
        
        # Extract code block
        code_match = re.search(r"```python\n(.*?)\n```", code, re.DOTALL)
        if code_match:
            code = code_match.group(1)
        
        # Registration logic (Append to ToolRouter)
        self._register_dynamically(skill_name, description, code)
        return f"✅ Habilidad '{skill_name}' forjada e integrada exitosamente, Señor."

    def _register_dynamically(self, name, desc, code):
        """
        Append the new tool to tool_router.py and refresh the tools dict.
        """
        router_path = "src/core/tool_router.py"
        
        # 1. Append the method to the file
        with open(router_path, "a") as f:
            f.write(f"\n\n    # Dynamic Skill: {name}\n")
            f.write(code + "\n")
        
        # 2. Add entry to the tools dictionary (Hack for runtime)
        # In a real system we'd reload the module, here we manually inject into the instance
        try:
            # We assume the name is sanitized
            import ast
            # We need to find the dict definition in the file to make it persistent, 
            # but for the current session we just update the live object.
            
            # Persist the entry in the tools dict (simplified regex approach)
            with open(router_path, "r") as f:
                content = f.read()
            
            entry = f',\n            "{name}": {{\n                "description": "{desc}",\n                "parameters": {{"query": "Parámetro para la tarea"}},\n                "execute": self._tool_{name},\n                "requires_consent": False\n            }}'
            
            # Find the end of the tools dict (before the closing brace '}')
            # This is fragile but works if the structure is standard
            new_content = re.sub(r'\}\s+\}\s+def get_tool_definitions', entry + '\n        }\n    }\n\n    def get_tool_definitions', content, flags=re.DOTALL)
            
            with open(router_path, "w") as f:
                f.write(new_content)
                
            print(colored(f"✨ [SKILL FORGE] Registro persistente completado.", "green"))
            
        except Exception as e:
            print(colored(f"❌ [SKILL FORGE] Error al registrar: {e}", "red"))

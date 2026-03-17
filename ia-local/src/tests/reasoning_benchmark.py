import os
import sys
import time
from termcolor import colored

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.engine import ChalasEngine

def run_proactive_benchmark():
    print(colored("🌌 [PHASE 19.3] Proactive Swarm Benchmark: Natural Language Trigger", "cyan", attrs=["bold"]))
    
    # Enforce constraints
    os.environ["SKIP_REASONING"] = "0"
    os.environ["MAX_REASONING_TOKENS"] = "250"
    os.environ["MAX_RESPONSE_TOKENS"] = "600"
    
    try:
        engine = ChalasEngine()
        engine.boot()
        
        # Test: Natural Language Swarm Trigger (No / command)
        print(colored("\n[PROACTIVE TEST]: Autonomous Multi-Agent Selection", "yellow"))
        prompt = "Analiza la seguridad de mis archivos en 'src' y propón una arquitectura robusta para protegerlos. Usa a un experto en seguridad y un arquitecto."
        print(f"Prompt: {prompt}")
        
        # We expect ToolRouter to detect the need for a swarm and deploy it
        response = engine.think(prompt)
        print(f"\nResponse output:\n{response}")
        
        if "REPORTE DE ENJAMBRE AUTÓNOMO" in response:
            print(colored("\nRESULT: PASS (Autonomous Swarm Triggered!)", "green"))
            if "Analista de Ciberseguridad" in response and "Arquitecto Jefe" in response:
                 print(colored("ROLES DETECTED: PASS (Multi-Role selection works!)", "green"))
        else:
            print(colored("\nRESULT: FAIL (Autonomous Swarm NOT triggered)", "red"))

    except Exception as e:
        print(colored(f"BENCHMARK ERROR: {e}", "red"))

if __name__ == "__main__":
    os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
    run_proactive_benchmark()

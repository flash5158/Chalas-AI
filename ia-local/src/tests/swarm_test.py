import os
import sys
from termcolor import colored

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.engine import ChalasEngine

def run_swarm_audit():
    print(colored("🌌 [SWARM AUDIT] Verifying Multi-Agent Intelligence...", "cyan", attrs=["bold"]))
    engine = ChalasEngine()
    engine.boot()
    
    test_cases = [
        {
            "name": "SIMPLE TASK",
            "prompt": "Hola J.A.R.V.I.S., ¿quién eres y qué hora es?",
            "expected_swarm": False
        },
        {
            "name": "COMPLEX MISSION",
            "prompt": "Necesito que realices una investigación profunda sobre las vulnerabilidades de seguridad en infraestructuras de nube híbridas, analices cómo afectaría esto a mi MacBook Air-2 y propongas una arquitectura de defensa multi-capa.",
            "expected_swarm": True
        }
    ]
    
    for test in test_cases:
        print(colored(f"\n[TEST]: {test['name']}", "yellow"))
        print(f"Prompt: {test['prompt']}")
        
        # We don't want to actually execute the tools during the test to save time/VRAM
        # But we want to see if the tool_call is generated.
        # We bypass tool execution by checking the raw response from engine.think
        # Actually, engine.think handles tools. Let's use it and see the output.
        
        response = engine.think(test['prompt'])
        print(f"Response snippet: {response[:200]}...")
        
        has_swarm = "<tool_call>{'name': 'deploy_swarm'" in response or "<tool_call>{\"name\": \"deploy_swarm\"" in response
        
        if has_swarm == test['expected_swarm']:
            print(colored("RESULT: PASS", "green"))
        else:
            print(colored(f"RESULT: FAIL (Expected Swarm: {test['expected_swarm']}, Got: {has_swarm})", "red"))

if __name__ == "__main__":
    os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
    run_swarm_audit()

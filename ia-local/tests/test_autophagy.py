import os
import sys
from termcolor import colored

# Add src to path
sys.path.append(os.path.join(os.getcwd(), "src"))

from core.engine import ChalasEngine

def test_autophagy():
    print(colored("🚀 Testing J.A.R.V.I.S. Autophagy Mechanism...", "cyan"))
    
    engine = ChalasEngine()
    # We don't need to boot the model for a unit test of the logging
    
    # 1. Simulate a Failure
    print("🛠️ Simulating a Kernel Error...")
    engine.autophagy.log_deficiency("User asked to hack the moon", "Hallucination: Tried to use tool 'launch_rocket' which doesn't exist.")
    
    # 2. Trigger Analysis
    print("🧠 Triggering Self-Analysis...")
    result = engine.autophagy.analyze_self()
    
    print(colored("\n[AUTOPHAGY REPORT]:", "magenta"))
    print(result)
    
    if "🧬" in result:
        print(colored("\n✅ Autophagy system is responding and active.", "green"))
    else:
        print(colored("\n❌ Autophagy system failed to generate a report.", "red"))

if __name__ == "__main__":
    test_autophagy()

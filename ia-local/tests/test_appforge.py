import os
import sys
from termcolor import colored

# Add src to path
sys.path.append(os.path.join(os.getcwd(), "src"))

from core.engine import ChalasEngine

def test_appforge():
    print(colored("🚀 Testing J.A.R.V.I.S. AppForge Autonomous Loop...", "cyan"))
    
    engine = ChalasEngine()
    # We don't need to boot the model to test the loop structure, 
    # but the tool needs an engine with swarm and tool_router.
    
    # Mocking execution for testing the structure if necessary, 
    # but let's try a dry run of the initialization
    app_description = "A simple calculator with add and subtract functions."
    
    print(f"🛠️ Initializing AppForge for: {app_description}")
    # Note: Full execution requires the MLX model to be loaded.
    # For this unit test, we'll verify the workspace can be created and the test runner works.
    
    os.makedirs("data/appforge_workspace", exist_ok=True)
    with open("data/appforge_workspace/app.py", "w") as f:
        f.write("def add(a, b): return a + b\n")
    
    with open("data/appforge_workspace/test_app.py", "w") as f:
        f.write("import unittest\nfrom app import add\nclass TestApp(unittest.TestCase):\n    def test_add(self): self.assertEqual(add(1, 2), 3)\n")
    
    print("🔍 Testing the internal test executor...")
    result = engine.app_forge._execute_tests()
    
    if "[SUCCESS]" in result:
        print(colored("✅ AppForge Test Executor passed.", "green"))
    else:
        print(colored(f"❌ AppForge Test Executor failed: {result}", "red"))

if __name__ == "__main__":
    test_appforge()

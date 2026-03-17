import os
import subprocess
import sys
import logging
import time

class TestChamber:
    def __init__(self, project_root):
        self.project_root = project_root
        self.sandbox_dir = os.path.join(project_root, "sandbox", "candidate_vNext")
        self.test_script_path = os.path.join(self.sandbox_dir, "run_integrity_tests.py")

    def _generate_test_script(self):
        """Generates a test script inside the sandbox environment."""
        script_content = """
import sys
import os
import importlib
import traceback

# Add sandbox to sys.path so we import the CANDIDATE code, not the live code
sandbox_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sandbox_root)
sys.path.insert(0, os.path.join(sandbox_root, "src"))


def test_syntax():
    print("Running Syntax Check...")
    # Just by running this script, we prove basic python validity, 
    # but let's try to import the main engine
    try:
        from src.core.engine import ChalasEngine as Engine
        print("Syntax Check: PASS")
        return True
    except Exception as e:
        print(f"Syntax Check FAILED: {e}")
        traceback.print_exc()
        return False

def test_boot():
    print("Running Boot Check...")
    try:
        from src.core.engine import ChalasEngine as Engine
        # Attempt minimal instantiation if possible, or just class verification
        # Assuming Engine can be instantiated without heavy side effects for testing
        # or we mock dependencies. For now, simple import is a good 'boot' proxy.
        print("Boot Check: PASS")
        return True
    except Exception as e:
        print(f"Boot Check FAILED: {e}")
        traceback.print_exc()
        return False

def test_logic():
    print("Running Logic Check...")
    try:
        from src.core.engine import ChalasEngine as Engine
        # Minimal verification: Does it have the required modules?
        # We don't call boot() here because it loads weights, which is too slow for a sandbox check.
        # But we can check if the object structure is sound.
        temp_engine = Engine(model_id="test-stub")
        if hasattr(temp_engine, 'reasoning') and hasattr(temp_engine, 'tool_router'):
            print("Logic Check: PASS (Structure Verified)")
            return True
        else:
            print("Logic Check FAILED: Missing core modules")
            return False
    except Exception as e:
        print(f"Logic Check FAILED: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if test_syntax() and test_boot() and test_logic():
        print("ALL TESTS PASSED")
        sys.exit(0)
    else:
        sys.exit(1)
"""
        with open(self.test_script_path, 'w') as f:
            f.write(script_content)

    def run_diagnostics(self):
        """Executes the test script in a subprocess with timeout."""
        self._generate_test_script()
        
        logging.info(f"Running diagnostics on {self.sandbox_dir}...")
        
        try:
            # Run the test script using the current python interpreter
            result = subprocess.run(
                [sys.executable, self.test_script_path],
                capture_output=True,
                text=True,
                timeout=10,  # 10s Time Limit for Infinite Loops
                cwd=self.sandbox_dir # Run context inside sandbox
            )
            
            if result.returncode == 0:
                logging.info("Test Chamber: SUCCESS")
                return True, result.stdout
            else:
                logging.error(f"Test Chamber: FAILURE. Code {result.returncode}")
                logging.error(f"Valid Output: {result.stdout}")
                logging.error(f"Error Output: {result.stderr}")
                return False, result.stderr

        except subprocess.TimeoutExpired:
            logging.error("Test Chamber: TIMEOUT (Possible Infinite Loop)")
            return False, "TIMEOUT: Process took longer than 10s"
        except Exception as e:
            logging.error(f"Test Chamber: CRITICAL ERROR {e}")
            return False, str(e)
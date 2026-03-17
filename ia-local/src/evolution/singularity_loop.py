import os
import logging
import sys
import time

# Ensure project root is in path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
sys.path.insert(0, project_root)

from src.evolution.code_surgeon import CodeSurgeon
from src.evolution.test_chamber import TestChamber
from src.evolution.the_switch import TheSwitch

def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - SINGULARITY - %(message)s')
    logging.info("Initializing Singularity Loop...")

    surgeon = CodeSurgeon(project_root)
    chamber = TestChamber(project_root)
    switch = TheSwitch(project_root)

    # 1. Prepare Sandbox
    logging.info("Step 1: Cloning to Sandbox...")
    surgeon.prepare_candidate()

    # 2. Apply Evolution (Placeholder for actual AI logic)
    # Ideally, here we would prompt the LLM to generate a patch.
    # For demonstration/bootstrap, we verify integrity without changes first.
    pass 

    # 3. Test
    logging.info("Step 2: Testing Candidate...")
    success, output = chamber.run_diagnostics()

    if success:
        logging.info("Tests Passed. Proceeding to Evolution.")
        # 4. Deploy
        if switch.commit_evolution():
            logging.info("Evolution Successful.")
            switch.restart_system()
        else:
            logging.error("Evolution Aborted during Switch.")
    else:
        logging.warning("Tests Failed. Aborting Evolution.")
        # Clean up
        import shutil
        if os.path.exists(surgeon.sandbox_dir):
            shutil.rmtree(surgeon.sandbox_dir)
        
        # Log Failure
        log_path = os.path.join(project_root, "logs", "failed_evolutions.txt")
        with open(log_path, "a") as f:
            f.write(f"\n--- Failure at {time.ctime()} ---\n")
            f.write(output)

if __name__ == "__main__":
    main()
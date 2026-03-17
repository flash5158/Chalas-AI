import os
import sys
import re
import logging
import time

# Ensure project root is in path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
sys.path.insert(0, project_root)

from src.evolution.code_surgeon import CodeSurgeon
from src.evolution.test_chamber import TestChamber
from src.evolution.the_switch import TheSwitch

def auto_fix_codebase():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - AUTO-REPAIR - %(message)s')
    logging.info("Initializing Auto-Repair Protocol: 'Bare Except' Fixer...")

    surgeon = CodeSurgeon(project_root)
    chamber = TestChamber(project_root)
    switch = TheSwitch(project_root)

    # 1. Prepare Sandbox
    logging.info("Step 1: Cloning to Sandbox...")
    surgeon.prepare_candidate()

    # 2. Identify and Patch Files
    logging.info("Step 2: Performing Surgery...")
    
    # List filtered from DeepScan logs
    targets = [
        "src/server.py",
        "src/memory.py",
        "src/train.py",
        "src/sleep_mode.py",
        "src/core/autophagy.py",
        "src/core/immune_system.py",
        "src/core/memory_persistence.py",
        "src/core/memory_manager.py",
        "src/core/turing_loop.py",
        "src/core/engine_v4.py",
        "src/core/evolution_engine.py",
        "src/core/skill_developer.py",
        "src/core/synaptic_pruner.py",
        "src/core/antigravity.py",
        "src/capabilities/doc_reader.py"
    ]

    patched_count = 0
    
    for relative_path in targets:
        sandbox_path = os.path.join(surgeon.sandbox_dir, relative_path)
        
        if not os.path.exists(sandbox_path):
            logging.warning(f"File not found in sandbox: {sandbox_path}. Skipping.")
            continue
            
        try:
            with open(sandbox_path, 'r') as f:
                content = f.read()
            
            # Regex to find 'except:' ensuring it's not 'except Exception:' etc.
            # Matches 'except' followed immediately by ':' and newline, allowing for whitespace
            # Be careful not to match 'except' inside strings, but simple regex is sufficient for this cleanup
            # Pattern: 
            #   (whitespace) except (whitespace) :
            new_content = re.sub(r'(\s+)except\s*:', r'\1except Exception as e:', content)
            
            if new_content != content:
                # Write back leveraging surgeon (though surgeon.apply_patch expects full content)
                # We can just write directly since we are the 'Surgeon' logic here, 
                # but let's use the surgeon method if strictly following architecture.
                # Surgeon method takes relative path.
                
                surgeon.apply_patch(relative_path, new_content)
                logging.info(f"Patched: {relative_path}")
                patched_count += 1
            else:
                logging.info(f"No bare excepts found in: {relative_path}")
                
        except Exception as e:
            logging.error(f"Failed to patch {relative_path}: {e}")

    if patched_count == 0:
        logging.info("No files needed patching. Evolution complete.")
        return

    logging.info(f"Surgery Complete. {patched_count} files modified.")

    # 3. Test
    logging.info("Step 3: Testing Candidate...")
    success, output = chamber.run_diagnostics()

    if success:
        logging.info("Tests Passed. Proceeding to Evolution.")
        # 4. Deploy
        if switch.commit_evolution():
            logging.info("Evolution Successful. Bare excepts eliminated.")
            # switch.restart_system() # Optional: restart if running as service
    else:
        logging.warning("Tests Failed via Auto-Repair. Aborting.")
        logging.error(output)
        # Clean up
        import shutil
        if os.path.exists(surgeon.sandbox_dir):
            shutil.rmtree(surgeon.sandbox_dir)

if __name__ == "__main__":
    auto_fix_codebase()

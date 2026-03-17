import os
import sys

# [SYSTEM STABILITY] Environment Overrides - MUST BE SET BEFORE ANY IMPORTS
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from dotenv import load_dotenv
load_dotenv()

# Add src to python path to find modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.engine import ChalasEngine
from interface.terminal import TerminalInterface

def boot_os():
    try:
        # 0. Pre-Flight Check (Auto-Scan)
        # We need a temporary engine instance or just the manager to scan files
        # Since scanning just reads python files, we can instantiate AutonomyManager with None 
        # (Though it might need engine if it decides to fix something immediately)
        # For speed, let's do a lightweight scan.
        from core.autonomy import AutonomyManager
        # We delay engine loading to after scan unless scan fails and needs engine to fix.
        # But AutonomyManager needs engine in __init__. 
        # So we load engine first.
        
        # 1. Initialize Kernel
        engine = ChalasEngine()
        engine.boot()
        
        # Run Auto-Scan
        healer = AutonomyManager(engine)
        issues = healer.scan_system()
        if len(issues) > 0:
            print(f"Auto-Scan found {len(issues)} issues. Attempting repairs...")
            healer.auto_fix(issues)
        
        # --- AUTONOMOUS INGESTION PROTOCOL (CRASH SAFETY: DISABLED) ---
        # 1. Check for raw files in library
        library_path = "data/library"
        if os.path.exists(library_path) and len(os.listdir(library_path)) > 0:
             print("Autonomous Protocol: Detecting Library Content...")
             print("Autonomous Protocol: Auto-training disabled for system stability (M2 8GB Safeguard).")
        # -----------------------------------------------------------
        
        # 2. Extract CLI arguments
        args = sys.argv[1:]
        
        # 2. Extract CLI arguments
        args = sys.argv[1:]
        
        # 4. Start User Interface
        if "--no-terminal" not in args:
            interface = TerminalInterface(engine)
            interface.start()
        else:
            print("No services requested. Exiting.")
        
    except Exception as e:
        # 3. Autonomy Protocol (Self-Repair)
        from core.autonomy import AutonomyManager
        # We need to temporarily instantiate engine if not exists to pass to manager
        # (Though manager needs engine for LLM, so we hope engine loaded before crash)
        # If crash happens during engine init, we might be in trouble unless we catch deeper.
        # For now, simplistic approach:
        try:
            # Attempt to recover engine reference if local var exists
            dummy_engine = locals().get('engine')
            if not dummy_engine:
                 dummy_engine = ChalasEngine() # Try fresh init for repair tools
                 dummy_engine.boot()
            
            healer = AutonomyManager(dummy_engine)
            if healer.heal(e):
                print("Rebooting system after repair...")
                boot_os() # Recursive restart
            else:
                print("System could not repair itself. Manual intervention required.")
                sys.exit(1)
        except Exception as deep_crash:
            print(f"CRITICAL FAILURE: Autonomy system also crashed: {deep_crash}")
            sys.exit(1)

if __name__ == "__main__":
    boot_os()
import logging
import os
import sys

class AdaptiveNourishment:
    def __init__(self, project_root):
        self.project_root = project_root

    def nourish(self, score):
        logging.info(f"AdaptiveNourishment: Analyzing Score ({score})...")
        
        if score >= 90:
            logging.info(">> SYSTEM OPTIMAL. No action required.")
            return True
        
        logging.warning(">> DEFICIT DETECTED. Initiating Emergency Training...")
        
        # Trigger real training protocol
        import subprocess
        train_script = os.path.join(self.project_root, "src", "train.py")
        if os.path.exists(train_script):
             logging.info(f"Initiating Autonomous Fine-Tuning via: {train_script}")
             try:
                 subprocess.run([sys.executable, train_script], check=True)
                 logging.info(">> TRAINING COMPLETE. System nourished.")
                 return True
             except Exception as e:
                 logging.error(f">> TRAINING FAILED: {e}")
                 return False
        else:
             logging.error(f"Training script not found at {train_script}!")
             return False
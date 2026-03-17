import os
import shutil
import time
import zipfile
import logging
import sys

class TheSwitch:
    def __init__(self, project_root):
        self.project_root = project_root
        self.backup_dir = os.path.join(project_root, "backups")
        self.sandbox_dir = os.path.join(project_root, "sandbox", "candidate_vNext")
        self.src_dir = os.path.join(project_root, "src")

    def create_backup(self):
        """Creates a zip backup of the current src directory."""
        timestamp = int(time.time())
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
            
        backup_path = os.path.join(self.backup_dir, f"ver_{timestamp}.zip")
        
        logging.info(f"Creating backup: {backup_path}")
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(self.src_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.project_root)
                    zipf.write(file_path, arcname)
        return backup_path

    def commit_evolution(self):
        """Atomic swap: Sandbox -> Production."""
        # 1. Backup
        try:
            self.create_backup()
        except Exception as e:
            logging.error(f"Backup Failed! Aborting Switch. {e}")
            return False

        # 2. Swap
        try:
            logging.info("Initiating Atomic Swap...")
            
            if os.path.exists(self.src_dir):
                shutil.rmtree(self.src_dir)
            
            shutil.copytree(os.path.join(self.sandbox_dir, "src"), self.src_dir)
            
            logging.info("Atomic Swap Complete.")
            
            # 3. Clean Sandbox
            shutil.rmtree(self.sandbox_dir)
            
            return True
            
        except Exception as e:
            logging.critical(f"FATAL ERROR DURING SWAP: {e}")
            return False

    def restart_system(self):
        """Triggers a system restart to load new code."""
        logging.info("Restarting System...")
        print(">> SYSTEM UPGRADE COMPLETE. RESTARTING KERNEL...")
        
        try:
             os.execl(sys.executable, sys.executable, *sys.argv)
        except Exception as e:
             logging.error(f"Failed to restart system automatically: {e}")
             print("Please restart J.A.R.V.I.S. manually to apply updates.")
             sys.exit(0)
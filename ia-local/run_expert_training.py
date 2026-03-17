import os
import sys
import logging
import subprocess

# Setup Paths
current_dir = os.path.dirname(os.path.abspath(__file__))
src_maint = os.path.join(current_dir, "src", "maintenance")
data_raw = os.path.join(current_dir, "data", "training", "code_expert", "raw", "scraped_knowledge.json")
data_proc = os.path.join(current_dir, "data", "training", "code_expert", "processed", "training_data.jsonl")
adapters = os.path.join(current_dir, "adapters_expert")

def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - ORCHESTRATOR - %(message)s')
    print(">>> INITIATING PROJECT ARCHITECT TRAINING <<<")

    # 1. Fetch
    logging.info("Phase 1: Knowledge Acquisition")
    subprocess.run([sys.executable, os.path.join(src_maint, "fetch_coding_knowledge.py"), os.path.dirname(data_raw)])

    # 2. Format
    logging.info("Phase 2: Data Formatting")
    subprocess.run([sys.executable, os.path.join(src_maint, "formatter.py"), data_raw, data_proc])

    # 3. Train
    logging.info("Phase 3: Massive Training")
    subprocess.run([sys.executable, os.path.join(src_maint, "train_architect.py"), data_proc, adapters])

    print(">>> TRAINING CYCLE COMPLETE <<<")
    print(f"Expert Adapters located at: {adapters}")

if __name__ == "__main__":
    main()
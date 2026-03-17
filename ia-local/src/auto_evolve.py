import sys
import subprocess
import time
from core.turing_loop import TuringJudge

def main():
    print("\n🧬 STARTING GENESIS EVOLUTION CYCLE 🧬")
    
    # 1. Ingest & Turing Loop
    print("Stage 1: Internal Criticism (Turing Loop)")
    judge = TuringJudge()
    judge.evaluate_logs()
    
    # 2. Training
    print("Stage 2: Synaptic Update (LoRA)")
    # We call the previously built GymTrainer logic or just direct subprocess
    # Assuming evolution_engine.py exists or we run a simplified command
    if os.path.exists("src/core/evolution_engine.py"):
         subprocess.run([sys.executable, "src/core/evolution_engine.py"])
    else:
        # Fallback simple train command
        subprocess.run([
            sys.executable, "-m", "mlx_lm.lora",
            "--model", "models/chalas-kernel-v1",
            "--data", "data/lora_feed",
            "--train"
        ])

    # 3. Restart
    print("Stage 3: Genesis Reboot")
    print("System is evolving. Please restart 'main.py' manually to load new weights if running permanently.")

if __name__ == "__main__":
    main()
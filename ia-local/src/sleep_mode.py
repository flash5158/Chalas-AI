"""
J.A.R.V.I.S. Sleep Mode v3 — Elite Autonomous Self-Improvement.
Each cycle does REAL work: hunts advanced AI knowledge, trains, prunes, optimizes.
Curriculum: Complex AI Algorithms, Transformers, RLHF, LoRA, Model Compression.
"""
import time
import logging
import sys
import os
import random
import json
import shutil
from termcolor import colored

# Add project paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

# Import all subsystems
from maintenance.deep_scan import DeepScan
from maintenance.audit_fix import auto_fix_codebase
from maintenance.web_hunter import WebHunter
from maintenance.train_oracle import train_oracle
from core.neural_optimizer import NeuralOptimizer
from core.synaptic_pruner import SynapticPruner

# Configure Logging
log_path = os.path.join(os.path.dirname(__file__), "..", "sleep_mode.log")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [SLEEP MODE] - %(message)s',
    handlers=[
        logging.FileHandler(log_path)
    ]
)

JARVIS_BANNER = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🤵🏻‍♂️  J.A.R.V.I.S. SLEEP MODE v3.0                         ║
║   Just A Rather Very Intelligent System                      ║
║                                                              ║
║   [SISTEMA]: En línea. Modo autónomo activado.               ║
║   [MISIÓN]:  Adquisición de conocimiento élite.              ║
║   [ESTADO]:  Operando a plena capacidad, Señor.              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

class SleepMode:
    """
    v3: J.A.R.V.I.S. Elite Self-Training Protocol.
    Phase 1: Immune System (scan + repair code)
    Phase 2: Elite Knowledge Hunting (targeted advanced AI topics)
    Phase 3: Neural Training (convert knowledge to training data + learn)
    Phase 4: Neural Surgery (prune weights, deduplicate data, optimize RAM)
    """
    def __init__(self):
        self.scanner = DeepScan("src")
        self.hunter = WebHunter()
        self.optimizer = NeuralOptimizer()
        self.pruner = SynapticPruner()
        self.cycles = 0
        self.total_knowledge_hunted = 0
        self.total_neurons_pruned = 0
        self.active = True
        self.cycle_log = []
        
        # ─────────────────────────────────────────────────
        # ADVANCED CURRICULUM — Topics J.A.R.V.I.S. must master
        # ─────────────────────────────────────────────────
        self.advanced_curriculum = [
            # ─────────────────────────────────────────────────
            # ADVANCED ASSISTANT PATTERNS (Claude Code / Clawbot)
            # ─────────────────────────────────────────────────
            "Recursive Agentic Workflows: Implementing Loop-and-Fix logic like Claude Code",
            "Tool-Centric Reasoning: Designing efficient tool-calling sequences for PC control",
            "Clawbot Paradigm: OS-Level Interaction without simulation (Hard Verification)",
            "Systemic Autophagy: Learning from Deficiency Logs to create code patches",
            
            # ─────────────────────────────────────────────────
            # HARDWARE & EFFICIENCY (Apple Silicon M2)
            # ─────────────────────────────────────────────────
            "VRAM Management for 8GB Macs: KV Cache Pruning and Quantization v4",
            "MPS (Metal Performance Shaders) for localized inference speedup",
            "Batch Processing for Swarm Agents to minimize overhead on ARM",
            
            # ─────────────────────────────────────────────────
            # SELF-OPTIMIZATION & CODING MASTERY
            # ─────────────────────────────────────────────────
            "Autonomous Bug Discovery: Fuzzing & Static Analysis in AI Pipelines",
            "Formal Verification: Ensuring Zero-Error code during app generation",
            "Clean Architecture & SOLID: Enforcing strict standards in generated apps",
            "Self-Correction in AI Reasoning Chains: Detecting Hallucinations mid-thought",
            "Design Patterns for High-Performance Native Apps (Swift/Python)",
        ]

    def _log(self, phase, message, color="white"):
        entry = f"[Cycle {self.cycles}][{phase}] {message}"
        self.cycle_log.append(entry)
        logging.info(entry)
        print(colored(entry, color))

    # ─────────────────────────────────────────────────
    # PHASE 1: IMMUNE SYSTEM
    # ─────────────────────────────────────────────────
    def phase_immune(self):
        """Scan codebase for bugs and auto-repair."""
        self._log("IMMUNE", "🩺 Scanning codebase for infections...", "cyan")
        issues = self.scanner.scan()
        
        if isinstance(issues, list) and issues:
            self._log("IMMUNE", f"⚠️ {len(issues)} issues detected. Activating Singularity...", "yellow")
            try:
                auto_fix_codebase()
                self._log("IMMUNE", "✅ Auto-repair complete.", "green")
            except Exception as e:
                self._log("IMMUNE", f"❌ Repair failed: {e}", "red")
        else:
            self._log("IMMUNE", "✅ Codebase healthy. All systems nominal, Señor.", "green")

    # ─────────────────────────────────────────────────
    # PHASE 2: ELITE KNOWLEDGE HUNTING
    # ─────────────────────────────────────────────────
    def phase_hunt(self, offline=False):
        """Actively search the internet for elite AI knowledge OR self-test if offline."""
        if offline:
            self._log("SELF-TEST", "🩺 Running Autonomous Diagnostic Cycle (Offline)...", "cyan")
            try:
                from maintenance.self_test import SelfTester
                
                if not hasattr(self, 'engine') or self.engine is None:
                     self._log("SELF-TEST", "⚡ Booting Kernel for Diagnostics...", "yellow")
                     try:
                         from core.engine import ChalasEngine
                         self.engine = ChalasEngine()
                         self.engine.boot()
                     except Exception as e:
                         self._log("SELF-TEST", f"❌ Engine Boot Failed: {e}", "red")
                         return False

                tester = SelfTester(self.engine)
                success, metrics = tester.run_diagnostics()
                self._log("SELF-TEST", f"📊 Diagnostics: {metrics}", "blue")
                
                if metrics.get("inference_latency", 0) > 5.0:
                     self._log("SELF-TEST", "⚠️ High Latency Detected. Scheduling intensive optimization.", "yellow")
                     self.phase_optimize(intensive=True)
                
                return success
            except Exception as e:
                self._log("SELF-TEST", f"❌ Self-Test Error: {e}", "red")
                return False

        else:
            # ── ONLINE: Elite Curriculum Hunting ──
            target_topic = self.advanced_curriculum[self.cycles % len(self.advanced_curriculum)]
            self._log("HUNTER", f"🎯 Engaging Elite Knowledge Protocol: '{target_topic}'", "cyan")
            try:
                result = self.hunter.hunt(specific_topic=target_topic)
                if result:
                    self.total_knowledge_hunted += 1
                    self._log("HUNTER", f"📥 Elite Knowledge Acquired: {result}", "green")
                    return True
                else:
                    self._log("HUNTER", "⚠️ Primary target miss. Switching to opportunity hunt.", "yellow")
                    result = self.hunter.hunt()
                    if result:
                        self.total_knowledge_hunted += 1
                    return bool(result)
            except Exception as e:
                self._log("HUNTER", f"❌ Hunt failed: {e}", "red")
                return False

    # ─────────────────────────────────────────────────
    # PHASE 3: NEURAL TRAINING
    # ─────────────────────────────────────────────────
    def phase_train(self):
        """Convert acquired knowledge into training data and learn."""
        self._log("TRAINING", "🧠 Converting knowledge to neural pathways...", "blue")
        try:
            train_oracle()
            self._log("TRAINING", "✅ Training cycle complete. Knowledge absorbed.", "green")
        except Exception as e:
            self._log("TRAINING", f"❌ Training error: {e}", "red")

    # ─────────────────────────────────────────────────
    # PHASE 4: NEURAL SURGERY
    # ─────────────────────────────────────────────────
    def phase_optimize(self, intensive=False):
        """Prune weak neurons, deduplicate data, free RAM."""
        self._log("SURGERY", "✂️ Beginning neural optimization...", "blue")
        
        # A. Deduplicate (always)
        try:
            removed = self.optimizer.deduplicate_training_data()
            if removed > 0:
                self._log("SURGERY", f"🧹 Removed {removed} redundant knowledge entries.", "green")
        except Exception as e:
            self._log("SURGERY", f"❌ Dedup error: {e}", "red")
        
        # B. Autophagy (if intensive or random)
        if intensive or random.random() < 0.2:
            try:
                self.pruner.global_autophagy("data/training/oracle.jsonl")
                self._log("SURGERY", "🧬 Autophagy complete (Intensive).", "magenta")
            except Exception as e:
                self._log("SURGERY", f"❌ Autophagy error: {e}", "red")
        
        # C. RAM Cleanup (Aggressive)
        try:
            import mlx.core as mx
            import gc
            mx.clear_cache()
            gc.collect()
            self._log("SURGERY", "🧹 VRAM and RAM cleaned.", "green")
        except Exception as e:
            self._log("SURGERY", f"⚠️ Cache clear failed: {e}", "yellow")

    # ─────────────────────────────────────────────────
    # MAIN DREAM CYCLE
    # ─────────────────────────────────────────────────
    def dream(self, offline=False):
        """One complete cycle of autonomous self-improvement."""
        self.cycles += 1
        self.cycle_log = []
        
        print(colored(f"\n{'='*60}", "magenta"))
        mode_str = "OFFLINE diagnostics" if offline else "ONLINE elite training"
        topic_preview = self.advanced_curriculum[(self.cycles - 1) % len(self.advanced_curriculum)] if not offline else "Self-Test"
        print(colored(f"🤵🏻‍♂️ J.A.R.V.I.S. REM CYCLE {self.cycles} [{mode_str}] — {time.strftime('%H:%M:%S')}", "magenta", attrs=["bold"]))
        print(colored(f"   📚 Current Objective: {topic_preview}", "cyan"))
        print(colored(f"{'='*60}", "magenta"))
        
        # Phase 1: Check health
        self.phase_immune()
        
        # Phase 2: Hunt OR Self-Test
        found_new = self.phase_hunt(offline=offline)
        
        # Phase 3: Train (only if online knowledge found)
        if not offline and (found_new or self.cycles % 3 == 0):
            self.phase_train()
        
        # Phase 4: Optimize
        self.phase_optimize()
        
        # Summary
        print(colored(f"\n{'─'*60}", "magenta"))
        print(colored(f"🤵🏻‍♂️ Cycle {self.cycles} Complete. Total Knowledge Hunted: {self.total_knowledge_hunted}", "magenta"))
        print(colored(f"{'─'*60}", "magenta"))

    # ─────────────────────────────────────────────────
    # RUN LOOP
    # ─────────────────────────────────────────────────
    def run(self, offline=False):
        print(JARVIS_BANNER)
        if offline:
             print(colored("   Misión: Self-Test → Auto-Fix → Optimize → 0 Crashes", "green"))
        else:
             print(colored("   Misión: Hunt Elite AI Knowledge → Train → Optimize → Repeat", "cyan"))
        print(colored("   Presione Ctrl+C para despertar al sistema.\n", "white"))
             
        try:
            while self.active:
                self.dream(offline=offline)
                sleep_time = random.randint(10, 30) if offline else random.randint(30, 60)
                # ULTRA-ROBUST COUNTDOWN (In-place edit, Hide cursor, Width-aware)
                sys.stdout.write("\x1b[?25l") # Hide cursor
                try:
                    for remaining in range(sleep_time, 0, -1):
                        term_width = shutil.get_terminal_size().columns
                        bar_len = min(20, term_width - 30) # Dynamic bar length
                        if bar_len < 5: bar_len = 0 # No bar if too narrow
                        
                        filled = int(bar_len * (sleep_time - remaining) / sleep_time) if bar_len > 0 else 0
                        bar = ("[" + "█" * filled + "░" * (bar_len - filled) + "]") if bar_len > 0 else ""
                        
                        mins, secs = divmod(remaining, 60)
                        time_str = f"{mins:02d}:{secs:02d}" if mins > 0 else f"{secs}s"
                        
                        # Use ASCII characters for the bar if ANSI issues persist
                        output = f"  ⏳ Next cycle in {time_str}  {bar}"
                        
                        # Pad with spaces to terminal width to overwrite perfectly
                        clean_line = f"\r{output}".ljust(term_width - 1)
                        sys.stdout.write(clean_line[:term_width-1]) 
                        sys.stdout.flush()
                        time.sleep(1)
                finally:
                    # Final cleanup: Clear line and show cursor
                    sys.stdout.write(f"\r{' ' * (shutil.get_terminal_size().columns - 1)}\r")
                    sys.stdout.write("\x1b[?25h") # Show cursor
                    sys.stdout.flush()
        except KeyboardInterrupt:
            print(colored(f"\n☀️ Buenos días, Señor. Se completaron {self.cycles} ciclos de mejora autónoma.", "yellow"))
            print(colored(f"   Conocimiento adquirido: {self.total_knowledge_hunted} archivos.", "green"))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="Run in offline self-maintenance mode")
    args = parser.parse_args()
    
    ai_sleep = SleepMode()
    try:
        ai_sleep.run(offline=args.offline)
    except Exception as e:
        print(colored(f"CRITICAL SLEEP ERROR: {e}", "red"))
        import traceback
        traceback.print_exc()
from core.engine import ChalasEngine
from termcolor import colored
import sys
import os

# Import Capabilities
try:
    from capabilities.document_generator import DocumentGenerator
except ImportError:
    DocumentGenerator = None

try:
    from capabilities.doc_reader import DocumentReader
except ImportError:
    DocumentReader = None

try:
    from capabilities.vision import VisionEye
except Exception: # Vision Eye is currently very broken, catching generic Exception
    VisionEye = None

class TerminalInterface:
    def __init__(self, engine):
        self.engine = engine
        self.doc_gen = DocumentGenerator() if DocumentGenerator else None
        self.doc_reader = DocumentReader() if DocumentReader else None
        self.vision = VisionEye() if VisionEye else None
        
        # Register consent callback in engine's tool router
        if hasattr(self.engine, 'tool_router'):
            self.engine.tool_router.consent_callback = self.request_consent

    def start(self):
        print(colored("\n" + "="*40, "green", attrs=['bold']))
        print(colored("   CHALAS AI v1.0 (GOD MODE ACTIVE)   ", "white", "on_green", attrs=['bold']))
        print(colored("="*40, "green", attrs=['bold']))
        
        while True:
            try:
                user_input = input(colored("\nJAIME > ", "blue", attrs=['bold']))
                
                if user_input.lower().startswith("/evolve"):
                    instruction = user_input[7:].strip()
                    if not instruction:
                        print(colored("Usage: /evolve <instruction>", "yellow"))
                        continue
                    
                    # Lazy load evolution manager to avoid circular imports if any
                    from core.evolution import EvolutionManager
                    evolver = EvolutionManager(self.engine)
                    
                    result = evolver.attempt_evolution(instruction)
                    print(colored(f"\n{result}", "cyan"))
                    if "SUCCESS" in result:
                        print(colored("Rebooting recommended.", "yellow"))
                        sys.exit(0)
                    continue

                if user_input.lower() == "/scan":
                    from core.autonomy import AutonomyManager
                    healer = AutonomyManager(self.engine)
                    healer.scan_system()
                    continue

                # --- MULTIMODAL COMMANDS ---
                if user_input.lower().startswith("/pdf "):
                    content = user_input[5:].strip()
                    if self.doc_gen:
                        print(self.doc_gen.generate_pdf(content))
                    else:
                        print(colored("Document Generator is currently disabled or missing dependencies.", "red"))
                    continue
                
                if user_input.lower().startswith("/docx "):
                    content = user_input[6:].strip()
                    if self.doc_gen:
                        print(self.doc_gen.generate_docx(content))
                    else:
                        print(colored("Document Generator (DOCX) is currently disabled or missing dependencies.", "red"))
                    continue

                if user_input.lower().startswith("/imagine "):
                    print(colored("Image Generation is permanently disabled.", "red"))
                    continue
                
                if user_input.lower().startswith("/read "):
                    path = user_input[6:].strip()
                    # If it's an image, use Vision
                    if path.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                        if self.vision:
                            print(colored("Analyzing image...", "magenta"))
                            description = self.vision.analyze_image(path)
                            print(colored(f"[VISION]: {description}", "cyan"))
                            # Add to context
                            self.engine.memory.add_interaction("User uploaded image", description)
                        else:
                            print(colored("Vision Eye is currently disabled or broken.", "red"))
                    else:
                        content = self.engine.code_awareness.read_file(path)
                        print(colored(f"[READ]:\n{content[:500]}...\n(Truncated for display)", "green"))
                        self.engine.memory.add_interaction(f"User uploaded {path}", content)
                    continue

                if user_input.lower().startswith("/edit "):
                    try:
                        # Multi-line edit support
                        print(colored("Enter content to write (Type 'END' on a new line to finish):", "yellow"))
                        lines = []
                        while True:
                            line = input()
                            if line.strip() == "END":
                                break
                            lines.append(line)
                        content = "\n".join(lines)
                        
                        path = user_input[6:].strip()
                        result = self.engine.code_awareness.write_file_patch(path, content)
                        print(colored(result, "cyan"))
                    except Exception as e:
                        print(colored(f"Edit failed: {e}", "red"))
                    continue

                if user_input.lower() == "/train":
                    print(colored("Initializing Self-Training (LoRA Fine-Tuning)...", "magenta"))
                    try:
                        # Run training script in subprocess to avoid memory issues
                        import subprocess
                        subprocess.run([sys.executable, "src/train.py"], check=True)
                        print(colored("Training Complete. New knowledge integrated.", "green"))
                    except Exception as e:
                         print(colored(f"Training failed: {e}", "red"))
                    continue

                if user_input.lower() == "/optimize":
                    print(colored("Running System Optimization...", "cyan"))
                    import gc
                    import mlx.core as mx
                    mx.clear_cache()
                    gc.collect()
                    print(colored("Memory Optimized (GC + Metal Cache Cleared).", "green"))
                    continue

                # --- AUTO-TRAIN INTENT ---
                # Detects "aprende <file>" or "entrena con <file>"
                if user_input.lower().startswith(("aprende ", "entrena con ", "learn from ", "train on ")):
                    target = user_input.split(" ", 1)[1].strip()
                    print(colored(f"Auto-Learning Protocol Initiated for: {target}", "cyan"))
                    
                    # 1. Read Content
                    content = ""
                    try:
                        if os.path.exists(target):
                             content = self.engine.code_awareness.read_file(target)
                             print(colored(f"Ingested {len(content)} chars from {target}.", "green"))
                        else:
                             # Assume it's raw text if file not found? No, user said "algo" (something).
                             # If not file, treat as direct knowledge.
                             content = target
                             print(colored("Ingested raw knowledge string.", "green"))
                        
                        # 2. Save to Library (for training persistence)
                        import time
                        lib_path = f"data/library/autolearn_{int(time.time())}.txt"
                        if not os.path.exists("data/library"): os.makedirs("data/library")
                        with open(lib_path, "w") as f:
                            f.write(content)
                        
                        # 3. Trigger Training IMMEDIATELY
                        print(colored("Executing Neural Adaptation (Fine-Tuning)...", "magenta"))
                        import subprocess
                        subprocess.run([sys.executable, "src/train.py"], check=True)
                        print(colored("SUCCESS: Knowledge integrated into Neural Weights.", "green", attrs=['bold']))
                        continue
                        
                    except Exception as e:
                        print(colored(f"Auto-Train Failed: {e}", "red"))
                        continue
                # ---------------------------

                if user_input.lower() in ["/exit", "exit"]:
                    print(colored("Shutting down kernel...", "red"))
                    sys.exit(0)
                
                # Show "Thinking..." indicator
                print(colored("Thinking...", "yellow"), end="\r")
                
                response = self.engine.think(user_input)
                
                # Clear thinking line
                print(" " * 20, end="\r")
                print(colored(f"CHALAS AI > {response}", "green"))
                
            except EOFError:
                print(colored("\nEOF Detected. Shutting down.", "red"))
                break
            except KeyboardInterrupt:
                print("\nInterrupted.")
                break
            except Exception as e:
                print(colored(f"KERNEL PANIC: {e}", "red"))
                import traceback
                traceback.print_exc()

    def request_consent(self, tool_name, args):
        """
        Intelligently asks for permission or auto-approves based on risk.
        """
        # 1. Terminal Command Risk Analysis
        if tool_name == "execute_terminal_command":
            cmd = args.get("command", "").lower()
            dangerous_patterns = ["rm ", "sudo ", "chmod ", "chown ", "mv ", ">", ">>", "kill ", "pkill ", "dd ", "mkfs"]
            
            is_dangerous = any(p in cmd for p in dangerous_patterns)
            
            if not is_dangerous:
                # Auto-approve safe diagnostic/read-only commands
                return True

        # 2. Manual Consent for anything else marked as True in ToolRouter
        print(colored(f"\n⚠️ [AUTORIZACIÓN REQUERIDA]", "yellow", attrs=['bold']))
        print(colored(f"Acción: {tool_name}", "white"))
        print(colored(f"Parámetros: {args}", "white"))
        confirm = input(colored("¿Autoriza esta ejecución? (s/n): ", "yellow")).strip().lower()
        return confirm == 's'

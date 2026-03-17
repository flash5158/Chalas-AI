#!/usr/bin/env python3
"""
PROJECT LAZARUS - RESCUE BOOT
Standalone emergency script. Does NOT import from src/core/.
Purpose: Diagnose crashes and load the model in safe mode.

Usage:  python rescue_boot.py
"""

import os
import sys
import gc
import time
import platform
import subprocess
import traceback
from datetime import datetime

# -------------------------------------------------------------------
#  CONSTANTS
# -------------------------------------------------------------------

CRASH_LOG = "crash_log.txt"

LOCAL_MODELS = [
    "models/chalas-kernel-v1-q4",
    "models/chalas-kernel-v1-fused-r2",
    "models/chalas-kernel-v1-fused",
    "models/chalas-kernel-v1",
]

HF_FALLBACK_MODEL = "Qwen/Qwen2.5-7B-Instruct-4bit"
MIN_RAM_GB = 8

# ChatML tag constants (using concatenation to avoid tooling issues)
IM_START = "<" + "|im_start|" + ">"
IM_END = "<" + "|im_end|" + ">"
PIPE_END = "<" + "|end|" + ">"

# -------------------------------------------------------------------
#  PHASE 0: CRASH LOG WRITER
# -------------------------------------------------------------------

def log_crash(error_msg, tb):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sep = "=" * 72
    entry = f"\n{sep}\nCRASH @ {timestamp}\n{sep}\nError: {error_msg}\n\nFull Traceback:\n{tb}\n{sep}\n"
    try:
        with open(CRASH_LOG, "a") as f:
            f.write(entry)
        print(f"  [LOG] Crash details saved to {CRASH_LOG}")
    except Exception as e:
        print(f"  [WARN] Could not write crash log: {e}")


# -------------------------------------------------------------------
#  PHASE 1: HARDWARE DIAGNOSTIC
# -------------------------------------------------------------------

def get_free_ram_gb():
    try:
        import psutil
        return round(psutil.virtual_memory().available / (1024 ** 3), 2)
    except ImportError:
        pass
    if platform.system() == "Darwin":
        try:
            result = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=5)
            lines = result.stdout.strip().split("\n")
            page_size = 16384
            if "page size of" in lines[0]:
                page_size = int(lines[0].split("page size of")[1].strip().split()[0])
            stats = {}
            for line in lines[1:]:
                if ":" in line:
                    key, val = line.split(":", 1)
                    val = val.strip().rstrip(".")
                    try:
                        stats[key.strip()] = int(val)
                    except ValueError:
                        pass
            free_pages = stats.get("Pages free", 0) + stats.get("Pages speculative", 0)
            inactive_pages = stats.get("Pages inactive", 0)
            free_bytes = (free_pages + inactive_pages) * page_size
            return round(free_bytes / (1024 ** 3), 2)
        except Exception:
            pass
    return -1


def get_total_ram_gb():
    try:
        import psutil
        return round(psutil.virtual_memory().total / (1024 ** 3), 2)
    except ImportError:
        pass
    if platform.system() == "Darwin":
        try:
            result = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, timeout=5)
            return round(int(result.stdout.strip()) / (1024 ** 3), 2)
        except Exception:
            pass
    return -1


def run_hardware_diagnostic():
    print("\n" + "-" * 60)
    print("  PHASE 1: HARDWARE DIAGNOSTIC")
    print("-" * 60)
    print(f"  OS         : {platform.system()} {platform.release()}")
    print(f"  Machine    : {platform.machine()}")
    print(f"  Python     : {sys.version.split()[0]}")

    is_apple_silicon = platform.machine() == "arm64" and platform.system() == "Darwin"
    if is_apple_silicon:
        print("  Chip       : Apple Silicon (Unified Memory)")
    else:
        print(f"  Chip       : {platform.processor()} (WARNING: MLX needs Apple Silicon)")

    total_ram = get_total_ram_gb()
    free_ram = get_free_ram_gb()
    if total_ram > 0:
        print(f"  Total RAM  : {total_ram} GB")
    if free_ram > 0:
        print(f"  Free RAM   : {free_ram} GB")
    else:
        print("  Free RAM   : Unknown (install psutil for accurate reading)")

    if 0 < free_ram < MIN_RAM_GB:
        print()
        print("  !!! FATAL WARNING !!!")
        print(f"  Only {free_ram} GB free RAM. Minimum required: {MIN_RAM_GB} GB.")
        print("  The model WILL crash. Close other apps and retry.")
        print()
        user_choice = input("  Continue anyway? (y/N): ").strip().lower()
        if user_choice != "y":
            print("  Aborted. Free up memory and try again.")
            sys.exit(1)
    else:
        status = "OK" if free_ram >= MIN_RAM_GB else "Unknown (proceeding)"
        print(f"  RAM Status : {status}")
    print()
    return True


# -------------------------------------------------------------------
#  PHASE 2: MLX CACHE CLEANUP
# -------------------------------------------------------------------

def clean_mlx_cache():
    print("-" * 60)
    print("  PHASE 2: CLEANING MLX CACHE & GARBAGE COLLECTION")
    print("-" * 60)

    gc.collect()
    print("  [OK] Python garbage collector: cleared")

    try:
        import mlx.core as mx
        mx.clear_cache()
        print("  [OK] mlx.core.clear_cache(): done")
        if hasattr(mx, "metal"):
            mx.metal.clear_cache()
            print("  [OK] mlx.core.metal.clear_cache(): done")
        else:
            print("  [INFO] mx.metal not available (older MLX version)")
    except ImportError:
        print("  [FATAL] MLX not installed! Install with: pip install mlx mlx-lm")
        sys.exit(1)
    except Exception as e:
        print(f"  [WARN] MLX cache clear warning: {e}")
    print()


# -------------------------------------------------------------------
#  PHASE 3: SAFE MODEL LOADER
# -------------------------------------------------------------------

def find_local_model():
    for model_path in LOCAL_MODELS:
        if os.path.isdir(model_path):
            contents = os.listdir(model_path)
            has_weights = any(f.endswith((".safetensors", ".npz", ".gguf")) for f in contents)
            has_config = "config.json" in contents
            if has_weights and has_config:
                return model_path
            else:
                print(f"  [WARN] {model_path} exists but appears incomplete")
    return None


def load_model_safe():
    print("-" * 60)
    print("  PHASE 3: SAFE MODEL LOADER")
    print("-" * 60)

    local_path = find_local_model()
    if local_path:
        print(f"  [FOUND] Local model: {local_path}")
    else:
        print("  [MISS] No valid local model found!")
        print(f"         Searched: {', '.join(LOCAL_MODELS)}")

    try:
        from mlx_lm import load

        if local_path:
            print(f"  [LOAD] Loading '{local_path}' ...")
            start = time.time()
            model, tokenizer = load(local_path)
            elapsed = round(time.time() - start, 2)
            print(f"  [OK] Model loaded successfully in {elapsed}s!")
            return model, tokenizer
        else:
            raise FileNotFoundError("No local model directory found.")

    except Exception as e:
        error_msg = str(e)
        tb = traceback.format_exc()
        print(f"\n  [FAIL] LOCAL MODEL LOAD FAILED: {error_msg}")
        log_crash(f"Local model load failed: {error_msg}", tb)

        print()
        print("  The local model failed to load (likely corrupted).")
        print(f"  Fallback available: {HF_FALLBACK_MODEL}")
        print("  This model is ~4GB and already optimized for 4-bit.")
        print()

        choice = input("  Download clean model from HuggingFace? (y/N): ").strip().lower()
        if choice == "y":
            try:
                print(f"\n  [DOWNLOAD] Fetching {HF_FALLBACK_MODEL} ...")
                start = time.time()
                from mlx_lm import load
                model, tokenizer = load(HF_FALLBACK_MODEL)
                elapsed = round(time.time() - start, 2)
                print(f"  [OK] HuggingFace model loaded in {elapsed}s!")
                return model, tokenizer
            except Exception as e2:
                error_msg2 = str(e2)
                tb2 = traceback.format_exc()
                print(f"\n  [FATAL] HUGGINGFACE DOWNLOAD ALSO FAILED: {error_msg2}")
                log_crash(f"HuggingFace fallback failed: {error_msg2}", tb2)
                print("  All recovery options exhausted. Check crash_log.txt.")
                sys.exit(1)
        else:
            print("  Aborted. Check crash_log.txt for error details.")
            sys.exit(1)


# -------------------------------------------------------------------
#  PHASE 4: STANDALONE CHAT ENGINE (No src/core imports)
# -------------------------------------------------------------------

class RescueChatEngine:
    """
    Minimal standalone chat engine.
    Zero dependencies on src/core/engine.py, autonomy.py, evolution.py.
    """

    SYSTEM_PROMPT = (
        "You are Chalas AI, a local AI assistant running on Apple Silicon. "
        "You are running in RESCUE MODE because the normal boot sequence failed. "
        "Be helpful, concise, and direct. Respond in the same language the user "
        "writes in. If the user writes in Spanish, respond in Spanish."
    )

    def __init__(self, model, tokenizer):
        self.model = model
        self.tokenizer = tokenizer
        self.history = []
        self.max_history = 6

    def _build_prompt(self, user_input):
        messages = [{"role": "system", "content": self.SYSTEM_PROMPT}]
        for turn in self.history[-self.max_history:]:
            messages.append({"role": "user", "content": turn["user"]})
            messages.append({"role": "assistant", "content": turn["assistant"]})
        messages.append({"role": "user", "content": user_input})

        # Use tokenizer's chat template if available
        if hasattr(self.tokenizer, "apply_chat_template"):
            try:
                return self.tokenizer.apply_chat_template(
                    messages, tokenize=False, add_generation_prompt=True
                )
            except Exception:
                pass

        # Manual ChatML fallback
        parts = []
        for msg in messages:
            parts.append(f"{IM_START}{msg['role']}\n{msg['content']}{IM_END}")
        parts.append(f"{IM_START}assistant\n")
        return "\n".join(parts)

    def chat(self, user_input):
        """Generate a response with full error trapping."""
        import mlx.core as mx

        try:
            mx.clear_cache()
            if hasattr(mx, "metal"):
                mx.metal.clear_cache()
            gc.collect()

            prompt = self._build_prompt(user_input)

            from mlx_lm import generate
            from mlx_lm.sample_utils import make_sampler

            sampler = make_sampler(temp=0.7, top_p=0.9)
            response = generate(
                self.model,
                self.tokenizer,
                prompt=prompt,
                max_tokens=1024,
                verbose=False,
                sampler=sampler,
            )

            # Clean response of ChatML artifacts
            response = response.strip()
            for tag in [IM_END, IM_START, PIPE_END]:
                response = response.replace(tag, "")
            response = response.strip()

            # Save to history
            self.history.append({"user": user_input, "assistant": response})
            if len(self.history) > self.max_history:
                self.history.pop(0)

            # Post-generation cleanup
            mx.clear_cache()
            gc.collect()

            return response

        except MemoryError:
            mx.clear_cache()
            if hasattr(mx, "metal"):
                mx.metal.clear_cache()
            gc.collect()
            return "[RESCUE] VRAM overflow detected. Memory cleared. Try a shorter question."

        except Exception as e:
            error_msg = str(e)
            tb = traceback.format_exc()
            log_crash(f"Generation error: {error_msg}", tb)
            return f"[RESCUE] Generation error: {error_msg}. Details saved to {CRASH_LOG}."


# -------------------------------------------------------------------
#  PHASE 5: MAIN — INTERACTIVE RESCUE REPL
# -------------------------------------------------------------------

def main():
    print()
    print("=" * 60)
    print("   PROJECT LAZARUS — RESCUE BOOT")
    print("   Emergency standalone model loader")
    print("   Type 'exit' or 'quit' to leave")
    print("   Type '/diag' to re-run hardware diagnostic")
    print("   Type '/clear' to clear conversation history")
    print("=" * 60)

    # Phase 1: Hardware check
    run_hardware_diagnostic()

    # Phase 2: Clean MLX caches
    clean_mlx_cache()

    # Phase 3: Load model (with crash protection)
    model, tokenizer = load_model_safe()

    # Phase 4: Start chat engine
    print()
    print("-" * 60)
    print("  PHASE 4: RESCUE CHAT ENGINE ONLINE")
    print("-" * 60)
    print("  Model loaded. You can chat now.")
    print("  Type 'exit' to quit, '/diag' for diagnostics.")
    print("-" * 60)
    print()

    engine = RescueChatEngine(model, tokenizer)

    while True:
        try:
            user_input = input("YOU > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Goodbye.")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "/exit", "/quit"):
            print("  Shutting down rescue mode. Goodbye.")
            break
        if user_input.lower() == "/diag":
            run_hardware_diagnostic()
            continue
        if user_input.lower() == "/clear":
            engine.history.clear()
            print("  [RESCUE] Conversation history cleared.")
            continue

        print("  [Generating...]")
        response = engine.chat(user_input)
        print(f"\nCHALAS AI (RESCUE) > {response}\n")

    # Final cleanup
    gc.collect()
    try:
        import mlx.core as mx
        mx.clear_cache()
        if hasattr(mx, "metal"):
            mx.metal.clear_cache()
    except Exception:
        pass

    print("  [RESCUE] All resources released. Safe to exit.")


if __name__ == "__main__":
    main()

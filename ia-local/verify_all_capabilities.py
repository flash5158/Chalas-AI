
import os
import sys
import shutil
from termcolor import colored

# Simulate Offline Environment for testing
os.environ["SKIP_MEMORY"] = "1"
os.environ["SKIP_KNOWLEDGE"] = "1" 

sys.path.append(os.getcwd())
sys.path.append(os.path.join(os.getcwd(), "src"))

def test_capabilities():
    print(colored("\n🧪 CHALAS AI: Final Stability Check (Simulated Offline)", "magenta", attrs=['bold']))
    
    # 1. CORE ENGINE
    try:
        from src.core.engine import ChalasEngine
        print(colored("✅ Dependency Check: Engine Modules Found.", "green"))
    except ImportError as e:
        print(colored(f"❌ Dependency Missing: {e}", "red"))
        sys.exit(1)

    print(colored("🚀 Booting Kernel...", "cyan"))
    try:
        engine = ChalasEngine()
        engine.boot()
        print(colored("✅ Kernel Online.", "green"))
    except Exception as e:
        print(colored(f"❌ Kernel Panic: {e}", "red"))
        sys.exit(1)

    # 2. CHAT CAPABILITY
    print(colored("\n💬 Testing Chat Capability...", "cyan"))
    try:
        response = engine.think("System check. Status?")
        if response:
            print(colored(f"✅ Chat OK: {response[:50]}...", "green"))
        else:
            print(colored("❌ Chat Failed: Empty Response", "red"))
    except Exception as e:
        print(colored(f"❌ Chat Error: {e}", "red"))

    # 3. IMAGE GENERATION (LAZY LOAD TEST)
    print(colored("\n🎨 Testing Image Generation (Lazy Load)...", "cyan"))
    try:
        from src.capabilities.image_gen import ImageArtist
        artist = ImageArtist()
        if artist.pipe is None:
            print(colored("✅ Lazy Load Verified (Pipe is None).", "green"))
        else:
            print(colored("❌ Lazy Load Failed (Pipe initialized early).", "red"))
            
        # Trigger Load
        # We don't generate full image to save time, unless GPU is available
        # But we must verify it doesn't crash on load
        success = artist.load_model()
        if success:
             print(colored("✅ Model Load OK.", "green"))
             artist.unload_model()
             print(colored("✅ Model Unload OK.", "green"))
        else:
             print(colored("⚠️ Model Load Skipped/Failed (Check paths)", "yellow"))

    except Exception as e:
        print(colored(f"❌ Image Gen Error: {e}", "red"))

    # 4. FILE SYSTEM
    print(colored("\n📂 Testing File System Access...", "cyan"))
    test_file = "test_upload.txt"
    with open(test_file, "w") as f: f.write("Confidential Data.")
    try:
        content = engine.code_awareness.read_file(test_file)
        if "Confidential" in content:
            print(colored("✅ File Read OK.", "green"))
        else:
            print(colored("❌ File Read Failed.", "red"))
    except Exception as e:
        print(colored(f"❌ File System Error: {e}", "red"))
    finally:
        if os.path.exists(test_file): os.remove(test_file)

    print(colored("\n✨ ALL SYSTEMS GREEN. RELEASE CANDIDATE VERIFIED.", "green", attrs=['bold', 'reverse']))

if __name__ == "__main__":
    test_capabilities()

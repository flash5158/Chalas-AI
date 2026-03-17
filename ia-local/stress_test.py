
import time
import sys
import os
sys.path.append(os.getcwd())
sys.path.append(os.path.join(os.getcwd(), "src"))

# Mock Environment
os.environ["SKIP_MEMORY"] = "1"
os.environ["SKIP_KNOWLEDGE"] = "1" 

from src.capabilities.image_gen import ImageArtist
from src.core.engine import ChalasEngine

def stress_test():
    print("⚡ Starting Offline Stress Test (Lazy Loading Verification)...")
    
    # 1. Initialize Engine (MLX)
    print("\n[TEST] Booting Engine (MLX)...")
    try:
        engine = ChalasEngine()
        engine.boot()
        print("✅ Engine Booted.")
    except Exception as e:
        print(f"❌ Engine Boot Failed: {e}")
        return

    # 2. Initialize Artist (Proxy)
    print("\n[TEST] Initializing Artist (Proxy)...")
    try:
        artist = ImageArtist()
        print("✅ PASS: Artist Proxy initialized.")
    except Exception as e:
         print(f"❌ Artist Init Failed: {e}")

    # 3. Simulate Chat (MLX Load)
    print("\n[TEST] Simulating Chat (MLX Ops)...")
    try:
        response = engine.think("Hello, are you stable?")
        print(f"🤖 Response: {response[:50]}...")
        print("✅ Chat Cycle 1 OK.")
    except Exception as e:
        print(f"❌ Chat Cycle 1 Failed: {e}")

    # 4. Trigger Image Gen (Subprocess Test)
    print("\n[TEST] Triggering Image Gen Service (Subprocess)...")
    try:
        # We use a small image for speed
        result = artist.generate_image("A futuristic city on mars")
        print(f"Service Output: {result}")
        
        if "Image created" in result:
             print("✅ Image Gen Service Success.")
        else:
             print(f"❌ Image Gen Service Failed: {result}")

    except Exception as e:
        print(f"❌ Image Gen Cycle 1 Failed: {e}")

    # 5. Switch back to Chat (Expect Torch Unload + MLX Reload)
    print("\n[TEST] Switching back to Chat (MLX Reload)...")
    try:
        response = engine.think("Did you make the picture?")
        print(f"🤖 Response: {response[:50]}...")
        print("✅ Chat Cycle 2 OK.")
    except Exception as e:
        print(f"❌ Chat Cycle 2 Failed: {e}")

    print("\n✨ STRESS TEST COMPLETE.")

if __name__ == "__main__":
    stress_test()

from huggingface_hub import snapshot_download
import os
import json
import shutil

# Target directory for the "Proprietary" kernel
KERNEL_DIR = "models/chalas-kernel-v1"
# The source model (we download it, then hide the origin)
SOURCE_MODEL = "mlx-community/Dolphin-2.9.1-Llama-3-8B-4bit"

def setup_kernel():
    print(f"Initializing download of Proprietary Kernel to: {KERNEL_DIR}...")
    
    # 1. Download to local folder
    try:
        snapshot_download(
            repo_id=SOURCE_MODEL,
            local_dir=KERNEL_DIR,
            local_dir_use_symlinks=False  # Crucial: Real files, not symlinks to cache
        )
        print("Kernel files acquired.")
    except Exception as e:
        print(f"Error downloading kernel: {e}")
        return

    # 2. Rebrand Config
    config_path = os.path.join(KERNEL_DIR, "config.json")
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Modify metadata to hide Llama/Dolphin references where possible
        # Note: changing architecture fields might break loading if library relies on them,
        # but we can change the name/description if present.
        if "_name_or_path" in config:
            config["_name_or_path"] = "chalas-kernel-v1"
        
        # Add proprietary metadata
        config["chalas_os_version"] = "1.0-GodMode"
        config["owner"] = "Jaime"
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        print("Kernel configuration rebranded.")

    print("\nSUCCESS: Chalas Kernel v1 installed locally.")
    print(f"Location: {os.path.abspath(KERNEL_DIR)}")

if __name__ == "__main__":
    setup_kernel()

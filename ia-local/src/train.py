import json
import os
import sys
import subprocess

TRAINING_FILE = "data/training_data.json"
MODEL_ID = "models/chalas-kernel-v1"
OUTPUT_DIR = "models/self-learned-lora"
JSONL_FILE = "data/train.jsonl"
ADAPTER_FILE = "adapters"

def fine_tune(model=None, tokenizer=None):
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--dream-mode", action="store_true", help="Train on dream data only")
    args = parser.parse_args()

    # 1. Prepare Data
    all_data = []

    if args.dream_mode:
        print("[ANTIGRAVITY] Training on Dream Data...")
        dream_file = "data/dream_data.jsonl"
        if os.path.exists(dream_file):
            try:
                with open(dream_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            all_data.append(json.loads(line))
            except Exception as e:
                print(f"Error reading dream data: {e}")
        
        # In dream mode, we might want to clear the file after reading or keep it?
        # For now, let's keep it but ideally we should archive it.
    else:
        # Standard Training
        if not os.path.exists(TRAINING_FILE):
            print("No training data.")
            # return # Don't return, check library
        
        # Consolidate data ("memory" + "library")
        conversation_data = [] # from training_data.json
        try:
            with open(TRAINING_FILE, 'r', encoding='utf-8') as f:
                conversation_data = json.load(f)
        except Exception as e:
            pass
        
        # Library data
        LIBRARY_DIR = "data/library"
        doc_data = []
        if os.path.exists(LIBRARY_DIR):
            for filename in os.listdir(LIBRARY_DIR):
                 if filename.endswith(".txt") or filename.endswith(".md"):
                    try:
                        with open(os.path.join(LIBRARY_DIR, filename), 'r') as f:
                            text = f.read()
                            # CHUNK LOGIC: Split long texts into 2048 char chunks with overlap
                            chunk_size = 2048
                            overlap = 200
                            if len(text) > chunk_size:
                                for i in range(0, len(text), chunk_size - overlap):
                                    chunk = text[i:i + chunk_size]
                                    if len(chunk) > 100: # Ignore tiny chunks
                                        doc_data.append({"text": chunk})
                            else:
                                doc_data.append({"text": text})
                    except Exception as e:
                        pass
        
        all_data = conversation_data + doc_data

    if len(all_data) < 1: # Relaxed limit for dream mode
        print("Not enough data to train.")
        return
        
    # Convert to JSONL format expected by mlx_lm
    # Format: {"text": "..."}
    with open(JSONL_FILE, 'w', encoding='utf-8') as f:
        for entry in all_data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')

    print(f"Starting MLX LoRA Fine-Tuning on {len(all_data)} samples...")
    
    # 2. Run Training Command
    # We use python -m mlx_lm.lora
    #   --model <model_id>
    #   --train --data data/ (expects train.jsonl in dir)
    #   --iters 50 (fast update)
    #   --batch-size 1
    #   --adapter-path adapters
    
    from model_loader import MODEL_ID
    
    import subprocess
    
    # We point --data to the directory containing train.jsonl. 
    # mlx_lm looks for train.jsonl, valid.jsonl, test.jsonl in that dir.
    
    iters = "10" if args.dream_mode else "20" # Faster for dreams
    
    cmd = [
        sys.executable, "-m", "mlx_lm.lora",
        "--model", MODEL_ID,
        "--train",
        "--data", "data",
        "--iters", iters,
        "--batch-size", "1",
        "--adapter-path", ADAPTER_FILE
    ]
    
    subprocess.run(cmd)
import os
from mlx_lm import load

# Proprietary Kernel Path
MODEL_ID = "models/chalas-kernel-v1"
ADAPTER_PATH = "adapters"

def load_model(model_id=MODEL_ID):
    print(f"Loading MLX Optimized model: {model_id}...")
    
    # Check if adapters exist (self-learning data)
    adapter_arg = None
    if os.path.exists(ADAPTER_PATH) and os.path.exists(os.path.join(ADAPTER_PATH, "adapter_config.json")):
        print(f"Loading self-learned adapters from {ADAPTER_PATH}...")
        adapter_arg = ADAPTER_PATH
    
    # mlx_lm.load returns (model, tokenizer)
    model, tokenizer = load(model_id, adapter_path=adapter_arg)
    print("Model loaded successfully on Apple Silicon (Metal).")
    return model, tokenizer
import sys
import os
import subprocess

def quantize_model(model_path, output_path, q_bits=4):
    print(f"[QUANTIZER] Converting {model_path} to {q_bits}-bit...")
    # Command for mlx_lm.convert
    cmd = [
        sys.executable, "-m", "mlx_lm.convert",
        "--hf-path", model_path,
        "--mlx-path", output_path,
        "-q",
        "--q-bits", str(q_bits)
    ]
    try:
        subprocess.run(cmd, check=True)
        print(f"[QUANTIZER] Success! Optimized model saved to {output_path}")
    except subprocess.CalledProcessError as e:
        print(f"[QUANTIZER] Error during conversion: {e}")

if __name__ == "__main__":
    src = "models/chalas-kernel-v1"
    dst = "models/chalas-4bit-quantized"
    
    if not os.path.exists(src):
        print(f"Error: Source model {src} not found. Ensure the base model is downloaded.")
        sys.exit(1)
        
    quantize_model(src, dst)

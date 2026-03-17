#!/bin/bash
# Script to download the sovereign model weights for J.A.R.V.I.S. AI

set -e

MODEL_DIR="ia-local/models/chalas-kernel-v1"
mkdir -p "$MODEL_DIR"

echo "Downloading J.A.R.V.I.S. Core Model (4.5GB)..."
echo "This may take some time depending on your internet connection."

# URL pointing to the model hosted on hugging face or similar.
# UPDATE THIS URL TO THE ACTUAL LOCATION WHERE YOU WILL HOST THE MODEL (e.g., HuggingFace snippet)
# Defaulting to an example public LLaMA equivalent or user instructions to manually place the file.

echo ""
echo "=========================================================="
echo "MANUAL ACTION REQUIRED:"
echo "GitHub has strict LFS limits for free accounts (2GB per file/bandwidth limits)."
echo "Please upload your 'model.safetensors' (4.5GB) to Hugging Face or Google Drive."
echo "Then, update the download link in this script, or refer users to place it manually in:"
echo "./$MODEL_DIR/"
echo "=========================================================="
echo ""

# Example wget command (commented out until user provides the link)
# wget -O "$MODEL_DIR/model.safetensors" "https://huggingface.co/your-username/your-model/resolve/main/model.safetensors"

echo "Setup complete. Place model.safetensors in $MODEL_DIR before booting J.A.R.V.I.S."

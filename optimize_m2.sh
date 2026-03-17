#!/bin/bash
PROJECT_DIR="ia-local"

echo "Applying Apple Silicon (MLX) Optimization..."

cd "$PROJECT_DIR" || exit

# 1. Clean old venv (Transformers/Torch is huge and conflicts)
echo "Removing old heavy environment..."
rm -rf venv

# 2. Create new lightweight venv
echo "Creating optimized environment..."
python3 -m venv venv
source venv/bin/activate

# 3. Install MLX
echo "Installing MLX and dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Optimization Complete. Run './run_ia.sh' to start."

#!/bin/bash
cd "$(dirname "$0")"
echo "🚀 Launhing Chalas AI (Sovereign Edition)..."
echo "📂 Project Root: $(pwd)"

# Activate Virtual Environment
source venv/bin/activate

# Run the Kernel
python -u src/main.py

# Keep window open if it crashes
echo "⚠️ Kernel stopped. Press Enter to exit."
read

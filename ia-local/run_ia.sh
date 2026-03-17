#!/bin/bash

# Chalas AI: Sovereign Edition Launcher
# Features: Auto-Venv, Crash Recovery, Error Logging

# Navigate to project root
cd "$(dirname "$0")" || exit
echo "🚀 Initializing Chalas AI (Sovereign Kernel)..."

# Activate Environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ Virtual Environment not found! Run setup first."
    exit 1
fi

# Main Execution Loop
while true; do
    echo "----------------------------------------"
    echo "💡 Starting Kernel..."
    echo "----------------------------------------"
    
    # Run Python with unbuffered output
    python -u src/main.py 2> >(tee system_errors.log >&2)

    # Exit Code Check
    EXIT_CODE=$?
    
    if [ $EXIT_CODE -eq 0 ]; then
        echo "✅ System shutdown normally."
        break
    else
        echo "⚠️  CRASH DETECTED (Exit Code: $EXIT_CODE)"
        echo "📝 Error details saved to system_errors.log"
        echo "🔄 Auto-restarting in 3 seconds... (Press Ctrl+C to abort)"
        sleep 3
    fi
done

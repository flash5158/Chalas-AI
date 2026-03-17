#!/bin/bash

# Chalas AI: Autonomous Evolution Launcher
# This script starts Chalas AI in the background.
# It will periodically scan data/knowledge_base, learn, and upgrade itself.

echo "🚀 Starting Chalas AI in Background..."

# Set environment variables for background training
export EVOLUTION_ITERS=200
export EVOLUTION_INTERVAL=7200 # 2 hours between cycles

# Run using nohup to persist after session ends
# Output redirected to logs/evolution.log
mkdir -p logs
nohup venv/bin/python -u src/core/evolution_engine.py --loop > logs/evolution.log 2>&1 &

echo "✅ Chalas AI is now RUNNING."
echo "📝 Follow progress with: tail -f logs/evolution.log"
echo "PID: $!"

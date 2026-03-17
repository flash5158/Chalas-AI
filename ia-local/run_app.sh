#!/bin/bash
# Chalas OS Web Launcher
echo "Starting Chalas OS Web Interface..."
source venv/bin/activate
export FLASK_ENV=production
python src/server.py

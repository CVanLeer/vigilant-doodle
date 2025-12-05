#!/bin/bash

# Auto-run script for Whisper GUI
echo "🚀 Starting Whisper GUI..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating environment..."
source .venv/bin/activate

# Check if dependencies are installed
if ! python -c "import gradio" 2>/dev/null; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
fi

# Run the application
echo "✨ Launching Whisper GUI..."
python whisper_gui.py
#!/bin/bash

# One-time setup script
echo "🔧 Whisper GUI Setup"
echo "===================="

# Check for Poetry
if ! command -v poetry &> /dev/null; then
    echo "📥 Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
fi

# Install dependencies with Poetry
echo "📦 Installing dependencies..."
poetry install

echo "✅ Setup complete!"
echo ""
echo "To run the app, use: ./run.sh"
echo "Or: poetry run python whisper_gui.py"
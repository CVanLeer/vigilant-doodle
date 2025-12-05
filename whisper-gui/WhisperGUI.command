#!/bin/bash

# Double-clickable macOS launcher
cd "$(dirname "$0")"

# Keep Terminal window open and run
echo "🎤 Whisper Transcription GUI"
echo "============================"
echo ""

./whisper

# Keep window open after app closes
echo ""
echo "Press any key to close this window..."
read -n 1
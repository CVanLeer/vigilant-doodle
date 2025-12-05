#!/bin/bash

# Media Pipeline - Complete Video Processing Tool
# Single-click launcher for the full pipeline

clear
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "    🎬 Media Pipeline - Download & Transcribe 🎤    "
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Starting complete media processing pipeline..."
echo ""
echo "Features:"
echo "  • Download videos from any URL"
echo "  • Transcribe with Whisper AI"
echo "  • Export in multiple formats"
echo "  • Translate to other languages"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Launching in browser at http://localhost:7861"
echo ""

# Navigate to the yt-dlp-gui directory
cd "$(dirname "$0")/yt-dlp-gui"

# Run the pipeline in background and open browser
./yt-dlp pipeline &
PIPELINE_PID=$!

# Wait for server to start
sleep 3

# Open browser
open "http://localhost:7861"

# Wait for pipeline process
wait $PIPELINE_PID

# Keep window open if there was an error
if [ $? -ne 0 ]; then
    echo ""
    echo "Press any key to close..."
    read -n 1
fi
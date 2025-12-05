#!/bin/bash

# Double-clickable macOS launcher for YT-DLP GUI
cd "$(dirname "$0")"

# Keep Terminal window open and run
echo "📥 YouTube Downloader & Transcriber GUI"
echo "========================================"
echo ""

./yt-dlp

# Keep window open after app closes
echo ""
echo "Press any key to close this window..."
read -n 1
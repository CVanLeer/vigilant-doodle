#!/bin/bash

# Install Media Pipeline App to Applications folder

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "    Media Pipeline App Installer"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if app exists
if [ ! -d "Media Pipeline.app" ]; then
    echo "❌ Error: Media Pipeline.app not found in current directory"
    exit 1
fi

# Check if already installed
if [ -d "/Applications/Media Pipeline.app" ]; then
    echo "⚠️  Media Pipeline.app already exists in Applications"
    echo -n "Do you want to replace it? (y/n): "
    read -n 1 response
    echo ""
    if [ "$response" != "y" ]; then
        echo "Installation cancelled"
        exit 0
    fi
    echo "Removing old version..."
    rm -rf "/Applications/Media Pipeline.app"
fi

# Copy to Applications
echo "📦 Installing Media Pipeline.app to Applications..."
cp -R "Media Pipeline.app" "/Applications/"

# Make sure it's executable
chmod +x "/Applications/Media Pipeline.app/Contents/MacOS/Media Pipeline"

echo "✅ Installation complete!"
echo ""
echo "You can now:"
echo "  1. Find 'Media Pipeline' in your Applications folder"
echo "  2. Drag it to your Dock for easy access"
echo "  3. Double-click to launch the complete pipeline"
echo ""
echo "First launch may require approval in System Settings > Privacy & Security"
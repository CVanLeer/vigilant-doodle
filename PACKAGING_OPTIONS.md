# 📦 Packaging Options for Media Pipeline

## ✅ **What's Already Done:**

### 1. **Drag & Drop Support Added!**
The Media Pipeline now supports:
- **Drag and drop** video/audio files directly into the app
- **File upload** is now the PRIMARY option (shown first)
- **URL input** is secondary option below
- Supports MP4, AVI, MOV, MKV, MP3, WAV, M4A and more

### 2. **Current Setup**
- Works perfectly on YOUR Mac
- Requires Python, Poetry, ffmpeg, and dependencies installed
- Not portable to other machines yet

---

## 🚀 **Packaging Options for Distribution**

### **Option 1: PyInstaller Bundle (Recommended)**
**Best for:** Creating a standalone .app that includes everything

**What it does:**
- Bundles Python, all libraries, and your code into one .app
- Includes all dependencies (Whisper models, ffmpeg, yt-dlp)
- Creates a ~2-3GB app bundle
- Works on any Mac without Python installed

**How to create:**
```bash
# Install PyInstaller
pip install pyinstaller

# Create the bundle
pyinstaller --onefile --windowed \
  --add-data "whisper-gui:whisper-gui" \
  --add-data "yt-dlp-gui:yt-dlp-gui" \
  --hidden-import whisper \
  --hidden-import gradio \
  --collect-all whisper \
  --collect-all gradio \
  --name "Media Pipeline" \
  pipeline.py

# Create DMG installer
create-dmg 'Media Pipeline.app' --overwrite --dmg-title "Media Pipeline"
```

**Pros:**
- Single file distribution
- No dependencies needed
- Professional installer

**Cons:**
- Large file size (2-3GB)
- Slow first launch
- May trigger macOS security warnings

---

### **Option 2: Homebrew Formula**
**Best for:** Technical users comfortable with Terminal

**What it does:**
- Creates a Homebrew formula
- Auto-installs all dependencies
- Updates easily

**Distribution:**
```bash
# User installs with:
brew tap yourusername/media-pipeline
brew install media-pipeline

# Run with:
media-pipeline
```

**Pros:**
- Small download
- Easy updates
- Handles dependencies automatically

**Cons:**
- Requires Homebrew
- Technical users only

---

### **Option 3: Docker Container**
**Best for:** Cross-platform compatibility

**What it does:**
- Packages everything in a Docker container
- Works on Mac, Windows, Linux
- Includes all dependencies

**Create Dockerfile:**
```dockerfile
FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application
COPY . /app
WORKDIR /app

# Expose port
EXPOSE 7861

# Run application
CMD ["python", "pipeline.py"]
```

**Pros:**
- Works on any OS
- Consistent environment
- Easy to deploy

**Cons:**
- Requires Docker Desktop
- Slower performance
- Complex for non-technical users

---

### **Option 4: Native Mac App with py2app (Most Professional)**
**Best for:** Creating a native macOS application

**What it does:**
- Creates a proper .app bundle
- Code signing possible
- Can be notarized by Apple
- Installs to Applications folder

**Setup script:**
```python
# setup.py
from setuptools import setup

APP = ['pipeline.py']
DATA_FILES = ['whisper-gui', 'yt-dlp-gui']
OPTIONS = {
    'argv_emulation': True,
    'packages': ['whisper', 'gradio', 'torch', 'yt_dlp'],
    'includes': ['ffmpeg'],
    'plist': {
        'CFBundleName': 'Media Pipeline',
        'CFBundleVersion': '1.0.0',
        'CFBundleIdentifier': 'com.yourname.mediapipeline',
        'NSHighResolutionCapable': True,
    }
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
```

**Build:**
```bash
python setup.py py2app
```

**Pros:**
- Native Mac app
- Can be signed and notarized
- Professional appearance
- App Store ready (with modifications)

**Cons:**
- Mac only
- Complex setup
- Large size

---

### **Option 5: All-in-One Installer Script (Quick Solution)**
**Best for:** Quick distribution to friends/colleagues

**What it does:**
- Single script that installs everything
- Checks and installs dependencies
- Sets up the app

**Create installer.sh:**
```bash
#!/bin/bash

echo "Installing Media Pipeline..."

# Check for Homebrew
if ! command -v brew &> /dev/null; then
    echo "Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Install dependencies
brew install python@3.12 ffmpeg

# Install Python packages
pip3 install gradio openai-whisper yt-dlp torch numpy==1.26.4

# Download app files
curl -L https://your-url/media-pipeline.zip -o /tmp/media-pipeline.zip
unzip /tmp/media-pipeline.zip -d ~/Applications/

# Create launcher
cat > ~/Applications/MediaPipeline.command << 'EOF'
#!/bin/bash
cd ~/Applications/media-pipeline
python3 pipeline.py
EOF

chmod +x ~/Applications/MediaPipeline.command

echo "✅ Installation complete!"
echo "Double-click ~/Applications/MediaPipeline.command to run"
```

**Pros:**
- Simple to distribute (one file)
- Easy to understand
- Small download

**Cons:**
- Downloads dependencies at install time
- Requires internet
- Not as polished

---

## 📱 **Recommended Approach for You:**

### **For Quick Sharing (This Week):**
Use **Option 5** - Create an installer script that:
1. Checks for dependencies
2. Installs what's missing
3. Downloads your app
4. Creates a launcher

### **For Professional Distribution (Future):**
Use **Option 1** (PyInstaller) or **Option 4** (py2app) to create:
1. A proper .app bundle
2. DMG installer with background image
3. Code signed application
4. Notarized by Apple (prevents security warnings)

---

## 🎯 **Next Steps:**

1. **Test Current Version**: Make sure drag-and-drop works perfectly
2. **Choose Packaging Method**: Based on your timeline and audience
3. **Create Installer**: I can help create the specific installer you choose
4. **Test on Clean Mac**: Very important - test on a Mac without any development tools
5. **Document Requirements**: Clear instructions for users

---

## 💡 **Quick Start for PyInstaller:**

If you want to create a distributable app TODAY:

```bash
cd ~/chris-apps/yt-dlp-gui

# Install PyInstaller
poetry run pip install pyinstaller

# Create spec file
poetry run pyinstaller --onefile --windowed \
  --name "Media Pipeline" \
  --icon icon.icns \
  --osx-bundle-identifier com.mediapipeline \
  pipeline.py

# The .app will be in dist/ folder
```

This creates a standalone app you can share immediately!

---

## 📝 **Important Notes:**

- **File Size**: Bundled apps will be 2-3GB due to ML models
- **First Run**: May take 30-60 seconds to start
- **Security**: Users need to allow app in System Settings
- **Models**: Whisper models download on first use (~1GB)
- **Updates**: Consider auto-update mechanism for future

Let me know which option you'd like to pursue and I'll help you implement it!
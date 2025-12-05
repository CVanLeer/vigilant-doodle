# Media Pipeline - Video Processing & Transcription Suite

A comprehensive media processing pipeline that combines video downloading, audio extraction, and AI-powered transcription using OpenAI's Whisper model.

## 🎬 Features

### Core Capabilities
- **Drag & Drop Support**: Upload local video/audio files directly
- **URL Download**: Download videos from YouTube, Vimeo, and other platforms using yt-dlp
- **AI Transcription**: Powered by OpenAI's Whisper model with multiple model sizes
- **Multiple Output Formats**: Export to Markdown, TXT, SRT subtitles, JSON
- **Translation**: Automatic translation to multiple languages
- **Smart Processing**: Automatic audio extraction from video files

### Tools Included

#### 1. **Media Pipeline** (`yt-dlp-gui/pipeline.py`)
- Complete end-to-end processing tool
- Drag & drop interface for local files
- URL input for online videos
- Configurable output formats
- Browser-based GUI using Gradio

#### 2. **Whisper GUI** (`whisper-gui/whisper_gui.py`)
- Dedicated transcription tool for local files
- Multiple Whisper model options (tiny → large)
- Real-time transcription progress
- Export in various formats

#### 3. **YT-DLP GUI** (`yt-dlp-gui/yt_dlp_gui.py`)
- Video downloader with authentication support
- Quality selection (480p → 4K)
- Site-specific credentials management
- Batch download support

## 🚀 Quick Start

### Prerequisites
- macOS (Apple Silicon or Intel)
- Python 3.10-3.12
- ffmpeg
- ~4GB disk space for models

### Installation

1. Clone the repository:
```bash
git clone https://github.com/CVanLeer/vigilant-doodle.git
cd vigilant-doodle
```

2. Run the installer (choose one):

**Option A: Media Pipeline (Recommended)**
```bash
cd yt-dlp-gui
./yt-dlp install
./yt-dlp pipeline
```

**Option B: Whisper GUI**
```bash
cd whisper-gui
./whisper install
./whisper
```

### Usage

#### For Media Pipeline (Full Features):
1. Double-click `Media Pipeline.command` on Desktop, or
2. Run `./yt-dlp-gui/yt-dlp pipeline`
3. Drag & drop a video file OR paste a URL
4. Select output formats
5. Click "Process Media"

#### For Quick Transcription:
```bash
./whisper-gui/whisper
```

#### For Video Download Only:
```bash
./yt-dlp-gui/yt-dlp
```

## 📁 Project Structure

```
chris-apps/
├── whisper-gui/          # Whisper transcription GUI
│   ├── whisper_gui.py    # Main application
│   ├── whisper           # Launcher script
│   └── pyproject.toml    # Poetry configuration
│
├── yt-dlp-gui/           # Video downloader & pipeline
│   ├── pipeline.py       # Complete media pipeline
│   ├── yt_dlp_gui.py     # Download interface
│   ├── yt-dlp           # Launcher script
│   └── pyproject.toml    # Poetry configuration
│
├── Media Pipeline.app/    # macOS application bundle
└── media-tools           # Combined launcher menu
```

## 🛠️ Configuration

### Environment Management
Each tool uses Poetry for dependency management with isolated environments:
- Python 3.12 recommended
- NumPy <2.0 for compatibility
- Automatic dependency installation on first run

### Model Selection
Available Whisper models (auto-downloaded on first use):
- `turbo` - Fastest, good accuracy
- `tiny` - Very fast, lower accuracy (39MB)
- `base` - Fast, decent accuracy (74MB)
- `small` - Good balance (244MB)
- `medium` - Better accuracy (769MB)
- `large` - Best accuracy (1550MB)

### Output Formats
- **Markdown** (`.md`) - Formatted transcript with timestamps
- **Plain Text** (`.txt`) - Raw text output
- **SRT** (`.srt`) - Subtitle format
- **JSON** (`.json`) - Complete data with metadata

## 🔧 Advanced Features

### Authentication Support
- Save credentials for sites requiring login
- Encrypted credential storage
- Per-site authentication management

### Batch Processing
- Process multiple files sequentially
- URL list support
- Automatic output organization

### Custom Workflows
```bash
# Download and transcribe from URL
./yt-dlp-gui/yt-dlp transcribe "https://youtube.com/watch?v=..."

# Extract audio from video
./whisper-gui/whisper extract video.mp4

# Process with specific model
WHISPER_MODEL=large ./yt-dlp-gui/yt-dlp pipeline
```

## 📦 Distribution

### Creating Standalone App
```bash
cd yt-dlp-gui
poetry run pip install pyinstaller
poetry run pyinstaller --onefile --windowed --name "Media Pipeline" pipeline.py
```

### Installing to Applications
```bash
./install-app.sh
```

## 🐛 Troubleshooting

### Port Already in Use
The launcher automatically finds an available port between 7861-7880.

### First Launch Security Warning
Go to System Settings → Privacy & Security → Click "Open Anyway"

### Memory Issues with Large Files
Use smaller Whisper models (tiny/base) for long videos

### Dependencies Not Found
```bash
# Reinstall dependencies
./yt-dlp install
```

## 📄 License

This project is for personal/educational use. Respect copyright when downloading content.

## 🤝 Contributing

Contributions welcome! Please ensure:
- Code follows existing patterns
- Dependencies are added to pyproject.toml
- Documentation is updated

## 📮 Support

For issues or questions, please open an issue on GitHub.

---

Built with ❤️ using:
- [OpenAI Whisper](https://github.com/openai/whisper)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [Gradio](https://github.com/gradio-app/gradio)
- [PyTorch](https://pytorch.org/)
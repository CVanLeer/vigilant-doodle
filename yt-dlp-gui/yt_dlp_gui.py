"""
yt-dlp GUI - Enhanced with Authentication & Transcription
Download videos from sites requiring login + optional transcription
"""

import gradio as gr
import subprocess
import os
import json
import whisper
from pathlib import Path
from typing import Tuple, Optional, Dict, List
import re

# Paths
DOWNLOAD_DIR = Path.home() / "Downloads" / "yt-dlp"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

CONFIG_DIR = Path.home() / ".config" / "yt-dlp-gui"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)

CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"

# Global model cache
whisper_model = None

# Load credentials
def load_credentials() -> Dict[str, Dict[str, str]]:
    """Load saved credentials from file"""
    if CREDENTIALS_FILE.exists():
        try:
            with open(CREDENTIALS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_credentials(credentials: Dict[str, Dict[str, str]]):
    """Save credentials to file"""
    with open(CREDENTIALS_FILE, 'w') as f:
        json.dump(credentials, f, indent=2)

def get_saved_sites() -> List[str]:
    """Get list of saved site names"""
    creds = load_credentials()
    return list(creds.keys())

def add_site_credentials(site_name: str, username: str, password: str) -> str:
    """Add or update site credentials"""
    if not site_name.strip():
        return "❌ Please enter a site name"
    if not username.strip() or not password.strip():
        return "❌ Please enter both username and password"
    
    credentials = load_credentials()
    credentials[site_name] = {
        "username": username,
        "password": password
    }
    save_credentials(credentials)
    
    return f"✅ Saved credentials for: {site_name}"

def get_site_credentials(site_name: str) -> Tuple[str, str]:
    """Get credentials for a site"""
    credentials = load_credentials()
    if site_name in credentials:
        return credentials[site_name]["username"], credentials[site_name]["password"]
    return "", ""

def delete_site_credentials(site_name: str) -> str:
    """Delete site credentials"""
    if not site_name:
        return "❌ Please select a site"
    
    credentials = load_credentials()
    if site_name in credentials:
        del credentials[site_name]
        save_credentials(credentials)
        return f"✅ Deleted credentials for: {site_name}"
    return f"❌ Site not found: {site_name}"

def download_video_simple(
    url: str,
    site_name: str = None,
    quality: str = "best",
    output_format: str = "mp4"
) -> Tuple[str, str]:
    """
    Simple download - just get the video
    
    Returns:
        (status_message, file_path)
    """
    if not url.strip():
        return "❌ Please enter a URL", ""
    
    # Start caffeinate
    caffeinate_process = subprocess.Popen(
        ["caffeinate", "-i"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    try:
        # Build command
        cmd = ["yt-dlp"]
        
        # Add credentials if site selected
        if site_name and site_name != "No Login Required":
            credentials = load_credentials()
            if site_name in credentials:
                cmd.extend([
                    "-u", credentials[site_name]["username"],
                    "-p", credentials[site_name]["password"]
                ])
        
        # Quality settings
        if quality == "best":
            cmd.extend(["-f", "bestvideo+bestaudio/best"])
        elif quality == "1080p":
            cmd.extend(["-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]"])
        elif quality == "720p":
            cmd.extend(["-f", "bestvideo[height<=720]+bestaudio/best[height<=720]"])
        elif quality == "480p":
            cmd.extend(["-f", "bestvideo[height<=480]+bestaudio/best[height<=480]"])
        
        # Merge to MP4
        cmd.extend(["--merge-output-format", output_format])
        
        # Output path
        output_template = str(DOWNLOAD_DIR / "%(title)s.%(ext)s")
        cmd.extend(["-o", output_template])
        
        cmd.append(url)
        
        print(f"☕ Download starting...")
        print(f"Command: {' '.join([c if c not in ['password', '-p'] else '***' for c in cmd])}")
        
        # Run download
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600
        )
        
        if result.returncode == 0:
            # Extract filename
            match = re.search(r'\[Merger\] Merging formats into "(.+?)"', result.stdout)
            if not match:
                match = re.search(r'\[download\] Destination: (.+)', result.stdout)
            
            if match:
                filepath = match.group(1).strip('"')
                filename = Path(filepath).name
            else:
                # Fallback - find most recent file
                files = list(DOWNLOAD_DIR.glob(f"*.{output_format}"))
                if files:
                    filepath = max(files, key=lambda x: x.stat().st_mtime)
                    filename = filepath.name
                else:
                    filepath = ""
                    filename = "Unknown"
            
            return f"""✅ Download complete!

**File:** {filename}
**Location:** {DOWNLOAD_DIR}

Full path: {filepath}""", str(filepath)
        
        else:
            return f"""❌ Download failed!

**Error:**
{result.stderr}

**Tip:** Check URL, credentials, or try different quality""", ""
    
    except subprocess.TimeoutExpired:
        return "❌ Download timed out (>1 hour)", ""
    except Exception as e:
        return f"❌ Error: {str(e)}", ""
    finally:
        caffeinate_process.terminate()

def download_and_transcribe(
    url: str,
    site_name: str = None,
    quality: str = "best",
    model: str = "turbo",
    device: str = "auto",
    precision: str = "FP16"
) -> str:
    """
    Download video, extract audio, and transcribe
    
    Returns:
        status_message
    """
    global whisper_model
    
    if not url.strip():
        return "❌ Please enter a URL"
    
    # Start caffeinate
    caffeinate_process = subprocess.Popen(
        ["caffeinate", "-i"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    try:
        print("📥 Step 1/3: Downloading and extracting audio...")
        
        # Build command to extract audio
        cmd = ["yt-dlp"]
        
        # Add credentials if needed
        if site_name and site_name != "No Login Required":
            credentials = load_credentials()
            if site_name in credentials:
                cmd.extend([
                    "-u", credentials[site_name]["username"],
                    "-p", credentials[site_name]["password"]
                ])
        
        # Extract audio
        cmd.extend([
            "-x",  # Extract audio
            "--audio-format", "mp3",
            "--audio-quality", "0"
        ])
        
        # Create temp audio file
        temp_audio = DOWNLOAD_DIR / "temp_audio_%(title)s.%(ext)s"
        cmd.extend(["-o", str(temp_audio)])
        cmd.append(url)
        
        # Download
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600
        )
        
        if result.returncode != 0:
            return f"❌ Audio download failed:\n{result.stderr}"
        
        # Find the downloaded audio file
        audio_files = list(DOWNLOAD_DIR.glob("temp_audio_*.mp3"))
        if not audio_files:
            return "❌ Could not find downloaded audio file"
        
        audio_file = max(audio_files, key=lambda x: x.stat().st_mtime)
        
        print(f"✅ Audio downloaded: {audio_file.name}")
        print("🎤 Step 2/3: Loading Whisper model...")
        
        # Load Whisper model
        if whisper_model is None:
            import torch
            actual_device = "mps" if torch.backends.mps.is_available() else "cpu"
            if device != "auto":
                actual_device = device
            
            whisper_model = whisper.load_model(model, device=actual_device)
            print(f"✅ Model loaded on {actual_device}")
        
        print("🎤 Step 3/3: Transcribing...")
        
        # Transcribe
        use_fp16 = (precision == "FP16" and whisper_model.device.type != "cpu")
        
        result = whisper_model.transcribe(
            str(audio_file),
            fp16=use_fp16,
            verbose=False
        )
        
        # Save transcript
        base_name = audio_file.stem.replace("temp_audio_", "")
        transcript_file = DOWNLOAD_DIR / f"{base_name}_transcript.txt"
        segments_file = DOWNLOAD_DIR / f"{base_name}_segments.txt"
        
        with open(transcript_file, "w") as f:
            f.write(result["text"])
        
        with open(segments_file, "w") as f:
            for seg in result["segments"]:
                f.write(f"[{seg['start']:.1f}s → {seg['end']:.1f}s] {seg['text']}\n")
        
        # Clean up temp audio (optional - keep it for now)
        # audio_file.unlink()
        
        return f"""✅ Download & Transcription Complete!

**Audio:** {audio_file.name}
**Transcript:** {transcript_file.name}
**Segments:** {segments_file.name}

**Location:** {DOWNLOAD_DIR}

**Preview:**
{result["text"][:500]}{"..." if len(result["text"]) > 500 else ""}"""
    
    except subprocess.TimeoutExpired:
        return "❌ Download timed out"
    except Exception as e:
        return f"❌ Error: {str(e)}"
    finally:
        caffeinate_process.terminate()

def list_downloads() -> str:
    """List recent downloads"""
    try:
        files = list(DOWNLOAD_DIR.glob("*"))
        if not files:
            return f"No downloads found in:\n{DOWNLOAD_DIR}"
        
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        output = [f"**Recent Downloads** ({len(files)} files):\n"]
        output.append(f"📁 {DOWNLOAD_DIR}\n")
        
        for f in files[:15]:
            size_mb = f.stat().st_size / (1024 * 1024)
            output.append(f"• {f.name} ({size_mb:.1f} MB)")
        
        if len(files) > 15:
            output.append(f"\n... and {len(files) - 15} more")
        
        return "\n".join(output)
    except Exception as e:
        return f"Error: {str(e)}"

# Build Gradio Interface
with gr.Blocks(title="yt-dlp Downloader & Transcriber", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📥 Video Downloader & Transcriber")
    gr.Markdown("Download videos from any site (with login support) + optional transcription")
    
    with gr.Tabs():
        # TAB 1: DOWNLOAD
        with gr.TabItem("📥 Download"):
            with gr.Row():
                # LEFT SIDEBAR
                with gr.Column(scale=1):
                    gr.Markdown("### 🔐 Saved Sites")
                    
                    saved_sites_list = gr.Dropdown(
                        choices=["No Login Required"] + get_saved_sites(),
                        value="No Login Required",
                        label="Select Site (for authentication)",
                        interactive=True
                    )
                    
                    gr.Markdown("---")
                    gr.Markdown("**Common Sites:**")
                    gr.Markdown("- YouTube (no login)")
                    gr.Markdown("- Vimeo")
                    gr.Markdown("- LinkedIn Learning")
                    gr.Markdown("- Patreon")
                    gr.Markdown("- Course platforms")
                    gr.Markdown("---")
                    gr.Markdown(f"**📁 Download Folder:**")
                    gr.Markdown(f"`{DOWNLOAD_DIR}`")
                
                # RIGHT PANEL
                with gr.Column(scale=3):
                    # URL Input
                    url_input = gr.Textbox(
                        label="🔗 Video URL",
                        placeholder="https://...",
                        lines=1
                    )
                    
                    # Quick Actions
                    with gr.Row():
                        download_mp4_btn = gr.Button(
                            "📥 Download .mp4",
                            variant="primary",
                            size="lg",
                            scale=2
                        )
                        
                        download_transcribe_btn = gr.Button(
                            "📥 Download & Transcribe",
                            variant="secondary",
                            size="lg",
                            scale=2
                        )
                    
                    # Advanced Settings (collapsed by default)
                    with gr.Accordion("⚙️ Customize Settings", open=False):
                        with gr.Row():
                            quality_select = gr.Dropdown(
                                choices=["best", "1080p", "720p", "480p"],
                                value="best",
                                label="Video Quality"
                            )
                            
                            format_select = gr.Dropdown(
                                choices=["mp4", "mkv", "webm"],
                                value="mp4",
                                label="Output Format"
                            )
                        
                        gr.Markdown("**Transcription Settings (for Download & Transcribe):**")
                        
                        with gr.Row():
                            whisper_model_select = gr.Dropdown(
                                choices=["tiny", "base", "small", "turbo", "medium"],
                                value="turbo",
                                label="Whisper Model"
                            )
                            
                            device_select = gr.Dropdown(
                                choices=["auto", "mps", "cpu"],
                                value="auto",
                                label="Device"
                            )
                            
                            precision_select = gr.Dropdown(
                                choices=["FP16", "FP32"],
                                value="FP16",
                                label="Precision"
                            )
                    
                    # Output
                    download_output = gr.Textbox(
                        label="Status",
                        lines=12,
                        max_lines=20
                    )
                    
                    # Recent Downloads
                    with gr.Accordion("📂 Recent Downloads", open=False):
                        refresh_btn = gr.Button("🔄 Refresh", size="sm")
                        downloads_list = gr.Textbox(
                            label="Downloaded Files",
                            lines=10,
                            interactive=False
                        )
        
        # TAB 2: MANAGE SITES
        with gr.TabItem("🔐 Manage Sites"):
            gr.Markdown("### Add or Remove Sites with Login Credentials")
            gr.Markdown("⚠️ **Security Note:** Credentials are stored locally on your computer in plain text. Use app-specific passwords when possible.")
            
            with gr.Row():
                with gr.Column():
                    gr.Markdown("#### ➕ Add New Site")
                    
                    new_site_name = gr.Textbox(
                        label="Site Name",
                        placeholder="e.g., LinkedIn Learning, Patreon, etc.",
                        lines=1
                    )
                    
                    new_username = gr.Textbox(
                        label="Username/Email",
                        placeholder="your@email.com",
                        lines=1
                    )
                    
                    new_password = gr.Textbox(
                        label="Password",
                        type="password",
                        placeholder="password",
                        lines=1
                    )
                    
                    add_site_btn = gr.Button("➕ Add Site", variant="primary")
                    add_site_output = gr.Textbox(label="Status", lines=2)
                
                with gr.Column():
                    gr.Markdown("#### 🗑️ Remove Site")
                    
                    delete_site_dropdown = gr.Dropdown(
                        choices=get_saved_sites(),
                        label="Select Site to Delete",
                        interactive=True
                    )
                    
                    delete_site_btn = gr.Button("🗑️ Delete Site", variant="stop")
                    delete_site_output = gr.Textbox(label="Status", lines=2)
                    
                    gr.Markdown("---")
                    gr.Markdown("#### 📋 Saved Sites")
                    saved_sites_display = gr.Textbox(
                        value="\n".join(get_saved_sites()) if get_saved_sites() else "No sites saved yet",
                        label="Current Saved Sites",
                        lines=8,
                        interactive=False
                    )
    
    # Wire up functions
    
    # Download MP4 only
    def download_mp4_wrapper(url, site, quality, fmt):
        status, _ = download_video_simple(url, site, quality, fmt)
        return status
    
    download_mp4_btn.click(
        fn=download_mp4_wrapper,
        inputs=[url_input, saved_sites_list, quality_select, format_select],
        outputs=[download_output]
    )
    
    # Download & Transcribe
    download_transcribe_btn.click(
        fn=download_and_transcribe,
        inputs=[
            url_input,
            saved_sites_list,
            quality_select,
            whisper_model_select,
            device_select,
            precision_select
        ],
        outputs=[download_output]
    )
    
    # Add site credentials
    def add_site_and_refresh(site_name, username, password):
        result = add_site_credentials(site_name, username, password)
        sites = get_saved_sites()
        return (
            result,
            gr.update(choices=["No Login Required"] + sites),
            gr.update(choices=sites),
            "\n".join(sites) if sites else "No sites saved yet",
            "",  # Clear site name
            "",  # Clear username
            ""   # Clear password
        )
    
    add_site_btn.click(
        fn=add_site_and_refresh,
        inputs=[new_site_name, new_username, new_password],
        outputs=[
            add_site_output,
            saved_sites_list,
            delete_site_dropdown,
            saved_sites_display,
            new_site_name,
            new_username,
            new_password
        ]
    )
    
    # Delete site credentials
    def delete_site_and_refresh(site_name):
        result = delete_site_credentials(site_name)
        sites = get_saved_sites()
        return (
            result,
            gr.update(choices=["No Login Required"] + sites),
            gr.update(choices=sites, value=sites[0] if sites else None),
            "\n".join(sites) if sites else "No sites saved yet"
        )
    
    delete_site_btn.click(
        fn=delete_site_and_refresh,
        inputs=[delete_site_dropdown],
        outputs=[
            delete_site_output,
            saved_sites_list,
            delete_site_dropdown,
            saved_sites_display
        ]
    )
    
    # Refresh downloads list
    refresh_btn.click(
        fn=list_downloads,
        outputs=[downloads_list]
    )
    
    # Load downloads on startup
    demo.load(
        fn=list_downloads,
        outputs=[downloads_list]
    )

# Launch
if __name__ == "__main__":
    print(f"📁 Downloads: {DOWNLOAD_DIR}")
    print(f"🔐 Credentials: {CREDENTIALS_FILE}")
    demo.launch(
        server_name="0.0.0.0",
        server_port=7861,
        share=False,
        inbrowser=True,
    )

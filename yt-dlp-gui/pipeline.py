#!/usr/bin/env python3
"""
End-to-End Video Processing Pipeline V2
Now with drag-and-drop file upload support!
Downloads video from URL OR processes local files → Transcribes → Outputs in multiple formats
"""

import gradio as gr
import subprocess
import whisper
import os
import json
import shutil
from pathlib import Path
from typing import Tuple, Optional, Dict, List, Union
from datetime import datetime
import re
import torch
import tempfile

# Paths
OUTPUT_DIR = Path.home() / "Downloads" / "video-pipeline"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Global model cache
whisper_model = None
current_model_size = None

def get_device():
    """Detect best available device"""
    if torch.cuda.is_available():
        return "cuda"
    elif torch.backends.mps.is_available():
        return "mps"  # Apple Silicon
    else:
        return "cpu"

def load_whisper_model(model_size: str):
    """Load Whisper model with caching"""
    global whisper_model, current_model_size

    if whisper_model is None or current_model_size != model_size:
        device = get_device()
        print(f"🔧 Loading Whisper {model_size} model on {device}...")
        whisper_model = whisper.load_model(model_size, device=device)
        current_model_size = model_size
        print(f"✓ Model loaded on {device}")

    return whisper_model

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for filesystem"""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Limit length
    if len(filename) > 200:
        filename = filename[:200]
    return filename.strip()

def get_video_info(url: str) -> Dict:
    """Get video metadata using yt-dlp"""
    try:
        result = subprocess.run([
            "yt-dlp",
            "--dump-json",
            url
        ], capture_output=True, text=True, check=True)

        return json.loads(result.stdout)
    except Exception as e:
        print(f"Warning: Could not get video info: {e}")
        return {}

def process_local_file(
    file_path: str,
    output_format: str
) -> Tuple[str, str, str]:
    """Process a local video/audio file"""

    # Create session directory
    file_path = Path(file_path)
    title = sanitize_filename(file_path.stem)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = OUTPUT_DIR / f"{title}_{timestamp}"
    session_dir.mkdir(parents=True, exist_ok=True)

    # Copy the original file
    original_ext = file_path.suffix
    output_file = session_dir / f"{title}{original_ext}"
    shutil.copy2(file_path, output_file)

    # Extract audio if it's a video file
    audio_file = output_file
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv']

    if original_ext.lower() in video_extensions:
        # It's a video, extract audio for transcription
        audio_file = session_dir / f"{title}_audio.wav"
        subprocess.run([
            "ffmpeg", "-i", str(output_file),
            "-vn", "-ar", "16000", "-ac", "1",
            str(audio_file)
        ], capture_output=True, check=True)

    return str(output_file), str(audio_file), str(session_dir)

def download_video(
    url: str,
    output_format: str,
    quality: str,
    auth_username: Optional[str] = None,
    auth_password: Optional[str] = None
) -> Tuple[str, str, str]:
    """Download video/audio from URL"""

    # Get video info for filename
    video_info = get_video_info(url)
    title = video_info.get('title', 'video')
    title = sanitize_filename(title)

    # Create session directory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = OUTPUT_DIR / f"{title}_{timestamp}"
    session_dir.mkdir(parents=True, exist_ok=True)

    # Build yt-dlp command
    cmd = ["yt-dlp"]

    # Authentication if provided
    if auth_username and auth_password:
        cmd.extend(["-u", auth_username, "-p", auth_password])

    # Output format
    if output_format == "audio":
        cmd.extend([
            "-x",  # Extract audio
            "--audio-format", "mp3",
            "--audio-quality", "0",  # Best quality
        ])
        output_file = session_dir / f"{title}.mp3"
    else:
        # Video download
        if quality == "best":
            cmd.extend(["-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"])
        elif quality == "1080p":
            cmd.extend(["-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]"])
        elif quality == "720p":
            cmd.extend(["-f", "bestvideo[height<=720]+bestaudio/best[height<=720]"])
        else:  # 480p
            cmd.extend(["-f", "bestvideo[height<=480]+bestaudio/best[height<=480]"])

        output_file = session_dir / f"{title}.mp4"

    cmd.extend([
        "-o", str(output_file),
        "--merge-output-format", "mp4",
        url
    ])

    print(f"📥 Downloading: {title}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise Exception(f"Download failed: {result.stderr}")

    # If video, also extract audio for transcription
    audio_file = output_file
    if output_format == "video":
        audio_file = session_dir / f"{title}_audio.wav"
        subprocess.run([
            "ffmpeg", "-i", str(output_file),
            "-vn", "-ar", "16000", "-ac", "1",
            str(audio_file)
        ], capture_output=True, check=True)

    return str(output_file), str(audio_file), str(session_dir)

def transcribe_audio(
    audio_file: str,
    model_size: str,
    language: Optional[str],
    task: str,
    word_timestamps: bool
) -> Dict:
    """Transcribe audio using Whisper"""

    model = load_whisper_model(model_size)

    print(f"🎤 Transcribing with {model_size} model...")

    options = {
        "task": task,
        "word_timestamps": word_timestamps,
        "verbose": True
    }

    if language and language != "auto":
        options["language"] = language

    result = model.transcribe(audio_file, **options)

    return result

def save_transcription(
    transcription: Dict,
    session_dir: str,
    formats: List[str],
    translate_to: Optional[str] = None
) -> List[str]:
    """Save transcription in multiple formats"""

    output_files = []
    session_path = Path(session_dir)

    # Save as Markdown
    if "markdown" in formats:
        md_file = session_path / "transcript.md"
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(f"# Transcription\n\n")
            f.write(f"**Language:** {transcription.get('language', 'unknown')}\n\n")
            f.write("## Full Text\n\n")
            f.write(transcription["text"])
            f.write("\n\n## Segments\n\n")

            for segment in transcription["segments"]:
                start = segment['start']
                end = segment['end']
                text = segment['text'].strip()
                f.write(f"**[{start:.1f}s - {end:.1f}s]** {text}\n\n")

        output_files.append(str(md_file))

    # Save as plain text
    if "text" in formats:
        txt_file = session_path / "transcript.txt"
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(transcription["text"])
        output_files.append(str(txt_file))

    # Save as SRT subtitles
    if "srt" in formats:
        srt_file = session_path / "subtitles.srt"
        with open(srt_file, "w", encoding="utf-8") as f:
            for i, segment in enumerate(transcription["segments"], 1):
                start = segment['start']
                end = segment['end']
                text = segment['text'].strip()

                # Convert to SRT timestamp format
                start_time = f"{int(start//3600):02d}:{int((start%3600)//60):02d}:{start%60:06.3f}".replace(".", ",")
                end_time = f"{int(end//3600):02d}:{int((end%3600)//60):02d}:{end%60:06.3f}".replace(".", ",")

                f.write(f"{i}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{text}\n\n")

        output_files.append(str(srt_file))

    # Save as JSON
    if "json" in formats:
        json_file = session_path / "transcript.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(transcription, f, indent=2, ensure_ascii=False)
        output_files.append(str(json_file))

    return output_files

def process_media(
    # Input source
    uploaded_file,
    url: str,
    # Download options (for URL)
    output_format: str,
    video_quality: str,
    auth_username: Optional[str],
    auth_password: Optional[str],
    # Transcription options
    model_size: str,
    language: str,
    task: str,
    word_timestamps: bool,
    # Output options
    save_video: bool,
    save_audio: bool,
    save_markdown: bool,
    save_text: bool,
    save_srt: bool,
    save_json: bool,
    translate_language: Optional[str],
    progress=gr.Progress()
) -> Tuple[str, str, str]:
    """Main pipeline function - handles both file uploads and URLs"""

    try:
        # Determine input source
        if uploaded_file is not None:
            # Process local file
            progress(0.1, desc="Processing uploaded file...")
            video_file, audio_file, session_dir = process_local_file(
                uploaded_file, output_format
            )
            source_type = "📁 Local File"
        elif url and url.strip():
            # Download from URL
            progress(0.2, desc="Downloading video...")
            video_file, audio_file, session_dir = download_video(
                url, output_format, video_quality,
                auth_username if auth_username else None,
                auth_password if auth_password else None
            )
            source_type = "🌐 Downloaded from URL"
        else:
            return "❌ Error: Please provide either a file or URL", "", ""

        # Step 2: Transcribe
        progress(0.5, desc="Transcribing audio...")
        transcription = transcribe_audio(
            audio_file, model_size,
            language if language != "auto" else None,
            task, word_timestamps
        )

        # Step 3: Save outputs
        progress(0.8, desc="Saving outputs...")

        # Prepare format list
        formats = []
        if save_markdown:
            formats.append("markdown")
        if save_text:
            formats.append("text")
        if save_srt:
            formats.append("srt")
        if save_json:
            formats.append("json")

        output_files = save_transcription(
            transcription, session_dir, formats,
            translate_language if translate_language != "none" else None
        )

        # Clean up unnecessary files
        if not save_video and video_file and Path(video_file).suffix in ['.mp4', '.avi', '.mov', '.mkv']:
            os.remove(video_file)
        if not save_audio and audio_file != video_file:
            os.remove(audio_file)

        # Prepare summary
        summary = f"✅ **Processing Complete!**\n\n"
        summary += f"**Source:** {source_type}\n"
        summary += f"📁 **Output directory:** `{session_dir}`\n\n"
        summary += f"**Files created:**\n"
        for file in output_files:
            summary += f"- {Path(file).name}\n"

        # Preview of transcription
        preview = transcription["text"][:500] + "..." if len(transcription["text"]) > 500 else transcription["text"]

        progress(1.0, desc="Complete!")
        return summary, preview, str(session_dir)

    except Exception as e:
        return f"❌ Error: {str(e)}", "", ""

# Gradio Interface
def create_interface():
    with gr.Blocks(title="Media Pipeline - Process Any Video", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 🎬 Media Processing Pipeline")
        gr.Markdown("Upload a file or provide a URL to transcribe and export in multiple formats")

        with gr.Row():
            with gr.Column(scale=2):
                # File Upload Section (PRIMARY)
                with gr.Group():
                    gr.Markdown("### 📁 Option 1: Upload File (Drag & Drop)")
                    uploaded_file = gr.File(
                        label="Drag and drop or click to upload",
                        file_types=["video", "audio", ".mp4", ".avi", ".mov", ".mkv", ".mp3", ".wav", ".m4a"],
                        type="filepath"
                    )
                    gr.Markdown("*Supports: MP4, AVI, MOV, MKV, MP3, WAV, M4A and more*")

                # URL Input Section (SECONDARY)
                with gr.Group():
                    gr.Markdown("### 🌐 Option 2: Download from URL")
                    url_input = gr.Textbox(
                        label="Video URL (YouTube, Vimeo, etc.)",
                        placeholder="https://youtube.com/watch?v=...",
                        lines=1
                    )

                    with gr.Row():
                        output_format = gr.Radio(
                            choices=["video", "audio"],
                            value="audio",
                            label="Download Format"
                        )
                        video_quality = gr.Dropdown(
                            choices=["best", "1080p", "720p", "480p"],
                            value="720p",
                            label="Video Quality"
                        )

                    with gr.Accordion("🔐 Authentication (if needed)", open=False):
                        with gr.Row():
                            auth_username = gr.Textbox(
                                label="Username",
                                type="password"
                            )
                            auth_password = gr.Textbox(
                                label="Password",
                                type="password"
                            )

                # Transcription Options
                with gr.Group():
                    gr.Markdown("### 🎤 Transcription Options")
                    with gr.Row():
                        model_size = gr.Dropdown(
                            choices=["turbo", "tiny", "base", "small", "medium", "large"],
                            value="base",
                            label="Whisper Model"
                        )
                        language = gr.Dropdown(
                            choices=["auto", "en", "es", "fr", "de", "it", "pt", "nl", "ru", "zh", "ja", "ko"],
                            value="auto",
                            label="Source Language"
                        )

                    with gr.Row():
                        task = gr.Radio(
                            choices=["transcribe", "translate"],
                            value="transcribe",
                            label="Task",
                            info="Translate will convert to English"
                        )
                        word_timestamps = gr.Checkbox(
                            label="Word-level timestamps",
                            value=False
                        )

            with gr.Column(scale=1):
                # Output Options
                with gr.Group():
                    gr.Markdown("### 💾 Output Options")
                    gr.Markdown("**Save formats:**")
                    save_video = gr.Checkbox(label="Video (.mp4)", value=False)
                    save_audio = gr.Checkbox(label="Audio (.mp3/.wav)", value=True)
                    save_markdown = gr.Checkbox(label="Transcript (.md)", value=True)
                    save_text = gr.Checkbox(label="Plain text (.txt)", value=False)
                    save_srt = gr.Checkbox(label="Subtitles (.srt)", value=False)
                    save_json = gr.Checkbox(label="JSON data", value=False)

                    translate_language = gr.Dropdown(
                        choices=["none", "es", "en", "fr", "de", "it", "pt"],
                        value="none",
                        label="Translate to",
                        info="Create additional translation file"
                    )

                # Process Button
                process_btn = gr.Button("🚀 Process Media", variant="primary", size="lg")

        # Output Section
        with gr.Row():
            with gr.Column():
                status_output = gr.Markdown(label="Status")
                preview_output = gr.Textbox(label="Transcription Preview", lines=10)
                path_output = gr.Textbox(label="Output Directory", interactive=False)

        # Connect the pipeline
        process_btn.click(
            fn=process_media,
            inputs=[
                uploaded_file, url_input,
                output_format, video_quality,
                auth_username, auth_password,
                model_size, language, task, word_timestamps,
                save_video, save_audio, save_markdown,
                save_text, save_srt, save_json,
                translate_language
            ],
            outputs=[status_output, preview_output, path_output]
        )

        # Clear URL when file is uploaded
        uploaded_file.change(
            fn=lambda x: "" if x else None,
            inputs=[uploaded_file],
            outputs=[url_input]
        )

    return demo

if __name__ == "__main__":
    demo = create_interface()

    # Get port from environment or use default
    port = int(os.environ.get('GRADIO_SERVER_PORT', 7861))

    print("🚀 Launching Media Pipeline V2...")
    print(f"📱 Opening browser at http://localhost:{port}")
    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        inbrowser=True,  # Auto-open browser
        share=False,
        show_error=True
    )
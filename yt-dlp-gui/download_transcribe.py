#!/usr/bin/env python3
"""
Download YouTube video and transcribe it
Combines yt-dlp + Whisper
"""

import subprocess
import whisper
import sys
from pathlib import Path

def download_and_transcribe(url: str, output_dir: str = "transcripts"):
    """
    Download video, extract audio, and transcribe
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    print(f"📥 Downloading video: {url}")
    
    # Download audio with yt-dlp
    audio_file = output_path / "temp_audio.mp3"
    
    result = subprocess.run([
        "yt-dlp",
        "-x",  # Extract audio
        "--audio-format", "mp3",
        "-o", str(audio_file),
        url
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Download failed: {result.stderr}")
        sys.exit(1)
    
    print(f"✅ Audio downloaded: {audio_file}")
    
    # Transcribe with Whisper
    print("🎤 Transcribing audio...")
    model = whisper.load_model("turbo")
    result = model.transcribe(str(audio_file))
    
    # Save transcript
    transcript_file = output_path / "transcript.txt"
    with open(transcript_file, "w") as f:
        f.write(result["text"])
    
    # Save segments
    segments_file = output_path / "segments.txt"
    with open(segments_file, "w") as f:
        for seg in result["segments"]:
            f.write(f"[{seg['start']:.1f}s → {seg['end']:.1f}s] {seg['text']}\n")
    
    print(f"\n✅ Transcription complete!")
    print(f"📄 Transcript: {transcript_file}")
    print(f"📋 Segments: {segments_file}")
    print(f"🎵 Audio: {audio_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python download_transcribe.py <youtube_url>")
        print("\nExample:")
        print("  python download_transcribe.py https://www.youtube.com/watch?v=...")
        sys.exit(1)
    
    url = sys.argv[1]
    download_and_transcribe(url)

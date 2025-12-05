#!/usr/bin/env python3
"""
Simple audio extractor from MP4 files
"""

import sys
from pathlib import Path
from pydub import AudioSegment

def extract_audio(input_file, output_format='mp3'):
    """
    Extract audio from MP4 file

    Args:
        input_file: Path to input MP4 file
        output_format: Output format (mp3, wav, m4a, etc.)
    """
    input_path = Path(input_file)

    if not input_path.exists():
        print(f"❌ Error: File '{input_file}' not found")
        return

    # Generate output filename
    output_file = input_path.with_suffix(f'.{output_format}')

    try:
        print(f"📥 Loading video: {input_file}")
        video = AudioSegment.from_file(input_file, format="mp4")

        print(f"💾 Extracting audio to: {output_file}")
        video.export(output_file, format=output_format)

        print(f"✅ Success! Audio saved to: {output_file}")

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_audio.py <input.mp4> [output_format]")
        print("Example: python extract_audio.py video.mp4 mp3")
        print("Formats: mp3, wav, m4a, flac")
        sys.exit(1)

    input_file = sys.argv[1]
    output_format = sys.argv[2] if len(sys.argv) > 2 else 'mp3'

    extract_audio(input_file, output_format)
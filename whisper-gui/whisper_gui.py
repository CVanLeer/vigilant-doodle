"""
Whisper GUI - Interactive parameter selection and execution
Minimal Gradio implementation for Whisper transcription
"""

import gradio as gr
import whisper
import torch
import os
import subprocess
from pathlib import Path
from typing import Optional, Tuple

# Load model once (cache)
model = None
current_device = None

def get_available_device():
    """Detect best available device"""
    if torch.cuda.is_available():
        return "cuda"
    elif torch.backends.mps.is_available():
        return "mps"  # Apple Silicon
    else:
        return "cpu"

def load_whisper_model(model_name: str, device: str = None):
    """Load Whisper model with caching"""
    global model, current_device
    
    if device is None:
        device = get_available_device()
    
    if model is None or (hasattr(model, 'name') and model.name != model_name) or current_device != device:
        model = whisper.load_model(model_name, device=device)
        model.name = model_name
        current_device = device
        print(f"✓ Loaded {model_name} on {device}")
    
    return model

def transcribe_audio(
    audio_file,
    model_name: str = "base",
    language: Optional[str] = None,
    task: str = "transcribe",
    word_timestamps: bool = False,
    initial_prompt: Optional[str] = None,
    temperature: float = 0.0,
    device: str = "auto",
    precision: str = "FP16",
) -> Tuple[str, str]:
    """
    Transcribe audio file with Whisper
    
    Returns:
        (full_text, segments_json)
    """
    if audio_file is None:
        return "❌ No audio file provided", ""
    
    # Start caffeinate to prevent sleep during transcription
    caffeinate_process = None
    try:
        # Prevent Mac from sleeping during transcription
        caffeinate_process = subprocess.Popen(
            ["caffeinate", "-i"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print("☕ Caffeinate active - Mac will not sleep during transcription")
        
        # Determine device
        actual_device = get_available_device() if device == "auto" else device
        
        # Determine FP16 setting
        use_fp16 = (precision == "FP16")
        
        # If CPU, force FP32
        if actual_device == "cpu" and use_fp16:
            use_fp16 = False
            precision_note = "\n⚠️ Note: CPU doesn't support FP16, using FP32"
        else:
            precision_note = ""
        
        # Load model
        model = load_whisper_model(model_name, device=actual_device)
        
        # Transcribe
        result = model.transcribe(
            audio_file,
            language=language if language != "Auto-detect" else None,
            task=task.lower(),
            word_timestamps=word_timestamps,
            initial_prompt=initial_prompt if initial_prompt else None,
            temperature=temperature,
            fp16=use_fp16,
        )
        
        # Format output
        full_text = f"🎯 Device: {actual_device.upper()} | Precision: {'FP16' if use_fp16 else 'FP32'}{precision_note}\n☕ Sleep prevented during processing\n\n"
        full_text += result["text"]
        
        # Format segments
        segments_output = []
        for seg in result["segments"]:
            start = seg["start"]
            end = seg["end"]
            text = seg["text"]
            segments_output.append(f"[{start:.1f}s → {end:.1f}s] {text}")
        
        segments_str = "\n".join(segments_output)
        
        return full_text, segments_str
        
    except Exception as e:
        return f"❌ Error: {str(e)}", ""
    finally:
        # Stop caffeinate when done
        if caffeinate_process:
            caffeinate_process.terminate()
            print("☕ Caffeinate stopped - Mac can sleep normally")

# Build Gradio Interface
with gr.Blocks(title="Whisper Transcription GUI") as demo:
    gr.Markdown("# 🎤 Whisper Transcription Tool")
    gr.Markdown("Upload audio and configure parameters to transcribe with OpenAI Whisper")
    
    # Display available device
    available_device = get_available_device()
    device_emoji = "🚀" if available_device in ["cuda", "mps"] else "💻"
    gr.Markdown(f"{device_emoji} **Detected Device:** {available_device.upper()}")
    
    with gr.Row():
        # LEFT SIDEBAR - Tool Selection (expandable for multi-tool)
        with gr.Column(scale=1):
            gr.Markdown("### 🛠️ Tools")
            tool_selector = gr.Radio(
                choices=["Whisper Transcription"],
                value="Whisper Transcription",
                label="Select Tool",
                interactive=True
            )
            gr.Markdown("---")
            gr.Markdown("**Quick Tips:**")
            gr.Markdown("- `tiny`: Fastest, lowest quality")
            gr.Markdown("- `base`: Good balance")
            gr.Markdown("- `small`: Better accuracy")
            gr.Markdown("- `turbo`: Fast + accurate ⭐")
            gr.Markdown("---")
            gr.Markdown("**M3 MacBook Air:**")
            gr.Markdown("- Use **MPS** device")
            gr.Markdown("- **FP16** for speed")
            gr.Markdown("- ~3x faster than CPU")
        
        # RIGHT PANEL - Parameters & Execution
        with gr.Column(scale=3):
            # File Input
            audio_input = gr.Audio(
                sources=["upload", "microphone"],
                type="filepath",
                label="📁 Audio File"
            )
            
            # Parameters (collapsible sections)
            with gr.Accordion("⚙️ Model Settings", open=True):
                model_dropdown = gr.Dropdown(
                    choices=["tiny", "base", "small", "medium", "turbo", "large-v3"],
                    value="turbo",
                    label="Model Size",
                    info="Larger = more accurate but slower"
                )
                
                language_dropdown = gr.Dropdown(
                    choices=["Auto-detect", "en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko"],
                    value="Auto-detect",
                    label="Language",
                    info="Auto-detect or specify language code"
                )
                
                task_radio = gr.Radio(
                    choices=["Transcribe", "Translate"],
                    value="Transcribe",
                    label="Task",
                    info="Transcribe = same language, Translate = to English"
                )
            
            with gr.Accordion("🔧 Performance Settings", open=True):
                device_radio = gr.Radio(
                    choices=["auto", "mps", "cpu"],
                    value="auto",
                    label="Device",
                    info="auto = use best available (MPS for M3)"
                )
                
                precision_radio = gr.Radio(
                    choices=["FP16", "FP32"],
                    value="FP16",
                    label="Precision",
                    info="FP16 = faster (2x speed on MPS), FP32 = slightly more accurate"
                )
            
            with gr.Accordion("🔧 Advanced Options", open=False):
                word_timestamps_check = gr.Checkbox(
                    label="Extract Word Timestamps",
                    value=False,
                    info="Get timing for each word (slower)"
                )
                
                initial_prompt_text = gr.Textbox(
                    label="Initial Prompt (Optional)",
                    placeholder="Custom vocabulary, proper nouns, context...",
                    info="Help Whisper with domain-specific terms",
                    lines=2
                )
                
                temperature_slider = gr.Slider(
                    minimum=0.0,
                    maximum=1.0,
                    value=0.0,
                    step=0.1,
                    label="Temperature",
                    info="0 = deterministic, >0 = more random"
                )
            
            # Execute Button
            transcribe_btn = gr.Button("🚀 Transcribe", variant="primary", size="lg")
            
            # Outputs
            gr.Markdown("### 📄 Results")
            with gr.Tabs():
                with gr.Tab("Full Transcript"):
                    full_text_output = gr.Textbox(
                        label="Complete Transcription",
                        lines=10,
                        max_lines=20
                    )
                
                with gr.Tab("Timestamped Segments"):
                    segments_output = gr.Textbox(
                        label="Segments with Timestamps",
                        lines=10,
                        max_lines=20
                    )
    
    # Wire up the transcribe function
    transcribe_btn.click(
        fn=transcribe_audio,
        inputs=[
            audio_input,
            model_dropdown,
            language_dropdown,
            task_radio,
            word_timestamps_check,
            initial_prompt_text,
            temperature_slider,
            device_radio,
            precision_radio,
        ],
        outputs=[full_text_output, segments_output]
    )

# Launch
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",  # Allow external access
        server_port=7860,
        share=False,  # Set True to create public link
        inbrowser=True,  # Auto-open browser
    )

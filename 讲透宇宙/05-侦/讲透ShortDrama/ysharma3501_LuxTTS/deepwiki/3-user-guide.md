<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · page 3 User Guide · fetched 2026-11-12 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- zipvoice/luxvoice.py

</details>



This guide provides comprehensive documentation for using the LuxTTS/ZipVoice system for text-to-speech synthesis and voice cloning tasks. It covers all available interfaces, from the high-level LuxTTS API to command-line inference scripts, and explains the parameters that control synthesis quality and characteristics.

**Scope**: This page introduces the different usage patterns and guides you to the appropriate documentation for your use case. For installation and initial setup, see [Getting Started](#2). For training your own models, see [Data Preparation](#4) and [Training](#5). For architectural details, see [Architecture](#7).

## Usage Patterns Overview

The system provides three primary interfaces for speech synthesis, each optimized for different use cases:

| Interface | Primary File | Best For | Performance | Complexity |
|-----------|-------------|----------|-------------|------------|
| **LuxTTS API** | `zipvoice/luxvoice.py` | Programmatic access, voice cloning | >150x RT (GPU), >1x RT (CPU) | Low |
| **Standard TTS CLI** | `zipvoice/bin/infer_zipvoice.py` | Single-speaker batch processing | Configurable via model variant | Medium |
| **Dialog TTS CLI** | `zipvoice/bin/infer_zipvoice_dialog.py` | Multi-speaker conversations | Depends on model | Medium |
| **ONNX Runtime CLI** | `zipvoice/bin/infer_zipvoice_onnx.py` | Cross-platform deployment | Optimized for production | Low |

**Sources**: [README.md:1-135](), [zipvoice/luxvoice.py:1-53]()

## System Interfaces and Code Mapping

The following diagram maps user-facing interfaces to their implementing code entities:

```mermaid
graph TB
    subgraph "User Interfaces"
        API["LuxTTS API<br/>(Python Import)"]
        CLI_STD["Standard TTS CLI"]
        CLI_DLG["Dialog TTS CLI"]
        CLI_ONNX["ONNX Runtime CLI"]
    end
    
    subgraph "Implementation Files"
        LUXVOICE["zipvoice/luxvoice.py<br/>LuxTTS class"]
        INFER_ZV["zipvoice/bin/infer_zipvoice.py<br/>main()"]
        INFER_DLG["zipvoice/bin/infer_zipvoice_dialog.py<br/>main()"]
        INFER_ONNX["zipvoice/bin/infer_zipvoice_onnx.py<br/>main()"]
    end
    
    subgraph "Core Functions"
        MODELING["zipvoice/modeling_utils.py"]
        ONNX_MOD["zipvoice/onnx_modeling.py"]
        PROCESS_AUDIO["process_audio()"]
        GENERATE_GPU["generate()"]
        GENERATE_CPU["generate_cpu()"]
        LOAD_GPU["load_models_gpu()"]
        LOAD_CPU["load_models_cpu()"]
    end
    
    subgraph "Model Loading"
        HF["HuggingFace Hub<br/>YatharthS/LuxTTS"]
        K2FSA["k2-fsa/ZipVoice"]
    end
    
    API --> LUXVOICE
    CLI_STD --> INFER_ZV
    CLI_DLG --> INFER_DLG
    CLI_ONNX --> INFER_ONNX
    
    LUXVOICE --> MODELING
    LUXVOICE --> ONNX_MOD
    INFER_ZV --> MODELING
    INFER_DLG --> MODELING
    INFER_ONNX --> ONNX_MOD
    
    MODELING --> PROCESS_AUDIO
    MODELING --> GENERATE_GPU
    MODELING --> LOAD_GPU
    ONNX_MOD --> GENERATE_CPU
    ONNX_MOD --> LOAD_CPU
    
    LUXVOICE --> HF
    INFER_ZV --> K2FSA
    INFER_DLG --> K2FSA
    INFER_ONNX --> K2FSA
```

**Sources**: [zipvoice/luxvoice.py:1-53](), [README.md:40-99]()

## Standard TTS Workflow

The typical workflow for text-to-speech synthesis follows a two-phase process across all interfaces:

```mermaid
flowchart TD
    START["User Input"]
    
    subgraph "Phase 1: Prompt Encoding"
        PROMPT_FILE["Reference Audio File<br/>.wav, .mp3, etc."]
        ENCODE_METHOD["encode_prompt()<br/>(LuxTTS API)"]
        TRANSCRIBE["Transcribe Audio<br/>transcriber.transcribe()"]
        TOKENIZE_PROMPT["Tokenize Transcript<br/>tokenizer.encode()"]
        EXTRACT_FEAT["Extract Features<br/>feature_extractor.extract()"]
        ENCODE_DICT["encode_dict<br/>{prompt_tokens, prompt_features,<br/>prompt_features_lens, prompt_rms}"]
    end
    
    subgraph "Phase 2: Speech Generation"
        TARGET_TEXT["Target Text<br/>(String)"]
        GEN_METHOD["generate_speech()<br/>(LuxTTS API)"]
        TOKENIZE_TEXT["Tokenize Text<br/>tokenizer.encode()"]
        FLOW_MATCH["Flow Matching Sampling<br/>model.sample()"]
        VOCODER["Vocoder Decoding<br/>vocos.decode()"]
        OUTPUT["Audio Waveform<br/>torch.Tensor @ 48kHz"]
    end
    
    START --> PROMPT_FILE
    START --> TARGET_TEXT
    
    PROMPT_FILE --> ENCODE_METHOD
    ENCODE_METHOD --> TRANSCRIBE
    TRANSCRIBE --> TOKENIZE_PROMPT
    TOKENIZE_PROMPT --> EXTRACT_FEAT
    EXTRACT_FEAT --> ENCODE_DICT
    
    TARGET_TEXT --> GEN_METHOD
    ENCODE_DICT --> GEN_METHOD
    GEN_METHOD --> TOKENIZE_TEXT
    TOKENIZE_TEXT --> FLOW_MATCH
    ENCODE_DICT --> FLOW_MATCH
    FLOW_MATCH --> VOCODER
    VOCODER --> OUTPUT
```

**Sources**: [zipvoice/luxvoice.py:30-52](), [README.md:46-68]()

## Core Components and Parameters

All interfaces interact with the same core components, controlled by a common set of parameters:

### Components Table

| Component | Class/Module | Purpose | Loaded By |
|-----------|-------------|---------|-----------|
| Text Encoder | Part of flow matching model | Converts text tokens to embeddings | `load_models_gpu()` / `load_models_cpu()` |
| Flow Matching Model | ZipVoice-Distill | Generates mel-spectrogram features | `load_models_gpu()` / `load_models_cpu()` |
| Feature Extractor | VocosFbank | Extracts acoustic features from audio | `load_models_gpu()` / `load_models_cpu()` |
| Vocoder | Custom 48kHz Vocos | Converts features to waveform | `load_models_gpu()` / `load_models_cpu()` |
| Tokenizer | EmiliaTokenizer | Converts text to token IDs | `load_models_gpu()` / `load_models_cpu()` |
| Transcriber | Audio transcription model | Converts audio to text | `load_models_gpu()` / `load_models_cpu()` |

### Key Parameters

The following parameters control synthesis behavior across all interfaces:

| Parameter | Location | Type | Default | Purpose |
|-----------|----------|------|---------|---------|
| `num_steps` | `generate_speech()` | int | 4 | Flow matching sampling steps (higher = better quality, slower) |
| `guidance_scale` | `generate_speech()` | float | 3.0 | Classifier-free guidance strength (higher = more prompt adherence) |
| `t_shift` | `generate_speech()` | float | 0.5 | Sampling temperature control (higher = better quality, potential WER issues) |
| `speed` | `generate_speech()` | float | 1.0 | Speech rate multiplier (lower = slower speech) |
| `return_smooth` | `generate_speech()` | bool | False | Enable smoother output (may reduce clarity) |
| `rms` | `encode_prompt()` | float | 0.001 | Target RMS volume for output audio |
| `duration` | `encode_prompt()` | float | 5 | Duration in seconds of reference audio to use |

For detailed parameter tuning guidance, see [Parameters and Tuning](#3.3).

**Sources**: [zipvoice/luxvoice.py:30-52](), [README.md:70-99]()

## Choosing the Right Interface

```mermaid
flowchart TD
    START["What is your use case?"]
    
    PROG["Need programmatic<br/>Python API?"]
    MULTI["Multi-speaker<br/>conversation?"]
    BATCH["Large batch<br/>processing?"]
    CROSS["Cross-platform<br/>deployment?"]
    
    USE_API["Use LuxTTS API<br/>See section 3.1"]
    USE_STD["Use Standard TTS CLI<br/>See section 3.2.1"]
    USE_DLG["Use Dialog TTS CLI<br/>See section 3.2.2"]
    USE_ONNX["Use ONNX Runtime CLI<br/>See section 3.2.3"]
    
    START --> PROG
    PROG -->|Yes| USE_API
    PROG -->|No| MULTI
    MULTI -->|Yes| USE_DLG
    MULTI -->|No| BATCH
    BATCH -->|Yes| CROSS
    BATCH -->|No| USE_STD
    CROSS -->|Yes| USE_ONNX
    CROSS -->|No| USE_STD
```

### Detailed Recommendations

**Use LuxTTS API when:**
- Integrating TTS into Python applications
- Building web services or APIs
- Need simple voice cloning with minimal setup
- Want automatic model download from HuggingFace
- Reference: See [LuxTTS API Reference](#3.1)

**Use Standard TTS CLI when:**
- Processing single-speaker content
- Need fine-grained control over model variants
- Want to process long texts with automatic chunking
- Working with custom checkpoints
- Reference: See [Standard TTS Inference](#3.2.1)

**Use Dialog TTS CLI when:**
- Generating multi-speaker conversations
- Need speaker turn management
- Want mono or stereo spatial separation
- Processing structured dialog data
- Reference: See [Dialog TTS Inference](#3.2.2)

**Use ONNX Runtime CLI when:**
- Deploying to production environments
- Need cross-platform compatibility
- Want INT8 quantization for smaller models
- CPU-only inference required
- Reference: See [ONNX Runtime Inference](#3.2.3)

**Sources**: [README.md:1-135]()

## Quick Reference: Common Tasks

### Task 1: Voice Cloning with LuxTTS API

```python
from zipvoice.luxvoice import LuxTTS

# Initialize
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda')

# Encode reference voice
encoded_prompt = lux_tts.encode_prompt('reference.wav', rms=0.01)

# Generate speech
text = "Hello, this is a test."
audio = lux_tts.generate_speech(text, encoded_prompt, num_steps=4)
```

Implementation: [zipvoice/luxvoice.py:9-52]()

### Task 2: Batch Processing with CLI

```bash
python -m zipvoice.bin.infer_zipvoice \
    --model-dir /path/to/checkpoint \
    --prompt-wav prompt.wav \
    --prompt-text "prompt transcript" \
    --target-text "target text" \
    --output-wav output.wav \
    --num-steps 8
```

Implementation: Use `infer_zipvoice.py` for single-speaker batch processing

### Task 3: Multi-Speaker Dialog

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-dir /path/to/dialog/checkpoint \
    --input-json dialog.json \
    --output-wav conversation.wav \
    --stereo  # Optional: separate speakers L/R
```

Implementation: Use `infer_zipvoice_dialog.py` for conversation synthesis

### Task 4: Production Deployment with ONNX

```bash
python -m zipvoice.bin.infer_zipvoice_onnx \
    --text-encoder text_encoder.onnx \
    --fm-decoder fm_decoder.onnx \
    --prompt-wav prompt.wav \
    --text "target text" \
    --output output.wav
```

Implementation: Use `infer_zipvoice_onnx.py` for optimized inference

**Sources**: [README.md:40-99]()

## Device Selection and Performance

The system supports both GPU and CPU inference with different performance characteristics:

| Device | Configuration | Performance | Memory | Use Case |
|--------|--------------|-------------|---------|----------|
| CUDA GPU | `device='cuda'` | >150x realtime | ~1GB VRAM | Primary inference |
| CPU | `device='cpu'`, `threads=N` | >1x realtime | ~2GB RAM | CPU-only systems |
| ONNX CPU | ONNX Runtime | Optimized | <1GB RAM | Production deployment |
| TensorRT | `.trt` engine | Maximum | ~1GB VRAM | NVIDIA GPU production |

**Configuration in LuxTTS API:**
```python
# GPU inference
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda')

# CPU inference with 4 threads
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cpu', threads=4)
```

Implementation: [zipvoice/luxvoice.py:9-18]()

**Sources**: [README.md:16-25](), [zipvoice/luxvoice.py:9-27]()

## Model Variants

The system includes multiple model variants optimized for different speed/quality tradeoffs:

| Model | Steps | Guidance | Quality | Speed | Used By |
|-------|-------|----------|---------|-------|---------|
| ZipVoice | 16 | 1.0 | Highest | Baseline | `infer_zipvoice.py` |
| ZipVoice-Distill | 8 | 3.0 | High | 2x faster | LuxTTS API, CLI scripts |
| ZipVoice-Dialog | 16 | 1.0 | High | Baseline | `infer_zipvoice_dialog.py` |
| ZipVoice-Dialog-Stereo | 16 | 1.0 | High | Baseline | `infer_zipvoice_dialog.py` (stereo mode) |

The LuxTTS API defaults to **ZipVoice-Distill** with 4-step inference, providing the optimal balance between speed and quality for most use cases.

For detailed model architecture information, see [Model Variants](#7.2).

**Sources**: [README.md:108-110]()

## Best Practices

### Audio Quality Recommendations

1. **Reference Audio Duration**: Use at least 3 seconds of clean reference audio
   - Controlled by `duration` parameter in `encode_prompt()`
   - Default: 5 seconds
   - For high-quality results: Set to 1000 to use entire file

2. **Volume Control**: Adjust `rms` parameter to control output loudness
   - Recommended: 0.01
   - Higher values = louder output
   - Set in `encode_prompt(rms=0.01)`

3. **Metallic Artifacts**: Use `return_smooth=True` if you hear metallic sounds
   - Trades clarity for smoothness
   - Set in `generate_speech(return_smooth=True)`

4. **Pronunciation vs Quality**: Balance `t_shift` parameter
   - Lower values: Better pronunciation, lower quality
   - Higher values: Better quality, potential WER issues
   - Default: 0.5
   - Recommended range: 0.3-0.9

**Sources**: [README.md:100-103]()

### Performance Optimization

1. **Sampling Steps**: Reduce `num_steps` for faster inference
   - Minimum viable: 3
   - Recommended: 4
   - High quality: 8-16

2. **Reference Duration**: Lower `duration` for faster encoding
   - Faster encoding: `duration=1`
   - Standard: `duration=5`
   - No artifacts: `duration=1000`

3. **Batch Processing**: Use CLI scripts for processing multiple files

4. **Production Deployment**: Use ONNX or TensorRT export for maximum efficiency
   - See [ONNX Export](#6.2) and [TensorRT Export](#6.3)

**Sources**: [README.md:80-86]()

## Navigation

This User Guide is organized into the following sections:

- **[3.1 LuxTTS API Reference](#3.1)**: Complete API documentation for the `LuxTTS` class
- **[3.2 Command-Line Inference](#3.2)**: Overview of CLI inference scripts
  - **[3.2.1 Standard TTS Inference](#3.2.1)**: Single-speaker TTS with `infer_zipvoice.py`
  - **[3.2.2 Dialog TTS Inference](#3.2.2)**: Multi-speaker conversations with `infer_zipvoice_dialog.py`
  - **[3.2.3 ONNX Runtime Inference](#3.2.3)**: Optimized inference with `infer_zipvoice_onnx.py`
- **[3.3 Parameters and Tuning](#3.3)**: Detailed parameter reference and tuning guide

For first-time setup, start with [Getting Started](#2). For training custom models, see [Training](#5).

**Sources**: [README.md:1-135](), [zipvoice/luxvoice.py:1-53]()

---


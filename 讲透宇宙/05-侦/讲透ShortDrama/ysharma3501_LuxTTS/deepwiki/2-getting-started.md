<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt
- zipvoice/luxvoice.py

</details>



## Purpose and Scope

This section guides you through installing LuxTTS and running your first text-to-speech generation. It covers the prerequisites, installation process, and basic workflow for voice cloning using the LuxTTS API.

For detailed installation instructions, see [Installation](#2.1). For a complete working example, see [Quick Start with LuxTTS API](#2.2). For comprehensive API documentation, see [LuxTTS API Reference](#3.1).

**Sources:** [README.md:27-99]()

---

## Prerequisites

Before installing LuxTTS, ensure your system meets the following requirements:

| Requirement | Details |
|------------|---------|
| **Python Version** | Python 3.8 or higher |
| **Hardware (GPU)** | NVIDIA GPU with ≥1GB VRAM (CUDA-compatible) |
| **Hardware (CPU)** | Multi-core CPU (2+ threads recommended) |
| **Storage** | ~2GB for model files and dependencies |
| **Operating System** | Linux, macOS, or Windows with WSL |

### Performance Expectations

| Environment | Speed | Notes |
|------------|-------|-------|
| **Single GPU** | >150x realtime | Recommended for production use |
| **CPU** | >1x realtime | Viable for development and low-volume generation |

**Sources:** [README.md:16-25]()

---

## Setup Overview

The LuxTTS setup process follows three main phases:

```mermaid
graph LR
    A["Phase 1:<br/>Installation"] --> B["Phase 2:<br/>Model Loading"]
    B --> C["Phase 3:<br/>Inference"]
    
    A --> A1["Clone Repository"]
    A --> A2["Install Dependencies"]
    
    B --> B1["Initialize LuxTTS"]
    B --> B2["Download Models<br/>(automatic)"]
    
    C --> C1["Encode Prompt"]
    C --> C2["Generate Speech"]
```

**Workflow Diagram: LuxTTS Setup Process**

Each phase is self-contained and verifiable before proceeding to the next.

**Sources:** [README.md:33-68]()

---

## Basic Workflow

LuxTTS uses a two-stage inference pattern optimized for voice cloning:

```mermaid
graph TB
    subgraph "Stage 1: Prompt Encoding"
        AUDIO["Reference Audio<br/>(.wav/.mp3)"]
        ENCODE["encode_prompt()"]
        DICT["encode_dict<br/>{prompt_tokens,<br/>prompt_features,<br/>prompt_features_lens,<br/>prompt_rms}"]
    end
    
    subgraph "Stage 2: Speech Generation"
        TEXT["Target Text"]
        GEN["generate_speech()"]
        WAV["Output Audio<br/>(48kHz torch.Tensor)"]
    end
    
    subgraph "LuxTTS Class Components"
        LUXINIT["LuxTTS.__init__()"]
        MODEL["self.model<br/>(ZipVoice-Distill)"]
        VOCOS["self.vocos<br/>(48kHz Vocoder)"]
        TOK["self.tokenizer<br/>(EmiliaTokenizer)"]
        TRANS["self.transcriber<br/>(Audio Transcriber)"]
        FE["self.feature_extractor<br/>(VocosFbank)"]
    end
    
    LUXINIT --> MODEL
    LUXINIT --> VOCOS
    LUXINIT --> TOK
    LUXINIT --> TRANS
    LUXINIT --> FE
    
    AUDIO --> ENCODE
    ENCODE --> TRANS
    ENCODE --> TOK
    ENCODE --> FE
    ENCODE --> DICT
    
    TEXT --> GEN
    DICT --> GEN
    GEN --> TOK
    GEN --> MODEL
    GEN --> VOCOS
    GEN --> WAV
```

**Workflow Diagram: LuxTTS Two-Stage Inference Pipeline**

### Stage 1: Prompt Encoding

The `encode_prompt()` method processes reference audio to extract voice characteristics:

1. **Transcription:** Automatic speech recognition generates text from audio
2. **Tokenization:** Text converted to token IDs using `EmiliaTokenizer`
3. **Feature Extraction:** Audio converted to mel-spectrogram features using `VocosFbank`
4. **RMS Normalization:** Volume normalized to target level (default: 0.001)

The output `encode_dict` contains all voice characteristics needed for cloning.

### Stage 2: Speech Generation

The `generate_speech()` method synthesizes speech matching the reference voice:

1. **Text Tokenization:** Target text converted to token IDs
2. **Flow Matching:** Model generates mel-spectrogram from tokens and prompt features
3. **Vocoding:** Mel-spectrogram decoded to 48kHz waveform
4. **Post-processing:** Audio normalized and returned as `torch.Tensor`

**Sources:** [zipvoice/luxvoice.py:30-52](), [README.md:40-68]()

---

## Key Code Entities

Understanding these core components is essential for working with LuxTTS:

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `LuxTTS` | Class | [zipvoice/luxvoice.py:4-52]() | Primary API wrapper for voice cloning |
| `encode_prompt()` | Method | [zipvoice/luxvoice.py:30-35]() | Extract voice characteristics from reference audio |
| `generate_speech()` | Method | [zipvoice/luxvoice.py:37-52]() | Synthesize speech from text and encoded prompt |
| `load_models_gpu()` | Function | zipvoice/modeling_utils.py | Load all models to GPU memory |
| `load_models_cpu()` | Function | zipvoice/modeling_utils.py | Load all models with ONNX Runtime for CPU |
| `process_audio()` | Function | zipvoice/modeling_utils.py | Process reference audio through transcription and feature extraction |
| `generate()` | Function | zipvoice/modeling_utils.py | Core flow matching inference (GPU) |
| `generate_cpu()` | Function | zipvoice/onnx_modeling.py | Core flow matching inference (CPU/ONNX) |

**Sources:** [zipvoice/luxvoice.py:1-52]()

---

## Device Selection

LuxTTS automatically selects the appropriate backend based on the `device` parameter:

```mermaid
graph TB
    INIT["LuxTTS.__init__<br/>(device='cuda' or 'cpu')"]
    
    GPU_CHECK{"device == 'cuda'?"}
    
    GPU_PATH["load_models_gpu()"]
    CPU_PATH["load_models_cpu()"]
    
    GPU_MODELS["PyTorch Models<br/>(CUDA tensors)"]
    CPU_MODELS["ONNX Models<br/>(CPU tensors)"]
    
    GPU_INFER["generate()<br/>(PyTorch inference)"]
    CPU_INFER["generate_cpu()<br/>(ONNX Runtime)"]
    
    INIT --> GPU_CHECK
    GPU_CHECK -->|Yes| GPU_PATH
    GPU_CHECK -->|No| CPU_PATH
    
    GPU_PATH --> GPU_MODELS
    CPU_PATH --> CPU_MODELS
    
    GPU_MODELS --> GPU_INFER
    CPU_MODELS --> CPU_INFER
```

**Diagram: Device Backend Selection Flow**

### GPU Backend (PyTorch)
- **Models:** Full PyTorch models loaded to CUDA
- **Precision:** FP32 (FP16 support planned)
- **Speed:** >150x realtime
- **Memory:** ~1GB VRAM

### CPU Backend (ONNX Runtime)
- **Models:** ONNX-exported models with optimized graph
- **Threading:** Configurable via `threads` parameter
- **Speed:** >1x realtime (depends on CPU cores)
- **Memory:** ~2GB RAM

**Sources:** [zipvoice/luxvoice.py:9-27](), [README.md:43]()

---

## Model Download and Caching

LuxTTS uses HuggingFace Hub for automatic model management:

```mermaid
graph LR
    INIT["LuxTTS('YatharthS/LuxTTS')"]
    
    CHECK{"Models cached<br/>locally?"}
    
    CACHE["Load from<br/>~/.cache/huggingface"]
    DOWNLOAD["Download from<br/>HuggingFace Hub"]
    
    MODELS["Models Loaded:<br/>- ZipVoice-Distill<br/>- 48kHz Vocoder<br/>- EmiliaTokenizer<br/>- Transcriber<br/>- Feature Extractor"]
    
    INIT --> CHECK
    CHECK -->|Yes| CACHE
    CHECK -->|No| DOWNLOAD
    
    CACHE --> MODELS
    DOWNLOAD --> MODELS
```

**Diagram: Model Loading and Caching**

Models are downloaded on first run and cached for subsequent uses. Total download size: ~1.5GB.

**Sources:** [zipvoice/luxvoice.py:9-18](), [README.md:42-44]()

---

## Minimum Working Example

The following code demonstrates the complete workflow from installation to audio generation:

```python
# Step 1: Install (run in terminal)
# git clone https://github.com/ysharma3501/LuxTTS.git
# cd LuxTTS
# pip install -r requirements.txt

# Step 2: Import and initialize
from zipvoice.luxvoice import LuxTTS
import soundfile as sf

lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda', threads=2)

# Step 3: Encode reference audio
prompt_audio = 'path/to/reference.wav'
encoded_prompt = lux_tts.encode_prompt(prompt_audio, rms=0.01)

# Step 4: Generate speech
text = "Hey, what's up? I'm feeling really great if you ask me honestly!"
final_wav = lux_tts.generate_speech(text, encoded_prompt, num_steps=4)

# Step 5: Save output
final_wav = final_wav.numpy().squeeze()
sf.write('output.wav', final_wav, 48000)
```

**Code Structure:** [README.md:40-68]()

This example produces a 48kHz audio file matching the voice characteristics of `reference.wav`.

**Sources:** [README.md:40-68]()

---

## Key Parameters

Understanding these parameters is essential for basic usage:

| Parameter | Location | Type | Default | Description |
|-----------|----------|------|---------|-------------|
| `device` | `LuxTTS.__init__()` | str | 'cuda' | Device backend: 'cuda' or 'cpu' |
| `threads` | `LuxTTS.__init__()` | int | 4 | CPU threads for ONNX Runtime (CPU only) |
| `rms` | `encode_prompt()` | float | 0.001 | Target volume level (0.01 recommended) |
| `duration` | `encode_prompt()` | float | 5 | Max reference audio duration in seconds |
| `num_steps` | `generate_speech()` | int | 4 | Flow matching sampling steps (3-4 optimal) |
| `guidance_scale` | `generate_speech()` | float | 3.0 | Classifier-free guidance strength |
| `t_shift` | `generate_speech()` | float | 0.5 | Sampling temperature control (0.5-0.9) |
| `speed` | `generate_speech()` | float | 1.0 | Speech speed multiplier |
| `return_smooth` | `generate_speech()` | bool | False | Enable smoothing (reduces artifacts) |

For detailed parameter tuning, see [Parameters and Tuning](#3.3).

**Sources:** [zipvoice/luxvoice.py:30-52](), [README.md:70-99]()

---

## Common Issues and Quick Fixes

| Issue | Symptom | Solution |
|-------|---------|----------|
| **CUDA Out of Memory** | RuntimeError during initialization | Reduce `duration` parameter or use `device='cpu'` |
| **Metallic Artifacts** | Output audio sounds metallic | Set `return_smooth=True` in `generate_speech()` |
| **Slow First Run** | 10+ second delay on first call | Normal - librosa initialization (cached afterward) |
| **Poor Voice Cloning** | Generated voice doesn't match reference | Use ≥3 second reference audio, increase `duration` to 1000 |
| **Pronunciation Errors** | Incorrect word pronunciation | Lower `t_shift` (e.g., 0.5 → 0.3) |

**Sources:** [README.md:100-103]()

---

## Next Steps

Now that you understand the basic setup and workflow:

1. **[Installation](#2.1):** Follow detailed installation steps for your environment
2. **[Quick Start with LuxTTS API](#2.2):** Run a complete working example
3. **[LuxTTS API Reference](#3.1):** Learn all API methods and parameters
4. **[Parameters and Tuning](#3.3):** Optimize quality and performance for your use case

For command-line inference tools, see [Command-Line Inference](#3.2).

**Sources:** [README.md:1-135]()

---


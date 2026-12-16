# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



## Purpose and Scope

This document provides a high-level introduction to the LuxTTS/ZipVoice codebase, explaining what the system does, its core architecture, and how the major components interact. This overview is intended for users and developers who want to understand the system before diving into specific subsystems.

For installation and quick start instructions, see [Getting Started](#2). For detailed API usage, see [LuxTTS API Reference](#3.1). For training your own models, see [Training](#5).

**Sources:** README.md

---

## What is LuxTTS?

LuxTTS is a high-performance text-to-speech (TTS) system built on the ZipVoice architecture, optimized for voice cloning and fast inference. The system takes a reference audio sample (prompt) and generates speech in that voice for arbitrary target text.

The primary interface is the `LuxTTS` class located at [zipvoice/luxvoice.py](), which provides a simplified API for voice cloning tasks. The system achieves state-of-the-art voice quality while maintaining exceptional speed (>150x realtime on GPU, >1x realtime on CPU) and efficiency (fits within 1GB VRAM).

### Relationship to ZipVoice

LuxTTS is based on the ZipVoice architecture from [k2-fsa/ZipVoice](https://github.com/k2-fsa/ZipVoice) with two key enhancements:

1. **Model Distillation**: Uses ZipVoice-Distill variant, reducing inference steps from 16 to 4 while maintaining quality through improved sampling techniques
2. **Custom Vocoder**: Employs a 48kHz vocoder (vs. standard 24kHz) for higher audio fidelity

**Sources:** README.md:108-110, README.md:16-26

---

## Key Features

| Feature | Description | Performance |
|---------|-------------|-------------|
| **Voice Cloning** | SOTA quality voice cloning from 3+ second reference audio | Comparable to models 10x larger |
| **High Fidelity** | 48kHz audio output | vs. 24kHz in most TTS models |
| **Inference Speed** | Flow matching with 4-step sampling | 150x realtime (GPU), >1x realtime (CPU) |
| **Memory Efficiency** | Compact model size | <1GB VRAM |
| **Multi-Format Support** | Accepts WAV/MP3 input | 48kHz WAV output |

**Sources:** README.md:21-25, README.md:108-114

---

## System Components

The LuxTTS repository is organized into four major subsystems:

### 1. User-Facing APIs

```mermaid
graph LR
    subgraph "Primary Interface"
        LuxTTS["LuxTTS Class<br/>zipvoice/luxvoice.py"]
    end
    
    subgraph "Alternative Interfaces"
        CLI_STD["infer_zipvoice.py<br/>Standard TTS CLI"]
        CLI_DLG["infer_zipvoice_dialog.py<br/>Dialog TTS CLI"]
        CLI_ONNX["infer_zipvoice_onnx.py<br/>ONNX Runtime CLI"]
    end
    
    subgraph "Deployment"
        HF_SPACE["HuggingFace Space<br/>Web Demo"]
        COLAB["Google Colab<br/>Notebook"]
    end
    
    LuxTTS --> HF_SPACE
    LuxTTS --> COLAB
    CLI_STD --> COLAB
    
    style LuxTTS stroke-width:3px
```

**Primary Entrypoint Diagram**

The `LuxTTS` class at [zipvoice/luxvoice.py]() is the recommended entry point, offering a high-level abstraction over the underlying models. Three command-line scripts in [zipvoice/bin/]() provide alternative interfaces for batch processing, dialog generation, and ONNX deployment.

**Sources:** README.md:40-68, zipvoice/luxvoice.py

### 2. Core Models

```mermaid
graph TB
    subgraph "Text Processing"
        TOKENIZERS["Tokenizers<br/>EmiliaTokenizer<br/>LibriTTSTokenizer<br/>EspeakTokenizer<br/>DialogTokenizer<br/>SimpleTokenizer"]
    end
    
    subgraph "Acoustic Models"
        ZV["ZipVoice<br/>16-step FM model"]
        ZVD["ZipVoice-Distill<br/>8-step FM model<br/>(default in LuxTTS)"]
        ZVDLG["ZipVoice-Dialog<br/>Mono conversation"]
        ZVDLGS["ZipVoice-Dialog-Stereo<br/>Spatial dialog"]
    end
    
    subgraph "Feature Extraction"
        VOCOS_FBANK["VocosFbank<br/>zipvoice/vocos_fbank.py"]
    end
    
    subgraph "Vocoding"
        VOCOS_24["Vocos 24kHz<br/>Standard vocoder"]
        VOCOS_48["Vocos 48kHz<br/>Custom LuxTTS vocoder"]
    end
    
    TOKENIZERS --> ZV
    TOKENIZERS --> ZVD
    TOKENIZERS --> ZVDLG
    TOKENIZERS --> ZVDLGS
    
    VOCOS_FBANK --> ZV
    VOCOS_FBANK --> ZVD
    VOCOS_FBANK --> ZVDLG
    VOCOS_FBANK --> ZVDLGS
    
    ZV --> VOCOS_24
    ZVD --> VOCOS_48
    ZVDLG --> VOCOS_24
    ZVDLGS --> VOCOS_24
    
    style ZVD stroke-width:3px
    style VOCOS_48 stroke-width:3px
```

**Model Architecture Components**

The system provides four model variants (see [Model Variants](#7.2) for detailed comparison) and five tokenizer options (see [Tokenization](#4.2)). The `LuxTTS` class specifically uses `ZipVoice-Distill` with the custom 48kHz vocoder.

**Sources:** README.md:108-110, requirements.txt:10

### 3. Training Pipeline

```mermaid
graph LR
    RAW["Raw Dataset<br/>TSV + Audio Files"]
    
    PREP["prepare_dataset.py<br/>→ Lhotse Manifests"]
    TOK["prepare_tokens.py<br/>→ Add Tokenization"]
    FBANK["compute_fbank.py<br/>→ Extract Features"]
    TRAIN["train_zipvoice.py<br/>→ Flow Matching Loss"]
    
    CKPT["PyTorch Checkpoints<br/>epoch-*.pt"]
    
    RAW --> PREP
    PREP --> TOK
    TOK --> FBANK
    FBANK --> TRAIN
    TRAIN --> CKPT
```

**Data Processing Pipeline**

The training pipeline [zipvoice/bin/]() consists of three sequential data preparation scripts followed by the training script. Each stage enriches the dataset with additional information (supervisions → tokens → features) using the Lhotse library for efficient data management. See [Data Preparation](#4) for detailed documentation.

**Sources:** requirements.txt:6

### 4. Model Optimization

```mermaid
graph TB
    CKPT["Training Checkpoints<br/>epoch-*.pt"]
    
    AVG["generate_averaged_model.py<br/>Checkpoint Averaging"]
    AVG_MODEL["Averaged Model<br/>model_avg_*.pt"]
    
    ONNX_EXP["onnx_export.py<br/>PyTorch → ONNX"]
    ONNX_FILES["ONNX Models<br/>text_encoder.onnx<br/>fm_decoder.onnx<br/>*_int8.onnx"]
    
    TRT_EXP["tensorrt_export.py<br/>ONNX → TensorRT"]
    TRT_FILES["TensorRT Engines<br/>*.trt"]
    
    CKPT --> AVG
    AVG --> AVG_MODEL
    AVG_MODEL --> ONNX_EXP
    AVG_MODEL --> TRT_EXP
    ONNX_EXP --> ONNX_FILES
    ONNX_FILES --> TRT_EXP
    TRT_EXP --> TRT_FILES
```

**Post-Training Optimization Pipeline**

After training, three optimization scripts in [zipvoice/bin/]() provide deployment pathways: checkpoint averaging for stability, ONNX export for cross-platform deployment, and TensorRT conversion for maximum GPU performance. See [Model Optimization and Export](#6) for usage details.

**Sources:** README.md:112-114, requirements.txt:12

---

## LuxTTS API Workflow

The following diagram shows the actual methods and data flow when using the `LuxTTS` class:

```mermaid
graph TB
    subgraph "User Code"
        INIT["lux_tts = LuxTTS(repo_id, device, threads)"]
        ENCODE["encoded_prompt = encode_prompt(prompt_audio, duration, rms)"]
        GENERATE["final_wav = generate_speech(text, encoded_prompt, num_steps, ...)"]
    end
    
    subgraph "LuxTTS.__init__"
        LOAD_ZVD["Load ZipVoice-Distill<br/>from HuggingFace Hub"]
        LOAD_VOCOS["Load 48kHz Vocoder<br/>from HuggingFace Hub"]
        LOAD_TOK["Initialize EmiliaTokenizer"]
        LOAD_FEAT["Initialize VocosFbank"]
        LOAD_TRANS["Initialize Transcriber<br/>(optional)"]
    end
    
    subgraph "encode_prompt Method"
        TRANS["transcribe(prompt_audio)<br/>or use prompt_text"]
        TOK_P["tokenizer.encode(prompt_text)"]
        EXTRACT["vocos_fbank.extract(prompt_audio)"]
        DICT["Return encode_dict<br/>{prompt_tokens, prompt_features}"]
    end
    
    subgraph "generate_speech Method"
        TOK_T["tokenizer.encode(target_text)"]
        SAMPLE["model.sample(tokens, encoded_prompt)<br/>num_steps iterations"]
        DECODE["vocos_48khz.decode(latents)<br/>→ 48kHz waveform"]
    end
    
    INIT --> LOAD_ZVD
    INIT --> LOAD_VOCOS
    INIT --> LOAD_TOK
    INIT --> LOAD_FEAT
    INIT --> LOAD_TRANS
    
    ENCODE --> TRANS
    ENCODE --> TOK_P
    ENCODE --> EXTRACT
    ENCODE --> DICT
    
    GENERATE --> TOK_T
    GENERATE --> SAMPLE
    GENERATE --> DECODE
    
    DICT --> GENERATE
    
    style INIT stroke-width:3px
    style ENCODE stroke-width:2px
    style GENERATE stroke-width:2px
```

**LuxTTS API Method Flow**

The API operates in two phases:
1. **Prompt Encoding** ([zipvoice/luxvoice.py]()): Extracts voice characteristics from reference audio
2. **Speech Generation** ([zipvoice/luxvoice.py]()): Synthesizes target text in the cloned voice

Key parameters include `num_steps` (sampling quality, default=4), `rms` (volume normalization), `t_shift` (sampling temperature), and `speed` (playback rate). See [Parameters and Tuning](#3.3) for comprehensive parameter documentation.

**Sources:** README.md:40-99

---

## Model Variants

The repository includes four pre-trained model variants, each optimized for specific use cases:

| Model | Steps | Use Case | Inference Script |
|-------|-------|----------|------------------|
| **ZipVoice** | 16 | Highest quality single-speaker TTS | `infer_zipvoice.py` |
| **ZipVoice-Distill** | 8 (4 in practice) | Fast voice cloning (LuxTTS default) | `infer_zipvoice.py`, `LuxTTS` class |
| **ZipVoice-Dialog** | 16 | Multi-speaker mono conversations | `infer_zipvoice_dialog.py` |
| **ZipVoice-Dialog-Stereo** | 16 | Spatially-separated dialog (L/R) | `infer_zipvoice_dialog.py` |

All models are available via HuggingFace Hub and automatically downloaded on first use. The `LuxTTS` class defaults to `ZipVoice-Distill` for optimal speed-quality tradeoff.

**Sources:** README.md:108-110

---

## Technology Stack

### Core Dependencies

```mermaid
graph TB
    subgraph "Deep Learning"
        TORCH["PyTorch<br/>Model training & inference"]
        TORCHAUDIO["torchaudio<br/>Audio I/O"]
    end
    
    subgraph "Speech Processing"
        LHOTSE["Lhotse<br/>Dataset management<br/>RecordingSet, CutSet"]
        VOCOS["Vocos<br/>Neural vocoder<br/>Mel → Waveform"]
        LIBROSA["librosa<br/>Audio feature extraction"]
        PYDUB["pydub<br/>Audio format conversion"]
    end
    
    subgraph "Tokenization"
        PIPER["piper_phonemize<br/>Phoneme tokenization"]
        JIEBA["jieba<br/>Chinese word segmentation"]
        PYPINYIN["pypinyin<br/>Chinese pinyin"]
    end
    
    subgraph "Model Distribution"
        HF_HUB["huggingface_hub<br/>Model download/upload"]
        SAFETENSORS["safetensors<br/>Safe model serialization"]
    end
    
    subgraph "Optimization"
        ONNX["onnxruntime<br/>Cross-platform inference"]
        TENSORBOARD["tensorboard<br/>Training visualization"]
    end
    
    subgraph "Text Normalization"
        CN2AN["cn2an<br/>Chinese number conversion"]
        INFLECT["inflect<br/>English number conversion"]
    end
```

**Dependency Graph by Category**

See [Dependencies and Technology Stack](#7.3) for detailed dependency documentation.

**Sources:** requirements.txt:1-25

### External Model Dependencies

The system downloads pre-trained models from HuggingFace Hub:

- **LuxTTS Models**: `YatharthS/LuxTTS` (ZipVoice-Distill + 48kHz Vocoder)
- **ZipVoice Base Models**: `k2-fsa/ZipVoice` (Original 16-step models)
- **Vocos Vocoder**: Standard 24kHz vocoder for non-LuxTTS variants

**Sources:** README.md:3-4, README.md:43

---

## Repository Structure

```mermaid
graph TB
    subgraph "zipvoice/"
        LUXVOICE["luxvoice.py<br/>LuxTTS API class"]
        VOCOS_FBANK["vocos_fbank.py<br/>Feature extractor"]
        TOKENIZER["tokenizer.py<br/>Text tokenizers"]
        MODEL_FILES["model.py<br/>zipvoice.py<br/>zipvoice_dialog.py<br/>Core model architectures"]
    end
    
    subgraph "zipvoice/bin/"
        PREP["prepare_dataset.py<br/>prepare_tokens.py<br/>compute_fbank.py"]
        TRAIN_SCRIPT["train_zipvoice.py"]
        INFER["infer_zipvoice.py<br/>infer_zipvoice_dialog.py<br/>infer_zipvoice_onnx.py"]
        EXPORT["generate_averaged_model.py<br/>onnx_export.py<br/>tensorrt_export.py"]
    end
    
    subgraph "Root Files"
        README["README.md<br/>Documentation"]
        REQS["requirements.txt<br/>Dependencies"]
        LICENSE["LICENSE<br/>Apache 2.0"]
        PYPROJECT["pyproject.toml<br/>Package config"]
    end
    
    LUXVOICE --> MODEL_FILES
    LUXVOICE --> VOCOS_FBANK
    LUXVOICE --> TOKENIZER
    
    TRAIN_SCRIPT --> MODEL_FILES
    INFER --> MODEL_FILES
    EXPORT --> MODEL_FILES
```

**Repository Organization**

- **`zipvoice/`**: Core library code (models, tokenizers, utilities)
- **`zipvoice/bin/`**: Command-line scripts for training and inference
- **Root directory**: Documentation and configuration files

**Sources:** README.md, requirements.txt

---

## Deployment Options

The system supports multiple deployment scenarios:

### Local Development
- **Python API**: Import `LuxTTS` class for programmatic access
- **Jupyter Notebooks**: Interactive development in notebooks
- **Command-line**: Direct script execution via `python -m zipvoice.bin.*`

### Cloud Deployment
- **HuggingFace Spaces**: Web-based demo at [huggingface.co/spaces/YatharthS/LuxTTS](https://huggingface.co/spaces/YatharthS/LuxTTS)
- **Google Colab**: Shared notebook with GPU runtime
- **Custom Servers**: Deploy via Flask/FastAPI wrappers

### Production Optimization
- **ONNX Runtime**: Cross-platform CPU/GPU inference
- **TensorRT**: Maximum GPU performance on NVIDIA hardware
- **INT8 Quantization**: Reduced model size for edge deployment

See [ONNX Runtime Inference](#3.2.3) and [Model Optimization and Export](#6) for deployment details.

**Sources:** README.md:27-31, requirements.txt:12

---

## Performance Characteristics

| Configuration | Realtime Factor | VRAM Usage | Audio Quality |
|---------------|----------------|------------|---------------|
| GPU (CUDA, FP32) | >150x | <1GB | 48kHz, high fidelity |
| CPU (Multi-thread) | >1x | N/A | 48kHz, high fidelity |
| ONNX INT8 | Variable | Reduced | 48kHz, slight quality loss |
| TensorRT FP16 | >300x (estimated) | <1GB | 48kHz, negligible loss |

**Note**: Realtime factor indicates how many seconds of audio are generated per second of computation. Higher is faster.

**Sources:** README.md:24, README.md:112-114

---

## Next Steps

- **New users**: Start with [Installation](#2.1) and [Quick Start](#2.2)
- **API users**: See [LuxTTS API Reference](#3.1) for detailed parameter documentation
- **CLI users**: Review [Command-Line Inference](#3.2) for batch processing
- **Trainers**: Begin with [Data Preparation](#4) to prepare custom datasets
- **Developers**: Explore [Architecture](#7) for technical deep dive

**Sources:** README.md

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- pyproject.toml
- requirements.txt

</details>



This page provides comprehensive installation instructions for LuxTTS, including dependency management and environment-specific configuration. It covers both GPU and CPU deployment scenarios. For usage instructions after installation, see [Quick Start with LuxTTS API](#2.2). For model optimization and export options, see [Model Optimization and Export](#6).

## Overview

LuxTTS installation involves cloning the repository, installing Python dependencies, and configuring the runtime environment. The system supports both GPU-accelerated inference (>150x realtime) and CPU-based inference (>1x realtime). The installation process automatically downloads pre-trained models from HuggingFace Hub during first use.

**Sources**: [README.md:33-44]()

## Prerequisites

The following requirements must be met before installation:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| Python Version | ≥3.10 | Specified in [pyproject.toml:6]() |
| Operating System | Linux, macOS, Windows | Cross-platform compatible |
| GPU (Optional) | CUDA-compatible NVIDIA GPU | For accelerated inference |
| Disk Space | ~2GB | For models and dependencies |
| Memory | 1GB VRAM (GPU) or 4GB RAM (CPU) | Model fits in 1GB VRAM |

**Sources**: [pyproject.toml:6](), [README.md:25]()

## Installation Methods

### Standard Installation

The standard installation method clones the repository and installs all required dependencies:

```bash
git clone https://github.com/ysharma3501/LuxTTS.git
cd LuxTTS
pip install -r requirements.txt
```

This process installs the packages specified in [requirements.txt:1-26]() and makes the `zipvoice` package available for import.

**Installation Flow Diagram**:

```mermaid
flowchart TD
    START["User: Start Installation"]
    CLONE["git clone<br/>ysharma3501/LuxTTS"]
    CD["cd LuxTTS"]
    PIP["pip install -r requirements.txt"]
    
    PARSE["Parse requirements.txt:1-26"]
    K2FSA["Install from k2-fsa.github.io<br/>requirements.txt:1"]
    PYPI["Install from PyPI<br/>torch, lhotse, vocos, etc."]
    GIT["Install from GitHub<br/>LinaCodec (requirements.txt:13)"]
    
    VERIFY["Import Check:<br/>from zipvoice.luxvoice import LuxTTS"]
    HFDOWNLOAD["First Run:<br/>HuggingFace Hub downloads<br/>YatharthS/LuxTTS models"]
    COMPLETE["Installation Complete"]
    
    START --> CLONE
    CLONE --> CD
    CD --> PIP
    PIP --> PARSE
    PARSE --> K2FSA
    PARSE --> PYPI
    PARSE --> GIT
    K2FSA --> VERIFY
    PYPI --> VERIFY
    GIT --> VERIFY
    VERIFY --> HFDOWNLOAD
    HFDOWNLOAD --> COMPLETE
```

**Sources**: [README.md:33-38](), [requirements.txt:1-26]()

### Development Installation

For contributors or users who need to modify the codebase:

```bash
git clone https://github.com/ysharma3501/LuxTTS.git
cd LuxTTS
pip install -e .
pip install -r requirements.txt
```

The `-e` flag installs the package in editable mode, allowing code changes to take effect immediately without reinstallation. The build system is defined in [pyproject.toml:17-18]() using `uv_build` backend.

**Sources**: [pyproject.toml:17-18]()

## Dependencies Overview

The system has three categories of dependencies, each serving distinct purposes:

### Core Dependencies

| Package | Version | Purpose | File Reference |
|---------|---------|---------|----------------|
| `torch` | Latest | Deep learning framework for model inference | [requirements.txt:3]() |
| `torchaudio` | Latest | Audio processing and loading | [requirements.txt:4]() |
| `numpy` | Latest | Numerical operations on audio arrays | [requirements.txt:5]() |
| `lhotse` | Latest | Speech data management and manifests | [requirements.txt:6]() |
| `huggingface_hub` | Latest | Model downloading and caching | [requirements.txt:7]() |
| `safetensors` | Latest | Safe model serialization format | [requirements.txt:8]() |

### Audio Processing Dependencies

| Package | Version | Purpose | File Reference |
|---------|---------|---------|----------------|
| `vocos` | Latest | Neural vocoder for waveform generation | [requirements.txt:10]() |
| `LinaCodec` | Git HEAD | Audio tokenization (custom fork) | [requirements.txt:13]() |
| `librosa` | Latest | Audio feature extraction and processing | [requirements.txt:14]() |
| `pydub` | Latest | Audio format conversion (MP3/WAV) | [requirements.txt:11]() |

### Text Processing Dependencies

| Package | Version | Purpose | File Reference |
|---------|---------|---------|----------------|
| `piper_phonemize` | From k2-fsa | Phoneme tokenization | [requirements.txt:23]() |
| `jieba` | Latest | Chinese text segmentation | [requirements.txt:22]() |
| `pypinyin` | Latest | Chinese pinyin conversion | [requirements.txt:24]() |
| `cn2an` | Latest | Chinese number normalization | [requirements.txt:18]() |
| `inflect` | Latest | English number normalization | [requirements.txt:19]() |
| `transformers` | Latest | Pre-trained tokenizer models | [requirements.txt:15]() |

### Optional Dependencies

| Package | Version | Purpose | File Reference |
|---------|---------|---------|----------------|
| `tensorboard` | Latest | Training visualization (training only) | [requirements.txt:9]() |
| `onnxruntime` | Latest | ONNX model inference | [requirements.txt:12]() |

**Dependency Resolution Diagram**:

```mermaid
graph TB
    REQ["requirements.txt"]
    
    subgraph "Core Framework"
        TORCH["torch"]
        TORCHAUDIO["torchaudio"]
        NUMPY["numpy"]
    end
    
    subgraph "Speech Processing"
        LHOTSE["lhotse"]
        VOCOS["vocos"]
        LINACODEC["LinaCodec<br/>(git+github.com)"]
        LIBROSA["librosa"]
        PYDUB["pydub"]
    end
    
    subgraph "Text Processing"
        PIPER["piper_phonemize<br/>(k2-fsa.github.io)"]
        JIEBA["jieba"]
        PYPINYIN["pypinyin"]
        CN2AN["cn2an"]
        INFLECT["inflect"]
        TRANSFORMERS["transformers"]
    end
    
    subgraph "Model Management"
        HFHUB["huggingface_hub"]
        SAFETENSORS["safetensors"]
    end
    
    subgraph "Optional"
        TB["tensorboard"]
        ONNX["onnxruntime"]
    end
    
    REQ --> TORCH
    REQ --> TORCHAUDIO
    REQ --> NUMPY
    REQ --> LHOTSE
    REQ --> VOCOS
    REQ --> LINACODEC
    REQ --> LIBROSA
    REQ --> PYDUB
    REQ --> PIPER
    REQ --> JIEBA
    REQ --> PYPINYIN
    REQ --> CN2AN
    REQ --> INFLECT
    REQ --> TRANSFORMERS
    REQ --> HFHUB
    REQ --> SAFETENSORS
    REQ --> TB
    REQ --> ONNX
```

**Sources**: [requirements.txt:1-26]()

## Environment-Specific Setup

### GPU Configuration

For GPU-accelerated inference, ensure CUDA is properly installed and accessible to PyTorch:

```python
import torch

# Verify CUDA availability
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA device count: {torch.cuda.device_count()}")
print(f"Current device: {torch.cuda.current_device()}")
```

**Loading LuxTTS with GPU**:

```python
from zipvoice.luxvoice import LuxTTS

# Initialize with GPU (CUDA)
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda', threads=2)
```

The `device='cuda'` parameter specified in [README.md:43]() enables GPU acceleration. The `threads` parameter controls parallel processing for certain operations.

**GPU Memory Requirements**:
- Model inference: ~1GB VRAM
- Vocoder processing: ~200MB VRAM
- Total peak usage: ~1.2GB VRAM

**Sources**: [README.md:43](), [README.md:25]()

### CPU Configuration

For CPU-based inference without GPU:

```python
from zipvoice.luxvoice import LuxTTS

# Initialize with CPU
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cpu', threads=4)
```

The `device='cpu'` parameter specified in [README.md:43]() forces CPU execution. Increasing the `threads` parameter improves CPU utilization and inference speed.

**CPU Performance Characteristics**:
- Speed: >1x realtime (faster than audio playback)
- Memory: ~4GB RAM recommended
- Thread scaling: Linear improvement up to 4-8 threads

**Sources**: [README.md:43](), [README.md:24]()

### Environment Selection Decision Tree

```mermaid
flowchart TD
    START["Installation Complete"]
    CHECK_GPU{"CUDA GPU<br/>Available?"}
    CHECK_VRAM{"GPU VRAM<br/>≥ 1.5GB?"}
    CHECK_SPEED{"Need<br/>>150x RT?"}
    
    GPU_SETUP["Use device='cuda'<br/>threads=2"]
    CPU_SETUP["Use device='cpu'<br/>threads=4-8"]
    CPU_FORCED["Use device='cpu'<br/>Insufficient VRAM"]
    
    VERIFY_GPU["torch.cuda.is_available()"]
    VERIFY_CPU["torch.cuda.is_available() == False"]
    
    INIT_LUX["LuxTTS initialization<br/>zipvoice.luxvoice.LuxTTS"]
    HF_DOWNLOAD["First run: Download<br/>YatharthS/LuxTTS from HF"]
    READY["Ready for Inference"]
    
    START --> CHECK_GPU
    CHECK_GPU -->|Yes| CHECK_VRAM
    CHECK_GPU -->|No| CPU_SETUP
    
    CHECK_VRAM -->|Yes| CHECK_SPEED
    CHECK_VRAM -->|No| CPU_FORCED
    
    CHECK_SPEED -->|Yes| GPU_SETUP
    CHECK_SPEED -->|No| CPU_SETUP
    
    GPU_SETUP --> VERIFY_GPU
    CPU_SETUP --> VERIFY_CPU
    CPU_FORCED --> VERIFY_CPU
    
    VERIFY_GPU --> INIT_LUX
    VERIFY_CPU --> INIT_LUX
    
    INIT_LUX --> HF_DOWNLOAD
    HF_DOWNLOAD --> READY
```

**Sources**: [README.md:24-25](), [README.md:43]()

## Verification

After installation, verify the setup with this minimal test:

```python
from zipvoice.luxvoice import LuxTTS
import torch

# Check PyTorch installation
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

# Initialize LuxTTS (downloads models on first run)
device = 'cuda' if torch.cuda.is_available() else 'cpu'
lux_tts = LuxTTS('YatharthS/LuxTTS', device=device, threads=2)

print(f"LuxTTS initialized successfully on {device}")
```

**Expected Output**:
- First run: Model download progress from HuggingFace Hub
- Subsequent runs: Immediate initialization from cached models
- No errors or warnings

The initialization process automatically downloads the following from HuggingFace Hub:
- ZipVoice-Distill model weights
- Custom 48kHz Vocos vocoder weights
- Tokenizer configuration files

**Sources**: [README.md:40-44]()

## Troubleshooting

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'zipvoice'` | Package not installed | Run `pip install -r requirements.txt` from LuxTTS directory |
| `piper_phonemize` installation fails | Missing k2-fsa repository link | Ensure [requirements.txt:1]() line is present: `--find-links https://k2-fsa.github.io/icefall/piper_phonemize.html` |
| `LinaCodec` installation fails | Git not available | Install git or download LinaCodec manually |
| CUDA out of memory | Insufficient VRAM | Use `device='cpu'` or close other GPU applications |
| Slow first initialization | Model download in progress | Wait for HuggingFace download to complete (~500MB) |
| `setuptools` version conflict | Version ≥81 incompatible | Install `setuptools<81` as specified in [requirements.txt:25]() |

### Version-Specific Notes

**setuptools Limitation**: [requirements.txt:25]() explicitly constrains `setuptools<81` due to compatibility issues with `piper_phonemize`. Do not upgrade setuptools beyond version 80.

**Custom Package Sources**:
- `piper_phonemize`: Installed from k2-fsa mirror ([requirements.txt:1]())
- `LinaCodec`: Installed from custom GitHub fork ([requirements.txt:13]())

**Sources**: [requirements.txt:1](), [requirements.txt:13](), [requirements.txt:25]()

## Next Steps

After successful installation:
1. **Basic Usage**: See [Quick Start with LuxTTS API](#2.2) for your first TTS generation
2. **Parameter Tuning**: See [Parameters and Tuning](#3.3) for advanced control
3. **Command-Line Tools**: See [Command-Line Inference](#3.2) for script-based usage
4. **Model Variants**: See [Model Variants](#7.2) to understand different model options

**Sources**: [README.md:33-99]()

---

# Page: Quick Start with LuxTTS API

# Quick Start with LuxTTS API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- zipvoice/luxvoice.py

</details>



## Purpose and Scope

This page provides a minimal working example for using the LuxTTS API to perform voice cloning and speech generation. It demonstrates the two-phase workflow: encoding a reference audio prompt and generating speech with the target voice characteristics.

For detailed installation instructions, see [Installation](#2.1). For comprehensive API documentation including all parameters, see [LuxTTS API Reference](#3.1). For advanced parameter tuning, see [Parameters and Tuning](#3.3).

## Prerequisites

Before starting, ensure you have:
- Completed the installation steps from [Installation](#2.1)
- A reference audio file (WAV or MP3, minimum 3 seconds recommended)
- Python environment with GPU (CUDA) or CPU support

**Sources:** [README.md:33-38]()

## Basic Workflow Overview

The LuxTTS API follows a two-phase process for voice cloning:

```mermaid
graph LR
    subgraph "Phase 1: Encode Reference"
        REF["Reference Audio<br/>(audio_file.wav)"]
        ENCODE["encode_prompt()"]
        DICT["encode_dict"]
    end
    
    subgraph "Phase 2: Generate Speech"
        TEXT["Target Text<br/>(string)"]
        GENERATE["generate_speech()"]
        OUTPUT["Output Audio<br/>(48kHz waveform)"]
    end
    
    REF --> ENCODE
    ENCODE --> DICT
    
    TEXT --> GENERATE
    DICT --> GENERATE
    GENERATE --> OUTPUT
    
    style DICT fill:#e1f5ff
    style OUTPUT fill:#e1ffe1
```

**Workflow Description:**

| Phase | Method | Input | Output | Purpose |
|-------|--------|-------|--------|---------|
| 1 | `encode_prompt()` | Reference audio file | `encode_dict` | Extract voice characteristics |
| 2 | `generate_speech()` | Target text + `encode_dict` | Audio waveform | Synthesize speech with cloned voice |

**Sources:** [README.md:46-68](), [zipvoice/luxvoice.py:30-35](), [zipvoice/luxvoice.py:37-52]()

## Step-by-Step Guide

### Step 1: Import and Initialize

Import the `LuxTTS` class and create an instance:

```python
from zipvoice.luxvoice import LuxTTS

# For GPU inference (recommended)
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda', threads=2)

# For CPU inference
# lux_tts = LuxTTS('YatharthS/LuxTTS', device='cpu', threads=4)
```

**Initialization Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | str | `'YatharthS/LuxTTS'` | HuggingFace model repository or local path |
| `device` | str | `'cuda'` | Device for inference (`'cuda'` or `'cpu'`) |
| `threads` | int | `4` | Number of threads for CPU inference |

The initialization automatically downloads and loads:
- ZipVoice-Distill model (8-step flow matching)
- Custom 48kHz vocoder
- EmiliaTokenizer for text processing
- VocosFbank feature extractor
- Audio transcriber for prompt processing

**Sources:** [README.md:40-44](), [zipvoice/luxvoice.py:9-27]()

### Step 2: Encode Reference Audio

Process the reference audio to extract voice characteristics:

```python
# Path to reference audio file (WAV or MP3)
prompt_audio = 'audio_file.wav'

# Encode the prompt audio
encoded_prompt = lux_tts.encode_prompt(prompt_audio, rms=0.01)
```

**Common Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_audio` | str | Required | Path to reference audio file |
| `duration` | float | `5` | Maximum duration (seconds) to use from reference |
| `rms` | float | `0.001` | Target RMS volume normalization |

The `encode_prompt()` method returns an `encode_dict` containing:
- `prompt_tokens`: Tokenized transcription of reference audio
- `prompt_features`: Acoustic features (filterbank features)
- `prompt_features_lens`: Length of acoustic features
- `prompt_rms`: RMS volume information

**Sources:** [README.md:54-58](), [zipvoice/luxvoice.py:30-35]()

### Step 3: Generate Speech

Synthesize speech using the target text and encoded prompt:

```python
# Target text to synthesize
text = "Hey, what's up? I'm feeling really great if you ask me honestly!"

# Generate speech
final_wav = lux_tts.generate_speech(text, encoded_prompt, num_steps=4)
```

**Key Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | Required | Target text to synthesize |
| `encode_dict` | dict | Required | Output from `encode_prompt()` |
| `num_steps` | int | `4` | Flow matching sampling steps (3-4 recommended) |
| `guidance_scale` | float | `3.0` | Classifier-free guidance strength |
| `t_shift` | float | `0.5` | Sampling temperature shift |
| `speed` | float | `1.0` | Speech speed multiplier |
| `return_smooth` | bool | `False` | Enable smoother output (may reduce clarity) |

The output is a PyTorch tensor containing the 48kHz audio waveform.

**Sources:** [README.md:59-61](), [zipvoice/luxvoice.py:37-52]()

### Step 4: Save and Use Output

Save the generated audio or play it directly:

```python
import soundfile as sf
from IPython.display import Audio

# Convert to numpy array
final_wav = final_wav.numpy().squeeze()

# Save to file
sf.write('output.wav', final_wav, 48000)

# Display in Jupyter notebook
display(Audio(final_wav, rate=48000))
```

**Sources:** [README.md:62-68]()

## Complete Minimal Example

Here is a complete working example that can be run directly:

```python
from zipvoice.luxvoice import LuxTTS
import soundfile as sf

# Initialize model
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda', threads=2)

# Encode reference audio
prompt_audio = 'audio_file.wav'
encoded_prompt = lux_tts.encode_prompt(prompt_audio, rms=0.01)

# Generate speech
text = "Hey, what's up? I'm feeling really great if you ask me honestly!"
final_wav = lux_tts.generate_speech(text, encoded_prompt, num_steps=4)

# Save output
final_wav = final_wav.numpy().squeeze()
sf.write('output.wav', final_wav, 48000)
```

**Sources:** [README.md:46-68]()

## LuxTTS Class Architecture

The following diagram shows the internal structure of the `LuxTTS` class and its relationship to underlying components:

```mermaid
graph TB
    subgraph "zipvoice/luxvoice.py"
        LUXTTS["LuxTTS class"]
        INIT["__init__(model_path, device, threads)"]
        ENCODE["encode_prompt(prompt_audio, duration, rms)"]
        GENERATE["generate_speech(text, encode_dict, num_steps, ...)"]
    end
    
    subgraph "Loaded Components"
        MODEL["self.model<br/>(ZipVoice-Distill)"]
        VOCOS["self.vocos<br/>(48kHz vocoder)"]
        TOKENIZER["self.tokenizer<br/>(EmiliaTokenizer)"]
        FEAT_EXT["self.feature_extractor<br/>(VocosFbank)"]
        TRANSCRIBER["self.transcriber<br/>(Audio transcriber)"]
    end
    
    subgraph "Helper Functions"
        LOAD_GPU["load_models_gpu()"]
        LOAD_CPU["load_models_cpu()"]
        PROCESS["process_audio()"]
        GEN_GPU["generate()"]
        GEN_CPU["generate_cpu()"]
    end
    
    LUXTTS --> INIT
    LUXTTS --> ENCODE
    LUXTTS --> GENERATE
    
    INIT -->|"device='cuda'"| LOAD_GPU
    INIT -->|"device='cpu'"| LOAD_CPU
    
    LOAD_GPU --> MODEL
    LOAD_GPU --> VOCOS
    LOAD_GPU --> TOKENIZER
    LOAD_GPU --> FEAT_EXT
    LOAD_GPU --> TRANSCRIBER
    
    LOAD_CPU --> MODEL
    LOAD_CPU --> VOCOS
    LOAD_CPU --> TOKENIZER
    LOAD_CPU --> FEAT_EXT
    LOAD_CPU --> TRANSCRIBER
    
    ENCODE --> PROCESS
    PROCESS --> TRANSCRIBER
    PROCESS --> TOKENIZER
    PROCESS --> FEAT_EXT
    
    GENERATE -->|"device='cuda'"| GEN_GPU
    GENERATE -->|"device='cpu'"| GEN_CPU
    
    GEN_GPU --> MODEL
    GEN_GPU --> VOCOS
    GEN_GPU --> TOKENIZER
    
    GEN_CPU --> MODEL
    GEN_CPU --> VOCOS
    GEN_CPU --> TOKENIZER
```

**Component Responsibilities:**

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `LuxTTS` | [zipvoice/luxvoice.py:4-52]() | Main API class wrapping all functionality |
| `load_models_gpu()` | [zipvoice/modeling_utils.py]() | Loads models to GPU with PyTorch |
| `load_models_cpu()` | [zipvoice/modeling_utils.py]() | Loads models to CPU with ONNX Runtime |
| `process_audio()` | [zipvoice/modeling_utils.py]() | Transcribes, tokenizes, and extracts features |
| `generate()` | [zipvoice/modeling_utils.py]() | GPU inference with flow matching |
| `generate_cpu()` | [zipvoice/onnx_modeling.py]() | CPU inference with ONNX Runtime |

**Sources:** [zipvoice/luxvoice.py:1-52]()

## Inference Data Flow

This diagram shows the complete data transformation pipeline during inference:

```mermaid
flowchart TD
    subgraph "Input"
        PROMPT["Reference Audio<br/>.wav/.mp3 file"]
        TEXT["Target Text<br/>string"]
    end
    
    subgraph "encode_prompt() - Line 30"
        TRANS["Transcribe<br/>(self.transcriber)"]
        TOK1["Tokenize Transcript<br/>(self.tokenizer)"]
        FEAT["Extract Features<br/>(self.feature_extractor)"]
        NORM["Normalize RMS"]
        DICT["encode_dict<br/>{prompt_tokens,<br/>prompt_features,<br/>prompt_features_lens,<br/>prompt_rms}"]
    end
    
    subgraph "generate_speech() - Line 37"
        TOK2["Tokenize Target Text<br/>(self.tokenizer)"]
        FLOW["Flow Matching Sample<br/>(self.model)<br/>num_steps iterations"]
        DECODE["Decode to Audio<br/>(self.vocos)<br/>48kHz vocoder"]
    end
    
    subgraph "Output"
        WAV["Audio Waveform<br/>torch.Tensor<br/>48000 Hz"]
    end
    
    PROMPT --> TRANS
    TRANS --> TOK1
    PROMPT --> FEAT
    FEAT --> NORM
    TOK1 --> DICT
    NORM --> DICT
    
    TEXT --> TOK2
    DICT --> FLOW
    TOK2 --> FLOW
    FLOW --> DECODE
    DECODE --> WAV
    
    style DICT fill:#e1f5ff
    style FLOW fill:#fff4e1
    style WAV fill:#e1ffe1
```

**Processing Stages:**

| Stage | Method | Operations | Output |
|-------|--------|------------|--------|
| Prompt Encoding | `encode_prompt()` | Transcription → Tokenization → Feature extraction → RMS normalization | `encode_dict` |
| Speech Generation | `generate_speech()` | Target tokenization → Flow matching sampling → Vocoder decoding | 48kHz waveform |

**Sources:** [zipvoice/luxvoice.py:30-52](), [README.md:46-99]()

## Advanced Example with Parameters

For more control over output quality and characteristics:

```python
from zipvoice.luxvoice import LuxTTS
import soundfile as sf

# Initialize
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda', threads=2)

# Encode with custom parameters
prompt_audio = 'audio_file.wav'
rms = 0.01              # Volume normalization (0.01 recommended)
ref_duration = 5        # Reference audio duration to use

encoded_prompt = lux_tts.encode_prompt(
    prompt_audio, 
    duration=ref_duration, 
    rms=rms
)

# Generate with custom sampling parameters
text = "Hey, what's up? I'm feeling really great if you ask me honestly!"

num_steps = 4           # Sampling steps (3-4 for efficiency, higher for quality)
t_shift = 0.9           # Temperature shift (higher=better quality, worse WER)
speed = 1.0             # Speech speed multiplier
return_smooth = False   # Smooth output (may reduce clarity)

final_wav = lux_tts.generate_speech(
    text, 
    encoded_prompt, 
    num_steps=num_steps,
    t_shift=t_shift,
    speed=speed,
    return_smooth=return_smooth
)

# Save
final_wav = final_wav.numpy().squeeze()
sf.write('output.wav', final_wav, 48000)
```

**Parameter Guidelines:**

| Parameter | Recommended Range | Effect | Trade-off |
|-----------|------------------|--------|-----------|
| `num_steps` | 3-4 | Higher → better quality | Speed vs. quality |
| `t_shift` | 0.5-0.9 | Higher → better quality | Quality vs. pronunciation accuracy |
| `rms` | 0.01 | Controls output volume | Volume normalization |
| `speed` | 0.8-1.5 | Lower → slower speech | Speed vs. naturalness |
| `ref_duration` | 5 (default) | Lower → faster encoding | Speed vs. voice accuracy |

**Sources:** [README.md:70-99]()

## Tips and Best Practices

Based on the recommendations in the codebase:

| Guideline | Reason |
|-----------|--------|
| Use minimum 3-second reference audio | Ensures sufficient voice characteristics capture |
| Set `rms=0.01` for consistent volume | Provides appropriate loudness without distortion |
| Use `num_steps=3-4` for balanced performance | Optimal speed/quality trade-off |
| Set `return_smooth=True` if metallic sounds occur | Trades some clarity for smoother output |
| Lower `t_shift` for better pronunciation | Reduces word error rate at cost of quality |
| Set `ref_duration=1000` if artifacts appear | Uses full reference audio length |

**Sources:** [README.md:100-103]()

## Performance Characteristics

The LuxTTS API provides the following performance profile:

| Device | Speed | VRAM Usage | Quality |
|--------|-------|------------|---------|
| GPU (CUDA) | >150x realtime | <1 GB | 48kHz, high fidelity |
| CPU | >1x realtime | N/A | 48kHz, high fidelity |

**Note:** First-time initialization takes approximately 10 seconds due to librosa loading.

**Sources:** [README.md:16-25](), [README.md:86-88]()

## Next Steps

After completing this quick start, explore:

- **[LuxTTS API Reference](#3.1)**: Complete documentation of all methods and parameters
- **[Parameters and Tuning](#3.3)**: In-depth guide to optimizing output quality
- **[Command-Line Inference](#3.2)**: Alternative inference scripts for advanced use cases
- **[Model Variants](#7.2)**: Understanding different ZipVoice model options

For advanced deployment scenarios:
- **[ONNX Runtime Inference](#3.2.3)**: Cross-platform deployment
- **[TensorRT Export](#6.3)**: Maximum GPU performance optimization

**Sources:** [README.md:1-135]()

---

# Page: User Guide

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

# Page: LuxTTS API Reference

# LuxTTS API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- zipvoice/luxvoice.py

</details>



## Purpose and Scope

This document provides complete technical reference for the `LuxTTS` class, the primary programmatic interface for voice cloning and speech synthesis in the LuxTTS system. The class is defined in [zipvoice/luxvoice.py:4-53]() and provides a high-level abstraction over the ZipVoice-Distill model and 48kHz vocoder.

For command-line inference alternatives, see [Command-Line Inference](#3.2). For parameter tuning guidance, see [Parameters and Tuning](#3.3).

**Sources:** [zipvoice/luxvoice.py](), [README.md]()

---

## Class Overview

The `LuxTTS` class implements a two-phase inference workflow:

1. **Encoding Phase** (`encode_prompt`): Processes reference audio to extract voice characteristics
2. **Generation Phase** (`generate_speech`): Synthesizes target text using the encoded voice profile

This separation allows efficient batch generation with a single reference audio, as encoding only needs to be performed once.

```mermaid
graph TB
    LuxTTS["LuxTTS<br/>(zipvoice/luxvoice.py:4)"]
    
    subgraph "Constructor"
        init["__init__()<br/>line 9"]
    end
    
    subgraph "Public Methods"
        encode["encode_prompt()<br/>line 30"]
        generate["generate_speech()<br/>line 37"]
    end
    
    subgraph "Internal Components"
        model["self.model<br/>(ZipVoice-Distill)"]
        vocos["self.vocos<br/>(48kHz Vocoder)"]
        tokenizer["self.tokenizer<br/>(EmiliaTokenizer)"]
        feat_ext["self.feature_extractor<br/>(VocosFbank)"]
        transcriber["self.transcriber<br/>(Audio Transcriber)"]
    end
    
    init --> model
    init --> vocos
    init --> tokenizer
    init --> feat_ext
    init --> transcriber
    
    encode --> transcriber
    encode --> tokenizer
    encode --> feat_ext
    
    generate --> tokenizer
    generate --> model
    generate --> vocos
    
    LuxTTS --> init
    LuxTTS --> encode
    LuxTTS --> generate
```

**Diagram: LuxTTS Class Structure**

**Sources:** [zipvoice/luxvoice.py:4-53]()

---

## Initialization

### Constructor Signature

```python
def __init__(self, model_path='YatharthS/LuxTTS', device='cuda', threads=4)
```

[zipvoice/luxvoice.py:9-27]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | `str` | `'YatharthS/LuxTTS'` | HuggingFace model identifier or local path to model checkpoint. If default value is used, models are automatically downloaded from HuggingFace Hub. |
| `device` | `str` | `'cuda'` | Compute device: `'cuda'` for GPU or `'cpu'` for CPU inference. GPU provides >150x realtime speed, CPU provides >1x realtime. |
| `threads` | `int` | `4` | Number of CPU threads for ONNX runtime when `device='cpu'`. Ignored for GPU inference. |

### Behavior

The constructor performs the following initialization:

1. **Model Path Resolution**: If `model_path == 'YatharthS/LuxTTS'`, sets to `None` to trigger automatic download [zipvoice/luxvoice.py:10-11]()
2. **Device-Specific Loading**: 
   - CPU: Calls `load_models_cpu()` from [zipvoice/modeling_utils.py]() [zipvoice/luxvoice.py:14]()
   - GPU: Calls `load_models_gpu()` from [zipvoice/modeling_utils.py]() [zipvoice/luxvoice.py:17]()
3. **Component Assignment**: Stores five model components as instance attributes [zipvoice/luxvoice.py:20-24]()
4. **Vocoder Configuration**: Sets `vocos.freq_range = 12000` to configure 48kHz output [zipvoice/luxvoice.py:26]()

### Example Usage

```python
from zipvoice.luxvoice import LuxTTS

# GPU inference (default)
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda')

# CPU inference with 8 threads
lux_tts_cpu = LuxTTS('YatharthS/LuxTTS', device='cpu', threads=8)

# Local model checkpoint
lux_tts_local = LuxTTS('/path/to/checkpoint', device='cuda')
```

**Sources:** [zipvoice/luxvoice.py:9-27](), [README.md:40-44]()

---

## Method: encode_prompt

### Signature

```python
def encode_prompt(self, prompt_audio, duration=5, rms=0.001)
```

[zipvoice/luxvoice.py:30-35]()

### Purpose

Processes reference audio to extract voice characteristics, returning an encoding dictionary that captures speaker identity, prosody, and acoustic features.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_audio` | `str` | Required | File path to reference audio. Supports `.wav` and `.mp3` formats. Minimum recommended duration: 3 seconds. |
| `duration` | `int` or `float` | `5` | Maximum duration (seconds) of reference audio to process. Longer audio captures more speaker characteristics but increases processing time. Set to `1000` if artifacts appear. |
| `rms` | `float` | `0.001` | Target RMS (Root Mean Square) amplitude for volume normalization. Higher values (e.g., `0.01`) produce louder output. Typical range: `0.001` to `0.02`. |

### Return Value

Returns a dictionary (`encode_dict`) with the following structure:

| Key | Type | Description |
|-----|------|-------------|
| `"prompt_tokens"` | `torch.Tensor` | Tokenized transcription of reference audio |
| `"prompt_features_lens"` | `torch.Tensor` | Length of acoustic feature sequence |
| `"prompt_features"` | `torch.Tensor` | Mel-spectrogram features extracted from audio |
| `"prompt_rms"` | `float` | Computed RMS amplitude used for generation |

[zipvoice/luxvoice.py:33]()

### Processing Pipeline

```mermaid
flowchart LR
    input["prompt_audio<br/>(file path)"]
    
    subgraph "process_audio()"
        transcribe["Transcribe Audio<br/>(self.transcriber)"]
        tokenize["Tokenize Text<br/>(self.tokenizer)"]
        extract["Extract Features<br/>(self.feature_extractor)"]
        normalize["RMS Normalization<br/>(target_rms)"]
    end
    
    output["encode_dict<br/>{tokens, features_lens,<br/>features, rms}"]
    
    input --> transcribe
    transcribe --> tokenize
    input --> extract
    input --> normalize
    
    tokenize --> output
    extract --> output
    normalize --> output
```

**Diagram: encode_prompt Processing Flow**

The method delegates processing to `process_audio()` from [zipvoice/modeling_utils.py]() [zipvoice/luxvoice.py:32]().

### Example Usage

```python
# Basic encoding
encoded_prompt = lux_tts.encode_prompt('reference.wav')

# With custom parameters
encoded_prompt = lux_tts.encode_prompt(
    prompt_audio='speaker.mp3',
    duration=10,    # Use 10 seconds of audio
    rms=0.01        # Louder output
)

# Extract specific values
prompt_tokens = encoded_prompt["prompt_tokens"]
prompt_features = encoded_prompt["prompt_features"]
```

**Sources:** [zipvoice/luxvoice.py:30-35](), [README.md:57-58, 80-89]()

---

## Method: generate_speech

### Signature

```python
def generate_speech(self, text, encode_dict, num_steps=4, guidance_scale=3.0, 
                   t_shift=0.5, speed=1.0, return_smooth=False)
```

[zipvoice/luxvoice.py:37-52]()

### Purpose

Synthesizes speech from target text using the voice characteristics from `encode_dict`. Performs flow matching inference and vocoding to produce 48kHz audio.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | Required | Target text to synthesize. Supports any length; internal chunking handles long texts. |
| `encode_dict` | `dict` | Required | Output from `encode_prompt()` containing voice characteristics. |
| `num_steps` | `int` | `4` | Number of flow matching sampling steps. Range: 1-16. Higher values improve quality but increase latency. Recommended: 3-4 for efficiency. |
| `guidance_scale` | `float` | `3.0` | Classifier-free guidance strength for ZipVoice-Distill. Default optimized for distilled model. |
| `t_shift` | `float` | `0.5` | Sampling temperature shift. Range: 0.0-1.0. Higher values improve quality but may reduce pronunciation accuracy (higher WER). |
| `speed` | `float` | `1.0` | Speech rate multiplier. Values < 1.0 slow down, > 1.0 speed up. Range: 0.5-2.0 recommended. |
| `return_smooth` | `bool` | `False` | If `True`, uses 24kHz vocoding for smoother output. If `False`, uses 48kHz for clearer output. Set to `True` if metallic artifacts appear. |

### Return Value

Returns a `torch.Tensor` containing the generated waveform:
- **Shape**: `(1, num_samples)` where `num_samples = sample_rate * duration`
- **Sample Rate**: 48000 Hz (if `return_smooth=False`) or 24000 Hz (if `return_smooth=True`)
- **Device**: CPU (automatically moved from GPU via `.cpu()` call)
- **Data Type**: `torch.float32`

[zipvoice/luxvoice.py:52]()

### Processing Flow

```mermaid
flowchart TD
    inputs["Inputs:<br/>text, encode_dict,<br/>sampling params"]
    
    extract["Extract from encode_dict:<br/>prompt_tokens,<br/>prompt_features_lens,<br/>prompt_features,<br/>prompt_rms"]
    
    config_vocos{"return_smooth?"}
    
    vocos_48["vocos.return_48k = True<br/>(48kHz output)"]
    vocos_24["vocos.return_48k = False<br/>(24kHz output)"]
    
    device_check{"device == 'cpu'?"}
    
    gen_cpu["generate_cpu()<br/>(zipvoice/onnx_modeling.py)"]
    gen_gpu["generate()<br/>(zipvoice/modeling_utils.py)"]
    
    subgraph "Generation Steps"
        tok["Tokenize target text"]
        flow["Flow Matching Sampling<br/>(num_steps iterations)"]
        voc["Vocoder Decode<br/>(mel → waveform)"]
    end
    
    output["torch.Tensor<br/>(1, num_samples)<br/>@ 48kHz or 24kHz"]
    
    inputs --> extract
    extract --> config_vocos
    
    config_vocos -->|True| vocos_24
    config_vocos -->|False| vocos_48
    
    vocos_24 --> device_check
    vocos_48 --> device_check
    
    device_check -->|Yes| gen_cpu
    device_check -->|No| gen_gpu
    
    gen_cpu --> tok
    gen_gpu --> tok
    
    tok --> flow
    flow --> voc
    voc --> output
```

**Diagram: generate_speech Processing Flow**

### Implementation Details

1. **Parameter Extraction**: Unpacks `encode_dict` values [zipvoice/luxvoice.py:40]()
2. **Vocoder Configuration**: Sets `vocos.return_48k` based on `return_smooth` parameter [zipvoice/luxvoice.py:42-45]()
3. **Device Routing**: 
   - CPU: Calls `generate_cpu()` from [zipvoice/onnx_modeling.py]() [zipvoice/luxvoice.py:48]()
   - GPU: Calls `generate()` from [zipvoice/modeling_utils.py]() [zipvoice/luxvoice.py:50]()
4. **Device Transfer**: Moves result to CPU before returning [zipvoice/luxvoice.py:52]()

### Example Usage

```python
# Basic generation
text = "Hello, this is a test of the speech synthesis system."
final_wav = lux_tts.generate_speech(text, encoded_prompt)

# With custom sampling parameters
final_wav = lux_tts.generate_speech(
    text=text,
    encode_dict=encoded_prompt,
    num_steps=6,          # Higher quality
    t_shift=0.9,          # Better prosody, possible WER increase
    speed=1.2,            # 20% faster speech
    return_smooth=True    # Reduce metallic artifacts
)

# Save to file
import soundfile as sf
final_wav_np = final_wav.numpy().squeeze()
sf.write('output.wav', final_wav_np, 48000)

# Play in Jupyter
from IPython.display import Audio, display
display(Audio(final_wav_np, rate=48000))
```

**Sources:** [zipvoice/luxvoice.py:37-52](), [README.md:59-68, 90-99]()

---

## Internal Components

The `LuxTTS` class manages five internal components loaded during initialization:

### Component Reference Table

| Attribute | Type | Source Module | Purpose |
|-----------|------|---------------|---------|
| `self.model` | `ZipVoiceDistill` | [zipvoice/modeling_utils.py]() | Flow matching model for acoustic generation. 8-step distilled variant with guidance scale 3.0. |
| `self.vocos` | `Vocos` | [zipvoice/modeling_utils.py]() | Neural vocoder converting mel-spectrograms to waveforms. Custom 48kHz variant. |
| `self.tokenizer` | `EmiliaTokenizer` | [zipvoice/modeling_utils.py]() | Text tokenization using Emilia tokenizer vocabulary. |
| `self.feature_extractor` | `VocosFbank` | [zipvoice/modeling_utils.py]() | Mel-filterbank feature extractor aligned with vocoder. |
| `self.transcriber` | `AudioTranscriber` | [zipvoice/modeling_utils.py]() | Automatic speech recognition for reference audio transcription. |
| `self.device` | `str` | N/A | Device identifier: `'cuda'` or `'cpu'`. |

[zipvoice/luxvoice.py:20-25]()

### Component Interaction

```mermaid
graph TB
    subgraph "Encoding Phase"
        audio["Reference Audio"]
        transcriber["self.transcriber"]
        tokenizer_enc["self.tokenizer"]
        feat_ext["self.feature_extractor"]
        
        audio --> transcriber
        transcriber --> tokenizer_enc
        audio --> feat_ext
        
        tokenizer_enc --> encode_dict["encode_dict"]
        feat_ext --> encode_dict
    end
    
    subgraph "Generation Phase"
        target_text["Target Text"]
        tokenizer_gen["self.tokenizer"]
        model["self.model<br/>(ZipVoice-Distill)"]
        vocos["self.vocos<br/>(48kHz Vocoder)"]
        
        encode_dict --> model
        target_text --> tokenizer_gen
        tokenizer_gen --> model
        
        model --> mel["Mel-Spectrogram"]
        mel --> vocos
        vocos --> waveform["48kHz Waveform"]
    end
```

**Diagram: Component Interaction Flow**

**Sources:** [zipvoice/luxvoice.py:20-26]()

---

## Complete Usage Pattern

### End-to-End Workflow

```mermaid
sequenceDiagram
    participant User
    participant LuxTTS
    participant transcriber as self.transcriber
    participant tokenizer as self.tokenizer
    participant feature_extractor as self.feature_extractor
    participant model as self.model
    participant vocos as self.vocos
    
    User->>LuxTTS: __init__(device='cuda')
    LuxTTS->>LuxTTS: load_models_gpu()
    LuxTTS-->>User: LuxTTS instance
    
    User->>LuxTTS: encode_prompt('ref.wav', rms=0.01)
    LuxTTS->>transcriber: transcribe('ref.wav')
    transcriber-->>LuxTTS: transcript text
    LuxTTS->>tokenizer: tokenize(transcript)
    tokenizer-->>LuxTTS: prompt_tokens
    LuxTTS->>feature_extractor: extract('ref.wav')
    feature_extractor-->>LuxTTS: prompt_features
    LuxTTS-->>User: encode_dict
    
    User->>LuxTTS: generate_speech(text, encode_dict, num_steps=4)
    LuxTTS->>tokenizer: tokenize(text)
    tokenizer-->>LuxTTS: target_tokens
    LuxTTS->>model: sample(target_tokens, encode_dict, steps=4)
    model-->>LuxTTS: mel_spectrogram
    LuxTTS->>vocos: decode(mel_spectrogram)
    vocos-->>LuxTTS: waveform @ 48kHz
    LuxTTS-->>User: torch.Tensor
```

**Diagram: Complete Inference Sequence**

### Typical Usage Example

```python
from zipvoice.luxvoice import LuxTTS
import soundfile as sf

# 1. Initialize
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda', threads=2)

# 2. Encode reference audio (once per speaker)
encoded_prompt = lux_tts.encode_prompt(
    prompt_audio='speaker_reference.wav',
    duration=5,
    rms=0.01
)

# 3. Generate speech (multiple times with same encoding)
texts = [
    "This is the first sentence.",
    "Here is another sentence to synthesize.",
    "And a third one for good measure."
]

for i, text in enumerate(texts):
    final_wav = lux_tts.generate_speech(
        text=text,
        encode_dict=encoded_prompt,
        num_steps=4,
        t_shift=0.5,
        speed=1.0
    )
    
    # Save output
    final_wav_np = final_wav.numpy().squeeze()
    sf.write(f'output_{i}.wav', final_wav_np, 48000)
```

**Sources:** [README.md:40-99](), [zipvoice/luxvoice.py:4-53]()

---

## Performance Characteristics

### Inference Speed

| Device | Configuration | Speed (Realtime Factor) | Notes |
|--------|---------------|------------------------|-------|
| GPU (CUDA) | Default (4 steps) | >150x | NVIDIA GPU with CUDA support |
| GPU (CUDA) | High quality (8 steps) | >75x | Double latency, improved quality |
| CPU | Default (4 steps, 4 threads) | >1x | Intel/AMD x86_64 |
| CPU | Optimized (4 steps, 8 threads) | >2x | More threads improve throughput |

### Memory Requirements

- **GPU**: ~1GB VRAM
- **CPU**: ~2GB RAM
- Supports batching for multi-utterance generation

### Quality Trade-offs

| Parameter | Low Value | High Value | Recommended |
|-----------|-----------|------------|-------------|
| `num_steps` | Faster, lower quality | Slower, higher quality | 3-4 |
| `t_shift` | Better WER, less natural | More natural, possible WER degradation | 0.5-0.9 |
| `return_smooth` | Clearer (48kHz) | Smoother (24kHz) | `False` |
| `rms` | Quieter output | Louder output | 0.001-0.01 |

**Sources:** [README.md:16, 24, 82-83, 100-103]()

---

## Error Handling

### Common Issues

1. **Model Download Failure**: Requires internet connection on first run
   - Models auto-download from HuggingFace Hub
   - Use local `model_path` for offline usage

2. **Audio File Format**: 
   - Supports: `.wav`, `.mp3`
   - Minimum duration: 3 seconds recommended
   - Solution: Convert to supported format or provide longer audio

3. **CUDA Out of Memory**:
   - Reduce batch size or use CPU device
   - 1GB VRAM is typical requirement

4. **Metallic Artifacts in Output**:
   - Set `return_smooth=True` in `generate_speech()`
   - Alternatively, adjust `rms` parameter lower

5. **Reference Audio Artifacts**:
   - Set `duration=1000` in `encode_prompt()` to use full audio
   - Default `duration=5` may clip important characteristics

**Sources:** [README.md:85-86, 100-103](), [zipvoice/luxvoice.py:10-11]()

---

## API Summary

### Quick Reference Card

```python
# Import
from zipvoice.luxvoice import LuxTTS

# Initialize
lux_tts = LuxTTS(
    model_path='YatharthS/LuxTTS',  # or local path
    device='cuda',                   # or 'cpu'
    threads=4                        # CPU only
)

# Encode reference
encode_dict = lux_tts.encode_prompt(
    prompt_audio='path/to/audio.wav',
    duration=5,      # seconds to process
    rms=0.001        # volume normalization
)

# Generate speech
waveform = lux_tts.generate_speech(
    text='Text to synthesize',
    encode_dict=encode_dict,
    num_steps=4,            # sampling steps
    guidance_scale=3.0,     # guidance strength
    t_shift=0.5,            # temperature shift
    speed=1.0,              # speech rate
    return_smooth=False     # 48kHz vs 24kHz
)

# Output: torch.Tensor shape (1, num_samples) @ 48kHz
```

**Sources:** [zipvoice/luxvoice.py:4-53](), [README.md:40-99]()

---

# Page: Command-Line Inference

# Command-Line Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/infer_zipvoice.py
- zipvoice/bin/infer_zipvoice_dialog.py
- zipvoice/bin/infer_zipvoice_onnx.py

</details>



## Purpose and Scope

This page provides an overview of the three command-line inference scripts available in LuxTTS for generating speech from text. Each script serves different use cases and deployment scenarios. For programmatic inference using the Python API, see [LuxTTS API Reference](#3.1).

The three inference scripts are:
- **Standard TTS**: Voice cloning and single-speaker synthesis (detailed in [Standard TTS Inference](#3.2.1))
- **Dialog TTS**: Multi-speaker conversational synthesis (detailed in [Dialog TTS Inference](#3.2.2))
- **ONNX Runtime**: Cross-platform deployment with ONNX Runtime (detailed in [ONNX Runtime Inference](#3.2.3))

**Sources:** [zipvoice/bin/infer_zipvoice.py:18-61](), [zipvoice/bin/infer_zipvoice_dialog.py:18-42](), [zipvoice/bin/infer_zipvoice_onnx.py:19-55]()

## Inference Script Architecture

The following diagram shows how the three inference scripts relate to model variants, tokenizers, and inference modes:

```mermaid
graph TB
    subgraph "Inference Scripts"
        INF_STD["infer_zipvoice.py"]
        INF_DLG["infer_zipvoice_dialog.py"]
        INF_ONNX["infer_zipvoice_onnx.py"]
    end
    
    subgraph "Model Variants"
        ZV["ZipVoice<br/>16 steps"]
        ZVD["ZipVoice-Distill<br/>8 steps"]
        ZVDLG["ZipVoice-Dialog<br/>Mono"]
        ZVDLGS["ZipVoice-Dialog-Stereo<br/>Stereo"]
    end
    
    subgraph "PyTorch Models"
        PT_ZV["ZipVoice class"]
        PT_ZVD["ZipVoiceDistill class"]
        PT_DLG["ZipVoiceDialog class"]
        PT_DLGS["ZipVoiceDialogStereo class"]
    end
    
    subgraph "ONNX Models"
        ONNX_ENC["text_encoder.onnx"]
        ONNX_DEC["fm_decoder.onnx"]
        ONNX_ENC_INT8["text_encoder_int8.onnx"]
        ONNX_DEC_INT8["fm_decoder_int8.onnx"]
    end
    
    subgraph "Tokenizers"
        TOK_EMILIA["EmiliaTokenizer"]
        TOK_LIBRITTS["LibriTTSTokenizer"]
        TOK_ESPEAK["EspeakTokenizer"]
        TOK_SIMPLE["SimpleTokenizer"]
        TOK_DIALOG["DialogTokenizer"]
    end
    
    subgraph "Generation Functions"
        GEN_RAW["generate_sentence_raw_evaluation"]
        GEN_STD["generate_sentence"]
        GEN_DLG["generate_sentence<br/>generate_sentence_stereo"]
    end
    
    INF_STD --> ZV
    INF_STD --> ZVD
    INF_DLG --> ZVDLG
    INF_DLG --> ZVDLGS
    INF_ONNX --> ZV
    INF_ONNX --> ZVD
    
    ZV --> PT_ZV
    ZVD --> PT_ZVD
    ZVDLG --> PT_DLG
    ZVDLGS --> PT_DLGS
    
    INF_ONNX --> ONNX_ENC
    INF_ONNX --> ONNX_DEC
    INF_ONNX --> ONNX_ENC_INT8
    INF_ONNX --> ONNX_DEC_INT8
    
    INF_STD --> TOK_EMILIA
    INF_STD --> TOK_LIBRITTS
    INF_STD --> TOK_ESPEAK
    INF_STD --> TOK_SIMPLE
    INF_DLG --> TOK_DIALOG
    INF_ONNX --> TOK_EMILIA
    INF_ONNX --> TOK_LIBRITTS
    INF_ONNX --> TOK_ESPEAK
    INF_ONNX --> TOK_SIMPLE
    
    INF_STD --> GEN_STD
    INF_STD --> GEN_RAW
    INF_DLG --> GEN_DLG
    INF_ONNX --> GEN_STD
    INF_ONNX --> GEN_RAW
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:79-86](), [zipvoice/bin/infer_zipvoice.py:799-809](), [zipvoice/bin/infer_zipvoice_dialog.py:60-61](), [zipvoice/bin/infer_zipvoice_dialog.py:1208-1218](), [zipvoice/bin/infer_zipvoice_onnx.py:75-80](), [zipvoice/bin/infer_zipvoice_onnx.py:848-856]()

## Script Comparison

The table below summarizes the key characteristics of each inference script:

| Feature | infer_zipvoice.py | infer_zipvoice_dialog.py | infer_zipvoice_onnx.py |
|---------|-------------------|--------------------------|------------------------|
| **Primary Use Case** | Voice cloning, single-speaker TTS | Multi-speaker conversations | Cross-platform deployment |
| **Model Support** | ZipVoice, ZipVoice-Distill | ZipVoice-Dialog, ZipVoice-Dialog-Stereo | ZipVoice, ZipVoice-Distill (ONNX) |
| **Model Format** | PyTorch (.pt, .safetensors) | PyTorch (.pt, .safetensors) | ONNX (.onnx) |
| **Tokenizers** | Emilia, LibriTTS, Espeak, Simple | Dialog | Emilia, LibriTTS, Espeak, Simple |
| **Runtime** | PyTorch (GPU/CPU/MPS) | PyTorch (GPU/CPU/MPS) | ONNX Runtime (CPU) |
| **Text Chunking** | Punctuation-based | Speaker-turn ([S1]) based | Punctuation-based |
| **Batch Processing** | Yes (automatic batching) | Yes (automatic batching) | No (sequential) |
| **TensorRT Support** | Yes (--trt-engine-path) | No | No |
| **INT8 Quantization** | No | No | Yes (--onnx-int8) |
| **Stereo Output** | No | Yes (stereo model only) | No |
| **Cross-fade Concat** | Yes | Yes | Yes |
| **Module Path** | zipvoice.bin.infer_zipvoice | zipvoice.bin.infer_zipvoice_dialog | zipvoice.bin.infer_zipvoice_onnx |

**Sources:** [zipvoice/bin/infer_zipvoice.py:108-298](), [zipvoice/bin/infer_zipvoice_dialog.py:82-230](), [zipvoice/bin/infer_zipvoice_onnx.py:99-272]()

## Choosing the Right Script

The following decision flow helps determine which script to use:

```mermaid
flowchart TD
    START["Need to run inference?"]
    
    Q1{"Deploying to<br/>non-Python environment<br/>or need small model?"}
    Q2{"Multi-speaker<br/>conversation<br/>with turn-taking?"}
    Q3{"Need stereo<br/>spatial separation<br/>of speakers?"}
    Q4{"Need maximum<br/>GPU acceleration<br/>on NVIDIA?"}
    
    ONNX["Use infer_zipvoice_onnx.py<br/>+ ONNX Runtime"]
    DIALOG_STEREO["Use infer_zipvoice_dialog.py<br/>--model-name zipvoice_dialog_stereo"]
    DIALOG_MONO["Use infer_zipvoice_dialog.py<br/>--model-name zipvoice_dialog"]
    TRT["Use infer_zipvoice.py<br/>+ TensorRT engine"]
    STANDARD["Use infer_zipvoice.py<br/>Standard PyTorch"]
    
    START --> Q1
    Q1 -->|Yes| ONNX
    Q1 -->|No| Q2
    Q2 -->|Yes| Q3
    Q2 -->|No| Q4
    Q3 -->|Yes| DIALOG_STEREO
    Q3 -->|No| DIALOG_MONO
    Q4 -->|Yes| TRT
    Q4 -->|No| STANDARD
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:52-61](), [zipvoice/bin/infer_zipvoice_dialog.py:29-42](), [zipvoice/bin/infer_zipvoice_onnx.py:30-55]()

## Basic Invocation Patterns

### Standard TTS (infer_zipvoice.py)

Single sentence generation:
```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "This is the prompt audio." \
    --text "This is the text to synthesize." \
    --res-wav-path output.wav
```

Batch processing from TSV file:
```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice \
    --test-list test.tsv \
    --res-dir results/
```

TSV format: `{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}`

For detailed documentation, see [Standard TTS Inference](#3.2.1).

**Sources:** [zipvoice/bin/infer_zipvoice.py:29-50](), [zipvoice/bin/infer_zipvoice.py:750-756]()

### Dialog TTS (infer_zipvoice_dialog.py)

Generate mono dialog:
```bash
python3 -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog \
    --test-list dialog.tsv \
    --res-dir results/
```

Generate stereo dialog with spatial separation:
```bash
python3 -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog_stereo \
    --test-list dialog.tsv \
    --res-dir results/
```

TSV format options:
- Merged conversation: `{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}`
- Split conversation: `{wav_name}\t{spk1_prompt_text}\t{spk2_prompt_text}\t{spk1_prompt_wav}\t{spk2_prompt_wav}\t{text}`

Text must start with speaker token `[S1]` and use `[S2]` for speaker turns.

For detailed documentation, see [Dialog TTS Inference](#3.2.2).

**Sources:** [zipvoice/bin/infer_zipvoice_dialog.py:29-42](), [zipvoice/bin/infer_zipvoice_dialog.py:1072-1090]()

### ONNX Runtime (infer_zipvoice_onnx.py)

Standard ONNX inference:
```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 False \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "This is the prompt audio." \
    --text "This is the text to synthesize." \
    --res-wav-path output.wav
```

INT8 quantized inference (faster, smaller):
```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 True \
    --model-name zipvoice \
    --test-list test.tsv \
    --res-dir results/
```

For detailed documentation, see [ONNX Runtime Inference](#3.2.3).

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:30-55](), [zipvoice/bin/infer_zipvoice_onnx.py:805-810]()

## Model Loading and HuggingFace Integration

All three scripts support both local model directories and automatic HuggingFace Hub downloads:

```mermaid
flowchart LR
    subgraph "User Invocation"
        CMD["python -m zipvoice.bin.infer_*"]
    end
    
    subgraph "Model Source Check"
        CHECK{"--model-dir<br/>specified?"}
    end
    
    subgraph "Local Loading"
        LOCAL_DIR["Load from local path"]
        LOCAL_FILES["model.pt / model.safetensors<br/>model.json<br/>tokens.txt"]
    end
    
    subgraph "HuggingFace Loading"
        HF_DOWNLOAD["hf_hub_download"]
        HF_REPO["k2-fsa/ZipVoice"]
        HF_FILES["zipvoice/<br/>zipvoice_distill/<br/>zipvoice_dialog/<br/>zipvoice_dialog_stereo/"]
    end
    
    subgraph "Model Initialization"
        LOAD_CKPT["load_checkpoint or<br/>safetensors.torch.load_model"]
        INIT_MODEL["Initialize model:<br/>ZipVoice/ZipVoiceDistill/<br/>ZipVoiceDialog/OnnxModel"]
    end
    
    CMD --> CHECK
    CHECK -->|Yes| LOCAL_DIR
    CHECK -->|No| HF_DOWNLOAD
    LOCAL_DIR --> LOCAL_FILES
    HF_DOWNLOAD --> HF_REPO
    HF_REPO --> HF_FILES
    LOCAL_FILES --> LOAD_CKPT
    HF_FILES --> LOAD_CKPT
    LOAD_CKPT --> INIT_MODEL
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:757-782](), [zipvoice/bin/infer_zipvoice_dialog.py:1169-1194](), [zipvoice/bin/infer_zipvoice_onnx.py:812-846]()

### Model Directory Structure

When using `--model-dir`, the directory must contain:

**For PyTorch models:**
- Checkpoint file: `model.pt` or `*.safetensors` (specified via `--checkpoint-name`)
- Configuration: `model.json`
- Tokens: `tokens.txt`

**For ONNX models:**
- Text encoder: `text_encoder.onnx` or `text_encoder_int8.onnx`
- FM decoder: `fm_decoder.onnx` or `fm_decoder_int8.onnx`
- Configuration: `model.json`
- Tokens: `tokens.txt`

**Sources:** [zipvoice/bin/infer_zipvoice.py:757-767](), [zipvoice/bin/infer_zipvoice_onnx.py:805-829]()

### HuggingFace Repository Structure

Models are downloaded from `k2-fsa/ZipVoice` with the following structure:

```
k2-fsa/ZipVoice/
├── zipvoice/
│   ├── model.pt
│   ├── model.json
│   ├── tokens.txt
│   ├── text_encoder.onnx
│   ├── fm_decoder.onnx
│   ├── text_encoder_int8.onnx
│   └── fm_decoder_int8.onnx
├── zipvoice_distill/
│   └── (same structure)
├── zipvoice_dialog/
│   └── (same structure)
└── zipvoice_dialog_stereo/
    └── (same structure)
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:101-105](), [zipvoice/bin/infer_zipvoice.py:772-782]()

## Common Parameters Across Scripts

The following parameters are supported by all three inference scripts:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | zipvoice | Model variant (zipvoice, zipvoice_distill, zipvoice_dialog, zipvoice_dialog_stereo) |
| `--model-dir` | str | None | Local model directory (downloads from HF if not specified) |
| `--tokenizer` | str | emilia | Tokenizer type (emilia, libritts, espeak, simple, dialog) |
| `--num-step` | int | 16/8* | Number of flow matching sampling steps |
| `--guidance-scale` | float | 1.0/3.0* | Classifier-free guidance scale |
| `--speed` | float | 1.0 | Speech speed multiplier (>1.0 = faster) |
| `--t-shift` | float | 0.5 | Time shift for sampling (< 1.0 shifts to smaller values) |
| `--target-rms` | float | 0.1 | Target RMS for volume normalization (0 = disable) |
| `--feat-scale` | float | 0.1 | Feature scaling factor |
| `--seed` | int | 666 | Random seed for reproducibility |
| `--raw-evaluation` | bool | False | Skip preprocessing (for evaluation purposes) |
| `--remove-long-sil` | bool | False | Remove long silences in middle of speech |

*Default values depend on model variant. ZipVoice uses 16 steps with guidance 1.0; ZipVoice-Distill uses 8 steps with guidance 3.0.

For detailed parameter tuning guidance, see [Parameters and Tuning](#3.3).

**Sources:** [zipvoice/bin/infer_zipvoice.py:211-291](), [zipvoice/bin/infer_zipvoice_dialog.py:142-228](), [zipvoice/bin/infer_zipvoice_onnx.py:201-271](), [zipvoice/bin/infer_zipvoice.py:732-748]()

## Generation Function Hierarchy

Each script implements two generation modes:

```mermaid
graph TB
    subgraph "Main Entry Point"
        MAIN["main()"]
    end
    
    subgraph "Batch vs Single"
        GEN_LIST["generate_list()"]
        GEN_SINGLE["Direct generation"]
    end
    
    subgraph "Processing Mode"
        RAW_EVAL["generate_sentence_raw_evaluation()"]
        STANDARD["generate_sentence()"]
        STEREO["generate_sentence_stereo()"]
    end
    
    subgraph "Core Operations"
        LOAD_PROMPT["load_prompt_wav()<br/>remove_silence()"]
        TOKENIZE["tokenizer.texts_to_tokens()<br/>chunk_tokens_*()"]
        SAMPLE["model.sample() or<br/>ONNX inference loop"]
        VOCODER["vocoder.decode()"]
        CONCAT["cross_fade_concat()"]
    end
    
    MAIN --> GEN_LIST
    MAIN --> GEN_SINGLE
    
    GEN_LIST --> RAW_EVAL
    GEN_LIST --> STANDARD
    GEN_LIST --> STEREO
    GEN_SINGLE --> STANDARD
    GEN_SINGLE --> STEREO
    
    RAW_EVAL --> LOAD_PROMPT
    STANDARD --> LOAD_PROMPT
    STEREO --> LOAD_PROMPT
    
    LOAD_PROMPT --> TOKENIZE
    TOKENIZE --> SAMPLE
    SAMPLE --> VOCODER
    VOCODER --> CONCAT
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:437-641](), [zipvoice/bin/infer_zipvoice.py:644-718](), [zipvoice/bin/infer_zipvoice_dialog.py:247-615](), [zipvoice/bin/infer_zipvoice_onnx.py:417-693]()

### Raw Evaluation Mode

When `--raw-evaluation True` is specified:
- No text preprocessing (punctuation addition)
- No silence removal from prompts
- No text chunking
- Direct feed of inputs to model

This mode is used for benchmarking raw model performance but may produce suboptimal results for production use.

**Sources:** [zipvoice/bin/infer_zipvoice.py:315-434](), [zipvoice/bin/infer_zipvoice.py:694-701]()

### Standard Processing Mode

The standard mode (default) applies preprocessing for better quality:
1. **Silence removal**: Edge and long silences removed from prompt audio ([zipvoice/bin/infer_zipvoice.py:499-503]())
2. **Punctuation addition**: Ensures text ends with punctuation ([zipvoice/bin/infer_zipvoice.py:528-529]())
3. **Text chunking**: Splits long text at punctuation/speaker boundaries ([zipvoice/bin/infer_zipvoice.py:536-541]())
4. **Batch processing**: Groups chunks for efficient GPU utilization ([zipvoice/bin/infer_zipvoice.py:547-549]())
5. **Cross-fade concatenation**: Smoothly merges audio chunks ([zipvoice/bin/infer_zipvoice.py:616-618]())

**Sources:** [zipvoice/bin/infer_zipvoice.py:437-641](), [zipvoice/utils/infer.py]()

## Device Selection

All scripts automatically select the best available device:

```python
# Device priority: CUDA > MPS (Apple Silicon) > CPU
if torch.cuda.is_available():
    device = torch.device("cuda", 0)
elif torch.backends.mps.is_available():
    device = torch.device("mps")
else:
    device = torch.device("cpu")
```

ONNX script runs on CPU only through ONNX Runtime, regardless of GPU availability.

**Sources:** [zipvoice/bin/infer_zipvoice.py:818-824](), [zipvoice/bin/infer_zipvoice_dialog.py:1227-1233]()

## Performance Metrics

All scripts calculate and log real-time factor (RTF) metrics:

| Metric | Description |
|--------|-------------|
| `rtf` | Total processing time / audio duration (includes model + vocoder) |
| `rtf_no_vocoder` | Model-only processing time / audio duration |
| `rtf_vocoder` | Vocoder-only processing time / audio duration |
| `t` | Total processing time (seconds) |
| `wav_seconds` | Generated audio duration (seconds) |

RTF < 1.0 indicates real-time or faster-than-real-time synthesis.

**Sources:** [zipvoice/bin/infer_zipvoice.py:419-427](), [zipvoice/bin/infer_zipvoice.py:630-638](), [zipvoice/bin/infer_zipvoice.py:709-717]()

---

# Page: Standard TTS Inference

# Standard TTS Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- zipvoice/bin/infer_zipvoice.py

</details>



## Purpose and Scope

This page documents `infer_zipvoice.py`, the primary command-line script for single-speaker voice cloning and text-to-speech generation using ZipVoice models. This script provides both simple inference for evaluation and optimized inference with text chunking, batch processing, and audio post-processing for production use cases.

For multi-speaker conversational TTS, see [Dialog TTS Inference](#3.2.2). For cross-platform deployment with ONNX Runtime, see [ONNX Runtime Inference](#3.2.3). For the high-level Python API wrapper, see [LuxTTS API Reference](#3.1).

**Sources:** [zipvoice/bin/infer_zipvoice.py:1-62](), [README.md:1-135]()

---

## Overview

The `infer_zipvoice.py` script generates speech by cloning a voice from a prompt audio file and synthesizing target text in that voice. It supports both ZipVoice (16-step, high quality) and ZipVoice-Distill (8-step, faster) models, with automatic model downloading from HuggingFace Hub if no local model is specified.

The script operates in two primary modes:
1. **Single sentence inference**: Generate speech for a single text using command-line arguments
2. **Batch inference**: Process multiple sentences from a TSV file

**Sources:** [zipvoice/bin/infer_zipvoice.py:18-61](), [zipvoice/bin/infer_zipvoice.py:101-106]()

---

## Model Support

### Supported Model Variants

| Model Name | Steps | Guidance Scale | Use Case |
|------------|-------|----------------|----------|
| `zipvoice` | 16 | 1.0 | Maximum quality |
| `zipvoice_distill` | 8 | 3.0 | Balanced speed/quality |

The model variant is specified using the `--model-name` parameter. Each model has default sampling parameters optimized for its architecture.

**Sources:** [zipvoice/bin/infer_zipvoice.py:114-119](), [zipvoice/bin/infer_zipvoice.py:732-748]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Input"
        CLI["Command-Line Arguments"]
        TSV["test.tsv<br/>(batch mode)"]
        PROMPT_WAV["Prompt Audio File"]
        PROMPT_TEXT["Prompt Transcription"]
        TARGET_TEXT["Target Text"]
    end
    
    subgraph "main Function"
        PARSER["get_parser()"]
        LOAD_MODEL["Load Model<br/>ZipVoice/ZipVoiceDistill"]
        LOAD_VOCODER["get_vocoder()"]
        LOAD_TOKENIZER["Load Tokenizer<br/>Emilia/LibriTTS/Espeak/Simple"]
        FEAT_EXT["VocosFbank"]
    end
    
    subgraph "Processing Functions"
        GEN_SENT["generate_sentence()"]
        GEN_RAW["generate_sentence_raw_evaluation()"]
        GEN_LIST["generate_list()"]
    end
    
    subgraph "Core Operations"
        LOAD["load_prompt_wav()"]
        SILENCE["remove_silence()"]
        RMS["rms_norm()"]
        CHUNK["chunk_tokens_punctuation()"]
        BATCH["batchify_tokens()"]
        SAMPLE["model.sample()"]
        DECODE["vocoder.decode()"]
        CONCAT["cross_fade_concat()"]
    end
    
    subgraph "Output"
        WAV["Generated WAV File"]
        METRICS["Performance Metrics<br/>(RTF, timing)"]
    end
    
    CLI --> PARSER
    TSV --> GEN_LIST
    
    PARSER --> LOAD_MODEL
    PARSER --> LOAD_VOCODER
    PARSER --> LOAD_TOKENIZER
    PARSER --> FEAT_EXT
    
    LOAD_MODEL --> GEN_SENT
    LOAD_MODEL --> GEN_RAW
    LOAD_MODEL --> GEN_LIST
    
    PROMPT_WAV --> LOAD
    LOAD --> SILENCE
    SILENCE --> RMS
    RMS --> FEAT_EXT
    
    PROMPT_TEXT --> CHUNK
    TARGET_TEXT --> CHUNK
    CHUNK --> BATCH
    BATCH --> SAMPLE
    
    SAMPLE --> DECODE
    DECODE --> CONCAT
    
    GEN_SENT --> WAV
    GEN_SENT --> METRICS
    GEN_LIST --> WAV
    GEN_LIST --> METRICS
```

**Diagram: Standard TTS Inference Data Flow**

This diagram shows the complete processing pipeline from input to output, mapping to specific functions in the codebase.

**Sources:** [zipvoice/bin/infer_zipvoice.py:721-893](), [zipvoice/bin/infer_zipvoice.py:437-641]()

---

## Usage Modes

### Single Sentence Inference

Generate speech for a single text prompt:

```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "I am a prompt." \
    --text "I am a sentence." \
    --res-wav-path result.wav
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:29-36]()

### Batch Inference from TSV

Process multiple sentences from a TSV file:

```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice \
    --test-list test.tsv \
    --res-dir results
```

The TSV file format is: `{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}` with one entry per line.

**Sources:** [zipvoice/bin/infer_zipvoice.py:38-49](), [zipvoice/bin/infer_zipvoice.py:162-168]()

### TensorRT Acceleration

Enable TensorRT optimization for faster inference:

```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "I am a prompt." \
    --text "I am a sentence." \
    --res-wav-path result.wav \
    --trt-engine-path models/zipvoice_distill_onnx_trt/fm_decoder.fp16.plan
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:52-61](), [zipvoice/bin/infer_zipvoice.py:293-297](), [zipvoice/bin/infer_zipvoice.py:829-830]()

---

## Generation Modes

### Optimized Mode (Default)

The `generate_sentence()` function [zipvoice/bin/infer_zipvoice.py:437-641]() provides production-quality generation with the following optimizations:

1. **Silence removal**: Removes edge and long silences from prompt audio, adds 200ms trailing silence
2. **Text chunking**: Splits long text at punctuation boundaries to maintain ~25 second chunks
3. **Batch processing**: Groups chunks into batches respecting `max_duration` constraint
4. **Cross-fade concatenation**: Merges chunks with 100ms fade to avoid artifacts
5. **Punctuation normalization**: Adds punctuation to prompt and target text if missing

```mermaid
graph LR
    INPUT["Input Text"]
    PUNCT["add_punctuation()"]
    TOKENIZE["Tokenize to Strings"]
    CHUNK["chunk_tokens_punctuation()"]
    BATCH["batchify_tokens()"]
    SAMPLE["model.sample() (batched)"]
    DECODE["vocoder.decode()"]
    CONCAT["cross_fade_concat()"]
    OUTPUT["Final WAV"]
    
    INPUT --> PUNCT
    PUNCT --> TOKENIZE
    TOKENIZE --> CHUNK
    CHUNK --> BATCH
    BATCH --> SAMPLE
    SAMPLE --> DECODE
    DECODE --> CONCAT
    CONCAT --> OUTPUT
```

**Diagram: Optimized Generation Pipeline**

**Sources:** [zipvoice/bin/infer_zipvoice.py:437-641](), [zipvoice/bin/infer_zipvoice.py:528-540](), [zipvoice/bin/infer_zipvoice.py:616-621]()

### Raw Evaluation Mode

The `generate_sentence_raw_evaluation()` function [zipvoice/bin/infer_zipvoice.py:315-434]() provides unprocessed inference for benchmarking:

- Directly feeds prompt and text to the model without preprocessing
- No text chunking or batch processing
- No silence removal or cross-fading
- Useful for evaluating raw model performance

Enable with `--raw-evaluation True` (only valid with `--test-list`).

**Sources:** [zipvoice/bin/infer_zipvoice.py:315-434](), [zipvoice/bin/infer_zipvoice.py:268-273](), [zipvoice/bin/infer_zipvoice.py:694-695]()

---

## Text Processing Pipeline

### Prompt Audio Preprocessing

The prompt audio undergoes several preprocessing steps:

| Step | Function | Purpose |
|------|----------|---------|
| Load | `load_prompt_wav()` | Load and resample audio to target sampling rate |
| Silence removal | `remove_silence()` | Remove edge and long silences, add 200ms trail |
| RMS normalization | `rms_norm()` | Normalize audio volume to target RMS |
| Feature extraction | `VocosFbank.extract()` | Extract acoustic features (fbank) |

**Prompt duration warnings:**
- Duration > 20s: Warning issued, slower inference expected
- Duration > 10s: Warning issued, may affect quality
- Recommended: 1-3 seconds

**Sources:** [zipvoice/bin/infer_zipvoice.py:496-523](), [zipvoice/utils/infer.py]()

### Text Chunking

Long text is automatically chunked to maintain optimal batch sizes:

1. **Token-level chunking**: Text tokenized to string tokens preserving punctuation
2. **Duration estimation**: Token duration estimated from prompt duration and speed
3. **Max tokens calculation**: `max_tokens = (25 - prompt_duration) / token_duration`
4. **Punctuation-aware splitting**: `chunk_tokens_punctuation()` splits at punctuation marks

```python
# Example chunking logic (simplified)
token_duration = (prompt_duration) / (len(prompt_tokens) * speed)
max_tokens = int((25 - prompt_duration) / token_duration)
chunked_tokens = chunk_tokens_punctuation(tokens, max_tokens=max_tokens)
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:535-540](), [zipvoice/utils/infer.py]()

### Batch Formation

The `batchify_tokens()` function groups text chunks into batches:

- Respects `max_duration` parameter (default: 100 seconds)
- Accounts for both prompt duration and generated audio duration
- Returns batch indices to maintain original sequence order
- Enables parallel processing of multiple chunks

**Sources:** [zipvoice/bin/infer_zipvoice.py:546-549](), [zipvoice/utils/infer.py]()

---

## Command-Line Parameters

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | `zipvoice` | Model variant: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | None | Local model directory (downloads from HF if None) |
| `--checkpoint-name` | str | `model.pt` | Checkpoint filename in model directory |
| `--vocoder-path` | str | None | Vocoder checkpoint path (uses Vocos 24kHz if None) |
| `--tokenizer` | str | `emilia` | Tokenizer: `emilia`, `libritts`, `espeak`, `simple` |
| `--lang` | str | `en-us` | Language for espeak tokenizer |

**Sources:** [zipvoice/bin/infer_zipvoice.py:108-160]()

### Input/Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--test-list` | str | None | TSV file with batch inputs |
| `--prompt-wav` | str | None | Prompt audio file path |
| `--prompt-text` | str | None | Prompt transcription |
| `--text` | str | None | Text to synthesize |
| `--res-dir` | str | `results` | Output directory for batch mode |
| `--res-wav-path` | str | `result.wav` | Output file for single mode |

**Sources:** [zipvoice/bin/infer_zipvoice.py:162-209]()

### Sampling Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--guidance-scale` | float | Model-specific | Classifier-free guidance scale (1.0 for ZipVoice, 3.0 for Distill) |
| `--num-step` | int | Model-specific | Sampling steps (16 for ZipVoice, 8 for Distill) |
| `--speed` | float | 1.0 | Speech speed control (>1.0 = faster) |
| `--t-shift` | float | 0.5 | Time shift parameter (higher = better quality, worse WER) |
| `--target-rms` | float | 0.1 | Target RMS for normalization (0 = disable) |
| `--feat-scale` | float | 0.1 | Feature scaling factor |

**Sources:** [zipvoice/bin/infer_zipvoice.py:211-251]()

### Processing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--max-duration` | float | 100.0 | Maximum duration (seconds) per batch |
| `--remove-long-sil` | bool | False | Remove long silences in middle of speech |
| `--raw-evaluation` | bool | False | Use raw evaluation mode (no preprocessing) |
| `--seed` | int | 666 | Random seed for reproducibility |
| `--num-thread` | int | 1 | PyTorch CPU threads |

**Sources:** [zipvoice/bin/infer_zipvoice.py:253-290]()

### Acceleration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--trt-engine-path` | str | None | TensorRT engine file for accelerated inference |

**Sources:** [zipvoice/bin/infer_zipvoice.py:293-298]()

---

## Model Loading and Initialization

```mermaid
graph TB
    subgraph "Model Selection"
        MODEL_NAME["--model-name<br/>(zipvoice/zipvoice_distill)"]
        MODEL_DIR["--model-dir<br/>(optional)"]
    end
    
    subgraph "Model Files"
        LOCAL_CHECK{"Local Model?"}
        HF_DOWNLOAD["hf_hub_download()<br/>from k2-fsa/ZipVoice"]
        MODEL_PT["model.pt"]
        MODEL_JSON["model.json"]
        TOKENS_TXT["tokens.txt"]
    end
    
    subgraph "Model Construction"
        LOAD_JSON["json.load(model.json)"]
        TOKENIZER_INIT["Initialize Tokenizer<br/>EmiliaTokenizer/LibriTTSTokenizer/<br/>EspeakTokenizer/SimpleTokenizer"]
        MODEL_INIT["ZipVoice() or<br/>ZipVoiceDistill()"]
        LOAD_CKPT["load_checkpoint()<br/>or safetensors.torch.load_model()"]
    end
    
    subgraph "Device Setup"
        DEVICE_CHECK{"Device Available?"}
        CUDA["torch.device('cuda')"]
        MPS["torch.device('mps')"]
        CPU["torch.device('cpu')"]
        TO_DEVICE["model.to(device)"]
    end
    
    subgraph "Optional Acceleration"
        TRT_CHECK{"TensorRT Path?"}
        LOAD_TRT["load_trt(model, engine_path)"]
    end
    
    MODEL_NAME --> LOCAL_CHECK
    MODEL_DIR --> LOCAL_CHECK
    LOCAL_CHECK -->|No| HF_DOWNLOAD
    LOCAL_CHECK -->|Yes| MODEL_PT
    HF_DOWNLOAD --> MODEL_PT
    HF_DOWNLOAD --> MODEL_JSON
    HF_DOWNLOAD --> TOKENS_TXT
    
    MODEL_JSON --> LOAD_JSON
    TOKENS_TXT --> TOKENIZER_INIT
    
    LOAD_JSON --> MODEL_INIT
    TOKENIZER_INIT --> MODEL_INIT
    MODEL_PT --> LOAD_CKPT
    MODEL_INIT --> LOAD_CKPT
    
    LOAD_CKPT --> DEVICE_CHECK
    DEVICE_CHECK -->|CUDA| CUDA
    DEVICE_CHECK -->|MPS| MPS
    DEVICE_CHECK -->|Neither| CPU
    CUDA --> TO_DEVICE
    MPS --> TO_DEVICE
    CPU --> TO_DEVICE
    
    TO_DEVICE --> TRT_CHECK
    TRT_CHECK -->|Yes| LOAD_TRT
    TRT_CHECK -->|No| READY["Model Ready"]
    LOAD_TRT --> READY
```

**Diagram: Model Loading and Initialization Flow**

The model loading process handles both local and remote models, supports multiple checkpoint formats (`.pt` and `.safetensors`), and automatically selects the appropriate device (CUDA, MPS, or CPU).

**Sources:** [zipvoice/bin/infer_zipvoice.py:757-842]()

---

## Feature Extraction

The script uses `VocosFbank` for acoustic feature extraction:

- **Feature type**: Vocos-compatible filterbank features
- **Scaling**: Features multiplied by `feat_scale` (default: 0.1) before model input
- **Dimensions**: Extracted from model configuration
- **Device**: Features moved to same device as model

```python
# Feature extraction flow
prompt_features = feature_extractor.extract(
    prompt_wav, sampling_rate=sampling_rate
).to(device)
prompt_features = prompt_features.unsqueeze(0) * feat_scale
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:520-525](), [zipvoice/bin/infer_zipvoice.py:836-842]()

---

## Sampling Process

The core generation happens in `model.sample()`:

```python
pred_features, pred_features_lens, pred_prompt_features, pred_prompt_features_lens = model.sample(
    tokens=tokens,
    prompt_tokens=prompt_tokens,
    prompt_features=prompt_features,
    prompt_features_lens=prompt_features_lens,
    speed=speed,
    t_shift=t_shift,
    duration="predict",
    num_step=num_step,
    guidance_scale=guidance_scale,
)
```

**Key sampling parameters:**
- `duration="predict"`: Model predicts duration from tokens
- `num_step`: Number of flow matching steps (16 for ZipVoice, 8 for Distill)
- `guidance_scale`: Classifier-free guidance strength (1.0 for ZipVoice, 3.0 for Distill)
- `t_shift`: Time-shift parameter for sampling trajectory
- `speed`: Speech speed multiplier

**Sources:** [zipvoice/bin/infer_zipvoice.py:386-402](), [zipvoice/bin/infer_zipvoice.py:564-579]()

---

## Vocoder Decoding

After feature generation, the vocoder converts acoustic features to waveform:

```python
# Postprocess features
pred_features = pred_features.permute(0, 2, 1) / feat_scale  # (B, C, T)

# Decode to waveform
wav = vocoder.decode(pred_features).squeeze(1).clamp(-1, 1)
```

The vocoder used depends on `--vocoder-path`:
- **If specified**: Loads local Vocos model from checkpoint
- **If None**: Downloads `charactr/vocos-mel-24khz` from HuggingFace

**Volume adjustment**: If `prompt_rms < target_rms`, the generated audio is scaled down to match the prompt volume.

**Sources:** [zipvoice/bin/infer_zipvoice.py:405-410](), [zipvoice/bin/infer_zipvoice.py:589-602](), [zipvoice/bin/infer_zipvoice.py:301-312]()

---

## Audio Post-Processing

### Cross-Fade Concatenation

For long texts split into chunks, the `cross_fade_concat()` function merges chunks:

- **Fade duration**: 100ms (0.1 seconds)
- **Method**: Linear cross-fade between adjacent chunks
- **Purpose**: Eliminates audible clicks and discontinuities

**Sources:** [zipvoice/bin/infer_zipvoice.py:616-618](), [zipvoice/utils/infer.py]()

### Silence Removal

Silence removal occurs twice in the pipeline:

1. **Prompt preprocessing**: `remove_silence(..., only_edge=False, trail_sil=200)`
   - Removes both edge and long internal silences
   - Adds 200ms trailing silence

2. **Final output**: `remove_silence(..., only_edge=(not remove_long_sil), trail_sil=0)`
   - Removes edge silences by default
   - Removes internal silences only if `--remove-long-sil True`

**Sources:** [zipvoice/bin/infer_zipvoice.py:501-503](), [zipvoice/bin/infer_zipvoice.py:619-621]()

---

## Performance Metrics

The script tracks and reports detailed performance metrics:

| Metric | Description |
|--------|-------------|
| `t` | Total processing time (seconds) |
| `t_no_vocoder` | Time excluding vocoder (model inference only) |
| `t_vocoder` | Vocoder processing time |
| `wav_seconds` | Duration of generated audio |
| `rtf` | Real-time factor (total time / audio duration) |
| `rtf_no_vocoder` | RTF excluding vocoder |
| `rtf_vocoder` | RTF for vocoder only |

**Example output:**
```
[Sentence: 0] Saved to: results/output.wav
[Sentence: 0] RTF: 0.0067
Average RTF: 0.0067
Average RTF w/o vocoder: 0.0045
Average RTF vocoder: 0.0022
```

An RTF < 1.0 means faster-than-realtime processing. Lower RTF values indicate better performance.

**Sources:** [zipvoice/bin/infer_zipvoice.py:419-427](), [zipvoice/bin/infer_zipvoice.py:630-638](), [zipvoice/bin/infer_zipvoice.py:702-717]()

---

## Batch Processing Workflow

For batch processing via `--test-list`, the `generate_list()` function:

1. Reads TSV file line by line
2. Parses each line: `wav_name`, `prompt_text`, `prompt_wav`, `text`
3. Calls `generate_sentence()` or `generate_sentence_raw_evaluation()` for each entry
4. Saves outputs to `{res_dir}/{wav_name}.wav`
5. Accumulates timing metrics across all sentences
6. Reports average RTF at completion

**Sources:** [zipvoice/bin/infer_zipvoice.py:644-718](), [zipvoice/bin/infer_zipvoice.py:845-866]()

---

## Device Selection

The script automatically selects the best available device:

```python
if torch.cuda.is_available():
    params.device = torch.device("cuda", 0)
elif torch.backends.mps.is_available():
    params.device = torch.device("mps")
else:
    params.device = torch.device("cpu")
```

**Device priority:**
1. CUDA (NVIDIA GPU) - highest performance
2. MPS (Apple Silicon) - good performance on Mac
3. CPU - fallback, slower but universally available

CPU threading controlled by `--num-thread` parameter.

**Sources:** [zipvoice/bin/infer_zipvoice.py:818-824](), [zipvoice/bin/infer_zipvoice.py:725-726]()

---

## Tokenizer Options

Four tokenizer types are supported via `--tokenizer`:

| Tokenizer | Class | Use Case |
|-----------|-------|----------|
| `emilia` | `EmiliaTokenizer` | Default, trained on Emilia dataset |
| `libritts` | `LibriTTSTokenizer` | LibriTTS-style tokenization |
| `espeak` | `EspeakTokenizer` | Phoneme-based, language-specific (requires `--lang`) |
| `simple` | `SimpleTokenizer` | Basic character-level tokenization |

Each tokenizer requires a corresponding `tokens.txt` file that defines the vocabulary.

**Sources:** [zipvoice/bin/infer_zipvoice.py:146-151](), [zipvoice/bin/infer_zipvoice.py:784-792]()

---

## Example Workflow

### Complete Single Sentence Generation

```mermaid
sequenceDiagram
    participant User
    participant main
    participant generate_sentence
    participant model
    participant vocoder
    
    User->>main: python -m zipvoice.bin.infer_zipvoice --prompt-wav ... --text ...
    main->>main: Parse arguments
    main->>main: Load model, vocoder, tokenizer, feature_extractor
    main->>generate_sentence: Call with parameters
    
    generate_sentence->>generate_sentence: load_prompt_wav()
    generate_sentence->>generate_sentence: remove_silence()
    generate_sentence->>generate_sentence: rms_norm()
    generate_sentence->>generate_sentence: extract features
    generate_sentence->>generate_sentence: add_punctuation()
    generate_sentence->>generate_sentence: tokenize texts
    generate_sentence->>generate_sentence: chunk_tokens_punctuation()
    generate_sentence->>generate_sentence: batchify_tokens()
    
    loop For each batch
        generate_sentence->>model: model.sample()
        model-->>generate_sentence: predicted features
        generate_sentence->>vocoder: vocoder.decode()
        vocoder-->>generate_sentence: waveform chunk
    end
    
    generate_sentence->>generate_sentence: cross_fade_concat()
    generate_sentence->>generate_sentence: remove_silence()
    generate_sentence->>generate_sentence: Save WAV file
    generate_sentence-->>main: Return metrics
    main-->>User: Done, RTF reported
```

**Diagram: Complete Single Sentence Generation Sequence**

**Sources:** [zipvoice/bin/infer_zipvoice.py:721-893](), [zipvoice/bin/infer_zipvoice.py:437-641]()

---

## Error Handling and Validation

The script performs several validation checks:

1. **Input validation**: Ensures either `--test-list` or all of `--prompt-wav`, `--prompt-text`, `--text` are provided
2. **Model directory validation**: Checks for required files (`model.pt`, `model.json`, `tokens.txt`)
3. **Prompt duration warnings**: Warns if prompt is too long (>10s or >20s)
4. **Raw evaluation constraint**: `--raw-evaluation` only valid with `--test-list`

**Sources:** [zipvoice/bin/infer_zipvoice.py:750-770](), [zipvoice/bin/infer_zipvoice.py:509-518](), [zipvoice/bin/infer_zipvoice.py:868-870]()

---

## Integration with HuggingFace Hub

If no local model is specified, the script downloads from HuggingFace:

- **Repository**: `k2-fsa/ZipVoice`
- **Files downloaded**:
  - `{model_name}/model.pt` - Model checkpoint
  - `{model_name}/model.json` - Model configuration
  - `{model_name}/tokens.txt` - Tokenizer vocabulary

**Environment variable**: Set `HF_ENDPOINT=https://hf-mirror.com` if HuggingFace connection issues occur.

**Sources:** [zipvoice/bin/infer_zipvoice.py:101-105](), [zipvoice/bin/infer_zipvoice.py:772-782](), [zipvoice/bin/infer_zipvoice.py:25-27]()

---

## Comparison: Raw vs Optimized Mode

| Aspect | Raw Evaluation Mode | Optimized Mode (Default) |
|--------|---------------------|--------------------------|
| Text chunking | No | Yes, at punctuation marks |
| Batch processing | No | Yes, respects max_duration |
| Silence removal | No | Yes, from prompt and output |
| Cross-fade concatenation | No | Yes, 100ms fade |
| Punctuation normalization | No | Yes, adds if missing |
| Use case | Benchmarking, evaluation | Production, quality output |
| Quality | Lower for long texts | Optimized for all lengths |
| Speed | Single pass | Multi-pass for long texts |

**Sources:** [zipvoice/bin/infer_zipvoice.py:315-434](), [zipvoice/bin/infer_zipvoice.py:437-641]()

---

# Page: Dialog TTS Inference

# Dialog TTS Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/infer_zipvoice_dialog.py

</details>



This page documents the dialog TTS inference script for generating multi-speaker conversational speech using ZipVoice-Dialog models. For single-speaker voice cloning, see [Standard TTS Inference](#3.2.1). For production deployment with ONNX, see [ONNX Runtime Inference](#3.2.3).

The script [zipvoice/bin/infer_zipvoice_dialog.py]() provides specialized inference for dialog scenarios where multiple speakers engage in conversation. It supports both mono (single-channel) and stereo (spatially separated left/right channels) output formats.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:1-42]()

---

## Overview

The dialog inference system generates conversational speech by processing speaker-turn markers (`[S1]` and `[S2]`) embedded in the text. It differs from standard TTS inference by:

1. Using specialized dialog models (`ZipVoiceDialog` or `ZipVoiceDialogStereo`)
2. Using `DialogTokenizer` that understands speaker-turn markers
3. Supporting two prompt formats: merged conversation (single audio) or split speakers (two separate audios)
4. Chunking text by speaker turns rather than arbitrary sentence boundaries
5. Optional stereo output with spatial separation between speakers

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:18-42](), [zipvoice/bin/infer_zipvoice_dialog.py:76-79]()

---

## Model Variants

| Model Name | Output Channels | Feature Dimension | Use Case |
|------------|-----------------|-------------------|----------|
| `zipvoice_dialog` | 1 (Mono) | Single channel | Basic conversational speech |
| `zipvoice_dialog_stereo` | 2 (Stereo) | Two channels | Spatially separated speakers (L/R) |

The model is selected via the `--model-name` parameter and determines:
- Number of audio channels in output
- Feature extraction configuration (`num_channels` in `VocosFbank`)
- Vocoder decoding strategy (single decode vs. split left/right)

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:88-93](), [zipvoice/bin/infer_zipvoice_dialog.py:1208-1218](), [zipvoice/bin/infer_zipvoice_dialog.py:1243-1248]()

---

## Input Format

### TSV File Structure

The script accepts a TSV file specified by `--test-list` with two possible formats per line:

**Merged Conversation Format** (4 columns):
```
{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}
```

**Split Conversation Format** (6 columns):
```
{wav_name}\t{spk1_prompt_transcription}\t{spk2_prompt_transcription}\t{spk1_prompt_wav}\t{spk2_prompt_wav}\t{text}
```

### Field Descriptions

| Field | Description |
|-------|-------------|
| `wav_name` | Output filename (without `.wav` extension) |
| `prompt_transcription` | Transcription of prompt audio with `[S1]` and `[S2]` markers |
| `prompt_wav` | Path to prompt audio file(s) |
| `text` | Text to synthesize, must start with `[S1]` speaker marker |

### Example TSV Lines

```tsv
dialog1	[S1]Hello there.[S2]How are you?	prompts/conv1.wav	[S1]I'm doing great![S2]That's wonderful to hear.
dialog2	[S1]Good morning.	[S2]Good morning!	prompts/spk1.wav	prompts/spk2.wav	[S1]How's the weather?[S2]It's sunny today.
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:37-41](), [zipvoice/bin/infer_zipvoice_dialog.py:1074-1090]()

---

## Processing Pipeline

### Normal vs. Raw Evaluation Modes

The script operates in two modes controlled by the `--raw-evaluation` flag:

**Normal Mode** (default, `--raw-evaluation=False`):
- Preprocesses text and audio for optimal quality
- Chunks text by speaker turns
- Removes silences from prompt audio
- Adds punctuation if missing
- Processes chunks in batches

**Raw Evaluation Mode** (`--raw-evaluation=True`):
- Directly feeds prompt and text to model without preprocessing
- Used for evaluating "raw" model performance
- Less efficient, may have quality issues with inappropriate inputs

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:206-211](), [zipvoice/bin/infer_zipvoice_dialog.py:1113-1134]()

---

## Mono Dialog Generation Pipeline

```mermaid
flowchart TD
    TSV["TSV Input File"]
    PARSE["Parse TSV Line<br/>(4 or 6 columns)"]
    
    subgraph "Prompt Processing"
        LOAD_PROMPT["load_prompt_wav()<br/>Load Audio Files"]
        MERGE_PROMPT["Merge/Concatenate<br/>if Multiple Files"]
        SILENCE["remove_silence()<br/>Remove Edge & Long Silences<br/>Add 0.2s Trail"]
        RMS["rms_norm()<br/>Normalize Volume"]
        EXTRACT["VocosFbank.extract()<br/>Feature Extraction"]
        SCALE_FEAT["Scale Features<br/>* feat_scale (0.1)"]
    end
    
    subgraph "Text Processing"
        PUNCT["add_punctuation()<br/>Add If Missing"]
        TOK_STR["DialogTokenizer.texts_to_tokens()<br/>Tokenize to String Tokens"]
        CHUNK["chunk_tokens_dialog()<br/>Split by [S1] Markers<br/>Max ~40s per chunk"]
        TOK_INT["DialogTokenizer.tokens_to_token_ids()<br/>Convert to Integer IDs"]
        BATCH["batchify_tokens()<br/>Group into Batches"]
    end
    
    subgraph "Generation Loop"
        GEN_BATCH["For Each Batch"]
        SAMPLE["ZipVoiceDialog.sample()<br/>Flow Matching Generation<br/>num_step iterations"]
        VOCODER["Vocos.decode()<br/>Features → Waveform"]
        VOL_ADJ["Adjust Volume<br/>Match Prompt RMS"]
    end
    
    subgraph "Postprocessing"
        CONCAT["cross_fade_concat()<br/>Merge Chunks<br/>0.1s Fade"]
        FINAL_SIL["remove_silence()<br/>Remove Edge Silences"]
        SAVE["torchaudio.save()<br/>Save to WAV"]
    end
    
    TSV --> PARSE
    PARSE --> LOAD_PROMPT
    PARSE --> PUNCT
    
    LOAD_PROMPT --> MERGE_PROMPT
    MERGE_PROMPT --> SILENCE
    SILENCE --> RMS
    RMS --> EXTRACT
    EXTRACT --> SCALE_FEAT
    
    PUNCT --> TOK_STR
    TOK_STR --> CHUNK
    CHUNK --> TOK_INT
    TOK_INT --> BATCH
    
    SCALE_FEAT --> GEN_BATCH
    BATCH --> GEN_BATCH
    GEN_BATCH --> SAMPLE
    SAMPLE --> VOCODER
    VOCODER --> VOL_ADJ
    VOL_ADJ --> GEN_BATCH
    
    GEN_BATCH --> CONCAT
    CONCAT --> FINAL_SIL
    FINAL_SIL --> SAVE
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:390-615](), [zipvoice/bin/infer_zipvoice_dialog.py:65-73]()

---

## Stereo Dialog Generation Pipeline

```mermaid
flowchart TD
    INPUT["Input: Prompt(s) + Text"]
    
    subgraph "Prompt Audio Handling"
        CHECK_TYPE["Check Prompt Type"]
        SINGLE["Single Stereo File<br/>(2 channels)"]
        TWO_STEREO["Two Stereo Files<br/>(2 channels each)"]
        TWO_MONO["Two Mono Files<br/>(1 channel each)"]
        
        CONCAT_STEREO["Concatenate<br/>Along Time Axis"]
        BUILD_STEREO["Build Stereo from Mono<br/>Load silence.wav<br/>Place spk1 in L channel<br/>Place spk2 in R channel"]
    end
    
    subgraph "Feature Generation"
        PROCESS["Same as Mono Pipeline<br/>(Chunking, Batching, etc.)"]
        SAMPLE_STEREO["ZipVoiceDialogStereo.sample()<br/>Generates 2x Feature Dim"]
    end
    
    subgraph "Stereo Vocoding"
        SPLIT_FEAT["Split Features<br/>feat_dim // 2"]
        DECODE_LEFT["Vocos.decode()<br/>Left Channel Features"]
        DECODE_RIGHT["Vocos.decode()<br/>Right Channel Features"]
        CAT_LR["torch.cat()<br/>Combine L/R Channels"]
    end
    
    OUTPUT["Output: Stereo WAV<br/>(2 channels)"]
    
    INPUT --> CHECK_TYPE
    CHECK_TYPE --> SINGLE
    CHECK_TYPE --> TWO_STEREO
    CHECK_TYPE --> TWO_MONO
    
    SINGLE --> PROCESS
    TWO_STEREO --> CONCAT_STEREO
    TWO_MONO --> BUILD_STEREO
    CONCAT_STEREO --> PROCESS
    BUILD_STEREO --> PROCESS
    
    PROCESS --> SAMPLE_STEREO
    SAMPLE_STEREO --> SPLIT_FEAT
    SPLIT_FEAT --> DECODE_LEFT
    SPLIT_FEAT --> DECODE_RIGHT
    DECODE_LEFT --> CAT_LR
    DECODE_RIGHT --> CAT_LR
    
    CAT_LR --> OUTPUT
```

**Key Differences from Mono**:
- Requires stereo prompt audio (2 channels) or uses silence padding for mono prompts
- `VocosFbank` extracts features with `num_channels=2`
- Model generates double feature dimension (one per channel)
- Vocoder decodes left and right channels separately
- Output is spatially separated stereo audio

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:785-1040](), [zipvoice/bin/infer_zipvoice_dialog.py:849-881](), [zipvoice/bin/infer_zipvoice_dialog.py:974-1000]()

---

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Main Entry Point"
        MAIN["main()<br/>Line 1154-1279"]
    end
    
    subgraph "Model Loading"
        PARSER["get_parser()<br/>Line 82-230"]
        LOAD_MODEL["Load Model Classes<br/>ZipVoiceDialog or<br/>ZipVoiceDialogStereo<br/>Line 1209-1218"]
        LOAD_CKPT["load_checkpoint() or<br/>safetensors.torch.load_model()<br/>Line 1220-1225"]
        LOAD_VOCAB["DialogTokenizer<br/>Line 1196"]
    end
    
    subgraph "Vocoder & Features"
        GET_VOC["get_vocoder()<br/>Line 233-244"]
        FEAT_EXT["VocosFbank<br/>Line 1248"]
    end
    
    subgraph "Generation Functions: Mono"
        GEN_LIST["generate_list()<br/>Line 1043-1151"]
        GEN_SENT["generate_sentence()<br/>Line 390-615<br/>Normal Mode"]
        GEN_RAW["generate_sentence_raw_evaluation()<br/>Line 247-387<br/>Raw Mode"]
    end
    
    subgraph "Generation Functions: Stereo"
        GEN_STEREO["generate_sentence_stereo()<br/>Line 785-1040<br/>Normal Mode"]
        GEN_STEREO_RAW["generate_sentence_stereo_raw_evaluation()<br/>Line 618-782<br/>Raw Mode"]
    end
    
    subgraph "Utility Functions"
        CHUNK["chunk_tokens_dialog()<br/>from zipvoice.utils.infer"]
        BATCHIFY["batchify_tokens()<br/>from zipvoice.utils.infer"]
        CROSSFADE["cross_fade_concat()<br/>from zipvoice.utils.infer"]
        RM_SIL["remove_silence()<br/>from zipvoice.utils.infer"]
    end
    
    MAIN --> PARSER
    MAIN --> LOAD_MODEL
    MAIN --> LOAD_CKPT
    MAIN --> LOAD_VOCAB
    MAIN --> GET_VOC
    MAIN --> FEAT_EXT
    MAIN --> GEN_LIST
    
    GEN_LIST --> GEN_SENT
    GEN_LIST --> GEN_RAW
    GEN_LIST --> GEN_STEREO
    GEN_LIST --> GEN_STEREO_RAW
    
    GEN_SENT --> CHUNK
    GEN_SENT --> BATCHIFY
    GEN_SENT --> CROSSFADE
    GEN_SENT --> RM_SIL
    
    GEN_STEREO --> CHUNK
    GEN_STEREO --> BATCHIFY
    GEN_STEREO --> CROSSFADE
    GEN_STEREO --> RM_SIL
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:1154-1279](), [zipvoice/bin/infer_zipvoice_dialog.py:247-1151]()

---

## Key Parameters

### Model Selection

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model-name` | `zipvoice_dialog` | Model variant: `zipvoice_dialog` or `zipvoice_dialog_stereo` |
| `--model-dir` | `None` | Local model directory (downloads from HuggingFace if not specified) |
| `--checkpoint-name` | `model.pt` | Checkpoint filename within model directory |
| `--vocoder-path` | `None` | Custom vocoder path (uses `charactr/vocos-mel-24khz` if not specified) |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:88-117]()

### Generation Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--guidance-scale` | `1.5` | Classifier-free guidance scale (higher = more adherence to text) |
| `--num-step` | `16` | Number of flow matching sampling steps |
| `--speed` | `1.0` | Speech speed multiplier (>1.0 speeds up, <1.0 slows down) |
| `--t-shift` | `0.5` | Time shift parameter for flow matching |
| `--feat-scale` | `0.1` | Feature scaling factor |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:142-174]()

### Audio Processing

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--target-rms` | `0.1` | Target RMS for volume normalization (0 disables) |
| `--remove-long-sil` | `False` | Remove long silences in middle of generated speech |
| `--silence-wav` | `assets/silence.wav` | Silence template for stereo generation with mono prompts |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:177-196]()

### Batch Processing

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--max-duration` | `100` | Maximum duration (seconds) per batch (including prompt + generated) |

Longer texts are automatically chunked by speaker turns and batched to fit within `max-duration`. This prevents GPU out-of-memory errors when generating long conversations.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:214-220](), [zipvoice/bin/infer_zipvoice_dialog.py:509-523]()

### Evaluation Mode

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--raw-evaluation` | `False` | Use raw mode without preprocessing (for model evaluation) |

Raw evaluation mode bypasses:
- Text punctuation addition
- Silence removal from prompts
- Text chunking by speaker turns
- Batch processing optimization

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:206-211]()

---

## Prompt Audio Requirements

### Duration Recommendations

The script validates prompt duration and issues warnings:

| Prompt Duration | Status | Impact |
|-----------------|--------|--------|
| < 10 seconds | Recommended | Optimal inference speed and quality |
| 10-20 seconds | Acceptable | Slightly slower, good quality |
| 20-40 seconds | Warning | Slower inference, possible quality degradation |
| > 40 seconds | Warning | Significantly slower, quality may suffer |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:482-492](), [zipvoice/bin/infer_zipvoice_dialog.py:893-903]()

### Channel Requirements

**Mono Model** (`zipvoice_dialog`):
- Accepts mono or stereo prompt audio
- Multi-channel audio is automatically mixed to mono
- Single prompt file or two separate speaker files

**Stereo Model** (`zipvoice_dialog_stereo`):
- Requires stereo (2-channel) prompt audio
- For mono prompts, uses `--silence-wav` template to build stereo
  - Speaker 1 placed in left channel
  - Speaker 2 placed in right channel
- Maintains spatial separation throughout generation

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:452-470](), [zipvoice/bin/infer_zipvoice_dialog.py:849-881]()

---

## Text Chunking Strategy

### Speaker-Turn Based Chunking

The `chunk_tokens_dialog()` function splits text at speaker-turn markers (`[S1]`) to maintain conversational coherence:

```python
# Example text with speaker turns
text = "[S1]Hello there.[S2]Hi! How are you?[S1]I'm doing great.[S2]That's wonderful."

# Chunked into segments at [S1] boundaries:
# Chunk 1: "[S1]Hello there.[S2]Hi! How are you?"
# Chunk 2: "[S1]I'm doing great.[S2]That's wonderful."
```

### Duration-Based Constraints

Chunks are sized so that `prompt_duration + generated_duration ≈ 40 seconds`:

1. Calculate token duration from prompt: `token_duration = prompt_duration / (num_prompt_tokens * speed)`
2. Determine max tokens per chunk: `max_tokens = (40 - prompt_duration) / token_duration`
3. Split text at `[S1]` markers without exceeding `max_tokens`

This ensures consistent memory usage and prevents GPU OOM errors.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:509-514](), [zipvoice/bin/infer_zipvoice_dialog.py:920-925]()

---

## Batch Processing

### Batchification Strategy

The `batchify_tokens()` function groups chunks into batches while respecting the `--max-duration` constraint:

```mermaid
flowchart LR
    CHUNKS["Chunked Tokens<br/>[chunk1, chunk2, ..., chunkN]"]
    
    subgraph "Batchify Process"
        ESTIMATE["Estimate Duration<br/>prompt_dur + token_dur * num_tokens"]
        GROUP["Group Chunks<br/>Total Duration < max_duration"]
        BATCH["Create Batch<br/>[chunk_i, chunk_j, ...]"]
    end
    
    OUTPUT["Batches<br/>[[batch1_chunks], [batch2_chunks], ...]<br/>Chunk Indices<br/>[idx1, idx2, ...]"]
    
    CHUNKS --> ESTIMATE
    ESTIMATE --> GROUP
    GROUP --> BATCH
    BATCH --> OUTPUT
```

**Benefits**:
- Parallel processing of compatible chunks
- Efficient GPU utilization
- Maintains original chunk order via indices

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:521-523](), [zipvoice/bin/infer_zipvoice_dialog.py:529-558]()

---

## Waveform Concatenation

### Cross-Fade Merge

After generating individual chunks, they are merged using `cross_fade_concat()` with a 0.1-second cross-fade:

```
Chunk 1:  [==================]
                            \/  <- 0.1s fade
Chunk 2:                  [==================]
                                          \/  <- 0.1s fade
Chunk 3:                                [==================]

Final:    [============================================]
```

This prevents audible clicks or discontinuities between chunks.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:590-592](), [zipvoice/bin/infer_zipvoice_dialog.py:1015-1017]()

### Silence Removal

Two silence removal passes:

1. **Prompt preprocessing**: Removes edge and long silences, adds 0.2s trailing silence to prevent prompt leakage
2. **Final output**: Removes edge silences (and optionally long silences if `--remove-long-sil` is set)

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:474-476](), [zipvoice/bin/infer_zipvoice_dialog.py:593-595]()

---

## Performance Metrics

The script tracks and reports detailed timing metrics:

| Metric | Description |
|--------|-------------|
| `t` | Total generation time (model + vocoder) |
| `t_no_vocoder` | Model generation time only |
| `t_vocoder` | Vocoder decoding time only |
| `wav_seconds` | Duration of generated audio |
| `rtf` | Real-time factor: `t / wav_seconds` |
| `rtf_no_vocoder` | RTF excluding vocoder |
| `rtf_vocoder` | RTF for vocoder only |

Example output:
```
[Sentence: 0] RTF: 0.0124
Average RTF: 0.0135
Average RTF w/o vocoder: 0.0089
Average RTF vocoder: 0.0046
```

An RTF of 0.0124 means the system generates audio **80.6x faster than real-time**.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:604-612](), [zipvoice/bin/infer_zipvoice_dialog.py:1136-1150]()

---

## Usage Examples

### Basic Mono Dialog Generation

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog \
    --test-list dialog_prompts.tsv \
    --res-dir results/dialog_mono \
    --guidance-scale 1.5 \
    --num-step 16
```

### Stereo Dialog with Custom Parameters

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog_stereo \
    --test-list dialog_prompts.tsv \
    --res-dir results/dialog_stereo \
    --guidance-scale 2.0 \
    --num-step 16 \
    --speed 1.1 \
    --target-rms 0.12 \
    --remove-long-sil True
```

### Local Model with Raw Evaluation

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog \
    --model-dir /path/to/local/model \
    --checkpoint-name epoch-100.pt \
    --test-list eval_set.tsv \
    --res-dir results/raw_eval \
    --raw-evaluation True
```

### CPU Inference

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog \
    --test-list dialog_prompts.tsv \
    --res-dir results/cpu \
    --num-thread 8 \
    --max-duration 50
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:23-42]()

---

## Differences from Standard TTS

| Aspect | Standard TTS | Dialog TTS |
|--------|--------------|------------|
| **Model Class** | `ZipVoice` or `ZipVoiceDistill` | `ZipVoiceDialog` or `ZipVoiceDialogStereo` |
| **Tokenizer** | `EmiliaTokenizer`, `LibriTTSTokenizer`, etc. | `DialogTokenizer` |
| **Speaker Markers** | Not used | `[S1]` and `[S2]` required |
| **Prompt Format** | Single speaker audio + transcription | Conversation audio with speaker turns |
| **Chunking Strategy** | By sentence/punctuation | By speaker turn (`[S1]` markers) |
| **Output Channels** | Mono (1) | Mono (1) or Stereo (2) |
| **Typical Use Case** | Voice cloning, audiobooks | Conversations, interviews, podcasts |

**Sources**: Comparison with [zipvoice/bin/infer_zipvoice.py]() structure

---

## Model Configuration Files

When using a local model directory with `--model-dir`, the following files must be present:

| File | Purpose |
|------|---------|
| `model.pt` or `{checkpoint-name}` | PyTorch model checkpoint |
| `model.json` | Model architecture configuration |
| `tokens.txt` | Tokenizer vocabulary with speaker markers |

The `model.json` structure for dialog models:

```json
{
  "model": {
    "encoder_dim": 512,
    "num_heads": 8,
    // ... other architecture parameters
  },
  "feature": {
    "type": "vocos",
    "sampling_rate": 24000
  }
}
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:1169-1194](), [zipvoice/bin/infer_zipvoice_dialog.py:1205-1218](), [zipvoice/bin/infer_zipvoice_dialog.py:1242-1253]()

---

# Page: ONNX Runtime Inference

# ONNX Runtime Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/infer_zipvoice_onnx.py
- zipvoice/bin/onnx_export.py

</details>



## Purpose and Scope

This page documents the ONNX Runtime inference path provided by the `infer_zipvoice_onnx.py` script. ONNX Runtime enables cross-platform deployment of ZipVoice models with reduced dependencies, making it suitable for production environments where PyTorch may be unavailable or undesirable. The script supports both standard float32 ONNX models and INT8-quantized variants for reduced model size and faster inference.

For exporting PyTorch models to ONNX format, see [ONNX Export](#6.2). For standard PyTorch-based inference with advanced features, see [Standard TTS Inference](#3.2.1). For multi-speaker dialog generation, see [Dialog TTS Inference](#3.2.2).

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:1-55]()

---

## Overview

### When to Use ONNX Runtime

The ONNX inference path is designed for specific deployment scenarios:

| Use Case | ONNX Runtime | PyTorch |
|----------|-------------|---------|
| Cross-platform deployment | ✓ | Limited |
| Minimal dependencies | ✓ | ✗ |
| Model size constraints | ✓ (INT8) | ✗ |
| CPU-only environments | ✓ | ✓ |
| Advanced features (chunking, cross-fade) | ✓ | ✓ |
| TensorRT acceleration | ✗ | ✓ |
| Training/fine-tuning | ✗ | ✓ |

**Key Differences from PyTorch Inference:**
- Uses separate `text_encoder.onnx` and `fm_decoder.onnx` files
- Requires ONNX Runtime instead of full PyTorch installation
- Supports INT8 quantization for reduced model size
- Shares preprocessing and postprocessing logic with standard inference
- CPU execution only (no GPU support via ONNX Runtime)

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:19-55]()

---

## ONNX Model Architecture

ZipVoice models exported to ONNX format are split into two separate components to optimize memory usage and enable flexible deployment:

```mermaid
graph TB
    subgraph "ONNX Model Components"
        TE["text_encoder.onnx<br/>(OnnxTextModel)"]
        FMD["fm_decoder.onnx<br/>(OnnxFlowMatchingModel)"]
    end
    
    subgraph "Inputs"
        TOK["tokens<br/>(int64)"]
        PTOK["prompt_tokens<br/>(int64)"]
        PLEN["prompt_features_len<br/>(int64)"]
        SPD["speed<br/>(float32)"]
        T["t (timestep)<br/>(float32)"]
        X["x (noise)<br/>(float32)"]
        SC["speech_condition<br/>(float32)"]
        GS["guidance_scale<br/>(float32)"]
    end
    
    subgraph "Outputs"
        TC["text_condition<br/>(float32)"]
        V["v (velocity)<br/>(float32)"]
    end
    
    TOK --> TE
    PTOK --> TE
    PLEN --> TE
    SPD --> TE
    TE --> TC
    
    T --> FMD
    X --> FMD
    TC --> FMD
    SC --> FMD
    GS --> FMD
    FMD --> V
```

**Text Encoder:**
- Input: Token sequences, prompt information, speed control
- Output: Text condition embeddings with duration prediction
- Operations: Token embedding, transformer encoding, duration alignment
- File: `text_encoder.onnx` or `text_encoder_int8.onnx`

**FM Decoder:**
- Input: Timestep, noise, text/speech conditions, guidance scale
- Output: Velocity field for flow matching ODE step
- Operations: Flow matching transformer decoding
- File: `fm_decoder.onnx` or `fm_decoder_int8.onnx`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:275-348](), [zipvoice/bin/onnx_export.py:112-217]()

---

## OnnxModel Class

The `OnnxModel` class [zipvoice/bin/infer_zipvoice_onnx.py:275-348]() wraps ONNX Runtime sessions for both model components:

```mermaid
graph TB
    subgraph "OnnxModel Class"
        INIT["__init__()<br/>Initialize sessions"]
        INIT_TE["init_text_encoder()<br/>Load text_encoder.onnx"]
        INIT_FM["init_fm_decoder()<br/>Load fm_decoder.onnx"]
        RUN_TE["run_text_encoder()<br/>Execute text encoder"]
        RUN_FM["run_fm_decoder()<br/>Execute FM decoder"]
    end
    
    subgraph "ONNX Runtime Sessions"
        TE_SESS["text_encoder<br/>InferenceSession"]
        FM_SESS["fm_decoder<br/>InferenceSession"]
        OPTS["session_opts<br/>SessionOptions"]
    end
    
    subgraph "Configuration"
        THREADS["num_thread<br/>CPU threads"]
        META["feat_dim<br/>From metadata"]
    end
    
    INIT --> INIT_TE
    INIT --> INIT_FM
    INIT_TE --> TE_SESS
    INIT_FM --> FM_SESS
    THREADS --> OPTS
    OPTS --> TE_SESS
    OPTS --> FM_SESS
    FM_SESS --> META
    
    RUN_TE --> TE_SESS
    RUN_FM --> FM_SESS
```

### Key Methods

**`__init__(text_encoder_path, fm_decoder_path, num_thread)`** [zipvoice/bin/infer_zipvoice_onnx.py:276-289]()
- Creates ONNX Runtime session options with thread configuration
- Initializes both model components
- Extracts `feat_dim` from FM decoder metadata

**`run_text_encoder(tokens, prompt_tokens, prompt_features_len, speed)`** [zipvoice/bin/infer_zipvoice_onnx.py:307-325]()
- Converts PyTorch tensors to NumPy for ONNX Runtime
- Executes text encoder session
- Returns text condition embeddings as PyTorch tensor

**`run_fm_decoder(t, x, text_condition, speech_condition, guidance_scale)`** [zipvoice/bin/infer_zipvoice_onnx.py:327-347]()
- Executes one step of the flow matching ODE solver
- Returns velocity field for updating `x`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:275-348]()

---

## Inference Flow

The ONNX inference process follows the same high-level structure as PyTorch inference but uses ONNX Runtime for model execution:

```mermaid
graph TD
    START["Start Inference"]
    LOAD_PROMPT["load_prompt_wav()<br/>Load audio"]
    RMS["rms_norm()<br/>Normalize volume"]
    EXTRACT["feature_extractor.extract()<br/>VocosFbank features"]
    TOK["tokenizer.texts_to_token_ids()<br/>Tokenize text"]
    
    subgraph "Text Encoding (ONNX)"
        RUN_TE["model.run_text_encoder()<br/>Get text_condition"]
    end
    
    subgraph "Flow Matching Sampling (ONNX)"
        INIT_NOISE["x = randn()<br/>Initialize noise"]
        TIMESTEPS["get_time_steps()<br/>ODE timesteps"]
        LOOP_START{"For each<br/>timestep"}
        RUN_FM["model.run_fm_decoder()<br/>Get velocity v"]
        UPDATE["x = x + v * dt<br/>Euler step"]
        LOOP_END["Next timestep"]
    end
    
    DECODE["vocoder.decode()<br/>Features to waveform"]
    SAVE["torchaudio.save()<br/>Save WAV file"]
    
    START --> LOAD_PROMPT
    LOAD_PROMPT --> RMS
    RMS --> EXTRACT
    EXTRACT --> TOK
    TOK --> RUN_TE
    
    RUN_TE --> INIT_NOISE
    RUN_TE --> TIMESTEPS
    INIT_NOISE --> LOOP_START
    TIMESTEPS --> LOOP_START
    LOOP_START -->|Yes| RUN_FM
    RUN_FM --> UPDATE
    UPDATE --> LOOP_END
    LOOP_END --> LOOP_START
    LOOP_START -->|Done| DECODE
    
    DECODE --> SAVE
```

### Sample Function

The `sample()` function [zipvoice/bin/infer_zipvoice_onnx.py:350-413]() implements the flow matching ODE solver:

**Steps:**
1. **Text Encoding**: Convert tokens to text condition embeddings via `run_text_encoder()`
2. **Initialize State**: Create random noise `x` with shape `(1, num_frames, feat_dim)`
3. **Prepare Conditions**: Pad speech condition to match sequence length
4. **ODE Solving Loop**: For each timestep in `timesteps`:
   - Call `run_fm_decoder()` to get velocity field `v`
   - Update: `x = x + v * (timesteps[step+1] - timesteps[step])`
5. **Extract Result**: Remove prompt frames from output: `x[:, prompt_features_len:, :]`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:350-413]()

---

## Generation Functions

### generate_sentence_raw_evaluation()

[zipvoice/bin/infer_zipvoice_onnx.py:417-525]()

Generates speech without preprocessing optimizations, directly feeding inputs to the model. Used for evaluating raw model performance.

**Key Characteristics:**
- No text chunking
- No silence removal from prompt
- No punctuation additions
- Single-pass generation
- Faster but may produce suboptimal results for long texts or noisy prompts

### generate_sentence()

[zipvoice/bin/infer_zipvoice_onnx.py:528-693]()

Production-quality generation with preprocessing and postprocessing optimizations:

**Preprocessing:**
1. Remove silences from prompt: `remove_silence(prompt_wav, only_edge=False, trail_sil=200)`
2. Add trailing 0.2s silence to prevent prompt leakage
3. Add punctuation to text if missing: `add_punctuation()`
4. Chunk text by punctuation: `chunk_tokens_punctuation(tokens_str, max_tokens)`

**Processing:**
- Sequential generation of text chunks
- Each chunk uses same prompt features
- Cross-fade concatenation of output chunks: `cross_fade_concat(chunked_wavs, fade_duration=0.1)`

**Postprocessing:**
- Remove edge silences from final output
- Optionally remove long internal silences if `remove_long_sil=True`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:417-693]()

---

## Command-Line Usage

### Basic Single-Sentence Inference

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 False \
    --model-name zipvoice \
    --prompt-wav prompt.wav \
    --prompt-text "I am a prompt." \
    --text "I am a sentence to synthesize." \
    --res-wav-path result.wav
```

### Batch Inference from TSV

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 False \
    --model-name zipvoice_distill \
    --test-list test.tsv \
    --res-dir results \
    --num-thread 4
```

**TSV Format:** Each line contains tab-separated values:
```
{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}
```

### Using INT8 Quantized Models

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 True \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "Reference text." \
    --text "Target text to generate."
```

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:24-55]()

---

## Parameters Reference

### Model Selection

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--onnx-int8` | bool | `False` | Use INT8 quantized models (`*_int8.onnx`) |
| `--model-name` | str | `"zipvoice"` | Model type: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | `None` | Local directory with ONNX models; downloads from HuggingFace if not specified |

### Input/Output

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--prompt-wav` | str | `None` | Path to reference audio file |
| `--prompt-text` | str | `None` | Transcription of prompt audio |
| `--text` | str | `None` | Text to synthesize |
| `--test-list` | str | `None` | Path to TSV file for batch processing |
| `--res-wav-path` | str | `"result.wav"` | Output path for single inference |
| `--res-dir` | str | `"results"` | Output directory for batch inference |

### Sampling Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--num-step` | int | Model-specific | Number of ODE solver steps (16 for zipvoice, 8 for distill) |
| `--guidance-scale` | float | Model-specific | Classifier-free guidance scale (1.0 for zipvoice, 3.0 for distill) |
| `--t-shift` | float | `0.5` | Time shift parameter for ODE timesteps |
| `--speed` | float | `1.0` | Speech speed control (>1.0 = faster) |
| `--target-rms` | float | `0.1` | Target RMS for volume normalization (0 = disable) |
| `--feat-scale` | float | `0.1` | Feature scaling factor |

### Preprocessing Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--raw-evaluation` | bool | `False` | Skip preprocessing optimizations (requires `--test-list`) |
| `--remove-long-sil` | bool | `False` | Remove long silences in middle of generated speech |

### Tokenization

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--tokenizer` | str | `"emilia"` | Tokenizer type: `emilia`, `libritts`, `espeak`, `simple` |
| `--lang` | str | `"en-us"` | Language for `espeak` tokenizer |

### System Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--vocoder-path` | str | `None` | Path to vocoder checkpoint; downloads if not specified |
| `--num-thread` | int | `1` | CPU threads for ONNX Runtime and PyTorch |
| `--seed` | int | `666` | Random seed for reproducibility |

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:99-272]()

---

## Model Loading Process

The script handles both local and remote ONNX models with automatic fallback:

```mermaid
graph TD
    START["Start Loading"]
    CHECK_DIR{"--model-dir<br/>specified?"}
    
    subgraph "Local Loading"
        VALIDATE["Validate directory"]
        CHECK_FILES{"All files<br/>present?"}
        LOCAL_LOAD["Load from local paths"]
    end
    
    subgraph "Remote Loading"
        HF_DL_TE["hf_hub_download()<br/>text_encoder*.onnx"]
        HF_DL_FM["hf_hub_download()<br/>fm_decoder*.onnx"]
        HF_DL_CFG["hf_hub_download()<br/>model.json"]
        HF_DL_TOK["hf_hub_download()<br/>tokens.txt"]
    end
    
    ONNX_SESSION["ort.InferenceSession()<br/>Create ONNX sessions"]
    VOCODER["get_vocoder()<br/>Load vocoder"]
    TOKENIZER["Initialize tokenizer"]
    FEAT_EXT["VocosFbank()<br/>Feature extractor"]
    
    START --> CHECK_DIR
    CHECK_DIR -->|Yes| VALIDATE
    VALIDATE --> CHECK_FILES
    CHECK_FILES -->|Yes| LOCAL_LOAD
    CHECK_FILES -->|No| ERROR["FileNotFoundError"]
    
    CHECK_DIR -->|No| HF_DL_TE
    HF_DL_TE --> HF_DL_FM
    HF_DL_FM --> HF_DL_CFG
    HF_DL_CFG --> HF_DL_TOK
    
    LOCAL_LOAD --> ONNX_SESSION
    HF_DL_TOK --> ONNX_SESSION
    ONNX_SESSION --> VOCODER
    VOCODER --> TOKENIZER
    TOKENIZER --> FEAT_EXT
```

### Required Files

For local model directory, the following files must be present:

| File | Description |
|------|-------------|
| `text_encoder.onnx` | Text encoder model (or `text_encoder_int8.onnx` if using INT8) |
| `fm_decoder.onnx` | Flow matching decoder (or `fm_decoder_int8.onnx` if using INT8) |
| `model.json` | Model configuration (feature type, sampling rate, etc.) |
| `tokens.txt` | Tokenizer vocabulary file |

**HuggingFace Repository:** `k2-fsa/ZipVoice`

**Model Paths:**
- `zipvoice/`: Base model (16 steps)
- `zipvoice_distill/`: Distilled model (8 steps)

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:812-872]()

---

## INT8 Quantization

INT8 quantization reduces model size and can improve inference speed on CPUs with limited memory:

### Size Comparison

| Model | Float32 Size | INT8 Size | Reduction |
|-------|-------------|-----------|-----------|
| text_encoder.onnx | ~200 MB | ~50 MB | 75% |
| fm_decoder.onnx | ~400 MB | ~100 MB | 75% |

### Quality Trade-offs

**Advantages:**
- Significantly smaller model files (4x reduction)
- Lower memory footprint during inference
- Faster inference on some CPU architectures

**Disadvantages:**
- Slight quality degradation (typically imperceptible)
- Quantization noise may be more noticeable at very low sampling rates
- Not beneficial for GPU inference

### Usage

Enable INT8 models by setting `--onnx-int8 True`:

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 True \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "Reference." \
    --text "Target text."
```

The script automatically selects `*_int8.onnx` files when this flag is enabled [zipvoice/bin/infer_zipvoice_onnx.py:805-810]().

**Quantization Method:** Dynamic quantization applied to MatMul operations using `onnxruntime.quantization.quantize_dynamic()`. See [ONNX Export](#6.2) for details on the export process.

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:53-54](), [zipvoice/bin/infer_zipvoice_onnx.py:805-810](), [zipvoice/bin/onnx_export.py:403-419]()

---

## Performance Considerations

### CPU Thread Configuration

The `--num-thread` parameter controls parallelism for both ONNX Runtime and PyTorch (vocoder):

```python
torch.set_num_threads(args.num_thread)
torch.set_num_interop_threads(args.num_thread)

session_opts.inter_op_num_threads = num_thread
session_opts.intra_op_num_threads = num_thread
```

**Recommendations:**
- Single-threaded (`--num-thread 1`): Best for latency-sensitive applications
- Multi-threaded (`--num-thread 4-8`): Better throughput for batch processing
- Avoid over-subscription: Set to number of physical cores or less

### Real-Time Factor (RTF)

The script reports detailed timing metrics [zipvoice/bin/infer_zipvoice_onnx.py:510-518]():

| Metric | Description |
|--------|-------------|
| `rtf` | Total processing time / audio duration |
| `rtf_no_vocoder` | Model inference time / audio duration |
| `rtf_vocoder` | Vocoder processing time / audio duration |

**Typical Performance (CPU, ZipVoice-Distill):**
- RTF without vocoder: ~0.3-0.5x (300-500% realtime)
- RTF with vocoder: ~0.5-0.8x (500-800% realtime)
- Single thread: ~1.0x realtime on modern CPUs

### Memory Usage

| Component | Approximate Memory |
|-----------|-------------------|
| text_encoder.onnx (float32) | 200 MB |
| fm_decoder.onnx (float32) | 400 MB |
| Vocoder | 100 MB |
| Intermediate buffers | 50-200 MB (varies with sequence length) |
| **Total** | **~750-900 MB** |

INT8 quantization reduces model memory by ~300 MB.

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:280-285](), [zipvoice/bin/infer_zipvoice_onnx.py:773-774](), [zipvoice/bin/infer_zipvoice_onnx.py:510-525]()

---

## Comparison with PyTorch Inference

### Feature Parity Matrix

| Feature | ONNX Runtime | PyTorch |
|---------|-------------|---------|
| Text chunking | ✓ | ✓ |
| Cross-fade concatenation | ✓ | ✓ |
| Silence removal | ✓ | ✓ |
| Punctuation handling | ✓ | ✓ |
| All tokenizers | ✓ | ✓ |
| INT8 quantization | ✓ | ✗ |
| GPU acceleration | ✗ | ✓ |
| TensorRT export | ✗ | ✓ |
| Batch processing | Limited | ✓ |

### Code Sharing

The ONNX inference script reuses preprocessing/postprocessing from standard inference:

```python
from zipvoice.bin.infer_zipvoice import get_vocoder
from zipvoice.utils.infer import (
    add_punctuation,
    chunk_tokens_punctuation,
    cross_fade_concat,
    load_prompt_wav,
    remove_silence,
    rms_norm,
)
```

This ensures consistent behavior across inference paths while maintaining minimal dependencies for the ONNX model execution itself.

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:73-90]()

---

## Example Workflow

### Complete End-to-End Example

```bash
# 1. Export PyTorch model to ONNX (once)
python3 -m zipvoice.bin.onnx_export \
    --model-name zipvoice_distill \
    --model-dir exp/zipvoice_distill \
    --checkpoint-name epoch-11-avg-4.pt \
    --onnx-model-dir onnx_models/zipvoice_distill

# 2. Run inference with ONNX model
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 False \
    --model-dir onnx_models/zipvoice_distill \
    --prompt-wav examples/prompt.wav \
    --prompt-text "This is my voice speaking clearly." \
    --text "Now I want to synthesize this new sentence in my voice." \
    --res-wav-path output.wav \
    --num-step 8 \
    --guidance-scale 3.0 \
    --speed 1.0 \
    --num-thread 4

# 3. Batch processing from TSV
cat > test_batch.tsv << EOF
sample1	Hello world	prompts/sample1.wav	This is the first test sentence.
sample2	Good morning	prompts/sample2.wav	This is the second test sentence.
EOF

python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --model-dir onnx_models/zipvoice_distill \
    --test-list test_batch.tsv \
    --res-dir batch_results \
    --num-thread 4
```

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:24-55](), [zipvoice/bin/onnx_export.py:18-32]()

---

# Page: Parameters and Tuning

# Parameters and Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- zipvoice/bin/infer_zipvoice.py
- zipvoice/luxvoice.py

</details>



This page provides comprehensive documentation of all parameters that control TTS generation quality, speed, and characteristics in LuxTTS/ZipVoice. These parameters can be adjusted during inference to fine-tune the output speech for different use cases and quality requirements.

For basic usage examples, see [Quick Start with LuxTTS API](#2.2). For detailed inference script documentation, see [Command-Line Inference](#3.2). For information about training parameters, see [Training Configuration](#5.1).

## Overview

The system provides three categories of tunable parameters:

1. **Sampling Parameters**: Control the flow matching diffusion process (`num_steps`, `guidance_scale`, `t_shift`)
2. **Audio Processing Parameters**: Control audio characteristics and post-processing (`rms`, `speed`, `return_smooth`, `feat_scale`)
3. **Inference Optimization Parameters**: Control memory usage and processing behavior (`duration`, `max_duration`, `remove_long_sil`, `raw_evaluation`)

These parameters are exposed in three interfaces:
- **LuxTTS API**: `encode_prompt()` and `generate_speech()` methods in [zipvoice/luxvoice.py]()
- **Standard CLI**: `infer_zipvoice.py` in [zipvoice/bin/infer_zipvoice.py]()
- **Dialog CLI**: `infer_zipvoice_dialog.py` (inherits most parameters from standard CLI)

**Sources**: [README.md:70-99](), [zipvoice/luxvoice.py:30-52](), [zipvoice/bin/infer_zipvoice.py:108-298]()

---

## Parameter Flow Architecture

The following diagram illustrates how parameters flow through the inference pipeline and which components they affect:

```mermaid
flowchart TB
    subgraph "User Input"
        PROMPT["Prompt Audio"]
        TEXT["Target Text"]
    end
    
    subgraph "encode_prompt Parameters"
        DUR["duration<br/>(default: 5s)"]
        RMS_ENC["rms<br/>(default: 0.001)"]
    end
    
    subgraph "generate_speech Parameters"
        STEPS["num_steps<br/>(default: 4)"]
        GUIDE["guidance_scale<br/>(default: 3.0)"]
        TSHIFT["t_shift<br/>(default: 0.5)"]
        SPEED["speed<br/>(default: 1.0)"]
        SMOOTH["return_smooth<br/>(default: False)"]
    end
    
    subgraph "Advanced CLI Parameters"
        FEAT["feat_scale<br/>(default: 0.1)"]
        MAX_DUR["max_duration<br/>(default: 100)"]
        REM_SIL["remove_long_sil<br/>(default: False)"]
        RAW["raw_evaluation<br/>(default: False)"]
    end
    
    subgraph "Processing Pipeline"
        TRANS["Transcription"]
        TOK_PROMPT["Tokenize Prompt"]
        FEAT_EXT["Feature Extraction"]
        NORM["RMS Normalization"]
        TOK_TEXT["Tokenize Text"]
        FM["Flow Matching Sampling"]
        VOC["Vocoder"]
        POST["Post-Processing"]
    end
    
    PROMPT --> TRANS
    DUR --> TRANS
    
    TRANS --> TOK_PROMPT
    TRANS --> FEAT_EXT
    
    FEAT_EXT --> NORM
    RMS_ENC --> NORM
    FEAT --> NORM
    
    TEXT --> TOK_TEXT
    TOK_PROMPT --> FM
    TOK_TEXT --> FM
    NORM --> FM
    
    STEPS --> FM
    GUIDE --> FM
    TSHIFT --> FM
    SPEED --> FM
    
    FM --> VOC
    SMOOTH --> VOC
    
    VOC --> POST
    REM_SIL --> POST
    
    MAX_DUR -.controls batching.-> FM
    RAW -.disables.-> TRANS
    RAW -.disables.-> POST
```

**Sources**: [zipvoice/luxvoice.py:30-52](), [zipvoice/bin/infer_zipvoice.py:315-641]()

---

## Sampling Parameters

These parameters control the core flow matching diffusion process that generates acoustic features. They have the most significant impact on output quality and inference speed.

### num_steps (Number of Sampling Steps)

Controls how many discrete steps the flow matching model takes to refine the generated features.

| Parameter | Type | Default (API) | Default (CLI) | Valid Range |
|-----------|------|---------------|---------------|-------------|
| `num_steps` (API) / `num_step` (CLI) | `int` | 4 | Model-dependent* | 1-32+ |

**Model-Dependent Defaults**:
- ZipVoice: 16 steps [zipvoice/bin/infer_zipvoice.py:734]()
- ZipVoice-Distill: 8 steps [zipvoice/bin/infer_zipvoice.py:738]()
- LuxTTS API: 4 steps [zipvoice/luxvoice.py:37]()

**Effect on Output**:
- **Lower values (1-3)**: Faster inference, artifacts may appear, reduced naturalness
- **Optimal values (4-8)**: Best speed/quality tradeoff, used by LuxTTS API
- **Higher values (16+)**: Marginal quality improvements, significantly slower

**Tuning Guidance**:
```python
# Fast preview (acceptable quality)
num_steps = 2

# Recommended for production (LuxTTS default)
num_steps = 4

# High quality (diminishing returns)
num_steps = 8

# Maximum quality (rarely needed)
num_steps = 16
```

**Performance Impact**:
- Inference time scales approximately linearly with `num_steps`
- 4 steps achieves >150x realtime on GPU [README.md:24]()
- Vocoder remains constant regardless of `num_steps`

**Sources**: [README.md:82](), [zipvoice/luxvoice.py:37](), [zipvoice/bin/infer_zipvoice.py:219-223,732-741]()

---

### guidance_scale (Classifier-Free Guidance Scale)

Controls the strength of conditional guidance during sampling. Higher values make the model adhere more strongly to the prompt voice characteristics but may reduce diversity.

| Parameter | Type | Default (API) | Default (CLI) | Valid Range |
|-----------|------|---------------|---------------|-------------|
| `guidance_scale` | `float` | 3.0 | Model-dependent* | 0.0-10.0+ |

**Model-Dependent Defaults**:
- ZipVoice: 1.0 [zipvoice/bin/infer_zipvoice.py:735]()
- ZipVoice-Distill: 3.0 [zipvoice/bin/infer_zipvoice.py:739]()
- LuxTTS API: 3.0 [zipvoice/luxvoice.py:37]()

**Effect on Output**:
- **guidance_scale = 0.0**: Unconditional generation (ignores prompt)
- **guidance_scale = 1.0**: Standard sampling (balanced)
- **guidance_scale = 3.0**: Strong prompt adherence (distilled models)
- **guidance_scale > 5.0**: Very strong adherence, may sound robotic

**Technical Note**: ZipVoice-Distill requires higher guidance due to distillation training. The base ZipVoice model uses guidance_scale=1.0 because it was trained differently.

**Tuning Guidance**:
```python
# Weak prompt influence (more varied output)
guidance_scale = 1.0

# Recommended for ZipVoice-Distill (LuxTTS default)
guidance_scale = 3.0

# Strong prompt cloning (high fidelity)
guidance_scale = 5.0
```

**Sources**: [zipvoice/luxvoice.py:37](), [zipvoice/bin/infer_zipvoice.py:213-216,732-741]()

---

### t_shift (Temporal Shift)

Controls the sampling trajectory by shifting the time parameter `t` to smaller values. Affects the tradeoff between pronunciation accuracy and voice quality.

| Parameter | Type | Default (API) | Default (CLI) | Valid Range |
|-----------|------|---------------|---------------|-------------|
| `t_shift` | `float` | 0.5 | 0.5 | 0.0-1.0 |

**Effect on Output**:
- **t_shift < 0.5**: More pronunciation errors, potentially worse WER (Word Error Rate)
- **t_shift = 0.5**: Balanced (default for most use cases)
- **t_shift = 0.9**: Better quality, but higher risk of pronunciation errors [README.md:81]()
- **t_shift = 1.0**: Maximum quality, highest error risk

**Tuning Guidance**:
```python
# Safe pronunciation (lower WER)
t_shift = 0.3

# Balanced (recommended default)
t_shift = 0.5

# Higher quality (LuxTTS example)
t_shift = 0.9

# Maximum quality (experimental)
t_shift = 1.0
```

**Use Cases**:
- Technical content, names, numbers: Use lower `t_shift` (0.3-0.5)
- Expressive speech, storytelling: Use higher `t_shift` (0.7-0.9)
- Demo/preview: Use medium `t_shift` (0.5)

**Sources**: [README.md:81,103](), [zipvoice/luxvoice.py:37](), [zipvoice/bin/infer_zipvoice.py:240-244]()

---

## Audio Processing Parameters

These parameters control the characteristics of the generated audio and post-processing behavior.

### rms (Root Mean Square Normalization)

Controls the volume/loudness of the generated audio through RMS normalization.

| Parameter | Location | Type | Default | Valid Range |
|-----------|----------|------|---------|-------------|
| `rms` | `encode_prompt()` | `float` | 0.001 (API), 0.1 (CLI) | 0.0-1.0 |
| `target_rms` | CLI only | `float` | 0.1 | 0.0-1.0 |

**Two Different Uses**:

1. **In `encode_prompt()`**: Sets the RMS of the prompt audio [zipvoice/luxvoice.py:30]()
2. **In generation (CLI `target_rms`)**: Sets the RMS of generated audio [zipvoice/bin/infer_zipvoice.py:247-251]()

**Effect on Output**:
- **rms = 0.0**: Disables normalization (preserves original volume)
- **rms = 0.001-0.01**: Quiet output (API default range)
- **rms = 0.1**: Standard loudness (CLI default)
- **rms > 0.5**: May cause clipping/distortion

**Tuning Guidance**:
```python
# LuxTTS API - encode prompt with low RMS
encoded_prompt = lux_tts.encode_prompt(prompt_audio, rms=0.01)

# CLI - generate with standard RMS
--target-rms 0.1
```

**Volume Adjustment Logic**: The system adjusts output volume based on prompt RMS. If `prompt_rms < target_rms`, the generated audio is scaled to match the prompt [zipvoice/bin/infer_zipvoice.py:430-431,599-600]().

**Sources**: [README.md:80,88](), [zipvoice/luxvoice.py:30](), [zipvoice/bin/infer_zipvoice.py:247-251,329,430-431]()

---

### speed (Speech Rate Control)

Controls the speaking rate of the generated audio.

| Parameter | Type | Default | Valid Range |
|-----------|------|---------|-------------|
| `speed` | `float` | 1.0 | 0.5-2.0+ |

**Effect on Output**:
- **speed < 1.0**: Slower speech (e.g., 0.8 = 20% slower)
- **speed = 1.0**: Normal rate
- **speed > 1.0**: Faster speech (e.g., 1.2 = 20% faster)

**Tuning Guidance**:
```python
# Slow narration
speed = 0.7

# Normal speed (default)
speed = 1.0

# Fast reading
speed = 1.3
```

**Technical Note**: Speed adjustment happens during feature prediction, not post-processing. The model generates features with different temporal density based on this parameter [zipvoice/bin/infer_zipvoice.py:398,574]().

**Sources**: [README.md:83](), [zipvoice/luxvoice.py:37](), [zipvoice/bin/infer_zipvoice.py:233-237]()

---

### return_smooth (Smoothing Mode)

Controls whether the vocoder output uses additional smoothing to reduce artifacts.

| Parameter | Type | Default | Valid Range |
|-----------|------|---------|-------------|
| `return_smooth` | `bool` | `False` | `True`/`False` |

**Effect on Output**:
- **return_smooth = False**: Uses 48kHz vocoder, cleaner/sharper output (default)
- **return_smooth = True**: Uses 24kHz vocoder, smoother but less clear [README.md:84]()

**Implementation**: This toggles the `vocos.return_48k` flag [zipvoice/luxvoice.py:42-45]().

**Tuning Guidance**:
```python
# Default: clear 48kHz output
return_smooth = False

# If you hear metallic artifacts, try smoothing
return_smooth = True
```

**Use Cases**:
- Metallic sounds detected: Set `return_smooth = True` [README.md:102]()
- Maximum clarity needed: Keep `return_smooth = False`

**Sources**: [README.md:84,102](), [zipvoice/luxvoice.py:37,42-45]()

---

### feat_scale (Feature Scaling Factor)

Scales the magnitude of acoustic features before and after model processing.

| Parameter | Type | Default | Valid Range |
|-----------|------|---------|-------------|
| `feat_scale` | `float` | 0.1 | 0.01-1.0 |

**Effect on Output**:
- Features are multiplied by `feat_scale` before model input [zipvoice/bin/infer_zipvoice.py:376,525]()
- Features are divided by `feat_scale` after model output [zipvoice/bin/infer_zipvoice.py:405,582]()
- Affects numerical stability during inference

**Tuning Guidance**: This is an advanced parameter. The default value of 0.1 works well for most cases. Only adjust if experiencing numerical instability issues.

**Sources**: [zipvoice/bin/infer_zipvoice.py:226-230,376,405,525,582]()

---

## Prompt Encoding Parameters

### duration (Reference Audio Duration)

Controls how much of the prompt audio is used for voice characteristic extraction.

| Parameter | Type | Default | Valid Range |
|-----------|------|---------|-------------|
| `duration` | `float` (seconds) | 5.0 | 0.5-1000 |
| `ref_duration` (README name) | Same as above | Same | Same |

**Effect on Output**:
- **duration < 3**: May not capture voice characteristics fully [README.md:101]()
- **duration = 5**: Standard duration (LuxTTS default)
- **duration > 10**: Slower inference, possible quality degradation
- **duration = 1000**: Uses entire prompt audio

**Tuning Guidance**:
```python
# Minimum recommended
lux_tts.encode_prompt(prompt_audio, duration=3)

# Standard (default)
lux_tts.encode_prompt(prompt_audio, duration=5)

# Use entire audio (may be slower)
lux_tts.encode_prompt(prompt_audio, duration=1000)
```

**Performance Impact**: Longer durations increase both `encode_prompt()` and `generate_speech()` time because the prompt features are processed in each generation batch.

**Sources**: [README.md:85-86,101](), [zipvoice/luxvoice.py:30]()

---

## Advanced Inference Parameters

These parameters are available in the CLI scripts and control memory usage, processing strategies, and evaluation modes.

### max_duration (Batch Duration Limit)

Controls the maximum combined duration (prompt + generated) processed in a single batch.

| Parameter | Type | Default | Valid Range |
|-----------|------|---------|-------------|
| `max_duration` | `float` (seconds) | 100.0 | 10-500 |

**Effect on Output**:
- Limits memory consumption when generating long audio
- Text is chunked to fit within this duration limit
- Lower values = smaller batches, more sequential processing

**Tuning Guidance**:
```bash
# Low memory system (reduce CUDA OOM risk)
--max-duration 50

# Standard (default)
--max-duration 100

# High memory system
--max-duration 200
```

**Use Cases**:
- CUDA OOM errors: Reduce `max_duration` [zipvoice/bin/infer_zipvoice.py:276-282]()
- Short text generation: Default is sufficient
- Long-form audio: Handled automatically through chunking

**Sources**: [zipvoice/bin/infer_zipvoice.py:276-282,454,548]()

---

### remove_long_sil (Silence Removal)

Controls whether long silences in the middle of generated speech are removed.

| Parameter | Type | Default | Valid Range |
|-----------|------|---------|-------------|
| `remove_long_sil` | `bool` | `False` | `True`/`False` |

**Effect on Output**:
- **False**: Only removes leading/trailing silences (default) [zipvoice/bin/infer_zipvoice.py:620]()
- **True**: Also removes long internal silences

**Implementation**: Uses the `remove_silence()` function with `only_edge` parameter [zipvoice/bin/infer_zipvoice.py:619-621]().

**Tuning Guidance**:
```bash
# Standard (preserve all internal silence)
--remove-long-sil False

# Aggressive cleanup (remove internal silence)
--remove-long-sil True
```

**Use Cases**:
- Conversational speech: Keep `False` to preserve natural pauses
- Reading text: Set `True` to tighten pacing

**Sources**: [zipvoice/bin/infer_zipvoice.py:285-290,455,490,620]()

---

### raw_evaluation (Bypass Preprocessing)

Disables all preprocessing and post-processing optimizations for raw model evaluation.

| Parameter | Type | Default | Valid Range |
|-----------|------|---------|-------------|
| `raw_evaluation` | `bool` | `False` | `True`/`False` |

**When Enabled (True)**:
- No text chunking [zipvoice/bin/infer_zipvoice.py:335-336]()
- No prompt silence removal
- No cross-fade concatenation
- No punctuation addition
- Direct prompt/text feeding to model

**Use Cases**:
- Benchmarking raw model performance
- Research and evaluation
- NOT recommended for production use [zipvoice/bin/infer_zipvoice.py:272-273]()

**Tuning Guidance**: Keep this `False` unless specifically evaluating the model's raw capabilities without any quality improvements.

**Sources**: [zipvoice/bin/infer_zipvoice.py:268-273,659,694-696]()

---

## Model-Specific Parameter Defaults

Different model variants have optimized default parameters. The system automatically selects appropriate defaults based on the model being used.

```mermaid
graph TB
    subgraph "Model Selection"
        MODEL_NAME["model_name parameter"]
    end
    
    subgraph "ZipVoice (Base)"
        ZV_STEPS["num_step = 16"]
        ZV_GUIDE["guidance_scale = 1.0"]
    end
    
    subgraph "ZipVoice-Distill"
        ZVD_STEPS["num_step = 8"]
        ZVD_GUIDE["guidance_scale = 3.0"]
    end
    
    subgraph "LuxTTS API (ZipVoice-Distill)"
        LUX_STEPS["num_steps = 4"]
        LUX_GUIDE["guidance_scale = 3.0"]
        LUX_TSHIFT["t_shift = 0.5"]
        LUX_SPEED["speed = 1.0"]
        LUX_SMOOTH["return_smooth = False"]
    end
    
    MODEL_NAME -->|"zipvoice"| ZV_STEPS
    MODEL_NAME -->|"zipvoice"| ZV_GUIDE
    MODEL_NAME -->|"zipvoice_distill"| ZVD_STEPS
    MODEL_NAME -->|"zipvoice_distill"| ZVD_GUIDE
    MODEL_NAME -->|"LuxTTS API"| LUX_STEPS
    MODEL_NAME -->|"LuxTTS API"| LUX_GUIDE
    MODEL_NAME -->|"LuxTTS API"| LUX_TSHIFT
    MODEL_NAME -->|"LuxTTS API"| LUX_SPEED
    MODEL_NAME -->|"LuxTTS API"| LUX_SMOOTH
```

### Default Parameter Table

| Model | `num_steps` | `guidance_scale` | Notes |
|-------|-------------|------------------|-------|
| ZipVoice | 16 | 1.0 | Maximum quality, slower |
| ZipVoice-Distill | 8 | 3.0 | 2x faster, requires higher guidance |
| LuxTTS API | 4 | 3.0 | 4x faster, optimized for speed |

**Automatic Default Selection**: The CLI scripts automatically apply model-specific defaults if parameters are not explicitly provided [zipvoice/bin/infer_zipvoice.py:732-748]().

**Sources**: [README.md:109](), [zipvoice/luxvoice.py:37](), [zipvoice/bin/infer_zipvoice.py:732-748]()

---

## Parameter Tuning Strategies

### Quality vs Speed Tradeoff

The following table shows recommended parameter combinations for different use cases:

| Use Case | `num_steps` | `guidance_scale` | `t_shift` | Expected RTF (GPU) |
|----------|-------------|------------------|-----------|-------------------|
| Fast Preview | 2 | 3.0 | 0.5 | >300x |
| Production (LuxTTS) | 4 | 3.0 | 0.5 | >150x |
| High Quality | 8 | 3.0 | 0.7 | ~75x |
| Maximum Quality | 16 | 1.0 | 0.9 | ~40x |

RTF = Real-Time Factor (higher is faster)

### Troubleshooting Guide

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| Metallic artifacts | Vocoder aliasing | Set `return_smooth = True` |
| Pronunciation errors | `t_shift` too high | Reduce to 0.3-0.5 |
| Poor voice cloning | Weak guidance | Increase `guidance_scale` to 5.0 |
| Too quiet | Low RMS | Increase `rms` to 0.1 |
| Too loud/distorted | High RMS | Reduce `rms` to 0.01 |
| CUDA OOM | Batch too large | Reduce `max_duration` to 50 |
| Slow inference | Too many steps | Reduce `num_steps` to 4 |
| Robotic output | Guidance too high | Reduce `guidance_scale` to 1.0-2.0 |

**Sources**: [README.md:100-104]()

---

## Parameter Interactions

Some parameters have interdependent effects that should be considered when tuning:

### Speed and Quality Interaction

```mermaid
graph LR
    SPEED["speed parameter"]
    STEPS["num_steps"]
    QUALITY["Output Quality"]
    TIME["Inference Time"]
    
    SPEED -->|"higher speed needs"| STEPS
    STEPS -->|"affects"| QUALITY
    STEPS -->|"affects"| TIME
    SPEED -->|"independent of"| TIME
```

- Higher `speed` values (faster speech) may require more `num_steps` to maintain quality
- `speed` parameter does not affect wall-clock inference time, only speech rate

### Guidance and Step Interaction

- ZipVoice-Distill (8 steps) requires `guidance_scale = 3.0` for optimal results
- ZipVoice (16 steps) requires `guidance_scale = 1.0` for optimal results
- Changing `num_steps` significantly may require retuning `guidance_scale`

### Duration and Memory Interaction

- Longer prompt `duration` increases memory usage in all batches
- May need to reduce `max_duration` when using longer prompts
- Formula: `prompt_duration + generated_duration < max_duration`

**Sources**: [zipvoice/bin/infer_zipvoice.py:537-549,732-748]()

---

## Code Reference Map

The following diagram maps parameters to their implementation locations:

```mermaid
graph TB
    subgraph "LuxTTS API"
        ENCODE["encode_prompt()"]
        GENERATE["generate_speech()"]
    end
    
    subgraph "CLI Scripts"
        PARSER["get_parser()"]
        GEN_SENT["generate_sentence()"]
        GEN_RAW["generate_sentence_raw_evaluation()"]
    end
    
    subgraph "Core Model"
        SAMPLE["model.sample()"]
    end
    
    subgraph "Parameters"
        P_DUR["duration"]
        P_RMS["rms"]
        P_STEPS["num_steps"]
        P_GUIDE["guidance_scale"]
        P_TSHIFT["t_shift"]
        P_SPEED["speed"]
        P_SMOOTH["return_smooth"]
    end
    
    PARSER -->|defines| P_STEPS
    PARSER -->|defines| P_GUIDE
    PARSER -->|defines| P_TSHIFT
    PARSER -->|defines| P_SPEED
    
    ENCODE -->|uses| P_DUR
    ENCODE -->|uses| P_RMS
    
    GENERATE -->|uses| P_STEPS
    GENERATE -->|uses| P_GUIDE
    GENERATE -->|uses| P_TSHIFT
    GENERATE -->|uses| P_SPEED
    GENERATE -->|uses| P_SMOOTH
    
    GEN_SENT -->|passes to| SAMPLE
    GEN_RAW -->|passes to| SAMPLE
    
    SAMPLE -->|receives| P_STEPS
    SAMPLE -->|receives| P_GUIDE
    SAMPLE -->|receives| P_TSHIFT
    SAMPLE -->|receives| P_SPEED
```

### Key Implementation Locations

| Parameter | LuxTTS API | CLI Script | Core Usage |
|-----------|------------|------------|------------|
| `duration` | [zipvoice/luxvoice.py:30]() | N/A | Prompt processing |
| `rms` | [zipvoice/luxvoice.py:30]() | [zipvoice/bin/infer_zipvoice.py:247]() | RMS normalization |
| `num_steps` | [zipvoice/luxvoice.py:37]() | [zipvoice/bin/infer_zipvoice.py:219]() | [zipvoice/bin/infer_zipvoice.py:392,570]() |
| `guidance_scale` | [zipvoice/luxvoice.py:37]() | [zipvoice/bin/infer_zipvoice.py:213]() | [zipvoice/bin/infer_zipvoice.py:391,578]() |
| `t_shift` | [zipvoice/luxvoice.py:37]() | [zipvoice/bin/infer_zipvoice.py:240]() | [zipvoice/bin/infer_zipvoice.py:398,575]() |
| `speed` | [zipvoice/luxvoice.py:37]() | [zipvoice/bin/infer_zipvoice.py:233]() | [zipvoice/bin/infer_zipvoice.py:397,574]() |
| `return_smooth` | [zipvoice/luxvoice.py:37,42-45]() | N/A | Vocoder mode |
| `feat_scale` | N/A | [zipvoice/bin/infer_zipvoice.py:226]() | Feature scaling |
| `max_duration` | N/A | [zipvoice/bin/infer_zipvoice.py:276]() | Batch control |
| `remove_long_sil` | N/A | [zipvoice/bin/infer_zipvoice.py:285]() | Post-processing |

**Sources**: [zipvoice/luxvoice.py:30-52](), [zipvoice/bin/infer_zipvoice.py:108-298,315-641]()

---

## Example Configurations

### High-Quality Narration
```python
from zipvoice.luxvoice import LuxTTS

lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda')

# Use longer prompt for better voice capture
encoded_prompt = lux_tts.encode_prompt(
    prompt_audio='narrator.wav',
    duration=10,
    rms=0.01
)

# High quality settings
final_wav = lux_tts.generate_speech(
    text="Long narration text...",
    encoded_prompt=encoded_prompt,
    num_steps=8,
    guidance_scale=3.0,
    t_shift=0.7,
    speed=0.9,  # Slightly slower for clarity
    return_smooth=False
)
```

### Fast Real-Time Voice Cloning
```python
# Minimize latency
encoded_prompt = lux_tts.encode_prompt(
    prompt_audio='prompt.wav',
    duration=3,  # Minimal prompt
    rms=0.01
)

# Fast generation
final_wav = lux_tts.generate_speech(
    text="Quick response text.",
    encoded_prompt=encoded_prompt,
    num_steps=2,  # Fastest
    guidance_scale=3.0,
    t_shift=0.5,
    speed=1.0,
    return_smooth=False
)
```

### Technical Content (Accuracy Priority)
```python
encoded_prompt = lux_tts.encode_prompt(
    prompt_audio='technical_speaker.wav',
    duration=5,
    rms=0.01
)

# Prioritize pronunciation accuracy
final_wav = lux_tts.generate_speech(
    text="Technical terms and numbers: API v2.3.1",
    encoded_prompt=encoded_prompt,
    num_steps=4,
    guidance_scale=3.0,
    t_shift=0.3,  # Lower for accuracy
    speed=0.95,
    return_smooth=False
)
```

**Sources**: [README.md:70-99](), [zipvoice/luxvoice.py:30-52]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/compute_fbank.py
- zipvoice/bin/prepare_dataset.py
- zipvoice/bin/prepare_tokens.py

</details>



## Purpose and Scope

This document describes the complete data preparation pipeline for training ZipVoice models. The pipeline transforms raw audio files and text transcriptions into training-ready manifests containing tokenized text and acoustic features. This process consists of three sequential stages, each implemented as a standalone script in the `zipvoice/bin/` directory.

For information about the training process that consumes these prepared datasets, see [Training](#5). For details about the LuxTTS inference API, see [LuxTTS API Reference](#3.1).

## Overview

The data preparation pipeline follows a strict three-stage architecture where each stage enriches the dataset manifest with additional information:

```mermaid
flowchart LR
    TSV["Raw TSV Files<br/>(audio paths + text)"]
    PREP["prepare_dataset.py"]
    CUTS1["CutSet<br/>(recordings + supervisions)"]
    TOK["prepare_tokens.py"]
    CUTS2["CutSet<br/>(+ tokens)"]
    FBANK["compute_fbank.py"]
    CUTS3["CutSet<br/>(+ features)"]
    TRAIN["Training Ready"]
    
    TSV --> PREP
    PREP --> CUTS1
    CUTS1 --> TOK
    TOK --> CUTS2
    CUTS2 --> FBANK
    FBANK --> CUTS3
    CUTS3 --> TRAIN
```

**Pipeline Stages:**

| Stage | Script | Input | Output | Purpose |
|-------|--------|-------|--------|---------|
| 1 | `prepare_dataset.py` | TSV files | Lhotse manifests (CutSet) | Convert raw data to structured format |
| 2 | `prepare_tokens.py` | CutSet without tokens | CutSet with tokens | Add text tokenization |
| 3 | `compute_fbank.py` | CutSet with tokens | CutSet with features | Extract acoustic features |

Each stage can be run independently and outputs a compressed JSONL file (`.jsonl.gz`) containing the enriched manifest. The system uses [Lhotse](https://github.com/lhotse-speech/lhotse) for speech data management, which provides efficient lazy loading and parallel processing capabilities.

**Sources:** [zipvoice/bin/prepare_dataset.py:1-275](), [zipvoice/bin/prepare_tokens.py:1-104](), [zipvoice/bin/compute_fbank.py:1-273](), Diagram 3 from high-level overview

---

## Dataset Format and Manifest Generation

### TSV Input Format

The `prepare_dataset.py` script accepts TSV (tab-separated values) files as input. Each line must follow one of two formats:

**Format 1: Full Audio File**
```
{uniq_id}\t{text}\t{wav_path}
```

**Format 2: Audio Segment**
```
{uniq_id}\t{text}\t{wav_path}\t{start_time}\t{end_time}
```

**Field Requirements:**
- `uniq_id`: Unique identifier for the utterance (must be unique across entire dataset)
- `text`: Transcription text corresponding to the audio
- `wav_path`: Path to the audio file (relative or absolute)
- `start_time`: Start time in seconds (float) for audio segments
- `end_time`: End time in seconds (float) for audio segments

The script automatically handles text normalization by replacing underscores with spaces and removing extra whitespace [zipvoice/bin/prepare_dataset.py:153-154]().

### Manifest Generation Process

```mermaid
flowchart TD
    TSV["TSV File"]
    PARSE["Parse TSV<br/>(extract unique recordings)"]
    REC_POOL["ThreadPoolExecutor<br/>(_parse_recording)"]
    REC_SET["RecordingSet<br/>(from_recordings)"]
    SUP_PROC["Process Supervisions<br/>(_parse_supervision)"]
    SUP_SET["SupervisionSet<br/>(from_segments)"]
    FIX["fix_manifests<br/>(validate & repair)"]
    CUTS["CutSet<br/>(from_manifests)"]
    TRIM["trim_to_supervisions<br/>(keep_overlapping=False)"]
    RESAMPLE["resample<br/>(24kHz default)"]
    OUTPUT["Output JSONL.gz"]
    
    TSV --> PARSE
    PARSE --> REC_POOL
    REC_POOL --> REC_SET
    PARSE --> SUP_PROC
    SUP_PROC --> SUP_SET
    REC_SET --> FIX
    SUP_SET --> FIX
    FIX --> CUTS
    CUTS --> TRIM
    TRIM --> RESAMPLE
    RESAMPLE --> OUTPUT
```

**Key Processing Steps:**

1. **Recording Collection** [zipvoice/bin/prepare_dataset.py:193-230]()
   - Extracts unique audio file paths from TSV
   - Uses `ThreadPoolExecutor` with configurable `num_jobs` for parallel processing
   - Calls `_parse_recording()` which creates `Recording` objects using `Recording.from_file()`
   - Recording IDs are generated by replacing `/` and `.` with `_` in the file path

2. **Supervision Generation** [zipvoice/bin/prepare_dataset.py:232-238]()
   - Creates `SupervisionSegment` objects for each transcription
   - Each segment links to its corresponding `Recording` via `recording_id`
   - Handles both full-file and time-segmented transcriptions
   - Validates that segment duration doesn't exceed recording duration

3. **Manifest Validation** [zipvoice/bin/prepare_dataset.py:245-246]()
   - Applies `fix_manifests()` to repair any inconsistencies
   - Runs `validate_recordings_and_supervisions()` to ensure integrity

4. **CutSet Creation** [zipvoice/bin/prepare_dataset.py:248-253]()
   - Combines `RecordingSet` and `SupervisionSet` into a `CutSet`
   - Sorts by recording ID for deterministic ordering
   - Resamples to target sampling rate (default: 24kHz)
   - Trims to supervision boundaries with `trim_to_supervisions(keep_overlapping=False)`

### Usage Example

```bash
python3 -m zipvoice.bin.prepare_dataset \
    --tsv-path data/raw/custom_train.tsv \
    --prefix "custom" \
    --subset "train" \
    --num-jobs 20 \
    --sampling-rate 24000 \
    --output-dir "data/manifests"
```

**Command-Line Arguments:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--tsv-path` | str | Required | Path to input TSV file |
| `--prefix` | str | `"custom"` | Dataset name prefix |
| `--subset` | str | `"train"` | Subset name (e.g., train, dev) |
| `--num-jobs` | int | `20` | Parallel processing workers |
| `--sampling-rate` | int | `24000` | Target audio sampling rate |
| `--output-dir` | str | `"data/manifests"` | Output directory path |

**Output:** `{output_dir}/{prefix}_cuts_{subset}.jsonl.gz`

Example: `data/manifests/custom_cuts_train.jsonl.gz`

**Sources:** [zipvoice/bin/prepare_dataset.py:18-275]()

---

## Tokenization

### Tokenizer Types

The `prepare_tokens.py` script adds text tokenization to existing manifests by calling the `add_tokens()` function [zipvoice/bin/prepare_tokens.py:70](), which supports five different tokenizer types:

```mermaid
graph TD
    CUT_INPUT["CutSet<br/>(without tokens)"]
    ADD_TOK["add_tokens()<br/>(tokenizer parameter)"]
    
    EMILIA["EmiliaTokenizer<br/>(default)"]
    ESPEAK["EspeakTokenizer<br/>(phoneme-based)"]
    DIALOG["DialogTokenizer"]
    LIBRITTS["LibriTTSTokenizer"]
    SIMPLE["SimpleTokenizer<br/>(character-based)"]
    
    CUT_OUTPUT["CutSet<br/>(with tokens)"]
    
    CUT_INPUT --> ADD_TOK
    ADD_TOK --> EMILIA
    ADD_TOK --> ESPEAK
    ADD_TOK --> DIALOG
    ADD_TOK --> LIBRITTS
    ADD_TOK --> SIMPLE
    EMILIA --> CUT_OUTPUT
    ESPEAK --> CUT_OUTPUT
    DIALOG --> CUT_OUTPUT
    LIBRITTS --> CUT_OUTPUT
    SIMPLE --> CUT_OUTPUT
```

**Tokenizer Selection Matrix:**

| Tokenizer | Type | Use Case | Special Features |
|-----------|------|----------|------------------|
| `emilia` | Default | General-purpose TTS | Standard tokenization for ZipVoice models |
| `espeak` | Phoneme-based | Multilingual TTS | Requires `--lang` parameter (e.g., `en-us`) |
| `dialog` | Dialog-specific | Conversational TTS | Optimized for dialog models |
| `libritts` | Dataset-specific | LibriTTS training | Compatible with LibriTTS data |
| `simple` | Character-level | Basic tokenization | Minimal preprocessing |

### Tokenization Process

The tokenization stage enriches each `Cut` object in the manifest with a `tokens` attribute containing the tokenized representation of the text:

```mermaid
flowchart LR
    LOAD["load_manifest<br/>(input_file)"]
    SPLIT["split_parallelize_combine<br/>(num_jobs workers)"]
    ADD["add_tokens<br/>(per cut)"]
    SAVE["to_file<br/>(output_file)"]
    
    LOAD --> SPLIT
    SPLIT --> ADD
    ADD --> SPLIT
    SPLIT --> SAVE
```

The processing uses Lhotse's `split_parallelize_combine()` function [zipvoice/bin/prepare_tokens.py:74-76](), which:
1. Splits the CutSet into chunks
2. Processes each chunk in parallel across `num_jobs` workers
3. Applies `add_tokens()` to each cut
4. Combines results back into a single CutSet

### Usage Example

```bash
python3 -m zipvoice.bin.prepare_tokens \
    --input-file data/manifests/custom_cuts_train.jsonl.gz \
    --output-file data/manifests/custom_cuts_train_tokenized.jsonl.gz \
    --tokenizer emilia \
    --num-jobs 20
```

**For multilingual datasets with espeak:**

```bash
python3 -m zipvoice.bin.prepare_tokens \
    --input-file data/manifests/multilang_cuts_train.jsonl.gz \
    --output-file data/manifests/multilang_cuts_train_tokenized.jsonl.gz \
    --tokenizer espeak \
    --lang en-us \
    --num-jobs 20
```

**Command-Line Arguments:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input-file` | str | Required | Input manifest without tokens |
| `--output-file` | str | Required | Output manifest with tokens |
| `--tokenizer` | str | `"emilia"` | Tokenizer type (emilia/espeak/dialog/libritts/simple) |
| `--lang` | str | `"en-us"` | Language for espeak tokenizer |
| `--num-jobs` | int | `20` | Parallel processing workers |

**Sources:** [zipvoice/bin/prepare_tokens.py:1-104]()

---

## Feature Extraction

### VocosFbank Extractor

The `compute_fbank.py` script extracts acoustic features using the `VocosFbank` feature extractor [zipvoice/bin/compute_fbank.py:154](), which produces filterbank features compatible with the Vocos vocoder used in ZipVoice models.

```mermaid
flowchart TD
    INPUT["CutSet<br/>(with tokens)"]
    LOAD["load_manifest_lazy<br/>(input cuts)"]
    RESAMPLE["resample<br/>(24kHz default)"]
    EXTRACTOR["VocosFbank<br/>(feature extractor)"]
    COMPUTE["compute_and_store_features<br/>or<br/>compute_and_store_features_batch"]
    STORAGE["LilcomChunkyWriter<br/>(compressed storage)"]
    OUTPUT["CutSet<br/>(with features)"]
    
    INPUT --> LOAD
    LOAD --> RESAMPLE
    RESAMPLE --> COMPUTE
    EXTRACTOR --> COMPUTE
    COMPUTE --> STORAGE
    STORAGE --> OUTPUT
```

### Processing Modes

The script supports two processing modes:

**1. Standard Mode** [zipvoice/bin/compute_fbank.py:209-260]()
- Processes entire CutSet at once
- Uses `compute_and_store_features()` with configurable `num_jobs`
- Suitable for smaller datasets

**2. Split Mode** [zipvoice/bin/compute_fbank.py:192-207]()
- Processes pre-split CutSet files individually
- Uses `compute_and_store_features_batch()` with batch processing
- Required for large datasets (e.g., Emilia dataset)
- Enables parallel processing across multiple machines

### Feature Storage

Features are stored using `LilcomChunkyWriter` [zipvoice/bin/compute_fbank.py:185](), which provides:
- **Compression**: Lossless compression for reduced disk usage
- **Chunked storage**: Features stored in separate files, referenced from manifest
- **Lazy loading**: Features loaded on-demand during training
- **Random access**: Efficient feature retrieval without loading entire dataset

**Storage Structure:**
```
data/fbank/
├── {prefix}_cuts_{subset}.jsonl.gz          # Manifest with feature references
└── {prefix}_feats_{subset}/                 # Feature storage directory
    ├── storage/                              # Actual feature data
    │   ├── chunk_000.llc
    │   ├── chunk_001.llc
    │   └── ...
    └── manifest.jsonl.gz                     # Feature manifest
```

### Standard Mode Usage

```bash
python3 -m zipvoice.bin.compute_fbank \
    --source-dir data/manifests \
    --dest-dir data/fbank \
    --dataset custom \
    --subset train \
    --sampling-rate 24000 \
    --type vocos \
    --num-jobs 20
```

**Processing Flow:**
1. Loads manifest from `data/manifests/custom_cuts_train.jsonl.gz`
2. Resamples audio to 24kHz if needed [zipvoice/bin/compute_fbank.py:240]()
3. Creates `VocosFbank()` extractor [zipvoice/bin/compute_fbank.py:242]()
4. Extracts features with 20 parallel workers [zipvoice/bin/compute_fbank.py:252-257]()
5. Saves to `data/fbank/custom_cuts_train.jsonl.gz`

### Split Mode Usage

For large datasets, first split the CutSet into numbered chunks (`custom_cuts_train.00000000.jsonl.gz`, `custom_cuts_train.00000001.jsonl.gz`, etc.), then:

```bash
python3 -m zipvoice.bin.compute_fbank \
    --source-dir data/manifests \
    --dest-dir data/fbank \
    --dataset custom \
    --subset train \
    --sampling-rate 24000 \
    --type vocos \
    --split-cuts true \
    --split-begin 0 \
    --split-end 100 \
    --batch-duration 1000 \
    --num-jobs 20
```

**Split Mode Parameters:**
- `--split-cuts`: Enable split mode
- `--split-begin`: Starting split index (inclusive)
- `--split-end`: Ending split index (exclusive)
- `--batch-duration`: Maximum batch duration in seconds for batch processing [zipvoice/bin/compute_fbank.py:184]()

The script processes each split file using `compute_and_store_features_batch()` [zipvoice/bin/compute_fbank.py:180-187](), which:
- Groups cuts into batches based on total duration
- Processes batches in parallel with 4 workers per batch
- Provides better GPU utilization for feature extraction

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--source-dir` | str | `"data/manifests"` | Input manifest directory |
| `--dest-dir` | str | `"data/fbank"` | Output feature directory |
| `--dataset` | str | Required | Dataset name |
| `--subset` | str | Required | Subset name |
| `--sampling-rate` | int | `24000` | Target sampling rate |
| `--type` | str | `"vocos"` | Feature extractor type |
| `--num-jobs` | int | `20` | Parallel workers |
| `--split-cuts` | bool | `false` | Enable split mode |
| `--split-begin` | int | - | Start index for split mode |
| `--split-end` | int | - | End index for split mode |
| `--batch-duration` | int | `1000` | Batch duration (seconds) for split mode |

### Important Implementation Details

**Thread Safety** [zipvoice/bin/compute_fbank.py:47-52]()
```python
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
```
These settings prevent PyTorch from creating excessive threads, which would slow down parallel processing.

**Audio Duration Tolerance** [zipvoice/bin/compute_fbank.py:54]()
```python
lhotse.set_audio_duration_mismatch_tolerance(0.1)
```
Allows 0.1 second tolerance for audio duration mismatches, useful for datasets like Emilia.

**Sources:** [zipvoice/bin/compute_fbank.py:1-273]()

---

## Complete Pipeline Example

This example demonstrates the full data preparation pipeline for a custom dataset:

### Step 1: Prepare TSV File

Create `data/raw/mydataset_train.tsv`:
```
utt001	Hello world	/path/to/audio1.wav
utt002	This is a test	/path/to/audio2.wav	0.5	3.2
```

### Step 2: Generate Manifests

```bash
python3 -m zipvoice.bin.prepare_dataset \
    --tsv-path data/raw/mydataset_train.tsv \
    --prefix mydataset \
    --subset train \
    --num-jobs 20 \
    --output-dir data/manifests
```

**Output:** `data/manifests/mydataset_cuts_train.jsonl.gz`

### Step 3: Add Tokenization

```bash
python3 -m zipvoice.bin.prepare_tokens \
    --input-file data/manifests/mydataset_cuts_train.jsonl.gz \
    --output-file data/manifests/mydataset_cuts_train.jsonl.gz \
    --tokenizer emilia \
    --num-jobs 20
```

**Output:** Updated `data/manifests/mydataset_cuts_train.jsonl.gz` with tokens

### Step 4: Extract Features

```bash
python3 -m zipvoice.bin.compute_fbank \
    --source-dir data/manifests \
    --dest-dir data/fbank \
    --dataset mydataset \
    --subset train \
    --num-jobs 20
```

**Output:** 
- `data/fbank/mydataset_cuts_train.jsonl.gz` (manifest with feature references)
- `data/fbank/mydataset_feats_train/` (feature storage directory)

### Step 5: Verify Output

The final manifest is now ready for training and should be located at:
```
data/fbank/mydataset_cuts_train.jsonl.gz
```

This manifest can be used directly with `train_zipvoice.py` (see [Training](#5) for details).

**Sources:** [zipvoice/bin/prepare_dataset.py:29-56](), Diagram 3 from high-level overview

---

# Page: Dataset Format and Manifest Generation

# Dataset Format and Manifest Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt
- zipvoice/bin/prepare_dataset.py

</details>



This document explains the first stage of the LuxTTS data preparation pipeline: converting raw audio files and metadata into Lhotse manifest files. This process transforms TSV-formatted dataset descriptions into structured `CutSet` objects that can be processed by subsequent stages.

For tokenization of the prepared manifests, see [4.2](#4.2). For feature extraction, see [4.3](#4.3). For the complete training pipeline overview, see [4](#4).

---

## Purpose and Scope

The manifest generation stage takes raw audio files and their transcriptions and produces Lhotse manifest files that serve as the foundation for all subsequent processing. The `prepare_dataset.py` script performs this conversion, creating three types of Lhotse objects:

- **RecordingSet**: Metadata about audio files (duration, sampling rate, channels)
- **SupervisionSet**: Transcription segments aligned to audio
- **CutSet**: Combined view of recordings and supervisions, ready for processing

This stage handles parallel processing of recordings, validates data integrity, and applies resampling to ensure consistent audio characteristics across the dataset.

**Sources:** [zipvoice/bin/prepare_dataset.py:18-56]()

---

## TSV Input Format

The input to the manifest generation process is a Tab-Separated Values (TSV) file where each line describes one audio segment and its transcription. The script supports two formats depending on whether the text corresponds to the entire audio file or only a segment of it.

### Format 1: Full Audio File

For cases where the transcription corresponds to the entire audio file:

```
{uniq_id}\t{text}\t{wav_path}
```

**Example:**
```
utt_001	Hello world, this is a test.	/path/to/audio/file1.wav
utt_002	Welcome to the speech synthesis system.	/path/to/audio/file2.wav
```

### Format 2: Segmented Audio

For cases where multiple transcriptions correspond to different segments of the same audio file:

```
{uniq_id}\t{text}\t{wav_path}\t{start_time}\t{end_time}
```

**Example:**
```
utt_003	First sentence here.	/path/to/audio/file3.wav	0.0	2.5
utt_004	Second sentence follows.	/path/to/audio/file3.wav	2.5	5.8
```

### Field Requirements

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| `uniq_id` | String | Unique identifier for the segment | Must be unique across entire dataset |
| `text` | String | Transcription text | Underscores converted to spaces; whitespace normalized |
| `wav_path` | String | Path to audio file | Must be a valid file path |
| `start_time` | Float | Segment start time in seconds | Optional; defaults to 0.0 |
| `end_time` | Float | Segment end time in seconds | Optional; defaults to full duration |

The script automatically handles text normalization:
- Underscores (`_`) are converted to spaces (as `_` is reserved as padding symbol)
- Multiple consecutive whitespace characters are collapsed to single spaces
- Leading and trailing whitespace is removed

**Sources:** [zipvoice/bin/prepare_dataset.py:21-26](), [zipvoice/bin/prepare_dataset.py:153-154](), [zipvoice/bin/prepare_dataset.py:196-211]()

---

## Lhotse Manifest Objects

The script converts TSV data into three Lhotse manifest types, which are standard data structures used throughout the Lhotse library for speech processing.

### RecordingSet

A `RecordingSet` contains metadata about audio files without their actual content. Each `Recording` object includes:

- `id`: Derived from the file path (e.g., `/path/to/file.wav` → `_path_to_file_wav`)
- `duration`: Audio duration in seconds
- `sampling_rate`: Audio sampling rate in Hz
- `num_channels`: Number of audio channels
- `sources`: Location and format of the audio file

The script creates recordings lazily by reading metadata from audio files without loading the actual audio data into memory.

```mermaid
graph LR
    WAV["Audio Files<br/>/path/to/*.wav"] --> PARSE["_parse_recording()"]
    PARSE --> REC["Recording Objects"]
    REC --> RECSET["RecordingSet<br/>from_recordings()"]
    
    REC -.contains.-> ID["recording_id"]
    REC -.contains.-> DUR["duration"]
    REC -.contains.-> SR["sampling_rate"]
    REC -.contains.-> CH["channels"]
```

**Sources:** [zipvoice/bin/prepare_dataset.py:121-132](), [zipvoice/bin/prepare_dataset.py:230]()

### SupervisionSet

A `SupervisionSet` contains transcription segments aligned to recordings. Each `SupervisionSegment` includes:

- `id`: The unique identifier from the TSV file
- `recording_id`: Links to the corresponding `Recording`
- `start`: Start time of the segment in seconds
- `duration`: Duration of the segment
- `text`: Normalized transcription text
- `channel`: Audio channel indices

Supervisions can span partial recordings (using start/duration) or entire recordings (when start=0, duration=recording.duration).

```mermaid
graph LR
    TSV["TSV Lines"] --> PARSE["_parse_supervision()"]
    RECDICT["recording_dict"] --> PARSE
    PARSE --> SEG["SupervisionSegment Objects"]
    SEG --> SUPSET["SupervisionSet<br/>from_segments()"]
    
    SEG -.links to.-> RECDICT
    SEG -.contains.-> TXT["text"]
    SEG -.contains.-> START["start"]
    SEG -.contains.-> DUR["duration"]
```

**Sources:** [zipvoice/bin/prepare_dataset.py:135-167](), [zipvoice/bin/prepare_dataset.py:243]()

### CutSet

A `CutSet` is the primary data structure used in training. It combines `RecordingSet` and `SupervisionSet` into a unified view where each `Cut` represents a segment of audio with its associated metadata and supervisions.

The script applies several transformations when creating the `CutSet`:

1. **Manifest combination**: Merges recordings and supervisions
2. **Sorting**: Orders cuts by `recording_id` for efficient batch loading
3. **Resampling**: Converts all audio to target sampling rate (default: 24000 Hz)
4. **Trimming**: Cuts recordings to match supervision boundaries exactly

```mermaid
graph TB
    RECSET["RecordingSet"] --> COMBINE["CutSet.from_manifests()"]
    SUPSET["SupervisionSet"] --> COMBINE
    
    COMBINE --> FIX["fix_manifests()"]
    FIX --> VALIDATE["validate_recordings_and_supervisions()"]
    VALIDATE --> CUTSET["CutSet"]
    
    CUTSET --> SORT["sort_by_recording_id()"]
    SORT --> RESAMPLE["resample(sampling_rate)"]
    RESAMPLE --> TRIM["trim_to_supervisions()"]
    TRIM --> FINAL["Final CutSet<br/>.jsonl.gz"]
```

**Sources:** [zipvoice/bin/prepare_dataset.py:248-253]()

---

## prepare_dataset.py Script

The `prepare_dataset.py` script is the command-line tool that executes the manifest generation pipeline.

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--tsv-path` | str | Required | Path to input TSV file |
| `--prefix` | str | `"custom"` | Dataset prefix for output filename |
| `--subset` | str | `"train"` | Subset name (e.g., "train", "dev", "test") |
| `--num-jobs` | int | `20` | Number of parallel workers for processing |
| `--output-dir` | str | `"data/manifests"` | Directory for output manifest files |
| `--sampling-rate` | int | `24000` | Target sampling rate in Hz |

The output filename follows the pattern: `{prefix}_cuts_{subset}.jsonl.gz`

### Usage Examples

**Training Data:**
```bash
python3 -m zipvoice.bin.prepare_dataset \
    --tsv-path data/raw/custom_train.tsv \
    --prefix "custom" \
    --subset "train" \
    --num-jobs 20 \
    --output-dir "data/manifests"
```

Output: `data/manifests/custom_cuts_train.jsonl.gz`

**Validation Data:**
```bash
python3 -m zipvoice.bin.prepare_dataset \
    --tsv-path data/raw/custom_dev.tsv \
    --prefix "custom" \
    --subset "dev" \
    --num-jobs 1 \
    --output-dir "data/manifests"
```

Output: `data/manifests/custom_cuts_dev.jsonl.gz`

**Multi-Dataset Preparation:**

For training with multiple datasets, prepare each dataset separately with unique prefixes, then combine them in the training configuration:

```bash
# Dataset 1
python3 -m zipvoice.bin.prepare_dataset \
    --tsv-path data/raw/emilia_train.tsv \
    --prefix "emilia" \
    --subset "train" \
    --num-jobs 20 \
    --output-dir "data/manifests"

# Dataset 2
python3 -m zipvoice.bin.prepare_dataset \
    --tsv-path data/raw/libritts_train.tsv \
    --prefix "libritts" \
    --subset "train" \
    --num-jobs 20 \
    --output-dir "data/manifests"
```

**Sources:** [zipvoice/bin/prepare_dataset.py:74-118](), [zipvoice/bin/prepare_dataset.py:29-56]()

---

## Processing Pipeline

The `prepare_dataset.py` script executes a five-step pipeline that transforms TSV data into validated Lhotse manifests.

### Step 1: Parse TSV File

The script reads the entire TSV file and extracts:
- Unique audio file paths (stored in `recordings_path_set`)
- Supervision data tuples: `(uniq_id, text, wav_path, start, end)`

This stage handles both 3-column and 5-column TSV formats, defaulting `start=0` and `end=None` for full-file transcriptions.

### Step 2: Process Recordings (Parallel)

Using `ThreadPoolExecutor`, the script processes audio files in parallel:

1. Submits `_parse_recording()` tasks for each unique audio file path
2. Each task calls `Recording.from_file()` to extract audio metadata
3. Results are collected into `recording_dict` indexed by `recording_id`
4. Creates `RecordingSet.from_recordings()` from the collected recordings

The parallel processing significantly speeds up metadata extraction for large datasets.

### Step 3: Process Supervisions (Sequential)

For each supervision tuple from the TSV:

1. Calls `_parse_supervision()` to create a `SupervisionSegment`
2. Looks up the corresponding `Recording` from `recording_dict`
3. Validates that segment duration ≤ recording duration
4. Normalizes text (underscore replacement, whitespace cleanup)
5. Collects valid segments, skipping any that fail validation

### Step 4: Validate and Fix Manifests

The script applies Lhotse's validation and repair utilities:

1. **`fix_manifests()`**: Repairs common issues like overlapping supervisions or mismatched IDs
2. **`validate_recordings_and_supervisions()`**: Ensures all supervisions link to valid recordings
3. Creates the initial `CutSet` by combining recordings and supervisions

### Step 5: Transform and Save CutSet

Final transformations prepare the data for training:

1. **Sort**: `sort_by_recording_id()` orders cuts for efficient data loading
2. **Resample**: `resample(sampling_rate)` converts all audio to target sampling rate
3. **Trim**: `trim_to_supervisions(keep_overlapping=False)` cuts recordings to exact supervision boundaries
4. **Save**: Writes compressed JSONL format (`.jsonl.gz`) to disk

```mermaid
flowchart TD
    TSV["TSV File<br/>uniq_id|text|wav_path|start|end"] --> READ["Read and Parse<br/>Step 1"]
    
    READ --> PATHS["Unique Audio Paths<br/>recordings_path_set"]
    READ --> SUPS["Supervision Tuples<br/>supervision_list"]
    
    PATHS --> POOL["ThreadPoolExecutor<br/>num_jobs workers<br/>Step 2"]
    POOL --> PARSE_REC["_parse_recording()<br/>for each path"]
    PARSE_REC --> REC_DICT["recording_dict<br/>{recording_id: Recording}"]
    REC_DICT --> REC_SET["RecordingSet"]
    
    SUPS --> PARSE_SUP["_parse_supervision()<br/>Step 3"]
    REC_DICT --> PARSE_SUP
    PARSE_SUP --> SUP_LIST["List[SupervisionSegment]"]
    SUP_LIST --> SUP_SET["SupervisionSet"]
    
    REC_SET --> FIX["fix_manifests()<br/>Step 4"]
    SUP_SET --> FIX
    FIX --> VAL["validate_recordings_and_supervisions()"]
    VAL --> CUT["CutSet.from_manifests()"]
    
    CUT --> SORT["sort_by_recording_id()<br/>Step 5"]
    SORT --> RESAMP["resample(24000)"]
    RESAMP --> TRIM["trim_to_supervisions()"]
    TRIM --> OUT["Output File<br/>{prefix}_cuts_{subset}.jsonl.gz"]
```

**Code Mapping:**

| Step | Function/Method | File Location |
|------|----------------|---------------|
| Parse TSV | Main loop | [zipvoice/bin/prepare_dataset.py:196-211]() |
| Process Recordings | `_parse_recording()` | [zipvoice/bin/prepare_dataset.py:121-132]() |
| Process Supervisions | `_parse_supervision()` | [zipvoice/bin/prepare_dataset.py:135-167]() |
| Validate | `fix_manifests()`, `validate_recordings_and_supervisions()` | [zipvoice/bin/prepare_dataset.py:245-246]() |
| Transform | `sort_by_recording_id()`, `resample()`, `trim_to_supervisions()` | [zipvoice/bin/prepare_dataset.py:251-253]() |

**Sources:** [zipvoice/bin/prepare_dataset.py:169-259]()

---

## Output Format

The script produces a single compressed JSONL (JSON Lines) file with `.jsonl.gz` extension. Each line is a JSON object representing one `Cut` from the `CutSet`.

### File Naming Convention

```
{output_dir}/{prefix}_cuts_{subset}.jsonl.gz
```

Examples:
- `data/manifests/custom_cuts_train.jsonl.gz`
- `data/manifests/emilia_cuts_dev.jsonl.gz`
- `data/manifests/libritts_cuts_test.jsonl.gz`

### CutSet Properties

The output `CutSet` has the following characteristics:

| Property | Value | Purpose |
|----------|-------|---------|
| Format | JSONL compressed with gzip | Space-efficient storage |
| Sampling Rate | 24000 Hz (configurable) | Consistent audio format |
| Sorting | By `recording_id` | Efficient batch loading |
| Trimming | Exact supervision boundaries | No extra audio before/after text |

### Example Cut Object Structure

Each line in the JSONL file contains a cut with this structure:

```json
{
  "id": "utt_001",
  "start": 0.0,
  "duration": 3.45,
  "channel": 0,
  "supervisions": [
    {
      "id": "utt_001",
      "recording_id": "_path_to_audio_file_wav",
      "start": 0.0,
      "duration": 3.45,
      "text": "Hello world, this is a test.",
      "language": null,
      "speaker": null
    }
  ],
  "recording": {
    "id": "_path_to_audio_file_wav",
    "sources": [
      {
        "type": "file",
        "channels": [0],
        "source": "/path/to/audio/file.wav"
      }
    ],
    "sampling_rate": 24000,
    "num_samples": 82800,
    "duration": 3.45,
    "channel_ids": [0]
  }
}
```

### Using the Output

The generated manifest files are consumed by subsequent pipeline stages:

1. **Tokenization** ([4.2](#4.2)): `prepare_tokens.py` adds token IDs to each cut's supervision
2. **Feature Extraction** ([4.3](#4.3)): `compute_fbank.py` extracts acoustic features
3. **Training** ([5](#5)): `train_zipvoice.py` loads cuts via `TtsDataModule`

The script automatically skips regeneration if the output file already exists, logging: `"{file_name} exists, skipping."`

**Sources:** [zipvoice/bin/prepare_dataset.py:188-191](), [zipvoice/bin/prepare_dataset.py:255-257]()

---

## Dependencies

The manifest generation process relies on the following libraries:

| Library | Purpose | Import Statement |
|---------|---------|------------------|
| **lhotse** | Core manifest data structures | `from lhotse import CutSet, RecordingSet, SupervisionSet` |
| **lhotse.audio** | Audio file reading | `from lhotse.audio import Recording` |
| **lhotse.supervision** | Transcription segments | `from lhotse.supervision import SupervisionSegment` |
| **lhotse.qa** | Manifest validation | `from lhotse.qa import fix_manifests` |
| **concurrent.futures** | Parallel processing | `from concurrent.futures import ThreadPoolExecutor` |

The Lhotse library is specified in the project requirements and provides all manifest handling functionality.

**Sources:** [zipvoice/bin/prepare_dataset.py:66-71](), [requirements.txt:6]()

---

## Error Handling

The script includes robust error handling at multiple stages:

### Recording Processing Errors

When processing audio files fails (e.g., corrupted file, unsupported format):

```python
try:
    recording, recording_id = future.result()
    recording_dict[recording_id] = recording
except Exception as e:
    logging.warning(f"Error processing recording {recording_id} with error: {e}")
```

Invalid recordings are skipped, allowing the pipeline to continue with valid data.

### Supervision Processing Errors

When supervision validation fails (e.g., duration exceeds recording length):

```python
try:
    # Validation logic
    assert duration <= recording.duration, f"Duration {duration} is greater than recording duration {recording.duration}"
    return SupervisionSegment(...)
except Exception as e:
    logging.warning(f"Error processing line: {e}")
    return None
```

Invalid supervisions return `None` and are filtered out before creating the `SupervisionSet`.

### File Format Errors

If a TSV line has incorrect number of columns:

```python
if len(items) == 3:
    # Handle full-audio format
elif len(items) == 5:
    # Handle segmented format
else:
    raise ValueError(f"Invalid line format: {line}, requires to be 3 columns or 5 columns")
```

The script terminates immediately on format errors to prevent corrupted data propagation.

**Sources:** [zipvoice/bin/prepare_dataset.py:221-228](), [zipvoice/bin/prepare_dataset.py:164-166](), [zipvoice/bin/prepare_dataset.py:206-209]()

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/prepare_tokens.py

</details>



## Purpose and Scope

This document details the tokenization process in the LuxTTS/ZipVoice training pipeline. Tokenization converts raw text transcriptions into numerical token sequences that can be processed by neural network models. This step occurs after manifest generation ([4.1](#4.1)) and before feature extraction ([4.3](#4.3)) in the data preparation pipeline.

The tokenization process is performed by the `prepare_tokens.py` script, which enriches Lhotse `CutSet` manifests with token information. For information about the overall training process, see [Training](#5).

---

## Tokenization Overview

Tokenization transforms text into sequences of integer tokens that represent phonemes, characters, or other linguistic units. In LuxTTS/ZipVoice, this process:

1. Loads a Lhotse `CutSet` manifest containing audio recordings and text supervisions
2. Applies a tokenizer to convert text to token sequences
3. Stores token information in the manifest's custom fields
4. Saves the enriched `CutSet` for downstream processing

The system supports five different tokenizers, each designed for specific use cases:

| Tokenizer | Type | Primary Use Case |
|-----------|------|------------------|
| `emilia` | Phoneme-based | High-quality multi-language TTS (default) |
| `libritts` | Phoneme-based | LibriTTS dataset compatibility |
| `espeak` | Phoneme-based | Multi-language support via espeak-ng |
| `dialog` | Character-based | Dialog and conversation modeling |
| `simple` | Character-based | Minimal preprocessing for experimentation |

**Sources:** [zipvoice/bin/prepare_tokens.py:1-104]()

---

## Tokenization Process

The tokenization process is orchestrated by the `prepare_tokens()` function, which processes manifests in parallel for efficiency.

### Process Flow

```mermaid
flowchart TD
    INPUT["Input CutSet Manifest<br/>(no tokens)"]
    LOAD["load_manifest()<br/>Load from disk"]
    PARTIAL["partial(add_tokens)<br/>Configure tokenizer"]
    PARALLEL["split_parallelize_combine()<br/>Parallel processing"]
    ADD["add_tokens()<br/>Tokenize each cut"]
    SAVE["to_file()<br/>Save enriched manifest"]
    OUTPUT["Output CutSet Manifest<br/>(with tokens)"]
    
    INPUT --> LOAD
    LOAD --> PARTIAL
    PARTIAL --> PARALLEL
    PARALLEL --> ADD
    ADD --> PARALLEL
    PARALLEL --> SAVE
    SAVE --> OUTPUT
    
    subgraph "Tokenizer Options"
        TOK1["emilia (default)"]
        TOK2["libritts"]
        TOK3["espeak"]
        TOK4["dialog"]
        TOK5["simple"]
    end
    
    PARTIAL -.selects.-> TOK1
    PARTIAL -.selects.-> TOK2
    PARTIAL -.selects.-> TOK3
    PARTIAL -.selects.-> TOK4
    PARTIAL -.selects.-> TOK5
```

**Sources:** [zipvoice/bin/prepare_tokens.py:56-80]()

### Data Transformation

Each cut in the manifest is enriched with tokenization information:

```mermaid
flowchart LR
    subgraph "Input Cut"
        I_ID["id: 'recording-001'"]
        I_AUDIO["audio: Recording"]
        I_TEXT["text: 'Hello world'"]
        I_SUPER["supervisions: [...]"]
    end
    
    subgraph "add_tokens()"
        TOKENIZE["Tokenize text<br/>using selected tokenizer"]
    end
    
    subgraph "Output Cut"
        O_ID["id: 'recording-001'"]
        O_AUDIO["audio: Recording"]
        O_TEXT["text: 'Hello world'"]
        O_SUPER["supervisions: [...]"]
        O_TOKENS["custom['tokens']: [12, 45, ...]"]
        O_TOKLEN["custom['tokens_len']: 10"]
    end
    
    I_ID --> TOKENIZE
    I_AUDIO --> TOKENIZE
    I_TEXT --> TOKENIZE
    I_SUPER --> TOKENIZE
    
    TOKENIZE --> O_ID
    TOKENIZE --> O_AUDIO
    TOKENIZE --> O_TEXT
    TOKENIZE --> O_SUPER
    TOKENIZE --> O_TOKENS
    TOKENIZE --> O_TOKLEN
```

The `add_tokens()` function adds two custom fields to each cut:
- `tokens`: List of integer token IDs representing the text
- `tokens_len`: Length of the token sequence

**Sources:** [zipvoice/bin/prepare_tokens.py:70-76]()

---

## Supported Tokenizers

The system provides five tokenizer implementations, selected via the `--tokenizer` command-line argument.

### Emilia Tokenizer (`emilia`)

The **default tokenizer**, optimized for the Emilia dataset and high-quality multi-language TTS.

- **Type:** Phoneme-based
- **Use Case:** General-purpose TTS, multi-language support
- **Advantages:** Balanced between accuracy and coverage
- **Default Selection:** Used when no tokenizer is specified

```bash
python -m zipvoice.bin.prepare_tokens \
    --tokenizer emilia \
    --input-file manifests/cuts_raw.jsonl.gz \
    --output-file manifests/cuts_tokens.jsonl.gz
```

### LibriTTS Tokenizer (`libritts`)

Specialized tokenizer for compatibility with the LibriTTS dataset format and conventions.

- **Type:** Phoneme-based
- **Use Case:** Training on LibriTTS or similar English audiobook datasets
- **Advantages:** Designed for LibriTTS phoneme conventions
- **When to Use:** When your data follows LibriTTS preprocessing standards

```bash
python -m zipvoice.bin.prepare_tokens \
    --tokenizer libritts \
    --input-file manifests/cuts_raw.jsonl.gz \
    --output-file manifests/cuts_tokens.jsonl.gz
```

### Espeak Tokenizer (`espeak`)

Multi-language phoneme tokenizer using the `espeak-ng` backend.

- **Type:** Phoneme-based via espeak-ng
- **Use Case:** Multi-language TTS with extensive language coverage
- **Advantages:** Supports 100+ languages
- **Configuration:** Requires `--lang` parameter (e.g., `en-us`, `fr-fr`, `de`)
- **Language Reference:** [espeak-ng languages](https://github.com/rhasspy/espeak-ng/blob/master/docs/languages.md)

```bash
python -m zipvoice.bin.prepare_tokens \
    --tokenizer espeak \
    --lang en-us \
    --input-file manifests/cuts_raw.jsonl.gz \
    --output-file manifests/cuts_tokens.jsonl.gz
```

### Dialog Tokenizer (`dialog`)

Character-based tokenizer optimized for dialog and conversational TTS.

- **Type:** Character-based
- **Use Case:** Multi-speaker conversations, dialog modeling
- **Advantages:** Preserves character-level information for natural conversation flow
- **When to Use:** Training ZipVoice-Dialog models

```bash
python -m zipvoice.bin.prepare_tokens \
    --tokenizer dialog \
    --input-file manifests/cuts_raw.jsonl.gz \
    --output-file manifests/cuts_tokens.jsonl.gz
```

### Simple Tokenizer (`simple`)

Minimal character-based tokenizer for experimentation and debugging.

- **Type:** Character-based
- **Use Case:** Rapid prototyping, debugging, minimal preprocessing
- **Advantages:** Fast, simple, no dependencies
- **When to Use:** Testing pipeline without complex tokenization

```bash
python -m zipvoice.bin.prepare_tokens \
    --tokenizer simple \
    --input-file manifests/cuts_raw.jsonl.gz \
    --output-file manifests/cuts_tokens.jsonl.gz
```

**Sources:** [zipvoice/bin/prepare_tokens.py:38-43](), [zipvoice/bin/prepare_tokens.py:46-51]()

---

## Command-Line Interface

The `prepare_tokens.py` script provides the following interface:

### Required Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--input-file` | `str` | Path to input manifest without tokens (typically from [prepare_dataset.py](#4.1)) |
| `--output-file` | `str` | Path to output manifest with tokens |

### Optional Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--tokenizer` | `str` | `emilia` | Tokenizer type: `emilia`, `espeak`, `dialog`, `libritts`, `simple` |
| `--lang` | `str` | `en-us` | Language identifier for `espeak` tokenizer |
| `--num-jobs` | `int` | `20` | Number of parallel jobs for processing |

### Usage Example

```bash
python -m zipvoice.bin.prepare_tokens \
    --input-file data/manifests/emilia_cuts_train.jsonl.gz \
    --output-file data/manifests/emilia_cuts_train_tokens.jsonl.gz \
    --tokenizer emilia \
    --num-jobs 32
```

### Parallel Processing

The script uses Lhotse's `split_parallelize_combine()` function to process cuts in parallel:

```mermaid
flowchart TD
    MANIFEST["Full CutSet<br/>(10,000 cuts)"]
    SPLIT["Split into chunks<br/>(num_jobs chunks)"]
    
    subgraph "Parallel Processing"
        W1["Worker 1<br/>Process chunk 1"]
        W2["Worker 2<br/>Process chunk 2"]
        W3["Worker 3<br/>Process chunk 3"]
        WN["Worker N<br/>Process chunk N"]
    end
    
    COMBINE["Combine results<br/>into single CutSet"]
    OUTPUT["Output Manifest<br/>(10,000 cuts with tokens)"]
    
    MANIFEST --> SPLIT
    SPLIT --> W1
    SPLIT --> W2
    SPLIT --> W3
    SPLIT --> WN
    
    W1 --> COMBINE
    W2 --> COMBINE
    W3 --> COMBINE
    WN --> COMBINE
    
    COMBINE --> OUTPUT
```

The `--num-jobs` parameter controls parallelism. Higher values increase throughput but require more memory.

**Sources:** [zipvoice/bin/prepare_tokens.py:15-53](), [zipvoice/bin/prepare_tokens.py:74-76]()

---

## Implementation Details

### Function: `prepare_tokens()`

The main orchestration function:

```
prepare_tokens(
    input_file: Path,
    output_file: Path,
    num_jobs: int,
    tokenizer: str,
    lang: str = "en-us"
)
```

**Parameters:**
- `input_file`: Path to input Lhotse manifest
- `output_file`: Path to output manifest (skips if exists)
- `num_jobs`: Number of parallel workers
- `tokenizer`: Tokenizer type string
- `lang`: Language identifier for espeak tokenizer

**Process:**
1. Check if output file exists (skips if present)
2. Load input manifest using `load_manifest()`
3. Create partial function binding tokenizer parameters
4. Apply `add_tokens()` in parallel across cuts
5. Save enriched manifest to output file

**Sources:** [zipvoice/bin/prepare_tokens.py:56-80]()

### Function: `add_tokens()`

Core tokenization function (imported from `zipvoice.tokenizer.tokenizer`):

```
add_tokens(cut: Cut, tokenizer: str, lang: str) -> Cut
```

This function:
- Receives a Lhotse `Cut` object
- Applies the selected tokenizer to the text
- Returns the cut enriched with `tokens` and `tokens_len` custom fields

**Sources:** [zipvoice/bin/prepare_tokens.py:12](), [zipvoice/bin/prepare_tokens.py:70]()

### Manifest Structure

The tokenization process transforms manifest entries as follows:

**Before tokenization:**
```json
{
  "id": "recording-001",
  "start": 0.0,
  "duration": 3.5,
  "channel": 0,
  "recording": {...},
  "supervisions": [
    {
      "id": "sup-001",
      "text": "Hello world",
      "start": 0.0,
      "duration": 3.5
    }
  ]
}
```

**After tokenization:**
```json
{
  "id": "recording-001",
  "start": 0.0,
  "duration": 3.5,
  "channel": 0,
  "recording": {...},
  "supervisions": [
    {
      "id": "sup-001",
      "text": "Hello world",
      "start": 0.0,
      "duration": 3.5
    }
  ],
  "custom": {
    "tokens": [12, 45, 67, 89, 23, 56, 78, 90, 34, 67],
    "tokens_len": 10
  }
}
```

**Sources:** [zipvoice/bin/prepare_tokens.py:68-76]()

---

## Integration with Training Pipeline

Tokenization is the second step in the three-stage data preparation pipeline:

```mermaid
flowchart LR
    subgraph "Stage 1: Manifest Generation"
        RAW["Raw Data<br/>Audio + TSV"]
        PREP["prepare_dataset.py"]
        CUTS1["CutSet<br/>(no tokens)"]
    end
    
    subgraph "Stage 2: Tokenization"
        CUTS2["CutSet<br/>(no tokens)"]
        TOK["prepare_tokens.py"]
        CUTS3["CutSet<br/>(with tokens)"]
    end
    
    subgraph "Stage 3: Feature Extraction"
        CUTS4["CutSet<br/>(with tokens)"]
        FEAT["compute_fbank.py"]
        CUTS5["CutSet<br/>(with tokens + features)"]
    end
    
    subgraph "Stage 4: Training"
        TRAIN["train_zipvoice.py"]
        MODEL["ZipVoice Model"]
    end
    
    RAW --> PREP
    PREP --> CUTS1
    CUTS1 --> CUTS2
    CUTS2 --> TOK
    TOK --> CUTS3
    CUTS3 --> CUTS4
    CUTS4 --> FEAT
    FEAT --> CUTS5
    CUTS5 --> TRAIN
    TRAIN --> MODEL
```

**Dependencies:**
- **Input:** Requires manifest from [prepare_dataset.py](#4.1)
- **Output:** Produces manifest for [compute_fbank.py](#4.3)
- **Used By:** Training process ([train_zipvoice.py](#5))

**Sources:** [zipvoice/bin/prepare_tokens.py:1-104]()

---

## Output Files

The tokenization process generates compressed JSONL manifest files:

| File Type | Extension | Description |
|-----------|-----------|-------------|
| Input | `.jsonl.gz` | Compressed Lhotse CutSet without tokens |
| Output | `.jsonl.gz` | Compressed Lhotse CutSet with tokens |

**Typical File Sizes:**
- Token information adds ~1-5% to manifest size
- Compression remains effective due to integer token representation

**File Locations:**
Tokenized manifests are typically stored in:
- `data/manifests/*_tokens.jsonl.gz`
- `data/fbank/*_cuts.jsonl.gz` (after feature extraction)

**Sources:** [zipvoice/bin/prepare_tokens.py:64-79]()

---

## Best Practices

### Tokenizer Selection

| Dataset Type | Recommended Tokenizer | Rationale |
|--------------|----------------------|-----------|
| General English TTS | `emilia` | Balanced quality and coverage |
| LibriTTS dataset | `libritts` | Dataset-specific conventions |
| Multi-language | `espeak` | Extensive language support |
| Dialog/Conversation | `dialog` | Character-level for naturalness |
| Rapid prototyping | `simple` | Fast, minimal dependencies |

### Performance Optimization

1. **Parallel Processing:** Increase `--num-jobs` based on available CPU cores
   - Recommended: `num_jobs = CPU_cores - 2`
   - Memory usage scales linearly with `num_jobs`

2. **Incremental Processing:** Script skips existing output files
   - Safe to re-run without overwriting completed work
   - Useful for processing multiple datasets in sequence

3. **Language Specification:** For `espeak` tokenizer, always specify correct language
   - Incorrect language produces poor phoneme quality
   - Refer to [espeak-ng documentation](https://github.com/rhasspy/espeak-ng/blob/master/docs/languages.md)

### Error Handling

The script includes basic error handling:
- Checks if output file exists before processing
- Logs progress at each stage
- Creates output directories automatically

**Sources:** [zipvoice/bin/prepare_tokens.py:56-104]()

---

## Next Steps

After tokenization, proceed to:
- **[Feature Extraction (4.3)](#4.3):** Extract acoustic features using `compute_fbank.py`
- **[Training (5)](#5):** Use tokenized manifests for model training

For troubleshooting tokenization issues, refer to:
- **[Dataset Format (4.1)](#4.1):** Ensure input manifests are correctly formatted
- **[Training Configuration (5.1)](#5.1):** Verify tokenizer compatibility with model configuration

**Sources:** [zipvoice/bin/prepare_tokens.py:1-104]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt
- zipvoice/bin/compute_fbank.py

</details>



## Purpose and Scope

This page documents the acoustic feature extraction process in the LuxTTS/ZipVoice training pipeline. Feature extraction converts tokenized audio cuts into acoustic feature representations suitable for training flow matching models. This step follows tokenization ([4.2](#4.2)) and precedes the actual training process ([5](#5)).

The feature extraction process uses the `compute_fbank.py` script and the `VocosFbank` extractor to generate acoustic features compatible with the Vocos vocoder architecture.

**Sources:** [zipvoice/bin/compute_fbank.py:1-273]()

---

## Overview

Feature extraction is the third stage in the data preparation pipeline. It takes tokenized `CutSet` manifests as input and enriches them with acoustic features extracted from the audio waveforms. These features are used by the ZipVoice flow matching model during training to learn the relationship between text and speech.

The system uses a custom `VocosFbank` extractor that produces features compatible with the Vocos vocoder, ensuring consistency between training and inference. All audio is resampled to a target sampling rate (default 24kHz) before feature extraction.

**Key characteristics:**
- **Lazy loading**: Processes large datasets without loading everything into memory
- **Parallel processing**: Supports multi-process execution via `num_jobs` parameter
- **Compressed storage**: Features are stored using Lhotse's `LilcomChunkyWriter` for efficient disk usage
- **Batch processing**: Processes audio in configurable batch durations to optimize memory usage

**Sources:** [zipvoice/bin/compute_fbank.py:18-32](), [zipvoice/bin/compute_fbank.py:209-260]()

---

## Pipeline Integration

The following diagram shows how feature extraction fits into the complete data preparation pipeline:

```mermaid
flowchart LR
    subgraph "Input"
        TOK["Tokenized CutSet<br/>dataset_cuts_subset.jsonl.gz<br/>(with tokens)"]
    end
    
    subgraph "Feature Extraction"
        SCRIPT["compute_fbank.py"]
        RESAMPLE["Audio Resampling<br/>→ 24kHz"]
        EXTRACTOR["VocosFbank"]
        STORAGE["LilcomChunkyWriter"]
    end
    
    subgraph "Output"
        FEAT["Feature CutSet<br/>dataset_cuts_subset.jsonl.gz<br/>(with features)"]
        FEAT_FILES["Feature Storage<br/>dataset_feats_subset/*.llc"]
    end
    
    subgraph "Next Stage"
        TRAIN["TtsDataModule<br/>train_zipvoice.py"]
    end
    
    TOK --> SCRIPT
    SCRIPT --> RESAMPLE
    RESAMPLE --> EXTRACTOR
    EXTRACTOR --> STORAGE
    STORAGE --> FEAT
    STORAGE --> FEAT_FILES
    FEAT --> TRAIN
    FEAT_FILES --> TRAIN
```

**Sources:** [zipvoice/bin/compute_fbank.py:209-260]()

---

## VocosFbank Extractor

The `VocosFbank` extractor is the core component that converts audio waveforms into acoustic features. It is specifically designed to produce features compatible with the Vocos vocoder architecture used in ZipVoice.

### Extractor Initialization

The extractor is instantiated as follows:

```python
from zipvoice.utils.feature import VocosFbank

extractor = VocosFbank()
```

The `VocosFbank` class is imported from `zipvoice.utils.feature` and configured to extract features that match the vocoder's expected input format. While the implementation details are in a separate module, the extractor integrates seamlessly with Lhotse's feature extraction pipeline.

### Feature Type

The system exclusively uses the "vocos" feature type. This is specified via the `--type` parameter:

```bash
--type vocos  # default and only supported type
```

If an unsupported type is specified, the script raises a `NotImplementedError`.

**Sources:** [zipvoice/bin/compute_fbank.py:153-156](), [zipvoice/bin/compute_fbank.py:241-244]()

---

## Feature Extraction Script

The `compute_fbank.py` script is the primary tool for feature extraction. It processes tokenized manifest files and adds acoustic features to the cuts.

### Command-Line Interface

The script is invoked via Python's module syntax:

```bash
python3 -m zipvoice.bin.compute_fbank \
  --source-dir data/manifests \
  --dest-dir data/fbank \
  --dataset libritts \
  --subset dev-other \
  --sampling-rate 24000 \
  --num-jobs 20
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--source-dir` | str | `data/manifests` | Directory containing tokenized manifest files |
| `--dest-dir` | str | `data/fbank` | Output directory for feature-enriched manifests |
| `--dataset` | str | (required) | Dataset name (e.g., `libritts`, `emilia`) |
| `--subset` | str | (required) | Subset identifier (e.g., `dev-other`, `train`) |
| `--sampling-rate` | int | `24000` | Target sampling rate for audio resampling |
| `--type` | str | `vocos` | Feature extractor type (only `vocos` supported) |
| `--num-jobs` | int | `20` | Number of parallel extraction workers |
| `--batch-duration` | int | `1000` | Batch duration in seconds for batch processing |
| `--split-cuts` | bool | `False` | Enable split processing mode |
| `--split-begin` | int | - | Start index for split processing |
| `--split-end` | int | - | End index for split processing |

**Sources:** [zipvoice/bin/compute_fbank.py:57-133](), [zipvoice/bin/compute_fbank.py:18-32]()

---

## Processing Modes

The script supports two processing modes depending on dataset size and organization.

### Standard Processing Mode

Standard mode processes a complete dataset in one pass, loading manifest files either as a single `CutSet` or from separate `RecordingSet` and `SupervisionSet` files.

**Input files (alternative 1):**
- `{dataset}_cuts_{subset}.jsonl.gz`

**Input files (alternative 2):**
- `{dataset}_recordings_{subset}.jsonl.gz`
- `{dataset}_supervisions_{subset}.jsonl.gz`

**Processing logic:**

```mermaid
flowchart TD
    START["Load Input Manifests"]
    CHECK["CutSet file exists?"]
    LOAD_CUTS["Load CutSet directly"]
    LOAD_REC["Load RecordingSet"]
    LOAD_SUP["Load SupervisionSet"]
    CREATE["Create CutSet from<br/>recordings + supervisions"]
    RESAMPLE["Resample to target rate"]
    EXTRACT["Compute features<br/>(parallel, num_jobs workers)"]
    SAVE["Save feature CutSet"]
    
    START --> CHECK
    CHECK -->|Yes| LOAD_CUTS
    CHECK -->|No| LOAD_REC
    LOAD_REC --> LOAD_SUP
    LOAD_SUP --> CREATE
    LOAD_CUTS --> RESAMPLE
    CREATE --> RESAMPLE
    RESAMPLE --> EXTRACT
    EXTRACT --> SAVE
```

The standard mode uses Lhotse's `compute_and_store_features()` method, which parallelizes extraction across `num_jobs` worker processes.

**Sources:** [zipvoice/bin/compute_fbank.py:209-260]()

### Split Processing Mode

Split processing mode is designed for very large datasets that have been pre-split into multiple files. It processes each split independently, enabling better parallelization and fault tolerance.

**Enabled with:**
```bash
--split-cuts True \
--split-begin 0 \
--split-end 100
```

**Input files:**
- `{dataset}_cuts_{subset}.{idx:08d}.jsonl.gz` (e.g., `emilia_cuts_train.00000000.jsonl.gz`)

**Processing behavior:**

The script processes splits from `split-begin` to `split-end` (exclusive) using a process pool. Each split is processed independently by the `compute_fbank_split_single()` function.

```mermaid
flowchart TD
    START["Parse split range<br/>(begin, end)"]
    POOL["Create ProcessPoolExecutor<br/>(max_workers=num_jobs)"]
    SUBMIT["Submit tasks for each split<br/>(begin to end-1)"]
    
    subgraph "Per-Split Processing"
        LOAD["Load split CutSet<br/>dataset_cuts_subset.{idx}.jsonl.gz"]
        RESAMPLE_S["Resample to target rate"]
        BATCH["Compute features in batches<br/>(batch_duration seconds)"]
        SAVE_S["Save to<br/>dataset_cuts_subset.{idx}.jsonl.gz"]
    end
    
    WAIT["Wait for all tasks to complete"]
    
    START --> POOL
    POOL --> SUBMIT
    SUBMIT --> LOAD
    LOAD --> RESAMPLE_S
    RESAMPLE_S --> BATCH
    BATCH --> SAVE_S
    SAVE_S --> WAIT
```

Split mode uses `compute_and_store_features_batch()` instead of `compute_and_store_features()`, processing audio in batches defined by `batch-duration` (default 1000 seconds).

**Sources:** [zipvoice/bin/compute_fbank.py:136-190](), [zipvoice/bin/compute_fbank.py:192-207]()

---

## Audio Resampling

All audio is resampled to a target sampling rate before feature extraction. This ensures consistency across datasets with varying source sampling rates.

**Default target rate:** 24000 Hz (24kHz)

The resampling is performed using Lhotse's `CutSet.resample()` method:

```python
cut_set = cut_set.resample(params.sampling_rate)
```

This operation is performed lazily and integrated into the feature extraction pipeline, avoiding the need to materialize resampled audio files on disk.

**Sources:** [zipvoice/bin/compute_fbank.py:172](), [zipvoice/bin/compute_fbank.py:240]()

---

## Feature Storage

Features are stored using Lhotse's `LilcomChunkyWriter`, which provides lossless compression optimized for speech features.

### Storage Structure

**Output files:**

1. **Manifest file:** `{dataset}_cuts_{subset}.jsonl.gz`
   - Contains metadata for each cut, including references to stored features
   - Compressed JSON Lines format

2. **Feature files:** `{dataset}_feats_{subset}/` or `{dataset}_feats_{subset}_{idx}/`
   - Directory containing `.llc` (Lilcom) files with compressed feature arrays
   - Referenced by the manifest file

### Storage Configuration

```python
storage_type=LilcomChunkyWriter
storage_path=f"{output_dir}/{prefix}_feats_{subset}"
```

**Key properties:**
- **Lossless compression:** Features can be reconstructed exactly
- **Chunked storage:** Large feature matrices are split into manageable chunks
- **Lazy loading:** Features are loaded on-demand during training
- **Space efficient:** Typically achieves significant compression ratios

**Sources:** [zipvoice/bin/compute_fbank.py:180-189](), [zipvoice/bin/compute_fbank.py:252-259]()

---

## Parallel Processing

The script leverages multiple levels of parallelism to accelerate feature extraction.

### Process-Level Parallelism

**Standard mode:**
- Uses Lhotse's `compute_and_store_features()` with `num_jobs` parameter
- Spawns multiple worker processes to extract features in parallel
- Each worker processes a subset of cuts independently

**Split mode:**
- Uses `ProcessPoolExecutor` with `max_workers=num_jobs`
- Each split is processed by a separate worker process
- Within each split, uses 4 sub-workers for batch processing

### Thread Configuration

To prevent CPU contention, PyTorch threading is disabled:

```python
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
```

This configuration is set at module import time to ensure it applies to all subprocesses.

### Batch Processing

In split mode, features are computed in batches defined by `batch-duration`:

```python
cut_set.compute_and_store_features_batch(
    extractor=extractor,
    storage_path=f"{output_dir}/{prefix}_feats_{subset}_{idx}",
    num_workers=4,
    batch_duration=params.batch_duration,  # default: 1000 seconds
    storage_type=LilcomChunkyWriter,
    overwrite=True,
)
```

This batching helps control memory usage when processing large audio files.

**Sources:** [zipvoice/bin/compute_fbank.py:47-52](), [zipvoice/bin/compute_fbank.py:180-189](), [zipvoice/bin/compute_fbank.py:252-257]()

---

## Error Handling and Robustness

The script includes several mechanisms to ensure robust processing:

### Audio Duration Mismatch Tolerance

```python
lhotse.set_audio_duration_mismatch_tolerance(0.1)
```

This setting allows a 0.1-second mismatch between expected and actual audio durations, accommodating minor discrepancies in metadata vs. actual audio files (common in datasets like Emilia).

### Skip Processing for Existing Files

The script checks for existing output files and skips processing:

```python
if (output_dir / cuts_filename).is_file():
    logging.info(f"{prefix} {subset} already exists - skipping.")
    return
```

This enables resuming interrupted processing without recomputing features.

### Split Mode Validation

In split mode, missing splits are logged as warnings but don't halt processing:

```python
if (src_dir / cuts_filename).is_file():
    logging.info(f"Loading manifests {src_dir / cuts_filename}")
    cut_set = load_manifest_lazy(src_dir / cuts_filename)
else:
    logging.warning(f"Raw {cuts_filename} not exists, skipping")
    return
```

**Sources:** [zipvoice/bin/compute_fbank.py:54](), [zipvoice/bin/compute_fbank.py:141](), [zipvoice/bin/compute_fbank.py:174-176](), [zipvoice/bin/compute_fbank.py:247-249]()

---

## Complete Processing Example

The following example demonstrates a complete feature extraction workflow for the LibriTTS dataset:

```bash
# Extract features for dev-other subset
python3 -m zipvoice.bin.compute_fbank \
  --source-dir data/manifests \
  --dest-dir data/fbank \
  --dataset libritts \
  --subset dev-other \
  --sampling-rate 24000 \
  --num-jobs 20 \
  --batch-duration 1000
```

**Input:**
- `data/manifests/libritts_cuts_dev-other.jsonl.gz` (tokenized manifest)
- Referenced audio files

**Processing:**
1. Load tokenized cuts lazily from manifest
2. Resample all audio to 24kHz
3. Initialize VocosFbank extractor
4. Extract features using 20 parallel workers
5. Store features with Lilcom compression

**Output:**
- `data/fbank/libritts_cuts_dev-other.jsonl.gz` (manifest with feature references)
- `data/fbank/libritts_feats_dev-other/*.llc` (compressed feature files)

**Sources:** [zipvoice/bin/compute_fbank.py:18-32]()

---

## Integration with Training Pipeline

The feature-enriched manifests produced by this script are directly consumed by the training pipeline. The `TtsDataModule` in `train_zipvoice.py` loads these manifests and provides batches of features and tokens to the model during training.

```mermaid
flowchart LR
    FBANK["Feature CutSet<br/>data/fbank/dataset_cuts_subset.jsonl.gz"]
    DATAMOD["TtsDataModule"]
    SAMPLER["BucketingSampler"]
    BATCH["Training Batch<br/>(features, tokens, lengths)"]
    MODEL["ZipVoice Model"]
    
    FBANK --> DATAMOD
    DATAMOD --> SAMPLER
    SAMPLER --> BATCH
    BATCH --> MODEL
```

For details on how these features are used during training, see [Training Process](#5.2).

**Sources:** [zipvoice/bin/compute_fbank.py:1-273]()

---

## Dependencies

Feature extraction requires the following dependencies:

| Dependency | Purpose |
|------------|---------|
| `torch` | Deep learning framework (threading configuration) |
| `lhotse` | Speech data management and feature extraction pipeline |
| `vocos` | Vocoder library (VocosFbank extractor dependency) |

**Sources:** [requirements.txt:3-6](), [requirements.txt:10]()

---

## Summary

Feature extraction is a critical preprocessing step that converts tokenized audio into acoustic representations suitable for training. The `compute_fbank.py` script provides a robust, parallelized pipeline with the following key features:

- **VocosFbank extractor** for vocoder-compatible features
- **Automatic audio resampling** to target rate (24kHz)
- **Parallel processing** via configurable worker processes
- **Efficient storage** using Lilcom compression
- **Split processing mode** for large-scale datasets
- **Fault tolerance** with skip logic and resumption support

The resulting feature-enriched manifests integrate seamlessly with the training pipeline, enabling efficient batch loading during model training.

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt
- zipvoice/bin/train_zipvoice.py

</details>



## Purpose and Scope

This page provides a complete guide to training ZipVoice models using prepared datasets. It covers the training script usage, core components, and the training workflow from initialization to checkpoint saving. For detailed information on training configuration parameters, see [Training Configuration](#5.1). For in-depth explanation of the training loop mechanics and loss function, see [Training Process](#5.2). For checkpoint management strategies, see [Checkpoint Management](#5.3).

Training in LuxTTS uses flow matching loss to train neural speech synthesis models. The system supports distributed data parallel (DDP) training across multiple GPUs, mixed precision (FP16) training, and comprehensive monitoring via TensorBoard.

**Prerequisites**: Before training, you must complete the data preparation pipeline:
1. Manifest generation (see [Dataset Format and Manifest Generation](#4.1))
2. Tokenization (see [Tokenization](#4.2))
3. Feature extraction (see [Feature Extraction](#4.3))

---

## Training Script Overview

The main training script is located at [zipvoice/bin/train_zipvoice.py](). It orchestrates model initialization, data loading, distributed training setup, and the training loop.

### Basic Usage

```bash
python3 -m zipvoice.bin.train_zipvoice \
    --world-size 8 \
    --use-fp16 1 \
    --num-epochs 11 \
    --max-duration 500 \
    --lr-hours 30000 \
    --model-config conf/zipvoice_base.json \
    --tokenizer emilia \
    --token-file "data/tokens_emilia.txt" \
    --dataset emilia \
    --manifest-dir data/fbank \
    --exp-dir exp/zipvoice
```

**Sources**: [zipvoice/bin/train_zipvoice.py:19-36]()

---

## Training Architecture

The following diagram shows the core components and their relationships in the training system:

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["main()<br/>train_zipvoice.py:1113"]
        RUN["run(rank, world_size, args)<br/>train_zipvoice.py:860"]
    end
    
    subgraph "Initialization"
        PARAMS["get_params()<br/>AttributeDict"]
        MODEL_INIT["ZipVoice model<br/>train_zipvoice.py:920"]
        OPT["ScaledAdam optimizer<br/>train_zipvoice.py:945"]
        SCHED["Eden/FixedLRScheduler<br/>train_zipvoice.py:958-962"]
        SCALER["GradScaler<br/>train_zipvoice.py:964"]
    end
    
    subgraph "Data Loading"
        DATAMOD["TtsDataModule<br/>train_zipvoice.py:999"]
        TRAIN_CUTS["train_cuts<br/>CutSet"]
        DEV_CUTS["dev_cuts<br/>CutSet"]
        TRAIN_DL["train_dl<br/>DataLoader"]
        VALID_DL["valid_dl<br/>DataLoader"]
    end
    
    subgraph "Training Loop"
        TRAIN_EPOCH["train_one_epoch()<br/>train_zipvoice.py:488"]
        COMPUTE_LOSS["compute_fbank_loss()<br/>train_zipvoice.py:425"]
        VALID["compute_validation_loss()<br/>train_zipvoice.py:724"]
        UPDATE_AVG["update_averaged_model()<br/>train_zipvoice.py:639"]
    end
    
    subgraph "Outputs"
        CKPT["Checkpoints<br/>epoch-N.pt"]
        TB["TensorBoard logs<br/>exp_dir/tensorboard"]
    end
    
    MAIN --> RUN
    RUN --> PARAMS
    RUN --> MODEL_INIT
    RUN --> OPT
    RUN --> SCHED
    RUN --> SCALER
    RUN --> DATAMOD
    
    DATAMOD --> TRAIN_CUTS
    DATAMOD --> DEV_CUTS
    TRAIN_CUTS --> TRAIN_DL
    DEV_CUTS --> VALID_DL
    
    RUN --> TRAIN_EPOCH
    TRAIN_EPOCH --> COMPUTE_LOSS
    TRAIN_EPOCH --> VALID
    TRAIN_EPOCH --> UPDATE_AVG
    
    TRAIN_EPOCH --> CKPT
    TRAIN_EPOCH --> TB
    
    OPT -.optimizes.-> MODEL_INIT
    SCHED -.schedules LR for.-> OPT
    SCALER -.scales gradients for.-> OPT
```

**Sources**: [zipvoice/bin/train_zipvoice.py:860-1130]()

---

## Key Training Parameters

The training script accepts numerous command-line arguments. The most important parameters are:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--world-size` | int | 1 | Number of GPUs for DDP training |
| `--num-epochs` | int | 11 | Number of training epochs |
| `--num-iters` | int | 0 | Train for N iterations (overrides epochs if > 0) |
| `--start-epoch` | int | 1 | Resume from this epoch |
| `--exp-dir` | str | exp/zipvoice | Experiment directory for outputs |
| `--base-lr` | float | 0.02 | Base learning rate |
| `--lr-hours` | float | 0 | Learning rate schedule based on training hours |
| `--lr-epochs` | float | 10 | Learning rate schedule based on epochs |
| `--use-fp16` | bool | True | Enable mixed precision (FP16) training |
| `--max-duration` | float | - | Maximum batch duration (from TtsDataModule) |
| `--save-every-n` | int | 5000 | Save checkpoint every N batches |
| `--keep-last-k` | int | 30 | Keep only last K checkpoints |
| `--average-period` | int | 200 | Update averaged model every N batches |

**Sources**: [zipvoice/bin/train_zipvoice.py:98-372]()

### Dataset and Model Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataset` | str | emilia | Dataset name: emilia, libritts, or custom |
| `--train-manifest` | str | - | Path to training manifest (for custom dataset) |
| `--dev-manifest` | str | - | Path to validation manifest (for custom dataset) |
| `--min-len` | float | 1.0 | Minimum audio length (seconds) |
| `--max-len` | float | 30.0 | Maximum audio length (seconds) |
| `--model-config` | str | conf/zipvoice_base.json | Model configuration JSON file |
| `--tokenizer` | str | emilia | Tokenizer type: emilia, libritts, espeak, simple |
| `--token-file` | str | data/tokens_emilia.txt | Token-to-ID mapping file |
| `--feat-scale` | float | 0.1 | Feature scaling factor |
| `--condition-drop-ratio` | float | 0.2 | Text condition dropout rate during training |

**Sources**: [zipvoice/bin/train_zipvoice.py:293-370]()

---

## Training Workflow

The following diagram illustrates the complete training workflow from script invocation to final checkpoint:

```mermaid
flowchart TD
    START["Script Invoked<br/>train_zipvoice.py"]
    PARSE["Parse Arguments<br/>get_parser()"]
    SETUP_PARAMS["Initialize Parameters<br/>get_params()"]
    
    subgraph "Distributed Setup"
        CHECK_WS{"world_size > 1?"}
        SPAWN["mp.spawn()<br/>Launch processes"]
        SETUP_DIST["setup_dist()<br/>Initialize DDP"]
    end
    
    subgraph "Model & Optimizer Setup"
        LOAD_CONFIG["Load model_config JSON<br/>train_zipvoice.py:878-881"]
        INIT_TOK["Initialize Tokenizer<br/>train_zipvoice.py:903-911"]
        CREATE_MODEL["Create ZipVoice model<br/>train_zipvoice.py:920-923"]
        LOAD_CKPT{"checkpoint provided?"}
        RESUME{"start_epoch > 1?"}
        CREATE_OPT["Create ScaledAdam<br/>train_zipvoice.py:945-953"]
        CREATE_SCHED["Create LR Scheduler<br/>train_zipvoice.py:957-962"]
    end
    
    subgraph "Data Loading"
        INIT_DATAMOD["TtsDataModule(args)<br/>train_zipvoice.py:999"]
        LOAD_CUTS["Load train/dev CutSets<br/>train_zipvoice.py:1000-1022"]
        FILTER["Filter by duration<br/>train_zipvoice.py:1006"]
        TOKENIZE["Tokenize on-the-fly<br/>train_zipvoice.py:1032-1034"]
        CREATE_DL["Create DataLoaders<br/>train_zipvoice.py:1036-1038"]
    end
    
    subgraph "Training Loop"
        EPOCH_LOOP["for epoch in range()"]
        TRAIN_ONE["train_one_epoch()<br/>train_zipvoice.py:1063-1075"]
        BATCH_LOOP["for batch in train_dl"]
        FORWARD["compute_fbank_loss()<br/>train_zipvoice.py:601-608"]
        BACKWARD["scaler.scale(loss).backward()<br/>train_zipvoice.py:612"]
        STEP_OPT["optimizer.step()<br/>train_zipvoice.py:623"]
        VALIDATE{"validation time?"}
        RUN_VALID["compute_validation_loss()<br/>train_zipvoice.py:567-585"]
        SAVE_CKPT{"save checkpoint?"}
        SAVE["save_checkpoint()<br/>train_zipvoice.py:1085-1095"]
    end
    
    END["Training Complete"]
    
    START --> PARSE
    PARSE --> SETUP_PARAMS
    SETUP_PARAMS --> CHECK_WS
    CHECK_WS -->|Yes| SPAWN
    CHECK_WS -->|No| LOAD_CONFIG
    SPAWN --> SETUP_DIST
    SETUP_DIST --> LOAD_CONFIG
    
    LOAD_CONFIG --> INIT_TOK
    INIT_TOK --> CREATE_MODEL
    CREATE_MODEL --> LOAD_CKPT
    LOAD_CKPT -->|Yes| RESUME
    LOAD_CKPT -->|No| RESUME
    RESUME -->|Yes| CREATE_OPT
    RESUME -->|No| CREATE_OPT
    CREATE_OPT --> CREATE_SCHED
    
    CREATE_SCHED --> INIT_DATAMOD
    INIT_DATAMOD --> LOAD_CUTS
    LOAD_CUTS --> FILTER
    FILTER --> TOKENIZE
    TOKENIZE --> CREATE_DL
    
    CREATE_DL --> EPOCH_LOOP
    EPOCH_LOOP --> TRAIN_ONE
    TRAIN_ONE --> BATCH_LOOP
    BATCH_LOOP --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> STEP_OPT
    STEP_OPT --> VALIDATE
    VALIDATE -->|Yes| RUN_VALID
    VALIDATE -->|No| SAVE_CKPT
    RUN_VALID --> SAVE_CKPT
    SAVE_CKPT -->|Yes| SAVE
    SAVE_CKPT -->|No| BATCH_LOOP
    SAVE --> BATCH_LOOP
    BATCH_LOOP -->|Next epoch| EPOCH_LOOP
    BATCH_LOOP -->|Done| END
```

**Sources**: [zipvoice/bin/train_zipvoice.py:860-1130]()

---

## Core Training Components

### Model Initialization

The training script creates a `ZipVoice` model instance using configuration from a JSON file:

```python
# Load configuration
with open(params.model_config, "r") as f:
    model_config = json.load(f)

# Create model
model = ZipVoice(
    **model_config["model"],
    **tokenizer_config,
)
```

The model is then moved to the appropriate device and wrapped with DDP if using multi-GPU training:

```python
model = model.to(params.device)
if world_size > 1:
    model = DDP(model, device_ids=[rank], find_unused_parameters=True)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:878-881](), [zipvoice/bin/train_zipvoice.py:920-943]()

### Optimizer: ScaledAdam

The training uses `ScaledAdam`, a custom optimizer variant that provides better training stability:

```python
optimizer = ScaledAdam(
    get_parameter_groups_with_lrs(
        model,
        lr=params.base_lr,
        include_names=True,
    ),
    lr=params.base_lr,
    clipping_scale=2.0,
)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:945-953](), [zipvoice/utils/optim.py]()

### Learning Rate Scheduler

Two scheduler types are supported:

1. **Eden Scheduler** (default): Adaptive learning rate decay based on training progress
2. **FixedLRScheduler**: For fine-tuning with constant learning rate

The scheduler can be configured to decay based on either epochs or training hours:

```python
if params.finetune:
    scheduler = FixedLRScheduler(optimizer)
elif params.lr_hours > 0:
    scheduler = Eden(optimizer, params.lr_batches, params.lr_hours)
else:
    scheduler = Eden(optimizer, params.lr_batches, params.lr_epochs)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:957-962](), [zipvoice/utils/lr_scheduler.py]()

### Gradient Scaler

For mixed precision training, a `GradScaler` manages gradient scaling:

```python
scaler = create_grad_scaler(enabled=params.use_fp16)
```

The scaler automatically adjusts its scale factor during training to prevent underflow/overflow in FP16 computations.

**Sources**: [zipvoice/bin/train_zipvoice.py:964](), [zipvoice/utils/common.py]()

---

## Data Loading Pipeline

The training script uses `TtsDataModule` to load and prepare data:

```mermaid
graph LR
    subgraph "Data Selection"
        DATASET{"dataset type?"}
        EMILIA["Emilia<br/>EN + ZH mix"]
        LIBRITTS["LibriTTS"]
        CUSTOM["Custom manifest"]
    end
    
    subgraph "Processing"
        FILTER["Filter by duration<br/>remove_short_and_long_utt()"]
        TOKENIZE["Tokenize text<br/>tokenize_text()"]
    end
    
    subgraph "Output"
        CUTSET["CutSet with tokens"]
        DATALOADER["DataLoader<br/>Dynamic batching"]
    end
    
    DATASET -->|emilia| EMILIA
    DATASET -->|libritts| LIBRITTS
    DATASET -->|custom| CUSTOM
    
    EMILIA --> FILTER
    LIBRITTS --> FILTER
    CUSTOM --> FILTER
    
    FILTER --> TOKENIZE
    TOKENIZE --> CUTSET
    CUTSET --> DATALOADER
```

### Dataset Selection

The script supports three dataset modes:

**Emilia Dataset** (default): Mixes English and Chinese subsets with specified weights:
```python
train_cuts = CutSet.mux(
    datamodule.train_emilia_EN_cuts(),
    datamodule.train_emilia_ZH_cuts(),
    weights=[46000, 49000],
)
```

**LibriTTS Dataset**: Uses English-only LibriTTS data:
```python
train_cuts = datamodule.train_libritts_cuts()
```

**Custom Dataset**: Loads from user-specified manifest paths:
```python
train_cuts = datamodule.train_custom_cuts(params.train_manifest)
dev_cuts = datamodule.dev_custom_cuts(params.dev_manifest)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:1000-1022]()

### Duration Filtering

Utterances are filtered to remove those outside the specified duration range:

```python
def remove_short_and_long_utt(c: Cut, min_len: float, max_len: float):
    if c.duration < min_len or c.duration > max_len:
        return False
    return True

train_cuts = train_cuts.filter(_remove_short_and_long_utt)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:990-997](), [zipvoice/bin/train_zipvoice.py:1006]()

### Tokenization

Text is tokenized on-the-fly if not pre-computed:

```python
def tokenize_text(c: Cut, tokenizer):
    if hasattr(c.supervisions[0], "tokens"):
        tokens = tokenizer.tokens_to_token_ids([c.supervisions[0].tokens])
    else:
        tokens = tokenizer.texts_to_token_ids([c.supervisions[0].text])
    c.supervisions[0].tokens = tokens[0]
    return c

train_cuts = train_cuts.map(_tokenize_text)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:851-857](), [zipvoice/bin/train_zipvoice.py:1033]()

---

## Loss Computation: Flow Matching

The core of training is the flow matching loss, computed in `compute_fbank_loss()`:

```mermaid
graph TB
    INPUT["Input Batch<br/>features, features_lens, tokens"]
    NOISE["Generate Noise<br/>torch.randn_like(features)"]
    SAMPLE_T["Sample time t<br/>uniform [0,1] or linspace"]
    
    subgraph "Forward Pass"
        MODEL_CALL["model(tokens, features,<br/>features_lens, noise, t,<br/>condition_drop_ratio)"]
        FLOW_MATCH["Flow Matching Loss<br/>Computed inside model"]
    end
    
    LOSS["Loss (scalar)<br/>Mean over batch"]
    METRICS["MetricsTracker<br/>frames, loss"]
    
    INPUT --> NOISE
    INPUT --> SAMPLE_T
    NOISE --> MODEL_CALL
    SAMPLE_T --> MODEL_CALL
    INPUT --> MODEL_CALL
    MODEL_CALL --> FLOW_MATCH
    FLOW_MATCH --> LOSS
    LOSS --> METRICS
```

### Training vs Validation Time Sampling

The function behaves differently for training and validation:

**Training**: Time `t` is sampled randomly from uniform distribution
```python
if is_training:
    t = torch.rand(batch_size, 1, 1, device=device)
```

**Validation**: Time `t` uses a fixed linspace for consistent evaluation
```python
else:
    t = (
        (torch.arange(batch_size, device=device) / batch_size)
        .unsqueeze(1)
        .unsqueeze(2)
    )
```

**Sources**: [zipvoice/bin/train_zipvoice.py:425-485](), [zipvoice/bin/train_zipvoice.py:459-467]()

### Condition Dropout

During training, text conditions are randomly dropped with probability `condition_drop_ratio` (default 0.2). This improves model robustness and enables unconditional generation capabilities.

**Sources**: [zipvoice/bin/train_zipvoice.py:301-305](), [zipvoice/bin/train_zipvoice.py:476]()

---

## Training Loop Details

The main training loop in `train_one_epoch()` processes batches and handles validation, checkpointing, and logging:

### Batch Processing

For each batch, the training performs:

1. **Prepare inputs**: Convert batch data to tensors on correct device
   ```python
   tokens, features, features_lens = prepare_input(
       params=params,
       batch=batch,
       device=device,
       return_tokens=True,
       return_feature=True,
   )
   ```

2. **Forward pass with autocast**: Compute loss with optional FP16
   ```python
   with torch_autocast(dtype=torch.float16, enabled=params.use_fp16):
       loss, loss_info = compute_fbank_loss(...)
   ```

3. **Backward pass**: Scale and backpropagate gradients
   ```python
   scaler.scale(loss).backward()
   ```

4. **Optimizer step**: Update parameters with scaled gradients
   ```python
   scheduler.step_batch(params.batch_idx_train)
   scaler.step(optimizer)
   scaler.update()
   optimizer.zero_grad()
   ```

**Sources**: [zipvoice/bin/train_zipvoice.py:591-625]()

### Validation

Validation runs either:
- At the start of each epoch (if `--valid-by-epoch` is True)
- Every `save_every_n` batches (if `--valid-by-epoch` is False)

The validation process:
```python
def compute_validation_loss(
    params: AttributeDict,
    model: Union[nn.Module, DDP],
    valid_dl: torch.utils.data.DataLoader,
    world_size: int = 1,
) -> MetricsTracker:
    model.eval()
    tot_loss = MetricsTracker()
    
    for batch_idx, batch in enumerate(valid_dl):
        # Compute loss without gradients
        loss, loss_info = compute_fbank_loss(
            ..., is_training=False
        )
        tot_loss = tot_loss + loss_info
    
    if world_size > 1:
        tot_loss.reduce(loss.device)  # Synchronize across GPUs
    
    return tot_loss
```

**Sources**: [zipvoice/bin/train_zipvoice.py:724-766]()

### Checkpoint Saving

Checkpoints are saved in two scenarios:

1. **Periodic**: Every `save_every_n` batches
   ```python
   if params.batch_idx_train % params.save_every_n == 0:
       save_checkpoint_with_global_batch_idx(...)
       remove_checkpoints(out_dir=params.exp_dir, topk=params.keep_last_k, ...)
   ```

2. **End of epoch**: After each epoch completes
   ```python
   filename = params.exp_dir / f"epoch-{params.cur_epoch}.pt"
   save_checkpoint(filename=filename, ...)
   ```

Each checkpoint contains:
- Model state dict
- Optimizer state dict
- Scheduler state dict
- Gradient scaler state dict
- Training parameters
- Current epoch and batch index

**Sources**: [zipvoice/bin/train_zipvoice.py:645-665](), [zipvoice/bin/train_zipvoice.py:1084-1104]()

### Model Averaging

An exponential moving average (EMA) model is maintained and updated every `average_period` batches:

```python
if params.batch_idx_train % params.average_period == 0:
    update_averaged_model(
        params=params,
        model_cur=model,
        model_avg=model_avg,
    )
```

The averaging formula is:
```
model_avg = model * (average_period / batch_idx_train) + 
            model_avg * ((batch_idx_train - average_period) / batch_idx_train)
```

The averaged model typically has better generalization and is used for inference.

**Sources**: [zipvoice/bin/train_zipvoice.py:634-643](), [zipvoice/bin/train_zipvoice.py:274-283]()

---

## TensorBoard Monitoring

When `--tensorboard` is enabled, training metrics are logged to TensorBoard:

### Logged Metrics

| Metric | Scope | Description |
|--------|-------|-------------|
| `train/learning_rate` | Per batch | Current learning rate |
| `train/current_loss` | Per batch | Loss for current batch |
| `train/current_frames` | Per batch | Number of frames in current batch |
| `train/tot_loss` | Per batch | Rolling average loss |
| `train/tot_frames` | Per batch | Rolling average frames |
| `train/grad_scale` | Per batch | Gradient scaler value (if FP16) |
| `train/valid_loss` | Per validation | Validation loss |
| `train/valid_frames` | Per validation | Validation frames |
| `train/epoch` | Per epoch | Current epoch number |

### Accessing Logs

TensorBoard logs are saved to `{exp_dir}/tensorboard/`. View them with:
```bash
tensorboard --logdir exp/zipvoice/tensorboard
```

**Sources**: [zipvoice/bin/train_zipvoice.py:702-715](), [zipvoice/bin/train_zipvoice.py:892-895]()

---

## Distributed Training Setup

For multi-GPU training, the script uses PyTorch's Distributed Data Parallel (DDP):

### Launch Process

```python
if world_size > 1:
    mp.spawn(run, args=(world_size, args), nprocs=world_size, join=True)
else:
    run(rank=0, world_size=1, args=args)
```

Each process initializes its distributed environment:
```python
if world_size > 1:
    setup_dist(rank, world_size, params.master_port)
```

And wraps the model with DDP:
```python
if world_size > 1:
    model = DDP(model, device_ids=[rank], find_unused_parameters=True)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:1119-1124](), [zipvoice/bin/train_zipvoice.py:884-885](), [zipvoice/bin/train_zipvoice.py:941-943]()

### Synchronization

- **Gradient synchronization**: Automatic via DDP
- **Validation metrics**: Manually synchronized with `tot_loss.reduce(device)`
- **Checkpointing**: Only rank 0 saves best-model checkpoints
- **Cleanup**: `cleanup_dist()` called at end of training

**Sources**: [zipvoice/bin/train_zipvoice.py:758-759](), [zipvoice/bin/train_zipvoice.py:1097-1104](), [zipvoice/bin/train_zipvoice.py:1108-1110]()

---

## Training Output Files

Training produces the following outputs in the experiment directory:

### File Structure

```
exp/zipvoice/
├── model.json                    # Copy of model configuration
├── tokens.txt                    # Copy of token file
├── log/
│   └── log-train-*              # Training logs
├── tensorboard/                  # TensorBoard event files
├── epoch-1.pt                    # Epoch checkpoints
├── epoch-2.pt
├── ...
├── checkpoint-5000.pt           # Periodic checkpoints
├── checkpoint-10000.pt
├── ...
├── best-train-loss.pt           # Best training loss checkpoint
└── best-valid-loss.pt           # Best validation loss checkpoint
```

### Checkpoint Contents

Each `.pt` file contains:
- `model`: Model state dict
- `model_avg`: Averaged model state dict (if rank 0)
- `optimizer`: Optimizer state dict
- `scheduler`: LR scheduler state dict
- `sampler`: Data sampler state dict (for resuming)
- `grad_scaler`: Gradient scaler state dict
- All training parameters from `params`

**Sources**: [zipvoice/bin/train_zipvoice.py:887-889](), [zipvoice/utils/checkpoint.py]()

---

## Resuming Training

To resume training from a checkpoint, use `--start-epoch`:

```bash
python3 -m zipvoice.bin.train_zipvoice \
    --start-epoch 5 \
    --exp-dir exp/zipvoice \
    [other parameters...]
```

The script automatically loads `epoch-{start_epoch-1}.pt` and restores:
- Model weights
- Optimizer state
- LR scheduler state
- Gradient scaler state
- Training progress counters

**Sources**: [zipvoice/bin/train_zipvoice.py:137-146](), [zipvoice/bin/train_zipvoice.py:936-938](), [zipvoice/bin/train_zipvoice.py:966-979]()

---

## Advanced Features

### OOM Detection

Scan for out-of-memory errors before training with `--scan-oom`:
```bash
python3 -m zipvoice.bin.train_zipvoice --scan-oom 1 [other parameters...]
```

This tests pessimistic batches (largest based on various criteria) to identify memory issues early.

**Sources**: [zipvoice/bin/train_zipvoice.py:227-231](), [zipvoice/bin/train_zipvoice.py:798-848]()

### Diagnostic Mode

Print model activation statistics with `--print-diagnostics`:
```bash
python3 -m zipvoice.bin.train_zipvoice --print-diagnostics 1 [other parameters...]
```

Runs 5 batches, collects statistics, prints diagnostics, and exits.

**Sources**: [zipvoice/bin/train_zipvoice.py:220-224](), [zipvoice/bin/train_zipvoice.py:981-985]()

### Infinite Value Checking

Enable hooks to detect infinite gradients/outputs with `--inf-check`:
```bash
python3 -m zipvoice.bin.train_zipvoice --inf-check 1 [other parameters...]
```

Useful for debugging numerical instabilities during training.

**Sources**: [zipvoice/bin/train_zipvoice.py:234-238](), [zipvoice/bin/train_zipvoice.py:987-988]()

---

## Dependencies

The training system requires the following key dependencies from [requirements.txt]():

| Dependency | Purpose |
|------------|---------|
| `torch` | PyTorch framework for model training |
| `torchaudio` | Audio processing utilities |
| `lhotse` | Speech data management and batching |
| `tensorboard` | Training visualization and logging |
| `numpy` | Numerical operations |

**Sources**: [requirements.txt:3-9]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/train_zipvoice.py

</details>



This page documents the configuration system for training ZipVoice models, including command-line parameters, distributed training setup, mixed precision training, and logging configuration. For information about the actual training loop and loss computation, see [Training Process](#5.2). For checkpoint management during and after training, see [Checkpoint Management](#5.3).

---

## Overview

Training configuration in LuxTTS/ZipVoice is controlled through three sources that are merged together:

1. **Command-line arguments** - passed to `train_zipvoice.py`
2. **Model configuration file** - JSON file specifying model architecture and feature parameters
3. **Default parameters** - hardcoded defaults in `get_params()`

The training script `zipvoice/bin/train_zipvoice.py` is the main entry point, supporting distributed data parallel (DDP) training, mixed precision (FP16), and comprehensive TensorBoard logging.

**Sources:** [zipvoice/bin/train_zipvoice.py:1-1131]()

---

## Configuration Sources

```mermaid
graph TB
    subgraph "Configuration Inputs"
        CLI["Command-Line Arguments<br/>--world-size, --use-fp16, etc."]
        MODEL_JSON["Model Config JSON<br/>conf/zipvoice_base.json"]
        DEFAULTS["Default Parameters<br/>get_params()"]
    end
    
    subgraph "Parsing & Loading"
        PARSER["argparse.ArgumentParser<br/>get_parser()"]
        JSON_LOAD["json.load()"]
        PARAMS_INIT["AttributeDict initialization"]
    end
    
    subgraph "Merged Configuration"
        PARAMS["params: AttributeDict<br/>Complete training config"]
    end
    
    subgraph "Configuration Categories"
        DIST["Distributed Training<br/>world_size, master_port"]
        OPT["Optimization<br/>base_lr, lr_batches, lr_epochs"]
        TRAIN["Training Control<br/>num_epochs, max_duration"]
        MODEL["Model Architecture<br/>From JSON config"]
        FEAT["Feature Parameters<br/>From JSON config"]
        LOG["Logging & Checkpoints<br/>save_every_n, tensorboard"]
    end
    
    CLI --> PARSER
    PARSER --> PARAMS
    DEFAULTS --> PARAMS_INIT
    PARAMS_INIT --> PARAMS
    MODEL_JSON --> JSON_LOAD
    JSON_LOAD --> PARAMS
    
    PARAMS --> DIST
    PARAMS --> OPT
    PARAMS --> TRAIN
    PARAMS --> MODEL
    PARAMS --> FEAT
    PARAMS --> LOG
```

**Sources:** [zipvoice/bin/train_zipvoice.py:98-422, 872-881]()

---

## Command-Line Arguments

The training script accepts arguments in the following categories:

### Distributed Training Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--world-size` | int | 1 | Number of GPUs for DDP training |
| `--master-port` | int | 12356 | Master port for DDP communication |

**Sources:** [zipvoice/bin/train_zipvoice.py:104-115]()

### Training Duration and Control

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num-epochs` | int | 11 | Number of epochs to train |
| `--num-iters` | int | 0 | Number of iterations to train (overrides epochs if > 0) |
| `--start-epoch` | int | 1 | Resume training from this epoch |
| `--seed` | int | 42 | Random seed for reproducibility |

**Sources:** [zipvoice/bin/train_zipvoice.py:124-217]()

### Optimization Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--base-lr` | float | 0.02 | Base learning rate |
| `--lr-batches` | float | 7500 | Number of steps affecting LR decay rate |
| `--lr-epochs` | float | 10 | Number of epochs affecting LR decay rate |
| `--lr-hours` | float | 0 | If positive, use hours instead of epochs for LR scheduling |
| `--ref-duration` | float | 50 | Reference batch duration for schedule adjustment |
| `--finetune` | bool | False | Use fixed LR schedule (skip large dropout phase) |

The learning rate scheduler can operate in two modes:
- **Epoch-based**: Uses `--lr-epochs` (default)
- **Hour-based**: Uses `--lr-hours` when > 0, calculates based on accumulated training time

**Sources:** [zipvoice/bin/train_zipvoice.py:166-210]()

### Mixed Precision Training

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use-fp16` | bool | True | Enable mixed precision (FP16) training |

When enabled, uses `torch.cuda.amp.autocast` for automatic mixed precision and gradient scaling.

**Sources:** [zipvoice/bin/train_zipvoice.py:287-291]()

### Checkpoint and Logging

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--exp-dir` | str | `exp/zipvoice` | Experiment directory for checkpoints and logs |
| `--checkpoint` | str | None | Path to pre-trained checkpoint to load |
| `--save-every-n` | int | 5000 | Save checkpoint every N batches |
| `--keep-last-k` | int | 30 | Keep only last K checkpoints on disk |
| `--average-period` | int | 200 | Update averaged model every N batches |
| `--valid-by-epoch` | bool | False | Validate after each epoch (vs. every `save-every-n` batches) |
| `--tensorboard` | bool | True | Enable TensorBoard logging |

**Sources:** [zipvoice/bin/train_zipvoice.py:118-284]()

### Data Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--dataset` | str | `emilia` | Dataset type: `emilia`, `libritts`, or `custom` |
| `--train-manifest` | str | - | Path to training manifest (for `custom` dataset) |
| `--dev-manifest` | str | - | Path to validation manifest (for `custom` dataset) |
| `--min-len` | float | 1.0 | Minimum audio length in seconds |
| `--max-len` | float | 30.0 | Maximum audio length in seconds |
| `--max-duration` | float | - | Maximum batch duration (added by `TtsDataModule`) |
| `--feat-scale` | float | 0.1 | Scale factor for fbank features |
| `--condition-drop-ratio` | float | 0.2 | Probability of dropping text condition during training |

**Sources:** [zipvoice/bin/train_zipvoice.py:294-339]()

### Tokenizer Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--tokenizer` | str | `emilia` | Tokenizer type: `emilia`, `libritts`, `espeak`, or `simple` |
| `--token-file` | str | `data/tokens_emilia.txt` | Token-to-ID mapping file |
| `--lang` | str | `en-us` | Language for `espeak` tokenizer |

**Sources:** [zipvoice/bin/train_zipvoice.py:348-371]()

### Model Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model-config` | str | `conf/zipvoice_base.json` | JSON file with model architecture parameters |

The JSON configuration file contains:
- `model`: Architecture parameters (layers, dimensions, etc.)
- `feature`: Feature extraction parameters

**Sources:** [zipvoice/bin/train_zipvoice.py:342-346, 878-881]()

### Debug and Diagnostic Options

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--print-diagnostics` | bool | False | Print activation statistics and exit |
| `--scan-oom` | bool | False | Scan pessimistic batches for OOM errors |
| `--inf-check` | bool | False | Add hooks to check for infinite gradients |

**Sources:** [zipvoice/bin/train_zipvoice.py:219-238]()

---

## Parameter Initialization Flow

```mermaid
flowchart TD
    START["run() function entry"]
    
    subgraph "Phase 1: Base Parameters"
        GET_PARAMS["get_params()<br/>Create AttributeDict with defaults"]
        DEFAULTS["Default values:<br/>best_train_loss=inf<br/>log_interval=50<br/>reset_interval=200"]
    end
    
    subgraph "Phase 2: Command-Line Args"
        PARSE["parser.parse_args()"]
        UPDATE_CLI["params.update(vars(args))"]
    end
    
    subgraph "Phase 3: Model Config"
        LOAD_JSON["json.load(model_config)"]
        UPDATE_MODEL["params.update(config['model'])"]
        UPDATE_FEAT["params.update(config['feature'])"]
    end
    
    subgraph "Phase 4: Tokenizer Config"
        INIT_TOK["Initialize tokenizer"]
        TOK_CONFIG["tokenizer_config =<br/>{vocab_size, pad_id}"]
        UPDATE_TOK["params.update(tokenizer_config)"]
    end
    
    subgraph "Phase 5: Computed Values"
        VALID_INT["params.valid_interval =<br/>params.save_every_n"]
        NUM_EPOCHS["If num_iters > 0:<br/>params.num_epochs = 1000000"]
    end
    
    RESULT["params: AttributeDict<br/>Complete configuration"]
    
    START --> GET_PARAMS
    GET_PARAMS --> DEFAULTS
    DEFAULTS --> PARSE
    PARSE --> UPDATE_CLI
    UPDATE_CLI --> LOAD_JSON
    LOAD_JSON --> UPDATE_MODEL
    UPDATE_MODEL --> UPDATE_FEAT
    UPDATE_FEAT --> INIT_TOK
    INIT_TOK --> TOK_CONFIG
    TOK_CONFIG --> UPDATE_TOK
    UPDATE_TOK --> VALID_INT
    VALID_INT --> NUM_EPOCHS
    NUM_EPOCHS --> RESULT
```

**Sources:** [zipvoice/bin/train_zipvoice.py:872-916]()

---

## Distributed Training Setup

The training script supports distributed data parallel (DDP) training across multiple GPUs:

```mermaid
graph TB
    subgraph "Single GPU Mode (world_size=1)"
        SINGLE["run(rank=0, world_size=1)"]
        SINGLE_MODEL["model.to(device)"]
        SINGLE_TRAIN["Direct training"]
    end
    
    subgraph "Multi-GPU Mode (world_size>1)"
        SPAWN["mp.spawn(run, nprocs=world_size)"]
        RANK0["Process rank=0"]
        RANK1["Process rank=1"]
        RANKN["Process rank=N-1"]
        
        SETUP["setup_dist(rank, world_size, master_port)"]
        DDP_WRAP["DDP(model, device_ids=[rank])"]
        
        SYNC["torch.distributed.barrier()"]
        CLEANUP["cleanup_dist()"]
    end
    
    WORLD_SIZE{"world_size > 1?"}
    
    WORLD_SIZE -->|No| SINGLE
    SINGLE --> SINGLE_MODEL
    SINGLE_MODEL --> SINGLE_TRAIN
    
    WORLD_SIZE -->|Yes| SPAWN
    SPAWN --> RANK0
    SPAWN --> RANK1
    SPAWN --> RANKN
    
    RANK0 --> SETUP
    RANK1 --> SETUP
    RANKN --> SETUP
    
    SETUP --> DDP_WRAP
    DDP_WRAP --> TRAINING["Training loop"]
    TRAINING --> SYNC
    SYNC --> CLEANUP
```

### DDP Implementation Details

**Process Initialization:**
- Uses `torch.multiprocessing.spawn()` to launch one process per GPU
- Each process gets a unique rank from 0 to `world_size-1`
- Rank 0 is responsible for checkpoint saving and model averaging

**Model Wrapping:**
```python
if world_size > 1:
    model = DDP(model, device_ids=[rank], find_unused_parameters=True)
```

**Key DDP Settings:**
- `find_unused_parameters=True` - Required due to conditional computation paths
- Backend: NCCL (automatically selected by `setup_dist`)
- Master port: Configurable via `--master-port` (default: 12356)

**Rank-Specific Behavior:**
- Rank 0: Saves checkpoints, updates `model_avg`, writes TensorBoard logs
- All ranks: Participate in training, synchronize gradients

**Sources:** [zipvoice/bin/train_zipvoice.py:884-886, 941-943, 1119-1124]()

---

## Mixed Precision Training

When `--use-fp16=True` (default), the training script uses automatic mixed precision:

```mermaid
graph LR
    subgraph "Forward Pass"
        AUTOCAST["torch.cuda.amp.autocast(dtype=float16)"]
        FWD["Forward pass<br/>Mixed FP16/FP32"]
        LOSS["Loss computation"]
    end
    
    subgraph "Backward Pass"
        SCALE["scaler.scale(loss)"]
        BACKWARD["loss.backward()"]
        GRAD_CLIP["Gradient clipping in ScaledAdam"]
    end
    
    subgraph "Optimizer Step"
        UNSCALE["scaler.step(optimizer)"]
        UPDATE_SCALE["scaler.update()"]
        ZERO_GRAD["optimizer.zero_grad()"]
    end
    
    AUTOCAST --> FWD
    FWD --> LOSS
    LOSS --> SCALE
    SCALE --> BACKWARD
    BACKWARD --> GRAD_CLIP
    GRAD_CLIP --> UNSCALE
    UNSCALE --> UPDATE_SCALE
    UPDATE_SCALE --> ZERO_GRAD
```

### Gradient Scale Management

The training script includes custom logic to adjust gradient scaling:

| Condition | Action |
|-----------|--------|
| `grad_scale < 1024` | Double every 100 batches |
| `grad_scale < 4096` | Double every 400 batches |
| `grad_scale < 0.01` | Log warning, save "bad model" |
| `grad_scale < 1e-05` | Raise RuntimeError, exit training |

This ensures numerical stability while maximizing FP16 training speed.

**Sources:** [zipvoice/bin/train_zipvoice.py:600-687, 964]()

---

## Optimizer and Learning Rate Scheduler

### Optimizer Configuration

The training script uses `ScaledAdam`, a custom optimizer with built-in gradient clipping:

```python
optimizer = ScaledAdam(
    get_parameter_groups_with_lrs(model, lr=params.base_lr, include_names=True),
    lr=params.base_lr,
    clipping_scale=2.0,
)
```

**Key Features:**
- Adaptive gradient clipping via `clipping_scale=2.0`
- Supports parameter groups with different learning rates
- Automatically handles per-parameter state

**Sources:** [zipvoice/bin/train_zipvoice.py:945-953]()

### Learning Rate Scheduling

Three scheduler types are available:

| Mode | Condition | Scheduler | Description |
|------|-----------|-----------|-------------|
| Fine-tuning | `--finetune=True` | `FixedLRScheduler` | Constant learning rate |
| Hour-based | `--lr-hours > 0` | `Eden` | LR decay based on training hours |
| Epoch-based | Default | `Eden` | LR decay based on epochs |

**Eden Scheduler Parameters:**
- `lr_batches`: Controls warmup period
- `lr_epochs` or `lr_hours`: Controls decay rate

**Scheduling Strategy:**
```python
scheduler.step_batch(params.batch_idx_train)  # Every batch
if params.lr_hours > 0:
    # Calculate hours from batch count and batch duration
    scheduler.step_epoch(params.batch_idx_train * params.max_duration * params.world_size / 3600)
else:
    scheduler.step_epoch(epoch - 1)  # Once per epoch
```

**Sources:** [zipvoice/bin/train_zipvoice.py:957-962, 614-622, 1053-1054]()

---

## TensorBoard Logging

When `--tensorboard=True` (default), the script logs training metrics to TensorBoard:

```mermaid
graph TB
    subgraph "TensorBoard Writer"
        INIT["SummaryWriter(log_dir=exp_dir/tensorboard)"]
    end
    
    subgraph "Training Metrics (Every log_interval)"
        LR["Learning Rate<br/>train/learning_rate"]
        LOSS_CUR["Current Loss<br/>train/current_loss"]
        LOSS_TOT["Total Loss<br/>train/tot_loss"]
        GRAD_SCALE["Gradient Scale<br/>train/grad_scale"]
    end
    
    subgraph "Validation Metrics (Every validation)"
        VALID_LOSS["Validation Loss<br/>train/valid_loss"]
    end
    
    subgraph "Epoch Tracking"
        EPOCH["Current Epoch<br/>train/epoch"]
    end
    
    INIT --> LR
    INIT --> LOSS_CUR
    INIT --> LOSS_TOT
    INIT --> GRAD_SCALE
    INIT --> VALID_LOSS
    INIT --> EPOCH
```

### Logged Metrics

**Training Metrics** (logged every `log_interval=50` batches):
- `train/learning_rate`: Current learning rate from scheduler
- `train/current_loss`: Loss for current batch
- `train/tot_loss`: Exponentially weighted average loss
- `train/grad_scale`: Current gradient scale (FP16 only)
- `train/frames`: Number of frames in batch

**Validation Metrics** (logged per validation run):
- `train/valid_loss`: Total validation loss
- `train/valid_frames`: Total validation frames

**Epoch Tracking:**
- `train/epoch`: Current epoch number

**TensorBoard Directory Structure:**
```
exp_dir/
├── tensorboard/
│   └── events.out.tfevents.*
├── log/
│   └── log-train*
└── checkpoints...
```

**Sources:** [zipvoice/bin/train_zipvoice.py:892-895, 702-715]()

---

## Model Averaging

The training script maintains an averaged model (`model_avg`) that accumulates parameters over time:

**Update Formula:**
```python
model_avg = model * (average_period / batch_idx_train) 
          + model_avg * ((batch_idx_train - average_period) / batch_idx_train)
```

**Configuration:**
- Updated every `--average-period=200` batches (default)
- Only maintained on rank 0 in distributed training
- Stored in FP64 for numerical stability
- Saved alongside current model in checkpoints

**Purpose:**
- Reduces variance in model parameters
- Often provides better generalization than final checkpoint
- Used for checkpoint averaging in post-training (see [Checkpoint Averaging](#6.1))

**Sources:** [zipvoice/bin/train_zipvoice.py:274-283, 634-643, 932-934]()

---

## Checkpoint Saving Strategy

The training script uses multiple checkpoint saving strategies:

| Checkpoint Type | Filename Pattern | Save Condition | Purpose |
|----------------|------------------|----------------|---------|
| Periodic | `checkpoint-{batch_idx}.pt` | Every `save_every_n` batches | Regular backups during training |
| Epoch | `epoch-{epoch}.pt` | End of each epoch | Epoch-based checkpoints |
| Best train | `best-train-loss.pt` | New best training loss | Best training performance |
| Best valid | `best-valid-loss.pt` | New best validation loss | Best validation performance |
| Bad model | `bad-model-{rank}.pt` | Exception or low grad scale | Debugging failed training |

**Checkpoint Retention:**
- Periodic checkpoints: Keep only last `--keep-last-k=30` (default)
- Epoch checkpoints: All kept permanently
- Best checkpoints: Overwritten when new best found

**Checkpoint Contents:**
```python
{
    'model': model.state_dict(),
    'model_avg': model_avg.state_dict(),  # Rank 0 only
    'optimizer': optimizer.state_dict(),
    'scheduler': scheduler.state_dict(),
    'grad_scaler': scaler.state_dict(),
    'sampler': sampler.state_dict(),
    'params': params,  # Complete configuration
}
```

**Sources:** [zipvoice/bin/train_zipvoice.py:242-251, 649-665, 1084-1104]()

---

## Example Training Commands

### Single GPU Training
```bash
python3 -m zipvoice.bin.train_zipvoice \
    --world-size 1 \
    --use-fp16 1 \
    --num-epochs 11 \
    --max-duration 500 \
    --base-lr 0.02 \
    --model-config conf/zipvoice_base.json \
    --tokenizer emilia \
    --token-file data/tokens_emilia.txt \
    --dataset emilia \
    --exp-dir exp/zipvoice_single
```

### Multi-GPU DDP Training
```bash
python3 -m zipvoice.bin.train_zipvoice \
    --world-size 8 \
    --master-port 12356 \
    --use-fp16 1 \
    --num-epochs 11 \
    --max-duration 500 \
    --lr-hours 30000 \
    --model-config conf/zipvoice_base.json \
    --tokenizer emilia \
    --token-file data/tokens_emilia.txt \
    --dataset emilia \
    --exp-dir exp/zipvoice_ddp
```

### Fine-tuning from Checkpoint
```bash
python3 -m zipvoice.bin.train_zipvoice \
    --world-size 4 \
    --checkpoint exp/pretrained/epoch-10.pt \
    --finetune 1 \
    --base-lr 0.001 \
    --num-epochs 5 \
    --dataset custom \
    --train-manifest data/custom_train.jsonl.gz \
    --dev-manifest data/custom_dev.jsonl.gz \
    --exp-dir exp/zipvoice_finetune
```

**Sources:** [zipvoice/bin/train_zipvoice.py:19-36]()

---

## Configuration File Structure

The model configuration JSON file (e.g., `conf/zipvoice_base.json`) contains two main sections:

### Model Architecture Parameters
```json
{
  "model": {
    "d_model": 512,
    "n_heads": 8,
    "n_layers": 12,
    "kernel_size": 3,
    "dropout": 0.1,
    ...
  }
}
```

### Feature Extraction Parameters
```json
{
  "feature": {
    "sample_rate": 24000,
    "n_mels": 100,
    "hop_length": 256,
    "win_length": 1024,
    ...
  }
}
```

These parameters are merged into the main `params` object and used to initialize the `ZipVoice` model.

**Sources:** [zipvoice/bin/train_zipvoice.py:878-881, 920-923]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/train_zipvoice.py

</details>



This page documents the core training loop, loss computation, optimization, and scheduling mechanisms used to train ZipVoice models. It covers the flow matching loss function, the ScaledAdam optimizer, learning rate scheduling strategies, mixed precision training, and model averaging.

For information about training configuration parameters and distributed training setup, see [Training Configuration](#5.1). For checkpoint saving, loading, and resuming mechanisms, see [Checkpoint Management](#5.3).

---

## Overview

The training process is orchestrated by [zipvoice/bin/train_zipvoice.py](), which implements a standard PyTorch training loop with several optimizations:

- **Flow Matching Loss**: Trains the model to predict velocity fields in the flow matching framework
- **ScaledAdam Optimizer**: Custom optimizer with gradient clipping and per-parameter learning rates
- **Eden Scheduler**: Learning rate scheduler that adjusts based on training hours or epochs
- **Mixed Precision (FP16)**: Reduces memory usage and speeds up training on modern GPUs
- **Model Averaging**: Maintains an exponential moving average of model parameters for stability
- **Periodic Validation**: Evaluates model performance on validation set during training

**Sources**: [zipvoice/bin/train_zipvoice.py:1-1131]()

---

## Training Loop Architecture

The training process follows a nested loop structure: an outer epoch loop and an inner batch loop. The main entry point is the `run()` function, which calls `train_one_epoch()` for each training epoch.

### High-Level Training Flow

```mermaid
flowchart TD
    START["run() function<br/>[860-1111]"] --> SETUP["Setup:<br/>- Load model<br/>- Create optimizer<br/>- Create scheduler<br/>- Load data"]
    SETUP --> EPOCH_LOOP["Epoch Loop<br/>[1050-1105]"]
    
    EPOCH_LOOP --> TRAIN_EPOCH["train_one_epoch()<br/>[488-722]"]
    TRAIN_EPOCH --> BATCH_LOOP["Batch Loop<br/>[551-716]"]
    
    BATCH_LOOP --> PREPARE["prepare_input()<br/>Extract tokens & features"]
    PREPARE --> FWD["Forward Pass:<br/>compute_fbank_loss()"]
    FWD --> BWD["Backward Pass:<br/>scaler.scale(loss).backward()"]
    BWD --> OPT_STEP["Optimizer Step:<br/>scaler.step(optimizer)"]
    OPT_STEP --> SCHED["Scheduler Step:<br/>scheduler.step_batch()"]
    
    SCHED --> CHECKS{"Periodic Checks"}
    CHECKS -->|"batch_idx % save_every_n"| SAVE["Save Checkpoint"]
    CHECKS -->|"batch_idx % average_period"| AVG["Update model_avg"]
    CHECKS -->|"batch_idx % valid_interval"| VALID["Run Validation:<br/>compute_validation_loss()"]
    
    CHECKS --> MORE_BATCH{"More Batches?"}
    MORE_BATCH -->|Yes| BATCH_LOOP
    MORE_BATCH -->|No| SAVE_EPOCH["Save epoch-{N}.pt"]
    
    SAVE_EPOCH --> MORE_EPOCH{"More Epochs?"}
    MORE_EPOCH -->|Yes| EPOCH_LOOP
    MORE_EPOCH -->|No| END["Training Complete"]
```

**Sources**: [zipvoice/bin/train_zipvoice.py:488-722, 860-1111]()

---

## Flow Matching Loss Function

The core training objective is implemented in the `compute_fbank_loss()` function, which computes the flow matching loss for acoustic feature generation.

### Loss Computation Process

```mermaid
flowchart LR
    INPUT["Inputs:<br/>features (B,T,F)<br/>features_lens<br/>tokens"] --> NOISE["Generate Noise:<br/>noise = randn_like(features)"]
    NOISE --> TIME["Sample Time:<br/>t ~ U(0,1) for training<br/>t = linspace for validation"]
    
    TIME --> MODEL["Forward Pass:<br/>model(tokens, features,<br/>features_lens, noise, t,<br/>condition_drop_ratio)"]
    MODEL --> LOSS["Flow Matching Loss:<br/>MSE between predicted<br/>and target velocity"]
    
    LOSS --> TRACK["MetricsTracker:<br/>info['frames'] = num_frames<br/>info['loss'] = loss * num_frames"]
```

The model learns to predict velocity fields that transform noise into target features through a continuous time flow.

**Key Implementation Details:**

| Aspect | Training Mode | Validation Mode |
|--------|---------------|-----------------|
| Time Sampling | `t ~ Uniform(0, 1)` per sample | `t = linspace(0, 1)` deterministic |
| Gradient | Enabled (`is_training=True`) | Disabled (`is_training=False`) |
| Condition Dropout | Applied (`condition_drop_ratio`) | Applied |
| Purpose | Learn velocity field | Evaluate model |

**Sources**: [zipvoice/bin/train_zipvoice.py:425-485]()

### Code Reference

The loss computation happens in [zipvoice/bin/train_zipvoice.py:425-485]():

```python
def compute_fbank_loss(
    params: AttributeDict,
    model: Union[nn.Module, DDP],
    features: Tensor,        # Target acoustic features (B, T, F)
    features_lens: Tensor,   # Length of each utterance
    tokens: List[List[int]], # Text token sequences
    is_training: bool,
) -> Tuple[Tensor, MetricsTracker]:
```

The model forward pass is called at [zipvoice/bin/train_zipvoice.py:470-477]() with the flow matching parameters.

**Sources**: [zipvoice/bin/train_zipvoice.py:425-485]()

---

## ScaledAdam Optimizer

The training uses a custom `ScaledAdam` optimizer, which provides several advantages over standard Adam:

- **Gradient Clipping**: Built-in gradient clipping via `clipping_scale`
- **Per-Parameter Learning Rates**: Different layers can have different learning rates
- **Numerical Stability**: Better handling of gradient scales

### Optimizer Initialization

The optimizer is created in [zipvoice/bin/train_zipvoice.py:945-953]():

```python
optimizer = ScaledAdam(
    get_parameter_groups_with_lrs(
        model,
        lr=params.base_lr,
        include_names=True,
    ),
    lr=params.base_lr,  # Base learning rate
    clipping_scale=2.0, # Gradient clipping factor
)
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `base_lr` | 0.02 | Base learning rate for all parameters |
| `clipping_scale` | 2.0 | Gradient clipping threshold |
| `lr_batches` | 7500 | Number of batches for warmup |
| `lr_epochs` | 10 | Number of epochs for learning rate decay |
| `lr_hours` | 0 | Alternative: use training hours instead of epochs |

**Sources**: [zipvoice/bin/train_zipvoice.py:945-953, 166-193]()

---

## Learning Rate Scheduling

The system supports two learning rate scheduling strategies: **Eden scheduler** for standard training and **FixedLRScheduler** for fine-tuning.

### Scheduler Selection Logic

```mermaid
flowchart TD
    START{"Check Training Mode"} --> FINETUNE{"params.finetune?"}
    FINETUNE -->|Yes| FIXED["FixedLRScheduler<br/>Constant LR"]
    FINETUNE -->|No| CHECK_HOURS{"params.lr_hours > 0?"}
    
    CHECK_HOURS -->|Yes| EDEN_HOURS["Eden Scheduler<br/>Schedule by hours<br/>Eden(optimizer, lr_batches, lr_hours)"]
    CHECK_HOURS -->|No| EDEN_EPOCHS["Eden Scheduler<br/>Schedule by epochs<br/>Eden(optimizer, lr_batches, lr_epochs)"]
    
    FIXED --> STEP_LOGIC["Step Logic:<br/>No learning rate decay"]
    EDEN_HOURS --> STEP_HOURS["Step Logic:<br/>scheduler.step_epoch(hours)<br/>hours = batch_idx * duration * world_size / 3600"]
    EDEN_EPOCHS --> STEP_EPOCHS["Step Logic:<br/>scheduler.step_epoch(epoch - 1)<br/>at start of each epoch"]
```

**Sources**: [zipvoice/bin/train_zipvoice.py:957-962, 1053-1054, 616-622]()

### Eden Scheduler Implementation

The Eden scheduler adjusts the learning rate based on either:
1. **Training Hours**: Total GPU-hours of speech processed ([zipvoice/bin/train_zipvoice.py:616-622]())
2. **Training Epochs**: Number of complete passes through the dataset ([zipvoice/bin/train_zipvoice.py:1053-1054]())

The scheduler is called at two points in the training loop:
- **Per-Batch Step**: `scheduler.step_batch(params.batch_idx_train)` at [zipvoice/bin/train_zipvoice.py:614]()
- **Per-Epoch Step**: `scheduler.step_epoch(...)` at [zipvoice/bin/train_zipvoice.py:617-622, 1054]()

**Sources**: [zipvoice/bin/train_zipvoice.py:957-962, 614, 616-622, 1053-1054]()

---

## Mixed Precision Training

The training supports mixed precision (FP16) to reduce memory usage and accelerate computation on modern GPUs.

### Mixed Precision Components

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `GradScaler` | Scale gradients to prevent underflow | [zipvoice/bin/train_zipvoice.py:964]() |
| `torch_autocast` | Enable FP16 computation | [zipvoice/bin/train_zipvoice.py:600]() |
| Gradient Scale Management | Dynamically adjust scale factor | [zipvoice/bin/train_zipvoice.py:668-687]() |

### Training Step with Mixed Precision

The forward and backward passes use automatic mixed precision:

```mermaid
flowchart LR
    INPUT["Batch Data"] --> AUTOCAST["torch_autocast(dtype=float16)<br/>[600]"]
    AUTOCAST --> FWD["compute_fbank_loss()<br/>Forward in FP16"]
    FWD --> LOSS["loss (FP16)"]
    
    LOSS --> SCALE["scaler.scale(loss)<br/>[612]"]
    SCALE --> BWD["loss.backward()<br/>Gradients scaled"]
    BWD --> STEP["scaler.step(optimizer)<br/>[623]"]
    STEP --> UPDATE["scaler.update()<br/>Adjust scale factor [624]"]
```

**Sources**: [zipvoice/bin/train_zipvoice.py:600-625]()

### Gradient Scale Management

The gradient scaler is dynamically adjusted to maintain numerical stability:

```python
# At [668-687]()
if params.batch_idx_train % 100 == 0 and params.use_fp16:
    cur_grad_scale = scaler._scale.item()
    
    # Increase scale if too small
    if cur_grad_scale < 1024.0 or (
        cur_grad_scale < 4096.0 and params.batch_idx_train % 400 == 0
    ):
        scaler.update(cur_grad_scale * 2.0)
    
    # Warn if scale becomes dangerously small
    if cur_grad_scale < 0.01:
        logging.warning(f"Grad scale is small: {cur_grad_scale}")
    
    # Fail if scale is too small
    if cur_grad_scale < 1.0e-05:
        raise RuntimeError(f"grad_scale is too small: {cur_grad_scale}")
```

**Sources**: [zipvoice/bin/train_zipvoice.py:668-687]()

---

## Model Averaging

An exponential moving average of model parameters (`model_avg`) is maintained throughout training to improve generalization and reduce variance.

### Update Logic

The averaged model is updated periodically in [zipvoice/bin/train_zipvoice.py:636-643]():

```mermaid
flowchart LR
    CHECK{"batch_idx_train % average_period == 0?"} -->|Yes| UPDATE["update_averaged_model()"]
    CHECK -->|No| SKIP["Continue training"]
    
    UPDATE --> FORMULA["model_avg = model * (α) +<br/>model_avg * (1 - α)<br/>where α = average_period / batch_idx_train"]
```

**Configuration:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `average_period` | 200 | Update `model_avg` every N batches |

The averaging formula at each update:
```
α = average_period / batch_idx_train
model_avg = model * α + model_avg * (1 - α)
```

This gives more weight to recent parameters early in training and gradually increases the influence of historical parameters.

**Sources**: [zipvoice/bin/train_zipvoice.py:274-284, 636-643]()

---

## Validation During Training

The model is periodically evaluated on the validation set to monitor overfitting and track progress.

### Validation Trigger Logic

```mermaid
flowchart TD
    START{"Validation Check"} --> MODE{"valid_by_epoch?"}
    MODE -->|True| EPOCH_CHECK{"batch_idx == 0?"}
    MODE -->|False| BATCH_CHECK{"batch_idx_train % valid_interval == 0?"}
    
    EPOCH_CHECK -->|Yes| RUN_VALID["Run Validation"]
    EPOCH_CHECK -->|No| SKIP["Skip"]
    BATCH_CHECK -->|Yes| RUN_VALID
    BATCH_CHECK -->|No| SKIP
    
    RUN_VALID --> COMPUTE["compute_validation_loss()<br/>[724-766]"]
    COMPUTE --> METRICS["Return MetricsTracker:<br/>tot_loss, num_frames"]
    METRICS --> LOG["Log to TensorBoard<br/>& Console"]
    LOG --> TRACK["Update best_valid_loss<br/>if improved"]
```

**Sources**: [zipvoice/bin/train_zipvoice.py:559-585, 724-766]()

### Validation Loss Computation

The `compute_validation_loss()` function [zipvoice/bin/train_zipvoice.py:724-766]() performs inference on the validation set:

1. **Set model to eval mode**: `model.eval()`
2. **Iterate through validation batches**: Process each batch without gradient computation
3. **Compute loss**: Use `compute_fbank_loss()` with `is_training=False`
4. **Aggregate metrics**: Sum losses and frame counts across batches
5. **Distributed reduction**: Reduce metrics across GPUs if using DDP
6. **Track best loss**: Update `params.best_valid_loss` and `params.best_valid_epoch`

**Key Difference from Training Loss:**
- Time values `t` are sampled deterministically as `linspace(0, 1)` rather than randomly ([zipvoice/bin/train_zipvoice.py:463-467]())
- Gradients are disabled (`is_training=False`)
- No optimization step is performed

**Sources**: [zipvoice/bin/train_zipvoice.py:724-766]()

---

## Batch Processing Pipeline

Each training iteration processes a batch through the following pipeline:

```mermaid
flowchart TD
    BATCH["Batch from DataLoader"] --> PREPARE["prepare_input(batch)<br/>Extract tokens & features"]
    
    PREPARE --> TOKENS["tokens: List[List[int]]<br/>Text token sequences"]
    PREPARE --> FEATURES["features: Tensor (B,T,F)<br/>Acoustic features"]
    PREPARE --> LENS["features_lens: Tensor (B,)<br/>Frame counts"]
    
    TOKENS --> AUTOCAST["torch_autocast(float16)"]
    FEATURES --> AUTOCAST
    LENS --> AUTOCAST
    
    AUTOCAST --> LOSS_FN["compute_fbank_loss()<br/>[425-485]"]
    LOSS_FN --> LOSS["loss: Tensor<br/>info: MetricsTracker"]
    
    LOSS --> SCALE["scaler.scale(loss)"]
    SCALE --> BACKWARD[".backward()"]
    BACKWARD --> SCHED_STEP["scheduler.step_batch()"]
    SCHED_STEP --> OPT_STEP["scaler.step(optimizer)"]
    OPT_STEP --> SCALER_UPDATE["scaler.update()"]
    SCALER_UPDATE --> ZERO["optimizer.zero_grad()"]
```

**Sources**: [zipvoice/bin/train_zipvoice.py:589-625]()

---

## Training Statistics and Logging

Training progress is logged to both console and TensorBoard at regular intervals.

### Logged Metrics

**Training Metrics** (logged every `log_interval=50` batches):

| Metric | Source | Description |
|--------|--------|-------------|
| `loss` | `loss_info['loss']` | Current batch loss |
| `tot_loss` | `tot_loss['loss']` | Exponentially smoothed loss |
| `frames` | `loss_info['frames']` | Number of frames processed |
| `cur_lr` | `scheduler.get_last_lr()` | Current learning rate |
| `grad_scale` | `scaler._scale.item()` | Current gradient scale (if FP16) |

**Validation Metrics** (logged at validation intervals):

| Metric | Source | Description |
|--------|--------|-------------|
| `valid_loss` | `valid_info['loss']` | Validation set loss |
| `valid_frames` | `valid_info['frames']` | Validation frames processed |

### TensorBoard Integration

Metrics are written to TensorBoard at [zipvoice/bin/train_zipvoice.py:702-715]():

```python
tb_writer.add_scalar("train/learning_rate", cur_lr, params.batch_idx_train)
loss_info.write_summary(tb_writer, "train/current_", params.batch_idx_train)
tot_loss.write_summary(tb_writer, "train/tot_", params.batch_idx_train)
tb_writer.add_scalar("train/grad_scale", cur_grad_scale, params.batch_idx_train)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:689-715, 582-585]()

---

## Training Termination Conditions

Training can terminate under several conditions:

```mermaid
flowchart TD
    START["Training Loop"] --> CHECK{"Check Conditions"}
    
    CHECK --> ITERS{"params.num_iters > 0<br/>AND<br/>batch_idx_train > num_iters?"}
    CHECK --> EPOCHS{"cur_epoch > num_epochs?"}
    CHECK --> DIAG{"params.print_diagnostics<br/>AND<br/>batch_idx == 5?"}
    
    ITERS -->|Yes| STOP["Break training loop<br/>[666-667, 1077-1078]"]
    EPOCHS -->|Yes| STOP
    DIAG -->|Yes| PRINT["Print diagnostics<br/>and exit [631-632, 1080-1082]"]
    
    ITERS -->|No| CONTINUE["Continue training"]
    EPOCHS -->|No| CONTINUE
    DIAG -->|No| CONTINUE
```

**Priority Order:**
1. **Iteration limit**: If `num_iters > 0`, training stops after specified iterations regardless of epochs
2. **Epoch limit**: Training stops after `num_epochs` if `num_iters` is not set
3. **Diagnostics mode**: Early exit after 5 batches when `print_diagnostics=True`

**Sources**: [zipvoice/bin/train_zipvoice.py:631-632, 666-667, 876-877, 1077-1082]()

---

## Error Handling and Debugging

The training script includes several mechanisms for debugging and error recovery:

### Out of Memory (OOM) Scanning

Before training begins, the `scan_pessimistic_batches_for_oom()` function [zipvoice/bin/train_zipvoice.py:798-848]() can test whether the worst-case batches will cause OOM errors:

```python
if params.scan_oom:
    scan_pessimistic_batches_for_oom(
        model=model,
        train_dl=train_dl,
        optimizer=optimizer,
        params=params,
    )
```

This function uses Lhotse's `find_pessimistic_batches()` to identify batches with maximum:
- Total duration
- Total frames
- Maximum sequence length

**Sources**: [zipvoice/bin/train_zipvoice.py:798-848, 1040-1046]()

### Bad Model Checkpointing

If an exception occurs during training, the current model state is saved for debugging:

```python
# At [626-629]()
try:
    # Forward and backward pass
    ...
except Exception as e:
    logging.info(f"Caught exception : {e}.")
    save_bad_model()  # Save model state for debugging
    raise
```

**Sources**: [zipvoice/bin/train_zipvoice.py:538-549, 626-629]()

### Infinite Value Detection

When `inf_check=True`, hooks are registered to detect infinite or NaN values in activations and gradients:

```python
# At [987-988]()
if params.inf_check:
    register_inf_check_hooks(model)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:234-238, 987-988]()

### Diagnostic Mode

When `print_diagnostics=True`, the training runs for only 5 batches to collect activation statistics:

```python
# At [631-632]()
if params.print_diagnostics and batch_idx == 5:
    return  # Exit training loop early

# At [1080-1082]()
if params.print_diagnostics:
    diagnostic.print_diagnostics()
    break
```

**Sources**: [zipvoice/bin/train_zipvoice.py:220-224, 631-632, 981-985, 1080-1082]()

---

## Summary

The training process implements a robust pipeline with the following key components:

| Component | Implementation | Key Features |
|-----------|----------------|--------------|
| **Loss Function** | `compute_fbank_loss()` | Flow matching with time sampling |
| **Optimizer** | `ScaledAdam` | Gradient clipping, per-parameter LR |
| **Scheduler** | `Eden` or `FixedLRScheduler` | Hour-based or epoch-based decay |
| **Mixed Precision** | `GradScaler` + `torch_autocast` | Dynamic scale adjustment |
| **Model Averaging** | `update_averaged_model()` | Exponential moving average |
| **Validation** | `compute_validation_loss()` | Periodic evaluation |
| **Checkpointing** | See [Checkpoint Management](#5.3) | Periodic and epoch-end saves |

**Sources**: [zipvoice/bin/train_zipvoice.py:1-1131]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/generate_averaged_model.py
- zipvoice/bin/train_zipvoice.py

</details>



This page describes the checkpoint management system used during ZipVoice model training. Checkpoints enable pausing and resuming training, model recovery, and averaging across training iterations for improved stability. For post-training checkpoint averaging to create production models, see [Checkpoint Averaging](#6.1).

---

## Overview

The training script [zipvoice/bin/train_zipvoice.py]() implements a comprehensive checkpoint management system that handles:

- **Periodic saving** during training at configurable intervals
- **Epoch-based checkpoints** at the end of each training epoch  
- **Best model tracking** based on training and validation loss
- **Checkpoint averaging** for model stabilization
- **Retention policies** to manage disk space
- **Resume capability** to continue interrupted training

All checkpoints are stored in the experiment directory specified by `--exp-dir` (default: `exp/zipvoice`).

**Sources:** [zipvoice/bin/train_zipvoice.py:1-1131]()

---

## Checkpoint Types and File Naming

The system creates several types of checkpoint files with distinct naming conventions:

| Checkpoint Type | File Pattern | Description | Saved When |
|----------------|--------------|-------------|------------|
| **Epoch Checkpoint** | `epoch-{N}.pt` | Full checkpoint at epoch end | End of each epoch |
| **Iteration Checkpoint** | `checkpoint-{batch_idx}.pt` | Periodic checkpoint during epoch | Every `save_every_n` batches |
| **Best Training Loss** | `best-train-loss.pt` | Best training loss model | When new best train loss achieved |
| **Best Validation Loss** | `best-valid-loss.pt` | Best validation loss model | When new best valid loss achieved |
| **Averaged Checkpoint** | `epoch-{N}-avg-{K}.pt` or `iter-{N}-avg-{K}.pt` | Post-training averaged model | Created by `generate_averaged_model.py` |
| **Bad Model Debug** | `bad-model-{rank}.pt` | Debugging checkpoint on error | When training exception occurs |

**Sources:** [zipvoice/bin/train_zipvoice.py:1084-1104, 242-251, 538-549]()

---

## Checkpoint File Structure

Each checkpoint file is a PyTorch `.pt` file containing a dictionary with the following state information:

```mermaid
graph TB
    CKPT["Checkpoint File<br/>(epoch-N.pt)"]
    
    MODEL["model<br/>Model state_dict"]
    MODEL_AVG["model_avg<br/>Averaged model state_dict"]
    OPTIMIZER["optimizer<br/>Optimizer state_dict"]
    SCHEDULER["scheduler<br/>LR scheduler state_dict"]
    SCALER["grad_scaler<br/>GradScaler state_dict"]
    SAMPLER["sampler<br/>Data sampler state"]
    PARAMS["params<br/>Training parameters"]
    
    CKPT --> MODEL
    CKPT --> MODEL_AVG
    CKPT --> OPTIMIZER
    CKPT --> SCHEDULER
    CKPT --> SCALER
    CKPT --> SAMPLER
    CKPT --> PARAMS
    
    PARAMS --> BATCH_IDX["batch_idx_train"]
    PARAMS --> EPOCH["cur_epoch"]
    PARAMS --> BEST_TRAIN["best_train_loss/epoch"]
    PARAMS --> BEST_VALID["best_valid_loss/epoch"]
```

The `params` dictionary includes critical training state:
- `batch_idx_train`: Total batches processed across all epochs
- `cur_epoch`: Current epoch number
- `best_train_loss`, `best_train_epoch`: Best training metrics
- `best_valid_loss`, `best_valid_epoch`: Best validation metrics

**Sources:** [zipvoice/utils/checkpoint.py]() (referenced by imports in [zipvoice/bin/train_zipvoice.py:67-74]())

---

## Saving Checkpoints During Training

The training script saves checkpoints at multiple points using different mechanisms:

```mermaid
flowchart TD
    START["Training Loop<br/>train_one_epoch()"]
    
    CHECK_ITER{"batch_idx_train %<br/>save_every_n == 0?"}
    CHECK_EPOCH{"End of epoch?"}
    CHECK_BEST_TRAIN{"New best<br/>train loss?"}
    CHECK_BEST_VALID{"New best<br/>valid loss?"}
    
    SAVE_ITER["save_checkpoint_with_global_batch_idx()<br/>checkpoint-{batch_idx}.pt"]
    SAVE_EPOCH["save_checkpoint()<br/>epoch-{N}.pt"]
    COPY_TRAIN["Copy to<br/>best-train-loss.pt"]
    COPY_VALID["Copy to<br/>best-valid-loss.pt"]
    
    CLEANUP["remove_checkpoints()<br/>Keep last K checkpoints"]
    
    START --> CHECK_ITER
    CHECK_ITER -->|Yes| SAVE_ITER
    SAVE_ITER --> CLEANUP
    
    START --> CHECK_EPOCH
    CHECK_EPOCH -->|Yes| SAVE_EPOCH
    
    SAVE_EPOCH --> CHECK_BEST_TRAIN
    CHECK_BEST_TRAIN -->|Yes| COPY_TRAIN
    
    SAVE_EPOCH --> CHECK_BEST_VALID
    CHECK_BEST_VALID -->|Yes| COPY_VALID
```

### Periodic Iteration Checkpoints

Saved every `--save-every-n` batches (default: 5000):

```python
# Configuration in train_zipvoice.py
--save-every-n: 5000  # Save every 5000 batches
--keep-last-k: 30     # Retain last 30 iteration checkpoints
```

**Implementation:** [zipvoice/bin/train_zipvoice.py:645-665]()

### Epoch Checkpoints

Saved at the end of each epoch, always retained (not subject to `keep_last_k` cleanup):

**Implementation:** [zipvoice/bin/train_zipvoice.py:1084-1095]()

### Best Model Checkpoints

Automatically copied when new best losses are achieved:

**Implementation:** [zipvoice/bin/train_zipvoice.py:1097-1104]()

**Sources:** [zipvoice/bin/train_zipvoice.py:488-722, 1050-1106]()

---

## Model Averaging During Training

The training script maintains a running exponential moving average (EMA) of model parameters in `model_avg`:

```mermaid
graph LR
    MODEL["Current Model<br/>model"]
    MODEL_AVG["Averaged Model<br/>model_avg<br/>(float64)"]
    
    UPDATE["update_averaged_model()<br/>Every average_period batches"]
    
    MODEL -->|"weight * (period / batch_idx)"| UPDATE
    MODEL_AVG -->|"weight * ((batch_idx - period) / batch_idx)"| UPDATE
    UPDATE --> MODEL_AVG
```

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--average-period` | 200 | Update `model_avg` every N batches |
| Precision | float64 | `model_avg` uses double precision for numerical stability |

### Update Formula

At each update interval:
```
model_avg = model * (average_period / batch_idx_train) 
          + model_avg * ((batch_idx_train - average_period) / batch_idx_train)
```

This creates a weighted average that increasingly favors the accumulated average as training progresses.

**Implementation:** [zipvoice/bin/train_zipvoice.py:634-643, 274-284, 932-934]()

**Sources:** [zipvoice/bin/train_zipvoice.py:274-284, 634-643, 932-934]()

---

## Loading and Resuming Training

### Loading Pre-trained Models

To start training from a pre-trained checkpoint:

```bash
python -m zipvoice.bin.train_zipvoice \
    --checkpoint path/to/pretrained-model.pt \
    --exp-dir exp/finetuned
```

Only the model weights are loaded; optimizer and scheduler states are initialized fresh.

**Implementation:** [zipvoice/bin/train_zipvoice.py:925-927]()

### Resuming Interrupted Training

To resume from a specific epoch:

```bash
python -m zipvoice.bin.train_zipvoice \
    --start-epoch 8 \
    --exp-dir exp/zipvoice
```

This loads `exp/zipvoice/epoch-7.pt` and resumes from epoch 8, restoring:
- Model weights (`model` and `model_avg`)
- Optimizer state (momentum, learning rates per parameter)
- Scheduler state (learning rate schedule position)
- GradScaler state (FP16 loss scaling factor)
- Training counters (`batch_idx_train`, best losses)

**Implementation:** [zipvoice/bin/train_zipvoice.py:936-979]()

### Resume Checkpoint Selection

```mermaid
flowchart TD
    START{"start_epoch > 1?"}
    LOAD_PREV["Load epoch-{start_epoch-1}.pt"]
    
    CHECK_MODEL["Load model state_dict"]
    CHECK_AVG["Load model_avg state_dict"]
    CHECK_OPT{"optimizer in<br/>checkpoint?"}
    CHECK_SCHED{"scheduler in<br/>checkpoint?"}
    CHECK_SCALER{"grad_scaler in<br/>checkpoint?"}
    
    LOAD_OPT["Load optimizer state_dict"]
    LOAD_SCHED["Load scheduler state_dict"]
    LOAD_SCALER["Load scaler state_dict"]
    
    INIT_FRESH["Initialize optimizer,<br/>scheduler, scaler fresh"]
    CONTINUE["Continue training<br/>from start_epoch"]
    
    START -->|No| INIT_FRESH
    START -->|Yes| LOAD_PREV
    
    LOAD_PREV --> CHECK_MODEL
    LOAD_PREV --> CHECK_AVG
    
    CHECK_MODEL --> CHECK_OPT
    CHECK_OPT -->|Yes| LOAD_OPT
    CHECK_OPT -->|No| INIT_FRESH
    
    LOAD_OPT --> CHECK_SCHED
    CHECK_SCHED -->|Yes| LOAD_SCHED
    CHECK_SCHED -->|No| INIT_FRESH
    
    LOAD_SCHED --> CHECK_SCALER
    CHECK_SCALER -->|Yes| LOAD_SCALER
    CHECK_SCALER -->|No| INIT_FRESH
    
    LOAD_SCALER --> CONTINUE
    INIT_FRESH --> CONTINUE
```

**Sources:** [zipvoice/bin/train_zipvoice.py:136-154, 936-979]()

---

## Checkpoint Retention and Cleanup

### Retention Policy

The system implements automatic cleanup of iteration checkpoints to manage disk space:

```python
# Configuration
--keep-last-k: 30  # Keep only last 30 iteration checkpoints
```

**Retention Rules:**

| Checkpoint Type | Retention Policy |
|----------------|------------------|
| `checkpoint-{batch_idx}.pt` | Keep last K (default 30), older ones deleted |
| `epoch-{N}.pt` | **Always retained**, never auto-deleted |
| `best-train-loss.pt` | Always retained |
| `best-valid-loss.pt` | Always retained |

### Cleanup Process

```mermaid
sequenceDiagram
    participant Train as Training Loop
    participant Save as save_checkpoint_with_global_batch_idx()
    participant Remove as remove_checkpoints()
    participant Disk as Filesystem
    
    Train->>Save: Save checkpoint-{batch_idx}.pt
    Save->>Disk: Write checkpoint file
    Train->>Remove: Cleanup (keep_last_k=30)
    Remove->>Disk: List checkpoint-*.pt files
    Disk-->>Remove: All checkpoint files
    Remove->>Remove: Sort by batch_idx
    Remove->>Remove: Keep last 30
    Remove->>Disk: Delete older checkpoints
```

**Implementation:** [zipvoice/bin/train_zipvoice.py:661-665, 263-271]()

**Sources:** [zipvoice/bin/train_zipvoice.py:242-271, 661-665]()

---

## Post-Training Checkpoint Averaging

For production deployment, multiple checkpoints can be averaged to improve model stability and generalization. This is performed using a separate script after training completes.

### Usage Example

```bash
# Average last 4 checkpoints around epoch 11
python -m zipvoice.bin.generate_averaged_model \
    --epoch 11 \
    --avg 4 \
    --model-name zipvoice \
    --exp-dir exp/zipvoice
```

This creates `exp/zipvoice/epoch-11-avg-4.pt` by averaging checkpoints from epochs 8-11 (excluding epoch 7).

### Averaging Process

```mermaid
flowchart LR
    E7["epoch-7.pt<br/>(excluded)"]
    E8["epoch-8.pt"]
    E9["epoch-9.pt"]
    E10["epoch-10.pt"]
    E11["epoch-11.pt"]
    
    AVG["average_checkpoints_with_averaged_model()<br/>Weighted average of parameters"]
    
    OUTPUT["epoch-11-avg-4.pt<br/>Averaged checkpoint"]
    
    E7 -.->|start| AVG
    E8 --> AVG
    E9 --> AVG
    E10 --> AVG
    E11 -->|end| AVG
    
    AVG --> OUTPUT
```

### Iteration-Based Averaging

For training with `--num-iters`, use iteration checkpoints:

```bash
python -m zipvoice.bin.generate_averaged_model \
    --iter 50000 \
    --avg 10 \
    --model-name zipvoice_distill \
    --exp-dir exp/distill
```

This creates `exp/distill/iter-50000-avg-10.pt`.

### Supported Model Types

The averaging script supports all model variants via `--model-name`:
- `zipvoice`: Base ZipVoice model
- `zipvoice_distill`: Distilled model (faster inference)
- `zipvoice_dialog`: Dialog mono model
- `zipvoice_dialog_stereo`: Dialog stereo model

**Implementation:** [zipvoice/bin/generate_averaged_model.py:1-229]()

**Sources:** [zipvoice/bin/generate_averaged_model.py:1-229]()

---

## Checkpoint Management Best Practices

### During Training

1. **Set appropriate save frequency**: Balance between checkpoint overhead and recovery granularity
   ```bash
   --save-every-n 5000  # For ~500-hour datasets
   --save-every-n 1000  # For smaller datasets or faster iteration
   ```

2. **Manage disk space**: Adjust retention based on available storage
   ```bash
   --keep-last-k 30     # ~150 GB for large models
   --keep-last-k 10     # Reduce if storage constrained
   ```

3. **Monitor averaged model**: The `model_avg` checkpoint often performs better than the final `model` checkpoint

4. **Use validation-based selection**: `best-valid-loss.pt` typically generalizes better than `best-train-loss.pt`

### For Production Deployment

1. **Average multiple checkpoints**: Improves stability over single checkpoint
   ```bash
   --avg 4  # Common choice: average 4 consecutive checkpoints
   ```

2. **Choose stable region**: Average from late training when loss has plateaued

3. **Test before deployment**: Validate averaged checkpoint on held-out test set

4. **Keep source checkpoints**: Retain original epoch checkpoints used in averaging for reproducibility

### Error Recovery

When training crashes:

1. Resume from last epoch checkpoint:
   ```bash
   --start-epoch N  # where N is last completed epoch + 1
   ```

2. If epoch checkpoint is corrupted, use iteration checkpoint:
   ```bash
   # Manually rename checkpoint-{batch_idx}.pt to epoch-{N}.pt
   # Then resume with --start-epoch N+1
   ```

3. Check `bad-model-{rank}.pt` files for debugging training instabilities

**Sources:** [zipvoice/bin/train_zipvoice.py:242-284, 538-549, 645-665, 1084-1106](), [zipvoice/bin/generate_averaged_model.py:1-229]()

---

# Page: Model Optimization and Export

# Model Optimization and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/generate_averaged_model.py
- zipvoice/bin/onnx_export.py
- zipvoice/bin/tensorrt_export.py

</details>



This section covers post-training optimization techniques for deploying ZipVoice models in production environments. After training completes (see [Training](#5)), models can be optimized through checkpoint averaging, exported to cross-platform formats (ONNX), or accelerated for NVIDIA GPUs (TensorRT). For training configuration and checkpoint management during training, see [Checkpoint Management](#5.3). For using these optimized models at inference time, see [Command-Line Inference](#3.2).

## Overview

The optimization pipeline transforms trained PyTorch checkpoints into production-ready formats through three optional stages:

```mermaid
graph LR
    CKPT["Training Checkpoints<br/>epoch-N.pt"]
    AVG["generate_averaged_model.py<br/>Checkpoint Averaging"]
    SCALED["Averaged Model<br/>epoch-N-avg-M.pt"]
    
    ONNX["onnx_export.py<br/>ONNX Export"]
    ONNX_FILES["text_encoder.onnx<br/>fm_decoder.onnx<br/>*_int8.onnx"]
    
    TRT["tensorrt_export.py<br/>TensorRT Optimization"]
    TRT_FILE["fm_decoder.fp16.plan"]
    
    CKPT --> AVG
    AVG --> SCALED
    SCALED --> ONNX
    SCALED --> TRT
    ONNX --> ONNX_FILES
    TRT --> TRT_FILE
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:1-230](), [zipvoice/bin/onnx_export.py:1-430](), [zipvoice/bin/tensorrt_export.py:1-383]()

### Optimization Stages Comparison

| Stage | Output Format | Target Platform | Speed Gain | Model Size | Use Case |
|-------|---------------|-----------------|------------|------------|----------|
| Checkpoint Averaging | PyTorch (.pt) | Any | Stability only | No change | Improve generalization |
| ONNX Export | ONNX (.onnx) | Cross-platform | ~1.2-1.5x | No change | CPU/non-NVIDIA GPU |
| ONNX INT8 Quantization | ONNX (.onnx) | Cross-platform | ~1.5-2x | ~4x smaller | Resource-constrained |
| TensorRT Export | TensorRT (.plan) | NVIDIA GPU | ~2-3x | Optimized | Production GPU inference |

**Sources:** [zipvoice/bin/onnx_export.py:403-419](), [zipvoice/bin/tensorrt_export.py:134-188]()

---

## Checkpoint Averaging

Checkpoint averaging improves model stability and generalization by averaging parameters from multiple consecutive training checkpoints. This technique reduces overfitting to individual checkpoint noise and often improves inference quality without retraining.

### Usage

```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 11 \
    --avg 4 \
    --model-name zipvoice \
    --exp-dir exp/zipvoice
```

This averages checkpoints from epoch 7 (excluded) to epoch 11 (included), producing `epoch-11-avg-4.pt`.

**Sources:** [zipvoice/bin/generate_averaged_model.py:18-30]()

### Command-Line Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--epoch` | int | 11 | Final epoch checkpoint to include in averaging |
| `--avg` | int | 4 | Number of consecutive checkpoints to average |
| `--iter` | int | 0 | Use iteration checkpoints instead of epoch checkpoints (if > 0) |
| `--exp-dir` | str | exp/zipvoice | Experiment directory containing checkpoints |
| `--model-name` | str | zipvoice | Model architecture: `zipvoice`, `zipvoice_distill`, `zipvoice_dialog`, `zipvoice_dialog_stereo` |

**Sources:** [zipvoice/bin/generate_averaged_model.py:50-103]()

### Implementation Details

```mermaid
graph TB
    INPUT["Input Parameters<br/>epoch, avg, exp_dir"]
    FIND["find_checkpoints()<br/>Locate checkpoint files"]
    CKPTS["Checkpoint List<br/>epoch-7.pt to epoch-11.pt"]
    
    LOAD_CONFIG["Load model.json<br/>Load tokens.txt"]
    CREATE["Create Model Instance<br/>ZipVoice/ZipVoiceDistill/<br/>ZipVoiceDialog"]
    
    AVG_FUNC["average_checkpoints_with_averaged_model()<br/>Average state_dict parameters"]
    LOAD_STATE["model.load_state_dict()"]
    
    SAVE["torch.save()<br/>Save averaged model"]
    OUTPUT["epoch-11-avg-4.pt"]
    
    INPUT --> FIND
    FIND --> CKPTS
    CKPTS --> AVG_FUNC
    
    INPUT --> LOAD_CONFIG
    LOAD_CONFIG --> CREATE
    CREATE --> LOAD_STATE
    
    AVG_FUNC --> LOAD_STATE
    LOAD_STATE --> SAVE
    SAVE --> OUTPUT
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:106-223]()

The script follows this workflow:

1. **Checkpoint Discovery** ([zipvoice/bin/generate_averaged_model.py:164-177]()): Uses `find_checkpoints()` to locate consecutive checkpoints in the experiment directory
2. **Model Initialization** ([zipvoice/bin/generate_averaged_model.py:114-162]()): Loads `model.json` configuration and creates model instance matching the specified architecture
3. **Parameter Averaging** ([zipvoice/bin/generate_averaged_model.py:184-210]()): Calls `average_checkpoints_with_averaged_model()` to compute element-wise mean of state dictionaries
4. **State Loading** ([zipvoice/bin/generate_averaged_model.py:184-210]()): Loads averaged parameters into model with `strict=True` validation
5. **Output Saving** ([zipvoice/bin/generate_averaged_model.py:211-217]()): Saves averaged model as `{"model": state_dict}`

### Averaging Algorithm

The averaging process operates on PyTorch state dictionaries, computing the element-wise mean across all parameters:

```
averaged_params[key] = mean(checkpoint_i[key] for i in range(start, end))
```

This is performed by the `average_checkpoints_with_averaged_model()` utility function imported from `zipvoice.utils.checkpoint`.

**Sources:** [zipvoice/bin/generate_averaged_model.py:43-46](), [zipvoice/bin/generate_averaged_model.py:184-210]()

### Supported Model Types

The script supports all four ZipVoice model variants by dynamically instantiating the correct class:

- **zipvoice**: Base model with 16-step inference ([zipvoice/bin/generate_averaged_model.py:141-145]())
- **zipvoice_distill**: Distilled model with 8-step inference ([zipvoice/bin/generate_averaged_model.py:146-150]())
- **zipvoice_dialog**: Mono dialog model ([zipvoice/bin/generate_averaged_model.py:151-155]())
- **zipvoice_dialog_stereo**: Stereo dialog model ([zipvoice/bin/generate_averaged_model.py:156-160]())

Each model type requires specific tokenizer configuration fields (e.g., dialog models need `spk_a_id` and `spk_b_id` tokens).

**Sources:** [zipvoice/bin/generate_averaged_model.py:39-41](), [zipvoice/bin/generate_averaged_model.py:117-131]()

---

## ONNX Export

ONNX (Open Neural Network Exchange) export enables cross-platform deployment on CPU, non-NVIDIA GPUs, and edge devices. The ZipVoice model is split into two separate ONNX models for efficient inference: a text encoder and a flow-matching decoder.

### Usage

```bash
python3 -m zipvoice.bin.onnx_export \
    --model-name zipvoice \
    --model-dir exp/zipvoice \
    --checkpoint-name epoch-11-avg-4.pt \
    --onnx-model-dir exp/zipvoice
```

This generates four ONNX files:
- `text_encoder.onnx` - Standard precision text encoder
- `fm_decoder.onnx` - Standard precision flow-matching decoder
- `text_encoder_int8.onnx` - INT8 quantized text encoder
- `fm_decoder_int8.onnx` - INT8 quantized flow-matching decoder

**Sources:** [zipvoice/bin/onnx_export.py:18-32]()

### Command-Line Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | zipvoice | Model variant: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | None | Directory containing checkpoint, model.json, tokens.txt |
| `--checkpoint-name` | str | model.pt | Checkpoint filename to export |
| `--onnx-model-dir` | str | exp | Output directory for ONNX models |

**Sources:** [zipvoice/bin/onnx_export.py:55-91]()

### Two-Stage Export Architecture

```mermaid
graph TB
    PYTORCH["PyTorch ZipVoice Model<br/>epoch-11-avg-4.pt"]
    
    subgraph "Model Components"
        EMBED["embed<br/>Token Embeddings"]
        TEXT_ENC["text_encoder<br/>Zipformer Blocks"]
        FM_DEC["fm_decoder<br/>Flow Matching Decoder"]
    end
    
    WRAP_TEXT["OnnxTextModel<br/>Wrapper Class"]
    WRAP_FM["OnnxFlowMatchingModel<br/>Wrapper Class"]
    
    EXPORT_TEXT["export_text_encoder()<br/>torch.onnx.export()"]
    EXPORT_FM["export_fm_decoder()<br/>torch.onnx.export()"]
    
    TEXT_ONNX["text_encoder.onnx<br/>Inputs: tokens, prompt_tokens,<br/>prompt_features_len, speed<br/>Outputs: text_condition"]
    FM_ONNX["fm_decoder.onnx<br/>Inputs: t, x, text_condition,<br/>speech_condition, guidance_scale<br/>Outputs: v"]
    
    PYTORCH --> EMBED
    PYTORCH --> TEXT_ENC
    PYTORCH --> FM_DEC
    
    EMBED --> WRAP_TEXT
    TEXT_ENC --> WRAP_TEXT
    FM_DEC --> WRAP_FM
    
    WRAP_TEXT --> EXPORT_TEXT
    WRAP_FM --> EXPORT_FM
    
    EXPORT_TEXT --> TEXT_ONNX
    EXPORT_FM --> FM_ONNX
```

**Sources:** [zipvoice/bin/onnx_export.py:112-217](), [zipvoice/bin/onnx_export.py:219-327]()

### Text Encoder Export

The `OnnxTextModel` wrapper extracts text encoding functionality from the full model:

**Class Definition** ([zipvoice/bin/onnx_export.py:112-118]()):
```python
class OnnxTextModel(nn.Module):
    def __init__(self, model: nn.Module):
        self.embed = model.embed
        self.text_encoder = model.text_encoder
        self.pad_id = model.pad_id
```

**Forward Pass Logic** ([zipvoice/bin/onnx_export.py:120-166]()):
1. Concatenates prompt tokens and target tokens
2. Adds padding token at the end
3. Runs through token embeddings and text encoder
4. Computes features length based on prompt duration and speed
5. Expands token embeddings to match target duration
6. Returns `text_condition` tensor

**Dynamic Axes** ([zipvoice/bin/onnx_export.py:249-253]()):
- `tokens`: Dynamic batch (N) and sequence length (T)
- `prompt_tokens`: Dynamic batch (N) and sequence length (T)
- `text_condition`: Dynamic batch (N) and sequence length (T)

**Sources:** [zipvoice/bin/onnx_export.py:112-267]()

### Flow-Matching Decoder Export

The `OnnxFlowMatchingModel` wrapper handles the denoising process:

**Class Definition** ([zipvoice/bin/onnx_export.py:169-177]()):
```python
class OnnxFlowMatchingModel(nn.Module):
    def __init__(self, model: nn.Module, distill: bool = False):
        self.distill = distill
        self.fm_decoder = model.fm_decoder
        self.model_func = getattr(model, "forward_fm_decoder")
        self.feat_dim = model.feat_dim
```

**Guidance Scale Implementation** ([zipvoice/bin/onnx_export.py:179-216]()):

For **non-distilled models** (ZipVoice):
- Doubles batch size for conditional and unconditional passes
- Computes classifier-free guidance manually: `v = (1 + scale) * cond - scale * uncond`
- Applies adaptive guidance based on timestep `t`

For **distilled models** (ZipVoice-Distill):
- Uses single-pass guidance built into the model
- Directly applies guidance scale parameter

**Dynamic Axes** ([zipvoice/bin/onnx_export.py:304-309]()):
- `x`, `text_condition`, `speech_condition`, `v`: Dynamic batch (N) and time (T)

**Sources:** [zipvoice/bin/onnx_export.py:169-327]()

### Scaling Conversion

Before export, all `ScaledLinear` and `ScaledConv1d` layers are converted to standard PyTorch layers:

```python
convert_scaled_to_non_scaled(model, inplace=True, is_onnx=True)
```

This function ([zipvoice/bin/onnx_export.py:380]()) replaces scaled operations with equivalent standard operations, ensuring ONNX compatibility. The `is_onnx=True` flag applies ONNX-specific transformations.

**Sources:** [zipvoice/bin/onnx_export.py:52](), [zipvoice/bin/onnx_export.py:380]()

### INT8 Quantization

After exporting FP32 ONNX models, the script automatically generates INT8 quantized versions:

**Quantization Process** ([zipvoice/bin/onnx_export.py:403-419]()):
```python
quantize_dynamic(
    model_input=text_encoder_file,
    model_output=text_encoder_int8_file,
    op_types_to_quantize=["MatMul"],
    weight_type=QuantType.QInt8,
)
```

**Benefits:**
- Reduces model size by ~4x
- Speeds up inference by ~1.5-2x on CPU
- Minimal quality degradation (typically < 1% MOS difference)

**Quantization Target:** Only `MatMul` operations are quantized, leaving other operations in FP32 for better accuracy-performance balance.

**Sources:** [zipvoice/bin/onnx_export.py:44](), [zipvoice/bin/onnx_export.py:403-419]()

### ONNX Metadata

Each exported ONNX model includes metadata for runtime configuration:

**Text Encoder Metadata** ([zipvoice/bin/onnx_export.py:256-264]()):
```python
meta_data = {
    "version": "1",
    "model_author": "k2-fsa",
    "comment": "ZipVoice text encoder",
    "use_espeak": "1",
    "use_pinyin": "1",
}
```

**FM Decoder Metadata** ([zipvoice/bin/onnx_export.py:312-323]()):
```python
meta_data = {
    "version": "1",
    "model_author": "k2-fsa",
    "comment": "ZipVoice flow-matching decoder",
    "feat_dim": "300",
    "sample_rate": "24000",
    "n_fft": "1024",
    "hop_length": "256",
    "window_length": "1024",
    "num_mels": "100",
}
```

Metadata is embedded using `onnx.ModelProto.metadata_props` ([zipvoice/bin/onnx_export.py:94-109]()).

**Sources:** [zipvoice/bin/onnx_export.py:94-109](), [zipvoice/bin/onnx_export.py:256-264](), [zipvoice/bin/onnx_export.py:312-323]()

### ONNX Inference Integration

The exported ONNX models are used by `infer_zipvoice_onnx.py` for cross-platform inference. See [ONNX Runtime Inference](#3.2.3) for usage details.

**Sources:** [zipvoice/bin/onnx_export.py:1-430]()

---

## TensorRT Export

TensorRT optimization provides maximum inference speed on NVIDIA GPUs through kernel fusion, layer optimization, and precision calibration. The export targets the flow-matching decoder, which is the computational bottleneck during inference.

### Usage

```bash
python3 -m zipvoice.bin.tensorrt_export \
    --model-name zipvoice_distill \
    --model-dir models/zipvoice_distill \
    --checkpoint-name model.pt \
    --trt-engine-file-name fm_decoder.fp16.max_batch_4.plan \
    --tensorrt-model-dir models/zipvoice_distill_trt
```

This generates:
- `fm_decoder.onnx` - Intermediate ONNX file
- `fm_decoder.fp16.max_batch_4.plan` - Optimized TensorRT engine

**Sources:** [zipvoice/bin/tensorrt_export.py:19-34]()

### Command-Line Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | zipvoice | Model variant: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | None | Directory containing checkpoint, model.json, tokens.txt |
| `--checkpoint-name` | str | model.pt | Checkpoint filename to export |
| `--tensorrt-model-dir` | str | exp | Output directory for TensorRT engine |
| `--trt-engine-file-name` | str | None | Name for TensorRT engine file (.plan) |
| `--max-batch-size` | int | 4 | Maximum batch size for dynamic batching |

**Sources:** [zipvoice/bin/tensorrt_export.py:190-240]()

### TensorRT Optimization Pipeline

```mermaid
graph TB
    PYTORCH["PyTorch Checkpoint<br/>model.pt"]
    
    SCALE_CONV["convert_scaled_to_non_scaled()<br/>Replace ScaledLinear/ScaledConv1d"]
    
    ONNX_EXP["export_onnx_fm_decoder()<br/>Export to ONNX format"]
    ONNX_FILE["fm_decoder.onnx<br/>Intermediate ONNX"]
    
    TRT_BUILD["convert_onnx_to_trt()<br/>Build TensorRT Engine"]
    
    subgraph "TensorRT Optimization"
        PROFILE["Create Optimization Profile<br/>min/opt/max shapes"]
        FP16["Set FP16 Precision Flag"]
        FUSE["Kernel Fusion"]
        MEMORY["Memory Pool Configuration"]
    end
    
    TRT_ENGINE["fm_decoder.fp16.plan<br/>TensorRT Engine"]
    
    PYTORCH --> SCALE_CONV
    SCALE_CONV --> ONNX_EXP
    ONNX_EXP --> ONNX_FILE
    
    ONNX_FILE --> TRT_BUILD
    TRT_BUILD --> PROFILE
    PROFILE --> FP16
    FP16 --> FUSE
    FUSE --> MEMORY
    MEMORY --> TRT_ENGINE
```

**Sources:** [zipvoice/bin/tensorrt_export.py:300-374]()

### Dynamic Batch Configuration

TensorRT engines are built with dynamic shape profiles supporting variable batch sizes and sequence lengths:

**Shape Configuration** ([zipvoice/bin/tensorrt_export.py:112-131]()):
```python
def get_trt_kwargs_dynamic_batch(
    min_batch_size: int = 1,
    opt_batch_size: int = 2,
    max_batch_size: int = 4,
) -> Dict:
    feat_dim = 300
    min_seq_len = 100
    opt_seq_len = 200
    max_seq_len = 3000
    
    min_shape = [(min_batch_size, min_seq_len, feat_dim), ...]
    opt_shape = [(opt_batch_size, opt_seq_len, feat_dim), ...]
    max_shape = [(max_batch_size, max_seq_len, feat_dim), ...]
```

**Input Dimensions:**
- **Batch size:** 1 (min) → 2 (optimal) → 4 (max)
- **Sequence length:** 100 (min) → 200 (optimal) → 3000 (max)
- **Feature dimension:** 300 (fixed)

The optimizer uses the optimal shape for performance tuning while maintaining flexibility for smaller/larger inputs.

**Sources:** [zipvoice/bin/tensorrt_export.py:112-131]()

### TensorRT Engine Building

The `convert_onnx_to_trt()` function ([zipvoice/bin/tensorrt_export.py:134-188]()) performs the conversion:

**Build Process:**
1. **Parse ONNX:** Load intermediate ONNX model
2. **Create Builder:** Initialize TensorRT builder with explicit batch flag
3. **Configure Precision:** Enable FP16 mode for speed (2x faster than FP32)
4. **Set Dynamic Shapes:** Configure optimization profiles for min/opt/max shapes
5. **Build Engine:** Compile optimized engine with kernel fusion
6. **Serialize:** Save serialized engine to `.plan` file

**Precision Configuration** ([zipvoice/bin/tensorrt_export.py:154-155]()):
```python
if dtype == torch.float16:
    config.set_flag(trt.BuilderFlag.FP16)
```

**Data Type Handling** ([zipvoice/bin/tensorrt_export.py:167-181]()):
All input/output tensors are configured for FP16 precision to match the builder flag.

**Sources:** [zipvoice/bin/tensorrt_export.py:134-188]()

### ONNX Export for TensorRT

Unlike standard ONNX export, TensorRT requires a specialized ONNX format:

**FM Decoder Export** ([zipvoice/bin/tensorrt_export.py:242-298]()):
- Uses ONNX opset version 18 (higher than standard export's 13)
- Concatenates input tensors `[x, text_condition, speech_condition]` into single input
- Duplicates batch for conditional/unconditional inference
- Exports raw `fm_decoder` module without wrapper class

**Key Differences from Standard ONNX:**
1. **Input Packing:** Combines three separate inputs into one concatenated tensor
2. **Batch Duplication:** Prepares for classifier-free guidance
3. **No Guidance Wrapper:** TensorRT handles guidance at inference time
4. **Higher Opset:** Leverages newer ONNX operators for better optimization

**Sources:** [zipvoice/bin/tensorrt_export.py:242-298]()

### CompactRelPositionalEncoding Patch

TensorRT requires deterministic operations. The script monkey-patches `CompactRelPositionalEncoding.extend_pe` ([zipvoice/bin/tensorrt_export.py:57-109]()) to always recompute positional encodings instead of caching:

**Original Behavior:** Caches positional encodings in `self.pe` for reuse  
**Patched Behavior:** Recomputes encodings every forward pass for TensorRT compatibility

This change is applied at import time ([zipvoice/bin/tensorrt_export.py:109]()) before model loading.

**Sources:** [zipvoice/bin/tensorrt_export.py:54-109]()

### Performance Considerations

**Speed Gains:**
- FP16 TensorRT: ~2-3x faster than PyTorch FP32
- Kernel fusion reduces memory bandwidth
- Dynamic batching improves throughput for batch inference

**Memory:**
- Engine file size similar to PyTorch checkpoint
- Runtime memory depends on max batch size configuration

**Tradeoffs:**
- Engine is GPU-specific (must rebuild for different architectures)
- Build time: 5-15 minutes depending on hardware
- No CPU fallback (requires NVIDIA GPU)

**Sources:** [zipvoice/bin/tensorrt_export.py:1-383]()

---

## Optimization Selection Guide

### Decision Matrix

```mermaid
graph TD
    START["Trained PyTorch Model"]
    
    Q1{"Deployment<br/>Platform?"}
    Q2{"Optimize for<br/>Speed or Size?"}
    Q3{"NVIDIA<br/>GPU Available?"}
    Q4{"Need<br/>Quantization?"}
    
    AVG["Checkpoint Averaging<br/>generate_averaged_model.py"]
    ONNX_STD["ONNX Standard<br/>onnx_export.py"]
    ONNX_INT8["ONNX INT8<br/>onnx_export.py"]
    TRT["TensorRT<br/>tensorrt_export.py"]
    PYTORCH["PyTorch Direct<br/>No Export"]
    
    START --> AVG
    AVG --> Q1
    
    Q1 -->|"CPU or<br/>Non-NVIDIA"| Q2
    Q1 -->|"NVIDIA GPU"| Q3
    
    Q2 -->|"Speed"| ONNX_STD
    Q2 -->|"Size"| Q4
    
    Q3 -->|"Yes, Production"| TRT
    Q3 -->|"No or Development"| ONNX_STD
    
    Q4 -->|"Yes"| ONNX_INT8
    Q4 -->|"No"| ONNX_STD
    
    Q1 -->|"Research/Dev"| PYTORCH
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:1-230](), [zipvoice/bin/onnx_export.py:1-430](), [zipvoice/bin/tensorrt_export.py:1-383]()

### Use Case Recommendations

| Scenario | Recommended Path | Reasoning |
|----------|------------------|-----------|
| Research & Development | Checkpoint Averaging → PyTorch | Fast iteration, full debugging support |
| Production CPU Deployment | Checkpoint Averaging → ONNX Standard | Cross-platform, good CPU performance |
| Mobile/Edge Devices | Checkpoint Averaging → ONNX INT8 | Small size, acceptable quality loss |
| Cloud NVIDIA GPU | Checkpoint Averaging → TensorRT | Maximum throughput, lowest latency |
| Multi-Cloud (GPU mix) | Checkpoint Averaging → ONNX Standard | Platform-agnostic, reasonable speed |
| Rapid Prototyping | Direct PyTorch Checkpoint | No export overhead, immediate testing |

**Sources:** [zipvoice/bin/generate_averaged_model.py:1-230](), [zipvoice/bin/onnx_export.py:1-430](), [zipvoice/bin/tensorrt_export.py:1-383]()

### Export Workflow Summary

**Complete Optimization Pipeline:**
```bash
# Step 1: Average checkpoints (always recommended)
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 11 --avg 4 \
    --model-name zipvoice_distill \
    --exp-dir exp/zipvoice_distill

# Step 2a: ONNX export (cross-platform)
python3 -m zipvoice.bin.onnx_export \
    --model-name zipvoice_distill \
    --model-dir exp/zipvoice_distill \
    --checkpoint-name epoch-11-avg-4.pt \
    --onnx-model-dir exp/zipvoice_distill_onnx

# Step 2b: TensorRT export (NVIDIA GPU)
python3 -m zipvoice.bin.tensorrt_export \
    --model-name zipvoice_distill \
    --model-dir exp/zipvoice_distill \
    --checkpoint-name epoch-11-avg-4.pt \
    --trt-engine-file-name fm_decoder.fp16.max_batch_4.plan \
    --tensorrt-model-dir exp/zipvoice_distill_trt
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:22-26](), [zipvoice/bin/onnx_export.py:24-28](), [zipvoice/bin/tensorrt_export.py:25-30]()

---

# Page: Checkpoint Averaging

# Checkpoint Averaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/generate_averaged_model.py

</details>



## Purpose and Scope

This document details the checkpoint averaging functionality provided by the `generate_averaged_model.py` script. Checkpoint averaging is a post-training optimization technique that combines multiple saved model checkpoints into a single averaged model to improve stability and generalization performance.

This page covers the averaging process, command-line interface, and output format. For information about checkpoint management during training, see [Checkpoint Management](#5.3). For subsequent model optimization steps, see [ONNX Export](#6.2) and [TensorRT Export](#6.3).

**Sources**: [zipvoice/bin/generate_averaged_model.py:1-230]()

---

## Overview

Checkpoint averaging is a model ensembling technique that reduces variance by averaging the parameters of multiple checkpoints saved during training. Instead of selecting a single "best" checkpoint, averaging combines the learned representations from several consecutive checkpoints, typically resulting in:

- **Improved stability**: Reduces oscillations in model predictions
- **Better generalization**: Smooths out overfitting to specific training batches
- **Lower variance**: Produces more consistent outputs across different inputs

The averaging process takes N consecutive checkpoints and computes the element-wise mean of their state dictionaries, producing a single merged checkpoint file.

**Sources**: [zipvoice/bin/generate_averaged_model.py:18-30]()

---

## Checkpoint Averaging Workflow

The following diagram illustrates how checkpoint averaging fits into the model lifecycle:

```mermaid
graph TB
    subgraph Training["Training Phase"]
        TRAIN["train_zipvoice.py"]
        CKPT1["epoch-8.pt"]
        CKPT2["epoch-9.pt"]
        CKPT3["epoch-10.pt"]
        CKPT4["epoch-11.pt"]
    end
    
    subgraph Averaging["Checkpoint Averaging"]
        GEN_AVG["generate_averaged_model.py"]
        FIND["find_checkpoints()"]
        AVG_FUNC["average_checkpoints_with_averaged_model()"]
    end
    
    subgraph Output["Output"]
        AVG_CKPT["epoch-11-avg-4.pt"]
    end
    
    subgraph Deployment["Deployment Path"]
        ONNX["onnx_export.py"]
        TRT["tensorrt_export.py"]
        INFERENCE["infer_zipvoice.py"]
    end
    
    TRAIN --> CKPT1
    TRAIN --> CKPT2
    TRAIN --> CKPT3
    TRAIN --> CKPT4
    
    CKPT1 --> GEN_AVG
    CKPT2 --> GEN_AVG
    CKPT3 --> GEN_AVG
    CKPT4 --> GEN_AVG
    
    GEN_AVG --> FIND
    GEN_AVG --> AVG_FUNC
    
    FIND --> AVG_FUNC
    AVG_FUNC --> AVG_CKPT
    
    AVG_CKPT --> ONNX
    AVG_CKPT --> TRT
    AVG_CKPT --> INFERENCE
```

**Sources**: [zipvoice/bin/generate_averaged_model.py:1-230]()

---

## Command-Line Interface

### Basic Usage

```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 11 \
    --avg 4 \
    --model-name zipvoice \
    --exp-dir exp/zipvoice
```

This command averages 4 consecutive checkpoints ending at epoch 11 (epochs 8, 9, 10, 11) and saves the result as `exp/zipvoice/epoch-11-avg-4.pt`.

**Sources**: [zipvoice/bin/generate_averaged_model.py:19-29]()

---

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--epoch` | int | 11 | Target epoch checkpoint. The script averages `--avg` consecutive checkpoints up to and including this epoch. |
| `--iter` | int | 0 | If positive, uses iteration-based checkpoints (`checkpoint-{iter}.pt`) instead of epoch-based. Overrides `--epoch`. |
| `--avg` | int | 4 | Number of consecutive checkpoints to average. |
| `--exp-dir` | str | `exp/zipvoice` | Experiment directory containing checkpoints and `model.json` configuration. |
| `--model-name` | str | `zipvoice` | Model architecture type. Choices: `zipvoice`, `zipvoice_distill`, `zipvoice_dialog`, `zipvoice_dialog_stereo`. |

**Sources**: [zipvoice/bin/generate_averaged_model.py:50-103]()

---

### Epoch-Based vs Iteration-Based Averaging

The script supports two checkpoint naming conventions:

**Epoch-based** (default):
```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 11 \
    --avg 4 \
    --exp-dir exp/zipvoice
```
Averages: `epoch-8.pt`, `epoch-9.pt`, `epoch-10.pt`, `epoch-11.pt` (excluding `epoch-7.pt`)

**Iteration-based**:
```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --iter 50000 \
    --avg 4 \
    --exp-dir exp/zipvoice
```
Averages: 4 consecutive iteration checkpoints up to iteration 50000, using `find_checkpoints()` to locate them.

**Sources**: [zipvoice/bin/generate_averaged_model.py:55-81](), [zipvoice/bin/generate_averaged_model.py:164-191]()

---

## Averaging Process

### Code Entity Mapping

```mermaid
graph TB
    subgraph Script["generate_averaged_model.py"]
        MAIN["main()"]
        PARSER["get_parser()"]
    end
    
    subgraph Configuration["Configuration Loading"]
        MODEL_JSON["model.json"]
        TOKENS["tokens.txt"]
        TOKENIZER["SimpleTokenizer"]
    end
    
    subgraph Model_Creation["Model Instantiation"]
        ZV["ZipVoice"]
        ZVD["ZipVoiceDistill"]
        ZVDLG["ZipVoiceDialog"]
        ZVDLGS["ZipVoiceDialogStereo"]
    end
    
    subgraph Checkpoint_Utils["zipvoice.utils.checkpoint"]
        FIND["find_checkpoints()"]
        AVG_FUNC["average_checkpoints_with_averaged_model()"]
    end
    
    subgraph Output_Files["Output"]
        AVG_FILE["epoch-{epoch}-avg-{avg}.pt<br/>or<br/>iter-{iter}-avg-{avg}.pt"]
    end
    
    MAIN --> PARSER
    MAIN --> MODEL_JSON
    MAIN --> TOKENS
    
    MODEL_JSON --> ZV
    MODEL_JSON --> ZVD
    MODEL_JSON --> ZVDLG
    MODEL_JSON --> ZVDLGS
    
    TOKENS --> TOKENIZER
    TOKENIZER --> ZV
    TOKENIZER --> ZVD
    TOKENIZER --> ZVDLG
    TOKENIZER --> ZVDLGS
    
    MAIN --> FIND
    FIND --> AVG_FUNC
    
    AVG_FUNC --> ZV
    AVG_FUNC --> ZVD
    AVG_FUNC --> ZVDLG
    AVG_FUNC --> ZVDLGS
    
    ZV --> AVG_FILE
    ZVD --> AVG_FILE
    ZVDLG --> AVG_FILE
    ZVDLGS --> AVG_FILE
```

**Sources**: [zipvoice/bin/generate_averaged_model.py:106-223]()

---

### Step-by-Step Process

#### 1. Configuration Loading

The script loads model configuration and initializes a tokenizer:

```python
# Load model architecture configuration
with open(params.exp_dir / "model.json", "r") as f:
    model_config = json.load(f)

# Initialize tokenizer for vocabulary size
tokenizer = SimpleTokenizer(token_file=params.exp_dir / "tokens.txt")
```

**Sources**: [zipvoice/bin/generate_averaged_model.py:114-119]()

---

#### 2. Model Instantiation

Based on `--model-name`, the script creates the appropriate model architecture:

```python
if params.model_name == "zipvoice":
    model = ZipVoice(**model_config["model"], **tokenizer_config)
elif params.model_name == "zipvoice_distill":
    model = ZipVoiceDistill(**model_config["model"], **tokenizer_config)
elif params.model_name == "zipvoice_dialog":
    model = ZipVoiceDialog(**model_config["model"], **tokenizer_config)
elif params.model_name == "zipvoice_dialog_stereo":
    model = ZipVoiceDialogStereo(**model_config["model"], **tokenizer_config)
```

The tokenizer configuration differs between standard and dialog models:

| Model Type | Tokenizer Config Keys |
|------------|----------------------|
| `zipvoice`, `zipvoice_distill` | `vocab_size`, `pad_id` |
| `zipvoice_dialog`, `zipvoice_dialog_stereo` | `vocab_size`, `pad_id`, `spk_a_id`, `spk_b_id` |

**Sources**: [zipvoice/bin/generate_averaged_model.py:120-162]()

---

#### 3. Checkpoint Selection

**For iteration-based averaging**:

```python
filenames = find_checkpoints(params.exp_dir, iteration=-params.iter)[:params.avg + 1]
filename_start = filenames[-1]  # Excluded from averaging
filename_end = filenames[0]     # Included in averaging
```

The `find_checkpoints()` function locates iteration checkpoints and returns them in reverse chronological order.

**For epoch-based averaging**:

```python
start = params.epoch - params.avg  # e.g., 11 - 4 = 7
filename_start = f"{params.exp_dir}/epoch-{start}.pt"    # epoch-7.pt (excluded)
filename_end = f"{params.exp_dir}/epoch-{params.epoch}.pt"  # epoch-11.pt (included)
```

The range is `(start, params.epoch]`, meaning `filename_start` is excluded and `filename_end` is included.

**Sources**: [zipvoice/bin/generate_averaged_model.py:164-210]()

---

#### 4. Weight Averaging

The core averaging operation is performed by `average_checkpoints_with_averaged_model()`:

```python
model.load_state_dict(
    average_checkpoints_with_averaged_model(
        filename_start=filename_start,
        filename_end=filename_end,
        device=params.device,
    ),
    strict=True,
)
```

This function:
1. Loads all checkpoints between `filename_start` (exclusive) and `filename_end` (inclusive)
2. Computes the element-wise mean of all state dictionaries
3. Returns the averaged state dictionary

**Sources**: [zipvoice/bin/generate_averaged_model.py:184-210]()

---

#### 5. Checkpoint Saving

The averaged model is saved to disk:

```python
if params.iter > 0:
    filename = params.exp_dir / f"iter-{params.iter}-avg-{params.avg}.pt"
else:
    filename = params.exp_dir / f"epoch-{params.epoch}-avg-{params.avg}.pt"

torch.save({"model": model.state_dict()}, filename)
```

The output file format is:
- Epoch-based: `epoch-{epoch}-avg-{avg}.pt`
- Iteration-based: `iter-{iter}-avg-{avg}.pt`

**Sources**: [zipvoice/bin/generate_averaged_model.py:211-217]()

---

## Usage Examples

### Example 1: Standard ZipVoice Model

Average the last 4 checkpoints of a standard ZipVoice model trained for 20 epochs:

```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 20 \
    --avg 4 \
    --model-name zipvoice \
    --exp-dir exp/zipvoice_base
```

**Output**: `exp/zipvoice_base/epoch-20-avg-4.pt` (averages epochs 17-20)

---

### Example 2: Distilled Model with 10-Checkpoint Averaging

For a distilled model with more aggressive averaging:

```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 15 \
    --avg 10 \
    --model-name zipvoice_distill \
    --exp-dir exp/zipvoice_distill
```

**Output**: `exp/zipvoice_distill/epoch-15-avg-10.pt` (averages epochs 6-15)

---

### Example 3: Dialog Model with Iteration Checkpoints

For models using iteration-based checkpointing:

```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --iter 100000 \
    --avg 5 \
    --model-name zipvoice_dialog \
    --exp-dir exp/zipvoice_dialog_mono
```

**Output**: `exp/zipvoice_dialog_mono/iter-100000-avg-5.pt`

---

### Example 4: Stereo Dialog Model

```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 25 \
    --avg 8 \
    --model-name zipvoice_dialog_stereo \
    --exp-dir exp/zipvoice_dialog_stereo
```

**Output**: `exp/zipvoice_dialog_stereo/epoch-25-avg-8.pt`

**Sources**: [zipvoice/bin/generate_averaged_model.py:19-29]()

---

## Output Format and Integration

### Output File Structure

The generated checkpoint file contains a dictionary with a single key:

```python
{
    "model": model.state_dict()  # OrderedDict of parameter tensors
}
```

This format is identical to standard training checkpoints and can be loaded using:

```python
checkpoint = torch.load("epoch-11-avg-4.pt")
model.load_state_dict(checkpoint["model"])
```

**Sources**: [zipvoice/bin/generate_averaged_model.py:217]()

---

### Integration with Deployment Pipeline

```mermaid
graph LR
    subgraph Training["Training Checkpoints"]
        E8["epoch-8.pt"]
        E9["epoch-9.pt"]
        E10["epoch-10.pt"]
        E11["epoch-11.pt"]
    end
    
    subgraph Averaging["Averaging"]
        AVG["generate_averaged_model.py"]
        AVG_CKPT["epoch-11-avg-4.pt"]
    end
    
    subgraph Deployment["Deployment Options"]
        PYTORCH["Direct PyTorch<br/>infer_zipvoice.py"]
        ONNX_EXP["onnx_export.py"]
        TRT_EXP["tensorrt_export.py"]
    end
    
    subgraph Formats["Optimized Formats"]
        ONNX_FILE["*.onnx"]
        TRT_FILE["*.trt"]
    end
    
    E8 --> AVG
    E9 --> AVG
    E10 --> AVG
    E11 --> AVG
    
    AVG --> AVG_CKPT
    
    AVG_CKPT --> PYTORCH
    AVG_CKPT --> ONNX_EXP
    AVG_CKPT --> TRT_EXP
    
    ONNX_EXP --> ONNX_FILE
    TRT_EXP --> TRT_FILE
```

The averaged checkpoint serves as the input for:

1. **Direct PyTorch Inference**: Used by `infer_zipvoice.py` and other inference scripts
2. **ONNX Export**: Input to `onnx_export.py` for cross-platform deployment
3. **TensorRT Export**: Input to `tensorrt_export.py` for GPU-optimized inference

**Sources**: [zipvoice/bin/generate_averaged_model.py:1-230]()

---

## Model-Specific Considerations

### ZipVoice vs ZipVoice-Distill

Both models use the same averaging procedure, but consider:

- **ZipVoice**: Larger model, may benefit from more conservative averaging (4-6 checkpoints)
- **ZipVoice-Distill**: Distilled model, can handle more aggressive averaging (6-10 checkpoints)

---

### Dialog Models

Dialog models (`zipvoice_dialog`, `zipvoice_dialog_stereo`) require additional tokenizer configuration:

```python
tokenizer_config = {
    "vocab_size": tokenizer.vocab_size,
    "pad_id": tokenizer.pad_id,
    "spk_a_id": tokenizer.spk_a_id,  # Speaker A token ID
    "spk_b_id": tokenizer.spk_b_id,  # Speaker B token ID
}
```

These special tokens enable the model to handle multi-speaker conversations. The averaging process treats these configurations identically to standard models.

**Sources**: [zipvoice/bin/generate_averaged_model.py:125-131]()

---

## Best Practices

### Choosing the Number of Checkpoints

| Number of Checkpoints | Use Case | Trade-offs |
|----------------------|----------|------------|
| 2-4 | Standard averaging | Balances recent learning with stability |
| 5-8 | Aggressive smoothing | Better generalization, may lose recent adaptations |
| 10+ | Very aggressive | Maximum stability, risk of diluting specialized learning |

### Checkpoint Selection Strategy

1. **Converged models**: Average checkpoints from the plateau region (after loss stabilizes)
2. **Early stopping**: Use the last N checkpoints before validation loss increases
3. **Iteration-based**: Useful for very large datasets where epoch boundaries are irregular

### Validation

After generating an averaged checkpoint:

1. Compare inference quality against individual checkpoints
2. Evaluate on a validation set
3. Test edge cases (unusual prompts, rare phonemes)

**Sources**: [zipvoice/bin/generate_averaged_model.py:18-30]()

---

## Troubleshooting

### Missing Checkpoints

```
ValueError: Not enough checkpoints (2) found for --iter 50000, --avg 4
```

**Solution**: Reduce `--avg` or verify checkpoint files exist in `--exp-dir`.

**Sources**: [zipvoice/bin/generate_averaged_model.py:168-176]()

---

### Model/Checkpoint Mismatch

```
RuntimeError: Error loading state_dict
```

**Solution**: Ensure `--model-name` matches the architecture used during training. Check `model.json` in the experiment directory.

**Sources**: [zipvoice/bin/generate_averaged_model.py:114-162]()

---

### Device Memory Issues

The script runs on CPU by default to avoid GPU memory constraints:

```python
params.device = torch.device("cpu")
```

For large models, ensure sufficient RAM is available (typically 4-8GB for model weights during averaging).

**Sources**: [zipvoice/bin/generate_averaged_model.py:137-138]()

---

# Page: ONNX Export

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/onnx_export.py

</details>



This page documents the ONNX export process for ZipVoice models using [zipvoice/bin/onnx_export.py](). The export converts trained PyTorch models to ONNX format for cross-platform deployment and enables INT8 quantization for reduced model size. The exported models can be used with ONNX Runtime for inference (see [3.2.3](#3.2.3) for inference documentation). For TensorRT optimization targeting NVIDIA GPUs, see [6.3](#6.3). For checkpoint preparation prior to export, see [6.1](#6.1).

## Overview

The ONNX export process splits the ZipVoice model into two separate ONNX files:

1. **Text Encoder** (`text_encoder.onnx`): Processes text tokens and generates text conditioning
2. **Flow-Matching Decoder** (`fm_decoder.onnx`): Generates acoustic features using flow matching

This separation allows independent optimization of each component and enables efficient batching during inference. The script also generates INT8-quantized versions of both models for deployment scenarios where model size is constrained.

**Sources**: [zipvoice/bin/onnx_export.py:18-32]()

## Model Decomposition

The PyTorch model is decomposed into two components for ONNX export. The following diagram shows how the original model architecture maps to the exported ONNX models:

```mermaid
graph TB
    subgraph "PyTorch Model"
        PT_EMBED["embed<br/>(Token Embedding)"]
        PT_TEXT_ENC["text_encoder<br/>(Transformer)"]
        PT_FM_DEC["fm_decoder<br/>(Flow Matching Network)"]
    end
    
    subgraph "ONNX Text Encoder"
        ONNX_EMBED["embed"]
        ONNX_TEXT_ENC["text_encoder"]
        ONNX_DUR["Duration Prediction<br/>(token_dur calculation)"]
        ONNX_EXPAND["Text Condition Expansion"]
    end
    
    subgraph "ONNX FM Decoder"
        ONNX_FM["fm_decoder"]
        ONNX_GUIDE["Guidance Scale Logic<br/>(conditional/unconditional)"]
    end
    
    PT_EMBED --> ONNX_EMBED
    PT_TEXT_ENC --> ONNX_TEXT_ENC
    PT_FM_DEC --> ONNX_FM
    
    ONNX_EMBED --> ONNX_DUR
    ONNX_TEXT_ENC --> ONNX_DUR
    ONNX_DUR --> ONNX_EXPAND
    
    ONNX_FM --> ONNX_GUIDE
    
    style ONNX_EMBED fill:#e1f5ff
    style ONNX_TEXT_ENC fill:#e1f5ff
    style ONNX_FM fill:#ffe1f5
```

**Sources**: [zipvoice/bin/onnx_export.py:112-167](), [zipvoice/bin/onnx_export.py:169-217]()

### Text Encoder Component

The `OnnxTextModel` wrapper [zipvoice/bin/onnx_export.py:112-167]() encapsulates text processing logic:

| Input | Type | Shape | Description |
|-------|------|-------|-------------|
| `tokens` | int64 | `[N, T]` | Target text token IDs |
| `prompt_tokens` | int64 | `[N, T]` | Reference speaker token IDs |
| `prompt_features_len` | int64 | scalar | Length of reference audio features |
| `speed` | float32 | scalar | Speech speed multiplier |

| Output | Type | Shape | Description |
|--------|------|-------|-------------|
| `text_condition` | float32 | `[N, T, D]` | Text conditioning for FM decoder |

The wrapper performs:
1. Concatenates prompt and target tokens [zipvoice/bin/onnx_export.py:127]()
2. Applies token embedding [zipvoice/bin/onnx_export.py:132]()
3. Runs transformer encoder [zipvoice/bin/onnx_export.py:133]()
4. Calculates token durations based on speed [zipvoice/bin/onnx_export.py:135-141]()
5. Expands text embeddings to match feature length [zipvoice/bin/onnx_export.py:155-164]()

**Sources**: [zipvoice/bin/onnx_export.py:112-167]()

### Flow-Matching Decoder Component

The `OnnxFlowMatchingModel` wrapper [zipvoice/bin/onnx_export.py:169-217]() handles acoustic feature generation:

| Input | Type | Shape | Description |
|-------|------|-------|-------------|
| `t` | float32 | scalar | Flow matching timestep (0 to 1) |
| `x` | float32 | `[N, T, D]` | Current latent state |
| `text_condition` | float32 | `[N, T, D]` | Text conditioning from encoder |
| `speech_condition` | float32 | `[N, T, D]` | Reference audio features |
| `guidance_scale` | float32 | scalar | Guidance strength multiplier |

| Output | Type | Shape | Description |
|--------|------|-------|-------------|
| `v` | float32 | `[N, T, D]` | Velocity field prediction |

The wrapper implements different logic for base vs. distilled models:

- **ZipVoice-Distill**: Direct forward pass with guidance [zipvoice/bin/onnx_export.py:186-193]()
- **ZipVoice**: Computes conditional and unconditional predictions, then combines them [zipvoice/bin/onnx_export.py:195-216]()

**Sources**: [zipvoice/bin/onnx_export.py:169-217]()

## Export Process

The following diagram illustrates the complete export pipeline:

```mermaid
flowchart TD
    INPUT_CKPT["Input Checkpoint<br/>epoch-X.pt or .safetensors"]
    INPUT_CONFIG["Model Configuration<br/>model.json"]
    INPUT_TOKENS["Token File<br/>tokens.txt"]
    
    LOAD["Load Model<br/>ZipVoice or ZipVoiceDistill"]
    
    CONVERT["convert_scaled_to_non_scaled()<br/>Remove ScaledLinear layers"]
    
    WRAP_TEXT["Create OnnxTextModel<br/>Wrapper"]
    WRAP_FM["Create OnnxFlowMatchingModel<br/>Wrapper"]
    
    EXPORT_TEXT["export_text_encoder()<br/>torch.onnx.export()"]
    EXPORT_FM["export_fm_decoder()<br/>torch.onnx.export()"]
    
    META_TEXT["add_meta_data()<br/>Add metadata to ONNX"]
    META_FM["add_meta_data()<br/>Add metadata to ONNX"]
    
    QUANT_TEXT["quantize_dynamic()<br/>INT8 quantization"]
    QUANT_FM["quantize_dynamic()<br/>INT8 quantization"]
    
    OUT_TEXT["text_encoder.onnx"]
    OUT_FM["fm_decoder.onnx"]
    OUT_TEXT_INT8["text_encoder_int8.onnx"]
    OUT_FM_INT8["fm_decoder_int8.onnx"]
    
    INPUT_CKPT --> LOAD
    INPUT_CONFIG --> LOAD
    INPUT_TOKENS --> LOAD
    
    LOAD --> CONVERT
    
    CONVERT --> WRAP_TEXT
    CONVERT --> WRAP_FM
    
    WRAP_TEXT --> EXPORT_TEXT
    WRAP_FM --> EXPORT_FM
    
    EXPORT_TEXT --> META_TEXT
    EXPORT_FM --> META_FM
    
    META_TEXT --> OUT_TEXT
    META_FM --> OUT_FM
    
    OUT_TEXT --> QUANT_TEXT
    OUT_FM --> QUANT_FM
    
    QUANT_TEXT --> OUT_TEXT_INT8
    QUANT_FM --> OUT_FM_INT8
```

**Sources**: [zipvoice/bin/onnx_export.py:329-422]()

### Step 1: Model Loading

The script loads the PyTorch model from checkpoint [zipvoice/bin/onnx_export.py:337-375]():

```python
# Determines model class based on --model-name argument
if params.model_name == "zipvoice":
    model = ZipVoice(**model_config["model"], **tokenizer_config)
else:
    model = ZipVoiceDistill(**model_config["model"], **tokenizer_config)
```

Supports both `.pt` (PyTorch) and `.safetensors` checkpoint formats [zipvoice/bin/onnx_export.py:369-374]().

**Sources**: [zipvoice/bin/onnx_export.py:337-378]()

### Step 2: Parameter Conversion

The `convert_scaled_to_non_scaled()` function [zipvoice/bin/onnx_export.py:380]() converts `ScaledLinear` and other scaled layers to standard PyTorch layers. This is required because ONNX does not support custom layer types. The `is_onnx=True` flag enables ONNX-specific conversions.

**Sources**: [zipvoice/bin/onnx_export.py:380]()

### Step 3: Text Encoder Export

The `export_text_encoder()` function [zipvoice/bin/onnx_export.py:219-267]() performs the export:

1. Creates dummy input tensors for tracing [zipvoice/bin/onnx_export.py:234-237]()
2. Uses `torch.jit.trace()` to trace the model [zipvoice/bin/onnx_export.py:239]()
3. Calls `torch.onnx.export()` with dynamic axes [zipvoice/bin/onnx_export.py:241-254]()
4. Adds metadata including version and tokenizer info [zipvoice/bin/onnx_export.py:256-264]()

Dynamic axes enable variable-length sequences:
- `tokens`: Batch size (N) and sequence length (T)
- `prompt_tokens`: Batch size (N) and sequence length (T)
- `text_condition`: Batch size (N) and output length (T)

**Sources**: [zipvoice/bin/onnx_export.py:219-267]()

### Step 4: Flow-Matching Decoder Export

The `export_fm_decoder()` function [zipvoice/bin/onnx_export.py:269-327]() follows a similar process:

1. Creates dummy tensors with `seq_len=200` [zipvoice/bin/onnx_export.py:284-290]()
2. Traces and exports with dynamic axes [zipvoice/bin/onnx_export.py:292-310]()
3. Adds metadata including acoustic feature parameters [zipvoice/bin/onnx_export.py:312-324]()

Metadata includes vocoder configuration:
- `feat_dim`: Feature dimensionality
- `sample_rate`: 24000 Hz
- `n_fft`, `hop_length`, `window_length`: STFT parameters
- `num_mels`: Mel filterbank size (100)

**Sources**: [zipvoice/bin/onnx_export.py:269-327]()

### Step 5: INT8 Quantization

The script generates quantized versions using `quantize_dynamic()` from ONNX Runtime [zipvoice/bin/onnx_export.py:403-419]():

```python
quantize_dynamic(
    model_input=text_encoder_file,
    model_output=text_encoder_int8_file,
    op_types_to_quantize=["MatMul"],
    weight_type=QuantType.QInt8,
)
```

Only `MatMul` operations are quantized to INT8, which reduces model size while minimally impacting quality. Activation values remain in FP32.

**Sources**: [zipvoice/bin/onnx_export.py:403-419]()

## Usage

### Command-Line Arguments

The export script is invoked as a Python module:

```bash
python3 -m zipvoice.bin.onnx_export \
    --model-name zipvoice_distill \
    --model-dir exp/zipvoice-distill \
    --checkpoint-name epoch-11-avg-4.pt \
    --onnx-model-dir exp/zipvoice-onnx
```

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `--model-name` | No | `zipvoice` | Model variant: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | Yes | None | Directory containing checkpoint, `model.json`, and `tokens.txt` |
| `--checkpoint-name` | No | `model.pt` | Checkpoint filename |
| `--onnx-model-dir` | No | `exp` | Output directory for ONNX models |

**Sources**: [zipvoice/bin/onnx_export.py:55-91](), [zipvoice/bin/onnx_export.py:22-32]()

### Required Input Files

The script expects three files in `--model-dir`:

| File | Purpose |
|------|---------|
| `{checkpoint-name}` | Trained model weights (`.pt` or `.safetensors`) |
| `model.json` | Model architecture configuration |
| `tokens.txt` | Tokenizer vocabulary |

Validation occurs at [zipvoice/bin/onnx_export.py:337-345]().

**Sources**: [zipvoice/bin/onnx_export.py:337-350]()

## Output Files

The export process generates four ONNX files:

| File | Size | Description |
|------|------|-------------|
| `text_encoder.onnx` | ~150 MB | FP32 text encoder |
| `fm_decoder.onnx` | ~300 MB | FP32 flow-matching decoder |
| `text_encoder_int8.onnx` | ~40 MB | INT8 quantized text encoder |
| `fm_decoder_int8.onnx` | ~80 MB | INT8 quantized flow-matching decoder |

Size estimates are approximate and vary by model configuration. INT8 models are approximately 75% smaller than FP32 versions.

**Sources**: [zipvoice/bin/onnx_export.py:383-419]()

## ONNX Metadata

Each exported model includes metadata accessible via `model.metadata_props`:

### Text Encoder Metadata

```python
{
    "version": "1",
    "model_author": "k2-fsa",
    "comment": "ZipVoice text encoder",
    "use_espeak": "1",
    "use_pinyin": "1"
}
```

The `use_espeak` and `use_pinyin` flags indicate tokenizer requirements [zipvoice/bin/onnx_export.py:256-262]().

### FM Decoder Metadata

```python
{
    "version": "1",
    "model_author": "k2-fsa",
    "comment": "ZipVoice flow-matching decoder",
    "feat_dim": "100",
    "sample_rate": "24000",
    "n_fft": "1024",
    "hop_length": "256",
    "window_length": "1024",
    "num_mels": "100"
}
```

These parameters define the vocoder configuration required for inference [zipvoice/bin/onnx_export.py:312-322]().

**Sources**: [zipvoice/bin/onnx_export.py:94-109](), [zipvoice/bin/onnx_export.py:256-264](), [zipvoice/bin/onnx_export.py:312-324]()

## ONNX Opset Version

All exports use ONNX opset version 13 [zipvoice/bin/onnx_export.py:385](). This version provides:

- Comprehensive operator coverage for transformer models
- Wide compatibility with ONNX Runtime versions
- Support for dynamic shapes and control flow

**Sources**: [zipvoice/bin/onnx_export.py:222](), [zipvoice/bin/onnx_export.py:272](), [zipvoice/bin/onnx_export.py:385]()

## Dynamic Axes Configuration

Both models export with dynamic axes to support variable-length inputs:

### Text Encoder Dynamic Axes

```python
dynamic_axes={
    "tokens": {0: "N", 1: "T"},           # [batch, seq_len]
    "prompt_tokens": {0: "N", 1: "T"},    # [batch, seq_len]
    "text_condition": {0: "N", 1: "T"},   # [batch, feature_len]
}
```

### FM Decoder Dynamic Axes

```python
dynamic_axes={
    "x": {0: "N", 1: "T"},                # [batch, seq_len]
    "text_condition": {0: "N", 1: "T"},   # [batch, seq_len]
    "speech_condition": {0: "N", 1: "T"}, # [batch, seq_len]
    "v": {0: "N", 1: "T"},                # [batch, seq_len]
}
```

The `N` dimension represents batch size and `T` represents sequence length. These can vary at runtime without re-exporting the model.

**Sources**: [zipvoice/bin/onnx_export.py:249-253](), [zipvoice/bin/onnx_export.py:304-309]()

## Tensor Shape Handling

The text encoder wrapper includes special logic to ensure rank-0 (scalar) tensors are properly exported [zipvoice/bin/onnx_export.py:143-153]():

```python
# Convert rank-1 tensor to rank-0 tensor
token_dur = token_dur.reshape(())
features_len = features_len.reshape(())
```

This prevents ONNX Runtime errors related to rank mismatches during concatenation operations. Without this conversion, ONNX may infer incorrect tensor ranks leading to runtime failures.

**Sources**: [zipvoice/bin/onnx_export.py:143-153]()

## Model Variants

The export process supports both model variants:

| Model | Steps | Guidance | ONNX Decoder Logic |
|-------|-------|----------|--------------------|
| `zipvoice` | 16 | 1.0 | Explicit conditional/unconditional split [zipvoice/bin/onnx_export.py:195-216]() |
| `zipvoice_distill` | 8 | 3.0 | Direct guided forward pass [zipvoice/bin/onnx_export.py:186-193]() |

The distilled variant is simpler and faster due to its single-pass architecture. The base variant implements classifier-free guidance by computing both conditional and unconditional predictions.

**Sources**: [zipvoice/bin/onnx_export.py:169-217](), [zipvoice/bin/onnx_export.py:355-367]()

## Deployment Workflow

```mermaid
flowchart LR
    TRAIN["Training<br/>train_zipvoice.py"]
    AVG["Checkpoint Averaging<br/>generate_averaged_model.py"]
    EXPORT["ONNX Export<br/>onnx_export.py"]
    
    INFER_ONNX["ONNX Inference<br/>infer_zipvoice_onnx.py"]
    TRT["TensorRT Export<br/>tensorrt_export.py"]
    
    TRAIN --> AVG
    AVG --> EXPORT
    
    EXPORT --> INFER_ONNX
    EXPORT --> TRT
    
    INFER_ONNX --> PROD_CPU["CPU Production"]
    INFER_ONNX --> PROD_EDGE["Edge Devices"]
    TRT --> PROD_GPU["GPU Production"]
```

The ONNX export is typically performed after checkpoint averaging (see [6.1](#6.1)). The exported models can be used directly with ONNX Runtime (see [3.2.3](#3.2.3)) or further optimized with TensorRT (see [6.3](#6.3)).

**Sources**: [zipvoice/bin/onnx_export.py:18-32]()

---

# Page: TensorRT Export

# TensorRT Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/tensorrt_export.py

</details>



## Purpose and Scope

This page documents the TensorRT export process for ZipVoice models, which converts PyTorch models into optimized TensorRT engines for maximum GPU inference performance on NVIDIA hardware. TensorRT provides significant speedups through kernel fusion, layer optimization, and mixed-precision execution.

For converting models to ONNX format (an intermediate step), see [ONNX Export](#6.2). For checkpoint preparation before export, see [Checkpoint Averaging](#6.1).

**Sources:** [zipvoice/bin/tensorrt_export.py:19-34]()

---

## Overview

The TensorRT export process converts a trained ZipVoice or ZipVoice-Distill model into a TensorRT engine file (`.plan` or `.trt`). This two-stage process first exports the PyTorch model to ONNX format, then compiles the ONNX model into a TensorRT engine with optimizations specific to the target GPU.

TensorRT engines are **hardware-specific** and **precision-specific**, meaning they must be built on or for the same GPU architecture where they will be deployed. The engines support:
- **Dynamic batching**: Process 1-N samples per inference call
- **FP16 precision**: Half-precision for 2x speed improvement
- **Optimized kernel fusion**: Automatic layer combining for reduced memory traffic
- **Dynamic shapes**: Variable sequence lengths up to 3000 frames

**Sources:** [zipvoice/bin/tensorrt_export.py:1-34]()

---

## Export Pipeline

The following diagram illustrates the complete TensorRT export pipeline:

```mermaid
graph TB
    subgraph "Input"
        PT_CKPT["PyTorch Checkpoint<br/>(model.pt or .safetensors)"]
        MODEL_CONFIG["Model Configuration<br/>(model.json)"]
        TOKEN_FILE["Token File<br/>(tokens.txt)"]
    end
    
    subgraph "Load Model"
        LOAD_CKPT["load_checkpoint()"]
        INIT_MODEL["Initialize ZipVoice<br/>or ZipVoiceDistill"]
    end
    
    subgraph "Preprocessing"
        SCALE_CONV["convert_scaled_to_non_scaled()<br/>Convert ScaledAdam params"]
        MONKEY_PATCH["Monkey-patch<br/>CompactRelPositionalEncoding"]
    end
    
    subgraph "ONNX Export"
        EXPORT_ONNX["export_onnx_fm_decoder()<br/>Export FM decoder only"]
        ONNX_FILE["fm_decoder.onnx"]
    end
    
    subgraph "TensorRT Compilation"
        TRT_KWARGS["get_trt_kwargs_dynamic_batch()<br/>Dynamic batch config"]
        CONVERT_TRT["convert_onnx_to_trt()<br/>Build TensorRT engine"]
        TRT_ENGINE["TensorRT Engine<br/>(.plan file)"]
    end
    
    PT_CKPT --> LOAD_CKPT
    MODEL_CONFIG --> INIT_MODEL
    TOKEN_FILE --> INIT_MODEL
    LOAD_CKPT --> INIT_MODEL
    INIT_MODEL --> SCALE_CONV
    SCALE_CONV --> MONKEY_PATCH
    MONKEY_PATCH --> EXPORT_ONNX
    EXPORT_ONNX --> ONNX_FILE
    ONNX_FILE --> CONVERT_TRT
    TRT_KWARGS --> CONVERT_TRT
    CONVERT_TRT --> TRT_ENGINE
```

**Export Pipeline Stages:**

| Stage | Function | Purpose |
|-------|----------|---------|
| Load Model | `load_checkpoint()` | Load PyTorch weights from `.pt` or `.safetensors` |
| Initialize Model | `ZipVoice()` / `ZipVoiceDistill()` | Construct model architecture |
| Scale Conversion | `convert_scaled_to_non_scaled()` | Convert ScaledAdam parameters to standard tensors |
| Monkey Patch | `CompactRelPositionalEncoding.extend_pe` | Modify positional encoding for ONNX compatibility |
| ONNX Export | `export_onnx_fm_decoder()` | Export FM decoder to ONNX format |
| TensorRT Build | `convert_onnx_to_trt()` | Compile ONNX to optimized TensorRT engine |

**Sources:** [zipvoice/bin/tensorrt_export.py:300-374]()

---

## Command-Line Usage

### Basic Usage

```bash
python3 -m zipvoice.bin.tensorrt_export \
    --model-name zipvoice_distill \
    --model-dir models/zipvoice_distill \
    --checkpoint-name model.pt \
    --trt-engine-file-name fm_decoder.fp16.max_batch_4.plan \
    --tensorrt-model-dir models/zipvoice_distill_trt
```

### Required Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--model-name` | Model type: `zipvoice` or `zipvoice_distill` | `zipvoice_distill` |
| `--model-dir` | Directory containing checkpoint and config files | `models/zipvoice_distill` |
| `--tensorrt-model-dir` | Output directory for TensorRT engine | `models/zipvoice_distill_trt` |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--checkpoint-name` | `model.pt` | Name of checkpoint file (`.pt` or `.safetensors`) |
| `--trt-engine-file-name` | `None` | Output TensorRT engine filename |
| `--max-batch-size` | `4` | Maximum batch size for dynamic batching |

**Sources:** [zipvoice/bin/tensorrt_export.py:190-240]()

---

## Required Input Files

The script expects three files in `--model-dir`:

```mermaid
graph LR
    MODEL_DIR["model_dir/"]
    CKPT["model.pt or<br/>checkpoint.safetensors"]
    CONFIG["model.json"]
    TOKENS["tokens.txt"]
    
    MODEL_DIR --> CKPT
    MODEL_DIR --> CONFIG
    MODEL_DIR --> TOKENS
```

| File | Purpose | Format |
|------|---------|--------|
| `model.pt` / `*.safetensors` | PyTorch checkpoint containing trained weights | PyTorch state dict or SafeTensors |
| `model.json` | Model architecture configuration | JSON dictionary with model hyperparameters |
| `tokens.txt` | Tokenizer vocabulary | One token per line |

The script validates that all three files exist before proceeding ([zipvoice/bin/tensorrt_export.py:308-316]()).

**Sources:** [zipvoice/bin/tensorrt_export.py:308-316]()

---

## Dynamic Batching Configuration

TensorRT engines support dynamic batching, allowing efficient processing of variable batch sizes without recompilation. The configuration uses min/opt/max shapes for optimization:

### Shape Configuration

```mermaid
graph TB
    subgraph "Input Dimensions"
        BATCH["Batch Size<br/>(N)"]
        SEQ["Sequence Length<br/>(T)"]
        FEAT["Feature Dimension<br/>(300 fixed)"]
    end
    
    subgraph "Min Shape"
        MIN_BATCH["min_batch_size = 1"]
        MIN_SEQ["min_seq_len = 100"]
    end
    
    subgraph "Opt Shape"
        OPT_BATCH["opt_batch_size = 2"]
        OPT_SEQ["opt_seq_len = 200"]
    end
    
    subgraph "Max Shape"
        MAX_BATCH["max_batch_size = 4<br/>(configurable)"]
        MAX_SEQ["max_seq_len = 3000"]
    end
    
    BATCH --> MIN_BATCH
    BATCH --> OPT_BATCH
    BATCH --> MAX_BATCH
    
    SEQ --> MIN_SEQ
    SEQ --> OPT_SEQ
    SEQ --> MAX_SEQ
```

The `get_trt_kwargs_dynamic_batch()` function defines shape profiles ([zipvoice/bin/tensorrt_export.py:112-131]()):

```python
min_shape = [(min_batch_size, min_seq_len, feat_dim), ...]  # (1, 100, 300)
opt_shape = [(opt_batch_size, opt_seq_len, feat_dim), ...]  # (2, 200, 300)
max_shape = [(max_batch_size, max_seq_len, feat_dim), ...]  # (4, 3000, 300)
```

**Optimization Strategy:**
- **Min shape**: Smallest expected input, rarely used
- **Opt shape**: Most common input size, optimized kernels built for this
- **Max shape**: Largest allowed input, memory allocation based on this

**Sources:** [zipvoice/bin/tensorrt_export.py:112-131]()

---

## TensorRT Engine Inputs

The exported TensorRT engine accepts four inputs:

| Input Name | Shape | Type | Description |
|------------|-------|------|-------------|
| `x` | `(N, T, 900)` | FP16 | Concatenated features: `[x, text_condition, speech_condition]` |
| `t` | `(N,)` | FP16 | Diffusion timestep (0.0 to 1.0) |
| `padding_mask` | `(N, T)` | BOOL | Padding mask (True = padding, False = valid) |
| `guidance_scale` | `(N,)` | FP16 | Guidance scale for distilled models (ZipVoice-Distill only) |

**Note:** The `guidance_scale` input is only present for `zipvoice_distill` models ([zipvoice/bin/tensorrt_export.py:281-284]()).

**Sources:** [zipvoice/bin/tensorrt_export.py:262-296]()

---

## ONNX Export Stage

Before TensorRT compilation, the FM decoder is exported to ONNX format:

```mermaid
graph LR
    subgraph "PyTorch Model"
        MODEL["ZipVoice or<br/>ZipVoiceDistill"]
        FM_DEC["fm_decoder<br/>(module)"]
    end
    
    subgraph "ONNX Export"
        TRACE["torch.jit.trace()"]
        EXPORT["torch.onnx.export()"]
    end
    
    subgraph "ONNX File"
        ONNX_MODEL["fm_decoder.onnx<br/>opset 18"]
    end
    
    MODEL --> FM_DEC
    FM_DEC --> TRACE
    TRACE --> EXPORT
    EXPORT --> ONNX_MODEL
```

The `export_onnx_fm_decoder()` function ([zipvoice/bin/tensorrt_export.py:242-298]()):
1. Creates example input tensors with batch size 2
2. Traces the `fm_decoder` module using `torch.jit.trace()`
3. Exports to ONNX with dynamic axes for batch size (N) and sequence length (T)
4. Uses ONNX opset version 18

**Dynamic Axes Configuration:**
```python
dynamic_axes = {
    'x': {0: 'N', 1: 'T'},
    't': {0: 'N'},
    'padding_mask': {0: 'N', 1: 'T'},
}
```

**Sources:** [zipvoice/bin/tensorrt_export.py:242-298]()

---

## TensorRT Compilation Process

The `convert_onnx_to_trt()` function compiles the ONNX model into a TensorRT engine ([zipvoice/bin/tensorrt_export.py:134-188]()):

```mermaid
graph TB
    ONNX["ONNX Model<br/>(fm_decoder.onnx)"]
    
    subgraph "TensorRT Builder"
        LOGGER["trt.Logger"]
        BUILDER["trt.Builder"]
        NETWORK["Create Network<br/>EXPLICIT_BATCH flag"]
        PARSER["trt.OnnxParser"]
    end
    
    subgraph "Configuration"
        CONFIG["BuilderConfig"]
        FP16["Set FP16 flag<br/>(if dtype=float16)"]
        PROFILE["Optimization Profile<br/>min/opt/max shapes"]
        DTYPE_SET["Set input/output<br/>tensor dtypes"]
    end
    
    subgraph "Build Engine"
        BUILD["build_serialized_network()"]
        ENGINE_BYTES["Serialized Engine"]
        SAVE["Write to .plan file"]
    end
    
    ONNX --> PARSER
    LOGGER --> BUILDER
    BUILDER --> NETWORK
    NETWORK --> PARSER
    
    BUILDER --> CONFIG
    CONFIG --> FP16
    CONFIG --> PROFILE
    NETWORK --> DTYPE_SET
    
    PARSER --> BUILD
    CONFIG --> BUILD
    BUILD --> ENGINE_BYTES
    ENGINE_BYTES --> SAVE
```

### Compilation Steps

1. **Initialize TensorRT components** ([zipvoice/bin/tensorrt_export.py:147-152]())
   - Create logger, builder, network with explicit batch flag
   - Create ONNX parser

2. **Parse ONNX model** ([zipvoice/bin/tensorrt_export.py:159-163]())
   - Load ONNX file and parse into TensorRT network

3. **Configure optimization profile** ([zipvoice/bin/tensorrt_export.py:165-182]())
   - Set min/opt/max shapes for each input
   - Set tensor data types (FP16/BF16/FP32)
   - Enable FP16 optimization if requested

4. **Build and serialize engine** ([zipvoice/bin/tensorrt_export.py:183-186]())
   - Compile network into optimized engine
   - Serialize to binary format and save

**Sources:** [zipvoice/bin/tensorrt_export.py:134-188]()

---

## Precision Configuration

The script supports multiple precision modes:

| Precision | TensorRT Flag | `torch.dtype` | Speedup | Memory |
|-----------|---------------|---------------|---------|--------|
| FP16 (default) | `BuilderFlag.FP16` | `torch.float16` | ~2x | 50% |
| BF16 | `BuilderFlag.BF16` | `torch.bfloat16` | ~2x | 50% |
| FP32 | None | `torch.float32` | 1x | 100% |

The default configuration uses FP16 ([zipvoice/bin/tensorrt_export.py:154-156]()), which provides the best balance of speed and accuracy. All input and output tensors are automatically configured to match the selected precision ([zipvoice/bin/tensorrt_export.py:176-181]()).

**Sources:** [zipvoice/bin/tensorrt_export.py:154-181]()

---

## Positional Encoding Monkey Patch

The script applies a monkey patch to `CompactRelPositionalEncoding.extend_pe` to ensure ONNX/TensorRT compatibility ([zipvoice/bin/tensorrt_export.py:56-109]()):

**Purpose:** The original `extend_pe()` method caches positional encodings and reuses them if the input size hasn't changed. However, this caching behavior is incompatible with ONNX's static graph representation.

**Solution:** The patched version always recomputes positional encodings, removing conditional logic that depends on `self.pe` state:

```python
# Original version checks: if self.pe.size(0) >= T * 2 - 1: return
# Patched version always recomputes positional encodings
```

This ensures deterministic behavior during ONNX tracing and TensorRT compilation.

**Sources:** [zipvoice/bin/tensorrt_export.py:56-109]()

---

## Output Files

The export process generates two files in `--tensorrt-model-dir`:

```mermaid
graph LR
    OUTPUT_DIR["tensorrt_model_dir/"]
    ONNX_OUT["fm_decoder.onnx<br/>(intermediate)"]
    TRT_OUT["*.plan or *.trt<br/>(final engine)"]
    
    OUTPUT_DIR --> ONNX_OUT
    OUTPUT_DIR --> TRT_OUT
```

| File | Purpose | Size | Required for Inference |
|------|---------|------|------------------------|
| `fm_decoder.onnx` | Intermediate ONNX format | ~500 MB | No (can be deleted) |
| `*.plan` / `*.trt` | TensorRT engine file | ~500 MB | Yes |

**Naming Convention:** The TensorRT engine filename typically encodes key parameters:
- `fm_decoder.fp16.max_batch_4.plan` - FP16 precision, max batch size 4

**Sources:** [zipvoice/bin/tensorrt_export.py:359-372]()

---

## Model Architecture Considerations

Only the **FM decoder** is exported to TensorRT ([zipvoice/bin/tensorrt_export.py:285-286]()):

```mermaid
graph TB
    subgraph "ZipVoice Model"
        TEXT_ENC["text_encoder<br/>(not exported)"]
        SPEECH_ENC["speech_encoder<br/>(not exported)"]
        FM_DEC["fm_decoder<br/>(exported to TensorRT)"]
    end
    
    subgraph "TensorRT Engine"
        TRT_FM["fm_decoder.plan<br/>Flow Matching Decoder"]
    end
    
    TEXT_ENC -.not exported.-> TRT_FM
    SPEECH_ENC -.not exported.-> TRT_FM
    FM_DEC --> TRT_FM
```

**Rationale:** The FM decoder is the performance bottleneck during inference, as it runs multiple times per sample (4-16 steps). The encoders run only once, so their optimization impact is minimal.

**Inference Pipeline:** Text and speech encoders remain in PyTorch, their outputs are passed to the TensorRT engine for iterative flow matching.

**Sources:** [zipvoice/bin/tensorrt_export.py:285-286]()

---

## Error Handling and Validation

The script performs several validation checks:

### Pre-Export Validation

1. **Directory existence** ([zipvoice/bin/tensorrt_export.py:309-310]())
   - Verifies `--model-dir` exists
   
2. **Required files** ([zipvoice/bin/tensorrt_export.py:311-313]())
   - Checks for checkpoint, `model.json`, and `tokens.txt`
   
3. **Checkpoint format** ([zipvoice/bin/tensorrt_export.py:340-345]())
   - Supports `.pt` and `.safetensors` formats
   - Raises error for unsupported formats

### ONNX Parsing Validation

During TensorRT compilation ([zipvoice/bin/tensorrt_export.py:159-163]()):
```python
if not parser.parse(f.read()):
    for error in range(parser.num_errors):
        print(parser.get_error(error))
    raise ValueError('failed to parse {}'.format(onnx_model))
```

**Sources:** [zipvoice/bin/tensorrt_export.py:309-345](), [zipvoice/bin/tensorrt_export.py:159-163]()

---

## Limitations and Considerations

| Limitation | Description | Impact |
|------------|-------------|--------|
| **Hardware-specific** | TensorRT engines are compiled for specific GPU architectures | Cannot transfer engines between different GPU models |
| **Fixed max shapes** | Maximum sequence length (3000) and batch size (configurable) set at build time | Inputs exceeding these limits will fail |
| **FP16 precision** | Some numerical differences compared to FP32 PyTorch | Negligible for TTS quality |
| **ONNX opset 18** | Requires TensorRT version supporting opset 18+ | Older TensorRT versions incompatible |
| **FM decoder only** | Text/speech encoders remain in PyTorch | Requires hybrid inference pipeline |

**Performance Trade-off:** While TensorRT provides significant speedups for the FM decoder, the overall system still requires PyTorch for encoding stages.

**Sources:** [zipvoice/bin/tensorrt_export.py:1-383]()

---

## Integration with Inference

TensorRT engines are designed for use with inference scripts that support TensorRT runtime. The typical inference flow:

```mermaid
graph LR
    INPUT["Input Text +<br/>Prompt Audio"]
    
    subgraph "PyTorch (CPU/GPU)"
        TEXT_ENC["Text Encoder"]
        SPEECH_ENC["Speech Encoder"]
    end
    
    subgraph "TensorRT Engine (GPU)"
        FM_ITER["FM Decoder<br/>(4-16 iterations)"]
    end
    
    subgraph "PyTorch (GPU)"
        VOCODER["Vocoder<br/>(Vocos)"]
    end
    
    OUTPUT["Audio Waveform"]
    
    INPUT --> TEXT_ENC
    INPUT --> SPEECH_ENC
    TEXT_ENC --> FM_ITER
    SPEECH_ENC --> FM_ITER
    FM_ITER --> VOCODER
    VOCODER --> OUTPUT
```

The TensorRT engine accelerates the most compute-intensive component (FM decoder) while maintaining compatibility with the existing PyTorch-based pipeline.

**Sources:** [zipvoice/bin/tensorrt_export.py:1-34]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



This section provides a technical deep dive into the LuxTTS/ZipVoice system architecture. It explains how the various components interact, the data flows between them, and the design principles that guide the implementation.

**Scope**: This page covers the overall system architecture and component relationships. For specific details on:
- System component interactions and data flow: see [System Architecture](#7.1)
- Model variant comparisons and use cases: see [Model Variants](#7.2)
- External libraries and their roles: see [Dependencies and Technology Stack](#7.3)
- Vocoder implementation details: see [Custom 48kHz Vocoder](#7.4)

**Sources**: README.md, requirements.txt, Diagram 1, Diagram 4

---

## Architectural Overview

LuxTTS implements a **four-layer architecture** that separates concerns between user interfaces, inference orchestration, model implementations, and data processing utilities.

### Layered System Design

```mermaid
graph TB
    subgraph Layer1["Layer 1: User Interface"]
        LuxTTS["zipvoice.luxvoice.LuxTTS"]
        InferZV["zipvoice.bin.infer_zipvoice"]
        InferDialog["zipvoice.bin.infer_zipvoice_dialog"]
        InferONNX["zipvoice.bin.infer_zipvoice_onnx"]
    end
    
    subgraph Layer2["Layer 2: Model Orchestration"]
        ZVDModel["ZipVoiceDistillModel"]
        ZVDialogModel["ZipVoiceDialogModel"]
        TextEncoder["TextEncoder"]
        FMDecoder["FMDecoder"]
    end
    
    subgraph Layer3["Layer 3: Core Components"]
        Tokenizer["EmiliaTokenizer / LibriTTSTokenizer / EspeakTokenizer"]
        FeatureExtractor["VocosFbank"]
        Vocoder["Vocos24kHz / Vocos48kHz"]
        Transcriber["AudioTranscriber"]
    end
    
    subgraph Layer4["Layer 4: Data Pipeline"]
        PrepDataset["zipvoice.bin.prepare_dataset"]
        PrepTokens["zipvoice.bin.prepare_tokens"]
        CompFbank["zipvoice.bin.compute_fbank"]
        Lhotse["lhotse.CutSet / RecordingSet / SupervisionSet"]
    end
    
    LuxTTS --> ZVDModel
    LuxTTS --> Vocoder
    LuxTTS --> Tokenizer
    LuxTTS --> FeatureExtractor
    LuxTTS --> Transcriber
    
    InferZV --> ZVDModel
    InferZV --> Vocoder
    InferZV --> Tokenizer
    
    InferDialog --> ZVDialogModel
    InferDialog --> Vocoder
    
    InferONNX --> TextEncoder
    InferONNX --> FMDecoder
    InferONNX --> Vocoder
    
    ZVDModel --> TextEncoder
    ZVDModel --> FMDecoder
    ZVDialogModel --> TextEncoder
    ZVDialogModel --> FMDecoder
    
    PrepDataset --> Lhotse
    PrepTokens --> Lhotse
    PrepTokens --> Tokenizer
    CompFbank --> Lhotse
    CompFbank --> FeatureExtractor
    
    Lhotse --> Train["zipvoice.bin.train_zipvoice"]
    Train --> ZVDModel
```

**Sources**: README.md:40-44, Diagram 1, Diagram 4

### Design Principles

The system follows these core architectural principles:

| Principle | Implementation | Benefits |
|-----------|---------------|----------|
| **Separation of Concerns** | User interfaces (`LuxTTS`, inference scripts) separate from model code | Enables multiple frontend options without duplicating logic |
| **Lazy Loading** | Lhotse manifests use lazy iteration, models downloaded on-demand from HuggingFace | Reduces memory footprint, supports large datasets |
| **Modular Components** | Tokenizers, feature extractors, vocoders are pluggable | Easy to swap implementations (e.g., 24kHz vs 48kHz vocoder) |
| **Progressive Refinement** | Data pipeline: TSV → Manifests → Tokens → Features → Training | Each stage produces reusable artifacts |
| **Multiple Export Paths** | PyTorch → ONNX → TensorRT | Supports diverse deployment environments |

**Sources**: README.md:108-110, requirements.txt, Diagram 1, Diagram 3

---

## Core Component Architecture

### Inference Stack

The inference system uses a **pipeline architecture** where each component transforms the input incrementally:

```mermaid
graph LR
    subgraph Input["Input Data"]
        PromptAudio["Prompt Audio<br/>(.wav/.mp3)"]
        PromptText["Prompt Text<br/>(str)"]
        TargetText["Target Text<br/>(str)"]
    end
    
    subgraph Processing["Processing Pipeline"]
        Transcribe["AudioTranscriber.transcribe()"]
        TokenizePrompt["EmiliaTokenizer.tokenize()"]
        ExtractFbank["VocosFbank.extract()"]
        TokenizeTarget["EmiliaTokenizer.tokenize()"]
        FlowMatch["ZipVoiceDistillModel.forward()"]
        VocoDecode["Vocos48kHz.decode()"]
    end
    
    subgraph Output["Output Data"]
        Waveform["torch.Tensor<br/>(1, T) @ 48kHz"]
    end
    
    PromptAudio --> Transcribe
    PromptAudio --> ExtractFbank
    PromptText --> TokenizePrompt
    Transcribe --> TokenizePrompt
    
    TokenizePrompt --> EncodeDict["encode_dict<br/>{tokens, features}"]
    ExtractFbank --> EncodeDict
    
    TargetText --> TokenizeTarget
    TokenizeTarget --> FlowMatch
    EncodeDict --> FlowMatch
    
    FlowMatch --> MelSpec["Mel Spectrogram<br/>(B, T, 100)"]
    MelSpec --> VocoDecode
    VocoDecode --> Waveform
```

**Key Classes and Methods**:

- **`LuxTTS.__init__()`** ([zipvoice/luxvoice.py]()): Loads all models and initializes components
- **`LuxTTS.encode_prompt()`** ([zipvoice/luxvoice.py]()): Processes reference audio into `encode_dict`
- **`LuxTTS.generate_speech()`** ([zipvoice/luxvoice.py]()): Synthesizes speech from text and `encode_dict`
- **`ZipVoiceDistillModel.forward()`**: Runs flow matching inference with configurable steps
- **`Vocos.decode()`**: Converts mel spectrogram to waveform

**Sources**: README.md:40-68, Diagram 4

### Model Component Hierarchy

The model architecture separates text encoding from acoustic generation:

```mermaid
graph TB
    subgraph Models["Model Implementations"]
        ZVBase["ZipVoiceBase<br/>(16 steps, guidance=1.0)"]
        ZVDistill["ZipVoiceDistill<br/>(8 steps, guidance=3.0)"]
        ZVDialog["ZipVoiceDialog<br/>(16 steps, mono)"]
        ZVDialogStereo["ZipVoiceDialogStereo<br/>(16 steps, stereo)"]
    end
    
    subgraph Components["Shared Components"]
        TE["TextEncoder<br/>(Transformer)"]
        FM["FMDecoder<br/>(Flow Matching)"]
        DM["DurationModel"]
    end
    
    subgraph Tokenizers["Tokenization"]
        Emilia["EmiliaTokenizer"]
        LibriTTS["LibriTTSTokenizer"]
        Espeak["EspeakTokenizer"]
        Dialog["DialogTokenizer"]
        Simple["SimpleTokenizer"]
    end
    
    ZVBase --> TE
    ZVBase --> FM
    ZVBase --> DM
    
    ZVDistill --> TE
    ZVDistill --> FM
    ZVDistill --> DM
    
    ZVDialog --> TE
    ZVDialog --> FM
    ZVDialog --> DM
    
    ZVDialogStereo --> TE
    ZVDialogStereo --> FM
    ZVDialogStereo --> DM
    
    TE --> Emilia
    TE --> LibriTTS
    TE --> Espeak
    TE --> Dialog
    TE --> Simple
```

**Component Descriptions**:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `TextEncoder` | Converts text tokens to embeddings | Transformer layers, attention heads |
| `FMDecoder` | Flow matching decoder for mel generation | Number of sampling steps, guidance scale |
| `DurationModel` | Predicts phoneme durations | Hidden dimensions, layers |
| Tokenizers | Text to token sequence conversion | Language-specific phoneme sets |

**Sources**: Diagram 5, README.md:108-110

---

## Training Pipeline Architecture

The training system implements a **three-stage preprocessing pipeline** followed by distributed training:

### Data Transformation Flow

```mermaid
graph TB
    subgraph Stage1["Stage 1: Manifest Generation"]
        TSV["TSV Files<br/>(audio_path, text, duration)"]
        PrepDS["prepare_dataset.py"]
        Recording["lhotse.RecordingSet"]
        Supervision["lhotse.SupervisionSet"]
        Cuts1["lhotse.CutSet"]
    end
    
    subgraph Stage2["Stage 2: Tokenization"]
        Cuts1Input["CutSet (from Stage 1)"]
        PrepTok["prepare_tokens.py"]
        TokenizerChoice["Select Tokenizer<br/>(--tokenizer-type)"]
        Cuts2["CutSet + tokens<br/>(custom field)"]
    end
    
    subgraph Stage3["Stage 3: Feature Extraction"]
        Cuts2Input["CutSet (from Stage 2)"]
        CompFbank["compute_fbank.py"]
        VocosFbank["VocosFbank.extract()"]
        Cuts3["CutSet + features<br/>(lhotse features)"]
    end
    
    subgraph Stage4["Stage 4: Training"]
        Cuts3Input["CutSet (from Stage 3)"]
        DataMod["TtsDataModule"]
        Sampler["BucketingSampler"]
        Collate["collate_fn()"]
        TrainLoop["train_zipvoice.py"]
        Loss["Flow Matching Loss"]
        Optimizer["ScaledAdam"]
        Checkpoint["epoch-X.pt"]
    end
    
    TSV --> PrepDS
    PrepDS --> Recording
    PrepDS --> Supervision
    Recording --> Cuts1
    Supervision --> Cuts1
    
    Cuts1 --> Cuts1Input
    Cuts1Input --> PrepTok
    PrepTok --> TokenizerChoice
    TokenizerChoice --> Cuts2
    
    Cuts2 --> Cuts2Input
    Cuts2Input --> CompFbank
    CompFbank --> VocosFbank
    VocosFbank --> Cuts3
    
    Cuts3 --> Cuts3Input
    Cuts3Input --> DataMod
    DataMod --> Sampler
    Sampler --> Collate
    Collate --> TrainLoop
    TrainLoop --> Loss
    Loss --> Optimizer
    Optimizer --> Checkpoint
    Checkpoint -.resume.-> TrainLoop
```

**Key Scripts**:

- **`prepare_dataset.py`**: Converts TSV to Lhotse manifests using `lhotse.RecordingSet.from_recordings()` and `lhotse.SupervisionSet.from_segments()`
- **`prepare_tokens.py`**: Adds tokenization via `EmiliaTokenizer`, `LibriTTSTokenizer`, or `EspeakTokenizer` 
- **`compute_fbank.py`**: Extracts mel features using `VocosFbank` with parallel processing
- **`train_zipvoice.py`**: Main training script with distributed data parallel (DDP) support

**Sources**: Diagram 3, requirements.txt:1-15

### Training Orchestration

```mermaid
graph LR
    subgraph DataLoading["Data Loading"]
        CutSet["lhotse.CutSet"]
        Bucketing["BucketingSampler<br/>(max_duration)"]
        DDP["DistributedSampler"]
        DataLoader["torch.DataLoader"]
    end
    
    subgraph ModelTraining["Model Training"]
        Forward["model.forward()"]
        FlowLoss["flow_matching_loss()"]
        Backward["loss.backward()"]
        ScaledAdam["ScaledAdam.step()"]
    end
    
    subgraph Checkpointing["Checkpointing"]
        SaveCkpt["save_checkpoint()"]
        AvgModel["generate_averaged_model.py"]
    end
    
    subgraph Logging["Logging"]
        TensorBoard["TensorBoard<br/>(loss, WER, grad_norm)"]
    end
    
    CutSet --> Bucketing
    Bucketing --> DDP
    DDP --> DataLoader
    
    DataLoader --> Forward
    Forward --> FlowLoss
    FlowLoss --> Backward
    Backward --> ScaledAdam
    
    ScaledAdam --> SaveCkpt
    SaveCkpt --> AvgModel
    
    Forward --> TensorBoard
    FlowLoss --> TensorBoard
    ScaledAdam --> TensorBoard
```

**Key Features**:

- **Bucketing**: Groups samples by duration to minimize padding (configured via `--max-duration`)
- **DDP**: Distributed training across multiple GPUs using `torch.nn.parallel.DistributedDataParallel`
- **Mixed Precision**: FP16 training with `torch.cuda.amp.autocast()`
- **Checkpoint Averaging**: `generate_averaged_model.py` averages last N checkpoints for stability

**Sources**: Diagram 3, requirements.txt:3-4, requirements.txt:9

---

## Export and Deployment Architecture

The system supports **three deployment paths** with progressively optimized runtimes:

### Model Export Pipeline

```mermaid
graph LR
    subgraph Training["Training Output"]
        PT_Ckpt["PyTorch Checkpoint<br/>epoch-X.pt"]
        Averaged["generate_averaged_model.py<br/>averaged_model.pt"]
    end
    
    subgraph ONNX_Path["ONNX Export Path"]
        ONNXExport["onnx_export.py"]
        TextEncONNX["text_encoder.onnx"]
        FMDecONNX["fm_decoder.onnx"]
        INT8Quant["INT8 Quantization<br/>*_int8.onnx"]
    end
    
    subgraph TRT_Path["TensorRT Path"]
        TRTExport["tensorrt_export.py"]
        TRTEngine[".trt engine<br/>(FP16/INT8)"]
    end
    
    subgraph Inference["Inference Runtimes"]
        PyTorchRT["PyTorch<br/>(GPU: >150x RT)"]
        ONNXRT["ONNX Runtime<br/>(Cross-platform)"]
        TensorRT["TensorRT<br/>(Max GPU perf)"]
    end
    
    PT_Ckpt --> Averaged
    Averaged --> ONNXExport
    Averaged --> TRTExport
    
    ONNXExport --> TextEncONNX
    ONNXExport --> FMDecONNX
    TextEncONNX --> INT8Quant
    FMDecONNX --> INT8Quant
    
    TextEncONNX --> TRTExport
    FMDecONNX --> TRTExport
    TRTExport --> TRTEngine
    
    Averaged --> PyTorchRT
    TextEncONNX --> ONNXRT
    FMDecONNX --> ONNXRT
    INT8Quant --> ONNXRT
    TRTEngine --> TensorRT
```

**Export Scripts**:

- **`generate_averaged_model.py`**: Averages model weights from multiple checkpoints
- **`onnx_export.py`**: Exports to ONNX format, separates text encoder and FM decoder
- **`tensorrt_export.py`**: Converts ONNX to TensorRT engine with FP16 optimization

**Runtime Characteristics**:

| Runtime | Speed | Memory | Portability | Use Case |
|---------|-------|--------|-------------|----------|
| PyTorch | >150x RT (GPU) | 1GB VRAM | CUDA required | Development, LuxTTS API |
| ONNX | Variable | ~500MB | CPU/GPU/Mobile | Cross-platform deployment |
| TensorRT | >200x RT (GPU) | <1GB VRAM | NVIDIA GPU only | Production inference |

**Sources**: README.md:16, README.md:24-25, Diagram 2, requirements.txt:12

---

## System Integration Points

### External Service Dependencies

```mermaid
graph TB
    subgraph HuggingFace["HuggingFace Hub"]
        ModelRepo["YatharthS/LuxTTS<br/>(model weights)"]
        SpaceDemo["YatharthS/LuxTTS<br/>(web demo)"]
    end
    
    subgraph GitHubDeps["GitHub Dependencies"]
        LinaCodec["ysharma3501/LinaCodec<br/>(audio codec)"]
    end
    
    subgraph PyPI["PyPI Packages"]
        PyTorchPkg["torch + torchaudio"]
        LhotsePkg["lhotse"]
        VocosPkg["vocos"]
        LibrosaPkg["librosa"]
        ONNXPkg["onnxruntime"]
    end
    
    subgraph LuxTTSSystem["LuxTTS System"]
        LuxAPI["zipvoice.luxvoice.LuxTTS"]
        InferScripts["Inference Scripts"]
        TrainScript["train_zipvoice.py"]
    end
    
    ModelRepo -.download models.-> LuxAPI
    ModelRepo -.download models.-> InferScripts
    
    SpaceDemo --> LuxAPI
    
    LinaCodec --> LuxAPI
    
    PyTorchPkg --> LuxAPI
    PyTorchPkg --> TrainScript
    LhotsePkg --> TrainScript
    VocosPkg --> LuxAPI
    LibrosaPkg --> LuxAPI
    ONNXPkg --> InferScripts
```

**Key Integration Points**:

- **HuggingFace Hub**: Automatic model download via `huggingface_hub.hf_hub_download()` on first use
- **LinaCodec**: Custom audio codec from GitHub repository, installed via git URL
- **Lhotse**: Speech data management for training pipeline, handles manifests and features
- **Vocos**: Vocoder implementation, extended with custom 48kHz variant
- **Librosa**: Audio loading and preprocessing (causes 10s init delay on first use)

**Sources**: README.md:3-13, README.md:56-57, requirements.txt:1-25

---

## Performance Characteristics

### Throughput Analysis

The system achieves different performance levels based on model variant and hardware:

| Configuration | Hardware | Speed | VRAM | Latency (10s audio) |
|---------------|----------|-------|------|---------------------|
| ZipVoice-Distill | RTX 4090 | >150x RT | <1GB | ~67ms |
| ZipVoice-Distill | CPU (16 cores) | >1x RT | N/A | ~10s |
| ZipVoice-Base | RTX 4090 | ~80x RT | <1GB | ~125ms |
| ONNX INT8 | CPU | ~0.5x RT | N/A | ~20s |
| TensorRT FP16 | RTX 4090 | >200x RT | <1GB | ~50ms |

**Performance Notes**:

- **LuxTTS API** uses ZipVoice-Distill (4 steps) for optimal speed/quality tradeoff
- **First inference** has 10s overhead due to `librosa` initialization
- **Batch processing** achieves near-linear speedup up to batch size 8
- **FP16 inference** can nearly double throughput (not yet implemented in LuxTTS)

**Sources**: README.md:16, README.md:24-25, README.md:112-114

---

This architecture enables LuxTTS to provide high-quality voice cloning at speeds exceeding 150x realtime while maintaining a memory footprint under 1GB VRAM, making it suitable for both research and production deployment.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt
- zipvoice/luxvoice.py

</details>



## Purpose and Scope

This document provides a technical overview of the LuxTTS/ZipVoice system architecture, explaining the overall system design, component relationships, and data flow patterns. It covers both the inference pipeline (how audio is generated from text) and the training pipeline (how models are prepared from raw data).

For detailed information about specific model variants and their differences, see [Model Variants](#7.2). For external dependencies and library integration, see [Dependencies and Technology Stack](#7.3). For the complete API reference of the main user interface, see [LuxTTS API Reference](#3.1).

---

## System Overview

The LuxTTS system is organized into four primary subsystems that operate independently but share common data formats and models:

1. **User Interface Layer** - High-level APIs and scripts for inference
2. **Model Layer** - Neural network components for text-to-speech generation
3. **Training Pipeline** - Data preparation and model training tools
4. **Optimization Layer** - Post-training model optimization and export

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "User Interface Layer"
        LuxTTS["LuxTTS class<br/>zipvoice/luxvoice.py"]
        InferZV["infer_zipvoice.py"]
        InferDLG["infer_zipvoice_dialog.py"]
        InferONNX["infer_zipvoice_onnx.py"]
    end
    
    subgraph "Model Layer"
        TextEncoder["Text Encoder<br/>Token → Embeddings"]
        FMDecoder["Flow Matching Decoder<br/>Conditional Generation"]
        Vocos48["Vocos Vocoder<br/>Mel → 48kHz Waveform"]
        EmiliaTokenizer["EmiliaTokenizer<br/>Text → Tokens"]
        VocosFbank["VocosFbank Extractor<br/>Audio → Features"]
        Transcriber["Audio Transcriber<br/>Audio → Text"]
    end
    
    subgraph "Training Pipeline"
        PrepareDataset["prepare_dataset.py<br/>TSV → Lhotse Manifests"]
        PrepareTokens["prepare_tokens.py<br/>Add Tokenization"]
        ComputeFbank["compute_fbank.py<br/>Extract Features"]
        TrainZipVoice["train_zipvoice.py<br/>Model Training"]
    end
    
    subgraph "Optimization Layer"
        GenAvgModel["generate_averaged_model.py<br/>Checkpoint Averaging"]
        ONNXExport["onnx_export.py<br/>PyTorch → ONNX"]
        TRTExport["tensorrt_export.py<br/>ONNX → TensorRT"]
    end
    
    LuxTTS --> TextEncoder
    LuxTTS --> FMDecoder
    LuxTTS --> Vocos48
    LuxTTS --> EmiliaTokenizer
    LuxTTS --> VocosFbank
    LuxTTS --> Transcriber
    
    InferZV --> TextEncoder
    InferZV --> FMDecoder
    InferZV --> Vocos48
    
    InferDLG --> TextEncoder
    InferDLG --> FMDecoder
    InferDLG --> Vocos48
    
    InferONNX --> TextEncoder
    InferONNX --> FMDecoder
    
    PrepareDataset --> PrepareTokens
    PrepareTokens --> ComputeFbank
    ComputeFbank --> TrainZipVoice
    
    TrainZipVoice --> TextEncoder
    TrainZipVoice --> FMDecoder
    
    TrainZipVoice --> GenAvgModel
    GenAvgModel --> ONNXExport
    GenAvgModel --> TRTExport
```

**Sources:** [README.md:1-135](), [zipvoice/luxvoice.py:1-53](), [requirements.txt:1-26]()

---

## Component Hierarchy

The system follows a layered architecture where higher-level components depend on lower-level primitives but not vice versa:

| Layer | Components | File Locations | Dependencies |
|-------|------------|----------------|--------------|
| **User Interface** | `LuxTTS`, inference scripts | `zipvoice/luxvoice.py`, `zipvoice/bin/infer_*.py` | Model Layer |
| **Model** | Neural networks, processors | `zipvoice/modeling/`, `zipvoice/modeling_utils.py` | PyTorch, HuggingFace Hub |
| **Data Processing** | Feature extraction, tokenization | `zipvoice/dataset.py`, `zipvoice/tokenizer.py` | Lhotse, Vocos |
| **Training** | Training loop, data loading | `zipvoice/bin/train_zipvoice.py` | All layers |
| **Optimization** | Export, quantization | `zipvoice/bin/*_export.py` | Model Layer |

**Sources:** [README.md:1-135](), [requirements.txt:1-26]()

---

## Inference Architecture

The inference pipeline transforms a prompt audio file and target text into synthesized speech. The `LuxTTS` class provides the primary interface for this workflow.

### LuxTTS Class Structure

```mermaid
graph TB
    subgraph "Initialization"
        Init["__init__()<br/>model_path, device, threads"]
        LoadModels["load_models_gpu() or<br/>load_models_cpu()"]
        HFHub["HuggingFace Hub<br/>Model Download"]
    end
    
    subgraph "Model Components Loaded"
        Model["model<br/>ZipVoice-Distill<br/>text_encoder + fm_decoder"]
        FeatureExt["feature_extractor<br/>VocosFbank<br/>24kHz features"]
        Vocos["vocos<br/>Custom 48kHz Vocoder"]
        Tokenizer["tokenizer<br/>EmiliaTokenizer"]
        Transcriber["transcriber<br/>Audio Transcription"]
    end
    
    subgraph "Instance State"
        DeviceState["device: str"]
        FreqRange["vocos.freq_range = 12000"]
    end
    
    Init --> LoadModels
    LoadModels --> HFHub
    HFHub --> Model
    HFHub --> FeatureExt
    HFHub --> Vocos
    HFHub --> Tokenizer
    HFHub --> Transcriber
    
    Model --> DeviceState
    FeatureExt --> DeviceState
    Vocos --> FreqRange
    Tokenizer --> DeviceState
    Transcriber --> DeviceState
```

**Sources:** [zipvoice/luxvoice.py:9-27]()

### Inference Data Flow

The inference process consists of two distinct phases executed by separate methods:

```mermaid
sequenceDiagram
    participant User
    participant LuxTTS
    participant Transcriber
    participant Tokenizer
    participant FeatureExt as VocosFbank
    participant Model
    participant Vocos
    
    Note over User,Vocos: Phase 1: encode_prompt()
    User->>LuxTTS: encode_prompt(prompt_audio, duration, rms)
    LuxTTS->>Transcriber: transcribe audio
    Transcriber-->>LuxTTS: prompt_text
    LuxTTS->>Tokenizer: tokenize(prompt_text)
    Tokenizer-->>LuxTTS: prompt_tokens
    LuxTTS->>FeatureExt: extract features
    FeatureExt-->>LuxTTS: prompt_features, prompt_features_lens
    LuxTTS->>LuxTTS: adjust RMS
    LuxTTS-->>User: encode_dict {prompt_tokens,<br/>prompt_features_lens,<br/>prompt_features, prompt_rms}
    
    Note over User,Vocos: Phase 2: generate_speech()
    User->>LuxTTS: generate_speech(text, encode_dict,<br/>num_steps, guidance_scale,<br/>t_shift, speed, return_smooth)
    LuxTTS->>Tokenizer: tokenize(text)
    Tokenizer-->>LuxTTS: text_tokens
    LuxTTS->>Model: flow_matching_sample(<br/>text_tokens, prompt_tokens,<br/>prompt_features, num_steps)
    Model-->>LuxTTS: mel_spectrogram
    LuxTTS->>Vocos: decode(mel_spectrogram)
    Vocos-->>LuxTTS: waveform @ 48kHz
    LuxTTS-->>User: final_wav tensor
```

**Sources:** [zipvoice/luxvoice.py:30-52](), [README.md:40-99]()

### Core Processing Functions

The `LuxTTS` class delegates to specialized utility functions for heavy processing:

| Function | Location | Purpose | Key Operations |
|----------|----------|---------|----------------|
| `load_models_gpu()` | `zipvoice/modeling_utils.py` | Initialize GPU inference | Download from HF Hub, load checkpoints, move to CUDA |
| `load_models_cpu()` | `zipvoice/modeling_utils.py` | Initialize CPU inference | Same as GPU but with ONNX optimization, thread config |
| `process_audio()` | `zipvoice/modeling_utils.py` | Extract prompt features | Transcribe → tokenize → extract fbank → normalize RMS |
| `generate()` | `zipvoice/modeling_utils.py` | GPU inference | Text encoding → flow matching → vocoder decode |
| `generate_cpu()` | `zipvoice/onnx_modeling.py` | CPU inference | Same as `generate()` but uses ONNX Runtime |

**Sources:** [zipvoice/luxvoice.py:1-2](), [zipvoice/luxvoice.py:14-24]()

---

## Training Architecture

The training pipeline transforms raw audio files and text transcriptions into trained neural network models. It follows a strict sequential process where each stage produces artifacts consumed by the next.

### Training Pipeline Flow

```mermaid
graph LR
    subgraph "Input Data"
        TSV["TSV Files<br/>audio_path | text | speaker_id"]
        WAV["Audio Files<br/>.wav format"]
    end
    
    subgraph "Stage 1: Manifest Generation"
        PrepDS["prepare_dataset.py"]
        RecSet["RecordingSet<br/>recordings.jsonl.gz"]
        SupSet["SupervisionSet<br/>supervisions.jsonl.gz"]
        CutSet1["CutSet<br/>cuts.jsonl.gz"]
    end
    
    subgraph "Stage 2: Tokenization"
        PrepTok["prepare_tokens.py<br/>--tokenizer emilia"]
        Tokenizers["Tokenizer Selection:<br/>emilia | libritts |<br/>espeak | dialog | simple"]
        CutSet2["CutSet with Tokens<br/>cuts_with_tokens.jsonl.gz"]
    end
    
    subgraph "Stage 3: Feature Extraction"
        CompFbank["compute_fbank.py"]
        VocosFbankExt["VocosFbank Extractor<br/>80-dim features"]
        CutSet3["CutSet with Features<br/>Stored in .lca format"]
    end
    
    subgraph "Stage 4: Model Training"
        TrainScript["train_zipvoice.py"]
        DataMod["TtsDataModule<br/>Lazy loading + batching"]
        TrainLoop["Training Loop<br/>Flow Matching Loss"]
        Checkpoints["Checkpoints<br/>epoch-*.pt"]
    end
    
    TSV --> PrepDS
    WAV --> PrepDS
    PrepDS --> RecSet
    PrepDS --> SupSet
    RecSet --> CutSet1
    SupSet --> CutSet1
    
    CutSet1 --> PrepTok
    PrepTok --> Tokenizers
    Tokenizers --> CutSet2
    
    CutSet2 --> CompFbank
    CompFbank --> VocosFbankExt
    VocosFbankExt --> CutSet3
    
    CutSet3 --> TrainScript
    TrainScript --> DataMod
    DataMod --> TrainLoop
    TrainLoop --> Checkpoints
```

**Sources:** [README.md:1-135]()

### Data Processing Scripts

Each training stage is implemented as an independent script with specific responsibilities:

```mermaid
graph TB
    subgraph "prepare_dataset.py"
        ReadTSV["Read TSV<br/>Parse audio_path, text, speaker_id"]
        CreateRec["Create RecordingSet<br/>Audio metadata"]
        CreateSup["Create SupervisionSet<br/>Text annotations"]
        CreateCuts["Create CutSet<br/>Combine recordings + supervisions"]
    end
    
    subgraph "prepare_tokens.py"
        LoadCuts["Load CutSet"]
        TokenizeText["Tokenize text field<br/>Using selected tokenizer"]
        AttachTokens["Attach tokens to cuts<br/>Store in custom field"]
        SaveTokenized["Save enriched CutSet"]
    end
    
    subgraph "compute_fbank.py"
        LoadTokenized["Load CutSet with tokens"]
        ExtractFbank["Extract VocosFbank features<br/>Parallel processing"]
        StoreLCA["Store features in LCA<br/>Lhotse Custom Attachment"]
        SaveFeatures["Save CutSet with features"]
    end
    
    subgraph "train_zipvoice.py"
        LoadFeatures["Load CutSet with features"]
        InitModel["Initialize ZipVoice model<br/>text_encoder + fm_decoder"]
        CreateDataLoader["TtsDataModule<br/>Dynamic batching"]
        TrainingLoop["Flow Matching Training<br/>ScaledAdam optimizer"]
        SaveCheckpoint["Save epoch checkpoints"]
    end
    
    ReadTSV --> CreateRec
    ReadTSV --> CreateSup
    CreateRec --> CreateCuts
    CreateSup --> CreateCuts
    
    LoadCuts --> TokenizeText
    TokenizeText --> AttachTokens
    AttachTokens --> SaveTokenized
    
    LoadTokenized --> ExtractFbank
    ExtractFbank --> StoreLCA
    StoreLCA --> SaveFeatures
    
    LoadFeatures --> InitModel
    LoadFeatures --> CreateDataLoader
    InitModel --> TrainingLoop
    CreateDataLoader --> TrainingLoop
    TrainingLoop --> SaveCheckpoint
```

**Sources:** [README.md:1-135]()

---

## Model Deployment Paths

Trained models can be deployed through multiple runtime configurations, each optimized for different performance characteristics and platform requirements.

### Deployment Pipeline

```mermaid
graph LR
    subgraph "Training Output"
        EpochCkpt["epoch-X.pt<br/>PyTorch Checkpoint"]
    end
    
    subgraph "Post-Processing"
        AvgScript["generate_averaged_model.py"]
        AvgCkpt["averaged_model.pt<br/>Improved stability"]
    end
    
    subgraph "Export Formats"
        ONNXScript["onnx_export.py"]
        ONNXModels["text_encoder.onnx<br/>fm_decoder.onnx"]
        ONNXInt8["text_encoder_int8.onnx<br/>fm_decoder_int8.onnx"]
        TRTScript["tensorrt_export.py"]
        TRTEngine["*.trt<br/>TensorRT Engine"]
    end
    
    subgraph "Runtime Paths"
        PyTorchRT["PyTorch Runtime<br/>LuxTTS class<br/>infer_zipvoice.py"]
        ONNXRT["ONNX Runtime<br/>infer_zipvoice_onnx.py"]
        TensorRTRT["TensorRT Runtime<br/>Embedded in PyTorch"]
    end
    
    EpochCkpt --> AvgScript
    AvgScript --> AvgCkpt
    
    AvgCkpt --> ONNXScript
    ONNXScript --> ONNXModels
    ONNXModels --> ONNXInt8
    
    AvgCkpt --> TRTScript
    ONNXModels --> TRTScript
    TRTScript --> TRTEngine
    
    AvgCkpt --> PyTorchRT
    ONNXModels --> ONNXRT
    ONNXInt8 --> ONNXRT
    TRTEngine --> TensorRTRT
```

**Sources:** [README.md:1-135]()

### Runtime Characteristics

| Runtime | Implementation | Precision | Relative Speed | Use Case |
|---------|----------------|-----------|----------------|----------|
| **PyTorch GPU** | `LuxTTS` + `load_models_gpu()` | FP32 | >150x realtime | Primary development, GPU inference |
| **PyTorch CPU** | `LuxTTS` + `load_models_cpu()` | FP32 | >1x realtime | CPU-only environments |
| **ONNX Runtime** | `infer_zipvoice_onnx.py` | FP32 or INT8 | Platform-dependent | Cross-platform deployment |
| **TensorRT** | TRT engine + PyTorch wrapper | FP16 | ~300x realtime | Maximum GPU performance |

**Sources:** [README.md:16-25](), [README.md:112-114]()

---

## Component Communication

### Model Component Interaction

The neural network models operate as a pipeline where each component transforms data for the next stage:

```mermaid
graph LR
    subgraph "Input Processing"
        TextIn["Target Text"]
        PromptAudio["Prompt Audio"]
        PromptText["Prompt Text"]
    end
    
    subgraph "Text Encoding"
        TextTokenizer["EmiliaTokenizer<br/>text_to_tokens()"]
        TextEncoder["Text Encoder<br/>tokens → embeddings"]
    end
    
    subgraph "Acoustic Feature Extraction"
        AudioFbank["VocosFbank<br/>audio → 80-dim features"]
        FeatureNorm["RMS Normalization"]
    end
    
    subgraph "Conditional Generation"
        FMDecoder["Flow Matching Decoder<br/>Conditional sampling"]
        FlowSteps["num_steps iterations<br/>t_shift, guidance_scale"]
    end
    
    subgraph "Waveform Synthesis"
        VocosDecoder["Vocos Vocoder<br/>mel → 48kHz waveform"]
        PostProcess["Speed adjustment<br/>Smooth interpolation"]
    end
    
    subgraph "Output"
        WaveformOut["torch.Tensor<br/>48000 Hz audio"]
    end
    
    TextIn --> TextTokenizer
    TextTokenizer --> TextEncoder
    
    PromptAudio --> AudioFbank
    PromptText --> TextTokenizer
    AudioFbank --> FeatureNorm
    
    TextEncoder --> FMDecoder
    FeatureNorm --> FMDecoder
    
    FMDecoder --> FlowSteps
    FlowSteps --> VocosDecoder
    
    VocosDecoder --> PostProcess
    PostProcess --> WaveformOut
```

**Sources:** [zipvoice/luxvoice.py:37-52](), [README.md:70-99]()

### Data Format Flow

The system maintains strict data format contracts between components:

| Stage | Input Format | Output Format | Storage Location |
|-------|--------------|---------------|------------------|
| **Tokenization** | String text | `torch.Tensor[seq_len]` int64 | In-memory or CutSet custom field |
| **Feature Extraction** | Audio waveform | `torch.Tensor[time, 80]` float32 | `.lca` files or HDF5 |
| **Text Encoding** | Token tensor | `torch.Tensor[seq_len, dim]` float32 | Transient (not persisted) |
| **Flow Matching** | Embeddings + features | `torch.Tensor[time, mel_dim]` float32 | Transient (not persisted) |
| **Vocoding** | Mel spectrogram | `torch.Tensor[samples]` float32 @ 48kHz | Final output |

**Sources:** [zipvoice/luxvoice.py:30-52]()

---

## Key Design Patterns

### Lazy Loading with Lhotse

The training pipeline leverages Lhotse's lazy loading to handle large datasets without loading everything into memory:

```mermaid
graph TB
    subgraph "Manifest Files"
        CutsJSON["cuts.jsonl.gz<br/>Metadata only"]
        FeaturesLCA["features.lca<br/>Binary features"]
    end
    
    subgraph "Runtime"
        LazyCut["CutSet iterator<br/>Loads on demand"]
        Batch["Dynamic batching<br/>Duration-based"]
        Worker["DataLoader workers<br/>Parallel loading"]
    end
    
    subgraph "Training Loop"
        GPU["GPU training<br/>Only current batch"]
    end
    
    CutsJSON --> LazyCut
    FeaturesLCA --> LazyCut
    LazyCut --> Batch
    Batch --> Worker
    Worker --> GPU
```

**Sources:** [requirements.txt:6]()

### Model Registry with HuggingFace Hub

The system uses HuggingFace Hub as a centralized model registry, enabling automatic downloads and version management:

```mermaid
graph LR
    subgraph "HuggingFace Hub"
        Repo["Repository<br/>YatharthS/LuxTTS"]
        ModelFiles["model.safetensors<br/>config.json"]
        VocosFiles["vocos_checkpoint.pt"]
        TokenizerFiles["tokenizer files"]
    end
    
    subgraph "Local Cache"
        HFCache["~/.cache/huggingface/<br/>Auto-managed"]
    end
    
    subgraph "Runtime"
        LoadFunc["load_models_gpu() or<br/>load_models_cpu()"]
        HubDownload["huggingface_hub<br/>download_snapshot()"]
    end
    
    LoadFunc --> HubDownload
    HubDownload --> Repo
    Repo --> ModelFiles
    Repo --> VocosFiles
    Repo --> TokenizerFiles
    
    ModelFiles --> HFCache
    VocosFiles --> HFCache
    TokenizerFiles --> HFCache
    
    HFCache --> LoadFunc
```

**Sources:** [zipvoice/luxvoice.py:10-11](), [requirements.txt:7](), [README.md:3-13]()

### Dual Runtime Strategy

The `LuxTTS` class supports both GPU and CPU execution with different implementations behind a unified interface:

```mermaid
graph TB
    subgraph "LuxTTS.__init__"
        DeviceCheck{"device == 'cpu'?"}
    end
    
    subgraph "CPU Path"
        LoadCPU["load_models_cpu()<br/>threads parameter"]
        ONNXModels["ONNX models<br/>text_encoder.onnx<br/>fm_decoder.onnx"]
        ONNXRuntime["onnxruntime<br/>InferenceSession"]
        GenCPU["generate_cpu()<br/>zipvoice/onnx_modeling.py"]
    end
    
    subgraph "GPU Path"
        LoadGPU["load_models_gpu()"]
        PyTorchModels["PyTorch models<br/>model.safetensors"]
        CUDARuntime["torch.cuda<br/>GPU acceleration"]
        GenGPU["generate()<br/>zipvoice/modeling_utils.py"]
    end
    
    DeviceCheck -->|Yes| LoadCPU
    DeviceCheck -->|No| LoadGPU
    
    LoadCPU --> ONNXModels
    ONNXModels --> ONNXRuntime
    ONNXRuntime --> GenCPU
    
    LoadGPU --> PyTorchModels
    PyTorchModels --> CUDARuntime
    CUDARuntime --> GenGPU
```

**Sources:** [zipvoice/luxvoice.py:13-18](), [zipvoice/luxvoice.py:47-50]()

---

## System Entry Points

The system provides multiple entry points depending on the user's workflow:

| Entry Point | File Path | Primary Use Case | Target User |
|-------------|-----------|------------------|-------------|
| **LuxTTS API** | `zipvoice/luxvoice.py` | Programmatic inference | Python developers |
| **Standard Inference** | `zipvoice/bin/infer_zipvoice.py` | Voice cloning CLI | Command-line users |
| **Dialog Inference** | `zipvoice/bin/infer_zipvoice_dialog.py` | Multi-speaker conversations | Audio producers |
| **ONNX Inference** | `zipvoice/bin/infer_zipvoice_onnx.py` | Cross-platform deployment | DevOps engineers |
| **Training** | `zipvoice/bin/train_zipvoice.py` | Model training | ML researchers |
| **HuggingFace Space** | External web interface | Browser-based demo | End users |
| **Google Colab** | Notebook interface | Interactive experimentation | Researchers, hobbyists |

**Sources:** [README.md:27-31](), [README.md:40-68]()

---

## Performance Characteristics

The system achieves high performance through several architectural optimizations:

### Inference Speed Optimizations

1. **Model Distillation**: ZipVoice-Distill reduces sampling steps from 16 to 8 (50% reduction)
2. **Default 4-Step Sampling**: LuxTTS API uses 4 steps for 75% faster inference
3. **Guidance Scale 3.0**: Optimized for quality-speed tradeoff
4. **Custom Vocoder**: 48kHz output with minimal overhead

### Memory Optimizations

1. **VRAM Usage**: Fits within 1GB VRAM for GPU inference
2. **Lazy Loading**: Training processes datasets larger than available RAM
3. **Streaming Features**: Features stored in LCA format with on-demand loading
4. **Dynamic Batching**: Variable-length sequences packed efficiently

**Sources:** [README.md:16-25](), [README.md:108-114]()

---

## Summary

The LuxTTS system architecture separates concerns across four primary subsystems:

1. **User Interface Layer** provides high-level abstractions (`LuxTTS` class) and specialized inference scripts
2. **Model Layer** implements the core neural network components with plug-and-play tokenizers and vocoders
3. **Training Pipeline** follows a staged approach (manifest → tokens → features → training) using Lhotse for data management
4. **Optimization Layer** enables production deployment through checkpoint averaging, ONNX export, and TensorRT optimization

The architecture prioritizes modularity, allowing users to choose their preferred entry point (API vs. CLI), runtime (PyTorch vs. ONNX), and deployment target (GPU vs. CPU) while maintaining consistent output quality.

**Sources:** [README.md:1-135](), [zipvoice/luxvoice.py:1-53](), [requirements.txt:1-26]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- zipvoice/bin/infer_zipvoice.py
- zipvoice/bin/infer_zipvoice_dialog.py

</details>



## Purpose and Scope

This document provides a comprehensive comparison of the four ZipVoice model variants available in the LuxTTS repository. It details the technical specifications, architectural differences, default parameters, and recommended use cases for each model type. For information about training models from scratch, see [Training](#5). For details on inference workflows and parameters, see [Command-Line Inference](#3.2).

## Model Variant Overview

The repository provides four distinct model variants, each optimized for specific use cases:

| Model Name | Class | Sampling Steps | Guidance Scale | Primary Use Case |
|------------|-------|----------------|----------------|------------------|
| **ZipVoice** | `ZipVoice` | 16 | 1.0 | Highest quality single-speaker TTS |
| **ZipVoice-Distill** | `ZipVoiceDistill` | 8 | 3.0 | Balanced quality/speed single-speaker TTS |
| **ZipVoice-Dialog** | `ZipVoiceDialog` | 16 | 1.5 | Mono conversational TTS |
| **ZipVoice-Dialog-Stereo** | `ZipVoiceDialogStereo` | 16 | 1.5 | Stereo conversational TTS with spatial separation |

All models use flow matching for generation and operate at 24kHz sampling rate (upgradeable to 48kHz via vocoder). The key differentiators are speed optimization, guidance strategy, and multi-speaker capabilities.

**Sources:** [zipvoice/bin/infer_zipvoice.py:102-105](), [zipvoice/bin/infer_zipvoice.py:732-741](), [zipvoice/bin/infer_zipvoice_dialog.py:76-79](), [README.md:108-114]()

## Standard TTS Model Variants

### ZipVoice

#### Model Class and Configuration

```mermaid
graph TB
    ZV["ZipVoice<br/>zipvoice/models/zipvoice.py"]
    INFER["infer_zipvoice.py<br/>--model-name zipvoice"]
    HF["HuggingFace Hub<br/>k2-fsa/ZipVoice/zipvoice/"]
    
    CONFIG["Default Parameters:<br/>num_step=16<br/>guidance_scale=1.0"]
    
    ZV --> INFER
    HF --> INFER
    CONFIG --> INFER
    
    FILES["model.pt<br/>model.json<br/>tokens.txt"]
    HF --> FILES
```

**Diagram: ZipVoice Model Loading Architecture**

The `ZipVoice` model represents the base, non-distilled architecture offering maximum quality at the cost of inference speed. It uses 16 sampling steps with minimal guidance (scale=1.0), which produces the highest fidelity output but requires approximately twice the computation time compared to the distilled variant.

**Key Characteristics:**
- **Sampling Strategy:** 16-step flow matching with classifier-free guidance scale of 1.0
- **Model Instantiation:** [zipvoice/bin/infer_zipvoice.py:800-803]()
- **Default Parameters:** [zipvoice/bin/infer_zipvoice.py:733-736]()
- **Checkpoint Location:** `k2-fsa/ZipVoice/zipvoice/model.pt` on HuggingFace Hub

**Sources:** [zipvoice/bin/infer_zipvoice.py:799-809](), [zipvoice/bin/infer_zipvoice.py:732-741]()

### ZipVoice-Distill

#### Model Class and Configuration

The `ZipVoiceDistill` model is a knowledge-distilled version optimized for speed while maintaining competitive quality. This is the model used by the LuxTTS API (see [LuxTTS API Reference](#3.1)).

```mermaid
graph TB
    ZVD["ZipVoiceDistill<br/>zipvoice/models/zipvoice_distill.py"]
    INFER["infer_zipvoice.py<br/>--model-name zipvoice_distill"]
    LUX["LuxTTS API<br/>zipvoice/luxvoice.py"]
    HF["HuggingFace Hub<br/>k2-fsa/ZipVoice/zipvoice_distill/"]
    
    CONFIG["Default Parameters:<br/>num_step=8<br/>guidance_scale=3.0"]
    
    ZVD --> INFER
    ZVD --> LUX
    HF --> INFER
    HF --> LUX
    CONFIG --> INFER
    CONFIG --> LUX
```

**Diagram: ZipVoice-Distill Model Usage**

**Key Characteristics:**
- **Sampling Strategy:** 8-step flow matching with stronger guidance (scale=3.0)
- **Speed Advantage:** Approximately 2× faster than base ZipVoice
- **Model Instantiation:** [zipvoice/bin/infer_zipvoice.py:805-809]()
- **Default Parameters:** [zipvoice/bin/infer_zipvoice.py:737-740]()
- **Quality Trade-off:** Near-identical quality to base model due to distillation training

The distilled model achieves its speed improvement through two mechanisms:
1. **Reduced Sampling Steps:** Halves the number of denoising iterations from 16 to 8
2. **Increased Guidance:** Compensates for fewer steps with stronger classifier-free guidance (3.0 vs 1.0)

**Sources:** [zipvoice/bin/infer_zipvoice.py:799-809](), [README.md:108-114]()

## Dialog TTS Model Variants

### ZipVoice-Dialog

#### Model Class and Configuration

```mermaid
graph TB
    ZVDLG["ZipVoiceDialog<br/>zipvoice/models/zipvoice_dialog.py"]
    INFER["infer_zipvoice_dialog.py<br/>--model-name zipvoice_dialog"]
    HF["HuggingFace Hub<br/>k2-fsa/ZipVoice/zipvoice_dialog/"]
    
    TOK["DialogTokenizer<br/>with [S1] [S2] tokens"]
    FEAT["VocosFbank<br/>num_channels=1"]
    
    CONFIG["Default Parameters:<br/>num_step=16<br/>guidance_scale=1.5"]
    
    ZVDLG --> INFER
    HF --> INFER
    TOK --> INFER
    FEAT --> INFER
    CONFIG --> INFER
```

**Diagram: ZipVoice-Dialog Model Architecture**

The `ZipVoiceDialog` model specializes in generating multi-speaker conversations in mono (single-channel) audio. It uses special speaker-turn tokens `[S1]` and `[S2]` to control speaker identity within the generated text.

**Key Characteristics:**
- **Audio Format:** Mono (single channel)
- **Speaker Representation:** Text-based speaker tokens (`[S1]`, `[S2]`)
- **Tokenizer:** `DialogTokenizer` with `spk_a_id` and `spk_b_id` [zipvoice/bin/infer_zipvoice_dialog.py:1196-1203]()
- **Model Instantiation:** [zipvoice/bin/infer_zipvoice_dialog.py:1209-1212]()
- **Feature Extractor:** `VocosFbank(num_channels=1)` [zipvoice/bin/infer_zipvoice_dialog.py:1243-1244]()
- **Text Chunking:** Chunks on speaker-turn boundaries via `chunk_tokens_dialog()` [zipvoice/bin/infer_zipvoice_dialog.py:514]()

**Input Format:**
The model accepts conversations formatted with speaker markers:
```
[S1]Hello, how are you?[S2]I'm doing great, thanks for asking!
```

**Sources:** [zipvoice/bin/infer_zipvoice_dialog.py:1208-1218](), [zipvoice/bin/infer_zipvoice_dialog.py:1242-1248]()

### ZipVoice-Dialog-Stereo

#### Model Class and Configuration

```mermaid
graph TB
    ZVDLGS["ZipVoiceDialogStereo<br/>zipvoice/models/zipvoice_dialog.py"]
    INFER["infer_zipvoice_dialog.py<br/>--model-name zipvoice_dialog_stereo"]
    HF["HuggingFace Hub<br/>k2-fsa/ZipVoice/zipvoice_dialog_stereo/"]
    
    TOK["DialogTokenizer<br/>with [S1] [S2] tokens"]
    FEAT["VocosFbank<br/>num_channels=2"]
    
    CONFIG["Default Parameters:<br/>num_step=16<br/>guidance_scale=1.5"]
    
    DECODE["Stereo Decoding:<br/>Left: Speaker 1<br/>Right: Speaker 2"]
    
    ZVDLGS --> INFER
    HF --> INFER
    TOK --> INFER
    FEAT --> INFER
    CONFIG --> INFER
    ZVDLGS --> DECODE
```

**Diagram: ZipVoice-Dialog-Stereo Model Architecture**

The `ZipVoiceDialogStereo` model extends the dialog capability to stereo output, spatially separating speakers across left and right audio channels. This creates a more immersive conversational experience.

**Key Characteristics:**
- **Audio Format:** Stereo (two channels)
- **Spatial Separation:** Speaker 1 → Left channel, Speaker 2 → Right channel
- **Feature Extraction:** Dual-channel processing [zipvoice/bin/infer_zipvoice_dialog.py:1245-1247]()
- **Model Instantiation:** [zipvoice/bin/infer_zipvoice_dialog.py:1214-1218]()
- **Vocoder Decoding:** Splits feature dimensions and decodes separately [zipvoice/bin/infer_zipvoice_dialog.py:749-757]()

**Prompt Audio Requirements:**
- **Option 1:** Stereo prompt audio (2 channels)
- **Option 2:** Two separate mono prompts (one per speaker) [zipvoice/bin/infer_zipvoice_dialog.py:869-881]()
  - System concatenates using silence padding from `--silence-wav`

**Decoding Process:**
```
pred_features (B, 2*feat_dim, T)
  ↓ split
wav_left = vocoder.decode(features[:, :feat_dim])
wav_right = vocoder.decode(features[:, feat_dim:2*feat_dim])
  ↓ concatenate
final_wav (2, T) → stereo output
```

**Sources:** [zipvoice/bin/infer_zipvoice_dialog.py:1214-1218](), [zipvoice/bin/infer_zipvoice_dialog.py:978-995]()

## Model Comparison Matrix

### Technical Specifications

| Specification | ZipVoice | ZipVoice-Distill | ZipVoice-Dialog | ZipVoice-Dialog-Stereo |
|--------------|----------|------------------|-----------------|------------------------|
| **Model Class** | `ZipVoice` | `ZipVoiceDistill` | `ZipVoiceDialog` | `ZipVoiceDialogStereo` |
| **Sampling Steps** | 16 | 8 | 16 | 16 |
| **Guidance Scale** | 1.0 | 3.0 | 1.5 | 1.5 |
| **Audio Channels** | 1 (mono) | 1 (mono) | 1 (mono) | 2 (stereo) |
| **Tokenizer** | Emilia/LibriTTS/Espeak/Simple | Emilia/LibriTTS/Espeak/Simple | Dialog | Dialog |
| **Speaker Support** | Single | Single | Multiple (mono) | Multiple (stereo) |
| **Relative Speed** | 1.0× (baseline) | ~2.0× | 1.0× | 1.0× |
| **Feature Extractor** | `VocosFbank(num_channels=1)` | `VocosFbank(num_channels=1)` | `VocosFbank(num_channels=1)` | `VocosFbank(num_channels=2)` |
| **HuggingFace Path** | `zipvoice/` | `zipvoice_distill/` | `zipvoice_dialog/` | `zipvoice_dialog_stereo/` |

### Default Inference Parameters

```mermaid
graph LR
    subgraph "Standard TTS"
        ZV_PARAMS["zipvoice:<br/>--num-step 16<br/>--guidance-scale 1.0<br/>--t-shift 0.5<br/>--speed 1.0"]
        ZVD_PARAMS["zipvoice_distill:<br/>--num-step 8<br/>--guidance-scale 3.0<br/>--t-shift 0.5<br/>--speed 1.0"]
    end
    
    subgraph "Dialog TTS"
        ZVDLG_PARAMS["zipvoice_dialog:<br/>--num-step 16<br/>--guidance-scale 1.5<br/>--t-shift 0.5<br/>--speed 1.0"]
        ZVDLGS_PARAMS["zipvoice_dialog_stereo:<br/>--num-step 16<br/>--guidance-scale 1.5<br/>--t-shift 0.5<br/>--speed 1.0"]
    end
```

**Diagram: Default Parameter Configuration by Model**

**Sources:** [zipvoice/bin/infer_zipvoice.py:732-741](), [zipvoice/bin/infer_zipvoice_dialog.py:142-153]()

## Model Selection Guide

### Decision Flowchart

```mermaid
graph TD
    START["Select Model Variant"]
    
    MULTI_SPEAKER{"Multiple<br/>speakers?"}
    STEREO{"Stereo<br/>output?"}
    PRIORITY{"Priority?"}
    
    ZV["ZipVoice<br/>Best quality<br/>16 steps"]
    ZVD["ZipVoice-Distill<br/>Balanced<br/>8 steps<br/>(Used by LuxTTS)"]
    ZVDLG["ZipVoice-Dialog<br/>Mono conversation<br/>16 steps"]
    ZVDLGS["ZipVoice-Dialog-Stereo<br/>Spatial separation<br/>16 steps"]
    
    START --> MULTI_SPEAKER
    MULTI_SPEAKER -->|No| PRIORITY
    MULTI_SPEAKER -->|Yes| STEREO
    
    PRIORITY -->|Quality| ZV
    PRIORITY -->|Speed| ZVD
    
    STEREO -->|No| ZVDLG
    STEREO -->|Yes| ZVDLGS
```

**Diagram: Model Selection Decision Tree**

### Use Case Recommendations

| Use Case | Recommended Model | Rationale |
|----------|------------------|-----------|
| **Voice Cloning (API)** | ZipVoice-Distill | Default in LuxTTS API; optimal speed/quality for production |
| **High-Quality Audiobooks** | ZipVoice | Maximum fidelity for single-speaker long-form content |
| **Interactive Applications** | ZipVoice-Distill | Real-time performance with >150× RT on GPU |
| **Podcast Conversations** | ZipVoice-Dialog | Natural multi-speaker dialog in standard mono format |
| **Immersive Audio Drama** | ZipVoice-Dialog-Stereo | Spatial speaker separation for enhanced listening experience |
| **CPU Inference** | ZipVoice-Distill | Only variant achieving >1× RT on CPU |

**Sources:** [README.md:16-25]()

## Model Implementation Details

### Class Inheritance and Tokenizer Mapping

```mermaid
graph TB
    subgraph "Standard TTS Models"
        ZV_CLS["ZipVoice<br/>zipvoice/models/zipvoice.py"]
        ZVD_CLS["ZipVoiceDistill<br/>zipvoice/models/zipvoice_distill.py"]
        
        ZV_TOK["EmiliaTokenizer<br/>LibriTTSTokenizer<br/>EspeakTokenizer<br/>SimpleTokenizer"]
        
        ZV_CLS --> ZV_TOK
        ZVD_CLS --> ZV_TOK
    end
    
    subgraph "Dialog TTS Models"
        ZVDLG_CLS["ZipVoiceDialog<br/>zipvoice/models/zipvoice_dialog.py"]
        ZVDLGS_CLS["ZipVoiceDialogStereo<br/>zipvoice/models/zipvoice_dialog.py"]
        
        DLG_TOK["DialogTokenizer<br/>zipvoice/tokenizer/tokenizer.py"]
        
        ZVDLG_CLS --> DLG_TOK
        ZVDLGS_CLS --> DLG_TOK
    end
```

**Diagram: Model Classes and Their Associated Tokenizers**

### Model Loading Logic

The inference scripts implement distinct loading patterns based on model variant:

**Standard TTS Loading** ([zipvoice/bin/infer_zipvoice.py:799-816]()):
```python
if params.model_name == "zipvoice":
    model = ZipVoice(**model_config["model"], **tokenizer_config)
else:
    assert params.model_name == "zipvoice_distill"
    model = ZipVoiceDistill(**model_config["model"], **tokenizer_config)

# Load checkpoint (supports both .pt and .safetensors)
if str(model_ckpt).endswith(".safetensors"):
    safetensors.torch.load_model(model, model_ckpt)
elif str(model_ckpt).endswith(".pt"):
    load_checkpoint(filename=model_ckpt, model=model, strict=True)
```

**Dialog TTS Loading** ([zipvoice/bin/infer_zipvoice_dialog.py:1208-1225]()):
```python
if params.model_name == "zipvoice_dialog":
    model = ZipVoiceDialog(**model_config["model"], **tokenizer_config)
else:
    assert params.model_name == "zipvoice_dialog_stereo"
    model = ZipVoiceDialogStereo(**model_config["model"], **tokenizer_config)

# Checkpoint loading follows same pattern
if str(model_ckpt).endswith(".safetensors"):
    safetensors.torch.load_model(model, model_ckpt)
elif str(model_ckpt).endswith(".pt"):
    load_checkpoint(filename=model_ckpt, model=model, strict=True)
```

**Key Configuration Files:**
- `model.json`: Contains architecture parameters and feature extraction configuration
- `tokens.txt`: Defines vocabulary for the tokenizer
- `model.pt` or `model.safetensors`: Trained model weights

**Sources:** [zipvoice/bin/infer_zipvoice.py:796-816](), [zipvoice/bin/infer_zipvoice_dialog.py:1196-1225]()

## Model Download and Caching

All models are hosted on HuggingFace Hub under the repository `k2-fsa/ZipVoice`. When no local `--model-dir` is specified, the inference scripts automatically download required files:

| Model Variant | HuggingFace Path | Files Downloaded |
|--------------|------------------|------------------|
| ZipVoice | `k2-fsa/ZipVoice/zipvoice/` | `model.pt`, `model.json`, `tokens.txt` |
| ZipVoice-Distill | `k2-fsa/ZipVoice/zipvoice_distill/` | `model.pt`, `model.json`, `tokens.txt` |
| ZipVoice-Dialog | `k2-fsa/ZipVoice/zipvoice_dialog/` | `model.pt`, `model.json`, `tokens.txt` |
| ZipVoice-Dialog-Stereo | `k2-fsa/ZipVoice/zipvoice_dialog_stereo/` | `model.pt`, `model.json`, `tokens.txt` |

Download logic: [zipvoice/bin/infer_zipvoice.py:772-782](), [zipvoice/bin/infer_zipvoice_dialog.py:1185-1194]()

**HuggingFace Mirror Support:**
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:101](), [zipvoice/bin/infer_zipvoice.py:772-782](), [zipvoice/bin/infer_zipvoice_dialog.py:75]()

---

# Page: Dependencies and Technology Stack

# Dependencies and Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- pyproject.toml
- requirements.txt

</details>



## Purpose and Scope

This document provides a comprehensive reference for all external dependencies used in the LuxTTS/ZipVoice system. It explains the role of each dependency, which components use them, and how they integrate into the overall architecture. For information about the system architecture that uses these dependencies, see [System Architecture](#7.1). For deployment-specific dependencies (ONNX, TensorRT), see [Model Optimization and Export](#6).

---

## Dependency Overview

The LuxTTS system relies on several categories of external libraries to provide its functionality. The complete dependency list is managed in [requirements.txt:1-26]() with additional optional dependencies in [pyproject.toml:11-14]().

### Dependency Categories

```mermaid
graph TB
    subgraph "Core Framework"
        TORCH["torch<br/>Deep Learning Framework"]
        TORCHAUDIO["torchaudio<br/>Audio I/O & Processing"]
        NUMPY["numpy<br/>Numerical Computing"]
    end
    
    subgraph "Speech Data Management"
        LHOTSE["lhotse<br/>Speech Data Pipelines"]
    end
    
    subgraph "Model Distribution"
        HF_HUB["huggingface_hub<br/>Model Download & Upload"]
        SAFETENSORS["safetensors<br/>Secure Tensor Storage"]
    end
    
    subgraph "Audio Processing"
        VOCOS["vocos<br/>24kHz Vocoder"]
        LINACODEC["LinaCodec<br/>Audio Tokenizer"]
        LIBROSA["librosa<br/>Audio Analysis"]
        PYDUB["pydub<br/>Format Conversion"]
    end
    
    subgraph "Text Processing"
        TRANSFORMERS["transformers<br/>Tokenization Infrastructure"]
        PIPER["piper_phonemize<br/>Phonetic Transcription"]
        JIEBA["jieba<br/>Chinese Word Segmentation"]
        PYPINYIN["pypinyin<br/>Chinese Pinyin Conversion"]
        CN2AN["cn2an<br/>Chinese Number Normalization"]
        INFLECT["inflect<br/>English Number Normalization"]
    end
    
    subgraph "Inference & Optimization"
        ONNX_RT["onnxruntime<br/>Cross-Platform Inference"]
    end
    
    subgraph "Training Infrastructure"
        TB["tensorboard<br/>Training Visualization"]
        EINOPS["einops<br/>Tensor Manipulation (optional)"]
    end
    
    TORCH -.-> TORCHAUDIO
    TORCH -.-> NUMPY
    HF_HUB -.-> SAFETENSORS
    TRANSFORMERS -.-> HF_HUB
```

**Sources:** [requirements.txt:1-26](), [pyproject.toml:11-14]()

---

## Core Framework Dependencies

### PyTorch Ecosystem

| Dependency | Version Constraint | Role | Primary Users |
|------------|-------------------|------|---------------|
| `torch` | None specified | Deep learning framework, automatic differentiation, GPU acceleration | All training and inference scripts |
| `torchaudio` | None specified | Audio I/O, resampling, spectrogram computation | `compute_fbank.py`, audio loading utilities |
| `numpy` | None specified | Numerical array operations, data preprocessing | Data loaders, audio processing |

**PyTorch** serves as the foundational framework for the entire system. All model architectures (`ZipVoice`, `ZipVoiceDistill`, `ZipVoiceDialog`) are implemented as `torch.nn.Module` subclasses. The framework provides:
- GPU acceleration via CUDA
- Automatic differentiation for training
- Distributed training support (DDP)
- Mixed precision training (FP16)

**Sources:** [requirements.txt:3-5]()

---

## Speech Data Management

### Lhotse

```mermaid
graph LR
    subgraph "Lhotse Pipeline"
        TSV["TSV Files"]
        REC["RecordingSet"]
        SUP["SupervisionSet"]
        CUTS["CutSet"]
    end
    
    subgraph "Processing Scripts"
        PREP["prepare_dataset.py"]
        TOK["prepare_tokens.py"]
        FBANK["compute_fbank.py"]
    end
    
    subgraph "Training"
        DATA_MOD["TtsDataModule"]
        TRAIN["train_zipvoice.py"]
    end
    
    TSV --> PREP
    PREP --> REC
    PREP --> SUP
    REC --> CUTS
    SUP --> CUTS
    
    CUTS --> TOK
    TOK --> CUTS
    CUTS --> FBANK
    FBANK --> CUTS
    
    CUTS --> DATA_MOD
    DATA_MOD --> TRAIN
```

**Lhotse** is the primary dependency for speech data management, providing:

- **Manifest System:** `RecordingSet`, `SupervisionSet`, and `CutSet` abstractions for organizing audio data
- **Lazy Loading:** Memory-efficient data loading without loading entire datasets into RAM
- **Parallel Processing:** Multi-process feature extraction and data augmentation
- **Format Support:** JSONL-based manifests for reproducibility and version control
- **Dataset Operations:** Filtering, shuffling, bucketing, and batching operations

Lhotse is used extensively in:
- `prepare_dataset.py` - Creates initial manifests from TSV files
- `prepare_tokens.py` - Adds tokenization information to cuts
- `compute_fbank.py` - Attaches acoustic features to cuts
- `train_zipvoice.py` - Loads training data via `TtsDataModule`

**Sources:** [requirements.txt:6]()

---

## Model Distribution

### HuggingFace Hub Integration

```mermaid
graph TB
    subgraph "Remote Repository"
        HF_REPO["k2-fsa/ZipVoice<br/>HuggingFace Hub Repository"]
    end
    
    subgraph "Model Checkpoints"
        ZV_CKPT["zipvoice-*.pt"]
        VOCOS_CKPT["vocos-24k.pt / vocos-48k.pt"]
    end
    
    subgraph "Download Logic"
        LUX["luxvoice.py<br/>__init__ method"]
        INFER["infer_zipvoice.py<br/>get_parser"]
        INFER_DLG["infer_zipvoice_dialog.py<br/>get_parser"]
        INFER_ONNX["infer_zipvoice_onnx.py<br/>get_parser"]
    end
    
    subgraph "Local Cache"
        CACHE["~/.cache/huggingface/hub"]
    end
    
    HF_REPO --> ZV_CKPT
    HF_REPO --> VOCOS_CKPT
    
    ZV_CKPT --> LUX
    ZV_CKPT --> INFER
    ZV_CKPT --> INFER_DLG
    ZV_CKPT --> INFER_ONNX
    
    VOCOS_CKPT --> LUX
    VOCOS_CKPT --> INFER
    
    LUX --> CACHE
    INFER --> CACHE
    INFER_DLG --> CACHE
    INFER_ONNX --> CACHE
```

**HuggingFace Hub** (`huggingface_hub`) provides automatic model distribution:

- **Automatic Downloads:** Models are downloaded on first use and cached locally
- **Version Control:** Models are tracked by commit hash or tag
- **Repository Structure:** `k2-fsa/ZipVoice` repository contains all pretrained models
- **API:** `hf_hub_download()` function for retrieving individual files

**Safetensors** (`safetensors`) is used for secure, fast tensor serialization, providing:
- Protection against arbitrary code execution (unlike pickle-based formats)
- Zero-copy tensor loading
- Cross-framework compatibility

Both dependencies are required in [pyproject.toml:8]() and [requirements.txt:7-8]() respectively.

**Sources:** [requirements.txt:7-8](), [pyproject.toml:8]()

---

## Audio Processing Stack

### Vocoder and Audio Codecs

| Component | Repository | Purpose | Usage Location |
|-----------|-----------|---------|----------------|
| **Vocos** | PyPI: `vocos` | Neural vocoder for mel-spectrogram → waveform conversion | `luxvoice.py`, `infer_zipvoice.py` |
| **LinaCodec** | GitHub: ysharma3501/LinaCodec | Audio tokenizer for compressed audio representations | Not directly used in main pipeline |
| **Librosa** | PyPI: `librosa` | Audio analysis, feature extraction, resampling | Audio preprocessing utilities |
| **Pydub** | PyPI: `pydub` | Audio format conversion (MP3, WAV, etc.) | Input audio loading |

**Vocos Vocoder:**
- Converts acoustic features (24-dimensional mel spectrograms) to audio waveforms
- Two variants: 24kHz (default) and 48kHz (custom, used by LuxTTS API)
- Uses `VocosFbank` feature extractor for consistent preprocessing
- Loaded from HuggingFace Hub: `k2-fsa/ZipVoice/vocos-24k.pt` or `vocos-48k.pt`

**LinaCodec:**
- Installed from custom GitHub repository: [requirements.txt:13]()
- Described as "highly compressive and rapid audio tokenizer" in [pyproject.toml:4]()
- Potential future use for audio tokenization approaches

**Sources:** [requirements.txt:10-14](), [pyproject.toml:4]()

---

## Text Processing and Tokenization

### Multi-Language Tokenization Stack

The system supports five different tokenizers for various languages and use cases:

```mermaid
graph TB
    subgraph "Tokenizer Infrastructure"
        TRANS["transformers<br/>Base Tokenization API"]
    end
    
    subgraph "Phonetic Tokenizers"
        PIPER["piper_phonemize<br/>IPA Phonetic Transcription"]
    end
    
    subgraph "Chinese Processing"
        JIEBA["jieba<br/>Word Segmentation"]
        PYPINYIN["pypinyin<br/>Pinyin Conversion"]
    end
    
    subgraph "Normalization"
        CN2AN["cn2an<br/>Chinese Number → Text"]
        INFLECT["inflect<br/>English Number → Text"]
    end
    
    subgraph "Tokenizer Implementations"
        EMILIA["EmiliaTokenizer"]
        LIBRITTS["LibriTTSTokenizer"]
        ESPEAK["EspeakTokenizer"]
        DIALOG["DialogTokenizer"]
        SIMPLE["SimpleTokenizer"]
    end
    
    TRANS --> EMILIA
    TRANS --> LIBRITTS
    TRANS --> DIALOG
    TRANS --> SIMPLE
    
    PIPER --> ESPEAK
    PIPER --> EMILIA
    
    JIEBA --> EMILIA
    PYPINYIN --> EMILIA
    
    CN2AN --> EMILIA
    CN2AN --> SIMPLE
    INFLECT --> EMILIA
    INFLECT --> SIMPLE
```

### Dependency Roles

**Transformers** (`transformers`):
- Provides base tokenizer infrastructure (e.g., `PreTrainedTokenizer`)
- Used in `tokenizer_base.py` for tokenizer implementation
- Supports vocabulary management and special token handling

**Piper Phonemize** (`piper_phonemize`):
- IPA (International Phonetic Alphabet) phoneme transcription
- Supports multiple languages: English, Spanish, French, German, etc.
- Installed from custom wheel repository: [requirements.txt:1]()
- Used by `EspeakTokenizer` and `EmiliaTokenizer`

**Chinese Text Processing:**
- **Jieba** (`jieba`) - Word segmentation for Chinese text
- **Pypinyin** (`pypinyin`) - Converts Chinese characters to pinyin romanization
- Both used exclusively by `EmiliaTokenizer` for Chinese language support

**Text Normalization:**
- **CN2AN** (`cn2an`) - Converts Chinese numbers to text (e.g., "一百" → "yī bǎi")
- **Inflect** (`inflect`) - Converts English numbers to text (e.g., "100" → "one hundred")
- Used by `EmiliaTokenizer` and `SimpleTokenizer`

**Setuptools Version Constraint:**
- `setuptools<81` - Required for compatibility with `piper_phonemize` installation
- Specified in [requirements.txt:25]()

**Sources:** [requirements.txt:1](), [requirements.txt:15-25]()

---

## Inference and Optimization

### ONNX Runtime

**ONNX Runtime** (`onnxruntime`) enables cross-platform deployment:

| Feature | Details |
|---------|---------|
| **Purpose** | Execute ONNX-exported models without PyTorch dependency |
| **Platforms** | Windows, Linux, macOS, ARM devices |
| **Optimizations** | Graph optimizations, quantization (INT8), operator fusion |
| **Usage** | `infer_zipvoice_onnx.py` script |
| **Export** | Models exported via `onnx_export.py` |

**Key Capabilities:**
- Runs exported text encoder (`text_encoder.onnx`) and FM decoder (`fm_decoder.onnx`)
- Supports INT8 quantization for reduced model size
- Provides consistent performance across different hardware
- Eliminates PyTorch runtime overhead

**TensorRT** (not in requirements.txt):
- Requires separate installation from NVIDIA
- Used by `tensorrt_export.py` for GPU-optimized inference
- Not a package dependency but an optional deployment target
- See [TensorRT Export](#6.3) for details

**Sources:** [requirements.txt:12]()

---

## Training Infrastructure

### Logging and Visualization

**TensorBoard** (`tensorboard`):
- Visualizes training metrics (loss curves, learning rates, gradient norms)
- Logs audio samples during training
- Integrated into `train_zipvoice.py` training loop
- Logs stored in experiment output directories

**Einops** (`einops` - optional):
- Tensor manipulation library for readable reshaping operations
- Listed as optional training dependency in [pyproject.toml:13]()
- Not required for basic training but may be used in advanced model architectures

**Sources:** [requirements.txt:9](), [pyproject.toml:12-14]()

---

## Dependency Installation

### Installation Methods

**Standard Installation:**
```bash
pip install -r requirements.txt
```

**Package Installation:**
The project itself can be installed as a package with:
```bash
pip install -e .
```

This installs the `Zipvoice` package with core dependencies (minimal: just `huggingface_hub`).

**Optional Training Dependencies:**
```bash
pip install -e ".[train]"
```

This adds `einops` for advanced training features.

### Custom Package Sources

The repository uses a custom wheel index for `piper_phonemize`:
```
--find-links https://k2-fsa.github.io/icefall/piper_phonemize.html
```

This ensures compatibility with the specific phonemization library required for tokenization.

**LinaCodec** is installed directly from GitHub:
```
git+https://github.com/ysharma3501/LinaCodec.git
```

**Sources:** [requirements.txt:1](), [requirements.txt:13](), [pyproject.toml:1-9]()

---

## Version Requirements and Compatibility

### Python Version

**Minimum Python Version:** 3.10
- Specified in [pyproject.toml:6]()
- Required for modern type hinting and performance features

### Build System

**UV Build** (`uv_build`):
- Modern Python build backend
- Version constraint: `>=0.9.6,<0.10.0`
- Specified in [pyproject.toml:17-18]()
- Used for building distribution packages

### Compatibility Notes

| Component | Compatibility Requirement | Reason |
|-----------|--------------------------|--------|
| `setuptools` | `<81` | Required for `piper_phonemize` installation |
| Python | `>=3.10` | Type hints, match statements, performance |
| PyTorch | Latest recommended | GPU acceleration features |
| CUDA | 11.8+ recommended | Optimal PyTorch GPU performance |

**Sources:** [requirements.txt:25](), [pyproject.toml:6](), [pyproject.toml:17-18]()

---

## Dependency Update Strategy

### Pinned vs. Unpinned

The project uses **unpinned versions** for most dependencies (no `==` version pins), allowing:
- Automatic security updates
- Bug fixes from upstream libraries
- Flexibility for users with existing environments

**Exceptions:**
- `setuptools<81` - Explicitly limited for compatibility
- `uv_build>=0.9.6,<0.10.0` - Build backend stability

This approach prioritizes compatibility over strict reproducibility. For production deployments, users should generate a `requirements-lock.txt` file with pinned versions using:
```bash
pip freeze > requirements-lock.txt
```

**Sources:** [requirements.txt:1-26](), [pyproject.toml:17-18]()

---

## Summary Table: Dependencies by Category

| Category | Dependencies | Count | Key Purpose |
|----------|-------------|-------|-------------|
| **Core Framework** | torch, torchaudio, numpy | 3 | Deep learning, GPU acceleration |
| **Data Management** | lhotse | 1 | Speech data pipelines, lazy loading |
| **Model Distribution** | huggingface_hub, safetensors | 2 | Model download, secure storage |
| **Audio Processing** | vocos, LinaCodec, librosa, pydub | 4 | Vocoding, audio I/O, format conversion |
| **Text Processing** | transformers, piper_phonemize, jieba, pypinyin, cn2an, inflect | 6 | Tokenization, normalization |
| **Inference** | onnxruntime | 1 | Cross-platform deployment |
| **Training** | tensorboard, einops | 2 | Logging, visualization |
| **Utilities** | setuptools | 1 | Build compatibility |
| **Total** | | **20** | Full system functionality |

**Sources:** [requirements.txt:1-26](), [pyproject.toml:1-18]()

---

# Page: Custom 48kHz Vocoder

# Custom 48kHz Vocoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



## Purpose and Scope

This document describes the custom 48kHz vocoder implementation used in LuxTTS, which converts acoustic features into high-fidelity audio waveforms. The vocoder operates at double the sampling rate (48kHz) compared to standard Vocos implementations (24kHz), providing enhanced audio clarity and quality.

For information about model architecture and variants, see [Model Variants](#7.2). For details on the inference process that uses the vocoder, see [LuxTTS API Reference](#3.1).

**Sources:** [README.md:1-135]()

---

## Overview

The vocoder is the final component in the TTS pipeline, responsible for converting intermediate acoustic representations (mel-spectrograms or similar features) into audible waveform data. LuxTTS differentiates itself from base ZipVoice by employing a custom vocoder trained to output 48kHz audio instead of the standard 24kHz, effectively doubling the audio bandwidth and improving perceived clarity.

### Key Characteristics

| Characteristic | Standard Vocos | LuxTTS Custom Vocoder |
|----------------|----------------|----------------------|
| **Sampling Rate** | 24kHz | 48kHz |
| **Nyquist Frequency** | 12kHz | 24kHz |
| **Audio Bandwidth** | Limited to 12kHz | Full range up to 24kHz |
| **Clarity** | Good | Enhanced |
| **Use Case** | General TTS | High-fidelity voice cloning |

The higher sampling rate allows the vocoder to reproduce frequencies up to 24kHz (compared to 12kHz for 24kHz audio), capturing more harmonic detail and resulting in crisper, more natural-sounding speech.

**Sources:** [README.md:23-24](), [README.md:108-111]()

---

## System Architecture

### Vocoder Position in Inference Pipeline

```mermaid
flowchart LR
    subgraph "Text Processing"
        TEXT["Target Text"]
        TOK["Tokenizer"]
        TOKENS["Token IDs"]
    end
    
    subgraph "Acoustic Modeling"
        PROMPT["Prompt Features<br/>(VocosFbank)"]
        DECODER["ZipVoice-Distill<br/>FM Decoder"]
        FEATURES["Acoustic Features<br/>(mel-like)"]
    end
    
    subgraph "Waveform Generation"
        VOCODER["Custom 48kHz Vocoder"]
        WAV["Audio Waveform<br/>torch.Tensor @ 48000Hz"]
    end
    
    TEXT --> TOK
    TOK --> TOKENS
    TOKENS --> DECODER
    PROMPT --> DECODER
    DECODER --> FEATURES
    FEATURES --> VOCODER
    VOCODER --> WAV
```

**Diagram: Vocoder Integration in LuxTTS Inference**

The vocoder receives acoustic features from the flow matching decoder and performs neural vocoding to produce the final 48kHz waveform. This is the last transformation step before audio is returned to the user.

**Sources:** [README.md:40-68]()

---

## Technical Implementation

### Vocos Foundation

The custom vocoder is built on the Vocos architecture, a convolutional neural network-based vocoder known for high-quality audio generation. The implementation leverages the `vocos` Python package as a dependency.

```mermaid
graph TB
    subgraph "Dependencies"
        VOCOS_PKG["vocos package"]
        LINA["LinaCodec<br/>github.com/ysharma3501/LinaCodec"]
        TORCH["PyTorch<br/>torch/torchaudio"]
    end
    
    subgraph "Vocoder Model"
        ARCH["Vocos Architecture<br/>(ConvNeXt backbone)"]
        WEIGHTS["48kHz Trained Weights<br/>(YatharthS/LuxTTS)"]
        MODEL["Custom Vocoder Instance"]
    end
    
    subgraph "Feature Extraction"
        FBANK["VocosFbank Extractor<br/>(Feature alignment)"]
    end
    
    VOCOS_PKG --> ARCH
    LINA --> ARCH
    TORCH --> ARCH
    ARCH --> MODEL
    WEIGHTS --> MODEL
    
    FBANK -.feature compatibility.-> MODEL
```

**Diagram: Vocoder Dependencies and Components**

**Sources:** [requirements.txt:1-26]()

### Model Loading

The vocoder is loaded as part of the `LuxTTS` class initialization. It is downloaded automatically from HuggingFace Hub if not already cached locally.

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant LUX as "LuxTTS.__init__()"
    participant HF as "HuggingFace Hub"
    participant VOCOS as "Vocoder Model"
    
    USER->>LUX: "LuxTTS('YatharthS/LuxTTS', device='cuda')"
    LUX->>HF: "Download vocoder weights"
    HF-->>LUX: "vocoder_48khz.pt"
    LUX->>VOCOS: "Load weights to device"
    VOCOS-->>LUX: "Vocoder instance"
    LUX-->>USER: "LuxTTS instance ready"
```

**Diagram: Vocoder Initialization Sequence**

The vocoder model is stored as an instance variable within the `LuxTTS` class and remains in memory for the duration of the session, avoiding repeated loading overhead.

**Sources:** [README.md:40-44]()

---

## Integration with LuxTTS API

### Vocoder Usage in Speech Generation

The vocoder is invoked during the `generate_speech()` method after the flow matching decoder produces acoustic features. The process follows this pattern:

```mermaid
flowchart TD
    START["generate_speech() called"]
    
    subgraph "Acoustic Generation"
        TOKENIZE["Tokenize target text<br/>(EmiliaTokenizer)"]
        FM_DECODE["Flow Matching Sampling<br/>(num_steps=4 default)"]
        FEATURES["Acoustic Features<br/>(B, T, D)"]
    end
    
    subgraph "Vocoding"
        VOCODER_CALL["self.vocoder.decode(features)"]
        WAVEFORM["Waveform Tensor<br/>(B, T_wav @ 48000Hz)"]
    end
    
    subgraph "Post-Processing"
        SQUEEZE["Remove batch dimension"]
        RETURN["Return torch.Tensor"]
    end
    
    START --> TOKENIZE
    TOKENIZE --> FM_DECODE
    FM_DECODE --> FEATURES
    FEATURES --> VOCODER_CALL
    VOCODER_CALL --> WAVEFORM
    WAVEFORM --> SQUEEZE
    SQUEEZE --> RETURN
```

**Diagram: Vocoder Call Flow in generate_speech()**

**Sources:** [README.md:59-68](), [README.md:91-92]()

### Code Entity Mapping

| Component | Code Entity | Location |
|-----------|-------------|----------|
| Vocoder class | Referenced in `LuxTTS` | `zipvoice/luxvoice.py` |
| Vocoder loading | `__init__` method | `zipvoice/luxvoice.py` |
| Vocoder inference | Called in `generate_speech` | `zipvoice/luxvoice.py` |
| Feature extractor | `VocosFbank` | Used in `encode_prompt` |
| Model source | `YatharthS/LuxTTS` | HuggingFace Hub |

**Sources:** [README.md:40-44](), [README.md:59-60]()

---

## Sampling Rate Conversion

### 24kHz vs 48kHz Processing

The custom vocoder processes acoustic features at a higher temporal resolution to support 48kHz output. This requires:

1. **Feature Alignment**: The feature extractor (VocosFbank) must be compatible with the vocoder's expected input format
2. **Upsampling**: Internal neural network layers upsample the acoustic features to match the 48kHz target sampling rate
3. **Bandwidth**: The model is trained to reconstruct frequencies up to the Nyquist limit of 24kHz

```mermaid
graph LR
    subgraph "Standard Vocos (24kHz)"
        FEAT24["Acoustic Features<br/>(~100 fps)"]
        UP24["Upsample Layers<br/>(240x)"]
        WAV24["Waveform<br/>24000 Hz"]
    end
    
    subgraph "Custom LuxTTS (48kHz)"
        FEAT48["Acoustic Features<br/>(~100 fps)"]
        UP48["Upsample Layers<br/>(480x)"]
        WAV48["Waveform<br/>48000 Hz"]
    end
    
    FEAT24 --> UP24
    UP24 --> WAV24
    
    FEAT48 --> UP48
    UP48 --> WAV48
```

**Diagram: Sampling Rate Comparison**

The upsampling ratio is approximately 480x (from ~100 feature frames per second to 48000 samples per second), compared to 240x for standard 24kHz vocoders.

**Sources:** [README.md:23-24](), [README.md:110]()

---

## Performance Characteristics

### Audio Quality Benefits

| Aspect | Impact |
|--------|--------|
| **Frequency Range** | Captures up to 24kHz (vs 12kHz), reproducing high-frequency consonants and harmonics more accurately |
| **Clarity** | Noticeable improvement in perceived crispness and definition |
| **Voice Cloning Fidelity** | Better preservation of speaker characteristics, especially timbre and vocal quality |
| **Perceived Naturalness** | Reduced "muffled" quality common in 24kHz TTS systems |

### Computational Considerations

The 48kHz vocoder has minimal computational overhead compared to 24kHz alternatives:

- **Inference Speed**: Still achieves >150x realtime on GPU
- **Memory Footprint**: Negligible increase (model size similar to 24kHz variants)
- **Compatibility**: Works on both GPU and CPU, with CPU inference >1x realtime

```mermaid
graph TB
    subgraph "Performance Metrics"
        GPU["GPU Inference<br/>>150x realtime<br/>Works with 48kHz vocoder"]
        CPU["CPU Inference<br/>>1x realtime<br/>Works with 48kHz vocoder"]
        VRAM["VRAM Usage<br/><1GB total<br/>Includes vocoder"]
    end
    
    subgraph "Quality Output"
        QUALITY["48kHz Audio<br/>Enhanced clarity<br/>Minimal overhead"]
    end
    
    GPU --> QUALITY
    CPU --> QUALITY
    VRAM -.memory efficient.-> GPU
```

**Diagram: Performance Profile with 48kHz Vocoder**

**Sources:** [README.md:24-25]()

---

## Usage Examples

### Basic Vocoder Output

When using the LuxTTS API, the vocoder is invoked automatically and outputs are always at 48kHz:

```python
# From README example
final_wav = lux_tts.generate_speech(text, encoded_prompt, num_steps=4)
# final_wav is a torch.Tensor with shape (num_samples,) at 48000 Hz

# Save to file
import soundfile as sf
final_wav = final_wav.numpy().squeeze()
sf.write('output.wav', final_wav, 48000)  # Note: 48000 Hz sample rate
```

### Sampling Parameters

The vocoder operates independently of the flow matching sampling parameters. Parameters like `num_steps`, `t_shift`, and `speed` affect the acoustic features fed into the vocoder, but the vocoder itself consistently outputs 48kHz audio:

```python
# Different sampling settings, same 48kHz output
final_wav_fast = lux_tts.generate_speech(text, encoded_prompt, num_steps=3)
final_wav_quality = lux_tts.generate_speech(text, encoded_prompt, num_steps=8)
# Both are 48kHz waveforms
```

**Sources:** [README.md:59-68](), [README.md:91-98]()

---

## Comparison with Base ZipVoice

### Key Differentiator

The custom 48kHz vocoder is one of the primary features distinguishing LuxTTS from the base ZipVoice implementation:

| Feature | ZipVoice | LuxTTS |
|---------|----------|--------|
| Base Architecture | Flow Matching TTS | Flow Matching TTS (same) |
| Sampling Steps | 16 steps (base) | 8 steps (distilled to 4) |
| Sampling Technique | Standard | Improved |
| **Vocoder** | **24kHz Vocos** | **Custom 48kHz Vocoder** |
| Output Quality | High | Higher (enhanced clarity) |

The 48kHz vocoder complements the distilled model and improved sampling to provide both speed and quality advantages over the base implementation.

**Sources:** [README.md:108-111]()

---

## Dependencies

### Required Packages

The vocoder implementation requires the following dependencies:

```
vocos                    # Base vocoder architecture
torch                    # PyTorch framework
torchaudio              # Audio processing utilities
LinaCodec               # Additional codec support (from custom fork)
```

These are automatically installed when following the LuxTTS installation instructions via `requirements.txt`.

**Sources:** [requirements.txt:3-4](), [requirements.txt:10](), [requirements.txt:13]()

---

## Model Distribution

### HuggingFace Hub

The custom 48kHz vocoder weights are distributed via HuggingFace Hub as part of the `YatharthS/LuxTTS` model repository. The vocoder is downloaded automatically on first use:

```python
lux_tts = LuxTTS('YatharthS/LuxTTS', device='cuda')
# Downloads vocoder (and other models) from HuggingFace if not cached
```

The model repository structure includes:
- Text encoder weights
- Flow matching decoder weights
- **Custom 48kHz vocoder weights**
- Tokenizer configuration

**Sources:** [README.md:3-4](), [README.md:40-44]()

---

## Summary

The custom 48kHz vocoder is a critical component of LuxTTS that enables high-fidelity voice cloning by operating at double the sampling rate of standard TTS vocoders. Key points:

1. **Doubled Sampling Rate**: 48kHz vs 24kHz standard, capturing frequencies up to 24kHz
2. **Enhanced Clarity**: Noticeable improvement in audio crispness and naturalness
3. **Minimal Overhead**: Maintains >150x realtime inference speed on GPU
4. **Seamless Integration**: Automatically used by LuxTTS API, transparent to users
5. **Key Differentiator**: Primary feature distinguishing LuxTTS from base ZipVoice

The vocoder is loaded once during initialization and used for all subsequent audio generation, making it both efficient and easy to use.

**Sources:** [README.md:1-135](), [requirements.txt:1-26]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- pyproject.toml

</details>



This section provides reference documentation for project configuration, licensing, and development environment setup. It covers the project metadata defined in `pyproject.toml`, licensing terms under Apache 2.0, and development best practices including version control exclusions.

For information about installation and runtime dependencies, see [Installation](#2.1). For training configuration and parameters, see [Training Configuration](#5.1).

---

## Project Configuration

The project configuration is defined in [pyproject.toml:1-22](), which specifies package metadata, dependencies, build system, and code quality tooling.

### Package Metadata

The project is distributed as `Zipvoice` (note: despite the repository name being LuxTTS, the PyPI package name is `Zipvoice`):

| Field | Value | Description |
|-------|-------|-------------|
| **name** | `"Zipvoice"` | Package name on PyPI |
| **version** | `"0.0.11"` | Current release version |
| **description** | Linacodec audio tokenizer description | Package description (note: appears to be outdated) |
| **requires-python** | `">=3.10"` | Minimum Python version required |
| **readme** | `"README.md"` | Long description source |

**Note**: The description field mentions "Linacodec" which appears to be legacy text. The actual package implements the ZipVoice TTS system.

### Dependency Structure

```mermaid
graph TB
    PKG["Zipvoice Package<br/>(pyproject.toml)"]
    
    subgraph "Core Dependencies"
        HF["huggingface_hub<br/>(required)"]
    end
    
    subgraph "Optional Dependencies [train]"
        EINOPS["einops<br/>(tensor operations)"]
    end
    
    subgraph "Runtime Dependencies (implicit)"
        TORCH["PyTorch<br/>(deep learning)"]
        LHOTSE["lhotse<br/>(data management)"]
        ICEFALL["icefall<br/>(training utilities)"]
        VOCOS["vocos<br/>(vocoder)"]
    end
    
    PKG --> HF
    PKG -.optional.-> EINOPS
    PKG -.implicit.-> TORCH
    PKG -.implicit.-> LHOTSE
    PKG -.implicit.-> ICEFALL
    PKG -.implicit.-> VOCOS
```

**Sources**: [pyproject.toml:1-14]()

#### Core Dependencies

Defined in [pyproject.toml:7-9]():

- **`huggingface_hub`**: Required for model downloading and HuggingFace Hub integration. Used by `LuxTTS` class in [zipvoice/luxvoice.py]() to fetch pretrained models.

#### Optional Dependencies

Defined in [pyproject.toml:11-14]():

- **`[train]` extra**: Installs `einops` for tensor manipulation operations. Required when running training scripts like [zipvoice/bin/train_zipvoice.py]().

Install with: `pip install Zipvoice[train]`

#### Implicit Dependencies

The package has additional dependencies that are not declared in `pyproject.toml` but are required at runtime. These should be installed separately:

- **PyTorch**: Core deep learning framework
- **lhotse**: Speech data management library
- **icefall**: Training utilities (optimizer, learning rate scheduling)
- **vocos**: Neural vocoder implementation
- Additional dependencies listed in repository's `requirements.txt`

**Note**: For a complete dependency installation, users should refer to the repository's installation instructions rather than relying solely on PyPI metadata.

### Build System

Defined in [pyproject.toml:16-18]():

| Component | Value | Purpose |
|-----------|-------|---------|
| **requires** | `uv_build>=0.9.6,<0.10.0` | Build backend requirement |
| **build-backend** | `uv_build` | Uses `uv` build system |

The project uses the modern `uv` build backend, which provides faster package building and installation compared to traditional setuptools.

### Code Quality Configuration

Defined in [pyproject.toml:20-21]():

```toml
[tool.ruff]
line-length = 120
```

The project uses **Ruff** for code linting and formatting with a maximum line length of 120 characters. Ruff is a fast Python linter written in Rust.

**Sources**: [pyproject.toml:1-22]()

---

## License

The project is licensed under the **Apache License 2.0**, a permissive open-source license that allows for both commercial and non-commercial use with certain conditions.

### License Overview

```mermaid
graph TB
    WORK["Licensed Work<br/>(LuxTTS/ZipVoice)"]
    
    subgraph "Granted Rights"
        COPY["Reproduce"]
        MODIFY["Prepare Derivative Works"]
        DISPLAY["Publicly Display"]
        PERFORM["Publicly Perform"]
        SUBLICENSE["Sublicense"]
        DIST["Distribute"]
    end
    
    subgraph "Conditions"
        LICENSE_COPY["Include License Copy"]
        NOTICES["Retain Copyright Notices"]
        STATE_CHANGES["State Modifications"]
        PATENT_GRANT["Patent License Grant"]
    end
    
    subgraph "Limitations"
        NO_WARRANTY["No Warranty"]
        NO_LIABILITY["Limited Liability"]
        NO_TRADEMARK["No Trademark Rights"]
    end
    
    WORK --> COPY
    WORK --> MODIFY
    WORK --> DISPLAY
    WORK --> PERFORM
    WORK --> SUBLICENSE
    WORK --> DIST
    
    COPY --> LICENSE_COPY
    MODIFY --> LICENSE_COPY
    DIST --> LICENSE_COPY
    
    COPY --> NOTICES
    MODIFY --> NOTICES
    DIST --> NOTICES
    
    MODIFY --> STATE_CHANGES
    
    WORK -.includes.-> PATENT_GRANT
    
    WORK --> NO_WARRANTY
    WORK --> NO_LIABILITY
    WORK --> NO_TRADEMARK
```

### Key License Terms

The Apache License 2.0 provides the following permissions and conditions:

#### Granted Permissions

Defined in [LICENSE:66-71]():

| Permission | Description |
|------------|-------------|
| **Reproduce** | Make copies of the work |
| **Derivative Works** | Create modified versions |
| **Public Display/Performance** | Show or run publicly |
| **Sublicense** | Grant licenses to others |
| **Distribute** | Share in source or object form |

#### Requirements for Distribution

Defined in [LICENSE:89-128]():

1. **Include License Copy**: Must provide a copy of the Apache License 2.0 to recipients
2. **Retain Notices**: Preserve copyright, patent, trademark, and attribution notices from the source
3. **State Modifications**: Mark any modified files with prominent change notices
4. **Include NOTICE File**: If present, distribute the NOTICE file with attribution information

#### Patent License Grant

Defined in [LICENSE:73-87]():

Contributors grant a perpetual, royalty-free patent license for patent claims covered by their contributions. This license terminates if you file patent litigation against the work.

#### Warranty Disclaimer

Defined in [LICENSE:143-151]():

The software is provided **"AS IS"** without warranties of any kind, including:
- No warranty of title
- No warranty of non-infringement
- No warranty of merchantability
- No warranty of fitness for particular purpose

#### Liability Limitation

Defined in [LICENSE:153-163]():

Contributors are not liable for damages arising from use of the work, including:
- Direct, indirect, special, or incidental damages
- Loss of goodwill, work stoppage, or computer failure
- Any commercial damages or losses

#### Trademarks

Defined in [LICENSE:138-141]():

The license does **not** grant permission to use trade names, trademarks, service marks, or product names of the licensor, except for reasonable attribution.

### Applying the License

To apply the Apache License 2.0 to derivative works, include this notice in your source files:

```
Copyright [year] [copyright holder]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

**Sources**: [LICENSE:1-202]()

---

## Development Setup

The development environment configuration is primarily defined by `.gitignore`, which specifies files and directories to exclude from version control.

### Git Ignore Categories

```mermaid
graph TB
    GITIGNORE[".gitignore<br/>Version Control Exclusions"]
    
    subgraph "Build Artifacts"
        PYCACHE["__pycache__/<br/>*.pyc, *.pyo"]
        DIST["dist/, build/<br/>*.egg-info/"]
        COMPILED["*.so<br/>(C extensions)"]
    end
    
    subgraph "Development Environments"
        VENV["venv/, .venv/<br/>env/, ENV/"]
        IDE_VSC[".vscode/"]
        IDE_PYCHARM[".idea/"]
        IDE_CURSOR[".cursorignore"]
    end
    
    subgraph "Testing & Quality"
        PYTEST[".pytest_cache/<br/>.coverage"]
        RUFF[".ruff_cache/"]
        MYPY[".mypy_cache/"]
    end
    
    subgraph "Data & Results"
        RESULTS["results/<br/>(training outputs)"]
        LOGS["*.log"]
        JUPYTER[".ipynb_checkpoints"]
    end
    
    subgraph "Package Managers"
        UV_LOCK["uv.lock<br/>.pdm.toml"]
        POETRY["poetry.lock"]
        PIPENV["Pipfile.lock"]
    end
    
    GITIGNORE --> PYCACHE
    GITIGNORE --> DIST
    GITIGNORE --> COMPILED
    
    GITIGNORE --> VENV
    GITIGNORE --> IDE_VSC
    GITIGNORE --> IDE_PYCHARM
    GITIGNORE --> IDE_CURSOR
    
    GITIGNORE --> PYTEST
    GITIGNORE --> RUFF
    GITIGNORE --> MYPY
    
    GITIGNORE --> RESULTS
    GITIGNORE --> LOGS
    GITIGNORE --> JUPYTER
    
    GITIGNORE --> UV_LOCK
    GITIGNORE --> POETRY
    GITIGNORE --> PIPENV
```

### Excluded File Categories

The `.gitignore` file organizes exclusions into logical categories:

#### Python Build Artifacts

Defined in [.gitignore:1-28]():

| Pattern | Purpose |
|---------|---------|
| `__pycache__/` | Compiled Python bytecode cache |
| `*.py[cod]` | Compiled Python files (.pyc, .pyo, .pyd) |
| `*.so` | Compiled C extension modules |
| `*.egg-info/`, `*.egg` | Package distribution metadata |
| `dist/`, `build/` | Package build outputs |
| `results/` | Training output directory |

**Note**: The `results/` directory (line 28) is specifically excluded to prevent large training checkpoints and logs from being committed.

#### Virtual Environments

Defined in [.gitignore:131-138]():

```
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/
```

All common Python virtual environment directory names are excluded. This prevents environment-specific packages from being committed.

#### IDE Configurations

Defined in [.gitignore:164-195]():

| IDE | Excluded Patterns |
|-----|-------------------|
| **PyCharm** | `.idea/` (commented by default) |
| **VS Code** | `.vscode/` (commented by default) |
| **Cursor** | `.cursorignore`, `.cursorindexingignore` |

**Note**: PyCharm and VS Code patterns are commented out by default, allowing developers to choose whether to commit IDE configurations for team consistency.

#### Testing and Code Quality

Defined in [.gitignore:40-53]() and [.gitignore:150-162]():

| Tool | Excluded Patterns | Purpose |
|------|-------------------|---------|
| **pytest** | `.pytest_cache/`, `.coverage` | Test execution cache and coverage reports |
| **Ruff** | `.ruff_cache/` | Linter cache files |
| **mypy** | `.mypy_cache/` | Type checking cache |
| **pytype** | `.pytype/` | Static type analysis cache |

#### Package Manager Lock Files

Defined in [.gitignore:91-119]():

The `.gitignore` includes comments about lock file policies:

| Manager | Lock File | Policy |
|---------|-----------|--------|
| **pipenv** | `Pipfile.lock` | Commented (not excluded by default) |
| **poetry** | `poetry.lock` | Commented (not excluded by default) |
| **pdm** | `pdm.lock` | Commented (not excluded by default) |
| **uv** | `uv.lock` | Commented (not excluded by default) |

**Recommendation**: Lock files should generally be committed for reproducibility, especially for applications. They are commented in `.gitignore` to allow this practice.

#### Jupyter Notebook Checkpoints

Defined in [.gitignore:79-80]():

```
.ipynb_checkpoints
```

Excludes Jupyter notebook automatic checkpoint files, which contain temporary state.

### Development Best Practices

Based on the `.gitignore` configuration:

1. **Use Virtual Environments**: Always develop within a virtual environment (`venv/`, `.venv/`, etc.) to isolate dependencies.

2. **Exclude Large Files**: The `results/` directory is ignored because training outputs (checkpoints, logs) can be several GB. Use external storage or model hubs for these artifacts.

3. **Cache Directories**: Development tools generate cache directories (`.ruff_cache/`, `.mypy_cache/`, `.pytest_cache/`). These are excluded as they can be regenerated.

4. **Lock Files**: Despite being commented in `.gitignore`, consider committing lock files (`uv.lock`, `poetry.lock`) for reproducible builds.

5. **IDE Configurations**: Decide as a team whether to commit IDE settings. The default excludes them, favoring individual developer preferences.

### Environment Variable Files

Defined in [.gitignore:131-132]():

```
.env
.venv
```

The `.env` pattern excludes environment variable files that may contain:
- API keys (e.g., HuggingFace tokens)
- Local file paths
- Sensitive configuration

**Security Note**: Never commit files containing API keys or credentials to version control.

**Sources**: [.gitignore:1-195]()

---

## File Organization Summary

The following table summarizes the reference documentation files and their purposes:

| File | Lines | Purpose | Key Information |
|------|-------|---------|-----------------|
| [pyproject.toml]() | 22 | Project metadata and configuration | Package name (`Zipvoice`), version (`0.0.11`), Python >=3.10, `uv` build system, Ruff line length (120) |
| [LICENSE]() | 202 | Legal terms and conditions | Apache License 2.0, grants broad permissions with attribution requirements |
| [.gitignore]() | 195 | Version control exclusions | Excludes build artifacts, virtual environments, IDE configs, caches, and `results/` directory |

### Configuration File Relationships

```mermaid
graph LR
    DEV["Developer"]
    
    subgraph "Project Configuration"
        PYPROJ["pyproject.toml<br/>Package Metadata"]
        LICENSE_FILE["LICENSE<br/>Apache 2.0"]
        GITIGNORE[".gitignore<br/>VC Exclusions"]
    end
    
    subgraph "Generated Artifacts"
        DIST_PKG["dist/Zipvoice-*.whl<br/>(ignored)"]
        VENV["venv/<br/>(ignored)"]
        CACHE[".ruff_cache/<br/>(ignored)"]
        RESULTS["results/<br/>(ignored)"]
    end
    
    subgraph "Source Control"
        GIT["Git Repository"]
    end
    
    DEV -->|"pip install"| PYPROJ
    PYPROJ -->|"builds to"| DIST_PKG
    PYPROJ -->|"specifies"| LICENSE_FILE
    
    GITIGNORE -->|"excludes"| DIST_PKG
    GITIGNORE -->|"excludes"| VENV
    GITIGNORE -->|"excludes"| CACHE
    GITIGNORE -->|"excludes"| RESULTS
    
    PYPROJ --> GIT
    LICENSE_FILE --> GIT
    GITIGNORE --> GIT
```

**Sources**: [pyproject.toml:1-22](), [LICENSE:1-202](), [.gitignore:1-195]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- pyproject.toml
- zipvoice/__init__.py

</details>



This page documents the project-level configuration files that define package metadata, dependencies, build settings, and development tooling for the LuxTTS/ZipVoice repository. These configurations control how the package is built, distributed, and installed.

For information about training configurations and hyperparameters, see [Training Configuration](#5.1). For development environment setup including .gitignore patterns, see [Development Setup](#8.3).

---

## Overview

The LuxTTS/ZipVoice project uses modern Python packaging standards defined in `pyproject.toml`. This single configuration file replaces legacy `setup.py` and `setup.cfg` files, providing a centralized location for:

- Package metadata and versioning
- Dependency specifications (runtime and optional)
- Build system configuration
- Development tool settings

**Sources:** [pyproject.toml:1-22]()

---

## Package Metadata

The project is configured with the following core metadata:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `Zipvoice` | Package name on PyPI and import name |
| `version` | `0.0.11` | Current release version |
| `description` | "Linacodec is a highly compressive and rapid audio tokenizer for audio models." | Package description (note: legacy description retained) |
| `readme` | `README.md` | Long description source file |
| `requires-python` | `>=3.10` | Minimum Python version requirement |

The package name `Zipvoice` matches the repository structure where all core modules reside in the `zipvoice/` directory.

**Sources:** [pyproject.toml:1-6]()

---

## Dependency Management

### Runtime Dependencies

The package declares a minimal set of required dependencies for basic functionality:

```toml
dependencies = [
  "huggingface_hub",
]
```

The `huggingface_hub` library is the only mandatory runtime dependency, enabling automatic model downloads from HuggingFace repositories. This minimal dependency approach ensures the base package remains lightweight.

**Sources:** [pyproject.toml:7-9]()

### Optional Dependencies

Training-specific dependencies are isolated in an optional dependency group:

```toml
[project.optional-dependencies]
train = [
  "einops",
]
```

Users can install training dependencies using:
```bash
pip install Zipvoice[train]
```

The `einops` library provides tensor manipulation utilities used during model training. By making training dependencies optional, users who only need inference capabilities avoid installing unnecessary packages.

**Important Note:** The repository uses many additional dependencies (PyTorch, Lhotse, etc.) that are not declared in `pyproject.toml`. These are managed separately through `requirements.txt` for development and production environments. See [Dependencies and Technology Stack](#7.3) for the complete dependency list.

**Sources:** [pyproject.toml:11-14]()

---

## Build System Configuration

The project uses `uv_build` as its build backend, which is a modern, fast Python build system:

```toml
[build-system]
requires = ["uv_build>=0.9.6,<0.10.0"]
build-backend = "uv_build"
```

### Build Backend Details

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `requires` | `uv_build>=0.9.6,<0.10.0` | Build system dependency with version constraints |
| `build-backend` | `uv_build` | Backend module that implements the build process |

The version constraint `>=0.9.6,<0.10.0` ensures compatibility while preventing breaking changes from future major releases.

**Sources:** [pyproject.toml:16-18]()

---

## Development Tool Configuration

### Ruff Configuration

The project configures Ruff, a fast Python linter and formatter, with a single setting:

```toml
[tool.ruff]
line-length = 120
```

This sets the maximum line length to 120 characters, which is more permissive than the default 88 characters used by Black. This longer line length accommodates complex tensor operations and model definitions common in deep learning codebases.

**Sources:** [pyproject.toml:20-21]()

---

## Package Initialization

The package initialization file configures runtime behavior through warning filters:

```python
import warnings

warnings.filterwarnings(
    "ignore",
    category=UserWarning,
    message="pkg_resources is deprecated as an API.*",
)
```

### Warning Suppression

This configuration suppresses deprecation warnings from `pkg_resources`, a legacy packaging API still used by some dependencies. The filter:

- **Category**: `UserWarning` - targets user-facing warnings
- **Message Pattern**: `"pkg_resources is deprecated as an API.*"` - matches specific deprecation messages
- **Action**: `"ignore"` - suppresses matching warnings

This prevents noise in the console output while the dependency ecosystem migrates to modern packaging APIs.

**Sources:** [zipvoice/__init__.py:1-8]()

---

## Configuration Architecture

The following diagram illustrates how configuration files interact with the package structure and build process:

```mermaid
graph TB
    subgraph "Configuration Files"
        PYPROJECT["pyproject.toml<br/>Package Metadata<br/>Dependencies<br/>Build System"]
        INIT["zipvoice/__init__.py<br/>Runtime Configuration<br/>Warning Filters"]
    end
    
    subgraph "Build Process"
        UV_BUILD["uv_build Backend<br/>Reads pyproject.toml"]
        WHEEL["Built Package<br/>Zipvoice-0.0.11.whl"]
    end
    
    subgraph "Package Installation"
        PIP["pip install"]
        HUGGINGFACE["huggingface_hub<br/>Runtime Dependency"]
        EINOPS["einops<br/>Optional train Dependency"]
    end
    
    subgraph "Runtime Behavior"
        IMPORT["import zipvoice"]
        FILTER["Warning Filters Applied"]
        MODULES["Module Loading"]
    end
    
    PYPROJECT --> UV_BUILD
    UV_BUILD --> WHEEL
    WHEEL --> PIP
    
    PIP --> HUGGINGFACE
    PIP -.optional.-> EINOPS
    
    HUGGINGFACE --> IMPORT
    EINOPS -.if installed.-> IMPORT
    
    IMPORT --> INIT
    INIT --> FILTER
    FILTER --> MODULES
```

**Diagram Description:** This diagram shows the lifecycle from configuration to runtime. The `pyproject.toml` file drives the build process through `uv_build`, producing a wheel package. During installation, pip resolves dependencies (mandatory `huggingface_hub` and optional `einops`). At runtime, the `__init__.py` file configures warning filters before module loading.

**Sources:** [pyproject.toml:1-22](), [zipvoice/__init__.py:1-8]()

---

## Dependency Resolution Flow

```mermaid
graph LR
    subgraph "pyproject.toml Declaration"
        BASE["dependencies = [<br/>huggingface_hub<br/>]"]
        OPTIONAL["[project.optional-dependencies]<br/>train = [einops]"]
    end
    
    subgraph "Installation Commands"
        CMD_BASE["pip install Zipvoice"]
        CMD_TRAIN["pip install Zipvoice[train]"]
    end
    
    subgraph "Installed Packages"
        PKG_HF["huggingface_hub<br/>Always Installed"]
        PKG_EINOPS["einops<br/>Conditionally Installed"]
    end
    
    BASE --> CMD_BASE
    BASE --> CMD_TRAIN
    OPTIONAL --> CMD_TRAIN
    
    CMD_BASE --> PKG_HF
    CMD_TRAIN --> PKG_HF
    CMD_TRAIN --> PKG_EINOPS
```

**Diagram Description:** This diagram illustrates the two installation paths and which dependencies are resolved in each case. Base installation only includes `huggingface_hub`, while the `[train]` extra adds `einops`.

**Sources:** [pyproject.toml:7-14]()

---

## Version Management

The project uses semantic versioning with the current version defined as:

```toml
version = "0.0.11"
```

### Version Number Structure

The version `0.0.11` follows the pattern `MAJOR.MINOR.PATCH`:

- **MAJOR (0)**: Pre-1.0 release indicating API instability
- **MINOR (0)**: Feature additions (backwards compatible in 1.0+)
- **PATCH (11)**: Bug fixes and minor updates

The `0.0.x` series indicates the project is in early development with no stability guarantees. Version bumps should be manually updated in [pyproject.toml:3]() before releases.

**Sources:** [pyproject.toml:3]()

---

## Build and Distribution Workflow

The following table summarizes common package management operations:

| Operation | Command | Description |
|-----------|---------|-------------|
| Install from PyPI | `pip install Zipvoice` | Install base package with runtime dependencies |
| Install with training | `pip install Zipvoice[train]` | Include optional training dependencies |
| Build package | `python -m build` | Generate wheel and sdist using uv_build |
| Install editable | `pip install -e .` | Development installation with live code changes |
| Check metadata | `pip show Zipvoice` | Display installed package information |

For editable installations during development, the package initialization and configuration remain active, ensuring consistent behavior between development and production environments.

**Sources:** [pyproject.toml:1-22]()

---

## Configuration Best Practices

### Minimal Runtime Dependencies

The configuration philosophy prioritizes a minimal runtime dependency footprint. Only `huggingface_hub` is required for basic functionality, with all other dependencies managed through:

- **Optional Dependencies**: Training-specific packages in `[project.optional-dependencies]`
- **External Requirements**: Full dependency specifications in `requirements.txt` (see [Dependencies and Technology Stack](#7.3))

This approach ensures users who only need inference capabilities don't install unnecessary training frameworks.

### Build System Stability

The pinned version constraint on `uv_build>=0.9.6,<0.10.0` prevents unexpected build failures from breaking changes. When upgrading the build backend:

1. Test builds with the new version locally
2. Update the version constraint in [pyproject.toml:17]()
3. Verify wheel contents match expectations
4. Test installation in a clean environment

**Sources:** [pyproject.toml:7-18]()

---

## Summary

The LuxTTS/ZipVoice project configuration provides:

1. **Minimal Runtime Footprint**: Only `huggingface_hub` required for inference
2. **Optional Training Dependencies**: `einops` available via `[train]` extra
3. **Modern Build System**: `uv_build` for fast, reliable package builds
4. **Development Tooling**: Ruff configured with 120-character line length
5. **Clean Runtime**: Warning filters for dependency deprecation messages

This configuration supports the project's dual use case: lightweight inference deployments and full-featured training environments.

**Sources:** [pyproject.toml:1-22](), [zipvoice/__init__.py:1-8]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE

</details>



This document describes the licensing terms governing the use, modification, and distribution of the LuxTTS/ZipVoice codebase. It explains the permissions, requirements, and limitations under the Apache License 2.0. For information about project configuration and package metadata, see [Project Configuration](#8.1). For development setup and contribution guidelines, see [Development Setup](#8.3).

---

## License Overview

The LuxTTS/ZipVoice codebase is distributed under the **Apache License 2.0**, a permissive open-source license approved by the Apache Software Foundation and the Open Source Initiative (OSI).

### License Location

The complete license text is available in [LICENSE:1-202]().

### License Version

- **License Type**: Apache License, Version 2.0
- **Effective Date**: January 2004
- **Official Reference**: http://www.apache.org/licenses/

**Sources**: [LICENSE:1-3]()

---

## Key Permissions

The Apache License 2.0 grants users broad permissions to use and modify the software:

```mermaid
graph TB
    subgraph "Apache 2.0 Permissions"
        LICENSE["Apache License 2.0"]
        
        subgraph "Copyright Permissions"
            REPRODUCE["Reproduce<br/>Make copies"]
            MODIFY["Prepare Derivative Works<br/>Modify source code"]
            DISPLAY["Publicly Display<br/>Show the Work"]
            PERFORM["Publicly Perform<br/>Execute the Work"]
            SUBLICENSE["Sublicense<br/>Grant licenses to others"]
            DISTRIBUTE["Distribute<br/>Share copies"]
        end
        
        subgraph "Patent Permissions"
            MAKE["Make<br/>Build/compile"]
            USE["Use<br/>Run software"]
            SELL["Offer to Sell<br/>Commercial use"]
            IMPORT["Import<br/>Cross-border transfer"]
            TRANSFER["Transfer<br/>Change ownership"]
        end
        
        subgraph "Scope"
            PERPETUAL["Perpetual<br/>No time limit"]
            WORLDWIDE["Worldwide<br/>All jurisdictions"]
            NON_EXCLUSIVE["Non-Exclusive<br/>Others retain rights"]
            NO_CHARGE["No-Charge<br/>Royalty-free"]
            IRREVOCABLE["Irrevocable<br/>Cannot be revoked"]
        end
    end
    
    LICENSE --> REPRODUCE
    LICENSE --> MODIFY
    LICENSE --> DISPLAY
    LICENSE --> PERFORM
    LICENSE --> SUBLICENSE
    LICENSE --> DISTRIBUTE
    
    LICENSE --> MAKE
    LICENSE --> USE
    LICENSE --> SELL
    LICENSE --> IMPORT
    LICENSE --> TRANSFER
    
    LICENSE --> PERPETUAL
    LICENSE --> WORLDWIDE
    LICENSE --> NON_EXCLUSIVE
    LICENSE --> NO_CHARGE
    LICENSE --> IRREVOCABLE
```

### Copyright License Grant

Under [LICENSE:66-71](), each contributor grants you a license to:

| Permission | Description | Applies To |
|------------|-------------|------------|
| **Reproduce** | Make copies of the software | Source and Object forms |
| **Prepare Derivative Works** | Modify, extend, or adapt the code | All components |
| **Publicly Display** | Show the software to others | Documentation, demos, UI |
| **Publicly Perform** | Execute the software publicly | Inference, training, APIs |
| **Sublicense** | Grant licenses to downstream users | Your distributions |
| **Distribute** | Share the software | Binary and source distributions |

### Patent License Grant

Under [LICENSE:73-87](), contributors grant patent licenses covering:

- Methods and processes implemented by the software
- Claims necessarily infringed by contributions
- Use, sale, import, and transfer of the Work

**Important**: Patent licenses terminate if you initiate patent litigation alleging that the Work infringes patents.

**Sources**: [LICENSE:66-87]()

---

## Requirements for Use and Redistribution

While the Apache License 2.0 is permissive, it imposes specific requirements when redistributing the software:

```mermaid
graph LR
    subgraph "Distribution Requirements"
        ORIGINAL["Original Work<br/>LuxTTS Source Code"]
        
        subgraph "Required Inclusions"
            LICENSE_COPY["Include LICENSE File<br/>Apache 2.0 text"]
            MODIFIED_NOTICE["Mark Modified Files<br/>If you changed them"]
            COPYRIGHT_NOTICE["Retain Copyright Notices<br/>From source form"]
            NOTICE_FILE["Include NOTICE File<br/>If present"]
        end
        
        subgraph "Distribution Forms"
            SOURCE["Source Distribution<br/>.py files, README"]
            BINARY["Binary Distribution<br/>.whl, .onnx, .trt"]
            MODIFIED["Modified Distribution<br/>Your derivatives"]
        end
        
        subgraph "Optional Additions"
            YOUR_COPYRIGHT["Add Your Copyright<br/>For modifications"]
            YOUR_LICENSE["Different License Terms<br/>For your additions only"]
            ATTRIBUTION["Attribution Notices<br/>As addendum"]
        end
    end
    
    ORIGINAL --> LICENSE_COPY
    ORIGINAL --> MODIFIED_NOTICE
    ORIGINAL --> COPYRIGHT_NOTICE
    ORIGINAL --> NOTICE_FILE
    
    LICENSE_COPY --> SOURCE
    LICENSE_COPY --> BINARY
    LICENSE_COPY --> MODIFIED
    
    MODIFIED_NOTICE --> SOURCE
    MODIFIED_NOTICE --> MODIFIED
    
    COPYRIGHT_NOTICE --> SOURCE
    COPYRIGHT_NOTICE --> MODIFIED
    
    SOURCE --> YOUR_COPYRIGHT
    BINARY --> YOUR_COPYRIGHT
    MODIFIED --> YOUR_COPYRIGHT
    
    YOUR_COPYRIGHT --> YOUR_LICENSE
    YOUR_COPYRIGHT --> ATTRIBUTION
```

### Mandatory Requirements

According to [LICENSE:89-122](), when redistributing the Work or Derivative Works, you must:

#### 1. Include License Copy
Provide recipients with a copy of the Apache License 2.0 text ([LICENSE:94-95]()).

**Implementation**: Include the [LICENSE:1-202]() file in your distribution.

#### 2. Mark Modified Files
If you change any files, add prominent notices stating the modifications ([LICENSE:97-98]()).

**Example**:
```python
# Modified by [Your Name] on [Date]
# Changes: Added custom tokenizer support
```

#### 3. Retain Attribution Notices
In Source form distributions, retain all copyright, patent, trademark, and attribution notices from the original ([LICENSE:100-104]()).

**Applicable To**: 
- Copyright notices in source files
- Patent declarations
- Trademark statements
- Attribution comments

#### 4. Include NOTICE File
If the Work includes a `NOTICE` text file, include its contents in distributions ([LICENSE:106-121]()).

**Note**: The current codebase does not include a NOTICE file, so this requirement does not apply.

### Optional Additions

You may optionally ([LICENSE:123-128]()):

- Add your own copyright statement for your modifications
- Apply different license terms to your additions (provided the original Work remains under Apache 2.0)
- Add attribution notices alongside (not replacing) the original notices

**Sources**: [LICENSE:89-128]()

---

## Code-to-License Mapping

The following diagram maps key codebase components to license terms:

```mermaid
graph TB
    subgraph "Codebase Components"
        ZIPVOICE["zipvoice/ Package"]
        BIN["zipvoice/bin/ Scripts"]
        LUXVOICE["zipvoice/luxvoice.py"]
        MODELS["zipvoice/model/ Architecture"]
        VOCOS["zipvoice/vocos.py"]
        
        subgraph "Generated Artifacts"
            CHECKPOINTS["Model Checkpoints<br/>.pt files"]
            ONNX["ONNX Models<br/>.onnx files"]
            TRT["TensorRT Engines<br/>.trt files"]
        end
        
        subgraph "Documentation"
            README["README.md"]
            PYPROJECT["pyproject.toml"]
        end
    end
    
    subgraph "License Terms"
        LICENSE_FILE["LICENSE File<br/>Apache 2.0"]
        
        subgraph "Applies To"
            SOURCE_CODE["Source Code<br/>All .py files"]
            OBJECT_CODE["Object Code<br/>Compiled artifacts"]
            DOCS["Documentation<br/>README, configs"]
        end
        
        subgraph "User Actions"
            USE_CODE["Use in Projects<br/>Import, run"]
            MODIFY_CODE["Modify Code<br/>Fork, adapt"]
            DISTRIBUTE_CODE["Distribute<br/>Share, publish"]
            COMMERCIAL["Commercial Use<br/>Sell, integrate"]
        end
    end
    
    ZIPVOICE --> SOURCE_CODE
    BIN --> SOURCE_CODE
    LUXVOICE --> SOURCE_CODE
    MODELS --> SOURCE_CODE
    VOCOS --> SOURCE_CODE
    
    CHECKPOINTS --> OBJECT_CODE
    ONNX --> OBJECT_CODE
    TRT --> OBJECT_CODE
    
    README --> DOCS
    PYPROJECT --> DOCS
    
    LICENSE_FILE --> SOURCE_CODE
    LICENSE_FILE --> OBJECT_CODE
    LICENSE_FILE --> DOCS
    
    SOURCE_CODE --> USE_CODE
    SOURCE_CODE --> MODIFY_CODE
    SOURCE_CODE --> DISTRIBUTE_CODE
    SOURCE_CODE --> COMMERCIAL
    
    OBJECT_CODE --> USE_CODE
    OBJECT_CODE --> DISTRIBUTE_CODE
    OBJECT_CODE --> COMMERCIAL
```

### Component-Specific Considerations

| Component | License Status | Notes |
|-----------|----------------|-------|
| `zipvoice/luxvoice.py` | Apache 2.0 | Primary API - can be modified and redistributed |
| `zipvoice/model/` | Apache 2.0 | Model architectures - derivatives allowed |
| `zipvoice/bin/*.py` | Apache 2.0 | Training/inference scripts - can be adapted |
| `zipvoice/vocos.py` | Apache 2.0 | Custom vocoder - can be extracted for other projects |
| Generated `.pt` checkpoints | Apache 2.0 | Treated as "Object form" of the Work |
| Generated `.onnx` models | Apache 2.0 | Exported models retain license |
| Generated `.trt` engines | Apache 2.0 | Optimized engines retain license |

**Sources**: [LICENSE:26-33](), [LICENSE:66-71]()

---

## Limitations and Disclaimers

The Apache License 2.0 includes important limitations on liability and warranties:

### No Warranty

According to [LICENSE:143-151](), the software is provided **"AS IS"** without any warranties, including:

- **Title**: No guarantee of ownership rights
- **Non-Infringement**: No guarantee against IP claims
- **Merchantability**: No guarantee of commercial fitness
- **Fitness for Purpose**: No guarantee it meets your needs

**Implication**: Users assume all risks when using or redistributing the Work.

### Limited Liability

Under [LICENSE:153-163](), contributors are **not liable** for:

- Direct damages
- Indirect damages
- Special, incidental, or consequential damages
- Loss of goodwill, work stoppage, computer failure
- Any commercial damages or losses

**Exception**: Liability may apply for deliberate and grossly negligent acts, or as required by applicable law.

### Trademark Restrictions

Per [LICENSE:138-141](), the license does **not** grant permission to use:

- Trade names of the Licensor
- Trademarks
- Service marks
- Product names

**Exception**: Reasonable and customary use for describing the origin of the Work.

**Practical Impact**: You may say "based on LuxTTS" but cannot imply endorsement without permission.

**Sources**: [LICENSE:138-163]()

---

## Contribution Terms

If you contribute code to the LuxTTS project, specific terms apply:

```mermaid
graph LR
    subgraph "Contribution Process"
        CONTRIBUTOR["You<br/>Contributor"]
        
        subgraph "Your Work"
            MODIFICATION["Code Modification"]
            ADDITION["New Feature"]
            BUG_FIX["Bug Fix"]
            DOCUMENTATION["Documentation"]
        end
        
        subgraph "Submission"
            PR["Pull Request<br/>GitHub"]
            ISSUE["Issue with Patch"]
            EMAIL["Direct Submission"]
        end
        
        subgraph "License Terms"
            APACHE_TERMS["Apache 2.0 Terms<br/>Automatic"]
            NO_ADDITIONAL["No Additional Terms<br/>Unless explicit agreement"]
        end
        
        subgraph "Result"
            INCORPORATED["Incorporated into Work"]
            SAME_LICENSE["Under Same License<br/>Apache 2.0"]
        end
    end
    
    CONTRIBUTOR --> MODIFICATION
    CONTRIBUTOR --> ADDITION
    CONTRIBUTOR --> BUG_FIX
    CONTRIBUTOR --> DOCUMENTATION
    
    MODIFICATION --> PR
    ADDITION --> PR
    BUG_FIX --> PR
    DOCUMENTATION --> PR
    
    MODIFICATION --> ISSUE
    ADDITION --> ISSUE
    
    PR --> APACHE_TERMS
    ISSUE --> APACHE_TERMS
    EMAIL --> APACHE_TERMS
    
    APACHE_TERMS --> NO_ADDITIONAL
    
    APACHE_TERMS --> INCORPORATED
    INCORPORATED --> SAME_LICENSE
```

### Default Contribution Terms

Under [LICENSE:130-136](), unless you explicitly state otherwise:

- **Automatic License**: Contributions are automatically submitted under Apache 2.0 terms
- **No Additional Terms**: Your contribution does not add new license conditions
- **Contributor Status**: You become a "Contributor" as defined in [LICENSE:62-64]()

### Separate Agreements

The automatic license terms do not prevent separate license agreements between contributors and the project maintainers ([LICENSE:134-136]()).

**Sources**: [LICENSE:130-136](), [LICENSE:62-64]()

---

## Practical Guidelines

### For End Users

If you are **using** LuxTTS in your project:

| Scenario | Requirements | Permitted |
|----------|--------------|-----------|
| Import `zipvoice` in your code | None | ✅ Yes |
| Run inference scripts | None | ✅ Yes |
| Use pre-trained models | None | ✅ Yes |
| Commercial applications | None | ✅ Yes |
| Closed-source projects | None | ✅ Yes |

**Action Required**: None. You may use the library without restriction.

### For Redistributors

If you are **distributing** LuxTTS (modified or unmodified):

| Scenario | Requirements | Permitted |
|----------|--------------|-----------|
| Share source code | Include [LICENSE:1-202]() | ✅ Yes |
| Distribute compiled packages | Include [LICENSE:1-202]() | ✅ Yes |
| Publish Docker images | Include [LICENSE:1-202]() in image | ✅ Yes |
| Modified source code | Include [LICENSE:1-202](), mark changes | ✅ Yes |
| Rename project | Include [LICENSE:1-202](), note origin | ✅ Yes |
| Different license for modifications | Keep original Apache 2.0, add your license | ✅ Yes (carefully) |

**Action Required**: Always include the LICENSE file and comply with Section 4 requirements ([LICENSE:89-128]()).

### For Contributors

If you are **contributing** to LuxTTS:

1. Ensure your contribution is your own work or properly licensed
2. Understand that your contribution will be licensed under Apache 2.0
3. Add copyright notice to new files (optional):
   ```python
   # Copyright [Year] [Your Name]
   # Licensed under the Apache License, Version 2.0
   ```
4. If making substantial modifications, add a notice to affected files

**Sources**: [LICENSE:89-128](), [LICENSE:130-136]()

---

## Downstream Dependencies

LuxTTS depends on external libraries, each with their own licenses:

```mermaid
graph TB
    subgraph "LuxTTS"
        LUXTTS["LuxTTS Codebase<br/>Apache 2.0"]
    end
    
    subgraph "Direct Dependencies"
        TORCH["PyTorch<br/>BSD-3-Clause"]
        LHOTSE["Lhotse<br/>Apache 2.0"]
        HF_HUB["huggingface_hub<br/>Apache 2.0"]
        VOCOS_LIB["vocos<br/>MIT"]
        ONNX["onnxruntime<br/>MIT"]
        TRT["tensorrt<br/>NVIDIA License"]
    end
    
    subgraph "Transitive Dependencies"
        NUMPY["numpy<br/>BSD"]
        SCIPY["scipy<br/>BSD"]
        TORCHAUDIO["torchaudio<br/>BSD"]
        JIEBA["jieba<br/>MIT"]
    end
    
    LUXTTS --> TORCH
    LUXTTS --> LHOTSE
    LUXTTS --> HF_HUB
    LUXTTS --> VOCOS_LIB
    LUXTTS --> ONNX
    LUXTTS --> TRT
    
    TORCH --> NUMPY
    LHOTSE --> SCIPY
    TORCH --> TORCHAUDIO
    LHOTSE --> JIEBA
```

### License Compatibility

| Dependency | License | Compatible with Apache 2.0 |
|------------|---------|----------------------------|
| PyTorch | BSD-3-Clause | ✅ Yes |
| Lhotse | Apache 2.0 | ✅ Yes |
| HuggingFace Hub | Apache 2.0 | ✅ Yes |
| vocos | MIT | ✅ Yes |
| onnxruntime | MIT | ✅ Yes |
| tensorrt | NVIDIA Proprietary | ⚠️ Separate terms apply |

**Note**: TensorRT has separate license terms. Users must agree to NVIDIA's license when using TensorRT export functionality ([tensorrt_export.py]()).

**Sources**: [requirements.txt](), external dependency documentation

---

## Accepting Additional Liability

The license allows redistributors to offer additional warranties or support services:

According to [LICENSE:165-174](), when redistributing the Work, you may:

- Offer acceptance of support
- Provide warranty coverage
- Offer indemnity
- Accept other liability obligations

**Conditions**:
1. You act on your own behalf (not on behalf of other contributors)
2. You accept sole responsibility
3. You indemnify and hold harmless all other contributors

**Example**: A company distributing LuxTTS commercially may offer warranties to their customers, but must not claim these warranties come from the original contributors.

**Sources**: [LICENSE:165-174]()

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **License Type** | Apache License 2.0 |
| **File Location** | [LICENSE:1-202]() |
| **Permissions** | Use, modify, distribute, sublicense, commercial use, patent grant |
| **Requirements** | Include license, mark modifications, retain notices |
| **Limitations** | No warranty, limited liability, no trademark rights |
| **Contribution Terms** | Automatic Apache 2.0 unless otherwise stated |
| **Commercial Use** | ✅ Fully permitted |
| **Private Use** | ✅ Fully permitted |
| **Modification** | ✅ Fully permitted (with marking requirement) |
| **Distribution** | ✅ Fully permitted (with license inclusion) |
| **Patent Protection** | ✅ Express patent grant from contributors |

**Sources**: [LICENSE:1-202]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- pyproject.toml

</details>



## Purpose and Scope

This document provides guidance for developers who want to contribute to the LuxTTS/ZipVoice codebase. It covers development environment setup, project configuration, code quality tools, and best practices for making contributions.

For information about installing LuxTTS for end-user purposes, see [Installation](#2.1). For details on the package metadata and build system, see [Project Configuration](#8.1).

---

## Development Environment Overview

The LuxTTS project uses modern Python tooling with specific configurations for code quality and package management. The development setup supports multiple workflows including local development, testing, and contribution preparation.

### Development Workflow

```mermaid
flowchart TD
    CLONE["Clone Repository<br/>git clone"]
    ENV["Create Virtual Environment<br/>python -m venv venv"]
    INSTALL["Install Dependencies<br/>pip install -e .[train]"]
    
    subgraph "Development Cycle"
        CODE["Write Code"]
        LINT["Run Ruff Linter<br/>ruff check"]
        FORMAT["Check Formatting<br/>ruff format"]
        TEST["Test Changes<br/>Manual Testing"]
    end
    
    subgraph "Pre-Commit"
        CHECK_IGNORED["Verify .gitignore<br/>No temp files"]
        COMMIT["Git Commit"]
    end
    
    CLONE --> ENV
    ENV --> INSTALL
    INSTALL --> CODE
    
    CODE --> LINT
    LINT --> FORMAT
    FORMAT --> TEST
    TEST --> CHECK_IGNORED
    
    CHECK_IGNORED --> COMMIT
    COMMIT -.->|iterate| CODE
```

**Sources**: [.gitignore](), [pyproject.toml]()

---

## Project Configuration

The project uses `pyproject.toml` for package configuration, dependency management, and tool settings.

### Package Metadata

| Field | Value | Description |
|-------|-------|-------------|
| **name** | `Zipvoice` | Package name on PyPI |
| **version** | `0.0.11` | Current release version |
| **requires-python** | `>=3.10` | Minimum Python version |
| **build-backend** | `uv_build` | Build system using UV |

The core dependencies are minimal for the base package:
- `huggingface_hub` - Model downloading and management

Optional training dependencies are available via `[train]` extra:
- `einops` - Tensor operations for model training

**Sources**: [pyproject.toml:1-18]()

### Build System Configuration

```mermaid
graph LR
    subgraph "Package Definition"
        TOML["pyproject.toml"]
    end
    
    subgraph "Build Backend"
        UV["uv_build<br/>>=0.9.6,<0.10.0"]
    end
    
    subgraph "Installation Modes"
        BASE["Base Install<br/>pip install zipvoice<br/>includes: huggingface_hub"]
        TRAIN["Training Install<br/>pip install zipvoice[train]<br/>includes: einops"]
        DEV["Editable Install<br/>pip install -e .[train]<br/>for development"]
    end
    
    TOML --> UV
    UV --> BASE
    UV --> TRAIN
    UV --> DEV
    
    BASE -.minimal.-> INFERENCE["Inference Only"]
    TRAIN -.full.-> TRAINING["Training Capability"]
    DEV -.development.-> CONTRIBUTE["Contribution Workflow"]
```

**Sources**: [pyproject.toml:11-18]()

---

## Ignored Files and Directories

The `.gitignore` file defines patterns for files that should not be committed to version control. Understanding these patterns is crucial for maintaining a clean repository.

### Ignored File Categories

```mermaid
graph TB
    subgraph "Python Build Artifacts"
        PYCACHE["__pycache__/<br/>*.py[cod]<br/>*$py.class"]
        DIST["build/<br/>dist/<br/>*.egg-info/<br/>*.egg"]
    end
    
    subgraph "Virtual Environments"
        VENV[".venv/<br/>venv/<br/>env/<br/>ENV/"]
    end
    
    subgraph "IDE and Editor"
        IDE[".vscode/<br/>.idea/<br/>.spyderproject"]
        CURSOR[".cursorignore<br/>.cursorindexingignore"]
    end
    
    subgraph "Testing and Coverage"
        TEST[".pytest_cache/<br/>.coverage<br/>htmlcov/"]
    end
    
    subgraph "Code Quality Tools"
        RUFF[".ruff_cache/<br/>.mypy_cache/"]
    end
    
    subgraph "Temporary and Logs"
        TEMP["*.log<br/>*.pyc<br/>*.so"]
        RESULTS["results/"]
    end
    
    subgraph "Package Management"
        PKG[".pdm.toml<br/>.pypirc<br/>pip-log.txt"]
    end
    
    PYCACHE --> CLEAN["Keep Clean"]
    DIST --> CLEAN
    VENV --> CLEAN
    IDE --> CLEAN
    CURSOR --> CLEAN
    TEST --> CLEAN
    RUFF --> CLEAN
    TEMP --> CLEAN
    RESULTS --> CLEAN
    PKG --> CLEAN
```

**Sources**: [.gitignore:1-195]()

### Critical Ignored Patterns

| Pattern | Purpose | Lines |
|---------|---------|-------|
| `__pycache__/`, `*.py[cod]` | Python bytecode cache | [2-4]() |
| `build/`, `dist/`, `*.egg-info/` | Distribution artifacts | [11-27]() |
| `.venv/`, `venv/`, `env/` | Virtual environments | [132-138]() |
| `.pytest_cache/`, `.coverage` | Testing artifacts | [52, 44]() |
| `.ruff_cache/` | Ruff linter cache | [185]() |
| `results/` | Training output directory | [28]() |
| `*.log` | Log files | [60]() |

**Important**: The `results/` directory ([.gitignore:28]()) is excluded from version control. This is where training scripts save checkpoints and logs by default. Developers should ensure model artifacts are stored here or in another ignored location to avoid accidentally committing large files.

**Sources**: [.gitignore:1-195]()

---

## Code Quality Tools

### Ruff Configuration

The project uses Ruff for linting and code formatting. Configuration is defined in `pyproject.toml`:

```toml
[tool.ruff]
line-length = 120
```

**Line Length**: Set to 120 characters ([pyproject.toml:21]()), which is more permissive than the standard 88/80 character limits. This accommodates longer imports and method calls common in deep learning code.

**Sources**: [pyproject.toml:20-21]()

### Running Ruff

```bash
# Check code style
ruff check .

# Auto-fix issues
ruff check --fix .

# Format code
ruff format .

# Check formatting without modifying
ruff format --check .
```

The Ruff cache is stored in `.ruff_cache/` and is automatically excluded from version control ([.gitignore:185]()).

**Sources**: [.gitignore:185](), [pyproject.toml:20-21]()

---

## Setting Up a Development Environment

### Step-by-Step Setup

```mermaid
flowchart TD
    START["Start Development"]
    
    subgraph "1. Clone Repository"
        CLONE["git clone https://github.com/ysharma3501/LuxTTS.git<br/>cd LuxTTS"]
    end
    
    subgraph "2. Create Virtual Environment"
        VENV_CREATE["python -m venv venv"]
        VENV_ACTIVATE["Activate:<br/>Linux/Mac: source venv/bin/activate<br/>Windows: venv\\Scripts\\activate"]
    end
    
    subgraph "3. Install Dependencies"
        INSTALL_BASE["pip install -e ."]
        INSTALL_TRAIN["pip install -e .[train]"]
        INSTALL_FULL["pip install -r requirements.txt"]
    end
    
    subgraph "4. Verify Installation"
        CHECK_IMPORT["python -c 'import zipvoice'"]
        CHECK_BIN["python -m zipvoice.bin.infer_zipvoice --help"]
    end
    
    subgraph "5. Development Ready"
        READY["Begin Development"]
    end
    
    START --> CLONE
    CLONE --> VENV_CREATE
    VENV_CREATE --> VENV_ACTIVATE
    
    VENV_ACTIVATE --> INSTALL_BASE
    INSTALL_BASE -.or.-> INSTALL_TRAIN
    INSTALL_BASE -.or.-> INSTALL_FULL
    
    INSTALL_BASE --> CHECK_IMPORT
    INSTALL_TRAIN --> CHECK_IMPORT
    INSTALL_FULL --> CHECK_IMPORT
    
    CHECK_IMPORT --> CHECK_BIN
    CHECK_BIN --> READY
```

**Sources**: [pyproject.toml:1-18](), [.gitignore:132-138]()

### Installation Options

**Minimal Installation** (inference only):
```bash
pip install -e .
```
Installs only `huggingface_hub` dependency ([pyproject.toml:7-9]()).

**Training Installation**:
```bash
pip install -e .[train]
```
Adds `einops` for training operations ([pyproject.toml:11-14]()).

**Full Installation**:
```bash
pip install -r requirements.txt
```
Installs all dependencies including PyTorch, Lhotse, and optional libraries for complete functionality.

**Editable Mode** (`-e` flag): Allows changes to source code to be immediately reflected without reinstalling. Essential for development workflow.

**Sources**: [pyproject.toml:7-14]()

---

## Development Best Practices

### File Organization

**Do Not Commit**:
- Virtual environments (`.venv/`, `venv/`) - [.gitignore:132-138]()
- Build artifacts (`build/`, `dist/`, `*.egg-info/`) - [.gitignore:11-27]()
- Python cache (`__pycache__/`, `*.pyc`) - [.gitignore:2-4]()
- Training outputs in `results/` - [.gitignore:28]()
- IDE configurations (`.vscode/`, `.idea/`) - [.gitignore:169, 182]()
- Log files (`*.log`) - [.gitignore:60]()

**Should Commit**:
- Source code in `zipvoice/` directory
- Training scripts in `zipvoice/bin/`
- Documentation updates in `README.md`
- Configuration changes in `pyproject.toml`
- New dependencies in `requirements.txt`

### Code Style Guidelines

1. **Line Length**: Maximum 120 characters ([pyproject.toml:21]())
2. **Formatting**: Run `ruff format` before committing
3. **Linting**: Ensure `ruff check` passes without errors
4. **Imports**: Use absolute imports for clarity
5. **Docstrings**: Document public APIs and complex functions

### Testing Changes

Since the project does not currently include automated unit tests (no test directories in `.gitignore`), developers should manually test changes:

1. **Inference Testing**: Run inference scripts with test prompts
2. **Training Testing**: Verify training loop with small dataset
3. **API Testing**: Test LuxTTS API methods directly
4. **Cross-Platform**: Test on both GPU and CPU if possible

### Working with Large Files

**Model Checkpoints**: Store in `results/` directory (ignored) or download from HuggingFace Hub. Never commit `.pt`, `.onnx`, or `.trt` files to the repository.

**Audio Files**: Test audio should be small (<1MB). Store test datasets externally.

**Logs**: TensorBoard logs and training logs are automatically excluded ([.gitignore:60]()).

**Sources**: [.gitignore:28-195]()

---

## Environment Isolation

### Supported Virtual Environment Tools

The `.gitignore` supports multiple virtual environment managers:

| Tool | Ignored Directories | Lines |
|------|---------------------|-------|
| **venv** | `venv/`, `.venv/`, `env/`, `ENV/` | [132-138]() |
| **UV** | `.pdm-python`, `.pdm-build/` (related) | [118-119]() |
| **PDM** | `.pdm.toml`, `.pdm-python` | [117-118]() |
| **Poetry** | (poetry.lock commented) | [109]() |
| **Pipenv** | (Pipfile.lock commented) | [96]() |

**Recommendation**: Use standard `venv` or `UV` for simplicity. The project's build backend uses `uv_build` ([pyproject.toml:17]()), making UV a natural choice.

**Sources**: [.gitignore:91-138](), [pyproject.toml:17-18]()

---

## Dependency Management

### Core Dependencies Structure

```mermaid
graph TB
    subgraph "Base Package"
        HF["huggingface_hub"]
    end
    
    subgraph "Optional: [train]"
        EINOPS["einops"]
    end
    
    subgraph "External (requirements.txt)"
        TORCH["torch"]
        LHOTSE["lhotse"]
        VOCOS["vocos"]
        OTHERS["encodec<br/>torchaudio<br/>tensorboard<br/>..."]
    end
    
    BASE_INSTALL["pip install zipvoice"] --> HF
    TRAIN_INSTALL["pip install zipvoice[train]"] --> HF
    TRAIN_INSTALL --> EINOPS
    
    FULL_INSTALL["pip install -r requirements.txt"] --> TORCH
    FULL_INSTALL --> LHOTSE
    FULL_INSTALL --> VOCOS
    FULL_INSTALL --> OTHERS
    
    HF -.minimal.-> DOWNLOAD["Model Download Only"]
    EINOPS -.training.-> TRANSFORM["Tensor Operations"]
    TORCH -.full.-> COMPUTE["GPU/CPU Computation"]
    LHOTSE -.full.-> DATA["Data Management"]
```

**Sources**: [pyproject.toml:7-14]()

### Adding New Dependencies

When adding dependencies:

1. **Core Dependencies**: Add to `dependencies` array in `pyproject.toml` ([pyproject.toml:7-9]())
2. **Optional Dependencies**: Add to appropriate extras like `[train]` ([pyproject.toml:11-14]())
3. **Development Tools**: Document in README but don't add to `pyproject.toml`
4. **Version Pinning**: Use version specifiers for stability (e.g., `>=0.9.6,<0.10.0`)

Example modification:
```toml
[project.optional-dependencies]
train = [
  "einops",
  "new-dependency>=1.0.0",  # Add new training dependency
]
```

**Sources**: [pyproject.toml:11-14]()

---

## IDE and Editor Configuration

### Excluded IDE Files

The following IDE-specific files are automatically ignored:

**PyCharm/IntelliJ**: `.idea/` ([.gitignore:169]())
**VS Code**: `.vscode/` (commented, can be uncommented) ([.gitignore:182]())
**Spyder**: `.spyderproject`, `.spyproject` ([.gitignore:140-141]())
**Cursor AI**: `.cursorignore`, `.cursorindexingignore` ([.gitignore:194-195]())

### Recommended Settings

For consistency across contributors:

**VS Code** (`.vscode/settings.json` - not tracked):
```json
{
  "python.linting.ruffEnabled": true,
  "editor.rulers": [120],
  "files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true
  }
}
```

**PyCharm**: Configure Python interpreter to use project virtual environment, set line length to 120.

**Sources**: [.gitignore:140-195](), [pyproject.toml:20-21]()

---

## Continuous Development

### Checking Your Changes

Before committing:

```bash
# 1. Check code style
ruff check .

# 2. Format code
ruff format .

# 3. Verify ignored files not staged
git status

# 4. Check for large files
find . -type f -size +10M | grep -v ".git"

# 5. Test inference
python -m zipvoice.bin.infer_zipvoice --help
```

### Common Issues

**Issue**: Accidentally staged `__pycache__/` or `.pyc` files
**Solution**: These are ignored ([.gitignore:2-4]()), but if already tracked, remove with:
```bash
git rm -r --cached __pycache__
git rm --cached *.pyc
```

**Issue**: Virtual environment committed
**Solution**: Ensure `venv/` or `.venv/` in `.gitignore` ([.gitignore:132-138]())

**Issue**: Large checkpoint files staged
**Solution**: Store in `results/` directory ([.gitignore:28]()) or `.gitignore` them

**Issue**: Ruff cache growing large
**Solution**: Cache is ignored ([.gitignore:185]()), can safely delete `.ruff_cache/`

**Sources**: [.gitignore:2-195]()

---

## Summary

The LuxTTS development environment uses:

- **Package Management**: `pyproject.toml` with UV build backend
- **Code Quality**: Ruff with 120-character line length
- **Virtual Environments**: Standard Python venv or UV
- **Ignored Patterns**: Comprehensive `.gitignore` for Python, IDEs, and ML artifacts

Key commands for developers:
```bash
# Setup
python -m venv venv && source venv/bin/activate
pip install -e .[train]

# Development
ruff check .
ruff format .
python -m zipvoice.bin.infer_zipvoice --help

# Commit
git status  # Verify no ignored files
git add .
git commit -m "Description"
```

**Sources**: [pyproject.toml:1-22](), [.gitignore:1-195]()
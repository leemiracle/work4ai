<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · page 1 Overview · fetched 2026-11-12 -->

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


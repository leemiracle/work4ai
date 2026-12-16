# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/Changelog_CN.md](docs/cn/Changelog_CN.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/en/Changelog_EN.md](docs/en/Changelog_EN.md)
- [docs/ja/Changelog_JA.md](docs/ja/Changelog_JA.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/Changelog_KO.md](docs/ko/Changelog_KO.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/Changelog_TR.md](docs/tr/Changelog_TR.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides a high-level overview of the GPT-SoVITS system architecture, core capabilities, and major components. GPT-SoVITS is a few-shot voice conversion and text-to-speech (TTS) system that can clone voices with as little as 5 seconds of reference audio (zero-shot) or 1 minute of training data (few-shot).

For detailed information about specific subsystems:
- Installation procedures: see [Installation and Setup](#1.1)
- Model architecture details: see [Core Model Architectures](#2.1)
- Training workflows: see [Training Pipeline](#2.3)
- Text processing specifics: see [Text Processing Pipeline](#2.2)

**Sources:** [README.md:1-52](), [docs/cn/README.md:1-46]()

## System Architecture

GPT-SoVITS implements a two-stage neural codec TTS system. The architecture separates semantic token generation from acoustic synthesis, enabling fine-grained control and high-quality voice cloning.

```mermaid
graph TB
    subgraph "User Layer"
        WebUI["webui.py<br/>Main Interface<br/>Port 9874"]
        InferUI["inference_webui.py<br/>TTS Only<br/>Port 9872"]
        API["api.py / api_v2.py<br/>REST Endpoints<br/>Port 9880"]
        CLI["CLI Scripts<br/>Batch Processing"]
    end
    
    subgraph "Application Layer"
        TTS["TTS.py<br/>get_tts_wav()<br/>Orchestrator"]
        Config["config.py<br/>Hardware Detection<br/>Device Management"]
    end
    
    subgraph "Model Layer"
        GPT["Text2SemanticLightningModule<br/>text_semantic_predict.py<br/>Text → Semantic Tokens"]
        SoVITS["SynthesizerTrn/V3/V4<br/>module/models*.py<br/>Semantic → Audio"]
        Vocoder["BigVGAN / HiFiGAN<br/>v3/v4 only<br/>Mel → Waveform"]
    end
    
    subgraph "Processing Layer"
        TextProc["text/ modules<br/>g2p, normalization<br/>BERT features"]
        AudioProc["CNHubert<br/>feature_extractor/<br/>SSL features"]
    end
    
    subgraph "Data Layer"
        Pretrained["GPT_SoVITS/pretrained_models/<br/>Base Weights"]
        Custom["GPT_weights_v*/<br/>SoVITS_weights_v*/<br/>User Models"]
    end
    
    WebUI --> TTS
    InferUI --> TTS
    API --> TTS
    CLI --> TTS
    
    TTS --> GPT
    TTS --> SoVITS
    TTS --> TextProc
    TTS --> AudioProc
    
    GPT --> SoVITS
    SoVITS --> Vocoder
    
    Config --> TTS
    Pretrained --> GPT
    Pretrained --> SoVITS
    Custom --> GPT
    Custom --> SoVITS
    
    TextProc --> GPT
    AudioProc --> SoVITS
```

The system follows a layered architecture where user interfaces invoke the `TTS.py` orchestrator, which coordinates model inference using pretrained or custom-trained weights.

**Sources:** [README.md:30-40](), [webui.py:1-50](), [GPT_SoVITS/TTS.py:1-100](), [config.py:1-50]()

## Core Components

### Two-Stage Generation Pipeline

GPT-SoVITS implements a codec-based TTS approach with two primary models:

| Component | Input | Output | Purpose |
|-----------|-------|--------|---------|
| **GPT Model** (`Text2SemanticLightningModule`) | Phonemes + BERT features + Reference semantic | Predicted semantic tokens | Converts text to discrete semantic representations |
| **SoVITS Model** (`SynthesizerTrn` variants) | Semantic tokens + Reference spectrogram | Audio waveform (or mel) | Synthesizes audio from semantic tokens |
| **Vocoder** (v3/v4 only) | Mel-spectrogram | Waveform | Neural vocoder for mel-to-audio conversion |

The GPT stage performs autoregressive semantic token prediction, while the SoVITS stage performs acoustic modeling. This separation enables better control and modularity.

**Sources:** [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-50](), [GPT_SoVITS/module/models.py:1-100](), [GPT_SoVITS/module/models_v3.py:1-100]()

### Model Version Comparison

```mermaid
graph LR
    subgraph "v1_v2"
        V1V2["v1/v2 Models<br/>32kHz Direct Decode<br/>s2D*.pth + s2G*.pth<br/>FP16: 3-4GB VRAM"]
    end
    
    subgraph "v2Pro_Series"
        V2Pro["v2Pro/v2ProPlus<br/>32kHz + Speaker Verification<br/>s2Dv2Pro*.pth + sv/*.ckpt<br/>FP16: 4-5GB VRAM"]
    end
    
    subgraph "v3"
        V3["v3 Models<br/>24kHz + CFM + BigVGAN<br/>s2Gv3.pth + vocoder<br/>Training: 14GB → 8GB LoRA"]
    end
    
    subgraph "v4"
        V4["v4 Models<br/>48kHz + HiFiGAN<br/>s2v4.pth + vocoder.pth<br/>Training: 14GB → 8GB LoRA"]
    end
    
    V1V2 -->|"Enhanced<br/>Similarity"| V2Pro
    V1V2 -->|"Better<br/>Quality"| V3
    V3 -->|"Fixed<br/>Artifacts"| V4
```

**Model Version Characteristics:**

| Version | Sample Rate | Architecture | VRAM (Training) | Key Features |
|---------|-------------|--------------|-----------------|--------------|
| v1/v2 | 32kHz | Direct VQ decode | 6-8GB | Fast, stable, average quality datasets |
| v2Pro/Plus | 32kHz | VQ + Speaker Verification | 8-10GB | Enhanced timbre similarity, v2 speed |
| v3 | 24kHz | CFM + BigVGAN | 14GB (8GB LoRA) | Higher similarity, fewer repetitions |
| v4 | 48kHz | CFM + HiFiGAN | 14GB (8GB LoRA) | No metallic artifacts, native 48kHz |

**Key Architectural Differences:**

- **v1/v2**: Use `SynthesizerTrn` class with direct VQ decoding to waveform
- **v2Pro/Plus**: Add speaker verification embeddings (`eres2netv2w24s4ep4.ckpt`) for enhanced similarity
- **v3**: Introduce `SynthesizerTrnV3` with CFM (Conditional Flow Matching) and BigVGAN vocoder
- **v4**: Use `SynthesizerTrnV4` with improved HiFiGAN vocoder for 48kHz native output

**Sources:** [README.md:293-367](), [docs/cn/README.md:281-356](), [GPT_SoVITS/module/models.py:1-50](), [GPT_SoVITS/module/models_v3.py:1-50]()

## User Interfaces

GPT-SoVITS provides multiple entry points for different use cases:

```mermaid
graph TB
    subgraph "Interactive Interfaces"
        MainUI["webui.py<br/>Gradio App<br/>Training + Inference + Tools"]
        InferUI["inference_webui.py<br/>Fast Inference UI<br/>TTS Generation Only"]
    end
    
    subgraph "Programmatic Interfaces"
        APIV1["api.py<br/>Legacy API<br/>Basic Endpoints"]
        APIV2["api_v2.py<br/>FastAPI<br/>Streaming Support"]
    end
    
    subgraph "Batch Processing"
        BatchInfer["batch_inference.py<br/>Multi-text Processing"]
        Scripts["CLI Scripts<br/>tools/ directory"]
    end
    
    MainUI -->|"Launches"| InferUI
    MainUI -->|"process_text()"| APIV2
    InferUI -->|"Uses"| APIV2
    APIV1 -.->|"Deprecated"| APIV2
```

**Interface Comparison:**

| Interface | File | Port | Purpose | Key Features |
|-----------|------|------|---------|--------------|
| Main WebUI | `webui.py` | 9874 | Complete workflow | UVR5, ASR, training, inference |
| Inference WebUI | `inference_webui.py` | 9872 | TTS only | Model loading, parameter tuning |
| Fast Inference | `inference_webui_fast.py` | 9872 | Optimized TTS | Parallel processing support |
| REST API v1 | `api.py` | 9880 | Basic HTTP | Simple text-to-speech |
| REST API v2 | `api_v2.py` | 9880 | FastAPI | Streaming, async, JSON schema |
| Batch CLI | `batch_inference.py` | - | Bulk processing | Multiple texts, automated |

**Sources:** [webui.py:1-100](), [GPT_SoVITS/inference_webui.py:1-50](), [api.py:1-50](), [api_v2.py:1-100]()

## Data Processing Pipeline

### Training Data Preparation

GPT-SoVITS requires three types of features extracted from training audio:

```mermaid
graph LR
    RawData["Raw Audio + Text<br/>inp_wav_dir/<br/>inp_text.list"]
    
    subgraph "Stage 1: Feature Extraction"
        S1A["1-get-text.py<br/>extract_bert_feature<br/>→ 2-name2text.txt<br/>→ 3-bert/*.pt"]
        S1B["2-get-hubert-wav32k.py<br/>process_one_audio<br/>→ 4-cnhubert/*.pt<br/>→ 5-wav32k/*.wav"]
        S1C["3-get-semantic.py<br/>extract_semantic<br/>→ 6-name2semantic.tsv"]
    end
    
    subgraph "Stage 2: Model Training"
        S2GPT["s1_train.py<br/>Text2SemanticLightningModule<br/>→ GPT_weights_v*/*.ckpt"]
        S2SoVITS["s2_train.py<br/>s2_train_v3_lora.py<br/>→ SoVITS_weights_v*/*.pth"]
    end
    
    RawData --> S1A
    RawData --> S1B
    S1B --> S1C
    
    S1A --> S2GPT
    S1C --> S2GPT
    
    S1A --> S2SoVITS
    S1B --> S2SoVITS
    
    S2GPT --> Trained["Custom Models<br/>Ready for Inference"]
    S2SoVITS --> Trained
```

**Feature Files Structure:**

| File/Directory | Content | Dimensions | Source |
|----------------|---------|------------|--------|
| `2-name2text.txt` | Phoneme sequences, word2ph | Text | BERT model |
| `3-bert/*.pt` | Contextual embeddings | [seq_len, 1024] | chinese-roberta-wwm-ext |
| `4-cnhubert/*.pt` | SSL features | [frames, 768] | CNHubert model |
| `5-wav32k/*.wav` | Resampled audio | 32kHz | Audio resampling |
| `5.1-sv/*.pt` | Speaker embeddings | [20480] | eres2netv2 (v2Pro only) |
| `6-name2semantic.tsv` | Semantic token IDs | Discrete codes | Pretrained SoVITS-G |

**Sources:** [GPT_SoVITS/prepare_datasets/1-get-text.py:1-50](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-50](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-50]()

### Inference Workflow

```mermaid
graph TB
    Input["User Input<br/>text + ref_wav + ref_text"]
    
    subgraph "Reference Processing"
        LoadRef["load_audio<br/>→ 16kHz"]
        ExtractSSL["get_spepc<br/>CNHubert<br/>→ SSL features"]
        VQEncode["vq_model.extract_latent<br/>→ prompt_semantic"]
        STFTRef["STFT<br/>→ refer_spec"]
    end
    
    subgraph "Text Processing"
        Segment["LangSegment<br/>split_by_language"]
        Normalize["TextNormalizer<br/>number_to_text"]
        G2P["g2p functions<br/>→ phonemes"]
        BERTEmb["get_bert_feature<br/>→ bert_features"]
    end
    
    subgraph "Semantic Generation"
        GPTInfer["t2s_model.inference<br/>Autoregressive<br/>→ pred_semantic"]
    end
    
    subgraph "Audio Synthesis"
        VersionSwitch{Model<br/>Version?}
        V1V2Decode["vq_model.decode<br/>Direct to waveform<br/>32kHz"]
        V2ProDecode["vq_model.decode<br/>+ SV embedding<br/>32kHz"]
        V3Synth["SynthesizerTrnV3<br/>CFM + BigVGAN<br/>24kHz"]
        V4Synth["SynthesizerTrnV4<br/>CFM + HiFiGAN<br/>48kHz"]
    end
    
    Output["Audio Output<br/>WAV/OGG/AAC<br/>Streaming or Complete"]
    
    Input --> LoadRef
    Input --> Segment
    
    LoadRef --> ExtractSSL
    LoadRef --> STFTRef
    ExtractSSL --> VQEncode
    
    Segment --> Normalize
    Normalize --> G2P
    G2P --> BERTEmb
    
    VQEncode --> GPTInfer
    BERTEmb --> GPTInfer
    STFTRef --> V1V2Decode
    STFTRef --> V2ProDecode
    STFTRef --> V3Synth
    STFTRef --> V4Synth
    
    GPTInfer --> VersionSwitch
    
    VersionSwitch -->|v1/v2| V1V2Decode
    VersionSwitch -->|v2Pro/Plus| V2ProDecode
    VersionSwitch -->|v3| V3Synth
    VersionSwitch -->|v4| V4Synth
    
    V1V2Decode --> Output
    V2ProDecode --> Output
    V3Synth --> Output
    V4Synth --> Output
```

**Key Functions in Inference Flow:**

- **`TTS.get_tts_wav()`**: Main orchestrator function in [GPT_SoVITS/TTS.py:200-500]()
- **`load_audio()`**: Audio loading and resampling in [GPT_SoVITS/TTS.py:50-100]()
- **`get_spepc()`**: CNHubert SSL feature extraction in [GPT_SoVITS/TTS.py:100-150]()
- **`t2s_model.inference()`**: GPT semantic token generation in [GPT_SoVITS/AR/models/t2s_lightning_module.py:150-300]()
- **`vq_model.decode()`**: VQ-VAE decoding for v1/v2 in [GPT_SoVITS/module/models.py:300-400]()

**Sources:** [GPT_SoVITS/TTS.py:1-700](), [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-400]()

## Hardware and Deployment

### Configuration Management

The `config.py` module handles hardware detection and device assignment:

```mermaid
graph TB
    ConfigInit["config.py<br/>Module Load"]
    
    subgraph "Device Detection"
        CheckCUDA["torch.cuda.is_available<br/>CUDA Detection"]
        CheckMPS["torch.backends.mps.is_available<br/>Mac Silicon Detection"]
        CheckFP16["Check GPU Compute Capability<br/>16-series GPU Detection"]
    end
    
    subgraph "Device Assignment"
        SetDevice["Set device variable<br/>cuda/cpu/mps"]
        SetPrecision["Set is_half<br/>FP16 or FP32"]
        SetNThreads["Set n_cpu<br/>CPU thread count"]
    end
    
    subgraph "Path Configuration"
        PretrainedPaths["pretrained_<model>_path<br/>Pretrained model locations"]
        ExpPaths["exp_root, logs_root<br/>Training output paths"]
    end
    
    ConfigInit --> CheckCUDA
    ConfigInit --> CheckMPS
    CheckCUDA --> CheckFP16
    
    CheckCUDA --> SetDevice
    CheckMPS --> SetDevice
    CheckFP16 --> SetPrecision
    
    SetDevice --> SetNThreads
    SetPrecision --> PretrainedPaths
    SetNThreads --> ExpPaths
```

**Device Selection Logic:**

| Condition | Device | Precision | Notes |
|-----------|--------|-----------|-------|
| CUDA available + supported GPU | `cuda` | `fp16` | RTX 30/40 series, A100, etc. |
| CUDA available + 16-series GPU | `cuda` | `fp32` | GTX 1650/1660 lack tensor cores |
| MPS available (Mac) | `cpu` | `fp32` | CPU faster than MPS for inference |
| CPU only | `cpu` | `fp32` | Slower but functional |

**Sources:** [config.py:1-100](), [GPT_SoVITS/TTS.py:1-50]()

### Model File Organization

```mermaid
graph TB
    subgraph "Pretrained Models"
        PreBase["GPT_SoVITS/pretrained_models/"]
        
        V1Weights["gsv-v1-pretrained/<br/>s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt<br/>s2G488k.pth"]
        V2Weights["gsv-v2final-pretrained/<br/>s1bert25hz-5kh-longer-epoch=12e-step=369668.ckpt<br/>s2G2333k.pth"]
        V3Weights["s1v3.ckpt<br/>s2Gv3.pth<br/>models--nvidia--bigvgan_v2_24khz_100band_256x/"]
        V4Weights["gsv-v4-pretrained/<br/>s2v4.pth<br/>vocoder.pth"]
        V2ProWeights["v2Pro/<br/>s2Dv2Pro.pth, s2Gv2Pro.pth<br/>s2Dv2ProPlus.pth, s2Gv2ProPlus.pth<br/>sv/pretrained_eres2netv2w24s4ep4.ckpt"]
        
        PreBase --> V1Weights
        PreBase --> V2Weights
        PreBase --> V3Weights
        PreBase --> V4Weights
        PreBase --> V2ProWeights
    end
    
    subgraph "User-Trained Models"
        GPTDir["GPT_weights_v1/<br/>GPT_weights_v2/<br/>GPT_weights_v3/<br/>GPT_weights_v4/<br/>exp_name-e{epoch}.ckpt"]
        
        SoVITSDir["SoVITS_weights_v1/<br/>SoVITS_weights_v2/<br/>SoVITS_weights_v3/<br/>SoVITS_weights_v4/<br/>exp_name_e{epoch}_s{step}.pth"]
    end
```

**Model Loading Priority:**
1. User-specified custom model paths (via UI or API)
2. Latest checkpoint in version-specific weight directories
3. Pretrained base models in `GPT_SoVITS/pretrained_models/`

**Version Detection:** Model version is automatically detected from checkpoint metadata or file characteristics via [GPT_SoVITS/inference_webui.py:100-200]() using checksums and header inspection.

**Sources:** [config.py:20-80](), [GPT_SoVITS/inference_webui.py:50-150](), [tools/i18n/utils.py:1-50]()

## Supporting Systems

### Audio Processing Tools

GPT-SoVITS integrates several audio preprocessing tools accessible via the main WebUI:

| Tool | File | Function | Purpose |
|------|------|----------|---------|
| UVR5 | `tools/uvr5/webui.py` | Vocal separation | Remove BGM, reverb, echo |
| Audio Slicer | `tools/slice_audio.py` | Silence-based segmentation | Split long audio into training chunks |
| Denoiser | `tools/cmd-denoise.py` | Noise reduction | 16kHz denoising for noisy datasets |
| ASR Tools | `tools/asr/` | Speech recognition | Auto-generate transcriptions |

**Sources:** [tools/uvr5/webui.py:1-50](), [tools/slice_audio.py:1-100]()

### Text Processing Modules

Multi-language text processing is handled by dedicated modules:

```mermaid
graph LR
    Input["Raw Text"]
    
    subgraph "GPT_SoVITS/text/"
        LangSegment["LangSegment<br/>split-lang library<br/>Language detection"]
        Cleaner["TextCleaner<br/>chinese.py, japanese.py<br/>Text normalization"]
        G2P["G2P Modules<br/>g2p_en, pyopenjtalk<br/>g2pk2, ToJyutping"]
        BERTProc["BERT Processing<br/>chinese_bert.py<br/>Feature extraction"]
    end
    
    Input --> LangSegment
    LangSegment --> Cleaner
    Cleaner --> G2P
    G2P --> BERTProc
    BERTProc --> Output["Phonemes + Features"]
```

**Supported Languages:**

| Language | G2P Module | BERT Model | Text Normalizer |
|----------|-----------|------------|-----------------|
| Chinese (zh) | `pypinyin`, `g2pW` | `chinese-roberta-wwm-ext` | `GPT_SoVITS/text/chinese.py` |
| English (en) | `g2p_en` | None | Basic rules |
| Japanese (ja) | `pyopenjtalk` | None | `GPT_SoVITS/text/japanese.py` |
| Korean (ko) | `g2pk2` | None | Basic rules |
| Cantonese (yue) | `ToJyutping` | Same as Chinese | Chinese normalizer |

**Sources:** [GPT_SoVITS/text/cleaner.py:1-100](), [GPT_SoVITS/text/chinese.py:1-50]()

## Key Design Patterns

### Separation of Concerns

GPT-SoVITS maintains clear boundaries between subsystems:

1. **Model Architecture** (`GPT_SoVITS/module/`, `GPT_SoVITS/AR/`): Neural network definitions
2. **Training Logic** (`GPT_SoVITS/s1_train.py`, `s2_train*.py`): PyTorch Lightning trainers
3. **Inference Orchestration** (`GPT_SoVITS/TTS.py`): End-to-end generation pipeline
4. **User Interfaces** (`webui.py`, `api_v2.py`): Request handling and response formatting
5. **Data Processing** (`GPT_SoVITS/prepare_datasets/`, `tools/`): Feature extraction utilities

### Configuration-Driven Behavior

Model behavior is controlled through configuration files and environment detection:

- **Training Configs**: `GPT_SoVITS/configs/s1longer.yaml`, `s2*.json`
- **Runtime Config**: `config.py` auto-detects hardware and sets defaults
- **Version Switching**: WebUI allows dynamic version selection without code changes

### Extensibility Points

The system is designed for extension:

- **New Languages**: Add G2P module in `GPT_SoVITS/text/` and update language mappings
- **New Vocoders**: Implement vocoder interface in `GPT_SoVITS/module/`
- **Custom Frontends**: Override text processing in `TTS.py` pipeline
- **API Extensions**: Add FastAPI routes in `api_v2.py`

**Sources:** [GPT_SoVITS/TTS.py:1-50](), [GPT_SoVITS/configs/s1longer.yaml:1-30](), [GPT_SoVITS/configs/s2.json:1-20]()

---

This overview provides the foundation for understanding GPT-SoVITS. For deeper dives into specific subsystems, refer to the linked pages in the table of contents.

---

# Page: Installation and Setup

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive installation instructions for GPT-SoVITS, covering dependency management, platform-specific setup procedures, and deployment options. For information about post-installation configuration and model setup, see [Configuration Management](#3.4). For quick setup workflows, see [Quick Start Guide](#1.3).

## Overview

GPT-SoVITS supports multiple installation methods across Windows, Linux, macOS, and containerized environments. The installation process involves setting up Python dependencies, installing system tools like FFmpeg, downloading pretrained models, and configuring language-specific components.

## Supported Environments

The following configurations have been tested and verified:

| Python Version | PyTorch Version | Device Support | Platform |
|----------------|----------------|----------------|----------|
| Python 3.10    | PyTorch 2.5.1  | CUDA 12.4     | Windows/Linux |
| Python 3.11    | PyTorch 2.5.1  | CUDA 12.4     | Windows/Linux |
| Python 3.11    | PyTorch 2.7.0  | CUDA 12.8     | Windows/Linux |
| Python 3.9     | PyTorch 2.8.0dev | CUDA 12.8   | Windows/Linux |
| Python 3.9     | PyTorch 2.5.1  | Apple Silicon | macOS |
| Python 3.11    | PyTorch 2.7.0  | Apple Silicon | macOS |
| Python 3.9     | PyTorch 2.2.2  | CPU Only      | All Platforms |

Sources: [docs/ko/README.md:49-59](), [docs/tr/README.md:49-59]()

## Installation Methods Overview

```mermaid
graph TB
    User["User Chooses Installation Method"]
    
    subgraph "Installation Options"
        WindowsPkg["Windows Integrated Package<br/>go-webui.bat"]
        AutoScript["Automated Scripts<br/>install.sh / install.ps1"]
        Manual["Manual Installation<br/>requirements.txt"]
        Docker["Docker Deployment<br/>Dockerfile"]
    end
    
    subgraph "Core Dependencies"
        Python["Python 3.9-3.12"]
        PyTorch["PyTorch + torchaudio"]
        FFmpeg["FFmpeg"]
        SystemTools["GCC/Build Tools"]
    end
    
    subgraph "Python Packages"
        CorePkgs["Core Packages<br/>requirements.txt"]
        ExtraPkgs["Extra Packages<br/>extra-req.txt"]
    end
    
    subgraph "Model Downloads"
        Pretrained["Pretrained Models<br/>GPT_SoVITS/pretrained_models"]
        G2PW["G2PWModel<br/>GPT_SoVITS/text/G2PWModel"]
        UVR5["UVR5 Weights<br/>tools/uvr5/uvr5_weights"]
        ASR["ASR Models<br/>tools/asr/models"]
    end
    
    User --> WindowsPkg
    User --> AutoScript
    User --> Manual
    User --> Docker
    
    WindowsPkg --> Python
    AutoScript --> Python
    Manual --> Python
    Docker --> Python
    
    Python --> PyTorch
    Python --> FFmpeg
    Python --> SystemTools
    
    PyTorch --> CorePkgs
    CorePkgs --> ExtraPkgs
    ExtraPkgs --> Pretrained
    Pretrained --> G2PW
    G2PW --> UVR5
    UVR5 --> ASR
```

Sources: [docs/ko/README.md:61-198](), [install.sh:1-381](), [install.ps1:1-242](), [Dockerfile:1-62]()

## Windows Installation

### Integrated Package (Recommended)

The simplest installation method for Windows users is the pre-built integrated package:

1. Download the integrated package from [HuggingFace](https://huggingface.co/lj1995/GPT-SoVITS-windows-package/resolve/main/GPT-SoVITS-v3lora-20250228.7z)
2. Extract the archive
3. Double-click `go-webui.bat` to launch GPT-SoVITS-WebUI

Sources: [docs/ko/README.md:62-63]()

### Automated PowerShell Installation

For custom installations, use the PowerShell script:

```powershell
conda create -n GPTSoVits python=3.10
conda activate GPTSoVits
pwsh -F install.ps1 --Device <CU126|CU128|CPU> --Source <HF|HF-Mirror|ModelScope> [--DownloadUVR5]
```

The PowerShell script supports:
- **Device Options**: `CU126` (CUDA 12.6), `CU128` (CUDA 12.8), `CPU`
- **Source Options**: `HF` (HuggingFace), `HF-Mirror`, `ModelScope`
- **Optional**: `--DownloadUVR5` for audio separation models

Sources: [docs/ko/README.md:64-68](), [install.ps1:1-242]()

## Linux Installation

### Automated Installation Script

```bash
conda create -n GPTSoVits python=3.10
conda activate GPTSoVits
bash install.sh --device <CU126|CU128|ROCM|CPU> --source <HF|HF-Mirror|ModelScope> [--download-uvr5]
```

The installation script handles:
- **Build Tools**: GCC 11+, build essentials via [install.sh:184-199]()
- **System Libraries**: FFmpeg, CMake via [install.sh:224-226]()
- **PyTorch Installation**: Device-specific PyTorch builds via [install.sh:324-342]()
- **Model Downloads**: Pretrained models and dependencies via [install.sh:255-294]()

### Linux Installation Flow

```mermaid
graph TD
    Start["bash install.sh --device --source"]
    
    subgraph "Environment Setup"
        CheckConda["Check Conda Installation<br/>install.sh:59-62"]
        ParseArgs["Parse Command Arguments<br/>install.sh:94-158"]
        DetectArch["Detect System Architecture<br/>install.sh:174-182"]
    end
    
    subgraph "Build Tools Installation"
        CheckGCC["Check GCC Version<br/>install.sh:187-189"]
        InstallGCC["Install GCC 11+ from Conda<br/>install.sh:190-192"]
        InstallSysroot["Install sysroot Package<br/>install.sh:191"]
    end
    
    subgraph "System Dependencies"
        InstallFFmpeg["Install FFmpeg & CMake<br/>install.sh:224-226"]
        InstallUnzip["Install unzip Utility<br/>install.sh:228-230"]
    end
    
    subgraph "PyTorch Installation"
        DetectGPU["Detect GPU Support<br/>install.sh:296-322"]
        InstallPyTorch["Install PyTorch for Platform<br/>install.sh:324-342"]
    end
    
    subgraph "Python Dependencies"
        InstallExtra["Install extra-req.txt<br/>install.sh:348"]
        InstallReqs["Install requirements.txt<br/>install.sh:350"]
    end
    
    subgraph "Model Downloads"
        DownloadPretrained["Download Pretrained Models<br/>install.sh:255-266"]
        DownloadG2PW["Download G2PWModel<br/>install.sh:268-279"]
        DownloadUVR5["Download UVR5 Models<br/>install.sh:281-294"]
        DownloadNLTK["Download NLTK Data<br/>install.sh:357-362"]
        DownloadOpenJTalk["Download OpenJTalk Dict<br/>install.sh:364-369"]
    end
    
    Start --> CheckConda
    CheckConda --> ParseArgs
    ParseArgs --> DetectArch
    DetectArch --> CheckGCC
    CheckGCC --> InstallGCC
    InstallGCC --> InstallSysroot
    InstallSysroot --> InstallFFmpeg
    InstallFFmpeg --> InstallUnzip
    InstallUnzip --> DetectGPU
    DetectGPU --> InstallPyTorch
    InstallPyTorch --> InstallExtra
    InstallExtra --> InstallReqs
    InstallReqs --> DownloadPretrained
    DownloadPretrained --> DownloadG2PW
    DownloadG2PW --> DownloadUVR5
    DownloadUVR5 --> DownloadNLTK
    DownloadNLTK --> DownloadOpenJTalk
```

Sources: [install.sh:1-381]()

## macOS Installation

**Note**: GPU training on macOS produces lower quality models compared to other platforms. CPU training is currently used as a temporary workaround.

```bash
conda create -n GPTSoVits python=3.10
conda activate GPTSoVits
bash install.sh --device <MPS|CPU> --source <HF|HF-Mirror|ModelScope> [--download-uvr5]
```

The macOS installation includes Xcode Command Line Tools detection and installation via [install.sh:201-222]().

Sources: [docs/ko/README.md:79-89](), [install.sh:201-222]()

## Manual Installation

For users requiring custom dependency management or troubleshooting:

### Dependencies Installation

```bash
conda create -n GPTSoVits python=3.10
conda activate GPTSoVits

pip install -r extra-req.txt --no-deps
pip install -r requirements.txt
```

### Core Dependencies Analysis

The main dependencies from `requirements.txt` include:

| Category | Packages | Purpose |
|----------|----------|---------|
| **Deep Learning** | `torch`, `torchaudio`, `pytorch-lightning>=2.4` | Neural network framework |
| **Audio Processing** | `librosa==0.10.2`, `ffmpeg-python`, `av>=11` | Audio manipulation |
| **NLP/Text** | `transformers>=4.43,<=4.50`, `sentencepiece`, `tokenizers` | Text processing |
| **ASR** | `funasr==1.0.27`, `faster-whisper` via `ctranslate2>=4.0,<5` | Speech recognition |
| **Language-Specific** | `pypinyin`, `pyopenjtalk>=0.4.1`, `g2p_en`, `jieba_fast` | Multi-language support |
| **Web Interface** | `gradio<5`, `fastapi[standard]>=0.115.2` | User interfaces |
| **Utilities** | `numpy<2.0`, `scipy`, `tqdm`, `psutil` | General utilities |

Sources: [requirements.txt:1-46]()

### FFmpeg Installation

#### Conda Users
```bash
conda activate GPTSoVits
conda install ffmpeg
```

#### Ubuntu/Debian
```bash
sudo apt install ffmpeg
sudo apt install libsox-dev
```

#### Windows Manual
Download and place in GPT-SoVITS root directory:
- [ffmpeg.exe](https://huggingface.co/lj1995/VoiceConversionWebUI/blob/main/ffmpeg.exe)
- [ffprobe.exe](https://huggingface.co/lj1995/VoiceConversionWebUI/blob/main/ffprobe.exe)

Install [Visual Studio 2017 Redistributable](https://aka.ms/vs/17/release/vc_redist.x86.exe)

#### macOS
```bash
brew install ffmpeg
```

Sources: [docs/ko/README.md:102-129]()

## Docker Deployment

### Docker Image Selection

GPT-SoVITS provides multiple Docker image variants:

```mermaid
graph TB
    subgraph "Docker Images"
        FullCU126["GPT-SoVITS-CU126<br/>Full Version"]
        FullCU128["GPT-SoVITS-CU128<br/>Full Version"]
        LiteCU126["GPT-SoVITS-CU126-Lite<br/>Minimal Dependencies"]
        LiteCU128["GPT-SoVITS-CU128-Lite<br/>Minimal Dependencies"]
    end
    
    subgraph "Base Components"
        BaseImage["xxxxrt666/torch-base<br/>Dockerfile:4"]
        InstallScript["Docker/install_wrapper.sh<br/>Dockerfile:37"]
        Requirements["requirements.txt<br/>Dockerfile:33"]
        ExtraReq["extra-req.txt<br/>Dockerfile:31"]
    end
    
    subgraph "Model Mounting"
        PretrainedMount["Link: pretrained_models<br/>Dockerfile:58"]
        G2PWMount["Link: G2PWModel<br/>Dockerfile:59"]
        ASRMount["Link: asr_models<br/>Dockerfile:60"]
        UVR5Mount["Link: uvr5_weights<br/>Dockerfile:61"]
    end
    
    FullCU126 --> BaseImage
    FullCU128 --> BaseImage
    LiteCU126 --> BaseImage
    LiteCU128 --> BaseImage
    
    BaseImage --> InstallScript
    InstallScript --> Requirements
    Requirements --> ExtraReq
    
    ExtraReq --> PretrainedMount
    PretrainedMount --> G2PWMount
    G2PWMount --> ASRMount
    ASRMount --> UVR5Mount
```

### Docker Compose Usage

```bash
docker compose run --service-ports <GPT-SoVITS-CU126-Lite|GPT-SoVITS-CU128-Lite|GPT-SoVITS-CU126|GPT-SoVITS-CU128>
```

### Environment Variables

- `is_half`: Controls half-precision (fp16) usage
- `CUDA_VERSION`: CUDA version selection via [Dockerfile:10-12]()
- `LITE`: Enables lite mode via [Dockerfile:20-21]()

### Building Custom Images

```bash
bash docker_build.sh --cuda <12.6|12.8> [--lite]
```

Sources: [docs/ko/README.md:130-179](), [Dockerfile:1-62]()

## Model Downloads

### Required Models

The installation process downloads several model components:

1. **Pretrained Models** → `GPT_SoVITS/pretrained_models/`
   - Core neural network weights
   - Version-specific model files (V2, V3, V4, V2Pro)

2. **G2PWModel** → `GPT_SoVITS/text/G2PWModel/`
   - Chinese grapheme-to-phoneme conversion
   - Required for Chinese TTS via [GPT_SoVITS/text/g2pw/onnx_api.py:58-80]()

3. **UVR5 Weights** → `tools/uvr5/uvr5_weights/`
   - Vocal/instrumental separation models
   - Optional, downloaded with `--download-uvr5` flag

4. **ASR Models** → `tools/asr/models/`
   - Automatic Speech Recognition models
   - Downloaded on-demand during first use

### Model Source Options

| Source | Base URL | Use Case |
|--------|----------|----------|
| `HF` | `https://huggingface.co/XXXXRT/GPT-SoVITS-Pretrained/` | Default, global access |
| `HF-Mirror` | `https://hf-mirror.com/XXXXRT/GPT-SoVITS-Pretrained/` | China mirror |
| `ModelScope` | `https://www.modelscope.cn/models/XXXXRT/GPT-SoVITS-Pretrained/` | China alternative |

Sources: [install.sh:232-253](), [install.ps1:149-174]()

## Post-Installation Verification

After installation, verify the setup by launching the web interface:

### Integrated Package Users
```bash
# Double-click go-webui.bat (Windows)
# or
go-webui.ps1
```

### Manual Installation Users
```bash
python webui.py
```

### Version Switching
```bash
# Switch to V1
python webui.py v1

# Or use version-specific launchers
go-webui-v1.bat  # Windows V1
go-webui-v2.bat  # Windows V2
```

Sources: [docs/ko/README.md:221-241]()

## Troubleshooting

### Common Issues

1. **CUDA Not Detected**: The installation scripts automatically fall back to CPU if GPU drivers are not found via [install.sh:296-305]()

2. **ROCm on WSL2**: Special handling for WSL2 ROCm compatibility via [install.sh:371-378]()

3. **Model Download Failures**: Multiple source options available for regions with restricted access

4. **Build Tool Issues**: Automatic GCC installation on Linux systems lacking modern compilers via [install.sh:184-199]()

Sources: [install.sh:296-305](), [install.sh:371-378](), [install.sh:184-199]()

---

# Page: Model Versions and Evolution

# Model Versions and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/Changelog_CN.md](docs/cn/Changelog_CN.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/en/Changelog_EN.md](docs/en/Changelog_EN.md)
- [docs/ja/Changelog_JA.md](docs/ja/Changelog_JA.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/Changelog_KO.md](docs/ko/Changelog_KO.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/Changelog_TR.md](docs/tr/Changelog_TR.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



This document describes the different model versions in GPT-SoVITS, their architectural differences, hardware requirements, and how they evolved over time. It covers the technical implementation details of v1, v2, v3, v4, and v2Pro/v2ProPlus variants.

For information about training these models, see [Model Training](#6). For inference-specific implementation, see [TTS Inference Process](#7.1). For model file management and loading, see [Version Detection and Model Loading](#8.3).

---

## Version Timeline and Feature Overview

GPT-SoVITS has evolved through six major version families since its initial release, each addressing specific quality or performance goals:

| Version | Release Date | Output Sample Rate | Vocoder | Key Features | VRAM (Training) | Intended Use Case |
|---------|--------------|-------------------|---------|--------------|-----------------|-------------------|
| v1 | Jan 2024 | 32kHz | Direct decode | Original architecture | ~10GB | Initial release |
| v2 | Aug 2024 | 32kHz | Direct decode | Korean/Cantonese, 5k hours pretrain | ~10GB | Multi-language baseline |
| v3 | Feb 2025 | 24kHz | BigVGAN | CFM architecture, LoRA support | 8GB (LoRA) / 14GB (full) | High similarity, low VRAM |
| v4 | Apr 2025 | 48kHz | HiFiGAN | Fixed metallic artifacts | 8GB (LoRA) / 14GB (full) | Production quality |
| v2Pro | Jun 2025 | 32kHz | Direct decode | Speaker verification layer | ~12GB | Enhanced similarity |
| v2ProPlus | Jun 2025 | 32kHz | Direct decode | Enhanced speaker verification | ~12GB | Maximum similarity |

**Sources:** [README.md:293-368](), [docs/cn/Changelog_CN.md:360-625](), [docs/en/Changelog_EN.md:1-626]()

---

## Architecture Evolution Diagram

```mermaid
graph TB
    subgraph "v1/v2 Architecture (2024-08)"
        V1Text["Text Input"]
        V1GPT["GPT Model<br/>Text2SemanticLightningModule<br/>s1longer.yaml"]
        V1Semantic["Semantic Tokens<br/>Discrete Codes"]
        V1SoVITS["SoVITS Generator<br/>SynthesizerTrn<br/>s2.json"]
        V1VQ["VQ Decoder<br/>vq.decode()"]
        V1Audio["32kHz Audio<br/>Direct Output"]
        
        V1Text --> V1GPT
        V1GPT --> V1Semantic
        V1Semantic --> V1SoVITS
        V1SoVITS --> V1VQ
        V1VQ --> V1Audio
    end
    
    subgraph "v3 Architecture (2025-02)"
        V3Text["Text Input"]
        V3GPT["GPT Model<br/>s1longer-v2.yaml<br/>LoRA Support"]
        V3Semantic["Semantic Tokens"]
        V3SoVITS["SoVITS Generator<br/>SynthesizerTrnV3<br/>ConditionalFlowMatching"]
        V3Mel["Mel Spectrogram<br/>24kHz"]
        V3BigVGAN["BigVGAN Vocoder<br/>models--nvidia--bigvgan_v2_24khz"]
        V3Audio["24kHz Audio"]
        V3SR["Optional SuperResolution<br/>AP-BWE 24k→48k"]
        V3Final["48kHz Audio"]
        
        V3Text --> V3GPT
        V3GPT --> V3Semantic
        V3Semantic --> V3SoVITS
        V3SoVITS --> V3Mel
        V3Mel --> V3BigVGAN
        V3BigVGAN --> V3Audio
        V3Audio --> V3SR
        V3SR --> V3Final
    end
    
    subgraph "v4 Architecture (2025-04)"
        V4Text["Text Input"]
        V4GPT["GPT Model<br/>Same as v3"]
        V4Semantic["Semantic Tokens"]
        V4SoVITS["SoVITS Generator<br/>SynthesizerTrnV4<br/>ConditionalFlowMatching"]
        V4Mel["Mel Spectrogram<br/>48kHz Native"]
        V4HiFiGAN["HiFiGAN Vocoder<br/>gsv-v4-pretrained/vocoder.pth"]
        V4Audio["48kHz Audio<br/>No Artifacts"]
        
        V4Text --> V4GPT
        V4GPT --> V4Semantic
        V4Semantic --> V4SoVITS
        V4SoVITS --> V4Mel
        V4Mel --> V4HiFiGAN
        V4HiFiGAN --> V4Audio
    end
    
    subgraph "v2Pro Architecture (2025-06)"
        V2PText["Text Input"]
        V2PGPT["GPT Model<br/>Same as v2"]
        V2PSemantic["Semantic Tokens"]
        V2PSV["Speaker Verification<br/>pretrained_eres2netv2w24s4ep4.ckpt<br/>20480-dim embedding"]
        V2PSoVITS["SoVITS Generator<br/>SynthesizerTrnV2Pro<br/>s2v2Pro.json + SV conditioning"]
        V2PVQ["VQ Decoder"]
        V2PAudio["32kHz Audio<br/>Enhanced Similarity"]
        
        V2PText --> V2PGPT
        V2PGPT --> V2PSemantic
        V2PSemantic --> V2PSoVITS
        V2PSV --> V2PSoVITS
        V2PSoVITS --> V2PVQ
        V2PVQ --> V2PAudio
    end
```

**Sources:** [README.md:293-368](), [GPT_SoVITS/module/models.py:1-1500](), [docs/cn/Changelog_CN.md:408-625]()

---

## Version 1 & 2: Foundation Architecture

### Core Characteristics

v1 and v2 share the same fundamental architecture, with v2 adding language support and expanding pretraining data:

- **Direct waveform generation** via VQ-VAE decoder without separate vocoder
- **32kHz sampling rate** throughout the pipeline
- **SynthesizerTrn architecture** based on VITS with modifications
- **Pretrained weights**: v1 uses 2k hours, v2 uses 5k hours of training data

### Model Components

**GPT Model (Text2Semantic):**
- Config: `s1longer.yaml` for both versions
- Checkpoint format: `.ckpt` files in `GPT_weights/` or `GPT_weights_v2/`
- Architecture: Transformer-based autoregressive model
- Purpose: Converts phoneme sequences + BERT features → semantic token sequences

**SoVITS Model (Acoustic):**
- Config: `s2.json` for both versions
- Checkpoint format: `.pth` files in `SoVITS_weights/` or `SoVITS_weights_v2/`
- Key classes: `SynthesizerTrn`, `ResidualCouplingBlock`, `Generator`
- VQ component: Integrated quantizer with `vq.decode()` method for direct audio generation

### Version 2 Enhancements

Released August 2024 with the following improvements:

1. **Language Support Expansion**
   - Added Korean (`ko`) and Cantonese (`yue`) language codes
   - Updated `g2p` processing with `g2pk2`, `ko_pron`, `ToJyutping` dependencies
   
2. **Text Processing Improvements**
   - Enhanced Chinese text frontend with `g2pW` polyphone disambiguation
   - Better number and symbol normalization from PaddleSpeech

3. **Training Data**
   - Expanded from 2k to 5k hours of multilingual speech
   - Improved handling of low-quality reference audio

**Sources:** [README.md:293-316](), [docs/cn/Changelog_CN.md:360-406](), [requirements.txt:1-44]()

---

## Version 3: CFM Architecture with LoRA

### Architectural Changes

Released February 2025, v3 introduced a fundamental shift from direct decoding to a two-stage generation process:

```mermaid
graph LR
    Semantic["Semantic Tokens"] --> CFM["ConditionalFlowMatching<br/>SynthesizerTrnV3"]
    CFM --> Mel["Mel Spectrogram<br/>24kHz 100-band"]
    Mel --> BigVGAN["BigVGAN Vocoder<br/>nvidia/bigvgan_v2_24khz_100band_256x"]
    BigVGAN --> Audio["24kHz Audio"]
    Audio -.Optional.-> SR["AP-BWE Super-Resolution"]
    SR -.-> HQ["48kHz Audio"]
```

### Key Technical Improvements

**1. Conditional Flow Matching (CFM)**
- Replaces direct VQ decoding with flow-based generation
- Better captures prosody and timbre variations
- Architecture borrowed from F5-TTS and adapted for voice cloning

**2. BigVGAN v2 Vocoder**
- Model: `models--nvidia--bigvgan_v2_24khz_100band_256x/` directory
- 100-band mel spectrogram input
- Generator with anti-aliased periodic and multi-period discriminators
- Higher quality than v1/v2 VQ decoder, especially for zero-shot scenarios

**3. LoRA Training Support**
- Training script: `s2_train_v3_lora.py` (added 2025-02-23)
- Config parameter: `lora_rank` in JSON config files
- **VRAM requirement reduced from 14GB to 8GB**
- Uses `peft` library for parameter-efficient fine-tuning

**4. Audio Super-Resolution**
- Optional upsampling from 24kHz → 48kHz
- Model: AP-BWE (Audio-Prompt Bandwidth Extension)
- Location: `tools/AP_BWE_main/24kto48k/`
- Addresses "muffled" sound issue of 24kHz output

### Training Configuration

v3 introduces version-specific config files:

- GPT config: `s1longer-v2.yaml` (same as v2)
- SoVITS config: `s2v3.json` for full training, `s2v3_lora.json` for LoRA
- Pretrained weights: `s1v3.ckpt`, `s2Gv3.pth`

### Known Issues and v4 Motivation

v3 exhibits **metallic artifacts** due to non-integer-ratio upsampling in BigVGAN:
- 24kHz input → 48kHz output requires 2× upsampling
- BigVGAN's architecture introduces spectral artifacts at certain frequencies
- Issue documented in [docs/cn/Changelog_CN.md:435-464]()

**Sources:** [README.md:317-336](), [docs/cn/Changelog_CN.md:408-464](), [GPT_SoVITS/module/models_v3.py:1-1000]()

---

## Version 4: Production Quality with HiFiGAN

### Problem Statement and Solution

Released April 2025, v4 directly addresses v3's metallic artifact issue:

**Root Cause:**
- BigVGAN's upsampling layers introduce aliasing at non-integer ratios
- 24kHz → 48kHz is technically 2×, but internal processing caused artifacts

**Solution:**
- Replace BigVGAN with **HiFiGAN v4** vocoder
- Native 48kHz mel spectrogram generation (no upsampling needed)
- Redesigned SoVITS generator: `SynthesizerTrnV4` class

### Architecture Comparison: v3 vs v4

| Component | v3 | v4 |
|-----------|----|----|
| Mel Spectrogram | 24kHz, 100-band | 48kHz, 128-band |
| Vocoder | BigVGAN v2 | HiFiGAN v4 |
| Vocoder Checkpoint | `models--nvidia--bigvgan_v2_24khz_100band_256x/` | `gsv-v4-pretrained/vocoder.pth` |
| Generator Class | `SynthesizerTrnV3` | `SynthesizerTrnV4` |
| Output Quality | Metallic artifacts present | Clean, no artifacts |
| Super-resolution | Recommended (24k→48k) | Not needed |

### Implementation Details

**Mel Spectrogram Generation:**
```mermaid
graph LR
    Audio["Reference Audio<br/>16kHz input"] --> Resample["Resample to 48kHz"]
    Resample --> STFT["STFT Transform<br/>n_fft=2048<br/>hop_length=480"]
    STFT --> MelFilter["128-band Mel Filter"]
    MelFilter --> Mel["48kHz Mel Spec"]
```

**Model Files:**
- GPT: Same as v3 (`s1v3.ckpt`)
- SoVITS Generator: `gsv-v4-pretrained/s2v4.pth`
- Vocoder: `gsv-v4-pretrained/vocoder.pth`

**Training Configuration:**
- Config file: `s2v4.json` (full) or `s2v4_lora.json` (LoRA)
- LoRA support: Same 8GB VRAM as v3
- Training script: Shares `s2_train_v3_lora.py` with version detection

**Sources:** [README.md:337-351](), [docs/cn/Changelog_CN.md:490-525](), [GPT_SoVITS/module/models_v4.py:1-1000]()

---

## Version 2Pro/2ProPlus: Enhanced Speaker Verification

### Design Philosophy

Released June 2025, the v2Pro series addresses a specific limitation:

**Observation:** 
- v1/v2 work well with average-quality training data
- v3/v4 require high-quality data and lean toward reference audio rather than training set
- Trade-off: v3/v4 have better quality but are more sensitive to data quality

**Solution:**
- Maintain v2's robustness and hardware efficiency
- Add explicit **speaker verification** embeddings for better similarity
- Achieve quality between v2 and v4 without v3/v4's data sensitivity

### Architecture Additions

```mermaid
graph TB
    RefAudio["Reference Audio"] --> SV["Speaker Verification<br/>pretrained_eres2netv2w24s4ep4.ckpt<br/>eres2netv2 model"]
    RefAudio --> Hubert["CNHubert SSL<br/>768-dim features"]
    SV --> Embed["20480-dim<br/>Speaker Embedding"]
    Embed --> Concat["Concatenate with<br/>acoustic features"]
    Hubert --> Concat
    Concat --> SoVITS["SynthesizerTrnV2Pro<br/>Modified to accept SV"]
    SoVITS --> VQ["VQ Decoder"]
    VQ --> Audio["32kHz Audio"]
```

### Speaker Verification Module

**Model:** `pretrained_eres2netv2w24s4ep4.ckpt`
- Based on eres2netv2 architecture (ERes2Net-W24-S4-EP4 variant)
- Trained on Chinese speech for speaker recognition tasks
- Extracts 20,480-dimensional speaker embeddings

**Integration Points:**
- Feature extraction: `2-get-sv.py` script (data preparation stage)
- Storage: `5.1-sv/*.pt` files alongside other features
- Inference: Loaded in `TTS.py` and concatenated with acoustic features

### v2Pro vs v2ProPlus

| Aspect | v2Pro | v2ProPlus |
|--------|-------|-----------|
| Base Model | `s2Gv2Pro.pth` / `s2Dv2Pro.pth` | `s2Gv2ProPlus.pth` / `s2Dv2ProPlus.pth` |
| SV Integration | Standard concatenation | Enhanced fusion mechanism |
| Similarity Performance | Better than v4 | Best overall |
| VRAM Usage | ~12GB | ~12GB |

### Training Requirements

**Data Preparation:**
1. Standard v1/v2 pipeline (BERT, Hubert, semantic tokens)
2. **Additional:** Speaker verification extraction via `2-get-sv.py`
3. Output directory: `logs/{exp_name}/5.1-sv/`

**Training Configuration:**
- Config: `s2v2Pro.json` or `s2v2ProPlus.json`
- Training script: `s2_train.py` (detects v2Pro via config)
- Pretrained weights: Four files total (G and D for both Pro and ProPlus)

**Sources:** [README.md:352-368](), [docs/cn/Changelog_CN.md:559-625](), [GPT_SoVITS/pretrained_models/sv/]()

---

## Hardware Requirements Comparison

### VRAM Requirements by Version and Use Case

| Version | Inference (FP16) | Inference (FP32) | Training (Full) | Training (LoRA) |
|---------|------------------|------------------|-----------------|-----------------|
| v1 | 4GB | 6GB | 10GB | N/A |
| v2 | 4GB | 6GB | 10GB | N/A |
| v3 | 5GB | 8GB | 14GB | **8GB** |
| v4 | 5GB | 8GB | 14GB | **8GB** |
| v2Pro | 4.5GB | 7GB | 12GB | N/A |
| v2ProPlus | 4.5GB | 7GB | 12GB | N/A |

### Precision Support by GPU Architecture

```mermaid
graph TB
    GPU16["NVIDIA 16-series<br/>GTX 1660, etc"] --> FP32Only["FP32 Only<br/>No Tensor Cores"]
    GPU20["NVIDIA 20-series<br/>RTX 2060, etc"] --> Mixed["FP16 Supported<br/>but slower than 30-series"]
    GPU30["NVIDIA 30-series<br/>RTX 3060+"] --> FastFP16["FP16 Fast<br/>Recommended"]
    GPU40["NVIDIA 40-series<br/>RTX 4060+"] --> Fastest["FP16 Fastest<br/>Best Choice"]
    AMD["AMD GPUs<br/>ROCm 6.2"] --> AMDSP["FP16 Supported<br/>Linux Only"]
    Mac["Apple Silicon<br/>M1/M2/M3"] --> MPSCPU["CPU Training<br/>MPS/CPU Inference"]
    
    FP32Only --> Config["Auto-detected in<br/>config.py:is_half()"]
    Mixed --> Config
    FastFP16 --> Config
    Fastest --> Config
    AMDSP --> Config
    MPSCPU --> Config
```

**Auto-detection Logic:**
The system automatically determines precision support:
- 16-series and older: Forces FP32 via `torch.cuda.get_device_capability()`
- 20-series and newer: Enables FP16 by default
- Mac: Always uses FP32 for training, CPU for inference (MPS slower than CPU)

**Sources:** [config.py:1-200](), [README.md:57-101](), [docs/cn/README.md:52-94]()

---

## Model File Structure and Naming Conventions

### Directory Organization

```
GPT_SoVITS/pretrained_models/
├── gsv-v2final-pretrained/           # v2 base models
│   ├── s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt
│   └── s2G488k.pth
├── s1v3.ckpt                         # v3 GPT
├── s2Gv3.pth                         # v3 SoVITS Generator
├── models--nvidia--bigvgan_v2_24khz_100band_256x/  # v3 vocoder
│   └── [HuggingFace model files]
├── gsv-v4-pretrained/                # v4 models
│   ├── s2v4.pth                      # v4 SoVITS Generator
│   └── vocoder.pth                   # v4 HiFiGAN vocoder
├── v2Pro/                            # v2Pro models
│   ├── s2Gv2Pro.pth
│   ├── s2Dv2Pro.pth
│   ├── s2Gv2ProPlus.pth
│   └── s2Dv2ProPlus.pth
└── sv/                               # Speaker verification
    └── pretrained_eres2netv2w24s4ep4.ckpt
```

### Custom Trained Models

User-trained checkpoints follow these patterns:

**GPT Models:**
```
GPT_weights_v2/{exp_name}-e{epoch}.ckpt
GPT_weights_v3/{exp_name}-e{epoch}.ckpt
GPT_weights_v4/{exp_name}-e{epoch}.ckpt
```

**SoVITS Models:**
```
SoVITS_weights_v2/{exp_name}_e{epoch}_s{step}.pth
SoVITS_weights_v3/{exp_name}_e{epoch}_s{step}.pth
SoVITS_weights_v4/{exp_name}_e{epoch}_s{step}.pth
SoVITS_weights_v2Pro/{exp_name}_e{epoch}_s{step}.pth
```

**LoRA Adapters (v3/v4):**
```
SoVITS_weights_v3/{exp_name}_lora_e{epoch}_s{step}.pth
SoVITS_weights_v4/{exp_name}_lora_e{epoch}_s{step}.pth
```

**Sources:** [GPT_SoVITS/pretrained_models/](), [GPT_weights/](), [SoVITS_weights/]()

---

## Version Detection Mechanisms

### Automatic Version Identification

The system uses multiple strategies to detect model versions, implemented in `process_ckpt.py`:

```mermaid
graph TD
    Load["Load Checkpoint"] --> CheckPath{"Path contains<br/>version marker?"}
    CheckPath -->|Yes| PathVersion["Extract from path<br/>'v2', 'v3', 'v4', 'v2Pro'"]
    CheckPath -->|No| CheckSize{"Check file size"}
    CheckSize --> Hash["Compute SHA256 hash<br/>of checkpoint"]
    Hash --> Lookup["Lookup in known<br/>version table"]
    Lookup -->|Found| HashVersion["Version from hash"]
    Lookup -->|Not Found| CheckHeader{"Inspect model<br/>architecture"}
    CheckHeader --> InferVersion["Infer from<br/>layer names/shapes"]
    
    PathVersion --> Return["Return Version"]
    HashVersion --> Return
    InferVersion --> Return
```

### Detection Strategy Implementation

**1. Path-based Detection:**
- Checks if path contains `'v2'`, `'v3'`, `'v4'`, `'v2Pro'`, `'v2ProPlus'`
- Most reliable method for explicitly versioned checkpoints

**2. Hash-based Detection:**
- Computes SHA256 of checkpoint file
- Maintains table of known pretrained model hashes
- Used for official pretrained models

**3. Architecture Inspection:**
- Loads checkpoint and examines `state_dict` keys
- v3/v4 detection: Presence of `flow_matching` modules
- v2Pro detection: Presence of `sv_proj` (speaker verification projection) layers
- LoRA detection: Presence of `lora_A` and `lora_B` keys

### Code References for Version Detection

The version detection logic is distributed across:

- Main detection: [GPT_SoVITS/process_ckpt.py:1-200]()
- Config loading: [GPT_SoVITS/inference_webui.py:100-300]()
- Model instantiation: [GPT_SoVITS/module/models.py:1-100](), [GPT_SoVITS/module/models_v3.py:1-100](), [GPT_SoVITS/module/models_v4.py:1-100]()

**Sources:** [GPT_SoVITS/process_ckpt.py](), [GPT_SoVITS/inference_webui.py:100-500]()

---

## Version Selection Guidelines

### Decision Matrix by Use Case

| Use Case | Recommended Version | Rationale |
|----------|---------------------|-----------|
| **Low VRAM (8GB)** | v3 or v4 with LoRA | LoRA training reduces VRAM from 14GB to 8GB |
| **Average quality training data** | v1, v2, or v2Pro | More robust to noise, works with imperfect recordings |
| **High quality training data** | v3 or v4 | Superior quality with clean recordings |
| **Zero-shot (no training)** | v3 or v4 | Better timbre capture from reference audio alone |
| **Maximum similarity to reference** | v2ProPlus | Best speaker matching, v2's robustness |
| **Production deployment** | v4 | No artifacts, 48kHz native, clean output |
| **Fast inference CPU** | v1 or v2 | No vocoder overhead |
| **Multilingual (Korean/Cantonese)** | v2 or later | v1 lacks Korean/Cantonese support |

### Migration Paths

**From v1 to v2:**
1. Update dependencies: `pip install -r requirements.txt`
2. Download v2 pretrained models from HuggingFace
3. Download G2PWModel for Chinese text processing
4. Re-train or continue training with v2 base model

**From v2 to v3:**
1. Update dependencies (adds `peft`, `rotary_embedding_torch`, etc.)
2. Download v3 pretrained models: `s1v3.ckpt`, `s2Gv3.pth`
3. Download BigVGAN vocoder: `models--nvidia--bigvgan_v2_24khz_100band_256x/`
4. Optionally download AP-BWE super-resolution model
5. Use `s2_train_v3_lora.py` for 8GB VRAM training

**From v3 to v4:**
1. Update dependencies: `pip install -r requirements.txt`
2. Download v4 models: `gsv-v4-pretrained/s2v4.pth`, `vocoder.pth`
3. GPT model: Can reuse v3 GPT checkpoint (`s1v3.ckpt`)
4. SoVITS: Must train new v4 model or use v4 pretrained base

**From v2 to v2Pro:**
1. Update dependencies
2. Download speaker verification model: `sv/pretrained_eres2netv2w24s4ep4.ckpt`
3. Download v2Pro models (4 files: Pro and ProPlus, G and D)
4. **Important:** Re-run data preparation with `2-get-sv.py` to extract speaker embeddings
5. Training uses `s2v2Pro.json` config

**Sources:** [README.md:293-368](), [docs/cn/Changelog_CN.md:360-625](), [install.sh:1-400]()

---

## Version-Specific Configuration Files

### Configuration File Mapping

| Version | GPT Config | SoVITS Config | Training Script |
|---------|-----------|---------------|-----------------|
| v1 | `s1longer.yaml` | `s2.json` | `s1_train.py`, `s2_train.py` |
| v2 | `s1longer-v2.yaml` | `s2.json` | `s1_train.py`, `s2_train.py` |
| v3 | `s1longer-v2.yaml` | `s2v3.json` or `s2v3_lora.json` | `s1_train.py`, `s2_train_v3_lora.py` |
| v4 | `s1longer-v2.yaml` | `s2v4.json` or `s2v4_lora.json` | `s1_train.py`, `s2_train_v3_lora.py` |
| v2Pro | `s1longer-v2.yaml` | `s2v2Pro.json` | `s1_train.py`, `s2_train.py` |
| v2ProPlus | `s1longer-v2.yaml` | `s2v2ProPlus.json` | `s1_train.py`, `s2_train.py` |

### Key Configuration Differences

**GPT Configuration (YAML):**
- `s1longer.yaml`: v1 base configuration
- `s1longer-v2.yaml`: v2+ configuration with expanded vocabulary and language support
- Key parameters: `batch_size`, `epochs`, `learning_rate`, `use_dpo_loss`

**SoVITS Configuration (JSON):**

v1/v2 (`s2.json`):
- Standard VITS-based architecture
- No LoRA, no CFM, no speaker verification

v3 (`s2v3.json`, `s2v3_lora.json`):
- Adds `flow_matching` section
- `lora_rank`: Enables LoRA (typically 32 or 64)
- `text_lr_rate`: Separate learning rate for text encoder

v4 (`s2v4.json`, `s2v4_lora.json`):
- Similar to v3 but with different mel spectrogram parameters
- `n_fft`: 2048 (vs 1024 in v3)
- `hop_length`: 480 (vs 320 in v3)
- `sampling_rate`: 48000 (vs 24000 in v3)

v2Pro/v2ProPlus (`s2v2Pro.json`, `s2v2ProPlus.json`):
- Adds `use_sv`: true (enables speaker verification)
- `sv_dim`: 20480 (speaker embedding dimension)

**Sources:** [configs/s1longer.yaml](), [configs/s1longer-v2.yaml](), [configs/s2.json](), [configs/s2v3.json](), [configs/s2v4.json](), [configs/s2v2Pro.json]()

---

## Performance Characteristics

### Inference Speed Comparison (RTF)

Real-Time Factor (RTF) measurements on reference hardware:

| Version | RTX 4090 | RTX 4060 Ti | M4 CPU | Notes |
|---------|----------|-------------|--------|-------|
| v1 | ~0.020 | ~0.035 | ~0.650 | Fastest, no vocoder |
| v2 | ~0.020 | ~0.035 | ~0.650 | Same as v1 |
| v2ProPlus | **0.014** | **0.028** | ~0.526 | Fastest overall (demo: [huggingface space](https://lj1995-gpt-sovits-proplus.hf.space/)) |
| v3 | ~0.040 | ~0.070 | ~1.200 | Slower due to BigVGAN |
| v4 | ~0.035 | ~0.060 | ~1.100 | Slightly faster than v3 |

**RTF Interpretation:**
- RTF < 1.0: Faster than real-time (can generate audio faster than its duration)
- RTF = 0.028: Can synthesize 1 minute of audio in 1.68 seconds
- Lower is better

### Quality vs Speed Trade-off

```mermaid
graph LR
    v1["v1/v2<br/>Fast but basic<br/>RTF~0.020"]
    v2Pro["v2Pro/Plus<br/>Fast + Enhanced<br/>RTF~0.014-0.028"]
    v3["v3<br/>High Quality<br/>RTF~0.040-0.070"]
    v4["v4<br/>Best Quality<br/>RTF~0.035-0.060"]
    
    v1 -->|"Add Speaker Verification"| v2Pro
    v1 -->|"Add CFM + BigVGAN"| v3
    v3 -->|"Replace with HiFiGAN"| v4
    
    v2Pro -."|Superior to v4|<br/>but faster".-> Quality["Quality Ranking<br/>at similar hardware cost"]
    v4 -."|Best overall|<br/>but slower".-> Quality
```

**Sources:** [README.md:46-49](), [docs/cn/README.md:343-358]()

---

## Common Issues and Solutions by Version

### v3: Muffled/Dull Sound

**Problem:** Output sounds "muffled" or lacks high-frequency detail  
**Cause:** Native 24kHz output has limited frequency range (max 12kHz)  
**Solutions:**
1. Enable audio super-resolution (AP-BWE) to upsample 24kHz → 48kHz
2. Or upgrade to v4 which natively outputs 48kHz

### v3: Metallic Artifacts

**Problem:** Output contains metallic/robotic artifacts, especially on sustained notes  
**Cause:** BigVGAN's non-integer upsampling introduces spectral aliasing  
**Solution:** Upgrade to v4, which uses HiFiGAN to eliminate this issue entirely

### v2Pro: Missing Speaker Features

**Problem:** Training fails with "file not found" error for `5.1-sv/*.pt`  
**Cause:** Speaker verification features not extracted during data preparation  
**Solution:** Run `2-get-sv.py` to generate speaker embeddings before training

### v1/v2: Poor Quality on Clean Data

**Problem:** Training on high-quality studio recordings produces worse results than v3/v4  
**Cause:** v1/v2 architecture less capable of capturing fine details  
**Solution:** Use v3 or v4 for high-quality datasets; reserve v1/v2 for noisy data

### All Versions: 16-series GPU Training

**Problem:** Training fails with "RuntimeError: CUDA error: invalid configuration argument"  
**Cause:** 16-series GPUs lack tensor cores, half-precision not properly handled  
**Solution:** System auto-detects and forces FP32 in [config.py:is_half()]()

**Sources:** [docs/cn/Changelog_CN.md:435-464](), [GitHub Issues](), [config.py:1-200]()

---

This document provides a comprehensive technical overview of GPT-SoVITS model versions. For training procedures, see [Model Training](#6). For deployment and inference optimization, see [Inference and Deployment](#7).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)
- [tools/assets.py](tools/assets.py)

</details>



This guide walks first-time users through generating their first text-to-speech output using GPT-SoVITS with pretrained models. It covers launching the inference interface, preparing input materials, configuring basic parameters, and generating synthesized speech. This guide assumes installation is complete (see [Installation and Setup](#1.1)).

For training custom models, see [Training Pipeline](#2.3). For advanced inference configuration and API usage, see [Inference WebUI](#3.2) and [REST API](#3.3).

---

## Prerequisites

Before starting, verify the following:

**Installation Complete:**
- GPT-SoVITS installed via `install.sh`, `install.ps1`, integrated package, or manual installation
- Python environment activated (typically `conda activate GPTSoVits`)
- FFmpeg available in PATH

**Pretrained Models Downloaded:**
The pretrained models should be located in `GPT_SoVITS/pretrained_models/`. If `install.sh` or `install.ps1` ran successfully, these are already present. The required files include:

| Model Version | Files | Location |
|---------------|-------|----------|
| v2 (default) | `s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt`<br/>`s2G488k.pth` or `s2G2333k.pth` | `GPT_SoVITS/pretrained_models/gsv-v2final-pretrained/` |
| v3 | `s1v3.ckpt`<br/>`s2Gv3.pth`<br/>`models--nvidia--bigvgan_v2_24khz_100band_256x/` | `GPT_SoVITS/pretrained_models/` |
| v4 | `s2v4.pth`<br/>`vocoder.pth` | `GPT_SoVITS/pretrained_models/gsv-v4-pretrained/` |
| v2Pro/Plus | `s2Gv2Pro.pth` or `s2Gv2ProPlus.pth`<br/>`pretrained_eres2netv2w24s4ep4.ckpt` | `GPT_SoVITS/pretrained_models/v2Pro/`<br/>`GPT_SoVITS/pretrained_models/sv/` |

**Additional Models (Chinese TTS):**
- `G2PWModel/` directory in `GPT_SoVITS/text/` for Chinese polyphone disambiguation

**Reference Audio:**
- A 3-10 second audio clip of the target voice
- Clean speech (minimal background noise)
- Clear pronunciation
- Supported formats: WAV, MP3, OGG, FLAC

Sources: [README.md:193-212](), [install.sh:255-261]()

---

## Launching the Inference Interface

GPT-SoVITS provides two inference interfaces. For quick start, use the **Inference WebUI** (simpler, inference-only).

### Method 1: Inference WebUI (Recommended for Quick Start)

**Windows Integrated Package:**
```bash
# Double-click in file explorer
go-webui-v2.bat
# Or use PowerShell
go-webui-v2.ps1
```

**Other Platforms:**
```bash
python GPT_SoVITS/inference_webui.py
```

The interface will launch at `http://localhost:9872` by default.

**Alternative Launch (Fast Version):**
```bash
python GPT_SoVITS/inference_webui_fast.py
```
The fast version uses the optimized TTS pipeline from [TTS_infer_pack/TTS.py]() with better performance.

### Method 2: Main WebUI (All-in-One Interface)

If you prefer the full interface with training tools:

**Windows:**
```bash
go-webui.bat  # or go-webui.ps1
```

**Other Platforms:**
```bash
python webui.py
```

Navigate to the **1-GPT-SoVITS-TTS** → **1C-Inference** tab.

Sources: [README.md:273-291](), [GPT_SoVITS/inference_webui.py:84-86](), [GPT_SoVITS/inference_webui_fast.py:45-46]()

---

## Interface Overview

The inference interface consists of four main sections:

```mermaid
graph TB
    subgraph "Inference WebUI Layout"
        ModelSection["Model Selection Section<br/>GPT_dropdown, SoVITS_dropdown"]
        RefSection["Reference Information Section<br/>inp_ref, prompt_text, prompt_language"]
        TargetSection["Target Text Section<br/>text, text_language"]
        ParamsSection["Inference Settings Section<br/>top_k, top_p, temperature, etc."]
        OutputSection["Output Section<br/>Audio player & download"]
    end
    
    ModelSection --> RefSection
    RefSection --> TargetSection
    TargetSection --> ParamsSection
    ParamsSection --> OutputSection
    
    style ModelSection fill:#f9f9f9
    style RefSection fill:#f9f9f9
    style TargetSection fill:#f9f9f9
    style ParamsSection fill:#f9f9f9
```

**Key UI Components Mapping:**

| UI Element | Code Variable | Purpose |
|------------|---------------|---------|
| GPT Model List | `GPT_dropdown` | Select GPT checkpoint path |
| SoVITS Model List | `SoVITS_dropdown` | Select SoVITS checkpoint path |
| Primary Reference Audio | `inp_ref` | Main 3-10s voice sample |
| Auxiliary Reference Audio | `inp_refs` | Optional additional samples (v1/v2 only) |
| Reference Text | `prompt_text` | Transcript of reference audio |
| Reference Language | `prompt_language` | Language of reference audio |
| Target Text | `text` | Text to synthesize |
| Target Language | `text_language` | Language of target text |
| Generate Button | Triggers `get_tts_wav()` or `inference()` | Start synthesis |

Sources: [GPT_SoVITS/inference_webui.py:306-420](), [GPT_SoVITS/inference_webui_fast.py:306-420]()

---

## Step-by-Step: Your First TTS Generation

### Step 1: Verify Models Are Loaded

When the interface launches, the pretrained models are automatically loaded. Check the model dropdowns:

- **GPT Model List**: Should show available `.ckpt` files from `GPT_weights/` and pretrained paths
- **SoVITS Model List**: Should show available `.pth` files from `SoVITS_weights/` and pretrained paths

The default selections will be the pretrained v2 models if no custom models exist.

**Model Loading Flow:**
```mermaid
graph LR
    Launch["WebUI Launch"] --> LoadConfig["Read weight.json"]
    LoadConfig --> ScanWeights["Scan GPT_weights/ & SoVITS_weights/"]
    ScanWeights --> GetPretrained["Add Pretrained Paths"]
    GetPretrained --> PopulateDropdowns["Populate Dropdowns"]
    PopulateDropdowns --> LoadSelected["Load Selected Models"]
    
    LoadSelected --> InitGPT["Initialize t2s_model<br/>Text2SemanticLightningModule"]
    LoadSelected --> InitSoVITS["Initialize vq_model<br/>SynthesizerTrn or SynthesizerTrnV3"]
    LoadSelected --> InitSSL["Initialize ssl_model<br/>CNHubert"]
    LoadSelected --> InitBERT["Initialize bert_model<br/>AutoModelForMaskedLM"]
```

Sources: [GPT_SoVITS/inference_webui.py:45-72](), [GPT_SoVITS/inference_webui.py:376-400](), [config.py]()

### Step 2: Prepare Reference Audio

The reference audio is the voice sample that the system will clone. Requirements:

- **Duration**: 3-10 seconds (enforced by code check at [GPT_SoVITS/inference_webui.py:814-816]())
- **Format**: WAV, MP3, or other formats supported by librosa
- **Quality**: Clean, clear speech with minimal noise
- **Content**: Natural speech with normal prosody (avoid monotone or overly dramatic readings)

**File Selection:**
1. Click the **Primary Reference Audio** upload button
2. Select your audio file
3. The file path will populate in `inp_ref`

**Optional: Multiple References (v1/v2 only):**
For v1 and v2 models, you can upload additional reference audios in the **Auxiliary Reference Audio** section. These provide more voice characteristics. Not available for v3/v4.

Sources: [GPT_SoVITS/inference_webui.py:813-816](), [GPT_SoVITS/inference_webui.py:896-914]()

### Step 3: Enter Reference Text

The reference text is the transcript of what is said in the reference audio. This helps the model understand the phonetic content.

1. In the **Reference Text** field (`prompt_text`), type the exact words spoken in the reference audio
2. Select the **Reference Language** from the dropdown:
   - 中文 (Chinese - all_zh)
   - 英文 (English - en)
   - 日文 (Japanese - all_ja)
   - 粤语 (Cantonese - all_yue) [v2+]
   - 韩文 (Korean - all_ko) [v2+]
   - Mixed language options (中英混合, 日英混合, etc.)
   - 多语种混合 (Auto language detection)

**Reference-Free Mode:**
If you cannot determine what the reference audio says, enable the **"开启无参考文本模式"** (Enable reference-free mode) checkbox. In this mode, `prompt_text` is ignored. This is recommended only with fine-tuned GPT models and is NOT supported in v3/v4.

Sources: [GPT_SoVITS/inference_webui.py:344-360](), [GPT_SoVITS/inference_webui.py:779-781](), [GPT_SoVITS/inference_webui.py:793-796]()

### Step 4: Enter Target Text

The target text is what you want the synthesized voice to say.

1. In the **Target Text** field (`text`), enter the text to synthesize
2. Select the **Target Language** - should match the language of your target text
3. The text can be multiple sentences or paragraphs (will be automatically segmented)

**Text Processing:**
The system will:
- Normalize the text (numbers to words, symbols to text)
- Segment into sentences based on the **"怎么切"** (How to cut) setting
- Convert text to phonemes using language-specific G2P models
- Extract BERT features for Chinese text

```mermaid
graph LR
    InputText["User Input Text"] --> LangDetect["Language Detection<br/>LangSegmenter.getTexts"]
    LangDetect --> TextNorm["Text Normalization<br/>clean_text"]
    TextNorm --> G2P["G2P Conversion<br/>Text to Phonemes"]
    G2P --> BERT["BERT Feature Extraction<br/>get_bert_feature<br/>Chinese Only"]
    BERT --> PhoneSeq["Phoneme Sequence<br/>cleaned_text_to_sequence"]
```

Sources: [GPT_SoVITS/inference_webui.py:601-668](), [GPT_SoVITS/inference_webui.py:552-556](), [text/cleaner.py]()

### Step 5: Configure Basic Parameters

For your first generation, you can use the default parameters. Key parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| **top_k** | 15 | Limits vocabulary sampling (lower = more conservative) |
| **top_p** | 1.0 | Nucleus sampling threshold (lower = more focused) |
| **temperature** | 1.0 | Sampling randomness (lower = more deterministic) |
| **Speed Factor** | 1.0 | Speaking rate multiplier (0.6-1.65) |
| **Fragment Interval** | 0.3s | Pause between sentences |
| **How to Cut** | 凑四句一切 | Text segmentation strategy |

**Model-Specific Parameters:**

- **Sample Steps (v3/v4 only)**: Number of CFM (Conditional Flow Matching) diffusion steps. Options: 4, 8, 16, 32 (v3 default), 64, 128. Higher = better quality but slower.
- **Audio Super-sampling (v3 only)**: Upsample 24kHz output to 48kHz using AP-BWE model

Sources: [GPT_SoVITS/inference_webui.py:374-397](), [GPT_SoVITS/inference_webui_fast.py:374-416]()

### Step 6: Generate Speech

1. Click the **"合成语音"** (Synthesize Speech) button
2. The system will process through the following stages:

```mermaid
graph TB
    Start["Click Generate"] --> ValidateInputs["Validate Inputs<br/>Check ref_wav_path, text"]
    ValidateInputs --> LoadRef["Load Reference Audio<br/>librosa.load to 16kHz"]
    LoadRef --> ExtractSSL["Extract SSL Features<br/>ssl_model.model<br/>CNHubert"]
    ExtractSSL --> QuantizeVQ["Quantize to Codes<br/>vq_model.extract_latent<br/>→ prompt_semantic"]
    QuantizeVQ --> ProcessText["Process Text<br/>get_phones_and_bert"]
    ProcessText --> GPTInfer["GPT Inference<br/>t2s_model.model.infer_panel<br/>→ pred_semantic"]
    GPTInfer --> VersionCheck{Model<br/>Version?}
    
    VersionCheck -->|v1/v2| DecodeV1V2["Direct Decode<br/>vq_model.decode"]
    VersionCheck -->|v2Pro| DecodeV2Pro["Decode + SV<br/>sv_cn_model.compute_embedding3"]
    VersionCheck -->|v3| DecodeV3["CFM + BigVGAN<br/>vq_model.cfm.inference<br/>bigvgan_model"]
    VersionCheck -->|v4| DecodeV4["CFM + HiFiGAN<br/>vq_model.cfm.inference<br/>hifigan_model"]
    
    DecodeV1V2 --> Output["Audio Output<br/>32kHz WAV"]
    DecodeV2Pro --> Output
    DecodeV3 --> Output24["Audio Output<br/>24kHz or 48kHz WAV"]
    DecodeV4 --> Output48["Audio Output<br/>48kHz WAV"]
```

3. Progress is shown in the console with timing information
4. When complete, the audio player will display with the generated speech
5. Use the download button to save the output

**Processing Times (from [GPT_SoVITS/inference_webui.py:985]()):
- Stage 1: Reference audio processing
- Stage 2: Text processing per segment
- Stage 3: GPT semantic generation per segment
- Stage 4: SoVITS audio synthesis per segment

Sources: [GPT_SoVITS/inference_webui.py:751-1001](), [GPT_SoVITS/inference_webui_fast.py:150-202]()

---

## Understanding the Inference Pipeline

The complete inference pipeline involves several models working in sequence:

```mermaid
graph TB
    subgraph "Input Processing"
        RefAudio["Reference Audio<br/>3-10s WAV/MP3"]
        RefText["Reference Text<br/>prompt_text"]
        TargetText["Target Text<br/>text to synthesize"]
    end
    
    subgraph "Feature Extraction"
        SSL["SSL Model<br/>cnhubert.get_model<br/>CNHubert"]
        BERT["BERT Model<br/>bert_model<br/>AutoModelForMaskedLM"]
        G2PConv["G2P Converter<br/>clean_text<br/>Text → Phonemes"]
    end
    
    subgraph "Semantic Generation"
        VQEncode["VQ Encoder<br/>vq_model.extract_latent<br/>SSL Features → Codes"]
        GPTModel["GPT Model<br/>t2s_model<br/>Text2SemanticLightningModule"]
    end
    
    subgraph "Audio Synthesis"
        VQDecode["VQ Decoder<br/>vq_model.decode"]
        CFM["CFM v3/v4<br/>vq_model.cfm.inference"]
        Vocoder["Vocoder<br/>bigvgan_model v3<br/>hifigan_model v4"]
        SV["Speaker Verification<br/>sv_cn_model<br/>v2Pro only"]
    end
    
    RefAudio --> SSL
    SSL --> VQEncode
    VQEncode --> GPTModel
    
    RefText --> G2PConv
    TargetText --> G2PConv
    G2PConv --> BERT
    BERT --> GPTModel
    
    GPTModel --> VQDecode
    GPTModel --> CFM
    CFM --> Vocoder
    VQDecode --> SV
    SV --> FinalAudio["Synthesized Audio<br/>WAV output"]
    Vocoder --> FinalAudio
```

**Key Model Components:**

| Component | Class/Function | Location | Purpose |
|-----------|----------------|----------|---------|
| SSL Feature Extractor | `cnhubert.get_model()` | [feature_extractor/cnhubert.py]() | Extract acoustic features from reference audio |
| BERT Model | `AutoModelForMaskedLM` | [GPT_SoVITS/inference_webui.py:164]() | Extract contextual text features (Chinese only) |
| GPT Model | `Text2SemanticLightningModule` | [AR/models/t2s_lightning_module.py]() | Generate semantic token sequence from text |
| VQ Model (v1/v2) | `SynthesizerTrn` | [GPT_SoVITS/module/models.py]() | Encode/decode between audio and semantic tokens |
| VQ Model (v3/v4) | `SynthesizerTrnV3` | [GPT_SoVITS/module/models.py]() | CFM-based acoustic model |
| BigVGAN (v3) | `bigvgan.BigVGAN` | [BigVGAN/]() | Neural vocoder (mel to waveform, 24kHz) |
| HiFiGAN (v4) | `Generator` | [GPT_SoVITS/module/models.py]() | Neural vocoder (mel to waveform, 48kHz) |
| Speaker Verification | `SV` | [sv/]() | Extract speaker embeddings (v2Pro) |

Sources: [GPT_SoVITS/inference_webui.py:96-220](), [GPT_SoVITS/inference_webui.py:376-405](), [GPT_SoVITS/inference_webui.py:440-505]()

---

## Model Version Comparison

GPT-SoVITS has evolved through multiple versions, each with different characteristics:

| Feature | v1/v2 | v3 | v4 | v2Pro/Plus |
|---------|-------|----|----|------------|
| **Output Sample Rate** | 32kHz | 24kHz native | 48kHz native | 32kHz |
| **Synthesis Method** | Direct VQ decode | CFM + BigVGAN | CFM + HiFiGAN | VQ decode + SV |
| **Min Training Data** | 1 minute | < 1 minute | < 1 minute | 1 minute |
| **Timbre Similarity** | Good | Excellent | Excellent | Excellent |
| **VRAM (Training)** | ~14GB | ~8GB (LoRA) | ~8GB (LoRA) | ~14GB |
| **Inference Speed** | Fast | Medium | Medium | Fast |
| **Audio Quality** | Good | High (may sound muffled) | High (no artifacts) | High |
| **Aux References** | ✓ | ✗ | ✗ | ✓ |
| **Ref-Free Mode** | ✓ | ✗ | ✗ | ✓ |
| **Sample Steps Param** | ✗ | ✓ (4-128) | ✓ (4-32) | ✗ |
| **Super-sampling** | ✗ | ✓ (24→48kHz) | ✗ (native 48kHz) | ✗ |

**Version Selection Guidance:**

- **v2**: Best for fast inference and low VRAM. Works well with average audio quality training sets.
- **v3**: Best timbre similarity, good for minimal training data. May sound muffled at native 24kHz (use super-sampling).
- **v4**: Fixes v3's metallic artifacts, native 48kHz output. Current recommended version.
- **v2Pro/Plus**: Enhanced speaker verification, better similarity than v2 with similar speed. Best for high-quality voice cloning.

**Version Detection:**
The system automatically detects model version from checkpoint metadata using [process_ckpt.py:100-127](). Detection methods:
1. MD5 hash match for known pretrained models
2. File header bytes (custom format)
3. File size heuristics (fallback for old models)

Sources: [README.md:293-367](), [docs/cn/README.md:281-356](), [process_ckpt.py:72-126](), [GPT_SoVITS/inference_webui.py:229-243]()

---

## Common Parameters Explained

### Sampling Parameters

**top_k** (default: 15, range: 1-100)
- Controls vocabulary size during sampling
- Lower values = more conservative predictions (safer but less creative)
- Higher values = more vocabulary options (more creative but potentially unstable)
- Code: [GPT_SoVITS/inference_webui.py:884]()

**top_p** (default: 1.0, range: 0-1)
- Nucleus sampling threshold
- Considers tokens with cumulative probability up to `top_p`
- Lower values = more focused on likely tokens
- 1.0 = considers all tokens (no filtering)
- Code: [GPT_SoVITS/inference_webui.py:885]()

**temperature** (default: 1.0, range: 0-1)
- Controls randomness of predictions
- Lower values = more deterministic (repeatable, safer)
- Higher values = more random (more variation, potentially unstable)
- 0.6-0.8 recommended for stable generation
- Code: [GPT_SoVITS/inference_webui.py:886]()

**repetition_penalty** (default: 1.35, range: 0-2)
- Penalizes repeated tokens to avoid loops
- Values > 1.0 discourage repetition
- Higher values = stronger penalty
- Helps prevent stuttering or infinite loops
- Code: [GPT_SoVITS/inference_webui_fast.py:395]()

### Text Segmentation

The **"怎么切"** (How to cut) parameter controls text segmentation strategy:

| Option | Method | Code Function |
|--------|--------|---------------|
| 不切 | No splitting | Return as-is |
| 凑四句一切 | Every 4 sentences | [GPT_SoVITS/inference_webui.py:1023-1036]() |
| 凑50字一切 | Every 50 characters | [GPT_SoVITS/inference_webui.py:1038-1061]() |
| 按中文句号。切 | Split on Chinese period | [GPT_SoVITS/inference_webui.py:1063-1068]() |
| 按英文句号.切 | Split on English period | [GPT_SoVITS/inference_webui.py:1070-1075]() |
| 按标点符号切 | Split on all punctuation | [GPT_SoVITS/inference_webui.py:1078-1106]() |

Segmentation affects:
- Memory usage (longer segments = more memory)
- Prosody continuity (shorter segments = more natural pauses)
- Processing parallelization

Sources: [GPT_SoVITS/inference_webui.py:831-846](), [GPT_SoVITS/inference_webui.py:1004-1106]()

### Speed and Quality

**speed_factor** (default: 1.0, range: 0.6-1.65)
- Adjusts speaking rate through resampling
- < 1.0 = slower speech
- > 1.0 = faster speech
- Does not affect pitch (unlike time-stretching)
- Code: [GPT_SoVITS/inference_webui.py:917-922]()

**batch_size** (default: 20, range: 1-200)
- Number of semantic tokens processed together
- Higher = faster but more memory
- Lower = slower but less memory
- Primarily affects GPT inference stage
- Code: [GPT_SoVITS/inference_webui_fast.py:186]()

**sample_steps** (v3: 4-128, v4: 4-32, default: 32 for v3, 8 for v4)
- Number of CFM diffusion steps
- Higher = better quality but slower
- v3: 32-64 recommended for quality
- v4: 8-16 sufficient due to improved architecture
- Code: [GPT_SoVITS/inference_webui.py:958-959]()

Sources: [GPT_SoVITS/inference_webui_fast.py:174-196](), [GPT_SoVITS/inference_webui.py:272-273]()

---

## Troubleshooting

### Reference Audio Length Error

**Error Message:** "参考音频在3~10秒范围外，请更换！"

**Cause:** Reference audio duration outside 3-10 second range

**Solution:**
1. Check audio duration: `48000 < len(wav16k) < 160000` samples at 16kHz
2. Trim audio to 3-10 seconds using audio editor
3. Ensure audio isn't corrupted (try re-encoding)

**Code Check:** [GPT_SoVITS/inference_webui.py:814-816]()

### Empty Output or No Audio

**Possible Causes:**
1. **Empty reference text in v3/v4:** These versions require reference text
   - Solution: Fill in `prompt_text` or switch to v1/v2
2. **Model not loaded:** Check console for loading errors
   - Solution: Verify model files exist and restart interface
3. **Text too short:** Very short inputs may be filtered out
   - Solution: Use at least 5 characters per segment

**Related Code:** [GPT_SoVITS/inference_webui.py:770-777](), [GPT_SoVITS/inference_webui.py:781-783]()

### V3 Model LoRA Loading Error

**Error Message:** "SoVITS v3 底模缺失，无法加载相应 LoRA 权重"

**Cause:** Attempting to load v3 LoRA checkpoint without base model

**Solution:**
1. Download v3 pretrained base model `s2Gv3.pth` from [HuggingFace](https://huggingface.co/lj1995/GPT-SoVITS)
2. Place in `GPT_SoVITS/pretrained_models/`
3. Restart interface

**Code Check:** [GPT_SoVITS/inference_webui.py:237-240](), [GPT_SoVITS/inference_webui_fast.py:241-244]()

### Model Version Mismatch

**Symptom:** Model loads but synthesis fails or produces garbled audio

**Cause:** Incorrect version detection or mixing v1/v2 symbols with v3/v4 models

**Solution:**
1. Check version detection in console output
2. Ensure GPT and SoVITS models are compatible versions
3. For custom models, verify version metadata in checkpoint

**Version Detection:** [process_ckpt.py:100-127]()

### Out of Memory (CUDA OOM)

**Symptom:** `RuntimeError: CUDA out of memory`

**Solutions:**
1. **Lower batch_size:** Reduce from 20 to 10 or 5
2. **Use FP16:** Enable half-precision via `is_half=True` environment variable
3. **Shorter text segments:** Use more aggressive segmentation
4. **Use v3/v4 LoRA:** Requires only ~8GB VRAM vs 14GB for full fine-tuning
5. **Close other GPU applications**

**Memory Usage by Version:**
- v1/v2 inference: ~4-6GB
- v3 inference: ~5-7GB
- v4 inference: ~5-7GB
- v2Pro inference: ~6-8GB

### Language Not Supported

**Symptom:** Incorrect pronunciation or missing language option

**Supported Languages (v2+):**
- Chinese (Mandarin): all_zh, zh
- English: en
- Japanese: all_ja, ja
- Cantonese: all_yue, yue
- Korean: all_ko, ko
- Mixed: auto, auto_yue

**v1 Supported Languages:** Chinese, English, Japanese only

**Code:** [GPT_SoVITS/inference_webui.py:140-162]()

Sources: [GPT_SoVITS/inference_webui.py:770-890](), [GPT_SoVITS/inference_webui.py:237-240](), [process_ckpt.py:100-127]()

---

## Next Steps

After successfully generating your first TTS output:

1. **Experiment with Parameters:** Try different `top_k`, `temperature`, and `speed_factor` values to understand their effects

2. **Test Multiple Languages:** If multilingual, try different language combinations and the auto-detection mode

3. **Prepare Custom Training Data:** To train models for specific voices, see [Data Preparation](#5) for preparing training datasets

4. **Fine-tune Models:** Follow the [Training Pipeline](#2.3) to train custom GPT and SoVITS models with your own voice data

5. **Integrate via API:** For production use, see [REST API](#3.3) for programmatic access with JSON requests

6. **Optimize for Production:** Export models to ONNX format using [Model Export and ONNX](#7.2) for faster inference

7. **Batch Processing:** Process multiple texts efficiently using [Batch Processing](#7.3)

**Additional Resources:**
- Detailed user guide: [简体中文](https://www.yuque.com/baicaigongchang1145haoyuangong/ib3g1e) | [English](https://rentry.co/GPT-SoVITS-guide#/)
- Model version comparison: [Model Versions and Evolution](#1.2)
- Advanced inference configuration: [Inference WebUI](#3.2)

Sources: [README.md:238-291](), [README.md:369-388]()

---

## File References Summary

Key files involved in quick start inference:

| File | Purpose |
|------|---------|
| [GPT_SoVITS/inference_webui.py:1-1207]() | Main inference interface with integrated model loading |
| [GPT_SoVITS/inference_webui_fast.py:1-523]() | Optimized inference interface using TTS pipeline |
| [config.py]() | Configuration management, model path detection |
| [process_ckpt.py:100-139]() | Model version detection and loading utilities |
| [GPT_SoVITS/module/models.py]() | SynthesizerTrn, SynthesizerTrnV3, Generator (vocoder) |
| [AR/models/t2s_lightning_module.py]() | Text2SemanticLightningModule (GPT model) |
| [feature_extractor/cnhubert.py]() | CNHubert SSL feature extraction |
| [text/cleaner.py]() | Text normalization and G2P conversion |
| [TTS_infer_pack/TTS.py]() | Unified TTS inference pipeline (fast version) |

Sources: All files listed above

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [README.md](README.md)
- [api.py](api.py)
- [api_v2.py](api_v2.py)
- [config.py](config.py)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the GPT-SoVITS system, focusing on how major components interact and the layered design of the codebase. It covers the interface layer, model layer, orchestration layer, and configuration systems that enable training and inference workflows.

For detailed information about specific subsystems:
- Core model architectures (SynthesizerTrn, Text2SemanticLightningModule) → See [Core Model Architectures](#2.1)
- Text processing pipeline → See [Text Processing Pipeline](#2.2)
- Training workflows → See [Training Pipeline](#2.3)
- Inference workflows → See [Inference Pipeline](#2.4)

---

## Architectural Overview

GPT-SoVITS follows a layered architecture with clear separation between interface, orchestration, model, and configuration concerns. The system supports multiple model versions (v1/v2/v3/v4/v2Pro/v2ProPlus) with version-specific code paths managed through configuration and dynamic loading.

```mermaid
graph TB
    subgraph "Interface Layer"
        WebUI["webui.py<br/>Main WebUI<br/>Port 9874"]
        API["api.py / api_v2.py<br/>REST API<br/>Port 9880"]
        InferWebUI["inference_webui.py<br/>Inference WebUI<br/>Port 9872"]
        CLI["CLI Tools<br/>Batch Processing"]
    end
    
    subgraph "Orchestration Layer"
        ProcessMgr["Process Manager<br/>webui.py<br/>spawn/kill processes"]
        TTSClass["TTS Class<br/>TTS_infer_pack/TTS.py<br/>end-to-end pipeline"]
        ConfigMgr["TTS_Config<br/>model loading<br/>device management"]
    end
    
    subgraph "Model Layer"
        GPT["Text2SemanticLightningModule<br/>AR/models/t2s_lightning_module.py<br/>text → semantic tokens"]
        SoVITS["SynthesizerTrn<br/>SynthesizerTrnV3<br/>module/models.py<br/>semantic → audio"]
        Vocoder["BigVGAN / HiFiGAN<br/>Generator<br/>mel → waveform"]
    end
    
    subgraph "Feature Processing Layer"
        BERT["AutoModelForMaskedLM<br/>chinese-roberta<br/>text features"]
        CNHubert["CNHubert<br/>feature_extractor/cnhubert.py<br/>SSL features"]
        TextProc["TextPreprocessor<br/>TTS_infer_pack/TextPreprocessor.py<br/>G2P + normalization"]
    end
    
    subgraph "Configuration Layer"
        Config["config.py<br/>hardware detection<br/>device selection"]
        VersionDetect["process_ckpt.py<br/>get_sovits_version_from_path_fast<br/>version detection"]
        PretrainedPaths["pretrained_sovits_name<br/>pretrained_gpt_name<br/>model path mappings"]
    end
    
    WebUI --> ProcessMgr
    API --> TTSClass
    InferWebUI --> TTSClass
    CLI --> TTSClass
    
    ProcessMgr --> Config
    TTSClass --> ConfigMgr
    ConfigMgr --> VersionDetect
    ConfigMgr --> PretrainedPaths
    
    TTSClass --> GPT
    TTSClass --> SoVITS
    TTSClass --> Vocoder
    TTSClass --> BERT
    TTSClass --> CNHubert
    TTSClass --> TextProc
    
    Config --> GPT
    Config --> SoVITS
```

**Key Architectural Principles:**

1. **Version Polymorphism**: Models are loaded dynamically based on checkpoint metadata, with different execution paths for v1/v2 (direct decode) vs v3/v4 (CFM + vocoder)
2. **Process Isolation**: WebUI spawns separate processes for training, preprocessing, and inference to prevent resource conflicts
3. **Hardware Abstraction**: `config.py` detects GPU capabilities (compute capability, memory) and selects appropriate device/precision
4. **Modular Pipeline**: TTS inference is broken into discrete stages (text processing, semantic generation, acoustic synthesis) that can be reused

Sources: [webui.py:1-300](), [GPT_SoVITS/TTS_infer_pack/TTS.py:421-475](), [config.py:1-219](), [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-50]()

---

## Component Layers

### Interface Layer

The interface layer provides multiple entry points for users and programs to access GPT-SoVITS functionality.

```mermaid
graph LR
    subgraph "User Interfaces"
        WebUI["webui.py"]
        API["api.py"]
        APIv2["api_v2.py"]
        InferWebUI["inference_webui.py<br/>inference_webui_fast.py"]
    end
    
    subgraph "Core Services"
        UVR5["UVR5 WebUI<br/>tools/uvr5/webui.py<br/>Port 9873"]
        Subfix["Audio Annotation<br/>tools/subfix_webui.py<br/>Port 9871"]
        ASR["ASR Services<br/>FunASR / FasterWhisper"]
        Slice["Audio Slicer<br/>tools/slice_audio.py"]
    end
    
    subgraph "Process Spawning"
        PLabel["p_label<br/>subprocess.Popen"]
        PUVR5["p_uvr5<br/>subprocess.Popen"]
        PASR["p_asr<br/>subprocess.Popen"]
        PTTSInfer["p_tts_inference<br/>subprocess.Popen"]
        PTrainGPT["p_train_GPT<br/>subprocess.Popen"]
        PTrainSoVITS["p_train_SoVITS<br/>subprocess.Popen"]
    end
    
    WebUI -->|"change_label()"| PLabel
    WebUI -->|"change_uvr5()"| PUVR5
    WebUI -->|"open_asr()"| PASR
    WebUI -->|"change_tts_inference()"| PTTSInfer
    WebUI -->|"open1Bb()"| PTrainGPT
    WebUI -->|"open1Ba()"| PTrainSoVITS
    
    PLabel -.spawns.-> Subfix
    PUVR5 -.spawns.-> UVR5
    PASR -.spawns.-> ASR
    PTTSInfer -.spawns.-> InferWebUI
```

**Component Descriptions:**

| Component | File | Purpose | Port |
|-----------|------|---------|------|
| Main WebUI | [webui.py:1-300]() | Training + inference + tools orchestration | 9874 |
| REST API v1 | [api.py:1-200]() | Programmatic TTS inference | 9880 |
| REST API v2 | [api_v2.py:1-200]() | Enhanced API with streaming support | 9880 |
| Inference WebUI | [inference_webui.py]() | Lightweight TTS-only interface | 9872 |
| UVR5 WebUI | [tools/uvr5/webui.py]() | Vocal separation interface | 9873 |
| Subfix WebUI | [tools/subfix_webui.py]() | Audio annotation/correction | 9871 |

**Process Management Pattern:**

The main WebUI uses a global process registry to track spawned subprocesses:

```python
# Global process handles in webui.py
p_label = None      # Audio annotation process
p_uvr5 = None       # UVR5 separation process
p_asr = None        # ASR transcription process
p_tts_inference = None  # TTS inference WebUI
p_train_GPT = None  # GPT training process
p_train_SoVITS = None   # SoVITS training process
```

Each process is spawned using `subprocess.Popen` with shell=True and can be terminated using `kill_process()` which sends SIGTERM signals to the process tree.

Sources: [webui.py:204-295](), [webui.py:301-326](), [webui.py:331-363](), [api.py:1-142](), [api_v2.py:1-50]()

---

### Orchestration Layer

The orchestration layer manages model lifecycle, coordinates multi-stage pipelines, and handles version-specific routing.

#### TTS Class Architecture

```mermaid
graph TB
    subgraph "TTS Class Initialization"
        TTSInit["TTS.__init__<br/>TTS_infer_pack/TTS.py"]
        ConfigLoad["TTS_Config<br/>load configs<br/>detect version"]
        ModelInit["_init_models<br/>load all models"]
    end
    
    subgraph "Model Loading"
        InitT2S["init_t2s_weights<br/>Text2SemanticLightningModule"]
        InitVITS["init_vits_weights<br/>SynthesizerTrn/V3"]
        InitBERT["init_bert_weights<br/>AutoModelForMaskedLM"]
        InitCNH["init_cnhuhbert_weights<br/>CNHubert"]
        InitVocoder["init_vocoder<br/>BigVGAN/HiFiGAN<br/>v3/v4 only"]
    end
    
    subgraph "Version Detection"
        GetVersion["get_sovits_version_from_path_fast<br/>process_ckpt.py<br/>detect from checkpoint"]
        LoadSovits["load_sovits_new<br/>process_ckpt.py<br/>load weights safely"]
    end
    
    subgraph "Inference Pipeline"
        GetTTS["get_tts_wav<br/>main inference entry"]
        TextPrep["_prepare_text<br/>TextPreprocessor"]
        RefPrep["_prepare_reference<br/>CNHubert + VQ"]
        GPTInfer["_t2s_infer<br/>semantic generation"]
        VITSInfer["_vits_infer<br/>audio synthesis"]
    end
    
    TTSInit --> ConfigLoad
    ConfigLoad --> ModelInit
    ModelInit --> InitT2S
    ModelInit --> InitVITS
    ModelInit --> InitBERT
    ModelInit --> InitCNH
    
    InitVITS --> GetVersion
    GetVersion --> LoadSovits
    LoadSovits -->|"v3 or v4"| InitVocoder
    
    GetTTS --> TextPrep
    GetTTS --> RefPrep
    TextPrep --> GPTInfer
    RefPrep --> GPTInfer
    GPTInfer --> VITSInfer
```

**TTS_Config Class:**

Manages configuration and model paths for different versions:

```python
# Default configurations per version
default_configs = {
    "v1": {
        "t2s_weights_path": "GPT_SoVITS/pretrained_models/s1bert25hz-2kh-...",
        "vits_weights_path": "GPT_SoVITS/pretrained_models/s2G488k.pth",
        ...
    },
    "v2": { ... },
    "v3": { ... },
    "v4": { ... },
    "v2Pro": { ... },
    "v2ProPlus": { ... }
}
```

The `TTS_Config` class:
- Validates paths and falls back to defaults if missing
- Detects CUDA availability and sets device
- Determines whether half-precision is supported
- Maintains version-specific parameters (sampling_rate, hop_length, etc.)

**Model Loading Strategy:**

1. **Version Detection**: [process_ckpt.py]() analyzes checkpoint headers/hashes to determine version
2. **Dynamic Instantiation**: Creates `SynthesizerTrn` for v1/v2 or `SynthesizerTrnV3` for v3/v4
3. **Conditional Vocoder**: Only v3/v4 load external vocoders (BigVGAN/HiFiGAN)
4. **LoRA Support**: v3/v4 detect LoRA checkpoints and apply PEFT wrappers

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:217-419](), [GPT_SoVITS/TTS_infer_pack/TTS.py:421-475](), [GPT_SoVITS/TTS_infer_pack/TTS.py:476-680](), [process_ckpt.py:1-200]()

---

### Model Layer

The model layer implements the core neural networks for text-to-speech synthesis.

#### Model Architecture by Version

```mermaid
graph TB
    subgraph "GPT Model - Text2Semantic"
        T2S["Text2SemanticLightningModule<br/>AR/models/t2s_lightning_module.py"]
        T2SModel["Text2SemanticDecoder<br/>AR/models/t2s_model.py"]
        Transformer["T2STransformer<br/>custom transformer blocks"]
        Embeddings["TokenEmbedding<br/>SinePositionalEmbedding"]
    end
    
    subgraph "SoVITS Models"
        V1V2["SynthesizerTrn<br/>module/models.py<br/>v1/v2/v2Pro"]
        V3V4["SynthesizerTrnV3<br/>module/models.py<br/>v3/v4"]
        
        subgraph "v1/v2 Architecture"
            EncP["TextEncoder enc_p"]
            EncQ["PosteriorEncoder enc_q"]
            Flow["ResidualCouplingBlock flow"]
            DecV1["Generator dec<br/>direct waveform"]
        end
        
        subgraph "v3/v4 Architecture"
            EncPV3["TextEncoder enc_p"]
            CFM["CFM cfm<br/>Conditional Flow Matching"]
            DecV3["Decoder dec<br/>mel-spectrogram"]
        end
    end
    
    subgraph "Vocoders - v3/v4 Only"
        BigVGAN["BigVGAN<br/>BigVGAN/bigvgan.py<br/>24kHz → waveform"]
        HiFiGAN["Generator<br/>module/models.py<br/>32kHz → waveform"]
    end
    
    T2S --> T2SModel
    T2SModel --> Transformer
    T2SModel --> Embeddings
    
    V1V2 --> EncP
    V1V2 --> EncQ
    V1V2 --> Flow
    V1V2 --> DecV1
    
    V3V4 --> EncPV3
    V3V4 --> CFM
    V3V4 --> DecV3
    
    DecV3 -->|"v3"| BigVGAN
    DecV3 -->|"v4"| HiFiGAN
```

**Version-Specific Routing:**

The `TTS` class uses conditional logic to route inference based on model version:

```python
# Version detection from checkpoint
version, model_version, if_lora_v3 = get_sovits_version_from_path_fast(weights_path)

# Model instantiation
if model_version not in {"v3", "v4"}:
    vits_model = SynthesizerTrn(...)  # v1/v2/v2Pro
    self.configs.use_vocoder = False
else:
    vits_model = SynthesizerTrnV3(...)  # v3/v4
    self.configs.use_vocoder = True
    self.init_vocoder(model_version)
```

**Key Model Components:**

| Component | File | Purpose | Versions |
|-----------|------|---------|----------|
| Text2SemanticLightningModule | [AR/models/t2s_lightning_module.py]() | GPT-based semantic token prediction | All |
| SynthesizerTrn | [module/models.py]() | Direct waveform synthesis | v1/v2/v2Pro |
| SynthesizerTrnV3 | [module/models.py]() | Mel-spectrogram generation | v3/v4 |
| BigVGAN | [BigVGAN/bigvgan.py]() | Neural vocoder (24kHz) | v3 |
| Generator (HiFiGAN) | [module/models.py]() | Neural vocoder (32kHz) | v4 |

**Speaker Verification (v2Pro/v2ProPlus):**

v2Pro variants include speaker verification embeddings for enhanced similarity:
- Uses `eres2netv2` model from [sv/sv.py]()
- Extracts 20480-dim speaker vectors
- Concatenated with acoustic features during synthesis
- Requires `5.1-sv/*.pt` features during training

Sources: [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-100](), [GPT_SoVITS/AR/models/t2s_model.py:1-100](), [module/models.py:1-200](), [GPT_SoVITS/TTS_infer_pack/TTS.py:493-680]()

---

### Feature Processing Layer

The feature processing layer extracts multi-modal representations from text and audio.

```mermaid
graph LR
    subgraph "Text Processing"
        RawText["Input Text"]
        LangSeg["LangSegmenter<br/>text/LangSegmenter.py<br/>detect language"]
        TextNorm["text_normalize<br/>normalize numbers/dates"]
        G2P["G2P Conversion<br/>text-to-phoneme"]
        BERTEmbed["BERT Embeddings<br/>chinese-roberta<br/>1024-dim"]
    end
    
    subgraph "Audio Processing"
        RawAudio["Reference Audio"]
        Resample["resample<br/>to 16kHz"]
        CNHubertEx["CNHubert.forward<br/>feature_extractor/cnhubert.py<br/>768-dim SSL"]
        VQEncode["vq_model.extract_latent<br/>semantic codes"]
        STFTEx["spectrogram_torch<br/>reference mel-spec"]
    end
    
    subgraph "Speaker Verification - v2Pro Only"
        SVExtract["SV.get_speaker_embedding<br/>sv/sv.py<br/>20480-dim"]
    end
    
    RawText --> LangSeg
    LangSeg --> TextNorm
    TextNorm --> G2P
    G2P --> BERTEmbed
    
    RawAudio --> Resample
    Resample --> CNHubertEx
    CNHubertEx --> VQEncode
    Resample --> STFTEx
    Resample --> SVExtract
```

**TextPreprocessor Class:**

Coordinates multi-language text processing:

```python
class TextPreprocessor:
    def __init__(self, bert_model, tokenizer, device):
        self.bert_model = bert_model
        self.tokenizer = tokenizer
        self.device = device
        
    def preprocess(self, text, lang, version):
        # 1. Language segmentation
        segments = self.segment_by_language(text, lang)
        
        # 2. Text normalization
        normalized = self.normalize_text(segments)
        
        # 3. G2P conversion
        phones = self.text_to_phonemes(normalized)
        
        # 4. BERT feature extraction (Chinese only)
        bert_features = self.extract_bert_features(phones)
        
        return phones, bert_features
```

**CNHubert Feature Extraction:**

Self-supervised learning features from audio:

```python
# In TTS class
def get_prompt_semantic(self, ref_audio_path):
    # Load and resample to 16kHz
    audio16k = self.load_audio(ref_audio_path, 16000)
    
    # Extract SSL features
    ssl_content = self.cnhuhbert_model(audio16k.unsqueeze(0))  # [1, T, 768]
    
    # Quantize to discrete codes
    codes = self.vq_model.extract_latent(ssl_content)  # [1, T]
    
    return codes
```

**G2P Support by Language:**

| Language | Library | File |
|----------|---------|------|
| Chinese | g2pW (polyphone) | [GPT_SoVITS/text/G2PWModel/]() |
| English | g2p_en | [GPT_SoVITS/text/english.py]() |
| Japanese | pyopenjtalk | [GPT_SoVITS/text/japanese.py]() |
| Korean | g2pk2 | [GPT_SoVITS/text/korean.py]() |
| Cantonese | ToJyutping | [GPT_SoVITS/text/cantonese.py]() |

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:1-200](), [feature_extractor/cnhubert.py:1-100](), [GPT_SoVITS/TTS_infer_pack/TTS.py:776-850](), [text/LangSegmenter.py:1-100]()

---

### Configuration Layer

The configuration layer handles hardware detection, model path management, and version-specific settings.

#### Hardware Abstraction

```mermaid
graph TB
    subgraph "Hardware Detection"
        GPUCount["torch.cuda.device_count<br/>enumerate GPUs"]
        GetCap["torch.cuda.get_device_capability<br/>compute capability"]
        GetMem["torch.cuda.get_device_properties<br/>total memory"]
        GetName["torch.cuda.get_device_name<br/>device name"]
    end
    
    subgraph "Device Configuration"
        DeviceCheck["get_device_dtype_sm<br/>config.py:149-168"]
        Is16Series["Detect GTX 16xx<br/>FP32 only"]
        InferDevice["infer_device<br/>best device selection"]
        IsHalf["is_half<br/>FP16 capability"]
    end
    
    subgraph "Global State"
        GPUInfos["GPU_INFOS: list[str]<br/>display strings"]
        GPUIndex["GPU_INDEX: set[int]<br/>valid device indices"]
        Memset["memset: set[float]<br/>available memory"]
        ISGpu["IS_GPU: bool<br/>CUDA available"]
    end
    
    GPUCount --> DeviceCheck
    GetCap --> DeviceCheck
    GetMem --> DeviceCheck
    GetName --> DeviceCheck
    
    DeviceCheck --> Is16Series
    DeviceCheck --> InferDevice
    DeviceCheck --> IsHalf
    
    DeviceCheck --> GPUInfos
    DeviceCheck --> GPUIndex
    DeviceCheck --> Memset
    DeviceCheck --> ISGpu
```

**Hardware Detection Logic:**

The `get_device_dtype_sm` function determines optimal device and precision:

```python
def get_device_dtype_sm(idx: int) -> tuple[torch.device, torch.dtype, float, float]:
    cpu = torch.device("cpu")
    cuda = torch.device(f"cuda:{idx}")
    
    if not torch.cuda.is_available():
        return cpu, torch.float32, 0.0, 0.0
    
    # Get device properties
    capability = torch.cuda.get_device_capability(idx)
    name = torch.cuda.get_device_name(idx)
    mem_gb = torch.cuda.get_device_properties(idx).total_memory / (1024**3)
    
    major, minor = capability
    sm_version = major + minor / 10.0
    
    # GTX 16xx series: no tensor cores, FP32 only
    is_16_series = bool(re.search(r"16\d{2}", name)) and sm_version == 7.5
    
    # Insufficient memory or old GPU
    if mem_gb < 4 or sm_version < 5.3:
        return cpu, torch.float32, 0.0, 0.0
    
    # GTX 16xx or compute capability 6.1: FP32 only
    if sm_version == 6.1 or is_16_series:
        return cuda, torch.float32, sm_version, mem_gb
    
    # Modern GPU: FP16 supported
    if sm_version > 6.1:
        return cuda, torch.float16, sm_version, mem_gb
    
    return cpu, torch.float32, 0.0, 0.0
```

**Model Path Management:**

Configuration maps version strings to pretrained model paths:

| Version | GPT Model Path | SoVITS Model Path |
|---------|----------------|-------------------|
| v1 | `s1bert25hz-2kh-longer-...ckpt` | `s2G488k.pth` |
| v2 | `s1bert25hz-5kh-longer-...ckpt` | `gsv-v2final.../s2G2333k.pth` |
| v3 | `s1v3.ckpt` | `s2Gv3.pth` |
| v4 | `s1v3.ckpt` | `gsv-v4.../s2Gv4.pth` |
| v2Pro | `s1v3.ckpt` | `v2Pro/s2Gv2Pro.pth` |
| v2ProPlus | `s1v3.ckpt` | `v2Pro/s2Gv2ProPlus.pth` |

User-trained weights are organized in version-specific directories:
- `SoVITS_weights/` (v1), `SoVITS_weights_v2/` (v2), etc.
- `GPT_weights/` (v1), `GPT_weights_v2/` (v2), etc.

**Dynamic Batch Size Calculation:**

WebUI calculates default batch sizes based on GPU memory:

```python
def set_default():
    if is_gpu_ok:
        minmem = min(mem)  # Minimum memory across GPUs
        default_batch_size = int(minmem // 2 if version not in {"v3", "v4"} else minmem // 8)
        default_batch_size_s1 = int(minmem // 2)
    else:
        # CPU: use system RAM / 4
        default_batch_size = int(psutil.virtual_memory().total / 1024 / 1024 / 1024 / 4)
```

v3/v4 use smaller batch sizes (memory // 8) due to higher memory requirements from CFM architecture.

Sources: [config.py:1-219](), [config.py:148-196](), [webui.py:104-139](), [GPT_SoVITS/configs/tts_infer.yaml:1-57]()

---

## Model Version Architecture

GPT-SoVITS supports six distinct model versions with different architectural characteristics and hardware requirements.

### Version Comparison

| Version | Sample Rate | Architecture | Vocoder | VRAM (Training) | VRAM (Inference) | Key Feature |
|---------|-------------|--------------|---------|-----------------|------------------|-------------|
| v1 | 32kHz | SynthesizerTrn | None (direct) | ~10GB | ~4GB | Original baseline |
| v2 | 32kHz | SynthesizerTrn | None (direct) | ~10GB | ~4GB | 2k→5k hours pretrain |
| v3 | 24kHz | SynthesizerTrnV3 + CFM | BigVGAN | ~8GB (LoRA) / ~14GB | ~6GB | Flow matching + LoRA |
| v4 | 48kHz | SynthesizerTrnV3 + CFM | HiFiGAN | ~8GB (LoRA) / ~14GB | ~6GB | Fixes v3 artifacts |
| v2Pro | 32kHz | SynthesizerTrn + SV | None (direct) | ~12GB | ~5GB | Speaker verification |
| v2ProPlus | 32kHz | SynthesizerTrn + SV | None (direct) | ~12GB | ~5GB | Enhanced SV |

### Version Detection and Loading

```mermaid
graph TB
    subgraph "Version Detection Flow"
        LoadCkpt["load_sovits_new<br/>process_ckpt.py"]
        CheckHeader["Check checkpoint header<br/>LoRA indicators"]
        CheckHash["Check file hash<br/>known pretrained models"]
        CheckSize["Check file size<br/>size heuristics"]
        CheckWeight["Check weight shapes<br/>enc_p.text_embedding"]
    end
    
    subgraph "Version Assignment"
        DetectV1["322 classes → v1"]
        DetectV2["512 classes → v2"]
        DetectV3["Has LoRA / CFM → v3"]
        DetectV4["HiFiGAN vocoder → v4"]
        DetectPro["Has SV path → v2Pro"]
    end
    
    subgraph "Model Instantiation"
        CreateV1V2["SynthesizerTrn<br/>use_vocoder=False"]
        CreateV3V4["SynthesizerTrnV3<br/>use_vocoder=True"]
        LoadVocoder["Load BigVGAN/HiFiGAN"]
    end
    
    LoadCkpt --> CheckHeader
    CheckHeader --> CheckHash
    CheckHash --> CheckSize
    CheckSize --> CheckWeight
    
    CheckWeight --> DetectV1
    CheckWeight --> DetectV2
    CheckHeader --> DetectV3
    CheckHeader --> DetectV4
    CheckHash --> DetectPro
    
    DetectV1 --> CreateV1V2
    DetectV2 --> CreateV1V2
    DetectPro --> CreateV1V2
    
    DetectV3 --> CreateV3V4
    DetectV4 --> CreateV3V4
    CreateV3V4 --> LoadVocoder
```

**Version-Specific Code Paths:**

```python
# In TTS.init_vits_weights
version, model_version, if_lora_v3 = get_sovits_version_from_path_fast(weights_path)

if model_version not in {"v3", "v4"}:
    # v1/v2/v2Pro: Direct waveform generation
    vits_model = SynthesizerTrn(
        filter_length // 2 + 1,
        segment_size // hop_length,
        n_speakers=n_speakers,
        **kwargs
    )
    self.configs.use_vocoder = False
    
else:
    # v3/v4: Mel-spectrogram + external vocoder
    kwargs["version"] = model_version
    vits_model = SynthesizerTrnV3(
        filter_length // 2 + 1,
        segment_size // hop_length,
        n_speakers=n_speakers,
        **kwargs
    )
    self.configs.use_vocoder = True
    self.init_vocoder(model_version)
    
    # Remove encoder_q for inference-only checkpoints
    if "pretrained" not in weights_path and hasattr(vits_model, "enc_q"):
        del vits_model.enc_q
```

**LoRA Support (v3/v4):**

LoRA checkpoints contain only low-rank adapter weights, requiring base model for initialization:

```python
if if_lora_v3 == True:
    # Load base model
    path_sovits = pretrained_sovits_name[model_version]
    if not os.path.exists(path_sovits):
        raise FileExistsError(f"Base model {path_sovits} missing for LoRA")
    
    # Load base weights first
    dict_s2_base = torch.load(path_sovits)
    vq_model.load_state_dict(dict_s2_base["weight"], strict=False)
    
    # Apply LoRA adapters
    peft_config = LoraConfig(...)
    vq_model = get_peft_model(vq_model, peft_config)
    vq_model.load_state_dict(dict_s2["weight"], strict=False)
```

Sources: [process_ckpt.py:1-200](), [GPT_SoVITS/TTS_infer_pack/TTS.py:493-680](), [api.py:378-460](), [config.py:12-28]()

---

## Data Flow Patterns

### Inference Data Flow

```mermaid
graph TB
    subgraph "Input Stage"
        InputText["Input Text<br/>任意长度"]
        RefAudio["Reference Audio<br/>3-10 seconds"]
        RefText["Reference Text<br/>Optional"]
    end
    
    subgraph "Text Preparation"
        LangSeg["Language Segmentation<br/>LangSegmenter.cut"]
        TextNorm["Text Normalization<br/>text_normalize"]
        G2PConv["G2P Conversion<br/>text_to_sequence"]
        BERTEx["BERT Extraction<br/>get_bert_feature"]
    end
    
    subgraph "Reference Preparation"
        LoadAudio["Load Audio<br/>resample to 16kHz"]
        CNHubertEx["CNHubert<br/>extract SSL features"]
        VQExtract["VQ Encoding<br/>extract_latent"]
        SpecGen["Spectrogram<br/>spectrogram_torch"]
    end
    
    subgraph "GPT Semantic Generation"
        ConcatInputs["Concatenate<br/>phones + BERT + prompt_semantic"]
        GPTForward["t2s_model.infer<br/>autoregressive sampling"]
        SampleLogits["top_k / top_p / temperature<br/>repetition_penalty"]
        GenCodes["pred_semantic<br/>[batch, seq_len]"]
    end
    
    subgraph "SoVITS Audio Synthesis"
        CheckVer{Version?}
        V1V2Decode["SynthesizerTrn.infer<br/>direct waveform"]
        V3V4CFM["SynthesizerTrnV3.infer<br/>mel generation"]
        V3Vocoder["BigVGAN<br/>mel → 24kHz audio"]
        V4Vocoder["HiFiGAN<br/>mel → 48kHz audio"]
    end
    
    subgraph "Post-processing"
        SpeedAdj["Speed Adjustment<br/>ffmpeg atempo"]
        Concat["Concatenate Segments<br/>add silence"]
        SuperRes["Super-resolution<br/>24kHz → 48kHz<br/>v3 optional"]
    end
    
    InputText --> LangSeg
    LangSeg --> TextNorm
    TextNorm --> G2PConv
    G2PConv --> BERTEx
    
    RefAudio --> LoadAudio
    LoadAudio --> CNHubertEx
    CNHubertEx --> VQExtract
    LoadAudio --> SpecGen
    
    BERTEx --> ConcatInputs
    VQExtract --> ConcatInputs
    ConcatInputs --> GPTForward
    GPTForward --> SampleLogits
    SampleLogits --> GenCodes
    
    GenCodes --> CheckVer
    SpecGen --> CheckVer
    
    CheckVer -->|"v1/v2"| V1V2Decode
    CheckVer -->|"v3"| V3V4CFM
    CheckVer -->|"v4"| V3V4CFM
    
    V3V4CFM -->|"v3"| V3Vocoder
    V3V4CFM -->|"v4"| V4Vocoder
    
    V1V2Decode --> SpeedAdj
    V3Vocoder --> SpeedAdj
    V4Vocoder --> SpeedAdj
    
    SpeedAdj --> SuperRes
    SuperRes --> Concat
```

**Key Pipeline Methods:**

```python
class TTS:
    def get_tts_wav(self, text, text_lang, ref_audio_path, prompt_text, prompt_lang, ...):
        # 1. Text preparation
        phones, bert_features, norm_text = self._prepare_text(text, text_lang)
        
        # 2. Reference audio preparation
        prompt_semantic, refer_spec = self._prepare_reference(
            ref_audio_path, prompt_text, prompt_lang
        )
        
        # 3. GPT inference
        pred_semantic = self._t2s_infer(
            phones, bert_features, prompt_semantic,
            top_k, top_p, temperature, ...
        )
        
        # 4. SoVITS inference
        audio = self._vits_infer(
            pred_semantic, refer_spec, ...
        )
        
        # 5. Post-processing
        if speed_factor != 1.0:
            audio = speed_change(audio, speed_factor, self.configs.sampling_rate)
        
        return audio, self.configs.sampling_rate
```

**Streaming Modes:**

The system supports four streaming modes for low-latency inference:

| Mode | Description | Latency | Quality |
|------|-------------|---------|---------|
| 0 / False | Complete generation before output | Highest | Best |
| 1 / True | Stream per sentence segment | High | Best |
| 2 | Stream per semantic chunk | Medium | Good |
| 3 | Stream per token | Lowest | Good |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:822-1100](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1102-1400](), [GPT_SoVITS/AR/models/t2s_model.py:250-500]()

---

### Training Data Flow

```mermaid
graph TB
    subgraph "Input Data"
        RawAudio["Raw Audio<br/>inp_wav_dir/"]
        InpText["Input List<br/>inp_text.list<br/>wav|speaker|lang|text"]
    end
    
    subgraph "Stage 1A - Text Processing"
        GetText["1-get-text.py<br/>parallel processing"]
        BERTExtract["Extract BERT features<br/>chinese-roberta"]
        GenPhonemes["Generate phonemes<br/>G2P conversion"]
        Output2["2-name2text.txt"]
        Output3["3-bert/*.pt"]
    end
    
    subgraph "Stage 1B - Audio Processing"
        GetHubert["2-get-hubert-wav32k.py<br/>parallel processing"]
        ResampleAudio["Resample to 32kHz"]
        CNHubertExtract["CNHubert extraction"]
        SVExtract["SV extraction<br/>v2Pro only"]
        Output4["4-cnhubert/*.pt"]
        Output5["5-wav32k/*.wav"]
        Output51["5.1-sv/*.pt"]
    end
    
    subgraph "Stage 1C - Semantic Extraction"
        GetSemantic["3-get-semantic.py<br/>parallel processing"]
        LoadS2G["Load pretrained s2G"]
        VQEncode["VQ encode<br/>extract_latent"]
        Output6["6-name2semantic.tsv"]
    end
    
    subgraph "Stage 2 - GPT Training"
        S1Config["s1longer.yaml<br/>s1longer-v2.yaml"]
        S1Train["s1_train.py<br/>Text2SemanticLightningModule"]
        GPTOut["GPT_weights_v*/<br/>exp-e{epoch}.ckpt"]
    end
    
    subgraph "Stage 3 - SoVITS Training"
        S2Config["s2.json<br/>s2v2Pro.json"]
        S2Train["s2_train.py<br/>s2_train_v3_lora.py"]
        SoVITSOut["SoVITS_weights_v*/<br/>exp_e{epoch}_s{step}.pth"]
    end
    
    RawAudio --> GetHubert
    InpText --> GetText
    
    GetText --> BERTExtract
    GetText --> GenPhonemes
    BERTExtract --> Output3
    GenPhonemes --> Output2
    
    GetHubert --> ResampleAudio
    GetHubert --> CNHubertExtract
    GetHubert --> SVExtract
    ResampleAudio --> Output5
    CNHubertExtract --> Output4
    SVExtract --> Output51
    
    Output4 --> GetSemantic
    GetSemantic --> LoadS2G
    LoadS2G --> VQEncode
    VQEncode --> Output6
    
    Output2 --> S1Train
    Output6 --> S1Train
    S1Config --> S1Train
    S1Train --> GPTOut
    
    Output3 --> S2Train
    Output5 --> S2Train
    Output51 --> S2Train
    S2Config --> S2Train
    S2Train --> SoVITSOut
```

**Parallel Processing Strategy:**

Feature extraction scripts support parallel processing across multiple GPUs:

```python
# In webui.py open1a function
gpu_names = gpu_numbers.split("-")  # e.g., "0-1-2"
all_parts = len(gpu_names)

for i_part in range(all_parts):
    config = {
        "i_part": str(i_part),
        "all_parts": str(all_parts),
        "_CUDA_VISIBLE_DEVICES": str(fix_gpu_number(gpu_names[i_part])),
        ...
    }
    os.environ.update(config)
    cmd = f'"{python_exec}" -s GPT_SoVITS/prepare_datasets/1-get-text.py'
    p = Popen(cmd, shell=True)
    ps1a.append(p)

# Wait for all processes
for p in ps1a:
    p.wait()

# Merge outputs
for i_part in range(all_parts):
    txt_path = f"{opt_dir}/2-name2text-{i_part}.txt"
    with open(txt_path, "r") as f:
        opt += f.read().strip("\n").split("\n")
    os.remove(txt_path)
```

**Dataset File Structure:**

Training expects data organized in `logs/exp_name/`:

```
logs/exp_name/
├── 2-name2text.txt          # Phoneme sequences
├── 3-bert/                  # BERT features per audio
│   ├── audio1.pt
│   └── audio2.pt
├── 4-cnhubert/              # SSL features per audio
│   ├── audio1.pt
│   └── audio2.pt
├── 5-wav32k/                # Resampled audio
│   ├── audio1.wav
│   └── audio2.wav
├── 5.1-sv/                  # Speaker vectors (v2Pro only)
│   ├── audio1.pt
│   └── audio2.pt
└── 6-name2semantic.tsv      # Semantic token IDs
```

Sources: [webui.py:780-862](), [webui.py:870-937](), [webui.py:960-1039](), [GPT_SoVITS/prepare_datasets/1-get-text.py](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py]()

---

## Hardware Abstraction and Deployment

### Multi-Device Support

The system abstracts hardware differences through the configuration layer, supporting:

**Device Types:**
- NVIDIA GPUs (CUDA 12.6, 12.8)
- AMD GPUs (ROCm 6.2)
- Apple Silicon (MPS)
- CPU fallback

**Precision Modes:**
- FP16 (half precision): 2x faster, 50% memory, requires tensor cores
- FP32 (full precision): Universal compatibility, better stability

**Device Selection Logic:**

```python
# In config.py
for i in range(max(GPU_COUNT, 1)):
    device, dtype, sm_version, mem_gb = get_device_dtype_sm(i)
    
    if device.type != "cpu":
        GPU_INFOS.append(f"{device.index}\t{torch.cuda.get_device_name(device.index)}")
        GPU_INDEX.add(device.index)

# Select best device (highest compute capability and memory)
infer_device = max(tmp, key=lambda x: (x[2], x[3]))[0]

# Global half-precision flag
is_half = any(dtype == torch.float16 for _, dtype, _, _ in tmp)
```

**Installation Variants:**

The `install.sh` script supports multiple deployment configurations:

```bash
# CUDA 12.6
bash install.sh --device CU126 --source HF --download-uvr5

# CUDA 12.8
bash install.sh --device CU128 --source ModelScope

# AMD ROCm
bash install.sh --device ROCM --source HF

# Apple Silicon / CPU
bash install.sh --device MPS --source HF-Mirror
```

**Docker Architecture:**

Four Docker service variants in `docker-compose.yaml`:

| Service | Base | Contents | Use Case |
|---------|------|----------|----------|
| GPT-SoVITS-CU126 | CUDA 12.6 | Full (ASR + UVR5) | Complete system |
| GPT-SoVITS-CU128 | CUDA 12.8 | Full (ASR + UVR5) | Latest CUDA |
| GPT-SoVITS-CU126-Lite | CUDA 12.6 | Base only | User downloads models |
| GPT-SoVITS-CU128-Lite | CUDA 12.8 | Base only | User downloads models |

Sources: [config.py:148-196](), [install.sh:1-200](), [docker-compose.yaml](), [Dockerfile]()

---

# Page: Core Model Architectures

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/module/data_utils.py](GPT_SoVITS/module/data_utils.py)
- [GPT_SoVITS/module/mel_processing.py](GPT_SoVITS/module/mel_processing.py)
- [GPT_SoVITS/module/models.py](GPT_SoVITS/module/models.py)
- [GPT_SoVITS/onnx_export.py](GPT_SoVITS/onnx_export.py)
- [api_v2.py](api_v2.py)

</details>



This page documents the neural network architectures that form the foundation of GPT-SoVITS, including the Text2Semantic models (GPT) and synthesizer models (SoVITS). For information about the complete training pipeline, see [Training Pipeline](#2.3). For details about inference orchestration, see [Inference Pipeline](#2.4).

## Architecture Overview

GPT-SoVITS employs a two-stage neural architecture consisting of autoregressive text-to-semantic conversion followed by semantic-to-audio synthesis. The system supports multiple model versions with different capabilities and architectural improvements.

### Core Model Components

```mermaid
graph TB
    subgraph "Text2Semantic Stage"
        T2S["Text2SemanticDecoder<br/>AR/models/t2s_model.py"]
        BERT["BERT Embeddings<br/>chinese-roberta-wwm-ext-large"]
        Phoneme["Phoneme Embeddings<br/>TokenEmbedding"]
    end
    
    subgraph "Synthesis Stage"
        SynthTrn["SynthesizerTrn<br/>module/models.py:796-1011"]
        TextEnc["TextEncoder<br/>module/models.py:154-251"]
        PostEnc["PosteriorEncoder<br/>module/models.py:298-337"]
        Generator["Generator<br/>module/models.py:407-479"]
        Flow["ResidualCouplingBlock<br/>module/models.py:253-295"]
    end
    
    subgraph "Version-Specific Components"
        CFM["CFM (v3/v4)<br/>module/models.py:1013-1165"]
        DiT["DiT Transformer<br/>f5_tts.model.DiT"]
        BigVGAN["BigVGAN Vocoder"]
        MRTE["MRTE Module<br/>module/mrte_model.py"]
    end
    
    subgraph "Feature Extraction"
        SSL["CNHubert<br/>feature_extractor/cnhubert.py"]
        VQ["ResidualVectorQuantizer<br/>module/quantize.py"]
        RefEnc["ReferenceEncoder<br/>module/models.py:616-673"]
    end
    
    T2S --> SynthTrn
    BERT --> T2S
    Phoneme --> T2S
    
    TextEnc --> SynthTrn
    PostEnc --> SynthTrn
    Generator --> SynthTrn
    Flow --> SynthTrn
    
    CFM --> SynthTrn
    DiT --> CFM
    
    SSL --> TextEnc
    VQ --> TextEnc
    RefEnc --> SynthTrn
    MRTE --> TextEnc
```

**Sources:** [GPT_SoVITS/module/models.py:796-1011](), [GPT_SoVITS/AR/models/t2s_model.py:260-582]()

## Text2Semantic Models

The Text2Semantic component converts phoneme sequences and BERT features into semantic tokens using a GPT-style autoregressive transformer.

### Text2SemanticDecoder Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        Phones["Phoneme IDs<br/>torch.LongTensor"]
        BertFeat["BERT Features<br/>1024-dim"]
        PromptSem["Prompt Semantic<br/>codes"]
    end
    
    subgraph "Embedding Layers"
        PhoneEmb["ar_text_embedding<br/>TokenEmbedding"]
        BertProj["bert_proj<br/>nn.Linear(1024, embedding_dim)"]
        AudioEmb["ar_audio_embedding<br/>TokenEmbedding"]
        PosEmb["ar_text_position<br/>SinePositionalEmbedding"]
    end
    
    subgraph "Transformer Core"
        TransEnc["TransformerEncoder<br/>h: 12 layers default"]
        AttnMask["Causal Attention Mask<br/>xy_attn_mask"]
    end
    
    subgraph "Output Generation"
        PredLayer["ar_predict_layer<br/>nn.Linear(model_dim, vocab_size)"]
        Sampling["topk_sampling<br/>temperature, top_k, top_p"]
    end
    
    Phones --> PhoneEmb
    BertFeat --> BertProj
    PromptSem --> AudioEmb
    
    PhoneEmb --> PosEmb
    BertProj --> PosEmb
    AudioEmb --> PosEmb
    
    PosEmb --> TransEnc
    AttnMask --> TransEnc
    
    TransEnc --> PredLayer
    PredLayer --> Sampling
```

**Sources:** [GPT_SoVITS/AR/models/t2s_model.py:260-582](), [GPT_SoVITS/AR/models/t2s_model.py:408-511]()

### Model Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `embedding_dim` | 512 | Token embedding dimension |
| `hidden_dim` | 512 | Transformer hidden dimension |
| `num_head` | 8 | Number of attention heads |
| `num_layers` | 12 | Number of transformer layers |
| `vocab_size` | 1025 | Semantic token vocabulary size |
| `phoneme_vocab_size` | 512 | Phoneme vocabulary size |
| `EOS` | 1024 | End-of-sequence token |

**Sources:** [GPT_SoVITS/AR/models/t2s_model.py:24-34]()

## Synthesizer Models

The `SynthesizerTrn` class implements the core synthesis model that converts semantic tokens to audio using a VITS-based architecture with various enhancements.

### SynthesizerTrn Components

```mermaid
graph TB
    subgraph "Text Processing Path"
        QuantSSL["Quantized SSL Features<br/>from ResidualVectorQuantizer"]
        EncP["TextEncoder (enc_p)<br/>SSL + Text fusion"]
        MRTE1["MRTE Module<br/>Cross-modal alignment"]
    end
    
    subgraph "Audio Processing Path"
        RefAudio["Reference Audio<br/>Mel spectrogram"]
        EncQ["PosteriorEncoder (enc_q)<br/>Ground truth latent"]
        RefEnc1["ReferenceEncoder (ref_enc)<br/>Speaker embedding"]
    end
    
    subgraph "Latent Space"
        Flow1["ResidualCouplingBlock (flow)<br/>Normalizing flow"]
        Segment["Random segment selection<br/>commons.rand_slice_segments"]
    end
    
    subgraph "Audio Generation"
        Dec["Generator (dec)<br/>Neural vocoder"]
        Output["Generated Audio<br/>Waveform"]
    end
    
    QuantSSL --> EncP
    EncP --> MRTE1
    MRTE1 --> Flow1
    
    RefAudio --> EncQ
    RefAudio --> RefEnc1
    EncQ --> Flow1
    RefEnc1 --> EncP
    RefEnc1 --> EncQ
    RefEnc1 --> Dec
    
    Flow1 --> Segment
    Segment --> Dec
    Dec --> Output
```

**Sources:** [GPT_SoVITS/module/models.py:796-938](), [GPT_SoVITS/module/models.py:940-1011]()

### TextEncoder Architecture

The `TextEncoder` processes SSL features and phoneme sequences with cross-modal alignment:

```mermaid
graph LR
    subgraph "SSL Processing"
        SSL["SSL Features<br/>768-dim CNHubert"]
        SSLProj["ssl_proj<br/>Conv1d(768, hidden_channels)"]
        SSLEnc["encoder_ssl<br/>Transformer layers"]
    end
    
    subgraph "Text Processing"  
        Text["Text Tokens<br/>Phoneme IDs"]
        TextEmb["text_embedding<br/>nn.Embedding"]
        TextEnc1["encoder_text<br/>Transformer layers"]
    end
    
    subgraph "Cross-Modal Fusion"
        MRTEMod["MRTE<br/>Multi-reference timbre encoder"]
        Enc2["encoder2<br/>Final transformer"]
        Proj["proj<br/>Conv1d to output channels"]
    end
    
    SSL --> SSLProj --> SSLEnc
    Text --> TextEmb --> TextEnc1
    
    SSLEnc --> MRTEMod
    TextEnc1 --> MRTEMod
    MRTEMod --> Enc2
    Enc2 --> Proj
```

**Sources:** [GPT_SoVITS/module/models.py:154-251]()

## Model Versions and Variants

GPT-SoVITS supports multiple model versions with different capabilities and architectural improvements.

### Version Comparison

| Version | Architecture | Key Features |
|---------|-------------|--------------|
| v1 | Standard VITS | Basic synthesis with 322 symbols |
| v2 | Enhanced VITS | Improved with 347 symbols |
| v2Pro/v2ProPlus | Speaker-enhanced | Additional speaker verification embeddings |
| v3 | CFM + DiT | Conditional Flow Matching with DiT |
| v4 | Advanced CFM | Enhanced flow matching architecture |

**Sources:** [GPT_SoVITS/module/models.py:590-590](), [GPT_SoVITS/module/models.py:895-901]()

### Conditional Flow Matching (v3/v4)

```mermaid
graph TB
    subgraph "CFM Architecture"
        Input["Input Latents<br/>mu, prompt"]
        Estimator["DiT Estimator<br/>f5_tts.model.DiT"]
        VPred["Velocity Prediction<br/>v_pred"]
        Integration["Euler Integration<br/>ODE solving"]
        Output["Generated Audio<br/>Final waveform"]
    end
    
    subgraph "Training Process"
        Noise["Gaussian Noise<br/>ε ~ N(0,1)"]
        Flow["Flow Matching<br/>σ_t interpolation"]
        Loss["MSE Loss<br/>||v_pred - v_target||²"]
    end
    
    Input --> Estimator
    Estimator --> VPred
    VPred --> Integration
    Integration --> Output
    
    Noise --> Flow
    Flow --> Loss
```

**Sources:** [GPT_SoVITS/module/models.py:1013-1165]()

### v2Pro Speaker Enhancement

The v2Pro variants include additional speaker verification embeddings:

```mermaid
graph LR
    subgraph "Speaker Processing"
        SVEmb["Speaker Embedding<br/>20480-dim input"]
        SVProj["sv_emb<br/>nn.Linear(20480, gin_channels)"]
        GE["Global Embedding<br/>Reference encoder output"]
        Combine["Addition<br/>ge += sv_emb"]
        PReLU["prelu<br/>nn.PReLU activation"]
        GE512["ge_to512<br/>nn.Linear projection"]
    end
    
    SVEmb --> SVProj
    GE --> Combine
    SVProj --> Combine
    Combine --> PReLU
    PReLU --> GE512
```

**Sources:** [GPT_SoVITS/module/models.py:895-911]()

## Supporting Components

### Vector Quantization

The system uses residual vector quantization for SSL feature discretization:

```mermaid
graph LR
    subgraph "Quantization Process"
        SSL["SSL Features<br/>Continuous"]
        RVQ["ResidualVectorQuantizer<br/>dimension=768, n_q=1, bins=1024"]
        Codes["Discrete Codes<br/>Semantic tokens"]
        Reconstruct["Reconstructed<br/>quantized features"]
    end
    
    SSL --> RVQ
    RVQ --> Codes
    RVQ --> Reconstruct
```

**Sources:** [GPT_SoVITS/module/models.py:892-1011]()

### Multi-Scale Discriminator

Training uses a multi-period discriminator for adversarial learning:

```mermaid
graph TB
    subgraph "Discriminator Architecture"
        MPD["MultiPeriodDiscriminator<br/>periods: [2,3,5,7,11] or extended"]
        DiscS["DiscriminatorS<br/>Scale discriminator"]
        DiscP2["DiscriminatorP(2)<br/>Period=2"]
        DiscP3["DiscriminatorP(3)<br/>Period=3"]
        DiscPn["DiscriminatorP(n)<br/>Period=n"]
    end
    
    MPD --> DiscS
    MPD --> DiscP2
    MPD --> DiscP3
    MPD --> DiscPn
```

**Sources:** [GPT_SoVITS/module/models.py:590-613](), [GPT_SoVITS/module/models.py:481-587]()

---

# Page: Text Processing Pipeline

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py](GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/text/chinese.py](GPT_SoVITS/text/chinese.py)
- [GPT_SoVITS/text/chinese2.py](GPT_SoVITS/text/chinese2.py)
- [GPT_SoVITS/text/zh_normalization/num.py](GPT_SoVITS/text/zh_normalization/num.py)
- [GPT_SoVITS/text/zh_normalization/text_normlization.py](GPT_SoVITS/text/zh_normalization/text_normlization.py)
- [api_v2.py](api_v2.py)

</details>



This document covers the multi-language text processing pipeline in GPT-SoVITS, which converts raw text input into phonetic representations suitable for TTS synthesis. The pipeline handles language detection, text normalization, and grapheme-to-phoneme (G2P) conversion for Chinese, Japanese, Korean, English, and Cantonese.

For information about the overall TTS inference process, see [Inference Pipeline](#2.4). For training data preparation workflows, see [Data Preparation](#5).

## Overview

The text processing pipeline transforms raw multi-language text into phonetic sequences and BERT features consumed by the TTS models. The main orchestrator is the `TextPreprocessor` class in [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py](), which coordinates language detection, normalization, G2P conversion, and BERT feature extraction.

The pipeline consists of five key stages:

1. **Text Segmentation** - `pre_seg_text()` splits input by punctuation and length constraints
2. **Language Detection** - `LangSegmenter.getTexts()` identifies language segments  
3. **Text Normalization** - Language-specific `text_normalize()` functions convert numbers, dates, symbols
4. **G2P Conversion** - Language-specific `g2p()` generates phoneme sequences with tone markers
5. **BERT Feature Extraction** - `get_bert_feature()` produces contextual embeddings for Chinese text

```mermaid
graph TD
    RawText["Raw Input Text"] --> TextPreprocessor["TextPreprocessor(bert_model, tokenizer, device)"]
    TextPreprocessor --> PreSegText["preprocess(text, lang, text_split_method)"]
    
    PreSegText --> PreSegTextCall["pre_seg_text()"]
    PreSegTextCall --> FilterEmpty["filter_text()"]
    FilterEmpty --> SplitBigText["split_big_text() if len > 510"]
    SplitBigText --> TextSegments["List of text segments"]
    
    TextSegments --> SegmentLoop["for each segment:"]
    SegmentLoop --> GetPhonesAndBert["segment_and_extract_feature_for_text()"]
    
    GetPhonesAndBert --> LangSegmenter["LangSegmenter.getTexts(text, lang)"]
    LangSegmenter --> LangSegments["Language segments"]
    
    LangSegments --> CleanTextInf["clean_text_inf(text, lang, version)"]
    CleanTextInf --> CleanText["text.cleaner.clean_text()"]
    CleanText --> G2PPhones["phones, word2ph, norm_text"]
    
    G2PPhones --> CleanedToSequence["cleaned_text_to_sequence(phones, version)"]
    CleanedToSequence --> PhoneIDs["Phone token IDs"]
    
    G2PPhones --> GetBertInf["get_bert_inf(phones, word2ph, norm_text, lang)"]
    GetBertInf --> BERTCheck{"lang == 'zh'?"}
    BERTCheck -->|Yes| GetBertFeature["get_bert_feature(norm_text, word2ph)"]
    BERTCheck -->|No| ZeroFeatures["torch.zeros((1024, len(phones)))"]
    
    GetBertFeature --> BERTTokenizer["tokenizer(text, return_tensors='pt')"]
    BERTTokenizer --> BERTModel["bert_model(**inputs, output_hidden_states=True)"]
    BERTModel --> BERTConcat["torch.cat(res['hidden_states'][-3:-2], -1)"]
    BERTConcat --> BERTRepeat["res[i].repeat(word2ph[i], 1)"]
    
    PhoneIDs --> ResultDict["dict: phones, bert_features, norm_text"]
    BERTRepeat --> ResultDict
    ZeroFeatures --> ResultDict
```

**TextPreprocessor Pipeline with Code Function Names**

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-75](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:117-189](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222]()

## Language Detection and Segmentation

The `LangSegmenter` class automatically detects and segments mixed-language text into homogeneous language blocks using the `fast_langdetect` library and custom heuristics.

### LangSegmenter Architecture

```mermaid
graph TD
    InputText["Mixed Language Text"] --> LangSplitter["LangSplitter(lang_map=DEFAULT_LANG_MAP)"]
    LangSplitter --> SplitByLang["lang_splitter.split_by_lang(text)"]
    SplitByLang --> InitialSegs["Initial Language Segments"]
    
    InitialSegs --> FullEnCheck["full_en(dict_item['text'])"]
    FullEnCheck -->|matches pattern| SetEnglish["dict_item['lang'] = 'en'"]
    
    InitialSegs --> SplitJakoJa["split_jako('ja', dict_item)"]
    SplitJakoJa --> SplitJakoKo["split_jako('ko', ko_item)"]
    
    SplitJakoKo --> FullCjkCheck["full_cjk(temp_item['text'])"]
    FullCjkCheck -->|CJK detected| SetChinese["lang = 'zh'"]
    
    SetEnglish --> MergeLang["merge_lang(lang_list, item)"]
    SetChinese --> MergeLang
    MergeLang --> FinalSegs["Final Language Segments"]
    
    subgraph "DEFAULT_LANG_MAP Constants"
        LangMapZh["'zh': 'zh'"]
        LangMapYue["'yue': 'zh'"]
        LangMapWuu["'wuu': 'zh'"]
        LangMapZhTw["'zh-tw': 'x'"]
        LangMapKo["'ko': 'ko'"]
        LangMapJa["'ja': 'ja'"]
        LangMapEn["'en': 'en'"]
    end
```

**Language Detection and Segmentation Implementation Details**
</old_str>

<old_str>
### Normalization Process

```mermaid
graph LR
    RawText["Raw Text"] --> SpecialSymbolCheck{"Check for special symbols"}
    SpecialSymbolCheck -->|Contains ￥,^| CleanSpecialFunc["clean_special(text, language, special_s, target_symbol)"]
    SpecialSymbolCheck -->|Normal text| ModuleImport["__import__('text.' + language_module_map[language])"]
    
    ModuleImport --> HasTextNormalize{"hasattr(language_module, 'text_normalize')"}
    HasTextNormalize -->|Yes| TextNormalizeCall["language_module.text_normalize(text)"]
    HasTextNormalize -->|No| SkipNorm["norm_text = text"]
    
    TextNormalizeCall --> G2PCall["language_module.g2p(norm_text)"]
    SkipNorm --> G2PCall
    
    G2PCall --> SymbolValidation["phones = ['UNK' if ph not in symbols else ph for ph in phones]"]
    SymbolValidation --> ReturnTriple["return phones, word2ph, norm_text"]
    
    CleanSpecialFunc --> SpecialSymbolReplace["text.replace(special_s, ',')"]
    SpecialSymbolReplace --> SpecialG2P["language_module.g2p(norm_text)"]
    SpecialG2P --> SpecialSymbolMap["ph == ',' -> target_symbol"]
```

**Text Cleaning and Normalization Implementation Flow**
</old_str>
<new_str>
The segmentation process handles several edge cases through specific utility functions:

| Function | Purpose | Implementation Details |
|----------|---------|----------------------|
| `full_en()` | Detect pure English text | `r'^(?=.*[A-Za-z])[A-Za-z0-9\s\u0020-\u007E\u2000-\u206F\u3000-\u303F\uFF00-\uFFEF]+$'` |
| `full_cjk()` | Extract CJK characters | Unicode ranges: `0x4E00-0x9FFF`, `0x3400-0x4DB5`, etc. |
| `split_jako()` | Separate Japanese/Korean | Pattern: `r"([\u3041-\u3096\u3099...]+...)"` for Japanese |
| `merge_lang()` | Consolidate adjacent segments | Check `lang_list[-1]['lang'] == item['lang']` |

### LangSegmenter Class Structure

```mermaid
classDiagram
    class LangSegmenter {
        +DEFAULT_LANG_MAP: dict
        +getTexts(text, default_lang) list~dict~
    }
    
    class LangSplitter {
        +lang_map: dict
        +merge_across_digit: bool
        +split_by_lang(text) list
    }
    
    LangSegmenter --> LangSplitter: uses
    
    note for LangSegmenter: "Static method getTexts() processes mixed text"
    note for LangSplitter: "from split_lang import, handles character classification"
```

**LangSegmenter Class and Dependency Structure**

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:17-46](), [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:77-213]()

The segmentation process handles several edge cases:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `full_en()` | Detect pure English text | Regex pattern matching ASCII + punctuation |
| `full_cjk()` | Extract CJK characters | Unicode range detection for Chinese/Japanese/Korean |
| `split_jako()` | Separate Japanese/Korean | Language-specific character pattern matching |
| `merge_lang()` | Consolidate adjacent segments | Merge segments with same language tag |

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:17-75](), [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:91-167]()

## Text Normalization

Text normalization is handled by the `clean_text()` function in the cleaner module, which applies language-specific preprocessing and handles special symbols.

### Chinese Text Normalization (zh_normalization)

Chinese text normalization converts numbers, dates, and symbols to speakable text using the `TextNormalizer` class:

```mermaid
graph TD
    ChineseText["Chinese Input Text"] --> TextNormalizer["TextNormalizer()"]
    TextNormalizer --> Normalize["normalize(text)"]
    Normalize --> Split["_split(text, lang='zh')"]
    Split --> Sentences["List of sentences"]
    
    Sentences --> NormLoop["for sentence in sentences:"]
    NormLoop --> NormSentence["normalize_sentence(sentence)"]
    
    NormSentence --> TraditionalToSimp["tranditional_to_simplified(sentence)"]
    TraditionalToSimp --> F2HConvert["F2H_ASCII_LETTERS, F2H_DIGITS, F2H_SPACE"]
    
    F2HConvert --> REDateReplace["RE_DATE.sub(replace_date, sentence)"]
    REDateReplace --> RETimeReplace["RE_TIME.sub(replace_time, sentence)"]
    RETimeReplace --> RETempReplace["RE_TEMPERATURE.sub(replace_temperature, sentence)"]
    RETempReplace --> REASMDReplace["RE_ASMD.sub(replace_asmd, sentence)"]
    REASMDReplace --> REFracReplace["RE_FRAC.sub(replace_frac, sentence)"]
    REFracReplace --> REPercentReplace["RE_PERCENTAGE.sub(replace_percentage, sentence)"]
    REPercentReplace --> REPhoneReplace["RE_MOBILE_PHONE.sub(replace_mobile, sentence)"]
    REPhoneReplace --> RENumberReplace["RE_NUMBER.sub(replace_number, sentence)"]
    
    RENumberReplace --> PostReplace["_post_replace(sentence)"]
    PostReplace --> NormalizedText["Normalized Chinese Text"]
```

**Chinese Text Normalization Pipeline in zh_normalization**

Key normalization patterns handled:
- **Dates**: `2023年12月25日` → `二零二三年十二月二十五日`
- **Numbers**: `3.14` → `三点一四`, `42` → `四十二`
- **Fractions**: `1/2` → `二分之一`
- **Percentages**: `85%` → `百分之八十五`
- **Phone Numbers**: `13812345678` → `一三八 一二三四 五六七八` (grouped)
- **Math**: `2+3=5` → `二加三等于五`

Sources: [GPT_SoVITS/text/zh_normalization/text_normlization.py:61-176](), [GPT_SoVITS/text/zh_normalization/num.py:317-340]()

### Chinese G2P Processing (chinese2.py)

The Chinese v2 module uses G2PW for polyphone disambiguation and tone sandhi processing:

```mermaid
graph TD
    NormText["Normalized Text"] --> G2PFunc["g2p(text)"]
    G2PFunc --> SplitBySep["re.split(pattern, text)"]
    SplitBySep --> Segments["sentence segments"]
    
    Segments --> G2PInternal["_g2p(segments)"]
    G2PInternal --> RemoveEnglish["re.sub('[a-zA-Z]+', '', seg)"]
    RemoveEnglish --> PsgCut["psg.lcut(seg)"]
    PsgCut --> WordPosPairs["(word, pos) pairs"]
    
    WordPosPairs --> PreMerge["tone_modifier.pre_merge_for_modify(seg_cut)"]
    PreMerge --> G2PWCheck{"is_g2pw enabled?"}
    
    G2PWCheck -->|Yes| G2PWCall["g2pw.lazy_pinyin(seg, style=Style.TONE3)"]
    G2PWCheck -->|No| PypinyinCall["lazy_pinyin(word, style=Style.TONE3)"]
    
    G2PWCall --> CorrectPron["correct_pronunciation(word, word_pinyins)"]
    PypinyinCall --> GetInitFin["_get_initials_finals(word)"]
    
    CorrectPron --> ToInitials["to_initials(pinyin)"]
    ToInitials --> ToFinals["to_finals_tone3(pinyin)"]
    GetInitFin --> ToFinals
    
    ToFinals --> ToneSandhi["tone_modifier.modified_tone(word, pos, sub_finals)"]
    ToneSandhi --> MergeErhua["_merge_erhua(sub_initials, sub_finals, word, pos)"]
    
    MergeErhua --> PinyinMap["pinyin_to_symbol_map[pinyin].split(' ')"]
    PinyinMap --> AddTone["new_v = new_v + tone"]
    AddTone --> Phones["phones = [new_c, new_v]"]
    Phones --> Word2ph["word2ph.append(len(phone))"]
```

**Chinese G2P Pipeline with Tone Processing**

Key components:
- **G2PW Model**: BERT-based polyphone disambiguation at [GPT_SoVITS/text/G2PWModel]()
- **Tone Sandhi**: `ToneSandhi` class applies tone change rules (e.g., 不 + 4th tone → 2nd tone)
- **Erhua Handling**: `_merge_erhua()` merges 儿 suffix: `花儿` → `h ua r1` 
- **Symbol Mapping**: `pinyin_to_symbol_map` from [GPT_SoVITS/text/opencpop-strict.txt]()

Sources: [GPT_SoVITS/text/chinese2.py:73-295](), [GPT_SoVITS/text/chinese2.py:142-178](), [GPT_SoVITS/text/g2pw/__init__.py:85-120]()

### Text Segmentation and Preprocessing

Before language-specific processing, `TextPreprocessor.pre_seg_text()` performs critical text preparation:

```mermaid
graph TD
    InputText["Input Text"] --> StripNewline["text.strip('\\n')"]
    StripNewline --> LengthCheck{"len(text) == 0?"}
    LengthCheck -->|Yes| EmptyReturn["return []"]
    LengthCheck -->|No| GetFirstCheck["get_first(text) < 4?"]
    
    GetFirstCheck -->|Yes| AddPeriod["'。' + text or '.' + text"]
    GetFirstCheck -->|No| KeepText["text"]
    
    AddPeriod --> SegMethod["seg_method = get_seg_method(text_split_method)"]
    KeepText --> SegMethod
    SegMethod --> SegCall["text = seg_method(text)"]
    
    SegCall --> ReplaceDoubleNewline["while '\\n\\n' in text: replace with '\\n'"]
    ReplaceDoubleNewline --> SplitByNewline["texts = text.split('\\n')"]
    SplitByNewline --> FilterText["filter_text(texts)"]
    FilterText --> MergeShort["merge_short_text_in_array(texts, threshold=5)"]
    
    MergeShort --> IterateTexts["for text in texts:"]
    IterateTexts --> SymbolCheck{"re.sub('\\W+', '', text) empty?"}
    SymbolCheck -->|Yes| SkipText["continue"]
    SymbolCheck -->|No| CheckEnd["text[-1] not in splits?"]
    
    CheckEnd -->|True| AppendPeriod["text += '。' or '.'"]
    CheckEnd -->|False| KeepText2["text"]
    
    AppendPeriod --> LengthCheck510{"len(text) > 510?"}
    KeepText2 --> LengthCheck510
    LengthCheck510 -->|Yes| SplitBigText["split_big_text(text)"]
    LengthCheck510 -->|No| AppendText["texts.append(text)"]
    
    SplitBigText --> AppendText
```

**Text Segmentation and Validation Process in TextPreprocessor**

Key segmentation parameters:
- **Threshold**: Minimum length 5 characters per segment (prevents over-fragmentation)
- **Max Length**: 510 characters (BERT input limit minus special tokens)
- **Punctuation Handling**: Ensures all segments end with punctuation for proper prosody

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:77-115](), [GPT_SoVITS/TTS_infer_pack/text_segmentation_method.py:90-107]()

### Language Module Mapping and Clean Text Flow

The `clean_text()` function in [GPT_SoVITS/text/cleaner.py]() dynamically imports language modules:

```mermaid
graph LR
    CleanText["clean_text(text, language, version)"] --> VersionMap{"version mapping"}
    VersionMap -->|v1| MapV1["language_module_map_v1"]
    VersionMap -->|v2| MapV2["language_module_map_v2"]
    
    MapV1 --> ZhV1["'zh': 'chinese'"]
    MapV2 --> ZhV2["'zh': 'chinese2'"]
    MapV2 --> KoV2["'ko': 'korean'"]
    MapV2 --> YueV2["'yue': 'cantonese'"]
    
    ZhV1 --> Import["__import__('text.' + module)"]
    ZhV2 --> Import
    KoV2 --> Import
    YueV2 --> Import
    
    Import --> HasTextNorm{"hasattr(language_module, 'text_normalize')?"}
    HasTextNorm -->|Yes| TextNormCall["norm_text = language_module.text_normalize(text)"]
    HasTextNorm -->|No| NoNorm["norm_text = text"]
    
    TextNormCall --> G2PCall["phones, word2ph, norm_text = language_module.g2p(norm_text)"]
    NoNorm --> G2PCall
    
    G2PCall --> UNKReplace["phones = ['UNK' if ph not in symbols else ph for ph in phones]"]
```

**clean_text() Language Module Resolution**

| Language | v1 Module | v2 Module | text_normalize | Special Features |
|----------|-----------|-----------|----------------|------------------|
| Chinese (zh) | `chinese` | `chinese2` | ✓ | G2PW polyphone, tone sandhi, erhua |
| Japanese (ja) | `japanese` | `japanese` | ✓ | OpenJTalk, user dictionary |
| English (en) | `english` | `english` | ✗ | CMU Dict, ARPA phones |
| Korean (ko) | N/A | `korean` | ✓ | G2pK, Hangul decomposition |
| Cantonese (yue) | N/A | `cantonese` | ✓ | Jyutping, Y-prefix system |

Sources: [GPT_SoVITS/text/cleaner.py:21-55](), [GPT_SoVITS/text/cleaner.py:58-82]()

## Language-Specific G2P Processing

Each language module implements specialized grapheme-to-phoneme conversion with language-specific features.

### Japanese Processing (japanese.py)

Japanese processing uses OpenJTalk for morphological analysis and prosodic feature extraction. The module handles user dictionary loading and Windows path compatibility.

```mermaid
graph TD
    JapaneseText["Japanese Text"] --> SymbolsToJapanese["symbols_to_japanese(text)"]
    SymbolsToJapanese --> PreprocessJap["preprocess_jap(text, with_prosody)"]
    
    PreprocessJap --> WithProsodyCheck{"with_prosody parameter"}
    WithProsodyCheck -->|True| PyopenjtalkG2pProsody["pyopenjtalk_g2p_prosody(sentence)"]
    WithProsodyCheck -->|False| PyopenjtalkG2p["pyopenjtalk.g2p(sentence)"]
    
    PyopenjtalkG2pProsody --> ProsodyPhones["Prosody phone list"]
    PyopenjtalkG2p --> BasicPhones["Basic phone list"]
    
    ProsodyPhones --> PostReplacePh["post_replace_ph(i) for i in phones"]
    BasicPhones --> PostReplacePh
    PostReplacePh --> JapanesePhoneList["Japanese Phone List"]
    
    subgraph "OpenJTalk Initialization"
        UserDictCsv["USERDIC_CSV_PATH"]
        UserDictBin["USERDIC_BIN_PATH"] 
        UserDictHash["USERDIC_HASH_PATH"]
        MecabDictIndex["pyopenjtalk.mecab_dict_index()"]
        UpdateGlobalJtalk["pyopenjtalk.update_global_jtalk_with_user_dict()"]
    end
```

**Japanese G2P Processing with OpenJTalk Functions**

### Japanese User Dictionary System

```mermaid
graph LR
    UserdictCsv["userdict.csv"] --> HashCheck{"get_hash() != stored hash?"}
    HashCheck -->|Different| MecabDictIndex["pyopenjtalk.mecab_dict_index(csv, bin)"]
    HashCheck -->|Same| LoadExisting["Load existing user.dict"]
    
    MecabDictIndex --> WriteHash["Write new hash to userdict.md5"]
    WriteHash --> UpdateGlobal["pyopenjtalk.update_global_jtalk_with_user_dict()"]
    LoadExisting --> UpdateGlobal
    
    UpdateGlobal --> JtalkReady["OpenJTalk with Custom Dictionary"]
```

**Japanese User Dictionary Loading Process**

Key implementation details:
- **User Dictionary**: Automatic loading from `ja_userdic/userdict.csv` with MD5 hash verification
- **Windows Compatibility**: Special handling for non-ASCII paths using TEMP directory
- **Prosody Analysis**: `pyopenjtalk_g2p_prosody()` extracts pitch accent patterns with `[`, `]`, `#` symbols
- **Symbol Replacement**: `post_replace_ph()` normalizes punctuation and special characters

Sources: [GPT_SoVITS/text/japanese.py:50-77](), [GPT_SoVITS/text/japanese.py:151-171](), [GPT_SoVITS/text/japanese.py:267-271]()

### Korean Processing (korean.py)

Korean processing handles Hangul phonetic transformations and number normalization using the G2pK library with Windows compatibility fixes.

```mermaid
graph TD
    KoreanText["Korean Text"] --> LatinToHangul["latin_to_hangul(text)"]
    LatinToHangul --> NumberToHangul["number_to_hangul(text)"]
    NumberToHangul --> G2pCall["_g2p(text)"]
    G2pCall --> DivideHangul["divide_hangul(text)"]
    DivideHangul --> FixG2pk2Error["fix_g2pk2_error(text)"]
    FixG2pk2Error --> RegexSub["re.sub(r'([\u3131-\u3163])$', r'\1.', text)"]
    RegexSub --> PostReplacePh["[post_replace_ph(i) for i in text]"]
    PostReplacePh --> KoreanPhoneList["Korean Phone List"]
    
    subgraph "G2pK Initialization"
        WinG2p["win_G2p class (Windows)"]
        CheckMecab["check_mecab()"]
        EunjeonMecab["Mecab with dicpath handling"]
        G2pGlobal["_g2p = G2p()"]
    end
```

**Korean G2P Processing with G2pK Functions**

### Korean Number Processing

```mermaid
graph LR
    NumberText["Numeric Text"] --> FindTokens["re.findall(r'(\\d[\\d,]*)([\uac00-\ud71f]+)', text)"]
    FindTokens --> ClassifierCheck{"classifier in _korean_classifiers?"}
    ClassifierCheck -->|Yes| PureKorean["hangul_number(num, sino=False)"]
    ClassifierCheck -->|No| SinoKorean["hangul_number(num, sino=True)"]
    
    PureKorean --> KoreanWords["스무, 서른, etc."]
    SinoKorean --> ChineseWords["일, 이, 삼, etc."]
    
    KoreanWords --> ReplaceInText["text.replace(f'{num}{classifier}', f'{spelledout}{classifier}')"]
    ChineseWords --> ReplaceInText
```

**Korean Number-to-Hangul Conversion Logic**

Key implementation details:
- **G2pK Integration**: Uses `G2p()` class with custom Windows path handling for eunjeon MeCab
- **Hangul Decomposition**: `j2hcj(h2j(text))` from jamo library for character decomposition
- **Number Systems**: Distinguishes between pure Korean (한국어) and Sino-Korean (한자어) numbers
- **Error Correction**: `fix_g2pk2_error()` handles specific G2pK output issues with ㅇㅡㄹ/ㄹㅡㄹ patterns
- **IPA Conversion**: Maps complex IPA symbols to simplified representations

Sources: [GPT_SoVITS/text/korean.py:324-332](), [GPT_SoVITS/text/korean.py:183-277](), [GPT_SoVITS/text/korean.py:155-167]()

### Cantonese Processing (cantonese.py)

Cantonese processing uses Jyutping romanization with ToJyutping library and applies Y-prefix to distinguish from Mandarin phones.

```mermaid
graph TD
    CantoneseText["Cantonese Text"] --> TextNormalize["text_normalize(text)"]
    TextNormalize --> GetJyutping["get_jyutping(text)"]
    GetJyutping --> ToJyutpingGetList["ToJyutping.get_jyutping_list(text)"]
    ToJyutpingGetList --> JyutpingArray["jyutping_array"]
    
    JyutpingArray --> JyupingToInitialsFinalsTones["jyuping_to_initials_finals_tones(jyutping)"]
    JyutpingToInitialsFinalsTones --> InitialsLoop["for syllable in jyutping_syllables"]
    
    InitialsLoop --> PunctCheck{"syllable in punctuation?"}
    PunctCheck -->|Yes| AppendPunct["initials_finals.append(syllable)"]
    PunctCheck -->|No| ToneExtract["tone = int(syllable[-1])"]
    
    ToneExtract --> InitialMatch["for initial in INITIALS: if syllable_without_tone.startswith(initial)"]
    InitialMatch --> FinalExtract["final = syllable_without_tone[len(initial):] or initial[-1]"]
    FinalExtract --> ExtendPhones["initials_finals.extend([initial, final])"]
    ExtendPhones --> ExtendTones["tones.extend([-1, tone])"]
    
    ExtendTones --> YPrefixLoop["for a, b in zip(initials_finals, tones)"]
    YPrefixLoop --> AddYPrefix{"todo not in punctuation_set"}
    AddYPrefix -->|Yes| YPrefixed["todo = 'Y%s' % todo"]
    AddYPrefix -->|No| KeepOriginal["todo = a"]
    
    YPrefixed --> AppendPhone["phones.append(todo)"]
    KeepOriginal --> AppendPhone
    AppendPhone --> ReturnResult["return phones, word2ph"]
```

**Cantonese G2P Processing with Jyutping Functions**

### Cantonese INITIALS Constants

```mermaid
graph LR
    InitialsConst["INITIALS list"] --> BasicInitials["aa, aai, aak, aap, aat, aau, ai, au, ap, at, ak, a"]
    InitialsConst --> ConsonantInitials["p, b, e, ts, t, dz, d, kw, k, gw, g, f, h, l, m, ng, n, s, y, w, c, z, j"]
    InitialsConst --> FinalInitials["ong, on, ou, oi, ok, o, uk, ung"]
    InitialsConst --> SpecialInitials["sp, spl, spn, sil"]
    
    BasicInitials --> Matching["startswith() pattern matching"]
    ConsonantInitials --> Matching
    FinalInitials --> Matching
    SpecialInitials --> Matching
```

**Cantonese INITIALS Pattern Matching System**

Key implementation details:
- **Jyutping Parsing**: `ToJyutping.get_jyutping_list()` returns (word, syllable) tuples with tone numbers
- **Initial-Final Split**: Pattern matching against 56 predefined INITIALS including special cases
- **Tone Processing**: Six-tone system (1-6) with -1 for consonants and 0 for punctuation
- **Y-Prefix System**: All non-punctuation phones get "Y" prefix to distinguish from Mandarin
- **Text Normalization**: Uses `TextNormalizer` from zh_normalization module

Sources: [GPT_SoVITS/text/cantonese.py:203-212](), [GPT_SoVITS/text/cantonese.py:118-173](), [GPT_SoVITS/text/cantonese.py:12-57]()

### BERT Feature Extraction for Chinese

Chinese text receives contextual BERT embeddings to improve prosody and pronunciation:

```mermaid
graph TD
    ChinesePhones["Chinese Phones + word2ph"] --> GetBertInf["get_bert_inf(phones, word2ph, norm_text, lang)"]
    GetBertInf --> LangCheck{"language == 'zh'?"}
    
    LangCheck -->|Yes| GetBertFeature["get_bert_feature(norm_text, word2ph)"]
    LangCheck -->|No| ZeroTensor["torch.zeros((1024, len(phones)))"]
    
    GetBertFeature --> TokenizerCall["tokenizer(text, return_tensors='pt')"]
    TokenizerCall --> MoveToDevice["inputs[i].to(device)"]
    MoveToDevice --> BERTModelCall["bert_model(**inputs, output_hidden_states=True)"]
    
    BERTModelCall --> ConcatLayers["torch.cat(res['hidden_states'][-3:-2], -1)"]
    ConcatLayers --> RemoveCLS["[0].cpu()[1:-1]"]
    RemoveCLS --> BERTPerChar["res: (seq_len, 1024)"]
    
    BERTPerChar --> AssertLen["assert len(word2ph) == len(text)"]
    AssertLen --> PhoneLevelLoop["for i in range(len(word2ph)):"]
    PhoneLevelLoop --> RepeatFeature["res[i].repeat(word2ph[i], 1)"]
    RepeatFeature --> PhoneLevelFeature["phone_level_feature.append(repeat_feature)"]
    
    PhoneLevelFeature --> CatFeatures["torch.cat(phone_level_feature, dim=0)"]
    CatFeatures --> TransposeBERT["phone_level_feature.T"]
    TransposeBERT --> BERTOutput["BERT features: (1024, n_phones)"]
```

**BERT Feature Extraction Process in TextPreprocessor**

Implementation details:
- **Model**: `chinese-roberta-wwm-ext-large` from HuggingFace
- **Layer Selection**: Concatenates hidden states from layers -3 and -2 (total 1024 dims)
- **Phone-Level Alignment**: Each character's BERT vector is repeated `word2ph[i]` times
- **Non-Chinese Handling**: Zero tensors for languages without BERT support

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222](), [GPT_SoVITS/TTS_infer_pack/TTS.py:484-491]()

## Symbol System and Token Conversion

The pipeline converts phonetic representations to token sequences using versioned symbol systems.

### Symbol System Architecture

```mermaid
graph LR
    Phones["Phone Sequences"] --> VersionCheck{"Version Check"}
    VersionCheck -->|v1| SymbolsV1["symbols.symbols"]
    VersionCheck -->|v2+| SymbolsV2["symbols2.symbols"]
    
    SymbolsV1 --> MapV1["_symbol_to_id_v1"]
    SymbolsV2 --> MapV2["_symbol_to_id_v2"]
    
    MapV1 --> TokenSeq["Token ID Sequence"]
    MapV2 --> TokenSeq
    
    subgraph "Symbol Categories"
        Consonants["Consonants (c)"]
        Vowels["Vowels with tones (v)"]
        Japanese["Japanese symbols (ja_symbols)"]
        English["ARPA phonemes (arpa)"]
        Korean["Korean jamo (ko_symbols)"]
        Cantonese["Cantonese Y- prefixed (yue_symbols)"]
        Punctuation["Punctuation (pu_symbols)"]
    end
```

**Symbol System and Token Conversion**

### Symbol Set Comparison

| Symbol Type | v1 Support | v2 Support | Count (v2) |
|-------------|------------|------------|------------|
| Chinese consonants | ✓ | ✓ | 25 |
| Chinese vowels | ✓ | ✓ | 195 (5 tones × 39 finals) |
| Japanese phonemes | ✓ | ✓ | 39 |
| English ARPA | ✓ | ✓ | 71 |
| Korean jamo | ✗ | ✓ | 28 |
| Cantonese Jyutping | ✗ | ✓ | 379 |
| Punctuation | ✓ | ✓ | 10 |

Sources: [GPT_SoVITS/text/__init__.py:14-28](), [GPT_SoVITS/text/symbols2.py:782-788](), [GPT_SoVITS/text/symbols.py:396-397]()

## Error Handling and Edge Cases

The text processing pipeline includes robust error handling for common issues through specific validation and fallback mechanisms.

### Common Processing Issues and Solutions

| Issue | Detection Method | Resolution Function | Implementation |
|-------|------------------|---------------------|----------------|
| Unknown phonemes | Symbol validation | `clean_text()` line 54 | `phones = ["UNK" if ph not in symbols else ph for ph in phones]` |
| Short English sequences | Length check | `clean_text()` line 48-49 | `if len(phones) < 4: phones = [","] + phones` |
| Mixed encoding | Character filtering | Language-specific | `re.sub(r"[^\u4e00-\u9fa5" + "".join(punctuation) + r"]+", "", text)` |
| Punctuation clustering | Regex replacement | `replace_consecutive_punctuation()` | `re.sub(pattern, r"\1", text)` |
| Special symbols | Pattern matching | `clean_special()` | Replace `special_s` with `target_symbol` |

### Word-to-Phone Alignment Implementation

The `word2ph` output provides character-to-phone alignment crucial for TTS synthesis, implemented differently by each language module:

```mermaid
graph TD
    TextInput["Input Text"] --> LangSpecific{"Language Module"}
    LangSpecific -->|zh/yue| ChineseWord2ph["chinese2: word2ph per character"]
    LangSpecific -->|en| EnglishWord2ph["english: word2ph = None"]
    LangSpecific -->|ja/ko| OtherWord2ph["japanese/korean: word2ph = None"]
    
    ChineseWord2ph --> Word2phArray["word2ph = [phone_count_per_char]"]
    EnglishWord2ph --> Word2phNone["word2ph = None"]
    OtherWord2ph --> Word2phNone
    
    Word2phArray --> AssertCheck["assert len(phones) == sum(word2ph)"]
    AssertCheck --> AssertCheck2["assert len(norm_text) == len(word2ph)"]
    
    subgraph "Chinese Alignment Example"
        ChineseText["你好 (2 chars)"]
        ChinesePhones["['n', 'i3', 'h', 'ao3'] (4 phones)"]
        ChineseWord2ph2["[2, 2] (2+2=4 phones)"]
    end
```

**Language-Specific Word-to-Phone Alignment**

### Error Handling in Language Modules

```mermaid
graph LR
    JapaneseUserDict["Japanese User Dict"] --> PathCompatibility["Windows path handling"]
    PathCompatibility --> TempDirectory["TEMP/ja/ fallback"]
    
    KoreanG2pk["Korean G2pK"] --> EunjeonCheck["Check eunjeon installation"]
    EunjeonCheck --> PathHandling["Non-ASCII path handling"]
    
    EnglishCMU["English CMU Dict"] --> CacheSystem["Pickle cache system"]
    CacheSystem --> HotReload["Hot reload from engdict-hot.rep"]
    
    ChineseG2PW["Chinese G2PW"] --> FallbackPypinyin["Fallback to pypinyin if g2pw unavailable"]
```

**Language-Specific Error Handling Mechanisms**

Key error handling implementations:
- **Japanese**: Windows path compatibility with automatic TEMP directory fallback for non-ASCII paths
- **Korean**: `eunjeon` dependency checking and MeCab dictionary path handling
- **English**: Dictionary caching system with hot-reload capability for custom pronunciations
- **Chinese**: Graceful fallback from G2PW to pypinyin when advanced models unavailable

Sources: [GPT_SoVITS/text/cleaner.py:42-55](), [GPT_SoVITS/text/japanese.py:11-77](), [GPT_SoVITS/text/korean.py:12-56](), [GPT_SoVITS/text/english.py:210-220]()

## Integration Points

The text processing pipeline integrates with other system components:

- **TTS Inference**: Provides tokenized input sequences for GPT models
- **Training Pipeline**: Generates phone sequences for dataset preparation  
- **API Endpoints**: Handles text preprocessing for REST API requests
- **WebUI**: Powers real-time text processing in the user interface

For details on how processed text flows into model inference, see [Inference Pipeline](#2.4). For training data preparation using this pipeline, see [Feature Extraction](#5.3).

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)
- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This document describes the complete training pipeline for GPT-SoVITS, covering data preparation workflows, model training procedures, and checkpoint management. The pipeline consists of three main phases: dataset preparation, GPT model training (Stage 1), and SoVITS model training (Stage 2).

For information about the inference process using trained models, see [Inference Pipeline](#2.4). For details about the underlying neural network architectures, see [Core Models](#2.1).

## Overview

The training pipeline transforms raw audio and text data into trained text-to-speech models through a structured multi-stage process:

```mermaid
flowchart TD
    RawAudio["Raw Audio Files"] --> DataPrep["Dataset Preparation Phase"]
    RawText["Raw Text Files"] --> DataPrep
    
    DataPrep --> Step1["1-get-text.py<br/>Text & BERT Processing"]
    DataPrep --> Step2["2-get-hubert-wav32k.py<br/>CNHubert Feature Extraction"]  
    DataPrep --> Step3["3-get-semantic.py<br/>Semantic Token Extraction"]
    
    Step1 --> PreparedData["Prepared Training Dataset"]
    Step2 --> PreparedData
    Step3 --> PreparedData
    
    PreparedData --> S1Train["s1_train.py<br/>GPT Model Training<br/>(Stage 1)"]
    PreparedData --> S2Train["s2_train.py<br/>SoVITS Model Training<br/>(Stage 2)"]
    
    S1Train --> GPTModel["Text2SemanticLightningModule<br/>Trained GPT Model"]
    S2Train --> SoVITSModel["SynthesizerTrn<br/>Trained SoVITS Model"]
    
    GPTModel --> InferenceReady["Models Ready for TTS Inference"]
    SoVITSModel --> InferenceReady
```

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:1-144](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-135](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-119](), [GPT_SoVITS/s1_train.py:1-172](), [GPT_SoVITS/s2_train.py:1-685]()

## Dataset Preparation Phase

The dataset preparation phase consists of three sequential scripts that extract different types of features from raw audio and text data.

### Text Processing and BERT Feature Extraction

The first step processes text data and extracts BERT features for Chinese text using `1-get-text.py`:

```mermaid
flowchart TD
    InputText["Input Text File<br/>(pipe-delimited format)"] --> TextProcessor["clean_text function<br/>Multi-language processing"]
    
    TextProcessor --> Phonemes["Phoneme Sequences"]
    TextProcessor --> Word2Ph["Word-to-Phoneme Mapping"]
    TextProcessor --> NormText["Normalized Text"]
    
    NormText --> BERTCheck{Chinese Text?}
    BERTCheck -->|Yes| BERTModel["AutoModelForMaskedLM<br/>BERT Feature Extraction"]
    BERTCheck -->|No| Skip["Skip BERT Processing"]
    
    BERTModel --> BERTFeatures["BERT Features<br/>(.pt files in 3-bert/)"]
    
    Phonemes --> OutputFile["2-name2text-{i_part}.txt<br/>Processed Text Output"]
    Word2Ph --> OutputFile
    NormText --> OutputFile
    
    subgraph "Language Support"
        LangMap["language_v1_to_language_v2<br/>zh, ja, en, ko, yue"]
    end
```

The script processes input files in the format: `wav_name|spk_name|language|text` and outputs phoneme sequences, word-to-phoneme mappings, and BERT features for Chinese text.

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:86-144](), [GPT_SoVITS/prepare_datasets/1-get-text.py:61-84](), [GPT_SoVITS/prepare_datasets/1-get-text.py:110-126]()

### CNHubert Feature Extraction

The second step extracts CNHubert SSL (Self-Supervised Learning) features from audio files using `2-get-hubert-wav32k.py`:

```mermaid
flowchart TD
    WavFiles["Audio Files<br/>(.wav, various sample rates)"] --> AudioLoad["load_audio function<br/>Load at 32kHz"]
    
    AudioLoad --> Preprocess["Audio Preprocessing<br/>Normalization & Filtering"]
    Preprocess --> Resample["librosa.resample<br/>32kHz → 16kHz"]
    
    Resample --> CNHubertModel["cnhubert.get_model()<br/>SSL Feature Extractor"]
    CNHubertModel --> SSLFeatures["SSL Features<br/>torch.Size([1, 768, T])"]
    
    SSLFeatures --> NaNCheck{NaN Check}
    NaNCheck -->|Pass| SaveFeatures["Save .pt files<br/>4-cnhubert/ directory"]
    NaNCheck -->|Fail| RetryFP32["Retry with FP32<br/>if is_half=True"]
    
    RetryFP32 --> SaveFeatures
    
    Preprocess --> Save32k["Save 32kHz Audio<br/>5-wav32k/ directory"]
    
    subgraph "Audio Processing Details"
        MaxFilter["Filter if tmp_max > 2.2"]
        Normalization["Amplitude normalization<br/>with alpha blending"]
    end
```

This step creates two outputs: processed 32kHz audio files and CNHubert SSL features stored as PyTorch tensors.

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:78-106](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:54-74](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:127-134]()

### Semantic Token Extraction

The final preparation step extracts semantic tokens using a pretrained SoVITS model via `3-get-semantic.py`:

```mermaid
flowchart TD
    HubertFeatures["CNHubert Features<br/>(.pt files from step 2)"] --> LoadModel["Load Pretrained SoVITS<br/>SynthesizerTrn model"]
    PretrainedModel["pretrained_s2G<br/>Pretrained weights"] --> LoadModel
    
    LoadModel --> VQModel["vq_model.extract_latent()<br/>Semantic token extraction"]
    
    VQModel --> SemanticCodes["Semantic Codes<br/>codes[0, 0, :].tolist()"]
    SemanticCodes --> FormatOutput["Format as space-separated<br/>token sequences"]
    
    FormatOutput --> OutputTSV["6-name2semantic-{i_part}.tsv<br/>wav_name → semantic_tokens"]
    
    subgraph "Model Version Detection"
        SizeCheck["File size analysis<br/>< 82MB: v1<br/>< 100MB: v2<br/>else: v3"]
    end
    
    subgraph "SSL Processing"
        SSLContent["SSL content loading"]
        DeviceTransfer["Transfer to GPU/CPU<br/>with half precision support"]
    end
```

This step converts CNHubert features into discrete semantic tokens that serve as intermediate representations for the GPT model training.

Sources: [GPT_SoVITS/prepare_datasets/3-get-semantic.py:89-101](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:68-87](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:18-28]()

## Stage 1: GPT Model Training

Stage 1 training uses PyTorch Lightning to train the Text2Semantic model, which learns to convert text into semantic token sequences.

### Training Architecture

```mermaid
flowchart TD
    ConfigFile["s1longer.yaml<br/>Training Configuration"] --> DataModule["Text2SemanticDataModule<br/>Data loading & preprocessing"]
    
    SemanticPath["train_semantic_path<br/>Semantic tokens from step 3"] --> DataModule
    PhonemePath["train_phoneme_path<br/>Phonemes from step 1"] --> DataModule
    
    DataModule --> LightningModule["Text2SemanticLightningModule<br/>Main training model"]
    
    LightningModule --> Trainer["PyTorch Lightning Trainer<br/>Distributed training support"]
    
    Trainer --> Checkpointing["my_model_ckpt<br/>Custom checkpoint callback"]
    Checkpointing --> ModelWeights["Saved model weights<br/>.ckpt files"]
    
    subgraph "Training Features"
        DDP["DistributedDataParallel<br/>Multi-GPU support"]
        TensorBoard["TensorBoard logging"]
        AutoResume["Automatic resume<br/>from latest checkpoint"]
    end
```

The training process uses PyTorch Lightning's `Trainer` class with custom checkpoint management through `my_model_ckpt`.

Sources: [GPT_SoVITS/s1_train.py:85-148](), [GPT_SoVITS/s1_train.py:29-83](), [GPT_SoVITS/s1_train.py:130-138]()

### Checkpoint Management

The GPT training implements sophisticated checkpoint management:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Latest Only | `if_save_latest=True` | Saves disk space by keeping only most recent checkpoint |
| Weight Saving | `if_save_every_weights=True` | Saves model weights in half precision |
| Auto Resume | `get_newest_ckpt()` | Automatically resumes from latest checkpoint |
| Distributed | `LOCAL_RANK` check | Prevents multiple processes from saving simultaneously |

Sources: [GPT_SoVITS/s1_train.py:52-82](), [GPT_SoVITS/s1_train.py:140-147]()

## Stage 2: SoVITS Model Training

Stage 2 training focuses on the speech synthesis model (`SynthesizerTrn`) using various training configurations and model versions.

### Training Variants

```mermaid
flowchart TD
    S2Config["s2.json configuration<br/>Model hyperparameters"] --> TrainingChoice{Model Version}
    
    TrainingChoice -->|v1/v2| S2Train["s2_train.py<br/>Standard GAN training<br/>Generator + Discriminator"]
    TrainingChoice -->|v3| S2TrainV3["s2_train_v3.py<br/>CFM-based training<br/>Generator only"]
    TrainingChoice -->|v3 + LoRA| S2TrainV3Lora["s2_train_v3_lora.py<br/>LoRA fine-tuning<br/>Efficient parameter updates"]
    
    S2Train --> GANTraining["GAN Training Loop<br/>Adversarial + Reconstruction losses"]
    S2TrainV3 --> CFMTraining["CFM Training Loop<br/>Flow matching loss"]
    S2TrainV3Lora --> LoRATraining["LoRA Training Loop<br/>Low-rank adaptation"]
    
    subgraph "Training Components"
        Generator["SynthesizerTrn<br/>Main generator model"]
        Discriminator["MultiPeriodDiscriminator<br/>For GAN training"]
        DataLoader["TextAudioSpeakerLoader<br/>Training data loading"]
    end
```

Sources: [GPT_SoVITS/s2_train.py:135-155](), [GPT_SoVITS/s2_train_v3.py:135-149](), [GPT_SoVITS/s2_train_v3_lora.py:141-148]()

### GAN Training Process (v1/v2)

The standard SoVITS training uses a GAN approach with both generator and discriminator:

```mermaid
flowchart TD
    BatchData["Training Batch<br/>SSL, Spec, Text features"] --> Generator["SynthesizerTrn.forward()<br/>Audio generation"]
    
    Generator --> GenOutput["Generated audio<br/>y_hat"]
    Generator --> LatentVars["Latent variables<br/>z, z_p, m_p, logs_p"]
    
    GenOutput --> Discriminator["MultiPeriodDiscriminator<br/>Real vs Fake classification"]
    RealAudio["Real audio y"] --> Discriminator
    
    Discriminator --> DiscLoss["discriminator_loss<br/>Adversarial loss"]
    
    GenOutput --> GenLosses["Generator losses:<br/>• Adversarial loss<br/>• Feature matching<br/>• Mel spectrogram L1<br/>• KL divergence"]
    
    DiscLoss --> OptimD["optim_d.step()<br/>Discriminator update"]
    GenLosses --> OptimG["optim_g.step()<br/>Generator update"]
    
    subgraph "Loss Components"
        MelLoss["F.l1_loss(y_mel, y_hat_mel)<br/>* c_mel"]
        KLLoss["kl_loss(z_p, logs_q, m_p, logs_p)<br/>* c_kl"]
        FMLoss["feature_loss(fmap_r, fmap_g)"]
    end
```

The training alternates between discriminator and generator updates, using multiple loss components for high-quality audio synthesis.

Sources: [GPT_SoVITS/s2_train.py:318-450](), [GPT_SoVITS/s2_train.py:419-442](), [GPT_SoVITS/s2_train.py:433-448]()

### CFM Training Process (v3)

Version 3 models use Conditional Flow Matching (CFM) instead of GAN training:

```mermaid
flowchart TD
    BatchData["Training Batch<br/>SSL, Spec, Mel, Text"] --> SynthV3["SynthesizerTrnV3<br/>Flow-based generation"]
    
    SynthV3 --> CFMLoss["CFM Loss<br/>Flow matching objective"]
    CFMLoss --> Optimizer["optim_g.step()<br/>Single optimizer update"]
    
    subgraph "CFM Training Features"
        NoDiscriminator["No discriminator needed<br/>Simpler training"]
        FlowMatching["Flow matching loss<br/>More stable than GAN"]
        GradCheckpoint["Gradient checkpointing<br/>Memory efficiency"]
    end
    
    subgraph "Data Loading"
        LoaderV3["TextAudioSpeakerLoaderV3<br/>Version-specific loader"]
        CollateV3["TextAudioSpeakerCollateV3<br/>Batch collation"]
    end
```

CFM training simplifies the process by removing the adversarial component while maintaining generation quality.

Sources: [GPT_SoVITS/s2_train_v3.py:345-357](), [GPT_SoVITS/s2_train_v3.py:90-118](), [GPT_SoVITS/s2_train_v3.py:294-310]()

## Checkpoint and Model Management

The training pipeline includes comprehensive checkpoint management through `process_ckpt.py` and `utils.py`:

### Model Version Handling

```mermaid
flowchart TD
    ModelFile["Model checkpoint file"] --> VersionDetect{Version Detection}
    
    VersionDetect -->|File header| HeaderCheck["head2version mapping<br/>b'00': v1, b'01': v2, etc."]
    VersionDetect -->|File hash| HashCheck["hash_pretrained_dict<br/>MD5 hash lookup"]
    VersionDetect -->|File size| SizeCheck["Size-based detection<br/>< 82MB: v1, < 700MB: v2"]
    
    HeaderCheck --> VersionInfo["Version info<br/>[version, model_version, is_lora]"]
    HashCheck --> VersionInfo
    SizeCheck --> VersionInfo
    
    VersionInfo --> LoadModel["load_sovits_new()<br/>Proper model loading"]
    
    subgraph "Supported Versions"
        V1["v1: Original model"]
        V2["v2: Enhanced model"]  
        V3["v3: Flow-based model"]
        V2Pro["v2Pro: Professional variant"]
        V2ProPlus["v2ProPlus: Advanced variant"]
    end
```

Sources: [GPT_SoVITS/process_ckpt.py:72-126](), [GPT_SoVITS/process_ckpt.py:129-139](), [GPT_SoVITS/process_ckpt.py:81-88]()

### Checkpoint Saving and Loading

The training system provides robust checkpoint management with automatic resume capabilities:

| Function | File | Purpose |
|----------|------|---------|
| `save_checkpoint()` | utils.py:75-91 | Standard PyTorch checkpoint saving |
| `load_checkpoint()` | utils.py:23-61 | Checkpoint loading with state dict matching |
| `savee()` | process_ckpt.py:41-61 | Custom save with version headers and compression |
| `my_save()` | utils.py:67-73 | Chinese path-safe saving utility |
| `latest_checkpoint_path()` | utils.py:112-118 | Find most recent checkpoint |

The checkpoint system handles device compatibility, precision conversion, and automatic resume from the latest available checkpoint.

Sources: [GPT_SoVITS/utils.py:75-91](), [GPT_SoVITS/utils.py:23-61](), [GPT_SoVITS/process_ckpt.py:41-61](), [GPT_SoVITS/utils.py:112-118]()

## Training Configuration and Optimization

### Hyperparameter Management

Training configurations are managed through JSON files and the `HParams` class:

```mermaid
flowchart TD
    ConfigJSON["Configuration JSON<br/>(s2.json, s1longer.yaml)"] --> HParams["HParams class<br/>Hierarchical parameter storage"]
    
    HParams --> TrainConfig["Training parameters:<br/>• Learning rate<br/>• Batch size<br/>• Epochs<br/>• Loss weights"]
    HParams --> ModelConfig["Model parameters:<br/>• Architecture settings<br/>• Layer dimensions<br/>• Feature sizes"]
    HParams --> DataConfig["Data parameters:<br/>• File paths<br/>• Sample rates<br/>• Preprocessing options"]
    
    TrainConfig --> Optimizers["AdamW optimizers<br/>Separate for G and D"]
    ModelConfig --> ModelInit["Model initialization<br/>SynthesizerTrn creation"]
    DataConfig --> DataLoaders["DataLoader configuration<br/>Distributed sampling"]
```

Sources: [GPT_SoVITS/utils.py:189-234](), [GPT_SoVITS/utils.py:324-354](), [GPT_SoVITS/s2_train.py:172-198]()

### Distributed Training Support

Both training stages support distributed training across multiple GPUs:

| Feature | Implementation | Benefits |
|---------|----------------|----------|
| Data Parallel | `DistributedDataParallel` | Multi-GPU model training |
| Distributed Sampling | `DistributedBucketSampler` | Efficient batch distribution |
| Process Groups | `dist.init_process_group()` | Inter-process communication |
| Gradient Synchronization | Automatic via DDP | Consistent parameter updates |

The training scripts automatically detect available GPUs and configure distributed training accordingly.

Sources: [GPT_SoVITS/s2_train.py:80-88](), [GPT_SoVITS/s2_train.py:91-117](), [GPT_SoVITS/s2_train.py:200-204](), [GPT_SoVITS/s1_train.py:111-128]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [api_v2.py](api_v2.py)
- [tools/assets.py](tools/assets.py)

</details>



This page documents the complete inference flow from input text and reference audio through semantic token generation to final audio synthesis. For information about training models that are used during inference, see [Training Pipeline](#2.3). For details on text processing components, see [Text Processing Pipeline](#2.2).

## Overview

The inference pipeline in GPT-SoVITS transforms raw text input into synthesized speech by:

1. Processing a reference audio file to extract voice characteristics
2. Converting input text to phoneme sequences with contextual features
3. Using the GPT model to generate semantic tokens autoregressively
4. Synthesizing audio from semantic tokens using the SoVITS model
5. Applying post-processing (speed adjustment, super-resolution, concatenation)

The pipeline is implemented primarily in the `TTS` class and exposed through multiple interfaces: WebUI, REST API, and command-line tools.

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:421-1556](), [GPT_SoVITS/inference_webui.py:751-1002]()

## Core Pipeline Components

```mermaid
graph TB
    subgraph "Input Layer"
        TextInput["Input Text<br/>(multi-language)"]
        RefAudio["Reference Audio<br/>(3-10 seconds)"]
        RefText["Reference Text<br/>(optional prompt)"]
        AuxRefs["Auxiliary References<br/>(optional, v1/v2 only)"]
    end
    
    subgraph "TTS Class Initialization"
        TTSConfig["TTS_Config<br/>configs/tts_infer.yaml"]
        InitModels["_init_models()<br/>Load all components"]
        T2SModel["Text2SemanticLightningModule<br/>GPT model"]
        VITSModel["SynthesizerTrn/TrnV3<br/>SoVITS model"]
        BERTModel["AutoModelForMaskedLM<br/>BERT model"]
        CNHubert["CNHubert<br/>SSL feature extractor"]
        Vocoder["BigVGAN/HiFiGAN<br/>v3/v4 only"]
    end
    
    subgraph "Processing Pipeline"
        TextPreproc["TextPreprocessor<br/>process_text()"]
        RefProcessor["_process_ref_audio()<br/>Extract features"]
        GPTInfer["t2s_model.infer_panel()<br/>Generate semantic tokens"]
        VITSDecode["vq_model.decode()<br/>Generate audio"]
        VocoderDecode["vocoder()<br/>Mel to waveform"]
    end
    
    TextInput --> TextPreproc
    RefAudio --> RefProcessor
    RefText --> TextPreproc
    AuxRefs --> RefProcessor
    
    TTSConfig --> InitModels
    InitModels --> T2SModel
    InitModels --> VITSModel
    InitModels --> BERTModel
    InitModels --> CNHubert
    InitModels --> Vocoder
    
    TextPreproc --> GPTInfer
    RefProcessor --> GPTInfer
    GPTInfer --> VITSDecode
    VITSDecode --> VocoderDecode
    
    T2SModel --> GPTInfer
    VITSModel --> VITSDecode
    BERTModel --> TextPreproc
    CNHubert --> RefProcessor
    Vocoder --> VocoderDecode
```

**TTS Pipeline Execution Flow**

The `TTS.run()` method orchestrates the entire pipeline, handling both streaming and non-streaming modes.

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:467-475](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1190-1556]()

## Reference Audio Processing

Reference audio processing extracts voice characteristics that will be cloned during synthesis:

```mermaid
graph LR
    RefPath["ref_audio_path<br/>(file path)"]
    
    Load["Load Audio<br/>librosa.load()<br/>or torchaudio.load()"]
    
    Resample16k["Resample to 16kHz<br/>resample()"]
    
    SSL["CNHubert Extraction<br/>ssl_model.model()<br/>768-dim features"]
    
    VQEncode["VQ Quantization<br/>vq_model.extract_latent()<br/>discrete codes"]
    
    PromptSemantic["prompt_semantic<br/>(tensor)"]
    
    subgraph "v1/v2/v2Pro Processing"
        ResampleHPS["Resample to hps.data.sampling_rate"]
        STFT["STFT Transform<br/>spectrogram_torch()"]
        ReferSpec["refer_spec<br/>(spectrogram)"]
        SV["Speaker Verification<br/>sv_model.compute_embedding3()<br/>(v2Pro only)"]
    end
    
    subgraph "v3/v4 Processing"
        ResampleV3["Resample to 24kHz/32kHz"]
        MelSpec["Mel Spectrogram<br/>mel_fn()/mel_fn_v4()"]
        NormSpec["Normalize<br/>norm_spec()"]
        MelRef["mel_ref<br/>(normalized mel)"]
    end
    
    RefPath --> Load
    Load --> Resample16k
    Resample16k --> SSL
    SSL --> VQEncode
    VQEncode --> PromptSemantic
    
    Load --> ResampleHPS
    ResampleHPS --> STFT
    STFT --> ReferSpec
    ResampleHPS --> SV
    
    Load --> ResampleV3
    ResampleV3 --> MelSpec
    MelSpec --> NormSpec
    NormSpec --> MelRef
```

**Reference Audio Validation**

The reference audio must be 3-10 seconds in duration (48,000-160,000 samples at 16kHz). This constraint ensures sufficient context without overwhelming the model.

| Feature Type | Extraction Method | Dimensions | Purpose |
|--------------|------------------|------------|---------|
| SSL Features | `cnhubert_model.model()` | [batch, 768, time] | Acoustic content representation |
| Semantic Tokens | `vq_model.extract_latent()` | [batch, 1, time] | Discrete semantic codes |
| Spectrogram (v1/v2) | `spectrogram_torch()` | [batch, freq, time] | Timbre and prosody |
| Mel Spectrogram (v3/v4) | `mel_fn()` / `mel_fn_v4()` | [batch, 100, time] | Reference for CFM |
| Speaker Embedding (v2Pro) | `sv_model.compute_embedding3()` | [20480] | Speaker identity |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:764-830](), [GPT_SoVITS/inference_webui.py:812-826](), [GPT_SoVITS/TTS_infer_pack/TTS.py:831-882]()

## Text Processing Pipeline

Text processing converts input text into phoneme sequences with contextual embeddings:

```mermaid
graph TB
    InputText["text<br/>(raw input string)"]
    TextLang["text_lang<br/>(language code)"]
    
    LangDetect["LangSegmenter.getTexts()<br/>Segment by language"]
    
    TextClean["clean_text()<br/>Normalize numbers, dates, symbols"]
    
    G2P["G2P Conversion<br/>Language-specific<br/>- pypinyin (zh)<br/>- pyopenjtalk (ja)<br/>- eng_to_ipa (en)<br/>- etc."]
    
    PhoneSeq["phones<br/>(phoneme IDs)<br/>word2ph mapping"]
    
    BERTEmbed["get_bert_feature()<br/>bert_tokenizer + bert_model<br/>Extract last 3 layers"]
    
    BERTFeatures["bert_features<br/>[1024, phone_len]<br/>(Chinese only)"]
    
    ZeroBERT["Zero BERT<br/>[1024, phone_len]<br/>(non-Chinese)"]
    
    InputText --> LangDetect
    TextLang --> LangDetect
    
    LangDetect --> TextClean
    TextClean --> G2P
    G2P --> PhoneSeq
    
    PhoneSeq --> BERTEmbed
    TextClean --> BERTEmbed
    
    BERTEmbed -->|Chinese| BERTFeatures
    BERTEmbed -->|Non-Chinese| ZeroBERT
```

**Text Splitting and Segmentation**

Long texts are split into segments before processing to ensure generation quality:

| Split Method | Implementation | Description |
|--------------|----------------|-------------|
| `cut0` | No splitting | Process entire text as one segment |
| `cut1` | `cut1()` | Combine every 4 sentences |
| `cut2` | `cut2()` | Split every 50 characters |
| `cut3` | `cut3()` | Split on Chinese period `。` |
| `cut4` | `cut4()` | Split on English period `.` |
| `cut5` | `cut5()` | Split on all punctuation marks |

**Language Detection and Mixed-Language Support**

The pipeline supports automatic language detection and mixed-language synthesis:

```python
# Language mode examples
"all_zh"      # Treat all as Chinese
"all_ja"      # Treat all as Japanese  
"all_yue"     # Treat all as Cantonese
"zh"          # Chinese-English mixed
"ja"          # Japanese-English mixed
"auto"        # Automatic detection
"auto_yue"    # Auto with Cantonese preference
```

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:1062-1141](), [GPT_SoVITS/inference_webui.py:601-668](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:1-200]()

## GPT Semantic Token Generation

The GPT model generates semantic tokens autoregressively from text and reference features:

```mermaid
graph TB
    subgraph "Input Preparation"
        Phones["phones<br/>(phoneme IDs)"]
        BERTFeat["bert_features<br/>(contextual)"]
        PromptSem["prompt_semantic<br/>(reference codes)"]
        
        Concat["Concatenate<br/>phones + BERT + prompt_semantic"]
        AllPhonemeIDs["all_phoneme_ids<br/>(full sequence)"]
    end
    
    subgraph "T2S Model Inference"
        Embedding["ar_text_embedding<br/>ar_audio_embedding"]
        Position["SinePositionalEmbedding"]
        
        Transformer["TransformerEncoder<br/>num_layers blocks<br/>self-attention + FFN"]
        
        PredictLayer["ar_predict_layer<br/>Linear(hidden_dim, vocab_size)"]
        Logits["logits<br/>[batch, vocab_size]"]
    end
    
    subgraph "Sampling Strategy"
        TopK["top_k filtering<br/>Keep top-k tokens"]
        TopP["top_p filtering<br/>Nucleus sampling"]
        Temp["temperature<br/>Control randomness"]
        RepPenalty["repetition_penalty<br/>Penalize repeats"]
        
        Sample["torch.multinomial()<br/>Sample next token"]
        
        EOS["Check EOS or max_length"]
    end
    
    Phones --> Concat
    BERTFeat --> Concat
    PromptSem --> Concat
    Concat --> AllPhonemeIDs
    
    AllPhonemeIDs --> Embedding
    Embedding --> Position
    Position --> Transformer
    Transformer --> PredictLayer
    PredictLayer --> Logits
    
    Logits --> TopK
    TopK --> TopP
    TopP --> Temp
    Temp --> RepPenalty
    RepPenalty --> Sample
    
    Sample --> EOS
    EOS -->|Not EOS| Transformer
    EOS -->|EOS or max| Output["pred_semantic<br/>(semantic tokens)"]
```

**Inference Methods**

The `Text2SemanticDecoder` class provides multiple inference methods:

| Method | Use Case | Key Parameters |
|--------|----------|----------------|
| `infer()` | Basic autoregressive generation | `top_k`, `temperature`, `early_stop_num` |
| `infer_panel()` | WebUI inference with ref_free support | `top_k`, `top_p`, `temperature` |
| `infer_panel_batch_infer()` | Parallel batch processing | `batch_size`, `repetition_penalty` |
| `infer_panel_naive_batched()` | Streaming-optimized inference | `stream_mode`, `fixed_length_chunk` |

**Sampling Parameters**

| Parameter | Range | Default | Effect |
|-----------|-------|---------|--------|
| `top_k` | 1-100 | 15 | Limits vocabulary to top-k most probable tokens |
| `top_p` | 0.0-1.0 | 1.0 | Nucleus sampling threshold (cumulative probability) |
| `temperature` | 0.0-2.0 | 1.0 | Controls randomness (higher = more random) |
| `repetition_penalty` | 0.0-2.0 | 1.35 | Penalizes token repetition |
| `early_stop_num` | -1 or positive int | `hz * max_sec` | Maximum tokens to generate (-1 = disabled) |

**Prompt-Free Mode**

When `prompt_semantic` is `None`, the model operates in prompt-free mode, generating from text alone without reference audio conditioning. This mode is supported in v1/v2/v2Pro but not in v3/v4.

Sources: [GPT_SoVITS/AR/models/t2s_model.py:513-576](), [GPT_SoVITS/AR/models/t2s_model.py:583-896](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1296-1409]()

## Version-Specific Audio Synthesis

The audio synthesis stage differs significantly across model versions:

```mermaid
graph TB
    PredSemantic["pred_semantic<br/>(semantic tokens)"]
    Phones2["phones<br/>(target phonemes)"]
    ReferSpec["refer_spec<br/>(reference spectrogram)"]
    
    VersionCheck{"Model<br/>Version?"}
    
    subgraph "v1/v2 Direct Decoding"
        V1Decode["vq_model.decode()<br/>pred_semantic + phones + refers"]
        V1Audio["audio<br/>32kHz waveform<br/>Direct output"]
    end
    
    subgraph "v2Pro Enhanced"
        ProDecode["vq_model.decode()<br/>+ sv_emb parameter"]
        ProAudio["audio<br/>32kHz waveform<br/>Enhanced similarity"]
    end
    
    subgraph "v3 CFM + BigVGAN"
        V3EncP["vq_model.decode_encp()<br/>Extract fea_ref + ge"]
        V3CFM["vq_model.cfm.inference()<br/>Generate mel_spectrogram<br/>sample_steps=[4,8,16,32,64,128]"]
        V3Denorm["denorm_spec()<br/>Unnormalize mel"]
        BigVGAN["bigvgan_model()<br/>Mel → 24kHz waveform"]
        V3Audio["audio<br/>24kHz waveform"]
    end
    
    subgraph "v4 CFM + HiFiGAN"
        V4EncP["vq_model.decode_encp()<br/>Extract fea_ref + ge"]
        V4CFM["vq_model.cfm.inference()<br/>Generate mel_spectrogram<br/>sample_steps=[4,8,16,32]"]
        V4Denorm["denorm_spec()<br/>Unnormalize mel"]
        HiFiGAN["hifigan_model()<br/>Mel → 48kHz waveform"]
        V4Audio["audio<br/>48kHz waveform"]
    end
    
    PredSemantic --> VersionCheck
    Phones2 --> VersionCheck
    ReferSpec --> VersionCheck
    
    VersionCheck -->|v1/v2| V1Decode
    VersionCheck -->|v2Pro/ProPlus| ProDecode
    VersionCheck -->|v3| V3EncP
    VersionCheck -->|v4| V4EncP
    
    V1Decode --> V1Audio
    ProDecode --> ProAudio
    
    V3EncP --> V3CFM
    V3CFM --> V3Denorm
    V3Denorm --> BigVGAN
    BigVGAN --> V3Audio
    
    V4EncP --> V4CFM
    V4CFM --> V4Denorm
    V4Denorm --> HiFiGAN
    HiFiGAN --> V4Audio
```

**Version Comparison Table**

| Feature | v1/v2 | v2Pro/ProPlus | v3 | v4 |
|---------|-------|---------------|----|----|
| **Synthesis Method** | Direct VQ decode | Direct VQ + SV | CFM + BigVGAN | CFM + HiFiGAN |
| **Output Sample Rate** | 32kHz | 32kHz | 24kHz | 48kHz |
| **Vocoder Required** | No | No | Yes | Yes |
| **Sample Steps** | N/A | N/A | 4-128 | 4-32 |
| **Speaker Verification** | No | Yes | No | No |
| **Auxiliary References** | Yes | Yes | No | No |
| **LoRA Support** | No | No | Yes | Yes |
| **Super-resolution** | No | No | Yes (optional) | No |
| **Quality** | Good | Enhanced similarity | High (may have artifacts) | Best (no artifacts) |

**v3/v4 Chunked Processing**

For v3/v4 models, audio generation uses chunked processing to handle long sequences:

```python
# Configuration values
v3_config = {
    "sr": 24000,
    "T_ref": 468,      # Reference frames
    "T_chunk": 934,    # Chunk size
    "overlapped_len": 12
}

v4_config = {
    "sr": 48000,
    "T_ref": 500,
    "T_chunk": 1000,
    "overlapped_len": 12
}
```

The chunking process:
1. Take last `T_ref` frames from reference mel as context
2. Generate `chunk_len = T_chunk - T_ref` new frames
3. Use last `T_ref` frames of generated audio as context for next chunk
4. Concatenate all chunks

Sources: [GPT_SoVITS/inference_webui.py:895-976](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1410-1511](), [GPT_SoVITS/TTS_infer_pack/TTS.py:615-674]()

## Post-Processing Pipeline

After synthesis, audio undergoes several post-processing steps:

```mermaid
graph LR
    RawAudio["audio<br/>(raw synthesis)"]
    
    Normalize["Normalize<br/>if max > 1:<br/>  audio /= max"]
    
    SpeedAdjust["Speed Adjustment<br/>speed_change()<br/>ffmpeg atempo filter"]
    
    SuperRes["Super-resolution<br/>(v3 only, optional)<br/>AP_BWE: 24kHz → 48kHz"]
    
    Concat["Concatenate Segments<br/>Add zero_wav padding<br/>fragment_interval seconds"]
    
    Convert["Format Conversion<br/>- WAV: pack_wav()<br/>- OGG: pack_ogg()<br/>- AAC: pack_aac()"]
    
    FinalAudio["Final Audio<br/>(streaming or complete)"]
    
    RawAudio --> Normalize
    Normalize --> SpeedAdjust
    SpeedAdjust --> SuperRes
    SuperRes --> Concat
    Concat --> Convert
    Convert --> FinalAudio
```

**Post-Processing Parameters**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `speed_factor` | 1.0 | Speed multiplier (0.6-1.65) using ffmpeg atempo |
| `fragment_interval` | 0.3 | Silence duration (seconds) between segments |
| `super_sampling` | False | Enable 24→48kHz upsampling (v3 only) |
| `media_type` | "wav" | Output format: wav, ogg, aac, raw |

**Segment Concatenation**

For multi-sentence synthesis, segments are concatenated with configurable pauses:

```python
zero_wav = np.zeros(
    int(hps.data.sampling_rate * pause_second),
    dtype=np.float16 if is_half else np.float32
)

audio_opt = []
for segment in segments:
    audio_opt.append(segment_audio)
    audio_opt.append(zero_wav)  # Add pause
    
final_audio = torch.cat(audio_opt, 0)
```

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:1512-1541](), [GPT_SoVITS/inference_webui.py:977-1001](), [api_v2.py:181-278]()

## Streaming Modes

The inference pipeline supports multiple streaming modes for different latency/quality trade-offs:

```mermaid
graph TB
    Input["Inference Request"]
    
    StreamMode{"streaming_mode<br/>parameter"}
    
    Mode0["Mode 0: Disabled<br/>return_fragment=False<br/>fixed_length_chunk=False"]
    Mode1["Mode 1: Sentence Streaming<br/>return_fragment=True<br/>Best Quality<br/>Slowest Response"]
    Mode2["Mode 2: Semantic Streaming<br/>streaming_mode=True<br/>fixed_length_chunk=False<br/>Medium Quality<br/>Medium Response"]
    Mode3["Mode 3: Fixed-Length Streaming<br/>fixed_length_chunk=True<br/>Lower Quality<br/>Fastest Response"]
    
    Complete["Generate Complete<br/>Return entire audio"]
    Fragment["Generate by Sentence<br/>Yield after each segment"]
    Semantic["Stream Semantic Chunks<br/>Yield with overlap_length"]
    Fixed["Stream Fixed Chunks<br/>min_chunk_length tokens"]
    
    Input --> StreamMode
    
    StreamMode -->|0 or False| Mode0
    StreamMode -->|1 or True| Mode1
    StreamMode -->|2| Mode2
    StreamMode -->|3| Mode3
    
    Mode0 --> Complete
    Mode1 --> Fragment
    Mode2 --> Semantic
    Mode3 --> Fixed
```

**Streaming Configuration Parameters**

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `streaming_mode` | bool/int | 0,1,2,3 or True/False | Streaming mode selector |
| `overlap_length` | int | 0-10 | Overlapping semantic tokens between chunks (mode 2/3) |
| `min_chunk_length` | int | 4-64 | Minimum semantic tokens per chunk (mode 3) |
| `return_fragment` | bool | True/False | Return audio per sentence segment (mode 1) |

**Streaming Implementation**

For streaming modes 2 and 3, the pipeline uses overlapping chunks:

```python
# Mode 2/3: Semantic token streaming
last_output = None
for chunk_semantic in semantic_chunks:
    # Overlap with previous chunk
    if last_output is not None:
        chunk_semantic = torch.cat([
            last_output[-overlap_length:],
            chunk_semantic
        ], dim=-1)
    
    audio_chunk = synthesize(chunk_semantic)
    yield audio_chunk
    
    last_output = chunk_semantic
```

**WAV Header for Streaming**

When streaming WAV format, the first chunk includes a WAV header:

```python
def wave_header_chunk(frame_input=b"", channels=1, 
                      sample_width=2, sample_rate=32000):
    wav_buf = BytesIO()
    with wave.open(wav_buf, "wb") as vfout:
        vfout.setnchannels(channels)
        vfout.setsampwidth(sample_width)
        vfout.setframerate(sample_rate)
        vfout.writeframes(frame_input)
    return wav_buf.read()
```

Sources: [api_v2.py:388-424](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1190-1295](), [api_v2.py:282-294]()

## Configuration and Initialization

The inference pipeline is configured through the `TTS_Config` class:

```mermaid
graph TB
    ConfigFile["tts_infer.yaml"]
    
    DefaultConfigs["TTS_Config.default_configs<br/>v1, v2, v3, v4<br/>v2Pro, v2ProPlus"]
    
    CustomConfig["custom section<br/>User overrides"]
    
    LoadConfig["TTS_Config.__init__()<br/>Load and merge configs"]
    
    Validate["Validate<br/>- Check device/CUDA<br/>- Check file paths<br/>- Set precision"]
    
    TTSInit["TTS.__init__()<br/>Initialize models"]
    
    LoadModels["_init_models()<br/>- init_t2s_weights()<br/>- init_vits_weights()<br/>- init_bert_weights()<br/>- init_cnhuhbert_weights()"]
    
    Ready["TTS instance<br/>Ready for inference"]
    
    ConfigFile --> LoadConfig
    DefaultConfigs --> LoadConfig
    CustomConfig --> LoadConfig
    
    LoadConfig --> Validate
    Validate --> TTSInit
    TTSInit --> LoadModels
    LoadModels --> Ready
```

**TTS_Config Structure**

```python
class TTS_Config:
    # Model paths
    t2s_weights_path: str        # GPT model checkpoint
    vits_weights_path: str       # SoVITS model checkpoint
    bert_base_path: str          # BERT model directory
    cnhuhbert_base_path: str     # CNHubert model directory
    
    # Runtime settings
    device: torch.device         # cuda/cpu/mps
    is_half: bool                # FP16/FP32
    version: str                 # v1/v2/v3/v4/v2Pro/v2ProPlus
    
    # Audio settings (from VITS config)
    sampling_rate: int           # 32000 (v1/v2), 24000 (v3), 48000 (v4)
    hop_length: int              # 640 (v1/v2), 256 (v3), 320 (v4)
    filter_length: int           # 2048
    win_length: int              # 2048
    
    # Generation settings
    max_sec: int                 # Maximum generation length
    hz: int                      # 50 (semantic token Hz)
    languages: list              # Supported languages
```

**Version Auto-Detection**

Model version is detected from checkpoint files using multiple strategies:

```python
# Strategy 1: Check hash for pretrained models
hash_pretrained_dict = {
    "dc3c97e17592963677a4a1681f30c653": ["v2", "v2", False],  # v1
    "6642b37f3dbb1f76882b69937c95a5f3": ["v2", "v2", False],  # v2
    "43797be674a37c1c83ee81081941ed0f": ["v2", "v3", False],  # v3
    "4f26b9476d0c5033e04162c486074374": ["v2", "v4", False],  # v4
    # ...
}

# Strategy 2: Check 2-byte header for new weights
head2version = {
    b"00": ["v1", "v1", False],
    b"01": ["v2", "v2", False],
    b"02": ["v2", "v3", False],
    b"03": ["v2", "v3", True],   # LoRA
    b"04": ["v2", "v4", True],   # LoRA
    b"05": ["v2", "v2Pro", False],
    b"06": ["v2", "v2ProPlus", False],
}

# Strategy 3: Check file size for old weights
# v1: ~82942KB, v2: ~83014KB, v3: ~750MB
```

Returns: `(version, model_version, if_lora_v3)` tuple

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:217-419](), [GPT_SoVITS/TTS_infer_pack/TTS.py:467-590](), [GPT_SoVITS/process_ckpt.py:22-127](), [GPT_SoVITS/configs/tts_infer.yaml:1-57]()

## Inference Interfaces

The inference pipeline is exposed through multiple interfaces:

**1. TTS Class (Programmatic)**

```python
from TTS_infer_pack.TTS import TTS, TTS_Config

config = TTS_Config("configs/tts_infer.yaml")
tts = TTS(config)

inputs = {
    "text": "你好，世界",
    "text_lang": "zh",
    "ref_audio_path": "reference.wav",
    "prompt_text": "参考音频文本",
    "prompt_lang": "zh",
    "top_k": 15,
    "top_p": 1.0,
    "temperature": 1.0,
}

for sr, audio in tts.run(inputs):
    # Process audio chunks
    pass
```

**2. Inference WebUI**

- `inference_webui.py`: Full-featured UI with model switching
- `inference_webui_fast.py`: Optimized UI using `TTS` class
- Port: 9872 (configurable via `infer_ttswebui` env var)

**3. REST API (api_v2.py)**

```bash
# GET request
curl "http://127.0.0.1:9880/tts?text=你好&text_lang=zh&ref_audio_path=ref.wav&prompt_lang=zh&streaming_mode=true"

# POST request (JSON)
curl -X POST http://127.0.0.1:9880/tts \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，世界",
    "text_lang": "zh",
    "ref_audio_path": "reference.wav",
    "prompt_text": "参考音频",
    "prompt_lang": "zh",
    "streaming_mode": 2
  }'
```

**API Endpoints**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/tts` | GET/POST | Text-to-speech synthesis |
| `/set_gpt_weights` | GET/POST | Switch GPT model |
| `/set_sovits_weights` | GET/POST | Switch SoVITS model |
| `/control` | GET/POST | Control commands (restart/exit) |

**4. Batch Inference**

```bash
python batch_inference.py \
  --gpt_path GPT_weights/model.ckpt \
  --sovits_path SoVITS_weights/model.pth \
  --input_file texts.txt \
  --ref_audio reference.wav
```

Sources: [GPT_SoVITS/inference_webui.py:1-200](), [GPT_SoVITS/inference_webui_fast.py:1-200](), [api_v2.py:1-102](), [api_v2.py:345-463]()

## Performance Optimization

**Prompt Caching**

The pipeline caches processed reference audio to avoid redundant computation:

```python
prompt_cache = {
    "ref_audio_path": None,
    "prompt_semantic": None,      # Cached semantic tokens
    "refer_spec": [],             # Cached spectrograms
    "prompt_text": None,
    "prompt_lang": None,
    "phones": None,               # Cached phonemes
    "bert_features": None,        # Cached BERT features
    "norm_text": None,
    "aux_ref_audio_paths": [],
}
```

When the same reference audio is used repeatedly, cached features are reused.

**Parallel Inference**

When `parallel_infer=True`, the pipeline processes multiple text segments in parallel:

```python
if parallel_infer and len(texts) > 1:
    # Use infer_panel_batch_infer for parallel processing
    results = t2s_model.infer_panel_batch_infer(
        x_list, x_lens, prompts, bert_features,
        batch_size=batch_size,
        # ...
    )
else:
    # Sequential processing
    for text in texts:
        result = t2s_model.infer_panel(...)
```

**GPU Memory Management**

```python
def empty_cache():
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()
```

Called between model loading operations to free GPU memory.

**Half Precision (FP16)**

When `is_half=True` and CUDA is available, all models use FP16:

```python
if is_half and torch.cuda.is_available():
    model = model.half()
```

This reduces memory usage by ~50% and increases inference speed on modern GPUs.

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:452-463](), [GPT_SoVITS/TTS_infer_pack/TTS.py:691-728](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1190-1295]()

---

# Page: User Interfaces

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [api.py](api.py)
- [config.py](config.py)
- [tools/assets.py](tools/assets.py)
- [webui.py](webui.py)

</details>



The GPT-SoVITS system provides multiple web-based interfaces for different aspects of text-to-speech model training and inference. This document covers the architecture and components of the web interface subsystem, which enables user interaction through browser-based GUIs built with Gradio.

For detailed information about specific interfaces, see [Main WebUI](#3.1) for training orchestration, [Inference WebUI](#3.2) for TTS synthesis, [API Reference](#3.3) for programmatic access, and [Configuration Management](#3.4) for system settings.

## System Overview

The web interface subsystem consists of multiple independent Gradio applications that can be launched separately or together. Each interface serves a specific purpose in the GPT-SoVITS workflow, from data preparation and model training to inference and system configuration.

## Web Interface Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer"
        MainWebUI["webui.py<br/>Main Orchestration Interface"]
        InfWebUI["inference_webui.py<br/>TTS Inference Interface"]  
        InfWebUIFast["inference_webui_fast.py<br/>Optimized Inference Interface"]
        SubfixUI["subfix_webui.py<br/>Audio Labeling Interface"]
        UVR5UI["uvr5/webui.py<br/>Vocal Separation Interface"]
    end
    
    subgraph "Process Management"
        ProcessControl["Process Control Functions<br/>kill_process()<br/>process_info()"]
        SubProcesses["Subprocess Management<br/>Popen instances<br/>p_label, p_uvr5, p_tts_inference"]
    end
    
    subgraph "Configuration System"
        ConfigModule["config.py<br/>System Configuration"]
        WeightJSON["weight.json<br/>Model Path Storage"]
        EnvVars["Environment Variables<br/>GPU settings, paths"]
    end
    
    subgraph "Asset Management"
        CSSAssets["tools/assets.py<br/>CSS styling"]
        JSAssets["JavaScript functions"]
        HTMLTemplates["HTML templates"]
        I18nSystem["tools/i18n/<br/>Internationalization"]
    end
    
    subgraph "Backend Services"
        TrainingProcs["Training Processes<br/>s1_train.py, s2_train.py"]
        DataPrepProcs["Data Preparation<br/>1-get-text.py, 2-get-hubert.py"]
        ASRProcs["ASR Processing<br/>tools/asr/"]
        InferenceEngine["TTS Engine<br/>TTS.py, models.py"]
    end
    
    MainWebUI --> ProcessControl
    InfWebUI --> InferenceEngine
    InfWebUIFast --> InferenceEngine
    
    ProcessControl --> SubProcesses
    SubProcesses --> TrainingProcs
    SubProcesses --> DataPrepProcs  
    SubProcesses --> ASRProcs
    
    MainWebUI --> ConfigModule
    InfWebUI --> ConfigModule
    InfWebUIFast --> ConfigModule
    
    ConfigModule --> WeightJSON
    ConfigModule --> EnvVars
    
    MainWebUI --> CSSAssets
    InfWebUI --> CSSAssets
    InfWebUIFast --> CSSAssets
    
    CSSAssets --> JSAssets
    CSSAssets --> HTMLTemplates
    MainWebUI --> I18nSystem
    InfWebUI --> I18nSystem
```

Sources: [webui.py:1-1660](), [GPT_SoVITS/inference_webui.py:1-1200](), [GPT_SoVITS/inference_webui_fast.py:1-524](), [config.py:1-219](), [tools/assets.py:1-74]()

## Core Web Interface Components

### Main Orchestration Interface

The primary web interface is implemented in `webui.py` and serves as the central hub for managing the entire GPT-SoVITS workflow. It provides controls for:

- **Process Management**: Functions like `change_label()`, `change_uvr5()`, `change_tts_inference()` manage subprocess lifecycle
- **Training Orchestration**: `open1Ba()` for SoVITS training, `open1Bb()` for GPT training  
- **Data Pipeline Control**: `open1a()`, `open1b()`, `open1c()` for the three-stage data preparation
- **Audio Processing**: `open_slice()`, `open_asr()`, `open_denoise()` for audio preprocessing

### Inference Interfaces

Two separate interfaces handle TTS inference:

- **Standard Interface** (`inference_webui.py`): Full-featured interface with all model options
- **Fast Interface** (`inference_webui_fast.py`): Optimized interface using the `TTS_infer_pack.TTS` pipeline for better performance

Both interfaces share similar functionality but use different backend implementations.

### Process Management System

```mermaid
graph LR
    subgraph "Process Control Flow"
        StartRequest["User Interface Request"]
        ProcessCheck{"Process Running?"}
        StartProcess["Start New Process<br/>Popen(cmd, shell=True)"]
        KillProcess["Kill Existing Process<br/>kill_process(pid)"]
        UpdateUI["Update UI State<br/>process_info()"]
    end
    
    subgraph "Process State Variables"  
        GlobalProcs["Global Process Variables<br/>p_label, p_uvr5, p_asr<br/>p_train_SoVITS, p_train_GPT"]
        ProcessPIDs["Process PIDs<br/>Tracked for cleanup"]
    end
    
    StartRequest --> ProcessCheck
    ProcessCheck -->|"No"| StartProcess
    ProcessCheck -->|"Yes"| KillProcess
    StartProcess --> UpdateUI
    KillProcess --> UpdateUI
    
    StartProcess --> GlobalProcs
    KillProcess --> GlobalProcs
    GlobalProcs --> ProcessPIDs
```

Sources: [webui.py:212-243](), [webui.py:271-296](), [webui.py:302-326]()

## Configuration and Asset Management

### Configuration System

The web interfaces rely on a centralized configuration system:

- **`config.py`**: Defines system-wide settings including GPU configuration, model paths, and port assignments
- **`weight.json`**: Stores user-selected model paths for persistence across sessions
- **Environment Variables**: Used for runtime configuration like `CUDA_VISIBLE_DEVICES`, `is_half`, `version`

Key configuration elements:

| Component | Purpose | Default Value |
|-----------|---------|---------------|
| `webui_port_main` | Main interface port | 9874 |
| `webui_port_infer_tts` | Inference interface port | 9872 |
| `webui_port_uvr5` | UVR5 interface port | 9873 |
| `webui_port_subfix` | Audio labeling port | 9871 |
| `exp_root` | Experiment directory | "logs" |
| `python_exec` | Python executable path | `sys.executable` |

### Asset Management

The `tools/assets.py` module provides:

- **CSS Styling**: Responsive design with dark/light theme support
- **JavaScript Functions**: Client-side functionality like theme deletion
- **HTML Templates**: Common header templates with project links and branding

Sources: [config.py:138-146](), [tools/assets.py:14-50](), [tools/assets.py:52-73]()

## Interface Integration Points

### Model Weight Management

Both inference interfaces implement dynamic model switching:

```mermaid
graph TB
    subgraph "Model Weight Flow"
        UserSelection["User Model Selection<br/>SoVITS_dropdown, GPT_dropdown"]
        WeightValidation["Weight Path Validation<br/>name2sovits_path, name2gpt_path"]
        ModelLoading["Model Loading Functions<br/>change_sovits_weights()<br/>change_gpt_weights()"]
        StateUpdate["UI State Updates<br/>Language choices, visibility"]
        PersistState["Persist to weight.json"]
    end
    
    subgraph "Configuration Sources"
        ConfigChoices["get_weights_names()<br/>Scan weight directories"]
        PretrainedPaths["pretrained_sovits_name<br/>pretrained_gpt_name"]
        UserWeights["User-trained weights<br/>SoVITS_weight_root<br/>GPT_weight_root"]
    end
    
    UserSelection --> WeightValidation
    WeightValidation --> ModelLoading
    ModelLoading --> StateUpdate
    StateUpdate --> PersistState
    
    ConfigChoices --> UserSelection
    PretrainedPaths --> ConfigChoices
    UserWeights --> ConfigChoices
```

Sources: [GPT_SoVITS/inference_webui.py:229-368](), [GPT_SoVITS/inference_webui_fast.py:233-298](), [config.py:86-113]()

### Internationalization Support

All web interfaces support multiple languages through the `tools/i18n` system:

- **Language Detection**: Automatic detection from system locale or command line arguments
- **Dynamic Text**: All UI text uses `i18n()` function calls for translation
- **Supported Languages**: Multiple languages with fallback to Auto-detection

The language system is initialized in each interface with:
```python
language = os.environ.get("language", "Auto")
language = sys.argv[-1] if sys.argv[-1] in scan_language_list() else language
i18n = I18nAuto(language=language)
```

Sources: [GPT_SoVITS/inference_webui.py:129-131](), [webui.py:66-68](), [tools/i18n/i18n.py]()

## Deployment and Access

The web interfaces are designed for both local and remote access:

- **Local Development**: Interfaces bind to `0.0.0.0` for network access
- **Shared Access**: Optional sharing through Gradio's sharing mechanism controlled by `is_share` environment variable
- **Process Isolation**: Each interface runs as an independent process for stability
- **Resource Management**: GPU assignment and memory management through environment variables

The main orchestration interface can launch and manage all other interfaces as needed, providing a unified entry point for the GPT-SoVITS system while maintaining modularity and independence of individual components.

Sources: [webui.py:332-364](), [GPT_SoVITS/inference_webui.py:84-90](), [GPT_SoVITS/inference_webui_fast.py:45-52]()

---

# Page: Main WebUI

# Main WebUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api.py](api.py)
- [config.py](config.py)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)
- [webui.py](webui.py)

</details>



## Purpose and Scope

The Main WebUI (`webui.py`) is the central orchestration interface for GPT-SoVITS, providing unified access to data preparation, model training, and system management. It serves as a process manager that spawns and controls various sub-tools and training processes. This interface is designed for users preparing datasets and training custom voice models.

For interactive TTS generation after training, see [Inference WebUI](#3.2). For programmatic access to trained models, see [REST API](#3.3). For dataset annotation specifically, see [Audio Annotation and Management](#5.4).

---

## Architecture Overview

The Main WebUI is implemented as a Gradio application that manages multiple subprocess-based tools and training pipelines. It provides tab-based organization for different workflow stages and maintains global process state for resource coordination.

### System Organization

```mermaid
graph TB
    subgraph "Main WebUI Process (webui.py)"
        GradioApp["Gradio Application<br/>gr.Blocks"]
        ProcessMgr["Process Manager<br/>Global Variables:<br/>p_label, p_uvr5, p_asr<br/>p_train_GPT, p_train_SoVITS"]
        ConfigMgr["Configuration Manager<br/>version, exp_name<br/>GPU settings"]
    end
    
    subgraph "Tab 0: Data Preparation Tools"
        UVR5Tab["0a: UVR5 WebUI<br/>change_uvr5()"]
        SlicerTab["0b: Audio Slicer<br/>open_slice()"]
        ASRTab["0c: ASR Tool<br/>open_asr()"]
        LabelTab["0d: Annotation Tool<br/>change_label()"]
        DenoiseTab["0bb: Denoise Tool<br/>open_denoise()"]
    end
    
    subgraph "Tab 1: Training Pipeline"
        DatasetFormat["1A: Dataset Formatting<br/>1Aa: open1a() - BERT<br/>1Ab: open1b() - SSL<br/>1Ac: open1c() - Semantic<br/>1Aabc: open1abc() - Combined"]
        Training["1B: Model Training<br/>1Ba: open1Ba() - SoVITS<br/>1Bb: open1Bb() - GPT"]
        VersionSelect["Version Selection<br/>switch_version()"]
    end
    
    subgraph "Spawned Subprocesses"
        UVR5Proc["tools/uvr5/webui.py<br/>Popen"]
        SubfixProc["tools/subfix_webui.py<br/>Popen"]
        InferProc["inference_webui.py<br/>Popen"]
        TrainProcs["s1_train.py<br/>s2_train.py<br/>Popen"]
        DataProcs["1-get-text.py<br/>2-get-hubert-wav32k.py<br/>3-get-semantic.py<br/>Popen"]
    end
    
    GradioApp --> ProcessMgr
    GradioApp --> ConfigMgr
    GradioApp --> UVR5Tab
    GradioApp --> SlicerTab
    GradioApp --> ASRTab
    GradioApp --> LabelTab
    GradioApp --> DatasetFormat
    GradioApp --> Training
    
    ConfigMgr --> VersionSelect
    
    UVR5Tab --> UVR5Proc
    LabelTab --> SubfixProc
    DatasetFormat --> DataProcs
    Training --> TrainProcs
    Training --> InferProc
    
    ProcessMgr --> UVR5Proc
    ProcessMgr --> SubfixProc
    ProcessMgr --> InferProc
    ProcessMgr --> TrainProcs
    ProcessMgr --> DataProcs
```

**Sources:** [webui.py:1-100](), [webui.py:1305-1475]()

---

## Process Management System

The Main WebUI maintains global process references and provides lifecycle management for all spawned subprocesses. This prevents resource conflicts and allows proper cleanup.

### Process State Management

```mermaid
graph LR
    subgraph "Global Process Variables"
        p_label["p_label<br/>Annotation WebUI"]
        p_uvr5["p_uvr5<br/>UVR5 WebUI"]
        p_asr["p_asr<br/>ASR Process"]
        p_denoise["p_denoise<br/>Denoise Process"]
        p_tts_inference["p_tts_inference<br/>Inference WebUI"]
        p_train_SoVITS["p_train_SoVITS<br/>SoVITS Training"]
        p_train_GPT["p_train_GPT<br/>GPT Training"]
        ps_slice["ps_slice[]<br/>Slicer Processes"]
        ps1a["ps1a[]<br/>Text Processing"]
        ps1b["ps1b[]<br/>SSL Extraction"]
        ps1c["ps1c[]<br/>Semantic Extraction"]
        ps1abc["ps1abc[]<br/>Combined Pipeline"]
    end
    
    subgraph "Process Control Functions"
        OpenFuncs["open_xxx()<br/>Spawn subprocess.Popen<br/>Update UI state"]
        CloseFuncs["close_xxx()<br/>kill_process(pid)<br/>Set to None"]
        StatusCheck["Check if None<br/>before spawning"]
    end
    
    OpenFuncs --> p_label
    OpenFuncs --> p_uvr5
    OpenFuncs --> p_train_SoVITS
    CloseFuncs --> p_label
    CloseFuncs --> p_uvr5
    StatusCheck --> OpenFuncs
```

**Key Process Management Functions:**

| Function | Purpose | Process Variable | Lines |
|----------|---------|-----------------|-------|
| `change_label()` | Toggle annotation WebUI | `p_label` | [webui.py:270-295]() |
| `change_uvr5()` | Toggle UVR5 separation UI | `p_uvr5` | [webui.py:301-325]() |
| `change_tts_inference()` | Toggle inference WebUI | `p_tts_inference` | [webui.py:331-363]() |
| `open_asr()` / `close_asr()` | Control ASR process | `p_asr` | [webui.py:371-426]() |
| `open_denoise()` / `close_denoise()` | Control denoising | `p_denoise` | [webui.py:432-482]() |
| `open_slice()` / `close_slice()` | Control audio slicing | `ps_slice` | [webui.py:682-773]() |
| `open1Ba()` / `close1Ba()` | Control SoVITS training | `p_train_SoVITS` | [webui.py:489-583]() |
| `open1Bb()` / `close1Bb()` | Control GPT training | `p_train_GPT` | [webui.py:590-675]() |

### Process Lifecycle Pattern

All process management follows a consistent pattern:

```mermaid
stateDiagram-v2
    [*] --> Idle: Process = None
    Idle --> CheckRunning: User clicks "Open"
    CheckRunning --> BuildCommand: Process is None
    CheckRunning --> ShowOccupied: Process exists
    BuildCommand --> SetEnvironment: Set env vars
    SetEnvironment --> SpawnProcess: subprocess.Popen()
    SpawnProcess --> Running: Process assigned
    Running --> UpdateUI: Show "Close" button
    UpdateUI --> WaitCompletion: process.wait()
    WaitCompletion --> Cleanup: Set to None
    Cleanup --> [*]
    
    Running --> KillSignal: User clicks "Close"
    KillSignal --> KillTree: kill_process()
    KillTree --> Cleanup
    
    ShowOccupied --> CheckRunning
```

**Kill Process Implementation:**

```mermaid
graph TB
    KillFunc["kill_process(pid, name)"]
    PlatformCheck{Platform?}
    WindowsKill["taskkill /t /f /pid"]
    UnixKill["kill_proc_tree(pid)<br/>psutil.Process<br/>SIGTERM children<br/>SIGTERM parent"]
    
    KillFunc --> PlatformCheck
    PlatformCheck -->|Windows| WindowsKill
    PlatformCheck -->|Linux/Mac| UnixKill
```

**Sources:** [webui.py:204-265](), [webui.py:211-241]()

---

## Data Preparation Tools (Tab 0)

Tab 0 provides access to four preprocessing tools that prepare raw audio and text for training. Each tool runs as an independent subprocess.

### Tool Architecture

```mermaid
graph TB
    subgraph "0a: UVR5 Vocal Separation"
        UVR5Input["Input: Mixed audio"]
        UVR5Cmd["tools/uvr5/webui.py<br/>Port: webui_port_uvr5"]
        UVR5Output["Output: Isolated vocals"]
    end
    
    subgraph "0b: Audio Slicer"
        SliceInput["Input: Long audio file/dir"]
        SliceParams["Parameters:<br/>threshold, min_length<br/>min_interval, hop_size<br/>max_sil_kept, max, alpha"]
        SliceCmd["tools/slice_audio.py<br/>n_parts parallel processes"]
        SliceOutput["Output: Segmented clips"]
    end
    
    subgraph "0c: ASR Tool"
        ASRInput["Input: Audio directory"]
        ASRModel["ASR Model Selection:<br/>FunASR (Chinese/Cantonese)<br/>Faster Whisper (Multi-lang)"]
        ASRCmd["tools/asr/[model_path]<br/>Dynamic based on selection"]
        ASROutput["Output: .list file<br/>wav|speaker|lang|text"]
    end
    
    subgraph "0d: Annotation Tool"
        LabelInput["Input: .list file path"]
        LabelCmd["tools/subfix_webui.py<br/>--load_list<br/>Port: webui_port_subfix"]
        LabelOutput["Output: Corrected .list"]
    end
    
    UVR5Input --> UVR5Cmd --> UVR5Output
    SliceInput --> SliceParams --> SliceCmd --> SliceOutput
    ASRInput --> ASRModel --> ASRCmd --> ASROutput
    LabelInput --> LabelCmd --> LabelOutput
    
    UVR5Output -.->|Pipeline| SliceInput
    SliceOutput -.->|Pipeline| ASRInput
    ASROutput -.->|Pipeline| LabelInput
```

### ASR Model Selection Logic

The ASR tool dynamically selects appropriate models based on user choice:

```mermaid
graph LR
    ASRSelect["asr_model dropdown"]
    ASRDict["asr_dict configuration<br/>from tools/asr/config.py"]
    
    ModelPath["Model path:<br/>asr_dict[model]['path']"]
    LangChoices["Language choices:<br/>asr_dict[model]['lang']"]
    SizeChoices["Size choices:<br/>asr_dict[model]['size']"]
    PrecisionChoices["Precision choices:<br/>asr_dict[model]['precision']"]
    
    ASRSelect --> ASRDict
    ASRDict --> ModelPath
    ASRDict --> LangChoices
    ASRDict --> SizeChoices
    ASRDict --> PrecisionChoices
    
    ModelPath --> ExecuteCmd["Execute:<br/>python tools/asr/[path]<br/>-i input -o output<br/>-s size -l lang -p precision"]
```

**Dynamic UI Updates:**

- `change_lang_choices()`: Updates available languages when model changes
- `change_size_choices()`: Updates available model sizes
- `change_precision_choices()`: Auto-selects precision based on GPU memory and `is_half`

**Sources:** [webui.py:1315-1475](), [webui.py:371-414](), [webui.py:1434-1454]()

---

## Training Pipeline (Tab 1)

Tab 1 orchestrates the complete training workflow from dataset formatting through model training. It consists of two main sections: dataset preparation (1A) and model training (1B).

### Dataset Formatting Pipeline (1A)

The dataset formatting stage consists of three sequential feature extraction steps that can be run individually or as a combined pipeline.

```mermaid
graph TB
    subgraph "Input Configuration"
        ExpName["exp_name<br/>Experiment identifier"]
        InpText["inp_text<br/>.list file path"]
        InpWavDir["inp_wav_dir<br/>Audio directory"]
    end
    
    subgraph "1Aa: Text & BERT Features"
        Step1aCmd["GPT_SoVITS/prepare_datasets/<br/>1-get-text.py"]
        Step1aEnv["Environment:<br/>inp_text, inp_wav_dir<br/>opt_dir=logs/exp_name<br/>bert_pretrained_dir<br/>GPU assignment"]
        Step1aOut["Output:<br/>2-name2text.txt<br/>3-bert/ directory"]
        Step1aGPU["Multi-GPU parallel:<br/>Split by gpu_numbers1a<br/>Merge outputs"]
    end
    
    subgraph "1Ab: SSL Features"
        Step1bCmd["GPT_SoVITS/prepare_datasets/<br/>2-get-hubert-wav32k.py"]
        Step1bEnv["Environment:<br/>cnhubert_base_dir<br/>sv_path (if v2Pro)<br/>GPU assignment"]
        Step1bOut["Output:<br/>4-cnhubert/ directory<br/>5-wav32k/ directory<br/>7-sv/ (if v2Pro)"]
        Step1bSV["v2Pro Additional:<br/>2-get-sv.py<br/>Speaker embeddings"]
    end
    
    subgraph "1Ac: Semantic Tokens"
        Step1cCmd["GPT_SoVITS/prepare_datasets/<br/>3-get-semantic.py"]
        Step1cEnv["Environment:<br/>pretrained_s2G_path<br/>s2config_path<br/>GPU assignment"]
        Step1cOut["Output:<br/>6-name2semantic.tsv"]
        Step1cGPU["Multi-GPU parallel:<br/>Merge semantic outputs"]
    end
    
    subgraph "1Aabc: Combined Pipeline"
        ABCSeq["Sequential execution:<br/>1a → 1b → 1c"]
        ABCCheck["File existence checks:<br/>Skip if already exists"]
        ABCProgress["Progress tracking:<br/>'1A-Doing'<br/>'1A-Done, 1B-Doing'<br/>'All Done'"]
    end
    
    ExpName --> Step1aEnv
    InpText --> Step1aEnv
    InpWavDir --> Step1aEnv
    
    Step1aEnv --> Step1aGPU
    Step1aGPU --> Step1aCmd
    Step1aCmd --> Step1aOut
    
    Step1aOut --> Step1bEnv
    Step1bEnv --> Step1bCmd
    Step1bCmd --> Step1bOut
    Step1bOut --> Step1bSV
    
    Step1bOut --> Step1cEnv
    Step1cEnv --> Step1cGPU
    Step1cGPU --> Step1cCmd
    Step1cCmd --> Step1cOut
    
    Step1aCmd -.->|Sequential| ABCSeq
    Step1bCmd -.->|Sequential| ABCSeq
    Step1cCmd -.->|Sequential| ABCSeq
    ABCSeq --> ABCCheck
    ABCCheck --> ABCProgress
```

**Process Management Pattern:**

Each feature extraction step (`open1a`, `open1b`, `open1c`) follows this pattern:

1. Check if process list is empty (`ps1a == []`, etc.)
2. Build configuration dictionary with paths and GPU assignments
3. Parse GPU string (e.g., "0-1-2") to create parallel processes
4. Set environment variables for each process
5. Spawn `subprocess.Popen` for each GPU
6. Wait for all processes to complete
7. Merge output files if split across GPUs
8. Clear process list

**Combined Pipeline (`open1abc`):**

The combined pipeline function executes all three steps sequentially with smart skipping:
- Checks if `2-name2text.txt` exists before running 1a
- Checks if `6-name2semantic.tsv` exists before running 1c
- Always runs 1b (SSL extraction)
- Handles v2Pro additional SV extraction
- Provides progress updates through UI

**Sources:** [webui.py:780-862](), [webui.py:870-953](), [webui.py:960-1039](), [webui.py:1046-1261]()

### Model Training Pipeline (1B)

After dataset formatting, models are trained using the extracted features.

```mermaid
graph TB
    subgraph "Training Configuration"
        ConfigCommon["Common Parameters:<br/>exp_name<br/>batch_size, total_epoch<br/>save_every_epoch<br/>if_save_latest<br/>if_save_every_weights<br/>gpu_numbers"]
        VersionConfig["Version-specific:<br/>v1/v2: standard<br/>v3/v4: LoRA training<br/>v2Pro: with SV model"]
    end
    
    subgraph "1Ba: SoVITS Training"
        SoVITSConfig["Configuration:<br/>s2.json / s2v2Pro.json<br/>Update: batch_size, epochs<br/>pretrained_s2G, pretrained_s2D<br/>text_low_lr_rate<br/>grad_ckpt, lora_rank"]
        SoVITSScript["Training Script:<br/>v1/v2/v2Pro: s2_train.py<br/>v3/v4: s2_train_v3_lora.py"]
        SoVITSOut["Output Directory:<br/>logs/exp_name/logs_s2_[version]<br/>Checkpoints saved to:<br/>SoVITS_weights_[version]/"]
    end
    
    subgraph "1Bb: GPT Training"
        GPTConfig["Configuration:<br/>s1longer.yaml (v1)<br/>s1longer-v2.yaml (v2+)<br/>Update: batch_size, epochs<br/>pretrained_s1<br/>if_dpo"]
        GPTScript["Training Script:<br/>s1_train.py<br/>All versions"]
        GPTOut["Output Directory:<br/>logs/exp_name/logs_s1_[version]<br/>Checkpoints saved to:<br/>GPT_weights_[version]/"]
    end
    
    subgraph "Post-Training Updates"
        UpdateDropdowns["change_choices()<br/>Refresh model dropdowns<br/>in Inference UI"]
        SpawnInfer["Optional:<br/>Spawn inference_webui.py<br/>with trained models"]
    end
    
    ConfigCommon --> SoVITSConfig
    ConfigCommon --> GPTConfig
    VersionConfig --> SoVITSConfig
    VersionConfig --> GPTConfig
    
    SoVITSConfig --> SoVITSScript
    SoVITSScript --> SoVITSOut
    
    GPTConfig --> GPTScript
    GPTScript --> GPTOut
    
    SoVITSOut --> UpdateDropdowns
    GPTOut --> UpdateDropdowns
    UpdateDropdowns --> SpawnInfer
```

**Training Configuration Construction:**

Both training functions (`open1Ba` for SoVITS, `open1Bb` for GPT) follow this pattern:

1. Check if training process is None
2. Load base configuration (JSON for SoVITS, YAML for GPT)
3. Update configuration with user parameters
4. Adjust for half-precision (`is_half == False` halves batch size)
5. Set version-specific paths and parameters
6. Write temporary config to `TEMP/tmp_s1.yaml` or `TEMP/tmp_s2.json`
7. Build command with Python executable and config path
8. Spawn training process and wait for completion
9. Refresh model weight dropdowns
10. Clear process variable

**Version-Specific Training Differences:**

| Version | SoVITS Script | Config | Training Type | Notes |
|---------|--------------|--------|---------------|-------|
| v1/v2 | `s2_train.py` | `s2.json` | Standard | Full model training |
| v2Pro/ProPlus | `s2_train.py` | `s2v2Pro.json` | Standard + SV | Speaker verification integrated |
| v3 | `s2_train_v3_lora.py` | `s2.json` | LoRA | Efficient 8GB training |
| v4 | `s2_train_v3_lora.py` | `s2.json` | LoRA | Same as v3 |

**Sources:** [webui.py:489-583](), [webui.py:590-675]()

---

## Model Version Management

The Main WebUI provides unified version selection that configures all dependent paths and parameters.

### Version Switching Mechanism

```mermaid
graph TB
    VersionRadio["version_checkbox<br/>Radio button:<br/>v1, v2, v4<br/>v2Pro, v2ProPlus"]
    
    SwitchFunc["switch_version(version_)<br/>Update global 'version'<br/>Set os.environ['version']"]
    
    subgraph "Configuration Updates"
        PretrainedPaths["Pretrained Paths:<br/>pretrained_sovits_name[version]<br/>pretrained_gpt_name[version]"]
        BatchDefaults["Batch Size Defaults:<br/>v1/v2: mem // 2<br/>v3/v4: mem // 8"]
        EpochDefaults["Epoch Defaults:<br/>v1/v2: 8 epochs, save every 4<br/>v3/v4: 2 epochs, save every 1"]
        UIVisibility["UI Element Visibility:<br/>grad_ckpt: hidden for v3/v4<br/>lora_rank: visible for v3/v4"]
    end
    
    subgraph "Dependent Systems"
        DataPrep["Dataset Preparation:<br/>config file selection<br/>s2.json vs s2v2Pro.json"]
        Training["Training Scripts:<br/>s2_train.py vs<br/>s2_train_v3_lora.py"]
        Inference["Inference UI:<br/>Model version detection<br/>Vocoder selection"]
    end
    
    VersionRadio --> SwitchFunc
    SwitchFunc --> PretrainedPaths
    SwitchFunc --> BatchDefaults
    SwitchFunc --> EpochDefaults
    SwitchFunc --> UIVisibility
    
    PretrainedPaths --> DataPrep
    PretrainedPaths --> Training
    
    set_default["set_default()<br/>Called on version switch<br/>Recalculates resource defaults"]
    SwitchFunc --> set_default
    set_default --> BatchDefaults
    set_default --> EpochDefaults
```

**Version-Specific Resource Allocation:**

The `set_default()` function adjusts training parameters based on version and GPU memory:

```python
# Memory-based batch size calculation
if version not in v3v4set:  # v1, v2, v2Pro, v2ProPlus
    default_batch_size = minmem // 2
    default_sovits_epoch = 8
    default_sovits_save_every_epoch = 4
else:  # v3, v4
    default_batch_size = minmem // 8  # LoRA uses less memory
    default_sovits_epoch = 2
    default_sovits_save_every_epoch = 1
```

**Version Detection and Validation:**

On startup, the WebUI checks for pretrained model existence:

```mermaid
graph LR
    CheckFunc["check_pretrained_is_exist(version)"]
    
    ModelList["Required Models:<br/>s2G, s2D (SoVITS)<br/>s1 (GPT)<br/>chinese-roberta-wwm-ext-large<br/>chinese-hubert-base"]
    
    PathDict["pretrained_sovits_name[version]<br/>pretrained_gpt_name[version]"]
    
    Validation{All exist?}
    
    Warning["gr.Warning:<br/>Missing model for version"]
    Ready["Version ready"]
    
    CheckFunc --> ModelList
    ModelList --> PathDict
    PathDict --> Validation
    Validation -->|No| Warning
    Validation -->|Yes| Ready
```

**Sources:** [webui.py:104-139](), [webui.py:1264-1290](), [webui.py:167-189]()

---

## Configuration and Resource Management

The Main WebUI integrates with `config.py` for system-wide settings and manages GPU resources.

### Configuration Integration

```mermaid
graph TB
    subgraph "config.py Imports"
        GPUConfig["GPU_INDEX, GPU_INFOS<br/>IS_GPU, infer_device<br/>is_half, memset"]
        PathConfig["exp_root<br/>python_exec<br/>pretrained paths"]
        PortConfig["webui_port_main<br/>webui_port_uvr5<br/>webui_port_infer_tts<br/>webui_port_subfix"]
        WeightConfig["SoVITS_weight_root<br/>GPT_weight_root<br/>get_weights_names()<br/>change_choices()"]
    end
    
    subgraph "Runtime Environment"
        EnvVars["os.environ settings:<br/>'version'<br/>'language'<br/>'TEMP'<br/>Model paths for spawned processes"]
        SitePath["site-packages users.pth:<br/>Add GPT_SoVITS paths<br/>to Python import system"]
    end
    
    subgraph "GPU Management"
        GPUSelect["GPU Selection:<br/>fix_gpu_number()<br/>fix_gpu_numbers()<br/>Validate against set_gpu_numbers"]
        MultiGPU["Multi-GPU Training:<br/>Parse 'gpu_numbers' string<br/>Split: '0-1-2' → [0, 1, 2]<br/>Spawn parallel processes"]
    end
    
    GPUConfig --> GPUSelect
    GPUConfig --> MultiGPU
    PathConfig --> EnvVars
    PortConfig --> EnvVars
    WeightConfig --> ModelDropdowns["Model Dropdowns:<br/>SoVITS_names<br/>GPT_names"]
```

**GPU Assignment Strategy:**

The WebUI uses two GPU selection mechanisms:

1. **Single GPU Selection:** For processes requiring one GPU (inference, denoise)
   - `fix_gpu_number(input)`: Validates and constrains to available GPUs
   - Falls back to `default_gpu_numbers` if invalid

2. **Multi-GPU Selection:** For parallel data processing and training
   - Format: "0-1-2" for GPUs 0, 1, and 2
   - Each GPU gets its own process
   - `_CUDA_VISIBLE_DEVICES` environment variable set per process

**Model Weight Discovery:**

The weight discovery system scans directories and provides dropdown choices:

```mermaid
graph LR
    ScanDirs["Scan Directories:<br/>SoVITS_weights*<br/>GPT_weights*"]
    
    FilterFiles["Filter by Extension:<br/>.pth for SoVITS<br/>.ckpt for GPT"]
    
    AddPretrained["Add Pretrained:<br/>name2sovits_path keys<br/>name2gpt_path keys"]
    
    SortFiles["custom_sort_key():<br/>Natural numeric sorting"]
    
    UpdateUI["Update Gradio Dropdowns:<br/>change_choices()"]
    
    ScanDirs --> FilterFiles
    FilterFiles --> AddPretrained
    AddPretrained --> SortFiles
    SortFiles --> UpdateUI
```

**Sources:** [webui.py:71-100](), [webui.py:145-161](), [webui.py:191-202](), [config.py:86-121]()

---

## Process Execution and Environment Setup

Each subprocess spawned by the Main WebUI follows a consistent execution pattern with careful environment configuration.

### Subprocess Command Construction

```mermaid
graph TB
    subgraph "Command Building Pattern"
        PythonExec["python_exec<br/>from config.py<br/>or sys.executable"]
        ScriptFlag["'-s' flag<br/>Silent mode"]
        ScriptPath["Script path:<br/>Relative to repo root"]
        Arguments["Arguments:<br/>--config<br/>Paths<br/>Parameters"]
    end
    
    subgraph "Environment Variables"
        ConfigEnv["Configuration:<br/>inp_text, inp_wav_dir<br/>exp_name, opt_dir"]
        ModelEnv["Model Paths:<br/>bert_pretrained_dir<br/>cnhubert_base_dir<br/>pretrained_s2G"]
        GPUEnv["GPU Assignment:<br/>_CUDA_VISIBLE_DEVICES<br/>Visible to subprocess only"]
        PrecisionEnv["Precision:<br/>is_half<br/>Affects model loading"]
    end
    
    subgraph "Execution Pattern"
        BuildCmd["Build command string:<br/>cmd = f'\"{python_exec}\" -s script.py'"]
        SetEnv["os.environ.update(config)<br/>Set before spawning"]
        SpawnProc["p = Popen(cmd, shell=True)<br/>Start subprocess"]
        WaitComplete["p.wait()<br/>Block until done"]
    end
    
    PythonExec --> BuildCmd
    ScriptFlag --> BuildCmd
    ScriptPath --> BuildCmd
    Arguments --> BuildCmd
    
    ConfigEnv --> SetEnv
    ModelEnv --> SetEnv
    GPUEnv --> SetEnv
    PrecisionEnv --> SetEnv
    
    BuildCmd --> SetEnv
    SetEnv --> SpawnProc
    SpawnProc --> WaitComplete
```

**Example: Feature Extraction Process Setup**

For `1-get-text.py` (BERT feature extraction):

1. **Configuration Dictionary:**
   ```python
   config = {
       "inp_text": inp_text,
       "inp_wav_dir": inp_wav_dir,
       "exp_name": exp_name,
       "opt_dir": f"{exp_root}/{exp_name}",
       "bert_pretrained_dir": bert_pretrained_dir,
       "i_part": "0",  # Process index
       "all_parts": "3",  # Total processes
       "_CUDA_VISIBLE_DEVICES": "1",  # GPU assignment
       "is_half": "True"
   }
   ```

2. **Environment Update:**
   ```python
   os.environ.update(config)
   ```

3. **Command Construction:**
   ```python
   cmd = '"%s" -s GPT_SoVITS/prepare_datasets/1-get-text.py' % python_exec
   ```

4. **Execution:**
   ```python
   p = Popen(cmd, shell=True)
   ps1a.append(p)  # Track process
   ```

**Training Process Configuration:**

Training processes receive configuration via temporary files instead of environment variables:

```mermaid
graph LR
    LoadBase["Load base config:<br/>s2.json or s1longer.yaml"]
    UpdateParams["Update with UI params:<br/>batch_size, epochs<br/>pretrained paths"]
    WriteTmp["Write to TEMP/:<br/>tmp_s2.json<br/>tmp_s1.yaml"]
    PassPath["Command line:<br/>--config tmp_s2.json"]
    
    LoadBase --> UpdateParams
    UpdateParams --> WriteTmp
    WriteTmp --> PassPath
```

**Sources:** [webui.py:808-811](), [webui.py:542-544](), [webui.py:636](), [webui.py:504-540]()

---

## UI Structure and State Management

The Main WebUI uses Gradio's component system with careful state management for process control.

### Gradio Application Structure

```mermaid
graph TB
    subgraph "Application Root"
        AppBlock["gr.Blocks:<br/>title='GPT-SoVITS WebUI'<br/>css=css, js=js"]
        TopHTML["gr.HTML:<br/>License notice<br/>top_html.format()"]
    end
    
    subgraph "Tab Structure"
        Tabs["gr.Tabs()"]
        Tab0["gr.TabItem:<br/>'0-前置数据集获取工具'"]
        Tab1["gr.TabItem:<br/>'1-GPT-SoVITS-TTS'"]
    end
    
    subgraph "Tab 0 Accordions"
        Acc0a["0a: UVR5<br/>open_uvr5, close_uvr5 buttons"]
        Acc0b["0b: Slicer<br/>Parameters + buttons"]
        Acc0c["0c: ASR<br/>Model selection + buttons"]
        Acc0d["0d: Annotation<br/>path_list + buttons"]
    end
    
    subgraph "Tab 1 Structure"
        ModelInfo["Accordion: 微调模型信息<br/>exp_name, gpu_info_box<br/>version_checkbox"]
        PretrainedPaths["Accordion: 预训练模型路径<br/>pretrained_s1, s2G, s2D"]
        Tab1A["TabItem: 1A-训练集格式化<br/>inp_text, inp_wav_dir<br/>Accordions: 1Aa, 1Ab, 1Ac, 1Aabc"]
        Tab1B["TabItem: 1B-训练<br/>1Ba: SoVITS<br/>1Bb: GPT"]
    end
    
    AppBlock --> TopHTML
    AppBlock --> Tabs
    Tabs --> Tab0
    Tabs --> Tab1
    
    Tab0 --> Acc0a
    Tab0 --> Acc0b
    Tab0 --> Acc0c
    Tab0 --> Acc0d
    
    Tab1 --> ModelInfo
    Tab1 --> PretrainedPaths
    Tab1 --> Tab1A
    Tab1 --> Tab1B
```

**Button State Management Pattern:**

Each process control uses paired buttons with visibility toggling:

```mermaid
stateDiagram-v2
    [*] --> ShowOpen: Initial state
    ShowOpen: Open button visible=True<br/>Close button visible=False
    ShowClose: Open button visible=False<br/>Close button visible=True
    
    ShowOpen --> ShowClose: Process spawned
    ShowClose --> ShowOpen: Process terminated
    
    ShowOpen --> ShowOccupied: Already running
    ShowOccupied --> ShowOpen: Check again
```

**Event Handlers:**

All button clicks use `.click()` handlers that yield multiple UI updates:

```python
button_open.click(
    open_function,
    [input1, input2, ...],  # Input components
    [info_box, button_open, button_close, output1, ...]  # Output components
)
```

**Update Dictionary Format:**

Functions yield update dictionaries to modify UI components:

```python
yield (
    "Process started",  # info_box text
    {"__type__": "update", "visible": False},  # Hide open button
    {"__type__": "update", "visible": True},   # Show close button
    {"__type__": "update", "value": result}    # Update output
)
```

**Sources:** [webui.py:1305-1650](), [webui.py:270-295](), [webui.py:545-571]()

---

## Internationalization Support

The Main WebUI supports multiple languages through the i18n system, with dynamic language selection.

### Language System Integration

```mermaid
graph TB
    LangArg["sys.argv[-1]<br/>Command line language"]
    ScanLang["scan_language_list()"]
    ValidateLang{Valid language?}
    SetEnv["os.environ['language']"]
    CreateI18n["i18n = I18nAuto(language)"]
    
    TranslateFuncs["i18n() function calls:<br/>i18n('进程已终止')<br/>i18n('GPU卡号以-分割')<br/>i18n('训练集格式化工具')"]
    
    ProcessNames["Process names:<br/>process_name_uvr5<br/>process_name_asr<br/>process_name_1a, 1b, 1c"]
    
    UILabels["All UI labels:<br/>Textbox labels<br/>Button values<br/>Tab titles"]
    
    LangArg --> ScanLang
    ScanLang --> ValidateLang
    ValidateLang -->|Yes| SetEnv
    ValidateLang -->|No| AutoSelect["language = 'Auto'"]
    AutoSelect --> SetEnv
    SetEnv --> CreateI18n
    
    CreateI18n --> TranslateFuncs
    TranslateFuncs --> ProcessNames
    TranslateFuncs --> UILabels
```

**Process Status Messages:**

The `process_info()` function translates status indicators:

| Indicator | Chinese Example | Function |
|-----------|----------------|----------|
| "opened" | "已开启" | Process started |
| "closed" | "已关闭" | Process terminated |
| "running" | "运行中" | Process executing |
| "occupy" | "占用中,需先终止才能开启下一次任务" | Cannot start (busy) |
| "finish" | "已完成" | Completed successfully |
| "failed" | "失败" | Execution failed |

**Sources:** [webui.py:64-68](), [webui.py:244-264](), [webui.py:267]()

---

## Integration Points

The Main WebUI serves as the central hub that integrates with all other system components.

### System Integration Map

```mermaid
graph TB
    subgraph "Main WebUI (webui.py)"
        CoreUI["Process Management<br/>Tab Organization<br/>Version Control"]
    end
    
    subgraph "Spawned Web Interfaces"
        UVR5UI["tools/uvr5/webui.py<br/>Port: 9873"]
        SubfixUI["tools/subfix_webui.py<br/>Port: 9871"]
        InferUI["inference_webui.py<br/>inference_webui_fast.py<br/>Port: 9872"]
    end
    
    subgraph "Data Processing Scripts"
        GetText["1-get-text.py<br/>BERT features"]
        GetHubert["2-get-hubert-wav32k.py<br/>SSL features"]
        GetSV["2-get-sv.py<br/>Speaker embeddings"]
        GetSemantic["3-get-semantic.py<br/>Semantic tokens"]
        SliceAudio["slice_audio.py<br/>Audio segmentation"]
        ASRScripts["tools/asr/*.py<br/>FunASR/Whisper"]
        Denoise["cmd-denoise.py<br/>Noise reduction"]
    end
    
    subgraph "Training Scripts"
        S1Train["s1_train.py<br/>GPT training"]
        S2Train["s2_train.py<br/>SoVITS v1/v2"]
        S2TrainLora["s2_train_v3_lora.py<br/>SoVITS v3/v4"]
    end
    
    subgraph "Configuration System"
        ConfigPy["config.py<br/>Global settings<br/>Path management<br/>GPU detection"]
        WeightMgmt["Weight directories:<br/>SoVITS_weights_*<br/>GPT_weights_*"]
        PretrainedMgmt["pretrained_models/<br/>Base models<br/>BERT, HuBERT"]
    end
    
    subgraph "Shared Utilities"
        MyUtils["tools/my_utils.py<br/>clean_path()<br/>check_for_existance()"]
        ProcessCkpt["process_ckpt.py<br/>Version detection<br/>Model loading"]
        I18nSystem["tools/i18n/<br/>Multi-language support"]
    end
    
    CoreUI -->|spawn| UVR5UI
    CoreUI -->|spawn| SubfixUI
    CoreUI -->|spawn| InferUI
    
    CoreUI -->|subprocess| GetText
    CoreUI -->|subprocess| GetHubert
    CoreUI -->|subprocess| GetSV
    CoreUI -->|subprocess| GetSemantic
    CoreUI -->|subprocess| SliceAudio
    CoreUI -->|subprocess| ASRScripts
    CoreUI -->|subprocess| Denoise
    
    CoreUI -->|subprocess| S1Train
    CoreUI -->|subprocess| S2Train
    CoreUI -->|subprocess| S2TrainLora
    
    CoreUI -->|import| ConfigPy
    CoreUI -->|import| MyUtils
    CoreUI -->|import| I18nSystem
    
    ConfigPy --> WeightMgmt
    ConfigPy --> PretrainedMgmt
    
    S1Train --> WeightMgmt
    S2Train --> WeightMgmt
    S2TrainLora --> WeightMgmt
```

**Port Allocation:**

| Interface | Port | Config Variable |
|-----------|------|----------------|
| Main WebUI | 9874 | `webui_port_main` |
| Inference WebUI | 9872 | `webui_port_infer_tts` |
| UVR5 WebUI | 9873 | `webui_port_uvr5` |
| Annotation WebUI | 9871 | `webui_port_subfix` |
| REST API | 9880 | `api_port` |

**Cross-Component Communication:**

1. **Model Weight Updates:** After training completes, `change_choices()` scans weight directories and updates inference UI dropdowns

2. **Environment Variable Passing:** Inference WebUI receives model paths via environment variables:
   ```python
   os.environ["gpt_path"] = gpt_path
   os.environ["sovits_path"] = sovits_path
   os.environ["cnhubert_base_path"] = cnhubert_base_path
   ```

3. **Temporary File Communication:** Training scripts receive configuration through temporary JSON/YAML files in `TEMP/`

4. **File-Based Output:** Data processing scripts write to experiment directory (`logs/exp_name/`), which training scripts read

**Sources:** [webui.py:331-363](), [config.py:140-146](), [webui.py:556-562]()

---

## Summary

The Main WebUI (`webui.py`) provides centralized orchestration for the entire GPT-SoVITS workflow through:

- **Process Management:** Global variables track spawned subprocesses, with consistent open/close patterns and resource cleanup
- **Tab-Based Organization:** Tab 0 for data preparation tools, Tab 1 for dataset formatting and training
- **Version Control:** Unified version selection adjusts paths, resource allocation, and training scripts
- **Multi-GPU Support:** Parallel process spawning for data preparation with GPU-specific environment configuration
- **Configuration Integration:** Deep integration with `config.py` for system-wide settings and model discovery
- **Subprocess Coordination:** Standardized command building, environment setup, and process lifecycle management

The Main WebUI is designed for training workflows. After models are trained, use the Inference WebUI for interactive generation or the REST API for programmatic access.

---

# Page: Inference WebUI

# Inference WebUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [tools/assets.py](tools/assets.py)

</details>



The Inference WebUI is a dedicated Gradio-based interface for TTS generation, separate from the comprehensive [Main WebUI](#3.1). It provides a streamlined experience focused exclusively on inference with trained GPT-SoVITS models. Users can upload reference audio, configure synthesis parameters, and generate speech without training capabilities.

This interface serves as the interactive frontend, while programmatic access is available via [REST API](#3.3). The underlying inference implementation is documented in [TTS Inference Process](#7.1).

## Overview and Architecture

GPT-SoVITS provides two inference WebUI implementations with different architectural philosophies:

### Architecture Comparison: Direct vs Pipeline

```mermaid
graph TB
    subgraph "inference_webui.py - Direct Implementation"
        IW1[gr.Blocks]
        IW1_Load[change_sovits_weights]
        IW1_GPT[change_gpt_weights]
        IW1_Infer[get_tts_wav]
        
        IW1_BERT[bert_model<br/>AutoModelForMaskedLM]
        IW1_SSL[ssl_model<br/>cnhubert.get_model]
        IW1_T2S[t2s_model<br/>Text2SemanticLightningModule]
        IW1_VITS[vq_model<br/>SynthesizerTrn/TrnV3]
        IW1_BigV[bigvgan_model<br/>BigVGAN.from_pretrained]
        IW1_HiFi[hifigan_model<br/>Generator]
        IW1_SV[sv_cn_model<br/>SV]
        
        IW1 --> IW1_Load
        IW1 --> IW1_GPT
        IW1 --> IW1_Infer
        
        IW1_Load --> IW1_VITS
        IW1_Load --> IW1_BigV
        IW1_Load --> IW1_HiFi
        IW1_Load --> IW1_SV
        
        IW1_GPT --> IW1_T2S
        
        IW1_Infer --> IW1_BERT
        IW1_Infer --> IW1_SSL
        IW1_Infer --> IW1_T2S
        IW1_Infer --> IW1_VITS
    end
    
    subgraph "inference_webui_fast.py - Pipeline Implementation"
        IW2[gr.Blocks]
        IW2_Load[change_sovits_weights]
        IW2_GPT[change_gpt_weights]
        IW2_Infer[inference]
        
        IW2_TTS[tts_pipeline<br/>TTS class]
        IW2_Config[tts_config<br/>TTS_Config]
        
        IW2 --> IW2_Load
        IW2 --> IW2_GPT
        IW2 --> IW2_Infer
        
        IW2_Load --> IW2_TTS
        IW2_GPT --> IW2_TTS
        IW2_Infer --> IW2_TTS
        
        IW2_TTS --> IW2_Config
        IW2_Config -.init_vits_weights.-> IW2_TTS
        IW2_Config -.init_t2s_weights.-> IW2_TTS
    end
```

**Sources:** [GPT_SoVITS/inference_webui.py:1-220](), [GPT_SoVITS/inference_webui_fast.py:1-148](), [TTS_infer_pack/TTS.py]()

**Implementation Selection Guide:**

| Aspect | inference_webui.py | inference_webui_fast.py |
|---|---|---|
| **Code organization** | Models loaded as global variables | Encapsulated in `TTS` class |
| **Inference logic** | Inline in `get_tts_wav()` [751-1001]() | Delegated to `tts_pipeline.run()` [198-199]() |
| **Model loading** | Manual `torch.load()` + `load_state_dict()` [281-342]() | `tts_pipeline.init_vits_weights()` [279]() |
| **Customization** | Direct access to all model operations | Limited by `TTS` API surface |
| **Maintenance** | Requires understanding full inference flow | Higher-level abstractions |
| **Use when** | Debugging, research, custom modifications | Production deployments, standard inference |
| **Code size** | ~1350 lines | ~520 lines |

The fast implementation is recommended for most users. The standard implementation provides lower-level access for advanced use cases requiring custom inference logic.

## Application Initialization

### Startup Configuration Flow

```mermaid
graph TB
    EnvVars[Environment Variables]
    WeightFile[weight.json file]
    
    EnvVars --> |os.environ.get| Version[version]
    EnvVars --> |os.environ.get| GPTPath[gpt_path]
    EnvVars --> |os.environ.get| SoVITSPath[sovits_path]
    EnvVars --> |os.environ.get| Port[infer_ttswebui]
    EnvVars --> |os.environ.get| IsHalf[is_half]
    EnvVars --> |os.environ.get| CNHubert[cnhubert_base_path]
    EnvVars --> |os.environ.get| BERT[bert_path]
    EnvVars --> |"_CUDA_VISIBLE_DEVICES"| DeviceEnv[CUDA_VISIBLE_DEVICES]
    
    WeightFile --> |json.load| WeightData[weight_data dict]
    WeightData --> |"GPT[version]"| DefaultGPT[Fallback GPT path]
    WeightData --> |"SoVITS[version]"| DefaultSoVITS[Fallback SoVITS path]
    
    GPTPath --> |Priority 1| FinalGPT[Final gpt_path]
    DefaultGPT --> |Priority 2| FinalGPT
    
    SoVITSPath --> |Priority 1| FinalSoVITS[Final sovits_path]
    DefaultSoVITS --> |Priority 2| FinalSoVITS
    
    Version --> |Determines| DictLanguage[dict_language_v1 or v2]
    
    IsHalf --> |torch.cuda.is_available| Precision{FP16 or FP32}
    Precision --> |True| HalfMode[.half and dtype=float16]
    Precision --> |False| FullMode[dtype=float32]
    
    CNHubert --> |AutoModelForMaskedLM| BERTLoad[bert_model loading]
    BERT --> |cnhubert.get_model| SSLLoad[ssl_model loading]
    
    FinalGPT --> |change_gpt_weights| GPTInit[t2s_model initialized]
    FinalSoVITS --> |change_sovits_weights| SoVITSInit[vq_model initialized]
    
    Port --> |app.queue.launch| GradioServer["Gradio server<br/>0.0.0.0:9872"]
```

**Sources:** [GPT_SoVITS/inference_webui.py:45-92](), [GPT_SoVITS/inference_webui.py:163-169](), [GPT_SoVITS/inference_webui_fast.py:45-148]()

**Configuration Priority:**
1. Environment variables (highest)
2. `weight.json` persisted paths
3. Default values from `get_weights_names()` scan

**Key Initialization Steps:**
- `set_high_priority()` [12-22](): Sets process priority on Windows
- `get_weights_names()` [49](): Scans `GPT_weights/` and `SoVITS_weights/` directories
- `change_gpt_weights(gpt_path)` [376-398](): Loads GPT checkpoint
- `change_sovits_weights(sovits_path)` [229-368](): Loads SoVITS model and initializes vocoders

### Model Loading on Startup

```mermaid
graph LR
    Start[Application Start] --> GetWeights["get_weights_names()"]
    GetWeights --> ScanGPT["Scan GPT_weights/"]
    GetWeights --> ScanSoVITS["Scan SoVITS_weights/"]
    
    ScanGPT --> GPTList[GPT_names list]
    ScanSoVITS --> SoVITSList[SoVITS_names list]
    
    GPTList --> LoadGPT["change_gpt_weights()"]
    SoVITSList --> LoadSoVITS["change_sovits_weights()"]
    
    LoadGPT --> GPTModel[t2s_model loaded]
    LoadSoVITS --> SoVITSModel[vq_model loaded]
    LoadSoVITS --> VocInit["Initialize vocoder<br/>if V3/V4"]
    
    GPTModel --> Ready[WebUI Ready]
    SoVITSModel --> Ready
    VocInit --> Ready
```

**Sources:** [GPT_SoVITS/inference_webui.py:376-400](), [GPT_SoVITS/inference_webui_fast.py:125-148](), [config.py]()

## Gradio Interface Structure

### Main Interface Layout

The Gradio interface is organized into four main sections:

```mermaid
graph TB
    subgraph "Model Selection Section"
        GPT_DD[GPT_dropdown<br/>GPT Model Selection]
        SoVITS_DD[SoVITS_dropdown<br/>SoVITS Model Selection]
        Refresh[refresh_button]
    end
    
    subgraph "Reference Audio Section"
        RefAudio[inp_ref<br/>Upload 3-10s audio]
        PromptText[prompt_text<br/>Transcription]
        PromptLang[prompt_language<br/>Language selector]
        RefFree[ref_text_free<br/>No-prompt mode]
        InpRefs[inp_refs<br/>Multiple references]
        SampleSteps[sample_steps<br/>V3/V4 only]
    end
    
    subgraph "Target Text Section"
        Text[text<br/>Synthesis text]
        TextLang[text_language<br/>Target language]
        HowToCut[how_to_cut<br/>Segmentation method]
        Speed[speed slider]
        Freeze[if_freeze<br/>Cache results]
    end
    
    subgraph "Inference Parameters"
        TopK[top_k slider<br/>1-100]
        TopP[top_p slider<br/>0-1]
        Temp[temperature slider<br/>0-1]
        Pause[pause_second_slider<br/>0.1-0.5]
    end
    
    subgraph "Output"
        InfButton[inference_button<br/>Generate Speech]
        Output[output<br/>Audio player]
    end
    
    GPT_DD --> |change| ChangeGPT[change_gpt_weights]
    SoVITS_DD --> |change| ChangeSoVITS[change_sovits_weights]
    Refresh --> |click| UpdateChoices[change_choices]
    
    InfButton --> |click| GetTTS[get_tts_wav]
    
    GetTTS --> Output
```

**Sources:** [GPT_SoVITS/inference_webui.py:1134-1327](), [GPT_SoVITS/inference_webui_fast.py:306-480]()

### Interface Component Details

| Component | Type | Purpose | Key Parameters |
|---|---|---|---|
| `GPT_dropdown` | Dropdown | Select GPT checkpoint | Sorted by `custom_sort_key()` |
| `SoVITS_dropdown` | Dropdown | Select SoVITS checkpoint | Auto-updates language options |
| `inp_ref` | Audio | Upload reference audio | 3-10 second range enforced |
| `prompt_text` | Textbox | Reference audio transcript | Lines: 5, validates in inference |
| `ref_text_free` | Checkbox | Enable no-prompt mode | Disabled for V3/V4 models |
| `inp_refs` | File | Multiple reference audios | Hidden for V3/V4, average fusion |
| `text` | Textbox | Target synthesis text | Lines: 26, supports newlines |
| `how_to_cut` | Dropdown | Text segmentation method | 6 options from `cut1`-`cut5` |
| `sample_steps` | Radio | CFM sampling steps V3/V4 | V3: [4,8,16,32,64,128], V4: [4,8,16,32] |
| `if_sr_Checkbox` | Checkbox | Super-resolution 24→48kHz | V3 only, optional |

## Model Loading and Switching

### SoVITS Model Loading Process

```mermaid
graph TB
    Input["User selects SoVITS model<br/>SoVITS_dropdown.change()"]
    
    Input --> ParsePath["Parse model path<br/>Handle name2sovits_path"]
    ParsePath --> GetVersion["get_sovits_version_from_path_fast()"]
    
    GetVersion --> CheckHash["Check file hash<br/>against hash_pretrained_dict"]
    GetVersion --> CheckHead["Read first 2 bytes<br/>head2version mapping"]
    GetVersion --> CheckSize["File size heuristic<br/>v1<82MB, v2<700MB, v3>700MB"]
    
    CheckHash --> VersionInfo["version, model_version, if_lora_v3"]
    CheckHead --> VersionInfo
    CheckSize --> VersionInfo
    
    VersionInfo --> LoRACheck{if_lora_v3?}
    LoRACheck --> |Yes| CheckBase["Check pretrained base<br/>is_exist_s2gv3/v4"]
    LoRACheck --> |No| LoadModel
    
    CheckBase --> |Missing| Error[Raise FileExistsError]
    CheckBase --> |OK| LoadBase["Load pretrained base<br/>path_sovits_v3/v4"]
    
    LoadBase --> ApplyLoRA["Apply LoRA<br/>LoraConfig + merge_and_unload()"]
    ApplyLoRA --> LoadModel
    
    LoadModel[Load Model] --> SelectArch{model_version?}
    SelectArch --> |v1/v2/v2Pro| InitV2["SynthesizerTrn"]
    SelectArch --> |v3/v4| InitV3["SynthesizerTrnV3"]
    
    InitV2 --> LoadWeights["load_state_dict()"]
    InitV3 --> LoadWeights
    
    LoadWeights --> InitVocoder{model_version?}
    InitVocoder --> |v3| InitBigVGAN["init_bigvgan()"]
    InitVocoder --> |v4| InitHiFiGAN["init_hifigan()"]
    InitVocoder --> |v2Pro/Plus| InitSV["init_sv_cn()"]
    InitVocoder --> |v1/v2| NoVocoder["Integrated vocoder"]
    
    InitBigVGAN --> UpdateUI
    InitHiFiGAN --> UpdateUI
    InitSV --> UpdateUI
    NoVocoder --> UpdateUI
    
    UpdateUI["Update UI elements<br/>Language options<br/>Visibility toggles"]
    UpdateUI --> SaveWeight["Save to weight.json"]
```

**Sources:** [GPT_SoVITS/inference_webui.py:229-368](), [GPT_SoVITS/process_ckpt.py:100-139]()

Key functions:
- **`change_sovits_weights(sovits_path)`** [inference_webui.py:229-368](): Main orchestrator
- **`get_sovits_version_from_path_fast()`** [process_ckpt.py:100-126](): Determines version via hash/header/size
- **`load_sovits_new()`** [process_ckpt.py:129-138](): Handles custom header format

### Version Detection Strategy

| Method | Check | Version Result |
|---|---|---|
| Hash lookup | First 8KB MD5 hash | Exact pretrained model identification |
| Header bytes | First 2 bytes | `b"03"`→v3 LoRA, `b"04"`→v4 LoRA, `b"05"`→v2Pro |
| File size | Total bytes | <82MB→v1, <700MB→v2, >700MB→v3 |

**Sources:** [GPT_SoVITS/process_ckpt.py:72-126]()

### GPT Model Loading

```mermaid
graph TB
    Select["User selects GPT model<br/>GPT_dropdown.change()"]
    
    Select --> ParseGPT["Parse path<br/>name2gpt_path"]
    ParseGPT --> LoadCkpt["torch.load(gpt_path)"]
    
    LoadCkpt --> ExtractConfig["config = dict_s1['config']"]
    LoadCkpt --> ExtractWeights["weight = dict_s1['weight']"]
    
    ExtractConfig --> MaxSec["max_sec = config['data']['max_sec']"]
    ExtractConfig --> InitModel["Text2SemanticLightningModule"]
    
    InitModel --> LoadState["t2s_model.load_state_dict()"]
    ExtractWeights --> LoadState
    
    LoadState --> SetEval["t2s_model.eval()"]
    SetEval --> ToDevice["Move to device<br/>Apply half precision"]
    
    ToDevice --> SaveJSON["Update weight.json"]
```

**Sources:** [GPT_SoVITS/inference_webui.py:376-398](), [GPT_SoVITS/inference_webui_fast.py:300-304]()

The GPT model uses a checkpoint dictionary with:
- `config`: Training configuration including `max_sec` duration limit
- `weight`: Model state dictionary

## Inference Process

### End-to-End TTS Generation Flow

```mermaid
graph TB
    Start[inference_button.click] --> Validate{Validate inputs}
    Validate --> |Missing ref| WarnRef["gr.Warning: Upload reference"]
    Validate --> |Missing text| WarnText["gr.Warning: Enter text"]
    Validate --> |OK| Process
    
    Process[Process Inputs] --> CheckRefFree{ref_text_free?}
    CheckRefFree --> |No| LoadRef["Load reference audio<br/>librosa.load(16kHz)"]
    CheckRefFree --> |Yes| SkipRef["Skip reference processing"]
    
    LoadRef --> ValidateLen{"3s < duration < 10s?"}
    ValidateLen --> |No| Error["gr.Warning: Invalid duration"]
    ValidateLen --> |Yes| ExtractSSL["Extract SSL features<br/>ssl_model.model()"]
    
    ExtractSSL --> ExtractVQ["VQ encode<br/>vq_model.extract_latent()"]
    ExtractVQ --> PromptSem["prompt_semantic codes"]
    
    PromptSem --> CutText[Text Segmentation]
    SkipRef --> CutText
    
    CutText --> CutMethod{how_to_cut?}
    CutMethod --> |"不切"| NoCut["No segmentation"]
    CutMethod --> |"凑四句一切"| Cut1["cut1(): 4 sentences"]
    CutMethod --> |"凑50字一切"| Cut2["cut2(): 50 chars"]
    CutMethod --> |"按中文句号。切"| Cut3["cut3(): Chinese period"]
    CutMethod --> |"按英文句号.切"| Cut4["cut4(): English period"]
    CutMethod --> |"按标点符号切"| Cut5["cut5(): All punctuation"]
    
    NoCut --> IterateSegments
    Cut1 --> IterateSegments
    Cut2 --> IterateSegments
    Cut3 --> IterateSegments
    Cut4 --> IterateSegments
    Cut5 --> IterateSegments
    
    IterateSegments[For each segment] --> ProcessText["get_phones_and_bert()"]
    
    ProcessText --> LangSeg["LangSegmenter.getTexts()"]
    LangSeg --> CleanText["clean_text_inf()"]
    CleanText --> GetBERT["get_bert_inf()<br/>Chinese only"]
    
    GetBERT --> T2SInfer["t2s_model.infer_panel()"]
    T2SInfer --> SemTokens["Semantic tokens"]
    
    SemTokens --> CheckCache{if_freeze<br/>and cached?}
    CheckCache --> |Yes| UseCached["Use cached semantic"]
    CheckCache --> |No| GenerateNew["Generate new semantic"]
    
    UseCached --> DecodeStage
    GenerateNew --> DecodeStage
    
    DecodeStage{model_version?}
    DecodeStage --> |v1/v2/v2Pro| DecodeV2["vq_model.decode()<br/>Direct synthesis"]
    DecodeStage --> |v3/v4| DecodeV3V4["CFM inference loop"]
    
    DecodeV2 --> CheckSV{v2Pro/Plus?}
    CheckSV --> |Yes| WithSV["With sv_emb parameter"]
    CheckSV --> |No| WithoutSV["Without sv_emb"]
    
    WithSV --> Audio
    WithoutSV --> Audio
    
    DecodeV3V4 --> EncPrepare["vq_model.decode_encp()<br/>Prepare features"]
    EncPrepare --> RefMel["Compute reference mel"]
    RefMel --> CFMLoop["Chunked CFM inference<br/>vq_model.cfm.inference()"]
    
    CFMLoop --> VocoderChoice{Vocoder?}
    VocoderChoice --> |v3| BigVGAN["bigvgan_model()"]
    VocoderChoice --> |v4| HiFiGAN["hifigan_model()"]
    
    BigVGAN --> Audio
    HiFiGAN --> Audio
    
    Audio[Audio segment] --> Normalize["Prevent clipping<br/>/ max_audio if >1"]
    Normalize --> AppendAudio["Append to audio_opt"]
    AppendAudio --> AppendPause["Append zero_wav_torch"]
    
    AppendPause --> MoreSegments{More segments?}
    MoreSegments --> |Yes| IterateSegments
    MoreSegments --> |No| Concat["torch.cat(audio_opt)"]
    
    Concat --> CheckSR{if_sr and v3?}
    CheckSR --> |Yes| SuperRes["audio_sr()<br/>24kHz → 48kHz"]
    CheckSR --> |No| ToNumpy["to numpy"]
    
    SuperRes --> ToNumpy
    ToNumpy --> Yield["yield (sr, audio_int16)"]
```

**Sources:** [GPT_SoVITS/inference_webui.py:751-1001](), [GPT_SoVITS/inference_webui_fast.py:150-202]()

### Text Segmentation Methods

The `how_to_cut` dropdown controls how long input text is split into manageable segments for synthesis:

| UI Label | Function | Implementation Logic |
|---|---|---|
| 不切 | No segmentation | Text processed as single segment |
| 凑四句一切 | `cut1()` [1023-1035]() | `split()` on punctuation → group 4 segments → `merge_short_text_in_array()` |
| 凑50字一切 | `cut2()` [1038-1060]() | Accumulate chars until >50 → merge last if <50 |
| 按中文句号。切 | `cut3()` [1063-1067]() | `inp.strip("。").split("。")` |
| 按英文句号.切 | `cut4()` [1070-1074]() | `re.split(r"(?<!\d)\.(?!\d)")` (excludes decimals) |
| 按标点符号切 | `cut5()` [1078-1099]() | Split on any punctuation, preserve decimal points |

**Filtering:** All methods remove punctuation-only segments via `set(item).issubset(punctuation)` [1034, 1059, 1066, 1073, 1098]().

**Processing flow:**
1. User text passes through selected cut function
2. Results split on `\n` → `texts.split("\n")` [844]()
3. Empty segments filtered by `process_text()` [1110-1119]()
4. Short segments merged by `merge_short_text_in_array(texts, 5)` [846]()

**Sources:** [GPT_SoVITS/inference_webui.py:831-846](), [GPT_SoVITS/inference_webui.py:1004-1119](), [TTS_infer_pack/text_segmentation_method.py]()

### Language Processing Pipeline

```mermaid
graph TB
    InputText["User text + language mode"]
    
    InputText --> LangMode{Language mode}
    
    LangMode --> |"all_zh"| AllZH["LangSegmenter.getTexts(text, 'zh')<br/>Detect mixed languages"]
    LangMode --> |"all_yue"| AllYue["Force zh → yue conversion"]
    LangMode --> |"all_ja"| AllJA["LangSegmenter.getTexts(text, 'ja')"]
    LangMode --> |"all_ko"| AllKO["LangSegmenter.getTexts(text, 'ko')"]
    LangMode --> |"en"| EnOnly["Single English segment"]
    LangMode --> |"auto"| Auto["Auto-detect all languages"]
    LangMode --> |"zh/ja/ko/yue"| Mixed["Mixed with English<br/>Merge consecutive segments"]
    
    AllZH --> Segments
    AllYue --> Segments
    AllJA --> Segments
    AllKO --> Segments
    EnOnly --> Segments
    Auto --> Segments
    Mixed --> Segments
    
    Segments["Language segments<br/>textlist + langlist"] --> ProcessEach
    
    ProcessEach[For each segment] --> CleanStep["clean_text_inf(text, lang, version)<br/>G2P + phoneme IDs"]
    
    CleanStep --> BERTCheck{lang == 'zh'?}
    BERTCheck --> |Yes| ExtractBERT["get_bert_feature()<br/>1024-dim embeddings"]
    BERTCheck --> |No| ZeroBERT["torch.zeros((1024, len(phones)))<br/>No BERT for non-Chinese"]
    
    ExtractBERT --> Concat
    ZeroBERT --> Concat
    
    Concat["torch.cat(bert_list, dim=1)<br/>phones = sum(phones_list)"] --> MinLength{"len(phones) >= 6?"}
    
    MinLength --> |No| Retry["Prepend '.' and retry<br/>final=True prevents loop"]
    MinLength --> |Yes| Return["Return phones, bert, norm_text"]
    
    Retry --> Return
```

**Sources:** [GPT_SoVITS/inference_webui.py:601-667](), [text/LangSegmenter.py]()

Key observation: BERT features are **only extracted for Chinese text** (`lang == "zh"`). All other languages receive zero-filled tensors.

## Parameter Tuning Guide

### GPT Sampling Parameters

These parameters control the GPT model's semantic token generation in `t2s_model.model.infer_panel()` [878-888]():

| Parameter | Range | Default | Purpose | Tuning Advice |
|---|---|---|---|---|
| `top_k` | 1-100 | 15-20 | Limits token sampling pool | Lower = more deterministic, higher = more variety |
| `top_p` | 0.0-1.0 | 0.6-1.0 | Nucleus sampling cutoff | Lower = safer tokens, higher = riskier |
| `temperature` | 0.0-1.0 | 0.6-1.0 | Sampling distribution sharpness | Lower = stable, higher = creative but unstable |
| `repetition_penalty` | 0.0-2.0 | 1.35 | Penalizes repeated tokens | Only in fast mode; increase if stuttering |

**No-reference mode warning:** When `ref_text_free=True`, avoid very low values (top_k<5, top_p<0.4, temperature<0.4) as GPT lacks guidance from prompt context [1271]().

### Synthesis Control Parameters

| Parameter | Range | Default | Purpose | Notes |
|---|---|---|---|---|
| `speed` | 0.6-1.65 | 1.0 | Playback speed multiplier | Applied via audio resampling [917, 921]() |
| `pause_second` | 0.1-0.5 | 0.3 | Inter-segment silence duration | Creates `zero_wav_torch` buffer [802-810]() |
| `sample_steps` | v3: [4,8,16,32,64,128]<br/>v4: [4,8,16,32] | v3: 32<br/>v4: 8 | CFM sampling iterations | Higher = better quality but slower [958-960]() |
| `if_sr` | Boolean | False | Super-resolution 24→48kHz | v3 only; helps with muffled output [993-998]() |
| `if_freeze` | Boolean | False | Cache semantic tokens | Enables experimenting with synthesis params without re-running GPT [874-890]() |

**Sources:** [GPT_SoVITS/inference_webui.py:751-1001](), [GPT_SoVITS/inference_webui.py:1250-1280](), [GPT_SoVITS/inference_webui_fast.py:372-396]()

### V3/V4 CFM Inference Flow

Models v3 and v4 use Conditional Flow Matching with external vocoders instead of integrated synthesis:

```mermaid
graph TB
    Start["Per-segment inference<br/>in get_tts_wav loop"]
    
    Start --> GetSpec["get_spepc(ref_wav_path)<br/>Returns refer_spec"]
    GetSpec --> EncPrompt["vq_model.decode_encp()<br/>prompt_semantic + phoneme_ids0<br/>→ fea_ref, ge"]
    
    EncPrompt --> LoadRefAudio["torchaudio.load(ref_wav_path)"]
    LoadRefAudio --> ResampleCheck{sr == tgt_sr?}
    ResampleCheck --> |No| ResampleAudio["resample(ref_audio, sr, tgt_sr)<br/>tgt_sr: v3=24kHz, v4=32kHz"]
    ResampleCheck --> |Yes| SkipResample
    ResampleAudio --> ComputeMel
    SkipResample --> ComputeMel
    
    ComputeMel["mel2 = mel_fn(ref_audio)<br/>or mel_fn_v4(ref_audio)"]
    ComputeMel --> NormMel["mel2 = norm_spec(mel2)<br/>to [-1, 1] range"]
    
    NormMel --> AlignTime["T_min = min(mel2.shape[2], fea_ref.shape[2])<br/>Trim both to T_min"]
    AlignTime --> CheckLength{T_min > Tref?}
    CheckLength --> |Yes| TrimToRef["Keep last Tref frames<br/>v3: Tref=468, v4: Tref=500"]
    CheckLength --> |No| KeepAll["Keep all T_min frames"]
    
    TrimToRef --> CalcChunk
    KeepAll --> CalcChunk
    
    CalcChunk["chunk_len = Tchunk - T_min<br/>v3: Tchunk=934, v4: Tchunk=1000"]
    
    CalcChunk --> EncTarget["vq_model.decode_encp()<br/>pred_semantic + phoneme_ids1<br/>→ fea_todo, ge"]
    
    EncTarget --> InitLoop["idx = 0<br/>cfm_resss = []"]
    InitLoop --> ExtractChunk["fea_todo_chunk =<br/>fea_todo[:,:,idx:idx+chunk_len]"]
    
    ExtractChunk --> CheckEmpty{chunk empty?}
    CheckEmpty --> |Yes| ConcatAll["cfm_res = torch.cat(cfm_resss, 2)"]
    CheckEmpty --> |No| ConcatFeats["fea = torch.cat([fea_ref, fea_todo_chunk], 2)"]
    
    ConcatFeats --> CFMInfer["cfm_res = vq_model.cfm.inference(<br/>fea, lengths, mel2, sample_steps,<br/>inference_cfg_rate=0)"]
    
    CFMInfer --> RemoveRef["cfm_res = cfm_res[:,:,mel2.shape[2]:]<br/>Discard reference portion"]
    
    RemoveRef --> UpdateContext["mel2 = cfm_res[:,:,-T_min:]<br/>fea_ref = fea_todo_chunk[:,:,-T_min:]<br/>Slide context window"]
    
    UpdateContext --> AppendResult["cfm_resss.append(cfm_res)"]
    AppendResult --> IncrementIdx["idx += chunk_len"]
    IncrementIdx --> ExtractChunk
    
    ConcatAll --> DenormSpec["cfm_res = denorm_spec(cfm_res)<br/>Restore original range"]
    
    DenormSpec --> InitVocoder{Vocoder initialized?}
    InitVocoder --> |No v3| InitBigVGAN["init_bigvgan()"]
    InitVocoder --> |No v4| InitHiFiGAN["init_hifigan()"]
    InitVocoder --> |Yes| SelectVocoder
    
    InitBigVGAN --> SelectVocoder
    InitHiFiGAN --> SelectVocoder
    
    SelectVocoder{model_version}
    SelectVocoder --> |v3| UseBigVGAN["wav_gen = bigvgan_model(cfm_res)"]
    SelectVocoder --> |v4| UseHiFiGAN["wav_gen = hifigan_model(cfm_res)"]
    
    UseBigVGAN --> ExtractWav["audio = wav_gen[0][0]"]
    UseHiFiGAN --> ExtractWav
```

**Sources:** [GPT_SoVITS/inference_webui.py:923-976]()

**Key Constants:**

| Version | Tref (reference frames) | Tchunk (total chunk) | chunk_len | Sample rate | Mel function |
|---|---|---|---|---|---|
| v3 | 468 | 934 | 466 | 24kHz | `mel_fn()` [684-696]() |
| v4 | 500 | 1000 | 500 | 32kHz | `mel_fn_v4()` [697-709]() |

**Chunking Strategy:**
- **fea_ref**: Context from previous chunk (last T_min frames)
- **fea_todo_chunk**: New content to synthesize (chunk_len frames)
- **mel2**: Mel-spectrogram context for conditioning
- Sliding window maintains coherence across long sequences

**CFM Parameters:**
- `sample_steps` [958](): Number of ODE integration steps (v3: 4-128, v4: 4-32)
- `inference_cfg_rate=0` [959](): Classifier-free guidance disabled

## Parameter Persistence and Caching

### Weight Persistence

```mermaid
graph LR
    WeightJSON["weight.json"]
    
    WeightJSON --> Structure["{<br/>  'GPT': {'v1': path, 'v2': path, ...},<br/>  'SoVITS': {'v1': path, 'v2': path, ...}<br/>}"]
    
    Structure --> OnChange["Model dropdown change<br/>Triggered by user"]
    
    OnChange --> LoadModel["Load new model weights"]
    LoadModel --> UpdateJSON["Update weight.json<br/>with new path"]
    
    UpdateJSON --> NextLaunch["Next launch reads<br/>last-used paths"]
```

**Sources:** [GPT_SoVITS/inference_webui.py:57-71](), [GPT_SoVITS/inference_webui.py:362-367]()

The `weight.json` file stores the most recently used model paths per version, allowing the WebUI to restore the previous session's model selection on restart.

### Inference Result Caching

The `if_freeze` checkbox enables caching of GPT-generated semantic tokens:

```python
cache = {}  # Global cache dictionary

# In get_tts_wav():
if i_text in cache and if_freeze == True:
    pred_semantic = cache[i_text]  # Use cached result
else:
    # Generate new semantic tokens
    pred_semantic, idx = t2s_model.model.infer_panel(...)
    cache[i_text] = pred_semantic  # Store for future use
```

**Sources:** [GPT_SoVITS/inference_webui.py:748-890]()

This allows users to adjust only SoVITS parameters (speed, vocoder, etc.) without re-running expensive GPT inference, useful for parameter experimentation.

## UI State Management

### Dynamic UI Updates

The SoVITS model change triggers multiple UI updates:

```mermaid
graph TB
    ChangeModel["change_sovits_weights()"] --> DetectVersion["Detect version/model_version/if_lora_v3"]
    
    DetectVersion --> UpdateDict["dict_language = dict_language_v1 or v2"]
    
    UpdateDict --> UpdateDropdowns["Update language dropdowns<br/>prompt_language.choices<br/>text_language.choices"]
    
    UpdateDropdowns --> CheckV3V4{model_version in v3v4set?}
    
    CheckV3V4 --> |Yes| ShowSteps["sample_steps.visible = True<br/>sample_steps.value = 32(v3) or 8(v4)"]
    CheckV3V4 --> |Yes| HideRefs["inp_refs.visible = False"]
    CheckV3V4 --> |Yes| DisableRefFree["ref_text_free.interactive = False"]
    CheckV3V4 --> |Yes| ShowSR["if_sr_Checkbox.visible = True (v3 only)"]
    
    CheckV3V4 --> |No| HideSteps["sample_steps.visible = False"]
    CheckV3V4 --> |No| ShowRefs["inp_refs.visible = True"]
    CheckV3V4 --> |No| EnableRefFree["ref_text_free.interactive = True"]
    CheckV3V4 --> |No| HideSR["if_sr_Checkbox.visible = False"]
    
    ShowSteps --> YieldUpdate["yield Gradio update dicts"]
    HideSteps --> YieldUpdate
```

**Sources:** [GPT_SoVITS/inference_webui.py:256-279](), [GPT_SoVITS/inference_webui_fast.py:260-276]()

This ensures UI controls match model capabilities:
- V3/V4 require `sample_steps` configuration
- V3/V4 don't support multiple references (`inp_refs`)
- V3/V4 don't support reference-free mode
- V3 supports super-resolution

## Vocoder Management

Different model versions require different vocoders and auxiliary models:

### Model Version Requirements

| Model Version | Vocoder Type | Initialization Function | Model Path | Output Sample Rate |
|---|---|---|---|---|
| v1 | Integrated | None | N/A (in SynthesizerTrn) | 32kHz |
| v2 | Integrated | None | N/A (in SynthesizerTrn) | 32kHz |
| v2Pro | Integrated + SV | `init_sv_cn()` [491-495]() | `pretrained_eres2netv2w24s4ep4.ckpt` | 32kHz |
| v2ProPlus | Integrated + SV | `init_sv_cn()` [491-495]() | `pretrained_eres2netv2w24s4ep4.ckpt` | 32kHz |
| v3 | BigVGAN v2 | `init_bigvgan()` [440-456]() | `models--nvidia--bigvgan_v2_24khz_100band_256x` | 24kHz |
| v4 | HiFi-GAN v4 | `init_hifigan()` [459-485]() | `gsv-v4-pretrained/vocoder.pth` | 48kHz |

**Sources:** [GPT_SoVITS/inference_webui.py:440-504]()

### Lazy Initialization Strategy

```mermaid
graph TB
    StartInfer["Inference starts<br/>get_tts_wav called"]
    
    StartInfer --> CheckVersion{model_version}
    
    CheckVersion --> |v1/v2| NoVocInit["Skip vocoder init<br/>Integrated in vq_model.decode"]
    CheckVersion --> |v2Pro/Plus| CheckSV{sv_cn_model<br/>is None?}
    CheckVersion --> |v3| CheckBigV{bigvgan_model<br/>is None?}
    CheckVersion --> |v4| CheckHiFi{hifigan_model<br/>is None?}
    
    CheckSV --> |Yes| CallInitSV["init_sv_cn()<br/>Line 900"]
    CheckSV --> |No| UseSV["Use existing sv_cn_model"]
    
    CallInitSV --> LoadSV["SV(device, is_half)<br/>Load eres2netv2"]
    LoadSV --> CleanSV["clean_bigvgan_model()<br/>clean_hifigan_model()"]
    CleanSV --> SVReady
    
    CheckBigV --> |Yes| CallInitBigV["init_bigvgan()<br/>Line 969"]
    CheckBigV --> |No| UseBigV["Use existing bigvgan_model"]
    
    CallInitBigV --> LoadBigV["BigVGAN.from_pretrained()<br/>use_cuda_kernel=False"]
    LoadBigV --> RemoveWNBigV["bigvgan_model.remove_weight_norm()"]
    RemoveWNBigV --> CleanBigV["clean_hifigan_model()<br/>clean_sv_cn_model()"]
    CleanBigV --> BigVReady
    
    CheckHiFi --> |Yes| CallInitHiFi["init_hifigan()<br/>Line 972"]
    CheckHiFi --> |No| UseHiFi["Use existing hifigan_model"]
    
    CallInitHiFi --> LoadHiFi["Generator(initial_channel=100,...)<br/>torch.load(vocoder.pth)"]
    LoadHiFi --> RemoveWNHiFi["hifigan_model.remove_weight_norm()"]
    RemoveWNHiFi --> CleanHiFi["clean_bigvgan_model()<br/>clean_sv_cn_model()"]
    CleanHiFi --> HiFiReady
    
    NoVocInit --> DirectDecode["vq_model.decode()"]
    UseSV --> SVDecode["vq_model.decode(sv_emb=...)"]
    SVReady --> SVDecode
    
    UseBigV --> BigVGANCall["bigvgan_model(cfm_res)"]
    BigVReady --> BigVGANCall
    
    UseHiFi --> HiFiGANCall["hifigan_model(cfm_res)"]
    HiFiReady --> HiFiGANCall
```

**Sources:** [GPT_SoVITS/inference_webui.py:895-976]()

### Memory Management Functions

Vocoder cleanup functions ensure only one vocoder occupies GPU memory:

```python
def clean_bigvgan_model():  # Lines 418-426
    global bigvgan_model
    if bigvgan_model:
        bigvgan_model = bigvgan_model.cpu()
        bigvgan_model = None
        torch.cuda.empty_cache()

def clean_hifigan_model():  # Lines 407-415
    # Similar pattern

def clean_sv_cn_model():  # Lines 429-437
    # Similar pattern, moves embedding_model to CPU
```

**Cleanup Trigger Points:**
- `init_bigvgan()` calls `clean_hifigan_model()` + `clean_sv_cn_model()` [451-452]()
- `init_hifigan()` calls `clean_bigvgan_model()` + `clean_sv_cn_model()` [480-481]()
- `init_sv_cn()` calls `clean_bigvgan_model()` + `clean_hifigan_model()` [494-495]()

This mutual exclusion prevents running multiple vocoders simultaneously.

## Implementation Comparison

### Feature Matrix

| Feature | inference_webui.py | inference_webui_fast.py |
|---|---|---|
| **Model loading** | Manual `torch.load()` [381]() | `tts_pipeline.init_vits_weights()` [279]() |
| **Version detection** | `get_sovits_version_from_path_fast()` [233]() | Same [237]() |
| **BERT extraction** | `get_bert_feature()` [171-184]() | Inside `TTS.run()` |
| **SSL extraction** | `ssl_model.model()` [823]() | Inside `TTS.run()` |
| **Text segmentation** | `cut1()`-`cut5()` [1023-1099]() | `get_method(cut_method)` [509]() |
| **GPT inference** | `t2s_model.model.infer_panel()` [878]() | Inside `TTS.run()` |
| **v1/v2 decode** | `vq_model.decode()` [916-922]() | Inside `TTS.run()` |
| **v3/v4 CFM** | Inline loop [952-976]() | Inside `TTS.run()` |
| **Caching** | Manual `cache[i_text]` dict [748, 874-890]() | Not supported |
| **Streaming** | Single yield [1001]() | Generator per segment [198-199]() |
| **Parallel inference** | Not supported | `parallel_infer` parameter [419]() |
| **Seed control** | Not supported | `seed` and `keep_random` [428-429]() |
| **Repetition penalty** | Not supported | GPT parameter [394]() |
| **Lines of code** | ~1350 | ~520 |

**Sources:** [GPT_SoVITS/inference_webui.py:1-1350](), [GPT_SoVITS/inference_webui_fast.py:1-524](), [TTS_infer_pack/TTS.py]()

### When to Use Each Implementation

**Use `inference_webui.py` when:**
- Debugging inference issues at a low level
- Modifying inference logic (custom sampling strategies)
- Understanding the complete flow for research purposes
- Needing the `if_freeze` caching feature for parameter experiments

**Use `inference_webui_fast.py` when:**
- Standard inference workflows
- Production deployments requiring cleaner code
- Leveraging newer features (parallel inference, seed control, repetition penalty)
- Maintaining the codebase with fewer lines to manage

The fast version delegates to `TTS` class [TTS_infer_pack/TTS.py]() which uses configuration from [GPT_SoVITS/configs/tts_infer.yaml]().

## Launch Configuration

### Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `version` | `"v2"` | Default model version to load |
| `gpt_path` | From weight.json | GPT checkpoint path |
| `sovits_path` | From weight.json | SoVITS checkpoint path |
| `cnhubert_base_path` | `"GPT_SoVITS/pretrained_models/chinese-hubert-base"` | SSL model location |
| `bert_path` | `"GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large"` | BERT model location |
| `infer_ttswebui` | `9872` | Port number |
| `is_share` | `"False"` | Gradio share link |
| `is_half` | `"True"` | FP16 precision |
| `_CUDA_VISIBLE_DEVICES` | - | GPU device selection |
| `language` | `"Auto"` | UI language |

**Sources:** [GPT_SoVITS/inference_webui.py:45-90](), [GPT_SoVITS/inference_webui_fast.py:45-68]()

### Command Line Launch

```bash
# Standard inference UI
python GPT_SoVITS/inference_webui.py

# Fast inference UI
python GPT_SoVITS/inference_webui_fast.py

# With environment variables
version=v3 gpt_path=/path/to/gpt.ckpt sovits_path=/path/to/sovits.pth python GPT_SoVITS/inference_webui.py

# With language setting
python GPT_SoVITS/inference_webui.py zh_CN
```

The last command-line argument overrides the `language` environment variable for UI localization.

**Sources:** [GPT_SoVITS/inference_webui.py:129-131](), [tools/i18n/i18n.py]()

## Special Features

### Process Priority Adjustment (Windows)

```python
def set_high_priority():
    """Set current Python process to HIGH_PRIORITY_CLASS"""
    if os.name != "nt":
        return  # Windows only
    p = psutil.Process(os.getpid())
    try:
        p.nice(psutil.HIGH_PRIORITY_CLASS)
        print("Process priority set to High")
    except psutil.AccessDenied:
        print("Insufficient permission (run as administrator)")
```

**Sources:** [GPT_SoVITS/inference_webui.py:12-22]()

Attempts to elevate process priority on Windows for better real-time performance, called immediately at module import.

### Language Support Matrix

| Version | Supported Languages |
|---|---|
| V1 | Chinese, English, Japanese, Chinese-English mix, Japanese-English mix, Auto |
| V2+ | V1 languages + Cantonese, Korean, Cantonese-English mix, Korean-English mix, Auto-Cantonese |

**Sources:** [GPT_SoVITS/inference_webui.py:140-161]()

The language dropdown is dynamically updated when switching between V1 and V2+ models via `change_sovits_weights()`.

### Super-Resolution (V3 Only)

```python
def audio_sr(audio, sr):
    global sr_model
    if sr_model == None:
        from tools.audio_sr import AP_BWE
        try:
            sr_model = AP_BWE(device, DictToAttrRecursive)
        except FileNotFoundError:
            gr.Warning("Super-resolution model not downloaded")
            return audio.cpu().detach().numpy(), sr
    return sr_model(audio, sr)
```

**Sources:** [GPT_SoVITS/inference_webui.py:733-743]()

V3 models output 24kHz audio. The optional super-resolution upsamples to 48kHz using the Audio Perceptual Bandwidth Extension (AP_BWE) model from [tools/audio_sr.py]().

## Error Handling

Common validation checks:

| Condition | Error Message | Implementation |
|---|---|---|
| Missing reference audio | "请上传参考音频" | [inference_webui.py:770-773]() |
| Missing synthesis text | "请填入推理文本" | [inference_webui.py:774-777]() |
| Reference audio not 3-10s | "参考音频在3~10秒范围外，请更换！" | [inference_webui.py:814-816]() |
| V3 with ref_text_free | "V3不支持无参考文本模式" | [inference_webui_fast.py:201]() |
| LoRA without base model | "底模缺失，无法加载相应 LoRA 权重" | [inference_webui.py:238-240]() |

All errors use `gr.Warning()` for non-blocking user notifications in the Gradio interface.

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [api.py](api.py)
- [api_v2.py](api_v2.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This page documents the REST API interfaces for programmatic access to GPT-SoVITS TTS inference. The REST API enables applications to generate speech by sending HTTP requests, supporting both synchronous and streaming response modes. Two API implementations are available: the original `api.py` and the newer `api_v2.py`, both built on FastAPI.

For interactive web-based inference, see [Inference WebUI](#3.2). For batch processing of multiple texts, see [Batch Processing](#7.3).

---

## API Versions Overview

GPT-SoVITS provides two REST API implementations with different architectures and capabilities:

```mermaid
graph TB
    subgraph "api.py (Original)"
        API1[api.py FastAPI Server]
        API1 --> Manual1[Manual Model Loading]
        Manual1 --> GPT1[get_gpt_weights]
        Manual1 --> SoVITS1[get_sovits_weights]
        API1 --> Speaker1[speaker_list dict]
        API1 --> Endpoints1["/\n/change_refer\n/control"]
    end
    
    subgraph "api_v2.py (Recommended)"
        API2[api_v2.py FastAPI Server]
        API2 --> TTS_Class[TTS Class Instance]
        TTS_Class --> TTS_Config[TTS_Config YAML]
        API2 --> Endpoints2["/tts\n/set_refer_audio\n/set_gpt_weights\n/set_sovits_weights\n/control"]
    end
    
    Client[HTTP Client] --> API1
    Client --> API2
    
    API1 --> Response[Audio Stream/File]
    API2 --> Response
    
    style API2 fill:#d4edda
```

**Comparison Table:**

| Feature | api.py | api_v2.py |
|---------|--------|-----------|
| Model Management | Manual loading via functions | `TTS` class with config file |
| Configuration | Command-line arguments | YAML config + CLI args |
| Main Endpoint | `/` | `/tts` |
| Model Switching | Via `/change_refer` | Via `/set_gpt_weights`, `/set_sovits_weights` |
| Streaming Modes | 3 modes (string flags) | 4 modes (0, 1, 2, 3 or bool) |
| Default Reference Audio | CLI arguments | Config file or set dynamically |
| Recommended | Legacy | ✓ Current |

Sources: [api.py:1-141](), [api_v2.py:1-102]()

---

## Starting the API Server

### api.py (Original)

```bash
python api.py \
  -s SoVITS_weights_v2/model.pth \
  -g GPT_weights_v2/model.ckpt \
  -dr "reference_audio.wav" \
  -dt "Reference text here." \
  -dl "zh" \
  -a "127.0.0.1" \
  -p 9880
```

**Command-Line Arguments:**

| Argument | Description | Default |
|----------|-------------|---------|
| `-s` | SoVITS model path | From config.py |
| `-g` | GPT model path | From config.py |
| `-dr` | Default reference audio path | Required if not in request |
| `-dt` | Default reference text | Required if not in request |
| `-dl` | Default reference language | Required if not in request |
| `-d` | Device (`cuda`, `cpu`) | Auto-detected |
| `-a` | Bind address | `127.0.0.1` |
| `-p` | Port | `9880` |
| `-fp` | Force full precision | False |
| `-hp` | Force half precision | Auto-detected |
| `-sm` | Streaming mode | `close` |
| `-mt` | Media type | `wav` |
| `-hb` | CNHubert path | From config.py |
| `-b` | BERT path | From config.py |

Sources: [api.py:1-141]()

### api_v2.py (Recommended)

```bash
python api_v2.py \
  -c GPT_SoVITS/configs/tts_infer.yaml \
  -a "127.0.0.1" \
  -p 9880
```

**Command-Line Arguments:**

| Argument | Description | Default |
|----------|-------------|---------|
| `-c` | TTS config file path | `GPT_SoVITS/configs/tts_infer.yaml` |
| `-a` | Bind address | `127.0.0.1` |
| `-p` | Port | `9880` |

The configuration file [GPT_SoVITS/configs/tts_infer.yaml:1-57]() specifies model paths, device settings, and version. The API automatically loads the model configuration on startup.

Sources: [api_v2.py:133-142](), [config.py:145]()

---

## Core Concepts

### Model Configuration Architecture

```mermaid
graph LR
    ConfigFile[tts_infer.yaml] --> TTS_Config_Class[TTS_Config]
    TTS_Config_Class --> version[version: v1/v2/v3/v4/v2Pro]
    TTS_Config_Class --> device[device: cuda/cpu]
    TTS_Config_Class --> is_half[is_half: bool]
    TTS_Config_Class --> t2s_weights_path[t2s_weights_path]
    TTS_Config_Class --> vits_weights_path[vits_weights_path]
    TTS_Config_Class --> bert_base_path[bert_base_path]
    TTS_Config_Class --> cnhuhbert_base_path[cnhuhbert_base_path]
    
    TTS_Config_Class --> TTS_Instance[TTS Pipeline Instance]
    TTS_Instance --> t2s_model[Text2SemanticLightningModule]
    TTS_Instance --> vits_model[SynthesizerTrn/V3]
    TTS_Instance --> bert_model[AutoModelForMaskedLM]
    TTS_Instance --> cnhuhbert_model[CNHubert]
    TTS_Instance --> vocoder[BigVGAN/HiFiGAN]
```

Sources: [GPT_SoVITS/configs/tts_infer.yaml:1-57](), [GPT_SoVITS/TTS_infer_pack/TTS.py:217-419]()

### Streaming Modes

Both APIs support streaming responses where audio is sent chunk-by-chunk rather than waiting for complete generation.

**api_v2.py Streaming Modes:**

| Mode | Value | Behavior | Use Case |
|------|-------|----------|----------|
| Disabled | `0` or `False` | Complete audio returned at once | Short texts, file downloads |
| Best Quality | `1` or `True` | Stream by sentence segments | Balanced quality/latency |
| Medium Quality | `2` | Stream by semantic chunks, medium chunks | Lower latency |
| Lower Quality | `3` | Stream by semantic chunks, small chunks | Lowest latency |

**api.py Streaming Modes:**

| Mode | Value | Behavior |
|------|-------|----------|
| Disabled | `close`, `c` | Complete audio returned |
| Normal | `normal`, `n` | Stream with connection close after completion |
| Keep-Alive | `keepalive`, `k` | Stream with persistent connection |

Sources: [api_v2.py:388-410](), [api.py:21]()

### Media Types

Both APIs support multiple audio encoding formats:

| Format | Streaming | Non-Streaming | Notes |
|--------|-----------|---------------|-------|
| `wav` | ✓ | ✓ | PCM uncompressed |
| `ogg` | ✓ | ✓ | Vorbis compressed, may cause stack overflow on large chunks |
| `aac` | ✓ | ✓ | AAC compressed via FFmpeg |
| `raw` | ✓ | ✓ | Raw PCM bytes without header |

Sources: [api.py:670-780](), [api_v2.py:268-279]()

---

## API Endpoints Reference

### api.py Endpoints

#### `POST/GET /` - TTS Inference

Primary inference endpoint that generates speech from text.

```mermaid
graph LR
    Request[HTTP Request] --> ValidateParams[Validate Parameters]
    ValidateParams --> CheckRef{Reference<br/>Audio<br/>Provided?}
    CheckRef -->|No| UseDefault[Use Default Reference]
    CheckRef -->|Yes| ProcessRef[Process Custom Reference]
    UseDefault --> GetPhones[get_phones_and_bert]
    ProcessRef --> GetPhones
    GetPhones --> GetSpec[get_spepc]
    GetSpec --> ExtractSSL[CNHubert SSL Features]
    ExtractSSL --> GetPromptSem[Extract prompt_semantic]
    GetPromptSem --> GPTInfer[t2s_model.infer]
    GPTInfer --> SoVITSInfer[vq_model.infer]
    SoVITSInfer --> StreamOrComplete{Streaming<br/>Mode?}
    StreamOrComplete -->|Yes| StreamResp[StreamingResponse]
    StreamOrComplete -->|No| CompleteResp[Complete Response]
```

**Request Parameters (GET or POST JSON):**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `text` | string | ✓ | - | Text to synthesize |
| `text_language` | string | ✓ | - | Language: `zh`, `en`, `ja`, `ko`, `yue`, `auto` |
| `refer_wav_path` | string | Optional | CLI default | Reference audio file path |
| `prompt_text` | string | Optional | - | Transcript of reference audio |
| `prompt_language` | string | Optional | - | Language of reference audio |
| `cut_punc` | string | Optional | - | Custom punctuation for text splitting |
| `top_k` | int | Optional | 15 | Top-k sampling |
| `top_p` | float | Optional | 1.0 | Nucleus sampling threshold |
| `temperature` | float | Optional | 1.0 | Sampling temperature |
| `speed` | float | Optional | 1.0 | Playback speed multiplier |
| `inp_refs` | list[string] | Optional | [] | Auxiliary reference audio paths |

**GET Example:**
```
GET http://127.0.0.1:9880?text=你好世界&text_language=zh&refer_wav_path=ref.wav&prompt_text=测试&prompt_language=zh
```

**POST Example:**
```json
{
    "text": "先帝创业未半而中道崩殂，今天下三分，益州疲弊，此诚危急存亡之秋也。",
    "text_language": "zh",
    "refer_wav_path": "123.wav",
    "prompt_text": "一二三。",
    "prompt_language": "zh",
    "top_k": 20,
    "top_p": 0.6,
    "temperature": 0.6
}
```

**Response:**
- **Success (200)**: Audio stream (WAV/OGG/AAC format)
- **Error (400)**: JSON with error message

Sources: [api.py:809-1010]()

#### `POST/GET /change_refer` - Update Default Reference

Updates the default reference audio used when requests don't specify custom reference.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `refer_wav_path` | string | ✓ | New reference audio path |
| `prompt_text` | string | ✓ | Transcript of reference |
| `prompt_language` | string | ✓ | Language of reference |

**Response:**
- **Success (200)**: `{"code": 0, "message": "Success"}`
- **Error (400)**: JSON with error details

Sources: [api.py:100-120]()

#### `POST/GET /control` - Server Control

Controls server lifecycle.

**Request Parameters:**

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `command` | string | `restart`, `exit` | Server command |

**Response:** No response (server restarts or exits)

Sources: [api.py:122-140]()

---

### api_v2.py Endpoints

#### `POST/GET /tts` - TTS Inference

Primary inference endpoint with enhanced parameter control.

```mermaid
graph TB
    Request[HTTP Request] --> CheckParams[check_params]
    CheckParams --> ValidateLang{text_lang<br/>valid?}
    ValidateLang -->|No| Error400[400 Error Response]
    ValidateLang -->|Yes| ValidateRef{ref_audio_path<br/>exists?}
    ValidateRef -->|No| Error400
    ValidateRef -->|Yes| ParseStreaming[Parse streaming_mode]
    ParseStreaming --> Mode0{Mode?}
    Mode0 -->|0| SetNonStream[streaming=False<br/>return_fragment=False]
    Mode0 -->|1| SetFragment[streaming=False<br/>return_fragment=True]
    Mode0 -->|2| SetStream[streaming=True<br/>return_fragment=False]
    Mode0 -->|3| SetStreamChunk[streaming=True<br/>fixed_length_chunk=True]
    SetNonStream --> RunTTS[tts_pipeline.run]
    SetFragment --> RunTTS
    SetStream --> RunTTS
    SetStreamChunk --> RunTTS
    RunTTS --> StreamCheck{Streaming?}
    StreamCheck -->|Yes| StreamGen[streaming_generator]
    StreamCheck -->|No| CompleteGen[Complete Audio]
    StreamGen --> WavHeader{First chunk<br/>and wav?}
    WavHeader -->|Yes| AddHeader[wave_header_chunk]
    WavHeader -->|No| PackAudio[pack_audio]
    AddHeader --> YieldChunk[Yield chunk]
    PackAudio --> YieldChunk
    CompleteGen --> PackComplete[pack_audio]
    PackComplete --> Return200[200 Response]
    YieldChunk --> Return200
```

**Request Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `text` | string | ✓ | - | Text to synthesize |
| `text_lang` | string | ✓ | - | `auto`, `zh`, `en`, `ja`, `ko`, `yue`, etc. |
| `ref_audio_path` | string | ✓ | - | Reference audio file path |
| `prompt_lang` | string | ✓ | - | Language of reference audio |
| `prompt_text` | string | Optional | "" | Reference audio transcript |
| `aux_ref_audio_paths` | list[string] | Optional | [] | Additional reference audios for tone fusion |
| `top_k` | int | Optional | 15 | Top-k sampling for GPT |
| `top_p` | float | Optional | 1.0 | Nucleus sampling threshold |
| `temperature` | float | Optional | 1.0 | Sampling temperature |
| `text_split_method` | string | Optional | `cut5` | Text segmentation method |
| `batch_size` | int | Optional | 1 | Inference batch size |
| `batch_threshold` | float | Optional | 0.75 | Batch splitting threshold |
| `split_bucket` | bool | Optional | True | Enable batch bucketing |
| `speed_factor` | float | Optional | 1.0 | Playback speed multiplier |
| `fragment_interval` | float | Optional | 0.3 | Silence interval between fragments (seconds) |
| `seed` | int | Optional | -1 | Random seed (-1 for random) |
| `media_type` | string | Optional | `wav` | `wav`, `ogg`, `aac`, `raw` |
| `streaming_mode` | int/bool | Optional | False | 0/False, 1/True, 2, 3 |
| `parallel_infer` | bool | Optional | True | Parallel batch inference |
| `repetition_penalty` | float | Optional | 1.35 | Repetition penalty for T2S |
| `sample_steps` | int | Optional | 32 | Sampling steps (v3/v4) |
| `super_sampling` | bool | Optional | False | Super-resolution 24kHz→48kHz (v3) |
| `overlap_length` | int | Optional | 2 | Semantic token overlap for streaming |
| `min_chunk_length` | int | Optional | 16 | Minimum chunk size for streaming |

**POST Example:**
```json
{
    "text": "这是一段测试文本。",
    "text_lang": "zh",
    "ref_audio_path": "reference.wav",
    "prompt_lang": "zh",
    "prompt_text": "参考音频文本",
    "top_k": 15,
    "top_p": 1.0,
    "temperature": 1.0,
    "streaming_mode": 2,
    "media_type": "ogg"
}
```

**Response:**
- **Success (200)**: 
  - Non-streaming: Complete audio file
  - Streaming: `StreamingResponse` with chunked audio
- **Error (400)**: JSON with error details

Sources: [api_v2.py:345-446](), [api_v2.py:455-515]()

#### `GET /set_refer_audio` - Set Reference Audio

Configures reference audio for the TTS pipeline instance.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `refer_audio_path` | string | ✓ | Reference audio file path |

**Response:**
- **Success (200)**: `{"message": "success"}`
- **Error (400)**: `{"message": "set refer audio failed", "Exception": "..."}`

Sources: [api_v2.py:517-523]()

#### `GET /set_gpt_weights` - Switch GPT Model

Hot-swaps the Text2Semantic (GPT) model without restarting the server.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `weights_path` | string | ✓ | Path to GPT checkpoint (.ckpt) |

**Response:**
- **Success (200)**: `{"message": "success"}`
- **Error (400)**: `{"message": "change gpt weight failed", "Exception": "..."}`

Sources: [api_v2.py:545-554]()

#### `GET /set_sovits_weights` - Switch SoVITS Model

Hot-swaps the acoustic (SoVITS) model without restarting the server.

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `weights_path` | string | ✓ | Path to SoVITS checkpoint (.pth) |

**Response:**
- **Success (200)**: `{"message": "success"}`
- **Error (400)**: `{"message": "change sovits weight failed", "Exception": "..."}`

Sources: [api_v2.py:557-565]()

#### `POST/GET /control` - Server Control

Identical to api.py implementation.

Sources: [api_v2.py:448-452]()

---

## Request/Response Flow

### Complete Inference Pipeline (api_v2.py)

```mermaid
graph TB
    HTTPReq[HTTP Request] --> FastAPI[FastAPI Endpoint Handler]
    FastAPI --> ReqModel[TTS_Request Pydantic Model]
    ReqModel --> CheckParams[check_params Validation]
    CheckParams --> TTSRun[tts_pipeline.run]
    
    subgraph "TTS Pipeline"
        TTSRun --> SetSeed[set_seed]
        SetSeed --> LoadRef[Load Reference Audio]
        LoadRef --> ExtractSSL[CNHubert SSL Extraction]
        ExtractSSL --> VQEncode[vq_model.extract_latent]
        VQEncode --> PromptSem[prompt_semantic]
        
        LoadRef --> GetSpec[spectrogram_torch]
        GetSpec --> ReferSpec[refer_spec]
        
        TTSRun --> TextPrep[TextPreprocessor]
        TextPrep --> G2P[G2P Conversion]
        TextPrep --> BERTEmbed[BERT Feature Extraction]
        
        PromptSem --> GPTModel[t2s_model.infer_panel]
        BERTEmbed --> GPTModel
        G2P --> GPTModel
        
        GPTModel --> PredSemantic[Predicted Semantic Tokens]
        
        PredSemantic --> VersionCheck{Model<br/>Version?}
        ReferSpec --> VersionCheck
        
        VersionCheck -->|v1/v2| DirectDecode[vq_model.decode]
        VersionCheck -->|v2Pro| SVEmbed[Speaker Verification]
        VersionCheck -->|v3| CFM_BigVGAN[CFM + BigVGAN]
        VersionCheck -->|v4| CFM_HiFiGAN[CFM + HiFiGAN]
        
        DirectDecode --> Audio32k[32kHz Audio]
        SVEmbed --> Audio32k
        CFM_BigVGAN --> Audio24k[24kHz Audio]
        CFM_HiFiGAN --> Audio48k[48kHz Audio]
    end
    
    Audio32k --> SpeedAdjust[Speed Adjustment]
    Audio24k --> SpeedAdjust
    Audio48k --> SpeedAdjust
    
    SpeedAdjust --> StreamMode{Streaming<br/>Mode?}
    StreamMode -->|No| PackComplete[pack_audio Complete]
    StreamMode -->|Yes| PackChunks[pack_audio Chunks]
    
    PackComplete --> Response200[HTTP 200 Response]
    PackChunks --> StreamResp[StreamingResponse]
    StreamResp --> Response200
```

Sources: [api_v2.py:345-446](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1162-1400]()

---

## Language Support

Both APIs support the same language codes, with availability depending on model version:

| Language Code | Language | v1 | v2/v2Pro/v3/v4 |
|---------------|----------|----|--------------------|
| `zh` | Chinese (Mandarin) | ✓ | ✓ |
| `en` | English | ✓ | ✓ |
| `ja` | Japanese | ✓ | ✓ |
| `ko` | Korean | - | ✓ |
| `yue` | Cantonese | - | ✓ |
| `auto` | Auto-detect multi-language | - | ✓ |
| `auto_yue` | Auto-detect (treat zh as yue) | - | ✓ |
| `all_zh` | Force all as Chinese | ✓ | ✓ |
| `all_ja` | Force all as Japanese | ✓ | ✓ |
| `all_ko` | Force all as Korean | - | ✓ |
| `all_yue` | Force all as Cantonese | - | ✓ |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:275-277](), [api.py:545-610]()

---

## Error Handling

### Common Error Responses

Both APIs return JSON error responses with HTTP 400 status code:

```json
{
    "message": "Error description",
    "Exception": "Detailed exception message (if available)"
}
```

**Common Error Scenarios:**

| Error | Cause | Solution |
|-------|-------|----------|
| `ref_audio_path is required` | Missing reference audio | Provide `ref_audio_path` or set default |
| `text is required` | Missing text parameter | Provide `text` parameter |
| `text_lang is not supported` | Invalid language code | Use valid language code for model version |
| `Model loading failed` | Invalid checkpoint path | Verify model file exists and is compatible |
| `tts failed` | Inference error | Check reference audio format and model compatibility |

Sources: [api_v2.py:305-343](), [api.py:809-1010]()

---

## Integration Examples

### Python Client Example (api_v2.py)

```python
import requests
import io
import soundfile as sf

# Non-streaming request
def tts_request(text, ref_audio_path, output_path):
    url = "http://127.0.0.1:9880/tts"
    
    payload = {
        "text": text,
        "text_lang": "zh",
        "ref_audio_path": ref_audio_path,
        "prompt_lang": "zh",
        "prompt_text": "参考文本",
        "media_type": "wav",
        "streaming_mode": 0
    }
    
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"Audio saved to {output_path}")
    else:
        print(f"Error: {response.json()}")

# Streaming request
def tts_streaming(text, ref_audio_path):
    url = "http://127.0.0.1:9880/tts"
    
    payload = {
        "text": text,
        "text_lang": "zh",
        "ref_audio_path": ref_audio_path,
        "prompt_lang": "zh",
        "media_type": "wav",
        "streaming_mode": 2  # Medium quality streaming
    }
    
    with requests.post(url, json=payload, stream=True) as response:
        if response.status_code == 200:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    # Process audio chunk (e.g., play or save)
                    process_audio_chunk(chunk)
        else:
            print(f"Error: {response.text}")

# Model switching
def switch_models(gpt_path, sovits_path):
    requests.get(
        "http://127.0.0.1:9880/set_gpt_weights",
        params={"weights_path": gpt_path}
    )
    requests.get(
        "http://127.0.0.1:9880/set_sovits_weights",
        params={"weights_path": sovits_path}
    )
```

### cURL Example

```bash
# Simple POST request
curl -X POST "http://127.0.0.1:9880/tts" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，世界",
    "text_lang": "zh",
    "ref_audio_path": "reference.wav",
    "prompt_lang": "zh"
  }' \
  --output output.wav

# GET request with parameters
curl -X GET "http://127.0.0.1:9880/tts?text=测试文本&text_lang=zh&ref_audio_path=ref.wav&prompt_lang=zh&media_type=ogg" \
  --output output.ogg

# Switch models
curl "http://127.0.0.1:9880/set_gpt_weights?weights_path=GPT_weights_v2/model.ckpt"
curl "http://127.0.0.1:9880/set_sovits_weights?weights_path=SoVITS_weights_v2/model.pth"
```

Sources: [api_v2.py:455-515]()

---

## Performance Considerations

### Streaming vs Non-Streaming

**Non-Streaming (Mode 0/1):**
- Complete generation before response
- Higher latency but complete quality control
- Suitable for: File downloads, batch processing, quality-critical applications

**Streaming (Mode 2/3):**
- Incremental response as generation proceeds
- Lower latency, faster time-to-first-audio
- Suitable for: Real-time applications, conversational AI, live playback

### Model Hot-Swapping

The `/set_gpt_weights` and `/set_sovits_weights` endpoints in api_v2.py enable dynamic model switching without server restart:

```mermaid
graph LR
    Request[/set_gpt_weights Request] --> InitMethod[tts_pipeline.init_t2s_weights]
    InitMethod --> LoadCheckpoint[torch.load checkpoint]
    LoadCheckpoint --> CreateModel[Text2SemanticLightningModule]
    CreateModel --> LoadState[load_state_dict]
    LoadState --> ToDevice[.to device]
    ToDevice --> SetHalf{is_half?}
    SetHalf -->|Yes| Half[.half]
    SetHalf -->|No| Float[.float]
    Half --> UpdateInstance[Update tts_pipeline.t2s_model]
    Float --> UpdateInstance
    UpdateInstance --> SaveConfig[Save config]
```

This allows:
- Testing different models without downtime
- Serving multiple speakers/styles from a single server
- A/B testing of model versions

Sources: [api_v2.py:545-565](), [GPT_SoVITS/TTS_infer_pack/TTS.py:594-608]()

### Connection Management

**api.py** provides keep-alive streaming mode for persistent connections, useful when generating multiple audio clips in sequence without reconnecting.

**api_v2.py** uses FastAPI's built-in connection management with HTTP/1.1 keep-alive by default.

Sources: [api.py:21](), [api_v2.py:568-576]()

---

## Configuration Management

### TTS Config File Structure

The [GPT_SoVITS/configs/tts_infer.yaml:1-57]() file defines presets for each model version:

```yaml
custom:
  device: cuda
  is_half: true
  version: v2
  t2s_weights_path: GPT_SoVITS/pretrained_models/.../s1....ckpt
  vits_weights_path: GPT_SoVITS/pretrained_models/.../s2G....pth
  bert_base_path: GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large
  cnhuhbert_base_path: GPT_SoVITS/pretrained_models/chinese-hubert-base

v1:
  # v1 preset configuration
  
v2:
  # v2 preset configuration
  
v3:
  # v3 preset configuration
```

The `custom` section is loaded by default. To use a different version preset, modify the paths and version in the `custom` section.

Sources: [GPT_SoVITS/configs/tts_infer.yaml:1-57](), [GPT_SoVITS/TTS_infer_pack/TTS.py:299-354]()

### Environment Variables

Both APIs respect configuration from [config.py:1-219]():

| Variable | Source | Description |
|----------|--------|-------------|
| `is_half` | Environment or auto-detect | Enable FP16 precision |
| `infer_device` | Auto-detect | GPU device for inference |
| `api_port` | config.py | Default API port (9880) |

Sources: [config.py:127-145]()

---

## Model Version Compatibility

Different model versions have different inference paths and capabilities:

```mermaid
graph TB
    ModelLoad[Load SoVITS Checkpoint] --> DetectVersion[get_sovits_version_from_path_fast]
    DetectVersion --> V1V2{Version?}
    
    V1V2 -->|v1/v2| Synth1[SynthesizerTrn]
    V1V2 -->|v2Pro/Plus| Synth2[SynthesizerTrn + SV]
    V1V2 -->|v3| Synth3[SynthesizerTrnV3 + BigVGAN]
    V1V2 -->|v4| Synth4[SynthesizerTrnV3 + HiFiGAN]
    
    Synth1 --> DirectInfer[Direct Decode to 32kHz]
    Synth2 --> SVInfer[SV Embedding + Decode to 32kHz]
    Synth3 --> CFMInfer[CFM + BigVGAN to 24kHz]
    Synth4 --> CFMInfer2[CFM + HiFiGAN to 48kHz]
    
    Synth3 --> CheckLoRA{LoRA<br/>Weights?}
    Synth4 --> CheckLoRA
    
    CheckLoRA -->|Yes| LoadBase[Load Base Model]
    LoadBase --> ApplyLoRA[Apply LoRA Weights]
    ApplyLoRA --> MergeLoRA[Merge and Unload]
    CheckLoRA -->|No| LoadFull[Load Full Weights]
```

**Version-Specific Features:**

| Version | Architecture | Output SR | Vocoder | LoRA Support | Special Features |
|---------|-------------|-----------|---------|--------------|------------------|
| v1 | SynthesizerTrn | 32kHz | None | No | Original architecture |
| v2 | SynthesizerTrn | 32kHz | None | No | Improved training |
| v2Pro/Plus | SynthesizerTrn | 32kHz | None | No | Speaker verification embedding |
| v3 | SynthesizerTrnV3 | 24kHz | BigVGAN | Yes | CFM, 8GB VRAM training |
| v4 | SynthesizerTrnV3 | 48kHz | HiFiGAN | Yes | Fixed metallic artifacts |

Sources: [api.py:381-464](), [GPT_SoVITS/TTS_infer_pack/TTS.py:493-591](), [process_ckpt.py]()

---

## Deployment Recommendations

### Production Deployment

For production use, consider:

1. **Use api_v2.py**: More modern architecture, better parameter control
2. **Enable HTTPS**: Place behind reverse proxy (nginx, Apache)
3. **Set appropriate bind address**: Use `-a 0.0.0.0` for network access
4. **Resource limits**: Monitor GPU memory, implement request queuing
5. **Model caching**: Pre-load models on startup to avoid cold start latency
6. **Error logging**: Implement comprehensive error tracking

### Docker Deployment Example

```bash
# Build container with API exposed
docker run -it --gpus all \
  -p 9880:9880 \
  -v /path/to/models:/workspace/models \
  gpt-sovits:latest \
  python api_v2.py -c /workspace/configs/tts_infer.yaml -a 0.0.0.0 -p 9880
```

### Load Balancing

For high-throughput scenarios:
- Deploy multiple API instances across different GPUs
- Use load balancer (nginx, HAProxy) for request distribution
- Implement model sharding for different languages/speakers

Sources: [config.py:145](), [api_v2.py:568-576]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api.py](api.py)
- [config.py](config.py)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)
- [webui.py](webui.py)

</details>



This document covers the configuration system in GPT-SoVITS, including global system settings, model configurations, device management, and runtime parameters. The configuration system manages multiple interconnected components that control training, inference, and deployment settings.

For information about the web interfaces that use these configurations, see [Web Interface](#3). For details about the TTS inference pipeline configuration, see [Inference Pipeline](#2.4).

## Configuration Architecture

GPT-SoVITS uses a multi-layered configuration system with three primary sources: global settings in `config.py`, inference-specific settings in `TTS_Config` class, and training configurations in JSON/YAML files.

**Configuration Hierarchy and Code Entities**

```mermaid
graph TB
    subgraph ConfigFiles["Configuration Files"]
        configPy["config.py<br/>Config class"]
        ttsYaml["GPT_SoVITS/configs/tts_infer.yaml"]
        s1Yaml["GPT_SoVITS/configs/s1longer.yaml<br/>s1longer-v2.yaml"]
        s2Json["GPT_SoVITS/configs/s2.json<br/>s2v2Pro.json"]
    end
    
    subgraph GlobalVars["Global Variables in config.py"]
        pretrainedSovits["pretrained_sovits_name dict"]
        pretrainedGPT["pretrained_gpt_name dict"]
        sovitsRoot["SoVITS_weight_root list"]
        gptRoot["GPT_weight_root list"]
        isHalf["is_half bool"]
        inferDevice["infer_device torch.device"]
    end
    
    subgraph Classes["Configuration Classes"]
        ConfigClass["Config class<br/>lines 198-219"]
        TTSConfig["TTS_Config class<br/>TTS.py:217-410"]
    end
    
    subgraph EntryPoints["Entry Points"]
        webuiPy["webui.py<br/>imports config"]
        apiV2["api_v2.py<br/>uses TTS_Config"]
        s1Train["s1_train.py<br/>reads YAML"]
        s2Train["s2_train.py<br/>reads JSON"]
    end
    
    configPy --> GlobalVars
    configPy --> ConfigClass
    ttsYaml --> TTSConfig
    
    GlobalVars --> webuiPy
    ConfigClass --> webuiPy
    TTSConfig --> apiV2
    s1Yaml --> s1Train
    s2Json --> s2Train
    
    webuiPy -.sets env vars.-> s1Train
    webuiPy -.sets env vars.-> s2Train
```

Sources: [config.py:1-219](), [GPT_SoVITS/TTS_infer_pack/TTS.py:217-410](), [webui.py:71-85](), [api_v2.py:129-145]()
</thinking>

## Global System Configuration

The `Config` class in [config.py:198-219]() provides a simple container for system-wide settings. Most configuration logic uses module-level variables rather than class instances.

### Module-Level Configuration Variables

| Variable | Type | Purpose | Set By |
|----------|------|---------|--------|
| `pretrained_sovits_name` | `dict[str, str]` | Maps version strings to pretrained SoVITS paths | Static definition |
| `pretrained_gpt_name` | `dict[str, str]` | Maps version strings to pretrained GPT paths | Static definition |
| `SoVITS_weight_root` | `list[str]` | Directories for SoVITS checkpoints | Static definition |
| `GPT_weight_root` | `list[str]` | Directories for GPT checkpoints | Static definition |
| `is_half` | `bool` | FP16 mode enabled | `get_device_dtype_sm()` or env var |
| `infer_device` | `torch.device` | Primary inference device | `get_device_dtype_sm()` |
| `IS_GPU` | `bool` | GPU available flag | Hardware detection loop |
| `GPU_INFOS` | `list[str]` | GPU device descriptions | Hardware detection loop |
| `GPU_INDEX` | `set[int]` | Available GPU indices | Hardware detection loop |

Sources: [config.py:12-28](), [config.py:44-75](), [config.py:127-131](), [config.py:171-195]()
</old_str>

<new_str>
## Configuration Architecture

GPT-SoVITS uses a multi-layered configuration system with three primary sources: global settings in `config.py`, inference-specific settings in `TTS_Config` class, and training configurations in JSON/YAML files.

**Configuration Hierarchy and Code Entities**

```mermaid
graph TB
    subgraph ConfigFiles["Configuration Files"]
        configPy["config.py<br/>Config class"]
        ttsYaml["GPT_SoVITS/configs/tts_infer.yaml"]
        s1Yaml["GPT_SoVITS/configs/s1longer.yaml<br/>s1longer-v2.yaml"]
        s2Json["GPT_SoVITS/configs/s2.json<br/>s2v2Pro.json"]
    end
    
    subgraph GlobalVars["Global Variables in config.py"]
        pretrainedSovits["pretrained_sovits_name dict"]
        pretrainedGPT["pretrained_gpt_name dict"]
        sovitsRoot["SoVITS_weight_root list"]
        gptRoot["GPT_weight_root list"]
        isHalf["is_half bool"]
        inferDevice["infer_device torch.device"]
    end
    
    subgraph Classes["Configuration Classes"]
        ConfigClass["Config class<br/>lines 198-219"]
        TTSConfig["TTS_Config class<br/>TTS.py:217-410"]
    end
    
    subgraph EntryPoints["Entry Points"]
        webuiPy["webui.py<br/>imports config"]
        apiV2["api_v2.py<br/>uses TTS_Config"]
        s1Train["s1_train.py<br/>reads YAML"]
        s2Train["s2_train.py<br/>reads JSON"]
    end
    
    configPy --> GlobalVars
    configPy --> ConfigClass
    ttsYaml --> TTSConfig
    
    GlobalVars --> webuiPy
    ConfigClass --> webuiPy
    TTSConfig --> apiV2
    s1Yaml --> s1Train
    s2Json --> s2Train
    
    webuiPy -.sets env vars.-> s1Train
    webuiPy -.sets env vars.-> s2Train
```

Sources: [config.py:1-219](), [GPT_SoVITS/TTS_infer_pack/TTS.py:217-410](), [webui.py:71-85](), [api_v2.py:129-145]()

## Global System Configuration

The `Config` class in [config.py:198-219]() provides a simple container for system-wide settings. Most configuration logic uses module-level variables rather than class instances.

### Module-Level Configuration Variables

| Variable | Type | Purpose | Set By |
|----------|------|---------|--------|
| `pretrained_sovits_name` | `dict[str, str]` | Maps version strings to pretrained SoVITS paths | Static definition [config.py:12-19]() |
| `pretrained_gpt_name` | `dict[str, str]` | Maps version strings to pretrained GPT paths | Static definition [config.py:21-28]() |
| `SoVITS_weight_root` | `list[str]` | Directories for SoVITS checkpoints | Static definition [config.py:44-51]() |
| `GPT_weight_root` | `list[str]` | Directories for GPT checkpoints | Static definition [config.py:52-59]() |
| `is_half` | `bool` | FP16 mode enabled | `get_device_dtype_sm()` or env var [config.py:127-128]() |
| `infer_device` | `torch.device` | Primary inference device | `get_device_dtype_sm()` [config.py:194]() |
| `IS_GPU` | `bool` | GPU available flag | Hardware detection loop [config.py:189-192]() |
| `GPU_INFOS` | `list[str]` | GPU device descriptions | Hardware detection loop [config.py:186]() |
| `GPU_INDEX` | `set[int]` | Available GPU indices | Hardware detection loop [config.py:187]() |

Sources: [config.py:12-28](), [config.py:44-75](), [config.py:127-131](), [config.py:171-195]()

## Global System Configuration

The primary system configuration is managed through the `Config` class in `config.py`, which defines system-wide defaults and hardware detection.

### Core Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `exp_root` | Root directory for experiments | `"logs"` |
| `python_exec` | Python executable path | System executable |
| `is_half` | Half precision mode | Auto-detected |
| `infer_device` | Primary inference device | Auto-detected |
| `webui_port_main` | Main WebUI port | `9874` |
| `api_port` | API service port | `9880` |

### Model Path Configuration

**Path Resolution Functions and Data Flow**

```mermaid
graph TB
    subgraph Dictionaries["Dictionary Definitions"]
        pretrainedSovits["pretrained_sovits_name<br/>v1: s2G488k.pth<br/>v2: s2G2333k.pth<br/>v3: s2Gv3.pth<br/>v4: s2Gv4.pth<br/>v2Pro/v2ProPlus"]
        pretrainedGPT["pretrained_gpt_name<br/>v1-v2: .ckpt files<br/>v3-v4: s1v3.ckpt"]
        name2sovits["name2sovits_path<br/>i18n keys -> paths"]
        name2gpt["name2gpt_path<br/>i18n keys -> paths"]
    end
    
    subgraph Directories["Weight Directories"]
        sovitsWeights["SoVITS_weight_root<br/>SoVITS_weights<br/>SoVITS_weights_v2<br/>...v3, v4, v2Pro"]
        gptWeights["GPT_weight_root<br/>GPT_weights<br/>GPT_weights_v2<br/>...v3, v4, v2Pro"]
    end
    
    subgraph Functions["Path Resolution Functions"]
        getWeights["get_weights_names()<br/>lines 86-113"]
        customSort["custom_sort_key()<br/>lines 78-83"]
        changeChoices["change_choices()<br/>lines 116-122"]
    end
    
    pretrainedSovits --> getWeights
    pretrainedGPT --> getWeights
    name2sovits --> getWeights
    name2gpt --> getWeights
    sovitsWeights --> getWeights
    gptWeights --> getWeights
    
    getWeights --> customSort
    customSort --> getWeights
    getWeights --> changeChoices
    
    changeChoices --> GradioUpdate["Gradio dropdown update dicts"]
```

The `get_weights_names()` function scans weight directories and returns sorted lists of available checkpoints. It checks `os.path.exists()` for each pretrained path and scans directories for `.pth` (SoVITS) and `.ckpt` (GPT) files.

Sources: [config.py:12-28](), [config.py:29-43](), [config.py:44-75](), [config.py:78-122]()

### Hardware Detection and Device Management

The `get_device_dtype_sm(idx: int)` function at [config.py:149-168]() returns a 4-tuple: `(device, dtype, sm_version, mem_gb)`.

**Hardware Detection Logic**

```mermaid
graph TB
    getDevice["get_device_dtype_sm(idx)<br/>lines 149-168"]
    
    cudaAvailable{"torch.cuda.is_available()"}
    getCapability["torch.cuda.get_device_capability(idx)<br/>returns (major, minor)"]
    getName["torch.cuda.get_device_name(idx)"]
    getMem["torch.cuda.get_device_properties(idx).total_memory"]
    
    checkSM{"sm_version >= 5.3?<br/>mem_gb >= 4?"}
    check16Series{"16xx series?<br/>sm_version == 7.5"}
    checkSM61{"sm_version == 6.1 or 16xx?"}
    
    returnCPUFloat32["return (cpu, float32, 0.0, 0.0)"]
    returnCUDAFloat32["return (cuda, float32, sm, mem)"]
    returnCUDAFloat16["return (cuda, float16, sm, mem)"]
    
    getDevice --> cudaAvailable
    cudaAvailable -->|False| returnCPUFloat32
    cudaAvailable -->|True| getCapability
    getCapability --> getName
    getName --> getMem
    getMem --> checkSM
    checkSM -->|False| returnCPUFloat32
    checkSM -->|True| check16Series
    check16Series --> checkSM61
    checkSM61 -->|True| returnCUDAFloat32
    checkSM61 -->|False| returnCUDAFloat16
```

The function identifies 16-series GPUs by regex `r"16\d{2}"` and SM 7.5, forcing float32 for these cards. SM version is calculated as `major + minor / 10.0`.

Sources: [config.py:149-168]()

### Device Selection and Initialization

At module load, [config.py:174-195]() executes a loop that:
1. Calls `get_device_dtype_sm(i)` for each GPU index
2. Populates `GPU_INFOS` with device names for valid GPUs
3. Adds valid indices to `GPU_INDEX` set
4. Collects memory values in `memset`
5. Selects `infer_device` as the GPU with highest `(sm_version, mem_gb)` tuple
6. Sets `is_half = True` if any GPU supports float16

Sources: [config.py:174-195]()

## TTS Configuration System

The `TTS_Config` class in [GPT_SoVITS/TTS_infer_pack/TTS.py:217-410]() manages inference-specific configuration with automatic validation and version-specific fallbacks.

### TTS_Config Class Structure and Methods

```mermaid
graph TB
    subgraph ClassAttributes["Class Attributes"]
        defaultConfigs["default_configs: dict<br/>lines 218-317<br/>version -> config dict"]
        configsPath["configs_path: str<br/>GPT_SoVITS/configs/tts_infer.yaml"]
        currentConfigs["configs: dict<br/>Active runtime config"]
    end
    
    subgraph ConfigKeys["Configuration Keys"]
        device["device: str<br/>cuda or cpu"]
        isHalf["is_half: bool<br/>FP16 precision flag"]
        version["version: str<br/>v1, v2, v3, v4, v2Pro, v2ProPlus"]
        t2sPath["t2s_weights_path: str<br/>GPT checkpoint path"]
        vitsPath["vits_weights_path: str<br/>SoVITS checkpoint path"]
        bertPath["bert_base_path: str<br/>chinese-roberta-wwm-ext-large"]
        cnhubertPath["cnhuhbert_base_path: str<br/>chinese-hubert-base"]
    end
    
    subgraph Methods["Public Methods"]
        init["__init__(self, device, is_half, version)"]
        loadConfigs["_load_configs(self)<br/>lines 319-324<br/>reads YAML"]
        saveConfigs["save_configs(self)<br/>lines 326-331<br/>writes YAML"]
        updateConfigs["update_configs(self, **kwargs)<br/>lines 333-345<br/>validates paths"]
        updateVersion["update_version(self, version)<br/>lines 347-355<br/>switches version"]
        checkPath["_check_path(self, version)<br/>lines 357-368<br/>validates model files"]
        getDefaults["_get_defaults(self, version)<br/>lines 370-385<br/>retrieves defaults"]
        getLangSupport["get_language_support(self)<br/>lines 388-410<br/>returns lang dict"]
    end
    
    defaultConfigs --> init
    configsPath --> loadConfigs
    loadConfigs --> currentConfigs
    
    currentConfigs --> device
    currentConfigs --> isHalf
    currentConfigs --> version
    currentConfigs --> t2sPath
    currentConfigs --> vitsPath
    currentConfigs --> bertPath
    currentConfigs --> cnhubertPath
    
    init --> loadConfigs
    updateConfigs --> saveConfigs
    updateConfigs --> checkPath
    updateVersion --> getDefaults
    updateVersion --> checkPath
    checkPath -.validates.-> t2sPath
    checkPath -.validates.-> vitsPath
```

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:217-410]()

### Configuration Validation and Fallback Logic

The `_check_path()` method at [GPT_SoVITS/TTS_infer_pack/TTS.py:357-368]() validates model file existence:

1. Checks `os.path.isfile(self.configs["t2s_weights_path"])`
2. Checks `os.path.isfile(self.configs["vits_weights_path"])`
3. On failure, calls `_get_defaults(version)` to retrieve fallback paths
4. Calls `save_configs()` to persist corrected configuration

The `update_configs()` method at [GPT_SoVITS/TTS_infer_pack/TTS.py:333-345]() accepts `**kwargs` and:
- Updates `self.configs` dictionary with provided keys
- Calls `_check_path()` for validation
- Calls `save_configs()` to persist changes

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:333-368]()

### Configuration File Format

The YAML file at [GPT_SoVITS/configs/tts_infer.yaml]() stores user configuration under the `custom` key:

```yaml
custom:
  device: cuda
  is_half: true
  version: v2
  t2s_weights_path: GPT_SoVITS/pretrained_models/gsv-v2final-pretrained/s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt
  vits_weights_path: GPT_SoVITS/pretrained_models/gsv-v2final-pretrained/s2G2333k.pth
  bert_base_path: GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large
  cnhuhbert_base_path: GPT_SoVITS/pretrained_models/chinese-hubert-base
```

The file is read via `yaml.safe_load()` in `_load_configs()` and written via `yaml.safe_dump()` in `save_configs()`.

Sources: [GPT_SoVITS/configs/tts_infer.yaml:1-57](), [GPT_SoVITS/TTS_infer_pack/TTS.py:319-331]()

### Language Support Configuration

The `get_language_support()` method at [GPT_SoVITS/TTS_infer_pack/TTS.py:388-410]() returns version-specific language dictionaries:

| Version | Supported Languages | Dictionary Keys |
|---------|-------------------|-----------------|
| v1 | zh, en, ja | `all_zh`, `en`, `ja`, `zh`, `auto` |
| v2, v2Pro, v2ProPlus | zh, en, ja, ko, yue | `all_zh`, `all_yue`, `en`, `ja`, `ko`, `yue`, `zh`, `auto`, `auto_yue` |
| v3, v4 | zh, en, ja, ko, yue | Same as v2 |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:388-410]()

## Runtime Configuration Management

The [webui.py]() file manages runtime configuration via environment variables set with `os.environ[]` before spawning subprocesses via `subprocess.Popen()`.

### Environment Variable System

**Environment Variables Set by webui.py**

```mermaid
graph TB
    subgraph GlobalEnvSetup["Global Setup (lines 4-90)"]
        versionEnv["os.environ['version'] = 'v2Pro'<br/>line 4"]
        tempEnv["os.environ['TEMP'] = tmp_dir<br/>lines 21-34"]
        languageEnv["os.environ['language'] = language<br/>line 67"]
        proxyEnv["os.environ['no_proxy'] = 'localhost...'<br/>os.environ['all_proxy'] = ''<br/>lines 45-46"]
    end
    
    subgraph TrainingEnvVars["Training Process Env Vars"]
        cudaVisible["os.environ['_CUDA_VISIBLE_DEVICES']<br/>set in open1a, open1b, open1c<br/>lines 803, 894, 988"]
        isHalfEnv["os.environ['is_half']<br/>set in open1a, open1b, open1c<br/>lines 804, 885, 979"]
        bertPathEnv["os.environ['bert_pretrained_dir']<br/>set in open1a, line 794"]
        cnhubertPathEnv["os.environ['cnhubert_base_dir']<br/>set in open1b, line 883"]
        s2ConfigEnv["os.environ['s2config_path']<br/>set in open1c, line 978"]
    end
    
    subgraph InferenceEnvVars["Inference Process Env Vars"]
        gptPathEnv["os.environ['gpt_path']<br/>set in change_tts_inference<br/>line 341"]
        sovitsPathEnv["os.environ['sovits_path']<br/>line 342"]
        cnhubertBaseEnv["os.environ['cnhubert_base_path']<br/>line 343"]
        bertPathEnv2["os.environ['bert_path']<br/>line 344"]
        cudaVisibleInfer["os.environ['_CUDA_VISIBLE_DEVICES']<br/>line 345"]
        isHalfInfer["os.environ['is_half']<br/>line 346"]
        inferWebUIPort["os.environ['infer_ttswebui']<br/>line 347"]
        isShareEnv["os.environ['is_share']<br/>line 348"]
    end
    
    subgraph ProcessSpawning["Subprocess Spawning"]
        s1TrainPopen["Popen s1_train.py<br/>line 645"]
        s2TrainPopen["Popen s2_train.py<br/>line 553"]
        inferWebUIPopen["Popen inference_webui.py<br/>line 355"]
        datasetPopen["Popen 1-get-text.py<br/>2-get-hubert.py<br/>3-get-semantic.py"]
    end
    
    versionEnv --> s1TrainPopen
    versionEnv --> s2TrainPopen
    
    cudaVisible --> datasetPopen
    isHalfEnv --> datasetPopen
    bertPathEnv --> datasetPopen
    cnhubertPathEnv --> datasetPopen
    s2ConfigEnv --> datasetPopen
    
    gptPathEnv --> inferWebUIPopen
    sovitsPathEnv --> inferWebUIPopen
    cnhubertBaseEnv --> inferWebUIPopen
    bertPathEnv2 --> inferWebUIPopen
    cudaVisibleInfer --> inferWebUIPopen
    isHalfInfer --> inferWebUIPopen
    inferWebUIPort --> inferWebUIPopen
    isShareEnv --> inferWebUIPopen
```

Sources: [webui.py:1-90](), [webui.py:332-364](), [webui.py:780-811](), [webui.py:870-901](), [webui.py:960-995]()

### Dynamic Configuration Functions

**Key Configuration Functions in webui.py**

| Function | Lines | Purpose | Env Vars Set |
|----------|-------|---------|-------------|
| `set_default()` | 104-139 | Calculates batch sizes based on GPU memory | None (sets globals) |
| `fix_gpu_number(input)` | 145-151 | Validates GPU index | None |
| `fix_gpu_numbers(inputs)` | 154-161 | Validates GPU list | None |
| `change_tts_inference()` | 331-364 | Launches inference WebUI | `gpt_path`, `sovits_path`, `cnhubert_base_path`, `bert_path`, `_CUDA_VISIBLE_DEVICES`, `is_half`, `infer_ttswebui`, `is_share` |
| `open1a()` | 780-846 | BERT feature extraction | `inp_text`, `inp_wav_dir`, `exp_name`, `opt_dir`, `bert_pretrained_dir`, `i_part`, `all_parts`, `_CUDA_VISIBLE_DEVICES`, `is_half` |
| `open1b()` | 870-937 | Hubert/SV feature extraction | `inp_text`, `inp_wav_dir`, `exp_name`, `opt_dir`, `cnhubert_base_dir`, `sv_path`, `is_half`, `i_part`, `all_parts`, `_CUDA_VISIBLE_DEVICES` |
| `open1c()` | 960-1023 | Semantic token extraction | `inp_text`, `exp_name`, `opt_dir`, `pretrained_s2G`, `s2config_path`, `is_half`, `i_part`, `all_parts`, `_CUDA_VISIBLE_DEVICES` |
| `open1Ba()` | 489-572 | SoVITS training | None (writes tmp JSON config) |
| `open1Bb()` | 590-663 | GPT training | `_CUDA_VISIBLE_DEVICES`, `hz` |

The `set_default()` function at [webui.py:104-139]() calculates:
- `default_batch_size = int(minmem // 2)` for v1/v2
- `default_batch_size = int(minmem // 8)` for v3/v4 (higher memory usage)
- `default_batch_size_s1 = int(minmem // 2)` for GPT training

Sources: [webui.py:104-161](), [webui.py:331-364](), [webui.py:489-572](), [webui.py:590-663](), [webui.py:780-1023]()

## API Configuration

The [api_v2.py]() file uses `argparse` for command-line arguments and `pydantic` for request validation.

### Command-Line Arguments

**ArgumentParser Configuration (lines 129-145)**

```mermaid
graph TB
    subgraph ArgumentParser["ArgumentParser Setup"]
        bindAddr["--bind_addr / -a<br/>default: 127.0.0.1<br/>type: str"]
        port["--port / -p<br/>default: config.api_port (9880)<br/>type: int"]
        ttsConfig["--tts_config / -c<br/>default: None<br/>type: str"]
    end
    
    subgraph Initialization["API Initialization"]
        parseArgs["args = parser.parse_args()<br/>line 147"]
        createTTS["tts_pipeline = TTS(TTS_Config, args.tts_config)<br/>line 149"]
        createApp["app = FastAPI(lifespan=lifespan)<br/>line 151"]
        runUvicorn["uvicorn.run(app, host, port)<br/>line 505"]
    end
    
    bindAddr --> parseArgs
    port --> parseArgs
    ttsConfig --> parseArgs
    parseArgs --> createTTS
    parseArgs --> runUvicorn
    createTTS --> createApp
```

Sources: [api_v2.py:129-151](), [api_v2.py:505]()

### Request Model Configuration

**TTS_Request Pydantic Model (lines 150-173)**

| Field | Type | Default | Required | Description |
|-------|------|---------|----------|-------------|
| `text` | `str` | - | Yes | Text to synthesize |
| `text_lang` | `str` | - | Yes | Target language |
| `ref_audio_path` | `str` | - | Yes | Reference audio path |
| `prompt_lang` | `str` | `""` | No | Reference audio language |
| `prompt_text` | `str` | `""` | No | Reference audio text |
| `top_k` | `int` | `5` | No | Top-k sampling |
| `top_p` | `float` | `1.0` | No | Top-p sampling |
| `temperature` | `float` | `1.0` | No | Sampling temperature |
| `text_split_method` | `str` | `"cut5"` | No | Text segmentation method |
| `batch_size` | `int` | `1` | No | Parallel inference batch size |
| `speed_factor` | `float` | `1.0` | No | Speech speed multiplier |
| `split_bucket` | `bool` | `True` | No | Bucket splitting |
| `fragment_interval` | `float` | `0.3` | No | Pause duration between segments |
| `seed` | `int` | `-1` | No | Random seed |
| `parallel_infer` | `bool` | `True` | No | Enable parallel inference |
| `repetition_penalty` | `float` | `1.35` | No | Repetition penalty |

The model inherits from `pydantic.BaseModel` and provides automatic validation.

Sources: [api_v2.py:150-173]()

### API Configuration Endpoints

**Dynamic Configuration Endpoints**

| Endpoint | Lines | Method | Parameters | Effect |
|----------|-------|--------|------------|--------|
| `/set_gpt_weights` | 469-475 | GET | `weights_path: str` | Calls `tts_pipeline.init_t2s_weights(weights_path)` |
| `/set_sovits_weights` | 477-483 | GET | `weights_path: str` | Calls `tts_pipeline.init_vits_weights(weights_path)` |
| `/set_refer_audio` | 441-447 | GET | `refer_audio_path: str` | Sets `tts_pipeline.refer_audio_path` |
| `/control` | 485-489 | GET | `command: Literal["restart", "exit"]` | Calls `os.execl()` or `os._exit(0)` |
| `/tts` | 263-373 | POST | `TTS_Request` body | Main inference endpoint |
| `/health` | 492 | GET | None | Returns `{"status": "ok"}` |

The `/tts` endpoint at [api_v2.py:263-373]() performs:
1. Request validation via `TTS_Request` pydantic model
2. Parameter checking via `check_params()` at [api_v2.py:260-297]()
3. Audio streaming via `handle()` generator at [api_v2.py:176-257]()

Sources: [api_v2.py:176-257](), [api_v2.py:260-297](), [api_v2.py:263-373](), [api_v2.py:441-492]()

## Training Configuration Management

Training processes use JSON and YAML configuration files with version-specific parameters.

### Training Configuration Flow

```mermaid
graph TB
    subgraph "Configuration Templates"
        S1Config["s1longer.yaml / s1longer-v2.yaml<br/>GPT Training Config"]
        S2Config["s2.json / s2{version}.json<br/>SoVITS Training Config"]
    end
    
    subgraph "Dynamic Configuration"
        TempS1["tmp_s1.yaml<br/>Runtime GPT Config"]
        TempS2["tmp_s2.json<br/>Runtime SoVITS Config"]
    end
    
    subgraph "Training Parameters"
        BatchSize["batch_size<br/>Training Batch Size"]
        TotalEpoch["total_epoch<br/>Training Epochs"]
        SaveEpoch["save_every_epoch<br/>Checkpoint Frequency"]
        GPUNumbers["gpu_numbers<br/>GPU Assignment"]
        Precision["fp16_run / precision<br/>Training Precision"]
    end
    
    S1Config --> TempS1
    S2Config --> TempS2
    
    BatchSize --> TempS1
    BatchSize --> TempS2
    TotalEpoch --> TempS1
    TotalEpoch --> TempS2
    SaveEpoch --> TempS1
    SaveEpoch --> TempS2
    GPUNumbers --> TempS1
    GPUNumbers --> TempS2
    Precision --> TempS1
    Precision --> TempS2
    
    TempS1 --> S1Train["s1_train.py<br/>GPT Training Process"]
    TempS2 --> S2Train["s2_train.py<br/>SoVITS Training Process"]
```

Sources: [webui.py:490-584](), [webui.py:591-676]()

### Configuration Parameter Validation

Training configuration includes automatic parameter validation and adjustment:

- Batch size adjustment based on memory constraints
- Precision mode validation for device compatibility
- GPU availability checking
- Model path existence verification
- Automatic fallback to safe defaults

Sources: [webui.py:105-140](), [webui.py:520-534](), [webui.py:614-616]()

---

# Page: Text Processing

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py](GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/text/chinese.py](GPT_SoVITS/text/chinese.py)
- [GPT_SoVITS/text/chinese2.py](GPT_SoVITS/text/chinese2.py)
- [GPT_SoVITS/text/zh_normalization/num.py](GPT_SoVITS/text/zh_normalization/num.py)
- [GPT_SoVITS/text/zh_normalization/text_normlization.py](GPT_SoVITS/text/zh_normalization/text_normlization.py)
- [api_v2.py](api_v2.py)

</details>



## Overview

The Text Processing system converts raw text input into phoneme sequences, BERT features, and normalized text suitable for TTS generation. This system handles multi-language text with language-specific processing pipelines, text normalization, grapheme-to-phoneme (G2P) conversion, and linguistic feature extraction.

**Scope**: This page covers the general text processing architecture and normalization subsystems. For detailed language-specific implementations, see:
- Language detection and segmentation: [Language Detection and Segmentation](#4.1)
- Chinese text processing: [Chinese Text Processing](#4.2)
- Other language support: [Other Language Support](#4.3)

## Text Processing Pipeline

The text processing pipeline transforms raw text through multiple stages to produce model-ready features:

```mermaid
graph TB
    RawText["Raw Text Input"]
    TextPreprocessor["TextPreprocessor<br/>(TextPreprocessor.py)"]
    
    subgraph "Stage 1: Text Segmentation"
        ConsecutivePunct["replace_consecutive_punctuation()"]
        PreSeg["pre_seg_text()"]
        MethodSelect["text_split_method<br/>(cut0-cut5)"]
        Filter["filter_text()"]
        MergeShort["merge_short_text_in_array()"]
    end
    
    subgraph "Stage 2: Language Processing"
        LangDetect["LangSegmenter.getTexts()"]
        SegLoop["For each text segment"]
    end
    
    subgraph "Stage 3: Text Cleaning & G2P"
        CleanText["clean_text_inf()"]
        Normalize["Text Normalization<br/>(TextNormalizer)"]
        G2P["G2P Conversion<br/>(language-specific)"]
        Phonemes["Phoneme IDs<br/>word2ph mapping"]
    end
    
    subgraph "Stage 4: Feature Extraction"
        BERTCheck{Language<br/>== 'zh'?}
        BERTExtract["get_bert_feature()"]
        ZeroFeatures["Zero Tensor<br/>(1024, len(phones))"]
    end
    
    Output["Output:<br/>phones, bert_features, norm_text"]
    
    RawText --> TextPreprocessor
    TextPreprocessor --> ConsecutivePunct
    ConsecutivePunct --> PreSeg
    PreSeg --> MethodSelect
    MethodSelect --> Filter
    Filter --> MergeShort
    
    MergeShort --> LangDetect
    LangDetect --> SegLoop
    
    SegLoop --> CleanText
    CleanText --> Normalize
    Normalize --> G2P
    G2P --> Phonemes
    
    Phonemes --> BERTCheck
    BERTCheck -->|Yes| BERTExtract
    BERTCheck -->|No| ZeroFeatures
    BERTExtract --> Output
    ZeroFeatures --> Output
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-239]()

## Core Components

### TextPreprocessor Class

The `TextPreprocessor` class [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-58]() orchestrates the entire text processing workflow. It requires a BERT model, tokenizer, and device for initialization.

**Key Methods**:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `preprocess()` | Main entry point for batch text processing | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:59-75]() |
| `pre_seg_text()` | Text segmentation and validation | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:77-115]() |
| `get_phones_and_bert()` | Language-aware processing pipeline | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189]() |
| `clean_text_inf()` | Text normalization and G2P conversion | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:206-210]() |
| `get_bert_feature()` | BERT embedding extraction | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-204]() |

### Code Entity Relationships

```mermaid
graph TB
    TP["TextPreprocessor"]
    BERT["AutoModelForMaskedLM<br/>AutoTokenizer"]
    LS["LangSegmenter"]
    
    subgraph "Chinese Processing"
        ChineseG2P["chinese.g2p()<br/>chinese2.g2p()"]
        ToneSandhi["ToneSandhi"]
        TextNorm["TextNormalizer"]
        G2PW["G2PWPinyin"]
        Jieba["jieba_fast.posseg"]
    end
    
    subgraph "Normalization"
        NumNorm["num.py<br/>replace_number()<br/>replace_frac()<br/>replace_percentage()"]
        ChronoNorm["chronology.py<br/>replace_date()<br/>replace_time()"]
        PhoneNorm["phonecode.py<br/>replace_mobile()<br/>replace_phone()"]
    end
    
    CleanText["clean_text()<br/>(text.cleaner)"]
    Sequence["cleaned_text_to_sequence()"]
    
    TP --> LS
    TP --> BERT
    TP --> CleanText
    
    CleanText --> ChineseG2P
    ChineseG2P --> ToneSandhi
    ChineseG2P --> TextNorm
    ChineseG2P --> G2PW
    ChineseG2P --> Jieba
    
    TextNorm --> NumNorm
    TextNorm --> ChronoNorm
    TextNorm --> PhoneNorm
    
    CleanText --> Sequence
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:1-239](), [GPT_SoVITS/text/chinese.py:1-195](), [GPT_SoVITS/text/chinese2.py:1-340]()

### Text Segmentation Strategy

The system provides multiple text splitting methods to handle different input formats:

| Method | Description | Implementation |
|--------|-------------|----------------|
| `cut0` | No splitting | Returns text as-is |
| `cut1` | Split on 4 punctuation marks | Splits on `。，？！` |
| `cut2` | Split on 2 punctuation marks | Splits on `。？` |
| `cut3` | Split on Chinese sentence-end marks | Splits on `。！？` |
| `cut4` | Split on English sentence-end marks | Splits on `.!?` |
| `cut5` | Custom split method | Based on `\n` splits |

Merged short segments are combined if below a threshold [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:34-49]() to ensure efficient processing.

**Sources**: [GPT_SoVITS/TTS_infer_pack/text_segmentation_method.py]()

## Text Normalization System

### TextNormalizer Architecture

The `TextNormalizer` class [GPT_SoVITS/text/zh_normalization/text_normlization.py:61-176]() provides comprehensive Chinese text normalization through a rule-based pipeline:

```mermaid
graph LR
    Input["Raw Chinese Text"]
    
    subgraph "Character Conversion"
        Trad2Simp["Traditional → Simplified<br/>tranditional_to_simplified()"]
        FullToHalf["Fullwidth → Halfwidth<br/>F2H_ASCII_LETTERS<br/>F2H_DIGITS<br/>F2H_SPACE"]
    end
    
    subgraph "NSW Verbalization"
        DateProc["Date Processing<br/>RE_DATE, RE_DATE2<br/>replace_date()"]
        TimeProc["Time Processing<br/>RE_TIME, RE_TIME_RANGE<br/>replace_time()"]
        NumProc["Number Processing<br/>RE_NUMBER, RE_FRAC<br/>RE_PERCENTAGE"]
        PhoneProc["Phone Number<br/>RE_MOBILE_PHONE<br/>RE_TELEPHONE"]
        MathProc["Math Operations<br/>RE_ASMD, RE_POWER<br/>replace_asmd()"]
        MeasureProc["Measurements<br/>RE_TEMPERATURE<br/>replace_measure()"]
    end
    
    PostReplace["Post-processing<br/>_post_replace()"]
    Output["Normalized Text"]
    
    Input --> Trad2Simp
    Trad2Simp --> FullToHalf
    FullToHalf --> DateProc
    DateProc --> TimeProc
    TimeProc --> NumProc
    NumProc --> PhoneProc
    PhoneProc --> MathProc
    MathProc --> MeasureProc
    MeasureProc --> PostReplace
    PostReplace --> Output
```

**Sources**: [GPT_SoVITS/text/zh_normalization/text_normlization.py:61-176]()

### Number Normalization

The number normalization module [GPT_SoVITS/text/zh_normalization/num.py]() converts various numeric expressions to Chinese characters:

**Supported Number Formats**:

| Format | Regular Expression | Handler Function | Example |
|--------|-------------------|------------------|---------|
| Fractions | `RE_FRAC` | `replace_frac()` | `3/4` → `四分之三` |
| Percentages | `RE_PERCENTAGE` | `replace_percentage()` | `50%` → `百分之五十` |
| Negative numbers | `RE_INTEGER` | `replace_negative_num()` | `-10` → `负十` |
| Decimals | `RE_DECIMAL_NUM` | `replace_number()` | `3.14` → `三点一四` |
| Ranges | `RE_RANGE` | `replace_range()` | `10-20` → `十到二十` |
| Math operations | `RE_ASMD` | `replace_asmd()` | `3+5` → `3加5` |
| Version numbers | `RE_VERSION_NUM` | `replace_vrsion_num()` | `1.2.3` → `一点二点三` |

**Cardinal Number Conversion**:

The `verbalize_cardinal()` function [GPT_SoVITS/text/zh_normalization/num.py:293-306]() converts numeric strings to Chinese using place-value units:

```python
DIGITS = {str(i): tran for i, tran in enumerate("零一二三四五六七八九")}
UNITS = OrderedDict({1: "十", 2: "百", 3: "千", 4: "万", 8: "亿"})
```

Example: `1234` → `一千二百三十四`

**Sources**: [GPT_SoVITS/text/zh_normalization/num.py:1-340]()

### Quantifier Handling

Positive integers followed by quantifiers [GPT_SoVITS/text/zh_normalization/num.py:175-191]() receive special treatment:

- Pattern: `(\d+)([多余几\+])?` + quantifier
- `二` is converted to `两` before measure words
- Example: `2个` → `两个`, `3多天` → `三多天`

**Sources**: [GPT_SoVITS/text/zh_normalization/num.py:34-191]()

## Chinese G2P Conversion

### Two Implementation Variants

The system provides two Chinese G2P implementations with different pinyin prediction strategies:

| File | Pinyin Method | Features | Use Case |
|------|---------------|----------|----------|
| `chinese.py` | `pypinyin` | Basic pinyin, fast | Default, simpler texts |
| `chinese2.py` | `G2PWPinyin` (optional) | Context-aware polyphone disambiguation | Better accuracy, configurable via `is_g2pw` flag |

**Sources**: [GPT_SoVITS/text/chinese.py:1-195](), [GPT_SoVITS/text/chinese2.py:1-340]()

### G2P Pipeline

```mermaid
graph TB
    Input["Chinese Text"]
    Normalize["text_normalize()<br/>TextNormalizer"]
    Split["Split on punctuation<br/>pattern = punctuation regex"]
    
    subgraph "G2PW Path (chinese2.py)"
        G2PWRoute["is_g2pw == True"]
        FullSentence["g2pw.lazy_pinyin()<br/>Full sentence inference"]
        PolyDisambig["correct_pronunciation()<br/>Polyphone disambiguation"]
    end
    
    subgraph "PyPinyin Path (chinese.py/chinese2.py)"
        PyPinyinRoute["is_g2pw == False"]
        WordSegment["jieba_fast.posseg.lcut()<br/>Word segmentation"]
        GetPinyin["lazy_pinyin()<br/>INITIALS + FINALS_TONE3"]
    end
    
    ToneSandhi["ToneSandhi.modified_tone()<br/>Tone sandhi rules"]
    Erhua["_merge_erhua()<br/>Erhua suffix handling"]
    
    MapSymbols["Map to opencpop-strict.txt<br/>pinyin_to_symbol_map"]
    
    Output["phones: list<br/>word2ph: list"]
    
    Input --> Normalize
    Normalize --> Split
    Split --> G2PWRoute
    Split --> PyPinyinRoute
    
    G2PWRoute --> FullSentence
    FullSentence --> PolyDisambig
    
    PyPinyinRoute --> WordSegment
    WordSegment --> GetPinyin
    
    PolyDisambig --> ToneSandhi
    GetPinyin --> ToneSandhi
    
    ToneSandhi --> Erhua
    Erhua --> MapSymbols
    MapSymbols --> Output
```

**Sources**: [GPT_SoVITS/text/chinese.py:76-168](), [GPT_SoVITS/text/chinese2.py:73-295]()

### Tone Sandhi Processing

The `ToneSandhi` class [GPT_SoVITS/text/tone_sandhi.py]() applies Chinese tone change rules:

- **Third tone sandhi**: Two consecutive third tones → first becomes second tone
- **"一" (one) tone changes**: Context-dependent tone variations
- **"不" (not) tone changes**: Tone varies based on following syllable
- **Pre-merge processing**: Combines certain word patterns before tone modification

**Sources**: [GPT_SoVITS/text/tone_sandhi.py]()

### Erhua (儿化音) Handling

The `_merge_erhua()` function [GPT_SoVITS/text/chinese2.py:142-177]() handles the "r-coloring" suffix common in Beijing Mandarin:

- Checks word against `must_erhua` and `not_erhua` sets [GPT_SoVITS/text/chinese2.py:93-139]()
- Merges "儿" suffix with preceding syllable
- Adjusts final to match preceding syllable's tone
- Example: `小院儿` → special merged pronunciation

**Sources**: [GPT_SoVITS/text/chinese2.py:93-177]()

### Pinyin Symbol Mapping

Pinyin syllables are mapped to phonetic symbols via `opencpop-strict.txt` [GPT_SoVITS/text/chinese.py:14-17]():

```
Format: pinyin\tinitial final
Example: ni\tn i
```

The G2P process:
1. Splits pinyin into initial and final
2. Applies syllable-specific transformations [GPT_SoVITS/text/chinese.py:121-160]()
3. Maps to symbols: `new_c, new_v = pinyin_to_symbol_map[pinyin].split(" ")`
4. Appends tone number to final: `new_v = new_v + tone`

**Sources**: [GPT_SoVITS/text/chinese.py:14-168]()

## Punctuation Handling

### Punctuation Replacement

The system normalizes punctuation marks to a standardized set [GPT_SoVITS/text/chinese.py:26-55]():

```python
rep_map = {
    "：": ",", "；": ",", "，": ",", "。": ".",
    "！": "!", "？": "?", "\n": ".",
    "·": ",", "、": ",", "...": "…",
    "$": ".", "/": ",", "—": "-",
    "~": "…", "～": "…"
}
```

After replacement:
- Filters non-Chinese characters and non-punctuation [GPT_SoVITS/text/chinese.py:53]()
- Collapses consecutive punctuation marks [GPT_SoVITS/text/chinese.py:69-73]()

**Sources**: [GPT_SoVITS/text/chinese.py:26-74]()

## Language-Specific Processing Flow

The `get_phones_and_bert()` method [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189]() routes text through language-specific pipelines:

```mermaid
graph TB
    Input["text, language"]
    LangSwitch{Language Mode}
    
    AllZh["all_zh<br/>Force Chinese"]
    AllYue["all_yue<br/>Force Cantonese"]
    AllJa["all_ja<br/>Force Japanese"]
    AllKo["all_ko<br/>Force Korean"]
    EnOnly["en<br/>English only"]
    Auto["auto<br/>Auto-detect"]
    AutoYue["auto_yue<br/>Auto + Yue conversion"]
    Other["Other<br/>(zh/ja/ko)"]
    
    LangSeg["LangSegmenter.getTexts()"]
    
    ProcessLoop["For each segment:<br/>clean_text_inf()<br/>get_bert_inf()"]
    
    ConcatFeatures["Concatenate:<br/>phones, bert, norm_text"]
    
    Output["phones, bert_features, norm_text"]
    
    Input --> LangSwitch
    LangSwitch --> AllZh
    LangSwitch --> AllYue
    LangSwitch --> AllJa
    LangSwitch --> AllKo
    LangSwitch --> EnOnly
    LangSwitch --> Auto
    LangSwitch --> AutoYue
    LangSwitch --> Other
    
    AllZh --> LangSeg
    AllYue --> LangSeg
    AllJa --> LangSeg
    AllKo --> LangSeg
    EnOnly --> ProcessLoop
    Auto --> LangSeg
    AutoYue --> LangSeg
    Other --> LangSeg
    
    LangSeg --> ProcessLoop
    ProcessLoop --> ConcatFeatures
    ConcatFeatures --> Output
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189]()

## BERT Feature Extraction

### Feature Extraction Process

For Chinese text only, the system extracts BERT embeddings [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222]():

1. **Tokenization**: Text is tokenized using `AutoTokenizer`
2. **Model inference**: BERT model produces hidden states
3. **Layer selection**: Concatenates last 2 hidden layers [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:197]()
4. **Phone-level alignment**: Features are repeated according to `word2ph` mapping [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:199-203]()
5. **Output shape**: `(1024, num_phones)` tensor

**Non-Chinese languages**: Zero tensor of shape `(1024, len(phones))` [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:217-220]()

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222]()

## Output Format

The text processing system produces three outputs for each text segment:

### Phones (Phoneme Sequence)

- **Type**: `List[int]`
- **Content**: Phoneme IDs mapped from symbol strings
- **Mapping**: Via `cleaned_text_to_sequence()` [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:209]()
- **Version-dependent**: Symbol sets vary by model version (v1, v2)

### Word2ph Mapping

- **Type**: `List[int]`
- **Content**: Number of phonemes per character/word
- **Purpose**: Aligns character-level features to phone-level
- **Example**: `"你好"` with word2ph `[2, 2]` means 2 phones each

### BERT Features

- **Type**: `torch.Tensor`
- **Shape**: `(1024, num_phones)`
- **Content**: 
  - Chinese: Contextualized embeddings from BERT
  - Other languages: Zero tensor
- **Device**: Moved to model device (CPU/CUDA)

### Normalized Text

- **Type**: `str`
- **Content**: Cleaned, normalized text after all transformations
- **Purpose**: Human-readable reference of processed text

**Complete Output Structure**:

```python
{
    "phones": [23, 45, 67, ...],           # List of phoneme IDs
    "bert_features": torch.Tensor(1024, N), # BERT embeddings
    "norm_text": "你好世界"                   # Normalized text
}
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:59-75](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:206-222]()

---

# Page: Language Detection and Segmentation

# Language Detection and Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py](GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py)
- [GPT_SoVITS/text/chinese.py](GPT_SoVITS/text/chinese.py)
- [GPT_SoVITS/text/chinese2.py](GPT_SoVITS/text/chinese2.py)
- [GPT_SoVITS/text/zh_normalization/num.py](GPT_SoVITS/text/zh_normalization/num.py)
- [GPT_SoVITS/text/zh_normalization/text_normlization.py](GPT_SoVITS/text/zh_normalization/text_normlization.py)

</details>



GPT-SoVITS provides automatic language detection and text segmentation to handle mixed-language input. The system segments text into language-specific chunks and routes each segment to the appropriate text processing pipeline. This enables seamless handling of multilingual text without manual language annotation.

The language detection system supports Chinese (Simplified), English, Japanese, Korean, and Cantonese, with different operating modes for single-language, mixed-language, and auto-detection scenarios.

## Overview

The language detection and segmentation system operates through several components:

**Language Detection Pipeline**
```mermaid
graph TD
    UserText["User Input Text"] --> LangMode["Language Mode Selection"]
    LangMode --> AllZh["all_zh / all_ja / all_ko / all_yue"]
    LangMode --> SingleLang["zh / ja / ko / yue"]
    LangMode --> Auto["auto / auto_yue"]
    LangMode --> English["en"]
    
    AllZh --> ForceLanguage["Force all text to specified language"]
    English --> ForceLanguage
    
    SingleLang --> LangSegmenter["LangSegmenter.getTexts()"]
    Auto --> LangSegmenter
    
    LangSegmenter --> LanguageDetection["fast_langdetect detection"]
    LanguageDetection --> LangSplitter["split_lang.LangSplitter"]
    LangSplitter --> Segments["Language-tagged segments"]
    
    ForceLanguage --> TextProcessing["Text Processing Pipeline"]
    Segments --> TextProcessing
```

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189](), [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:77-213]()

## Language Modes

The TTS system supports multiple language modes configured through the `text_lang` parameter. The available modes depend on the model version:

### Version-Specific Language Support

| Mode | v1 Support | v2+ Support | Description |
|------|-----------|-------------|-------------|
| `auto` | ✓ | ✓ | Auto-detect languages and segment |
| `auto_yue` | ✗ | ✓ | Auto-detect, treat Chinese as Cantonese |
| `en` | ✓ | ✓ | Treat all text as English |
| `zh` | ✓ | ✓ | Mixed Chinese-English, detect boundaries |
| `ja` | ✓ | ✓ | Mixed Japanese-English, detect boundaries |
| `yue` | ✗ | ✓ | Mixed Cantonese-English, detect boundaries |
| `ko` | ✗ | ✓ | Mixed Korean-English, detect boundaries |
| `all_zh` | ✓ | ✓ | Force all text as Chinese |
| `all_ja` | ✓ | ✓ | Force all text as Japanese |
| `all_yue` | ✗ | ✓ | Force all text as Cantonese |
| `all_ko` | ✗ | ✓ | Force all text as Korean |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:275-277]()

### Language Mode Processing

**Mode-Based Text Processing Flow**
```mermaid
graph TD
    InputText["Input Text + Language Mode"] --> ModeCheck{Language Mode Type}
    
    ModeCheck --> ForcedMode["all_zh / all_yue / all_ja / all_ko"]
    ModeCheck --> EnglishMode["en"]
    ModeCheck --> MixedMode["zh / ja / ko / yue"]
    ModeCheck --> AutoMode["auto / auto_yue"]
    
    ForcedMode --> DirectProcess["Direct processing without segmentation"]
    EnglishMode --> DirectProcess
    
    MixedMode --> LangSegmenter1["LangSegmenter.getTexts(default_lang)"]
    AutoMode --> LangSegmenter2["LangSegmenter.getTexts()"]
    
    LangSegmenter1 --> EnglishFilter["Split English vs non-English"]
    LangSegmenter2 --> MultiLanguageSegment["Detect zh/ja/ko/yue boundaries"]
    
    EnglishFilter --> LanguageSegments["Language-tagged segments"]
    MultiLanguageSegment --> LanguageSegments
    
    DirectProcess --> CleanText["clean_text()"]
    LanguageSegments --> CleanText
```

In mixed language modes (e.g., `zh`, `ja`), the system distinguishes between English segments and the specified language, but treats the specified language uniformly. For example, in `zh` mode, Japanese characters would be processed as Chinese.

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:127-169]()

## LangSegmenter Architecture

The `LangSegmenter` class in [GPT_SoVITS/text/LangSegmenter/langsegmenter.py]() implements the core language detection and segmentation logic. It uses two external libraries:

1. **fast_langdetect**: Detects language of text segments
2. **split_lang.LangSplitter**: Splits text into character-level language boundaries

**LangSegmenter Component Architecture**
```mermaid
graph TD
    LangSegmenter["LangSegmenter.getTexts()"] --> Detector["fast_langdetect.detect()"]
    LangSegmenter --> Splitter["split_lang.LangSplitter"]
    
    Detector --> LangMap["DEFAULT_LANG_MAP mapping"]
    Splitter --> CharLevel["Character-level language tags"]
    
    LangMap --> Validation["Language validation"]
    CharLevel --> Merging["Merge consecutive same-language chars"]
    
    Validation --> PostProcess["Post-processing rules"]
    Merging --> PostProcess
    
    PostProcess --> EnglishPattern["full_en() regex check"]
    PostProcess --> JapanesePattern["split_jako('ja') detection"]
    PostProcess --> KoreanPattern["split_jako('ko') detection"]
    PostProcess --> CJKPattern["full_cjk() fallback"]
    PostProcess --> DigitHandling["Digit language inheritance"]
    
    EnglishPattern --> SegmentOutput["List[dict] with 'lang' and 'text'"]
    JapanesePattern --> SegmentOutput
    KoreanPattern --> SegmentOutput
    CJKPattern --> SegmentOutput
    DigitHandling --> SegmentOutput
```

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:77-213]()

### Language Code Mapping

The `DEFAULT_LANG_MAP` normalizes language detection results into supported language codes:

| Detected Code | Mapped Code | Notes |
|---------------|-------------|-------|
| `zh` | `zh` | Chinese Simplified |
| `yue` | `zh` | Cantonese mapped to Chinese |
| `wuu` | `zh` | Wu Chinese mapped to Chinese |
| `zh-cn` | `zh` | Mainland Chinese |
| `zh-tw` | `x` | Traditional Chinese marked as unknown |
| `ko` | `ko` | Korean |
| `ja` | `ja` | Japanese |
| `en` | `en` | English |

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:78-88]()

## Language Detection Process

The language detection process involves multiple stages of analysis and refinement:

### Stage 1: Initial Detection

**Initial Language Detection**
```mermaid
graph TD
    InputText["Input Text"] --> SplitWords["Split by whitespace"]
    SplitWords --> WordDetection["fast_langdetect.detect() per word"]
    WordDetection --> LangSplitter["split_lang.LangSplitter character analysis"]
    
    LangSplitter --> CharTags["Character-level language tags"]
    CharTags --> MergeConsecutive["Merge consecutive same-language characters"]
    MergeConsecutive --> InitialSegments["Initial language segments"]
```

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:90-130]()

### Stage 2: Refinement and Pattern Matching

After initial detection, the system applies pattern-based refinement:

**Pattern-Based Refinement**
```mermaid
graph TD
    InitialSegments["Initial Segments"] --> EnglishCheck["Check full_en() regex"]
    
    EnglishCheck --> EnglishMatch["Pure English segment"]
    EnglishCheck --> NonEnglish["Contains non-English"]
    
    EnglishMatch --> Validated["Mark as 'en'"]
    
    NonEnglish --> JapaneseCheck["split_jako('ja') detection"]
    JapaneseCheck --> JapaneseFound["Japanese characters found"]
    JapaneseCheck --> NoJapanese["No Japanese"]
    
    JapaneseFound --> JaSegments["Split into Japanese/other segments"]
    NoJapanese --> KoreanCheck["split_jako('ko') detection"]
    
    KoreanCheck --> KoreanFound["Korean characters found"]
    KoreanCheck --> NoKorean["No Korean"]
    
    KoreanFound --> KoSegments["Split into Korean/other segments"]
    NoKorean --> CJKCheck["full_cjk() check"]
    
    CJKCheck --> CJKMatch["All CJK characters"]
    CJKCheck --> NotCJK["Mixed or unknown"]
    
    CJKMatch --> ZhSegment["Mark as 'zh'"]
    NotCJK --> UnknownSegment["Mark as 'x'"]
    
    Validated --> FinalSegments["Final Language Segments"]
    JaSegments --> FinalSegments
    KoSegments --> FinalSegments
    ZhSegment --> FinalSegments
    UnknownSegment --> FinalSegments
```

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:131-213]()

### Pattern Detection Functions

The system uses specialized pattern detection functions:

| Function | Purpose | Pattern |
|----------|---------|---------|
| `full_en()` | Detect pure English | `^[a-zA-Z\s.,!?;:'"\-()]+$` |
| `full_cjk()` | Detect CJK characters | `^[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff]+$` |
| `split_jako()` | Detect Japanese/Korean | Character range analysis |

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:17-66]()

### Special Cases

**Digit Language Assignment**
```mermaid
graph TD
    DigitSegment["Digit Segment"] --> CheckPrevious{Previous segment exists?}
    
    CheckPrevious --> HasPrevious["Yes"]
    CheckPrevious --> NoPrevious["No"]
    
    HasPrevious --> InheritLang["Inherit previous segment language"]
    NoPrevious --> DefaultLang["Use default_lang parameter"]
    
    InheritLang --> AssignedDigit["Digit with language tag"]
    DefaultLang --> AssignedDigit
```

Digits and numbers inherit the language of the preceding text segment. If no previous segment exists, they use the `default_lang` parameter passed to `getTexts()`.

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:175-186]()

## Segment Output Format

The `LangSegmenter.getTexts()` method returns a list of dictionaries:

```python
[
    {"lang": "zh", "text": "这是中文"},
    {"lang": "en", "text": "This is English"},
    {"lang": "ja", "text": "これは日本語です"}
]
```

Each segment contains:
- `lang`: Language code (`zh`, `en`, `ja`, `ko`, `yue`, or `x` for unknown)
- `text`: Text content for that segment

Sources: [GPT_SoVITS/text/LangSegmenter/langsegmenter.py:90-213]()

## Integration with Text Processing

The segmented output flows into the text processing pipeline via `TextPreprocessor.get_phones_and_bert()`:

**Segment Processing Integration**
```mermaid
graph TD
    Segments["Language Segments"] --> Iteration["Iterate through segments"]
    
    Iteration --> CleanText["clean_text(text, lang, version)"]
    CleanText --> Phones["phones, word2ph, norm_text"]
    
    Phones --> BertCheck{lang == 'zh'?}
    BertCheck --> YesBert["get_bert_feature(norm_text, word2ph)"]
    BertCheck --> NoBert["Zero tensor (1024, len(phones))"]
    
    YesBert --> BertFeatures["BERT features"]
    NoBert --> BertFeatures
    
    BertFeatures --> Concatenation["Concatenate all segments"]
    Concatenation --> FinalOutput["phones[], bert_tensor, norm_text"]
```

For Chinese segments, BERT features are extracted using `get_bert_feature()`. For all other languages, zero tensors are used as placeholder BERT features.

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:172-189](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:212-222]()

## Language-Specific Processing Modules

Each supported language has a dedicated processing module that handles text normalization and G2P conversion.

### Japanese Processing (`japanese.py`)

**Japanese G2P Pipeline**
```mermaid
graph TD
    JapaneseText["Japanese Text"] --> TextNorm["symbols_to_japanese()"]
    TextNorm --> PyOpenJTalk["pyopenjtalk.g2p()"]
    PyOpenJTalk --> UserDict["User Dictionary Lookup"]
    UserDict --> ProsodyExt["pyopenjtalk_g2p_prosody()"]
    ProsodyExt --> PostProcess["post_replace_ph()"]
    PostProcess --> JaPhonemes["Japanese Phonemes"]
    
    UserDictCSV["ja_userdic/userdict.csv"] --> UserDictBin["ja_userdic/user.dict"]
    UserDictBin --> UserDict
```

Key functions:
- `preprocess_jap()`: Main preprocessing with optional prosody
- `pyopenjtalk_g2p_prosody()`: Extracts phonemes with prosodic symbols
- `g2p()`: Entry point function returning phoneme list

Sources: [GPT_SoVITS/text/japanese.py:151-171](), [GPT_SoVITS/text/japanese.py:183-256](), [GPT_SoVITS/text/japanese.py:267-271]()

### Korean Processing (`korean.py`)

The Korean module uses `g2pk2.G2p` for romanization and handles number-to-Hangul conversion:

Key features:
- **Number Normalization**: `hangul_number()` converts digits to Korean numerals
- **Jamo Decomposition**: `divide_hangul()` splits Hangul into constituent parts
- **Windows Compatibility**: Special handling for path encoding issues
- **IPA Conversion**: `korean_to_ipa()` for phonetic representation

Sources: [GPT_SoVITS/text/korean.py:183-259](), [GPT_SoVITS/text/korean.py:292-298](), [GPT_SoVITS/text/korean.py:324-332]()

### Cantonese Processing (`cantonese.py`)

**Cantonese Processing Flow**
```mermaid
graph TD
    CantoneseText["Cantonese Text"] --> TextNorm["text_normalize()"]
    TextNorm --> Jyutping["ToJyutping.get_jyutping_list()"]
    Jyutping --> InitialFinal["jyuping_to_initials_finals_tones()"]
    InitialFinal --> YPrefix["Add 'Y' Prefix"]
    YPrefix --> CantPhonemes["Cantonese Phonemes"]
    
    subgraph "Phoneme Structure"
        InitialFinal --> Initials["Initial Consonants"]
        InitialFinal --> Finals["Final Vowels + Tones"]
        Finals --> ToneMarking["Tone Numbers (1-6)"]
    end
```

The Cantonese module adds a "Y" prefix to phonemes to prevent conflicts with Mandarin Chinese phonemes in the symbol system.

Sources: [GPT_SoVITS/text/cantonese.py:118-173](), [GPT_SoVITS/text/cantonese.py:176-194](), [GPT_SoVITS/text/cantonese.py:203-212]()

## Symbol System and Version Management

The system supports two symbol set versions with different language coverage:

### Symbol Set Comparison

| Component | Version 1 (`symbols.py`) | Version 2 (`symbols2.py`) |
|-----------|-------------------------|---------------------------|
| Chinese Phonemes | ✓ (with tones 1-5) | ✓ (with tones 1-5) |
| Japanese Phonemes | ✓ (basic set) | ✓ (with prosody markers) |
| English ARPA | ✓ | ✓ |
| Korean Phonemes | ✗ | ✓ (`ko_symbols`) |
| Cantonese Phonemes | ✗ | ✓ (`yue_symbols`) |
| Prosody Markers | ✗ | ✓ (`[`, `]`) |

**Symbol Integration Architecture**
```mermaid
graph TD
    SymbolSources["Symbol Sources"] --> Pad["pad: '_'"]
    SymbolSources --> ChineseSymbols["c + v (Chinese)"]
    SymbolSources --> JapaneseSymbols["ja_symbols"]
    SymbolSources --> EnglishSymbols["arpa (English)"]
    SymbolSources --> PunctuationSymbols["pu_symbols"]
    
    subgraph "Version 2 Extensions"
        KoreanSymbols["ko_symbols (Korean)"]
        CantoneseSymbols["yue_symbols (Cantonese)"] 
        ProsodyMarkers["'[', ']' (Prosody)"]
    end
    
    Pad --> SymbolsV1["symbols (v1)"]
    ChineseSymbols --> SymbolsV1
    JapaneseSymbols --> SymbolsV1
    EnglishSymbols --> SymbolsV1
    PunctuationSymbols --> SymbolsV1
    
    SymbolsV1 --> SymbolsV2["symbols (v2)"]
    KoreanSymbols --> SymbolsV2
    CantoneseSymbols --> SymbolsV2
    ProsodyMarkers --> SymbolsV2
```

Sources: [GPT_SoVITS/text/symbols.py:396-397](), [GPT_SoVITS/text/symbols2.py:782-788]()

## Integration with Text Cleaner

The `clean_text()` function in `cleaner.py` orchestrates the entire multi-language processing pipeline:

**Text Cleaning Pipeline**
```mermaid
graph TD
    InputText["Input Text"] --> VersionCheck["Version Detection (v1/v2)"]
    VersionCheck --> LangModuleMap["Language Module Mapping"]
    LangModuleMap --> SpecialChar["Special Character Handling"]
    
    SpecialChar --> ChineseFlow["Chinese: chinese.g2p() -> phones, word2ph"]
    SpecialChar --> EnglishFlow["English: english.g2p() -> phones only"]
    SpecialChar --> OtherFlow["Japanese/Korean/Cantonese: *.g2p() -> phones only"]
    
    ChineseFlow --> SymbolValidation["Symbol Validation"]
    EnglishFlow --> SymbolValidation
    OtherFlow --> SymbolValidation
    
    SymbolValidation --> UNKReplacement["Replace invalid with 'UNK'"]
    UNKReplacement --> CleanedOutput["phones, word2ph, norm_text"]
```

### Special Character Processing

The system handles special characters like `￥` (Chinese currency) and `^` as special pause markers:

```python
special = [
    ("￥", "zh", "SP2"),  # Chinese currency -> SP2 pause
    ("^", "zh", "SP3"),  # Caret -> SP3 pause  
]
```

Sources: [GPT_SoVITS/text/cleaner.py:13-18](), [GPT_SoVITS/text/cleaner.py:21-55](), [GPT_SoVITS/text/cleaner.py:58-82]()

## Text-to-Sequence Conversion

The final step converts processed phonemes to integer sequences for model input:

**Phoneme-to-ID Conversion**
```mermaid
graph TD
    ProcessedPhonemes["Processed Phonemes"] --> VersionSelect["Version Selection"]
    VersionSelect --> SymbolToIdV1["_symbol_to_id_v1 mapping"]
    VersionSelect --> SymbolToIdV2["_symbol_to_id_v2 mapping"]
    
    SymbolToIdV1 --> PhonemeIds["Integer Phoneme IDs"]
    SymbolToIdV2 --> PhonemeIds
    PhonemeIds --> ModelInput["Model Input Tensor"]
```

The conversion uses pre-built symbol-to-ID mappings created at module initialization time.

Sources: [GPT_SoVITS/text/__init__.py:10-28]()

---

# Page: Chinese Text Processing

# Chinese Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py](GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py)
- [GPT_SoVITS/text/chinese.py](GPT_SoVITS/text/chinese.py)
- [GPT_SoVITS/text/chinese2.py](GPT_SoVITS/text/chinese2.py)
- [GPT_SoVITS/text/zh_normalization/num.py](GPT_SoVITS/text/zh_normalization/num.py)
- [GPT_SoVITS/text/zh_normalization/text_normlization.py](GPT_SoVITS/text/zh_normalization/text_normlization.py)

</details>



## Purpose and Scope

This document describes the Chinese text processing pipeline in GPT-SoVITS, covering text normalization, grapheme-to-phoneme (G2P) conversion, tone sandhi handling, and BERT feature extraction. This processing is specific to Mandarin Chinese and Cantonese (when configured). For language detection and segmentation across multiple languages, see [Language Detection and Segmentation](#4.1). For other language support (English, Japanese, Korean), see [Other Language Support](#4.3).

## Overview

Chinese text processing in GPT-SoVITS follows a multi-stage pipeline that converts raw Chinese text into phoneme sequences and linguistic features suitable for TTS synthesis. The system provides two G2P implementations: a simpler `pypinyin`-based approach and an advanced G2PW (Grapheme-to-Phoneme with Word segmentation) approach that uses a BERT model for polyphone disambiguation.

### Processing Pipeline

```mermaid
graph TB
    RawText["Raw Chinese Text<br/>啊但是原神是由米哈游自主研发"]
    
    Normalize["Text Normalization<br/>TextNormalizer"]
    NormText["Normalized Text<br/>Numbers → Words<br/>Symbols → Text<br/>Punctuation standardized"]
    
    PuncReplace["Punctuation Replacement<br/>replace_punctuation()"]
    CleanText["Cleaned Text<br/>Chinese chars + punctuation only"]
    
    G2PChoice{"G2P Method"}
    
    subgraph "pypinyin Path (chinese.py)"
        Jieba1["jieba_fast.posseg<br/>Word segmentation + POS"]
        PyPinyin["lazy_pinyin()<br/>Initial/Final extraction"]
        ToneSandhi1["ToneSandhi.modified_tone()<br/>Tone modifications"]
    end
    
    subgraph "G2PW Path (chinese2.py)"
        Jieba2["jieba_fast.posseg<br/>Word segmentation + POS"]
        G2PW["G2PWPinyin.lazy_pinyin()<br/>Polyphone disambiguation"]
        CorrectPron["correct_pronunciation()<br/>Manual fixes"]
        ToneSandhi2["ToneSandhi.modified_tone()<br/>Tone modifications"]
        Erhua["_merge_erhua()<br/>Erhua suffix handling"]
    end
    
    PinyinMap["pinyin_to_symbol_map<br/>opencpop-strict.txt"]
    PhoneSeq["Phoneme Sequence<br/>[consonant, vowel+tone, ...]"]
    Word2ph["word2ph mapping<br/>Word → Phone count"]
    
    RawText --> Normalize
    Normalize --> NormText
    NormText --> PuncReplace
    PuncReplace --> CleanText
    
    CleanText --> G2PChoice
    
    G2PChoice -->|"is_g2pw=False"| Jieba1
    Jieba1 --> PyPinyin
    PyPinyin --> ToneSandhi1
    ToneSandhi1 --> PinyinMap
    
    G2PChoice -->|"is_g2pw=True"| Jieba2
    Jieba2 --> G2PW
    G2PW --> CorrectPron
    CorrectPron --> ToneSandhi2
    ToneSandhi2 --> Erhua
    Erhua --> PinyinMap
    
    PinyinMap --> PhoneSeq
    PinyinMap --> Word2ph
```

**Sources:** [GPT_SoVITS/text/chinese.py:1-195](), [GPT_SoVITS/text/chinese2.py:1-340](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:117-223]()

## Text Normalization

The `TextNormalizer` class handles comprehensive Chinese text normalization, converting various non-standard written forms (NSW) into verbalized Chinese characters.

### Normalization Components

| Component | Regular Expression | Function | Example |
|-----------|-------------------|----------|---------|
| Numbers | `RE_NUMBER` | `replace_number()` | "123" → "一百二十三" |
| Fractions | `RE_FRAC` | `replace_frac()` | "3/4" → "四分之三" |
| Percentages | `RE_PERCENTAGE` | `replace_percentage()` | "85%" → "百分之八十五" |
| Dates | `RE_DATE`, `RE_DATE2` | `replace_date()` | "2024-01-15" → "二零二四年一月十五日" |
| Time | `RE_TIME` | `replace_time()` | "14:30" → "十四点三十分" |
| Ranges | `RE_RANGE` | `replace_range()` | "10-20" → "十到二十" |
| Phone Numbers | `RE_MOBILE_PHONE` | `replace_mobile()` | "13812345678" → "幺三八..." |
| Version Numbers | `RE_VERSION_NUM` | `replace_vrsion_num()` | "3.1.4" → "三点一点四" |
| Math Expressions | `RE_ASMD` | `replace_asmd()` | "2+3" → "二加三" |
| Powers | `RE_POWER` | `replace_power()` | "x²" → "x的二次方" |
| Temperatures | `RE_TEMPERATURE` | `replace_temperature()` | "25℃" → "二十五摄氏度" |
| Quantifiers | `RE_POSITIVE_QUANTIFIERS` | `replace_positive_quantifier()` | "3个" → "三个" |

### Number Verbalization

The system uses a sophisticated number-to-word conversion that follows Chinese linguistic rules:

```mermaid
graph LR
    Input["Input: 1234"]
    
    Split["Split into units<br/>千百十个"]
    
    Process["verbalize_cardinal()"]
    
    Units["UNITS mapping<br/>1:十, 2:百, 3:千, 4:万, 8:亿"]
    Digits["DIGITS mapping<br/>0→零, 1→一, ..., 9→九"]
    
    Rules["Special Rules<br/>• 一十→十<br/>• Remove trailing 零<br/>• Handle 两 vs 二"]
    
    Output["Output: 一千二百三十四"]
    
    Input --> Split
    Split --> Process
    Process --> Units
    Process --> Digits
    Units --> Rules
    Digits --> Rules
    Rules --> Output
```

**Key Functions:**
- `verbalize_cardinal()`: Converts integers to Chinese words [GPT_SoVITS/text/zh_normalization/num.py:293-306]()
- `verbalize_digit()`: Converts digits to Chinese characters one-by-one [GPT_SoVITS/text/zh_normalization/num.py:309-314]()
- `num2str()`: Main entry point handling integers and decimals [GPT_SoVITS/text/zh_normalization/num.py:317-339]()

### Character Conversions

The normalizer also handles special character replacements:

```python
# Greek letters
α → 阿尔法, β → 贝塔, γ → 伽玛, θ → 西塔, π → 派

# Math operators
+ → 加, - → 减, × → 乘, ÷ → 除, = → 等

# Numbered circles
① → 一, ② → 二, ③ → 三, ..., ⑩ → 十
```

**Sources:** [GPT_SoVITS/text/zh_normalization/text_normlization.py:130-170](), [GPT_SoVITS/text/zh_normalization/num.py:1-340]()

## Punctuation Processing

### Punctuation Mapping

Chinese punctuation is standardized to a consistent set used by the TTS system:

```python
rep_map = {
    "：": ",",  "；": ",",  "，": ",",
    "。": ".",  "！": "!",  "？": "?",
    "\n": ".",  "·": ",",  "、": ",",
    "...": "…", "$": ".",  "/": ",",
    "—": "-",   "~": "…",  "～": "…",
}
```

### Processing Functions

**`replace_punctuation(text)`**: Standardizes punctuation and filters to Chinese characters only
- Replaces "嗯" → "恩", "呣" → "母" (common speech patterns)
- Applies `rep_map` transformations
- Filters to keep only Chinese characters and allowed punctuation
- Pattern: `[^\u4e00-\u9fa5" + punctuation + "]+`

**`replace_punctuation_with_en(text)`**: Variant that preserves English letters
- Same as above but allows `[A-Za-z]` in the filter

**`replace_consecutive_punctuation(text)`**: Removes duplicate punctuation
- Prevents reference leakage in training from repeated punctuation
- Collapses sequences like "!!!" → "!"

**Sources:** [GPT_SoVITS/text/chinese.py:26-73](), [GPT_SoVITS/text/chinese2.py:41-313]()

## G2P Conversion

### Two Implementation Paths

The system provides two G2P implementations selected via the `is_g2pw` flag:

| Implementation | File | Model | Accuracy | Performance |
|----------------|------|-------|----------|-------------|
| **pypinyin** | `chinese.py` | Rule-based | Lower | Fast |
| **G2PW** | `chinese2.py` | BERT-based | Higher | Slower |

### G2PW Architecture

```mermaid
graph TB
    Text["Input Text<br/>中国银行"]
    
    Segment["jieba_fast.posseg<br/>Word + POS tagging"]
    Words["Words with POS<br/>[中国/ns, 银行/n]"]
    
    G2PWModel["G2PWPinyin Model<br/>chinese-roberta-wwm-ext-large"]
    Context["Contextual Analysis<br/>Entire sentence inference"]
    
    Pinyin["Raw Pinyin per Character<br/>['zhong1', 'guo2', 'yin2', 'xing2']"]
    
    Correct["correct_pronunciation()<br/>Manual disambiguation rules"]
    
    Final["Final Pinyin<br/>['zhong1', 'guo2', 'yin2', 'hang2']"]
    
    Split["to_initials() / to_finals_tone3()"]
    
    Initials["Initials: [zh, g, y, h]"]
    Finals["Finals: [ong1, uo2, in2, ang2]"]
    
    Text --> Segment
    Segment --> Words
    Words --> G2PWModel
    G2PWModel --> Context
    Context --> Pinyin
    Pinyin --> Correct
    Correct --> Final
    Final --> Split
    Split --> Initials
    Split --> Finals
```

**G2PWPinyin Initialization:**
```python
g2pw = G2PWPinyin(
    model_dir="GPT_SoVITS/text/G2PWModel",
    model_source="GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large",
    v_to_u=False,
    neutral_tone_with_five=True,
)
```

**Key Advantages of G2PW:**
- Contextual understanding of polyphones (多音字)
- Word-level disambiguation using POS tags
- BERT-based semantic analysis
- Manual correction layer for known exceptions

**Sources:** [GPT_SoVITS/text/chinese2.py:26-40](), [GPT_SoVITS/text/chinese2.py:206-243]()

### Pypinyin Path

The simpler implementation uses `lazy_pinyin()` with immediate initial/final extraction:

```python
def _get_initials_finals(word):
    initials = lazy_pinyin(word, neutral_tone_with_five=True, style=Style.INITIALS)
    finals = lazy_pinyin(word, neutral_tone_with_five=True, style=Style.FINALS_TONE3)
    return initials, finals
```

This approach:
- Processes each word independently without full context
- May misidentify polyphones in ambiguous contexts
- Faster but less accurate for complex text

**Sources:** [GPT_SoVITS/text/chinese.py:83-91]()

## Tone Sandhi Processing

The `ToneSandhi` class handles tone changes that occur in natural Chinese speech. These are linguistic rules where tones change based on adjacent syllables.

### Common Tone Sandhi Rules

| Rule | Condition | Transformation | Example |
|------|-----------|----------------|---------|
| Third tone sandhi | Two 3rd tones in sequence | First becomes 2nd | 你好 (ni3 hao3 → ni2 hao3) |
| "一" tone changes | Context-dependent | 1→2 or 1→4 | 一个 (yi1 ge → yi2 ge) |
| "不" tone changes | Before 4th tone | bu4 → bu2 | 不去 (bu4 qu4 → bu2 qu4) |
| Neural tone | Weak syllables | Tone 5 (neutral) | 桌子 (zhuo1 zi3 → zhuo1 zi5) |

### Processing Flow

```mermaid
graph LR
    SegCut["Word segments<br/>from jieba_fast.posseg"]
    
    PreMerge["ToneSandhi.pre_merge_for_modify()<br/>Prepare segments"]
    
    Modified["ToneSandhi.modified_tone()<br/>Apply tone rules<br/>word, pos, finals"]
    
    Result["Modified finals<br/>with corrected tones"]
    
    SegCut --> PreMerge
    PreMerge --> Modified
    Modified --> Result
```

The `modified_tone()` function takes three parameters:
- `word`: The word being processed
- `pos`: Part-of-speech tag from jieba
- `finals`: List of final sounds with tones

**Sources:** [GPT_SoVITS/text/chinese.py:104-111](), [GPT_SoVITS/text/chinese2.py:234-238]()

## Erhua (儿化音) Processing

Erhua is a phonological phenomenon in Mandarin where the suffix "儿" (er) merges with the preceding syllable. The G2PW implementation includes comprehensive erhua handling.

### Erhua Rules

```mermaid
graph TB
    Word["Word ending in 儿"]
    
    Check1{"Word in<br/>must_erhua?"}
    Check2{"Word in<br/>not_erhua?"}
    Check3{"POS is<br/>a/j/nr?"}
    
    NoErhua["Keep 儿 separate<br/>Final: er2"]
    
    MergeCheck{"Last char = 儿<br/>AND final is er2/er5?"}
    
    Merge["Merge erhua<br/>Final: er + previous_tone<br/>Example: zhuor4"]
    
    Word --> Check1
    Check1 -->|Yes| Merge
    Check1 -->|No| Check2
    Check2 -->|Yes| NoErhua
    Check2 -->|No| Check3
    Check3 -->|Yes| NoErhua
    Check3 -->|No| MergeCheck
    MergeCheck -->|Yes| Merge
    MergeCheck -->|No| NoErhua
```

### Erhua Lists

**`must_erhua`**: Words that must undergo erhua
```python
{"小院儿", "胡同儿", "范儿", "老汉儿", "撒欢儿", "寻老礼儿", "妥妥儿", "媳妇儿"}
```

**`not_erhua`**: Words where 儿 is pronounced separately (kinship terms, names, etc.)
```python
{"女儿", "男儿", "儿子", "婴儿", "幼儿", "孤儿", "患儿", "流浪儿", ...}
```

**`_merge_erhua()` Logic:**
1. Fix tone: Final 儿 with `er1` → `er2`
2. Check whitelist/blacklist and POS tags
3. If merge conditions met: Replace final with `er + previous_tone`
4. Return modified initials and finals

**Sources:** [GPT_SoVITS/text/chinese2.py:93-177](), [GPT_SoVITS/text/chinese2.py:199-236]()

## Pinyin to Phoneme Mapping

After obtaining pinyin (initials + finals), the system maps to the phone symbol set used by the TTS model.

### Mapping Process

```mermaid
graph TB
    Pinyin["Pinyin: c + v<br/>Example: zh + ong1"]
    
    Punct{"Is c == v?<br/>(Punctuation)"}
    
    PunctPhone["Phone: [punct]<br/>word2ph: 1"]
    
    Split["Split: consonant + vowel<br/>c='zh', v='ong1'<br/>tone='1'"]
    
    NormV["Normalize vowel<br/>uei→ui, iou→iu, uen→un"]
    NormC["Handle single syllables<br/>ing→ying, i→yi, u→wu, etc."]
    
    Lookup["pinyin_to_symbol_map<br/>opencpop-strict.txt"]
    
    Symbols["Split symbols<br/>new_c + ' ' + new_v"]
    
    AddTone["Add tone to vowel<br/>new_v = new_v + tone"]
    
    Phone["Phone: [new_c, new_v+tone]<br/>word2ph: 2"]
    
    Pinyin --> Punct
    Punct -->|Yes| PunctPhone
    Punct -->|No| Split
    Split --> NormV
    Split --> NormC
    NormV --> Lookup
    NormC --> Lookup
    Lookup --> Symbols
    Symbols --> AddTone
    AddTone --> Phone
```

### Special Normalizations

**Multi-syllable (with consonant):**
```python
v_rep_map = {
    "uei": "ui",  # zhui (zh + uei → zh + ui)
    "iou": "iu",  # liu (l + iou → l + iu)
    "uen": "un",  # zhun (zh + uen → zh + un)
}
```

**Single-syllable (no consonant):**
```python
pinyin_rep_map = {
    "ing": "ying",  # 英
    "i": "yi",      # 一
    "in": "yin",    # 因
    "u": "wu",      # 五
}

single_rep_map = {
    "v": "yu",  # ü → yu
    "e": "e",
    "i": "y",   # i* → y*
    "u": "w",   # u* → w*
}
```

### opencpop-strict.txt Format

The mapping file contains pinyin-to-phoneme pairs:
```
zh_ong	zh ong
x_i	x i
y_i	y i
...
```

Each line maps a pinyin (with underscore separator) to space-separated initial and final symbols.

**Sources:** [GPT_SoVITS/text/chinese.py:117-168](), [GPT_SoVITS/text/chinese2.py:244-294]()

## BERT Feature Extraction

BERT features are extracted **only for Chinese text** and provide contextual embeddings that improve prosody and naturalness.

### BERT Processing in TextPreprocessor

```mermaid
graph TB
    ChineseText["Chinese Text<br/>normalized"]
    
    Tokenizer["AutoTokenizer<br/>chinese-roberta-wwm-ext-large"]
    
    Tokens["Token IDs<br/>+ attention masks"]
    
    BERTModel["AutoModelForMaskedLM<br/>Forward pass with<br/>output_hidden_states=True"]
    
    Hidden["Hidden States<br/>Last 2 layers: [-3:-2]"]
    
    Extract["Extract [1:-1]<br/>Remove [CLS] and [SEP]"]
    
    CharLevel["Character-level features<br/>Shape: [char_len, 1024]"]
    
    Repeat["Repeat per word2ph<br/>Character → Phones"]
    
    PhoneLevel["Phone-level features<br/>Shape: [1024, num_phones]"]
    
    ChineseText --> Tokenizer
    Tokenizer --> Tokens
    Tokens --> BERTModel
    BERTModel --> Hidden
    Hidden --> Extract
    Extract --> CharLevel
    CharLevel --> Repeat
    Repeat --> PhoneLevel
```

### Implementation Details

**`get_bert_feature()` in TextPreprocessor:**

1. **Tokenization**: Convert text to token IDs
2. **Model Inference**: Forward pass with `output_hidden_states=True`
3. **Layer Extraction**: Concatenate last 2 hidden layers (1024-dim each → 2048-dim, but actually uses [-3:-2] which gives 1024-dim)
4. **Phone Mapping**: Repeat character features according to `word2ph` mapping
5. **Transpose**: Output shape `[1024, num_phones]`

**Zero Features for Non-Chinese:**
```python
if language == "zh":
    feature = self.get_bert_feature(norm_text, word2ph).to(self.device)
else:
    feature = torch.zeros((1024, len(phones)), dtype=torch.float32).to(self.device)
```

This ensures consistent tensor shapes across languages while only computing BERT for Chinese.

**Sources:** [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222]()

## Integration with TTS Pipeline

### Complete Processing Chain

```mermaid
graph TB
    Input["User Input Text"]
    
    LangDetect["Language Detection<br/>LangSegmenter"]
    
    Segments["Text Segments<br/>[(text1, lang1), (text2, lang2)]"]
    
    ZhSegments["Chinese Segments"]
    OtherSegments["Non-Chinese Segments"]
    
    subgraph "Chinese Processing"
        Normalize["text_normalize()<br/>TextNormalizer"]
        G2P["g2p()<br/>chinese.py or chinese2.py"]
        Phones["phones, word2ph, norm_text"]
        BERT["get_bert_feature()<br/>1024-dim embeddings"]
    end
    
    subgraph "Non-Chinese Processing"
        OtherG2P["Language-specific G2P"]
        ZeroBERT["Zero BERT features"]
    end
    
    Concat["Concatenate results<br/>phones_list, bert_list"]
    
    ToSeq["cleaned_text_to_sequence()<br/>Phone IDs"]
    
    Output["Final Output<br/>phone_ids, bert_features, norm_text"]
    
    Input --> LangDetect
    LangDetect --> Segments
    Segments --> ZhSegments
    Segments --> OtherSegments
    
    ZhSegments --> Normalize
    Normalize --> G2P
    G2P --> Phones
    Phones --> BERT
    
    OtherSegments --> OtherG2P
    OtherG2P --> ZeroBERT
    
    BERT --> Concat
    ZeroBERT --> Concat
    Concat --> ToSeq
    ToSeq --> Output
```

### TextPreprocessor Usage

The `TextPreprocessor` class orchestrates all Chinese text processing:

**Key Methods:**

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `preprocess()` | Main entry point | Raw text, lang, split method | List of `{phones, bert_features, norm_text}` dicts |
| `get_phones_and_bert()` | Process single text segment | Text, language, version | phones, bert_tensor, norm_text |
| `clean_text_inf()` | Normalize and convert to IDs | Text, language, version | phone_ids, word2ph, norm_text |
| `get_bert_inf()` | Extract BERT or zero features | phones, word2ph, norm_text, lang | bert_tensor [1024, n_phones] |

**Processing Flow in `get_phones_and_bert()`:**

1. **Language Segmentation**: Split mixed-language text
2. **Per-Segment Processing**:
   - Call `clean_text_inf()` → phones, word2ph, norm_text
   - Call `get_bert_inf()` → BERT features or zeros
3. **Concatenation**: Merge all segments
4. **Validation**: Ensure minimum 6 phones (add "." prefix if needed)

**Sources:** [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-239]()

## Configuration and Variants

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `is_g2pw` | `True` | Enable G2PW model (in chinese2.py) |
| `bert_path` | `GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large` | BERT model path |

### File Selection

The system uses `chinese2.py` by default in most inference paths. The older `chinese.py` (without G2PW) is kept for compatibility.

**Import pattern in clean_text():**
```python
from text import chinese

# In inference, chinese2 is typically imported:
# import text.chinese2 as chinese
```

### Language Modes

When processing Chinese in `TextPreprocessor.get_phones_and_bert()`:

| Mode | Behavior |
|------|----------|
| `"all_zh"` | Force all text to Chinese (zh), use LangSegmenter with target="zh" |
| `"all_yue"` | Force all to Cantonese (yue), convert zh → yue |
| `"zh"` | Process as pure Chinese, but allow English segments |
| `"auto"` | Automatic language detection per segment |
| `"auto_yue"` | Auto detection, convert zh → yue |

**Sources:** [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:127-169]()

## Key Classes and Functions

### Core Classes

| Class | File | Purpose |
|-------|------|---------|
| `TextNormalizer` | [text/zh_normalization/text_normlization.py:61-176]() | Comprehensive text normalization |
| `ToneSandhi` | [text/tone_sandhi.py]() | Tone change rule application |
| `G2PWPinyin` | [text/g2pw.py]() | BERT-based polyphone disambiguation |
| `TextPreprocessor` | [TTS_infer_pack/TextPreprocessor.py:52-239]() | Main orchestration class |

### Core Functions

| Function | File | Purpose |
|----------|------|---------|
| `text_normalize(text)` | [chinese.py:171-181](), [chinese2.py:316-326]() | Entry point for normalization |
| `g2p(text)` | [chinese.py:76-80](), [chinese2.py:73-77]() | Convert text to phones and word2ph |
| `_g2p(segments)` | [chinese.py:94-168](), [chinese2.py:180-295]() | Internal G2P processing |
| `replace_punctuation(text)` | [chinese.py:47-55](), [chinese2.py:62-70]() | Standardize punctuation |
| `_merge_erhua()` | [chinese2.py:142-177]() | Handle erhua suffix merging |
| `num2str(value_string)` | [zh_normalization/num.py:317-339]() | Convert numbers to Chinese words |
| `get_bert_feature()` | [TextPreprocessor.py:191-204]() | Extract BERT embeddings |

### Data Files

| File | Purpose |
|------|---------|
| `opencpop-strict.txt` | Pinyin to phoneme symbol mapping |
| `chinese-roberta-wwm-ext-large/` | Pretrained BERT model for Chinese |
| `G2PWModel/` | G2PW polyphone disambiguation model |

**Sources:** All file references above

---

# Page: Multi-language Support

# Multi-language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py](GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/text/chinese.py](GPT_SoVITS/text/chinese.py)
- [GPT_SoVITS/text/chinese2.py](GPT_SoVITS/text/chinese2.py)
- [GPT_SoVITS/text/zh_normalization/num.py](GPT_SoVITS/text/zh_normalization/num.py)
- [GPT_SoVITS/text/zh_normalization/text_normlization.py](GPT_SoVITS/text/zh_normalization/text_normlization.py)
- [api_v2.py](api_v2.py)

</details>



This document describes the multi-language text processing capabilities of GPT-SoVITS, including supported languages, language detection, segmentation, and language-specific grapheme-to-phoneme (G2P) conversion. For general text processing architecture, see [Text Processing Pipeline](#2.2). For Chinese-specific G2P and normalization details, see [Chinese Text Processing](#4.2). For language detection and segmentation implementation, see [Language Detection and Segmentation](#4.1).

## Overview

GPT-SoVITS supports multiple languages with version-dependent capabilities. The system can process:
- Pure single-language text
- Mixed-language text with automatic language detection
- Forced language interpretation modes

Language support varies by model version:
- **v1**: Chinese, English, Japanese (limited)
- **v2+**: Chinese, English, Japanese, Korean, Cantonese (extended)

The multi-language system consists of three main components:
1. **Language detection and segmentation** - identifies language boundaries in mixed text
2. **Language-specific G2P conversion** - converts text to phonemes using language-appropriate rules
3. **BERT feature extraction** - generates contextual embeddings (Chinese only)

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:275-277](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-222]()

## Supported Languages and Language Codes

### Version-Specific Language Support

The `TTS_Config` class defines two language lists based on model version:

```python
v1_languages: ["auto", "en", "zh", "ja", "all_zh", "all_ja"]
v2_languages: ["auto", "auto_yue", "en", "zh", "ja", "yue", "ko", "all_zh", "all_ja", "all_yue", "all_ko"]
```

| Language Code | Full Name | Mode Type | v1 Support | v2+ Support | Description |
|---------------|-----------|-----------|------------|-------------|-------------|
| `zh` | Chinese | Mixed | ✓ | ✓ | Chinese with English mixing allowed |
| `en` | English | Pure | ✓ | ✓ | English only |
| `ja` | Japanese | Mixed | ✓ | ✓ | Japanese with English mixing allowed |
| `yue` | Cantonese | Mixed | ✗ | ✓ | Cantonese with English mixing allowed |
| `ko` | Korean | Mixed | ✗ | ✓ | Korean with English mixing allowed |
| `all_zh` | All Chinese | Forced | ✓ | ✓ | Force interpret all text as Chinese |
| `all_ja` | All Japanese | Forced | ✓ | ✓ | Force interpret all text as Japanese |
| `all_yue` | All Cantonese | Forced | ✗ | ✓ | Force interpret all text as Cantonese |
| `all_ko` | All Korean | Forced | ✗ | ✓ | Force interpret all text as Korean |
| `auto` | Auto-detect | Automatic | ✓ | ✓ | Detect Chinese/Japanese/English/Korean |
| `auto_yue` | Auto-detect (Yue) | Automatic | ✗ | ✓ | Like `auto` but treat Chinese as Cantonese |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:275-277](), [GPT_SoVITS/TTS_infer_pack/TTS.py:338]()

### Language Mode Categories

**Mixed Language Modes** (`zh`, `ja`, `yue`, `ko`): These modes use `LangSegmenter` to detect language boundaries. English segments embedded in the text are preserved and processed separately, while the primary language is interpreted according to the specified code.

**Forced Language Modes** (`all_zh`, `all_ja`, `all_yue`, `all_ko`): These modes force the entire input to be interpreted as a single language, ignoring actual language detection. Useful for handling ambiguous characters (CJK characters that could be Chinese, Japanese, or Korean).

**Automatic Detection Modes** (`auto`, `auto_yue`): These modes invoke `LangSegmenter` without language hints, allowing full multi-language detection. The `auto_yue` variant replaces detected Chinese segments with Cantonese processing.

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-169]()

## Language Detection and Text Segmentation Flow

### Language Processing Pipeline

```mermaid
graph TB
    Input["Input Text"]
    LangParam["Language Parameter<br/>(zh/en/ja/yue/ko/all_*/auto*)"]
    
    CheckMode{"Check<br/>Language Mode"}
    
    AllZh["all_zh Mode<br/>LangSegmenter.getTexts(text, 'zh')<br/>Force all as Chinese"]
    AllYue["all_yue Mode<br/>LangSegmenter.getTexts(text, 'zh')<br/>Convert zh→yue"]
    AllJa["all_ja Mode<br/>LangSegmenter.getTexts(text, 'ja')<br/>Force all as Japanese"]
    AllKo["all_ko Mode<br/>LangSegmenter.getTexts(text, 'ko')<br/>Force all as Korean"]
    
    EnMode["en Mode<br/>No segmentation<br/>Process as English"]
    
    MixedMode["Mixed Mode (zh/ja/yue/ko)<br/>LangSegmenter.getTexts(text)<br/>Merge consecutive non-EN segments"]
    
    AutoMode["auto Mode<br/>LangSegmenter.getTexts(text)<br/>Full language detection"]
    AutoYue["auto_yue Mode<br/>LangSegmenter.getTexts(text)<br/>Convert zh→yue"]
    
    SegList["Language Segment List<br/>[{lang: 'zh', text: '你好'},<br/>{lang: 'en', text: 'hello'}]"]
    
    IterSegments["Iterate Through Segments"]
    CleanText["clean_text_inf(text, lang)<br/>Language-specific G2P"]
    GetBert["get_bert_inf(phones, word2ph)<br/>BERT features (zh only)"]
    
    Concat["Concatenate Results<br/>phones_list, bert_list, norm_text_list"]
    Output["Final Output<br/>phones, bert_features, norm_text"]
    
    Input --> LangParam
    LangParam --> CheckMode
    
    CheckMode -->|"all_zh"| AllZh
    CheckMode -->|"all_yue"| AllYue
    CheckMode -->|"all_ja"| AllJa
    CheckMode -->|"all_ko"| AllKo
    CheckMode -->|"en"| EnMode
    CheckMode -->|"zh/ja/yue/ko"| MixedMode
    CheckMode -->|"auto"| AutoMode
    CheckMode -->|"auto_yue"| AutoYue
    
    AllZh --> SegList
    AllYue --> SegList
    AllJa --> SegList
    AllKo --> SegList
    EnMode --> SegList
    MixedMode --> SegList
    AutoMode --> SegList
    AutoYue --> SegList
    
    SegList --> IterSegments
    IterSegments --> CleanText
    CleanText --> GetBert
    GetBert --> Concat
    Concat --> Output
```

**Key Processing Logic**:

1. **Language Parameter Check** [TextPreprocessor.py:127-169](): Routes to appropriate segmentation strategy
2. **LangSegmenter Invocation**: Returns list of `{lang: str, text: str}` dictionaries
3. **Segment Processing**: Each segment processed with language-specific G2P and BERT extraction
4. **Feature Concatenation**: Results merged into single phoneme sequence and BERT feature tensor

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189]()

### Language Mode Decision Logic

```mermaid
graph TD
    Start["language parameter"]
    
    CheckAllZh{"language ==<br/>'all_zh'?"}
    CheckAllYue{"language ==<br/>'all_yue'?"}
    CheckAllJa{"language ==<br/>'all_ja'?"}
    CheckAllKo{"language ==<br/>'all_ko'?"}
    CheckEn{"language ==<br/>'en'?"}
    CheckAuto{"language ==<br/>'auto'?"}
    CheckAutoYue{"language ==<br/>'auto_yue'?"}
    
    ProcessAllZh["LangSegmenter.getTexts(text, 'zh')<br/>Keep all lang='zh'"]
    ProcessAllYue["LangSegmenter.getTexts(text, 'zh')<br/>Replace lang 'zh'→'yue'"]
    ProcessAllJa["LangSegmenter.getTexts(text, 'ja')<br/>Keep all lang='ja'"]
    ProcessAllKo["LangSegmenter.getTexts(text, 'ko')<br/>Keep all lang='ko'"]
    ProcessEn["langlist=['en']<br/>textlist=[text]"]
    ProcessAuto["LangSegmenter.getTexts(text)<br/>Auto-detect all languages"]
    ProcessAutoYue["LangSegmenter.getTexts(text)<br/>Replace lang 'zh'→'yue'"]
    ProcessMixed["LangSegmenter.getTexts(text)<br/>Merge consecutive non-EN<br/>with user's language preference"]
    
    Output["textlist[], langlist[]"]
    
    Start --> CheckAllZh
    CheckAllZh -->|Yes| ProcessAllZh
    CheckAllZh -->|No| CheckAllYue
    
    CheckAllYue -->|Yes| ProcessAllYue
    CheckAllYue -->|No| CheckAllJa
    
    CheckAllJa -->|Yes| ProcessAllJa
    CheckAllJa -->|No| CheckAllKo
    
    CheckAllKo -->|Yes| ProcessAllKo
    CheckAllKo -->|No| CheckEn
    
    CheckEn -->|Yes| ProcessEn
    CheckEn -->|No| CheckAuto
    
    CheckAuto -->|Yes| ProcessAuto
    CheckAuto -->|No| CheckAutoYue
    
    CheckAutoYue -->|Yes| ProcessAutoYue
    CheckAutoYue -->|No| ProcessMixed
    
    ProcessAllZh --> Output
    ProcessAllYue --> Output
    ProcessAllJa --> Output
    ProcessAllKo --> Output
    ProcessEn --> Output
    ProcessAuto --> Output
    ProcessAutoYue --> Output
    ProcessMixed --> Output
```

**Mixed Language Mode Special Logic** [TextPreprocessor.py:159-169](): When user specifies `zh`, `ja`, `yue`, or `ko`, the system:
1. Runs `LangSegmenter.getTexts(text)` to detect all languages
2. Preserves English segments as separate entries
3. Merges consecutive non-English segments with user's specified language
4. Prevents fragmentation of non-English text

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:127-169]()

## Language-Specific Text Processing

### G2P and Phoneme Conversion by Language

Each language uses a different G2P (Grapheme-to-Phoneme) conversion method through the `clean_text` function:

```mermaid
graph LR
    CleanText["clean_text(text, language, version)"]
    
    CheckLang{"language"}
    
    ChineseG2P["Chinese G2P<br/>text.chinese.g2p()<br/>- pypinyin/g2pw<br/>- Tone sandhi<br/>- Erhua handling"]
    
    JapaneseG2P["Japanese G2P<br/>text.japanese.g2p()<br/>- pyopenjtalk<br/>- Katakana conversion"]
    
    EnglishG2P["English G2P<br/>text.english.g2p()<br/>- g2p_en<br/>- ARPAbet phonemes"]
    
    KoreanG2P["Korean G2P<br/>text.korean.g2p()<br/>- g2pk<br/>- Hangul to phonemes"]
    
    CantoneseG2P["Cantonese G2P<br/>text.cantonese.g2p()<br/>- ToJyutping<br/>- Jyutping romanization"]
    
    CleanedSeq["cleaned_text_to_sequence()<br/>Convert to token IDs"]
    
    Output["phones (token IDs)<br/>word2ph (alignments)<br/>norm_text (normalized)"]
    
    CleanText --> CheckLang
    CheckLang -->|"zh"| ChineseG2P
    CheckLang -->|"ja"| JapaneseG2P
    CheckLang -->|"en"| EnglishG2P
    CheckLang -->|"ko"| KoreanG2P
    CheckLang -->|"yue"| CantoneseG2P
    
    ChineseG2P --> CleanedSeq
    JapaneseG2P --> CleanedSeq
    EnglishG2P --> CleanedSeq
    KoreanG2P --> CleanedSeq
    CantoneseG2P --> CleanedSeq
    
    CleanedSeq --> Output
```

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:206-210]()

### Language-Specific Processing Details

| Language | G2P Library | Phoneme System | Key Features | Text Module |
|----------|-------------|----------------|--------------|-------------|
| Chinese (zh) | pypinyin / g2pw | Pinyin with tones | • Polyphone disambiguation via BERT<br/>• Tone sandhi rules<br/>• Erhua (儿化) handling<br/>• Text normalization | `text.chinese` |
| English (en) | g2p_en | ARPAbet | • Standard American English pronunciation<br/>• Grapheme-to-ARPAbet conversion | `text.english` |
| Japanese (ja) | pyopenjtalk | Romaji | • Katakana/Hiragana/Kanji support<br/>• Accent marking<br/>• MeCab tokenization | `text.japanese` |
| Korean (ko) | g2pk | Romanized Korean | • Hangul to phoneme conversion<br/>• Korean phonological rules | `text.korean` |
| Cantonese (yue) | ToJyutping | Jyutping | • Cantonese-specific tones<br/>• Traditional character support | `text.cantonese` |

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:206-210](), [GPT_SoVITS/text/chinese.py:76-80](), [GPT_SoVITS/text/chinese2.py:73-77]()

## BERT Feature Extraction (Chinese-Only)

### BERT Feature Processing Logic

```mermaid
graph TB
    GetBertInf["get_bert_inf(phones, word2ph, norm_text, language)"]
    
    CheckLang{"language == 'zh'?"}
    
    ChinesePath["Chinese BERT Path"]
    Tokenize["tokenizer(norm_text)<br/>AutoTokenizer"]
    ModelInfer["bert_model(**inputs)<br/>AutoModelForMaskedLM<br/>Extract hidden_states[-3:-2]"]
    Expand["Expand word-level features<br/>to phone-level using word2ph"]
    BertFeature["BERT features<br/>shape: (1024, len(phones))"]
    
    NonChinesePath["Non-Chinese Path"]
    ZeroFeature["torch.zeros<br/>(1024, len(phones))"]
    
    Output["Return feature tensor"]
    
    GetBertInf --> CheckLang
    CheckLang -->|Yes| ChinesePath
    CheckLang -->|No| NonChinesePath
    
    ChinesePath --> Tokenize
    Tokenize --> ModelInfer
    ModelInfer --> Expand
    Expand --> BertFeature
    
    NonChinesePath --> ZeroFeature
    
    BertFeature --> Output
    ZeroFeature --> Output
```

**BERT Model Configuration**: The system uses `chinese-roberta-wwm-ext-large` (RoBERTa trained on Chinese text with Whole Word Masking). Model path is specified in `tts_infer.yaml`:

```yaml
bert_base_path: GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large
```

**Feature Extraction Process** [TextPreprocessor.py:191-222]():

1. **Tokenization**: Input text tokenized using BERT tokenizer
2. **Model Inference**: Forward pass through BERT model with `output_hidden_states=True`
3. **Layer Selection**: Extracts hidden states from layer -3 (concatenated with -2 in some versions)
4. **Token Alignment**: Maps word-level BERT features to phone-level using `word2ph` alignment array
5. **Feature Expansion**: Each word's feature repeated according to number of phones in that word
6. **Transpose**: Final shape is `(1024, num_phones)` for compatibility with model input

**Non-Chinese Languages**: For all non-Chinese languages, the system generates zero tensors of shape `(1024, num_phones)` since BERT features are not meaningful for non-Chinese text.

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222](), [GPT_SoVITS/TTS_infer_pack/TTS.py:484-491]()

## Chinese G2P Implementation Details

Chinese text processing has two variants: `text.chinese` (basic) and `text.chinese2` (with g2pw).

### G2PW Polyphone Disambiguation

The advanced Chinese processor (`chinese2.py`) uses g2pw (BERT-based polyphone disambiguation):

```python
is_g2pw = True  # Enable g2pw by default
g2pw = G2PWPinyin(
    model_dir="GPT_SoVITS/text/G2PWModel",
    model_source="GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large",
    v_to_u=False,
    neutral_tone_with_five=True,
)
```

**g2pw vs pypinyin**:
- **pypinyin** [chinese.py](): Rule-based, fast but less accurate for polyphones
- **g2pw** [chinese2.py](): BERT-based context-aware, more accurate for ambiguous characters

### Chinese Text Normalization

The `TextNormalizer` class handles number, date, time, and special character normalization:

**Normalization Pipeline**:
1. Traditional to simplified Chinese conversion
2. Full-width to half-width ASCII/digit conversion
3. Date/time expression verbalization (e.g., "2024年1月1日" → "二零二四年一月一日")
4. Number verbalization (e.g., "123" → "一百二十三")
5. Fraction/percentage verbalization
6. Phone number verbalization
7. Mathematical expression verbalization
8. Special symbol replacement (Greek letters → Chinese names)

Sources: [GPT_SoVITS/text/chinese.py:171-181](), [GPT_SoVITS/text/chinese2.py:316-326](), [GPT_SoVITS/text/zh_normalization/text_normlization.py:130-170]()

### Erhua Handling

Erhua (儿化音, "r-coloring") is handled specially in `chinese2.py`:

```python
must_erhua = {"小院儿", "胡同儿", "范儿", ...}
not_erhua = {"虐儿", "为儿", "护儿", ...}

def _merge_erhua(initials, finals, word, pos):
    # Merge "er" sound with previous syllable for erhua words
    # e.g., "玩儿" → "wan2" + "er5" → "wanr2"
    ...
```

The system maintains whitelist (`must_erhua`) and blacklist (`not_erhua`) to correctly handle ambiguous cases.

Sources: [GPT_SoVITS/text/chinese2.py:93-178]()

## API Usage and Validation

### Language Parameter Validation

The REST API validates language codes against version-specific supported languages:

```python
# In api_v2.py check_params()
if text_lang.lower() not in tts_config.languages:
    return JSONResponse(
        status_code=400,
        content={"message": f"text_lang: {text_lang} is not supported in version {tts_config.version}"}
    )

if prompt_lang.lower() not in tts_config.languages:
    return JSONResponse(
        status_code=400,
        content={"message": f"prompt_lang: {prompt_lang} is not supported in version {tts_config.version}"}
    )
```

### API Request Examples

**Single Language (Chinese)**:
```json
{
    "text": "你好世界",
    "text_lang": "zh",
    "prompt_text": "大家好",
    "prompt_lang": "zh",
    "ref_audio_path": "reference.wav"
}
```

**Mixed Language (Chinese with English)**:
```json
{
    "text": "我喜欢Python programming",
    "text_lang": "zh",
    "prompt_lang": "zh"
}
```
The system automatically detects "Python" and "programming" as English segments.

**Multi-language Auto-detection**:
```json
{
    "text": "你好world こんにちは",
    "text_lang": "auto",
    "prompt_lang": "zh"
}
```
Automatically detects Chinese, English, and Japanese segments.

**Forced Language Interpretation**:
```json
{
    "text": "今日はいい天気",
    "text_lang": "all_ja",
    "prompt_lang": "ja"
}
```
Forces all characters to be interpreted as Japanese, even if they're also valid Chinese.

Sources: [api_v2.py:305-341](), [api_v2.py:456-508]()

## Configuration and Model Paths

### Language-Related Configuration

The `tts_infer.yaml` configuration specifies paths for all language-processing models:

```yaml
custom:
  bert_base_path: GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large
  cnhuhbert_base_path: GPT_SoVITS/pretrained_models/chinese-hubert-base
  version: v2
```

All model versions (v1-v4, v2Pro, v2ProPlus) use the same BERT and CNHubert models, ensuring consistent multi-language support across versions.

### Version-Specific Language Lists

The `TTS_Config.__init__` method sets the appropriate language list based on version:

```python
def __init__(self, configs):
    ...
    self.version = configs.get("version", None)
    self.languages = self.v1_languages if self.version == "v1" else self.v2_languages
```

This ensures that API validation and UI options reflect the correct language capabilities for the loaded model version.

Sources: [GPT_SoVITS/configs/tts_infer.yaml:1-57](), [GPT_SoVITS/TTS_infer_pack/TTS.py:299-338]()

## Implementation Summary

### Key Classes and Methods

| Component | File | Key Method/Class | Responsibility |
|-----------|------|------------------|----------------|
| Language routing | `TextPreprocessor.py` | `get_phones_and_bert()` | Routes text segments to language-specific processors |
| Chinese G2P | `chinese.py`, `chinese2.py` | `g2p()`, `_g2p()` | Converts Chinese text to pinyin phonemes |
| BERT extraction | `TextPreprocessor.py` | `get_bert_feature()`, `get_bert_inf()` | Extracts BERT embeddings for Chinese |
| Text cleaning | `cleaner.py` | `clean_text()` | Dispatches to language-specific G2P |
| Normalization | `zh_normalization/` | `TextNormalizer` | Normalizes numbers, dates, symbols |
| Configuration | `TTS.py` | `TTS_Config` | Manages language lists and validation |
| API validation | `api_v2.py` | `check_params()` | Validates language codes |

### Processing Flow Summary

```mermaid
graph LR
    Input["Input: text + language"]
    Segment["LangSegmenter:<br/>Split by language"]
    Route["TextPreprocessor:<br/>Route to G2P"]
    
    ZhG2P["Chinese G2P"]
    EnG2P["English G2P"]
    JaG2P["Japanese G2P"]
    KoG2P["Korean G2P"]
    YueG2P["Cantonese G2P"]
    
    BERT["BERT Feature<br/>(Chinese only)"]
    Zero["Zero Tensor<br/>(Other languages)"]
    
    Concat["Concatenate:<br/>phones + BERT features"]
    Output["Output: phoneme IDs<br/>+ BERT tensor"]
    
    Input --> Segment
    Segment --> Route
    
    Route --> ZhG2P
    Route --> EnG2P
    Route --> JaG2P
    Route --> KoG2P
    Route --> YueG2P
    
    ZhG2P --> BERT
    EnG2P --> Zero
    JaG2P --> Zero
    KoG2P --> Zero
    YueG2P --> Zero
    
    BERT --> Concat
    Zero --> Concat
    Concat --> Output
```

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-222](), [GPT_SoVITS/TTS_infer_pack/TTS.py:421-463]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)
- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



## Purpose and Scope

Data preparation is the process of converting raw audio files and their corresponding text transcriptions into the structured feature representations required for training GPT-SoVITS models. This page provides an overview of the complete data preparation workflow.

For details on specific tools and processes:
- Audio preprocessing tools (UVR5, slicing, denoising): see [Audio Preprocessing Tools](#5.1)
- Automatic speech recognition (ASR): see [Automatic Speech Recognition](#5.2)
- Feature extraction scripts: see [Feature Extraction Scripts](#5.3)
- Manual annotation and correction: see [Audio Annotation Tools](#5.4)

For information about using prepared data for training, see [Model Training](#6).

## Overview

The data preparation workflow transforms raw audio recordings into a structured dataset ready for model training. The process consists of two main stages:

1. **Stage 0 (Optional)**: Audio preprocessing to clean and segment raw recordings
2. **Stage 1 (Required)**: Feature extraction to generate training data from clean audio segments

The entire workflow can be executed through the main WebUI or via individual command-line scripts for advanced use cases.

```mermaid
graph TB
    RawData["Raw Audio Files<br/>+ Optional Text"]
    
    subgraph Stage0["Stage 0: Audio Preprocessing (Optional)"]
        UVR5["UVR5 Vocal Separation<br/>webui.py:change_uvr5()"]
        Slice["Audio Slicer<br/>webui.py:open_slice()"]
        ASR["ASR Transcription<br/>webui.py:open_asr()"]
        Label["Manual Annotation<br/>webui.py:change_label()"]
    end
    
    subgraph Stage1["Stage 1: Feature Extraction (Required)"]
        Stage1A["1A: Text + BERT Features<br/>webui.py:open1a()<br/>1-get-text.py"]
        Stage1B["1B: SSL + Audio Features<br/>webui.py:open1b()<br/>2-get-hubert-wav32k.py"]
        Stage1C["1C: Semantic Tokens<br/>webui.py:open1c()<br/>3-get-semantic.py"]
    end
    
    InputList["inp_text.list<br/>wav_path|speaker|language|text"]
    
    OutputDir["logs/exp_name/<br/>2-name2text.txt<br/>3-bert/*.pt<br/>4-cnhubert/*.pt<br/>5-wav32k/*.wav<br/>6-name2semantic.tsv"]
    
    OneClick["One-Click Execution<br/>webui.py:open1abc()"]
    
    RawData --> UVR5
    UVR5 --> Slice
    Slice --> ASR
    ASR --> Label
    Label --> InputList
    
    RawData -.direct.-> InputList
    
    InputList --> Stage1A
    InputList --> Stage1B
    InputList --> Stage1C
    
    InputList --> OneClick
    OneClick -.executes.-> Stage1A
    OneClick -.executes.-> Stage1B
    OneClick -.executes.-> Stage1C
    
    Stage1A --> OutputDir
    Stage1B --> OutputDir
    Stage1C --> OutputDir
```

**Sources:** [webui.py:1-1500](), [GPT_SoVITS/prepare_datasets/1-get-text.py](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py]()

## Input Requirements

### Input Text List Format

The primary input is a text file (`inp_text.list`) where each line describes one audio file using pipe-separated values:

```
wav_path|speaker_name|language|text_content
```

**Field Descriptions:**

| Field | Description | Example |
|-------|-------------|---------|
| `wav_path` | Absolute or relative path to audio file | `/data/audio/sample001.wav` |
| `speaker_name` | Speaker identifier (used for multi-speaker models) | `speaker1` |
| `language` | Language code: `zh`, `en`, `ja`, `ko`, `yue` | `zh` |
| `text_content` | Text transcription of the audio | `你好世界` |

**Example:**
```
/data/audio/001.wav|speaker1|zh|今天天气很好。
/data/audio/002.wav|speaker1|en|Hello world.
/data/audio/003.wav|speaker2|ja|こんにちは。
```

**Sources:** [webui.py:780-829](), [GPT_SoVITS/prepare_datasets/1-get-text.py:127-136]()

### Supported Languages

The system supports five languages with backward compatibility for v1 format:

| v2 Code | v1 Code | Language |
|---------|---------|----------|
| `zh` | `ZH` | Mandarin Chinese |
| `en` | `EN` | English |
| `ja` | `JP`, `JA` | Japanese |
| `ko` | `KO` | Korean |
| `yue` | `YUE` | Cantonese |

**Sources:** [GPT_SoVITS/prepare_datasets/1-get-text.py:110-126]()

### Audio File Requirements

- **Format:** WAV, MP3, or other formats supported by librosa
- **Recommended Duration:** 2-15 seconds per segment
- **Sample Rate:** Any (will be resampled to 32kHz during processing)
- **Channels:** Mono or stereo (stereo will be converted to mono)
- **Quality:** Clean vocal recordings without background music (use UVR5 if needed)

**Sources:** [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:82-106]()

## Stage 0: Audio Preprocessing (Optional)

Stage 0 encompasses optional preprocessing steps that improve data quality before feature extraction. While not strictly required, these steps significantly enhance training results.

### Preprocessing Tools Overview

```mermaid
graph LR
    Raw["Raw Recordings<br/>Long audio files<br/>+ Background music"]
    
    UVR["UVR5<br/>Vocal Separation<br/>webui_port: 9873"]
    Denoise["Denoiser<br/>16kHz cleanup<br/>cmd-denoise.py"]
    Slicer["Audio Slicer<br/>Silence Detection<br/>slice_audio.py"]
    ASR["ASR<br/>FunASR/Whisper<br/>tools/asr/"]
    Annotate["Annotation Tool<br/>Proofreading<br/>subfix_webui.py"]
    
    Clean["Clean Segments<br/>+ Transcriptions<br/>inp_text.list"]
    
    Raw --> UVR
    UVR --> Denoise
    Denoise --> Slicer
    Slicer --> ASR
    ASR --> Annotate
    Annotate --> Clean
```

**Workflow Explanation:**

1. **UVR5 Vocal Separation:** Removes background music and reverb from recordings
2. **Denoising:** Reduces noise artifacts (optional, for noisy recordings)
3. **Audio Slicer:** Segments long recordings into training-suitable clips based on silence detection
4. **ASR:** Automatically transcribes audio segments
5. **Manual Annotation:** Proofreading interface for correcting ASR errors and managing segments

These tools are integrated into the main WebUI and can be accessed sequentially or independently.

**Sources:** [webui.py:298-483](), [webui.py:678-773]()

For detailed documentation of each preprocessing tool, see [Audio Preprocessing Tools](#5.1) and [Automatic Speech Recognition](#5.2).

## Stage 1: Feature Extraction (Required)

Stage 1 is the core data preparation phase that extracts multiple feature representations from clean audio segments. This stage consists of three parallel substages that process text and audio data.

### Feature Extraction Pipeline

```mermaid
graph TB
    subgraph Input
        InpText["inp_text.list<br/>Text annotations"]
        InpWav["Audio files<br/>Various formats"]
    end
    
    subgraph Stage1A["Stage 1A: Text Processing"]
        TextScript["1-get-text.py<br/>webui.py:open1a()"]
        G2P["G2P Conversion<br/>text.cleaner.clean_text()"]
        BERTExtract["BERT Feature Extraction<br/>chinese-roberta-wwm-ext-large"]
        TextOut["2-name2text.txt<br/>3-bert/*.pt"]
    end
    
    subgraph Stage1B["Stage 1B: Audio Processing"]
        HubertScript["2-get-hubert-wav32k.py<br/>webui.py:open1b()"]
        SSLExtract["CNHubert SSL Features<br/>chinese-hubert-base"]
        Resample["Resample to 32kHz"]
        SVExtract["Speaker Verification<br/>v2Pro/ProPlus only"]
        AudioOut["4-cnhubert/*.pt<br/>5-wav32k/*.wav<br/>5.1-sv/*.pt"]
    end
    
    subgraph Stage1C["Stage 1C: Semantic Extraction"]
        SemScript["3-get-semantic.py<br/>webui.py:open1c()"]
        VQEncode["VQ Model<br/>extract_latent()"]
        SemOut["6-name2semantic.tsv"]
    end
    
    InpText --> TextScript
    TextScript --> G2P
    G2P --> BERTExtract
    BERTExtract --> TextOut
    
    InpWav --> HubertScript
    InpText --> HubertScript
    HubertScript --> SSLExtract
    HubertScript --> Resample
    HubertScript --> SVExtract
    SSLExtract --> AudioOut
    Resample --> AudioOut
    SVExtract --> AudioOut
    
    TextOut --> SemScript
    AudioOut --> SemScript
    SemScript --> VQEncode
    VQEncode --> SemOut
    
    style Stage1A fill:#fff
    style Stage1B fill:#fff
    style Stage1C fill:#fff
```

**Sources:** [webui.py:780-1151](), [GPT_SoVITS/prepare_datasets/1-get-text.py](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py]()

### Stage 1A: Text and BERT Features

**Script:** [GPT_SoVITS/prepare_datasets/1-get-text.py]()  
**WebUI Function:** [webui.py:780-862]() `open1a()`

**Process:**
1. Reads input text list and parses language codes
2. Cleans and normalizes text (numbers to words, symbol handling)
3. Converts text to phoneme sequences using language-specific G2P models
4. Extracts BERT contextual features (Chinese text only)

**Outputs:**
- `2-name2text.txt`: Phoneme sequences with word-to-phone mappings
  - Format: `filename\tphones\tword2ph\tnorm_text`
- `3-bert/*.pt`: BERT feature tensors (1024-dim, Chinese only)

**Key Code Entities:**
- `clean_text()`: Text normalization and G2P conversion
- `get_bert_feature()`: BERT feature extraction using `chinese-roberta-wwm-ext-large`
- `process()`: Main processing loop for parallel execution

**Sources:** [GPT_SoVITS/prepare_datasets/1-get-text.py:1-144](), [webui.py:780-862]()

### Stage 1B: SSL and Audio Features

**Script:** [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py]()  
**WebUI Function:** [webui.py:870-953]() `open1b()`

**Process:**
1. Loads audio files using librosa
2. Normalizes audio amplitude with adaptive scaling
3. Resamples audio to 16kHz for CNHubert processing
4. Extracts 768-dim SSL features using `chinese-hubert-base`
5. Saves resampled 32kHz audio for training
6. (v2Pro/ProPlus only) Extracts speaker verification embeddings

**Outputs:**
- `4-cnhubert/*.pt`: SSL feature tensors (768-dim)
- `5-wav32k/*.wav`: Resampled audio at 32kHz
- `5.1-sv/*.pt`: Speaker verification features (20480-dim, v2Pro only)

**Audio Normalization:**
```python
# Adaptive amplitude normalization
tmp_audio32 = (tmp_audio / tmp_max * (0.95 * 0.5 * 32768)) + ((1 - 0.5) * 32768) * tmp_audio
```

**NaN Handling:** If SSL extraction produces NaN values with FP16, the script automatically falls back to FP32 processing.

**Sources:** [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-135](), [webui.py:870-953]()

### Stage 1C: Semantic Token Extraction

**Script:** [GPT_SoVITS/prepare_datasets/3-get-semantic.py]()  
**WebUI Function:** [webui.py:960-1039]() `open1c()`

**Process:**
1. Loads pretrained SoVITS-G model as VQ quantizer
2. Reads SSL features from Stage 1B output
3. Encodes continuous SSL features to discrete semantic tokens
4. Saves token sequences for GPT training

**Outputs:**
- `6-name2semantic.tsv`: Semantic token IDs
  - Format: `filename\ttoken_id1 token_id2 token_id3 ...`

**Model Version Detection:**
The script automatically detects model version based on file size:
- < 82978 KB: v1
- 82978-100000 KB: v2
- 100000-103520 KB: v1
- 103520-700000 KB: v2
- \> 700000 KB: v3/v4

**Key Code Entities:**
- `vq_model.extract_latent()`: Converts SSL features to discrete codes
- `SynthesizerTrn` / `SynthesizerTrnV3`: Version-specific model classes

**Sources:** [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-119](), [webui.py:960-1039]()

### One-Click Execution

**WebUI Function:** [webui.py:1046-1151]() `open1abc()`

The "1Aabc" button in the WebUI executes all three feature extraction stages sequentially:

```mermaid
graph TD
    Start["open1abc() invoked"]
    
    Check1A{"2-name2text.txt<br/>exists?"}
    Run1A["Execute Stage 1A<br/>Text + BERT"]
    
    Run1B["Execute Stage 1B<br/>SSL + Audio"]
    Run1BPro["Execute Stage 1B-SV<br/>Speaker Verification"]
    
    Run1C["Execute Stage 1C<br/>Semantic Tokens"]
    
    Merge["Merge parallel outputs"]
    Complete["Dataset ready"]
    
    Start --> Check1A
    Check1A -->|No or empty| Run1A
    Check1A -->|Yes| Run1B
    Run1A --> Run1B
    
    Run1B --> CheckPro{"Model version<br/>contains 'Pro'?"}
    CheckPro -->|Yes| Run1BPro
    CheckPro -->|No| Run1C
    Run1BPro --> Run1C
    
    Run1C --> Merge
    Merge --> Complete
```

**Parallel Processing:** Each stage can be executed across multiple GPUs by specifying GPU numbers (e.g., `0-1-2` for 3 GPUs).

**Sources:** [webui.py:1046-1151]()

## Output Dataset Structure

After completing Stage 1, the dataset is organized in the `logs/exp_name/` directory:

```
logs/exp_name/
├── 2-name2text.txt          # Phoneme sequences
├── 3-bert/                  # BERT features (Chinese only)
│   ├── audio001.wav.pt
│   ├── audio002.wav.pt
│   └── ...
├── 4-cnhubert/              # SSL features
│   ├── audio001.wav.pt
│   ├── audio002.wav.pt
│   └── ...
├── 5-wav32k/                # Resampled audio
│   ├── audio001.wav
│   ├── audio002.wav
│   └── ...
├── 5.1-sv/                  # Speaker verification (v2Pro only)
│   ├── audio001.wav.pt
│   ├── audio002.wav.pt
│   └── ...
└── 6-name2semantic.tsv      # Semantic tokens
```

### File Format Details

**2-name2text.txt:**
```
audio001.wav	p h o n e1 p h o n e2	[2, 1, 3, 1, 2]	normalized_text
audio002.wav	p h o n e3 p h o n e4	[1, 2, 1, 3]	normalized_text
```

Fields (tab-separated):
1. Filename
2. Space-separated phoneme sequence
3. Word-to-phone mapping (list of phone counts per word)
4. Normalized text

**6-name2semantic.tsv:**
```
item_name	semantic_audio
audio001.wav	142 523 234 156 789 ...
audio002.wav	234 567 123 890 456 ...
```

Fields (tab-separated):
1. Filename
2. Space-separated semantic token IDs

**Binary Feature Files (.pt):**
- BERT features: `[1024, num_phones]` tensor
- SSL features: `[768, num_frames]` tensor
- Speaker verification: `[20480]` tensor (v2Pro only)

**Sources:** [webui.py:819-828](), [webui.py:1003-1011](), [GPT_SoVITS/prepare_datasets/1-get-text.py:139-143](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:99-100]()

## Parallel Processing

All feature extraction stages support multi-GPU parallel processing to accelerate dataset preparation.

### GPU Distribution Strategy

**Configuration:** Specify GPUs as hyphen-separated indices (e.g., `0-1-2` for 3 GPUs)

**Workload Distribution:**
```python
for line in lines[int(i_part) :: int(all_parts)]:
    # Process every all_parts-th line starting from i_part
```

Each GPU processes a disjoint subset of the input list using round-robin distribution.

**Example with 3 GPUs:**
- GPU 0: processes lines 0, 3, 6, 9, ...
- GPU 1: processes lines 1, 4, 7, 10, ...
- GPU 2: processes lines 2, 5, 8, 11, ...

### Output Merging

After parallel processing completes, the WebUI automatically merges partial outputs:

**Stage 1A (Text):**
```python
# Merge 2-name2text-{i}.txt files
for i_part in range(all_parts):
    txt_path = "%s/2-name2text-%s.txt" % (opt_dir, i_part)
    with open(txt_path, "r", encoding="utf8") as f:
        opt += f.read().strip("\n").split("\n")
    os.remove(txt_path)
# Write merged output
with open("%s/2-name2text.txt" % opt_dir, "w", encoding="utf8") as f:
    f.write("\n".join(opt) + "\n")
```

**Stage 1C (Semantic):**
```python
# Merge 6-name2semantic-{i}.tsv files
for i_part in range(all_parts):
    semantic_path = "%s/6-name2semantic-%s.tsv" % (opt_dir, i_part)
    with open(semantic_path, "r", encoding="utf8") as f:
        opt += f.read().strip("\n").split("\n")
    os.remove(semantic_path)
# Write merged output
with open("%s/6-name2semantic.tsv" % opt_dir, "w", encoding="utf8") as f:
    f.write("\n".join(opt) + "\n")
```

**Sources:** [webui.py:817-828](), [webui.py:1003-1011](), [GPT_SoVITS/prepare_datasets/1-get-text.py:108-109](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:111](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:106]()

## Environment Configuration

Feature extraction scripts receive configuration through environment variables set by the WebUI:

| Variable | Description | Example |
|----------|-------------|---------|
| `inp_text` | Path to input text list | `/data/project/input.list` |
| `inp_wav_dir` | Directory containing audio files | `/data/project/audio/` |
| `exp_name` | Experiment name | `my_speaker` |
| `opt_dir` | Output directory | `logs/my_speaker` |
| `i_part` | Current GPU index (0-based) | `0` |
| `all_parts` | Total number of GPUs | `3` |
| `_CUDA_VISIBLE_DEVICES` | GPU device ID | `0` |
| `is_half` | Use FP16 precision | `True` |
| `bert_pretrained_dir` | BERT model path | `GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large` |
| `cnhubert_base_dir` | CNHubert model path | `GPT_SoVITS/pretrained_models/chinese-hubert-base` |
| `pretrained_s2G` | SoVITS-G model path for semantic extraction | `GPT_SoVITS/pretrained_models/s2G488k.pth` |
| `s2config_path` | SoVITS config path | `GPT_SoVITS/configs/s2.json` |

**Sources:** [webui.py:788-806](), [webui.py:878-897](), [webui.py:973-991](), [GPT_SoVITS/prepare_datasets/1-get-text.py:5-13](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:6-16](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:3-11]()

## Next Steps

After completing data preparation:

1. **Verify Output:** Check that all output directories contain files matching your input list count
2. **Configure Training:** Set up training parameters in the WebUI or configuration files
3. **Train GPT Model:** See [GPT Model Training](#6.2)
4. **Train SoVITS Model:** See [SoVITS Model Training](#6.3)

For troubleshooting common data preparation issues, refer to the WebUI error messages which perform automatic validation of input paths and outputs.

**Sources:** [webui.py:784-785](), [webui.py:874-875](), [webui.py:963-964](), [webui.py:1061-1062]()

---

# Page: Audio Preprocessing Tools

# Audio Preprocessing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api.py](api.py)
- [config.py](config.py)
- [tools/my_utils.py](tools/my_utils.py)
- [tools/slice_audio.py](tools/slice_audio.py)
- [tools/slicer2.py](tools/slicer2.py)
- [tools/subfix_webui.py](tools/subfix_webui.py)
- [tools/uvr5/webui.py](tools/uvr5/webui.py)
- [webui.py](webui.py)

</details>



This page documents the audio preprocessing utilities used to prepare raw audio recordings for training in GPT-SoVITS. These tools clean, segment, and organize audio data before feature extraction.

**Scope**: This page covers vocal separation (UVR5), audio slicing, denoising, and annotation tools. For automatic speech recognition used in transcription, see [Automatic Speech Recognition](#5.2). For subsequent feature extraction steps, see [Feature Extraction Scripts](#5.3).

## Overview

The preprocessing pipeline transforms raw recordings into training-ready segments through four main tools:

| Tool | Purpose | Port | Entry Point |
|------|---------|------|-------------|
| UVR5 | Vocal/accompaniment separation, reverb/echo removal | 9873 | [tools/uvr5/webui.py]() |
| Audio Slicer | Silence-based segmentation | N/A | [tools/slice_audio.py]() |
| Denoiser | 16kHz noise reduction | N/A | [tools/cmd-denoise.py]() |
| Annotation Tool | Manual transcription correction, segment editing | 9871 | [tools/subfix_webui.py]() |

All tools are integrated into the main WebUI ([webui.py]()) and can be launched as separate processes or invoked programmatically.

Sources: [webui.py:1-484](), [config.py:140-143]()

## Processing Workflow

```mermaid
graph LR
    RawAudio["Raw Audio Files<br/>(*.wav, *.mp3, etc)"]
    
    UVR5["UVR5 Separation<br/>tools/uvr5/webui.py<br/>Remove BGM/reverb"]
    
    Denoise["Denoiser<br/>tools/cmd-denoise.py<br/>16kHz cleanup"]
    
    Slicer["Audio Slicer<br/>tools/slice_audio.py<br/>Silence detection"]
    
    Annotate["Annotation Tool<br/>tools/subfix_webui.py<br/>Manual editing"]
    
    CleanSegments["Clean Audio Segments<br/>Ready for ASR"]
    
    RawAudio -->|"Optional: Has BGM/reverb"| UVR5
    RawAudio -->|"Optional: Noisy"| Denoise
    UVR5 --> Slicer
    Denoise --> Slicer
    RawAudio -->|"Direct"| Slicer
    Slicer --> Annotate
    Annotate --> CleanSegments
```

**Typical workflow**:
1. **UVR5**: Remove background music and reverb from recordings
2. **Denoiser**: Reduce environmental noise (optional)
3. **Slicer**: Split long audio into training-length segments (2-15 seconds)
4. **Annotation**: Review and edit segmentation, correct transcriptions

Sources: [webui.py:298-326](), [webui.py:432-482](), [webui.py:682-757](), [webui.py:270-295]()

## UVR5 Vocal Separation

UVR5 (Ultimate Vocal Remover 5) separates vocals from accompaniment and removes acoustic artifacts like reverb and echo. Essential for preparing recordings with background music or environmental effects.

### Architecture

```mermaid
graph TB
    Input["Input Audio<br/>Any format, stereo/mono"]
    
    Reformat["FFmpeg Reformat<br/>→ 44.1kHz, stereo, PCM"]
    
    ModelLoad["Model Loading<br/>weight_uvr5_root"]
    
    HP2["HP2 Model<br/>VR architecture<br/>Preserves harmony"]
    HP3["HP3 Model<br/>VR architecture<br/>Better main vocal"]
    HP5["HP5 Model<br/>VR architecture<br/>Main vocal only"]
    Roformer["BS-Roformer<br/>.ckpt + .yaml<br/>Transformer-based"]
    Dereverb["MDXNet Dereverb<br/>onnx_dereverb_By_FoxJoy<br/>Stereo reverb removal"]
    DeEcho["DeEcho Models<br/>VR architecture<br/>Delay removal"]
    
    Process["Processing<br/>pre_fun._path_audio_"]
    
    OutputVocal["Vocal Output<br/>opt_vocal_root"]
    OutputIns["Instrumental Output<br/>opt_ins_root"]
    
    Input --> Reformat
    Reformat --> ModelLoad
    ModelLoad --> HP2
    ModelLoad --> HP3
    ModelLoad --> HP5
    ModelLoad --> Roformer
    ModelLoad --> Dereverb
    ModelLoad --> DeEcho
    HP2 --> Process
    HP3 --> Process
    HP5 --> Process
    Roformer --> Process
    Dereverb --> Process
    DeEcho --> Process
    Process --> OutputVocal
    Process --> OutputIns
```

Sources: [tools/uvr5/webui.py:45-125]()

### Model Categories

**1. Vocal Preservation (HP2, HP3)**
- Retain harmonies and backing vocals
- HP3 may leak slight accompaniment but preserves main vocal better than HP2
- Use case: Solo vocal recordings without harmonies

**2. Main Vocal Only (HP5)**
- Isolates lead vocal, suppresses harmonies
- May slightly weaken main vocal quality
- Use case: Recordings with multiple vocal tracks

**3. Dereverb/DeEcho**
- **MDXNet Dereverb**: Best for stereo reverb, cannot remove mono reverb
- **DeEcho-Normal**: Standard delay removal
- **DeEcho-Aggressive**: More thorough delay removal
- **DeEcho-DeReverb**: Combined delay and reverb removal, ~2x slower, can remove mono reverb

Recommended clean configuration: MDXNet Dereverb → DeEcho-Aggressive

Sources: [tools/uvr5/webui.py:137-168]()

### Implementation Details

Model loading logic:
```python
# tools/uvr5/webui.py:52-74
if model_name == "onnx_dereverb_By_FoxJoy":
    pre_fun = MDXNetDereverb(15)
elif "roformer" in model_name.lower():
    func = Roformer_Loader
    pre_fun = func(
        model_path=os.path.join(weight_uvr5_root, model_name + ".ckpt"),
        config_path=os.path.join(weight_uvr5_root, model_name + ".yaml"),
        device=device, is_half=is_half
    )
else:
    func = AudioPre if "DeEcho" not in model_name else AudioPreDeEcho
    pre_fun = func(
        agg=int(agg),
        model_path=os.path.join(weight_uvr5_root, model_name + ".pth"),
        device=device, is_half=is_half
    )
```

Processing pipeline:
1. Check if audio is 44.1kHz stereo; if not, reformat with ffmpeg ([tools/uvr5/webui.py:86-100]())
2. Process through selected model's `_path_audio_` method ([tools/uvr5/webui.py:103]())
3. Output to separate directories for vocal and instrumental tracks

**Aggression parameter** (`agg`): Controls vocal extraction aggressiveness (0-20), currently not exposed in UI ([tools/uvr5/webui.py:182-190]())

Sources: [tools/uvr5/webui.py:45-125]()

### WebUI Integration

Launched from main WebUI via `change_uvr5()`:

```python
# webui.py:301-325
def change_uvr5():
    global p_uvr5
    if p_uvr5 is None:
        cmd = '"%s" -s tools/uvr5/webui.py "%s" %s %s %s' % (
            python_exec, infer_device, is_half, webui_port_uvr5, is_share
        )
        p_uvr5 = Popen(cmd, shell=True)
        # ... yield status updates
    else:
        kill_process(p_uvr5.pid, process_name_uvr5)
        p_uvr5 = None
```

The UVR5 WebUI runs as a separate Gradio app on port 9873 (configurable via `webui_port_uvr5`).

Sources: [webui.py:298-325](), [config.py:141]()

## Audio Slicer

The audio slicer segments long recordings into training-appropriate chunks (typically 2-15 seconds) based on silence detection.

### Algorithm Overview

```mermaid
graph TB
    Audio["Input Audio<br/>32kHz resampled"]
    
    RMS["Calculate RMS<br/>get_rms()<br/>Frame-wise energy"]
    
    Threshold["Apply Threshold<br/>threshold parameter<br/>Identify silence frames"]
    
    Classify["Classify Segments<br/>min_interval<br/>min_length"]
    
    Leading["Leading Silence<br/>silence_start == 0"]
    Middle["Middle Silence<br/>Potential cut point"]
    Trailing["Trailing Silence<br/>End of audio"]
    
    KeepSilence["Determine Silence Retention<br/>max_sil_kept parameter"]
    
    Chunks["Output Chunks<br/>[audio, start_frame, end_frame]"]
    
    Audio --> RMS
    RMS --> Threshold
    Threshold --> Classify
    Classify --> Leading
    Classify --> Middle
    Classify --> Trailing
    Leading --> KeepSilence
    Middle --> KeepSilence
    Trailing --> KeepSilence
    KeepSilence --> Chunks
```

Sources: [tools/slicer2.py:67-152]()

### Core Parameters

| Parameter | Default | Unit | Description |
|-----------|---------|------|-------------|
| `threshold` | -40 | dB | RMS threshold below which frame is considered silent |
| `min_length` | 5000 | ms | Minimum duration for each output segment |
| `min_interval` | 300 | ms | Minimum silence duration to trigger a cut |
| `hop_size` | 20 | ms | RMS calculation frame step size (precision vs speed) |
| `max_sil_kept` | 5000 | ms | Maximum silence retained around each segment |

Sources: [tools/slicer2.py:39-58]()

### Slicer Class Implementation

The `Slicer` class in [tools/slicer2.py]() implements the core algorithm:

**Initialization** ([tools/slicer2.py:39-58]()):
```python
class Slicer:
    def __init__(self, sr: int, threshold: float = -40.0, 
                 min_length: int = 5000, min_interval: int = 300,
                 hop_size: int = 20, max_sil_kept: int = 5000):
        # Convert milliseconds to samples/frames
        min_interval = sr * min_interval / 1000
        self.threshold = 10 ** (threshold / 20.0)  # dB to linear
        self.hop_size = round(sr * hop_size / 1000)
        self.win_size = min(round(min_interval), 4 * self.hop_size)
        self.min_length = round(sr * min_length / 1000 / self.hop_size)
        self.min_interval = round(min_interval / self.hop_size)
        self.max_sil_kept = round(sr * max_sil_kept / 1000 / self.hop_size)
```

**Slicing logic** ([tools/slicer2.py:67-152]()):
1. Calculate RMS for each frame using `get_rms()` ([tools/slicer2.py:5-35]())
2. Iterate through frames, tracking silence regions
3. When non-silent frame follows sufficient silence:
   - Check if interval ≥ `min_interval` AND clip ≥ `min_length`
   - Record cut point based on `max_sil_kept` constraints
4. Return list of `[waveform_chunk, start_sample, end_sample]`

Sources: [tools/slicer2.py:38-152]()

### Usage in Pipeline

The `slice()` function in [tools/slice_audio.py]() wraps the Slicer class:

```python
# tools/slice_audio.py:13-50
def slice(inp, opt_root, threshold, min_length, min_interval, 
          hop_size, max_sil_kept, _max, alpha, i_part, all_part):
    # Initialize slicer at 32kHz
    slicer = Slicer(sr=32000, threshold=int(threshold), 
                    min_length=int(min_length), ...)
    
    # Process files (supports parallel processing)
    for inp_path in input[int(i_part)::int(all_part)]:
        audio = load_audio(inp_path, 32000)
        for chunk, start, end in slicer.slice(audio):
            # Normalize and save chunk
            tmp_max = np.abs(chunk).max()
            chunk = (chunk / tmp_max * (_max * alpha)) + (1 - alpha) * chunk
            wavfile.write(f"{opt_root}/{name}_{start:010d}_{end:010d}.wav",
                         32000, (chunk * 32767).astype(np.int16))
```

**Normalization parameters**:
- `_max`: Target maximum amplitude (typically 0.9)
- `alpha`: Blend factor between normalized and original (0-1)

Sources: [tools/slice_audio.py:13-50]()

### WebUI Integration

Launched via `open_slice()` in main WebUI:

```python
# webui.py:682-757
def open_slice(inp, opt_root, threshold, min_length, min_interval, 
               hop_size, max_sil_kept, _max, alpha, n_parts):
    # Support parallel processing across n_parts workers
    for i_part in range(n_parts):
        cmd = '"%s" -s tools/slice_audio.py "%s" "%s" %s %s %s %s %s %s %s %s %s' % (
            python_exec, inp, opt_root, threshold, min_length, 
            min_interval, hop_size, max_sil_kept, _max, alpha, 
            i_part, n_parts
        )
        p = Popen(cmd, shell=True)
        ps_slice.append(p)
```

The function supports:
- Single file or directory input
- Parallel processing across multiple workers (specified by `n_parts`)
- Output files named with start/end frame positions

Sources: [webui.py:682-757]()

## Denoiser

The denoiser removes background noise from audio recordings, operating at 16kHz for efficiency.

### Implementation

Invoked via `open_denoise()` in main WebUI:

```python
# webui.py:432-470
def open_denoise(denoise_inp_dir, denoise_opt_dir):
    global p_denoise
    if p_denoise == None:
        cmd = '"%s" -s tools/cmd-denoise.py -i "%s" -o "%s" -p %s' % (
            python_exec, denoise_inp_dir, denoise_opt_dir,
            "float16" if is_half == True else "float32"
        )
        p_denoise = Popen(cmd, shell=True)
        p_denoise.wait()
        # ... status updates
```

**Parameters**:
- `-i`: Input directory path
- `-o`: Output directory path
- `-p`: Precision (`float16` or `float32`)

The actual denoising implementation is in [tools/cmd-denoise.py]() (not shown in provided files).

Sources: [webui.py:429-482]()

## Audio Annotation Tool

The annotation WebUI (`tools/subfix_webui.py`) provides manual correction and editing of segmented audio with transcriptions.

### Architecture

```mermaid
graph TB
    LoadFile["Load File<br/>b_load_file()"]
    
    JSONFormat["JSON Format<br/>{text, wav_path}"]
    ListFormat["List Format<br/>wav_path|speaker|lang|text"]
    
    Display["Display Batch<br/>b_change_index()<br/>10 items default"]
    
    Edit["Manual Editing"]
    TextEdit["Edit Text<br/>Gradio Textbox"]
    AudioPlay["Play Audio<br/>Gradio Audio"]
    Select["Select Items<br/>Gradio Checkbox"]
    
    Operations["Batch Operations"]
    Submit["Submit Text<br/>b_submit_change()"]
    Split["Split Audio<br/>b_audio_split()"]
    Merge["Merge Audio<br/>b_merge_audio()"]
    Delete["Delete Audio<br/>b_delete_audio()"]
    
    SaveFile["Save File<br/>b_save_file()"]
    
    LoadFile --> JSONFormat
    LoadFile --> ListFormat
    JSONFormat --> Display
    ListFormat --> Display
    Display --> Edit
    Edit --> TextEdit
    Edit --> AudioPlay
    Edit --> Select
    TextEdit --> Operations
    Select --> Operations
    Operations --> Submit
    Operations --> Split
    Operations --> Merge
    Operations --> Delete
    Submit --> SaveFile
    Split --> SaveFile
    Merge --> SaveFile
    Delete --> SaveFile
```

Sources: [tools/subfix_webui.py:1-425]()

### Core Functionality

**Data Loading**:
- Supports JSON (one object per line) or List (pipe-delimited) formats
- Global variables track current state: `g_data_json`, `g_index`, `g_max_json_index`
- Configurable batch size (`g_batch`, default 10)

Sources: [tools/subfix_webui.py:238-273]()

**Text Submission** (`b_submit_change`):
```python
# tools/subfix_webui.py:96-107
def b_submit_change(*text_list):
    change = False
    for i, new_text in enumerate(text_list):
        if g_index + i <= g_max_json_index:
            new_text = new_text.strip() + " "
            if g_data_json[g_index + i][g_json_key_text] != new_text:
                g_data_json[g_index + i][g_json_key_text] = new_text
                change = True
    if change:
        b_save_file()
```

**Audio Splitting** (`b_audio_split`):
- Select one audio item via checkbox
- Specify split point in seconds
- Creates new file with suffix `_00.wav`, `_01.wav`, etc.
- Inserts new entry into data list

Sources: [tools/subfix_webui.py:149-175]()

**Audio Merging** (`b_merge_audio`):
- Select multiple audio items
- Concatenates audio with specified silence interval
- Combines text fields
- Overwrites first file, deletes others

Sources: [tools/subfix_webui.py:178-219]()

**Deletion** (`b_delete_audio`):
- Removes selected items from data list
- Does NOT delete actual audio files
- Updates index if necessary

Sources: [tools/subfix_webui.py:110-131]()

### Navigation Controls

| Control | Function | Behavior |
|---------|----------|----------|
| Index Slider | Jump to position | Display batch starting at index |
| Previous Index | Navigate backward | Move back by batch size |
| Next Index | Navigate forward | Auto-saves before moving |
| Batch Size | Control display | Fixed at initialization (default 10) |
| Submit Text | Save edits | Write changes to memory and file |

Sources: [tools/subfix_webui.py:38-93](), [tools/subfix_webui.py:311-417]()

### Integration with Main WebUI

Launched via `change_label()`:

```python
# webui.py:270-295
def change_label(path_list):
    global p_label
    if p_label is None:
        cmd = '"%s" -s tools/subfix_webui.py --load_list "%s" --webui_port %s --is_share %s' % (
            python_exec, path_list, webui_port_subfix, is_share
        )
        p_label = Popen(cmd, shell=True)
```

Runs on port 9871 (configurable via `webui_port_subfix`).

Sources: [webui.py:267-295](), [config.py:143]()

## Process Management in WebUI

The main WebUI manages preprocessing tools as separate subprocesses:

### Process Variables

```python
# webui.py:204-208
p_label = None      # Annotation tool (subfix_webui)
p_uvr5 = None       # UVR5 vocal separation
p_asr = None        # ASR transcription (see 5.2)
p_denoise = None    # Denoiser
ps_slice = []       # Audio slicer (can be multiple parallel processes)
```

### Process Lifecycle

**Launch pattern**:
```python
def change_tool():
    global p_tool
    if p_tool is None:
        cmd = '"%s" -s tool_script.py <args>' % python_exec
        p_tool = Popen(cmd, shell=True)
        yield (status_message, button_visibility_updates)
    else:
        kill_process(p_tool.pid, process_name)
        p_tool = None
```

**Termination** (`kill_process`):
- Windows: Uses `taskkill /t /f /pid <pid>` ([webui.py:235-238]())
- Unix: Kills process tree recursively via `psutil` ([webui.py:211-228]())

Sources: [webui.py:211-241](), [webui.py:234-241]()

### Status Reporting

The `process_info()` helper generates internationalized status messages:

```python
# webui.py:244-264
def process_info(process_name="", indicator=""):
    if indicator == "opened":
        return process_name + i18n("已开启")
    elif indicator == "running":
        return process_name + i18n("运行中")
    elif indicator == "finish":
        return process_name + i18n("已完成")
    # ... more states
```

Sources: [webui.py:244-264]()

## Integration with Training Pipeline

After preprocessing, audio segments proceed through:

1. **ASR** (see [Automatic Speech Recognition](#5.2)): Generate transcriptions
2. **Feature Extraction** (see [Feature Extraction Scripts](#5.3)):
   - Stage 1A: BERT text features
   - Stage 1B: CNHubert SSL features
   - Stage 1C: Semantic tokens

Preprocessed audio must meet these requirements:
- **Sampling rate**: Will be resampled to 32kHz during feature extraction
- **Duration**: 2-15 seconds optimal (enforced by slicer)
- **Quality**: Clean vocals without BGM, reverb, or significant noise
- **Format**: Any format supported by `ffmpeg` (converted during loading)

Sources: [webui.py:780-1039]()

## File Format Specifications

### List Format (`.list`)

Pipe-delimited format used throughout the pipeline:

```
wav_path|speaker_name|language|text
```

Example:
```
output/sliced/audio_0000000000_0000032000.wav|speaker1|zh|你好世界
output/sliced/audio_0000032000_0000064000.wav|speaker1|zh|这是测试
```

Fields:
- `wav_path`: Absolute or relative path to audio file
- `speaker_name`: Speaker identifier (can be arbitrary)
- `language`: Language code (`zh`, `en`, `ja`, `ko`, `yue`)
- `text`: Transcription text (auto-generated by ASR or manual)

Sources: [tools/subfix_webui.py:246-259]()

### JSON Format

Alternative format for annotation tool:

```json
{"text": "transcription", "wav_path": "/path/to/audio.wav"}
```

Each line is a separate JSON object (not a JSON array).

Sources: [tools/subfix_webui.py:238-243]()

## Utility Functions

### Path Cleaning

```python
# tools/my_utils.py:40-46
def clean_path(path_str: str):
    if path_str.endswith(("\\", "/")):
        return clean_path(path_str[0:-1])
    path_str = path_str.replace("/", os.sep).replace("\\", os.sep)
    return path_str.strip(" '\n\"\u202a")
```

Removes:
- Leading/trailing spaces, quotes, newlines
- Unicode left-to-right mark (`\u202a`)
- Trailing slashes

Sources: [tools/my_utils.py:40-46]()

### Audio Loading

```python
# tools/my_utils.py:16-37
def load_audio(file, sr):
    out, _ = (
        ffmpeg.input(file, threads=0)
        .output("-", format="f32le", acodec="pcm_f32le", ac=1, ar=sr)
        .run(cmd=["ffmpeg", "-nostdin"], capture_stdout=True, capture_stderr=True)
    )
    return np.frombuffer(out, np.float32).flatten()
```

Returns mono float32 audio at specified sample rate using `ffmpeg`.

Sources: [tools/my_utils.py:16-37]()

### Existence Checking

```python
# tools/my_utils.py:49-87
def check_for_existance(file_list: list = None, 
                       is_train=False, 
                       is_dataset_processing=False):
    # Validates file/directory existence
    # Shows Gradio warnings for missing items
```

Used throughout WebUI to validate inputs before launching processes.

Sources: [tools/my_utils.py:49-87]()

## Summary

The audio preprocessing tools form a complete pipeline for preparing raw recordings:

1. **UVR5**: Remove unwanted audio (BGM, reverb, echo) using neural models
2. **Slicer**: Segment into training-appropriate lengths via silence detection  
3. **Denoiser**: Clean environmental noise at 16kHz
4. **Annotation**: Manual review, correction, and segment editing

All tools integrate into the main WebUI as managed subprocesses, with automatic path handling, error checking, and internationalized status reporting. The output—clean, segmented audio with transcriptions in `.list` format—feeds directly into the feature extraction pipeline.

---

# Page: Automatic Speech Recognition

# Automatic Speech Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/text/.gitignore](GPT_SoVITS/text/.gitignore)
- [api.py](api.py)
- [config.py](config.py)
- [tools/asr/config.py](tools/asr/config.py)
- [tools/asr/fasterwhisper_asr.py](tools/asr/fasterwhisper_asr.py)
- [tools/asr/funasr_asr.py](tools/asr/funasr_asr.py)
- [tools/asr/models/.gitignore](tools/asr/models/.gitignore)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This page documents the Automatic Speech Recognition (ASR) subsystem used in GPT-SoVITS for generating text transcriptions from audio files during the data preparation phase. The ASR system is part of Phase 0 preprocessing and produces annotated transcription files that serve as input for subsequent feature extraction steps.

For information about the complete data preparation workflow, see [Data Preparation](#5). For manual text correction and annotation tools, see [Audio Annotation and Management](#5.4).

## Overview

GPT-SoVITS integrates two complementary ASR systems that are automatically selected based on the target language:

| ASR System | Languages Supported | Model Sizes | Precision Options |
|------------|-------------------|-------------|-------------------|
| **FunASR (达摩 ASR)** | Chinese (`zh`), Cantonese (`yue`) | Large | float32 |
| **Faster Whisper** | Multi-language (`auto`, `en`, `ja`, `ko`, etc.) | medium, medium.en, large-v2, large-v3, large-v3-turbo | float32, float16, int8 |

The system automatically routes Chinese and Cantonese audio through FunASR for optimal recognition quality, while other languages use Faster Whisper. This language-specific routing occurs even when Faster Whisper initially detects Chinese text.

**Sources:** [tools/asr/config.py:15-23](), [tools/asr/fasterwhisper_asr.py:129-131]()

## System Architecture

```mermaid
graph TB
    subgraph "WebUI Entry Point"
        WebUI["webui.py<br/>open_asr()"]
        ASRDict["asr_dict<br/>tools/asr/config.py"]
    end
    
    subgraph "ASR Router"
        Router["Language-based Routing"]
        FunASRPath["funasr_asr.py"]
        WhisperPath["fasterwhisper_asr.py"]
    end
    
    subgraph "FunASR System"
        FunModel["AutoModel<br/>from funasr"]
        FunChinese["speech_paraformer-large<br/>zh model"]
        FunCantonese["speech_UniASR<br/>yue model"]
        FunVAD["speech_fsmn_vad<br/>VAD model"]
        FunPunc["punc_ct-transformer<br/>Punctuation model"]
    end
    
    subgraph "Faster Whisper System"
        WhisperModel["WhisperModel<br/>from faster_whisper"]
        WhisperSizes["Model Sizes:<br/>medium, large-v3, etc."]
        WhisperLangDetect["Language Detection<br/>info.language"]
        FallbackCheck{"Detected zh/yue?"}
    end
    
    subgraph "Model Storage"
        ModelDir["tools/asr/models/<br/>Downloaded models"]
        HFDownload["HuggingFace<br/>snapshot_download_hf"]
        MSDownload["ModelScope<br/>snapshot_download_ms"]
    end
    
    subgraph "Output Generation"
        ProcessLoop["File Processing Loop"]
        OutputFormat["filepath|speaker|lang|text"]
        OutputFile["output/asr_opt/<br/>{folder_name}.list"]
    end
    
    WebUI --> ASRDict
    ASRDict --> Router
    Router -->|"zh, yue"| FunASRPath
    Router -->|"other langs"| WhisperPath
    
    FunASRPath --> FunModel
    FunModel --> FunChinese
    FunModel --> FunCantonese
    FunModel --> FunVAD
    FunModel --> FunPunc
    
    WhisperPath --> WhisperModel
    WhisperModel --> WhisperSizes
    WhisperModel --> WhisperLangDetect
    WhisperLangDetect --> FallbackCheck
    FallbackCheck -->|Yes| FunASRPath
    FallbackCheck -->|No| ProcessLoop
    
    HFDownload --> ModelDir
    MSDownload --> ModelDir
    ModelDir --> FunModel
    ModelDir --> WhisperModel
    
    FunModel --> ProcessLoop
    ProcessLoop --> OutputFormat
    OutputFormat --> OutputFile
    
    style WebUI fill:#f9f9f9
    style Router fill:#f9f9f9
    style ProcessLoop fill:#f9f9f9
```

**Sources:** [webui.py:371-415](), [tools/asr/config.py:15-23](), [tools/asr/fasterwhisper_asr.py:104-148](), [tools/asr/funasr_asr.py:73-98]()

## ASR Configuration System

The ASR system configuration is centralized in `asr_dict`, which maps user-facing ASR names to their implementation details:

```mermaid
graph LR
    subgraph "asr_dict Structure"
        Dict["asr_dict<br/>config.py"]
        
        subgraph "FunASR Entry"
            FunKey["'达摩 ASR (中文)'"]
            FunLang["lang: ['zh', 'yue']"]
            FunSize["size: ['large']"]
            FunPath["path: 'funasr_asr.py'"]
            FunPrec["precision: ['float32']"]
        end
        
        subgraph "Whisper Entry"
            WhisperKey["'Faster Whisper (多语种)'"]
            WhisperLang["lang: ['auto', 'en', 'ja', 'ko']"]
            WhisperSize["size: get_models()"]
            WhisperPath["path: 'fasterwhisper_asr.py'"]
            WhisperPrec["precision: ['float32', 'float16', 'int8']"]
        end
    end
    
    Dict --> FunKey
    FunKey --> FunLang
    FunKey --> FunSize
    FunKey --> FunPath
    FunKey --> FunPrec
    
    Dict --> WhisperKey
    WhisperKey --> WhisperLang
    WhisperKey --> WhisperSize
    WhisperKey --> WhisperPath
    WhisperKey --> WhisperPrec
```

**Sources:** [tools/asr/config.py:15-23]()

## FunASR Implementation

FunASR is Alibaba's speech recognition framework optimized for Chinese and Cantonese languages. The system uses separate model pipelines for each language.

### Model Architecture

```mermaid
graph TB
    subgraph "create_model() Function"
        LangCheck{"Language?"}
        
        subgraph "Chinese Pipeline"
            ZhVAD["VAD Model<br/>speech_fsmn_vad_zh-cn-16k-common-pytorch"]
            ZhPunc["Punctuation Model<br/>punc_ct-transformer_zh-cn-common-vocab272727-pytorch"]
            ZhASR["ASR Model<br/>speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"]
        end
        
        subgraph "Cantonese Pipeline"
            YueASR["ASR Model<br/>speech_UniASR_asr_2pass-cantonese-CHS-16k-common-vocab1468-tensorflow1-online"]
            YueNoVAD["VAD: None"]
            YueNoPunc["Punc: None"]
        end
        
        AutoModel["AutoModel<br/>funasr.AutoModel"]
        ModelCache["funasr_models dict<br/>Cached models"]
    end
    
    LangCheck -->|"zh"| ZhVAD
    LangCheck -->|"zh"| ZhPunc
    LangCheck -->|"zh"| ZhASR
    LangCheck -->|"yue"| YueASR
    LangCheck -->|"yue"| YueNoVAD
    LangCheck -->|"yue"| YueNoPunc
    
    ZhVAD --> AutoModel
    ZhPunc --> AutoModel
    ZhASR --> AutoModel
    YueASR --> AutoModel
    
    AutoModel --> ModelCache
```

The Chinese pipeline includes Voice Activity Detection (VAD) and punctuation restoration, while the Cantonese pipeline uses a simpler unified model.

**Sources:** [tools/asr/funasr_asr.py:24-70]()

### Processing Workflow

The `execute_asr()` function in FunASR follows this workflow:

1. **Model Initialization**: Load or retrieve cached model via `create_model(language)`
2. **File Iteration**: Process each audio file in `input_folder`
3. **Transcription**: Call `model.generate(input=file_path)[0]["text"]`
4. **Output Formatting**: Format as `filepath|speaker|language|text`
5. **File Writing**: Save to `{output_folder}/{folder_name}.list`

**Sources:** [tools/asr/funasr_asr.py:73-98]()

### Single-File ASR Function

The `only_asr()` function provides a standalone interface for processing individual files without generating list files:

```python
def only_asr(input_file, language):
    model = create_model(language)
    text = model.generate(input=input_file)[0]["text"]
    return text
```

This function is called by Faster Whisper when Chinese/Cantonese text is detected.

**Sources:** [tools/asr/funasr_asr.py:14-21]()

## Faster Whisper Implementation

Faster Whisper is an optimized implementation of OpenAI's Whisper model using CTranslate2 for faster inference.

### Model Management

```mermaid
graph TB
    subgraph "download_model() Function"
        SizeInput["model_size parameter"]
        ConnCheck{"Network Check<br/>huggingface.co"}
        
        SourceHF["Source: HuggingFace"]
        SourceMS["Source: ModelScope"]
        
        subgraph "Model Variants"
            Standard["Standard Models<br/>medium, large-v2, large-v3"]
            Distil["Distilled Models<br/>distil-large-v3.5"]
            Turbo["Turbo Model<br/>large-v3-turbo"]
        end
        
        RepoID["Repository ID Construction"]
        LocalPath["Local Path<br/>tools/asr/models/"]
        
        subgraph "Required Files"
            ConfigJSON["config.json"]
            ModelBin["model.bin"]
            TokenizerJSON["tokenizer.json"]
            VocabFiles["vocabulary.txt/json<br/>preprocessor_config.json"]
        end
        
        Download["snapshot_download"]
    end
    
    SizeInput --> ConnCheck
    ConnCheck -->|Reachable| SourceHF
    ConnCheck -->|Timeout| SourceMS
    
    SourceHF --> Standard
    SourceHF --> Distil
    SourceHF --> Turbo
    SourceMS --> Standard
    
    Standard --> RepoID
    Distil --> RepoID
    Turbo --> RepoID
    
    RepoID --> Download
    LocalPath --> Download
    ConfigJSON --> Download
    ModelBin --> Download
    TokenizerJSON --> Download
    VocabFiles --> Download
    
    Download --> LocalPath
```

**Sources:** [tools/asr/fasterwhisper_asr.py:42-101]()

### Language Detection and Routing

The Faster Whisper system implements intelligent language detection with automatic fallback to FunASR:

```mermaid
graph TB
    subgraph "execute_asr() Processing"
        LoadModel["WhisperModel<br/>device, compute_type"]
        FileLoop["Iterate audio files"]
        
        Transcribe["model.transcribe()<br/>beam_size=5<br/>vad_filter=True<br/>vad_parameters"]
        
        InfoLang["info.language"]
        LangCheck{"Language in<br/>['zh', 'yue']?"}
        
        FallbackFun["only_asr()<br/>FunASR processing"]
        WhisperText["Use Whisper segments"]
        
        FormatOutput["Format output line"]
        WriteFile["Write .list file"]
    end
    
    LoadModel --> FileLoop
    FileLoop --> Transcribe
    Transcribe --> InfoLang
    InfoLang --> LangCheck
    
    LangCheck -->|Yes| FallbackFun
    LangCheck -->|No| WhisperText
    
    FallbackFun --> FormatOutput
    WhisperText --> FormatOutput
    FormatOutput --> WriteFile
```

**Key Implementation Details:**

- **VAD Parameters**: `min_silence_duration_ms=700` for better segmentation
- **Beam Size**: 5 for balanced accuracy and speed
- **Automatic Language Detection**: When `language=None` (user selects "auto")
- **Chinese/Cantonese Fallback**: Lines 129-131 detect and redirect to FunASR

**Sources:** [tools/asr/fasterwhisper_asr.py:104-148](), [tools/asr/fasterwhisper_asr.py:129-131]()

### Supported Language Codes

Faster Whisper supports 100+ languages. The implementation defines supported codes in `language_code_list`:

| Code | Language | Code | Language | Code | Language |
|------|----------|------|----------|------|----------|
| `zh` | Chinese | `en` | English | `ja` | Japanese |
| `ko` | Korean | `yue` | Cantonese | `auto` | Auto-detect |
| `ar` | Arabic | `de` | German | `fr` | French |
| `ru` | Russian | `es` | Spanish | `hi` | Hindi |

(Plus 90+ additional language codes)

**Sources:** [tools/asr/fasterwhisper_asr.py:17-38]()

## WebUI Integration

The ASR functionality is exposed through the main WebUI via the `open_asr()` function:

```mermaid
graph TB
    subgraph "webui.py ASR Integration"
        UITrigger["User clicks ASR button"]
        GlobalCheck["Check global p_asr"]
        
        subgraph "Process Setup"
            CleanPaths["my_utils.clean_path()<br/>Input/output paths"]
            CheckExist["check_for_existance()"]
            CmdBuild["Command Construction"]
        end
        
        subgraph "Command Parameters"
            PythonExec["python_exec"]
            ASRPath["asr_dict[model]['path']"]
            InputDir["-i input_folder"]
            OutputDir["-o output_folder"]
            ModelSize["-s model_size"]
            Language["-l language"]
            Precision["-p precision"]
        end
        
        SubProc["Popen subprocess"]
        Wait["p_asr.wait()"]
        UpdateUI["Update UI components"]
        SetOutput["Set output file path"]
    end
    
    UITrigger --> GlobalCheck
    GlobalCheck -->|None| CleanPaths
    GlobalCheck -->|Exists| UpdateUI
    
    CleanPaths --> CheckExist
    CheckExist --> CmdBuild
    
    CmdBuild --> PythonExec
    CmdBuild --> ASRPath
    CmdBuild --> InputDir
    CmdBuild --> OutputDir
    CmdBuild --> ModelSize
    CmdBuild --> Language
    CmdBuild --> Precision
    
    PythonExec --> SubProc
    ASRPath --> SubProc
    SubProc --> Wait
    Wait --> SetOutput
    SetOutput --> UpdateUI
```

**Command Construction Example:**

```
"{python_exec}" -s tools/asr/{asr_script} 
  -i "{input_dir}" 
  -o "{output_dir}" 
  -s {model_size} 
  -l {language} 
  -p {precision}
```

**Sources:** [webui.py:371-415]()

### Process Lifecycle Management

The WebUI maintains a global `p_asr` variable to track the ASR subprocess:

- **Start**: `p_asr = Popen(cmd, shell=True)` (line 395)
- **Wait**: `p_asr.wait()` blocks until completion (line 396)
- **Reset**: `p_asr = None` after completion (line 397)
- **Terminate**: `close_asr()` function kills the process if needed (lines 417-426)

**Sources:** [webui.py:395-397](), [webui.py:417-426]()

## Output Format Specification

Both ASR systems generate output files in identical format, ensuring consistency across the pipeline.

### File Structure

**Output Path:** `{output_folder}/{input_folder_basename}.list`

**Line Format:** `filepath|speaker|language|text`

**Example:**

```
/path/to/audio/001.wav|dataset_name|ZH|这是一段中文语音。
/path/to/audio/002.wav|dataset_name|EN|This is English speech.
/path/to/audio/003.wav|dataset_name|JA|これは日本語です。
```

### Field Definitions

| Field | Source | Description |
|-------|--------|-------------|
| `filepath` | `file_path` variable | Absolute path to audio file |
| `speaker` | `output_file_name` | Basename of input folder (used as speaker identifier) |
| `language` | `info.language.upper()` | Detected/specified language code (uppercase) |
| `text` | Transcription result | Raw transcribed text from ASR model |

**Sources:** [tools/asr/fasterwhisper_asr.py:136](), [tools/asr/funasr_asr.py:87]()

### Downstream Usage

This output format is consumed by:
1. **Manual Correction Tool** (`tools/subfix_webui.py`) - loads `.list` file for editing
2. **Feature Extraction** (`1-get-text.py`) - parses for BERT feature generation
3. **Dataset Formatting** - structures training data

**Sources:** [webui.py:270-295]()

## Model Download and Caching

Both ASR systems implement automatic model downloading with intelligent fallback.

### Download Strategy

```mermaid
graph LR
    subgraph "Model Download Flow"
        Request["Model Request"]
        Check["Check local cache<br/>tools/asr/models/"]
        
        Exists{"Model Exists?"}
        
        Network["Network Check"]
        Source{"Which Source?"}
        
        HF["HuggingFace<br/>snapshot_download_hf()"]
        MS["ModelScope<br/>snapshot_download_ms()"]
        
        Cache["Save to cache"]
        Return["Return model path"]
    end
    
    Request --> Check
    Check --> Exists
    Exists -->|No| Network
    Exists -->|Yes| Return
    
    Network --> Source
    Source -->|Reachable| HF
    Source -->|Timeout| MS
    
    HF --> Cache
    MS --> Cache
    Cache --> Return
```

### FunASR Model Downloads

FunASR uses ModelScope exclusively via `snapshot_download()`:

| Model Component | Repository ID | Local Directory |
|----------------|---------------|-----------------|
| Chinese ASR | `iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch` | `tools/asr/models/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch` |
| Chinese VAD | `iic/speech_fsmn_vad_zh-cn-16k-common-pytorch` | `tools/asr/models/speech_fsmn_vad_zh-cn-16k-common-pytorch` |
| Chinese Punctuation | `iic/punc_ct-transformer_zh-cn-common-vocab272727-pytorch` | `tools/asr/models/punc_ct-transformer_zh-cn-common-vocab272727-pytorch` |
| Cantonese ASR | `iic/speech_UniASR_asr_2pass-cantonese-CHS-16k-common-vocab1468-tensorflow1-online` | `tools/asr/models/speech_UniASR_asr_2pass-cantonese-CHS-16k-common-vocab1468-tensorflow1-online` |

**Sources:** [tools/asr/funasr_asr.py:29-46]()

### Faster Whisper Model Downloads

Faster Whisper supports both HuggingFace and ModelScope:

**HuggingFace Repositories:**
- Standard: `Systran/faster-whisper-{model_size}`
- Distilled: `Systran/faster-distil-whisper-{variant}` or `distil-whisper/distil-large-v3.5-ct2`
- Turbo: `mobiuslabsgmbh/faster-whisper-large-v3-turbo`

**ModelScope Repository:**
- All models: `XXXXRT/faster-whisper` with subdirectories

**Sources:** [tools/asr/fasterwhisper_asr.py:50-100]()

## Error Handling and Edge Cases

### FunASR Error Handling

FunASR wraps transcription in try-except blocks:

```python
try:
    text = model.generate(input=file_path)[0]["text"]
except Exception:
    print(traceback.format_exc())
    # Continue to next file
```

**Sources:** [tools/asr/funasr_asr.py:83-89]()

### Faster Whisper Error Handling

Faster Whisper includes additional safeguards:

1. **Empty Text Handling**: If FunASR fallback returns empty string, falls back to Whisper segments
2. **Transcription Errors**: Wrapped in try-except, prints error and continues
3. **Model Download Failures**: Checks network connectivity before attempting download

**Sources:** [tools/asr/fasterwhisper_asr.py:117-139]()

## Performance Considerations

### Device Selection

Both systems automatically select GPU if available:

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```

**Sources:** [tools/asr/fasterwhisper_asr.py:108]()

### Precision Options

| Precision | Memory Usage | Speed | Accuracy | Supported By |
|-----------|--------------|-------|----------|--------------|
| `float32` | Highest | Slowest | Best | Both |
| `float16` | Medium | Medium | Good | Faster Whisper |
| `int8` | Lowest | Fastest | Acceptable | Faster Whisper |

**Sources:** [tools/asr/config.py:15-23]()

### Model Caching

FunASR implements model caching via the `funasr_models` dictionary to avoid reloading:

```python
if language in funasr_models:
    return funasr_models[language]
else:
    model = AutoModel(...)
    funasr_models[language] = model
    return model
```

**Sources:** [tools/asr/funasr_asr.py:56-70]()

## Integration Points

The ASR system integrates with other GPT-SoVITS components:

```mermaid
graph TB
    subgraph "Data Preparation Pipeline"
        RawAudio["Raw Audio Files"]
        ASR["ASR System<br/>5.2"]
        ListFile[".list Transcription File"]
        
        SubfixUI["Audio Annotation Tool<br/>subfix_webui.py<br/>5.4"]
        
        GetText["Feature Extraction<br/>1-get-text.py<br/>5.3"]
        
        TrainingData["Training Dataset"]
    end
    
    RawAudio --> ASR
    ASR --> ListFile
    ListFile --> SubfixUI
    SubfixUI --> ListFile
    ListFile --> GetText
    GetText --> TrainingData
    
    style ASR fill:#f9f9f9
```

**Sources:** [webui.py:780-846]()

---

# Page: Feature Extraction Scripts

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)

</details>



Feature extraction is the second phase of the data preparation pipeline, responsible for converting raw audio and text data into neural network-compatible representations. This process extracts three types of features: text phoneme sequences with BERT embeddings, CNHubert SSL features from audio, and semantic tokens for training the GPT-SoVITS models.

For information about audio preprocessing and data labeling, see [Audio Management Tools](#5.4). For the complete training dataset preparation workflow, see [Dataset Preparation](#6.1).

## Overview

The feature extraction pipeline consists of three sequential scripts that transform raw training data into model-ready features:

```mermaid
flowchart TD
    subgraph "Input Data"
        TextFile["inp_text<br/>(name|speaker|lang|text)"]
        AudioFiles["Audio Files<br/>(.wav format)"]
    end
    
    subgraph "Step 1: Text Processing"
        GetText["1-get-text.py<br/>Text → Phonemes + BERT"]
        CleanText["clean_text()"]
        BERTModel["AutoModelForMaskedLM<br/>(Chinese BERT)"]
    end
    
    subgraph "Step 2: Audio Feature Extraction" 
        GetHubert["2-get-hubert-wav32k.py<br/>Audio → CNHubert Features"]
        CNHubertModel["cnhubert.get_model()"]
        AudioResample["librosa.resample<br/>(32k → 16k)"]
    end
    
    subgraph "Step 3: Semantic Token Extraction"
        GetSemantic["3-get-semantic.py<br/>CNHubert → Semantic Tokens"]
        SynthesizerModel["SynthesizerTrn<br/>(Pretrained S2G)"]
    end
    
    subgraph "Output Features"
        PhonemeFiles["2-name2text-{part}.txt<br/>(Phoneme sequences)"]
        BERTFiles["3-bert/{name}.pt<br/>(BERT embeddings)"]
        HubertFiles["4-cnhubert/{name}.pt<br/>(SSL features)"]
        AudioOut["5-wav32k/{name}<br/>(32kHz audio)"]
        SemanticFiles["6-name2semantic-{part}.tsv<br/>(Semantic tokens)"]
    end
    
    TextFile --> GetText
    AudioFiles --> GetHubert
    
    GetText --> CleanText
    GetText --> BERTModel
    GetHubert --> CNHubertModel
    GetHubert --> AudioResample
    GetSemantic --> SynthesizerModel
    
    GetText --> PhonemeFiles
    GetText --> BERTFiles
    GetHubert --> HubertFiles
    GetHubert --> AudioOut
    GetSemantic --> SemanticFiles
    
    HubertFiles --> GetSemantic
```

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:1-144](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-135](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-119]()

## Step 1: Text Feature Extraction

### Text Processing Pipeline

The `1-get-text.py` script processes text annotations to extract phoneme sequences and BERT features. It supports multiple languages through the `clean_text` function and generates Chinese BERT embeddings for enhanced text understanding.

```mermaid
flowchart LR
    subgraph "Text Processing Flow"
        InputText["Raw Text Input"]
        CleanTextFunc["clean_text(text, language, version)"]
        Phonemes["Phoneme Sequence"]
        Word2Ph["word2ph Mapping"]
        NormText["Normalized Text"]
    end
    
    subgraph "BERT Feature Extraction"
        ChineseCheck{"language == 'zh'?"}
        Tokenizer["AutoTokenizer.from_pretrained()"]
        BERTModelInfer["AutoModelForMaskedLM(**inputs)"]
        PhoneLevel["Phone-level Features"]
    end
    
    subgraph "Output Files"
        TextOutput["2-name2text-{part}.txt"]
        BERTOutput["3-bert/{name}.pt"]
    end
    
    InputText --> CleanTextFunc
    CleanTextFunc --> Phonemes
    CleanTextFunc --> Word2Ph
    CleanTextFunc --> NormText
    
    NormText --> ChineseCheck
    ChineseCheck -->|Yes| Tokenizer
    Tokenizer --> BERTModelInfer
    BERTModelInfer --> PhoneLevel
    
    Phonemes --> TextOutput
    Word2Ph --> TextOutput
    NormText --> TextOutput
    PhoneLevel --> BERTOutput
```

### Key Components

| Component | Function | Implementation |
|-----------|----------|----------------|
| `clean_text()` | Text normalization and G2P conversion | [GPT_SoVITS/prepare_datasets/1-get-text.py:92]() |
| `get_bert_feature()` | BERT feature extraction for Chinese | [GPT_SoVITS/prepare_datasets/1-get-text.py:68-84]() |
| `AutoTokenizer` | Text tokenization | [GPT_SoVITS/prepare_datasets/1-get-text.py:61]() |
| `AutoModelForMaskedLM` | BERT model inference | [GPT_SoVITS/prepare_datasets/1-get-text.py:62]() |

The script processes input files with format `wav_name|spk_name|language|text` and supports language codes: `zh`, `ja`, `en`, `ko`, `yue` through the `language_v1_to_language_v2` mapping.

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:110-126](), [GPT_SoVITS/prepare_datasets/1-get-text.py:68-84](), [GPT_SoVITS/prepare_datasets/1-get-text.py:86-104]()

## Step 2: CNHubert Audio Feature Extraction

### Audio Processing Pipeline

The `2-get-hubert-wav32k.py` script extracts CNHubert SSL (Self-Supervised Learning) features from audio files. It processes audio at multiple sample rates and applies normalization for optimal feature extraction.

```mermaid
flowchart TD
    subgraph "Audio Processing"
        LoadAudio["load_audio(wav_path, 32000)"]
        VolumeCheck["tmp_max = np.abs(tmp_audio).max()"]
        FilterCheck{"tmp_max > 2.2?"}
        Normalize["Audio Normalization<br/>maxx=0.95, alpha=0.5"]
        Resample["librosa.resample<br/>(32k → 16k)"]
    end
    
    subgraph "CNHubert Feature Extraction"
        TensorConvert["torch.from_numpy(tmp_audio)"]
        HubertModel["cnhubert.get_model()"]
        SSLExtract["model.model(tensor_wav16)['last_hidden_state']"]
        FeatureTranspose[".transpose(1, 2).cpu()"]
    end
    
    subgraph "Quality Control"
        NaNCheck{"np.isnan(ssl).sum() != 0?"}
        RetryFloat["Retry with is_half=False"]
    end
    
    subgraph "Output Generation"
        SaveWav["wavfile.write(32kHz audio)"]
        SaveSSL["my_save(ssl_features.pt)"]
    end
    
    LoadAudio --> VolumeCheck
    VolumeCheck --> FilterCheck
    FilterCheck -->|Yes| Normalize
    FilterCheck -->|No| Normalize
    Normalize --> Resample
    
    Resample --> TensorConvert
    TensorConvert --> HubertModel
    HubertModel --> SSLExtract
    SSLExtract --> FeatureTranspose
    
    FeatureTranspose --> NaNCheck
    NaNCheck -->|Yes| RetryFloat
    NaNCheck -->|No| SaveWav
    SaveWav --> SaveSSL
```

### Audio Processing Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `maxx` | 0.95 | Maximum normalization threshold |
| `alpha` | 0.5 | Normalization blending factor |
| Input Sample Rate | 32kHz | Standard audio processing rate |
| CNHubert Sample Rate | 16kHz | Model input requirement |
| Feature Shape | `[1, 768, T]` | SSL feature dimensions |

The script includes robust error handling for NaN values in SSL features through precision fallback from half to full precision.

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:78-106](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:60-61](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:127-134]()

## Step 3: Semantic Token Extraction

### Semantic Encoding Process

The `3-get-semantic.py` script uses a pretrained SoVITS model to extract semantic tokens from CNHubert features. This step creates discrete representations that the GPT model will learn to predict.

```mermaid
flowchart LR
    subgraph "Model Loading"
        CheckPretrained["Check pretrained_s2G exists"]
        VersionDetect["Auto-detect version<br/>by file size"]
        LoadSynthesizer["SynthesizerTrn.load_state_dict()"]
    end
    
    subgraph "Semantic Extraction"
        LoadHubert["torch.load(hubert_path)"]
        ExtractLatent["vq_model.extract_latent(ssl_content)"]
        TokenSequence["codes[0, 0, :].tolist()"]
        JoinTokens["' '.join([str(i) for i in codes])"]
    end
    
    subgraph "Output"
        SemanticTSV["6-name2semantic-{part}.tsv<br/>{name}\\t{semantic_tokens}"]
    end
    
    CheckPretrained --> VersionDetect
    VersionDetect --> LoadSynthesizer
    LoadSynthesizer --> LoadHubert
    LoadHubert --> ExtractLatent
    ExtractLatent --> TokenSequence
    TokenSequence --> JoinTokens
    JoinTokens --> SemanticTSV
```

### Version Detection Logic

The script automatically detects the SoVITS model version based on file size:

| Version | File Size Range | Model Type |
|---------|----------------|------------|
| v1 | < 82MB or 82MB-101MB | `SynthesizerTrn` |
| v2 | 101MB-700MB | `SynthesizerTrn` |
| v3 | > 700MB | `SynthesizerTrnV3` |

### Semantic Token Format

The extracted semantic tokens are integers representing discrete latent codes from the VQ-VAE component of the SoVITS model. These tokens form the target sequence for GPT training.

Sources: [GPT_SoVITS/prepare_datasets/3-get-semantic.py:18-28](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:89-100](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:40-43]()

## Parallel Processing and Environment Configuration

All three feature extraction scripts support parallel processing through environment variables:

| Variable | Purpose | Usage |
|----------|---------|-------|
| `i_part` | Current partition index | Distributed processing |
| `all_parts` | Total number of partitions | Load balancing |
| `_CUDA_VISIBLE_DEVICES` | GPU device selection | Hardware optimization |
| `is_half` | Mixed precision training | Memory optimization |

The scripts process subsets of the input data using: `lines[int(i_part)::int(all_parts)]` for distributed workload splitting.

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:127](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:111](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:106]()

## Output File Structure

The feature extraction process creates a structured dataset directory:

```
{opt_dir}/
├── 2-name2text-{part}.txt     # Phoneme sequences
├── 3-bert/{name}.pt            # BERT embeddings (Chinese only)
├── 4-cnhubert/{name}.pt        # CNHubert SSL features  
├── 5-wav32k/{name}             # 32kHz normalized audio
└── 6-name2semantic-{part}.tsv  # Semantic token sequences
```

These files serve as training inputs for the GPT and SoVITS models in subsequent training phases.

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:46](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:54-58](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:58]()

---

# Page: Audio Annotation Tools

# Audio Annotation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/my_utils.py](tools/my_utils.py)
- [tools/slice_audio.py](tools/slice_audio.py)
- [tools/slicer2.py](tools/slicer2.py)
- [tools/subfix_webui.py](tools/subfix_webui.py)
- [tools/uvr5/webui.py](tools/uvr5/webui.py)

</details>



This document describes the audio annotation system used for proofreading and managing training data. The annotation interface provides tools for reviewing ASR transcriptions, splitting and merging audio segments, and organizing datasets before feature extraction.

For audio preprocessing operations (vocal separation, silence-based slicing, denoising), see [Audio Preprocessing Tools](#5.1). For automatic speech recognition, see [Automatic Speech Recognition](#5.2). For the subsequent feature extraction process, see [Feature Extraction Scripts](#5.3).

## Purpose and Scope

The audio annotation tools enable manual quality control of automatically transcribed data. After ASR generates initial transcriptions, this interface allows users to:

- Proofread and correct transcription errors
- Delete low-quality audio segments
- Split long audio clips at specified timestamps
- Merge short segments with configurable silence intervals
- Navigate through large datasets efficiently
- Maintain synchronization between audio files and text annotations

The primary tool is `subfix_webui.py`, which provides a Gradio-based web interface for these operations.

## System Architecture

```mermaid
graph TB
    subgraph "Data Preparation Pipeline"
        ASR["ASR Output<br/>FunASR / Faster Whisper<br/>See #5.2"]
        Annotation["Audio Annotation<br/>tools/subfix_webui.py<br/>THIS PAGE"]
        FeatureExtraction["Feature Extraction<br/>1-get-text.py<br/>2-get-hubert.py<br/>3-get-semantic.py<br/>See #5.3"]
    end
    
    subgraph "Input Formats"
        JSONFile["JSON Format<br/>Line-delimited JSON<br/>Custom key names"]
        ListFile["List Format<br/>wav_path|speaker|lang|text<br/>Standard format"]
    end
    
    subgraph "Annotation Operations"
        TextEdit["Text Proofreading<br/>b_submit_change()<br/>Manual corrections"]
        AudioDelete["Audio Deletion<br/>b_delete_audio()<br/>Quality filtering"]
        AudioSplit["Audio Splitting<br/>b_audio_split()<br/>Timestamp-based"]
        AudioMerge["Audio Merging<br/>b_merge_audio()<br/>Configurable intervals"]
    end
    
    subgraph "Navigation System"
        BatchLoad["Batch Loading<br/>reload_data()<br/>Configurable batch size"]
        IndexNav["Index Navigation<br/>b_next_index()<br/>b_previous_index()"]
    end
    
    subgraph "Output Data"
        UpdatedJSON["Updated JSON File<br/>b_save_json()<br/>Corrected annotations"]
        UpdatedList["Updated List File<br/>b_save_list()<br/>Pipeline-ready format"]
    end
    
    ASR --> JSONFile
    ASR --> ListFile
    
    JSONFile --> Annotation
    ListFile --> Annotation
    
    Annotation --> TextEdit
    Annotation --> AudioDelete
    Annotation --> AudioSplit
    Annotation --> AudioMerge
    
    TextEdit --> BatchLoad
    AudioDelete --> BatchLoad
    AudioSplit --> BatchLoad
    AudioMerge --> BatchLoad
    
    BatchLoad --> IndexNav
    IndexNav --> BatchLoad
    
    Annotation --> UpdatedJSON
    Annotation --> UpdatedList
    
    UpdatedJSON --> FeatureExtraction
    UpdatedList --> FeatureExtraction
```

**Sources:** [tools/subfix_webui.py:1-426]()

## Data Format Support

The annotation tool supports two file formats for loading and saving training data.

### JSON Format

Line-delimited JSON format where each line represents one audio-text pair:

```json
{"text": "transcription text", "wav_path": "/path/to/audio.wav"}
{"text": "another transcription", "wav_path": "/path/to/audio2.wav"}
```

Key names are configurable via command-line arguments:
- `--json_key_text`: Key name for text field (default: `"text"`)
- `--json_key_path`: Key name for audio path field (default: `"wav_path"`)

**Sources:** [tools/subfix_webui.py:238-243](), [tools/subfix_webui.py:303-304]()

### List Format

Pipe-delimited format used throughout the GPT-SoVITS pipeline:

```
/path/to/audio.wav|speaker_name|language|transcription text
/path/to/audio2.wav|speaker_name|language|another transcription
```

Fields are parsed in order:
1. `wav_path`: Absolute or relative path to audio file
2. `speaker_name`: Speaker identifier
3. `language`: Language code (e.g., `zh`, `en`, `ja`)
4. `text`: Transcription text

**Sources:** [tools/subfix_webui.py:246-260](), [tools/subfix_webui.py:228-236]()

### Format Selection

```mermaid
graph LR
    Args["Command Line Arguments<br/>--load_json<br/>--load_list"]
    SetGlobal["set_global()<br/>Determine format"]
    LoadJSON["b_load_json()<br/>Parse JSON lines"]
    LoadList["b_load_list()<br/>Parse pipe-delimited"]
    SaveJSON["b_save_json()<br/>Write JSON lines"]
    SaveList["b_save_list()<br/>Write pipe-delimited"]
    
    Args --> SetGlobal
    SetGlobal -->|"load_json != 'None'"| LoadJSON
    SetGlobal -->|"load_list != 'None'"| LoadList
    
    LoadJSON --> SaveJSON
    LoadList --> SaveList
```

**Sources:** [tools/subfix_webui.py:276-294](), [tools/subfix_webui.py:262-274]()

## User Interface Components

The Gradio interface displays audio-text pairs in configurable batches with controls for editing and management.

### Interface Layout

| Component Type | Purpose | Implementation |
|---|---|---|
| Text Fields | Display and edit transcriptions | `gr.Textbox` in `g_text_list` |
| Audio Players | Play reference audio | `gr.Audio` in `g_audio_list` |
| Checkboxes | Select items for batch operations | `gr.Checkbox` in `g_checkbox_list` |
| Index Slider | Navigate to specific batch position | `index_slider` |
| Batch Size Slider | Configure items per page | `batchsize_slider` |
| Split Point Slider | Specify audio split timestamp | `splitpoint_slider` |
| Interval Slider | Configure merge silence duration | `interval_slider` |

**Sources:** [tools/subfix_webui.py:326-351]()

### Control Buttons

```mermaid
graph TB
    subgraph "Navigation Controls"
        ChangeIdx["Change Index<br/>b_change_index()"]
        PrevIdx["Previous Index<br/>b_previous_index()"]
        NextIdx["Next Index<br/>b_next_index()"]
    end
    
    subgraph "Data Modification"
        SubmitText["Submit Text<br/>b_submit_change()"]
        DeleteAudio["Delete Audio<br/>b_delete_audio()"]
        SplitAudio["Split Audio<br/>b_audio_split()"]
        MergeAudio["Merge Audio<br/>b_merge_audio()"]
    end
    
    subgraph "Selection Tools"
        InvertSel["Invert Selection<br/>b_invert_selection()"]
        SaveFile["Save File<br/>b_save_file()"]
    end
    
    ChangeIdx --> Display["Update Display<br/>reload_data()"]
    PrevIdx --> Display
    NextIdx --> Display
    
    SubmitText --> SaveFile
    DeleteAudio --> SaveFile
    SplitAudio --> SaveFile
    MergeAudio --> SaveFile
    
    SaveFile --> Disk["Write to Disk<br/>g_load_file"]
```

**Sources:** [tools/subfix_webui.py:318-324](), [tools/subfix_webui.py:353-408]()

## Core Operations

### Text Annotation and Proofreading

The primary workflow for correcting ASR transcription errors.

```mermaid
graph LR
    Load["Load Batch<br/>reload_data()<br/>g_index to g_index+g_batch"]
    Display["Display in UI<br/>g_text_list textboxes"]
    UserEdit["User Edits<br/>Manual corrections"]
    Submit["Submit Button<br/>b_submit_change()"]
    Compare["Compare Text<br/>new vs. g_data_json"]
    Update["Update g_data_json<br/>Strip + add space"]
    Save["Auto-save<br/>b_save_file()"]
    
    Load --> Display
    Display --> UserEdit
    UserEdit --> Submit
    Submit --> Compare
    Compare -->|"Changed"| Update
    Compare -->|"Unchanged"| Display
    Update --> Save
    Save --> Display
```

The `b_submit_change()` function processes all text fields in the current batch:

```python
def b_submit_change(*text_list):
    for i, new_text in enumerate(text_list):
        if g_index + i <= g_max_json_index:
            new_text = new_text.strip() + " "
            if g_data_json[g_index + i][g_json_key_text] != new_text:
                g_data_json[g_index + i][g_json_key_text] = new_text
```

**Important:** The interface does not auto-save changes. Users must click "Submit Text" before navigating away or the changes will be lost.

**Sources:** [tools/subfix_webui.py:96-107](), [tools/subfix_webui.py:362-368]()

### Audio Deletion

Remove low-quality or incorrect audio segments from the dataset.

**Process:**
1. User selects audio items using checkboxes
2. Click "Delete Audio" button
3. Selected items are removed from `g_data_json` in reverse order
4. Index is adjusted if necessary to stay in valid range
5. Changes are saved automatically

```mermaid
graph TD
    Select["User Selects<br/>Checkbox = True"]
    Click["Delete Audio Button<br/>b_delete_audio()"]
    Iterate["Iterate Reverse<br/>reversed(enumerate())"]
    PopItem["g_data_json.pop()<br/>Remove from memory"]
    UpdateMax["Update g_max_json_index<br/>len(g_data_json) - 1"]
    AdjustIdx["Adjust g_index<br/>if > max_index"]
    AutoSave["Auto-save<br/>b_save_file()"]
    UpdateUI["Update UI<br/>b_change_index()"]
    
    Select --> Click
    Click --> Iterate
    Iterate --> PopItem
    PopItem --> UpdateMax
    UpdateMax --> AdjustIdx
    AdjustIdx --> AutoSave
    AutoSave --> UpdateUI
```

**Note:** Deletion only removes the entry from the annotation file. The physical audio file on disk is not deleted.

**Sources:** [tools/subfix_webui.py:110-131](), [tools/subfix_webui.py:388-392]()

### Audio Splitting

Split a single audio file at a specified timestamp into two separate segments.

**Operation:**
1. Select exactly one audio item (checkbox)
2. Set split point in seconds using "Audio Split Point(s)" slider
3. Click "Split Audio" button

```mermaid
graph TB
    SelectOne["User Selects<br/>Exactly 1 checkbox"]
    SetTime["Set Split Point<br/>splitpoint_slider (seconds)"]
    Click["Split Audio Button<br/>b_audio_split()"]
    LoadAudio["Load Audio<br/>librosa.load()"]
    CalcFrame["Calculate Frame<br/>break_frame = time * sr"]
    Validate["Validate Range<br/>1 <= frame < max"]
    SplitData["Split Waveform<br/>data[0:break_frame]<br/>data[break_frame:]"]
    WriteFirst["Overwrite Original<br/>soundfile.write(path)"]
    WriteSecond["Create New File<br/>get_next_path()<br/>soundfile.write()"]
    InsertEntry["Insert Entry<br/>g_data_json.insert(index+1)"]
    SaveFile["Auto-save<br/>b_save_file()"]
    
    SelectOne --> SetTime
    SetTime --> Click
    Click --> LoadAudio
    LoadAudio --> CalcFrame
    CalcFrame --> Validate
    Validate -->|"Valid"| SplitData
    Validate -->|"Invalid"| End["No operation"]
    SplitData --> WriteFirst
    SplitData --> WriteSecond
    WriteFirst --> InsertEntry
    WriteSecond --> InsertEntry
    InsertEntry --> SaveFile
```

**File Naming:** New files are named with incrementing suffixes:
- Original: `audio.wav`
- First split: `audio.wav` (overwritten)
- Second split: `audio_00.wav`, `audio_01.wav`, etc.

If `audio_00.wav` through `audio_99.wav` all exist, a UUID is used instead.

**Sources:** [tools/subfix_webui.py:149-175](), [tools/subfix_webui.py:139-146](), [tools/subfix_webui.py:400-404]()

### Audio Merging

Combine multiple selected audio segments into a single file with configurable silence intervals.

**Process:**
1. Select two or more audio items (checkboxes)
2. Set silence interval in seconds using "Interval" slider
3. Click "Merge Audio" button

```mermaid
graph TB
    SelectMulti["User Selects<br/>2+ checkboxes"]
    SetInterval["Set Interval<br/>interval_slider (seconds)"]
    Click["Merge Audio Button<br/>b_merge_audio()"]
    CollectData["Collect Paths & Text<br/>audios_path[]<br/>audios_text[]"]
    DeleteExtra["Delete Extra Entries<br/>Pop from g_data_json"]
    ConcatText["Concatenate Text<br/>''.join(audios_text)"]
    LoadFirst["Load First Audio<br/>librosa.load()"]
    LoopRest["Loop Remaining<br/>Same sample rate"]
    AddSilence["Add Silence<br/>np.zeros(sr * interval)"]
    AddAudio["Add Audio Data<br/>audio_list.append()"]
    ConcatAudio["Concatenate Audio<br/>np.concatenate()"]
    WriteBase["Write to Base Path<br/>soundfile.write()"]
    SaveFile["Auto-save<br/>b_save_file()"]
    
    SelectMulti --> SetInterval
    SetInterval --> Click
    Click --> CollectData
    CollectData --> DeleteExtra
    DeleteExtra --> ConcatText
    ConcatText --> LoadFirst
    LoadFirst --> LoopRest
    LoopRest --> AddSilence
    AddSilence --> AddAudio
    LoopRest --> AddAudio
    AddAudio --> ConcatAudio
    ConcatAudio --> WriteBase
    WriteBase --> SaveFile
```

**Merge Behavior:**
- Text from all segments is concatenated without delimiters
- Audio segments are joined with silence intervals between them
- The first selected audio file is overwritten with the merged result
- All other selected entries are removed from the dataset
- The merged entry retains the first selected item's position

**Sources:** [tools/subfix_webui.py:178-219](), [tools/subfix_webui.py:394-398]()

### Navigation and Batch Management

The interface displays data in batches for efficient processing of large datasets.

**Global State Variables:**
- `g_index`: Current starting index in the dataset
- `g_batch`: Number of items to display per page (configurable, default: 10)
- `g_max_json_index`: Maximum valid index (length - 1)
- `g_data_json`: Complete dataset in memory

**Navigation Functions:**

| Function | Behavior | Auto-save |
|---|---|---|
| `b_change_index()` | Jump to specific index | No |
| `b_next_index()` | Advance by batch size | Yes |
| `b_previous_index()` | Go back by batch size | Yes |
| `reload_data()` | Load batch for display | No |

```mermaid
graph LR
    Previous["Previous Index<br/>index - batch"]
    Current["Current Index<br/>g_index"]
    Next["Next Index<br/>index + batch"]
    
    Previous -->|"b_previous_index()"| SaveAndLoad1["b_save_file()<br/>+<br/>reload_data()"]
    Current -->|"b_change_index()"| LoadOnly["reload_data()"]
    Next -->|"b_next_index()"| SaveAndLoad2["b_save_file()<br/>+<br/>reload_data()"]
    
    SaveAndLoad1 --> Update1["Update UI<br/>g_text_list<br/>g_audio_list"]
    LoadOnly --> Update2["Update UI<br/>g_text_list<br/>g_audio_list"]
    SaveAndLoad2 --> Update3["Update UI<br/>g_text_list<br/>g_audio_list"]
```

**Boundary Handling:**
- Previous at index 0 → stay at 0
- Next beyond max → stay at current position
- Changes that reduce dataset size adjust `g_index` if needed

**Sources:** [tools/subfix_webui.py:38-93](), [tools/subfix_webui.py:370-386]()

## Implementation Details

### Startup and Configuration

The annotation tool is launched with command-line arguments:

```bash
python tools/subfix_webui.py \
    --load_list path/to/inp_text.list \
    --json_key_text text \
    --json_key_path wav_path \
    --g_batch 10 \
    --webui_port_subfix 9871 \
    --is_share False
```

**Arguments:**

| Argument | Purpose | Default |
|---|---|---|
| `--load_json` | Path to JSON file | `"None"` |
| `--load_list` | Path to list file | `"None"` |
| `--json_key_text` | JSON key for text | `"text"` |
| `--json_key_path` | JSON key for path | `"wav_path"` |
| `--g_batch` | Items per batch | `10` |
| `--webui_port_subfix` | Web server port | `9871` |
| `--is_share` | Gradio share mode | `"False"` |

**Sources:** [tools/subfix_webui.py:297-309]()

### Audio Processing Dependencies

The tool relies on several libraries for audio manipulation:

```mermaid
graph TB
    LibrosaLoad["librosa.load()<br/>Audio loading<br/>Resampling"]
    SoundfileWrite["soundfile.write()<br/>WAV file writing<br/>Preserves format"]
    NumpyOps["numpy operations<br/>Concatenation<br/>Silence generation"]
    
    Split["Audio Splitting<br/>b_audio_split()"]
    Merge["Audio Merging<br/>b_merge_audio()"]
    
    LibrosaLoad --> Split
    LibrosaLoad --> Merge
    SoundfileWrite --> Split
    SoundfileWrite --> Merge
    NumpyOps --> Merge
```

**Key Operations:**
- `librosa.load(path, sr=None, mono=True)`: Load audio with automatic resampling
- `np.zeros(int(sample_rate * seconds))`: Generate silence
- `np.concatenate(audio_list)`: Join audio segments
- `soundfile.write(path, data, sample_rate)`: Write audio file

**Sources:** [tools/subfix_webui.py:159-168](), [tools/subfix_webui.py:199-212]()

### Selection Inversion

The interface includes a convenience function for inverting checkbox selections:

```python
def b_invert_selection(*checkbox_list):
    new_list = [not item if item is True else True for item in checkbox_list]
    return new_list
```

This allows users to:
1. Select a few items to keep
2. Invert selection
3. Delete everything else

**Sources:** [tools/subfix_webui.py:134-136](), [tools/subfix_webui.py:406]()

## Integration with Training Pipeline

The annotation tool fits between ASR transcription and feature extraction in the data preparation workflow.

```mermaid
graph TB
    subgraph "Stage 0: Audio Preprocessing"
        UVR5["UVR5 Vocal Separation"]
        Slicer["Audio Slicer<br/>Silence detection"]
        ASR["ASR Transcription<br/>FunASR / Faster Whisper"]
    end
    
    subgraph "Annotation Stage"
        InitialFile["Initial Annotation File<br/>JSON or List format"]
        Subfix["Subfix WebUI<br/>tools/subfix_webui.py"]
        ReviewedFile["Reviewed Annotation File<br/>Corrected & organized"]
    end
    
    subgraph "Stage 1: Feature Extraction"
        GetText["1-get-text.py<br/>BERT features"]
        GetHubert["2-get-hubert-wav32k.py<br/>SSL features"]
        GetSemantic["3-get-semantic.py<br/>Semantic tokens"]
    end
    
    UVR5 --> Slicer
    Slicer --> ASR
    ASR --> InitialFile
    
    InitialFile --> Subfix
    Subfix -->|"Proofread"| ReviewedFile
    Subfix -->|"Split long clips"| ReviewedFile
    Subfix -->|"Merge short clips"| ReviewedFile
    Subfix -->|"Delete bad quality"| ReviewedFile
    
    ReviewedFile --> GetText
    ReviewedFile --> GetHubert
    GetText --> GetSemantic
    GetHubert --> GetSemantic
```

**Typical Workflow:**

1. **Preprocessing**: UVR5 removes background music, slicer segments audio
2. **ASR**: Automatic transcription generates initial annotations
3. **Annotation** (this stage): Manual review and correction
   - Fix transcription errors
   - Split clips that are too long (>30s recommended)
   - Merge clips that are too short (<2s recommended)
   - Remove poor quality audio
4. **Feature Extraction**: Process reviewed data for training

**Quality Guidelines:**
- Audio clips should be 2-30 seconds for optimal training
- Transcriptions must exactly match audio (character-level accuracy)
- Remove clips with background noise, crosstalk, or unclear speech
- Ensure consistent speaker identity across merged segments

**Sources:** [tools/subfix_webui.py:1-426]()

## Common Usage Patterns

### Correcting ASR Errors

```
1. Load batch containing errors
2. Edit text in textboxes
3. Click "Submit Text" (crucial - changes not saved otherwise)
4. Navigate to next batch
```

### Removing Bad Quality Audio

```
1. Play audio clips to identify quality issues
2. Check checkboxes for clips to remove
3. Click "Delete Audio"
4. Deleted entries are auto-saved
```

### Splitting Long Segments

```
1. Select one long audio clip (>30s)
2. Play audio to identify natural break point
3. Set "Audio Split Point(s)" slider to timestamp
4. Click "Split Audio"
5. Two entries created: original + _00.wav
```

### Merging Short Segments

```
1. Select multiple consecutive short clips (<2s each)
2. Set "Interval" slider for silence between clips (0-2s)
3. Click "Merge Audio"
4. First clip overwritten with merged result
5. Other clips deleted from dataset
```

**Sources:** [tools/subfix_webui.py:1-426]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)
- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



This page provides an overview of the complete model training workflow for GPT-SoVITS. For detailed information about data preparation stages including audio preprocessing and feature extraction, see [Data Preparation](#5). For specifics on dataset structure and file formats, see [Dataset Format and Structure](#6.1). For detailed configuration of GPT training, see [GPT Model Training](#6.2). For SoVITS training specifics, see [SoVITS Model Training](#6.3).

The GPT-SoVITS training system consists of two independent models trained sequentially: a GPT-based Text2Semantic model and a SoVITS acoustic model. Both require preprocessed datasets with extracted features (BERT embeddings, CNHubert features, and semantic tokens).

## Training Architecture Overview

The training workflow orchestrates data preparation, feature extraction, and model training through the main WebUI. The system is designed to work across different model versions (v1, v2, v3, v4, v2Pro, v2ProPlus), each with specific architectural differences and training requirements.

```mermaid
graph TB
    subgraph "WebUI Training Control"
        open1abc["open1abc()<br/>webui.py:1046-1162<br/>One-click preprocessing"]
        open1a["open1a()<br/>webui.py:780-846<br/>Text feature extraction"]
        open1b["open1b()<br/>webui.py:870-937<br/>Audio feature extraction"]
        open1c["open1c()<br/>webui.py:960-1023<br/>Semantic token extraction"]
        open1Bb["open1Bb()<br/>webui.py:590-663<br/>GPT training launcher"]
        open1Ba["open1Ba()<br/>webui.py:489-571<br/>SoVITS training launcher"]
    end
    
    subgraph "Data Preparation Scripts"
        get_text["1-get-text.py<br/>BERT + phoneme extraction<br/>Writes: 2-name2text.txt, 3-bert/*.pt"]
        get_hubert["2-get-hubert-wav32k.py<br/>CNHubert SSL features<br/>Writes: 4-cnhubert/*.pt, 5-wav32k/*.wav"]
        get_sv["2-get-sv.py<br/>Speaker verification<br/>Writes: 5.1-sv/*.pt"]
        get_semantic["3-get-semantic.py<br/>VQ quantization<br/>Writes: 6-name2semantic.tsv"]
    end
    
    subgraph "Training Scripts"
        s1_train["s1_train.py<br/>Text2SemanticLightningModule<br/>PyTorch Lightning + DDP"]
        s2_train["s2_train.py<br/>SynthesizerTrn<br/>v1/v2/v2Pro"]
        s2_train_v3["s2_train_v3_lora.py<br/>SynthesizerTrnV3<br/>v3/v4 LoRA"]
    end
    
    subgraph "Configuration Files"
        s1_config["s1longer.yaml / s1longer-v2.yaml<br/>GPT hyperparameters<br/>Paths, batch size, epochs"]
        s2_config["s2.json / s2v2Pro.json<br/>SoVITS hyperparameters<br/>LoRA rank, learning rates"]
    end
    
    subgraph "Outputs"
        gpt_weights["GPT_weights_v*/<br/>exp_name-e{epoch}.ckpt"]
        sovits_weights["SoVITS_weights_v*/<br/>exp_name_e{epoch}_s{step}.pth"]
    end
    
    open1abc --> open1a
    open1abc --> open1b
    open1abc --> open1c
    
    open1a --> get_text
    open1b --> get_hubert
    open1b --> get_sv
    open1c --> get_semantic
    
    get_text --> open1Bb
    get_semantic --> open1Bb
    
    get_hubert --> open1Ba
    get_text --> open1Ba
    
    open1Bb --> s1_train
    open1Ba --> s2_train
    open1Ba --> s2_train_v3
    
    s1_config --> s1_train
    s2_config --> s2_train
    s2_config --> s2_train_v3
    
    s1_train --> gpt_weights
    s2_train --> sovits_weights
    s2_train_v3 --> sovits_weights
```

**Training Workflow Orchestration**

Sources: [webui.py:489-1162](), [GPT_SoVITS/s1_train.py:1-172](), [config.py:1-219]()

The training process is controlled through launcher functions in the WebUI that spawn separate Python processes for each stage. The `open1abc` function provides one-click execution of all three data preparation stages, while `open1Bb` and `open1Ba` launch the GPT and SoVITS training processes respectively.

## Data Preparation Pipeline

Before training can begin, raw audio and text data must be processed through three sequential stages that extract different types of features. Each stage can be parallelized across multiple GPUs using the `i_part` and `all_parts` parameters.

```mermaid
graph LR
    subgraph "Input"
        inp_text["inp_text.list<br/>wav_path|speaker|lang|text"]
        inp_wav["inp_wav_dir/<br/>Raw audio files"]
    end
    
    subgraph "Stage 1A: get_bert_feature()"
        clean_text_fn["clean_text()<br/>text/cleaner.py<br/>Phoneme conversion"]
        tokenizer["AutoTokenizer<br/>chinese-roberta-wwm-ext-large"]
        bert_model["AutoModelForMaskedLM<br/>Hidden states extraction"]
    end
    
    subgraph "Stage 1B: name2go()"
        load_audio_fn["load_audio()<br/>32kHz resample"]
        cnhubert_model["cnhubert.get_model()<br/>SSL feature extractor"]
    end
    
    subgraph "Stage 1C: extract_latent()"
        vq_model["SynthesizerTrn.extract_latent()<br/>Pretrained VQ-VAE"]
    end
    
    subgraph "Output Files"
        name2text["2-name2text.txt<br/>phonemes + word2ph"]
        bert_dir["3-bert/*.pt<br/>1024-dim tensors"]
        hubert_dir["4-cnhubert/*.pt<br/>768-dim tensors"]
        wav32k["5-wav32k/*.wav<br/>Resampled audio"]
        semantic["6-name2semantic.tsv<br/>Discrete codes"]
    end
    
    inp_text --> clean_text_fn
    inp_text --> tokenizer
    clean_text_fn --> bert_model
    tokenizer --> bert_model
    
    inp_wav --> load_audio_fn
    load_audio_fn --> cnhubert_model
    
    hubert_dir --> vq_model
    
    bert_model --> name2text
    bert_model --> bert_dir
    cnhubert_model --> hubert_dir
    cnhubert_model --> wav32k
    vq_model --> semantic
```

**Feature Extraction Stages**

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:1-144](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-135](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-119]()

### Stage 1A: Text and BERT Features

The `process()` function in `1-get-text.py` reads the input list and calls `clean_text()` for each entry to obtain phonemes and word-to-phoneme mappings. For Chinese text, it extracts BERT features using `get_bert_feature()`, which concatenates the last three hidden layers of the BERT model and expands features according to word2ph ratios.

| Output | Description | Dimensions |
|--------|-------------|------------|
| `2-name2text.txt` | Tab-separated: name, phones, word2ph, normalized text | Text file |
| `3-bert/*.pt` | BERT contextual embeddings, one per audio file | [1024, num_phones] |

### Stage 1B: Audio Features

The `name2go()` function in `2-get-hubert-wav32k.py` loads audio at 32kHz, applies normalization, and extracts SSL features using CNHubert. Audio is resampled to 16kHz for CNHubert processing, then the original 32kHz version is saved. For v2Pro variants, an additional `2-get-sv.py` script extracts speaker verification embeddings.

| Output | Description | Dimensions |
|--------|-------------|------------|
| `4-cnhubert/*.pt` | Self-supervised learning features | [768, num_frames] |
| `5-wav32k/*.wav` | Standardized audio | 32kHz WAV |
| `5.1-sv/*.pt` | Speaker verification vectors (v2Pro only) | [20480] |

### Stage 1C: Semantic Tokens

The `name2go()` function in `3-get-semantic.py` loads the pretrained SoVITS model and calls `extract_latent()` on CNHubert features to obtain discrete VQ codes. These codes serve as the target sequence for GPT training.

| Output | Description | Format |
|--------|-------------|--------|
| `6-name2semantic.tsv` | Space-separated token IDs per audio file | TSV: name\tsemantic_codes |

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:68-98](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:78-105](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:89-100]()

## Training Configuration System

Both GPT and SoVITS training use version-specific configuration files that are modified programmatically before training begins. The WebUI functions populate these configs with user-selected parameters and write temporary copies to the `TEMP` directory.

```mermaid
graph TB
    subgraph "Version Detection"
        version_env["os.environ['version']<br/>webui.py:4<br/>Global version: v2Pro"]
        check_pretrained["check_pretrained_is_exist()<br/>webui.py:167-183<br/>Validates model files"]
    end
    
    subgraph "GPT Configuration"
        s1_yaml_v1["s1longer.yaml<br/>For v1 only"]
        s1_yaml_v2["s1longer-v2.yaml<br/>For v2/v3/v4/v2Pro"]
        s1_populate["open1Bb()<br/>Populates config:<br/>batch_size, epochs<br/>train_semantic_path<br/>train_phoneme_path"]
        tmp_s1["TEMP/tmp_s1.yaml<br/>Written for training"]
    end
    
    subgraph "SoVITS Configuration"
        s2_json["s2.json<br/>For v1/v2"]
        s2_json_pro["s2v2Pro.json / s2v2ProPlus.json<br/>For v2Pro variants"]
        s1_populate_s2["open1Ba()<br/>Populates config:<br/>batch_size, epochs<br/>pretrained paths<br/>lora_rank (v3/v4)"]
        tmp_s2["TEMP/tmp_s2.json<br/>Written for training"]
    end
    
    subgraph "Pretrained Weights"
        pretrained_sovits["pretrained_sovits_name<br/>config.py:12-19<br/>Version-specific paths"]
        pretrained_gpt["pretrained_gpt_name<br/>config.py:21-28<br/>Version-specific paths"]
    end
    
    version_env --> check_pretrained
    check_pretrained --> pretrained_sovits
    check_pretrained --> pretrained_gpt
    
    version_env --> s1_populate
    s1_yaml_v1 --> s1_populate
    s1_yaml_v2 --> s1_populate
    s1_populate --> tmp_s1
    
    version_env --> s1_populate_s2
    s2_json --> s1_populate_s2
    s2_json_pro --> s1_populate_s2
    s1_populate_s2 --> tmp_s2
    pretrained_sovits --> s1_populate_s2
```

**Configuration Flow**

Sources: [webui.py:4-189](), [webui.py:590-675](), [webui.py:489-583](), [config.py:12-75]()

### GPT Configuration Parameters

The `open1Bb()` function loads the base YAML configuration and modifies it with user inputs before saving to `TEMP/tmp_s1.yaml`. Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | Auto-calculated from GPU memory | Training batch size, halved if `is_half=False` |
| `epochs` | User-specified | Total training epochs |
| `save_every_n_epoch` | User-specified | Checkpoint frequency |
| `if_dpo` | User toggle | Enable DPO loss for repetition reduction |
| `train_semantic_path` | `{exp_dir}/6-name2semantic.tsv` | Path to semantic tokens |
| `train_phoneme_path` | `{exp_dir}/2-name2text.txt` | Path to phoneme sequences |
| `precision` | "32" if `is_half=False`, else from config | Training precision (16/32/bf16) |

### SoVITS Configuration Parameters

The `open1Ba()` function handles version-specific configuration loading, using `s2.json` for v1/v2 and `s2{version}.json` for v2Pro variants:

| Parameter | Version-Specific Defaults | Description |
|-----------|---------------------------|-------------|
| `batch_size` | v1/v2: mem//2, v3/v4: mem//8 | Smaller batches for v3/v4 due to CFM |
| `epochs` | v1/v2: 8, v3/v4: 2 | Fewer epochs needed for v3/v4 |
| `save_every_epoch` | v1/v2: 4, v3/v4: 1 | More frequent checkpoints for v3/v4 |
| `text_low_lr_rate` | User-specified | Learning rate multiplier for text encoder |
| `lora_rank` | User-specified (v3/v4 only) | LoRA rank for memory-efficient training |
| `pretrained_s2G` | Version-specific path | Generator initialization weights |
| `pretrained_s2D` | Derived from s2G path | Discriminator initialization weights |
| `grad_ckpt` | User toggle | Gradient checkpointing for memory savings |

Sources: [webui.py:604-634](), [webui.py:507-540]()

## Training Process Execution

Both GPT and SoVITS training are launched as separate Python processes using `subprocess.Popen`, allowing the WebUI to remain responsive while training runs. The processes are monitored and can be terminated via the WebUI.

### GPT Training Launch

The GPT training process is spawned by `open1Bb()`:

```python
cmd = '"%s" -s GPT_SoVITS/s1_train.py --config_file "%s"' % (python_exec, tmp_config_path)
p_train_GPT = Popen(cmd, shell=True)
p_train_GPT.wait()
```

The `s1_train.py` script uses PyTorch Lightning's `Trainer` with the `Text2SemanticLightningModule`. Training uses DDP (Distributed Data Parallel) for multi-GPU setups, with process group backend set to "nccl" on Linux and "gloo" on Windows.

Key training components from `s1_train.py`:

- **Model**: `Text2SemanticLightningModule` (AR/models/t2s_lightning_module.py)
- **Data Module**: `Text2SemanticDataModule` reads semantic tokens and phonemes
- **Checkpoint Callback**: `my_model_ckpt` extends `ModelCheckpoint` to save both full checkpoints and half-precision weights
- **Resume Logic**: Automatically finds newest checkpoint in `{output_dir}/ckpt/` using `get_newest_ckpt()`

Sources: [webui.py:636-655](), [GPT_SoVITS/s1_train.py:85-148]()

### SoVITS Training Launch

The SoVITS training process selection is version-dependent:

```python
if version in ["v1", "v2", "v2Pro", "v2ProPlus"]:
    cmd = '"%s" -s GPT_SoVITS/s2_train.py --config "%s"' % (python_exec, tmp_config_path)
else:
    cmd = '"%s" -s GPT_SoVITS/s2_train_v3_lora.py --config "%s"' % (python_exec, tmp_config_path)
```

The distinction is critical:
- **v1/v2/v2Pro**: Use `s2_train.py` for full fine-tuning of `SynthesizerTrn`
- **v3/v4**: Use `s2_train_v3_lora.py` for LoRA fine-tuning of `SynthesizerTrnV3`

LoRA training enables v3/v4 training on 8GB VRAM GPUs compared to 14GB+ for full fine-tuning.

Sources: [webui.py:541-563](), [webui.py:119-132]()

## Multi-GPU Training Support

Both training stages support distributed training across multiple GPUs. GPU allocation is managed through environment variables and process spawning.

### Data Preparation Parallelization

Data preparation stages (1A, 1B, 1C) use manual parallelization by spawning multiple processes, one per GPU:

```python
gpu_names = gpu_numbers.split("-")
all_parts = len(gpu_names)
for i_part in range(all_parts):
    config.update({
        "i_part": str(i_part),
        "all_parts": str(all_parts),
        "_CUDA_VISIBLE_DEVICES": str(fix_gpu_number(gpu_names[i_part])),
    })
    os.environ.update(config)
    cmd = '"%s" -s GPT_SoVITS/prepare_datasets/1-get-text.py' % python_exec
    p = Popen(cmd, shell=True)
    ps1a.append(p)
```

Each process handles `lines[int(i_part)::int(all_parts)]`, ensuring even distribution of workload.

### Training Parallelization

GPT training uses PyTorch Lightning's built-in DDP:

```python
trainer = Trainer(
    devices=-1 if torch.cuda.is_available() else 1,
    strategy=DDPStrategy(process_group_backend="nccl" if platform.system() != "Windows" else "gloo"),
)
```

GPU visibility is controlled via `CUDA_VISIBLE_DEVICES`:

```python
os.environ["_CUDA_VISIBLE_DEVICES"] = str(fix_gpu_numbers(gpu_numbers.replace("-", ",")))
```

Sources: [webui.py:796-811](), [GPT_SoVITS/s1_train.py:111-128](), [webui.py:630-631]()

## Version-Specific Training Considerations

Training behavior varies significantly across model versions due to architectural differences:

| Version | Architecture | Training Script | VRAM Required | Typical Epochs | Key Features |
|---------|--------------|-----------------|---------------|----------------|--------------|
| v1 | SynthesizerTrn (direct decode) | s2_train.py | 14GB+ | 8-25 | Original 32kHz architecture |
| v2 | SynthesizerTrn (direct decode) | s2_train.py | 14GB+ | 8-25 | Improved training stability |
| v2Pro | SynthesizerTrn + SV embeddings | s2_train.py | 14GB+ | 8-25 | Enhanced speaker similarity |
| v2ProPlus | SynthesizerTrn + enhanced SV | s2_train.py | 14GB+ | 8-25 | Further improved cloning |
| v3 | SynthesizerTrnV3 + CFM + BigVGAN | s2_train_v3_lora.py | 8GB (LoRA) | 2-16 | 24kHz with vocoder |
| v4 | SynthesizerTrnV3 + CFM + HiFiGAN | s2_train_v3_lora.py | 8GB (LoRA) | 2-16 | 48kHz, no metallic artifacts |

### Batch Size Auto-Calculation

The `set_default()` function calculates appropriate batch sizes based on GPU memory:

```python
if is_gpu_ok:
    minmem = min(mem)
    default_batch_size = int(minmem // 2 if version not in v3v4set else minmem // 8)
    default_batch_size_s1 = int(minmem // 2)
```

v3/v4 use 1/8 of GPU memory for batch size due to the additional memory overhead of the CFM (Conditional Flow Matching) architecture.

### Training Duration Adjustments

Default epoch counts are reduced for v3/v4:

```python
if version not in v3v4set:
    default_sovits_epoch = 8
    max_sovits_epoch = 25
else:
    default_sovits_epoch = 2
    max_sovits_epoch = 16
```

This prevents overfitting as v3/v4 models learn faster due to the more powerful CFM architecture.

Sources: [webui.py:104-137](), [webui.py:119-132]()

## Checkpoint Management and Output Structure

Training outputs are organized in version-specific directories defined in `config.py`:

```
SoVITS_weights_v2/
├── exp_name_e1_s100.pth
├── exp_name_e2_s200.pth
└── exp_name_e8_s800.pth

GPT_weights_v2/
├── exp_name-e1.ckpt
├── exp_name-e5.ckpt
└── exp_name-e12.ckpt
```

The mapping from version to output directory is managed by `SoVITS_weight_version2root` and `GPT_weight_version2root` dictionaries.

### Checkpoint Saving Strategy

Both training scripts support three checkpoint saving modes:

1. **Save Latest Only** (`if_save_latest=True`): Deletes previous checkpoints before saving new ones
2. **Save Every N Epochs** (`save_every_epoch`): Regular checkpoint intervals
3. **Save Every Weights** (`if_save_every_weights=True`): Saves half-precision copies to weights directory

The `my_model_ckpt` callback in `s1_train.py` implements custom saving logic:

```python
if self.if_save_latest == True:
    to_clean = list(os.listdir(self.dirpath))
self._save_topk_checkpoint(trainer, monitor_candidates)
if self.if_save_latest == True:
    for name in to_clean:
        os.remove("%s/%s" % (self.dirpath, name))
```

After training completes, the WebUI calls `change_choices()` to refresh the dropdown menus with newly available checkpoints.

Sources: [config.py:44-75](), [GPT_SoVITS/s1_train.py:29-83](), [webui.py:556-562]()

---

# Page: Dataset Format and Structure

# Dataset Format and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



## Overview

This document describes the expected dataset structure for GPT-SoVITS training, the file naming conventions used throughout the codebase, and the one-click preparation workflow available in the WebUI. A properly prepared dataset follows a standardized directory structure under `logs/<exp_name>/` with numbered subdirectories containing different types of preprocessed features.

The dataset preparation process transforms raw audio files and text transcriptions into a structured format through three sequential feature extraction stages. The WebUI provides a one-click workflow that handles all stages automatically, ensuring consistency and simplifying dataset preparation for users.

For information about the initial audio preprocessing steps (vocal separation, slicing, ASR transcription), see [Audio Preprocessing Tools](#5.1). For details about the feature extraction scripts, see [Feature Extraction Scripts](#5.3). For the actual model training process, see [GPT Model Training](#6.2) and [SoVITS Model Training](#6.3).

## Input Data Format

The dataset preparation workflow requires a properly formatted input annotation file following this structure:

**Format**: `wav_path|speaker_name|language|transcription_text`

**Example**:
```
output/slicer_opt/vocal_0001.wav|speaker1|zh|这是一段中文文本。
output/slicer_opt/vocal_0002.wav|speaker1|en|This is English text.
output/slicer_opt/vocal_0003.wav|speaker1|ja|これは日本語のテキストです。
```

**Requirements**:
- **Audio files**: WAV format, sampling rate will be resampled to 32kHz internally
- **Language codes**: `zh` (Chinese), `en` (English), `ja` (Japanese), `ko` (Korean), `yue` (Cantonese)
- **Text**: Clean transcriptions matching the audio content, special characters `%` and `￥` will be normalized
- **File organization**: All audio files should be accessible from the paths specified in the annotation file

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:127-136](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:108-123]()

## Manual Stage Execution

For advanced users or debugging purposes, each stage can be executed independently. This is useful when:
- Reprocessing only specific stages after fixing data issues
- Testing different configurations for individual stages
- Debugging feature extraction problems

### Stage 1: Text Processing

**Script**: `GPT_SoVITS/prepare_datasets/1-get-text.py`  
**WebUI Function**: `open1a()`  
**Location**: Tab `1Aa-数据集格式处理` → Button `中文批量一键处理` (or language-specific button)

**Purpose**: Convert text to phonemes and extract BERT features (Chinese only)

**Outputs**:
- `2-name2text-*.txt` (temporary, one per GPU)
- `2-name2text.txt` (merged final output)
- `3-bert/*.pt` (BERT features, Chinese only)

**Dependencies**:
- Input: Annotation file (`inp_text`)
- Models: BERT model at `bert_pretrained_dir`

Sources: [webui.py:780-846](), [GPT_SoVITS/prepare_datasets/1-get-text.py:1-144]()

### Stage 2: SSL Feature Extraction

**Scripts**: 
- Main: `GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py`
- SV (v2Pro): `GPT_SoVITS/prepare_datasets/2-get-sv.py`

**WebUI Function**: `open1b()`  
**Location**: Tab `1Aa-数据集格式处理` → Button `自动获取SSL特征和波形` (not exposed as standalone in default UI)

**Purpose**: Extract CNHubert features, resample audio, optionally extract speaker verification embeddings

**Outputs**:
- `4-cnhubert/*.pt` (SSL features)
- `5-wav32k/*.wav` (resampled audio)
- `7-sv/*.npy` (speaker verification, v2Pro/v2ProPlus only)

**Dependencies**:
- Input: Annotation file, audio files
- Models: CNHubert at `ssl_pretrained_dir`, optionally SV model

Sources: [webui.py:870-937](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-135]()

### Stage 3: Semantic Token Extraction

**Script**: `GPT_SoVITS/prepare_datasets/3-get-semantic.py`  
**WebUI Function**: `open1c()`  
**Location**: Tab `1Aa-数据集格式处理` → Button `自动获取语义token` (not exposed as standalone in default UI)

**Purpose**: Extract semantic tokens (VQ codes) from SSL features using pretrained SoVITS VQ encoder

**Outputs**:
- `6-name2semantic-*.tsv` (temporary, one per GPU)
- `6-name2semantic.tsv` (merged final output)

**Dependencies**:
- Input: `4-cnhubert/*.pt` (from Stage 2)
- Models: Pretrained SoVITS at `pretrained_s2G_path`

Sources: [webui.py:960-1023](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-119]()

### Dependency Graph

**Stage Dependencies**:

```mermaid
flowchart TB
    subgraph "Inputs"
        Annotation["Annotation file<br/>wav|speaker|lang|text"]
        Audio["Audio files"]
    end
    
    subgraph "Stage 1"
        Script1["1-get-text.py"]
        BERT["BERT Model"]
        Out1a["2-name2text.txt"]
        Out1b["3-bert/*.pt"]
    end
    
    subgraph "Stage 2"
        Script2["2-get-hubert-wav32k.py"]
        Hubert["CNHubert Model"]
        Out2a["4-cnhubert/*.pt"]
        Out2b["5-wav32k/*.wav"]
        
        Script2sv["2-get-sv.py<br/>(v2Pro only)"]
        SVModel["SV Model"]
        Out2c["7-sv/*.npy"]
    end
    
    subgraph "Stage 3"
        Script3["3-get-semantic.py"]
        VQModel["Pretrained SoVITS<br/>VQ Encoder"]
        Out3["6-name2semantic.tsv"]
    end
    
    subgraph "Training"
        S1Train["GPT Training<br/>s1_train.py"]
        S2Train["SoVITS Training<br/>s2_train.py"]
    end
    
    Annotation --> Script1
    BERT --> Script1
    Script1 --> Out1a
    Script1 --> Out1b
    
    Annotation --> Script2
    Audio --> Script2
    Hubert --> Script2
    Script2 --> Out2a
    Script2 --> Out2b
    
    Audio --> Script2sv
    SVModel --> Script2sv
    Script2sv --> Out2c
    
    Out2a --> Script3
    VQModel --> Script3
    Script3 --> Out3
    
    Out1a --> S1Train
    Out3 --> S1Train
    
    Out1a --> S2Train
    Out1b --> S2Train
    Out2a --> S2Train
    Out2b --> S2Train
```

Sources: [webui.py:1046-1130]()

## Stage 1: Text Processing and BERT Feature Extraction

### Overview

Stage 1 (`1-get-text.py`) processes text transcriptions into phoneme sequences and extracts BERT contextual embeddings for Chinese text. This stage handles text normalization, phoneme conversion, and linguistic feature extraction.

```mermaid
flowchart TB
    Input["Input: Annotation File\nwav|speaker|lang|text"]
    
    subgraph "Per-Sample Processing"
        Clean["Text Cleaning\nclean_text()"]
        G2P["Grapheme-to-Phoneme\nLanguage-specific"]
        Word2Ph["Word-to-Phone Mapping"]
        BERTCheck{"Language == 'zh'?"}
        BERTExtract["BERT Feature Extraction\ntransformers.AutoModelForMaskedLM"]
        SkipBERT["Skip BERT\n(non-Chinese)"]
    end
    
    Output1["2-name2text.txt\nname | phones | word2ph | norm_text"]
    Output2["3-bert/*.pt\n[1024, phone_len] tensors"]
    
    Input --> Clean
    Clean --> G2P
    G2P --> Word2Ph
    Word2Ph --> BERTCheck
    BERTCheck -->|Yes| BERTExtract
    BERTCheck -->|No| SkipBERT
    BERTExtract --> Output1
    SkipBERT --> Output1
    BERTExtract --> Output2
```

### Key Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `open1a()` | Orchestrates parallel execution across GPUs | [webui.py:780-846]() |
| `process()` | Processes each text sample | [GPT_SoVITS/prepare_datasets/1-get-text.py:86-103]() |
| `get_bert_feature()` | Extracts BERT embeddings using word2ph mapping | [GPT_SoVITS/prepare_datasets/1-get-text.py:68-84]() |
| `clean_text()` | Language-specific text normalization and G2P | [text/cleaner.py]() |

### Execution

The stage is invoked through the WebUI or can be run independently:

```python
# Environment configuration in webui.py
config = {
    "inp_text": inp_text,           # Path to annotation file
    "inp_wav_dir": inp_wav_dir,     # Audio directory
    "exp_name": exp_name,           # Experiment name
    "opt_dir": opt_dir,             # Output directory
    "bert_pretrained_dir": bert_pretrained_dir,  # BERT model path
    "i_part": str(i_part),          # Current part index (for parallelization)
    "all_parts": str(all_parts),    # Total parts
    "_CUDA_VISIBLE_DEVICES": gpu_id,
    "is_half": str(is_half),
}
```

Sources: [webui.py:788-807](), [GPT_SoVITS/prepare_datasets/1-get-text.py:5-13]()

### Output Files

1. **`2-name2text.txt`**: Tab-separated file containing processed text data
   - Format: `filename\tphones\tword2ph\tnorm_text`
   - Phones: Space-separated phoneme IDs
   - word2ph: List indicating phoneme count per word
   - norm_text: Normalized text after cleaning

2. **`3-bert/*.pt`**: PyTorch tensors containing BERT features (Chinese only)
   - Shape: `[1024, num_phonemes]`
   - Extracted from the second-to-last hidden layer of BERT
   - Each phoneme gets repeated features based on word2ph mapping

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:139-143](), [GPT_SoVITS/prepare_datasets/1-get-text.py:93-101]()

### Language Support and Version Compatibility

The text processing supports multiple languages with version-specific handling:

| Language | BERT Features | G2P System | Notes |
|----------|---------------|------------|-------|
| Chinese (`zh`) | ✓ Yes | G2PW (polyphone disambiguation) | Full support with BERT embeddings |
| English (`en`) | ✗ No | g2p_en | Zero BERT features during training |
| Japanese (`ja`) | ✗ No | pyopenjtalk | Zero BERT features during training |
| Korean (`ko`) | ✗ No | g2pk | Zero BERT features during training |
| Cantonese (`yue`) | ✗ No | Custom | Zero BERT features during training |

**Version Compatibility**: The `version` parameter is passed to `clean_text()` to ensure phoneme vocabulary compatibility with the target model version (v1/v2/v3/v4).

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:110-126](), [GPT_SoVITS/prepare_datasets/1-get-text.py:92]()

## Stage 2: SSL Feature Extraction and Audio Resampling

### Overview

Stage 2 (`2-get-hubert-wav32k.py`) extracts self-supervised learning (SSL) features using the CNHubert model and resamples audio to 32kHz. For v2Pro/v2ProPlus versions, this stage also extracts speaker verification embeddings via a separate script (`2-get-sv.py`).

```mermaid
flowchart TB
    Input["Input: Annotation File + Audio Files"]
    
    subgraph "Audio Processing"
        Load["Load Audio\nload_audio() @ 32kHz"]
        Normalize["Amplitude Normalization\nmaxx * alpha * 32768"]
        Resample["Resample for SSL\n32kHz → 16kHz"]
    end
    
    subgraph "Feature Extraction"
        SSL["CNHubert SSL Model\nmodel.model()"]
        SVCheck{"Version\ncontains 'Pro'?"}
        SVExtract["Speaker Verification\nERes2NetV2"]
        SkipSV["Skip SV"]
    end
    
    subgraph "NaN Handling"
        CheckNaN{"NaN in\nSSL features?"}
        Retry["Retry with FP32"]
        Discard["Discard sample"]
    end
    
    Output1["4-cnhubert/*.pt\n[768, time_frames] tensors"]
    Output2["5-wav32k/*.wav\n32kHz resampled audio"]
    Output3["7-sv/*.npy\n20480-dim embeddings\nv2Pro only"]
    
    Input --> Load
    Load --> Normalize
    Normalize --> Resample
    Resample --> SSL
    SSL --> CheckNaN
    CheckNaN -->|No NaN| SVCheck
    CheckNaN -->|Has NaN| Retry
    Retry --> CheckNaN
    SVCheck -->|Pro version| SVExtract
    SVCheck -->|Other| SkipSV
    SVExtract --> Output1
    SkipSV --> Output1
    Normalize --> Output2
    SVExtract --> Output3
```

### Key Components

| Component | Purpose | Details |
|-----------|---------|---------|
| `cnhubert.get_model()` | Loads CNHubert SSL model | 768-dimensional features at ~50Hz frame rate |
| `load_audio()` | Audio loading utility | Handles multiple formats, resamples to target rate |
| `open1b()` | Orchestration function | Manages parallel GPU execution |
| NaN detection | Quality control | Retries with FP32 if FP16 produces NaN values |

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:68-73](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:78-106]()

### Audio Processing Pipeline

The audio processing involves careful normalization to ensure consistent feature extraction:

```python
# Audio normalization strategy (from 2-get-hubert-wav32k.py:82-88)
maxx = 0.95
alpha = 0.5

# Two normalized versions are created:
# 1. For 32kHz output file:
tmp_audio32 = (audio / tmp_max * (maxx * alpha * 32768)) + ((1 - alpha) * 32768) * audio

# 2. For SSL feature extraction (different scaling factor):
tmp_audio32b = (audio / tmp_max * (maxx * alpha * 1145.14)) + ((1 - alpha) * 1145.14) * audio
```

This dual normalization ensures both high-quality 32kHz audio output and optimal SSL feature extraction.

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:60-89]()

### Speaker Verification (v2Pro/v2ProPlus Only)

For v2Pro and v2ProPlus versions, an additional speaker verification extraction step runs after SSL extraction:

```mermaid
flowchart LR
    Audio["32kHz Audio"]
    SV["ERes2NetV2 Model\npretrained_eres2netv2w24s4ep4.ckpt"]
    Embedding["Speaker Embedding\n20480-dim vector"]
    Output["7-sv/*.npy"]
    
    Audio --> SV
    SV --> Embedding
    Embedding --> Output
```

The speaker verification embeddings provide additional conditioning information for improved voice similarity during inference.

Sources: [webui.py:910-926](), [webui.py:865]()

### Output Files

1. **`4-cnhubert/*.pt`**: SSL feature tensors
   - Shape: `[768, time_frames]` where time_frames ≈ audio_duration * 50
   - PyTorch tensors containing contextualized audio representations
   - Used for semantic token extraction in Stage 3

2. **`5-wav32k/*.wav`**: Resampled audio files
   - Sampling rate: 32kHz
   - 16-bit PCM format
   - Used during SoVITS training

3. **`7-sv/*.npy`** (v2Pro/v2ProPlus only): Speaker verification embeddings
   - Shape: `[20480]`
   - NumPy arrays containing speaker-discriminative features
   - Used during v2Pro/v2ProPlus inference for better speaker conditioning

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:54-58](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:100-105]()

### Error Handling

The script implements robust NaN detection and recovery:

```python
# NaN detection and retry logic (from 2-get-hubert-wav32k.py:96-134)
if np.isnan(ssl.detach().numpy()).sum() != 0:
    nan_fails.append((wav_name, wav_path))
    print("nan filtered:%s" % wav_name)
    return

# After processing all files, retry NaN failures with FP32
if len(nan_fails) > 0 and is_half == True:
    is_half = False
    model = model.float()
    for wav in nan_fails:
        name2go(wav[0], wav[1])
```

This ensures maximum data utilization while maintaining feature quality.

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:75-134]()

## Stage 3: Semantic Token Extraction

### Overview

Stage 3 (`3-get-semantic.py`) uses a pretrained SoVITS model to extract semantic tokens (VQ codes) from the SSL features. These tokens represent discrete acoustic units that bridge the gap between text and audio in the GPT model.

```mermaid
flowchart TB
    Input1["4-cnhubert/*.pt\nSSL Features"]
    Input2["Pretrained SoVITS Model\ns2G*.pth"]
    
    subgraph "Model Loading"
        Detect["Version Detection\nBy file size"]
        Config["Load Config\ns2.json / s2v2Pro.json"]
        InitModel["Initialize SynthesizerTrn\nor SynthesizerTrnV3"]
        LoadWeights["Load Pretrained Weights"]
    end
    
    subgraph "VQ Extraction"
        LoadSSL["Load SSL Features\nFrom 4-cnhubert/"]
        Extract["vq_model.extract_latent()\nVector Quantization"]
        Codes["Semantic Codes\n[1, 1, time_frames]"]
        Format["Format as Space-separated Integers"]
    end
    
    Output["6-name2semantic.tsv\nfilename | code sequence"]
    
    Input2 --> Detect
    Detect --> Config
    Config --> InitModel
    InitModel --> LoadWeights
    
    Input1 --> LoadSSL
    LoadWeights --> Extract
    LoadSSL --> Extract
    Extract --> Codes
    Codes --> Format
    Format --> Output
```

### Version Detection

The script automatically detects the SoVITS model version based on file size to ensure compatibility:

| File Size Range | Detected Version | Model Class |
|-----------------|------------------|-------------|
| < 82978 KB | v1 | SynthesizerTrn |
| 82978 KB - 100 MB | v2 | SynthesizerTrn |
| 100 MB - 103520 KB | v1 | SynthesizerTrn |
| 103520 KB - 700 MB | v2 | SynthesizerTrn |
| > 700 MB | v3 | SynthesizerTrnV3 |

**Note**: v4 models use the same extraction logic as v3.

Sources: [GPT_SoVITS/prepare_datasets/3-get-semantic.py:18-28]()

### Vector Quantization Process

The semantic token extraction uses the pretrained VQ encoder:

```python
# Extraction process (from 3-get-semantic.py:89-100)
def name2go(wav_name, lines):
    hubert_path = "%s/%s.pt" % (hubert_dir, wav_name)
    ssl_content = torch.load(hubert_path, map_location="cpu")
    ssl_content = ssl_content.half().to(device)  # or float()
    
    # Extract VQ codes from SSL features
    codes = vq_model.extract_latent(ssl_content)
    
    # Format: codes shape is [1, 1, time_frames]
    semantic = " ".join([str(i) for i in codes[0, 0, :].tolist()])
    lines.append("%s\t%s" % (wav_name, semantic))
```

The `extract_latent()` method performs vector quantization, mapping continuous SSL features to discrete codes from a learned codebook (typically 1024 codes).

Sources: [GPT_SoVITS/prepare_datasets/3-get-semantic.py:89-100]()

### Model Initialization

The script initializes the SoVITS model based on the detected version:

| Version | Config File | Model Class | Notes |
|---------|-------------|-------------|-------|
| v1/v2 | `GPT_SoVITS/configs/s2.json` | `SynthesizerTrn` | Standard VITS architecture |
| v2Pro | `GPT_SoVITS/configs/s2v2Pro.json` | `SynthesizerTrn` | With speaker verification |
| v2ProPlus | `GPT_SoVITS/configs/s2v2ProPlus.json` | `SynthesizerTrn` | Enhanced v2Pro |
| v3/v4 | `GPT_SoVITS/configs/s2.json` | `SynthesizerTrnV3` | CFM-based architecture |

Sources: [webui.py:968-972](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:40-43](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:68-75]()

### Output Format

**`6-name2semantic.tsv`**: Tab-separated file containing semantic token sequences

```
item_name	semantic_audio
vocal_0001.wav	143 256 892 445 223 ... (space-separated integers)
vocal_0002.wav	892 445 667 123 456 ...
```

Each integer represents a discrete acoustic unit from the VQ codebook. These sequences are used by the GPT model during training to learn the text-to-semantic mapping.

Sources: [GPT_SoVITS/prepare_datasets/3-get-semantic.py:103-111]()

## Parallel Processing and GPU Distribution

All three feature extraction stages support parallel processing across multiple GPUs to accelerate dataset preparation for large datasets.

### Parallelization Strategy

```mermaid
flowchart TB
    Master["Main Process\nwebui.py"]
    
    subgraph "GPU Distribution"
        GPU0["GPU 0\nProcess Part 0"]
        GPU1["GPU 1\nProcess Part 1"]
        GPU2["GPU 2\nProcess Part 2"]
        GPUN["GPU N\nProcess Part N"]
    end
    
    subgraph "Work Distribution"
        Split["Input file split:\nlines[i::n_gpus]"]
        Part0["Part 0: lines[0,n,2n,...]"]
        Part1["Part 1: lines[1,n+1,2n+1,...]"]
        PartN["Part N: lines[N,...]"]
    end
    
    subgraph "Output Merging"
        Temp0["2-name2text-0.txt"]
        Temp1["2-name2text-1.txt"]
        TempN["2-name2text-N.txt"]
        Merged["2-name2text.txt\nMerged output"]
    end
    
    Master --> Split
    Split --> Part0
    Split --> Part1
    Split --> PartN
    
    Part0 --> GPU0
    Part1 --> GPU1
    PartN --> GPUN
    
    GPU0 --> Temp0
    GPU1 --> Temp1
    GPUN --> TempN
    
    Temp0 --> Merged
    Temp1 --> Merged
    TempN --> Merged
```

### Implementation Details

The parallelization is implemented through environment variable configuration:

```python
# GPU distribution logic (from webui.py:796-811)
gpu_names = gpu_numbers.split("-")  # e.g., "0-1-2" for 3 GPUs
all_parts = len(gpu_names)

for i_part in range(all_parts):
    config.update({
        "i_part": str(i_part),           # Current part index
        "all_parts": str(all_parts),     # Total parts
        "_CUDA_VISIBLE_DEVICES": str(fix_gpu_number(gpu_names[i_part])),
    })
    os.environ.update(config)
    cmd = f'"{python_exec}" -s GPT_SoVITS/prepare_datasets/1-get-text.py'
    p = Popen(cmd, shell=True)
    ps1a.append(p)

# Wait for all processes
for p in ps1a:
    p.wait()
```

Each subprocess processes a subset of the input file using Python's slice notation: `lines[int(i_part)::int(all_parts)]`

Sources: [webui.py:796-819](), [GPT_SoVITS/prepare_datasets/1-get-text.py:127](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:111]()

### Output Merging

After parallel processing completes, temporary output files are merged:

```python
# Merge logic for Stage 1 (from webui.py:819-827)
opt = []
for i_part in range(all_parts):
    txt_path = "%s/2-name2text-%s.txt" % (opt_dir, i_part)
    with open(txt_path, "r", encoding="utf8") as f:
        opt += f.read().strip("\n").split("\n")
    os.remove(txt_path)  # Clean up temporary file

path_text = "%s/2-name2text.txt" % opt_dir
with open(path_text, "w", encoding="utf8") as f:
    f.write("\n".join(opt) + "\n")
```

Similar merging logic is applied for Stage 3 semantic tokens.

Sources: [webui.py:819-827](), [webui.py:1003-1011]()

### Performance Considerations

| Factor | Impact | Recommendation |
|--------|--------|----------------|
| Number of GPUs | Linear speedup (near-ideal) | Use all available GPUs |
| Batch distribution | Automatic via slice indexing | No manual configuration needed |
| Memory usage | ~4-8GB per GPU for FP16 | Monitor with `nvidia-smi` |
| I/O bottleneck | Can limit speedup with many GPUs | Use SSD storage |

Sources: [webui.py:780-846](), [webui.py:870-937](), [webui.py:960-1023]()

## Dataset Directory Structure

A complete GPT-SoVITS dataset follows a standardized directory structure under `logs/<exp_name>/`. The numbered prefixes (2-, 3-, 4-, etc.) indicate the processing order and dependencies between different feature extraction stages.

**Complete Directory Structure**:
```
logs/<exp_name>/
├── 2-name2text.txt          # Phoneme sequences and text normalization
├── 3-bert/                  # BERT contextual embeddings (Chinese only)
│   ├── audio_001.wav.pt
│   ├── audio_002.wav.pt
│   └── ...
├── 4-cnhubert/              # CNHubert SSL features
│   ├── audio_001.wav.pt
│   ├── audio_002.wav.pt
│   └── ...
├── 5-wav32k/                # Resampled audio at 32kHz
│   ├── audio_001.wav
│   ├── audio_002.wav
│   └── ...
├── 6-name2semantic.tsv      # Semantic token sequences (VQ codes)
├── 7-sv/                    # Speaker verification embeddings (v2Pro/v2ProPlus only)
│   ├── audio_001.wav.npy
│   ├── audio_002.wav.npy
│   └── ...
├── logs_s1/                 # Created during GPT training (optional)
│   └── ...
└── logs_s2_<version>/       # Created during SoVITS training (optional)
    └── ...
```

**Directory Structure Diagram**:

```mermaid
graph TB
    Root["logs/&lt;exp_name&gt;/"]
    
    subgraph "Stage 1 Outputs"
        Text["2-name2text.txt<br/>Phoneme sequences"]
        BERT["3-bert/<br/>BERT features<br/>*.pt tensors"]
    end
    
    subgraph "Stage 2 Outputs"
        Hubert["4-cnhubert/<br/>SSL features<br/>*.pt tensors"]
        Wav32k["5-wav32k/<br/>32kHz audio<br/>*.wav files"]
        SV["7-sv/<br/>Speaker embeddings<br/>*.npy arrays<br/>(v2Pro only)"]
    end
    
    subgraph "Stage 3 Outputs"
        Semantic["6-name2semantic.tsv<br/>Semantic tokens"]
    end
    
    subgraph "Training Outputs (Created Later)"
        LogsS1["logs_s1/<br/>GPT training logs"]
        LogsS2["logs_s2_&lt;version&gt;/<br/>SoVITS training logs"]
    end
    
    Root --> Text
    Root --> BERT
    Root --> Hubert
    Root --> Wav32k
    Root --> SV
    Root --> Semantic
    Root --> LogsS1
    Root --> LogsS2
```

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:46-50](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:54-58](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:57-58](), [webui.py:533-534](), [webui.py:625-626]()

## File Naming Conventions

The dataset uses a consistent naming scheme across all directories to maintain file correspondence:

### Base Filename Preservation

All feature files use the same base filename as the original audio file, with appropriate extensions:

```
Original: output/slicer_opt/vocal_segment_001.wav

↓ Processing stages ↓

3-bert/vocal_segment_001.wav.pt        # BERT features
4-cnhubert/vocal_segment_001.wav.pt    # SSL features  
5-wav32k/vocal_segment_001.wav         # Resampled audio
7-sv/vocal_segment_001.wav.npy         # Speaker verification (v2Pro)
```

This naming convention ensures that features for the same audio sample can be easily matched across directories.

### Text File Formats

The two text files use different naming patterns:

| File | Naming Pattern | Example Entry |
|------|----------------|---------------|
| `2-name2text.txt` | One entry per line | `vocal_001.wav\tph1 ph2 ph3\t[1,2,1]\tNormalized text` |
| `6-name2semantic.tsv` | One entry per line | `vocal_001.wav\t143 256 892 445 223 ...` |

Both use the base filename (without path) as the identifier.

### Temporary Files During Parallel Processing

During parallel processing, temporary files are created with part numbers:

```
2-name2text-0.txt    # GPU 0 processing results
2-name2text-1.txt    # GPU 1 processing results  
2-name2text-2.txt    # GPU 2 processing results

↓ Merged into ↓

2-name2text.txt      # Final combined output
```

These temporary files are automatically deleted after merging.

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:89-91](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:79-80](), [webui.py:819-827]()

## File Format Specifications

### 2-name2text.txt

**Format**: Tab-separated values (TSV) text file  
**Encoding**: UTF-8

**Structure**:
```
filename\tphones\tword2ph\tnorm_text
```

**Example**:
```
vocal_001.wav	sil p i3 n g sh eng1 k e3 ai4 sil	[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]	拼声可爱
vocal_002.wav	sil w uo3 ai4 w an2 y uan2 sh en2 sil	[1, 1, 1, 1, 1, 1, 1, 1, 1, 1]	我爱玩原神
```

**Field Descriptions**:
- **filename**: Base filename of the audio file (without directory path)
- **phones**: Space-separated phoneme sequence generated by language-specific G2P
- **word2ph**: Python list indicating number of phonemes per word/character
- **norm_text**: Normalized text after cleaning (numbers → words, symbols → text)

**Character Normalization**: The text cleaner normalizes special characters:
- `%` → `-` (hyphen)
- `￥` → `,` (comma)

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:92](), [GPT_SoVITS/prepare_datasets/1-get-text.py:139-143]()

### 3-bert/*.pt (PyTorch Tensors)

**Format**: PyTorch serialized tensor files  
**File Extension**: `.pt`

**Content**: BERT contextual embeddings for Chinese text
- **Shape**: `[1024, num_phonemes]`
- **Data Type**: `torch.FloatTensor` or `torch.HalfTensor` (depending on `is_half` setting)
- **Source Layer**: Concatenation of 2nd and 3rd layers from the end of BERT model

**Language Restriction**: Only generated for Chinese (`zh`) text. Non-Chinese samples have no corresponding BERT file.

**Feature Alignment**: Features are aligned to phonemes using the `word2ph` mapping, where each character's BERT embedding is repeated according to its phoneme count.

Sources: [GPT_SoVITS/prepare_datasets/1-get-text.py:68-84](), [GPT_SoVITS/prepare_datasets/1-get-text.py:93-98]()

### 4-cnhubert/*.pt (SSL Features)

**Format**: PyTorch serialized tensor files  
**File Extension**: `.pt`

**Content**: Self-supervised learning features from CNHubert model
- **Shape**: `[768, time_frames]` where `time_frames ≈ audio_duration_seconds * 50`
- **Data Type**: `torch.FloatTensor` or `torch.HalfTensor`
- **Frame Rate**: ~50Hz (50 frames per second of audio)

**Extraction Process**: Audio is resampled to 16kHz, then processed through CNHubert's transformer layers. The final hidden state is transposed to `[768, time]` format.

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:95](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:105]()

### 5-wav32k/*.wav (Audio Files)

**Format**: WAV audio files  
**File Extension**: `.wav`

**Audio Specifications**:
- **Sampling Rate**: 32000 Hz (32kHz)
- **Bit Depth**: 16-bit signed integer PCM
- **Channels**: Mono (1 channel)
- **Normalization**: Amplitude normalized using `maxx * alpha * 32768` formula

**Purpose**: Standardized audio format for SoVITS training. All audio is resampled to exactly 32kHz regardless of original sampling rate.

Sources: [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:87-88](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:100-104]()

### 6-name2semantic.tsv

**Format**: Tab-separated values (TSV) text file  
**Encoding**: UTF-8

**Structure**:
```
filename\tsemantic_codes
```

**Example**:
```
vocal_001.wav	143 256 892 445 223 778 334 556 891 223
vocal_002.wav	556 891 223 445 778 143 256 334 892 667
```

**Field Descriptions**:
- **filename**: Base filename of the audio file
- **semantic_codes**: Space-separated integer codes (typically 0-1023) representing discrete acoustic units

**Code Source**: Generated by passing CNHubert features through the pretrained SoVITS VQ encoder (`extract_latent()` method).

Sources: [GPT_SoVITS/prepare_datasets/3-get-semantic.py:99-100](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:117-118]()

### 7-sv/*.npy (Speaker Verification Embeddings)

**Format**: NumPy array files  
**File Extension**: `.npy`  
**Version Requirement**: v2Pro and v2ProPlus only

**Content**: Speaker verification embeddings from ERes2NetV2 model
- **Shape**: `[20480]` (1D array)
- **Data Type**: `numpy.float32` or `numpy.float16`
- **Model**: `pretrained_eres2netv2w24s4ep4.ckpt`

**Purpose**: Provides speaker-discriminative features for improved voice similarity during v2Pro/v2ProPlus inference.

Sources: [webui.py:910-926](), [webui.py:865]()

### Storage Requirements

Approximate storage requirements for various dataset sizes:

| Dataset Size | Original Audio | Complete Dataset | Notes |
|--------------|----------------|------------------|-------|
| 100 samples (1 min each) | ~960 MB | ~4.6 GB | Without v2Pro: ~4.2 GB |
| 1 hour (3600 × 1s clips) | ~576 MB | ~2.8 GB | Without v2Pro: ~2.5 GB |
| 10 hours | ~5.8 GB | ~28 GB | Typical small dataset |
| 100 hours | ~58 GB | ~280 GB | Production dataset |

**Component Breakdown** (per minute of audio):
- Original audio: ~960 KB
- 32kHz resampled: ~1.9 MB
- SSL features: ~900 KB
- BERT features (Chinese): ~480 KB
- SV embeddings (v2Pro): ~480 KB
- Text files: Negligible

Sources: Based on file format specifications and typical compression ratios.

## One-Click Preparation Workflow

The WebUI provides a streamlined one-click workflow that executes all three feature extraction stages automatically with intelligent dependency handling and error recovery.

### Accessing the Workflow

**Location in WebUI**: Tab `1-GPT-SoVITS-TTS` → Section `1Aa-数据集格式处理` (Dataset Format Processing)

**Button**: `一键三连` (One-Click Triple Process)

### Workflow Overview

The `open1abc()` function orchestrates the complete preparation pipeline:

**Complete Workflow Diagram**:

```mermaid
flowchart TB
    User["User clicks<br/>一键三连 button"]
    
    Validate["Validate inputs<br/>check_for_existance()<br/>check_details()"]
    
    Check1{"2-name2text.txt<br/>exists and valid?"}
    Stage1["Stage 1: Text Processing<br/>1-get-text.py<br/>Parallel on gpu_numbers1a"]
    Skip1["Skip Stage 1<br/>(already completed)"]
    Merge1["Merge outputs<br/>2-name2text-*.txt → 2-name2text.txt"]
    
    Stage2["Stage 2: SSL Extraction<br/>2-get-hubert-wav32k.py<br/>Parallel on gpu_numbers1Ba"]
    
    ProCheck{"Version contains<br/>'Pro' or 'Plus'?"}
    SV["Speaker Verification<br/>2-get-sv.py<br/>Extract sv embeddings"]
    SkipSV["Skip SV extraction"]
    
    Stage3["Stage 3: Semantic Tokens<br/>3-get-semantic.py<br/>Parallel on gpu_numbers1c"]
    Merge3["Merge outputs<br/>6-name2semantic-*.tsv → 6-name2semantic.tsv"]
    
    Complete["Dataset ready for training"]
    
    User --> Validate
    Validate --> Check1
    Check1 -->|"No or invalid"| Stage1
    Check1 -->|"Yes and valid"| Skip1
    Stage1 --> Merge1
    Merge1 --> Stage2
    Skip1 --> Stage2
    Stage2 --> ProCheck
    ProCheck -->|Yes| SV
    ProCheck -->|No| SkipSV
    SV --> Stage3
    SkipSV --> Stage3
    Stage3 --> Merge3
    Merge3 --> Complete
```

Sources: [webui.py:1046-1130](), [webui.py:1068-1095]()

### Required Parameters

**Input Parameters** (configured in WebUI):

| Parameter | Purpose | Example | Location |
|-----------|---------|---------|----------|
| `version` | Model version | `"v2"`, `"v3"`, `"v2Pro"`, `"v4"` | Dropdown selection |
| `exp_name` | Experiment name | `"my_character_voice"` | Text input |
| `inp_text` | Annotation file | `"output/slicer_opt/output.list"` | File path |
| `inp_wav_dir` | Audio directory | `"output/slicer_opt"` | Directory path |
| `gpu_numbers1a` | GPUs for text processing | `"0-1"` | GPU selection |
| `gpu_numbers1Ba` | GPUs for SSL extraction | `"0"` | GPU selection |
| `gpu_numbers1c` | GPUs for semantic extraction | `"0"` | GPU selection |
| `bert_pretrained_dir` | BERT model location | Auto-detected | Read-only |
| `ssl_pretrained_dir` | CNHubert model location | Auto-detected | Read-only |
| `pretrained_s2G_path` | Pretrained SoVITS path | Version-specific | Dropdown |

**Output Location**: All outputs are saved to `logs/<exp_name>/`

Sources: [webui.py:1046-1057](), [webui.py:776-779]()

### Smart Skip Logic

The workflow implements intelligent skip logic to avoid reprocessing completed stages:

**Stage 1 Skip Condition**:
```python
# From webui.py:1068-1072
path_text = "%s/2-name2text.txt" % opt_dir
if os.path.exists(path_text) == False or (
    os.path.exists(path_text) == True
    and len(open(path_text, "r", encoding="utf8").read().strip("\n").split("\n")) < 2
):
    # Execute Stage 1
else:
    # Skip Stage 1, already completed
```

**Skip Conditions**:
1. File `2-name2text.txt` exists
2. File contains at least 2 lines (header + data)

This allows:
- Resuming interrupted workflows
- Reprocessing only failed stages
- Incremental dataset updates

Sources: [webui.py:1068-1095]()

### Progress Monitoring

**Real-time Status Updates**: The WebUI displays status through Gradio components:

| Status | Display | Meaning |
|--------|---------|---------|
| `running` | Green progress indicator | Stage currently executing |
| `finish` | Success message | Stage completed successfully |
| Error | Red error message | Stage failed (with error details) |

**Progress Information**:
- Current stage being executed
- GPU utilization per subprocess
- Estimated time remaining (for large datasets)
- File counts (processed/total)

Sources: [webui.py:1096-1130]()

### Version-Specific Behavior

The workflow automatically adapts based on the selected model version:

| Version | Text Processing | SSL Extraction | SV Extraction | Semantic Extraction |
|---------|----------------|----------------|---------------|---------------------|
| v1/v2 | Standard | Standard | No | v1/v2 VQ model |
| v3/v4 | Standard | Standard | No | v3 VQ model |
| v2Pro | Standard | Standard | **Yes** | v2Pro VQ model |
| v2ProPlus | Standard | Standard | **Yes** | v2ProPlus VQ model |

**Automatic Version Detection**: The system detects the model version from:
1. Explicit `version` parameter
2. Pretrained model file size (for semantic extraction)
3. Model filename patterns

Sources: [webui.py:1046-1057](), [webui.py:910-926](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:18-28]()

### Parallel Processing

**GPU Distribution**: Each stage can utilize multiple GPUs for parallel processing:

```mermaid
flowchart LR
    Input["inp_text annotation file<br/>1000 audio samples"]
    
    subgraph "Stage 1: Text Processing"
        GPU1a["GPU 0<br/>samples[0::3]<br/>333 samples"]
        GPU1b["GPU 1<br/>samples[1::3]<br/>333 samples"]
        GPU1c["GPU 2<br/>samples[2::3]<br/>334 samples"]
    end
    
    Merge1["Merge results<br/>2-name2text-*.txt"]
    
    subgraph "Stage 2: SSL Extraction"
        GPU2a["GPU 0<br/>samples[0::2]<br/>500 samples"]
        GPU2b["GPU 1<br/>samples[1::2]<br/>500 samples"]
    end
    
    subgraph "Stage 3: Semantic Extraction"
        GPU3["GPU 0<br/>all samples"]
    end
    
    Input --> GPU1a
    Input --> GPU1b
    Input --> GPU1c
    GPU1a --> Merge1
    GPU1b --> Merge1
    GPU1c --> Merge1
    Merge1 --> GPU2a
    Merge1 --> GPU2b
    GPU2a --> GPU3
    GPU2b --> GPU3
```

**Work Distribution Strategy**:
- Each GPU processes every Nth sample: `samples[gpu_id::total_gpus]`
- No data duplication between GPUs
- Near-linear speedup with additional GPUs

**Example GPU Configuration**:
- **Small dataset (< 100 samples)**: Use single GPU for all stages
- **Medium dataset (100-1000 samples)**: `gpu_numbers1a="0-1"`, `gpu_numbers1Ba="0"`, `gpu_numbers1c="0"`
- **Large dataset (> 1000 samples)**: `gpu_numbers1a="0-1-2-3"`, `gpu_numbers1Ba="0-1"`, `gpu_numbers1c="0"`

Sources: [webui.py:796-819](), [webui.py:880-903](), [webui.py:970-991]()

## Integration with Training

The prepared dataset is consumed by the training scripts in a specific format:

### GPT Model Training (s1_train.py)

The GPT model requires:

```python
# Configuration from webui.py:609-627
data["train_semantic_path"] = "%s/6-name2semantic.tsv" % s1_dir
data["train_phoneme_path"] = "%s/2-name2text.txt" % s1_dir
```

The `Text2SemanticDataModule` loads these files to create training batches that map phoneme sequences to semantic token sequences.

Sources: [webui.py:625-626](), [GPT_SoVITS/s1_train.py:132-138]()

### SoVITS Model Training (s2_train.py)

The SoVITS model requires:

```python
# Configuration from webui.py:533-534
data["data"]["exp_dir"] = data["s2_ckpt_dir"] = s2_dir
```

The training script expects the following files in `exp_dir`:
- `2-name2text.txt` - For text encoder conditioning
- `3-bert/*.pt` - BERT features (Chinese samples only)
- `4-cnhubert/*.pt` - SSL features for VQ training
- `5-wav32k/*.wav` - Target audio for reconstruction
- `6-name2semantic.tsv` - Semantic tokens for conditioning

Sources: [webui.py:515-536]()

### Data Loading Flow

```mermaid
flowchart LR
    subgraph "Dataset Files"
        F1["2-name2text.txt"]
        F2["3-bert/*.pt"]
        F3["4-cnhubert/*.pt"]
        F4["5-wav32k/*.wav"]
        F5["6-name2semantic.tsv"]
    end
    
    subgraph "GPT Training"
        GPTData["Text2SemanticDataModule"]
        GPTBatch["Batch:\nphones → semantic tokens"]
    end
    
    subgraph "SoVITS Training"
        SoVITSData["TextAudioSpeakerLoader"]
        SoVITSBatch["Batch:\ntext + audio + SSL + BERT"]
    end
    
    F1 --> GPTData
    F5 --> GPTData
    GPTData --> GPTBatch
    
    F1 --> SoVITSData
    F2 --> SoVITSData
    F3 --> SoVITSData
    F4 --> SoVITSData
    SoVITSData --> SoVITSBatch
```

### Dataset Validation

Before training begins, the WebUI performs validation checks:

```python
# Validation function from my_utils.py
check_for_existance([s1_dir], is_train=True)
check_details([s1_dir], is_train=True)
```

This verifies that all required files exist and are properly formatted.

Sources: [webui.py:517-518](), [webui.py:611-612](), [tools/my_utils.py]()

## Best Practices and Troubleshooting

### Recommended Workflow

1. **Start with small test dataset** (~50 samples) to verify the pipeline works correctly
2. **Use parallel processing** for datasets larger than 100 samples
3. **Monitor disk space** - ensure 3-4x the raw audio size is available
4. **Check intermediate outputs** - verify each stage produces valid files before proceeding
5. **Use one-click workflow** for production datasets to ensure consistency

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| NaN in SSL features | Stage 2 reports "nan filtered" | Automatic retry with FP32, check audio quality |
| Missing BERT files | No `.pt` files in `3-bert/` for Chinese | Expected for non-Chinese text; check language codes |
| Empty semantic file | `6-name2semantic.tsv` has only header | Verify `4-cnhubert/` exists and pretrained model loaded |
| Mismatched versions | Training fails with shape mismatch | Ensure same version used for extraction and training |
| Out of memory | CUDA OOM during extraction | Reduce parallel GPU count or use lower batch size |

### File Existence Checks

The codebase includes utility functions for validation:

```python
# From tools/my_utils.py
check_for_existance([inp_text, inp_wav_dir], is_dataset_processing=True)
check_details([inp_text, inp_wav_dir], is_dataset_processing=True)
```

These functions verify:
- Annotation file exists and is readable
- Audio directory exists and contains files
- File paths in annotation file are valid

Sources: [webui.py:784-785](), [webui.py:874-875](), [tools/my_utils.py]()

### Version-Specific Considerations

| Version | Special Requirements | Notes |
|---------|---------------------|-------|
| v1/v2 | Standard pipeline | No special handling |
| v3/v4 | Larger pretrained model (>700MB) | Longer Stage 3 processing time |
| v2Pro | Speaker verification extraction | Requires additional `2-get-sv.py` step |
| v2ProPlus | Same as v2Pro | Enhanced model architecture |

Sources: [GPT_SoVITS/prepare_datasets/3-get-semantic.py:18-28](), [webui.py:910-926]()

---

**Summary**: The dataset preparation workflow transforms raw audio and text into a structured format required for GPT-SoVITS training through three sequential feature extraction stages. The pipeline supports parallel processing, automatic error recovery, and version-specific handling to ensure robust dataset preparation for all model variants.

Sources: [webui.py:776-1130](), [GPT_SoVITS/prepare_datasets/1-get-text.py](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py]()

---

# Page: GPT Model Training

# GPT Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)
- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This page documents the training process for the GPT (Text2Semantic) model, which learns to convert phoneme sequences into semantic token sequences. The GPT model is the first stage of the two-stage TTS system and is trained using the script [GPT_SoVITS/s1_train.py](). 

For information about preparing the training dataset (extracting BERT features, Hubert features, and semantic tokens), see [Dataset Format and Structure](#6.1). For training the second-stage SoVITS acoustic model, see [SoVITS Model Training](#6.3).

The GPT model training process consumes:
- **Input**: Phoneme sequences from `2-name2text.txt` and semantic token sequences from `6-name2semantic.tsv`
- **Output**: Trained GPT checkpoint files (`.ckpt`) saved to version-specific weight directories

---

## Training Configuration Structure

GPT training is controlled by YAML configuration files located at [GPT_SoVITS/configs/s1longer.yaml]() (v1) and [GPT_SoVITS/configs/s1longer-v2.yaml]() (v2+). The configuration is assembled by the WebUI function `open1Bb` in [webui.py:590-675]().

### Configuration Parameters

| Parameter | Location | Description | Default/Range |
|-----------|----------|-------------|---------------|
| `batch_size` | `train.batch_size` | Training batch size per GPU | Auto-calculated based on VRAM |
| `epochs` | `train.epochs` | Total training epochs | User-specified |
| `precision` | `train.precision` | Training precision ("32" or "16") | "16" if GPU supports FP16 |
| `save_every_n_epoch` | `train.save_every_n_epoch` | Checkpoint save frequency | User-specified |
| `if_save_latest` | `train.if_save_latest` | Only keep latest checkpoint | Boolean |
| `if_save_every_weights` | `train.if_save_every_weights` | Save FP16 weights each epoch | Boolean |
| `if_dpo` | `train.if_dpo` | Enable DPO loss for reducing repetitions | Boolean |
| `pretrained_s1` | Top-level | Path to pretrained GPT checkpoint | From `config.py` |
| `train_semantic_path` | Top-level | Path to `6-name2semantic.tsv` | `{exp_dir}/6-name2semantic.tsv` |
| `train_phoneme_path` | Top-level | Path to `2-name2text.txt` | `{exp_dir}/2-name2text.txt` |
| `output_dir` | Top-level | Training logs and checkpoints directory | `{exp_dir}/logs_s1_{version}` |
| `half_weights_save_dir` | `train.half_weights_save_dir` | Directory for FP16 weight saves | Version-specific GPT weights directory |
| `exp_name` | `train.exp_name` | Experiment name for checkpoint naming | User-specified |

Sources: [webui.py:604-627](), [config.py:68-75]()

---

## WebUI Training Invocation Flow

```mermaid
graph TB
    User["User clicks 'Start GPT Training'<br/>in WebUI Tab 1Bb"]
    
    ValidateInputs["Validate inputs<br/>webui.py:open1Bb"]
    
    LoadConfig["Load base config<br/>s1longer.yaml or s1longer-v2.yaml"]
    
    SetParams["Configure parameters:<br/>• batch_size<br/>• epochs<br/>• save_every_n_epoch<br/>• if_dpo<br/>• pretrained_s1"]
    
    SetPaths["Set dataset paths:<br/>• train_semantic_path<br/>• train_phoneme_path<br/>• output_dir"]
    
    SetGPU["Set GPU environment:<br/>_CUDA_VISIBLE_DEVICES<br/>from gpu_numbers"]
    
    SaveTmpConfig["Save temporary config<br/>TEMP/tmp_s1.yaml"]
    
    SpawnProcess["Spawn training process:<br/>python s1_train.py<br/>--config_file tmp_s1.yaml"]
    
    TrainingLoop["Training loop executes<br/>in separate process"]
    
    WaitComplete["WebUI waits for<br/>process completion"]
    
    UpdateDropdown["Update model dropdowns<br/>with new checkpoints"]
    
    User --> ValidateInputs
    ValidateInputs --> LoadConfig
    LoadConfig --> SetParams
    SetParams --> SetPaths
    SetPaths --> SetGPU
    SetGPU --> SaveTmpConfig
    SaveTmpConfig --> SpawnProcess
    SpawnProcess --> TrainingLoop
    TrainingLoop --> WaitComplete
    WaitComplete --> UpdateDropdown
```

**WebUI Training Launch Flow**

Sources: [webui.py:590-675]()

---

## Training Script Architecture

The training process is implemented in [GPT_SoVITS/s1_train.py]() using PyTorch Lightning for distributed training support.

### Main Components

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main(args)<br/>s1_train.py:85"]
    end
    
    subgraph "Configuration"
        LoadYAML["load_yaml_config()<br/>Load YAML configuration"]
        OutputDir["Create output_dir<br/>and ckpt subdirectory"]
    end
    
    subgraph "Training Components"
        Model["Text2SemanticLightningModule<br/>AR/models/t2s_lightning_module.py"]
        DataModule["Text2SemanticDataModule<br/>AR/data/data_module.py"]
        Trainer["PyTorch Lightning Trainer<br/>DDP Strategy"]
    end
    
    subgraph "Checkpoint Management"
        CustomCkpt["my_model_ckpt<br/>Custom ModelCheckpoint<br/>s1_train.py:29"]
        SaveLogic["on_train_epoch_end:<br/>• Save top-k checkpoints<br/>• Optionally save FP16 weights<br/>• Clean old checkpoints if if_save_latest"]
    end
    
    subgraph "Resume Logic"
        FindLatest["get_newest_ckpt()<br/>Find latest checkpoint<br/>in output_dir/ckpt"]
        Resume["Resume from checkpoint<br/>if found"]
    end
    
    Main --> LoadYAML
    LoadYAML --> OutputDir
    OutputDir --> Model
    OutputDir --> DataModule
    Model --> Trainer
    DataModule --> Trainer
    CustomCkpt --> Trainer
    Trainer --> FindLatest
    FindLatest --> Resume
    Resume --> Trainer
    
    Trainer --> SaveLogic
```

**Training Script Component Architecture**

Sources: [GPT_SoVITS/s1_train.py:85-148]()

### Text2SemanticLightningModule

The GPT model is wrapped in a PyTorch Lightning module for simplified distributed training. Key responsibilities:

- **Model initialization**: Creates the GPT transformer model
- **Training step**: Computes cross-entropy loss on semantic token prediction
- **Optional DPO loss**: Reduces repetition in generated sequences when `if_dpo=True`
- **Optimizer configuration**: AdamW optimizer with learning rate scheduling
- **Metric logging**: Tracks top-1, top-3, top-5 accuracy on semantic token prediction

The module loads pretrained weights from `pretrained_s1` if specified in the configuration.

Sources: [GPT_SoVITS/s1_train.py:130](), [webui.py:618]()

---

## Data Loading Pipeline

### Text2SemanticDataModule

The data module handles loading and batching of training data:

```mermaid
graph TB
    subgraph "Input Files"
        Phoneme["2-name2text.txt<br/>Format: name⭾phones⭾word2ph⭾norm_text"]
        Semantic["6-name2semantic.tsv<br/>Format: name⭾semantic_tokens"]
    end
    
    subgraph "Dataset Creation"
        ParseFiles["Parse text files<br/>Extract phoneme and semantic sequences"]
        CreateDataset["Text2SemanticDataset<br/>Pairs phonemes with semantics"]
    end
    
    subgraph "Batching Strategy"
        BucketSampler["Bucket Sampler<br/>Groups similar-length sequences<br/>Minimizes padding"]
        DataLoader["DataLoader<br/>Batch size from config<br/>Multi-worker loading"]
    end
    
    subgraph "Batch Format"
        PhoneIDs["phone_ids: LongTensor<br/>Phoneme sequence IDs"]
        PhoneLens["phone_lens: LongTensor<br/>Actual sequence lengths"]
        SemanticIDs["semantic_ids: LongTensor<br/>Target semantic tokens"]
    end
    
    Phoneme --> ParseFiles
    Semantic --> ParseFiles
    ParseFiles --> CreateDataset
    CreateDataset --> BucketSampler
    BucketSampler --> DataLoader
    DataLoader --> PhoneIDs
    DataLoader --> PhoneLens
    DataLoader --> SemanticIDs
```

**Data Loading Architecture**

The dataset uses a custom bucket sampler to group sequences of similar lengths, reducing padding overhead and improving training efficiency. This is critical because:
- Phoneme sequences vary from ~10 to 500+ tokens
- Semantic sequences can be 50-1500+ tokens
- Excessive padding wastes GPU memory and compute

Sources: [GPT_SoVITS/s1_train.py:132-138]()

---

## Checkpoint Management

The custom `my_model_ckpt` class extends PyTorch Lightning's `ModelCheckpoint` to provide specialized checkpoint handling:

### Checkpoint Saving Behavior

```mermaid
graph TB
    EpochEnd["on_train_epoch_end triggered"]
    
    CheckFreq{"Check:<br/>current_epoch % save_every_n_epoch == 0"}
    
    SaveLatestCheck{"if_save_latest<br/>enabled?"}
    
    ListOldCkpts["List existing checkpoints<br/>in dirpath"]
    
    SaveTopK["Save top-k checkpoint<br/>(standard PyTorch Lightning)"]
    
    CleanOld["Delete old checkpoints<br/>Keep only newest"]
    
    CheckEveryWeights{"if_save_every_weights<br/>enabled?"}
    
    ConvertFP16["Convert model weights to FP16<br/>Create OrderedDict"]
    
    SaveWeights["Save FP16 weights:<br/>{half_weights_save_dir}/{exp_name}-e{epoch}.ckpt"]
    
    End["Continue training"]
    
    EpochEnd --> CheckFreq
    CheckFreq -->|Yes| SaveLatestCheck
    CheckFreq -->|No| End
    
    SaveLatestCheck -->|Yes| ListOldCkpts
    SaveLatestCheck -->|No| SaveTopK
    
    ListOldCkpts --> SaveTopK
    SaveTopK --> CleanOld
    
    CleanOld --> CheckEveryWeights
    SaveTopK --> CheckEveryWeights
    
    CheckEveryWeights -->|Yes| ConvertFP16
    CheckEveryWeights -->|No| End
    
    ConvertFP16 --> SaveWeights
    SaveWeights --> End
```

**Checkpoint Saving Logic**

Sources: [GPT_SoVITS/s1_train.py:46-82]()

### Checkpoint File Structure

GPT checkpoints are saved in two formats:

**1. Full Training Checkpoint (for resuming)**
- Location: `{output_dir}/ckpt/epoch={N}-step={M}.ckpt`
- Contents: Full PyTorch Lightning state including optimizer, scheduler, epoch number
- Precision: Matches training precision (FP16 or FP32)

**2. Inference-Ready Checkpoint (optional)**
- Location: `{half_weights_save_dir}/{exp_name}-e{epoch}.ckpt`
- Created when `if_save_every_weights=True`
- Structure:
  ```python
  {
      "weight": OrderedDict,  # FP16 model weights only
      "config": dict,         # Full training config
      "info": "GPT-e{epoch}"  # Metadata string
  }
  ```

The inference-ready format is used by the WebUI and API for model loading. It excludes optimizer states to reduce file size (~50% smaller).

Sources: [GPT_SoVITS/s1_train.py:62-81](), [process_ckpt.py:26]()

---

## Multi-GPU Training with DDP

The training script supports distributed data parallel (DDP) training across multiple GPUs:

### DDP Configuration

The `Trainer` is configured with:
- **Strategy**: `DDPStrategy` with backend selection:
  - `nccl` on Linux (faster GPU communication)
  - `gloo` on Windows (NCCL not supported)
- **Devices**: `-1` (use all available GPUs) or specific GPU indices
- **use_distributed_sampler**: `False` to use custom bucket sampler

GPU allocation is controlled by the `_CUDA_VISIBLE_DEVICES` environment variable set by the WebUI:

```python
os.environ["_CUDA_VISIBLE_DEVICES"] = str(fix_gpu_numbers(gpu_numbers.replace("-", ",")))
```

Users specify GPU numbers in the WebUI using hyphen-separated indices (e.g., "0-1-2" for GPUs 0, 1, and 2).

Sources: [GPT_SoVITS/s1_train.py:111-128](), [webui.py:630]()

### Checkpoint Saving in DDP

In multi-GPU training, only rank 0 saves inference-ready checkpoints to avoid race conditions:

```python
if os.environ.get("LOCAL_RANK", "0") == "0":
    my_save(to_save_od, checkpoint_path)
```

This ensures a single consistent checkpoint is written even when multiple processes are training simultaneously.

Sources: [GPT_SoVITS/s1_train.py:72]()

---

## DPO Loss for Repetition Reduction

The GPT model can optionally use Direct Preference Optimization (DPO) loss to reduce repetitive generation patterns. This is enabled by setting `if_dpo=True` in the training configuration.

### DPO Implementation

When enabled, DPO loss penalizes the model for generating repetitive semantic token sequences during training. The loss is computed alongside standard cross-entropy loss and helps the model learn to produce more diverse outputs.

This is particularly useful for:
- Reducing stuttering in synthesized speech
- Preventing the model from getting stuck in loops
- Improving the naturalness of generated prosody

The DPO loss implementation is part of the `Text2SemanticLightningModule` training step.

Sources: [webui.py:622](), [GPT_SoVITS/s1_train.py:130]()

---

## Training Execution Methods

### Method 1: WebUI (Recommended)

The most common way to start GPT training is through the main WebUI:

1. Navigate to the "GPT训练" (GPT Training) tab (1Bb)
2. Configure parameters:
   - **Batch Size**: Auto-calculated based on GPU VRAM (editable)
   - **Total Epochs**: Number of training epochs
   - **Experiment Name**: Name from dataset preparation
   - **if_dpo**: Enable DPO loss (checkbox)
   - **Save Settings**: Latest only vs. every N epochs
   - **GPU Selection**: Hyphen-separated GPU indices (e.g., "0-1")
   - **Pretrained Model**: Select from dropdown
3. Click the start button to launch training
4. Monitor progress in the status indicator
5. Stop training early using the stop button if needed

The WebUI handles:
- Configuration file generation
- Process spawning and monitoring
- Checkpoint dropdown updates after training completes

Sources: [webui.py:590-675]()

### Method 2: Direct Script Execution

For advanced users or automated pipelines:

```bash
python GPT_SoVITS/s1_train.py --config_file path/to/config.yaml
```

The YAML configuration file must contain all required parameters. This method is useful for:
- Automated training pipelines
- Custom training configurations
- Integration with experiment tracking systems

Sources: [GPT_SoVITS/s1_train.py:152-171]()

---

## Training Configuration Example

### Typical Configuration Structure

```yaml
train:
  batch_size: 12
  epochs: 15
  save_every_n_epoch: 5
  if_save_latest: false
  if_save_every_weights: true
  if_dpo: true
  precision: "16"
  seed: 1234
  half_weights_save_dir: "GPT_weights_v2"
  exp_name: "my_speaker"

pretrained_s1: "GPT_SoVITS/pretrained_models/gsv-v2final-pretrained/s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt"

train_semantic_path: "logs/my_speaker/6-name2semantic.tsv"
train_phoneme_path: "logs/my_speaker/2-name2text.txt"
output_dir: "logs/my_speaker/logs_s1_v2"

data:
  max_sec: 54
  pad_val: 1024

model:
  # Model architecture parameters
  # (inherited from pretrained checkpoint)
```

Sources: [webui.py:604-634]()

---

## Version-Specific Considerations

### Version Selection

The GPT model version is determined by the selected pretrained model:

| Version | Pretrained Checkpoint | Config File | Notes |
|---------|----------------------|-------------|-------|
| v1 | `s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt` | `s1longer.yaml` | Legacy version |
| v2/v2Pro/v2ProPlus | `s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt` | `s1longer-v2.yaml` | Current recommended version |
| v3 | `s1v3.ckpt` | `s1longer-v2.yaml` | Shares GPT with v2 |
| v4 | `s1v3.ckpt` | `s1longer-v2.yaml` | Shares GPT with v2 |

All recent versions (v2, v2Pro, v2ProPlus, v3, v4) use the same GPT architecture and pretrained weights. The differences are in the SoVITS model (second stage).

Sources: [config.py:21-28](), [webui.py:605]()

---

## Monitoring Training Progress

### TensorBoard Logging

Training metrics are logged to TensorBoard:

```bash
tensorboard --logdir logs/{exp_name}/logs_s1_{version}
```

Logged metrics include:
- **train/loss**: Total training loss (cross-entropy + optional DPO)
- **train/top_1_acc**: Top-1 accuracy on semantic token prediction
- **train/top_3_acc**: Top-3 accuracy (primary checkpoint metric)
- **train/top_5_acc**: Top-5 accuracy
- **train/learning_rate**: Current learning rate

The checkpoint callback monitors `top_3_acc` in `max` mode, saving checkpoints when this metric improves.

Sources: [GPT_SoVITS/s1_train.py:95-107]()

### Console Output

During training, the script outputs:
- Current epoch and step numbers
- Batch processing speed (batches/second)
- Loss values
- Accuracy metrics
- Checkpoint save notifications

Sources: [GPT_SoVITS/s1_train.py:111-147]()

---

## Troubleshooting Common Issues

### Out of Memory Errors

If training fails with CUDA OOM:
1. Reduce `batch_size` in the configuration
2. The WebUI auto-calculates batch size as `min(mem) // 2` for GPT training
3. For manual training, start with batch_size=4 and increase gradually
4. Ensure no other processes are using GPU memory

### Training Not Resuming from Checkpoint

The script uses `get_newest_ckpt()` to find the latest checkpoint. Verify:
- Checkpoints exist in `{output_dir}/ckpt/`
- Checkpoint filenames follow pattern `epoch={N}-step={M}.ckpt`
- No permission issues accessing the checkpoint directory

### Multi-GPU Training Hangs

Common causes:
- Firewall blocking inter-GPU communication (check NCCL ports)
- Mismatched CUDA versions across GPUs
- Windows users should verify `gloo` backend is used (not `nccl`)
- Ensure `MASTER_ADDR="localhost"` is set in environment

Sources: [GPT_SoVITS/s1_train.py:109-122](), [GPT_SoVITS/s1_train.py:140-147]()

---

## Integration with Inference Pipeline

After training completes:

1. **Checkpoint Location**: Inference-ready checkpoints are saved to version-specific directories (e.g., `GPT_weights_v2/`)
2. **Dropdown Update**: WebUI automatically refreshes model selection dropdowns using [config.py:get_weights_names()]()
3. **Model Loading**: Inference code loads checkpoints using [api.py:get_gpt_weights()]()
4. **Version Detection**: Model version is auto-detected from checkpoint metadata

The trained GPT model works in conjunction with a trained SoVITS model (see [SoVITS Model Training](#6.3)) to form the complete TTS pipeline.

Sources: [config.py:86-121](), [api.py:477-491](), [webui.py:648-654]()

---

# Page: SoVITS Model Training

# SoVITS Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/module/data_utils.py](GPT_SoVITS/module/data_utils.py)
- [GPT_SoVITS/module/mel_processing.py](GPT_SoVITS/module/mel_processing.py)
- [GPT_SoVITS/module/models.py](GPT_SoVITS/module/models.py)
- [GPT_SoVITS/onnx_export.py](GPT_SoVITS/onnx_export.py)
- [GPT_SoVITS/prepare_datasets/1-get-text.py](GPT_SoVITS/prepare_datasets/1-get-text.py)
- [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py](GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py)
- [GPT_SoVITS/prepare_datasets/3-get-semantic.py](GPT_SoVITS/prepare_datasets/3-get-semantic.py)
- [GPT_SoVITS/s1_train.py](GPT_SoVITS/s1_train.py)
- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



This page provides comprehensive documentation on training the SoVITS (Synthesizer of Voice using Implicit/Intermediate Token-based Synthesis) component of the GPT-SoVITS system. SoVITS is the second stage in the two-stage TTS system, responsible for converting semantic tokens into high-quality audio while preserving the voice characteristics of a reference audio. For information about training the text-to-semantic model (first stage), see [GPT Training](#5.1).

## 1. Overview of SoVITS Training

SoVITS is a generative voice synthesis model based on the VITS architecture with significant modifications. The training process involves teaching the model to:

1. Convert semantic tokens into mel-spectrograms
2. Generate high-quality audio waveforms from these spectrograms
3. Preserve the voice characteristics from a reference audio sample

There are multiple versions of SoVITS (v1, v2, v3, and v3-LoRA), each with progressive improvements to quality and efficiency.

```mermaid
flowchart LR
    subgraph "SoVITS Training Pipeline"
        Data["Training Data"] --> Prep["Data Preparation"]
        Prep --> Train["SoVITS Training"]
        Train --> Ckpt["Checkpoint"]
        
        subgraph "Training Variants"
            V1["SoVITS V1/V2"]
            V3["SoVITS V3"]
            V3LoRA["SoVITS V3 LoRA"]
        end
        
        Train --- V1 & V3 & V3LoRA
    end
```

Sources: [GPT_SoVITS/s2_train.py](), [GPT_SoVITS/s2_train_v3.py](), [GPT_SoVITS/s2_train_v3_lora.py]()

## 2. SoVITS Model Architecture

The SoVITS model is implemented through the `SynthesizerTrn` class and its variants (`SynthesizerTrnV3` for v3). The model transforms semantic tokens and reference audio into high-quality speech synthesis.

**SoVITS Training Architecture**
```mermaid
flowchart TB
    subgraph "SoVITS Training Forward Pass"
        SSL["ssl (SSL Features)"]
        Spec["spec (Target Spectrogram)"] 
        Text["text (Phoneme Sequence)"]
        SV["sv_emb (Speaker Embedding)"]
        
        SSL --> EncQ["enc_q (PosteriorEncoder)"]
        Spec --> EncQ
        EncQ --> ZQ["z, logs_q (Posterior)"]
        
        Text --> EncP["enc_p (TextEncoder)"] 
        SSL --> EncP
        SV --> EncP
        EncP --> ZP["z_p, m_p, logs_p (Prior)"]
        
        ZQ --> Flow["flow (NormalizingFlow)"]
        SV --> Flow
        Flow --> ZSlice["z_slice"]
        
        ZSlice --> Dec["dec (Generator)"]
        SV --> Dec
        Dec --> YHat["y_hat (Generated Audio)"]
        
        ZP --> KLLoss["kl_loss"]
        ZQ --> KLLoss
        
        YHat --> Disc["net_d (MultiPeriodDiscriminator)"]
        Spec --> Disc
    end
```

Sources: [GPT_SoVITS/s2_train.py:135-155](), [GPT_SoVITS/s2_train.py:381-395]()

### 2.1 Core Components

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `SynthesizerTrn` | Main generator model for v1/v2 | [GPT_SoVITS/s2_train.py:136-149]() |
| `SynthesizerTrnV3` | Enhanced generator for v3 | [GPT_SoVITS/s2_train_v3.py:136-149]() |
| `MultiPeriodDiscriminator` | Adversarial discriminator for realistic audio | [GPT_SoVITS/s2_train.py:151-155]() |
| `TextAudioSpeakerLoader` | Data loader for v1/v2 training | [GPT_SoVITS/s2_train.py:90]() |
| `TextAudioSpeakerLoaderV3` | Data loader for v3 training | [GPT_SoVITS/s2_train_v3.py:90]() |
| `TextAudioSpeakerLoaderV4` | Data loader for v4 training | [GPT_SoVITS/s2_train_v3_lora.py:90]() |

Sources: [GPT_SoVITS/s2_train.py:35-38](), [GPT_SoVITS/s2_train_v3.py:36-38]()

### 2.2 Forward Process

During training, the model follows this process:

1. Extract style embedding (`ge`) from reference audio
2. Process SSL features through the residual vector quantizer
3. The `TextEncoder` processes text and quantized features with the style embedding
4. The `PosteriorEncoder` encodes the target spectrograms
5. The model learns to map from text and quantized features to audio using the flow network
6. The discriminator provides adversarial feedback for realistic audio generation

Sources: [GPT_SoVITS/module/models.py:909-920]()

## 3. Training Process

### 3.1 Training Configuration

SoVITS training is initiated from the WebUI via the `open1Ba` function in [webui.py:489-572](). The configuration process involves:

1. Loading version-specific config files (`s2.json` for v1/v2, `s2v2Pro.json` for v2Pro variants)
2. Updating configuration parameters from WebUI inputs
3. Writing temporary config to `TEMP/tmp_s2.json`
4. Launching the appropriate training script with the config

**Training Configuration Flow**
```mermaid
flowchart TD
    subgraph "SoVITS Training Setup via WebUI"
        WebUI["webui.py open1Ba()"] --> ConfigFile["Load s2.json / s2v2Pro.json"]
        ConfigFile --> UpdateConfig["Update config with WebUI params"]
        UpdateConfig --> BatchSize["batch_size"]
        UpdateConfig --> TotalEpoch["total_epoch"]
        UpdateConfig --> TextLR["text_low_lr_rate"]
        UpdateConfig --> PretrainedPaths["pretrained_s2G, pretrained_s2D"]
        UpdateConfig --> LoRAParams["lora_rank (v3/v4 only)"]
        UpdateConfig --> GradCkpt["grad_ckpt (v3/v4 only)"]
        
        UpdateConfig --> WriteTemp["Write TEMP/tmp_s2.json"]
        WriteTemp --> SelectScript{"Version?"}
        SelectScript --> |"v1/v2/v2Pro"| S2Train["s2_train.py"]
        SelectScript --> |"v3/v4"| S2TrainV3["s2_train_v3_lora.py"]
        
        S2Train --> SpawnProcess["Popen training subprocess"]
        S2TrainV3 --> SpawnProcess
    end
```

Sources: [webui.py:489-544](), [config.py:12-19]()

### 3.2 Training Data Pipeline

The training data is loaded and processed through version-specific loader classes. The system expects preprocessed data in the experiment directory structure:

**Required Directory Structure:**
```
logs/{exp_name}/
├── 2-name2text.txt        # Phoneme sequences
├── 3-bert/*.pt            # BERT features (Chinese only)
├── 4-cnhubert/*.pt        # SSL features from CNHubert
├── 5-wav32k/*.wav         # Resampled audio at 32kHz
└── 5.1-sv/*.pt            # Speaker verification embeddings (v2Pro only)
```

**Training Data Pipeline**
```mermaid
flowchart LR
    subgraph "Data Loading by Version"
        ExpDir["logs/exp_name/"] --> V1V2Loader["TextAudioSpeakerLoader"]
        ExpDir --> V2ProLoader["TextAudioSpeakerLoader(is_v2Pro=True)"]
        ExpDir --> V3Loader["TextAudioSpeakerLoaderV3"]
        ExpDir --> V4Loader["TextAudioSpeakerLoaderV4"]
        
        V1V2Loader --> CheckFiles1["Check paths: 2-name2text.txt, 4-cnhubert, 5-wav32k"]
        V2ProLoader --> CheckFiles2["+ 5.1-sv for speaker vectors"]
        V3Loader --> CheckFiles3["Load mel spectrograms (24kHz)"]
        V4Loader --> CheckFiles4["Load mel spectrograms (32kHz)"]
        
        CheckFiles1 & CheckFiles2 & CheckFiles3 & CheckFiles4 --> Collate["TextAudioSpeakerCollate"]
        Collate --> BatchOutput["Batch: ssl_padded, spec_padded, wav_padded, text_padded"]
    end
```

Sources: [GPT_SoVITS/module/data_utils.py:17-156](), [GPT_SoVITS/module/data_utils.py:279-438](), [GPT_SoVITS/module/data_utils.py:517-699]()

### 3.3 Training Loop and Loss Functions

Training differs significantly between versions:

**V1/V2/V2Pro Training (GAN-based):**
- Uses adversarial training with discriminator
- Multiple loss components: mel loss, KL loss, discriminator/generator losses
- Two-phase updates: discriminator first, then generator

**V3/V4 Training (CFM-based):**
- Uses Conditional Flow Matching (CFM) loss only
- No discriminator training
- Single-phase updates

**SoVITS V1/V2 Training Loop**
```mermaid
flowchart TD
    subgraph "GAN-based Training (v1/v2/v2Pro)"
        Batch["Batch: ssl, spec, wav, text"] --> GetAudioText["get_audio_text_speaker_pair()"]
        GetAudioText --> ForwardG["net_g.infer()"]
        
        ForwardG --> OutputG["o, ids_slice, x_mask, y_mask, z, z_p, m_p, logs_p, m_q, logs_q"]
        
        OutputG --> SliceSegments["commons.slice_segments()"]
        SliceSegments --> YHatSlice["y_hat from sliced segments"]
        
        YHatSlice --> MelSpec["mel_spectrogram_torch()"]
        MelSpec --> MelLoss["F.l1_loss * c_mel"]
        
        YHatSlice --> DiscPhase["Discriminator Phase"]
        DiscPhase --> NetD["net_d(y, y_hat.detach())"]
        NetD --> DiscLoss["discriminator_loss()"]
        DiscLoss --> UpdateD["optim_d.zero_grad() + backward() + step()"]
        
        UpdateD --> GenPhase["Generator Phase"]
        GenPhase --> NetDGen["net_d(y, y_hat)"]
        NetDGen --> GenLoss["generator_loss() + feature_loss()"]
        
        GenLoss --> KLLoss["kl_loss(z_p, logs_q, m_p, logs_p, z_mask) * c_kl"]
        MelLoss --> TotalLoss["loss_gen_all"]
        KLLoss --> TotalLoss
        TotalLoss --> UpdateG["optim_g.zero_grad() + scaler.scale().backward() + step()"]
    end
```

**SoVITS V3/V4 Training Loop**
```mermaid
flowchart TD
    subgraph "CFM-based Training (v3/v4)"
        Batch["Batch: ssl, spec, mel, text"] --> GetPair["get_audio_text_speaker_pair()"]
        GetPair --> ForwardG["net_g.infer()"]
        
        ForwardG --> CFMOutput["pred_mel"]
        CFMOutput --> CFMLoss["F.mse_loss(pred_mel, mel_target)"]
        
        CFMLoss --> ScalerBackward["scaler.scale(loss).backward()"]
        ScalerBackward --> UpdateG["optim_g.zero_grad() + scaler.step() + scaler.update()"]
        
        UpdateG --> NoDiscriminator["No discriminator training"]
    end
```

Sources: [GPT_SoVITS/module/data_utils.py:109-134](), [webui.py:541-544]()

## 4. Model Versions

SoVITS has several versions with different architectures and training approaches:

### 4.1 Version Comparison

| Version | Model Class | Data Loader | Loss Function | Training Script |
|---------|-------------|-------------|---------------|----------------|
| V1/V2 | `SynthesizerTrn` | `TextAudioSpeakerLoader` | GAN + Mel + KL losses | `s2_train.py` |
| V2Pro/V2ProPlus | `SynthesizerTrn` | `TextAudioSpeakerLoader` | GAN + Mel + KL + SV losses | `s2_train.py` |
| V3 | `SynthesizerTrnV3` | `TextAudioSpeakerLoaderV3` | CFM loss only | `s2_train_v3.py` |
| V4 | `SynthesizerTrnV3` | `TextAudioSpeakerLoaderV4` | CFM loss only | `s2_train_v3_lora.py` |
| V3/V4 LoRA | `get_peft_model()` applied to CFM module | Version-specific loaders | CFM loss with LoRA | `s2_train_v3_lora.py` |

Sources: [GPT_SoVITS/s2_train.py:136](), [GPT_SoVITS/s2_train_v3.py:136](), [GPT_SoVITS/s2_train_v3_lora.py:166-196]()

### 4.2 V3/V4 LoRA Implementation

For v3 and v4 models, LoRA (Low-Rank Adaptation) can be applied to reduce memory requirements during fine-tuning. The implementation uses the `peft` library to add trainable low-rank matrices to specific modules.

**V3/V4 LoRA Configuration:**
```json
{
  "train": {
    "lora_rank": 8,  // Typical values: 4, 8, 16
    "grad_ckpt": true  // Enable gradient checkpointing
  }
}
```

**LoRA Implementation Flow** 
```mermaid
flowchart LR
    subgraph "LoRA Setup in s2_train_v3_lora.py"
        Config["hps.train.lora_rank"] --> CheckRank{"lora_rank > 0?"}
        CheckRank --> |"Yes"| CreateConfig["LoraConfig()"]
        CreateConfig --> TargetModules["target_modules: to_k, to_q, to_v, to_out.0"]
        CreateConfig --> RankAlpha["r=lora_rank, lora_alpha=lora_rank"]
        CreateConfig --> InitWeights["init_lora_weights=True"]
        
        InitWeights --> ApplyPEFT["get_peft_model(net_g.cfm, lora_config)"]
        ApplyPEFT --> FreezeBase["Freeze base model parameters"]
        FreezeBase --> TrainAdapters["Train only LoRA adapters"]
        
        CheckRank --> |"No"| FullFineTune["Full model fine-tuning"]
    end
```

**Memory Benefits:**
- V3 full training: ~14GB VRAM
- V3 LoRA training: ~8GB VRAM
- Significantly faster training with similar quality

Sources: [webui.py:532](), [config.py:15-16]()

## 5. Training Parameters and Hyperparameters

### 5.1 Important Training Hyperparameters

Parameters are configured via WebUI or directly in config JSON files:

| Parameter | Description | Typical Value | WebUI Control | Config Location |
|-----------|-------------|---------------|---------------|-----------------|
| `batch_size` | Training batch size | 6-12 (v1/v2), 2-4 (v3/v4) | Yes | [webui.py:522]() |
| `epochs` | Total training epochs | 8 (v1/v2), 2 (v3/v4) | Yes | [webui.py:523]() |
| `text_low_lr_rate` | Text encoder learning rate multiplier | 0.4 | Yes | [webui.py:524]() |
| `if_save_latest` | Keep only latest checkpoint | True/False | Yes | [webui.py:527]() |
| `if_save_every_weights` | Save inference weights each epoch | True/False | Yes | [webui.py:528]() |
| `save_every_epoch` | Checkpoint save frequency | 4 (v1/v2), 1 (v3/v4) | Yes | [webui.py:529]() |
| `gpu_numbers` | GPU devices to use | "0" or "0,1,2" | Yes | [webui.py:530]() |
| `pretrained_s2G` | Generator pretrained weights | Version-specific path | Yes | [webui.py:525]() |
| `pretrained_s2D` | Discriminator pretrained weights | Version-specific path | Yes | [webui.py:526]() |
| `grad_ckpt` | Enable gradient checkpointing | True (v3/v4) | Yes | [webui.py:531]() |
| `lora_rank` | LoRA rank for v3/v4 | 8 | Yes | [webui.py:532]() |

**Default Value Logic:**
```python
# From webui.py set_default()
if version not in v3v4set:  # v1, v2, v2Pro
    default_sovits_epoch = 8
    default_sovits_save_every_epoch = 4
    max_sovits_epoch = 25
else:  # v3, v4
    default_sovits_epoch = 2
    default_sovits_save_every_epoch = 1
    max_sovits_epoch = 16
```

Sources: [webui.py:123-133](), [webui.py:489-544](), [config.py:12-28]()

### 5.2 Model Architecture Parameters

| Parameter | Description | Typical Value | File Location |
|-----------|-------------|---------------|--------------|
| `inter_channels` | Intermediate channels in the model | 192 | `configs/s2.json` |
| `hidden_channels` | Hidden channels in the model | 192 | `configs/s2.json` |
| `filter_channels` | Filter channels in the model | 768 | `configs/s2.json` |
| `n_heads` | Number of attention heads | 2 | `configs/s2.json` |
| `n_layers` | Number of layers in the model | 6 | `configs/s2.json` |
| `kernel_size` | Kernel size for convolutions | 3 | `configs/s2.json` |
| `p_dropout` | Dropout probability | 0.1 | `configs/s2.json` |
| `gin_channels` | Global conditioning channels | 512 | `configs/s2.json` |
| `semantic_frame_rate` | Frame rate for semantic tokens | "25hz" | `configs/s2.json` |
| `freeze_quantizer` | Whether to freeze the quantizer | true | `configs/s2.json` |

Sources: [GPT_SoVITS/configs/s2.json](), [GPT_SoVITS/module/models.py:794-838]()

## 6. Checkpoint Management

### 6.1 Checkpoint Saving Strategy

The training process saves two types of checkpoints controlled by WebUI parameters:

**Checkpoint Types:**
1. **Training Checkpoints** (in `logs_s2_{version}/`):
   - Contains full training state for resuming
   - Includes optimizer state, learning rate, iteration count
   - Managed by `if_save_latest` parameter

2. **Inference Weights** (in `SoVITS_weights_v*/`):
   - Optimized for inference (half precision)
   - No optimizer state
   - Named: `{exp_name}_e{epoch}_s{step}.pth`
   - Managed by `if_save_every_weights` parameter

**Checkpoint Saving Flow**
```mermaid
flowchart TD
    subgraph "Checkpoint Management in webui.py"
        TrainConfig["Training Config"] --> IfSaveLatest{"if_save_latest?"}
        TrainConfig --> IfSaveEvery{"if_save_every_weights?"}
        TrainConfig --> SaveEvery["save_every_epoch"]
        
        IfSaveLatest --> |"True"| KeepOne["Keep only latest checkpoint"]
        IfSaveLatest --> |"False"| KeepAll["Keep all checkpoints"]
        
        IfSaveEvery --> |"True"| SaveInference["Save to SoVITS_weights_v*/"]
        SaveInference --> HalfPrecision["Convert to FP16"]
        SaveInference --> AddConfig["Include config + info"]
        SaveInference --> OutputPath["{exp_name}_e{epoch}_s{step}.pth"]
        
        IfSaveEvery --> |"False"| NoInference["No inference weights"]
        
        SaveEvery --> CheckEpoch["Check: epoch % save_every_epoch == 0"]
        CheckEpoch --> SaveTraining["Save training checkpoint"]
    end
```

**Version-Specific Save Directories:**
```python
# From config.py
SoVITS_weight_version2root = {
    "v1": "SoVITS_weights",
    "v2": "SoVITS_weights_v2",
    "v3": "SoVITS_weights_v3",
    "v4": "SoVITS_weights_v4",
    "v2Pro": "SoVITS_weights_v2Pro",
    "v2ProPlus": "SoVITS_weights_v2ProPlus",
}
```

Sources: [webui.py:527-529](), [webui.py:535](), [config.py:60-67]()

### 6.2 Loading Checkpoints for Resuming Training

When starting training, the system attempts to:

1. Load the latest checkpoint if available (for resuming)
2. If no checkpoint exists, load a pretrained model if specified
3. Otherwise, start from scratch

Sources: [GPT_SoVITS/s2_train.py:206-263](), [GPT_SoVITS/utils.py:23-60]()

### 6.3 Checkpoint Version Detection

Version detection is handled automatically when loading checkpoints for inference. The system uses multiple strategies to identify the model version.

**Checkpoint Format Detection Strategy**
```mermaid
flowchart TD
    subgraph "Version Detection in process_ckpt.py"
        LoadCkpt["Load Checkpoint File"] --> CheckFormat{"Check Format"}
        
        CheckFormat --> |"Has 'weight' key"| NewFormat["New format with metadata"]
        NewFormat --> ReadHeader["Check file header bytes"]
        
        CheckFormat --> |"No 'weight' key"| OldFormat["Legacy format"]
        OldFormat --> FileSize["Check file size"]
        FileSize --> SizeRanges["Size-based detection"]
        SizeRanges --> V1V2Legacy["v1 or v2 (legacy)"]
        
        ReadHeader --> HeaderMap{"Header byte?"}
        HeaderMap --> |"PK"| ZipFormat["ZIP format (legacy)"]
        HeaderMap --> |"80 00"| V1["version=v1"]
        HeaderMap --> |"80 01"| V2["version=v2"]
        HeaderMap --> |"80 02"| V3["version=v3"]
        HeaderMap --> |"80 03"| V3LoRA["version=v3, if_lora=True"]
        HeaderMap --> |"80 04"| V4LoRA["version=v4, if_lora=True"]
        HeaderMap --> |"80 05"| V2Pro["version=v2Pro"]
        HeaderMap --> |"80 06"| V2ProPlus["version=v2ProPlus"]
        
        ZipFormat --> SizeCheck["File size heuristics"]
    end
```

**Usage in Inference:**
```python
# From api.py get_sovits_weights()
version, model_version, if_lora_v3 = get_sovits_version_from_path_fast(sovits_path)
```

Sources: [api.py:389]()

## 7. Practical Training Guide

### 7.1 Training Execution via WebUI

The recommended way to train SoVITS is through the WebUI, which handles all configuration and subprocess management:

**Training Tab Workflow:**

1. **Navigate to Training Tab** in WebUI (port 9874)

2. **Configure Experiment:**
   - Set experiment name (matches dataset directory in `logs/`)
   - Select model version (v2, v3, v4, v2Pro, v2ProPlus)
   - Choose pretrained model paths

3. **Set Training Parameters:**
   - Batch size (auto-calculated based on GPU memory)
   - Total epochs
   - Text low learning rate
   - Save options (latest only, every weights)
   - GPU selection

4. **Start Training:**
   - Click "Train SoVITS Model" button
   - Training subprocess starts via `open1Ba()` function
   - Progress shown in status output

**Training Process Flow:**
```mermaid
flowchart TD
    subgraph "WebUI Training Execution"
        ClickButton["Click Train SoVITS Button"] --> open1Ba["webui.py open1Ba()"]
        open1Ba --> CheckRunning{"p_train_SoVITS?"}
        CheckRunning --> |"Already running"| ShowOccupy["Show 'occupy' status"]
        CheckRunning --> |"None"| PrepareConfig["Prepare config"]
        
        PrepareConfig --> LoadBase["Load s2.json / s2v2Pro.json"]
        LoadBase --> UpdateParams["Update with WebUI params"]
        UpdateParams --> WriteTmp["Write TEMP/tmp_s2.json"]
        
        WriteTmp --> SelectScript{"Version?"}
        SelectScript --> |"v1/v2/v2Pro/v2ProPlus"| CmdV1V2["s2_train.py --config tmp_s2.json"]
        SelectScript --> |"v3/v4"| CmdV3V4["s2_train_v3_lora.py --config tmp_s2.json"]
        
        CmdV1V2 & CmdV3V4 --> PopenCmd["Popen(cmd, shell=True)"]
        PopenCmd --> WaitComplete["p_train_SoVITS.wait()"]
        WaitComplete --> UpdateDropdowns["change_choices() - refresh model lists"]
        UpdateDropdowns --> ShowFinish["Show 'finish' status"]
    end
```

Sources: [webui.py:489-572](), [webui.py:541-544]()

### 7.2 Direct Script Execution

For advanced users or automation, training can be started directly:

```bash
# Set version environment variable
export version="v2Pro"

# Prepare config in TEMP/tmp_s2.json with required fields

# Run training (v1/v2/v2Pro)
python GPT_SoVITS/s2_train.py --config TEMP/tmp_s2.json

# Run training (v3/v4 with LoRA)
python GPT_SoVITS/s2_train_v3_lora.py --config TEMP/tmp_s2.json
```

Sources: [webui.py:4](), [webui.py:541-544]()

### 7.3 Selecting the Appropriate Version

| Use Case | Recommended Version | VRAM Required | Training Time | Quality |
|----------|---------------------|---------------|---------------|---------|
| Best quality, sufficient compute | v4 | 14GB+ | Longest | Highest (48kHz, no artifacts) |
| Good quality, moderate compute | v3 | 12GB+ | Long | High (24kHz, some artifacts) |
| Fine-tuning existing model | v3/v4 LoRA | 8GB | Short | High (parameter efficient) |
| Enhanced speaker similarity | v2Pro/v2ProPlus | 10GB | Moderate | Very good + speaker verification |
| Stable baseline | v2 | 8-10GB | Moderate | Good |
| Resource-constrained | v2 | 8GB | Moderate | Good |

**Version Selection Guide:**
```mermaid
flowchart TD
    Start["Choose SoVITS Version"] --> DataSize{"Dataset size?"}
    DataSize --> |"< 5 min"| LoRA["Use LoRA (v3/v4)"]
    DataSize --> |"5-15 min"| QualityCheck{"Priority?"}
    DataSize --> |"> 15 min"| FullTrain["Full training possible"]
    
    QualityCheck --> |"Speed"| V2["v2 or v2Pro"]
    QualityCheck --> |"Quality"| V3V4["v3 or v4"]
    
    FullTrain --> ResourceCheck{"VRAM available?"}
    ResourceCheck --> |"< 12GB"| V2Pro["v2Pro (with speaker verification)"]
    ResourceCheck --> |"12-16GB"| V3Choice["v3 (24kHz)"]
    ResourceCheck --> |"> 16GB"| V4Choice["v4 (48kHz, best quality)"]
```

Sources: [webui.py:101](), [webui.py:123-133](), [config.py:12-28]()

### 7.4 Training Time Estimates

**Approximate Training Duration:**
- Depends on dataset size, GPU hardware, and batch size
- Default epochs: 8 (v1/v2), 2 (v3/v4)
- Each epoch processes entire dataset once

**Example Timing (RTX 3090, 10min dataset):**
- v2: ~30-60 minutes for 8 epochs
- v3: ~40-80 minutes for 2 epochs  
- v4: ~50-100 minutes for 2 epochs
- v3/v4 LoRA: ~20-40 minutes for 2 epochs

**Monitoring Progress:**
- Watch terminal output for loss values
- Check TensorBoard logs in `logs/{exp_name}/logs_s2_{version}/`
- WebUI status updates show training/finish state

Sources: [webui.py:123-133]()

## 8. Troubleshooting

Common issues and their solutions:

1. **Out of Memory (OOM) errors**:
   - Reduce batch size
   - Enable gradient checkpointing with `grad_ckpt: true`
   - Use V3-LoRA instead of full V3 training
   
2. **Training instability**:
   - Lower learning rate
   - Adjust loss weights (`c_mel`, `c_kl`)
   - Check data quality
   
3. **Poor synthesis quality**:
   - Ensure dataset has consistent voice characteristics
   - Train for more epochs
   - Check SSL feature quality
   - Verify phoneme alignment accuracy

4. **Slow training**:
   - Enable mixed precision with `fp16_run: true`
   - Use DDP for multi-GPU training
   - Optimize dataloader with appropriate `num_workers`

Sources: [GPT_SoVITS/s2_train.py:282](), [GPT_SoVITS/configs/s2.json]()

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [api_v2.py](api_v2.py)
- [tools/assets.py](tools/assets.py)

</details>



This page documents the inference and deployment mechanisms in GPT-SoVITS, covering how trained models are loaded and used to generate speech. This includes the TTS pipeline architecture, available user interfaces (WebUI and REST API), streaming modes, and deployment considerations.

For information about training models, see [Model Training](#6). For dataset preparation before training, see [Data Preparation](#5).

## Overview of Inference Architecture

GPT-SoVITS provides multiple inference interfaces that all utilize a unified `TTS` class as the core synthesis engine. The system supports real-time synthesis, batch processing, and multiple streaming modes for low-latency applications.

```mermaid
graph TB
    subgraph "User Interfaces"
        WebUI["inference_webui.py<br/>Full-featured Gradio Interface<br/>Port 9872"]
        WebUIFast["inference_webui_fast.py<br/>Optimized Gradio Interface<br/>Uses TTS class"]
        API["api_v2.py<br/>REST API<br/>Port 9880"]
        Batch["batch_inference.py<br/>Batch Processing"]
    end
    
    subgraph "Core Inference Engine"
        TTSClass["TTS class<br/>TTS_infer_pack/TTS.py"]
        TTSConfig["TTS_Config<br/>Configuration Management"]
    end
    
    subgraph "Model Components"
        T2S["Text2SemanticLightningModule<br/>GPT Model<br/>Semantic Token Generation"]
        VITS["SynthesizerTrn/V3<br/>SoVITS Model<br/>Audio Synthesis"]
        BERT["AutoModelForMaskedLM<br/>Chinese BERT<br/>Contextual Features"]
        CNHubert["CNHubert<br/>SSL Feature Extractor"]
        Vocoder["BigVGAN/HiFiGAN<br/>v3/v4 Only<br/>Mel to Waveform"]
    end
    
    subgraph "Model Management"
        ProcessCkpt["process_ckpt.py<br/>Version Detection<br/>Model Loading"]
        ConfigFile["tts_infer.yaml<br/>Device/Path/Version"]
    end
    
    WebUI --> TTSClass
    WebUIFast --> TTSClass
    API --> TTSClass
    Batch --> TTSClass
    
    TTSClass --> TTSConfig
    TTSClass --> T2S
    TTSClass --> VITS
    TTSClass --> BERT
    TTSClass --> CNHubert
    TTSClass --> Vocoder
    
    TTSConfig --> ConfigFile
    TTSClass --> ProcessCkpt
    ProcessCkpt --> T2S
    ProcessCkpt --> VITS
```

**Sources:** [GPT_SoVITS/inference_webui.py:1-100](), [GPT_SoVITS/inference_webui_fast.py:1-144](), [GPT_SoVITS/TTS_infer_pack/TTS.py:421-466](), [api_v2.py:1-152]()

## Inference Interfaces

### Gradio WebUI Interfaces

GPT-SoVITS provides two Gradio-based web interfaces for interactive inference:

#### inference_webui.py - Legacy Interface

The original WebUI implements inference logic directly without using the `TTS` class. It manages model loading, text processing, and audio synthesis within the same file.

**Key Functions:**
- `change_sovits_weights()` - Loads SoVITS model and detects version
- `change_gpt_weights()` - Loads GPT model
- `get_tts_wav()` - Main synthesis function

**Model Loading:**
```
inference_webui.py:229-368 - change_sovits_weights()
  ├─ Detects model version via get_sovits_version_from_path_fast()
  ├─ Loads SynthesizerTrn (v1/v2/v2Pro) or SynthesizerTrnV3 (v3/v4)
  ├─ Handles LoRA weights for v3/v4
  └─ Initializes vocoder (BigVGAN for v3, HiFiGAN for v4)

inference_webui.py:376-398 - change_gpt_weights()
  └─ Loads Text2SemanticLightningModule
```

#### inference_webui_fast.py - Optimized Interface

The optimized WebUI uses the `TTS` class for better code organization and maintainability. It provides the same user interface but with cleaner separation of concerns.

**Initialization:**
```python
# Lines 125-147
tts_config = TTS_Config("GPT_SoVITS/configs/tts_infer.yaml")
tts_config.device = device
tts_config.is_half = is_half
tts_pipeline = TTS(tts_config)
```

**Inference Function:**
```
inference_webui_fast.py:150-202 - inference()
  ├─ Constructs input dictionary
  ├─ Calls tts_pipeline.run(inputs)
  └─ Yields audio chunks
```

**Sources:** [GPT_SoVITS/inference_webui.py:229-398](), [GPT_SoVITS/inference_webui.py:751-1002](), [GPT_SoVITS/inference_webui_fast.py:125-202]()

### REST API

The REST API (`api_v2.py`) provides programmatic access to inference capabilities, supporting both standard and streaming responses.

```mermaid
graph LR
    subgraph "API Endpoints"
        TTS["/tts<br/>POST/GET<br/>Synthesis"]
        Control["/control<br/>Restart/Exit"]
        SetGPT["/set_gpt_weights<br/>Switch GPT Model"]
        SetSoVITS["/set_sovits_weights<br/>Switch SoVITS Model"]
    end
    
    subgraph "Request Processing"
        Validate["check_params()<br/>Validate inputs"]
        Handle["tts_handle()<br/>Process request"]
    end
    
    subgraph "Response Modes"
        Complete["Complete Audio<br/>streaming_mode=0/False"]
        Fragment["Fragment Streaming<br/>streaming_mode=1/True"]
        Semantic["Semantic Streaming<br/>streaming_mode=2"]
        Fast["Fast Streaming<br/>streaming_mode=3"]
    end
    
    TTS --> Validate
    Validate --> Handle
    Handle --> Complete
    Handle --> Fragment
    Handle --> Semantic
    Handle --> Fast
```

**Endpoint Details:**

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/tts` | POST/GET | Synthesize speech | text, text_lang, ref_audio_path, streaming_mode |
| `/control` | POST/GET | Control server | command: restart/exit |
| `/set_gpt_weights` | GET | Switch GPT model | weights_path |
| `/set_sovits_weights` | GET | Switch SoVITS model | weights_path |

**Request Model:**
```
api_v2.py:154-178 - TTS_Request class
  ├─ text: str - Text to synthesize
  ├─ text_lang: str - Language code
  ├─ ref_audio_path: str - Reference audio
  ├─ prompt_text: str - Reference transcript
  ├─ streaming_mode: Union[bool, int] - Response mode
  ├─ top_k/top_p/temperature - Sampling parameters
  └─ sample_steps: int - CFM steps (v3/v4)
```

**Streaming Mode Values:**
- `0` or `False` - Disabled, return complete audio
- `1` or `True` - Best quality, stream by text fragments
- `2` - Medium quality, stream by semantic chunks
- `3` - Lowest quality, fastest response, fixed-length chunks

**Sources:** [api_v2.py:154-178](), [api_v2.py:345-424](), [api_v2.py:297-343]()

## TTS Pipeline Architecture

The `TTS` class in `TTS_infer_pack/TTS.py` is the core inference engine, orchestrating all components from text processing to audio generation.

```mermaid
graph TB
    subgraph "TTS Class Initialization"
        Init["TTS.__init__()"]
        InitModels["_init_models()"]
        InitT2S["init_t2s_weights()"]
        InitVITS["init_vits_weights()"]
        InitBERT["init_bert_weights()"]
        InitCNH["init_cnhuhbert_weights()"]
        InitVocoder["init_vocoder()<br/>v3/v4 only"]
    end
    
    subgraph "Runtime Components"
        TextProc["TextPreprocessor<br/>G2P + BERT extraction"]
        PromptCache["prompt_cache dict<br/>Reference audio caching"]
        StopFlag["stop_flag<br/>Early termination"]
    end
    
    subgraph "Inference Methods"
        Run["run()<br/>Main entry point"]
        RunBatch["_run_batch()<br/>Batch processing"]
        InferSem["_infer_semantic()<br/>GPT generation"]
        SynthAudio["_synth_audio()<br/>SoVITS synthesis"]
    end
    
    Init --> InitModels
    InitModels --> InitT2S
    InitModels --> InitVITS
    InitModels --> InitBERT
    InitModels --> InitCNH
    InitModels --> InitVocoder
    
    Init --> TextProc
    Init --> PromptCache
    Init --> StopFlag
    
    Run --> RunBatch
    RunBatch --> InferSem
    InferSem --> SynthAudio
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:421-466](), [GPT_SoVITS/TTS_infer_pack/TTS.py:467-475]()

### TTS Class Structure

**Core Attributes:**
```
TTS_infer_pack/TTS.py:421-466 - TTS class initialization
  ├─ configs: TTS_Config - Configuration object
  ├─ t2s_model: Text2SemanticLightningModule - GPT model
  ├─ vits_model: Union[SynthesizerTrn, SynthesizerTrnV3] - SoVITS model
  ├─ bert_model: AutoModelForMaskedLM - BERT for Chinese
  ├─ cnhuhbert_model: CNHubert - SSL features
  ├─ vocoder: Union[BigVGAN, Generator] - v3/v4 vocoder
  ├─ sr_model: AP_BWE - Super-resolution (optional)
  ├─ sv_model: SV - Speaker verification (v2Pro)
  ├─ text_preprocessor: TextPreprocessor - Text processing
  ├─ prompt_cache: dict - Reference audio cache
  └─ precision: torch.dtype - FP16 or FP32
```

**Model Initialization Sequence:**
```
TTS_infer_pack/TTS.py:467-475 - _init_models()
  1. init_t2s_weights() - Load GPT checkpoint
  2. init_vits_weights() - Load SoVITS, detect version, init vocoder
  3. init_bert_weights() - Load BERT tokenizer and model
  4. init_cnhuhbert_weights() - Load CNHubert SSL model
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:421-466](), [GPT_SoVITS/TTS_infer_pack/TTS.py:467-475](), [GPT_SoVITS/TTS_infer_pack/TTS.py:594-609]()

### Configuration Management

The `TTS_Config` class manages all configuration parameters, including model paths, device settings, and version-specific defaults.

**Configuration File Structure:**
```yaml
# configs/tts_infer.yaml
custom:                    # User configuration (highest priority)
  device: cuda
  is_half: true
  version: v2
  t2s_weights_path: GPT_SoVITS/pretrained_models/...
  vits_weights_path: GPT_SoVITS/pretrained_models/...
  
v1/v2/v3/v4/v2Pro/v2ProPlus:  # Default configurations per version
  device: cpu
  is_half: false
  t2s_weights_path: ...
  vits_weights_path: ...
```

**Configuration Priority:**
```
TTS_infer_pack/TTS.py:299-354 - TTS_Config.__init__()
  1. Load from YAML file (if exists)
  2. Merge with default_configs
  3. Use "custom" section if present, else fall back to version default
  4. Validate device (CPU if CUDA unavailable)
  5. Validate is_half (False if CPU)
  6. Check model file existence, fall back to defaults
```

**Sources:** [GPT_SoVITS/configs/tts_infer.yaml:1-57](), [GPT_SoVITS/TTS_infer_pack/TTS.py:217-419]()

## Inference Process Flow

The complete inference pipeline from text input to audio output involves multiple processing stages.

```mermaid
graph TD
    Input["User Input<br/>text, ref_audio, prompt_text"]
    
    subgraph "Reference Audio Processing"
        LoadRef["Load & Resample to 16kHz<br/>_set_ref_audio()"]
        ExtractSSL["CNHubert SSL Features<br/>768-dim embeddings"]
        VQEncode["VQ Encode<br/>vits_model.extract_latent()<br/>→ prompt_semantic codes"]
        CacheRef["Cache in prompt_cache"]
    end
    
    subgraph "Text Processing"
        SplitText["Split by Language<br/>LangSegmenter"]
        G2P["G2P Conversion<br/>TextPreprocessor"]
        BERTFeat["BERT Features<br/>Chinese only, 1024-dim"]
        Phones["Phoneme IDs<br/>cleaned_text_to_sequence()"]
    end
    
    subgraph "GPT Semantic Generation"
        ConcatInput["Concatenate<br/>phones + BERT + prompt_semantic"]
        T2SInfer["t2s_model.infer_panel()<br/>Autoregressive generation"]
        Sampling["Top-k/Top-p/Temperature<br/>Repetition penalty"]
        PredSem["Predicted semantic codes"]
    end
    
    subgraph "SoVITS Audio Synthesis"
        VersionCheck{"Model<br/>Version?"}
        V1V2["v1/v2: vq_model.decode()<br/>Direct waveform<br/>32kHz"]
        V2Pro["v2Pro: decode() + SV<br/>Speaker verification<br/>32kHz"]
        V3["v3: CFM + BigVGAN<br/>Mel generation<br/>24kHz vocoder"]
        V4["v4: CFM + HiFiGAN<br/>Mel generation<br/>48kHz vocoder"]
    end
    
    subgraph "Post-processing"
        SpeedAdj["Speed Adjustment<br/>ffmpeg atempo"]
        SuperRes["Super-resolution<br/>24kHz → 48kHz<br/>v3 optional"]
        Concat["Concatenate Segments<br/>Add pause intervals"]
    end
    
    Output["Output Audio<br/>WAV/OGG/AAC"]
    
    Input --> LoadRef
    Input --> SplitText
    
    LoadRef --> ExtractSSL
    ExtractSSL --> VQEncode
    VQEncode --> CacheRef
    
    SplitText --> G2P
    G2P --> BERTFeat
    G2P --> Phones
    
    Phones --> ConcatInput
    BERTFeat --> ConcatInput
    CacheRef --> ConcatInput
    
    ConcatInput --> T2SInfer
    T2SInfer --> Sampling
    Sampling --> PredSem
    
    PredSem --> VersionCheck
    VersionCheck -->|v1/v2| V1V2
    VersionCheck -->|v2Pro/Plus| V2Pro
    VersionCheck -->|v3| V3
    VersionCheck -->|v4| V4
    
    V1V2 --> SpeedAdj
    V2Pro --> SpeedAdj
    V3 --> SpeedAdj
    V4 --> SpeedAdj
    
    SpeedAdj --> SuperRes
    SuperRes --> Concat
    Concat --> Output
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:751-1023](), [GPT_SoVITS/inference_webui.py:751-1002]()

### Reference Audio Processing

Reference audio is processed once and cached to avoid redundant computation:

```
TTS_infer_pack/TTS.py:751-760 - set_ref_audio()
  └─ Calls three cache update methods:
  
TTS_infer_pack/TTS.py:765-795 - _set_prompt_semantic()
  1. Load audio via torchaudio.load()
  2. Resample to 16kHz
  3. Extract SSL features via cnhuhbert_model
  4. VQ encode via vits_model.extract_latent()
  5. Store in prompt_cache["prompt_semantic"]
  
TTS_infer_pack/TTS.py:797-834 - _set_ref_spec()
  1. Load and resample to model sample rate
  2. Compute STFT spectrogram
  3. Store in prompt_cache["refer_spec"]
  4. For v2Pro: extract speaker verification embedding
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:751-834]()

### Text Processing Pipeline

Text processing handles multi-language input and extracts necessary features:

```
TTS_infer_pack/TTS.py:836-949 - get_phones_and_bert()
  1. Split text by language using LangSegmenter
  2. For each segment:
     a. clean_text() - Normalize and convert to phonemes
     b. cleaned_text_to_sequence() - Phoneme to IDs
     c. get_bert_feature() - Extract BERT embeddings (Chinese only)
  3. Concatenate all segments
  4. Ensure minimum length (add padding if < 6 phones)
```

**TextPreprocessor Class:**
```
TTS_infer_pack/TextPreprocessor.py - TextPreprocessor
  ├─ segment_and_cut() - Split by language and punctuation
  ├─ preprocess() - Process each segment
  └─ merge_short_text_in_array() - Combine short segments
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:836-949]()

### Semantic Token Generation (GPT)

The GPT model autoregressively generates semantic tokens:

```
TTS_infer_pack/TTS.py:1025-1145 - _infer_semantic()
  ├─ Input: phoneme_ids, BERT features, prompt_semantic
  ├─ Processing:
  │   1. t2s_model.infer_panel() - Forward pass
  │   2. Apply top_k/top_p/temperature sampling
  │   3. Apply repetition_penalty
  │   4. Early stopping at EOS or max_length
  └─ Output: Generated semantic token sequence

AR/models/t2s_model.py:583-692 - Text2SemanticDecoder.infer_panel()
  ├─ infer_panel_batch_infer() - Batch inference with prompt
  ├─ infer_panel_naive_batched() - Simple batched inference
  └─ infer_panel() - Single sample inference
```

**Streaming Modes:**
- **Mode 0**: Complete generation before output
- **Mode 1**: Stream per sentence (best quality)
- **Mode 2**: Stream semantic chunks (medium quality)
- **Mode 3**: Fixed-length chunks (fastest response)

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:1025-1145](), [GPT_SoVITS/AR/models/t2s_model.py:583-692]()

### Audio Synthesis (SoVITS)

The SoVITS model converts semantic tokens to audio, with version-specific differences:

#### v1/v2 Direct Synthesis
```
inference_webui.py:895-922 - v1/v2 synthesis path
  1. Load reference spectrogram(s)
  2. vq_model.decode(pred_semantic, phones, refers, speed)
  3. Direct waveform output at 32kHz
```

#### v2Pro Enhanced Similarity
```
inference_webui.py:895-922 - v2Pro synthesis
  1. Compute speaker verification embeddings
  2. vq_model.decode(pred_semantic, phones, refers, speed, sv_emb)
  3. Enhanced voice similarity via SV loss during training
```

#### v3/v4 CFM + Vocoder
```
inference_webui.py:923-976 - v3/v4 synthesis path
  1. vq_model.decode_encp(prompt, phones_ref, refer_spec)
     → Extract reference features fea_ref
  2. vq_model.decode_encp(pred_semantic, phones_tgt, refer_spec, ge, speed)
     → Generate target features fea_todo
  3. Chunk processing:
     a. Concatenate fea_ref + fea_todo_chunk
     b. vq_model.cfm.inference(fea, mel_ref, sample_steps)
        → CFM generates mel-spectrogram
     c. Update mel_ref and fea_ref for next chunk
  4. Vocoder synthesis:
     - v3: BigVGAN(mel) → 24kHz audio
     - v4: HiFiGAN(mel) → 48kHz audio
```

**CFM Parameters:**
- `sample_steps`: 4/8/16/32/64/128 for v3, 4/8/16/32 for v4
- Higher steps = better quality but slower
- Chunk sizes: 468/934 (v3), 500/1000 (v4) in time steps

**Sources:** [GPT_SoVITS/inference_webui.py:895-976](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1147-1291]()

## Model Loading and Version Detection

The system automatically detects model versions and loads appropriate architectures.

### Version Detection Strategy

```mermaid
graph TD
    Start["sovits_path"]
    
    Hash["Compute file hash<br/>First 8192 bytes"]
    CheckHash{"Hash in<br/>pretrained dict?"}
    ReturnHash["Return pretrained version<br/>hash_pretrained_dict"]
    
    ReadHead["Read first 2 bytes"]
    CheckPK{"bytes == 'PK'?"}
    CheckHead{"Head in<br/>head2version?"}
    ReturnHead["Return from head2version<br/>b'00'→v1, b'01'→v2, etc."]
    
    FileSize["Get file size"]
    CheckSize{"Size?"}
    ReturnV1["version=v1<br/>model_version=v1<br/>if_lora=False"]
    ReturnV2["version=v2<br/>model_version=v2<br/>if_lora=False"]
    ReturnV3["version=v2<br/>model_version=v3<br/>if_lora=False"]
    
    Start --> Hash
    Hash --> CheckHash
    CheckHash -->|Yes| ReturnHash
    CheckHash -->|No| ReadHead
    
    ReadHead --> CheckPK
    CheckPK -->|No, custom header| CheckHead
    CheckHead -->|Yes| ReturnHead
    
    CheckPK -->|Yes, old format| FileSize
    FileSize --> CheckSize
    CheckSize -->|"< 82978 KB"| ReturnV1
    CheckSize -->|"< 700 MB"| ReturnV2
    CheckSize -->|">= 700 MB"| ReturnV3
```

**Version Byte Headers:**
```python
# process_ckpt.py:22-27, 72-80
model_version2byte = {
    "v3": b"03",        # v3 LoRA weights
    "v4": b"04",        # v4 LoRA weights
    "v2Pro": b"05",     # v2Pro weights
    "v2ProPlus": b"06", # v2ProPlus weights
}

head2version = {
    b"00": ["v1", "v1", False],      # symbol v1, model v1, no LoRA
    b"01": ["v2", "v2", False],      # symbol v2, model v2, no LoRA
    b"02": ["v2", "v3", False],      # symbol v2, model v3, no LoRA
    b"03": ["v2", "v3", True],       # symbol v2, model v3, with LoRA
    b"04": ["v2", "v4", True],       # symbol v2, model v4, with LoRA
    b"05": ["v2", "v2Pro", False],   # symbol v2, model v2Pro
    b"06": ["v2", "v2ProPlus", False], # symbol v2, model v2ProPlus
}
```

**Pretrained Model Hashes:**
```python
# process_ckpt.py:81-88
hash_pretrained_dict = {
    "dc3c97e17592963677a4a1681f30c653": ["v2", "v2", False],    # s2G488k.pth
    "6642b37f3dbb1f76882b69937c95a5f3": ["v2", "v2", False],    # s2G2333k.pth
    "43797be674a37c1c83ee81081941ed0f": ["v2", "v3", False],    # s2Gv3.pth
    "4f26b9476d0c5033e04162c486074374": ["v2", "v4", False],    # s2Gv4.pth
    "c7e9fce2223f3db685cdfa1e6368728a": ["v2", "v2Pro", False], # s2Gv2Pro.pth
    "66b313e39455b57ab1b0bc0b239c9d0a": ["v2", "v2ProPlus", False], # s2Gv2ProPlus.pth
}
```

**Sources:** [GPT_SoVITS/process_ckpt.py:22-127]()

### Model Loading Process

**SoVITS Model Loading:**
```
TTS_infer_pack/TTS.py:493-591 - init_vits_weights()
  1. get_sovits_version_from_path_fast(weights_path)
     → Detect version, model_version, if_lora_v3
  
  2. load_sovits_new(weights_path)
     → Load checkpoint, handle custom headers
  
  3. Parse config from checkpoint:
     - filter_length, segment_size, sampling_rate, hop_length
     - Infer symbol version from text_embedding shape
  
  4. Initialize model:
     - v1/v2/v2Pro: SynthesizerTrn
     - v3/v4: SynthesizerTrnV3
  
  5. Handle LoRA (v3/v4):
     a. Load pretrained base model
     b. Apply LoraConfig to CFM module
     c. Load LoRA weights
     d. Merge and unload LoRA adapter
  
  6. Initialize vocoder (v3/v4):
     - v3: init_vocoder("v3") → BigVGAN
     - v4: init_vocoder("v4") → HiFiGAN
```

**GPT Model Loading:**
```
TTS_infer_pack/TTS.py:594-614 - init_t2s_weights()
  1. torch.load(weights_path) → dict with ["weight", "config"]
  2. Extract max_sec from config
  3. Initialize Text2SemanticLightningModule(config, is_train=False)
  4. Load state_dict
  5. Extract mute token embedding and compute similarity matrix
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:493-614](), [GPT_SoVITS/process_ckpt.py:100-139]()

## Streaming and Response Modes

GPT-SoVITS supports multiple streaming modes to balance quality and latency.

### Streaming Mode Comparison

| Mode | Description | Latency | Quality | Use Case |
|------|-------------|---------|---------|----------|
| 0 (False) | Complete audio before return | Highest | Best | Non-interactive |
| 1 (True) | Stream by sentence fragments | High | Best | Interactive, quality priority |
| 2 | Stream by semantic chunks | Medium | Good | Real-time conversation |
| 3 | Fixed-length chunks | Lowest | Acceptable | Low-latency applications |

### Streaming Implementation

```mermaid
graph TD
    Input["Input text"]
    
    subgraph "Mode 0: Complete"
        M0Split["Split by sentences"]
        M0Gen["Generate all segments"]
        M0Concat["Concatenate all audio"]
        M0Return["Return complete audio"]
    end
    
    subgraph "Mode 1: Fragment"
        M1Split["Split by sentences"]
        M1Gen["Generate each segment"]
        M1Yield["Yield after each segment"]
    end
    
    subgraph "Mode 2: Semantic Chunk"
        M2Process["Process text"]
        M2Stream["Stream semantic tokens"]
        M2Synth["Synthesize chunk"]
        M2Yield["Yield audio chunk"]
    end
    
    subgraph "Mode 3: Fixed Length"
        M3Process["Process text"]
        M3Stream["Stream fixed tokens"]
        M3Synth["Synthesize chunk"]
        M3Yield["Yield audio chunk"]
    end
    
    Input --> M0Split
    Input --> M1Split
    Input --> M2Process
    Input --> M3Process
    
    M0Split --> M0Gen
    M0Gen --> M0Concat
    M0Concat --> M0Return
    
    M1Split --> M1Gen
    M1Gen --> M1Yield
    M1Yield -->|Next segment| M1Gen
    
    M2Process --> M2Stream
    M2Stream --> M2Synth
    M2Synth --> M2Yield
    M2Yield -->|Next chunk| M2Stream
    
    M3Process --> M3Stream
    M3Stream --> M3Synth
    M3Synth --> M3Yield
    M3Yield -->|Next chunk| M3Stream
```

**API Implementation:**
```python
# api_v2.py:388-414
if streaming_mode == 0:
    streaming_mode = False
    return_fragment = False
    fixed_length_chunk = False
elif streaming_mode == 1:
    streaming_mode = False
    return_fragment = True     # Stream by sentence
    fixed_length_chunk = False
elif streaming_mode == 2:
    streaming_mode = True      # Stream semantic tokens
    return_fragment = False
    fixed_length_chunk = False
elif streaming_mode == 3:
    streaming_mode = True
    return_fragment = False
    fixed_length_chunk = True  # Fixed-length semantic chunks
```

**Streaming Generator:**
```
api_v2.py:422-448 - streaming_generator()
  1. For each chunk from tts_pipeline.run():
     a. Pack audio in specified format (WAV/OGG/AAC)
     b. Add WAV header if first chunk
     c. Yield audio bytes
```

**Sources:** [api_v2.py:388-448]()

## Deployment Configurations

### Hardware and Precision Settings

The system automatically detects hardware capabilities and adjusts precision:

```
TTS_infer_pack/TTS.py:321-329 - Device validation
  if "cuda" in str(device) and not torch.cuda.is_available():
      device = torch.device("cpu")
  
  if str(device) == "cpu" and is_half:
      is_half = False  # CPU doesn't support FP16
```

**Precision Control:**
```
TTS_infer_pack/TTS.py:691-727 - enable_half_precision()
  1. Check device compatibility
  2. Update all models:
     - t2s_model.half() or .float()
     - vits_model.half() or .float()
     - bert_model.half() or .float()
     - cnhuhbert_model.half() or .float()
     - vocoder.half() or .float()
  3. Save configuration
```

**Device Migration:**
```
TTS_infer_pack/TTS.py:729-750 - set_device()
  Move all models to specified device
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:691-750]()

### Process Priority (Windows)

The inference WebUI sets high process priority on Windows for better real-time performance:

```python
# inference_webui.py:12-22
def set_high_priority():
    if os.name != "nt":
        return  # Windows only
    p = psutil.Process(os.getpid())
    try:
        p.nice(psutil.HIGH_PRIORITY_CLASS)
        print("已将进程优先级设为 High")
    except psutil.AccessDenied:
        print("权限不足，无法修改优先级（请用管理员运行）")
```

**Sources:** [GPT_SoVITS/inference_webui.py:12-22](), [GPT_SoVITS/inference_webui_fast.py:12-22]()

### Environment Variables

Key environment variables for deployment:

| Variable | Purpose | Default |
|----------|---------|---------|
| `version` | Model version (v1/v2/v3/v4/v2Pro/v2ProPlus) | v2 |
| `is_half` | Enable FP16 precision | True (if CUDA) |
| `device` | Device name | cuda/cpu/mps |
| `gpt_path` | GPT checkpoint path | From weight.json |
| `sovits_path` | SoVITS checkpoint path | From weight.json |
| `infer_ttswebui` | WebUI port | 9872 |
| `is_share` | Gradio public sharing | False |
| `bert_path` | BERT model directory | pretrained_models/... |
| `cnhubert_base_path` | CNHubert directory | pretrained_models/... |

**Weight Persistence:**
```
inference_webui.py:57-67 - weight.json management
  {
    "GPT": {
      "v1": "path/to/gpt_v1.ckpt",
      "v2": "path/to/gpt_v2.ckpt"
    },
    "SoVITS": {
      "v1": "path/to/sovits_v1.pth",
      "v2": "path/to/sovits_v2.pth"
    }
  }
```

**Sources:** [GPT_SoVITS/inference_webui.py:45-90](), [GPT_SoVITS/inference_webui_fast.py:45-147]()

### API Server Configuration

**Command-line Arguments:**
```bash
python api_v2.py \
  -c GPT_SoVITS/configs/tts_infer.yaml \
  -a 127.0.0.1 \
  -p 9880
```

**Server Initialization:**
```python
# api_v2.py:133-149
parser = argparse.ArgumentParser(description="GPT-SoVITS api")
parser.add_argument("-c", "--tts_config", default="GPT_SoVITS/configs/tts_infer.yaml")
parser.add_argument("-a", "--bind_addr", default="127.0.0.1")
parser.add_argument("-p", "--port", default="9880")

tts_config = TTS_Config(config_path)
tts_pipeline = TTS(tts_config)

APP = FastAPI()
# ... endpoint definitions ...
uvicorn.run(APP, host=host, port=port)
```

**Sources:** [api_v2.py:133-149]()

## Performance Optimization

### Model Caching

The system caches reference audio features and text processing results to avoid redundant computation:

```python
# TTS_infer_pack/TTS.py:452-462 - prompt_cache structure
prompt_cache = {
    "ref_audio_path": None,           # Reference audio file path
    "prompt_semantic": None,          # VQ-encoded semantic tokens
    "refer_spec": [],                 # STFT spectrogram
    "prompt_text": None,              # Reference text
    "prompt_lang": None,              # Reference language
    "phones": None,                   # Phoneme sequence
    "bert_features": None,            # BERT embeddings
    "norm_text": None,                # Normalized text
    "aux_ref_audio_paths": [],        # Auxiliary references
}
```

**Cache Invalidation:**
```
TTS_infer_pack/TTS.py:951-976 - is_need_reprocess()
  Returns True if:
  - Reference audio path changed
  - Prompt text changed (unless ref_free)
  - Prompt language changed (unless ref_free)
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:452-462](), [GPT_SoVITS/TTS_infer_pack/TTS.py:951-976]()

### Batch Processing

The TTS class supports parallel inference for multiple texts:

```
TTS_infer_pack/TTS.py:1293-1407 - _run_batch()
  1. Process reference audio once (shared)
  2. Process all texts in parallel:
     a. Text segmentation and G2P
     b. BERT feature extraction
  3. Batch semantic generation:
     - Pad sequences to same length
     - Single forward pass through GPT
  4. Synthesize audio for each sequence
  5. Concatenate and return
```

**Batch Configuration:**
```python
# api_v2.py request parameters
{
    "batch_size": 1,          # Number of texts to process together
    "split_bucket": True,     # Split texts into buckets by length
    "parallel_infer": True,   # Enable parallel inference
}
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:1293-1407]()

### Memory Management

**GPU Memory Cleanup:**
```
TTS_infer_pack/TTS.py:1409-1417 - empty_cache()
  torch.cuda.empty_cache()
  gc.collect()
```

**Model Unloading (Legacy WebUI):**
```python
# inference_webui.py:407-437
def clean_hifigan_model():
    global hifigan_model
    if hifigan_model:
        hifigan_model = hifigan_model.cpu()
        hifigan_model = None
        torch.cuda.empty_cache()

def clean_bigvgan_model():
    # Similar for BigVGAN

def clean_sv_cn_model():
    # Similar for SV model
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:1409-1417](), [GPT_SoVITS/inference_webui.py:407-496]()

### Vocoder Initialization Strategies

Vocoders are only loaded when needed to save memory:

```
TTS_infer_pack/TTS.py:615-675 - init_vocoder()
  1. Check if vocoder already loaded and correct type
  2. If switching types:
     a. Move old vocoder to CPU
     b. Delete reference
     c. Empty cache
  3. Load new vocoder:
     - v3: BigVGAN from pretrained (24kHz, 256x upsampling)
     - v4: HiFiGAN from checkpoint (48kHz, 480x upsampling)
  4. Set vocoder configs (sr, T_ref, T_chunk, overlapped_len)
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:615-675]()

## Error Handling and Validation

### Input Validation

The API performs comprehensive input validation:

```
api_v2.py:305-342 - check_params()
  Validates:
  - ref_audio_path: required, not empty
  - text: required, not empty
  - text_lang: required, in supported languages
  - prompt_lang: required, in supported languages
  - media_type: wav/raw/ogg/aac
  - text_split_method: in available cut methods
  
  Returns JSONResponse(400) with error message if invalid
```

**Supported Languages:**
```python
# TTS_infer_pack/TTS.py:275-276
v1_languages = ["auto", "en", "zh", "ja", "all_zh", "all_ja"]
v2_languages = ["auto", "auto_yue", "en", "zh", "ja", "yue", "ko", 
                "all_zh", "all_ja", "all_yue", "all_ko"]
```

**Sources:** [api_v2.py:305-342](), [GPT_SoVITS/TTS_infer_pack/TTS.py:275-276]()

### Early Stopping

Multiple mechanisms for stopping inference:

**Stop Flag:**
```python
# TTS_infer_pack/TTS.py:464
self.stop_flag: bool = False

# Check during generation:
if self.stop_flag:
    break
```

**EOS Detection:**
```python
# AR/models/t2s_model.py:558-565
if torch.argmax(logits, dim=-1)[0] == self.EOS or samples[0, 0] == self.EOS:
    stop = True
if stop:
    print(f"T2S Decoding EOS [{prefix_len} -> {y.shape[1]}]")
    break
```

**Max Length:**
```python
# AR/models/t2s_model.py:558-560
if early_stop_num != -1 and (y.shape[1] - prefix_len) > early_stop_num:
    print("use early stop num:", early_stop_num)
    stop = True
```

**Sources:** [GPT_SoVITS/TTS_infer_pack/TTS.py:464](), [GPT_SoVITS/AR/models/t2s_model.py:558-570]()

### Exception Handling

**API Error Responses:**
```python
# api_v2.py:418-452
try:
    tts_generator = tts_pipeline.run(req)
    if streaming_mode:
        return StreamingResponse(
            streaming_generator(tts_generator, media_type),
            media_type=f"audio/{media_type}"
        )
    else:
        # Complete generation
        ...
except Exception as e:
    return JSONResponse(
        status_code=400,
        content={"message": f"tts failed: {str(e)}"}
    )
```

**WebUI Error Handling:**
```python
# inference_webui.py:370-373
try:
    next(change_sovits_weights(sovits_path))
except:
    pass  # Fall back to default if initial load fails
```

**Sources:** [api_v2.py:418-452](), [GPT_SoVITS/inference_webui.py:370-373]()

---

# Page: TTS Inference Process

# TTS Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [api_v2.py](api_v2.py)
- [tools/assets.py](tools/assets.py)

</details>



This document covers the real-time text-to-speech synthesis system in GPT-SoVITS, which converts input text to synthesized audio using trained neural network models. The TTS inference pipeline handles multi-language text processing, semantic token generation, and audio synthesis with support for voice cloning using reference audio.

For information about training the models used in TTS inference, see [GPT Training](#6.2) and [SoVITS Training](#6.3). For details about text preprocessing, see [Text Processing](#4).

## Overview

The TTS inference system is built around the `TTS` class which orchestrates multiple neural network models to perform text-to-speech synthesis. The system supports multiple model versions (v1, v2, v3, v4, v2Pro, v2ProPlus) with varying capabilities and architectures.

### Core Inference Pipeline

```mermaid
flowchart TD
    TextInput["Input Text"] --> TextPreprocessor["TextPreprocessor.segment_and_extract_feature_for_text()"]
    RefAudio["Reference Audio"] --> RefProcessing["set_ref_audio()"]
    
    TextPreprocessor --> Phonemes["Phoneme IDs"]
    TextPreprocessor --> BERTFeatures["BERT Features"]
    RefProcessing --> PromptSemantic["prompt_semantic"]
    RefProcessing --> ReferSpec["refer_spec"]
    
    Phonemes --> T2SModel["Text2SemanticLightningModule.infer_panel()"]
    BERTFeatures --> T2SModel
    PromptSemantic --> T2SModel
    
    T2SModel --> SemanticTokens["Semantic Tokens"]
    
    SemanticTokens --> VITSModel["SynthesizerTrn.decode()"]
    ReferSpec --> VITSModel
    Phonemes --> VITSModel
    
    VITSModel --> RawAudio["Raw Audio Waveform"]
    
    RawAudio --> Vocoder["BigVGAN/Generator (v3/v4 only)"]
    Vocoder --> FinalAudio["Final Audio Output"]
    
    RawAudio --> FinalAudio
```

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:984-1430]()

## Core Components

### TTS Class

The `TTS` class is the main interface for text-to-speech inference, managing model initialization, caching, and the complete inference pipeline.

| Component | Type | Purpose |
|-----------|------|---------|
| `TTS_Config` | Configuration | Model paths, device settings, version selection |
| `Text2SemanticLightningModule` | Neural Network | Converts text to semantic tokens |
| `SynthesizerTrn/SynthesizerTrnV3` | Neural Network | Synthesizes audio from semantic tokens |
| `AutoModelForMaskedLM` | BERT Model | Extracts text features |
| `CNHubert` | Feature Extractor | Extracts speech features from reference audio |
| `TextPreprocessor` | Text Processing | Multi-language text preprocessing |

### Model Architecture

```mermaid
flowchart TB
    subgraph "Text Processing"
        InputText["Input Text"] --> LangDetection["Language Detection"]
        LangDetection --> G2P["Grapheme-to-Phoneme"]
        G2P --> PhonemeIDs["Phoneme ID Sequences"]
        InputText --> BERTTokenizer["BERT Tokenizer"]
        BERTTokenizer --> BERTModel["AutoModelForMaskedLM"]
        BERTModel --> BERTFeatures["BERT Features"]
    end
    
    subgraph "Reference Audio Processing"
        RefAudio["Reference Audio"] --> CNHubertModel["CNHubert.model()"]
        CNHubertModel --> HubertFeatures["HuBERT Features"]
        HubertFeatures --> VITSExtract["vits_model.extract_latent()"]
        VITSExtract --> PromptSemantic["prompt_semantic"]
        RefAudio --> SpectrogramGen["spectrogram_torch()"]
        SpectrogramGen --> ReferSpec["refer_spec"]
    end
    
    subgraph "Semantic Generation"
        PhonemeIDs --> T2SInput["All Phoneme IDs"]
        BERTFeatures --> T2SInput
        PromptSemantic --> T2SInput
        T2SInput --> T2SModel["t2s_model.model.infer_panel()"]
        T2SModel --> PredSemantic["pred_semantic_list"]
    end
    
    subgraph "Audio Synthesis"
        PredSemantic --> VITSDecode["vits_model.decode()"]
        PhonemeIDs --> VITSDecode
        ReferSpec --> VITSDecode
        VITSDecode --> AudioWaveform["Audio Waveform"]
        AudioWaveform --> VocoderStep["vocoder (v3/v4 only)"]
        VocoderStep --> FinalAudio["Final Audio"]
        AudioWaveform --> FinalAudio
    end
```

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:412-441](), [GPT_SoVITS/TTS_infer_pack/TTS.py:795-819](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1254-1315]()

## Configuration System

### TTS_Config Class

The `TTS_Config` class manages model configurations with version-specific defaults and runtime settings.

```mermaid
flowchart LR
    ConfigFile["tts_infer.yaml"] --> TTS_Config["TTS_Config.__init__()"]
    DefaultConfigs["default_configs"] --> TTS_Config
    
    TTS_Config --> ModelPaths["Model File Paths"]
    TTS_Config --> DeviceSettings["Device & Precision"]
    TTS_Config --> VersionConfig["Model Version"]
    
    ModelPaths --> t2s_weights_path["t2s_weights_path"]
    ModelPaths --> vits_weights_path["vits_weights_path"] 
    ModelPaths --> bert_base_path["bert_base_path"]
    ModelPaths --> cnhuhbert_base_path["cnhuhbert_base_path"]
    
    DeviceSettings --> Device["device"]
    DeviceSettings --> IsHalf["is_half"]
    
    VersionConfig --> Languages["Supported Languages"]
    VersionConfig --> UseVocoder["use_vocoder"]
```

### Supported Versions

| Version | T2S Model | VITS Model | Vocoder | Languages |
|---------|-----------|------------|---------|-----------|
| v1 | s1bert25hz-2kh | s2G488k.pth | None | en, zh, ja, auto |
| v2 | s1bert25hz-5kh | s2G2333k.pth | None | en, zh, ja, yue, ko, auto |
| v3 | s1v3.ckpt | s2Gv3.pth | BigVGAN | en, zh, ja, yue, ko, auto |
| v4 | s1v3.ckpt | s2Gv4.pth | Generator | en, zh, ja, yue, ko, auto |
| v2Pro | s1v3.ckpt | s2Gv2Pro.pth | None | en, zh, ja, yue, ko, auto |
| v2ProPlus | s1v3.ckpt | s2Gv2ProPlus.pth | None | en, zh, ja, yue, ko, auto |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:217-273](), [GPT_SoVITS/configs/tts_infer.yaml:1-56]()

## API Interface

The system provides both programmatic and REST API interfaces for TTS inference.

### REST API Endpoints

```mermaid
flowchart TD
    Client["Client Application"] --> APIEndpoints{API Endpoints}
    
    APIEndpoints --> TTSGet["GET /tts"]
    APIEndpoints --> TTSPost["POST /tts"]
    APIEndpoints --> SetGPT["GET /set_gpt_weights"]
    APIEndpoints --> SetSoVITS["GET /set_sovits_weights"]
    APIEndpoints --> SetRef["GET /set_refer_audio"]
    APIEndpoints --> Control["GET /control"]
    
    TTSGet --> TTSHandle["tts_handle()"]
    TTSPost --> TTSHandle
    TTSHandle --> TTSPipeline["tts_pipeline.run()"]
    
    SetGPT --> InitT2S["tts_pipeline.init_t2s_weights()"]
    SetSoVITS --> InitVITS["tts_pipeline.init_vits_weights()"]
    SetRef --> SetRefAudio["tts_pipeline.set_ref_audio()"]
    
    TTSPipeline --> AudioResponse["Audio Stream/File Response"]
    InitT2S --> SuccessResponse["Success Response"]
    InitVITS --> SuccessResponse
    SetRefAudio --> SuccessResponse
```

### Request Parameters

The `TTS_Request` model defines the complete set of inference parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | required | Text to synthesize |
| `text_lang` | str | required | Language of input text |
| `ref_audio_path` | str | required | Reference audio file path |
| `prompt_text` | str | "" | Optional prompt text for reference |
| `prompt_lang` | str | required | Language of prompt text |
| `top_k` | int | 5 | Top-k sampling for T2S model |
| `top_p` | float | 1.0 | Top-p sampling for T2S model |
| `temperature` | float | 1.0 | Sampling temperature |
| `batch_size` | int | 1 | Batch size for inference |
| `speed_factor` | float | 1.0 | Audio playback speed multiplier |
| `streaming_mode` | bool | False | Enable streaming audio response |
| `parallel_infer` | bool | True | Enable parallel inference |
| `sample_steps` | int | 32 | Sampling steps for v3/v4 models |

Sources: [api_v2.py:150-173](), [api_v2.py:300-331]()

## Inference Process

### Main Run Method

The `TTS.run()` method orchestrates the complete inference pipeline:

1. **Parameter Validation**: Validates input parameters and language support
2. **Reference Audio Processing**: Extracts semantic tokens and spectrograms from reference audio
3. **Text Preprocessing**: Converts text to phonemes and BERT features
4. **Batch Processing**: Groups inputs for efficient processing
5. **Semantic Token Generation**: Uses T2S model to predict semantic tokens
6. **Audio Synthesis**: Uses VITS model to generate audio waveforms
7. **Post-processing**: Applies speed adjustment and audio formatting

### Batch Processing Strategy

```mermaid
flowchart TB
    InputTexts["Input Text Segments"] --> BatchGrouping["to_batch()"]
    BatchGrouping --> SortByLength["Sort by Text Length"]
    SortByLength --> BucketSplit["Split into Buckets"]
    BucketSplit --> BatchList["List of Batches"]
    
    BatchList --> BatchInference["Parallel Batch Inference"]
    BatchInference --> AudioFragments["Audio Fragments"]
    AudioFragments --> RecoveryOrder["recovery_order()"]
    RecoveryOrder --> FinalAudio["Final Concatenated Audio"]
    
    subgraph "Batch Structure"
        BatchData["Batch Data"] --> Phones["phones"]
        BatchData --> PhonesLen["phones_len"]
        BatchData --> AllPhones["all_phones"]
        BatchData --> AllPhonesLen["all_phones_len"]
        BatchData --> BERTFeats["all_bert_features"]
        BatchData --> NormText["norm_text"]
    end
```

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:842-955](), [GPT_SoVITS/TTS_infer_pack/TTS.py:957-973]()

### Model-Specific Processing

Different model versions require different processing approaches:

**Non-Vocoder Models (v1, v2, v2Pro, v2ProPlus)**:
- Direct audio generation from `vits_model.decode()`
- Support for speed adjustment via `speed_factor` parameter
- Parallel inference capability for batch processing

**Vocoder Models (v3, v4)**:
- Two-stage process: VITS model generates mel-spectrograms, then vocoder generates audio
- v3 uses `BigVGAN` vocoder, v4 uses custom `Generator` vocoder
- Enhanced audio quality at higher sampling rates (24kHz for v3, 48kHz for v4)

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:1254-1315](), [GPT_SoVITS/TTS_infer_pack/TTS.py:601-661]()

## Usage Patterns

### Programmatic Usage

```python
# Initialize TTS system
config = TTS_Config("GPT_SoVITS/configs/tts_infer.yaml")
tts = TTS(config)

# Set reference audio
tts.set_ref_audio("reference.wav")

# Run inference
inputs = {
    "text": "Hello world",
    "text_lang": "en",
    "ref_audio_path": "reference.wav",
    "prompt_text": "This is a reference",
    "prompt_lang": "en"
}

for sr, audio_data in tts.run(inputs):
    # Process audio output
    pass
```

### Streaming Mode

The system supports streaming audio output for real-time applications:
- `streaming_mode=True` enables chunked audio response
- `return_fragment=True` processes text segments individually
- Audio fragments are yielded as they become available

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:1049-1054](), [api_v2.py:348-366]()

---

# Page: Model Export and ONNX

# Model Export and ONNX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/module/data_utils.py](GPT_SoVITS/module/data_utils.py)
- [GPT_SoVITS/module/mel_processing.py](GPT_SoVITS/module/mel_processing.py)
- [GPT_SoVITS/module/models.py](GPT_SoVITS/module/models.py)
- [GPT_SoVITS/onnx_export.py](GPT_SoVITS/onnx_export.py)

</details>



This document covers model export and ONNX conversion for GPT-SoVITS models. The export system decomposes trained models into optimized production-ready components suitable for deployment with ONNX Runtime or PyTorch. It handles multiple model versions (v1-v4) and creates inference pipelines optimized for low latency and memory efficiency.

For information about training models that can be exported, see [Training](#6). For deployment and inference with exported models, see [TTS Inference](#7.1).

## Overview

The model export system transforms GPT-SoVITS training checkpoints into production-optimized formats. Two main export paths are supported:

- **ONNX Export**: Decomposes models into separate `.onnx` files for each inference stage, enabling streaming inference and cross-platform deployment with ONNX Runtime
- **TorchScript Export**: Creates `.pt` files optimized for PyTorch-native deployment via `torch.jit.trace` and `torch.jit.script`

The ONNX export path is recommended for production deployment due to its superior cross-platform compatibility, optimized runtime performance, and support for streaming inference patterns.

**Sources:** [GPT_SoVITS/export_torch_script.py:1-50](), [GPT_SoVITS/onnx_export.py:1-50]()

### Export Workflow

**Diagram: Complete Export Pipeline**

```mermaid
graph TB
    subgraph "Input Models"
        GPT[GPT Model<br/>.ckpt]
        SoVITS[SoVITS Model<br/>.pth]
        RefAudio[Reference Audio<br/>.wav]
        RefText[Reference Text]
    end
    
    subgraph "ONNX Export Path"
        ONNXExport[onnx_export.py<br/>export function]
        ONNXDecomp[Model Decomposition]
    end
    
    subgraph "TorchScript Export Path"
        TorchScript[export_torch_script.py<br/>export function]
        TorchScriptV3V4[export_torch_script_v3v4.py<br/>export_1 function]
    end
    
    subgraph "ONNX Decomposed Outputs"
        ONNXT2SEnc[project_t2s_encoder.onnx<br/>Text encoding]
        ONNXFSDec[project_t2s_fsdec.onnx<br/>First stage decode]
        ONNXSDec[project_t2s_sdec.onnx<br/>Iterative decode]
        ONNXVits[project_vits.onnx<br/>Synthesizer]
    end
    
    subgraph "TorchScript Outputs"
        TST2S[t2s_model.pt]
        TSVits[vq_model.pt]
        TSCombined[gpt_sovits_model.pt]
        TSBERT[bert_model.pt]
        TSSSL[ssl_model.pt]
    end
    
    subgraph "V3/V4 TorchScript"
        ExportCFM[cfm.pt]
        BigVGAN[bigvgan_model.pt]
        HiFiGAN[hifigan_model.pt]
    end
    
    GPT --> ONNXExport
    SoVITS --> ONNXExport
    RefAudio --> ONNXExport
    RefText --> ONNXExport
    
    GPT --> TorchScript
    SoVITS --> TorchScript
    
    GPT --> TorchScriptV3V4
    SoVITS --> TorchScriptV3V4
    
    ONNXExport --> ONNXDecomp
    ONNXDecomp --> ONNXT2SEnc
    ONNXDecomp --> ONNXFSDec
    ONNXDecomp --> ONNXSDec
    ONNXDecomp --> ONNXVits
    
    TorchScript --> TST2S
    TorchScript --> TSVits
    TorchScript --> TSCombined
    TorchScript --> TSBERT
    TorchScript --> TSSSL
    
    TorchScriptV3V4 --> ExportCFM
    TorchScriptV3V4 --> BigVGAN
    TorchScriptV3V4 --> HiFiGAN
```

**Sources:** [GPT_SoVITS/export_torch_script.py:656-726](), [GPT_SoVITS/onnx_export.py:277-396](), [GPT_SoVITS/export_torch_script_v3v4.py:702-923]()

## Model Decomposition for Production

The ONNX export system decomposes the monolithic TTS pipeline into separate, optimized components. This decomposition enables streaming inference, reduces memory overhead, and allows independent optimization of each stage.

### ONNX Decomposition Strategy

**Diagram: ONNX Model Decomposition**

```mermaid
graph TB
    subgraph "Monolithic Training Model"
        TrainModel[Text2SemanticLightningModule<br/>GPT Model]
        TrainVITS[SynthesizerTrn<br/>VITS Model]
    end
    
    subgraph "Decomposed ONNX Components"
        T2SEncoder[T2SEncoder<br/>onnx_encoder]
        FirstStage[first_stage_decoder<br/>Initial KV cache]
        StageLoop[stage_decoder<br/>Autoregressive loop]
        VITSSynth[vits forward<br/>Audio synthesis]
    end
    
    subgraph "Inference Pattern"
        EncodeOnce[Encode once<br/>ref_seq + text_seq + ssl]
        DecodeFirst[Decode first token<br/>Initialize KV cache]
        DecodeLoop[Decode loop<br/>Up to 1500 iterations]
        Synthesize[Synthesize audio<br/>From semantic codes]
    end
    
    TrainModel --> T2SEncoder
    TrainModel --> FirstStage
    TrainModel --> StageLoop
    TrainVITS --> VITSSynth
    
    T2SEncoder --> EncodeOnce
    FirstStage --> DecodeFirst
    StageLoop --> DecodeLoop
    VITSSynth --> Synthesize
```

**Sources:** [GPT_SoVITS/onnx_export.py:70-190](), [GPT_SoVITS/onnx_export.py:86-131]()

### Component Responsibilities

| ONNX Component | Class | Input Shape | Output Shape | Purpose |
|----------------|-------|-------------|--------------|---------|
| `t2s_encoder.onnx` | `T2SEncoder` | `ref_seq: [1, N]`<br/>`text_seq: [1, M]`<br/>`ref_bert: [N, 1024]`<br/>`text_bert: [M, 1024]`<br/>`ssl_content: [1, 768, K]` | `x: [1, N+M, 512]`<br/>`prompts: [1, P]` | Encodes phoneme sequences and extracts semantic prompts from reference audio |
| `t2s_fsdec.onnx` | `first_stage_decoder` | `x: [1, N, 512]`<br/>`prompts: [1, P]` | `y: [1, P+1]`<br/>`k, v: [L, P+1, 1, 512]`<br/>`y_emb: [1, P+1, 512]`<br/>`x_example: [1, P+1, 512]` | Initializes KV cache and predicts first semantic token |
| `t2s_sdec.onnx` | `stage_decoder` | `y: [1, N]`<br/>`k, v: [L, N, 1, 512]`<br/>`y_emb: [1, N, 512]`<br/>`x_example: [1, N, 512]` | `y: [1, N+1]`<br/>`k, v: [L, N+1, 1, 512]`<br/>`y_emb: [1, N+1, 512]`<br/>`logits: [1, 1024]`<br/>`samples: [1, 1]` | Autoregressively predicts next semantic token using cached KV |
| `vits.onnx` | `SynthesizerTrn.forward` | `text_seq: [1, N]`<br/>`pred_semantic: [1, 1, M]`<br/>`ref_audio: [1, K]` | `audio: [K*ratio]` | Synthesizes waveform from semantic codes and reference |

**Sources:** [GPT_SoVITS/onnx_export.py:142-189](), [GPT_SoVITS/onnx_export.py:70-84](), [GPT_SoVITS/onnx_export.py:213-223]()

### Decomposition Implementation

The decomposition is implemented through wrapper classes that expose specific model stages:

**T2SEncoder Wrapper** (`onnx_export.py:70-84`):
```python
class T2SEncoder(nn.Module):
    def __init__(self, t2s, vits):
        super().__init__()
        self.encoder = t2s.onnx_encoder
        self.vits = vits
    
    def forward(self, ref_seq, text_seq, ref_bert, text_bert, ssl_content):
        codes = self.vits.extract_latent(ssl_content)
        prompt_semantic = codes[0, 0]
        bert = torch.cat([ref_bert.transpose(0, 1), text_bert.transpose(0, 1)], 1)
        all_phoneme_ids = torch.cat([ref_seq, text_seq], 1)
        return self.encoder(all_phoneme_ids, bert), prompt_semantic.unsqueeze(0)
```

**T2SModel Forward Pass** (`onnx_export.py:106-131`):
The forward pass demonstrates the iterative decoding pattern:
```python
def forward(self, ref_seq, text_seq, ref_bert, text_bert, ssl_content):
    x, prompts = self.onnx_encoder(ref_seq, text_seq, ref_bert, text_bert, ssl_content)
    y, k, v, y_emb, x_example = self.first_stage_decoder(x, prompts)
    
    for idx in range(1, 1500):
        y, k, v, y_emb, logits, samples = self.stage_decoder(y, k, v, y_emb, x_example)
        if early_stop_condition:
            break
    
    return y[:, -idx:].unsqueeze(0)
```

**Sources:** [GPT_SoVITS/onnx_export.py:70-84](), [GPT_SoVITS/onnx_export.py:106-131]()

## Optimized Inference Patterns

### Streaming Inference with Decomposed Models

The decomposed ONNX models enable efficient streaming inference by separating one-time encoding from iterative decoding:

**Diagram: Optimized Inference Flow**

```mermaid
graph TB
    subgraph "One-Time Operations"
        LoadModels[Load ONNX models<br/>onnxruntime.InferenceSession]
        EncodeInputs[Run t2s_encoder.onnx<br/>Encode reference + text]
        InitDecoder[Run t2s_fsdec.onnx<br/>Initialize KV cache]
    end
    
    subgraph "Iterative Decoding Loop"
        StageDecodeCall[Run t2s_sdec.onnx]
        CheckEOS{Check for EOS token<br/>or max length}
        UpdateCache[Update KV cache<br/>Append new token]
    end
    
    subgraph "Final Synthesis"
        SynthCall[Run vits.onnx<br/>Generate waveform]
        AudioOutput[Output audio samples]
    end
    
    LoadModels --> EncodeInputs
    EncodeInputs --> InitDecoder
    InitDecoder --> StageDecodeCall
    StageDecodeCall --> CheckEOS
    CheckEOS -->|Continue| UpdateCache
    UpdateCache --> StageDecodeCall
    CheckEOS -->|Stop| SynthCall
    SynthCall --> AudioOutput
```

**Sources:** [GPT_SoVITS/onnx_export.py:106-131](), [GPT_SoVITS/onnx_export.py:118-128]()

### Dynamic Shape Support

ONNX export specifies dynamic axes for all variable-length inputs to support arbitrary sequence lengths at inference time:

**T2S Encoder Dynamic Axes** (`onnx_export.py:142-156`):
```python
torch.onnx.export(
    self.onnx_encoder,
    (ref_seq, text_seq, ref_bert, text_bert, ssl_content),
    f"onnx/{project_name}/{project_name}_t2s_encoder.onnx",
    dynamic_axes={
        "ref_seq": {1: "ref_length"},
        "text_seq": {1: "text_length"},
        "ref_bert": {0: "ref_length"},
        "text_bert": {0: "text_length"},
        "ssl_content": {2: "ssl_length"},
    },
    opset_version=16
)
```

**VITS Dynamic Axes** (`onnx_export.py:252-265`):
```python
torch.onnx.export(
    self.vits,
    (text_seq, pred_semantic, ref_audio),
    f"onnx/{project_name}/{project_name}_vits.onnx",
    dynamic_axes={
        "text_seq": {1: "text_length"},
        "pred_semantic": {2: "pred_length"},
        "ref_audio": {1: "audio_length"},
    },
    opset_version=17
)
```

**Sources:** [GPT_SoVITS/onnx_export.py:142-156](), [GPT_SoVITS/onnx_export.py:159-189](), [GPT_SoVITS/onnx_export.py:252-265]()

### Memory Optimization

The decomposed architecture reduces peak memory usage:

| Inference Stage | Memory Requirement | Optimization |
|----------------|-------------------|--------------|
| Text Encoding | ~500MB | One-time allocation, can be freed after first stage decode |
| First Stage Decode | ~200MB | Initializes KV cache, reused across iterations |
| Iterative Decode | ~100MB per iteration | Constant memory, KV cache updated in-place |
| VITS Synthesis | ~800MB | Final stage, previous stages can be freed |

**Sources:** [GPT_SoVITS/onnx_export.py:86-131]()

## Core Export Components

### ONNX Model Components

The ONNX export system creates four separate model files, each optimized for its specific role in the inference pipeline:

**Diagram: ONNX Component Architecture**

```mermaid
graph TB
    subgraph "ONNX Models"
        T2SEncoder[T2SEncoder<br/>class in onnx_export.py]
        T2SModel[T2SModel<br/>class in onnx_export.py]
        VitsModel[VitsModel<br/>class in onnx_export.py]
        SSLModel[SSLModel<br/>class in onnx_export.py]
    end
    
    subgraph "Exported Files"
        EncoderFile[project_t2s_encoder.onnx<br/>Text + ref encoding]
        FsDecFile[project_t2s_fsdec.onnx<br/>First stage decoder]
        SDecFile[project_t2s_sdec.onnx<br/>Stage decoder loop]
        VitsFile[project_vits.onnx<br/>Audio synthesis]
    end
    
    subgraph "Runtime Usage"
        EncodeOnce[Call once per utterance]
        DecodeFirst[Call once to initialize]
        DecodeIter[Call N times in loop]
        Synthesize[Call once at end]
    end
    
    T2SEncoder --> EncoderFile
    T2SModel --> FsDecFile
    T2SModel --> SDecFile
    VitsModel --> VitsFile
    
    EncoderFile --> EncodeOnce
    FsDecFile --> DecodeFirst
    SDecFile --> DecodeIter
    VitsFile --> Synthesize
```

**Sources:** [GPT_SoVITS/onnx_export.py:70-84](), [GPT_SoVITS/onnx_export.py:86-131](), [GPT_SoVITS/onnx_export.py:192-223](), [GPT_SoVITS/onnx_export.py:268-275]()

#### T2SEncoder Component

The `T2SEncoder` class combines text encoding with semantic prompt extraction:

**Implementation** (`onnx_export.py:70-84`):
- Extracts semantic codes from reference audio using `vits.extract_latent(ssl_content)`
- Concatenates reference and target phoneme sequences
- Concatenates reference and target BERT embeddings
- Passes concatenated inputs through GPT encoder
- Returns encoded features `x` and semantic prompts

**ONNX Export** (`onnx_export.py:142-156`):
- Input names: `ref_seq`, `text_seq`, `ref_bert`, `text_bert`, `ssl_content`
- Output names: `x`, `prompts`
- Dynamic axes specified for all variable-length dimensions
- Opset version: 16

#### First Stage Decoder Component

The `first_stage_decoder` initializes the KV cache for autoregressive generation:

**Implementation** (`onnx_export.py:102-103`):
- Calls `self.first_stage_decoder` from the T2S model
- Returns initial `y`, `k`, `v`, `y_emb`, `x_example` tensors
- KV cache has shape `[num_layers, sequence_length, 1, hidden_dim]`

**ONNX Export** (`onnx_export.py:159-172`):
- Input names: `x`, `prompts`
- Output names: `y`, `k`, `v`, `y_emb`, `x_example`
- Dynamic axes for `x` and `prompts`
- Opset version: 16

#### Stage Decoder Component

The `stage_decoder` performs one autoregressive step with KV cache update:

**Implementation** (`onnx_export.py:118-121`):
- Takes current tokens and KV cache as input
- Predicts logits for next token
- Samples next token (or takes argmax)
- Updates KV cache with new timestep
- Returns updated state and predictions

**ONNX Export** (`onnx_export.py:174-189`):
- Input names: `iy`, `ik`, `iv`, `iy_emb`, `ix_example`
- Output names: `y`, `k`, `v`, `y_emb`, `logits`, `samples`
- Dynamic axes for all sequence-length dimensions
- Opset version: 16

**Sources:** [GPT_SoVITS/onnx_export.py:159-189]()

#### VITS Synthesizer Component

The `VitsModel` wraps the SynthesizerTrn for ONNX export:

**Implementation** (`onnx_export.py:192-223`):
- Loads trained weights from `.pth` file
- Auto-detects version from `text_embedding.weight` shape (322 = v1, else v2)
- Extracts spectrograms from reference audio
- Calls `vq_model` forward pass with semantic codes

**ONNX Export** (`onnx_export.py:252-265`):
- Input names: `text_seq`, `pred_semantic`, `ref_audio`
- Output names: `audio`
- Dynamic axes for text length, semantic length, and audio length
- Opset version: 17

**Sources:** [GPT_SoVITS/onnx_export.py:192-223](), [GPT_SoVITS/onnx_export.py:252-265]()

### TorchScript Model Components

TorchScript export uses different strategies based on model version:

**Diagram: TorchScript Architecture**

```mermaid
graph TB
    subgraph "V1/V2 TorchScript"
        T2SScript[T2SModel<br/>torch.jit.script]
        VitsScript[VitsModel<br/>torch.jit.trace]
        BERTScript[MyBertModel<br/>torch.jit.trace]
        SSLScript[SSLModel<br/>torch.jit.trace]
        CombinedScript[GPT_SoVITS<br/>torch.jit.trace]
    end
    
    subgraph "V3/V4 TorchScript"
        HalfScript[ExportGPTSovitsHalf<br/>Feature extraction]
        CFMScript[ExportCFM<br/>Flow matching]
        BigVGANScript[BigVGAN<br/>V3 vocoder]
        HiFiGANScript[Generator<br/>V4 vocoder]
    end
    
    subgraph "Export Files"
        T2SFile[t2s_model.pt]
        VitsFile[vq_model.pt]
        BERTFile[bert_model.pt]
        SSLFile[ssl_model.pt]
        CombinedFile[gpt_sovits_model.pt]
        CFMFile[cfm.pt]
        VocoderFile[vocoder.pt]
    end
    
    T2SScript --> T2SFile
    VitsScript --> VitsFile
    BERTScript --> BERTFile
    SSLScript --> SSLFile
    CombinedScript --> CombinedFile
    CFMScript --> CFMFile
    BigVGANScript --> VocoderFile
    HiFiGANScript --> VocoderFile
```

**Sources:** [GPT_SoVITS/export_torch_script.py:405-565](), [GPT_SoVITS/export_torch_script_v3v4.py:223-500]()

### Version-Specific Synthesizer Export

The synthesizer export differs significantly between model versions due to architectural changes:

#### V1/V2 Synthesizers

**Architecture**: Monolithic VITS-based synthesis with integrated HiFiGAN vocoder

| Export Format | Class Used | File Output | Implementation |
|---------------|------------|-------------|----------------|
| ONNX | `SynthesizerTrn` from `models_onnx` | `project_vits.onnx` | Direct waveform generation |
| TorchScript | `SynthesizerTrn` from `models` | `vq_model.pt` | Traced synthesis |

**ONNX Export Flow** (`onnx_export.py:192-223`):
1. Load trained weights from `.pth` file
2. Auto-detect version from `enc_p.text_embedding.weight.shape[0]` (322 = v1, else v2)
3. Create `SynthesizerTrn` with detected version
4. Export single ONNX file with dynamic axes

**Sources:** [GPT_SoVITS/onnx_export.py:192-223](), [GPT_SoVITS/module/models_onnx.py:766-896]()

#### V3/V4 Synthesizers

**Architecture**: Multi-stage pipeline with Conditional Flow Matching and external vocoder

**Diagram: V3/V4 Export Pipeline**

```mermaid
graph TB
    subgraph "Feature Extraction"
        ExportHalf[ExportGPTSovitsHalf<br/>SynthesizerTrnV3 wrapper]
        EncP[enc_p TextEncoder]
        RefEnc[ref_enc MelStyleEncoder]
        Quantizer[quantizer decode]
    end
    
    subgraph "CFM Generation"
        ExportCFM[ExportCFM<br/>CFM wrapper]
        DITEstimator[estimator DiT]
        CFMInference[inference method]
    end
    
    subgraph "Vocoder Stage"
        V3Path[BigVGAN<br/>24kHz output]
        V4Path[Generator HiFiGAN<br/>48kHz output]
    end
    
    subgraph "Pipeline Classes"
        V3Pipeline[GPTSoVITSV3]
        V4Pipeline[GPTSoVITSV4]
    end
    
    ExportHalf --> EncP
    ExportHalf --> RefEnc
    ExportHalf --> Quantizer
    EncP --> ExportCFM
    ExportCFM --> DITEstimator
    DITEstimator --> CFMInference
    CFMInference --> V3Path
    CFMInference --> V4Path
    V3Path --> V3Pipeline
    V4Path --> V4Pipeline
```

**Export Components**:

| Component | Class | File | Purpose |
|-----------|-------|------|---------|
| Feature Extractor | `ExportGPTSovitsHalf` | Part of pipeline | Text encoder + quantizer |
| CFM Generator | `ExportCFM` | `cfm.pt` | Mel-spectrogram generation |
| V3 Vocoder | `BigVGAN` | `bigvgan_model.pt` | 24kHz waveform synthesis |
| V4 Vocoder | `Generator` | `hifigan_model.pt` | 48kHz waveform synthesis |

**Sources:** [GPT_SoVITS/export_torch_script_v3v4.py:223-437](), [GPT_SoVITS/export_torch_script_v3v4.py:501-602]()

### Auxiliary Model Exports

Additional models are exported to support the complete inference pipeline:

**Diagram: Auxiliary Export Components**

```mermaid
graph TB
    subgraph "Text Feature Models"
        MyBertModel[MyBertModel<br/>Chinese BERT wrapper]
        BertModel[BertModel<br/>chinese-roberta-wwm-ext]
        TextEmbed[text_embedding<br/>Phoneme lookup]
    end
    
    subgraph "Audio Feature Models"
        SSLModel[SSLModel<br/>CNHubert wrapper]
        CNHubert[ssl_model<br/>chinese-hubert-base]
        Quantizer[quantizer<br/>ResidualVectorQuantizer]
    end
    
    subgraph "Exported Files"
        BERTFile[bert_model.pt<br/>TorchScript traced]
        SSLFile[ssl_model.pt<br/>TorchScript traced]
    end
    
    MyBertModel --> BertModel
    BertModel --> TextEmbed
    SSLModel --> CNHubert
    CNHubert --> Quantizer
    
    MyBertModel --> BERTFile
    SSLModel --> SSLFile
```

**BERT Model Export** (`export_torch_script.py:539-561`):
- Wraps `BertModel` from Chinese RoBERTa checkpoint
- Exports as `bert_model.pt` using `torch.jit.trace`
- Input: phoneme IDs with dynamic length
- Output: 1024-dim contextual embeddings

**SSL Model Export** (`export_torch_script.py:577-625`):
- Wraps CNHubert base model
- Exports as `ssl_model.pt` using `torch.jit.trace`
- Input: 16kHz audio with dynamic length
- Output: 768-dim SSL features transposed to `[B, 768, T]`

**Note**: ONNX export does not include auxiliary models - they must be run separately using PyTorch before calling ONNX models.

**Sources:** [GPT_SoVITS/export_torch_script.py:539-561](), [GPT_SoVITS/export_torch_script.py:577-625]()

## Export Functions and Usage

### ONNX Export Function

The main ONNX export entry point is `export()` in `onnx_export.py:277-396`:

```python
def export(vits_path, gpt_path, project_name, vits_model="v2")
```

**Parameters**:
- `vits_path` (str): Path to trained SoVITS checkpoint `.pth`
- `gpt_path` (str): Path to trained GPT checkpoint `.ckpt`
- `project_name` (str): Project name for output files
- `vits_model` (str): Model version, either `"v1"` or `"v2"`

**Outputs** (in `onnx/{project_name}/` directory):
- `{project_name}_t2s_encoder.onnx`: Text encoding component
- `{project_name}_t2s_fsdec.onnx`: First stage decoder
- `{project_name}_t2s_sdec.onnx`: Stage decoder for loop
- `{project_name}_vits.onnx`: VITS synthesizer
- `{project_name}.json`: Configuration metadata

**Configuration File** (`onnx_export.py:369-384`):
```json
{
    "Folder": "project_name",
    "Name": "project_name",
    "Type": "GPT-SoVits",
    "Rate": 32000,
    "NumLayers": 12,
    "EmbeddingDim": 512,
    "Dict": "BasicDict",
    "BertPath": "chinese-roberta-wwm-ext-large",
    "AddBlank": false
}
```

**Example Usage**:
```python
from onnx_export import export

export(
    vits_path="SoVITS_weights/model_e30_s3930.pth",
    gpt_path="GPT_weights/model-e25.ckpt",
    project_name="my_voice",
    vits_model="v2"
)
```

**Sources:** [GPT_SoVITS/onnx_export.py:277-396](), [GPT_SoVITS/onnx_export.py:369-384]()

### TorchScript Export Functions

#### V1/V2 Export Function

**Function Signature** (`export_torch_script.py:656-726`):
```python
def export(gpt_path, vits_path, ref_audio_path, ref_text, output_path,
          export_bert_and_ssl=False, device="cpu")
```

**Parameters**:
- `gpt_path` (str): Path to GPT checkpoint `.ckpt`
- `vits_path` (str): Path to SoVITS checkpoint `.pth`
- `ref_audio_path` (str): Reference audio WAV file
- `ref_text` (str): Phoneme sequence for reference audio
- `output_path` (str): Output directory for exported models
- `export_bert_and_ssl` (bool): Whether to export BERT and SSL models
- `device` (str): Device for export, `"cpu"` or `"cuda"`

**Outputs**:
- `t2s_model.pt`: Text-to-semantic model (TorchScript)
- `vq_model.pt`: VITS synthesis model (TorchScript)
- `gpt_sovits_model.pt`: Combined end-to-end model (optional)
- `bert_model.pt`: BERT text encoder (if `export_bert_and_ssl=True`)
- `ssl_model.pt`: CNHubert SSL extractor (if `export_bert_and_ssl=True`)

**Example**:
```python
from export_torch_script import export

export(
    gpt_path="GPT_weights/model-e25.ckpt",
    vits_path="SoVITS_weights/model_e30_s3930.pth",
    ref_audio_path="reference_audio.wav",
    ref_text="n i2 h ao3 w o3 sh i4",
    output_path="exported/",
    export_bert_and_ssl=True,
    device="cpu"
)
```

**Sources:** [GPT_SoVITS/export_torch_script.py:656-726]()

#### V2Pro Export Function

**Function Signature** (`export_torch_script.py:728-789`):
```python
def export_prov2(gpt_path, vits_path, version, ref_audio_path, ref_text, output_path,
                export_bert_and_ssl=False, device="cpu", is_half=True)
```

**Additional Features**:
- Includes speaker verification (SV) embeddings
- Supports `v2Pro` and `v2ProPlus` versions
- Enhanced speaker similarity through SV conditioning

**Sources:** [GPT_SoVITS/export_torch_script.py:728-789]()

#### V3/V4 Export Function

**Function Signature** (`export_torch_script_v3v4.py:702-923`):
```python
def export_1(gpt_path, sovits_path, version, ref_audio_path, ref_text, output_path)
```

**Parameters**:
- `version` (str): Model version, `"v3"` or `"v4"`

**Outputs**:
- `gpt_model.pt`: T2S model
- `sovits_model.pt`: Feature extraction model
- `cfm.pt`: Conditional Flow Matching model
- `bigvgan_model.pt`: BigVGAN vocoder (v3) or `hifigan_model.pt`: HiFiGAN vocoder (v4)
- Complete pipeline models: `GPTSoVITSV3` or `GPTSoVITSV4`

**Sources:** [GPT_SoVITS/export_torch_script_v3v4.py:702-923]()

### CLI Usage

**ONNX Export**:
```bash
python onnx_export.py
# Edit lines 393-396 in the script to set paths:
# gpt_path = "GPT_weights/model.ckpt"
# vits_path = "SoVITS_weights/model.pth"
# exp_path = "project_name"
```

**TorchScript V1/V2 Export**:
```bash
python export_torch_script.py \
    --gpt_model GPT_weights/model.ckpt \
    --sovits_model SoVITS_weights/model.pth \
    --ref_audio reference.wav \
    --ref_text "phoneme sequence" \
    --output_path exported/ \
    --export_common_model \
    --device cuda
```

**TorchScript V3/V4 Export**:
```bash
python export_torch_script_v3v4.py \
    --gpt_model GPT_weights/model.ckpt \
    --sovits_model SoVITS_weights/model.pth \
    --version v3 \
    --ref_audio reference.wav \
    --ref_text "phoneme sequence" \
    --output_path exported/
```

**Sources:** [GPT_SoVITS/export_torch_script.py:833-853](), [GPT_SoVITS/export_torch_script_v3v4.py:925-948]()

### Model Version Detection

The export system automatically detects model versions using different strategies:

#### TorchScript Version Detection

```mermaid
graph TD
    ModelFile["SoVITS Model File"] --> CheckWeight["Check enc_p.text_embedding.weight"]
    CheckWeight --> |"shape[0] == 322"| V1["symbols_v1<br/>Version v1"]
    CheckWeight --> |"shape[0] != 322"| V2["symbols_v2<br/>Version v2"]
    
    ConfigFile["Model Config"] --> CheckVersion["Check model.version"]
    CheckVersion --> V2Pro["Version v2Pro"]
    CheckVersion --> V2ProPlus["Version v2ProPlus"]
    CheckVersion --> V3["Version v3"]
    CheckVersion --> V4["Version v4"]
```

#### ONNX Version Detection

```mermaid
graph TD
    ONNXModel["ONNX Model"] --> CheckSymbols["Check symbols import"]
    CheckSymbols --> |"vits_model == 'v1'"| ONNXv1["symbols_v1"]
    CheckSymbols --> |"vits_model == 'v2'"| ONNXv2["symbols_v2"]
```

**Sources:** [GPT_SoVITS/export_torch_script.py:364-373](), [GPT_SoVITS/onnx_export.py:196-200](), [GPT_SoVITS/export_torch_script_v3v4.py:592-601]()

## TorchScript Optimization

### Tracing vs Scripting

The export system uses both tracing and scripting for different components:

| Component | Method | Reason |
|-----------|--------|---------|
| `T2SModel` | `torch.jit.script` | Control flow dependent |
| `VitsModel` | `torch.jit.trace` | Fixed computation graph |
| `SSLModel` | `torch.jit.trace` | Simple forward pass |
| Combined models | `torch.jit.trace` | End-to-end optimization |

**Sources:** [export_torch_script.py:654-676](), [export_torch_script_v3v4.py:806-820]()

### Dynamic Shape Handling

Dynamic shapes are marked for variable-length inputs:

```python
torch._dynamo.mark_dynamic(ssl_content, 2)
torch._dynamo.mark_dynamic(ref_audio_sr, 1)
torch._dynamo.mark_dynamic(ref_seq, 1)
torch._dynamo.mark_dynamic(text_seq, 1)
```

**Sources:** [export_torch_script.py:663-668]()

## Usage Example

```bash
python export_torch_script.py \
    --gpt_model GPT_weights/model.ckpt \
    --sovits_model SoVITS_weights/model.pth \
    --ref_audio reference.wav \
    --ref_text "Reference text content" \
    --output_path exported_models/ \
    --export_common_model \
    --device cuda
```

**Sources:** [export_torch_script.py:833-853]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This document explains how GPT-SoVITS handles batch processing for efficient generation of speech from multiple text inputs or long texts that require segmentation. Batch processing enables parallel inference and optimized resource utilization. For single-utterance inference workflows, see [TTS Inference Process](#7.1). For API integration details, see [REST API](#3.3).

## Overview

Batch processing in GPT-SoVITS provides two primary approaches:

1. **Fast Inference Mode**: A specialized interface (`inference_webui_fast.py`) optimized for batch operations
2. **Batch Parameters**: Configurable options in the API and TTS pipeline for controlling batching behavior

These mechanisms enable efficient processing of long texts, multiple requests, and parallel inference across text segments.

## Batch Processing Modes

### Fast Inference WebUI Selection

The system provides two inference interfaces that are selected based on the batch processing requirements:

```mermaid
graph TB
    User["User/API Request"]
    WebUI["webui.py<br/>change_tts_inference()"]
    BatchCheck{"batched_infer_enabled<br/>parameter?"}
    FastInfer["inference_webui_fast.py<br/>Batch-optimized interface"]
    StdInfer["inference_webui.py<br/>Standard interface"]
    
    User --> WebUI
    WebUI --> BatchCheck
    BatchCheck -->|"True"| FastInfer
    BatchCheck -->|"False"| StdInfer
    
    FastInfer --> Output["TTS Output"]
    StdInfer --> Output
```

Sources: [webui.py:331-363]()

The selection occurs in the `change_tts_inference` function, which spawns different inference processes:
- Line 334: Fast mode uses `inference_webui_fast.py`
- Line 336: Standard mode uses `inference_webui.py`

### Standard Mode with Batch Parameters

Even without the fast inference interface, batch processing is supported through configurable parameters that control text segmentation and parallel processing.

## Batch Processing Parameters

The following parameters control batch processing behavior across API endpoints:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch_size` | int | 1 | Number of semantic token sequences processed in parallel |
| `batch_threshold` | float | 0.75 | Threshold for splitting batches based on length variance |
| `split_bucket` | bool | True | Enable bucketing of similar-length segments for efficient batching |
| `parallel_infer` | bool | True | Enable parallel inference across text segments |
| `text_split_method` | str | "cut5" | Algorithm for splitting long text into segments |
| `fragment_interval` | float | 0.3 | Time interval (seconds) between concatenated audio fragments |

Sources: [api_v2.py:154-178](), [api.py:39-93]()

## API Batch Processing

### Request Structure

Both `api.py` and `api_v2.py` support batch parameters in GET and POST requests to the `/tts` endpoint.

**POST Request Structure**:
```json
{
    "text": "Long text requiring segmentation...",
    "text_lang": "zh",
    "ref_audio_path": "reference.wav",
    "prompt_lang": "zh",
    "prompt_text": "Reference transcript",
    "batch_size": 4,
    "batch_threshold": 0.75,
    "split_bucket": true,
    "parallel_infer": true,
    "text_split_method": "cut5",
    "fragment_interval": 0.3
}
```

Sources: [api_v2.py:22-48](), [api.py:39-93]()

### Batch Processing Pipeline

```mermaid
graph TB
    Request["API Request<br/>TTS_Request model"]
    Validate["check_params()<br/>Validate parameters"]
    Handle["tts_handle()<br/>async function"]
    Pipeline["tts_pipeline.run(req)<br/>TTS.run() method"]
    
    subgraph "Text Processing Layer"
        Segment["Text Segmentation<br/>text_split_method"]
        Bucket["split_bucket=True<br/>Group by length"]
        Threshold["Apply batch_threshold<br/>Create buckets"]
    end
    
    subgraph "Inference Layer"
        Parallel["parallel_infer=True<br/>Concurrent processing"]
        Batch["Batch Processing<br/>batch_size limit"]
        Generate["Model Inference<br/>GPT + VITS"]
    end
    
    Merge["Merge Audio Fragments<br/>fragment_interval spacing"]
    Response["StreamingResponse or<br/>Complete Audio"]
    
    Request --> Validate
    Validate --> Handle
    Handle --> Pipeline
    Pipeline --> Segment
    Segment --> Bucket
    Bucket --> Threshold
    Threshold --> Parallel
    Parallel --> Batch
    Batch --> Generate
    Generate --> Merge
    Merge --> Response
```

Sources: [api_v2.py:345-446](), [api.py:809-1031]()

## Text Segmentation Strategies

The `text_split_method` parameter determines how long texts are divided into processable segments before batching.

### Available Segmentation Methods

The system supports multiple text segmentation strategies retrieved via `get_cut_method_names()`:

- `cut0`: No splitting (process entire text)
- `cut1`: Split by sentence boundaries
- `cut2`: Split by punctuation marks
- `cut3`: Split by character limit
- `cut4`: Split by semantic boundaries
- `cut5`: Balanced splitting (default, optimizes for quality and efficiency)

Sources: [api_v2.py:131](), [GPT_SoVITS/TTS_infer_pack/TTS.py:35]()

### Segmentation and Batching Flow

```mermaid
graph LR
    LongText["Long Input Text<br/>Multiple sentences"]
    Segment["Text Segmentation<br/>text_split_method=cut5"]
    
    S1["Segment 1<br/>Length: 50"]
    S2["Segment 2<br/>Length: 48"]
    S3["Segment 3<br/>Length: 120"]
    S4["Segment 4<br/>Length: 52"]
    
    LongText --> Segment
    Segment --> S1
    Segment --> S2
    Segment --> S3
    Segment --> S4
    
    S1 --> Batch1["Batch 1<br/>batch_size=2<br/>Similar lengths"]
    S2 --> Batch1
    S3 --> Batch2["Batch 2<br/>batch_size=1<br/>Different length"]
    S4 --> Batch3["Batch 3<br/>batch_size=1"]
```

Sources: [api_v2.py:312-343](), [api_v2.py:361]()

## Bucket Splitting Algorithm

When `split_bucket=True`, segments are grouped by similar lengths to minimize padding overhead and maximize GPU utilization.

### Bucket Creation Logic

```mermaid
graph TB
    Segments["Text Segments<br/>S1, S2, ..., Sn"]
    Measure["Measure Lengths<br/>Count tokens/chars"]
    Sort["Sort by Length<br/>Ascending order"]
    Variance{"Length Variance<br/>> batch_threshold?"}
    
    CreateBuckets["Create Multiple Buckets<br/>Group similar lengths"]
    SingleBucket["Single Bucket<br/>All segments together"]
    
    BatchProcess["Process Each Bucket<br/>with batch_size limit"]
    
    Segments --> Measure
    Measure --> Sort
    Sort --> Variance
    Variance -->|"Yes<br/>High variance"| CreateBuckets
    Variance -->|"No<br/>Low variance"| SingleBucket
    CreateBuckets --> BatchProcess
    SingleBucket --> BatchProcess
```

**Algorithm**: The `batch_threshold` parameter (default 0.75) controls bucket splitting. If the ratio of min_length/max_length in a potential bucket falls below this threshold, segments are split into separate buckets to reduce padding.

Sources: [api_v2.py:166-167]()

## Parallel Inference

When `parallel_infer=True`, the system processes multiple text segments concurrently through both GPT and VITS stages.

### Parallel Processing Architecture

```mermaid
graph TB
    Input["Segmented Text Batch<br/>batch_size segments"]
    
    subgraph "Stage 1: Text2Semantic"
        T2S["Text2SemanticLightningModule<br/>t2s_model"]
        P1["Semantic tokens 1"]
        P2["Semantic tokens 2"]
        Pn["Semantic tokens N"]
    end
    
    subgraph "Stage 2: Semantic2Audio"
        VITS["SynthesizerTrn/TrnV3<br/>vits_model"]
        V1["Audio waveform 1"]
        V2["Audio waveform 2"]
        Vn["Audio waveform N"]
    end
    
    Input --> T2S
    T2S --> P1
    T2S --> P2
    T2S --> Pn
    
    P1 --> VITS
    P2 --> VITS
    Pn --> VITS
    
    VITS --> V1
    VITS --> V2
    VITS --> Vn
    
    V1 --> Concat["Concatenate with<br/>fragment_interval"]
    V2 --> Concat
    Vn --> Concat
    Concat --> Output["Final Audio Output"]
```

Sources: [api_v2.py:173](), [GPT_SoVITS/TTS_infer_pack/TTS.py:421-466]()

**Processing Flow**:
1. Text segments are encoded to phonemes with BERT features
2. GPT model generates semantic tokens for each segment (can be parallelized)
3. VITS model synthesizes audio from semantic tokens (parallelizable)
4. Audio fragments are concatenated with `fragment_interval` spacing

## TTS Pipeline Integration

Batch processing is integrated into the core `TTS` class that orchestrates the inference pipeline.

### Key Components

```mermaid
classDiagram
    class TTS {
        +TTS_Config configs
        +Text2SemanticLightningModule t2s_model
        +SynthesizerTrn vits_model
        +AutoModelForMaskedLM bert_model
        +CNHubert cnhuhbert_model
        +TextPreprocessor text_preprocessor
        +run(req: dict) Generator
        +set_ref_audio(ref_audio_path: str)
        +_init_models()
    }
    
    class TTS_Config {
        +str device
        +bool is_half
        +str version
        +int max_sec
        +int hz
        +str sampling_rate
        +update_configs() dict
        +save_configs()
    }
    
    class TextPreprocessor {
        +AutoModelForMaskedLM bert_model
        +AutoTokenizer bert_tokenizer
        +torch.device device
        +process(text, lang)
        +get_phonemes_and_bert()
    }
    
    TTS --> TTS_Config : "uses"
    TTS --> TextPreprocessor : "uses"
```

**TTS.run() Method**: The main entry point for batch inference, accepting a request dictionary with batch parameters and yielding audio chunks.

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:421-466](), [GPT_SoVITS/TTS_infer_pack/TTS.py:217-419](), [GPT_SoVITS/TTS_infer_pack/TTS.py:448-450]()

## Streaming Mode with Batching

Batch processing can be combined with streaming for real-time audio generation as segments are processed.

### Streaming Modes

| Mode Value | Type | Description | Latency | Quality |
|------------|------|-------------|---------|---------|
| 0 | int or False | Disabled - return complete audio | Highest | Best |
| 1 | int or True | Best quality - complete segments | High | Best |
| 2 | int | Medium - chunked streaming | Medium | Good |
| 3 | int | Fast - minimal chunks | Lowest | Acceptable |

Sources: [api_v2.py:172](), [api_v2.py:44]()

### Streaming Batch Processing Flow

```mermaid
graph TB
    Request["Request<br/>streaming_mode=2<br/>batch_size=2"]
    
    subgraph "Batch 1"
        Seg1["Segment 1"]
        Seg2["Segment 2"]
        Process1["Process Batch"]
        Stream1["Stream Chunk"]
    end
    
    subgraph "Batch 2"
        Seg3["Segment 3"]
        Seg4["Segment 4"]
        Process2["Process Batch"]
        Stream2["Stream Chunk"]
    end
    
    Request --> Seg1
    Request --> Seg2
    Seg1 --> Process1
    Seg2 --> Process1
    Process1 --> Stream1
    Stream1 --> Client1["Client receives<br/>audio chunk 1"]
    
    Stream1 --> Seg3
    Stream1 --> Seg4
    Seg3 --> Process2
    Seg4 --> Process2
    Process2 --> Stream2
    Stream2 --> Client2["Client receives<br/>audio chunk 2"]
```

**Streaming Implementation**: In `tts_handle()` function, when `streaming_mode` is enabled, a generator function yields audio chunks as they are produced, wrapped with appropriate headers for WAV format.

Sources: [api_v2.py:388-438]()

### Streaming-Specific Parameters

- `overlap_length` (int, default 2): Number of semantic tokens overlapping between chunks to ensure smooth transitions
- `min_chunk_length` (int, default 16): Minimum semantic token length per chunk, directly affects audio chunk duration

Sources: [api_v2.py:177-178](), [api_v2.py:45-46]()

## Performance Considerations

### Batch Size Selection

Optimal `batch_size` depends on available GPU memory. The system in `config.py` automatically determines default batch sizes based on detected hardware:

**Auto-Configuration Logic**:
```python
# From config.py logic
if is_gpu_ok:
    minmem = min(mem)
    default_batch_size = int(minmem // 2 if version not in v3v4set else minmem // 8)
else:
    default_batch_size = int(psutil.virtual_memory().total / 1024 / 1024 / 1024 / 4)
```

**Recommendations**:
- V1/V2/V2Pro models: `batch_size = GPU_memory_GB // 2`
- V3/V4 models: `batch_size = GPU_memory_GB // 8` (CFM models require more memory)

Sources: [webui.py:104-139](), [config.py:148-196]()

### Memory Management Strategy

```mermaid
graph LR
    Input["Input Batch<br/>N segments"]
    
    subgraph "Memory Check"
        Detect["Detect GPU Memory<br/>get_device_dtype_sm()"]
        Calc["Calculate max batch_size<br/>Based on available memory"]
        Adjust["Adjust if needed<br/>Prevent OOM"]
    end
    
    Allocate["Allocate Tensors<br/>For current batch"]
    Process["Batch Inference<br/>GPT + VITS"]
    Clear["torch.cuda.empty_cache()<br/>Free unused memory"]
    
    Input --> Detect
    Detect --> Calc
    Calc --> Adjust
    Adjust --> Allocate
    Allocate --> Process
    Process --> Clear
    Clear --> Output["Audio Output"]
```

**Memory Management**: The system uses half precision (`is_half=True`) when supported to reduce memory usage. Automatic detection in `config.py` determines precision based on GPU compute capability.

Sources: [config.py:148-196](), [GPT_SoVITS/TTS_infer_pack/TTS.py:691-728]()

## Environment Configuration

### Configuration Files

**tts_infer.yaml**: Stores default inference settings including device and precision
```yaml
custom:
  device: cuda
  is_half: true
  version: v2
  t2s_weights_path: path/to/gpt.ckpt
  vits_weights_path: path/to/sovits.pth
  # ... other versions
```

Sources: [GPT_SoVITS/configs/tts_infer.yaml:1-57]()

### Runtime Configuration via config.py

The `config.py` module manages:
- GPU detection and device selection via `get_device_dtype_sm()`
- Memory-based batch size defaults
- Precision settings based on hardware capabilities

**Key Variables**:
- `infer_device`: Selected inference device
- `is_half`: Whether to use FP16 precision
- `IS_GPU`: Boolean indicating GPU availability
- `memset`: Set of available GPU memory sizes

Sources: [config.py:1-219](), [config.py:148-196]()

## Error Handling

The batch processing system includes comprehensive error handling:

### Common Error Scenarios

1. **Parameter Validation**: `check_params()` validates all batch parameters before processing
2. **Out of Memory**: Automatically caught and returns error with suggestion to reduce `batch_size`
3. **Model Loading Failures**: Gracefully falls back to CPU if GPU unavailable
4. **Invalid Text Split Method**: Returns HTTP 400 with list of valid methods

**Error Response Format**:
```json
{
    "code": 400,
    "message": "tts failed",
    "Exception": "CUDA out of memory. Tried to allocate X GB..."
}
```

Sources: [api_v2.py:305-342](), [api_v2.py:444-445]()

## Usage Examples

### Example 1: Basic Batch Processing via API

```python
import requests

url = "http://127.0.0.1:9880/tts"
payload = {
    "text": "这是一段很长的文本，需要分段处理才能高效生成语音。系统会自动将文本切分成多个片段。",
    "text_lang": "zh",
    "ref_audio_path": "reference.wav",
    "prompt_lang": "zh",
    "prompt_text": "参考音频的文本内容",
    "batch_size": 4,
    "batch_threshold": 0.75,
    "split_bucket": True,
    "parallel_infer": True,
    "text_split_method": "cut5"
}

response = requests.post(url, json=payload)
with open("output.wav", "wb") as f:
    f.write(response.content)
```

### Example 2: Streaming Batch Processing

```python
import requests

url = "http://127.0.0.1:9880/tts"
payload = {
    "text": "长文本内容用于实时流式生成...",
    "text_lang": "zh",
    "ref_audio_path": "reference.wav",
    "prompt_lang": "zh",
    "streaming_mode": 2,  # Medium quality streaming
    "batch_size": 2,
    "overlap_length": 2,
    "min_chunk_length": 16,
    "parallel_infer": True
}

response = requests.post(url, json=payload, stream=True)
for chunk in response.iter_content(chunk_size=4096):
    if chunk:
        # Process or play audio chunk in real-time
        audio_player.play(chunk)
```

### Example 3: Launching Fast Batch Inference via WebUI

The fast batch inference mode is enabled through the WebUI's `change_tts_inference` function:

```python
# In webui.py
change_tts_inference(
    bert_path="GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large",
    cnhubert_base_path="GPT_SoVITS/pretrained_models/chinese-hubert-base",
    gpu_number="0",
    gpt_path="path/to/gpt_model.ckpt",
    sovits_path="path/to/sovits_model.pth",
    batched_infer_enabled=True  # Enable fast batch mode
)
```

This spawns `inference_webui_fast.py` instead of the standard interface.

Sources: [webui.py:331-363]()

## Integration with Other Components

Batch processing interacts with multiple system components:

- **Text Processing Pipeline** ([#2.2](#2.2)): Provides language detection and normalization before segmentation
- **Core Model Architectures** ([#2.1](#2.1)): GPT and VITS models process batched tensor inputs
- **Training Pipeline** ([#2.3](#2.3)): Training also uses batch processing for efficiency
- **Inference Pipeline** ([#7.1](#7.1)): Core TTS pipeline orchestrates batch processing
- **REST API** ([#3.3](#3.3)): Exposes batch parameters through API endpoints

## Summary

GPT-SoVITS batch processing provides:

1. **Dual Interface Options**: Standard and optimized fast inference modes
2. **Configurable Parameters**: Fine-grained control over batching strategy via `batch_size`, `batch_threshold`, `split_bucket`
3. **Intelligent Segmentation**: Multiple text splitting methods with automatic bucketing
4. **Parallel Inference**: Concurrent processing of segments when `parallel_infer=True`
5. **Streaming Support**: Real-time audio generation with batch processing
6. **Memory Optimization**: Automatic batch size adjustment based on available GPU memory
7. **API Integration**: Full batch processing support through REST endpoints

These capabilities enable efficient processing of long texts, multiple requests, and resource-constrained scenarios while maintaining audio quality.

Sources: [webui.py:1-1529](), [api_v2.py:1-577](), [api.py:1-1500](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1-1400](), [config.py:1-219]()

---

# Page: Utilities and Supporting Systems

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api.py](api.py)
- [config.py](config.py)
- [tools/my_utils.py](tools/my_utils.py)
- [tools/slice_audio.py](tools/slice_audio.py)
- [tools/slicer2.py](tools/slicer2.py)
- [tools/subfix_webui.py](tools/subfix_webui.py)
- [tools/uvr5/webui.py](tools/uvr5/webui.py)
- [webui.py](webui.py)

</details>



This document covers the utility functions, development tools, and support systems that facilitate GPT-SoVITS operations but are not part of the core TTS pipeline. These include common helper functions, dataset management tools, audio processing utilities, internationalization support, and development aids.

For information about the core TTS inference process, see [Inference Pipeline](#2.4). For training-specific tools, see [Training Pipeline](#2.3). For audio separation and ASR tools integrated into the main workflow, see [Data Preparation](#5).

## Common Utility Functions

The [`tools/my_utils.py`]() module provides essential utility functions used throughout the GPT-SoVITS codebase for audio loading, path handling, file validation, and system setup.

### Core Utility Functions

```mermaid
graph TB
    subgraph "Audio Processing"
        load_audio["load_audio()"]
        clean_path["clean_path()"]
    end
    
    subgraph "File Validation"
        check_for_existance["check_for_existance()"]
        check_details["check_details()"]
    end
    
    subgraph "CUDA Setup"
        load_cudnn["load_cudnn()"]
        load_nvrtc["load_nvrtc()"]
    end
    
    subgraph "External Dependencies"
        ffmpeg["ffmpeg"]
        torch["torch"]
        gradio["gr.Warning()"]
    end
    
    load_audio --> ffmpeg
    load_audio --> clean_path
    check_for_existance --> gradio
    check_details --> gradio
    load_cudnn --> torch
    load_nvrtc --> torch
```

**Audio Loading and Path Management**

The `load_audio()` function provides robust audio file loading with automatic format conversion and resampling:

- Uses FFmpeg for format conversion and resampling
- Supports mono channel conversion
- Handles various audio formats through FFmpeg
- Includes path cleaning with `clean_path()` to handle whitespace and encoding issues

**File Validation System**

The validation functions ensure data integrity before training or processing:

- `check_for_existance()` validates file and directory existence for training datasets
- `check_details()` performs deeper validation of dataset structure and content
- Provides user feedback through Gradio warnings for missing components

**CUDA Library Management**

Platform-specific CUDA library loading functions ensure proper GPU acceleration:

- `load_cudnn()` loads cuDNN libraries on Windows and Linux
- `load_nvrtc()` loads NVRTC (NVIDIA Runtime Compilation) libraries
- Handles DLL/SO file discovery and loading with error handling

Sources: [tools/my_utils.py:16-37](), [tools/my_utils.py:49-87](), [tools/my_utils.py:140-185](), [tools/my_utils.py:187-232]()

## Dataset Management Tools

### Audio Annotation WebUI

The [`tools/subfix_webui.py`]() provides a specialized web interface for dataset annotation and correction, essential for preparing high-quality training data.

```mermaid
graph TB
    subgraph "Data Loading"
        set_global["set_global()"]
        b_load_file["b_load_file()"]
        b_load_json["b_load_json()"]
        b_load_list["b_load_list()"]
    end
    
    subgraph "Data Management"
        reload_data["reload_data()"]
        b_change_index["b_change_index()"]
        b_submit_change["b_submit_change()"]
    end
    
    subgraph "Audio Operations"
        b_audio_split["b_audio_split()"]
        b_merge_audio["b_merge_audio()"]
        b_delete_audio["b_delete_audio()"]
        get_next_path["get_next_path()"]
    end
    
    subgraph "File I/O"
        b_save_json["b_save_json()"]
        b_save_list["b_save_list()"]
        b_save_file["b_save_file()"]
    end
    
    subgraph "UI State"
        g_data_json["g_data_json"]
        g_index["g_index"]
        g_batch["g_batch"]
    end
    
    set_global --> b_load_file
    b_load_file --> b_load_json
    b_load_file --> b_load_list
    reload_data --> g_data_json
    b_change_index --> reload_data
    b_submit_change --> g_data_json
    b_audio_split --> get_next_path
    b_merge_audio --> g_data_json
    b_save_file --> b_save_json
    b_save_file --> b_save_list
```

**Core Features**

The annotation tool supports both JSON and list file formats for dataset management:

| Feature | Function | Description |
|---------|----------|-------------|
| Text Editing | `b_submit_change()` | Manual text correction and annotation |
| Audio Splitting | `b_audio_split()` | Split audio at specified timestamps |
| Audio Merging | `b_merge_audio()` | Combine multiple audio segments |
| Batch Navigation | `b_change_index()` | Navigate through large datasets |
| Data Persistence | `b_save_file()` | Save changes to disk |

**Audio Processing Capabilities**

The tool provides direct audio manipulation within the annotation interface:

- **Audio Splitting**: Creates new segments at specified breakpoints using `librosa` and `soundfile`
- **Audio Merging**: Combines selected segments with configurable silence intervals
- **Path Management**: Automatically generates unique filenames for new audio segments
- **Batch Processing**: Handles multiple files with pagination controls

**Data Format Support**

Supports two primary dataset formats:
- **JSON Format**: Structured data with configurable key mappings
- **List Format**: Pipe-separated format (`wav_path|speaker_name|language|text`)

Sources: [tools/subfix_webui.py:275-294](), [tools/subfix_webui.py:148-175](), [tools/subfix_webui.py:177-218](), [tools/subfix_webui.py:221-266]()

## Audio Processing Utilities

### UVR5 Audio Source Separation

The UVR5 (Ultimate Vocal Remover 5) system provides advanced audio source separation capabilities for vocal/instrumental separation and audio enhancement, essential for preparing clean training data.

#### MDX-Net Audio Separation

The [`tools/uvr5/mdxnet.py`]() implements MDX-Net models for high-quality audio source separation and dereverb processing.

```mermaid
graph TB
    subgraph "MDX-Net Core Classes"
        ConvTDFNetTrim["ConvTDFNetTrim"]
        Predictor["Predictor"]
        MDXNetDereverb["MDXNetDereverb"]
    end
    
    subgraph "Audio Processing Pipeline"
        stft["stft()"]
        istft["istft()"]
        demix["demix()"]
        demix_base["demix_base()"]
    end
    
    subgraph "Model Infrastructure"
        onnx_session["ort.InferenceSession"]
        model_loading["ONNX Model Loading"]
        device_config["Device Configuration"]
    end
    
    subgraph "Output Management"
        prediction_func["prediction()"]
        audio_export["Audio Export"]
        format_conversion["Format Conversion"]
    end
    
    ConvTDFNetTrim --> stft
    ConvTDFNetTrim --> istft
    Predictor --> demix
    Predictor --> onnx_session
    MDXNetDereverb --> Predictor
    demix --> demix_base
    demix_base --> prediction_func
    model_loading --> onnx_session
    prediction_func --> audio_export
    audio_export --> format_conversion
```

**Core Classes and Functions**

| Class/Function | Purpose | Key Features |
|----------------|---------|--------------|
| `ConvTDFNetTrim` | STFT/ISTFT processing for audio tensors | Handles chunking, windowing, frequency padding |
| `Predictor` | ONNX model inference coordinator | Manages model loading, chunked processing, denoising |
| `MDXNetDereverb` | Dereverb-specific processing | Specialized for removing reverb and delay effects |
| `demix()` | High-level separation interface | Handles audio segmentation and margin processing |
| `prediction()` | File I/O and format conversion | Supports wav, flac, mp3 output formats |

**Processing Workflow**

The MDX-Net separation process follows a structured pipeline:

1. **Model Initialization**: Loads ONNX models with CUDA/DML/CPU execution providers
2. **Audio Segmentation**: Splits input into overlapping chunks with configurable margins
3. **STFT Processing**: Converts audio to frequency domain using `ConvTDFNetTrim.stft()`
4. **Neural Separation**: Applies trained model to separate sources
5. **ISTFT Reconstruction**: Converts back to time domain using `ConvTDFNetTrim.istft()`
6. **Output Generation**: Saves separated vocals and accompaniment

Sources: [tools/uvr5/mdxnet.py:15-71](), [tools/uvr5/mdxnet.py:74-123](), [tools/uvr5/mdxnet.py:208-224]()

#### VR Audio Processing Models

The [`tools/uvr5/vr.py`]() implements Vocal Removal (VR) models for vocal/instrumental separation and echo removal using multi-band processing.

```mermaid
graph TB
    subgraph "VR Model Classes"
        AudioPre["AudioPre"]
        AudioPreDeEcho["AudioPreDeEcho"]
        ModelParameters["ModelParameters"]
    end
    
    subgraph "Multi-band Processing"
        band_processing["Multi-band STFT"]
        spec_combination["spec_utils.combine_spectrograms()"]
        high_end_processing["High-end Processing"]
    end
    
    subgraph "Neural Network Components"
        CascadedASPPNet["Nets.CascadedASPPNet"]
        CascadedNet["CascadedNet"]
        inference_func["inference()"]
    end
    
    subgraph "Audio Reconstruction"
        mask_application["Mask Application"]
        spectrogram_separation["Spectrogram Separation"]
        wave_reconstruction["spec_utils.cmb_spectrogram_to_wave()"]
    end
    
    AudioPre --> ModelParameters
    AudioPre --> CascadedASPPNet
    AudioPreDeEcho --> CascadedNet
    ModelParameters --> band_processing
    band_processing --> spec_combination
    CascadedASPPNet --> inference_func
    CascadedNet --> inference_func
    inference_func --> mask_application
    mask_application --> spectrogram_separation
    spectrogram_separation --> wave_reconstruction
    high_end_processing --> wave_reconstruction
```

**Model Architecture Details**

| Component | Function | Technical Details |
|-----------|----------|------------------|
| `AudioPre` | Standard vocal separation | Uses 4-band processing with `CascadedASPPNet` |
| `AudioPreDeEcho` | Echo/delay removal | Uses `CascadedNet` with 48/64 output channels |
| `ModelParameters` | Band configuration | Loads from `modelparams/4band_v2.json` or `4band_v3.json` |
| Multi-band STFT | Frequency analysis | Processes different frequency bands separately |
| High-end Processing | Frequency reconstruction | Uses mirroring for high-frequency content |

**Processing Features**

- **Multi-band Architecture**: Separate processing for different frequency ranges
- **Aggressive Processing**: Configurable aggressiveness levels for separation quality
- **Format Support**: Output in WAV, FLAC, or other formats via FFmpeg conversion
- **Memory Management**: Chunked processing for large files
- **Quality Options**: TTA (Test Time Augmentation) for improved results

Sources: [tools/uvr5/vr.py:19-44](), [tools/uvr5/vr.py:190-216](), [tools/uvr5/vr.py:45-188]()

### Audio Slicing Tool

The [`tools/slice_audio.py`]() provides automated audio segmentation functionality used in dataset preparation workflows.

```mermaid
graph LR
    subgraph "Input Processing"
        inp["Audio Input<br/>(File or Directory)"]
        input_validation["Input Validation"]
    end
    
    subgraph "Slicer Configuration"
        slicer_params["Slicer Parameters<br/>sr=32000<br/>threshold<br/>min_length<br/>min_interval<br/>hop_size<br/>max_sil_kept"]
        slicer_init["Slicer(sr=32000)"]
    end
    
    subgraph "Processing Pipeline"
        load_audio_func["load_audio()"]
        slice_audio["slicer.slice()"]
        save_segments["Save Audio Segments"]
    end
    
    subgraph "Output Management"
        opt_root["Output Directory"]
        audio_segments["Segmented Audio Files"]
    end
    
    inp --> input_validation
    input_validation --> load_audio_func
    slicer_params --> slicer_init
    load_audio_func --> slice_audio
    slicer_init --> slice_audio
    slice_audio --> save_segments
    save_segments --> opt_root
    opt_root --> audio_segments
```

**Slicing Parameters**

The audio slicer accepts configurable parameters for optimal segmentation:

| Parameter | Purpose | Default/Range |
|-----------|---------|---------------|
| `threshold` | Volume threshold for silence detection | User-defined |
| `min_length` | Minimum segment length | User-defined |
| `min_interval` | Minimum interval between cuts | User-defined |
| `hop_size` | Analysis window hop size | User-defined |
| `max_sil_kept` | Maximum silence to retain | User-defined |
| `_max` | Amplitude normalization factor | User-defined |
| `alpha` | Audio mixing ratio | User-defined |

**Processing Workflow**

The slicing process handles both single files and batch directory processing:

1. **Input Validation**: Checks if input is file or directory
2. **Audio Loading**: Uses `load_audio()` from `my_utils` for robust file handling
3. **Segmentation**: Applies `Slicer` algorithm with silence detection
4. **Output Management**: Saves segments to organized output directory structure

Sources: [tools/slice_audio.py:13-22](), [tools/slice_audio.py:1-11]()

## Internationalization System

The internationalization system provides multi-language support for GPT-SoVITS user interfaces through a centralized translation management system.

### I18n Architecture

```mermaid
graph TB
    subgraph "Core I18n System"
        I18nAuto["I18nAuto Class"]
        scan_language_list["scan_language_list()"]
        language_detection["Language Detection"]
    end
    
    subgraph "Locale Files"
        en_US["en_US.json"]
        zh_CN["zh_CN.json"]
        ja_JP["ja_JP.json"]
        es_ES["es_ES.json"]
        fr_FR["fr_FR.json"]
        ru_RU["ru_RU.json"]
        other_locales["...other locales"]
    end
    
    subgraph "Translation Keys"
        ui_strings["UI String Keys"]
        error_messages["Error Message Keys"]
        tooltips["Tooltip Keys"]
        model_descriptions["Model Description Keys"]
    end
    
    subgraph "Integration Points"
        webui["webui.py"]
        inference_webui["inference_webui.py"]
        subfix_webui["subfix_webui.py"]
    end
    
    I18nAuto --> scan_language_list
    I18nAuto --> language_detection
    
    en_US --> I18nAuto
    zh_CN --> I18nAuto
    ja_JP --> I18nAuto
    es_ES --> I18nAuto
    fr_FR --> I18nAuto
    ru_RU --> I18nAuto
    other_locales --> I18nAuto
    
    ui_strings --> I18nAuto
    error_messages --> I18nAuto
    tooltips --> I18nAuto
    model_descriptions --> I18nAuto
    
    I18nAuto --> webui
    I18nAuto --> inference_webui
    I18nAuto --> subfix_webui
```

**Supported Languages**

The system currently supports the following languages with complete translation files:

| Language | Locale Code | File |
|----------|-------------|------|
| English | `en_US` | `tools/i18n/locale/en_US.json` |
| Simplified Chinese | `zh_CN` | `tools/i18n/locale/zh_CN.json` |
| Traditional Chinese | `zh_TW` | `tools/i18n/locale/zh_TW.json` |
| Hong Kong Chinese | `zh_HK` | `tools/i18n/locale/zh_HK.json` |
| Singapore Chinese | `zh_SG` | `tools/i18n/locale/zh_SG.json` |
| Japanese | `ja_JP` | `tools/i18n/locale/ja_JP.json` |
| Spanish | `es_ES` | `tools/i18n/locale/es_ES.json` |
| French | `fr_FR` | `tools/i18n/locale/fr_FR.json` |
| Italian | `it_IT` | `tools/i18n/locale/it_IT.json` |
| Russian | `ru_RU` | `tools/i18n/locale/ru_RU.json` |
| Turkish | `tr_TR` | `tools/i18n/locale/tr_TR.json` |

**Translation Coverage**

Each locale file contains translations for major system components:

- **UI Elements**: Button labels, form fields, navigation elements
- **Training Messages**: GPT training, SoVITS training, model information
- **Error Handling**: File validation, path errors, model loading issues
- **Tool Descriptions**: UVR5, ASR, audio processing tools
- **Parameter Explanations**: Training parameters, inference settings

**Integration Pattern**

The i18n system integrates into GPT-SoVITS applications through a consistent pattern:

```python
from tools.i18n.i18n import I18nAuto
i18n = I18nAuto(language=language)
# Usage: i18n("translation_key")
```

Sources: [tools/subfix_webui.py:2-4](), [tools/my_utils.py:11-13](), [tools/i18n/locale/en_US.json:1-226](), [tools/i18n/locale/zh_CN.json:1-226]()

## Development and Configuration Tools

### System Configuration Management

The utilities system provides essential configuration and development support functions that ensure consistent operation across different environments and hardware configurations.

```mermaid
graph TB
    subgraph "Environment Setup"
        cuda_detection["CUDA Detection"]
        library_loading["Library Loading"]
        path_validation["Path Validation"]
    end
    
    subgraph "Hardware Optimization"
        load_cudnn_func["load_cudnn()"]
        load_nvrtc_func["load_nvrtc()"]
        gpu_setup["GPU Setup"]
    end
    
    subgraph "Cross-Platform Support"
        windows_dlls["Windows DLL Loading"]
        linux_so["Linux SO Loading"]
        platform_detection["Platform Detection"]
    end
    
    subgraph "Error Handling"
        validation_warnings["Validation Warnings"]
        missing_file_detection["Missing File Detection"]
        user_feedback["User Feedback"]
    end
    
    cuda_detection --> load_cudnn_func
    cuda_detection --> load_nvrtc_func
    load_cudnn_func --> windows_dlls
    load_cudnn_func --> linux_so
    load_nvrtc_func --> windows_dlls
    load_nvrtc_func --> linux_so
    path_validation --> validation_warnings
    validation_warnings --> user_feedback
    missing_file_detection --> user_feedback
```

**CUDA Environment Management**

The system automatically detects and configures CUDA libraries for optimal GPU performance:

- **Dynamic Library Loading**: Automatically discovers and loads cuDNN and NVRTC libraries
- **Platform Compatibility**: Handles Windows (`.dll`) and Linux (`.so`) library formats
- **Error Recovery**: Graceful fallback when CUDA is unavailable or misconfigured
- **Path Discovery**: Searches standard PyTorch installation paths for required libraries

**Dataset Validation Framework**

Comprehensive validation ensures data integrity before expensive training operations:

- **Training Dataset Validation**: Verifies presence of required files (BERT features, Hubert features, audio files, semantic tokens)
- **Path Structure Checking**: Validates expected directory structure and file naming conventions
- **Content Validation**: Performs basic checks on file contents and formats
- **User Feedback Integration**: Provides clear error messages through Gradio interface

**Cross-Platform Audio Handling**

Robust audio processing capabilities across different operating systems:

- **FFmpeg Integration**: Leverages FFmpeg for universal audio format support
- **Path Normalization**: Handles platform-specific path separators and encoding issues
- **Error Handling**: Provides descriptive error messages for audio loading failures

Sources: [tools/my_utils.py:140-165](), [tools/my_utils.py:187-232](), [tools/my_utils.py:49-87](), [tools/my_utils.py:90-138]()

---

# Page: Audio Processing Utilities

# Audio Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/my_utils.py](tools/my_utils.py)
- [tools/slice_audio.py](tools/slice_audio.py)
- [tools/slicer2.py](tools/slicer2.py)
- [tools/subfix_webui.py](tools/subfix_webui.py)
- [tools/uvr5/webui.py](tools/uvr5/webui.py)

</details>



## Purpose and Scope

This document covers the audio processing utilities in GPT-SoVITS that handle audio file loading, path manipulation, silence-based segmentation, vocal separation, and dataset annotation. These utilities are primarily located in the `tools/` directory and serve as foundational components for the data preparation pipeline.

For information about the complete data preparation workflow that uses these utilities, see [Data Preparation](#5). For ASR transcription tools, see [Automatic Speech Recognition](#5.2). For feature extraction processes, see [Feature Extraction Scripts](#5.3).

---

## System Overview

The audio processing utilities provide three main categories of functionality:

1. **Core Utilities** - Basic audio loading, path cleaning, and file validation
2. **Preprocessing Tools** - Vocal separation (UVR5) and silence-based slicing
3. **Annotation Tools** - Manual dataset curation and audio editing

```mermaid
graph TB
    subgraph "Raw Audio Input"
        RawFiles["Raw Audio Files<br/>*.wav, *.mp3, *.flac"]
        MixedAudio["Mixed Audio<br/>BGM + Vocals"]
        LongAudio["Long Recordings<br/>Minutes to Hours"]
    end
    
    subgraph "Core Utilities (my_utils.py)"
        LoadAudio["load_audio()<br/>FFmpeg-based Loading<br/>Resampling to Target SR"]
        CleanPath["clean_path()<br/>Path Normalization<br/>Whitespace/Quote Removal"]
        CheckExist["check_for_existance()<br/>File Validation<br/>Dataset Completeness"]
    end
    
    subgraph "UVR5 Vocal Separation (tools/uvr5/)"
        UVRModels["Model Selection<br/>HP2/HP3/HP5<br/>MDXNet/Roformer<br/>DeEcho/DeReverb"]
        UVRPrep["AudioPre/AudioPreDeEcho<br/>Model Loading<br/>Preprocessing"]
        UVRProcess["Separation Process<br/>Vocal Track<br/>Instrumental Track"]
    end
    
    subgraph "Audio Slicing (slicer2.py)"
        SlicerClass["Slicer Class<br/>RMS-based Detection<br/>Configurable Parameters"]
        RMSCalc["get_rms()<br/>Frame-level Volume<br/>Silence Thresholding"]
        SliceLogic["slice() Method<br/>Segment Generation<br/>Start/End Frames"]
    end
    
    subgraph "Annotation Tool (subfix_webui.py)"
        BatchDisplay["Batch Display<br/>Audio + Text Pairs<br/>Pagination"]
        AudioSplit["b_audio_split()<br/>Manual Breakpoints<br/>Librosa + Soundfile"]
        AudioMerge["b_merge_audio()<br/>Concatenation<br/>Interval Control"]
        TextEdit["b_submit_change()<br/>Text Correction<br/>Live Saving"]
    end
    
    subgraph "Processed Output"
        CleanVocals["Clean Vocals<br/>No BGM/Reverb"]
        Segments["Audio Segments<br/>3-15 seconds<br/>Training-ready"]
        Annotations["Annotated Dataset<br/>inp_text.list<br/>JSON Format"]
    end
    
    RawFiles --> LoadAudio
    MixedAudio --> UVRModels
    LongAudio --> SlicerClass
    
    LoadAudio --> UVRPrep
    LoadAudio --> SlicerClass
    CleanPath -.Used by All.-> UVRProcess
    CleanPath -.Used by All.-> SliceLogic
    
    UVRModels --> UVRPrep
    UVRPrep --> UVRProcess
    UVRProcess --> CleanVocals
    
    RMSCalc --> SliceLogic
    SlicerClass --> SliceLogic
    SliceLogic --> Segments
    
    CleanVocals --> BatchDisplay
    Segments --> BatchDisplay
    BatchDisplay --> AudioSplit
    BatchDisplay --> AudioMerge
    BatchDisplay --> TextEdit
    AudioSplit --> Annotations
    AudioMerge --> Annotations
    TextEdit --> Annotations
    
    CheckExist -.Validates.-> Annotations
    
    style LoadAudio fill:#f9f9f9
    style CleanPath fill:#f9f9f9
    style UVRProcess fill:#f9f9f9
    style SliceLogic fill:#f9f9f9
    style BatchDisplay fill:#f9f9f9
```

**Sources:** [tools/my_utils.py:1-232](), [tools/uvr5/webui.py:1-225](), [tools/slicer2.py:1-231](), [tools/subfix_webui.py:1-426]()

---

## Core Audio Loading and Path Utilities

### my_utils.py Module

The `my_utils` module provides essential functions used throughout the codebase for audio file operations and path handling.

#### load_audio() Function

The `load_audio()` function is the primary audio loading interface, using FFmpeg to handle various audio formats with automatic resampling.

```mermaid
graph LR
    Input["Input<br/>file: str<br/>sr: int"]
    CleanStep["clean_path(file)<br/>Remove whitespace<br/>Normalize separators"]
    ExistCheck{"File<br/>Exists?"}
    FFmpegCmd["ffmpeg.input()<br/>Threading: 0<br/>Format: f32le<br/>Codec: pcm_f32le"]
    Resample["Resample<br/>ac=1 (mono)<br/>ar=sr"]
    Execute["run()<br/>capture_stdout<br/>capture_stderr"]
    Parse["np.frombuffer()<br/>dtype=float32<br/>flatten()"]
    Output["Output<br/>np.ndarray<br/>1D float32 audio"]
    Error["RuntimeError<br/>音频加载失败"]
    
    Input --> CleanStep
    CleanStep --> ExistCheck
    ExistCheck -->|No| Error
    ExistCheck -->|Yes| FFmpegCmd
    FFmpegCmd --> Resample
    Resample --> Execute
    Execute -->|Exception| Error
    Execute -->|Success| Parse
    Parse --> Output
```

**Key Implementation Details:**

- **File Path Cleaning**: [tools/my_utils.py:21]() calls `clean_path()` before processing
- **FFmpeg Parameters**: [tools/my_utils.py:25-26]()
  - `format="f32le"`: 32-bit little-endian float output
  - `acodec="pcm_f32le"`: PCM float encoding
  - `ac=1`: Convert to mono
  - `ar=sr`: Resample to target sample rate
- **Error Handling**: [tools/my_utils.py:29-35]() provides graceful error messages
- **Output Format**: Returns flattened numpy float32 array

**Sources:** [tools/my_utils.py:16-37]()

#### clean_path() Function

The `clean_path()` function normalizes file paths to prevent common user input errors.

| Operation | Description | Line Reference |
|-----------|-------------|----------------|
| Trailing Slash Removal | Recursively removes `\` or `/` from path end | [tools/my_utils.py:41-42]() |
| Separator Normalization | Replaces `/` and `\` with OS-specific separator | [tools/my_utils.py:43]() |
| Whitespace Stripping | Removes leading/trailing spaces, quotes, newlines | [tools/my_utils.py:44-46]() |
| Unicode Control Chars | Strips `\u202a` (left-to-right embedding) | [tools/my_utils.py:45]() |

**Example transformations:**
- `' "C:/path/to/file.wav"\n '` → `C:\path\to\file.wav` (Windows)
- `"/home/user/audio.mp3  "` → `/home/user/audio.mp3` (Linux)

**Sources:** [tools/my_utils.py:40-46]()

#### File Validation Functions

The module provides dataset validation through `check_for_existance()` and `check_details()`.

**check_for_existance()** validates training data completeness:

```mermaid
graph TB
    Input["Input<br/>file_list: list<br/>is_train: bool<br/>is_dataset_processing: bool"]
    TrainCheck{"is_train<br/>== True?"}
    AppendPaths["Append Required Paths<br/>2-name2text.txt<br/>3-bert/<br/>4-cnhubert/<br/>5-wav32k/<br/>6-name2semantic.tsv"]
    CheckLoop["for file in file_list:<br/>os.path.exists(file)"]
    AllExist{"All files<br/>exist?"}
    Success["return True"]
    Warning["gr.Warning()<br/>List missing files"]
    Failure["return False"]
    
    Input --> TrainCheck
    TrainCheck -->|Yes| AppendPaths
    TrainCheck -->|No| CheckLoop
    AppendPaths --> CheckLoop
    CheckLoop --> AllExist
    AllExist -->|Yes| Success
    AllExist -->|No| Warning
    Warning --> Failure
```

**Training dataset requirements** [tools/my_utils.py:52-56]():
1. `2-name2text.txt` - Phoneme sequences
2. `3-bert/` - BERT features directory
3. `4-cnhubert/` - CNHubert features directory
4. `5-wav32k/` - Resampled audio directory
5. `6-name2semantic.tsv` - Semantic tokens file

**check_details()** validates dataset format correctness:
- **List file format**: [tools/my_utils.py:93-95]() checks `.list` extension
- **Audio path validation**: [tools/my_utils.py:96-99]() verifies directory exists
- **Path resolution**: [tools/my_utils.py:102-108]() handles absolute/relative paths
- **Training data checks**: [tools/my_utils.py:114-137]() validates non-empty datasets

**Sources:** [tools/my_utils.py:49-138]()

#### CUDA Library Loading

The module includes utilities for loading CUDA libraries on different platforms to avoid runtime errors.

**load_cudnn()** [tools/my_utils.py:140-185]():
- **Windows**: Loads `cudnn_cnn*.dll` from torch lib directory
- **Linux**: Loads `libcudnn_cnn*.so*` from nvidia/cudnn/lib
- Uses `ctypes.CDLL()` for explicit library loading
- Adds DLL directories to system path on Windows

**load_nvrtc()** [tools/my_utils.py:187-231]():
- **Windows**: Loads `nvrtc*.dll` for CUDA runtime compilation
- **Linux**: Loads `libnvrtc*.so*` from nvidia/cuda_nvrtc/lib
- Required for JIT compilation in some torch operations

**Sources:** [tools/my_utils.py:140-231]()

---

## Audio Slicing System

The audio slicing system segments long recordings into training-suitable clips based on silence detection.

### Slicer Class Architecture

```mermaid
graph TB
    subgraph "Initialization Parameters"
        SR["sr: int<br/>Sample Rate"]
        Thresh["threshold: float<br/>dB Threshold<br/>Default: -40.0"]
        MinLen["min_length: int<br/>Min Clip Length (ms)<br/>Default: 5000"]
        MinInt["min_interval: int<br/>Min Silence (ms)<br/>Default: 300"]
        HopSize["hop_size: int<br/>Frame Length (ms)<br/>Default: 20"]
        MaxSil["max_sil_kept: int<br/>Max Silence Kept (ms)<br/>Default: 5000"]
    end
    
    subgraph "Slicer Class (slicer2.py)"
        Init["__init__()<br/>Parameter Validation<br/>Conversion to Frames"]
        GetRMS["get_rms()<br/>Frame-level RMS<br/>Stride Tricks"]
        SliceMethod["slice()<br/>Main Segmentation<br/>Logic"]
        ApplySlice["_apply_slice()<br/>Extract Waveform<br/>Segment"]
    end
    
    subgraph "Processing Pipeline"
        Input["Input Waveform<br/>np.ndarray"]
        RMSList["RMS Curve<br/>Per-frame Volume"]
        SilDetect["Silence Detection<br/>rms < threshold"]
        TagGen["Generate sil_tags<br/>(start_frame, end_frame)"]
        ChunkGen["Generate Chunks<br/>List[waveform, start, end]"]
    end
    
    SR --> Init
    Thresh --> Init
    MinLen --> Init
    MinInt --> Init
    HopSize --> Init
    MaxSil --> Init
    
    Init --> SliceMethod
    GetRMS --> RMSList
    Input --> GetRMS
    RMSList --> SilDetect
    SilDetect --> TagGen
    TagGen --> ApplySlice
    ApplySlice --> ChunkGen
    SliceMethod --> ChunkGen
```

**Sources:** [tools/slicer2.py:38-153]()

### Parameter Validation and Conversion

The `Slicer.__init__()` method validates parameters and converts milliseconds to frame counts.

**Constraints** [tools/slicer2.py:48-51]():
```python
min_length >= min_interval >= hop_size
max_sil_kept >= hop_size
```

**Conversions** [tools/slicer2.py:52-58]():

| Parameter | Input (ms) | Output (frames) | Calculation |
|-----------|------------|-----------------|-------------|
| `threshold` | dB value | Linear amplitude | `10 ** (threshold / 20.0)` |
| `hop_size` | Milliseconds | Samples | `round(sr * hop_size / 1000)` |
| `win_size` | - | Samples | `min(min_interval, 4 * hop_size)` |
| `min_length` | Milliseconds | Frames | `round(sr * min_length / 1000 / hop_size)` |
| `min_interval` | Milliseconds | Frames | `round(min_interval / hop_size)` |
| `max_sil_kept` | Milliseconds | Frames | `round(sr * max_sil_kept / 1000 / hop_size)` |

**Sources:** [tools/slicer2.py:39-58]()

### RMS Calculation

The `get_rms()` function computes root mean square values using NumPy stride tricks for efficiency.

**Algorithm** [tools/slicer2.py:5-35]():

1. **Padding**: Add `frame_length // 2` samples on each side
2. **Strided View**: Create overlapping frames without copying data
3. **Frame Extraction**: Apply `hop_length` downsampling
4. **Power Calculation**: `mean(abs(x)^2)` per frame
5. **RMS**: `sqrt(power)`

This is the same approach used in librosa for frame-level feature extraction.

**Sources:** [tools/slicer2.py:5-35]()

### Slice Logic

The `slice()` method implements the core segmentation algorithm.

```mermaid
graph TB
    Start["Start<br/>i=0, silence_start=None<br/>clip_start=0"]
    CheckRMS{"rms[i] <<br/>threshold?"}
    IsSilent["In Silence<br/>Record silence_start<br/>if None"]
    IsSound["In Sound<br/>Check if need slice"]
    CheckLeading{"Leading<br/>Silence?"}
    CheckMiddle{"Interval ><br/>min_interval?"}
    NoSlice["Continue<br/>Clear silence_start"]
    DeterminePos{"Silence<br/>Length?"}
    ShortSil["<= max_sil_kept<br/>Single point slice<br/>at argmin(rms)"]
    MediumSil["<= 2*max_sil_kept<br/>Keep max_sil_kept<br/>on both sides"]
    LongSil["> 2*max_sil_kept<br/>Keep max_sil_kept<br/>on each side"]
    AppendTag["Append to sil_tags<br/>(pos_l, pos_r)"]
    NextFrame["i += 1"]
    Done{"i <<br/>len(rms)?"}
    TrailingSil["Handle Trailing<br/>Silence"]
    GenChunks["Generate Chunks<br/>from sil_tags"]
    Return["Return chunks"]
    
    Start --> CheckRMS
    CheckRMS -->|Yes| IsSilent
    CheckRMS -->|No| IsSound
    IsSilent --> NextFrame
    IsSound --> CheckLeading
    CheckLeading -->|Yes| DeterminePos
    CheckLeading -->|No| CheckMiddle
    CheckMiddle -->|Yes| DeterminePos
    CheckMiddle -->|No| NoSlice
    NoSlice --> NextFrame
    DeterminePos -->|Short| ShortSil
    DeterminePos -->|Medium| MediumSil
    DeterminePos -->|Long| LongSil
    ShortSil --> AppendTag
    MediumSil --> AppendTag
    LongSil --> AppendTag
    AppendTag --> NextFrame
    NextFrame --> Done
    Done -->|No| CheckRMS
    Done -->|Yes| TrailingSil
    TrailingSil --> GenChunks
    GenChunks --> Return
```

**Key Logic Points:**

1. **Leading Silence** [tools/slicer2.py:89](): `silence_start == 0 and i > max_sil_kept`
2. **Middle Slice** [tools/slicer2.py:90](): `i - silence_start >= min_interval and i - clip_start >= min_length`
3. **Silence Position** [tools/slicer2.py:95-120](): Three cases based on silence length
   - **Short**: Find single minimum point
   - **Medium**: Keep `max_sil_kept` frames around minimum
   - **Long**: Keep `max_sil_kept` on left and right edges
4. **Trailing Silence** [tools/slicer2.py:122-127](): Handle silence at end of audio

**Output Format** [tools/slicer2.py:129-152]():
```python
[[waveform_segment, start_sample, end_sample], ...]
```

**Sources:** [tools/slicer2.py:67-152]()

### slice_audio.py Script

The `slice_audio.py` script provides a command-line interface to the Slicer class with additional normalization.

**Usage Pattern** [tools/slice_audio.py:13-50]():

```mermaid
graph LR
    Input["Input<br/>File or Directory"]
    LoadLoop["for file in inputs"]
    LoadAudio["load_audio(file, 32000)<br/>Mono, 32kHz"]
    SliceAudio["slicer.slice(audio)<br/>Returns chunks"]
    Normalize["Normalization<br/>chunk / tmp_max * alpha<br/>+ (1-alpha) * chunk"]
    WriteWav["wavfile.write()<br/>name_start_end.wav<br/>int16 PCM"]
    
    Input --> LoadLoop
    LoadLoop --> LoadAudio
    LoadAudio --> SliceAudio
    SliceAudio --> Normalize
    Normalize --> WriteWav
```

**Normalization Strategy** [tools/slice_audio.py:38-41]():
- Find max absolute value in chunk: `tmp_max = np.abs(chunk).max()`
- If `tmp_max > 1`, normalize to [-1, 1]
- Apply loudness adjustment: `(chunk / tmp_max * (_max * alpha)) + (1 - alpha) * chunk`
  - `_max`: Target maximum amplitude
  - `alpha`: Blend factor between normalized and original

**Output Naming** [tools/slice_audio.py:42-47]():
- Format: `{original_name}_{start_frame:010d}_{end_frame:010d}.wav`
- Sample rate: 32000 Hz
- Encoding: 16-bit signed integer PCM

**Sources:** [tools/slice_audio.py:13-50]()

---

## UVR5 Vocal Separation

UVR5 (Ultimate Vocal Remover 5) provides neural network-based vocal separation for cleaning training data.

### Model Types and Selection

```mermaid
graph TB
    subgraph "Model Categories"
        HP["HP Models<br/>Vocal Preservation<br/>HP2, HP3"]
        MainVocal["HP5 Model<br/>Main Vocal Only<br/>Removes Harmony"]
        Dereverb["MDXNet Dereverb<br/>ONNX-based<br/>Dual Channel"]
        DeEcho["DeEcho Models<br/>Delay Removal<br/>Normal/Aggressive/DeReverb"]
        Roformer["Roformer Models<br/>Transformer-based<br/>YAML Config"]
    end
    
    subgraph "Model Loading Strategy"
        CheckName{"Model<br/>Name?"}
        LoadONNX["MDXNetDereverb(15)<br/>ONNX Runtime"]
        LoadRoformer["Roformer_Loader<br/>ckpt + yaml<br/>Device Selection"]
        LoadVR["AudioPre / AudioPreDeEcho<br/>pth weights<br/>agg parameter"]
    end
    
    subgraph "Configuration"
        Device["device: str<br/>cuda/cpu/mps"]
        IsHalf["is_half: bool<br/>FP16 Inference"]
        Agg["agg: int<br/>Aggressiveness<br/>0-20"]
    end
    
    HP --> CheckName
    MainVocal --> CheckName
    Dereverb --> CheckName
    DeEcho --> CheckName
    Roformer --> CheckName
    
    CheckName -->|"onnx_dereverb"| LoadONNX
    CheckName -->|"roformer"| LoadRoformer
    CheckName -->|Others| LoadVR
    
    Device --> LoadRoformer
    Device --> LoadVR
    IsHalf --> LoadRoformer
    IsHalf --> LoadVR
    Agg --> LoadVR
```

**Model Selection Logic** [tools/uvr5/webui.py:51-74]():

| Condition | Model Type | Class | Parameters |
|-----------|------------|-------|------------|
| `"onnx_dereverb_By_FoxJoy"` | MDXNet | `MDXNetDereverb` | `chunk_size=15` |
| `"roformer" in name.lower()` | Roformer | `Roformer_Loader` | `model_path`, `config_path`, `device`, `is_half` |
| `"DeEcho" in name` | DeEcho | `AudioPreDeEcho` | `agg`, `model_path`, `device`, `is_half` |
| Default | VR Models | `AudioPre` | `agg`, `model_path`, `device`, `is_half` |

**Sources:** [tools/uvr5/webui.py:45-74]()

### Processing Pipeline

The UVR5 processing pipeline handles batch audio separation with format conversion.

```mermaid
graph TB
    Input["Input<br/>dir_wav_input or<br/>wav_inputs files"]
    CleanPaths["clean_path()<br/>on all paths"]
    CheckFormat{"Audio<br/>Format?"}
    ProbeFFmpeg["ffmpeg.probe()<br/>Check channels<br/>Check sample_rate"]
    NeedReformat{"44100Hz<br/>Stereo?"}
    DirectProcess["Direct Processing<br/>pre_fun._path_audio_()"]
    Reformat["FFmpeg Conversion<br/>-ac 2 -ar 44100<br/>pcm_s16le"]
    TempFile["Temp File<br/>%TEMP%/file.reformatted.wav"]
    Process["pre_fun._path_audio_()<br/>inp_path, save_root_ins<br/>save_root_vocal, format0"]
    WriteVocal["Write Vocal Track<br/>output/uvr5_opt/"]
    WriteInst["Write Instrumental<br/>output/uvr5_opt/"]
    Cleanup["Cleanup<br/>del model<br/>torch.cuda.empty_cache()"]
    
    Input --> CleanPaths
    CleanPaths --> CheckFormat
    CheckFormat --> ProbeFFmpeg
    ProbeFFmpeg --> NeedReformat
    NeedReformat -->|Yes| DirectProcess
    NeedReformat -->|No| Reformat
    Reformat --> TempFile
    TempFile --> Process
    DirectProcess --> WriteVocal
    Process --> WriteVocal
    WriteVocal --> WriteInst
    WriteInst --> Cleanup
```

**Format Requirements** [tools/uvr5/webui.py:86-88]():
- **Sample Rate**: 44100 Hz
- **Channels**: 2 (stereo)
- Automatic conversion if not matching

**Reformatting Command** [tools/uvr5/webui.py:99]():
```bash
ffmpeg -i "{input}" -vn -acodec pcm_s16le -ac 2 -ar 44100 "{output}" -y
```

**HP3 Mode Detection** [tools/uvr5/webui.py:51]():
- Special handling when `"HP3" in model_name`
- Passed as `is_hp3` parameter to `_path_audio_()`

**Memory Cleanup** [tools/uvr5/webui.py:113-124]():
- Delete model objects based on type
- Clear CUDA cache with `torch.cuda.empty_cache()`
- Different cleanup for ONNX vs PyTorch models

**Sources:** [tools/uvr5/webui.py:45-125]()

### WebUI Interface

The UVR5 WebUI provides a Gradio interface for batch vocal separation.

**Interface Components** [tools/uvr5/webui.py:171-217]():

| Component | Type | Purpose | Default Value |
|-----------|------|---------|---------------|
| `model_choose` | Dropdown | Select separation model | - |
| `dir_wav_input` | Textbox | Input folder path | - |
| `wav_inputs` | File | Multiple file upload | - |
| `agg` | Slider | Aggressiveness (0-20) | 10 |
| `opt_vocal_root` | Textbox | Vocal output folder | `"output/uvr5_opt"` |
| `opt_ins_root` | Textbox | Instrumental output folder | `"output/uvr5_opt"` |
| `format0` | Radio | Output format | `"flac"` |

**Available Formats** [tools/uvr5/webui.py:193-198]():
- `wav` - Uncompressed
- `flac` - Lossless compression
- `mp3` - Lossy compression
- `m4a` - AAC compression

**Launch Configuration** [tools/uvr5/webui.py:27-30]():
```python
device = sys.argv[1]           # cuda/cpu/mps
is_half = eval(sys.argv[2])    # True/False
webui_port_uvr5 = int(sys.argv[3])  # Port number
is_share = eval(sys.argv[4])   # Gradio sharing
```

**Sources:** [tools/uvr5/webui.py:128-224]()

---

## Audio Annotation Tool

The `subfix_webui.py` provides an interactive interface for dataset curation with audio editing capabilities.

### Data Format Support

The annotation tool supports two file formats:

**JSON Format** [tools/subfix_webui.py:238-243]():
```json
{"text": "transcription", "wav_path": "/path/to/audio.wav"}
{"text": "another line", "wav_path": "/path/to/audio2.wav"}
```
- Each line is a separate JSON object
- Configurable keys via `--json_key_text` and `--json_key_path`

**List Format** [tools/subfix_webui.py:246-259]():
```
wav_path|speaker_name|language|text
/path/audio.wav|Speaker1|ZH|转录文本
```
- Pipe-separated values (4 fields required)
- Used by GPT-SoVITS training pipeline

**Sources:** [tools/subfix_webui.py:222-273]()

### Batch Display and Navigation

```mermaid
graph TB
    subgraph "Data Management"
        GlobalState["Global State<br/>g_data_json: list<br/>g_index: int<br/>g_batch: int<br/>g_max_json_index: int"]
        LoadFile["b_load_file()<br/>Read JSON/List<br/>Parse to g_data_json"]
        SaveFile["b_save_file()<br/>Write to disk<br/>Format-specific"]
    end
    
    subgraph "Navigation"
        ReloadData["reload_data()<br/>Slice g_data_json<br/>[index:index+batch]"]
        ChangeIndex["b_change_index()<br/>Update displays<br/>Reset checkboxes"]
        NextIndex["b_next_index()<br/>index += batch<br/>Auto-save"]
        PrevIndex["b_previous_index()<br/>index -= batch<br/>Auto-save"]
    end
    
    subgraph "Display Components"
        TextBoxes["g_text_list<br/>10 Textboxes<br/>Editable transcriptions"]
        AudioPlayers["g_audio_list<br/>10 Audio players<br/>Playback only"]
        Checkboxes["g_checkbox_list<br/>10 Checkboxes<br/>Selection state"]
    end
    
    LoadFile --> GlobalState
    GlobalState --> ReloadData
    ReloadData --> ChangeIndex
    ChangeIndex --> TextBoxes
    ChangeIndex --> AudioPlayers
    ChangeIndex --> Checkboxes
    NextIndex --> SaveFile
    PrevIndex --> SaveFile
    NextIndex --> ChangeIndex
    PrevIndex --> ChangeIndex
```

**Batch Parameters** [tools/subfix_webui.py:29-35]():
- `g_batch`: Number of items displayed per page (default: 10)
- `g_index`: Current starting index
- `g_max_json_index`: Total items - 1

**Navigation Logic** [tools/subfix_webui.py:80-93]():
- **Next**: Increments by `batch` if not at end
- **Previous**: Decrements by `batch` if not at start
- **Auto-save**: Both functions call `b_save_file()` before navigating

**Sources:** [tools/subfix_webui.py:24-93]()

### Audio Editing Operations

#### Audio Splitting

The `b_audio_split()` function splits a single audio file at a specified time point.

```mermaid
graph LR
    Input["Input<br/>breakpoint: float<br/>checkbox_list"]
    CheckSingle{"Exactly one<br/>selected?"}
    LoadAudio["librosa.load()<br/>sr=None, mono=True"]
    CalcFrame["break_frame =<br/>int(breakpoint * sr)"]
    Validate{"0 < frame <<br/>audio_length?"}
    SplitArray["audio_first = [0:break]<br/>audio_second = [break:]"]
    GetNextPath["get_next_path()<br/>name_00.wav<br/>name_01.wav etc"]
    WriteFiles["soundfile.write()<br/>Two wav files"]
    InsertJSON["Insert new entry<br/>at index+1<br/>with nextpath"]
    SaveUpdate["b_save_file()"]
    UpdateSlider["Update g_max_json_index<br/>Return new slider max"]
    
    Input --> CheckSingle
    CheckSingle -->|Yes| LoadAudio
    LoadAudio --> CalcFrame
    CalcFrame --> Validate
    Validate -->|Yes| SplitArray
    SplitArray --> GetNextPath
    GetNextPath --> WriteFiles
    WriteFiles --> InsertJSON
    InsertJSON --> SaveUpdate
    SaveUpdate --> UpdateSlider
```

**Path Generation** [tools/subfix_webui.py:139-146]():
- Tries `{base_name}_00.wav` through `{base_name}_99.wav`
- Falls back to UUID if all numbered slots taken
- Maintains original file extension

**Audio Processing** [tools/subfix_webui.py:159-168]():
- Uses `librosa.load()` for reading
- Uses `soundfile.write()` for writing
- Preserves original sample rate
- Overwrites original file with first segment

**Sources:** [tools/subfix_webui.py:149-175]()

#### Audio Merging

The `b_merge_audio()` function concatenates multiple selected audio files with optional silence intervals.

```mermaid
graph TB
    Input["Input<br/>interval_r: float<br/>checkbox_list"]
    CheckMulti{"2+ items<br/>selected?"}
    CollectData["Collect checked items<br/>audios_path: list<br/>audios_text: list"]
    RemoveEntries["Remove entries<br/>from g_data_json<br/>Keep first"]
    ConcatText["Concatenate texts<br/>No separator"]
    LoadFirst["librosa.load()<br/>First audio<br/>Get sample_rate"]
    LoopRemaining["for each remaining<br/>audio file"]
    GenSilence["np.zeros()<br/>int(sr * interval_r)<br/>samples"]
    AppendSilence["audio_list.append<br/>(silence)"]
    AppendAudio["audio_list.append<br/>(audio_data)"]
    Concatenate["np.concatenate()<br/>audio_list"]
    WriteBase["soundfile.write()<br/>base_path<br/>Overwrite first file"]
    SaveJSON["b_save_file()"]
    
    Input --> CheckMulti
    CheckMulti -->|Yes| CollectData
    CollectData --> RemoveEntries
    RemoveEntries --> ConcatText
    ConcatText --> LoadFirst
    LoadFirst --> LoopRemaining
    LoopRemaining --> GenSilence
    GenSilence --> AppendSilence
    AppendSilence --> AppendAudio
    AppendAudio --> LoopRemaining
    LoopRemaining -->|Done| Concatenate
    Concatenate --> WriteBase
    WriteBase --> SaveJSON
```

**Key Features** [tools/subfix_webui.py:178-214]():

1. **Text Concatenation**: [tools/subfix_webui.py:197]() - Direct string join with no separator
2. **Silence Insertion**: [tools/subfix_webui.py:205-206]() - Between segments (not before first)
3. **Sample Rate Consistency**: [tools/subfix_webui.py:202]() - Uses first file's SR for all
4. **File Cleanup**: [tools/subfix_webui.py:192-193]() - Removes merged entries from dataset
5. **Base File Update**: [tools/subfix_webui.py:212]() - Overwrites first selected file

**Sources:** [tools/subfix_webui.py:178-219]()

### Text Editing and Management

#### Text Submission

The `b_submit_change()` function saves edited text back to the dataset.

**Processing Logic** [tools/subfix_webui.py:96-107]():
1. Iterate through all text inputs
2. Strip whitespace and add trailing space
3. Compare with stored value in `g_data_json`
4. If changed, update and set `change = True`
5. If any changes, call `b_save_file()`
6. Reload current page

**Text Normalization** [tools/subfix_webui.py:101]():
```python
new_text = new_text.strip() + " "
```
- Removes leading/trailing whitespace
- Ensures trailing space for consistency

**Sources:** [tools/subfix_webui.py:96-107]()

#### Selection Operations

**Delete Audio** [tools/subfix_webui.py:110-131]():
- Iterates checkboxes in reverse order
- Removes checked items from `g_data_json`
- Updates `g_max_json_index`
- Adjusts `g_index` if needed to stay in bounds
- Saves changes immediately

**Invert Selection** [tools/subfix_webui.py:134-136]():
```python
[not item if item is True else True for item in checkbox_list]
```
- Simple list comprehension
- Toggles all checkbox states

**Sources:** [tools/subfix_webui.py:110-136]()

### Command-Line Interface

The annotation tool accepts several command-line arguments for configuration.

**Argument Table** [tools/subfix_webui.py:298-305]():

| Argument | Default | Description |
|----------|---------|-------------|
| `--load_json` | `"None"` | Path to JSON file (one object per line) |
| `--load_list` | `"None"` | Path to list file (pipe-separated) |
| `--is_share` | `"False"` | Enable Gradio sharing |
| `--webui_port_subfix` | `9871` | Port for web interface |
| `--json_key_text` | `"text"` | JSON key for text field |
| `--json_key_path` | `"wav_path"` | JSON key for audio path |
| `--g_batch` | `10` | Number of items per page |

**Format Priority** [tools/subfix_webui.py:281-289]():
1. If `load_json != "None"`: Use JSON format
2. Else if `load_list != "None"`: Use list format
3. Else: Default to `"demo.list"`

**Sources:** [tools/subfix_webui.py:297-309]()

---

## Integration with Training Pipeline

These audio processing utilities integrate into the broader GPT-SoVITS training workflow.

```mermaid
graph LR
    subgraph "Stage 0: Audio Preprocessing"
        RawAudio["Raw Audio<br/>Mixed, Long"]
        UVR["UVR5 Separation<br/>tools/uvr5/webui.py"]
        Slice["Audio Slicing<br/>slice_audio.py"]
        Annotate["Annotation<br/>subfix_webui.py"]
    end
    
    subgraph "Stage 1: Feature Extraction"
        ListFile["inp_text.list<br/>Format Validation<br/>check_details()"]
        GetText["1-get-text.py<br/>BERT Features"]
        GetHubert["2-get-hubert.py<br/>load_audio()<br/>CNHubert"]
        GetSemantic["3-get-semantic.py"]
    end
    
    subgraph "Dataset Structure"
        ExpDir["logs/exp_name/<br/>Validated by<br/>check_for_existance()"]
        Text2["2-name2text.txt"]
        Bert3["3-bert/"]
        Hubert4["4-cnhubert/"]
        Wav5["5-wav32k/"]
        Semantic6["6-name2semantic.tsv"]
    end
    
    RawAudio --> UVR
    UVR --> Slice
    Slice --> Annotate
    Annotate --> ListFile
    
    ListFile --> GetText
    ListFile --> GetHubert
    GetText --> Text2
    GetHubert --> Hubert4
    GetHubert --> Wav5
    
    Text2 --> ExpDir
    Bert3 --> ExpDir
    Hubert4 --> ExpDir
    Wav5 --> ExpDir
    Semantic6 --> ExpDir
```

**Key Integration Points:**

1. **Path Cleaning**: `clean_path()` used throughout WebUI and scripts
2. **Audio Loading**: `load_audio()` standardizes input for feature extraction
3. **Validation**: `check_for_existance()` and `check_details()` verify dataset completeness before training
4. **Format Compatibility**: List format from `subfix_webui.py` directly consumed by training scripts

**Sources:** [tools/my_utils.py:1-232](), [tools/slice_audio.py:1-53](), [tools/subfix_webui.py:1-426]()

---

## Usage Examples

### Example 1: Batch Vocal Separation

```python
# Launch UVR5 WebUI from command line
python tools/uvr5/webui.py cuda True 9873 False
# Args: device, is_half, port, is_share
```

**WebUI Workflow:**
1. Select model (e.g., "HP3_all_vocals")
2. Input folder: `C:/raw_audio/`
3. Output vocal folder: `output/uvr5_opt/vocals/`
4. Output instrumental: `output/uvr5_opt/inst/`
5. Format: FLAC
6. Click "转换" (Convert)

### Example 2: Audio Slicing via Script

```bash
python tools/slice_audio.py \
  "C:/raw_audio/" \
  "output/sliced/" \
  -40 \
  5000 \
  300 \
  20 \
  5000 \
  0.9 \
  0.25 \
  0 \
  1
# Args: inp, opt_root, threshold, min_length, min_interval, 
#       hop_size, max_sil_kept, _max, alpha, i_part, all_part
```

**Parameters Explained:**
- `threshold=-40`: Silence below -40 dB
- `min_length=5000`: Min 5 seconds per clip
- `min_interval=300`: Min 300ms silence for split
- `hop_size=20`: 20ms frame analysis
- `max_sil_kept=5000`: Keep max 5s silence
- `_max=0.9`: Target max amplitude
- `alpha=0.25`: 25% normalization blend

### Example 3: Dataset Annotation

```bash
python tools/subfix_webui.py \
  --load_list "output/preprocessed.list" \
  --webui_port_subfix 9871 \
  --g_batch 15 \
  --is_share False
```

**WebUI Operations:**
1. Browse through pages (15 items per page)
2. Edit transcriptions directly in text boxes
3. Select audio with checkboxes
4. Split at specific time: Adjust slider, click "Split Audio"
5. Merge multiple: Select items, set interval, click "Merge Audio"
6. Save changes: Click "Submit Text" before navigation
7. Delete errors: Select items, click "Delete Audio"

**Sources:** [tools/slice_audio.py:53](), [tools/subfix_webui.py:419-425](), [tools/uvr5/webui.py:27-30]()

---

## Performance Considerations

### Audio Loading Efficiency

The `load_audio()` function uses FFmpeg for efficient format conversion:
- **Threading disabled**: `threads=0` to avoid interference with PyTorch
- **Streaming output**: Captures stdout directly without intermediate files
- **Single-pass conversion**: Combines decoding, resampling, and channel mixing

### Memory Management

**UVR5 Memory Cleanup** [tools/uvr5/webui.py:113-124]():
```python
try:
    if model_name == "onnx_dereverb_By_FoxJoy":
        del pre_fun.pred.model
        del pre_fun.pred.model_
    else:
        del pre_fun.model
        del pre_fun
except:
    traceback.print_exc()
if torch.cuda.is_available():
    torch.cuda.empty_cache()
```

**Slicer Efficiency**:
- Uses NumPy stride tricks [tools/slicer2.py:16-21]() to avoid copying large arrays
- Processes RMS in single pass
- Returns references to original waveform rather than copies

### Parallel Processing

**slice_audio.py** supports dataset partitioning [tools/slice_audio.py:31]():
```python
for inp_path in input[int(i_part)::int(all_part)]:
```
- `i_part`: Current process index (0-based)
- `all_part`: Total number of processes
- Example: 4 processes → `i_part=0,1,2,3` and `all_part=4`

**Sources:** [tools/my_utils.py:16-37](), [tools/uvr5/webui.py:113-124](), [tools/slicer2.py:5-35](), [tools/slice_audio.py:31]()

---

## Error Handling

### Path Validation Errors

The `clean_path()` function prevents common errors:
- **Quoted paths**: Strips single/double quotes
- **Whitespace**: Removes leading/trailing spaces
- **Unicode control**: Removes invisible characters like `\u202a`
- **Separators**: Normalizes to OS-specific separators

### Audio Loading Errors

**Error Messages** [tools/my_utils.py:22-35]():
- File not found: `"You input a wrong audio path that does not exists, please fix it!"`
- FFmpeg failure: `"音频加载失败"` (Audio loading failed)
- Includes full exception traceback for debugging

### Dataset Validation

**check_details()** provides specific warnings [tools/my_utils.py:90-137]():
- `"请填入正确的List路径"`: Invalid list file extension
- `"请填入正确的音频文件夹路径"`: Audio folder doesn't exist
- `"路径错误"`: Audio file path cannot be resolved
- `"缺少音素数据集"`: Empty phoneme file
- `"缺少Hubert数据集"`: Empty Hubert directory
- `"缺少音频数据集"`: Empty wav32k directory
- `"缺少语义数据集"`: Empty semantic TSV file

**Sources:** [tools/my_utils.py:40-137]()

---

## Summary

The audio processing utilities provide essential preprocessing capabilities:

1. **Core Functions** (`my_utils.py`):
   - Universal audio loading via FFmpeg
   - Path normalization for cross-platform compatibility
   - Dataset validation for training readiness

2. **Preprocessing Tools**:
   - UVR5 vocal separation with multiple model types
   - Silence-based audio slicing with configurable parameters
   - Format conversion and normalization

3. **Dataset Curation** (`subfix_webui.py`):
   - Interactive batch editing interface
   - Audio splitting and merging
   - Multiple format support (JSON/List)

These utilities form the foundation of the data preparation pipeline, ensuring clean, properly formatted audio for high-quality voice model training.

---

# Page: Process Management and GPU Allocation

# Process Management and GPU Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api.py](api.py)
- [config.py](config.py)
- [webui.py](webui.py)

</details>



This document describes how GPT-SoVITS manages operating system processes for various tools and allocates GPU resources across these processes. The system orchestrates multiple concurrent Python subprocesses (training, preprocessing, inference) while carefully managing GPU memory and compute resources to prevent conflicts and maximize hardware utilization.

For information about model loading and version detection, see [Version Detection and Model Loading](#8.3). For details on the main WebUI interface that triggers these processes, see [Main WebUI](#3.1).

---

## Hardware Detection and Capability Assessment

The system performs automatic hardware detection at startup to determine available compute resources and their capabilities. This information is used throughout the codebase to make intelligent decisions about precision, batch sizes, and device allocation.

### GPU Enumeration Process

```mermaid
graph TB
    Start["System Initialization<br/>config.py:179-195"]
    
    GetCount["torch.cuda.device_count()<br/>GPU_COUNT"]
    CheckAvail{"torch.cuda<br/>.is_available()?"}
    
    IterateGPUs["Iterate i in range(GPU_COUNT)<br/>config.py:179-180"]
    GetCapability["get_device_dtype_sm(i)<br/>config.py:149-168"]
    
    CheckSM{"SM Version >= 5.3?<br/>Memory >= 4GB?"}
    Check16Series{"GTX 16xx series?<br/>SM == 7.5?"}
    CheckModern{"SM > 6.1?"}
    
    UseCPU["device = cpu<br/>dtype = float32"]
    UseFloat32["device = cuda:i<br/>dtype = float32"]
    UseFloat16["device = cuda:i<br/>dtype = float16"]
    
    AddToIndex["GPU_INDEX.add(i)<br/>GPU_INFOS.append(info)"]
    SelectInfer["Select infer_device<br/>max by (SM, Memory)"]
    
    SetCPUMode["IS_GPU = False<br/>Add CPU_INFO"]
    
    Start --> GetCount
    GetCount --> CheckAvail
    CheckAvail -->|No| SetCPUMode
    CheckAvail -->|Yes| IterateGPUs
    
    IterateGPUs --> GetCapability
    GetCapability --> CheckSM
    
    CheckSM -->|No| UseCPU
    CheckSM -->|Yes| Check16Series
    
    Check16Series -->|Yes| UseFloat32
    Check16Series -->|No| CheckModern
    
    CheckModern -->|SM == 6.1| UseFloat32
    CheckModern -->|SM > 6.1| UseFloat16
    
    UseFloat32 --> AddToIndex
    UseFloat16 --> AddToIndex
    AddToIndex --> SelectInfer
    
    style GetCapability fill:#f9f9f9
    style CheckSM fill:#fff4e1
    style UseFloat16 fill:#d4edda
```

**Hardware Detection Logic**

The `get_device_dtype_sm` function evaluates each GPU's suitability based on three criteria:

| Criterion | Threshold | Result |
|-----------|-----------|--------|
| Memory | < 4GB | CPU fallback |
| SM Version | < 5.3 | CPU fallback |
| SM Version | 6.1 or 16xx series | FP32 on CUDA |
| SM Version | > 6.1 | FP16 on CUDA |

Sources: [config.py:149-168](), [config.py:179-195]()

### Device Selection Strategy

```mermaid
graph LR
    AllGPUs["All Detected GPUs<br/>tmp list"]
    
    subgraph "Selection Criteria (Priority Order)"
        SM["1. SM Version<br/>(Compute Capability)"]
        Memory["2. Memory Size<br/>(Total VRAM)"]
    end
    
    MaxDevice["max(tmp, key=lambda x: (x[2], x[3]))[0]<br/>config.py:194"]
    
    InferDevice["infer_device<br/>Used for inference by default"]
    
    AllGPUs --> MaxDevice
    SM --> MaxDevice
    Memory --> MaxDevice
    MaxDevice --> InferDevice
    
    style MaxDevice fill:#ffe1e1
    style InferDevice fill:#d4edda
```

The system selects the most capable GPU for inference by prioritizing compute capability (SM version) over memory size. This ensures modern architectures with tensor cores are preferred when available.

Sources: [config.py:194-195]()

---

## GPU Allocation Architecture

### Environment Variable Control

GPT-SoVITS uses the `_CUDA_VISIBLE_DEVICES` environment variable (not standard `CUDA_VISIBLE_DEVICES`) to control GPU visibility for spawned subprocesses. The underscore prefix prevents conflicts with user-set environment variables.

```mermaid
graph TB
    UserInput["User GPU Selection<br/>(WebUI/CLI)"]
    
    Validate["fix_gpu_number(input)<br/>webui.py:145-151"]
    ValidateMulti["fix_gpu_numbers(inputs)<br/>webui.py:154-161"]
    
    SetEnv["os.environ['_CUDA_VISIBLE_DEVICES']<br/>= str(gpu_number)"]
    
    SpawnProcess["Popen(cmd, shell=True)<br/>Subprocess inherits environment"]
    
    SubprocessRead["Subprocess reads<br/>_CUDA_VISIBLE_DEVICES"]
    
    TorchCUDA["torch.cuda.set_device()<br/>or CUDA_VISIBLE_DEVICES mapping"]
    
    UserInput --> Validate
    UserInput --> ValidateMulti
    
    Validate -->|Valid| SetEnv
    Validate -->|Invalid| DefaultGPU["Return default_gpu_numbers"]
    
    ValidateMulti -->|Valid| SetEnv
    ValidateMulti -->|Invalid| KeepInput["Return original input"]
    
    SetEnv --> SpawnProcess
    SpawnProcess --> SubprocessRead
    SubprocessRead --> TorchCUDA
    
    DefaultGPU --> SetEnv
    KeepInput --> SetEnv
    
    style Validate fill:#fff4e1
    style SetEnv fill:#ffe1e1
```

**GPU Number Validation**

The validation functions ensure GPU indices are within the valid range `GPU_INDEX` set:

```python
# Example: GPU_INDEX = {0, 1, 2} for a 3-GPU system
# Input: "5" -> Output: default_gpu_numbers (e.g., 0)
# Input: "0,1,5" -> Output: "0,1,0" (5 clamped to default)
```

Sources: [webui.py:145-161]()

### Multi-GPU Allocation Strategy

For data preprocessing tasks, the system supports splitting work across multiple GPUs using a hyphen-separated format:

```mermaid
graph TB
    GPUInput["GPU Input String<br/>e.g., '0-1-2'"]
    
    Split["gpu_numbers.split('-')<br/>Returns ['0', '1', '2']"]
    
    CountParts["all_parts = len(gpu_names)"]
    
    Loop["for i_part in range(all_parts)"]
    
    ConfigUpdate["config.update({<br/>'i_part': str(i_part),<br/>'all_parts': str(all_parts),<br/>'_CUDA_VISIBLE_DEVICES': gpu})<br/>webui.py:799-805"]
    
    SetEnv["os.environ.update(config)"]
    
    SpawnProcess["p = Popen(cmd, shell=True)<br/>ps1a.append(p)"]
    
    WaitAll["for p in ps1a: p.wait()"]
    
    MergeResults["Merge partial outputs<br/>e.g., 2-name2text-0.txt<br/>+ 2-name2text-1.txt<br/>-> 2-name2text.txt"]
    
    GPUInput --> Split
    Split --> CountParts
    CountParts --> Loop
    Loop --> ConfigUpdate
    ConfigUpdate --> SetEnv
    SetEnv --> SpawnProcess
    SpawnProcess --> WaitAll
    WaitAll --> MergeResults
    
    style ConfigUpdate fill:#fff4e1
    style WaitAll fill:#ffe1e1
```

**Parallel Processing Pattern**

Each spawned process receives:
- `i_part`: Current partition index (0-indexed)
- `all_parts`: Total number of partitions
- `_CUDA_VISIBLE_DEVICES`: Assigned GPU index

The subprocess script divides the workload based on these parameters:
```python
# In subprocess (e.g., 1-get-text.py)
i_part = int(os.environ['i_part'])
all_parts = int(os.environ['all_parts'])
# Process items where: idx % all_parts == i_part
```

Sources: [webui.py:796-811](), [webui.py:889-901](), [webui.py:983-995]()

---

## Process Management Architecture

### Global Process Registry

The WebUI maintains global variables to track active subprocesses:

| Variable | Type | Purpose | Singleton |
|----------|------|---------|-----------|
| `p_label` | `Popen` | Annotation WebUI subprocess | Yes |
| `p_uvr5` | `Popen` | UVR5 vocal separation WebUI | Yes |
| `p_asr` | `Popen` | ASR transcription subprocess | Yes |
| `p_denoise` | `Popen` | Denoising subprocess | Yes |
| `p_tts_inference` | `Popen` | Inference WebUI subprocess | Yes |
| `p_train_SoVITS` | `Popen` | SoVITS training subprocess | Yes |
| `p_train_GPT` | `Popen` | GPT training subprocess | Yes |
| `ps_slice` | `list[Popen]` | Audio slicing subprocesses | No (multi-process) |
| `ps1a` | `list[Popen]` | BERT/text feature extraction | No (multi-GPU) |
| `ps1b` | `list[Popen]` | Hubert feature extraction | No (multi-GPU) |
| `ps1c` | `list[Popen]` | Semantic token extraction | No (multi-GPU) |
| `ps1abc` | `list[Popen]` | One-click preparation pipeline | No (multi-stage) |

Sources: [webui.py:204-208](), [webui.py:485-486](), [webui.py:586-587](), [webui.py:678-679](), [webui.py:776-777](), [webui.py:865-867](), [webui.py:956-957](), [webui.py:1042-1043]()

### Process Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: "process_var is None"
    
    Idle --> Validating: "User clicks open button"
    Validating --> BuildingCmd: "check_for_existance() passes"
    Validating --> Error: "Validation fails"
    
    BuildingCmd --> SettingEnv: "Construct cmd string"
    SettingEnv --> Spawning: "os.environ.update(config)"
    
    Spawning --> Running: "Popen(cmd, shell=True)"
    
    Running --> Waiting: "p.wait() or blocking operation"
    Running --> Streaming: "Non-blocking, UI responsive"
    
    Waiting --> Merging: "Multi-process completion"
    Waiting --> Completed: "Single process completion"
    Streaming --> Completed: "Process exits"
    Merging --> Completed: "All sub-results merged"
    
    Completed --> Cleanup: "process_var = None"
    Cleanup --> Idle
    
    Running --> Terminating: "User clicks close button"
    Terminating --> KillTree: "kill_proc_tree(pid)"
    KillTree --> Cleanup: "Process and children killed"
    
    Error --> Idle: "Display error message"
    
    note right of Running: "Check 'if process_var is None'<br/>before spawning prevents<br/>concurrent execution"
    
    note right of Terminating: "kill_process() handles<br/>Windows (taskkill) and<br/>Unix (SIGTERM) differently"
```

Sources: [webui.py:270-295](), [webui.py:371-414](), [webui.py:780-840]()

### Process Spawning Pattern

All process spawning follows a consistent pattern across different tools:

```mermaid
graph TB
    CheckNull{"process_var<br/>is None?"}
    
    ShowOccupied["yield 'occupy' message<br/>Return without spawning"]
    
    ValidateInputs["Validate input paths<br/>check_for_existance()"]
    CleanPaths["Clean paths<br/>my_utils.clean_path()"]
    
    BuildConfig["Build config dict<br/>{inp_text, exp_name, ...}"]
    SetGPU["Set GPU via environment<br/>_CUDA_VISIBLE_DEVICES"]
    
    BuildCmd["Construct command string<br/>cmd = f'python script.py ...'"]
    
    UpdateUI1["yield 'opened' message<br/>Hide open button<br/>Show close button"]
    
    SpawnProcess["p = Popen(cmd, shell=True)<br/>Append to process list"]
    
    WaitComplete["p.wait()<br/>Block until completion"]
    
    PostProcess["Post-processing<br/>(merge files, etc.)"]
    
    UpdateUI2["yield 'finish' message<br/>Show open button<br/>Hide close button"]
    
    CleanupVar["process_var = None<br/>or list.clear()"]
    
    CheckNull -->|No| ShowOccupied
    CheckNull -->|Yes| ValidateInputs
    
    ValidateInputs --> CleanPaths
    CleanPaths --> BuildConfig
    BuildConfig --> SetGPU
    SetGPU --> BuildCmd
    BuildCmd --> UpdateUI1
    UpdateUI1 --> SpawnProcess
    SpawnProcess --> WaitComplete
    WaitComplete --> PostProcess
    PostProcess --> UpdateUI2
    UpdateUI2 --> CleanupVar
    
    style CheckNull fill:#fff4e1
    style SpawnProcess fill:#ffe1e1
    style WaitComplete fill:#ffe1e1
```

Sources: [webui.py:780-846](), [webui.py:870-937](), [webui.py:960-1023]()

---

## Platform-Specific Process Termination

### Cross-Platform Kill Strategy

The system uses different termination strategies based on the operating system:

```mermaid
graph TB
    KillRequest["kill_process(pid, process_name)<br/>webui.py:234-241"]
    
    CheckPlatform{"platform.system()"}
    
    Windows["Windows Branch<br/>system == 'Windows'"]
    Unix["Unix/Linux/macOS Branch<br/>system != 'Windows'"]
    
    TaskKill["subprocess.run(<br/>'taskkill /t /f /pid %s' % pid,<br/>shell=True,<br/>stdout=DEVNULL,<br/>stderr=DEVNULL)"]
    
    ProcTree["kill_proc_tree(pid)<br/>webui.py:211-228"]
    
    GetParent["parent = psutil.Process(pid)"]
    GetChildren["children = parent.children(<br/>recursive=True)"]
    
    KillChildren["for child in children:<br/>os.kill(child.pid, SIGTERM)"]
    KillParent["os.kill(parent.pid, SIGTERM)"]
    
    PrintMsg["print(process_name + '进程已终止')"]
    
    KillRequest --> CheckPlatform
    
    CheckPlatform -->|Windows| Windows
    CheckPlatform -->|Other| Unix
    
    Windows --> TaskKill
    Unix --> ProcTree
    
    ProcTree --> GetParent
    GetParent --> GetChildren
    GetChildren --> KillChildren
    KillChildren --> KillParent
    
    TaskKill --> PrintMsg
    KillParent --> PrintMsg
    
    style CheckPlatform fill:#fff4e1
    style TaskKill fill:#ffe1e1
    style KillChildren fill:#ffe1e1
```

**Windows Termination**

Uses `taskkill` with flags:
- `/t`: Terminates process tree (children included)
- `/f`: Forceful termination
- `/pid`: Target process ID

**Unix Termination**

Uses `psutil` to recursively find children, then sends `SIGTERM` signals. This approach is more granular but requires the `psutil` library for reliable process tree traversal.

Sources: [webui.py:211-241]()

---

## Training Process Management

### SoVITS Training Configuration

```mermaid
graph TB
    UIParams["User Parameters<br/>- batch_size<br/>- total_epoch<br/>- exp_name<br/>- gpu_numbers1Ba<br/>- lora_rank, etc."]
    
    CheckNull{"p_train_SoVITS<br/>is None?"}
    
    LoadConfig["Load base config<br/>s2.json or s2{version}.json<br/>webui.py:507-514"]
    
    ModifyConfig["Modify config<br/>- Update batch_size<br/>- Set pretrained paths<br/>- Configure LoRA<br/>webui.py:519-536"]
    
    AdjustFP16{"is_half<br/>== False?"}
    
    DisableFP16["data['train']['fp16_run'] = False<br/>batch_size = max(1, batch_size // 2)"]
    
    WriteTemp["Write to tmp_s2.json<br/>webui.py:538-540"]
    
    SelectScript{"version in<br/>v3/v4?"}
    
    ScriptV12["cmd = 's2_train.py'<br/>webui.py:542"]
    ScriptV34["cmd = 's2_train_v3_lora.py'<br/>webui.py:544"]
    
    Spawn["p_train_SoVITS = Popen(cmd)<br/>webui.py:553"]
    
    Wait["p_train_SoVITS.wait()<br/>Block until training completes"]
    
    Refresh["SoVITS_dropdown_update,<br/>GPT_dropdown_update =<br/>change_choices()<br/>webui.py:556"]
    
    Cleanup["p_train_SoVITS = None"]
    
    UIParams --> CheckNull
    CheckNull -->|Yes| LoadConfig
    CheckNull -->|No| ShowOccupied["Return 'occupy' message"]
    
    LoadConfig --> ModifyConfig
    ModifyConfig --> AdjustFP16
    
    AdjustFP16 -->|Yes| DisableFP16
    AdjustFP16 -->|No| WriteTemp
    DisableFP16 --> WriteTemp
    
    WriteTemp --> SelectScript
    
    SelectScript -->|v1/v2/v2Pro| ScriptV12
    SelectScript -->|v3/v4| ScriptV34
    
    ScriptV12 --> Spawn
    ScriptV34 --> Spawn
    
    Spawn --> Wait
    Wait --> Refresh
    Refresh --> Cleanup
    
    style ModifyConfig fill:#fff4e1
    style SelectScript fill:#ffe1e1
```

**Configuration Modifications**

Key parameters modified before training:
1. `batch_size`: Halved if FP32 mode
2. `gpu_numbers`: Set via config dict, not environment variable (DDP handles internally)
3. `pretrained_s2G/s2D`: Initialize from pretrained weights
4. `lora_rank`: Only for v3/v4 LoRA training
5. `grad_ckpt`: Gradient checkpointing for memory efficiency

Sources: [webui.py:489-583]()

### GPT Training Configuration

```mermaid
graph TB
    UIParams["User Parameters<br/>- batch_size<br/>- total_epoch<br/>- exp_name<br/>- gpu_numbers<br/>- if_dpo, etc."]
    
    CheckNull{"p_train_GPT<br/>is None?"}
    
    LoadConfig["Load YAML config<br/>s1longer.yaml (v1)<br/>or s1longer-v2.yaml (v2+)<br/>webui.py:604-608"]
    
    ModifyConfig["Modify config<br/>- Update batch_size<br/>- Set paths<br/>- Configure DPO<br/>webui.py:613-627"]
    
    SetGPUEnv["os.environ['_CUDA_VISIBLE_DEVICES']<br/>= fix_gpu_numbers(gpu_numbers)<br/>webui.py:630"]
    
    SetHz["os.environ['hz'] = '25hz'<br/>webui.py:631"]
    
    WriteTemp["Write to tmp_s1.yaml<br/>webui.py:632-634"]
    
    BuildCmd["cmd = 's1_train.py<br/>--config_file tmp_s1.yaml'<br/>webui.py:636"]
    
    Spawn["p_train_GPT = Popen(cmd)<br/>webui.py:645"]
    
    Wait["p_train_GPT.wait()<br/>Block until training completes"]
    
    Refresh["Update weight dropdowns<br/>change_choices()<br/>webui.py:648"]
    
    Cleanup["p_train_GPT = None"]
    
    UIParams --> CheckNull
    CheckNull -->|Yes| LoadConfig
    CheckNull -->|No| ShowOccupied["Return 'occupy' message"]
    
    LoadConfig --> ModifyConfig
    ModifyConfig --> SetGPUEnv
    SetGPUEnv --> SetHz
    SetHz --> WriteTemp
    WriteTemp --> BuildCmd
    BuildCmd --> Spawn
    Spawn --> Wait
    Wait --> Refresh
    Refresh --> Cleanup
    
    style SetGPUEnv fill:#ffe1e1
    style SetHz fill:#fff4e1
```

**GPT-Specific Environment Setup**

Unlike SoVITS training, GPT training:
1. Uses environment variable `_CUDA_VISIBLE_DEVICES` for GPU selection (gets converted inside training script)
2. Sets semantic token rate via `os.environ['hz']`
3. Relies on PyTorch Lightning's DDP for multi-GPU coordination

Sources: [webui.py:590-675]()

---

## Data Preparation Pipeline Management

### One-Click Pipeline (1Aabc)

The one-click preparation pipeline orchestrates three sequential stages, each with multi-GPU parallel processing:

```mermaid
graph TB
    Start["open1abc() called<br/>webui.py:1046-1261"]
    
    CheckNull{"ps1abc<br/>is empty?"}
    
    CheckStage1A{"2-name2text.txt<br/>exists and<br/>valid?"}
    
    Stage1A["Stage 1A: BERT Extraction<br/>for i_part in gpu_names:<br/>  spawn 1-get-text.py<br/>  ps1abc.append(p)<br/>webui.py:1083-1095"]
    
    Wait1A["for p in ps1abc:<br/>  p.wait()<br/>webui.py:1101-1102"]
    
    Merge1A["Merge partial files<br/>2-name2text-0.txt +<br/>2-name2text-1.txt -> ...<br/>webui.py:1104-1111"]
    
    Stage1B["Stage 1B: Hubert Extraction<br/>for i_part in gpu_names:<br/>  spawn 2-get-hubert-wav32k.py<br/>  ps1abc.append(p)<br/>webui.py:1130-1142"]
    
    Wait1B["for p in ps1abc:<br/>  p.wait()<br/>webui.py:1148-1149"]
    
    CheckV2Pro{"'Pro' in<br/>version?"}
    
    StageSV["Speaker Verification<br/>for i_part in gpu_names:<br/>  spawn 2-get-sv.py<br/>  ps1abc.append(p)<br/>webui.py:1152-1164"]
    
    WaitSV["for p in ps1abc:<br/>  p.wait()<br/>webui.py:1165-1166"]
    
    CheckStage1C{"6-name2semantic.tsv<br/>exists and<br/>valid?"}
    
    Stage1C["Stage 1C: Semantic Tokens<br/>for i_part in gpu_names:<br/>  spawn 3-get-semantic.py<br/>  ps1abc.append(p)<br/>webui.py:1192-1204"]
    
    Wait1C["for p in ps1abc:<br/>  p.wait()<br/>webui.py:1210-1211"]
    
    Merge1C["Merge semantic files<br/>6-name2semantic-0.tsv +<br/>6-name2semantic-1.tsv -> ...<br/>webui.py:1213-1220"]
    
    Cleanup["ps1abc = []<br/>yield 'finish'<br/>webui.py:1226-1230"]
    
    ShowOccupied["Return 'occupy' message"]
    
    Start --> CheckNull
    CheckNull -->|No| ShowOccupied
    CheckNull -->|Yes| CheckStage1A
    
    CheckStage1A -->|No| Stage1A
    CheckStage1A -->|Yes| Stage1B
    
    Stage1A --> Wait1A
    Wait1A --> Merge1A
    Merge1A --> Stage1B
    
    Stage1B --> Wait1B
    Wait1B --> CheckV2Pro
    
    CheckV2Pro -->|Yes| StageSV
    CheckV2Pro -->|No| CheckStage1C
    
    StageSV --> WaitSV
    WaitSV --> CheckStage1C
    
    CheckStage1C -->|No| Stage1C
    CheckStage1C -->|Yes| Cleanup
    
    Stage1C --> Wait1C
    Wait1C --> Merge1C
    Merge1C --> Cleanup
    
    style CheckStage1A fill:#fff4e1
    style CheckV2Pro fill:#fff4e1
    style CheckStage1C fill:#fff4e1
```

**Pipeline Characteristics**

1. **Skip Logic**: Checks for existing output files before running each stage
2. **Sequential Stages**: 1A → 1B → (1B-SV if v2Pro) → 1C must run in order
3. **Parallel Within Stages**: Each stage spawns multiple GPU processes
4. **Progress Updates**: Yields UI updates like "1A-Doing", "1A-Done, 1B-Doing"
5. **Error Recovery**: Try-catch wrapper calls `close1abc()` on failure

Sources: [webui.py:1046-1261]()

### File Merging Strategy

After parallel processing completes, partial results are merged:

```mermaid
graph LR
    P0["2-name2text-0.txt<br/>(GPU 0 results)"]
    P1["2-name2text-1.txt<br/>(GPU 1 results)"]
    P2["2-name2text-2.txt<br/>(GPU 2 results)"]
    
    Read["Read all partial files<br/>opt = []<br/>for i_part in range(all_parts):<br/>  with open(txt_path) as f:<br/>    opt += f.read().split('\\n')"]
    
    Merge["Merge into single file<br/>with open(path_text, 'w') as f:<br/>  f.write('\\n'.join(opt) + '\\n')"]
    
    Delete["Delete partial files<br/>os.remove(txt_path)"]
    
    Final["2-name2text.txt<br/>(Combined results)"]
    
    P0 --> Read
    P1 --> Read
    P2 --> Read
    
    Read --> Merge
    Merge --> Delete
    Delete --> Final
    
    style Read fill:#fff4e1
    style Merge fill:#ffe1e1
```

This pattern is used for:
- Text features: [webui.py:819-827]()
- Semantic tokens: [webui.py:1003-1011](), [webui.py:1213-1220]()

Sources: [webui.py:819-827](), [webui.py:1003-1011](), [webui.py:1213-1220]()

---

## Subprocess Tool Launching

### WebUI Subprocess Management

Some tools launch their own Gradio WebUIs in separate processes:

```mermaid
graph TB
    Tools["Tool WebUIs"]
    
    subgraph "Port Allocation"
        MainUI["Main WebUI<br/>webui.py<br/>Port 9874"]
        InferUI["Inference WebUI<br/>inference_webui.py<br/>Port 9872"]
        UVR5UI["UVR5 WebUI<br/>tools/uvr5/webui.py<br/>Port 9873"]
        SubfixUI["Annotation WebUI<br/>tools/subfix_webui.py<br/>Port 9871"]
    end
    
    MainUI -->|"change_tts_inference()"| InferUI
    MainUI -->|"change_uvr5()"| UVR5UI
    MainUI -->|"change_label()"| SubfixUI
    
    InferUI -.->|"Reads from env vars:<br/>gpt_path,<br/>sovits_path,<br/>_CUDA_VISIBLE_DEVICES"| EnvVars["Environment<br/>Variables"]
    
    UVR5UI -.->|"Reads from args:<br/>infer_device,<br/>is_half"| EnvVars
    
    SubfixUI -.->|"Reads from args:<br/>load_list,<br/>is_share"| EnvVars
    
    style MainUI fill:#e1f5ff
    style InferUI fill:#ffe1e1
```

**Inference WebUI Spawning**

```python
# webui.py:331-363
def change_tts_inference(...):
    if p_tts_inference is None:
        os.environ["gpt_path"] = gpt_path
        os.environ["sovits_path"] = sovits_path
        os.environ["cnhubert_base_path"] = cnhubert_base_path
        os.environ["bert_path"] = bert_path
        os.environ["_CUDA_VISIBLE_DEVICES"] = str(fix_gpu_number(gpu_number))
        os.environ["is_half"] = str(is_half)
        os.environ["infer_ttswebui"] = str(webui_port_infer_tts)
        os.environ["is_share"] = str(is_share)
        
        cmd = f'"{python_exec}" -s GPT_SoVITS/inference_webui.py "{language}"'
        p_tts_inference = Popen(cmd, shell=True)
```

The spawned process reads these environment variables to configure itself without requiring command-line arguments.

Sources: [webui.py:331-363](), [webui.py:270-295](), [webui.py:301-325]()

---

## Resource Cleanup and Memory Management

### CUDA Memory Cleanup in API

The API server provides explicit cleanup functions for models that consume significant GPU memory:

```mermaid
graph TB
    Models["Loaded Models<br/>in api.py"]
    
    subgraph "Memory Management Functions"
        CleanBigVGAN["clean_bigvgan_model()<br/>api.py:215-223"]
        CleanHiFiGAN["clean_hifigan_model()<br/>api.py:204-212"]
        CleanSV["clean_sv_cn_model()<br/>api.py:226-234"]
    end
    
    ToCPU["model = model.cpu()<br/>Move to CPU memory"]
    SetNone["model = None<br/>Release reference"]
    EmptyCache["torch.cuda.empty_cache()<br/>Free GPU memory"]
    
    CleanBigVGAN --> ToCPU
    CleanHiFiGAN --> ToCPU
    CleanSV --> ToCPU
    
    ToCPU --> SetNone
    SetNone --> EmptyCache
    
    style ToCPU fill:#ffe1e1
    style EmptyCache fill:#d4edda
```

**Cleanup Pattern**

All cleanup functions follow the same pattern:
1. Move model to CPU (if exists)
2. Set global variable to `None`
3. Call `torch.cuda.empty_cache()` to release cached memory

This is important because:
- BigVGAN and HiFiGAN are ~200MB vocoder models
- Speaker verification model is ~100MB
- Multiple versions may be loaded during model switching

Sources: [api.py:204-234]()

### Lazy Initialization Strategy

Models are initialized only when needed:

```mermaid
graph TB
    Request["TTS Request<br/>api.py:830-1068"]
    
    CheckVersion{"model version?"}
    
    V12["v1/v2/v2Pro"]
    V3["v3"]
    V4["v4"]
    
    CheckBigVGAN{"bigvgan_model<br/>is None?"}
    CheckHiFiGAN{"hifigan_model<br/>is None?"}
    CheckSV{"sv_cn_model<br/>is None?<br/>(v2Pro only)"}
    
    InitBigVGAN["init_bigvgan()<br/>Load BigVGAN v2<br/>api.py:237-252"]
    InitHiFiGAN["init_hifigan()<br/>Load HiFiGAN v4<br/>api.py:255-279"]
    InitSV["init_sv_cn()<br/>Load eres2netv2<br/>api.py:285-287"]
    
    UseModel["Use existing model<br/>from global variable"]
    
    Request --> CheckVersion
    
    CheckVersion -->|v1/v2/v2Pro| V12
    CheckVersion -->|v3| V3
    CheckVersion -->|v4| V4
    
    V3 --> CheckBigVGAN
    V4 --> CheckHiFiGAN
    V12 --> CheckSV
    
    CheckBigVGAN -->|Yes| InitBigVGAN
    CheckBigVGAN -->|No| UseModel
    
    CheckHiFiGAN -->|Yes| InitHiFiGAN
    CheckHiFiGAN -->|No| UseModel
    
    CheckSV -->|Yes| InitSV
    CheckSV -->|No| UseModel
    
    InitBigVGAN --> UseModel
    InitHiFiGAN --> UseModel
    InitSV --> UseModel
    
    style CheckVersion fill:#fff4e1
    style InitBigVGAN fill:#ffe1e1
```

This ensures:
- Only required models are loaded into VRAM
- Model switching between versions is efficient
- Memory footprint is minimized

Sources: [api.py:854-862](), [api.py:1016-1021](), [api.py:890-893]()

---

## Batch Size and Precision Adjustment

### Automatic Batch Size Calculation

The system calculates default batch sizes based on available GPU memory:

```mermaid
graph TB
    SetDefault["set_default()<br/>webui.py:104-139"]
    
    CheckGPU{"IS_GPU<br/>(GPU available)?"}
    
    MinMem["minmem = min(mem)<br/>Smallest GPU VRAM"]
    
    CheckVersion{"version in<br/>{v3, v4}?"}
    
    BatchV12["default_batch_size =<br/>minmem // 2<br/>default_batch_size_s1 =<br/>minmem // 2"]
    
    BatchV34["default_batch_size =<br/>minmem // 8<br/>default_batch_size_s1 =<br/>minmem // 2"]
    
    CPUBatch["default_batch_size =<br/>psutil.virtual_memory().total<br/>/ 1024^3 / 4"]
    
    Clamp["Ensure minimum 1<br/>default_batch_size = max(1, ...)"]
    
    MaxBatch["default_max_batch_size =<br/>default_batch_size * 3"]
    
    SetDefault --> CheckGPU
    
    CheckGPU -->|Yes| MinMem
    CheckGPU -->|No| CPUBatch
    
    MinMem --> CheckVersion
    
    CheckVersion -->|No| BatchV12
    CheckVersion -->|Yes| BatchV34
    
    BatchV12 --> Clamp
    BatchV34 --> Clamp
    CPUBatch --> Clamp
    
    Clamp --> MaxBatch
    
    style CheckVersion fill:#fff4e1
    style BatchV34 fill:#ffe1e1
```

**Batch Size Formulas**

| Condition | SoVITS Batch Size | GPT Batch Size | Reasoning |
|-----------|-------------------|----------------|-----------|
| GPU, v1/v2 | VRAM ÷ 2 | VRAM ÷ 2 | Standard memory usage |
| GPU, v3/v4 | VRAM ÷ 8 | VRAM ÷ 2 | CFM requires more memory |
| CPU | RAM ÷ 4 | RAM ÷ 4 | Conservative for CPU training |

The formula uses GPU memory in GB as the divisor input (e.g., 8GB GPU → batch_size = 4 for v1/v2).

Sources: [webui.py:104-139]()

### Precision Fallback for FP32

When `is_half=False`, the system automatically adjusts settings:

```mermaid
graph TB
    CheckHalf{"is_half<br/>== False?"}
    
    SoVITS["SoVITS Training Config"]
    GPT["GPT Training Config"]
    
    SoVITSAdj["data['train']['fp16_run'] = False<br/>batch_size = max(1, batch_size // 2)<br/>webui.py:519-521"]
    
    GPTAdj["data['train']['precision'] = '32'<br/>batch_size = max(1, batch_size // 2)<br/>webui.py:613-615"]
    
    CheckHalf -->|Yes| SoVITS
    CheckHalf -->|Yes| GPT
    CheckHalf -->|No| NoAdj["Use FP16 settings<br/>No adjustment"]
    
    SoVITS --> SoVITSAdj
    GPT --> GPTAdj
    
    style SoVITSAdj fill:#ffe1e1
    style GPTAdj fill:#ffe1e1
```

FP32 mode uses 2x more memory per parameter, so batch size is halved to maintain similar memory usage.

Sources: [webui.py:519-521](), [webui.py:613-615]()

---

## Training Configuration File Management

### Temporary Configuration Pattern

Training processes use temporary configuration files to avoid conflicts:

```mermaid
graph LR
    BaseConfig["Base Config<br/>s2.json or<br/>s1longer.yaml"]
    
    LoadAndModify["Load → Modify<br/>Python dict/YAML"]
    
    TempFile["Temporary Config<br/>TEMP/tmp_s2.json or<br/>TEMP/tmp_s1.yaml"]
    
    TrainingScript["Training Script<br/>s2_train.py or<br/>s1_train.py"]
    
    Cleanup["Temp file persists<br/>for debugging,<br/>overwritten on next run"]
    
    BaseConfig --> LoadAndModify
    LoadAndModify --> TempFile
    TempFile --> TrainingScript
    TrainingScript --> Cleanup
    
    style TempFile fill:#ffe1e1
```

**Configuration Flow**

1. Load base config from `GPT_SoVITS/configs/`
2. Modify parameters based on user input
3. Write to `TEMP/tmp_s2.json` or `TEMP/tmp_s1.yaml`
4. Pass temp file path to training script
5. Temp file remains for inspection but gets overwritten next run

Sources: [webui.py:538-540](), [webui.py:632-634]()

### Multi-GPU Training Configuration

**SoVITS Multi-GPU (s2_train.py)**

GPU allocation is handled via config file, not environment variable:

```python
# webui.py:530
data["train"]["gpu_numbers"] = gpu_numbers1Ba  # e.g., "0,1,2"

# Inside s2_train.py (not shown in provided files)
# Reads config["train"]["gpu_numbers"]
# Uses torch.nn.DataParallel or DistributedDataParallel
```

**GPT Multi-GPU (s1_train.py)**

Uses environment variable for PyTorch Lightning DDP:

```python
# webui.py:630
os.environ["_CUDA_VISIBLE_DEVICES"] = str(fix_gpu_numbers(gpu_numbers.replace("-", ",")))

# Inside s1_train.py (not shown in provided files)
# PyTorch Lightning trainer reads CUDA_VISIBLE_DEVICES
# Automatically sets up DDP across visible GPUs
```

Sources: [webui.py:530](), [webui.py:630]()

---

## Process Monitoring and UI Integration

### Gradio UI Updates via Yielding

Process management functions use Python generators to provide real-time UI updates:

```mermaid
graph TB
    UserClick["User clicks button"]
    
    FunctionCall["Call process function<br/>(returns generator)"]
    
    Yield1["yield (<br/>  'Process opening',<br/>  hide_open_button,<br/>  show_close_button<br/>)"]
    
    GradioUpdate["Gradio updates UI<br/>immediately"]
    
    SpawnWait["Spawn process<br/>p.wait()"]
    
    Yield2["yield (<br/>  'Process complete',<br/>  show_open_button,<br/>  hide_close_button<br/>)"]
    
    GradioFinal["Gradio final update"]
    
    UserClick --> FunctionCall
    FunctionCall --> Yield1
    Yield1 --> GradioUpdate
    GradioUpdate --> SpawnWait
    SpawnWait --> Yield2
    Yield2 --> GradioFinal
    
    style Yield1 fill:#ffe1e1
    style Yield2 fill:#ffe1e1
```

**Yield Pattern**

All process management functions follow this pattern:
```python
def open_process(...):
    if process_var is None:
        # Initial yield: update UI to "running" state
        yield (
            process_info(name, "opened"),
            {"__type__": "update", "visible": False},  # hide open button
            {"__type__": "update", "visible": True},   # show close button
        )
        
        # Do actual work
        p = Popen(cmd, shell=True)
        p.wait()
        
        # Final yield: update UI to "complete" state
        yield (
            process_info(name, "finish"),
            {"__type__": "update", "visible": True},   # show open button
            {"__type__": "update", "visible": False},  # hide close button
        )
```

Sources: [webui.py:280-295](), [webui.py:386-405](), [webui.py:812-840]()

### Process State Messages

The `process_info()` function provides internationalized status messages:

| Indicator | English Meaning | Used When |
|-----------|----------------|-----------|
| `"opened"` | "Process opened" | Process starts |
| `"closed"` | "Process closed" | Process terminated |
| `"running"` | "Process running" | Process in progress |
| `"finish"` | "Process finished" | Process completed successfully |
| `"failed"` | "Process failed" | Process encountered error |
| `"occupy"` | "Process occupied, must terminate before starting next" | Tried to start while running |

Sources: [webui.py:244-264]()

---

## Summary

The GPT-SoVITS process management system provides:

1. **Robust Hardware Detection**: Automatic GPU enumeration with capability assessment
2. **Flexible GPU Allocation**: Support for single-GPU, multi-GPU, and multi-process scenarios
3. **Safe Process Lifecycle**: Prevention of concurrent execution via null checks
4. **Platform Portability**: Cross-platform process termination (Windows/Unix)
5. **Memory Optimization**: Automatic batch size calculation and precision fallback
6. **User-Friendly UI**: Real-time status updates via generator pattern
7. **Resource Cleanup**: Explicit memory management for GPU models

The architecture balances simplicity (global process variables) with functionality (multi-GPU parallel processing) to provide a reliable training and inference environment.

Sources: [webui.py:1-1261](), [config.py:148-196](), [api.py:204-287]()

---

# Page: Version Detection and Model Loading

# Version Detection and Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [api.py](api.py)
- [config.py](config.py)
- [tools/assets.py](tools/assets.py)
- [webui.py](webui.py)

</details>



## Overview

The `process_ckpt.py` module provides automatic version detection and checkpoint loading functionality for SoVITS models. The system identifies model versions (v1, v2, v3, v4, v2Pro, v2ProPlus) without loading full weights into memory, enabling efficient model switching in the WebUI and API.

**Core Functions:**
- `get_sovits_version_from_path_fast()` - Three-tier version detection (hash → header → size)
- `load_sovits_new()` - Checkpoint loading with custom byte prefix handling
- `savee()` - Training checkpoint save with version encoding
- `my_save()` / `my_save2()` - File saving with Chinese path support

**Key Integration Points:**
- [GPT_SoVITS/inference_webui.py:229-368]() - `change_sovits_weights()`
- [api.py:381-464]() - `get_sovits_weights()`
- [GPT_SoVITS/inference_webui_fast.py:233-298]() - Fast inference pipeline

See [Model Versions and Evolution](#1.2) for architecture differences between versions.

**Sources:** [GPT_SoVITS/process_ckpt.py:1-139]()

---

## Version Detection Strategy

The system employs a three-tiered detection strategy to identify model versions from checkpoint files without loading the full model into memory.

### Detection Flow

**get_sovits_version_from_path_fast() Function Flow**

```mermaid
flowchart TD
    Start["get_sovits_version_from_path_fast(sovits_path)"] --> Hash["get_hash_from_file()<br/>MD5 of first 8192 bytes"]
    Hash --> CheckHash{"hash in<br/>hash_pretrained_dict?"}
    CheckHash -->|Yes| ReturnHash["Return hash_pretrained_dict[hash]<br/>[version, model_version, if_lora]"]
    CheckHash -->|No| ReadHead["open(sovits_path, 'rb')<br/>read first 2 bytes"]
    ReadHead --> CheckHead{"bytes != 'PK'?"}
    CheckHead -->|Yes| DecodeHead["Look up in head2version dict"]
    DecodeHead --> ReturnHead["Return head2version[bytes]<br/>[version, model_version, if_lora]"]
    CheckHead -->|No| GetSize["os.path.getsize(sovits_path)"]
    GetSize --> CheckSize{"size < 82978KB?"}
    CheckSize -->|Yes| V1["version = 'v1'<br/>model_version = 'v1'<br/>if_lora_v3 = False"]
    CheckSize -->|No| CheckSize2{"size < 700MB?"}
    CheckSize2 -->|Yes| V2["version = 'v2'<br/>model_version = 'v2'<br/>if_lora_v3 = False"]
    CheckSize2 -->|No| V3["version = 'v2'<br/>model_version = 'v3'<br/>if_lora_v3 = False"]
    V1 --> ReturnSize["Return tuple"]
    V2 --> ReturnSize
    V3 --> ReturnSize
    ReturnHash --> End["Tuple: [version, model_version, if_lora_v3]"]
    ReturnHead --> End
    ReturnSize --> End
```

**Sources:** [GPT_SoVITS/process_ckpt.py:100-126](), [GPT_SoVITS/process_ckpt.py:92-97]()

### Tier 1: Hash-Based Detection (Pretrained Models)

The `hash_pretrained_dict` dictionary maps MD5 hashes (first 8192 bytes) to version information for all official pretrained models.

| Hash (MD5) | Version | Model Version | LoRA | Checkpoint File |
|------------|---------|---------------|------|-----------------|
| `dc3c97e17592963677a4a1681f30c653` | v2 | v2 | No | `s2G488k.pth` |
| `6642b37f3dbb1f76882b69937c95a5f3` | v2 | v2 | No | `s2G2333k.pth` |
| `43797be674a37c1c83ee81081941ed0f` | v2 | v3 | No | `s2Gv3.pth` |
| `4f26b9476d0c5033e04162c486074374` | v2 | v4 | No | `s2Gv4.pth` |
| `c7e9fce2223f3db685cdfa1e6368728a` | v2 | v2Pro | No | `s2Gv2Pro.pth` |
| `66b313e39455b57ab1b0bc0b239c9d0a` | v2 | v2ProPlus | No | `s2Gv2ProPlus.pth` |

The `get_hash_from_file()` function computes the MD5 hash using `hashlib.md5()` on the first 8192 bytes of the file.

**Sources:** [GPT_SoVITS/process_ckpt.py:81-97](), [GPT_SoVITS/process_ckpt.py:100-104]()

### Tier 2: Byte Header Detection (New Weights)

The `my_save2()` function replaces the standard PyTorch `b"PK"` magic bytes with custom 2-byte version headers. The `head2version` dictionary decodes these headers.

**head2version Dictionary:**

| Byte Header | Symbol Version | Model Version | LoRA | Description |
|-------------|----------------|---------------|------|-------------|
| `b"00"` | v1 | v1 | No | Original version (322 phonemes) |
| `b"01"` | v2 | v2 | No | V2 symbols (340+ phonemes) |
| `b"02"` | v2 | v3 | No | V3 full weights (CFM) |
| `b"03"` | v2 | v3 | Yes | V3 LoRA adapter |
| `b"04"` | v2 | v4 | Yes | V4 LoRA adapter |
| `b"05"` | v2 | v2Pro | No | V2Pro speaker verification |
| `b"06"` | v2 | v2ProPlus | No | V2ProPlus enhanced SV |

**Version Tuple Structure:**
- `[0]` **Symbol version**: Controls `dict_language` and phoneme sequence encoding
- `[1]` **Model version**: Determines architecture class (`SynthesizerTrn` vs `SynthesizerTrnV3`)
- `[2]` **LoRA flag**: If `True`, requires pretrained base model for adapter loading

**Sources:** [GPT_SoVITS/process_ckpt.py:22-27](), [GPT_SoVITS/process_ckpt.py:72-80](), [GPT_SoVITS/process_ckpt.py:106-109]()

### Tier 3: File Size Fallback (Legacy Weights)

For old checkpoint files without custom headers (standard PyTorch `"PK"` magic bytes), version is inferred from file size:

- **< 82,978 KB**: v1 weights
- **< 700 MB**: v2 weights  
- **≥ 700 MB**: v3 weights (symbol version = v2)

**Sources:** [GPT_SoVITS/process_ckpt.py:110-126]()

---

## Checkpoint Loading Process

### Standard Loading with Byte Prefix Handling

The `load_sovits_new()` function normalizes checkpoint loading by handling both standard PyTorch files and version-encoded files.

**load_sovits_new() Function Flow**

```mermaid
flowchart TD
    Start["load_sovits_new(sovits_path)"] --> Open["f = open(sovits_path, 'rb')"]
    Open --> ReadMeta["meta = f.read(2)"]
    ReadMeta --> CheckMeta{"meta != b'PK'?"}
    CheckMeta -->|Yes| PrependPK["data = b'PK' + f.read()"]
    PrependPK --> CreateBIO["bio = BytesIO()<br/>bio.write(data)<br/>bio.seek(0)"]
    CreateBIO --> LoadBIO["torch.load(bio, map_location='cpu')"]
    CheckMeta -->|No| LoadDirect["torch.load(sovits_path, map_location='cpu')"]
    LoadBIO --> Return["Return checkpoint dict"]
    LoadDirect --> Return
```

**Checkpoint Dictionary Structure:**

```python
checkpoint = {
    "weight": {layer_name: tensor, ...},  # Model state_dict
    "config": {...},                       # HPS object (hyperparameters)
    "info": "8epoch_25000iteration",       # Training metadata
    "lora_rank": 16                        # Optional: LoRA models only
}
```

**Sources:** [GPT_SoVITS/process_ckpt.py:129-138]()

---

## LoRA Weight Handling

### LoRA Detection and Loading

V3 and V4 models support LoRA training with 8GB VRAM. LoRA checkpoints contain adapter weights that must be applied on top of pretrained base models.

**LoRA Loading Flow (change_sovits_weights)**

```mermaid
flowchart TB
    Start["change_sovits_weights(sovits_path)"] --> Detect["version, model_version, if_lora_v3 =<br/>get_sovits_version_from_path_fast(sovits_path)"]
    Detect --> CheckLoRA{"if_lora_v3 == True?"}
    CheckLoRA -->|No| LoadDirect["dict_s2 = load_sovits_new(sovits_path)<br/>vq_model.load_state_dict(dict_s2['weight'])"]
    CheckLoRA -->|Yes| CheckBaseExists{"pretrained_sovits_name[model_version]<br/>exists?"}
    CheckBaseExists -->|No| RaiseError["raise FileExistsError<br/>'底模缺失，无法加载相应 LoRA 权重'"]
    CheckBaseExists -->|Yes| LoadBase["path_sovits = pretrained_sovits_name[model_version]<br/>base_dict = load_sovits_new(path_sovits)"]
    LoadBase --> LoadBaseWeights["vq_model.load_state_dict(base_dict['weight'])"]
    LoadBaseWeights --> GetRank["lora_rank = dict_s2['lora_rank']"]
    GetRank --> CreateConfig["lora_config = LoraConfig(<br/>  target_modules=['to_k','to_q','to_v','to_out.0'],<br/>  r=lora_rank, lora_alpha=lora_rank)"]
    CreateConfig --> ApplyPEFT["vq_model.cfm = get_peft_model(<br/>  vq_model.cfm, lora_config)"]
    ApplyPEFT --> LoadAdapterWeights["vq_model.load_state_dict(dict_s2['weight'])"]
    LoadAdapterWeights --> MergeUnload["vq_model.cfm = vq_model.cfm.merge_and_unload()"]
    MergeUnload --> SetEval["vq_model.eval()"]
    LoadDirect --> SetEval
```

**Pretrained Base Model Paths (from config.py):**

```python
pretrained_sovits_name = {
    "v3": "GPT_SoVITS/pretrained_models/s2Gv3.pth",
    "v4": "GPT_SoVITS/pretrained_models/gsv-v4-pretrained/s2Gv4.pth"
}
```

**Sources:** [GPT_SoVITS/inference_webui.py:322-342](), [api.py:445-461](), [config.py:12-19]()

### LoRA Configuration Details

The PEFT library applies LoRA adapters specifically to the CFM (Continuous Flow Matching) module's attention layers.

**LoraConfig Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `target_modules` | `["to_k", "to_q", "to_v", "to_out.0"]` | Attention projection layers |
| `r` | Extracted from `checkpoint["lora_rank"]` | LoRA rank (typically 8-32) |
| `lora_alpha` | Same as `r` | Scaling factor |
| `init_lora_weights` | `True` | Initialize weights before loading |

**Module Hierarchy:**
```
vq_model (SynthesizerTrnV3)
└── cfm (CFM module)
    └── DiT blocks
        └── Attention layers
            ├── to_k   (Key projection)
            ├── to_q   (Query projection)
            ├── to_v   (Value projection)
            └── to_out.0 (Output projection)
```

After loading adapter weights, `vq_model.cfm.merge_and_unload()` merges the LoRA matrices into the base weights for efficient inference.

**Sources:** [GPT_SoVITS/inference_webui.py:330-340](), [api.py:450-459]()

---

## Checkpoint Saving Functions

### my_save() - Chinese Path Support

The `my_save()` function handles non-ASCII characters in file paths (common for Chinese Windows users) by saving to a temporary file first.

**Function Logic:**

```python
def my_save(fea, path):
    dir = os.path.dirname(path)      # Extract directory
    name = os.path.basename(path)     # Extract filename
    tmp_path = "%s.pth" % (ttime())   # Temporary name: timestamp.pth
    torch.save(fea, tmp_path)         # Save to temp (ASCII path)
    shutil.move(tmp_path, "%s/%s" % (dir, name))  # Move to final path
```

This avoids `torch.save()` failures with non-ASCII paths on some platforms.

**Sources:** [GPT_SoVITS/process_ckpt.py:12-17]()

### my_save2() - Version-Encoded Save

The `my_save2()` function writes checkpoints with custom byte headers for version identification.

**Function Logic:**

```python
def my_save2(fea, path, model_version):
    bio = BytesIO()
    torch.save(fea, bio)              # Save to memory buffer
    bio.seek(0)
    data = bio.getvalue()             # Get raw bytes
    byte = model_version2byte[model_version]  # Get version bytes
    data = byte + data[2:]            # Replace 'PK' with version bytes
    with open(path, 'wb') as f:
        f.write(data)                 # Write modified data
```

**model_version2byte Mapping:**

```python
model_version2byte = {
    "v3": b"03",        # V3 LoRA
    "v4": b"04",        # V4 LoRA
    "v2Pro": b"05",     # V2Pro
    "v2ProPlus": b"06"  # V2ProPlus
}
```

**Sources:** [GPT_SoVITS/process_ckpt.py:22-38]()

### savee() - Training Checkpoint Save

The `savee()` function is called during training to save model checkpoints with appropriate versioning.

**Function Signature:**

```python
def savee(ckpt, name, epoch, steps, hps, model_version=None, lora_rank=None)
```

**Checkpoint Construction:**

```python
opt = OrderedDict()
opt["weight"] = {}
for key in ckpt.keys():
    if "enc_q" in key:        # Skip encoder quantizer (not needed for inference)
        continue
    opt["weight"][key] = ckpt[key].half()  # Convert to FP16
opt["config"] = hps           # Hyperparameters dict
opt["info"] = "%sepoch_%siteration" % (epoch, steps)  # Training progress
if lora_rank:
    opt["lora_rank"] = lora_rank  # LoRA models only
```

**Save Logic Flow:**

```mermaid
flowchart TD
    Start["savee(ckpt, name, epoch, steps, hps, model_version, lora_rank)"] --> BuildDict["Build checkpoint OrderedDict<br/>with weight, config, info"]
    BuildDict --> CheckLoRA{"lora_rank<br/>provided?"}
    CheckLoRA -->|Yes| AddRank["opt['lora_rank'] = lora_rank"]
    AddRank --> UseSave2["my_save2(opt, path, model_version)"]
    CheckLoRA -->|No| CheckPro{"'Pro' in<br/>model_version?"}
    CheckPro -->|Yes| UseSave2
    CheckPro -->|No| UseSave1["my_save(opt, path)"]
    UseSave2 --> Return["Return 'Success.'"]
    UseSave1 --> Return
```

**Sources:** [GPT_SoVITS/process_ckpt.py:41-60]()

---

## Integration Points

### Inference WebUI Integration

The main WebUI uses `change_sovits_weights()` when the user selects a model from the dropdown menu.

**change_sovits_weights() Flow in inference_webui.py**

```mermaid
flowchart TD
    Start["User selects SoVITS model<br/>SoVITS_dropdown.change()"] --> CallFunc["change_sovits_weights(sovits_path)"]
    CallFunc --> CheckName{"'！' or '!' in<br/>sovits_path?"}
    CheckName -->|Yes| MapName["sovits_path = name2sovits_path[sovits_path]"]
    MapName --> GetVer["version, model_version, if_lora_v3 =<br/>get_sovits_version_from_path_fast(sovits_path)"]
    CheckName -->|No| GetVer
    GetVer --> UpdateGlobals["Update globals:<br/>version, model_version, if_lora_v3"]
    UpdateGlobals --> UpdateDictLang["dict_language = dict_language_v1 if version == 'v1'<br/>else dict_language_v2"]
    UpdateDictLang --> YieldLoading["yield loading message to UI"]
    YieldLoading --> LoadCkpt["dict_s2 = load_sovits_new(sovits_path)<br/>hps = DictToAttrRecursive(dict_s2['config'])"]
    LoadCkpt --> DetectSymVer["if 'enc_p.text_embedding.weight' not in dict_s2:<br/>  hps.model.version = 'v2'<br/>elif shape[0] == 322:<br/>  hps.model.version = 'v1'<br/>else:<br/>  hps.model.version = 'v2'"]
    DetectSymVer --> CheckModelVer{"model_version in<br/>{v3, v4}?"}
    CheckModelVer -->|No| CreateV12["vq_model = SynthesizerTrn()"]
    CheckModelVer -->|Yes| CreateV34["vq_model = SynthesizerTrnV3()"]
    CreateV12 --> LoadWeights["Load weights<br/>(with LoRA handling if needed)"]
    CreateV34 --> LoadWeights
    LoadWeights --> YieldComplete["yield completion message to UI"]
```

**Global Variables Updated:**
- `version` - Controls `dict_language` and phoneme encoding (v1 vs v2 symbol tables)
- `model_version` - Determines architecture class and vocoder initialization
- `if_lora_v3` - Boolean flag controlling LoRA loading path
- `vq_model` - The loaded SoVITS model instance
- `hps` - Hyperparameters from checkpoint config

**Sources:** [GPT_SoVITS/inference_webui.py:229-368]()

### API Server Integration

The API server (`api.py`) uses the same version detection system in the `get_sovits_weights()` function, which is called when changing models via the `/control` endpoint.

**get_sovits_weights() Function Flow:**

```mermaid
flowchart TD
    Start["get_sovits_weights(sovits_path)"] --> GetVer["version, model_version, if_lora_v3 =<br/>get_sovits_version_from_path_fast(sovits_path)"]
    GetVer --> LoadCkpt["dict_s2 = load_sovits_new(sovits_path)<br/>hps = DictToAttrRecursive(dict_s2['config'])"]
    LoadCkpt --> DetectSymVer["Detect symbol version from<br/>enc_p.text_embedding.weight shape"]
    DetectSymVer --> CheckV34{"model_version in<br/>{v3, v4}?"}
    CheckV34 -->|Yes| InitVocoder["if model_version == 'v3':<br/>  init_bigvgan()<br/>elif model_version == 'v4':<br/>  init_hifigan()"]
    CheckV34 -->|No| CheckPro{"'Pro' in<br/>model_version?"}
    CheckPro -->|Yes| InitSV["if sv_cn_model == None:<br/>  init_sv_cn()"]
    InitVocoder --> CreateV34["vq_model = SynthesizerTrnV3()"]
    CheckPro -->|No| CreateV12["vq_model = SynthesizerTrn()"]
    InitSV --> CreateV12
    CreateV34 --> LoadWeights["Load weights with LoRA handling"]
    CreateV12 --> LoadWeights
    LoadWeights --> CreateObj["return Sovits(vq_model, hps)"]
```

**Sovits Class:**

```python
class Sovits:
    def __init__(self, vq_model, hps):
        self.vq_model = vq_model  # SynthesizerTrn or SynthesizerTrnV3
        self.hps = hps            # Hyperparameters
```

**Sources:** [api.py:381-464](), [api.py:372-375]()

### Fast Inference WebUI Integration  

The fast inference pipeline (`inference_webui_fast.py`) uses version detection within the `TTS_Config` and `TTS` classes.

**Initialization Flow:**

```python
# Load initial config from environment or weight.json
gpt_path = os.environ.get("gpt_path", weight_data.get("GPT", {}).get(version, GPT_names[-1]))
sovits_path = os.environ.get("sovits_path", weight_data.get("SoVITS", {}).get(version, SoVITS_names[0]))

# Initialize TTS config and pipeline
tts_config = TTS_Config("GPT_SoVITS/configs/tts_infer.yaml")
tts_config.update_version(version)  # Sets version-specific parameters
tts_pipeline = TTS(tts_config)      # Internally calls get_sovits_version_from_path_fast

# When user changes model
def change_sovits_weights(sovits_path):
    version, model_version, if_lora_v3 = get_sovits_version_from_path_fast(sovits_path)
    tts_pipeline.init_vits_weights(sovits_path)  # Reloads model with version detection
```

**Sources:** [GPT_SoVITS/inference_webui_fast.py:228-298](), [GPT_SoVITS/inference_webui_fast.py:125-147]()

---

## Model Instantiation Logic

After version detection, the system instantiates the appropriate model class and initializes version-specific components.

### Model Class Selection

| Model Version | Python Class | Config File | Vocoder | Additional Components |
|---------------|--------------|-------------|---------|----------------------|
| v1, v2 | `SynthesizerTrn` | `s2.json` | Built-in decoder | None |
| v2Pro | `SynthesizerTrn` | `s2v2Pro.json` | Built-in decoder | `sv_cn_model` (SV) |
| v2ProPlus | `SynthesizerTrn` | `s2v2ProPlus.json` | Built-in decoder | `sv_cn_model` (SV) |
| v3 | `SynthesizerTrnV3` | `s2.json` | `bigvgan_model` | BigVGAN v2 24kHz |
| v4 | `SynthesizerTrnV3` | `s2.json` | `hifigan_model` | HiFi-GAN v4 48kHz |

**Sources:** [GPT_SoVITS/inference_webui.py:293-311](), [api.py:408-431]()

### Symbol Version Detection

The symbol version (v1 vs v2) determines which phoneme vocabulary to use for text processing. This is detected by examining the text embedding layer shape.

**Detection Logic:**

```python
# From inference_webui.py:285-290
if "enc_p.text_embedding.weight" not in dict_s2["weight"]:
    hps.model.version = "v2"  # V3/V4 architecture with v2 symbols
elif dict_s2["weight"]["enc_p.text_embedding.weight"].shape[0] == 322:
    hps.model.version = "v1"  # Original 322 phoneme vocabulary
else:
    hps.model.version = "v2"  # Extended 340+ phoneme vocabulary
```

**Symbol Version Impact:**
- `version = "v1"`: Uses `dict_language_v1` (6 language options)
- `version = "v2"`: Uses `dict_language_v2` (10 language options including Cantonese and Korean)

**Sources:** [GPT_SoVITS/inference_webui.py:285-291](), [GPT_SoVITS/inference_webui.py:140-161]()

### Vocoder Initialization

V3 and V4 models require external vocoders that are initialized on-demand.

**Vocoder Loading Functions:**

```python
# V3: BigVGAN
def init_bigvgan():
    global bigvgan_model
    from BigVGAN import bigvgan
    bigvgan_model = bigvgan.BigVGAN.from_pretrained(
        "GPT_SoVITS/pretrained_models/models--nvidia--bigvgan_v2_24khz_100band_256x",
        use_cuda_kernel=False
    )
    bigvgan_model.remove_weight_norm()
    bigvgan_model = bigvgan_model.eval().to(device)

# V4: HiFi-GAN
def init_hifigan():
    global hifigan_model
    hifigan_model = Generator(
        initial_channel=100, resblock="1",
        upsample_rates=[10, 6, 2, 2, 2], ...
    )
    state_dict = torch.load("GPT_SoVITS/pretrained_models/gsv-v4-pretrained/vocoder.pth")
    hifigan_model.load_state_dict(state_dict)
    hifigan_model = hifigan_model.eval().to(device)
```

**Sources:** [GPT_SoVITS/inference_webui.py:440-485](), [api.py:237-280]()

---

## Summary

The version detection and model loading system provides:

1. **Fast version identification** without loading full model weights into memory
2. **Backwards compatibility** with legacy checkpoint formats through file size fallback
3. **Forward compatibility** through extensible byte header system
4. **LoRA support** with automatic base model loading and adapter merging
5. **Robust file handling** for non-ASCII paths

This system enables seamless switching between model versions in the UI and API while maintaining compatibility across all historical checkpoint formats.

**Sources:** [GPT_SoVITS/process_ckpt.py:1-139](), [config.py:12-75]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/my_utils.py](tools/my_utils.py)
- [tools/slice_audio.py](tools/slice_audio.py)
- [tools/slicer2.py](tools/slicer2.py)
- [tools/subfix_webui.py](tools/subfix_webui.py)
- [tools/uvr5/webui.py](tools/uvr5/webui.py)

</details>



## Purpose and Scope

This page documents the internationalization (i18n) system used throughout GPT-SoVITS to support multiple languages in user interfaces, error messages, and documentation. The system provides automatic language detection, translation management, and runtime language switching capabilities for all text displayed to users.

For information about text processing for TTS synthesis (G2P conversion, phoneme generation), see [Text Processing](#4).

---

## System Overview

The GPT-SoVITS internationalization system is built around the `I18nAuto` class located in `tools/i18n/i18n.py`. This class provides a simple, callable interface for translating UI strings at runtime based on user language preferences.

### Core Architecture

```mermaid
graph TB
    subgraph "Language Detection"
        EnvVar["Environment Variable<br/>os.environ.get('language')"]
        CmdArg["Command Line Argument<br/>sys.argv[-1]"]
        AutoDetect["Auto Detection<br/>scan_language_list()"]
    end
    
    subgraph "I18nAuto Class"
        Init["I18nAuto.__init__()<br/>language parameter"]
        Call["I18nAuto.__call__()<br/>Translation lookup"]
        LanguageList["scan_language_list()<br/>Available languages"]
    end
    
    subgraph "Translation Sources"
        I18nFiles["tools/i18n/<br/>Translation files<br/>.json or .yaml"]
        FallbackText["Original String<br/>If no translation found"]
    end
    
    subgraph "Usage Locations"
        WebUI["Main WebUI<br/>webui.py"]
        UVR5UI["UVR5 WebUI<br/>tools/uvr5/webui.py"]
        SubfixUI["Annotation WebUI<br/>tools/subfix_webui.py"]
        Utils["Utilities<br/>tools/my_utils.py"]
        API["API Responses<br/>api.py / api_v2.py"]
    end
    
    EnvVar --> Init
    CmdArg --> Init
    AutoDetect --> Init
    
    Init --> Call
    LanguageList --> Init
    
    Call --> I18nFiles
    Call --> FallbackText
    
    I18nFiles --> WebUI
    I18nFiles --> UVR5UI
    I18nFiles --> SubfixUI
    I18nFiles --> Utils
    I18nFiles --> API
```

**Sources:** [tools/uvr5/webui.py:7-10](), [tools/subfix_webui.py:2-5](), [tools/my_utils.py:11-13]()

---

## I18nAuto Class

### Initialization Patterns

The `I18nAuto` class supports three initialization patterns, each used in different parts of the codebase:

#### Pattern 1: Default Auto Detection

Used in simple UI modules that don't need explicit language control:

```python
from tools.i18n.i18n import I18nAuto
i18n = I18nAuto()
```

This pattern relies on the system's default language detection mechanism.

**Sources:** [tools/uvr5/webui.py:7-10]()

#### Pattern 2: Environment Variable

Used in utility modules that may be imported by various parts of the system:

```python
from tools.i18n.i18n import I18nAuto
i18n = I18nAuto(language=os.environ.get("language", "Auto"))
```

This allows language to be configured via environment variables, with "Auto" as the fallback.

**Sources:** [tools/my_utils.py:11-13]()

#### Pattern 3: Command Line Argument

Used in standalone WebUI scripts that accept language as a command-line parameter:

```python
from tools.i18n.i18n import I18nAuto, scan_language_list
language = sys.argv[-1] if sys.argv[-1] in scan_language_list() else "Auto"
i18n = I18nAuto(language=language)
```

This validates the command line argument against available languages before initialization.

**Sources:** [tools/subfix_webui.py:2-5]()

### Translation Interface

The `I18nAuto` instance is called as a function to translate strings:

```python
i18n("Text to translate")
```

The translation system:
1. Looks up the translation in the configured language's translation file
2. Returns the translated string if found
3. Falls back to the original string if no translation exists
4. Preserves formatting and special characters

---

## Usage Patterns

### Gradio UI Elements

The i18n system is heavily used in Gradio UI components to localize labels, descriptions, and markdown content:

```mermaid
graph LR
    subgraph "Gradio Components"
        Markdown["gr.Markdown<br/>Documentation text"]
        Label["Component Labels<br/>gr.Textbox.label<br/>gr.Button.label"]
        Info["Info/Placeholder<br/>gr.Textbox.info<br/>gr.Textbox.placeholder"]
        Value["Component Values<br/>Markdown content"]
    end
    
    subgraph "i18n Usage"
        SingleLine["i18n('Simple string')"]
        MultiLine["i18n('Text') + '<br>' + i18n('More text')"]
        Template["i18n('Template {var}').format(var=value)"]
    end
    
    SingleLine --> Label
    MultiLine --> Markdown
    MultiLine --> Value
    Template --> Info
```

**Sources:** [tools/uvr5/webui.py:130-217](), [tools/subfix_webui.py:312-316]()

### Example: Multi-line Markdown Translation

```python
gr.Markdown(
    value=i18n("本软件以MIT协议开源, 作者不对软件具备任何控制力, 使用软件者、传播软件导出的声音者自负全责.")
    + "<br>"
    + i18n("如不认可该条款, 则不能使用或引用软件包内任何代码和文件. 详见根目录LICENSE.")
)
```

This pattern concatenates translated strings with HTML formatting to create multi-paragraph text.

**Sources:** [tools/uvr5/webui.py:130-133]()

### Example: Component Label Translation

```python
model_choose = gr.Dropdown(label=i18n("模型"), choices=uvr5_names)
dir_wav_input = gr.Textbox(
    label=i18n("输入待处理音频文件夹路径"),
    placeholder="C:\\Users\\Desktop\\todo-songs",
)
```

Component labels are always wrapped in `i18n()` calls to support localization.

**Sources:** [tools/uvr5/webui.py:173-177]()

### Example: Complex Instructions with HTML

```python
gr.Markdown(
    value=html_left(
        i18n("人声伴奏分离批量处理， 使用UVR5模型。")
        + "<br>"
        + i18n("合格的文件夹路径格式举例： E:\\codes\\py39\\vits_vc_gpu\\白鹭霜华测试样例(去文件管理器地址栏拷就行了)。")
        + "<br>"
        + i18n("模型分为三类：")
        # ... more lines
    )
)
```

Complex documentation sections combine `i18n()` calls with HTML formatting helper functions.

**Sources:** [tools/uvr5/webui.py:138-169]()

---

## Error Message Localization

Error messages throughout the codebase are wrapped in `i18n()` calls to provide localized feedback:

### Pattern: Direct Message Translation

```python
raise RuntimeError(i18n("音频加载失败"))
```

Runtime errors use `i18n()` to translate error messages before raising exceptions.

**Sources:** [tools/my_utils.py:35]()

### Pattern: Warning Messages with Gradio

```python
gr.Warning(i18n("以下文件或文件夹不存在"))
gr.Warning(i18n("缺少音素数据集"))
gr.Warning(i18n("路径不能为空"))
```

Gradio warning dialogs display localized messages to users.

**Sources:** [tools/my_utils.py:69-85](), [tools/my_utils.py:124-137]()

### Pattern: Path-Specific Errors

```python
if os.path.exists(wav_path):
    ...
else:
    gr.Warning(wav_path + i18n("路径错误"))
```

Error messages can concatenate dynamic content (like file paths) with translated error descriptions.

**Sources:** [tools/my_utils.py:112]()

---

## Language Selection Flow

### System Initialization

```mermaid
graph TD
    Start["Application Start"]
    
    CheckEnv{"Environment Variable<br/>'language' set?"}
    CheckArg{"Command Line<br/>Argument provided?"}
    ValidateLang{"Language in<br/>scan_language_list()?"}
    
    UseEnv["Use env variable<br/>language"]
    UseArg["Use CLI argument<br/>language"]
    UseAuto["Use 'Auto'<br/>Auto-detection"]
    
    CreateI18n["Create I18nAuto<br/>instance with language"]
    LoadTranslations["Load translation<br/>files from tools/i18n/"]
    Ready["Ready for<br/>translation calls"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| CheckArg
    CheckArg -->|Yes| ValidateLang
    CheckArg -->|No| UseAuto
    
    ValidateLang -->|Valid| UseArg
    ValidateLang -->|Invalid| UseAuto
    
    UseEnv --> CreateI18n
    UseArg --> CreateI18n
    UseAuto --> CreateI18n
    
    CreateI18n --> LoadTranslations
    LoadTranslations --> Ready
```

**Sources:** [tools/subfix_webui.py:2-5](), [tools/my_utils.py:11-13]()

### Runtime Translation Lookup

```mermaid
graph TD
    Call["i18n('string')"]
    
    CheckCache{"Translation<br/>in cache?"}
    CheckLang{"Current language<br/>has translation?"}
    CheckDefault{"English<br/>translation exists?"}
    
    ReturnCache["Return cached<br/>translation"]
    Translate["Lookup translation<br/>in language file"]
    ReturnTrans["Return translation<br/>Cache result"]
    ReturnDefault["Return English<br/>translation"]
    ReturnOriginal["Return original<br/>string"]
    
    Call --> CheckCache
    CheckCache -->|Yes| ReturnCache
    CheckCache -->|No| CheckLang
    
    CheckLang -->|Yes| Translate
    CheckLang -->|No| CheckDefault
    
    Translate --> ReturnTrans
    
    CheckDefault -->|Yes| ReturnDefault
    CheckDefault -->|No| ReturnOriginal
```

---

## Translation File Structure

The translation files are located in `tools/i18n/` directory. The system uses `scan_language_list()` to enumerate available languages.

### Common Translation Keys

Based on the usage patterns in the codebase, translations are organized by functional areas:

| Category | Example Keys |
|----------|--------------|
| **Legal/License** | "本软件以MIT协议开源...", "如不认可该条款..." |
| **UI Labels** | "模型", "输入待处理音频文件夹路径", "转换", "输出信息" |
| **File Operations** | "路径不能为空", "路径错误", "以下文件或文件夹不存在" |
| **Audio Processing** | "音频加载失败", "人声伴奏分离批量处理", "导出文件格式" |
| **Dataset Preparation** | "缺少音素数据集", "缺少Hubert数据集", "缺少音频数据集", "缺少语义数据集" |
| **Instructions** | Long-form documentation text with HTML formatting |

**Sources:** [tools/uvr5/webui.py:130-217](), [tools/my_utils.py:35-137]()

---

## Integration with WebUI Components

### UVR5 Vocal Separation Interface

The UVR5 WebUI demonstrates comprehensive i18n integration:

```mermaid
graph TB
    subgraph "UVR5 WebUI Components"
        Title["gr.Markdown<br/>Title and License<br/>i18n('本软件以MIT协议开源...')"]
        
        Instructions["gr.Markdown<br/>Processing Instructions<br/>html_left() + multiple i18n() calls"]
        
        Inputs["Input Components<br/>model_choose: i18n('模型')<br/>dir_wav_input: i18n('输入待处理...')<br/>wav_inputs: i18n('也可批量输入...')"]
        
        Params["Parameters<br/>agg: i18n('人声提取激进程度')<br/>opt_vocal_root: i18n('指定输出主人声...')<br/>format0: i18n('导出文件格式')"]
        
        Button["Action Button<br/>but2: i18n('转换')"]
        
        Output["Output Display<br/>vc_output4: i18n('输出信息')"]
    end
    
    subgraph "Translation Flow"
        I18nInstance["i18n = I18nAuto()"]
        I18nInstance --> Title
        I18nInstance --> Instructions
        I18nInstance --> Inputs
        I18nInstance --> Params
        I18nInstance --> Button
        I18nInstance --> Output
    end
```

**Sources:** [tools/uvr5/webui.py:10](), [tools/uvr5/webui.py:128-217]()

### Annotation WebUI Interface

The annotation WebUI shows language selection from command line:

```python
language = sys.argv[-1] if sys.argv[-1] in scan_language_list() else "Auto"
i18n = I18nAuto(language=language)
```

This allows users to explicitly specify their language preference when launching the annotation interface.

**Sources:** [tools/subfix_webui.py:4-5]()

---

## Best Practices for Adding Translations

### 1. Wrap All User-Facing Text

Every string displayed to users should be wrapped in an `i18n()` call:

```python
# Good
label = i18n("Model")

# Bad
label = "Model"
```

### 2. Preserve Formatting in Keys

Keep HTML and formatting outside of translation keys when possible:

```python
# Good
i18n("First line") + "<br>" + i18n("Second line")

# Less ideal (harder to translate)
i18n("First line<br>Second line")
```

**Sources:** [tools/uvr5/webui.py:130-133]()

### 3. Concatenate Dynamic Content

Separate dynamic content from translatable strings:

```python
# Good
gr.Warning(file_path + i18n("路径错误"))

# Bad (entire string would need translation for each path)
gr.Warning(i18n(f"{file_path} path error"))
```

**Sources:** [tools/my_utils.py:112]()

### 4. Use Consistent Keys

Reuse the same translation key for identical concepts across different UI components to maintain consistency and reduce translation workload.

---

## Supported Languages

The system supports multiple languages through the `scan_language_list()` function, which enumerates available translation files in `tools/i18n/`. The special value "Auto" enables automatic language detection based on system locale.

Common supported languages likely include:
- Chinese (Simplified and Traditional)
- English
- Japanese
- Korean
- And others based on available translation files

**Sources:** [tools/subfix_webui.py:2-5]()

---

## Summary Table

| Component | File Path | Initialization Pattern | Primary Use Case |
|-----------|-----------|----------------------|------------------|
| **UVR5 WebUI** | [tools/uvr5/webui.py:7-10]() | `I18nAuto()` | Vocal separation UI labels and instructions |
| **Annotation WebUI** | [tools/subfix_webui.py:2-5]() | `I18nAuto(language=sys.argv[-1])` | Dataset annotation interface with CLI language selection |
| **Utilities** | [tools/my_utils.py:11-13]() | `I18nAuto(language=os.environ.get("language"))` | Error messages and warnings in shared utilities |
| **Main WebUI** | Implied (not shown) | Similar patterns | Primary training/inference interface |

---

**Sources:** [tools/uvr5/webui.py:1-225](), [tools/subfix_webui.py:1-426](), [tools/my_utils.py:1-232]()
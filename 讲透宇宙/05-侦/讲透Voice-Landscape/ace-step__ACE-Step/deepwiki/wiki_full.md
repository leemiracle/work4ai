# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/__init__.py](acestep/__init__.py)
- [acestep/models/__init__.py](acestep/models/__init__.py)
- [assets/ACE-Step_framework.png](assets/ACE-Step_framework.png)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/application_map.png](assets/application_map.png)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [assets/rap_machine_demo.gif](assets/rap_machine_demo.gif)
- [assets/train_demo.gif](assets/train_demo.gif)
- [setup.py](setup.py)

</details>



ACE-Step is an open-source foundation model for music generation that combines diffusion-based synthesis with a Deep Compression AutoEncoder (DCAE) and a lightweight linear transformer. The system achieves state-of-the-art performance in generating up to 4 minutes of music with high fidelity, supporting multilingual lyrics, fine-grained control mechanisms, and multiple generation tasks.

This document provides a high-level overview of the ACE-Step architecture, its core components, and how they work together. For detailed information about specific subsystems:
- Installation and setup instructions: see [Installation and Setup](#1.1)
- Detailed feature descriptions: see [Key Features and Capabilities](#1.2)
- Pipeline architecture and generation tasks: see [ACEStepPipeline](#2)
- Model internals: see [Model Components](#3)
- Training and fine-tuning: see [Training System](#5)

Sources: [README.md:1-39](), [setup.py:1-35]()

---

## What is ACE-Step?

ACE-Step addresses key limitations in existing music generation approaches by bridging the trade-offs between generation speed, musical coherence, and controllability. The system integrates:

- **Diffusion-based generation** using flow-matching for fast synthesis (15× faster than LLM-based baselines) [README.md:27-29]()
- **Sana's Deep Compression AutoEncoder (DCAE)** for efficient audio-to-latent conversion [README.md:29-30]()
- **Lightweight linear transformer** (28 layers) with RoPE position encoding [README.md:29-30]()
- **MERT and mHuBERT alignment** (REPA) for semantic coherence during training [README.md:29-30]()

The model synthesizes 4 minutes of music in ~20 seconds on an A100 GPU while maintaining superior musical coherence, lyric alignment, and acoustic detail preservation compared to existing approaches [README.md:29-30]().

**Key Capabilities:**
- **Multilingual support**: 19 languages with strong performance in English, Chinese, Russian, Spanish, Japanese, German, French, Portuguese, Italian, Korean [README.md:91-94]()
- **Multiple generation tasks**: text2music, retake (variations), repaint (segment regeneration), edit (lyric/style modification), extend (duration extension), audio2audio (reference-guided) [README.md:108-127]()
- **Advanced control**: Voice cloning, lyric editing, remixing, track generation (e.g., lyric2vocal, singing2accompaniment) [README.md:29-31]()
- **LoRA fine-tuning**: Enables domain-specific applications like the Chinese Rap model without full model retraining [README.md:42-44]()

Sources: [README.md:24-32](), [README.md:75-158]()

---

## System Architecture

```mermaid
graph TB
    subgraph UI["User Interfaces"]
        CLI["CLI Command<br/>acestep.gui:main"]
        GRADIO["Gradio Web UI<br/>acestep/gui.py"]
        COLAB["Colab Notebook<br/>inference.ipynb"]
    end
    
    subgraph CORE["ACEStepPipeline<br/>acestep/pipeline.py"]
        PIPELINE["ACEStepPipeline<br/>Main Orchestrator"]
        
        subgraph MODELS["Model Components"]
            TRANSFORMER["ACEStepTransformer2DModel<br/>acestep/models/transformer.py"]
            DCAE["MusicDCAE<br/>acestep/models/dcae.py"]
            TEXTENC["UMT5EncoderModel<br/>acestep/models/text_encoder.py"]
        end
        
        subgraph PROC["Processing Modules"]
            SCHEDULER["FlowMatchEulerDiscreteScheduler<br/>FlowMatchHeunDiscreteScheduler<br/>PingPongFlowScheduler"]
            GUIDANCE["APGGuidance<br/>CFGGuidance<br/>DoubleConditionGuidance"]
            LYRIC["VoiceBpeTokenizer<br/>acestep/models/lyrics_utils/"]
        end
    end
    
    subgraph TRAIN["Training System<br/>acestep/train/"]
        TRAINER["trainer.py<br/>PyTorch Lightning"]
        LORA["LoRA Fine-tuning<br/>peft Integration"]
        SSL["SSL Models<br/>MERT + mHuBERT"]
    end
    
    subgraph DATA["Data Layer"]
        DATASET["Text2MusicDataset<br/>HuggingFace Format"]
        SAMPLES["Example Configs<br/>examples/input_params/"]
    end
    
    CLI --> PIPELINE
    GRADIO --> PIPELINE
    COLAB --> PIPELINE
    
    PIPELINE --> TRANSFORMER
    PIPELINE --> DCAE
    PIPELINE --> TEXTENC
    PIPELINE --> SCHEDULER
    PIPELINE --> GUIDANCE
    PIPELINE --> LYRIC
    
    TRAINER --> TRANSFORMER
    TRAINER --> LORA
    TRAINER --> SSL
    TRAINER --> DATASET
    
    SAMPLES --> PIPELINE
    SAMPLES --> GRADIO
    
    LORA -.->|Fine-tuned Models| PIPELINE
    DATASET -.->|Training Data| TRAINER
```

**Architecture Overview:**

The system is organized around the `ACEStepPipeline` class, which serves as the central orchestrator for music generation. The pipeline integrates three core neural network models, multiple processing modules, and provides consistent access through user-facing interfaces.

**Core Models:**
- `ACEStepTransformer2DModel`: 3.5B parameter diffusion transformer for noise prediction in latent space.
- `MusicDCAE`: Bidirectional autoencoder for audio ↔ latent representation conversion.
- `UMT5EncoderModel`: Text encoder for processing prompt descriptions.

**Processing Modules:**
- **Schedulers**: Includes `PingPongFlowScheduler` for improved consistency [README.md:40-41]().
- **Guidance**: Techniques like APG and CFG for conditioning control.
- **Lyric Processing**: `VoiceBpeTokenizer` with multilingual support and `vocab.json` mapping [setup.py:25]().

**Training System:**
- Supports LoRA adaptation for sub-tasks (e.g., pure vocal generation via `Lyric2Vocal`) [README.md:130-133]().
- Integration with `peft` for efficient training [setup.py:29]().

Sources: [README.md:25-31](), [setup.py:18-34]()

---

## Core Components Mapping

```mermaid
graph TB
    subgraph PIPE["acestep.pipeline.ACEStepPipeline"]
        INIT["__init__()<br/>Load models from checkpoints"]
        T2M["text2music()<br/>Generate from text+lyrics"]
        RETAKE["retake()<br/>Generate variations"]
        REPAINT["repaint()<br/>Regenerate segments"]
        EDIT["edit()<br/>Modify lyrics/style"]
        EXTEND["extend()<br/>Extend duration"]
        A2A["audio2audio()<br/>Reference-guided"]
        ENCODE["encode_audio()<br/>Audio → Latents"]
        DECODE["decode_latents()<br/>Latents → Audio"]
    end
    
    subgraph TRANS["acestep.models.transformer.ACEStepTransformer2DModel"]
        FORWARD["forward()<br/>Noise prediction"]
        LAYERS["28 × TransformerBlock"]
        ROPE["Qwen2RotaryEmbedding"]
        ATTN["Attention + Cross-Attention"]
        SSL_HEADS["MERT/mHuBERT Projection Heads"]
    end
    
    subgraph DCAE_MODEL["acestep.models.dcae.MusicDCAE"]
        ENC["encode()<br/>Audio → 8-channel latents"]
        DEC["decode()<br/>Latents → Mel spectrogram"]
        VOCODER["vocoder.generator<br/>Mel → Waveform 48kHz"]
        OVERLAP["overlapped_decode()<br/>Long audio handling"]
    end
    
    subgraph TEXT["acestep.models.text_encoder.UMT5EncoderModel"]
        TEXT_FORWARD["forward()<br/>Text → 768-dim embeddings"]
        TOKENIZER["T5Tokenizer"]
    end
    
    subgraph LYRIC["acestep.models.lyrics_utils"]
        VOICE_TOK["VoiceBpeTokenizer"]
        LANG_DETECT["language_detection.py"]
        CONFORMER["ConformerEncoder<br/>Lyric embedding"]
    end
    
    INIT --> TRANS
    INIT --> DCAE_MODEL
    INIT --> TEXT
    INIT --> LYRIC
    
    T2M --> TEXT_FORWARD
    T2M --> VOICE_TOK
    T2M --> FORWARD
    T2M --> DEC
    
    ENCODE --> ENC
    DECODE --> DEC
    DECODE --> VOCODER
    
    FORWARD --> ATTN
    FORWARD --> ROPE
    FORWARD --> SSL_HEADS
```

**Component Responsibilities:**

| Component | Responsibility |
|-----------|----------------|
| `ACEStepPipeline` | Orchestrates generation tasks and manages model interactions. |
| `ACEStepTransformer2DModel` | 28-layer transformer for noise prediction in latent space. |
| `MusicDCAE` | Audio ↔ latent conversion; supports `overlapped_decode` for memory efficiency [README.md:56](). |
| `UMT5EncoderModel` | Text prompt encoding to semantic embeddings. |
| `VoiceBpeTokenizer` | Multilingual lyric tokenization with `vocab.json` support [setup.py:25](). |
| `PingPongFlowScheduler` | SDE-based scheduler for improved music quality [README.md:40](). |

Sources: [setup.py:1-35](), [README.md:25-61]()

---

## End-to-End Inference Flow

```mermaid
flowchart LR
    subgraph INPUT["User Input"]
        PROMPT["Text Prompt<br/>tags, style, BPM"]
        LYRICS["Lyrics<br/>structured text"]
        CONFIG["GenerationConfig<br/>steps=60<br/>guidance_scale=3.5<br/>seeds"]
        REF["Optional Reference Audio"]
    end
    
    subgraph ENCODE["Encoding Phase"]
        TEXT_ENC["UMT5EncoderModel.forward()<br/>Prompt → embeddings"]
        LYRIC_TOK["VoiceBpeTokenizer<br/>Language detection<br/>BPE tokenization"]
        LYRIC_ENC["ConformerEncoder<br/>Lyric → embeddings"]
        AUDIO_ENC["MusicDCAE.encode()<br/>Reference → latents"]
    end
    
    subgraph GEN["Generation Phase"]
        NOISE["Random Gaussian Noise<br/>or Noisy Latents"]
        
        subgraph LOOP["Diffusion Loop"]
            TRANS_FWD["ACEStepTransformer2DModel.forward()<br/>Predict noise ε_θ"]
            GUIDE["Apply Guidance<br/>APG/CFG"]
            SCHED["Scheduler.step()<br/>Update latents x_t"]
        end
    end
    
    subgraph DECODE["Decoding Phase"]
        DCAE_DEC["MusicDCAE.decode()<br/>Latents → Mel Spec"]
        VOC["vocoder.generator<br/>Mel → Waveform"]
        AUDIO_OUT["Generated Audio<br/>48kHz Stereo WAV"]
    end
    
    PROMPT --> TEXT_ENC
    LYRICS --> LYRIC_TOK
    LYRICS --> LYRIC_ENC
    CONFIG --> LOOP
    REF --> AUDIO_ENC
    
    TEXT_ENC --> LOOP
    LYRIC_ENC --> LOOP
    AUDIO_ENC --> NOISE
    
    NOISE --> LOOP
    LOOP --> TRANS_FWD
    TRANS_FWD --> GUIDE
    GUIDE --> SCHED
    SCHED --> LOOP
    
    LOOP --> DCAE_DEC
    DCAE_DEC --> VOC
    VOC --> AUDIO_OUT
```

**Task Mode Variations:**

- **Variations (Retake)**: Uses inference-time optimization and trigFlow's noise formula to add Gaussian noise to the initial noise [README.md:112-114]().
- **Repainting**: Applies mask constraints during the ODE process to modify specific audio segments [README.md:118-120]().
- **Lyric Editing**: Leverages flow-edit technology for localized lyric modifications while preserving melody and vocals [README.md:124-126]().
- **Audio2Audio**: Reference-guided generation using SDE samplers like `pingpong` for consistency [README.md:40-41]().

Sources: [README.md:108-128]()

---

## User Interfaces

ACE-Step provides multiple entry points for music generation:

1. **CLI (`acestep` command)**:
   - Defined via `entry_points` in `setup.py` [setup.py:18-22]().
   - Command: `acestep=acestep.gui:main`.
   - Supports optimization flags like `--cpu_offload true` to reduce VRAM usage to 8GB [README.md:52-57]().

2. **Gradio Web UI**:
   - Supports all generation modes including `Audio2Audio` [README.md:65]().
   - Integrated with ComfyUI via specialized nodes [README.md:71-72]().

3. **Colab Notebook**:
   - `inference.ipynb` provides a zero-setup environment for experimentation.

Sources: [README.md:52-72](), [setup.py:18-22]()

---

## Deployment and Optimization

**Memory Optimization:**
The system can be optimized for consumer devices (8GB VRAM) using the following recommended launch options [README.md:52-57]():
- `--torch_compile true`: Compiles models for faster execution.
- `--cpu_offload true`: Offloads model weights to CPU memory.
- `--overlapped_decode true`: Processes long audio in overlapping segments.

**Hardware Benchmarks (Real-Time Factor):**
| GPU | RTF (27 steps) | RTF (60 steps) |
|-----|----------------|----------------|
| RTX 4090 | 34.48× | 15.63× |
| A100 | 27.27× | 12.27× |
| RTX 3090 | 12.76× | 6.48× |

Sources: [README.md:52-57](), [README.md:171-184]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [assets/rap_machine_demo.gif](assets/rap_machine_demo.gif)
- [assets/train_demo.gif](assets/train_demo.gif)
- [docker-compose.yaml](docker-compose.yaml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page guides users through installing ACE-Step and preparing the runtime environment. It covers system requirements, three installation methods (pip package, Docker container, source installation), dependency management, and model checkpoint acquisition from Hugging Face Hub.

---

## System Requirements

ACE-Step requires specific hardware and software configurations to run effectively:

| Component | Requirement | Notes |
|-----------|------------|-------|
| **Python** | 3.10 | Exact version required |
| **CUDA** | 12.6+ | For GPU acceleration |
| **GPU Memory** | ≥24GB VRAM | Minimum for 3.5B model inference |
| **Operating System** | Linux / macOS / Windows | Docker recommended for Windows |
| **Storage** | ≥20GB free | For model checkpoints and outputs |

**GPU Compatibility:**
- NVIDIA GPUs with Compute Capability ≥7.0 (Volta architecture or newer)
- Tested on: RTX 4090, RTX 3090, A100, V100
- Apple Silicon (M1/M2/M3) supported via MPS backend

**Sources:** [Dockerfile:1-10](), [requirements.txt:11-13]()

---

## Installation Methods

ACE-Step supports three installation approaches, each suited for different use cases:

```mermaid
graph TB
    USER["User Environment"]
    
    subgraph "Method 1: pip Package"
        PIP["pip install ace_step"]
        PYPI["PyPI Package"]
        VENV["Virtual Environment<br/>Python 3.10"]
    end
    
    subgraph "Method 2: Docker"
        DOCKERFILE["Dockerfile"]
        IMAGE["nvidia/cuda:12.6.0<br/>Container Image"]
        COMPOSE["docker-compose.yaml"]
    end
    
    subgraph "Method 3: Source"
        CLONE["git clone"]
        SETUP["setup.py"]
        REQS["requirements.txt"]
    end
    
    subgraph "Post-Install"
        CKPT["Download Checkpoints<br/>Hugging Face Hub"]
        VERIFY["Verification<br/>acestep --help"]
    end
    
    USER --> PIP
    USER --> DOCKERFILE
    USER --> CLONE
    
    PIP --> PYPI
    PYPI --> VENV
    
    DOCKERFILE --> IMAGE
    IMAGE --> COMPOSE
    
    CLONE --> REQS
    REQS --> SETUP
    
    VENV --> CKPT
    COMPOSE --> CKPT
    SETUP --> CKPT
    
    CKPT --> VERIFY
```

**Installation Method Selection Diagram**

**Sources:** [setup.py:3-34](), [Dockerfile:1-64](), [docker-compose.yaml:1-34]()

---

### Method 1: pip Package Installation

The simplest installation method using the published Python package.

#### Step 1: Create Virtual Environment

```bash
# Create Python 3.10 virtual environment
python3.10 -m venv ace_step_env

# Activate environment
source ace_step_env/bin/activate  # Linux/macOS
# or
ace_step_env\Scripts\activate     # Windows
```

#### Step 2: Install Package

```bash
# Install ACE-Step package
pip install ace_step

# For training capabilities, install with extras
pip install ace_step[train]
```

The `setup.py` defines two installation profiles:
- **Base installation**: Core inference dependencies from [requirements.txt:1-24]()
- **Training extras**: Additional packages `peft`, `tensorboard`, `tensorboardX` from [setup.py:28-32]()

#### Step 3: Verify Installation

```bash
# Check CLI is available
acestep --help

# Verify Python package import
python -c "from acestep.pipelines import ACEStepPipeline; print('Success')"
```

**Sources:** [setup.py:3-34](), [requirements.txt:1-26]()

---

### Method 2: Docker Container Installation

Recommended for production deployments and Windows users. Provides isolated environment with GPU runtime.

#### Prerequisites

```bash
# Install Docker with NVIDIA Container Toolkit
# https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

# Verify nvidia-docker runtime
docker run --rm --gpus all nvidia/cuda:12.6.0-base-ubuntu22.04 nvidia-smi
```

#### Step 1: Docker Compose Deployment

```bash
# Create directory structure
mkdir -p checkpoints outputs logs

# Create docker-compose.yaml
# Use provided configuration from repository
wget https://raw.githubusercontent.com/ace-step/ACE-Step/main/docker-compose.yaml

# Start container
docker compose up -d
```

#### Step 2: Container Architecture

The Dockerfile implements a multi-stage build:

```mermaid
graph LR
    subgraph "Base Image"
        CUDA["nvidia/cuda:12.6.0-runtime-ubuntu22.04"]
    end
    
    subgraph "System Setup"
        PYTHON["Python 3.10 Installation"]
        DEPS["System Dependencies<br/>git, curl, build-essential"]
        VENV_DOCKER["Virtual Environment<br/>/opt/venv"]
    end
    
    subgraph "Application Layer"
        CLONE_DOCKER["Clone Repository<br/>github.com/ace-step/ACE-Step"]
        INSTALL["pip install requirements.txt<br/>pip install ."]
        ENTRY["Entry Point: acestep/gui.py"]
    end
    
    subgraph "Runtime Configuration"
        USER["Non-root User: appuser"]
        VOLUMES["Persistent Volumes<br/>/app/checkpoints<br/>/app/outputs<br/>/app/logs"]
        HEALTH["Health Check<br/>curl localhost:7865"]
    end
    
    CUDA --> PYTHON
    PYTHON --> DEPS
    DEPS --> VENV_DOCKER
    VENV_DOCKER --> CLONE_DOCKER
    CLONE_DOCKER --> INSTALL
    INSTALL --> USER
    USER --> VOLUMES
    VOLUMES --> ENTRY
    ENTRY --> HEALTH
```

**Docker Container Architecture**

The container configuration:
- Uses CUDA 12.6 runtime base image [Dockerfile:1]()
- Installs Python 3.10 with system dependencies [Dockerfile:11-22]()
- Creates `/opt/venv` virtual environment [Dockerfile:25-26]()
- Clones repository and installs packages [Dockerfile:35-41]()
- Runs as non-root user `appuser` (UID 1001) [Dockerfile:29]()
- Exposes port 7865 for Gradio interface [Dockerfile:54]()
- Implements health check endpoint [Dockerfile:59-60]()

#### Step 3: Volume Mapping

The `docker-compose.yaml` configuration mounts three persistent volumes:

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `./checkpoints` | `/app/checkpoints` | Model weight storage |
| `./outputs` | `/app/outputs` | Generated audio files |
| `./logs` | `/app/logs` | Application logs |

**Sources:** [Dockerfile:1-64](), [docker-compose.yaml:1-34]()

---

### Method 3: Source Installation

For development and customization, install directly from source repository.

#### Step 1: Clone Repository

```bash
# Clone from GitHub
git clone https://github.com/ace-step/ACE-Step.git
cd ACE-Step

# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate
```

#### Step 2: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install PyTorch with CUDA 12.6 support
pip install torch torchaudio torchvision --extra-index-url https://download.pytorch.org/whl/cu126

# Install remaining requirements
pip install -r requirements.txt

# Install package in editable mode
pip install -e .
```

The `requirements.txt` specifies pinned versions for critical dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `datasets` | 3.4.1 | Training data loading |
| `diffusers` | ≥0.33.0 | Diffusion infrastructure |
| `transformers` | 4.50.0 | UMT5 text encoder |
| `pytorch_lightning` | 2.5.1 | Training framework |
| `librosa` | 0.11.0 | Audio processing |
| `gradio` | latest | Web interface |

**Sources:** [requirements.txt:1-26](), [setup.py:10]()

#### Step 3: Install Language Models

For multilingual lyric tokenization, install spaCy language models:

```bash
# Download spaCy models for supported languages
python -m spacy download en_core_web_sm  # English
python -m spacy download zh_core_web_sm  # Chinese
python -m spacy download ja_core_web_sm  # Japanese
python -m spacy download ko_core_web_sm  # Korean
```

**Sources:** [requirements.txt:19]()

---

## Dependency Management

ACE-Step's dependency tree consists of multiple categories:

```mermaid
graph TB
    subgraph "Core ML Frameworks"
        TORCH["torch"]
        DIFF["diffusers >= 0.33.0"]
        TRANS["transformers == 4.50.0"]
    end
    
    subgraph "Audio Processing"
        LIBROSA["librosa == 0.11.0"]
        SF["soundfile == 0.13.1"]
    end
    
    subgraph "Training Infrastructure"
        PTL["pytorch_lightning == 2.5.1"]
        PEFT["peft"]
        ACCEL["accelerate == 1.6.0"]
    end
    
    subgraph "Multilingual Support"
        LANGID["py3langid == 0.3.0"]
        SPACY["spacy == 3.8.4"]
        PINYIN["pypinyin == 0.53.0"]
        HANGUL["hangul-romanize == 0.1.0"]
        CUTLET["cutlet + fugashi"]
    end
    
    subgraph "UI and Utilities"
        GRADIO["gradio"]
        CLICK["click"]
        LOGURU["loguru == 0.7.3"]
    end
    
    subgraph "Data Handling"
        DATASETS["datasets == 3.4.1"]
        NUMPY["numpy"]
        TQDM["tqdm"]
    end
```

**Dependency Category Structure**

**Critical Version Constraints:**

- `transformers==4.50.0` - Required for UMT5 model compatibility [requirements.txt:15]()
- `diffusers>=0.33.0` - Minimum version for flow-matching schedulers [requirements.txt:2]()
- `librosa==0.11.0` - Audio preprocessing compatibility [requirements.txt:4]()
- `pytorch_lightning==2.5.1` - Training loop stability [requirements.txt:9]()

**Sources:** [requirements.txt:1-26]()

---

## Model Checkpoint Download

ACE-Step requires downloading pre-trained model weights from Hugging Face Hub. The base model is **3.5B parameters** and occupies approximately **14GB** of disk space.

### Automatic Download

When first running ACE-Step, checkpoints are automatically downloaded to the cache directory:

```bash
# Run CLI - triggers automatic download via entry point acestep.gui:main
acestep
```

### Manual Download

For air-gapped environments or custom checkpoint locations:

```bash
# Install huggingface-cli
pip install huggingface_hub

# Download model checkpoints
huggingface-cli download ACE-Step/ACE-Step-v1-3.5B \
    --local-dir ./checkpoints/ACE-Step-v1-3.5B

# Set custom checkpoint path
acestep --checkpoint-dir ./checkpoints/ACE-Step-v1-3.5B
```

**Sources:** [setup.py:18-22](), [Dockerfile:39-41]()

---

## Environment Variables

ACE-Step respects several environment variables for configuration:

| Variable | Default | Purpose |
|----------|---------|---------|
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Use fast download protocol |
| `ACE_OUTPUT_DIR` | `/app/outputs` | Generated audio save location |
| `PYTHONDONTWRITEBYTECODE` | `1` | Prevent .pyc file generation |
| `PYTHONUNBUFFERED` | `1` | Ensure real-time logging |

**Sources:** [Dockerfile:4-8](), [docker-compose.yaml:16-17]()

---

## Verification and Testing

After installation, verify the setup with these checks:

### 1. CLI Accessibility

The `setup.py` registers the `acestep` console script mapping to `acestep.gui:main`.

```bash
# Check CLI is in PATH
acestep --help
```

### 2. Python Import Test

Verify core components can be imported:

```bash
python3 -c "from acestep.gui import main; print('✓ GUI entry point accessible')"
```

### 3. GPU Detection

```bash
python3 -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}')"
```

**Sources:** [setup.py:18-22](), [Dockerfile:63]()

---

## Troubleshooting Common Issues

### Issue: Missing Language Models

**Symptom:** `OSError: [E050] Can't find model 'zh_core_web_sm'`

**Solution:**
```bash
python -m spacy download zh_core_web_sm
```

### Issue: Port Already in Use

**Symptom:** `OSError: [Errno 98] Address already in use`

**Solution:**
The default port is 7865. Change it using CLI flags:
```bash
acestep --port 7866
```

**Sources:** [Dockerfile:6-54](), [docker-compose.yaml:10-11]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Ace_Step_4x_a2a.json](assets/Ace_Step_4x_a2a.json)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/audio2audio_ComfyUI.png](assets/audio2audio_ComfyUI.png)
- [assets/audio2audio_demo.gif](assets/audio2audio_demo.gif)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)

</details>



This page documents the core features and capabilities of ACE-Step, including its six generation tasks, multilingual support system, controllability mechanisms, and specialized applications. For installation and basic usage, see [1.1 Installation and Setup]().

## Feature Architecture Overview

ACE-Step provides six distinct generation tasks implemented through the `ACEStepPipeline` class, each utilizing different combinations of the core model components.

**System Architecture: Feature-to-Component Mapping**

```mermaid
graph TB
    subgraph "Generation Tasks"
        Text2Music["text2music"]
        Retake["retake"]
        Repaint["repaint"]
        Edit["edit"]
        Extend["extend"]
        Audio2Audio["audio2audio"]
    end

    subgraph "ACEStepPipeline Components"
        Transformer["ace_step_transformer<br/>ACEStepTransformer2DModel"]
        DCAE["music_dcae<br/>MusicDCAE"]
        TextEncoder["text_encoder_model<br/>UMT5EncoderModel"]
        LyricTokenizer["lyric_tokenizer<br/>VoiceBpeTokenizer"]
        Scheduler["scheduler<br/>FlowMatchEulerDiscreteScheduler"]
    end

    subgraph "Guidance Systems"
        APG["apg_forward()"]
        CFG["cfg_forward()"]
        DoubleCondition["cfg_double_condition_forward()"]
    end

    Text2Music --> Transformer
    Retake --> Transformer
    Repaint --> Transformer
    Edit --> Transformer
    Extend --> Transformer
    Audio2Audio --> Transformer

    Transformer --> DCAE
    TextEncoder --> Transformer
    LyricTokenizer --> Transformer
    Scheduler --> Transformer
    
    Transformer --> APG
    Transformer --> CFG
    Transformer --> DoubleCondition
```

Sources: [acestep/pipeline_ace_step.py:94-1600](), [acestep/apg_guidance.py:1-150]()

## Generation Task Modes

ACE-Step supports six distinct generation tasks, each implemented as a specific code path in `ACEStepPipeline`. These tasks handle different use cases from pure generation to audio manipulation.

### Task Mode Comparison

| Task Mode | Purpose | Key Method | Input Requirements |
|-----------|---------|------------|-------------------|
| `text2music` | Pure generative mode from text | `text2music_diffusion_process()` | Text prompt, lyrics (optional), duration |
| `retake` | Generate variations of existing audio | `text2music_diffusion_process()` with `add_retake_noise=True` | Source audio, variance parameter |
| `repaint` | Selective regeneration of audio segments | `text2music_diffusion_process()` with time masks | Source audio, start/end times |
| `edit` | Semantic editing (lyrics/style changes) | `flowedit_diffusion_process()` | Source audio, target conditions |
| `extend` | Temporal extension of audio | `text2music_diffusion_process()` with padding | Source audio, extension lengths |
| `audio2audio` | Reference-guided generation | `text2music_diffusion_process()` with `ref_latents` | Reference audio, strength parameter |

**Generation Task Data Flow**

```mermaid
flowchart LR
    subgraph "text2music"
        T2M_Input["text + lyrics + duration"]
        T2M_Noise["randn_tensor()"]
        T2M_Diff["text2music_diffusion_process()"]
        T2M_Output["generated audio"]
        T2M_Input --> T2M_Noise
        T2M_Noise --> T2M_Diff
        T2M_Diff --> T2M_Output
    end

    subgraph "retake"
        RT_Input["src_latents"]
        RT_Mix["retake_variance mix"]
        RT_Diff["text2music_diffusion_process()"]
        RT_Output["variation audio"]
        RT_Input --> RT_Mix
        RT_Mix --> RT_Diff
        RT_Diff --> RT_Output
    end

    subgraph "edit"
        ED_Input["src_latents + target_conditions"]
        ED_Flow["flowedit_diffusion_process()"]
        ED_Output["edited audio"]
        ED_Input --> ED_Flow
        ED_Flow --> ED_Output
    end

    subgraph "repaint"
        RP_Input["src_latents + mask"]
        RP_Diff["text2music_diffusion_process()"]
        RP_Output["repainted audio"]
        RP_Input --> RP_Diff
        RP_Diff --> RP_Output
    end
```

Sources: [acestep/pipeline_ace_step.py:811-1050](), [acestep/pipeline_ace_step.py:566-767]()

### Text2Music: Pure Generation

The `text2music` mode generates audio from scratch using random noise initialization. The process is implemented in `text2music_diffusion_process()` [acestep/pipeline_ace_step.py:811-1050]().

### Retake: Variation Generation

The `retake` mode creates variations by mixing two noise sources. The implementation uses trigonometric mixing controlled by `retake_variance` [acestep/pipeline_ace_step.py:938-965]().

**Mixing Formula:**
```python
target_latents = (
    torch.cos(retake_variance) * target_latents
    + torch.sin(retake_variance) * retake_latents
)
```
[README.md:113-115]()

### Repaint: Selective Regeneration

The `repaint` mode regenerates specific temporal segments while preserving the rest. It uses masking during the diffusion process [acestep/pipeline_ace_step.py:966-1010]().

### Edit: Semantic Modification

The `edit` mode uses the FlowEdit algorithm to modify lyrics or style while preserving musical structure. Implemented in `flowedit_diffusion_process()` [acestep/pipeline_ace_step.py:566-767](). This allows localized lyric modifications [README.md:123-127]().

### Audio2Audio: Reference-Guided Generation

The `audio2audio` mode uses reference audio to guide generation with controllable strength [acestep/pipeline_ace_step.py:843-895](). This is supported in the Gradio demo and ComfyUI [README.md:65-69]().

## Multilingual Support

ACE-Step supports 19 languages through automatic language detection and language-specific tokenization. The system is defined in the `SUPPORT_LANGUAGES` dictionary [acestep/pipeline_ace_step.py:60-78]().

### Supported Languages

ACE-Step maps each language to a specific token ID used by the `VoiceBpeTokenizer`:

| Language | ISO Code | Token ID | Performance Tier |
|----------|----------|----------|------------------|
| English | `en` | 259 | High |
| Chinese | `zh` | 5023 | High |
| Russian | `ru` | 267 | High |
| Spanish | `es` | 284 | High |
| Japanese | `ja` | 5412 | High |
| German | `de` | 260 | High |
| French | `fr` | 262 | High |
| Portuguese | `pt` | 286 | High |
| Italian | `it` | 285 | High |
| Korean | `ko` | 6152 | High |

[README.md:93-95]()

**Language Processing Pipeline**

```mermaid
flowchart TD
    Input["Lyric Text"]
    LangDetect["lang_segment.getTexts()"]
    GetLang["get_lang()"]
    Tokenize["lyric_tokenizer.encode()"]
    TokenIDs["lyric_token_idx"]
    
    Input --> LangDetect
    LangDetect --> GetLang
    GetLang -->|"Language Code"| Tokenize
    Tokenize --> TokenIDs
    
    GetLang -->|"Fallback to 'en'"| Tokenize
```

Sources: [acestep/pipeline_ace_step.py:426-469](), [acestep/language_segmentation/language_filters.py:1-99]()

## Guidance Mechanisms

ACE-Step implements three guidance systems for controlling the generation process: APG (Adaptive Projected Guidance), CFG (Classifier-Free Guidance), and Double-Condition Guidance. These are implemented in [acestep/apg_guidance.py]().

### Guidance System Comparison

| Mechanism | Function | Use Case | Key Parameter |
|-----------|----------|----------|---------------|
| APG | `apg_forward()` | Momentum-based guidance with adaptive scaling | `momentum_buffer` |
| CFG | `cfg_forward()` | Standard classifier-free guidance | `cfg_strength` |
| Double-Condition | `cfg_double_condition_forward()` | Separate control for text and lyric guidance | `guidance_scale_text`, `guidance_scale_lyric` |

Sources: [acestep/apg_guidance.py:1-150](), [acestep/pipeline_ace_step.py:856-870]()

## Scheduler Options

ACE-Step supports three flow-matching schedulers that control the diffusion process trajectory.

| Scheduler | Class | Characteristics | Use Case |
|-----------|-------|-----------------|----------|
| Euler | `FlowMatchEulerDiscreteScheduler` | Fast, first-order ODE solver | General generation |
| Heun | `FlowMatchHeunDiscreteScheduler` | Second-order ODE solver | Higher quality, slower |
| PingPong | `FlowMatchPingPongScheduler` | SDE-based with noise injection | Better consistency, lyric alignment |

[README.md:40-41](), [acestep/pipeline_ace_step.py:874-888]()

## Specialized Applications via LoRA

ACE-Step serves as a foundation model for domain-specific applications through LoRA (Low-Rank Adaptation) fine-tuning [README.md:31]().

### RapMachine (Chinese Rap LoRA)

Released as `ACE-Step-v1-chinese-rap-LoRA` on Hugging Face [README.md:42-44]().
- LoRA fine-tuned on pure vocal rap data.
- Specialized in rap flow and rhythmic delivery.

### Lyric2Vocal (LoRA)

Generates vocal tracks directly from lyrics without accompaniment [README.md:130-133]().
- Based on a LoRA fine-tuned on pure vocal data.
- Applications include vocal demos and guide tracks.

### Text2Samples (LoRA)

Generates short instrumental samples and loops from text descriptions [README.md:135-138]().
- Fine-tuned on high-quality audio samples.
- Optimized for drum loops, bass lines, and sound effects.

Sources: [README.md:130-157](), [README.md:42-44]()

## Performance Characteristics

ACE-Step achieves high-throughput generation through optimized diffusion processes.

### Hardware Performance Metrics

ACE-Step synthesizes up to 4 minutes of music in just 20 seconds on an A100 GPU—15× faster than LLM-based baselines [README.md:29]().

| Device | RTF (60 steps) | Time for 1 min |
|--------|----------------|----------------|
| NVIDIA RTX 4090 | 15.63× | 3.84 s |
| NVIDIA A100 | 12.27× | 4.89 s |
| NVIDIA RTX 3090 | 6.48× | 9.26 s |

[README.md:121-132]()

### Memory Optimization

The May 2025 update reduced maximum VRAM usage to 8GB [README.md:52-57]().

**Recommended Launch Options:**
```bash
acestep --torch_compile true --cpu_offload true --overlapped_decode true
```

Sources: [README.md:52-57](), [README.md:29](), [assets/cpu_offload_performance.png]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/cpu_offload.py](acestep/cpu_offload.py)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [infer.py](infer.py)
- [inference.ipynb](inference.ipynb)

</details>



This guide provides the fastest path to generating music with ACE-Step. It covers three quick-start approaches: using the Colab notebook (zero setup required), running the command-line interface, and using the Python API programmatically. For detailed installation instructions, see [Installation and Setup](#1.1). For comprehensive documentation of generation parameters and advanced features, see [ACEStepPipeline](#2) and [Generation Tasks and Modes](#2.2).

---

## Three Paths to Your First Generation

ACE-Step offers three entry points depending on your workflow preferences. All three interfaces use the same underlying `ACEStepPipeline` but provide different levels of convenience and control.

### From Natural Language to Code Entities

The following diagram maps user-facing entry points to the internal classes and functions responsible for orchestrating the generation process.

```mermaid
graph TB
    subgraph "Natural Language Space (Entry Points)"
        COLAB["Colab Notebook<br/>'inference.ipynb'"]
        CLI["Command Line<br/>'acestep' command"]
        API["Python API<br/>'ACEStepPipeline'"]
    end
    
    subgraph "Code Entity Space (Core Logic)"
        PIPELINE["ACEStepPipeline<br/>[acestep/pipeline_ace_step.py]"]
        GRADIO["Gradio Interface<br/>[acestep/gradio_ui.py]"]
        OFFLOAD["cpu_offload<br/>[acestep/cpu_offload.py]"]
    end
    
    subgraph "Model Components"
        TRANSFORMER["ACEStepTransformer2DModel"]
        DCAE["MusicDCAE"]
        TEXT["UMT5EncoderModel"]
    end
    
    subgraph "Output Space"
        AUDIO["Generated Audio<br/>WAV file + metadata.json"]
    end
    
    COLAB --> GRADIO
    CLI --> GRADIO
    API --> PIPELINE
    GRADIO --> PIPELINE
    PIPELINE -.-> OFFLOAD
    
    PIPELINE --> TRANSFORMER
    PIPELINE --> DCAE
    PIPELINE --> TEXT
    
    TRANSFORMER --> AUDIO
    DCAE --> AUDIO
    TEXT --> AUDIO
```

**Sources:** [README.md:258-266](), [inference.ipynb:1-143](), [infer.py:1-115](), [acestep/cpu_offload.py:27-43]()

---

## Path 1: Colab Notebook (Zero Setup)

The fastest way to try ACE-Step without local installation. The notebook handles all dependencies and environment setup automatically.

### Steps

1. **Open the Colab Notebook:**
   - Navigate to [inference.ipynb](https://colab.research.google.com/github/ace-step/ACE-Step/blob/main/inference.ipynb) [inference.ipynb:27-27]().
   - Or click the "Open in Colab" badge in the repository.

2. **Run Installation Cell:**
   - The notebook installs Python 3.10 and uses `uv` for rapid dependency management [inference.ipynb:93-111]().
   - It clones the repository and downloads the 3.5B parameter model checkpoints [inference.ipynb:105-112]().

3. **Launch Gradio Interface:**
   - Run the final cell to start the UI with `bf16` support [inference.ipynb:128-133]().
   - The command `acestep --checkpoint_path ./checkpoints/ --share true` generates a public URL [inference.ipynb:133-133]().

**Sources:** [inference.ipynb:76-143](), [README.md:258-307]()

---

## Path 2: Command Line Interface

For users with a local environment. The `acestep` command is the primary entry point for launching the server and UI.

### Basic Usage

```bash
acestep --port 7865
```

### Advanced Configuration for Consumer GPUs

ACE-Step is optimized for devices with as little as 8GB VRAM [README.md:52-53](). Use the following flags to optimize performance:

```bash
acestep --torch_compile true --cpu_offload true --overlapped_decode true
```

#### CLI Argument Reference

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--checkpoint_path` | str | `""` | Directory for model weights [infer.py:37-38]() |
| `--bf16` | bool | `True` | Use bfloat16 precision [infer.py:39-39]() |
| `--torch_compile` | bool | `False` | Enable torch compilation [infer.py:41-42]() |
| `--cpu_offload` | bool | `False` | Only load active stage to GPU [infer.py:44-45]() |
| `--overlapped_decode`| bool | `False` | Use sliding windows for long audio [infer.py:47-48]() |

**Sources:** [README.md:52-61](), [infer.py:35-51]()

---

## Path 3: Python API

For developers integrating ACE-Step into their own applications, the `ACEStepPipeline` class provides a high-level interface.

### Minimal Implementation

The `ACEStepPipeline` orchestrates the flow from text encoding to audio synthesis [infer.py:54-60]().

```python
from acestep.pipeline_ace_step import ACEStepPipeline

# Initialize the pipeline
pipeline = ACEStepPipeline(
    checkpoint_dir="./checkpoints",
    dtype="bfloat16",
    cpu_offload=True # Enables dynamic VRAM management
)

# Generate audio
pipeline(
    audio_duration=30,
    prompt="Lo-fi hip hop, chill beats, rainy mood",
    lyrics="",
    infer_step=27,
    guidance_scale=3.0,
    save_path="./my_music"
)
```

### Data Flow Mapping

This diagram tracks the data transformation from input strings to the final audio buffer, citing the specific modules involved.

```mermaid
flowchart LR
    subgraph "Input Processing"
        SAMPLER["DataSampler<br/>[acestep/data_sampler.py]"]
        PROMPT["prompt / lyrics"]
    end
    
    subgraph "Inference Pipeline [acestep/pipeline_ace_step.py]"
        ENCODE["encode_prompt() / encode_lyrics()"]
        DENOISE["denoise_loop()"]
        DECODE["decode_latents()"]
    end
    
    subgraph "Hardware Optimization"
        OFFLOAD["CpuOffloader<br/>[acestep/cpu_offload.py]"]
    end
    
    SAMPLER --> PROMPT
    PROMPT --> ENCODE
    ENCODE --> DENOISE
    DENOISE --> DECODE
    DECODE --> AUDIO["WAV Output"]
    
    OFFLOAD -.-> ENCODE
    OFFLOAD -.-> DENOISE
    OFFLOAD -.-> DECODE
```

**Sources:** [infer.py:4-110](), [acestep/cpu_offload.py:6-23](), [acestep/data_sampler.py:1-65]()

---

## Key Parameters for Success

### Quality vs. Speed
- **`infer_step`**: ACE-Step can render 1 minute of audio in ~2.2s on an A100 at 27 steps [inference.ipynb:61-64](). Increase to 60 steps for superior coherence at the cost of speed [README.md:40-40]().
- **`scheduler_type`**: Use `pingpong` (SDE-based) for the best lyric alignment and style consistency [README.md:40-40]().

### Controllability
- **`cfg_type`**: Supports `apg` (Advanced Prompt Guidance), `cfg`, and `double` [infer.py:76-76]().
- **`use_erg`**: Emphasize and Relax Guidance (ERG) can be applied to tags or lyrics to refine generation focus [infer.py:82-84]().

**Sources:** [README.md:40-40](), [inference.ipynb:59-70](), [infer.py:73-88]()

---

## Performance Benchmarks

RTF (Real-Time Factor) measures generation speed (e.g., 27.27x means 1 minute of audio takes ~2.2s) [inference.ipynb:69-69]().

| Device | RTF (27 steps) | RTF (60 steps) |
| :--- | :--- | :--- |
| NVIDIA RTX 4090 | 34.48x | 15.63x |
| NVIDIA A100 | 27.27x | 12.27x |
| NVIDIA RTX 3090 | 12.76x | 6.48x |
| MacBook M2 Max | 2.27x | 1.03x |

**Sources:** [inference.ipynb:57-70]()

---

# Page: ACEStepPipeline

# ACEStepPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [colab_inference.ipynb](colab_inference.ipynb)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the `ACEStepPipeline` class, the central orchestrator for music generation in ACE-Step. The pipeline coordinates all model components, manages the diffusion process, and implements six distinct generation tasks. For user interface details, see [Gradio Web Interface](#4.1). For deep dives into individual model components, see [Model Components](#3).

## Overview

The `ACEStepPipeline` class (defined in [acestep/pipeline_ace_step.py:94-1326]()) is the primary interface for all music generation tasks in ACE-Step. It integrates three core model components:

- **ACEStepTransformer2DModel**: 28-layer transformer for noise prediction in latent space.
- **MusicDCAE**: Bidirectional audio↔latent encoder/decoder.
- **UMT5EncoderModel**: Text prompt encoder.

The pipeline supports six generation modes (text2music, retake, repaint, edit, extend, audio2audio) and can synthesize up to 4 minutes of music in approximately 20 seconds on an A100 GPU.

### High-Level Pipeline Architecture

```mermaid
flowchart TB
    subgraph Input["Input Layer"]
        TextPrompt["Text Prompt"]
        Lyrics["Lyrics"]
        RefAudio["Reference Audio (optional)"]
        Config["Generation Config"]
    end
    
    subgraph Pipeline["ACEStepPipeline"]
        direction TB
        
        subgraph Encoding["Encoding Phase"]
            GetTextEmbeddings["get_text_embeddings()"]
            TokenizeLyrics["tokenize_lyrics()"]
            EncodeAudio["music_dcae.encode()"]
        end
        
        subgraph Generation["Generation Phase"]
            DiffusionLoop["text2music_diffusion_process() / flowedit_diffusion_process()"]
            TransformerForward["ace_step_transformer.forward()"]
            ApplyGuidance["apg_forward() / cfg_forward()"]
            SchedulerStep["scheduler.step()"]
        end
        
        subgraph Decoding["Decoding Phase"]
            Latents2Audio["latents2audio()"]
            DCAEDecode["music_dcae.decode()"]
            Vocoder["music_vocoder"]
        end
    end
    
    subgraph Output["Output"]
        Audio["Generated Audio (WAV)"]
        Metadata["Generation Metadata (JSON)"]
    end
    
    TextPrompt --> GetTextEmbeddings
    Lyrics --> TokenizeLyrics
    RefAudio --> EncodeAudio
    
    GetTextEmbeddings --> DiffusionLoop
    TokenizeLyrics --> DiffusionLoop
    EncodeAudio --> DiffusionLoop
    Config --> DiffusionLoop
    
    DiffusionLoop --> TransformerForward
    TransformerForward --> ApplyGuidance
    ApplyGuidance --> SchedulerStep
    SchedulerStep --> DiffusionLoop
    
    DiffusionLoop --> Latents2Audio
    Latents2Audio --> DCAEDecode
    DCAEDecode --> Vocoder
    Vocoder --> Audio
    DiffusionLoop --> Metadata
```

Sources: [acestep/pipeline_ace_step.py:94-1326]()

## Pipeline Initialization and Configuration

### Class Structure

```mermaid
classDiagram
    class ACEStepPipeline {
        -checkpoint_dir: str
        -device: torch.device
        -dtype: torch.dtype
        -torch_compile: bool
        -cpu_offload: bool
        -quantized: bool
        -overlapped_decode: bool
        
        -ace_step_transformer: ACEStepTransformer2DModel
        -music_dcae: MusicDCAE
        -text_encoder_model: UMT5EncoderModel
        -text_tokenizer: AutoTokenizer
        -lyric_tokenizer: VoiceBpeTokenizer
        -lang_segment: LangSegment
        
        +__init__(checkpoint_dir, device_id, dtype, ...)
        +load_checkpoint(checkpoint_dir)
        +load_quantized_checkpoint(checkpoint_dir)
        +load_lora(lora_path, lora_weight)
        +get_text_embeddings(texts, text_max_length)
        +get_text_embeddings_null(texts, tau, l_min, l_max)
        +tokenize_lyrics(lyrics, debug)
        +set_seeds(batch_size, manual_seeds)
        +text2music_diffusion_process(...)
        +flowedit_diffusion_process(...)
        +latents2audio(latents, overlapped_decode)
        +__call__(audio_duration, prompt, lyrics, ...)
    }
    
    ACEStepPipeline --> ACEStepTransformer2DModel
    ACEStepPipeline --> MusicDCAE
    ACEStepPipeline --> UMT5EncoderModel
    ACEStepPipeline --> VoiceBpeTokenizer
    ACEStepPipeline --> LangSegment
```

Sources: [acestep/pipeline_ace_step.py:94-240]()

### Initialization Parameters

The pipeline is initialized with several configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `checkpoint_dir` | str | None | Path to model checkpoints (auto-downloads if None) |
| `device_id` | int | 0 | GPU device ID |
| `dtype` | str | "bfloat16" | Model precision (bfloat16/float32) |
| `torch_compile` | bool | False | Enable `torch.compile()` optimization |
| `cpu_offload` | bool | False | Offload models to CPU to save VRAM |
| `quantized` | bool | False | Use INT4 quantized weights |
| `overlapped_decode` | bool | False | Use overlapped decoding for long audio |
| `persistent_storage_path` | str | None | Custom storage path for checkpoints |

Sources: [acestep/pipeline_ace_step.py:95-107]()

### Checkpoint Loading

The pipeline supports two loading methods:

**Standard Checkpoint Loading** ([acestep/pipeline_ace_step.py:182-238]()):
```python
def load_checkpoint(self, checkpoint_dir=None, export_quantized_weights=False):
    # Downloads from REPO_ID = "ACE-Step/ACE-Step-v1-3.5B"
    # Loads: music_dcae_f8c8, music_vocoder, ace_step_transformer, umt5-base
```

**Quantized Checkpoint Loading** ([acestep/pipeline_ace_step.py:280-329]()):
```python
def load_quantized_checkpoint(self, checkpoint_dir=None):
    # Downloads from REPO_ID_QUANT = "ACE-Step/ACE-Step-v1-3.5B-q4-K-M"
    # Uses INT4 quantized weights for reduced memory usage
```

Sources: [acestep/pipeline_ace_step.py:89-91](), [acestep/pipeline_ace_step.py:157-180](), [acestep/pipeline_ace_step.py:182-329]()

### Component Initialization

The pipeline initializes four major components:

1. **ACEStepTransformer2DModel** ([acestep/pipeline_ace_step.py:189-203]()): The 3.5B parameter diffusion model.
2. **MusicDCAE** ([acestep/pipeline_ace_step.py:204-215]()): Audio encoder/decoder with vocoder.
3. **UMT5EncoderModel** ([acestep/pipeline_ace_step.py:221-233]()): Text encoder (base size).
4. **VoiceBpeTokenizer** ([acestep/pipeline_ace_step.py:216-219]()): Multilingual lyric tokenizer.

Each component can be optionally compiled with `torch.compile()` and/or offloaded to CPU based on configuration flags. For details, see [Pipeline Architecture and Components](#2.1).

Sources: [acestep/pipeline_ace_step.py:182-238]()

## Component Coordination

The pipeline orchestrates communication between model components through specific interfaces.

### Text Encoding Interface

```mermaid
flowchart LR
    TextPrompt["Text Prompt"] --> TextTokenizer["self.text_tokenizer"]
    TextTokenizer --> TokenIDs["Token IDs + Attention Mask"]
    TokenIDs --> TextEncoder["self.text_encoder_model.forward()"]
    TextEncoder --> Embeddings["Text Embeddings (bsz, seq_len, 768)"]
    
    Embeddings --> TransformerCrossAttn["ace_step_transformer<br/>Cross-Attention"]
```

**Methods**:
- `get_text_embeddings(texts, text_max_length=256)` ([acestep/pipeline_ace_step.py:330-346]()): Standard text encoding.
- `get_text_embeddings_null(texts, tau=0.01, l_min=8, l_max=10)` ([acestep/pipeline_ace_step.py:348-388]()): Temperature-adjusted encoding for ERG (Emphasize and Relax Guidance).

Sources: [acestep/pipeline_ace_step.py:330-388]()

### Lyric Tokenization Interface

```mermaid
flowchart LR
    Lyrics["Lyrics (multiline)"] --> LineSplit["Split by newline"]
    LineSplit --> LangDetection["self.lang_segment.getTexts()"]
    LangDetection --> Language["Detected Language"]
    
    Language --> TokenizerLookup["SUPPORT_LANGUAGES mapping"]
    TokenizerLookup --> LangID["Language Token ID"]
    
    Lyrics --> BPEEncode["self.lyric_tokenizer.encode()"]
    BPEEncode --> LyricTokens["Lyric Token IDs"]
    
    LangID --> LyricTokens
    LyricTokens --> TransformerInput["ace_step_transformer input"]
```

**Supported Languages** ([acestep/pipeline_ace_step.py:60-78]()): ACE-Step supports multiple languages including English (259), Chinese (5023), Japanese (5412), and more.

**Method**: `tokenize_lyrics(lyrics, debug=False)` ([acestep/pipeline_ace_step.py:438-469]()). For details, see [Text and Lyric Processing](#3.3).

Sources: [acestep/pipeline_ace_step.py:60-78](), [acestep/pipeline_ace_step.py:216-219](), [acestep/pipeline_ace_step.py:426-469]()

### Audio Encoding/Decoding Interface

**Methods**:
- Audio encoding: Handled by `MusicDCAE.encode()` (see [Music DCAE](#3.2)).
- Standard decoding: `latents2audio(latents)` ([acestep/pipeline_ace_step.py:920-940]()).
- Overlapped decoding: `latents2audio_overlapped(latents)` ([acestep/pipeline_ace_step.py:942-993]()) - for long audio to prevent artifacts.

Sources: [acestep/pipeline_ace_step.py:204-215](), [acestep/pipeline_ace_step.py:920-993]()

## Generation Tasks and Modes

The pipeline implements six distinct generation tasks through the `__call__()` method ([acestep/pipeline_ace_step.py:995-1326]()):

1. **Text2Music**: Pure generative mode starting from random noise.
2. **Retake**: Generates variations by mixing noise sources with controllable variance ([acestep/pipeline_ace_step.py:938-966]()).
3. **Repaint**: Selective regeneration of temporal segments using masking ([acestep/pipeline_ace_step.py:949-999]()).
4. **Edit**: Semantic editing using the FlowEdit algorithm ([acestep/pipeline_ace_step.py:566-767]()).
5. **Extend**: Temporal extension by padding and generating coherent continuations ([acestep/pipeline_ace_step.py:955-958]()).
6. **Audio2Audio**: Reference-guided generation with controllable strength ([acestep/pipeline_ace_step.py:769-807]()).

For details, see [Generation Tasks and Modes](#2.2).

Sources: [acestep/pipeline_ace_step.py:995-1326]()

## Guidance Mechanisms

The pipeline implements three guidance systems to control generation quality and adherence to conditioning:

- **Classifier-Free Guidance (CFG)**: Linearly combines conditional and unconditional predictions ([acestep/apg_guidance.py:75-79]()).
- **Adaptive Prediction Guidance (APG)**: Adds momentum to reduce oscillation artifacts ([acestep/apg_guidance.py:43-72]()).
- **Double-Condition Guidance**: Allows separate guidance scales for text and lyrics.
- **Emphasize and Relax Guidance (ERG)**: Uses temperature-scaled attention for selective emphasis ([acestep/pipeline_ace_step.py:348-388]()).

For details, see [Guidance Mechanisms](#2.3).

Sources: [acestep/pipeline_ace_step.py:42-48](), [acestep/pipeline_ace_step.py:519-531]()

## Diffusion Process and Schedulers

The pipeline implements flow-matching based diffusion with three scheduler types:

- **Euler**: First-order ODE solver, fast and stable ([acestep/pipeline_ace_step.py:874-883]()).
- **Heun**: Second-order ODE solver, higher quality but 2x computation ([acestep/pipeline_ace_step.py:879-883]()).
- **PingPong**: SDE-based solver, recommended for high-quality music consistency ([acestep/pipeline_ace_step.py:884-888]()).

For details, see [Diffusion Process and Schedulers](#2.4).

Sources: [acestep/pipeline_ace_step.py:22-30](), [acestep/pipeline_ace_step.py:874-888]()

## Data Flow and Execution Pipeline

The execution pipeline traces data flow from user input through encoding, generation, and decoding phases.

- **Encoding**: Text and lyrics are processed into embeddings and tokens; audio is encoded to latents via DCAE.
- **Generation**: A diffusion loop (e.g., `text2music_diffusion_process`) iteratively refines noise into music latents using the transformer and guidance.
- **Decoding**: Latents are converted back to audio waveforms using the DCAE decoder and vocoder.

For details, see [Data Flow and Execution Pipeline](#2.5).

Sources: [acestep/pipeline_ace_step.py:995-1326]()

## Optimization Features

The pipeline supports several optimization strategies:

- **torch.compile()**: Speedups through kernel fusion ([acestep/pipeline_ace_step.py:201-233]()).
- **CPU Offloading**: Offloads models to CPU when not in use to save VRAM ([acestep/pipeline_ace_step.py:193-200]()).
- **Quantization**: INT4 weight-only quantization using HQQ for 4x memory reduction ([acestep/pipeline_ace_step.py:280-329]()).
- **Overlapped Decoding**: Seamless decoding for long audio sequences ([acestep/pipeline_ace_step.py:942-993]()).

Sources: [acestep/pipeline_ace_step.py:102-105](), [acestep/pipeline_ace_step.py:280-329](), [acestep/pipeline_ace_step.py:942-993]()

---

# Page: Pipeline Architecture and Components

# Pipeline Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/cpu_offload.py](acestep/cpu_offload.py)
- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [colab_inference.ipynb](colab_inference.ipynb)
- [infer.py](infer.py)

</details>



## Purpose and Scope

This document describes the architecture of `ACEStepPipeline`, the central orchestrator class that integrates all model components for music generation. It covers the three core model components (transformer, DCAE, text encoder), supporting processing modules, and their initialization and integration patterns. 

For information about specific generation tasks and how the pipeline executes them, see **2.2 Generation Tasks and Modes**. For details on guidance mechanisms applied during generation, see **2.3 Guidance Mechanisms**. For scheduler implementations, see **2.4 Diffusion Process and Schedulers**.

---

## ACEStepPipeline Class Overview

The `ACEStepPipeline` class serves as the main entry point for all music generation operations. It is defined in [acestep/pipeline_ace_step.py:94-94]() and acts as the orchestration layer that:

- Loads and manages model checkpoints [acestep/pipeline_ace_step.py:157-180]()
- Integrates three core neural network components [acestep/pipeline_ace_step.py:189-214]()
- Processes text prompts and lyrics into embeddings [acestep/pipeline_ace_step.py:331-469]()
- Executes diffusion-based generation loops [acestep/pipeline_ace_step.py:1187-1336]()
- Decodes latent representations back to audio [acestep/pipeline_ace_step.py:1349-1375]()

**Key Responsibilities:**

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| Checkpoint Management | `load_checkpoint()`, `load_quantized_checkpoint()` | Downloads and loads model weights from Hugging Face Hub [acestep/pipeline_ace_step.py:182-328]() |
| Text Processing | `get_text_embeddings()`, `tokenize_lyrics()` | Encodes prompts and tokenizes multilingual lyrics [acestep/pipeline_ace_step.py:331-469]() |
| Audio Processing | `infer_latents()`, `latents2audio()` | Converts between audio and latent representations [acestep/pipeline_ace_step.py:1338-1375]() |
| Generation Orchestration | `__call__()` | Main entry point that routes to specific task processes [acestep/pipeline_ace_step.py:1432-1753]() |
| LoRA Adaptation | `load_lora()` | Applies LoRA adapters at runtime [acestep/pipeline_ace_step.py:1382-1430]() |

**Pipeline Component Integration**

```mermaid
graph TB
    Pipeline["ACEStepPipeline<br/>(orchestrator)"]
    
    subgraph "Core Models"
        Transformer["ACEStepTransformer2DModel<br/>ace_step_transformer"]
        DCAE["MusicDCAE<br/>music_dcae"]
        TextEnc["UMT5EncoderModel<br/>text_encoder_model"]
    end
    
    subgraph "Processing Modules"
        LyricTok["VoiceBpeTokenizer<br/>lyric_tokenizer"]
        LangSeg["LangSegment<br/>lang_segment"]
        TextTok["AutoTokenizer<br/>text_tokenizer"]
    end
    
    subgraph "Schedulers"
        Euler["FlowMatchEulerDiscreteScheduler"]
        Heun["FlowMatchHeunDiscreteScheduler"]
        PingPong["FlowMatchPingPongScheduler"]
    end
    
    Pipeline --> Transformer
    Pipeline --> DCAE
    Pipeline --> TextEnc
    Pipeline --> LyricTok
    Pipeline --> LangSeg
    Pipeline --> TextTok
    Pipeline -.->|"instantiates during generation"| Euler
    Pipeline -.->|"instantiates during generation"| Heun
    Pipeline -.->|"instantiates during generation"| PingPong
```
**Sources:** [acestep/pipeline_ace_step.py:94-237]()

---

## Core Model Components

### ACEStepTransformer2DModel

The transformer is the diffusion model that predicts noise in latent space. It operates on 2D patches (frequency × time) and incorporates multiple conditioning signals.

**Initialization:**
[acestep/pipeline_ace_step.py:189-191]()
```python
self.ace_step_transformer = ACEStepTransformer2DModel.from_pretrained(
    ace_step_checkpoint_path, torch_dtype=self.dtype
)
```

**Key Characteristics:**
- Processes text, lyric, and speaker embeddings via cross-attention.
- Supports LoRA adapters for fine-tuning via `load_lora()` [acestep/pipeline_ace_step.py:1382-1430]().
- Can be optimized using `torch.compile()` [acestep/pipeline_ace_step.py:201-202]().

**Sources:** [acestep/pipeline_ace_step.py:189-203](), [acestep/models/ace_step_transformer.py]()

---

### MusicDCAE

The Deep Compression AutoEncoder (DCAE) provides bidirectional conversion between audio waveforms and compressed latent representations.

**Initialization:**
[acestep/pipeline_ace_step.py:204-207]()
```python
self.music_dcae = MusicDCAE(
    dcae_checkpoint_path=dcae_checkpoint_path,
    vocoder_checkpoint_path=vocoder_checkpoint_path,
)
```

**Key Characteristics:**
- Encodes audio into 8-channel latents.
- Includes both encoder and decoder networks.
- Integrates a vocoder for mel-to-waveform synthesis [acestep/music_dcae/music_dcae_pipeline.py]().
- Supports `overlapped_decode` for processing long audio sequences [acestep/pipeline_ace_step.py:140]().

**Sources:** [acestep/pipeline_ace_step.py:204-214](), [acestep/music_dcae/music_dcae_pipeline.py]()

---

### UMT5EncoderModel

The UMT5 (Unified Multilingual T5) encoder converts text prompts into dense embeddings that condition the diffusion process.

**Initialization:**
[acestep/pipeline_ace_step.py:221-224]()
```python
text_encoder_model = UMT5EncoderModel.from_pretrained(
    text_encoder_checkpoint_path, torch_dtype=self.dtype
).eval()
self.text_encoder_model = text_encoder_model
self.text_tokenizer = AutoTokenizer.from_pretrained(text_encoder_checkpoint_path)
```

**Key Characteristics:**
- Pre-trained encoder-only T5 architecture.
- Produces embeddings used for text-to-music conditioning.
- Supports multilingual prompts.

**Primary Interface Method:**
- `get_text_embeddings()`: Tokenizes and encodes text prompts [acestep/pipeline_ace_step.py:331-346]().

**Sources:** [acestep/pipeline_ace_step.py:221-236](), [acestep/pipeline_ace_step.py:331-346]()

---

## Supporting Components

### Lyric Tokenizer

The `VoiceBpeTokenizer` handles multilingual lyric tokenization with language-specific processing.

**Component Integration:**

```mermaid
graph LR
    Input["Lyrics String<br/>(multiline)"]
    LangDet["Language Detection<br/>LangSegment.getTexts()"]
    Tokenize["BPE Tokenization<br/>VoiceBpeTokenizer.encode()"]
    Output["Token IDs<br/>(per line + language)"]
    
    Input --> LangDet
    LangDet --> Tokenize
    Tokenize --> Output
    
    LangDet -.->|"detects"| Langs["Supported:<br/>zh, ja, ko, en<br/>de, fr, es, etc."]
```

**Supported Languages:**
The pipeline defines language ID mappings in [acestep/pipeline_ace_step.py:60-78]():

| Language | ID | Language | ID |
|----------|----|-----------|----|
| English | 259 | Chinese | 5023 |
| Japanese | 5412 | Korean | 6152 |

**Tokenization Process:**
The `tokenize_lyrics()` method [acestep/pipeline_ace_step.py:438-469]() performs:
1. Splitting lyrics by newlines.
2. Detecting language per line using `LangSegment`.
3. Applying BPE encoding with language-specific tokenizers.
4. Handling structural markers using `structure_pattern` [acestep/pipeline_ace_step.py:80-80]().

**Sources:** [acestep/pipeline_ace_step.py:219-220](), [acestep/pipeline_ace_step.py:438-469](), [acestep/models/lyrics_utils/lyric_tokenizer.py]()

---

### Language Segmentation

The `LangSegment` module automatically detects the language of input text for appropriate lyric tokenization.

**Initialization:**
[acestep/pipeline_ace_step.py:216-218]()
```python
lang_segment = LangSegment()
lang_segment.setfilters(language_filters.default)
self.lang_segment = lang_segment
```

**Usage Pattern:**
The `get_lang()` method [acestep/pipeline_ace_step.py:426-436]() extracts the primary language from a text string. The default filter supports 99 languages defined in [acestep/language_segmentation/language_filters.py:1-99]().

**Sources:** [acestep/pipeline_ace_step.py:216-218](), [acestep/pipeline_ace_step.py:426-436](), [acestep/language_segmentation/language_filters.py]()

---

### Scheduler Components

The pipeline instantiates schedulers dynamically based on the `scheduler_type` parameter during generation.

**Scheduler Selection Logic:**

```mermaid
graph TD
    Start["scheduler_type parameter"]
    
    Start -->|"'euler'"| Euler["FlowMatchEulerDiscreteScheduler<br/>shift=3.0<br/>num_train_timesteps=1000"]
    Start -->|"'heun'"| Heun["FlowMatchHeunDiscreteScheduler<br/>shift=3.0<br/>num_train_timesteps=1000"]
    Start -->|"'pingpong'"| PingPong["FlowMatchPingPongScheduler<br/>shift=3.0<br/>num_train_timesteps=1000"]
    
    Euler --> Step["scheduler.step()<br/>(updates latents)"]
    Heun --> Step
    PingPong --> Step
```

**Instantiation Examples:**
From [acestep/pipeline_ace_step.py:874-888]():
```python
if scheduler_type == "euler":
    scheduler = FlowMatchEulerDiscreteScheduler(num_train_timesteps=1000, shift=3.0)
elif scheduler_type == "heun":
    scheduler = FlowMatchHeunDiscreteScheduler(num_train_timesteps=1000, shift=3.0)
elif scheduler_type == "pingpong":
    scheduler = FlowMatchPingPongScheduler(num_train_timesteps=1000, shift=3.0)
```

**Sources:** [acestep/pipeline_ace_step.py:874-888](), [acestep/schedulers/]()

---

## Component Integration and Data Flow

### Initialization Sequence

The pipeline follows a specific loading order to ensure all dependencies are properly initialized:

```mermaid
graph TD
    Init["ACEStepPipeline.__init__()"]
    
    Init --> Setup["Setup device, dtype<br/>checkpoint_dir"]
    Setup --> LoadCkpt["load_checkpoint()<br/>or load_quantized_checkpoint()"]
    
    LoadCkpt --> LoadTrans["Load ACEStepTransformer2DModel<br/>from ace_step_transformer/"]
    LoadCkpt --> LoadDCAE["Load MusicDCAE<br/>from music_dcae_f8c8/<br/>+ music_vocoder/"]
    LoadCkpt --> LoadText["Load UMT5EncoderModel<br/>from umt5-base/"]
    
    LoadTrans --> Compile["Optional: torch.compile()"]
    LoadDCAE --> Compile
    LoadText --> Compile
    
    Compile --> OffloadCPU["Optional: CPU offload"]
    OffloadCPU --> Ready["Pipeline Ready"]
    
    LoadCkpt --> LangInit["Initialize LangSegment<br/>+ VoiceBpeTokenizer"]
    LangInit --> Ready
```

**Checkpoint Directory Structure:**
The pipeline expects the following directory structure [acestep/pipeline_ace_step.py:161-167]():
```
checkpoint_dir/
├── music_dcae_f8c8/          # DCAE encoder/decoder
├── music_vocoder/            # HiFiGAN vocoder
├── ace_step_transformer/     # Transformer diffusion model
└── umt5-base/                # Text encoder + tokenizer
```

**Sources:** [acestep/pipeline_ace_step.py:95-237](), [acestep/pipeline_ace_step.py:182-237]()

---

### Component Communication Pattern

The pipeline orchestrates communication between components during generation:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as ACEStepPipeline
    participant TextEnc as UMT5EncoderModel
    participant LyricTok as VoiceBpeTokenizer
    participant Trans as ACEStepTransformer
    participant DCAE as MusicDCAE
    
    User->>Pipeline: __call__(prompt, lyrics, ...)
    
    Pipeline->>TextEnc: get_text_embeddings(prompt)
    TextEnc-->>Pipeline: text_embeddings, attention_mask
    
    Pipeline->>LyricTok: tokenize_lyrics(lyrics)
    LyricTok-->>Pipeline: lyric_token_ids, lyric_mask
    
    Pipeline->>Trans: encode(text_emb, lyric_tokens, ...)
    Trans-->>Pipeline: encoder_hidden_states
    
    loop Diffusion Steps
        Pipeline->>Trans: decode(latents, timestep, encoder_states)
        Trans-->>Pipeline: noise_prediction
        Pipeline->>Pipeline: scheduler.step(noise_pred)
    end
    
    Pipeline->>DCAE: decode(final_latents)
    DCAE-->>Pipeline: audio_waveform
    
    Pipeline-->>User: audio_file_path
```

**Key Integration Points:**
1. **Text Encoding**: [acestep/pipeline_ace_step.py:1502-1505]()
2. **Lyric Tokenization**: [acestep/pipeline_ace_step.py:1519-1532]()
3. **Diffusion Loop**: [acestep/pipeline_ace_step.py:1187-1336]()
4. **Latent Decoding**: [acestep/pipeline_ace_step.py:1349-1375]()

**Sources:** [acestep/pipeline_ace_step.py:1432-1753]()

---

## Device Management and Optimization

### CPU Offload Pattern

The pipeline implements a CPU offload decorator to manage VRAM usage by only loading the current stage's model to GPU.

**Decorator Implementation:**
The `@cpu_offload` decorator [acestep/cpu_offload.py:27-43]() wraps methods that use specific model components. It uses the `CpuOffloader` context manager [acestep/cpu_offload.py:6-23]() to handle device movement.

**Sources:** [acestep/pipeline_ace_step.py:103](), [acestep/pipeline_ace_step.py:194-214](), [acestep/cpu_offload.py]()

---

### Quantization Support

The pipeline supports int4 weight-only quantization via `load_quantized_checkpoint()` [acestep/pipeline_ace_step.py:241-278]().

**Quantization Details:**
- Loads weights from `REPO_ID_QUANT` [acestep/pipeline_ace_step.py:90]().
- Uses `Int4WeightOnlyConfig` for the transformer and text encoder [acestep/pipeline_ace_step.py:247-278]().
- Applied to models when `quantized=True` is passed to the constructor [acestep/pipeline_ace_step.py:139]().

**Sources:** [acestep/pipeline_ace_step.py:139](), [acestep/pipeline_ace_step.py:241-328]()

---

## LoRA Adapter Management

The pipeline supports runtime loading of LoRA adapters via `load_lora()` [acestep/pipeline_ace_step.py:1382-1430]().

**Key Features:**
- Uses `set_weights_and_activate_adapters` for activation [acestep/pipeline_ace_step.py:1425-1430]().
- Supports weight scaling through the `lora_weight` parameter [acestep/pipeline_ace_step.py:1429-1430]().
- Can download adapters from Hugging Face Hub if a repository ID is provided [acestep/pipeline_ace_step.py:1406-1407]().

**Sources:** [acestep/pipeline_ace_step.py:1382-1430]()

---

## Memory Management

The `cleanup_memory()` method [acestep/pipeline_ace_step.py:142-156]() prevents VRAM overflow by clearing the CUDA cache and triggering Python's garbage collector.

**Sources:** [acestep/pipeline_ace_step.py:142-156]()

---

## Configuration and Initialization Parameters

The `ACEStepPipeline.__init__()` method [acestep/pipeline_ace_step.py:95-141]() accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `checkpoint_dir` | str | None | Local path for model weights |
| `device_id` | int | 0 | CUDA device index |
| `dtype` | str | `"bfloat16"` | Model precision |
| `torch_compile` | bool | False | Enable PyTorch compilation |
| `cpu_offload` | bool | False | Enable sequential CPU offloading |
| `quantized` | bool | False | Load quantized weights |
| `overlapped_decode` | bool | False | Use overlapped decoding for long audio |

**Sources:** [acestep/pipeline_ace_step.py:95-141]()

---

# Page: Generation Tasks and Modes

# Generation Tasks and Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [acestep/ui/components.py](acestep/ui/components.py)
- [colab_inference.ipynb](colab_inference.ipynb)
- [examples/default/input_params/output_20250426071706_0_input_params.json](examples/default/input_params/output_20250426071706_0_input_params.json)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the six generation tasks supported by `ACEStepPipeline`: **text2music**, **retake**, **repaint**, **edit**, **extend**, and **audio2audio**. Each task mode represents a distinct workflow for music generation with specialized processing paths and parameter sets.

For information about the pipeline architecture and component integration, see [Pipeline Architecture and Components](2.1). For guidance mechanisms (APG, CFG, ERG) that apply across all tasks, see [Guidance Mechanisms](2.3). For scheduler implementations, see [Diffusion Process and Schedulers](2.4).

---

## Task Mode Overview

ACE-Step supports six distinct generation tasks, each implemented through conditional branching within the pipeline's generation methods. All tasks share the same underlying diffusion infrastructure but differ in initial latent construction, conditioning signals, and masking strategies.

**Task Workflow Overview**
```mermaid
graph TB
    INPUT["User Input:<br/>prompts, lyrics, audio"]
    
    TASK_SELECT{"Task Mode<br/>Selection"}
    
    T2M["text2music<br/>(Pure Generation)"]
    RETAKE["retake<br/>(Variation)"]
    REPAINT["repaint<br/>(Segment Regen)"]
    EDIT["edit<br/>(Semantic Mod)"]
    EXTEND["extend<br/>(Temporal Ext)"]
    A2A["audio2audio<br/>(Reference-Guided)"]
    
    T2M_PROC["Random Noise<br/>→ Diffusion"]
    RETAKE_PROC["Mixed Noise<br/>→ Diffusion"]
    REPAINT_PROC["Masked Noise<br/>→ Diffusion"]
    EDIT_PROC["FlowEdit<br/>→ Velocity Interp"]
    EXTEND_PROC["Padded Latents<br/>→ Diffusion"]
    A2A_PROC["Reference Latents<br/>→ Guided Diffusion"]
    
    OUTPUT["Generated Audio"]
    
    INPUT --> TASK_SELECT
    TASK_SELECT --> T2M
    TASK_SELECT --> RETAKE
    TASK_SELECT --> REPAINT
    TASK_SELECT --> EDIT
    TASK_SELECT --> EXTEND
    TASK_SELECT --> A2A
    
    T2M --> T2M_PROC
    RETAKE --> RETAKE_PROC
    REPAINT --> REPAINT_PROC
    EDIT --> EDIT_PROC
    EXTEND --> EXTEND_PROC
    A2A --> A2A_PROC
    
    T2M_PROC --> OUTPUT
    RETAKE_PROC --> OUTPUT
    REPAINT_PROC --> OUTPUT
    EDIT_PROC --> OUTPUT
    EXTEND_PROC --> OUTPUT
    A2A_PROC --> OUTPUT
```

**Sources:** [acestep/pipeline_ace_step.py:1046-1520](), [acestep/ui/components.py:89-160]()

---

## Task Mode Implementation Map

The following diagram maps task modes to their corresponding code paths and key parameters:

**Parameter to Code Path Mapping**
```mermaid
graph LR
    subgraph "Task Detection Logic"
        PARAMS["Input Parameters"]
        
        CHECK_TASK["task parameter"]
        CHECK_RETAKE["add_retake_noise"]
        CHECK_REPAINT["repaint_start/end"]
        CHECK_EDIT["edit mode"]
        CHECK_EXTEND["left/right_extend"]
        CHECK_A2A["audio2audio_enable"]
    end
    
    subgraph "Code Paths"
        T2M_METHOD["text2music_diffusion_process<br/>[pipeline:811-1044]"]
        FLOWEDIT_METHOD["flowedit_diffusion_process<br/>[pipeline:566-767]"]
    end
    
    subgraph "Key Parameters"
        RETAKE_VAR["retake_variance:<br/>0.0-1.0"]
        REPAINT_RANGE["repaint_start/end:<br/>time in seconds"]
        EDIT_RANGE["edit_n_min/max:<br/>0.0-1.0"]
        EXTEND_LEN["left/right_extend_length:<br/>seconds"]
        REF_STRENGTH["ref_audio_strength:<br/>0.0-1.0"]
    end
    
    PARAMS --> CHECK_TASK
    PARAMS --> CHECK_RETAKE
    PARAMS --> CHECK_REPAINT
    PARAMS --> CHECK_EDIT
    PARAMS --> CHECK_EXTEND
    PARAMS --> CHECK_A2A
    
    CHECK_TASK --> T2M_METHOD
    CHECK_TASK --> FLOWEDIT_METHOD
    
    CHECK_RETAKE --> RETAKE_VAR
    CHECK_REPAINT --> REPAINT_RANGE
    CHECK_EDIT --> EDIT_RANGE
    CHECK_EXTEND --> EXTEND_LEN
    CHECK_A2A --> REF_STRENGTH
```

**Sources:** [acestep/pipeline_ace_step.py:1046-1520](), [acestep/ui/components.py:126-160]()

---

## Text2Music Mode

**Purpose:** Pure generative mode that creates music from text prompts and lyrics starting from random Gaussian noise.

### Implementation

Text2Music is the base generation mode implemented in the `text2music_diffusion_process` method. It initializes latents from pure random noise and iteratively denoises through the diffusion process.

**Text2Music Pipeline Flow**
```mermaid
flowchart TD
    START["Text2Music Inputs"]
    
    PROMPT["Text Prompt<br/>(tags/description)"]
    LYRICS["Lyrics<br/>(with structure tags)"]
    DURATION["Duration<br/>(-1 for random)"]
    
    ENCODE["Encoding Phase"]
    TEXT_EMB["UMT5 Text Encoding<br/>get_text_embeddings()"]
    LYRIC_TOK["Lyric Tokenization<br/>tokenize_lyrics()"]
    
    NOISE["Initialize Noise<br/>randn_tensor()"]
    SHAPE["Shape: (bsz, 8, 16, frame_length)<br/>frame_length = duration * 44100 / 512 / 8"]
    
    DIFFUSION["Diffusion Loop<br/>text2music_diffusion_process"]
    TIMESTEPS["Iterate through timesteps<br/>(60 steps default)"]
    TRANSFORM["Transformer Forward<br/>ace_step_transformer()"]
    GUIDANCE["Apply Guidance<br/>(APG/CFG)"]
    SCHEDULER["Scheduler Step<br/>(Euler/Heun/PingPong)"]
    
    DECODE["Decoding Phase"]
    DCAE["DCAE Decoder<br/>music_dcae.decode()"]
    AUDIO["Generated Audio"]
    
    START --> PROMPT
    START --> LYRICS
    START --> DURATION
    
    PROMPT --> ENCODE
    LYRICS --> ENCODE
    DURATION --> SHAPE
    
    ENCODE --> TEXT_EMB
    ENCODE --> LYRIC_TOK
    
    SHAPE --> NOISE
    NOISE --> DIFFUSION
    TEXT_EMB --> DIFFUSION
    LYRIC_TOK --> DIFFUSION
    
    DIFFUSION --> TIMESTEPS
    TIMESTEPS --> TRANSFORM
    TRANSFORM --> GUIDANCE
    GUIDANCE --> SCHEDULER
    SCHEDULER --> TIMESTEPS
    
    TIMESTEPS --> DECODE
    DECODE --> DCAE
    DCAE --> AUDIO
```

**Sources:** [acestep/pipeline_ace_step.py:811-1044](), [acestep/pipeline_ace_step.py:890-892]()

### Key Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `audio_duration` | float | -1 | -1 to 240.0 | Audio duration in seconds. -1 means random (30-240s) |
| `prompt` | str | - | - | Text tags or description (comma-separated) |
| `lyrics` | str | - | - | Lyrics with structure tags ([verse], [chorus], etc.) |
| `infer_step` | int | 60 | 1-200 | Number of diffusion steps |
| `guidance_scale` | float | 15.0 | 0.0-30.0 | Classifier-free guidance strength |
| `scheduler_type` | str | "euler" | euler/heun/pingpong | Scheduler algorithm |
| `cfg_type` | str | "apg" | apg/cfg/cfg_star | Guidance mechanism type |

**Sources:** [acestep/ui/components.py:112-250](), [examples/default/input_params/output_20250426071706_0_input_params.json:4-16]()

### Frame Length Calculation

The latent frame length is computed from audio duration using the formula:

```python
frame_length = int(duration * 44100 / 512 / 8)
```

Where:
- `44100` is the audio sample rate.
- `512` is the hop size for mel spectrogram extraction.
- `8` is the temporal downsampling factor in DCAE encoding.

**Sources:** [acestep/pipeline_ace_step.py:890-892]()

---

## Retake Mode

**Purpose:** Generate variations of existing music by mixing two noise sources with controllable variance.

### Implementation

Retake mode creates variations by interpolating between two independently generated noise tensors. This produces outputs that share characteristics with the original but differ in detail.

**Retake Noise Mixing**
```mermaid
flowchart TD
    RETAKE_INPUT["Retake Inputs"]
    
    PREV_GEN["Previous Generation<br/>(seeds from params JSON)"]
    VARIANCE["retake_variance<br/>(0.0-1.0)"]
    NEW_SEEDS["retake_seeds<br/>(optional new seeds)"]
    
    NOISE_CALC["Noise Mixing Calculation"]
    
    NOISE1["Primary Noise<br/>randn_tensor(generator1)"]
    NOISE2["Secondary Noise<br/>randn_tensor(generator2)"]
    
    ANGLE["Convert variance to angle:<br/>θ = variance * π/2"]
    
    MIX["Mixed Noise:<br/>cos(θ) * noise1 + sin(θ) * noise2"]
    
    DIFFUSION["Standard Diffusion<br/>text2music_diffusion_process"]
    
    OUTPUT["Variation Output"]
    
    RETAKE_INPUT --> PREV_GEN
    RETAKE_INPUT --> VARIANCE
    RETAKE_INPUT --> NEW_SEEDS
    
    PREV_GEN --> NOISE_CALC
    VARIANCE --> NOISE_CALC
    NEW_SEEDS --> NOISE_CALC
    
    NOISE_CALC --> NOISE1
    NOISE_CALC --> NOISE2
    NOISE_CALC --> ANGLE
    
    NOISE1 --> MIX
    NOISE2 --> MIX
    ANGLE --> MIX
    
    MIX --> DIFFUSION
    DIFFUSION --> OUTPUT
```

**Sources:** [acestep/pipeline_ace_step.py:938-965]()

### Noise Mixing Formula

The retake noise mixing is implemented as:

```python
retake_variance = torch.tensor(retake_variance * math.pi / 2)
target_latents = (
    torch.cos(retake_variance) * target_latents +
    torch.sin(retake_variance) * retake_latents
)
```

This spherical interpolation ensures the mixed noise maintains unit variance. A `retake_variance` of 0.0 produces identical output, while 1.0 produces completely different output.

**Sources:** [acestep/pipeline_ace_step.py:938-965]()

---

## Repaint Mode

**Purpose:** Selectively regenerate specific temporal segments while preserving the rest of the audio.

### Implementation

Repaint mode uses temporal masking to regenerate only a specified time range within existing audio. The unmasked portions are preserved through noise scheduling.

**Repaint Masking Flow**
```mermaid
flowchart TD
    REPAINT_INPUT["Repaint Inputs"]
    
    SRC_AUDIO["Source Audio<br/>(from previous gen or upload)"]
    START_TIME["repaint_start<br/>(seconds)"]
    END_TIME["repaint_end<br/>(seconds)"]
    
    ENCODE_SRC["Encode Source Audio<br/>music_dcae.encode()"]
    SRC_LATENTS["Source Latents<br/>x0"]
    
    CALC_FRAMES["Calculate Frame Range"]
    START_FRAME["start_frame = int(repaint_start * 44100 / 512 / 8)"]
    END_FRAME["end_frame = int(repaint_end * 44100 / 512 / 8)"]
    
    CREATE_MASK["Create Repaint Mask<br/>torch.zeros(bsz, 8, 16, frame_length)"]
    SET_MASK["mask[:, :, :, start_frame:end_frame] = 1.0"]
    
    NOISE_SCHED["Add Scheduled Noise"]
    NOISY_LATENTS["noisy_latents = scheduler.add_noise()"]
    
    DIFFUSION_LOOP["Diffusion Loop"]
    
    MASK_APPLY["At each step:<br/>preserve unmasked regions"]
    
    DECODE["Decode Final Latents"]
    OUTPUT["Partially Regenerated Audio"]
    
    REPAINT_INPUT --> SRC_AUDIO
    REPAINT_INPUT --> START_TIME
    REPAINT_INPUT --> END_TIME
    
    SRC_AUDIO --> ENCODE_SRC
    ENCODE_SRC --> SRC_LATENTS
    
    START_TIME --> CALC_FRAMES
    END_TIME --> CALC_FRAMES
    
    CALC_FRAMES --> START_FRAME
    CALC_FRAMES --> END_FRAME
    
    START_FRAME --> CREATE_MASK
    END_FRAME --> CREATE_MASK
    CREATE_MASK --> SET_MASK
    
    SRC_LATENTS --> NOISE_SCHED
    SET_MASK --> MASK_APPLY
    NOISE_SCHED --> NOISY_LATENTS
    
    NOISY_LATENTS --> DIFFUSION_LOOP
    MASK_APPLY --> DIFFUSION_LOOP
    
    DIFFUSION_LOOP --> DECODE
    DECODE --> OUTPUT
```

**Sources:** [acestep/pipeline_ace_step.py:968-1007]()

---

## Edit Mode

**Purpose:** Semantic editing of music using the **FlowEdit** algorithm to modify prompts and lyrics while preserving musical structure.

### Implementation

Edit mode uses the FlowEdit algorithm, which operates in the flow-matching framework to interpolate velocity predictions between source and target conditions. This enables semantic modifications without full regeneration.

**FlowEdit Execution**
```mermaid
flowchart TD
    EDIT_INPUT["Edit Inputs"]
    
    SRC_CONDITIONS["Source Conditions<br/>(original prompt/lyrics)"]
    TGT_CONDITIONS["Target Conditions<br/>(edit_target_prompt/lyrics)"]
    SRC_AUDIO["Source Audio"]
    
    ENCODE["Encode Source Audio<br/>music_dcae.encode()"]
    SRC_LATENTS["Source Latents x_src"]
    
    EDIT_PARAMS["Edit Parameters"]
    N_MIN["edit_n_min<br/>(start of editing, e.g., 0.6)"]
    N_MAX["edit_n_max<br/>(end of editing, e.g., 1.0)"]
    N_AVG["n_avg<br/>(velocity averaging, default 1)"]
    
    FLOWEDIT["flowedit_diffusion_process()"]
    
    LOOP["Timestep Loop"]
    FORWARD_NOISE["Add forward noise:<br/>zt_src = (1-t)*x_src + t*noise"]
    
    CALC_V_SRC["Calculate V_src<br/>ace_step_transformer(zt_src, src_conditions)"]
    CALC_V_TGT["Calculate V_tgt<br/>ace_step_transformer(zt_tar, tgt_conditions)"]
    
    V_DELTA["Velocity Delta:<br/>V_delta = V_tgt - V_src"]
    
    UPDATE["Update zt_edit:<br/>zt_edit += (t_i-1 - t_i) * V_delta_avg"]
    
    FINAL_STEPS["Final n_min Steps<br/>(regular sampling)"]
    
    DECODE["Decode Edited Latents"]
    OUTPUT["Edited Audio"]
    
    EDIT_INPUT --> SRC_CONDITIONS
    EDIT_INPUT --> TGT_CONDITIONS
    EDIT_INPUT --> SRC_AUDIO
    
    SRC_AUDIO --> ENCODE
    ENCODE --> SRC_LATENTS
    
    EDIT_INPUT --> EDIT_PARAMS
    EDIT_PARAMS --> N_MIN
    EDIT_PARAMS --> N_MAX
    EDIT_PARAMS --> N_AVG
    
    SRC_CONDITIONS --> FLOWEDIT
    TGT_CONDITIONS --> FLOWEDIT
    SRC_LATENTS --> FLOWEDIT
    N_MIN --> FLOWEDIT
    N_MAX --> FLOWEDIT
    N_AVG --> FLOWEDIT
    
    FLOWEDIT --> LOOP
    LOOP --> FORWARD_NOISE
    FORWARD_NOISE --> CALC_V_SRC
    FORWARD_NOISE --> CALC_V_TGT
    
    CALC_V_SRC --> V_DELTA
    CALC_V_TGT --> V_DELTA
    V_DELTA --> UPDATE
    
    UPDATE --> LOOP
    
    LOOP --> FINAL_STEPS
    FINAL_STEPS --> DECODE
    DECODE --> OUTPUT
```

**Sources:** [acestep/pipeline_ace_step.py:566-767]()

---

## Extend Mode

**Purpose:** Temporal extension by generating coherent continuations to the left or right of existing audio.

### Implementation

Extend mode is implemented as a special case of repaint mode where the frame indices extend beyond the original audio boundaries. Negative `repaint_start_frame` indicates left extension, while `repaint_end_frame` exceeding `frame_length` indicates right extension.

**Extension Padding and Masking**
```mermaid
flowchart TD
    EXTEND_INPUT["Extend Inputs"]
    
    SRC_AUDIO["Source Audio"]
    LEFT_LEN["left_extend_length<br/>(seconds)"]
    RIGHT_LEN["right_extend_length<br/>(seconds)"]
    
    ENCODE["Encode Source Audio"]
    SRC_LATENTS["Source Latents<br/>shape: (bsz, 8, 16, src_frames)"]
    
    CALC_PADDING["Calculate Padding"]
    LEFT_FRAMES["left_pad_frames = int(left_extend_length * 44100 / 512 / 8)"]
    RIGHT_FRAMES["right_pad_frames = int(right_extend_length * 44100 / 512 / 8)"]
    
    PAD_LATENTS["Pad Source Latents"]
    PADDED["torch.nn.functional.pad(src_latents, [left_frames, right_frames])"]
    
    SET_REPAINT_RANGE["Set Repaint Range"]
    START_NEG["repaint_start_frame = -left_pad_frames"]
    END_BEYOND["repaint_end_frame = src_frames + right_pad_frames"]
    
    EXTEND_MASK["Create Extension Mask<br/>(1.0 in extended regions, 0.0 in preserved center)"]
    
    DIFFUSION["Diffusion with Masking<br/>text2music_diffusion_process"]
    
    DECODE["Decode Extended Latents"]
    OUTPUT["Extended Audio"]
    
    EXTEND_INPUT --> SRC_AUDIO
    EXTEND_INPUT --> LEFT_LEN
    EXTEND_INPUT --> RIGHT_LEN
    
    SRC_AUDIO --> ENCODE
    ENCODE --> SRC_LATENTS
    
    LEFT_LEN --> CALC_PADDING
    RIGHT_LEN --> CALC_PADDING
    
    CALC_PADDING --> LEFT_FRAMES
    CALC_PADDING --> RIGHT_FRAMES
    
    SRC_LATENTS --> PAD_LATENTS
    LEFT_FRAMES --> PAD_LATENTS
    RIGHT_FRAMES --> PAD_LATENTS
    
    PAD_LATENTS --> PADDED
    
    LEFT_FRAMES --> SET_REPAINT_RANGE
    RIGHT_FRAMES --> SET_REPAINT_RANGE
    
    SET_REPAINT_RANGE --> START_NEG
    SET_REPAINT_RANGE --> END_BEYOND
    
    START_NEG --> EXTEND_MASK
    END_BEYOND --> EXTEND_MASK
    PADDED --> EXTEND_MASK
    
    EXTEND_MASK --> DIFFUSION
    DIFFUSION --> DECODE
    DECODE --> OUTPUT
```

**Sources:** [acestep/pipeline_ace_step.py:955-1007]()

---

## Audio2Audio Mode

**Purpose:** Reference-guided generation that transfers style or characteristics from a reference audio to the output while following text/lyric conditioning.

### Implementation

Audio2Audio mode encodes a reference audio into latents, adds controlled noise, and uses the noisy reference as initialization for diffusion. The `ref_audio_strength` parameter controls how much of the reference is preserved.

**Audio2Audio Strength-Based Denoising**
```mermaid
flowchart TD
    A2A_INPUT["Audio2Audio Inputs"]
    
    REF_AUDIO["Reference Audio<br/>(style/characteristic source)"]
    PROMPT["Text Prompt"]
    LYRICS["Lyrics"]
    STRENGTH["ref_audio_strength<br/>(0.0-1.0)"]
    
    ENCODE_REF["Encode Reference Audio<br/>music_dcae.encode()"]
    REF_LATENTS["Reference Latents"]
    
    CALC_SIGMA["Calculate Noise Level"]
    SIGMA_MAX["sigma_max = ref_audio_strength"]
    STEPS_CALC["infer_steps = int(sigma_max * infer_steps)"]
    
    ADD_NOISE["Add Noise to Reference"]
    NOISE["Random Noise"]
    NOISY_REF["noisy_ref = sigma_max * noise + (1 - sigma_max) * ref_latents"]
    
    DIFFUSION["Diffusion from Noisy Reference<br/>text2music_diffusion_process"]
    
    GUIDED["Guidance by Text/Lyrics"]
    
    DECODE["Decode Final Latents"]
    OUTPUT["Stylized Audio"]
    
    A2A_INPUT --> REF_AUDIO
    A2A_INPUT --> PROMPT
    A2A_INPUT --> LYRICS
    A2A_INPUT --> STRENGTH
    
    REF_AUDIO --> ENCODE_REF
    ENCODE_REF --> REF_LATENTS
    
    STRENGTH --> CALC_SIGMA
    CALC_SIGMA --> SIGMA_MAX
    CALC_SIGMA --> STEPS_CALC
    
    REF_LATENTS --> ADD_NOISE
    NOISE --> ADD_NOISE
    SIGMA_MAX --> ADD_NOISE
    
    ADD_NOISE --> NOISY_REF
    
    NOISY_REF --> DIFFUSION
    PROMPT --> GUIDED
    LYRICS --> GUIDED
    GUIDED --> DIFFUSION
    
    DIFFUSION --> DECODE
    DECODE --> OUTPUT
```

**Sources:** [acestep/pipeline_ace_step.py:769-807](), [acestep/ui/components.py:126-159]()

### Noise Scheduling

The reference audio is encoded and noise is added using the scheduler's logic within `add_latents_noise`. The effective number of inference steps is scaled: `infer_steps = int(sigma_max * infer_steps)`.

**Sources:** [acestep/pipeline_ace_step.py:769-807]()

---

# Page: Guidance Mechanisms

# Guidance Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/apg_guidance.py](acestep/apg_guidance.py)
- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [colab_inference.ipynb](colab_inference.ipynb)

</details>



This document describes the guidance mechanisms used in the ACE-Step music generation system. Guidance mechanisms control how the diffusion model navigates the latent space during the generation process, helping steer outputs toward desired characteristics based on text prompts, lyrics, and other conditioning signals.

## Overview of Guidance Mechanisms

In diffusion models, guidance mechanisms are techniques that influence the denoising trajectory to produce outputs that better align with conditioning information. ACE-Step implements several advanced guidance techniques that enable fine-grained control over music generation.

```mermaid
flowchart TD
    subgraph "Guidance Mechanisms"
        APG["apg_forward"]
        CFG["cfg_forward"]
        CFGS["cfg_zero_star"]
        DCG["cfg_double_condition_forward"]
        ERG["Emphasize and Relax Guidance"]
    end
    
    subgraph "Applied During"
        DiffusionProcess["text2music_diffusion_process"]
        FlowEdit["flowedit_diffusion_process"]
    end
    
    subgraph "Parameters"
        GuidanceScale["guidance_scale"]
        OmegaScale["omega_scale"]
        GuidanceInterval["guidance_interval"]
        IntervalDecay["guidance_interval_decay"]
        MinGuidance["min_guidance_scale"]
    end
    
    Prompt["Text Prompt"] --> DiffusionProcess
    Lyrics["Lyrics"] --> DiffusionProcess
    
    APG --> DiffusionProcess
    CFG --> DiffusionProcess
    CFGS --> DiffusionProcess
    DCG --> DiffusionProcess
    ERG --> DiffusionProcess
    
    APG --> FlowEdit
    CFG --> FlowEdit
    
    GuidanceScale --> APG
    GuidanceScale --> CFG
    GuidanceScale --> CFGS
    OmegaScale --> DiffusionProcess
    GuidanceInterval --> DiffusionProcess
    IntervalDecay --> DiffusionProcess
    MinGuidance --> DiffusionProcess
```

Sources: [acestep/pipeline_ace_step.py:552-567](), [acestep/pipeline_ace_step.py:686-707](), [acestep/apg_guidance.py:1-110]()

## Core Guidance Mechanisms

ACE-Step implements several guidance techniques, each serving different purposes in the music generation pipeline.

### Adaptive Predictor Guidance (APG)

APG is an advanced guidance technique that improves upon standard Classifier-Free Guidance by normalizing gradient directions and using momentum to stabilize the guidance process. It is implemented in `apg_forward` [acestep/apg_guidance.py:33-56]().

```mermaid
flowchart LR
    subgraph "apg_forward"
        direction LR
        CondPred["pred_cond"]
        UncondPred["pred_uncond"]
        Diff["diff"]
        MomentumBuff["MomentumBuffer"]
        Normalize["diff.norm"]
        Project["project()"]
        Scale["guidance_scale"]
        FinalPred["pred_guided"]
    end
    
    CondPred -- "Subtract" --> Diff
    UncondPred -- "Subtract" --> Diff
    Diff -- "update()" --> MomentumBuff
    MomentumBuff -- "norm_threshold" --> Normalize
    Normalize -- "Project Components" --> Project
    Project -- "Scale Update" --> Scale
    CondPred -- "Combine" --> FinalPred
    Scale -- "Add" --> FinalPred
```

APG improves stability by:
1. Tracking momentum of guidance direction using the `MomentumBuffer` class [acestep/apg_guidance.py:4-12]().
2. Applying a `norm_threshold` (default 2.5) to prevent extreme guidance signals [acestep/apg_guidance.py:39-51]().
3. Decomposing the signal into `diff_parallel` and `diff_orthogonal` components via the `project` function [acestep/apg_guidance.py:14-30]().
4. Scaling the orthogonal component using `eta` to maintain stability [acestep/apg_guidance.py:54-55]().

Sources: [acestep/apg_guidance.py:4-56](), [acestep/pipeline_ace_step.py:42-44]()

### Classifier-Free Guidance (CFG)

CFG is a simpler guidance approach that linearly interpolates between conditional and unconditional predictions based on a guidance scale. It is implemented in `cfg_forward` [acestep/apg_guidance.py:59-60]().

```mermaid
flowchart LR
    subgraph "cfg_forward"
        direction LR
        CondPred["cond_output"]
        UncondPred["uncond_output"]
        Diff["cond - uncond"]
        Scale["cfg_strength"]
        FinalPred["Return Value"]
    end
    
    CondPred -- "Subtract" --> Diff
    UncondPred -- "Subtract" --> Diff
    Diff -- "Multiply" --> Scale
    UncondPred -- "Add" --> FinalPred
    Scale -- "Add" --> FinalPred
```

CFG is implemented as a straightforward linear combination:
`uncond_output + cfg_strength * (cond_output - uncond_output)` [acestep/apg_guidance.py:60]().

Sources: [acestep/apg_guidance.py:59-60](), [acestep/pipeline_ace_step.py:45]()

### CFG* (Zero-Star Guidance)

CFG* is a variant of CFG implemented in `cfg_zero_star` [acestep/apg_guidance.py:91-110](). it optimizes the guidance strength based on the alignment between conditional and unconditional predictions.

```mermaid
flowchart LR
    subgraph "cfg_zero_star"
        direction LR
        CondPred["noise_pred_with_cond"]
        UncondPred["noise_pred_uncond"]
        OptScale["optimized_scale()"]
        ZeroInit["zero_steps"]
        Scale["guidance_scale"]
        FinalPred["noise_pred"]
    end
    
    CondPred --> OptScale
    UncondPred --> OptScale
    OptScale -- "alpha" --> Scale
    CondPred -- "Check Step i" --> ZeroInit
    ZeroInit -- "i <= zero_steps" --> FinalPred
    Scale -- "i > zero_steps" --> FinalPred
```

CFG* calculates an optimized scale factor `alpha` using `optimized_scale` [acestep/apg_guidance.py:77-88](), which computes the dot product between conditional and unconditional predictions normalized by the squared norm of the unconditional prediction.

Sources: [acestep/apg_guidance.py:77-110](), [acestep/pipeline_ace_step.py:46]()

### Double Condition Guidance

Double condition guidance enables separate control over text and lyric guidance strengths. It is implemented in `cfg_double_condition_forward` [acestep/apg_guidance.py:63-74]().

```mermaid
flowchart LR
    subgraph "Double Condition"
        direction LR
        CondOutput["cond_output"]
        TextOnly["only_text_cond_output"]
        Uncond["uncond_output"]
        TextScale["guidance_scale_text"]
        LyricScale["guidance_scale_lyric"]
        Final["Result"]
    end
    
    Uncond -- "*(1-GS_text)" --> Final
    TextOnly -- "*(GS_text-GS_lyric)" --> Final
    CondOutput -- "*GS_lyric" --> Final
```

This mechanism allows the pipeline to weigh the influence of the text prompt and the lyric prompt independently [acestep/apg_guidance.py:71-73]().

Sources: [acestep/apg_guidance.py:63-74](), [acestep/pipeline_ace_step.py:47-48]()

### Emphasize and Relax Guidance (ERG)

ERG applies controlled randomization and temperature scaling to model components to improve diversity. In the `ACEStepPipeline`, this is managed via `use_erg_tag`, `use_erg_lyric`, and `use_erg_diffusion` flags.

1.  **ERG for Tags**: Applies temperature to attention layers in the text encoder [acestep/pipeline_ace_step.py:691-707]().
2.  **ERG for Lyrics**: Applies temperature to self-attention in the lyric encoder [acestep/pipeline_ace_step.py:717-739]().
3.  **ERG for Diffusion**: Applies temperature to attention in the transformer blocks [acestep/pipeline_ace_step.py:764-782]().

ERG works by injecting a forward hook that scales attention outputs by a `tau` parameter [acestep/pipeline_ace_step.py:700-704]().

Sources: [acestep/pipeline_ace_step.py:691-782]()

## Guidance Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `guidance_scale` | Primary strength for APG/CFG | 15.0 |
| `omega_scale` | Scheduler variance control | 10.0 |
| `guidance_interval` | Timestep range for guidance (0.0 to 1.0) | 0.5 |
| `guidance_interval_decay` | Decay rate for scale over steps | 0.0 |
| `min_guidance_scale` | Floor for guidance scale decay | 3.0 |

Sources: [acestep/pipeline_ace_step.py:552-567](), [acestep/pipeline_ace_step.py:798-806]()

## Guidance Application in Diffusion Process

The `text2music_diffusion_process` applies these mechanisms during the iterative denoising loop [acestep/pipeline_ace_step.py:784-912]().

```mermaid
sequenceDiagram
    participant P as "ACEStepPipeline"
    participant T as "ACEStepTransformer2DModel"
    participant G as "apg_guidance.py"
    
    loop For each timestep t
        Note over P: Determine if guidance is active
        P->>T: Forward (Conditional)
        P->>T: Forward (Unconditional)
        alt APG Mode
            P->>G: apg_forward(cond, uncond, scale)
            G-->>P: guided_latents
        else CFG Mode
            P->>G: cfg_forward(cond, uncond, scale)
            G-->>P: guided_latents
        end
        Note over P: Update latents via Scheduler
    end
```

The system calculates a `current_guidance_scale` that can decay linearly over the generation steps if `guidance_interval_decay` is greater than 0 [acestep/pipeline_ace_step.py:798-806]().

Sources: [acestep/pipeline_ace_step.py:784-912](), [acestep/pipeline_ace_step.py:42-48]()

## Flow Edit Guidance

For audio editing tasks, guidance is applied within `flowedit_diffusion_process` [acestep/pipeline_ace_step.py:367-522](). This process uses the Flow Matching objective to transform source latents toward a target condition, utilizing APG or CFG to ensure the result adheres to the new prompts [acestep/pipeline_ace_step.py:417-435]().

Sources: [acestep/pipeline_ace_step.py:367-522](), [acestep/pipeline_ace_step.py:1070-1088]()

---

# Page: Diffusion Process and Schedulers

# Diffusion Process and Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [acestep/schedulers/__init__.py](acestep/schedulers/__init__.py)
- [acestep/schedulers/scheduling_flow_match_euler_discrete.py](acestep/schedulers/scheduling_flow_match_euler_discrete.py)
- [acestep/schedulers/scheduling_flow_match_heun_discrete.py](acestep/schedulers/scheduling_flow_match_heun_discrete.py)
- [acestep/schedulers/scheduling_flow_match_pingpong.py](acestep/schedulers/scheduling_flow_match_pingpong.py)
- [colab_inference.ipynb](colab_inference.ipynb)

</details>



## Purpose and Scope

This document explains the diffusion process implementation in ACE-Step and the three scheduler types that control the iterative denoising process. ACE-Step uses **flow matching** rather than traditional diffusion models, employing schedulers that solve ordinary differential equations (ODEs) or stochastic differential equations (SDEs) to progressively denoise latent representations into coherent audio.

For information about guidance mechanisms applied during diffusion, see [Guidance Mechanisms](2.3). For the complete data flow through the pipeline, see [Data Flow and Execution Pipeline](2.5).

---

## Flow Matching Framework

ACE-Step implements **flow matching** (also known as rectified flow), which models the transformation from noise to data as a continuous-time flow rather than discrete diffusion steps. The model learns to predict velocity fields that map random noise to audio latents along straight-line trajectories.

### Key Characteristics

| Aspect | Traditional Diffusion | Flow Matching (ACE-Step) |
|--------|----------------------|--------------------------|
| Training Objective | Predict noise ε | Predict velocity v |
| Forward Process | Add noise gradually | Linear interpolation between noise and data |
| Reverse Process | Iteratively denoise | Follow learned velocity field |
| Sampling | Discrete timesteps with noise schedule | ODE/SDE integration along flow |
| Timestep Range | [0, T] with noise scheduling | [0, 1] with sigma scheduling |

**Sources:** [acestep/pipeline_ace_step.py:22-30](), [acestep/schedulers/scheduling_flow_match_euler_discrete.py:44-59]()

---

## Scheduler Types

ACE-Step provides three scheduler implementations, each offering different tradeoffs between speed, accuracy, and stochasticity:

### Euler Scheduler (Order 1, ODE)

```mermaid
graph LR
    subgraph "FlowMatchEulerDiscreteScheduler"
        T0["t=0<br/>(Pure Noise)"]
        T1["t=0.25"]
        T2["t=0.50"]
        T3["t=0.75"]
        T4["t=1.0<br/>(Clean Audio)"]
    end
    
    T0 -->|"Predict v<br/>Update: x + Δt·v"| T1
    T1 -->|"Predict v<br/>Update: x + Δt·v"| T2
    T2 -->|"Predict v<br/>Update: x + Δt·v"| T3
    T3 -->|"Predict v<br/>Update: x + Δt·v"| T4
```

**Characteristics:**
- **Order:** 1 (first-order Euler method) [acestep/schedulers/scheduling_flow_match_euler_discrete.py:62-62]()
- **Type:** Deterministic ODE solver
- **Speed:** Fastest (1 model evaluation per step)
- **Accuracy:** Good for most use cases
- **Recommended for:** General music generation with 60 steps

**Update Rule:** `prev_sample = sample + (sigma_next - sigma) * model_output` [acestep/schedulers/scheduling_flow_match_euler_discrete.py:327-327]()

**Sources:** [acestep/schedulers/scheduling_flow_match_euler_discrete.py:44-400]()

### Heun Scheduler (Order 2, ODE)

```mermaid
graph TB
    subgraph "FlowMatchHeunDiscreteScheduler - Single Step"
        T0["sample at t"]
        T1["First Order Prediction<br/>(Euler step)"]
        T2["Second Evaluation<br/>at predicted point"]
        T3["Corrected Update<br/>(average both derivatives)"]
    end
    
    T0 -->|"1. Predict v₁"| T1
    T1 -->|"2. Predict v₂ at new point"| T2
    T2 -->|"3. Use (v₁ + v₂)/2"| T3
```

**Characteristics:**
- **Order:** 2 (second-order Heun's method) [acestep/schedulers/scheduling_flow_match_heun_discrete.py:62-62]()
- **Type:** Deterministic ODE solver
- **Speed:** Slower (2 model evaluations per step)
- **Accuracy:** Higher accuracy, better captures flow curvature
- **Recommended for:** High-quality generation when compute budget allows

**Update Rule:**
The Heun scheduler computes a predicted sample using a first-order step, evaluates the model again at that prediction, and then averages the derivatives. [acestep/schedulers/scheduling_flow_match_heun_discrete.py:284-338]()

**Sources:** [acestep/schedulers/scheduling_flow_match_heun_discrete.py:44-365]()

### PingPong Scheduler (Order 1, SDE)

```mermaid
graph LR
    subgraph "FlowMatchPingPongScheduler"
        T0["t=0<br/>(Pure Noise)"]
        T1["t=0.25<br/>+ noise injection"]
        T2["t=0.50<br/>+ noise injection"]
        T3["t=0.75<br/>+ noise injection"]
        T4["t=1.0<br/>(Clean Audio)"]
    end
    
    T0 -->|"Predict v<br/>Denoise + Add Noise"| T1
    T1 -->|"Predict v<br/>Denoise + Add Noise"| T2
    T2 -->|"Predict v<br/>Denoise + Add Noise"| T3
    T3 -->|"Predict v<br/>Denoise + Add Noise"| T4
```

**Characteristics:**
- **Order:** 1 [acestep/schedulers/scheduling_flow_match_pingpong.py:62-62]()
- **Type:** Stochastic SDE solver (adds noise at each step)
- **Speed:** Similar to Euler
- **Stochasticity:** Introduces randomness for diversity
- **Recommended for:** Exploring variations, creative applications

**Update Rule:**
The PingPong scheduler calculates a denoised sample and then adds noise scaled by the next sigma value. [acestep/schedulers/scheduling_flow_match_pingpong.py:311-316]()

**Sources:** [acestep/schedulers/scheduling_flow_match_pingpong.py:44-344]()

---

## Diffusion Loop Architecture

The diffusion process iterates through timesteps, progressively transforming noise into audio latents:

```mermaid
flowchart TD
    START["Initialize<br/>Random Noise<br/>(or Noisy Latents)"]
    SETUP["Setup Scheduler<br/>set_timesteps()"]
    LOOP_START{"More<br/>Timesteps?"}
    
    subgraph "Single Diffusion Step"
        PREPARE["Prepare Input<br/>- Duplicate if CFG<br/>- Get timestep t"]
        FORWARD["Transformer Forward<br/>ace_step_transformer()"]
        GUIDANCE["Apply Guidance<br/>APG/CFG/Double"]
        SCHED_STEP["Scheduler Step<br/>scheduler.step()"]
    end
    
    LOOP_END["Final Latents"]
    DECODE["DCAE Decode<br/>to Audio"]
    
    START --> SETUP
    SETUP --> LOOP_START
    LOOP_START -->|Yes| PREPARE
    PREPARE --> FORWARD
    FORWARD --> GUIDANCE
    GUIDANCE --> SCHED_STEP
    SCHED_STEP --> LOOP_START
    LOOP_START -->|No| LOOP_END
    LOOP_END --> DECODE
```

### Implementation in Pipeline

**Text2Music Diffusion Loop:**

The `text2music_diffusion_process` method in `ACEStepPipeline` implements the main generation loop. [acestep/pipeline_ace_step.py:809-1043]()

```
Flow:
1. Initialize scheduler based on scheduler_type ('euler', 'heun', 'pingpong') [acestep/pipeline_ace_step.py:874-888]()
2. Set timesteps with retrieve_timesteps() [acestep/pipeline_ace_step.py:897-926]()
3. Generate random noise tensor or prepare noisy latents [acestep/pipeline_ace_step.py:943-960]()
4. For each timestep:
   a. Prepare model input (duplicate for CFG if needed) [acestep/pipeline_ace_step.py:1018-1021]()
   b. Forward pass through ace_step_transformer [acestep/pipeline_ace_step.py:1023-1033]()
   c. Apply guidance (apg_forward, cfg_forward, or cfg_double_condition_forward) [acestep/pipeline_ace_step.py:1035-1039]()
   d. Scheduler step updates latents [acestep/pipeline_ace_step.py:1041-1043]()
5. Return final denoised latents
```

**Sources:** [acestep/pipeline_ace_step.py:809-1043]()

**FlowEdit Diffusion Loop:**

The `flowedit_diffusion_process` method implements the FlowEdit algorithm for semantic editing by calculating the difference between source and target velocities. [acestep/pipeline_ace_step.py:565-767]()

**Sources:** [acestep/pipeline_ace_step.py:565-767]()

---

## Timestep Scheduling and Sigma Values

### Sigma Schedule

ACE-Step uses a **shifted sigma schedule** to control the noise level at each timestep:

```mermaid
graph TB
    subgraph "Sigma Computation"
        LINSPACE["Linear Timesteps<br/>np.linspace(1, sigma_max*1000, 1000)"]
        NORMALIZE["Normalize to [0,1]<br/>sigma = t / 1000"]
        SHIFT["Apply Shift Transform<br/>sigma' = shift·σ / (1 + (shift-1)·σ)"]
        REVERSE["Reverse Order<br/>(1.0 → 0.0)"]
    end
    
    LINSPACE --> NORMALIZE
    NORMALIZE --> SHIFT
    SHIFT --> REVERSE
```

**Shift Parameter:**
- **Default value:** 3.0 [acestep/pipeline_ace_step.py:877]()
- **Effect:** Concentrates more timesteps near t=0 (clean data)
- **Formula:** `sigmas = shift * sigmas / (1 + (shift - 1) * sigmas)` [acestep/schedulers/scheduling_flow_match_euler_discrete.py:84-84]()
- **Purpose:** Improves sampling quality by spending more steps refining details

**Sigma_max Parameter:**
- **Default value:** 1.0 (full diffusion) [acestep/schedulers/scheduling_flow_match_euler_discrete.py:74-74]()
- **Range:** [0.0, 1.0]
- **Use cases:**
  - **1.0:** Full diffusion from pure noise (text2music)
  - **< 1.0:** Partial diffusion (audio2audio, retake, repaint)
  
**Sources:** [acestep/schedulers/scheduling_flow_match_euler_discrete.py:64-93](), [acestep/schedulers/scheduling_flow_match_euler_discrete.py:176-220]()

### Timestep Retrieval

The `retrieve_timesteps()` function generates the actual timestep sequence used in the inference loop. [acestep/pipeline_ace_step.py:897-926]()

---

## Scheduler Configuration Parameters

### Constructor Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `num_train_timesteps` | `int` | 1000 | Total diffusion timesteps during training |
| `shift` | `float` | 1.0 | Default shift value for the timestep schedule |
| `sigma_max` | `float` | 1.0 | Maximum noise level (1.0 = full diffusion) |
| `use_dynamic_shifting` | `bool` | False | Apply resolution-dependent shifting |

**Sources:** [acestep/schedulers/scheduling_flow_match_euler_discrete.py:64-75]()

### Runtime Parameters

**`set_timesteps()` Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `num_inference_steps` | `int` | Number of denoising steps (typically 60) |
| `device` | `torch.device` | Target device for timesteps |
| `sigmas` | `Optional[List[float]]` | Custom sigma schedule |
| `mu` | `Optional[float]` | Dynamic shifting parameter |

**`step()` Parameters:**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `model_output` | `torch.FloatTensor` | - | Predicted velocity from transformer |
| `timestep` | `float` | - | Current timestep |
| `sample` | `torch.FloatTensor` | - | Current latent state |
| `omega` | `float` | 0.0 | Granularity scale |
| `generator` | `torch.Generator` | None | RNG for stochastic samplers |

**Sources:** [acestep/schedulers/scheduling_flow_match_euler_discrete.py:176-220](), [acestep/schedulers/scheduling_flow_match_euler_discrete.py:244-256]()

---

## Integration with ACEStepPipeline

### Scheduler Selection Logic

The pipeline instantiates the appropriate scheduler class based on the `scheduler_type` string.

```python
# In text2music_diffusion_process()
if scheduler_type == "euler":
    scheduler = FlowMatchEulerDiscreteScheduler(
        num_train_timesteps=1000,
        shift=3.0,
    )
elif scheduler_type == "heun":
    scheduler = FlowMatchHeunDiscreteScheduler(
        num_train_timesteps=1000,
        shift=3.0,
    )
elif scheduler_type == "pingpong":
    scheduler = FlowMatchPingPongScheduler(
        num_train_timesteps=1000,
        shift=3.0,
    )
```

**Sources:** [acestep/pipeline_ace_step.py:874-888]()

---

## Special Features

### Omega Scale (Granularity Control)

The **omega scale** parameter modulates the magnitude of updates at each diffusion step, controlling the "granularity" of the generation process. [acestep/schedulers/scheduling_flow_match_euler_discrete.py:327-335]()

```mermaid
graph LR
    MODEL_OUT["Model Output<br/>(Predicted Velocity)"]
    COMPUTE_DX["Compute Update<br/>dx = (σ_next - σ) · v"]
    MEAN["Calculate Mean<br/>m = mean(dx)"]
    MODULATE["Modulate Variance<br/>dx' = (dx - m) · ω + m"]
    APPLY["Apply Update<br/>x' = x + dx'"]
    
    MODEL_OUT --> COMPUTE_DX
    COMPUTE_DX --> MEAN
    MEAN --> MODULATE
    MODULATE --> APPLY
```

**Implementation:**
The scheduler calculates the update `dx`, finds its mean, and scales the variance by `omega` while preserving the mean. [acestep/schedulers/scheduling_flow_match_euler_discrete.py:327-335]()

**Logistic Rescaling:** In the pipeline, the raw omega value is passed through a logistic function to map it to a specific range (typically 0.9 to 1.1) before being passed to the scheduler. [acestep/schedulers/scheduling_flow_match_euler_discrete.py:285-299]()

**Sources:** [acestep/schedulers/scheduling_flow_match_euler_discrete.py:285-335]()

### Sigma_max for Partial Diffusion

The `sigma_max` parameter enables **partial diffusion** workflows by starting from a partially noised sample rather than pure noise. This is used in the `add_latents_noise` method to prepare noisy latents for tasks like `audio2audio` or `retake`. [acestep/pipeline_ace_step.py:769-807]()

**Sources:** [acestep/pipeline_ace_step.py:769-807]()

---

## Performance Characteristics

### Computational Costs

| Scheduler | Model Evals/Step | Relative Speed | Memory Usage |
|-----------|------------------|----------------|--------------|
| Euler | 1 | 1.0x (baseline) | Baseline |
| Heun | 2 | ~0.5x | Baseline |
| PingPong | 1 | ~1.0x | Baseline |

**Typical Configuration:**
- **Inference steps:** 60
- **Total evaluations:** 60 (Euler/PingPong) or 120 (Heun)

**Sources:** [acestep/pipeline_ace_step.py:874-888](), [acestep/schedulers/scheduling_flow_match_heun_discrete.py:44-62]()

---

## Summary

ACE-Step's diffusion process is built on flow matching principles with three scheduler types:

1. **Euler (Default):** Fast, deterministic, order-1 ODE solver for general use. [acestep/schedulers/scheduling_flow_match_euler_discrete.py:44-62]()
2. **Heun:** Accurate, deterministic, order-2 ODE solver for high-quality results. [acestep/schedulers/scheduling_flow_match_heun_discrete.py:44-62]()
3. **PingPong:** Stochastic, SDE-based solver for creative exploration. [acestep/schedulers/scheduling_flow_match_pingpong.py:44-62]()

Key configuration parameters include:
- `infer_steps` (60): Number of denoising iterations.
- `scheduler_type` ('euler'): Choice of solver.
- `omega_scale` (10.0): Granularity control for detail level.
- `sigma_max` (1.0): Noise level for partial diffusion workflows.
- `shift` (3.0): Timestep distribution shifting.

**Sources:** [acestep/pipeline_ace_step.py:809-1043](), [acestep/schedulers/scheduling_flow_match_euler_discrete.py:1-404](), [acestep/schedulers/scheduling_flow_match_heun_discrete.py:1-365](), [acestep/schedulers/scheduling_flow_match_pingpong.py:1-344]()

---

# Page: Data Flow and Execution Pipeline

# Data Flow and Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/cpu_offload.py](acestep/cpu_offload.py)
- [acestep/data_sampler.py](acestep/data_sampler.py)
- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [colab_inference.ipynb](colab_inference.ipynb)
- [infer.py](infer.py)

</details>



## Purpose and Scope

This document traces the complete data flow through the ACE-Step system from user input to audio output. It provides a detailed view of how data is transformed through the encoding, generation, and decoding phases, with emphasis on the actual function calls, tensor transformations, and execution sequence. For guidance mechanism details, see page 2.3. For scheduler specifics, see page 2.4.

## Three-Phase Execution Architecture

The ACE-Step pipeline executes through three distinct phases, each with specific function calls and tensor transformations.

### Phase Overview Diagram

```mermaid
graph TB
    subgraph "Phase 1: Encoding"
        Input["ACEStepPipeline.__call__"] --> GetText["ACEStepPipeline.get_text_embeddings"]
        Input --> TokenLyrics["ACEStepPipeline.tokenize_lyrics"]
        Input --> InferLatents["ACEStepPipeline.infer_latents"]
        GetText --> TextEmbed["text embeddings<br/>(B, seq_len, 768)"]
        TokenLyrics --> LyricTokens["lyric_token_idx<br/>(B, lyric_len)"]
        InferLatents --> SrcLatents["src_latents<br/>(B, 8, 16, T)"]
    end
    
    subgraph "Phase 2: Generation"
        TextEmbed --> Encode["ACEStepTransformer2DModel.encode"]
        LyricTokens --> Encode
        Encode --> EncHidden["encoder_hidden_states"]
        EncHidden --> DiffLoop["ACEStepPipeline.text2music_diffusion_process"]
        SrcLatents --> DiffLoop
        DiffLoop --> Decode["ACEStepTransformer2DModel.decode"]
        Decode --> Scheduler["FlowMatchEulerDiscreteScheduler.step"]
        Scheduler --> FinalLatents["latents<br/>(B, 8, 16, T)"]
    end
    
    subgraph "Phase 3: Decoding"
        FinalLatents --> L2A["ACEStepPipeline.latents2audio"]
        L2A --> DCAEDec["MusicDCAE.decode"]
        DCAEDec --> SaveWav["ACEStepPipeline.save_wav_file"]
        SaveWav --> AudioOut["audio output<br/>(B, 2, samples)"]
    end
```

**Tensor Shape Legend**:
- `B`: Batch size
- `T`: Temporal dimension (frames)
- `seq_len`: Text sequence length
- `lyric_len`: Lyric token sequence length

**Sources**:
- [acestep/pipeline_ace_step.py:1432-1753]() - Main `__call__` method
- [acestep/pipeline_ace_step.py:331-346]() - `get_text_embeddings`
- [acestep/pipeline_ace_step.py:438-469]() - `tokenize_lyrics`
- [acestep/pipeline_ace_step.py:809-1346]() - `text2music_diffusion_process`
- [acestep/pipeline_ace_step.py:1348-1375]() - `latents2audio`

## Phase 1: Encoding

The encoding phase converts user inputs into tensor representations suitable for the diffusion process.

### Text Encoding Pipeline

```mermaid
flowchart LR
    TextStr["prompt: str"] --> Tokenizer["AutoTokenizer"]
    Tokenizer --> InputIds["input_ids<br/>(B, seq_len)"]
    InputIds --> UMT5["UMT5EncoderModel"]
    UMT5 --> LastHidden["last_hidden_state<br/>(B, seq_len, 768)"]
    UMT5 --> AttMask["attention_mask<br/>(B, seq_len)"]
```

The `get_text_embeddings` method at [acestep/pipeline_ace_step.py:331-346]() performs:
1. Tokenization via `self.text_tokenizer` (AutoTokenizer)
2. Forward pass through `self.text_encoder_model` (UMT5EncoderModel)
3. Returns `last_hidden_state` and `attention_mask` tensors

**Key Parameters**:
- `text_max_length`: Default 256 tokens
- Output dtype: Matches `self.dtype` (bfloat16 or float32)

### Lyric Tokenization Pipeline

```mermaid
flowchart TD
    LyricStr["lyrics: str"] --> Split[Split by newline]
    Split --> Line1["line 1"]
    Split --> Line2["line 2"]
    Split --> LineN["line N"]
    
    Line1 --> GetLang1["ACEStepPipeline.get_lang"]
    Line2 --> GetLang2["ACEStepPipeline.get_lang"]
    LineN --> GetLangN["ACEStepPipeline.get_lang"]
    
    GetLang1 --> LangMap1["SUPPORT_LANGUAGES<br/>mapping"]
    GetLang2 --> LangMap2["SUPPORT_LANGUAGES<br/>mapping"]
    GetLangN --> LangMapN["SUPPORT_LANGUAGES<br/>mapping"]
    
    LangMap1 --> Encode1["VoiceBpeTokenizer.encode"]
    LangMap2 --> Encode2["VoiceBpeTokenizer.encode"]
    LangMapN --> Encode3["VoiceBpeTokenizer.encode"]
    
    Encode1 --> Concat[Concatenate tokens]
    Encode2 --> Concat
    Encode3 --> Concat
    
    Concat --> Output["lyric_token_idx<br/>(B, lyric_len)"]
```

The `tokenize_lyrics` method at [acestep/pipeline_ace_step.py:438-469]() performs:
1. Line-by-line processing with `\n` as delimiter
2. Per-line language detection via `self.get_lang()` [acestep/pipeline_ace_step.py:426-436]()
3. Language-specific encoding via `self.lyric_tokenizer.encode(line, lang)`
4. Special handling for structure markers (e.g., `[Verse]`, `[Chorus]`)
5. Token concatenation with separator token `[2]` between lines

**Supported Languages**: Defined in `SUPPORT_LANGUAGES` dict at [acestep/pipeline_ace_step.py:60-78](), including `zh`, `ja`, `ko`, `en`, etc.

### Audio Encoding (For Editing Tasks)

```mermaid
flowchart LR
    AudioPath["src_audio_path: str"] --> Load["MusicDCAE.load_audio"]
    Load --> Waveform["audio tensor<br/>(1, 2, samples)"]
    Waveform --> Encode["MusicDCAE.encode"]
    Encode --> Latents["src_latents<br/>(1, 8, 16, T)"]
```

The `infer_latents` method at [acestep/pipeline_ace_step.py:1405-1413]() encodes audio to latent space for editing operations. The temporal dimension `T` is calculated based on the sample rate and DCAE downsampling factor.

**Sources**:
- [acestep/pipeline_ace_step.py:331-346]() - Text embedding generation
- [acestep/pipeline_ace_step.py:438-469]() - Lyric tokenization
- [acestep/pipeline_ace_step.py:426-436]() - Language detection
- [acestep/pipeline_ace_step.py:60-78]() - Language support mapping
- [acestep/pipeline_ace_step.py:1405-1413]() - Audio encoding

## Phase 2: Generation - Diffusion Loop

The generation phase consists of two sub-phases: transformer encoding and iterative diffusion.

### Transformer Encoding Sub-Phase

Before entering the diffusion loop, conditioning signals are pre-encoded:

```mermaid
flowchart TB
    EncInput1["encoder_text_hidden_states<br/>(B, seq_len, 768)"]
    EncInput2["text_attention_mask<br/>(B, seq_len)"]
    EncInput3["speaker_embeds<br/>(B, 512)"]
    EncInput4["lyric_token_idx<br/>(B, lyric_len)"]
    EncInput5["lyric_mask<br/>(B, lyric_len)"]
    
    EncInput1 --> Encode["ACEStepTransformer2DModel.encode"]
    EncInput2 --> Encode
    EncInput3 --> Encode
    EncInput4 --> Encode
    EncInput5 --> Encode
    
    Encode --> EncHidden["encoder_hidden_states<br/>(B, hidden_dim, T_enc)"]
    Encode --> EncMask["encoder_hidden_mask<br/>(B, T_enc)"]
```

The `encode` method at [acestep/models/ace_step_transformer.py:658-707]() (referenced via pipeline) concatenates text embeddings with lyric encoder outputs.

**Key Steps**:
1. Lyric tokens → `lyric_encoder` → lyric embeddings
2. Concatenate: `[text_embeddings | lyric_embeddings]`
3. Add speaker embeddings via broadcasted addition
4. Return combined `encoder_hidden_states`

### Diffusion Loop Execution

```mermaid
flowchart TD
    Init["Initialize target_latents<br/>randn_tensor((B,8,16,T))"] --> GetTimesteps["retrieve_timesteps"]
    GetTimesteps --> Timesteps["timesteps: Tensor<br/>(num_inference_steps,)"]
    
    Timesteps --> Loop["for i, t in enumerate(timesteps)"]
    
    Loop --> CheckGuidance{"i in<br/>[start_idx, end_idx)?"}
    
    CheckGuidance -->|Yes| CFGBranch["Classifier-Free Guidance"]
    CheckGuidance -->|No| NoCFGBranch["No Guidance"]
    
    CFGBranch --> TransDecode1["ACEStepTransformer2DModel.decode<br/>with encoder_hidden_states"]
    CFGBranch --> TransDecode2["ACEStepTransformer2DModel.decode<br/>with encoder_hidden_states_null"]
    
    TransDecode1 --> NoiseCond["noise_pred_with_cond"]
    TransDecode2 --> NoiseUncond["noise_pred_uncond"]
    
    NoiseCond --> Guidance{cfg_type?}
    NoiseUncond --> Guidance
    
    Guidance -->|apg| APG["apg_forward"]
    Guidance -->|cfg| CFG["cfg_forward"]
    Guidance -->|cfg_star| CFGStar["cfg_zero_star"]
    
    APG --> NoisePred["noise_pred"]
    CFG --> NoisePred
    CFGStar --> NoisePred
    
    NoCFGBranch --> TransDecode3["ACEStepTransformer2DModel.decode<br/>with encoder_hidden_states"]
    TransDecode3 --> NoisePred
    
    NoisePred --> Step["FlowMatchEulerDiscreteScheduler.step"]
    Step --> Update["target_latents = prev_sample"]
    
    Update --> Loop
    
    Loop -->|Done| Output["final target_latents<br/>(B, 8, 16, T)"]
```

**Function Call Sequence** at [acestep/pipeline_ace_step.py:1187-1335]():

| Step | Function | Input | Output |
|------|----------|-------|--------|
| 1 | `retrieve_timesteps()` | `scheduler, infer_steps` | `timesteps` tensor |
| 2 | `ace_step_transformer.decode()` | `latents, encoder_hidden_states, timestep` | `noise_pred` |
| 3 | `apg_forward()` or `cfg_forward()` | `noise_pred_cond, noise_pred_uncond` | Guided `noise_pred` |
| 4 | `scheduler.step()` | `noise_pred, timestep, sample` | `prev_sample` |

**Guidance Interval Logic** at [acestep/pipeline_ace_step.py:1070-1074]():
```python
start_idx = int(num_inference_steps * ((1 - guidance_interval) / 2))
end_idx = int(num_inference_steps * (guidance_interval / 2 + 0.5))
```
Only timesteps in `[start_idx, end_idx)` apply classifier-free guidance.

**Sources**:
- [acestep/pipeline_ace_step.py:809-1346]() - `text2music_diffusion_process`
- [acestep/pipeline_ace_step.py:1101-1133]() - Encoder hidden states preparation
- [acestep/pipeline_ace_step.py:1187-1335]() - Main diffusion loop
- [acestep/pipeline_ace_step.py:1222-1229]() - Conditional forward pass
- [acestep/pipeline_ace_step.py:1258-1265]() - Unconditional forward pass
- [acestep/pipeline_ace_step.py:1279-1300]() - Guidance application
- [acestep/pipeline_ace_step.py:1328-1335]() - Scheduler step

## Phase 3: Decoding - Latents to Audio

The final phase converts latent representations back to audio waveforms.

### DCAE Decoding Pipeline

```mermaid
flowchart TD
    Latents["target_latents<br/>(B, 8, 16, T)"] --> CheckDuration{duration > 48s?}
    
    CheckDuration -->|Yes| Overlap["MusicDCAE.decode_overlap"]
    CheckDuration -->|No| Standard["MusicDCAE.decode"]
    
    Overlap --> MelSpec1["mel_spectrogram<br/>(B, mel_bins, mel_T)"]
    Standard --> MelSpec2["mel_spectrogram<br/>(B, mel_bins, mel_T)"]
    
    MelSpec1 --> Vocoder1[HiFiGAN vocoder]
    MelSpec2 --> Vocoder2[HiFiGAN vocoder]
    
    Vocoder1 --> Waveform["pred_wavs<br/>(B, 2, samples)"]
    Vocoder2 --> Waveform
    
    Waveform --> SaveLoop["for i in range(B)"]
    SaveLoop --> SaveWav["ACEStepPipeline.save_wav_file"]
    SaveWav --> OutputPath["output audio paths"]
```

The `latents2audio` method at [acestep/pipeline_ace_step.py:1348-1375]() handles decoding:

**Overlapped Decoding** (for long audio > 48s):
- Enabled via `self.overlapped_decode` flag [acestep/pipeline_ace_step.py:140]().
- Uses `music_dcae.decode_overlap()` to avoid artifacts [acestep/pipeline_ace_step.py:1363]().
- Processes audio in overlapping chunks with cross-fading.

**Standard Decoding**:
- Single pass through `music_dcae.decode()` [acestep/pipeline_ace_step.py:1368]().
- Faster for shorter durations.

**Audio Saving** at [acestep/pipeline_ace_step.py:1377-1403]():
- Supports `wav` and `ogg` formats.
- Uses `torchaudio.save()` with appropriate backend.
- Sample rate: 48000 Hz (stereo).

**Sources**:
- [acestep/pipeline_ace_step.py:1348-1375]() - `latents2audio` method
- [acestep/pipeline_ace_step.py:1362-1364]() - Overlapped decode conditional
- [acestep/pipeline_ace_step.py:1377-1403]() - `save_wav_file` method

## Task-Specific Data Flows

Different task types modify the initialization and processing of latents before entering the diffusion loop.

### Task Routing Logic

```mermaid
flowchart TD
    Call["ACEStepPipeline.__call__"] --> TaskCheck{task parameter}
    
    TaskCheck -->|text2music| T2M[Initialize random latents]
    TaskCheck -->|retake| Retake["add_retake_noise=True<br/>repaint_start=0<br/>repaint_end=duration"]
    TaskCheck -->|repaint| Repaint["add_retake_noise=True<br/>user-specified bounds"]
    TaskCheck -->|edit| Edit["ACEStepPipeline.flowedit_diffusion_process"]
    TaskCheck -->|extend| Extend["add_retake_noise=True<br/>negative/overflow bounds"]
    TaskCheck -->|audio2audio| A2A["ACEStepPipeline.add_latents_noise"]
    
    T2M --> Diff["ACEStepPipeline.text2music_diffusion_process"]
    Retake --> Diff
    Repaint --> Diff
    Extend --> Diff
    A2A --> Diff
    
    Edit --> EditDiff["ACEStepPipeline.flowedit_diffusion_process"]
    
    Diff --> Output["ACEStepPipeline.latents2audio"]
    EditDiff --> Output
```

**Sources**:
- [acestep/pipeline_ace_step.py:1542-1559]() - Task determination logic
- [acestep/pipeline_ace_step.py:1544-1546]() - Retake setup
- [acestep/pipeline_ace_step.py:1476-1477]() - Audio2audio routing

### Retake/Repaint Data Flow

**Noise Mixing Formula** at [acestep/pipeline_ace_step.py:938-965]():
```python
retake_variance = torch.tensor(retake_variance * math.pi / 2)
target_latents = (torch.cos(retake_variance) * target_latents + 
                  torch.sin(retake_variance) * retake_latents)
```

**Repaint Masking** at [acestep/pipeline_ace_step.py:1313-1326]():
```mermaid
flowchart LR
    RepaintMask["repaint_mask<br/>(B,8,16,T)"] --> Blend[torch.where]
    NewLatents["diffused latents"] --> Blend
    OldLatents["zt_src from x0"] --> Blend
    Blend --> Output["preserves unmasked regions"]
```

For each timestep in repaint mode:
1. Diffuse only the masked region.
2. Blend with source latents: `torch.where(mask == 1.0, new, old)`.
3. Ensures temporal coherence at boundaries.

### Extend Data Flow

**Padding Logic** at [acestep/pipeline_ace_step.py:981-1053]():

| Extend Direction | Padding | `repaint_start` | `repaint_end` |
|------------------|---------|-----------------|---------------|
| Left | `F.pad(latents, (left_pad, 0))` | `< 0` | `= src_length` |
| Right | `F.pad(latents, (0, right_pad))` | `= 0` | `> src_length` |

**Maximum Length Handling**:
- Clip to `max_infer_frame_length` frames [acestep/pipeline_ace_step.py:890]().
- Store overflow sections in `to_left_pad_gt_latents` / `to_right_pad_gt_latents`.
- Concatenate back after diffusion at [acestep/pipeline_ace_step.py:1337-1345]().

**Sources**:
- [acestep/pipeline_ace_step.py:938-965]() - Retake noise mixing
- [acestep/pipeline_ace_step.py:966-1053]() - Repaint/extend mask construction
- [acestep/pipeline_ace_step.py:1313-1326]() - Repaint blending during diffusion
- [acestep/pipeline_ace_step.py:1337-1345]() - Extend concatenation

### Edit (FlowEdit) Data Flow

The `flowedit_diffusion_process` at [acestep/pipeline_ace_step.py:565-767]() uses a different algorithm than standard diffusion.

```mermaid
flowchart TD
    SrcLatents["src_latents (x_src)"] --> Clone[zt_edit = x_src.clone]
    SrcText["source text embeddings"] --> EncSrc[Encode source]
    TgtText["target text embeddings"] --> EncTgt[Encode target]
    
    Clone --> Loop["for i, t in timesteps"]
    EncSrc --> Loop
    EncTgt --> Loop
    
    Loop --> Check{i < n_min?}
    Check -->|Yes| Skip[continue]
    Skip --> Loop
    
    Check -->|No| Check2{i < n_max?}
    
    Check2 -->|Yes| FlowEdit["FlowEdit phase"]
    Check2 -->|No| Standard["Standard diffusion"]
    
    FlowEdit --> AddNoise["zt_src = (1-t)*x_src + t*noise"]
    AddNoise --> Offset["zt_tar = zt_edit + zt_src - x_src"]
    Offset --> CalcV["ACEStepPipeline.calc_v"]
    CalcV --> VDelta["V_delta = Vt_tar - Vt_src"]
    VDelta --> PropODE["zt_edit += (t_im1 - t_i) * V_delta"]
    PropODE --> Loop
    
    Standard --> CalcVTar["calc_v with xt_tar"]
    CalcVTar --> PropStd["xt_tar += (t_im1 - t_i) * Vt_tar"]
    PropStd --> Loop
    
    Loop -->|Done| OutputLatents["edited latents"]
```

**Velocity Calculation** at [acestep/pipeline_ace_step.py:687-707]():
The `calc_v` method [acestep/pipeline_ace_step.py:471-563]() computes both source and target velocities.

**Sources**:
- [acestep/pipeline_ace_step.py:565-767]() - `flowedit_diffusion_process`
- [acestep/pipeline_ace_step.py:471-563]() - `calc_v` method
- [acestep/pipeline_ace_step.py:660-707]() - FlowEdit phase iteration

### Audio2Audio Data Flow

**Strength-Based Noising** at [acestep/pipeline_ace_step.py:1055-1065]():
```mermaid
flowchart LR
    RefAudio["ref_audio_input"] --> Encode["ACEStepPipeline.infer_latents"]
    Encode --> RefLatents["ref_latents"]
    RefLatents --> AddNoise["ACEStepPipeline.add_latents_noise"]
    Strength["ref_audio_strength"] --> AddNoise
    AddNoise --> NoisyRef["noisy ref_latents<br/>sigma_max = 1 - strength"]
    NoisyRef --> Diff["ACEStepPipeline.text2music_diffusion_process"]
```

The `add_latents_noise` method at [acestep/pipeline_ace_step.py:769-807]():
1. Creates scheduler with `sigma_max = (1 - ref_audio_strength)`.
2. Computes noisy latents: `noisy = ref_latents * (1 - sigma_max) + noise * sigma_max`.
3. Higher `ref_audio_strength` → less noise → more faithful to reference.

**Sources**:
- [acestep/pipeline_ace_step.py:1055-1065]() - Audio2audio initialization
- [acestep/pipeline_ace_step.py:769-807]() - `add_latents_noise` method

## Memory and Performance Considerations

### GPU Memory Allocation

Typical VRAM usage during generation:

| Component | Memory | Notes |
|-----------|--------|-------|
| `ace_step_transformer` | ~7 GB | 3.5B parameters in bfloat16 [acestep/pipeline_ace_step.py:189]() |
| `text_encoder_model` | ~1 GB | UMT5-base 220M parameters [acestep/pipeline_ace_step.py:205]() |
| `music_dcae` | ~1 GB | Encoder + Decoder + Vocoder [acestep/pipeline_ace_step.py:214]() |
| Activations | ~2 GB | Latents + intermediate states |
| **Total** | ~11 GB | With `torch_compile` |

**CPU Offload Mode**:
- Enabled via `cpu_offload=True` flag [acestep/pipeline_ace_step.py:103]().
- Uses `CpuOffloader` class [acestep/cpu_offload.py:6-23]().
- Moves models to GPU only during forward pass via `cpu_offload` decorator [acestep/cpu_offload.py:27-43]().

**Memory Cleanup** at [acestep/pipeline_ace_step.py:142-156]():
```python
def cleanup_memory(self):
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    import gc
    gc.collect()
```

**Sources**:
- [acestep/pipeline_ace_step.py:142-156]() - Memory cleanup
- [acestep/cpu_offload.py:27-43]() - CPU offload decorator
- [acestep/pipeline_ace_step.py:189-215]() - Model initialization and memory residency

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/models/ace_step_transformer.py](acestep/models/ace_step_transformer.py)
- [acestep/models/config.json](acestep/models/config.json)
- [acestep/models/lyrics_utils/lyric_encoder.py](acestep/models/lyrics_utils/lyric_encoder.py)
- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)

</details>



This page provides an overview of the three core neural network components that power ACE-Step's music generation capabilities. For detailed documentation of individual components, see [ACEStepTransformer2DModel](#3.1), [Music DCAE](#3.2), and [Text and Lyric Processing](#3.3). For information about how these components are orchestrated during generation, see [Pipeline Architecture and Components](#2.1).

## Component Architecture

ACE-Step's architecture separates music generation into three specialized neural network components that operate in different representation spaces:

```mermaid
graph TB
    subgraph "Input Space"
        TEXT["Text Prompt<br/>(String)"]
        LYRICS["Lyrics<br/>(Multilingual String)"]
        SPEAKER["Speaker ID<br/>(Integer)"]
        AUDIO_IN["Audio Input<br/>(48kHz Stereo)"]
    end
    
    subgraph "Encoding Components"
        UMT5["UMT5EncoderModel<br/>acestep/pipeline_ace_step.py:221-230"]
        TOKENIZER["VoiceBpeTokenizer<br/>acestep/pipeline_ace_step.py:219"]
        DCAE_ENC["DCAE Encoder<br/>MusicDCAE.encode()"]
    end
    
    subgraph "Core Generation"
        TRANSFORMER["ACEStepTransformer2DModel<br/>24-28 Layers<br/>acestep/models/ace_step_transformer.py:206-208"]
    end
    
    subgraph "Decoding Components"
        DCAE_DEC["DCAE Decoder<br/>MusicDCAE.decode()"]
        VOCODER["ADaMoSHiFiGANV1<br/>music_dcae/music_vocoder.py:492-493"]
    end
    
    subgraph "Latent Space"
        LATENTS["Latent Tensors<br/>N x 8 x 16 x T<br/>44100Hz / 512 / 8"]
    end
    
    subgraph "Output Space"
        MEL["Mel Spectrograms<br/>128 Bands"]
        AUDIO_OUT["Audio Output<br/>(48kHz Stereo)"]
    end
    
    TEXT --> UMT5
    LYRICS --> TOKENIZER
    SPEAKER --> TRANSFORMER
    AUDIO_IN --> DCAE_ENC
    
    UMT5 --> TRANSFORMER
    TOKENIZER --> TRANSFORMER
    DCAE_ENC --> LATENTS
    
    LATENTS --> TRANSFORMER
    TRANSFORMER --> LATENTS
    
    LATENTS --> DCAE_DEC
    DCAE_DEC --> MEL
    MEL --> VOCODER
    VOCODER --> AUDIO_OUT
```

**Sources:** [acestep/pipeline_ace_step.py:95-237](), [acestep/models/ace_step_transformer.py:206-327](), [acestep/music_dcae/music_dcae_pipeline.py:30-61]()

## Component Initialization

The three core components are loaded during pipeline initialization in `ACEStepPipeline.__init__()` and configured via the `load_checkpoint()` method:

```mermaid
sequenceDiagram
    participant INIT as ACEStepPipeline.__init__
    participant LOAD as load_checkpoint
    participant HF as Hugging Face Hub
    participant DCAE as MusicDCAE
    participant TRANS as ACEStepTransformer2DModel
    participant TEXT as UMT5EncoderModel
    
    INIT->>LOAD: checkpoint_dir
    LOAD->>HF: snapshot_download(REPO_ID)
    HF-->>LOAD: checkpoint paths
    
    LOAD->>TRANS: from_pretrained(ace_step_transformer/)
    TRANS-->>LOAD: transformer instance
    
    LOAD->>DCAE: __init__(dcae_checkpoint_path, vocoder_checkpoint_path)
    DCAE-->>LOAD: dcae instance
    
    LOAD->>TEXT: from_pretrained(umt5-base/)
    TEXT-->>LOAD: text_encoder instance
    
    LOAD->>INIT: self.ace_step_transformer, self.music_dcae, self.text_encoder_model
```

**Sources:** [acestep/pipeline_ace_step.py:182-237]()

### Checkpoint Structure

The model checkpoints are organized in the following directory structure downloaded from Hugging Face Hub (`ACE-Step/ACE-Step-v1-3.5B`):

| Directory | Component | Size | Format |
|-----------|-----------|------|--------|
| `ace_step_transformer/` | ACEStepTransformer2DModel | ~3.5B params | Diffusers format |
| `music_dcae_f8c8/` | DCAE Encoder/Decoder | ~100M params | Diffusers AutoencoderDC |
| `music_vocoder/` | ADaMoSHiFiGANV1 | ~50M params | Diffusers format |
| `umt5-base/` | UMT5EncoderModel | ~250M params | Transformers format |

**Sources:** [acestep/pipeline_ace_step.py:89-90](), [acestep/pipeline_ace_step.py:157-180](), [acestep/models/config.json:1-23]()

## Data Flow Through Components

### Forward Pass (Inference)

The following sequence diagram illustrates how data flows through the three components during a single diffusion step:

```mermaid
sequenceDiagram
    participant USER as User Input
    participant PIPE as ACEStepPipeline
    participant TEXT_ENC as text_encoder_model
    participant LYRIC_TOK as lyric_tokenizer
    participant TRANS as ace_step_transformer
    participant DCAE as music_dcae
    participant VOC as vocoder
    
    USER->>PIPE: prompt, lyrics, duration
    
    PIPE->>TEXT_ENC: get_text_embeddings(prompt)
    TEXT_ENC-->>PIPE: encoder_text_hidden_states (N x T x 768)
    
    PIPE->>LYRIC_TOK: tokenize_lyrics(lyrics)
    LYRIC_TOK-->>PIPE: lyric_token_ids (N x T)
    
    loop Diffusion Steps (60 iterations)
        PIPE->>TRANS: forward(latents, timestep, text_embeds, lyric_tokens)
        TRANS-->>PIPE: noise_prediction (N x 8 x 16 x T)
        PIPE->>PIPE: scheduler.step(noise_pred)
    end
    
    PIPE->>DCAE: decode(latents)
    DCAE->>DCAE: dcae.decoder(latents)
    DCAE->>VOC: vocoder.decode(mel)
    VOC-->>DCAE: waveform (N x 2 x Samples)
    DCAE-->>PIPE: sr=44100, pred_wavs
    
    PIPE-->>USER: audio files
```

**Sources:** [acestep/pipeline_ace_step.py:811-927](), [acestep/models/ace_step_transformer.py:528-568](), [acestep/music_dcae/music_dcae_pipeline.py:114-144]()

### Encoding Phase

The encoding phase converts raw inputs into latent representations:

| Component | Input | Output | Shape Transformation |
|-----------|-------|--------|---------------------|
| `UMT5EncoderModel` | Text string | Text embeddings | `str` → `(N, T_text, 768)` |
| `VoiceBpeTokenizer` | Lyrics string | Token IDs | `str` → `(N, T_lyric)` |
| `ConformerEncoder` | Lyric tokens | Lyric embeddings | `(N, T_lyric)` → `(N, T_lyric, 1024)` |
| `MusicDCAE.encode()` | Audio waveform | Latent tensor | `(N, 2, 48000*T)` → `(N, 8, 16, T*44100/512/8)` |

**Sources:** [acestep/pipeline_ace_step.py:331-346](), [acestep/pipeline_ace_step.py:438-469](), [acestep/music_dcae/music_dcae_pipeline.py:76-112](), [acestep/models/ace_step_transformer.py:363-374]()

## Component Specifications

### ACEStepTransformer2DModel

The transformer operates in latent space and performs noise prediction for the diffusion process.

**Architecture:**
- **Layers:** 24-28 `LinearTransformerBlock` layers [acestep/models/config.json:5]()
- **Attention heads:** 20-24 [acestep/models/config.json:8]()
- **Hidden dimension:** 1536-2560 [acestep/models/config.json:6]()
- **Attention head dimension:** 128 [acestep/models/config.json:7]()
- **Position encoding:** `Qwen2RotaryEmbedding` (RoPE) [acestep/models/ace_step_transformer.py:47-91]()
- **Patch size:** 16×1 (height × width) [acestep/models/config.json:18]()
- **Total parameters:** ~3.5 billion

**Key Components:**
- `PatchEmbed`: Converts latents to patches via early convolutions [acestep/models/ace_step_transformer.py:153-197]()
- `LinearTransformerBlock`: Self-attention + cross-attention + feed-forward [acestep/models/attention.py:1]()
- `T2IFinalLayer`: Unpatchifies output back to latent space [acestep/models/ace_step_transformer.py:93-151]()
- `ConformerEncoder`: Lyric encoding with multi-head attention [acestep/models/lyrics_utils/lyric_encoder.py:902-1018]()
- **SSL projection heads**: 2 projectors for MERT and mHuBERT [acestep/models/config.json:16]()

**Sources:** [acestep/models/ace_step_transformer.py:206-327](), [acestep/models/config.json:1-23]()

### MusicDCAE

The Deep Compression AutoEncoder handles bidirectional conversion between audio and latent representations.

**Architecture:**
- **Encoder:** `AutoencoderDC` from diffusers [acestep/music_dcae/music_dcae_pipeline.py:40]()
- **Decoder:** `AutoencoderDC` decoder [acestep/music_dcae/music_dcae_pipeline.py:121]()
- **Vocoder:** `ADaMoSHiFiGANV1` (ConvNeXt backbone + HiFiGAN generator) [acestep/music_dcae/music_vocoder.py:492-493]()
- **Compression ratio:** 8× temporal (512 audio samples → 1 latent frame) [acestep/music_dcae/music_dcae_pipeline.py:58]()
- **Latent channels:** 8 [acestep/models/config.json:4]()
- **Scale factor:** 0.1786 [acestep/music_dcae/music_dcae_pipeline.py:59]()
- **Shift factor:** -1.9091 [acestep/music_dcae/music_dcae_pipeline.py:60]()

**Audio Specifications:**
- **Input sample rate:** 48kHz (configurable via `source_sample_rate`) [acestep/music_dcae/music_dcae_pipeline.py:44]()
- **Internal sample rate:** 44.1kHz [acestep/music_dcae/music_dcae_pipeline.py:46]()
- **Mel bands:** 128
- **FFT parameters:** n_fft=2048, hop_length=512, win_length=2048

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:30-145](), [acestep/music_dcae/music_vocoder.py:492-572]()

### Text and Lyric Processing

Text and lyric encoding uses separate specialized models:

**UMT5 Text Encoder:**
- **Model:** `UMT5EncoderModel` (T5-style encoder-only) [acestep/pipeline_ace_step.py:221]()
- **Output dimension:** 768 [acestep/models/config.json:14]()
- **Max sequence length:** 256 tokens (configurable)
- **Purpose:** Encodes genre, style, BPM, and other textual prompts

**Lyric Tokenizer:**
- **Class:** `VoiceBpeTokenizer` [acestep/pipeline_ace_step.py:219]()
- **Supported languages:** 17 languages including Chinese, Japanese, Korean, English
- **Vocabulary size:** 6,693 tokens [acestep/models/config.json:21]()

**Lyric Encoder:**
- **Architecture:** `ConformerEncoder` (self-attention + convolution modules) [acestep/models/lyrics_utils/lyric_encoder.py:902]()
- **Hidden size:** 1024 [acestep/models/config.json:22]()
- **Features:** Relative positional encoding, feed-forward networks, convolution modules [acestep/models/lyrics_utils/lyric_encoder.py:7-179]()

**Sources:** [acestep/pipeline_ace_step.py:221-236](), [acestep/models/ace_step_transformer.py:288-293](), [acestep/models/lyrics_utils/lyric_encoder.py:902-1018](), [acestep/models/config.json:21-22]()

## Latent Space Representation

The latent space serves as the common representation where the diffusion process occurs:

```mermaid
graph LR
    subgraph "Audio Space"
        A1["48kHz Stereo<br/>N x 2 x 48000*T"]
        A2["44.1kHz Stereo<br/>N x 2 x 44100*T"]
    end
    
    subgraph "Mel Space"
        M["Mel Spectrogram<br/>N x 2 x 128 x (44100*T/512)"]
    end
    
    subgraph "Latent Space"
        L["Latent Tensor<br/>N x 8 x 16 x (44100*T/512/8)"]
    end
    
    A1 -->|"Resample"| A2
    A2 -->|"mel_transform"| M
    M -->|"dcae.encoder"| L
    
    L -->|"dcae.decoder"| M
    M -->|"vocoder.decode"| A2
    A2 -->|"Resample"| A1
```

**Latent Properties:**
- **Temporal compression:** 1 latent frame = 512 audio samples = 11.6ms @ 44.1kHz [acestep/music_dcae/music_dcae_pipeline.py:58]()
- **Channel count:** 8 independent channels [acestep/models/config.json:4]()
- **Height:** Fixed at 16 (after 16×1 patching becomes 1) [acestep/models/config.json:19]()
- **Width:** Variable based on duration (e.g., 30s audio → ~700 frames)
- **Normalization:** `(latents - shift_factor) * scale_factor` [acestep/music_dcae/music_dcae_pipeline.py:111]()

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:59-112](), [acestep/models/config.json:4-20]()

## Memory and Performance Characteristics

The three components have different memory and computational requirements:

| Component | VRAM Usage | Compute Intensity | Bottleneck |
|-----------|-----------|-------------------|------------|
| `text_encoder_model` | ~500 MB | Low (single forward pass) | I/O |
| `ace_step_transformer` | ~7-14 GB | Very High (60× forward passes) | Attention computation |
| `music_dcae` (encoder) | ~500 MB | Medium (single forward pass) | Convolution |
| `music_dcae` (decoder) | ~500 MB | Medium (single forward pass) | Convolution |
| `vocoder` | ~200 MB | Medium (single forward pass) | Convolution |

**Optimization Strategies:**
- **CPU Offloading:** Components can be moved to CPU when not in use via pipeline configuration [acestep/pipeline_ace_step.py:137-140]()
- **Torch Compile:** All three components support `torch.compile()` for speedup [acestep/pipeline_ace_step.py:201-214]()
- **Overlapped Decoding:** DCAE/vocoder can process long audio in overlapping windows [acestep/music_dcae/music_dcae_pipeline.py:146-353]()

**Sources:** [acestep/pipeline_ace_step.py:137-140](), [acestep/pipeline_ace_step.py:201-214](), [acestep/music_dcae/music_dcae_pipeline.py:146-353]()

## Model Loading and Device Management

Components are loaded with device and dtype management:

```mermaid
graph TB
    INIT["ACEStepPipeline.__init__<br/>device_id, dtype, cpu_offload"]
    
    LOAD["load_checkpoint()"]
    
    subgraph "Device Placement"
        CPU_OFF{"cpu_offload?"}
        DEVICE_TRANS["transformer.to(device/cpu)"]
        DEVICE_DCAE["music_dcae.to(device/cpu)"]
        DEVICE_TEXT["text_encoder.to(device/cpu)"]
    end
    
    subgraph "Compilation"
        COMPILE{"torch_compile?"}
        COMP_TRANS["torch.compile(transformer)"]
        COMP_DCAE["torch.compile(music_dcae)"]
        COMP_TEXT["torch.compile(text_encoder)"]
    end
    
    INIT --> LOAD
    LOAD --> CPU_OFF
    
    CPU_OFF -->|"True"| DEVICE_TRANS
    CPU_OFF -->|"False"| DEVICE_TRANS
    CPU_OFF -->|"True"| DEVICE_DCAE
    CPU_OFF -->|"False"| DEVICE_DCAE
    CPU_OFF -->|"True"| DEVICE_TEXT
    CPU_OFF -->|"False"| DEVICE_TEXT
    
    DEVICE_TRANS --> COMPILE
    DEVICE_DCAE --> COMPILE
    DEVICE_TEXT --> COMPILE
    
    COMPILE -->|"True"| COMP_TRANS
    COMPILE -->|"True"| COMP_DCAE
    COMPILE -->|"True"| COMP_TEXT
    
    COMP_TRANS --> READY["Components Ready"]
    COMP_DCAE --> READY
    COMP_TEXT --> READY
```

**Dtype Selection:**
- Default: `bfloat16` (best balance of precision and memory) [acestep/pipeline_ace_step.py:100-105]()
- Override: `ACE_PIPELINE_DTYPE` environment variable [acestep/pipeline_ace_step.py:102]()

**Sources:** [acestep/pipeline_ace_step.py:95-140](), [acestep/pipeline_ace_step.py:182-237]()

---

# Page: ACEStepTransformer2DModel

# ACEStepTransformer2DModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/models/ace_step_transformer.py](acestep/models/ace_step_transformer.py)
- [acestep/models/attention.py](acestep/models/attention.py)
- [acestep/models/customer_attention_processor.py](acestep/models/customer_attention_processor.py)
- [acestep/models/lyrics_utils/lyric_encoder.py](acestep/models/lyrics_utils/lyric_encoder.py)
- [acestep/models/lyrics_utils/lyric_normalizer.py](acestep/models/lyrics_utils/lyric_normalizer.py)

</details>



## Purpose and Scope

The `ACEStepTransformer2DModel` is the core transformer architecture used in the ACE-Step music generation system. It serves as the central diffusion model that processes conditional inputs (text, lyrics, speaker information) and generates audio latent representations. This document covers the model's architecture, components, data flow, and integration with the overall ACE-Step pipeline.

## Overview

`ACEStepTransformer2DModel` is a specialized 2D transformer designed for music generation. It processes musical representations in a 2D latent space, controlled by text prompts, lyrical content, and speaker characteristics. The model implements a diffusion-based approach, iteratively denoising a latent representation to generate high-quality music content.

```mermaid
flowchart TB
    subgraph "ACEStepTransformer2DModel [acestep/models/ace_step_transformer.py]"
        input["Input Latents"] --> patch["PatchEmbed"]
        patch --> transformer["LinearTransformerBlock (x28)"]
        transformer --> final["T2IFinalLayer"]
        final --> output["Output Latents"]
        
        cond["Conditional Inputs"] --> enc["encode()"]
        enc --> transformer
        
        time["Timestep"] --> temb["TimestepEmbedding"]
        temb --> transformer
        temb --> final
    end
    
    output --> dcae["Music DCAE Decoder"]
    dcae --> audio["Generated Audio"]
```

Sources: [acestep/models/ace_step_transformer.py:156-475]()

## Model Architecture

`ACEStepTransformer2DModel` follows the diffusers library pattern of model design, inheriting from `ModelMixin`, `ConfigMixin`, `PeftAdapterMixin`, and `FromOriginalModelMixin` [acestep/models/ace_step_transformer.py:156-156](). This enables the model to work with the diffusion pipeline, support configuration management, and allow for parameter-efficient fine-tuning.

### Core Components

```mermaid
classDiagram
    class ACEStepTransformer2DModel {
        +transformer_blocks[28]
        +time_proj
        +timestep_embedder
        +speaker_embedder
        +genre_embedder
        +lyric_embs
        +lyric_encoder
        +projectors[]
        +proj_in
        +final_layer
        +encode()
        +decode()
        +forward()
    }
    
    class LinearTransformerBlock {
        +attn: Attention
        +cross_attn: Attention
        +ff: GLUMBConv
        +forward()
    }
    
    class PatchEmbed {
        +early_conv_layers
        +forward()
    }
    
    class T2IFinalLayer {
        +norm_final
        +linear
        +unpatchfy()
        +forward()
    }
    
    class LyricEncoder {
        +ConformerEncoder
        +forward()
    }
    
    ACEStepTransformer2DModel --> "28" LinearTransformerBlock
    ACEStepTransformer2DModel --> PatchEmbed
    ACEStepTransformer2DModel --> T2IFinalLayer
    ACEStepTransformer2DModel --> LyricEncoder
```

Sources: [acestep/models/ace_step_transformer.py:156-156](), [acestep/models/ace_step_transformer.py:205-217](), [acestep/models/ace_step_transformer.py:153-197](), [acestep/models/ace_step_transformer.py:93-151](), [acestep/models/ace_step_transformer.py:29-29]()

### Key Model Parameters

The model is built with numerous configurable parameters that determine its size and capacity [acestep/models/ace_step_transformer.py:160-181]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `in_channels` | 8 | Number of input channels for the latent representation |
| `num_layers` | 28 | Number of transformer blocks in the model |
| `num_attention_heads` | 24 | Number of attention heads in multi-head attention |
| `attention_head_dim` | 64 | Dimension of each attention head |
| `mlp_ratio` | 4.0 | Ratio for determining MLP layer dimensions |
| `patch_size` | [16, 1] | Size of patches for tokenizing 2D inputs |
| `max_position` | 32768 | Maximum sequence length for positional encoding |
| `rope_theta` | 1000000.0 | Base value for rotary position embeddings |

Sources: [acestep/models/ace_step_transformer.py:160-181]()

## Data Flow

The model's data processing flow consists of several stages, from encoding conditional inputs to the final generation of the output latent representation.

### Forward Pass and SSL Integration

The `forward` method orchestrates the full generation process, including optional Self-Supervised Learning (SSL) projections used during training [acestep/models/ace_step_transformer.py:341-435]().

```mermaid
flowchart TD
    inputLatent["Input Latent (N, C, H, W)"] --> patchEmbed["PatchEmbed [153-197]"]
    
    subgraph "Conditional Input Processing"
        text["Text Embeddings"] --> genreEmb["genre_embedder"]
        speaker["Speaker Embeddings"] --> spkEmb["speaker_embedder"]
        lyrics["Lyric Tokens"] --> lyricEmbs["lyric_embs"]
        lyricEmbs --> lyricEnc["lyric_encoder [Conformer]"]
        lyricEnc --> lyricProj["lyric_proj"]
    end
    
    subgraph "Timestep Processing"
        timestep["Timestep"] --> timeProj["Timesteps"]
        timeProj --> timeEmbed["TimestepEmbedding"]
    end
    
    patchEmbed --> transformerBlocks["LinearTransformerBlock x28 [197-285]"]
    genreEmb & spkEmb & lyricProj --> transformerBlocks
    timeEmbed --> transformerBlocks
    
    transformerBlocks --> finalLayer["T2IFinalLayer [93-151]"]
    finalLayer --> outputLatent["Output Latent"]
    
    subgraph "SSL Projection Heads [Training Only]"
        transformerBlocks -- "Hidden States" --> projectors["SSL Projectors [237-251]"]
        projectors --> sslOutput["SSL Predicted Features"]
    end
```

Sources: [acestep/models/ace_step_transformer.py:341-435](), [acestep/models/ace_step_transformer.py:237-251]()

## Encoding Conditional Inputs

The `encode` method combines text, speaker, and lyric inputs into a unified representation for the transformer's cross-attention mechanisms [acestep/models/ace_step_transformer.py:298-339]().

1.  **Genre/Text**: Text embeddings are passed through a linear projection (`genre_embedder`).
2.  **Speaker**: Speaker embeddings are projected via `speaker_embedder`.
3.  **Lyrics**: Tokens are processed by `lyric_embs` and a `LyricEncoder` (Conformer architecture), then projected to the transformer's hidden dimension [acestep/models/ace_step_transformer.py:317-323]().

Sources: [acestep/models/ace_step_transformer.py:298-339]()

## Attention and RoPE

The model utilizes `LinearTransformerBlock` which incorporates `Attention` with a `CustomLiteLAProcessor2_0` [acestep/models/attention.py:219-229]().

### Rotary Positional Embeddings (RoPE)
The model implements `Qwen2RotaryEmbedding` to provide relative positional information [acestep/models/ace_step_transformer.py:47-90](). The `CustomLiteLAProcessor2_0` applies these embeddings to queries and keys during the attention calculation [acestep/models/customer_attention_processor.py:143-149]().

```mermaid
flowchart LR
    subgraph "Attention Processor [acestep/models/customer_attention_processor.py]"
        q["Query"] --> q_norm["norm_q"]
        k["Key"] --> k_norm["norm_k"]
        q_norm --> rope["apply_rotary_emb"]
        k_norm --> rope
        rope --> dot["Dot Product Attention"]
    end
```

Sources: [acestep/models/ace_step_transformer.py:47-90](), [acestep/models/customer_attention_processor.py:26-175](), [acestep/models/attention.py:219-229]()

## Transformer Block Components

Each of the 28 blocks contains:
*   **Self-Attention**: Standard multi-head attention on the latent sequence.
*   **Cross-Attention**: Attention directed at the `encoder_hidden_states` (conditions) [acestep/models/attention.py:234-245]().
*   **Feed-Forward Network**: Implemented as `GLUMBConv`, which uses Gated Linear Units and Depthwise Convolutions [acestep/models/attention.py:132-194]().

Sources: [acestep/models/attention.py:197-285]()

## Final Layer and Unpatchifying

The `T2IFinalLayer` is responsible for converting the transformer's 1D sequence of hidden states back into a 2D latent grid [acestep/models/ace_step_transformer.py:93-151]().

1.  **Modulation**: Applies adaptive layer norm (adaLN-single) using the timestep embedding [acestep/models/ace_step_transformer.py:145-146]().
2.  **Linear Projection**: Projects the hidden dimension to the required output channels multiplied by patch size.
3.  **Unpatchify**: Reshapes the sequence into a 2D tensor of shape `(Batch, Channels, Height, Width)` [acestep/models/ace_step_transformer.py:110-142]().

Sources: [acestep/models/ace_step_transformer.py:93-151]()

---

# Page: Music DCAE

# Music DCAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/music_dcae/__init__.py](acestep/music_dcae/__init__.py)
- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_log_mel.py](acestep/music_dcae/music_log_mel.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)

</details>



The Music DCAE (Deep Compression AutoEncoder) is a core component of the ACE-Step system that handles audio encoding and decoding. It serves as the bridge between raw audio waveforms and the latent representations that the ACE-Step diffusion model operates on. This component enables the system to both analyze existing audio (for editing tasks) and generate high-quality audio output from the model's latent space.

## Architecture Overview

The Music DCAE combines two specialized neural networks to transform between audio waveforms and compressed latent representations:

1.  A deep compression autoencoder (DCAE) that handles the conversion between mel spectrograms and compact latent representations.
2.  A vocoder (`ADaMoSHiFiGANV1`) that converts between raw audio waveforms and mel spectrograms.

```mermaid
graph TD
    subgraph "MusicDCAE_Pipeline"
        A["Audio Input"] -->|"44.1/48kHz"| B["Resampler"]
        B -->|"44.1kHz"| C["LogMelSpectrogram"]
        C -->|"Mel Spectrogram"| D["Normalization"]
        D --> E["DCAE Encoder"]
        E -->|"Latent Representation"| F["Latent Space"]
        
        F -->|"Scaled Latents"| G["DCAE Decoder"]
        G -->|"Mel Spectrogram"| H["Denormalization"]
        H --> I["ADaMoSHiFiGANV1"]
        I -->|"Audio Waveform"| J["Output Resampler"]
        J --> K["Audio Output"]
    end
```

Sources: [acestep/music_dcae/music_dcae_pipeline.py:30-61](), [acestep/music_dcae/music_vocoder.py:20-41]()

## Component Structure

The `MusicDCAE` class is implemented as a `ModelMixin` and `ConfigMixin`, allowing it to be easily saved and loaded using the HuggingFace `diffusers` framework.

```mermaid
classDiagram
    class MusicDCAE {
        +dcae: AutoencoderDC
        +vocoder: ADaMoSHiFiGANV1
        +resampler: Resample
        +transform: Compose
        +min_mel_value: float
        +max_mel_value: float
        +scale_factor: float
        +shift_factor: float
        +encode(audios, audio_lengths, sr)
        +decode(latents, audio_lengths, sr)
        +decode_overlap(latents, audio_lengths, sr)
        +forward_mel(audios)
    }
    
    class ADaMoSHiFiGANV1 {
        +mel_transform: LogMelSpectrogram
        +decode(mels)
    }

    MusicDCAE *-- ADaMoSHiFiGANV1
    ADaMoSHiFiGANV1 *-- LogMelSpectrogram
```

Sources: [acestep/music_dcae/music_dcae_pipeline.py:30-61](), [acestep/music_dcae/music_vocoder.py:27-31]()

## Audio Processing Flow

### Encoding Process

The encoding process transforms audio waveforms into latent representations through these steps:

1.  **Resampling**: Convert input audio to 44.1kHz (internal processing rate) [acestep/music_dcae/music_dcae_pipeline.py:88-92]().
2.  **Mel Transformation**: Generate mel spectrograms using `self.vocoder.mel_transform` [acestep/music_dcae/music_dcae_pipeline.py:68-74]().
3.  **Normalization**: Scale mel values from their natural range to [0,1] and then to [-1,1] [acestep/music_dcae/music_dcae_pipeline.py:101-102]().
4.  **Encoding**: Process through the `self.dcae.encoder` to generate compressed latent representation [acestep/music_dcae/music_dcae_pipeline.py:104-107]().
5.  **Scaling**: Apply scaling factors (`scale_factor` 0.1786, `shift_factor` -1.9091) to match the expected distribution for the diffusion model [acestep/music_dcae/music_dcae_pipeline.py:111-112]().

Sources: [acestep/music_dcae/music_dcae_pipeline.py:77-113]()

### Standard Decoding Process

The standard `decode` method reconstructs audio from latent representations:

1.  **Unscaling**: Reverse the scaling applied during encoding [acestep/music_dcae/music_dcae_pipeline.py:116-116]().
2.  **Decoding**: Process through the `self.dcae.decoder` to generate mel spectrograms [acestep/music_dcae/music_dcae_pipeline.py:121-121]().
3.  **Denormalization**: Convert normalized values back to the natural mel range [acestep/music_dcae/music_dcae_pipeline.py:122-123]().
4.  **Vocoder Synthesis**: Convert mel spectrograms to audio waveforms. To reduce VRAM footprint, it decodes each channel separately [acestep/music_dcae/music_dcae_pipeline.py:127-129]().

Sources: [acestep/music_dcae/music_dcae_pipeline.py:115-144]()

## Overlapped Decoding Strategy

For long audio generation, ACE-Step implements an overlapped decoding strategy in `decode_overlap`. This method mitigates boundary artifacts that can occur when processing long sequences in chunks.

### Implementation Details
The method uses a sliding window approach across both the DCAE latent domain and the Vocoder audio domain:

*   **DCAE Windowing**: Uses a latent window length of 512 with a hop size of 256 (50% overlap) [acestep/music_dcae/music_dcae_pipeline.py:161-170]().
*   **Vocoder Windowing**: Uses audio windows of 262,144 samples (512 mel frames) with 1024-sample overlaps [acestep/music_dcae/music_dcae_pipeline.py:173-178]().
*   **Crossfading**: Applies linear crossfading (`cf_win_head`, `cf_win_tail`) over 128 audio samples to ensure smooth transitions between processed blocks [acestep/music_dcae/music_dcae_pipeline.py:182-185]().

Sources: [acestep/music_dcae/music_dcae_pipeline.py:147-185]()

## Technical Specifications

| Parameter | Value | Description |
|-----------|-------|-------------|
| `min_mel_value` | -11.0 | Minimum value for mel spectrogram normalization [acestep/music_dcae/music_dcae_pipeline.py:53-53]() |
| `max_mel_value` | 3.0 | Maximum value for mel spectrogram normalization [acestep/music_dcae/music_dcae_pipeline.py:54-54]() |
| `time_dimention_multiple` | 8 | Temporal downsampling factor from mel to latent [acestep/music_dcae/music_dcae_pipeline.py:57-57]() |
| `scale_factor` | 0.1786 | Scaling factor for latent values [acestep/music_dcae/music_dcae_pipeline.py:59-59]() |
| `shift_factor` | -1.9091 | Shift factor for latent values [acestep/music_dcae/music_dcae_pipeline.py:60-60]() |
| `audio_chunk_size` | ~11,148 | Internal audio chunk size calculation [acestep/music_dcae/music_dcae_pipeline.py:55-55]() |

## Log Mel Spectrogram Configuration

The `LogMelSpectrogram` class handles the conversion from audio to the intermediate mel representation used by the DCAE:

*   **FFT Parameters**: `n_fft=2048`, `win_length=2048`, `hop_length=512` [acestep/music_log_mel.py:71-73]().
*   **Frequency Range**: Defaults to 0Hz to 22.05kHz (`sample_rate // 2`) [acestep/music_log_mel.py:88-88]().
*   **Mel Scale**: Uses 128 mel bins with "slaney" scaling [acestep/music_log_mel.py:91-99]().
*   **Compression**: Logarithmic compression is applied: `torch.log(torch.clamp(x, min=1e-5))` [acestep/music_log_mel.py:101-102]().

Sources: [acestep/music_log_mel.py:67-116]()

---

# Page: Text and Lyric Processing

# Text and Lyric Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/models/ace_step_transformer.py](acestep/models/ace_step_transformer.py)
- [acestep/models/customer_attention_processor.py](acestep/models/customer_attention_processor.py)
- [acestep/models/lyrics_utils/__init__.py](acestep/models/lyrics_utils/__init__.py)
- [acestep/models/lyrics_utils/lyric_encoder.py](acestep/models/lyrics_utils/lyric_encoder.py)
- [acestep/models/lyrics_utils/lyric_normalizer.py](acestep/models/lyrics_utils/lyric_normalizer.py)
- [acestep/models/lyrics_utils/lyric_tokenizer.py](acestep/models/lyrics_utils/lyric_tokenizer.py)
- [acestep/models/lyrics_utils/vocab.json](acestep/models/lyrics_utils/vocab.json)

</details>



## Overview

This page documents the text and lyric processing components of the ACE-Step music generation system. These components translate natural language prompts and musical lyrics into dense vector representations that guide the diffusion process. The system utilizes a dual-encoder strategy: a **UMT5** encoder for global text descriptions and a specialized **ConformerEncoder** for localized lyric conditioning.

## Natural Language to Code Entity Mapping

The following diagram bridges the conceptual processing flow with the specific classes and functions implemented in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Input Space"
        P1["Text Prompt: 'Upbeat Jazz'"]
        P2["Lyrics: 'Hello world'"]
    end

    subgraph "Code Entity Space (acestep/models/)"
        direction TB
        B1["UMT5EncoderModel (HF)"]
        B2["lyric_tokenizer.py: tokenize_lyrics()"]
        B3["lyric_encoder.py: ConformerEncoder"]
        B4["lyric_normalizer.py: normalize_text()"]
        B5["ace_step_transformer.py: ACEStepTransformer2DModel"]
    end

    P1 --> B1
    P2 --> B4
    B4 --> B2
    B2 --> B3
    B1 --> B5
    B3 --> B5

    subgraph "Output Space"
        O1["encoder_hidden_states"]
        O2["lyric_embeddings"]
    end

    B5 --> O1
    B5 --> O2
```
Sources: [acestep/models/ace_step_transformer.py:29-30](), [acestep/models/lyrics_utils/lyric_encoder.py:348-355](), [acestep/models/lyrics_utils/lyric_tokenizer.py:37-45]()

## Text Processing Pipeline (UMT5)

Global conditioning (style, mood, instruments) is handled by a **UMT5** (Unfettered Multilingual T5) encoder. This allows ACE-Step to understand prompts in dozens of languages.

### Text Encoding Logic
The pipeline processes text prompts into embeddings that are injected into the transformer via cross-attention. For Classifier-Free Guidance (CFG), the system generates "null" embeddings using an empty string or zero-initialized tensors.

Key features:
- **Multilingual Support**: Leverages the pre-trained UMT5 vocabulary.
- **Guidance Mechanism**: Supports temperature-controlled embeddings to modulate the strength of the prompt influence.

Sources: [acestep/models/ace_step_transformer.py:202-210]()

## Lyric Processing Pipeline

The lyric system is significantly more complex than the text system as it must maintain temporal alignment with the generated audio.

### 1. Normalization and Tokenization
Before encoding, lyrics undergo language-specific normalization.
- **Normalizer**: `normalize_text` in `lyric_normalizer.py` handles punctuation removal, emoji stripping, and case folding [acestep/models/lyrics_utils/lyric_normalizer.py:43-69]().
- **Language Conversion**: It uses `OpenCC` for Traditional-to-Simplified Chinese (`t2s`) and Simplified-to-Traditional (`s2t`) for Cantonese [acestep/models/lyrics_utils/lyric_normalizer.py:64-67]().
- **Tokenizer**: The `VoiceBpeTokenizer` uses a custom `vocab.json` containing 6,688 tokens, including special tokens for musical structure like `[intro]`, `[verse]`, `[chorus]`, and `[bridge]` [acestep/models/lyrics_utils/vocab.json:204-248]().

### 2. ConformerEncoder Architecture
The `ConformerEncoder` in `lyric_encoder.py` is the primary engine for processing lyric tokens. It combines the global modeling capabilities of Transformers with the local feature extraction of CNNs.

```mermaid
flowchart TD
    subgraph "ConformerLayer (acestep/models/lyrics_utils/lyric_encoder.py)"
        direction TB
        A["Input Embedding"] --> B["FFN (PositionwiseFeedForward)"]
        B --> C["MultiHeadedAttention"]
        C --> D["ConvolutionModule"]
        D --> E["FFN (PositionwiseFeedForward)"]
        E --> F["Final Norm"]
    end

    subgraph "ConvolutionModule Details"
        G["Pointwise Conv"] --> H["GLU Activation"]
        H --> I["Depthwise Conv (1D)"]
        I --> J["BatchNorm/LayerNorm"]
        J --> K["Swish Activation"]
        K --> L["Pointwise Conv 2"]
    end
    
    D --- G
```
Sources: [acestep/models/lyrics_utils/lyric_encoder.py:7-130](), [acestep/models/lyrics_utils/lyric_encoder.py:348-390]()

**Key Components of the Lyric Encoder:**
- **ConvolutionModule**: Uses a 1D Depthwise Convolution with a default kernel size of 15 to capture local phonetic patterns [acestep/models/lyrics_utils/lyric_encoder.py:10-18]().
- **MultiHeadedAttention**: Provides global context across the entire lyric sequence [acestep/models/lyrics_utils/lyric_encoder.py:179-202]().
- **Swish Activation**: Utilized within the convolution blocks for non-linearity [acestep/models/lyrics_utils/lyric_encoder.py:171-177]().

## Multilingual Support and Tokenization

The system utilizes `spacy` for language-specific sentence splitting and `pypinyin` for Chinese phonetic processing.

| Language | Code | Processor/Library |
| :--- | :--- | :--- |
| Chinese | `zh` | `Chinese()` spacy, `pypinyin` |
| Japanese | `ja` | `Japanese()` spacy |
| Arabic | `ar` | `Arabic()` spacy |
| Spanish | `es` | `Spanish()` spacy |
| English/Other | `en` | `English()` spacy |

Sources: [acestep/models/lyrics_utils/lyric_tokenizer.py:23-34](), [acestep/models/lyrics_utils/lyric_tokenizer.py:37-45]()

### Abbreviations Handling
The tokenizer includes a comprehensive regex-based abbreviation expander for multiple languages (English, Spanish, French, German, etc.) to ensure that tokens like "Mr." are expanded to "mister" before being processed by the encoder [acestep/models/lyrics_utils/lyric_tokenizer.py:76-158]().

## Integration in ACEStepTransformer

The processed lyric embeddings are passed into the `ACEStepTransformer2DModel`. Inside the transformer, these embeddings are integrated via a `LinearTransformerBlock`.

### Attention Processing
The `CustomLiteLAProcessor2_0` handles the interaction between the latent music states and the text/lyric embeddings. It applies:
1. **RMS Norm**: To both query and key projections [acestep/models/customer_attention_processor.py:137-140]().
2. **RoPE (Rotary Positional Embeddings)**: Using the `Qwen2RotaryEmbedding` logic to maintain relative positional information [acestep/models/ace_step_transformer.py:47-90]().

```mermaid
sequenceDiagram
    participant T as ACEStepTransformer2DModel
    participant L as LyricEncoder (Conformer)
    participant A as CustomLiteLAProcessor2_0

    T->>L: forward(lyric_token_ids)
    L-->>T: lyric_embeddings
    T->>A: __call__(hidden_states, encoder_hidden_states=lyric_embeddings)
    A->>A: apply_rotary_emb(query, freqs)
    A->>A: apply_rotary_emb(key, freqs)
    A-->>T: updated_hidden_states
```
Sources: [acestep/models/ace_step_transformer.py:28-30](), [acestep/models/customer_attention_processor.py:64-75](), [acestep/models/customer_attention_processor.py:143-149]()

## Summary of Key Classes

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `ConformerEncoder` | `lyric_encoder.py` | Main architecture for lyric embedding generation. |
| `ConvolutionModule` | `lyric_encoder.py` | CNN block within Conformer for local lyric features. |
| `Qwen2RotaryEmbedding` | `ace_step_transformer.py` | Applies positional encoding to text/lyric attention. |
| `CustomLiteLAProcessor2_0` | `customer_attention_processor.py` | Manages cross-attention between music latents and text/lyrics. |
| `PositionwiseFeedForward` | `lyric_encoder.py` | Standard FFN block used in the lyric encoder layers. |

Sources: [acestep/models/lyrics_utils/lyric_encoder.py:348](), [acestep/models/lyrics_utils/lyric_encoder.py:7](), [acestep/models/ace_step_transformer.py:47](), [acestep/models/customer_attention_processor.py:26](), [acestep/models/lyrics_utils/lyric_encoder.py:133]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/gui.py](acestep/gui.py)
- [acestep/ui/components.py](acestep/ui/components.py)

</details>



ACE-Step provides three user-facing interfaces for music generation: a Gradio web interface, a command-line interface (CLI), and a Colab notebook. All three interfaces serve as frontends to the core `ACEStepPipeline` class and support the same generation tasks and parameters. This page provides an overview of these interfaces and their common structure. For detailed documentation of individual interfaces, see [Gradio Web Interface](#4.1), [Command-line Interface](#4.2), and [Colab Notebooks](#4.3).

## Interface Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["acestep CLI Command<br/>acestep.gui:main"]
        GRADIO["Gradio Web UI<br/>create_main_demo_ui()"]
        COLAB["Colab Notebook<br/>inference.ipynb"]
    end
    
    subgraph "Common Components"
        SAMPLER["DataSampler<br/>acestep.data_sampler:DataSampler"]
        PARAMS["Parameter Processing<br/>format, duration, seeds, etc."]
    end
    
    subgraph "Core Pipeline"
        PIPELINE["ACEStepPipeline<br/>acestep.pipeline_ace_step:ACEStepPipeline"]
        
        subgraph "Initialization Options"
            CKPT["checkpoint_dir"]
            DTYPE["dtype: bfloat16/float32"]
            COMPILE["torch_compile"]
            OFFLOAD["cpu_offload"]
            DECODE["overlapped_decode"]
        end
    end
    
    subgraph "Output"
        AUDIO["Generated Audio<br/>WAV/MP3/FLAC/OGG"]
        JSON["Metadata JSON<br/>Parameters + Seeds"]
    end
    
    CLI --> SAMPLER
    CLI --> PIPELINE
    GRADIO --> PIPELINE
    COLAB --> CLI
    
    SAMPLER --> PARAMS
    PARAMS --> PIPELINE
    
    CKPT --> PIPELINE
    DTYPE --> PIPELINE
    COMPILE --> PIPELINE
    OFFLOAD --> PIPELINE
    DECODE --> PIPELINE
    
    PIPELINE --> AUDIO
    PIPELINE --> JSON
```

**Sources:** [acestep/ui/components.py:1-949](), [acestep/gui.py:12-79](), [acestep/pipeline_ace_step.py:1-100]()

All interfaces converge on `ACEStepPipeline` as the central orchestrator. The CLI and Gradio UI directly instantiate this pipeline, while the Colab notebook wraps the CLI command. Initialization parameters (`torch_compile`, `cpu_offload`, `overlapped_decode`) are set at pipeline creation time, while generation parameters are passed during inference.

## Interface Comparison

| Feature | CLI (`acestep` / `gui.py`) | Gradio Web UI | Colab Notebook |
|---------|------------------------------|---------------|----------------|
| **Entry Point** | `python -m acestep.gui` or `acestep` command | `acestep --port 7865` | Cell execution in browser |
| **Primary Use Case** | Server launch, automation, scripting | Interactive exploration, parameter tuning | Zero-setup experimentation |
| **Parameter Input** | Command-line flags | Web form with sliders/textboxes | Web form (via Gradio) |
| **Task Support** | Entry point for UI | All 6 tasks (text2music, retake, repaint, edit, extend, audio2audio) | All tasks (via Gradio) |
| **Sample Data** | Via `DataSampler.sample()` | Built-in genre presets and examples | Built-in (via Gradio) |
| **Output Location** | `ACE_OUTPUT_DIR` env or `./outputs` | `ACE_OUTPUT_DIR` env or `./outputs` | `/content/ACE-Step/outputs` |
| **GPU Configuration** | `--device_id` flag | Automatic detection via `device_id` | Colab runtime selection |
| **Share/Distribute** | Output files only | `--share` flag for public URL | Public Gradio link via `--share True` |

**Sources:** [acestep/gui.py:12-50](), [acestep/ui/components.py:89-949]()

## Common Pipeline Initialization

All interfaces initialize `ACEStepPipeline` with the same set of options defined in the `main` function of the GUI entry point:

```mermaid
flowchart LR
    subgraph "Initialization Parameters"
        CKPT_DIR["checkpoint_path<br/>Path to model weights"]
        DTYPE_OPT["bf16 flag<br/>bfloat16 or float32"]
        COMPILE_OPT["torch_compile<br/>Enable torch.compile()"]
        OFFLOAD_OPT["cpu_offload<br/>Enable CPU offloading"]
        DECODE_OPT["overlapped_decode<br/>Sliding window decode"]
    end
    
    subgraph "ACEStepPipeline Constructor"
        INIT["ACEStepPipeline.__init__()"]
    end
    
    subgraph "Loaded Components"
        TRANSFORMER["transformer: ACEStepTransformer2DModel"]
        DCAE["dcae: MusicDCAE"]
        TEXTENC["text_encoder: UMT5EncoderModel"]
        SCHEDULER["scheduler: Flow Match Scheduler"]
    end
    
    CKPT_DIR --> INIT
    DTYPE_OPT --> INIT
    COMPILE_OPT --> INIT
    OFFLOAD_OPT --> INIT
    DECODE_OPT --> INIT
    
    INIT --> TRANSFORMER
    INIT --> DCAE
    INIT --> TEXTENC
    INIT --> SCHEDULER
```

**Sources:** [acestep/gui.py:50-67](), [acestep/pipeline_ace_step.py:38-95]()

Initialization logic in `acestep/gui.py`:
```python
model_demo = ACEStepPipeline(
    checkpoint_dir=checkpoint_path,
    dtype="bfloat16" if bf16 else "float32",
    torch_compile=torch_compile,
    cpu_offload=cpu_offload,
    overlapped_decode=overlapped_decode
)
```
[acestep/gui.py:61-67]()

## Generation Parameter Flow

```mermaid
flowchart TB
    subgraph "User Input"
        PROMPT["prompt: Tags/Description"]
        LYRICS["lyrics: Structured Text"]
        DURATION["audio_duration: -1 to 240s"]
        FORMAT["format: wav/mp3/flac/ogg"]
    end
    
    subgraph "Basic Generation Settings"
        STEPS["infer_step: 1-200"]
        GUIDANCE["guidance_scale: 0-30"]
        SCHED["scheduler_type: euler/heun/pingpong"]
        CFG["cfg_type: cfg/apg/cfg_star"]
    end
    
    subgraph "Advanced Settings"
        OMEGA["omega_scale: Granularity"]
        INTERVAL["guidance_interval: 0-1"]
        DECAY["guidance_interval_decay"]
        SEEDS["manual_seeds: Optional"]
        ERG["use_erg_*: ERG flags"]
    end
    
    subgraph "Task-Specific"
        TASK["task: text2music/retake/repaint/edit/extend/audio2audio"]
        VARIANCE["retake_variance: 0-1"]
        REPAINT_TIME["repaint_start/end: Time range"]
        EDIT_PARAMS["edit_n_min/n_max: Edit strength"]
        REF_AUDIO["ref_audio_input: Reference file"]
    end
    
    subgraph "Pipeline Call"
        CALL["ACEStepPipeline.__call__(...)"]
    end
    
    PROMPT --> CALL
    LYRICS --> CALL
    DURATION --> CALL
    FORMAT --> CALL
    
    STEPS --> CALL
    GUIDANCE --> CALL
    SCHED --> CALL
    CFG --> CALL
    
    OMEGA --> CALL
    INTERVAL --> CALL
    DECAY --> CALL
    SEEDS --> CALL
    ERG --> CALL
    
    TASK --> CALL
    VARIANCE --> CALL
    REPAINT_TIME --> CALL
    EDIT_PARAMS --> CALL
    REF_AUDIO --> CALL
```

**Sources:** [acestep/ui/components.py:112-310](), [acestep/pipeline_ace_step.py:102-150]()

## Core Parameter Categories

### Required Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_duration` | `float` | `-1` | Duration in seconds. -1 means random (30-240s) |
| `prompt` | `str` | Required | Tags, descriptions, or scene descriptions (comma-separated) |
| `lyrics` | `str` | Required | Structured lyrics with `[verse]`, `[chorus]`, `[bridge]` tags |

**Sources:** [acestep/ui/components.py:112-171]()

### Generation Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `infer_step` | `int` | `60` | Number of diffusion steps (1-200) |
| `guidance_scale` | `float` | `15.0` | Overall guidance scale (0-30) |
| `guidance_scale_text` | `float` | `0.0` | Separate text guidance (CFG only) |
| `guidance_scale_lyric` | `float` | `0.0` | Separate lyric guidance (CFG only) |
| `scheduler_type` | `str` | `"euler"` | Scheduler: `euler`, `heun`, `pingpong` |
| `cfg_type` | `str` | `"apg"` | Guidance type: `cfg`, `apg`, `cfg_star` |

**Sources:** [acestep/ui/components.py:194-228]()

### Advanced Tuning Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `omega_scale` | `float` | `10.0` | Granularity scale. Higher values reduce artifacts |
| `guidance_interval` | `float` | `0.5` | Apply guidance only during middle steps |
| `guidance_interval_decay` | `float` | `0.0` | Decay guidance scale over interval |
| `min_guidance_scale` | `float` | `3.0` | Minimum guidance scale for decay |
| `use_erg_tag` | `bool` | `True` | Apply ERG to tag encoder attention |
| `use_erg_lyric` | `bool` | `False` | Apply ERG to lyric encoder attention |
| `use_erg_diffusion` | `bool` | `True` | Apply ERG to diffusion model attention |
| `manual_seeds` | `str` | `None` | Comma-separated seeds (e.g., "1,2,3,4") |

**Sources:** [acestep/ui/components.py:237-310]()

## Task Mode Parameters

Different generation tasks require specific parameters which are exposed in the Gradio UI:

| Task | Additional Parameters | Range/Type |
|------|----------------------|------------|
| **retake** | `retake_variance` | `0.0-1.0` (noise mixing ratio) |
|  | `retake_seeds` | Comma-separated integer seeds |
| **repaint** | `repaint_start` | `0.0-240.0` (seconds) |
|  | `repaint_end` | `0.0-240.0` (seconds) |
|  | `src_audio_path` | File path to source audio |
| **edit** | `edit_target_prompt` | New prompt string |
|  | `edit_target_lyrics` | New lyrics string |
|  | `edit_n_min` | `0.0-1.0` (edit strength min) |
|  | `edit_n_max` | `0.0-1.0` (edit strength max) |
|  | `src_audio_path` | File path to source audio |
| **extend** | `left_extend_length` | `0.0-240.0` (seconds to prepend) |
|  | `right_extend_length` | `0.0-240.0` (seconds to append) |
|  | `src_audio_path` | File path to source audio |
| **audio2audio** | `ref_audio_input` | File path to reference audio |
|  | `ref_audio_strength` | `0.0-1.0` (reference influence) |

**Sources:** [acestep/ui/components.py:316-847]()

## Default Values and Presets

The Gradio interface provides preset configurations for common genres via the `GENRE_PRESETS` dictionary:

[acestep/ui/components.py:53-64]()
```python
GENRE_PRESETS = {
    "Modern Pop": "pop, synth, drums, guitar, 120 bpm, upbeat, catchy, vibrant, female vocals, polished vocals",
    "Rock": "rock, electric guitar, drums, bass, 130 bpm, energetic, rebellious, gritty, male vocals, raw vocals",
    # ... more presets
}
```

The UI also includes a default lyric structure defined in `LYRIC_DEFAULT` to guide users on the expected format for multi-part song generation [acestep/ui/components.py:15-50]().

## Output Management

All interfaces produce two types of output:

1. **Audio Files** - Generated music in the specified format (WAV, MP3, FLAC, OGG).
2. **Metadata JSON** - Parameters and actual seeds used for generation, stored in the same directory.

The output directory is configured via the `ACE_OUTPUT_DIR` environment variable, defaulting to `./outputs` [acestep/ui/components.py:100-102]().

The Gradio interface allows users to reload previous generation parameters by selecting a JSON file from the output directory [acestep/ui/components.py:103-106]().

## LoRA Adapter Support

All interfaces support loading LoRA adapters at runtime. The UI provides a dropdown for selecting known adapters like `ACE-Step/ACE-Step-v1-chinese-rap-LoRA` or specifying custom paths [acestep/ui/components.py:128-135]().

**Sources:** [acestep/ui/components.py:128-136](), [acestep/gui.py:61-67]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/gui.py](acestep/gui.py)
- [acestep/ui/components.py](acestep/ui/components.py)
- [assets/demo_interface.png](assets/demo_interface.png)

</details>



The Gradio Web Interface provides a comprehensive browser-based user interface for interacting with the ACE-Step music generation system. This page documents all components, tabs, and functionality of the web interface, including Text2Music generation, Retake, Repaint, Edit, and Extend operations.

## Overview and Purpose

The Gradio UI serves as the primary user-facing interface for ACE-Step, providing access to all six generation task modes through an intuitive tabbed interface. Users can generate music from text and lyrics, then refine outputs using specialized post-processing tabs without writing code or using the command-line interface.

The interface is implemented in [acestep/ui/components.py]() and launched via the `acestep` CLI command handled in [acestep/gui.py]().

**Gradio Interface Architecture**

```mermaid
graph TB
    subgraph "Gradio Web Interface"
        MainTab["create_main_demo_ui"]
        
        subgraph "Left Column - Inputs"
            GenrePreset["GENRE_PRESETS"]
            TagsInput["prompt Textbox"]
            LyricsInput["lyrics Textbox"]
            DurationSlider["audio_duration Slider"]
            LoRADropdown["lora_name_or_path"]
            Audio2AudioToggle["audio2audio_enable"]
            BasicSettings["Basic Settings Accordion"]
            AdvancedSettings["Advanced Settings Accordion"]
            GenerateBtn["text2music_bnt"]
        end
        
        subgraph "Right Column - Outputs"
            AudioOutput["output_audio1"]
            ParamsJSON["input_params_json"]
            
            subgraph "Post-processing Tabs"
                RetakeTab["Retake Tab"]
                RepaintTab["Repainting Tab"]
                EditTab["Edit Tab"]
                ExtendTab["Extend Tab"]
            end
        end
    end
    
    MainTab --> GenrePreset
    MainTab --> LoRADropdown
    MainTab --> Audio2AudioToggle
    GenerateBtn --> text2music_process_func["ACEStepPipeline.__call__"]
    text2music_process_func --> ACEStepPipeline
    ACEStepPipeline --> AudioOutput
    AudioOutput --> RetakeTab
    AudioOutput --> RepaintTab
    AudioOutput --> EditTab
    AudioOutput --> ExtendTab
```

Sources: [acestep/ui/components.py:89-847](), [acestep/gui.py:70-75]()

## Interface Structure and Layout

The Gradio interface uses a two-column layout with the main generation controls on the left and outputs plus post-processing tabs on the right. The interface is created by the `create_text2music_ui` function.

**Column Layout:**

| Column | Contents | Purpose |
|--------|----------|---------|
| Left Column | Input controls, settings accordions, generate button | User input and configuration |
| Right Column | Audio output, parameter JSON, post-processing tabs | Results display and refinement operations |

**Top-level Controls:**

- **Previous Outputs Dropdown**: Load parameters from previous generations stored in `ACE_OUTPUT_DIR` [acestep/ui/components.py:100-106]().
- **Duration Slider**: Set audio length from -1 (random 30-240s) to 240.0 seconds [acestep/ui/components.py:112-121]().
- **Format Dropdown**: Select output format (mp3, ogg, flac, wav) [acestep/ui/components.py:122]().
- **Sample Button**: Load example parameters via `sample_data_func` [acestep/ui/components.py:123]().

Sources: [acestep/ui/components.py:96-123]()

## Text2Music Tab

The Text2Music tab is the primary generation interface, providing controls for all aspects of initial music generation. It corresponds to the `text2music` task mode in `ACEStepPipeline`.

### Primary Input Components

#### Tags and Lyrics

The primary input components are the Tags and Lyrics textboxes:

| Component | Description | Default Content | Purpose |
|-----------|-------------|----------------|---------|
| Tags Textbox | Multi-line text input for descriptive tags | Musical style tags and descriptors | Defines the musical style, instruments, tempo, and mood |
| Lyrics Textbox | Multi-line text input for song lyrics | Sample lyrics with structural markers | Provides lyrical content with verse/chorus structure |

Both components come with detailed default examples to guide users:

- **Default Tags** (`TAG_DEFAULT`): "funk, pop, soul, rock, melodic, guitar, drums, bass, keyboard, percussion, 105 BPM, energetic, upbeat, groovy, vibrant, dynamic" [acestep/ui/components.py:14]().
- **Default Lyrics** (`LYRIC_DEFAULT`): Structured example with `[verse]`, `[chorus]`, and `[bridge]` sections [acestep/ui/components.py:15-50]().

**Genre Presets**: The interface includes 10 pre-configured genre presets (`GENRE_PRESETS` dictionary) that populate the tags field when selected [acestep/ui/components.py:53-64]():

| Preset | Key Characteristics |
|--------|---------------------|
| Modern Pop | synth, drums, guitar, 120 bpm, female vocals |
| Rock | electric guitar, drums, 130 bpm, male vocals |
| Hip Hop | 808 bass, hi-hats, 90 bpm, rhythmic vocals |
| Country | acoustic guitar, steel guitar, fiddle, 100 bpm |
| EDM | synth, bass, kick drum, 128 bpm, instrumental |
| Reggae | guitar, bass, 80 bpm, smooth vocals |
| Classical | orchestral, strings, piano, 60 bpm, instrumental |
| Jazz | saxophone, piano, double bass, 110 bpm |
| Metal | electric guitar, double kick, 160 bpm, screamed vocals |
| R&B | synth, bass, 85 bpm, silky vocals |

The preset selection is handled by `update_tags_from_preset` which populates the prompt textbox when a preset is chosen [acestep/ui/components.py:67-70]().

Sources: [acestep/ui/components.py:14-70](), [acestep/ui/components.py:161-184]()

#### Audio2Audio Mode

The interface supports Audio2Audio generation mode through a checkbox toggle:

- **Enable Checkbox** (`audio2audio_enable`): Activates audio-to-audio mode [acestep/ui/components.py:127]().
- **Reference Audio Input** (`ref_audio_input`): Upload reference audio file, visible only when enabled [acestep/ui/components.py:137]().
- **Reference Strength Slider** (`ref_audio_strength`): Control influence of reference audio (0.0-1.0, default 0.5) [acestep/ui/components.py:138-147]().

Visibility toggling is implemented via `toggle_ref_audio_visibility` function [acestep/ui/components.py:149-159]().

#### LoRA Model Selection

The interface supports loading LoRA adapters via:

- **LoRA Dropdown** (`lora_name_or_path`): Select from built-in LoRA models or enter custom path [acestep/ui/components.py:128-134]().
  - Default options: `"ACE-Step/ACE-Step-v1-chinese-rap-LoRA"`, `"none"`
- **LoRA Weight Slider** (`lora_weight`): Control LoRA influence (-3.0 to 3.0, default 1.0) [acestep/ui/components.py:135]().

Sources: [acestep/ui/components.py:126-159]()

### Generation Settings

#### Basic Settings Accordion

The Basic Settings accordion contains core parameters affecting generation quality and conditioning strength [acestep/ui/components.py:194-236]():

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `infer_step` | Slider | 1-200 | 60 | Number of diffusion steps |
| `guidance_scale` | Slider | 0.0-30.0 | 15.0 | Primary guidance strength |
| `guidance_scale_text` | Slider | 0.0-10.0 | 0.0 | Text-specific guidance for double-condition |
| `guidance_scale_lyric` | Slider | 0.0-10.0 | 0.0 | Lyric-specific guidance for double-condition |
| `manual_seeds` | Textbox | N/A | None | Comma-separated seeds for reproducibility |

Sources: [acestep/ui/components.py:194-236]()

#### Advanced Settings Accordion

The Advanced Settings accordion provides expert-level control over scheduling, guidance, and noise manipulation [acestep/ui/components.py:237-311]():

| Parameter | Type | Options/Range | Default | Description |
|-----------|------|---------------|---------|-------------|
| `scheduler_type` | Radio | euler, heun, pingpong | euler | Flow-match scheduler algorithm |
| `cfg_type` | Radio | cfg, apg, cfg_star | apg | Guidance mechanism |
| `use_erg_tag` | Checkbox | Boolean | True | Apply ERG to tag encoder attention |
| `use_erg_lyric` | Checkbox | Boolean | False | Apply ERG to lyric encoder attention |
| `use_erg_diffusion` | Checkbox | Boolean | True | Apply ERG to diffusion model attention |
| `omega_scale` | Slider | -100.0-100.0 | 10.0 | Granularity scale for artifact reduction |
| `guidance_interval` | Slider | 0.0-1.0 | 0.5 | Fraction of steps to apply guidance |

Sources: [acestep/ui/components.py:237-311]()

## Retake Tab

The Retake tab generates variations of previously generated audio by mixing noise sources. It preserves the overall structure while introducing controllable randomness [acestep/ui/components.py:316-370]().

**Parameters**:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `retake_variance` | Slider | 0.0-1.0 | 0.2 | Amount of variation (0=identical, 1=completely new) |
| `retake_seeds` | Textbox | Comma-separated | None | Optional seeds for retake generation |

**Implementation**: The `retake_process_func` extracts parameters from the original generation's JSON and calls `text2music_process_func` with `task="retake"` [acestep/ui/components.py:326-361]().

Sources: [acestep/ui/components.py:316-370]()

## Repaint Tab

The Repaint tab selectively regenerates temporal segments of audio while preserving others. Useful for fixing specific sections (e.g., regenerate chorus, keep verses) [acestep/ui/components.py:371-517]().

**Parameters**:

| Parameter | Type | Range/Options | Default | Description |
|-----------|------|---------------|---------|-------------|
| `repaint_start` | Slider | 0.0-240.0 | 0.0 | Start time for regeneration (seconds) |
| `repaint_end` | Slider | 0.0-240.0 | 30.0 | End time for regeneration (seconds) |
| `repaint_source` | Radio | text2music, last_repaint, upload | text2music | Source audio selection |

Sources: [acestep/ui/components.py:371-517]()

## Edit Tab

The Edit tab performs semantic editing using the FlowEdit algorithm. It allows changing lyrics, style, or genre while preserving structural coherence [acestep/ui/components.py:518-694]().

**Edit Types**:
- **only_lyrics**: Preserves melody/structure, changes only lyrics. Uses higher `n_min`/`n_max` (0.6-1.0) [acestep/ui/components.py:550-554]().
- **remix**: Allows genre and melody changes. Uses lower `n_min`/`n_max` (0.2-0.4) [acestep/ui/components.py:555-557]().

Sources: [acestep/ui/components.py:518-694]()

## Extend Tab

The Extend tab lengthens audio by generating coherent continuations on either side. Internally implemented as a repaint operation with extended boundaries [acestep/ui/components.py:695-847]().

**Implementation**: The `extend_process_func` converts extension lengths to repaint boundaries (negative start for left extension, duration + right_length for end) and calls `text2music_process_func` with `task="extend"` [acestep/ui/components.py:740-817]().

Sources: [acestep/ui/components.py:695-847]()

## Parameter Persistence and Loading

### JSON Output and Reloading

Each generation saves complete parameters to a JSON file in `ACE_OUTPUT_DIR`. The top-level `output_files` dropdown lists all JSON files in reverse chronological order [acestep/ui/components.py:100-106]().

**Loading Previous Parameters**:
The "Load" button (`load_bnt`) triggers `load_data_func`, which uses `json2output` to extract parameters and populate all UI fields [acestep/ui/components.py:849-893]().

Sources: [acestep/ui/components.py:100-106](), [acestep/ui/components.py:849-893]()

## Technical Implementation

### Callback Functions

The Gradio interface is constructed by `create_text2music_ui` which takes callback functions as parameters [acestep/ui/components.py:89-94]():

| Callback | Purpose | Source Mapping |
|----------|---------|----------------|
| `text2music_process_func` | Main generation function | `ACEStepPipeline.__call__` |
| `sample_data_func` | Load example parameters | `DataSampler.sample` |
| `load_data_func` | Load saved parameters | `DataSampler.load_json` |

### CLI Launch Configuration

The `main` function in `acestep/gui.py` provides the entry point for launching the Gradio server [acestep/gui.py:50-75]():

- **Port**: Default 7865 [acestep/gui.py:26]().
- **Precision**: `--bf16` defaults to True [acestep/gui.py:38]().
- **Optimizations**: Supports `--torch_compile`, `--cpu_offload`, and `--overlapped_decode` [acestep/gui.py:42-49]().

Sources: [acestep/gui.py:12-75](), [acestep/ui/components.py:89-94]()

---

# Page: Command-line Interface

# Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/cpu_offload.py](acestep/cpu_offload.py)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [assets/rap_machine_demo.gif](assets/rap_machine_demo.gif)
- [assets/train_demo.gif](assets/train_demo.gif)
- [infer.py](infer.py)
- [setup.py](setup.py)

</details>



The command-line interface provides a programmatic way to interact with ACE-Step for music generation tasks. Unlike the Gradio web interface, the CLI is designed for scripted workflows, batch processing, and headless server environments. It exposes the core `ACEStepPipeline` functionality through the `acestep` command, which is registered as a console script entry point.

For notebook-based experimentation, see [Colab Notebooks](#4.3). For comprehensive documentation of generation parameters, see [Input Parameters and Configuration](#4.4).

---

## Overview

The CLI is implemented in [infer.py:1-115]() and uses the `click` library for argument parsing. It initializes an `ACEStepPipeline` instance with user-specified configuration, samples generation parameters from the `DataSampler`, and executes music generation. 

**Key Characteristics:**
- **Non-interactive**: Runs a single generation task per invocation.
- **Headless**: Suitable for server deployments without a graphical display.
- **Optimization-aware**: Supports flags for `torch.compile`, CPU offloading, and overlapped decoding to manage hardware constraints [infer.py:40-48]().
- **Entry Point**: Registered via `setup.py` as the `acestep` command [setup.py:18-22]().

---

## CLI Entry Point and Architecture

The diagram below illustrates the association between command-line execution and the internal code entities that handle model initialization and data sampling.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        ACESTEP_CMD["acestep (Command)"]
        SETUP_ENTRY["setup.py: console_scripts"]
        GUI_MAIN["acestep.gui:main"]
    end
    
    subgraph "Inference Logic (infer.py)"
        CLICK_CMD["@click.command() main()"]
        OPTS["@click.option() flags"]
        INIT_PIPE["ACEStepPipeline() initialization"]
    end
    
    subgraph "Data Orchestration"
        SAMPLER_OBJ["DataSampler class"]
        SAMPLE_FUNC["sample_data() function"]
    end

    ACESTEP_CMD --> SETUP_ENTRY
    SETUP_ENTRY --> GUI_MAIN
    GUI_MAIN -.-> CLICK_CMD
    CLICK_CMD --> OPTS
    OPTS --> INIT_PIPE
    INIT_PIPE --> SAMPLER_OBJ
    SAMPLER_OBJ --> SAMPLE_FUNC
    SAMPLE_FUNC --> CALL_PIPE["ACEStepPipeline.__call__"]

    style ACESTEP_CMD stroke-width:4px
    style CLICK_CMD fill:#f9f9f9
    style INIT_PIPE fill:#f9f9f9
```

**Sources:** [setup.py:18-22](), [infer.py:35-51](), [infer.py:54-60](), [infer.py:63-66]()

---

## Command-line Arguments Reference

The CLI accepts several flags to configure the environment and model performance.

### Model and Checkpoint Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--checkpoint_path` | `str` | `""` | Path to the directory containing model weights. If empty, the pipeline uses default search logic [infer.py:36-38](). |

### Performance and Precision

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--bf16` | `bool` | `True` | Whether to use `bfloat16` precision. Maps to the `dtype` argument in the pipeline [infer.py:39](), [infer.py:56](). |
| `--torch_compile` | `bool` | `False` | Enables `torch.compile` for the transformer to increase inference speed [infer.py:40-42](). |
| `--cpu_offload` | `bool` | `False` | Enables sequential model loading to GPU to save VRAM (requires ~8GB) [infer.py:43-45](), [README.md:52-57](). |
| `--overlapped_decode` | `bool` | `False` | Uses sliding windows for DCAE and vocoder decoding to handle long audio [infer.py:46-48](). |

### Execution Environment

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--device_id` | `int` | `0` | Sets the `CUDA_VISIBLE_DEVICES` environment variable [infer.py:49](), [infer.py:52](). |
| `--output_path` | `str` | `None` | The filesystem path where the generated `.wav` file will be saved [infer.py:50](), [infer.py:109](). |

**Sources:** [infer.py:35-51](), [README.md:52-57]()

---

## Data Flow and Optimization Implementation

The CLI leverages the `CpuOffloader` to manage memory when `--cpu_offload` is enabled. This involves moving model components between CPU and GPU memory during different stages of the generation pipeline.

```mermaid
sequenceDiagram
    participant CLI as infer.py (main)
    participant Pipe as ACEStepPipeline
    participant Offloader as CpuOffloader (cpu_offload.py)
    participant GPU as GPU VRAM

    CLI->>Pipe: Initialize(cpu_offload=True)
    CLI->>Pipe: __call__(prompt, lyrics)
    
    Note over Pipe, Offloader: Stage: Text Encoding
    Pipe->>Offloader: __enter__ (TextEncoder)
    Offloader->>GPU: model.to(device)
    Pipe->>GPU: Compute Embeddings
    Offloader->>GPU: model.to('cpu')
    Offloader->>GPU: torch.cuda.empty_cache()

    Note over Pipe, Offloader: Stage: Transformer Diffusion
    Pipe->>Offloader: __enter__ (Transformer)
    Offloader->>GPU: model.to(device)
    Pipe->>GPU: Iterative Denoising
    Offloader->>GPU: model.to('cpu')
    
    CLI->>CLI: Save output to output_path
```

**Sources:** [acestep/cpu_offload.py:6-23](), [infer.py:54-60](), [infer.py:90-110]()

---

## Usage Examples

### Standard Generation
Run with default settings (bfloat16 enabled):
```bash
acestep --checkpoint_path ./checkpoints --output_path ./result.wav
```

### Memory-Constrained (8GB VRAM)
Recommended for consumer GPUs (e.g., RTX 3060/4060):
```bash
acestep --cpu_offload true --overlapped_decode true --torch_compile true
```
*Note: Windows users may need to install `triton-windows` for compilation support [README.md:58-61].*

### Multi-GPU Systems
Target a specific GPU:
```bash
acestep --device_id 1 --checkpoint_path /models/ace-step
```

**Sources:** [README.md:52-57](), [infer.py:51-60]()

---

## Internal Parameter Mapping

The CLI uses a helper function `sample_data` to unpack the complex dictionary returned by `DataSampler` into discrete variables for the pipeline call.

| Pipeline Parameter | Source Key in `json_data` |
|--------------------|---------------------------|
| `audio_duration` | `json_data["audio_duration"]` |
| `prompt` | `json_data["prompt"]` |
| `lyrics` | `json_data["lyrics"]` |
| `guidance_scale` | `json_data["guidance_scale"]` |
| `scheduler_type` | `json_data["scheduler_type"]` |
| `use_erg_tag` | `json_data["use_erg_tag"]` |

**Sources:** [infer.py:8-32](), [infer.py:90-110]()

---

# Page: Colab Notebooks

# Colab Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.ipynb](inference.ipynb)

</details>



## Purpose and Scope

This document covers the `inference.ipynb` Colab notebook, which provides a zero-setup cloud-based interface for experimenting with ACE-Step. The notebook handles all installation, dependency management, and checkpoint downloading automatically, then launches a Gradio web interface accessible via a public share link.

For detailed information about the Gradio interface itself, see [Gradio Web Interface](#4.1). For CLI command options, see [Command-line Interface](#4.2). For generation parameters, see [Input Parameters and Configuration](#4.4).

**Sources:** [inference.ipynb:1-143]()

---

## Overview

The Colab notebook serves as the fastest way to get started with ACE-Step without requiring local installation or GPU resources. It executes two primary operations:

1. **Environment setup and checkpoint download** - Installs dependencies and downloads the 3.5B parameter model from Hugging Face Hub [inference.ipynb:76-123]().
2. **Gradio server launch** - Starts the `acestep` CLI command with a public share link for browser access [inference.ipynb:126-141]().

The notebook is designed for Google Colab's GPU runtime (T4, V100, or A100) and automatically configures all necessary components for immediate use [inference.ipynb:4-18]().

**Sources:** [inference.ipynb:30-53](), [inference.ipynb:76-123]()

---

## Notebook Architecture

### Cell Structure Diagram

```mermaid
graph TB
    subgraph "Colab Notebook Structure"
        HEADER["Markdown Cell 1<br/>Header + Colab Badge"]
        INTRO["Markdown Cell 2<br/>Credits + Description"]
        PERF["Markdown Cell 3<br/>Hardware Benchmarks"]
        INSTALL["Code Cell 1<br/>Installation Script"]
        RUN["Code Cell 2<br/>Gradio Launch"]
    end
    
    subgraph "Installation Cell Operations"
        PYTHON["Python 3.10 Setup<br/>update-alternatives"]
        UV["uv Package Manager<br/>pip install uv"]
        CLONE["Git Clone<br/>ace-step/ACE-Step"]
        DEPS["Install Dependencies<br/>requirements.txt"]
        HF["Download Checkpoints<br/>huggingface-cli"]
        PKG["Install Package<br/>pip install -e ."]
    end
    
    subgraph "Run Cell Operations"
        CLI["acestep Command<br/>CLI Entry Point"]
        ARGS["Command Arguments<br/>--checkpoint_path<br/>--port 7865<br/>--share true<br/>--bf16"]
        GRADIO["Gradio Server<br/>Public Share Link"]
    end
    
    HEADER --> INTRO
    INTRO --> PERF
    PERF --> INSTALL
    INSTALL --> RUN
    
    INSTALL --> PYTHON
    PYTHON --> UV
    UV --> CLONE
    CLONE --> DEPS
    DEPS --> HF
    HF --> PKG
    
    RUN --> CLI
    CLI --> ARGS
    ARGS --> GRADIO
```

**Sources:** [inference.ipynb:19-143]()

---

## Installation Process

### Installation Cell Breakdown

The first code cell [inference.ipynb:76-123]() performs comprehensive environment setup:

| Operation | Code Reference | Purpose |
|-----------|----------------|---------|
| **Python 3.10 Setup** | [inference.ipynb:93-97]() | Installs Python 3.10 and sets as default via `update-alternatives` |
| **pip Installation** | [inference.ipynb:97]() | Bootstraps pip using `get-pip.py` |
| **Repository Clone** | [inference.ipynb:105-106]() | Clones `ace-step/ACE-Step` from GitHub and changes directory |
| **uv + pyngrok** | [inference.ipynb:109]() | Installs `uv` package manager and `pyngrok` for tunneling |
| **Requirements Install** | [inference.ipynb:110]() | Installs dependencies from obfuscated requirements file path |
| **Dependency Fixes** | [inference.ipynb:111]() | Pins `numpy==1.26.0` to avoid compatibility issues |
| **Checkpoint Download** | [inference.ipynb:112]() | Downloads `ACE-Step/ACE-Step-v1-3.5B` from Hugging Face Hub to `/content/ACE-Step/checkpoints` |
| **Package Installation** | [inference.ipynb:114]() | Installs ACE-Step package in editable mode |
| **Environment Config** | [inference.ipynb:117-118]() | Sets `MPLBACKEND=agg` for headless matplotlib |

### Checkpoint Download Details

The notebook uses `huggingface-cli download` to fetch checkpoints [inference.ipynb:112]():

```bash
huggingface-cli download ACE-Step/ACE-Step-v1-3.5B \
  --local-dir /content/ACE-Step/checkpoints \
  --local-dir-use-symlinks False
```

This downloads approximately 7GB of model weights including the Transformer, DCAE decoder, and Text encoder components.

**Sources:** [inference.ipynb:112]()

---

## Execution Flow Diagram

### Installation to Inference Pipeline

```mermaid
flowchart TD
    START["User Opens Notebook<br/>in Google Colab"] --> SELECT_GPU["Select GPU Runtime<br/>T4/V100/A100"]
    SELECT_GPU --> RUN_INSTALL["Execute Installation Cell<br/>inference.ipynb:76-123"]
    
    RUN_INSTALL --> APT_UPDATE["apt update + install<br/>python3.10"]
    APT_UPDATE --> ALTERNATIVES["update-alternatives<br/>Set Python 3.10"]
    ALTERNATIVES --> BOOTSTRAP_PIP["curl get-pip.py<br/>Bootstrap pip"]
    BOOTSTRAP_PIP --> GIT_CLONE["git clone<br/>ace-step/ACE-Step"]
    
    GIT_CLONE --> CD_REPO["cd /content/ACE-Step"]
    CD_REPO --> INSTALL_UV["pip install uv pyngrok"]
    INSTALL_UV --> UV_INSTALL["uv pip install<br/>requirements.txt"]
    UV_INSTALL --> FIX_NUMPY["uv pip install<br/>numpy==1.26.0"]
    
    FIX_NUMPY --> HF_CLI["huggingface-cli download<br/>ACE-Step-v1-3.5B"]
    HF_CLI --> PIP_EDITABLE["pip install -e ."]
    PIP_EDITABLE --> SET_ENV["export MPLBACKEND=agg"]
    
    SET_ENV --> CLEAR["clear_output()<br/>Hide Installation Logs"]
    CLEAR --> COMPLETE["Print: Installation Complete"]
    
    COMPLETE --> RUN_CELL["Execute Run Cell<br/>inference.ipynb:126-141"]
    RUN_CELL --> ACESTEP_CMD["acestep --checkpoint_path<br/>--port 7865<br/>--share true<br/>--bf16"]
    
    ACESTEP_CMD --> LOAD_MODELS["Load Pipeline Components<br/>Transformer + DCAE + TextEncoder"]
    LOAD_MODELS --> GRADIO_LAUNCH["gr.Blocks.launch()<br/>share=True"]
    GRADIO_LAUNCH --> PUBLIC_URL["Generate Public URL<br/>xxx.gradio.live"]
    
    PUBLIC_URL --> USER_ACCESS["User Accesses UI<br/>in Browser"]
```

**Sources:** [inference.ipynb:76-141]()

---

## Running the Gradio Interface

### Run Cell Configuration

The second code cell [inference.ipynb:126-141]() launches the Gradio server with configurable parameters:

```python
#@title 🚀 Run Gradio UI
bf16 = True # @param {"type":"boolean"}

!acestep --checkpoint_path ./checkpoints/ \
         --port 7865 \
         --device_id 0 \
         --share true \
         --bf16 {bf16}
```

### Command Arguments

| Argument | Value | Purpose |
|----------|-------|---------|
| `--checkpoint_path` | `./checkpoints/` | Path to downloaded model weights [inference.ipynb:133]() |
| `--port` | `7865` | Local port for Gradio server [inference.ipynb:133]() |
| `--device_id` | `0` | GPU device index (always 0 in Colab) [inference.ipynb:133]() |
| `--share` | `true` | Enable public Gradio share link [inference.ipynb:133]() |
| `--bf16` | `{bf16}` | Enable bfloat16 precision (toggleable via form) [inference.ipynb:133]() |

The `--share true` flag is critical for Colab usage as it generates a public `gradio.live` URL accessible from any browser, bypassing Colab's network restrictions [inference.ipynb:133]().

**Sources:** [inference.ipynb:128-133]()

### Precision Toggle

The notebook provides a form parameter `bf16` [inference.ipynb:129]() that controls mixed precision:

- **bf16=True** (default): Uses bfloat16 for faster inference on Ampere+ GPUs (A100, T4)
- **bf16=False**: Uses float32 for compatibility with older GPUs

**Sources:** [inference.ipynb:129]()

---

## Hardware Performance Benchmarks

### Performance Table

The notebook displays hardware benchmarks [inference.ipynb:55-69]() showing Real-Time Factor (RTF) across different GPUs:

| Device | RTF (27 steps) | Time for 60s audio (27 steps) | RTF (60 steps) | Time for 60s audio (60 steps) |
|--------|----------------|-------------------------------|----------------|-------------------------------|
| **NVIDIA RTX 4090** | 34.48× | 1.74 s | 15.63× | 3.84 s |
| **NVIDIA A100** | 27.27× | 2.20 s | 12.27× | 4.89 s |
| **NVIDIA RTX 3090** | 12.76× | 4.70 s | 6.48× | 9.26 s |
| **MacBook M2 Max** | 2.27× | 26.43 s | 1.03× | 58.25 s |

### RTF Interpretation

**Real-Time Factor (RTF)** measures generation speed relative to audio duration:
- RTF = 27.27× means generating 60 seconds of audio takes 60/27.27 = 2.2 seconds [inference.ipynb:69]().
- Higher RTF = faster generation.
- Measured with batch size 1 and 27 steps [inference.ipynb:69]().

### Colab GPU Recommendations

Google Colab provides different GPU tiers. The T4 GPU (free tier) typically provides adequate performance for testing, while A100 (Pro+) provides the best performance [inference.ipynb:7-17]().

**Sources:** [inference.ipynb:55-73]()

---

## Code Entity Mapping

### From Notebook to Codebase

```mermaid
graph LR
    subgraph "Colab Notebook Entities"
        NB_INSTALL["Installation Cell<br/>inference.ipynb:76-123"]
        NB_RUN["Run Cell<br/>inference.ipynb:126-141"]
        NB_CMD["acestep Command<br/>CLI Invocation"]
        NB_ARGS["--checkpoint_path<br/>--share<br/>--bf16"]
    end
    
    subgraph "Codebase Entry Points"
        CLI_MAIN["acestep.cli.main()<br/>CLI Entry Point"]
        CLI_ARGS["parse_args()<br/>Argument Parser"]
        LAUNCH["launch_gradio()<br/>UI Launcher"]
    end
    
    subgraph "Pipeline Loading"
        FACTORY["ACEStepPipeline.from_pretrained()<br/>Model Loader"]
        CKPT_PATH["checkpoint_path Argument<br/>./checkpoints/"]
        BF16_FLAG["bf16 Flag<br/>torch.bfloat16"]
    end
    
    subgraph "Gradio Server"
        BLOCKS["gr.Blocks()<br/>UI Definition"]
        SHARE["launch(share=True)<br/>Public URL"]
        URL["gradio.live Domain<br/>Public Access"]
    end
    
    NB_INSTALL --> NB_RUN
    NB_RUN --> NB_CMD
    NB_CMD --> NB_ARGS
    
    NB_CMD --> CLI_MAIN
    NB_ARGS --> CLI_ARGS
    CLI_ARGS --> LAUNCH
    
    LAUNCH --> FACTORY
    CKPT_PATH --> FACTORY
    BF16_FLAG --> FACTORY
    
    FACTORY --> BLOCKS
    BLOCKS --> SHARE
    SHARE --> URL
```

**Sources:** [inference.ipynb:76-141]()

---

## Checkpoint Download Strategy

### Hugging Face Hub Integration

The notebook uses `huggingface-cli` [inference.ipynb:112]() for several advantages:

| Aspect | Implementation | Benefit |
|--------|----------------|---------|
| **Resume Capability** | Built-in partial download resume | Handles interrupted downloads |
| **Symlink Control** | `--local-dir-use-symlinks False` | Avoids Colab symlink issues |
| **Caching** | Uses Hugging Face cache structure | Efficient storage management |
| **Verification** | Automatic SHA256 validation | Ensures checkpoint integrity |

### Directory Structure

After checkpoint download, the directory structure is organized under `/content/ACE-Step/checkpoints/` [inference.ipynb:112](). This structure matches the expected format for the pipeline's model loading mechanism.

**Sources:** [inference.ipynb:112]()

---

## Troubleshooting Common Issues

### Installation Issues

| Error | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'acestep'` | Package not installed in Python path | Verify [inference.ipynb:114]() executed without errors |
| `FileNotFoundError: checkpoints/transformer/` | Checkpoint download failed | Re-run installation cell [inference.ipynb:112]() |
| `ImportError: numpy.core.multiarray` | NumPy version mismatch | Restart runtime after installation [inference.ipynb:111]() |

### Runtime Issues

| Error | Cause | Solution |
|-------|-------|----------|
| `CUDA out of memory` | Insufficient GPU VRAM | Reduce duration or enable CPU offload |
| `RuntimeError: bf16 not supported` | Older GPU architecture | Set `bf16 = False` in run cell [inference.ipynb:129]() |
| `gradio.live URL not generated` | Network restrictions | Check Colab network settings |

**Sources:** [inference.ipynb:76-141]()

---

## Comparison to Other Interfaces

### Interface Feature Matrix

| Feature | Colab Notebook | Gradio UI | CLI |
|---------|---------------|-----------|-----|
| **Installation Required** | None (cloud-based) | Yes (local) | Yes (local) |
| **GPU Requirement** | Colab-provided | User's hardware | User's hardware |
| **Network Access** | Public share link | Local + optional share | Local only |
| **Customization** | Limited (notebook params) | Full UI controls | Full CLI flags |
| **Persistence** | Session-based | Persistent | Persistent |
| **Setup Time** | ~3-5 minutes | ~10-15 minutes | ~5-10 minutes |

### When to Use Colab

**Best suited for:**
- First-time users exploring ACE-Step.
- Users without local GPU resources.
- Quick experiments and demos.
- Sharing with collaborators via public URL.

**Sources:** [inference.ipynb:1-143]()

---

# Page: Input Parameters and Configuration

# Input Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/components.py](acestep/ui/components.py)
- [examples/default/input_params/output_20250426071706_0_input_params.json](examples/default/input_params/output_20250426071706_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512101839_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512101839_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512115409_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512115409_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json)

</details>



This page provides comprehensive reference documentation for all generation parameters that can be configured when using ACE-Step. These parameters control audio generation behavior across all interfaces (Gradio UI, CLI, and Colab notebooks).

For interface-specific usage instructions, see [Gradio Web Interface](#4.1), [Command-line Interface](#4.2), or [Colab Notebooks](#4.3). For understanding how parameters affect generation tasks, see [Generation Tasks and Modes](#2.2). For scheduler algorithms and their configurations, see [Diffusion Process and Schedulers](#2.4). For guidance mechanisms, see [Guidance Mechanisms](#2.3).

---

## Parameter Categories Overview

ACE-Step parameters are organized into the following functional categories:

```mermaid
graph TB
    subgraph "Input Parameters"
        BASIC["Basic Generation<br/>format, duration, seeds"]
        CONTENT["Content Specification<br/>prompt, lyrics"]
        DIFFUSION["Diffusion Process<br/>infer_step, scheduler_type"]
        GUIDANCE["Guidance Control<br/>guidance_scale, cfg_type"]
        ADVANCED["Advanced Tuning<br/>omega_scale, ERG settings"]
        LORA["LoRA Configuration<br/>lora_name_or_path, weight"]
        A2A["Audio2Audio<br/>ref_audio, strength"]
        TASK["Task-Specific<br/>retake, repaint, edit, extend"]
    end
    
    subgraph "Processing Flow"
        ENCODE["Encoding Phase"]
        DENOISE["Denoising Loop"]
        DECODE["Decoding Phase"]
    end
    
    BASIC --> ENCODE
    CONTENT --> ENCODE
    LORA --> ENCODE
    A2A --> ENCODE
    TASK --> ENCODE
    
    DIFFUSION --> DENOISE
    GUIDANCE --> DENOISE
    ADVANCED --> DENOISE
    
    DENOISE --> DECODE
    BASIC --> DECODE
```

**Sources:** [acestep/ui/components.py:89-847]()

---

## Basic Generation Parameters

These fundamental parameters control output characteristics and reproducibility.

### Audio Duration

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `audio_duration` | float | -1 to 240.0 | -1 | Target audio length in seconds. `-1` enables random duration (30-240s) |

**Behavior:**
- Positive values specify exact duration [acestep/ui/components.py:112-118]()
- `-1` triggers random duration selection within 30-240 second range [acestep/ui/components.py:119]()
- Duration directly affects the generation workload and time costs [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:6-21]()
- Very long durations (>120s) may require overlapped decoding for memory efficiency.

**Sources:** [acestep/ui/components.py:112-121](), [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:6-21]()

---

### Output Format

| Parameter | Type | Options | Default | Description |
|-----------|------|---------|---------|-------------|
| `format` | string | `mp3`, `ogg`, `flac`, `wav` | `wav` | Audio output file format |

**Format Characteristics:**

| Format | Compression | Quality | File Size | Use Case |
|--------|-------------|---------|-----------|----------|
| `wav` | Lossless | Maximum | Largest | Professional audio, further processing |
| `flac` | Lossless | Maximum | Medium | Archival, high-quality distribution |
| `ogg` | Lossy | High | Small | Web streaming, mobile |
| `mp3` | Lossy | High | Small | General distribution, compatibility |

**Sources:** [acestep/ui/components.py:122]()

---

### Random Seeds

| Parameter | Type | Format | Default | Description |
|-----------|------|--------|---------|-------------|
| `manual_seeds` | string | Comma-separated integers | `None` | Seed values for reproducible generation |

**Usage Examples:**
- Single seed: `"42"`
- Multiple seeds for batch: `"1,2,3,4"`
- `None` uses random seeds

**Behavior:**
- Each seed produces a different random noise initialization.
- The actual seeds used are recorded in the output metadata as `actual_seeds` [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:24-26]().
- Same seed + same parameters = identical output (deterministic).
- Multiple seeds generate multiple variations in parallel (if GPU memory allows) [acestep/ui/components.py:74-75]().

**Sources:** [acestep/ui/components.py:230-235](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:24-26]()

---

## Content Specification Parameters

### Text Prompt (Tags)

| Parameter | Type | Format | Max Length | Description |
|-----------|------|--------|------------|-------------|
| `prompt` | string | Comma-separated tags | Variable | Musical style, genre, instruments, mood descriptors |

**Structure:**
```
"<genre>, <instruments>, <tempo>, <mood>, <vocal_style>"
```

**Example Prompts:**
- **Chinese Rap:** "Chorus Hook, Melodic Rap, Ambient Synth Pads, adult, rap, Very Fast, Storytelling, Chinese Rap, male, spoken word, bright, energetic, Melodic Flow, clear, clarity, 130 bpm" [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:4]()
- **Pop:** "pop, rap, electronic, blues, hip-house, rhythm and blues" [examples/default/input_params/output_20250426071706_0_input_params.json:2]()

**Preset Genres:**
The system includes pre-configured genre presets such as "Modern Pop", "Rock", and "Hip Hop" [acestep/ui/components.py:53-64]().

**Sources:** [acestep/ui/components.py:14, 53-70, 163-184](), [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:4]()

---

### Lyrics

| Parameter | Type | Format | Max Length | Description |
|-----------|------|--------|------------|-------------|
| `lyrics` | string | Structured text with section tags | Variable | Song lyrics with structural annotations |

**Lyric Structure Tags:**
Tags like `[verse]`, `[chorus]`, `[bridge]`, `[intro]`, and `[outro]` are used to define the musical structure [acestep/ui/components.py:15-50]().

**Multilingual Support:**
The lyric encoder supports Chinese, English, Japanese, and Korean. Language is detected per line. For example, Chinese rap lyrics can include complex characters and structure [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:5]().

**Sources:** [acestep/ui/components.py:15-50, 185-192](), [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:5]()

---

## Diffusion Process Parameters

### Inference Steps

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `infer_step` | integer | 1-200 | 60 | Number of denoising iterations |

**Quality vs Speed Trade-off:**
Increasing `infer_step` improves quality but linearly increases the `diffusion` time cost [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:7, 21]().

**Sources:** [acestep/ui/components.py:195-202](), [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:7, 21]()

---

### Scheduler Type

| Parameter | Type | Options | Default | Description |
|-----------|------|---------|---------|-------------|
| `scheduler_type` | string | `euler`, `heun`, `pingpong` | `euler` | Diffusion scheduler algorithm |

**Scheduler Comparison:**
- `euler`: Flow-matching Euler, fast and standard [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:9]().
- `heun`: Higher order, more stable but requires 2x evaluations per step.
- `pingpong`: Stochastic SDE sampling.

**Sources:** [acestep/ui/components.py:238-244](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:9]()

---

## Guidance Parameters

### Guidance Scale

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `guidance_scale` | float | 0.0-30.0 | 15.0 | Primary guidance strength |

Higher values (e.g., 15.0) ensure the output strictly follows the text and lyric prompts [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:8]().

**Sources:** [acestep/ui/components.py:203-211](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:8]()

---

### CFG Type and Adaptive Guidance

| Parameter | Type | Options | Default | Description |
|-----------|------|---------|---------|-------------|
| `cfg_type` | string | `cfg`, `apg`, `cfg_star` | `apg` | Guidance mechanism algorithm |
| `omega_scale` | float | -100 to 100 | 10 | Granularity control for APG |

**APG (Adaptive Perceptual Guidance):**
When `cfg_type` is set to `apg`, the `omega_scale` parameter (default 10) controls the granularity of the guidance [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:10-11]().

**ERG (Emphasize and Relax Guidance):**
- `use_erg_tag`: Emphasize prompt tags [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:15]().
- `use_erg_lyric`: Emphasize lyrics [examples/default/input_params/output_20250426071706_0_input_params.json:14]().
- `use_erg_diffusion`: Emphasize the diffusion process [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:17]().

**Sources:** [acestep/ui/components.py:245-276](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:10-17]()

---

## LoRA and Audio2Audio

### LoRA Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_name_or_path` | string | `"none"` | Path to LoRA weights |
| `lora_weight` | float | 1.0 | Strength of LoRA adaptation |

Example configuration for Chinese Rap LoRA: `"/root/sag_train/data/ace_step_v1_chinese_rap_lora"` [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:2]().

**Sources:** [acestep/ui/components.py:128-136](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:2]()

### Audio2Audio Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio2audio_enable` | bool | `False` | Enable reference-guided generation |
| `ref_audio_input` | path | `None` | Reference audio file |
| `ref_audio_strength` | float | 0.5 | Adherence to reference (0.0 to 1.0) |

**Sources:** [acestep/ui/components.py:127, 137-147](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:41-43]()

---

## Task-Specific Reference

| Task | Key Parameters | Purpose |
|------|----------------|---------|
| **Retake** | `retake_seeds`, `retake_variance` | Regenerate with slight variations [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:27-30]() |
| **Repaint** | `repaint_start`, `repaint_end` | Fix specific time segments [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:33-34]() |
| **Edit** | `edit_n_min`, `edit_n_max`, `edit_target_prompt` | Semantic modification of audio [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:35-40]() |

**Sources:** [acestep/ui/components.py:317-847](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:27-40]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRAIN_INSTRUCTION.md](TRAIN_INSTRUCTION.md)
- [config/zh_rap_lora_config.json](config/zh_rap_lora_config.json)
- [convert2hf_dataset.py](convert2hf_dataset.py)
- [trainer.py](trainer.py)

</details>



This page documents the training pipeline for the ACE-Step music generation foundation model. It covers the architecture, components, and workflow of the training system, focusing on LoRA (Low-Rank Adaptation) fine-tuning.

## Overview

The ACE-Step training system is built on PyTorch Lightning for efficient distributed training [trainer.py:1-12](). It implements a diffusion-based approach with flow matching techniques and leverages self-supervised learning (SSL) constraints to align semantic representations during training [trainer.py:143-219](). This enables rapid convergence and high-quality music generation.

```mermaid
flowchart TB
    subgraph "Training System Architecture"
        A["Text2MusicDataset"] --> |"Batches"| B["Pipeline (LightningModule)"]
        B --> C["Model Training Process"]
        C --> D["Checkpoint Saving"]
        
        subgraph "Model Components"
            E["ACEStepTransformer"] 
            F["Music DCAE"]
            G["Text Encoder"]
            H["SSL Models (MERT, HuBERT)"]
        end
        
        subgraph "Training Process"
            I["Data Preprocessing"]
            J["Diffusion Process"]
            K["Loss Calculation"]
            L["Optimization"]
        end
        
        B --> I
        I --> J
        J --> K
        K --> L
        
        E & F & G & H --- C
    end
```

Sources: [trainer.py:36-56](), [trainer.py:67-93](), [TRAIN_INSTRUCTION.md:121-135]()

## Core Components

### Pipeline Class
The `Pipeline` class ([trainer.py:36-632]()) is the central `LightningModule`. It orchestrates the loading of the `ACEStepPipeline` [trainer.py:67-68](), handles the initialization of LoRA adapters via the `peft` library [trainer.py:73-84](), and manages the training step logic.

### Dataset Preparation
Training data must follow a strict format consisting of three files per sample: an audio file (`.mp3`), a characteristics file (`_prompt.txt`), and a lyrics file (`_lyrics.txt`) [TRAIN_INSTRUCTION.md:5-18](). These are converted into a HuggingFace dataset using the `convert2hf_dataset.py` script [convert2hf_dataset.py:5-36]().

For details, see [Dataset Preparation](#5.1).

### LoRA Fine-tuning Process
The system utilizes LoRA to adapt the base model with minimal parameter updates. The process involves calculating standard diffusion losses alongside SSL projection losses from MERT and mHuBERT models to ensure semantic alignment [trainer.py:145-219]().

For details, see [LoRA Fine-tuning Process](#5.2).

## Training Configuration

The training behavior is governed by both command-line arguments and LoRA-specific JSON configurations.

### LoRA Configuration
LoRA parameters like rank (`r`) and `lora_alpha` are defined in a configuration file [config/zh_rap_lora_config.json:1-15](). Target modules typically include attention layers such as `to_q`, `to_k`, and `to_v` [config/zh_rap_lora_config.json:4-13]().

### Training Hyperparameters
Key hyperparameters include:
*   `--learning_rate`: Default `1e-4` [trainer.py:679]().
*   `--max_steps`: Default `2,000,000` [trainer.py:683]().
*   `--shift`: Flow matching shift, default `3.0` [trainer.py:678]().

For details, see [Training Configuration](#5.3).

## Bridging Natural Language to Code Space

The following diagrams illustrate how high-level training concepts map to specific code entities within the ACE-Step repository.

### Data Flow to Code Mapping
This diagram shows how user-provided text files are transformed into tensors used by the `Pipeline` class.

```mermaid
flowchart LR
    subgraph "Natural Language Files"
        A["filename_prompt.txt"]
        B["filename_lyrics.txt"]
    end

    subgraph "Code Entity Space"
        C["convert2hf_dataset.py"]
        D["Text2MusicDataset"]
        E["Pipeline.training_step"]
    end

    A & B --> C
    C --> |"HuggingFace Dataset"| D
    D --> |"tokenized_lyrics / tags"| E
```

Sources: [convert2hf_dataset.py:9-30](), [trainer.py:373-380](), [TRAIN_INSTRUCTION.md:5-18]()

### Model Architecture to LoRA Mapping
This diagram maps the LoRA configuration targets to the internal components of the transformer model.

```mermaid
flowchart TD
    subgraph "LoRA Configuration (JSON)"
        A["target_modules"]
    end

    subgraph "Code Entity Space"
        B["ACEStepTransformer2DModel"]
        C["linear_q / linear_k / linear_v"]
        D["to_q / to_k / to_v"]
        E["speaker_embedder"]
    end

    A --> |"targets"| B
    B --> C
    B --> D
    B --> E
```

Sources: [config/zh_rap_lora_config.json:4-13](), [trainer.py:83-86]()

## Example: Chinese Rap LoRA

The repository includes a case study for the `zh_rap_lora` model. This example demonstrates how to prepare a dataset of Chinese rap, configure the LoRA adapter with a rank of 256 [config/zh_rap_lora_config.json:2](), and execute the training script to produce a specialized style adapter.

For details, see [Example: Chinese Rap LoRA](#5.4).

Sources: [TRAIN_INSTRUCTION.md:100-101](), [config/zh_rap_lora_config.json:1-15]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TRAIN_INSTRUCTION.md](TRAIN_INSTRUCTION.md)
- [acestep/text2music_dataset.py](acestep/text2music_dataset.py)
- [config/zh_rap_lora_config.json](config/zh_rap_lora_config.json)
- [convert2hf_dataset.py](convert2hf_dataset.py)
- [data/test_track_001.mp3](data/test_track_001.mp3)
- [data/test_track_001_lyrics.txt](data/test_track_001_lyrics.txt)
- [data/test_track_001_prompt.txt](data/test_track_001_prompt.txt)
- [zh_lora_dataset/data-00000-of-00001.arrow](zh_lora_dataset/data-00000-of-00001.arrow)
- [zh_lora_dataset/dataset_info.json](zh_lora_dataset/dataset_info.json)
- [zh_lora_dataset/state.json](zh_lora_dataset/state.json)

</details>



## Purpose and Scope

This document provides comprehensive instructions for preparing training data for ACE-Step LoRA fine-tuning. It covers the required file structure, content format specifications, dataset conversion to HuggingFace format, and how the training system consumes the prepared data.

For information about the LoRA training process itself, see [LoRA Fine-tuning Process](#5.2). For training configuration parameters, see [Training Configuration](#5.3).

---

## Overview: Data Flow from Raw Files to Training

The diagram below illustrates the transition from "Natural Language Space" (raw text files and audio) to the "Code Entity Space" where data is structured for the model.

**System Data Flow: Raw to Structured**
```mermaid
flowchart TB
    subgraph "Natural Language Space (Input Files)"
        MP3["test_track_001.mp3<br/>(Raw Audio)"]
        PROMPT["test_track_001_prompt.txt<br/>(Comma-separated tags)"]
        LYRICS["test_track_001_lyrics.txt<br/>(Song lyrics)"]
    end
    
    subgraph "Code Entity Space (Processing)"
        CONVERT["convert2hf_dataset.py"]
        PARSE["create_dataset()<br/>Logic"]
        REPEAT["repeat_count<br/>logic"]
    end
    
    subgraph "HuggingFace Dataset (Storage)"
        ARROW["data-00000-of-00001.arrow<br/>(Apache Arrow format)"]
        STATE["state.json<br/>(metadata)"]
        INFO["dataset_info.json<br/>(schema)"]
    end
    
    subgraph "Training Logic (Execution)"
        DATASET_CLASS["Text2MusicDataset<br/>(acestep/text2music_dataset.py)"]
        DATALOADER["PyTorch DataLoader<br/>(Pipeline.train_dataloader)"]
        TOKENIZER["VoiceBpeTokenizer<br/>(lyric processing)"]
    end
    
    MP3 --> PARSE
    PROMPT --> PARSE
    LYRICS --> PARSE
    
    PARSE --> CONVERT
    CONVERT --> REPEAT
    REPEAT --> ARROW
    REPEAT --> STATE
    REPEAT --> INFO
    
    ARROW --> DATASET_CLASS
    DATASET_CLASS --> DATALOADER
    DATASET_CLASS --> TOKENIZER
    
    style CONVERT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DATASET_CLASS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [convert2hf_dataset.py:1-51](), [acestep/text2music_dataset.py:66-205](), [TRAIN_INSTRUCTION.md:1-99]()

---

## Required File Structure

### File Naming Convention

For each audio sample, **exactly three files** must be present in the data directory with strict naming correspondence [TRAIN_INSTRUCTION.md:6-10]().

| File Type | Naming Pattern | Required | Description |
|-----------|---------------|----------|-------------|
| Audio | `{filename}.mp3` | Yes | Source audio file [TRAIN_INSTRUCTION.md:8]() |
| Prompt | `{filename}_prompt.txt` | Yes | Comma-separated audio characteristic tags [TRAIN_INSTRUCTION.md:9]() |
| Lyrics | `{filename}_lyrics.txt` | Yes | Song lyrics (optional, but recommended) [TRAIN_INSTRUCTION.md:10]() |

**Example Directory Structure:**

```
data/
├── test_track_001.mp3
├── test_track_001_prompt.txt
└── test_track_001_lyrics.txt
```

The converter script [convert2hf_dataset.py:9-32]() enforces this naming convention by:
1. Scanning for all `*.mp3` files using `Path.glob("*.mp3")` [convert2hf_dataset.py:9]().
2. Replacing `.mp3` with `_prompt.txt` and `_lyrics.txt` to find companion files [convert2hf_dataset.py:10-11]().
3. Asserting both companion files exist before adding the sample [convert2hf_dataset.py:13-14]().

**Sources:** [convert2hf_dataset.py:9-14](), [TRAIN_INSTRUCTION.md:6-18]()

---

## File Content Specifications

### Prompt File Format (`*_prompt.txt`)

The prompt file contains comma-separated tags describing audio characteristics. This is the **primary conditioning signal** for generation [TRAIN_INSTRUCTION.md:22-24]().

**Format:** Single line of comma-separated tags.

**Example Content:**
```
melodic techno, male vocal, electronic, emotional, minor key, 124 bpm, synthesizer, driving, atmospheric
```

**Guidelines for creating prompt tags:** [TRAIN_INSTRUCTION.md:30-36]()
- **Genre**: e.g., "rap", "pop", "rock".
- **Vocal Type**: e.g., "male vocal", "female vocal".
- **Instruments**: e.g., "guitar", "piano", "drums".
- **Mood/Energy**: e.g., "energetic", "calm".
- **Tempo/Key**: e.g., "124 bpm", "minor key".

The tags are parsed by splitting on `", "` (comma-space) at [convert2hf_dataset.py:25]() and stored as a list in the dataset.

**Sources:** [convert2hf_dataset.py:15-16,25](), [TRAIN_INSTRUCTION.md:22-36]()

### Lyrics File Format (`*_lyrics.txt`)

The lyrics file contains song lyrics with optional structural annotations.

**Format:** Multi-line text with optional section markers like `[Verse]` or `[Chorus]` [TRAIN_INSTRUCTION.md:38-52]().

**Example Content:**
```
[Verse]
Lately I've been wondering
Why do I do this to myself
```

**Key Points:**
- **Strict naming**: Must follow the `filename_lyrics.txt` pattern [TRAIN_INSTRUCTION.md:55]().
- **JSON files**: Not supported; only simple text files work [TRAIN_INSTRUCTION.md:56]().
- **Normalization**: The training system uses `norm_lyrics` as the key for this data [convert2hf_dataset.py:27]().

**Sources:** [convert2hf_dataset.py:18-19,27](), [TRAIN_INSTRUCTION.md:38-57]()

---

## Dataset Conversion Process

### Running the Conversion Script

The [convert2hf_dataset.py]() script converts raw files to HuggingFace Dataset format [TRAIN_INSTRUCTION.md:59-65]().

```bash
python convert2hf_dataset.py --data_dir "./data" --repeat_count 2000 --output_name "zh_lora_dataset"
```

**Parameters:** [convert2hf_dataset.py:41-45]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--data_dir` | str | `"./data"` | Directory containing MP3, prompt, and lyrics files |
| `--repeat_count` | int | `1` | Number of times to duplicate the dataset (for small datasets) |
| `--output_name` | str | `"zh_lora_dataset"` | Output directory name for the HuggingFace dataset |

**Sources:** [convert2hf_dataset.py:40-47](), [TRAIN_INSTRUCTION.md:60-70]()

### Conversion Logic Flow

The following diagram maps the internal logic of `create_dataset` in `convert2hf_dataset.py` to the data structures it creates.

**Code Entity Association: Dataset Creation**
```mermaid
flowchart TD
    START["Start: create_dataset()"] --> GLOB["Path.glob('*.mp3')"]
    
    subgraph "Loop: for song_path in data_path"
        DERIVE["Derive prompt_path & lyric_path"]
        VAL["os.path.exists() Validation"]
        READ["Read .txt files"]
        DICT["Construct Example Dict"]
    end
    
    GLOB --> DERIVE
    DERIVE --> VAL
    VAL --> READ
    READ --> DICT
    
    DICT --> LIST["all_examples.append()"]
    
    subgraph "Finalization"
        REPEAT["all_examples * repeat_count"]
        HF["Dataset.from_list()"]
        SAVE["ds.save_to_disk()"]
    end
    
    LIST --> REPEAT
    REPEAT --> HF
    HF --> SAVE
    
    style DICT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HF fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Implementation Details:**
1. **File Discovery:** Uses `Path.glob("*.mp3")` [convert2hf_dataset.py:9]().
2. **Tag Parsing:** Splits prompt string on `", "` to create list [convert2hf_dataset.py:25]().
3. **Dataset Repetition:** Multiplies example list before conversion to ensure enough steps for small datasets [convert2hf_dataset.py:35]().

**Sources:** [convert2hf_dataset.py:5-36](), [TRAIN_INSTRUCTION.md:67-72]()

---

## HuggingFace Dataset Schema

### Feature Schema

The dataset schema defined in `dataset_info.json` contains the following features [zh_lora_dataset/dataset_info.json:4-29]():

| Feature | Type | Description | Populated By |
|---------|------|-------------|--------------|
| `keys` | `string` | Unique identifier (filename stem) | [convert2hf_dataset.py:21]() |
| `filename` | `string` | Path to MP3 file | [convert2hf_dataset.py:24]() |
| `tags` | `Sequence[string]` | Array of parsed prompt tags | [convert2hf_dataset.py:25]() |
| `speaker_emb_path`| `string` | (Empty, not used) | [convert2hf_dataset.py:26]() |
| `norm_lyrics` | `string` | Full lyrics text | [convert2hf_dataset.py:27]() |
| `recaption` | `dict` | (Empty, not used) | [convert2hf_dataset.py:28]() |

**Sources:** [zh_lora_dataset/dataset_info.json:4-29](), [convert2hf_dataset.py:22-29](), [TRAIN_INSTRUCTION.md:76-98]()

---

## Dataset Loading in Training System

### Text2MusicDataset Class

The training system loads the prepared dataset through the `Text2MusicDataset` class [acestep/text2music_dataset.py:66]().

**Key Initialization Steps:**
- **Language Segmentation**: Uses `LangSegment` to detect primary languages [acestep/text2music_dataset.py:97, 231-253]().
- **Lyric Tokenization**: Uses `VoiceBpeTokenizer` to convert `norm_lyrics` into token IDs [acestep/text2music_dataset.py:201, 254]().
- **Silence Filtering**: Uses `is_silent_audio` to discard samples with high silence ratios [acestep/text2music_dataset.py:21-38]().

**Supported Languages:**
The dataset supports multiple languages including English (`en`), Chinese (`zh`), Japanese (`ja`), and Korean (`ko`) [acestep/text2music_dataset.py:42-60]().

**Sources:** [acestep/text2music_dataset.py:21-60, 66-205, 231-254]()

---

## Important Constraints and Limitations

- **Strict Naming**: must follow `filename.mp3`, `filename_prompt.txt`, `filename_lyrics.txt` [TRAIN_INSTRUCTION.md:55]().
- **No JSON Support**: The converter only reads simple text files for prompts and lyrics [TRAIN_INSTRUCTION.md:56-57]().
- **Silence Threshold**: Samples with >95% silence (default) are discarded during training [acestep/text2music_dataset.py:21-38]().
- **Repeat Count**: For small datasets, use a high `repeat_count` (e.g., 2000) to ensure the model sees the data enough times within the `max_steps` [TRAIN_INSTRUCTION.md:64, 69]().

**Sources:** [TRAIN_INSTRUCTION.md:54-57, 67-69](), [acestep/text2music_dataset.py:21-38]()

---

# Page: LoRA Fine-tuning Process

# LoRA Fine-tuning Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer-api.py](trainer-api.py)
- [trainer.py](trainer.py)

</details>



This document provides a comprehensive technical guide for fine-tuning the ACE-Step model using Low-Rank Adaptation (LoRA). It details the implementation within the `Pipeline` module, the integration of Self-Supervised Learning (SSL) losses, and optimization strategies for creating specialized adapters.

## Introduction to LoRA Fine-tuning

LoRA (Low-Rank Adaptation) is a technique that allows efficient fine-tuning of large models by freezing the pre-trained weights and injecting trainable rank decomposition matrices into the Transformer layers [trainer.py:72-83](). In ACE-Step, LoRA is primarily used to adapt the `ACEStepTransformer2DModel` for specific tasks such as vocal synthesis or genre-specific generation [README.md:92-119]().

The fine-tuning process is orchestrated by the `Pipeline` class (a `LightningModule`), which manages the base model loading, adapter injection, and loss calculation [trainer.py:36-56]().

### Data Flow and Architecture

The following diagram illustrates how the LoRA fine-tuning process bridges the high-level task requirements with the specific code entities in the `trainer.py` and `acestep` package.

```mermaid
graph TD
    subgraph "Data Preparation"
        DS["Text2MusicDataset"]
        DL["DataLoader"]
    end

    subgraph "LightningModule: Pipeline"
        direction TB
        Base["ACEStepPipeline (Frozen)"]
        Trans["ACEStepTransformer2DModel"]
        PEFT["PEFT / LoraConfig"]
        SSL["SSL Models (MERT / mHuBERT)"]
    end

    subgraph "Training Loop"
        Step["training_step()"]
        Loss["compute_loss()"]
        Opt["configure_optimizers()"]
    end

    DS --> DL
    DL --> Step
    PEFT --> Trans
    Base --> Trans
    Trans --> Step
    SSL --> Loss
    Step --> Loss
    Loss --> Opt
    Opt --> Trans
```
Sources: [trainer.py:36-143](), [trainer.py:534-560](), [text2music_dataset.py:52-60]()

## Pipeline Module Implementation

The `Pipeline` class in `trainer.py` is the central hub for the training process. It inherits from `pytorch_lightning.LightningModule` and handles model initialization, LoRA setup, and the training step [trainer.py:36-37]().

### LoRA Adapter Injection
The adapter is added to the transformer using the `peft` library. The `Pipeline` class loads a JSON configuration and applies it to the `ace_step_transformer` [trainer.py:73-86]().

```python
# From trainer.py:73-86
with open(lora_config_path, encoding="utf-8") as f:
    lora_config = json.load(f)
lora_config = LoraConfig(**lora_config)
transformers.add_adapter(adapter_config=lora_config, adapter_name=adapter_name)
self.transformers = transformers
```

### Key Components Initialization
During initialization, the pipeline loads the frozen components and the trainable transformer [trainer.py:67-93]():
- **Frozen**: `music_dcae` (Audio Autoencoder) and `text_encoder_model` (UMT5).
- **Trainable**: `ace_step_transformer` (with LoRA adapters).
- **SSL Supervision**: `mert_model` and `hubert_model` are loaded to provide additional training signals [trainer.py:98-141]().

Sources: [trainer.py:36-143]()

## SSL Losses and Training Objectives

A unique feature of the ACE-Step fine-tuning process is the use of Self-Supervised Learning (SSL) losses to maintain audio quality and semantic consistency during adaptation.

### MERT and mHuBERT Integration
The trainer uses `MERT-v1-330M` and `mHuBERT-147` as teacher models [trainer.py:100-133](). These models extract features from the ground truth audio, which are then compared against the features extracted from the latents predicted by the transformer.

### Loss Calculation Logic
The total loss is a combination of the Flow Matching loss and SSL-based constraints [trainer.py:634-673]():

1.  **Flow Matching Loss**: The standard objective for the diffusion/flow-matching process [trainer.py:634-640]().
2.  **SSL Consistency Loss**: Calculated using the `infer_mert_ssl` and `infer_mhubert_ssl` methods [trainer.py:145-245]().

```mermaid
graph LR
    subgraph "Input Space"
        Latent["target_latents (DCAE)"]
        Audio["target_wavs (48kHz)"]
    end

    subgraph "Feature Extraction"
        MERT["MERT (24kHz)"]
        HuBERT["mHuBERT (16kHz)"]
    end

    subgraph "Loss Space"
        FMLoss["Flow Matching Loss"]
        SSLLoss["SSL Feature Loss"]
    end

    Latent --> FMLoss
    Audio --> MERT
    Audio --> HuBERT
    MERT --> SSLLoss
    HuBERT --> SSLLoss
```
Sources: [trainer.py:145-245](), [trainer.py:634-673]()

## Optimization Strategies

Fine-tuning a large-scale music model requires specific optimization strategies to manage memory and ensure stability.

### Optimizer Configuration
The `configure_optimizers` method specifically targets only the parameters that require gradients (the LoRA weights) [trainer.py:307-316](). It uses `AdamW` with a weight decay of 1e-2 [trainer.py:43]().

### Memory Management
To fit the training process on consumer GPUs, the pipeline employs several techniques:
- **Gradient Checkpointing**: Enabled on the transformer via `transformers.enable_gradient_checkpointing()` [trainer.py:71]().
- **Mixed Precision**: Supported via PyTorch Lightning's trainer flags (e.g., `bf16-mixed`) [trainer.py:33]().
- **Frozen Encoders**: The DCAE and Text Encoder are moved to CPU or kept frozen to save VRAM [trainer.py:88-92]().

### Timestep Sampling
The training process uses a `logit_normal` timestep density by default [trainer.py:48](). This strategy samples timesteps where the model's learning is most critical, improving the efficiency of the flow-matching training [trainer.py:590-605]().

Sources: [trainer.py:43-52](), [trainer.py:71](), [trainer.py:307-316](), [trainer.py:590-605]()

## Step-by-Step Training Execution

The execution flow within the `training_step` of the `Pipeline` class follows this sequence:

1.  **Data Retrieval**: Fetch batch containing latents, text embeddings, and audio [trainer.py:534-540]().
2.  **Noise Addition**: Sample a timestep $t$ and add noise to the latents based on the flow-matching scheduler [trainer.py:590-610]().
3.  **Forward Pass**: Pass the noisy latents and conditions (text, speaker, lyrics) through the `transformers` [trainer.py:615-628]().
4.  **Loss Computation**: 
    - Compute the distance between predicted noise and added noise [trainer.py:634-640]().
    - (Optional) Compute SSL losses if `ssl_coeff > 0` [trainer.py:642-655]().
5.  **Backpropagation**: Update LoRA weights via the Lightning `Trainer` [trainer.py:3-11]().

| Parameter | Function | Source |
| :--- | :--- | :--- |
| `learning_rate` | Sets the initial LR for AdamW | [trainer.py:39]() |
| `lora_config_path` | Path to the JSON file defining rank and target modules | [trainer.py:54]() |
| `ssl_coeff` | Weight of the SSL feature loss | [trainer.py:49]() |
| `shift` | Flow-matching scheduler shift parameter | [trainer.py:45]() |

Sources: [trainer.py:36-56](), [trainer.py:534-673]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRAIN_INSTRUCTION.md](TRAIN_INSTRUCTION.md)
- [config/zh_rap_lora_config.json](config/zh_rap_lora_config.json)
- [convert2hf_dataset.py](convert2hf_dataset.py)
- [trainer.py](trainer.py)

</details>



This document specifies the configuration parameters for training LoRA adapters on ACE-Step models. It covers LoRA-specific settings, training hyperparameters, optimization strategies, and infrastructure configuration. For information about dataset preparation, see [Dataset Preparation](#5.1). For the complete training process workflow, see [LoRA Fine-tuning Process](#5.2).

---

## LoRA Configuration Parameters

LoRA (Low-Rank Adaptation) configuration is specified in a JSON file that defines the adapter architecture and target modules. The configuration is loaded during `Pipeline` initialization and applied to the transformer model.

### Configuration File Structure

The LoRA configuration follows the `peft.LoraConfig` schema:

```json
{
    "r": 256,
    "lora_alpha": 32,
    "target_modules": [
        "speaker_embedder",
        "linear_q",
        "linear_k",
        "linear_v",
        "to_q",
        "to_k",
        "to_v",
        "to_out.0"
    ],
    "use_rslora": true
}
```

**Sources:** [config/zh_rap_lora_config.json:1-15]()

### Parameter Definitions

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `r` | int | LoRA rank - dimensionality of low-rank matrices | 16-256 (higher = more capacity, more VRAM) |
| `lora_alpha` | int | Scaling factor for LoRA weights (alpha/r determines effective learning rate) | 16-64 |
| `target_modules` | list[str] | Module names to apply LoRA adaptation | See table below |
| `use_rslora` | bool | Use rank-stabilized LoRA (recommended for higher ranks) | true/false |

### Target Modules

The following modules in `ACEStepTransformer2DModel` can be targeted for LoRA adaptation:

| Module Name | Component | Purpose |
|-------------|-----------|---------|
| `speaker_embedder` | Speaker embedding layer | Adapt speaker conditioning |
| `linear_q`, `linear_k`, `linear_v` | Attention projections | Query/Key/Value transformations |
| `to_q`, `to_k`, `to_v` | Alternative attention projections | Used in some attention blocks |
| `to_out.0` | Attention output projection | Final attention layer output |

**Memory Considerations:**

For VRAM-constrained scenarios (e.g., consumer GPUs), it is recommended to reduce the rank `r` and `lora_alpha` parameters.

```python
# For VRAM-constrained scenarios, reduce rank:
{
    "r": 16,
    "lora_alpha": 32,
    "target_modules": ["linear_q", "linear_k", "linear_v", "to_out.0"]
}
```

LoRA configuration is loaded and applied at [trainer.py:73-84]():

```python
with open(lora_config_path, encoding="utf-8") as f:
    lora_config = json.load(f)
lora_config = LoraConfig(**lora_config)
transformers.add_adapter(adapter_config=lora_config, adapter_name=adapter_name)
```

**Sources:** [trainer.py:73-84](), [config/zh_rap_lora_config.json:1-15](), [TRAIN_INSTRUCTION.md:100-118]()

---

## Training Hyperparameters

### Pipeline Initialization Parameters

The `Pipeline` class (inheriting from `LightningModule`) accepts hyperparameters that control the training process:

```mermaid
graph LR
    subgraph "Pipeline_Initialization" [Pipeline.__init__]
        LR["learning_rate<br/>default: 1e-4"]
        WD["weight_decay<br/>default: 1e-2"]
        MS["max_steps<br/>default: 200000"]
        WS["warmup_steps<br/>default: 10"]
        SSL["ssl_coeff<br/>default: 1.0"]
        SHIFT["shift<br/>default: 3.0"]
        TS["timestep_densities_type<br/>default: logit_normal"]
    end
    
    subgraph "Training_Logic" [Execution Context]
        OPT["AdamW_Optimizer"]
        SCHED["Linear_LR_Scheduler"]
        FLOW["FlowMatchEulerDiscreteScheduler"]
        LOSS["Loss_Computation"]
    end
    
    LR --> OPT
    WD --> OPT
    MS --> SCHED
    WS --> SCHED
    SHIFT --> FLOW
    TS --> FLOW
    SSL --> LOSS
```

**Core Training Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | float | 1e-4 | Initial learning rate for AdamW optimizer |
| `weight_decay` | float | 1e-2 | L2 regularization coefficient |
| `max_steps` | int | 200000 | Maximum training steps before termination |
| `warmup_steps` | int | 10 | Linear warmup steps before decay begins |

**Sources:** [trainer.py:36-56]()

### Optimizer Configuration

The optimizer uses AdamW with custom beta values optimized for music generation:

```python
optimizer = torch.optim.AdamW(
    params=[{"params": trainable_params}],
    lr=self.hparams.learning_rate,
    weight_decay=self.hparams.weight_decay,
    betas=(0.8, 0.9),  # Custom beta values
)
```

**Beta values `(0.8, 0.9)` differ from PyTorch default `(0.9, 0.999)` to provide:**
- Faster adaptation to music data characteristics
- Reduced momentum accumulation for LoRA parameters

**Sources:** [trainer.py:413-424]()

### Learning Rate Schedule

The training implements a two-phase learning rate schedule via `lr_lambda`:

```mermaid
graph LR
    subgraph "Phase_1_Warmup"
        START["Step 0<br/>LR = 0"]
        WARM["Step warmup_steps<br/>LR = learning_rate"]
    end
    
    subgraph "Phase_2_Decay"
        WARM2["Step warmup_steps<br/>LR = learning_rate"]
        END["Step max_steps<br/>LR = 0"]
    end
    
    START -->|"Linear Increase"| WARM
    WARM2 -->|"Linear Decrease"| END
```

**Implementation:**

```python
def lr_lambda(current_step):
    if current_step < warmup_steps:
        # Linear warmup from 0 to learning_rate
        return float(current_step) / float(max(1, warmup_steps))
    else:
        # Linear decay from learning_rate to 0
        progress = float(current_step - warmup_steps) / float(
            max(1, max_steps - warmup_steps)
        )
        return max(0.0, 1.0 - progress)
```

**Sources:** [trainer.py:429-442]()

---

## Model-Specific Training Parameters

### Flow Matching Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `shift` | float | 3.0 | Timestep shift for flow matching scheduler (controls noise schedule steepness) |
| `T` | int | 1000 | Number of training timesteps |
| `timestep_densities_type` | str | "logit_normal" | Timestep sampling distribution |
| `logit_mean` | float | 0.0 | Mean for logit-normal distribution |
| `logit_std` | float | 1.0 | Standard deviation for logit-normal distribution |

**Timestep Sampling Implementation:**

The `logit_normal` sampling follows the approach used in high-performance diffusion models for non-uniform timestep distribution:

```python
# Sample from normal distribution
u = torch.normal(mean=logit_mean, std=logit_std, size=(bsz,))
# Map through sigmoid to [0,1]
u = torch.nn.functional.sigmoid(u)
# Convert to timestep indices
indices = (u * self.scheduler.config.num_train_timesteps).long()
timesteps = self.scheduler.timesteps[indices]
```

**Sources:** [trainer.py:45-48](), [trainer.py:468-486]()

### SSL Supervision Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ssl_coeff` | float | 1.0 | Coefficient for SSL projection losses (MERT + mHuBERT) |

**Loss Composition:**

The system calculates a `total_loss` by combining denoising loss with Self-Supervised Learning (SSL) constraints from `mert_model` and `hubert_model`.

**Sources:** [trainer.py:49](), [trainer.py:143](), [trainer.py:575-586]()

---

## Gradient Management

### Gradient Clipping

Gradient clipping prevents training instability from exploding gradients and is configured in the `Trainer` initialization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gradient_clip_val` | float | 0.5 | Maximum gradient norm |
| `gradient_clip_algorithm` | str | "norm" | Clipping algorithm (norm-based) |

### Gradient Accumulation

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `accumulate_grad_batches` | int | 1 | Number of batches to accumulate before optimizer step |

**Effective batch size** = `batch_size_per_device × accumulate_grad_batches × num_devices`

**Sources:** [TRAIN_INSTRUCTION.md:140-145](), [trainer.py:842-856]()

---

## Conditioning Dropout (CFG Training)

The training applies classifier-free guidance (CFG) preparation by randomly dropping conditioning signals in the `training_step`:

| Conditioning Type | Dropout Rate | Implementation |
|------------------|--------------|----------------|
| Text prompts | 15% | [trainer.py:352-363]() |
| Speaker embeddings | 50% | [trainer.py:365-375]() |
| Lyrics | 15% | [trainer.py:377-392]() |

**Rationale:** Speaker embeddings have a higher dropout (50%) to ensure the model does not overfit to specific timbres and can generate diverse audio.

**Sources:** [trainer.py:352-392]()

---

## Infrastructure Configuration

### Multi-GPU and Precision Settings

```mermaid
graph TB
    subgraph "Infrastructure_Config" [Training Infrastructure]
        DEV["devices<br/>(Number of GPUs)"]
        NODES["num_nodes<br/>(Number of machines)"]
        PREC["precision<br/>(32/16/bf16)"]
        STRAT["strategy<br/>(ddp_find_unused_parameters_true)"]
    end
    
    subgraph "Lightning_Trainer" [PyTorch Lightning Trainer]
        DIST["Distributed_Data_Parallel"]
        AMP["Automatic_Mixed_Precision"]
    end
    
    DEV --> DIST
    NODES --> DIST
    PREC --> AMP
    STRAT --> DIST
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `devices` | int | 1 | Number of GPUs per node |
| `num_nodes` | int | 1 | Number of compute nodes |
| `precision` | str | "32" | Training precision (32/16/bf16-mixed) |

**Sources:** [trainer.py:842-856](), [TRAIN_INSTRUCTION.md:147-148]()

### Checkpoint and Logging Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `every_n_train_steps` | int | 2000 | Checkpoint save frequency |
| `logger_dir` | str | "./exps/logs/" | TensorBoard log directory |
| `exp_name` | str | "chinese_rap_lora" | Experiment name (used for subdirectories) |

**Checkpoint Saving:**

LoRA adapters are saved using the `save_lora_adapter` method on the `transformers` object.

**Sources:** [trainer.py:605-614](), [trainer.py:832-856]()

---

## Evaluation Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `every_plot_step` | int | 2000 | Frequency of evaluation audio generation |

During evaluation, the model generates predicted audio files (`pred_wav_...`) alongside the ground truth (`target_wav_...`) for manual inspection.

**Sources:** [trainer.py:777-817](), [TRAIN_INSTRUCTION.md:152-156]()

---

## Complete Configuration Example

### Command-line Arguments

```bash
python trainer.py \
    --learning_rate 1e-4 \
    --num_workers 8 \
    --max_steps 2000000 \
    --every_n_train_steps 2000 \
    --dataset_path "./zh_lora_dataset" \
    --exp_name "chinese_rap_lora" \
    --precision "32" \
    --accumulate_grad_batches 1 \
    --devices 1 \
    --num_nodes 1 \
    --logger_dir "./exps/logs/" \
    --checkpoint_dir "./checkpoints" \
    --gradient_clip_val 0.5 \
    --gradient_clip_algorithm "norm" \
    --every_plot_step 2000 \
    --lora_config_path "config/zh_rap_lora_config.json" \
    --shift 3.0
```

### Configuration Data Flow

```mermaid
graph TB
    subgraph "Input_Space" [Config Inputs]
        LORA["lora_config.json"]
        ARGS["CLI_Arguments"]
    end
    
    subgraph "Model_Space" [Pipeline Class]
        TRANS["ACEStepTransformer2DModel<br/>(with LoRA Adapter)"]
        DCAE["MusicDCAE<br/>(Frozen)"]
        SSL["MERT_v1_330M<br/>(Frozen)"]
    end
    
    subgraph "Execution_Space" [Training Step]
        DATA["Text2MusicDataset"]
        SCHED["FlowMatchScheduler"]
        LOSS["Denoising_Loss + SSL_Loss"]
    end
    
    LORA --> TRANS
    ARGS --> SCHED
    ARGS --> LOSS
    
    DATA --> TRANS
    TRANS --> LOSS
    SSL --> LOSS
```

**Sources:** [trainer.py:820-863](), [trainer.py:37-142](), [convert2hf_dataset.py:5-36]()

---

# Page: Example: Chinese Rap LoRA

# Example: Chinese Rap LoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ZH_RAP_LORA.md](ZH_RAP_LORA.md)
- [examples/zh_rap_lora/input_params/output_20250512101839_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512101839_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512115409_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512115409_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250513050200_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513050200_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250513060150_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513060150_0_input_params.json)
- [zh_lora_dataset/data-00000-of-00001.arrow](zh_lora_dataset/data-00000-of-00001.arrow)
- [zh_lora_dataset/dataset_info.json](zh_lora_dataset/dataset_info.json)
- [zh_lora_dataset/state.json](zh_lora_dataset/state.json)

</details>



This page provides a case study of training and using a LoRA adapter for Chinese rap and hip-hop music generation. It documents the complete workflow from data preparation through training to inference, using the `zh_rap_lora` model as a concrete example. For general LoRA training concepts, see **5.2 LoRA Fine-tuning Process**. For training configuration parameters, see **5.3 Training Configuration**.

---

## Overview

The Chinese Rap LoRA (`zh_rap_lora`) is a LoRA adapter trained on curated Chinese rap and hip-hop datasets to improve:

- **Chinese lyric pronunciation accuracy** - Better phonetic rendering of Chinese characters [ZH_RAP_LORA.md:4]().
- **Hip-hop style adherence** - Enhanced generation of rap flow patterns and hip-hop instrumentation [ZH_RAP_LORA.md:5]().
- **Vocal performance diversity** - Wider range of rap delivery styles (mumble rap, chopper rap, melodic rap, etc.) [ZH_RAP_LORA.md:6]().

The model is distributed at checkpoint `/root/sag_train/data/ace_step_v1_chinese_rap_lora_100k` and can be loaded into any `ACEStepPipeline` instance using the `load_lora()` method [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:2]().

**Key Characteristics:**
- **Training steps**: 100,000 [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:2]().
- **Specialized prompt tags**: Optimized for `vocal_timbre` and `techniques` [ZH_RAP_LORA.md:15-26]().

**Sources:** [ZH_RAP_LORA.md:1-39](), [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:1-45]()

---

## Data Preparation

### Dataset Structure
The training data for the Chinese Rap LoRA is organized into a HuggingFace dataset format, typically containing audio paths, tags, and normalized lyrics.

**Dataset Schema:**
| Field | Type | Description |
|-------|------|-------------|
| `keys` | `string` | Unique identifier for the track [zh_lora_dataset/dataset_info.json:5-8]() |
| `filename` | `string` | Path to the source audio file [zh_lora_dataset/dataset_info.json:9-12]() |
| `tags` | `Sequence` | List of descriptive musical tags [zh_lora_dataset/dataset_info.json:13-19]() |
| `norm_lyrics` | `string` | Processed lyrics with tokenization markers [zh_lora_dataset/dataset_info.json:24-27]() |
| `speaker_emb_path` | `string` | Path to pre-computed speaker embeddings [zh_lora_dataset/dataset_info.json:20-23]() |

**Sources:** [zh_lora_dataset/dataset_info.json:1-32](), [zh_lora_dataset/state.json:1-13]()

### Prompt Engineering for Rap
The `zh_rap_lora` model responds to specific descriptive dimensions to fine-tune vocal outputs.

- **Vocal Timbre**: Describes the inherent qualities of the voice (e.g., *Bright, nasal, gritty, husky, resonant*) [ZH_RAP_LORA.md:17-18]().
- **Rap Techniques**: Specific flows such as `mumble rap`, `chopper rap`, `trap flow`, or `double-time rap` [ZH_RAP_LORA.md:22]().
- **Vocal Effects**: Effects like `auto-tune`, `reverb`, and `distortion` [ZH_RAP_LORA.md:23]().
- **Delivery Styles**: Methods like `whispered`, `shouted`, or `spoken word` [ZH_RAP_LORA.md:24]().

**Sources:** [ZH_RAP_LORA.md:15-26]()

---

## Generation Case Studies

### 1. High-Speed Lyrical Rap
This example demonstrates the model's ability to handle fast "chopper" style delivery and complex phonetic sequences.

- **Prompt**: `singing, bright, slightly nasal, energetic, spoken word, young adult, male, rap music` [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:4]().
- **Lyrics Strategy**: Use of repetitive phonetic patterns ("Rapatapa tap tap") to test flow consistency [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:5]().
- **Parameters**: `guidance_scale: 15`, `omega_scale: 10`, `cfg_type: "apg"` [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:8-11]().

### 2. Lo-Fi Melancholic Rap
Demonstrates emotional depth and slower, "lazy" rhythms.

- **Prompt**: `Lo-Fi Hip Hop, 100-120 BPM, Keyboard Chords, Male Rap, Lazy Rhythm, Melancholy, Rap` [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:4]().
- **Lyrics**: Detailed Chinese narrative regarding betrayal and revenge [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:5]().
- **Guidance**: `guidance_interval: 0.65` [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:12]().

### 3. Regional Dialect (Northeastern Chinese)
The model can be prompted for specific regional accents or dialects.

- **Prompt**: `东北话 (Northeastern Dialect), Satirical Hip Hop, syncopated flow, energetic` [examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json:4]().
- **Lyrics**: Uses regional slang and rhythmic structures specific to Northeastern Chinese storytelling [examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json:5]().

**Sources:** [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:1-45](), [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:1-45](), [examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json:1-45]()

---

## Technical Implementation

### Inference Data Flow
The following diagram illustrates how the `ACEStepPipeline` utilizes the LoRA weights during a `text2music` task.

```mermaid
graph TD
    subgraph "Input Space"
        P["Prompt: 'Rap, energetic'"]
        L["Lyrics: '[Verse] ...'"]
        LORAPATH["lora_name_or_path"]
    end

    subgraph "ACEStepPipeline"
        direction TB
        LOAD["load_lora()"]
        TRANSFORMER["ACEStepTransformer2DModel"]
        DCAE["Music DCAE Decoder"]
    end

    subgraph "Execution"
        SCHED["Euler Scheduler"]
        ERG["ERG (Emphasize and Relax Guidance)"]
    end

    LORAPATH --> LOAD
    LOAD --> TRANSFORMER
    P --> TRANSFORMER
    L --> TRANSFORMER
    TRANSFORMER --> SCHED
    SCHED --> ERG
    ERG --> DCAE
    DCAE --> WAV["output.wav"]
```

**Sources:** [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:2-17](), [ZH_RAP_LORA.md:8-15]()

### Code Entity Association
This diagram maps the parameters found in the example JSON files to the functional logic within the codebase.

```mermaid
graph LR
    subgraph "JSON Config (input_params.json)"
        GS["guidance_scale: 15"]
        OS["omega_scale: 10"]
        ST["scheduler_type: 'euler'"]
        ERG_T["use_erg_tag: true"]
    end

    subgraph "Code Logic"
        APG["Adaptive Projective Guidance"]
        SCHED_CLASS["EulerDiscreteScheduler"]
        GUIDE_LOGIC["ERG Logic"]
    end

    GS --> APG
    OS --> APG
    ST --> SCHED_CLASS
    ERG_T --> GUIDE_LOGIC
```

**Sources:** [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:8-17]()

---

## Performance Metrics

Generation efficiency for the Chinese Rap LoRA remains high, even for long-duration tracks.

| Task Component | Time (Seconds) | Description |
|----------------|----------------|-------------|
| Preprocess | ~0.03 - 3.6 | Text encoding and lyric tokenization [examples/zh_rap_lora/input_params/output_20250513060150_0_input_params.json:20]() |
| Diffusion | ~16.4 - 35.7 | Latent generation (60 steps) [examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json:21]() |
| Latent2Audio | ~1.5 - 1.9 | DCAE decoding to WAV [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:22]() |

*Note: For a 202-second track, total inference time is approximately 25 seconds, achieving a significant Real-Time Factor (RTF).*

**Sources:** [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:19-23](), [examples/zh_rap_lora/input_params/output_20250513060150_0_input_params.json:19-23](), [examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json:19-23]()

---

# Page: Deployment and Optimization

# Deployment and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [acestep/cpu_offload.py](acestep/cpu_offload.py)
- [docker-compose.yaml](docker-compose.yaml)
- [infer.py](infer.py)

</details>



This document covers deployment strategies for ACE-Step in production environments and optimization techniques to maximize inference performance. The system supports containerized deployment via Docker and provides multiple optimization strategies to reduce memory usage and increase throughput.

## Deployment Architecture

ACE-Step supports three primary deployment scenarios: local development, containerized deployment with Docker, and cloud deployment via Colab notebooks. Each scenario provides different trade-offs between ease of setup, resource management, and production readiness.

**Deployment Architecture Overview**

```mermaid
graph TB
    subgraph "Local Development"
        LocalPy["Python 3.10+"]
        LocalVenv["Virtual Environment"]
        LocalCkpt["Checkpoints Directory"]
        LocalPy --> LocalVenv
        LocalVenv --> LocalCkpt
    end
    
    subgraph "Docker Deployment"
        DockerFile["Dockerfile"]
        DockerCompose["docker-compose.yaml"]
        
        subgraph "Container Runtime"
            NvidiaRuntime["NVIDIA Runtime"]
            Volumes["Persistent Volumes"]
            GradioSrv["Gradio Server :7865"]
            HealthCheck["Health Check Endpoint"]
        end
        
        DockerFile --> DockerCompose
        DockerCompose --> NvidiaRuntime
        NvidiaRuntime --> Volumes
        NvidiaRuntime --> GradioSrv
        GradioSrv --> HealthCheck
    end
    
    subgraph "Model Distribution"
        HFHub["Hugging Face Hub"]
        LocalCache["~/.cache/ace-step/"]
    end
    
    LocalCkpt --> HFHub
    Volumes --> HFHub
    HFHub --> LocalCache
    
    style NvidiaRuntime fill:#e1f5ff
    style HFHub fill:#e1ffe1
```

Sources: [Dockerfile:1-64](), [docker-compose.yaml:1-34]()

All deployment scenarios rely on the Hugging Face Hub for model distribution. The 3.5B parameter model weights are downloaded automatically on first run rather than being bundled with the Python package.

## Docker Deployment

Docker deployment provides a production-ready containerized environment with GPU support and persistent storage. The provided Docker configuration uses NVIDIA's CUDA 12.6 runtime as the base image.

For detailed instructions, see [Docker Deployment](#6.1).

**Docker Container Architecture**

```mermaid
graph TB
    subgraph "Base Image"
        CudaBase["nvidia/cuda:12.6.0-runtime-ubuntu22.04"]
    end
    
    subgraph "Container Setup"
        PythonInstall["Python 3.10 + Dependencies"]
        VenvSetup["/opt/venv Virtual Environment"]
        RepoClone["Git Clone ACE-Step Repo"]
        PipInstall["pip install -e ."]
    end
    
    subgraph "Runtime Configuration"
        NonRoot["Non-root User (appuser)"]
        VolumeMounts["Volume Mounts"]
        
        CheckpointsVol["/app/checkpoints"]
        OutputsVol["/app/outputs"]
        LogsVol["/app/logs"]
    end
    
    subgraph "Service Exposure"
        Port7865["Port 7865 (Gradio)"]
        HealthEndpoint["Health Check: curl localhost:7865/"]
    end
    
    CudaBase --> PythonInstall
    PythonInstall --> VenvSetup
    VenvSetup --> RepoClone
    RepoClone --> PipInstall
    PipInstall --> NonRoot
    NonRoot --> VolumeMounts
    VolumeMounts --> CheckpointsVol
    VolumeMounts --> OutputsVol
    VolumeMounts --> LogsVol
    VolumeMounts --> Port7865
    Port7865 --> HealthEndpoint
```

Sources: [Dockerfile:1-64](), [docker-compose.yaml:1-34]()

### Docker Compose Configuration

The `docker-compose.yaml` file defines the service configuration, including port mapping for the Gradio interface on `7865` [docker-compose.yaml:11-11]() and GPU resource reservations using the `nvidia` driver [docker-compose.yaml:26-33]().

### Volume Management

Three persistent volumes are mounted to preserve data across container restarts:
- `/app/checkpoints`: Model weights [docker-compose.yaml:13-13]()
- `/app/outputs`: Generated audio files [docker-compose.yaml:14-14]()
- `/app/logs`: System logs [docker-compose.yaml:15-15]()

### Health Monitoring

The container includes a health check that monitors service availability by attempting to `curl` the local Gradio endpoint [docker-compose.yaml:19-23]().

## Performance Optimization

ACE-Step provides multiple optimization strategies to improve inference speed and reduce memory usage. These can be toggled via CLI flags or during `ACEStepPipeline` initialization [infer.py:54-60]().

For detailed techniques, see [Performance Optimization](#6.2).

**Optimization Strategy Overview**

```mermaid
graph TB
    subgraph "Optimization Techniques"
        TorchCompile["torch.compile()"]
        CPUOffload["CPU Offloading"]
        OverlappedDecode["Overlapped Decoding"]
        BF16["BFloat16 Precision"]
    end
    
    subgraph "Performance Impact"
        Speed["Inference Speed"]
        Memory["Memory Usage"]
        Quality["Output Quality"]
    end
    
    TorchCompile --> Speed
    CPUOffload --> Memory
    OverlappedDecode --> Speed
    BF16 --> Memory
    BF16 --> Speed
```

Sources: [infer.py:35-51](), [acestep/cpu_offload.py:1-44]()

### Torch Compile
PyTorch 2.0's `torch.compile()` optimizes the model's computation graph. It is enabled via the `--torch_compile` flag [infer.py:41-42]().

### CPU Offloading
The `CpuOffloader` context manager [acestep/cpu_offload.py:6-23]() moves model components to CPU memory when not in use. This is triggered by the `@cpu_offload` decorator [acestep/cpu_offload.py:27-43]() and is controlled by the `--cpu_offload` flag [infer.py:43-45]().

### Overlapped Decoding
Enabled via `--overlapped_decode` [infer.py:46-48](), this technique uses sliding windows for the DCAE and vocoder to process long audio sequences without exceeding VRAM limits.

### BFloat16 Precision
The pipeline supports `bfloat16` for reduced memory footprint and faster computation on modern GPUs [infer.py:39-39]().

## Hardware Requirements and Benchmarks

ACE-Step's performance scales with available GPU memory and compute capability. For a full list of metrics across different GPUs (RTX 4090, A100, M2 Max), see [Hardware Requirements and Benchmarks](#6.3).

**Inference Execution Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt/Lyrics"]
    end

    subgraph "Inference Logic (Code Entity Space)"
        Pipeline["ACEStepPipeline"]
        Sampler["DataSampler"]
        Offloader["CpuOffloader"]
    end

    subgraph "Optimization Components"
        Compile["torch_compile flag"]
        Overlap["overlapped_decode flag"]
    end

    UserPrompt --> Sampler
    Sampler -->|json_data| Pipeline
    Pipeline -->|wraps calls| Offloader
    Pipeline -.->|configures| Compile
    Pipeline -.->|configures| Overlap
```

Sources: [infer.py:54-60](), [acestep/cpu_offload.py:6-10](), [infer.py:63-65]()

### Performance Characteristics

The `acestep` CLI allows users to balance speed and memory usage by toggling optimization flags. For example, using `--cpu_offload` allows the model to run on GPUs with as little as 8GB VRAM at the cost of slight transfer overhead [acestep/cpu_offload.py:30-40]().

Sources: [infer.py:35-51](), [acestep/cpu_offload.py:1-44]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker-compose.yaml](docker-compose.yaml)

</details>



## Purpose and Scope

This document describes how to deploy ACE-Step as a containerized service using Docker and Docker Compose. It covers container architecture, GPU runtime configuration, volume management, and deployment procedures. For information about optimizing inference performance within the container, see [Performance Optimization](#6.2). For hardware requirements and benchmarks, see [Hardware Requirements and Benchmarks](#6.3).

---

## Container Architecture

ACE-Step provides a production-ready Docker container based on NVIDIA CUDA runtime with full GPU support. The containerization strategy prioritizes reproducibility, security, and ease of deployment.

### Base Image and Runtime Environment

The container uses `nvidia/cuda:12.6.0-runtime-ubuntu22.04` as its base image, providing CUDA 12.6 support on Ubuntu 22.04 LTS. This base includes the CUDA runtime libraries required for GPU acceleration but not the full CUDA toolkit, reducing image size.

| Component | Version/Configuration |
|-----------|---------------------|
| Base Image | `nvidia/cuda:12.6.0-runtime-ubuntu22.04` |
| Python | 3.10 |
| CUDA | 12.6.0 |
| PyTorch Index | `https://download.pytorch.org/whl/cu126` |
| Default Port | 7865 |

The build process installs system dependencies, creates a Python virtual environment at `/opt/venv`, clones the ACE-Step repository, and installs all Python dependencies including PyTorch with CUDA 12.6 support.

**Key Environment Variables:**

- `PYTHONDONTWRITEBYTECODE=1`: Prevents creation of `.pyc` files [Dockerfile:4-4]()
- `PYTHONUNBUFFERED=1`: Ensures real-time log output [Dockerfile:5-5]()
- `HF_HUB_ENABLE_HF_TRANSFER=1`: Enables accelerated downloads from Hugging Face Hub [Dockerfile:7-7]()
- `PORT=7865`: Default Gradio server port [Dockerfile:6-6]()

Sources: [Dockerfile:1-26]()

### Security Configuration

The container implements security best practices by creating and running as a non-root user (`appuser`, UID 1001). This limits potential damage from container breakout vulnerabilities and prevents privilege escalation attacks.

```
User: appuser (UID 1001)
Working Directory: /app
Virtual Environment: /opt/venv
```

All application files and volume mount points are owned by `appuser`, ensuring the application has write access to outputs and logs without requiring root privileges.

Sources: [Dockerfile:28-51]()

### Build Stages Diagram

```mermaid
graph TB
    subgraph "Base Stage"
        BASE["nvidia/cuda:12.6.0-runtime-ubuntu22.04"]
        SYSENV["System Environment Setup<br/>PYTHONDONTWRITEBYTECODE=1<br/>PYTHONUNBUFFERED=1<br/>HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    subgraph "System Dependencies"
        APTGET["apt-get install"]
        PYTHON["python3.10<br/>python3-pip<br/>python3-venv"]
        TOOLS["build-essential<br/>git<br/>curl<br/>wget"]
    end
    
    subgraph "Python Environment"
        VENV["python -m venv /opt/venv"]
        PIPUPGRADE["pip3 install --upgrade pip"]
        HFTRANSFER["pip3 install hf_transfer peft"]
        REQUIREMENTS["pip3 install -r requirements.txt"]
        INSTALL["pip3 install ."]
    end
    
    subgraph "Application Setup"
        CLONE["git clone ACE-Step repository"]
        WORKDIR["/app working directory"]
        VOLUMES["mkdir checkpoints outputs logs"]
    end
    
    subgraph "Security and Runtime"
        USER["useradd appuser (UID 1001)"]
        CHOWN["chown -R appuser:appuser /app"]
        SWITCHUSER["USER appuser"]
        EXPOSE["EXPOSE 7865"]
    end
    
    BASE --> SYSENV
    SYSENV --> APTGET
    APTGET --> PYTHON
    APTGET --> TOOLS
    PYTHON --> VENV
    VENV --> WORKDIR
    WORKDIR --> CLONE
    CLONE --> PIPUPGRADE
    PIPUPGRADE --> HFTRANSFER
    HFTRANSFER --> REQUIREMENTS
    REQUIREMENTS --> INSTALL
    INSTALL --> VOLUMES
    VOLUMES --> USER
    USER --> CHOWN
    CHOWN --> SWITCHUSER
    SWITCHUSER --> EXPOSE
```

Sources: [Dockerfile:1-64]()

---

## Docker Compose Configuration

The `docker-compose.yaml` file provides a declarative service definition for orchestrating the ACE-Step container with persistent volumes, GPU access, and health monitoring.

### Service Definition

The service is named `ace-step` and builds from the GitHub repository directly. This approach ensures users always deploy the latest version without manually cloning the repository.

```yaml
services:
  ace-step:
    build:
      context: https://github.com/ace-step/ACE-Step.git
      dockerfile: Dockerfile
    container_name: ace-step
    hostname: ace-step
```

**Key configuration parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `stop_grace_period` | `2s` | Allows 2 seconds for graceful shutdown [docker-compose.yaml:9-9]() |
| `restart` | `unless-stopped` | Automatic restart on failure [docker-compose.yaml:25-25]() |
| `runtime` | `nvidia` | Enables NVIDIA GPU access [docker-compose.yaml:26-26]() |

Sources: [docker-compose.yaml:2-26]()

### GPU Resource Allocation

GPU access is configured through both the `runtime: nvidia` directive and explicit device reservations in the `deploy` section:

```yaml
runtime: nvidia
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: all
          capabilities: ["compute", "utility", "graphics", "video"]
```

The `count: all` setting exposes all available GPUs to the container. To limit GPU access, modify this to a specific number (e.g., `count: 1` for single-GPU systems). The capabilities array enables compute operations, monitoring utilities, graphics rendering, and video processing.

Sources: [docker-compose.yaml:26-33]()

### Health Check Configuration

The container includes a built-in health check that monitors the Gradio web server's availability:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:7865/"]
  interval: 60s
  timeout: 10s
  retries: 30
  start_period: 3s
```

**Health Check Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `test` | `curl -f http://localhost:7865/` | HTTP GET request to Gradio server [docker-compose.yaml:20-20]() |
| `interval` | `60s` | Check every 60 seconds [docker-compose.yaml:21-21]() |
| `timeout` | `10s` | Fail if no response in 10 seconds [docker-compose.yaml:22-22]() |
| `retries` | `30` | Mark unhealthy after 30 consecutive failures [docker-compose.yaml:23-23]() |
| `start_period` | `3s` | Grace period during container startup [docker-compose.yaml:24-24]() |

The health check is also defined directly in the Dockerfile with slightly different intervals (`interval=60s`, `timeout=10s`, `start-period=5s`, `retries=5`).

Sources: [docker-compose.yaml:19-24](), [Dockerfile:58-60]()

---

## Volume Management

ACE-Step requires three persistent volumes for stateful data that must survive container restarts and updates.

### Volume Mount Points

```yaml
volumes:
  - ./checkpoints:/app/checkpoints
  - ./outputs:/app/outputs
  - ./logs:/app/logs
```

**Volume Purposes:**

| Host Path | Container Path | Purpose | Typical Size |
|-----------|----------------|---------|--------------|
| `./checkpoints` | `/app/checkpoints` | Model weights and LoRA adapters | 10-30 GB |
| `./outputs` | `/app/outputs` | Generated audio files | Growing |
| `./logs` | `/app/logs` | Application logs | < 1 GB |

Sources: [docker-compose.yaml:12-15]()

### Checkpoint Management

Model checkpoints are automatically downloaded from Hugging Face Hub on first run if not present in `/app/checkpoints`. The directory structure follows the standard ACE-Step checkpoint layout:

```
checkpoints/
├── ACE-Step-v1-3.5B/           # Main model checkpoint
│   ├── transformer/
│   ├── dcae/
│   └── text_encoder/
└── lora_adapters/               # Optional LoRA weights
    └── zh_rap_lora/
```

To pre-populate checkpoints before container startup, download models to the host `./checkpoints` directory. The container's `appuser` must have read access to these files.

### Output Directory Configuration

Generated audio files are saved to `/app/outputs` by default. This can be overridden using the `ACE_OUTPUT_DIR` environment variable:

```yaml
environment:
  - ACE_OUTPUT_DIR=/app/outputs
```

The Gradio interface displays generated files from this directory, allowing users to download them through the web UI.

Sources: [docker-compose.yaml:16-17](), [Dockerfile:44-56]()

### Volume Initialization

The Dockerfile creates these directories during the build process and sets appropriate ownership:

```dockerfile
RUN mkdir -p /app/outputs /app/checkpoints /app/logs && \
    chown -R appuser:appuser /app/outputs /app/checkpoints /app/logs
```

When using bind mounts (as in the default `docker-compose.yaml`), the host directories are created automatically if they don't exist. However, permission issues may occur on Linux hosts. To resolve this, ensure the host directories are writable by UID 1001:

```bash
mkdir -p checkpoints outputs logs
sudo chown -R 1001:1001 checkpoints outputs logs
```

Sources: [Dockerfile:44-45]()

---

## Deployment Procedures

### Building the Container

Build the container image using Docker Compose:

```bash
docker-compose build
```

This clones the repository [Dockerfile:35-35](), installs dependencies [Dockerfile:38-40](), and creates the image. The build typically takes 5-10 minutes depending on network speed and Docker cache state.

### Starting the Service

Start the ACE-Step service in detached mode:

```bash
docker-compose up -d
```

Monitor startup logs to verify successful initialization:

```bash
docker-compose logs -f ace-step
```

The service is ready when you see:

```
Running on local URL:  http://0.0.0.0:7865
```

Access the Gradio interface at `http://localhost:7865` or `http://<host-ip>:7865` from remote clients.

### Stopping and Restarting

Stop the service gracefully:

```bash
docker-compose down
```

The `stop_grace_period: 2s` configuration allows the application 2 seconds to complete any in-progress generation before forceful termination [docker-compose.yaml:9-9]().

### Manual Docker Run

For advanced users who prefer direct `docker run` commands:

```bash
docker run -d \
  --name ace-step \
  --runtime=nvidia \
  --gpus all \
  -p 7865:7865 \
  -v $(pwd)/checkpoints:/app/checkpoints \
  -v $(pwd)/outputs:/app/outputs \
  -v $(pwd)/logs:/app/logs \
  -e ACE_OUTPUT_DIR=/app/outputs \
  ace-step:latest \
  python3 acestep/gui.py --server_name 0.0.0.0 --bf16 true
```

This command replicates the `docker-compose.yaml` configuration with explicit GPU access and volume mounts.

Sources: [docker-compose.yaml:1-34](), [Dockerfile:63]()

---

## Runtime Configuration

### Command Line Arguments

The default container command launches the Gradio UI with minimal configuration:

```dockerfile
CMD ["python3", "acestep/gui.py", "--server_name", "0.0.0.0", "--bf16", "true"]
```

Override this command in `docker-compose.yaml` to enable additional optimizations or change behavior:

```yaml
# command: python app.py --server_name 0.0.0.0 --port 7865 --share False --bf16 True --torch_compile True --device-id 0
```

**Available CLI Arguments:**

| Argument | Default | Purpose |
|----------|---------|---------|
| `--server_name` | `127.0.0.1` | Bind address (use `0.0.0.0` for container) |
| `--port` | `7865` | Port number for Gradio server |
| `--share` | `False` | Create public Gradio link |
| `--bf16` | `False` | Enable bfloat16 precision |
| `--torch_compile` | `False` | Enable torch.compile optimization |
| `--device-id` | `0` | GPU device index |

Sources: [Dockerfile:63](), [docker-compose.yaml:18]()

### Environment Variables

Additional environment variables can be set in `docker-compose.yaml`:

```yaml
environment:
  - ACE_OUTPUT_DIR=/app/outputs
```

**Common Environment Variables:**

| Variable | Purpose | Example |
|----------|---------|---------|
| `ACE_OUTPUT_DIR` | Output directory for generated audio | `/app/outputs` |
| `HF_HUB_ENABLE_HF_TRANSFER` | Enable fast HF downloads | `1` |

Sources: [docker-compose.yaml:16-17](), [Dockerfile:4-8]()

---

## Container Runtime Architecture

The following diagram shows the complete runtime architecture including network, GPU, and volume integration:

### Runtime Component Interaction Diagram

```mermaid
graph TB
    subgraph "Host System"
        HOST_NET["Host Network<br/>Port 7865"]
        HOST_GPU["NVIDIA GPU(s)<br/>CUDA 12.6 Drivers"]
        
        subgraph "Host Volumes"
            VOL_CKPT["./checkpoints/<br/>Model Weights"]
            VOL_OUT["./outputs/<br/>Generated Audio"]
            VOL_LOG["./logs/<br/>Application Logs"]
        end
    end
    
    subgraph "Container: ace-step"
        subgraph "Network Layer"
            EXPOSE["Exposed Port 7865"]
            GRADIO_SRV["Gradio Server<br/>acestep/gui.py"]
        end
        
        subgraph "Application Layer"
            PIPELINE["ACEStepPipeline<br/>Music Generation"]
            MODELS["Model Components<br/>Transformer + DCAE + Text Encoder"]
        end
        
        subgraph "GPU Access Layer"
            CUDA_RT["CUDA Runtime 12.6.0"]
            TORCH["PyTorch with CUDA"]
        end
        
        subgraph "Container Volumes"
            CONT_CKPT["/app/checkpoints"]
            CONT_OUT["/app/outputs"]
            CONT_LOG["/app/logs"]
        end
        
        subgraph "Health Monitoring"
            HEALTH["curl -f http://localhost:7865/<br/>Every 60s"]
        end
    end
    
    HOST_NET -.->|Port Mapping| EXPOSE
    EXPOSE --> GRADIO_SRV
    GRADIO_SRV --> PIPELINE
    PIPELINE --> MODELS
    MODELS --> TORCH
    TORCH --> CUDA_RT
    
    HOST_GPU -.->|nvidia runtime| CUDA_RT
    
    VOL_CKPT -.->|Bind Mount| CONT_CKPT
    VOL_OUT -.->|Bind Mount| CONT_OUT
    VOL_LOG -.->|Bind Mount| CONT_LOG
    
    CONT_CKPT --> MODELS
    MODELS --> CONT_OUT
    GRADIO_SRV --> CONT_LOG
    
    HEALTH -.->|Monitor| GRADIO_SRV
```

Sources: [docker-compose.yaml:1-34](), [Dockerfile:1-64]()

### Deployment Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant DockerCompose as "docker-compose"
    participant DockerEngine as "Docker Engine"
    participant Container as "ace-step Container"
    participant HFHUB as "Hugging Face Hub"
    participant GPU as "NVIDIA GPU"
    
    User->>DockerCompose: docker-compose up -d
    DockerCompose->>DockerEngine: Build image from Dockerfile
    DockerEngine->>DockerEngine: Clone github.com/ace-step/ACE-Step
    DockerEngine->>DockerEngine: Install dependencies (requirements.txt)
    DockerEngine->>DockerEngine: pip3 install .
    DockerEngine->>DockerCompose: Image ready: ace-step:latest
    
    DockerCompose->>DockerEngine: Create container with volumes
    DockerEngine->>Container: Mount ./checkpoints → /app/checkpoints
    DockerEngine->>Container: Mount ./outputs → /app/outputs
    DockerEngine->>Container: Mount ./logs → /app/logs
    
    DockerCompose->>Container: Start container (USER appuser)
    Container->>Container: Execute CMD: python3 acestep/gui.py
    Container->>Container: Check /app/checkpoints for models
    
    alt Checkpoints not found
        Container->>HFHUB: Download ACE-Step-v1-3.5B
        HFHUB-->>Container: Model weights (~10-30 GB)
        Container->>Container: Save to /app/checkpoints
    end
    
    Container->>GPU: Initialize CUDA runtime
    GPU-->>Container: GPU device(s) available
    
    Container->>Container: Load models into GPU memory
    Container->>Container: Start Gradio server on 0.0.0.0:7865
    Container-->>User: Server ready at http://localhost:7865
    
    loop Health Check (every 60s)
        Container->>Container: curl -f http://localhost:7865/
        Container-->>DockerEngine: Health status: healthy
    end
    
    User->>Container: Generate music via Gradio UI
    Container->>GPU: Run inference (ACEStepPipeline)
    GPU-->>Container: Generated latents
    Container->>Container: Save audio to /app/outputs
    Container-->>User: Download generated file
```

Sources: [docker-compose.yaml:1-34](), [Dockerfile:1-64]()

---

## Troubleshooting

### Container Fails Health Check

If the container is marked as unhealthy:

1. **Check Gradio server logs:**
   ```bash
   docker-compose logs -f ace-step
   ```

2. **Verify GPU availability inside container:**
   ```bash
   docker exec ace-step nvidia-smi
   ```

3. **Test health check manually:**
   ```bash
   docker exec ace-step curl -f http://localhost:7865/
   ```

Sources: [docker-compose.yaml:19-24](), [Dockerfile:58-60]()

### Permission Denied on Volumes

If the container cannot write to volumes on Linux hosts, ensure the host directories are writable by UID 1001:

```bash
sudo chown -R 1001:1001 checkpoints outputs logs
```

Sources: [Dockerfile:29-29](), [Dockerfile:44-45]()

### Slow Checkpoint Downloads

The container uses `hf_transfer` for accelerated downloads from Hugging Face Hub [Dockerfile:7-7](). If downloads are still slow, pre-download checkpoints to the host `./checkpoints` directory before starting the container.

Sources: [Dockerfile:7-7](), [docker-compose.yaml:13-13]()

---

## Summary

This document covered the complete Docker deployment architecture for ACE-Step, including:

- Container build process based on NVIDIA CUDA 12.6 runtime [Dockerfile:1-41]()
- Docker Compose orchestration with GPU access and volume management [docker-compose.yaml:1-34]()
- Health monitoring and restart policies [docker-compose.yaml:19-25]()
- Security best practices with non-root user execution [Dockerfile:28-51]()

The containerized deployment provides a reproducible, isolated environment for running ACE-Step with full GPU acceleration. For optimization techniques to improve inference performance, see [Performance Optimization](#6.2). For hardware-specific benchmarks, see [Hardware Requirements and Benchmarks](#6.3).

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/cpu_offload.py](acestep/cpu_offload.py)
- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [colab_inference.ipynb](colab_inference.ipynb)
- [infer.py](infer.py)

</details>



This document covers the primary optimization techniques available in ACE-Step to improve inference performance and reduce memory usage: `torch.compile`, CPU offloading, quantization, and overlapped decoding. These techniques can be combined to achieve significant speedups while maintaining generation quality.

## Overview

ACE-Step provides multiple optimization strategies that target different aspects of the inference pipeline. The system is designed to scale from high-end A100 clusters to consumer-grade 8GB VRAM GPUs.

**Optimization Techniques Overview:**

```mermaid
flowchart TB
    subgraph "Pipeline Components"
        TextEnc["text_encoder_model\n(UMT5EncoderModel)"]
        Transformer["ace_step_transformer\n(ACEStepTransformer2DModel)"]
        DCAE["music_dcae\n(MusicDCAE)"]
        Vocoder["music_vocoder\n(Vocoder)"]
    end
    
    subgraph "Optimization Techniques"
        TorchCompile["torch.compile\nGraph compilation"]
        CPUOffload["CPU Offloading\nVRAM management"]
        Quantization["INT4 Quantization\nWeight-only reduction"]
        OverlappedDecode["Overlapped Decoding\nSliding window synthesis"]
    end
    
    TorchCompile -.->|"Optimizes"| TextEnc
    TorchCompile -.->|"Optimizes"| Transformer
    TorchCompile -.->|"Optimizes"| DCAE
    
    CPUOffload -.->|"Decorates"| TextEnc
    CPUOffload -.->|"Decorates"| Transformer
    CPUOffload -.->|"Decorates"| DCAE
    
    Quantization -.->|"Shrinks"| TextEnc
    Quantization -.->|"Shrinks"| Transformer
    
    OverlappedDecode -.->|"Segments"| DCAE
    OverlappedDecode -.->|"Segments"| Vocoder
```

Sources: [acestep/pipeline_ace_step.py:95-106](), [acestep/cpu_offload.py:1-44](), [README.md:52-57]()

The `ACEStepPipeline` can be initialized with these optimization flags to configure the runtime environment.

```python
pipeline = ACEStepPipeline(
    torch_compile=True,      # Enable PyTorch compilation
    cpu_offload=True,        # Enable CPU offloading for 8GB VRAM support
    quantized=False,         # Use INT4 quantized weights
    overlapped_decode=True   # Enable sliding window audio decoding
)
```

Sources: [acestep/pipeline_ace_step.py:95-107](), [acestep/pipeline_ace_step.py:137-140](), [README.md:52-57]()

## torch.compile Optimization

PyTorch 2.0+ includes `torch.compile()`, which optimizes models by generating specialized kernel code for specific hardware. In ACE-Step, this is applied to the transformer, the text encoder, and the DCAE components.

**Compilation Flow:**

```mermaid
flowchart TD
    Init["ACEStepPipeline.load_checkpoint()"]
    
    Init --> LoadTrans["Load ACEStepTransformer2DModel"]
    LoadTrans --> CompileTrans{{"torch_compile?"}}
    CompileTrans -->|"Yes"| DoCompileTrans["torch.compile(self.ace_step_transformer)"]
    
    DoCompileTrans --> LoadDCAE["Load MusicDCAE"]
    CompileTrans -->|"No"| LoadDCAE
    
    LoadDCAE --> CompileDCAE{{"torch_compile?"}}
    CompileDCAE -->|"Yes"| DoCompileDCAE["torch.compile(self.music_dcae)"]
    
    DoCompileDCAE --> LoadText["Load UMT5EncoderModel"]
    CompileDCAE -->|"No"| LoadText
    
    LoadText --> CompileText{{"torch_compile?"}}
    CompileText -->|"Yes"| DoCompileText["torch.compile(self.text_encoder_model)"]
    CompileText -->|"No"| End["Ready"]
```

Sources: [acestep/pipeline_ace_step.py:201-202](), [acestep/pipeline_ace_step.py:213-214](), [acestep/pipeline_ace_step.py:231-232]()

**Performance Impact:**
- **First Run:** Significant overhead (1-2 minutes) as kernels are compiled.
- **Subsequent Runs:** Up to 30% speedup in inference time.
- **Requirements:** Windows users must install Triton via `pip install triton-windows`.

Sources: [README.md:58-61](), [acestep/pipeline_ace_step.py:53-56]()

## CPU Offloading

CPU offloading is a critical optimization for consumer GPUs, reducing the peak VRAM requirement to approximately 8GB. It works by keeping models in system RAM and moving them to GPU VRAM only during their specific execution stage.

**Data Flow with Offloading:**

```mermaid
sequenceDiagram
    participant CPU as "System RAM"
    participant GPU as "GPU VRAM"
    participant Pipeline as "ACEStepPipeline"

    Note over Pipeline: Start Inference
    Pipeline->>GPU: Move TextEncoder to GPU
    Pipeline->>GPU: Execute Text Encoding
    Pipeline->>CPU: Move TextEncoder to CPU
    
    Pipeline->>GPU: Move Transformer to GPU
    Pipeline->>GPU: Execute Diffusion Steps
    Pipeline->>CPU: Move Transformer to CPU
    
    Pipeline->>GPU: Move DCAE to GPU
    Pipeline->>GPU: Execute Decoding
    Pipeline->>CPU: Move DCAE to CPU
```

Sources: [acestep/cpu_offload.py:6-23](), [README.md:52-57]()

**Implementation Detail:**
The `cpu_offload` decorator in `acestep/cpu_offload.py` uses the `CpuOffloader` context manager to wrap function calls. It ensures the model is moved to `self.device` before execution and returned to `cpu` afterward, followed by `torch.cuda.empty_cache()`.

Sources: [acestep/cpu_offload.py:27-43](), [acestep/pipeline_ace_step.py:50]()

## Quantization (INT4 Weight-Only)

ACE-Step supports INT4 weight-only quantization to reduce the memory footprint of the transformer and text encoder by ~75%. This is implemented using `torch.ao.quantization`.

**Quantization Implementation:**

| Component | Precision | Config | Method |
|-----------|-----------|--------|--------|
| Transformer | INT4 | `Int4WeightOnlyConfig(group_size=128, use_hqq=True)` | `quantize_` |
| Text Encoder | INT4 | `Int4WeightOnlyConfig(group_size=128, use_hqq=True)` | `quantize_` |

Sources: [acestep/pipeline_ace_step.py:240-256]()

**Loading Quantized Weights:**
When `quantized=True`, the pipeline calls `load_quantized_checkpoint()`. This method loads the model structure, applies `torch.compile`, and then loads the quantized state dicts (`diffusion_pytorch_model_int4wo.bin` and `pytorch_model_int4wo.bin`).

Sources: [acestep/pipeline_ace_step.py:280-328]()

## Overlapped Decoding

Overlapped decoding is designed for long audio generation (up to 4 minutes). Instead of decoding the entire latent tensor at once—which causes VRAM spikes—it processes audio in sliding windows.

**Decoding Pipeline:**

```mermaid
graph LR
    Latents["Latent Tensor\n(Shape: 8 x 16 x T)"] --> Segment["Segmenter"]
    Segment --> Window1["Window 1"]
    Segment --> Window2["Window 2 (Overlapped)"]
    Window1 --> DCAE["MusicDCAE Decoder"]
    Window2 --> DCAE
    DCAE --> Vocoder["Music Vocoder"]
    Vocoder --> Crossfade["Crossfade Blending"]
    Crossfade --> FinalAudio["Final WAV"]
```

Sources: [acestep/pipeline_ace_step.py:105](), [infer.py:47-48](), [README.md:29-31]()

**Usage:**
This is enabled via the `--overlapped_decode true` flag in the CLI or the `overlapped_decode` parameter in the pipeline constructor. It is highly recommended for hardware with <12GB VRAM when generating audio longer than 30 seconds.

Sources: [infer.py:47-48](), [acestep/pipeline_ace_step.py:140]()

## Hardware Requirements & Benchmarks

The combination of these optimizations allows ACE-Step to run on a wide variety of hardware.

| Optimization Level | Peak VRAM | Target Hardware |
|--------------------|-----------|-----------------|
| None (Baseline) | ~24GB | A100, RTX 4090 |
| CPU Offload | ~8GB | RTX 3060, RTX 4060 |
| CPU Offload + Quantization | ~6GB | Mobile GPUs, GTX 10-series |

Sources: [README.md:52-57](), [README.md:63-64]()

**Inference Speed (A100 GPU):**
- **4 Minutes of Music:** ~20 seconds (15x faster than LLM-based baselines).
- **Real-Time Factor (RTF):** Up to 34.48x on RTX 4090 for standard generation tasks.

Sources: [README.md:29-31](), [README.md:172-183]()

---

# Page: Hardware Requirements and Benchmarks

# Hardware Requirements and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [requirements.txt](requirements.txt)

</details>



This document specifies the hardware requirements for running ACE-Step and provides performance benchmarks across different hardware configurations. It covers minimum and recommended specifications, GPU memory requirements, Real-Time Factor (RTF) metrics, and the impact of various optimization strategies on performance and memory usage.

For information about specific optimization techniques and their implementation, see [Performance Optimization](6.2). For deployment configurations using Docker with GPU support, see [Docker Deployment](6.1).

---

## Hardware Requirements

### Minimum Requirements

ACE-Step can run on a variety of hardware configurations, with the following minimum specifications:

| Component | Requirement |
|-----------|-------------|
| **Operating System** | Windows 10/11, Linux (Ubuntu 20.04+), macOS 12+ |
| **Python** | Python 3.10 or later |
| **GPU** | NVIDIA GPU with CUDA 11.8+ (8GB VRAM minimum with optimizations) |
| **CPU** | Multi-core processor (required for CPU offloading mode) |
| **RAM** | 16GB system memory |
| **Disk Space** | 20GB free space (for model checkpoints and dependencies) |

**Sources:** [README.md:52-61](), [README.md:171-184](), [README.md:196-199]()

### Recommended Requirements

For optimal performance and full-featured operation:

| Component | Recommendation |
|-----------|----------------|
| **GPU** | NVIDIA RTX 4090, A100, or equivalent (24GB+ VRAM) |
| **RAM** | 32GB system memory |
| **Storage** | SSD with 50GB+ free space |
| **CUDA** | CUDA 12.6 for best performance |

**Note:** macOS users with Apple Silicon (M1/M2/M3) can run ACE-Step but must use `--bf16 false` to avoid errors and will experience slower performance compared to NVIDIA GPUs.

**Sources:** [README.md:243-248](), [README.md:278]()

### GPU Memory Requirements

The memory footprint varies significantly based on optimization strategies. ACE-Step was updated on 2025.05.10 to support low-VRAM devices.

```mermaid
graph LR
    subgraph "Memory Configurations"
        BASE["Base Configuration<br/>~24GB VRAM"]
        COMPILE["torch_compile<br/>~20GB VRAM"]
        OFFLOAD["cpu_offload<br/>~8GB VRAM"]
        COMBINED["cpu_offload + torch_compile<br/>~8GB VRAM"]
    end
    
    BASE -->|"Enable torch.compile"| COMPILE
    BASE -->|"Enable CPU offloading"| OFFLOAD
    OFFLOAD -->|"Add torch.compile"| COMBINED
    
    BASE -.->|"High Performance"| PERF1["RTF: ~27-34x"]
    COMBINED -.->|"Lower Performance"| PERF2["RTF: ~10-15x"]
```

**Memory Optimization Update (2025.05.10):** ACE-Step can run with as little as 8GB VRAM when using the recommended optimization flags in the CLI:

```bash
acestep --torch_compile true --cpu_offload true --overlapped_decode true
```

**Sources:** [README.md:52-60](), [README.md:300-306]()

---

## Performance Benchmarks

### Real-Time Factor (RTF) Metric

**RTF (Real-Time Factor)** measures the generation speed relative to audio playback time:

```
RTF = Audio Duration / Generation Time
```

- **Higher RTF values** = faster generation.
- **RTF > 1.0** = faster than real-time playback.
- **Example:** RTF of 27.27× means generating 1 minute of audio takes ~2.2 seconds (60 / 27.27).

The RTF metric provides a normalized way to compare performance across different hardware configurations and step counts.

**Sources:** [README.md:183]()

### Benchmark Results by Hardware

The following table presents comprehensive benchmark data across different GPU and CPU configurations using the standard ACE-Step model (v1-3.5B).

| Device | RTF (27 steps) | Time/min (27 steps) | RTF (60 steps) | Time/min (60 steps) | Memory |
|--------|----------------|---------------------|----------------|---------------------|---------|
| **NVIDIA RTX 4090** | 34.48× | 1.74 s | 15.63× | 3.84 s | 24GB VRAM |
| **NVIDIA A100** | 27.27× | 2.20 s | 12.27× | 4.89 s | 40/80GB VRAM |
| **NVIDIA RTX 3090** | 12.76× | 4.70 s | 6.48× | 9.26 s | 24GB VRAM |
| **MacBook M2 Max** | 2.27× | 26.43 s | 1.03× | 58.25 s | Unified Memory |

**Key Observations:**

1. **RTX 4090** provides the best performance at 34.48× RTF with 27 steps.
2. **A100** offers competitive performance (27.27× RTF) with larger memory capacity for massive batches.
3. **RTX 3090** is suitable for production use at 12.76× RTF.
4. **M2 Max** can run inference but at significantly reduced speed (2.27× RTF).

**Sources:** [README.md:175-181](), [README.md:29]()

### Performance vs Step Count Trade-off

```mermaid
graph TB
    subgraph "Step Count Impact"
        S27["27 Steps<br/>Default/Balanced"]
        S60["60 Steps<br/>Higher Quality"]
        
        S27 -->|"RTF: 34.48x"| P27["1.74s per minute<br/>RTX 4090"]
        S60 -->|"RTF: 15.63x"| P60["3.84s per minute<br/>RTX 4090"]
    end
    
    subgraph "Quality vs Speed Trade-off"
        FAST["Fast Generation<br/>20-30 steps"]
        BALANCED["Balanced<br/>27 steps"]
        QUALITY["High Quality<br/>60+ steps"]
    end
    
    FAST -.->|"Use for"| UC1["Rapid prototyping<br/>Draft generations"]
    BALANCED -.->|"Use for"| UC2["Production use<br/>Good quality/speed"]
    QUALITY -.->|"Use for"| UC3["Final output<br/>Maximum quality"]
```

Doubling the step count (27 → 60) approximately halves the RTF across all hardware configurations, representing a linear trade-off between quality and speed.

**Sources:** [README.md:175-181]()

---

## Memory Optimization Impact

### Optimization Strategy Comparison

The following diagram illustrates how different optimization flags affect both memory usage and performance. These flags are processed in `cli.py` and applied to the `ACEStepPipeline`.

```mermaid
graph TB
    subgraph "Configuration Options"
        BASELINE["Baseline<br/>No optimizations"]
        OPT1["torch_compile enabled"]
        OPT2["cpu_offload enabled"]
        OPT3["overlapped_decode enabled"]
        OPT_ALL["All optimizations"]
    end
    
    subgraph "Memory Impact"
        MEM_BASE["24GB VRAM"]
        MEM_COMPILE["~20GB VRAM"]
        MEM_OFFLOAD["~8GB VRAM"]
        MEM_ALL["~8GB VRAM"]
    end
    
    subgraph "Performance Impact"
        PERF_BASE["Baseline RTF"]
        PERF_COMPILE["10-15% faster"]
        PERF_OFFLOAD["20-30% slower"]
        PERF_ALL["10-20% slower"]
    end
    
    BASELINE --> MEM_BASE
    BASELINE --> PERF_BASE
    
    OPT1 --> MEM_COMPILE
    OPT1 --> PERF_COMPILE
    
    OPT2 --> MEM_OFFLOAD
    OPT2 --> PERF_OFFLOAD
    
    OPT_ALL --> MEM_ALL
    OPT_ALL --> PERF_ALL
    
    OPT3 -.->|"Affects decoding speed"| PERF_ALL
```

**Sources:** [README.md:52-63](), [README.md:300-306]()

### Command-line Optimization Flags

The `acestep` CLI command supports the following optimization flags:

| Flag | Purpose | Memory Impact | Performance Impact |
|------|---------|---------------|-------------------|
| `--torch_compile` | JIT compilation via `torch.compile()` | Slight reduction | 10-15% faster |
| `--cpu_offload` | Offload model weights to system RAM | Reduces to ~8GB VRAM | 20-30% slower |
| `--overlapped_decode` | Parallel decoding chunks in DCAE | Minimal | Faster for long audio |
| `--bf16` | Use bfloat16 precision | Reduces by ~50% | Slightly faster |

**Recommended Launch Configuration for Limited VRAM:**

```bash
acestep --torch_compile true --cpu_offload true --overlapped_decode true
```

**Note for Windows users:** The `torch_compile` feature requires installing `triton-windows`:
```bash
pip install triton-windows
```

**Sources:** [README.md:52-61](), [README.md:293-306]()

---

## Hardware-Code Entity Mapping

This diagram bridges the physical hardware layer to the software abstractions in the ACE-Step codebase.

```mermaid
graph TB
    subgraph "Hardware Layer"
        GPU["GPU Device<br/>CUDA/MPS Backend"]
        CPU["CPU<br/>System Memory"]
        STORAGE["Storage<br/>Model Checkpoints"]
    end
    
    subgraph "Code Entities"
        PIPELINE["ACEStepPipeline<br/>acestep_pipeline.py"]
        TRANS["ACEStepTransformer2DModel<br/>modeling_acestep_transformer_2d.py"]
        DCAE["MusicDCAE<br/>music_dcae/"]
        COMPILE["torch.compile()<br/>via cli.py"]
        OFFLOAD["ModelCpuOffload<br/>via accelerate"]
    end
    
    subgraph "Configuration"
        CLI["acestep CLI<br/>cli.py"]
        DEVICE["--device_id flag"]
        BF16["--bf16 flag"]
        CKPT["--checkpoint_path"]
    end
    
    GPU -->|"Tensor operations"| TRANS
    GPU -->|"Encoding/Decoding"| DCAE
    CPU -->|"Weight offloading"| OFFLOAD
    STORAGE -->|"Load checkpoints"| CKPT
    
    CLI --> DEVICE
    CLI --> BF16
    CLI --> CKPT
    
    DEVICE -->|"torch.device()"| GPU
    COMPILE -->|"Accelerates"| TRANS
    OFFLOAD -->|"Reduces VRAM"| TRANS
    BF16 -->|"Precision control"| PIPELINE
```

**Sources:** [README.md:293-306](), [README.md:52-63]()

### Device Selection Logic

The device configuration is controlled through the CLI and affects how models are loaded and executed.

```mermaid
graph LR
    subgraph "CLI Arguments"
        DEVID["--device_id<br/>Default: 0"]
        BF16FLAG["--bf16<br/>Default: True"]
        CPUOFF["--cpu_offload<br/>Default: False"]
    end
    
    subgraph "Device Assignment"
        CUDA["CUDA Device<br/>cuda:0, cuda:1, etc."]
        MPS["MPS Device<br/>Apple Silicon"]
        CPUDEV["CPU Device<br/>Fallback"]
    end
    
    subgraph "Precision Configuration"
        FP32["float32"]
        BF16["bfloat16"]
    end
    
    DEVID -->|"NVIDIA GPU"| CUDA
    DEVID -->|"macOS"| MPS
    DEVID -->|"No GPU"| CPUDEV
    
    BF16FLAG -->|"True"| BF16
    BF16FLAG -->|"False (macOS)"| FP32
    
    CPUOFF -->|"Enabled"| CPUMEM["Model weights in RAM<br/>Transferred as needed"]
```

**Platform-specific Requirements:**

- **NVIDIA GPUs:** Support `bf16` and `torch.compile` (requires CUDA 11.8+).
- **Apple Silicon (MPS):** Must use `--bf16 false`, as MPS has limited support for certain bfloat16 operations in the current version.
- **CPU-only:** Extremely slow (RTF < 0.1), not recommended for production.

**Sources:** [README.md:278](), [README.md:293-299]()

---

## Performance Tuning Recommendations

### By Use Case

| Use Case | Recommended Configuration | Expected Performance |
|----------|--------------------------|---------------------|
| **Development/Testing** | `--torch_compile false --cpu_offload false` | Fastest (baseline) |
| **Limited VRAM (8-12GB)** | `--torch_compile true --cpu_offload true` | ~20-30% slower |
| **Long Audio (4+ min)** | `--overlapped_decode true` | Improved memory efficiency |
| **Maximum Quality** | 60 steps, baseline configuration | 50% slower than 27 steps |
| **Production (24GB+ VRAM)** | `--torch_compile true --cpu_offload false` | 10-15% faster |

### Summary of Speed Factors

The following factors affect generation speed:
- **Inference Steps:** Primary linear factor (27 vs 60 steps).
- **GPU Model:** Architecture (Ada Lovelace > Ampere > Turing).
- **Optimization:** `torch.compile` provides a moderate gain, while `cpu_offload` incurs a speed penalty due to PCIe bandwidth limitations.
- **Precision:** `bf16` is significantly more memory-efficient and faster than `fp32`.

**Sources:** [README.md:49-60](), [README.md:293-306](), [README.md:175-181]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [colab_inference.ipynb](colab_inference.ipynb)

</details>



This page covers specialized technical aspects of the ACE-Step system that require deeper understanding of the implementation details. Topics include the audio processing pipeline (DCAE encoder/decoder, vocoder architecture, overlapped decoding strategy), multilingual support mechanisms (language detection, tokenization), the FlowEdit algorithm for semantic audio editing, and SSL training objectives.

For general pipeline usage and generation tasks, see [ACEStepPipeline](#2). For standard training workflows, see [Training System](#5). For deployment and optimization strategies, see [Deployment and Optimization](#6).

---

## Audio Processing Pipeline

The audio processing pipeline in ACE-Step operates in three stages: encoding audio to latent representations via DCAE, processing latents through the diffusion transformer, and decoding latents back to audio via DCAE and vocoder. This section details the technical implementation of each stage.

### DCAE Encoder-Decoder Architecture

```mermaid
graph TB
    subgraph "Encoding Path"
        AUDIO_IN["Audio Input<br/>48kHz Stereo<br/>N x 2 x T"]
        RESAMPLE_ENC["torchaudio.transforms.Resample<br/>48kHz → 44.1kHz"]
        MEL_FORWARD["MusicDCAE.forward_mel()<br/>LogMelSpectrogram"]
        MEL_NORM["Mel Normalization<br/>min=-11.0, max=3.0"]
        DCAE_ENC["AutoencoderDC.encoder<br/>Diffusers Model"]
        LATENT_SCALE["Latent Scaling<br/>shift=-1.9091<br/>scale=0.1786"]
        LATENT_OUT["Latent Output<br/>N x 8 x 16 x T'<br/>T'=T/4096"]
    end
    
    subgraph "Decoding Path - Standard"
        LATENT_IN["Latent Input<br/>N x 8 x 16 x T'"]
        LATENT_UNSCALE["Inverse Scaling"]
        DCAE_DEC["AutoencoderDC.decoder<br/>Mel Reconstruction"]
        MEL_DENORM["Mel Denormalization"]
        VOCODER_BACKBONE["ConvNeXtEncoder<br/>Feature Processing"]
        HIFIGAN_GEN["HiFiGANGenerator<br/>Upsampling + ResBlocks"]
        AUDIO_OUT_STD["Audio Output<br/>44.1kHz → 48kHz"]
    end
    
    subgraph "Decoding Path - Overlapped"
        LATENT_IN_OV["Latent Input"]
        DCAE_WINDOWS["DCAE Windowing<br/>win_len=512 latent<br/>hop=256 latent"]
        MEL_STITCH["Mel Stitching<br/>Overlap-Add"]
        VOC_WINDOWS["Vocoder Windowing<br/>win=262144 samples<br/>overlap=1024"]
        CROSSFADE["Crossfade<br/>128 samples"]
        AUDIO_OUT_OV["Audio Output"]
    end
    
    AUDIO_IN --> RESAMPLE_ENC
    RESAMPLE_ENC --> MEL_FORWARD
    MEL_FORWARD --> MEL_NORM
    MEL_NORM --> DCAE_ENC
    DCAE_ENC --> LATENT_SCALE
    LATENT_SCALE --> LATENT_OUT
    
    LATENT_IN --> LATENT_UNSCALE
    LATENT_UNSCALE --> DCAE_DEC
    DCAE_DEC --> MEL_DENORM
    MEL_DENORM --> VOCODER_BACKBONE
    VOCODER_BACKBONE --> HIFIGAN_GEN
    HIFIGAN_GEN --> AUDIO_OUT_STD
    
    LATENT_IN_OV --> DCAE_WINDOWS
    DCAE_WINDOWS --> MEL_STITCH
    MEL_STITCH --> VOC_WINDOWS
    VOC_WINDOWS --> CROSSFADE
    CROSSFADE --> AUDIO_OUT_OV
```

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:30-144](), [acestep/music_dcae/music_dcae_pipeline.py:146-353]()

### Encoding Process

The `MusicDCAE.encode()` method converts audio waveforms to latent representations:

1. **Resampling**: Input audio at any sample rate is resampled to 44.1kHz using `torchaudio.transforms.Resample` [acestep/music_dcae/music_dcae_pipeline.py:86-92](). The resampler is cached as `self.resampler` at initialization.

2. **Padding**: Audio is padded to be divisible by `8 * 512 = 4096` samples to ensure alignment with the latent temporal stride [acestep/music_dcae/music_dcae_pipeline.py:94-98]().

3. **Mel Spectrogram Generation**: The `forward_mel()` method uses `LogMelSpectrogram` from the vocoder to generate mel spectrograms with 128 mel bins, 2048 FFT size, and 512 hop length [acestep/music_dcae/music_dcae_pipeline.py:68-74]().

4. **Normalization**: Mel values are normalized from range `[-11.0, 3.0]` to `[-1.0, 1.0]` using the transform `(mel - min) / (max - min)` followed by `Normalize(0.5, 0.5)` [acestep/music_dcae/music_dcae_pipeline.py:101-102]().

5. **Latent Encoding**: The normalized mel is passed through `AutoencoderDC.encoder` which performs 8× temporal downsampling, reducing mel frames to latent frames [acestep/music_dcae/music_dcae_pipeline.py:104-107]().

6. **Latent Scaling**: The latent is scaled using `(latent - shift_factor) * scale_factor` where `shift_factor = -1.9091` and `scale_factor = 0.1786` [acestep/music_dcae/music_dcae_pipeline.py:111]().

The temporal compression ratio from audio samples to latent frames is **4096:1** (44.1kHz audio: 512 samples per mel frame × 8 mel frames per latent frame = 4096 samples per latent frame).

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:76-112]()

### Standard Decoding Process

The `MusicDCAE.decode()` method reconstructs audio from latents:

1. **Inverse Latent Scaling**: Applied as `latent / scale_factor + shift_factor` [acestep/music_dcae/music_dcae_pipeline.py:116]().

2. **DCAE Decoding**: `AutoencoderDC.decoder` upsamples latents 8× to reconstruct mel spectrograms [acestep/music_dcae/music_dcae_pipeline.py:121]().

3. **Mel Denormalization**: Inverse transform to recover original mel value range [acestep/music_dcae/music_dcae_pipeline.py:122-123]().

4. **Vocoder Processing**: Each mel channel is decoded separately to reduce VRAM footprint [acestep/music_dcae/music_dcae_pipeline.py:126-129]():
   - `wav_ch1 = self.vocoder.decode(mels[:,0,:,:])`
   - `wav_ch2 = self.vocoder.decode(mels[:,1,:,:])`
   - Channels are concatenated after decoding

5. **Resampling**: If target sample rate differs from 44.1kHz, waveforms are resampled [acestep/music_dcae/music_dcae_pipeline.py:131-137]().

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:114-144]()

### Overlapped Decoding Strategy

For long-form audio generation (>30 seconds), the overlapped decoding strategy in `MusicDCAE.decode_overlap()` reduces VRAM usage by processing audio in windows with overlap-add reconstruction.

#### DCAE Windowing Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `dcae_win_len_latent` | 512 | Window length in latent domain [acestep/music_dcae/music_dcae_pipeline.py:162]() |
| `dcae_mel_win_len` | 4096 | Mel window length (512 × 8) [acestep/music_dcae/music_dcae_pipeline.py:164]() |
| `dcae_anchor_offset` | 128 | Offset from anchor to window start [acestep/music_dcae/music_dcae_pipeline.py:166]() |
| `dcae_anchor_hop` | 256 | Hop between anchor points [acestep/music_dcae/music_dcae_pipeline.py:168]() |
| `dcae_mel_overlap_len` | 1024 | Overlap length to trim/blend [acestep/music_dcae/music_dcae_pipeline.py:170]() |

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:160-170]()

#### Vocoder Windowing Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `vocoder_win_len_audio` | 262144 | Audio samples per window (512 × 512) [acestep/music_dcae/music_dcae_pipeline.py:174]() |
| `vocoder_overlap_len_audio` | 1024 | Audio samples for overlap [acestep/music_dcae/music_dcae_pipeline.py:176]() |
| `vocoder_hop_len_audio` | 260096 | Hop size (win - 2×overlap) [acestep/music_dcae/music_dcae_pipeline.py:178]() |
| `vocoder_input_mel_frames_per_block` | 512 | Mel frames fed to vocoder [acestep/music_dcae/music_dcae_pipeline.py:180]() |
| `crossfade_len_audio` | 128 | Samples for crossfading [acestep/music_dcae/music_dcae_pipeline.py:182]() |

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:172-182]()

#### Windowing Algorithm

```mermaid
graph TB
    START["Start with Latent<br/>Shape: 1 x 8 x 16 x T_latent"]
    
    subgraph "DCAE Stage"
        COMPUTE_ANCHORS["Compute Anchor Points<br/>range(offset, len-offset, hop)"]
        DCAE_LOOP["For each anchor:"]
        SLICE_LATENT["Slice latent window<br/>[anchor-offset : anchor-offset+win_len]"]
        DECODE_WINDOW["AutoencoderDC.decoder produces<br/>fixed-length mel output"]
        TRIM_OVERLAP["Trim overlap regions<br/>first: trim end<br/>middle: trim both<br/>last: trim start"]
        CONCAT_MEL["Concatenate mel segments<br/>Result: 1 x 8 x 128 x T_mel"]
    end
    
    subgraph "Vocoder Stage"
        INIT_VOCODER["Initial vocoder window<br/>mel[:vocoder_input_mel_frames]"]
        VOCODER_LOOP["While p_audio < total_audio_len:"]
        COMPUTE_MEL_SLICE["Compute mel slice<br/>mel[p_audio/512 : p_audio/512+512]"]
        VOCODER_DECODE["ADaMoSHiFiGANV1.decode<br/>produces audio window"]
        CROSSFADE_APPLY["Crossfade with previous<br/>128 sample linear blend"]
        APPEND_AUDIO["Append non-overlapping part"]
        INCREMENT["p_audio += hop_len"]
    end
    
    RESAMPLE["Optional Resample<br/>44.1kHz → target_sr"]
    TRUNCATE["Truncate to target length<br/>based on original latent frames"]
    END["Final Audio Output"]
    
    START --> COMPUTE_ANCHORS
    COMPUTE_ANCHORS --> DCAE_LOOP
    DCAE_LOOP --> SLICE_LATENT
    SLICE_LATENT --> DECODE_WINDOW
    DECODE_WINDOW --> TRIM_OVERLAP
    TRIM_OVERLAP --> DCAE_LOOP
    DCAE_LOOP --> CONCAT_MEL
    
    CONCAT_MEL --> INIT_VOCODER
    INIT_VOCODER --> VOCODER_LOOP
    VOCODER_LOOP --> COMPUTE_MEL_SLICE
    COMPUTE_MEL_SLICE --> VOCODER_DECODE
    VOCODER_DECODE --> CROSSFADE_APPLY
    CROSSFADE_APPLY --> APPEND_AUDIO
    APPEND_AUDIO --> INCREMENT
    INCREMENT --> VOCODER_LOOP
    
    VOCODER_LOOP --> RESAMPLE
    RESAMPLE --> TRUNCATE
    TRUNCATE --> END
```

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:186-353]()

The overlapped decoding is enabled by passing `overlapped_decode=True` to `ACEStepPipeline.__init__()` [acestep/pipeline_ace_step.py:105]() and is used automatically in the pipeline's `__call__` method when `self.overlapped_decode` is `True` [acestep/pipeline_ace_step.py:1297-1301]().

### Vocoder Architecture

The `ADaMoSHiFiGANV1` vocoder combines a ConvNeXt backbone with a HiFiGAN generator:

```mermaid
graph LR
    MEL_IN["Mel Input<br/>C x 128 x T"]
    
    subgraph "ConvNeXtEncoder Backbone"
        STEM["Stem Conv<br/>C → 128 channels<br/>kernel=7"]
        STAGE1["Stage 1<br/>3 ConvNeXt Blocks<br/>128 channels"]
        DOWNSAMPLE1["Downsample<br/>128 → 256"]
        STAGE2["Stage 2<br/>3 ConvNeXt Blocks<br/>256 channels"]
        DOWNSAMPLE2["Downsample<br/>256 → 384"]
        STAGE3["Stage 3<br/>9 ConvNeXt Blocks<br/>384 channels"]
        DOWNSAMPLE3["Downsample<br/>384 → 512"]
        STAGE4["Stage 4<br/>3 ConvNeXt Blocks<br/>512 channels"]
        NORM["LayerNorm"]
    end
    
    subgraph "HiFiGANGenerator Head"
        PRE_CONV["Pre Conv<br/>512 → 1024<br/>kernel=13"]
        UP1["ConvTranspose 1<br/>1024 → 512<br/>upsample 4x"]
        RES1["3 ResBlock1"]
        UP2["ConvTranspose 2<br/>512 → 256<br/>upsample 4x"]
        RES2["3 ResBlock1"]
        UP3_7["ConvTranspose 3-7<br/>5 more upsample layers<br/>2x each"]
        RES3_7["ResBlocks"]
        POST_CONV["Post Conv + Tanh<br/>→ 1 channel<br/>kernel=13"]
    end
    
    AUDIO_OUT["Audio Output<br/>1 x T_audio"]
    
    MEL_IN --> STEM
    STEM --> STAGE1
    STAGE1 --> DOWNSAMPLE1
    DOWNSAMPLE1 --> STAGE2
    STAGE2 --> DOWNSAMPLE2
    DOWNSAMPLE2 --> STAGE3
    STAGE3 --> DOWNSAMPLE3
    DOWNSAMPLE3 --> STAGE4
    STAGE4 --> NORM
    
    NORM --> PRE_CONV
    PRE_CONV --> UP1
    UP1 --> RES1
    RES1 --> UP2
    UP2 --> RES2
    RES2 --> UP3_7
    UP3_7 --> RES3_7
    RES3_7 --> POST_CONV
    POST_CONV --> AUDIO_OUT
```

**Sources:** [acestep/music_dcae/music_vocoder.py:492-571]()

The ConvNeXt backbone provides feature processing with configurable depths `[3, 3, 9, 3]` and dimensions `[128, 256, 384, 512]` [acestep/music_dcae/music_vocoder.py:498-500](). The HiFiGAN generator upsamples by factors `(4, 4, 2, 2, 2, 2, 2)` for total 512× upsampling [acestep/music_dcae/music_vocoder.py:502](), matching the mel hop length of 512 samples.

**Sources:** [acestep/music_dcae/music_vocoder.py:188-264](), [acestep/music_dcae/music_vocoder.py:368-490](), [acestep/music_dcae/music_vocoder.py:492-571]()

---

## Multilingual Support

ACE-Step supports multilingual lyric processing through language detection and language-specific tokenization. The system handles 17 languages with specialized pronunciation rules for Chinese, Japanese, and Korean.

### Language Detection System

```mermaid
graph TB
    LYRIC_INPUT["Lyric Text Input<br/>Multi-line String"]
    SPLIT_LINES["Split by Newlines"]
    
    subgraph "Per-Line Processing"
        LINE["Process Line"]
        LANG_DETECT["LangSegment.getTexts()<br/>Language Detection"]
        GET_COUNTS["LangSegment.getCounts()<br/>Language Frequency"]
        SELECT_LANG["Select Primary Language<br/>Skip 'en' if secondary exists"]
        LANG_MAPPING["Map to Support Languages<br/>spa→es, zh-*→zh"]
        CHECK_SUPPORT{"Language<br/>Supported?"}
        FALLBACK["Fallback to 'en'"]
    end
    
    subgraph "Tokenization"
        STRUCTURE_CHECK{"Structure Pattern<br/>[...]?"}
        ENCODE_EN["VoiceBpeTokenizer.encode(line, 'en')"]
        ENCODE_LANG["VoiceBpeTokenizer.encode(line, lang)"]
        TOKEN_LIST["Token IDs List"]
    end
    
    LYRIC_INPUT --> SPLIT_LINES
    SPLIT_LINES --> LINE
    LINE --> LANG_DETECT
    LANG_DETECT --> GET_COUNTS
    GET_COUNTS --> SELECT_LANG
    SELECT_LANG --> LANG_MAPPING
    LANG_MAPPING --> CHECK_SUPPORT
    CHECK_SUPPORT -->|Yes| STRUCTURE_CHECK
    CHECK_SUPPORT -->|No| FALLBACK
    FALLBACK --> STRUCTURE_CHECK
    
    STRUCTURE_CHECK -->|Yes| ENCODE_EN
    STRUCTURE_CHECK -->|No| ENCODE_LANG
    ENCODE_EN --> TOKEN_LIST
    ENCODE_LANG --> TOKEN_LIST
```

**Sources:** [acestep/pipeline_ace_step.py:426-469](), [acestep/pipeline_ace_step.py:60-78]()

### Supported Languages and Token IDs

The pipeline maps languages to special token IDs that condition the lyric encoder:

| Language | Code | Token ID | Language | Code | Token ID |
|----------|------|----------|----------|------|----------|
| English | `en` | 259 | Russian | `ru` | 267 |
| German | `de` | 260 | Czech | `cs` | 293 |
| French | `fr` | 262 | Polish | `pl` | 294 |
| Spanish | `es` | 284 | Turkish | `tr` | 295 |
| Italian | `it` | 285 | Dutch | `nl` | 297 |
| Portuguese | `pt` | 286 | Arabic | `ar` | 5022 |
| Chinese | `zh` | 5023 | Japanese | `ja` | 5412 |
| Hungarian | `hu` | 5753 | Korean | `ko` | 6152 |
| Hindi | `hi` | 6680 | | | |

**Sources:** [acestep/pipeline_ace_step.py:60-78]()

### Tokenization Implementation

The `tokenize_lyrics()` method processes lyrics line-by-line [acestep/pipeline_ace_step.py:438-469]():

1. **Line Splitting**: Lyrics are split by newlines, with empty lines encoded as token `[2]` (separator).

2. **Language Detection**: Each line is passed through `LangSegment.getTexts()` which returns language frequency counts [acestep/pipeline_ace_step.py:429-436](). If English is the primary language but a secondary language exists, the secondary language is selected.

3. **Language Mapping**: 
   - Spanish variants (`spa`) map to `es`
   - Chinese variants (`zh-cn`, `zh-tw`) map to `zh`
   - Unsupported languages fall back to `en`

4. **Structure Pattern Handling**: Lines matching `structure_pattern = re.compile(r"\[.*?\]")` (like `[Verse]`, `[Chorus]`) are always encoded as English [acestep/pipeline_ace_step.py:80](), [acestep/pipeline_ace_step.py:457-458]().

5. **BPE Encoding**: The `VoiceBpeTokenizer.encode(line, lang)` method generates token IDs using language-specific pronunciation rules [acestep/pipeline_ace_step.py:460]().

6. **Token Assembly**: Token sequences are assembled as `[261, ...tokens..., 2, ...tokens..., 2]` where:
   - `261` is the start token
   - `2` is the line separator
   - Token IDs represent phonemes/characters

**Sources:** [acestep/pipeline_ace_step.py:438-469]()

### Language Filter Configuration

The language detection system uses a filter list from `language_filters.default` containing 99 language codes [acestep/language_segmentation/language_filters.py:1-99](). The filter is initialized in the pipeline constructor:

```python
lang_segment = LangSegment()
lang_segment.setfilters(language_filters.default)
```

**Sources:** [acestep/pipeline_ace_step.py:216-218](), [acestep/language_segmentation/language_filters.py:1-99]()

### Integration with ConformerEncoder

The tokenized lyric sequences are processed by the `ConformerEncoder` in the transformer model. The encoder receives:

- `lyric_token_idx`: Token ID sequence [acestep/pipeline_ace_step.py:509]()
- `lyric_mask`: Binary mask indicating valid tokens [acestep/pipeline_ace_step.py:510]()

During inference, the lyric embeddings are concatenated with text prompt embeddings and used as conditioning for the diffusion process [acestep/pipeline_ace_step.py:996-999]().

**Sources:** [acestep/pipeline_ace_step.py:996-999](), [acestep/pipeline_ace_step.py:509-510]()

---

## FlowEdit Algorithm

FlowEdit is a flow-matching based editing algorithm that enables semantic modifications to audio while preserving structural information. Unlike standard diffusion editing which requires noise inversion, FlowEdit operates directly in the probability flow ODE framework.

### Algorithm Overview

```mermaid
graph TB
    START["Input: Source Audio x_src<br/>Source Conditions c_src<br/>Target Conditions c_tgt"]
    
    ENCODE["MusicDCAE.encode()<br/>x_src → latent z_src"]
    
    subgraph "FlowEdit Diffusion Process"
        INIT["Initialize z_edit = z_src<br/>x_tar = None<br/>t = 1.0 (noise)"]
        
        TIMESTEP_LOOP["For t in timesteps[n_min:n_max]:"]
        
        subgraph "Velocity Calculation Loop"
            NOISE_LOOP["For k in range(n_avg):"]
            FWD_NOISE["Sample forward noise ε"]
            Z_SRC_T["z_src(t) = (1-t)x_src + t·ε"]
            Z_TAR_T["z_tar(t) = z_edit + z_src(t) - x_src"]
            
            CALC_V_SRC["V_src = ACEStepTransformer2DModel(z_src(t), c_src, t)"]
            CALC_V_TAR["V_tar = ACEStepTransformer2DModel(z_tar(t), c_tgt, t)"]
            V_DELTA["V_delta += (V_tar - V_src) / n_avg"]
        end
        
        EULER_STEP["z_edit = z_edit + (t_next - t) · V_delta"]
        
        TRANSITION{"t >= n_max?"}
        
        REGULAR_SAMPLE["Regular Sampling Phase<br/>Sample x_tar with c_tgt<br/>for last n_min steps"]
    end
    
    DECODE["MusicDCAE.decode() or decode_overlap()<br/>z_edit or x_tar → audio"]
    END["Output: Edited Audio"]
    
    START --> ENCODE
    ENCODE --> INIT
    INIT --> TIMESTEP_LOOP
    TIMESTEP_LOOP --> NOISE_LOOP
    NOISE_LOOP --> FWD_NOISE
    FWD_NOISE --> Z_SRC_T
    Z_SRC_T --> Z_TAR_T
    Z_TAR_T --> CALC_V_SRC
    CALC_V_SRC --> CALC_V_TAR
    CALC_V_TAR --> V_DELTA
    V_DELTA --> NOISE_LOOP
    NOISE_LOOP --> EULER_STEP
    EULER_STEP --> TRANSITION
    TRANSITION -->|No| TIMESTEP_LOOP
    TRANSITION -->|Yes| REGULAR_SAMPLE
    REGULAR_SAMPLE --> DECODE
    DECODE --> END
```

**Sources:** [acestep/pipeline_ace_step.py:565-767]()

### Mathematical Formulation

FlowEdit operates on the probability flow ODE of the form:

```
dz/dt = V(z, c, t)
```

where `V` is the velocity field predicted by the transformer. The core insight is computing the velocity difference:

```
V_delta = V(z_tar(t), c_tgt, t) - V(z_src(t), c_src, t)
```

This velocity difference represents the "edit direction" in the flow space. The algorithm maintains:

1. **Source trajectory**: `z_src(t) = (1-t)·x_src + t·ε` where `ε ~ N(0,1)`
2. **Target trajectory**: `z_tar(t) = z_edit + (z_src(t) - x_src)`
3. **Edit update**: `z_edit = z_edit + (t_next - t)·V_delta`

**Sources:** [acestep/pipeline_ace_step.py:683-713]()

### Implementation Details

The `flowedit_diffusion_process()` method implements the algorithm [acestep/pipeline_ace_step.py:565-767]():

#### Phase 1: Edit Interval (n_min to n_max)

During the edit interval, the algorithm alternates between source and target trajectories:

```python
# For each timestep t
for i, t in enumerate(timesteps):
    if i < n_min:
        continue  # Skip early timesteps
    
    t_i = t / 1000
    t_im1 = timesteps[i+1] / 1000 if i+1 < len(timesteps) else 0
    
    if i < n_max:
        # Average V predictions over n_avg samples
        V_delta_avg = torch.zeros_like(x_src)
        for k in range(n_avg):
            fwd_noise = randn_tensor(...)
            zt_src = (1 - t_i) * x_src + t_i * fwd_noise
            zt_tar = zt_edit + zt_src - x_src
            
            Vt_src, Vt_tar = self.calc_v(...)
            V_delta_avg += (1 / n_avg) * (Vt_tar - Vt_src)
        
        # Euler step
        zt_edit = zt_edit + (t_im1 - t_i) * V_delta_avg
```

**Sources:** [acestep/pipeline_ace_step.py:660-713]()

#### Phase 2: Regular Sampling (n_max to end)

After the edit interval, standard flow-matching sampling is performed:

```python
else:  # i >= n_max
    if i == n_max:
        # Initialize from edited latent
        fwd_noise = randn_tensor(...)
        scheduler._init_step_index(t)
        sigma = scheduler.sigmas[scheduler.step_index]
        xt_src = sigma * fwd_noise + (1.0 - sigma) * x_src
        xt_tar = zt_edit + xt_src - x_src
    
    _, Vt_tar = self.calc_v(...)
    xt_tar = xt_tar + (t_im1 - t_i) * Vt_tar
```

**Sources:** [acestep/pipeline_ace_step.py:720-764]()

#### Velocity Calculation with Guidance

The `calc_v()` method computes velocity predictions with optional APG guidance [acestep/pipeline_ace_step.py:472-563]():

```python
def calc_v(self, zt_src, zt_tar, t, 
           encoder_text_hidden_states, target_encoder_text_hidden_states,
           speaker_embds, target_speaker_embeds,
           lyric_token_ids, target_lyric_token_ids,
           guidance_scale, target_guidance_scale,
           cfg_type="apg", ...):
    
    # Source prediction
    noise_pred_src = self.ace_step_transformer(
        hidden_states=zt_src, timestep=t,
        encoder_text_hidden_states=encoder_text_hidden_states,
        speaker_embeds=speaker_embds,
        lyric_token_idx=lyric_token_ids, ...)
    
    if do_classifier_free_guidance:
        noise_pred_cond, noise_pred_uncond = noise_pred_src.chunk(2)
        noise_pred_src = apg_forward(
            pred_cond=noise_pred_cond,
            pred_uncond=noise_pred_uncond,
            guidance_scale=guidance_scale, ...)
    
    # Target prediction (similar)
    ...
    
    return noise_pred_src, noise_pred_tar
```

**Sources:** [acestep/pipeline_ace_step.py:472-563]()

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_min` | 0 | Start timestep for editing (fraction of total steps) [acestep/pipeline_ace_step.py:581]() |
| `n_max` | 1.0 | End timestep for editing (fraction of total steps) [acestep/pipeline_ace_step.py:582]() |
| `n_avg` | 1 | Number of noise samples to average per step [acestep/pipeline_ace_step.py:583]() |
| `guidance_scale` | 15.0 | Source condition guidance strength [acestep/pipeline_ace_step.py:584]() |
| `target_guidance_scale` | 15.0 | Target condition guidance strength [acestep/pipeline_ace_step.py:585]() |
| `infer_steps` | 60 | Total diffusion steps [acestep/pipeline_ace_step.py:586]() |
| `scheduler_type` | "euler" | Scheduler type (euler/heun/pingpong) [acestep/pipeline_ace_step.py:587]() |

**Sources:** [acestep/pipeline_ace_step.py:581-587]()

### Usage in Pipeline

FlowEdit is invoked by the `edit` task mode:

```python
# In ACEStepPipeline.__call__()
if task_type == "edit":
    src_latents, _ = self.encode_audio(src_audio_path)
    target_latents = self.flowedit_diffusion_process(
        encoder_text_hidden_states=target_text_embeddings,
        target_encoder_text_hidden_states=target_text_embeddings,
        src_latents=src_latents,
        n_min=flowedit_n_min,  # e.g., 0.0
        n_max=flowedit_n_max,  # e.g., 0.8
        n_avg=flowedit_n_avg,  # e.g., 3
        ...)
```

**Sources:** [acestep/pipeline_ace_step.py:1253-1273]()

### PingPong Scheduler Support

When `scheduler_type="pingpong"`, the algorithm uses stochastic updates instead of deterministic Euler steps:

```python
if scheduler_type != "pingpong":
    # Deterministic ODE
    zt_edit = zt_edit + (t_im1 - t_i) * V_delta_avg
else:
    # Stochastic SDE
    zt_edit_denoised = zt_edit - t_i * V_delta_avg
    noise = torch.empty_like(zt_edit).normal_(generator=...)
    prev_sample = (1 - t_im1) * zt_edit_denoised + t_im1 * noise
```

**Sources:** [acestep/pipeline_ace_step.py:710-718]()

---

## SSL Training Objectives

ACE-Step uses self-supervised learning (SSL) objectives during fine-tuning to maintain audio quality and musicality. The system incorporates two SSL models: MERT (music-specific) and mHuBERT (multilingual speech).

### SSL Architecture in Training

```mermaid
graph TB
    subgraph "Training Data"
        AUDIO["Training Audio<br/>48kHz Stereo<br/>N x 2 x T"]
        PROMPT["Text Prompts"]
        LYRICS["Lyrics + Metadata"]
    end
    
    subgraph "Conditioning Encoders - Frozen"
        TEXT_ENC["UMT5EncoderModel<br/>Text Embeddings"]
        DCAE["MusicDCAE.encode()<br/>Audio → Latents"]
    end
    
    subgraph "SSL Feature Extractors - Frozen"
        MERT_RESAMPLE["Resample 48k→24k<br/>Stereo → Mono"]
        MERT_NORM["Zero-mean Unit-variance<br/>Normalization"]
        MERT_CHUNK["Chunk to 5s segments"]
        MERT_MODEL["MERT-v1-330M<br/>AutoModel"]
        MERT_HIDDEN["Hidden States<br/>N x T_mert x 1024"]
        
        HUBERT_RESAMPLE["Resample 48k→16k<br/>Stereo → Mono"]
        HUBERT_NORM["Zero-mean Unit-variance<br/>Normalization"]
        HUBERT_CHUNK["Chunk to 30s segments"]
        HUBERT_MODEL["mHuBERT-147<br/>AutoModel"]
        HUBERT_HIDDEN["Hidden States<br/>N x T_hubert x 1024"]
    end
    
    subgraph "ACEStepTransformer - Trainable LoRA"
        TRANSFORMER["ACEStepTransformer2DModel<br/>+ LoRA Adapters"]
        NOISE_PRED["Noise Prediction Head<br/>Main Output"]
        MERT_PROJ["MERT Projection Head<br/>ssl_proj_mert<br/>N x T x 1024"]
        HUBERT_PROJ["mHuBERT Projection Head<br/>ssl_proj_mhubert<br/>N x T x 1024"]
    end
    
    subgraph "Loss Computation"
        FLOW_LOSS["Flow Matching Loss<br/>MSE(pred, target)"]
        MERT_LOSS["MERT SSL Loss<br/>MSE(mert_proj, mert_hidden)"]
        HUBERT_LOSS["mHuBERT SSL Loss<br/>MSE(hubert_proj, hubert_hidden)"]
        TOTAL_LOSS["Total Loss<br/>flow + ssl_coeff·(mert + hubert)/2"]
    end
    
    AUDIO --> DCAE
    AUDIO --> MERT_RESAMPLE
    AUDIO --> HUBERT_RESAMPLE
    PROMPT --> TEXT_ENC
    
    DCAE --> TRANSFORMER
    TEXT_ENC --> TRANSFORMER
    LYRICS --> TRANSFORMER
    
    MERT_RESAMPLE --> MERT_NORM
    MERT_NORM --> MERT_CHUNK
    MERT_CHUNK --> MERT_MODEL
    MERT_MODEL --> MERT_HIDDEN
    
    HUBERT_RESAMPLE --> HUBERT_NORM
    HUBERT_NORM --> HUBERT_CHUNK
    HUBERT_CHUNK --> HUBERT_MODEL
    HUBERT_MODEL --> HUBERT_HIDDEN
    
    TRANSFORMER --> NOISE_PRED
    TRANSFORMER --> MERT_PROJ
    TRANSFORMER --> HUBERT_PROJ
    
    NOISE_PRED --> FLOW_LOSS
    MERT_PROJ --> MERT_LOSS
    MERT_HIDDEN --> MERT_LOSS
    HUBERT_PROJ --> HUBERT_LOSS
    HUBERT_HIDDEN --> HUBERT_LOSS
    
    FLOW_LOSS --> TOTAL_LOSS
    MERT_LOSS --> TOTAL_LOSS
    HUBERT_LOSS --> TOTAL_LOSS
```

**Sources:** [trainer.py:36-143](), [trainer.py:488-600]()

### MERT SSL Processing

MERT (Music Understanding Model with Large-Scale Self-supervised Training) is a music-specific SSL model trained on 160K hours of music data.

#### MERT Feature Extraction Pipeline

The `infer_mert_ssl()` method processes audio for MERT [trainer.py:145-221]():

1. **Resampling and Mixing**: Audio is downsampled from 48kHz to 24kHz and converted from stereo to mono:
   ```python
   mert_input_wavs_mono_24k = self.resampler_mert(target_wavs.mean(dim=1))
   ```
   [trainer.py:147]()

2. **Normalization**: Each audio sample is normalized to zero-mean, unit-variance based on its actual content length (excluding padding):
   ```python
   means = torch.stack([
       mert_input_wavs_mono_24k[i, :actual_lengths_24k[i]].mean()
       for i in range(bsz)
   ])
   vars = torch.stack([...])
   mert_input_wavs_mono_24k = (mert_input_wavs_mono_24k - means.view(-1, 1)) / \
                               torch.sqrt(vars.view(-1, 1) + 1e-7)
   ```
   [trainer.py:152-166]()

3. **Chunking**: Audio is split into 5-second chunks (120,000 samples at 24kHz) to fit GPU memory:
   ```python
   chunk_size = 24000 * 5  # 5 seconds
   for start in range(0, actual_length, chunk_size):
       end = min(start + chunk_size, actual_length)
       chunk = audio[start:end]
       if len(chunk) < chunk_size:
           chunk = F.pad(chunk, (0, chunk_size - len(chunk)))
   ```
   [trainer.py:170-189]()

4. **Feature Extraction**: MERT model processes chunks and extracts hidden states with stride 320:
   ```python
   with torch.no_grad():
       mert_ssl_hidden_states = self.mert_model(all_chunks).last_hidden_state
   chunk_num_features = [(length + 319) // 320 for length in chunk_actual_lengths]
   ```
   [trainer.py:195-200]()

5. **Concatenation**: Hidden states from all chunks are concatenated back into per-audio sequences [trainer.py:209-219]().

**Sources:** [trainer.py:145-221]()

### mHuBERT SSL Processing

mHuBERT (Multilingual HuBERT) is trained on 147 languages and captures linguistic/phonetic information.

#### mHuBERT Feature Extraction Pipeline

The `infer_mhubert_ssl()` method processes audio for mHuBERT [trainer.py:223-297]():

1. **Resampling**: 48kHz stereo → 16kHz mono:
   ```python
   mhubert_input_wavs_mono_16k = self.resampler_mhubert(target_wavs.mean(dim=1))
   ```
   [trainer.py:226]()

2. **Normalization**: Same zero-mean unit-variance normalization as MERT [trainer.py:231-245]().

3. **Chunking**: Split into 30-second chunks (480,000 samples at 16kHz):
   ```python
   chunk_size = 16000 * 30  # 30 seconds
   ```
   [trainer.py:248]()

4. **Feature Extraction**: mHuBERT processes with stride 320 [trainer.py:272-277]().

5. **Concatenation**: Reconstruct full-length sequences [trainer.py:286-296]().

**Sources:** [trainer.py:223-297]()

### SSL Projection Heads

The `ACEStepTransformer2DModel` contains two projection heads that map transformer hidden states to SSL feature space:

```python
# In transformer forward()
if ssl_hidden_states is not None and len(ssl_hidden_states) > 0:
    proj_losses = []
    
    # MERT projection
    mert_target = ssl_hidden_states[0]  # List of variable-length tensors
    mert_proj = self.ssl_proj_mert(hidden_states_flatten)  # N x T x 1024
    mert_loss = compute_ssl_loss(mert_proj, mert_target)
    proj_losses.append(("mert", mert_loss))
    
    # mHuBERT projection
    if len(ssl_hidden_states) > 1:
        hubert_target = ssl_hidden_states[1]
        hubert_proj = self.ssl_proj_mhubert(hidden_states_flatten)
        hubert_loss = compute_ssl_loss(hubert_proj, hubert_target)
        proj_losses.append(("mhubert", hubert_loss))
```

The projection heads are linear layers with LayerNorm that map from the transformer's hidden dimension (e.g., 3072) to 1024 to match SSL model output dimensions.

**Sources:** [trainer.py:530-541]()

### Loss Computation

The total training loss combines flow-matching and SSL objectives [trainer.py:544-586]():

```python
# Flow matching loss (main objective)
selected_model_pred = (model_pred * mask).reshape(bsz, -1).contiguous()
selected_target = (target * mask).reshape(bsz, -1).contiguous()
loss = F.mse_loss(selected_model_pred, selected_target, reduction="none")
loss = loss.mean(1) * mask.reshape(bsz, -1).mean(1)
loss = loss.mean()

# SSL projection losses
total_proj_loss = 0.0
for k, v in proj_losses:
    total_proj_loss += v
if len(proj_losses) > 0:
    total_proj_loss = total_proj_loss / len(proj_losses)

# Combined loss
loss = loss + total_proj_loss * self.ssl_coeff
```

**Loss Components:**

| Component | Weight | Description |
|-----------|--------|-------------|
| Flow Matching Loss | 1.0 | MSE between predicted and target velocity |
| MERT SSL Loss | `ssl_coeff` | MSE between projection and MERT features |
| mHuBERT SSL Loss | `ssl_coeff` | MSE between projection and mHuBERT features |

Default `ssl_coeff = 1.0` [trainer.py:49](), giving equal weight to main and SSL objectives.

**Sources:** [trainer.py:544-586]()

### Training Configuration

SSL training is enabled only during training mode, not validation:

```python
def preprocess(self, batch, train=True):
    mert_ssl_hidden_states = None
    mhubert_ssl_hidden_states = None
    if train:
        with torch.amp.autocast(device_type="cuda", dtype=dtype):
            mert_ssl_hidden_states = self.infer_mert_ssl(target_wavs, wav_lengths)
            mhubert_ssl_hidden_states = self.infer_mhubert_ssl(target_wavs, wav_lengths)
```

[trainer.py:326-332]()

The SSL models are loaded as frozen (`.eval()`, `requires_grad_(False)`) at initialization:

```python
self.mert_model = AutoModel.from_pretrained(
    "m-a-p/MERT-v1-330M", trust_remote_code=True
).eval()
self.mert_model.requires_grad_(False)

self.hubert_model = AutoModel.from_pretrained(
    "utter-project/mHuBERT-147"
).eval()
self.hubert_model.requires_grad_(False)
```

[trainer.py:100-134]()

**Sources:** [trainer.py:95-143](), [trainer.py:316-405]()

### Memory Optimization

SSL feature extraction uses chunking to avoid OOM errors on long audio:

- **MERT**: 5-second chunks → ~375 features per chunk (120k samples / 320 stride) [trainer.py:170]()
- **mHuBERT**: 30-second chunks → ~1500 features per chunk (480k samples / 320 stride) [trainer.py:248]()

For a 3-minute audio (180 seconds):
- MERT: 36 chunks × 375 features = 13,500 features
- mHuBERT: 6 chunks × 1500 features = 9,000 features

The chunking strategy balances GPU memory constraints with computational efficiency.

**Sources:** [trainer.py:170-189](), [trainer.py:248-266]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_log_mel.py](acestep/music_dcae/music_log_mel.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)

</details>



This page documents the technical details of ACE-Step's audio processing pipeline, which handles bidirectional conversion between raw audio waveforms and compressed latent representations. This includes mel spectrogram generation, the DCAE encoder/decoder architecture, vocoder design, and overlapped processing strategies for long-form audio generation.

---

## Audio Processing Overview

The audio processing pipeline in ACE-Step operates on a three-stage transformation:

**Audio (48kHz) → Mel Spectrogram (44.1kHz) → Latent Representation**

This compression allows the diffusion model to operate in a highly compressed latent space, improving computational efficiency and generation quality.

### Data Flow and Code Entities

The following diagram maps the conceptual audio processing stages to the specific classes and functions in the codebase.

```mermaid
graph LR
    subgraph "Encoding Path (MusicDCAE.encode)"
        AUDIO_IN["Audio Input<br/>48kHz Stereo"]
        RESAMPLE["torchaudio.transforms.Resample"]
        MEL["LogMelSpectrogram<br/>(via MusicDCAE.forward_mel)"]
        NORM["transforms.Normalize"]
        DCAE_ENC["AutoencoderDC.encoder"]
        LATENT["Latent Tensor"]
    end
    
    subgraph "Decoding Path (MusicDCAE.decode / decode_overlap)"
        LATENT_IN["Latent Tensor"]
        DCAE_DEC["AutoencoderDC.decoder"]
        DENORM["Mel Range Scaling"]
        VOC_BACK["ConvNeXtEncoder<br/>(Vocoder Backbone)"]
        VOC_GEN["Generator<br/>(HiFiGAN)"]
        AUDIO_OUT["Audio Output"]
    end
    
    AUDIO_IN --> RESAMPLE
    RESAMPLE --> MEL
    MEL --> NORM
    NORM --> DCAE_ENC
    DCAE_ENC --> LATENT
    
    LATENT_IN --> DCAE_DEC
    DCAE_DEC --> DENORM
    DENORM --> VOC_BACK
    VOC_BACK --> VOC_GEN
    VOC_GEN --> AUDIO_OUT
```

**Key Compression Ratios:**
- Temporal compression: 512 audio samples → 1 mel frame (via STFT) [acestep/music_dcae/music_log_mel.py:73]().
- DCAE compression: 8 mel frames → 1 latent frame [acestep/music_dcae/music_dcae_pipeline.py:57-58]().
- Overall: **4096 audio samples (at 44.1kHz) → 1 latent frame** [acestep/music_dcae/music_dcae_pipeline.py:108-110]().

Sources: [acestep/music_dcae/music_dcae_pipeline.py:40-60](), [acestep/music_dcae/music_dcae_pipeline.py:76-145](), [acestep/music_dcae/music_log_mel.py:67-115]()

---

## Mel Spectrogram Generation

ACE-Step uses `LogMelSpectrogram` to convert audio waveforms into mel spectrograms, which serve as an intermediate representation.

### LogMelSpectrogram Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `sample_rate` | 44100 Hz | Internal processing sample rate [acestep/music_dcae/music_dcae_pipeline.py:46]() |
| `n_fft` | 2048 | FFT window size [acestep/music_log_mel.py:71]() |
| `win_length` | 2048 | STFT window length [acestep/music_log_mel.py:72]() |
| `hop_length` | 512 | STFT hop size (determines temporal resolution) [acestep/music_log_mel.py:73]() |
| `n_mels` | 128 | Number of mel filterbanks [acestep/music_log_mel.py:74]() |

### Normalization Strategy

After mel spectrogram generation, values are normalized using empirically determined bounds in `MusicDCAE.encode()`:

```python
# Min/max values observed in training data
self.min_mel_value = -11.0
self.max_mel_value = 3.0

# Normalize to [0, 1]
mels = (mels - self.min_mel_value) / (self.max_mel_value - self.min_mel_value)

# Transform to [-1, 1] for DCAE input
self.transform = transforms.Compose([transforms.Normalize(0.5, 0.5)])
```

Sources: [acestep/music_dcae/music_dcae_pipeline.py:53-54](), [acestep/music_dcae/music_dcae_pipeline.py:100-102](), [acestep/music_log_mel.py:67-115]()

---

## Audio Encoding (Audio → Latents)

The `MusicDCAE.encode()` method converts stereo audio into compressed latent representations.

1. **Resampling**: Input audio (typically 48kHz) is resampled to 44.1kHz [acestep/music_dcae/music_dcae_pipeline.py:86-92]().
2. **Padding**: Audio is padded to a multiple of 4096 samples (`8 * 512`) to ensure integer division in the DCAE [acestep/music_dcae/music_dcae_pipeline.py:95-98]().
3. **Mel Extraction**: The `forward_mel` function calls the vocoder's `mel_transform` [acestep/music_dcae/music_dcae_pipeline.py:68-74]().
4. **DCAE Forward**: The normalized mel spectrogram is passed through `self.dcae.encoder` [acestep/music_dcae/music_dcae_pipeline.py:104-106]().
5. **Latent Scaling**: Latents are shifted and scaled to improve diffusion training stability:
   - `scale_factor = 0.1786` [acestep/music_dcae/music_dcae_pipeline.py:59]()
   - `shift_factor = -1.9091` [acestep/music_dcae/music_dcae_pipeline.py:60]()
   - `latents = (latents - shift_factor) * scale_factor` [acestep/music_dcae/music_dcae_pipeline.py:111]()

Sources: [acestep/music_dcae/music_dcae_pipeline.py:76-112]()

---

## Audio Decoding (Latents → Audio)

### Standard Decoding

The `MusicDCAE.decode()` method implements straightforward per-sample decoding. To minimize VRAM footprint, stereo channels are decoded sequentially [acestep/music_dcae/music_dcae_pipeline.py:127-129]().

```python
# Channel-wise decoding to save memory
wav_ch1 = self.vocoder.decode(mels[:,0,:,:]).squeeze(1).cpu()
wav_ch2 = self.vocoder.decode(mels[:,1,:,:]).squeeze(1).cpu()
wav = torch.cat([wav_ch1, wav_ch2], dim=0)
```

Sources: [acestep/music_dcae/music_dcae_pipeline.py:115-144]()

### Overlapped Decoding for Long Audio

The `MusicDCAE.decode_overlap()` method handles long sequences using a sliding window approach with overlap-add processing to prevent memory overflow and boundary artifacts.

#### DCAE Overlapped Processing
The DCAE decoder operates on overlapping windows in the latent domain:
- `dcae_win_len_latent`: 512 frames [acestep/music_dcae/music_dcae_pipeline.py:162]().
- `dcae_anchor_hop`: 256 frames (50% overlap) [acestep/music_dcae/music_dcae_pipeline.py:168]().
- `dcae_mel_overlap_len`: 1024 frames in mel domain are trimmed to maintain continuity [acestep/music_dcae/music_dcae_pipeline.py:170]().

#### Vocoder Overlapped Processing
The vocoder processes mel spectrograms in blocks, applying a linear crossfade at the boundaries [acestep/music_dcae/music_dcae_pipeline.py:183-184]().
- `vocoder_win_len_audio`: 262,144 samples (`512 * 512`) [acestep/music_dcae/music_dcae_pipeline.py:174]().
- `crossfade_len_audio`: 128 samples for blending [acestep/music_dcae/music_dcae_pipeline.py:182]().

```mermaid
graph TD
    LATENT["Latent Sequence"] --> WINDOWS["Latent Windows<br/>(512 frames)"]
    WINDOWS --> DCAE_DEC["DCAE Decoder"]
    DCAE_DEC --> MEL_TRIM["Trim & Concat<br/>Mel Spectrogram"]
    MEL_TRIM --> VOC_BLOCKS["Vocoder Blocks<br/>(512 mel frames)"]
    VOC_BLOCKS --> VOC_DEC["Vocoder Decode"]
    VOC_DEC --> XFADE["Linear Crossfade<br/>(128 samples)"]
    XFADE --> AUDIO["Final Waveform"]
```

Sources: [acestep/music_dcae/music_dcae_pipeline.py:147-186](), [acestep/music_dcae/music_dcae_pipeline.py:213-353]()

---

## Vocoder Architecture: ADaMoSHiFiGAN

The vocoder `ADaMoSHiFiGANV1` converts mel spectrograms to waveforms using a **ConvNeXt backbone** for feature processing followed by a **HiFiGAN generator**.

### ConvNeXt Backbone
The backbone is a `ConvNeXtEncoder` adapted for 1D audio processing [acestep/music_dcae/music_vocoder.py:188]().
- **Stages**: 4 stages with depths `[3, 3, 9, 3]` [acestep/music_dcae/music_vocoder.py:192]().
- **Dimensions**: Channel growth `[128, 256, 384, 512]` [acestep/music_dcae/music_vocoder.py:193]().
- **Block**: Uses `ConvNeXtBlock` with depthwise convolution and pointwise expansion [acestep/music_dcae/music_vocoder.py:103-168]().

### HiFiGAN Generator
The generator upsamples the backbone features to audio resolution [acestep/music_dcae/music_vocoder.py:492]().
- **Upsampling**: 7 stages with rates `(4, 4, 2, 2, 2, 2, 2)`, totaling 512x upsampling [acestep/music_dcae/music_vocoder.py:502]().
- **ResBlocks**: Multi-scale receptive fields using kernel sizes `(3, 7, 11, 13)` [acestep/music_dcae/music_vocoder.py:504]().
- **Parallel Processing**: Each upsampling stage processes features through 4 parallel `ResBlock1` modules with different dilation patterns [acestep/music_dcae/music_vocoder.py:438-475]().

### Vocoder Data Flow

```mermaid
graph TB
    MEL["Mel Spectrogram<br/>(128 bins)"]
    STEM["ConvNeXt Stem<br/>(128 channels)"]
    STAGES["ConvNeXt Stages<br/>(128 -> 512 channels)"]
    UP["Upsampling Layers<br/>(ConvTranspose1d)"]
    RES["Parallel ResBlocks<br/>(Multi-scale)"]
    POST["Post-Conv & Tanh"]
    WAV["Waveform"]

    MEL --> STEM
    STEM --> STAGES
    STAGES --> UP
    UP --> RES
    RES --> UP
    RES --> POST
    POST --> WAV
```

Sources: [acestep/music_dcae/music_vocoder.py:103-168](), [acestep/music_dcae/music_vocoder.py:188-263](), [acestep/music_dcae/music_vocoder.py:492-571]()

---

# Page: Multilingual Support

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/language_segmentation/LangSegment.py](acestep/language_segmentation/LangSegment.py)
- [acestep/language_segmentation/__init__.py](acestep/language_segmentation/__init__.py)
- [acestep/language_segmentation/utils/__init__.py](acestep/language_segmentation/utils/__init__.py)
- [acestep/language_segmentation/utils/num.py](acestep/language_segmentation/utils/num.py)
- [acestep/models/lyrics_utils/zh_num2words.py](acestep/models/lyrics_utils/zh_num2words.py)
- [requirements.txt](requirements.txt)

</details>



ACE-Step provides comprehensive multilingual support for both text prompts and lyrics, enabling music generation across diverse linguistic contexts. The system automatically detects the language of input lyrics and applies language-specific tokenization strategies to ensure proper pronunciation and phonetic representation. This capability is critical for maintaining linguistic accuracy in vocal music generation across different writing systems (Latin, Cyrillic, CJK, Arabic, Devanagari, etc.).

The multilingual system operates at three levels:
1.  **Language Detection**: Automatic identification of input language using statistical models.
2.  **Language-specific Tokenization**: BPE (Byte-Pair Encoding) tokenization adapted for each language's phonetic characteristics.
3.  **Unified Encoding**: Conversion to a common token space that the `ConformerEncoder` can process.

---

## Supported Languages

ACE-Step supports 17 primary languages, each mapped to a unique token ID in the model's vocabulary space. The system prioritizes languages commonly used in music production and vocal content.

### Language Token Mapping

| Language | Code | Token ID | Script Family | Notes |
| :--- | :--- | :--- | :--- | :--- |
| English | `en` | 259 | Latin | Default fallback language |
| German | `de` | 260 | Latin | - |
| French | `fr` | 262 | Latin | - |
| Spanish | `es` | 284 | Latin | Alias: `spa` |
| Italian | `it` | 285 | Latin | - |
| Portuguese | `pt` | 286 | Latin | - |
| Polish | `pl` | 294 | Latin | - |
| Turkish | `tr` | 295 | Latin | - |
| Russian | `ru` | 267 | Cyrillic | - |
| Czech | `cs` | 293 | Latin | - |
| Dutch | `nl` | 297 | Latin | - |
| Arabic | `ar` | 5022 | Arabic | RTL script |
| Chinese | `zh` | 5023 | CJK | All variants mapped to `zh` |
| Japanese | `ja` | 5412 | CJK + Kana | - |
| Hungarian | `hu` | 5753 | Latin | - |
| Korean | `ko` | 6152 | Hangul | - |
| Hindi | `hi` | 6680 | Devanagari | - |

The token IDs are used to prefix lyric sequences, enabling the model to condition generation on the detected language. Higher token IDs (>5000) typically indicate non-Latin scripts requiring specialized tokenization.

**Sources**: [acestep/pipeline_ace_step.py:60-78]()

---

## Language Detection and Segmentation

The `LangSegment` class serves as the core utility for identifying and splitting words across different languages (Chinese, English, Japanese, Korean) to make text more suitable for TTS-like processing in music generation [acestep/language_segmentation/LangSegment.py:77-81](). It leverages `py3langid` for statistical language identification [acestep/language_segmentation/LangSegment.py:65-65]().

### Language Detection Architecture

```mermaid
flowchart TD
    INPUT["Input Lyrics<br/>(Multi-line String)"]
    SPLIT["Split by Newlines"]
    
    subgraph "Per-Line Processing [LangSegment.py]"
        LINE["Individual Line"]
        DETECT["LanguageIdentifier.classify()"]
        COUNTS["Counter of Lang Codes"]
        RANK["Ranked Language Codes"]
        SELECT["Select Primary Language"]
    end
    
    FALLBACK["Language Not in<br/>SUPPORT_LANGUAGES?"]
    DEFAULT["Default to English (en)"]
    LANG_CODE["Final Language Code"]
    
    INPUT --> SPLIT
    SPLIT --> LINE
    LINE --> DETECT
    DETECT --> COUNTS
    COUNTS --> RANK
    RANK --> SELECT
    SELECT --> FALLBACK
    FALLBACK -->|"Yes"| DEFAULT
    FALLBACK -->|"No"| LANG_CODE
    DEFAULT --> LANG_CODE
```

### Detection Process

The `get_lang` method in `ACEStepPipeline` implements language detection with fallback logic:

1.  **Text Analysis**: The `LangSegment` utility analyzes character patterns. It can support up to 97 different languages [acestep/language_segmentation/LangSegment.py:81-81]().
2.  **Ranking**: Returns languages ranked by confidence scores.
3.  **Primary Selection**: Selects the most confident prediction, but skips English if a second language has higher confidence [acestep/pipeline_ace_step.py:431-434]().
4.  **Validation**: Checks if the detected language exists in the `SUPPORT_LANGUAGES` map [acestep/pipeline_ace_step.py:60-78]().
5.  **Fallback**: Defaults to English for unsupported or ambiguous cases [acestep/pipeline_ace_step.py:435-436]().

**Sources**: [acestep/pipeline_ace_step.py:426-436](), [acestep/language_segmentation/LangSegment.py:65-81]()

---

## Chinese Language Special Handling

Chinese text processing includes advanced normalization and pronunciation handling, specifically for numbers and symbols.

### Number Verbalization
The system includes rules to verbalize numbers into Chinese characters [acestep/language_segmentation/utils/num.py:16-18](). It handles:
*   **Fractions**: "1/2" becomes "二分之一" [acestep/language_segmentation/utils/num.py:54-54]().
*   **Percentages**: "50%" becomes "百分之五十" [acestep/language_segmentation/utils/num.py:73-73]().
*   **Negative Numbers**: "-10" becomes "负十" [acestep/language_segmentation/utils/num.py:93-93]().
*   **Ranges**: "10-20" becomes "十到二十" [acestep/language_segmentation/utils/num.py:238-238]().
*   **Math Symbols**: `+`, `-`, `×`, `÷`, `=` are converted to "加", "减", "乘", "除", "等于" [acestep/language_segmentation/utils/num.py:120-120]().

### SSML Support
The `LangSSML` class supports basic Speech Synthesis Markup Language tags for Chinese [acestep/language_segmentation/LangSegment.py:135-135]():
*   `<number>`: Chinese uppercase digits.
*   `<telephone>`: Digits to telephone number format.
*   `<currency>`: Amount-based pronunciation.
*   `<date>`: Formatted date pronunciation (e.g., 2024-08-24) [acestep/language_segmentation/LangSegment.py:130-134]().

**Sources**: [acestep/language_segmentation/utils/num.py:38-238](), [acestep/language_segmentation/LangSegment.py:130-143](), [acestep/models/lyrics_utils/zh_num2words.py:17-58]()

---

## Language-specific Tokenization

The `tokenize_lyrics` method in `ACEStepPipeline` orchestrates the conversion of raw lyrics into token sequences. It handles mixed-language inputs by processing each line independently.

### Tokenization Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing [pipeline_ace_step.py]"
        LYRICS["Lyrics Text"]
        LINES["Split into Lines"]
        STRIP["Strip Whitespace"]
    end
    
    subgraph "Language Logic"
        STRUCT{{"Structure Pattern<br/>[Verse], [Chorus]?"}}
        DETECT_LANG["get_lang(line)"]
        NORM_ZH["Normalize zh-* to zh"]
    end
    
    subgraph "Tokenization [lyric_tokenizer.py]"
        ENCODE["lyric_tokenizer.encode()"]
        TOKENS["Token ID Sequence"]
        SEP["Add Separator [2]"]
    end
    
    LYRICS --> LINES
    LINES --> STRIP
    STRIP --> STRUCT
    STRUCT -->|"Yes"| ENCODE_EN["encode(line, 'en')"]
    STRUCT -->|"No"| DETECT_LANG
    DETECT_LANG --> NORM_ZH
    NORM_ZH --> ENCODE
    ENCODE --> TOKENS
    ENCODE_EN --> TOKENS
    TOKENS --> SEP
```

### Normalization and Structure Rules
*   **Chinese Variants**: Any language code starting with `zh-` is normalized to `zh` [acestep/pipeline_ace_step.py:447-448]().
*   **Structure Markers**: Lines matching `[Verse]`, `[Chorus]`, etc., are forced to use the English (`en`) tokenizer to ensure consistent metadata handling [acestep/pipeline_ace_step.py:443-445]().
*   **Separators**: The system uses token ID `2` as a line separator and `261` as the sequence start token [acestep/pipeline_ace_step.py:439-450]().

**Sources**: [acestep/pipeline_ace_step.py:438-469](), [acestep/pipeline_ace_step.py:80-80]()

---

## Integration with Model Components

### Multilingual Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["Text Prompt (Multilingual)"]
        LYRIC_STR["Lyrics (Mixed Language)"]
    end

    subgraph "Code Entity Space"
        PIPELINE["ACEStepPipeline"]
        UMT5["UMT5 Text Encoder"]
        LYRIC_TOK["VoiceBpeTokenizer"]
        CONF_ENC["ConformerEncoder"]
    end

    PROMPT -->|encode_prompt| UMT5
    LYRIC_STR -->|tokenize_lyrics| LYRIC_TOK
    LYRIC_TOK -->|token_ids| CONF_ENC
    
    UMT5 -->|text_embeddings| TRANS["ACEStepTransformer2DModel"]
    CONF_ENC -->|lyric_embeddings| TRANS
```

### Text Prompt Multilingualism
While lyrics require explicit language detection for phonetic accuracy, text prompts are processed via the `UMT5` encoder [acestep/pipeline_ace_step.py:331-346](). UMT5 is inherently multilingual and maps various languages into a shared embedding space, which is then used for cross-attention within the `ACEStepTransformer2DModel` [acestep/pipeline_ace_step.py:221-236]().

**Sources**: [acestep/pipeline_ace_step.py:216-236](), [acestep/pipeline_ace_step.py:331-346](), [acestep/pipeline_ace_step.py:438-469]()

---

## Special Case Handling

### Mixed-Language Lyrics
The system handles bilingual or multilingual songs by performing detection and tokenization on a per-line basis. If a line is empty, it simply appends the separator token `[2]` [acestep/pipeline_ace_step.py:441-442]().

### Error Recovery
The tokenization process is wrapped in a `try-except` block. If a specific line fails to tokenize, the system logs the error with the offending line and language code, then continues with the rest of the lyrics to prevent a total pipeline failure [acestep/pipeline_ace_step.py:457-460]().

**Sources**: [acestep/pipeline_ace_step.py:441-460]()

---

# Page: FlowEdit Algorithm

# FlowEdit Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [colab_inference.ipynb](colab_inference.ipynb)

</details>



## Purpose and Scope

This document provides a technical explanation of the **FlowEdit algorithm**, a flow-matching based method for semantic audio editing in ACE-Step. FlowEdit enables modification of audio content by changing conditioning signals (text prompts, lyrics) while preserving the structural characteristics of the source audio.

For information about other generation tasks, see [Generation Tasks and Modes](). For details on the diffusion process used in standard generation, see [Diffusion Process and Schedulers]().

---

## Overview

FlowEdit is a specialized algorithm that enables **semantic editing** of music audio by interpolating velocity fields in latent space. Unlike standard generation which starts from random noise, FlowEdit begins with encoded source audio and gradually transitions it toward target conditions through a two-phase process:

1. **Editing Phase** (timesteps `n_min` to `n_max`): Compute velocity differences between source and target conditions, propagating latents along this differential flow [acestep/pipeline_ace_step.py:655-719]().
2. **Sampling Phase** (timesteps `n_max` to end): Complete the generation using standard diffusion sampling with target conditions only [acestep/pipeline_ace_step.py:720-765]().

The algorithm operates on the principle that the velocity field (noise prediction) under different conditions can be interpolated to achieve smooth semantic transitions while maintaining audio structure.

**Sources:** [acestep/pipeline_ace_step.py:565-767]()

---

## Algorithm Architecture

```mermaid
graph TB
    subgraph "Input Phase"
        SRC_AUDIO["Source Audio"]
        SRC_COND["Source Conditions<br/>(prompt, lyrics)"]
        TGT_COND["Target Conditions<br/>(new prompt, lyrics)"]
    end
    
    subgraph "Encoding Phase"
        ENCODE_AUDIO["MusicDCAE.encode()"]
        ENCODE_TEXT_SRC["get_text_embeddings(source)"]
        ENCODE_TEXT_TGT["get_text_embeddings(target)"]
        TOKENIZE_SRC["lyric_tokenizer.tokenize()"]
        TOKENIZE_TGT["lyric_tokenizer.tokenize()"]
    end
    
    subgraph "FlowEdit Diffusion Process"
        INIT["Initialize:<br/>x_src = encoded_latents<br/>zt_edit = x_src.clone()"]
        
        subgraph "Editing Phase (i in n_min to n_max)"
            LOOP_EDIT["For each timestep t"]
            FWD_NOISE["Add forward noise:<br/>zt_src = (1-t)*x_src + t*noise"]
            OFFSET["Compute offset:<br/>zt_tar = zt_edit + zt_src - x_src"]
            CALC_V["calc_v():<br/>Compute Vt_src, Vt_tar"]
            V_DELTA["Average velocity difference:<br/>V_delta_avg += (Vt_tar - Vt_src)/n_avg"]
            PROPAGATE["Propagate ODE/SDE:<br/>zt_edit += (t_im1 - t_i) * V_delta_avg"]
        end
        
        subgraph "Sampling Phase (i in n_max to end)"
            LOOP_SAMPLE["For each timestep t"]
            INIT_XT["If i == n_max:<br/>Initialize xt_tar from zt_edit"]
            CALC_V_TAR["calc_v():<br/>Compute Vt_tar only"]
            STEP["Standard scheduler step:<br/>xt_tar += (t_im1 - t_i) * Vt_tar"]
        end
    end
    
    subgraph "Decoding Phase"
        DECODE["MusicDCAE.decode()"]
        EDITED_AUDIO["Edited Audio"]
    end
    
    SRC_AUDIO --> ENCODE_AUDIO
    SRC_COND --> ENCODE_TEXT_SRC
    SRC_COND --> TOKENIZE_SRC
    TGT_COND --> ENCODE_TEXT_TGT
    TGT_COND --> TOKENIZE_TGT
    
    ENCODE_AUDIO --> INIT
    ENCODE_TEXT_SRC --> CALC_V
    ENCODE_TEXT_TGT --> CALC_V
    ENCODE_TEXT_TGT --> CALC_V_TAR
    TOKENIZE_SRC --> CALC_V
    TOKENIZE_TGT --> CALC_V
    TOKENIZE_TGT --> CALC_V_TAR
    
    INIT --> LOOP_EDIT
    LOOP_EDIT --> FWD_NOISE
    FWD_NOISE --> OFFSET
    OFFSET --> CALC_V
    CALC_V --> V_DELTA
    V_DELTA --> PROPAGATE
    PROPAGATE --> LOOP_EDIT
    
    PROPAGATE --> LOOP_SAMPLE
    LOOP_SAMPLE --> INIT_XT
    INIT_XT --> CALC_V_TAR
    CALC_V_TAR --> STEP
    STEP --> LOOP_SAMPLE
    
    STEP --> DECODE
    DECODE --> EDITED_AUDIO
    
    style CALC_V fill:#f9f9f9,stroke:#333,stroke-width:2px
    style V_DELTA fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PROPAGATE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: FlowEdit Algorithm Data Flow**

**Sources:** [acestep/pipeline_ace_step.py:565-767](), [acestep/music_dcae/music_dcae_pipeline.py:1-100]()

---

## Two-Phase Process

### Phase 1: Editing Phase (n_min to n_max)

The editing phase performs velocity interpolation to transition the audio from source to target characteristics. For each timestep `t` in the range `[n_min, n_max]`:

**Step 1: Add Forward Noise**
```
zt_src = (1 - t_i) * x_src + t_i * fwd_noise
```
Adds time-dependent Gaussian noise to the source latents, following the forward diffusion process [acestep/pipeline_ace_step.py:673-674]().

**Step 2: Compute Target Offset**
```
zt_tar = zt_edit + zt_src - x_src
```
Maintains the edit trajectory by offsetting the target latents by the same amount as the source [acestep/pipeline_ace_step.py:675-675]().

**Step 3: Calculate Velocity Difference**

The algorithm averages `n_avg` samples of velocity predictions [acestep/pipeline_ace_step.py:677-707]():
```
V_delta_avg = (1/n_avg) * Σ(Vt_tar - Vt_src)
```

Where:
- `Vt_src`: Velocity prediction under source conditions (prompt, lyrics)
- `Vt_tar`: Velocity prediction under target conditions (new prompt, lyrics)

**Step 4: Propagate Along Differential Flow**

For standard ODE-based propagation (Euler/Heun schedulers) [acestep/pipeline_ace_step.py:710-711]():
```
zt_edit = zt_edit + (t_im1 - t_i) * V_delta_avg
```

For stochastic propagation (PingPong scheduler) [acestep/pipeline_ace_step.py:712-719]():
```
zt_edit_denoised = zt_edit - t_i * V_delta_avg
prev_sample = (1 - t_im1) * zt_edit_denoised + t_im1 * noise
```

**Sources:** [acestep/pipeline_ace_step.py:660-719]()

### Phase 2: Sampling Phase (n_max to end)

After the editing phase completes, the algorithm transitions to standard diffusion sampling using only target conditions. This ensures the final output fully matches the target specifications [acestep/pipeline_ace_step.py:720-765]().

**Initialization:**
```python
if i == n_max:
    fwd_noise = randn_tensor(...)
    scheduler._init_step_index(t)
    sigma = scheduler.sigmas[scheduler.step_index]
    xt_src = sigma * fwd_noise + (1.0 - sigma) * x_src
    xt_tar = zt_edit + xt_src - x_src
```
[acestep/pipeline_ace_step.py:723-736]()

**Sampling Loop:**
For each remaining timestep, compute velocity under target conditions only [acestep/pipeline_ace_step.py:743-757]():
```python
_, Vt_tar = self.calc_v(
    zt_src=None,
    zt_tar=xt_tar,
    return_src_pred=False,
    ...
)
xt_tar = xt_tar + (t_im1 - t_i) * Vt_tar
```

**Sources:** [acestep/pipeline_ace_step.py:720-765]()

---

## Velocity Calculation

The `calc_v` method computes velocity predictions (noise predictions) for both source and target conditions. This is the core computational component of FlowEdit [acestep/pipeline_ace_step.py:471-563]().

```mermaid
graph TB
    subgraph "calc_v Method Inputs"
        ZT_SRC["zt_src: Source latents"]
        ZT_TAR["zt_tar: Target latents"]
        T["t: Timestep"]
        SRC_COND["Source conditioning:<br/>- encoder_text_hidden_states<br/>- speaker_embds<br/>- lyric_token_ids"]
        TGT_COND["Target conditioning:<br/>- target_encoder_text_hidden_states<br/>- target_speaker_embeds<br/>- target_lyric_token_ids"]
    end
    
    subgraph "Source Velocity Computation"
        SRC_INPUT["Prepare input:<br/>src_latent_model_input"]
        SRC_CFG{"do_classifier_free_guidance?"}
        SRC_DUP["Duplicate: cat([zt_src, zt_src])"]
        SRC_TRANS["ACEStepTransformer2DModel.forward()"]
        SRC_GUIDE["Apply guidance:<br/>apg_forward() or cfg_forward()"]
        VT_SRC["Output: noise_pred_src"]
    end
    
    subgraph "Target Velocity Computation"
        TAR_INPUT["Prepare input:<br/>tar_latent_model_input"]
        TAR_CFG{"do_classifier_free_guidance?"}
        TAR_DUP["Duplicate: cat([zt_tar, zt_tar])"]
        TAR_TRANS["ACEStepTransformer2DModel.forward()"]
        TAR_GUIDE["Apply guidance:<br/>apg_forward() or cfg_forward()"]
        VT_TAR["Output: noise_pred_tar"]
    end
    
    ZT_SRC --> SRC_INPUT
    SRC_INPUT --> SRC_CFG
    SRC_CFG -->|"Yes"| SRC_DUP
    SRC_CFG -->|"No"| SRC_TRANS
    SRC_DUP --> SRC_TRANS
    SRC_COND --> SRC_TRANS
    T --> SRC_TRANS
    SRC_TRANS --> SRC_GUIDE
    SRC_GUIDE --> VT_SRC
    
    ZT_TAR --> TAR_INPUT
    TAR_INPUT --> TAR_CFG
    TAR_CFG -->|"Yes"| TAR_DUP
    TAR_CFG -->|"No"| TAR_TRANS
    TAR_DUP --> TAR_TRANS
    TGT_COND --> TAR_TRANS
    T --> TAR_TRANS
    TAR_TRANS --> TAR_GUIDE
    TAR_GUIDE --> VT_TAR
    
    style SRC_TRANS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TAR_TRANS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Velocity Calculation Process**

### Method Signature

```python
@cpu_offload("ace_step_transformer")
def calc_v(
    self,
    zt_src,              # Source latents at timestep t
    zt_tar,              # Target latents at timestep t
    t,                   # Current timestep
    encoder_text_hidden_states,        # Source text embeddings
    text_attention_mask,
    target_encoder_text_hidden_states, # Target text embeddings
    target_text_attention_mask,
    speaker_embds,                     # Source speaker embeddings
    target_speaker_embeds,             # Target speaker embeddings
    lyric_token_ids,                   # Source lyric tokens
    lyric_mask,
    target_lyric_token_ids,            # Target lyric tokens
    target_lyric_mask,
    do_classifier_free_guidance=False,
    guidance_scale=1.0,
    target_guidance_scale=1.0,
    cfg_type="apg",
    attention_mask=None,
    momentum_buffer=None,
    momentum_buffer_tar=None,
    return_src_pred=True,
):
```
[acestep/pipeline_ace_step.py:471-496]()

### Implementation Details

**Classifier-Free Guidance:**
When `do_classifier_free_guidance=True`, the method duplicates inputs and processes both conditional and unconditional predictions [acestep/pipeline_ace_step.py:504-505]():

```python
src_latent_model_input = torch.cat([zt_src, zt_src]) if do_classifier_free_guidance else zt_src
```

**Source Velocity:**
```python
noise_pred_src = self.ace_step_transformer(
    hidden_states=src_latent_model_input,
    attention_mask=attention_mask,
    encoder_text_hidden_states=encoder_text_hidden_states,
    text_attention_mask=text_attention_mask,
    speaker_embeds=speaker_embds,
    lyric_token_idx=lyric_token_ids,
    lyric_mask=lyric_mask,
    timestep=timestep,
).sample
```
[acestep/pipeline_ace_step.py:507-516]()

**Guidance Application:**
The method supports two guidance types:
- **APG (Adaptive Proportional Guidance):** `apg_forward()` with momentum buffering [acestep/pipeline_ace_step.py:521-528]()
- **CFG (Classifier-Free Guidance):** `cfg_forward()` with fixed scaling [acestep/pipeline_ace_step.py:529-532]()

**Sources:** [acestep/pipeline_ace_step.py:471-563]()

---

## Integration with Pipeline

The FlowEdit algorithm is invoked through the `flowedit_diffusion_process` method within `ACEStepPipeline`. It integrates with the broader pipeline architecture as follows:

### Task Routing

```mermaid
graph LR
    CALL["ACEStepPipeline.__call__()"]
    TASK{"task parameter"}
    
    TEXT2MUSIC["text2music_diffusion_process()"]
    FLOWEDIT["flowedit_diffusion_process()"]
    
    CALL --> TASK
    TASK -->|"text2music<br/>retake<br/>repaint<br/>extend<br/>audio2audio"| TEXT2MUSIC
    TASK -->|"edit"| FLOWEDIT
    
    TEXT2MUSIC --> DECODE["latents2audio()"]
    FLOWEDIT --> DECODE
    
    style FLOWEDIT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: FlowEdit Integration in Pipeline**

### Invocation Flow

When the `task="edit"` parameter is provided in `__call__` [acestep/pipeline_ace_step.py:1560-1560](), the pipeline:

1. **Encodes source audio** to latents using `infer_latents()` [acestep/pipeline_ace_step.py:1561-1561]()
2. **Prepares source conditions** (text embeddings, lyric tokens) [acestep/pipeline_ace_step.py:1562-1581]()
3. **Prepares target conditions** (modified text, lyrics) [acestep/pipeline_ace_step.py:1582-1594]()
4. **Invokes FlowEdit** with both condition sets [acestep/pipeline_ace_step.py:1595-1601]()
5. **Decodes result** using `latents2audio()` [acestep/pipeline_ace_step.py:1615-1615]()

**Sources:** [acestep/pipeline_ace_step.py:1560-1615]()

---

## Parameters

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_min` | float | 0.0 | Start fraction of diffusion steps for editing phase (0.0 = step 0) |
| `n_max` | float | 1.0 | End fraction of diffusion steps for editing phase (1.0 = final step) |
| `n_avg` | int | 1 | Number of velocity samples to average per timestep |
| `guidance_scale` | float | 15.0 | Source condition guidance strength |
| `target_guidance_scale` | float | 15.0 | Target condition guidance strength |
| `scheduler_type` | str | "euler" | Scheduler type: "euler", "heun", or "pingpong" |

### Parameter Behavior

**n_min and n_max:**
These parameters control the temporal extent of the editing phase:
- Setting `n_min=0.0, n_max=1.0`: Full editing (no standard sampling)
- Setting `n_min=0.0, n_max=0.7`: Edit first 70% of steps, sample last 30% [acestep/pipeline_ace_step.py:720-723]()
- Setting `n_min=0.3, n_max=0.7`: Skip first 30%, edit 30%-70%, sample last 30%

**n_avg:**
Averaging multiple velocity samples reduces variance but increases computation time linearly [acestep/pipeline_ace_step.py:677-707](). Typical values:
- `n_avg=1`: Fastest, but may have higher variance
- `n_avg=3`: Good balance of quality and speed
- `n_avg=5+`: Highest quality, significant computational cost

**scheduler_type:**
- `"euler"`: Deterministic ODE integration, fast and stable [acestep/pipeline_ace_step.py:710-711]()
- `"heun"`: Second-order ODE method, higher accuracy
- `"pingpong"`: Stochastic diffusion with noise injection, more exploration [acestep/pipeline_ace_step.py:712-719]()

**Sources:** [acestep/pipeline_ace_step.py:582-586](), [acestep/pipeline_ace_step.py:655-714]()

---

## Implementation Details

### Memory Management

FlowEdit requires storing multiple sets of conditioning embeddings simultaneously (source + target). The implementation uses CPU offloading when enabled [acestep/pipeline_ace_step.py:50-50]():

```python
@cpu_offload("ace_step_transformer")
def calc_v(self, ...):
    # Transformer automatically moved to GPU when called
    # Moved back to CPU after computation if cpu_offload=True
```
[acestep/pipeline_ace_step.py:471-471]()

### Guidance Preparation

When classifier-free guidance is enabled, all conditioning tensors are duplicated and concatenated with zero-padded unconditional versions [acestep/pipeline_ace_step.py:608-648]():

```python
if do_classifier_free_guidance:
    encoder_text_hidden_states = torch.cat([
        encoder_text_hidden_states,
        torch.zeros_like(encoder_text_hidden_states),
    ], 0)
    
    target_encoder_text_hidden_states = torch.cat([
        target_encoder_text_hidden_states,
        torch.zeros_like(target_encoder_text_hidden_states),
    ], 0)
```

### Scheduler Compatibility

The algorithm supports different propagation methods based on scheduler type:

**ODE Propagation (Euler/Heun):**
```python
if scheduler_type != "pingpong":
    zt_edit = zt_edit + (t_im1 - t_i) * V_delta_avg
```
[acestep/pipeline_ace_step.py:710-711]()

**SDE Propagation (PingPong):**
```python
else:
    zt_edit_denoised = zt_edit - t_i * V_delta_avg
    noise = torch.empty_like(zt_edit).normal_(generator=random_generators[0])
    prev_sample = (1 - t_im1) * zt_edit_denoised + t_im1 * noise
```
[acestep/pipeline_ace_step.py:712-719]()

The PingPong scheduler adds stochasticity by injecting noise at each step, which can help with exploration but may reduce determinism [acestep/schedulers/scheduling_flow_match_pingpong.py:1-50]().

**Sources:** [acestep/pipeline_ace_step.py:710-719](), [acestep/schedulers/scheduling_flow_match_pingpong.py]()

---

## Mathematical Foundation

### Flow Matching Formulation

FlowEdit operates on the flow matching objective. Given:
- `x₀`: Source audio latents
- `x₁`: Target audio latents (unknown, to be generated)
- `t ∈ [0, 1]`: Time parameter

The flow is defined as:
```
φₜ(x₀) = (1 - t)x₀ + t·x₁
```

The velocity field `v_θ(x_t, t, c)` predicts the direction toward `x₁`:
```
v_θ(x_t, t, c) ≈ x₁ - x₀
```

### Velocity Interpolation

FlowEdit exploits the property that velocity fields under different conditions can be interpolated [acestep/pipeline_ace_step.py:673-707]():

```
v_edit = v_θ(x_t, t, c_target) - v_θ(x_t, t, c_source)
```

By following this differential velocity field, the latents transition from source to target characteristics:

```
dx/dt = v_edit = Δv
x_{t+Δt} = x_t + Δt · Δv
```

**Sources:** [acestep/pipeline_ace_step.py:673-707]()

---

## Performance Considerations

### Computational Cost

FlowEdit is more computationally expensive than standard generation because:

1. **Double forward passes**: Each editing step requires computing both `Vt_src` and `Vt_tar` [acestep/pipeline_ace_step.py:683-704]().
2. **Multiple samples**: `n_avg > 1` multiplies cost linearly [acestep/pipeline_ace_step.py:677-677]().
3. **Guidance overhead**: Classifier-free guidance doubles batch size [acestep/pipeline_ace_step.py:504-505]().

**Approximate cost per timestep:**
```
Cost = 2 × n_avg × (CFG_multiplier) × transformer_forward_cost
```

### Memory Requirements

Memory usage scales with:
- Number of conditioning sets (2× for FlowEdit vs standard generation)
- Sequence length (audio duration)
- Batch size
- Guidance enablement (doubles activations)

Typical VRAM usage for 60-second audio:
- Without guidance: ~12GB
- With guidance: ~20GB
- With CPU offload: ~8GB GPU + system RAM [acestep/pipeline_ace_step.py:138-140]()

**Sources:** [acestep/pipeline_ace_step.py:138-140](), [acestep/pipeline_ace_step.py:471-563]()

---

## Related Components

| Component | Purpose | Wiki Page |
|-----------|---------|-----------|
| `text2music_diffusion_process` | Standard music generation | [Generation Tasks and Modes]() |
| `calc_v` | Velocity field computation | This page |
| `ACEStepTransformer2DModel` | Noise prediction network | [ACEStepTransformer2DModel]() |
| `FlowMatchEulerDiscreteScheduler` | ODE integration | [Diffusion Process and Schedulers]() |
| `apg_forward` | Adaptive proportional guidance | [Guidance Mechanisms]() |

**Sources:** [acestep/pipeline_ace_step.py:565-1346]()

---

# Page: SSL Training Objectives

# SSL Training Objectives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/models/ace_step_transformer.py](acestep/models/ace_step_transformer.py)
- [acestep/models/lyrics_utils/lyric_encoder.py](acestep/models/lyrics_utils/lyric_encoder.py)
- [trainer.py](trainer.py)

</details>



## Purpose and Scope

This document details the Self-Supervised Learning (SSL) objectives used during ACE-Step training to enhance model quality through auxiliary supervision signals. SSL objectives provide additional training signals from pre-trained music and speech representation models (MERT and mHuBERT) that complement the primary denoising objective.

For the overall training system architecture, see [Training System](#5). For LoRA fine-tuning configuration, see [LoRA Fine-tuning Process](#5.2). For the transformer architecture that includes SSL projection heads, see [ACEStepTransformer2DModel](#3.1).

---

## Overview

ACE-Step's training pipeline incorporates SSL objectives to guide the model toward learning richer audio representations. These objectives are implemented as projection losses that align the transformer's internal representations with features extracted from pre-trained SSL models:

| SSL Model | Purpose | Sample Rate | Domain | Hidden Size |
|-----------|---------|-------------|--------|-------------|
| **MERT-v1-330M** | Music understanding | 24kHz | Music-specific features | 1024 |
| **mHuBERT-147** | Multilingual speech | 16kHz | Multilingual phonetics | 1024 |

The SSL objectives are weighted by a coefficient (`ssl_coeff`) and added to the primary flow-matching denoising loss during training.

**Sources:** [trainer.py:49-143]()

---

## SSL Architecture Overview

```mermaid
graph TB
    subgraph "Training Forward Pass"
        AUDIO["Audio Input<br/>N x 2 x T (48kHz)"]
        
        subgraph "SSL Feature Extraction (Frozen)"
            MERT_PROCESS["MERT Processing<br/>→ 24kHz mono<br/>→ 5s chunks<br/>→ normalize"]
            MHUBERT_PROCESS["mHuBERT Processing<br/>→ 16kHz mono<br/>→ 30s chunks<br/>→ normalize"]
            
            MERT_MODEL["AutoModel.from_pretrained<br/>m-a-p/MERT-v1-330M<br/>.eval() + requires_grad_(False)"]
            MHUBERT_MODEL["AutoModel.from_pretrained<br/>utter-project/mHuBERT-147<br/>.eval() + requires_grad_(False)"]
            
            MERT_FEATURES["MERT Features<br/>List[Tensor(seq_len, 1024)]"]
            MHUBERT_FEATURES["mHuBERT Features<br/>List[Tensor(seq_len, 1024)]"]
        end
        
        subgraph "Transformer Forward (Trainable)"
            TRANSFORMER["ACEStepTransformer2DModel<br/>28 layers with LoRA"]
            PROJ_HEADS["SSL Projection Heads<br/>ssl_mert_head<br/>ssl_mhubert_head"]
            DENOISING["Denoising Output<br/>model_pred"]
            PROJ_LOSSES["Projection Losses<br/>List[(name, loss_value)]"]
        end
        
        LOSS_COMPUTE["Loss Computation<br/>denoising_loss +<br/>ssl_coeff * avg(proj_losses)"]
    end
    
    AUDIO --> MERT_PROCESS
    AUDIO --> MHUBERT_PROCESS
    
    MERT_PROCESS --> MERT_MODEL
    MHUBERT_PROCESS --> MHUBERT_MODEL
    
    MERT_MODEL --> MERT_FEATURES
    MHUBERT_MODEL --> MHUBERT_FEATURES
    
    AUDIO --> |"encode via DCAE"| TRANSFORMER
    MERT_FEATURES --> TRANSFORMER
    MHUBERT_FEATURES --> TRANSFORMER
    
    TRANSFORMER --> PROJ_HEADS
    TRANSFORMER --> DENOISING
    
    PROJ_HEADS --> PROJ_LOSSES
    DENOISING --> LOSS_COMPUTE
    PROJ_LOSSES --> LOSS_COMPUTE
```

**Diagram: SSL Training Architecture**

The SSL models are frozen during training and used only for feature extraction. The transformer learns to predict these SSL features through dedicated projection heads while simultaneously performing denoising.

**Sources:** [trainer.py:95-143](), [trainer.py:488-600]()

---

## MERT Integration

MERT (Music Understanding Model with Large-Scale Self-supervised Training) provides music-specific representations that capture harmonic, rhythmic, and timbral characteristics.

### Model Loading and Configuration

```mermaid
graph LR
    LOAD["AutoModel.from_pretrained<br/>m-a-p/MERT-v1-330M"]
    CONFIG_FIX["Config Patch<br/>conv_pos_batch_norm = False"]
    FROZEN["model.eval()<br/>requires_grad_(False)"]
    RESAMPLER["Resample<br/>48kHz → 24kHz"]
    PROCESSOR["Wav2Vec2FeatureExtractor"]
    
    LOAD --> CONFIG_FIX
    CONFIG_FIX --> FROZEN
    LOAD --> RESAMPLER
    LOAD --> PROCESSOR
```

**Diagram: MERT Model Initialization**

The MERT model requires a configuration patch to disable batch normalization in convolutional position encodings, which can cause issues during inference. This is handled at [trainer.py:103-124]().

### MERT Feature Extraction Process

The `infer_mert_ssl()` method implements chunked processing to handle variable-length audio:

| Step | Operation | Details |
|------|-----------|---------|
| **1. Resample** | 48kHz stereo → 24kHz mono | `resampler_mert(target_wavs.mean(dim=1))` |
| **2. Normalize** | Zero-mean unit-variance | Per-audio normalization using actual lengths |
| **3. Chunk** | Split into 5-second chunks | `chunk_size = 24000 * 5` samples |
| **4. Pad** | Zero-pad final chunk | If chunk < 5s |
| **5. Inference** | Batch process chunks | `mert_model(all_chunks).last_hidden_state` |
| **6. Trim** | Remove padding features | Using stride of 320 samples |
| **7. Concatenate** | Merge chunks per audio | Return list of variable-length tensors |

The feature extraction handles batches efficiently by processing all chunks together, then reorganizing by original audio index.

**Sources:** [trainer.py:145-221]()

```mermaid
graph TB
    INPUT["Audio Batch<br/>N x 2 x T (48kHz)"]
    MONO["Convert to Mono<br/>mean(dim=1)"]
    RESAMPLE["Resample to 24kHz<br/>actual_lengths_24k = wav_lengths // 2"]
    NORMALIZE["Normalize Each Audio<br/>(x - mean) / sqrt(var)"]
    
    subgraph "Chunking Process"
        CHUNK["Split into 5s chunks<br/>chunk_size = 24000 * 5"]
        PAD["Pad last chunk if needed<br/>F.pad(chunk, (0, chunk_size - len(chunk)))"]
        STACK["Stack all chunks<br/>(total_chunks, chunk_size)"]
    end
    
    INFERENCE["MERT Forward<br/>mert_model(all_chunks)<br/>.last_hidden_state"]
    
    subgraph "Post-processing"
        TRIM["Trim padding features<br/>chunk_num_features = (length + 319) // 320"]
        REORG["Reorganize by audio<br/>concatenate chunks per audio"]
        OUTPUT["List[Tensor(seq_len, 1024)]<br/>variable length per audio"]
    end
    
    INPUT --> MONO
    MONO --> RESAMPLE
    RESAMPLE --> NORMALIZE
    NORMALIZE --> CHUNK
    CHUNK --> PAD
    PAD --> STACK
    STACK --> INFERENCE
    INFERENCE --> TRIM
    TRIM --> REORG
    REORG --> OUTPUT
```

**Diagram: MERT Feature Extraction Pipeline**

**Sources:** [trainer.py:145-221]()

---

## mHuBERT Integration

mHuBERT (Multilingual HuBERT) provides multilingual speech representations that are particularly valuable for vocal and lyric processing.

### Model Configuration

```python
# Model loading at initialization
self.hubert_model = AutoModel.from_pretrained("utter-project/mHuBERT-147").eval()
self.hubert_model.requires_grad_(False)
self.resampler_mhubert = torchaudio.transforms.Resample(orig_freq=48000, new_freq=16000)
self.processor_mhubert = Wav2Vec2FeatureExtractor.from_pretrained("utter-project/mHuBERT-147")
```

**Sources:** [trainer.py:133-141]()

### mHuBERT Feature Extraction Process

The `infer_mhubert_ssl()` method follows a similar chunking strategy but uses longer chunks to accommodate the lower 16kHz sample rate:

| Parameter | Value | Reason |
|-----------|-------|--------|
| **Target Sample Rate** | 16kHz | mHuBERT's native rate |
| **Chunk Duration** | 30 seconds | `chunk_size = 16000 * 30` |
| **Model Stride** | 320 samples | For feature count calculation |
| **Output Dimension** | 1024 | Hidden size |

**Key Differences from MERT:**
- Longer chunk duration (30s vs 5s) due to lower sample rate
- 16kHz sampling vs 24kHz
- Optimized for speech/vocal content rather than general music

**Sources:** [trainer.py:223-297]()

```mermaid
graph TB
    INPUT["Audio Batch<br/>N x 2 x T (48kHz)"]
    
    subgraph "Preprocessing"
        MONO["Convert to Mono<br/>mean(dim=1)"]
        RESAMPLE["Resample to 16kHz<br/>actual_lengths_16k = wav_lengths // 3"]
        NORMALIZE["Normalize<br/>(x - mean) / sqrt(var + 1e-7)"]
    end
    
    subgraph "Chunking - 30s segments"
        SPLIT["Split into 30s chunks<br/>chunk_size = 16000 * 30"]
        PAD["Pad if needed<br/>F.pad(chunk, (0, chunk_size - len))"]
        BATCH["Batch all chunks<br/>(total_chunks, chunk_size)"]
    end
    
    INFER["mHuBERT Forward<br/>hubert_model(all_chunks)<br/>.last_hidden_state"]
    
    subgraph "Reorganization"
        TRIM["Trim features<br/>num_features = (length + 319) // 320"]
        CONCAT["Concatenate per audio<br/>torch.cat(audio_chunks, dim=0)"]
        OUT["List[Tensor(seq_len, 1024)]"]
    end
    
    INPUT --> MONO
    MONO --> RESAMPLE
    RESAMPLE --> NORMALIZE
    NORMALIZE --> SPLIT
    SPLIT --> PAD
    PAD --> BATCH
    BATCH --> INFER
    INFER --> TRIM
    TRIM --> CONCAT
    CONCAT --> OUT
```

**Diagram: mHuBERT Feature Extraction Pipeline**

**Sources:** [trainer.py:223-297]()

---

## Feature Extraction in Training Loop

During the training step, SSL features are extracted conditionally:

```python
# In preprocess() method
mert_ssl_hidden_states = None
mhubert_ssl_hidden_states = None
if train:
    with torch.amp.autocast(device_type="cuda", dtype=dtype):
        mert_ssl_hidden_states = self.infer_mert_ssl(target_wavs, wav_lengths)
        mhubert_ssl_hidden_states = self.infer_mhubert_ssl(target_wavs, wav_lengths)
```

**Key Points:**
- SSL features are only computed during training (`train=True`)
- Extraction happens under automatic mixed precision (AMP)
- Both models process the same target audio
- Features are stored as lists of variable-length tensors

The extracted features are then passed to the transformer as auxiliary inputs:

```python
# Organize SSL features
all_ssl_hiden_states = []
if mert_ssl_hidden_states is not None:
    all_ssl_hiden_states.append(mert_ssl_hidden_states)
if mhubert_ssl_hidden_states is not None:
    all_ssl_hiden_states.append(mhubert_ssl_hidden_states)

# Forward pass with SSL
transformer_output = self.transformers(
    hidden_states=x,
    # ... other args ...
    ssl_hidden_states=all_ssl_hiden_states,
)
```

**Sources:** [trainer.py:316-405](), [trainer.py:520-543]()

---

## Projection Heads and Loss Computation

### Transformer SSL Outputs

The transformer model includes dedicated projection heads that map from the latent space to SSL feature spaces. During forward pass:

```python
transformer_output = self.transformers(
    hidden_states=x,
    attention_mask=attention_mask,
    encoder_text_hidden_states=encoder_text_hidden_states,
    text_attention_mask=text_attention_mask,
    speaker_embeds=speaker_embds,
    lyric_token_idx=lyric_token_ids,
    lyric_mask=lyric_mask,
    timestep=timesteps,
    ssl_hidden_states=all_ssl_hiden_states,
)

model_pred = transformer_output.sample        # Main denoising output
proj_losses = transformer_output.proj_losses  # List[(name, loss_value)]
```

The `proj_losses` is a list of tuples containing:
- Projection head name (e.g., "ssl_mert", "ssl_mhubert")
- MSE loss value between projected features and target SSL features

**Sources:** [trainer.py:530-542](), [acestep/models/ace_step_transformer.py:200-250]()

### Loss Computation and Weighting

The total training loss combines denoising and SSL objectives:

```mermaid
graph TB
    subgraph "Loss Components"
        DENOISE["Denoising Loss<br/>MSE(model_pred, target)<br/>with attention masking"]
        
        subgraph "SSL Projection Losses"
            MERT_LOSS["ssl_mert_loss<br/>MSE(proj_mert, mert_features)"]
            MHUBERT_LOSS["ssl_mhubert_loss<br/>MSE(proj_mhubert, mhubert_features)"]
            AVG["Average SSL Losses<br/>total_proj_loss / len(proj_losses)"]
        end
        
        WEIGHT["Weight by ssl_coeff<br/>(default: 1.0)"]
        TOTAL["Total Loss<br/>denoising_loss + ssl_coeff * avg_proj_loss"]
    end
    
    DENOISE --> TOTAL
    MERT_LOSS --> AVG
    MHUBERT_LOSS --> AVG
    AVG --> WEIGHT
    WEIGHT --> TOTAL
```

**Diagram: Loss Computation Flow**

Implementation details:

```python
# Compute main denoising loss
loss = F.mse_loss(selected_model_pred, selected_target, reduction="none")
loss = loss.mean(1)
loss = loss * mask.reshape(bsz, -1).mean(1)
loss = loss.mean()

# Aggregate projection losses
total_proj_loss = 0.0
for k, v in proj_losses:
    self.log(f"{prefix}/{k}_loss", v, on_step=True, on_epoch=False, prog_bar=True)
    total_proj_loss += v

if len(proj_losses) > 0:
    total_proj_loss = total_proj_loss / len(proj_losses)

# Combine losses
loss = loss + total_proj_loss * self.ssl_coeff
```

**Loss Weighting Configuration:**
- `ssl_coeff`: Hyperparameter controlling SSL loss weight (default: 1.0)
- Set via `Pipeline` constructor parameter [trainer.py:49]()
- Equal weighting means SSL losses have comparable magnitude to denoising loss

**Sources:** [trainer.py:560-586]()

### Logged Metrics

During training, the following metrics are logged to TensorBoard:

| Metric | Description | Display |
|--------|-------------|---------|
| `train/denoising_loss` | Main flow-matching MSE loss | Progress bar + TensorBoard |
| `train/ssl_mert_loss` | MERT projection loss | Progress bar + TensorBoard |
| `train/ssl_mhubert_loss` | mHuBERT projection loss | Progress bar + TensorBoard |
| `train/loss` | Combined total loss | Progress bar + TensorBoard |
| `train/learning_rate` | Current learning rate | Progress bar + TensorBoard |

**Sources:** [trainer.py:567-596]()

---

## Training Loop Integration

### Complete Training Step Flow

```mermaid
graph TB
    BATCH["Training Batch<br/>audio + prompts + lyrics"]
    
    subgraph "Preprocessing"
        ENCODE["DCAE Encode<br/>audio → latents"]
        TEXT["Text Encoding<br/>UMT5 embeddings"]
        SSL["SSL Feature Extraction<br/>MERT + mHuBERT"]
        CFG["Conditional Dropout<br/>15% text, 50% speaker, 15% lyrics"]
    end
    
    subgraph "Diffusion Forward"
        NOISE["Add Flow-Matching Noise<br/>noisy_latents = σ*noise + (1-σ)*latents"]
        TIMESTEP["Sample Timestep<br/>logit_normal distribution"]
        TRANS["Transformer Forward<br/>predict x0 + compute proj_losses"]
        PRECOND["Preconditioning<br/>model_pred = pred * (-σ) + noisy_latents"]
    end
    
    subgraph "Loss and Optimization"
        DENOISE_LOSS["Compute Denoising Loss<br/>MSE with masking"]
        SSL_LOSS["Compute SSL Loss<br/>average projection losses"]
        COMBINE["Combine Losses<br/>loss + ssl_coeff * ssl_loss"]
        BACKWARD["Backward Pass<br/>gradient accumulation"]
        STEP_OPT["Optimizer Step<br/>AdamW with warmup+decay"]
    end
    
    BATCH --> ENCODE
    BATCH --> TEXT
    BATCH --> SSL
    ENCODE --> CFG
    TEXT --> CFG
    SSL --> CFG
    
    CFG --> NOISE
    CFG --> TIMESTEP
    NOISE --> TRANS
    TIMESTEP --> TRANS
    SSL --> TRANS
    
    TRANS --> PRECOND
    PRECOND --> DENOISE_LOSS
    TRANS --> SSL_LOSS
    DENOISE_LOSS --> COMBINE
    SSL_LOSS --> COMBINE
    
    COMBINE --> BACKWARD
    BACKWARD --> STEP_OPT
```

**Diagram: Complete Training Step with SSL Integration**

**Sources:** [trainer.py:488-603]()

### Conditional Dropout During Training

To enable classifier-free guidance at inference time, the training applies conditional dropout:

| Condition Type | Dropout Rate | Effect |
|----------------|--------------|--------|
| **Text prompts** | 15% | Zeroed encoder_text_hidden_states |
| **Speaker embeddings** | 50% | Zeroed speaker_embds |
| **Lyrics** | 15% | Zeroed lyric_token_ids and masks |

This teaches the model to generate music unconditionally when conditioning signals are absent, which is essential for guidance techniques during inference.

**Sources:** [trainer.py:351-392]()

---

## Hyperparameter Configuration

### SSL-Specific Parameters

```python
class Pipeline(LightningModule):
    def __init__(
        self,
        # ... other params ...
        ssl_coeff: float = 1.0,        # Weight for SSL losses
        shift: float = 3.0,             # Flow-matching shift parameter
        logit_mean: float = 0.0,        # Timestep sampling mean
        logit_std: float = 1.0,         # Timestep sampling std
        timestep_densities_type: str = "logit_normal",  # Sampling strategy
    ):
```

**Parameter Details:**

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `ssl_coeff` | 1.0 | [0.0, 5.0] | Balances SSL vs denoising loss |
| `shift` | 3.0 | [1.0, 10.0] | Flow-matching noise schedule bias |
| `logit_mean` | 0.0 | [-2.0, 2.0] | Center of timestep distribution |
| `logit_std` | 1.0 | [0.5, 2.0] | Spread of timestep distribution |

**Recommendations:**
- Keep `ssl_coeff=1.0` for balanced supervision
- Increase to 2.0-3.0 if SSL features are particularly important (e.g., vocal quality)
- Decrease to 0.5 if SSL losses dominate denoising loss in logs

**Sources:** [trainer.py:36-56]()

### Optimizer Configuration

```python
optimizer = torch.optim.AdamW(
    params=[{"params": trainable_params}],
    lr=1e-4,                    # Learning rate
    weight_decay=1e-2,          # L2 regularization
    betas=(0.8, 0.9),          # Adam momentum parameters
)
```

The optimizer only updates LoRA adapter parameters, keeping base model weights frozen. This parameter-efficient approach enables training with SSL objectives while maintaining the foundation model's learned representations.

**Sources:** [trainer.py:413-424]()

---

## Memory and Performance Considerations

### Computational Requirements

| Operation | Memory Impact | Mitigation Strategy |
|-----------|---------------|---------------------|
| **MERT inference** | ~2GB GPU memory | Chunked processing (5s chunks) |
| **mHuBERT inference** | ~1.5GB GPU memory | Chunked processing (30s chunks) |
| **SSL feature storage** | Variable (list of tensors) | Computed on-the-fly each step |
| **Gradient checkpointing** | Saves ~40% memory | Enabled on transformer [trainer.py:71]() |

### Processing Efficiency

```mermaid
graph LR
    subgraph "Parallel Processing"
        AUDIO["Input Audio<br/>Batch Size N"]
        
        DCAE["DCAE Encode<br/>GPU 0"]
        MERT["MERT Extract<br/>GPU 0 (frozen)"]
        MHUBERT["mHuBERT Extract<br/>GPU 0 (frozen)"]
        TEXT["Text Encode<br/>GPU 0 (frozen)"]
    end
    
    subgraph "Sequential Processing"
        TRANS["Transformer Forward<br/>GPU 0 (trainable)"]
        LOSS["Loss Computation<br/>GPU 0"]
        BACK["Backward Pass<br/>GPU 0"]
    end
    
    AUDIO --> DCAE
    AUDIO --> MERT
    AUDIO --> MHUBERT
    AUDIO --> TEXT
    
    DCAE --> TRANS
    MERT --> TRANS
    MHUBERT --> TRANS
    TEXT --> TRANS
    
    TRANS --> LOSS
    LOSS --> BACK
```

**Diagram: Training Computation Flow**

**Optimization Techniques:**
1. **Frozen Models**: SSL models are frozen (.eval() + requires_grad_(False))
2. **Mixed Precision**: AMP used for SSL extraction [trainer.py:328]()
3. **Chunked Inference**: Long audio split into manageable chunks
4. **Gradient Checkpointing**: Enabled for transformer [trainer.py:71]()

**Sources:** [trainer.py:95-143](), [trainer.py:328-332]()

---

## Debugging and Monitoring

### Logging SSL Losses

Individual SSL losses are logged separately for monitoring:

```python
for k, v in proj_losses:
    self.log(f"{prefix}/{k}_loss", v, on_step=True, on_epoch=False, prog_bar=True)
```

**Typical Loss Ranges:**
- Denoising loss: 0.01 - 0.1 (early training) → 0.001 - 0.01 (converged)
- SSL losses: 0.1 - 1.0 (early training) → 0.01 - 0.1 (converged)

**Warning Signs:**
- SSL loss >> denoising loss: Increase `ssl_coeff` or check feature extraction
- SSL loss not decreasing: Projection heads may need adjustment
- NaN losses: Check input audio normalization

**Sources:** [trainer.py:575-583]()

### Evaluation During Training

The `plot_step()` method generates sample audio every `every_plot_step` steps:

```python
def plot_step(self, batch, batch_idx):
    if (global_step % self.hparams.every_plot_step != 0 or ...):
        return
    results = self.predict_step(batch)
    # Save target_wav, pred_wav, prompts, lyrics to disk
```

This allows qualitative assessment of whether SSL objectives are improving generation quality.

**Output Files:**
- `eval_results/step_{N}/target_wav_{key}_{i}.wav` - Ground truth
- `eval_results/step_{N}/pred_wav_{key}_{i}.wav` - Generated audio
- `eval_results/step_{N}/key_prompt_lyric_{key}_{i}.txt` - Metadata

**Sources:** [trainer.py:777-817]()

---

## Summary

SSL training objectives in ACE-Step provide complementary supervision signals that enhance the model's learned representations:

**MERT Integration:**
- Music-specific features at 24kHz
- 5-second chunks with stride 320
- Captures harmonic and rhythmic patterns

**mHuBERT Integration:**
- Multilingual speech features at 16kHz
- 30-second chunks with stride 320
- Captures vocal and phonetic patterns

**Training Integration:**
- Projection heads in transformer map latents to SSL spaces
- Losses weighted by `ssl_coeff` (default 1.0)
- Combined with flow-matching denoising loss
- Only active during training (frozen inference)

The SSL objectives enable the model to learn richer, more musically meaningful representations while maintaining computational efficiency through parameter-efficient LoRA fine-tuning.

**Sources:** [trainer.py:1-891](), [acestep/models/ace_step_transformer.py:200-250]()

---

# Page: Applications and Extensions

# Applications and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/application_map.png](assets/application_map.png)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)

</details>



This page documents the application layer built on top of ACE-Step's foundation model, including built-in domain-specific applications and guidance for creating custom extensions. Applications extend ACE-Step's capabilities through parameter-efficient fine-tuning (LoRA) and specialized prompt engineering.

For information about the core generation pipeline and task modes, see [ACEStepPipeline](#2). For training procedures, see [Training System](#5).

---

## Overview

ACE-Step is designed as a **music generation foundation model** rather than a monolithic end-to-end system [README.md:31-31](). This architectural choice enables the development of specialized applications that target specific musical domains, styles, or use cases while sharing the same underlying generative infrastructure.

Applications in the ACE-Step ecosystem fall into three categories:

1.  **Built-in Applications**: Pre-trained LoRA adapters for common use cases (Lyric2Vocal, Text2Samples, RapMachine) [README.md:130-145]().
2.  **Community Extensions**: User-contributed adaptations for niche genres or techniques.
3.  **Custom Applications**: Domain-specific tools built using LoRA fine-tuning and prompt engineering [README.md:31-31]().

**Sources:** [README.md:24-32](), [README.md:125-158]()

---

## Application Architecture

The following diagram illustrates how applications interface with the core code entities.

**Code Entity Mapping: Application Layer**

```mermaid
graph TB
    subgraph "Foundation Layer (Frozen)"
        BASE["ACEStepPipeline<br/>(acestep/pipelines/pipeline_acestep.py)"]
        TRANS["ACEStepTransformer2DModel<br/>(acestep/models/transformer_2d.py)"]
        DCAE["MusicDCAE<br/>(acestep/models/dcae.py)"]
        TEXT["UMT5EncoderModel<br/>(acestep/models/text_encoder.py)"]
    end
    
    subgraph "Application Layer (Trainable)"
        LORA1["Lyric2Vocal LoRA<br/>(Pure Vocal)"]
        LORA2["Text2Samples LoRA<br/>(Instrumental)"]
        LORA3["RapMachine LoRA<br/>(ZH Rap)"]
        CUSTOM["Custom LoRA<br/>(User-Defined)"]
    end
    
    subgraph "Inference Interface"
        PROMPT["Prompt Engineering<br/>(Tags + Lyrics)"]
        PARAMS["Input Parameters<br/>(acestep/pipelines/pipeline_acestep.py:100-150)"]
    end
    
    BASE --> TRANS
    BASE --> DCAE
    BASE --> TEXT
    
    LORA1 -.->|"load_lora()"| TRANS
    LORA2 -.->|"load_lora()"| TRANS
    LORA3 -.->|"load_lora()"| TRANS
    CUSTOM -.->|"load_lora()"| TRANS
    
    PROMPT --> BASE
    PARAMS --> BASE
    BASE --> AUDIO["Generated Audio (WAV)"]
```

**Application Loading Mechanism**

The `ACEStepPipeline` supports runtime LoRA adapter loading through the `load_lora()` method [acestep/pipelines/pipeline_acestep.py:180-200](). LoRA adapters are lightweight compared to full model weights and only modify the transformer component:

| Component | Training Status | Typical Size |
| :--- | :--- | :--- |
| `ACEStepTransformer2DModel` | LoRA-adapted | 50-500 MB (adapter only) |
| `MusicDCAE` | Frozen | Shared across applications |
| `UMT5EncoderModel` | Frozen | Shared across applications |

**Sources:** [README.md:125-158](), [acestep/pipelines/pipeline_acestep.py]()

---

## Built-in Applications

### Lyric2Vocal

**Purpose:** Generate pure vocal tracks directly from lyrics without accompaniment [README.md:130-131]().

**Use Cases:**
*   Vocal demos for songwriting.
*   Guide tracks for vocalists.
*   A cappella arrangement testing.

**Training Data:** Fine-tuned on a curated dataset of isolated vocal performances [README.md:132-132]().

**Sources:** [README.md:128-132]()

---

### Text2Samples

**Purpose:** Generate conceptual music production samples and instrumental loops from text descriptions [README.md:134-135]().

**Use Cases:**
*   Sound design for music production.
*   Instrument loop creation (Percussion, Synth pads, Bass lines).

**Training Data:** Fine-tuned on pure instrumental and sample data [README.md:136-136]().

**Sources:** [README.md:134-138]()

---

### RapMachine

**Purpose:** Specialized system for Chinese rap and hip-hop generation with improved pronunciation and style adherence [README.md:141-143]().

RapMachine is a LoRA adapter trained on Chinese rap/hip-hop datasets with rigorous data cleaning and recaptioning [ZH_RAP_LORA.md:5-15]().

**Controllable Dimensions:**

| Dimension | Example Values |
| :--- | :--- |
| `vocal_timbre` | bright, dark, warm, gritty, raspy [ZH_RAP_LORA.md:20-22]() |
| `techniques` | mumble rap, chopper rap, melodic rap [ZH_RAP_LORA.md:23-25]() |
| `vocalizations` | ad-libs, call-and-response [ZH_RAP_LORA.md:26-28]() |

**Example Input Configuration:**
[examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:1-45]()

**Sources:** [README.md:42-43](), [ZH_RAP_LORA.md:1-39]()

---

## Building Custom Applications

### Application Development Pipeline

The following diagram maps the logical workflow to specific codebase processes.

**Code Entity Mapping: Development Workflow**

```mermaid
flowchart LR
    subgraph "Data (Natural Space)"
        COLLECT["Collect Audio<br/>(WAV/FLAC)"]
        CAPTION["Recaptioning<br/>(Style Tags)"]
    end
    
    subgraph "Training (Code Space)"
        FORMAT["HF Dataset<br/>(JSONL)"]
        CONFIG["LoraConfig<br/>(peft library)"]
        TRAIN["Train Script<br/>(TRAIN_INSTRUCTION.md)"]
    end
    
    subgraph "Deployment"
        LOAD["pipeline.load_lora()<br/>(pipeline_acestep.py)"]
        INFER["pipeline.generate()<br/>(pipeline_acestep.py)"]
    end
    
    COLLECT --> CAPTION
    CAPTION --> FORMAT
    FORMAT --> CONFIG
    CONFIG --> TRAIN
    TRAIN --> LOAD
    LOAD --> INFER
```

**Sources:** [TRAIN_INSTRUCTION.md](), [README.md:359]()

---

### LoRA Configuration

ACE-Step uses the `peft` library for fine-tuning. Key configuration parameters defined in `acestep/models/transformer_2d.py` target the attention layers [acestep/models/transformer_2d.py:100-150]().

| Parameter | Description | Typical Range |
| :--- | :--- | :--- |
| `lora_rank` | Rank of low-rank decomposition | 8-64 |
| `lora_alpha` | Scaling factor | 16-128 |
| `target_modules` | Transformer layers to adapt | `["to_q", "to_k", "to_v", "to_out"]` |

**Sources:** [TRAIN_INSTRUCTION.md](), [acestep/models/transformer_2d.py]()

---

## Example Workflows

### Chained Operation: Generate → Edit → Extend

Users can chain tasks within the `ACEStepPipeline` to refine creative output [README.md:310-346]().

1.  **Generate**: Create a 30s base track using `text2music`.
2.  **Edit**: Use `edit` mode with `edit_target_lyrics` to modify specific vocal lines while preserving melody [README.md:124-126]().
3.  **Extend**: Use `extend` mode to add an additional 30s to the end of the track [README.md:155-157]().

**Sources:** [README.md:310-346](), [acestep/pipelines/pipeline_acestep.py]()

---

## Performance Considerations

### Inference Optimization

Inference performance can be optimized using specific flags in the `acestep` CLI [README.md:55-57]().

| Technique | Flag | Benefit |
| :--- | :--- | :--- |
| **Quantization** | `--torch_compile true` | 10-15% speedup [README.md:56-56]() |
| **VRAM Reduction** | `--cpu_offload true` | Enables 8GB VRAM usage [README.md:53-56]() |
| **Long Audio** | `--overlapped_decode true` | Smooth transitions for >30s [README.md:56-56]() |

**Sources:** [README.md:52-61](), [assets/cpu_offload_performance.png]()

---

For detailed implementation of specific applications, see the following child pages:
- [Built-in Applications](#8.1)
- [Building Custom Applications](#8.2)
- [Example Workflows and Use Cases](#8.3)

---

# Page: Built-in Applications

# Built-in Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Ace_Step_4x_a2a.json](assets/Ace_Step_4x_a2a.json)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/audio2audio_ComfyUI.png](assets/audio2audio_ComfyUI.png)
- [assets/audio2audio_demo.gif](assets/audio2audio_demo.gif)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)

</details>



## Purpose and Scope

This document provides technical documentation for specialized applications built on the ACE-Step foundation model. These applications leverage LoRA (Low-Rank Adaptation) fine-tuning to adapt the base model for specific music generation tasks. This page covers released applications (Lyric2Vocal, Text2Samples, RapMachine) and planned future extensions (StemGen, Singing2Accompaniment).

## Overview

ACE-Step includes several specialized applications built through LoRA fine-tuning on domain-specific datasets. Rather than building isolated pipelines, ACE-Step establishes a foundation model where sub-tasks are trained as lightweight adapters [README.md:31-31]().

| Application | Status | Primary Purpose | Training Data | Output |
|-------------|--------|----------------|---------------|--------|
| Lyric2Vocal | Released | Generate singing vocals from lyrics | Pure vocal data | Vocal track samples |
| Text2Samples | Released | Generate instrumental samples from text | Instrumental/Sample data | Instrument loops, SFX |
| RapMachine | Released | Generate Chinese rap performances | Pure rap vocal data | Chinese rap vocal tracks |
| StemGen | Future | Generate individual instrument stems | Multi-track data | Individual instrument tracks |
| Singing2Accompaniment | Future | Generate accompaniment from vocals | Vocal + Mix pairs | Full backing tracks |

Sources: [README.md:31-31](), [README.md:42-43](), [README.md:130-157]()

## Technical Architecture

### Application Hierarchy Diagram

The following diagram bridges the natural language application names to the code entities that implement them, specifically focusing on the `ACEStepPipeline` and the underlying model components.

```mermaid
flowchart TD
    subgraph "Application Layer (User Space)"
        L2V["Lyric2Vocal"]
        T2S["Text2Samples"]
        RM["RapMachine"]
    end

    subgraph "Code Entity Space (pipeline.py)"
        Pipeline["ACEStepPipeline"]
        LoadLoRA["ACEStepPipeline.load_lora()"]
        GenFunc["ACEStepPipeline.generate()"]
    end

    subgraph "Model Components (models/)"
        Transformer["ACEStepTransformer2DModel"]
        DCAE["MusicDCAE"]
        TextEnc["UMT5EncoderModel"]
    end

    subgraph "Adapter Space (LoRA Checkpoints)"
        L2V_W["vocal_lora.safetensors"]
        RM_W["zh_rap_lora"]
    end

    L2V -->|Selects| L2V_W
    RM -->|Selects| RM_W
    L2V_W & RM_W --> LoadLoRA
    LoadLoRA -->|Injects into| Transformer
    GenFunc -->|Orchestrates| TextEnc & Transformer & DCAE
```

Sources: [README.md:130-145](), [README.md:42-43]()

### LoRA Fine-tuning Approach

LoRA (Low-Rank Adaptation) is used to create specialized applications by fine-tuning specific projection layers within the `ACEStepTransformer2DModel` [README.md:337-352]().

**Targeted Code Entities for Adaptation:**
- `speaker_embedder`: Adapts vocal characteristics.
- `linear_q`, `linear_k`, `linear_v`: Adapts self-attention mechanisms.
- `to_q`, `to_k`, `to_v`, `to_out.0`: Adapts cross-attention (text-to-music) layers.

Sources: [README.md:337-352]()

## Released Applications

### Lyric2Vocal (LoRA)
Based on a LoRA fine-tuned on pure vocal data, this application allows direct generation of vocal samples from lyrics [README.md:130-132](). It is designed for creating vocal demos, guide tracks, and songwriting assistance [README.md:133-134]().

### Text2Samples (LoRA)
Fine-tuned on high-quality instrumental samples and loops [README.md:136-137](). It enables producers to generate specific musical elements like drum loops or sound effects from text descriptions [README.md:138-139]().

### RapMachine (zh_rap_lora)
Released on 2025.05.12, RapMachine is a specialized model for Chinese rap [README.md:42-43](). It leverages the base model's lyric alignment capabilities but optimizes for the rhythmic and tonal requirements of rap performances.

**RapMachine Data Flow:**
```mermaid
sequenceDiagram
    participant U as User (Lyrics/Tags)
    participant P as ACEStepPipeline
    participant T as ACEStepTransformer2DModel
    participant L as zh_rap_lora (Adapter)
    participant D as MusicDCAE

    U->>P: Request Rap Generation
    P->>L: Load zh_rap_lora weights
    L->>T: Patch Attention Layers
    P->>T: Forward Pass (Latent Gen)
    T->>D: Decode Latents
    D->>U: Output .wav (Chinese Rap)
```
Sources: [README.md:42-43](), [README.md:141-145]()

## Future Applications

### StemGen
A planned application using **ControlNet-LoRA** to generate complementary instrument tracks [README.md:147-148](). For example, it can generate a piano accompaniment that matches the rhythm and key of an uploaded flute melody [README.md:149-151]().

### Singing2Accompaniment
Designed to generate full instrumental backing tracks from a single vocal track [README.md:153-154](). This utilizes a **ControlNet** architecture to ensure the generated accompaniment remains harmonically coherent with the input singing [README.md:155-157]().

## Training and Implementation

### Dataset Configuration
Applications are trained using datasets following the HuggingFace standard, requiring `keys`, `tags`, and `norm_lyrics` [README.md:282-305]().

### LoRA Configuration
The specialized behavior is defined in a LoRA config (e.g., `lora_config.json`):
```json
{
  "r": 16,
  "lora_alpha": 32,
  "target_modules": [
    "speaker_embedder",
    "linear_q",
    "linear_k",
    "linear_v",
    "to_q",
    "to_k",
    "to_v",
    "to_out.0"
  ]
}
```
Sources: [README.md:337-352]()

### Execution
Inference for these applications is performed via the standard `acestep` CLI or Gradio interface, typically involving the loading of the specific adapter weights [README.md:52-57](). Performance is optimized using `--cpu_offload` and `--overlapped_decode` to fit within 8GB VRAM [README.md:52-53]().

Sources: [README.md:52-57](), [README.md:173-181]()

---

# Page: Building Custom Applications

# Building Custom Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TRAIN_INSTRUCTION.md](TRAIN_INSTRUCTION.md)
- [ZH_RAP_LORA.md](ZH_RAP_LORA.md)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [config/zh_rap_lora_config.json](config/zh_rap_lora_config.json)
- [convert2hf_dataset.py](convert2hf_dataset.py)
- [examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513044511_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250513050200_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513050200_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250513060150_0_input_params.json](examples/zh_rap_lora/input_params/output_20250513060150_0_input_params.json)

</details>



This page provides guidance for developers building domain-specific music generation applications on top of ACE-Step. It covers the complete workflow from data preparation through LoRA fine-tuning to deployment, with a detailed case study of the Chinese Rap LoRA model.

## Application Development Overview

ACE-Step enables custom application development through parameter-efficient LoRA (Low-Rank Adaptation) fine-tuning rather than full model retraining [README.md:130-135](). This approach allows specialization for specific genres, languages, vocal styles, or production techniques while preserving the foundation model's general capabilities [ZH_RAP_LORA.md:32-34]().

**Development Workflow:**

```mermaid
flowchart TD
    DOMAIN["Domain-Specific Goal<br/>e.g., Chinese Rap, Jazz Stems"]
    
    subgraph "Data Preparation"
        RAW["Raw Audio Files<br/>*.mp3"]
        METADATA["Metadata Files<br/>*_prompt.txt<br/>*_lyrics.txt"]
        CONVERT["convert2hf_dataset.py"]
        HF_DS["HuggingFace Dataset<br/>zh_lora_dataset/"]
    end
    
    subgraph "LoRA Configuration"
        CONFIG["LoRA Config JSON<br/>zh_rap_lora_config.json"]
        PARAMS["Training Parameters<br/>trainer.py args"]
    end
    
    subgraph "Training"
        TRAINER["trainer.py<br/>PyTorch Lightning"]
        BASE["Frozen Base Models<br/>DCAE + Text Encoder"]
        LORA_TRANS["Trainable LoRA Layers<br/>ACEStepTransformer2DModel"]
        SSL["SSL Supervision<br/>MERT + mHuBERT"]
    end
    
    subgraph "Application Deployment"
        CHECKPOINT["LoRA Checkpoint<br/>adapter_model.bin"]
        PROMPTS["Prompt Templates<br/>Domain-Specific Tags"]
        PIPELINE["ACEStepPipeline<br/>with load_lora()"]
    end
    
    DOMAIN --> RAW
    DOMAIN --> METADATA
    RAW --> CONVERT
    METADATA --> CONVERT
    CONVERT --> HF_DS
    
    CONFIG --> TRAINER
    PARAMS --> TRAINER
    HF_DS --> TRAINER
    
    BASE --> TRAINER
    LORA_TRANS --> TRAINER
    SSL --> TRAINER
    
    TRAINER --> CHECKPOINT
    DOMAIN --> PROMPTS
    
    CHECKPOINT --> PIPELINE
    PROMPTS --> PIPELINE
```

**Development Approaches:**

| Approach | Use Case | Data Requirements | Training Time | Quality Gain |
|----------|----------|-------------------|---------------|--------------|
| **Prompt Engineering** | Quick iterations, style blending | None | Immediate | Low-Medium |
| **LoRA Fine-tuning** | Domain specialization, pronunciation | 50-500 samples | Hours-Days | Medium-High |
| **Full Retraining** | Foundation model development | 10,000+ samples | Weeks | High |

Sources: [README.md:130-158](), [TRAIN_INSTRUCTION.md:1-157]()

---

## Data Preparation Pipeline

Custom applications require training data in a specific format that the LoRA training system can consume.

### Required File Structure

For each training sample, you must provide exactly three files in your data directory [TRAIN_INSTRUCTION.md:5-11]():

1. **`filename.mp3`**: The audio file.
2. **`filename_prompt.txt`**: Audio characteristics (comma-separated tags).
3. **`filename_lyrics.txt`**: Song lyrics (optional, but recommended).

**File Naming Convention:**
- Base filename must be identical across all three files.
- JSON files are NOT supported; the converter reads simple text files [TRAIN_INSTRUCTION.md:56-57]().

Sources: [TRAIN_INSTRUCTION.md:5-18]()

### Prompt and Lyrics Format

The `*_prompt.txt` file contains comma-separated descriptive tags characterizing the audio [TRAIN_INSTRUCTION.md:22-23]().

| Category | Examples |
|----------|----------|
| **Genre** | `rap`, `pop`, `rock`, `melodic techno` |
| **Vocal Type** | `male vocal`, `female vocal`, `spoken word` |
| **Instruments** | `guitar`, `piano`, `synthesizer`, `drums` |
| **Mood/Energy** | `energetic`, `calm`, `aggressive`, `melancholic` |
| **Tempo/Key** | `124 bpm`, `fast tempo`, `major key`, `minor key` |

The `*_lyrics.txt` file should follow a standard verse/chorus structure [TRAIN_INSTRUCTION.md:38-42]().

Sources: [TRAIN_INSTRUCTION.md:22-52]()

### Dataset Conversion Process

The `convert2hf_dataset.py` script transforms raw data into HuggingFace dataset format [TRAIN_INSTRUCTION.md:59-65]().

```mermaid
flowchart LR
    subgraph "Input Files"
        MP3["filename.mp3"]
        PROMPT["filename_prompt.txt"]
        LYRICS["filename_lyrics.txt"]
    end
    
    subgraph "convert2hf_dataset.py"
        GLOB["Path.glob('*.mp3')"]
        VALIDATE["Assert files exist"]
        PARSE["Parse prompt tags<br/>Read lyrics"]
        CREATE["Create example dict"]
        REPEAT["Repeat N times"]
    end
    
    subgraph "Output Dataset"
        DS["HuggingFace Dataset<br/>zh_lora_dataset/"]
    end
    
    MP3 --> GLOB
    PROMPT --> VALIDATE
    LYRICS --> VALIDATE
    
    VALIDATE --> PARSE
    PARSE --> CREATE
    CREATE --> REPEAT
    REPEAT --> DS
```

**Conversion Command:**

```bash
python convert2hf_dataset.py --data_dir "./data" --repeat_count 2000 --output_name "zh_lora_dataset"
```

The converter creates a dataset with features including `keys`, `filename`, `tags`, and `norm_lyrics` [TRAIN_INSTRUCTION.md:76-86]().

Sources: [convert2hf_dataset.py:5-36](), [TRAIN_INSTRUCTION.md:59-99]()

---

## LoRA Configuration and Training

### LoRA Configuration File

LoRA hyperparameters are specified in a JSON configuration file [TRAIN_INSTRUCTION.md:101]().

```json
{
	"r": 256,
	"lora_alpha": 32,
	"target_modules": [
		"speaker_embedder",
		"linear_q",
		"linear_k",
		"linear_v",
		"to_q",
		"to_k",
		"to_v",
		"to_out.0"
	],
	"use_rslora": true
}
```

**Target Module Selection:**
- `speaker_embedder`: Adapts voice characteristics [config/zh_rap_lora_config.json:5]().
- `linear_q/k/v` and `to_q/k/v`: Adapts attention mechanisms [config/zh_rap_lora_config.json:6-12]().
- **Memory Optimization**: If VRAM is insufficient, reduce `r` (rank) and `lora_alpha` [TRAIN_INSTRUCTION.md:103-104]().

Sources: [config/zh_rap_lora_config.json:1-15](), [TRAIN_INSTRUCTION.md:100-118]()

### Training Parameters

The `trainer.py` script orchestrates the fine-tuning process [TRAIN_INSTRUCTION.md:121]().

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--learning_rate` | `1e-4` | Step size for weight updates [TRAIN_INSTRUCTION.md:130](). |
| `--max_steps` | `2000000` | Maximum training steps [TRAIN_INSTRUCTION.md:133](). |
| `--every_n_train_steps` | `2000` | Frequency for saving checkpoints/logging [TRAIN_INSTRUCTION.md:134](). |
| `--num_workers` | `8` | Processes for data loading [TRAIN_INSTRUCTION.md:131](). |
| `--dataset_path` | `"./zh_lora_dataset"` | Path to the HF dataset [TRAIN_INSTRUCTION.md:137](). |

Sources: [TRAIN_INSTRUCTION.md:120-138]()

---

## Case Study: Chinese Rap LoRA

The `RapMachine` release showcases the potential of ACE-Step as a foundation model for specialized sub-tasks [ZH_RAP_LORA.md:30-32]().

### Application Goals
- **Improved Pronunciation**: Meticulously trained on curated Chinese rap datasets [ZH_RAP_LORA.md:3-4]().
- **Style Adherence**: Enhanced hip-hop and electronic music style alignment [ZH_RAP_LORA.md:5]().
- **Diversity**: Greater variety in vocal performances [ZH_RAP_LORA.md:6]().

### Prompt Engineering for Rap
Specialized prompts utilize two key dimensions for fine-tuning outputs [ZH_RAP_LORA.md:15-16]():

1. **`vocal_timbre`**: Describes voice qualities (e.g., `bright`, `raspy`, `husky`, `metallic`) [ZH_RAP_LORA.md:17-18]().
2. **`techniques`**:
   - **Rap styles**: `mumble rap`, `chopper rap`, `trap flow` [ZH_RAP_LORA.md:22]().
   - **Vocal effects**: `auto-tune`, `reverb`, `distortion` [ZH_RAP_LORA.md:23]().
   - **Delivery**: `shouted`, `spoken word`, `ad-libs` [ZH_RAP_LORA.md:24-25]().

### Example Generation Parameters
For a typical rap generation, the following parameters are used [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:1-17]():
- **Task**: `text2music`
- **Guidance Scale**: `15`
- **APG (CFG Type)**: `apg`
- **ERG Usage**: `use_erg_tag: true`, `use_erg_diffusion: true`

Sources: [ZH_RAP_LORA.md:1-26](), [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:1-17]()

---

## System Integration Diagram

This diagram bridges the Natural Language Space (User Prompts) to the Code Entity Space (Model Components).

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["User Prompt<br/>'Rap, energetic, male'"]
        LYRICS["Lyrics<br/>'[Verse] ...'"]
    end

    subgraph "Code Entity Space (ACEStepPipeline)"
        UMT5["UMT5EncoderModel<br/>Text Encoding"]
        TRANS["ACEStepTransformer2DModel<br/>Latent Generation"]
        LORA["LoRA Adapters<br/>(adapter_model.bin)"]
        DCAE["Music DCAE<br/>Latent to Audio"]
    end

    PROMPT --> UMT5
    LYRICS --> UMT5
    UMT5 --> TRANS
    LORA -.->|Injects into| TRANS
    TRANS --> DCAE
    DCAE --> AUDIO["Final .wav Output"]
```

Sources: [README.md:27-31](), [config/zh_rap_lora_config.json:4-13](), [examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:44]()

---

## Best Practices and Recommendations

### Hardware Optimization
For deployment on consumer devices, use the following launch options to reduce VRAM usage to ~8GB [README.md:52-57]():
```bash
acestep --torch_compile true --cpu_offload true --overlapped_decode true
```

### Data Quality
- **Naming is Strict**: Follow the `filename.mp3`, `filename_prompt.txt` pattern exactly [TRAIN_INSTRUCTION.md:55]().
- **Repetition**: Use higher `repeat_count` in `convert2hf_dataset.py` for small datasets to ensure the model sees the data enough times per epoch [TRAIN_INSTRUCTION.md:69]().

### Convergence Monitoring
- A smaller learning rate makes training more stable [TRAIN_INSTRUCTION.md:130]().
- Monitor the training process using the experiment name (`--exp_name`) in your logs [TRAIN_INSTRUCTION.md:138]().

Sources: [README.md:52-63](), [TRAIN_INSTRUCTION.md:55-138]()

---

# Page: Example Workflows and Use Cases

# Example Workflows and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/components.py](acestep/ui/components.py)
- [examples/default/input_params/output_20250426071706_0_input_params.json](examples/default/input_params/output_20250426071706_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512101839_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512101839_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512115409_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512115409_0_input_params.json)
- [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json](examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json)

</details>



This page documents practical workflows for using ACE-Step in real-world music generation scenarios. It demonstrates how to chain the six core generation tasks (`text2music`, `retake`, `repaint`, `edit`, `extend`, `audio2audio`) into complete production pipelines. 

---

## Workflow Categories

ACE-Step workflows can be categorized into four main types:

1.  **Single-operation workflows**: Direct generation from prompts and lyrics.
2.  **Iterative refinement workflows**: Multiple passes using `retake` and `repaint` to achieve desired results.
3.  **Compositional workflows**: Chaining different operations (e.g., `text2music` → `edit` → `extend`) for complex outputs.
4.  **Production workflows**: End-to-end pipelines for specific creative goals like Chinese Rap or commercial jingles.

---

## Basic Single-Operation Workflows

### Text2Music Generation

The foundational workflow generates music directly from text descriptions and structured lyrics. The system uses a `GENRE_PRESETS` dictionary to simplify prompt engineering for common styles [acestep/ui/components.py:53-64]().

**Diagram: Natural Language to Code Entity (Text2Music)**
```mermaid
graph LR
    User["User Input (Prompt/Lyrics)"] -- "gr.Textbox" --> UI["acestep/ui/components.py"]
    UI -- "text2music_process_func" --> Pipeline["ACEStepPipeline (acestep/pipeline_acestep.py)"]
    Pipeline -- "Task: text2music" --> Transformer["ACEStepTransformer2DModel"]
    Transformer --> Audio["Generated .wav/.mp3"]

    subgraph "Code Entities"
    Pipeline
    Transformer
    end
```

**Example: Generating a Modern Pop Song**

| Parameter | Value | Source |
|-----------|-------|--------|
| `prompt` | "pop, synth, drums, guitar, 120 bpm, upbeat, catchy, vibrant, female vocals" | [acestep/ui/components.py:54-54]() |
| `lyrics` | Standard [verse]/[chorus] structure | [acestep/ui/components.py:15-50]() |
| `audio_duration` | 120.0 | [acestep/ui/components.py:112-121]() |
| `scheduler_type` | "euler" | [acestep/ui/components.py:237-244]() |

**Sources:** [acestep/ui/components.py:14-64](), [acestep/ui/components.py:89-124]()

---

### Audio2Audio Transformation

Transform existing audio using a reference style. This mode is enabled via the `audio2audio_enable` flag [acestep/ui/components.py:127-127]().

**Configuration Parameters:**

| Parameter | Value | Effect |
|-----------|-------|--------|
| `audio2audio_enable` | True | Activates reference-based generation |
| `ref_audio_input` | File Path | Source audio to transform [acestep/ui/components.py:137-137]() |
| `ref_audio_strength` | 0.0 - 1.0 | Balance between original structure and new prompt [acestep/ui/components.py:138-147]() |

**Sources:** [acestep/ui/components.py:125-159]()

---

## Iterative Refinement Workflows

### Retake: Exploring Variations

The `retake` operation generates variations by applying a `retake_variance` to the initial noise. It requires the `actual_seeds` from a previous run to maintain structural consistency [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:24-30]().

**Variance Settings Guide:**

| `retake_variance` | Effect | Use Case |
|-------------------|--------|----------|
| 0.1 - 0.2 | Subtle variation | Minor melodic tweaks |
| 0.5 | Moderate changes | Exploring different arrangements |
| 0.9 - 1.0 | Near-total change | Keeping only the abstract "vibe" |

**Sources:** [acestep/ui/components.py:316-370](), [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:27-30]()

---

### Repaint: Selective Regeneration

The `repaint` operation allows users to fix specific segments by defining `repaint_start` and `repaint_end` [acestep/ui/components.py:416-433]().

**Workflow Logic:**
1.  **Select Source**: Choose from `text2music` (last run), `last_repaint` (for chaining), or `upload` [acestep/ui/components.py:394-414]().
2.  **Define Mask**: Set temporal boundaries in seconds.
3.  **Inference**: The `ACEStepPipeline` only modifies the latents within the specified window.

**Sources:** [acestep/ui/components.py:371-517]()

---

## Compositional Workflows

### Chaining: Text2Music → Edit → Extend

This workflow allows for a "generate-modify-grow" pipeline.

**Diagram: Pipeline Chaining Flow**
```mermaid
graph TD
    T2M["ACEStepPipeline.text2music (Task: 'text2music')"] --> Audio1["Initial 60s Track"]
    Audio1 --> Edit["ACEStepPipeline.text2music (Task: 'edit')"]
    Edit -- "edit_n_min/max" --> Audio2["Modified Style/Lyrics"]
    Audio2 --> Extend["ACEStepPipeline.text2music (Task: 'extend')"]
    Extend -- "right_extend_length" --> Audio3["Final 90s Track"]

    subgraph "acestep/ui/components.py"
    UI_T2M["create_text2music_ui"]
    UI_Edit["create_edit_ui"]
    UI_Extend["create_extend_ui"]
    end
```

**Implementation Details:**
*   **Editing**: Uses `edit_target_prompt` and `edit_target_lyrics` to guide the semantic shift [acestep/ui/components.py:618-636]().
*   **Extension**: Can extend to the left or right. Use `extend_source="last_extend"` to create very long compositions progressively [acestep/ui/components.py:715-735]().

**Sources:** [acestep/ui/components.py:518-694](), [acestep/ui/components.py:695-847]()

---

## Domain-Specific Use Case: Chinese Rap

The ACE-Step repository provides specialized examples for Chinese Rap using a LoRA adapter [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:1-5]().

**Workflow Configuration:**
*   **LoRA Loading**: Set `lora_name_or_path` to the local LoRA directory and `lora_weight` to `1.0` [acestep/ui/components.py:128-136]().
*   **Guidance Tuning**: For rapid-fire rap (e.g., "Tongue-twist" or "绕口令"), `guidance_scale` is typically set to `15.0` with `omega_scale` at `10.0` [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:8-11]().
*   **ERG Settings**: `use_erg_tag` and `use_erg_diffusion` are enabled to maintain high-frequency detail in the rap flow [examples/zh_rap_lora/input_params/output_20250512115409_0_input_params.json:15-17]().

**Sources:** [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:1-45](), [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:1-45]()

---

## Workflow Optimization Tips

### Guidance Strategies (APG vs CFG)
Users can toggle between `cfg_type="apg"` (Adaptive Prompt Guidance) and standard CFG. APG is generally preferred for better prompt adherence in complex tasks [examples/zh_rap_lora/input_params/output_20250512120348_0_input_params.json:10-10]().

### Scheduler Selection
*   **Euler**: Best for fast iteration [acestep/ui/components.py:239-239]().
*   **Heun**: Better quality but takes twice the time [acestep/ui/components.py:240-240]().
*   **PingPong**: Experimental scheduler for varied textures [acestep/ui/components.py:241-241]().

### Performance Benchmarks
Inference time is logged in the output JSONs, helping users estimate costs for long-form content. For a ~180s track, diffusion typically takes ~21 seconds on high-end hardware [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:19-22]().

**Sources:** [acestep/ui/components.py:237-244](), [examples/zh_rap_lora/input_params/output_20250512114703_0_input_params.json:19-22]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/apg_guidance.py](acestep/apg_guidance.py)
- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [acestep/schedulers/scheduling_flow_match_euler_discrete.py](acestep/schedulers/scheduling_flow_match_euler_discrete.py)
- [acestep/schedulers/scheduling_flow_match_heun_discrete.py](acestep/schedulers/scheduling_flow_match_heun_discrete.py)
- [acestep/schedulers/scheduling_flow_match_pingpong.py](acestep/schedulers/scheduling_flow_match_pingpong.py)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [colab_inference.ipynb](colab_inference.ipynb)
- [trainer.py](trainer.py)

</details>



This page provides definitions for the technical terminology, architectural components, and domain-specific jargon used within the ACE-Step codebase. It serves as a reference for onboarding engineers to understand how conceptual terms map to specific code entities and implementation logic.

## Core System Architecture

The following diagram illustrates the relationship between high-level system components and their corresponding class implementations within the codebase.

### System to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pipeline Orchestrator"]
        B["Audio Compression (DCAE)"]
        C["Main Generative Model"]
        D["Text Processing"]
        E["Vocal/Audio Synthesis"]
    end

    subgraph "Code Entity Space"
        A1["ACEStepPipeline"]
        B1["MusicDCAE"]
        C1["ACEStepTransformer2DModel"]
        D1["UMT5EncoderModel"]
        E1["ADaMoSHiFiGANV1"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 -->|Orchestrates| B1
    A1 -->|Orchestrates| C1
    B1 -->|Uses| E1
```
**Sources:** [acestep/pipeline_ace_step.py:94-204](), [acestep/music_dcae/music_dcae_pipeline.py:30-41]()

---

## Definitions and Code Pointers

### APG (Adaptive Projective Guidance)
A guidance mechanism used during inference to enhance the quality and adherence of the generated music to the input prompts. It involves projecting the difference between conditional and unconditional predictions.
*   **Implementation:** `apg_forward` in [acestep/apg_guidance.py:33-56]().
*   **Usage:** Called within the `ACEStepPipeline` generation loop to adjust the `noise_pred`.

### CFG (Classifier-Free Guidance)
A standard technique in diffusion models to trade off sample variety for fidelity by combining conditional and unconditional model outputs.
*   **Implementation:** `cfg_forward` in [acestep/apg_guidance.py:59-60]().
*   **Double-Conditioning:** A specialized version `cfg_double_condition_forward` [acestep/apg_guidance.py:63-74]() handles simultaneous text and lyric constraints.

### DCAE (Deep Compression AutoEncoder)
A model used to compress high-resolution audio into a low-dimensional latent space for efficient diffusion. ACE-Step specifically utilizes the Sana DCAE architecture.
*   **Implementation:** `MusicDCAE` class in [acestep/music_dcae/music_dcae_pipeline.py:30-144]().
*   **Latent Factors:** Uses a `scale_factor` of 0.1786 and `shift_factor` of -1.9091 for normalization [acestep/music_dcae/music_dcae_pipeline.py:59-60]().

### Flow-Matching
The generative framework used by ACE-Step (as opposed to standard Gaussian Diffusion). It learns a vector field that transforms noise into data samples along a probability path.
*   **Schedulers:** Supported via `FlowMatchEulerDiscreteScheduler` [acestep/schedulers/scheduling_flow_match_euler_discrete.py:44](), `FlowMatchHeunDiscreteScheduler` [acestep/schedulers/scheduling_flow_match_heun_discrete.py:44](), and `FlowMatchPingPongScheduler` [acestep/schedulers/scheduling_flow_match_pingpong.py:44]().

### Overlapped Decoding
A technique used during the audio reconstruction phase to generate long-form music (up to 4 minutes) without boundary artifacts by processing segments with overlapping windows and crossfading.
*   **Implementation:** `decode_overlap` in [acestep/music_dcae/music_dcae_pipeline.py:147-185]().
*   **Parameters:** Uses a `crossfade_len_audio` of 128 samples [acestep/music_dcae/music_dcae_pipeline.py:182]().

### REPA (Representation Alignment)
The process of aligning semantic representations from self-supervised models (MERT and m-hubert) during training to ensure the transformer captures musical and linguistic nuances.
*   **Training Integration:** The `Pipeline` class in the trainer handles the extraction of SSL features [trainer.py:145-191]().

---

## Data Flow: From Text to Audio

The diagram below traces the transformation of data through the various internal representations.

### Data Transformation Flow
```mermaid
sequenceDiagram
    participant U as User Input (Text/Lyrics)
    participant TE as UMT5EncoderModel
    participant TR as ACEStepTransformer2DModel
    participant DC as MusicDCAE (Encoder/Decoder)
    participant VC as ADaMoSHiFiGANV1 (Vocoder)

    U->>TE: Raw Text/Lyrics
    TE->>TR: Text Embeddings [B, L, D]
    Note over TR: Flow-Matching Inference Loop
    TR->>DC: Generated Latents [B, C, H, W]
    DC->>DC: dcae.decoder(latents)
    DC->>VC: Mel Spectrograms
    VC->>U: Final Audio Waveform (44.1kHz/48kHz)
```
**Sources:** [acestep/pipeline_ace_step.py:189-210](), [acestep/music_dcae/music_dcae_pipeline.py:115-144](), [trainer.py:88-93]()

---

## Key Abbreviations

| Abbreviation | Full Term | Context in Code |
| :--- | :--- | :--- |
| **BSR** | Base Sample Rate | Usually 48,000Hz for input and 44,100Hz for internal processing [acestep/music_dcae/music_dcae_pipeline.py:44-46](). |
| **LoRA** | Low-Rank Adaptation | Used for fine-tuning specific tasks like Chinese Rap [trainer.py:73-83](). |
| **SSL** | Self-Supervised Learning | Refers to MERT/mHuBERT models used for loss calculation [trainer.py:98-143](). |
| **RTF** | Real-Time Factor | Performance metric; ACE-Step achieves ~15x faster than real-time on A100 [README.md:29](). |

**Sources:** [README.md:27-31](), [trainer.py:36-143](), [acestep/music_dcae/music_dcae_pipeline.py:43-47]()
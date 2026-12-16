<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 2 Installation and Setup · fetched 2026-11-17 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [OneKeyStart.bat](OneKeyStart.bat)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [install.py](install.py)
- [installer.py](installer.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)
- [st.py](st.py)

</details>



This guide provides comprehensive instructions for installing and configuring VideoLingo, a sophisticated video translation and dubbing system. This page covers all available installation methods, system requirements, and initial configuration steps. For information about using the system after installation, see [User Interface](#4) and for API configuration details, see [Advanced Configuration](#9).

## System Requirements

Before installing VideoLingo, ensure your system meets the following requirements:

### Hardware Requirements

- **Processor**: Modern multi-core CPU.
- **Memory**: Minimum 8GB RAM, 16GB+ recommended.
- **Storage**: At least 10GB free space for application and models.
- **GPU**: NVIDIA GPU with CUDA support is strongly recommended for local WhisperX transcription. The installer detects VRAM to optimize batch sizes (e.g., 16 for >8GB VRAM, otherwise 2) [core/asr_backend/whisperX_local.py:86-87]().

### Software Prerequisites

- **Python**: Version 3.10 specifically required [setup_env.py:19-19]().
- **FFmpeg**: Required for video and audio processing. The system checks for its presence in the system PATH [installer.py:276-281]().
- **CUDA Toolkit**: Recommended for NVIDIA GPU acceleration. The installer supports mapping to specific PyTorch indices like `cu126`, `cu128`, or `cu129` based on detected driver versions [installer.py:180-191]().
- **Git**: For cloning the repository.

```mermaid
graph TD
    subgraph "Software Prerequisites"
        Python["Python 3.10"]
        FFmpeg["FFmpeg (System-wide)"]
        CUDA["CUDA Toolkit (Recommended)"]
        Git["Git"]
    end
    
    subgraph "Hardware Entities"
        CPU["Multi-core CPU"]
        RAM["RAM (8GB+)"]
        GPU["NVIDIA GPU (Optional)"]
        VRAM["VRAM (8GB+ for Batch16)"]
    end
    
    Python --> Setup["setup_env.py"]
    Git --> Setup
    Setup --> Installer["installer.py"]
    
    GPU --> CUDA
    CUDA --> Torch["torch (cu126/cu128/cu129)"]
    
    Installer --> Torch
    FFmpeg --> VideoLingo["VideoLingo Runtime"]
    Torch --> VideoLingo
```

Sources: [setup_env.py:19-119](), [installer.py:158-191](), [core/asr_backend/whisperX_local.py:81-94]()

## Installation Methods

VideoLingo offers multiple installation methods to accommodate different environments. For details, see [Installation Methods](#2.2).

### 1. Using `uv` (Recommended)
`uv` is the preferred package manager due to its speed. The `setup_env.py` script automates the creation of a virtual environment and dependency installation [setup_env.py:1-6]().
- **Script**: `python setup_env.py`
- **Startup**: `OneKeyStart.bat` (Windows) or `streamlit run st.py` (Unix).

### 2. Docker Installation
Container-based deployment using the provided `Dockerfile`, which uses an `nvidia/cuda` base image for GPU support [Dockerfile:1-2]().

### 3. Google Colab
Cloud-based execution for users without local GPU resources.

### 4. Conda (Fallback)
Manual environment creation using `conda activate videolingo`. The `OneKeyStart.bat` script includes fallback logic to detect and use existing Conda environments if `uv` is not present [OneKeyStart.bat:38-50]().

```mermaid
flowchart TD
    subgraph "Entry Points"
        UV["setup_env.py (Recommended)"]
        Docker["Dockerfile"]
        Manual["installer.py"]
        Bat["OneKeyStart.bat"]
    end

    subgraph "Installation Logic"
        DetectGPU["detect_nvidia_gpu()"]
        DetectCUDA["detect_torch_index()"]
        PipInst["pip_install()"]
        SoftInst["soft_pip_install()"]
    end

    UV --> PipInst
    Manual --> DetectGPU
    DetectGPU --> DetectCUDA
    DetectCUDA --> PipInst
    PipInst --> SoftInst
    SoftInst --> Launch["st.py"]
    Bat --> Launch
```

Sources: [setup_env.py:151-180](), [installer.py:1-51](), [OneKeyStart.bat:25-63](), [Dockerfile:1-56]()

## Installation Process

The installation is managed by `installer.py`, which is a stage-based and resumable installer [installer.py:1-11]().

1.  **Bootstrap**: Installs basic packages like `requests` and `rich` [installer.py:194-201]().
2.  **Mirror Configuration**: Optionally selects the fastest PyPI mirror [installer.py:203-213]().
3.  **PyTorch Installation**: Installs `torch` and `torchaudio` version 2.8.0, matching the local CUDA environment [installer.py:215-227]().
4.  **Base Requirements**: Installs dependencies from `requirements.txt` [installer.py:229-236]().
5.  **Special Packages**: Handles `whisperx` and `spacy` separately to ensure correct versions [installer.py:238-251]().
6.  **Optional Components**: Installs `demucs` for vocal separation if requested [installer.py:253-264]().

### Key Package Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| `streamlit` | UI Framework | 1.49.1 [requirements.txt:19]() |
| `whisperx` | ASR & Alignment | >=3.8.1 [requirements.txt:33]() |
| `torch` | Deep Learning | 2.8.0 [installer.py:34]() |
| `spacy` | NLP Segmentation | >=3.8.7,<3.9 [requirements.txt:18]() |
| `yt-dlp` | Video Downloading | Latest [requirements.txt:21]() |

Sources: [requirements.txt:1-40](), [installer.py:31-39]()

## Configuration Setup

After installation, the system must be configured. For details, see [Configuration Setup](#2.3).

### API Keys and Preferences
Configuration is stored in `config.yaml`. The system uses utility functions like `load_key` and `update_key` to manage these settings [st.py:179-208]().
- **LLM**: Configure OpenAI-compatible endpoints for translation.
- **Whisper**: Select between local `whisperX`, cloud APIs, or `ElevenLabs` [core/asr_backend/whisperX_local.py:81-101]().
- **TTS**: Choose synthesis methods such as `edge-tts`, `azure-tts`, or `fish-tts`.

### Model Management
For local transcription, VideoLingo manages model downloads from HuggingFace, including mirror detection for faster access [core/asr_backend/whisperX_local.py:54-76]().

```mermaid
flowchart LR
    subgraph "Configuration Interface"
        UI["st.py Sidebar"]
        Config["config.yaml"]
    end

    subgraph "Config Utils"
        LK["load_key()"]
        UK["update_key()"]
    end

    subgraph "Processing Logic"
        ASR["whisperX_local.py"]
        TTS["tts_main.py"]
    end

    UI -- "Sets" --> UK
    UK -- "Writes" --> Config
    Config -- "Reads" --> LK
    LK -- "Informs" --> ASR
    LK -- "Informs" --> TTS
```

Sources: [st.py:156-215](), [core/asr_backend/whisperX_local.py:36-40](), [installer.py:31-32]()

## Starting VideoLingo

1.  **Windows**: Run `OneKeyStart.bat`. It automatically detects the environment (uv or conda), performs a check, and launches Streamlit [OneKeyStart.bat:71-87]().
2.  **Manual**: Run `streamlit run st.py` from within your activated virtual environment.
3.  **Verification**: The UI provides a task control panel to monitor progress and handle errors [st.py:34-103]().

## Troubleshooting

- **Environment Issues**: Run `python installer.py --check` to verify all required packages and FFmpeg are correctly installed [installer.py:322-330]().
- **GPU Issues**: The system logs GPU memory and compute type (e.g., `float16` or `int8`) during ASR startup to help diagnose performance problems [core/asr_backend/whisperX_local.py:85-93]().
- **Network Interruptions**: The installer is stage-based; if it fails, rerun it to resume from the last successful step [installer.py:8-11]().

Sources: [OneKeyStart.bat:13-20](), [installer.py:322-340](), [core/asr_backend/whisperX_local.py:85-94]()

---


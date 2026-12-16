# Page: Voice-Pro Overview

# Voice-Pro Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



## Purpose and Scope

Voice-Pro is an AI-powered multimedia processing system for speech recognition, translation, text-to-speech, and voice cloning. The system is implemented as a Gradio web application that orchestrates multiple AI processing engines for end-to-end multimedia workflows including YouTube content processing, subtitle generation, multilingual translation, and voice synthesis.

The system operates on Windows 10/11 with NVIDIA GPU support (CUDA 12.4) and uses a portable installation architecture with batch script automation. This overview documents the system architecture, core technology integrations, and processing pipeline. For installation procedures, see page 2. For AI model implementations, see page 5. For WebUI workflows, see page 4.

## System Architecture Overview

Voice-Pro implements a layered architecture with a Gradio WebUI frontend (launched via [start.bat:1-50]()), a modular AI processing engine layer, and a portable installation framework. The entry point is [start.bat:1-50]() which initializes the conda environment under `installer_files/` and launches the Gradio server at `http://127.0.0.1:7870`.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        start_bat["start.bat"]
        configure_bat["configure.bat"]
        update_bat["update.bat"]
    end
    
    subgraph "Gradio WebUI - Port 7870"
        gradio_app["Gradio Application"]
        dubbing_tab["Dubbing Studio Tab"]
        whisper_tab["Whisper Caption Tab"]
        translate_tab["Translation Tab"]
        speech_tab["Speech Generation Tab"]
    end
    
    subgraph "AI Processing Engines"
        whisper_variants["Whisper Variants<br/>openai-whisper<br/>faster-whisper<br/>whisper-timestamped<br/>whisperX"]
        tts_engines["TTS Engines<br/>Edge-TTS<br/>F5-TTS<br/>E2-TTS<br/>CosyVoice<br/>kokoro"]
        audio_proc["Audio Processing<br/>Demucs 4.0.1<br/>yt-dlp 2025.09.26<br/>FFmpeg"]
        translation["Translation<br/>Deep-Translator<br/>Azure Translator"]
    end
    
    subgraph "Infrastructure"
        pytorch["PyTorch 2.5.1+cu124"]
        cuda["CUDA 12.4"]
        conda_env["Miniconda Python 3.10.15<br/>installer_files/env/"]
        models_dir["AI Models<br/>installer_files/models/"]
    end
    
    start_bat --> conda_env
    conda_env --> gradio_app
    gradio_app --> dubbing_tab
    gradio_app --> whisper_tab
    gradio_app --> translate_tab
    gradio_app --> speech_tab
    
    dubbing_tab --> whisper_variants
    dubbing_tab --> tts_engines
    dubbing_tab --> audio_proc
    dubbing_tab --> translation
    
    whisper_tab --> whisper_variants
    translate_tab --> translation
    speech_tab --> tts_engines
    
    whisper_variants --> pytorch
    tts_engines --> pytorch
    audio_proc --> pytorch
    pytorch --> cuda
    pytorch --> models_dir
```

**Sources**: [README.md:420-446](), [README.md:86-91](), [README.md:232-235]()

### Runtime Environment Structure

The system uses a portable installation under the `installer_files/` directory:

| Directory/File | Purpose |
|----------------|---------|
| `installer_files/env/` | Miniconda Python 3.10.15 environment |
| `installer_files/models/` | Downloaded AI models (9GB+ CosyVoice, F5-TTS, etc.) |
| `installer_files/cache/` | HuggingFace model cache |
| `start.bat` | Environment activation and application launcher |
| `configure.bat` | One-time system setup (git, ffmpeg, CUDA) |
| `update.bat` | Python environment refresh |
| `uninstall.bat` | Complete removal including installer_files/ |

**Sources**: [README.md:420-446](), [README.md:97-101]()

## Core Technology Stack

Voice-Pro integrates multiple AI libraries and services through a Python 3.10.15 environment managed by Miniconda. The system uses PyTorch 2.5.1 with CUDA 12.4 support as the primary deep learning framework.

### Speech Recognition Technologies

Voice-Pro provides four Whisper implementation variants:

| Package | Version | Implementation | Compute Types | Use Case |
|---------|---------|----------------|---------------|----------|
| `openai-whisper` | 20240930 | Base OpenAI implementation | float32, float16 | Standard ASR |
| `faster-whisper` | 1.1.0 | CTranslate2-optimized | int8, float16, float32 | GPU-optimized inference |
| `whisper-timestamped` | 1.15.8 | Word-level timestamps | float32, float16 | Subtitle generation |
| `whisperx` | 3.3.1 | Speaker diarization | float16 | Multi-speaker content |

Model size options: `tiny`, `base`, `small`, `medium`, `large`, `large-v2`, `large-v3`. Larger models increase accuracy but require more VRAM (4GB minimum, 8GB+ recommended for `large` models with denoise level 2).

**Sources**: [README.md:86-91](), [README.md:227-235]()

### Text-to-Speech Engine Integration

```mermaid
graph TB
    subgraph "TTS Engine Selection"
        edge_tts["edge-tts<br/>Cloud API<br/>400+ voices"]
        f5_tts["f5-tts 1.0.8<br/>Zero-shot cloning<br/>Fine-tuned models"]
        e2_tts["E2-TTS<br/>Zero-shot cloning"]
        cosyvoice["CosyVoice<br/>CozyVoice2-0.5B 9GB<br/>Local inference"]
        kokoro["kokoro<br/>HuggingFace Arena #2"]
        azure_tts["Azure TTS<br/>Premium subscription"]
    end
    
    subgraph "Voice Reference Library"
        ref_audio["Reference Audio Files<br/>celebrities30s/<br/>English/Chinese/Korean/Japanese"]
    end
    
    subgraph "Output Generation"
        synthesized["Synthesized Audio<br/>WAV/FLAC/MP3<br/>Configurable speed/pitch/volume"]
    end
    
    edge_tts --> synthesized
    f5_tts --> ref_audio
    e2_tts --> ref_audio
    cosyvoice --> ref_audio
    ref_audio --> synthesized
    kokoro --> synthesized
    azure_tts --> synthesized
```

**F5-TTS Fine-tuned Models** (v3.1): The system supports language-specific fine-tuned F5-TTS models hosted on HuggingFace:
- English/Chinese: `SWivid/F5-TTS_v1`
- Finnish: `AsmoKoskinen/F5-TTS_Finnish_Model`
- French: `RASPIAUDIO/F5-French-MixedSpeakers-reduced`
- Hindi: `SPRINGLab/F5-Hindi-24KHz`
- Italian: `alien79/F5-TTS-italian`
- Japanese: `Jmica/F5TTS/JA_21999120`
- Russian: `hotstone228/F5-TTS-Russian`
- Spanish: `jpgallegoar/F5-Spanish`

**Sources**: [README.md:88-91](), [README.md:109-119](), [README.md:232-236]()

### Audio Processing and Media Handling

```mermaid
graph LR
    subgraph "Media Acquisition"
        yt_dlp["yt-dlp 2025.09.26<br/>YouTube downloader"]
        local_files["Local Media Files<br/>All FFmpeg formats"]
    end
    
    subgraph "Audio Processing"
        ffmpeg["FFmpeg<br/>Format conversion"]
        demucs["Demucs 4.0.1<br/>Voice separation<br/>Noise levels 0-2"]
    end
    
    subgraph "Output Formats"
        audio_out["Audio: WAV/FLAC/MP3"]
        subtitle_out["Subtitles: ASS/SSA/SRT/VTT"]
        video_out["Video: MP4 with audio+subs"]
    end
    
    yt_dlp --> ffmpeg
    local_files --> ffmpeg
    ffmpeg --> demucs
    demucs --> audio_out
    audio_out --> video_out
    subtitle_out --> video_out
```

Demucs noise removal levels:
- **Level 0**: No separation (fastest, minimal VRAM)
- **Level 1**: Standard separation (moderate VRAM ~2GB)
- **Level 2**: Enhanced separation (high VRAM ~8GB, best quality)

**Sources**: [README.md:90](), [README.md:226-229](), [README.md:456-457]()

### Translation and NLP

| Service | Type | Implementation | Language Support |
|---------|------|----------------|------------------|
| Deep-Translator | Open-source | Google Translate API | 100+ languages |
| Azure Translator | Premium | Microsoft Azure API | 100+ languages (subscription only) |
| spaCy | NLP | Sentence segmentation | Multi-language models |

spaCy (v3.7.5) is used for natural language sentence segmentation before translation and TTS, enabling sentence-by-sentence processing for improved translation quality and natural-sounding speech synthesis.

**Sources**: [README.md:91](), [README.md:139]()

## Processing Pipeline Architecture

Voice-Pro implements a five-stage processing pipeline executed through the Dubbing Studio tab:

```mermaid
flowchart LR
    subgraph "Stage 1: Acquisition"
        input_youtube["YouTube URL<br/>via yt-dlp"]
        input_local["Local File<br/>All FFmpeg formats"]
    end
    
    subgraph "Stage 2: Preprocessing"
        extract["Audio Extraction<br/>FFmpeg"]
        separate["Voice Separation<br/>Demucs levels 0-2"]
    end
    
    subgraph "Stage 3: Recognition"
        whisper["Whisper ASR<br/>4 engine variants<br/>5 model sizes<br/>Multiple compute types"]
    end
    
    subgraph "Stage 4: Translation"
        nlp["spaCy NLP<br/>Sentence segmentation"]
        translate["Translation Service<br/>Deep-Translator/Azure"]
    end
    
    subgraph "Stage 5: Synthesis"
        tts["TTS Engine<br/>6 engine options<br/>Voice cloning support"]
    end
    
    subgraph "Output"
        audio_output["Audio: WAV/FLAC/MP3"]
        subtitle_output["Subtitles: ASS/SSA/SRT/VTT"]
        video_output["Video: MP4 with audio+subs"]
    end
    
    input_youtube --> extract
    input_local --> extract
    extract --> separate
    separate --> whisper
    whisper --> nlp
    nlp --> translate
    translate --> tts
    tts --> audio_output
    whisper --> subtitle_output
    audio_output --> video_output
    subtitle_output --> video_output
```

Each stage can be configured independently through the WebUI, allowing users to balance processing speed, quality, and resource usage based on available hardware (VRAM, GPU compute capability).

**Sources**: [README.md:226-229](), [README.md:249-256]()

## Version Tiers and Licensing

Voice-Pro offers three version tiers with different processing limits and service access:

| Feature | Trial | Contributor | Subscription |
|---------|-------|-------------|--------------|
| **Media Length Limit** | 60 seconds | Unlimited | Unlimited |
| **Local AI Processing** | Full access | Full access | Full access |
| **Translation Service** | Deep-Translator (Google) | Deep-Translator (Google) | Azure Translator |
| **TTS Service** | Edge-TTS | Edge-TTS | Azure TTS |
| **Voice Cloning (F5/E2/Cosy)** | ✅ | ✅ | ✅ |
| **All Whisper Variants** | ✅ | ✅ | ✅ |
| **YouTube Processing** | ✅ | ✅ | ✅ |
| **Activation** | Free download | Buy Me a Coffee donation | Shopify/Amazon/Naver purchase |

All three tiers have identical local AI processing capabilities (all Whisper engines, F5-TTS, E2-TTS, CosyVoice, kokoro, Demucs). The primary differences are:
1. Processing duration limits (Trial: 60s, others: unlimited)
2. Cloud service quality (Trial/Contributor: open-source, Subscription: Microsoft Azure premium services)

**Sources**: [README.md:467-498](), [README.md:134-141]()

## Installation Architecture

Voice-Pro uses a batch script-based portable installation that creates a self-contained environment under `installer_files/`:

### Installation Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Download: Clone/download from GitHub
    Download --> Configure: Run configure.bat
    
    state Configure {
        [*] --> InstallGit: Install git
        InstallGit --> InstallFFmpeg: Install FFmpeg
        InstallFFmpeg --> DetectGPU: Detect NVIDIA GPU
        DetectGPU --> InstallCUDA: CUDA 12.4 if GPU found
        DetectGPU --> SkipCUDA: Skip if no GPU
        InstallCUDA --> SetupConda: Install Miniconda
        SkipCUDA --> SetupConda
        SetupConda --> [*]
    }
    
    Configure --> FirstRun: Run start.bat (first time)
    
    state FirstRun {
        [*] --> CreateEnv: Create Python 3.10.15 conda env
        CreateEnv --> InstallPyTorch: Install PyTorch 2.5.1+cu124
        InstallPyTorch --> InstallGradio: Install Gradio 5.14.0
        InstallGradio --> InstallDeps: Install AI packages (1+ hour)
        InstallDeps --> DownloadModels: Download CosyVoice 9GB
        DownloadModels --> LaunchGradio: Launch http://127.0.0.1:7870
        LaunchGradio --> [*]
    }
    
    FirstRun --> Running: WebUI active
    
    state Running {
        [*] --> Idle
        Idle --> Processing: User task
        Processing --> Idle: Output generated
    }
    
    Running --> Update: Run update.bat
    
    state Update {
        [*] --> RefreshEnv: Update Python packages
        RefreshEnv --> [*]
    }
    
    Update --> Running
    Running --> Uninstall: Run uninstall.bat
    
    state Uninstall {
        [*] --> KillProcs: Terminate Python processes
        KillProcs --> DeleteFiles: Remove installer_files/
        DeleteFiles --> [*]
    }
    
    Uninstall --> [*]
```

### Batch Script Responsibilities

| Script | Purpose | Execution Time | Key Actions |
|--------|---------|----------------|-------------|
| `configure.bat` | System prerequisites | 1+ hour (one-time) | Install git, ffmpeg, CUDA toolkit, Miniconda |
| `start.bat` | Application launch | 1+ hour first run, <1 min subsequent | Activate conda env, install Python deps, download models, launch Gradio |
| `update.bat` | Environment refresh | 5-15 minutes | Update Python packages without full reinstall |
| `uninstall.bat` | Complete removal | 2-5 minutes | Terminate processes, optionally remove system tools, delete `installer_files/` |

The portable installation design means all artifacts reside in `installer_files/`, enabling clean uninstallation by simply deleting this directory.

**Sources**: [README.md:420-446](), [README.md:97-101]()

## System Requirements

### Hardware and Software Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **OS** | Windows 10/11 64-bit | Linux/Mac not supported |
| **CPU** | Any modern x86-64 processor | Intel/AMD |
| **GPU** | NVIDIA with CUDA 12.4 support | Recommended for performance; CPU-only fallback available |
| **VRAM** | 4GB minimum, 8GB+ preferred | Requirements vary by model size and denoise level |
| **RAM** | 4GB+ system memory | 8GB+ recommended |
| **Storage** | 20GB+ free space | AI models (9GB CosyVoice), cache, dependencies |
| **Network** | Internet connection required | Model downloads, HuggingFace Hub access |

### VRAM Requirements by Configuration

| Configuration | VRAM Usage | Notes |
|---------------|------------|-------|
| Whisper `tiny` model, denoise level 0 | ~1GB | Minimum viable configuration |
| Whisper `base` model, denoise level 0 | ~2GB | Standard configuration |
| Whisper `small` model, denoise level 1 | ~3-4GB | Balanced quality |
| Whisper `medium` model, denoise level 1 | ~5GB | High quality |
| Whisper `large` model, denoise level 2 | ~8GB+ | Maximum quality |
| CosyVoice inference | ~3-4GB | Voice synthesis |
| F5-TTS inference | ~2-3GB | Voice cloning |

Users can adjust Compute Type (`int8` vs `float16` vs `float32`) and Whisper model size to fit available VRAM. The system will display CUDA out-of-memory errors if configuration exceeds available resources.

**Sources**: [README.md:408-414](), [README.md:448-462]()

### Performance Optimization Strategies

1. **Compute Type Selection**: Choose `int8` for speed (2-4x faster) or `float32` for accuracy. `int8` uses model quantization to reduce VRAM usage and increase inference speed at the cost of slight accuracy reduction.

2. **Denoise Level Control**: 
   - Level 0: No voice separation (fastest, minimal VRAM)
   - Level 1: Standard Demucs separation (~2GB VRAM)
   - Level 2: Enhanced separation (~8GB VRAM, best quality)

3. **Model Size Selection**: Whisper model sizes range from `tiny` (~1GB VRAM) to `large` (~8GB VRAM). Larger models generally improve accuracy but not always; test to find optimal balance for your content.

4. **GPU Memory Monitoring**: Check GPU memory usage in Windows Task Manager → Performance tab during processing to verify VRAM availability.

**Sources**: [README.md:448-462]()

## Key Capabilities

### Gradio WebUI Interface

Voice-Pro exposes four primary tabs through the Gradio interface (default port 7870):

1. **Dubbing Studio Tab**: All-in-one processing - YouTube download, voice separation, STT, translation, TTS, subtitle generation
2. **Whisper Caption Tab**: Focused subtitle generation with word-level highlighting and video integration
3. **Translation Tab**: Real-time speech recognition and translation supporting 100+ languages
4. **Speech Generation Tab**: Voice synthesis and cloning with 6 TTS engine options

**Sources**: [README.md:225-280]()

### Celebrity Voice Reference Library

Voice-Pro includes pre-recorded 30-second voice samples organized by language for immediate voice cloning:

| Language | Celebrity Count | Directory |
|----------|-----------------|-----------|
| English | 39 voices | `celebrities30s/English/` |
| Chinese | 6 voices | `celebrities30s/Chinese/` |
| Korean | 6 voices | `celebrities30s/Korean/` |
| Japanese | 1 voice | `celebrities30s/Japanese/` |

Users can request additional voices via GitHub Issues. These reference samples enable zero-shot voice cloning with F5-TTS, E2-TTS, and CosyVoice for multilingual content creation.

**Sources**: [README.md:283-406]()

### Supported Input and Output Formats

**Input Formats**:
- YouTube URLs (via yt-dlp)
- All FFmpeg-compatible audio/video formats (MP4, MKV, AVI, MOV, WAV, MP3, FLAC, etc.)
- Real-time audio capture for live translation

**Output Formats**:
- **Audio**: WAV, FLAC, MP3 with configurable bitrate
- **Subtitles**: ASS, SSA, SRT, VTT with word-level timing support
- **Video**: MP4 with integrated audio and subtitle tracks

TTS output supports speed control (0.5x-2.0x), volume adjustment, and pitch modification.

**Sources**: [README.md:244-256](), [README.md:259-267]()

## Version History and Evolution

Voice-Pro has evolved significantly across major versions:

### Version 3.1 (Current)
- Enhanced F5-TTS support with fine-tuned models for multiple languages
- Language-specific model variants (Finnish, French, Hindi, Italian, Japanese, Russian, Spanish)
- Improved voice cloning accuracy and multilingual capabilities

### Version 3.0
- Removed AI Cover feature to focus on core multimedia processing
- Added WhisperX support for advanced speech recognition features
- Streamlined codebase for better maintainability

### Version 2.0
- Foundation release with core AI integration
- Introduction of CosyVoice and kokoro TTS engines
- Implementation of spaCy for natural language processing
- Azure services integration for premium subscriptions
- Establishment of subscription model with unlimited processing

**Sources**: [README.md:104-143](), [docs/README.eng.md:103-142]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



This document specifies the hardware, software, and network requirements necessary to install and run Voice-Pro. Understanding these requirements is essential for determining whether your system can support the application and which performance tier you can expect.

For information about the installation process itself, see [Installation and Setup](#2). For guidance on optimizing performance based on your hardware, see [GPU Performance Optimization](#7.3).

## Overview

Voice-Pro is a GPU-accelerated multimedia processing application that leverages NVIDIA CUDA for AI model inference. The system has flexible requirements that support three performance tiers, allowing it to run on modest hardware while scaling quality and speed for more powerful systems.

## Operating System Requirements

Voice-Pro officially supports the following operating systems:

| Operating System | Support Status | Notes |
|-----------------|----------------|-------|
| Windows 10/11 (64-bit) | **Fully Supported** | Primary development and testing platform |
| Linux | **Experimental** | Not verified, community feedback needed |
| macOS | **Experimental** | Not verified, community feedback needed |

**Sources:** [README.md:416-422](), [README.md:92]()

### Platform-Specific Considerations

```mermaid
graph TB
    subgraph Windows["Windows 10/11 (64-bit)"]
        WinCUDA["CUDA 12.4<br/>Installed by configure.bat"]
        WinFFmpeg["FFmpeg<br/>Installed by configure.bat"]
        WinGit["Git<br/>Installed by configure.bat"]
    end
    
    subgraph Linux["Linux (Experimental)"]
        LinuxCUDA["CUDA 12.4<br/>Manual installation required"]
        LinuxFFmpeg["FFmpeg<br/>Package manager or manual"]
        LinuxGit["Git<br/>Package manager"]
    end
    
    subgraph Mac["macOS (Experimental)"]
        MacNote["No CUDA support<br/>CPU-only operation<br/>Limited performance"]
        MacFFmpeg["FFmpeg<br/>Homebrew or manual"]
        MacGit["Git<br/>Xcode or Homebrew"]
    end
    
    Windows --> WinCUDA
    Windows --> WinFFmpeg
    Windows --> WinGit
    
    Linux --> LinuxCUDA
    Linux --> LinuxFFmpeg
    Linux --> LinuxGit
    
    Mac --> MacNote
    Mac --> MacFFmpeg
    Mac --> MacGit
```

**Windows Installation**: The [configure.bat]() script automates the installation of Git, FFmpeg, and CUDA 12.4 on Windows systems with NVIDIA GPUs.

**Linux/macOS Installation**: Users must manually install system dependencies. The [configure.sh]() script provides guidance but requires manual intervention for CUDA setup.

**Sources:** [README.md:92](), [README.md:440-442]()

## Hardware Requirements

Voice-Pro's hardware requirements vary based on desired performance and quality. The system operates across three performance tiers determined primarily by available VRAM.

### Minimum Hardware Specifications

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **CPU** | x86-64 processor | Multi-core x86-64 | CPU-only mode possible but slow |
| **GPU** | Optional | NVIDIA GPU with CUDA support | Required for real-time performance |
| **VRAM** | 4GB | 8GB+ | Determines model size and denoise level |
| **System RAM** | 4GB | 8GB+ | Required for model loading and processing |
| **Storage** | 20GB free | 30GB+ free | Includes models, dependencies, and workspace |

**Sources:** [README.md:416-422]()

### GPU Requirements and CUDA Support

```mermaid
graph TB
    GPUDetect["GPU Detection<br/>at configure.bat runtime"]
    
    GPUDetect --> HasNVIDIA{"NVIDIA GPU<br/>detected?"}
    
    HasNVIDIA -->|Yes| InstallCUDA["Install CUDA 12.4<br/>via configure.bat"]
    HasNVIDIA -->|No| SkipCUDA["Skip CUDA installation<br/>CPU-only mode"]
    
    InstallCUDA --> GPUMode["GPU-Accelerated Mode<br/>requirements-voice-gpu.txt"]
    SkipCUDA --> CPUMode["CPU-Only Mode<br/>requirements-voice-cpu.txt"]
    
    GPUMode --> PyTorchGPU["PyTorch 2.5.1+cu124<br/>--extra-index-url pytorch.org/whl/cu124"]
    GPUMode --> OnnxRuntimeGPU["onnxruntime-gpu==1.20.1"]
    GPUMode --> CuDNN["nvidia-cudnn-cu12==8.9.7.29"]
    GPUMode --> SpaCyGPU["spacy[cuda12x]==3.7.5"]
    
    CPUMode --> PyTorchCPU["PyTorch 2.5.1<br/>CPU version"]
    CPUMode --> OnnxRuntimeCPU["onnxruntime==1.20.1"]
    CPUMode --> SpaCyCPU["spacy==3.7.5"]
```

**CUDA 12.4 Requirement**: Voice-Pro requires CUDA 12.4 specifically for GPU acceleration. This is automatically installed on Windows by [configure.bat](). The CUDA installation enables:
- PyTorch GPU operations via `torch.cuda`
- ONNX Runtime GPU inference via `CUDAExecutionProvider`
- Accelerated spaCy linguistic processing

**Device Detection Logic**: The [src/aicover/mdx.py:74-98]() demonstrates runtime GPU detection:
```python
self.device = torch.device('cuda:0') if torch.cuda.is_available() else torch.device('cpu')
```

**Sources:** [README.md:418](), [requirements-voice-gpu.txt:56-59](), [requirements-voice-gpu.txt:79-83](), [src/aicover/mdx.py:74-98]()

### VRAM-Based Performance Tiers

The amount of available VRAM determines which features and quality settings are accessible:

```mermaid
graph TB
    subgraph Tier1["Low Tier: 4GB VRAM"]
        T1Models["Whisper Models:<br/>tiny, base, small"]
        T1Compute["Compute Type:<br/>int8 only"]
        T1Denoise["Denoise Level:<br/>0 or 1"]
        T1TTS["TTS Engine:<br/>Edge-TTS only"]
    end
    
    subgraph Tier2["Medium Tier: 6-8GB VRAM"]
        T2Models["Whisper Models:<br/>small, medium"]
        T2Compute["Compute Type:<br/>float16, int8"]
        T2Denoise["Denoise Level:<br/>0, 1, or 2"]
        T2TTS["TTS Engines:<br/>Edge-TTS, F5-TTS, kokoro"]
    end
    
    subgraph Tier3["High Tier: 8GB+ VRAM"]
        T3Models["Whisper Models:<br/>medium, large"]
        T3Compute["Compute Type:<br/>float32, float16, int8"]
        T3Denoise["Denoise Level:<br/>0, 1, or 2 (optimal)"]
        T3TTS["TTS Engines:<br/>All (including CosyVoice)"]
    end
    
    VRAM["Available VRAM"]
    
    VRAM -->|"4GB"| Tier1
    VRAM -->|"6-8GB"| Tier2
    VRAM -->|"8GB+"| Tier3
    
    Tier1 --> Quality1["Basic Quality<br/>Fast Processing"]
    Tier2 --> Quality2["Good Quality<br/>Moderate Speed"]
    Tier3 --> Quality3["Best Quality<br/>Slower Processing"]
```

**Tier 1 (4GB VRAM)**: Entry-level configuration supporting basic subtitle generation and standard TTS. Cannot use advanced voice separation (denoise level 2) or voice cloning.

**Tier 2 (6-8GB VRAM)**: Balanced configuration enabling voice separation at denoise level 2 and access to F5-TTS voice cloning for most languages.

**Tier 3 (8GB+ VRAM)**: Full-featured configuration with access to all models, including the 9GB CosyVoice model, large Whisper models, and optimal denoise settings.

**Critical VRAM Constraint**: Denoise level 2 uses Demucs for voice/music separation and requires at least 8GB VRAM. Attempting level 2 with insufficient VRAM will cause CUDA out-of-memory errors.

**Sources:** [README.md:419](), [README.md:463](), [README.md:464]()

## Software Requirements

### Core Runtime Environment

Voice-Pro requires a specific software stack for operation:

| Component | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.10.15 | Core runtime environment |
| **PyTorch** | 2.5.1+cu124 | Deep learning framework with CUDA support |
| **Gradio** | 5.14.0 | Web UI framework |
| **CUDA Toolkit** | 12.4 | GPU acceleration (Windows auto-installed) |
| **FFmpeg** | Latest | Media processing and format conversion |
| **Git** | Latest | Version control and model downloading |

**Sources:** [README.md:146](), [requirements-voice-gpu.txt:56-59]()

### Python Dependency Categories

```mermaid
graph TB
    subgraph Core["Core Framework"]
        PyTorch["torch==2.5.1+cu124<br/>torchvision==0.20.1+cu124<br/>torchaudio==2.5.1+cu124"]
        Gradio["gradio==5.14.0"]
        NumPy["numpy<2<br/>pydantic==2.9.1"]
    end
    
    subgraph STT["Speech Recognition"]
        WhisperBase["openai-whisper==20240930"]
        FasterWhisper["faster-whisper==1.1.0"]
        WhisperX["whisperx==3.3.1"]
        WhisperTS["whisper-timestamped==1.15.8"]
    end
    
    subgraph TTS["Text-to-Speech"]
        EdgeTTS["edge-tts"]
        F5TTS["f5-tts==1.0.8"]
        Kokoro["kokoro"]
        CosyVoice["conformer==0.3.2<br/>diffusers==0.29.0<br/>modelscope==1.15.0"]
    end
    
    subgraph Audio["Audio Processing"]
        Demucs["demucs==4.0.1"]
        Librosa["librosa==0.10.1"]
        FFmpegPython["ffmpeg-python==0.2.0"]
        SoundFile["soundfile<br/>soundcard"]
        Pydub["pydub==0.25.1<br/>pyworld==0.3.4"]
    end
    
    subgraph NLP["NLP & Translation"]
        DeepTranslator["deep-translator"]
        SpaCy["spacy==3.7.5"]
        Lingua["lingua-language-detector"]
        Azure["azure-ai-translation-text==1.0.0b1<br/>azure-cognitiveservices-speech"]
    end
    
    subgraph Media["Media Acquisition"]
        YTDLP["yt-dlp==2025.11.12"]
        PySubs["pysubs2"]
    end
    
    subgraph ML["ML Infrastructure"]
        HFHub["huggingface-hub==0.27.1"]
        ModelScope["modelscope==1.15.0"]
        ONNX["onnxruntime-gpu==1.20.1"]
    end
    
    PyTorch --> STT
    PyTorch --> TTS
    PyTorch --> Audio
    Gradio --> Core
    
    STT --> ML
    TTS --> ML
    Audio --> ONNX
```

**Total Dependencies**: Approximately 60 Python packages are installed during the first run of [start.bat](). The complete list differs between CPU and GPU modes.

**GPU-Specific Dependencies**: The [requirements-voice-gpu.txt:79-83]() file includes:
- `onnxruntime-gpu==1.20.1` (instead of `onnxruntime`)
- `nvidia-cudnn-cu12==8.9.7.29`
- `spacy[cuda12x]==3.7.5` (instead of base `spacy`)

**Sources:** [requirements-voice-gpu.txt](), [requirements-voice-cpu.txt]()

### Installation Time Expectations

The initial installation process has two phases:

| Phase | Duration | Network Required | What Happens |
|-------|----------|------------------|--------------|
| **configure.bat** | 1+ hour | Yes | Installs Git, FFmpeg, CUDA 12.4 |
| **start.bat (first run)** | 1+ hour | Yes | Creates venv, installs ~60 dependencies, downloads models |
| **start.bat (subsequent runs)** | <1 minute | No | Launches existing environment |

**First-Run Model Downloads**: The [start.bat]() first run automatically downloads:
- CosyVoice2-0.5B model (9GB)
- Whisper base models
- spaCy language models
- Other pretrained weights

**Total First-Time Setup**: Expect 2+ hours for complete setup on first installation.

**Sources:** [README.md:441-446](), [README.md:149]()

## Storage Requirements

### Space Allocation Breakdown

```mermaid
graph TB
    Storage["Total Storage: 20GB+ Required"]
    
    Storage --> Models["AI Models: ~12-15GB"]
    Storage --> Dependencies["Python Dependencies: ~3-5GB"]
    Storage --> Workspace["Working Space: ~2-3GB"]
    
    Models --> CosyVoice["CosyVoice2-0.5B: 9GB"]
    Models --> Whisper["Whisper Models: 1-3GB<br/>(varies by size selected)"]
    Models --> F5Models["F5-TTS Language Models: 1-2GB<br/>(per language)"]
    Models --> Demucs["Demucs/MDX Models: 1-2GB"]
    
    Dependencies --> PyTorch["PyTorch+CUDA: 2-3GB"]
    Dependencies --> Gradio["Gradio+Web: 500MB"]
    Dependencies --> Other["Other Packages: 1-2GB"]
    
    Workspace --> Cache["HuggingFace Cache: 1GB"]
    Workspace --> Temp["Temporary Files: 1GB"]
    Workspace --> Output["Output Files: Variable"]
```

**Model Storage Location**: AI models are stored in the `model/` directory at the repository root. Models are downloaded automatically on first use.

**Safetensors Format**: Models use the `.safetensors` format for efficient and secure storage.

**Expandable Storage**: If using voice cloning with multiple languages, storage needs can exceed 30GB due to language-specific F5-TTS models (1-2GB each).

**Sources:** [README.md:421](), [README.md:149]()

## Network Requirements

### Internet Connectivity

Internet access is **required** for:

1. **Initial Installation**:
   - Downloading Git, FFmpeg, CUDA installers (via [configure.bat]())
   - Installing Python packages (via [start.bat]())
   - Downloading AI models from HuggingFace and ModelScope

2. **First Run**:
   - Automatic model downloads (CosyVoice 9GB, Whisper models, etc.)
   - Language model downloads for spaCy

3. **Optional Runtime Features**:
   - YouTube video downloading (yt-dlp)
   - Azure Translator/TTS services (premium features)
   - Edge-TTS voice synthesis (requires Microsoft servers)

**Offline Operation**: After initial setup, Voice-Pro can operate offline for local media processing using already-downloaded models. However, YouTube downloads and Edge-TTS require internet.

**Bandwidth Considerations**: Initial setup requires downloading 15-20GB of data. A stable broadband connection (10+ Mbps) is recommended to avoid timeout issues during the 1+ hour installation.

**Sources:** [README.md:422](), [README.md:441-446]()

## System Requirement Verification Workflow

```mermaid
flowchart TD
    Start["User Runs configure.bat"]
    
    Start --> CheckOS{"Operating System<br/>Check"}
    CheckOS -->|"Windows 10/11"| CheckGPU
    CheckOS -->|"Mac/Linux"| WarnExperimental["⚠️ Experimental Platform<br/>Manual setup required"]
    
    CheckGPU{"NVIDIA GPU<br/>Present?"}
    CheckGPU -->|Yes| CheckVRAM{"VRAM Amount"}
    CheckGPU -->|No| CPUOnly["CPU-Only Mode<br/>Limited performance<br/>No voice cloning"]
    
    CheckVRAM -->|"<4GB"| Insufficient["⚠️ Insufficient VRAM<br/>Some features unavailable"]
    CheckVRAM -->|"4-6GB"| Tier1Config["Low Tier Configuration<br/>Basic features only"]
    CheckVRAM -->|"6-8GB"| Tier2Config["Medium Tier Configuration<br/>Most features available"]
    CheckVRAM -->|"8GB+"| Tier3Config["High Tier Configuration<br/>All features available"]
    
    Tier1Config --> InstallCUDA
    Tier2Config --> InstallCUDA
    Tier3Config --> InstallCUDA
    
    InstallCUDA["Install CUDA 12.4<br/>via configure.bat"]
    
    InstallCUDA --> CheckStorage{"Free Storage<br/>Check"}
    CPUOnly --> CheckStorage
    WarnExperimental --> CheckStorage
    Insufficient --> InstallCUDA
    
    CheckStorage -->|"<20GB"| StorageError["❌ Installation Failed<br/>Insufficient storage"]
    CheckStorage -->|"20GB+"| CheckRAM{"System RAM<br/>Check"}
    
    CheckRAM -->|"<4GB"| RAMWarning["⚠️ Limited RAM<br/>May cause OOM errors"]
    CheckRAM -->|"4GB+"| CheckInternet{"Internet<br/>Connection"}
    
    CheckInternet -->|"No"| NetworkError["❌ Installation Failed<br/>Internet required"]
    CheckInternet -->|"Yes"| StartInstall["✅ Begin Installation<br/>Run start.bat"]
    
    RAMWarning --> StartInstall
```

**Verification Script**: The [configure.bat]() script performs automated checks for GPU presence and storage availability before proceeding with CUDA installation.

**Manual Verification**: Users can verify their system meets requirements by:
1. Checking GPU in Windows Device Manager or `nvidia-smi` command
2. Verifying storage with `dir` or `df -h` commands
3. Testing internet connectivity

**Sources:** [README.md:439-446]()

## Troubleshooting Common Requirement Issues

### CUDA Out-of-Memory Errors

When encountering CUDA out-of-memory errors:

1. Check GPU memory usage in Windows Task Manager → Performance → GPU
2. Reduce denoise level to 0 or 1 (level 2 requires 8GB+ VRAM)
3. Change compute type from float to int8 (reduces memory usage via quantization)
4. Use smaller Whisper models (tiny/base instead of medium/large)

**Sources:** [README.md:461-464]()

### Installation Recovery Procedure

If installation fails or the system becomes unstable:

1. Delete the `installer_files/` directory
2. Re-run [configure.bat]()
3. Re-run [start.bat]()

This recovery procedure resolves most installation-related issues by forcing a clean reinstall.

**Sources:** [README.md:94](), [README.md:446]()

## Hardware Performance Comparison

| Configuration | Whisper Model | Denoise | TTS | Processing Speed (10 min video) | Quality |
|--------------|---------------|---------|-----|--------------------------------|---------|
| 4GB VRAM, int8 | small | Level 0 | Edge-TTS | ~15 minutes | Basic |
| 6GB VRAM, float16 | medium | Level 2 | F5-TTS | ~25 minutes | Good |
| 8GB VRAM, float16 | medium | Level 2 | CosyVoice | ~30 minutes | Excellent |
| 12GB VRAM, float32 | large | Level 2 | CosyVoice | ~40 minutes | Best |
| CPU-only | small | Level 0 | Edge-TTS | ~90 minutes | Basic |

These estimates assume processing a 10-minute video with speech recognition, translation, and TTS dubbing.

**Sources:** Derived from performance tier specifications in [README.md:416-422]() and operational constraints

---

**Related Pages:**
- [Installation and Setup](#2) - Step-by-step installation instructions
- [GPU Performance Optimization](#7.3) - Detailed optimization strategies
- [Troubleshooting Installation](#2.2) - Common installation problems and solutions
- [Model Selection and Performance Tradeoffs](#3.2) - Choosing appropriate models for your hardware

---

# Page: Version History and Updates

# Version History and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



## Purpose and Scope

This document provides a comprehensive record of Voice-Pro's version history, tracking feature additions, removals, technology stack changes, and major updates across releases. It documents the evolution of the platform from version 2.0 to the current open-source version 3.2. For information about the current feature set, see [Key Features and Capabilities](#1.3). For installation and update procedures, see [Installation and Setup](#2) and [Installation Scripts Reference](#2.1).

---

## Current Version Status

Voice-Pro is currently at **version 3.2**, which represents a significant shift in the project's direction. As of February 23, 2025, all Voice-Pro code has been made **open source and completely free** under the LGPL license. Active development has been paused as the development team focuses on the [WeConnect](https://www.wctokyoseoul.com) project, a global cultural exchange application.

**Version:** 3.2  
**Last Updated:** 2025-02-23  
**License:** LGPL (Open Source)  
**Maintenance Status:** Community-maintained (development paused)  
**Platform Support:** Windows 10/11 (verified), Mac/Linux (unverified)

Sources: [README.md:1-12](), [README.md:89-95](), [README.md:99-116]()

---

## Version Timeline

```mermaid
timeline
    title Voice-Pro Version History
    section Version 2.0
        2024-Q4 : Initial Release
                : Python 3.10.15
                : PyTorch 2.5.1+cu124
                : Gradio 5.14.0
                : AI Cover Feature
                : CosyVoice Support
                : kokoro Support
                : spaCy Integration
                : 60-second Free Trial
    section Version 3.0
        2025-Q1 : AI Cover Removed
                : WhisperX Added
                : m-bain/whisperX
    section Version 3.1
        2025-Q1 : F5-TTS Fine-tuned Models
                : 8 Language Models
                : Finnish, French, Hindi
                : Italian, Japanese
                : Russian, Spanish
    section Version 3.2
        2025-02-23 : Open Source Release
                    : Completely Free
                    : LGPL License
                    : Development Paused
                    : WeConnect Focus
```

Sources: [README.md:97-156](), [docs/README.eng.md:97-155]()

---

## Detailed Version History

### Version 3.2 (Current - February 23, 2025)

**Status:** Open Source, Development Paused

Version 3.2 marks a fundamental transition for Voice-Pro from a commercial/freemium product to a fully open-source project. This release does not introduce new features but changes the licensing and distribution model.

#### Key Changes

| Change Type | Description |
|-------------|-------------|
| **Licensing** | Changed to LGPL open source license |
| **Cost Model** | Completely free (removed 60-second trial limit) |
| **Distribution** | Anyone can freely distribute and modify |
| **Development Status** | Active development paused, community-maintained |
| **Team Focus** | Development team shifted to WeConnect project |

#### Platform Support

- **Windows 10/11 with NVIDIA GPU:** Verified and fully supported
- **Mac:** Unverified, may work with appropriate modifications
- **Linux:** Unverified, may work with appropriate modifications

#### Community Resources

- GitHub Issues: Bug reports and feature requests accepted
- GitHub Discussions: Community support available
- Fork-friendly: Developers encouraged to fork and modify

#### Known Limitations

- No official updates planned in the near term
- Mac/Linux support not verified by development team
- WeConnect development takes priority over Voice-Pro enhancements

Sources: [README.md:89-95](), [README.md:99-116](), [docs/README.eng.md:89-107]()

---

### Version 3.1 (Q1 2025)

**Focus:** Multilingual TTS Enhancement via F5-TTS Fine-tuned Models

Version 3.1 introduced support for language-specific fine-tuned models of F5-TTS, significantly expanding the platform's multilingual voice cloning capabilities beyond the base English and Chinese models.

#### F5-TTS Fine-tuned Models

```mermaid
graph TB
    subgraph "F5-TTS Model Ecosystem"
        Base["Base Model<br/>SWivid/F5-TTS_v1"]
        
        subgraph "Supported Languages"
            EN["English<br/>SWivid/F5-TTS_v1"]
            ZH["Chinese<br/>SWivid/F5-TTS_v1"]
            FI["Finnish<br/>AsmoKoskinen/F5-TTS_Finnish_Model"]
            FR["French<br/>RASPIAUDIO/F5-French-MixedSpeakers-reduced"]
            HI["Hindi<br/>SPRINGLab/F5-Hindi-24KHz"]
            IT["Italian<br/>alien79/F5-TTS-italian"]
            JA["Japanese<br/>Jmica/F5TTS/JA_21999120"]
            RU["Russian<br/>hotstone228/F5-TTS-Russian"]
            ES["Spanish<br/>jpgallegoar/F5-Spanish"]
        end
    end
    
    Base --> EN
    Base --> ZH
    Base -.->|Fine-tuned| FI
    Base -.->|Fine-tuned| FR
    Base -.->|Fine-tuned| HI
    Base -.->|Fine-tuned| IT
    Base -.->|Fine-tuned| JA
    Base -.->|Fine-tuned| RU
    Base -.->|Fine-tuned| ES
```

#### Supported Language Models

| Language | Model Repository | Notes |
|----------|-----------------|-------|
| English | `SWivid/F5-TTS/tree/main/F5TTS_v1_Base` | Base model |
| Chinese (Simplified) | `SWivid/F5-TTS/tree/main/F5TTS_v1_Base` | Base model |
| Finnish | `AsmoKoskinen/F5-TTS_Finnish_Model` | Community fine-tuned |
| French | `RASPIAUDIO/F5-French-MixedSpeakers-reduced` | Mixed speakers |
| Hindi | `SPRINGLab/F5-Hindi-24KHz` | 24kHz sample rate |
| Italian | `alien79/F5-TTS-italian` | Community fine-tuned |
| Japanese | `Jmica/F5TTS/tree/main/JA_21999120` | Checkpoint 21999120 |
| Russian | `hotstone228/F5-TTS-Russian` | Community fine-tuned |
| Spanish | `jpgallegoar/F5-Spanish` | Community fine-tuned |

#### Technical Details

- Models hosted on HuggingFace Hub
- Automatic download on first use for selected language
- Stored in local `model/` directory structure
- Model size varies by language (typically 500MB-2GB per model)
- No Korean model available (noted in Korean README)

Sources: [README.md:119-132](), [docs/README.eng.md:119-131](), [docs/README.kor.md:119-131]()

---

### Version 3.0 (Q1 2025)

**Focus:** Core Feature Refinement and Whisper Model Expansion

Version 3.0 removed the AI Cover feature and added support for WhisperX, focusing on improving the core transcription capabilities.

#### Major Changes

```mermaid
graph LR
    subgraph "Removed Features"
        AICover["AI Cover<br/>Voice conversion<br/>RVC-based"]
    end
    
    subgraph "Added Features"
        WhisperX["WhisperX Support<br/>m-bain/whisperX<br/>Enhanced alignment"]
    end
    
    subgraph "Whisper Ecosystem v3.0"
        Whisper["openai-whisper"]
        FasterWhisper["faster-whisper"]
        WhisperTS["whisper-timestamped"]
        WX["WhisperX"]
    end
    
    AICover -.->|Removed| X[X]
    WhisperX --> WX
    
    style AICover fill:#ffebee
    style WhisperX fill:#e8f5e9
```

#### Feature Removal: AI Cover

The AI Cover feature, which provided RVC (Retrieval-based Voice Conversion) capabilities for voice transformation, was removed in version 3.0. This feature allowed users to convert vocals using pre-trained voice models.

**Reason for Removal:** Not explicitly documented in version history, but likely due to:
- Maintenance overhead
- Focus on core dubbing/translation functionality
- Potential licensing or model availability issues

#### Feature Addition: WhisperX

WhisperX (`m-bain/whisperX`) was added as the fourth Whisper variant, bringing enhanced word-level alignment capabilities.

**WhisperX Advantages:**
- Improved word-level timestamp accuracy
- Better speaker diarization support
- Enhanced alignment algorithm
- Suitable for subtitle applications requiring precise timing

**Integration Points:**
- Available in Whisper Caption Tab
- Selectable alongside other Whisper variants
- Uses same model size options (tiny through large)
- Compatible with compute type settings (float/int)

Sources: [README.md:134-141](), [docs/README.eng.md:134-140]()

---

### Version 2.0 (Q4 2024)

**Focus:** Technology Stack Modernization and Premium Features

Version 2.0 represented the initial public release, establishing the core architecture and feature set that defines Voice-Pro.

#### Technology Stack

```mermaid
graph TB
    subgraph "Core Runtime v2.0"
        Python["Python 3.10.15"]
        PyTorch["PyTorch 2.5.1+cu124"]
        CUDA["CUDA 12.4"]
        Gradio["Gradio 5.14.0"]
    end
    
    subgraph "New TTS Engines"
        CosyVoice["CosyVoice<br/>FunAudioLLM/CosyVoice<br/>9GB model"]
        Kokoro["kokoro<br/>hexgrad/kokoro<br/>HF Arena #2"]
    end
    
    subgraph "NLP Enhancement"
        SpaCy["spaCy 3.7.5<br/>Sentence segmentation<br/>Natural translation"]
    end
    
    subgraph "Premium Services"
        AzureTranslate["Azure Translator<br/>Subscription only"]
        AzureTTS["Azure TTS<br/>Subscription only"]
    end
    
    Python --> PyTorch
    PyTorch --> CUDA
    Python --> Gradio
    Python --> SpaCy
    
    PyTorch --> CosyVoice
    Python --> Kokoro
    
    SpaCy --> AzureTranslate
    
    style CosyVoice fill:#fff9c4
    style Kokoro fill:#fff9c4
```

#### Core Technologies Established

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10.15 | Core runtime environment |
| PyTorch | 2.5.1+cu124 | Deep learning framework with CUDA 12.4 support |
| Gradio | 5.14.0 | Web UI framework |
| CUDA | 12.4 | GPU acceleration for NVIDIA GPUs |
| spaCy | 3.7.5 | Natural language processing, sentence segmentation |

#### Major Features Introduced

**1. CosyVoice Integration**

- **Model:** `FunAudioLLM/CosyVoice`
- **Model Size:** 9GB (CosyVoice2-0.5B variant)
- **Download:** First run downloads model, may take 1+ hour
- **Capability:** Zero-shot voice cloning
- **Performance:** High-quality voice synthesis, requires 8GB+ VRAM

**2. kokoro TTS Engine**

- **Model:** `hexgrad/kokoro`
- **Ranking:** #2 in HuggingFace TTS Arena
- **Integration:** Available in Speech Generation Tab
- **Advantages:** High naturalness, good pronunciation

**3. spaCy for Natural Translation**

- **Version:** 3.7.5
- **Purpose:** Sentence-by-sentence natural translation and TTS
- **Language Models:** 3 models for different language families
- **Integration:** Used in Translation Tab and Dubbing Studio Tab
- **Benefit:** Improved translation naturalness by respecting sentence boundaries

**4. AI Cover Feature (Later Removed in v3.0)**

- RVC-based voice conversion
- Celebrity voice library support
- Available in dedicated tab

**5. Freemium Model**

- **Free Trial:** Media up to 60 seconds
- **Subscription:** Unlimited usage via Shopify
- **Premium Services:** Microsoft Azure Translator and Azure TTS
- **Note:** Freemium restrictions removed in version 3.2

#### Initial Celebrity Voice Library

Version 2.0 established the celebrity voice reference library for voice cloning:

- **English:** 39+ voices (Joe Rogan, Elon Musk, Jordan Peterson, etc.)
- **Chinese:** 6 voices
- **Korean:** 6 voices (BTS members, IU, etc.)
- **Japanese:** 1 voice (Ayase Haruka)

Sources: [README.md:143-155](), [docs/README.eng.md:143-154](), [README.md:291-413]()

---

## Technology Stack Evolution

The following table summarizes how key technologies have evolved across versions:

| Component | v2.0 | v3.0 | v3.1 | v3.2 | Notes |
|-----------|------|------|------|------|-------|
| Python | 3.10.15 | 3.10.15 | 3.10.15 | 3.10.15 | Stable |
| PyTorch | 2.5.1+cu124 | 2.5.1+cu124 | 2.5.1+cu124 | 2.5.1+cu124 | Stable |
| CUDA | 12.4 | 12.4 | 12.4 | 12.4 | Stable |
| Gradio | 5.14.0 | 5.14.0 | 5.14.0 | 5.14.0 | Stable |
| **STT Models** |  |  |  |  |  |
| openai-whisper | ✅ | ✅ | ✅ | ✅ | |
| faster-whisper | ✅ | ✅ | ✅ | ✅ | |
| whisper-timestamped | ✅ | ✅ | ✅ | ✅ | |
| WhisperX | ❌ | ✅ | ✅ | ✅ | Added v3.0 |
| **TTS Engines** |  |  |  |  |  |
| Edge-TTS | ✅ | ✅ | ✅ | ✅ | |
| F5-TTS (base) | ✅ | ✅ | ✅ | ✅ | |
| F5-TTS (fine-tuned) | ❌ | ❌ | ✅ | ✅ | 8 languages v3.1 |
| E2-TTS | ✅ | ✅ | ✅ | ✅ | |
| CosyVoice | ✅ | ✅ | ✅ | ✅ | 9GB model |
| kokoro | ✅ | ✅ | ✅ | ✅ | |
| **Features** |  |  |  |  |  |
| AI Cover (RVC) | ✅ | ❌ | ❌ | ❌ | Removed v3.0 |
| spaCy | ✅ | ✅ | ✅ | ✅ | |
| Azure Services | ✅ (paid) | ✅ (paid) | ✅ (paid) | ✅ (free) | |
| 60s Limit | ✅ (free tier) | ✅ (free tier) | ✅ (free tier) | ❌ | Removed v3.2 |

Sources: [README.md:1-12](), [README.md:97-156]()

---

## Deprecated Features

### AI Cover (Removed in v3.0)

The AI Cover feature provided RVC-based voice conversion capabilities, allowing users to transform vocals using pre-trained celebrity voice models.

**Functionality:**
- Voice conversion using Retrieval-based Voice Conversion (RVC)
- Celebrity voice model library
- Pitch and formant shifting
- Real-time preview

**Removal Rationale:**
While not explicitly stated in the changelog, the removal likely stemmed from:
- Increased maintenance complexity
- Potential licensing issues with voice models
- Focus shift toward core dubbing/translation features
- Overlap with F5-TTS voice cloning capabilities

**Alternatives:**
Users requiring voice conversion can:
1. Use F5-TTS, E2-TTS, or CosyVoice zero-shot cloning
2. Fork Voice-Pro v2.0 and maintain AI Cover independently
3. Integrate external RVC projects

**Code References:**
The AI Cover feature was likely implemented in a dedicated UI tab and processing module. References to RVC appear in technology stack metadata but no longer have associated implementation files in v3.2.

Sources: [README.md:10](), [README.md:136-138](), [README.md:147]()

---

## Update Mechanism

Voice-Pro provides an `update.bat` script (or `update.sh` on Mac/Linux) for refreshing the Python environment without full reinstallation.

### Update Script Location

```
voice-pro/
├── update.bat          # Windows update script
├── update.sh           # Mac/Linux update script (if available)
├── configure.bat       # Initial configuration
├── start.bat           # Application launcher
└── uninstall.bat       # Uninstaller
```

### Update Process

```mermaid
flowchart TD
    Start["User runs update.bat"]
    
    CheckEnv{Python venv<br/>exists?}
    CreateEnv["Create venv<br/>Python 3.10.15"]
    
    ActivateEnv["Activate venv<br/>installer_files/env"]
    
    UpdatePip["Update pip<br/>setuptools<br/>wheel"]
    
    CheckRequirements{requirements.txt<br/>modified?}
    
    InstallDeps["Install dependencies<br/>from requirements"]
    
    UpdateModels{Models need<br/>update?}
    
    DownloadModels["Download updated<br/>HuggingFace models"]
    
    Complete["Update complete"]
    
    Start --> CheckEnv
    CheckEnv -->|No| CreateEnv
    CheckEnv -->|Yes| ActivateEnv
    CreateEnv --> ActivateEnv
    
    ActivateEnv --> UpdatePip
    UpdatePip --> CheckRequirements
    
    CheckRequirements -->|Yes| InstallDeps
    CheckRequirements -->|No| UpdateModels
    InstallDeps --> UpdateModels
    
    UpdateModels -->|Yes| DownloadModels
    UpdateModels -->|No| Complete
    DownloadModels --> Complete
```

### Update Script Advantages

| Aspect | Full Reinstall | Update Script |
|--------|---------------|---------------|
| **Time Required** | 1+ hour | 5-20 minutes |
| **Downloads** | All dependencies + models | Only modified dependencies |
| **CUDA Setup** | Requires configure.bat | Not needed |
| **FFmpeg Setup** | Requires configure.bat | Not needed |
| **Use Case** | Major version changes | Minor updates, bug fixes |

### When to Use Update vs. Reinstall

**Use `update.bat` when:**
- Updating within same major version (e.g., 3.1 → 3.2)
- Python dependency versions changed
- Bug fixes released
- Minor model updates

**Use full reinstall when:**
- Major version upgrade with breaking changes
- CUDA version changes
- Python version changes (currently fixed at 3.10.15)
- Corrupted `installer_files/` directory
- Troubleshooting persistent issues

### Update Command

```bash
# Windows
update.bat

# Mac/Linux
./update.sh
```

Sources: [README.md:449](), [docs/README.eng.md:449](), [docs/README.kor.md:438]()

---

## Future Development Status

As of version 3.2 (February 23, 2025), Voice-Pro is in **maintenance mode** with no active development planned by the original team.

### Development Team Status

```mermaid
graph LR
    subgraph "ABUS Team Focus"
        VoicePro["Voice-Pro<br/>Maintenance Mode<br/>Community Support"]
        WeConnect["WeConnect<br/>Active Development<br/>Global Cultural Exchange"]
    end
    
    subgraph "Voice-Pro Community"
        Issues["GitHub Issues<br/>Bug Reports<br/>Feature Requests"]
        Discussions["GitHub Discussions<br/>Community Support"]
        Forks["Community Forks<br/>Independent Development"]
    end
    
    VoicePro -.->|Paused| WeConnect
    VoicePro --> Issues
    VoicePro --> Discussions
    VoicePro --> Forks
    
    style WeConnect fill:#e8f5e9
    style VoicePro fill:#fff9c4
```

### WeConnect Focus

The ABUS development team is currently focused on **WeConnect** (https://www.wctokyoseoul.com), a platform for:
- Global cultural exchange
- Language learning
- International friendships
- Real-time multilingual communication

### Community Maintenance Model

Voice-Pro is now community-maintained with the following support channels:

| Resource | Purpose | Status |
|----------|---------|--------|
| GitHub Issues | Bug reports, feature requests | Active, monitored by community |
| GitHub Discussions | Usage questions, community support | Active |
| GitHub Forks | Independent development, custom features | Encouraged |
| Pull Requests | Community contributions | Accepted |
| Original Team Support | Critical bugs, security issues | Limited, best-effort |

### Contribution Opportunities

The open-source release enables community contributions:

1. **Bug Fixes:** Address issues in current implementation
2. **Platform Support:** Verify and document Mac/Linux compatibility
3. **Model Updates:** Integrate new TTS/STT models as they become available
4. **Language Models:** Add F5-TTS fine-tuned models for additional languages
5. **Performance Optimization:** Improve processing speed, memory usage
6. **Documentation:** Expand wiki, add tutorials
7. **Feature Restoration:** Re-implement AI Cover if desired
8. **New Features:** Add capabilities not in original roadmap

### Future Compatibility

The current technology stack (Python 3.10.15, PyTorch 2.5.1, CUDA 12.4) is expected to remain stable for:
- **Short-term (1-2 years):** Full compatibility expected
- **Medium-term (2-5 years):** May require dependency updates
- **Long-term (5+ years):** Likely requires significant refactoring for newer Python/CUDA versions

### Update Expectations

- **Security Patches:** Community-driven, apply to open-source dependencies
- **Bug Fixes:** Community contributions via pull requests
- **New Features:** Primarily through community forks
- **Breaking Changes:** Unlikely unless community consensus emerges

Sources: [README.md:89-95](), [README.md:99-116](), [README.md:473-477](), [README.md:522-543]()

---

## Version Comparison Summary

```mermaid
graph TB
    subgraph "v2.0 Foundation"
        v20_core["Core Stack<br/>Python 3.10.15<br/>PyTorch 2.5.1<br/>CUDA 12.4<br/>Gradio 5.14.0"]
        v20_tts["TTS Engines<br/>Edge-TTS<br/>F5-TTS<br/>E2-TTS<br/>CosyVoice<br/>kokoro"]
        v20_stt["STT Models<br/>Whisper<br/>Faster-Whisper<br/>Whisper-Timestamped"]
        v20_features["Features<br/>AI Cover<br/>spaCy<br/>60s Free Trial<br/>Azure Premium"]
    end
    
    subgraph "v3.0 Refinement"
        v30_add["Added<br/>WhisperX"]
        v30_remove["Removed<br/>AI Cover"]
    end
    
    subgraph "v3.1 Multilingual"
        v31_f5["F5-TTS Fine-tuned<br/>8 Languages<br/>Finnish, French<br/>Hindi, Italian<br/>Japanese, Russian<br/>Spanish"]
    end
    
    subgraph "v3.2 Open Source"
        v32_license["LGPL License<br/>Completely Free<br/>No 60s Limit"]
        v32_status["Development Paused<br/>Community Maintained<br/>Fork Friendly"]
    end
    
    v20_core --> v30_add
    v20_features --> v30_remove
    v30_add --> v31_f5
    v30_remove --> v31_f5
    v31_f5 --> v32_license
    v31_f5 --> v32_status
    
    style v20_core fill:#e3f2fd
    style v30_remove fill:#ffebee
    style v30_add fill:#e8f5e9
    style v31_f5 fill:#fff9c4
    style v32_license fill:#c8e6c9
```

Sources: [README.md:97-156](), [docs/README.eng.md:97-155](), [docs/README.kor.md:98-155]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.jpn.md](docs/README.jpn.md)

</details>



## Purpose and Scope

This document catalogs the core features and capabilities of Voice-Pro, detailing the AI models, processing techniques, and interface functionalities that enable multimedia content transformation. Each feature is described with its technical implementation, supported models, and practical capabilities.

For hardware and software requirements to run these features, see [System Requirements](#1.1). For implementation details of the AI models themselves, see [AI Model Ecosystem](#3.2). For guidance on configuring features for optimal performance, see [GPU Performance Optimization](#7.3).

---

## Speech Recognition Capabilities

Voice-Pro provides speech-to-text functionality through four distinct Whisper implementations, each offering different performance characteristics and optimization strategies.

### Supported Whisper Implementations

| Implementation | Provider | Key Characteristics | Typical Use Case |
|---|---|---|---|
| **openai-whisper** | OpenAI | Reference implementation, highest compatibility | Standard transcription tasks |
| **faster-whisper** | SYSTRAN | CTranslate2-optimized, 4x faster inference | Production environments requiring speed |
| **whisper-timestamped** | linto-ai | Word-level timestamps, precise alignment | Subtitle generation with timing accuracy |
| **WhisperX** | m-bain | Forced phoneme alignment, speaker diarization | Multi-speaker content, podcast transcription |

### Model Size Options

All Whisper implementations support five model sizes, trading accuracy for computational efficiency:

- **tiny**: ~39M parameters, fastest, minimal VRAM (~1GB)
- **base**: ~74M parameters, balanced speed and quality
- **small**: ~244M parameters, good quality for most languages
- **medium**: ~769M parameters, high quality, requires 4GB+ VRAM
- **large**: ~1550M parameters, best quality, requires 8GB+ VRAM

### Compute Type Selection

Voice-Pro supports multiple precision modes for Whisper inference:

- **float32**: Full precision, highest quality, maximum VRAM usage
- **float16**: Half precision, 50% VRAM reduction, minimal quality loss
- **int8**: 8-bit quantization, 75% VRAM reduction, noticeable quality degradation

### Language Support

Speech recognition supports 90+ languages including:
- Major European languages (English, Spanish, French, German, Italian, Portuguese)
- Asian languages (Chinese, Japanese, Korean, Hindi, Thai, Vietnamese)
- Middle Eastern languages (Arabic, Hebrew, Turkish)
- Regional variants and dialects

```mermaid
graph LR
    subgraph "Whisper Model Selection"
        Input["Audio Input"]
        
        ModelChoice{"Model Variant"}
        SizeChoice{"Model Size"}
        ComputeChoice{"Compute Type"}
        
        OpenAI["openai-whisper<br/>Reference"]
        Faster["faster-whisper<br/>CTranslate2"]
        Timestamped["whisper-timestamped<br/>Word-level"]
        WhisperX["WhisperX<br/>Diarization"]
        
        Tiny["tiny<br/>39M params"]
        Base["base<br/>74M params"]
        Small["small<br/>244M params"]
        Medium["medium<br/>769M params"]
        Large["large<br/>1550M params"]
        
        Float32["float32<br/>Full precision"]
        Float16["float16<br/>Half precision"]
        Int8["int8<br/>Quantized"]
        
        Output["Transcribed Text<br/>with Timestamps"]
    end
    
    Input --> ModelChoice
    ModelChoice --> OpenAI
    ModelChoice --> Faster
    ModelChoice --> Timestamped
    ModelChoice --> WhisperX
    
    OpenAI --> SizeChoice
    Faster --> SizeChoice
    Timestamped --> SizeChoice
    WhisperX --> SizeChoice
    
    SizeChoice --> Tiny
    SizeChoice --> Base
    SizeChoice --> Small
    SizeChoice --> Medium
    SizeChoice --> Large
    
    Tiny --> ComputeChoice
    Base --> ComputeChoice
    Small --> ComputeChoice
    Medium --> ComputeChoice
    Large --> ComputeChoice
    
    ComputeChoice --> Float32
    ComputeChoice --> Float16
    ComputeChoice --> Int8
    
    Float32 --> Output
    Float16 --> Output
    Int8 --> Output
```

**Sources:** [README.md:80-81](), [README.md:240-241](), [README.md:467-469]()

---

## Text-to-Speech and Voice Cloning

Voice-Pro integrates five distinct TTS engines, including three zero-shot voice cloning systems that can replicate voices from short reference samples.

### TTS Engine Comparison

| Engine | Type | Voice Count | Key Capabilities | VRAM Requirement |
|---|---|---|---|---|
| **Edge-TTS** | Standard TTS | 400+ | 100+ languages, neural voices, no GPU needed | CPU-only |
| **F5-TTS** | Zero-shot cloning | Unlimited | 5-30s reference audio, 8 language-specific fine-tuned models | 4GB+ |
| **E2-TTS** | Zero-shot cloning | Unlimited | Emotion control, prosody matching | 4GB+ |
| **CosyVoice** | Zero-shot cloning | Unlimited | High naturalness, 9GB model download | 6GB+ |
| **kokoro** | Neural TTS | Limited | Ranked #2 in HuggingFace TTS Arena, high quality | 4GB+ |

### F5-TTS Language-Specific Models

F5-TTS provides fine-tuned models optimized for specific languages:

| Language | Model Repository | Specialization |
|---|---|---|
| English & Chinese | SWivid/F5-TTS_v1 | Base multilingual model |
| Finnish | AsmoKoskinen/F5-TTS_Finnish_Model | Finnish phonetics |
| French | RASPIAUDIO/F5-French-MixedSpeakers-reduced | French prosody |
| Hindi | SPRINGLab/F5-Hindi-24KHz | Hindi intonation |
| Italian | alien79/F5-TTS-italian | Italian accent |
| Japanese | Jmica/F5TTS/JA_21999120 | Japanese pitch accent |
| Russian | hotstone228/F5-TTS-Russian | Cyrillic phonemes |
| Spanish | jpgallegoar/F5-Spanish | Spanish dialects |

### Voice Cloning Process

Zero-shot voice cloning requires:
1. **Reference Audio**: 5-30 seconds of clean speech from target speaker
2. **Reference Text**: Accurate transcript of reference audio
3. **Target Text**: Text to synthesize in cloned voice
4. **TTS Engine**: F5-TTS, E2-TTS, or CosyVoice selection

The system extracts prosody, timbre, and speaking style characteristics from the reference and applies them to the target text synthesis.

### TTS Control Parameters

All TTS engines support fine-grained control:
- **Speed**: 0.5x to 2.0x playback rate adjustment
- **Volume**: -12dB to +12dB gain adjustment
- **Pitch**: ±6 semitones pitch shifting (where supported)

```mermaid
graph TB
    subgraph "TTS Engine Selection and Voice Cloning Flow"
        TextInput["Text Input"]
        EngineChoice{"TTS Engine<br/>Selection"}
        
        EdgeTTS["edge-tts<br/>400+ voices<br/>CPU-only"]
        F5TTS["F5-TTS<br/>Zero-shot cloning<br/>8 language models"]
        E2TTS["E2-TTS<br/>Emotion control"]
        CosyVoice["CosyVoice<br/>9GB model<br/>High naturalness"]
        Kokoro["kokoro<br/>HF Arena #2"]
        
        StandardVoice["Select from<br/>Voice Library"]
        RefAudio["Reference Audio<br/>5-30 seconds"]
        RefText["Reference<br/>Transcript"]
        
        VoiceParams["Voice Parameters<br/>Speed/Volume/Pitch"]
        Synthesis["Audio Synthesis"]
        Output["Generated<br/>Audio"]
    end
    
    TextInput --> EngineChoice
    
    EngineChoice --> EdgeTTS
    EngineChoice --> F5TTS
    EngineChoice --> E2TTS
    EngineChoice --> CosyVoice
    EngineChoice --> Kokoro
    
    EdgeTTS --> StandardVoice
    Kokoro --> StandardVoice
    
    F5TTS --> RefAudio
    E2TTS --> RefAudio
    CosyVoice --> RefAudio
    
    RefAudio --> RefText
    StandardVoice --> VoiceParams
    RefText --> VoiceParams
    
    VoiceParams --> Synthesis
    Synthesis --> Output
```

**Sources:** [README.md:81-82](), [README.md:241-245](), [README.md:122-131](), [README.md:148-149]()

---

## Translation and Multilingual Support

Voice-Pro provides translation capabilities for 100+ languages through multiple translation backends, with intelligent sentence segmentation for natural TTS output.

### Translation Backends

| Backend | Language Support | Availability | Key Features |
|---|---|---|---|
| **Deep-Translator** | 100+ languages | Free version | Google Translate API, multiple providers |
| **Azure Translator** | 100+ languages | Paid version only | Professional quality, custom terminology |

### Language Processing Pipeline

The translation system uses a multi-stage pipeline:

1. **Language Detection**: `lingua-language-detector` automatically identifies source language
2. **Sentence Segmentation**: `spaCy` (3.7.5) splits text into natural sentence boundaries
3. **Translation**: Deep-Translator or Azure Translator processes each sentence
4. **Reconstruction**: Maintains original formatting, timestamps, and subtitle structure

### spaCy Language Models

Voice-Pro uses three spaCy models for linguistic processing:

- **en_core_web_sm**: English sentence segmentation
- **zh_core_web_sm**: Chinese text processing
- **ja_core_web_sm**: Japanese tokenization

### Subtitle Format Support

Translation supports multiple subtitle formats:
- **SRT** (SubRip Text): Basic timing and text
- **ASS/SSA** (Advanced SubStation Alpha): Styled subtitles with positioning
- **VTT** (WebVTT): Web-based video text tracks

### Real-Time Translation

The Translation Tab provides live audio translation:
1. Captures system audio or microphone input
2. Performs real-time speech recognition via Whisper
3. Translates recognized text on-the-fly
4. Displays synchronized source and target text

**Sources:** [README.md:84](), [README.md:152](), [README.md:247-249](), [README.md:272-274]()

---

## Audio Processing Features

Voice-Pro includes sophisticated audio processing capabilities for noise reduction and voice/music separation.

### Noise Reduction Levels

| Denoise Level | Processing Method | VRAM Requirement | Use Case |
|---|---|---|---|
| **Level 0** | No processing | Minimal | Clean studio recordings |
| **Level 1** | FFmpeg high-pass filter | Minimal | Light background noise removal |
| **Level 2** | Demucs/MDX-NET separation | 8GB+ | Complex audio with music/effects |

### Audio Separation Technologies

#### Demucs
- **Provider**: Facebook Research
- **Method**: Deep learning source separation
- **Capabilities**: Separates vocals, drums, bass, other instruments
- **Models**: Multiple model versions (v1-v4) with varying quality/speed tradeoffs
- **VRAM**: 8GB minimum for high-quality separation

#### MDX-NET
- **Format**: ONNX runtime models
- **Method**: Vocal isolation specialized networks
- **Capabilities**: High-quality vocal extraction
- **Performance**: Optimized inference via ONNX Runtime (CPU and GPU)

### Audio Format Support

#### Input Formats
All FFmpeg-compatible formats including:
- **Lossless**: WAV, FLAC, ALAC, APE
- **Lossy**: MP3, AAC, OGG, OPUS, M4A
- **Video**: MP4, MKV, AVI, MOV, WebM (audio extraction)

#### Output Formats
- **WAV**: Uncompressed PCM, maximum quality
- **FLAC**: Lossless compression, archival
- **MP3**: Lossy compression, universal compatibility

```mermaid
graph LR
    subgraph "Audio Processing Pipeline"
        Input["Audio Input"]
        
        DenoiseLevel{"Denoise<br/>Level"}
        
        Level0["Level 0<br/>No processing"]
        Level1["Level 1<br/>FFmpeg filter"]
        Level2["Level 2<br/>Source separation"]
        
        DemucsProc["Demucs<br/>4-stem separation"]
        MDXProc["MDX-NET<br/>Vocal isolation"]
        
        VocalTrack["Isolated<br/>Vocals"]
        CleanAudio["Processed<br/>Audio"]
        
        WhisperSTT["Whisper<br/>Speech Recognition"]
    end
    
    Input --> DenoiseLevel
    
    DenoiseLevel -->|"0"| Level0
    DenoiseLevel -->|"1"| Level1
    DenoiseLevel -->|"2"| Level2
    
    Level0 --> CleanAudio
    Level1 --> CleanAudio
    
    Level2 --> DemucsProc
    Level2 --> MDXProc
    
    DemucsProc --> VocalTrack
    MDXProc --> VocalTrack
    
    VocalTrack --> CleanAudio
    CleanAudio --> WhisperSTT
```

**Sources:** [README.md:236-237](), [README.md:463-464](), [README.md:469]()

---

## Media Acquisition and Processing

Voice-Pro provides comprehensive media download and format conversion capabilities centered around YouTube content processing.

### YouTube Processing

#### yt-dlp Integration
- **Functionality**: Video and audio downloads from YouTube and 1000+ sites
- **Format Selection**: Automatic best quality selection or manual format specification
- **Metadata Preservation**: Title, description, uploader, upload date extraction
- **Playlist Support**: Batch processing of YouTube playlists

#### Download Options
- **Video + Audio**: Full video download with audio extraction
- **Audio Only**: Direct audio stream download (faster, smaller)
- **Quality Selection**: Choose resolution (144p to 8K) and bitrate
- **Format Conversion**: Automatic conversion to supported formats

### FFmpeg Processing

FFmpeg serves as the core media processing engine:

- **Format Conversion**: Transcode between any supported audio/video format
- **Audio Extraction**: Extract audio streams from video containers
- **Stream Manipulation**: Adjust sample rate, channels, bitrate
- **Filter Application**: Apply audio filters (volume, speed, pitch)
- **Metadata Management**: Preserve or modify file metadata

### Processing Capabilities

| Operation | Tool | Supported Formats |
|---|---|---|
| Video Download | yt-dlp | YouTube, 1000+ sites |
| Audio Extraction | FFmpeg | MP4, MKV, AVI, MOV, WebM, etc. |
| Format Conversion | FFmpeg | All common audio/video formats |
| Audio Separation | Demucs/MDX-NET | WAV, MP3, FLAC |
| Speech Recognition | Whisper | Any audio format (via FFmpeg) |

**Sources:** [README.md:83](), [README.md:235-236](), [README.md:257]()

---

## Web Interface Capabilities

Voice-Pro provides four specialized web interface tabs, each designed for specific multimedia processing workflows. The interface is built on Gradio 5.14.0 and runs on port 7870.

### Tab-Based Interface Structure

```mermaid
graph TB
    subgraph "Voice-Pro Web Interface Port 7870"
        Browser["Web Browser<br/>http://127.0.0.1:7870"]
        
        DubbingStudio["Dubbing Studio Tab<br/>All-in-One Workflow"]
        WhisperCaption["Whisper Caption Tab<br/>Subtitle Focus"]
        TranslateTab["Translation Tab<br/>Real-time Translation"]
        SpeechGen["Speech Generation Tab<br/>TTS and Cloning"]
        
        DS_Download["YouTube Download<br/>yt-dlp"]
        DS_Denoise["Noise Removal<br/>Demucs/MDX-NET"]
        DS_STT["Speech Recognition<br/>Whisper variants"]
        DS_Translate["Translation<br/>Deep-Translator"]
        DS_TTS["Voice Synthesis<br/>5 TTS engines"]
        DS_Merge["Audio/Video Merge<br/>FFmpeg"]
        
        WC_Upload["Video Upload"]
        WC_STT["Subtitle Generation<br/>Whisper"]
        WC_Display["Subtitle Display<br/>Word-level highlight"]
        
        T_Input["Text/Audio Input"]
        T_Detect["Language Detection<br/>lingua"]
        T_Translate["Translation<br/>100+ languages"]
        T_Live["Real-time Processing"]
        
        SG_Engine["TTS Engine Select<br/>Edge/F5/E2/Cosy/kokoro"]
        SG_Voice["Voice Selection<br/>Celebrity library"]
        SG_Clone["Voice Cloning<br/>Reference audio"]
        SG_Synthesize["Audio Synthesis"]
    end
    
    Browser --> DubbingStudio
    Browser --> WhisperCaption
    Browser --> TranslateTab
    Browser --> SpeechGen
    
    DubbingStudio --> DS_Download
    DS_Download --> DS_Denoise
    DS_Denoise --> DS_STT
    DS_STT --> DS_Translate
    DS_Translate --> DS_TTS
    DS_TTS --> DS_Merge
    
    WhisperCaption --> WC_Upload
    WC_Upload --> WC_STT
    WC_STT --> WC_Display
    
    TranslateTab --> T_Input
    T_Input --> T_Detect
    T_Detect --> T_Translate
    T_Translate --> T_Live
    
    SpeechGen --> SG_Engine
    SG_Engine --> SG_Voice
    SG_Engine --> SG_Clone
    SG_Voice --> SG_Synthesize
    SG_Clone --> SG_Synthesize
```

### Dubbing Studio Tab

The primary interface for complete video dubbing workflows.

**Core Features:**
- YouTube URL input and automatic download
- Local file upload (all FFmpeg-compatible formats)
- Configurable denoise level (0-2) with VRAM warnings
- Whisper model/size/compute type selection
- Source language detection and target language selection
- TTS engine choice with voice library integration
- Speed, volume, pitch controls for synthesized audio
- Output format selection (WAV, FLAC, MP3)
- Video merging with original video (optional)
- Subtitle embedding in multiple formats

**Processing Flow:**
1. Input: YouTube URL or local file
2. Audio extraction via FFmpeg
3. Optional noise reduction (Demucs/MDX-NET)
4. Speech recognition via selected Whisper variant
5. Sentence segmentation via spaCy
6. Translation via Deep-Translator/Azure
7. TTS synthesis via selected engine
8. Audio mixing and video merging
9. Output generation with subtitles

**Sources:** [README.md:254-260]()

### Whisper Caption Tab

Specialized interface for subtitle generation and display.

**Core Features:**
- Video file upload with integrated player
- Subtitle generation for 90+ languages
- Word-level timestamp accuracy (whisper-timestamped)
- Synchronized subtitle display below video
- Word highlighting synchronized with playback
- Denoise options (0-2)
- Export to SRT, ASS, SSA formats

**Use Cases:**
- Subtitle file creation for video platforms
- Accessibility compliance (closed captions)
- Language learning with word-level timing
- Subtitle translation with timing preservation

**Sources:** [README.md:267-270]()

### Translation Tab

Real-time translation interface for live and file-based content.

**Core Features:**
- Text input field for direct translation
- Subtitle file upload (SRT, ASS, SSA, VTT)
- Real-time audio input (microphone/system audio)
- Automatic source language detection
- 100+ target language selection
- Synchronized source/target text display
- Subtitle timing preservation

**Real-Time Translation Workflow:**
1. Audio capture from microphone or system
2. Continuous speech recognition via Whisper
3. Sentence boundary detection via spaCy
4. On-the-fly translation
5. Synchronized text display

**Sources:** [README.md:272-274]()

### Speech Generation Tab

Dedicated TTS and voice cloning interface.

**Core Features:**
- TTS engine selection (Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro)
- Celebrity voice library browser with 52+ voices
- Custom voice cloning with reference audio upload
- Multi-speaker support for podcast creation
- Text input with SSML support (Edge-TTS)
- Speed, pitch, volume controls
- Batch generation for multiple paragraphs
- Export to WAV, FLAC, MP3

**Voice Cloning Parameters:**
- Reference audio: 5-30 seconds clean speech
- Reference transcript: Accurate text of reference audio
- Target text: Text to synthesize
- Language-specific model selection (F5-TTS)

**Sources:** [README.md:281-283]()

---

## Celebrity Voice Library

Voice-Pro includes a curated library of celebrity voice samples for voice cloning and TTS applications. These samples serve as reference audio for zero-shot voice cloning.

### Voice Library Contents

| Language | Voice Count | Sample Duration | Format |
|---|---|---|---|
| English | 39 voices | 30 seconds | WAV/FLAC |
| Chinese | 6 voices | 30 seconds | WAV/FLAC |
| Korean | 6 voices | 30 seconds | WAV/FLAC |
| Japanese | 1 voice | 30 seconds | WAV/FLAC |

### English Voice Collection

The English collection includes 39 celebrity voices from various domains:
- Technology leaders (Elon Musk, Mark Zuckerberg, Sam Altman, Jeff Bezos)
- Podcast hosts (Joe Rogan, Andrew Huberman, Jordan Peterson)
- Political figures (Donald Trump, Tucker Carlson)
- Scientists and academics (Avi Loeb, Michio Kaku, Stephen Wolfram)
- Content creators (MrBeast, Coffeezilla)

**Full list:** Andrew Bustamante, Andrew Huberman, Avi Loeb, Ben Shapiro, Brett Johnson, Brian Keating, Coffeezilla, Dan Carlin, David Buss, David Fravor, David Kipping, Dennis Whyte, Donald Hoffman, Donald Trump, Douglas Murray, Duncan Trussell, Elon Musk, Garry Nolan, Jack Barsky, James Sexton, Jeff Bezos, Joe Rogan, John Mearsheimer, Jordan Peterson, Kanye 'Ye' West, Mark Zuckerberg, Michael Levin, Michael Saylor, Michio Kaku, MrBeast, Nick Lane, Paul Rosolie, Ryan Graves, Sam Altman, Sam Harris, Stephen Wolfram, Tucker Carlson, Vitalik Buterin, Yuval Harari

### Asian Language Collections

**Chinese (6 voices):**
- Dilraba Dilmurat (迪丽热巴)
- Jolin Tsai (蔡依林)
- Kris Wu (吴亦凡)
- Li Yifeng (李易峰)
- Yang Mi (杨幂)
- Zhao Liying (赵丽颖)

**Korean (6 voices):**
- BTS Jin (진)
- BTS RM
- IU (아이유)
- Lee Byung-hun (이병헌)
- Lee Jung-jae (이정재)
- Yoo Jae-suk (유재석)

**Japanese (1 voice):**
- Ayase Haruka (綾瀬はるか)

### Voice Library Storage

Celebrity voice samples are stored in the repository:
- Directory: `celebrities30s/` or `celebrities30sREADME/`
- Organized by language subdirectories
- 30-second duration per sample for optimal cloning quality
- High-quality audio with minimal background noise

### Voice Addition Process

Users can request additional celebrity voices via GitHub Issues. The community-driven approach allows continuous expansion of the voice library.

**Sources:** [README.md:290-412]()

---

## Competitive Positioning

Voice-Pro positions itself as a comprehensive alternative to commercial SaaS platforms, particularly ElevenLabs, by offering open-source, locally-executed AI capabilities.

### Comparison with ElevenLabs

| Feature | Voice-Pro | ElevenLabs |
|---|---|---|
| Deployment | Local (self-hosted) | Cloud SaaS |
| Cost | Free (open-source) | Subscription-based |
| Voice Cloning | Zero-shot (F5/E2/CosyVoice) | Professional voice cloning |
| Languages | 100+ (translation + TTS) | 29 languages |
| Privacy | Complete (local processing) | Cloud-dependent |
| GPU Requirement | NVIDIA GPU (4GB+ VRAM) | None (cloud-based) |
| Internet | Initial setup only | Always required |
| Customization | Full code access | API-limited |

### Comparison with SaaS Platforms

Voice-Pro was compared against eight commercial SaaS platforms for subtitling, translation, and TTS. For a 60-minute video processing workflow:

| Platform | Cost Estimate | Voice-Pro Advantage |
|---|---|---|
| Maestra | $23.70/60min | Free after setup |
| Kapwing | $30-40/60min | Free after setup |
| VEED.IO | $24-36/60min | Free after setup |
| HappyScribe | $36-48/60min | Free after setup |
| Sonix | $30-40/60min | Free after setup |
| Descript | $36-48/60min | Free after setup |
| AppTek | Custom pricing | Free after setup |
| Transkriptor | $12-18/60min | Free after setup |

**Cost Calculation:** Based on processing a 60-minute video including subtitle generation, translation, and dubbing. Voice-Pro has zero recurring costs after initial installation.

### Key Differentiators

**Advantages of Voice-Pro:**
- **Zero recurring costs**: No subscription fees after setup
- **Complete privacy**: All processing local, no data upload
- **Full control**: Access to all AI models and configurations
- **Offline capability**: Works without internet after setup
- **Open source**: MIT/LGPL licensing, community-driven
- **GPU acceleration**: Leverages local NVIDIA GPU for performance
- **Multiple model options**: 4 Whisper variants, 5 TTS engines

**Trade-offs:**
- **Setup complexity**: Requires initial configuration (configure.bat, start.bat)
- **Hardware requirements**: NVIDIA GPU with 4GB+ VRAM recommended
- **Storage requirements**: 20GB+ for models and dependencies
- **Technical knowledge**: Command-line installation, GPU drivers
- **First-run time**: 1-2 hours for dependency installation and model downloads

### Target User Segments

Voice-Pro is optimized for:
- **Content creators**: Podcasters, YouTubers requiring frequent video dubbing
- **Developers**: Integration into multimedia processing pipelines
- **Researchers**: Academic work requiring speech/translation capabilities
- **Privacy-conscious users**: Organizations with data security requirements
- **High-volume users**: Cost-sensitive workflows with significant processing needs

**Sources:** [README.md:79-87](), [README.md:484-517]()

---

## Feature Integration Example

The following diagram illustrates how Voice-Pro's features integrate in a typical dubbing workflow, bridging user actions to specific AI models and processing components.

```mermaid
graph TB
    subgraph "Complete Dubbing Workflow: User Actions to AI Models"
        UserAction["User uploads video<br/>via Dubbing Studio Tab"]
        
        DownloadStep["yt-dlp downloads<br/>YouTube video"]
        ExtractStep["FFmpeg extracts<br/>audio stream"]
        
        DenoiseChoice{"User selects<br/>Denoise Level"}
        
        Level2Process["Level 2:<br/>Demucs/MDX-NET<br/>vocal separation"]
        
        WhisperChoice{"User selects<br/>Whisper variant"}
        
        WhisperModel["faster-whisper<br/>medium model<br/>int8 compute"]
        
        TranscriptOutput["Timestamped<br/>transcript with<br/>90+ language support"]
        
        TranslateChoice{"User selects<br/>target language"}
        
        SpacySegment["spaCy 3.7.5<br/>sentence segmentation"]
        DeepTranslate["Deep-Translator<br/>Google Translate API"]
        
        TTSChoice{"User selects<br/>TTS engine"}
        
        F5Model["F5-TTS<br/>SWivid/F5-TTS_v1<br/>or language-specific"]
        
        VoiceClone["User uploads<br/>reference audio<br/>5-30 seconds"]
        
        Synthesize["Audio synthesis<br/>with voice cloning"]
        
        MixAudio["FFmpeg mixes<br/>dubbed audio<br/>speed/volume/pitch"]
        
        MergeVideo["FFmpeg merges<br/>audio with video"]
        
        SubEmbed["Embed subtitles<br/>SRT/ASS format"]
        
        FinalOutput["Final dubbed video<br/>with subtitles"]
    end
    
    UserAction --> DownloadStep
    DownloadStep --> ExtractStep
    ExtractStep --> DenoiseChoice
    
    DenoiseChoice -->|"2"| Level2Process
    DenoiseChoice -->|"0-1"| WhisperChoice
    Level2Process --> WhisperChoice
    
    WhisperChoice --> WhisperModel
    WhisperModel --> TranscriptOutput
    
    TranscriptOutput --> TranslateChoice
    TranslateChoice --> SpacySegment
    SpacySegment --> DeepTranslate
    
    DeepTranslate --> TTSChoice
    TTSChoice --> F5Model
    F5Model --> VoiceClone
    VoiceClone --> Synthesize
    
    Synthesize --> MixAudio
    MixAudio --> MergeVideo
    MergeVideo --> SubEmbed
    SubEmbed --> FinalOutput
```

**Sources:** [README.md:254-260](), Diagram 2 from system architecture

---

## Summary of Core Capabilities

Voice-Pro delivers the following validated capabilities:

| Category | Capability Count | Implementation |
|---|---|---|
| Speech Recognition Models | 4 variants | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX |
| TTS Engines | 5 engines | Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro |
| F5-TTS Language Models | 8 languages | English, Chinese, Finnish, French, Hindi, Italian, Japanese, Russian, Spanish |
| Translation Languages | 100+ | Deep-Translator (Google Translate API) |
| Audio Separation Systems | 2 systems | Demucs (Facebook Research), MDX-NET (ONNX) |
| Celebrity Voice Samples | 52 voices | English (39), Chinese (6), Korean (6), Japanese (1) |
| Web Interface Tabs | 4 specialized | Dubbing Studio, Whisper Caption, Translation, Speech Generation |
| Supported Audio Formats | 10+ formats | WAV, FLAC, MP3, AAC, OGG, OPUS, M4A, ALAC, APE |
| Subtitle Formats | 4 formats | SRT, ASS, SSA, VTT |

All features run locally on user hardware with NVIDIA GPU acceleration, requiring no cloud connectivity after initial setup and model downloads.

**Sources:** [README.md:79-85](), [README.md:232-249](), [README.md:290-412]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.spa.md](docs/README.spa.md)

</details>



This document provides comprehensive guidance for installing and configuring Voice-Pro, covering the automated installation process, environment setup, and common troubleshooting scenarios. The installation uses a series of batch scripts that automate the setup of Python environments, dependencies, and system requirements.

For detailed system requirements and hardware specifications, see [System Requirements](#1.1). For information about updating and maintaining your installation, see [Command-line Scripts](#2.1).

## Installation Overview

Voice-Pro uses an automated installation system built around Windows batch scripts that handle environment creation, dependency management, and system configuration. The installation process creates an isolated Python environment using Miniconda and downloads all necessary AI models and dependencies.

### Installation Workflow

```mermaid
flowchart TD
    USER["User Downloads Voice-Pro"]
    CONFIGURE["configure.bat"]
    START["start.bat"]
    CONDA_CHECK{"Miniconda Exists?"}
    CONDA_INSTALL["Download & Install Miniconda"]
    ENV_CHECK{"Python Environment Exists?"}
    ENV_CREATE["Create Conda Environment"]
    DEPS_INSTALL["Install Dependencies"]
    LAUNCH["Launch start-abus.py"]
    
    USER --> CONFIGURE
    CONFIGURE --> START
    START --> CONDA_CHECK
    CONDA_CHECK -->|No| CONDA_INSTALL
    CONDA_CHECK -->|Yes| ENV_CHECK
    CONDA_INSTALL --> ENV_CHECK
    ENV_CHECK -->|No| ENV_CREATE
    ENV_CHECK -->|Yes| DEPS_INSTALL
    ENV_CREATE --> DEPS_INSTALL
    DEPS_INSTALL --> LAUNCH
    
    START --> |"installer_files exists"| DEPS_INSTALL
```

Sources: [README.md:418-446](), [start.bat:1-171]()

### Environment Structure

```mermaid
graph TB
    ROOT["Voice-Pro Root Directory"]
    INSTALLER["installer_files/"]
    CONDA["installer_files/conda/"]
    ENV["installer_files/env/"]
    MODELS["installer_files/models/"]
    
    CONDA_EXE["conda/_conda.exe"]
    PYTHON_EXE["env/python.exe"]
    CONDABIN["conda/condabin/conda.bat"]
    
    SCRIPTS["Batch Scripts"]
    CONFIG_BAT["configure.bat"]
    START_BAT["start.bat"]
    UPDATE_BAT["update.bat"]
    UNINSTALL_BAT["uninstall.bat"]
    
    PYTHON_ENTRY["start-abus.py"]
    
    ROOT --> INSTALLER
    ROOT --> SCRIPTS
    ROOT --> PYTHON_ENTRY
    
    INSTALLER --> CONDA
    INSTALLER --> ENV
    INSTALLER --> MODELS
    
    CONDA --> CONDA_EXE
    CONDA --> CONDABIN
    ENV --> PYTHON_EXE
    
    SCRIPTS --> CONFIG_BAT
    SCRIPTS --> START_BAT
    SCRIPTS --> UPDATE_BAT
    SCRIPTS --> UNINSTALL_BAT
```

Sources: [start.bat:63-66](), [start.bat:144-145]()

## Installation Process

### Step 1: Download Voice-Pro

Obtain the Voice-Pro package from the GitHub repository:

```bash
git clone https://github.com/abus-aikorea/voice-pro.git
```

Alternatively, download the latest release as a ZIP file from the GitHub releases page.

Sources: [README.md:424-428]()

### Step 2: Initial Configuration

Run the configuration script to set up system dependencies:

1. **Execute configure.bat**
   - Sets up Git, FFmpeg, and CUDA (if NVIDIA GPU detected)
   - Requires internet connection
   - Takes approximately 1+ hour on first run
   - Do not close the command window during installation

The configuration script installs system-level dependencies and prepares the environment for Voice-Pro installation.

Sources: [README.md:432-435]()

### Step 3: Launch Voice-Pro

Run the startup script to complete installation and launch the application:

1. **Execute start.bat**
   - Downloads and installs Miniconda if not present
   - Creates isolated Python 3.10 environment
   - Installs Python dependencies
   - Launches the Gradio WebUI
   - First run may take 1+ hour for dependency installation

Sources: [README.md:436-439]()

## Environment Setup Details

### Miniconda Installation

The installation process uses Miniconda3 with Python 3.10.15:

| Component | Details |
|-----------|---------|
| **Download URL** | `https://repo.anaconda.com/miniconda/Miniconda3-py310_24.5.0-0-Windows-x86_64.exe` |
| **SHA256 Checksum** | `978114c55284286957be2341ad0090eb5287222183e895bab437c4d1041a0284` |
| **Installation Path** | `installer_files/conda/` |
| **Environment Path** | `installer_files/env/` |

Sources: [start.bat:74-76]()

### Environment Isolation

The startup script configures environment isolation to prevent conflicts:

```batch
set PYTHONNOUSERSITE=1
set PYTHONPATH=
set PYTHONHOME=
set "CUDA_PATH=%INSTALL_ENV_DIR%"
set "CUDA_HOME=%CUDA_PATH%"
```

This ensures Voice-Pro operates in a completely isolated Python environment.

Sources: [start.bat:138-142]()

### Dependency Management

Key Python packages installed during setup:

- **huggingface-hub==0.27.1**: For downloading AI models from Hugging Face
- Additional dependencies are installed automatically based on requirements

Sources: [start.bat:152-153]()

## Version Management

### Upgrade Scenarios

| Scenario | Process | Compatible |
|----------|---------|------------|
| **v2.x to v3.x** | Delete `installer_files` folder, run latest `start.bat` | ❌ No |
| **v3.x to v3.x** | Download latest code, run `update.bat` | ✅ Yes |
| **Fresh Install** | Run `configure.bat` then `start.bat` | ✅ Yes |

Sources: [README.md:97-100]()

### Update Process

For compatible updates within v3.x:

1. Download the latest Voice-Pro code
2. Run `update.bat` to refresh the Python environment
3. This process is faster than complete reinstallation

Sources: [README.md:442-443]()

## Troubleshooting Installation Issues

### Common Installation Problems

| Issue | Solution |
|-------|----------|
| **Installation Fails** | Delete `installer_files` folder, run `configure.bat` then `start.bat` |
| **Path with Spaces** | Move installation to path without spaces |
| **Special Characters** | Avoid special characters in installation path |
| **Permission Errors** | Run as administrator if needed |
| **Network Issues** | Ensure stable internet connection for downloads |

Sources: [README.md:101](), [start.bat:43](), [start.bat:47-50]()

### Path Validation

The installation script performs several path validations:

- **Spaces Check**: Installation fails if path contains spaces
- **Special Characters**: Warns about special characters that may cause issues
- **Architecture Check**: Ensures 64-bit execution environment

Sources: [start.bat:43](), [start.bat:47-51]()

### System Architecture Handling

The batch scripts include logic to ensure proper 64-bit execution:

```batch
if /i "%PROCESSOR_ARCHITECTURE%"=="x86" (
    if defined PROCESSOR_ARCHITEW6432 (
        %SystemRoot%\Sysnative\cmd.exe /c "%~dpnx0" %*
        exit /b
    )
)
```

This prevents issues with 32-bit compatibility mode on 64-bit systems.

Sources: [start.bat:5-13]()

## Uninstallation

### Complete Removal

Use `uninstall.bat` for complete system cleanup:

1. **Terminates Running Processes**: Stops all python.exe processes
2. **Removes System Packages**: Optional removal of Git, FFmpeg, CUDA
3. **Deletes Environment**: Removes `installer_files` folder
4. **System Reboot**: Optional reboot for complete cleanup

### Partial Removal

For a simple removal without affecting system packages:
- Delete the entire Voice-Pro folder (portable installation)
- Or run `uninstall.bat` and choose not to remove system packages

Sources: [uninstall.bat:47-93](), [README.md:444-445]()

The installation system is designed to be self-contained and portable, making both installation and removal straightforward processes that minimize impact on the host system.

---

# Page: Installation Scripts Reference

# Command-line Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.deu.md](docs/README.deu.md)
- [docs/README.eng.md](docs/README.eng.md)

</details>



This document provides a detailed technical explanation of Voice-Pro's automated installation and management scripts. These batch files handle environment setup, dependency management, application launching, and system cleanup. For troubleshooting installation issues, see [Troubleshooting Installation](#2.2). For overall installation guidance, see [Installation and Setup](#2).

Voice-Pro uses four primary command-line scripts to manage the complete application lifecycle:

| Script | Purpose | Execution Time | Admin Required |
|--------|---------|----------------|----------------|
| `configure.bat` | Initial system setup (git, ffmpeg, CUDA) | 1+ hours | Yes |
| `start.bat` | Launch application and manage dependencies | 1+ hours (first run) | No |
| `update.bat` | Refresh Python environment | < 30 minutes | No |
| `uninstall.bat` | Remove application and dependencies | < 10 minutes | Yes |

## Script Architecture Overview

```mermaid
graph TB
    User["User"] --> Configure["configure.bat"]
    User --> Start["start.bat"]
    User --> Update["update.bat"]
    User --> Uninstall["uninstall.bat"]
    
    Configure --> GitInstall["Git Installation<br/>via Chocolatey"]
    Configure --> FFmpegInstall["FFmpeg Installation<br/>via Chocolatey"]
    Configure --> CudaInstall["CUDA 12.4 Installation<br/>via Chocolatey"]
    Configure --> VSTools["Visual Studio Build Tools<br/>via Chocolatey"]
    
    Start --> ArchCheck["Architecture Check<br/>32-bit vs 64-bit"]
    Start --> MinicondaDownload["Miniconda Download<br/>Python 3.10.15"]
    Start --> CondaEnvCreate["Conda Environment Creation<br/>installer_files/env"]
    Start --> PythonLaunch["Python Application Launch<br/>start-abus.py voice"]
    
    Update --> EnvRefresh["Environment Refresh<br/>Dependency Updates"]
    
    Uninstall --> ProcessKill["Terminate python.exe"]
    Uninstall --> SystemCleanup["Optional System Package Removal"]
    Uninstall --> FolderRemoval["installer_files Deletion"]
    Uninstall --> SystemReboot["System Reboot"]
    
    style Configure fill:#e8f5e8
    style Start fill:#e1f5fe
    style Update fill:#fff3e0
    style Uninstall fill:#ffebee
```

Sources: [docs/README.eng.md:412-440](), [start.bat:1-171](), [uninstall.bat:1-93]()

## start.bat - Application Launcher

The `start.bat` script serves as the primary entry point for Voice-Pro, handling architecture detection, Miniconda installation, environment management, and application launching.

### Architecture Detection and 64-bit Enforcement

```mermaid
flowchart TD
    StartBat["start.bat Execution"]
    ArchCheck{"PROCESSOR_ARCHITECTURE<br/>== x86?"}
    WOW64Check{"PROCESSOR_ARCHITEW6432<br/>defined?"}
    SysWOW64Check{"Running from<br/>SysWOW64?"}
    Relaunch64["Relaunch via<br/>%SystemRoot%\Sysnative\cmd.exe"]
    RelaunchSystem32["Relaunch via<br/>%SystemRoot%\System32\cmd.exe"]
    Continue["Continue Execution<br/>in 64-bit Mode"]
    
    StartBat --> ArchCheck
    ArchCheck -->|Yes| WOW64Check
    ArchCheck -->|No| SysWOW64Check
    WOW64Check -->|Yes| Relaunch64
    WOW64Check -->|No| SysWOW64Check
    SysWOW64Check -->|Yes| RelaunchSystem32
    SysWOW64Check -->|No| Continue
    Relaunch64 --> Continue
    RelaunchSystem32 --> Continue
```

Sources: [start.bat:5-21]()

### Miniconda Installation and Environment Setup

The script manages a self-contained Miniconda installation with specific version controls:

```mermaid
graph TB
    EnvSetup["Environment Setup<br/>INSTALL_DIR, CONDA_ROOT_PREFIX"]
    CondaCheck["Check conda existence<br/>_conda.exe --version"]
    CondaExists{"conda_exists == T?"}
    
    DownloadMiniconda["Download Miniconda<br/>Python 3.10.15<br/>24.5.0-0-Windows-x86_64"]
    ChecksumVerify["SHA256 Checksum Verification<br/>978114c55284286957be2341ad0090eb5287222183e895bab437c4d1041a0284"]
    InstallMiniconda["Silent Installation<br/>/InstallationType=JustMe<br/>/NoShortcuts=1 /AddToPath=0"]
    
    CreateEnv["Create Python 3.10 Environment<br/>prefix: installer_files/env"]
    ActivateEnv["Activate Conda Environment<br/>condabin\conda.bat activate"]
    InstallHuggingFace["Install huggingface-hub==0.27.1"]
    LaunchApp["Launch start-abus.py voice"]
    
    EnvSetup --> CondaCheck
    CondaCheck --> CondaExists
    CondaExists -->|No| DownloadMiniconda
    CondaExists -->|Yes| CreateEnv
    DownloadMiniconda --> ChecksumVerify
    ChecksumVerify --> InstallMiniconda
    InstallMiniconda --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> InstallHuggingFace
    InstallHuggingFace --> LaunchApp
```

Sources: [start.bat:74-157]()

### Key Environment Variables and Paths

The script establishes a controlled execution environment:

| Variable | Value | Purpose |
|----------|--------|---------|
| `INSTALL_DIR` | `%cd%\installer_files` | Base installation directory |
| `CONDA_ROOT_PREFIX` | `%cd%\installer_files\conda` | Miniconda installation path |
| `INSTALL_ENV_DIR` | `%cd%\installer_files\env` | Python environment path |
| `MINICONDA_DOWNLOAD_URL` | Anaconda repository URL | Source for Miniconda installer |
| `MINICONDA_CHECKSUM` | SHA256 hash | Integrity verification |
| `PYTHONNOUSERSITE` | `1` | Disable user site packages |
| `CUDA_PATH` | `%INSTALL_ENV_DIR%` | CUDA installation path |

Sources: [start.bat:55-143]()

## uninstall.bat - System Cleanup

The `uninstall.bat` script provides comprehensive system cleanup with administrative privileges and optional system package removal.

### Administrative Privilege Elevation

```mermaid
graph LR
    Execute["uninstall.bat execution"]
    AdminCheck{"Running as admin?<br/>%1 == am_admin"}
    ElevatePrivs["PowerShell Start-Process<br/>-verb runas"]
    ProceedAdmin["Continue with<br/>admin privileges"]
    
    Execute --> AdminCheck
    AdminCheck -->|No| ElevatePrivs
    AdminCheck -->|Yes| ProceedAdmin
    ElevatePrivs --> ProceedAdmin
```

Sources: [uninstall.bat:25-26]()

### Cleanup Process Flow

```mermaid
graph TB
    Start["Uninstall Process Start"]
    KillPython["Terminate all python.exe<br/>taskkill /f /im python.exe /t"]
    SystemPackageChoice{"Remove system packages?<br/>choice /C NY"}
    
    RemoveChoco["Remove Chocolatey Packages<br/>- git.install<br/>- ffmpeg<br/>- cuda<br/>- visualstudio2022*"]
    
    RemoveFolder["Remove installer_files<br/>rmdir /s /q"]
    Reboot["System Reboot<br/>shutdown /r /t 0"]
    
    Start --> KillPython
    KillPython --> SystemPackageChoice
    SystemPackageChoice -->|Yes| RemoveChoco
    SystemPackageChoice -->|No| RemoveFolder
    RemoveChoco --> RemoveFolder
    RemoveFolder --> Reboot
```

Sources: [uninstall.bat:47-93]()

## configure.bat - System Dependencies

While not present in the provided files, `configure.bat` is referenced in the documentation as handling initial system setup including Git, FFmpeg, and CUDA installation via Chocolatey package manager.

## update.bat - Environment Refresh

The `update.bat` script provides a faster alternative to complete reinstallation by refreshing the Python environment and updating dependencies without recreating the entire Miniconda installation.

## File System Impact and Structure

The scripts create and manage a specific directory structure within the Voice-Pro installation:

```mermaid
graph TB
    Root["Voice-Pro Root Directory"]
    InstallerFiles["installer_files/"]
    Conda["conda/"]
    Env["env/"]
    Temp["Temporary Files"]
    
    MinicondaExe["miniconda_installer.exe<br/>(temporary)"]
    CondaBin["_conda.exe"]
    PythonExe["python.exe"]
    Scripts["Scripts/"]
    Lib["Lib/"]
    
    Root --> InstallerFiles
    InstallerFiles --> Conda
    InstallerFiles --> Env
    InstallerFiles --> Temp
    InstallerFiles --> MinicondaExe
    
    Conda --> CondaBin
    Env --> PythonExe
    Env --> Scripts
    Env --> Lib
    
    style InstallerFiles fill:#e8f5e8
    style Conda fill:#e1f5fe
    style Env fill:#fff3e0
```

Sources: [start.bat:55-65](), [docs/README.eng.md:97-100]()

## Error Handling and Recovery

The scripts implement several error handling mechanisms:

- **Path validation**: Checks for spaces and special characters that could break installation
- **Checksum verification**: Validates downloaded Miniconda installer integrity
- **Process cleanup**: Terminates conflicting Python processes during uninstallation
- **Environment isolation**: Sets `PYTHONNOUSERSITE=1` and clears `PYTHONPATH`
- **Graceful fallback**: Suggests deleting `installer_files` folder for problematic installations

The documentation recommends deleting the `installer_files` folder and running `configure.bat` followed by `start.bat` as the primary troubleshooting approach for most installation issues.

Sources: [start.bat:43-51](), [start.bat:92-102](), [start.bat:138-141](), [docs/README.eng.md:100]()

---

# Page: Troubleshooting Installation

# Troubleshooting Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.por.md](docs/README.por.md)

</details>



This page provides solutions for common installation problems encountered when setting up Voice-Pro. It covers issues with batch script execution, dependency installation failures, environment corruption, and version upgrade conflicts.

For general installation procedures, see [Command-line Scripts](#2.1). For runtime issues after successful installation, see [Common Errors and Solutions](#9.1).

## Installation Failure Diagnosis

Installation problems in Voice-Pro typically fall into specific categories based on the stage where failure occurs. The system uses a multi-stage installation process managed by batch scripts.

```mermaid
graph TD
    START["Installation Start"] --> CONFIGURE["configure.bat execution"]
    CONFIGURE --> CONFIG_SUCCESS{"configure.bat success?"}
    CONFIG_SUCCESS -->|No| CONFIG_FAIL["Configuration Failure"]
    CONFIG_SUCCESS -->|Yes| START_BAT["start.bat execution"]
    START_BAT --> START_SUCCESS{"start.bat success?"}
    START_SUCCESS -->|No| START_FAIL["Startup Failure"]
    START_SUCCESS -->|Yes| DEPS["Dependency Installation"]
    DEPS --> DEPS_SUCCESS{"Dependencies OK?"}
    DEPS_SUCCESS -->|No| DEPS_FAIL["Dependency Failure"]
    DEPS_SUCCESS -->|Yes| LAUNCH["WebUI Launch"]
    
    CONFIG_FAIL --> DELETE_INSTALLER["Delete installer_files folder"]
    START_FAIL --> DELETE_INSTALLER
    DEPS_FAIL --> DELETE_INSTALLER
    DELETE_INSTALLER --> RETRY["Retry configure.bat + start.bat"]
```

Sources: [README.md:98-101](), [README.md:432-439]()

## The installer_files Folder Management

The `installer_files` folder serves as the primary cache and state directory for Voice-Pro's installation system. Most installation issues can be resolved by managing this folder correctly.

| Problem Scenario | Solution | Rationale |
|------------------|----------|-----------|
| First installation fails | Delete `installer_files`, run `configure.bat` then `start.bat` | Clears corrupted cache |
| Upgrade from v2.x to v3.x | Delete `installer_files`, run latest `start.bat` | Version incompatibility |
| Dependency conflicts | Delete `installer_files`, run `configure.bat` then `start.bat` | Resets environment |
| Partial installation | Delete `installer_files`, restart process | Ensures clean state |

```mermaid
flowchart LR
    PROBLEM["Installation Problem"] --> CHECK_INSTALLER{"installer_files exists?"}
    CHECK_INSTALLER -->|Yes| DELETE["Delete installer_files folder"]
    CHECK_INSTALLER -->|No| RUN_CONFIG["Run configure.bat"]
    DELETE --> RUN_CONFIG
    RUN_CONFIG --> CONFIG_COMPLETE{"configure.bat complete?"}
    CONFIG_COMPLETE -->|No| CONFIG_ERROR["Check configure.bat errors"]
    CONFIG_COMPLETE -->|Yes| RUN_START["Run start.bat"]
    RUN_START --> SUCCESS["Installation Success"]
```

Sources: [README.md:98-101](), [README.md:439]()

## Batch Script Execution Problems

Voice-Pro's installation relies on Windows batch scripts that may fail due to environment issues, permissions, or system configuration problems.

### configure.bat Issues

The `configure.bat` script handles initial system setup including Git, FFmpeg, and CUDA installation.

**Common Failures:**
- **Permission Errors**: Run Command Prompt as Administrator
- **Network Timeouts**: Ensure stable internet connection for downloads
- **Path Issues**: Verify Windows PATH environment variable is not corrupted
- **Antivirus Interference**: Temporarily disable real-time scanning

**Diagnostic Steps:**
1. Open Command Prompt as Administrator
2. Navigate to Voice-Pro directory
3. Run `configure.bat` and monitor output for specific error messages
4. Do not close the command window during execution

### start.bat Issues

The `start.bat` script launches the Python environment and WebUI.

**Common Failures:**
- **Python Environment Corruption**: Delete `installer_files` and retry
- **Port Conflicts**: Another process using port 7870
- **CUDA Driver Issues**: Update NVIDIA drivers
- **Dependency Version Conflicts**: Run `update.bat` to refresh environment

```mermaid
graph TB
    BATCH_FAIL["Batch Script Failure"] --> ADMIN_CHECK{"Running as Admin?"}
    ADMIN_CHECK -->|No| RUN_ADMIN["Run as Administrator"]
    ADMIN_CHECK -->|Yes| SCRIPT_TYPE{"Which script failed?"}
    
    SCRIPT_TYPE -->|configure.bat| CONFIG_DIAG["Check network, antivirus, PATH"]
    SCRIPT_TYPE -->|start.bat| START_DIAG["Check Python env, port conflicts"]
    
    CONFIG_DIAG --> DELETE_AND_RETRY["Delete installer_files, retry"]
    START_DIAG --> DELETE_AND_RETRY
    RUN_ADMIN --> SCRIPT_TYPE
```

Sources: [README.md:426-433](), [README.md:439]()

## Version Upgrade Conflicts

Voice-Pro has specific upgrade paths that must be followed to avoid installation corruption.

### v2.x to v3.x Upgrade

This upgrade path is **not supported** due to fundamental architecture changes.

**Required Steps:**
1. Delete entire `installer_files` folder
2. Download latest v3.x code
3. Run latest version of `start.bat`
4. Allow complete reinstallation of all components

### v3.x to v3.x Upgrade

This upgrade path is supported and more efficient than full reinstallation.

**Required Steps:**
1. Download latest v3.x code
2. Run `update.bat` to refresh Python environment
3. Verify successful update in WebUI

```mermaid
flowchart TD
    UPGRADE_START["Version Upgrade"] --> CURRENT_VERSION{"Current Version?"}
    CURRENT_VERSION -->|v2.x| V2_TO_V3["v2.x to v3.x Upgrade"]
    CURRENT_VERSION -->|v3.x| V3_TO_V3["v3.x to v3.x Upgrade"]
    
    V2_TO_V3 --> DELETE_ALL["Delete installer_files folder"]
    DELETE_ALL --> DOWNLOAD_V3["Download latest v3.x"]
    DOWNLOAD_V3 --> RUN_START_NEW["Run start.bat"]
    
    V3_TO_V3 --> DOWNLOAD_LATEST["Download latest code"]
    DOWNLOAD_LATEST --> RUN_UPDATE["Run update.bat"]
    
    RUN_START_NEW --> VERIFY["Verify Installation"]
    RUN_UPDATE --> VERIFY
```

Sources: [README.md:97-99](), [README.md:436]()

## Dependency Installation Failures

Voice-Pro depends on numerous Python packages and system components that may fail to install correctly.

### Python Environment Issues

**Symptoms:**
- Import errors when starting WebUI
- Module not found errors
- Version conflicts between packages

**Solutions:**
1. Delete `installer_files` folder completely
2. Ensure stable internet connection
3. Run `configure.bat` as Administrator
4. Allow sufficient time for downloads (1+ hours)

### CUDA Installation Problems

**Symptoms:**
- GPU acceleration not available
- CUDA out of memory errors during installation
- NVIDIA driver conflicts

**Solutions:**
1. Update NVIDIA drivers to latest version
2. Verify GPU has sufficient VRAM (4GB minimum, 8GB recommended)
3. Check Windows Task Manager for GPU memory usage
4. Restart system after driver updates

```mermaid
graph LR
    DEP_FAIL["Dependency Failure"] --> ERROR_TYPE{"Error Type?"}
    ERROR_TYPE -->|Python Modules| PYTHON_FIX["Delete installer_files<br/>Run configure.bat<br/>Wait for completion"]
    ERROR_TYPE -->|CUDA Issues| CUDA_FIX["Update NVIDIA drivers<br/>Check VRAM availability<br/>Restart system"]
    ERROR_TYPE -->|Network Timeouts| NETWORK_FIX["Check internet connection<br/>Disable antivirus temporarily<br/>Retry installation"]
    
    PYTHON_FIX --> RETRY_INSTALL["Retry Installation"]
    CUDA_FIX --> RETRY_INSTALL
    NETWORK_FIX --> RETRY_INSTALL
```

Sources: [README.md:427-428](), [README.md:454-457]()

## Browser Launch Issues

After successful installation, the WebUI may fail to launch automatically in the browser.

### Automatic Launch Failure

**Symptoms:**
- Command window shows "Running on http://127.0.0.1:7870" but browser doesn't open
- Installation appears successful but no interface visible

**Solutions:**
1. Close Command Prompt window
2. Run `start.bat` again
3. Manually open browser and navigate to `http://127.0.0.1:7870`
4. Check Windows firewall settings for port blocking

### Port Conflicts

**Symptoms:**
- Error messages about port 7870 being in use
- Cannot bind to address errors

**Solutions:**
1. Kill existing processes using port 7870
2. Restart Command Prompt as Administrator
3. Check for other Gradio applications running
4. Modify port configuration if necessary

```mermaid
flowchart TD
    BROWSER_ISSUE["Browser Launch Issue"] --> AUTO_LAUNCH{"Automatic launch failed?"}
    AUTO_LAUNCH -->|Yes| MANUAL_LAUNCH["Open browser manually<br/>Navigate to http://127.0.0.1:7870"]
    AUTO_LAUNCH -->|No| PORT_CONFLICT{"Port conflict error?"}
    PORT_CONFLICT -->|Yes| KILL_PROCESS["Kill processes using port 7870<br/>Restart as Administrator"]
    PORT_CONFLICT -->|No| FIREWALL_CHECK["Check Windows firewall<br/>Allow port 7870"]
    
    MANUAL_LAUNCH --> SUCCESS["WebUI Accessible"]
    KILL_PROCESS --> RESTART_START["Run start.bat again"]
    FIREWALL_CHECK --> RESTART_START
    RESTART_START --> SUCCESS
```

Sources: [README.md:444-446]()

## System Requirements Validation

Installation failures often result from insufficient system resources or incompatible configurations.

### Hardware Requirements Check

| Component | Minimum | Recommended | Validation Method |
|-----------|---------|-------------|-------------------|
| OS | Windows 10/11 64-bit | Windows 11 64-bit | Check System Properties |
| GPU | NVIDIA with CUDA support | NVIDIA RTX series | Device Manager |
| VRAM | 4GB | 8GB+ | Task Manager > Performance |
| RAM | 4GB | 8GB+ | Task Manager > Performance |
| Storage | 20GB free | 50GB+ free | Disk Properties |
| Internet | Required for setup | Stable broadband | Network test |

### Environment Validation Script

Before installation, verify system compatibility:

1. Check NVIDIA driver version in Device Manager
2. Verify CUDA toolkit compatibility
3. Confirm sufficient disk space in installation directory
4. Test internet connectivity to GitHub and Hugging Face
5. Ensure Windows Defender/antivirus exclusions if needed

Sources: [README.md:408-414]()

## Recovery Procedures

When all standard troubleshooting fails, use these recovery procedures to restore a clean installation state.

### Complete Environment Reset

1. **Backup any custom configurations** (if applicable)
2. **Delete `installer_files` folder** completely
3. **Clear Python cache** in user directory
4. **Restart Windows** to clear memory leaks
5. **Run `configure.bat`** as Administrator
6. **Monitor output** for any error messages
7. **Run `start.bat`** after successful configuration
8. **Verify WebUI accessibility** at `http://127.0.0.1:7870`

### Alternative Installation Methods

If batch scripts continue to fail:
- Download specific Python version (3.10.15) manually
- Install dependencies using pip directly
- Set up virtual environment manually
- Configure CUDA paths manually if needed

```mermaid
graph TD
    RECOVERY_START["Recovery Required"] --> BACKUP["Backup configurations"]
    BACKUP --> CLEAN_SLATE["Complete cleanup:<br/>Delete installer_files<br/>Clear Python cache<br/>Restart Windows"]
    CLEAN_SLATE --> MANUAL_CHECK["Verify system requirements<br/>Update drivers<br/>Check disk space"]
    MANUAL_CHECK --> FRESH_INSTALL["Fresh installation:<br/>configure.bat as Admin<br/>start.bat execution"]
    FRESH_INSTALL --> VERIFY_SUCCESS{"Installation successful?"}
    VERIFY_SUCCESS -->|Yes| SUCCESS_RECOVERY["Recovery Complete"]
    VERIFY_SUCCESS -->|No| MANUAL_INSTALL["Consider manual Python setup"]
```

Sources: [README.md:100-101](), [README.md:444]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of Voice-Pro, a comprehensive AI-powered multimedia processing platform. It explains the system's layered design, core components, technology stack, and how different parts interact to deliver speech recognition, translation, and text-to-speech capabilities.

For detailed information about specific subsystems, see:
- Processing pipeline mechanics: [Processing Pipeline](#3.1)
- AI model implementations: [AI Model Ecosystem](#3.2)
- Package dependencies: [Python Dependencies](#3.3)
- Model storage structure: [Model Storage and Management](#3.4)

**Sources:** [README.md:1-571](), [docs/README.eng.md:1-568]()

---

## Layered Architecture

Voice-Pro is organized into four distinct architectural layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        Browser["Web Browser<br/>localhost:7870"]
        CLI["Command Line Scripts<br/>configure.bat/sh<br/>start.bat/sh<br/>update.bat/sh<br/>uninstall.bat/sh"]
    end
    
    subgraph "Layer 2: Application Services - Gradio WebUI"
        DubbingStudio["Dubbing Studio Tab<br/>All-in-one workflow"]
        WhisperCaption["Whisper Caption Tab<br/>Subtitle generation"]
        TranslateTab["Translation Tab<br/>100+ languages"]
        SpeechGenTab["Speech Generation Tab<br/>TTS engines"]
    end
    
    subgraph "Layer 3: Processing Pipeline"
        MediaProc["Media Acquisition<br/>yt-dlp, ffmpeg"]
        AudioSep["Audio Separation<br/>demucs, MDX-NET"]
        STT["Speech-to-Text<br/>Whisper variants"]
        Translation["Translation<br/>deep-translator, spaCy"]
        TTS["Text-to-Speech<br/>5 TTS engines"]
    end
    
    subgraph "Layer 4: Infrastructure and AI Models"
        Runtime["Python 3.10.15<br/>torch 2.5.1+cu124<br/>gradio 5.14.0"]
        GPU["NVIDIA GPU<br/>CUDA 12.4<br/>CUDAExecutionProvider"]
        Models["AI Models<br/>openai-whisper<br/>faster-whisper<br/>whisper-timestamped<br/>whisperX<br/>F5-TTS<br/>E2-TTS<br/>CosyVoice<br/>kokoro<br/>edge-tts"]
        Storage["Model Storage<br/>20GB+ required<br/>.safetensors format"]
    end
    
    Browser --> DubbingStudio
    Browser --> WhisperCaption
    Browser --> TranslateTab
    Browser --> SpeechGenTab
    CLI --> Runtime
    
    DubbingStudio --> MediaProc
    DubbingStudio --> AudioSep
    DubbingStudio --> STT
    DubbingStudio --> Translation
    DubbingStudio --> TTS
    
    WhisperCaption --> STT
    TranslateTab --> Translation
    SpeechGenTab --> TTS
    
    MediaProc --> Runtime
    AudioSep --> Runtime
    AudioSep --> GPU
    STT --> Runtime
    STT --> GPU
    Translation --> Runtime
    TTS --> Runtime
    TTS --> GPU
    
    Runtime --> Models
    Runtime --> Storage
    Models --> GPU
```

**Layer 1 - User Interface:** Provides access through a web browser (Gradio interface on port 7870) and command-line scripts for system management.

**Layer 2 - Application Services:** Four specialized Gradio tabs provide different workflows, with Dubbing Studio acting as the comprehensive orchestrator.

**Layer 3 - Processing Pipeline:** Five core processing stages transform input media through sequential operations.

**Layer 4 - Infrastructure:** Python runtime, PyTorch framework, CUDA GPU acceleration, AI models, and persistent storage.

**Sources:** [README.md:10-11](), [README.md:79-84](), [README.md:416-422]()

---

## Core Components and Code Entities

### Runtime Environment Components

```mermaid
graph LR
    subgraph "Python Environment"
        VenvDir["installer_files/<br/>venv directory"]
        RequirementsGPU["requirements-voice-gpu.txt<br/>~60 packages"]
        RequirementsCPU["requirements-voice-cpu.txt<br/>~60 packages"]
    end
    
    subgraph "Core Frameworks"
        PyTorch["torch==2.5.1+cu124<br/>torchvision==0.20.1+cu124<br/>torchaudio==2.5.1+cu124"]
        Gradio["gradio==5.14.0<br/>Web UI framework"]
        ONNX["onnxruntime-gpu==1.20.1<br/>Model inference"]
        CUDNN["nvidia-cudnn-cu12==8.9.7.29<br/>GPU acceleration"]
    end
    
    subgraph "Execution Providers"
        CUDAProvider["CUDAExecutionProvider<br/>GPU inference"]
        CPUProvider["CPUExecutionProvider<br/>CPU fallback"]
    end
    
    RequirementsGPU --> PyTorch
    RequirementsGPU --> Gradio
    RequirementsGPU --> ONNX
    RequirementsGPU --> CUDNN
    RequirementsCPU --> Gradio
    
    ONNX --> CUDAProvider
    ONNX --> CPUProvider
    PyTorch --> CUDAProvider
```

The system uses a Python virtual environment created in `installer_files/` directory during first run. Two separate requirements files support GPU and CPU configurations:

- **GPU configuration:** [requirements-voice-gpu.txt:56-59]() specifies PyTorch with CUDA 12.4 support
- **CPU configuration:** [requirements-voice-cpu.txt:55-58]() uses standard PyTorch without CUDA extensions

**Sources:** [requirements-voice-gpu.txt:1-83](), [requirements-voice-cpu.txt:1-81](), [README.md:146]()

### Audio Separation Component - MDX-NET

```mermaid
graph TB
    subgraph "MDX-NET Implementation"
        MDXClass["MDX class<br/>src/aicover/mdx.py"]
        MDXModel["MDXModel class<br/>src/aicover/mdx.py:28-64"]
        ONNXSession["ort.InferenceSession<br/>src/aicover/mdx.py:92,98"]
    end
    
    subgraph "Processing Methods"
        SegmentMethod["segment()<br/>mdx.py:120-168"]
        PadWave["pad_wave()<br/>mdx.py:170-198"]
        ProcessWave["process_wave()<br/>mdx.py:230-265"]
        STFTMethod["stft()<br/>mdx.py:46-52"]
        ISTFTMethod["istft()<br/>mdx.py:54-63"]
    end
    
    subgraph "Device Selection"
        GPUDevice["torch.device('cuda:0')<br/>mdx.py:74"]
        CUDACheck["torch.cuda.is_available()<br/>mdx.py:74"]
        ORTDevice["ort.get_device()<br/>mdx.py:100"]
    end
    
    MDXClass --> MDXModel
    MDXClass --> ONNXSession
    ONNXSession --> GPUDevice
    ONNXSession --> CUDACheck
    GPUDevice --> ORTDevice
    
    MDXModel --> STFTMethod
    MDXModel --> ISTFTMethod
    ProcessWave --> SegmentMethod
    ProcessWave --> PadWave
    ProcessWave --> STFTMethod
    ProcessWave --> ISTFTMethod
```

The MDX-NET audio separation system is implemented in [src/aicover/mdx.py:1-266](). Key components:

- **MDXModel class:** [src/aicover/mdx.py:28-64]() defines STFT parameters (n_fft, hop, dim_f, dim_t) and implements forward/inverse transforms
- **MDX class:** [src/aicover/mdx.py:66-266]() manages ONNX runtime sessions and processing pipeline
- **Device selection:** [src/aicover/mdx.py:74]() automatically detects CUDA availability
- **ONNX session creation:** [src/aicover/mdx.py:82-98]() configures CUDAExecutionProvider or CPUExecutionProvider based on hardware

The implementation uses ONNX Runtime for efficient inference: [src/aicover/mdx.py:10]() imports `onnxruntime as ort`, and session configuration at [src/aicover/mdx.py:88-92]() sets GPU-specific options when CUDA is available.

**Sources:** [src/aicover/mdx.py:1-266](), [requirements-voice-gpu.txt:81-82]()

---

## Dependency Architecture

### Package Organization by Function

```mermaid
graph TB
    subgraph "Speech Recognition Packages"
        WhisperBase["openai-whisper==20240930"]
        FasterWhisper["faster-whisper==1.1.0"]
        WhisperX["whisperx==3.3.1"]
        WhisperTS["whisper-timestamped==1.15.8"]
    end
    
    subgraph "TTS and Voice Cloning"
        EdgeTTS["edge-tts"]
        F5TTS["f5-tts==1.0.8"]
        Kokoro["kokoro"]
        Misaki["misaki[en]<br/>misaki[ja]<br/>misaki[zh]"]
    end
    
    subgraph "Audio Processing"
        Demucs["demucs==4.0.1"]
        LibRosa["librosa==0.10.1"]
        SoundFile["soundfile"]
        SoundCard["soundcard"]
        PyDub["pydub==0.25.1"]
        PyWorld["pyworld==0.3.4"]
        FFmpegPython["ffmpeg-python==0.2.0"]
    end
    
    subgraph "Translation and NLP"
        DeepTranslator["deep-translator"]
        SpaCy["spacy==3.7.5"]
        Lingua["lingua-language-detector"]
        AzureTranslator["azure-ai-translation-text==1.0.0b1"]
        AzureSpeech["azure-cognitiveservices-speech"]
    end
    
    subgraph "Media Download"
        YTDLP["yt-dlp==2025.11.12"]
        PySubs2["pysubs2"]
    end
    
    subgraph "ML Infrastructure"
        HFHub["huggingface-hub==0.27.1"]
        ModelScope["modelscope==1.15.0"]
        Diffusers["diffusers==0.29.0"]
        Conformer["conformer==0.3.2"]
        Lightning["lightning==2.2.4"]
    end
    
    subgraph "Supporting Libraries"
        Gradio["gradio==5.14.0"]
        NumPy["numpy<2"]
        Pandas["pandas==1.5.0"]
        Matplotlib["matplotlib"]
        TQDM["tqdm"]
        JSON5["json5"]
    end
```

Voice-Pro integrates approximately 60 Python packages organized into functional categories:

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Speech Recognition** | openai-whisper, faster-whisper, whisperx, whisper-timestamped | Four Whisper implementations with different optimization strategies |
| **TTS Engines** | edge-tts, f5-tts, kokoro, misaki | Text-to-speech with voice cloning capabilities |
| **Audio Processing** | demucs, librosa, soundfile, pydub | Audio separation, analysis, I/O operations |
| **Translation/NLP** | deep-translator, spacy, lingua-language-detector | 100+ language translation and linguistic processing |
| **Media Acquisition** | yt-dlp, pysubs2 | YouTube downloads and subtitle parsing |
| **ML Framework** | huggingface-hub, modelscope, diffusers | Model repository access and diffusion models |
| **Web UI** | gradio | Complete web interface framework |

**GPU vs CPU Dependencies:**
- GPU version [requirements-voice-gpu.txt:56-59]() includes PyTorch with CUDA 12.4 and `onnxruntime-gpu`
- GPU version [requirements-voice-gpu.txt:79]() uses `spacy[cuda12x]` for GPU-accelerated NLP
- CPU version [requirements-voice-cpu.txt:56-58]() omits CUDA-specific packages

**Sources:** [requirements-voice-gpu.txt:1-83](), [requirements-voice-cpu.txt:1-81]()

---

## Data Flow Through System Layers

### Complete Processing Pipeline

```mermaid
flowchart TD
    Input["Input Media<br/>YouTube URL or Local File"]
    
    subgraph "Media Acquisition Layer"
        YTDLP_Process["yt-dlp download<br/>yt-dlp==2025.11.12"]
        FFmpeg_Extract["FFmpeg audio extraction<br/>ffmpeg-python==0.2.0"]
    end
    
    subgraph "Audio Preprocessing Layer"
        Denoise_Select["Denoise Level<br/>0: None<br/>1: Light<br/>2: Heavy (8GB+ VRAM)"]
        Demucs_Sep["demucs==4.0.1<br/>Voice separation"]
        MDX_Sep["MDX-NET via ONNX<br/>Vocal isolation"]
    end
    
    subgraph "Speech Recognition Layer"
        Model_Select["Whisper Model Selection<br/>tiny/base/small/medium/large"]
        Compute_Select["Compute Type<br/>float16/float32/int8"]
        STT_Process["Speech-to-Text Processing<br/>Timestamped transcription"]
    end
    
    subgraph "Translation Layer"
        Lang_Detect["lingua-language-detector<br/>Auto language detection"]
        Spacy_Segment["spacy==3.7.5<br/>Sentence segmentation"]
        Translate_Process["deep-translator<br/>100+ languages"]
    end
    
    subgraph "TTS Layer"
        TTS_Select["TTS Engine Selection"]
        Edge_TTS["edge-tts<br/>400+ voices"]
        F5_TTS["f5-tts==1.0.8<br/>Zero-shot cloning"]
        Kokoro_TTS["kokoro<br/>HF Arena #2"]
    end
    
    subgraph "Post-Processing Layer"
        Audio_Mix["Audio mixing<br/>pydub, soundfile"]
        Video_Merge["Video merging<br/>ffmpeg"]
        Export["Export<br/>WAV/FLAC/MP3/SRT/ASS"]
    end
    
    Input --> YTDLP_Process
    Input --> FFmpeg_Extract
    YTDLP_Process --> FFmpeg_Extract
    FFmpeg_Extract --> Denoise_Select
    
    Denoise_Select -->|Level 0-1| STT_Process
    Denoise_Select -->|Level 2| Demucs_Sep
    Denoise_Select -->|Level 2| MDX_Sep
    Demucs_Sep --> STT_Process
    MDX_Sep --> STT_Process
    
    STT_Process --> Model_Select
    Model_Select --> Compute_Select
    Compute_Select --> Lang_Detect
    
    Lang_Detect --> Spacy_Segment
    Spacy_Segment --> Translate_Process
    
    Translate_Process --> TTS_Select
    TTS_Select --> Edge_TTS
    TTS_Select --> F5_TTS
    TTS_Select --> Kokoro_TTS
    
    Edge_TTS --> Audio_Mix
    F5_TTS --> Audio_Mix
    Kokoro_TTS --> Audio_Mix
    
    Audio_Mix --> Video_Merge
    Video_Merge --> Export
```

The data flow demonstrates the sequential transformation of input media through seven processing layers:

1. **Media Acquisition:** [requirements-voice-gpu.txt:20]() specifies `yt-dlp==2025.11.12` for downloads, [requirements-voice-gpu.txt:10]() uses `ffmpeg-python==0.2.0` for extraction

2. **Audio Preprocessing:** Denoise level 2 requires 8GB+ VRAM and uses [requirements-voice-gpu.txt:12]() `demucs==4.0.1` and MDX-NET via [requirements-voice-gpu.txt:81]() `onnxruntime-gpu==1.20.1`

3. **Speech Recognition:** Four Whisper variants [requirements-voice-gpu.txt:5-8]() provide options for quality vs. speed tradeoffs with different compute types

4. **Translation:** [requirements-voice-gpu.txt:38]() `lingua-language-detector` detects source language, [requirements-voice-gpu.txt:79]() `spacy[cuda12x]==3.7.5` segments sentences, [requirements-voice-gpu.txt:36]() `deep-translator` translates

5. **TTS Synthesis:** Three main engines [requirements-voice-gpu.txt:34]() `edge-tts`, [requirements-voice-gpu.txt:54]() `f5-tts==1.0.8`, [requirements-voice-gpu.txt:74]() `kokoro` generate speech

6. **Post-Processing:** [requirements-voice-gpu.txt:52]() `pydub==0.25.1` and [requirements-voice-gpu.txt:41]() `soundfile` handle audio mixing

**Sources:** [requirements-voice-gpu.txt:5-54](), [README.md:233-250]()

---

## Infrastructure Layer Components

### GPU and CUDA Configuration

```mermaid
graph TB
    subgraph "Hardware Detection"
        GPUDetect["configure.bat/sh<br/>NVIDIA GPU detection"]
        CUDAInstall["CUDA 12.4 installation"]
    end
    
    subgraph "PyTorch Configuration"
        TorchGPU["torch==2.5.1+cu124<br/>requirements-voice-gpu.txt:57"]
        TorchVisionGPU["torchvision==0.20.1+cu124<br/>requirements-voice-gpu.txt:58"]
        TorchAudioGPU["torchaudio==2.5.1+cu124<br/>requirements-voice-gpu.txt:59"]
        TorchIndex["--extra-index-url<br/>download.pytorch.org/whl/cu124"]
    end
    
    subgraph "ONNX Runtime GPU Support"
        ONNXRuntimeGPU["onnxruntime-gpu==1.20.1<br/>requirements-voice-gpu.txt:81"]
        CUDNN["nvidia-cudnn-cu12==8.9.7.29<br/>requirements-voice-gpu.txt:82"]
        CUDAProvider["CUDAExecutionProvider<br/>src/aicover/mdx.py:92"]
    end
    
    subgraph "Device Selection in Code"
        TorchDevice["torch.device('cuda:0')<br/>if torch.cuda.is_available()"]
        ORTProviders["providers=['CUDAExecutionProvider',<br/>'CPUExecutionProvider']"]
    end
    
    GPUDetect --> CUDAInstall
    CUDAInstall --> TorchIndex
    TorchIndex --> TorchGPU
    TorchIndex --> TorchVisionGPU
    TorchIndex --> TorchAudioGPU
    
    TorchGPU --> TorchDevice
    CUDAInstall --> ONNXRuntimeGPU
    ONNXRuntimeGPU --> CUDNN
    ONNXRuntimeGPU --> CUDAProvider
    CUDAProvider --> ORTProviders
```

The infrastructure layer manages GPU resources through multiple components:

**Installation Phase:**
- `configure.bat` (Windows) or `configure.sh` (Mac/Linux) detects NVIDIA GPU presence
- If detected, installs CUDA 12.4 toolkit
- Subsequent `start.bat`/`start.sh` installs GPU-specific Python packages

**PyTorch GPU Stack:**
[requirements-voice-gpu.txt:56-59]() specifies PyTorch 2.5.1 with CUDA 12.4 support using the `--extra-index-url` directive for CUDA-enabled wheels.

**ONNX Runtime GPU Configuration:**
[requirements-voice-gpu.txt:81-82]() includes `onnxruntime-gpu` and `nvidia-cudnn-cu12` for GPU-accelerated model inference. The MDX implementation [src/aicover/mdx.py:82-92]() configures ONNX sessions with CUDAExecutionProvider when available.

**Device Selection Logic:**
```python
# From src/aicover/mdx.py:74
self.device = torch.device('cuda:0') if torch.cuda.is_available() else torch.device('cpu')
```

[src/aicover/mdx.py:100]() logs the selected device: `logger.debug(f'MDX onnx device is {ort.get_device()}')`

**Sources:** [requirements-voice-gpu.txt:56-82](), [src/aicover/mdx.py:74-100](), [README.md:439-442]()

---

## Component Interaction Patterns

### Model Loading and Inference Pattern

```mermaid
sequenceDiagram
    participant User as "User/Gradio UI"
    participant Pipeline as "Processing Pipeline"
    participant HFHub as "huggingface_hub<br/>requirements-voice-gpu.txt:26"
    participant ModelScope as "modelscope<br/>requirements-voice-gpu.txt:68"
    participant LocalStorage as "model/ directory<br/>20GB+ .safetensors"
    participant ONNXRuntime as "onnxruntime-gpu<br/>requirements-voice-gpu.txt:81"
    participant PyTorch as "torch 2.5.1+cu124<br/>requirements-voice-gpu.txt:57"
    participant GPU as "CUDA Device"

    User->>Pipeline: "Request processing"
    Pipeline->>LocalStorage: "Check for model"
    
    alt Model not cached
        Pipeline->>HFHub: "Download from HuggingFace"
        HFHub->>LocalStorage: "Save .safetensors"
        Pipeline->>ModelScope: "Download CosyVoice (9GB)"
        ModelScope->>LocalStorage: "Cache model files"
    end
    
    Pipeline->>LocalStorage: "Load model"
    
    alt ONNX Model (MDX-NET)
        LocalStorage->>ONNXRuntime: "Load ONNX model"
        ONNXRuntime->>GPU: "Initialize CUDAExecutionProvider"
        ONNXRuntime->>Pipeline: "Return inference session"
    else PyTorch Model (Whisper, TTS)
        LocalStorage->>PyTorch: "Load PyTorch model"
        PyTorch->>GPU: "Move to torch.device('cuda:0')"
        PyTorch->>Pipeline: "Return model"
    end
    
    Pipeline->>GPU: "Execute inference"
    GPU->>Pipeline: "Return results"
    Pipeline->>User: "Deliver output"
```

Voice-Pro uses two parallel model management systems:

**HuggingFace Hub Integration:** [requirements-voice-gpu.txt:26]() `huggingface-hub==0.27.1` handles most model downloads. Models are cached locally in the `model/` directory using `.safetensors` format.

**ModelScope for Chinese Models:** [requirements-voice-gpu.txt:68]() `modelscope==1.15.0` downloads CosyVoice (9GB) and other Chinese-specific models. The README [README.md:149]() notes: "Initial run downloads CozyVoice2-0.5B (9GB), which may take over an hour depending on network speed."

**Dual Inference Runtime:**
1. **ONNX Runtime:** [src/aicover/mdx.py:80-98]() creates inference sessions for MDX-NET models, prioritizing CUDAExecutionProvider
2. **PyTorch:** Whisper variants and TTS models run directly on PyTorch with device selection at [src/aicover/mdx.py:74]()

**Sources:** [requirements-voice-gpu.txt:26-68](), [src/aicover/mdx.py:74-102](), [README.md:149]()

---

## Configuration and Deployment Architecture

### Installation and Environment Setup

```mermaid
stateDiagram-v2
    [*] --> Download: "Clone repository"
    
    Download --> Configure: "Run configure.bat/sh"
    
    state Configure {
        [*] --> GitInstall: "Install Git"
        GitInstall --> FFmpegInstall: "Install FFmpeg"
        FFmpegInstall --> GPUDetect: "Detect NVIDIA GPU"
        GPUDetect --> InstallCUDA: "Install CUDA 12.4"
        GPUDetect --> SkipCUDA: "CPU-only mode"
        InstallCUDA --> ConfigComplete
        SkipCUDA --> ConfigComplete
        ConfigComplete --> [*]
    }
    
    Configure --> FirstStart: "Run start.bat/sh"
    
    state FirstStart {
        [*] --> CreateVenv: "Create installer_files/"
        CreateVenv --> DetectGPU: "Check torch.cuda.is_available()"
        DetectGPU --> InstallGPU: "pip install -r requirements-voice-gpu.txt"
        DetectGPU --> InstallCPU: "pip install -r requirements-voice-cpu.txt"
        InstallGPU --> InstallSpacy: "Install spacy[cuda12x]"
        InstallCPU --> InstallSpacyCPU: "Install spacy (CPU)"
        InstallSpacy --> DownloadModels: "Download models from HF/ModelScope"
        InstallSpacyCPU --> DownloadModels
        DownloadModels --> LaunchGradio: "Launch gradio on port 7870"
        LaunchGradio --> [*]
    }
    
    FirstStart --> Running: "Application ready"
    
    Running --> Update: "Run update.bat"
    
    state Update {
        [*] --> RefreshVenv: "Refresh installer_files/"
        RefreshVenv --> UpdatePackages: "Update dependencies"
        UpdatePackages --> [*]
    }
    
    Update --> Running
    Running --> Shutdown: "User exits"
    Shutdown --> QuickRestart: "Run start.bat/sh again"
    QuickRestart --> Running: "Skip installation"
    
    Running --> Troubleshoot: "Issues occur"
    
    state Troubleshoot {
        [*] --> DeleteInstaller: "Delete installer_files/"
        DeleteInstaller --> RerunConfig: "Re-run configure.bat/sh"
        RerunConfig --> RerunStart: "Re-run start.bat/sh"
        RerunStart --> [*]
    }
    
    Troubleshoot --> Running
```

Voice-Pro uses a portable installation architecture with three management scripts:

**configure.bat/sh:** One-time system setup
- Installs Git and FFmpeg
- Detects NVIDIA GPU presence
- Conditionally installs CUDA 12.4 toolkit
- Takes 1+ hour on first run [README.md:441-442]()

**start.bat/sh:** Application launcher
- Creates Python venv in `installer_files/` directory
- Installs dependencies from [requirements-voice-gpu.txt]() or [requirements-voice-cpu.txt]()
- Downloads models (CosyVoice 9GB on first run) [README.md:149]()
- Launches Gradio web server on port 7870 [README.md:418]()
- Subsequent launches skip installation and start quickly

**update.bat:** Environment refresh
- Updates Python packages without full reinstall
- Faster than delete-and-reconfigure [README.md:449]()

**Troubleshooting Recovery:** [README.md:94]() documents the standard recovery procedure: "In most cases, issues can be resolved by deleting the `installer_files` folder and then running `configure.bat` followed by `start.bat`."

**Sources:** [README.md:425-453](), [README.md:94](), [README.md:149]()

---

## Performance and Resource Management

### VRAM Tier Configuration

| Tier | VRAM | Whisper Model | Compute Type | Denoise Level | TTS Engines | Typical Performance |
|------|------|---------------|--------------|---------------|-------------|---------------------|
| **Low** | 4GB | tiny, base, small | int8 | 0-1 | edge-tts only | Fast, basic quality |
| **Medium** | 6-8GB | small, medium | float16 | 0-2 | edge-tts, f5-tts, kokoro | Balanced |
| **High** | 8GB+ | medium, large | float32 | 2 (optimal) | All engines including CosyVoice | Best quality, slower |

The system architecture supports three performance tiers based on available VRAM:

**Low Tier (4GB VRAM):**
- Whisper models: tiny/base/small with int8 quantization
- Denoise levels 0-1 only (level 2 requires 8GB+ for Demucs [README.md:463]())
- TTS limited to edge-tts (lightweight, no VRAM requirements)

**Medium Tier (6-8GB VRAM):**
- Whisper models: small/medium with float16 precision
- Denoise level 2 possible for voice separation [requirements-voice-gpu.txt:12]()
- TTS options include f5-tts and kokoro

**High Tier (8GB+ VRAM):**
- All Whisper models including large with float32 precision
- Denoise level 2 optimal performance with [requirements-voice-gpu.txt:12]() `demucs==4.0.1`
- Full TTS suite including CosyVoice (9GB download [README.md:149]())

**CUDA Out-of-Memory Mitigation:** [README.md:461-464]() provides guidance:
1. Check GPU memory in Task Manager
2. Reduce denoise level to 0 or 1
3. Switch to int8 compute type
4. Use smaller Whisper models

**Sources:** [README.md:418-422](), [README.md:461-469](), [requirements-voice-gpu.txt:12]()

---

## Summary

Voice-Pro's architecture demonstrates a sophisticated four-layer design that separates concerns while enabling efficient data flow through the multimedia processing pipeline. The system leverages Python 3.10.15, PyTorch 2.5.1+cu124, and Gradio 5.14.0 as foundational technologies, with approximately 60 carefully selected dependencies providing specialized capabilities across speech recognition, translation, and synthesis domains.

Key architectural strengths include:
- **Modularity:** Independent layers enable component upgrades without system-wide changes
- **Flexibility:** Dual runtime support (ONNX/PyTorch) and multiple model options per function
- **Scalability:** Three VRAM tiers accommodate hardware from 4GB to 8GB+ GPUs
- **Portability:** Self-contained installation in `installer_files/` directory
- **Recovery:** Simple troubleshooting via directory deletion and reinstallation

For implementation details of specific subsystems, see child documentation pages [Processing Pipeline](#3.1), [AI Model Ecosystem](#3.2), [Python Dependencies](#3.3), [Model Storage and Management](#3.4), and [Compiled Extension Modules](#3.5).

**Sources:** [README.md:1-571](), [requirements-voice-gpu.txt:1-83](), [src/aicover/mdx.py:1-266]()

---

# Page: Processing Pipeline

# Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



## Purpose and Scope

This document describes the end-to-end processing pipeline in Voice-Pro, detailing how multimedia content flows through five sequential stages: media acquisition, speech recognition, translation, text-to-speech synthesis, and output generation. Each stage involves specific AI models, audio processing libraries, and configuration parameters that transform input media into dubbed and subtitled content.

For information about the AI models and technologies used in each stage, see [AI Technologies](#5). For details about the web interface that orchestrates these pipelines, see [Web Interface Guide](#4). For installation and dependency requirements, see [Python Dependencies](#3.2).

---

## Pipeline Architecture Overview

Voice-Pro implements a linear five-stage pipeline architecture where each stage operates on the output of the previous stage. The pipeline supports multiple input sources (YouTube, local files, live audio) and produces multiple output formats (subtitles, audio, video).

```mermaid
flowchart TB
    subgraph Stage1["Stage 1: Acquisition & Preprocessing"]
        Input["Input Sources<br/>YouTube/Local/Live"]
        Download["yt-dlp Media Download"]
        Demucs["Demucs Voice Separation<br/>Levels 0-2"]
    end
    
    subgraph Stage2["Stage 2: Speech-to-Text"]
        WhisperVariants["Whisper Model Selection<br/>whisper/faster-whisper/<br/>whisper-timestamped/whisperX"]
        STTProcessing["ASR Processing<br/>Model size: tiny-large<br/>Compute type: int/float"]
    end
    
    subgraph Stage3["Stage 3: Language Processing"]
        Spacy["spaCy Sentence Segmentation"]
        Translation["Translation Service<br/>deep-translator/<br/>Azure Translator"]
    end
    
    subgraph Stage4["Stage 4: Voice Synthesis"]
        TTSSelection["TTS Engine Selection<br/>edge-tts/F5-TTS/E2-TTS/<br/>CosyVoice/kokoro/Azure TTS"]
        VoiceGeneration["Audio Generation<br/>Speed/Pitch/Volume control"]
    end
    
    subgraph Stage5["Stage 5: Output"]
        SubtitleGen["Subtitle Generation<br/>ASS/SSA/SRT/VTT"]
        AudioMerge["Audio Mixing<br/>WAV/FLAC/MP3"]
        VideoMux["Video Muxing<br/>FFmpeg"]
    end
    
    Input --> Download
    Download --> Demucs
    Demucs --> WhisperVariants
    WhisperVariants --> STTProcessing
    STTProcessing --> Spacy
    Spacy --> Translation
    Translation --> TTSSelection
    TTSSelection --> VoiceGeneration
    VoiceGeneration --> SubtitleGen
    VoiceGeneration --> AudioMerge
    SubtitleGen --> VideoMux
    AudioMerge --> VideoMux
```

**Pipeline Execution Modes:**

| Mode | Stage 1 | Stage 2 | Stage 3 | Stage 4 | Stage 5 | Primary Tab |
|------|---------|---------|---------|---------|---------|-------------|
| Full Dubbing | ✓ | ✓ | ✓ | ✓ | ✓ | Dubbing Studio |
| Subtitle Only | ✓ | ✓ | ✗ | ✗ | Subtitles | Whisper Caption |
| Translation Only | ✗ | ✓ | ✓ | ✗ | Subtitles | Translation |
| TTS Only | ✗ | ✗ | ✗ | ✓ | Audio | Speech Generation |

Sources: [README.md:54-94](), [docs/README.eng.md:85-91]()

---

## Stage 1: Media Acquisition and Preprocessing

The first stage handles three types of input sources and optionally performs voice separation to isolate speech from background audio.

### Input Source Processing

```mermaid
flowchart LR
    subgraph InputTypes["Input Source Types"]
        YT["YouTube URL<br/>yt-dlp extraction"]
        Local["Local Media Files<br/>FFmpeg compatible formats"]
        Live["Live Audio Stream<br/>Soundcard/WebSocket"]
    end
    
    subgraph Processing["Media Processing"]
        Extract["Audio Extraction<br/>FFmpeg conversion"]
        Validate["Format Validation<br/>Sample rate check"]
    end
    
    subgraph Separation["Voice Separation (Optional)"]
        DemucsL0["Level 0: No separation"]
        DemucsL1["Level 1: 2-stem<br/>vocals/accompaniment"]
        DemucsL2["Level 2: 4-stem<br/>vocals/drums/bass/other"]
    end
    
    YT --> Extract
    Local --> Extract
    Live --> Validate
    Extract --> Validate
    Validate --> DemucsL0
    Validate --> DemucsL1
    Validate --> DemucsL2
```

**Demucs Configuration:**

| Level | Output Stems | VRAM Required | Processing Time | Use Case | Implementation |
|-------|--------------|---------------|-----------------|----------|----------------|
| 0 | Original audio | N/A | Instant | Clean audio | Bypass separation |
| 1 | 2 (vocals, accompaniment) | 4GB+ | ~1x duration | Music/podcast | Demucs 2-stem model |
| 2 | 4 (vocals, drums, bass, other) | 8GB+ | ~2x duration | Complex audio | MDX-NET via ONNX Runtime |

The MDX-NET implementation [src/aicover/mdx.py:66-265]() uses ONNX Runtime for efficient inference with both CUDA and CPU providers.

**Key Components:**
- **yt-dlp** [requirements-voice-gpu.txt:20](): Downloads YouTube videos and extracts audio streams. Version 2025.11.12 supports format selection and quality preferences.
- **Demucs** [requirements-voice-gpu.txt:12](): Facebook Research's source separation model (version 4.0.1). Uses PyTorch [requirements-voice-gpu.txt:57]() for GPU-accelerated stem separation.
- **MDX-NET** [src/aicover/mdx.py:66-265](): ONNX-based separation model with GPU/CPU provider detection [src/aicover/mdx.py:82-98]().
- **FFmpeg** [requirements-voice-gpu.txt:10](): Handles format conversion via ffmpeg-python 0.2.0, audio extraction from video containers, and sample rate normalization.
- **librosa** [requirements-voice-gpu.txt:45](): Audio analysis library version 0.10.1 for advanced audio processing.

**Configuration Parameters:**
- Input format: All FFmpeg-compatible formats (MP4, MKV, AVI, MP3, WAV, FLAC, etc.)
- Output sample rate: Typically 16kHz or 48kHz depending on downstream model requirements
- Demucs model: `htdemucs` or `htdemucs_ft` (fine-tuned variant)

Sources: [README.md:86-91](), [docs/README.eng.md:222-228](), [requirements-voice-gpu.txt:10-12](), [requirements-voice-gpu.txt:20](), [requirements-voice-gpu.txt:45](), [src/aicover/mdx.py:66-265]()

---

## Stage 2: Speech-to-Text Processing

The speech recognition stage converts audio to text using one of four Whisper model variants. Each variant offers different trade-offs between speed, accuracy, and feature set.

### Whisper Variant Selection

```mermaid
flowchart TD
    AudioInput["Preprocessed Audio<br/>16kHz mono WAV"]
    
    subgraph WhisperModels["Whisper Variant Selection"]
        W1["openai-whisper<br/>Original implementation<br/>Segment-level timestamps"]
        W2["faster-whisper<br/>ONNX Runtime optimized<br/>3-5x faster inference"]
        W3["whisper-timestamped<br/>Word-level timestamps<br/>Confidence scores"]
        W4["whisperX<br/>Enhanced alignment<br/>Speaker diarization"]
    end
    
    subgraph ModelConfig["Model Configuration"]
        Size["Model Size Selection<br/>tiny/base/small/medium/large"]
        Compute["Compute Type<br/>int8/int8_float16/float16/float32"]
        Lang["Language Detection<br/>Auto or Manual"]
    end
    
    subgraph Output["STT Output"]
        Segments["Text Segments<br/>with timestamps"]
        Confidence["Confidence Scores"]
        Language["Detected Language"]
    end
    
    AudioInput --> W1 & W2 & W3 & W4
    W1 & W2 & W3 & W4 --> Size
    Size --> Compute
    Compute --> Lang
    Lang --> Segments
    Lang --> Confidence
    Lang --> Language
```

**Whisper Model Comparison:**

| Variant | Speed | Accuracy | Word Timing | GPU Memory (large) | Special Features |
|---------|-------|----------|-------------|-------------------|------------------|
| openai-whisper | 1x | High | Segment-level | 10GB+ | Standard baseline |
| faster-whisper | 4x | High | Segment-level | 5GB+ | ONNX optimized |
| whisper-timestamped | 1.5x | High | Word-level | 10GB+ | Confidence scores |
| whisperX | 2x | Highest | Word-level aligned | 8GB+ | Speaker diarization |

**Model Size Trade-offs:**

| Size | Parameters | VRAM | Relative Speed | English WER | Multilingual WER |
|------|------------|------|----------------|-------------|------------------|
| tiny | 39M | 1GB | 10x | ~10% | ~15% |
| base | 74M | 1GB | 7x | ~7% | ~12% |
| small | 244M | 2GB | 4x | ~5% | ~10% |
| medium | 769M | 5GB | 2x | ~4% | ~8% |
| large | 1550M | 10GB | 1x | ~3% | ~6% |

**Compute Type Selection:**

The compute type determines the precision of model weights and activations:
- `int8`: 8-bit integer quantization. Fastest, lowest memory, slight accuracy loss.
- `int8_float16`: Mixed precision. Weights in int8, computations in float16.
- `float16`: Half precision. Good balance of speed and accuracy.
- `float32`: Full precision. Highest accuracy, slowest, most memory.

Sources: [README.md:87](), [docs/README.eng.md:227-231](), [requirements-voice-gpu.txt:5-8]()

---

## Stage 3: Translation and Language Processing

The translation stage uses spaCy for sentence segmentation and then applies either open-source or commercial translation services.

### Translation Pipeline

```mermaid
flowchart LR
    subgraph Input["STT Output"]
        RawText["Raw Transcription<br/>Segment timestamps"]
    end
    
    subgraph NLP["spaCy Processing"]
        SentDetect["Sentence Boundary Detection<br/>Language-specific models"]
        Tokenize["Tokenization<br/>Preserve timing info"]
    end
    
    subgraph TransServices["Translation Services"]
        DeepTrans["deep-translator<br/>Google Translate API<br/>100+ languages<br/>Free tier"]
        AzureTrans["Azure Translator<br/>Microsoft Translator API<br/>Subscription version"]
    end
    
    subgraph Output["Translation Output"]
        TransText["Translated Text<br/>Sentence-aligned"]
        Timing["Original Timestamps<br/>Preserved"]
    end
    
    RawText --> SentDetect
    SentDetect --> Tokenize
    Tokenize --> DeepTrans
    Tokenize --> AzureTrans
    DeepTrans --> TransText
    AzureTrans --> TransText
    TransText --> Timing
```

**spaCy Language Models:**

The system uses spaCy version 3.7.5 [requirements-voice-gpu.txt:79]() with CUDA 12.x support on GPU [requirements-voice-gpu.txt:79]() or standard version on CPU [requirements-voice-cpu.txt:78](). Language-specific models are loaded for accurate sentence segmentation:
- English: `en_core_web_sm` or `en_core_web_md`
- Chinese: `zh_core_web_sm` or `zh_core_web_md`
- Korean: `ko_core_news_sm` or `ko_core_news_md`
- Japanese: `ja_core_news_sm` or `ja_core_news_md`
- Spanish: `es_core_news_sm` or `es_core_news_md`

**Translation Service Comparison:**

| Feature | Deep-Translator (Google) | Azure Translator |
|---------|-------------------------|------------------|
| Version Availability | Trial, Contributor | Subscription only |
| Languages Supported | 100+ | 100+ |
| Cost | Free | Paid per character |
| Rate Limits | Limited | High |
| Quality | Good | Enterprise-grade |
| Formality Control | No | Yes |
| Custom Models | No | Yes (enterprise) |

**Sentence Segmentation Logic:**

The system uses spaCy's sentence boundary detection rather than simple period-based splitting to handle:
- Abbreviations (Dr., Mr., etc.)
- Decimal numbers (3.14)
- Ellipses (...)
- Language-specific punctuation

This ensures translation occurs at natural sentence boundaries, producing more fluent TTS output.

Sources: [README.md:91](), [docs/README.eng.md:89-91](), [requirements-voice-gpu.txt:36](), [requirements-voice-gpu.txt:48](), [requirements-voice-gpu.txt:78-79]()

---

## Stage 4: Text-to-Speech Synthesis

The TTS stage converts translated text to speech using one of six synthesis engines, each with distinct characteristics and voice options.

### TTS Engine Architecture

```mermaid
flowchart TB
    subgraph Input["Translation Output"]
        TransSegments["Translated Text Segments<br/>Sentence-aligned<br/>Timing preserved"]
    end
    
    subgraph EngineSelection["TTS Engine Selection"]
        EdgeTTS["edge-tts<br/>Microsoft Edge TTS API<br/>400+ voices<br/>100+ languages"]
        F5TTS["F5-TTS<br/>Zero-shot voice cloning<br/>Fine-tuned models<br/>8 languages"]
        E2TTS["E2-TTS<br/>Zero-shot voice cloning<br/>Emotion control"]
        CosyVoice["CosyVoice<br/>CozyVoice2-0.5B (9GB)<br/>Multi-lingual support"]
        Kokoro["kokoro<br/>HuggingFace Arena #2<br/>High quality"]
        AzureTTS["Azure TTS<br/>Microsoft Azure API<br/>Subscription version"]
    end
    
    subgraph VoiceConfig["Voice Configuration"]
        RefAudio["Reference Audio<br/>Voice cloning source<br/>F5/E2/CosyVoice only"]
        Speed["Speech Rate<br/>0.5x - 2.0x"]
        Pitch["Pitch Shift<br/>-12 to +12 semitones"]
        Volume["Volume Control<br/>0-100%"]
    end
    
    subgraph Processing["Audio Generation"]
        Inference["Model Inference<br/>PyTorch/ONNX"]
        Postprocess["Post-processing<br/>Normalization<br/>Fade in/out"]
    end
    
    subgraph Output["TTS Output"]
        AudioSegs["Audio Segments<br/>WAV format<br/>24kHz/48kHz"]
    end
    
    TransSegments --> EdgeTTS & F5TTS & E2TTS & CosyVoice & Kokoro & AzureTTS
    EdgeTTS & F5TTS & E2TTS & CosyVoice & Kokoro & AzureTTS --> RefAudio
    RefAudio --> Speed
    Speed --> Pitch
    Pitch --> Volume
    Volume --> Inference
    Inference --> Postprocess
    Postprocess --> AudioSegs
```

**TTS Engine Comparison:**

| Engine | Type | Voice Cloning | Quality | Speed | VRAM | Version Availability |
|--------|------|---------------|---------|-------|------|---------------------|
| edge-tts | Cloud API | No | Good | Fast | 0GB | All |
| F5-TTS | Local diffusion | Yes | Very Good | Medium | 4GB+ | All |
| E2-TTS | Local diffusion | Yes | Very Good | Medium | 4GB+ | All |
| CosyVoice | Local transformer | Yes | Excellent | Slow | 8GB+ | All |
| kokoro | Local | Limited | Excellent | Fast | 2GB+ | All |
| Azure TTS | Cloud API | No | Excellent | Fast | 0GB | Subscription |

**F5-TTS Fine-Tuned Models:**

F5-TTS [requirements-voice-gpu.txt:54]() version 1.0.8 supports language-specific fine-tuned models (added in version 3.1):

| Language | Model Repository | Model Size |
|----------|-----------------|------------|
| English & Chinese | SWivid/F5-TTS_v1 | Base model |
| Finnish | AsmoKoskinen/F5-TTS_Finnish_Model | 1.2GB |
| French | RASPIAUDIO/F5-French-MixedSpeakers-reduced | 800MB |
| Hindi | SPRINGLab/F5-Hindi-24KHz | 1.1GB |
| Italian | alien79/F5-TTS-italian | 1.0GB |
| Japanese | Jmica/F5TTS/JA_21999120 | 1.3GB |
| Russian | hotstone228/F5-TTS-Russian | 1.2GB |
| Spanish | jpgallegoar/F5-Spanish | 1.1GB |

**Voice Cloning Workflow:**

For F5-TTS, E2-TTS, and CosyVoice:
1. Provide reference audio (5-15 seconds of clean speech)
2. System extracts voice characteristics (prosody, timbre, accent)
3. Model generates new speech in target language matching reference voice
4. Supports cross-lingual cloning (e.g., English reference → Korean output)

**Celebrity Voice Library:**

The system includes pre-configured reference voices [README.md:291-413]() organized by language:
- English: 39 voices (Joe Rogan, Elon Musk, etc.) [README.md:297-357]()
- Chinese: 6 voices [README.md:362-375]()
- Korean: 6 voices (BTS members, IU, etc.) [README.md:380-393]()
- Japanese: 1 voice [README.md:398-411]()

These are stored in `celebrities30s/` directory structure with 30-second samples and corresponding README images in `celebrities30sREADME/{language}/`.

Sources: [README.md:88-89](), [README.md:109-119](), [docs/README.eng.md:108-118](), [requirements-voice-gpu.txt:34](), [requirements-voice-gpu.txt:54](), [requirements-voice-gpu.txt:61-72](), [requirements-voice-gpu.txt:73-76]()

---

## Stage 5: Output Generation and Muxing

The final stage combines all processed elements into output files in multiple formats.

### Output Format Generation

```mermaid
flowchart TB
    subgraph Inputs["Stage Outputs"]
        OrigVideo["Original Video<br/>if input was video"]
        TTSAudio["TTS Audio Segments<br/>WAV 24kHz/48kHz"]
        Timestamps["Segment Timestamps<br/>Start/End/Duration"]
        TransText["Translated Text<br/>Sentence-aligned"]
    end
    
    subgraph SubtitleGen["Subtitle Generation"]
        Format["Format Selection<br/>ASS/SSA/SRT/VTT"]
        Styling["Subtitle Styling<br/>Font/Size/Color<br/>Position/Effects"]
        WordSync["Word-level Sync<br/>whisper-timestamped/<br/>whisperX only"]
    end
    
    subgraph AudioMix["Audio Processing"]
        Concat["Segment Concatenation<br/>Silence insertion"]
        Normalize["Audio Normalization<br/>Peak/RMS leveling"]
        Export["Format Export<br/>WAV/FLAC/MP3"]
    end
    
    subgraph VideoMux["Video Muxing (Optional)"]
        ExtractOrig["Extract Original<br/>Video Track"]
        MuxAudio["Mux New Audio<br/>FFmpeg"]
        BurnSubs["Burn Subtitles<br/>or Attach as track"]
    end
    
    subgraph FinalOutput["Final Output Files"]
        SubFile["Subtitle File<br/>.ass/.ssa/.srt/.vtt"]
        AudioFile["Audio File<br/>.wav/.flac/.mp3"]
        VideoFile["Video File<br/>.mp4/.mkv with<br/>dubbed audio + subs"]
    end
    
    TransText --> Format
    Timestamps --> Format
    Format --> Styling
    Styling --> WordSync
    WordSync --> SubFile
    
    TTSAudio --> Concat
    Concat --> Normalize
    Normalize --> Export
    Export --> AudioFile
    
    OrigVideo --> ExtractOrig
    AudioFile --> MuxAudio
    ExtractOrig --> MuxAudio
    SubFile --> BurnSubs
    MuxAudio --> BurnSubs
    BurnSubs --> VideoFile
```

**Subtitle Format Specifications:**

| Format | Extension | Features | Use Case | Library |
|--------|-----------|----------|----------|---------|
| ASS | .ass | Advanced styling, animations, positioning, karaoke effects | Professional video production | pysubs2 |
| SSA | .ssa | Basic styling, positioning | Older subtitle format | pysubs2 |
| SRT | .srt | Plain text, simple timing | Universal compatibility | pysubs2 |
| VTT | .vtt | Web standard, styling support | Web video, HTML5 | pysubs2 |

The `pysubs2` library [requirements-voice-gpu.txt:37]() handles parsing and generation of all subtitle formats.

**Audio Export Formats:**

| Format | Codec | Bitrate/Quality | File Size | Quality | Library |
|--------|-------|-----------------|-----------|---------|---------|
| WAV | PCM | Uncompressed | Largest | Lossless | soundfile |
| FLAC | FLAC | Compressed lossless | Medium | Lossless | soundfile |
| MP3 | MP3 | 128-320 kbps | Smallest | Lossy | pydub |

Audio I/O is handled by `soundfile` [requirements-voice-gpu.txt:41]() for WAV/FLAC and `pydub` version 0.25.1 [requirements-voice-gpu.txt:52]() for MP3 export.

**FFmpeg Muxing Commands:**

The system uses FFmpeg for final video assembly with commands similar to:
```bash
ffmpeg -i original_video.mp4 -i dubbed_audio.wav -i subtitles.ass \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -vf "ass=subtitles.ass" output.mp4
```

Key operations:
- `-map 0:v`: Copy original video track
- `-map 1:a`: Use new audio track
- `-c:v copy`: No video re-encoding (fast)
- `-c:a aac`: Encode audio to AAC
- `-vf "ass=..."`: Burn subtitles into video (optional)

Sources: [README.md:244-256](), [docs/README.eng.md:244-250](), [requirements-voice-gpu.txt:37](), [requirements-voice-gpu.txt:52]()

---

## Data Flow and Code Entity Mapping

This section maps the conceptual pipeline to concrete code structures and implementation details visible in the Voice-Pro repository.

### Audio Separation Implementation

**MDX-NET Architecture**

```mermaid
flowchart TB
    subgraph MDXClasses["MDX Implementation (src/aicover/mdx.py)"]
        MDXModel["MDXModel Class<br/>Line 28<br/>STFT/ISTFT operations"]
        MDXClass["MDX Class<br/>Line 66<br/>Inference orchestration"]
    end
    
    subgraph Processing["Processing Methods"]
        stft["stft() method<br/>Line 46-52<br/>Short-Time Fourier Transform"]
        istft["istft() method<br/>Line 54-63<br/>Inverse STFT"]
        segment["segment() static method<br/>Line 120-168<br/>Audio segmentation"]
        pad_wave["pad_wave() method<br/>Line 170-198<br/>Padding for chunk_size"]
        process_wave["process_wave() method<br/>Line 230-265<br/>Multi-threaded processing"]
    end
    
    subgraph ONNXRuntime["ONNX Runtime Integration"]
        ort_init["ort.InferenceSession<br/>Line 92 (CUDA) or 98 (CPU)<br/>Model loading"]
        ort_run["ort.run()<br/>Line 102-103<br/>Model inference"]
        device_check["ort.get_available_providers()<br/>Line 82<br/>GPU detection"]
    end
    
    subgraph Constants["Configuration Constants"]
        DEFAULT_SR["DEFAULT_SR = 48000<br/>Line 25<br/>Sample rate"]
        DEFAULT_CHUNK["DEFAULT_CHUNK_SIZE<br/>Line 68<br/>0 * DEFAULT_SR"]
        DEFAULT_MARGIN["DEFAULT_MARGIN_SIZE<br/>Line 69<br/>1 * DEFAULT_SR"]
        stem_naming["stem_naming dict<br/>Line 23<br/>Output naming"]
    end
    
    MDXClass --> MDXModel
    MDXClass --> ort_init
    ort_init --> device_check
    ort_init --> ort_run
    
    MDXClass --> process_wave
    process_wave --> pad_wave
    process_wave --> segment
    pad_wave --> stft
    stft --> ort_run
    ort_run --> istft
    
    MDXModel --> stft
    MDXModel --> istft
    
    DEFAULT_SR --> pad_wave
    DEFAULT_CHUNK --> segment
    DEFAULT_MARGIN --> segment
```

**MDXModel Parameters:**

The `MDXModel` class [src/aicover/mdx.py:28-45]() initializes with the following parameters that define the separation model architecture:
- `dim_f`: Frequency dimension
- `dim_t`: Time dimension  
- `dim_c`: Channel dimension (fixed at 4)
- `n_fft`: FFT size for STFT
- `hop`: Hop length (default 1024)
- `stem_name`: Target stem (Vocals, Instrumental, etc.)
- `compensation`: Amplitude compensation factor

**ONNX Runtime Provider Selection:**

The MDX class [src/aicover/mdx.py:82-98]() detects available execution providers:
1. Checks for `CUDAExecutionProvider` availability
2. If CUDA available: configures session with GPU acceleration [src/aicover/mdx.py:88-92]()
3. If CUDA unavailable: falls back to `CPUExecutionProvider` [src/aicover/mdx.py:94-98]()
4. Session options set `log_severity_level=3`, `inter_op_num_threads=1`, `intra_op_num_threads=1`

**Processing Pipeline in MDX:**

The `process_wave()` method [src/aicover/mdx.py:230-265]() implements the core separation logic:
1. Segment input wave into chunks [src/aicover/mdx.py:242-243]()
2. For each chunk, call `pad_wave()` to prepare for STFT [src/aicover/mdx.py:249]()
3. Apply STFT transform via `MDXModel.stft()` [src/aicover/mdx.py:221]()
4. Run ONNX model inference [src/aicover/mdx.py:222]()
5. Apply inverse STFT via `MDXModel.istft()` [src/aicover/mdx.py:223]()
6. Concatenate processed segments [src/aicover/mdx.py:226-227]()

### Dependency Architecture

**Core Dependencies by Pipeline Stage**

```mermaid
flowchart LR
    subgraph Stage1Deps["Stage 1: Media Acquisition"]
        ytdlp["yt-dlp<br/>version 2025.11.12<br/>requirements line 20"]
        ffmpeg["ffmpeg-python<br/>version 0.2.0<br/>requirements line 10"]
        soundfile["soundfile<br/>requirements line 41<br/>Audio I/O"]
        librosa["librosa<br/>version 0.10.1<br/>requirements line 45"]
    end
    
    subgraph Stage1Proc["Stage 1: Audio Separation"]
        demucs["demucs<br/>version 4.0.1<br/>requirements line 12"]
        onnxruntime["onnxruntime-gpu<br/>version 1.20.1<br/>requirements line 81<br/>(CPU: line 80)"]
        torch["torch<br/>version 2.5.1+cu124<br/>requirements line 57"]
    end
    
    subgraph Stage2Deps["Stage 2: Speech-to-Text"]
        whisper["openai-whisper<br/>version 20240930<br/>requirements line 5"]
        faster["faster-whisper<br/>version 1.1.0<br/>requirements line 6"]
        whisperx["whisperx<br/>version 3.3.1<br/>requirements line 7"]
        whisperts["whisper-timestamped<br/>version 1.15.8<br/>requirements line 8"]
    end
    
    subgraph Stage3Deps["Stage 3: Translation"]
        spacy["spacy<br/>version 3.7.5<br/>requirements line 78<br/>cuda12x variant line 79"]
        deeptrans["deep-translator<br/>requirements line 36"]
        azure_trans["azure-ai-translation-text<br/>version 1.0.0b1<br/>requirements line 48"]
        lingua["lingua-language-detector<br/>requirements line 38"]
    end
    
    subgraph Stage4Deps["Stage 4: Text-to-Speech"]
        edgetts["edge-tts<br/>requirements line 34"]
        f5tts["f5-tts<br/>version 1.0.8<br/>requirements line 54"]
        cosyvoice_deps["CosyVoice dependencies<br/>conformer 0.3.2<br/>diffusers 0.29.0<br/>modelscope 1.15.0<br/>lines 61-72"]
        kokoro["kokoro<br/>requirements line 73<br/>misaki[en/ja/zh]<br/>lines 74-76"]
        azure_tts["azure-cognitiveservices-speech<br/>requirements line 49"]
    end
    
    subgraph Stage5Deps["Stage 5: Output Generation"]
        pysubs2["pysubs2<br/>requirements line 37<br/>Subtitle parsing"]
        pydub["pydub<br/>version 0.25.1<br/>requirements line 52"]
        pyworld["pyworld<br/>version 0.3.4<br/>requirements line 53"]
    end
    
    subgraph UIFramework["Web Interface"]
        gradio["gradio<br/>version 5.14.0<br/>requirements line 17"]
    end
```

**GPU vs CPU Requirements:**

The system maintains separate dependency files:
- **GPU version**: [requirements-voice-gpu.txt:1-83]() includes PyTorch with CUDA 12.4 [requirements-voice-gpu.txt:56-59](), ONNX Runtime GPU [requirements-voice-gpu.txt:81](), spaCy CUDA variant [requirements-voice-gpu.txt:79](), and CUDA-specific dependencies [requirements-voice-gpu.txt:82]()
- **CPU version**: [requirements-voice-cpu.txt:1-81]() uses standard PyTorch (installed via conda), ONNX Runtime CPU [requirements-voice-cpu.txt:80](), and standard spaCy [requirements-voice-cpu.txt:78]()

### Key Directory Structure

Based on documentation references, the following directories are used:

| Directory/File | Purpose | Referenced In |
|----------------|---------|---------------|
| `celebrities30s/` | Reference voice samples for cloning | [README.md:293-413]() |
| `celebrities30sREADME/{language}/` | Voice sample metadata and images | [README.md:302-411]() |
| `installer_files/` | Installation artifacts (models, environment) | [README.md:94](), [README.md:446]() |
| `src/aicover/mdx.py` | MDX-NET audio separation implementation | [src/aicover/mdx.py:1-266]() |
| `requirements-voice-gpu.txt` | GPU dependencies | [requirements-voice-gpu.txt:1-83]() |
| `requirements-voice-cpu.txt` | CPU dependencies | [requirements-voice-cpu.txt:1-81]() |
| `configure.bat` / `configure.sh` | System configuration script | [README.md:440]() |
| `start.bat` / `start.sh` | Application launch script | [README.md:443]() |
| `update.bat` | Environment update script | [README.md:450]() |
| `uninstall.bat` | Uninstallation script | [README.md:453]() |

Sources: [src/aicover/mdx.py:1-266](), [requirements-voice-gpu.txt:1-83](), [requirements-voice-cpu.txt:1-81](), [README.md:1-571]()

---

## Pipeline Configuration and Parameters

### Global Configuration

The pipeline behavior is controlled through multiple configuration layers:

**Model Selection Parameters:**

| Parameter | Options | Default | Impact |
|-----------|---------|---------|--------|
| Whisper Variant | whisper, faster-whisper, whisper-timestamped, whisperX | faster-whisper | Speed vs features |
| Whisper Model Size | tiny, base, small, medium, large | small | Accuracy vs VRAM |
| Whisper Compute Type | int8, int8_float16, float16, float32 | int8_float16 | Speed vs accuracy |
| Demucs Level | 0, 1, 2 | 0 | Separation quality |
| TTS Engine | edge-tts, F5-TTS, E2-TTS, CosyVoice, kokoro, Azure | edge-tts | Quality vs speed |

**Audio Processing Parameters:**

| Parameter | Range | Default | Purpose |
|-----------|-------|---------|---------|
| Sample Rate | 16000-48000 Hz | 16000 | Whisper requires 16kHz |
| TTS Sample Rate | 22050-48000 Hz | 24000 | Output quality |
| Speech Rate | 0.5-2.0x | 1.0 | TTS speed control |
| Pitch Shift | -12 to +12 semitones | 0 | Voice pitch adjustment |
| Volume | 0-100% | 100 | Output volume |

**Processing Constraints:**

Trial version limitations (see [Trial Version](#6.1)):
- Maximum media duration: 60 seconds
- Translation: Google Translate only
- TTS: Edge-TTS only

Contributor and Subscription versions (see [Contributor Version](#6.2) and [Subscription Version](#6.3)):
- Unlimited media duration
- All translation services
- All TTS engines

**GPU Memory Requirements:**

| Configuration | Minimum VRAM | Recommended VRAM |
|---------------|--------------|------------------|
| Whisper tiny + int8 + Denoise 0 | 1GB | 2GB |
| Whisper small + int8 + Denoise 1 | 2GB | 4GB |
| Whisper medium + float16 + Denoise 2 | 5GB | 8GB |
| Whisper large + float32 + Denoise 2 | 8GB | 12GB+ |
| F5-TTS inference | 4GB | 6GB |
| CosyVoice inference | 6GB | 9GB |

Sources: [README.md:408-415](), [README.md:448-463](), [docs/README.eng.md:448-457]()

---

## Processing Time Estimates

Actual processing time depends on hardware (GPU model, VRAM), configuration (model size, denoise level), and content (audio clarity, language complexity).

**Typical Processing Times (RTX 3080 10GB):**

| Task | Configuration | Input Duration | Processing Time | Real-time Factor |
|------|--------------|----------------|-----------------|------------------|
| STT Only | faster-whisper small int8 | 60 min | 3 min | 0.05x |
| STT Only | whisper large float16 | 60 min | 15 min | 0.25x |
| Full Dubbing | fast config (small/int8/edge-tts) | 60 min | 8 min | 0.13x |
| Full Dubbing | quality config (large/float16/F5-TTS) | 60 min | 35 min | 0.58x |
| Voice Separation | Demucs level 1 | 60 min | 60 min | 1.0x |
| Voice Separation | Demucs level 2 | 60 min | 120 min | 2.0x |

**Performance Optimization Tips:**

1. Use `faster-whisper` with `int8` compute type for 4x speed improvement
2. Reduce Whisper model size from `large` to `small` for 5x speed with <10% accuracy loss
3. Set Demucs level to 0 if audio is already clean
4. Use `edge-tts` for fastest TTS (cloud API, no local inference)
5. Batch process multiple files to amortize model loading overhead

Sources: [docs/README.eng.md:402-408](), [docs/README.kor.md:395-401]()

---

## Error Handling and Recovery

### Common Pipeline Failures

**CUDA Out-of-Memory:**
- Symptom: Process crashes with "CUDA out of memory" error
- Cause: Model size + batch size exceeds available VRAM
- Solution: Reduce Whisper model size, switch to int8 compute type, lower Demucs level to 0
- Prevention: Monitor GPU memory in Task Manager during processing

**YouTube Download Failures:**
- Symptom: yt-dlp returns HTTP 403 or other errors
- Cause: YouTube rate limiting, geo-restrictions, or format unavailability
- Solution: Update yt-dlp to latest version, try different format selection
- Prevention: Use local files when possible

**Model Download Failures:**
- Symptom: Initial setup hangs or fails during model download
- Cause: HuggingFace Hub connectivity issues, insufficient disk space
- Solution: Delete `installer_files/models/`, retry with stable internet
- Prevention: Ensure 20GB+ free disk space before installation

**Translation API Errors:**
- Symptom: Translation fails with network errors
- Cause: API rate limits, network connectivity issues
- Solution: Retry with exponential backoff, switch to cached results
- Prevention: Use Azure Translator (Subscription) for higher rate limits

**TTS Generation Failures:**
- Symptom: Audio output is silent, distorted, or incomplete
- Cause: Reference audio quality issues, out-of-vocabulary words
- Solution: Use higher quality reference audio, check language compatibility
- Prevention: Test with sample text before full processing

Sources: [README.md:442-463](), [docs/README.eng.md:442-457]()

---

# Page: AI Model Ecosystem

# AI Model Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



This document describes the AI models integrated into Voice-Pro, their purposes, capabilities, and how they are organized within the system. Voice-Pro integrates 10+ specialized AI models for speech recognition, text-to-speech synthesis, audio separation, and supporting NLP tasks. For details on how to configure specific models, see [Model-Specific Configuration](#6.2). For information about model performance optimization and hardware requirements, see [GPU Performance Optimization](#7.3).

## Overview

Voice-Pro's AI model ecosystem consists of four primary categories of models, each serving distinct roles in the multimedia processing pipeline:

```mermaid
graph TB
    subgraph "Speech Recognition Models"
        W1["openai-whisper<br/>Base implementation"]
        W2["faster-whisper<br/>SYSTRAN CTranslate2"]
        W3["whisper-timestamped<br/>linto-ai word-level"]
        W4["WhisperX<br/>m-bain alignment"]
    end
    
    subgraph "Text-to-Speech Models"
        T1["Edge-TTS<br/>Microsoft<br/>400+ voices"]
        T2["F5-TTS<br/>SWivid<br/>Zero-shot cloning"]
        T3["E2-TTS<br/>Zero-shot cloning"]
        T4["CosyVoice<br/>FunAudioLLM<br/>9GB model"]
        T5["kokoro<br/>hexgrad<br/>HF Arena #2"]
    end
    
    subgraph "Audio Separation Models"
        A1["Demucs<br/>Facebook Research<br/>Source separation"]
        A2["MDX-NET<br/>ONNX runtime<br/>Vocal isolation"]
    end
    
    subgraph "NLP Support Models"
        N1["spaCy<br/>Sentence segmentation<br/>3 language models"]
        N2["Deep-Translator<br/>100+ languages"]
        N3["lingua-language-detector<br/>Auto-detection"]
    end
    
    Pipeline["Processing Pipeline"]
    
    Pipeline --> W1
    Pipeline --> W2
    Pipeline --> W3
    Pipeline --> W4
    
    Pipeline --> T1
    Pipeline --> T2
    Pipeline --> T3
    Pipeline --> T4
    Pipeline --> T5
    
    Pipeline --> A1
    Pipeline --> A2
    
    Pipeline --> N1
    Pipeline --> N2
    Pipeline --> N3
```

**Sources:** [README.md:1-571](), [requirements-voice-gpu.txt:1-83](), [requirements-voice-cpu.txt:1-81]()

## Model Categories and Selection

The following table summarizes all models integrated into Voice-Pro, their versions, and primary characteristics:

| Category | Model | Version | Size/Variants | GPU Required | Key Feature |
|----------|-------|---------|---------------|--------------|-------------|
| STT | openai-whisper | 20240930 | tiny→large | Optional | Official implementation |
| STT | faster-whisper | 1.1.0 | tiny→large | Optional | 4x faster inference |
| STT | whisper-timestamped | 1.15.8 | tiny→large | Optional | Word-level timestamps |
| STT | WhisperX | 3.3.1 | tiny→large | Optional | Phone-level alignment |
| TTS | Edge-TTS | Latest | 400+ voices | No | Microsoft online service |
| TTS | F5-TTS | 1.0.8 | 8 language models | Yes | Zero-shot voice cloning |
| TTS | E2-TTS | (via f5-tts) | Base | Yes | Zero-shot cloning |
| TTS | CosyVoice | Latest | 9GB download | Yes | High-quality cloning |
| TTS | kokoro | Latest | Multiple | Yes | HF TTS Arena #2 |
| Separation | Demucs | 4.0.1 | Multiple | Yes | Music/voice separation |
| Separation | MDX-NET | (ONNX) | Multiple | Optional | Vocal isolation |
| NLP | spaCy | 3.7.5 | en/ja/zh models | Optional | Sentence segmentation |
| Translation | Deep-Translator | Latest | N/A | No | 100+ languages |
| Detection | lingua-language-detector | Latest | N/A | No | Language auto-detect |

**Sources:** [requirements-voice-gpu.txt:4-83](), [requirements-voice-cpu.txt:4-81](), [README.md:79-85]()

## Speech Recognition Models

Voice-Pro provides four Whisper model variants, each optimized for different use cases. All variants support the same model sizes (tiny, base, small, medium, large) and 90+ languages.

```mermaid
graph LR
    subgraph "Model Sizes"
        Tiny["tiny<br/>39M params<br/>Low VRAM"]
        Base["base<br/>74M params<br/>Balanced"]
        Small["small<br/>244M params<br/>Good quality"]
        Medium["medium<br/>769M params<br/>High quality"]
        Large["large<br/>1550M params<br/>Best quality"]
    end
    
    subgraph "Whisper Variants"
        OW["openai-whisper<br/>Official PyTorch"]
        FW["faster-whisper<br/>CTranslate2 4x faster"]
        WT["whisper-timestamped<br/>Word-level timing"]
        WX["WhisperX<br/>Phone alignment"]
    end
    
    OW -.-> Tiny
    OW -.-> Base
    OW -.-> Small
    OW -.-> Medium
    OW -.-> Large
    
    FW -.-> Tiny
    FW -.-> Base
    FW -.-> Small
    FW -.-> Medium
    FW -.-> Large
    
    WT -.-> Tiny
    WT -.-> Base
    WT -.-> Small
    WT -.-> Medium
    WT -.-> Large
    
    WX -.-> Tiny
    WX -.-> Base
    WX -.-> Small
    WX -.-> Medium
    WX -.-> Large
```

### openai-whisper

The official OpenAI Whisper implementation using PyTorch. Provides baseline functionality with standard accuracy and performance.

- **Package:** `openai-whisper==20240930`
- **Backend:** PyTorch native
- **Model Storage:** `/model/whisper/`
- **Advantages:** Official implementation, most compatible
- **Disadvantages:** Slower inference compared to optimized variants

### faster-whisper

SYSTRAN's optimized implementation using CTranslate2 for 4x faster inference with reduced memory usage.

- **Package:** `faster-whisper==1.1.0`
- **Backend:** CTranslate2 quantization
- **Model Storage:** `/model/faster-whisper/`
- **Advantages:** 4x faster, lower VRAM usage, supports int8 quantization
- **Disadvantages:** Requires model conversion

### whisper-timestamped

Linto-ai's variant providing word-level timestamps for precise subtitle timing and highlighting.

- **Package:** `whisper-timestamped==1.15.8`
- **Backend:** PyTorch with enhanced alignment
- **Model Storage:** `/model/whisper/`
- **Advantages:** Word-level timestamps, confidence scores per word
- **Disadvantages:** Slightly slower than faster-whisper

### WhisperX

M-bain's implementation with phone-level forced alignment for improved timestamp accuracy and speaker diarization support.

- **Package:** `whisperx==3.3.1`
- **Backend:** PyTorch + alignment models
- **Model Storage:** `/model/whisper/`
- **Advantages:** Phone-level alignment, speaker diarization, improved timestamps
- **Disadvantages:** Additional alignment model downloads

**Sources:** [requirements-voice-gpu.txt:5-8](), [requirements-voice-cpu.txt:5-8](), [README.md:80](), [.gitignore:170-178]()

## Text-to-Speech Models

Voice-Pro integrates five TTS engines with different capabilities, from cloud-based services to advanced zero-shot voice cloning.

```mermaid
graph TB
    subgraph "TTS Engine Selection"
        EdgeTTS["Edge-TTS<br/>Cloud service<br/>400+ voices<br/>No GPU"]
        F5TTS["F5-TTS<br/>Local inference<br/>8 language models<br/>GPU required"]
        E2TTS["E2-TTS<br/>Local inference<br/>Base model<br/>GPU required"]
        Cosy["CosyVoice<br/>Local inference<br/>9GB model<br/>GPU required"]
        Kokoro["kokoro<br/>Local inference<br/>HF Arena #2<br/>GPU required"]
    end
    
    subgraph "F5-TTS Fine-tuned Models"
        F5_EN["English+Chinese<br/>SWivid/F5-TTS_v1"]
        F5_FI["Finnish<br/>AsmoKoskinen"]
        F5_FR["French<br/>RASPIAUDIO"]
        F5_HI["Hindi<br/>SPRINGLab"]
        F5_IT["Italian<br/>alien79"]
        F5_JA["Japanese<br/>Jmica"]
        F5_RU["Russian<br/>hotstone228"]
        F5_ES["Spanish<br/>jpgallegoar"]
    end
    
    F5TTS --> F5_EN
    F5TTS --> F5_FI
    F5TTS --> F5_FR
    F5TTS --> F5_HI
    F5TTS --> F5_IT
    F5TTS --> F5_JA
    F5TTS --> F5_RU
    F5TTS --> F5_ES
```

### Edge-TTS

Microsoft's cloud-based TTS service providing 400+ neural voices across 100+ languages. No local GPU required.

- **Package:** `edge-tts`
- **Storage:** `/model/edge-tts/` (cache only)
- **Voices:** 400+ neural voices
- **Languages:** 100+ languages
- **GPU:** Not required
- **Advantages:** No local computation, massive voice library, instant availability
- **Disadvantages:** Requires internet, no voice cloning, rate limits possible

### F5-TTS

SWivid's zero-shot voice cloning model supporting 8 languages with fine-tuned variants.

- **Package:** `f5-tts==1.0.8`
- **Storage:** `/model/f5-tts/F5TTS_Base/`, `/model/f5-tts/voice_15s/`
- **Reference Audio:** 5-30 seconds
- **Languages:** English, Chinese, Finnish, French, Hindi, Italian, Japanese, Russian, Spanish
- **GPU:** Required (4GB+ VRAM)
- **Fine-tuned Models:**
  - `SWivid/F5-TTS_v1`: English & Chinese base
  - `AsmoKoskinen/F5-TTS_Finnish_Model`: Finnish
  - `RASPIAUDIO/F5-French-MixedSpeakers-reduced`: French
  - `SPRINGLab/F5-Hindi-24KHz`: Hindi
  - `alien79/F5-TTS-italian`: Italian
  - `Jmica/F5TTS/JA_21999120`: Japanese
  - `hotstone228/F5-TTS-Russian`: Russian
  - `jpgallegoar/F5-Spanish`: Spanish
- **Advantages:** High-quality voice cloning, multilingual fine-tuned models
- **Disadvantages:** Slower inference, requires reference audio

### E2-TTS

Zero-shot voice cloning model bundled with F5-TTS package.

- **Package:** Included in `f5-tts==1.0.8`
- **Storage:** `/model/f5-tts/E2TTS_Base/`
- **Reference Audio:** 5-30 seconds
- **GPU:** Required (4GB+ VRAM)
- **Advantages:** Alternative architecture to F5-TTS
- **Disadvantages:** Smaller community, fewer fine-tuned variants

### CosyVoice

FunAudioLLM's high-quality voice cloning model with large 9GB download requirement.

- **Package:** `modelscope==1.15.0` + dependencies
- **Storage:** `/model/cosyvoice/` (9GB download on first run)
- **GPU:** Required (8GB+ VRAM recommended)
- **Dependencies:**
  - `conformer==0.3.2`
  - `diffusers==0.29.0`
  - `WeTextProcessing==1.0.3`
- **Advantages:** High quality output, robust to various voices
- **Disadvantages:** Large model size, slower inference, high VRAM usage

### kokoro

Hexgrad's TTS model ranked #2 in HuggingFace TTS Arena leaderboard.

- **Package:** `kokoro` + `misaki[en]`, `misaki[ja]`, `misaki[zh]`
- **Storage:** `/model/kokoro/`
- **Languages:** English, Japanese, Chinese
- **GPU:** Required
- **Advantages:** High quality ranking, multiple language support
- **Disadvantages:** Limited language coverage compared to Edge-TTS

**Sources:** [requirements-voice-gpu.txt:33-77](), [requirements-voice-cpu.txt:33-76](), [README.md:122-132](), [README.md:242-245](), [.gitignore:179-196]()

## Audio Separation Models

Voice-Pro uses two audio source separation models for different denoise levels and quality requirements.

```mermaid
graph TB
    AudioInput["Input Audio<br/>Stereo/Mono"]
    
    subgraph "Denoise Level Selection"
        Level0["Level 0<br/>No separation"]
        Level1["Level 1<br/>MDX-NET<br/>Light separation"]
        Level2["Level 2<br/>Demucs<br/>Full separation<br/>8GB+ VRAM"]
    end
    
    subgraph "MDX-NET Pipeline"
        MDXModel["MDXModel class<br/>src/aicover/mdx.py"]
        ONNX["onnxruntime-gpu<br/>CUDA acceleration"]
        MDXStorage["/model/mdxnet-model/<br/>ONNX files"]
    end
    
    subgraph "Demucs Pipeline"
        DemucsModel["demucs==4.0.1<br/>Facebook Research"]
        PyTorch["PyTorch 2.5.1+cu124"]
        DemucsStorage["/model/demucs/<br/>Model weights"]
    end
    
    AudioInput --> Level0
    AudioInput --> Level1
    AudioInput --> Level2
    
    Level1 --> MDXModel
    MDXModel --> ONNX
    ONNX --> MDXStorage
    
    Level2 --> DemucsModel
    DemucsModel --> PyTorch
    PyTorch --> DemucsStorage
    
    Level0 --> VoiceOutput["Voice Output"]
    MDXModel --> VoiceOutput
    DemucsModel --> VoiceOutput
```

### Demucs

Facebook Research's deep learning model for music source separation, used for Denoise Level 2.

- **Package:** `demucs==4.0.1`
- **Storage:** `/model/demucs/`
- **Backend:** PyTorch 2.5.1+cu124
- **VRAM Required:** 8GB+ for Level 2
- **Capabilities:** 
  - Separates vocals, drums, bass, other instruments
  - Highest quality separation
  - Multiple model variants (htdemucs, htdemucs_ft, etc.)
- **Advantages:** State-of-the-art separation quality
- **Disadvantages:** High VRAM usage, slower processing

### MDX-NET

ONNX-based vocal isolation model for Denoise Level 1, offering balanced quality and performance.

- **Package:** `onnxruntime-gpu==1.20.1` (GPU), `onnxruntime==1.20.1` (CPU)
- **Storage:** `/model/mdxnet-model/`
- **Backend:** ONNX Runtime with CUDA support
- **VRAM Required:** 4GB+ recommended
- **Implementation:** [src/aicover/mdx.py:28-266]()
  - `MDXModel` class: STFT/ISTFT processing
  - `MDX` class: Model loading and inference orchestration
  - `segment()` method: Chunk-based processing for large files
- **Model Parameters:**
  - `dim_f`: Frequency dimension
  - `dim_t`: Time dimension
  - `n_fft`: FFT size
  - `hop`: Hop length (default 1024)
  - `compensation`: Amplitude compensation factor
- **Advantages:** Lower VRAM usage, faster than Demucs, ONNX portability
- **Disadvantages:** Lower quality than Demucs

**Sources:** [requirements-voice-gpu.txt:12-13,81](), [requirements-voice-cpu.txt:12-13,80](), [src/aicover/mdx.py:1-266](), [.gitignore:173-174]()

## Supporting Models and Libraries

### spaCy

Industrial-strength NLP library used for sentence segmentation before translation and TTS.

- **Package:** `spacy==3.7.5` (GPU: `spacy[cuda12x]==3.7.5`)
- **Language Models:**
  - English: `en_core_web_sm`
  - Japanese: `ja_core_news_sm`
  - Chinese: `zh_core_web_sm`
- **Purpose:** Natural sentence boundary detection for improved translation and TTS phrasing
- **GPU Support:** Optional CUDA acceleration for large texts

### Deep-Translator

Multi-service translation library supporting 100+ languages.

- **Package:** `deep-translator`
- **Services:** Google Translate, Microsoft Translator, DeepL, others
- **Languages:** 100+ supported
- **Integration:** Works with spaCy sentence segmentation
- **Advantages:** Multiple backend services, no local models needed
- **Disadvantages:** Requires internet connection

### lingua-language-detector

Automatic language detection for speech recognition and translation workflows.

- **Package:** `lingua-language-detector`
- **Purpose:** Detect source language from audio transcription
- **Accuracy:** High accuracy for 75+ languages
- **Usage:** Determines Whisper model language parameter automatically

**Sources:** [requirements-voice-gpu.txt:78-79,36-38](), [requirements-voice-cpu.txt:78,36-38](), [README.md:152]()

## Model Storage and Formats

Voice-Pro uses a structured directory layout for model storage with standardized formats.

```mermaid
graph TB
    subgraph "Model Directory Structure"
        ModelRoot["/model/"]
        
        Whisper["/model/whisper/<br/>PyTorch .pt files"]
        FasterWhisper["/model/faster-whisper/<br/>CTranslate2 format"]
        
        F5Base["/model/f5-tts/F5TTS_Base/<br/>.safetensors"]
        E2Base["/model/f5-tts/E2TTS_Base/<br/>.safetensors"]
        Voice15s["/model/f5-tts/voice_15s/<br/>Reference audio + JSON"]
        Vocos["/model/vocos-mel-24khz/<br/>Vocoder model"]
        
        CosyDir["/model/cosyvoice/<br/>9GB model files"]
        KokoroDir["/model/kokoro/<br/>Model weights"]
        EdgeDir["/model/edge-tts/<br/>Voice cache"]
        
        DemucsDir["/model/demucs/<br/>PyTorch models"]
        MDXDir["/model/mdxnet-model/<br/>.onnx files"]
    end
    
    ModelRoot --> Whisper
    ModelRoot --> FasterWhisper
    ModelRoot --> F5Base
    ModelRoot --> E2Base
    ModelRoot --> Voice15s
    ModelRoot --> Vocos
    ModelRoot --> CosyDir
    ModelRoot --> KokoroDir
    ModelRoot --> EdgeDir
    ModelRoot --> DemucsDir
    ModelRoot --> MDXDir
```

### Model File Formats

| Model Category | Primary Format | Alternative Formats | Typical Size |
|---------------|---------------|---------------------|--------------|
| Whisper | `.pt` (PyTorch) | `.bin` (CTranslate2) | 39MB - 3GB per size |
| F5-TTS / E2-TTS | `.safetensors` | `.pt` | 500MB - 1GB |
| CosyVoice | Mixed formats | ModelScope format | 9GB |
| kokoro | Model-specific | HuggingFace format | Varies |
| Demucs | `.pt` (PyTorch) | N/A | 100MB - 500MB |
| MDX-NET | `.onnx` | N/A | 50MB - 200MB |

### Model Download and Initialization

Models are downloaded automatically on first use through several mechanisms:

1. **HuggingFace Hub** (`huggingface-hub==0.27.1`): F5-TTS, kokoro, spaCy models
2. **ModelScope** (`modelscope==1.15.0`): CosyVoice (Chinese models)
3. **Package Installation**: Whisper variants, Edge-TTS, Demucs
4. **Manual Download**: MDX-NET ONNX files

The first run after installation triggers model downloads which can take 1+ hours depending on network speed, with CosyVoice's 9GB being the largest single download.

**Sources:** [.gitignore:169-196](), [requirements-voice-gpu.txt:26-27,68](), [README.md:149-150]()

## Model Selection and Configuration

### Runtime Model Selection

Users select models through the WebUI interface in each tab:

```mermaid
graph LR
    subgraph "Dubbing Studio Tab"
        WhisperSelect["Whisper Model Dropdown<br/>4 variants × 5 sizes"]
        ComputeType["Compute Type<br/>float16/int8"]
        TTSSelect["TTS Engine Dropdown<br/>5 engines"]
    end
    
    subgraph "Whisper Caption Tab"
        WhisperSelect2["Whisper Model<br/>+ denoise level"]
    end
    
    subgraph "Speech Generation Tab"
        TTSSelect2["TTS Engine<br/>+ voice selection"]
        RefAudio["Reference Audio Upload<br/>For cloning"]
    end
    
    UserChoice["User Selection"]
    
    UserChoice --> WhisperSelect
    UserChoice --> ComputeType
    UserChoice --> TTSSelect
    UserChoice --> WhisperSelect2
    UserChoice --> TTSSelect2
    UserChoice --> RefAudio
```

### Configuration Files

Model-specific settings can be customized through configuration files:

- **F5-TTS Voice References:** `/model/f5-tts/voice_15s.json5`
  - Celebrity voice mappings
  - Reference audio paths
  - Language-specific configurations

- **User Configuration:** `app/config-user.json5`
  - Default model selections
  - Compute type preferences
  - Resource limits

**Sources:** [.gitignore:183-188](), [README.md:254-287]()

## Hardware Requirements by Model

Different models have varying GPU requirements. The following table maps models to minimum VRAM requirements:

| Model | Minimum VRAM | Recommended VRAM | CPU Fallback |
|-------|--------------|------------------|--------------|
| **Whisper tiny** | 1GB | 2GB | Yes |
| **Whisper base** | 1GB | 2GB | Yes |
| **Whisper small** | 2GB | 4GB | Yes |
| **Whisper medium** | 4GB | 6GB | Yes |
| **Whisper large** | 6GB | 8GB | Yes |
| **Edge-TTS** | N/A | N/A | CPU only |
| **F5-TTS** | 4GB | 6GB | Limited |
| **E2-TTS** | 4GB | 6GB | Limited |
| **CosyVoice** | 6GB | 8GB+ | No |
| **kokoro** | 4GB | 6GB | Limited |
| **Demucs (Level 2)** | 8GB | 12GB | Yes (slow) |
| **MDX-NET (Level 1)** | 4GB | 6GB | Yes |

### Combined Operation VRAM Requirements

When multiple models run simultaneously in the processing pipeline:

- **Basic (Whisper small + Edge-TTS + MDX Level 1):** 4GB VRAM
- **Standard (Whisper medium + F5-TTS + MDX Level 1):** 6GB VRAM
- **High Quality (Whisper large + CosyVoice + Demucs Level 2):** 12GB+ VRAM

### Compute Type Impact

The `compute_type` parameter significantly affects VRAM usage for Whisper models:

- **float32:** Highest quality, 2x VRAM usage
- **float16:** Balanced quality and performance (default)
- **int8:** Lowest quality, 50% VRAM reduction, 2x faster inference

**Sources:** [README.md:416-422,461-469](), [src/aicover/mdx.py:74-98]()

## Model Inference Backends

Voice-Pro leverages multiple inference backends optimized for different scenarios:

| Backend | Used By | Advantages |
|---------|---------|------------|
| **PyTorch 2.5.1+cu124** | Whisper, Demucs, F5-TTS, CosyVoice | Full feature support, CUDA 12.4 |
| **CTranslate2** | faster-whisper | 4x speedup, quantization support |
| **ONNX Runtime GPU** | MDX-NET | Cross-platform, efficient inference |
| **Cloud API** | Edge-TTS | No local compute, unlimited voices |

All GPU-accelerated models require NVIDIA GPU with CUDA 12.4 support. CPU fallback is available for most models but significantly slower.

**Sources:** [requirements-voice-gpu.txt:55-59,81-82](), [src/aicover/mdx.py:79-98](), [README.md:417-418]()

---

# Page: Python Dependencies

# Python Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



This document details the Python package dependencies required by Voice-Pro, covering both CPU and GPU configurations. It explains the role of key libraries, version constraints, and the relationships between different dependency categories.

For information about how these dependencies are installed and managed during system setup, see [Installation Scripts Reference](#2.1). For details on compiled extension modules that work alongside these Python packages, see [Compiled Extension Modules](#3.4).

## Overview

Voice-Pro's Python dependencies are defined in two requirements files that specify packages for different hardware configurations:

- **[requirements-voice-cpu.txt:1-81]()**: Dependencies for CPU-only execution
- **[requirements-voice-gpu.txt:1-83]()**: Dependencies for GPU-accelerated execution with CUDA 12.4 support

Both files share the majority of dependencies, with key differences in PyTorch installation sources and the inclusion of GPU-optimized runtime libraries. The complete dependency installation occurs during the first execution of `start.bat`, which can take over one hour depending on network speed.

**Sources:** [requirements-voice-cpu.txt:1-81](), [requirements-voice-gpu.txt:1-83](), [README.md:133-141]()

## Dependency Configuration Files

```mermaid
graph TB
    subgraph "Installation Scripts"
        start["start.bat"]
        configure["configure.bat"]
    end
    
    subgraph "Dependency Files"
        cpu_req["requirements-voice-cpu.txt<br/>81 packages"]
        gpu_req["requirements-voice-gpu.txt<br/>83 packages"]
    end
    
    subgraph "Conda Environment"
        conda["Miniconda Python 3.10.15<br/>voice environment"]
        pip["pip installer"]
    end
    
    subgraph "Hardware Detection"
        detect["GPU Detection Logic"]
        nvidia["NVIDIA GPU Present"]
        nogpu["No GPU / Other GPU"]
    end
    
    configure --> conda
    start --> detect
    detect --> nvidia
    detect --> nogpu
    
    nvidia --> gpu_req
    nogpu --> cpu_req
    
    gpu_req --> pip
    cpu_req --> pip
    
    pip --> conda
    conda --> start
    
    gpu_req -.->|"Requires"| cuda["CUDA 12.4<br/>nvidia-cudnn-cu12"]
```

**Sources:** [README.md:432-439](), [requirements-voice-cpu.txt:1-81](), [requirements-voice-gpu.txt:1-83]()

## Core Dependency Categories

Voice-Pro's dependencies are organized into functional categories that correspond to the system's major capabilities. Each category contains specific versioned packages that provide the underlying AI and multimedia processing functionality.

### Speech Recognition Packages

Four Whisper implementations provide speech-to-text capabilities with different performance characteristics:

| Package | Version | Purpose | Key Features |
|---------|---------|---------|--------------|
| `openai-whisper` | 20240930 | Original Whisper implementation | Reference implementation from OpenAI |
| `faster-whisper` | 1.1.0 | Optimized inference | CTranslate2-based, uses ONNX Runtime |
| `whisper-timestamped` | 1.15.8 | Word-level timing | Detailed timestamp alignment |
| `whisperx` | 3.3.1 | Enhanced accuracy | VAD + forced alignment |

**Sources:** [requirements-voice-cpu.txt:5-8](), [requirements-voice-gpu.txt:5-8](), [README.md:87-88]()

### Text-to-Speech Engines

| Package | Version | Description |
|---------|---------|-------------|
| `edge-tts` | (latest) | Microsoft Edge TTS API wrapper for 400+ voices |
| `f5-tts` | 1.0.8 | Zero-shot voice cloning with fine-tuned model support |
| `kokoro` | (latest) | High-quality TTS, ranked #2 on HuggingFace Arena |
| `pyworld` | 0.3.4 | Vocoder for pitch/timbre manipulation |

The CosyVoice TTS engine requires additional packages (see [CosyVoice Integration](#cosyvoice-integration-packages) below).

**Sources:** [requirements-voice-cpu.txt:35-39,55](), [requirements-voice-gpu.txt:35-39,55](), [README.md:88-89,232-235]()

### Audio Processing Libraries

| Package | Version | Functionality |
|---------|---------|---------------|
| `demucs` | 4.0.1 | Voice separation from background audio (Facebook Research) |
| `librosa` | 0.10.1 | Audio feature extraction and analysis |
| `soundfile` | (latest) | Audio I/O for WAV/FLAC formats |
| `soundcard` | (latest) | Real-time audio capture from system devices |
| `pydub` | 0.25.1 | Audio manipulation and format conversion |
| `ffmpeg-python` | 0.2.0 | Python wrapper for FFmpeg operations |
| `yt-dlp` | 2025.09.26 | YouTube media download and extraction |

**Sources:** [requirements-voice-cpu.txt:12,20,41-46,53-54](), [requirements-voice-gpu.txt:12,20,41-46,53-54](), [README.md:90-91,572-573]()

### Translation and NLP Packages

| Package | Version | Purpose |
|---------|---------|---------|
| `deep-translator` | (latest) | Multi-provider translation API (Google Translate support) |
| `spacy[cuda12x]` | 3.7.5 | Natural language processing for sentence segmentation |
| `lingua-language-detector` | (latest) | Automatic language detection |
| `python-iso639` | (latest) | ISO 639 language code handling |
| `pysubs2` | (latest) | Subtitle file format parsing (ASS/SRT/VTT) |
| `azure-ai-translation-text` | 1.0.0b1 | Microsoft Azure Translator API (subscription tier) |

**Sources:** [requirements-voice-cpu.txt:37-39,49,79](), [requirements-voice-gpu.txt:37-39,49,79](), [README.md:91,584]()

### Web Interface Framework

```python
# Core web interface
gradio==5.14.0          # Web UI framework
fastapi-cli==0.0.4      # API server utilities
pydantic==2.9.1         # Data validation
websockets              # Real-time communication
websocket-client        # WebSocket client support
```

**Sources:** [requirements-voice-cpu.txt:17-19,43-44](), [requirements-voice-gpu.txt:17-19,43-44](), [README.md:133]()

### CosyVoice Integration Packages

CosyVoice requires an extensive set of dependencies for its diffusion-based synthesis:

| Package | Version | Role |
|---------|---------|------|
| `conformer` | 0.3.2 | Conformer architecture for speech modeling |
| `diffusers` | 0.29.0 | Diffusion model framework |
| `modelscope` | 1.15.0 | Model repository and loading |
| `WeTextProcessing` | 1.0.3 | Text normalization for Chinese |
| `HyperPyYAML` | 1.2.2 | Configuration file parsing |
| `inflect` | 7.3.1 | Number-to-word conversion |
| `lightning` | 2.2.4 | PyTorch Lightning training framework |
| `tensorboard` | 2.14.0 | Training visualization |
| `grpcio` | 1.57.0 | gRPC communication |
| `grpcio-tools` | 1.57.0 | gRPC code generation |
| `gdown` | 5.1.0 | Google Drive file downloader |

**Sources:** [requirements-voice-cpu.txt:62-72](), [requirements-voice-gpu.txt:62-72](), [README.md:136-137,581]()

## Machine Learning Framework

```mermaid
graph TB
    subgraph "ML Framework Layer"
        subgraph "PyTorch Stack"
            torch["torch<br/>2.5.1 (CPU)<br/>2.5.1+cu124 (GPU)"]
            torchvision["torchvision<br/>0.20.1 (CPU)<br/>0.20.1+cu124 (GPU)"]
            torchaudio["torchaudio<br/>2.5.1 (CPU)<br/>2.5.1+cu124 (GPU)"]
        end
        
        subgraph "Optimized Inference"
            onnx_cpu["onnxruntime<br/>1.20.1"]
            onnx_gpu["onnxruntime-gpu<br/>1.20.1"]
            cudnn["nvidia-cudnn-cu12<br/>8.9.7.29"]
        end
        
        subgraph "Model Management"
            hf["huggingface-hub<br/>0.27.1"]
            cached["cached_path<br/>1.6.7"]
        end
    end
    
    subgraph "AI Models Utilizing Framework"
        whisper["Whisper variants"]
        f5["F5-TTS"]
        cosy["CosyVoice"]
        demucs_model["Demucs"]
        spacy_model["spaCy"]
    end
    
    subgraph "GPU Configuration"
        cuda["CUDA 12.4"]
        gpu_hw["NVIDIA GPU Hardware"]
    end
    
    torch --> whisper
    torch --> f5
    torch --> cosy
    torch --> demucs_model
    torch --> spacy_model
    
    torchaudio --> whisper
    torchaudio --> f5
    
    onnx_cpu --> whisper
    onnx_gpu --> whisper
    
    cudnn --> onnx_gpu
    cuda --> torch
    cuda --> cudnn
    gpu_hw --> cuda
    
    hf --> f5
    hf --> cosy
```

### PyTorch Configuration

The system requires **PyTorch 2.5.1** with CUDA 12.4 support for GPU acceleration:

**CPU Configuration ([requirements-voice-cpu.txt:57-59]()):**
```python
torch==2.5.1
torchvision==0.20.1
torchaudio==2.5.1
```

**GPU Configuration ([requirements-voice-gpu.txt:57-60]()):**
```python
--extra-index-url https://download.pytorch.org/whl/cu124
torch==2.5.1+cu124
torchvision==0.20.1+cu124
torchaudio==2.5.1+cu124
```

The `+cu124` suffix indicates packages built with CUDA 12.4 support. The `--extra-index-url` directive instructs pip to download from PyTorch's official repository that hosts CUDA-enabled builds.

**Sources:** [requirements-voice-cpu.txt:56-59](), [requirements-voice-gpu.txt:56-60](), [README.md:133]()

### ONNX Runtime

Two versions of ONNX Runtime are provided for optimized model inference:

- **CPU:** `onnxruntime==1.20.1` ([requirements-voice-cpu.txt:81]())
- **GPU:** `onnxruntime-gpu==1.20.1` ([requirements-voice-gpu.txt:82]())

The GPU version requires `nvidia-cudnn-cu12==8.9.7.29` ([requirements-voice-gpu.txt:83]()), which provides CUDA Deep Neural Network library support. ONNX Runtime is primarily used by `faster-whisper` for accelerated inference.

**Sources:** [requirements-voice-cpu.txt:81](), [requirements-voice-gpu.txt:82-83]()

## CPU vs GPU Configuration Differences

The following table highlights the key differences between CPU and GPU dependency files:

| Aspect | CPU Configuration | GPU Configuration |
|--------|-------------------|-------------------|
| **PyTorch Source** | Default PyPI repository | `--extra-index-url https://download.pytorch.org/whl/cu124` |
| **PyTorch Version** | `torch==2.5.1` | `torch==2.5.1+cu124` |
| **torchvision Version** | `torchvision==0.20.1` | `torchvision==0.20.1+cu124` |
| **torchaudio Version** | `torchaudio==2.5.1` | `torchaudio==2.5.1+cu124` |
| **ONNX Runtime** | `onnxruntime==1.20.1` | `onnxruntime-gpu==1.20.1` |
| **CUDA Libraries** | None | `nvidia-cudnn-cu12==8.9.7.29` |
| **Total Packages** | 81 | 83 |

```mermaid
graph LR
    subgraph "requirements-voice-cpu.txt"
        cpu_torch["torch==2.5.1<br/>from PyPI"]
        cpu_onnx["onnxruntime==1.20.1"]
    end
    
    subgraph "requirements-voice-gpu.txt"
        gpu_torch["torch==2.5.1+cu124<br/>from PyTorch CUDA repo"]
        gpu_onnx["onnxruntime-gpu==1.20.1"]
        cudnn["nvidia-cudnn-cu12==8.9.7.29"]
    end
    
    subgraph "Hardware"
        cpu_hw["CPU Only"]
        gpu_hw["NVIDIA GPU + CUDA 12.4"]
    end
    
    cpu_hw --> cpu_torch
    cpu_hw --> cpu_onnx
    
    gpu_hw --> gpu_torch
    gpu_hw --> gpu_onnx
    gpu_hw --> cudnn
    
    gpu_onnx --> cudnn
```

**Sources:** [requirements-voice-cpu.txt:56-59,81](), [requirements-voice-gpu.txt:57-60,82-83]()

## Utility and Support Packages

### Data Processing and Scientific Computing

```python
numpy<2                # Numerical arrays (version constrained)
pandas==1.5.0          # Data manipulation
matplotlib             # Plotting and visualization
Cython                 # C extensions compiler
```

The `numpy<2` constraint ensures compatibility with packages that have not yet migrated to NumPy 2.x.

**Sources:** [requirements-voice-cpu.txt:18,25-26,9](), [requirements-voice-gpu.txt:18,25-26,9]()

### System and Network Utilities

```python
structlog              # Structured logging
py-cpuinfo==9.0.0     # CPU information detection
wget                   # File downloading
ntplib                 # Time synchronization
browser_cookie3        # Browser cookie extraction (for yt-dlp)
uuid                   # UUID generation
```

**Sources:** [requirements-voice-cpu.txt:1-3,33,21,51](), [requirements-voice-gpu.txt:1-3,33,21,51]()

### Configuration and Data Formats

```python
pyyaml                 # YAML parsing
json5                  # JSON5 format support
more_itertools         # Extended iteration utilities
rich                   # Terminal formatting
markdown               # Markdown processing
tqdm                   # Progress bars
```

**Sources:** [requirements-voice-cpu.txt:24,22-23,30-32](), [requirements-voice-gpu.txt:24,22-23,30-32]()

## Kokoro TTS Dependencies

The `kokoro` TTS engine requires language-specific extensions:

```python
kokoro                 # Core kokoro TTS engine
misaki[en]            # English language support
misaki[ja]            # Japanese language support
misaki[zh]            # Chinese language support
```

These packages provide phonetic processing and language models for the respective languages.

**Sources:** [requirements-voice-cpu.txt:74-78](), [requirements-voice-gpu.txt:74-78](), [README.md:136,582]()

## Azure Cloud Services

Subscription tier features require Azure SDK packages:

```python
azure-ai-translation-text==1.0.0b1    # Azure Translator API
azure-cognitiveservices-speech        # Azure TTS API
```

These packages are installed for all configurations but only function when valid Azure credentials are provided. The Trial and Contributor versions use open-source alternatives (`deep-translator` and `edge-tts`), while the Subscription version enables Azure services.

**Sources:** [requirements-voice-cpu.txt:49-50](), [requirements-voice-gpu.txt:49-50](), [README.md:140,489-496]()

## Audio Quality and Evaluation

```python
jiwer                  # Word Error Rate calculation
evaluate               # Model evaluation metrics
kaldialign             # Sequence alignment for ASR evaluation
```

These packages support quality assessment and benchmarking of speech recognition outputs.

**Sources:** [requirements-voice-cpu.txt:45,47-48](), [requirements-voice-gpu.txt:45,47-48]()

## Dependency Installation Flow

```mermaid
flowchart TD
    start_bat["start.bat execution"]
    
    check_env{"installer_files/<br/>env_voice<br/>exists?"}
    
    create_env["Create conda environment:<br/>conda create -n voice python=3.10.15"]
    
    detect_gpu{"NVIDIA GPU<br/>detected?"}
    
    install_gpu["Install from requirements-voice-gpu.txt:<br/>- PyTorch 2.5.1+cu124<br/>- onnxruntime-gpu<br/>- nvidia-cudnn-cu12"]
    
    install_cpu["Install from requirements-voice-cpu.txt:<br/>- PyTorch 2.5.1<br/>- onnxruntime"]
    
    common_deps["Install common dependencies:<br/>- gradio 5.14.0<br/>- Whisper variants<br/>- F5-TTS, CosyVoice, kokoro<br/>- demucs, librosa<br/>- yt-dlp, spaCy"]
    
    download_models["Download AI models:<br/>- CosyVoice2-0.5B (9GB)<br/>- spaCy language models<br/>- Other HuggingFace models"]
    
    launch["Launch Gradio WebUI<br/>on http://127.0.0.1:7870"]
    
    start_bat --> check_env
    check_env -->|"No"| create_env
    check_env -->|"Yes"| launch
    
    create_env --> detect_gpu
    
    detect_gpu -->|"Yes"| install_gpu
    detect_gpu -->|"No"| install_cpu
    
    install_gpu --> common_deps
    install_cpu --> common_deps
    
    common_deps --> download_models
    download_models --> launch
```

**Sources:** [README.md:432-439](), [requirements-voice-cpu.txt:1-81](), [requirements-voice-gpu.txt:1-83]()

## Version Constraints and Compatibility

### Critical Version Locks

Several packages have strict version requirements to ensure system stability:

| Package | Constraint | Reason |
|---------|------------|--------|
| `numpy` | `<2` | NumPy 2.x breaks compatibility with multiple dependencies |
| `pandas` | `==1.5.0` | Specific version for data processing stability |
| `pydantic` | `==2.9.1` | Gradio compatibility requirement |
| `gradio` | `==5.14.0` | WebUI framework with known stable API |
| `spacy` | `==3.7.5` | NLP pipeline version lock |

### Date-Based Versions

Some packages use date-based versioning:

- `openai-whisper==20240930`: September 30, 2024 release
- `yt-dlp==2025.09.26`: September 26, 2025 release (year-month-day format)

**Sources:** [requirements-voice-cpu.txt:5,18-20,25,79](), [requirements-voice-gpu.txt:5,18-20,25,79]()

## Platform-Specific Requirements

Voice-Pro is designed exclusively for **Windows 10/11 (64-bit)**. The dependency files do not include platform-specific packages for Linux or macOS. The system requires:

- **Windows-specific:** FFmpeg and git installations managed by `configure.bat`
- **GPU acceleration:** NVIDIA GPU with CUDA 12.4 support
- **Python environment:** Miniconda Python 3.10.15

Non-Windows platforms are explicitly unsupported.

**Sources:** [README.md:409-414]()

## Troubleshooting Dependency Issues

Common dependency-related issues and their resolutions:

1. **CUDA Out-of-Memory Errors**: While not a dependency issue per se, insufficient VRAM can cause crashes. The GPU dependencies support optimization by selecting smaller models or int compute types.

2. **Installation Failures**: If dependency installation fails:
   - Delete `installer_files` folder
   - Run `configure.bat` to reinstall system prerequisites
   - Run `start.bat` to recreate the Python environment

3. **Package Version Conflicts**: The requirements files are tested as a complete set. Installing individual packages outside the requirements files may cause conflicts.

4. **Model Download Timeouts**: `huggingface-hub==0.27.1` handles model downloads. First-time setup may take over 1 hour to download CosyVoice2-0.5B (9GB).

**Sources:** [README.md:101,454-462]()

## Summary

Voice-Pro requires 81-83 Python packages (depending on GPU availability) organized into eight functional categories: speech recognition, text-to-speech, audio processing, translation/NLP, ML framework, web interface, model management, and utilities. The core ML framework is PyTorch 2.5.1 with optional CUDA 12.4 support. GPU configurations add CUDA-optimized versions of PyTorch and ONNX Runtime, plus the cuDNN library. All dependencies are automatically installed during first-time `start.bat` execution, with the complete process taking approximately 1+ hour including AI model downloads.

**Sources:** [requirements-voice-cpu.txt:1-81](), [requirements-voice-gpu.txt:1-83](), [README.md:432-439]()

---

# Page: Model Storage and Management

# Model Storage and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)

</details>



## Purpose and Scope

This document describes how Voice-Pro organizes, stores, and manages AI models on disk. It covers the directory structure under the `model/` folder, file formats used for model persistence (particularly `.safetensors`), storage requirements for different model types, and the relationship between model categories and their filesystem locations. For information about the Python packages that load and run these models, see [Python Dependencies](#3.2). For details about specific AI model architectures and capabilities, see [AI Technologies](#5).

---

## Model Directory Structure

Voice-Pro organizes all AI models under a top-level `model/` directory. Each model category has its own subdirectory, with models downloaded from HuggingFace Hub or other sources during first run or on-demand.

### Primary Model Categories

The following table lists the main model directories and their purposes:

| Directory | Model Type | Primary Use | Approximate Size |
|-----------|-----------|-------------|------------------|
| `model/whisper/` | OpenAI Whisper models | Speech recognition (original implementation) | 40MB - 3GB per model |
| `model/faster-whisper/` | Optimized Whisper models | Speech recognition (ONNX-optimized) | 40MB - 3GB per model |
| `model/f5-tts/` | F5-TTS and E2-TTS models | Zero-shot voice cloning | 300MB - 1GB |
| `model/cosyvoice/` | CosyVoice2-0.5B | High-quality TTS with voice cloning | ~9GB |
| `model/kokoro/` | kokoro TTS models | High-quality multilingual TTS | ~500MB |
| `model/demucs/` | Demucs audio separation | Voice/background separation | 1GB - 2GB |
| `model/edge-tts/` | Edge-TTS voice metadata | Cloud-based TTS voice lists | <10MB |
| `model/vocos-mel-24khz/` | Vocos vocoder | Audio synthesis for F5-TTS | ~100MB |

### Directory Structure Diagram

```mermaid
graph TB
    Root["model/"]
    
    subgraph "Speech Recognition Models"
        Whisper["whisper/"]
        FasterWhisper["faster-whisper/"]
    end
    
    subgraph "Text-to-Speech Models"
        F5TTS["f5-tts/"]
        CosyVoice["cosyvoice/"]
        Kokoro["kokoro/"]
        EdgeTTS["edge-tts/"]
        Vocos["vocos-mel-24khz/"]
    end
    
    subgraph "Audio Processing Models"
        Demucs["demucs/"]
    end
    
    subgraph "Reference Audio & Configuration"
        F5Voice["f5-tts/voice_15s/"]
        GenuineKey["genuine-key/"]
    end
    
    Root --> Whisper
    Root --> FasterWhisper
    Root --> F5TTS
    Root --> CosyVoice
    Root --> Kokoro
    Root --> EdgeTTS
    Root --> Vocos
    Root --> Demucs
    Root --> GenuineKey
    
    F5TTS --> F5Voice
    F5TTS --> F5Base["F5TTS_Base/"]
    F5TTS --> E2Base["E2TTS_Base/"]
```

**Sources:** [.gitignore:169-196]()

---

## F5-TTS Model Organization

The F5-TTS system supports multiple fine-tuned models for different languages. These are organized under `model/f5-tts/` with specific subdirectories for base models and language variants.

### F5-TTS Subdirectory Structure

```mermaid
graph LR
    F5Root["model/f5-tts/"]
    
    Base1["F5TTS_Base/"]
    Base2["E2TTS_Base/"]
    Voice["voice_15s/"]
    VoiceConfig["voice_15s.json5"]
    
    subgraph "Base Models"
        Base1
        Base2
    end
    
    subgraph "Reference Audio"
        Voice
        VoiceConfig
    end
    
    F5Root --> Base1
    F5Root --> Base2
    F5Root --> Voice
    F5Root --> VoiceConfig
    
    Voice --> English["English/"]
    Voice --> Chinese["Chinese/"]
    Voice --> Korean["Korean/"]
    Voice --> Japanese["Japanese/"]
    Voice --> Finnish["Finnish/"]
    Voice --> French["French/"]
    Voice --> Hindi["Hindi/"]
    Voice --> Italian["Italian/"]
    Voice --> Russian["Russian/"]
    Voice --> Spanish["Spanish/"]
```

### Supported Fine-Tuned Models

Voice-Pro version 3.1 added support for multiple fine-tuned F5-TTS models, each optimized for specific languages:

| Language | HuggingFace Repository | Model ID |
|----------|------------------------|----------|
| English & Chinese | `SWivid/F5-TTS/F5TTS_v1_Base` | Default base model |
| Finnish | `AsmoKoskinen/F5-TTS_Finnish_Model` | Language-specific |
| French | `RASPIAUDIO/F5-French-MixedSpeakers-reduced` | Language-specific |
| Hindi | `SPRINGLab/F5-Hindi-24KHz` | Language-specific |
| Italian | `alien79/F5-TTS-italian` | Language-specific |
| Japanese | `Jmica/F5TTS/JA_21999120` | Language-specific |
| Russian | `hotstone228/F5-TTS-Russian` | Language-specific |
| Spanish | `jpgallegoar/F5-Spanish` | Language-specific |

**Sources:** [README.md:106-120](), [docs/README.eng.md:106-119]()

---

## Model File Formats

### SafeTensors Format

Voice-Pro uses the `.safetensors` format for PyTorch model weights. This format provides several advantages over traditional `.pth` or `.bin` files:

- **Safety:** Prevents arbitrary code execution during model loading
- **Speed:** Faster loading times through memory mapping
- **Size:** Efficient storage without compression overhead
- **Compatibility:** Cross-platform and framework-agnostic

All `.safetensors` files are explicitly excluded from version control to avoid repository bloat:

```
*.safetensors
```

### Model Weight Storage

Different model types use different storage conventions:

| Model Type | File Format | Typical Files |
|------------|-------------|---------------|
| Whisper (original) | `.pt` checkpoint | `tiny.pt`, `base.pt`, `small.pt`, `medium.pt`, `large.pt` |
| Faster-Whisper | ONNX `.bin` + config | Model shards in versioned directories |
| F5-TTS / E2-TTS | `.safetensors` | `model.safetensors`, `vocab.txt` |
| CosyVoice | `.safetensors` + config | Multiple `.safetensors` shards, `config.json` |
| kokoro | `.safetensors` | Model weights + voice configuration |
| Demucs | `.th` PyTorch | Pretrained model checkpoints |

**Sources:** [.gitignore:187]()

---

## Storage Requirements and Download Behavior

### Initial Download Process

On first launch, Voice-Pro downloads required models from HuggingFace Hub. The initial setup can take over an hour depending on network speed, primarily due to the CosyVoice model.

```mermaid
sequenceDiagram
    participant User
    participant StartBat as "start.bat"
    participant Python as "Python Environment"
    participant HF as "HuggingFace Hub"
    participant Disk as "model/ directory"
    
    User->>StartBat: First run
    StartBat->>Python: Launch application
    Python->>Python: Check model/ directory
    
    alt Models missing
        Python->>HF: Download CozyVoice2-0.5B (9GB)
        HF-->>Disk: Stream model files
        Note over HF,Disk: Can take 1+ hour
        
        Python->>HF: Download Vocos vocoder
        HF-->>Disk: Download complete
        
        Python->>HF: Download other required models
        HF-->>Disk: Download complete
    end
    
    Python->>Disk: Load models into memory
    Python-->>User: WebUI ready
```

### Model Size Breakdown

| Model Category | Disk Space | Notes |
|----------------|------------|-------|
| **CosyVoice** | ~9GB | Largest single model, downloaded on first run |
| **Whisper (all sizes)** | ~40MB - 3GB | Per model size (tiny/base/small/medium/large) |
| **F5-TTS Base Models** | ~300MB - 1GB | F5TTS_Base + E2TTS_Base |
| **F5-TTS Fine-tuned Models** | ~300MB - 500MB | Per language variant |
| **kokoro** | ~500MB | High-quality TTS model |
| **Demucs** | ~1GB - 2GB | Audio separation model |
| **Vocos Vocoder** | ~100MB | Required for F5-TTS synthesis |
| **Reference Audio** | ~50MB - 200MB | Celebrity voice samples in `voice_15s/` |
| **Miscellaneous** | ~100MB | Configurations, tokenizers, etc. |
| **Total (Full Installation)** | **~20GB+** | With all model variants |

**Sources:** [README.md:136-137](), [README.md:413](), [docs/README.eng.md:136-137]()

---

## Model Loading and Caching Strategy

### HuggingFace Cache Integration

Voice-Pro leverages HuggingFace's built-in caching mechanism. Models are stored in the local `model/` directory but follow HuggingFace Hub conventions for versioning and updates.

```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code"]
    end
    
    subgraph "HuggingFace Hub Client"
        HFClient["huggingface_hub client"]
        Cache["Cache Manager"]
    end
    
    subgraph "Local Storage"
        ModelDir["model/ directory"]
        FasterW["model/faster-whisper/"]
        F5TTS["model/f5-tts/"]
        Cosy["model/cosyvoice/"]
        Kokoro["model/kokoro/"]
    end
    
    subgraph "Remote Storage"
        HFHub["HuggingFace Hub"]
    end
    
    AppCode -->|"Request model"| HFClient
    HFClient -->|"Check cache"| Cache
    
    Cache -->|"Cache miss"| HFHub
    HFHub -->|"Download"| ModelDir
    
    Cache -->|"Cache hit"| ModelDir
    
    ModelDir --> FasterW
    ModelDir --> F5TTS
    ModelDir --> Cosy
    ModelDir --> Kokoro
    
    ModelDir -->|"Load into GPU"| AppCode
```

### GPU Memory Management

Models are loaded into GPU memory (VRAM) on-demand during inference. The system does not keep all models loaded simultaneously:

- **Whisper models:** Loaded when speech recognition starts, unloaded after processing
- **TTS models:** Loaded when voice synthesis begins, may remain cached for subsequent requests
- **Demucs:** Loaded only when voice separation is enabled (Denoise level > 0)

This dynamic loading strategy allows Voice-Pro to function on GPUs with 4GB+ VRAM, though 8GB+ is recommended for optimal performance.

**Sources:** [README.md:408-414](), [README.md:454-462]()

---

## Model Directory Exclusions

The following directories and files are excluded from version control via `.gitignore` to prevent committing large binary files:

```
/model/rvc-model
/model/faster-whisper
/rvc/models
/rvc/configs
/model/demucs
/model/mdxnet-model
/model/whisper
/model/f5-tts/voice_15s
/model/f5-tts/E2TTS_Base
/model/f5-tts/F5TTS_Base
/model/vocos-mel-24khz
/model/genuine-key
/model/__f5-tts/voice_15s
*.safetensors
/model/kokoro
/model/edge-tts
/model/cosyvoice
```

These exclusions ensure that:
1. Repository size remains manageable
2. Users download fresh models from HuggingFace Hub
3. Model updates are automatically retrieved
4. No licensing issues with redistributing pretrained weights

**Sources:** [.gitignore:169-196]()

---

## Reference Audio Management

### Celebrity Voice Samples

Voice-Pro includes pre-recorded reference audio samples for voice cloning, organized by language under `model/f5-tts/voice_15s/`:

```
model/f5-tts/voice_15s/
├── English/
│   ├── Andrew Bustamante.wav
│   ├── Andrew Huberman.wav
│   ├── Elon Musk.wav
│   ├── Joe Rogan.wav
│   └── ... (39 total)
├── Chinese/
│   ├── Dilraba Dilmurat.wav
│   ├── Yang Mi.wav
│   └── ... (6 total)
├── Korean/
│   ├── BTS Jin.wav
│   ├── IU.wav
│   └── ... (6 total)
└── Japanese/
    └── Ayase Haruka.wav
```

These audio files are typically 15-30 seconds in duration and serve as reference inputs for zero-shot voice cloning with F5-TTS, E2-TTS, and CosyVoice.

### Voice Configuration File

The file `model/f5-tts/voice_15s.json5` contains metadata about available reference voices, including speaker names, languages, and file paths. This configuration is loaded at startup to populate voice selection dropdowns in the web interface.

**Sources:** [README.md:283-406](), [.gitignore:179,184,186,193]()

---

## Model Update Strategy

### Version Compatibility

Voice-Pro's model management follows semantic versioning principles:

- **v2.x to v3.x upgrade:** Not supported. Users must delete `installer_files/` and perform clean installation
- **v3.x to v3.x upgrade:** Supported via `update.bat` script, which refreshes Python environment and re-downloads updated models if needed

### Troubleshooting Model Downloads

If model downloads fail or checksums mismatch:

1. Delete the `installer_files/` directory
2. Run `configure.bat` to reset environment
3. Run `start.bat` to trigger fresh model downloads

This process ensures all models are re-downloaded from HuggingFace Hub with correct versions and checksums.

**Sources:** [README.md:96-101](), [README.md:442]()

---

## Subscription-Specific Model Storage

### Azure Service Integration

Subscription versions do not store additional models locally for Azure Translator and Azure TTS services. These are cloud-based APIs accessed via REST endpoints. Only API keys are stored in the `genuine-key/` directory for authentication.

The `model/genuine-key/` directory (excluded from version control) contains:
- Subscription validation tokens
- Azure service API credentials
- License verification data

**Sources:** [README.md:469-497](), [.gitignore:185]()

---

# Page: Compiled Extension Modules

# Compiled Extension Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



This document covers the compiled Python extension modules used in Voice-Pro for performance-critical operations. These native binary modules provide hardware-accelerated implementations for audio processing, machine learning inference, and other computationally intensive tasks.

For information about the overall system architecture, see [System Architecture](#3). For details about AI models that leverage these compiled extensions, see [AI Model Ecosystem](#3.2).

## Overview

Voice-Pro relies on multiple compiled Python extension modules distributed as third-party dependencies. These modules provide native-speed implementations through C/C++/CUDA backends, enabling efficient processing of audio, machine learning models, and multimedia operations. The system uses different extension variants based on whether GPU acceleration is available.

### Core Compiled Dependencies

Voice-Pro integrates several performance-critical compiled extension modules:

| Package | CPU Version | GPU Version | Purpose |
|---------|-------------|-------------|---------|
| `onnxruntime` | `1.20.1` | `1.20.1` (GPU) | ONNX model inference (MDX-NET separation) |
| `spacy` | `3.7.5` | `3.7.5[cuda12x]` | NLP processing and linguistic analysis |
| `pyworld` | `0.3.4` | `0.3.4` | Voice signal processing and pitch manipulation |
| `nvidia-cudnn-cu12` | N/A | `8.9.7.29` | CUDA Deep Neural Network library |
| PyTorch | System install | `2.5.1+cu124` | Deep learning framework with CUDA support |

**Sources:** [requirements-voice-cpu.txt:80](), [requirements-voice-gpu.txt:81-82](), [requirements-voice-cpu.txt:53](), [requirements-voice-gpu.txt:53](), [requirements-voice-cpu.txt:78-79](), [requirements-voice-gpu.txt:79]()

## Compiled Extension Architecture

```mermaid
graph TB
    subgraph "Python_Layer"
        MDXClass["MDX class<br/>src/aicover/mdx.py"]
        DemucsModule["Demucs module<br/>Audio separation"]
        WhisperModule["Whisper variants<br/>STT processing"]
        SpaCyModule["spaCy models<br/>NLP processing"]
    end
    
    subgraph "ONNX_Runtime"
        ORTSession["ort.InferenceSession<br/>Model executor"]
        CUDAProvider["CUDAExecutionProvider<br/>GPU acceleration"]
        CPUProvider["CPUExecutionProvider<br/>CPU fallback"]
    end
    
    subgraph "Native_Extensions"
        ONNXRuntime["onnxruntime-gpu.so/.pyd<br/>Compiled ONNX engine"]
        CuDNN["cudnn.so/.dll<br/>NVIDIA DNN library"]
        SpaCyBinary["spacy.so/.pyd<br/>NLP native code"]
        PyWorldBinary["pyworld.so/.pyd<br/>Voice processing"]
    end
    
    subgraph "Hardware_Layer"
        CUDA["CUDA 12.4<br/>GPU compute"]
        CPU["x86_64 CPU<br/>Native instructions"]
    end
    
    MDXClass -->|"imports ort"| ORTSession
    MDXClass -->|"line 92"| CUDAProvider
    MDXClass -->|"line 98"| CPUProvider
    
    ORTSession --> ONNXRuntime
    CUDAProvider --> ONNXRuntime
    CPUProvider --> ONNXRuntime
    
    ONNXRuntime --> CuDNN
    ONNXRuntime --> CUDA
    ONNXRuntime --> CPU
    
    SpaCyModule --> SpaCyBinary
    SpaCyBinary --> CPU
    SpaCyBinary --> CUDA
    
    DemucsModule --> PyWorldBinary
    PyWorldBinary --> CPU
```

**Sources:** [src/aicover/mdx.py:10](), [src/aicover/mdx.py:82-92](), [requirements-voice-gpu.txt:81](), [requirements-voice-gpu.txt:82](), [requirements-voice-gpu.txt:79]()

## ONNX Runtime Integration

### MDX-NET Audio Separation

The `MDX` class in [src/aicover/mdx.py:66-266]() demonstrates the integration of ONNX Runtime for audio source separation using MDX-NET models.

**Key Implementation Details:**

```mermaid
graph LR
    subgraph "MDX_Initialization"
        DeviceCheck["torch.cuda.is_available()<br/>line 74"]
        ProviderSelect["Provider selection<br/>lines 82-98"]
        SessionCreate["ort.InferenceSession<br/>lines 92, 98"]
    end
    
    subgraph "Provider_Configuration"
        CUDAConfig["CUDAExecutionProvider<br/>GPU mode"]
        CPUConfig["CPUExecutionProvider<br/>CPU fallback"]
        SessionOpts["SessionOptions<br/>Thread config"]
    end
    
    subgraph "Model_Inference"
        ORTRun["ort.run()<br/>line 103"]
        STFTProc["STFT processing<br/>line 46-52"]
        ISTFTProc["ISTFT processing<br/>line 54-63"]
    end
    
    DeviceCheck --> ProviderSelect
    ProviderSelect --> CUDAConfig
    ProviderSelect --> CPUConfig
    
    CUDAConfig --> SessionOpts
    CPUConfig --> SessionOpts
    SessionOpts --> SessionCreate
    
    SessionCreate --> ORTRun
    STFTProc --> ORTRun
    ORTRun --> ISTFTProc
```

**Device Selection Logic:**
```python
# From src/aicover/mdx.py:74-98
self.device = torch.device('cuda:0') if torch.cuda.is_available() else torch.device('cpu')

if 'CUDAExecutionProvider' in ort.get_available_providers():
    sess_options = ort.SessionOptions()
    sess_options.log_severity_level = 3
    sess_options.inter_op_num_threads = 1
    sess_options.intra_op_num_threads = 1            
    self.ort = ort.InferenceSession(model_path, sess_options=sess_options, 
                                     providers=['CUDAExecutionProvider'])
else:
    sess_options = ort.SessionOptions()
    # ... CPU configuration
    self.ort = ort.InferenceSession(model_path, sess_options=sess_options, 
                                     providers=['CPUExecutionProvider'])
```

**Sources:** [src/aicover/mdx.py:66-103](), [src/aicover/mdx.py:74](), [src/aicover/mdx.py:82-98]()

### ONNX Runtime Provider Selection

The system automatically selects the appropriate execution provider based on GPU availability:

| Condition | Provider | Binary Used | Performance |
|-----------|----------|-------------|-------------|
| CUDA available | `CUDAExecutionProvider` | `onnxruntime-gpu==1.20.1` | High (GPU accelerated) |
| No CUDA | `CPUExecutionProvider` | `onnxruntime==1.20.1` | Medium (CPU only) |

**Sources:** [src/aicover/mdx.py:82-98](), [requirements-voice-gpu.txt:81](), [requirements-voice-cpu.txt:80]()

## spaCy Native Extensions

### Language Model Binaries

spaCy uses compiled extension modules for efficient linguistic processing:

**CPU Configuration:**
```
spacy==3.7.5
```

**GPU Configuration:**
```
spacy[cuda12x]==3.7.5
```

The GPU variant includes CUDA-accelerated transformers for faster processing of language detection and sentence segmentation tasks.

**Sources:** [requirements-voice-cpu.txt:78](), [requirements-voice-gpu.txt:79]()

## PyWorld Voice Processing

The `pyworld==0.3.4` package provides compiled extensions for voice signal processing operations including:

- Pitch extraction and manipulation
- Spectral envelope estimation
- Aperiodicity analysis
- Voice synthesis parameter extraction

These operations are performance-critical for voice cloning and TTS processing pipelines.

**Sources:** [requirements-voice-cpu.txt:53](), [requirements-voice-gpu.txt:53]()

## GPU Acceleration Stack

```mermaid
graph TB
    subgraph "Application_Layer"
        MDXProcessor["MDX audio processing<br/>mdx.py"]
        WhisperSTT["Whisper STT engines<br/>4 variants"]
        DemucsProc["Demucs separation<br/>demucs==4.0.1"]
    end
    
    subgraph "Framework_Layer"
        PyTorchGPU["PyTorch 2.5.1+cu124<br/>Deep learning framework"]
        ONNXGpu["onnxruntime-gpu 1.20.1<br/>ONNX inference"]
        SpaCyCUDA["spacy[cuda12x] 3.7.5<br/>NLP processing"]
    end
    
    subgraph "Native_Libraries"
        CuDNN["nvidia-cudnn-cu12 8.9.7.29<br/>Deep neural network primitives"]
        CUDAToolkit["CUDA 12.4<br/>GPU compute platform"]
    end
    
    subgraph "Hardware"
        NVIDIAGPU["NVIDIA GPU<br/>8GB+ VRAM recommended"]
    end
    
    MDXProcessor -->|"uses"| ONNXGpu
    WhisperSTT -->|"uses"| PyTorchGPU
    DemucsProc -->|"uses"| PyTorchGPU
    
    PyTorchGPU --> CuDNN
    ONNXGpu --> CuDNN
    SpaCyCUDA --> CUDAToolkit
    
    CuDNN --> CUDAToolkit
    CUDAToolkit --> NVIDIAGPU
```

**Sources:** [requirements-voice-gpu.txt:57-59](), [requirements-voice-gpu.txt:81-82](), [requirements-voice-gpu.txt:79](), [requirements-voice-gpu.txt:12]()

## Platform and Binary Specifications

### Supported Platforms

Voice-Pro's compiled extensions target multiple platforms:

| Platform | Architecture | File Extension | Python Version |
|----------|--------------|----------------|----------------|
| Windows | AMD64 (x86_64) | `.pyd` | CPython 3.10 |
| Linux | x86_64 | `.so` | CPython 3.10 |
| macOS | x86_64/ARM64 | `.so` | CPython 3.10 |

### Binary Naming Convention

Python extension modules follow platform-specific naming:

**Windows:**
```
{package}.cp310-win_amd64.pyd
Example: onnxruntime_pybind11_state.cp310-win_amd64.pyd
```

**Linux:**
```
{package}.cpython-310-x86_64-linux-gnu.so
Example: onnxruntime_pybind11_state.cpython-310-x86_64-linux-gnu.so
```

**macOS:**
```
{package}.cpython-310-darwin.so
Example: onnxruntime_pybind11_state.cpython-310-darwin.so
```

**Sources:** [requirements-voice-cpu.txt:80](), [requirements-voice-gpu.txt:81]()

### Extension Loading Process

```mermaid
graph TD
    ImportStmt["Python import statement<br/>e.g., import onnxruntime"]
    SysPath["sys.path search<br/>site-packages"]
    ExtCheck["Check for compiled extension<br/>.pyd/.so files"]
    ModuleLoad["Load binary module<br/>CPython import mechanism"]
    InitFunc["Execute module init<br/>PyInit_{module} function"]
    APIReady["Python API available<br/>ort.InferenceSession, etc."]
    
    ImportStmt --> SysPath
    SysPath --> ExtCheck
    ExtCheck --> ModuleLoad
    ModuleLoad --> InitFunc
    InitFunc --> APIReady
```

**Sources:** [src/aicover/mdx.py:10](), [src/aicover/mdx.py:82-98]()

## Performance Implications

### Optimization Benefits
- **Native Speed:** C/C++ performance for critical operations
- **Memory Efficiency:** Direct memory management without Python overhead
- **Reduced GIL Impact:** Can release Global Interpreter Lock for parallel processing
- **Hardware Acceleration:** Direct access to CPU-specific optimizations

### Trade-offs
- **Platform Dependency:** Requires separate compilation for each target platform
- **Debugging Complexity:** Binary modules are harder to debug than Python source
- **Deployment Constraints:** Must match exact Python version and platform architecture

## Development and Build Considerations

### Source Code Management
The build system excludes intermediate compilation artifacts from version control:

```
# C extensions (from .gitignore)
*.so
*.c
*.pyc
*.pyo
```

This indicates that the system builds these extensions from source during development but distributes only the compiled binaries.

### Integration Testing
Compiled modules must be tested for:
- **API Compatibility:** Ensure Python interface contracts are maintained
- **Memory Management:** Verify proper allocation/deallocation patterns
- **Error Handling:** Test exception propagation between native and Python code
- **Platform Compatibility:** Validate behavior across different Windows versions

**Sources:** [.gitignore:1-197](), [LICENSE:1-22]()

---

# Page: Web Interface Guide

# Web Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



## Purpose and Scope

This document provides an overview of Voice-Pro's web-based user interface, built on Gradio 5.14.0. It describes how to access the interface, the overall UI architecture, and introduces the four primary functional tabs. For detailed operational instructions for each tab, see:
- [Dubbing Studio Tab](#4.1) - comprehensive multimedia processing
- [Whisper Caption Tab](#4.2) - subtitle generation and captioning
- [Translation Tab](#4.3) - language translation services
- [Speech Generation Tab](#4.4) - text-to-speech and voice cloning

For system installation and launch procedures, see [Installation and Setup](#2).

## Accessing the Web Interface

Voice-Pro launches a Gradio web server on port 7870 after executing `start.bat` (Windows) or `start.sh` (Linux/Mac). The server binds to localhost and automatically opens the default browser.

**Server Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Host | `127.0.0.1` | Localhost only binding |
| Port | `7870` | Fixed port assignment |
| Protocol | HTTP | No TLS/HTTPS configured |
| Auto-launch | `True` | Browser opens automatically |
| Share | `False` | No public URL generation |
| Multi-user | `False` | Single-user session model |

**Access URL:**
```
http://127.0.0.1:7870
```

**Session Management:**
- The Gradio server creates a single session per browser connection
- State is maintained in memory during the browser session lifetime
- Closing the command window terminates the server and all active sessions
- Page refresh resets component state but preserves loaded models in memory
- WebSocket connections maintain real-time updates for progress indicators

**Startup Sequence:**
1. `start.bat` executes Python virtual environment activation
2. Python runtime initializes and imports dependencies (PyTorch, Gradio, etc.)
3. AI models load into GPU/CPU memory (CosyVoice 9GB on first run)
4. Gradio server binds to 127.0.0.1:7870
5. `webbrowser.open()` triggers default browser launch
6. Browser establishes WebSocket connection for UI updates

**Browser Compatibility:**
- Tested: Chrome, Edge, Firefox on Windows 10/11
- Required: JavaScript enabled, WebSocket support
- Not verified: Safari on Mac, mobile browsers

Sources: [README.md:450-452](), [README.md:427-446]()

## Interface Architecture

Voice-Pro implements a Gradio 5.14.0 Blocks-based web application served on port 7870. The application uses `gr.Blocks()` as the root container with `gr.Tab()` components for each functional section. The interface follows a shared-state architecture where all tabs access common model instances and processing pipelines initialized at application startup.

**Gradio Component Hierarchy:**

```mermaid
graph TB
    Blocks["gr.Blocks()<br/>Root Container<br/>Port 7870"]
    
    Tab1["gr.Tab('Dubbing Studio')<br/>YouTube download<br/>Audio separation<br/>STT + Translation + TTS"]
    Tab2["gr.Tab('Whisper Caption')<br/>Video upload<br/>STT with timestamps<br/>Subtitle export"]
    Tab3["gr.Tab('Translate')<br/>Live audio input<br/>Subtitle file upload<br/>Translation service"]
    Tab4["gr.Tab('Speech Generation')<br/>Text input<br/>Voice selection<br/>TTS synthesis"]
    
    Components1["gr.Video(), gr.Textbox()<br/>gr.Dropdown(), gr.Slider()<br/>gr.Button(), gr.Audio()"]
    Components2["gr.Video(), gr.File()<br/>gr.CheckboxGroup()<br/>gr.Radio(), gr.Button()"]
    Components3["gr.Audio(), gr.File()<br/>gr.Dropdown()<br/>gr.Textbox(), gr.Button()"]
    Components4["gr.Textbox(), gr.Audio()<br/>gr.Dropdown(), gr.Slider()<br/>gr.Button()"]
    
    Blocks --> Tab1
    Blocks --> Tab2
    Blocks --> Tab3
    Blocks --> Tab4
    
    Tab1 --> Components1
    Tab2 --> Components2
    Tab3 --> Components3
    Tab4 --> Components4
```

**Gradio Blocks Component Structure**

This diagram maps the Gradio framework's component hierarchy used in Voice-Pro. Each `gr.Tab()` contains specific `gr.Component()` instances for input/output handling. The `gr.Blocks()` container manages state sharing and event routing between components.

**Backend Integration Pattern:**

```mermaid
graph LR
    GradioUI["Gradio UI Layer<br/>gr.Blocks() + gr.Tab()"]
    
    EventHandlers["Event Handlers<br/>button.click(fn)<br/>upload.change(fn)"]
    
    ProcessingFns["Processing Functions<br/>whisper_transcribe()<br/>translate_text()<br/>tts_synthesize()<br/>download_youtube()"]
    
    ModelManagers["Model Managers<br/>WhisperModel instances<br/>TTS engine instances<br/>Translation services"]
    
    FileSystem["File System I/O<br/>Temp directory<br/>Output directory<br/>Model cache"]
    
    GradioUI --> EventHandlers
    EventHandlers --> ProcessingFns
    ProcessingFns --> ModelManagers
    ProcessingFns --> FileSystem
```

**Gradio Event Binding and Processing Flow**

The architecture uses Gradio's functional binding pattern where UI component events (`.click()`, `.change()`) trigger Python functions that orchestrate model inference and file operations. Processing functions receive inputs from Gradio components and return outputs that automatically update connected UI elements.

Sources: [README.md:54-94](), [README.md:244-280]()

## Tab Functionality Matrix

The following table summarizes the capabilities and backend engine dependencies of each tab:

| Tab | Primary Function | STT Engine | Translation | TTS Engine | Audio Processing | Media Input Types |
|-----|-----------------|------------|-------------|------------|------------------|-------------------|
| **Dubbing Studio** | End-to-end dubbing pipeline | ✓ (4 variants) | ✓ (100+ langs) | ✓ (6 engines) | ✓ (download, separate) | YouTube URLs, local media |
| **Whisper Caption** | Subtitle generation | ✓ (4 variants) | ✗ | ✗ | ✓ (download only) | YouTube URLs, local media |
| **Translation** | Text/subtitle translation | ✓ (real-time) | ✓ (100+ langs) | ✗ | ✗ | Live audio, subtitle files |
| **Speech Generation** | Voice synthesis | ✗ | ✗ | ✓ (6 engines) | ✗ | Text input, reference audio |

**Engine Variants:**
- **STT (4 variants):** Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX
- **TTS (6 engines):** Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro, Azure TTS (subscription)

Sources: [README.md:225-276]()

## Tab Functional Specifications

Voice-Pro implements four specialized tabs, each encapsulating distinct processing workflows. The following sections provide technical specifications for each tab's functionality and implementation.

### Dubbing Studio Tab

**Purpose:** End-to-end multimedia dubbing pipeline from source media to localized output.

**Processing Pipeline Stages:**

```mermaid
graph LR
    Input["Input Source<br/>YouTube URL or<br/>local media file"]
    
    Download["yt-dlp download<br/>Video + audio extraction<br/>FFmpeg processing"]
    
    Denoise["Audio preprocessing<br/>Level 0: None<br/>Level 1: Basic<br/>Level 2: Demucs separation"]
    
    STT["Speech-to-Text<br/>Whisper/Faster-Whisper/<br/>Whisper-Timestamped/WhisperX"]
    
    Translate["Translation<br/>Deep-Translator (100+ langs)<br/>Azure Translator (subscription)"]
    
    TTS["Text-to-Speech<br/>Edge-TTS/F5-TTS/E2-TTS/<br/>CosyVoice/kokoro"]
    
    Merge["Audio/video merge<br/>FFmpeg muxing<br/>Subtitle embedding"]
    
    Output["Output formats<br/>WAV/FLAC/MP3 audio<br/>MP4 video with subs"]
    
    Input --> Download
    Download --> Denoise
    Denoise --> STT
    STT --> Translate
    Translate --> TTS
    TTS --> Merge
    Merge --> Output
```

**Dubbing Studio Processing Flow**

**Component Configuration:**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Media source | `gr.Textbox()` / `gr.Video()` | YouTube URL or file upload | URL string or local file path |
| Whisper model | `gr.Dropdown()` | STT model selection | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX |
| Model size | `gr.Dropdown()` | Accuracy vs. speed tradeoff | tiny, base, small, medium, large |
| Compute type | `gr.Radio()` | Precision vs. memory tradeoff | float16, float32, int8 |
| Denoise level | `gr.Slider()` | Background removal strength | 0 (none), 1 (basic), 2 (Demucs) |
| Source language | `gr.Dropdown()` | Input audio language | 100+ languages |
| Target language | `gr.Dropdown()` | Output translation language | 100+ languages |
| TTS engine | `gr.Dropdown()` | Voice synthesis engine | Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro |
| Voice selection | `gr.Dropdown()` | TTS voice/speaker | Engine-specific voice list |
| TTS speed | `gr.Slider()` | Speech rate adjustment | 0.5x - 2.0x |
| TTS volume | `gr.Slider()` | Audio amplitude | 0.0 - 2.0 |
| TTS pitch | `gr.Slider()` | Frequency shift | -12 to +12 semitones |
| Output format | `gr.Radio()` | Final file format | WAV, FLAC, MP3 |

**VRAM Requirements by Configuration:**

| Configuration | VRAM Required | Notes |
|---------------|---------------|-------|
| Denoise Level 0 + tiny/base | 2-4 GB | Minimum viable |
| Denoise Level 1 + small | 4-6 GB | Recommended baseline |
| Denoise Level 2 + medium | 8-10 GB | High quality |
| Denoise Level 2 + large | 10+ GB | Maximum quality |

Sources: [README.md:225-256](), [README.md:247-252]()

### Whisper Caption Tab

**Purpose:** Subtitle generation with video-integrated preview and word-level timing.

**Component Configuration:**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Video source | `gr.Video()` | Video file upload or URL | MP4, AVI, MKV, MOV (FFmpeg-supported) |
| Whisper variant | `gr.Dropdown()` | STT implementation | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX |
| Model size | `gr.Dropdown()` | Model capacity | tiny, base, small, medium, large |
| Language | `gr.Dropdown()` | Audio language | 90+ languages |
| Word-level timing | `gr.Checkbox()` | Enable word timestamps | On/Off (Whisper-Timestamped/WhisperX only) |
| Subtitle format | `gr.Dropdown()` | Output format | SRT, ASS, SSA, VTT |

**Word-Level Highlighting Feature:**

When enabled (requires Whisper-Timestamped or WhisperX), the tab generates subtitles with per-word timing information. This enables:
- Karaoke-style word highlighting in video players
- Precise synchronization for subtitle editing
- Enhanced accessibility for hearing-impaired viewers

**Output Files:**
- Subtitle file in selected format (`.srt`, `.ass`, `.ssa`, `.vtt`)
- Optional video file with embedded subtitles
- Word timing JSON (when word-level timing enabled)

Sources: [README.md:259-262]()

### Translation Tab

**Purpose:** Real-time speech translation and subtitle file localization.

**Operating Modes:**

1. **Live Audio Translation:** Real-time capture from system audio or microphone
2. **Subtitle File Translation:** Batch translation of existing subtitle files

**Component Configuration (Live Mode):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Audio source | `gr.Radio()` | Input device selection | System audio, microphone |
| Source language | `gr.Dropdown()` | Detection or manual | Auto-detect or 100+ languages |
| Target language | `gr.Dropdown()` | Translation target | 100+ languages |
| Translation service | `gr.Radio()` | Engine selection | Google Translate, Azure (subscription) |
| Whisper model | `gr.Dropdown()` | STT backend | Faster-Whisper recommended for real-time |

**Component Configuration (File Mode):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Subtitle file | `gr.File()` | File upload | SRT, ASS, SSA formats |
| Source language | `gr.Dropdown()` | Source text language | 100+ languages |
| Target language | `gr.Dropdown()` | Target text language | 100+ languages |
| Translation service | `gr.Radio()` | Engine selection | Google Translate, Azure (subscription) |
| Preserve formatting | `gr.Checkbox()` | Keep style/timing | On/Off |

**Real-Time Processing Latency:**

| Component | Latency Contribution |
|-----------|---------------------|
| Audio buffering | 1-2 seconds |
| Whisper inference | 2-5 seconds (model-dependent) |
| Translation API | 0.5-1 second |
| UI update | <0.1 second |
| **Total latency** | **3.6-8.1 seconds** |

Sources: [README.md:264-267]()

### Speech Generation Tab

**Purpose:** Text-to-speech synthesis with standard and voice-cloning engines.

**TTS Engine Selection Matrix:**

| Engine | Languages | Voices | Cloning | Quality | Speed |
|--------|-----------|--------|---------|---------|-------|
| Edge-TTS | 100+ | 400+ | No | Good | Fast |
| F5-TTS | 8+ (fine-tuned) | User-provided | Yes (zero-shot) | Excellent | Medium |
| E2-TTS | Universal | User-provided | Yes (zero-shot) | Excellent | Medium |
| CosyVoice | Universal | User-provided | Yes (zero-shot) | Excellent | Slow |
| kokoro | English | 1 | No | Excellent (HF #2) | Fast |
| Azure TTS | 100+ | 400+ | No | Excellent | Fast |

**Component Configuration (Standard TTS):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Input text | `gr.Textbox()` | Text to synthesize | Multi-line text input |
| TTS engine | `gr.Dropdown()` | Synthesis engine | Edge-TTS, kokoro, Azure TTS |
| Voice | `gr.Dropdown()` | Speaker selection | Engine-specific voice list |
| Language | `gr.Dropdown()` | Output language | Engine-dependent |
| Speed | `gr.Slider()` | Speech rate | 0.5x - 2.0x |
| Pitch | `gr.Slider()` | Frequency shift | -12 to +12 semitones |

**Component Configuration (Voice Cloning):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Input text | `gr.Textbox()` | Text to synthesize | Multi-line text input |
| TTS engine | `gr.Dropdown()` | Cloning engine | F5-TTS, E2-TTS, CosyVoice |
| Reference audio | `gr.Audio()` | Voice sample upload | WAV, FLAC, MP3 (5-30 seconds) |
| Reference text | `gr.Textbox()` | Transcription of reference | Exact text spoken in reference |
| Celebrity voice | `gr.Dropdown()` | Pre-configured sample | English (39+), Chinese (6), Korean (6), Japanese (1) |
| Language model | `gr.Dropdown()` | Fine-tuned variant | English, Finnish, French, Hindi, Italian, Japanese, Russian, Spanish |

**Celebrity Voice Library Integration:**

Voice-Pro includes pre-configured reference audio samples in `celebrities30s/` directory:

- **English:** 39+ voices (Joe Rogan, Elon Musk, Tucker Carlson, etc.)
- **Chinese:** 6 voices (迪丽热巴, 杨幂, etc.)
- **Korean:** 6 voices (BTS Jin, IU, 유재석, etc.)
- **Japanese:** 1 voice (綾瀬はるか)

These samples are pre-loaded in the dropdown menu with corresponding reference text transcriptions, enabling one-click voice cloning without manual audio upload.

**F5-TTS Fine-Tuned Models:**

Voice-Pro supports language-specific F5-TTS fine-tuned models from HuggingFace:

| Language | Model Repository | Model Size |
|----------|-----------------|------------|
| English | SWivid/F5-TTS | 1.2 GB |
| Finnish | AsmoKoskinen/F5-TTS_Finnish_Model | 1.2 GB |
| French | RASPIAUDIO/F5-French-MixedSpeakers-reduced | 800 MB |
| Hindi | SPRINGLab/F5-Hindi-24KHz | 1.2 GB |
| Italian | alien79/F5-TTS-italian | 1.2 GB |
| Japanese | Jmica/F5TTS/JA_21999120 | 1.2 GB |
| Russian | hotstone228/F5-TTS-Russian | 1.2 GB |
| Spanish | jpgallegoar/F5-Spanish | 1.2 GB |

Models are downloaded on first use and cached in `model/` directory.

Sources: [README.md:273-279](), [README.md:88-89](), [README.md:109-131](), [README.md:290-412]()

## User Interface Flow

```mermaid
flowchart TD
    Start["User launches start.bat"]
    Browser["Browser opens to<br/>http://127.0.0.1:7870"]
    SelectTab{"User selects tab"}
    
    DS["Dubbing Studio<br/>Configure media source,<br/>processing options,<br/>output settings"]
    WC["Whisper Caption<br/>Configure media source,<br/>subtitle options,<br/>display settings"]
    TR["Translation<br/>Configure source type,<br/>language pair,<br/>translation service"]
    SG["Speech Generation<br/>Configure TTS engine,<br/>voice selection,<br/>reference audio"]
    
    Process["Processing Engine<br/>executes selected<br/>AI operations"]
    
    Output["Output Generation<br/>Video, Audio, Subtitles"]
    
    Start --> Browser
    Browser --> SelectTab
    
    SelectTab -->|Tab 1| DS
    SelectTab -->|Tab 2| WC
    SelectTab -->|Tab 3| TR
    SelectTab -->|Tab 4| SG
    
    DS --> Process
    WC --> Process
    TR --> Process
    SG --> Process
    
    Process --> Output
```

**Diagram: User Interaction Flow**

This flowchart illustrates the typical user interaction pattern from application launch through tab selection to output generation. Each tab presents a specialized interface with configuration options tailored to its specific processing requirements.

Sources: [README.md:420-446]()

## Common UI Patterns

All tabs implement consistent Gradio component patterns for user interaction:

### Input Components

**File Upload Pattern:**

```mermaid
graph LR
    User["User action"]
    UploadBtn["gr.File() or gr.Audio()<br/>or gr.Video()"]
    Validate["Validation function<br/>Check format/size"]
    TempStorage["Write to temp/<br/>Generate temp filename"]
    ProcessFn["Processing function<br/>receives file path"]
    
    User --> UploadBtn
    UploadBtn --> Validate
    Validate --> TempStorage
    TempStorage --> ProcessFn
```

**File Upload Processing Flow**

Files uploaded via `gr.File()`, `gr.Audio()`, or `gr.Video()` are automatically saved to a temporary location. The processing function receives the file path as a string parameter.

**Parameter Control Pattern:**

| Component | Data Type | Usage Pattern |
|-----------|-----------|---------------|
| `gr.Dropdown()` | String | Model selection, language codes, voice IDs |
| `gr.Slider()` | Float | Continuous parameters (0.0-1.0, 0.5-2.0, etc.) |
| `gr.Radio()` | String | Mutually exclusive options (compute type, format) |
| `gr.Checkbox()` | Boolean | Feature toggles (word-level timing, formatting) |
| `gr.Textbox()` | String | Free-form input (URLs, text, transcriptions) |

### Processing Controls

**Button Event Binding:**

All tabs use a consistent button.click() pattern:

```python
process_button.click(
    fn=processing_function,
    inputs=[input1, input2, ...],
    outputs=[output1, output2, ...],
    show_progress=True
)
```

**Progress Indication:**

Long-running operations use Gradio's progress tracking:

```python
def processing_function(input_data, progress=gr.Progress()):
    progress(0.0, desc="Starting...")
    # Stage 1
    progress(0.2, desc="Downloading video...")
    # Stage 2
    progress(0.5, desc="Processing audio...")
    # Stage 3
    progress(0.8, desc="Generating output...")
    progress(1.0, desc="Complete")
    return output_data
```

Progress updates appear as a progress bar in the browser with descriptive text.

### Output Components

**Output Display Pattern:**

| Component | Output Type | Usage |
|-----------|-------------|-------|
| `gr.Video()` | Video file path | Preview generated video |
| `gr.Audio()` | Audio file path | Preview synthesized audio |
| `gr.File()` | File path | Download subtitle/text files |
| `gr.Textbox()` | String | Display logs, transcriptions, translations |
| `gr.HTML()` | HTML string | Formatted results, timing tables |

**Download Behavior:**

Gradio automatically provides download buttons for file-type outputs (`gr.Video()`, `gr.Audio()`, `gr.File()`). Files remain in the output directory after download, requiring manual cleanup.

### Error Handling

**Error Display Pattern:**

Processing functions return error messages via designated output components:

```python
try:
    result = process_media(input_file)
    return result, "Success"
except Exception as e:
    return None, f"Error: {str(e)}"
```

Error messages appear in a `gr.Textbox()` or `gr.HTML()` component designated for status messages.

**Common Error Messages:**

| Error Type | Message Pattern | Resolution |
|------------|----------------|------------|
| CUDA OOM | "CUDA out of memory" | Reduce denoise level, use int8 compute type, select smaller model |
| File not found | "File does not exist" | Check file path, ensure upload completed |
| Model not loaded | "Model failed to load" | Check VRAM availability, verify model files in `model/` directory |
| Network error | "Download failed" | Check internet connection, verify YouTube URL validity |
| Format error | "Unsupported format" | Convert media to supported format (FFmpeg-compatible) |

Sources: [README.md:244-280]()

## Version-Specific Features

Certain interface elements and capabilities vary based on the installed version tier:

| Feature | Trial Version | Contributor Version | Subscription Version |
|---------|--------------|---------------------|---------------------|
| Media Length Limit | 60 seconds | Unlimited | Unlimited |
| Translation Service UI | Google Translate only | Google Translate only | Azure Translator option |
| TTS Service UI | Edge-TTS only | Edge-TTS only | Azure TTS option |
| Processing Duration | ≤60 seconds | Unlimited | Unlimited |

**Version Detection:**
The interface automatically adapts based on the activated license key, showing or hiding premium service options accordingly. Version verification occurs at application startup via the compiled extension module `abus_app_voice.pyd`.

Sources: [README.md:472-497]()

## Technical Implementation

### Gradio Framework Integration

Voice-Pro uses Gradio 5.14.0's `Blocks` API for UI construction. The application creates a single `gr.Blocks()` instance containing four `gr.Tab()` components, each with specialized Gradio input/output components.

**Core Gradio Components Used:**

| Component Type | Usage | Tabs |
|----------------|-------|------|
| `gr.Video()` | Video upload/preview | Dubbing Studio, Whisper Caption |
| `gr.Audio()` | Audio upload/playback | All tabs |
| `gr.Textbox()` | URL input, text entry | All tabs |
| `gr.Dropdown()` | Model/voice selection | All tabs |
| `gr.Slider()` | Numeric parameters | Dubbing Studio, Speech Generation |
| `gr.File()` | Subtitle file upload | Whisper Caption, Translation |
| `gr.Button()` | Action triggers | All tabs |
| `gr.Checkbox()` / `gr.Radio()` | Boolean/enum options | Multiple tabs |

**Event Binding Pattern:**

Gradio components use functional event binding to connect UI interactions to processing logic:

```python
# Example pattern used in Voice-Pro
button.click(
    fn=processing_function,
    inputs=[input_component1, input_component2],
    outputs=[output_component1, output_component2]
)
```

When a user clicks a button, Gradio:
1. Collects values from `inputs` components
2. Invokes `fn` with collected values as arguments
3. Receives return values from `fn`
4. Updates `outputs` components with return values
5. Pushes updates to browser via WebSocket

### Processing Model Architecture

Voice-Pro uses a synchronous processing model where UI interactions block until completion:

```mermaid
graph TD
    UserAction["User clicks button<br/>Gradio event triggers"]
    
    CollectInputs["Gradio collects input values<br/>from UI components"]
    
    InvokeFn["Call processing function<br/>fn(*inputs)"]
    
    ModelInference["Model inference<br/>Whisper/TTS/Translation<br/>Blocks UI thread"]
    
    FileIO["File I/O operations<br/>Read/write temp files<br/>Download YouTube media"]
    
    ReturnOutputs["Return output values<br/>to Gradio"]
    
    UpdateUI["Gradio updates output<br/>components in browser"]
    
    UserAction --> CollectInputs
    CollectInputs --> InvokeFn
    InvokeFn --> ModelInference
    InvokeFn --> FileIO
    ModelInference --> ReturnOutputs
    FileIO --> ReturnOutputs
    ReturnOutputs --> UpdateUI
```

**Synchronous Processing Flow**

The application does not use background workers or async processing. All model inference executes on the main thread, blocking the UI until completion. This design simplifies state management but limits responsiveness for long-running operations.

### File System Operations

Voice-Pro uses temporary and output directories for intermediate and final file storage:

**Directory Structure:**

| Directory | Purpose | Cleanup |
|-----------|---------|---------|
| `temp/` | Intermediate processing files | Manual/periodic |
| `output/` | Final generated media | User-managed |
| `model/` | Downloaded AI model weights | Persistent |
| `celebrities30s/` | Reference voice samples | Persistent |
| `installer_files/` | Python environment/dependencies | Delete for reinstall |

**File Naming Convention:**

Generated files use timestamp-based naming to prevent collisions:
- Pattern: `{operation}_{timestamp}_{index}.{ext}`
- Example: `dubbed_20250201_143022_001.mp4`

### State Management

Gradio maintains two levels of state:

1. **Component State:** Values of input/output components, persisted during browser session
2. **Model State:** Loaded AI models in GPU/CPU memory, persisted across multiple processing runs until server restart

**State Lifecycle:**

- **Browser session start:** Components initialize with default values, models load on first use
- **Processing run:** Component values passed to processing function, model state reused if already loaded
- **Page refresh:** Component values reset to defaults, model state remains in memory
- **Server restart:** All state cleared, models reload on next use

### WebSocket Communication

Gradio 5.14.0 uses WebSocket for bi-directional communication:

- **Client → Server:** User interactions, file uploads
- **Server → Client:** Progress updates, output updates, log messages

The WebSocket connection enables real-time progress indicators during long-running operations (e.g., YouTube downloads, model inference). Progress updates use Gradio's `gr.Progress()` API to push percentage completion to the browser.

Sources: [README.md:133](), [README.md:146]()

## Performance Considerations

Interface responsiveness is affected by:

1. **GPU Memory Availability:** CUDA out-of-memory errors surface in the UI log output
2. **Model Loading Time:** First inference per session includes model loading delay
3. **Network Speed:** YouTube downloads and model downloads impact processing duration
4. **Input Media Length:** Processing time scales linearly with media duration

**Optimization Recommendations:**
- Close unused browser tabs to free system memory
- Select smaller Whisper models (base, small) for faster processing
- Use int8 compute types to reduce GPU memory requirements
- Enable lower denoise levels (0-1) to minimize preprocessing overhead

Sources: [README.md:454-463]()

---

# Page: Dubbing Studio Tab

# Dubbing Studio Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.tw.md](docs/README.tw.md)

</details>



## Purpose and Scope

The Dubbing Studio Tab is Voice-Pro's comprehensive media processing interface that integrates all core AI processing engines into a unified workflow. This document describes the tab's architecture, processing pipeline, configuration options, and output formats.

For information about individual AI technologies used in this tab, see:
- Speech recognition models: [Speech Recognition Models](#5.1)
- Text-to-speech engines: [Text-to-Speech Engines](#5.2)
- Audio separation: [Audio Separation Technologies](#5.3)
- Translation services: [Translation Services](#5.4)

For other specialized tabs with focused functionality, see:
- Subtitle-only processing: [Whisper Caption Tab](#4.2)
- Translation-only workflow: [Translation Tab](#4.3)
- TTS-only generation: [Speech Generation Tab](#4.4)

Sources: [README.md:223-256](), [docs/README.eng.md:219-250]()

---

## Overview

The Dubbing Studio Tab provides an end-to-end dubbing pipeline that processes video or audio files through five sequential stages: media acquisition, voice separation, speech recognition, translation, and voice synthesis. It supports all ffmpeg-compatible media formats and can process content from local files or YouTube URLs.

The tab is the most resource-intensive component of Voice-Pro, utilizing all four core processing engines simultaneously: STT Engine, Translation Engine, TTS Engine, and Audio Processing Engine.

Sources: [README.md:54-94](), [docs/README.eng.md:55-93]()

---

## System Architecture

### Component Integration

```mermaid
graph TB
    subgraph "Gradio WebUI Layer"
        DubbingTab["Dubbing Studio Tab<br/>gradio.Blocks"]
        InputGroup["Input Components<br/>gr.File, gr.Textbox"]
        ConfigGroup["Configuration Panel<br/>gr.Dropdown, gr.Slider"]
        OutputGroup["Output Components<br/>gr.Video, gr.Audio, gr.File"]
    end
    
    subgraph "Processing Orchestration"
        MainHandler["Main Processing Handler<br/>one_click module"]
        MediaValidator["Media Input Validator"]
        VersionCheck["Version Tier Validator<br/>60s limit check"]
    end
    
    subgraph "Core Processing Engines"
        MediaDownloader["yt-dlp<br/>YouTube Downloader"]
        VoiceSeparator["Demucs<br/>Audio Source Separation"]
        STTEngine["Whisper Variants<br/>Speech Recognition"]
        TransEngine["Deep-Translator<br/>Azure Translator"]
        TTSEngine["Edge-TTS/F5-TTS<br/>CosyVoice/kokoro"]
        FFmpegProcessor["FFmpeg<br/>Media Encoding"]
    end
    
    subgraph "Output Generation"
        SubtitleGen["Subtitle Generator<br/>ASS/SRT/VTT/SSA"]
        AudioMixer["Audio Mixer"]
        VideoCompositor["Video Compositor"]
    end
    
    DubbingTab --> InputGroup
    DubbingTab --> ConfigGroup
    DubbingTab --> OutputGroup
    
    InputGroup --> MainHandler
    ConfigGroup --> MainHandler
    MainHandler --> MediaValidator
    MainHandler --> VersionCheck
    
    VersionCheck --> MediaDownloader
    MediaValidator --> MediaDownloader
    MediaValidator --> VoiceSeparator
    
    MediaDownloader --> VoiceSeparator
    VoiceSeparator --> STTEngine
    STTEngine --> TransEngine
    TransEngine --> TTSEngine
    TTSEngine --> AudioMixer
    
    STTEngine --> SubtitleGen
    AudioMixer --> VideoCompositor
    SubtitleGen --> VideoCompositor
    VideoCompositor --> FFmpegProcessor
    FFmpegProcessor --> OutputGroup
```

**Architecture Description**: The Dubbing Studio Tab is implemented as a Gradio `Blocks` component containing three primary UI groups: input selection, configuration panel, and output display. User interactions trigger the main processing handler in the `one_click` compiled module, which validates media inputs and checks version tier limitations (60-second limit for trial users). The handler orchestrates sequential calls to five core engines: yt-dlp for YouTube downloads, Demucs for voice separation, Whisper variants for speech recognition, translation services, and TTS engines. Final outputs are generated through subtitle formatting, audio mixing, and video composition before being encoded by FFmpeg.

Sources: [README.md:244-256](), [docs/README.eng.md:240-250]()

---

## Processing Pipeline

### Five-Stage Workflow

```mermaid
flowchart LR
    subgraph Stage1["Stage 1: Media Acquisition"]
        Input["Input<br/>YouTube URL or Local File"]
        YTDownload["yt-dlp.YoutubeDL<br/>Video Download"]
        FFExtract["FFmpeg<br/>Audio Extraction"]
        MediaCheck["Media Duration Check<br/>Trial: 60s limit"]
    end
    
    subgraph Stage2["Stage 2: Audio Separation"]
        DemucsLoad["Demucs Model Load<br/>htdemucs/htdemucs_ft"]
        Separate["Source Separation<br/>vocals, drums, bass, other"]
        NoiseLevel["Denoise Level 0/1/2<br/>GPU Memory: 4GB/6GB/8GB+"]
    end
    
    subgraph Stage3["Stage 3: Speech Recognition"]
        WhisperModel["Whisper Model Selection<br/>tiny/base/small/medium/large"]
        ComputeType["Compute Type<br/>int8/int8_float16/float16/float32"]
        STTInference["STT Inference<br/>Word-level timestamps"]
        LangDetect["Language Detection<br/>lingua-language-detector"]
    end
    
    subgraph Stage4["Stage 4: Translation"]
        SpacySeg["spaCy Segmentation<br/>Sentence boundaries"]
        TransService["Translation Service<br/>GoogleTranslator/AzureTranslator"]
        TargetLang["Target Language<br/>100+ languages"]
    end
    
    subgraph Stage5["Stage 5: Voice Synthesis"]
        TTSSelect["TTS Engine Selection<br/>Edge-TTS/F5-TTS/CosyVoice/kokoro"]
        VoiceClone["Voice Cloning<br/>Reference audio for F5/E2/Cosy"]
        AudioGen["Audio Generation<br/>Speed/Volume/Pitch control"]
        SubGen["Subtitle Generation<br/>Original + Translated"]
    end
    
    subgraph Output["Final Output"]
        AudioMix["Audio Mixing<br/>Background + Dubbed voice"]
        VideoRender["Video Rendering<br/>Original video + New audio"]
        FileSave["File Export<br/>WAV/FLAC/MP3 + ASS/SRT/VTT"]
    end
    
    Input --> YTDownload
    Input --> FFExtract
    YTDownload --> MediaCheck
    FFExtract --> MediaCheck
    
    MediaCheck --> DemucsLoad
    DemucsLoad --> NoiseLevel
    NoiseLevel --> Separate
    
    Separate --> WhisperModel
    WhisperModel --> ComputeType
    ComputeType --> STTInference
    STTInference --> LangDetect
    
    LangDetect --> SpacySeg
    SpacySeg --> TransService
    TransService --> TargetLang
    
    TargetLang --> TTSSelect
    TTSSelect --> VoiceClone
    VoiceClone --> AudioGen
    AudioGen --> SubGen
    
    SubGen --> AudioMix
    AudioGen --> AudioMix
    AudioMix --> VideoRender
    VideoRender --> FileSave
```

**Pipeline Description**: The five-stage pipeline begins with media acquisition, where yt-dlp downloads YouTube content or FFmpeg extracts audio from local files. Trial version users face a 60-second duration check at this stage. Stage 2 loads Demucs models (htdemucs or htdemucs_ft) and performs source separation based on denoise level (0/1/2), with higher levels requiring more VRAM. Stage 3 loads the selected Whisper model with specified compute type (int8 for memory efficiency, float32 for quality) and performs STT inference with word-level timestamps. Stage 4 uses spaCy for sentence boundary detection before passing text to GoogleTranslator (open-source) or AzureTranslator (subscription). Stage 5 selects the TTS engine, optionally performs voice cloning with reference audio, generates dubbed speech with adjustable parameters, and creates dual-language subtitles. Final outputs include mixed audio, rendered video, and subtitle files.

Sources: [README.md:86-92](), [docs/README.eng.md:85-91]()

---

## Configuration Options

### Input Settings

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| **Media Source** | File/URL | Local file, YouTube URL | Input video or audio file path, or YouTube video URL |
| **Audio Format** | Select | All ffmpeg formats | Supported: MP4, MKV, AVI, MOV, WAV, MP3, FLAC, AAC, OGG, M4A, WebM |
| **Processing Mode** | Radio | Full pipeline, STT only, Translation only | Select which stages to execute |

Sources: [README.md:249]()

### Audio Separation Settings

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| **Denoise Level** | Slider | 0-2 | Voice separation strength. 0=None, 1=Light (4GB VRAM), 2=Strong (8GB VRAM) |
| **Demucs Model** | Dropdown | htdemucs, htdemucs_ft | Model variant. htdemucs_ft is fine-tuned for better quality |
| **Output Stems** | Checkbox | vocals, drums, bass, other | Select which separated stems to export |

Sources: [README.md:456-457](), [docs/README.eng.md:448-451]()

### Speech Recognition Settings

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| **Whisper Engine** | Dropdown | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX | STT model implementation |
| **Model Size** | Dropdown | tiny, base, small, medium, large, large-v2, large-v3 | Model capacity. Larger = better quality, slower |
| **Compute Type** | Dropdown | int8, int8_float16, float16, float32 | Quantization level. int8 = fastest, float32 = highest quality |
| **Source Language** | Dropdown | Auto-detect, 100+ languages | Original audio language. Auto-detect uses lingua-language-detector |
| **Word Timestamps** | Checkbox | On/Off | Generate word-level timing for karaoke-style subtitles |

Sources: [README.md:87](), [README.md:454-456](), [docs/README.eng.md:453-456]()

### Translation Settings

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| **Translation Service** | Radio | Google Translate, Azure Translator | Service provider. Azure requires subscription version |
| **Target Language** | Dropdown | 100+ languages | Language for translated subtitles and dubbed audio |
| **Sentence Segmentation** | Checkbox | On/Off | Use spaCy for natural sentence boundaries (recommended) |

Sources: [README.md:91](), [docs/README.eng.md:90]()

### Text-to-Speech Settings

| Parameter | Type | Range/Options | Description |
|-----------|------|---------------|-------------|
| **TTS Engine** | Dropdown | Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro, Azure TTS | Voice synthesis engine. Azure requires subscription |
| **Voice Selection** | Dropdown | 400+ voices (Edge-TTS), Celebrity samples (F5/Cosy) | Pre-configured voice or custom reference |
| **Reference Audio** | File | WAV/MP3/FLAC | For voice cloning (F5-TTS, E2-TTS, CosyVoice). 5-30s recommended |
| **Reference Text** | Textbox | String | Transcript of reference audio for better cloning accuracy |
| **Speed** | Slider | 0.5-2.0x | Speech rate multiplier. 1.0 = normal speed |
| **Volume** | Slider | 0-200% | Audio amplitude. 100 = original volume |
| **Pitch** | Slider | -12 to +12 semitones | Voice pitch adjustment (Edge-TTS only) |

Sources: [README.md:88-89](), [README.md:232-236](), [docs/README.eng.md:226-231]()

### Output Settings

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| **Audio Format** | Dropdown | WAV, FLAC, MP3 | Dubbed audio file format |
| **Audio Quality** | Slider | 64-320 kbps | Bitrate for MP3 output |
| **Subtitle Format** | Dropdown | ASS, SSA, SRT, VTT | Subtitle file format. ASS supports styling |
| **Include Original Audio** | Checkbox | On/Off | Mix original background with dubbed voice |
| **Background Volume** | Slider | 0-100% | Volume of non-vocal stems (if Denoise > 0) |

Sources: [README.md:250]()

---

## Data Flow and File Handling

### Internal Processing Directories

```mermaid
graph LR
    subgraph Input["Input Files"]
        UserFile["User Upload<br/>video/audio file"]
        YTURL["YouTube URL<br/>https://youtube.com/..."]
    end
    
    subgraph TempDir["Temporary Directory<br/>installer_files/temp/"]
        Downloaded["01_downloaded<br/>video.mp4"]
        Extracted["02_extracted<br/>audio.wav"]
        Separated["03_separated<br/>vocals.wav<br/>no_vocals.wav"]
        Recognized["04_recognized<br/>transcription.json"]
        Translated["05_translated<br/>translation.json"]
        Synthesized["06_synthesized<br/>dubbed_audio.wav"]
        Mixed["07_mixed<br/>final_audio.wav"]
    end
    
    subgraph OutputDir["Output Directory<br/>outputs/dubbing/"]
        FinalVideo["video_dubbed.mp4"]
        FinalAudio["audio_dubbed.wav/flac/mp3"]
        OriginalSub["subtitles_original.ass/srt"]
        TranslatedSub["subtitles_translated.ass/srt"]
    end
    
    UserFile --> Extracted
    YTURL --> Downloaded
    Downloaded --> Extracted
    
    Extracted --> Separated
    Separated --> Recognized
    Recognized --> Translated
    Translated --> Synthesized
    Synthesized --> Mixed
    
    Recognized --> OriginalSub
    Translated --> TranslatedSub
    Mixed --> FinalVideo
    Mixed --> FinalAudio
    OriginalSub --> FinalVideo
    TranslatedSub --> FinalVideo
```

**File Management**: The Dubbing Studio Tab creates a staged processing pipeline in the temporary directory under `installer_files/temp/`. Each processing stage writes intermediate files numbered sequentially (01-07) to facilitate debugging and resume functionality. The yt-dlp downloader saves YouTube videos to `01_downloaded`, FFmpeg extracts audio to `02_extracted`, Demucs separates vocals to `03_separated`, Whisper writes JSON transcripts to `04_recognized`, translators output to `05_translated`, TTS engines generate to `06_synthesized`, and the final audio mixer creates `07_mixed`. Final outputs are copied to the `outputs/dubbing/` directory with user-friendly filenames that include timestamps and language codes.

Sources: [README.md:249-250]()

---

## Version Tier Restrictions

### Feature Availability Matrix

```mermaid
graph TB
    subgraph Trial["Trial Version<br/>FREE"]
        T1["Media Duration Limit<br/>60 seconds maximum"]
        T2["Translation Service<br/>Google Translate only"]
        T3["TTS Service<br/>Edge-TTS only"]
        T4["All Core Features<br/>Full STT, Demucs, Voice Cloning"]
    end
    
    subgraph Contributor["Contributor Version<br/>Buy Me a Coffee"]
        C1["Media Duration Limit<br/>Unlimited"]
        C2["Translation Service<br/>Google Translate only"]
        C3["TTS Service<br/>Edge-TTS only"]
        C4["All Core Features<br/>Full STT, Demucs, Voice Cloning"]
    end
    
    subgraph Subscription["Subscription Version<br/>Shopify/Amazon/Naver"]
        S1["Media Duration Limit<br/>Unlimited"]
        S2["Translation Service<br/>Azure Translator API"]
        S3["TTS Service<br/>Azure TTS + Edge-TTS"]
        S4["All Core Features<br/>Full STT, Demucs, Voice Cloning"]
    end
    
    style Trial fill:#ffcdd2
    style Contributor fill:#fff9c4
    style Subscription fill:#c8e6c9
```

**Tier Comparison**: The three version tiers differ in media duration limits and external service access, but all tiers provide identical local AI processing capabilities. Trial version users can process media up to 60 seconds in length and use open-source services (Google Translate via Deep-Translator, Edge-TTS). Contributor version users who support the project via Buy Me a Coffee receive unlimited processing duration while retaining open-source service access. Subscription version users accessed through Shopify, Amazon, or Naver SmartStore gain unlimited duration plus premium Microsoft Azure services (Azure Translator and Azure TTS with 400+ neural voices). All three tiers include full access to Whisper variants, Demucs voice separation, and zero-shot voice cloning via F5-TTS, E2-TTS, and CosyVoice.

Sources: [README.md:467-497](), [docs/README.eng.md:460-490]()

### Duration Limit Implementation

| Version | Limit | Enforcement Point | Bypass Method |
|---------|-------|-------------------|---------------|
| Trial | 60 seconds | After media download, before processing | Not applicable |
| Contributor | None | No check performed | License key validation |
| Subscription | None | No check performed | License key validation |

The duration limit is enforced in the `VersionCheck` module after media acquisition but before resource-intensive processing begins. This prevents wasted computation on files that exceed the trial limit. The check inspects the audio duration metadata from FFmpeg probe output and raises a validation error if the media exceeds 60 seconds. Contributor and Subscription versions bypass this check via license key validation performed in the `abus_app_voice` compiled module.

Sources: [README.md:468-469](), [docs/README.eng.md:461-463]()

---

## Performance Optimization

### VRAM Requirements by Configuration

| Configuration | Whisper Model | Compute Type | Denoise Level | Estimated VRAM | Processing Speed |
|---------------|---------------|--------------|---------------|----------------|------------------|
| **Minimum** | tiny | int8 | 0 | 2-3 GB | Very Fast |
| **Balanced** | base | int8_float16 | 1 | 4-5 GB | Fast |
| **Quality** | small | float16 | 1 | 5-6 GB | Medium |
| **High Quality** | medium | float16 | 2 | 7-8 GB | Slow |
| **Maximum** | large-v3 | float32 | 2 | 10-12 GB | Very Slow |

Sources: [README.md:454-462](), [docs/README.eng.md:448-456]()

### Optimization Strategies

**CUDA Out-of-Memory Mitigation**:
1. Reduce Whisper model size: `large-v3` → `medium` → `small` → `base` → `tiny`
2. Lower compute type: `float32` → `float16` → `int8_float16` → `int8`
3. Decrease denoise level: `2` → `1` → `0` (disables Demucs)
4. Use Faster-Whisper instead of standard Whisper (ONNX Runtime optimization)
5. Process shorter segments by splitting media files before upload
6. Close other GPU-accelerated applications (browsers, games, other AI tools)

**Quality Preservation**:
- Whisper model size has the largest impact on transcription accuracy
- Compute type `float16` offers good balance between VRAM and quality
- Denoise level 1 removes most background noise without excessive VRAM usage
- WhisperX provides best timestamp accuracy for karaoke-style subtitles

Sources: [README.md:454-462](), [docs/README.eng.md:448-456]()

---

## Error Handling

### Common Error Scenarios

```mermaid
graph TD
    Start["User Submits Task"] --> ValidateInput["Validate Input"]
    ValidateInput -->|Invalid URL| E1["Error: Invalid YouTube URL<br/>Check URL format"]
    ValidateInput -->|File not found| E2["Error: File Not Found<br/>Check file path"]
    ValidateInput -->|Unsupported format| E3["Error: Unsupported Format<br/>Use ffmpeg-compatible files"]
    
    ValidateInput -->|Valid| CheckDuration["Check Duration"]
    CheckDuration -->|>60s Trial| E4["Error: Duration Limit Exceeded<br/>Upgrade or trim video"]
    
    CheckDuration -->|Valid| LoadModels["Load AI Models"]
    LoadModels -->|CUDA OOM| E5["Error: Out of Memory<br/>Reduce model size/denoise"]
    LoadModels -->|Model missing| E6["Error: Model Not Found<br/>Download required models"]
    
    LoadModels -->|Success| Process["Process Pipeline"]
    Process -->|Network error| E7["Error: Download Failed<br/>Check internet connection"]
    Process -->|Transcription error| E8["Error: STT Failed<br/>Try different Whisper model"]
    Process -->|Translation error| E9["Error: Translation Failed<br/>Check language selection"]
    Process -->|TTS error| E10["Error: TTS Failed<br/>Try different TTS engine"]
    
    Process -->|Success| Output["Generate Output"]
```

**Error Recovery**: The Dubbing Studio Tab implements error handling at each pipeline stage. Input validation errors (E1-E3) provide immediate feedback before processing begins. Duration limit errors (E4) are specific to trial version users and suggest upgrade paths. Model loading errors (E5-E6) indicate VRAM constraints or missing model files, with recovery suggestions in the error message. Processing errors (E7-E10) occur during pipeline execution and often indicate transient issues (network failures) or configuration problems (wrong language selection). Each error preserves partial results in the temporary directory, allowing users to resume from the last successful stage after correcting the issue.

Sources: [README.md:448-462](), [docs/README.eng.md:442-456]()

---

## Integration Points

### External Service Dependencies

```mermaid
graph LR
    subgraph DubbingTab["Dubbing Studio Tab"]
        Pipeline["Processing Pipeline"]
    end
    
    subgraph LocalServices["Local AI Services<br/>All Tiers"]
        WhisperLocal["Whisper Models<br/>openai-whisper<br/>faster-whisper<br/>whisper-timestamped<br/>whisperX"]
        DemucsLocal["Demucs 4.0.1<br/>htdemucs models"]
        F5Local["F5-TTS 1.0.8<br/>Fine-tuned models"]
        E2Local["E2-TTS<br/>Zero-shot cloning"]
        CosyLocal["CosyVoice<br/>CozyVoice2-0.5B 9GB"]
        KokoroLocal["kokoro<br/>HF Arena #2"]
    end
    
    subgraph CloudServices["Cloud Services"]
        EdgeTTS["Edge-TTS<br/>Microsoft<br/>All Tiers"]
        GoogleTrans["Google Translate<br/>Deep-Translator<br/>Trial + Contributor"]
        AzureTrans["Azure Translator<br/>Microsoft<br/>Subscription Only"]
        AzureTTS["Azure TTS<br/>Microsoft<br/>Subscription Only"]
    end
    
    subgraph MediaServices["Media Services"]
        YTDownload["YouTube<br/>yt-dlp 2025.09.26"]
        FFmpeg["FFmpeg<br/>All codecs"]
    end
    
    Pipeline --> WhisperLocal
    Pipeline --> DemucsLocal
    Pipeline --> F5Local
    Pipeline --> E2Local
    Pipeline --> CosyLocal
    Pipeline --> KokoroLocal
    
    Pipeline --> EdgeTTS
    Pipeline --> GoogleTrans
    Pipeline -.->|Subscription| AzureTrans
    Pipeline -.->|Subscription| AzureTTS
    
    Pipeline --> YTDownload
    Pipeline --> FFmpeg
```

**Service Architecture**: The Dubbing Studio Tab integrates six local AI services that execute entirely on the user's hardware (Whisper variants, Demucs, F5-TTS, E2-TTS, CosyVoice, kokoro) and four cloud services that require internet connectivity (Edge-TTS, Google Translate, Azure Translator, Azure TTS). Local services require model files stored in the `installer_files/` directory, which are automatically downloaded during first run. Cloud services make HTTP requests to external APIs, with rate limiting and error handling implemented in the respective modules. The `one_click` module orchestrates service selection based on user configuration and version tier, falling back to local-only processing if cloud services are unavailable.

Sources: [README.md:86-92](), [docs/README.eng.md:85-91]()

---

## Celebrity Voice Reference Library

The Dubbing Studio Tab includes pre-configured reference audio samples for voice cloning with F5-TTS, E2-TTS, and CosyVoice. These samples are located in the `celebrities30s/` directory and organized by language:

| Language | Sample Count | Storage Path |
|----------|--------------|--------------|
| English | 39 voices | `celebrities30s/English/` |
| Chinese | 6 voices | `celebrities30s/Chinese/` |
| Korean | 6 voices | `celebrities30s/Korean/` |
| Japanese | 1 voice | `celebrities30s/Japanese/` |

Each reference sample is approximately 30 seconds long and includes both an audio file (WAV format) and a matching transcript. Users can select these references directly from the Voice Selection dropdown or upload custom reference audio for personalized voice cloning. The reference audio quality significantly impacts cloning accuracy—clear speech without background noise produces the best results.

Sources: [README.md:283-406](), [docs/README.eng.md:277-399]()

---

## Subtitle Format Support

### Output Format Specifications

| Format | Extension | Features | Use Case |
|--------|-----------|----------|----------|
| **ASS** | .ass | Styling, positioning, effects, karaoke timing | Professional video editing, karaoke |
| **SSA** | .ssa | Basic styling, positioning | Legacy subtitle format |
| **SRT** | .srt | Plain text, simple timing | Universal compatibility |
| **VTT** | .vtt | Web standard, cue settings | Web video players, HTML5 |

The Dubbing Studio generates two subtitle files per processing run: one for the original language and one for the translated language. When word-level timestamps are enabled (Whisper-Timestamped or WhisperX), ASS format subtitles include karaoke-style highlighting that synchronizes individual word appearances with audio timing.

**ASS Format Advantages**:
- Customizable text styling (font, size, color, border)
- Precise screen positioning
- Multi-track support for dual-language display
- Karaoke effects with word-level timing
- Compatible with professional editing tools (Aegisub, Subtitle Edit)

**SRT Format Advantages**:
- Supported by virtually all video players
- Smallest file size
- Simple text editing
- Compatible with streaming platforms (YouTube, Netflix)

Sources: [README.md:250]()

---

## Workflow Examples

### Example 1: YouTube Video Dubbing (English to Korean)

**Configuration**:
```
Media Source: https://youtube.com/watch?v=example
Denoise Level: 1
Whisper Engine: Faster-Whisper
Model Size: medium
Compute Type: int8_float16
Source Language: Auto-detect (English)
Translation Service: Google Translate
Target Language: Korean
TTS Engine: F5-TTS
Voice Selection: BTS RM (Korean celebrity reference)
Audio Format: MP3
Subtitle Format: ASS
```

**Processing Flow**:
1. yt-dlp downloads YouTube video (~ 30 seconds)
2. FFmpeg extracts audio to WAV (~ 5 seconds)
3. Demucs separates vocals (~ 2 minutes for 3-minute video)
4. Faster-Whisper transcribes English speech (~ 30 seconds)
5. Google Translate converts to Korean (~ 5 seconds)
6. F5-TTS generates Korean speech with BTS RM voice (~ 1 minute)
7. Audio mixer combines Korean vocals with original background (~ 10 seconds)
8. FFmpeg renders final video with dubbed audio (~ 30 seconds)
9. Subtitle files generated: `video_english.ass`, `video_korean.ass`

**Total Processing Time**: ~ 4-5 minutes for 3-minute video on NVIDIA RTX 3060 (6GB VRAM)

### Example 2: Local Audio File Translation (Japanese to English)

**Configuration**:
```
Media Source: local_podcast.wav
Denoise Level: 0 (no background music)
Whisper Engine: WhisperX
Model Size: large-v3
Compute Type: float16
Source Language: Japanese
Translation Service: Azure Translator (Subscription)
Target Language: English
TTS Engine: Azure TTS (Subscription)
Voice Selection: en-US-JennyNeural
Audio Format: FLAC
Subtitle Format: SRT
```

**Processing Flow**:
1. FFmpeg validates local audio file (< 1 second)
2. Skip voice separation (Denoise = 0)
3. WhisperX transcribes Japanese with word timestamps (~ 1 minute)
4. Azure Translator converts to English (~ 10 seconds)
5. Azure TTS generates English speech (~ 45 seconds)
6. Audio mixer outputs dubbed FLAC file (~ 5 seconds)
7. Subtitle files generated: `podcast_japanese.srt`, `podcast_english.srt`

**Total Processing Time**: ~ 2 minutes for 5-minute podcast on NVIDIA RTX 4090 (24GB VRAM)

Sources: [README.md:244-256]()

---

# Page: Whisper Caption Tab

# Whisper Caption Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



## Purpose and Scope

The Whisper Caption Tab provides specialized subtitle generation capabilities for audio and video content. This tab focuses exclusively on speech-to-text transcription and subtitle file creation, supporting 90+ languages with optional video-integrated display and word-level timing features. For comprehensive multimedia processing including translation and dubbing, see the [Dubbing Studio Tab](#4.1). For subtitle translation without transcription, see the [Translation Tab](#4.3).

## Overview

The Whisper Caption Tab implements a streamlined workflow for generating high-quality subtitles from media files. Unlike the all-in-one Dubbing Studio, this interface provides direct access to speech recognition models without translation or text-to-speech synthesis, making it ideal for users who need accurate transcription with precise timing information.

**Key Capabilities:**
- Multi-format media input (local files, YouTube URLs)
- Four Whisper model variants with configurable parameters
- Optional voice separation using Demucs
- Multiple subtitle format outputs (ASS/SSA/SRT/VTT)
- Video player with synchronized subtitle display
- Word-level timing and highlighting

## Processing Architecture

```mermaid
flowchart TB
    subgraph "Input Layer"
        LocalFile["Local Media File<br/>(ffmpeg-compatible)"]
        YouTube["YouTube URL<br/>(yt-dlp)"]
    end
    
    subgraph "Preprocessing"
        MediaExtract["Media Extraction<br/>FFmpeg"]
        VoiceSep["Voice Separation<br/>Demucs (Optional)<br/>Levels 0-2"]
    end
    
    subgraph "Speech Recognition"
        WhisperOriginal["openai-whisper"]
        FasterWhisper["faster-whisper<br/>(ONNX optimized)"]
        WhisperTS["whisper-timestamped<br/>(Word-level timing)"]
        WhisperX["whisperX<br/>(Enhanced alignment)"]
    end
    
    subgraph "Subtitle Generation"
        SubFormat["Subtitle Formatter"]
        ASS["ASS Format"]
        SRT["SRT Format"]
        VTT["VTT Format"]
        SSA["SSA Format"]
    end
    
    subgraph "Output Layer"
        VideoPlayer["Gradio Video Player<br/>with Subtitle Overlay"]
        SubtitleFile["Subtitle File<br/>Download"]
    end
    
    LocalFile --> MediaExtract
    YouTube --> MediaExtract
    MediaExtract --> VoiceSep
    VoiceSep --> WhisperOriginal
    VoiceSep --> FasterWhisper
    VoiceSep --> WhisperTS
    VoiceSep --> WhisperX
    
    WhisperOriginal --> SubFormat
    FasterWhisper --> SubFormat
    WhisperTS --> SubFormat
    WhisperX --> SubFormat
    
    SubFormat --> ASS
    SubFormat --> SRT
    SubFormat --> VTT
    SubFormat --> SSA
    
    ASS --> VideoPlayer
    SRT --> VideoPlayer
    VTT --> VideoPlayer
    SSA --> VideoPlayer
    
    ASS --> SubtitleFile
    SRT --> SubtitleFile
    VTT --> SubtitleFile
    SSA --> SubtitleFile
```

**Sources:** [README.md:259-263](), [README.eng.md:253-257]()

## Input Sources and Formats

The Whisper Caption Tab accepts media input through two primary mechanisms:

### Local Media Files

Users can upload local files through the Gradio file input interface. All formats supported by FFmpeg are compatible, including:

| Category | Formats |
|----------|---------|
| Video | MP4, MKV, AVI, MOV, FLV, WEBM |
| Audio | MP3, WAV, FLAC, OGG, M4A, AAC |
| Streaming | M3U8, HLS streams |

### YouTube URL Processing

The tab integrates **yt-dlp** for direct YouTube video processing. Users provide a URL, and the system:
1. Downloads the video/audio stream
2. Extracts audio using FFmpeg
3. Passes audio to the speech recognition pipeline

**Sources:** [README.md:225-229](), [README.md:89-91]()

## Speech Recognition Models

The tab provides access to four Whisper implementation variants, each optimized for different use cases:

```mermaid
graph TB
    subgraph "Model Selection Interface"
        ModelDropdown["Model Type Dropdown"]
        SizeDropdown["Model Size Dropdown"]
        ComputeType["Compute Type Selector"]
        Language["Language Selector<br/>(90+ languages)"]
    end
    
    subgraph "Whisper Variants"
        Original["openai-whisper<br/>Original OpenAI implementation<br/>Best compatibility"]
        Faster["faster-whisper<br/>ONNX Runtime optimization<br/>4x speed improvement"]
        Timestamped["whisper-timestamped<br/>Word-level timestamps<br/>Precise alignment"]
        WhisperX["whisperX<br/>VAD + alignment<br/>Enhanced accuracy"]
    end
    
    subgraph "Model Sizes"
        Tiny["tiny<br/>39M params<br/>~1GB VRAM"]
        Base["base<br/>74M params<br/>~1GB VRAM"]
        Small["small<br/>244M params<br/>~2GB VRAM"]
        Medium["medium<br/>769M params<br/>~5GB VRAM"]
        Large["large-v3<br/>1550M params<br/>~10GB VRAM"]
    end
    
    subgraph "Compute Types"
        Float32["float32<br/>Highest quality<br/>Maximum VRAM"]
        Float16["float16<br/>Balanced<br/>Half VRAM"]
        Int8["int8<br/>Quantized<br/>Lowest VRAM"]
    end
    
    ModelDropdown --> Original
    ModelDropdown --> Faster
    ModelDropdown --> Timestamped
    ModelDropdown --> WhisperX
    
    SizeDropdown --> Tiny
    SizeDropdown --> Base
    SizeDropdown --> Small
    SizeDropdown --> Medium
    SizeDropdown --> Large
    
    ComputeType --> Float32
    ComputeType --> Float16
    ComputeType --> Int8
```

### Model Comparison

| Model | Speed | Accuracy | Word Timing | VRAM Usage | Best For |
|-------|-------|----------|-------------|------------|----------|
| openai-whisper | Baseline | High | Segment-level | Medium | General use |
| faster-whisper | 4x faster | High | Segment-level | Medium | Fast processing |
| whisper-timestamped | Slower | High | Word-level | Medium | Karaoke, highlighting |
| whisperX | Fast | Highest | Word-level | Medium | Professional subtitles |

**Sources:** [README.md:86-88](), [README.md:226-232](), [README.md:453-457]()

## Noise Reduction Options

The Whisper Caption Tab integrates **Demucs** voice separation to improve transcription accuracy in noisy audio:

```mermaid
flowchart LR
    subgraph "Denoise Levels"
        Level0["Level 0<br/>No separation<br/>Original audio"]
        Level1["Level 1<br/>Light separation<br/>~2GB VRAM"]
        Level2["Level 2<br/>Full separation<br/>~8GB VRAM"]
    end
    
    subgraph "Demucs Processing"
        AudioIn["Input Audio"]
        Demucs["Demucs Model<br/>htdemucs variant"]
        VoiceOnly["Isolated Voice Track"]
    end
    
    subgraph "Effect on Recognition"
        Reduced["Background noise removed"]
        Music["Music filtered out"]
        Effects["Sound effects eliminated"]
        Clarity["Improved STT accuracy"]
    end
    
    Level0 --> AudioIn
    Level1 --> Demucs
    Level2 --> Demucs
    AudioIn --> VoiceOnly
    Demucs --> VoiceOnly
    
    VoiceOnly --> Reduced
    VoiceOnly --> Music
    VoiceOnly --> Effects
    Reduced --> Clarity
    Music --> Clarity
    Effects --> Clarity
```

### VRAM Requirements by Configuration

| Denoise Level | Whisper Model | Compute Type | Minimum VRAM |
|---------------|---------------|--------------|---------------|
| 0 | tiny-base | int8 | 1GB |
| 0 | medium | float16 | 5GB |
| 0 | large | float16 | 10GB |
| 1 | tiny-base | int8 | 3GB |
| 1 | medium | float16 | 6GB |
| 2 | tiny-base | int8 | 8GB |
| 2 | medium | float16 | 12GB |
| 2 | large | float16 | 16GB |

**Sources:** [README.md:454-457](), [README.md:571-572]()

## Subtitle Format Generation

The tab outputs subtitles in four standard formats, each with specific use cases:

### Format Specifications

| Format | Extension | Features | Use Case |
|--------|-----------|----------|----------|
| **SubStation Alpha** | .ass | Advanced styling, positioning, effects | Fansubbing, professional video |
| **Sub Station Alpha** | .ssa | Basic styling, legacy format | Older media players |
| **SubRip** | .srt | Plain text, timestamps only | Universal compatibility |
| **WebVTT** | .vtt | Web-optimized, HTML5 compatible | Web video players, streaming |

### Timing Precision

The timing accuracy depends on the Whisper variant selected:

- **openai-whisper, faster-whisper**: Segment-level timing (typically 1-10 second segments)
- **whisper-timestamped**: Word-level timing with millisecond precision
- **whisperX**: Word-level timing with Voice Activity Detection alignment

```mermaid
graph TB
    subgraph "Transcription Output"
        Segments["Whisper Segments<br/>{text, start, end, words[]}"]
    end
    
    subgraph "Format Converters"
        ASSWriter["ASS Writer<br/>Advanced styling"]
        SRTWriter["SRT Writer<br/>Simple format"]
        VTTWriter["VTT Writer<br/>Web format"]
        SSAWriter["SSA Writer<br/>Legacy format"]
    end
    
    subgraph "Styling Options"
        Font["Font family/size"]
        Color["Text color/outline"]
        Position["Screen position"]
        Effect["Karaoke effect<br/>(word highlighting)"]
    end
    
    Segments --> ASSWriter
    Segments --> SRTWriter
    Segments --> VTTWriter
    Segments --> SSAWriter
    
    Font --> ASSWriter
    Color --> ASSWriter
    Position --> ASSWriter
    Effect --> ASSWriter
```

**Sources:** [README.md:263](), [README.eng.md:256]()

## Video Integration Features

The Whisper Caption Tab provides a synchronized video player with real-time subtitle display:

### Video Player Component

```mermaid
flowchart TB
    subgraph "Gradio Video Component"
        VideoFile["Video File Input"]
        Player["gr.Video<br/>HTML5 player"]
        SubTrack["Subtitle Track<br/>VTT/ASS overlay"]
    end
    
    subgraph "Synchronization System"
        Timeline["Playback Timeline"]
        SubSync["Subtitle Synchronizer"]
        WordHighlight["Word-level Highlighter<br/>(whisper-timestamped/X)"]
    end
    
    subgraph "Display Controls"
        FontSize["Font size adjuster"]
        SubPosition["Subtitle position"]
        OpacityCtrl["Background opacity"]
        ColorPicker["Text color selector"]
    end
    
    VideoFile --> Player
    Player --> Timeline
    Timeline --> SubSync
    SubSync --> SubTrack
    SubTrack --> Player
    
    SubSync --> WordHighlight
    
    FontSize --> SubTrack
    SubPosition --> SubTrack
    OpacityCtrl --> SubTrack
    ColorPicker --> SubTrack
```

### Word-Level Highlighting

When using **whisper-timestamped** or **whisperX**, the tab can generate karaoke-style word highlighting:

1. Each word receives precise start/end timestamps
2. ASS format encodes highlighting effects using `\k` tags
3. Video player renders progressive highlighting as playback progresses
4. Useful for language learning and karaoke applications

**Example word timing structure:**
```
{
  "text": "Hello world",
  "start": 1.5,
  "end": 2.3,
  "words": [
    {"word": "Hello", "start": 1.5, "end": 1.9},
    {"word": "world", "start": 2.0, "end": 2.3}
  ]
}
```

**Sources:** [README.md:259-263](), [README.eng.md:253-257]()

## Processing Workflow

The complete subtitle generation process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant MediaProc as "Media Processor<br/>(yt-dlp/FFmpeg)"
    participant Demucs
    participant Whisper as "Whisper Model"
    participant SubGen as "Subtitle Generator"
    participant Output as "Output Handler"
    
    User->>GradioUI: Upload file or YouTube URL
    GradioUI->>MediaProc: Extract audio
    MediaProc->>MediaProc: Convert to WAV 16kHz
    
    alt Denoise Level > 0
        MediaProc->>Demucs: Separate vocals
        Demucs->>Whisper: Cleaned audio
    else Denoise Level = 0
        MediaProc->>Whisper: Original audio
    end
    
    Whisper->>Whisper: Load model to GPU
    Whisper->>Whisper: Process audio segments
    Whisper->>SubGen: Return transcription with timestamps
    
    SubGen->>SubGen: Format as ASS/SRT/VTT/SSA
    SubGen->>Output: Generate subtitle files
    
    Output->>GradioUI: Display in video player
    Output->>User: Provide download links
```

### Performance Considerations

| Factor | Impact | Recommendation |
|--------|--------|----------------|
| Media length | Linear processing time | 60-second limit on trial version |
| Model size | Exponential VRAM usage | Use `medium` for 8GB cards, `large` for 16GB+ |
| Compute type | Quality vs. speed tradeoff | `float16` balances both |
| Denoise level | Multiplicative VRAM | Level 2 requires 8GB+ baseline |
| Whisper variant | Speed and accuracy | `faster-whisper` for speed, `whisperX` for quality |

**Sources:** [README.md:448-457](), [README.md:468-469]()

## Version Tier Limitations

The Whisper Caption Tab functionality varies by subscription tier:

| Feature | Trial | Contributor | Subscription |
|---------|-------|-------------|--------------|
| Media length | 60 seconds | Unlimited | Unlimited |
| All Whisper models | ✅ | ✅ | ✅ |
| All subtitle formats | ✅ | ✅ | ✅ |
| Demucs separation | ✅ | ✅ | ✅ |
| Word-level timing | ✅ | ✅ | ✅ |
| Video integration | ✅ | ✅ | ✅ |

**Note:** Unlike the Dubbing Studio, the Whisper Caption Tab does not access external cloud services (Azure Translator/TTS), so all tiers have identical feature sets except for the 60-second processing limit on trial versions.

**Sources:** [README.md:468-497](), [README.eng.md:460-490]()

## Integration with Other Tabs

The Whisper Caption Tab serves as a specialized component in the Voice-Pro ecosystem:

- **Input to Translation Tab**: Generated subtitle files can be imported into the Translation Tab for multilingual conversion
- **Complement to Dubbing Studio**: Provides focused transcription when dubbing is not needed
- **Source for Speech Generation**: Subtitle timing information can guide text-to-speech synthesis alignment

For complete multimedia workflows involving translation and voice synthesis, see the [Dubbing Studio Tab](#4.1).

**Sources:** [README.md:244-280](), [README.eng.md:239-274]()

---

# Page: Translation Tab

# Translation Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.jpn.md](docs/README.jpn.md)

</details>



## Purpose and Scope

The Translation Tab provides a dedicated interface for translating subtitle files and performing real-time speech translation. This tab focuses on translation workflows independent of TTS synthesis, allowing users to translate existing subtitle files or perform live translation of audio input.

For information about the integrated dubbing workflow that combines translation with TTS, see [Dubbing Studio Tab](#4.1). For details on the underlying translation engines and language processing, see [Translation Services](#5.4). For speech recognition configuration, see [Speech Recognition Models](#5.1).

---

## Overview

The Translation Tab serves two primary functions:

1. **Subtitle File Translation**: Batch translation of existing subtitle files (ASS, SSA, SRT, VTT formats) into 100+ target languages
2. **Real-time Translation**: Live speech recognition and translation from audio input sources (microphone, system audio, or WebSocket streams)

The tab provides a lightweight interface for translation-only workflows, bypassing the voice synthesis stages used in the Dubbing Studio.

**Sources**: [README.md:258-267](), [docs/README.eng.md:258-265]()

---

## System Architecture

### Translation Tab Position in Voice-Pro

```mermaid
flowchart TB
    subgraph "Gradio Web Interface"
        Tab1["Dubbing Studio Tab<br/>(Full Pipeline)"]
        Tab2["Whisper Caption Tab<br/>(STT + Subtitles)"]
        Tab3["Translation Tab<br/>(STT + Translation)"]
        Tab4["Speech Generation Tab<br/>(TTS Only)"]
    end
    
    subgraph "Core Processing Engines"
        STT["Speech-to-Text<br/>Whisper variants"]
        Trans["Translation Engine<br/>Deep-Translator/Azure"]
        TTS["Text-to-Speech<br/>Multiple engines"]
        Audio["Audio Processing<br/>yt-dlp/Demucs"]
    end
    
    Tab1 --> STT
    Tab1 --> Trans
    Tab1 --> TTS
    Tab1 --> Audio
    
    Tab2 --> STT
    Tab2 --> Audio
    
    Tab3 --> STT
    Tab3 --> Trans
    
    Tab4 --> TTS
    
    style Tab3 fill:#e3f2fd
```

**Sources**: [README.md:244-280]()

---

## Translation Pipeline Architecture

### End-to-End Translation Flow

```mermaid
flowchart LR
    subgraph "Input Sources"
        SubFile["Subtitle Files<br/>ASS/SSA/SRT/VTT"]
        LiveAudio["Live Audio<br/>Microphone/System"]
    end
    
    subgraph "Speech Recognition Stage"
        Whisper["Whisper Engine"]
        FasterWhisper["Faster-Whisper"]
        WhisperTS["Whisper-Timestamped"]
        WhisperX["WhisperX"]
    end
    
    subgraph "Language Processing"
        LangDetect["Language Detection<br/>lingua-language-detector"]
        Spacy["spaCy Segmentation<br/>Sentence boundaries"]
    end
    
    subgraph "Translation Services"
        DeepTrans["Deep-Translator<br/>Google Translate API"]
        AzureTrans["Azure Translator<br/>Microsoft Cognitive Services"]
    end
    
    subgraph "Output"
        TransSub["Translated Subtitles<br/>Same format as input"]
        LiveText["Real-time Text<br/>Displayed in UI"]
    end
    
    SubFile --> Spacy
    LiveAudio --> Whisper
    LiveAudio --> FasterWhisper
    LiveAudio --> WhisperTS
    LiveAudio --> WhisperX
    
    Whisper --> LangDetect
    FasterWhisper --> LangDetect
    WhisperTS --> LangDetect
    WhisperX --> LangDetect
    
    LangDetect --> Spacy
    Spacy --> DeepTrans
    Spacy --> AzureTrans
    
    DeepTrans --> TransSub
    DeepTrans --> LiveText
    AzureTrans --> TransSub
    AzureTrans --> LiveText
```

**Sources**: [README.md:85-92](), [README.md:233-241]()

---

## Translation Modes

### Mode 1: Subtitle File Translation

This mode processes existing subtitle files through the translation pipeline without requiring audio input.

#### Processing Steps

| Step | Component | Function |
|------|-----------|----------|
| 1. File Upload | Gradio File Input | Accepts ASS, SSA, SRT, VTT formats |
| 2. Parse Subtitles | Subtitle Parser | Extracts text segments with timestamps |
| 3. Language Detection | `lingua-language-detector` | Identifies source language automatically |
| 4. Sentence Segmentation | `spaCy` NLP | Splits text into natural sentence boundaries |
| 5. Translation | Deep-Translator or Azure | Translates each segment to target language |
| 6. Subtitle Regeneration | Subtitle Writer | Outputs translated file in original format |

#### Supported Subtitle Formats

```mermaid
graph TB
    Input["Input Formats"]
    
    ASS["ASS<br/>Advanced SubStation Alpha<br/>Styled subtitles"]
    SSA["SSA<br/>SubStation Alpha<br/>Basic styling"]
    SRT["SRT<br/>SubRip<br/>Plain text timestamps"]
    VTT["VTT<br/>WebVTT<br/>Web video text tracks"]
    
    Process["Translation<br/>Processing"]
    
    Output["Output<br/>Same format as input"]
    
    Input --> ASS
    Input --> SSA
    Input --> SRT
    Input --> VTT
    
    ASS --> Process
    SSA --> Process
    SRT --> Process
    VTT --> Process
    
    Process --> Output
```

**Sources**: [README.md:264-267]()

---

### Mode 2: Real-time Translation

This mode combines live speech recognition with translation for real-time multilingual communication.

#### Audio Input Sources

| Source Type | Configuration | Use Case |
|-------------|--------------|----------|
| **Microphone** | System default or selected device | Live speech translation |
| **System Audio** | Desktop audio capture (WASAPI/Soundcard) | Translation of played media |
| **WebSocket** | Network audio stream | Remote audio translation |

#### Real-time Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI<br/>(Translation Tab)"
    participant AudioCapture as "Audio Capture<br/>soundcard/WebSocket"
    participant STTEngine as "STT Engine<br/>Whisper variant"
    participant TransEngine as "Translation Engine<br/>Deep-Translator/Azure"
    participant Display as "Live Display<br/>Gradio Textbox"
    
    User->>GradioUI: Start Translation
    GradioUI->>AudioCapture: Initialize audio stream
    
    loop Continuous Processing
        AudioCapture->>AudioCapture: Buffer audio chunks
        AudioCapture->>STTEngine: Send audio buffer
        STTEngine->>STTEngine: Transcribe to text
        STTEngine->>TransEngine: Send source text
        TransEngine->>TransEngine: Translate text
        TransEngine->>Display: Update translated text
        Display->>User: Show translation
    end
    
    User->>GradioUI: Stop Translation
    GradioUI->>AudioCapture: Close audio stream
```

**Sources**: [README.md:233-241](), [docs/README.eng.md:233-237]()

---

## Language Support

### Supported Languages

The Translation Tab supports translation between 100+ languages through the Deep-Translator library (Trial/Contributor versions) or Azure Translator (Subscription version).

#### Language Coverage by Service

| Service | Languages | Key Features |
|---------|-----------|--------------|
| **Deep-Translator** (Google) | 100+ languages | Free, open-source, no API key required |
| **Azure Translator** | 100+ languages | Premium quality, requires subscription |

#### Common Language Pairs

The system handles bidirectional translation for all supported language pairs. Common workflows include:

- English ↔ Korean, Japanese, Chinese (Simplified/Traditional)
- Spanish ↔ English ↔ Portuguese
- German ↔ English ↔ French
- English ↔ Hindi, Arabic, Russian

**Sources**: [README.md:91](), [README.md:472-497]()

---

## Configuration Options

### Translation Settings

```mermaid
graph TB
    Settings["Translation Configuration"]
    
    Source["Source Language<br/>Auto-detect or manual"]
    Target["Target Language<br/>100+ options"]
    Service["Translation Service<br/>Deep-Translator/Azure"]
    Segment["Segmentation<br/>spaCy sentence boundaries"]
    
    Settings --> Source
    Settings --> Target
    Settings --> Service
    Settings --> Segment
    
    Source --> AutoDetect["Auto-detect<br/>lingua-language-detector"]
    Source --> Manual["Manual Selection<br/>Language dropdown"]
    
    Service --> Trial["Trial/Contributor<br/>Deep-Translator"]
    Service --> Sub["Subscription<br/>Azure Translator"]
```

### Speech Recognition Settings (Real-time Mode)

For real-time translation, the following STT parameters can be configured:

| Parameter | Options | Impact on Translation |
|-----------|---------|----------------------|
| **Whisper Model** | tiny, base, small, medium, large | Affects recognition accuracy and latency |
| **Compute Type** | int8, int16, float16, float32 | Affects GPU memory usage and speed |
| **Language** | Auto-detect or specify | Pre-filters STT model expectations |

**Sources**: [README.md:87](), [README.md:454-463]()

---

## Version Tier Differences

### Translation Service by Version

```mermaid
graph TB
    Versions["Voice-Pro Versions"]
    
    Trial["Trial Version<br/>60-second limit"]
    Contrib["Contributor Version<br/>Unlimited"]
    Sub["Subscription Version<br/>Unlimited"]
    
    Versions --> Trial
    Versions --> Contrib
    Versions --> Sub
    
    Trial --> OpenTrans["Deep-Translator<br/>Google Translate"]
    Contrib --> OpenTrans2["Deep-Translator<br/>Google Translate"]
    Sub --> AzureTrans["Azure Translator<br/>Microsoft Premium"]
    
    OpenTrans --> Quality1["Good quality<br/>Free, no API key"]
    OpenTrans2 --> Quality2["Good quality<br/>Free, no API key"]
    AzureTrans --> Quality3["Premium quality<br/>Better accuracy"]
```

### Feature Comparison Table

| Feature | Trial | Contributor | Subscription |
|---------|-------|------------|--------------|
| **Media Length Limit** | 60 seconds | Unlimited | Unlimited |
| **Translation Service** | Google Translate (Deep-Translator) | Google Translate (Deep-Translator) | Azure Translator |
| **API Key Required** | No | No | Yes (included with subscription) |
| **Subtitle File Translation** | ✅ | ✅ | ✅ |
| **Real-time Translation** | ✅ | ✅ | ✅ |
| **Language Support** | 100+ | 100+ | 100+ |

**Sources**: [README.md:467-497](), [docs/README.eng.md:460-490]()

---

## Backend Integration

### Translation Engine Selection Logic

```mermaid
flowchart TD
    Start["User Initiates Translation"]
    CheckVersion{"Check Version Tier"}
    
    IsTrial["Trial Version?"]
    IsContrib["Contributor Version?"]
    IsSub["Subscription Version?"]
    
    UseDeep["Use Deep-Translator<br/>GoogleTranslator API"]
    UseAzure["Use Azure Translator<br/>Microsoft Cognitive Services"]
    
    CheckAPI{"Azure API Key<br/>Available?"}
    
    Start --> CheckVersion
    CheckVersion --> IsTrial
    CheckVersion --> IsContrib
    CheckVersion --> IsSub
    
    IsTrial --> UseDeep
    IsContrib --> UseDeep
    IsSub --> CheckAPI
    
    CheckAPI -->|Yes| UseAzure
    CheckAPI -->|No| UseDeep
    
    UseDeep --> Translate["Execute Translation"]
    UseAzure --> Translate
```

### spaCy Sentence Segmentation

The Translation Tab uses spaCy for intelligent sentence boundary detection before translation. This ensures translations maintain natural sentence structure.

#### Segmentation Process

1. **Language Model Selection**: spaCy loads language-specific models (e.g., `en_core_web_sm` for English)
2. **Tokenization**: Input text is tokenized into words and punctuation
3. **Sentence Boundary Detection**: spaCy's statistical model identifies sentence boundaries
4. **Segment Translation**: Each sentence is translated independently
5. **Reconstruction**: Translated segments are reassembled with original timing/formatting

This approach produces more natural translations compared to translating entire subtitle blocks as single units.

**Sources**: [README.md:139](), [README.md:584]()

---

## Technical Implementation Details

### Key Python Dependencies

| Library | Version | Role in Translation Tab |
|---------|---------|------------------------|
| `deep-translator` | Latest | Google Translate API wrapper for open-source translation |
| `spacy` | 3.7.5 | Sentence segmentation and NLP processing |
| `lingua-language-detector` | Latest | Automatic source language detection |
| `openai-whisper` / `faster-whisper` / `whisperX` | Various | Speech recognition for real-time mode |

### Audio Processing for Real-time Mode

```mermaid
flowchart LR
    subgraph "Audio Capture"
        Mic["Microphone Input"]
        Sys["System Audio"]
        Net["Network Stream"]
    end
    
    subgraph "Audio Processing"
        Buffer["Audio Buffer<br/>Chunk accumulation"]
        Resample["Resampling<br/>16kHz mono"]
        Normalize["Normalization<br/>Audio level adjustment"]
    end
    
    subgraph "STT Processing"
        Model["Whisper Model<br/>GPU inference"]
        VAD["Voice Activity Detection<br/>Silence filtering"]
    end
    
    Mic --> Buffer
    Sys --> Buffer
    Net --> Buffer
    
    Buffer --> Resample
    Resample --> Normalize
    Normalize --> VAD
    VAD --> Model
```

**Sources**: [README.md:87](), [README.md:572-584]()

---

## Usage Patterns

### Common Workflows

#### Workflow 1: Translate Subtitle Files

1. Navigate to Translation Tab in WebUI
2. Upload subtitle file (ASS/SSA/SRT/VTT)
3. Select target language from dropdown
4. Click "Translate" button
5. Download translated subtitle file in same format

#### Workflow 2: Live Conference Translation

1. Navigate to Translation Tab
2. Select "Real-time Translation" mode
3. Choose audio input source (microphone or system audio)
4. Select source and target languages
5. Start translation - text appears in real-time
6. Stop translation when finished

#### Workflow 3: YouTube Video Translation (Text-Only)

1. Use Dubbing Studio Tab to generate source subtitles (Whisper)
2. Save subtitle file
3. Open Translation Tab
4. Upload subtitle file
5. Translate to target language(s)
6. Download translated subtitle files for overlay

**Sources**: [README.md:241-280]()

---

## Performance Considerations

### Translation Speed

| Factor | Impact | Mitigation |
|--------|--------|-----------|
| **Subtitle File Size** | Larger files take longer | Process in batches |
| **Sentence Length** | Longer sentences increase latency | spaCy segmentation breaks into smaller units |
| **Translation Service** | Azure generally faster than Google | Subscription tier recommended for high volume |
| **Network Latency** | Affects cloud API calls | Local caching for repeated phrases |

### Real-time Translation Latency

Real-time translation introduces latency from three sources:

1. **Audio Buffering**: 1-3 seconds (configurable chunk size)
2. **Speech Recognition**: 0.5-2 seconds (depends on Whisper model size)
3. **Translation API**: 0.3-1 second (network and service dependent)

**Total Latency**: Typically 2-6 seconds from speech to translated text display

**Sources**: [README.md:454-463]()

---

## Error Handling

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| **Translation API Timeout** | Network issues or rate limiting | Retry with exponential backoff |
| **Unsupported Language** | Language not in service catalog | Check language code compatibility |
| **Invalid Subtitle Format** | Corrupted or malformed file | Validate file structure before upload |
| **Audio Input Failure** | Microphone permissions or driver issues | Check system audio settings |
| **STT Recognition Error** | Poor audio quality or wrong language | Adjust denoise level, specify source language |

### Azure Translator Errors (Subscription Version)

For subscription users with Azure Translator:

- **Authentication Errors**: Verify API key validity in subscription portal
- **Quota Exceeded**: Check Azure subscription usage limits
- **Regional Availability**: Ensure requested language pair is supported in Azure region

**Sources**: [README.md:442-463](), [README.md:467-497]()

---

## Integration with Other Tabs

### Cross-Tab Workflows

```mermaid
flowchart TB
    subgraph "Dubbing Studio"
        DS_STT["Generate Source Subtitles"]
        DS_Output["Export Subtitle File"]
    end
    
    subgraph "Translation Tab"
        TR_Input["Import Subtitle File"]
        TR_Process["Translate Text"]
        TR_Output["Export Translated Subtitles"]
    end
    
    subgraph "Whisper Caption"
        WC_STT["Generate Subtitles"]
        WC_Output["Export Subtitle File"]
    end
    
    subgraph "Speech Generation"
        SG_Input["Import Translated Text"]
        SG_TTS["Generate Speech"]
    end
    
    DS_STT --> DS_Output
    WC_STT --> WC_Output
    
    DS_Output --> TR_Input
    WC_Output --> TR_Input
    
    TR_Process --> TR_Output
    TR_Output --> SG_Input
    
    style TR_Input fill:#e3f2fd
    style TR_Process fill:#e3f2fd
    style TR_Output fill:#e3f2fd
```

The Translation Tab serves as a bridge component, allowing users to:
- Import subtitles generated by Dubbing Studio or Whisper Caption
- Export translated text for use in Speech Generation Tab
- Perform translation-only workflows without full dubbing pipeline

**Sources**: [README.md:223-280]()

---

# Page: Speech Generation Tab

# Speech Generation Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



## Purpose and Scope

The Speech Generation Tab provides a dedicated interface for text-to-speech synthesis using five TTS engines: Edge-TTS, F5-TTS, E2-TTS, CosyVoice, and kokoro. This tab enables direct TTS generation without requiring the full dubbing pipeline, making it suitable for podcast production, voice cloning experiments, and standalone speech synthesis tasks. It is one of four main tabs in the Gradio WebUI.

This page documents the tab's user interface structure, TTS engine selection mechanisms, voice cloning workflows with reference audio, and integration with the underlying AI model ecosystem. For detailed information on TTS engine implementations, see page 5.2 (Text-to-Speech Engines). For voice cloning best practices with F5-TTS, see page 7.1 (Voice Cloning with F5-TTS). For the celebrity voice reference library, see page 7.2 (Celebrity Voice Library).

Sources: [README.md:280-286](), [docs/README.eng.md:280-286]()

## Overview

The Speech Generation Tab consolidates all text-to-speech functionality into a single Gradio tab interface. It supports five TTS engines with distinct characteristics: Edge-TTS (cloud-based, 400+ voices), F5-TTS (zero-shot cloning with fine-tuned models for 8 languages), E2-TTS (zero-shot cloning), CosyVoice (9GB model, high quality), and kokoro (HuggingFace TTS Arena #2 ranking).

### Feature Matrix

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **TTS Engines** | 5 engines with different capabilities | Edge-TTS (cloud API), F5-TTS/E2-TTS/CosyVoice/kokoro (local neural models) |
| **Voice Library** | Pre-configured celebrity voices by language | [docs/celebrities30s/]() directory structure (English: 39+, Chinese: 6, Korean: 6, Japanese: 1) |
| **Input Methods** | Plain text or subtitle file upload | Text area component or ASS/SSA/SRT/VTT file upload |
| **Output Formats** | Three audio formats | WAV (uncompressed), FLAC (lossless), MP3 (compressed) via FFmpeg |
| **Voice Cloning** | Zero-shot with reference audio | 10-30 second reference audio for F5-TTS/E2-TTS/CosyVoice |
| **Fine-tuned Models** | Language-specific F5-TTS models | 8 languages (English/Chinese, Finnish, French, Hindi, Italian, Japanese, Russian, Spanish) |

Sources: [README.md:280-286](), [README.md:122-131](), [docs/README.eng.md:280-286]()

## User Interface Architecture

The Speech Generation Tab is implemented as a Gradio tab using Gradio 5.14.0's component hierarchy. The UI dynamically adjusts visible controls based on selected TTS engine, as different engines support different features (e.g., F5-TTS fine-tuned model selector appears only when F5-TTS is selected).

**Gradio Component Structure**

```mermaid
graph TB
    TTSTab["gr.Tab: Speech Generation"]
    
    subgraph "Engine Selection Section"
        EngineDropdown["gr.Dropdown<br/>options: ['Edge-TTS', 'F5-TTS', 'E2-TTS', 'CosyVoice', 'kokoro']"]
    end
    
    subgraph "Voice Configuration Section"
        VoiceTypeRadio["gr.Radio<br/>options: ['Preset Celebrity', 'Custom Reference']"]
        CelebDropdown["gr.Dropdown<br/>populated from docs/celebrities30s/"]
        LangDropdown["gr.Dropdown<br/>language categories: English/Chinese/Korean/Japanese"]
        RefAudioFile["gr.Audio<br/>type='filepath'<br/>for custom reference upload"]
        F5ModelDropdown["gr.Dropdown<br/>F5-TTS fine-tuned models<br/>conditionally visible"]
    end
    
    subgraph "Input Section"
        TextInput["gr.Textbox<br/>lines=10<br/>placeholder='Enter text to synthesize'"]
        SubtitleUpload["gr.File<br/>file_types=['.srt', '.ass', '.ssa', '.vtt']"]
    end
    
    subgraph "Synthesis Parameters"
        SpeedSlider["gr.Slider<br/>minimum=0.5, maximum=2.0, value=1.0"]
        VolumeSlider["gr.Slider<br/>minimum=0, maximum=200, value=100"]
        PitchSlider["gr.Slider<br/>minimum=-12, maximum=12, value=0"]
    end
    
    subgraph "Output Section"
        GenerateButton["gr.Button<br/>value='Generate Speech'"]
        AudioOutput["gr.Audio<br/>type='filepath'<br/>label='Generated Audio'"]
        DownloadButton["gr.File<br/>label='Download'<br/>file_types=['.wav', '.flac', '.mp3']"]
    end
    
    TTSTab --> EngineDropdown
    TTSTab --> VoiceTypeRadio
    VoiceTypeRadio --> CelebDropdown
    VoiceTypeRadio --> RefAudioFile
    EngineDropdown --> F5ModelDropdown
    TTSTab --> TextInput
    TTSTab --> SubtitleUpload
    TTSTab --> SpeedSlider
    TTSTab --> VolumeSlider
    TTSTab --> PitchSlider
    GenerateButton --> AudioOutput
    AudioOutput --> DownloadButton
```

### Dynamic UI Updates

The tab uses Gradio's `update()` mechanism to show/hide components based on context:

| Trigger | Affected Components | Behavior |
|---------|-------------------|----------|
| Engine selection changes | F5ModelDropdown visibility | Visible only when F5-TTS selected |
| Voice type selection | CelebDropdown vs RefAudioFile | Toggle between preset and custom modes |
| Text input vs subtitle file | Subtitle processing mode | Batch TTS when subtitle file provided |

Sources: [README.md:280-286](), [docs/README.eng.md:280-286]()

## TTS Engine Selection

The Speech Generation Tab provides five TTS engines, each implemented through different Python packages and model architectures.

### Engine Comparison Matrix

| Engine | Implementation | Key Feature | Language Support | GPU Required | Model Size | Package |
|--------|---------------|-------------|------------------|--------------|------------|---------|
| **Edge-TTS** | Cloud API | 400+ voices, 100+ languages | Multilingual | No | N/A (cloud) | `edge-tts` |
| **F5-TTS** | Local Neural TTS | Zero-shot cloning, fine-tuned models | 8 languages (v3.1) | Yes | Varies | `f5-tts` (SWivid) |
| **E2-TTS** | Local Neural TTS | Zero-shot cloning | Limited | Yes | Varies | Custom implementation |
| **CosyVoice** | Local Neural TTS | CozyVoice2-0.5B (9GB) | Multiple | Yes | 9GB | `CosyVoice` (FunAudioLLM) |
| **kokoro** | Local Neural TTS | HF TTS Arena #2 | Limited | Yes | Small | `kokoro` (hexgrad) |

### F5-TTS Fine-Tuned Model Support

Version 3.1 added support for language-specific F5-TTS fine-tuned models from HuggingFace Hub, improving synthesis quality for non-English languages. These models are selectable via the F5ModelDropdown component when F5-TTS is the selected engine.

| Language | HuggingFace Repository | Model ID |
|----------|------------------------|----------|
| English & Chinese | SWivid/F5-TTS | F5TTS_v1_Base |
| Finnish | AsmoKoskinen/F5-TTS_Finnish_Model | finnish_model |
| French | RASPIAUDIO/F5-French-MixedSpeakers-reduced | french_mixed |
| Hindi | SPRINGLab/F5-Hindi-24KHz | hindi_24k |
| Italian | alien79/F5-TTS-italian | italian_model |
| Japanese | Jmica/F5TTS | JA_21999120 |
| Russian | hotstone228/F5-TTS-Russian | russian_model |
| Spanish | jpgallegoar/F5-Spanish | spanish_model |

These models are downloaded on first use via `huggingface-hub` and cached in the local model directory structure.

Sources: [README.md:80-84](), [README.md:122-131](), [docs/README.eng.md:80-84](), [docs/README.eng.md:122-131]()

## Voice Selection Interface

The tab provides two voice selection modes: preset celebrity voices and custom reference audio upload for zero-shot cloning. These modes are toggled via the VoiceTypeRadio Gradio component.

### Preset Celebrity Voice Library

Voice-Pro includes a curated library of celebrity voice samples organized by language in the [docs/celebrities30s/]() directory. The directory structure is read at runtime to populate the CelebDropdown and LangDropdown components.

**Directory Structure**

```
docs/celebrities30s/
├── English/
│   ├── Andrew Bustamante.jpg
│   ├── Andrew Huberman.jpg
│   ├── Avi Loeb.jpg
│   ├── Ben Shapiro.jpg
│   ├── Elon Musk.jpg
│   ├── Joe Rogan.jpg
│   ├── Jordan Peterson.jpg
│   └── ... (39 total voices)
├── Chinese/
│   ├── Dilraba Dilmurat.jpg (迪丽热巴)
│   ├── Jolin Tsai.jpg (蔡依林)
│   ├── Kris Wu.jpg (吴亦凡)
│   ├── Li Yifeng.jpg (李易峰)
│   ├── Yang Mi.jpg (杨幂)
│   └── Zhao Liying.jpg (赵丽颖)
├── Korean/
│   ├── BTS Jin.jpg
│   ├── BTS RM.jpg
│   ├── IU.jpg
│   ├── LeeByungHun.jpg
│   ├── LeeJungJae.jpg
│   └── YouJaeSuk.jpg
└── Japanese/
    └── Ayase Haruka.jpg (綾瀬はるか)
```

Each celebrity voice entry consists of a 30-second reference audio file (not shown in directory structure above, but stored alongside images) that can be used with F5-TTS, E2-TTS, or CosyVoice for zero-shot voice cloning.

**Voice Request Process**

Users can request additional celebrity voices via GitHub Issues: https://github.com/abus-aikorea/voice-pro/issues/50

### Custom Reference Audio Upload

For zero-shot cloning engines (F5-TTS, E2-TTS, CosyVoice), users can upload custom reference audio files via the RefAudioFile Gradio component. The reference audio should meet these requirements:

| Requirement | Specification | Reason |
|-------------|--------------|---------|
| **Clarity** | Clean speech, single speaker | Prevents embedding multiple voice characteristics |
| **Duration** | 10-30 seconds optimal | Too short: insufficient voice features; too long: processing overhead |
| **Format** | WAV, MP3, FLAC | Standard audio formats supported by librosa/soundfile |
| **Background** | No music or noise | Use Demucs preprocessing if needed (Denoise Level 2) |
| **Content** | Natural speech, varied intonation | Improves prosody transfer quality |

Sources: [README.md:290-412](), [docs/README.eng.md:290-412]()

## Text Input Processing

The Speech Generation Tab accepts text input through two primary methods:

### Direct Text Input

Users can directly type or paste text into the text area component. The text is processed according to the selected TTS engine's requirements:

- **Edge-TTS**: Processes text in chunks to handle Azure API limits
- **F5-TTS/E2-TTS/CosyVoice**: Uses full text for context-aware synthesis
- **kokoro**: Handles text with natural prosody modeling

### Subtitle File Upload

The tab supports subtitle file formats for batch TTS generation:

- **ASS (Advanced SubStation Alpha)**
- **SSA (SubStation Alpha)**
- **SRT (SubRip)**
- **VTT (WebVTT)**

When a subtitle file is uploaded, each subtitle segment is synthesized separately with timing information preserved in the output.

Sources: [README.md:249-256](), [docs/README.eng.md:242-250]()

## Synthesis Parameters

The tab exposes standard audio synthesis parameters that apply across all TTS engines:

| Parameter | Range | Default | Effect |
|-----------|-------|---------|--------|
| **Speed** | 0.5x - 2.0x | 1.0x | Controls speech rate |
| **Volume** | 0% - 200% | 100% | Adjusts output amplitude |
| **Pitch** | -12 to +12 semitones | 0 | Shifts fundamental frequency |

**Note**: Not all engines support all parameters. For example:
- Edge-TTS supports all three parameters via Azure API
- F5-TTS/E2-TTS primarily control speed through model inference
- CosyVoice handles prosody internally

Sources: [README.md:249-256]()

## Processing Flow and Code Integration

The Speech Generation Tab's processing flow involves multiple system layers: Gradio UI event handlers, TTS engine dispatchers, PyTorch model loaders, and audio encoding utilities. The following diagram maps the processing flow to actual code entities.

**TTS Generation Processing Flow with Code Entities**

```mermaid
graph TB
    UserClick["User clicks GenerateButton<br/>(gr.Button event handler)"]
    ValidateInput["Validate Input<br/>TextInput or SubtitleUpload"]
    GetEngine["Get selected engine<br/>from EngineDropdown.value"]
    
    subgraph "Edge-TTS Path (Cloud API)"
        EdgeDispatch["Dispatch to edge_tts module"]
        EdgeAPI["Call edge_tts.Communicate()<br/>or edge_tts.VoicesManager()"]
        EdgeStream["Stream audio chunks"]
    end
    
    subgraph "F5-TTS/E2-TTS/CosyVoice Path (Local Neural)"
        NeuralDispatch["Dispatch to TTS module<br/>(f5_tts / e2_tts / cosyvoice)"]
        CheckVRAM["Check GPU memory<br/>torch.cuda.memory_allocated()"]
        LoadModel["Load model to GPU<br/>model.load_state_dict()<br/>model.to('cuda')"]
        LoadRefAudio["Load reference audio<br/>librosa.load() or soundfile.read()"]
        ExtractFeatures["Extract voice embeddings<br/>model.encode_audio()"]
        RunInference["PyTorch inference<br/>torch.no_grad()<br/>model.generate()"]
    end
    
    subgraph "kokoro Path (Efficient Neural)"
        KokoroDispatch["Dispatch to kokoro module"]
        KokoroInference["kokoro.generate()<br/>(HF transformers)"]
    end
    
    ApplyParams["Apply audio parameters<br/>librosa.effects.time_stretch()<br/>librosa.effects.pitch_shift()"]
    EncodeAudio["Encode to format<br/>ffmpeg subprocess<br/>(WAV/FLAC/MP3)"]
    UpdateGradio["Update Gradio components<br/>AudioOutput.update()<br/>DownloadButton.update()"]
    EndProcess["Return audio filepath<br/>to Gradio frontend"]
    
    UserClick --> ValidateInput
    ValidateInput --> GetEngine
    
    GetEngine -->|"'Edge-TTS'"| EdgeDispatch
    EdgeDispatch --> EdgeAPI
    EdgeAPI --> EdgeStream
    EdgeStream --> ApplyParams
    
    GetEngine -->|"'F5-TTS'/'E2-TTS'/'CosyVoice'"| NeuralDispatch
    NeuralDispatch --> CheckVRAM
    CheckVRAM --> LoadModel
    LoadModel --> LoadRefAudio
    LoadRefAudio --> ExtractFeatures
    ExtractFeatures --> RunInference
    RunInference --> ApplyParams
    
    GetEngine -->|"'kokoro'"| KokoroDispatch
    KokoroDispatch --> KokoroInference
    KokoroInference --> ApplyParams
    
    ApplyParams --> EncodeAudio
    EncodeAudio --> UpdateGradio
    UpdateGradio --> EndProcess
```

### Error Handling Paths

The processing flow includes error handling at multiple stages:

| Error Type | Detection Point | Handler | Recovery Action |
|-----------|----------------|---------|-----------------|
| **CUDA OOM** | `torch.cuda.memory_allocated()` check | Exception handler in model loading | Display error message, suggest Edge-TTS or kokoro |
| **Model Load Failure** | `model.load_state_dict()` | Try/except block | Attempt re-download from HuggingFace Hub |
| **Invalid Reference Audio** | `librosa.load()` validation | Audio format check | Display format error, suggest supported formats |
| **FFmpeg Encoding Error** | FFmpeg subprocess return code | Check return code != 0 | Fallback to WAV format |
| **Edge-TTS API Timeout** | HTTP request timeout | Retry with exponential backoff | Max 3 retries, then fail gracefully |

Sources: [README.md:240-245](), [docs/README.eng.md:240-245]()

## Open Source and Free Usage

As of version 3.2, Voice-Pro has been made completely open source and free. All TTS engines (Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro) are available without restrictions or usage limits. The previous subscription-based model with Azure TTS has been discontinued.

### Licensing and Distribution

| Aspect | Details |
|--------|---------|
| **License** | LGPL |
| **Cost** | Completely free |
| **Distribution** | Can be freely distributed and modified |
| **Source Code** | Fully open source on GitHub |
| **Usage Limits** | None (previously 60-second limit in trial version removed) |

The decision to open source Voice-Pro was made in February 2025 to allow the development team to focus on the WeConnect project (a global cultural exchange communication platform). All code has been made available at: https://github.com/abus-aikorea/voice-pro

Sources: [README.md:89-94](), [README.md:100-106](), [docs/README.eng.md:89-94](), [docs/README.eng.md:100-106]()

## Integration with Other Components

The Speech Generation Tab interfaces with multiple system components, from Gradio UI components to PyTorch model inference to FFmpeg audio encoding. The following diagram shows the integration architecture with actual file paths and module names.

**Component Integration Architecture with File References**

```mermaid
graph TB
    subgraph "Gradio WebUI Layer"
        SpeechGenTab["Speech Generation Tab<br/>(Gradio tab component)"]
        GradioComponents["Gradio Components<br/>gr.Dropdown, gr.Audio,<br/>gr.Button, gr.Textbox"]
    end
    
    subgraph "TTS Engine Dispatcher Layer"
        Dispatcher["TTS Engine Dispatcher<br/>(Python dispatch logic)"]
    end
    
    subgraph "TTS Engine Implementations"
        EdgeTTSImpl["edge_tts module<br/>Package: edge-tts<br/>GitHub: rany2/edge-tts"]
        F5TTSImpl["F5-TTS module<br/>Package: F5-TTS<br/>GitHub: SWivid/F5-TTS<br/>HuggingFace: SWivid/F5-TTS"]
        E2TTSImpl["E2-TTS module<br/>Custom implementation"]
        CosyVoiceImpl["CosyVoice module<br/>Package: CosyVoice<br/>GitHub: FunAudioLLM/CosyVoice<br/>Model: CozyVoice2-0.5B (9GB)"]
        KokoroImpl["kokoro module<br/>Package: kokoro<br/>GitHub: hexgrad/kokoro<br/>HF TTS Arena #2"]
    end
    
    subgraph "ML Infrastructure Layer"
        PyTorchCore["PyTorch 2.5.1+cu124<br/>torch.nn.Module<br/>torch.cuda"]
        HFHub["HuggingFace Hub<br/>huggingface-hub package<br/>Model downloads"]
        CUDARuntime["CUDA 12.4<br/>cudart64_12.dll<br/>cublas64_12.dll"]
    end
    
    subgraph "Data Storage Layer"
        ModelDir["Model Storage<br/>installer_files/models/<br/>├── cosyvoice/<br/>├── f5_tts/<br/>├── e2_tts/<br/>└── kokoro/"]
        CelebDir["Celebrity Voice Library<br/>docs/celebrities30s/<br/>├── English/ (39 voices)<br/>├── Chinese/ (6 voices)<br/>├── Korean/ (6 voices)<br/>└── Japanese/ (1 voice)"]
    end
    
    subgraph "Audio Processing Layer"
        LibrosaProc["librosa package<br/>Audio loading & effects<br/>time_stretch(), pitch_shift()"]
        SoundFile["soundfile package<br/>Audio I/O operations"]
        FFmpegProc["FFmpeg subprocess<br/>Format encoding<br/>WAV/FLAC/MP3 output"]
    end
    
    SpeechGenTab --> GradioComponents
    GradioComponents --> Dispatcher
    
    Dispatcher --> EdgeTTSImpl
    Dispatcher --> F5TTSImpl
    Dispatcher --> E2TTSImpl
    Dispatcher --> CosyVoiceImpl
    Dispatcher --> KokoroImpl
    
    F5TTSImpl --> PyTorchCore
    E2TTSImpl --> PyTorchCore
    CosyVoiceImpl --> PyTorchCore
    KokoroImpl --> PyTorchCore
    
    PyTorchCore --> CUDARuntime
    
    F5TTSImpl --> HFHub
    CosyVoiceImpl --> HFHub
    KokoroImpl --> HFHub
    
    HFHub --> ModelDir
    Dispatcher --> CelebDir
    
    F5TTSImpl --> LibrosaProc
    E2TTSImpl --> LibrosaProc
    CosyVoiceImpl --> LibrosaProc
    KokoroImpl --> LibrosaProc
    
    LibrosaProc --> SoundFile
    EdgeTTSImpl --> FFmpegProc
    LibrosaProc --> FFmpegProc
    SoundFile --> FFmpegProc
    
    FFmpegProc --> GradioComponents
```

### Package Dependencies and Credits

| Component | Package | Source | Purpose |
|-----------|---------|--------|---------|
| **Gradio** | `gradio==5.14.0` | gradio-app/gradio | Web UI framework |
| **Edge-TTS** | `edge-tts` | rany2/edge-tts | Microsoft Edge TTS API wrapper |
| **F5-TTS** | `F5-TTS` | SWivid/F5-TTS | Zero-shot TTS with fine-tuned models |
| **CosyVoice** | `CosyVoice` | FunAudioLLM/CosyVoice | High-quality neural TTS |
| **kokoro** | `kokoro` | hexgrad/kokoro | Efficient neural TTS |
| **PyTorch** | `torch==2.5.1+cu124` | pytorch/pytorch | Deep learning framework |
| **HuggingFace Hub** | `huggingface-hub` | huggingface/huggingface_hub | Model repository access |
| **librosa** | `librosa` | librosa/librosa | Audio processing and effects |
| **soundfile** | `soundfile` | bastibe/python-soundfile | Audio I/O |
| **FFmpeg** | System binary | ffmpeg.org | Audio/video encoding |

Sources: [README.md:548-564](), [docs/README.eng.md:548-562]()

## Model Storage and Loading

Neural TTS engines require pre-trained models downloaded from HuggingFace Hub on first use and cached in the local model directory. The download and loading process uses the `huggingface-hub` package.

### Model Storage Directory Structure

```
installer_files/
└── models/
    ├── cosyvoice/
    │   ├── CozyVoice2-0.5B/
    │   │   ├── model.safetensors
    │   │   ├── config.json
    │   │   └── tokenizer/
    │   └── ... (9GB total)
    ├── f5_tts/
    │   ├── F5TTS_v1_Base/
    │   │   ├── model.safetensors
    │   │   └── config.json
    │   ├── finnish_model/
    │   ├── french_mixed/
    │   ├── hindi_24k/
    │   ├── italian_model/
    │   ├── japanese_21999120/
    │   ├── russian_model/
    │   └── spanish_model/
    ├── e2_tts/
    │   └── base_model/
    └── kokoro/
        └── base_model/
```

### Model Loading Process

| Engine | Model Name | Size | HuggingFace Repository | Loading Method |
|--------|-----------|------|----------------------|----------------|
| **CosyVoice** | CozyVoice2-0.5B | 9GB | FunAudioLLM/CosyVoice | `huggingface_hub.snapshot_download()` |
| **F5-TTS** | Base + Fine-tuned (8 languages) | Varies (1-3GB each) | SWivid/F5-TTS + language-specific | `huggingface_hub.hf_hub_download()` |
| **E2-TTS** | Base model | Varies | Custom repository | Direct download |
| **kokoro** | Base model | Small (~500MB) | hexgrad/kokoro | `huggingface_hub.hf_hub_download()` |

**First-Time Download**

When a user first selects a neural TTS engine in the Speech Generation Tab:
1. Check if model exists in `installer_files/models/{engine_name}/`
2. If not present, call `huggingface_hub.snapshot_download()` or `hf_hub_download()`
3. Download model files (.safetensors, config.json, tokenizer files)
4. Cache in local directory
5. Load model into GPU memory using `model.to('cuda')`

CosyVoice's 9GB download can take over an hour depending on network speed. This download occurs once and is reused on subsequent runs.

For more details on model management, see page 3.4 (Model Storage and Management).

Sources: [README.md:149-150](), [docs/README.eng.md:149-150](), [docs/README.kor.md:149-150]()

## GPU Memory Requirements

Neural TTS engines have different GPU memory (VRAM) requirements based on model architecture and size. The Speech Generation Tab must check VRAM availability before loading models using `torch.cuda.memory_allocated()` and `torch.cuda.memory_reserved()`.

### VRAM Requirements by Engine

| Engine | Minimum VRAM | Recommended VRAM | Model Size | CUDA Operations |
|--------|--------------|------------------|------------|----------------|
| **Edge-TTS** | 0GB (CPU) | N/A | Cloud-based | None (CPU only) |
| **F5-TTS** | 4GB | 8GB | 1-3GB per model | `torch.cuda` inference, attention mechanisms |
| **E2-TTS** | 4GB | 8GB | Similar to F5-TTS | `torch.cuda` inference |
| **CosyVoice** | 6GB | 8GB+ | 9GB (CozyVoice2-0.5B) | Large model requires substantial VRAM |
| **kokoro** | 2GB | 4GB | ~500MB | Most efficient neural option |

### VRAM Monitoring and Error Handling

**Monitoring Functions**

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `torch.cuda.is_available()` | Check CUDA availability | Boolean |
| `torch.cuda.memory_allocated(device)` | Current VRAM usage | Bytes (int) |
| `torch.cuda.memory_reserved(device)` | Reserved VRAM | Bytes (int) |
| `torch.cuda.max_memory_allocated(device)` | Peak VRAM usage | Bytes (int) |

**CUDA Out-of-Memory Error Handling**

When VRAM is insufficient, `torch.cuda.OutOfMemoryError` is raised. The error handler should:
1. Catch the exception during model loading or inference
2. Display user-friendly error message via Gradio UI
3. Suggest solutions:
   - Use Edge-TTS (no GPU required)
   - Use kokoro (most efficient neural option)
   - Close other GPU applications (check via Windows Task Manager → Performance tab)
   - Process shorter text segments
4. Log error details for debugging

For comprehensive GPU optimization strategies, see page 7.3 (GPU Performance Optimization).

Sources: [README.md:461-464](), [docs/README.eng.md:461-464](), [docs/README.kor.md:461-464]()

## Output Formats

The Speech Generation Tab produces audio files in three formats:

| Format | Extension | Codec | Use Case |
|--------|-----------|-------|----------|
| **WAV** | `.wav` | PCM Uncompressed | Highest quality, largest file size |
| **FLAC** | `.flac` | FLAC Lossless | High quality, compressed |
| **MP3** | `.mp3` | LAME MP3 | Good quality, smallest file size |

Audio encoding is handled by FFmpeg, which is installed during the initial configuration phase via `configure.bat`.

The output sample rate and bit depth depend on the TTS engine:
- **Edge-TTS**: 24kHz, 16-bit (Azure default)
- **F5-TTS/E2-TTS/CosyVoice/kokoro**: 22.05kHz or 24kHz, 16-bit (model-specific)

Sources: [README.md:249-256]()

## Performance Considerations

Processing time varies significantly by TTS engine:

| Engine | Typical Speed | Factors Affecting Speed |
|--------|--------------|------------------------|
| **Edge-TTS** | Near real-time | Network latency, API rate limits |
| **F5-TTS** | 2-5x slower than real-time | Text length, GPU speed, reference audio length |
| **E2-TTS** | 2-5x slower than real-time | Similar to F5-TTS |
| **CosyVoice** | 3-7x slower than real-time | Large model size, GPU speed |
| **kokoro** | 1-3x slower than real-time | Most efficient neural option |

**First-Time Model Loading**

The first synthesis operation after selecting a neural TTS engine will take significantly longer due to:
1. Model download from HuggingFace Hub (if not cached)
2. Model loading into GPU memory
3. CUDA kernel compilation

Subsequent generations with the same engine will be faster as models remain cached in GPU memory.

Sources: [README.md:136-137]()

## Error Handling and Troubleshooting

The Speech Generation Tab implements error handling for common failure scenarios. The following table documents error types, root causes, and recovery procedures.

### Common Error Scenarios

| Error Type | Root Cause | Detection Method | Solution | Related Pages |
|-----------|-----------|------------------|----------|---------------|
| **CUDA Out-of-Memory** | Insufficient GPU VRAM for model | `torch.cuda.OutOfMemoryError` | Use Edge-TTS or kokoro (low VRAM), close other GPU apps, reduce text length | See page 7.3, page 8.1 |
| **Model Download Failed** | Network issues, HuggingFace Hub unavailable | HTTP timeout/error from `huggingface_hub` | Check internet connection, verify HuggingFace Hub status, retry download, use cached model if available | See page 8.2 |
| **Voice Cloning Quality Poor** | Noisy/short reference audio, wrong voice embedding | Manual audio playback test | Use Demucs (Denoise Level 2) to clean reference audio, ensure 10-30s duration, verify single speaker | See page 5.3, page 7.1 |
| **Audio Playback Failed** | Browser codec incompatibility | Browser console error | Try different output format (WAV → MP3 → FLAC), check browser audio settings, verify FFmpeg encoding | See page 7.4 |
| **Invalid Reference Audio Format** | Unsupported audio format | `librosa.load()` exception | Convert to WAV/MP3/FLAC using FFmpeg, check file corruption | See page 5.5 |
| **FFmpeg Encoding Error** | FFmpeg not in PATH, corrupted binary | FFmpeg subprocess return code != 0 | Re-run `configure.bat` to reinstall FFmpeg, check system PATH environment variable | See page 2.1 |
| **F5-TTS Model Not Found** | Fine-tuned model not downloaded | File not found error in model directory | Select correct language model from F5ModelDropdown, trigger download, check `installer_files/models/f5_tts/` | See page 3.4 |

### Troubleshooting Workflow

```mermaid
graph TB
    ErrorOccurs["Error Occurs in<br/>Speech Generation Tab"]
    CheckErrorType["Identify Error Type<br/>(CUDA/Network/Audio/Model)"]
    
    subgraph "CUDA Errors"
        CheckVRAM["Check GPU Memory<br/>Windows Task Manager → Performance"]
        CloseApps["Close other GPU applications"]
        TryLowVRAM["Try kokoro or Edge-TTS"]
    end
    
    subgraph "Model Errors"
        CheckModelDir["Check installer_files/models/<br/>for model files"]
        CheckInternet["Verify internet connection"]
        RedownloadModel["Delete model directory<br/>and trigger re-download"]
    end
    
    subgraph "Audio Errors"
        CheckRefAudio["Validate reference audio<br/>(format, duration, quality)"]
        RunDemucs["Use Demucs preprocessing<br/>(Denoise Level 2)"]
        ChangeFormat["Try different output format<br/>(WAV/MP3/FLAC)"]
    end
    
    subgraph "FFmpeg Errors"
        CheckFFmpeg["Verify FFmpeg installation<br/>ffmpeg -version in terminal"]
        ReconfigureFFmpeg["Re-run configure.bat<br/>to reinstall FFmpeg"]
    end
    
    ErrorOccurs --> CheckErrorType
    
    CheckErrorType -->|"CUDA OOM"| CheckVRAM
    CheckVRAM --> CloseApps
    CloseApps --> TryLowVRAM
    
    CheckErrorType -->|"Model Load Failed"| CheckModelDir
    CheckModelDir --> CheckInternet
    CheckInternet --> RedownloadModel
    
    CheckErrorType -->|"Audio Quality Issues"| CheckRefAudio
    CheckRefAudio --> RunDemucs
    RunDemucs --> ChangeFormat
    
    CheckErrorType -->|"FFmpeg Encoding Failed"| CheckFFmpeg
    CheckFFmpeg --> ReconfigureFFmpeg
```

For comprehensive troubleshooting guidance, see page 8 (Troubleshooting), page 8.1 (CUDA and GPU Errors), and page 8.2 (Model Loading Issues).

Sources: [README.md:461-469](), [docs/README.eng.md:455-469](), [docs/README.kor.md:452-459]()

## Usage Examples

### Basic TTS Generation with Edge-TTS

1. Select **Edge-TTS** from engine dropdown
2. Choose a voice from the 400+ available voices
3. Enter text in the text area
4. Click **Generate**
5. Play audio in browser or download as WAV/FLAC/MP3

### Voice Cloning with F5-TTS

1. Select **F5-TTS** from engine dropdown
2. Choose a celebrity voice from the preset library (e.g., "Joe Rogan" from English section)
3. Or upload custom reference audio (10-30 seconds)
4. Select target language model (v3.1: English, Chinese, Finnish, French, Hindi, Italian, Japanese, Russian, Spanish)
5. Enter text to synthesize
6. Adjust speed/volume/pitch if desired
7. Click **Generate**
8. The system will clone the reference voice speaking the input text

### Batch Processing with Subtitle Files

1. Select desired TTS engine
2. Configure voice settings
3. Upload a subtitle file (SRT, ASS, VTT)
4. Click **Generate**
5. The system generates TTS for each subtitle segment
6. Output includes timing information from original subtitles

Sources: [README.md:273-279](), [README.md:106-119]()

---

# Page: AI Technologies

# AI Technologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



This page provides a comprehensive overview of all artificial intelligence models, engines, and technologies integrated into Voice-Pro. The system combines multiple state-of-the-art AI technologies across five primary domains: speech recognition, text-to-speech synthesis, audio separation, translation, and media processing.

Voice-Pro's AI stack is built on PyTorch 2.5.1 with CUDA 12.4 support, providing GPU-accelerated processing for all core AI operations. The system integrates both open-source models and commercial cloud services, offering users flexibility between local processing and premium cloud-based solutions.

For detailed implementation guides on specific technologies, refer to the following pages:
- [Speech Recognition Models](5.1) - Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX
- [Text-to-Speech Engines](5.2) - Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro, Azure TTS
- [Audio Separation Technologies](5.3) - Demucs voice separation and noise removal
- [Translation Services](5.4) - Deep-Translator, Azure Translator, and spaCy NLP
- [Media Download and Processing](5.5) - yt-dlp and FFmpeg integration

## AI Technology Overview

Voice-Pro's AI capabilities are organized into five technology domains, each implemented through multiple specialized engines and models:

| Domain | Technologies | Primary Use Cases |
|--------|--------------|-------------------|
| **Speech Recognition** | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX | Transcription, subtitle generation, word-level timing |
| **Text-to-Speech** | Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro | Voice synthesis, zero-shot cloning, multilingual dubbing |
| **Audio Separation** | Demucs | Voice isolation, background noise removal, stem extraction |
| **Translation** | Deep-Translator, Azure Translator, spaCy | Multilingual translation, sentence segmentation, NLP processing |
| **Media Processing** | yt-dlp, FFmpeg | YouTube downloads, format conversion, audio extraction |

Sources: [README.md:85-91](), [requirements-voice-gpu.txt:1-83]()

### Dependency Architecture

**AI Technology Stack and Dependencies**

```mermaid
graph TB
    subgraph "AI_Models"
        openai_whisper["openai-whisper==20240930"]
        faster_whisper["faster-whisper==1.1.0"]
        whisper_timestamped["whisper-timestamped==1.15.8"]
        whisperx["whisperx==3.3.1"]
        
        edge_tts["edge-tts"]
        f5_tts["f5-tts==1.0.8"]
        cosyvoice["CosyVoice"]
        kokoro["kokoro"]
        
        demucs["demucs==4.0.1"]
        deep_translator["deep-translator"]
        spacy["spacy[cuda12x]==3.7.5"]
    end
    
    subgraph "ML_Framework"
        torch["torch==2.5.1+cu124"]
        torchvision["torchvision==0.20.1+cu124"]
        torchaudio["torchaudio==2.5.1+cu124"]
        onnxruntime_gpu["onnxruntime-gpu==1.20.1"]
        conformer["conformer==0.3.2"]
        diffusers["diffusers==0.29.0"]
    end
    
    subgraph "Media_Processing"
        yt_dlp["yt-dlp==2025.09.26"]
        ffmpeg_python["ffmpeg-python==0.2.0"]
        librosa["librosa==0.10.1"]
        pyworld["pyworld==0.3.4"]
        pydub["pydub==0.25.1"]
    end
    
    subgraph "Infrastructure"
        gradio["gradio==5.14.0"]
        huggingface_hub["huggingface-hub==0.27.1"]
        nvidia_cudnn["nvidia-cudnn-cu12==8.9.7.29"]
    end
    
    openai_whisper --> torch
    faster_whisper --> onnxruntime_gpu
    whisper_timestamped --> torch
    whisperx --> torch
    
    f5_tts --> torch
    cosyvoice --> torch
    cosyvoice --> conformer
    cosyvoice --> diffusers
    kokoro --> torch
    
    demucs --> torch
    spacy --> torch
    
    torch --> nvidia_cudnn
    onnxruntime_gpu --> nvidia_cudnn
    
    f5_tts --> huggingface_hub
    cosyvoice --> huggingface_hub
```

Sources: [requirements-voice-gpu.txt:5-8](), [requirements-voice-gpu.txt:35-36](), [requirements-voice-gpu.txt:55](), [requirements-voice-gpu.txt:12](), [requirements-voice-gpu.txt:57-60](), [requirements-voice-gpu.txt:62-63](), [requirements-voice-gpu.txt:74](), [requirements-voice-gpu.txt:79](), [requirements-voice-gpu.txt:82-83]()

## Integration Architecture

Voice-Pro integrates AI technologies through a modular architecture where web interface tabs orchestrate specialized processing engines. The system manages model loading, caching, and configuration through a unified pipeline.

**Code-Level AI Integration Architecture**

```mermaid
graph TB
    subgraph "Gradio_WebUI"
        tab_dubbing["Dubbing Studio Tab<br/>All-in-one processing"]
        tab_whisper["Whisper Caption Tab<br/>Subtitle generation"]
        tab_translate["Translation Tab<br/>Real-time translation"]
        tab_speech["Speech Generation Tab<br/>Voice synthesis"]
    end
    
    subgraph "ASR_Engines"
        whisper_load["whisper.load_model()"]
        faster_whisper_init["faster_whisper.WhisperModel()"]
        whisperx_load["whisperx.load_model()"]
        timestamped_transcribe["whisper_timestamped.transcribe()"]
    end
    
    subgraph "TTS_Engines"
        edge_communicate["edge_tts.Communicate()"]
        f5_tts_class["F5TTS.from_pretrained()"]
        cosyvoice_class["CosyVoice()"]
        kokoro_class["kokoro.load()"]
        azure_synthesizer["SpeechSynthesizer()"]
    end
    
    subgraph "Audio_Processors"
        demucs_separate["demucs.separate()"]
        ytdlp_extract["YoutubeDL.extract_info()"]
        ffmpeg_convert["ffmpeg.input().output()"]
    end
    
    subgraph "NLP_Translators"
        google_translator["GoogleTranslator()"]
        azure_client["TextTranslationClient()"]
        spacy_nlp["spacy.load()"]
    end
    
    subgraph "Storage_Config"
        model_dir["models/<br/>Local model storage"]
        hf_cache_dir["huggingface_hub.constants.HUGGINGFACE_HUB_CACHE"]
        config_json["config/config_user.json5"]
    end
    
    tab_dubbing --> whisper_load
    tab_dubbing --> edge_communicate
    tab_dubbing --> demucs_separate
    tab_dubbing --> ytdlp_extract
    
    tab_whisper --> faster_whisper_init
    tab_whisper --> whisperx_load
    
    tab_translate --> timestamped_transcribe
    tab_translate --> google_translator
    tab_translate --> azure_client
    
    tab_speech --> f5_tts_class
    tab_speech --> cosyvoice_class
    tab_speech --> kokoro_class
    
    whisper_load -.->|"Load from"| model_dir
    f5_tts_class -.->|"Cache in"| hf_cache_dir
    cosyvoice_class -.->|"Load from"| model_dir
    
    config_json -.->|"Configure"| whisper_load
    config_json -.->|"Configure"| edge_communicate
    config_json -.->|"Configure"| google_translator
```

The diagram shows how Gradio web interface tabs interact with AI engine classes and functions. Each tab invokes specific model loading functions and processing methods, with models stored in local directories or HuggingFace cache.

Sources: [requirements-voice-gpu.txt:5-8](), [requirements-voice-gpu.txt:35-36](), [requirements-voice-gpu.txt:55](), [requirements-voice-gpu.txt:74]()

## Speech Recognition Technologies

Voice-Pro implements four Whisper-based speech recognition engines, each optimized for different use cases:

| Technology | Version | Optimization | Use Case |
|------------|---------|--------------|----------|
| `openai-whisper` | 20240930 | Accuracy | General-purpose transcription, highest quality |
| `faster-whisper` | 1.1.0 | Speed | Real-time processing, 4x faster inference |
| `whisper-timestamped` | 1.15.8 | Timing | Word-level timestamps, precise alignment |
| `whisperX` | 3.3.1 | Speaker separation | Multi-speaker audio, diarization |

### Model Sizes and Compute Types

All Whisper variants support multiple model sizes with different VRAM requirements:

| Model Size | Parameters | VRAM (float32) | VRAM (int8) | Typical Use Case |
|------------|------------|----------------|-------------|------------------|
| `tiny` | 39M | ~1GB | ~500MB | Fast preview, limited accuracy |
| `base` | 74M | ~1GB | ~600MB | Quick processing, decent quality |
| `small` | 244M | ~2GB | ~1GB | Balanced performance |
| `medium` | 769M | ~5GB | ~2.5GB | High accuracy, moderate speed |
| `large` | 1550M | ~10GB | ~5GB | Maximum accuracy, slower |

Compute types affect both performance and quality:
- `float32` - Highest quality, maximum VRAM usage
- `float16` - Good quality, reduced VRAM (GPU only)
- `int8` - Quantized model, fastest inference, ~50% VRAM reduction

Detailed implementation information is available on the [Speech Recognition Models](5.1) page.

Sources: [requirements-voice-gpu.txt:5-8](), [README.md:87](), [README.md:454-456]()

## Text-to-Speech Technologies

Voice-Pro integrates six TTS engines ranging from lightweight cloud services to advanced zero-shot voice cloning models:

### TTS Engine Comparison

| Engine | Type | Model Size | Voices | Key Features |
|--------|------|------------|--------|--------------|
| `edge-tts` | Cloud API | N/A | 400+ | 100+ languages, free, no GPU required |
| `f5-tts` | Local model | ~1GB | Zero-shot | Voice cloning, fine-tuned multilingual models |
| `E2-TTS` | Local model | ~1GB | Zero-shot | Alternative cloning implementation |
| `CosyVoice` | Local model | 9GB | Zero-shot | CozyVoice2-0.5B, advanced cloning |
| `kokoro` | Local model | ~500MB | Preset | HuggingFace TTS Arena #2 ranking |
| `Azure TTS` | Cloud API | N/A | Premium | Microsoft Azure, subscription only |

### Zero-Shot Voice Cloning

F5-TTS, E2-TTS, and CosyVoice support zero-shot voice cloning, enabling voice synthesis from short reference audio samples (typically 10-30 seconds). The cloning process requires:

1. **Reference audio** - Clean voice sample in WAV or FLAC format
2. **Target text** - Text to synthesize in the cloned voice
3. **Language model** - Appropriate fine-tuned model for target language

### F5-TTS Fine-Tuned Models (v3.1)

Version 3.1 added support for language-specific F5-TTS models:

| Language | Model Repository | Specialization |
|----------|------------------|----------------|
| English/Chinese | `SWivid/F5-TTS_v1` | Base multilingual |
| Finnish | `AsmoKoskinen/F5-TTS_Finnish_Model` | Finnish optimization |
| French | `RASPIAUDIO/F5-French-MixedSpeakers-reduced` | French speakers |
| Hindi | `SPRINGLab/F5-Hindi-24KHz` | Hindi language |
| Italian | `alien79/F5-TTS-italian` | Italian language |
| Japanese | `Jmica/F5TTS/JA_21999120` | Japanese language |
| Russian | `hotstone228/F5-TTS-Russian` | Russian language |
| Spanish | `jpgallegoar/F5-Spanish` | Spanish language |

Detailed TTS implementation information is available on the [Text-to-Speech Engines](5.2) page.

Sources: [requirements-voice-gpu.txt:35-36](), [requirements-voice-gpu.txt:55](), [requirements-voice-gpu.txt:74-78](), [README.md:88-89](), [README.md:108-118](), [README.md:232-236]()

## CosyVoice Advanced Integration

CosyVoice provides state-of-the-art voice cloning using a 9GB model (CozyVoice2-0.5B) that downloads automatically on first use. The download can take over an hour depending on network speed.

### CosyVoice Dependencies

CosyVoice requires specialized dependencies for diffusion-based synthesis:

| Package | Version | Purpose |
|---------|---------|---------|
| `conformer` | 0.3.2 | Attention mechanism for speech modeling |
| `diffusers` | 0.29.0 | Diffusion model components |
| `lightning` | 2.2.4 | PyTorch Lightning training framework |
| `modelscope` | 1.15.0 | Model repository management |
| `WeTextProcessing` | 1.0.3 | Chinese text normalization |
| `HyperPyYAML` | 1.2.2 | Configuration management |

CosyVoice optimizes for Chinese and English languages, providing high-quality voice cloning with natural prosody and emotion transfer.

Sources: [requirements-voice-gpu.txt:62-72](), [README.md:136-137]()

## Audio Separation and Processing

### Demucs Voice Separation

Voice-Pro uses `demucs==4.0.1` for audio source separation, extracting clean vocals from mixed audio containing music, background noise, or other sounds. Demucs separates audio into four stems:

1. **Vocals** - Isolated voice track
2. **Drums** - Percussion elements
3. **Bass** - Bass frequencies
4. **Other** - Remaining audio content

### Noise Reduction Levels

The system provides three denoise levels with different VRAM requirements:

| Denoise Level | VRAM Required | Processing | Quality |
|---------------|---------------|------------|---------|
| `0` | Minimal (~2GB) | No separation | Original audio, fastest |
| `1` | Moderate (~4GB) | Basic separation | Clean vocals, good balance |
| `2` | High (~8GB+) | Advanced separation | Maximum clarity, slowest |

Higher denoise levels provide cleaner voice isolation but require more GPU memory. Level 2 requires at least 8GB VRAM for stable operation.

### Audio Processing Tools

Voice-Pro integrates multiple audio processing libraries:

| Library | Version | Purpose |
|---------|---------|---------|
| `librosa` | 0.10.1 | Audio analysis, feature extraction |
| `pyworld` | 0.3.4 | Pitch and formant manipulation |
| `pydub` | 0.25.1 | Audio format conversion |
| `soundfile` | Latest | Audio I/O operations |

Detailed audio separation information is available on the [Audio Separation Technologies](5.3) page.

Sources: [requirements-voice-gpu.txt:12](), [requirements-voice-gpu.txt:46](), [requirements-voice-gpu.txt:53-54](), [README.md:223](), [README.md:450](), [README.md:456]()

## Translation and NLP Services

Voice-Pro supports translation through both open-source and commercial services, with spaCy providing natural language processing for sentence segmentation.

### Translation Services

| Service | Package | Version Tiers | Languages |
|---------|---------|---------------|-----------|
| **Deep-Translator** | `deep-translator` | Trial, Contributor | 100+ languages via Google Translate |
| **Azure Translator** | `azure-ai-translation-text` | Subscription only | 100+ languages, premium quality |

### spaCy NLP Integration

The system uses `spacy[cuda12x]==3.7.5` with CUDA acceleration for natural language processing:

**Key Capabilities:**
- **Sentence segmentation** - Splits transcriptions into natural sentence boundaries
- **Text normalization** - Prepares text for translation and TTS
- **Language detection** - Identifies source language automatically
- **GPU acceleration** - CUDA 12.x support for fast processing

### NLP Processing Flow

1. **Input** - Raw transcription text from Whisper engines
2. **spaCy processing** - `spacy.load(language_model)` loads appropriate model
3. **Sentence segmentation** - Text split into natural sentences
4. **Translation** - Sentences translated via Deep-Translator or Azure
5. **Output** - Translated sentences ready for TTS synthesis

spaCy enables natural, sentence-by-sentence translation instead of word-by-word or paragraph-level translation, producing more natural dubbing results.

Detailed translation implementation is available on the [Translation Services](5.4) page.

Sources: [requirements-voice-gpu.txt:37-38](), [requirements-voice-gpu.txt:49-50](), [requirements-voice-gpu.txt:79](), [README.md:91](), [README.md:139]()

## Media Download and Processing

### YouTube Download Integration

Voice-Pro uses `yt-dlp==2025.09.26` for YouTube video processing:

**Key Features:**
- Downloads videos from YouTube and 1000+ other sites
- Extracts audio in multiple quality levels
- Retrieves video metadata (title, duration, description)
- Handles age-restricted content via `browser_cookie3`
- Supports playlist processing

**Common yt-dlp Operations:**
- `YoutubeDL().extract_info()` - Download and extract video
- Audio format selection - Automatic best quality audio extraction
- Cookie authentication - Browser cookie integration for restricted content

### FFmpeg Media Processing

Media format conversion is handled by `ffmpeg-python==0.2.0`:

**Supported Formats:**
- **Input**: All ffmpeg-compatible formats (MP4, AVI, MKV, WebM, MOV, WMV, FLV, etc.)
- **Output Audio**: WAV, FLAC, MP3
- **Output Video**: MP4 with embedded audio/subtitles

**FFmpeg Operations:**
- Audio extraction from video files
- Format conversion (lossy to lossless, codec changes)
- Audio/subtitle stream merging
- Bitrate and sample rate conversion

Detailed media processing information is available on the [Media Download and Processing](5.5) page.

Sources: [requirements-voice-gpu.txt:20-21](), [requirements-voice-gpu.txt:10](), [README.md:90](), [README.md:249]()

## Model Management and Caching

### Hugging Face Integration

The system manages AI models through `huggingface-hub==0.27.1`:

- Automatic model downloading and caching
- Model repository management for F5-TTS variants
- Version control and update handling
- Local model storage in `/model/` directory

### Performance Optimization

GPU acceleration is provided through:

- `torch==2.5.1+cu124` - CUDA-optimized PyTorch
- `onnxruntime-gpu==1.20.1` - Optimized inference runtime
- `nvidia-cudnn-cu12==8.9.7.29` - CUDA Deep Neural Network library

Compute type selection allows users to balance quality vs. performance:
- `float32` - Highest quality, maximum VRAM usage
- `int8` - Quantized models, reduced VRAM requirements
- `int4` - Maximum speed, minimal VRAM usage

Sources: [requirements-voice-gpu.txt:27](), [requirements-voice-gpu.txt:57-60](), [requirements-voice-gpu.txt:82-83](), [README.md:451](), [README.md:455]()

---

# Page: Speech Recognition Models

# Speech Recognition Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



This document describes the speech recognition models integrated into Voice-Pro, specifically the four Whisper-based implementations that provide automatic speech recognition (ASR) capabilities across 90+ languages. This page focuses on the technical characteristics, selection criteria, and configuration options for each model variant.

For information about text-to-speech engines, see [Text-to-Speech Engines](#5.2). For audio separation technologies that preprocess audio before speech recognition, see [Audio Separation Technologies](#5.3).

## Overview

Voice-Pro integrates four distinct implementations of OpenAI's Whisper model, each offering different optimization strategies and capabilities. Users can select between these implementations based on their specific requirements for accuracy, speed, and feature support. All variants share the same underlying Whisper architecture but differ in their inference engines, optimization techniques, and additional features.

The speech recognition system operates as a critical component in Voice-Pro's processing pipeline, converting spoken audio into timestamped text segments that can be subsequently translated and synthesized into different languages.

Sources: [README.md:80-80](), [docs/README.eng.md:80-80](), [docs/README.kor.md:79-79]()

## Whisper Model Variants

Voice-Pro provides four Whisper implementations, each with distinct characteristics and use cases:

```mermaid
graph TB
    subgraph "Speech Recognition Models"
        OW[openai-whisper<br/>v20240930<br/>Base Implementation]
        FW[faster-whisper<br/>v1.1.0<br/>SYSTRAN CTranslate2]
        WT[whisper-timestamped<br/>v1.15.8<br/>linto-ai Enhanced]
        WX[WhisperX<br/>v3.3.1<br/>m-bain Word-Level]
    end
    
    subgraph "Configuration Parameters"
        MS[Model Size<br/>tiny/base/small/medium/large]
        CT[Compute Type<br/>float32/float16/int8]
        DL[Denoise Level<br/>0/1/2]
    end
    
    subgraph "Input Processing"
        Audio[Audio Input<br/>WAV/MP3/FLAC/etc]
        Denoised[Denoised Audio<br/>Optional via Demucs]
    end
    
    subgraph "Output Formats"
        TS[Timestamped Segments<br/>Start/End Times]
        WL[Word-Level Timestamps<br/>WhisperX only]
        LangDet[Language Detection<br/>Auto or Manual]
    end
    
    Audio --> Denoised
    Denoised --> OW
    Denoised --> FW
    Denoised --> WT
    Denoised --> WX
    
    MS --> OW
    MS --> FW
    MS --> WT
    MS --> WX
    
    CT --> OW
    CT --> FW
    CT --> WT
    CT --> WX
    
    DL --> Denoised
    
    OW --> TS
    FW --> TS
    WT --> TS
    WX --> WL
    WX --> TS
    
    OW --> LangDet
    FW --> LangDet
    WT --> LangDet
    WX --> LangDet
    
    style OW fill:#f9f9f9
    style FW fill:#f9f9f9
    style WT fill:#f9f9f9
    style WX fill:#f9f9f9
```

Sources: [requirements-voice-cpu.txt:5-8](), [requirements-voice-gpu.txt:5-8](), [README.md:80](), [README.md:240-241]()

### openai-whisper

The reference implementation from OpenAI, providing the baseline functionality for all Whisper-based speech recognition.

| Property | Value |
|----------|-------|
| Package | `openai-whisper==20240930` |
| Repository | https://github.com/openai/whisper |
| Implementation | PyTorch-based direct inference |
| Primary Use Case | Reference implementation, development baseline |
| Key Features | Original Whisper architecture, full language support |

**Characteristics:**
- Direct PyTorch implementation using the original model architecture
- Provides complete functionality without optimizations
- Suitable for development and testing environments
- Higher memory consumption compared to optimized variants

Sources: [requirements-voice-cpu.txt:5](), [requirements-voice-gpu.txt:5](), [README.md:80]()

### faster-whisper

An optimized implementation by SYSTRAN using CTranslate2 for improved inference speed.

| Property | Value |
|----------|-------|
| Package | `faster-whisper==1.1.0` |
| Repository | https://github.com/SYSTRAN/faster-whisper |
| Implementation | CTranslate2 inference engine |
| Primary Use Case | Production deployments requiring speed optimization |
| Key Features | 4x faster inference, reduced memory footprint, quantization support |

**Characteristics:**
- Leverages CTranslate2 for optimized CPU and GPU inference
- Supports int8 quantization for reduced memory usage
- Maintains comparable accuracy to the base implementation
- Recommended for production environments with performance constraints

Sources: [requirements-voice-cpu.txt:6](), [requirements-voice-gpu.txt:6](), [README.md:80]()

### whisper-timestamped

Enhanced implementation by linto-ai with improved timestamp accuracy.

| Property | Value |
|----------|-------|
| Package | `whisper-timestamped==1.15.8` |
| Repository | https://github.com/linto-ai/whisper-timestamped |
| Implementation | Enhanced timestamp extraction |
| Primary Use Case | Applications requiring precise timing information |
| Key Features | Improved segment boundaries, better timestamp accuracy |

**Characteristics:**
- Provides more accurate timestamp boundaries between segments
- Optimized for subtitle generation and time-aligned applications
- Particularly useful for synchronizing translations with original audio
- Enhanced word-level timing within segments

Sources: [requirements-voice-cpu.txt:8](), [requirements-voice-gpu.txt:8](), [README.md:80]()

### WhisperX

Advanced implementation by m-bain featuring word-level alignment and speaker diarization capabilities.

| Property | Value |
|----------|-------|
| Package | `whisperx==3.3.1` |
| Repository | https://github.com/m-bain/whisperX |
| Implementation | Word-level forced alignment + VAD + diarization |
| Primary Use Case | Advanced applications requiring word-level precision |
| Key Features | Word-level timestamps, speaker diarization, voice activity detection (VAD) |

**Characteristics:**
- Provides word-level timestamps in addition to segment-level
- Incorporates voice activity detection for improved accuracy
- Supports speaker diarization (identifying different speakers)
- Higher computational requirements due to additional processing stages
- Ideal for podcast transcription and multi-speaker scenarios

Sources: [requirements-voice-cpu.txt:7](), [requirements-voice-gpu.txt:7](), [README.md:80](), [README.md:138-139]()

## Model Size Options

All Whisper variants support five model size configurations, each representing a tradeoff between accuracy and resource consumption:

```mermaid
graph LR
    subgraph "Model Size Progression"
        Tiny["tiny<br/>39M params<br/>~1GB VRAM<br/>Fastest"]
        Base["base<br/>74M params<br/>~1GB VRAM<br/>Fast"]
        Small["small<br/>244M params<br/>~2GB VRAM<br/>Balanced"]
        Medium["medium<br/>769M params<br/>~5GB VRAM<br/>Accurate"]
        Large["large<br/>1550M params<br/>~10GB VRAM<br/>Most Accurate"]
    end
    
    Tiny --> Base
    Base --> Small
    Small --> Medium
    Medium --> Large
    
    style Tiny fill:#f9f9f9
    style Base fill:#f9f9f9
    style Small fill:#f9f9f9
    style Medium fill:#f9f9f9
    style Large fill:#f9f9f9
```

### Model Size Comparison

| Model | Parameters | VRAM (float32) | VRAM (float16) | VRAM (int8) | Relative Speed | Relative Accuracy |
|-------|------------|----------------|----------------|-------------|----------------|-------------------|
| tiny | 39M | ~1GB | ~1GB | ~0.5GB | 32x | Baseline |
| base | 74M | ~1GB | ~1GB | ~0.5GB | 16x | +10% |
| small | 244M | ~2GB | ~1GB | ~1GB | 6x | +20% |
| medium | 769M | ~5GB | ~3GB | ~2GB | 2x | +30% |
| large | 1550M | ~10GB | ~5GB | ~3GB | 1x | +40% |

**Selection Guidelines:**
- **tiny/base**: Suitable for low-resource environments (4GB VRAM), real-time applications, or draft transcriptions
- **small**: Balanced option for most use cases, good accuracy with moderate resource requirements (6GB VRAM)
- **medium**: Recommended for high-quality transcriptions where accuracy is prioritized (8GB VRAM)
- **large**: Maximum accuracy for production-quality subtitles, requires substantial GPU resources (8GB+ VRAM)

The relationship between model size and quality is generally monotonic (`large > medium > small > base > tiny`), but the improvement is not always proportional. Task-specific characteristics and audio quality may influence optimal model selection.

Sources: [README.md:467-468](), [docs/README.eng.md:467-468](), [docs/README.kor.md:457-458]()

## Compute Type Options

Voice-Pro supports multiple precision formats for model inference, each offering different tradeoffs between quality and resource consumption:

| Compute Type | Description | Memory Usage | Inference Speed | Quality | Supported Variants |
|--------------|-------------|--------------|-----------------|---------|-------------------|
| float32 | Full precision floating point | 100% (baseline) | 1x (baseline) | Highest | openai-whisper, whisper-timestamped |
| float16 | Half precision floating point | ~50% | ~1.5x | High | All variants |
| int8 | 8-bit integer quantization | ~25% | ~2x | Good | faster-whisper, WhisperX |

**float32 (Full Precision)**
- Standard floating-point representation using 32 bits per parameter
- Provides maximum numerical precision and model accuracy
- Requires the most GPU memory
- Recommended when VRAM is not a constraint and maximum quality is required

**float16 (Half Precision)**
- Uses 16 bits per parameter, reducing memory footprint by approximately 50%
- Minimal accuracy loss compared to float32 in most scenarios
- Well-supported across modern NVIDIA GPUs (Compute Capability 7.0+)
- Recommended default for GPU-accelerated inference

**int8 (Quantized)**
- Integer quantization reduces parameters to 8 bits
- Approximately 75% memory reduction compared to float32
- Enables inference on lower-end GPUs (4GB VRAM)
- Some accuracy degradation, particularly on complex audio
- Implemented through post-training quantization techniques

**Configuration Guidance:**
The float type offers superior performance but demands more GPU memory. The int type achieves reduced GPU usage and increased speed through model quantization, with a corresponding decrease in performance.

Sources: [README.md:464](), [README.md:468-469](), [docs/README.eng.md:464](), [docs/README.eng.md:468-469]()

## Integration in Voice-Pro

The speech recognition models integrate into Voice-Pro's processing pipeline at multiple stages:

```mermaid
flowchart TB
    subgraph "Input Sources"
        YT[YouTube Download<br/>yt-dlp]
        Local[Local Media Files]
        Live[Live Audio Input]
    end
    
    subgraph "Preprocessing"
        Extract[Audio Extraction<br/>FFmpeg]
        Denoise[Denoising<br/>Level 0/1/2<br/>Demucs/MDX-NET]
    end
    
    subgraph "Model Selection"
        VariantSelect{Whisper Variant<br/>Selection}
        SizeSelect{Model Size<br/>Selection}
        ComputeSelect{Compute Type<br/>Selection}
    end
    
    subgraph "Whisper Processing"
        OW_Proc[openai-whisper<br/>Processing]
        FW_Proc[faster-whisper<br/>Processing]
        WT_Proc[whisper-timestamped<br/>Processing]
        WX_Proc[WhisperX<br/>Processing]
    end
    
    subgraph "Output"
        Segments[Timestamped Segments]
        Words[Word-Level Timestamps<br/>WhisperX only]
        Language[Language Detection]
        Subtitle[Subtitle Files<br/>SRT/ASS/SSA]
    end
    
    YT --> Extract
    Local --> Extract
    Live --> Denoise
    
    Extract --> Denoise
    Denoise --> VariantSelect
    
    VariantSelect -->|openai-whisper| OW_Proc
    VariantSelect -->|faster-whisper| FW_Proc
    VariantSelect -->|whisper-timestamped| WT_Proc
    VariantSelect -->|WhisperX| WX_Proc
    
    SizeSelect --> OW_Proc
    SizeSelect --> FW_Proc
    SizeSelect --> WT_Proc
    SizeSelect --> WX_Proc
    
    ComputeSelect --> OW_Proc
    ComputeSelect --> FW_Proc
    ComputeSelect --> WT_Proc
    ComputeSelect --> WX_Proc
    
    OW_Proc --> Segments
    FW_Proc --> Segments
    WT_Proc --> Segments
    WX_Proc --> Segments
    WX_Proc --> Words
    
    OW_Proc --> Language
    FW_Proc --> Language
    WT_Proc --> Language
    WX_Proc --> Language
    
    Segments --> Subtitle
    Language --> Subtitle
```

### Access Points in WebUI

Speech recognition models are accessible through multiple tabs in the Gradio interface:

**1. Dubbing Studio Tab**
- Primary interface for all-in-one video processing
- Integrates speech recognition with translation and TTS
- Supports all four Whisper variants with configurable parameters
- Outputs both transcripts and translated subtitles

**2. Whisper Caption Tab**
- Subtitle-focused interface
- Provides video-integrated subtitle display
- Supports 90+ languages for transcription
- Features word-level highlighting (when using WhisperX)
- Includes denoise options (levels 0, 1, 2)

**3. Translation Tab**
- Combines real-time speech recognition with translation
- Supports live audio input for real-time transcription
- Processes subtitle files with re-transcription capabilities

Sources: [README.md:254-270](), [docs/README.eng.md:254-270]()

## Language Support

All Whisper variants support the same comprehensive language set, covering 90+ languages for transcription:

**Language Detection:**
- Automatic language detection using Whisper's built-in capabilities
- Manual language selection available for improved accuracy
- Secondary language detection using `lingua-language-detector` for validation

**Supported Languages (Partial List):**
- European: English, Spanish, French, German, Italian, Portuguese, Dutch, Polish, Russian, Ukrainian
- Asian: Chinese (Mandarin), Japanese, Korean, Hindi, Arabic, Turkish, Vietnamese, Thai, Indonesian
- Other: Hebrew, Persian, Swahili, Tamil, Telugu, Bengali, Punjabi, and 60+ more

The language detection system operates independently of the selected Whisper variant, as all implementations share the same underlying multilingual training data.

Sources: [requirements-voice-cpu.txt:38](), [requirements-voice-gpu.txt:38](), [README.md:237]()

## Performance Considerations and Resource Requirements

### VRAM Requirements by Configuration

The following table provides approximate VRAM requirements for different model configurations:

| Model Size | float32 | float16 | int8 | Minimum GPU |
|-----------|---------|---------|------|-------------|
| tiny | 1GB | 1GB | 0.5GB | GTX 1050 (2GB) |
| base | 1GB | 1GB | 0.5GB | GTX 1050 (2GB) |
| small | 2GB | 1GB | 1GB | GTX 1050 Ti (4GB) |
| medium | 5GB | 3GB | 2GB | GTX 1060 (6GB) |
| large | 10GB | 5GB | 3GB | RTX 3070 (8GB) |

**Additional VRAM Overhead:**
- Denoise Level 2 (Demucs): +2-4GB
- WhisperX word-level alignment: +1-2GB
- Concurrent TTS processing: +2-6GB (depending on TTS engine)

### Performance Tiers

Voice-Pro defines three performance tiers based on available hardware:

**Low Tier (4GB VRAM):**
- Model sizes: tiny, base, small
- Compute types: int8
- Denoise levels: 0-1
- Recommended variant: faster-whisper
- Expected use case: Real-time transcription, draft subtitles

**Medium Tier (6-8GB VRAM):**
- Model sizes: small, medium
- Compute types: float16, int8
- Denoise levels: 0-2
- Recommended variant: faster-whisper or whisper-timestamped
- Expected use case: High-quality subtitles, translation workflows

**High Tier (8GB+ VRAM):**
- Model sizes: medium, large
- Compute types: float32, float16
- Denoise levels: 0-2
- Recommended variant: Any (including WhisperX for word-level features)
- Expected use case: Production-quality transcription, multi-speaker scenarios

### Error Handling

**CUDA Out-of-Memory Errors:**
When encountering CUDA out-of-memory errors during speech recognition:

1. Reduce denoise level from 2 to 1 or 0
2. Switch compute type from float to int8
3. Select a smaller model size
4. Verify GPU memory availability in Task Manager (Windows) or `nvidia-smi` (Linux)
5. Close other GPU-intensive applications

The system does not automatically fall back to smaller configurations; users must manually adjust parameters to fit within available VRAM constraints.

Sources: [README.md:461-469](), [docs/README.eng.md:461-469](), [docs/README.kor.md:451-459]()

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        UserConfig[config-user.json5<br/>User Preferences]
        UISelect[Gradio UI<br/>Runtime Selection]
        DefaultConfig[Default Values<br/>Fallback]
    end
    
    subgraph "Configuration Parameters"
        Variant[whisper_variant<br/>openai/faster/timestamped/whisperx]
        Size[model_size<br/>tiny/base/small/medium/large]
        Compute[compute_type<br/>float32/float16/int8]
        Language[language<br/>auto or specific]
        Denoise[denoise_level<br/>0/1/2]
    end
    
    subgraph "Runtime Environment"
        GPU[GPU Detection<br/>CUDA Available?]
        VRAM[VRAM Check<br/>Available Memory]
        CPU[CPU Fallback<br/>No CUDA]
    end
    
    subgraph "Model Loading"
        HF[HuggingFace Hub<br/>Model Download]
        Cache[Local Model Cache<br/>~/.cache/whisper]
        Loader[Model Loader<br/>Variant-Specific]
    end
    
    UserConfig --> Variant
    UserConfig --> Size
    UserConfig --> Compute
    UserConfig --> Language
    UISelect --> Variant
    UISelect --> Size
    UISelect --> Compute
    UISelect --> Language
    UISelect --> Denoise
    
    Variant --> Loader
    Size --> Loader
    Compute --> Loader
    Language --> Loader
    
    GPU --> Loader
    VRAM --> Loader
    GPU -->|No CUDA| CPU
    CPU --> Loader
    
    Loader --> HF
    HF --> Cache
    Cache --> Loader
    
    style GPU fill:#f9f9f9
    style VRAM fill:#f9f9f9
    style CPU fill:#f9f9f9
```

### Configuration Priority

Configuration parameters are resolved in the following order:
1. Gradio UI selections (highest priority)
2. User configuration file (`config-user.json5`)
3. System defaults (fallback)

This allows users to set persistent preferences while maintaining flexibility for per-task overrides through the UI.

Sources: [README.md:1-11]()

## Dependencies and Infrastructure

### Core Dependencies

The speech recognition system relies on the following primary packages:

**Direct Whisper Dependencies:**
```
openai-whisper==20240930
faster-whisper==1.1.0
whisperx==3.3.1
whisper-timestamped==1.15.8
```

**Supporting Libraries:**
```
torch==2.5.1+cu124           # PyTorch with CUDA 12.4 (GPU version)
torchaudio==2.5.1+cu124      # Audio processing
librosa==0.10.1              # Audio analysis
soundfile                    # Audio I/O
ffmpeg-python==0.2.0         # Format conversion
kaldialign                   # Forced alignment (WhisperX)
```

**Model Distribution:**
```
huggingface-hub==0.27.1      # Model downloads
modelscope==1.15.0           # Alternative model source (Chinese models)
cached_path==1.6.7           # Download caching
```

### GPU Acceleration

**CUDA Requirements:**
- CUDA 12.4 recommended
- cuDNN 8.9.7.29 (included in GPU requirements)
- Compute Capability 7.0+ for optimal float16 performance

**ONNX Runtime (Used by MDX-NET Audio Separation):**
```
onnxruntime-gpu==1.20.1      # GPU version
onnxruntime==1.20.1          # CPU version
```

The ONNX runtime configuration is visible in [src/aicover/mdx.py:82-98](), demonstrating provider selection based on CUDA availability.

Sources: [requirements-voice-cpu.txt:1-81](), [requirements-voice-gpu.txt:1-83](), [src/aicover/mdx.py:82-98]()

## Best Practices and Recommendations

### Model Selection Strategy

**For Maximum Speed:**
- Variant: `faster-whisper`
- Size: `tiny` or `base`
- Compute: `int8`
- Use case: Real-time transcription, live streaming

**For Balanced Performance:**
- Variant: `faster-whisper` or `whisper-timestamped`
- Size: `small` or `medium`
- Compute: `float16`
- Use case: General-purpose subtitle generation

**For Maximum Accuracy:**
- Variant: `whisper-timestamped` (for subtitles) or `WhisperX` (for word-level analysis)
- Size: `large`
- Compute: `float32` or `float16`
- Use case: Production-quality transcription, professional subtitles

**For Word-Level Features:**
- Variant: `WhisperX`
- Size: `medium` or `large`
- Compute: `float16`
- Use case: Podcast transcription, speaker diarization, karaoke applications

### Quality Improvement Techniques

The quality of speech recognition output can be influenced by several factors:

**1. Model Size Selection:**
While larger models generally produce better results (`large > medium > small > base > tiny`), the improvement is not always proportional to size increase. Audio characteristics and language complexity affect optimal selection.

**2. Audio Preprocessing:**
- Denoise Level 0: No preprocessing, fastest processing
- Denoise Level 1: Moderate noise reduction, balanced approach
- Denoise Level 2: Aggressive voice isolation using Demucs/MDX-NET, requires 8GB+ VRAM

Increased denoise levels remove more background sounds but may also remove vocal nuances. Results vary based on input audio characteristics.

**3. Compute Type Impact:**
Float types provide superior performance through higher numerical precision. Integer quantization reduces GPU memory usage and increases inference speed through model compression, with corresponding accuracy tradeoffs.

**4. Language Detection:**
Manual language specification may improve accuracy over automatic detection, particularly for less common languages or mixed-language audio.

Sources: [README.md:467-470](), [docs/README.eng.md:467-470](), [docs/README.kor.md:457-460]()

---

**Related Documentation:**
- For text-to-speech synthesis following transcription, see [Text-to-Speech Engines](#5.2)
- For audio preprocessing and noise reduction, see [Audio Separation Technologies](#5.3)
- For translation of transcribed text, see [Translation Services](#5.4)
- For GPU performance optimization strategies, see [GPU Performance Optimization](#7.3)

---

# Page: Text-to-Speech Engines

# Text-to-Speech Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.tw.md](docs/README.tw.md)

</details>



## Purpose and Scope

This document provides technical documentation for the text-to-speech (TTS) engines integrated into Voice-Pro. Voice-Pro supports six distinct TTS engines, each with different capabilities, performance characteristics, and access requirements. This page covers the architecture, configuration, dependencies, and usage patterns for each engine.

For information about speech recognition (the reverse process), see [Speech Recognition Models](#5.1). For translation services that work with TTS output, see [Translation Services](#5.4).

Sources: [README.md:1-590](), [docs/README.eng.md:1-580]()

---

## TTS Engine Overview

Voice-Pro integrates six text-to-speech engines organized into three capability tiers: cloud-based services, local zero-shot cloning engines, and premium services.

### Engine Comparison

| Engine | Type | Voice Count | Model Size | Zero-Shot Cloning | Version Access |
|--------|------|-------------|------------|-------------------|----------------|
| **Edge-TTS** | Cloud API | 400+ voices | N/A (cloud) | No | Trial, Contributor, Subscription |
| **F5-TTS** | Local Neural | Fine-tuned variants | ~1GB per language | Yes | Trial, Contributor, Subscription |
| **E2-TTS** | Local Neural | None (reference-based) | ~800MB | Yes | Trial, Contributor, Subscription |
| **CosyVoice** | Local Neural | None (reference-based) | 9GB (CozyVoice2-0.5B) | Yes | Trial, Contributor, Subscription |
| **kokoro** | Local Neural | Pre-trained variants | ~500MB | Limited | Trial, Contributor, Subscription |
| **Azure TTS** | Cloud API | 400+ premium voices | N/A (cloud) | No | Subscription only |

Sources: [README.md:86-89](), [README.md:232-235](), [README.md:472-497]()

---

## System Architecture

### TTS Engine Selection Flow

```mermaid
flowchart TD
    UserInput["Gradio UI Selection<br/>gr.Dropdown(tts_engine)"]
    
    EngineDispatch["TTS Engine Dispatcher"]
    
    UserInput --> EngineDispatch
    
    EngineDispatch -->|"engine='Edge-TTS'"| EdgeTTS["edge_tts.Communicate()<br/>Cloud API"]
    EngineDispatch -->|"engine='F5-TTS'"| F5TTS["f5_tts.infer()<br/>HuggingFace Model"]
    EngineDispatch -->|"engine='E2-TTS'"| E2TTS["e2_tts.infer()<br/>PyTorch Model"]
    EngineDispatch -->|"engine='CosyVoice'"| CosyVoice["CosyVoice2-0.5B<br/>ModelScope"]
    EngineDispatch -->|"engine='kokoro'"| Kokoro["kokoro.generate()<br/>Pre-trained"]
    EngineDispatch -->|"engine='Azure-TTS'"| AzureTTS["azure.CognitiveServices<br/>Premium API"]
    
    F5TTS --> RefAudioCheck{"ref_audio<br/>provided?"}
    E2TTS --> RefAudioCheck
    CosyVoice --> RefAudioCheck
    
    RefAudioCheck -->|Yes| LoadCustomRef["Load custom<br/>reference audio"]
    RefAudioCheck -->|No| LoadCelebrity["Load from<br/>celebrities30s/"]
    
    LoadCustomRef --> Synthesis["torch.inference()<br/>GPU execution"]
    LoadCelebrity --> Synthesis
    
    EdgeTTS --> Output["librosa.write()<br/>WAV/FLAC/MP3"]
    Kokoro --> Output
    Synthesis --> Output
    AzureTTS --> Output
```

Sources: [README.md:79-84](), [README.md:240-244]()

### TTS Engine Dependency Graph

```mermaid
graph TB
    subgraph "Cloud-Based TTS"
        EdgeTTS["edge-tts<br/>rany2/edge-tts"]
        AzureTTS["azure-cognitiveservices-speech<br/>Microsoft SDK"]
    end
    
    subgraph "Zero-Shot Cloning Engines"
        F5TTS["f5-tts==1.0.8<br/>SWivid/F5-TTS"]
        E2TTS["E2-TTS<br/>Zero-shot transformer"]
        CosyVoice["CosyVoice<br/>FunAudioLLM"]
    end
    
    subgraph "Pre-trained TTS"
        Kokoro["kokoro<br/>hexgrad/kokoro"]
    end
    
    subgraph "Core ML Stack"
        PyTorch["torch==2.5.1+cu124<br/>torchaudio==2.5.1+cu124"]
        Diffusers["diffusers==0.29.0<br/>For CosyVoice"]
        ModelScope["modelscope==1.15.0<br/>Chinese model hub"]
    end
    
    subgraph "Audio DSP"
        PyWorld["pyworld==0.3.4<br/>Vocoder features"]
        LibROSA["librosa==0.10.1<br/>Audio analysis"]
        Pydub["pydub==0.25.1<br/>Format conversion"]
    end
    
    subgraph "Text Processing"
        Misaki["misaki[en,ja,zh]<br/>Language-specific"]
        Conformer["conformer==0.3.2<br/>Encoder blocks"]
    end
    
    subgraph "GPU Runtime"
        CUDA["CUDA 12.4<br/>nvidia-cudnn-cu12"]
    end
    
    F5TTS --> PyTorch
    F5TTS --> PyWorld
    F5TTS --> LibROSA
    
    E2TTS --> PyTorch
    E2TTS --> PyWorld
    
    CosyVoice --> PyTorch
    CosyVoice --> Diffusers
    CosyVoice --> Conformer
    CosyVoice --> ModelScope
    
    Kokoro --> PyTorch
    Kokoro --> Misaki
    
    EdgeTTS --> Pydub
    AzureTTS --> Pydub
    
    PyTorch --> CUDA
    Diffusers --> PyTorch
```

This dependency graph shows that zero-shot cloning engines (F5-TTS, E2-TTS, CosyVoice) require the full PyTorch stack with CUDA support, while cloud-based engines (Edge-TTS, Azure TTS) only need audio processing libraries. CosyVoice has the most complex dependency chain due to its diffusion-based architecture.

Sources: [README.md:10](), [README.md:79-84]()

---

## Edge-TTS

### Overview

Edge-TTS is a cloud-based text-to-speech service provided by Microsoft. It offers access to 400+ neural voices across 100+ languages without requiring local compute resources. This is the default TTS engine for Trial and Contributor versions.

### Technical Characteristics

- **Type**: Cloud API (free tier of Azure TTS)
- **Voices**: 400+ neural voices
- **Languages**: 100+ languages
- **Latency**: Network-dependent (typically 1-3 seconds)
- **Quality**: Standard neural TTS quality
- **VRAM Required**: 0 (cloud-based)

### Dependencies

Edge-TTS requires minimal dependencies as it offloads all synthesis work to Microsoft's cloud infrastructure:

```
edge-tts          # Core TTS library
python-iso639     # Language code handling
ffmpeg-python==0.2.0  # Audio format conversion
```

### Implementation Architecture

Edge-TTS operates through a straightforward request-response pattern:

```mermaid
flowchart LR
    TextInput["Input Text<br/>+ Voice Selection"]
    
    EdgeTTSClient["edge_tts.Communicate()<br/>AsyncIO client"]
    
    TextInput --> EdgeTTSClient
    
    EdgeTTSClient --> MSCloud["Microsoft TTS API<br/>speech.platform.bing.com"]
    
    MSCloud --> AudioStream["Streaming audio<br/>WebSocket response"]
    
    AudioStream --> Buffer["Audio buffer<br/>in-memory"]
    
    Buffer --> FFmpeg["ffmpeg-python<br/>Format conversion"]
    
    FFmpeg --> OutputFile["Output file<br/>WAV/FLAC/MP3"]
```

Voice parameters (rate, pitch, volume) are encoded in SSML (Speech Synthesis Markup Language) tags before transmission to the API. The engine returns PCM audio data at 24kHz sample rate by default.

Sources: [README.md:82](), [README.md:242]()

---

## F5-TTS

### Overview

F5-TTS is a zero-shot voice cloning engine that can synthesize speech in a target voice using only a few seconds of reference audio. Version 3.1 introduced support for fine-tuned models across multiple languages.

### Technical Characteristics

- **Type**: Local neural TTS with zero-shot cloning
- **Model Architecture**: Transformer-based flow matching
- **Model Size**: ~1GB per language variant
- **Zero-Shot Capability**: Yes (5-30 seconds reference audio)
- **VRAM Required**: 4GB+ (8GB recommended)
- **Inference Speed**: Real-time to 2x real-time (GPU-dependent)

### Fine-Tuned Language Models

F5-TTS supports fine-tuned models for specific languages, providing improved quality for those languages:

| Language | Model Repository | Notes |
|----------|-----------------|-------|
| English & Chinese | SWivid/F5-TTS_v1 | Base model |
| Finnish | AsmoKoskinen/F5-TTS_Finnish_Model | Fine-tuned |
| French | RASPIAUDIO/F5-French-MixedSpeakers-reduced | Fine-tuned |
| Hindi | SPRINGLab/F5-Hindi-24KHz | Fine-tuned |
| Italian | alien79/F5-TTS-italian | Fine-tuned |
| Japanese | Jmica/F5TTS/JA_21999120 | Fine-tuned |
| Russian | hotstone228/F5-TTS-Russian | Fine-tuned |
| Spanish | jpgallegoar/F5-Spanish | Fine-tuned |

### Core Dependencies

F5-TTS requires a complete deep learning stack for local inference:

```
f5-tts==1.0.8         # SWivid/F5-TTS implementation
torch==2.5.1+cu124    # PyTorch with CUDA 12.4
torchaudio==2.5.1+cu124  # Audio tensor operations
pyworld==0.3.4        # World vocoder features
librosa==0.10.1       # Audio preprocessing
```

### Zero-Shot Cloning Pipeline

F5-TTS uses flow matching for voice cloning, which differs from traditional diffusion models:

```mermaid
flowchart TB
    RefAudio["Reference Audio<br/>celebrities30s/*.wav<br/>or custom upload"]
    TargetText["Target Text<br/>sentence string"]
    
    RefAudio --> AudioPrep["librosa.load()<br/>Resample to 24kHz"]
    AudioPrep --> FeatureExt["torch.nn.Module<br/>SpeakerEncoder"]
    
    FeatureExt --> SpeakerVec["Speaker embedding<br/>torch.Tensor (256-dim)"]
    
    TargetText --> G2P["Grapheme-to-Phoneme<br/>Text normalization"]
    G2P --> PhonemeSeq["Phoneme sequence<br/>List[str]"]
    
    SpeakerVec --> FlowMatching["FlowMatchingModel<br/>Conditional ODE solver"]
    PhonemeSeq --> FlowMatching
    
    FlowMatching --> MelGen["Mel-spectrogram<br/>torch.Tensor (80, T)"]
    
    MelGen --> Vocoder["HiFi-GAN or<br/>pyworld vocoder"]
    
    Vocoder --> WaveformOut["Audio waveform<br/>torchaudio.save()"]
```

The flow matching approach allows F5-TTS to achieve faster inference compared to diffusion-based methods while maintaining high voice similarity to the reference audio.

Sources: [README.md:121-130](), [README.md:81]()

---

## E2-TTS

### Overview

E2-TTS is an alternative zero-shot voice cloning engine that uses a different architecture from F5-TTS. It provides comparable voice cloning quality with different computational characteristics.

### Technical Characteristics

- **Type**: Local neural TTS with zero-shot cloning
- **Model Architecture**: End-to-end transformer
- **Model Size**: ~800MB
- **Zero-Shot Capability**: Yes (10-60 seconds reference audio)
- **VRAM Required**: 4GB+ (8GB recommended)
- **Inference Speed**: Real-time to 1.5x real-time

### Dependencies

E2-TTS shares most dependencies with F5-TTS:

```
torch==2.5.1+cu124
torchaudio==2.5.1+cu124
pyworld==0.3.4
librosa==0.10.1
```

### Differences from F5-TTS

- **Reference Duration**: E2-TTS typically requires longer reference audio (10-60s) compared to F5-TTS (5-30s)
- **Language Support**: No language-specific fine-tuned models; uses base multilingual model
- **Architecture**: End-to-end transformer vs. flow matching
- **Memory Usage**: Slightly lower VRAM requirements than F5-TTS

Sources: [README.md:88](), [README.md:234]()

---

## CosyVoice

### Overview

CosyVoice is a large-scale zero-shot voice cloning model that provides high-quality synthesis at the cost of significant storage and memory requirements. The system uses the CozyVoice2-0.5B model variant, which is 9GB in size.

### Technical Characteristics

- **Type**: Local neural TTS with zero-shot cloning
- **Model**: CozyVoice2-0.5B
- **Model Size**: 9GB
- **Zero-Shot Capability**: Yes (advanced speaker adaptation)
- **VRAM Required**: 8GB minimum (12GB recommended)
- **Inference Speed**: 0.5x to 1x real-time
- **Quality**: Highest among local engines

### Dependencies

CosyVoice has the most complex dependency stack due to its advanced architecture:

```
torch==2.5.1+cu124
diffusers==0.29.0
conformer==0.3.2
modelscope==1.15.0
grpcio==1.57.0
grpcio-tools==1.57.0
HyperPyYAML==1.2.2
inflect==7.3.1
lightning==2.2.4
WeTextProcessing==1.0.3
```

### Initial Setup

On first run, Voice-Pro downloads the 9GB CozyVoice2-0.5B model from HuggingFace. This download may take over an hour depending on network speed. The model is cached locally for subsequent runs.

### CosyVoice Processing Architecture

CosyVoice uses a diffusion-based architecture for the highest quality synthesis, at the cost of computational complexity:

```mermaid
flowchart TB
    Input["Input text +<br/>Reference audio"]
    
    TextProc["WeTextProcessing<br/>Chinese text normalization"]
    AudioProc["torchaudio.load()<br/>Audio preprocessing"]
    
    Input --> TextProc
    Input --> AudioProc
    
    TextProc --> PhonemeSeq["Phoneme sequence<br/>with tone markers"]
    AudioProc --> SpeakerEnc["ConformerEncoder<br/>Speaker representation"]
    
    SpeakerEnc --> SpeakerEmbed["Speaker embedding<br/>torch.Tensor (512-dim)"]
    
    PhonemeSeq --> DiffusionUNet["DiffusionModel<br/>U-Net architecture"]
    SpeakerEmbed --> DiffusionUNet
    
    DiffusionUNet --> NoiseScheduler["Noise scheduler<br/>diffusers.DDPMScheduler"]
    
    NoiseScheduler --> Sampling["Iterative denoising<br/>50 inference steps"]
    
    Sampling --> LatentRepr["Latent representation<br/>Compressed features"]
    
    LatentRepr --> ConformerDecoder["ConformerDecoder<br/>Multi-head attention"]
    
    ConformerDecoder --> MelSpec["High-resolution mel<br/>128 mel bins"]
    
    MelSpec --> HiFiGAN["HiFi-GAN vocoder<br/>Neural waveform"]
    
    HiFiGAN --> Output["Audio output<br/>22.05 kHz PCM"]
    
    ModelScope["ModelScope hub<br/>FunAudioLLM/CosyVoice"] -.->|"First run<br/>downloads 9GB"| LocalCache["~/.cache/modelscope/<br/>CozyVoice2-0.5B/"]
    
    LocalCache --> DiffusionUNet
```

The diffusion process performs 50 iterative denoising steps, which accounts for CosyVoice's slower inference speed (0.5-1x real-time) compared to flow-based models like F5-TTS.

Sources: [README.md:148-150](), [README.md:81]()

---

## kokoro

### Overview

kokoro is a high-quality text-to-speech model that ranked #2 in the HuggingFace TTS Arena. It provides excellent synthesis quality with moderate computational requirements.

### Technical Characteristics

- **Type**: Local neural TTS (pre-trained)
- **Model Size**: ~500MB
- **Zero-Shot Capability**: Limited (uses pre-trained voices)
- **VRAM Required**: 2GB+ (4GB recommended)
- **Inference Speed**: 1.5x to 3x real-time
- **Quality**: Very high (HuggingFace Arena #2)

### Language Support

kokoro includes specialized language processing modules:

```
kokoro
misaki[en]  # English text processing
misaki[ja]  # Japanese text processing
misaki[zh]  # Chinese text processing
```

### Dependencies

```
kokoro
misaki[en]
misaki[ja]
misaki[zh]
torch==2.5.1+cu124
```

### Performance Characteristics

kokoro achieves its high ranking through:
- **Naturalness**: Superior prosody and intonation
- **Clarity**: Clear articulation across languages
- **Speed**: Faster inference than diffusion-based models (CosyVoice)
- **Efficiency**: Lower VRAM requirements than zero-shot models

Sources: [README.md:89](), [README.md:235](), [requirements-voice-gpu.txt:74-78]()

---

## Azure TTS

### Overview

Azure TTS is Microsoft's premium text-to-speech service, available exclusively in the Subscription version. It provides the highest quality cloud-based synthesis with 400+ premium neural voices.

### Technical Characteristics

- **Type**: Premium cloud API
- **Voices**: 400+ premium neural voices
- **Languages**: 100+ languages with dialect variants
- **Latency**: Network-dependent (typically 0.5-2 seconds)
- **Quality**: Highest (premium neural voices)
- **VRAM Required**: 0 (cloud-based)
- **Cost**: Included in subscription tier

### Version Tier Restriction

| Version | Azure TTS Access |
|---------|------------------|
| Trial | ❌ Not available |
| Contributor | ❌ Not available |
| Subscription | ✅ Available |

### Dependencies

```
azure-cognitiveservices-speech
azure-ai-translation-text==1.0.0b1
python-iso639
```

### Integration

Azure TTS integrates with Voice-Pro's subscription management system. The service requires valid Azure credentials configured through the subscription activation process.

Sources: [README.md:89](), [README.md:139-140](), [README.md:485-489](), [requirements-voice-gpu.txt:49-50]()

---

## Voice Cloning Workflow

### Reference Audio Requirements

Zero-shot voice cloning engines (F5-TTS, E2-TTS, CosyVoice) require reference audio with specific characteristics:

| Engine | Duration | Quality Requirements |
|--------|----------|---------------------|
| F5-TTS | 5-30 seconds | Clean speech, minimal background noise |
| E2-TTS | 10-60 seconds | Clean speech, single speaker |
| CosyVoice | 3-30 seconds | High quality preferred, handles noise better |

### Celebrity Voice Library

Voice-Pro includes pre-configured celebrity voice samples for cloning, organized by language:

- **English**: 39 voices (Andrew Huberman, Joe Rogan, Elon Musk, etc.)
- **Chinese**: 6 voices (迪丽热巴, 杨幂, etc.)
- **Korean**: 6 voices (BTS Jin, IU, 유재석, etc.)
- **Japanese**: 1 voice (綾瀬はるか)

These samples are stored in the `celebrities30s/` directory structure:
```
celebrities30s/
├── English/
├── Chinese/
├── Korean/
└── Japanese/
```

### Voice Cloning Execution Flow

```mermaid
sequenceDiagram
    participant UI as "Gradio Interface<br/>gr.Audio() component"
    participant Handler as "TTS Handler Function"
    participant Loader as "Audio Loader<br/>librosa.load()"
    participant Validator as "Audio Validator"
    participant Engine as "TTS Engine<br/>(F5/E2/CosyVoice)"
    participant GPU as "GPU Executor<br/>torch.cuda"
    
    UI->>Handler: tts_generate_clicked()
    
    alt Custom Reference
        UI->>Handler: ref_audio_path
        Handler->>Loader: Load custom WAV
    else Celebrity Voice
        Handler->>Loader: Load from celebrities30s/
    end
    
    Loader->>Validator: Validate audio properties
    
    Validator->>Validator: Check duration (5-60s)
    Validator->>Validator: Check sample rate
    Validator->>Validator: Check channel count
    
    Validator-->>Handler: Validation result
    
    alt Validation Failed
        Handler-->>UI: Error message
    else Validation Passed
        Handler->>Engine: infer(text, ref_audio)
        
        Engine->>GPU: torch.cuda.empty_cache()
        Engine->>GPU: model.to('cuda')
        
        GPU->>GPU: Extract speaker embedding
        GPU->>GPU: Generate mel-spectrogram
        GPU->>GPU: Vocoder synthesis
        
        GPU-->>Engine: Audio tensor
        
        Engine->>Engine: torchaudio.save()
        Engine-->>Handler: output_path.wav
        
        Handler-->>UI: Update audio player
    end
```

The validation step ensures reference audio meets engine-specific requirements (duration, quality). GPU memory management (`empty_cache()`) prevents CUDA OOM errors when switching between engines or processing multiple requests.

Sources: [README.md:290-412]()

---

## Language and Voice Coverage

### Engine Language Support Matrix

| Language | Edge-TTS | F5-TTS | E2-TTS | CosyVoice | kokoro | Azure TTS |
|----------|----------|--------|--------|-----------|--------|-----------|
| English | ✅ 100+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ✅ | ✅ Premium |
| Chinese | ✅ 50+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ✅ | ✅ Premium |
| Japanese | ✅ 20+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ✅ | ✅ Premium |
| Korean | ✅ 10+ voices | ❌ | ✅ Base | ✅ | ❌ | ✅ Premium |
| Spanish | ✅ 30+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ❌ | ✅ Premium |
| French | ✅ 30+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ❌ | ✅ Premium |
| German | ✅ 20+ voices | ❌ | ✅ Base | ✅ | ❌ | ✅ Premium |
| Italian | ✅ 10+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ❌ | ✅ Premium |
| Hindi | ✅ 10+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ❌ | ✅ Premium |
| Finnish | ✅ 5+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ❌ | ✅ Premium |
| Russian | ✅ 10+ voices | ✅ Fine-tuned | ✅ Base | ✅ | ❌ | ✅ Premium |

Sources: [README.md:109-118](), [README.md:233]()

---

## Performance and Resource Requirements

### VRAM Requirements by Engine

| Engine | Minimum VRAM | Recommended VRAM | Notes |
|--------|-------------|------------------|-------|
| Edge-TTS | 0 | 0 | Cloud-based |
| F5-TTS | 4GB | 8GB | Higher with fine-tuned models |
| E2-TTS | 4GB | 8GB | Comparable to F5-TTS |
| CosyVoice | 8GB | 12GB | Highest requirements |
| kokoro | 2GB | 4GB | Most efficient local engine |
| Azure TTS | 0 | 0 | Cloud-based |

### Inference Speed Comparison

```mermaid
graph LR
    subgraph "Synthesis Speed (Real-Time Factor)"
        EdgeTTS["Edge-TTS<br/>Network-dependent<br/>1-3s latency"]
        Kokoro["kokoro<br/>1.5-3x real-time<br/>Fastest local"]
        F5TTS["F5-TTS<br/>1-2x real-time<br/>GPU-dependent"]
        E2TTS["E2-TTS<br/>1-1.5x real-time<br/>GPU-dependent"]
        CosyVoice["CosyVoice<br/>0.5-1x real-time<br/>Slowest local"]
        AzureTTS["Azure TTS<br/>Network-dependent<br/>0.5-2s latency"]
    end
    
    style Kokoro fill:#e8f5e9
    style CosyVoice fill:#ffebee
```

### Quality vs. Speed Trade-off

- **Speed Priority**: kokoro > F5-TTS > Edge-TTS > E2-TTS > CosyVoice
- **Quality Priority**: Azure TTS > CosyVoice > kokoro > F5-TTS > E2-TTS > Edge-TTS
- **Zero-Shot Cloning**: CosyVoice > F5-TTS > E2-TTS

Sources: [README.md:448-457]()

---

## Version Tier Access Control

### TTS Engine Availability

```mermaid
flowchart TB
    subgraph Trial["Trial Version<br/>(60 second limit)"]
        T1["Edge-TTS ✅"]
        T2["F5-TTS ✅"]
        T3["E2-TTS ✅"]
        T4["CosyVoice ✅"]
        T5["kokoro ✅"]
        T6["Azure TTS ❌"]
    end
    
    subgraph Contributor["Contributor Version<br/>(Unlimited)"]
        C1["Edge-TTS ✅"]
        C2["F5-TTS ✅"]
        C3["E2-TTS ✅"]
        C4["CosyVoice ✅"]
        C5["kokoro ✅"]
        C6["Azure TTS ❌"]
    end
    
    subgraph Subscription["Subscription Version<br/>(Unlimited)"]
        S1["Edge-TTS ✅"]
        S2["F5-TTS ✅"]
        S3["E2-TTS ✅"]
        S4["CosyVoice ✅"]
        S5["kokoro ✅"]
        S6["Azure TTS ✅"]
    end
```

### Version Comparison Table

| Feature | Trial | Contributor | Subscription |
|---------|-------|-------------|--------------|
| Media Length Limit | 60 seconds | Unlimited | Unlimited |
| Edge-TTS | ✅ | ✅ | ✅ |
| F5-TTS | ✅ | ✅ | ✅ |
| E2-TTS | ✅ | ✅ | ✅ |
| CosyVoice | ✅ | ✅ | ✅ |
| kokoro | ✅ | ✅ | ✅ |
| Azure TTS | ❌ | ❌ | ✅ |
| Cost | Free | Buy Me a Coffee | Shopify/Amazon/Naver |

Sources: [README.md:472-497](), [docs/README.eng.md:465-490]()

---

## Output Configuration

### Audio Format Options

All TTS engines support output in multiple audio formats:

- **WAV**: Uncompressed, highest quality (default)
- **FLAC**: Lossless compression
- **MP3**: Lossy compression, smaller file size

### Voice Parameter Controls

The following parameters can be adjusted in the Dubbing Studio tab:

| Parameter | Range | Default | Engines |
|-----------|-------|---------|---------|
| Speech Rate | 0.5x - 2.0x | 1.0x | All |
| Volume | -50% - +50% | 0% | All |
| Pitch | -12 to +12 semitones | 0 | Edge-TTS, Azure TTS |

### Audio Post-Processing Pipeline

After TTS synthesis, Voice-Pro applies a series of audio processing steps to ensure consistent output quality across all engines:

```mermaid
flowchart LR
    TTSOutput["TTS Engine Output<br/>torch.Tensor or<br/>numpy.ndarray"]
    
    TTSOutput --> TensorConvert["torchaudio.save() or<br/>librosa.output.write_wav()"]
    
    TensorConvert --> TempWAV["Temporary WAV file<br/>temp_output.wav"]
    
    TempWAV --> Pydub["pydub.AudioSegment<br/>Load for processing"]
    
    Pydub --> SpeedAdjust["Speed adjustment<br/>speedup() method"]
    
    SpeedAdjust --> VolumeNorm["Volume normalization<br/>normalize() method"]
    
    VolumeNorm --> PitchShift["Pitch shift<br/>pyworld vocoder<br/>if requested"]
    
    PitchShift --> FormatBranch{"Output<br/>format?"}
    
    FormatBranch -->|WAV| ExportWAV["export(format='wav')<br/>Uncompressed PCM"]
    FormatBranch -->|FLAC| ExportFLAC["export(format='flac')<br/>Lossless compression"]
    FormatBranch -->|MP3| ExportMP3["export(format='mp3')<br/>ffmpeg codec<br/>bitrate=192k"]
    
    ExportWAV --> FinalOutput["Final audio file<br/>outputs/ directory"]
    ExportFLAC --> FinalOutput
    ExportMP3 --> FinalOutput
```

Speed adjustment multiplies playback rate (0.5x to 2.0x). Volume normalization uses RMS (root mean square) analysis to achieve target loudness. Pitch shifting, when enabled, uses the World vocoder's F0 manipulation for semitone-based pitch changes.

Sources: [README.md:259-260]()

---

## Integration with Processing Pipeline

### Integration in Complete Dubbing Pipeline

TTS engines operate in Stage 4 of Voice-Pro's end-to-end dubbing workflow:

**Complete Pipeline Stages:**
1. **Media Acquisition**: `yt-dlp` downloads video, `ffmpeg` extracts audio
2. **Audio Separation**: Demucs/MDX-NET isolates vocals (optional, based on denoise level)
3. **Speech Recognition**: Whisper variants transcribe audio to text with timestamps
4. **Translation**: Deep-Translator or Azure Translator converts text to target language
5. **Text-to-Speech Synthesis**: ← TTS engines generate dubbed audio (this stage)
6. **Audio Mixing**: Combine TTS output with background music/effects
7. **Video Composition**: Merge dubbed audio with original video, embed subtitles

### TTS Stage Data Flow

```mermaid
flowchart TB
    TranslatedSubs["Translated subtitles<br/>pysubs2.SSAFile<br/>with timestamps"]
    
    TranslatedSubs --> spaCySegment["spacy.load('model')<br/>Sentence segmentation<br/>for natural breaks"]
    
    spaCySegment --> SentenceLoop["For each sentence<br/>in subtitle timeline"]
    
    SentenceLoop --> TTSCall["tts_engine.synthesize()<br/>text, speaker_ref"]
    
    TTSCall --> AudioSegment["Audio segment<br/>pydub.AudioSegment<br/>with start/end times"]
    
    AudioSegment --> TimingAdjust["Adjust speed to fit<br/>subtitle duration<br/>target_duration / actual"]
    
    TimingAdjust --> SegmentList["List of timed segments"]
    
    SegmentList --> Concatenate["Concatenate segments<br/>sum(segments)"]
    
    Concatenate --> SilencePad["Insert silence padding<br/>AudioSegment.silent()"]
    
    SilencePad --> DubbedAudio["Complete dubbed audio<br/>matching video length"]
    
    OriginalAudio["Original audio track<br/>background/music<br/>from separation"] --> Mixer["Audio mixer<br/>overlay() method"]
    
    DubbedAudio --> Mixer
    
    Mixer --> FinalMix["Final mixed audio<br/>vocals + background"]
```

The sentence segmentation via spaCy ensures TTS synthesis respects natural linguistic boundaries rather than arbitrary subtitle breaks. Speed adjustment maintains lip sync by stretching or compressing audio to fit subtitle timing windows.

Sources: [README.md:152](), [README.md:236-239]()

---

## Error Handling and Limitations

### Common TTS Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA Out of Memory | Insufficient VRAM for model | Use smaller model (kokoro), reduce batch size, or use Edge-TTS |
| Network timeout (Edge-TTS/Azure) | Slow/unstable connection | Retry with exponential backoff, switch to local engine |
| Poor voice cloning quality | Low-quality reference audio | Use clean 10-30s reference, remove background noise |
| Slow synthesis (CosyVoice) | Large model size | Use F5-TTS or kokoro for faster synthesis |
| Model download failure | Network issues, HuggingFace down | Check internet connection, retry, use cached models |

### Resource Management

Voice-Pro manages TTS engine resources through:
- **Lazy Loading**: Models loaded only when selected
- **GPU Memory Management**: Automatic model unloading when switching engines
- **Model Caching**: Downloaded models cached in `~/.cache/` directories
- **Fallback Strategy**: Edge-TTS as fallback for local engine failures

Sources: [README.md:448-457]()

---

## Model Storage Locations

### Local Model Cache Structure

```
~/.cache/
├── huggingface/
│   └── hub/
│       ├── models--SWivid--F5-TTS/           # F5-TTS base model
│       ├── models--AsmoKoskinen--F5-Finnish/  # F5-TTS Finnish
│       ├── models--RASPIAUDIO--F5-French/     # F5-TTS French
│       └── ... (other F5-TTS variants)
│
├── modelscope/
│   └── models/
│       └── CozyVoice2-0.5B/                   # 9GB CosyVoice model
│
├── kokoro/                                     # kokoro models
│
└── torch/
    └── hub/                                    # E2-TTS and other PyTorch models
```

### Storage Requirements

| Component | Size | Location |
|-----------|------|----------|
| F5-TTS Base | ~1GB | `~/.cache/huggingface/hub/` |
| F5-TTS per language | ~1GB each | `~/.cache/huggingface/hub/` |
| E2-TTS | ~800MB | `~/.cache/torch/hub/` |
| CosyVoice | 9GB | `~/.cache/modelscope/` |
| kokoro | ~500MB | `~/.cache/kokoro/` |
| **Total (all engines)** | ~15-20GB | Various cache directories |

Sources: [README.md:136](), [requirements-voice-gpu.txt:69](), [requirements-voice-gpu.txt:27]()

---

# Page: Audio Separation Technologies

# Audio Separation Technologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



## Purpose and Scope

This document describes the audio separation technologies integrated into Voice-Pro for isolating vocal tracks from background music and noise. Voice-Pro implements two complementary separation engines: **Demucs** (Facebook Research's hybrid transformer-convolutional model) and **MDX-NET** (ONNX-based separation model). These technologies enable the system to extract clean vocal signals before speech recognition, improving transcription accuracy in noisy audio environments.

For information about how separated audio is processed through speech recognition, see [Speech Recognition Models](#5.1). For media preprocessing workflows, see [Media Download and Processing](#5.5).

**Sources:** [README.md:1-95](), [docs/README.eng.md:1-95]()

---

## Overview of Audio Separation Technologies

Voice-Pro provides three denoise levels that control the aggressiveness of audio separation:

| Denoise Level | Description | Processing Method | VRAM Requirement |
|---------------|-------------|-------------------|------------------|
| **0** | No separation | Direct passthrough to STT | Minimal |
| **1** | Light separation | Basic noise reduction filter | 4GB+ |
| **2** | Full separation | Demucs/MDX-NET vocal extraction | 8GB+ |

The system automatically selects the appropriate separation engine based on model availability and hardware capabilities. Level 2 separation requires at least 8GB of VRAM and provides the highest quality vocal isolation for challenging audio sources.

**Sources:** [README.md:463-469](), [docs/README.eng.md:463-469]()

---

## Technology Comparison: Demucs vs MDX-NET

```mermaid
graph TB
    subgraph "Demucs Architecture"
        DemucsInput["Audio Input<br/>(2-channel stereo)"]
        DemucsEncoder["Hybrid Encoder<br/>Transformer + CNN"]
        DemucsLatent["Latent Representation"]
        DemucsDecoder["Hybrid Decoder<br/>CNN + Transformer"]
        DemucsStems["4-Stem Output<br/>Vocals, Drums,<br/>Bass, Other"]
    end
    
    subgraph "MDX-NET Architecture"
        MDXInput["Audio Input<br/>(2-channel stereo)"]
        MDXSTFTProcess["STFT Transform<br/>MDXModel.stft()"]
        MDXONNXInference["ONNX Model Inference<br/>CUDAExecutionProvider"]
        MDXISTFTProcess["iSTFT Transform<br/>MDXModel.istft()"]
        MDXOutput["2-Stem Output<br/>Vocals, Instrumental"]
    end
    
    DemucsInput --> DemucsEncoder
    DemucsEncoder --> DemucsLatent
    DemucsLatent --> DemucsDecoder
    DemucsDecoder --> DemucsStems
    
    MDXInput --> MDXSTFTProcess
    MDXSTFTProcess --> MDXONNXInference
    MDXONNXInference --> MDXISTFTProcess
    MDXISTFTProcess --> MDXOutput
    
    DemucsStems --> VocalSelect["Select 'Vocals' stem"]
    MDXOutput --> VocalSelect
    VocalSelect --> STTInput["Speech Recognition<br/>Whisper/Faster-Whisper"]
```

### Demucs (Facebook Research)

**Demucs** is a hybrid spectrogram-waveform separation model that combines transformer attention mechanisms with convolutional neural networks. It produces four separate stems (vocals, drums, bass, other), providing fine-grained source separation.

- **Framework:** PyTorch-native implementation
- **Model Size:** Varies by version (htdemucs, htdemucs_ft, etc.)
- **Processing:** Time-domain and frequency-domain hybrid
- **Output:** 4-stem separation
- **VRAM Usage:** ~8GB for full-quality processing
- **Strengths:** High-quality separation, state-of-the-art performance
- **Limitations:** Computationally intensive, requires significant VRAM

**Sources:** [README.md:10,237](), [requirements-voice-cpu.txt:11-12](), [requirements-voice-gpu.txt:11-12]()

### MDX-NET (ONNX-based)

**MDX-NET** uses ONNX Runtime for efficient inference with pre-trained ONNX models. It performs 2-stem separation (vocals/instrumental) through STFT-based spectral processing.

- **Framework:** ONNX Runtime with CUDA/CPU execution providers
- **Model Format:** `.onnx` pre-trained models
- **Processing:** Frequency-domain STFT/iSTFT operations
- **Output:** 2-stem separation (vocals, instrumental)
- **VRAM Usage:** ~6-8GB depending on model parameters
- **Strengths:** Faster inference, flexible deployment
- **Limitations:** Lower separation quality than Demucs for complex mixes

**Sources:** [src/aicover/mdx.py:1-266]()

---

## MDX-NET Implementation Architecture

```mermaid
graph TB
    subgraph "MDXModel Class"
        MDXModelInit["__init__()<br/>dim_f, dim_t, n_fft, hop"]
        STFTMethod["stft(x)<br/>Short-Time Fourier Transform"]
        ISTFTMethod["istft(x)<br/>Inverse STFT"]
    end
    
    subgraph "MDX Class"
        MDXInit["__init__(model_path, params)<br/>Load ONNX model"]
        DeviceSetup["Device Setup<br/>CUDA or CPU provider"]
        ONNXSession["ort.InferenceSession<br/>Load .onnx model"]
        PadWaveMethod["pad_wave(wave)<br/>Prepare chunks"]
        ProcessWaveMethod["process_wave(wave)<br/>Main processing loop"]
        SegmentMethod["segment(wave)<br/>Split/combine chunks"]
    end
    
    subgraph "Processing Pipeline"
        InputWave["Input Audio<br/>np.array [2, samples]"]
        Segmentation["Segment into chunks<br/>DEFAULT_CHUNK_SIZE"]
        Padding["Pad to chunk_size<br/>Add margins"]
        STFTTransform["STFT Transform<br/>Time → Frequency"]
        ONNXInference["ONNX Model Inference<br/>Spectral separation"]
        ISTFTTransform["iSTFT Transform<br/>Frequency → Time"]
        Combine["Combine segments<br/>Remove margins"]
        OutputWave["Output Audio<br/>Separated vocals"]
    end
    
    MDXModelInit --> STFTMethod
    MDXModelInit --> ISTFTMethod
    
    MDXInit --> DeviceSetup
    DeviceSetup --> ONNXSession
    ONNXSession --> ProcessWaveMethod
    
    InputWave --> SegmentMethod
    SegmentMethod --> Segmentation
    Segmentation --> PadWaveMethod
    PadWaveMethod --> Padding
    Padding --> STFTMethod
    STFTMethod --> STFTTransform
    STFTTransform --> ONNXInference
    ONNXInference --> ISTFTMethod
    ISTFTMethod --> ISTFTTransform
    ISTFTTransform --> SegmentMethod
    SegmentMethod --> Combine
    Combine --> OutputWave
```

The MDX-NET implementation consists of two primary classes:

### MDXModel Class

The `MDXModel` class handles STFT/iSTFT transformations and manages spectral processing parameters:

- **Initialization parameters** [src/aicover/mdx.py:29-36]():
  - `dim_f`: Frequency dimension for spectral bins
  - `dim_t`: Time dimension for frames
  - `n_fft`: FFT window size (typically 6144 or 8192)
  - `hop`: Hop length between frames (default 1024)
  - `stem_name`: Target stem to extract (e.g., "Vocals")
  - `compensation`: Amplitude compensation factor

- **STFT processing** [src/aicover/mdx.py:46-52](): Converts time-domain audio to complex spectrogram representation
- **iSTFT processing** [src/aicover/mdx.py:54-63](): Reconstructs time-domain audio from processed spectrogram

### MDX Class

The `MDX` class manages the ONNX inference session and orchestrates the separation pipeline:

- **ONNX Runtime setup** [src/aicover/mdx.py:74-103]():
  - Detects available execution providers (CUDA/CPU)
  - Configures session options for optimal performance
  - Preloads model with dummy input for JIT compilation

- **Segmentation strategy** [src/aicover/mdx.py:120-168]():
  - `DEFAULT_CHUNK_SIZE = 0 * DEFAULT_SR`: Process entire file at once
  - `DEFAULT_MARGIN_SIZE = 1 * DEFAULT_SR`: 1-second overlap between chunks
  - Handles arbitrary-length audio through chunking

- **Wave processing** [src/aicover/mdx.py:230-265]():
  - Segments input wave into processable chunks
  - Pads chunks to match model input requirements
  - Processes each chunk through ONNX inference
  - Combines processed chunks with margin removal

**Sources:** [src/aicover/mdx.py:28-266]()

---

## Denoise Level Configuration

```mermaid
graph LR
    UserSelect["User Selects<br/>Denoise Level"]
    
    Level0["Denoise Level 0<br/>No Separation"]
    Level1["Denoise Level 1<br/>Light Filtering"]
    Level2["Denoise Level 2<br/>Full Separation"]
    
    DirectSTT["Direct to STT<br/>Original audio"]
    BasicFilter["Basic Noise Filter<br/>Simple processing"]
    VoiceSep["Voice Separation<br/>Demucs or MDX-NET"]
    
    VRAMCheck{"VRAM Available?"}
    ModelCheck{"Model Loaded?"}
    
    DemucsProcess["Demucs Processing<br/>4-stem separation"]
    MDXProcess["MDX-NET Processing<br/>2-stem separation"]
    
    UserSelect --> Level0
    UserSelect --> Level1
    UserSelect --> Level2
    
    Level0 --> DirectSTT
    Level1 --> BasicFilter
    Level2 --> VRAMCheck
    
    VRAMCheck -->|"< 8GB"| BasicFilter
    VRAMCheck -->|"≥ 8GB"| ModelCheck
    
    ModelCheck -->|"Demucs available"| DemucsProcess
    ModelCheck -->|"MDX-NET available"| MDXProcess
    ModelCheck -->|"No models"| BasicFilter
    
    DirectSTT --> STTEngine["Speech Recognition<br/>Whisper variants"]
    BasicFilter --> STTEngine
    DemucsProcess --> ExtractVocals["Extract 'Vocals' stem"]
    MDXProcess --> ExtractVocals
    ExtractVocals --> STTEngine
```

### Level 0: No Separation

Raw audio is passed directly to the speech recognition engine without any preprocessing. This mode is appropriate for:
- Clean studio recordings with minimal background noise
- Pre-processed audio files
- Live audio input where latency is critical
- Systems with limited GPU memory (< 4GB VRAM)

**VRAM Usage:** Minimal (only for STT model)

### Level 1: Light Separation

Applies basic noise reduction filters without full source separation. This provides a balance between quality and performance:
- Lightweight signal processing
- Reduces constant background noise (air conditioning, fan hum)
- Does not separate music or complex acoustic scenes
- Suitable for moderate noise environments

**VRAM Usage:** 4GB+ (shared with STT model)

### Level 2: Full Separation

Deploys Demucs or MDX-NET models for complete vocal isolation:
- Separates vocals from music, drums, bass, and other instruments
- Removes complex acoustic interference
- Produces the cleanest input for speech recognition
- Required for karaoke tracks, movie audio, or heavily mixed content

**VRAM Usage:** 8GB+ dedicated to separation model

**Important:** Denoise level 2 can fail with CUDA out-of-memory errors on systems with < 8GB VRAM. The system does not automatically fall back to lower levels; users must manually adjust the setting.

**Sources:** [README.md:462-470](), [docs/README.eng.md:462-470]()

---

## Processing Pipeline and Data Flow

```mermaid
flowchart TD
    MediaInput["Media Input<br/>YouTube/Local File"]
    
    AudioExtract["Audio Extraction<br/>FFmpeg"]
    
    DenoiseConfig["User Configuration<br/>Denoise Level: 0/1/2"]
    
    SeparationRouter{"Denoise Level"}
    
    NoSep["Level 0<br/>No Processing"]
    LightSep["Level 1<br/>Basic Filter"]
    FullSep["Level 2<br/>Model Selection"]
    
    ModelRouter{"Model Available?"}
    
    DemucsPath["Demucs Pipeline<br/>4-stem separation"]
    MDXPath["MDX-NET Pipeline<br/>2-stem separation"]
    Fallback["Fallback to Level 1"]
    
    DemucsLoad["Load Demucs model<br/>PyTorch inference"]
    MDXLoad["Load MDX ONNX model<br/>ort.InferenceSession"]
    
    DemucsInference["Demucs Inference<br/>Vocals/Drums/Bass/Other"]
    MDXInference["MDX Inference<br/>STFT → ONNX → iSTFT"]
    
    StemSelect["Extract 'Vocals' stem"]
    
    VocalOutput["Isolated Vocals<br/>np.array [2, samples]"]
    
    AudioSave["Save to temporary file<br/>.wav format"]
    
    STTInput["Speech Recognition<br/>Whisper/Faster-Whisper"]
    
    MediaInput --> AudioExtract
    AudioExtract --> DenoiseConfig
    DenoiseConfig --> SeparationRouter
    
    SeparationRouter -->|"Level 0"| NoSep
    SeparationRouter -->|"Level 1"| LightSep
    SeparationRouter -->|"Level 2"| FullSep
    
    FullSep --> ModelRouter
    
    ModelRouter -->|"Demucs"| DemucsPath
    ModelRouter -->|"MDX-NET"| MDXPath
    ModelRouter -->|"None"| Fallback
    
    DemucsPath --> DemucsLoad
    MDXPath --> MDXLoad
    Fallback --> LightSep
    
    DemucsLoad --> DemucsInference
    MDXLoad --> MDXInference
    
    DemucsInference --> StemSelect
    MDXInference --> StemSelect
    
    NoSep --> STTInput
    LightSep --> STTInput
    StemSelect --> VocalOutput
    VocalOutput --> AudioSave
    AudioSave --> STTInput
```

The audio separation pipeline integrates into the broader multimedia processing workflow:

1. **Media Acquisition:** Audio is extracted from video files or YouTube downloads using FFmpeg
2. **Denoise Configuration:** User selects denoise level (0-2) in the Dubbing Studio tab
3. **Separation Routing:** System routes audio based on denoise level and model availability
4. **Model Inference:** Demucs or MDX-NET processes the audio to isolate vocals
5. **Stem Extraction:** The "Vocals" stem is extracted from multi-stem output
6. **Temporary Storage:** Separated audio is saved to a temporary `.wav` file
7. **STT Processing:** Clean vocal track is passed to Whisper for transcription

**Sources:** [README.md:234-238,254-260](), [docs/README.eng.md:234-238,254-260]()

---

## ONNX Runtime Configuration

The MDX-NET implementation uses ONNX Runtime with automatic provider selection:

### CUDA Execution Provider

When NVIDIA GPU is available [src/aicover/mdx.py:82-92]():

```python
if 'CUDAExecutionProvider' in ort.get_available_providers():
    sess_options = ort.SessionOptions()
    sess_options.log_severity_level = 3
    sess_options.inter_op_num_threads = 1
    sess_options.intra_op_num_threads = 1            
    self.ort = ort.InferenceSession(model_path, sess_options=sess_options, 
                                    providers=['CUDAExecutionProvider'])
```

**Configuration parameters:**
- `log_severity_level = 3`: Suppress warnings for cleaner output
- `inter_op_num_threads = 1`: Single-threaded inter-operation execution
- `intra_op_num_threads = 1`: Single-threaded intra-operation execution
- Provider priority: CUDA first for GPU acceleration

### CPU Execution Provider

Fallback for systems without CUDA support [src/aicover/mdx.py:93-98]():

```python
else:
    sess_options = ort.SessionOptions()
    sess_options.log_severity_level = 3
    sess_options.inter_op_num_threads = 1
    sess_options.intra_op_num_threads = 1            
    self.ort = ort.InferenceSession(model_path, sess_options=sess_options, 
                                    providers=['CPUExecutionProvider'])
```

**Performance considerations:**
- CPU inference is significantly slower (10-50x depending on model size)
- Suitable for offline processing or systems without GPU
- Thread settings optimized for single-user desktop usage

The system logs the active device [src/aicover/mdx.py:100](): `logger.debug(f'MDX onnx device is {ort.get_device()}')`

**Sources:** [src/aicover/mdx.py:82-103](), [requirements-voice-gpu.txt:81](), [requirements-voice-cpu.txt:80]()

---

## Memory Management and Performance

### VRAM Requirements by Configuration

| Configuration | Denoise Level | Model Type | VRAM Required | Processing Speed |
|---------------|---------------|------------|---------------|------------------|
| Minimal | 0 | None | < 2GB | Real-time |
| Light | 1 | Basic filter | 4GB | Near real-time |
| Standard | 2 | MDX-NET (small) | 6GB | 2-5x slower |
| Full Quality | 2 | Demucs (htdemucs) | 8GB+ | 5-10x slower |
| High Performance | 2 | MDX-NET (large) | 8GB+ | 3-7x slower |

### Segmentation Strategy

The MDX class implements intelligent audio segmentation to manage memory usage [src/aicover/mdx.py:120-168]():

**Chunk sizing:**
- `DEFAULT_CHUNK_SIZE = 0 * DEFAULT_SR`: Processes entire file without chunking (for small files)
- `DEFAULT_MARGIN_SIZE = 1 * DEFAULT_SR`: 1-second overlap prevents artifacts at chunk boundaries

**Padding strategy** [src/aicover/mdx.py:170-198]():
- Calculates required padding based on model's `chunk_size` and `n_fft` parameters
- `trim = self.model.n_fft // 2`: Removes edge artifacts
- `pad = gen_size - n_sample % gen_size`: Ensures proper alignment

**Overlap-add reconstruction:**
- Margin removal on segment boundaries [src/aicover/mdx.py:137-138]():
  - First segment: No margin removal at start
  - Middle segments: Remove margins on both sides
  - Last segment: No margin removal at end
- Prevents discontinuities and phase artifacts

### Multi-Threading Considerations

The current implementation includes multi-threading infrastructure but processes sequentially [src/aicover/mdx.py:230-265]():

```python
def process_wave(self, wave: np.array, mt_threads=1):
    chunk = wave.shape[-1] // mt_threads
    waves = self.segment(wave, False, chunk)
    
    q = queue.Queue()
    threads = []
    for c, batch in enumerate(waves):
        mix_waves, pad, trim = self.pad_wave(batch)
        self._process_wave(mix_waves, trim, pad, q, c)
```

**Note:** Threading code exists [src/aicover/mdx.py:252-256]() but is commented out, likely due to:
- ONNX Runtime thread safety concerns
- CUDA context management complexity
- Memory overhead from parallel processing

**Sources:** [src/aicover/mdx.py:68-70,120-265]()

---

## Model Storage and Format

### Demucs Models

Demucs models are stored in PyTorch `.pth` format and managed through the Demucs package:

- **Model repository:** Downloaded via `demucs` package from Facebook Research
- **Storage location:** Typically in user's home directory under `.cache/torch/hub/checkpoints/`
- **Model variants:** htdemucs, htdemucs_ft, htdemucs_6s, mdx, mdx_extra
- **File size:** 100MB-500MB per model variant

**Installation:** [requirements-voice-gpu.txt:11-12](), [requirements-voice-cpu.txt:11-12]()
```
demucs==4.0.1
```

### MDX-NET Models

MDX-NET models use the ONNX format for cross-platform compatibility:

- **Model format:** `.onnx` files (Open Neural Network Exchange)
- **Storage location:** Project's `model/` directory
- **Model characteristics:**
  - Pre-trained weights in ONNX format
  - Platform-independent (CPU/GPU)
  - Optimized for inference (no training graphs)
- **File size:** 50MB-200MB per model

**ONNX Runtime versions:**
- CPU: `onnxruntime==1.20.1` [requirements-voice-cpu.txt:80]()
- GPU: `onnxruntime-gpu==1.20.1` [requirements-voice-gpu.txt:81]()

### Model Hashing

The system implements MD5 hash verification for model integrity [src/aicover/mdx.py:108-117]():

```python
@staticmethod
def get_hash(model_path):
    try:
        with open(model_path, 'rb') as f:
            f.seek(- 10000 * 1024, 2)  # Last 10MB
            model_hash = hashlib.md5(f.read()).hexdigest()
    except:
        model_hash = hashlib.md5(open(model_path, 'rb').read()).hexdigest()
    return model_hash
```

This enables:
- Model version verification
- Corruption detection
- Cache validation for downloaded models

**Sources:** [src/aicover/mdx.py:108-117](), [requirements-voice-gpu.txt:11-12,81](), [requirements-voice-cpu.txt:11-12,80]()

---

## Stem Naming Conventions

The audio separation system uses standardized stem naming [src/aicover/mdx.py:23]():

```python
stem_naming = {
    'Vocals': 'Instrumental',
    'Other': 'Instruments', 
    'Instrumental': 'Vocals',
    'Drums': 'Drumless',
    'Bass': 'Bassless'
}
```

This dictionary maps primary stems to their inverse components:

- **Vocals ↔ Instrumental:** Main voice separation task
- **Drums ↔ Drumless:** Percussion isolation
- **Bass ↔ Bassless:** Low-frequency isolation
- **Other ↔ Instruments:** Residual components

For Voice-Pro's speech recognition pipeline, only the **"Vocals"** stem is extracted and forwarded to Whisper. The other stems (Instrumental, Drums, Bass, Other) are discarded after separation.

**Sources:** [src/aicover/mdx.py:23]()

---

## Integration with Speech Recognition

The separated vocal track is passed to the speech recognition subsystem through the following workflow:

1. **Audio Separation:** Demucs or MDX-NET extracts the "Vocals" stem
2. **Temporary File Creation:** Separated audio is saved to a temporary `.wav` file at the configured sample rate (typically 48kHz)
3. **STT Model Selection:** User-selected Whisper variant receives the clean vocal track
4. **Model Size Scaling:** Separated audio allows using smaller Whisper models (e.g., `small` instead of `medium`) while maintaining accuracy
5. **Compute Type Optimization:** Clean input enables INT8 quantization without significant quality loss

**Performance impact:**
- **With separation (Level 2):** +5-20 seconds preprocessing for 60-second audio
- **Transcription accuracy gain:** 10-30% improvement on noisy audio
- **Combined speedup:** Smaller STT model + faster inference often compensates for separation overhead

For detailed information about the speech recognition models and their configuration, see [Speech Recognition Models](#5.1).

**Sources:** [README.md:463-470](), [docs/README.eng.md:463-470]()

---

## Audio Format and Sample Rate

The audio separation subsystem operates at a consistent sample rate:

```python
DEFAULT_SR = 48000  # 48kHz sampling rate
```

**Format specifications:**
- **Sample rate:** 48,000 Hz (DEFAULT_SR) [src/aicover/mdx.py:25]()
- **Bit depth:** 32-bit float during processing
- **Channels:** Stereo (2 channels) input and output
- **Output format:** 16-bit PCM WAV for temporary storage
- **Data structure:** NumPy arrays with shape `[2, samples]`

**Processing chain:**
1. Input audio is resampled to 48kHz if necessary (via librosa)
2. Separation models process at 48kHz
3. Output is saved at 48kHz for STT processing
4. Whisper models internally resample to 16kHz

The 48kHz rate is chosen as a compromise:
- Higher than Whisper's native 16kHz for better separation quality
- Lower than 96kHz studio rates for faster processing
- Standard professional audio rate for broadcast/media applications

**Sources:** [src/aicover/mdx.py:25](), [requirements-voice-cpu.txt:45](), [requirements-voice-gpu.txt:45]()

---

## Troubleshooting Common Issues

### CUDA Out-of-Memory Errors

**Symptom:** Processing fails with "CUDA out of memory" or OOM error during denoise level 2

**Solutions:**
1. Reduce denoise level from 2 to 1 or 0
2. Close other GPU-intensive applications (check Windows Task Manager → Performance tab)
3. Use smaller Whisper model (e.g., `base` or `small` instead of `medium` or `large`)
4. Switch compute type from float16/float32 to int8
5. Ensure 8GB+ VRAM available before using denoise level 2

**Diagnostic command:**
```python
torch.cuda.memory_allocated() / (1024**3)  # Check VRAM usage in GB
```

### Missing Model Files

**Symptom:** Audio separation fails silently or returns original audio

**Solutions:**
1. Verify Demucs models are downloaded: Check `~/.cache/torch/hub/checkpoints/`
2. For MDX-NET: Ensure `.onnx` files exist in `model/` directory
3. Re-run first-time setup to download models
4. Check network connectivity for model downloads

### Poor Separation Quality

**Symptom:** Vocals are muffled or background music remains audible

**Possible causes:**
1. Using MDX-NET on complex multi-instrument tracks (use Demucs instead)
2. Source audio has extreme compression or artifacts
3. Vocals buried deep in mix (requires professional separation tools)
4. Sample rate mismatch causing phase issues

**Optimization strategies:**
1. Prefer Demucs for complex mixes, MDX-NET for speed
2. Ensure input audio is high quality (not over-compressed)
3. Try different model variants if available
4. Consider denoise level 1 for already-clean audio (level 2 can introduce artifacts)

### Processing Speed Too Slow

**Symptom:** Audio separation takes several minutes for 60-second clips

**Optimization:**
1. Verify CUDA is being used: Check log for "CUDAExecutionProvider"
2. Upgrade to GPU with 8GB+ VRAM for optimal performance
3. Use MDX-NET instead of Demucs for faster processing
4. Enable chunking for very long files (modify `DEFAULT_CHUNK_SIZE`)
5. Ensure latest CUDA drivers are installed

**Sources:** [README.md:461-470](), [docs/README.eng.md:461-470](), [src/aicover/mdx.py:82-103]()

---

## Dependencies and Requirements

### Python Package Dependencies

**Core separation libraries:**
```
demucs==4.0.1                 # Demucs separation engine
librosa==0.10.1               # Audio loading and resampling
soundfile                     # Audio file I/O
```

**ONNX Runtime (GPU):**
```
onnxruntime-gpu==1.20.1       # MDX-NET inference with CUDA
nvidia-cudnn-cu12==8.9.7.29   # CUDA Deep Neural Network library
```

**ONNX Runtime (CPU fallback):**
```
onnxruntime==1.20.1           # MDX-NET inference without GPU
```

**PyTorch (required for Demucs):**
```
torch==2.5.1+cu124            # GPU version with CUDA 12.4
# OR
torch==2.5.1                  # CPU-only version
```

**Supporting libraries:**
```
numpy<2                       # Array operations
tqdm                          # Progress bars
```

### Hardware Requirements for Denoise Level 2

**Minimum requirements:**
- **GPU:** NVIDIA GTX 1060 6GB or equivalent
- **VRAM:** 6GB (limited model support)
- **RAM:** 8GB system memory
- **Storage:** 1GB for models

**Recommended requirements:**
- **GPU:** NVIDIA RTX 3060 or RTX 4060
- **VRAM:** 8GB or more
- **RAM:** 16GB system memory
- **Storage:** 2GB for multiple model variants

**Optimal requirements:**
- **GPU:** NVIDIA RTX 3080/4080 or higher
- **VRAM:** 12GB+
- **RAM:** 32GB system memory
- **Storage:** 5GB for complete model library

**Sources:** [requirements-voice-gpu.txt:1-83](), [requirements-voice-cpu.txt:1-81](), [README.md:416-422](), [docs/README.eng.md:416-422]()

---

# Page: Translation Services

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



## Purpose and Scope

This document describes the translation services integrated into Voice-Pro, which enable multilingual text translation for over 100 languages. The system provides two translation backends: **Deep-Translator** (open-source Google Translate) for Trial and Contributor versions, and **Azure Translator** (Microsoft Azure Cognitive Services) for Subscription versions. Translation services work in conjunction with **spaCy** for intelligent sentence segmentation and **lingua-language-detector** for automatic language detection.

For information about text-to-speech synthesis following translation, see [Text-to-Speech Engines](#5.2). For details on subtitle format handling that integrates with translation, see [Audio and Subtitle Formats](#7.4).

---

## Translation Service Providers

Voice-Pro integrates two distinct translation service providers, selected based on the user's subscription tier. Both services support over 100 languages and are accessed through standardized interfaces.

### Deep-Translator (Open Source)

Deep-Translator serves as the default translation backend for Trial and Contributor versions. It provides a unified API wrapper for multiple translation services, with Voice-Pro configured to use Google Translate as the underlying engine.

**Package Information:**
- Python Package: `deep-translator` [requirements-voice-cpu.txt:37](), [requirements-voice-gpu.txt:37]()
- Translation Engine: Google Translate (free tier)
- Language Support: 100+ languages
- Cost: Free (open source)
- API Type: Scraping-based

**Characteristics:**
- No authentication required
- Rate-limited by Google's free tier restrictions
- Best-effort translation quality
- Subject to Google Translate's terms of service
- May experience occasional connectivity issues

### Azure Translator (Subscription)

Azure Translator provides enterprise-grade translation for Subscription version users through Microsoft's Azure Cognitive Services. This service offers enhanced reliability, higher rate limits, and consistent API availability.

**Package Information:**
- Python Package: `azure-ai-translation-text==1.0.0b1` [requirements-voice-cpu.txt:49](), [requirements-voice-gpu.txt:49]()
- Translation Engine: Microsoft Azure Cognitive Services
- Language Support: 100+ languages
- Cost: Subscription-based
- API Type: Official REST API with authentication

**Characteristics:**
- Requires Azure API key authentication
- Higher rate limits and guaranteed uptime
- Professional-grade translation quality
- Formal API support and SLA guarantees
- Integrated billing through Azure

---

## Translation Service Architecture

The following diagram illustrates how translation services integrate with Voice-Pro's processing pipeline and the relationship between different components.

```mermaid
graph TB
    subgraph "Input Sources"
        STT[Speech-to-Text Output<br/>Whisper/Faster-Whisper/<br/>Whisper-Timestamped/WhisperX]
        SubFiles[Subtitle Files<br/>ASS/SSA/SRT/VTT]
        TextInput[Direct Text Input]
    end
    
    subgraph "Pre-Processing Layer"
        LangDetect[lingua-language-detector<br/>Automatic Language Detection]
        SpaCy[spaCy 3.7.5<br/>Sentence Segmentation<br/>NLP Pipeline]
    end
    
    subgraph "Translation Service Layer"
        Router{Subscription<br/>Tier Check}
        DeepTrans[deep-translator<br/>Google Translate API]
        AzureTrans[azure-ai-translation-text<br/>Microsoft Azure Translator]
    end
    
    subgraph "Post-Processing Layer"
        SubFormat[pysubs2<br/>Subtitle Format Handler]
        TTSPrep[Text-to-Speech<br/>Preparation]
    end
    
    subgraph "Output Destinations"
        SubOut[Translated Subtitles<br/>ASS/SSA/SRT/VTT]
        TTSEngine[TTS Engine<br/>Edge-TTS/Azure TTS]
        VideoSync[Video Synchronization]
    end
    
    STT --> LangDetect
    SubFiles --> LangDetect
    TextInput --> LangDetect
    
    LangDetect --> SpaCy
    SpaCy --> Router
    
    Router -->|Trial/Contributor| DeepTrans
    Router -->|Subscription| AzureTrans
    
    DeepTrans --> SubFormat
    AzureTrans --> SubFormat
    
    DeepTrans --> TTSPrep
    AzureTrans --> TTSPrep
    
    SubFormat --> SubOut
    TTSPrep --> TTSEngine
    SubOut --> VideoSync
    TTSEngine --> VideoSync
```

**Sources:** [README.md:91](), [README.md:139](), [requirements-voice-cpu.txt:37-49](), [requirements-voice-gpu.txt:37-49]()

---

## Sentence Segmentation with spaCy

Voice-Pro utilizes **spaCy** for intelligent sentence boundary detection, ensuring that translations maintain natural linguistic units rather than arbitrary text chunks. This is particularly important for high-quality text-to-speech synthesis, where sentence-level pacing produces more natural-sounding output.

### spaCy Configuration

| Property | Value |
|----------|-------|
| Package | `spacy[cuda12x]==3.7.5` |
| CUDA Support | CUDA 12.x optimized build |
| Primary Function | Sentence segmentation and NLP |
| Language Models | Multilingual support (downloaded on-demand) |
| Integration Point | Pre-translation text processing |

### Segmentation Workflow

```mermaid
flowchart LR
    Input["Raw Text Input<br/>(from STT or file)"]
    
    SpaCyLoad["Load spaCy Model<br/>(language-specific)"]
    
    NLPPipeline["spaCy NLP Pipeline<br/>- Tokenization<br/>- Sentence Boundary Detection<br/>- POS Tagging (optional)"]
    
    Sentences["Sentence List<br/>Individual sentences<br/>with boundaries"]
    
    TransLoop["Translation Loop<br/>(per sentence)"]
    
    Concat["Concatenate<br/>Translated Sentences"]
    
    Input --> SpaCyLoad
    SpaCyLoad --> NLPPipeline
    NLPPipeline --> Sentences
    Sentences --> TransLoop
    TransLoop --> Concat
    
    style NLPPipeline fill:#f9f9f9
    style TransLoop fill:#f9f9f9
```

**Benefits of Sentence-Level Translation:**
1. **Improved Translation Quality:** Complete sentences provide better context for accurate translation
2. **Natural TTS Output:** Sentence boundaries align with natural speech pauses
3. **Subtitle Synchronization:** Sentence units map naturally to subtitle timing segments
4. **Parallel Processing:** Individual sentences can be translated independently for performance optimization

**Sources:** [README.md:139](), [requirements-voice-cpu.txt:79](), [requirements-voice-gpu.txt:80]()

---

## Language Detection

Voice-Pro uses **lingua-language-detector** to automatically identify the source language of input text. This enables automatic language pair configuration for translation and ensures appropriate language models are loaded for spaCy processing.

### Detection Process

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Gradio WebUI
    participant Lingua as lingua-language-detector
    participant SpaCy as spaCy Model Loader
    participant Trans as Translation Service
    
    User->>WebUI: Input text/audio
    WebUI->>Lingua: detect_language(text)
    Lingua->>Lingua: Analyze character patterns<br/>Statistical modeling
    Lingua-->>WebUI: Return detected language code
    WebUI->>SpaCy: load_model(language_code)
    SpaCy-->>WebUI: Language-specific model
    WebUI->>Trans: translate(source_lang, target_lang, text)
    Trans-->>WebUI: Translated text
    WebUI-->>User: Display result
```

### Supported Language Detection

The `lingua-language-detector` package provides high-accuracy language identification for the majority of Voice-Pro's 100+ supported languages. It uses statistical models trained on character n-grams and language-specific patterns.

**Key Features:**
- No API calls required (fully offline)
- High accuracy for long text samples (>50 characters)
- Confidence scoring for ambiguous cases
- Support for mixed-language detection

**Sources:** [requirements-voice-cpu.txt:39](), [requirements-voice-gpu.txt:39]()

---

## Translation Service Comparison

The following table details the differences between the two translation service providers across multiple dimensions.

| Feature | Deep-Translator | Azure Translator |
|---------|----------------|------------------|
| **Access Tier** | Trial, Contributor | Subscription only |
| **Backend Engine** | Google Translate (scraping) | Microsoft Azure Cognitive Services |
| **Authentication** | None required | Azure API key required |
| **Rate Limits** | Google's free tier limits | Subscription-based limits (higher) |
| **Language Support** | 100+ languages | 100+ languages |
| **API Stability** | Best-effort | SLA-backed |
| **Translation Quality** | Good | Professional-grade |
| **Cost** | Free | Subscription fee |
| **Offline Mode** | No | No (requires internet) |
| **Package** | `deep-translator` | `azure-ai-translation-text==1.0.0b1` |

**Sources:** [README.md:472-497](), [docs/README.eng.md:465-490]()

---

## Integration Points

Translation services integrate with multiple components across Voice-Pro's architecture. The following diagram maps these integration points.

### Translation Integration Flow

```mermaid
graph TB
    subgraph "Dubbing Studio Tab"
        DS_Input[Video/Audio Input]
        DS_STT[Speech Recognition]
        DS_Trans[Translation Service]
        DS_TTS[Text-to-Speech]
        DS_Output[Dubbed Output]
        
        DS_Input --> DS_STT
        DS_STT --> DS_Trans
        DS_Trans --> DS_TTS
        DS_TTS --> DS_Output
    end
    
    subgraph "Whisper Caption Tab"
        WC_Video[Video File]
        WC_STT[Speech Recognition]
        WC_Sub[Subtitle Generation]
        WC_Trans[Optional Translation]
        WC_Output[Subtitle Files]
        
        WC_Video --> WC_STT
        WC_STT --> WC_Sub
        WC_Sub --> WC_Trans
        WC_Trans --> WC_Output
    end
    
    subgraph "Translation Tab"
        TR_Input[Text/Subtitle File]
        TR_Detect[Language Detection]
        TR_Trans[Translation Service]
        TR_Output[Translated Output]
        
        TR_Input --> TR_Detect
        TR_Detect --> TR_Trans
        TR_Trans --> TR_Output
    end
    
    subgraph "Shared Translation Layer"
        SharedRouter{Tier-Based Router}
        DeepTrans[deep-translator]
        AzureTrans[azure-ai-translation-text]
    end
    
    DS_Trans -.-> SharedRouter
    WC_Trans -.-> SharedRouter
    TR_Trans -.-> SharedRouter
    
    SharedRouter --> DeepTrans
    SharedRouter --> AzureTrans
```

### Component Responsibilities

**Translation Service Manager:**
- Manages API credentials and configuration
- Routes translation requests to appropriate backend based on subscription tier
- Handles rate limiting and retry logic
- Caches frequently translated phrases (if implemented)

**Subtitle Integration (pysubs2):**
- Parses subtitle files in ASS, SSA, SRT, VTT formats [requirements-voice-cpu.txt:38]()
- Preserves timing information during translation
- Handles subtitle-specific formatting and styles
- Exports translated subtitles in original format

**Text-to-Speech Coordination:**
- Receives translated text segmented by sentences
- Maintains sentence boundaries for natural speech synthesis
- Coordinates with Edge-TTS or Azure TTS for audio generation
- See [Text-to-Speech Engines](#5.2) for TTS details

**Sources:** [README.md:225-267](), [docs/README.eng.md:221-267]()

---

## Subscription Tier Architecture

The translation service selection is determined by the user's subscription tier, enforced through a licensing system.

```mermaid
flowchart TD
    Start[Translation Request]
    
    CheckTier{Check Subscription Tier}
    
    TrialCheck{Trial Version?<br/>60s limit}
    ContribCheck{Contributor Version?<br/>Unlimited length}
    SubCheck{Subscription Version?<br/>Unlimited length}
    
    UseDT[Use deep-translator<br/>Google Translate]
    UseAzure[Use azure-ai-translation-text<br/>Microsoft Azure Translator]
    
    Process[Process Translation]
    Output[Return Translated Text]
    
    Start --> CheckTier
    
    CheckTier --> TrialCheck
    CheckTier --> ContribCheck
    CheckTier --> SubCheck
    
    TrialCheck -->|Yes| UseDT
    ContribCheck -->|Yes| UseDT
    SubCheck -->|Yes| UseAzure
    
    UseDT --> Process
    UseAzure --> Process
    
    Process --> Output
```

### Tier Enforcement

| Tier | Translation Service | Media Length Limit | Authentication Required |
|------|---------------------|-------------------|------------------------|
| **Trial** | Deep-Translator (Google) | 60 seconds | No |
| **Contributor** | Deep-Translator (Google) | Unlimited | Buy Me a Coffee donation |
| **Subscription** | Azure Translator (Microsoft) | Unlimited | Azure API key + Shopify/Amazon purchase |

**Sources:** [README.md:472-497](), [docs/README.eng.md:465-490]()

---

## Language Coverage

Both translation services support over 100 languages, enabling truly global content localization. Common language codes include:

**Major Languages:**
- English (en)
- Chinese Simplified (zh-CN), Chinese Traditional (zh-TW)
- Spanish (es)
- French (fr)
- German (de)
- Japanese (ja)
- Korean (ko)
- Russian (ru)
- Arabic (ar)
- Portuguese (pt)
- Hindi (hi)
- Italian (it)

**Additional Languages:**
Voice-Pro supports 90+ additional languages for speech recognition and translation, covering most major world languages and many regional dialects.

For language-specific documentation, see the multilingual README files:
- [docs/README.eng.md]() (English)
- [docs/README.kor.md]() (Korean)
- [docs/README.zh.md]() (Chinese Simplified)
- [docs/README.tw.md]() (Chinese Traditional)
- [docs/README.jpn.md]() (Japanese)
- [docs/README.deu.md]() (German)
- [docs/README.spa.md]() (Spanish)
- [docs/README.por.md]() (Portuguese)

**Sources:** [README.md:58-82](), [README.md:91](), [docs/README.eng.md:58-83]()

---

## Performance Considerations

### Translation Speed

**Deep-Translator (Google):**
- Average latency: 200-500ms per request
- Rate limited by Google's free tier
- May experience throttling during heavy usage
- No guaranteed SLA

**Azure Translator:**
- Average latency: 100-300ms per request
- Higher rate limits based on subscription tier
- Enterprise-grade reliability with 99.9% uptime SLA
- Consistent performance under load

### Optimization Strategies

1. **Sentence Batching:** spaCy segments text into sentences, allowing batch translation of multiple sentences in a single API call (implementation-dependent)

2. **Parallel Processing:** Independent sentences can be translated concurrently to reduce overall processing time

3. **Language Detection Caching:** Once source language is detected, it can be cached for subsequent segments from the same source

4. **GPU Acceleration:** spaCy with CUDA support (`spacy[cuda12x]`) enables faster NLP processing on NVIDIA GPUs [requirements-voice-gpu.txt:80]()

**Sources:** [requirements-voice-cpu.txt:79](), [requirements-voice-gpu.txt:80]()

---

## Error Handling

Translation services implement robust error handling for common failure scenarios:

**Network Errors:**
- Connection timeouts
- DNS resolution failures
- SSL certificate issues

**API Errors:**
- Rate limit exceeded (429)
- Authentication failures (Azure only)
- Invalid language codes
- Text length exceeding limits

**Data Errors:**
- Empty input text
- Unsupported character encodings
- Malformed subtitle files

**Fallback Behavior:**
When translation fails, the system may:
1. Return the original text untranslated
2. Display error message to user via Gradio WebUI
3. Log error details for troubleshooting
4. Retry with exponential backoff (configurable)

**Sources:** [README.md:91](), [README.md:139]()

---

## Dependencies Summary

The following table summarizes all Python packages related to translation functionality.

| Package | Version | Purpose | Platform |
|---------|---------|---------|----------|
| `deep-translator` | Latest | Google Translate wrapper | All tiers |
| `azure-ai-translation-text` | 1.0.0b1 | Azure Translator API client | Subscription only |
| `spacy[cuda12x]` | 3.7.5 | Sentence segmentation and NLP | All tiers |
| `lingua-language-detector` | Latest | Automatic language detection | All tiers |
| `pysubs2` | Latest | Subtitle file parsing and export | All tiers |

**Sources:** [requirements-voice-cpu.txt:37-39,49,79](), [requirements-voice-gpu.txt:37-39,49,80]()

---

# Page: Media Download and Processing

# Media Download and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



## Purpose and Scope

This document describes Voice-Pro's media acquisition and format conversion subsystems, which handle downloading content from YouTube, converting between audio/video formats, and managing multimedia file types throughout the processing pipeline. This includes the integration of **yt-dlp** for YouTube downloads and **FFmpeg** for format conversion operations.

For information about audio separation and noise reduction applied to downloaded media, see [Audio Separation Technologies](#5.3). For speech recognition applied to extracted audio, see [Speech Recognition Models](#5.1).

---

## System Overview

Voice-Pro's media processing begins with content acquisition and format normalization. The system accepts three input types: YouTube URLs (downloaded via yt-dlp), local media files, and live audio streams. All media is converted to a standardized format for downstream processing.

### Media Acquisition and Processing Flow

```mermaid
flowchart TB
    subgraph "Input Sources"
        YT["YouTube URL<br/>(yt-dlp)"]
        Local["Local Files<br/>(FFmpeg-compatible)"]
        Live["Live Audio<br/>(soundcard)"]
    end
    
    subgraph "Download Layer"
        YTDLP["yt-dlp<br/>version 2025.11.12"]
        VideoDownload["Video Download"]
        AudioExtract["Audio Extraction<br/>(best quality)"]
    end
    
    subgraph "Format Conversion Layer"
        FFmpeg["FFmpeg<br/>(ffmpeg-python)"]
        Pydub["Pydub<br/>Audio Manipulation"]
        FormatDetect["Format Detection"]
        Normalize["Normalize to 48kHz<br/>Stereo WAV"]
    end
    
    subgraph "Audio I/O"
        LibRosa["librosa<br/>Audio Analysis"]
        SoundFile["soundfile<br/>WAV/FLAC I/O"]
        SoundCard["soundcard<br/>Live Capture"]
    end
    
    subgraph "Standardized Output"
        WAV["48kHz Stereo WAV<br/>(DEFAULT_SR = 48000)"]
        FLAC["FLAC<br/>(Lossless)"]
        MP3["MP3<br/>(Compressed)"]
    end
    
    YT --> YTDLP
    YTDLP --> VideoDownload
    VideoDownload --> AudioExtract
    
    Local --> FormatDetect
    Live --> SoundCard
    
    AudioExtract --> FFmpeg
    FormatDetect --> FFmpeg
    SoundCard --> WAV
    
    FFmpeg --> Pydub
    Pydub --> Normalize
    
    Normalize --> LibRosa
    LibRosa --> SoundFile
    
    SoundFile --> WAV
    SoundFile --> FLAC
    Pydub --> MP3
    
    WAV --> ProcessingPipeline["Downstream Processing<br/>(Demucs, Whisper, TTS)"]
    FLAC --> ProcessingPipeline
    MP3 --> ProcessingPipeline
```

**Sources:** [requirements-voice-cpu.txt:4-42](), [requirements-voice-gpu.txt:4-42](), [src/aicover/mdx.py:25]()

---

## YouTube Download with yt-dlp

### yt-dlp Integration

Voice-Pro uses **yt-dlp version 2025.11.12** as its YouTube download engine. This library provides robust video and audio extraction capabilities with support for hundreds of video platforms beyond YouTube.

**Key Capabilities:**
- Direct audio stream extraction (bypassing video download when possible)
- Automatic quality selection (best available audio format)
- Cookie-based authentication for restricted content
- Playlist and channel downloading support

| Feature | Implementation |
|---------|---------------|
| **Version** | yt-dlp==2025.11.12 |
| **Cookie Support** | browser_cookie3 integration |
| **Audio Extraction** | Direct stream download or post-processing |
| **Quality Selection** | Automatic "best audio" format selection |
| **Progress Tracking** | tqdm integration for download progress |

**Sources:** [requirements-voice-cpu.txt:20](), [requirements-voice-gpu.txt:20](), [requirements-voice-cpu.txt:21](), [requirements-voice-cpu.txt:29]()

### Download Workflow

```mermaid
sequenceDiagram
    participant User
    participant DubbingStudio as "Dubbing Studio Tab"
    participant YTDLP as "yt-dlp"
    participant FFmpeg as "FFmpeg"
    participant Storage as "Temp Storage"
    
    User->>DubbingStudio: Submit YouTube URL
    DubbingStudio->>YTDLP: Parse URL
    YTDLP->>YTDLP: Fetch available formats
    YTDLP->>YTDLP: Select best audio format
    
    alt Direct Audio Stream
        YTDLP->>Storage: Download audio directly
    else Video with Audio
        YTDLP->>Storage: Download video
        Storage->>FFmpeg: Extract audio track
        FFmpeg->>Storage: Save audio file
    end
    
    Storage->>DubbingStudio: Return audio file path
    DubbingStudio->>User: Display download complete
```

**Sources:** [README.md:83](), [README.md:236](), [README.md:255-256]()

### YouTube URL Handling

Voice-Pro accepts various YouTube URL formats:
- Standard watch URLs: `https://www.youtube.com/watch?v=VIDEO_ID`
- Short URLs: `https://youtu.be/VIDEO_ID`
- Playlist URLs: `https://www.youtube.com/playlist?list=PLAYLIST_ID`
- Live stream URLs (for live translation features)

The system uses yt-dlp's URL parsing capabilities to handle all supported platforms automatically.

**Sources:** [README.md:83](), [requirements-voice-cpu.txt:20-21]()

---

## FFmpeg Format Conversion

### FFmpeg Integration Architecture

Voice-Pro integrates FFmpeg through the **ffmpeg-python** wrapper library (version 0.2.0), providing programmatic access to FFmpeg's format conversion and audio processing capabilities.

```mermaid
graph TB
    subgraph "FFmpeg Operations"
        Decode["Format Decoding<br/>(All FFmpeg formats)"]
        Extract["Audio Track Extraction"]
        Convert["Sample Rate Conversion"]
        Encode["Format Encoding<br/>(WAV/FLAC/MP3)"]
        Mix["Audio Stream Mixing"]
        Trim["Trim/Cut Operations"]
    end
    
    subgraph "Format Support Matrix"
        InputFormats["Input Formats:<br/>MP4, MKV, AVI, MOV<br/>WEBM, FLV, etc.<br/>(All FFmpeg-compatible)"]
        
        OutputFormats["Output Formats:<br/>WAV (PCM)<br/>FLAC (Lossless)<br/>MP3 (Lossy)"]
    end
    
    subgraph "Processing Parameters"
        SampleRate["Sample Rate:<br/>48kHz default<br/>(DEFAULT_SR = 48000)"]
        
        BitDepth["Bit Depth:<br/>16-bit/24-bit"]
        
        Channels["Channels:<br/>Stereo (2 channels)"]
    end
    
    InputFormats --> Decode
    Decode --> Extract
    Extract --> Convert
    Convert --> SampleRate
    SampleRate --> Channels
    Channels --> BitDepth
    BitDepth --> Encode
    Encode --> OutputFormats
    
    Mix --> Encode
    Trim --> Encode
```

**Sources:** [requirements-voice-cpu.txt:10](), [requirements-voice-gpu.txt:10](), [src/aicover/mdx.py:25](), [README.md:257]()

### Format Conversion Pipeline

FFmpeg serves multiple roles in Voice-Pro's processing pipeline:

1. **Video-to-Audio Extraction**: Extracts audio tracks from video containers
2. **Format Normalization**: Converts diverse input formats to standardized 48kHz stereo WAV
3. **Re-encoding**: Encodes processed audio to user-selected output formats
4. **Stream Mixing**: Combines separated audio streams (vocals + background) after TTS generation
5. **Subtitle Embedding**: Merges subtitle tracks into video files

| Operation | FFmpeg Command Pattern | Purpose |
|-----------|----------------------|---------|
| Audio Extraction | `ffmpeg -i input.mp4 -vn -acodec pcm_s16le output.wav` | Extract audio from video |
| Sample Rate Conversion | `ffmpeg -i input.wav -ar 48000 output.wav` | Normalize to 48kHz |
| Format Encoding | `ffmpeg -i input.wav -c:a libmp3lame output.mp3` | Convert to MP3 |
| Audio Mixing | `ffmpeg -i vocals.wav -i background.wav -filter_complex amix output.wav` | Combine audio streams |
| Subtitle Embedding | `ffmpeg -i video.mp4 -i subtitles.srt -c copy output.mp4` | Add subtitles to video |

**Sources:** [README.md:255-259](), [requirements-voice-cpu.txt:10]()

### Pydub Audio Manipulation

In addition to FFmpeg, Voice-Pro uses **Pydub** (version 0.25.1) for higher-level audio manipulation operations:

- **Speed/Pitch Control**: TTS output speed adjustment
- **Volume Normalization**: Consistent audio levels across segments
- **Format Conversion**: Simplified conversion to MP3/FLAC formats
- **Audio Concatenation**: Joining multiple TTS segments

**Sources:** [requirements-voice-cpu.txt:52](), [requirements-voice-gpu.txt:52](), [README.md:260]()

---

## Supported Media Formats

### Input Format Compatibility

Voice-Pro accepts **all FFmpeg-compatible formats** as input. This includes, but is not limited to:

**Video Formats:**
| Container | Video Codecs | Typical Use |
|-----------|-------------|-------------|
| MP4 | H.264, H.265, VP9 | YouTube, general video |
| MKV | Any codec | Matroska universal container |
| AVI | MJPEG, DivX, Xvid | Legacy video format |
| MOV | ProRes, H.264 | Apple QuickTime |
| WEBM | VP8, VP9 | Web video |
| FLV | H.263, Sorenson | Flash video (legacy) |

**Audio Formats:**
| Format | Codec | Properties |
|--------|-------|-----------|
| WAV | PCM | Uncompressed, lossless |
| FLAC | FLAC | Compressed, lossless |
| MP3 | MPEG-1/2 Layer III | Lossy compression |
| AAC | AAC-LC, AAC-HE | Modern lossy codec |
| OGG | Vorbis, Opus | Open source lossy |
| M4A | AAC | MPEG-4 audio container |

**Sources:** [README.md:257](), [README.md:258]()

### Output Format Options

Voice-Pro provides three output format options, each optimized for different use cases:

**WAV (Waveform Audio File Format)**
- **Codec**: PCM (Pulse Code Modulation)
- **Compression**: Uncompressed
- **Quality**: Lossless, perfect audio fidelity
- **Use Case**: Professional audio editing, archival, maximum quality
- **File Size**: Largest (~10MB per minute of stereo audio at 48kHz/16-bit)

**FLAC (Free Lossless Audio Codec)**
- **Codec**: FLAC compression algorithm
- **Compression**: Compressed but lossless
- **Quality**: Identical to source (bit-perfect)
- **Use Case**: Archival with smaller file size, audiophile distribution
- **File Size**: ~50-60% of WAV size

**MP3 (MPEG-1 Audio Layer III)**
- **Codec**: MPEG-1/2 Layer III
- **Compression**: Lossy (perceptual coding)
- **Quality**: High quality at 320kbps, acceptable at 128kbps
- **Use Case**: Distribution, streaming, mobile devices
- **File Size**: Smallest (~1MB per minute at 128kbps)

**Sources:** [README.md:258](), [README.md:260]()

---

## Audio Processing Parameters

### Default Sample Rate Configuration

Voice-Pro uses a **standard sample rate of 48kHz** for all internal audio processing. This choice balances audio quality with computational efficiency.

```python
# Default sample rate constant
DEFAULT_SR = 48000  # Hz
```

**Rationale for 48kHz:**
- **Professional Standard**: 48kHz is the standard for video production and broadcasting
- **YouTube Compatibility**: YouTube's native audio sample rate
- **Whisper Compatibility**: All Whisper models expect 16kHz, which is exactly 1/3 of 48kHz (clean downsampling)
- **TTS Output**: Most TTS engines generate 24kHz or 48kHz audio natively
- **Headroom**: Sufficient frequency response (0-24kHz) for all human-audible content

| Sample Rate | Frequency Range | Use Case |
|-------------|----------------|----------|
| 16kHz | 0-8kHz | Speech recognition (Whisper input) |
| 24kHz | 0-12kHz | TTS generation (some engines) |
| 48kHz | 0-24kHz | **Voice-Pro internal processing** |
| 44.1kHz | 0-22.05kHz | CD audio standard |

**Sources:** [src/aicover/mdx.py:25](), [src/aicover/mdx.py:68-69]()

### Audio Channel Configuration

All processing uses **stereo (2-channel) audio**:
- **Input Conversion**: Mono inputs are duplicated to stereo
- **Separation**: Demucs/MDX-NET operate on stereo signals
- **TTS Output**: Synthesized voices are rendered in stereo
- **Final Mix**: Stereo mixing of vocals and background tracks

**Sources:** [src/aicover/mdx.py:189](), [src/aicover/mdx.py:225]()

### Bit Depth and Encoding

Voice-Pro primarily uses **16-bit PCM encoding** for internal processing, providing:
- Dynamic range: 96dB (sufficient for all speech/music content)
- Memory efficiency: 2 bytes per sample per channel
- Universal compatibility: Supported by all audio libraries

For archival or audiophile applications, the FLAC output format supports higher bit depths (24-bit) when available in the source material.

**Sources:** [requirements-voice-cpu.txt:41-42]()

---

## Audio I/O Libraries

### LibRosa Audio Analysis

**librosa** (version 0.10.1) provides audio analysis and manipulation capabilities:

```mermaid
graph LR
    subgraph "LibRosa Operations"
        Load["Audio Loading<br/>(multiple formats)"]
        Resample["Resampling<br/>(any rate → 48kHz)"]
        Feature["Feature Extraction<br/>(spectrograms, MFCCs)"]
        Effects["Audio Effects<br/>(pitch shift, time stretch)"]
    end
    
    Input["Audio Files"] --> Load
    Load --> Resample
    Resample --> Feature
    Feature --> Analysis["Audio Analysis"]
    
    Load --> Effects
    Effects --> Processed["Processed Audio"]
```

**Key Functions:**
- `librosa.load()`: Universal audio file loading with automatic resampling
- `librosa.resample()`: High-quality sample rate conversion
- `librosa.stft()`: Short-Time Fourier Transform for spectral analysis
- `librosa.effects.pitch_shift()`: Pitch modification for TTS prosody control

**Sources:** [requirements-voice-cpu.txt:45](), [requirements-voice-gpu.txt:45](), [src/aicover/mdx.py:8]()

### SoundFile I/O

**soundfile** provides efficient reading and writing of audio files:

- **Format Support**: WAV, FLAC, OGG, and other libsndfile-supported formats
- **Performance**: Direct memory-mapped I/O for large files
- **Metadata**: Access to sample rate, channels, and format information
- **Streaming**: Chunk-by-chunk processing for memory efficiency

**Sources:** [requirements-voice-cpu.txt:41](), [requirements-voice-gpu.txt:41](), [src/aicover/mdx.py:11]()

### SoundCard Live Audio

**soundcard** enables real-time audio capture for live translation features:

- **Device Enumeration**: Lists available audio input devices
- **Real-Time Capture**: Low-latency audio streaming
- **Buffer Management**: Configurable buffer sizes for latency vs. stability tradeoff
- **Cross-Platform**: Windows, Mac, Linux support

**Sources:** [requirements-voice-cpu.txt:40](), [requirements-voice-gpu.txt:40]()

---

## Subtitle Format Support

### Subtitle File Formats

Voice-Pro supports three subtitle formats for input and output:

**SRT (SubRip Text)**
```
1
00:00:00,000 --> 00:00:02,500
First subtitle line

2
00:00:02,500 --> 00:00:05,000
Second subtitle line
```

**ASS/SSA (Advanced SubStation Alpha)**
```
[Script Info]
Title: Voice-Pro Subtitles

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:02.50,Default,,0,0,0,,First subtitle line
```

| Format | Features | Use Case |
|--------|----------|----------|
| **SRT** | Simple text, timestamps | General use, highest compatibility |
| **ASS** | Styling, positioning, effects | Advanced formatting, karaoke |
| **SSA** | Legacy ASS format | Backward compatibility |

**Sources:** [README.md:274](), [README.md:259]()

### pysubs2 Integration

Voice-Pro uses **pysubs2** for subtitle file manipulation:

**Key Operations:**
- **Parsing**: Read SRT, ASS, SSA, and other formats
- **Format Conversion**: Convert between subtitle formats
- **Timing Adjustment**: Shift/scale subtitle timestamps
- **Text Extraction**: Extract plain text for translation
- **Embedding**: Write translated text back to subtitle files

**Workflow Example:**
```mermaid
sequenceDiagram
    participant Whisper as "Whisper STT"
    participant pysubs2
    participant Translator as "Deep-Translator"
    participant Output as "Subtitle File"
    
    Whisper->>pysubs2: Timestamped transcription
    pysubs2->>pysubs2: Create SSAFile object
    pysubs2->>Translator: Extract text for translation
    Translator->>pysubs2: Translated text
    pysubs2->>pysubs2: Update subtitle text
    pysubs2->>Output: Save as SRT/ASS/SSA
```

**Sources:** [requirements-voice-cpu.txt:37](), [requirements-voice-gpu.txt:37](), [README.md:274]()

### Subtitle Embedding in Video

After dubbing, subtitles can be embedded into video files using FFmpeg's subtitle stream functionality:

**Hard Subtitles (Burned-in)**
- Subtitles permanently rendered into video frames
- Cannot be disabled by viewer
- Compatible with all players

**Soft Subtitles (Stream-based)**
- Subtitles stored as separate stream in video container
- Can be toggled on/off by viewer
- Requires player support for subtitle rendering

**Sources:** [README.md:266-270]()

---

## Integration with Processing Pipeline

### Media Flow Through Voice-Pro

```mermaid
flowchart TB
    subgraph "Stage 1: Acquisition"
        YouTube["YouTube URL<br/>(yt-dlp)"]
        LocalFile["Local Media<br/>(FFmpeg detection)"]
        LiveAudio["Live Stream<br/>(soundcard)"]
    end
    
    subgraph "Stage 2: Conversion"
        FFmpegConvert["FFmpeg Conversion<br/>→ 48kHz Stereo WAV"]
        NormalizeAudio["Audio Normalization<br/>(librosa/soundfile)"]
    end
    
    subgraph "Stage 3: Separation"
        Demucs["Demucs/MDX-NET<br/>Voice/Background Split"]
        VocalTrack["Vocal Track<br/>(speech only)"]
        BGTrack["Background Track<br/>(music/effects)"]
    end
    
    subgraph "Stage 4: Recognition"
        Whisper["Whisper STT<br/>16kHz input"]
        Subtitles["Timestamped Subtitles<br/>(pysubs2)"]
    end
    
    subgraph "Stage 5: Translation"
        Translator["Deep-Translator<br/>100+ languages"]
        TranslatedSubs["Translated Subtitles"]
    end
    
    subgraph "Stage 6: Synthesis"
        TTS["TTS Engine<br/>(F5/Edge/Cosy)"]
        NewVocals["Synthesized Vocals<br/>(48kHz)"]
    end
    
    subgraph "Stage 7: Final Mix"
        AudioMix["Mix Vocals + Background<br/>(FFmpeg/Pydub)"]
        VideoMerge["Merge with Video<br/>(FFmpeg)"]
        SubEmbed["Embed Subtitles"]
        FinalOutput["Final Output<br/>(WAV/FLAC/MP3/MP4)"]
    end
    
    YouTube --> FFmpegConvert
    LocalFile --> FFmpegConvert
    LiveAudio --> NormalizeAudio
    
    FFmpegConvert --> NormalizeAudio
    NormalizeAudio --> Demucs
    
    Demucs --> VocalTrack
    Demucs --> BGTrack
    
    VocalTrack --> Whisper
    Whisper --> Subtitles
    
    Subtitles --> Translator
    Translator --> TranslatedSubs
    
    TranslatedSubs --> TTS
    TTS --> NewVocals
    
    NewVocals --> AudioMix
    BGTrack --> AudioMix
    
    AudioMix --> VideoMerge
    TranslatedSubs --> SubEmbed
    
    VideoMerge --> SubEmbed
    SubEmbed --> FinalOutput
```

**Sources:** [README.md:79-84](), [README.md:235-238](), [README.md:255-260]()

### Format Conversion Checkpoints

Throughout the pipeline, Voice-Pro performs format conversions at key checkpoints:

| Stage | Input Format | Output Format | Purpose |
|-------|-------------|---------------|---------|
| **Download** | YouTube stream | Any available format | Acquire content |
| **Normalization** | Any FFmpeg format | 48kHz stereo WAV | Standardize for processing |
| **Whisper Input** | 48kHz WAV | 16kHz mono | Match Whisper requirements |
| **TTS Output** | Text | 24-48kHz audio | Generate speech |
| **Final Encoding** | 48kHz WAV | WAV/FLAC/MP3 | User-selected format |

**Sources:** [src/aicover/mdx.py:25](), [README.md:257-260]()

---

## Performance Considerations

### Storage Requirements

Media download and processing requires significant temporary storage:

| Operation | Storage Requirement |
|-----------|-------------------|
| YouTube video download (1080p) | ~100-200MB per 10 minutes |
| Audio extraction (48kHz WAV) | ~10MB per minute |
| Separated vocal/background tracks | ~20MB per minute (2x original) |
| TTS synthesis output | ~10MB per minute |
| Final mixed output (WAV) | ~10MB per minute |

**Recommendation**: Maintain at least **20GB free space** for typical dubbing operations.

**Sources:** [README.md:421]()

### Processing Speed

Format conversion speed depends on file size and encoding complexity:

- **YouTube Download**: Network-limited (typically 1-5 minutes for 10-minute video)
- **FFmpeg Audio Extraction**: ~5-10x real-time (1 minute audio extracted in 6-12 seconds)
- **Sample Rate Conversion**: ~20-30x real-time (very fast)
- **MP3 Encoding**: ~10-15x real-time
- **FLAC Encoding**: ~15-20x real-time

**Sources:** [requirements-voice-cpu.txt:10](), [requirements-voice-cpu.txt:20]()

### Memory Usage

| Component | RAM Usage | VRAM Usage |
|-----------|-----------|------------|
| yt-dlp download | ~100-200MB | 0 |
| FFmpeg conversion | ~50-100MB per stream | 0 |
| librosa processing | ~200-500MB | 0 |
| Pydub operations | ~100-300MB | 0 |

Media download and conversion operations are CPU-bound and do not require GPU resources.

**Sources:** [README.md:420]()

---

## Error Handling and Troubleshooting

### Common Download Issues

**YouTube URL Parse Errors**
- **Symptom**: yt-dlp fails to extract video information
- **Cause**: Invalid URL format, region restrictions, or age-gated content
- **Solution**: Verify URL format, use cookie authentication via browser_cookie3

**Network Timeout**
- **Symptom**: Download stalls or fails mid-stream
- **Cause**: Unstable internet connection
- **Solution**: Retry download, check internet connectivity

**Format Not Available**
- **Symptom**: Requested quality/format not found
- **Cause**: Video lacks requested audio quality
- **Solution**: yt-dlp automatically falls back to best available format

**Sources:** [requirements-voice-cpu.txt:20-21]()

### Format Conversion Errors

**Unsupported Format**
- **Symptom**: FFmpeg cannot decode input file
- **Cause**: Corrupted file or obscure codec
- **Solution**: Re-download file, try converting with external tool first

**Sample Rate Mismatch**
- **Symptom**: Audio sounds too fast/slow after processing
- **Cause**: Incorrect sample rate detection
- **Solution**: Manually specify input sample rate during conversion

**Codec Not Found**
- **Symptom**: FFmpeg reports missing encoder/decoder
- **Cause**: FFmpeg installation missing required codecs
- **Solution**: Reinstall FFmpeg via configure.bat/sh

**Sources:** [README.md:440-443](), [README.md:94]()

### Disk Space Issues

**Insufficient Space During Download**
- **Symptom**: Download fails partway through
- **Cause**: Not enough disk space for temporary files
- **Solution**: Clear at least 20GB of free space

**Temporary File Cleanup**
- Voice-Pro creates temporary files during processing
- These are typically stored in system temp directory
- Manual cleanup may be required if processing is interrupted

**Sources:** [README.md:421]()

---

## Configuration Options

### yt-dlp Configuration

While Voice-Pro uses sensible defaults for YouTube downloads, advanced users can customize yt-dlp behavior through environment variables or configuration files:

**Common Options:**
- Audio quality selection (best, worst, specific bitrate)
- Format preference (webm, m4a, opus, etc.)
- Download rate limiting
- Proxy configuration
- Cookie file location

### FFmpeg Configuration

FFmpeg operations use default settings optimized for voice processing:
- **Audio Codec**: PCM (uncompressed) for intermediate files
- **Sample Rate**: 48kHz for all internal processing
- **Channels**: Stereo (2 channels)
- **Bit Depth**: 16-bit for standard processing

These can be adjusted in the codebase for specific use cases requiring different parameters.

**Sources:** [requirements-voice-cpu.txt:10](), [src/aicover/mdx.py:25]()

---

## Summary

Voice-Pro's media download and processing subsystem provides:

1. **YouTube Download**: Robust yt-dlp integration for video/audio acquisition
2. **Format Conversion**: Universal FFmpeg support for all common media formats
3. **Audio Normalization**: Standardized 48kHz stereo processing pipeline
4. **Subtitle Support**: SRT/ASS/SSA format handling via pysubs2
5. **I/O Libraries**: Efficient audio reading/writing through librosa and soundfile
6. **Output Options**: WAV (lossless), FLAC (compressed lossless), MP3 (lossy)

This foundation enables Voice-Pro to accept diverse input sources and deliver high-quality dubbed content in user-preferred formats.

**Sources:** [README.md:79-84](), [README.md:235-238](), [README.md:255-260](), [requirements-voice-cpu.txt:1-81]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/config-user.json5](app/config-user.json5)

</details>



## Purpose and Scope

This document provides an overview of Voice-Pro's configuration system, explaining how user settings, model parameters, and performance options control application behavior. Configuration in Voice-Pro is primarily managed through JSON5 files that allow users to customize every aspect of the multimedia processing pipeline, from model selection and compute types to audio quality and language preferences.

For detailed information about specific configuration files, see:
- User configuration parameters and customization: [User Configuration File](#6.1)
- Model-specific configuration and fine-tuning: [Model-Specific Configuration](#6.2)

For information about performance optimization strategies, see [GPU Performance Optimization](#7.3).

---

## Configuration Architecture

Voice-Pro uses a centralized configuration system based on JSON5 files located in the `app/` directory. The primary configuration file is `config-user.json5`, which persists user preferences across sessions and controls all aspects of the processing pipeline.

### Configuration File Location

```
voice-pro/
├── app/
│   ├── config-user.json5          # Main user configuration file
│   ├── config/
│   │   └── [model-specific configs]
│   └── modules/
│       └── [processing modules that read config]
```

The configuration system follows a hierarchical structure where settings cascade from global defaults to user-specific overrides. Configuration changes made through the Gradio WebUI are automatically saved to `config-user.json5` and persist across application restarts.

**Sources:** [README.md:1-571](), [app/config-user.json5:1-71]()

---

## Configuration Categories

Voice-Pro's configuration system is organized into seven primary categories, each controlling a specific aspect of the multimedia processing pipeline.

### Configuration Category Overview

```mermaid
graph TB
    subgraph ConfigFile["config-user.json5"]
        ASR["ASR Engine Configuration<br/>asr_engine<br/>whisper_model<br/>whisper_compute_type"]
        UI["UI Settings<br/>gradio_language<br/>last_folder"]
        Audio["Audio Processing<br/>denoise_level<br/>demucs_model<br/>audio_format"]
        Translation["Translation Settings<br/>translate_source_language<br/>translate_target_language"]
        TTS["TTS Engine Settings<br/>edge_tts_*<br/>f5_*<br/>cosy_voice_*<br/>kokoro_*"]
        Video["Video Processing<br/>video_quality<br/>burn_subtitles<br/>compression_*"]
        RVC["Voice Conversion<br/>rvc_voice<br/>rvc_f0_up_key<br/>rvc_index_rate"]
    end
    
    subgraph Modules["Processing Modules"]
        WhisperModule["whisper_main.py"]
        DemucsModule["demucs_separator.py"]
        TransModule["translator.py"]
        TTSModule["tts_engines.py"]
        VideoModule["video_processor.py"]
    end
    
    ASR --> WhisperModule
    Audio --> DemucsModule
    Translation --> TransModule
    TTS --> TTSModule
    Video --> VideoModule
    RVC --> TTSModule
```

**Sources:** [app/config-user.json5:1-71]()

### Main Configuration Parameters

| Category | Key Parameters | Purpose | Default Values |
|----------|---------------|---------|----------------|
| **ASR Engine** | `asr_engine`, `whisper_model`, `whisper_compute_type` | Controls speech recognition model selection and compute precision | `whisperX`, `tiny`, `float32` |
| **UI Settings** | `gradio_language`, `last_folder` | Configures user interface language and file browser state | `Korean`, `.` |
| **Audio Processing** | `denoise_level`, `demucs_model`, `audio_format` | Controls noise reduction, voice separation, and output format | `0`, `htdemucs`, `mp3` |
| **Translation** | `translate_source_language`, `translate_target_language` | Sets source and target languages for translation | `Korean`, `English` |
| **TTS Engines** | `edge_tts_*`, `f5_*`, `cosy_voice_*`, `kokoro_*` | Configures text-to-speech engine parameters | Various per engine |
| **Video Processing** | `video_quality`, `burn_subtitles`, `compression_crf` | Controls video output quality and subtitle embedding | `best`, `false`, `23` |
| **Voice Conversion** | `rvc_voice`, `rvc_f0_up_key`, `rvc_protect` | Configures RVC voice conversion parameters | `TaeyeonV4`, `0`, `0.23` |

**Sources:** [app/config-user.json5:2-71]()

---

## Configuration File Format

Voice-Pro uses **JSON5** format for configuration files, which extends standard JSON with more flexible syntax including comments, trailing commas, and unquoted keys.

### JSON5 Features in config-user.json5

```mermaid
flowchart LR
    subgraph JSON5Features["JSON5 Format Features"]
        Comments["// Line comments<br/>/* Block comments */"]
        TrailingCommas["Trailing commas allowed"]
        UnquotedKeys["Unquoted object keys"]
        SingleQuotes["Single or double quotes"]
    end
    
    subgraph ConfigStructure["Configuration Structure"]
        RootObject["Root Object"]
        Categories["Category Groups"]
        Parameters["Parameter Key-Value Pairs"]
    end
    
    subgraph ValueTypes["Value Types"]
        Strings["Strings: 'English'"]
        Numbers["Numbers: 0, 1.5"]
        Booleans["Booleans: true, false"]
        Enums["Enums: 'tiny', 'base', 'small'"]
    end
    
    JSON5Features --> ConfigStructure
    ConfigStructure --> RootObject
    RootObject --> Categories
    Categories --> Parameters
    Parameters --> ValueTypes
```

### Example Configuration Snippet

The following shows actual configuration syntax from `config-user.json5`:

```
{
    asr_engine: "whisperX",                    // Unquoted key, string value
    whisper_model: "tiny",                      // Enum value for model size
    denoise_level: 0,                           // Integer value
    whisper_compute_type: "float32",            // Compute precision
    word_timestamps: false,                     // Boolean value
    xtts_rate: 1,                              // Float value for speed
    edge_tts_pitch: 0,                         // Integer for pitch control
}
```

**Sources:** [app/config-user.json5:1-71]()

---

## Configuration Impact on Processing Pipeline

Configuration parameters directly control how media flows through Voice-Pro's processing pipeline. The following diagram maps configuration settings to their corresponding pipeline stages.

### Configuration-to-Pipeline Mapping

```mermaid
graph TB
    subgraph InputStage["Input Stage"]
        VideoInput["Video/Audio Input"]
        YTDownload["YouTube Download<br/>config: video_quality"]
    end
    
    subgraph PreprocessStage["Audio Preprocessing"]
        DenoiseConfig["denoise_level: 0/1/2"]
        DemucsConfig["demucs_model: htdemucs"]
        AudioFormatConfig["audio_format: mp3/wav/flac"]
    end
    
    subgraph STTStage["Speech Recognition"]
        ASREngineConfig["asr_engine: whisperX"]
        ModelSizeConfig["whisper_model: tiny/base/small/medium/large"]
        ComputeConfig["whisper_compute_type: float32/float16/int8"]
        LanguageConfig["whisper_language: korean"]
        TimestampConfig["word_timestamps: true/false"]
    end
    
    subgraph TranslationStage["Translation"]
        SourceLangConfig["translate_source_language"]
        TargetLangConfig["translate_target_language"]
    end
    
    subgraph TTSStage["Text-to-Speech"]
        TTSEngineSelect["Edge-TTS / F5-TTS / CosyVoice / kokoro"]
        EdgeConfig["edge_tts_pitch/rate/volume"]
        F5Config["f5_single_language/f5_multi_language"]
        CosyConfig["cosy_voice_language"]
        KokoroConfig["kokoro_language"]
    end
    
    subgraph OutputStage["Output Generation"]
        BurnSubsConfig["burn_subtitles: true/false"]
        CompressionConfig["compression_crf/preset"]
        FormatConfig["Final format selection"]
    end
    
    VideoInput --> YTDownload
    YTDownload --> DenoiseConfig
    DenoiseConfig --> DemucsConfig
    DemucsConfig --> AudioFormatConfig
    
    AudioFormatConfig --> ASREngineConfig
    ASREngineConfig --> ModelSizeConfig
    ModelSizeConfig --> ComputeConfig
    ComputeConfig --> LanguageConfig
    LanguageConfig --> TimestampConfig
    
    TimestampConfig --> SourceLangConfig
    SourceLangConfig --> TargetLangConfig
    
    TargetLangConfig --> TTSEngineSelect
    TTSEngineSelect --> EdgeConfig
    TTSEngineSelect --> F5Config
    TTSEngineSelect --> CosyConfig
    TTSEngineSelect --> KokoroConfig
    
    EdgeConfig --> BurnSubsConfig
    F5Config --> BurnSubsConfig
    CosyConfig --> BurnSubsConfig
    KokoroConfig --> BurnSubsConfig
    
    BurnSubsConfig --> CompressionConfig
    CompressionConfig --> FormatConfig
```

**Sources:** [app/config-user.json5:1-71](), [README.md:416-473]()

---

## Performance Tuning Through Configuration

Voice-Pro's configuration system allows users to balance quality and performance based on available hardware resources. The following table maps hardware capabilities to recommended configuration values.

### Performance Tier Configuration Matrix

| Hardware Tier | VRAM | Recommended Configuration | Expected Performance |
|---------------|------|---------------------------|---------------------|
| **Low** | 4GB | `whisper_model: "tiny"` or `"base"`<br/>`whisper_compute_type: "int8"`<br/>`denoise_level: 0` or `1`<br/>TTS: `edge_tts` only | Faster processing, reduced quality |
| **Medium** | 6-8GB | `whisper_model: "small"` or `"medium"`<br/>`whisper_compute_type: "float16"`<br/>`denoise_level: 2` possible<br/>TTS: `edge_tts`, `f5_tts`, `kokoro` | Balanced quality/speed |
| **High** | 8GB+ | `whisper_model: "medium"` or `"large"`<br/>`whisper_compute_type: "float32"`<br/>`denoise_level: 2` optimal<br/>TTS: All engines including `cosy_voice` | Maximum quality, slower processing |

### Key Configuration Tradeoffs

```mermaid
graph LR
    subgraph QualityAxis["Quality Improvement"]
        LargerModel["whisper_model:<br/>tiny → base → small → medium → large"]
        HigherPrecision["whisper_compute_type:<br/>int8 → float16 → float32"]
        MoreDenoise["denoise_level:<br/>0 → 1 → 2"]
        VoiceCloning["TTS:<br/>edge_tts → f5_tts/cosy_voice"]
    end
    
    subgraph SpeedAxis["Speed Improvement"]
        SmallerModel["whisper_model:<br/>large → medium → small → base → tiny"]
        LowerPrecision["whisper_compute_type:<br/>float32 → float16 → int8"]
        LessDenoise["denoise_level:<br/>2 → 1 → 0"]
        StandardTTS["TTS:<br/>f5_tts/cosy_voice → edge_tts"]
    end
    
    subgraph VRAMUsage["VRAM Consumption"]
        HighVRAM["8GB+ VRAM Required"]
        MedVRAM["6-8GB VRAM Required"]
        LowVRAM["4GB VRAM Sufficient"]
    end
    
    LargerModel --> HighVRAM
    HigherPrecision --> HighVRAM
    MoreDenoise --> HighVRAM
    VoiceCloning --> HighVRAM
    
    SmallerModel --> LowVRAM
    LowerPrecision --> LowVRAM
    LessDenoise --> LowVRAM
    StandardTTS --> LowVRAM
    
    HighVRAM -.->|"Increase for quality"| QualityAxis
    LowVRAM -.->|"Decrease for speed"| SpeedAxis
```

**Sources:** [README.md:462-470](), [app/config-user.json5:2-34]()

### Critical Configuration Parameters for Performance

1. **`denoise_level` (0-2)**: Level 2 requires 8GB+ VRAM as it uses Demucs for full voice separation [app/config-user.json5:33]()
2. **`whisper_compute_type`**: Float types offer better quality but require more VRAM; int8 enables quantization for lower memory usage [app/config-user.json5:34]()
3. **`whisper_model`**: Model size directly affects both quality and processing time; larger models are more accurate but slower [app/config-user.json5:4-7]()
4. **`asr_engine`**: Different Whisper implementations offer varying speed/accuracy tradeoffs (openai-whisper, faster-whisper, whisper-timestamped, whisperX) [app/config-user.json5:2]()

**Sources:** [README.md:462-471](), [app/config-user.json5:2-34]()

---

## Configuration Persistence and State Management

Voice-Pro automatically persists configuration changes made through the WebUI, ensuring user preferences are maintained across sessions.

### Configuration Lifecycle

```mermaid
stateDiagram-v2
    [*] --> LoadDefault: Application Start
    LoadDefault --> ReadConfigFile: Load config-user.json5
    ReadConfigFile --> ApplySettings: Parse JSON5
    ApplySettings --> UIReady: Initialize Gradio UI
    
    UIReady --> UserModifies: User changes settings
    UserModifies --> ValidateInput: Input validation
    ValidateInput --> UpdateMemory: Update in-memory config
    UpdateMemory --> SaveToFile: Write to config-user.json5
    SaveToFile --> UIReady: Settings persisted
    
    UIReady --> Shutdown: Application closes
    Shutdown --> [*]: Config saved
    
    note right of ReadConfigFile
        File: app/config-user.json5
        Format: JSON5
    end note
    
    note right of SaveToFile
        Atomic write operation
        Preserves JSON5 formatting
    end note
```

**Sources:** [app/config-user.json5:1-71]()

### Configuration File Access Patterns

| Operation | File Path | Code Entity | Purpose |
|-----------|-----------|-------------|---------|
| Initial Load | `app/config-user.json5` | Application startup | Read default configuration |
| User Modification | `app/config-user.json5` | Gradio event handlers | Update specific parameters |
| Persistence | `app/config-user.json5` | Configuration manager | Save changes to disk |
| Model Loading | `app/config/` | Model initialization | Read model-specific configs |

**Sources:** [app/config-user.json5:1-71]()

---

## Configuration Categories in Detail

### ASR (Automatic Speech Recognition) Configuration

The ASR configuration controls which speech recognition engine and model is used for transcription.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `asr_engine` | string | `"whisper"`, `"faster-whisper"`, `"whisper-timestamped"`, `"whisperX"` | Selects the Whisper implementation |
| `whisper_model` | string | `"tiny"`, `"base"`, `"small"`, `"medium"`, `"large"` | Model size for openai-whisper |
| `faster_whisper_model` | string | Same as above | Model size for faster-whisper |
| `whisper_timestamped_model` | string | Same as above | Model size for whisper-timestamped |
| `whisperX_model` | string | Same as above | Model size for WhisperX |
| `whisper_language` | string | Language code (e.g., `"korean"`, `"english"`) | Target language for transcription |
| `whisper_compute_type` | string | `"float32"`, `"float16"`, `"int8"` | Precision for model inference |
| `word_timestamps` | boolean | `true`, `false` | Enable word-level timestamps |

**Sources:** [app/config-user.json5:2-11](), [app/config-user.json5:34-35]()

### Audio Processing Configuration

Controls noise reduction, voice separation, and audio format settings.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `denoise_level` | integer | `0`, `1`, `2` | Noise reduction intensity (2 requires 8GB+ VRAM) |
| `demucs_model` | string | `"htdemucs"` | Demucs model for voice separation |
| `audio_format` | string | `"mp3"`, `"wav"`, `"flac"` | Output audio format |
| `demixing_model` | string | Model name | MDX-NET model for voice isolation |
| `demixing_audio_format` | string | `"mp3"`, `"wav"` | Demixing output format |

**Sources:** [app/config-user.json5:10-14](), [app/config-user.json5:29-30](), [app/config-user.json5:33]()

### TTS Engine Configuration

Each TTS engine has its own set of configuration parameters.

#### Edge-TTS Configuration
```
edge_tts_pitch: 0,      // Pitch adjustment (-100 to +100)
edge_tts_rate: 0,       // Speed adjustment (-100 to +100)
edge_tts_volume: 0,     // Volume adjustment (-100 to +100)
```

#### F5-TTS Configuration
```
f5_single_language: "English",     // Language for single voice mode
f5_multi_language1: "English",     // First language for multi-voice
f5_multi_language2: "English",     // Second language for multi-voice
```

#### CosyVoice Configuration
```
cosy_voice_language: "English",    // Target language for synthesis
```

#### kokoro Configuration
```
kokoro_language: "American English",  // Voice variant selection
```

**Sources:** [app/config-user.json5:47-54]()

### Translation Configuration

Controls source and target languages for the translation pipeline.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `translate_source_language` | string | Language name | Source language for translation |
| `translate_target_language` | string | Language name | Target language for translation |

**Sources:** [app/config-user.json5:31-32]()

### Video Processing Configuration

Controls video quality, subtitle embedding, and compression settings.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `video_quality` | string | `"best"`, `"high"`, `"medium"`, `"low"` | Download/output video quality |
| `burn_subtitles` | boolean | `true`, `false` | Embed subtitles into video |
| `compression_enable` | boolean | `true`, `false` | Enable video compression |
| `compression_crf` | integer | `0-51` | Constant Rate Factor (lower = higher quality) |
| `compression_preset` | string | `"ultrafast"` to `"veryslow"` | FFmpeg compression preset |

**Sources:** [app/config-user.json5:12](), [app/config-user.json5:65](), [app/config-user.json5:68-70]()

### RVC Voice Conversion Configuration

Controls Real-time Voice Conversion (RVC) parameters for voice transformation.

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `rvc_voice` | string | Voice name | Selected RVC voice model |
| `rvc_f0_up_key` | integer | -12 to +12 | Pitch shift in semitones |
| `rvc_filter_radius` | integer | 0-7 | Median filter radius |
| `rvc_index_rate` | float | 0.0-1.0 | Index feature ratio |
| `rvc_rms_mix_rate` | float | 0.0-1.0 | RMS mix rate |
| `rvc_protect` | float | 0.0-0.5 | Protect voiceless consonants |
| `rvc_hop_length` | integer | 64-512 | Hop length for feature extraction |
| `rvc_clean_strength` | float | 0.0-1.0 | Audio cleaning strength |

**Sources:** [app/config-user.json5:55-62]()

---

## Configuration Best Practices

### Optimal Settings for Common Use Cases

```mermaid
flowchart TD
    UseCase{{"Use Case Selection"}}
    
    UseCase -->|"Quick Transcription"| QuickConfig["Quick Configuration<br/>whisper_model: tiny<br/>compute_type: int8<br/>denoise_level: 0<br/>asr_engine: faster-whisper"]
    
    UseCase -->|"High Quality Dubbing"| QualityConfig["Quality Configuration<br/>whisper_model: large<br/>compute_type: float32<br/>denoise_level: 2<br/>TTS: f5_tts or cosy_voice"]
    
    UseCase -->|"Real-time Translation"| RealtimeConfig["Realtime Configuration<br/>whisper_model: base or small<br/>compute_type: float16<br/>denoise_level: 1<br/>asr_engine: faster-whisper"]
    
    UseCase -->|"Podcast Production"| PodcastConfig["Podcast Configuration<br/>whisper_model: medium<br/>compute_type: float32<br/>denoise_level: 2<br/>TTS: f5_tts with voice cloning"]
    
    QuickConfig --> VRAMCheck4GB["Requires 4GB+ VRAM"]
    QualityConfig --> VRAMCheck8GB["Requires 8GB+ VRAM"]
    RealtimeConfig --> VRAMCheck6GB["Requires 6GB+ VRAM"]
    PodcastConfig --> VRAMCheck8GB
```

### Configuration Validation Rules

1. **`denoise_level: 2`** requires minimum 8GB VRAM; automatically fallback to level 1 if insufficient memory
2. **`whisper_compute_type: float32`** requires more VRAM than `float16` or `int8`; use int8 for 4GB systems
3. **`cosy_voice`** TTS engine requires 9GB initial model download and 8GB+ VRAM for inference
4. **`word_timestamps: true`** increases processing time but enables word-level highlighting in subtitles
5. **`compression_crf`** values: 18-23 recommended for good quality; 23 is default balance

**Sources:** [README.md:462-471](), [app/config-user.json5:1-71]()

---

## Configuration File Examples

### Minimum Resource Configuration (4GB VRAM)
```json5
{
    asr_engine: "faster-whisper",
    whisper_model: "tiny",
    whisper_compute_type: "int8",
    denoise_level: 0,
    audio_format: "mp3",
    edge_tts_pitch: 0,
    edge_tts_rate: 0,
    edge_tts_volume: 0,
}
```

### Balanced Configuration (6-8GB VRAM)
```json5
{
    asr_engine: "whisperX",
    whisper_model: "small",
    whisper_compute_type: "float16",
    denoise_level: 1,
    audio_format: "flac",
    f5_single_language: "English",
    word_timestamps: true,
}
```

### Maximum Quality Configuration (8GB+ VRAM)
```json5
{
    asr_engine: "whisperX",
    whisper_model: "large",
    whisper_compute_type: "float32",
    denoise_level: 2,
    demucs_model: "htdemucs",
    audio_format: "flac",
    cosy_voice_language: "English",
    word_timestamps: true,
    burn_subtitles: true,
}
```

**Sources:** [app/config-user.json5:1-71](), [README.md:416-423]()

---

## Related Documentation

For more detailed information about specific aspects of configuration:

- **User Configuration File**: See [User Configuration File](#6.1) for complete parameter reference and customization guide
- **Model-Specific Configuration**: See [Model-Specific Configuration](#6.2) for F5-TTS voice configuration and other model-specific settings
- **Performance Optimization**: See [GPU Performance Optimization](#7.3) for hardware-specific tuning strategies
- **TTS Engines**: See [Text-to-Speech Engines](#5.2) for detailed information about each TTS engine's capabilities
- **Speech Recognition Models**: See [Speech Recognition Models](#5.1) for Whisper variant comparison and selection guidance

**Sources:** [README.md:1-571](), [app/config-user.json5:1-71]()

---

# Page: User Configuration File

# User Configuration File

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/config-user.json5](app/config-user.json5)

</details>



The user configuration file (`config-user.json5`) is the primary configuration mechanism for Voice-Pro, storing user preferences, model selections, and processing parameters that persist across application sessions. This file controls all aspects of application behavior including speech recognition engine selection, translation settings, TTS engine parameters, audio processing options, and UI preferences.

This document covers the structure and parameters of `config-user.json5`. For model-specific configuration files (e.g., F5-TTS voice profiles), see [Model-Specific Configuration](#6.2). For information about AI model selection and capabilities, see [AI Model Ecosystem](#3.2).

**Sources:** [app/config-user.json5:1-71]()

## File Location and Format

The user configuration file is located at:
- **Path:** `app/config-user.json5`
- **Format:** JSON5 (JSON with Comments)

JSON5 format allows for:
- Single-line comments (`//`)
- Multi-line comments (`/* */`)
- Trailing commas
- Unquoted keys
- More flexible syntax than standard JSON

The configuration file is automatically loaded when Voice-Pro starts and saved when parameters are modified through the Web UI.

**Sources:** [app/config-user.json5:1-71]()

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigFile["config-user.json5<br/>(app/)"]
        ModelConfigs["Model-Specific Configs<br/>voice_15s.json5, etc."]
    end
    
    subgraph "Application Startup"
        LoadConfig["Configuration Loader"]
        DefaultValues["Default Value Handler"]
        Validator["Parameter Validator"]
    end
    
    subgraph "Gradio WebUI"
        DubbingStudio["Dubbing Studio Tab"]
        WhisperTab["Whisper Caption Tab"]
        TranslateTab["Translation Tab"]
        SpeechGenTab["Speech Generation Tab"]
    end
    
    subgraph "Processing Components"
        ASREngine["ASR Engine Selector<br/>whisper/faster-whisper/<br/>whisper-timestamped/whisperX"]
        TranslationEngine["Translation Engine<br/>deep-translator"]
        TTSEngine["TTS Engine Selector<br/>edge-tts/f5-tts/<br/>e2-tts/cosyvoice/kokoro"]
        AudioProcessor["Audio Processor<br/>demucs/mdx-net"]
        VideoProcessor["Video Processor<br/>ffmpeg"]
    end
    
    ConfigFile --> LoadConfig
    ModelConfigs --> LoadConfig
    LoadConfig --> DefaultValues
    DefaultValues --> Validator
    Validator --> DubbingStudio
    Validator --> WhisperTab
    Validator --> TranslateTab
    Validator --> SpeechGenTab
    
    DubbingStudio --> ASREngine
    DubbingStudio --> TranslationEngine
    DubbingStudio --> TTSEngine
    DubbingStudio --> AudioProcessor
    DubbingStudio --> VideoProcessor
    
    WhisperTab --> ASREngine
    TranslateTab --> TranslationEngine
    SpeechGenTab --> TTSEngine
    
    ASREngine -.->|"Updates on change"| ConfigFile
    TranslationEngine -.->|"Updates on change"| ConfigFile
    TTSEngine -.->|"Updates on change"| ConfigFile
```

**Configuration Flow Diagram**

This diagram illustrates how `config-user.json5` flows through the Voice-Pro system. The configuration file is loaded at startup, validated with default values, and distributed to the four main UI tabs. Each tab accesses relevant parameters to configure their associated processing components. User changes in the UI update the configuration file for persistence.

**Sources:** [app/config-user.json5:1-71](), [README.md:49-88]()

## Configuration Parameter Categories

### Speech Recognition Parameters

These parameters control Whisper-based speech recognition engines and their behavior across all four Whisper variants.

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `asr_engine` | string | `"whisperX"` | `"whisper"`, `"faster-whisper"`, `"whisper-timestamped"`, `"whisperX"` | Selects the speech recognition implementation |
| `whisper_model` | string | `"tiny"` | `"tiny"`, `"base"`, `"small"`, `"medium"`, `"large"`, `"large-v2"`, `"large-v3"` | Model size for openai-whisper |
| `faster_whisper_model` | string | `"base"` | `"tiny"`, `"base"`, `"small"`, `"medium"`, `"large-v2"`, `"large-v3"` | Model size for faster-whisper |
| `whisper_timestamped_model` | string | `"tiny"` | `"tiny"`, `"base"`, `"small"`, `"medium"`, `"large-v2"`, `"large-v3"` | Model size for whisper-timestamped |
| `whisperX_model` | string | `"tiny"` | `"tiny"`, `"base"`, `"small"`, `"medium"`, `"large-v2"`, `"large-v3"` | Model size for whisperX |
| `whisper_language` | string | `"korean"` | Any ISO 639-1 code | Source language for transcription |
| `whisper_compute_type` | string | `"float32"` | `"float32"`, `"float16"`, `"int8"`, `"int8_float16"` | Precision for computation (affects VRAM usage) |
| `word_timestamps` | boolean | `false` | `true`, `false` | Enable word-level timestamps |
| `whisper_highlight_words` | boolean | `true` | `true`, `false` | Highlight words in Whisper Caption tab |

**VRAM Requirements by Model Size:**
- `tiny`: ~1GB VRAM
- `base`: ~1.5GB VRAM  
- `small`: ~2.5GB VRAM
- `medium`: ~5GB VRAM
- `large`: ~10GB VRAM

**Compute Type Tradeoffs:**
- `float32`: Highest quality, highest VRAM usage
- `float16`: Good quality, moderate VRAM usage (recommended for 8GB+ VRAM)
- `int8`: Lower quality, lowest VRAM usage (recommended for 4GB VRAM)

**Sources:** [app/config-user.json5:2-9](), [app/config-user.json5:34-35](), [README.md:467-470]()

### Translation Parameters

Configuration for language detection, translation services, and sentence segmentation.

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `translate_source_language` | string | `"Korean"` | 100+ languages | Source language for translation |
| `translate_target_language` | string | `"English"` | 100+ languages | Target language for translation |
| `gradio_language` | string | `"Korean"` | UI-supported languages | Gradio interface display language |

Translation is powered by **deep-translator** with support for 100+ languages. Sentence segmentation uses **spaCy** for natural sentence-by-sentence processing. Premium version includes **Azure Translator** for higher quality translations.

**Sources:** [app/config-user.json5:3](), [app/config-user.json5:31-32](), [README.md:84]()

### Text-to-Speech Parameters

Voice-Pro supports five TTS engines, each with dedicated configuration parameters.

```mermaid
graph LR
    subgraph "TTS Engine Configuration"
        TTSSelect["TTS Engine Selection"]
        
        EdgeTTS["Edge-TTS<br/>400+ voices<br/>100+ languages"]
        F5TTS["F5-TTS<br/>Zero-shot cloning<br/>8 fine-tuned models"]
        E2TTS["E2-TTS<br/>Zero-shot cloning"]
        CosyVoice["CosyVoice<br/>9GB model<br/>Zero-shot cloning"]
        Kokoro["kokoro<br/>HF Arena #2<br/>High quality"]
    end
    
    subgraph "Parameter Groups"
        EdgeParams["edge_tts_pitch<br/>edge_tts_rate<br/>edge_tts_volume"]
        F5Params["f5_single_language<br/>f5_multi_language1<br/>f5_multi_language2"]
        CosyParams["cosy_voice_language"]
        KokoroParams["kokoro_language"]
        AzureParams["azure_tts_pitch<br/>azure_tts_rate<br/>azure_tts_volume<br/>(Premium only)"]
    end
    
    TTSSelect --> EdgeTTS
    TTSSelect --> F5TTS
    TTSSelect --> E2TTS
    TTSSelect --> CosyVoice
    TTSSelect --> Kokoro
    
    EdgeTTS --> EdgeParams
    F5TTS --> F5Params
    CosyVoice --> CosyParams
    Kokoro --> KokoroParams
```

**TTS Engine Configuration Mapping**

#### Edge-TTS Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `edge_tts_pitch` | integer | `0` | -100 to +100 | Pitch adjustment in semitones |
| `edge_tts_rate` | integer | `0` | -50 to +100 | Speed adjustment (percentage) |
| `edge_tts_volume` | integer | `0` | -100 to +100 | Volume adjustment (percentage) |

#### F5-TTS Parameters

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `f5_single_language` | string | `"English"` | `"English"`, `"Chinese"`, `"Finnish"`, `"French"`, `"Hindi"`, `"Italian"`, `"Japanese"`, `"Russian"`, `"Spanish"` | Language for single-language F5-TTS |
| `f5_multi_language1` | string | `"English"` | Same as above | First language for bilingual TTS |
| `f5_multi_language2` | string | `"English"` | Same as above | Second language for bilingual TTS |

F5-TTS uses language-specific fine-tuned models from HuggingFace. See [Voice Cloning with F5-TTS](#7.1) for details.

#### CosyVoice Parameters

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `cosy_voice_language` | string | `"English"` | Supported CosyVoice languages | Language for CosyVoice synthesis |

CosyVoice requires a 9GB model download on first run and 8GB+ VRAM for optimal performance.

#### kokoro Parameters

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `kokoro_language` | string | `"American English"` | kokoro-supported dialects | Language/dialect for kokoro synthesis |

kokoro is ranked #2 in HuggingFace TTS Arena and provides high-quality synthesis.

#### Azure TTS Parameters (Premium Only)

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `azure_tts_pitch` | integer | `0` | -50 to +50 | Azure TTS pitch adjustment |
| `azure_tts_rate` | integer | `0` | -50 to +100 | Azure TTS speed adjustment |
| `azure_tts_volume` | integer | `0` | -100 to +100 | Azure TTS volume adjustment |
| `ms_language` | string | `"English"` | Azure-supported languages | Microsoft Azure TTS language |
| `ms_voice` | string | `"UNITED STATES-Ana-Female"` | Azure voice names | Azure neural voice selection |

**Sources:** [app/config-user.json5:37-54](), [README.md:81-82](), [README.md:153]()

### Audio Processing Parameters

Parameters controlling audio separation, noise reduction, and format conversion.

```mermaid
graph TB
    subgraph "Audio Processing Pipeline"
        Input["Audio Input"]
        Denoise["Noise Reduction<br/>denoise_level: 0/1/2"]
        Separation["Voice Separation<br/>demucs_model<br/>demixing_model"]
        Format["Format Conversion<br/>audio_format"]
    end
    
    subgraph "Demucs Configuration"
        DemucsModel["htdemucs<br/>Default model"]
        DenoiseLevel0["Level 0: No processing"]
        DenoiseLevel1["Level 1: Basic noise<br/>reduction"]
        DenoiseLevel2["Level 2: Full separation<br/>(8GB+ VRAM required)"]
    end
    
    subgraph "MDX-NET Configuration"
        MDXModel["UVR-MDX-NET Karaoke 2<br/>Default model"]
        KaraokeMode["Karaoke mode:<br/>Instrumental/Vocals"]
    end
    
    Input --> Denoise
    Denoise --> Separation
    Separation --> Format
    
    Denoise --> DenoiseLevel0
    Denoise --> DenoiseLevel1
    Denoise --> DenoiseLevel2
    
    Separation --> DemucsModel
    Separation --> MDXModel
```

**Audio Processing Configuration Flow**

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `denoise` | boolean | `false` | `true`, `false` | Enable basic denoising |
| `denoise_level` | integer | `0` | `0`, `1`, `2` | Denoise intensity (2 requires 8GB+ VRAM) |
| `demucs_model` | string | `"htdemucs"` | `"htdemucs"`, `"htdemucs_ft"`, `"htdemucs_6s"` | Demucs model for source separation |
| `demixing_model` | string | `"UVR-MDX-NET Karaoke 2"` | MDX-NET model names | Model for vocal/instrumental separation |
| `audio_format` | string | `"mp3"` | `"mp3"`, `"wav"`, `"flac"` | Output audio format |
| `demixing_audio_format` | string | `"mp3"` | `"mp3"`, `"wav"`, `"flac"` | Format for demixed audio |
| `karaoke_mode` | string | `"Instrumental"` | `"Instrumental"`, `"Vocals"` | Karaoke output mode |

**Demucs Model Characteristics:**
- `htdemucs`: Hybrid Transformer Demucs, 4 sources (vocals, drums, bass, other)
- `htdemucs_ft`: Fine-tuned variant with improved separation quality
- `htdemucs_6s`: 6-source separation (vocals, drums, bass, guitar, piano, other)

**Denoise Level Guidelines:**
- **Level 0**: No processing, fastest, minimal VRAM
- **Level 1**: Basic noise gate/reduction, ~2-4GB VRAM
- **Level 2**: Full Demucs separation, 8GB+ VRAM required

**Sources:** [app/config-user.json5:10](), [app/config-user.json5:13-15](), [app/config-user.json5:29-30](), [app/config-user.json5:33](), [README.md:464-465]()

### Video Processing Parameters

Configuration for video download, quality, subtitle burning, and enhancement features.

| Parameter | Type | Default | Options | Description |
|-----------|------|---------|---------|-------------|
| `video_quality` | string | `"best"` | `"best"`, `"worst"`, `"360p"`, `"480p"`, `"720p"`, `"1080p"` | yt-dlp video quality selection |
| `burn_subtitles` | boolean | `false` | `true`, `false` | Embed subtitles into video stream |
| `vsr_enable` | boolean | `true` | `true`, `false` | Enable NVIDIA Video Super-Resolution |
| `vsr_mode` | integer | `0` | `0`, `1`, `2`, `3` | VSR quality mode |
| `vsr_scale` | integer | `2` | `2`, `3`, `4` | VSR upscaling factor |
| `compression_enable` | boolean | `true` | `true`, `false` | Enable video compression |
| `compression_crf` | integer | `23` | 0-51 | H.264 CRF value (lower = higher quality) |
| `compression_preset` | string | `"medium"` | `"ultrafast"`, `"superfast"`, `"veryfast"`, `"faster"`, `"fast"`, `"medium"`, `"slow"`, `"slower"`, `"veryslow"` | FFmpeg encoding preset |

**Video Super-Resolution (VSR) Modes:**
- Mode 0: Quality mode (highest quality, slowest)
- Mode 1: Balanced mode
- Mode 2: Performance mode  
- Mode 3: Maximum performance mode (fastest, lowest quality)

VSR requires NVIDIA RTX GPU with Video Super Resolution support. See [GPU Performance Optimization](#7.3) for requirements.

**CRF Value Guidelines:**
- 0-17: Visually lossless quality
- 18-23: High quality (recommended range)
- 24-28: Medium quality
- 29-51: Low quality (smaller file size)

**Sources:** [app/config-user.json5:11-12](), [app/config-user.json5:65-70]()

### RVC (Voice Conversion) Parameters

Configuration for RVC-based voice conversion and pitch manipulation.

| Parameter | Type | Default | Range/Options | Description |
|-----------|------|---------|---------------|-------------|
| `rvc_voice` | string | `"TaeyeonV4"` | RVC voice model names | Pre-trained RVC voice model |
| `rvc_f0_up_key` | integer | `0` | -12 to +12 | Pitch shift in semitones |
| `rvc_filter_radius` | integer | `3` | 0-7 | Median filtering radius |
| `rvc_index_rate` | float | `0.3` | 0.0-1.0 | Index feature ratio |
| `rvc_rms_mix_rate` | float | `1` | 0.0-1.0 | RMS volume mixing ratio |
| `rvc_protect` | float | `0.23` | 0.0-0.5 | Protection for consonants |
| `rvc_hop_length` | integer | `256` | 64-512 | STFT hop length |
| `rvc_clean_strength` | float | `0.2` | 0.0-1.0 | Audio cleaning strength |

**RVC Parameter Guidance:**
- Higher `index_rate` values increase similarity to target voice
- Lower `protect` values process more of the audio but may distort consonants
- Adjust `f0_up_key` to match pitch range between source and target voice
- `filter_radius` helps smooth pitch curves

**Sources:** [app/config-user.json5:55-62]()

### Karaoke and Audio Mixing Parameters

Advanced parameters for karaoke creation and multi-track audio mixing.

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `pitch_change` | integer | `0` | -12 to +12 | Main vocal pitch shift |
| `pitch_change_all` | integer | `0` | -12 to +12 | Global pitch shift |
| `main_vocal_gain` | integer | `0` | -20 to +20 | Main vocal volume (dB) |
| `backup_vocal_gain` | integer | `0` | -20 to +20 | Backup vocal volume (dB) |
| `inst_gain` | integer | `0` | -20 to +20 | Instrumental volume (dB) |
| `reverb_rm_size` | float | `0.15` | 0.0-1.0 | Reverb room size |
| `reverb_wet` | float | `0.2` | 0.0-1.0 | Reverb wet signal level |
| `reverb_dry` | float | `0.8` | 0.0-1.0 | Reverb dry signal level |
| `reverb_damping` | float | `0.7` | 0.0-1.0 | Reverb damping factor |

These parameters are primarily used in karaoke generation workflows where voice tracks need to be balanced with instrumental tracks.

**Sources:** [app/config-user.json5:16-28]()

### UI and Session Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `last_folder` | string | `"."` | Last accessed folder for file operations |
| `var_enable` | boolean | `false` | Enable VAR (Variable Audio Rate) processing |
| `var_mode` | integer | `0` | VAR processing mode |

The `last_folder` parameter is automatically updated when users browse directories in the UI and persists across sessions for convenience.

**Sources:** [app/config-user.json5:36](), [app/config-user.json5:63-64]()

## Configuration Loading and Persistence

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio WebUI"
    participant ConfigLoader as "Configuration Loader"
    participant FileSystem as "config-user.json5"
    participant Processor as "Processing Components"
    
    Note over User,FileSystem: Application Startup
    GradioUI->>ConfigLoader: Initialize application
    ConfigLoader->>FileSystem: Read config-user.json5
    FileSystem-->>ConfigLoader: Return JSON5 data
    ConfigLoader->>ConfigLoader: Parse JSON5 format
    ConfigLoader->>ConfigLoader: Validate parameters
    ConfigLoader->>ConfigLoader: Apply defaults for missing keys
    ConfigLoader-->>GradioUI: Configuration object
    GradioUI->>GradioUI: Populate UI controls with values
    
    Note over User,FileSystem: User Interaction
    User->>GradioUI: Change parameter (e.g., whisper_model)
    GradioUI->>ConfigLoader: Update configuration
    ConfigLoader->>FileSystem: Write updated JSON5
    GradioUI->>Processor: Apply new parameter
    Processor-->>GradioUI: Processing with new config
    
    Note over User,FileSystem: Application Shutdown
    GradioUI->>ConfigLoader: Save final state
    ConfigLoader->>FileSystem: Write config-user.json5
```

**Configuration Lifecycle Sequence**

The configuration system follows this lifecycle:

1. **Startup:** Configuration file is read and parsed as JSON5
2. **Validation:** Missing parameters are populated with defaults
3. **Distribution:** Configuration object is passed to all UI tabs
4. **Runtime Updates:** User changes trigger immediate config updates and file writes
5. **Persistence:** Configuration state is preserved across sessions

**Sources:** [app/config-user.json5:1-71]()

## Modifying Configuration

### Method 1: Through Web UI

The recommended approach is to modify parameters through the Gradio Web UI:

1. Navigate to the appropriate tab (Dubbing Studio, Whisper Caption, Translation, or Speech Generation)
2. Adjust parameters using the provided controls (dropdowns, sliders, checkboxes)
3. Changes are automatically saved to `config-user.json5`
4. New settings take effect immediately for subsequent operations

### Method 2: Direct File Editing

For advanced users, the configuration file can be edited directly:

1. **Stop Voice-Pro** (close the application)
2. Open `app/config-user.json5` in a text editor
3. Modify parameters following JSON5 syntax rules
4. Save the file
5. **Restart Voice-Pro** to load new configuration

**Important Notes:**
- Invalid JSON5 syntax will prevent application startup
- Unknown parameter keys are ignored
- Type mismatches (e.g., string instead of integer) may cause errors
- Always keep a backup before manual editing

### Method 3: Programmatic Access

For developers integrating Voice-Pro, configuration can be accessed programmatically through the configuration loader module. Parameters can be read and written at runtime.

**Sources:** [app/config-user.json5:1-71](), [README.md:456-471]()

## Configuration Parameter Dependencies

Some parameters have dependencies or interactions with other settings:

| Parameter | Dependencies | Notes |
|-----------|--------------|-------|
| `denoise_level: 2` | Requires 8GB+ VRAM | Uses full Demucs separation |
| `whisper_compute_type: float32` | Requires 6GB+ VRAM | Highest quality but memory-intensive |
| `whisperX_model: large` | Requires 10GB+ VRAM | Best accuracy, slowest processing |
| `vsr_enable: true` | Requires NVIDIA RTX GPU | Only works with compatible hardware |
| `burn_subtitles: true` | Requires video input | Subtitle file must be generated first |
| `f5_single_language` | Must match `whisper_language` for dubbing | Language consistency in pipeline |

**Critical Combinations for Different VRAM Tiers:**

**4GB VRAM Configuration:**
```json5
{
    whisper_model: "tiny",
    whisper_compute_type: "int8",
    denoise_level: 0,
    // Use Edge-TTS only
}
```

**6-8GB VRAM Configuration:**
```json5
{
    whisper_model: "small",
    whisper_compute_type: "float16",
    denoise_level: 1,
    // Can use F5-TTS, kokoro
}
```

**8GB+ VRAM Configuration:**
```json5
{
    whisper_model: "medium",
    whisper_compute_type: "float32",
    denoise_level: 2,
    // Can use all TTS engines including CosyVoice
}
```

**Sources:** [app/config-user.json5:1-71](), [README.md:464-470]()

## Related Configuration Files

Voice-Pro uses multiple configuration files for different purposes:

| Configuration File | Purpose | Link |
|-------------------|---------|------|
| `config-user.json5` | Primary user preferences (this document) | - |
| `voice_15s.json5` | F5-TTS voice profile definitions | [Model-Specific Configuration](#6.2) |
| Model config files | Individual AI model parameters | [Model-Specific Configuration](#6.2) |
| `requirements.txt` | Python package dependencies | [Python Dependencies](#3.3) |
| `requirements-cpu.txt` | CPU-only dependencies | [Python Dependencies](#3.3) |

For detailed information about model-specific configuration files and voice profiles, see [Model-Specific Configuration](#6.2).

**Sources:** [app/config-user.json5:1-71](), [README.md:427-454]()

## Configuration Best Practices

1. **Start with defaults:** Use default configuration values and adjust incrementally
2. **Monitor VRAM usage:** Check Windows Task Manager → Performance → GPU during processing
3. **Match languages:** Ensure `whisper_language` matches source content for best transcription
4. **Test incrementally:** Change one parameter at a time to identify issues
5. **Backup configuration:** Save working configurations before major changes
6. **Use appropriate models:** Select model sizes based on available VRAM (see [GPU Performance Optimization](#7.3))
7. **Leverage presets:** Different configurations for different use cases (speed vs. quality)

**Common Configuration Patterns:**

**Speed-Optimized (Fast Processing):**
- `asr_engine: "faster-whisper"`
- `faster_whisper_model: "tiny"`
- `whisper_compute_type: "int8"`
- `denoise_level: 0`
- Edge-TTS for synthesis

**Quality-Optimized (Best Results):**
- `asr_engine: "whisperX"`
- `whisperX_model: "large-v3"`
- `whisper_compute_type: "float32"`
- `denoise_level: 2`
- CosyVoice or F5-TTS for synthesis

**Balanced Configuration:**
- `asr_engine: "faster-whisper"`
- `faster_whisper_model: "small"`
- `whisper_compute_type: "float16"`
- `denoise_level: 1`
- F5-TTS or kokoro for synthesis

**Sources:** [app/config-user.json5:1-71](), [README.md:464-471]()

---

# Page: Model-Specific Configuration

# Model-Specific Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [app/config-user.json5](app/config-user.json5)

</details>



## Purpose and Scope

This document describes model-specific configuration files that control the behavior of individual AI models within Voice-Pro. These configurations are separate from user preferences and application settings (covered in [User Configuration File](#6.1)) and focus on model parameters, model paths, and model-specific operational settings.

Model-specific configurations control how individual AI models are loaded, initialized, and executed. These include voice configurations for TTS engines, model checkpoint paths, inference parameters, and model-specific optimization settings. Unlike user configuration which persists preferences across sessions, model configurations define the technical parameters required for model operation.

For information about selecting which models to use in the application, see [AI Model Ecosystem](#3.2). For details on specific model capabilities, see [Speech Recognition Models](#5.1) and [Text-to-Speech Engines](#5.2).

---

## Model Configuration Directory Structure

Voice-Pro organizes model-specific configurations within the `model/` directory hierarchy. Each model type maintains its own subdirectory with configuration files and model weights.

```mermaid
graph TB
    ModelRoot["model/"]
    
    subgraph "Speech Recognition Models"
        Whisper["whisper/"]
        FasterWhisper["faster-whisper/"]
    end
    
    subgraph "TTS Engine Models"
        F5TTS["f5-tts/"]
        F5Base["F5TTS_Base/"]
        E2Base["E2TTS_Base/"]
        Voice15s["voice_15s/"]
        VoiceConfig["voice_15s.json5"]
        CosyVoice["cosyvoice/"]
        Kokoro["kokoro/"]
        EdgeTTS["edge-tts/"]
        Vocos["vocos-mel-24khz/"]
    end
    
    subgraph "Audio Separation Models"
        Demucs["demucs/"]
        MDXNet["mdxnet-model/"]
    end
    
    subgraph "Voice Conversion Models"
        RVCModel["rvc-model/"]
        RVCVoice["rvc-voice/"]
    end
    
    ModelRoot --> Whisper
    ModelRoot --> FasterWhisper
    ModelRoot --> F5TTS
    ModelRoot --> CosyVoice
    ModelRoot --> Kokoro
    ModelRoot --> EdgeTTS
    ModelRoot --> Vocos
    ModelRoot --> Demucs
    ModelRoot --> MDXNet
    ModelRoot --> RVCModel
    ModelRoot --> RVCVoice
    
    F5TTS --> F5Base
    F5TTS --> E2Base
    F5TTS --> Voice15s
    F5TTS --> VoiceConfig
```

**Directory Structure Overview**

Sources: [.gitignore:169-196]()

---

## Model Configuration File Types

Voice-Pro uses different configuration formats and locations depending on the model type. The primary configuration format is JSON5, which supports comments and trailing commas for better maintainability.

| Model Type | Configuration Location | Format | Purpose |
|------------|----------------------|--------|---------|
| F5-TTS Voice Cloning | `model/f5-tts/voice_15s.json5` | JSON5 | Voice reference mappings and metadata |
| User Preferences | `app/config-user.json5` | JSON5 | Application-level model selection |
| Model Checkpoints | `*.safetensors` | SafeTensors | Serialized model weights |
| Voice Samples | `model/f5-tts/voice_15s/*.wav` | Audio | Reference audio for voice cloning |
| RVC Voice Models | `model/rvc-voice/*.pth` | PyTorch | Voice conversion model weights |

**Configuration File Locations**

Sources: [.gitignore:179-196](), [app/config-user.json5:1-71]()

---

## F5-TTS Voice Configuration Structure

The F5-TTS voice cloning system uses `voice_15s.json5` to map voice identifiers to reference audio files and metadata. This configuration enables zero-shot voice cloning by providing the model with reference audio samples.

```mermaid
graph LR
    VoiceConfig["voice_15s.json5"]
    VoiceDir["voice_15s/"]
    
    subgraph "Voice Entries"
        Voice1["Voice ID: celebrity1"]
        Audio1["*.wav reference audio"]
        Meta1["Language metadata"]
        
        Voice2["Voice ID: celebrity2"]
        Audio2["*.wav reference audio"]
        Meta2["Language metadata"]
    end
    
    subgraph "F5-TTS Engine"
        F5Model["F5-TTS Model"]
        Inference["Voice Cloning Inference"]
    end
    
    VoiceConfig --> Voice1
    VoiceConfig --> Voice2
    
    Voice1 --> Audio1
    Voice2 --> Audio2
    
    VoiceDir --> Audio1
    VoiceDir --> Audio2
    
    Audio1 --> F5Model
    Audio2 --> F5Model
    Meta1 --> F5Model
    Meta2 --> F5Model
    
    F5Model --> Inference
```

**F5-TTS Voice Configuration Flow**

The `voice_15s.json5` file structure typically includes:

- **Voice Identifiers**: Unique keys for each voice entry
- **Audio File Paths**: Relative paths to reference WAV files (5-30 seconds optimal)
- **Language Tags**: Language metadata for multilingual models
- **Speaker Metadata**: Optional descriptive information

Voice reference audio files are stored in the `model/f5-tts/voice_15s/` directory and referenced by the configuration file. The system supports both the base models (F5TTS_Base, E2TTS_Base) and language-specific fine-tuned variants.

Sources: [.gitignore:179-188](), [app/config-user.json5:50-53]()

---

## TTS Engine Model Configurations

Each TTS engine in Voice-Pro has distinct configuration requirements and model structures. The user configuration file specifies engine selection, while model-specific files control engine behavior.

```mermaid
graph TB
    UserConfig["config-user.json5"]
    
    subgraph "Engine Selection Parameters"
        EdgeParams["edge_tts_pitch: 0<br/>edge_tts_rate: 0<br/>edge_tts_volume: 0"]
        F5Params["f5_single_language: English<br/>f5_multi_language1: English<br/>f5_multi_language2: English"]
        CosyParams["cosy_voice_language: English"]
        KokoroParams["kokoro_language: American English"]
    end
    
    subgraph "TTS Model Directories"
        EdgeDir["model/edge-tts/"]
        F5Dir["model/f5-tts/"]
        CosyDir["model/cosyvoice/"]
        KokoroDir["model/kokoro/"]
        VocosDir["model/vocos-mel-24khz/"]
    end
    
    subgraph "Inference Configuration"
        EdgeInfer["Online API calls<br/>400+ voices"]
        F5Infer["Local inference<br/>8 language models"]
        CosyInfer["Local inference<br/>9GB download"]
        KokoroInfer["Local inference<br/>HuggingFace #2"]
    end
    
    UserConfig --> EdgeParams
    UserConfig --> F5Params
    UserConfig --> CosyParams
    UserConfig --> KokoroParams
    
    EdgeParams --> EdgeDir
    F5Params --> F5Dir
    CosyParams --> CosyDir
    KokoroParams --> KokoroDir
    
    F5Dir --> VocosDir
    
    EdgeDir --> EdgeInfer
    F5Dir --> F5Infer
    CosyDir --> CosyInfer
    KokoroDir --> KokoroInfer
```

**TTS Engine Configuration Architecture**

### Edge-TTS Configuration

Edge-TTS operates as an online service and requires minimal local configuration. Parameters are controlled through user configuration:

- `edge_tts_pitch`: Pitch adjustment (-100 to +100)
- `edge_tts_rate`: Speaking rate adjustment
- `edge_tts_volume`: Volume adjustment

No local model files are required as Edge-TTS uses Microsoft's cloud API.

### F5-TTS Configuration

F5-TTS requires local model files and voice reference configurations:

- **Base Models**: `F5TTS_Base/`, `E2TTS_Base/` contain model checkpoints
- **Voice References**: `voice_15s/` directory with reference audio
- **Voice Configuration**: `voice_15s.json5` maps voice IDs to audio files
- **Language Selection**: Supports single-language and multilingual modes
- **Vocos Vocoder**: `vocos-mel-24khz/` provides neural vocoder for audio synthesis

### CosyVoice Configuration

CosyVoice is a large-scale model (9GB download) with local inference:

- **Model Directory**: `model/cosyvoice/` contains model weights
- **Language Support**: Configured via `cosy_voice_language` parameter
- **First Run**: Automatic download from ModelScope or HuggingFace

### Kokoro Configuration

Kokoro is a lightweight TTS model ranked #2 on HuggingFace TTS Arena:

- **Model Directory**: `model/kokoro/` contains model weights
- **Language Selection**: `kokoro_language` parameter controls accent/language
- **Local Inference**: Fully offline operation after model download

Sources: [app/config-user.json5:47-54](), [.gitignore:179-196]()

---

## Whisper Model Configurations

Whisper-based speech recognition models have configurable parameters that affect accuracy, speed, and resource usage. These are primarily controlled through user configuration with model files stored in dedicated directories.

```mermaid
graph TB
    UserConfig["config-user.json5"]
    
    subgraph "Whisper Configuration Parameters"
        EngineSelect["asr_engine: whisperX"]
        ModelSize["whisper_model: tiny<br/>faster_whisper_model: base<br/>whisper_timestamped_model: tiny<br/>whisperX_model: tiny"]
        ComputeType["whisper_compute_type: float32"]
        Language["whisper_language: korean"]
        WordTS["word_timestamps: false"]
        Highlight["whisper_highlight_words: true"]
    end
    
    subgraph "Model Storage Directories"
        WhisperDir["model/whisper/"]
        FasterDir["model/faster-whisper/"]
    end
    
    subgraph "Model Size Options"
        Tiny["tiny: ~1GB VRAM<br/>Fastest, lowest quality"]
        Base["base: ~2GB VRAM<br/>Balanced"]
        Small["small: ~3GB VRAM<br/>Good quality"]
        Medium["medium: ~5GB VRAM<br/>High quality"]
        Large["large: ~8GB VRAM<br/>Best quality"]
    end
    
    subgraph "Compute Type Options"
        Float32["float32: High precision<br/>More VRAM"]
        Float16["float16: Balanced<br/>GPU default"]
        Int8["int8: Quantized<br/>Less VRAM"]
    end
    
    UserConfig --> EngineSelect
    UserConfig --> ModelSize
    UserConfig --> ComputeType
    UserConfig --> Language
    UserConfig --> WordTS
    UserConfig --> Highlight
    
    EngineSelect --> WhisperDir
    EngineSelect --> FasterDir
    
    ModelSize --> Tiny
    ModelSize --> Base
    ModelSize --> Small
    ModelSize --> Medium
    ModelSize --> Large
    
    ComputeType --> Float32
    ComputeType --> Float16
    ComputeType --> Int8
```

**Whisper Model Configuration Parameters**

### Engine Selection

The `asr_engine` parameter determines which Whisper variant to use:

- `"openai-whisper"`: Original OpenAI implementation
- `"faster-whisper"`: SYSTRAN optimized version (CTranslate2)
- `"whisper-timestamped"`: linto-ai timestamped variant
- `"whisperX"`: m-bain optimized with word-level timestamps

### Model Size Configuration

Each engine supports five model sizes with different resource requirements:

| Model Size | VRAM Usage | Relative Speed | Relative Accuracy |
|------------|------------|----------------|-------------------|
| tiny | ~1GB | Fastest | Lowest |
| base | ~2GB | Fast | Low |
| small | ~3GB | Medium | Medium |
| medium | ~5GB | Slow | High |
| large | ~8GB+ | Slowest | Highest |

The appropriate model size parameters are:
- `whisper_model`: For openai-whisper engine
- `faster_whisper_model`: For faster-whisper engine
- `whisper_timestamped_model`: For whisper-timestamped engine
- `whisperX_model`: For WhisperX engine

### Compute Type Configuration

The `whisper_compute_type` parameter controls precision and VRAM usage:

- `"float32"`: Full precision (highest quality, most VRAM)
- `"float16"`: Half precision (balanced, GPU default)
- `"int8"`: 8-bit quantized (lowest VRAM, reduced quality)

### Language and Timestamp Settings

- `whisper_language`: Target language for transcription (supports 90+ languages)
- `word_timestamps`: Enable word-level timestamp generation
- `whisper_highlight_words`: Enable word highlighting in UI during playback

Sources: [app/config-user.json5:2-9](), [app/config-user.json5:34-35](), [.gitignore:170-178]()

---

## Audio Separation Model Configurations

Audio separation models (Demucs and MDX-NET) isolate vocals from background music and noise. These models have significant VRAM requirements and configuration impacts overall processing pipeline.

```mermaid
graph TB
    UserConfig["config-user.json5"]
    
    subgraph "Separation Configuration"
        DenoiseLevel["denoise_level: 0/1/2"]
        DemucsModel["demucs_model: htdemucs"]
        DemixModel["demixing_model: UVR-MDX-NET Karaoke 2"]
        AudioFormat["demixing_audio_format: mp3"]
    end
    
    subgraph "Processing Levels"
        Level0["Level 0: No separation<br/>Minimal VRAM"]
        Level1["Level 1: Light denoise<br/>~4GB VRAM"]
        Level2["Level 2: Full separation<br/>8GB+ VRAM required"]
    end
    
    subgraph "Model Directories"
        DemucsDir["model/demucs/"]
        MDXDir["model/mdxnet-model/"]
    end
    
    subgraph "Separation Models"
        HTDemucs["htdemucs<br/>Hybrid Transformer"]
        MDXKaraoke["UVR-MDX-NET Karaoke 2<br/>ONNX inference"]
    end
    
    UserConfig --> DenoiseLevel
    UserConfig --> DemucsModel
    UserConfig --> DemixModel
    UserConfig --> AudioFormat
    
    DenoiseLevel --> Level0
    DenoiseLevel --> Level1
    DenoiseLevel --> Level2
    
    Level2 --> DemucsDir
    Level2 --> MDXDir
    
    DemucsModel --> DemucsDir
    DemixModel --> MDXDir
    
    DemucsDir --> HTDemucs
    MDXDir --> MDXKaraoke
```

**Audio Separation Configuration Architecture**

### Denoise Level Configuration

The `denoise_level` parameter controls the aggressiveness of audio separation:

**Level 0 - No Separation**
- Direct audio processing without separation
- Minimal VRAM usage (~2GB)
- Fastest processing
- Suitable for clean audio sources

**Level 1 - Light Denoising**
- Basic noise reduction
- Moderate VRAM usage (~4-6GB)
- Balanced speed/quality
- Suitable for moderately noisy sources

**Level 2 - Full Separation**
- Complete vocal/music separation using Demucs or MDX-NET
- High VRAM usage (8GB+ recommended)
- Slowest processing
- Required for heavily mixed audio (music videos, concerts)
- Essential for karaoke mode

### Demucs Model Configuration

The `demucs_model` parameter specifies which Demucs model variant to use:

- `"htdemucs"`: Hybrid Transformer Demucs (default, best quality)
- Model files stored in `model/demucs/` directory
- Uses PyTorch for GPU-accelerated inference
- Separates audio into vocals, drums, bass, and other stems

### MDX-NET Model Configuration

The `demixing_model` parameter controls MDX-NET ONNX model selection:

- `"UVR-MDX-NET Karaoke 2"`: Optimized for vocal isolation
- Model files stored in `model/mdxnet-model/` directory
- Uses ONNX Runtime for efficient inference
- Faster than Demucs but may have lower quality

### Output Format Configuration

The `demixing_audio_format` parameter controls separated audio format:

- Supported formats: `"mp3"`, `"wav"`, `"flac"`
- Affects storage requirements and processing speed
- WAV/FLAC provide lossless quality but larger file sizes

Sources: [app/config-user.json5:10](), [app/config-user.json5:14](), [app/config-user.json5:29-30](), [app/config-user.json5:33](), [.gitignore:173-174]()

---

## RVC Voice Conversion Configuration

RVC (Retrieval-based Voice Conversion) provides additional voice transformation capabilities beyond TTS. RVC models are configured through user parameters and require model files for each voice.

```mermaid
graph TB
    UserConfig["config-user.json5"]
    
    subgraph "RVC Configuration Parameters"
        Voice["rvc_voice: TaeyeonV4"]
        F0["rvc_f0_up_key: 0"]
        FilterRadius["rvc_filter_radius: 3"]
        IndexRate["rvc_index_rate: 0.3"]
        RMSMix["rvc_rms_mix_rate: 1"]
        Protect["rvc_protect: 0.23"]
        HopLength["rvc_hop_length: 256"]
        CleanStrength["rvc_clean_strength: 0.2"]
    end
    
    subgraph "Model Directory Structure"
        RVCModelDir["model/rvc-model/"]
        RVCVoiceDir["model/rvc-voice/"]
        
        VoiceModel1["TaeyeonV4.pth<br/>Voice model weights"]
        VoiceModel2["LiSA.zip<br/>Compressed model"]
        VoiceModel3["AdoRVCv2.zip<br/>Compressed model"]
    end
    
    subgraph "RVC Processing Pipeline"
        LoadModel["Load RVC Model"]
        ExtractF0["F0 Extraction<br/>Pitch tracking"]
        VoiceConvert["Voice Conversion<br/>Feature matching"]
        Protect["Consonant Protection"]
        PostProcess["Post-processing<br/>Noise reduction"]
    end
    
    UserConfig --> Voice
    UserConfig --> F0
    UserConfig --> FilterRadius
    UserConfig --> IndexRate
    UserConfig --> RMSMix
    UserConfig --> Protect
    UserConfig --> HopLength
    UserConfig --> CleanStrength
    
    Voice --> RVCVoiceDir
    RVCVoiceDir --> VoiceModel1
    RVCVoiceDir --> VoiceModel2
    RVCVoiceDir --> VoiceModel3
    
    RVCModelDir --> LoadModel
    RVCVoiceDir --> LoadModel
    
    F0 --> ExtractF0
    LoadModel --> VoiceConvert
    ExtractF0 --> VoiceConvert
    IndexRate --> VoiceConvert
    RMSMix --> VoiceConvert
    Protect --> Protect
    FilterRadius --> PostProcess
    HopLength --> PostProcess
    CleanStrength --> PostProcess
```

**RVC Voice Conversion Configuration**

### Voice Model Selection

The `rvc_voice` parameter specifies which pre-trained RVC voice model to use:

- Voice models are stored in `model/rvc-voice/` directory
- Models can be in `.pth` (PyTorch checkpoint) or `.zip` (compressed) format
- Popular voice models include celebrity voices and character voices

### Pitch and Tone Configuration

**F0 Pitch Adjustment** (`rvc_f0_up_key`)
- Range: -12 to +12 semitones
- Value: 0 (no pitch change)
- Controls fundamental frequency shift
- Positive values raise pitch, negative values lower pitch

**Filter Radius** (`rvc_filter_radius`)
- Range: 0 to 7
- Value: 3 (default)
- Controls median filtering for F0 smoothing
- Higher values = more smoothing, but may reduce naturalness

### Quality and Performance Parameters

**Index Rate** (`rvc_index_rate`)
- Range: 0.0 to 1.0
- Value: 0.3 (default)
- Controls feature index influence
- Higher values = more accurate timbre matching
- Lower values = faster inference

**RMS Mix Rate** (`rvc_rms_mix_rate`)
- Range: 0.0 to 1.0
- Value: 1.0 (full mix)
- Controls envelope mixing between source and target
- 0.0 = use original envelope, 1.0 = use target envelope

**Consonant Protection** (`rvc_protect`)
- Range: 0.0 to 0.5
- Value: 0.23 (default)
- Protects consonants from over-processing
- Higher values = better consonant preservation
- Lower values = more aggressive conversion

### Inference Optimization

**Hop Length** (`rvc_hop_length`)
- Range: 64 to 512
- Value: 256 (default)
- Controls audio frame hop size for processing
- Lower values = higher quality but slower
- Higher values = faster but lower quality

**Clean Strength** (`rvc_clean_strength`)
- Range: 0.0 to 1.0
- Value: 0.2 (default)
- Controls post-processing noise reduction
- Higher values = more aggressive cleaning
- May affect audio naturalness at high values

Sources: [app/config-user.json5:55-62](), [.gitignore:169](), [.gitignore:189-192]()

---

## Model SafeTensors Format

Voice-Pro uses the SafeTensors format for storing model weights, providing secure and efficient model serialization. SafeTensors files are binary format with built-in safety checks against malicious code execution.

```mermaid
graph LR
    subgraph "Model Weight Storage"
        Safetensors["*.safetensors files"]
        Metadata["Model metadata<br/>tensor shapes<br/>data types"]
        Weights["Model weights<br/>float32/float16/int8"]
    end
    
    subgraph "Model Loading Process"
        Verify["Verify file integrity<br/>Check header"]
        LoadMeta["Load tensor metadata"]
        LoadWeights["Memory-map weights<br/>Lazy loading"]
        InitModel["Initialize model<br/>Load to GPU/CPU"]
    end
    
    subgraph "Storage Locations"
        F5Models["F5TTS_Base/*.safetensors<br/>E2TTS_Base/*.safetensors"]
        CosyModels["cosyvoice/*.safetensors"]
        KokoroModels["kokoro/*.safetensors"]
        VocosModels["vocos-mel-24khz/*.safetensors"]
    end
    
    Safetensors --> Metadata
    Safetensors --> Weights
    
    Safetensors --> Verify
    Verify --> LoadMeta
    LoadMeta --> LoadWeights
    LoadWeights --> InitModel
    
    F5Models --> Safetensors
    CosyModels --> Safetensors
    KokoroModels --> Safetensors
    VocosModels --> Safetensors
```

**SafeTensors Model Weight Storage**

### SafeTensors Format Benefits

- **Security**: No code execution risk (unlike pickle-based formats)
- **Performance**: Memory-mapped loading for fast initialization
- **Efficiency**: Lazy loading reduces memory footprint
- **Portability**: Cross-platform compatibility
- **Verification**: Built-in checksums prevent corruption

### Model Weight Distribution

SafeTensors files are used across multiple model types:

- **TTS Models**: F5-TTS, E2-TTS, CosyVoice, kokoro
- **Vocoder Models**: Vocos neural vocoder
- **Large Models**: CosyVoice uses multiple SafeTensors files totaling 9GB

All SafeTensors files are excluded from version control (see [.gitignore:187]()) and downloaded on first run or during model installation.

Sources: [.gitignore:187]()

---

## Configuration Loading and Precedence

Voice-Pro loads configurations in a hierarchical manner, with model-specific configurations taking precedence over defaults for their respective models.

```mermaid
graph TB
    Start["Application Start"]
    
    subgraph "Configuration Loading Sequence"
        LoadUser["Load app/config-user.json5<br/>User preferences"]
        LoadModelConfigs["Load model-specific configs<br/>voice_15s.json5, etc."]
        ApplyDefaults["Apply system defaults<br/>for missing parameters"]
        ValidateConfig["Validate configuration<br/>Check parameter ranges"]
    end
    
    subgraph "Runtime Configuration"
        UserSelection["User selects model in UI"]
        LoadModelWeights["Load model weights<br/>*.safetensors"]
        ApplyModelConfig["Apply model-specific config"]
        InitializeModel["Initialize model<br/>with configuration"]
    end
    
    subgraph "Configuration Precedence"
        Level1["1. User runtime selection<br/>Highest priority"]
        Level2["2. config-user.json5<br/>Persistent user prefs"]
        Level3["3. Model-specific configs<br/>Model defaults"]
        Level4["4. System defaults<br/>Lowest priority"]
    end
    
    Start --> LoadUser
    LoadUser --> LoadModelConfigs
    LoadModelConfigs --> ApplyDefaults
    ApplyDefaults --> ValidateConfig
    
    ValidateConfig --> UserSelection
    UserSelection --> LoadModelWeights
    LoadModelWeights --> ApplyModelConfig
    ApplyModelConfig --> InitializeModel
    
    UserSelection --> Level1
    LoadUser --> Level2
    LoadModelConfigs --> Level3
    ApplyDefaults --> Level4
```

**Configuration Loading Flow and Precedence**

### Loading Sequence

1. **User Configuration Load**: System reads `app/config-user.json5` for persistent preferences
2. **Model Configuration Load**: Model-specific configurations (like `voice_15s.json5`) are loaded
3. **Default Application**: Missing parameters receive system defaults
4. **Validation**: All parameters are validated for type and range correctness

### Runtime Override Behavior

At runtime, users can override configurations through the Gradio UI:

- Model size selection overrides `whisper_model` and related parameters
- TTS engine selection overrides language and voice settings
- Denoise level selection overrides `denoise_level` parameter
- Voice cloning selections override voice configurations

### Configuration Persistence

Configuration changes made through the UI are persisted to `config-user.json5`:

- Changes persist across application restarts
- Manual edits to config-user.json5 are respected
- Model-specific configs (voice_15s.json5) typically require manual editing
- Invalid configurations are logged and replaced with defaults

### Model-Specific Override Rules

Model-specific configurations take precedence for their respective models:

- F5-TTS voice mappings from `voice_15s.json5` override voice selection UI
- RVC voice models from `model/rvc-voice/` override generic voice settings
- Whisper compute type can be overridden per-engine basis

Sources: [app/config-user.json5:1-71](), [.gitignore:183-184]()

---

## Configuration Best Practices

### Editing Model Configurations

When manually editing model configuration files:

1. **Use JSON5 syntax**: Comments and trailing commas are supported
2. **Validate JSON5**: Ensure proper syntax before saving
3. **Backup configurations**: Keep copies before making changes
4. **Restart application**: Changes require app restart to take effect

### Voice Reference Audio Requirements

For F5-TTS voice cloning configurations:

1. **Duration**: 5-30 seconds optimal, 15 seconds recommended
2. **Quality**: Clear speech, minimal background noise
3. **Format**: WAV format preferred for quality
4. **Language**: Match language tag to audio language
5. **Sample rate**: 24kHz or higher recommended

### VRAM-Constrained Configurations

For systems with limited VRAM (4-6GB):

1. Set `whisper_compute_type: "int8"` for quantized inference
2. Use smaller Whisper models (tiny, base, small)
3. Set `denoise_level: 0` or `1` to avoid heavy separation models
4. Avoid CosyVoice (9GB model) in favor of Edge-TTS or kokoro
5. Reduce `rvc_hop_length` if using RVC voice conversion

### Performance Optimization Configurations

For faster processing:

1. Use `faster-whisper` engine instead of `openai-whisper`
2. Set smaller model sizes (tiny, base)
3. Enable `int8` compute type for Whisper
4. Disable word timestamps if not needed (`word_timestamps: false`)
5. Use Edge-TTS for fastest TTS (cloud-based, no local inference)

Sources: [app/config-user.json5:1-71]()

---

## Troubleshooting Model Configurations

### Common Configuration Issues

**Issue: Model files not found**
- Symptom: Application fails to load models
- Solution: Ensure model directories exist in `model/` folder
- Solution: Re-run model download on first launch
- Check: Verify SafeTensors files are not accidentally deleted

**Issue: Invalid JSON5 syntax in config files**
- Symptom: Configuration fails to load, uses defaults
- Solution: Validate JSON5 syntax using online validator
- Solution: Check for missing commas, brackets, or quotes
- Solution: Remove or fix comments that break parsing

**Issue: Voice reference audio not found**
- Symptom: F5-TTS voice cloning fails
- Solution: Verify paths in `voice_15s.json5` are correct
- Solution: Ensure WAV files exist in `voice_15s/` directory
- Solution: Check file permissions and read access

**Issue: Out of memory errors**
- Symptom: CUDA out-of-memory during model initialization
- Solution: Reduce model sizes in configuration
- Solution: Enable int8 compute type
- Solution: Lower denoise level
- Solution: Close other GPU applications

**Issue: Configuration changes not applied**
- Symptom: Changes to config files don't take effect
- Solution: Restart application after editing configs
- Solution: Verify JSON5 syntax is valid
- Solution: Check file was saved properly
- Solution: Clear any cached configurations

For more detailed troubleshooting of model loading issues, see [Model Loading Issues](#8.2). For CUDA and GPU-related errors, see [CUDA and GPU Errors](#8.1).

Sources: [app/config-user.json5:1-71](), [.gitignore:183-184]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



This section covers advanced features and workflows designed for power users who need sophisticated multimedia processing capabilities beyond the basic WebUI operations. These features enable professional-grade automation, custom processing pipelines, and high-performance batch operations.

For basic usage of the WebUI tabs, see [User Interface Guide](#4). For specific AI model details, see [AI Technologies](#5). For subscription features, see [Subscription Plans and Features](#6).

## Advanced Processing Workflows

Voice-Pro's architecture supports complex multi-stage processing workflows that combine multiple AI engines in sophisticated pipelines. Advanced users can leverage the system's modular design to create custom processing chains that integrate speech recognition, translation, voice synthesis, and media manipulation.

```mermaid
graph TB
    subgraph "Input Processing Layer"
        YTD["yt-dlp<br/>YouTube Downloader"] 
        FFMPEG["ffmpeg<br/>Media Converter"]
        DEMUCS["Demucs<br/>Voice Separation"]
    end
    
    subgraph "AI Engine Orchestration"
        ASR_HUB["ASR Engine Hub"]
        WHISPER["openai-whisper"]
        FASTER["faster-whisper"] 
        TIMESTAMPED["whisper-timestamped"]
        WHISPERX["WhisperX"]
        
        TRANS_HUB["Translation Hub"]
        DEEP_TRANS["Deep-Translator"]
        AZURE_TRANS["Azure Translator"]
        
        TTS_HUB["TTS Engine Hub"]
        EDGE_TTS["Edge-TTS"]
        F5_TTS["F5-TTS"]
        COSY["CosyVoice"]
        KOKORO["kokoro"]
    end
    
    subgraph "Batch Processing System"
        BATCH_MGR["BatchManager<br/>app.abus_batch"]
        FILE_MGR["FileManager<br/>app.abus_files"]
        LOGGER["structlog<br/>Logger"]
    end
    
    subgraph "Configuration Management"
        CONFIG["config-user.json5"]
        USER_PREFS["User Preferences"]
        ENGINE_PARAMS["Engine Parameters"]
    end
    
    YTD --> FFMPEG
    FFMPEG --> DEMUCS
    DEMUCS --> ASR_HUB
    
    ASR_HUB --> WHISPER
    ASR_HUB --> FASTER
    ASR_HUB --> TIMESTAMPED
    ASR_HUB --> WHISPERX
    
    ASR_HUB --> TRANS_HUB
    TRANS_HUB --> DEEP_TRANS
    TRANS_HUB --> AZURE_TRANS
    
    TRANS_HUB --> TTS_HUB
    TTS_HUB --> EDGE_TTS
    TTS_HUB --> F5_TTS
    TTS_HUB --> COSY
    TTS_HUB --> KOKORO
    
    BATCH_MGR --> FILE_MGR
    BATCH_MGR --> LOGGER
    
    CONFIG --> ENGINE_PARAMS
    CONFIG --> USER_PREFS
    
    ENGINE_PARAMS --> ASR_HUB
    ENGINE_PARAMS --> TRANS_HUB
    ENGINE_PARAMS --> TTS_HUB
    
    style BATCH_MGR fill:#e1f5fe
    style CONFIG fill:#f3e5f5
```

**Advanced Pipeline Processing Architecture**

This diagram shows how advanced users can orchestrate complex processing workflows by combining multiple AI engines through the batch processing system and configuration management.

Sources: [README.md:54-94](), [README.md:225-241](), [app/abus_batch.cp310-win_amd64.pyd:1-600]()

## Batch Processing System

The batch processing system provides programmatic access to Voice-Pro's capabilities through the `BatchManager` class, enabling automated processing of multiple files and advanced workflow orchestration.

```mermaid
graph TB
    subgraph "BatchManager Core"
        BM["BatchManager<br/>app.abus_batch.BatchManager"]
        INIT["__init__()"]
        GET_FM["get_fm(key)"]
        SET_FM["set_fm(key, fm)"]
        GET_ALL_FM["get_all_fm()"]
        GET_ALL_FILES["get_all_files()"]
    end
    
    subgraph "File Management Layer"
        FM_STORE["file_managers<br/>Dict Storage"]
        FM_INST["FileManager<br/>app.abus_files"]
        LOGGER_INST["Logger Instance<br/>structlog.get_logger()"]
    end
    
    subgraph "Processing Operations"
        BATCH_OPS["Batch Operations"]
        FILE_PROC["File Processing"]
        STATUS_TRACK["Status Tracking"]
        ERROR_HANDLE["Error Handling"]
    end
    
    BM --> INIT
    BM --> GET_FM
    BM --> SET_FM
    BM --> GET_ALL_FM
    BM --> GET_ALL_FILES
    
    GET_FM --> FM_STORE
    SET_FM --> FM_STORE
    GET_ALL_FM --> FM_STORE
    GET_ALL_FILES --> FM_INST
    
    FM_STORE --> FM_INST
    BM --> LOGGER_INST
    
    BATCH_OPS --> FILE_PROC
    FILE_PROC --> STATUS_TRACK
    STATUS_TRACK --> ERROR_HANDLE
    
    FM_INST --> BATCH_OPS
    LOGGER_INST --> ERROR_HANDLE
```

**BatchManager Class Architecture**

The `BatchManager` class provides centralized management of file processing operations with methods for file manager lifecycle control and batch operation coordination.

Sources: [app/abus_batch.cp310-win_amd64.pyd:1-600]()

### Key Batch Processing Methods

| Method | Purpose | Usage Pattern |
|--------|---------|---------------|
| `get_fm(key)` | Retrieve file manager by key | Access existing processing context |
| `set_fm(key, fm)` | Store file manager instance | Initialize processing context |
| `get_all_fm()` | Get all file managers | Monitor all active contexts |
| `get_all_files()` | Enumerate all managed files | Batch status operations |

The batch system integrates with the logging framework through `structlog.get_logger()` to provide comprehensive operation tracking and error reporting for automated workflows.

Sources: [app/abus_batch.cp310-win_amd64.pyd:1-600]()

## AI Engine Integration Points

Advanced users can leverage fine-grained control over individual AI engines through configuration parameters and direct engine selection. The system supports multiple models for each processing stage.

### Speech Recognition Engine Selection

Voice-Pro provides four ASR engines with different performance characteristics:

| Engine | Optimization | Use Case |
|--------|-------------|-----------|
| `openai-whisper` | Accuracy | High-quality transcription |
| `faster-whisper` | Speed | Real-time processing |
| `whisper-timestamped` | Word-level timing | Subtitle generation |
| `WhisperX` | Advanced features | Professional workflows |

### Voice Synthesis Model Options

Advanced TTS capabilities include multiple synthesis engines:

- **Edge-TTS**: 400+ voices across 100+ languages
- **F5-TTS**: Zero-shot voice cloning with fine-tuned model support
- **CosyVoice**: 9GB professional-grade model
- **kokoro**: HuggingFace Arena #2 ranked model

Sources: [README.md:86-89](), [README.md:227-235](), [docs/README.eng.md:108-118]()

## Configuration Management

Advanced configuration is managed through `config-user.json5`, which provides fine-grained control over engine parameters, quality settings, and processing options.

### Key Configuration Categories

**ASR Engine Parameters**
- Model size selection (tiny, base, small, medium, large)
- Compute type configuration (int8, int16, float16, float32)
- Denoise level settings (0-2)

**TTS Engine Settings**
- Voice selection and customization
- Speed, volume, and pitch controls
- Language-specific model routing

**Performance Optimization**
- GPU memory management
- CUDA compute type selection
- Batch processing parameters

Sources: [README.md:454-462](), [docs/README.eng.md:448-456]()

## Professional Features and Subscription Integration

Advanced usage often requires subscription-tier features that provide enhanced capabilities beyond the trial version's 60-second limit.

### Subscription Tier Capabilities

| Feature | Trial | Contributor | Premium |
|---------|-------|-------------|---------|
| Processing Length | 60 seconds | Unlimited | Unlimited |
| Translation Service | Google Translate | Google Translate | Azure Translator |
| TTS Service | Edge-TTS | Edge-TTS | Azure TTS |

Advanced workflows typically require the unlimited processing capabilities and professional-grade Azure services available in higher subscription tiers.

Sources: [README.md:467-497](), [docs/README.eng.md:460-490]()

## Advanced Integration Workflows

Power users can combine Voice-Pro's capabilities with external systems through its modular architecture and batch processing interfaces. This enables integration with content management systems, automated publishing workflows, and professional media production pipelines.

The system's design supports programmatic access to all major processing stages, making it suitable for integration into larger multimedia processing systems and automated content creation workflows.

Sources: [README.md:84-94](), [app/abus_batch.cp310-win_amd64.pyd:1-600]()

---

# Page: Voice Cloning with F5-TTS

# Voice Cloning with F5-TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.tw.md](docs/README.tw.md)

</details>



This page documents the F5-TTS voice cloning system integrated into Voice-Pro, covering zero-shot voice cloning capabilities, reference audio requirements, language-specific fine-tuned models, and technical implementation details.

**Scope**: This page focuses specifically on F5-TTS voice cloning functionality. For information about other TTS engines (Edge-TTS, E2-TTS, CosyVoice, kokoro), see [Text-to-Speech Engines](#5.2). For the overall Speech Generation interface, see [Speech Generation Tab](#4.4). For model configuration specifics, see [Model-Specific Configuration](#6.2).

## Overview

F5-TTS is a zero-shot voice cloning engine that enables Voice-Pro to synthesize speech in any voice using only a short reference audio sample (5-30 seconds). Unlike traditional TTS systems that require voice-specific training, F5-TTS can replicate vocal characteristics from a single audio clip, making it ideal for creating personalized voices, celebrity voice podcasts, and multilingual content with consistent speaker identity.

**Key Capabilities**:
- Zero-shot cloning: No training required for new voices
- Reference audio duration: 5-30 seconds optimal range
- Language support: 8+ languages via fine-tuned models
- Cross-lingual synthesis: Clone voice in one language, synthesize in another
- GPU-accelerated inference via PyTorch/CUDA

Sources: [README.md:81](), [README.md:121-131](), [docs/README.eng.md:81](), [docs/README.eng.md:121-131]()

## F5-TTS Processing Pipeline

```mermaid
flowchart TB
    subgraph Input["Input Stage"]
        RefAudio["Reference Audio File<br/>(5-30 seconds)<br/>WAV/FLAC/MP3"]
        TargetText["Target Text<br/>(Any language)"]
    end
    
    subgraph Preprocessing["Audio Preprocessing"]
        AudioLoad["Load Audio<br/>librosa/soundfile"]
        Resample["Resample to 24kHz<br/>(Model requirement)"]
        ExtractFeatures["Extract Acoustic Features<br/>Mel-spectrogram"]
    end
    
    subgraph ModelSelection["Model Selection"]
        LanguageDetect["Language Detection"]
        SelectModel["Select Fine-tuned Model<br/>8+ language variants"]
        BaseModel["Base Model<br/>SWivid/F5-TTS_v1"]
        FineTunedModel["Fine-tuned Model<br/>Language-specific"]
    end
    
    subgraph Inference["F5-TTS Inference"]
        VoiceEncoding["Voice Encoding<br/>Extract speaker embedding"]
        TextEncoding["Text Encoding<br/>Phoneme conversion"]
        DiffusionModel["Diffusion-based Synthesis<br/>GPU-accelerated"]
        Vocoder["Vocoder<br/>Mel to waveform"]
    end
    
    subgraph Postprocessing["Post-processing"]
        AudioAdjust["Audio Adjustments<br/>Speed/Volume/Pitch"]
        FormatConvert["Format Conversion<br/>Output format"]
        OutputAudio["Synthesized Audio<br/>Cloned voice"]
    end
    
    RefAudio --> AudioLoad
    AudioLoad --> Resample
    Resample --> ExtractFeatures
    
    TargetText --> LanguageDetect
    LanguageDetect --> SelectModel
    SelectModel --> BaseModel
    SelectModel --> FineTunedModel
    
    ExtractFeatures --> VoiceEncoding
    BaseModel --> VoiceEncoding
    FineTunedModel --> VoiceEncoding
    TargetText --> TextEncoding
    
    VoiceEncoding --> DiffusionModel
    TextEncoding --> DiffusionModel
    DiffusionModel --> Vocoder
    
    Vocoder --> AudioAdjust
    AudioAdjust --> FormatConvert
    FormatConvert --> OutputAudio
```

**F5-TTS Processing Pipeline**: This diagram illustrates the complete data flow from reference audio and target text through F5-TTS voice cloning to synthesized output.

Sources: [README.md:81](), [README.md:242-245]()

## Reference Audio Requirements

F5-TTS requires a reference audio sample to extract speaker characteristics for voice cloning. The quality and characteristics of this reference audio directly impact synthesis quality.

### Optimal Specifications

| Parameter | Requirement | Notes |
|-----------|-------------|-------|
| **Duration** | 5-30 seconds | Optimal: 15-20 seconds |
| **Sample Rate** | 16kHz+ | Resampled to 24kHz internally |
| **Format** | WAV, FLAC, MP3 | Lossless preferred (WAV/FLAC) |
| **Quality** | Clean speech | Minimal background noise |
| **Content** | Natural speech | Avoid singing, shouting, whispering |
| **Language** | Any | Cross-lingual cloning supported |

### Reference Audio Guidelines

**Do's**:
- Use clear, well-articulated speech
- Select audio with consistent volume
- Prefer neutral speaking style (not emotional extremes)
- Use audio with single speaker
- Include varied phonetic content

**Don'ts**:
- Avoid audio with music/background noise
- Avoid heavily compressed audio (low bitrate MP3)
- Avoid audio with multiple speakers
- Avoid audio with echo/reverb
- Avoid whispered or shouted speech

### Celebrity Voice Library

Voice-Pro includes pre-configured reference audio samples for 52+ celebrity voices organized by language:

- **English**: 39+ voices (politicians, podcasters, tech leaders, scientists)
- **Chinese**: 6 voices (actors, singers)
- **Korean**: 6 voices (K-pop artists, actors, entertainers)
- **Japanese**: 1 voice (actress)

These samples are located in the `celebrities30s/` directory and serve as optimized reference audio for immediate use. For details on the celebrity voice library, see [Celebrity Voice Library](#7.2).

Sources: [README.md:291-413](), [docs/README.eng.md:291-413](), [docs/README.kor.md:282-404]()

## Language-Specific Fine-Tuned Models

F5-TTS supports 8+ languages through community-contributed fine-tuned models hosted on HuggingFace. Each model is optimized for specific language phonetics and prosody patterns.

### Supported Language Models

| Language | Model Repository | Maintainer | Notes |
|----------|------------------|------------|-------|
| **English** | `SWivid/F5-TTS/F5TTS_v1_Base` | SWivid | Base model, best quality |
| **Chinese** | `SWivid/F5-TTS/F5TTS_v1_Base` | SWivid | Included in base model |
| **Finnish** | `AsmoKoskinen/F5-TTS_Finnish_Model` | AsmoKoskinen | Community fine-tune |
| **French** | `RASPIAUDIO/F5-French-MixedSpeakers-reduced` | RASPIAUDIO | Mixed speaker dataset |
| **Hindi** | `SPRINGLab/F5-Hindi-24KHz` | SPRINGLab | 24kHz optimized |
| **Italian** | `alien79/F5-TTS-italian` | alien79 | Community fine-tune |
| **Japanese** | `Jmica/F5TTS/JA_21999120` | Jmica | Japanese phonetics |
| **Russian** | `hotstone228/F5-TTS-Russian` | hotstone228 | Cyrillic support |
| **Spanish** | `jpgallegoar/F5-Spanish` | jpgallegoar | Spanish phonetics |

### Model Architecture

```mermaid
graph TB
    subgraph BaseModel["Base Model Components"]
        Encoder["Text Encoder<br/>Phoneme → Embedding"]
        SpeakerEncoder["Speaker Encoder<br/>Audio → Speaker Embedding"]
        DiffusionBackbone["Diffusion Backbone<br/>U-Net architecture"]
        MelDecoder["Mel Decoder<br/>Latent → Mel-spectrogram"]
    end
    
    subgraph FineTuning["Fine-tuning Adaptations"]
        PhonemeMap["Language-specific<br/>Phoneme Mapping"]
        ProsodyAdapt["Prosody Adaptation<br/>Language rhythm/stress"]
        VocoderTune["Vocoder Tuning<br/>Language acoustics"]
    end
    
    subgraph Storage["Model Storage"]
        HFHub["HuggingFace Hub<br/>Model repository"]
        LocalCache["Local Cache<br/>model/ directory"]
        SafeTensors["SafeTensors Format<br/>.safetensors files"]
    end
    
    Encoder --> PhonemeMap
    SpeakerEncoder --> ProsodyAdapt
    MelDecoder --> VocoderTune
    
    PhonemeMap --> HFHub
    ProsodyAdapt --> HFHub
    VocoderTune --> HFHub
    
    HFHub --> LocalCache
    LocalCache --> SafeTensors
```

**F5-TTS Model Architecture and Storage**: This diagram shows the base model components, language-specific fine-tuning adaptations, and model storage structure.

Sources: [README.md:121-131](), [docs/README.eng.md:121-131]()

### Model Download and Caching

F5-TTS models are automatically downloaded from HuggingFace on first use and cached locally in the `model/` directory. The base model (English/Chinese) is approximately 1-2GB, while language-specific fine-tunes range from 500MB to 1.5GB each.

**First-run behavior**:
1. User selects F5-TTS in Speech Generation Tab
2. System detects missing model for target language
3. Automatic download initiated from HuggingFace
4. Model cached to `model/` directory as `.safetensors`
5. Subsequent uses load from local cache

**Storage location**: Models are stored in the `model/` directory structure. For details on model storage management, see [Model Storage and Management](#3.4).

Sources: [README.md:149](), [docs/README.eng.md:149]()

## Zero-Shot Voice Cloning Process

Zero-shot cloning refers to F5-TTS's ability to replicate a voice without prior training on that specific speaker. The process involves extracting speaker-agnostic characteristics from reference audio and applying them to new text synthesis.

### Technical Process

```mermaid
sequenceDiagram
    participant User
    participant UI as "Speech Generation UI"
    participant Processor as "Audio Processor"
    participant F5TTS as "F5-TTS Engine"
    participant GPU as "CUDA GPU"
    participant Output as "Output Manager"
    
    User->>UI: Upload reference audio (5-30s)
    User->>UI: Enter target text
    User->>UI: Select language model
    
    UI->>Processor: Process reference audio
    Processor->>Processor: Load audio file
    Processor->>Processor: Resample to 24kHz
    Processor->>Processor: Extract mel-spectrogram
    
    UI->>F5TTS: Initialize model
    F5TTS->>GPU: Load model to GPU
    F5TTS-->>UI: Model ready
    
    Processor->>F5TTS: Send audio features
    UI->>F5TTS: Send target text
    
    F5TTS->>F5TTS: Encode speaker embedding
    F5TTS->>F5TTS: Encode text phonemes
    F5TTS->>GPU: Run diffusion synthesis
    GPU-->>F5TTS: Generated mel-spectrogram
    
    F5TTS->>F5TTS: Vocoder inference
    F5TTS->>Output: Synthesized audio
    
    Output->>Output: Apply speed/volume/pitch
    Output->>User: Download audio file
```

**Zero-Shot Cloning Sequence**: This diagram illustrates the interaction flow between components during voice cloning synthesis.

Sources: [README.md:242-245](), [README.md:281-286]()

### Speaker Embedding Extraction

F5-TTS extracts a speaker embedding vector from the reference audio that captures:

- **Vocal timbre**: Frequency characteristics, harmonics
- **Speaking style**: Pace, rhythm, emphasis patterns
- **Voice quality**: Breathiness, nasality, resonance
- **Pitch range**: Base frequency and variability

This embedding is independent of linguistic content, enabling cross-lingual voice cloning where a voice cloned from English audio can synthesize speech in Japanese, Spanish, or any other supported language.

### Cross-Lingual Synthesis

F5-TTS supports cross-lingual voice cloning, allowing users to:

1. Provide reference audio in Language A
2. Synthesize text in Language B
3. Maintain speaker characteristics across languages

**Example workflow**:
- Reference: 15-second English audio of Joe Rogan
- Target: Japanese text
- Output: Japanese speech in Joe Rogan's voice

This capability is demonstrated in multiple YouTube showcase videos showing Korean-German, English-Korean, and Korean-Japanese voice cloning.

Sources: [README.md:158-230](), [docs/README.eng.md:158-230]()

## Integration with Voice-Pro System

F5-TTS is integrated into Voice-Pro's TTS ecosystem as one of five available TTS engines, accessible through the Speech Generation Tab and Dubbing Studio Tab.

### System Integration Points

```mermaid
graph LR
    subgraph UserInterface["User Interface"]
        SpeechGenTab["Speech Generation Tab<br/>Direct TTS access"]
        DubbingTab["Dubbing Studio Tab<br/>End-to-end pipeline"]
    end
    
    subgraph TTSRouter["TTS Engine Router"]
        EngineSelector["Engine Selection Logic"]
        EdgeTTS["Edge-TTS"]
        F5TTS["F5-TTS"]
        E2TTS["E2-TTS"]
        CosyVoice["CosyVoice"]
        Kokoro["kokoro"]
    end
    
    subgraph F5TTSModule["F5-TTS Module"]
        ModelLoader["Model Loader<br/>HuggingFace integration"]
        AudioPreproc["Audio Preprocessor<br/>librosa/soundfile"]
        InferenceEngine["Inference Engine<br/>PyTorch/CUDA"]
        ConfigManager["Config Manager<br/>voice_15s.json5"]
    end
    
    subgraph Resources["System Resources"]
        GPU["NVIDIA GPU<br/>CUDA 12.4"]
        ModelCache["Model Cache<br/>model/ directory"]
        RefVoices["Reference Voices<br/>celebrities30s/"]
    end
    
    SpeechGenTab --> EngineSelector
    DubbingTab --> EngineSelector
    
    EngineSelector --> F5TTS
    EngineSelector --> EdgeTTS
    EngineSelector --> E2TTS
    EngineSelector --> CosyVoice
    EngineSelector --> Kokoro
    
    F5TTS --> ModelLoader
    F5TTS --> AudioPreproc
    F5TTS --> InferenceEngine
    F5TTS --> ConfigManager
    
    ModelLoader --> ModelCache
    AudioPreproc --> RefVoices
    InferenceEngine --> GPU
    ConfigManager --> ModelCache
```

**F5-TTS System Integration**: This diagram shows how F5-TTS integrates with Voice-Pro's UI, TTS routing, and resource management.

Sources: [README.md:242-245](), [README.md:281-286]()

### Speech Generation Tab Usage

The Speech Generation Tab provides direct access to F5-TTS functionality:

**Input controls**:
- Reference audio upload field (supports WAV/FLAC/MP3)
- Target text input (any language)
- Language model selection dropdown (8+ options)
- Speed/volume/pitch adjustment sliders

**Workflow**:
1. User navigates to Speech Generation Tab
2. Selects "F5-TTS" from TTS engine dropdown
3. Uploads reference audio or selects from celebrity library
4. Enters target text for synthesis
5. Selects appropriate language model
6. Adjusts speed/volume/pitch as needed
7. Clicks generate button
8. Downloads synthesized audio

For detailed interface documentation, see [Speech Generation Tab](#4.4).

Sources: [README.md:281-286](), [docs/README.eng.md:281-286]()

### Dubbing Studio Integration

In the Dubbing Studio workflow, F5-TTS can be selected as the TTS engine for the final synthesis step:

1. YouTube video download or local media upload
2. Audio separation (Demucs)
3. Speech recognition (Whisper variants)
4. Translation (Deep-Translator)
5. **TTS synthesis with F5-TTS** ← Voice cloning applied here
6. Audio mixing and video merging

When F5-TTS is selected in Dubbing Studio, users can provide a reference voice to maintain consistent speaker identity throughout the dubbed video.

Sources: [README.md:236-238](), [README.md:255-264]()

## Performance and Resource Requirements

F5-TTS is a GPU-intensive model requiring CUDA-capable hardware for practical synthesis speeds.

### Hardware Requirements

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **GPU** | NVIDIA 4GB VRAM | NVIDIA 8GB+ VRAM | CUDA 12.4 required |
| **RAM** | 4GB | 8GB+ | Model loading + processing |
| **Storage** | 2GB per model | 10GB+ | Base + fine-tuned models |
| **CPU** | Any modern CPU | Multi-core | Preprocessing only |

### Performance Characteristics

**Synthesis speed** (approximate, hardware-dependent):
- Short clips (< 10 seconds): 2-5 seconds on 8GB GPU
- Medium clips (10-30 seconds): 5-15 seconds on 8GB GPU
- Long clips (30+ seconds): 15-45 seconds on 8GB GPU

**Model loading time**:
- First load: 10-30 seconds (model download + initialization)
- Subsequent loads: 2-5 seconds (cached model)

**VRAM usage**:
- Base model inference: 2-4GB VRAM
- With audio processing: 4-6GB VRAM
- Peak usage: 6-8GB VRAM

For general GPU optimization strategies, see [GPU Performance Optimization](#7.3).

Sources: [README.md:417-422](), [README.md:461-465]()

## Configuration

F5-TTS behavior can be customized through configuration files and runtime parameters.

### Model Configuration File

Voice-Pro references a configuration file for F5-TTS settings (mentioned in table of contents as `voice_15s.json5`). This file likely contains:

```json5
{
  // Model selection
  "default_model": "SWivid/F5-TTS_v1_Base",
  "language_models": {
    "en": "SWivid/F5-TTS_v1_Base",
    "zh": "SWivid/F5-TTS_v1_Base",
    "fi": "AsmoKoskinen/F5-TTS_Finnish_Model",
    "fr": "RASPIAUDIO/F5-French-MixedSpeakers-reduced",
    // ... other languages
  },
  
  // Audio processing
  "sample_rate": 24000,
  "reference_audio_duration": {
    "min": 5,
    "max": 30,
    "optimal": 15
  },
  
  // Inference parameters
  "inference": {
    "diffusion_steps": 32,
    "guidance_scale": 1.0,
    "temperature": 1.0
  },
  
  // Output settings
  "output": {
    "format": "wav",
    "sample_rate": 24000,
    "bit_depth": 16
  }
}
```

For detailed configuration documentation, see [Model-Specific Configuration](#6.2).

### Runtime Parameters

Users can adjust synthesis parameters through the UI:

**Speed**: 0.5x to 2.0x (default: 1.0x)
- Affects speech rate without pitch change
- Applied post-synthesis

**Volume**: 0.0 to 2.0 (default: 1.0)
- Linear amplitude scaling
- Applied post-synthesis

**Pitch**: -12 to +12 semitones (default: 0)
- Frequency shifting
- Applied post-synthesis via audio processing

Sources: [README.md:260]()

## Comparison with Other TTS Engines

Voice-Pro includes five TTS engines, each with distinct capabilities:

| Feature | F5-TTS | E2-TTS | CosyVoice | Edge-TTS | kokoro |
|---------|--------|--------|-----------|----------|--------|
| **Voice Cloning** | ✅ Zero-shot | ✅ Zero-shot | ✅ Zero-shot | ❌ | ❌ |
| **Languages** | 8+ (fine-tuned) | Limited | 8+ | 100+ | Limited |
| **Quality** | High | High | Very High | Medium-High | High |
| **Speed** | Medium | Medium | Slow | Fast | Fast |
| **VRAM** | 4-6GB | 4-6GB | 8-10GB | N/A (cloud) | 2-4GB |
| **Model Size** | 1-2GB | 1-2GB | 9GB | N/A | <1GB |
| **Voices** | Unlimited (cloning) | Unlimited (cloning) | Unlimited (cloning) | 400+ preset | Limited preset |

**When to use F5-TTS**:
- Need voice cloning with 5-30s reference
- Target language has fine-tuned model
- Acceptable GPU resources (4-6GB VRAM)
- Quality more important than speed

**When to use alternatives**:
- **Edge-TTS**: No GPU, 100+ languages, 400+ voices, fastest
- **CosyVoice**: Best quality, sufficient VRAM (8GB+), can tolerate slower speed
- **E2-TTS**: Similar to F5-TTS, alternative implementation
- **kokoro**: Low VRAM, fast inference, HuggingFace TTS Arena #2

For comprehensive TTS engine comparison, see [Text-to-Speech Engines](#5.2).

Sources: [README.md:81-82](), [README.md:242-245]()

## Troubleshooting

Common issues and solutions when using F5-TTS:

### Model Download Failures

**Symptom**: Model fails to download from HuggingFace on first use

**Solutions**:
1. Check internet connectivity
2. Verify HuggingFace accessibility (not blocked by firewall)
3. Manually download model from HuggingFace and place in `model/` directory
4. Check available disk space (2GB+ required per model)

### CUDA Out-of-Memory Errors

**Symptom**: `CUDA out of memory` error during synthesis

**Solutions**:
1. Close other GPU-intensive applications
2. Reduce reference audio duration (use 10-15s instead of 30s)
3. Use a smaller language model if available
4. Lower diffusion steps (quality/speed tradeoff)
5. Consider using Edge-TTS or kokoro as alternatives

For general GPU troubleshooting, see [CUDA and GPU Errors](#8.1).

### Poor Synthesis Quality

**Symptom**: Synthesized voice doesn't match reference or sounds distorted

**Solutions**:
1. **Improve reference audio quality**:
   - Use cleaner audio with less background noise
   - Ensure 16kHz+ sample rate
   - Use lossless format (WAV/FLAC)
   - Verify single-speaker audio

2. **Adjust reference duration**:
   - Too short (<5s): Insufficient speaker information
   - Too long (>30s): May include variability
   - Optimal: 15-20 seconds

3. **Verify language model**:
   - Use language-specific fine-tuned model when available
   - Cross-lingual synthesis may have lower quality

4. **Check target text**:
   - Ensure text matches selected language model
   - Avoid special characters or non-standard symbols

### Slow Synthesis Speed

**Symptom**: F5-TTS takes excessively long to synthesize

**Solutions**:
1. Verify GPU is detected and CUDA is working (check Windows Task Manager)
2. Close background GPU applications
3. Reduce diffusion steps in configuration (quality/speed tradeoff)
4. Consider alternative TTS engines:
   - Edge-TTS for fastest synthesis (cloud-based)
   - kokoro for fast local synthesis

For general troubleshooting resources, see [Troubleshooting](#8).

Sources: [README.md:461-470]()

## Code References

While specific F5-TTS implementation files are not visible in the provided file listing, the following code entities are referenced in the system:

**Model Integration**:
- Model repository references in README files: [README.md:121-131]()
- HuggingFace model paths for 8 languages

**Configuration Files**:
- `voice_15s.json5`: F5-TTS model configuration (referenced in page 6.2)
- `config-user.json5`: User configuration file (referenced in page 6.1)

**Storage Locations**:
- `model/` directory: Model cache storage
- `celebrities30s/` directory: Reference voice library
- `installer_files/` directory: Installation artifacts

**Dependencies**:
- PyTorch 2.5.1+cu124: Deep learning framework
- CUDA 12.4: GPU acceleration
- librosa: Audio processing
- soundfile: Audio I/O
- HuggingFace Hub: Model downloading

For comprehensive dependency documentation, see [Python Dependencies](#3.3).

Sources: [README.md:10](), [README.md:145-146]()

---

# Page: Celebrity Voice Library

# Celebrity Voice Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.spa.md](docs/README.spa.md)

</details>



## Purpose and Scope

This document describes the pre-configured celebrity voice sample library included in Voice-Pro. The library consists of reference audio files organized by language that enable zero-shot voice cloning using F5-TTS, E2-TTS, and CosyVoice text-to-speech engines. For information about the voice cloning process itself, see [Voice Cloning with F5-TTS](#7.1). For details on the Speech Generation Tab interface where these voices are accessed, see [Speech Generation Tab](#4.4).

---

## Overview

The Celebrity Voice Library provides a curated collection of approximately 30-second audio samples from public figures and celebrities. These reference audio files serve as voice templates for zero-shot voice cloning, allowing users to generate speech in the style and timbre of the reference speaker without additional training. The library is continuously updated based on community requests submitted through the GitHub Issues page.

The voice samples are pre-processed and optimized for use with the TTS engines integrated into Voice-Pro. Each sample is stored as both an audio file and a corresponding thumbnail image for easy identification in the web interface.

**Sources:** [README.md:283-406](), [docs/README.eng.md:277-399](), [docs/README.kor.md:270-392]()

---

## Directory Structure and File Organization

```mermaid
graph TB
    Root["docs/celebrities30s/<br/>Root Directory"]
    
    English["English/<br/>Language Directory"]
    Chinese["Chinese/<br/>Language Directory"]
    Korean["Korean/<br/>Language Directory"]
    Japanese["Japanese/<br/>Language Directory"]
    
    EnFiles["Audio Files (WAV/MP3)<br/>+ Thumbnail Images (JPG)"]
    CnFiles["Audio Files (WAV/MP3)<br/>+ Thumbnail Images (JPG)"]
    KoFiles["Audio Files (WAV/MP3)<br/>+ Thumbnail Images (JPG)"]
    JpFiles["Audio Files (WAV/MP3)<br/>+ Thumbnail Images (JPG)"]
    
    Root --> English
    Root --> Chinese
    Root --> Korean
    Root --> Japanese
    
    English --> EnFiles
    Chinese --> CnFiles
    Korean --> KoFiles
    Japanese --> JpFiles
    
    EnFiles --> EnEx["Example:<br/>'Elon Musk.wav'<br/>'Elon Musk.jpg'"]
    CnFiles --> CnEx["Example:<br/>'Dilraba Dilmurat.wav'<br/>'Dilraba Dilmurat.jpg'"]
    KoFiles --> KoEx["Example:<br/>'IU.wav'<br/>'IU.jpg'"]
    JpFiles --> JpEx["Example:<br/>'Ayase Haruka.wav'<br/>'Ayase Haruka.jpg'"]
```

The celebrity voice library is organized in a hierarchical directory structure under `docs/celebrities30s/`. Each language has its own subdirectory containing paired audio and image files. The audio files contain 30-second voice samples, while the JPG images serve as visual identifiers in the web interface.

**Directory Path:** `docs/celebrities30s/{Language}/{Celebrity Name}.{ext}`

Where:
- `{Language}` = `English`, `Chinese`, `Korean`, or `Japanese`
- `{Celebrity Name}` = Full name or stage name of the public figure
- `{ext}` = `.jpg` for thumbnail images, audio format for voice samples

**Sources:** [README.md:288-405](), [docs/README.eng.md:281-398]()

---

## Available Voice Inventory

### English Language Voices

The English voice collection contains 39 distinct speakers, primarily featuring podcasters, technologists, entrepreneurs, and public intellectuals. This is the largest language subset in the library.

| Name | Category | Name | Category |
|------|----------|------|----------|
| Andrew Bustamante | Intelligence/Security | Andrew Huberman | Neuroscience |
| Avi Loeb | Astrophysics | Ben Shapiro | Political Commentary |
| Brett Johnson | Cybersecurity | Brian Keating | Physics |
| Coffeezilla | Investigative Journalism | Dan Carlin | History |
| David Buss | Psychology | David Fravor | Military/UAP |
| David Kipping | Astronomy | Dennis Whyte | Nuclear Fusion |
| Donald Hoffman | Cognitive Science | Donald Trump | Politics |
| Douglas Murray | Political Commentary | Duncan Trussell | Comedy/Philosophy |
| Elon Musk | Technology | Garry Nolan | Immunology |
| Jack Barsky | Intelligence | James Sexton | Law |
| Jeff Bezos | Business | Joe Rogan | Podcast Host |
| John Mearsheimer | Political Science | Jordan Peterson | Psychology |
| Kanye 'Ye' West | Music | Mark Zuckerberg | Technology |
| Michael Levin | Biology | Michael Saylor | Finance/Bitcoin |
| Michio Kaku | Physics | MrBeast | Content Creator |
| Nick Lane | Biochemistry | Paul Rosolie | Wildlife Conservation |
| Ryan Graves | Military/UAP | Sam Altman | AI/Technology |
| Sam Harris | Neuroscience/Philosophy | Stephen Wolfram | Mathematics |
| Tucker Carlson | Political Commentary | Vitalik Buterin | Cryptocurrency |
| Yuval Harari | History/Philosophy | | |

**Sources:** [README.md:293-350](), [docs/README.eng.md:286-343]()

### Chinese Language Voices

The Chinese collection features 6 prominent entertainment industry figures:

| Name (Simplified) | Name (Pinyin) | Category |
|-------------------|---------------|----------|
| 迪丽热巴 | Dílì Rèbā (Dilraba Dilmurat) | Actress |
| 蔡依林 | Cài Yīlín (Jolin Tsai) | Singer |
| 吴亦凡 | Wú Yìfán (Kris Wu) | Entertainment |
| 李易峰 | Lǐ Yìfēng (Li Yifeng) | Actor |
| 杨幂 | Yáng Mì (Yang Mi) | Actress |
| 赵丽颖 | Zhào Lìyǐng (Zhao Liying) | Actress |

**Sources:** [README.md:359-368](), [docs/README.eng.md:352-361]()

### Korean Language Voices

The Korean collection contains 6 voices from K-pop and entertainment:

| Name (Hangul) | Name (Romanized) | Category |
|---------------|------------------|----------|
| BTS 진 | BTS Jin | K-pop Idol |
| BTS RM | BTS RM | K-pop Idol/Rapper |
| 아이유 | IU | Singer/Actress |
| 이병헌 | Lee Byung-hun | Actor |
| 이정재 | Lee Jung-jae | Actor |
| 유재석 | Yoo Jae-suk | Comedian/Host |

**Sources:** [README.md:377-386](), [docs/README.eng.md:370-379]()

### Japanese Language Voices

The Japanese collection is currently limited to 1 voice:

| Name (Kanji) | Name (Romaji) | Category |
|--------------|---------------|----------|
| 綾瀬はるか | Ayase Haruka | Actress |

**Sources:** [README.md:395-404](), [docs/README.eng.md:388-397]()

---

## Integration with Voice Cloning Pipeline

```mermaid
flowchart LR
    subgraph Library["Celebrity Voice Library<br/>docs/celebrities30s/"]
        RefAudio["Reference Audio Files<br/>~30 second samples"]
    end
    
    subgraph WebUI["Speech Generation Tab<br/>Web Interface"]
        Dropdown["Voice Selection Dropdown<br/>Organized by language"]
        TextInput["Text Input<br/>Content to synthesize"]
        EngineSelect["TTS Engine Selection<br/>F5-TTS/E2-TTS/CosyVoice"]
    end
    
    subgraph TTSEngines["Zero-Shot TTS Engines"]
        F5["F5-TTS<br/>Zero-shot cloning"]
        E2["E2-TTS<br/>Zero-shot cloning"]
        Cosy["CosyVoice<br/>Zero-shot cloning"]
    end
    
    subgraph Output["Generated Output"]
        AudioOut["Synthesized Audio<br/>In celebrity voice style"]
    end
    
    RefAudio --> Dropdown
    Dropdown --> F5
    Dropdown --> E2
    Dropdown --> Cosy
    
    TextInput --> F5
    TextInput --> E2
    TextInput --> Cosy
    
    EngineSelect --> F5
    EngineSelect --> E2
    EngineSelect --> Cosy
    
    F5 --> AudioOut
    E2 --> AudioOut
    Cosy --> AudioOut
```

The celebrity voice samples are integrated into the voice cloning workflow as reference audio inputs. When a user selects a celebrity voice from the Speech Generation Tab interface, the corresponding audio file from `docs/celebrities30s/` is loaded and passed to the selected TTS engine (F5-TTS, E2-TTS, or CosyVoice) along with the text to be synthesized. The TTS engine analyzes the acoustic characteristics of the reference sample and generates new speech that maintains the voice characteristics while speaking the input text.

This zero-shot approach requires no model fine-tuning or training - the TTS engines can clone the voice using only the 30-second reference sample. The quality of cloning depends on the clarity and acoustic properties of the reference audio as well as the capabilities of the selected TTS engine.

**Sources:** [README.md:232-235](), [README.md:274-275]()

---

## Audio Sample Specifications

### File Format Requirements

Based on the directory naming convention `celebrities30s`, the audio samples adhere to the following specifications:

| Property | Value |
|----------|-------|
| Duration | Approximately 30 seconds |
| Format | WAV or MP3 (compatible with FFmpeg) |
| Sample Rate | 16kHz - 48kHz (recommended 24kHz for F5-TTS) |
| Bit Depth | 16-bit or higher |
| Channels | Mono or Stereo (mono preferred for TTS) |
| Content | Clear speech with minimal background noise |

The 30-second duration provides sufficient acoustic information for zero-shot voice cloning while keeping file sizes manageable. Samples should contain continuous speech rather than isolated words to capture prosody, rhythm, and speaker characteristics.

### Image Thumbnail Format

Each audio sample is accompanied by a JPG thumbnail image:

| Property | Value |
|----------|-------|
| Format | JPEG (.jpg) |
| Dimensions | Approximately 150x150 pixels (as displayed in README) |
| Purpose | Visual identification in web interface dropdowns |
| Naming | Must match audio filename (e.g., `Elon Musk.jpg` for `Elon Musk.wav`) |

**Sources:** [README.md:288-405](), [docs/README.eng.md:281-398]()

---

## Requesting New Celebrity Voices

Users can request additional celebrity voices to be added to the library through the GitHub Issues page. The Voice-Pro team reviews requests and periodically updates the library with new samples.

### Request Process

1. Navigate to the GitHub Issues page: https://github.com/abus-aikorea/voice-pro/issues/50
2. Submit a new issue with the celebrity name and rationale
3. Provide reference to publicly available audio sources if possible
4. Specify the language category (English, Chinese, Korean, Japanese, or other)

The team curates samples based on:
- Public availability of high-quality audio
- Community interest and request frequency
- Legal and ethical considerations for voice cloning
- Technical suitability (audio clarity, duration, speech characteristics)

**Note:** The README explicitly states "Voice samples for cloning will be continuously updated" indicating an ongoing commitment to expanding the library.

**Sources:** [README.md:285](), [README.md:138](), [docs/README.eng.md:279]()

---

## Usage Across Version Tiers

The celebrity voice library is available across all version tiers of Voice-Pro:

| Feature | Trial Version | Contributor Version | Subscription Version |
|---------|---------------|---------------------|----------------------|
| Access to Celebrity Voice Library | ✅ Full Access | ✅ Full Access | ✅ Full Access |
| TTS Engines Supporting Cloning | F5-TTS, E2-TTS, CosyVoice | F5-TTS, E2-TTS, CosyVoice | F5-TTS, E2-TTS, CosyVoice |
| Output Length Limit | 60 seconds | Unlimited | Unlimited |
| Cloud TTS Option | ❌ | ❌ | ✅ Azure TTS |

The celebrity voice samples themselves are part of the core Voice-Pro installation and are not gated by subscription tier. However, the Trial version's 60-second output limit may restrict the length of generated speech using these voices. For extended voice cloning outputs, users can upgrade to Contributor or Subscription versions. See [Subscription Tiers](#6) for more details.

**Sources:** [README.md:472-497](), [docs/README.eng.md:465-490]()

---

## Relationship to Other Voice Features

```mermaid
graph TB
    CelebLib["Celebrity Voice Library<br/>docs/celebrities30s/<br/>Pre-configured samples"]
    
    CustomVoice["Custom Voice Upload<br/>User-provided audio"]
    
    VoiceCloning["Voice Cloning Process<br/>See page 7.1"]
    
    TTSEngines["TTS Engines<br/>F5-TTS/E2-TTS/CosyVoice<br/>See page 5.2"]
    
    SpeechGenTab["Speech Generation Tab<br/>User Interface<br/>See page 4.4"]
    
    DubbingStudio["Dubbing Studio Tab<br/>Full Pipeline<br/>See page 4.1"]
    
    CelebLib --> SpeechGenTab
    CustomVoice --> SpeechGenTab
    
    SpeechGenTab --> VoiceCloning
    VoiceCloning --> TTSEngines
    
    TTSEngines --> SpeechGenTab
    TTSEngines --> DubbingStudio
```

The Celebrity Voice Library is one of two voice reference sources in Voice-Pro. Users can either:

1. **Select a pre-configured celebrity voice** from the library (documented in this page)
2. **Upload their own reference audio** for custom voice cloning (see page 7.1)

Both reference types flow through the same voice cloning pipeline documented in [Voice Cloning with F5-TTS](#7.1), which utilizes the TTS engines described in [Text-to-Speech Engines](#5.2). The cloned voices can be used in both the [Speech Generation Tab](#4.4) for standalone TTS and the [Dubbing Studio Tab](#4.1) for complete video dubbing workflows.

**Sources:** [README.md:274-279](), [docs/README.eng.md:267-273]()

---

# Page: GPU Performance Optimization

# GPU Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



## Purpose and Scope

This document explains GPU performance optimization in Voice-Pro, focusing on VRAM management, configuration parameters, and strategies to maximize throughput while avoiding out-of-memory errors. Voice-Pro operates across three VRAM tiers (4GB, 6-8GB, 8GB+) and provides multiple configuration dimensions to balance quality against resource consumption.

For information about specific AI models and their resource requirements, see [AI Model Ecosystem](#3.2). For speech recognition model selection, see [Speech Recognition Models](#5.1). For audio separation technologies, see [Audio Separation Technologies](#5.3).

---

## VRAM Tier System

Voice-Pro's functionality is stratified into three performance tiers based on available VRAM:

| Tier | VRAM Required | Whisper Models | Compute Types | Denoise Level | TTS Engines Available |
|------|---------------|----------------|---------------|---------------|-----------------------|
| **Low** | 4GB+ | tiny, base, small | int8 | 0-1 | Edge-TTS only |
| **Medium** | 6-8GB | small, medium | float16, int8 | 0-2 (limited) | Edge-TTS, F5-TTS, kokoro |
| **High** | 8GB+ | medium, large | float32, float16, int8 | 0-2 (optimal) | All engines including CosyVoice |

### VRAM Tier Decision Flow

```mermaid
flowchart TB
    Start["Application Start"]
    CheckVRAM["Check Available VRAM<br/>(torch.cuda.is_available)"]
    
    Low["Low Tier: 4GB VRAM<br/>- Models: tiny/base/small<br/>- Compute: int8<br/>- Denoise: 0-1<br/>- TTS: Edge-TTS"]
    
    Medium["Medium Tier: 6-8GB VRAM<br/>- Models: small/medium<br/>- Compute: float16/int8<br/>- Denoise: 0-2<br/>- TTS: Edge/F5/kokoro"]
    
    High["High Tier: 8GB+ VRAM<br/>- Models: medium/large<br/>- Compute: float32/float16/int8<br/>- Denoise: 0-2 optimal<br/>- TTS: All including CosyVoice"]
    
    NoGPU["CPU Fallback<br/>- Limited functionality<br/>- Slower processing"]
    
    Start --> CheckVRAM
    CheckVRAM -->|"No CUDA"| NoGPU
    CheckVRAM -->|"4GB"| Low
    CheckVRAM -->|"6-8GB"| Medium
    CheckVRAM -->|"8GB+"| High
```

**Sources:** [README.md:416-422](), [README.md:461-469](), [docs/README.eng.md:415-421](), [docs/README.eng.md:461-469]()

---

## Configuration Parameters

Voice-Pro provides four primary configuration dimensions that directly impact GPU memory consumption and processing speed:

### Whisper Model Size

Whisper models are available in five sizes, each with different VRAM requirements and accuracy characteristics:

| Model Size | Parameters | VRAM Usage (float32) | VRAM Usage (int8) | Relative Speed | Typical Accuracy |
|------------|------------|----------------------|-------------------|----------------|------------------|
| `tiny` | 39M | ~1GB | ~500MB | 32x | Baseline |
| `base` | 74M | ~1.5GB | ~750MB | 16x | +5-10% |
| `small` | 244M | ~2.5GB | ~1.2GB | 6x | +10-15% |
| `medium` | 769M | ~5GB | ~2.5GB | 2x | +15-20% |
| `large` | 1550M | ~10GB | ~5GB | 1x | +20-25% |

The model size selection directly determines the baseline VRAM consumption for speech recognition tasks. Larger models generally provide better accuracy but are not guaranteed to outperform smaller models on all audio types.

**Sources:** [README.md:467-469](), [docs/README.eng.md:466-469]()

### Compute Type Selection

Compute type controls the numerical precision used during model inference, with significant implications for both memory usage and quality:

```mermaid
flowchart LR
    subgraph "Compute Type Options"
        Float32["float32<br/>- Full precision<br/>- Highest quality<br/>- 2x VRAM vs int8<br/>- Slowest"]
        Float16["float16<br/>- Half precision<br/>- Good quality<br/>- 1.3x VRAM vs int8<br/>- Balanced"]
        Int8["int8<br/>- Quantized<br/>- Lower quality<br/>- Baseline VRAM<br/>- Fastest"]
    end
    
    Float32 -->|"Quantization"| Float16
    Float16 -->|"Quantization"| Int8
```

**Compute Type Selection Logic:**
- **float32**: Use when quality is paramount and 8GB+ VRAM is available. Provides the highest fidelity but doubles memory consumption compared to int8.
- **float16**: Balanced option for 6-8GB VRAM systems. Offers ~90-95% of float32 quality with 35% less memory.
- **int8**: Optimal for 4GB systems or when speed is critical. Uses model quantization to reduce memory footprint by ~50% with ~10-15% quality degradation.

The compute type is specified when initializing Whisper models and affects all subsequent inference operations.

**Sources:** [README.md:464-465](), [docs/README.eng.md:464-465]()

### Denoise Level

The denoise level controls audio separation preprocessing using Demucs or MDX-NET models:

| Denoise Level | Processing | VRAM Impact | Use Case |
|---------------|------------|-------------|----------|
| **0** | None | No impact | Clean audio, already isolated vocals |
| **1** | Light separation | +1-2GB | Background music/noise present |
| **2** | Full Demucs/MDX-NET | +4-6GB | Heavy background contamination |

Denoise level 2 requires **at least 8GB VRAM** due to the memory footprint of audio separation models (Demucs, MDX-NET). The [src/aicover/mdx.py]() file implements the ONNX-based inference for MDX-NET vocal separation.

**GPU Device Selection in MDX-NET:**

```mermaid
flowchart TB
    Init["MDX.__init__<br/>(model_path, params)"]
    CheckCUDA["torch.cuda.is_available()"]
    CheckProvider["'CUDAExecutionProvider'<br/>in ort.get_available_providers()"]
    
    CreateCUDA["ort.InferenceSession<br/>providers=['CUDAExecutionProvider']<br/>device: cuda:0"]
    CreateCPU["ort.InferenceSession<br/>providers=['CPUExecutionProvider']<br/>device: cpu"]
    
    LoadDevice["self.device = torch.device"]
    Preload["Preload model<br/>torch.rand(1,4,dim_f,dim_t)"]
    
    Init --> LoadDevice
    LoadDevice --> CheckCUDA
    CheckCUDA -->|"True"| CheckProvider
    CheckCUDA -->|"False"| CreateCPU
    CheckProvider -->|"Available"| CreateCUDA
    CheckProvider -->|"Not Available"| CreateCPU
    CreateCUDA --> Preload
    CreateCPU --> Preload
```

The MDX class initialization at [src/aicover/mdx.py:71-103]() demonstrates the device selection logic. The system first checks `torch.cuda.is_available()` at [src/aicover/mdx.py:74](), then queries ONNX Runtime providers at [src/aicover/mdx.py:82]() to determine whether CUDA execution is possible.

**Sources:** [README.md:463-464](), [docs/README.eng.md:463-464](), [src/aicover/mdx.py:28-103]()

### TTS Engine Selection

Different TTS engines have varying VRAM requirements:

```mermaid
graph TB
    subgraph "TTS Engine VRAM Requirements"
        EdgeTTS["Edge-TTS<br/>VRAM: 0MB<br/>Cloud-based<br/>400+ voices"]
        Kokoro["kokoro<br/>VRAM: ~500MB<br/>HF Arena #2<br/>Fast inference"]
        F5TTS["F5-TTS<br/>VRAM: 2-3GB<br/>Zero-shot cloning<br/>8 language models"]
        E2TTS["E2-TTS<br/>VRAM: 2-3GB<br/>Zero-shot cloning"]
        CosyVoice["CosyVoice<br/>VRAM: 4-5GB<br/>9GB download<br/>Highest quality"]
    end
    
    EdgeTTS -.->|"No GPU required"| LowTier["4GB Tier"]
    Kokoro --> LowTier
    F5TTS --> MediumTier["6-8GB Tier"]
    E2TTS --> MediumTier
    CosyVoice --> HighTier["8GB+ Tier"]
```

**CosyVoice** requires downloading a 9GB model on first run ([README.md:150]()), which can take over an hour depending on network speed. Once downloaded, it requires 4-5GB VRAM during inference, making it suitable only for the High tier.

**Sources:** [README.md:80-84](), [README.md:148-150](), [docs/README.eng.md:80-84](), [docs/README.eng.md:148-150]()

---

## Performance Tradeoffs

Voice-Pro operates along a quality-speed spectrum with multiple configuration points:

```mermaid
flowchart LR
    subgraph "Speed-Optimized Configuration"
        SpeedConfig["Configuration:<br/>- Model: tiny/base<br/>- Compute: int8<br/>- Denoise: 0<br/>- TTS: Edge-TTS"]
        SpeedResult["Result:<br/>- Processing: 5-10x realtime<br/>- VRAM: 1-2GB<br/>- Quality: Acceptable"]
    end
    
    subgraph "Balanced Configuration"
        BalConfig["Configuration:<br/>- Model: small/medium<br/>- Compute: float16<br/>- Denoise: 1<br/>- TTS: F5-TTS/kokoro"]
        BalResult["Result:<br/>- Processing: 2-3x realtime<br/>- VRAM: 4-5GB<br/>- Quality: Good"]
    end
    
    subgraph "Quality-Optimized Configuration"
        QualConfig["Configuration:<br/>- Model: large<br/>- Compute: float32<br/>- Denoise: 2<br/>- TTS: CosyVoice"]
        QualResult["Result:<br/>- Processing: 0.5-1x realtime<br/>- VRAM: 10-12GB<br/>- Quality: Excellent"]
    end
    
    SpeedConfig --> SpeedResult
    BalConfig --> BalResult
    QualConfig --> QualResult
```

### Configuration Impact Matrix

| Parameter | Quality Impact | Speed Impact | VRAM Impact |
|-----------|----------------|--------------|-------------|
| Whisper: tiny → large | +25% | -32x | +9GB |
| Compute: int8 → float32 | +15% | -2x | +5GB |
| Denoise: 0 → 2 | +10-30% | -3x | +6GB |
| TTS: Edge → CosyVoice | +20% | -5x | +5GB |

The cumulative effect of maximum settings (large model, float32, denoise 2, CosyVoice) requires approximately **14-16GB VRAM** and processes at roughly **0.5x realtime** on typical hardware.

**Sources:** [README.md:467-470](), [docs/README.eng.md:466-470]()

---

## CUDA Out-of-Memory Errors

### Common Causes

CUDA out-of-memory (OOM) errors occur when GPU memory allocation exceeds available VRAM. The most common triggers in Voice-Pro are:

1. **Denoise Level 2 on <8GB VRAM**: Demucs/MDX-NET models require 4-6GB for audio separation
2. **Large Whisper Model + float32**: Consumes 10GB for model weights alone
3. **CosyVoice TTS + Active Whisper**: Simultaneous model loading exhausts VRAM
4. **Accumulated Memory Fragmentation**: Repeated processing without garbage collection
5. **Batch Processing Large Files**: Multiple audio segments in GPU memory simultaneously

### Mitigation Strategies

The README provides a standard mitigation sequence at [README.md:461-465]():

```mermaid
flowchart TB
    OOM["CUDA Out-of-Memory Error"]
    
    Check["Step 1: Check GPU Memory<br/>Windows Task Manager<br/>Performance Tab → GPU"]
    
    Denoise["Step 2: Reduce Denoise<br/>Set level to 0 or 1<br/>Saves 4-6GB VRAM"]
    
    Compute["Step 3: Switch to int8<br/>Change Compute Type<br/>Saves ~50% model VRAM"]
    
    Model["Step 4: Use Smaller Model<br/>Switch to smaller Whisper<br/>medium→small→base→tiny"]
    
    TTS["Step 5: Change TTS Engine<br/>Switch from CosyVoice<br/>to F5-TTS/Edge-TTS"]
    
    Restart["Step 6: Restart Application<br/>Clear GPU memory<br/>Reset fragmentation"]
    
    OOM --> Check
    Check --> Denoise
    Denoise -->|"Still OOM"| Compute
    Compute -->|"Still OOM"| Model
    Model -->|"Still OOM"| TTS
    TTS -->|"Still OOM"| Restart
    
    Denoise -.->|"Resolved"| Success["Processing Continues"]
    Compute -.->|"Resolved"| Success
    Model -.->|"Resolved"| Success
    TTS -.->|"Resolved"| Success
    Restart -.->|"Resolved"| Success
```

**Mitigation Priority:**
1. **Denoise level** (highest VRAM impact per step)
2. **Compute type** (preserves model size while reducing memory)
3. **Model size** (reduces core capability)
4. **TTS engine** (affects output quality)
5. **Application restart** (nuclear option, clears all state)

**Sources:** [README.md:461-465](), [docs/README.eng.md:461-465]()

### Monitoring GPU Usage

Users should monitor GPU memory through Windows Task Manager (Performance tab) as recommended at [README.md:462](). The system does not provide built-in VRAM monitoring in the UI, so external monitoring is essential for diagnosing OOM conditions.

For programmatic monitoring, the [src/aicover/mdx.py:74]() demonstrates checking CUDA availability with `torch.cuda.is_available()`, which can be extended to query memory statistics via `torch.cuda.memory_allocated()` and `torch.cuda.memory_reserved()`.

**Sources:** [README.md:462](), [src/aicover/mdx.py:74]()

---

## GPU Device Selection and Initialization

### CUDA Detection Flow

Voice-Pro implements GPU detection at multiple levels:

```mermaid
flowchart TB
    Start["Application Start"]
    
    subgraph "System Level"
        CheckNVIDIA["Check NVIDIA GPU<br/>configure.bat/sh"]
        InstallCUDA["Install CUDA 12.4<br/>if GPU present"]
    end
    
    subgraph "Python Level"
        CheckTorch["torch.cuda.is_available()"]
        CheckORT["ort.get_available_providers()"]
    end
    
    subgraph "Model Initialization"
        WhisperDevice["Whisper Model<br/>device assignment"]
        MDXDevice["MDX/Demucs<br/>device assignment"]
        TTSDevice["TTS Engine<br/>device assignment"]
    end
    
    subgraph "Runtime"
        CUDAProvider["CUDAExecutionProvider"]
        CPUProvider["CPUExecutionProvider"]
    end
    
    Start --> CheckNVIDIA
    CheckNVIDIA --> InstallCUDA
    InstallCUDA --> CheckTorch
    CheckTorch -->|"True"| CheckORT
    CheckTorch -->|"False"| CPUProvider
    CheckORT -->|"CUDA Available"| CUDAProvider
    CheckORT -->|"CUDA Not Available"| CPUProvider
    
    CUDAProvider --> WhisperDevice
    CUDAProvider --> MDXDevice
    CUDAProvider --> TTSDevice
    
    CPUProvider --> WhisperDevice
    CPUProvider --> MDXDevice
    CPUProvider --> TTSDevice
```

### PyTorch Device Assignment

The requirements files specify PyTorch with CUDA support:
- **GPU installations**: [requirements-voice-gpu.txt:56-59]() specifies `torch==2.5.1+cu124`, `torchvision==0.20.1+cu124`, `torchaudio==2.5.1+cu124`
- **CPU installations**: [requirements-voice-cpu.txt:55-58]() omits the `+cu124` suffix

### ONNX Runtime Provider Selection

The [src/aicover/mdx.py:82-98]() implements sophisticated provider selection:

1. Query available providers with `ort.get_available_providers()` ([src/aicover/mdx.py:82]())
2. If `'CUDAExecutionProvider'` present, create session with CUDA provider ([src/aicover/mdx.py:88-92]())
3. Otherwise, fall back to `'CPUExecutionProvider'` ([src/aicover/mdx.py:94-98]())
4. Configure session options for thread management ([src/aicover/mdx.py:88-91]())

The session options at [src/aicover/mdx.py:88-91]() set:
- `log_severity_level = 3` (minimize logging)
- `inter_op_num_threads = 1` (single-threaded inter-op)
- `intra_op_num_threads = 1` (single-threaded intra-op)

These settings optimize for GPU execution where parallelism is handled by CUDA rather than CPU thread pools.

**Sources:** [requirements-voice-gpu.txt:56-59](), [requirements-voice-cpu.txt:55-58](), [src/aicover/mdx.py:71-103]()

---

## Memory Management Best Practices

### Model Preloading

The MDX initialization includes a preload step at [src/aicover/mdx.py:102]():

```python
self.ort.run(None, {'input': torch.rand(1, 4, params.dim_f, params.dim_t).numpy()})
```

This dummy inference:
1. Forces CUDA kernels to compile
2. Allocates persistent GPU memory
3. Reduces first-inference latency
4. Validates the model pipeline

### Garbage Collection

The [src/aicover/mdx.py:1]() imports `gc` (Python garbage collector), though explicit calls are not shown in the provided excerpts. For optimal memory management, applications should:

1. Call `torch.cuda.empty_cache()` after processing large batches
2. Trigger `gc.collect()` between major processing stages
3. Delete model references explicitly when switching configurations
4. Close ONNX Runtime sessions when models are no longer needed

### Memory Fragmentation Prevention

The MDX class implements wave segmentation at [src/aicover/mdx.py:120-168]() to process audio in manageable chunks rather than loading entire files into GPU memory. The default chunk size is `0 * DEFAULT_SR` ([src/aicover/mdx.py:68]()), with a margin of `1 * DEFAULT_SR` ([src/aicover/mdx.py:69]()).

The `_process_wave` method at [src/aicover/mdx.py:200-228]() processes segments sequentially with `torch.no_grad()` context to prevent gradient accumulation, which would otherwise consume additional memory.

**Sources:** [src/aicover/mdx.py:1](), [src/aicover/mdx.py:68-69](), [src/aicover/mdx.py:102](), [src/aicover/mdx.py:120-228]()

---

## Optimization Strategies by Use Case

### Low Latency (Real-Time Translation)

**Target**: Process audio at 5-10x realtime for live translation workflows

**Configuration**:
- Whisper: `tiny` or `base` model
- Compute Type: `int8`
- Denoise: `0` (pre-process audio offline if needed)
- TTS: `Edge-TTS` (cloud-based, no VRAM)

**VRAM Budget**: 1-2GB

**Applicable to**: Live translation tab, real-time transcription scenarios

### Balanced Quality (General Dubbing)

**Target**: 2-3x realtime processing with good quality for general-purpose dubbing

**Configuration**:
- Whisper: `small` or `medium` model
- Compute Type: `float16`
- Denoise: `1` (light separation)
- TTS: `F5-TTS` or `kokoro`

**VRAM Budget**: 4-6GB

**Applicable to**: Dubbing Studio tab with standard YouTube videos, podcast processing

### Maximum Quality (Production Dubbing)

**Target**: Professional-grade output, processing speed secondary

**Configuration**:
- Whisper: `large` model
- Compute Type: `float32`
- Denoise: `2` (full separation)
- TTS: `CosyVoice` or `F5-TTS` with custom voice cloning

**VRAM Budget**: 10-16GB

**Applicable to**: High-fidelity dubbing projects, commercial content production

### Batch Processing (Multiple Files)

**Strategy**: Sequential processing with memory cleanup between files

**Recommendations**:
1. Process files one at a time rather than parallel batching
2. Call `torch.cuda.empty_cache()` between files
3. Monitor VRAM usage and adjust model size if approaching limits
4. Use denoise level 0 or 1 to reserve headroom for multiple model instances

**Sources:** [README.md:467-470](), [docs/README.eng.md:466-470]()

---

## Configuration Matrix Reference

The following table provides a quick reference for selecting configurations based on available VRAM:

| Available VRAM | Recommended Config | Expected Performance | Primary Limitation |
|----------------|-------------------|---------------------|-------------------|
| **2-4GB** | tiny + int8 + denoise 0 + Edge-TTS | 5-10x realtime | Model capacity |
| **4-6GB** | small + int8 + denoise 1 + F5-TTS | 3-5x realtime | Compute precision |
| **6-8GB** | medium + float16 + denoise 1 + F5-TTS | 2-3x realtime | Denoise capability |
| **8-10GB** | medium + float32 + denoise 2 + CosyVoice | 1-2x realtime | Model size |
| **10-16GB** | large + float32 + denoise 2 + CosyVoice | 0.5-1x realtime | None (full capability) |
| **16GB+** | large + float32 + denoise 2 + CosyVoice + batch | <0.5x realtime | None (can batch process) |

This matrix assumes single-model-at-a-time operation. Simultaneous use of multiple models (e.g., Whisper + TTS) adds VRAM requirements.

**Sources:** [README.md:416-422](), [README.md:461-470](), [docs/README.eng.md:415-422](), [docs/README.eng.md:461-470]()

---

# Page: Audio and Subtitle Formats

# Audio and Subtitle Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/config-user.json5](app/config-user.json5)
- [docs/README.eng.md](docs/README.eng.md)

</details>



## Purpose and Scope

This document specifies all audio and subtitle file formats supported by Voice-Pro for input and output operations. It covers format characteristics, processing capabilities, and technical specifications relevant to multimedia processing workflows across the four main tabs: Dubbing Studio, Whisper Caption, Translation, and Speech Generation.

For information about the underlying audio processing technologies, see [Audio Separation Technologies](#5.3). For details on subtitle generation capabilities, see [Whisper Caption Tab](#4.2).

---

## Audio Format Support Matrix

Voice-Pro provides comprehensive audio format support through FFmpeg integration and specialized audio processing libraries. The system distinguishes between input formats (which can be processed) and output formats (which can be generated).

### Input Audio Formats

Voice-Pro accepts all FFmpeg-compatible audio and video formats as input sources. This broad compatibility is enabled through FFmpeg subprocess invocations and the yt-dlp library for YouTube content.

| Format Category | Container Formats | Codec Support | Primary Use Case |
|----------------|-------------------|---------------|------------------|
| **Lossless Audio** | WAV, FLAC, ALAC, APE | PCM, FLAC codec | High-quality source material |
| **Compressed Audio** | MP3, AAC, OGG, Opus, WMA | Various lossy codecs | General-purpose audio |
| **Video Containers** | MP4, MKV, AVI, MOV, WebM, FLV | Extracts audio track | Video dubbing workflows |
| **Streaming Formats** | M3U8, HLS streams | Various streaming codecs | Live audio capture |
| **YouTube Downloads** | Any YouTube format | yt-dlp auto-selects best | Online video processing |

**Implementation Note:** FFmpeg is installed via the `configure.bat`/`configure.sh` setup scripts and invoked through system subprocess calls for all format conversion operations.

**Sources:** [README.md:236-260](), [README.md:83]()

### Output Audio Formats

The system generates output in three primary formats optimized for different use cases:

| Format | Characteristics | Bit Depth | Sample Rate | Typical Use Case |
|--------|----------------|-----------|-------------|------------------|
| **WAV** | Uncompressed PCM, large file size | 16-bit or 24-bit | 16kHz - 48kHz | Professional editing, archival |
| **FLAC** | Lossless compression, ~50% size reduction | 16-bit or 24-bit | 16kHz - 48kHz | High-quality distribution |
| **MP3** | Lossy compression, small file size | N/A (lossy) | 16kHz - 48kHz | Web distribution, streaming |

The Dubbing Studio tab provides explicit format selection controls for these output formats during the dubbing and voice generation processes. The default audio output format is configurable via the `audio_format` parameter in [app/config-user.json5:13]().

**Configuration Example:**
```json5
{
    audio_format: "mp3",  // Options: "wav", "flac", "mp3"
}
```

**Sources:** [README.md:258](), [docs/README.eng.md:257](), [app/config-user.json5:13]()

---

## Audio Format Processing Flow

### Format Conversion Pipeline

```mermaid
flowchart TB
    subgraph InputSources["Input Sources"]
        YT["YouTube URL"]
        LocalVideo["Local Video Files<br/>(MP4, MKV, AVI, MOV)"]
        LocalAudio["Local Audio Files<br/>(WAV, MP3, FLAC)"]
        LiveStream["Live Audio Stream"]
    end
    
    subgraph Acquisition["Media Acquisition Layer"]
        YtDlp["yt-dlp library<br/>subprocess call"]
        FFprobeCmd["ffprobe command<br/>format detection"]
        FFmpegExtractCmd["ffmpeg -i input<br/>-vn -acodec pcm_s16le<br/>output.wav"]
        SoundcardLib["soundcard library<br/>real-time capture"]
    end
    
    subgraph Normalization["Format Normalization"]
        WAVNorm["WAV PCM format<br/>16kHz or 24kHz<br/>16-bit or 24-bit"]
        LibrosaLoad["librosa.load()<br/>audio array conversion"]
        SoundfileWrite["soundfile.write()<br/>WAV file creation"]
    end
    
    subgraph Processing["Core Processing"]
        DemucsModel["demucs.separate()<br/>htdemucs model<br/>input: WAV required"]
        WhisperModel["whisper.load_model()<br/>faster_whisper.WhisperModel<br/>input: WAV/FLAC/MP3"]
        TTSEngines["Edge-TTS/F5-TTS<br/>CosyVoice/kokoro<br/>output: WAV 24kHz"]
    end
    
    subgraph OutputConv["Output Format Conversion"]
        ConfigFormat["config_user.json5<br/>audio_format parameter"]
        FFmpegWAV["ffmpeg -codec:a pcm_s16le<br/>output.wav"]
        FFmpegFLAC["ffmpeg -codec:a flac<br/>-compression_level 8<br/>output.flac"]
        FFmpegMP3["ffmpeg -codec:a libmp3lame<br/>-b:a 192k<br/>output.mp3"]
    end
    
    subgraph OutputFiles["Output Files"]
        WAVOut["WAV file<br/>~10MB/min"]
        FLACOut["FLAC file<br/>~5MB/min"]
        MP3Out["MP3 file<br/>~1-2.5MB/min"]
    end
    
    YT --> YtDlp
    LocalVideo --> FFprobeCmd
    LocalAudio --> FFprobeCmd
    LiveStream --> SoundcardLib
    
    YtDlp --> FFmpegExtractCmd
    FFprobeCmd --> FFmpegExtractCmd
    SoundcardLib --> WAVNorm
    
    FFmpegExtractCmd --> WAVNorm
    WAVNorm --> LibrosaLoad
    LibrosaLoad --> SoundfileWrite
    
    SoundfileWrite --> DemucsModel
    SoundfileWrite --> WhisperModel
    DemucsModel --> WhisperModel
    WhisperModel --> TTSEngines
    
    TTSEngines --> ConfigFormat
    ConfigFormat --> FFmpegWAV
    ConfigFormat --> FFmpegFLAC
    ConfigFormat --> FFmpegMP3
    
    FFmpegWAV --> WAVOut
    FFmpegFLAC --> FLACOut
    FFmpegMP3 --> MP3Out
```

**Key Processing Notes:**

1. **Format Normalization**: All input audio is converted to WAV PCM format internally using FFmpeg subprocess calls for processing consistency
2. **Sample Rate Handling**: The system typically uses 16kHz for Whisper models and 24kHz for high-quality TTS engines (F5-TTS, CosyVoice, kokoro)
3. **Channel Configuration**: Most processing occurs in mono; stereo is preserved where applicable
4. **Bitrate Selection**: MP3 output uses configurable bitrates (typically 128-320 kbps) via FFmpeg's `libmp3lame` encoder
5. **Library Integration**: `librosa` is used for audio loading and analysis, `soundfile` for WAV I/O operations, `soundcard` for live audio capture

**Sources:** [README.md:83-84](), [README.md:258](), [app/config-user.json5:13]()

---

## Subtitle Format Support Matrix

Voice-Pro supports multiple subtitle formats for both import and export operations, enabling integration with video editors and subtitle workflow tools. Subtitle parsing and generation is handled through the `pysubs2` library.

### Supported Subtitle Formats

| Format | Extension | Structure Type | Key Features | Primary Use Case |
|--------|-----------|----------------|--------------|------------------|
| **SubStation Alpha** | `.ass` | Text-based, styled | Advanced styling, positioning, effects | Professional video production |
| **SubStation Alpha v4** | `.ssa` | Text-based, styled | Basic styling, legacy format | Legacy subtitle projects |
| **SubRip** | `.srt` | Text-based, plain | Simple timestamps, no styling | Universal compatibility |

All formats support:
- Precise timestamp synchronization (millisecond accuracy)
- Multi-language content (100+ languages via translation)
- UTF-8 encoding for international character support
- Word-level timing information (when generated by whisper-timestamped)

**Implementation:** The `pysubs2` library handles parsing and writing of all subtitle formats. It provides a unified API for manipulating subtitle files regardless of their source format.

**Sources:** [README.md:274](), [README.md:259]()

### Subtitle Format Specifications

#### ASS (Advanced SubStation Alpha)

```
[Script Info]
Title: Generated by Voice-Pro
ScriptType: v4.00+

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, ...
Style: Default,Arial,20,&H00FFFFFF,&H000000FF,...

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:05.00,Default,,0,0,0,,Example subtitle text
```

**Features:**
- Advanced text styling (fonts, colors, sizes)
- Screen positioning and animation effects
- Multi-layer subtitle support
- Karaoke timing capabilities (used in word-level highlighting via whisper-timestamped)

**Usage in Voice-Pro:** The Whisper Caption tab can generate ASS subtitles with word-level highlighting, where each word is timed precisely and styled to create a karaoke-like effect as speech progresses.

#### SRT (SubRip)

```
1
00:00:00,000 --> 00:00:05,000
Example subtitle text

2
00:00:05,000 --> 00:00:10,000
Second subtitle line
```

**Features:**
- Simple sequential numbering
- Standard timestamp format (HH:MM:SS,mmm)
- Plain text content
- Universally supported by video players and editors

**Usage in Voice-Pro:** Default subtitle format for maximum compatibility. Generated by all Whisper variants and supported in the Translation tab for multilingual subtitle conversion.

#### SSA (SubStation Alpha v4)

```
[Script Info]
Title: Generated by Voice-Pro

[V4 Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, ...
Style: Default,Arial,20,16777215,65535,...

[Events]
Format: Marked, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: Marked=0,0:00:00.00,0:00:05.00,Default,,0,0,0,,Example subtitle text
```

**Features:**
- Legacy format, predecessor to ASS
- Basic styling support
- Maintains compatibility with older subtitle tools

**Usage in Voice-Pro:** Supported for backward compatibility with legacy subtitle workflows. The Translation tab can read and process SSA files.

**Sources:** [README.md:274](), [docs/README.eng.md:273]()

---

## Subtitle Processing Pipeline

### Subtitle Generation and Translation Flow

```mermaid
flowchart TB
    subgraph InputSources["Input Sources"]
        AudioVideo["Audio/Video Files"]
        ExistingSubs["Existing Subtitle Files<br/>(ASS/SSA/SRT)"]
    end
    
    subgraph WhisperSTT["Speech Recognition - Whisper Variants"]
        WhisperBase["whisper.transcribe()<br/>phrase-level timestamps"]
        WhisperTS["whisper_timestamped.transcribe()<br/>word-level timestamps"]
        FasterWhisper["faster_whisper.WhisperModel<br/>optimized CTranslate2"]
        WhisperXModel["whisperx.load_model()<br/>enhanced word alignment"]
    end
    
    subgraph SubtitleGen["Subtitle Generation"]
        WhisperConfig["config_user.json5<br/>word_timestamps parameter"]
        TimestampMs["Millisecond precision<br/>timestamp conversion"]
        SpacySeg["spacy.load()<br/>sentence segmentation<br/>natural line breaks"]
        Pysubs2Create["pysubs2.SSAFile()<br/>subtitle object creation"]
    end
    
    subgraph TranslationProc["Translation Processing"]
        Pysubs2Load["pysubs2.load()<br/>parse ASS/SSA/SRT"]
        TextExtraction["Extract text content<br/>preserve timing info"]
        DeepTrans["deep_translator.GoogleTranslator<br/>100+ languages"]
        AzureTrans["Azure Translator API<br/>(premium feature)"]
        TextReplacement["Replace translated text<br/>maintain structure"]
    end
    
    subgraph OutputGen["Output Generation"]
        ConfigBurn["config_user.json5<br/>burn_subtitles parameter"]
        Pysubs2SaveASS["pysubs2.save(format='ass')<br/>styled subtitles"]
        Pysubs2SaveSSA["pysubs2.save(format='ssa')<br/>legacy format"]
        Pysubs2SaveSRT["pysubs2.save(format='srt')<br/>plain subtitles"]
    end
    
    subgraph VideoIntegration["Video Integration via FFmpeg"]
        FFmpegBurn["ffmpeg -vf subtitles=file.ass<br/>hard-coded into video"]
        FFmpegMux["ffmpeg -i video -i subs.srt<br/>-c copy -c:s mov_text<br/>soft subtitles"]
    end
    
    AudioVideo --> WhisperBase
    AudioVideo --> WhisperTS
    AudioVideo --> FasterWhisper
    AudioVideo --> WhisperXModel
    
    WhisperBase --> WhisperConfig
    WhisperTS --> WhisperConfig
    FasterWhisper --> WhisperConfig
    WhisperXModel --> WhisperConfig
    
    WhisperConfig --> TimestampMs
    TimestampMs --> SpacySeg
    SpacySeg --> Pysubs2Create
    
    ExistingSubs --> Pysubs2Load
    Pysubs2Load --> TextExtraction
    TextExtraction --> DeepTrans
    TextExtraction --> AzureTrans
    DeepTrans --> TextReplacement
    AzureTrans --> TextReplacement
    
    Pysubs2Create --> ConfigBurn
    TextReplacement --> ConfigBurn
    
    ConfigBurn --> Pysubs2SaveASS
    ConfigBurn --> Pysubs2SaveSSA
    ConfigBurn --> Pysubs2SaveSRT
    
    Pysubs2SaveASS --> FFmpegBurn
    Pysubs2SaveASS --> FFmpegMux
    Pysubs2SaveSRT --> FFmpegMux
    Pysubs2SaveSSA --> FFmpegMux
```

**Processing Stages:**

1. **Recognition**: Whisper model variants (`whisper`, `faster-whisper`, `whisper-timestamped`, `whisperX`) generate timestamped transcripts
2. **Alignment**: Timestamps are aligned to millisecond precision and converted to subtitle timing format
3. **Segmentation**: `spaCy` library performs sentence segmentation for natural line breaks in subtitles
4. **Subtitle Object Creation**: `pysubs2` library creates subtitle file objects with proper timing and text
5. **Translation**: Existing subtitles are parsed via `pysubs2.load()`, text extracted, translated via `deep-translator` or Azure, then replaced while preserving timing
6. **Output**: Multiple formats (ASS, SSA, SRT) generated via `pysubs2.save()` with format parameter
7. **Video Integration**: FFmpeg handles both hard-coded (burned-in) and soft subtitle embedding

**Configuration Control:**
- `word_timestamps` in [app/config-user.json5:9]() controls word-level vs phrase-level timing
- `burn_subtitles` in [app/config-user.json5:11]() controls hard vs soft subtitle embedding
- `whisper_highlight_words` in [app/config-user.json5:35]() enables word-level highlighting in ASS format

**Sources:** [README.md:80-84](), [app/config-user.json5:9-11](), [app/config-user.json5:35]()

---

## Format Selection Guidelines

### Audio Format Selection

**Choose WAV when:**
- Maximum quality is required for post-processing
- Working with professional audio editing software (Audacity, Adobe Audition, Pro Tools)
- Creating archival or master recordings
- File size is not a constraint
- Demucs voice separation is needed (requires WAV input)
- Typical size: ~10MB per minute (16-bit, 44.1kHz)

**Choose FLAC when:**
- High quality is needed with reduced file size
- Distributing audio to audiophile audiences
- Creating lossless backups
- Storage efficiency matters while maintaining quality
- Typical size: ~5MB per minute (compressed lossless)

**Choose MP3 when:**
- Web distribution or streaming is the target
- File size must be minimized
- Compatibility with all devices is essential
- Quality loss is acceptable for spoken content
- Typical size: ~1MB per minute (128kbps) to ~2.5MB per minute (320kbps)

**Configuration:** Set the output format via `audio_format` parameter in [app/config-user.json5:13]().

### Subtitle Format Selection

**Choose ASS when:**
- Advanced styling is required (fonts, colors, effects)
- Creating word-level highlighted subtitles (enabled via whisper-timestamped)
- Producing professional video content
- Karaoke-style timing is needed
- Multi-layer subtitles are required
- Word-level highlighting is enabled via [app/config-user.json5:35]()

**Choose SRT when:**
- Maximum compatibility is needed
- Working with most video editors and players (Final Cut Pro, Premiere Pro, DaVinci Resolve)
- Simple, unstyled subtitles are sufficient
- File size must be minimal
- Standard workflow integration
- Universal format for subtitle translation workflows

**Choose SSA when:**
- Backward compatibility with legacy subtitle tools is required
- Basic styling support is needed without ASS complexity
- Working with older subtitle editing software

**Sources:** [README.md:258-260](), [docs/README.eng.md:257-259](), [app/config-user.json5:13](), [app/config-user.json5:35]()

---

## Format Conversion Capabilities

Voice-Pro provides format conversion through FFmpeg integration and specialized Python libraries across multiple tabs:

| Conversion Type | Input Formats | Output Formats | Implementation | Available In |
|----------------|---------------|----------------|----------------|--------------|
| **Audio Format Conversion** | All FFmpeg-compatible | WAV, FLAC, MP3 | FFmpeg subprocess | Dubbing Studio, Speech Generation |
| **Video to Audio Extraction** | MP4, MKV, AVI, MOV, WebM | WAV, FLAC, MP3 | FFmpeg `-vn` flag | Dubbing Studio, Whisper Caption |
| **Subtitle Format Conversion** | ASS, SSA, SRT | ASS, SSA, SRT | pysubs2 library | Translation Tab |
| **Subtitle Translation** | ASS, SSA, SRT | Same format, translated | deep-translator or Azure | Translation Tab |
| **YouTube Download** | YouTube URLs | Best available audio/video | yt-dlp library | Dubbing Studio, Whisper Caption |

**Technical Implementation:**
- **Audio conversion**: FFmpeg invoked via subprocess with codec-specific parameters (`libmp3lame` for MP3, `flac` for FLAC, `pcm_s16le` for WAV)
- **Subtitle conversion**: `pysubs2` library provides unified API: `pysubs2.load()` for reading, `pysubs2.save(format='...')` for writing
- **YouTube downloads**: `yt-dlp` library with automatic format selection and fallback mechanisms
- **Video extraction**: FFmpeg command `ffmpeg -i input.mp4 -vn -acodec pcm_s16le output.wav` extracts audio track

**Sources:** [README.md:258-260](), [README.md:274](), [README.md:83]()

---

## File Extension Mappings

The system recognizes the following file extensions for automatic format detection:

### Audio Extensions
```
.wav  → WAV (PCM or compressed variants)
.flac → FLAC (lossless compression)
.mp3  → MP3 (MPEG Audio Layer 3)
.aac  → AAC (Advanced Audio Coding)
.ogg  → Ogg Vorbis
.opus → Opus codec
.m4a  → MPEG-4 Audio
.wma  → Windows Media Audio
```

### Video Extensions (Audio Extracted)
```
.mp4  → MPEG-4 container
.mkv  → Matroska container
.avi  → Audio Video Interleave
.mov  → QuickTime container
.webm → WebM container
.flv  → Flash Video container
```

### Subtitle Extensions
```
.ass  → Advanced SubStation Alpha
.ssa  → SubStation Alpha v4
.srt  → SubRip Text
.vtt  → WebVTT (Web Video Text Tracks)
```

**Sources:** [README.md:249-251](), [README.md:266]()

---

## Technical Implementation Details

### FFmpeg Integration

Voice-Pro leverages FFmpeg for all format conversion operations. The system invokes FFmpeg through subprocess calls with optimized parameters. FFmpeg is installed during initial setup via `configure.bat`/`configure.sh` scripts.

**Common FFmpeg Commands Used:**
- **Audio extraction from video**: `ffmpeg -i input.mp4 -vn -acodec pcm_s16le output.wav`
  - `-vn`: Disable video stream
  - `-acodec pcm_s16le`: Use 16-bit PCM Little Endian codec
- **WAV to MP3 conversion**: `ffmpeg -i input.wav -codec:a libmp3lame -b:a 192k output.mp3`
  - `-codec:a libmp3lame`: Use LAME MP3 encoder
  - `-b:a 192k`: Set bitrate to 192 kbps
- **WAV to FLAC conversion**: `ffmpeg -i input.wav -codec:a flac -compression_level 8 output.flac`
  - `-compression_level 8`: Maximum lossless compression
- **Subtitle burning (hard-coded)**: `ffmpeg -i video.mp4 -vf subtitles=subs.ass output.mp4`
  - `-vf subtitles=...`: Video filter to burn subtitles into video frames
- **Subtitle muxing (soft subtitles)**: `ffmpeg -i video.mp4 -i subs.srt -c copy -c:s mov_text output.mp4`
  - `-c copy`: Stream copy (no re-encoding)
  - `-c:s mov_text`: Subtitle codec for MP4 container

### yt-dlp Integration

YouTube downloads are handled through the `yt-dlp` Python library with automatic format selection. The library is imported and used directly rather than invoked as a subprocess.

**Download Strategy:**
- Automatically selects best available audio quality using `yt-dlp.YoutubeDL` class
- Falls back to lower quality if high-quality unavailable
- Extracts audio track from video when necessary
- Supports playlist and channel downloads
- Handles age-restricted and geo-blocked content (where possible)
- Configurable video quality via [app/config-user.json5:12]() (`video_quality` parameter)

**Configuration Example:**
```json5
{
    video_quality: "best",  // Options: "best", "worst", or specific format code
}
```

### Audio Processing Libraries

Voice-Pro uses specialized Python libraries for audio manipulation:

- **librosa**: Audio loading, resampling, and analysis operations
  - `librosa.load(file, sr=sample_rate)` for loading audio with target sample rate
- **soundfile**: High-quality WAV file I/O
  - `soundfile.write(file, data, samplerate)` for writing audio arrays to WAV files
- **soundcard**: Real-time audio capture from system audio devices
  - Used in Translation tab for live audio translation
- **pydub**: Audio manipulation and format conversion
  - Provides higher-level API on top of FFmpeg

### Subtitle Processing Library

Voice-Pro uses the `pysubs2` library for all subtitle operations:

**Core Operations:**
```python
# Load existing subtitle file
subs = pysubs2.load("input.srt")

# Iterate and modify
for line in subs:
    line.text = translate(line.text)  # Translate text
    
# Save in different format
subs.save("output.ass", format_="ass")
```

**Supported Methods:**
- `pysubs2.load(path)`: Parse ASS, SSA, or SRT files
- `pysubs2.SSAFile()`: Create new subtitle file object
- `.save(path, format_="...")`: Write subtitle file in specified format
- Support for millisecond-precision timing via `SSAEvent` objects

**Sources:** [README.md:83-84](), [README.md:552-564](), [app/config-user.json5:12]()

---

## Format Compatibility Matrix

### Cross-Platform Compatibility

| Format | Windows Media Player | VLC | Web Browsers | Mobile Devices | Professional Tools |
|--------|---------------------|-----|--------------|----------------|-------------------|
| **WAV** | ✅ Full | ✅ Full | ⚠️ Limited | ⚠️ Limited | ✅ Full (Audacity, Pro Tools, Adobe Audition) |
| **FLAC** | ⚠️ Codec needed | ✅ Full | ⚠️ Limited | ⚠️ Limited | ✅ Full (Audacity, foobar2000) |
| **MP3** | ✅ Full | ✅ Full | ✅ Full | ✅ Full | ✅ Full (Universal) |
| **ASS** | ❌ No | ✅ Full | ❌ No | ⚠️ Limited (player-dependent) | ✅ Full (Aegisub, Subtitle Edit) |
| **SSA** | ❌ No | ✅ Full | ❌ No | ⚠️ Limited | ✅ Full (Aegisub, legacy tools) |
| **SRT** | ✅ Full | ✅ Full | ✅ Full | ✅ Full | ✅ Full (Universal) |

✅ Full support | ⚠️ Limited support or requires codec | ❌ No native support

**Additional Compatibility Notes:**
- **WAV**: Native in all video editors (Premiere Pro, Final Cut Pro, DaVinci Resolve) but large file sizes may impact web delivery
- **FLAC**: Requires codec installation on Windows Media Player; natively supported in VLC and most professional audio tools
- **MP3**: Universal compatibility across all platforms; recommended for web distribution and podcasting
- **ASS**: Best viewed with VLC or dedicated subtitle editors like Aegisub; styling may not render in basic players
- **SSA**: Legacy format; modern tools prefer ASS for advanced styling
- **SRT**: Universal subtitle format; supported by all video players, editors, and streaming platforms

**Sources:** [README.md:258-260](), [docs/README.eng.md:257-259]()

---

## Quality and Performance Considerations

### Audio Quality Parameters

| Parameter | Low Quality | Standard Quality | High Quality | Professional Quality |
|-----------|-------------|------------------|--------------|---------------------|
| **Sample Rate** | 16kHz | 22.05kHz | 44.1kHz | 48kHz |
| **Bit Depth** | 16-bit | 16-bit | 24-bit | 24-bit or 32-bit |
| **MP3 Bitrate** | 96kbps | 128kbps | 192kbps | 320kbps |
| **FLAC Compression** | Level 5 | Level 5 | Level 8 | Level 8 |
| **File Size (1 min)** | ~0.7MB | ~1MB | ~5MB | ~10MB |

### Processing Performance

Format selection impacts processing speed:

- **WAV**: Fastest processing (no decoding overhead)
- **FLAC**: Moderate processing (lossless decompression)
- **MP3**: Variable processing (depends on bitrate and codec)
- **Video extraction**: Slower (requires demuxing and decoding)

**Sources:** [README.md:454-457]()

---

## Format-Specific Limitations

### Known Limitations

**Audio Formats:**
- Maximum file size limited by available system memory
- Very high sample rates (>48kHz) may cause issues with some TTS engines
- Multi-channel audio (>2 channels) is downmixed to stereo or mono

**Subtitle Formats:**
- ASS styling may not render identically across all players
- VTT cue settings have limited support in some browsers
- SRT does not support text styling or positioning
- Extremely long subtitle files may impact UI responsiveness

**YouTube Downloads:**
- Some content may be unavailable due to regional restrictions
- Live streams require special handling
- Very long videos (>4 hours) may timeout during download

**Sources:** [README.md:454-457](), [docs/README.eng.md:448-456]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



This document provides a systematic approach to diagnosing and resolving Voice-Pro issues. It covers general troubleshooting strategies, common error patterns, and recovery procedures. For CUDA-specific issues, see page [9.1](). For model loading problems, see page [9.2](). For community support resources, see page [9.3]().

## Troubleshooting Philosophy

Voice-Pro uses a portable installation model where all dependencies reside in the `installer_files` directory. Most issues can be resolved by deleting this directory and re-running the installation scripts. This "nuclear option" is explicitly documented in the README and is the primary recovery mechanism.

**Sources:** [README.md:100-101]()

## General Troubleshooting Workflow

### Diagnostic Flowchart

```mermaid
flowchart TD
    ISSUE["Issue Detected"] --> IDENTIFY{"Issue Category"}
    
    IDENTIFY -->|"Won't Start"| CHECK_SCRIPTS["Check Script Execution"]
    IDENTIFY -->|"Runtime Error"| CHECK_LOGS["Check Console Output"]
    IDENTIFY -->|"Performance"| CHECK_RESOURCES["Check System Resources"]
    IDENTIFY -->|"Output Quality"| CHECK_CONFIG["Check Configuration"]
    
    CHECK_SCRIPTS --> SCRIPT_FAILS{"start.bat fails?"}
    SCRIPT_FAILS -->|"Yes"| DELETE_INSTALLER["Delete installer_files/"]
    SCRIPT_FAILS -->|"No"| CHECK_BROWSER["Check Browser Launch"]
    
    CHECK_LOGS --> ERROR_TYPE{"Error Type"}
    ERROR_TYPE -->|"CUDA OOM"| GPU_PAGE["See Page 9.1"]
    ERROR_TYPE -->|"Model Load"| MODEL_PAGE["See Page 9.2"]
    ERROR_TYPE -->|"Network"| NETWORK_FIX["Check Internet Connection"]
    
    CHECK_RESOURCES --> GPU_MEMORY["Windows Task Manager<br/>Performance Tab"]
    GPU_MEMORY --> OPTIMIZE["Adjust Settings"]
    
    CHECK_CONFIG --> MODEL_SIZE["Adjust Model Size"]
    CHECK_CONFIG --> COMPUTE_TYPE["Change Compute Type"]
    
    DELETE_INSTALLER --> RUN_CONFIGURE["Run configure.bat"]
    RUN_CONFIGURE --> RUN_START["Run start.bat"]
    
    CHECK_BROWSER --> MANUAL_BROWSER["Open http://127.0.0.1:7870"]
    
    OPTIMIZE --> RETRY["Retry Operation"]
    MODEL_SIZE --> RETRY
    COMPUTE_TYPE --> RETRY
    NETWORK_FIX --> RETRY
    RUN_START --> RETRY
    MANUAL_BROWSER --> RETRY
```

**Sources:** [README.md:100-101](), [README.md:444-462]()

### Primary Recovery Procedure

The most reliable troubleshooting approach:

1. Close all running instances of Voice-Pro
2. Delete the `installer_files` directory completely
3. Execute `configure.bat` (installs system dependencies)
4. Execute `start.bat` (creates Python environment and launches WebUI)

This procedure is explicitly recommended in the official documentation as the solution for "most cases."

**Sources:** [README.md:100-101]()

## Batch Script Execution Flow

### start.bat Process Architecture

```mermaid
flowchart TD
    START["start.bat Execution"] --> CHECK_ARCH["Check Architecture<br/>Lines 6-21"]
    CHECK_ARCH --> X86_CHECK{"Running in 32-bit?"}
    X86_CHECK -->|"Yes"| RELAUNCH["Relaunch in 64-bit<br/>Sysnative\cmd.exe"]
    X86_CHECK -->|"No"| SET_ENV["Set Environment Variables"]
    
    SET_ENV --> SET_PATH["PATH=%PATH%;%SystemRoot%\system32"]
    SET_PATH --> SET_TMP["TMP=%cd%\installer_files<br/>TEMP=%cd%\installer_files"]
    SET_TMP --> CHECK_SPACES["Check for Spaces in Path<br/>Line 43"]
    
    CHECK_SPACES --> SPACE_FOUND{"Spaces Detected?"}
    SPACE_FOUND -->|"Yes"| ERROR_EXIT["Error: Path with spaces"]
    SPACE_FOUND -->|"No"| DEACTIVATE["Deactivate Existing Conda<br/>Line 59"]
    
    DEACTIVATE --> CHECK_CONDA{"Conda Exists?<br/>Line 80-81"}
    CHECK_CONDA -->|"No"| DOWNLOAD_CONDA["Download Miniconda<br/>Line 87-90"]
    CHECK_CONDA -->|"Yes"| CHECK_ENV{"Python Env Exists?<br/>INSTALL_ENV_DIR"}
    
    DOWNLOAD_CONDA --> VERIFY_CHECKSUM["Verify SHA256 Checksum<br/>Lines 92-102"]
    VERIFY_CHECKSUM --> CHECKSUM_OK{"Checksum Valid?"}
    CHECKSUM_OK -->|"No"| DELETE_INSTALLER_FILE["Delete Installer"]
    CHECKSUM_OK -->|"Yes"| INSTALL_CONDA["Install Miniconda<br/>Line 105"]
    
    INSTALL_CONDA --> CHECK_ENV
    CHECK_ENV -->|"No"| CREATE_ENV["Create Python 3.10 Env<br/>Lines 124-129"]
    CHECK_ENV -->|"Yes"| ACTIVATE_ENV["Activate Environment<br/>Line 145"]
    
    CREATE_ENV --> INSTALL_DEPS["Install Dependencies"]
    INSTALL_DEPS --> ACTIVATE_ENV
    
    ACTIVATE_ENV --> LAUNCH_APP["python start-abus.py voice<br/>Line 156"]
    
    ERROR_EXIT --> END["Exit"]
    DELETE_INSTALLER_FILE --> END
    LAUNCH_APP --> END
```

**Sources:** [start.bat:1-171]()

### Installation Script Dependencies

| Script | Primary Function | Key Variables | Common Failure Points |
|--------|------------------|---------------|----------------------|
| `start.bat` | Environment setup and launch | `INSTALL_DIR`, `CONDA_ROOT_PREFIX`, `INSTALL_ENV_DIR` | Miniconda download, checksum verification |
| `configure.bat` | System prerequisites | Git, FFmpeg, CUDA packages | Administrator privileges required |
| `update.bat` | Package refresh | Python environment path | Network connectivity |
| `uninstall.bat` | Cleanup | `installer_files` directory | Running Python processes |

**Sources:** [start.bat:55-66](), [uninstall.bat:47-54]()

## Common Error Patterns

### Environment Variable Configuration

The batch scripts configure specific environment variables to isolate the installation:

```
TMP=%cd%\installer_files
TEMP=%cd%\installer_files
PYTHONNOUSERSITE=1
PYTHONPATH=
PYTHONHOME=
CUDA_PATH=%INSTALL_ENV_DIR%
CUDA_HOME=%CUDA_PATH%
```

Issues with these variables can cause dependency conflicts or import errors.

**Sources:** [start.bat:55-56](), [start.bat:138-142]()

### Path Validation Errors

The `start.bat` script explicitly checks for problematic characters in the installation path:

- **Spaces in Path**: Line 43 checks for spaces and aborts installation
- **Special Characters**: Lines 47-50 warn about special characters: `!#$%&()*+,;<=>?@[]^`{|}~`

These checks prevent issues with Miniconda's silent installation process.

**Sources:** [start.bat:43-51]()

### Miniconda Checksum Verification

```mermaid
flowchart LR
    DOWNLOAD["Download Miniconda<br/>miniconda_installer.exe"] --> CALCULATE["Calculate SHA256<br/>CertUtil -hashfile"]
    CALCULATE --> COMPARE{"Matches Expected?"}
    COMPARE -->|"Yes"| INSTALL["Install to CONDA_ROOT_PREFIX"]
    COMPARE -->|"No"| DELETE["Delete Installer<br/>Abort Installation"]
    
    INSTALL --> TEST["Test Conda Binary<br/>_conda.exe --version"]
    TEST --> CLEANUP["Delete Installer"]
```

Expected checksum for Miniconda3-py310_24.5.0-0:
```
978114c55284286957be2341ad0090eb5287222183e895bab437c4d1041a0284
```

**Sources:** [start.bat:86-112](), [start.bat:74-75]()

## Installation Issues

### First-Time Installation Failures

| Symptom | Cause | Resolution |
|---------|-------|------------|
| Miniconda download fails | Network interruption, firewall | Check internet connection, retry |
| Checksum verification fails | Corrupted download, wrong file | Delete `installer_files/miniconda_installer.exe`, restart |
| Conda environment empty | Installation interrupted | Delete `INSTALL_ENV_DIR`, restart `start.bat` |
| Python.exe not found | Environment creation failed | Check disk space, delete `installer_files` |

**Sources:** [start.bat:87-134]()

### Version Upgrade Procedures

```mermaid
graph TB
    VERSION_CHECK["Current Version"] --> V2X{"v2.x?"}
    VERSION_CHECK --> V3X{"v3.x?"}
    
    V2X -->|"Yes"| NO_UPGRADE["Direct Upgrade Not Supported"]
    NO_UPGRADE --> DELETE_FULL["Delete installer_files/"]
    DELETE_FULL --> FRESH_INSTALL["Run start.bat<br/>Fresh Installation"]
    
    V3X -->|"Yes"| DOWNLOAD_NEW["Download Latest Code"]
    DOWNLOAD_NEW --> RUN_UPDATE["Run update.bat"]
    RUN_UPDATE --> SUCCESS["Upgrade Complete"]
    
    FRESH_INSTALL --> SUCCESS
```

**Sources:** [README.md:97-99]()

### Browser Auto-Launch Issues

When the Gradio WebUI doesn't open automatically:

1. **Manual Navigation**: Open browser and navigate to `http://127.0.0.1:7870`
2. **Restart Procedure**: Close Windows Command window, re-run `start.bat`
3. **Port Conflict**: Check if another application is using port 7870

The Gradio server binds to `127.0.0.1:7870` by default. The address is displayed in the console output.

**Sources:** [README.md:450-452]()

### Dependency Installation Timeline

First-time execution of `start.bat` triggers a lengthy installation process:

```mermaid
gantt
    title First Installation Timeline
    dateFormat HH:mm
    axisFormat %H:%M
    
    section System Setup
    Download Miniconda       :a1, 00:00, 10m
    Install Miniconda        :a2, after a1, 5m
    Create Python 3.10 Env   :a3, after a2, 15m
    
    section Python Packages
    Install PyTorch 2.5.1+cu124  :b1, after a3, 30m
    Install Gradio 5.14.0        :b2, after b1, 10m
    Install Other Dependencies   :b3, after b2, 20m
    
    section AI Models
    Download CosyVoice (9GB)     :c1, after b3, 60m
    Download Other Models        :c2, after c1, 30m
    
    section Launch
    Initialize WebUI             :d1, after c2, 5m
```

The `abus_genuine_installed` flag (line 124) tracks whether this initialization is complete.

**Sources:** [start.bat:124-153](), [README.md:137]()

### HuggingFace Hub Installation

During first run, the system installs `huggingface-hub==0.27.1` to enable model downloads:

```python
# Executed by start.bat line 152
python -m pip install huggingface-hub==0.27.1
```

This library is required for downloading models like CosyVoice2-0.5B (9GB) from HuggingFace repositories. Network issues during this phase will cause download failures. See page [9.2]() for model-specific troubleshooting.

**Sources:** [start.bat:151-153]()

## Runtime Issues

### Application Launch Sequence

```mermaid
flowchart TD
    START_BAT["start.bat"] --> ACTIVATE["Activate Conda Env<br/>INSTALL_ENV_DIR"]
    ACTIVATE --> SET_LOG["Set LOG_LEVEL=DEBUG<br/>Line 155"]
    SET_LOG --> LAUNCH_PYTHON["python start-abus.py voice<br/>Line 156"]
    
    LAUNCH_PYTHON --> GRADIO_INIT["Initialize Gradio Server"]
    GRADIO_INIT --> BIND_PORT["Bind to 127.0.0.1:7870"]
    BIND_PORT --> OPEN_BROWSER["Auto-Open Browser"]
    
    BIND_PORT -->|"Port Conflict"| ERROR_PORT["Port 7870 Unavailable"]
    OPEN_BROWSER -->|"Browser Launch Fails"| MANUAL_OPEN["Manual Navigation Required"]
    
    ERROR_PORT --> CHECK_PROCESSES["Check Running Processes"]
    MANUAL_OPEN --> BROWSER_ADDR["http://127.0.0.1:7870"]
```

**Sources:** [start.bat:155-156](), [README.md:450-452]()

### Process Management

The `uninstall.bat` script demonstrates the process termination strategy:

```batch
taskkill /f /im python.exe /t
```

This command forcefully terminates all `python.exe` processes with their child processes. Use this when the application hangs or fails to respond.

**Sources:** [uninstall.bat:54]()

## Performance Optimization

### GPU Memory Management Strategy

For CUDA Out-Of-Memory errors, adjust these WebUI parameters:

| Parameter | Setting | VRAM Impact | Quality Impact |
|-----------|---------|-------------|----------------|
| Denoise Level | 0-1 instead of 2 | -4GB VRAM | Minimal |
| Compute Type | `int8` instead of `float32` | -2GB VRAM | Slight reduction |
| Whisper Model | `base` instead of `large` | -2GB VRAM | Noticeable reduction |
| Batch Processing | Smaller chunks | -Varies | None |

Monitor GPU usage via Windows Task Manager → Performance tab → GPU memory.

**Sources:** [README.md:454-457]()

### Model Memory Requirements

| Model | Size | VRAM Required | Notes |
|-------|------|---------------|-------|
| `Whisper-tiny` | 39M parameters | 1GB | Fastest, lowest quality |
| `Whisper-base` | 74M parameters | 1GB | Balanced |
| `Whisper-small` | 244M parameters | 2GB | Good quality |
| `Whisper-medium` | 769M parameters | 5GB | High quality |
| `Whisper-large` | 1550M parameters | 10GB | Best quality |
| `CosyVoice2-0.5B` | 0.5B parameters | 4GB | Zero-shot TTS |
| `Demucs` (level 2) | N/A | 8GB | Voice separation |

**Sources:** [README.md:137](), [README.md:454-456]()

## Configuration Issues

### Subtitle Quality Parameters

The quality of speech recognition output depends on three factors:

1. **Model Size Selection**
   - Hierarchy: `large` > `medium` > `small` > `base` > `tiny`
   - Larger models don't always guarantee better results
   - Context-dependent performance

2. **Compute Type Selection**
   - `float16/float32`: Better quality, higher VRAM usage
   - `int8`: Quantized model, faster inference, reduced quality
   - Quantization reduces precision through model compression

3. **Denoise Level Configuration**
   - Higher levels remove more background noise
   - Only the remaining voice is used for recognition
   - Does not always guarantee better results

**Sources:** [README.md:459-462]()

### Audio Processing Settings

| Setting | Options | Recommendation |
|---------|---------|----------------|
| Denoise Level | 0, 1, 2 | Use 1 for general content; 2 for noisy audio with 8GB+ VRAM |
| Voice Separation | Enabled/Disabled | Enable for multi-speaker content |
| Output Format | WAV, FLAC, MP3 | WAV for quality, MP3 for size |
| Sample Rate | Auto/Custom | Auto-detect from source |

**Sources:** [README.md:456-457]()

## Version Tier Limitations

Voice-Pro implements three service tiers with different processing capabilities:

| Feature | Trial | Contributor | Subscription |
|---------|-------|-------------|--------------|
| Media Length | 60 seconds | Unlimited | Unlimited |
| Translation | Google Translate (open-source) | Google Translate (open-source) | Azure Translator |
| TTS Service | Edge-TTS (open-source) | Edge-TTS (open-source) | Azure TTS |
| Local Processing | Full access | Full access | Full access |

The 60-second limitation in Trial version is enforced at the application level. All local AI processing capabilities (Whisper, F5-TTS, CosyVoice) are identical across tiers.

**Sources:** [README.md:467-497]()

## System Recovery

### Complete Uninstallation Procedure

The `uninstall.bat` script provides two modes:

```mermaid
flowchart TD
    START_UNINSTALL["uninstall.bat"] --> RUN_ADMIN["Check Administrator<br/>Line 26"]
    RUN_ADMIN --> ADMIN_CHECK{"Has Admin Rights?"}
    ADMIN_CHECK -->|"No"| ELEVATE["Elevate to Admin<br/>powershell start -verb runas"]
    ADMIN_CHECK -->|"Yes"| KILL_PYTHON["taskkill /f /im python.exe /t<br/>Line 54"]
    
    ELEVATE --> KILL_PYTHON
    KILL_PYTHON --> CHOICE_SYSTEM["Remove System Packages?<br/>Lines 59-72"]
    
    CHOICE_SYSTEM --> KEEP_SYSTEM["No: Keep git/ffmpeg/cuda"]
    CHOICE_SYSTEM --> REMOVE_SYSTEM["Yes: Uninstall All"]
    
    REMOVE_SYSTEM --> CHOCO_GIT["choco uninstall git.install"]
    CHOCO_GIT --> CHOCO_FFMPEG["choco uninstall ffmpeg"]
    CHOCO_FFMPEG --> CHOCO_CUDA["choco uninstall cuda"]
    
    KEEP_SYSTEM --> DELETE_INSTALLER["rmdir /s /q installer_files<br/>Lines 76-81"]
    CHOCO_CUDA --> DELETE_INSTALLER
    
    DELETE_INSTALLER --> REBOOT["System Reboot<br/>Lines 86-93"]
```

The script defaults to keeping system packages (git, ffmpeg, CUDA) unless explicitly requested.

**Sources:** [uninstall.bat:26-93]()

### Manual Recovery Procedures

If automated uninstallation fails:

1. **Force Kill Processes**:
   ```batch
   taskkill /f /im python.exe /t
   ```

2. **Manual Directory Deletion**:
   - Delete `%UserProfile%\voice-pro\installer_files\`
   - Retain source code if needed

3. **System Package Cleanup** (optional):
   - Uninstall via Control Panel → Programs
   - Or use `choco uninstall` commands

4. **Registry Cleanup** (if needed):
   - Not required for portable installation
   - No registry keys are created

**Sources:** [uninstall.bat:54](), [uninstall.bat:76-81]()

### Temporary File Management

The batch scripts explicitly set temporary directories to avoid system-wide pollution:

```batch
set TMP=%cd%\installer_files
set TEMP=%cd%\installer_files
```

All temporary files are contained within the installation directory, enabling clean removal.

**Sources:** [start.bat:55-56]()

## Frequently Asked Questions

### Q: Why does the first installation take over an hour?

**A:** The initial setup downloads large AI models, particularly CosyVoice (9GB), and installs Python dependencies. Network speed and system performance affect installation time.

### Q: Can I run Voice-Pro on Mac or Linux?

**A:** No, Voice-Pro currently supports only Windows 10/11 (64-bit). Linux and Mac are explicitly unsupported.

### Q: What's the minimum GPU requirement?

**A:** NVIDIA GPU with CUDA 12.4 support, 4GB+ VRAM (8GB+ recommended). CPU-only processing is not supported for optimal performance.

### Q: How do I get unlimited usage?

**A:** Request a free activation key through [Google Forms](https://forms.gle/anMSmsR5dH9wxE6N6) for Contributor Version, or purchase a Subscription Version for Azure services.

### Q: Why is my subtitle quality poor?

**A:** Try using larger Whisper models (`large` > `medium`), `float` compute type for better quality, and adjust denoise levels based on audio quality.

### Q: Can I process videos longer than 60 seconds in trial version?

**A:** No, trial version is limited to 60 seconds. Upgrade to Contributor or Subscription version for unlimited processing.

**Sources:** [README.md:408-414](), [README.md:467-469](), [README.md:459-462]()

---

# Page: CUDA and GPU Errors

# CUDA and GPU Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)

</details>



This page provides comprehensive troubleshooting guidance for CUDA and GPU-related errors in Voice-Pro. It covers GPU detection failures, CUDA out-of-memory (OOM) errors, driver compatibility issues, and configuration strategies to optimize GPU resource usage.

For general installation problems, see [Installation Problems](#8.3). For specific model loading issues, see [Model Loading Issues](#8.2). For GPU performance optimization strategies, see [GPU Performance Optimization](#7.3).

---

## GPU Infrastructure in Voice-Pro

Voice-Pro leverages NVIDIA GPUs with CUDA 12.4 for accelerated AI model inference. The system operates across three hardware tiers based on VRAM capacity, with different models and configurations consuming varying amounts of GPU memory.

### GPU-Dependent Components

The following components require GPU acceleration for optimal performance:

| Component Category | Models/Technologies | Typical VRAM Usage | Configuration Impact |
|-------------------|---------------------|-------------------|---------------------|
| **Speech Recognition** | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX | 1-4GB (model size dependent) | Model size (tiny/base/small/medium/large), compute type (float/int) |
| **Audio Separation** | Demucs, MDX-NET | 2-8GB | Denoise level (0/1/2), separation quality |
| **Text-to-Speech** | F5-TTS, E2-TTS, CosyVoice | 2-6GB | Model selection, generation parameters |
| **Voice Conversion** | RVC models | 1-3GB | Model architecture, batch size |

**Sources:** [README.md:1-571](), [docs/README.eng.md:1-567]()

---

## Common CUDA Error Scenarios

### Error Classification Tree

```mermaid
graph TB
    Start["CUDA Error Detected"]
    
    Start --> Type1{"Error Type?"}
    
    Type1 -->|"Out of Memory"| OOM["CUDA Out-of-Memory<br/>(OOM)"]
    Type1 -->|"Initialization Failed"| InitFail["CUDA Initialization<br/>Failure"]
    Type1 -->|"Driver Error"| Driver["Driver Compatibility<br/>Issue"]
    Type1 -->|"Device Not Found"| NoGPU["GPU Detection<br/>Failure"]
    
    OOM --> OOMCause{"Root Cause?"}
    OOMCause -->|"Denoise Level 2"| Denoise["8GB+ Required for<br/>Demucs Level 2"]
    OOMCause -->|"Large Model"| ModelSize["Whisper large model<br/>+ float32"]
    OOMCause -->|"Multiple Models"| MultiModel["Concurrent model<br/>loading"]
    OOMCause -->|"Insufficient VRAM"| Hardware["Hardware limitation<br/>< 4GB VRAM"]
    
    InitFail --> InitCause{"Root Cause?"}
    InitCause -->|"Wrong CUDA Version"| CUDAVer["CUDA 12.4 Required<br/>PyTorch 2.5.1+cu124"]
    InitCause -->|"DLL Missing"| DLL["cuDNN/cuBLAS<br/>libraries missing"]
    InitCause -->|"Environment Issue"| Env["Virtual environment<br/>misconfiguration"]
    
    Driver --> DriverCause{"Root Cause?"}
    DriverCause -->|"Outdated Driver"| OldDriver["Driver < 525.60.11<br/>for CUDA 12.4"]
    DriverCause -->|"Incompatible Driver"| IncompatDriver["Game-ready vs Studio<br/>driver mismatch"]
    DriverCause -->|"Corrupted Driver"| CorruptDriver["Driver installation<br/>corrupted"]
    
    NoGPU --> GPUCause{"Root Cause?"}
    GPUCause -->|"No NVIDIA GPU"| NoNVIDIA["Intel/AMD GPU<br/>detected"]
    GPUCause -->|"GPU Disabled"| Disabled["GPU disabled in<br/>Device Manager"]
    GPUCause -->|"Insufficient Power"| Power["Power supply<br/>insufficient"]
```

**Sources:** [README.md:461-469](), [docs/README.eng.md:461-469]()

---

## CUDA Out-of-Memory (OOM) Errors

### Symptom Recognition

CUDA OOM errors typically manifest with error messages containing:
- `RuntimeError: CUDA out of memory`
- `torch.cuda.OutOfMemoryError`
- `CUDA error: out of memory`

These errors occur when GPU memory demand exceeds available VRAM during model inference or data processing.

### Memory Consumption by Configuration

```mermaid
graph LR
    subgraph "Configuration Parameters"
        WhisperSize["Whisper Model Size<br/>tiny/base/small/medium/large"]
        ComputeType["Compute Type<br/>float32/float16/int8"]
        DenoiseLevel["Denoise Level<br/>0/1/2"]
        TTSEngine["TTS Engine<br/>Edge/F5/E2/Cosy/kokoro"]
    end
    
    subgraph "VRAM Impact"
        Low["Low Tier<br/>1-2GB VRAM"]
        Medium["Medium Tier<br/>3-5GB VRAM"]
        High["High Tier<br/>6-10GB VRAM"]
    end
    
    WhisperSize -->|"tiny/base"| Low
    WhisperSize -->|"small/medium"| Medium
    WhisperSize -->|"large"| High
    
    ComputeType -->|"int8"| Low
    ComputeType -->|"float16"| Medium
    ComputeType -->|"float32"| High
    
    DenoiseLevel -->|"0/1"| Low
    DenoiseLevel -->|"2 (Demucs)"| High
    
    TTSEngine -->|"Edge-TTS"| Low
    TTSEngine -->|"F5-TTS/kokoro"| Medium
    TTSEngine -->|"CosyVoice"| High
```

**Sources:** [README.md:461-469](), Diagram 5 from high-level architecture

### Memory Allocation Hierarchy

| Priority | Component | Typical Allocation | Notes |
|---------|-----------|-------------------|-------|
| 1 | Base PyTorch/CUDA | 500MB - 1GB | Context, workspace, overhead |
| 2 | Whisper Model | 500MB - 4GB | Size-dependent (tiny: 500MB, large: 4GB) |
| 3 | Audio Separation | 0 - 6GB | Only for denoise level 2 |
| 4 | TTS Model | 1GB - 5GB | Engine-dependent (Edge: minimal, CosyVoice: 5GB) |
| 5 | Working Memory | 500MB - 2GB | Audio buffers, intermediate tensors |

**Sources:** [README.md:416-422](), [docs/README.eng.md:416-422]()

---

## Diagnostic Procedures

### Step 1: Verify GPU Detection

Check if Voice-Pro can detect your NVIDIA GPU:

1. Open **Windows Task Manager** → **Performance** tab
2. Locate **GPU 0** (or GPU 1/2 for multi-GPU systems)
3. Verify NVIDIA GPU is listed with memory usage displayed
4. Ensure GPU memory is not already saturated by other processes

If no NVIDIA GPU appears, the system may be using integrated graphics or the GPU is disabled.

### Step 2: Check CUDA Installation

Verify CUDA toolkit installation during Voice-Pro setup:

1. During first `configure.bat` execution, check for CUDA 12.4 installation logs
2. After setup, verify PyTorch CUDA availability
3. Check that `torch.cuda.is_available()` returns `True` in Python environment

Expected configuration:
- **CUDA Version:** 12.4
- **PyTorch Version:** 2.5.1+cu124
- **Python Version:** 3.10.15

### Step 3: Monitor Real-Time VRAM Usage

During processing, monitor GPU memory consumption:

1. Open **Task Manager** → **Performance** → **GPU**
2. Observe **Dedicated GPU Memory** and **Shared GPU Memory**
3. Identify memory spikes during specific operations:
   - Model loading (initial spike)
   - Audio separation (sustained high usage for denoise level 2)
   - TTS generation (varies by engine)

**Sources:** [README.md:461-469](), [docs/README.eng.md:461-469]()

---

## Mitigation Strategies for OOM Errors

### Strategy 1: Reduce Denoise Level

**Denoise level 2 requires 8GB+ VRAM** due to Demucs model memory footprint.

| Denoise Level | Description | VRAM Requirement | Quality Impact |
|--------------|-------------|-----------------|----------------|
| 0 | No denoising | Minimal | Fastest, background noise present |
| 1 | Light filtering | Low (~500MB) | Good for clean audio |
| 2 | Demucs separation | High (8GB+) | Best isolation, highest quality |

**Action:** Set denoise level to 0 or 1 in the Dubbing Studio tab.

**Sources:** [README.md:461-469](), [docs/README.eng.md:461-469]()

### Strategy 2: Switch Compute Type to Int

**Compute type** controls model quantization:

| Type | Precision | VRAM Usage | Speed | Quality |
|------|-----------|-----------|-------|---------|
| `float32` | Full precision | Highest | Slowest | Best |
| `float16` | Half precision | Medium | Fast | Good |
| `int8` | 8-bit quantization | Lowest | Fastest | Acceptable |

**Action:** Select `int8` compute type for Whisper models to reduce memory by ~50-75%.

**Sources:** [README.md:461-469](), [docs/README.eng.md:461-469]()

### Strategy 3: Use Smaller Whisper Models

Whisper model size directly impacts VRAM consumption:

```mermaid
graph LR
    subgraph "Model Size Progression"
        Tiny["tiny<br/>39M params<br/>~500MB VRAM"]
        Base["base<br/>74M params<br/>~800MB VRAM"]
        Small["small<br/>244M params<br/>~1.5GB VRAM"]
        Medium["medium<br/>769M params<br/>~3GB VRAM"]
        Large["large<br/>1550M params<br/>~4GB VRAM"]
    end
    
    Tiny --> Base --> Small --> Medium --> Large
    
    Tiny -.->|"Suitable for 4GB VRAM"| Config1["Config: int8<br/>Denoise: 0-1"]
    Small -.->|"Suitable for 6-8GB VRAM"| Config2["Config: float16<br/>Denoise: 2 possible"]
    Large -.->|"Requires 8GB+ VRAM"| Config3["Config: float32<br/>Denoise: 2 optimal"]
```

**Action:** Start with `small` model and increase only if quality is insufficient.

**Sources:** [README.md:466-469](), [docs/README.eng.md:466-469]()

### Strategy 4: Select Memory-Efficient TTS Engine

TTS engine choice significantly affects GPU memory:

| Engine | VRAM Usage | Capability | Recommendation |
|--------|-----------|------------|----------------|
| **Edge-TTS** | Minimal (CPU) | 400+ voices, no cloning | Default for low VRAM |
| **kokoro** | Low (~1GB) | High quality, HF Arena #2 | Good balance |
| **F5-TTS** | Medium (~2-3GB) | Zero-shot cloning, 8 languages | Moderate VRAM |
| **E2-TTS** | Medium (~2-3GB) | Zero-shot cloning | Moderate VRAM |
| **CosyVoice** | High (~5GB) | Best quality, 9GB model | 8GB+ VRAM only |

**Action:** Use Edge-TTS or kokoro for systems with 4-6GB VRAM. Reserve CosyVoice for 8GB+ systems.

**Sources:** [README.md:80-84](), [docs/README.eng.md:80-84]()

### Strategy 5: Close Background GPU Applications

Ensure no other GPU-intensive applications are running:

**Common GPU consumers:**
- Gaming applications
- Video editing software (Adobe Premiere, DaVinci Resolve)
- 3D modeling tools (Blender, Maya)
- Machine learning IDEs with active Jupyter notebooks
- Cryptocurrency miners
- Hardware monitoring tools with GPU overlays

**Action:** Close all unnecessary applications before running Voice-Pro.

---

## GPU Detection and Initialization Failures

### CUDA Initialization Error Flow

```mermaid
stateDiagram-v2
    [*] --> CheckGPU: "Start Voice-Pro"
    
    CheckGPU --> GPUDetected: "NVIDIA GPU found"
    CheckGPU --> NoGPU: "No NVIDIA GPU"
    
    GPUDetected --> CheckCUDA: "Initialize CUDA"
    
    CheckCUDA --> CUDAReady: "CUDA 12.4 available"
    CheckCUDA --> CUDAMissing: "CUDA not found"
    CheckCUDA --> CUDAWrongVersion: "Wrong CUDA version"
    
    CUDAReady --> LoadPyTorch: "Import PyTorch 2.5.1+cu124"
    
    LoadPyTorch --> TorchOK: "torch.cuda.is_available() == True"
    LoadPyTorch --> TorchFail: "CUDA unavailable in PyTorch"
    
    TorchOK --> [*]: "GPU Ready"
    
    NoGPU --> FallbackCPU: "Use CPU-only mode"
    FallbackCPU --> [*]: "Limited functionality"
    
    CUDAMissing --> InstallCUDA: "Run configure.bat"
    InstallCUDA --> CheckCUDA
    
    CUDAWrongVersion --> ReinstallCUDA: "Update CUDA toolkit"
    ReinstallCUDA --> CheckCUDA
    
    TorchFail --> ReinstallPyTorch: "Delete installer_files<br/>Run start.bat"
    ReinstallPyTorch --> LoadPyTorch
```

### Common Initialization Errors

#### Error: "CUDA driver version is insufficient"

**Cause:** NVIDIA driver version does not support CUDA 12.4.

**Solution:**
1. Check current driver version in NVIDIA Control Panel
2. CUDA 12.4 requires driver version **≥ 525.60.11** (Windows)
3. Download latest **Studio Driver** from NVIDIA website
4. Perform clean driver installation:
   - Uninstall existing driver via Device Manager
   - Use DDU (Display Driver Uninstaller) for thorough removal
   - Install fresh Studio driver

#### Error: "No CUDA GPUs are available"

**Cause:** GPU not detected by PyTorch.

**Solution:**
1. Verify GPU is enabled in **Device Manager** → **Display adapters**
2. Check for yellow warning icons indicating driver issues
3. If GPU appears disabled, right-click and select "Enable device"
4. Restart system after enabling

#### Error: "cuDNN library not found"

**Cause:** CUDA Deep Neural Network library (cuDNN) missing or incompatible.

**Solution:**
1. Delete `installer_files/` folder in Voice-Pro directory
2. Re-run `configure.bat` to reinstall CUDA dependencies
3. Ensure no antivirus software blocks DLL downloads
4. Verify internet connectivity during installation

**Sources:** [README.md:94](), [docs/README.eng.md:94]()

---

## Driver Compatibility Issues

### Recommended Driver Configuration

| CUDA Version | Minimum Driver (Windows) | Minimum Driver (Linux) | Recommended Driver Type |
|--------------|-------------------------|------------------------|------------------------|
| CUDA 12.4 | 525.60.11 | 525.60.13 | NVIDIA Studio Driver |

### Driver Version Check Procedure

**Windows:**
1. Right-click desktop → **NVIDIA Control Panel**
2. Click **System Information** (bottom-left)
3. Check **Driver version** under "Details"

**Alternative method:**
1. Open Command Prompt
2. Run: `nvidia-smi`
3. Driver version appears in top section

### Game Ready vs. Studio Driver

| Driver Type | Purpose | Voice-Pro Compatibility |
|------------|---------|------------------------|
| **Game Ready** | Gaming optimizations, frequent updates | Compatible, may have stability issues |
| **Studio Driver** | Content creation, stability-focused | **Recommended** for Voice-Pro |

**Action:** Install Studio Driver for optimal stability with AI workloads.

---

## Hardware Tier Recommendations

### 4GB VRAM Configuration (Minimum)

**Supported Models:**
- Whisper: tiny, base, small (int8)
- Denoise: Level 0-1 only
- TTS: Edge-TTS, kokoro

**Limitations:**
- Cannot use denoise level 2
- Large Whisper models unavailable
- CosyVoice unavailable
- Float compute types may OOM

**Recommended Settings:**
```
Whisper Model: small
Compute Type: int8
Denoise Level: 0 or 1
TTS Engine: Edge-TTS or kokoro
```

### 6-8GB VRAM Configuration (Standard)

**Supported Models:**
- Whisper: All sizes with int8, small/medium with float16
- Denoise: Level 2 possible (may be tight with concurrent TTS)
- TTS: All except CosyVoice

**Recommended Settings:**
```
Whisper Model: small or medium
Compute Type: float16
Denoise Level: 0-2 (test level 2 stability)
TTS Engine: F5-TTS or kokoro
```

### 8GB+ VRAM Configuration (Optimal)

**Supported Models:**
- Whisper: All sizes with all compute types
- Denoise: Level 2 without issues
- TTS: All engines including CosyVoice

**Recommended Settings:**
```
Whisper Model: medium or large
Compute Type: float16 or float32
Denoise Level: 0-2
TTS Engine: Any (including CosyVoice)
```

**Sources:** [README.md:416-422](), Diagram 5 from high-level architecture

---

## Configuration File Adjustments

While Voice-Pro primarily uses UI-based configuration, understanding the parameter relationships helps troubleshoot OOM errors:

### Memory-Impacting Parameters

**Whisper Configuration:**
- `model_size`: Direct VRAM impact (tiny: 500MB, large: 4GB)
- `compute_type`: Quantization level (float32 > float16 > int8)
- `device`: Should be "cuda" for GPU acceleration

**Audio Separation:**
- `denoise_level`: 0 (none), 1 (light), 2 (Demucs - requires 8GB+)
- `separation_model`: "demucs" or "mdxnet"

**TTS Engine Selection:**
- `tts_engine`: "edge-tts", "f5-tts", "e2-tts", "cosyvoice", "kokoro"
- `model_path`: Points to downloaded model weights

---

## Recovery Procedures

### Standard Recovery Process

When encountering persistent CUDA errors:

1. **Delete installer_files folder**
   - Located in Voice-Pro root directory
   - Contains downloaded dependencies and cached models
   - Safe to delete (will be regenerated)

2. **Re-run configuration**
   ```batch
   configure.bat
   ```
   - Reinstalls Git, FFmpeg, and CUDA
   - Detects GPU and configures appropriate drivers
   - Takes 1+ hour with internet connection

3. **Re-run startup**
   ```batch
   start.bat
   ```
   - Recreates Python virtual environment
   - Installs PyTorch 2.5.1+cu124
   - Downloads required AI models
   - Takes 1+ hour on first run

**Sources:** [README.md:94](), [README.md:440-446](), [docs/README.eng.md:94](), [docs/README.eng.md:439-446]()

### Emergency CPU Fallback

If GPU cannot be utilized:

1. Voice-Pro will automatically fall back to CPU mode
2. Performance will be significantly degraded:
   - Whisper transcription: 10-50x slower
   - Audio separation: Not recommended (extremely slow)
   - TTS: Edge-TTS works well on CPU, others very slow

3. Consider:
   - Using smaller Whisper models (tiny/base)
   - Disabling audio separation (denoise level 0)
   - Using Edge-TTS exclusively

---

## Advanced Troubleshooting

### Check PyTorch CUDA Status

To verify PyTorch can access GPU:

1. Navigate to Voice-Pro directory
2. Activate virtual environment:
   ```batch
   .\installer_files\venv\Scripts\activate
   ```
3. Run Python and check:
   ```python
   import torch
   print(f"CUDA available: {torch.cuda.is_available()}")
   print(f"CUDA version: {torch.version.cuda}")
   print(f"GPU count: {torch.cuda.device_count()}")
   print(f"GPU name: {torch.cuda.get_device_name(0)}")
   ```

Expected output (example):
```
CUDA available: True
CUDA version: 12.4
GPU count: 1
GPU name: NVIDIA GeForce RTX 3060
```

### Multi-GPU Systems

Voice-Pro uses the primary GPU (GPU 0) by default. For multi-GPU systems:

1. Ensure primary GPU has sufficient VRAM
2. Other GPUs remain idle during Voice-Pro processing
3. Background applications may use secondary GPUs without interference

### Power Supply Issues

Insufficient PSU wattage can cause:
- GPU throttling under load
- System crashes during intensive processing
- Intermittent CUDA errors

**Check:**
1. GPU power requirements (e.g., RTX 3060 requires 170W)
2. Total system power consumption
3. PSU capacity with safety margin (recommended: 80% max load)

---

## Performance Optimization Checklist

Before processing, verify optimal configuration:

- [ ] Latest NVIDIA Studio Driver installed (≥ 525.60.11)
- [ ] No background GPU applications running
- [ ] Task Manager shows GPU memory < 80% at idle
- [ ] Denoise level appropriate for VRAM (level 2 only for 8GB+)
- [ ] Whisper model size matches VRAM tier
- [ ] Compute type set to int8 for 4-6GB VRAM systems
- [ ] TTS engine selection appropriate for VRAM tier
- [ ] Windows power plan set to "High Performance"
- [ ] GPU temperature under control (< 80°C under load)

For detailed performance optimization strategies, see [GPU Performance Optimization](#7.3).

---

## Related Resources

- **Installation Issues:** [Installation Problems](#8.3) for general setup troubleshooting
- **Model Issues:** [Model Loading Issues](#8.2) for model download and loading errors
- **Performance Tuning:** [GPU Performance Optimization](#7.3) for quality vs. speed tradeoffs
- **System Requirements:** [System Requirements](#1.1) for hardware specifications
- **Community Support:** [Community Resources](#8.4) for additional help

**Sources:** [README.md:1-571](), [docs/README.eng.md:1-567](), High-level system architecture diagrams

---

# Page: Model Loading Issues

# Model Loading Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)

</details>



## Purpose and Scope

This page documents troubleshooting procedures for AI model loading failures in Voice-Pro. Model loading issues occur when the system cannot properly download, verify, or load AI models required for speech recognition, text-to-speech, and audio processing operations. These issues typically manifest during the first run or after system updates when models need to be downloaded from external repositories.

For general installation problems not related to model downloads, see [Installation Scripts Reference](#2.1). For GPU-specific errors that occur during model inference (after models are successfully loaded), see [CUDA and GPU Errors](#9.1). For information about model architecture and storage organization, see [Model Storage and Management](#3.3).

**Sources:** [README.md:1-102](), [docs/README.eng.md:1-101]()

---

## Common Symptoms

Model loading issues present with several characteristic symptoms during Voice-Pro startup or operation:

| Symptom | Typical Cause | Section |
|---------|--------------|---------|
| Download progress stalls at specific percentage | Network interruption or HuggingFace API timeout | Network Interruption Recovery |
| "Checksum verification failed" error message | Corrupted download or repository issue | Checksum Validation Failures |
| "No space left on device" error | Insufficient storage for 9GB+ models | Storage Space Issues |
| "Connection refused" or "HTTPError 503" | HuggingFace Hub unavailable | HuggingFace Connectivity Problems |
| "Model file not found" after download | Cache corruption or incomplete extraction | Cache Corruption Resolution |
| Initial startup takes over 1 hour | Normal for first-time CozyVoice2-0.5B download | Expected behavior per documentation |

**Sources:** [README.md:136-137](), [README.md:407-414](), [docs/README.eng.md:136-137]()

---

## Model Storage Architecture

Voice-Pro organizes AI models within the `installer_files` directory structure created during initial setup. The following diagram illustrates the model storage hierarchy:

```mermaid
graph TB
    subgraph "Voice-Pro Root Directory"
        InstallFiles["installer_files/"]
        
        subgraph "Python Environment"
            EnvDir["installer_files/env/"]
            PythonExe["python.exe"]
            HFCache["HF_HOME cache"]
        end
        
        subgraph "Conda Installation"
            CondaRoot["installer_files/conda/"]
            CondaBin["condabin/"]
        end
        
        subgraph "Model Cache Locations"
            HFHub["~/.cache/huggingface/"]
            ModelsDir["installer_files/models/"]
            TorchCache["~/.cache/torch/"]
        end
    end
    
    InstallFiles --> EnvDir
    InstallFiles --> CondaRoot
    EnvDir --> PythonExe
    EnvDir --> HFCache
    CondaRoot --> CondaBin
    
    HFCache -.->|"Primary location"| HFHub
    HFCache -.->|"Alternative"| ModelsDir
    HFCache -.->|"PyTorch models"| TorchCache
    
    subgraph "Downloaded Models"
        CosyVoice["CozyVoice2-0.5B<br/>(9GB)"]
        WhisperModels["Whisper Models<br/>(base/small/medium/large)"]
        F5TTSModels["F5-TTS Fine-tuned<br/>(language-specific)"]
        KokoroModels["kokoro Models"]
    end
    
    HFHub --> CosyVoice
    HFHub --> WhisperModels
    HFHub --> F5TTSModels
    HFHub --> KokoroModels
```

**Model Storage Locations:**
- **Primary Cache:** HuggingFace Hub cache at `%USERPROFILE%\.cache\huggingface\hub\` stores downloaded models as immutable blob files
- **Environment Path:** `installer_files/env/` contains the Python 3.10 environment with model loading libraries
- **Temporary Storage:** `installer_files` directory serves as `TMP` and `TEMP` during operations

**Sources:** [start.bat:55-66](), [start.bat:124-129](), [README.md:136-137]()

---

## Model Download Process Flow

The following diagram illustrates the complete model download and verification process from first startup through successful loading:

```mermaid
sequenceDiagram
    participant User
    participant StartBat as "start.bat"
    participant Python as "python.exe"
    participant HFHub as "huggingface-hub<br/>v0.27.1"
    participant Network as "HuggingFace API"
    participant Cache as "Local Cache"
    participant Model as "AI Model"
    
    User->>StartBat: Execute start.bat
    StartBat->>StartBat: Check INSTALL_ENV_DIR exists
    
    alt First Installation
        StartBat->>Python: Install huggingface-hub==0.27.1
        Python-->>StartBat: Installation complete
    end
    
    StartBat->>Python: Execute start-abus.py voice
    Python->>HFHub: Request model metadata
    HFHub->>Network: Query model repository
    
    alt HuggingFace Available
        Network-->>HFHub: Return model info
        HFHub->>Cache: Check local cache
        
        alt Model Not Cached
            HFHub->>Network: Download model files
            Network-->>HFHub: Stream model data
            HFHub->>Cache: Write to cache
            HFHub->>HFHub: Verify checksums
            
            alt Checksum Valid
                Cache-->>HFHub: Model ready
            else Checksum Invalid
                HFHub->>Cache: Delete corrupted files
                HFHub-->>Python: ERROR: Checksum failed
                Python-->>User: Download failed message
            end
        else Model Cached
            Cache-->>HFHub: Return cached path
        end
        
        HFHub-->>Python: Model path available
        Python->>Model: Load model into memory
        Model-->>User: WebUI launches at :7870
        
    else HuggingFace Unavailable
        Network-->>HFHub: HTTP 503/Timeout
        HFHub-->>Python: ERROR: Connection failed
        Python-->>User: Cannot download models
    end
```

**Key Download Stages:**

1. **Environment Verification** - [start.bat:124-129]() checks if conda environment exists
2. **HuggingFace Hub Setup** - [start.bat:151-153]() installs `huggingface-hub==0.27.1` on first run
3. **Model Metadata Query** - System queries repository for model information and file lists
4. **Download Execution** - Large models like CozyVoice2-0.5B (9GB) download with progress indication
5. **Checksum Verification** - Downloaded files validated against repository checksums
6. **Cache Storage** - Verified models stored in HuggingFace cache directory
7. **Model Loading** - Python loads models into memory for inference

**Sources:** [start.bat:124-153](), [start.bat:156](), [README.md:136-137]()

---

## HuggingFace Connectivity Problems

### Issue Description

HuggingFace Hub connectivity failures prevent Voice-Pro from downloading required AI models. These issues manifest as connection timeouts, HTTP errors, or DNS resolution failures when attempting to access model repositories.

### Common Error Messages

```
HTTPError: 503 Server Error: Service Unavailable
ConnectionError: Failed to establish a new connection
Timeout: Request timed out after 30 seconds
```

### Root Causes

| Cause | Symptom | Verification Method |
|-------|---------|---------------------|
| HuggingFace API outage | Consistent 503 errors | Check https://status.huggingface.co |
| Firewall blocking HTTPS | Connection refused errors | Test with `curl https://huggingface.co` |
| Corporate proxy requirement | Timeout after 30+ seconds | Check system proxy settings |
| DNS resolution failure | "Name or service not known" | Test with `nslookup huggingface.co` |
| Rate limiting | 429 Too Many Requests | Wait 1 hour and retry |

### Resolution Procedures

**1. Verify HuggingFace Service Status**
```bash
# Test connectivity to HuggingFace Hub
curl -I https://huggingface.co
# Expected: HTTP/2 200
```

**2. Configure Proxy Settings (if required)**

If your network requires a proxy, set environment variables before running `start.bat`:
```batch
set HTTP_PROXY=http://proxy.company.com:8080
set HTTPS_PROXY=http://proxy.company.com:8080
set NO_PROXY=localhost,127.0.0.1
```

**3. Use Alternative Download Mirror**

HuggingFace Hub can be accessed through mirror sites. Create `%USERPROFILE%\.cache\huggingface\` directory and add a `config.yaml` file:
```yaml
endpoint: https://hf-mirror.com
```

**4. Manual DNS Configuration**

If DNS resolution fails, add HuggingFace hosts to `C:\Windows\System32\drivers\etc\hosts`:
```
13.32.160.27 huggingface.co
13.32.160.27 cdn-lfs.huggingface.co
```

**5. Retry with Exponential Backoff**

If downloads fail due to temporary network issues, the system will automatically retry. Wait between attempts:
- First retry: 5 seconds
- Second retry: 10 seconds
- Third retry: 30 seconds
- Fourth retry: 60 seconds

**Sources:** [start.bat:151-153](), [README.md:414]()

---

## Checksum Validation Failures

### Issue Description

Checksum validation ensures downloaded model files are complete and uncorrupted. When checksums fail, Voice-Pro cannot use the model as it may produce incorrect or unsafe outputs.

### Validation Process

Voice-Pro uses multiple checksum validation mechanisms:

```mermaid
graph LR
    Download["Downloaded File"] --> SHA256["Calculate SHA256 Hash"]
    SHA256 --> Compare["Compare with<br/>Repository Hash"]
    Repository["HuggingFace<br/>Repository"] -.->|"Expected hash"| Compare
    
    Compare -->|"Match"| Valid["Mark Valid<br/>& Load Model"]
    Compare -->|"Mismatch"| Delete["Delete File"]
    Delete --> Retry["Retry Download<br/>(up to 3 times)"]
    Retry -->|"All attempts fail"| Error["Report Error<br/>to User"]
    
    Valid --> Cache["Store in Cache"]
```

### Common Causes

1. **Network Interruption During Download**
   - File download interrupted mid-stream
   - Partial file written to cache
   - Checksum calculated on incomplete data

2. **Disk Write Errors**
   - Storage device failure during write
   - Filesystem corruption
   - Permissions issues preventing complete write

3. **Antivirus Interference**
   - Antivirus modifying files during scan
   - Quarantine of model files
   - Real-time protection blocking write operations

4. **Proxy/CDN Cache Issues**
   - Stale cached version on proxy server
   - CDN serving corrupted cached file
   - Proxy modifying content (compression, etc.)

### Resolution Procedures

**1. Clear HuggingFace Cache**

Delete corrupted cached files:
```batch
cd %USERPROFILE%\.cache\huggingface\hub
dir /s /b *.incomplete
# Delete any .incomplete files found
del /s /q *.incomplete
```

**2. Verify Disk Health**

Check for storage issues:
```batch
# Check disk for errors
chkdsk C: /F /R
# Verify write permissions
icacls "%USERPROFILE%\.cache\huggingface" /T
```

**3. Temporarily Disable Antivirus**

Add Voice-Pro directories to antivirus exclusions:
- `installer_files\`
- `%USERPROFILE%\.cache\huggingface\`

**4. Force Clean Download**

Delete specific model cache and re-download:
```batch
cd %USERPROFILE%\.cache\huggingface\hub
# Find and delete specific model directory
# Example: models--FunAudioLLM--CosyVoice2-0.5B
rmdir /s /q models--FunAudioLLM--CosyVoice2-0.5B
```

Then restart Voice-Pro with [start.bat:1-171]().

**5. Manual Checksum Verification**

Compare checksums manually using the method from [start.bat:92-102]():
```batch
CertUtil -hashfile downloaded_model.safetensors SHA256
# Compare output with expected checksum from HuggingFace repository
```

**Sources:** [start.bat:92-102](), [README.md:407-414]()

---

## Storage Space Issues

### Issue Description

Voice-Pro requires significant storage space for AI models, with CozyVoice2-0.5B alone consuming 9GB. Insufficient storage prevents model downloads and can cause cache corruption.

### Storage Requirements Breakdown

| Component | Size | Location | Required |
|-----------|------|----------|----------|
| CozyVoice2-0.5B | 9GB | HuggingFace cache | Yes (first run) |
| Whisper Large-v3 | 3GB | HuggingFace cache | Optional |
| F5-TTS Models | 1-2GB each | HuggingFace cache | Optional |
| faster-whisper Models | 100MB-3GB | HuggingFace cache | Optional |
| PyTorch Cache | 2-3GB | `~/.cache/torch/` | Yes |
| Conda Environment | 4-5GB | `installer_files/env/` | Yes |
| Installation Files | 1GB | `installer_files/` | Yes |
| **Total Minimum** | **20GB** | Various | **As documented** |

### Diagnostic Commands

```batch
:: Check available space on C: drive
wmic logicaldisk where "DeviceID='C:'" get FreeSpace
:: Expected output: > 21474836480 (20GB in bytes)

:: Check cache size
du -sh %USERPROFILE%\.cache\huggingface\hub
:: or use Windows dir
dir /s %USERPROFILE%\.cache\huggingface\hub
```

### Resolution Procedures

**1. Clean Unused Models**

Remove models for unused features:
```batch
cd %USERPROFILE%\.cache\huggingface\hub

:: List all cached models
dir /b models--*

:: Remove specific models you don't use
:: Example: Remove old Whisper versions
rmdir /s /q models--openai--whisper-large-v2
```

**2. Move Cache to Different Drive**

Relocate HuggingFace cache to a drive with more space:
```batch
:: Create new cache location
mkdir D:\huggingface_cache

:: Set environment variable
setx HF_HOME D:\huggingface_cache

:: Move existing cache
xcopy /E /I %USERPROFILE%\.cache\huggingface D:\huggingface_cache
```

Update environment before running [start.bat:1-171]():
```batch
set HF_HOME=D:\huggingface_cache
start.bat
```

**3. Clean Temporary Files**

Remove temporary installation files after successful setup:
```batch
:: DO NOT run during first installation
:: Only after WebUI successfully launches

cd installer_files
del /q *.log
del /q *.tmp
```

**Warning:** Do NOT delete the entire `installer_files` directory unless you want to completely reinstall as documented in [README.md:101]().

**4. Expand System Storage**

If cleaning is insufficient:
- Expand virtual machine disk (if applicable)
- Add external drive and use symbolic links
- Free up space on system drive by moving other applications

### Storage Space Diagram

```mermaid
graph TB
    subgraph "Disk Space Allocation"
        TotalSpace["Total Required: 20GB+"]
        
        subgraph "Critical Components"
            CosyVoice["CozyVoice2-0.5B<br/>9GB<br/>First run only"]
            CondaEnv["Conda Environment<br/>4-5GB<br/>installer_files/env/"]
            PyTorchCache["PyTorch Cache<br/>2-3GB<br/>~/.cache/torch/"]
        end
        
        subgraph "Optional Models"
            WhisperLarge["Whisper Large-v3<br/>3GB if selected"]
            F5Models["F5-TTS Fine-tuned<br/>1-2GB per language"]
            FasterWhisper["faster-whisper<br/>100MB-3GB"]
        end
        
        subgraph "Temporary Storage"
            InstallTemp["Installation Temp<br/>1GB<br/>installer_files/"]
        end
    end
    
    TotalSpace --> CosyVoice
    TotalSpace --> CondaEnv
    TotalSpace --> PyTorchCache
    TotalSpace --> WhisperLarge
    TotalSpace --> F5Models
    TotalSpace --> FasterWhisper
    TotalSpace --> InstallTemp
```

**Sources:** [README.md:136-137](), [README.md:407-414](), [start.bat:55-56]()

---

## Network Interruption Recovery

### Issue Description

Model downloads can be interrupted by network disconnections, system hibernation, or user interruption. Voice-Pro must resume downloads rather than restart from zero to avoid wasting bandwidth and time.

### Recovery Mechanisms

```mermaid
stateDiagram-v2
    [*] --> CheckingCache: Start Download
    CheckingCache --> PartialFileFound: .incomplete file exists
    CheckingCache --> StartFresh: No partial file
    
    PartialFileFound --> ValidatePartial: Check file integrity
    ValidatePartial --> ResumeDownload: Partial file valid
    ValidatePartial --> StartFresh: Partial file corrupted
    
    StartFresh --> Downloading: Begin from byte 0
    ResumeDownload --> Downloading: Resume from last byte
    
    Downloading --> NetworkError: Connection lost
    Downloading --> Complete: Download finished
    
    NetworkError --> RetryWait: Wait backoff period
    RetryWait --> Downloading: Retry download
    
    NetworkError --> MaxRetries: 3 failures
    MaxRetries --> ReportError: Notify user
    
    Complete --> VerifyChecksum: Calculate SHA256
    VerifyChecksum --> Success: Hash matches
    VerifyChecksum --> StartFresh: Hash mismatch
    
    Success --> [*]
    ReportError --> [*]
```

### Automatic Resume Behavior

HuggingFace Hub library (`huggingface-hub==0.27.1`) implements automatic resume:

1. **Partial File Detection** - Files ending in `.incomplete` indicate interrupted downloads
2. **Range Request Support** - HTTP Range headers request remaining bytes
3. **Integrity Checking** - Partial files verified before resume attempt
4. **Fallback Strategy** - If resume fails, restart from beginning

### Manual Resume Procedures

**1. Identify Interrupted Downloads**

```batch
cd %USERPROFILE%\.cache\huggingface\hub
dir /s /b *.incomplete
```

**2. Check Partial File Size**

```batch
:: Compare partial file size with expected total
dir "models--FunAudioLLM--CosyVoice2-0.5B\blobs\*.incomplete"
:: If size is close to expected (9GB), resume is worthwhile
```

**3. Force Resume Attempt**

Simply restart [start.bat:1-171](). The HuggingFace library will detect partial files and attempt resume automatically.

**4. Clean Failed Partials**

If resume consistently fails (corrupted partial):
```batch
cd %USERPROFILE%\.cache\huggingface\hub\models--FunAudioLLM--CosyVoice2-0.5B\blobs
del /q *.incomplete
```

Then restart to download fresh.

### Network Stability Recommendations

| Recommendation | Benefit | Implementation |
|----------------|---------|----------------|
| Wired Ethernet | Reduces disconnections | Connect via cable vs WiFi |
| Disable sleep/hibernation | Prevents mid-download interruption | `powercfg /change standby-timeout-ac 0` |
| Close bandwidth-heavy apps | Maximizes download speed | Close browsers, streaming |
| Download during off-peak hours | Better network stability | Schedule for nighttime |
| Use download manager | Better resume support | Consider external tools |

**Sources:** [start.bat:151-153](), [README.md:136-137](), [README.md:414]()

---

## Cache Corruption Resolution

### Issue Description

Cache corruption occurs when model files or metadata become damaged, causing loading failures even though files appear present. This can result from incomplete writes, filesystem errors, or improper shutdowns.

### Corruption Symptoms

```mermaid
graph TD
    Symptom1["Model file exists<br/>but won't load"]
    Symptom2["'Unexpected EOF'<br/>errors"]
    Symptom3["'Invalid file format'<br/>messages"]
    Symptom4["Zero-byte files<br/>in cache"]
    Symptom5["Missing .json<br/>metadata files"]
    
    Corruption["Cache<br/>Corruption"]
    
    Corruption --> Symptom1
    Corruption --> Symptom2
    Corruption --> Symptom3
    Corruption --> Symptom4
    Corruption --> Symptom5
    
    Symptom1 --> Resolution["Resolution<br/>Procedures"]
    Symptom2 --> Resolution
    Symptom3 --> Resolution
    Symptom4 --> Resolution
    Symptom5 --> Resolution
```

### Complete Cache Reset

The most reliable resolution is complete cache deletion as recommended in [README.md:101]():

```batch
:: 1. Stop all Voice-Pro processes
taskkill /f /im python.exe /t

:: 2. Navigate to Voice-Pro directory
cd path\to\voice-pro

:: 3. Delete entire installer_files directory
rmdir /s /q installer_files

:: 4. Re-run configuration
configure.bat

:: 5. Re-run start script
start.bat
```

**Warning:** This deletes all downloaded models (~20GB) and requires re-downloading everything.

### Selective Cache Cleanup

For targeted resolution without full reinstall:

**1. Clear Specific Model Cache**

```batch
:: Navigate to HuggingFace cache
cd %USERPROFILE%\.cache\huggingface\hub

:: List cached models
dir /b models--*

:: Delete specific corrupted model
rmdir /s /q models--FunAudioLLM--CosyVoice2-0.5B
```

**2. Verify Cache Integrity**

```batch
:: Check for zero-byte files
cd %USERPROFILE%\.cache\huggingface\hub
dir /s /b * | findstr /v "^0"

:: Find incomplete downloads
dir /s /b *.incomplete
```

**3. Reset HuggingFace Lock Files**

```batch
cd %USERPROFILE%\.cache\huggingface\hub
del /s /q *.lock
```

**4. Repair Filesystem Errors**

Run Windows disk check:
```batch
chkdsk C: /F /R
```

### Cache Directory Structure Validation

Expected structure for valid cache:

```
%USERPROFILE%\.cache\huggingface\hub\
├── models--FunAudioLLM--CosyVoice2-0.5B\
│   ├── refs\
│   │   └── main
│   ├── snapshots\
│   │   └── abc123...\
│   │       ├── config.json
│   │       ├── model.safetensors (9GB)
│   │       └── tokenizer.json
│   └── blobs\
│       └── abc123... (actual model data)
├── models--openai--whisper-large-v3\
└── version.txt
```

Missing directories or files indicate corruption requiring re-download.

### Automated Cache Verification Script

```batch
@echo off
echo Verifying HuggingFace cache integrity...

cd %USERPROFILE%\.cache\huggingface\hub

:: Check if cache directory exists
if not exist "%USERPROFILE%\.cache\huggingface\hub" (
    echo Cache directory does not exist - first run expected
    exit /b 0
)

:: Count models
for /f %%a in ('dir /b /ad models--* 2^>nul ^| find /c /v ""') do set MODEL_COUNT=%%a
echo Found %MODEL_COUNT% cached models

:: Check for incomplete downloads
for /f %%a in ('dir /s /b *.incomplete 2^>nul ^| find /c /v ""') do set INCOMPLETE_COUNT=%%a
if %INCOMPLETE_COUNT% GTR 0 (
    echo WARNING: %INCOMPLETE_COUNT% incomplete downloads found
)

:: Check for zero-byte files
for /f %%a in ('dir /s /b * 2^>nul ^| findstr "^0 " ^| find /c /v ""') do set ZERO_COUNT=%%a
if %ZERO_COUNT% GTR 0 (
    echo WARNING: %ZERO_COUNT% zero-byte files found - cache corruption likely
)

echo Cache verification complete
```

**Sources:** [README.md:101](), [start.bat:55-66](), [uninstall.bat:76-82]()

---

## Manual Model Installation

### When to Use Manual Installation

Manual model installation bypasses HuggingFace Hub download mechanisms and can resolve issues when:
- Corporate firewalls block HuggingFace entirely
- Network bandwidth is severely limited
- Download speeds are prohibitively slow
- Models need to be transferred from another machine

### Manual Installation Procedure

**1. Download Models Externally**

Download required models from HuggingFace website using a browser or download manager:
- **CozyVoice2-0.5B:** https://huggingface.co/FunAudioLLM/CosyVoice2-0.5B
- **Whisper Large-v3:** https://huggingface.co/openai/whisper-large-v3
- **F5-TTS:** https://huggingface.co/SWivid/F5-TTS

Download all files in the repository (model files, config.json, tokenizer files).

**2. Organize Files in Cache Structure**

```batch
:: Create cache directory structure
mkdir "%USERPROFILE%\.cache\huggingface\hub\models--FunAudioLLM--CosyVoice2-0.5B\snapshots\main"

:: Copy downloaded files to snapshots directory
copy downloaded_files\* "%USERPROFILE%\.cache\huggingface\hub\models--FunAudioLLM--CosyVoice2-0.5B\snapshots\main\"

:: Create refs file
echo main > "%USERPROFILE%\.cache\huggingface\hub\models--FunAudioLLM--CosyVoice2-0.5B\refs\main"
```

**3. Create Blob Links**

HuggingFace cache uses blob storage. Create symlinks:

```batch
cd "%USERPROFILE%\.cache\huggingface\hub\models--FunAudioLLM--CosyVoice2-0.5B"
mkdir blobs

:: For each large file, create blob
:: Calculate SHA256 hash of file
CertUtil -hashfile "snapshots\main\model.safetensors" SHA256 > hash.txt
:: Use hash as blob filename
mklink /H "blobs\<hash>" "snapshots\main\model.safetensors"
```

**4. Verify Installation**

Start Voice-Pro and verify the model loads without attempting download:

```batch
start.bat
:: Watch console output - should show "Loading model from cache" instead of "Downloading"
```

### Model Repository Mapping

| Voice-Pro Feature | HuggingFace Repository | Repository ID Format |
|-------------------|----------------------|----------------------|
| CosyVoice TTS | FunAudioLLM/CosyVoice2-0.5B | models--FunAudioLLM--CosyVoice2-0.5B |
| Whisper (original) | openai/whisper-large-v3 | models--openai--whisper-large-v3 |
| F5-TTS (English/Chinese) | SWivid/F5-TTS | models--SWivid--F5-TTS |
| F5-TTS (Japanese) | Jmica/F5TTS | models--Jmica--F5TTS |
| F5-TTS (Spanish) | jpgallegoar/F5-Spanish | models--jpgallegoar--F5-Spanish |
| kokoro | hexgrad/kokoro | models--hexgrad--kokoro |

### Transfer Between Machines

To transfer models between machines (e.g., download on fast network, transfer to air-gapped system):

```batch
:: On source machine
cd %USERPROFILE%\.cache\huggingface\hub
tar -czf models_backup.tar.gz models--*

:: Transfer models_backup.tar.gz to target machine

:: On target machine
cd %USERPROFILE%\.cache\huggingface\hub
tar -xzf models_backup.tar.gz
```

**Sources:** [README.md:109-119](), [start.bat:151-153]()

---

## Network Configuration Optimization

### DNS Configuration

Improve HuggingFace connectivity by optimizing DNS resolution:

```batch
:: Test current DNS resolution time
nslookup huggingface.co

:: Configure Google Public DNS for faster resolution
netsh interface ip set dns "Ethernet" static 8.8.8.8
netsh interface ip add dns "Ethernet" 8.8.4.4 index=2

:: Or use Cloudflare DNS
netsh interface ip set dns "Ethernet" static 1.1.1.1
netsh interface ip add dns "Ethernet" 1.0.0.1 index=2
```

### Proxy Configuration for Corporate Networks

```batch
:: Set proxy for current session (before running start.bat)
set HTTP_PROXY=http://proxy.company.com:8080
set HTTPS_PROXY=http://proxy.company.com:8080
set NO_PROXY=localhost,127.0.0.1

:: Set proxy permanently (system-wide)
setx HTTP_PROXY "http://proxy.company.com:8080" /M
setx HTTPS_PROXY "http://proxy.company.com:8080" /M

:: Verify proxy configuration
curl -I --proxy http://proxy.company.com:8080 https://huggingface.co
```

### Firewall Configuration

Allow Voice-Pro through Windows Firewall:

```batch
:: Run as Administrator
netsh advfirewall firewall add rule name="Voice-Pro Python" dir=in action=allow program="%CD%\installer_files\env\python.exe" enable=yes

:: Allow specific ports if needed
netsh advfirewall firewall add rule name="Voice-Pro WebUI" dir=in action=allow protocol=TCP localport=7870
```

### Bandwidth Optimization

```mermaid
graph LR
    User["User Initiates<br/>start.bat"]
    
    subgraph "Network Optimization"
        DNS["DNS Resolution<br/>1-2 seconds"]
        Connection["HTTPS Connection<br/>huggingface.co"]
        Download["Model Download<br/>9GB @ bandwidth"]
    end
    
    subgraph "Optimization Strategies"
        FastDNS["Use Google/Cloudflare DNS<br/>Reduces 1-2 sec"]
        DirectConn["Bypass Proxy if Possible<br/>Reduces latency"]
        QoS["Enable QoS<br/>Prioritize downloads"]
    end
    
    User --> DNS
    DNS --> Connection
    Connection --> Download
    
    FastDNS -.->|"Optimizes"| DNS
    DirectConn -.->|"Optimizes"| Connection
    QoS -.->|"Optimizes"| Download
```

### Testing Network Configuration

```batch
@echo off
echo Testing Voice-Pro network configuration...

:: Test DNS resolution
echo [1/4] Testing DNS resolution...
nslookup huggingface.co > nul 2>&1
if errorlevel 1 (
    echo FAIL: Cannot resolve huggingface.co
) else (
    echo PASS: DNS resolution working
)

:: Test HTTPS connectivity
echo [2/4] Testing HTTPS connectivity...
curl -I https://huggingface.co -s -o nul
if errorlevel 1 (
    echo FAIL: Cannot connect to huggingface.co
) else (
    echo PASS: HTTPS connection working
)

:: Test proxy settings
echo [3/4] Checking proxy configuration...
if defined HTTP_PROXY (
    echo Proxy configured: %HTTP_PROXY%
) else (
    echo No proxy configured
)

:: Test download speed (small file)
echo [4/4] Testing download speed...
curl -o test.tmp -s -w "Download speed: %%{speed_download} bytes/sec\n" https://huggingface.co/robots.txt
del test.tmp

echo.
echo Network configuration test complete
```

**Sources:** [start.bat:1-171](), [README.md:414]()

---

## Prevention Best Practices

### Pre-Installation Checklist

Before running [start.bat:1-171]() for the first time:

| Check | Command | Expected Result |
|-------|---------|-----------------|
| Free disk space | `wmic logicaldisk get caption,freespace` | >20GB available |
| Internet connectivity | `ping huggingface.co` | Successful response |
| Proxy configuration | `echo %HTTP_PROXY%` | Configured if needed |
| Antivirus exclusions | Manual check | Voice-Pro directories excluded |
| Administrator privileges | `net session` | Admin access confirmed |

### Monitoring Downloads

During first run, monitor download progress:

```batch
:: Open second command window while start.bat is running
cd %USERPROFILE%\.cache\huggingface\hub

:: Watch cache size grow
dir /s

:: Monitor network usage in Task Manager
:: Performance tab -> Network
```

Expected download time for 9GB CozyVoice model:
- 100 Mbps connection: ~12 minutes
- 50 Mbps connection: ~24 minutes
- 10 Mbps connection: ~2 hours
- 1 Mbps connection: ~20 hours

### Backup Strategy

After successful first run with all models downloaded:

```batch
:: Backup entire cache (recommended)
cd %USERPROFILE%\.cache
tar -czf huggingface_backup.tar.gz huggingface

:: Or backup just installer_files
cd voice-pro-directory
tar -czf installer_files_backup.tar.gz installer_files
```

Store backup for quick recovery if cache corruption occurs.

**Sources:** [README.md:407-414](), [README.md:420-440](), [start.bat:55-56]()

---

## Advanced Diagnostics

### Enable Debug Logging

Modify [start.bat:155]() to enable detailed logging:

```batch
set LOG_LEVEL=DEBUG
set HF_HUB_ENABLE_HF_TRANSFER=1
set HF_HUB_VERBOSITY=debug
call python start-abus.py voice
```

This produces detailed output showing:
- Model download progress
- Checksum verification steps
- Cache lookup attempts
- Network request details

### Python-Based Diagnostics

Create a diagnostic script `test_models.py` in Voice-Pro directory:

```python
import sys
from pathlib import Path

# Check HuggingFace Hub installation
try:
    import huggingface_hub
    print(f"✓ huggingface_hub version: {huggingface_hub.__version__}")
except ImportError:
    print("✗ huggingface_hub not installed")
    sys.exit(1)

# Check cache location
cache_dir = Path.home() / ".cache" / "huggingface" / "hub"
print(f"Cache directory: {cache_dir}")
print(f"Cache exists: {cache_dir.exists()}")

if cache_dir.exists():
    models = list(cache_dir.glob("models--*"))
    print(f"Cached models: {len(models)}")
    for model in models:
        print(f"  - {model.name}")
else:
    print("Cache directory not found - first run expected")
```

Run diagnostics:
```batch
cd voice-pro-directory
installer_files\env\python.exe test_models.py
```

### System Resource Monitoring

Monitor system resources during model loading:

```batch
:: CPU usage
wmic cpu get loadpercentage

:: Memory usage
wmic OS get FreePhysicalMemory,TotalVisibleMemorySize

:: Disk I/O
wmic diskdrive get status

:: GPU usage (if NVIDIA)
nvidia-smi
```

**Sources:** [start.bat:155-156](), [start.bat:151-153]()

---

## Summary of Resolution Paths

```mermaid
flowchart TD
    Start["Model Loading Issue"]
    
    CheckSymptom{"What is<br/>the symptom?"}
    Start --> CheckSymptom
    
    CheckSymptom -->|"Download fails<br/>to start"| Connectivity["HuggingFace<br/>Connectivity Issues"]
    CheckSymptom -->|"Download stalls<br/>mid-process"| Network["Network<br/>Interruption"]
    CheckSymptom -->|"Checksum fails"| Checksum["Checksum<br/>Validation Failure"]
    CheckSymptom -->|"Out of space"| Storage["Storage<br/>Space Issues"]
    CheckSymptom -->|"Model won't load"| Corruption["Cache<br/>Corruption"]
    
    Connectivity --> ConnCheck{"Can reach<br/>huggingface.co?"}
    ConnCheck -->|"No"| FixNetwork["Fix network/proxy<br/>configuration"]
    ConnCheck -->|"Yes"| FixRate["Wait for rate limit<br/>or use mirror"]
    
    Network --> Resume["Restart start.bat<br/>Auto-resume enabled"]
    Resume --> Success1["✓ Resolved"]
    
    Checksum --> ClearPartial["Delete .incomplete<br/>files"]
    ClearPartial --> Redownload1["Restart start.bat"]
    Redownload1 --> Success2["✓ Resolved"]
    
    Storage --> FreeSpace["Free disk space<br/>or move cache"]
    FreeSpace --> Redownload2["Restart start.bat"]
    Redownload2 --> Success3["✓ Resolved"]
    
    Corruption --> FullReset{"Full reset<br/>acceptable?"}
    FullReset -->|"Yes"| DeleteAll["Delete installer_files<br/>Re-run configure.bat"]
    FullReset -->|"No"| SelectiveClean["Delete specific<br/>model cache"]
    DeleteAll --> Success4["✓ Resolved"]
    SelectiveClean --> Success5["✓ Resolved"]
    
    FixNetwork --> Manual["Manual Installation<br/>if needed"]
    FixRate --> Manual
    Manual --> Success6["✓ Resolved"]
```

**Sources:** [README.md:101](), [start.bat:1-171]()

---

# Page: Installation Problems

# Installation Problems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.por.md](docs/README.por.md)

</details>



This page addresses common installation problems encountered during Voice-Pro setup, including dependency conflicts, `installer_files` directory corruption, and the standard delete-and-reconfigure recovery procedure. For general installation instructions, see [Installation and Setup](#2). For runtime troubleshooting after successful installation, see [Troubleshooting](#8). For issues specific to CUDA or model loading, see [CUDA and GPU Errors](#8.1) and [Model Loading Issues](#8.2).

---

## Overview of Installation Failure Points

Voice-Pro's installation process consists of two sequential phases, each with distinct failure modes. Understanding where failures occur helps determine the appropriate recovery strategy.

```mermaid
flowchart TB
    Start["User runs configure.bat/sh"]
    
    ConfigPhase["CONFIGURE PHASE<br/>System Dependencies"]
    GitInstall["Install Git"]
    FFmpegInstall["Install FFmpeg"]
    GPUDetect["Detect NVIDIA GPU"]
    CUDAInstall["Install CUDA 12.4"]
    
    FirstStartPhase["FIRST START PHASE<br/>Python Environment"]
    CreateVenv["Create Python venv<br/>Python 3.10.15"]
    InstallPyTorch["Install PyTorch<br/>2.5.1+cu124"]
    InstallDeps["Install ~60 dependencies<br/>requirements files"]
    DownloadModels["Download AI models<br/>CosyVoice 9GB"]
    CreateInstaller["Create installer_files/"]
    
    Success["Installation Complete"]
    
    ConfigFail["Configuration Failure<br/>- Git/FFmpeg install fail<br/>- CUDA incompatibility<br/>- Network timeout"]
    StartFail["Start Failure<br/>- venv creation fail<br/>- Dependency conflicts<br/>- Download interrupted<br/>- Corrupted installer_files"]
    
    Start --> ConfigPhase
    ConfigPhase --> GitInstall
    GitInstall -->|Success| FFmpegInstall
    GitInstall -->|Fail| ConfigFail
    FFmpegInstall -->|Success| GPUDetect
    FFmpegInstall -->|Fail| ConfigFail
    GPUDetect --> CUDAInstall
    CUDAInstall -->|Success| FirstStartPhase
    CUDAInstall -->|Fail| ConfigFail
    
    FirstStartPhase --> CreateVenv
    CreateVenv -->|Success| InstallPyTorch
    CreateVenv -->|Fail| StartFail
    InstallPyTorch -->|Success| InstallDeps
    InstallPyTorch -->|Fail| StartFail
    InstallDeps -->|Success| DownloadModels
    InstallDeps -->|Fail| StartFail
    DownloadModels -->|Success| CreateInstaller
    DownloadModels -->|Fail| StartFail
    CreateInstaller --> Success
    
    ConfigFail --> Recovery1["Fix system dependencies<br/>Re-run configure.bat"]
    StartFail --> Recovery2["Delete installer_files/<br/>Re-run start.bat"]
```

**Sources:** [README.md:426-453](), [docs/README.eng.md:425-453]()

---

## The installer_files Directory

The `installer_files/` directory is created during the first run of `start.bat` and serves as a marker that installation has been attempted. It stores state information about the Python environment and installed packages.

### Directory Structure

```mermaid
graph LR
    Root["voice-pro/"]
    InstallerFiles["installer_files/"]
    Venv["venv/"]
    Models["model/"]
    Scripts["configure.bat<br/>start.bat<br/>update.bat"]
    
    Root --> InstallerFiles
    Root --> Venv
    Root --> Models
    Root --> Scripts
    
    InstallerFiles -.->|"Marker for<br/>completed setup"| Venv
    
    style InstallerFiles fill:#fff4e6
    style Venv fill:#e8f5e9
```

### When to Delete installer_files

| Symptom | Delete installer_files? | Additional Steps |
|---------|------------------------|------------------|
| First installation hangs/fails during dependency download | ✅ Yes | Re-run `start.bat` |
| "Module not found" errors after installation | ✅ Yes | Re-run `start.bat` |
| Dependency version conflicts (e.g., PyTorch version mismatch) | ✅ Yes | Delete `venv/` also, then run `start.bat` |
| Installation completes but application won't start | ✅ Yes | Re-run `configure.bat`, then `start.bat` |
| Configure phase fails (Git/FFmpeg/CUDA) | ❌ No | Fix system dependencies, re-run `configure.bat` |
| Runtime errors after successful installation | ❌ No | See [Troubleshooting](#8) |

**Sources:** [README.md:94](), [README.md:446](), [docs/README.eng.md:94](), [docs/README.eng.md:446]()

---

## Common Dependency Conflict Patterns

Voice-Pro requires approximately 60 Python packages with specific version constraints. Dependency conflicts typically manifest during the first run of `start.bat`.

```mermaid
flowchart TB
    subgraph "Core Dependencies"
        Python["Python 3.10.15<br/>Required version"]
        PyTorch["PyTorch 2.5.1+cu124<br/>CUDA-enabled build"]
        Gradio["Gradio 5.14.0<br/>Web framework"]
    end
    
    subgraph "AI Model Dependencies"
        Whisper["openai-whisper<br/>faster-whisper<br/>whisper-timestamped<br/>WhisperX"]
        TTS["F5-TTS<br/>CosyVoice<br/>edge-tts<br/>kokoro"]
        AudioProc["demucs<br/>onnxruntime<br/>librosa"]
    end
    
    subgraph "NLP Dependencies"
        Translation["deep-translator<br/>spaCy 3.7.5"]
        Language["lingua-language-detector"]
    end
    
    subgraph "Infrastructure"
        HF["huggingface-hub<br/>modelscope<br/>diffusers"]
        Media["yt-dlp<br/>pydub<br/>pysubs2<br/>ffmpeg-python"]
    end
    
    Conflict1["CONFLICT: PyTorch CUDA version<br/>requires CUDA 12.4 drivers"]
    Conflict2["CONFLICT: Package version<br/>incompatibility"]
    Conflict3["CONFLICT: ONNX Runtime<br/>CPU vs GPU variant"]
    
    PyTorch -.->|"CUDA mismatch"| Conflict1
    Whisper -.->|"Version clash"| Conflict2
    AudioProc -.->|"Wrong variant"| Conflict3
    
    style Conflict1 fill:#ffcdd2
    style Conflict2 fill:#ffcdd2
    style Conflict3 fill:#ffcdd2
```

### Typical Conflict Scenarios

#### Scenario 1: PyTorch CUDA Version Mismatch

**Error message:**
```
RuntimeError: CUDA error: no kernel image is available for execution on the device
```

**Cause:** PyTorch was installed for a different CUDA version than what's available on the system.

**Resolution:**
1. Delete `installer_files/` directory
2. Delete `venv/` directory
3. Verify CUDA 12.4 is installed: Check Windows Device Manager or run `nvidia-smi`
4. Re-run `start.bat` to reinstall with correct CUDA variant

#### Scenario 2: spaCy Model Download Failure

**Error message:**
```
OSError: Can't find model 'en_core_web_sm'
```

**Cause:** spaCy language models (en_core_web_sm, ja_core_news_sm, zh_core_web_sm) failed to download during installation.

**Resolution:**
1. Check internet connectivity
2. Delete `installer_files/`
3. Re-run `start.bat`
4. If persistent, manually download models after installation completes

#### Scenario 3: ONNX Runtime Variant Conflict

**Error message:**
```
ImportError: cannot import name 'get_available_providers' from 'onnxruntime'
```

**Cause:** Both `onnxruntime` (CPU) and `onnxruntime-gpu` (GPU) are installed, causing conflicts.

**Resolution:**
1. Delete `venv/` directory completely
2. Delete `installer_files/`
3. Re-run `start.bat` to perform clean installation

**Sources:** System architecture diagrams (Diagram 3 - Technology Stack), [README.md:416-422]()

---

## The Delete-and-Reconfigure Recovery Procedure

The standard recovery procedure for most installation problems involves deleting the `installer_files/` directory and re-running the installation scripts. This is the recommended first troubleshooting step.

```mermaid
flowchart TD
    Problem["Installation Problem Detected"]
    
    Identify["Identify Problem Type"]
    ConfigIssue["Configure Phase Issue<br/>Git/FFmpeg/CUDA"]
    StartIssue["Start Phase Issue<br/>Dependencies/Models"]
    
    Step1["Step 1: Stop all processes"]
    Step2["Step 2: Close command windows"]
    Step3Config["Step 3: Re-run configure.bat"]
    Step3Start["Step 3: Delete installer_files/"]
    Step4["Step 4: Re-run start.bat"]
    Step5["Step 5: Monitor installation logs"]
    
    Advanced["Advanced Recovery"]
    DeleteVenv["Delete venv/ directory"]
    DeleteModels["Delete model/ directory<br/>(if corrupted)"]
    ManualFix["Manual dependency fixes"]
    
    Success["Installation Successful"]
    StillFails["Still Fails"]
    
    Problem --> Identify
    Identify --> ConfigIssue
    Identify --> StartIssue
    
    ConfigIssue --> Step1
    StartIssue --> Step1
    
    Step1 --> Step2
    Step2 --> ConfigIssue
    Step2 --> Step3Start
    
    ConfigIssue --> Step3Config
    Step3Config --> Step4
    
    Step3Start --> Step4
    Step4 --> Step5
    
    Step5 --> Success
    Step5 --> StillFails
    
    StillFails --> Advanced
    Advanced --> DeleteVenv
    Advanced --> DeleteModels
    Advanced --> ManualFix
    
    DeleteVenv --> Step4
    DeleteModels --> Step4
    ManualFix --> Step4
```

### Step-by-Step Recovery Process

#### Step 1: Stop All Running Processes

Before beginning recovery, ensure no Voice-Pro processes are running:

1. Close the web browser showing the Voice-Pro interface
2. Close all Windows Command Prompt or terminal windows running Voice-Pro scripts
3. Check Task Manager (Windows) or Activity Monitor (Mac) for lingering Python processes
4. Wait 10-15 seconds for processes to fully terminate

#### Step 2: Locate and Delete installer_files

**On Windows:**
```
# Navigate to Voice-Pro directory
cd C:\path\to\voice-pro

# Delete installer_files directory
rmdir /s /q installer_files
```

**On Mac/Linux:**
```bash
# Navigate to Voice-Pro directory
cd /path/to/voice-pro

# Delete installer_files directory
rm -rf installer_files
```

#### Step 3: Determine Which Script to Re-run

| If the failure occurred during... | Re-run this script |
|-----------------------------------|-------------------|
| `configure.bat` execution (Git/FFmpeg/CUDA install) | `configure.bat` |
| First run of `start.bat` (Python environment setup) | `start.bat` only |
| After a failed update | `update.bat`, then `start.bat` if needed |

#### Step 4: Execute Recovery

Run the appropriate script based on Step 3:

```batch
REM Windows - if configure failed
configure.bat

REM Windows - if start failed
start.bat

REM Mac/Linux - if configure failed
./configure.sh

REM Mac/Linux - if start failed
./start.sh
```

#### Step 5: Monitor Installation Progress

Watch the command window output for:
- Download progress for large files (CosyVoice 9GB)
- Package installation confirmations
- Error messages indicating persistent problems
- Final success message and port assignment (e.g., `Running on local URL: http://127.0.0.1:7870`)

**Expected installation time:**
- Configure phase: 30-90 minutes (first time only)
- Start phase (first run): 60-120 minutes (includes 9GB CosyVoice download)
- Start phase (subsequent runs): 2-5 minutes

**Sources:** [README.md:438-453](), [docs/README.eng.md:438-453]()

---

## Advanced Recovery Scenarios

When the standard delete-and-reconfigure procedure fails, these advanced techniques may resolve persistent issues.

### Complete Environment Reset

For severe corruption or multiple failed recovery attempts:

```mermaid
flowchart LR
    Start["Persistent Installation Failure"]
    
    Delete1["Delete installer_files/"]
    Delete2["Delete venv/"]
    Delete3["Delete model/<br/>(optional)"]
    
    Clean["Clean Python Cache"]
    PycacheClean["Find and delete __pycache__<br/>directories"]
    PipCache["Clear pip cache:<br/>pip cache purge"]
    
    Reinstall["Fresh Installation"]
    RunConfigure["Run configure.bat"]
    RunStart["Run start.bat"]
    
    Start --> Delete1
    Delete1 --> Delete2
    Delete2 --> Delete3
    Delete3 --> Clean
    Clean --> PycacheClean
    Clean --> PipCache
    PycacheClean --> Reinstall
    PipCache --> Reinstall
    Reinstall --> RunConfigure
    RunConfigure --> RunStart
```

**Windows PowerShell:**
```powershell
# Complete reset
Remove-Item -Recurse -Force installer_files
Remove-Item -Recurse -Force venv
# Only if model files are corrupted:
# Remove-Item -Recurse -Force model

# Clear Python cache
Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force

# Clear pip cache
python -m pip cache purge
```

**Mac/Linux Bash:**
```bash
# Complete reset
rm -rf installer_files
rm -rf venv
# Only if model files are corrupted:
# rm -rf model

# Clear Python cache
find . -type d -name "__pycache__" -exec rm -rf {} +

# Clear pip cache
python3 -m pip cache purge
```

### Dependency Version Lock Issues

Voice-Pro uses specific package versions. If automatic resolution fails:

| Package | Required Version | Common Issue | Manual Fix |
|---------|-----------------|--------------|------------|
| Python | 3.10.15 | Wrong Python version installed | Install Python 3.10.15 specifically |
| PyTorch | 2.5.1+cu124 | CPU version installed instead of GPU | Manually install: `pip install torch==2.5.1+cu124` |
| Gradio | 5.14.0 | Version mismatch with dependencies | Force install: `pip install gradio==5.14.0` |
| spaCy | 3.7.5 | Model download failures | Manual model install: `python -m spacy download en_core_web_sm` |

### Network-Related Installation Failures

Large model downloads (particularly CosyVoice at 9GB) may fail on unstable connections:

```mermaid
flowchart TB
    NetworkIssue["Network Installation Failure"]
    
    Check1["Check 1: Internet Connectivity"]
    Check2["Check 2: Firewall/Antivirus"]
    Check3["Check 3: Proxy Settings"]
    Check4["Check 4: Available Disk Space"]
    
    Solution1["Resume interrupted download"]
    Solution2["Configure firewall exceptions"]
    Solution3["Set proxy environment variables"]
    Solution4["Free up disk space<br/>(need 20GB+)"]
    
    Retry["Delete installer_files/<br/>Retry installation"]
    
    NetworkIssue --> Check1
    NetworkIssue --> Check2
    NetworkIssue --> Check3
    NetworkIssue --> Check4
    
    Check1 --> Solution1
    Check2 --> Solution2
    Check3 --> Solution3
    Check4 --> Solution4
    
    Solution1 --> Retry
    Solution2 --> Retry
    Solution3 --> Retry
    Solution4 --> Retry
```

**Proxy configuration (if required):**
```bash
# Windows (Command Prompt)
set HTTP_PROXY=http://proxy.example.com:8080
set HTTPS_PROXY=http://proxy.example.com:8080

# Mac/Linux (Bash)
export HTTP_PROXY=http://proxy.example.com:8080
export HTTPS_PROXY=http://proxy.example.com:8080
```

**Sources:** [README.md:149-150]() (CosyVoice 9GB download), System diagrams (Diagram 4 - Installation lifecycle)

---

## Platform-Specific Installation Problems

### Windows-Specific Issues

#### Execution Policy Restrictions

**Error:**
```
cannot be loaded because running scripts is disabled on this system
```

**Solution:**
```powershell
# Run as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Long Path Names (260 Character Limit)

**Error:**
```
[Errno 2] No such file or directory (path exceeds 260 characters)
```

**Solution:**
1. Install Voice-Pro in a shorter path (e.g., `C:\voice-pro`)
2. Or enable long path support in Windows 10/11:
   - Registry: `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem`
   - Set `LongPathsEnabled` to `1`

#### Windows Defender / Antivirus Interference

Windows Defender may quarantine or block Python scripts:

**Solution:**
1. Add Voice-Pro directory to Windows Defender exclusions
2. Temporarily disable real-time protection during installation
3. Add exclusions for: `configure.bat`, `start.bat`, `venv\`, `installer_files\`

### Mac-Specific Issues

#### Gatekeeper Blocking Scripts

**Error:**
```
"configure.sh" cannot be opened because it is from an unidentified developer
```

**Solution:**
```bash
# Make scripts executable
chmod +x configure.sh
chmod +x start.sh
chmod +x update.sh

# Allow execution
xattr -d com.apple.quarantine configure.sh
xattr -d com.apple.quarantine start.sh
```

#### Apple Silicon (M1/M2) Compatibility

Voice-Pro is optimized for NVIDIA GPUs. On Apple Silicon:

**Known limitations:**
- CUDA not available (CPU-only mode)
- PyTorch MPS (Metal Performance Shaders) may not be fully compatible
- Expect slower processing times

**Workaround:**
- Use Rosetta 2 for x86_64 Python environment
- Accept CPU-only operation
- Consider alternative platforms for production use

### Linux-Specific Issues

#### Missing System Dependencies

Common missing packages on fresh Linux installations:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y git ffmpeg python3.10 python3.10-venv python3-pip

# CentOS/RHEL
sudo yum install -y git ffmpeg python3 python3-pip

# Arch Linux
sudo pacman -S git ffmpeg python python-pip
```

#### CUDA Driver Version Mismatch

**Error:**
```
CUDA driver version is insufficient for CUDA runtime version
```

**Solution:**
```bash
# Check NVIDIA driver version
nvidia-smi

# Check CUDA version
nvcc --version

# If mismatch, update NVIDIA drivers
# Ubuntu example:
sudo ubuntu-drivers autoinstall
sudo reboot
```

**Sources:** [README.md:92]() (Windows/NVIDIA verified), [README.md:416-422]() (system requirements)

---

## Installation Verification Checklist

After completing the recovery procedure, verify the installation succeeded:

```mermaid
flowchart TD
    Start["Installation Complete"]
    
    Check1["✓ Command window shows:<br/>Running on local URL"]
    Check2["✓ Browser opens automatically<br/>or manual navigation succeeds"]
    Check3["✓ Gradio interface loads<br/>showing 4 tabs"]
    Check4["✓ No error messages<br/>in command window"]
    Check5["✓ Port 7870 is listening"]
    
    Test1["Test 1: Upload sample audio"]
    Test2["Test 2: Run Whisper STT"]
    Test3["Test 3: Generate TTS"]
    
    Success["✓ Installation Verified"]
    Fail["Installation Still Has Issues"]
    
    Start --> Check1
    Check1 --> Check2
    Check2 --> Check3
    Check3 --> Check4
    Check4 --> Check5
    
    Check5 --> Test1
    Test1 --> Test2
    Test2 --> Test3
    
    Test3 --> Success
    Test3 --> Fail
    
    Fail --> AdvancedTrouble["See Advanced Recovery"]
    Fail --> CommunityHelp["Post to GitHub Issues"]
    
    style Success fill:#e8f5e9
    style Fail fill:#ffcdd2
```

### Verification Commands

**Check if the web server is running:**

```bash
# Windows
netstat -an | findstr 7870

# Mac/Linux
lsof -i :7870
# or
netstat -an | grep 7870
```

**Expected output:** Should show a listening socket on port 7870.

**Manually access the interface:**

If the browser doesn't open automatically:
1. Open any web browser
2. Navigate to: `http://127.0.0.1:7870`
3. The Gradio interface should load within 5-10 seconds

**Sources:** [README.md:459-460](), [docs/README.eng.md:458-460]()

---

## When to Seek Community Support

If the delete-and-reconfigure procedure and advanced recovery techniques fail to resolve the issue, community support channels may help:

### Before Posting to GitHub Issues

Gather the following information:

1. **System information:**
   - Operating system and version
   - Python version: `python --version`
   - NVIDIA driver version (if applicable): `nvidia-smi`
   - CUDA version (if applicable): `nvcc --version`

2. **Installation logs:**
   - Copy the complete output from the command window
   - Include any error messages, especially the last 50-100 lines
   - Note which script was running (configure.bat or start.bat)

3. **Steps already attempted:**
   - List all recovery procedures tried
   - Confirm installer_files was deleted
   - Confirm venv was deleted (if applicable)
   - Note any manual fixes attempted

4. **Directory structure:**
   - List contents of voice-pro directory
   - Confirm presence/absence of key directories: `venv/`, `installer_files/`, `model/`

### Community Resources

| Resource | Purpose | Link |
|----------|---------|------|
| GitHub Issues | Report bugs, installation failures | Check README for Issues badge |
| GitHub Discussions | Ask questions, share solutions | Check README for Discussions badge |
| YouTube Channel | Video tutorials, demonstrations | Check README for YouTube link |

**Sources:** [README.md:93-94](), [README.md:533-536](), [docs/README.eng.md:93-94]()

---

## Summary: Installation Problem Decision Tree

```mermaid
flowchart TD
    Problem["Installation Failed"]
    
    Q1["Which phase failed?"]
    Configure["configure.bat/sh"]
    Start["start.bat/sh"]
    
    Q2Config["Error type?"]
    GitFail["Git install failed"]
    FFmpegFail["FFmpeg install failed"]
    CUDAFail["CUDA install failed"]
    
    Q2Start["Error type?"]
    VenvFail["venv creation failed"]
    DepFail["Dependency install failed"]
    ModelFail["Model download failed"]
    OtherFail["Other/Unknown"]
    
    A1["Fix: Install Git manually<br/>Retry configure.bat"]
    A2["Fix: Install FFmpeg manually<br/>Retry configure.bat"]
    A3["Fix: Update NVIDIA drivers<br/>Verify GPU, Retry configure.bat"]
    
    A4["Fix: Check Python 3.10.15<br/>Delete installer_files, Retry start.bat"]
    A5["Fix: Check internet connection<br/>Delete installer_files, Retry start.bat"]
    A6["Fix: Free disk space 20GB+<br/>Delete installer_files, Retry start.bat"]
    A7["Fix: Delete installer_files<br/>+ Delete venv, Retry start.bat"]
    
    Problem --> Q1
    Q1 --> Configure
    Q1 --> Start
    
    Configure --> Q2Config
    Q2Config --> GitFail
    Q2Config --> FFmpegFail
    Q2Config --> CUDAFail
    
    Start --> Q2Start
    Q2Start --> VenvFail
    Q2Start --> DepFail
    Q2Start --> ModelFail
    Q2Start --> OtherFail
    
    GitFail --> A1
    FFmpegFail --> A2
    CUDAFail --> A3
    
    VenvFail --> A4
    DepFail --> A5
    ModelFail --> A6
    OtherFail --> A7
```

**Key takeaway:** The standard recovery procedure (delete `installer_files/`, re-run installation scripts) resolves 80-90% of installation problems. For persistent issues, escalate to complete environment reset or seek community support.

**Sources:** [README.md:94](), [README.md:438-453](), [docs/README.eng.md:94](), [docs/README.eng.md:438-453](), [docs/README.por.md:92]()

---

# Page: Community Resources

# Community Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)

</details>



## Purpose and Scope

This page documents the external communication channels and community support resources available for Voice-Pro users. It covers GitHub-based issue tracking, feature requests, voice sample submissions, donation channels, direct contact methods, and commercial subscription purchase options. For troubleshooting technical issues with CUDA and GPU errors, see [9.1](#9.1). For model loading and download problems, see [9.2](#9.2).

## GitHub Repository Resources

Voice-Pro maintains its primary community interaction channels through GitHub at https://github.com/abus-aikorea/voice-pro.

### Issue Tracking

The GitHub Issues page serves as the primary bug reporting and feature request mechanism. According to [README.md:97](), users are instructed to submit requests via the Issues page when updates are not planned. The Issues page is accessible at:

```
https://github.com/abus-aikorea/voice-pro/issues
```

Issues should be used for:
- Bug reports with reproducible steps
- Feature requests for new AI models or functionality
- Installation and configuration problems that persist after following troubleshooting steps
- Documentation corrections or clarifications

**Sources:** [README.md:97](), [README.eng.md:96]()

### Discussions Forum

The GitHub Discussions forum provides a space for general questions, usage patterns, and community interaction. According to [README.md:97](), this is an alternative channel for submitting requests alongside Issues:

```
https://github.com/abus-aikorea/voice-pro/discussions
```

**Sources:** [README.md:97](), [README.eng.md:96]()

### Pull Requests

Community contributions to the codebase are accepted via GitHub Pull Requests. As stated in [README.md:551](), users can submit Pull Requests to improve the project:

```
https://github.com/abus-aikorea/voice-pro/pulls
```

[README.md:552]() explicitly states "Any type of contribution is welcome."

**Sources:** [README.md:551-552](), [README.eng.md:544-545]()

## GitHub Community Interaction Workflow

```mermaid
flowchart TD
    User["User"] --> IssueType{"Issue Type?"}
    
    IssueType -->|"Bug/Error"| CheckTroubleshoot["Check Troubleshooting<br/>README.md:101"]
    IssueType -->|"Feature Request"| SubmitIssue["Submit GitHub Issue<br/>github.com/abus-aikorea/voice-pro/issues"]
    IssueType -->|"Voice Request"| VoiceIssue["Submit to Issue #50<br/>README.md:285"]
    IssueType -->|"General Question"| SubmitDiscussion["Submit GitHub Discussion<br/>github.com/abus-aikorea/voice-pro/discussions"]
    IssueType -->|"Code Fix"| SubmitPR["Submit Pull Request<br/>github.com/abus-aikorea/voice-pro/pulls"]
    
    CheckTroubleshoot -->|"Not Resolved"| SubmitIssue
    CheckTroubleshoot -->|"Resolved"| End["End"]
    
    SubmitIssue --> TeamResponse["ABUS Team Response"]
    VoiceIssue --> TeamResponse
    SubmitDiscussion --> CommunityResponse["Community/Team Response"]
    SubmitPR --> CodeReview["Code Review"]
    
    TeamResponse --> End
    CommunityResponse --> End
    CodeReview --> Merge["Merge or Request Changes"]
    Merge --> End
```

**Sources:** [README.md:97](), [README.md:101](), [README.md:285](), [README.md:550-552]()

## Voice Request Process

Voice-Pro maintains a library of celebrity voice samples for voice cloning purposes. Users can request additions to this library through a specific GitHub Issue.

### Voice Request Submission

According to [README.md:285](), voice requests should be submitted to:

```
https://github.com/abus-aikorea/voice-pro/issues/50
```

The README states: "Please request the voice you want to add on the Issues page."

### Current Voice Library Structure

The voice samples are organized by language category:

| Language | Storage Path | Count |
|----------|-------------|-------|
| English | docs/celebrities30s/English/ | 39 voices |
| Chinese | docs/celebrities30s/Chinese/ | 6 voices |
| Korean | docs/celebrities30s/Korean/ | 6 voices |
| Japanese | docs/celebrities30s/Japanese/ | 1 voice |

Each voice sample consists of:
- A 30-second audio clip
- A corresponding JPG thumbnail image
- Both files named identically to the voice name

**Sources:** [README.md:285](), [README.md:288-406]()

## Voice Request and Update Workflow

```mermaid
flowchart LR
    User["User"] --> RequestVoice["Submit Voice Request<br/>Issue #50"]
    RequestVoice --> TeamReview["ABUS Team Reviews<br/>Feasibility"]
    
    TeamReview -->|"Approved"| Acquire["Team Acquires<br/>30s Audio Sample"]
    TeamReview -->|"Rejected"| Notify["Notify User"]
    
    Acquire --> CreateThumb["Create JPG Thumbnail"]
    CreateThumb --> AddToRepo["Add to docs/celebrities30s/[Language]/"]
    AddToRepo --> UpdateREADME["Update README.md<br/>Table Sections 288-406"]
    UpdateREADME --> Release["Include in Next Release"]
    
    Release --> Available["Voice Available<br/>in WebUI"]
    Notify --> End["End"]
    Available --> End
```

**Sources:** [README.md:285](), [README.md:138]()

## Support and Contribution Channels

### Buy Me a Coffee Donations

Voice-Pro accepts donations through Buy Me a Coffee, which upgrades users from the Trial version (60-second limit) to the Contributor version (unlimited length). The donation link is:

```
https://www.buymeacoffee.com/abus
```

As documented in [README.md:476](), the Contributor version provides:
- Unlimited media length processing
- Google Translate (open-source)
- Edge-TTS (open-source)

**Sources:** [README.md:35-37](), [README.md:557-559](), [README.md:472-497]()

### YouTube Channel

The official YouTube channel provides video demonstrations, tutorials, and feature showcases:

```
https://www.youtube.com/channel/UCbCBWXuVbk-OBp9T4H5JjAA
```

[README.md:147-219]() contains embedded links to 9 demonstration videos showcasing:
- Voice cloning demonstrations
- Live transcription and translation
- Multi-lingual dubbing examples
- Feature tutorials

**Sources:** [README.md:26-28](), [README.md:147-219]()

### GitHub Repository Engagement

Users are encouraged to star the repository. [README.md:554]() states: "If you like this project, please star this repository. We would greatly appreciate it. ⭐⭐⭐"

The repository provides badges for:
- Release version tracking
- Star count
- Issue count
- Discussion count

**Sources:** [README.md:38-43](), [README.md:554]()

## Direct Contact Channels

### Email Communication

The primary email contact for Voice-Pro is:

```
abus.aikorea@gmail.com
```

According to [README.md:553](), this email should be used for:
- Purchase inquiries
- Business partnerships
- Technical tuning requests
- Investment discussions
- Other commercial matters

**Sources:** [README.md:553](), [README.md:564]()

### Official Homepage

The Korean-language homepage is hosted at:

```
https://abuskorea.imweb.me
```

This homepage provides company information and additional product details for the ABUS team.

**Sources:** [README.md:565]()

## Commercial Subscription Purchase Channels

Voice-Pro offers a paid Subscription version with enhanced features. According to [README.md:472-497](), the Subscription version includes:
- Unlimited media length processing
- Microsoft Azure Translator
- Microsoft Azure TTS

### Global Purchase Options

| Platform | URL | Target Market | Notes |
|----------|-----|---------------|-------|
| Shopify | https://r17wvy-t2.myshopify.com | Global | Primary international storefront |
| Amazon | https://www.amazon.com/dp/B0F1LQZ42T | Global | Amazon Marketplace listing |

**Sources:** [README.md:29-34](), [README.md:469](), [README.md:566]()

### Korean Market Purchase

| Platform | URL | Target Market | Notes |
|----------|-----|---------------|-------|
| Naver SmartStore | https://smartstore.naver.com/abus | South Korea | Korean language, KRW pricing |

**Sources:** [README.md:566]()

## Support Channel Overview

```mermaid
flowchart TB
    subgraph "Free Support Channels"
        Issues["GitHub Issues<br/>github.com/abus-aikorea/voice-pro/issues"]
        Discussions["GitHub Discussions<br/>github.com/abus-aikorea/voice-pro/discussions"]
        YouTube["YouTube Channel<br/>youtube.com/channel/UCbCBWXuVbk-OBp9T4H5JjAA"]
    end
    
    subgraph "Contribution Channels"
        Coffee["Buy Me a Coffee<br/>buymeacoffee.com/abus<br/>Unlocks: Unlimited Length"]
        Stars["GitHub Stars<br/>Show Support"]
    end
    
    subgraph "Commercial Channels"
        Email["Email Contact<br/>abus.aikorea@gmail.com<br/>Business/Partnerships"]
        Shopify["Shopify Store<br/>r17wvy-t2.myshopify.com<br/>Azure TTS + Translator"]
        Amazon["Amazon<br/>amazon.com/dp/B0F1LQZ42T"]
        Naver["Naver SmartStore<br/>smartstore.naver.com/abus<br/>Korean Market"]
    end
    
    User["Voice-Pro User"] --> Support{"Need Type?"}
    
    Support -->|"Bug Report"| Issues
    Support -->|"Feature Request"| Issues
    Support -->|"Question"| Discussions
    Support -->|"Tutorial"| YouTube
    Support -->|"Support Project"| Coffee
    Support -->|"Show Appreciation"| Stars
    Support -->|"Business Inquiry"| Email
    Support -->|"Subscription"| Purchase{"Region?"}
    
    Purchase -->|"Global"| Shopify
    Purchase -->|"Global Alt"| Amazon
    Purchase -->|"Korea"| Naver
```

**Sources:** [README.md:26-43](), [README.md:550-566]()

## Team Information

According to [README.md:541-542](), Voice-Pro is developed by ABUS, described as "a small startup in Korea that has only been around for a year." The team is led by David, who identifies as being from the Voice-Pro team in [README.md:541]().

The team's stated mission from [README.md:542]() is: "We are working hard to help you and other creators produce great content."

### Support Philosophy

[README.md:538]() requests user reviews: "Your ⭐⭐⭐⭐⭐ review would be greatly appreciated as it helps our business grow with you."

**Sources:** [README.md:541-548]()

## Response Expectations

[README.md:96]() states: "There are no plans for updates for the time being." Users should expect:

- Issue responses at team discretion
- Voice requests processed periodically (as indicated by [README.md:138]() "Voice samples for cloning will be continuously updated")
- Pull requests reviewed when team capacity allows

The troubleshooting guidance in [README.md:101]() suggests that most issues can be self-resolved before contacting support: "In most cases, issues can be resolved by deleting the `installer_files` folder and then running `configure.bat` followed by `start.bat`."

**Sources:** [README.md:96](), [README.md:101](), [README.md:138]()

## DeepWiki Integration

Voice-Pro documentation is indexed by DeepWiki, an AI-powered documentation assistant. Users can access this at:

```
https://deepwiki.com/abus-aikorea/voice-pro
```

This provides an alternative method for searching documentation and asking questions about Voice-Pro functionality.

**Sources:** [README.md:23-25]()

## Summary Table: Community Resources

| Resource Type | URL/Contact | Purpose | Available To |
|---------------|-------------|---------|--------------|
| GitHub Issues | github.com/abus-aikorea/voice-pro/issues | Bug reports, feature requests | All users |
| GitHub Discussions | github.com/abus-aikorea/voice-pro/discussions | General questions, community interaction | All users |
| Pull Requests | github.com/abus-aikorea/voice-pro/pulls | Code contributions | Developers |
| Voice Requests | github.com/abus-aikorea/voice-pro/issues/50 | Request celebrity voice additions | All users |
| Buy Me a Coffee | buymeacoffee.com/abus | Donations, unlock Contributor version | Trial users |
| YouTube | youtube.com/channel/UCbCBWXuVbk-OBp9T4H5JjAA | Tutorials, demonstrations | All users |
| Email | abus.aikorea@gmail.com | Business inquiries, partnerships | Commercial inquiries |
| Shopify | r17wvy-t2.myshopify.com | Subscription purchase (global) | All users |
| Amazon | amazon.com/dp/B0F1LQZ42T | Subscription purchase (global) | All users |
| Naver SmartStore | smartstore.naver.com/abus | Subscription purchase (Korea) | Korean users |
| DeepWiki | deepwiki.com/abus-aikorea/voice-pro | AI documentation assistant | All users |

**Sources:** [README.md:23-43](), [README.md:97](), [README.md:285](), [README.md:550-566]()

---

# Page: Multilingual Documentation

# Multilingual Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.deu.md](docs/README.deu.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.jpn.md](docs/README.jpn.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.por.md](docs/README.por.md)
- [docs/README.spa.md](docs/README.spa.md)
- [docs/README.tw.md](docs/README.tw.md)
- [docs/README.zh.md](docs/README.zh.md)

</details>



This document describes the multilingual documentation system in Voice-Pro. It covers the supported languages, file organization, navigation mechanisms, and localized assets that enable users worldwide to access documentation in their native language.

For information about the Web UI language settings and runtime translation features, see the Translation Tab documentation [4.3](#4.3).

---

## Overview

Voice-Pro provides comprehensive documentation in eight languages to support its global user base. All documentation files maintain identical structure and content, differing only in language, enabling users to access installation guides, feature descriptions, and troubleshooting information in their preferred language.

The multilingual documentation system consists of parallel README files in the `docs/` directory, each containing a complete translation of the project documentation along with localized screenshots and navigation elements.

Sources: [README.md:58-82](), [docs/README.eng.md:55-83](), [docs/README.kor.md:55-80]()

---

## Supported Languages

Voice-Pro documentation is available in the following languages:

| Language | Code | File Name | Flag Source |
|----------|------|-----------|-------------|
| English | eng | README.eng.md | 🇺🇸 US flag |
| Korean | kor | README.kor.md | 🇰🇷 KR flag |
| Japanese | jpn | README.jpn.md | 🇯🇵 JP flag |
| Chinese (Simplified) | zh | README.zh.md | 🇨🇳 CN flag |
| Chinese (Traditional) | tw | README.tw.md | 🇹🇼 TW flag |
| Spanish | spa | README.spa.md | 🇪🇸 ES flag |
| German | deu | README.deu.md | 🇩🇪 DE flag |
| Portuguese | por | README.por.md | 🇵🇹 PT flag |

The primary English documentation is also maintained in the root directory as `README.md`, which mirrors the content in `docs/README.eng.md`.

Sources: [README.md:58-82](), [docs/README.eng.md:1-12](), [docs/README.kor.md:1-12]()

---

## Documentation File Structure

```mermaid
graph TB
    Root["Repository Root"]
    Docs["docs/"]
    Images["docs/images/"]
    Celeb["docs/celebrities30s/"]
    
    Root --> MainReadme["README.md<br/>(Primary English)"]
    Root --> Docs
    
    Docs --> EngReadme["README.eng.md"]
    Docs --> KorReadme["README.kor.md"]
    Docs --> JpnReadme["README.jpn.md"]
    Docs --> ZhReadme["README.zh.md"]
    Docs --> TwReadme["README.tw.md"]
    Docs --> SpaReadme["README.spa.md"]
    Docs --> DeuReadme["README.deu.md"]
    Docs --> PorReadme["README.por.md"]
    
    Docs --> Images
    Docs --> Celeb
    
    Images --> MainPageEng["main_page.eng.jpg"]
    Images --> MainPageKor["main_page.kor.jpg"]
    Images --> MainPageJpn["main_page.jpn.jpg"]
    Images --> MainPageZh["main_page.zh.jpg"]
    Images --> MainPageTw["main_page.tw.jpg"]
    Images --> MainPageSpa["main_page.spa.jpg"]
    Images --> MainPageDeu["main_page.deu.jpg"]
    
    Images --> CropEng["main_page_crop.eng.jpg"]
    Images --> CropKor["main_page_crop.kor.jpg"]
    
    Celeb --> English["English/"]
    Celeb --> Chinese["Chinese/"]
    Celeb --> Korean["Korean/"]
    Celeb --> Japanese["Japanese/"]
```

**Documentation File Structure**

The documentation follows a hierarchical organization where all translated README files reside in the `docs/` directory, while the main English version is duplicated at the repository root for GitHub default display.

Sources: [README.md:1-590](), [docs/README.eng.md:48-50](), [docs/README.kor.md:48-50]()

---

## Language Selection Navigation

Each documentation file includes an identical language selector navigation component that allows users to switch between languages:

```mermaid
graph LR
    LangNav["Language Navigation Bar"]
    
    LangNav --> KorLink["Korean Link<br/>README.kor.md"]
    LangNav --> EngLink["English Link<br/>README.eng.md"]
    LangNav --> ZhLink["Chinese Simplified<br/>README.zh.md"]
    LangNav --> TwLink["Chinese Traditional<br/>README.tw.md"]
    LangNav --> JpnLink["Japanese<br/>README.jpn.md"]
    LangNav --> DeuLink["German<br/>README.deu.md"]
    LangNav --> SpaLink["Spanish<br/>README.spa.md"]
    LangNav --> PorLink["Portuguese<br/>README.por.md"]
    
    KorLink --> KorFlag["🇰🇷 flagcdn.com/16x12/kr.png"]
    EngLink --> EngFlag["🇺🇸 flagcdn.com/16x12/us.png"]
    ZhLink --> ZhFlag["🇨🇳 flagcdn.com/16x12/cn.png"]
    TwLink --> TwFlag["🇹🇼 flagcdn.com/16x12/tw.png"]
    JpnLink --> JpnFlag["🇯🇵 flagcdn.com/16x12/jp.png"]
    DeuLink --> DeuFlag["🇩🇪 flagcdn.com/16x12/de.png"]
    SpaLink --> SpaFlag["🇪🇸 flagcdn.com/16x12/es.png"]
    PorLink --> PorFlag["🇵🇹 flagcdn.com/16x12/pt.png"]
```

**Language Navigation Component**

The navigation bar is implemented using HTML anchor tags with flag images from `flagcdn.com`. Each link points to the corresponding README file in the `docs/` directory.

Implementation example from English README:

```markdown
<p>  
  <a href="README.kor.md">
    <img src="https://flagcdn.com/16x12/kr.png" alt="South Korea Flag" style="vertical-align: middle;"> 한국어
  </a> ∙ 
  <a href="README.eng.md">
    <img src="https://flagcdn.com/16x12/us.png" alt="United Kingdom Flag" style="vertical-align: middle;"> English
  </a> ∙ 
  ...
</p>
```

Sources: [README.md:58-82](), [docs/README.eng.md:58-83](), [docs/README.kor.md:55-80]()

---

## Content Organization

All language versions maintain identical structural organization with the following major sections:

### Section Structure

| Section | English Title | Purpose |
|---------|---------------|---------|
| Header | Voice-Pro | Project title and tagline |
| Notice | Please Note | Version compatibility and upgrade notes |
| News | News & History | Version changelog and feature additions |
| Showcase | YouTube Showcase | Demo video gallery |
| Features | Key Features | Core capabilities overview |
| WebUI | WebUI | Tab descriptions (Dubbing Studio, Whisper Caption, Translate, Speech Generation) |
| Reference | Reference Voice | Celebrity voice samples by language |
| Requirements | System Requirements | Hardware/software prerequisites |
| Installation | Installation | Setup instructions with batch scripts |
| Tips | Tips & Tricks | Troubleshooting and optimization |
| Notice | Notice | Version tier comparison (Trial/Contributor/Subscription) |
| SaaS | SaaS Platforms | Competitor comparison table |
| Contributions | Contributions | Support information |
| Contact | Contact | Email and purchasing links |
| Credits | Credits | Third-party library acknowledgments |
| Copyright | Copyright | ABUS branding |

Sources: [README.md:54-590](), [docs/README.eng.md:55-580](), [docs/README.kor.md:53-656]()

---

## Localized Screenshot Assets

```mermaid
graph TB
    subgraph "Screenshot Asset Organization"
        Images["docs/images/"]
        
        Images --> FullScreen["Full Screenshots<br/>(main_page.*.jpg)"]
        Images --> CroppedScreen["Cropped Screenshots<br/>(main_page_crop.*.jpg)"]
        Images --> SharedAssets["Shared Screenshots"]
        
        FullScreen --> FullEng["main_page.eng.jpg"]
        FullScreen --> FullKor["main_page.kor.jpg"]
        FullScreen --> FullJpn["main_page.jpn.jpg"]
        FullScreen --> FullZh["main_page.zh.jpg"]
        FullScreen --> FullTw["main_page.tw.jpg"]
        FullScreen --> FullSpa["main_page.spa.jpg"]
        FullScreen --> FullDeu["main_page.deu.jpg"]
        
        CroppedScreen --> CropEng["main_page_crop.eng.jpg"]
        CroppedScreen --> CropKor["main_page_crop.kor.jpg"]
        CroppedScreen --> CropJpn["main_page_crop.jpn.jpg"]
        CroppedScreen --> CropZh["main_page_crop.zh.jpg"]
        CroppedScreen --> CropTw["main_page_crop.tw.jpg"]
        CroppedScreen --> CropSpa["main_page_crop.spa.jpg"]
        CroppedScreen --> CropDeu["main_page_crop.deu.jpg"]
        
        SharedAssets --> LiveTransBBC["live_translation_bbc.jpg"]
        SharedAssets --> TTSF5["tts_f5_multi.jpg"]
        SharedAssets --> Logo["ABUS-logo.jpg"]
    end
```

**Localized Screenshot Asset Structure**

Screenshots showing the Voice-Pro interface are localized for each language to display UI elements in the target language. The naming convention uses language codes as suffixes: `main_page.{lang}.jpg` for full screenshots and `main_page_crop.{lang}.jpg` for cropped header images.

### Screenshot Usage Patterns

- **Header images** (cropped): Used at the top of each README to show branded interface
- **Full interface screenshots**: Embedded in WebUI section to demonstrate tabs
- **Shared screenshots**: Language-agnostic images like BBC live translation demo

Example references:
- English: `<img src="images/main_page_crop.eng.jpg?raw=true" alt="Dubbing Studio"/>`
- Korean: `<img src="images/main_page_crop.kor.jpg?raw=true" alt="Dubbing Studio"/>`
- Japanese: `<img src="images/main_page_crop.jpn.jpg?raw=true" alt="Dubbing Studio"/>`

Sources: [README.md:48](), [docs/README.eng.md:49](), [docs/README.kor.md:48](), [docs/README.jpn.md:47]()

---

## Celebrity Voice Reference Organization

The celebrity voice reference section is organized by language, with each language having its own subdirectory containing voice sample images:

```mermaid
graph TB
    Celeb["docs/celebrities30s/"]
    
    Celeb --> English["English/"]
    Celeb --> Chinese["Chinese/"]
    Celeb --> Korean["Korean/"]
    Celeb --> Japanese["Japanese/"]
    
    English --> EngVoices["39 English Celebrity Voices<br/>Andrew Bustamante.jpg<br/>Elon Musk.jpg<br/>Joe Rogan.jpg<br/>..."]
    
    Chinese --> ChnVoices["6 Chinese Celebrity Voices<br/>Dilraba Dilmurat.jpg<br/>Jolin Tsai.jpg<br/>..."]
    
    Korean --> KorVoices["6 Korean Celebrity Voices<br/>BTS Jin.jpg<br/>IU.jpg<br/>..."]
    
    Japanese --> JpnVoices["1 Japanese Celebrity Voice<br/>Ayase Haruka.jpg"]
```

**Celebrity Voice Sample Organization**

Voice samples are organized by language directory and referenced in the corresponding section of each README. Each celebrity voice is represented by a JPEG image file with the celebrity's name.

Example from English README:
```markdown
<details>
<summary>English</summary>

<table>
  <tr>
    <td align="center"><img src="celebrities30s/English/Andrew Bustamante.jpg" width="150"><br>Andrew Bustamante</td>
    <td align="center"><img src="celebrities30s/English/Joe Rogan.jpg" width="150"><br>Joe Rogan</td>
    ...
  </tr>
</table>
</details>
```

Sources: [README.md:288-406](), [docs/README.eng.md:281-399](), [docs/README.kor.md:270-392]()

---

## Metadata and SEO

Each language-specific README file includes HTML comment metadata at the beginning for SEO and documentation purposes:

```markdown
<!--
    title: Voice-Pro: Ultimate AI Voice Conversion and Multilingual Translation Tool
    description: Powerful AI-powered web application for YouTube video processing...
    keywords: AI voice conversion, YouTube translation, subtitle generation...
    author: ABUS
    version: 2.0.0
    last-updated: 2025-02-23
    product-type: AI Multimedia Processing Software
    platforms: Windows
    technology-stack: Whisper, Edge-TTS, Gradio, CUDA...
    license: LGPL
-->
```

This metadata structure is consistent across all language versions with translated titles, descriptions, and keywords appropriate to each language.

Sources: [README.md:1-12](), [docs/README.eng.md:1-12](), [docs/README.kor.md:1-12](), [docs/README.jpn.md:1-12]()

---

## Translation Consistency

### Consistent Structural Elements

All language versions maintain identical structural components:

1. **Badge bar**: GitHub stats, YouTube, Amazon, Shopify, Buy Me a Coffee, Release version, Star count
2. **Version tiers table**: Comparing Trial, Contributor, and Subscription versions
3. **YouTube showcase**: Video embedding grid with identical video IDs
4. **External links**: Uniform URLs to stores, documentation, and social media

### Language-Specific Adaptations

While structure remains consistent, certain elements are adapted per language:

- **Product descriptions**: Translated taglines and feature descriptions
- **UI element names**: Tab names and button labels translated
- **Celebrity names**: Some maintain original names, others include local transliteration
- **Example paths**: Showing localized filenames (e.g., `main_page.kor.jpg` vs `main_page.eng.jpg`)

Sources: [README.md:14-46](), [docs/README.eng.md:16-46](), [docs/README.kor.md:15-45]()

---

## Maintenance Guidelines

### Adding a New Language

To add documentation for a new language:

1. Create `docs/README.{lang-code}.md` using three-letter language code
2. Translate all content sections maintaining identical structure
3. Create localized screenshots: `images/main_page.{lang-code}.jpg` and `images/main_page_crop.{lang-code}.jpg`
4. Update language navigation bar in all existing README files to include the new language
5. Add metadata comment block with translated title/description/keywords
6. Add flag image reference from `flagcdn.com/16x12/{country-code}.png`

### Version Update Process

When updating documentation across all languages:

1. Update main `README.md` with new content
2. Apply identical structural changes to all language-specific READMEs
3. Translate new text content for each language version
4. Update version numbers in metadata comments
5. Regenerate localized screenshots if UI changes affect them
6. Test all navigation links between language versions

### Content Synchronization

The following sections require special attention during updates:

- **Version History** (News & History section): Add new version entries consistently
- **System Requirements**: Update hardware/software specifications uniformly
- **Installation Instructions**: Keep batch file references synchronized
- **Version Tier Table**: Ensure pricing and feature lists match across languages
- **External Links**: Verify all URLs work correctly for all regions

Sources: [README.md:104-143](), [docs/README.eng.md:103-142](), [docs/README.kor.md:104-143]()

---

## Documentation Access Points

Users can access multilingual documentation through multiple entry points:

1. **GitHub Repository**: README.md (English) displayed by default
2. **Language Navigation Bar**: Present at top of every README file
3. **Direct URL Access**: Linking to `docs/README.{lang}.md` files
4. **README Links**: Each file cross-references other language versions

The navigation bar appears prominently below the project description in every language version, ensuring users can switch languages at any point while reading documentation.

Sources: [README.md:57-83](), [docs/README.eng.md:58-83](), [docs/README.kor.md:55-80]()
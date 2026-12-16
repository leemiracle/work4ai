<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 1 Voice-Pro Overview · fetched 2026-11-19 -->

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


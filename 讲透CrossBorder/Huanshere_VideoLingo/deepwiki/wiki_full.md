# Page: VideoLingo Overview

# VideoLingo Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/pages/docs/docker.en-US.md](docs/pages/docs/docker.en-US.md)
- [docs/pages/docs/docker.zh-CN.md](docs/pages/docs/docker.zh-CN.md)
- [docs/pages/docs/introduction.en-US.md](docs/pages/docs/introduction.en-US.md)
- [docs/pages/docs/introduction.zh-CN.md](docs/pages/docs/introduction.zh-CN.md)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [translations/README.es.md](translations/README.es.md)
- [translations/README.fr.md](translations/README.fr.md)
- [translations/README.ja.md](translations/README.ja.md)
- [translations/README.ru.md](translations/README.ru.md)
- [translations/README.zh-TW.md](translations/README.zh-TW.md)
- [translations/README.zh.md](translations/README.zh.md)

</details>



This document provides a technical overview of VideoLingo, a comprehensive video translation, localization, and dubbing system. It explains the system's architecture, core components, processing pipeline, and integration points to help developers understand the codebase structure. For detailed installation instructions, please refer to [Installation and Setup](#2), and for specific feature documentation, see [Key Features and Capabilities](#1.1).

## Purpose and Scope

VideoLingo is an all-in-one tool designed to transform videos across language barriers by providing high-quality translations and dubbing. Unlike conventional machine translation tools, it focuses on creating "Netflix-quality" subtitles with proper segmentation while strictly maintaining single-line limitations [README.md:15-28](). The system processes videos through a sophisticated pipeline that handles transcription, translation, subtitle generation, and optional dubbing using various AI technologies.

Sources: [README.md:13-15](), [docs/pages/docs/introduction.en-US.md:3-5]()

## System Architecture Overview

```mermaid
graph TD
    User["User"] --> |"Input/Configuration"| UI["st.py (Streamlit UI)"]
    
    subgraph "Core Components"
        UI --> TaskRunner["task_runner.py (TaskRunner)"]
        TaskRunner --> Pipeline["Sequential Pipeline (_1_ytdlp.py to _12_dub_to_vid.py)"]
        UI --> ConfigUtils["config_utils.py"]
        
        Pipeline --> |"Video/Audio"| OutputDir[("output/")]
        ConfigUtils --> |"Read/Write"| ConfigFile[("config.yaml")]
    end
    
    subgraph "External Integrations"
        LLMAPI["ask_gpt.py (ask_gpt)"]
        WhisperX["whisperX_local.py"]
        TTSEngines["tts_main.py"]
    end
    
    Pipeline <--> LLMAPI
    Pipeline <--> WhisperX
    Pipeline <--> TTSEngines
    
    ConfigFile -.-> |"API Keys/Prefs"| LLMAPI
    ConfigFile -.-> |"API Keys/Prefs"| WhisperX
    ConfigFile -.-> |"API Keys/Prefs"| TTSEngines
```

**Core System Architecture Diagram**

VideoLingo follows a modular architecture with a Streamlit-based user interface (`st.py`) that coordinates background tasks via a `TaskRunner` [st.py:1-20](). The system relies on a numbered sequential pipeline located in the `core` directory, ranging from initial download (`_1_ytdlp.py`) to final video muxing (`_12_dub_to_vid.py`). It interfaces with external services via dedicated modules for LLM APIs (using `ask_gpt.py`), local or cloud WhisperX processing, and a unified TTS dispatch system in `tts_main.py`.

Sources: [README.md:17-42](), [st.py:1-20](), [docs/pages/docs/introduction.en-US.md:7-26]()

## Processing Pipeline

```mermaid
flowchart LR
    Input["Video URL/File"] --> Download["_1_ytdlp.py
    (yt-dlp)"]
    Download --> Transcription["_2_extract_audio.py
    whisperX_local.py"]
    Transcription --> Segmentation["_3_1_split_sentence.py
    _3_2_split_meaning.py"]
    Segmentation --> Summary["_4_1_summarize.py
    (Terminology Extraction)"]
    Summary --> Translation["_4_2_translate_all.py
    (Translate-Reflect-Adapt)"]
    Translation --> SubGen["_5_split_sub.py
    _6_gen_sub.py"]
    SubGen --> SubVideo["_7_sub_into_vid.py
    (Subtitled Output)"]
    SubVideo --> Dubbing["_8_1_audio_task.py to _12_dub_to_vid.py
    (Optional Dubbing)"]
```

**Processing Pipeline Flow**

The VideoLingo workflow follows a strict sequential process. First, `_1_ytdlp.py` handles video acquisition. `whisperX_local.py` provides word-level timestamps [README.md:20](). The transcription undergoes a two-stage segmentation: first by NLP markers (`_3_1_split_sentence.py`) and then by LLM-based meaning splitting (`_3_2_split_meaning.py`). Translation uses a unique "Translate-Reflect-Adaptation" 3-step process to ensure cinematic quality [README.md:26](). Subtitles are then formatted to Netflix standards. Optional dubbing involves audio task generation, TTS synthesis via `tts_main.py`, and final merging using FFmpeg.

Sources: [README.md:17-30](), [docs/pages/docs/introduction.en-US.md:10-22]()

## Key Features

| Feature | Description | Core Implementation |
|---------|-------------|---------------------|
| **YouTube Download** | High-speed video download via yt-dlp | `core/_1_ytdlp.py` |
| **WhisperX ASR** | Word-level, low-illusion subtitle recognition | `core/all_whisper_methods/whisperX_local.py` |
| **AI Segmentation** | NLP and AI-powered sentence segmentation | `core/_3_1_split_sentence.py` |
| **Terminology** | AI-generated terminology for coherent translation | `core/_4_1_summarize.py` |
| **3-Step Translation** | Translate-Reflect-Adaptation workflow | `core/_4_2_translate_all.py` |
| **Netflix Standards** | Single-line subtitles only, no multi-line clutter | `core/_5_split_sub.py` |
| **Diverse TTS** | Support for GPT-SoVITS, Azure, FishTTS, and more | `core/all_tts_functions/tts_main.py` |
| **Task Control** | Pause, resume, or stop processing at any step | `st.py` & `core/task_runner.py` |

For a more detailed explanation of these features, see [Key Features and Capabilities](#1.1).

Sources: [README.md:17-42](), [docs/pages/docs/introduction.en-US.md:7-26]()

## TTS Methods

VideoLingo supports a wide array of TTS backends, managed through a unified interface in `tts_main.py`.

*   **Cloud-based:** `azure_tts.py`, `openai_tts.py`, `fish_tts.py`, `sf_fishtts.py` (SiliconFlow), `sf_cosyvoice2.py`.
*   **Local/Custom:** `edge_tts.py` (Free), `gpt_sovits_tts.py`, `f5tts.py`, and a `custom_tts.py` template for user extensions [docs/pages/docs/start.en-US.md:40]().
*   **302.ai Integration:** A unified gateway for multiple services including LLM, Whisper, and TTS [README.md:167]().

For more detailed information about the TTS methods and their configuration, see [TTS Methods and Configuration](#8.1).

Sources: [README.md:30](), [README.md:162-167](), [docs/pages/docs/introduction.en-US.md:100-105]()

## Installation and Deployment

VideoLingo provides several paths for setup:
1.  **uv (Recommended):** Uses `setup_env.py` for an automated, isolated Python 3.10 environment [README.md:97-111]().
2.  **Docker:** A CUDA-enabled containerized environment for consistent deployment [README.md:153-159]().
3.  **Conda:** Traditional environment management (no longer recommended) [README.md:123-125]().

For detailed installation instructions, see [Installation and Setup](#2).

## Language Support

| Category | Supported Languages |
|---------|---------------------|
| **Input (ASR)** | English, Russian, French, German, Italian, Spanish, Japanese, Chinese (punctuation-enhanced) |
| **Translation** | All languages (LLM-dependent) |
| **UI** | English, Simplified Chinese, Traditional Chinese, Japanese, Spanish, Russian, French |

Sources: [README.md:72-80](), [docs/pages/docs/introduction.en-US.md:49-57]()

## Current Limitations

1.  **Background Noise:** WhisperX (wav2vac) performance can degrade with loud music; Voice Separation Enhancement is recommended [README.md:173]().
2.  **Numeric Truncation:** wav2vac may fail to map numbers (e.g., "1") to spoken forms ("one"), leading to early truncation [README.md:173]().
3.  **JSON Strictness:** Weaker LLMs may fail to produce the strict JSON required for the pipeline [README.md:175]().
4.  **Monolingual Focus:** Multilingual videos will only retain the primary language during word-level alignment [README.md:179]().
5.  **Single Speaker:** The system currently lacks reliable multi-character separate dubbing [README.md:181]().

For troubleshooting these limitations, see [Troubleshooting and Error Handling](#12).

Sources: [README.md:171-181](), [docs/pages/docs/introduction.en-US.md:107-117]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/pages/_meta.en-US.json](docs/pages/_meta.en-US.json)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [docs/pages/docs/tech.en-US.md](docs/pages/docs/tech.en-US.md)
- [docs/pages/docs/tech.zh-CN.md](docs/pages/docs/tech.zh-CN.md)
- [translations/README.es.md](translations/README.es.md)
- [translations/README.fr.md](translations/README.fr.md)
- [translations/README.ja.md](translations/README.ja.md)
- [translations/README.ru.md](translations/README.ru.md)
- [translations/README.zh-TW.md](translations/README.zh-TW.md)
- [translations/README.zh.md](translations/README.zh.md)

</details>



This page provides a comprehensive overview of VideoLingo's core features and technical capabilities. VideoLingo is an all-in-one video translation, localization, and dubbing tool designed to generate high-quality subtitles and dubbed audio across multiple languages, adhering to professional standards.

## Overview of VideoLingo's Core Capabilities

VideoLingo offers a comprehensive set of features for video translation and localization, orchestrated through a modular pipeline.

Title: VideoLingo Pipeline Architecture
```mermaid
graph TD
    subgraph "Input Processing [core/_1_ytdlp.py]"
        YTDownload["YouTube Download\nvia yt-dlp"]
        LocalUpload["Local Video\nUpload"]
    end

    subgraph "Transcription Engine [core/_2_asr.py]"
        WhisperX["WhisperX Transcription\nWord-level timestamps"]
        VoiceSep["Demucs Vocal\nSeparation"]
    end

    subgraph "Text Processing [core/_3_1_split_nlp.py]"
        NLPSeg["spaCy & LLM\nSegmentation"]
        TermExtract["Terminology Extraction\n_4_1_summarize.py"]
        Translation["Translate-Reflect-Adapt\n_4_2_translate.py"]
        SubFormat["Single-line Formatting\n_5_split_sub.py"]
    end

    subgraph "Dubbing System [core/tts_backend/tts_main.py]"
        TTS["Multiple TTS Engines"]
        AudioAdj["Speed & Timing\nAdjustment"]
        AudioMerge["Audio Merging\n_11_merge_audio.py"]
    end

    YTDownload --> WhisperX
    LocalUpload --> WhisperX
    VoiceSep -.-> WhisperX
    WhisperX --> NLPSeg
    NLPSeg --> TermExtract
    TermExtract --> Translation
    Translation --> SubFormat
    SubFormat --> TTS
    TTS --> AudioAdj
    AudioAdj --> AudioMerge
```

Sources: [README.md:15-30](), [docs/pages/docs/tech.en-US.md:1-9]()

## Video Input and Acquisition

VideoLingo provides multiple ways to acquire video content for processing:

1.  **YouTube Video Download**: Integrated `yt-dlp` for direct downloading of YouTube videos by URL. The system handles filename sanitization and resolution selection in `core/_1_ytdlp.py`. [core/_1_ytdlp.py:18-18]()
2.  **Local Video Upload**: Support for uploading locally stored video files via the Streamlit interface in `download_video_section.py`. [core/st_utils/download_video_section.py:92-92]()

Sources: [README.md:18](), [docs/pages/docs/tech.en-US.md:16-18]()

## Transcription Technology

VideoLingo uses advanced speech recognition technology to accurately transcribe video content with word-level precision.

Title: Transcription Data Flow
```mermaid
graph LR
    Video["Input Video"] --> VoiceSep["Demucs Vocal Separation\ncore/asr_backend/demucs_vl.py"]
    VoiceSep --> WhisperX["WhisperX Engine\ncore/asr_backend/whisperX_local.py"]
    WhisperX --> WordLevel["Word-level\nTimestamps"]
    WordLevel --> Transcription["Raw Transcription\nDataFrame"]
    
    subgraph "Supported Languages [README.md]"
        English["English 🤩"]
        Russian["Russian 😊"]
        French["French 🤩"]
        German["German 🤩"]
        Italian["Italian 🤩"]
        Spanish["Spanish 🤩"]
        Japanese["Japanese 😐"]
        Chinese["Chinese* 😊"]
    end
    
    Transcription --> NLP["NLP Processing\ncore/spacy_utils/"]
```

Key transcription features:
-   **WhisperX Integration**: Provides word-level transcription with precise timestamps using `whisperX_local.py` or `whisperX_302.py`. [core/asr_backend/whisperX_local.py:24-24]()
-   **Voice Separation Enhancement**: Employs `htdemucs` in `demucs_vl.py` to separate audio into vocal and background tracks to improve ASR quality. [core/asr_backend/demucs_vl.py:22-22]()
-   **Low-illusion Recognition**: Minimizes hallucination in speech recognition through alignment models. [README.md:20-20]()
-   **Multi-Backend Support**: Includes local execution, 302.ai API, and ElevenLabs Speech to Text. [docs/pages/docs/tech.en-US.md:24-26]()

Sources: [README.md:20-22](), [README.md:74-78](), [docs/pages/docs/tech.en-US.md:20-27]()

## Intelligent Subtitle Processing

The system produces high-quality subtitles using a combination of NLP and AI techniques:

1.  **Sentence Segmentation**: Uses a four-stage spaCy pipeline (`split_by_mark`, `split_by_comma`, `split_by_connector`, `split_long_by_root`) to segment text into natural units. [core/spacy_utils/load_nlp_model.py:32-37]()
2.  **Meaning-Based Splitting**: Uses `core/_3_2_split_meaning.py` to intelligently split long sentences based on semantics via LLM. [core/_3_2_split_meaning.py:39-39]()
3.  **Netflix-standard Single-line Subtitles**: Strictly enforces single-line subtitle formatting to ensure readability and professional quality. [README.md:28-28]()
4.  **CJK Length Weighting**: Handles the unique display width of CJK characters in `_5_split_sub.py`. [core/_5_split_sub.py:46-46]()

Sources: [README.md:22-28](), [docs/pages/docs/tech.en-US.md:31-39](), [core/_5_split_sub.py:46-46]()

## Translation Quality System

VideoLingo implements a sophisticated **Translate-Reflect-Adaptation** workflow.

Title: Translate-Reflect-Adaptation Logic
```mermaid
graph LR
    Transcription["Transcribed Text"] --> Summary["Terminology Extraction\ncore/_4_1_summarize.py"]
    Summary --> Stage1["Stage 1:\nFaithful Translation"]
    Stage1 --> Stage2["Stage 2:\nReflection & Review"]
    Stage2 --> Stage3["Stage 3:\nExpressive Adaptation"]
    Stage3 --> FinalSubs["Final Subtitles\ncore/_6_gen_sub.py"]
    
    subgraph "Translation Core [core/translate_lines.py]"
        Stage1
        Stage2
        Stage3
    end
```

1.  **Three-Stage Pipeline**: Implemented in `core/translate_lines.py`, the system performs an initial faithful translation, a reflection stage for nuances, and a final adaptation for natural expression. [core/translate_lines.py:41-41]()
2.  **Terminology Management**: Automatically extracts video-specific terms in `core/_4_1_summarize.py` and allows for custom terminology injection via `custom_terms.xlsx`. [core/_4_1_summarize.py:40-40]()
3.  **Parallel Execution**: Uses `ThreadPoolExecutor` for parallel chunk translation to improve speed. [docs/pages/docs/tech.en-US.md:42-42]()

Sources: [README.md:24-26](), [docs/pages/docs/tech.en-US.md:40-43]()

## Dubbing Capabilities

VideoLingo offers a modular dubbing system with extensive TTS engine support.

1.  **TTS Engines**: Supports `azure-tts`, `openai-tts`, `fish-tts`, `GPT-SoVITS`, `edge-tts`, `sf_fishtts`, `sf_cosyvoice2`, and `_302_f5tts`. [README.md:162-165](), [docs/pages/docs/tech.en-US.md:56-64]()
2.  **Audio Processing**:
    -   **Duration Estimation**: Uses `core/tts_backend/estimate_duration.py` to predict speech duration based on syllables. [docs/pages/docs/tech.en-US.md:65-65]()
    -   **Speed Adjustment**: Automatically adjusts generated audio speed using `ffmpeg` to fit within original time constraints. [core/_10_gen_audio.py:67-67]()
    -   **Audio Merging**: Combines dubbed tracks with original background audio in `core/_11_merge_audio.py`. [docs/pages/docs/tech.en-US.md:68-68]()
    -   **Reference Audio**: Extracts segments for voice cloning via `core/_9_refer_audio.py`. [docs/pages/docs/tech.en-US.md:54-54]()

Sources: [README.md:30](), [docs/pages/docs/tech.en-US.md:50-69]()

## Multi-language Support

1.  **Input Language Support**: Currently supports English, Russian, French, German, Italian, Spanish, Japanese, and Chinese. [README.md:74-78]()
2.  **UI Internationalization**: The Streamlit interface is available in multiple languages including English, Simplified Chinese, Traditional Chinese, Japanese, Spanish, Russian, and French via `translations/translations.py`. [README.md:9](), [docs/pages/docs/tech.en-US.md:5-5]()

Sources: [README.md:74-82](), [docs/pages/docs/tech.en-US.md:5-5]()

## API Integration

The system is designed to be model-agnostic and supports various API providers.

-   **LLM APIs**: Supports OpenAI-compatible APIs (GPT, Claude, DeepSeek, Gemini, etc.). [README.md:163-163]()
-   **302.ai Integration**: Provides a unified gateway for LLM, WhisperX, and TTS services with a single API key. [README.md:167-167]()
-   **Local Support**: Can run locally with Ollama (LLM) and Edge-TTS for a free, API-less experience. [README.md:167-167]()
-   **SiliconFlow Support**: High-performance integration for FishTTS and CosyVoice2. [docs/pages/docs/start.en-US.md:34-34]()

Sources: [README.md:162-167](), [docs/pages/docs/tech.en-US.md:74-75]()

## Current Limitations

1.  **WhisperX Sensitivity**: Transcription performance can be degraded by loud background music; vocal separation is recommended. [README.md:173-173]()
2.  **JSON Format Sensitivity**: Weaker LLMs (less than 30B parameters) may fail to provide responses in the strict JSON format required by the pipeline. [README.md:175-175](), [docs/pages/docs/start.en-US.md:24-24]()
3.  **Speaker Diarization**: The system currently cannot dub multiple characters separately as speaker distinction is not sufficiently reliable. [README.md:181-181]()
4.  **Multilingual Transcription**: WhisperX alignment models are language-specific and may delete unrecognized languages in a multilingual video. [README.md:179-179]()

Sources: [README.md:171-182](), [docs/pages/docs/start.en-US.md:24-24]()

---

# Page: Installation and Setup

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

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [OneKeyStart.bat](OneKeyStart.bat)
- [README.md](README.md)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)

</details>



This document outlines the hardware and software requirements for running VideoLingo, a comprehensive video translation and dubbing system. It covers minimum specifications, recommended configurations, and external dependencies needed for optimal performance.

## 1. Hardware Requirements

VideoLingo can run on both CPU and GPU systems, with significantly better performance on GPU-enabled machines. Local transcription via WhisperX is highly dependent on GPU VRAM.

### 1.1 Minimum Requirements

- **CPU**: Multi-core processor (4+ cores recommended).
- **RAM**: 8GB minimum, 16GB recommended.
- **Storage**: 10GB free disk space for application and dependencies.
- **Network**: Stable internet connection for downloading models and API access.

### 1.2 Recommended Configuration

- **GPU**: NVIDIA GPU with CUDA support.
  - **8GB+ VRAM**: Recommended for high-speed batch transcription (`batch_size = 16`) [core/asr_backend/whisperX_local.py:87-87]().
  - **< 8GB VRAM**: Functional for local transcription with reduced batch sizes (`batch_size = 2`) [core/asr_backend/whisperX_local.py:87-87]().
- **RAM**: 16GB or more.
- **Storage**: SSD with 20GB+ free space.

### 1.3 Hardware Compatibility Diagram

```mermaid
flowchart TD
    subgraph "Hardware Components"
        [CPU_Path] --> [CPUSpecs]
        [GPU_Path] --> [GPUSpecs]
        
        [CPUSpecs]["Any multi-core CPU\n(Slower processing)"]
        [GPUSpecs]["NVIDIA GPU with CUDA support\n(Faster processing)"]
        
        [GPUSpecs] --> [VRAM_Reqs]
        
        [VRAM_Reqs]["VRAM Requirements\n- < 8GB: Batch Size 2\n- > 8GB: Batch Size 16"]
        
        [CPU_Path] -.-> [SharedReqs]
        [GPU_Path] -.-> [SharedReqs]
        
        [SharedReqs]["Shared Requirements"] --> [RAM_Specs]
        [SharedReqs] --> [Storage_Specs]
        
        [RAM_Specs]["RAM\n- Minimum: 8GB\n- Recommended: 16GB+"]
        [Storage_Specs]["Storage\n- Minimum: 10GB\n- Recommended: 20GB+ SSD"]
    end
    
    subgraph "Local Transcription (WhisperX)"
        [VRAM_Reqs] --> [WhisperXGPU]
        [CPUSpecs] --> [WhisperXCPU]
        [WhisperXGPU]["WhisperX Transcription\n(Uses float16 or int8)"]
        [WhisperXCPU]["WhisperX Transcription\n(Uses int8, significantly slower)"]
    end
```

Sources: [core/asr_backend/whisperX_local.py:82-94](), [docs/pages/docs/start.en-US.md:126-134]()

## 2. Software Requirements

### 2.1 Operating Systems

VideoLingo supports the following operating systems:

| OS | Supported Versions | Notes |
|------------|-------------------|-------|
| Windows | Windows 10/11 | Full support; automatic CUDA wheel detection via `detect_torch_index` [installer.py:179-192]() |
| macOS | Intel & Apple Silicon | Limited to CPU processing for local transcription [docs/pages/docs/start.en-US.md:126-126]() |
| Linux | Ubuntu, Debian, etc. | Full support for both CPU and GPU processing [Dockerfile:2-15]() |

### 2.2 Core Dependencies

- **Python**: Version 3.10.x is strictly required [setup_env.py:19-19](), [docs/pages/docs/start.zh-CN.md:184-186]().
- **FFmpeg**: Required for video/audio processing. 
  - **Warning**: Avoid `conda-forge` builds as they often lack `libmp3lame` encoder [docs/pages/docs/start.zh-CN.md:141-141]().
- **uv**: Recommended package manager for automated environment setup [setup_env.py:145-145](), [docs/pages/docs/start.en-US.md:143-145]().

### 2.3 GPU Software Stack (Windows/Linux)

For NVIDIA GPU acceleration, the system automatically detects and maps CUDA versions to PyTorch wheels [installer.py:179-192]().

- **CUDA Toolkit**: 12.6+ recommended [docs/pages/docs/start.zh-CN.md:129-129]().
- **CUDNN**: 9.3.0 recommended [docs/pages/docs/start.zh-CN.md:130-130]().
- **RTX 50 Series (Blackwell)**: Automatically uses `cu129` wheels for `sm_100` kernel support [docs/pages/docs/start.zh-CN.md:134-134]().

### 2.4 Software Dependencies Diagram

```mermaid
flowchart TD
    [VideoLingo_System] --> [CoreDeps]
    [VideoLingo_System] --> [PythonPackages]
    
    [CoreDeps] --> [Python_310]
    [CoreDeps] --> [FFmpeg_Full]
    
    [Python_310]["Python 3.10.x"]
    [FFmpeg_Full]["FFmpeg\n(Full version with libmp3lame)"]
    
    subgraph "NVIDIA Runtime"
        [CUDA_Toolkit]["CUDA 12.6+"]
        [CUDNN_930]["CUDNN 9.3.0"]
        [PyTorch_Wheel]["PyTorch (Auto-mapped to cu126/128/129)"]
    end
    
    subgraph "Key Python Entities"
        [WhisperX_Pkg]["whisperx"]
        [Streamlit_Pkg]["streamlit"]
        [CTranslate2_Pkg]["ctranslate2"]
        [Demucs_Pkg]["demucs"]
    end
    
    [PythonPackages] --> [WhisperX_Pkg]
    [PythonPackages] --> [Streamlit_Pkg]
    [PythonPackages] --> [CTranslate2_Pkg]
    [PythonPackages] --> [Demucs_Pkg]
```

Sources: [installer.py:34-38](), [installer.py:179-192](), [docs/pages/docs/start.zh-CN.md:128-141]()

## 3. Python Package Dependencies

The following key packages are defined and managed via `installer.py` and `requirements.txt`.

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.8.0 | Deep learning backend [installer.py:34-34]() |
| `whisperx` | Latest | Local transcription and alignment [installer.py:37-37]() |
| `streamlit` | Latest | Web UI framework [setup.py:13-13]() |
| `demucs` | Git-based | Vocal separation [installer.py:38-38]() |
| `spacy` | Latest | NLP for segmentation [installer.py:37-37]() |

Sources: [requirements.txt:1-36](), [installer.py:34-38]()

## 4. External API Requirements

VideoLingo supports a hybrid approach: high-quality cloud APIs or fully local processing.

### 4.1 API Integration Diagram

```mermaid
flowchart TD
    [VideoLingo_Pipeline] --> [LLM_Task]
    [VideoLingo_Pipeline] --> [TTS_Task]
    
    subgraph "LLM_Providers"
        [Claude_Sonnet]["claude-sonnet-4.6 (Recommended)"]
        [GPT_4o]["gpt-4o"]
        [DeepSeek_V3]["deepseek-v3"]
        [Ollama_Local]["Ollama (Local Qwen/Llama)"]
    end
    
    subgraph "TTS_Providers"
        [Azure_TTS]["Azure TTS (Natural)"]
        [OpenAI_TTS]["OpenAI TTS (Emotional)"]
        [Fish_TTS]["Fish TTS (Voice Clone)"]
        [Edge_TTS]["Edge TTS (Free/Local)"]
        [GPT_SoVITS_Local]["GPT-SoVITS (Local Clone)"]
    end
    
    [LLM_Task] --> [LLM_Providers]
    [TTS_Task] --> [TTS_Providers]
```

Sources: [docs/pages/docs/start.en-US.md:8-40](), [docs/pages/docs/start.zh-CN.md:8-40]()

### 4.2 API Performance Comparison

| Service | Requirement | Quality | Notes |
|---------|-------------|---------|-------|
| **Claude/GPT** | API Key | 🤩 High | Best for complex JSON translation tasks [docs/pages/docs/start.en-US.md:10-12]() |
| **Ollama** | Local | 😃 Good | Requires models > 30B for best results [docs/pages/docs/start.en-US.md:24-24]() |
| **Azure TTS** | API Key | 🤩 High | Natural effect, recommended [docs/pages/docs/start.en-US.md:31-31]() |
| **Edge TTS** | None | 😐 Average| Completely free and local [docs/pages/docs/start.en-US.md:35-35]() |
| **GPT-SoVITS**| Local | 🏆 Best | Best voice cloning, complex setup [docs/pages/docs/start.en-US.md:36-36]() |

## 5. Performance Considerations

### 5.1 Local Transcription (WhisperX)
The local transcription backend in `whisperX_local.py` adjusts its behavior based on available VRAM:
- **GPU Memory > 8GB**: Uses `batch_size = 16` and `float16` (if supported) [core/asr_backend/whisperX_local.py:87-88]().
- **GPU Memory < 8GB**: Uses `batch_size = 2` and `int8` [core/asr_backend/whisperX_local.py:87-88]().
- **CPU Only**: Uses `batch_size = 1` and `int8` [core/asr_backend/whisperX_local.py:91-92]().

### 5.2 Network Requirements
- **HuggingFace Access**: Required for initial model downloads. The system automatically pings and selects the fastest mirror (e.g., `hf-mirror.com`) [core/asr_backend/whisperX_local.py:55-76]().
- **API Latency**: High-speed internet is recommended for multi-step LLM translation chains.

Sources: [core/asr_backend/whisperX_local.py:55-94](), [docs/pages/docs/start.en-US.md:4-4]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [OneKeyStart.bat](OneKeyStart.bat)
- [VideoLingo_colab.ipynb](VideoLingo_colab.ipynb)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [install.py](install.py)
- [installer.py](installer.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)
- [st.py](st.py)

</details>



This page details the various methods available for installing and deploying VideoLingo. The system is designed with a stage-based installation architecture to handle heavy dependencies like PyTorch, WhisperX, and Demucs efficiently.

## Installation Options Overview

VideoLingo provides four distinct installation methods to accommodate different user needs:

1.  **Local Installation** using `setup_env.py` and `installer.py` - The primary method using the `uv` package manager for high-speed dependency resolution.
2.  **Google Colab** using `VideoLingo_colab.ipynb` - Cloud-based installation with free GPU access.
3.  **Docker Container** using `Dockerfile` - Containerized deployment for portable and isolated environments.
4.  **Windows OneKeyStart** using `.bat` files - A simplified entry point for Windows users that automates environment activation and repair.

### Installation Flow and Code Entities

The following diagram maps the installation process to specific code entities and scripts.

```mermaid
graph TD
    User["User"] --> Setup["setup_env.py\nEnvironment Creator"]
    Setup -->|1. Install uv| UV["uv binary"]
    Setup -->|2. Create Venv| Venv[".venv / shared venv"]
    Setup -->|3. Call| Installer["installer.py\nStage-based Installer"]
    
    subgraph "installer.py Stages"
        S1["install_bootstrap()\nrequests, rich, etc."]
        S2["maybe_configure_mirror()\npypi_autochoose.py"]
        S3["install_torch()\nNVIDIA GPU Detection"]
        S4["pip_install(reqs)\nrequirements.txt"]
        S5["install_whisperx()\nASR Engine"]
        S6["install_spacy_models()\nen_core_web_md"]
        S7["install_demucs()\nOptional Vocal Separation"]
    end
    
    Installer --> S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7
    S7 --> Done["save_state()\n.videolingo-install.json"]
    
    Done --> Launch["st.py\nStreamlit UI"]
```

Sources: [setup_env.py:151-180](), [installer.py:1-11](), [installer.py:194-275]()

## Local Installation Architecture

The installation logic is split between `setup_env.py` (which manages the Python virtual environment) and `installer.py` (which manages the packages inside that environment).

### Environment Management (`setup_env.py`)
This script automates the creation of a Python 3.10 environment. It prefers the `uv` package manager for its speed and reliability [setup_env.py:19-31]().
*   **Venv Strategy**: Supports project-local `.venv` or a `--shared` venv located at `~/.venvs/videolingo` to save disk space across multiple checkouts [setup_env.py:21-22]().
*   **uv Integration**: If `uv` is missing, it attempts to install it via `winget`, `powershell`, or `pip` [setup_env.py:34-63]().

### Stage-Based Package Installation (`installer.py`)
`installer.py` implements a resumable, stage-based installer that tracks progress via a state file [installer.py:1-11]().
*   **GPU Detection**: Uses `nvidia-smi` to detect CUDA compatibility and selects the appropriate PyTorch index (e.g., `cu126`, `cu128`) [installer.py:168-192]().
*   **Dependency Filtering**: Packages like `whisperx` and `spacy` are handled in specific stages to manage complex binary dependencies [installer.py:37]().
*   **Idempotency**: It calculates a `requirements_hash()` and stores it in `.videolingo-install.json`. If the hash matches on subsequent runs, it skips redundant installations [installer.py:108-136]().

Sources: [setup_env.py](), [installer.py]()

## Google Colab Installation

The Google Colab notebook provides a streamlined experience for users without local high-end GPUs (recommending T4 or better) [VideoLingo_colab.ipynb:11]().

### Colab Workflow
1.  **Repository Cloning**: Clones the VideoLingo repo into the Colab instance [VideoLingo_colab.ipynb:49]().
2.  **Environment Setup**: Uses `pip` to install specific versions of `torch` and `torchaudio` compatible with Colab's CUDA 11.8 environment [VideoLingo_colab.ipynb:107-112]().
3.  **Model Selection**: Provides an interactive selection for WhisperX (local) vs WhisperX API [VideoLingo_colab.ipynb:94-100]().

Sources: [VideoLingo_colab.ipynb]()

## Docker Installation

The `Dockerfile` provides a standardized Ubuntu-based environment with pre-configured CUDA paths.

### Docker Environment Mapping

```mermaid
flowchart TD
    subgraph "Container Environment"
        OS["Ubuntu 20.04"]
        CUDA["CUDA 12.4.1"]
        PY["Python 3.10"]
        
        subgraph "App Layer"
            REQ["requirements.txt"]
            CODE["VideoLingo Source"]
            MOD["_model_cache"]
        end
    end

    OS --> CUDA --> PY
    PY --> REQ
    REQ --> CODE
    CODE --> RUN["streamlit run st.py"]
    
    style MOD stroke-dasharray: 5 5
```

Sources: [Dockerfile:1-56]()

### Implementation Details:
*   **CUDA Setup**: Sets `LD_LIBRARY_PATH` and `CUDA_HOME` to ensure PyTorch can access the GPU [Dockerfile:45-48]().
*   **Arch Support**: Defines `TORCH_CUDA_ARCH_LIST` (7.0, 7.5, 8.0, 8.6+PTX) to ensure the compiled kernels work on a wide range of NVIDIA GPUs [Dockerfile:51-52]().
*   **Networking**: Exposes port `8501` for the Streamlit interface [Dockerfile:54]().

Sources: [Dockerfile]()

## Windows OneKeyStart Batch Files

The `OneKeyStart.bat` file is the primary entry point for Windows users. It automates the detection and repair of the environment before launching the UI.

### Launch and Repair Logic
*   **Environment Detection**: Checks for a shared venv, a local `.venv`, or a Conda environment named `videolingo` [OneKeyStart.bat:25-41]().
*   **Pre-flight Check**: Calls `installer.py --check --quiet`. If the check fails (e.g., missing dependencies), it automatically triggers `installer.py --yes` to repair the environment [OneKeyStart.bat:73-78]().
*   **Logging**: All output is piped through `PowerShell`'s `Tee-Object` to create a timestamped log file in the `logs/` directory [OneKeyStart.bat:13-20, 86]().

Sources: [OneKeyStart.bat](), [install.py:1-19]()

## Core Dependencies Comparison

| Dependency | Version | Source | Role |
| :--- | :--- | :--- | :--- |
| `whisperx` | >=3.8.1 | [requirements.txt:33]() | Local ASR and word-level alignment |
| `torch` | 2.8.0 (Local) | [installer.py:34]() | Base for WhisperX and Demucs |
| `spacy` | 3.8.x | [requirements.txt:18]() | NLP-based sentence segmentation |
| `streamlit` | 1.49.1 | [requirements.txt:19]() | Main Web UI and Task Management |
| `yt-dlp` | Latest | [requirements.txt:21]() | Video downloading from URLs |

Sources: [requirements.txt](), [installer.py]()

## Installation Method Selection Guide

| Method | Best For | Requirement | Persistence |
| :--- | :--- | :--- | :--- |
| **setup_env.py** | Developers / Local Users | Python 3.10 & uv | Full |
| **OneKeyStart.bat** | Windows Users | Conda or UV | Full |
| **Docker** | Servers / NAS | Docker & NVIDIA Container Toolkit | Volume-based |
| **Google Colab** | Quick Testing | Google Account | Session-based |

Sources: [setup_env.py](), [OneKeyStart.bat](), [Dockerfile](), [VideoLingo_colab.ipynb]()

---

# Page: Configuration Setup

# Configuration Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [core/__init__.py](core/__init__.py)
- [core/utils/__init__.py](core/utils/__init__.py)
- [core/utils/config_utils.py](core/utils/config_utils.py)
- [translations/translations.py](translations/translations.py)

</details>



This documentation explains how to set up and manage the configuration for VideoLingo. It covers initial configuration requirements, environment setup, API keys, and customization options through both the UI interface and direct file editing.

## 1. Configuration Overview

VideoLingo's configuration system uses a centralized YAML file (`config.yaml`) alongside a user-friendly Streamlit interface for real-time configuration updates. The system uses the `ruamel.yaml` library to ensure that manual comments and formatting within the configuration file are preserved during programmatic updates [core/utils/config_utils.py:7-8]().

### Data Flow Diagram
The following diagram bridges the Natural Language Space of user interactions to the Code Entity Space of the configuration management system.

```mermaid
flowchart TD
    User["User"] --> UI["st_components/sidebar_setting.py"]
    UI -- "Calls update_key()" --> ConfigUtils["core/utils/config_utils.py"]
    ConfigUtils -- "Writes to" --> ConfigFile["config.yaml"]
    
    subgraph "Code Entities"
        ConfigUtils["core/utils/config_utils.py"]
        ConfigFile["config.yaml"]
    end
    
    ConfigFile -- "Loaded by load_key()" --> LLM["core/utils/ask_gpt.py"]
    ConfigFile -- "Loaded by load_key()" --> TTS["core/_10_gen_audio.py"]
    ConfigFile -- "Loaded by load_key()" --> Whisper["core/_2_asr.py"]
    
    subgraph "Functional Modules"
        LLM
        TTS
        Whisper
    end
```

Sources: [config.yaml:1-181](), [core/utils/config_utils.py:1-57](), [core/utils/__init__.py:3-5]()

## 2. Essential Configuration

Before using VideoLingo, you must configure at least one LLM service API for translation. TTS configuration is only required if you plan to use dubbing features.

### 2.1 Configuration File Location
The main configuration file is located at the root of the project:
- `config.yaml`: Contains all settings for the application including API keys, language preferences, and model parameters [core/utils/config_utils.py:4]().

### 2.2 Required API Keys
VideoLingo requires at least one of the following APIs:

| Service Type | Purpose | Configuration Key | Example Providers |
|--------------|---------|-------------------|-------------------|
| LLM API | Translation | `api.key` | OpenAI, Claude, DeepSeek [config.yaml:13-17]() |
| Whisper API | Transcription | `whisper.whisperX_302_api_key` | 302.ai (if using cloud runtime) [config.yaml:35-36]() |
| TTS API | Dubbing | Various keys (e.g., `sf_fish_tts.api_key`) | Azure, OpenAI, SiliconFlow [config.yaml:73-111]() |

Sources: [config.yaml:13-111]()

## 3. Configuration Module (`config_utils.py`)

The `core/utils/config_utils.py` module provides the foundational logic for reading and writing configuration values. It implements a thread-safe approach using `threading.Lock` to prevent race conditions during concurrent access [core/utils/config_utils.py:5]().

### Key Functions
- `load_key(key)`: Retrieves a value using dot notation (e.g., `api.key`). It traverses the nested dictionary structure of the YAML file [core/utils/config_utils.py:14-26]().
- `update_key(key, new_value)`: Updates a specific key in the YAML file and performs an immediate `yaml.dump()` to persist changes [core/utils/config_utils.py:28-47]().
- `get_joiner(language)`: Determines the string separator (space `" "` or empty `""`) based on the language's classification in the config [core/utils/config_utils.py:50-56]().

Sources: [core/utils/config_utils.py:1-60]()

## 4. Display Language and Internationalization

VideoLingo supports multiple UI languages, managed via the `translations/` directory and the `translations.py` utility.

### Language Selection Logic
The system determines the display language through a priority hierarchy:
1. Streamlit session state (`_display_language`) [translations/translations.py:53-54]().
2. URL query parameters (`?lang=`) [translations/translations.py:56-61]().
3. Browser `accept-language` headers [translations/translations.py:63]().
4. The `display_language` key in `config.yaml` [translations/translations.py:40-46]().

### UI Language Mapping
```mermaid
flowchart LR
    subgraph "translations/translations.py"
        GL["get_current_language()"]
        SL["set_display_language()"]
        LT["load_translations()"]
    end

    subgraph "Storage Entities"
        SS["st.session_state"]
        CY["config.yaml: display_language"]
        JF["translations/[lang].json"]
    end

    GL -- "Reads" --> SS
    GL -- "Reads" --> CY
    SL -- "Updates" --> SS
    SL -- "Updates" --> CY
    LT -- "Loads" --> JF
```

Sources: [translations/translations.py:3-11](), [translations/translations.py:68-98](), [translations/translations.py:101-116]()

## 5. Advanced Settings

Settings marked with `*` in `config.yaml` are advanced and typically modified manually or for specific hardware requirements.

- **GPU Acceleration**: `ffmpeg_gpu: true` enables `h264_nvenc` for faster video processing [config.yaml:44-45]().
- **Subtitle Constraints**: `max_length` (default 75) and `target_multiplier` (default 1.2) control how subtitles are split and sized [config.yaml:54-58]().
- **Processing Logic**: `reflect_translate: true` enables the Translate-Reflect-Adaptation workflow [config.yaml:66-67]().
- **Audio Speed**: `speed_factor` (min 1.0, accept 1.2, max 1.4) defines the limits for audio time-stretching during dubbing [config.yaml:122-126]().

Sources: [config.yaml:44-132]()

## 6. NLP and Language Support

VideoLingo uses `spacy` for NLP-based sentence segmentation. The `spacy_model_map` in `config.yaml` defines which model is loaded for each source language [config.yaml:158-167]().

- **Space-separated languages**: `en`, `es`, `fr`, `de`, `it`, `ru` are handled using space joiners [config.yaml:169-176](), [core/utils/config_utils.py:51-52]().
- **Non-space languages**: `zh`, `ja` are handled with empty string joiners [config.yaml:178-181](), [core/utils/config_utils.py:53-54]().

Sources: [config.yaml:158-181](), [core/utils/config_utils.py:50-56]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/asr_backend/elevenlabs_asr.py](core/asr_backend/elevenlabs_asr.py)
- [core/utils/models.py](core/utils/models.py)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [install.py](install.py)
- [requirements.txt](requirements.txt)
- [st.py](st.py)

</details>



## Purpose and Scope

This document provides a high-level overview of VideoLingo's system architecture, detailing the core components, processing pipelines, and integration points. It explains how different modules interact to transform videos from one language to another with high-quality subtitles and dubbing.

For deep technical details on specific modules, see the child pages:
- [Core Components](#3.1) — Detailed explanation of pipeline modules and idempotency patterns.
- [Data Flow and Processing Pipeline](#3.2) — Explanation of the sequential stages and intermediate file artifacts.

## High-Level Architecture Overview

VideoLingo follows a modular architecture centered around a Streamlit interface (`st.py`) that coordinates multiple processing pipelines using a `TaskRunner` state machine [st.py:15]().

### System Components Diagram

```mermaid
graph TD
    User(("User")) --> |"Interacts with"| UI["Streamlit UI (st.py)"]
    
    subgraph "Core Components"
        UI --> VideoInput["Video Input (_1_ytdlp.py)"]
        UI --> ConfigPanel["Configuration (sidebar_setting.py)"]
        UI --> TextPipeline["Text Pipeline (_2_asr.py to _7_sub_into_vid.py)"]
        UI --> AudioPipeline["Audio Pipeline (_8_1_audio_task.py to _12_dub_to_vid.py)"]
        
        VideoInput --> |"Download"| VideoFiles[("output/ folder")]
        ConfigPanel --> |"Read/Write"| ConfigDB[("config.yaml")]
        TextPipeline --> |"SRT/Logs"| OutputFiles[("output/log/")]
        AudioPipeline --> |"WAV/MP3"| AudioFiles[("output/audio/")]
    end
    
    subgraph "External Services"
        LLM["LLM Services\n(ask_gpt.py)"]
        ASR["Speech Recognition\n(whisperX_local.py / elevenlabs_asr.py)"]
        TTS["TTS Services\n(tts_main.py)"]
    end
    
    TextPipeline <--> LLM
    TextPipeline <--> ASR
    AudioPipeline <--> TTS
    
    ConfigDB -.-> |"Controls"| TextPipeline
    ConfigDB -.-> |"Controls"| AudioPipeline
    ConfigDB -.-> |"API Keys"| LLM
```

Sources: [st.py:1-12](), [README.md:13-42](), [core/utils/models.py:19-26](), [core/asr_backend/elevenlabs_asr.py:67-72]()

## Core Components

VideoLingo is composed of four main subsystems, each responsible for a distinct part of the video localization process:

### 1. Video Input Processing
This component handles video acquisition through `yt-dlp` for YouTube downloads or local file detection. It ensures the workspace is prepared for transcription.
- **Key File**: `core/_1_ytdlp.py`
- **Functions**: `download_video_ytdlp`, `find_video_files` [core/_1_ytdlp.py:26-62]()

### 2. Configuration and State Management
Manages `config.yaml` settings and handles long-running tasks via a state machine. The `TaskRunner` manages states like `idle`, `running`, `paused`, and `error` [st.py:39-99]().
- **Key Files**: `core/utils/config_utils.py`, `core/st_utils/task_runner.py`
- **Constants**: File path constants are centralized in `core/utils/models.py` [core/utils/models.py:5-33]().

### 3. Text Processing Pipeline
The core intelligence of the system, transforming audio into high-quality translated subtitles. It uses a multi-stage NLP approach (spaCy + LLM) to ensure "Netflix-quality" segmentation [README.md:22-28]().
- **Key Stages**: ASR → Segmentation → Summarization → Translation → Alignment.
- **For details, see [Core Components](#3.1)**.

### 4. Audio Processing Pipeline
Handles the synthesis of speech and its temporal alignment with the video. It supports advanced features like voice separation via Demucs and speed adjustment to fit original timing [README.md:173-177]().
- **Key Stages**: Task Generation → TTS Synthesis → Speed Adjustment → Merging.
- **For details, see [Data Flow and Processing Pipeline](#3.2)**.

## Processing Pipeline Flow

The VideoLingo workflow follows a strict sequential process managed by the `TaskRunner` in `st.py`. Completion is tracked via "done markers" like `.subtitle_done` and `.dubbing_done` [core/utils/models.py:32-33]().

```mermaid
flowchart TD
    Input["Input Video"] --> Step1["_1_ytdlp.py\nDownload/Locate"]
    Step1 --> Step2["_2_asr.py\nWhisperX/ElevenLabs ASR"]
    Step2 --> Step3["_3_1_split_nlp.py\nNLP Segmentation"]
    Step3 --> Step4["_3_2_split_meaning.py\nLLM Meaning Split"]
    Step4 --> Step5["_4_2_translate.py\n3-Step Translation"]
    Step5 --> Step6["_6_gen_sub.py\nTimeline Alignment"]
    Step6 --> Step7["_7_sub_into_vid.py\nSubtitle Merge"]
    Step7 --> Step8["_8_1_audio_task.py\nTTS Task Prep"]
    Step8 --> Step9["_11_merge_audio.py\nAudio Assembly"]
    Step9 --> Step10["_12_dub_to_vid.py\nFinal Dubbing"]

    subgraph "Sub-modules"
        Step2 -.-> Demucs["demucs_vl.py\nVoice Separation"]
        Step5 -.-> Summary["_4_1_summarize.py\nTerminology Extraction"]
    end
```

Sources: [st.py:122-153](), [core/utils/models.py:5-13](), [core/asr_backend/elevenlabs_asr.py:33-65]()

## Service Integration

VideoLingo integrates with a variety of AI backends to provide flexibility between local performance and cloud quality [docs/pages/docs/start.en-US.md:4-36]().

### LLM and ASR Integration
The system uses `ask_gpt.py` as a unified interface for LLM calls, supporting OpenAI-compatible APIs. For transcription, it supports local `whisperx` execution or cloud APIs like ElevenLabs [core/asr_backend/elevenlabs_asr.py:93-109]().
- **Local ASR**: `core/asr_backend/whisperX_local.py`
- **Cloud ASR**: `core/asr_backend/elevenlabs_asr.py`, `core/asr_backend/whisperX_302.py`

### Text-to-Speech (TTS) Systems
The `tts_main.py` script acts as a dispatcher for various backends [docs/pages/docs/start.en-US.md:27-40]().

| TTS Method | Implementation File | Key Features |
| :--- | :--- | :--- |
| **Azure** | `core/all_tts_functions/azure_tts.py` | Natural effect, 302AI support |
| **OpenAI** | `core/all_tts_functions/openai_tts.py` | Realistic emotions |
| **GPT-SoVITS** | `core/all_tts_functions/gpt_sovits_tts.py` | Local voice cloning |
| **Fish TTS** | `core/all_tts_functions/fish_tts.py` | Authentic native voices |
| **Edge-TTS** | `core/all_tts_functions/edge_tts.py` | Completely free, local |

Sources: [docs/pages/docs/start.en-US.md:29-36](), [README.md:162-167]()

## Data Flow and Code Structure

VideoLingo's codebase is organized to reflect the sequential nature of video processing, with intermediate results stored in specific directories defined in `models.py`.

| Directory | Purpose |
| :--- | :--- |
| `core/` | Contains the numbered pipeline steps (`_1_` to `_12_`). |
| `core/asr_backend/` | Logic for transcription (WhisperX, ElevenLabs). |
| `core/all_tts_functions/`| Adapters for various TTS providers. |
| `core/utils/` | Shared utilities, including `models.py` (file paths) and `ask_gpt.py`. |
| `output/log/` | Storage for intermediate text/JSON artifacts [core/utils/models.py:5-11](). |
| `output/audio/` | Storage for generated audio segments and tasks [core/utils/models.py:13-26](). |

Sources: [core/utils/models.py:1-58](), [st.py:14-18]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_1_ytdlp.py](core/_1_ytdlp.py)
- [core/_2_asr.py](core/_2_asr.py)
- [core/asr_backend/elevenlabs_asr.py](core/asr_backend/elevenlabs_asr.py)
- [core/utils/decorator.py](core/utils/decorator.py)
- [core/utils/models.py](core/utils/models.py)

</details>



This page documents the core components of VideoLingo's system architecture, explaining how they interact to enable video translation and dubbing. The system follows a modular, stage-based pipeline where each numbered module (e.g., `_1_ytdlp`, `_2_asr`) performs a specific transformation on the data.

## 1. System Overview

VideoLingo's architecture is organized into sequential pipeline modules that interact through the file system using standardized path constants.

```mermaid
graph TD
    subgraph "Input & Transcription"
        M1["_1_ytdlp.py<br>(Download)"] --> M2["_2_asr.py<br>(ASR Orchestrator)"]
        M2 --> E1["elevenlabs_asr.py<br>(Cloud ASR)"]
    end

    subgraph "NLP & Translation"
        M2 --> M3["_3_1_split_nlp.py<br>(Segmentation)"]
        M3 --> M4["_4_1_summarize.py<br>(Terminology)"]
        M4 --> M4_2["_4_2_translate.py<br>(LLM Translation)"]
    end

    subgraph "Subtitle & Audio"
        M4_2 --> M5["_5_split_sub.py<br>(Formatting)"]
        M5 --> M8["_8_1_audio_task.py<br>(TTS Prep)"]
        M8 --> M11["_11_merge_audio.py<br>(Dubbing)"]
        M11 --> M12["_12_dub_to_vid.py<br>(Final Mux)"]
    end

    Config[("config.yaml")] -.->|"load_key()"| M1
    Config -.->|"load_key()"| M2
    Config -.->|"load_key()"| E1
```

Sources: [core/_1_ytdlp.py:6-9](), [core/_2_asr.py:1-6](), [core/asr_backend/elevenlabs_asr.py:93-100]()

## 2. Idempotency and Decorators

VideoLingo utilizes a specific pattern to ensure that the pipeline can be resumed from any step without re-processing completed work.

### The `check_file_exists` Pattern
The `check_file_exists` decorator is applied to the main entry point of each pipeline module. It checks for the existence of a specific output file defined in `models.py`. If the file exists, the step is skipped to maintain idempotency [core/utils/decorator.py:34-43]().

```python
@check_file_exists(_2_CLEANED_CHUNKS)
def transcribe():
    # Implementation...
```

### Error Handling
The `except_handler` decorator provides a robust retry mechanism for fragile operations like API calls, implementing exponential backoff [core/utils/decorator.py:10-27]().

| Decorator | Purpose | Source |
| :--- | :--- | :--- |
| `@check_file_exists(path)` | Skips function execution if `path` exists. | [core/utils/decorator.py:34-43]() |
| `@except_handler(msg, retry, delay)` | Retries function on failure with exponential backoff. | [core/utils/decorator.py:10-27]() |

Sources: [core/utils/decorator.py:10-43](), [core/_2_asr.py:7-8]()

## 3. Data Path Constants (`models.py`)

All intermediate artifacts and final outputs are managed through centralized constants in `core/utils/models.py`. This ensures consistency across the pipeline modules.

| Constant | Path | Description |
| :--- | :--- | :--- |
| `_2_CLEANED_CHUNKS` | `output/log/cleaned_chunks.xlsx` | Output of the ASR transcription step. |
| `_3_1_SPLIT_BY_NLP` | `output/log/split_by_nlp.txt` | Output of the spaCy sentence segmentation. |
| `_4_2_TRANSLATION` | `output/log/translation_results.xlsx` | Final translated text from LLM. |
| `_8_1_AUDIO_TASK` | `output/audio/tts_tasks.xlsx` | The schedule for TTS generation. |
| `_RAW_AUDIO_FILE` | `output/audio/raw.mp3` | Original audio extracted from video. |
| `_VOCAL_AUDIO_FILE` | `output/audio/vocal.mp3` | Isolated vocals after Demucs processing. |
| `_TEXT_DONE_MARKER` | `output/.subtitle_done` | Marker indicating subtitle completion. |

Sources: [core/utils/models.py:5-33]()

## 4. Core Pipeline Modules

### 4.1 Video Acquisition (`_1_ytdlp.py`)
Responsible for downloading videos and sanitizing filenames. It uses `yt-dlp` and checks for existing files in the `output/` directory.
- **Key Function**: `download_video_ytdlp(url, save_path, resolution)` [core/_1_ytdlp.py:31-50]().
- **Filename Sanitization**: Removes illegal characters and ensures clean filenames for cross-platform compatibility [core/_1_ytdlp.py:12-18]().
- **Input Manifest**: Writes an `input_manifest.json` to track the source media type (video/audio) [core/_1_ytdlp.py:62-67]().

### 4.2 Speech Recognition (`_2_asr.py`)
Orchestrates the conversion of video to audio, optional vocal separation via Demucs, and transcription using various backends.
- **Vocal Separation**: If `demucs` is enabled in config, it isolates speech to `_VOCAL_AUDIO_FILE` to improve ASR accuracy [core/_2_asr.py:17-19]().
- **Transcription Backends**: Supports local WhisperX, 302 API, and ElevenLabs [core/_2_asr.py:28-37]().
- **ElevenLabs Integration**: `transcribe_audio_elevenlabs` handles audio slicing, API requests to `scribe_v1`, and timestamp adjustment [core/asr_backend/elevenlabs_asr.py:67-132]().

### 4.3 Transcription Data Flow
The ASR process converts raw audio into structured data.

```mermaid
graph LR
    A["_RAW_AUDIO_FILE"] --> B["split_audio()"]
    B --> C["transcribe_audio()"]
    C --> D["elev2whisper()"]
    D --> E["process_transcription()"]
    E --> F["_2_CLEANED_CHUNKS"]
```

Sources: [core/_2_asr.py:24-51](), [core/asr_backend/elevenlabs_asr.py:33-65]()

### 4.4 Subtitle and Audio Tasks
- **NLP Segmentation**: Uses spaCy for multi-stage sentence splitting [core/utils/models.py:6]().
- **Audio Task Generation**: `_8_1_audio_task.py` prepares the TTS schedule [core/utils/models.py:13]().
- **Merging**: `_11_merge_audio.py` combines segments into the final dubbing track [core/utils/models.py:25]().

## 5. Configuration and External Tools

VideoLingo acts as an orchestrator for several heavy-duty dependencies:

| Tool | Usage Site | Purpose |
| :--- | :--- | :--- |
| **yt-dlp** | `_1_ytdlp.py` | Video downloading and metadata retrieval [core/_1_ytdlp.py:28](). |
| **Demucs** | `demucs_vl.py` | Vocal/Background separation [core/_2_asr.py:2](). |
| **librosa/sf** | `elevenlabs_asr.py` | Audio processing and MP3 encoding for API submission [core/asr_backend/elevenlabs_asr.py:6-7](). |
| **spaCy** | `_3_1_split_nlp.py` | Natural Language Processing for sentence segmentation. |

Sources: [core/_1_ytdlp.py:22-28](), [core/_2_asr.py:17-19](), [core/asr_backend/elevenlabs_asr.py:75-90]()

---

# Page: Data Flow and Processing Pipeline

# Data Flow and Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_4_2_translate.py](core/_4_2_translate.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/prompts.py](core/prompts.py)
- [core/spacy_utils/load_nlp_model.py](core/spacy_utils/load_nlp_model.py)
- [core/spacy_utils/split_by_comma.py](core/spacy_utils/split_by_comma.py)
- [core/spacy_utils/split_by_connector.py](core/spacy_utils/split_by_connector.py)
- [core/spacy_utils/split_by_mark.py](core/spacy_utils/split_by_mark.py)
- [core/spacy_utils/split_long_by_root.py](core/spacy_utils/split_long_by_root.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)
- [install.py](install.py)
- [requirements.txt](requirements.txt)
- [st.py](st.py)

</details>



## Purpose and Scope

This document details the comprehensive data flow and processing pipeline in VideoLingo, explaining how information moves from input video to final subtitled and dubbed output. It covers the sequential processing stages, data transformations, and relationships between components. The pipeline is managed by a state machine in `TaskRunner` [core/st_utils/task_runner.py:16-34]() and executed through sequential calls in `st.py`.

## Pipeline Overview

VideoLingo processes videos through two primary pipelines: a text processing pipeline for subtitle generation and an audio processing pipeline for dubbing. Each pipeline consists of several sequential stages that transform the input data incrementally.

```mermaid
flowchart TD
    InputVideo["Input Video"]
    
    subgraph TextProcessing["Text Processing Pipeline (st.py: _get_text_steps)"]
        WhisperX["_2_asr.transcribe"]
        SentenceSplit["_3_1_split_nlp & _3_2_split_meaning"]
        Translation["_4_1_summarize & _4_2_translate"]
        SubtitleProcess["_5_split_sub & _6_gen_sub"]
    end
    
    subgraph AudioProcessing["Audio Processing Pipeline (st.py: _get_audio_steps)"]
        AudioTask["_8_1_audio_task & _8_2_dub_chunks"]
        RefAudio["_9_refer_audio"]
        TTSGen["_10_gen_audio"]
        AudioMerge["_11_merge_audio & _12_dub_to_vid"]
    end
    
    InputVideo --> WhisperX
    WhisperX --> SentenceSplit
    SentenceSplit --> Translation
    Translation --> SubtitleProcess
    SubtitleProcess --> SubVid["output/output_sub.mp4"]
    
    SubtitleProcess --> AudioTask
    AudioTask --> RefAudio
    RefAudio --> TTSGen
    TTSGen --> AudioMerge
    AudioMerge --> DubVid["output/output_dub.mp4"]
```

Sources: [st.py:122-152](), [st.py:27-28]()

## Detailed Processing Stages

### Text Processing Pipeline

The text processing pipeline transforms the input video into a subtitled video through major stages defined in `_get_text_steps()` [st.py:122-152]().

```mermaid
flowchart TD
    Input["Input Video"]
    
    subgraph Transcription["1. WhisperX Transcription (_2_asr)"]
        Transcribe["_2_asr.transcribe"]
        Timestamps["Word-Level Align"]
        OutputChunks["_2_CLEANED_CHUNKS"]
    end
    
    subgraph Segmentation["2. Sentence Segmentation (_3_1 & _3_2)"]
        NLP_Mark["split_by_mark"]
        NLP_Comma["split_by_comma"]
        NLP_Conn["split_by_connectors"]
        NLP_Root["split_long_by_root"]
        LLM_Meaning["split_sentences_by_meaning"]
    end
    
    subgraph TranslationProcess["3. Translation Process (_4_1 & _4_2)"]
        Summarize["get_summary"]
        TermExtract["_4_1_TERMINOLOGY"]
        TranslateAll["translate_all (concurrent)"]
    end
    
    subgraph SubtitleProc["4. Subtitle Processing (_5, _6 & _7)"]
        SplitSub["split_for_sub_main"]
        AlignTime["align_timestamp_main"]
        MergeSub["merge_subtitles_to_video"]
    end
    
    Input --> Transcribe
    Transcribe --> Timestamps
    Timestamps --> OutputChunks
    
    OutputChunks --> NLP_Mark
    NLP_Mark --> NLP_Comma
    NLP_Comma --> NLP_Conn
    NLP_Conn --> NLP_Root
    NLP_Root --> LLM_Meaning
    
    LLM_Meaning --> Summarize
    Summarize --> TermExtract
    TermExtract --> TranslateAll
    
    TranslateAll --> SplitSub
    SplitSub --> AlignTime
    AlignTime --> MergeSub
    
    MergeSub --> Output["output_sub.mp4"]
```

Sources: [st.py:122-152](), [core/spacy_utils/split_by_mark.py:10-59](), [core/spacy_utils/split_by_comma.py:30-45](), [core/spacy_utils/split_by_connector.py:84-125](), [core/spacy_utils/split_long_by_root.py:10-41]()

#### 1. WhisperX Transcription
This stage utilizes WhisperX to convert speech to text with precise word-level timestamps. Transcribed text chunks are saved to `_2_CLEANED_CHUNKS` ("output/log/cleaned_chunks.xlsx") [core/spacy_utils/split_by_mark.py:15]().

#### 2. Sentence Segmentation
The transcription is divided into coherent sentences using a multi-stage NLP and LLM pipeline:
1.  **Punctuation Split**: `split_by_mark` joins chunks and splits by sentence-ending marks [core/spacy_utils/split_by_mark.py:10-59]().
2.  **Comma Split**: `split_by_comma` further breaks segments at commas if they contain valid subject-verb phrases [core/spacy_utils/split_by_comma.py:9-28]().
3.  **Connector Split**: `split_by_connectors` uses spaCy dependency parsing to split at conjunctions (e.g., "because", "but", "and") [core/spacy_utils/split_by_connector.py:8-82]().
4.  **Root/Length Split**: `split_long_by_root` uses dynamic programming to split remaining long sentences at the root verb [core/spacy_utils/split_long_by_root.py:10-41]().
5.  **Semantic Split**: `split_sentences_by_meaning` uses LLM prompts (e.g., `get_split_prompt`) to refine segments for Netflix-style subtitle standards [core/prompts.py:6-44]().

#### 3. Summarization and Translation
1.  **Terminology Extraction**: `get_summary()` uses `get_summary_prompt` to extract professional terms and a theme summary [core/prompts.py:53-124](). It incorporates `custom_terms.xlsx` if present [core/_4_1_summarize.py:33-51]().
2.  **Parallel Translation**: `translate_all()` splits text into 600-character chunks [core/_4_2_translate.py:57]() and processes them concurrently using `ThreadPoolExecutor` [core/_4_2_translate.py:64]().
3.  **Three-Step Prompting**: Each chunk undergoes translation using `get_prompt_faithfulness` and `get_prompt_expressiveness` (Translate-Reflect-Adapt) [core/prompts.py:144-203]().

#### 4. Subtitle Processing and Alignment
1.  **Final Split**: `split_for_sub_main()` ensures subtitle lines do not exceed `subtitle.max_length` [st.py:165]().
2.  **Alignment**: `align_timestamp_main()` matches translated sentences back to original timestamps [core/_4_2_translate.py:108]().
3.  **Burn-in**: `merge_subtitles_to_video` uses FFmpeg to produce the final `output_sub.mp4` [st.py:146]().

### Audio Processing Pipeline

The audio processing pipeline creates a dubbed version of the video using the translated text.

#### 1. Audio Task Generation
`gen_audio_task_main()` and `gen_dub_chunks()` map translated text segments to specific audio generation tasks stored in `_8_1_AUDIO_TASK` ("output/audio/tts_tasks.xlsx").

#### 2. Reference Audio Extraction
`extract_refer_audio_main()` extracts original vocal segments to serve as voice cloning references for TTS engines.

#### 3. TTS Audio Generation
`gen_audio()` synthesizes speech. It includes a `check_len_then_trim` step to ensure the translated text can be reasonably spoken within the available duration [core/_4_2_translate.py:111]().

#### 4. Audio Merging and Video Generation
`merge_full_audio()` and `merge_video_audio()` combine individual TTS segments and mux them with the original video.

## Intermediate Data and File Structure

Key intermediate artifacts are stored in `output/log/` as defined in `core/spacy_utils/load_nlp_model.py` and `core/utils/models.py`.

| File Constant | Path | Description |
|-----------|-------------|------------|
| `_2_CLEANED_CHUNKS` | `output/log/cleaned_chunks.xlsx` | Raw WhisperX word-level transcription [core/spacy_utils/split_by_mark.py:15]() |
| `SPLIT_BY_MARK_FILE` | `output/log/split_by_mark.txt` | Text split by basic punctuation [core/spacy_utils/load_nlp_model.py:33]() |
| `SPLIT_BY_COMMA_FILE` | `output/log/split_by_comma.txt` | Text split by comma analysis [core/spacy_utils/load_nlp_model.py:31]() |
| `SPLIT_BY_CONNECTOR_FILE` | `output/log/split_by_connector.txt` | Text split by conjunctions/connectors [core/spacy_utils/load_nlp_model.py:32]() |
| `_3_1_SPLIT_BY_NLP` | `output/log/split_by_nlp.txt` | Result after root-based splitting [core/spacy_utils/split_long_by_root.py:82]() |
| `_4_1_TERMINOLOGY` | `output/log/terminology.json` | Extracted terms and theme summary [core/_4_1_summarize.py:65]() |
| `_4_2_TRANSLATION` | `output/log/translation_results.xlsx` | Final multi-step translation results [core/_4_2_translate.py:114]() |

Sources: [core/spacy_utils/load_nlp_model.py:31-33](), [core/utils/models.py:5-12]()

## Idempotency and Progress Management

The pipeline uses a `check_file_exists` decorator pattern to support progress resumption [core/_4_2_translate.py:54](). If a task is interrupted, rerunning it will skip already completed steps by checking for the existence of intermediate files. LLM responses are cached in `output/gpt_log/` to prevent redundant API costs [core/utils/ask_gpt.py:15-37]().

Sources: [core/utils/ask_gpt.py:15-37](), [core/_4_2_translate.py:54-55]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.streamlit/config.toml](.streamlit/config.toml)
- [install.py](install.py)
- [requirements.txt](requirements.txt)
- [st.py](st.py)

</details>



This document provides a high-level overview of VideoLingo's Streamlit-based user interface, explaining its structure and interactive workflow. The interface is designed to guide users through a sequential pipeline of video acquisition, transcription, translation, and dubbing.

## UI Overview

VideoLingo's interface is built using Streamlit [requirements.txt:19](). It organizes the complex video processing pipeline into three distinct stages, supported by a comprehensive configuration sidebar. The main entry point is `st.py`, which initializes the page configuration and sets up the environment [st.py:21-25]().

```mermaid
flowchart TB
    subgraph "VideoLingo UI Structure (st.py)"
        Main["Main Application Loop"]
        Main --> Sidebar["Configuration Sidebar (sidebar_setting.py)"]
        Main --> VideoSection["a. Download/Upload Video"]
        Main --> TextSection["b. Translate & Generate Subtitles"] 
        Main --> AudioSection["c. Dubbing Section"]
        
        subgraph "State Management"
            Sidebar --> Config["config.yaml via config_utils.py"]
            TextSection --> TextRunner["TaskRunner (_text_runner)"]
            AudioSection --> AudioRunner["TaskRunner (_audio_runner)"]
        end

        subgraph "Key UI Components"
            VideoSection --> YT["yt-dlp Integration"]
            TextSection --> Progress["@st.fragment Progress Loop"]
            AudioSection --> Player["st.video Player"]
        end
    end
```

Sources: [st.py:13-18](), [st.py:122-152](), [st.py:156-218]()

## Core Sections

### 1. Video Input Section
The entry point of the application allows for video acquisition. It supports downloading from YouTube via `yt-dlp` or local file uploads.
*   **YouTube Download**: Includes URL input and resolution selection (360p to Best).
*   **File Upload**: Supports direct video/audio uploads, converting audio to video artifacts for processing.

### 2. Text Processing Section
This section manages the core linguistic pipeline. It uses a `TaskRunner` to execute a series of steps defined in `_get_text_steps()` [st.py:122-153]().
*   **Steps**: Transcription (WhisperX), Segmentation (NLP/LLM), Translation (Summarization + multi-step), and Subtitle Alignment [st.py:124-152]().
*   **Interaction**: Users trigger the process via the "Start Processing Subtitles" button. Once complete, it marks the task as finished via `_TEXT_DONE_MARKER` [st.py:150]().
*   **Tuning**: Includes inline controls for `max_split_length` and `subtitle.max_length` to adjust subtitle density [st.py:156-200]().

### 3. Audio Processing Section
The final stage handles the synthesis of new audio tracks. It executes steps defined in `_get_audio_steps()`.
*   **Steps**: Audio task generation, reference audio extraction, TTS synthesis, and final muxing via FFmpeg.
*   **Interaction**: Users trigger the dubbing via "Start Audio Processing". The final output is defined by `DUB_VIDEO` path [st.py:28]().

Sources: [st.py:122-153](), [st.py:156-200](), [st.py:27-28]()

## Navigation and State

The UI bridges user intent to backend code entities through a robust state machine and configuration manager.

```mermaid
flowchart LR
    UI_Action["UI Button Click"] -- "runner.start(steps)" --> TaskRunner["core.st_utils.task_runner.TaskRunner"]
    TaskRunner -- "executes" --> Pipeline["Numbered Modules (_1_... to _12_...)"]
    
    subgraph "Natural Language to Code Mapping"
        S1["'WhisperX transcription'"] <--> C1["_2_asr.transcribe"]
        S2["'Sentence segmentation'"] <--> C2["_3_1_split_nlp.split_by_spacy"]
        S3["'Summarization'"] <--> C3["_4_1_summarize.get_summary"]
        S4["'Finalize outputs'"] <--> C4["_touch(_TEXT_DONE_MARKER)"]
    end
    
    TaskRunner -- "updates" --> SessionState["st.session_state"]
    SessionState -- "renders" --> Fragment["@st.fragment _task_control_panel"]
```

Sources: [st.py:34-37](), [st.py:124-152](), [st.py:15-18]()

## Child Pages

For detailed technical documentation on specific UI components, please refer to the following sub-pages:

*   **[Configuration Panel](#4.1)**: Details the `sidebar_setting.py` implementation, LLM provider setup, WhisperX runtime selection (Local/Cloud/ElevenLabs), and TTS backend configurations.
*   **[Task Runner and Progress Management](#4.2)**: Documents the `TaskRunner` state machine, the `@st.fragment` auto-refresh loop for progress bars [st.py:34-103](), and the handling of long-running background processes.

## Internationalization
The UI supports multiple languages (English, Chinese, Japanese, etc.) through a translation utility `t()` that loads strings from `translations/` JSON files [st.py:17](). Users can toggle the display language in the sidebar, which updates the `DISPLAY_LANGUAGES` configuration.

Sources: [st.py:17](), [st.py:51-53]()

---

# Page: Configuration Panel

# Configuration Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [core/st_utils/sidebar_setting.py](core/st_utils/sidebar_setting.py)
- [translations/en.json](translations/en.json)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



The Configuration Panel is VideoLingo's central control hub for customizing all aspects of the video processing, translation, and dubbing system. It is implemented as a Streamlit sidebar that allows real-time modification of the `config.yaml` file.

## Overview of the Configuration Panel

The panel is defined in `core/st_utils/sidebar_setting.py` and organizes settings into logical, expandable sections. All user preferences are managed via utility functions that synchronize the UI state with the persistent configuration file.

### Natural Language to Code Entity Mapping

The following diagram bridges user-facing UI concepts to their corresponding implementation entities within the codebase.

**UI to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        UI_Lang["Display Language"]
        UI_LLM["LLM Configuration"]
        UI_Model["Model Searchbox"]
        UI_Sub["Subtitles Settings"]
        UI_Dub["Dubbing Settings"]
    end
    
    subgraph "Code Entity Space"
        func_ps["page_setting()"]
        func_ci["config_input()"]
        func_fm["_fetch_model_list()"]
        func_sm["_search_models()"]
        util_lk["load_key()"]
        util_uk["update_key()"]
        file_cfg["config.yaml"]
    end
    
    UI_Lang --> func_ps
    UI_LLM --> func_ci
    UI_Model --> func_fm
    UI_Model --> func_sm
    UI_Sub --> func_ps
    UI_Dub --> func_ps
    
    func_ci --> util_uk
    func_ps --> util_lk
    util_uk --> file_cfg
    util_lk --> file_cfg
```
Sources: [core/st_utils/sidebar_setting.py:47-300](), [config.yaml:1-183]()

## Configuration Implementation

The panel relies on a few core functions to handle data flow between the Streamlit UI and the backend configuration.

### Core Functions

- **`config_input(label, key, ...)`**: A generic wrapper around `st.text_input`. It calls `load_key(key)` to populate the initial value and `update_key(key, val)` whenever the user modifies the input [core/st_utils/sidebar_setting.py:7-12]().
- **`page_setting()`**: The main entry point that renders the sidebar. It uses `st.expander` to group settings and `st.selectbox`/`st.toggle` for various configuration types [core/st_utils/sidebar_setting.py:47-300]().
- **`_fetch_model_list(base_url, api_key)`**: Communicates with the OpenAI-compatible `/v1/models` endpoint to retrieve available models for the user's API key [core/st_utils/sidebar_setting.py:15-31]().
- **`_search_models(search_term, ...)`**: A search function for the `st_searchbox` component that filters the fetched model list based on user input and always includes the raw input as a custom option [core/st_utils/sidebar_setting.py:34-44]().

### LLM Configuration and Model Fetching

The LLM section allows users to configure their API key and base URL. A notable feature is the dynamic model selection:

1. Users can click "Fetch Model List" to trigger `_fetch_model_list` [core/st_utils/sidebar_setting.py:70-76]().
2. The results are stored in `st.session_state["_model_list"]` [core/st_utils/sidebar_setting.py:77]().
3. The `st_searchbox` uses `_search_models` to provide a searchable dropdown of available models [core/st_utils/sidebar_setting.py:104-113]().
4. A "Check API" button calls `check_api()` to verify the credentials [core/st_utils/sidebar_setting.py:117-119]().
5. **JSON Support**: Users can toggle `LLM JSON Format Support` which updates `api.llm_support_json` in the config [core/st_utils/sidebar_setting.py:140-147]().

Sources: [core/st_utils/sidebar_setting.py:57-147](), [config.yaml:13-19]()

## Configuration Sections

### 1. Display Language Selection
Controls the UI language using the `DISPLAY_LANGUAGES` dictionary from the translation module. Selecting a new language updates `display_language` and triggers `st.rerun()` to refresh the UI immediately [core/st_utils/sidebar_setting.py:304-311]().

### 2. Subtitles Settings
Configures the transcription and translation pipeline.

| Setting | Code Key | Description |
| :--- | :--- | :--- |
| Recog Lang | `whisper.language` | Source language for WhisperX [core/st_utils/sidebar_setting.py:161-168]() |
| WhisperX Runtime | `whisper.runtime` | Selection between `local`, `cloud` (302.ai), or `elevenlabs` [core/st_utils/sidebar_setting.py:170-178]() |
| Target Lang | `target_language` | The language LLM translates into [core/st_utils/sidebar_setting.py:202-206]() |
| Vocal Separation | `demucs` | Toggle for Demucs-based background noise removal [core/st_utils/sidebar_setting.py:208-212]() |
| Burn-in Subtitles | `burn_subtitles` | Toggle for hardcoding subtitles into the video [core/st_utils/sidebar_setting.py:214-218]() |

Sources: [core/st_utils/sidebar_setting.py:148-223](), [config.yaml:22-41]()

### 3. Dubbing Settings
Configures the Text-to-Speech (TTS) engine. The panel dynamically displays options based on the selected `tts_method` [core/st_utils/sidebar_setting.py:224-300]().

**TTS Data Flow**
```mermaid
graph LR
    subgraph "UI Selection"
        Method["TTS Method Selectbox"]
    end
    
    subgraph "Logic (tts_main.py)"
        Dispatch{"tts_main.py Dispatcher"}
        Azure["azure_tts"]
        OpenAI["openai_tts"]
        Fish["fish_tts"]
        SF_Fish["sf_fish_tts"]
        Edge["edge_tts"]
        SoVITS["gpt_sovits"]
    end
    
    Method -->|update_key| Dispatch
    Dispatch --> Azure
    Dispatch --> OpenAI
    Dispatch --> Fish
    Dispatch --> SF_Fish
    Dispatch --> Edge
    Dispatch --> SoVITS
```

| Method | Implementation Context | Configuration Requirements |
| :--- | :--- | :--- |
| `azure_tts` | `azure_tts` | 302.ai API Key, Voice ID [config.yaml:94-96]() |
| `openai_tts` | `openai_tts` | 302.ai API Key, Voice selection [config.yaml:89-91]() |
| `sf_fish_tts` | `sf_fish_tts` | SiliconFlow API Key, Mode (preset/custom/dynamic) [config.yaml:77-86]() |
| `edge_tts` | `edge_tts` | Local engine, Voice selection [config.yaml:111-112]() |
| `gpt_sovits` | `gpt_sovits` | Local SoVITS character name, Refer Mode [config.yaml:115-117]() |

Sources: [core/st_utils/sidebar_setting.py:224-300](), [config.yaml:73-121]()

## Advanced Settings (config.yaml only)

Settings marked with `*` in `config.yaml` are considered advanced and do not appear in the Streamlit UI to prevent accidental misconfiguration. These must be modified manually:

- **`max_workers`**: Number of LLM multi-threaded accesses (default: 4) [config.yaml:19]().
- **`ffmpeg_gpu`**: Enables `h264_nvenc` acceleration if the GPU supports it [config.yaml:45]().
- **`subtitle.max_length`**: Maximum character length per subtitle line [config.yaml:56]().
- **`speed_factor`**: Defines the `min`, `accept`, and `max` speed multipliers for audio alignment [config.yaml:123-126]().
- **`min_subtitle_duration`**: Minimum duration for a subtitle segment, will be forcibly extended [config.yaml:129]().
- **`pause_before_translate`**: Whether to pause for manual terminology adjustment in `output/log/terminology.json` [config.yaml:70]().

Sources: [config.yaml:1-132]()

---

# Page: Task Runner and Progress Management

# Task Runner and Progress Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/st_utils/__init__.py](core/st_utils/__init__.py)
- [core/st_utils/download_video_section.py](core/st_utils/download_video_section.py)
- [core/st_utils/imports_and_utils.py](core/st_utils/imports_and_utils.py)
- [core/st_utils/task_runner.py](core/st_utils/task_runner.py)
- [install.py](install.py)
- [requirements.txt](requirements.txt)
- [st.py](st.py)

</details>



The VideoLingo system utilizes a state-machine-based background task runner to manage long-running video processing pipelines within the Streamlit web interface. This architecture ensures that intensive operations—such as transcription, translation, and dubbing—do not block the UI thread, while providing users with real-time feedback and control (pause, resume, stop).

### TaskRunner State Machine

The core logic for background execution resides in the `TaskRunner` class. It manages a sequence of discrete steps, each consisting of a display label and a callable function.

#### Execution States
The `TaskRunner` operates through six distinct states defined in [core/st_utils/task_runner.py:31-31]():
- `idle`: The initial state; no task is currently queued or running.
- `running`: A background thread is actively executing the current step.
- `paused`: The background thread is blocked by a `threading.Event`, waiting for user resumption.
- `stopped`: The task was manually terminated by the user.
- `completed`: All steps in the pipeline finished successfully.
- `error`: An exception occurred during execution, captured in `error_msg`.

#### Threading and Control Flow
When `start()` is called, the runner initializes a new `threading.Thread` [core/st_utils/task_runner.py:98-99](). The execution loop iterates through the provided steps, checking the status of internal events before and after every step:
- **Pause Logic**: Uses `self._pause_event.wait()` to block the thread without consuming CPU cycles [core/st_utils/task_runner.py:156-156]().
- **Stop Logic**: Checks `self._stop_event.is_set()` to break the loop and exit the thread [core/st_utils/task_runner.py:151-153]().
- **Cancellation**: Core functions can call the class method `TaskRunner.check_cancel()` [core/st_utils/task_runner.py:55-68]() to safely exit deep processing loops if the user stops the task.

**Task Runner State Transitions**
```mermaid
graph TD
    IDLE["idle"] -- "runner.start(steps)" --> RUNNING["running"]
    RUNNING -- "runner.pause()" --> PAUSED["paused"]
    PAUSED -- "runner.resume()" --> RUNNING["running"]
    RUNNING -- "runner.stop()" --> STOPPED["stopped"]
    PAUSED -- "runner.stop()" --> STOPPED["stopped"]
    RUNNING -- "All steps done" --> COMPLETED["completed"]
    RUNNING -- "Exception" --> ERROR["error"]
    COMPLETED -- "runner.reset()" --> IDLE
    STOPPED -- "runner.reset()" --> IDLE
    ERROR -- "runner.reset()" --> IDLE
```
Sources: [core/st_utils/task_runner.py:27-177]()

---

### Progress Management and UI Integration

VideoLingo integrates the `TaskRunner` into the Streamlit UI using the `@st.fragment` decorator. This allows the progress bar and control buttons to refresh independently of the rest of the page.

#### The Update Loop
The `_task_control_panel` function is decorated with `@st.fragment(run_every=1)` [st.py:34-35](). This creates a 1-second polling loop that:
1. Retrieves the runner instance from `st.session_state` via `TaskRunner.get()` [st.py:37-37]().
2. Calculates progress percentage via the `progress` property [core/st_utils/task_runner.py:137-141]().
3. Updates the `st.progress` bar and status text [st.py:53-54]().
4. Renders conditional buttons (Resume/Pause/Stop) based on the current state [st.py:57-83]().

#### Task Definitions
Tasks are defined as lists of `(label, callable)` tuples. The primary pipelines are:
1.  **Text Processing**: Defined in `_get_text_steps()`, covering transcription, segmentation, and translation [st.py:122-153]().
2.  **Audio Processing**: Defined in `_get_audio_steps()`, covering TTS generation and final merging [st.py:228-243]().

**UI to Code Entity Mapping**
| UI Component | Code Entity | File Reference |
| :--- | :--- | :--- |
| Progress Bar | `st.progress(runner.progress)` | [st.py:54]() |
| Resume Button | `runner.resume()` | [st.py:65]() |
| Pause Button | `runner.pause()` | [st.py:73]() |
| Stop Button | `runner.stop()` | [st.py:82]() |
| Error Display | `st.error(runner.error_msg)` | [st.py:99]() |

**Data Flow: Task Execution to UI**
```mermaid
sequenceDiagram
    participant UI as st.py (_task_control_panel)
    participant TR as task_runner.py (TaskRunner)
    participant BG as Background Thread

    UI->>TR: runner.start(steps)
    TR->>BG: spawn thread _run()
    loop Every 1 Second (@st.fragment)
        UI->>TR: query state & progress
        TR-->>UI: return "running", 0.45
        UI->>UI: Update st.progress(0.45)
    end
    BG->>TR: update current_step
    Note over BG: Executing step_func()
    UI->>TR: runner.pause()
    TR->>BG: _pause_event.clear()
    Note over BG: Blocked at _pause_event.wait()
```
Sources: [st.py:34-103](), [core/st_utils/task_runner.py:145-177]()

---

### Video Acquisition Section

Before the TaskRunner begins, the UI manages video input via `download_video_section.py`. This section handles the transition from user input to system artifacts.

#### Input Methods
- **YouTube Download**: Uses `download_video_ytdlp` to fetch videos at a user-selected resolution [core/st_utils/download_video_section.py:108-112]().
- **Local Upload**: Accepts files via `st.file_uploader`, sanitizes filenames using regex, and saves them to the `output/` directory [core/st_utils/download_video_section.py:115-135]().
- **Manifest Creation**: After a successful upload, `write_input_manifest` is called to record the media path and type (video/audio) [core/st_utils/download_video_section.py:140-140]().

#### Implementation Details
The section uses `find_media_file()` to check for existing work-in-progress [core/st_utils/download_video_section.py:69-69](). If a file is found, it displays the appropriate player; otherwise, it presents the acquisition inputs. It also includes `_inject_file_uploader_i18n()` to translate the internal Streamlit file uploader labels via CSS injection [core/st_utils/download_video_section.py:18-63]().

**Video Acquisition Mapping**
```mermaid
graph LR
    subgraph "Natural Language / User Input"
        URL["YouTube URL"]
        FILE["Local File (MP4/MP3)"]
    end

    subgraph "Code Entity Space"
        YTDLP["core._1_ytdlp.download_video_ytdlp"]
        CLEAN["re.sub(r'[^\w\-_\.]', ...)"]
        MANIFEST["core._1_ytdlp.write_input_manifest"]
    end

    subgraph "System Artifacts"
        OUT["output/ (Sanitized Filename)"]
    end

    URL --> YTDLP
    FILE --> CLEAN
    CLEAN --> OUT
    YTDLP --> OUT
    OUT --> MANIFEST
```
Sources: [core/st_utils/download_video_section.py:65-146](), [core/_1_ytdlp.py:7-7]()

---

# Page: Video Processing and Transcription

# Video Processing and Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OneKeyStart.bat](OneKeyStart.bat)
- [core/asr_backend/audio_preprocess.py](core/asr_backend/audio_preprocess.py)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)

</details>



This document details the video processing and transcription subsystem of VideoLingo, which is responsible for converting input videos into timestamped transcriptions that serve as the foundation for all subsequent translation and dubbing operations. The subsystem handles audio extraction, vocal separation, speech recognition, and initial sentence segmentation.

For information about subsequent translation processes, see [Translation System](#6). For subtitle generation and formatting, see [Subtitle Generation and Formatting](#7).

## Overview of Video Processing and Transcription

VideoLingo's video processing and transcription pipeline converts videos into timestamped text with high accuracy. The system uses WhisperX (or alternative speech recognition engines) to generate word-level timestamps, which are critical for proper subtitle alignment and dubbed audio synchronization.

```mermaid
flowchart TD
    subgraph "Video Processing Pipeline [_2_asr.py]"
        A["Input Video"] --> B["convert_video_to_audio"]
        B --> C{"demucs_audio enabled?"}
        C -- "Yes" --> D["demucs_audio"]
        C -- "No" --> E["Raw Audio"]
        D --> F["normalize_audio_volume"]
        E --> G["split_audio"]
        F --> G
        G --> H["Speech Recognition (ts)"]
        H --> I["process_transcription"]
        I --> J["save_results"]
    end

    subgraph "Runtime Engines"
        WhisperLocal["whisperX_local.py"]
        Whisper302["whisperX_302.py"]
        ElevenLabs["elevenlabs_asr.py"]
    end

    H --> WhisperLocal
    H --> Whisper302
    H --> ElevenLabs

    J --> TranscriptionResult["cleaned_chunks.xlsx"]
```

Sources:
- [core/_2_asr.py:7-48]()
- [core/asr_backend/audio_preprocess.py:30-158]()

## Audio Extraction and Preprocessing

Before transcription can begin, VideoLingo extracts high-quality audio from the input video and prepares it for the ASR engine.

### Video to Audio Conversion

VideoLingo uses FFmpeg to convert the input video to a mono audio file. It attempts to use `libmp3lame` for MP3 encoding but includes a fallback to PCM WAV encoding if the encoder is missing (common in some conda-forge builds).

| Parameter | Value | Description |
|-----------|-------|-------------|
| Codec     | `libmp3lame` / `pcm_s16le` | MP3 or WAV (PCM) fallback [core/asr_backend/audio_preprocess.py:34-51]() |
| Bitrate   | 32k | Optimized for speech recognition efficiency [core/asr_backend/audio_preprocess.py:37]() |
| Sample Rate | 16000 Hz | Standard rate for Whisper models [core/asr_backend/audio_preprocess.py:38]() |
| Channels  | 1 (mono) | Reduced noise for ASR [core/asr_backend/audio_preprocess.py:38]() |
| Output File | `_RAW_AUDIO_FILE` | Path defined in `models.py` [core/asr_backend/audio_preprocess.py:39]() |

The conversion is handled by `convert_video_to_audio` in [core/asr_backend/audio_preprocess.py:30-53]().

### Vocal Separation with Demucs

For content with background music or noise, VideoLingo can apply the Demucs neural network to separate vocals from background sounds. This is triggered if the `demucs` key is present in the configuration [core/_2_asr.py:14-16]().

The process includes:
1. **Separation**: Extracting the vocal stem using `demucs_audio`.
2. **Normalization**: Adjusting the volume of the extracted vocal track to a target dB (default -20.0) using `normalize_audio_volume` [core/asr_backend/audio_preprocess.py:22-28]().

### Audio Segmentation

To stay within API limits and improve processing efficiency, the `split_audio` function divides audio at natural silence points. It uses `pydub.silence.detect_silence` to find gaps of at least 0.5 seconds within a window around the target length (default 30 minutes) [core/asr_backend/audio_preprocess.py:92-128]().

Sources:
- [core/_2_asr.py:14-21]()
- [core/asr_backend/audio_preprocess.py:22-128]()

## Transcription Process

VideoLingo abstracts the transcription layer, allowing users to choose between local execution and various cloud APIs.

### Available Transcription Methods

| Method | Description | Implementation File |
|--------|-------------|---------------------|
| **Local WhisperX** | High-speed local inference with alignment | `core/asr_backend/whisperX_local.py` |
| **302.ai Cloud** | Cloud-based WhisperX API | `core/asr_backend/whisperX_302.py` |
| **ElevenLabs** | ElevenLabs Scribe ASR engine | `core/asr_backend/elevenlabs_asr.py` |

The `transcribe` function in `_2_asr.py` dynamically imports the selected backend based on the `whisper.runtime` configuration [core/_2_asr.py:25-34](). For local execution, `whisperX_local.py` handles model loading from HuggingFace mirrors and GPU batch size optimization [core/asr_backend/whisperX_local.py:55-89]().

### Transcription Data Processing

Raw results from any backend are normalized by `process_transcription`. This function ensures:
- **Word-level Timestamps**: Every word is assigned a start and end time.
- **Timestamp Interpolation**: If a word lacks a timestamp, it inherits timing from the previous or next available word [core/asr_backend/audio_preprocess.py:159-165]().
- **Speaker ID**: Diarization data is preserved if available [core/asr_backend/audio_preprocess.py:134]().

For more details on specific implementations, see **[WhisperX Transcription](#5.1)**.

Sources:
- [core/_2_asr.py:23-47]()
- [core/asr_backend/audio_preprocess.py:130-165]()
- [core/asr_backend/whisperX_local.py:79-134]()

## Sentence Segmentation

After word-level transcription, VideoLingo performs a multi-stage NLP-based segmentation to group words into grammatically correct sentences. This is handled by the `split_by_spacy` pipeline.

```mermaid
graph TD
    subgraph "NLP Segmentation Logic"
        Start["cleaned_chunks.xlsx"] --> Mark["split_by_mark"]
        Mark --> Comma["split_by_comma"]
        Comma --> Connector["split_by_connector"]
        Connector --> Root["split_long_by_root"]
        Root --> End["_3_1_SPLIT_BY_NLP"]
    end
```

The segmentation process utilizes:
1. **Punctuation**: Splitting at standard marks like `.`, `?`, `!`.
2. **Grammar**: Splitting at commas and connectors only if the resulting phrases contain valid subject-verb pairs.
3. **Recursive Splitting**: Long sentences are further broken down at the "Root" verb to ensure manageable subtitle lengths.

For details on the NLP logic and LLM-based meaning splitting, see **[Sentence Segmentation](#5.2)**.

Sources:
- [core/asr_backend/audio_preprocess.py:92-128]()
- [installer.py:37-38]()

## Integration with the Overall Pipeline

The Video Processing and Transcription subsystem is the second major step in the VideoLingo pipeline, following the optional download stage.

```mermaid
flowchart LR
    YTDLP["_1_ytdlp.py"] --> ASR["_2_asr.py"]
    ASR --> NLP["_3_1_split_nlp.py"]
    NLP --> Meaning["_3_2_split_meaning.py"]
    Meaning --> Trans["Translation Pipeline"]
```

The output of this stage is a structured Excel file (`_2_CLEANED_CHUNKS`) containing word-level data, which is then refined into sentences for the LLM translation engine.

Sources:
- [core/_2_asr.py:7-11]()
- [OneKeyStart.bat:61-86]()

---

# Page: WhisperX Transcription

# WhisperX Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OneKeyStart.bat](OneKeyStart.bat)
- [core/asr_backend/audio_preprocess.py](core/asr_backend/audio_preprocess.py)
- [core/asr_backend/demucs_vl.py](core/asr_backend/demucs_vl.py)
- [core/asr_backend/elevenlabs_asr.py](core/asr_backend/elevenlabs_asr.py)
- [core/asr_backend/whisperX_302.py](core/asr_backend/whisperX_302.py)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [core/utils/models.py](core/utils/models.py)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)

</details>



This document details the WhisperX Transcription system in VideoLingo, which serves as the first major step in the video processing pipeline. This component is responsible for converting speech in videos into text with precise word-level timestamps, providing the foundation for subsequent translation and dubbing processes.

## 1. Overview

WhisperX Transcription in VideoLingo extracts accurate transcripts from video content with word-level timing information. It supports multiple languages and employs optional vocal separation to improve transcription quality in videos with background music or noise.

Title: Transcription Pipeline Overview
```mermaid
flowchart TB
    subgraph "WhisperX Transcription System"
        InputVideo["Input Video"]
        AudioExtraction["convert_video_to_audio()"]
        OptionalDemucs["demucs_audio() \n Vocal Separation"]
        TranscriptionEngine["Transcription Backend"]
        ResultProcessing["process_transcription()"]
        OutputDF["Word-level DataFrame"]
        
        InputVideo --> AudioExtraction
        AudioExtraction --> OptionalDemucs
        OptionalDemucs --> TranscriptionEngine
        AudioExtraction --> TranscriptionEngine
        TranscriptionEngine --> ResultProcessing
        ResultProcessing --> OutputDF
    end
```

Sources: [core/asr_backend/audio_preprocess.py:30-53](), [core/asr_backend/demucs_vl.py:22-51](), [core/asr_backend/audio_preprocess.py:130-170]()

## 2. Configuration Options

WhisperX Transcription behavior is controlled through settings in the `config.yaml` file, which are loaded via `load_key`.

| Configuration | Description | Options |
|---------------|-------------|---------|
| `whisper.model` | Local WhisperX model to use | `medium`, `large-v3`, etc. |
| `whisper.language` | Specified recognition language | ISO codes or `auto` |
| `whisper.method` | Transcription runtime | `whisperx`, `whisperxapi`, `elevenlabs` |
| `whisper.whisperX_302_api_key` | API key for 302.ai cloud service | API key string |
| `whisper.elevenlabs_api_key` | API key for ElevenLabs API | API key string |
| `model_dir` | Local directory for model storage | Path string |

Sources: [core/asr_backend/whisperX_local.py:36-36](), [core/asr_backend/whisperX_302.py:44-44](), [core/asr_backend/elevenlabs_asr.py:93-93]()

## 3. System Architecture

The WhisperX Transcription system consists of several interconnected components that bridge the gap between raw video and structured word data.

Title: Transcription Component Architecture
```mermaid
flowchart TD
    subgraph "Audio Processing Space"
        V["Video File"] --> CVA["convert_video_to_audio()"]
        CVA --> RA["_RAW_AUDIO_FILE"]
        RA --> DA["demucs_audio()"]
        DA --> VA["_VOCAL_AUDIO_FILE"]
        VA --> SA["split_audio()"]
    end

    subgraph "Transcription Backend Space"
        SA --> WL["whisperX_local.py"]
        SA --> W3["whisperX_302.py"]
        SA --> EA["elevenlabs_asr.py"]
    end

    subgraph "Data Entity Space"
        WL --> PT["process_transcription()"]
        W3 --> PT
        EA --> PT
        PT --> DF["pandas.DataFrame"]
        DF --> SR["save_results()"]
    end
```

Sources: [core/asr_backend/audio_preprocess.py:30-53](), [core/asr_backend/demucs_vl.py:22-51](), [core/asr_backend/audio_preprocess.py:92-128](), [core/asr_backend/whisperX_local.py:79-170](), [core/asr_backend/whisperX_302.py:13-64](), [core/asr_backend/elevenlabs_asr.py:67-132]()

## 4. Processing Flow

### 4.1 Audio Preprocessing

The system prepares audio for optimal transcription:

1.  **Conversion**: `convert_video_to_audio` uses FFmpeg to extract audio. It prioritizes `libmp3lame` for MP3 encoding but falls back to `pcm_s16le` (WAV) if the encoder is missing, ensuring compatibility across different FFmpeg builds. [core/asr_backend/audio_preprocess.py:30-53]()
2.  **Normalization**: `normalize_audio_volume` applies gain to reach a target dBFS (default -20.0), ensuring consistent input levels for the ASR models. [core/asr_backend/audio_preprocess.py:22-28]()
3.  **Vocal Separation**: `demucs_audio` in `demucs_vl.py` uses the `htdemucs` model to isolate vocals from background music/noise. This significantly improves transcription accuracy in complex audio environments. [core/asr_backend/demucs_vl.py:22-51]()
4.  **Segmentation**: `split_audio` detects silence regions using `pydub.silence.detect_silence` to split long files into manageable chunks (default ~30 mins) while preserving natural sentence breaks. [core/asr_backend/audio_preprocess.py:92-128]()

### 4.2 Transcription Runtimes

#### Local WhisperX (`whisperX_local.py`)
-   **Model Loading**: Uses `whisperx.load_model` with `compute_type` optimization (`float16` for modern GPUs, `int8` otherwise). [core/asr_backend/whisperX_local.py:85-93]()
-   **Mirror Detection**: Includes `check_hf_mirror()` to automatically select the fastest HuggingFace endpoint (e.g., `hf-mirror.com` in China). [core/asr_backend/whisperX_local.py:55-76]()
-   **Two-Stage Workflow**:
    1.  **Transcription**: Generates initial segments from raw audio using `model.transcribe`. [core/asr_backend/whisperX_local.py:152-152]()
    2.  **Alignment**: Refines word timestamps using `whisperx.align` with a phoneme-level model and the separated **vocal** audio. [core/asr_backend/whisperX_local.py:173-174]()

#### Cloud Backends
-   **302.ai API**: Sends audio slices to a unified WhisperX API. It handles timestamp adjustment by adding the segment's `start` offset to the returned JSON. [core/asr_backend/whisperX_302.py:49-57]()
-   **ElevenLabs ASR**: Utilizes the `scribe_v1` model. Includes a conversion utility `elev2whisper` to map ElevenLabs' proprietary JSON format to the standard WhisperX segment/word structure. [core/asr_backend/elevenlabs_asr.py:33-65]()

### 4.3 Result Processing and Normalization

The `process_transcription` function converts raw JSON results into a standardized `pandas.DataFrame`:
-   **Speaker ID**: Extracts `speaker_id` from segments if available. [core/asr_backend/audio_preprocess.py:134-134]()
-   **Timestamp Recovery**: If a word lacks a timestamp, it estimates it based on the previous word's `end` time or the next word's `start` time. [core/asr_backend/audio_preprocess.py:159-170]()
-   **Text Cleaning**: Removes specific characters like French guillemets (« ») and filters out words longer than 30 characters to prevent downstream NLP errors. [core/asr_backend/audio_preprocess.py:152-157]()

Sources: [core/asr_backend/audio_preprocess.py:130-170](), [core/asr_backend/whisperX_local.py:182-191]()

## 5. Implementation Details

### 5.1 Compatibility and Stability
-   **PyTorch 2.6+ Patch**: `whisperX_local.py` monkey-patches `torch.load` to set `weights_only=False`. This is necessary because `pyannote` checkpoints contain `omegaconf` objects that fail the strict safety checks introduced in newer PyTorch versions. [core/asr_backend/whisperX_local.py:21-27]()
-   **FFmpeg Encoder Detection**: `_ffmpeg_has_encoder` dynamically checks the system's FFmpeg capabilities to choose between MP3 and WAV output. [core/asr_backend/audio_preprocess.py:12-20]()
-   **HuggingFace Cache Validation**: `_has_complete_hf_snapshot` checks for `config.json`, `model.bin`, and `tokenizer.json` to avoid using corrupted partial downloads. [core/asr_backend/whisperX_local.py:43-52]()

### 5.2 Data Flow Diagram

The following diagram maps function calls to the resulting file artifacts defined in `core/utils/models.py`.

Title: Transcription Data Flow to Code Entities
```mermaid
graph LR
    V["Video"] -- "convert_video_to_audio()" --> RA["_RAW_AUDIO_FILE"]
    RA -- "demucs_audio()" --> VA["_VOCAL_AUDIO_FILE"]
    VA -- "transcribe_audio()" --> JSON["whisperx_*.json (Log)"]
    JSON -- "process_transcription()" --> DF["DataFrame"]
    DF -- "save_results()" --> EXCEL["_2_CLEANED_CHUNKS"]
```

Sources: [core/asr_backend/audio_preprocess.py:30-53](), [core/asr_backend/demucs_vl.py:22-51](), [core/asr_backend/audio_preprocess.py:130-170](), [core/utils/models.py:5-22]()

---

# Page: Sentence Segmentation

# Sentence Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [core/_3_1_split_nlp.py](core/_3_1_split_nlp.py)
- [core/_3_2_split_meaning.py](core/_3_2_split_meaning.py)
- [core/spacy_utils/__init__.py](core/spacy_utils/__init__.py)
- [core/spacy_utils/load_nlp_model.py](core/spacy_utils/load_nlp_model.py)
- [core/spacy_utils/split_by_comma.py](core/spacy_utils/split_by_comma.py)
- [core/spacy_utils/split_by_connector.py](core/spacy_utils/split_by_connector.py)
- [core/spacy_utils/split_by_mark.py](core/spacy_utils/split_by_mark.py)
- [core/spacy_utils/split_long_by_root.py](core/spacy_utils/split_long_by_root.py)
- [core/translate_lines.py](core/translate_lines.py)

</details>



This document explains VideoLingo's sentence segmentation system, which splits transcribed text into well-formed sentences for translation and subtitle generation. Sentence segmentation is a critical step in the processing pipeline that ensures subtitle text is properly structured, semantically meaningful, and optimally formatted for display. This system combines traditional NLP techniques with LLM-enhanced semantic analysis to achieve high-quality results across different languages.

## Segmentation Pipeline Overview

VideoLingo implements a multi-stage segmentation approach that progressively refines text divisions through increasingly sophisticated linguistic analysis. The system first applies rule-based splitting using spaCy NLP, then employs LLM-based semantic segmentation for complex cases.

### Code Entity Space to System Workflow

The following diagram bridges the Natural Language processing requirements to the specific Python modules and functions responsible for each stage.

```mermaid
flowchart TD
    Input["WhisperX Transcription\n(cleaned_chunks.xlsx)"] --> Mark["split_by_mark.py\n(split_by_mark)"]
    
    subgraph "spaCy NLP Pipeline"
        Mark --> Comma["split_by_comma.py\n(split_by_comma_main)"]
        Comma --> Connector["split_by_connector.py\n(split_sentences_main)"]
        Connector --> Root["split_long_by_root.py\n(split_long_by_root_main)"]
    end
    
    Root --> Meaning["_3_2_split_meaning.py\n(split_sentences_by_meaning)"]
    
    Meaning --> Output["_3_1_split_by_nlp.txt\n_3_2_split_by_meaning.txt"]

    %% File Citations
    click Mark "[core/spacy_utils/split_by_mark.py:10-59]()"
    click Comma "[core/spacy_utils/split_by_comma.py:47-64]()"
    click Connector "[core/spacy_utils/split_by_connector.py:127-148]()"
    click Root "[core/spacy_utils/split_long_by_root.py:64-95]()"
    click Meaning "[core/_3_2_split_meaning.py:111-125]()"
```

Sources:
- [core/spacy_utils/split_by_mark.py:10-59]()
- [core/spacy_utils/split_by_comma.py:47-64]()
- [core/spacy_utils/split_by_connector.py:127-148]()
- [core/spacy_utils/split_long_by_root.py:64-95]()
- [core/_3_2_split_meaning.py:111-125]()

## 1. NLP-Based Segmentation

The initial segmentation phase uses spaCy NLP to apply linguistic rules for dividing text. The models are loaded via `init_nlp()` which uses a mapping defined in `SPACY_MODEL_MAP` [core/spacy_utils/load_nlp_model.py:5-26]().

### 1.1. Punctuation-Based Splitting
The function `split_by_mark` [core/spacy_utils/split_by_mark.py:10-59]() joins transcription chunks using a language-specific joiner (e.g., space for English, empty string for Chinese) and uses spaCy's `doc.sents` to identify sentence boundaries. It contains logic to avoid splitting on ellipsis (`...`) or dashes (`-`) [core/spacy_utils/split_by_mark.py:32-38](). It also handles edge cases where punctuation-only lines are merged back to previous lines [core/spacy_utils/split_by_mark.py:52-55]().

### 1.2. Comma-Based Splitting
`split_by_comma_main` [core/spacy_utils/split_by_comma.py:47-64]() refines the output by analyzing commas. It uses `is_valid_phrase` to check if a clause contains both a subject (`nsubj` or `PRON`) and a verb/auxiliary (`VERB`, `AUX`) [core/spacy_utils/split_by_comma.py:9-13](). Splitting only occurs if both the left and right segments meet a minimum word count (default 3) [core/spacy_utils/split_by_comma.py:25-26]().

### 1.3. Connector-Based Splitting
`split_by_connectors` [core/spacy_utils/split_by_connector.py:84-125]() identifies coordinating conjunctions and relative pronouns (e.g., "because", "which", "but") that act as boundaries between independent clauses. It uses the `analyze_connectors` helper to determine if a token is a valid split point based on its dependency tree and part-of-speech [core/spacy_utils/split_by_connector.py:8-82]().

| Language | Key Connectors Examples | Source |
| :--- | :--- | :--- |
| **English (en)** | that, which, because, but, and | [core/spacy_utils/split_by_connector.py:21]() |
| **Chinese (zh)** | 因为, 所以, 但是, 虽然 | [core/spacy_utils/split_by_connector.py:27]() |
| **Japanese (ja)** | けれども, しかし, だから | [core/spacy_utils/split_by_connector.py:33]() |
| **Russian (ru)** | что, который, но, или | [core/spacy_utils/split_by_connector.py:45]() |

### 1.4. Syntactic Root Splitting
For sentences that remain too long (>60 tokens), `split_long_by_root_main` [core/spacy_utils/split_long_by_root.py:64-95]() applies a dynamic programming approach. The `split_long_sentence` function searches for optimal split points where tokens are identified as `VERB`, `AUX`, or `ROOT` [core/spacy_utils/split_long_by_root.py:25](). If a sentence is extremely long, it falls back to a simple length-based split [core/spacy_utils/split_long_by_root.py:43-61]().

Sources:
- [core/spacy_utils/load_nlp_model.py:5-26]()
- [core/spacy_utils/split_by_mark.py:10-59]()
- [core/spacy_utils/split_by_comma.py:9-64]()
- [core/spacy_utils/split_by_connector.py:8-125]()
- [core/spacy_utils/split_long_by_root.py:10-95]()

## 2. LLM-Based Semantic Segmentation

After NLP rules are exhausted, VideoLingo uses `split_sentences_by_meaning` [core/_3_2_split_meaning.py:111-125]() to handle complex semantic splits that traditional parsers might miss.

### 2.1. LLM Interaction and Alignment
The system calls `ask_gpt` with a prompt generated by `get_split_prompt` [core/_3_2_split_meaning.py:50-59](). The LLM returns the sentence with `[br]` tags indicating the split points. To ensure the split doesn't hallucinate or change words, `find_split_positions` [core/_3_2_split_meaning.py:16-46]() uses `SequenceMatcher` to map the LLM's suggested breaks back to the original character indices [core/_3_2_split_meaning.py:32]().

### 2.2. Parallel Execution
Because LLM calls are I/O bound, `parallel_split_sentences` [core/_3_2_split_meaning.py:83-108]() uses a `ThreadPoolExecutor` [core/_3_2_split_meaning.py:88](). It calculates the required number of parts based on `max_split_length` from the configuration [core/_3_2_split_meaning.py:93-95](). The process is repeated up to 3 times to ensure all sentences are within the length limit [core/_3_2_split_meaning.py:119-120]().

```mermaid
sequenceDiagram
    participant M as split_sentences_by_meaning
    participant P as parallel_split_sentences
    participant G as ask_gpt (LLM)
    participant S as find_split_positions

    M->>P: List of sentences
    loop For each long sentence
        P->>G: get_split_prompt(sentence)
        G-->>P: "Part 1 [br] Part 2"
        P->>S: Match "Part 1" to original indices
        S-->>P: split_index
    end
    P-->>M: Segmented list
```

Sources:
- [core/_3_2_split_meaning.py:16-125]()
- [core/utils/models.py:9]()

## 3. Data Flow and Persistence

The segmentation process produces several intermediate artifacts in `output/log/` to allow for debugging and idempotency. The main entry point for the NLP stage is `split_by_spacy` [core/_3_1_split_nlp.py:5-12]().

| File Constant | Physical Path | Description |
| :--- | :--- | :--- |
| `SPLIT_BY_MARK_FILE` | `output/log/split_by_mark.txt` | Result after initial spaCy sentence boundary detection. |
| `SPLIT_BY_COMMA_FILE` | `output/log/split_by_comma.txt` | Intermediate file used during clause analysis. |
| `SPLIT_BY_CONNECTOR_FILE` | `output/log/split_by_connector.txt` | Result after splitting on conjunctions. |
| `_3_1_SPLIT_BY_NLP` | `output/log/split_by_nlp.txt` | Final output of the rule-based spaCy pipeline. |
| `_3_2_SPLIT_BY_MEANING` | `output/log/split_by_meaning.txt` | Final output after LLM semantic refinement. |

Sources:
- [core/spacy_utils/load_nlp_model.py:31-33]()
- [core/utils/models.py:9]()
- [core/spacy_utils/split_long_by_root.py:6]()
- [core/_3_1_split_nlp.py:5-12]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_4_2_translate.py](core/_4_2_translate.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/prompts.py](core/prompts.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)

</details>



The Translation System is a core component of VideoLingo responsible for converting transcribed content from the source language to the target language. It employs a sophisticated two-pass translation strategy that balances faithfulness to the original content with natural expression in the target language, while maintaining contextual understanding and terminology consistency.

For information about video processing and transcription that happens before translation, see [Video Processing and Transcription](#5). For details on how translated content is formatted into subtitles, see [Subtitle Generation and Formatting](#7).

## Translation Process Overview

VideoLingo's translation process follows a sequential pipeline designed to ensure high-quality translations:

```mermaid
flowchart TD
    Input["_3_2_split_meaning.txt"] --> Summary["_4_1_summarize.py\n(Terminology Extraction)"]
    Summary --> TranslateAll["_4_2_translate.py\n(translate_all)"]
    
    subgraph "Two-Pass Translation Strategy"
        TranslateAll --> Faithfulness["get_prompt_faithfulness()"]
        Faithfulness --> Expressiveness["get_prompt_expressiveness()\n(Reflective Translation)"]
    end
    
    Expressiveness --> SplitSub["_5_split_sub.py\n(Length Constraint Check)"]
    SplitSub --> Output["_4_2_translation.xlsx"]
```

Sources:
- [core/_4_2_translate.py:54-57]()
- [core/prompts.py:144-190]()

## Component Architecture

The Translation System consists of several interacting components that bridge natural language requirements with LLM execution:

```mermaid
graph TD
    subgraph "Prompt Engineering Space"
        P_FAITH["get_prompt_faithfulness()"]
        P_EXPR["get_prompt_expressiveness()"]
        P_SUM["get_summary_prompt()"]
        P_ALIGN["get_align_prompt()"]
    end
    
    subgraph "Code Execution Space"
        TRANS_L["translate_lines()"]
        ASK_GPT["ask_gpt()"]
        TRANS_A["translate_all()"]
        SUM_M["get_summary()"]
    end

    subgraph "Data Storage Space"
        LOGS["output/gpt_log/"]
        TERM["_4_1_TERMINOLOGY"]
        CUSTOM["custom_terms.xlsx"]
    end
    
    SUM_M -- "calls" --> P_SUM
    SUM_M -- "writes" --> TERM
    TRANS_A -- "calls" --> TRANS_L
    TRANS_L -- "uses" --> P_FAITH
    TRANS_L -- "uses" --> P_EXPR
    TRANS_L -- "calls" --> ASK_GPT
    ASK_GPT -- "caches to" --> LOGS
    CUSTOM -- "injected into" --> P_SUM
```

Sources:
- [core/prompts.py:53-124]()
- [core/utils/ask_gpt.py:44-87]()
- [core/_4_1_summarize.py:33-69]()
- [core/_4_2_translate.py:42-47]()

## Content Summarization and Terminology Extraction

Before beginning the actual translation process, VideoLingo analyzes the content to understand its context and identify key terminology. This is handled by `_4_1_summarize.py`.

### Summary Generation
The system generates a concise summary to provide context for the LLM. The `combine_chunks()` function merges segmented text up to the `summary_length` limit [core/_4_1_summarize.py:9-15](). This summary is then used in all subsequent translation prompts to maintain thematic consistency.

### Terminology Management
1. **Automatic Extraction**: `get_summary_prompt()` extracts up to 15 professional terms with target translations [core/prompts.py:65-85]().
2. **Custom Injection**: Users can provide specific translations in `custom_terms.xlsx`, which are prioritized and injected into the prompts via `search_things_to_note_in_prompt()` [core/_4_1_summarize.py:17-31]().

For details on the prompt structures, see [Prompt Engineering and Templates](#6.1).

## Two-Pass Translation Strategy

VideoLingo implements a "Translate-Reflect-Adapt" workflow, primarily orchestrated in `translate_lines.py`.

### Pass 1: Faithfulness
The first pass uses `get_prompt_faithfulness()` to focus on semantic accuracy and technical terminology [core/prompts.py:144-187](). It translates the source text line-by-line while adhering to the extracted context and summary.

### Pass 2: Expressiveness (Reflective Translation)
The second pass uses `get_prompt_expressiveness()`. It takes the output of the first pass and performs a "reflection" step, where the LLM evaluates the direct translation for fluency and cultural nuances before producing a final "free translation" [core/prompts.py:190-201]().

For more on the parallel execution of these tasks using `ThreadPoolExecutor`, see [LLM Integration and API Handling](#6.2).

## Subtitle Length Constraint and Alignment

After translation, the system must ensure the text fits within visual constraints (e.g., Netflix standards). This is handled by `_5_split_sub.py`.

1. **Length Calculation**: The `calc_len()` function uses weighted character counts (e.g., 1.75 for CJK, 1.5 for Korean, 1 for English) to estimate visual width [core/_5_split_sub.py:16-31]().
2. **Recursive Splitting**: If a translated line is too long, `split_for_sub_main()` initiates a multi-attempt splitting process [core/_5_split_sub.py:96-126](). It uses `split_align_subs()` to break the source and uses `align_subs()` with a specialized LLM prompt to distribute the translation across the new segments [core/_5_split_sub.py:33-59]().
3. **Natural Breaks**: The system uses the `[br]` tag in prompts (e.g., in `get_split_prompt()`) to instruct the LLM on where to split sentences naturally [core/prompts.py:6-44]().

## LLM Integration and API Handling

All LLM interactions are centralized in `ask_gpt.py`.

- **Caching**: Responses are stored in `output/gpt_log/` using a thread-safe `Lock()` [core/utils/ask_gpt.py:14-27]().
- **Robustness**: The system uses `json_repair` to handle malformed JSON and the `@except_handler` decorator for automatic retries (default 5 times) on API failure [core/utils/ask_gpt.py:43-44]().
- **Validation**: Each response is validated against a `valid_def` schema (e.g., `valid_summary` or `valid_align`) to ensure the LLM hasn't omitted data or changed the expected structure [core/utils/ask_gpt.py:79-84]().

For technical details on API configuration and thread management, see [LLM Integration and API Handling](#6.2).

## Configuration Options

The translation system behavior is controlled by several keys in `config.yaml`:

| Key | Description | File Reference |
| :--- | :--- | :--- |
| `target_language` | The language for final output. | [core/prompts.py:55]() |
| `api.model` | The LLM used (e.g., GPT-4o, Claude). | [core/utils/ask_gpt.py:53]() |
| `subtitle.max_length` | Max visual width before splitting. | [core/_5_split_sub.py:63]() |
| `max_workers` | Concurrency for translation chunks. | [core/_4_2_translate.py:64]() |
| `min_trim_duration` | Threshold to trigger `check_len_then_trim`. | [core/_4_2_translate.py:111]() |

Sources:
- [core/utils/ask_gpt.py:53-60]()
- [core/_4_2_translate.py:57-64]()
- [core/_5_split_sub.py:62-64]()
- [core/_4_2_translate.py:110-112]()

---

# Page: Prompt Engineering and Templates

# Prompt Engineering and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [core/_3_1_split_nlp.py](core/_3_1_split_nlp.py)
- [core/_3_2_split_meaning.py](core/_3_2_split_meaning.py)
- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/prompts.py](core/prompts.py)
- [core/translate_lines.py](core/translate_lines.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)

</details>



This page documents VideoLingo's prompt engineering system and template architecture. It explains how prompts are structured, stored, and used throughout the application to achieve high-quality translations and subtitle processing. This documentation focuses on the technical implementation of prompt templates and their integration with LLM services via `core/prompts.py`.

## Prompt Storage Architecture

VideoLingo uses a centralized prompt template storage system. All primary prompt generation functions are located in `core/prompts.py`. These functions dynamically build instructions based on configuration settings like detected language and target language.

```mermaid
graph TD
    subgraph "Code Entity Space (Logic)"
        P_PY["core/prompts.py"]
        A_GPT["core/utils/ask_gpt.py<br>(ask_gpt)"]
        TRANS_L["core/translate_lines.py<br>(translate_lines)"]
        SUMM_M["core/_4_1_summarize.py<br>(get_summary)"]
        SPLIT_M["core/_3_2_split_meaning.py<br>(split_sentence)"]
    end

    subgraph "Natural Language Space (Prompts)"
        FAITH["get_prompt_faithfulness"]
        EXPRESS["get_prompt_expressiveness"]
        SUMM_P["get_summary_prompt"]
        SPLIT_P["get_split_prompt"]
    end

    SUMM_M -- "calls" --> SUMM_P
    TRANS_L -- "calls" --> FAITH
    TRANS_L -- "calls" --> EXPRESS
    SPLIT_M -- "calls" --> SPLIT_P
    
    SUMM_P -- "returns string" --> A_GPT
    FAITH -- "returns string" --> A_GPT
    EXPRESS -- "returns string" --> A_GPT
    SPLIT_P -- "returns string" --> A_GPT
    
    A_GPT -- "executes LLM call" --> LLM["LLM API"]
```

Sources: [core/prompts.py:1-344](), [core/utils/ask_gpt.py:44-87](), [core/translate_lines.py:21-87](), [core/_4_1_summarize.py:50-62](), [core/_3_2_split_meaning.py:50-59]()

## Two-Pass Translation Strategy

VideoLingo employs a "Faithfulness → Expressiveness" translation workflow to ensure both technical accuracy and linguistic naturalness. This is orchestrated in `translate_lines.py` [core/translate_lines.py:21-87]().

1.  **Faithfulness Pass**: Focuses on literal, line-by-line translation, adhering strictly to the source semantics and professional terminology. The prompt is generated by `get_prompt_faithfulness` [core/prompts.py:144-187]().
2.  **Expressiveness Pass**: Takes the output of the first pass and "reflects" on it. The LLM identifies awkward phrasing and provides a "free translation" that flows better in the target language. The prompt is generated by `get_prompt_expressiveness` [core/prompts.py:190-230]().

### Context Injection
Both passes utilize a `shared_prompt` generated by `generate_shared_prompt()` [core/prompts.py:128-142](). This includes:
*   **Previous/Subsequent Content**: Surrounding subtitle lines to maintain narrative flow [core/translate_lines.py:21-23]().
*   **Content Summary**: A high-level theme of the video extracted in `_4_1_summarize.py` [core/_4_1_summarize.py:33-66]().
*   **Points to Note**: Specific terminology mapping for the current chunk, retrieved via `search_things_to_note_in_prompt` [core/_4_1_summarize.py:17-31]().

Sources: [core/prompts.py:128-230](), [core/translate_lines.py:21-87](), [core/_4_1_summarize.py:17-31]()

## Key Prompt Functions

| Function | File:Lines | Purpose | Key Features |
| :--- | :--- | :--- | :--- |
| `get_split_prompt` | [core/prompts.py:6-44]() | Splitting long sentences | Uses `[br]` tag for split points; Netflix standards. |
| `get_summary_prompt` | [core/prompts.py:53-124]() | Global context extraction | Extracts < 15 terms; injects `custom_terms.xlsx`. |
| `get_prompt_faithfulness`| [core/prompts.py:144-187]() | Direct translation | Line-by-line JSON mapping; context-aware. |
| `get_prompt_expressiveness`| [core/prompts.py:190-230]() | Creative refinement | "Reflect" step for identifying translation issues. |
| `get_align_prompt` | [core/prompts.py:233-287]() | Subtitle timing alignment | Maps translated segments back to source timestamps. |
| `get_subtitle_trim_prompt`| [core/prompts.py:290-344]() | Character limit control | Shortens text while preserving meaning for TTS. |

Sources: [core/prompts.py:1-344]()

## Terminology Injection and Search

The system performs a dynamic search for relevant terminology before calling the LLM. The function `search_things_to_note_in_prompt` scans the current text chunk against the extracted terminology in `_4_1_TERMINOLOGY` [core/_4_1_summarize.py:17-31]().

```mermaid
flowchart TD
    subgraph "Terminology Search Logic"
        CHUNK["Input Text Chunk"] --> SEARCH["search_things_to_note_in_prompt"]
        SEARCH --> READ["Read _4_1_TERMINOLOGY (JSON)"]
        READ --> MATCH{"Term.src in Chunk?"}
        MATCH -- "Yes" --> FORMAT["Format: 'src': 'tgt', meaning: note"]
        MATCH -- "No" --> SKIP["Skip Term"]
        FORMAT --> RETURN["Return Formatted String"]
        SKIP --> MATCH
    end
    
    RETURN --> INJECT["Inject into shared_prompt<br>core/prompts.py:141"]
```

This ensures the LLM is only burdened with terms relevant to the immediate context, improving focus and reducing token usage.

Sources: [core/_4_1_summarize.py:17-31](), [core/prompts.py:128-142]()

## The [br] Tag for Subtitle Splitting

VideoLingo uses a specialized `[br]` tag as a delimiter for subtitle segmentation.
*   **In Splitting**: `get_split_prompt` instructs the LLM to insert `[br]` at natural points like punctuation or conjunctions [core/prompts.py:15-17]().
*   **In Alignment**: The `align_subs` function in `_5_split_sub.py` uses `get_align_prompt` to map these split parts between source and target languages [core/_5_split_sub.py:33-59]().
*   **Implementation**: The `split_sentence` function in `_3_2_split_meaning.py` parses these tags and uses `find_split_positions` to calculate the exact character index for splitting the original string [core/_3_2_split_meaning.py:48-81]().

Sources: [core/prompts.py:35-36](), [core/_3_2_split_meaning.py:48-81](), [core/_5_split_sub.py:33-59]()

## Response Validation and JSON Repair

VideoLingo relies heavily on JSON outputs from LLMs. To handle potential formatting errors:
1.  **System Prompts**: Explicitly demand "Output in only JSON format" [core/prompts.py:31-42]().
2.  **json_repair**: The `ask_gpt` function uses `json_repair.loads` to fix minor syntax errors in LLM responses [core/utils/ask_gpt.py:4-5](), [core/utils/ask_gpt.py:75]().
3.  **Validation Definitions**: Each task defines a `valid_def` (e.g., `valid_summary`, `valid_split`, `valid_translate_result`) to check for required keys before accepting the response [core/_4_1_summarize.py:53-60](), [core/_3_2_split_meaning.py:51-57](), [core/translate_lines.py:9-19]().

Sources: [core/utils/ask_gpt.py:74-87](), [core/_4_1_summarize.py:53-62](), [core/_3_2_split_meaning.py:51-57](), [core/translate_lines.py:9-19]()

---

# Page: LLM Integration and API Handling

# LLM Integration and API Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_4_2_translate.py](core/_4_2_translate.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/prompts.py](core/prompts.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)
- [core/utils/decorator.py](core/utils/decorator.py)
- [custom_terms.xlsx](custom_terms.xlsx)

</details>



This document details how VideoLingo communicates with Large Language Models (LLMs) through their APIs, including configuration, API request handling, error management, and caching mechanisms. It focuses on the technical implementation of LLM service integration used for translation, summarization, and segmentation tasks.

## LLM Configuration System

VideoLingo uses a centralized configuration system for LLM API settings. The system supports multiple LLM providers through OpenAI-compatible interfaces, with special handling for models that support structured JSON responses.

Key configuration keys include:
- `api.key`: The API key for the LLM provider [core/utils/ask_gpt.py:45-46]().
- `api.model`: The specific model identifier (e.g., `gpt-4o`, `claude-3-5-sonnet`) [core/utils/ask_gpt.py:53]().
- `api.base_url`: The endpoint for the API service [core/utils/ask_gpt.py:54]().
- `api.llm_support_json`: A boolean indicating if the model supports the `json_object` response format [core/utils/ask_gpt.py:60]().

Sources: [core/utils/ask_gpt.py:45-60]()

## API Communication Architecture

### Code Entity to API Flow

The diagram below maps the internal code functions to the external API communication process, bridging the gap between natural language prompt generation and the technical execution layer.

```mermaid
graph TD
    subgraph "Natural Language Space (Prompts)"
        P1["get_summary_prompt()"]
        P2["get_prompt_faithfulness()"]
        P3["get_split_prompt()"]
        P4["get_align_prompt()"]
    end

    subgraph "Code Entity Space (ask_gpt.py)"
        A["ask_gpt()"]
        LC["_load_cache()"]
        SC["_save_cache()"]
        RE["json_repair.loads()"]
        VAL["valid_def() callback"]
        LOCK["threading.Lock"]
    end

    subgraph "External API Space"
        OAI["OpenAI SDK Client"]
        EP["LLM Endpoint (Base URL)"]
    end

    P1 & P2 & P3 & P4 --> A
    A --> LC
    LC -- "Check output/gpt_log/" --> LOCK
    LC -.->|"If hit"| A
    A -->|"If miss"| OAI
    OAI --> EP
    EP -->|"Raw JSON/Text"| OAI
    OAI -->|"resp_content"| RE
    RE --> VAL
    VAL --> SC
    SC -- "Write to output/gpt_log/" --> LOCK
    SC --> A
```
Sources: [core/utils/ask_gpt.py:14-87](), [core/prompts.py:6-187](), [core/_5_split_sub.py:34-42]()

### The ask_gpt() Function
The central component is the `ask_gpt()` function in `core/utils/ask_gpt.py`. It encapsulates the entire lifecycle of an LLM request:
1. **Cache Lookup**: Calls `_load_cache()` to check if the exact prompt and response type exist in `output/gpt_log/` to save costs and time [core/utils/ask_gpt.py:48-51]().
2. **URL Normalization**: Automatically handles Huoshan (ByteDance Ark) endpoints or appends `/v1` to base URLs if missing [core/utils/ask_gpt.py:55-58]().
3. **Structured Output**: If `resp_type="json"` is requested and supported by the model, it sets the `response_format` to `json_object` [core/utils/ask_gpt.py:60]().
4. **Resilient Parsing**: Uses `json_repair.loads()` to parse JSON, which can handle common LLM output errors like trailing commas, markdown code blocks, or missing quotes [core/utils/ask_gpt.py:74-75]().
5. **Validation**: Executes a `valid_def` callback (if provided) to ensure the logic of the response (e.g., presence of required keys like `align` or `terms`) meets the application's needs [core/utils/ask_gpt.py:80-84](), [core/_4_1_summarize.py:53-60]().

Sources: [core/utils/ask_gpt.py:44-87](), [core/_4_1_summarize.py:53-62]()

## Reliability and Error Handling

VideoLingo implements a multi-layered approach to ensure high success rates for LLM tasks.

### Retry Decorator
The `except_handler` decorator in `core/utils/decorator.py` is used to wrap critical LLM functions. It provides:
- **Configurable Retries**: Usually set to 5 retries for GPT requests [core/utils/ask_gpt.py:43]().
- **Exponential Backoff**: The delay between retries increases exponentially (`delay * (2**i)`) to avoid overwhelming the API during rate limits or temporary outages [core/utils/decorator.py:25]().

### Thread-Safe Caching
To prevent race conditions when multiple threads are translating different chunks of a video or splitting subtitles, the logging and caching system uses a `threading.Lock()` [core/utils/ask_gpt.py:14-18]().
- **Log Location**: All successful responses are stored in `output/gpt_log/{log_title}.json` [core/utils/ask_gpt.py:15-20]().
- **Error Logging**: If a response fails validation, it is logged to `error.json` with the specific validation error message for debugging [core/utils/ask_gpt.py:83]().

Sources: [core/utils/ask_gpt.py:14-37](), [core/utils/decorator.py:10-27]()

## Parallel Execution and Workflow

### Parallel Translation with ThreadPoolExecutor
VideoLingo maximizes performance by translating video segments in parallel using `core/_4_2_translate.py`.

```mermaid
graph LR
    subgraph "Parallel Processing (translate_all)"
        CH["split_chunks_by_chars()"]
        TP["ThreadPoolExecutor"]
        TC["translate_chunk()"]
        TL["translate_lines()"]
    end

    CH -->|"Chunks (600 chars)"| TP
    TP -->|"Worker Threads"| TC
    TC -->|"Context + Terms"| TL
    TL -->|"ask_gpt()"| LLM["LLM API"]
```

- **Chunking**: The video text is split into chunks of approximately 600 characters or 10 lines to fit within context windows and allow parallelization [core/_4_2_translate.py:57]().
- **Concurrency**: `translate_all()` uses `concurrent.futures.ThreadPoolExecutor` with a `max_workers` setting from the configuration [core/_4_2_translate.py:64-68]().
- **Consistency Check**: After parallel translation, the system calculates a similarity ratio using `SequenceMatcher` between the source chunk and the returned result to ensure no segments were dropped [core/_4_2_translate.py:88-97]().

Sources: [core/_4_2_translate.py:55-101]()

### Summarization and Terminology Workflow
Before translation begins, the system performs a global analysis in `core/_4_1_summarize.py` to ensure terminology consistency:
1. **Text Combination**: Merges the first `summary_length` characters of the transcript [core/_4_1_summarize.py:9-15]().
2. **Terminology Extraction**: Calls `ask_gpt()` with `get_summary_prompt` to extract professional terms and names [core/_4_1_summarize.py:50-62]().
3. **Custom Terms Integration**: Merges terms from a user-provided `custom_terms.xlsx` file into the LLM's findings [core/_4_1_summarize.py:35-49](), [core/_4_1_summarize.py:63]().
4. **Context Injection**: These extracted terms and the video theme are then injected into every subsequent translation prompt via `search_things_to_note_in_prompt()` to maintain translation quality [core/_4_1_summarize.py:17-31]().

Sources: [core/_4_1_summarize.py:9-68](), [core/_4_2_translate.py:42-46]()

## Summary of LLM Integration Utilities

| Feature | Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Request Entry** | `ask_gpt()` | OpenAI client wrapper with caching and repair [core/utils/ask_gpt.py:44]() |
| **Retry Logic** | `@except_handler` | Exponential backoff decorator [core/utils/decorator.py:10]() |
| **JSON Repair** | `json_repair` | Fixes malformed LLM JSON strings [core/utils/ask_gpt.py:75]() |
| **Parallelism** | `ThreadPoolExecutor` | Concurrent chunk translation [core/_4_2_translate.py:64]() |
| **Idempotency** | `@check_file_exists` | Skips steps if output file already exists [core/utils/decorator.py:34]() |
| **Caching** | `_save_cache()` | Thread-safe JSON logging in `output/gpt_log` [core/utils/ask_gpt.py:17]() |
| **Length Calculation** | `calc_len()` | Weighted character count for CJK vs Latin [core/_5_split_sub.py:16-31]() |

Sources: [core/utils/ask_gpt.py](), [core/utils/decorator.py](), [core/_4_2_translate.py](), [core/_5_split_sub.py]()

---

# Page: Subtitle Generation and Formatting

# Subtitle Generation and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_12_dub_to_vid.py](core/_12_dub_to_vid.py)
- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/_6_gen_sub.py](core/_6_gen_sub.py)
- [core/_7_sub_into_vid.py](core/_7_sub_into_vid.py)
- [core/prompts.py](core/prompts.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)

</details>



## Purpose and Scope

This document details the subtitle generation and formatting system in VideoLingo. It covers the splitting of subtitles for readability, timeline alignment between transcribed text and translations, and the final merging of subtitles into video files. The system ensures "Netflix-quality" standards by balancing character length, display duration, and visual formatting.

## Subtitle Splitting and CJK Weighting

Before generation, subtitles are analyzed for length. If a translation or source line exceeds the maximum allowed length, it is split into multiple parts using LLM-based semantic splitting.

### Character Length Calculation
VideoLingo uses a weighted calculation in `calc_len` to account for the visual density of different scripts. CJK (Chinese, Japanese, Korean) characters are given higher weights because they occupy more visual space per character compared to Latin scripts.

| Character Type | Weight | Range/Condition |
| :--- | :--- | :--- |
| Chinese and Japanese | 1.75 | `0x4E00-0x9FFF`, `0x3040-0x30FF` |
| Korean | 1.5 | `0xAC00-0xD7A3`, `0x1100-0x11FF` |
| Thai | 1.0 | `0x0E00-0x0E7F` |
| Full-width symbols | 1.75 | `0xFF01-0xFF5E` |
| English and half-width symbols | 1.0 | Default |

Sources: [core/_5_split_sub.py:16-31]()

### Semantic Splitting Logic
The `split_for_sub_main` function orchestrates the splitting process. It attempts to split lines up to 3 times to meet length requirements defined in `config.yaml` (`max_length` and `target_multiplier`). It uses `split_sentence` to determine natural break points via LLM and `align_subs` to ensure the translation is split at the same semantic point as the source.

Sources: [core/_5_split_sub.py:96-129](), [core/_5_split_sub.py:61-94](), [core/_5_split_sub.py:33-59]()

## Timestamp Alignment Process

The alignment system synchronizes word-level timestamps from WhisperX with sentence-level translations. This ensures that subtitles appear precisely when the words are spoken.

### Alignment Workflow
The `get_sentence_timestamps` function builds a position mapping from the raw transcript and matches the cleaned sentences against it using a sliding window approach.

```mermaid
graph TD
    subgraph "Code Entity: _6_gen_sub.py"
        A["get_sentence_timestamps()"] --> B["remove_punctuation()"]
        B --> C["Build full_words_str & position_to_word_idx"]
        C --> D["Sliding Window Match (clean_sentence)"]
        D --> E["Extract start/end_word_idx"]
        F["align_timestamp()"] --> A
        F --> G["convert_to_srt_format()"]
    end
    
    subgraph "Natural Language Space"
        H["Cleaned Sentences (_5_split_sub.xlsx)"]
        I["Word-level Transcripts (_2_cleaned_chunks.xlsx)"]
    end

    H --> F
    I --> F
```

Sources: [core/_6_gen_sub.py:59-101](), [core/_6_gen_sub.py:103-141]()

### Gap Removal and Polishing
To improve visual flow, `align_timestamp` removes small gaps (less than 1 second) between consecutive subtitles by extending the end time of the preceding subtitle to the start time of the next. It also strips punctuation like `，` and `。` for display purposes.

Sources: [core/_6_gen_sub.py:118-128]()

## SRT Generation and Output Formats

The system generates several SRT configurations in the `output/` and `output/audio/` directories to support different viewing and processing modes.

| Filename | Content | Source Column |
| :--- | :--- | :--- |
| `src.srt` | Source language only | `Source` |
| `trans.srt` | Translation only | `Translation` |
| `src_trans.srt` | Bilingual (Source on top) | `Source`, `Translation` |
| `trans_src.srt` | Bilingual (Translation on top) | `Translation`, `Source` |
| `src_subs_for_audio.srt` | Source for TTS alignment | `Source` |
| `trans_subs_for_audio.srt`| Translation for TTS alignment | `Translation` |

Sources: [core/_6_gen_sub.py:11-21](), [core/_6_gen_sub.py:131-141](), [core/_6_gen_sub.py:160-163]()

## Burning Subtitles into Video

The final stage uses FFmpeg to hardcode (burn) subtitles into the video stream. This is handled by `_7_sub_into_vid.py` for standard translation and `_12_dub_to_vid.py` for dubbed versions.

### Visual Styling
Subtitles are styled using FFmpeg's `subtitles` filter with specific `force_style` parameters:
- **Source Subtitles**: White text (`&HFFFFFF`) with a black outline, Arial font (or Noto Sans CJK on Linux).
- **Translated Subtitles**: Cyan text (`&H00FFFF`) with a semi-transparent background box (`&H33000000`) and a vertical margin of 27 to prevent overlap with the source line.

### Hardware Acceleration
The system checks for NVIDIA GPU availability via `check_gpu_available` and uses the `h264_nvenc` encoder if `ffmpeg_gpu` is enabled in the configuration.

```mermaid
graph LR
    subgraph "Video Processing Space"
        V["Input Video"] --> F["FFmpeg Filter Complex"]
        S1["src.srt"] --> F
        S2["trans.srt"] --> F
        F --> VO["output_sub.mp4"]
    end

    subgraph "Code Entity: _7_sub_into_vid.py"
        C["merge_subtitles_to_video()"]
        G["check_gpu_available()"]
        ST["force_style config"]
    end

    C --> F
    G -.-> F
    ST --> F
```

Sources: [core/_7_sub_into_vid.py:43-92](), [core/_7_sub_into_vid.py:8-30](), [core/_12_dub_to_vid.py:60-84]()

## Subtitle Trimming for Dubbing
During the translation phase, if a translated sentence is significantly longer than its spoken duration, the LLM uses a specific "trim" prompt to shorten the text. This ensures the text-to-speech (TTS) output fits within the original timing constraints.

Sources: [core/prompts.py:253-273]()

---

# Page: Audio Dubbing System

# Audio Dubbing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_10_gen_audio.py](core/_10_gen_audio.py)
- [core/_11_merge_audio.py](core/_11_merge_audio.py)
- [core/tts_backend/tts_main.py](core/tts_backend/tts_main.py)

</details>



The Audio Dubbing System in VideoLingo transforms translated text into synthesized speech that matches the original video's pacing and style. This system handles the entire lifecycle of a voiceover, from preparing synthesis tasks to final video muxing.

For information about subtitle generation and formatting without audio, see [Subtitle Generation and Formatting](#7).

## Overview

The Audio Dubbing System takes translated text segments, converts them to speech using configurable TTS engines, adjusts their timing to match the original video's pacing, and merges them into a complete dubbed audio track.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TRANS_SRT["output/trans.srt"]
        CLEAN_TXT["Cleaned Text"]
    end

    subgraph "Code Entity Space"
        GEN_TASK["_8_1_audio_task.py: gen_audio_task_main()"]
        TTS_MAIN["tts_main.py: tts_main()"]
        GEN_AUDIO["_10_gen_audio.py: generate_tts_audio()"]
        MERGE_AUDIO["_11_merge_audio.py: merge_full_audio()"]
    end

    subgraph "Audio Artifacts"
        AUDIO_TMP["output/audio/tmp/*.wav"]
        AUDIO_SEGS["output/audio/segments/*.wav"]
        DUB_MP3["output/dub.mp3"]
    end

    TRANS_SRT --> GEN_TASK
    GEN_TASK --> CLEAN_TXT
    CLEAN_TXT --> TTS_MAIN
    TTS_MAIN --> GEN_AUDIO
    GEN_AUDIO --> AUDIO_TMP
    AUDIO_TMP --> MERGE_AUDIO
    MERGE_AUDIO --> AUDIO_SEGS
    MERGE_AUDIO --> DUB_MP3
```

Sources: [core/tts_backend/tts_main.py:25-33](), [core/_10_gen_audio.py:76-123](), [core/_11_merge_audio.py:100-130]()

## Audio Task Preparation

Before synthesis, the system prepares a structured task list in `_8_1_audio_task.xlsx`. This involves parsing the translated SRT and ensuring each segment meets requirements for natural speech.

1.  **Text Cleaning**: The `clean_text_for_tts` function removes problematic characters like `&`, `®`, and `™` [core/tts_backend/tts_main.py:18-23]().
2.  **Short Text Handling**: If text is empty or a single character, the system generates 100ms of silence to avoid TTS engine bugs [core/tts_backend/tts_main.py:27-33]().
3.  **Duration Constraints**: The system calculates the gap between sentences and total available duration to determine if speed adjustment is necessary [core/_10_gen_audio.py:125-146]().

Sources: [core/tts_backend/tts_main.py:18-33](), [core/_10_gen_audio.py:125-147]()

## TTS Methods and Configuration

VideoLingo supports a wide array of TTS backends, dispatched through a central logic in `tts_main.py`. The system includes a retry mechanism that can even ask an LLM to "correct" text if synthesis fails repeatedly [core/tts_backend/tts_main.py:43-48]().

For detailed configuration of each backend, see [TTS Methods and Configuration](#8.1).

### Dispatch Logic
The `tts_main` function routes requests based on the `tts_method` key in the configuration [core/tts_backend/tts_main.py:40-66]().

| Backend | Function Name | File Reference |
| :--- | :--- | :--- |
| **OpenAI** | `openai_tts` | [core/tts_backend/openai_tts.py]() |
| **Azure** | `azure_tts` | [core/tts_backend/azure_tts.py]() |
| **Fish TTS** | `fish_tts` | [core/tts_backend/fish_tts.py]() |
| **SiliconFlow Fish** | `siliconflow_fish_tts_for_videolingo` | [core/tts_backend/sf_fishtts.py]() |
| **SiliconFlow CosyVoice2** | `cosyvoice_tts_for_videolingo` | [core/tts_backend/sf_cosyvoice2.py]() |
| **Edge TTS** | `edge_tts` | [core/tts_backend/edge_tts.py]() |
| **GPT-SoVITS** | `gpt_sovits_tts_for_videolingo` | [core/tts_backend/gpt_sovits_tts.py]() |
| **302.ai F5TTS** | `f5_tts_for_videolingo` | [core/tts_backend/_302_f5tts.py]() |
| **Custom** | `custom_tts` | [core/tts_backend/custom_tts.py]() |

Sources: [core/tts_backend/tts_main.py:49-66]()

## Audio Processing and Merging

Once individual audio chunks are synthesized, they are processed to fit the video's timeline. This involves speed adjustment and final merging. For details, see [Audio Processing and Merging](#8.2).

### Speed Adjustment
If synthesized audio is too long for its time slot, `adjust_audio_speed` uses FFmpeg's `atempo` filter to speed up the clip [core/_10_gen_audio.py:30-38](). It includes logic to trim minor duration overflows (up to 0.1s) for short clips [core/_10_gen_audio.py:48-53]().

### Merging and Final Integration
1.  **Segment Merging**: `merge_audio_segments` iterates through the task list, adding calculated silence between segments based on `new_sub_times` [core/_11_merge_audio.py:54-84]().
2.  **Audio Normalization**: The final merged track is exported as a mono MP3 at 16kHz and 64kbps [core/_11_merge_audio.py:126-127]().
3.  **Video Muxing**: The final step, `_12_dub_to_vid.py`, combines this audio with the original video stream.

```mermaid
graph LR
    subgraph "Merging Pipeline"
        direction LR
        SEG["Segments (.wav)"] --> PROC["process_audio_segment()"]
        PROC --> SILENCE["Add Silence Gaps"]
        SILENCE --> MERGE["merge_audio_segments()"]
        MERGE --> EXPORT["Export dub.mp3"]
    end

    subgraph "Entities"
        P_SEG["_11_merge_audio.py: process_audio_segment"]
        M_SEG["_11_merge_audio.py: merge_audio_segments"]
        D_VOCAL["DUB_VOCAL_FILE (output/dub.mp3)"]
    end

    PROC --- P_SEG
    MERGE --- M_SEG
    EXPORT --- D_VOCAL
```

Sources: [core/_10_gen_audio.py:30-63](), [core/_11_merge_audio.py:54-129]()

## Reference Audio Extraction
For voice-cloning backends (like GPT-SoVITS or F5TTS), the system extracts reference audio from the original video to maintain vocal consistency. This is handled by `_9_refer_audio.py`, which isolates clean vocal samples from the source.

Sources: [core/_9_refer_audio.py]()

---

# Page: TTS Methods and Configuration

# TTS Methods and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/tts_backend/_302_f5tts.py](core/tts_backend/_302_f5tts.py)
- [core/tts_backend/azure_tts.py](core/tts_backend/azure_tts.py)
- [core/tts_backend/custom_tts.py](core/tts_backend/custom_tts.py)
- [core/tts_backend/edge_tts.py](core/tts_backend/edge_tts.py)
- [core/tts_backend/estimate_duration.py](core/tts_backend/estimate_duration.py)
- [core/tts_backend/fish_tts.py](core/tts_backend/fish_tts.py)
- [core/tts_backend/gpt_sovits_tts.py](core/tts_backend/gpt_sovits_tts.py)
- [core/tts_backend/openai_tts.py](core/tts_backend/openai_tts.py)
- [core/tts_backend/sf_cosyvoice2.py](core/tts_backend/sf_cosyvoice2.py)
- [core/tts_backend/sf_fishtts.py](core/tts_backend/sf_fishtts.py)
- [core/tts_backend/tts_main.py](core/tts_backend/tts_main.py)

</details>



This document provides a comprehensive guide to the Text-to-Speech (TTS) methods and configuration options available in VideoLingo. It covers the various TTS engines supported by the system, their configuration parameters, and how they integrate with the overall dubbing pipeline.

## 1. TTS System Overview

VideoLingo supports multiple TTS engines to accommodate different use cases, quality requirements, and language needs. The system is designed with a unified interface that abstracts the implementation details of each TTS method, allowing for easy switching between engines through configuration settings.

### TTS Data Flow and Code Entity Mapping
The following diagram maps the high-level TTS process to the specific code entities responsible for execution.

```mermaid
flowchart TD
    subgraph "Interface & Preprocessing"
        main["tts_main.py: tts_main()"]
        clean["tts_main.py: clean_text_for_tts()"]
        estimate["estimate_duration.py: estimate_duration()"]
    end
    
    subgraph "Backend Dispatcher"
        main -->|"TTS_METHOD"| dispatch{Select Backend}
    end
    
    subgraph "TTS Backend Implementations"
        dispatch -->|"sf_fish_tts"| sf_fish["sf_fishtts.py: siliconflow_fish_tts_for_videolingo()"]
        dispatch -->|"openai_tts"| openai["openai_tts.py: openai_tts()"]
        dispatch -->|"azure_tts"| azure["azure_tts.py: azure_tts()"]
        dispatch -->|"fish_tts"| fish["fish_tts.py: fish_tts()"]
        dispatch -->|"edge_tts"| edge["edge_tts.py: edge_tts()"]
        dispatch -->|"gpt_sovits"| sovits["gpt_sovits_tts.py: gpt_sovits_tts_for_videolingo()"]
        dispatch -->|"sf_cosyvoice2"| cosy["sf_cosyvoice2.py: cosyvoice_tts_for_videolingo()"]
        dispatch -->|"f5tts"| f5["_302_f5tts.py: f5_tts_for_videolingo()"]
        dispatch -->|"custom_tts"| custom["custom_tts.py: custom_tts()"]
    end

    subgraph "Post-Processing"
        sf_fish & openai & azure & fish & edge & sovits & cosy & f5 & custom --> validate["tts_main.py: check duration > 0"]
    end

    main -.-> clean
    main -.-> estimate
```
Sources: [core/tts_backend/tts_main.py:25-67](), [core/tts_backend/estimate_duration.py:109-112]()

## 2. Supported TTS Methods

VideoLingo provides several TTS engines that can be categorized into cloud-based and local processing methods.

### 2.1 Cloud-Based TTS Methods

| Method | Description | Implementation File | Key Features |
|--------|-------------|---------------------|--------------|
| **SiliconFlow FishTTS** | High-quality TTS with voice cloning | `sf_fishtts.py` | Preset, custom, and dynamic cloning modes. |
| **OpenAI TTS** | OpenAI's TTS-1 API via 302.ai | `openai_tts.py` | 6 standard voices (alloy, echo, etc.). |
| **Azure TTS** | Microsoft Azure Neural TTS | `azure_tts.py` | SSML support for fine-grained control. |
| **Fish TTS** | 302.ai Fish Audio implementation | `fish_tts.py` | Character-based reference IDs. |
| **SiliconFlow CosyVoice2** | Advanced voice cloning | `sf_cosyvoice2.py` | Uses reference audio encoded in Base64. |
| **302.ai F5TTS** | High-fidelity cloning | `_302_f5tts.py` | Dynamic reference audio selection from source. |

Sources: [core/tts_backend/sf_fishtts.py:23-43](), [core/tts_backend/openai_tts.py:11-19](), [core/tts_backend/_302_f5tts.py:120-135](), [core/tts_backend/azure_tts.py:4-21](), [core/tts_backend/fish_tts.py:6-37](), [core/tts_backend/sf_cosyvoice2.py:13-48]()

### 2.2 Local & Specialized TTS Methods

| Method | Description | Implementation File | Key Features |
|--------|-------------|---------------------|--------------|
| **Edge TTS** | Microsoft Edge browser's engine | `edge_tts.py` | Free, high-quality neural voices via CLI. |
| **GPT-SoVITS** | Local powerful voice cloning | `gpt_sovits_tts.py` | Supports local server management and multiple reference modes. |
| **Custom TTS** | Developer interface | `custom_tts.py` | Placeholder for user-defined logic. |

Sources: [core/tts_backend/edge_tts.py:15-26](), [core/tts_backend/gpt_sovits_tts.py:56-102](), [core/tts_backend/custom_tts.py:3-30]()

## 3. Core Logic Components

### 3.1 Text Preprocessing and Cleaning
Before synthesis, text is passed through `clean_text_for_tts` to remove symbols like `&`, `®`, `™`, and `©` which can cause synthesis glitches [core/tts_backend/tts_main.py:18-23](). If the text is empty or contains only a single character (prone to bugs in many TTS engines), the system generates a 100ms silent WAV file instead [core/tts_backend/tts_main.py:26-33]().

### 3.2 Duration Estimation
The `estimate_duration.py` module provides the `AdvancedSyllableEstimator` class. It predicts audio duration based on language-specific syllable counts:
- **English**: Uses `syllables` library and G2P [core/tts_backend/estimate_duration.py:49-57]().
- **Chinese**: Uses `pypinyin` to count characters [core/tts_backend/estimate_duration.py:35-37]().
- **Japanese**: Handles kana and kanji with regex [core/tts_backend/estimate_duration.py:38-41]().
- **Mixed Text**: Splits text into segments to handle multi-lingual sentences accurately [core/tts_backend/estimate_duration.py:64-104]().

Sources: [core/tts_backend/estimate_duration.py:7-22]()

### 3.3 GPT-SoVITS Integration
The GPT-SoVITS backend includes a `start_gpt_sovits_server()` function that automatically checks if the local server (port 9880) is running and attempts to launch it if not (on Windows) [core/tts_backend/gpt_sovits_tts.py:125-161](). It supports three `REFER_MODE` options:
1. **Mode 1**: Use a fixed reference audio from the character's config [core/tts_backend/gpt_sovits_tts.py:68-86]().
2. **Mode 2**: Use the first segment of the current video as reference [core/tts_backend/gpt_sovits_tts.py:87-91]().
3. **Mode 3**: Use the specific corresponding original segment as reference for each line [core/tts_backend/gpt_sovits_tts.py:89-91]().

Sources: [core/tts_backend/gpt_sovits_tts.py:56-108]()

### 3.4 F5TTS Reference Selection
The `_302_f5tts.py` module implements a dynamic reference selection logic in `_get_ref_audio()`. It iterates through the `task_df` to find a sequence of audio segments that total between 8 and 14.5 seconds to create a high-quality reference for the cloning model [core/tts_backend/_302_f5tts.py:78-118](). The reference is then uploaded to 302.ai via `upload_file_to_302` and the URL is cached for reuse [core/tts_backend/_302_f5tts.py:124-128]().

## 4. Configuration and UI

The TTS settings are managed in the configuration system. Users can select the `tts_method` and configure method-specific parameters like API keys and voice IDs.

### Configuration Hierarchy
```mermaid
graph TD
    Config["config.yaml"] -->|Load| Utils["core/utils.py: load_key()"]
    Utils -->|Dispatch| Main["tts_main.py: tts_main()"]
    Main -->|Backend| Backends["core/tts_backend/*.py"]
```
Sources: [core/tts_backend/tts_main.py:40-41](), [core/tts_backend/openai_tts.py:12-13](), [core/tts_backend/azure_tts.py:7-8]()

## 5. Error Handling and Retries

The `tts_main` function implements a robust retry loop (default 3 attempts):
1. **Initial Attempts**: Calls the selected backend.
2. **Final Attempt**: If previous attempts fail, it uses `ask_gpt` with `get_correct_text_prompt` to rephrase/correct the text, as synthesis failures are often caused by specific character combinations [core/tts_backend/tts_main.py:45-48]().
3. **Validation**: After generation, it checks the file duration using `get_audio_duration`. If 0, it deletes the file and retries [core/tts_backend/tts_main.py:69-81]().

Sources: [core/tts_backend/tts_main.py:42-85]()

---

# Page: Audio Processing and Merging

# Audio Processing and Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_10_gen_audio.py](core/_10_gen_audio.py)
- [core/_11_merge_audio.py](core/_11_merge_audio.py)
- [core/_12_dub_to_vid.py](core/_12_dub_to_vid.py)
- [core/_7_sub_into_vid.py](core/_7_sub_into_vid.py)
- [core/_8_1_audio_task.py](core/_8_1_audio_task.py)
- [core/_8_2_dub_chunks.py](core/_8_2_dub_chunks.py)
- [core/_9_refer_audio.py](core/_9_refer_audio.py)

</details>



This document provides a detailed explanation of the audio processing and merging system in VideoLingo. It covers how text-to-speech (TTS) audio is generated, processed, speed-adjusted, and merged to create the final dubbed video.

## 1. Overview of Audio Processing Pipeline

The audio processing and merging pipeline in VideoLingo transforms translated text into properly timed audio that matches the original video's timing constraints. This process occurs after text translation and subtitle generation, forming the final steps in the video dubbing workflow.

### Audio Pipeline Flow
The following diagram bridges the high-level stages to the specific code entities responsible for each step.

```mermaid
flowchart TB
    subgraph "Audio Processing Pipeline"
        direction TB
        step1["_8_1_audio_task.py: gen_audio_task_main()"]
        step2["_8_2_dub_chunks.py: gen_dub_chunks()"]
        step3["_9_refer_audio.py: extract_refer_audio_main()"]
        step4["_10_gen_audio.py: generate_tts_audio()"]
        step5["_11_merge_audio.py: merge_full_audio()"]
        step6["_12_dub_to_vid.py: merge_video_audio()"]
        
        step1 --> step2
        step2 --> step3
        step3 --> step4
        step4 --> step5
        step5 --> step6
    end
    
    srtFiles[("trans_subs_for_audio.srt\nsrc_subs_for_audio.srt")] --> step1
    audioTaskExcel[("8_1_audio_task.xlsx")] --> step2
    dubChunksExcel[("8_2_dub_chunks.xlsx")] --> step4
    referenceAudio[("output/audio/refers/*.wav")] --> step4
    ttsOutput[("output/audio/segs/*.wav")] --> step5
    mergedAudio[("output/dub.mp3")] --> step6
    dubSrt[("output/dub.srt")] --> step6
    finalVideo[("output/output_dub.mp4")]
    step6 --> finalVideo
```

Sources: [core/_8_1_audio_task.py:136-141](), [core/_8_2_dub_chunks.py:132-134](), [core/_9_refer_audio.py:26-53](), [core/_10_gen_audio.py:76-123](), [core/_11_merge_audio.py:100-130](), [core/_12_dub_to_vid.py:31-90]()

## 2. Audio Task Generation and Pre-processing

The initial phase involves processing the translated subtitles to create a structured task list for audio generation, including duration checks and potential text trimming.

### 2.1 `gen_audio_task_main` and `process_srt`

The `gen_audio_task_main()` function orchestrates the creation of the audio task list. It calls `process_srt()` to parse the `trans_subs_for_audio.srt` and `src_subs_for_audio.srt` files [core/_8_1_audio_task.py:136-140](). This function extracts subtitle blocks, calculates their durations, and performs initial text cleaning by removing content within parentheses and specific characters like hyphens [core/_8_1_audio_task.py:84-90]().

A key step in `process_srt()` is handling short subtitle durations. If a subtitle's duration is less than `MIN_SUB_DUR` (configured via `min_subtitle_duration`), it attempts to merge it with the next subtitle or extend its duration to ensure each audio segment has a minimum playable length [core/_8_1_audio_task.py:103-124]().

### 2.2 `check_len_then_trim`

The `check_len_then_trim()` function ensures that the estimated speaking duration of a subtitle text does not exceed its allocated time. It uses `init_estimator()` and `estimate_duration()` to predict how long it will take to speak the text [core/_8_1_audio_task.py:18-23](). If the estimated duration (adjusted by `speed_factor['max']`) exceeds the actual subtitle duration, the function attempts to shorten the text using an LLM call via `get_subtitle_trim_prompt()` [core/_8_1_audio_task.py:27-37]().

Sources: [core/_8_1_audio_task.py:18-44](), [core/_8_1_audio_task.py:52-133]()

## 3. Dub Chunk Generation and Speed Analysis

This stage analyzes the timing of subtitles to determine optimal "dub chunks" for TTS generation, considering speaking speed and gaps.

### 3.1 `gen_dub_chunks` and `analyze_subtitle_timing_and_speed`

The `gen_dub_chunks()` function initiates the process of creating dubbing chunks. It loads the `8_1_audio_task.xlsx` DataFrame and then calls `analyze_subtitle_timing_and_speed()` [core/_8_2_dub_chunks.py:132-137]().

`analyze_subtitle_timing_and_speed()` calculates critical metrics for each subtitle:
- **`gap`**: The time difference between the end of the current subtitle and the start of the next [core/_8_2_dub_chunks.py:66-71]().
- **`tolerance`**: A portion of the `gap` that can be used for speed adjustment, capped by a configurable `TOLERANCE` value [core/_8_2_dub_chunks.py:77]().
- **`est_dur`**: The estimated speaking duration of the subtitle text [core/_8_2_dub_chunks.py:79]().
- **`if_too_fast`**: A flag (0, 1, 2, or -1) indicating if the estimated duration exceeds the `tol_dur`, considering the `speed_factor.accept` threshold [core/_8_2_dub_chunks.py:82-98]().

### 3.2 `process_cutoffs` and `merge_rows`

The `process_cutoffs()` function determines where to split the subtitles into "dub chunks" by setting a `cut_off` flag. Initially, `cut_off` is set to 1 if the `gap` is greater than the `TOLERANCE` [core/_8_2_dub_chunks.py:103-104]().

If a line is "fast" (`if_too_fast > 0`), `merge_rows()` is called to attempt merging it with subsequent lines to create a larger chunk where the combined `est_dur` fits within the combined `tol_dur` [core/_8_2_dub_chunks.py:127-128](). `merge_rows()` tries to merge up to `MAX_MERGE_COUNT` (default 5) rows, stopping if the combined chunk's speed becomes acceptable [core/_8_2_dub_chunks.py:26-56]().

Sources: [core/_8_2_dub_chunks.py:12-56](), [core/_8_2_dub_chunks.py:58-99](), [core/_8_2_dub_chunks.py:101-130]()

## 4. TTS Audio Generation and Speed Adjustment

Once chunks are defined, the system generates the actual audio files.

### 4.1 `generate_tts_audio` and `adjust_audio_speed`

In `_10_gen_audio.py`, `generate_tts_audio()` iterates through the task list. It uses a `ThreadPoolExecutor` for parallel generation (unless using `gpt_sovits`, which defaults to sequential processing) [core/_10_gen_audio.py:96-105]().

If the generated audio's duration does not match the target video segment duration, `adjust_audio_speed()` is called. It uses FFmpeg's `atempo` filter to speed up or slow down the audio [core/_10_gen_audio.py:30-38](). It includes logic to handle edge cases where FFmpeg output duration is slightly abnormal, sometimes trimming the audio to the expected length [core/_10_gen_audio.py:48-53]().

Sources: [core/_10_gen_audio.py:30-63](), [core/_10_gen_audio.py:76-123]()

## 5. Reference Audio Extraction

For TTS models like GPT-SoVITS, reference audio segments are extracted from the original video's vocal track.

### 5.1 `extract_refer_audio_main`

The `extract_refer_audio_main()` function ensures vocal audio has been separated via `demucs_audio()` [core/_9_refer_audio.py:27](). It reads the `8_1_audio_task.xlsx` and the `_VOCAL_AUDIO_FILE`, then iterates through the segments to save individual `.wav` files to `_AUDIO_REFERS_DIR` [core/_9_refer_audio.py:36-49]().

Sources: [core/_9_refer_audio.py:26-53]()

## 6. Final Audio Merging

After individual segments are ready, they are merged into a single track.

### 6.1 `merge_full_audio` and `merge_audio_segments`

The `merge_full_audio()` function orchestrates the merging of segments into `dub.mp3` and creates `dub.srt` [core/_11_merge_audio.py:100-113](). `merge_audio_segments()` appends each segment to an `AudioSegment` object, inserting silence between them based on the calculated gaps [core/_11_merge_audio.py:54-84](). Each segment is processed with MP3 compression during the merge to manage file size [core/_11_merge_audio.py:38-52]().

Sources: [core/_11_merge_audio.py:38-84](), [core/_11_merge_audio.py:100-130]()

## 7. Final Video Muxing

The final step combines video, background audio, and dubbed audio.

### 7.1 `merge_video_audio`

The `merge_video_audio()` function in `_12_dub_to_vid.py` performs the final muxing:
1. **Normalization**: Normalizes the `DUB_AUDIO` volume [core/_12_dub_to_vid.py:54-56]().
2. **FFmpeg Muxing**: Builds a complex filter to scale the video, burn in the `DUB_SUB_FILE` subtitles, and mix the background audio with the dubbed audio using `amix` [core/_12_dub_to_vid.py:65-79]().
3. **GPU Acceleration**: Uses `h264_nvenc` if `ffmpeg_gpu` is enabled in settings [core/_12_dub_to_vid.py:81-83]().

### Data Flow to Code Entities
This diagram maps the data artifacts to the functions that consume or produce them.

```mermaid
graph LR
    subgraph "Data Artifacts"
        SRT["SRT Files"]
        TaskExcel["8_1_audio_task.xlsx"]
        ChunkExcel["8_2_dub_chunks.xlsx"]
        VocalWav["vocal.wav"]
        SegWavs["audio_segs/*.wav"]
        DubMp3["dub.mp3"]
    end

    subgraph "Code Entities"
        P_SRT["process_srt()"]
        G_CH["gen_dub_chunks()"]
        E_REF["extract_refer_audio_main()"]
        G_TTS["generate_tts_audio()"]
        M_AUD["merge_full_audio()"]
        M_VID["merge_video_audio()"]
    end

    SRT --> P_SRT
    P_SRT --> TaskExcel
    TaskExcel --> G_CH
    TaskExcel --> E_REF
    VocalWav --> E_REF
    G_CH --> ChunkExcel
    ChunkExcel --> G_TTS
    G_TTS --> SegWavs
    SegWavs --> M_AUD
    M_AUD --> DubMp3
    DubMp3 --> M_VID
```

Sources: [core/_8_1_audio_task.py:136-140](), [core/_8_2_dub_chunks.py:132-141](), [core/_9_refer_audio.py:36-37](), [core/_10_gen_audio.py:76-78](), [core/_11_merge_audio.py:100-111](), [core/_12_dub_to_vid.py:31-73]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)

</details>



This document provides detailed information about VideoLingo's configuration system, covering all available settings that control the system's behavior. It explains both user-facing configuration options and advanced settings that can only be modified manually in the configuration file.

For basic setup information, see [Configuration Setup](#2.3). For detailed API-specific parameters, see [API Configurations](#9.1).

## Configuration System Overview

VideoLingo uses a YAML-based configuration system to manage all aspects of the application. The configuration system encompasses:

1.  A central `config.yaml` file that stores all settings [config.yaml:1-181]().
2.  A Streamlit-based UI for modifying common settings [st_components/sidebar_setting.py:16-154]().
3.  Utility functions for reading and updating configuration values.

### Configuration Data Flow

The following diagram illustrates how configuration flows from the user interface to the core processing modules.

**Diagram: Configuration Management Architecture**
```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFile["config.yaml\n(Configuration Storage)"]
        ConfigUI["sidebar_setting.py\n(UI Configuration Panel)"]
        ConfigUtils["config_utils.py\n(Configuration Access Layer)"]
    end

    User["User"] -- "Modifies Settings" --> ConfigUI
    ConfigUI -- "update_key()" --> ConfigUtils
    ConfigUtils -- "Reads/Writes" --> ConfigFile
    
    subgraph "System Components"
        VideoProc["_1_ytdlp.py\n_2_extract_audio.py"]
        Transcription["whisperX_local.py\nwhisperX_api.py"]
        TranslationSys["ask_gpt.py\n_4_2_translate_all.py"]
        DubbingEngine["tts_main.py\n_8_1_audio_task.py"]
    end
    
    ConfigFile -- "ytb_resolution" --> VideoProc
    ConfigFile -- "whisper.model" --> Transcription
    ConfigFile -- "api.model" --> TranslationSys
    ConfigFile -- "tts_method" --> DubbingEngine
```
Sources: [config.yaml:1-181](), [st_components/sidebar_setting.py:16-154]().

## Configuration File Structure

The `config.yaml` file is organized into several logical sections:

1.  **Basic Settings**: Core parameters like `display_language`, `target_language`, and `demucs` [config.yaml:10-25]().
2.  **API Settings**: Connection details for LLMs and Whisper services [config.yaml:13-38]().
3.  **Advanced Settings**: Parameters for ffmpeg GPU acceleration, subtitle constraints, and translation logic [config.yaml:43-70]().
4.  **Dubbing Settings**: Exhaustive configuration for multiple TTS providers including SiliconFlow, OpenAI, Azure, and FishTTS [config.yaml:73-131]().
5.  **Additional Settings**: System paths, file format allow-lists, and NLP model mappings [config.yaml:137-181]().

**Diagram: config.yaml Entity Mapping**
```mermaid
classDiagram
    class ConfigYAML {
        +String display_language
        +String target_language
        +Boolean demucs
        +Boolean burn_subtitles
    }
    
    ConfigYAML --> api
    ConfigYAML --> whisper
    ConfigYAML --> subtitle
    ConfigYAML --> speed_factor
    ConfigYAML --> tts_backends
    
    class api {
        +String key
        +String base_url
        +String model
        +Int max_workers
    }
    
    class whisper {
        +String model
        +String runtime
        +String language
    }
    
    class subtitle {
        +Int max_length
        +Float target_multiplier
    }

    class speed_factor {
        +Float min
        +Float accept
        +Float max
    }

    class tts_backends {
        +sf_fish_tts
        +sf_cosyvoice2
        +azure_tts
        +openai_tts
        +edge_tts
    }
```
Sources: [config.yaml:10-131]().

## Core Configuration Sections

### LLM and Translation
The `api` section controls the primary intelligence of the system.
- `max_workers`: Controls parallelization of translation tasks; set to 1 for local LLMs [config.yaml:18-19]().
- `reflect_translate`: Enables the three-step "Translate-Reflect-Adapt" workflow [config.yaml:67]().
- `summary_length`: Limits context for video summarization, recommended 2k for local LLMs [config.yaml:60-61]().
- `pause_before_translate`: Allows manual adjustment of extracted terminology before the translation phase [config.yaml:70]().

For details on configuring specific LLM providers, see [API Configurations](#9.1).

### Transcription (Whisper)
Controls how audio is converted to text.
- `runtime`: Supports `local`, `cloud` (302.ai), or `elevenlabs` [config.yaml:34]().
- `model`: Options include `large-v3` or `large-v3-turbo` [config.yaml:29]().
- `demucs`: If `true`, runs vocal separation before transcription to improve accuracy [config.yaml:25]().

### Subtitle and NLP Constraints
These settings fine-tune the visual output and segmentation logic.
- `max_split_length`: Maximum words for the initial NLP cut (recommended 18-22) [config.yaml:64]().
- `max_length`: Maximum character length per subtitle line [config.yaml:56]().
- `target_multiplier`: Adjusts reference length for translated subtitles which are often longer than source [config.yaml:58]().
- `spacy_model_map`: Maps language codes to specific spaCy models [config.yaml:159-167]().

### Dubbing and Audio
Governs the synthesis and synchronization of the translated audio.
- `tts_method`: Dispatches the synthesis task to backends like `sf_fish_tts`, `azure_tts`, or `edge_tts` [config.yaml:74]().
- `speed_factor`: Defines the range of audio time-stretching (`min`, `accept`, `max`) to fit subtitle durations [config.yaml:123-126]().
- `min_subtitle_duration`: Forcibly extends short segments (default 2.5s) for better readability/dubbing [config.yaml:129]().
- `tolerance`: Allowed extension time (default 1.5s) to the next subtitle to avoid overlap [config.yaml:131]().

For details on configuring TTS backends, see [API Configurations](#9.1).

## Technical Implementation

The configuration is managed by `config_utils.py` and rendered in the UI via `sidebar_setting.py`.

- **Reading/Writing**: The UI uses `load_key()` to fetch values and `update_key()` to persist changes to `config.yaml` [st_components/sidebar_setting.py:10-13]().
- **GPU Acceleration**: The `ffmpeg_gpu` setting (mapped to `h264_nvenc`) is a manual advanced setting that bypasses the UI for safety [config.yaml:45]().
- **Format Support**: `allowed_video_formats` and `allowed_audio_formats` define the system's file ingestion capabilities [config.yaml:143-157]().
- **Language Support**: `language_split_with_space` and `language_split_without_space` determine the tokenization strategy for different scripts [config.yaml:170-181]().

Sources: [config.yaml:45-181](), [st_components/sidebar_setting.py:9-154]().

---
*For a deep dive into API keys, endpoint URLs, and specific TTS model parameters, proceed to the child page:* **[API Configurations](#9.1)**.

---

# Page: API Configurations

# API Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [core/utils/config_utils.py](core/utils/config_utils.py)
- [translations/en.json](translations/en.json)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



This page documents the configuration and setup of various third-party APIs required by VideoLingo. These APIs enable critical functionality including language translation, speech recognition, and text-to-speech synthesis.

## Overview of API Integrations

VideoLingo integrates with multiple external services to perform its core functions. These integrations are primarily managed through the `config.yaml` file and can be modified via the Streamlit sidebar interface.

### System Configuration Architecture

```mermaid
flowchart TD
    subgraph "VideoLingo_API_Management"
        ConfigFile["config.yaml"]
        ConfigUtils["core/utils/config_utils.py"]
        SidebarUI["st_components/sidebar_setting.py"]
        
        SidebarUI <--> |"load_key() / update_key()"| ConfigUtils
        ConfigUtils <--> |"YAML I/O (ruamel.yaml)"| ConfigFile
    end
    
    subgraph "Service_Backends"
        LLM["LLM_APIs\n(Translation/NLP)"]
        ASR["WhisperX_Runtime\n(Transcription)"]
        TTS["TTS_Providers\n(Dubbing)"]
    end
    
    ConfigFile --> LLM
    ConfigFile --> ASR
    ConfigFile --> TTS
    
    LLM --> |"api section"| LLMService["OpenAI-Compatible Providers"]
    ASR --> |"whisper section"| ASRService["Local / 302.ai / ElevenLabs"]
    
    subgraph "TTS_Implementation_Dispatch"
        Azure["azure_tts"]
        OpenAI["openai_tts"]
        Fish["fish_tts / sf_fish_tts"]
        Edge["edge_tts"]
        SoVITS["gpt_sovits"]
        Cosy["sf_cosyvoice2"]
        F5["f5tts (302.ai)"]
    end
    
    TTS --> Azure
    TTS --> OpenAI
    TTS --> Fish
    TTS --> Edge
    TTS --> SoVITS
    TTS --> Cosy
    TTS --> F5
```

Sources: [config.yaml:12-120](), [core/utils/config_utils.py:14-47](), [st_components/sidebar_setting.py:27-154]()

## LLM API Configuration

VideoLingo utilizes Large Language Models for tasks including video summarization, terminology extraction, and the "Faithfulness-Expressiveness" translation workflow.

### Configuration Parameters

| Parameter | Key | Description |
|-----------|-----|-------------|
| API Key | `api.key` | Credentials for the LLM provider [config.yaml:14](). |
| Base URL | `api.base_url` | Endpoint URL. VideoLingo automatically appends `/v1/chat/completions` [config.yaml:15](), [translations/en.json:14](). |
| Model | `api.model` | The model identifier (e.g., `gpt-4o`, `claude-3-5-sonnet`) [config.yaml:16](). |
| JSON Mode | `api.llm_support_json` | Boolean to enable native JSON output if supported by the model [config.yaml:17](). |
| Max Workers | `max_workers` | Thread count for parallel translation. Set to `1` for local LLMs [config.yaml:18-19](). |

### LLM Data Flow and Caching

The `ask_gpt()` function in `core/ask_gpt.py` handles communication with the LLM, implementing response caching to `output/gpt_log/` to prevent redundant API calls and reduce costs.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Prompt["System/User Prompts\n(core/prompts.py)"]
    end

    subgraph "Code Entity Space"
        AskGPT["core/ask_gpt.py\nask_gpt()"]
        Config["config.yaml\napi: section"]
        Cache["output/gpt_log/\n(Response Cache)"]
    end

    Prompt --> AskGPT
    Config -.-> |"API Credentials"| AskGPT
    AskGPT <--> |"Check/Store"| Cache
    AskGPT --> |"HTTPS Request"| ExternalAPI["LLM Provider Endpoint"]
```

Sources: [config.yaml:12-19](), [core/utils/config_utils.py:14-26](), [translations/en.json:10-17]()

## Speech Recognition (ASR) Configuration

The `whisper` section in `config.yaml` configures the WhisperX transcription engine.

### Runtime Options
VideoLingo supports three distinct runtimes for WhisperX [config.yaml:33-34]():
1.  **local**: Runs on the user's hardware. Requires an NVIDIA GPU with >8GB VRAM [translations/en.json:80]().
2.  **cloud**: Uses the **302.ai** unified API gateway. Requires `whisperX_302_api_key` [config.yaml:35-36]().
3.  **elevenlabs**: Experimental integration using ElevenLabs ASR. Requires `elevenlabs_api_key` [config.yaml:37-38]().

### Parameters
-   `whisper.model`: Selects the model size, typically `large-v3` or `large-v3-turbo` [config.yaml:28-29]().
-   `whisper.language`: ISO 639-1 code for transcription (e.g., `en`, `zh`) [config.yaml:30-31]().

Sources: [config.yaml:27-38](), [translations/en.json:79-81]()

## Text-to-Speech (TTS) Configuration

The `tts_method` setting determines the active backend for audio synthesis [config.yaml:73-74]().

### Supported Backends and Configuration

| Backend | config.yaml Section | Description |
|---------|---------------------|-------------|
| **Azure TTS** | `azure_tts` | High-quality neural voices via 302.ai gateway [config.yaml:94-96](). |
| **OpenAI TTS** | `openai_tts` | OpenAI's TTS-1 models via 302.ai gateway [config.yaml:89-91](). |
| **SiliconFlow Fish** | `sf_fish_tts` | SiliconFlow's FishTTS implementation. Supports `preset`, `custom`, and `dynamic` modes [config.yaml:77-86](). |
| **SiliconFlow Cosy** | `sf_cosyvoice2` | SiliconFlow's CosyVoice2 for high-fidelity cloning [config.yaml:107-108](). |
| **Fish TTS** | `fish_tts` | Direct Fish TTS characters via 302.ai [config.yaml:99-104](). |
| **Edge TTS** | `edge_tts` | Free Microsoft Edge TTS (no API key required) [config.yaml:111-112](). |
| **GPT-SoVITS** | `gpt_sovits` | Local self-hosted SoVITS. Requires `character` and `refer_mode` [config.yaml:115-117](). |
| **302.ai F5TTS** | `f5tts` | F5-TTS model hosted on 302.ai gateway [config.yaml:119-120](). |

### SiliconFlow FishTTS Modes
The `sf_fish_tts.mode` allows for different voice cloning strategies [config.yaml:85-86]():
-   **preset**: Uses a static voice defined in `voice` (e.g., `anna`) [config.yaml:81]().
-   **custom**: Uses a specific cloned voice ID.
-   **dynamic**: (Refer_dynamic) Uses segments of the original video audio as reference for each line to maintain emotional consistency [translations/en.json:33]().

### GPT-SoVITS Reference Modes
Configured via `gpt_sovits.refer_mode` [config.yaml:117]():
-   **Mode 1**: Use provided reference audio only.
-   **Mode 2**: Use the first audio segment from the video as a reference.
-   **Mode 3**: Use each corresponding audio segment from the video as a reference for its translation [translations/en.json:40-42]().

Sources: [config.yaml:73-120](), [translations/en.json:27-44]()

## Unified API Gateway (302.ai)

VideoLingo heavily utilizes the **302.ai** gateway for cloud-based WhisperX, Azure TTS, OpenAI TTS, and Fish TTS. This allows users to access multiple high-end models using a single service provider.

```mermaid
flowchart TD
    subgraph "VideoLingo_Config"
        WhisperKey["whisper.whisperX_302_api_key"]
        AzureKey["azure_tts.api_key"]
        OpenAIKey["openai_tts.api_key"]
        FishKey["fish_tts.api_key"]
        F5Key["f5tts.302_api"]
    end

    subgraph "302.ai_Gateway"
        Gateway["api.302.ai"]
    end

    WhisperKey & AzureKey & OpenAIKey & FishKey & F5Key --> Gateway
    Gateway --> |"Dispatch"| RemoteServices["Azure / OpenAI / Fish.audio / WhisperX Cluster"]
```

Sources: [config.yaml:35-36](), [config.yaml:90](), [config.yaml:95](), [config.yaml:100](), [config.yaml:120]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch/OneKeyBatch.bat](batch/OneKeyBatch.bat)
- [batch/OneKeyBatch_uv.bat](batch/OneKeyBatch_uv.bat)
- [batch/README.md](batch/README.md)
- [batch/README.zh.md](batch/README.zh.md)
- [batch/tasks_setting.xlsx](batch/tasks_setting.xlsx)
- [batch/utils/batch_processor.py](batch/utils/batch_processor.py)
- [batch/utils/settings_check.py](batch/utils/settings_check.py)
- [batch/utils/video_processor.py](batch/utils/video_processor.py)

</details>



This document describes the batch processing system in VideoLingo, which allows users to process multiple videos sequentially without manual intervention. Batch processing is particularly useful for translating and dubbing large collections of videos using the same or different configuration settings.

## 1. Overview

VideoLingo's batch processing system provides an automated way to process multiple videos defined in a configuration spreadsheet. Each video can have its own source and target language settings and dubbing options. The system handles errors gracefully, allowing for retries of failed tasks, and saves all outputs in an organized directory structure.

### System Components Diagram

```mermaid
flowchart TD
    subgraph "Batch Control Space"
        TasksFile["tasks_setting.xlsx"]
        BatchProcessor["batch/utils/batch_processor.py"]
        SettingsCheck["batch/utils/settings_check.py"]
    end
    
    subgraph "Execution Space"
        VideoProcessor["batch/utils/video_processor.py"]
        Pipeline["core/ Pipeline Modules"]
        OneKeyBatch["batch/OneKeyBatch.bat"]
    end
    
    subgraph "Data Space"
        InputFiles["batch/input/"]
        BatchOutput["batch/output/"]
        ErrorOutput["batch/output/ERROR/"]
        MainOutput["output/"]
    end

    OneKeyBatch -->|calls| BatchProcessor
    BatchProcessor -->|invokes| SettingsCheck
    BatchProcessor -->|iterates tasks| VideoProcessor
    VideoProcessor -->|orchestrates| Pipeline
    SettingsCheck -->|validates| InputFiles
    SettingsCheck -->|validates| TasksFile
    VideoProcessor -->|reads| InputFiles
    VideoProcessor -->|writes temporary| MainOutput
    VideoProcessor -->|moves final| BatchOutput
    VideoProcessor -->|moves failure| ErrorOutput
```

Sources: [batch/utils/batch_processor.py:1-12](), [batch/utils/video_processor.py:1-18](), [batch/utils/settings_check.py:1-12](), [batch/OneKeyBatch.bat:1-12]()

## 2. Batch Configuration

The batch process is configured using an Excel spreadsheet named `tasks_setting.xlsx` located in the `batch` directory. This file defines which videos to process and their specific settings.

### 2.1 Configuration Spreadsheet Schema

The spreadsheet must contain the following columns:

| Column Name | Description | Required | Acceptable Values |
|-------------|-------------|----------|-------------------|
| `Video File` | Local filename or YouTube URL | Yes | `video.mp4`, `https://...` |
| `Source Language` | Source language code | No | `en`, `zh`, `ja`, etc. |
| `Target Language` | Target language description | No | Natural language (e.g., "German") |
| `Dubbing` | Enable audio dubbing | No | `0` (No), `1` (Yes) |
| `Status` | Processing status | No | Managed by system |

If language fields are left empty, the system defaults to the settings currently stored in `config.yaml` via `load_key` [batch/utils/batch_processor.py:15-16]().

Sources: [batch/utils/batch_processor.py:29-33](), [batch/utils/settings_check.py:32-49](), [batch/README.md:18-31]()

## 3. Processing Workflow

The `process_batch` function in `batch_processor.py` orchestrates the entire loop.

### 3.1 Step-by-Step Logic
1. **Settings Validation**: Calls `check_settings()` to ensure all files listed in the Excel exist in `batch/input` and dubbing values are valid [batch/utils/batch_processor.py:26-27]().
2. **Task Iteration**: Iterates through rows in `tasks_setting.xlsx`. It skips tasks where `Status` is already "Done" [batch/utils/batch_processor.py:30-31]().
3. **Configuration Injection**: For each task, it calls `record_and_update_config()` to temporarily update `whisper.language` and `target_language` in the system configuration [batch/utils/batch_processor.py:70]().
4. **Execution**: Calls `process_video()` from `video_processor.py` [batch/utils/batch_processor.py:75]().
5. **Cleanup**: After each video, it restores the original configuration and triggers Python garbage collection `gc.collect()` [batch/utils/batch_processor.py:81-87]().

Sources: [batch/utils/batch_processor.py:25-95](), [batch/utils/settings_check.py:13-53]()

## 4. Error Handling and Restoration

VideoLingo implements a specialized "ERROR restoration" logic to handle interruptions and resume failed tasks.

### 4.1 Error Preservation
If a step in `process_video` fails after 3 attempts, the `cleanup(ERROR_OUTPUT_DIR)` function is called to move the current `output/` folder contents to `batch/output/ERROR/[video_name]` [batch/utils/video_processor.py:63-64]().

### 4.2 Restoration Logic
When `process_batch` encounters a row where `Status` contains "Error" [batch/utils/batch_processor.py:35-37]():
1. It locates the corresponding folder in `batch/output/ERROR/` [batch/utils/batch_processor.py:40]().
2. It copies all preserved files (subtitles, logs, etc.) back into the root `output/` folder, ensuring the directory structure is maintained [batch/utils/batch_processor.py:47-59]().
3. It sets `is_retry=True` when calling `process_video`, which prevents the system from wiping the `output/` folder at the start of the run [batch/utils/video_processor.py:19-21]().

### 4.3 Step-Level Retries
Inside `process_video`, each pipeline step is wrapped in a retry loop (up to 3 attempts) using a `try-except` block. If an attempt fails, it prints a retry message and proceeds to the next attempt [batch/utils/video_processor.py:43-68]().

Sources: [batch/utils/batch_processor.py:35-62](), [batch/utils/video_processor.py:45-68]()

## 5. Implementation Detail: Video Processor

The `video_processor.py` defines the sequence of operations for a single video.

### Function Association Diagram

```mermaid
flowchart TD
    subgraph "video_processor.py Entities"
        PV["process_video()"]
        PIF["process_input_file()"]
        SS["split_sentences()"]
        ST["summarize_and_translate()"]
        PAS["process_and_align_subtitles()"]
        GAT["gen_audio_tasks()"]
    end

    subgraph "Core Pipeline Entities"
        ASR["_2_asr.transcribe"]
        NLP["_3_1_split_nlp.split_by_spacy"]
        TRANS["_4_2_translate.translate_all"]
        SUB["_7_sub_into_vid.merge_subtitles_to_video"]
        DUB["_12_dub_to_vid.merge_video_audio"]
    end

    PV --> PIF
    PV --> ASR
    PV --> SS
    SS --> NLP
    PV --> ST
    ST --> TRANS
    PV --> PAS
    PV --> SUB
    PV -.->|if dubbing| GAT
    PV -.->|if dubbing| DUB
```

### Step Sequence
The processing sequence is defined as a list of tuples containing a display name and a function reference (often using `partial` for arguments) [batch/utils/video_processor.py:23-40]():
1. **Input Processing**: `process_input_file` (Handles YouTube download via `_1_ytdlp` or local copy) [batch/utils/video_processor.py:79-88]().
2. **ASR**: `_2_asr.transcribe`.
3. **NLP**: `split_sentences` (Combines SpaCy and Meaning-based splitting) [batch/utils/video_processor.py:90-93]().
4. **Translation**: `summarize_and_translate` (Summary extraction and LLM translation) [batch/utils/video_processor.py:94-97]().
5. **Subtitles**: `process_and_align_subtitles` and `merge_subtitles_to_video` [batch/utils/video_processor.py:98-101]().
6. **Dubbing (Optional)**: Audio task generation via `gen_audio_tasks` [batch/utils/video_processor.py:102-105](), reference extraction, TTS, and final muxing [batch/utils/video_processor.py:32-40]().

Sources: [batch/utils/video_processor.py:19-72](), [batch/utils/video_processor.py:79-105]()

## 6. Directory Flow

The system manages data across four primary locations:

1. **`batch/input/`**: Source local video files [batch/utils/video_processor.py:13]().
2. **`output/`**: The "working" directory where intermediate artifacts (logs, temporary WAVs) are stored during processing [batch/utils/video_processor.py:14]().
3. **`batch/output/`**: The final destination for successfully processed tasks. The `cleanup(SAVE_DIR)` call moves the entire `output/` content here upon success [batch/utils/video_processor.py:71]().
4. **`batch/output/ERROR/`**: The destination for failed tasks, allowing for later restoration [batch/utils/video_processor.py:16]().

Sources: [batch/utils/video_processor.py:13-16](), [batch/utils/video_processor.py:71](), [batch/utils/batch_processor.py:40]()

## 7. Execution

### One-Key Execution
Windows users can use `OneKeyBatch.bat` (Conda) [batch/OneKeyBatch.bat:5-8]() or `OneKeyBatch_uv.bat` (UV) [batch/OneKeyBatch_uv.bat:5-6](), which activate the respective environment and execute the processor.

### Manual Execution
```bash
python batch/utils/batch_processor.py
```

### Safety Note
The `tasks_setting.xlsx` file must be closed during execution, as the `pandas.to_excel` function will fail if the file is locked by another application (like Excel) [batch/utils/batch_processor.py:85](), [batch/README.md:38]().

Sources: [batch/OneKeyBatch.bat](), [batch/OneKeyBatch_uv.bat](), [batch/utils/batch_processor.py:96-97](), [batch/README.md:32-38]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/__init__.py](core/__init__.py)
- [core/utils/__init__.py](core/utils/__init__.py)
- [translations/en.json](translations/en.json)
- [translations/es.json](translations/es.json)
- [translations/fr.json](translations/fr.json)
- [translations/ja.json](translations/ja.json)
- [translations/ru.json](translations/ru.json)
- [translations/translations.py](translations/translations.py)
- [translations/zh-CN.json](translations/zh-CN.json)
- [translations/zh-HK.json](translations/zh-HK.json)

</details>



This document details the internationalization (i18n) system in VideoLingo, which enables the application to present its user interface in multiple languages. The system handles translation loading, automatic language detection, session management, and integration with UI components.

## Supported Languages

VideoLingo currently supports the following languages:

| Display Name | Language Code | File |
|--------------|--------------|------|
| 🇬🇧 English | en | `en.json` |
| 🇨🇳 简体中文 (Simplified Chinese) | zh-CN | `zh-CN.json` |
| 🇭🇰 繁體中文 (Traditional Chinese) | zh-HK | `zh-HK.json` |
| 🇯🇵 日本語 (Japanese) | ja | `ja.json` |
| 🇪🇸 Español (Spanish) | es | `es.json` |
| 🇷🇺 Русский (Russian) | ru | `ru.json` |
| 🇫🇷 Français (French) | fr | `fr.json` |

Sources: [translations/translations.py:3-11]()

## Translation System Architecture

The internationalization system follows a key-based translation approach where UI strings serve as keys to look up translations in language-specific JSON files.

### Translation Workflow

The following diagram illustrates how text in the UI is translated based on the active language:

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserText["Translated UI Text"]
    end

    subgraph "Code Entity Space"
        UICode["UI Code (st.py / sidebar_setting.py)"]
        TranslateFunc["translate(key) in translations.py"]
        GetLang["get_current_language()"]
        LoadFunc["load_translations(language)"]
        TranslationFile[("JSON Files in translations/")]
    end
    
    UICode -->|"Calls"| TranslateFunc
    TranslateFunc --> GetLang
    TranslateFunc -->|"Calls"| LoadFunc
    LoadFunc -->|"Reads"| TranslationFile
    TranslationFile -->|"Returns dict"| LoadFunc
    LoadFunc -->|"Returns string"| TranslateFunc
    TranslateFunc -->|"Returns translated text"| UICode
    UICode -->|"Renders"| UserText
```

Sources: [translations/translations.py:101-117]()

### Language Resolution Logic

The system resolves the current language using a prioritized hierarchy:
1.  **Streamlit Session State:** Checks `st.session_state["_display_language"]` [translations/translations.py:53-54]().
2.  **URL Query Parameters:** Checks `?lang=` parameter [translations/translations.py:56-61]().
3.  **Browser Headers:** Parses the `Accept-Language` header [translations/translations.py:63]().
4.  **Configuration File:** Loads the `display_language` key from `config.yaml` [translations/translations.py:40-46]().
5.  **Default:** Falls back to English (`en`) [translations/translations.py:68-69]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        LangSelect["Sidebar Language Dropdown"]
        Browser["Browser Settings"]
    end

    subgraph "Code Entity Space"
        ST_Session["st.session_state['_display_language']"]
        ConfigYAML[("config.yaml: display_language")]
        TransPy["translations.py: get_current_language()"]
        ConfigUtils["config_utils.py: load_key/update_key"]
    end
    
    LangSelect -->|"update_key()"| ConfigUtils
    ConfigUtils -->|"Writes"| ConfigYAML
    Browser -->|"Accept-Language"| TransPy
    TransPy --> ST_Session
    TransPy -->|"load_key()"| ConfigUtils
    ConfigUtils -->|"Reads"| ConfigYAML
```

Sources: [translations/translations.py:40-69](), [core/utils/config_utils.py:5-5]()

## Implementation Details

### Translation Files Structure

Translation files are JSON documents stored in the `translations/` directory. The English string is typically used as the primary key.

**Example from English (`en.json`):**
[translations/en.json:1-6]()
```json
{
    "a. Download or Upload Video": "a. Download or Upload Video",
    "Delete and Reselect": "Delete and Reselect",
    "Download Video": "Download Video"
}
```

**Example from Japanese (`ja.json`):**
[translations/ja.json:1-6]()
```json
{
    "a. Download or Upload Video": "a. 動画のダウンロードまたはアップロード",
    "Delete and Reselect": "削除して再選択",
    "Download Video": "動画をダウンロード"
}
```

### Key Functions

| Function | Purpose | File:Lines |
|----------|---------|------------|
| `translate(key)` | The primary entry point for fetching a translated string. | [translations/translations.py:106-117]() |
| `load_translations(language)` | Opens and parses the specific JSON file. | [translations/translations.py:101-103]() |
| `get_current_language()` | Implements the resolution hierarchy described above. | [translations/translations.py:68-69]() |
| `set_display_language(language)` | Updates session state, URL params, and `config.yaml`. | [translations/translations.py:83-98]() |
| `normalize_language_code(language)` | Maps variants (e.g., `zh-tw`) to supported codes (`zh-HK`). | [translations/translations.py:16-29]() |

## Integration with UI Components

The `translate()` function is used throughout the codebase to ensure the UI remains localized.

*   **Streamlit UI (`st.py`):** Used for section headers and progress messages [translations/en.json:46-61]().
*   **Sidebar Settings (`sidebar_setting.py`):** Used for LLM, Subtitle, and Dubbing configuration labels [translations/en.json:10-27]().
*   **Installation Script (`install.py`):** Provides localized terminal feedback during setup [translations/en.json:83-104]().

Sources: [translations/translations.py:106-117](), [translations/en.json:45-104]()

## Adding New Languages

To add support for a new language:

1.  **Create JSON:** Add a new file in `translations/` (e.g., `de.json`).
2.  **Translate:** Copy all keys from `en.json` and provide translations.
3.  **Register:** Update `DISPLAY_LANGUAGES` in `translations/translations.py`:
    ```python
    DISPLAY_LANGUAGES = {
        "🇬🇧 English": "en",
        # ... existing languages
        "🇩🇪 Deutsch": "de",
    }
    ```
    Sources: [translations/translations.py:3-11]()

## Error Handling and Fallbacks

*   **Missing Key:** If a key is not found in the target JSON, `translate()` returns the original key and prints a warning to the console [translations/translations.py:111-114]().
*   **File Error:** If the translation file cannot be loaded, the system catches the exception and returns the original key as a fallback [translations/translations.py:115-117]().

Sources: [translations/translations.py:106-117]()

---

# Page: Troubleshooting and Error Handling

# Troubleshooting and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OneKeyStart.bat](OneKeyStart.bat)
- [README.md](README.md)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [core/utils/decorator.py](core/utils/decorator.py)
- [core/utils/delete_retry_dubbing.py](core/utils/delete_retry_dubbing.py)
- [core/utils/onekeycleanup.py](core/utils/onekeycleanup.py)
- [core/utils/pypi_autochoose.py](core/utils/pypi_autochoose.py)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)

</details>



This page provides technical documentation on the error handling mechanisms, common failure modes, and troubleshooting utilities within the VideoLingo codebase. It covers the decorator-based retry logic, idempotency patterns, and specific tools for cleaning and recovering from failed tasks.

## 1. Core Error Handling Mechanisms

VideoLingo utilizes a combination of decorators and file-based checks to ensure system resilience and idempotency.

### 1.1 The `except_handler` Retry Decorator
The primary mechanism for handling transient failures (especially in network-bound tasks like LLM or TTS requests) is the `except_handler` decorator. It implements an exponential backoff strategy.

- **Implementation**: [core/utils/decorator.py:10-27]()
- **Key Parameters**:
    - `retry`: Number of retry attempts.
    - `delay`: Initial delay in seconds.
    - `default_return`: If provided, the function returns this value instead of raising an exception after all retries fail.
- **Behavior**: It wraps the target function in a `try-except` block. On failure, it prints a red error message using `rich` and sleeps for `delay * (2**i)` seconds before the next attempt [core/utils/decorator.py:15-25]().

### 1.2 The `check_file_exists` Idempotency Pattern
To prevent redundant processing and allow the pipeline to resume after a failure, the `check_file_exists` decorator is used.

- **Implementation**: [core/utils/decorator.py:34-43]()
- **Behavior**: Before executing the decorated function, it checks if a specified `file_path` exists. If the file is present, it prints a warning and skips the function execution, returning `None` [core/utils/decorator.py:38-41](). This is crucial for the pipeline where users might restart a task that failed halfway through.

### 1.3 Natural Language to Code Entity Mapping: Error Handling

```mermaid
graph TD
    subgraph "Logic_Layer"
        EH["except_handler_Decorator"]
        CFE["check_file_exists_Decorator"]
    end

    subgraph "Execution_Layer"
        WHX["whisperX_local.py"]
        GPT["ask_gpt.py"]
        TTS["tts_main.py"]
        PP["pypi_autochoose.py"]
    end

    EH -- "Wraps" --> WHX
    EH -- "Wraps" --> GPT
    EH -- "Wraps" --> PP
    CFE -- "Protects" --> WHX
    CFE -- "Protects" --> TTS

    style EH stroke-dasharray: 5 5
    style CFE stroke-dasharray: 5 5
```
Sources: [core/utils/decorator.py:10-43](), [core/asr_backend/whisperX_local.py:54-54](), [core/asr_backend/whisperX_local.py:78-78]()

---

## 2. Common Technical Issues and Troubleshooting

### 2.1 CUDA and Dependency Conflicts
VideoLingo requires specific versions of PyTorch and CUDA to handle `WhisperX` and `Demucs` without conflicts.

- **NVIDIA GPU Detection**: The `installer.py` script uses `nvidia-smi` to detect GPUs and drivers [installer.py:158-166]().
- **CUDA Version Matching**: The system detects the driver's CUDA version via `nvidia-smi` [installer.py:168-176]() and maps it to the best PyTorch wheel index (e.g., `cu129` for Blackwell/RTX 50 series, `cu128`, or `cu126`) [installer.py:179-191]().
- **Dependency Conflicts**: The installer uses a stage-based approach, installing PyTorch first to lock the CUDA version [installer.py:215-225](), and advises against using `conda-forge` for FFmpeg as it often lacks the `libmp3lame` encoder [docs/pages/docs/start.zh-CN.md:141]().

### 2.2 WhisperX and HuggingFace Mirrors
Local transcription often fails due to network issues reaching HuggingFace or model alignment limitations.
- **Mirror Detection**: `check_hf_mirror()` in `whisperX_local.py` pings `huggingface.co` and `hf-mirror.com` to select the fastest endpoint, setting the `HF_ENDPOINT` environment variable [core/asr_backend/whisperX_local.py:54-80]().
- **PyTorch 2.6+ Compatibility**: VideoLingo monkey-patches `torch.load` to set `weights_only=False` because `pyannote` checkpoints contain `omegaconf` objects that fail the default safety checks in newer PyTorch versions [core/asr_backend/whisperX_local.py:14-27]().
- **Numeric Character Limitation**: `wav2vac` (used for alignment) cannot map numeric characters (e.g., "1") to spoken forms ("one"), which may cause early truncation of subtitles ending in numbers [README.md:173]().

### 2.3 LLM Response Debugging
When the LLM fails to return valid JSON or consistent array lengths:
- **gpt_log**: All LLM interactions are cached in `output/gpt_log/`.
- **Cache Invalidation**: If a parsing error occurs, users are advised to delete the `output` folder and retry with a different LLM to avoid reading previous erroneous responses from the cache [README.md:175]().

---

## 3. Cleanup and Recovery Utilities

### 3.1 `onekeycleanup.py`
This utility manages the `output/` folder by archiving current task artifacts into a `history/` directory.
- **Logic**: It finds the current video name [core/utils/onekeycleanup.py:8-11](), creates a directory structure in `history/` (including `log` and `gpt_log` subfolders), and moves all files from `output/` to the archive [core/utils/onekeycleanup.py:12-32]().
- **Sanitization**: It includes a `sanitize_filename` function to remove disallowed characters (e.g., `< > : " / \ | ? *`) to ensure compatibility across filesystems [core/utils/onekeycleanup.py:71-76]().

### 3.2 `delete_retry_dubbing.py`
When a dubbing task fails or requires a redo with different settings, this script clears specific audio artifacts without affecting transcription or translation.
- **Target Files**: Deletes `output/dub.wav`, `output/output_dub.mp4`, and the entire `output/audio/segs` folder [core/utils/delete_retry_dubbing.py:4-28]().

### 3.3 Task Recovery Flow

```mermaid
sequenceDiagram
    participant U as User
    participant SR as st.py_Streamlit
    participant CL as onekeycleanup.py
    participant DRD as delete_retry_dubbing.py

    U->>SR: Click "Archive to history"
    SR->>CL: cleanup()
    CL->>CL: find_media_file()
    CL->>CL: Move output/* to history/video_name/
    CL->>SR: Complete
    
    U->>SR: Dubbing failed, click "Retry Dubbing"
    SR->>DRD: delete_dubbing_files()
    DRD->>DRD: remove output/dub.wav
    DRD->>DRD: rmtree output/audio/segs
    DRD->>SR: Ready to retry dubbing stage
```
Sources: [core/utils/onekeycleanup.py:6-38](), [core/utils/delete_retry_dubbing.py:4-28]()

---

## 4. Troubleshooting Table: Quick Reference

| Symptom | Code Location / Tool | Resolution |
| :--- | :--- | :--- |
| `cublas64_12.dll` not found | `installer.py` | Do not manually install PyTorch cu130/131; use the automated script to match `cu126/128/129` [docs/pages/docs/start.zh-CN.md:134]() |
| LLM JSON parsing error | `output/gpt_log/` | Delete `output` folder and retry with a model >30B (e.g., Claude 3.5 Sonnet) [README.md:175](), [docs/pages/docs/start.en-US.md:24]() |
| Dubbing sync/intonation issues | `delete_retry_dubbing.py` | Run script to clear `segs/` and retry; adjust TTS speed rate settings [README.md:177](), [core/utils/delete_retry_dubbing.py:20-28]() |
| FFmpeg missing encoders | `installer.py` | Install via `choco install ffmpeg` or `brew install ffmpeg`; avoid `conda-forge` version [docs/pages/docs/start.zh-CN.md:136-141]() |
| `pyannote` checkpoint load error | `whisperX_local.py` | Ensure the `torch.load` monkey-patch is active [core/asr_backend/whisperX_local.py:14-27]() |
| Subtitle truncation on numbers | `whisperX_local.py` | Known `wav2vac` limitation; manually edit SRT or enable Voice Separation [README.md:173]() |

Sources: [installer.py:179-191](), [core/asr_backend/whisperX_local.py:14-27](), [core/utils/delete_retry_dubbing.py:4-28](), [docs/pages/docs/start.zh-CN.md:134-141](), [README.md:171-180]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OneKeyStart.bat](OneKeyStart.bat)
- [README.md](README.md)
- [batch/tasks_setting.xlsx](batch/tasks_setting.xlsx)
- [batch/utils/batch_processor.py](batch/utils/batch_processor.py)
- [batch/utils/settings_check.py](batch/utils/settings_check.py)
- [batch/utils/video_processor.py](batch/utils/video_processor.py)
- [config.yaml](config.yaml)
- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [core/prompts.py](core/prompts.py)
- [core/spacy_utils/load_nlp_model.py](core/spacy_utils/load_nlp_model.py)
- [core/spacy_utils/split_by_comma.py](core/spacy_utils/split_by_comma.py)
- [core/spacy_utils/split_by_connector.py](core/spacy_utils/split_by_connector.py)
- [core/spacy_utils/split_by_mark.py](core/spacy_utils/split_by_mark.py)
- [core/spacy_utils/split_long_by_root.py](core/spacy_utils/split_long_by_root.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)
- [translations/en.json](translations/en.json)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the VideoLingo project. It serves as a reference for onboarding engineers to understand the internal logic and naming conventions.

## 1. Transcription & ASR Concepts

### WhisperX
The primary Automatic Speech Recognition (ASR) engine used for transcribing audio into text. Unlike standard Whisper, VideoLingo utilizes WhisperX to obtain word-level timestamps and perform forced alignment using phoneme-based models like `wav2vac` [README.md:173-175]().
*   **Local Runtime**: Runs the `large-v3` or `large-v3-turbo` model on the local GPU [config.yaml:28-34]().
*   **Cloud Runtime**: Offloads transcription to the `302.ai` API [config.yaml:33-36]().

### Forced Alignment
The process of synchronizing text with audio by mapping individual words to specific time intervals. VideoLingo uses this to ensure "Netflix-quality" subtitle timing [README.md:20-22](). It is implemented in `whisperX_local.py` and is sensitive to numeric characters which `wav2vac` cannot map [README.md:173-175]().

### Vocal Separation (Demucs)
A preprocessing step that separates vocals from background music/noise to improve transcription accuracy [config.yaml:24-25](). It is particularly recommended for videos with loud soundtracks [README.md:173-175]().

**Transcription Logic Flow**
```mermaid
graph TD
    A["Audio Input"] --> B{"Demucs Enabled?"}
    B -- "Yes" --> C["demucs_vl.py: vocal separation"]
    B -- "No" --> D["_2_asr.py: transcribe"]
    C --> D
    D --> E["whisperX_local.py: Transcription"]
    E --> F["whisperX_local.py: Alignment (wav2vac)"]
    F --> G["output/log/cleaned_chunks.xlsx"]
```
Sources: [README.md:173-180](), [config.yaml:24-34](), [core/asr_backend/whisperX_local.py]().

---

## 2. NLP & Segmentation Terms

### Meaning Split
The process of using a Large Language Model (LLM) to break down long sentences into smaller, semantically coherent segments that fit within subtitle length constraints [core/prompts.py:6-44](). This follows a multi-stage spaCy-based rule split [core/spacy_utils/load_nlp_model.py:31-33]().

### [br] Tag
A specific marker used in LLM prompts to indicate where a subtitle line should be split [core/prompts.py:22-24](). The LLM is instructed to insert `[br]` at natural breaking points like punctuation or conjunctions [core/prompts.py:17-18]().

### Connector Split
A segmentation stage where sentences are split based on linguistic connectors (e.g., "because", "but", "which") using spaCy's dependency parsing [core/spacy_utils/split_by_connector.py:8-18]().

**Segmentation Pipeline**
| Stage | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Mark Split** | `split_by_mark.py` | Splits text by hard punctuation (. ! ?) [core/spacy_utils/split_by_mark.py:10-11](). |
| **Comma Split** | `split_by_comma.py` | Splits long sentences at commas. |
| **Connector Split** | `split_by_connector.py` | Splits at conjunctions using dependency tags [core/spacy_utils/split_by_connector.py:21-67](). |
| **Meaning Split** | `_3_2_split_meaning.py` | Uses LLM to refine splits for readability [core/prompts.py:6-44](). |

Sources: [core/prompts.py:6-44](), [core/spacy_utils/split_by_connector.py:8-83](), [core/spacy_utils/split_by_mark.py:10-59](), [core/spacy_utils/load_nlp_model.py:31-33]().

---

## 3. Translation Workflow

### Translate-Reflect-Adaptation
A three-step translation strategy designed to eliminate "machine translation" stiffness:
1.  **Faithfulness**: Direct translation focusing on accuracy [core/prompts.py:155-173]().
2.  **Expressiveness**: Reflection on the direct translation and generation of a "free" translation for better flow [core/prompts.py:204-208]().
3.  **Adaptation**: Final adjustment for subtitle constraints.

### Terminology Injection
The process of extracting key terms and professional names before translation [core/_4_1_summarize.py](). These terms are then injected into the translation prompts as "Points to Note" to ensure consistency across the video [core/prompts.py:141-142]().

### json_repair
A utility used in `ask_gpt.py` to fix malformed JSON responses from LLMs. This is critical because the pipeline relies on strict JSON formats for data flow between steps [README.md:175-176]().

**Translation Data Flow**
```mermaid
graph LR
    subgraph "core/prompts.py"
        P1["get_summary_prompt"]
        P2["get_prompt_faithfulness"]
        P3["get_prompt_expressiveness"]
    end

    subgraph "Translation Process"
        S1["_4_1_summarize.py: get_summary"]
        S2["_4_2_translate.py: translate_all"]
        GPT["ask_gpt.py: ask_gpt"]
    end

    P1 --> S1
    S1 -->|"terminology.json"| P2
    P2 --> S2
    S2 --> GPT
    GPT -->|"json_repair"| S2
    S2 --> P3
```
Sources: [README.md:26-28](), [core/prompts.py:128-208](), [core/utils/ask_gpt.py](), [core/_4_1_summarize.py]().

---

## 4. Audio & Dubbing Jargon

### Speed Factor
A configuration range (`min`, `accept`, `max`) that determines how much the synthesized audio can be sped up or slowed down to match the original video's timing [config.yaml:123-126]().

### Refer Mode (GPT-SoVITS)
Specific to the GPT-SoVITS TTS engine, defining how reference audio is selected:
*   **Mode 1**: Uses a fixed provided reference audio [translations/en.json:40]().
*   **Mode 2**: Uses the first segment of the original video audio as a reference [translations/en.json:41]().
*   **Mode 3**: Uses the corresponding segment from the original video as a reference for each line (voice cloning) [translations/en.json:42]().

### Dub Chunks
Intermediate audio segments generated for each subtitle line before being merged into the final full audio track. Managed by modules like `_8_2_dub_chunks.py`.

Sources: [config.yaml:123-132](), [translations/en.json:39-43](), [config.yaml:73-74]().

---

## 5. System & Infrastructure

### TaskRunner
A state machine logic (often found in `st.py` or `task_runner.py`) that manages the execution of the pipeline stages. It tracks states such as `idle`, `running`, `paused`, `completed`, `stopped`, and `error` [translations/zh-CN.json:117-124]().

### Idempotency (check_file_exists)
A pattern used throughout the `_step_` modules where the system checks for the existence of output artifacts (e.g., `output/output_sub.mp4`) to decide whether to skip a completed step or resume from a failure.

### uv / OneKeyStart
The recommended environment manager and startup scripts. `uv` handles Python versioning and dependency isolation [README.md:97-119](). `OneKeyStart.bat` provides a single-click entry point for Windows users [OneKeyStart.bat:1-12]().

**System Component Map**
```mermaid
graph TD
    subgraph "User Interface (st.py)"
        UI["Streamlit UI"]
        TR["Task Management Logic"]
    end

    subgraph "Core Pipeline (core/)"
        P1["_2_asr.py"]
        P2["_3_1_split_nlp.py"]
        P3["_4_2_translate.py"]
        P4["_12_dub_to_vid.py"]
    end

    subgraph "Configuration (config_utils.py)"
        C1["load_key()"]
        C2["update_key()"]
    end

    UI --> TR
    TR --> P1 & P2 & P3 & P4
    P1 & P2 & P3 & P4 -.-> C1
    UI -.-> C2
```
Sources: [README.md:97-121](), [OneKeyStart.bat:1-87](), [batch/utils/batch_processor.py:14-23](), [core/utils/config_utils.py:5]().
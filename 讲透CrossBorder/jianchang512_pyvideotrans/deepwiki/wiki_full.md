# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cli.py](cli.py)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/about.md](docs/about.md)
- [sp.py](sp.py)
- [test.py](test.py)
- [videotrans/configure/contants.py](videotrans/configure/contants.py)
- [videotrans/translator/_minimax.py](videotrans/translator/_minimax.py)

</details>



**pyVideoTrans** is a comprehensive open-source video translation and dubbing tool designed to convert videos from one language to another. It provides a complete automated workflow that integrates speech recognition, subtitle translation, multi-role AI dubbing, and audio-video synchronization.

Sources: [README.md:9-21](), [sp.py:1-8]()

## Purpose and Capabilities

The application serves as a bridge between diverse AI technologies, offering a unified interface for both local offline models and mainstream online APIs.

- **🎥 Fully Automatic Video Translation**: A one-click workflow encompassing Speech Recognition (ASR) -> Subtitle Translation -> Speech Synthesis (TTS) -> Video Synthesis [README.md:32-32]().
- **🎙️ Transcription & Diarization**: Batch converts media to SRT subtitles with support for **Speaker Diarization** to distinguish between different speakers [README.md:33-33]().
- **🗣️ Multi-Role Dubbing & Voice Cloning**: Assigns distinct AI voices to different speakers and supports zero-shot voice cloning using models like **F5-TTS, CosyVoice, and GPT-SoVITS** [README.md:34-35]().
- **🖥️ Interactive Editing**: Features an interactive pipeline where users can pause and manually proofread results at the recognition, translation, or dubbing stages [README.md:40-40]().
- **💻 Headless Operation**: Includes a robust Command Line Interface (CLI) for server deployment and batch processing [README.md:41-42](), [cli.py:14-54]().

Sources: [README.md:28-44](), [cli.py:14-54]()

## System Architecture

The pyVideoTrans system is built with a modular architecture that separates the user interface from the core processing logic, managed through a multi-stage pipeline.

### Natural Language to Code Mapping
The following diagram bridges the high-level functional concepts to the specific code entities that implement them.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User Interface"]
        Task["Translation Task"]
        Config["Configuration"]
    end

    subgraph "Code Entity Space"
        SP["sp.py (Entry)"]
        CLI["cli.py (Entry)"]
        MW["MainWindow (main_win.py)"]
        TC["TaskCfg (Task Configuration Dataclass)"]
        CFG["AppCfg / AppSettings (config.py)"]
        Worker["Worker Threads (9 Stages)"]
    end

    User --> SP
    User --> CLI
    SP --> MW
    CLI --> TC
    MW --> TC
    TC --> CFG
    TC --> Worker
```
Sources: [sp.py:146-163](), [cli.py:14-54](), [videotrans/configure/config.py:1-30]()

## Key Subsystems

The application is organized into several specialized systems that handle the complexities of media processing and AI service integration.

### Core Processing Pipeline
The core logic revolves around a 9-stage pipeline (prepare, recogn, diariz, trans, dubbing, align, recogn2pass, assembling, task_done) that coordinates various AI providers.

```mermaid
flowchart LR
    Input["Video/Audio"] --> ASR["Speech Recognition\n(Faster-Whisper, Qwen3-ASR)"]
    ASR --> MT["Machine Translation\n(DeepSeek, ChatGPT, Google)"]
    MT --> TTS["Text-to-Speech\n(Edge-TTS, CosyVoice, Azure)"]
    TTS --> Sync["Audio-Video Sync\n(FFmpeg, SpeedRate)"]
    Sync --> Output["Translated Video"]

    subgraph "Providers"
        ASR_P["BaseRecogn"]
        MT_P["BaseTrans"]
        TTS_P["BaseTTS"]
    end

    ASR -.-> ASR_P
    MT -.-> MT_P
    TTS -.-> TTS_P
```
Sources: [README.md:132-147](), [videotrans/configure/contants.py:41-61](), [videotrans/translator/_minimax.py:7-20]()

### Configuration & Settings
Settings are managed through persistent JSON files: `cfg.json` for global application settings and `params.json` for task-specific parameters. The system includes a sophisticated proxy management layer with a `no_proxy` whitelist for Chinese cloud providers to ensure stable API connectivity.
Sources: [videotrans/configure/contants.py:72-112](), [.gitignore:35-41]()

## Wiki Navigation

This wiki is structured to provide both high-level conceptual overviews and deep technical details:

- **[Installation and Setup](#1.1)** — Covers environment prerequisites (Python 3.10+, FFmpeg), dependency management with `uv`, and GPU acceleration (CUDA) configuration.
- **[Features and Capabilities](#1.2)** — Detailed breakdown of supported ASR, MT, and TTS providers, as well as the specialized utility toolkit.
- **[Architecture Overview](#1.3)** — In-depth look at the internal class structures, the 9-stage worker pipeline, and the cross-thread signaling system.

For developers looking to extend the system, please refer to the **Core System** and **Video Processing Pipeline** sections for implementation details on base classes like `BaseTrans` and `BaseTTS`.

Sources: [README.md:62-130](), [cli.py:15-180]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [pyproject.toml](pyproject.toml)
- [update_ffmpeg.bat](update_ffmpeg.bat)
- [uv.lock](uv.lock)
- [videotrans/configure/contants.py](videotrans/configure/contants.py)
- [videotrans/task/update_ffmpeg.py](videotrans/task/update_ffmpeg.py)
- [videotrans/translator/_minimax.py](videotrans/translator/_minimax.py)
- [videotrans/util/help_misc.py](videotrans/util/help_misc.py)

</details>



This document provides a technical guide for installing and setting up the **pyvideotrans** application. It covers environment requirements, modern dependency management using `uv`, platform-specific configurations, and the application bootstrap process.

## Installation Architecture

The application supports two primary distribution methods: a pre-packaged Windows executable for end-users and a source-based deployment for developers and users on macOS/Linux.

### Installation Flow Diagram
This diagram maps the installation process to the underlying system entities and entry points.

```mermaid
graph TD
    subgraph "Deployment Modes"
        PREBUILT["Pre-packaged EXE<br/>(sp.exe)"]
        SOURCE["Source Deployment<br/>(git clone)"]
    end
    
    subgraph "Dependency Management"
        UV["uv Package Manager<br/>(uv.lock / pyproject.toml)"]
        PIP["pip<br/>(Fallback)"]
    end
    
    subgraph "Core Requirements"
        PYTHON["Python 3.10 - 3.12"]
        FFMPEG["FFmpeg / FFprobe"]
        CUDA["CUDA 12.8 / cuDNN 9.11<br/>(Optional GPU)"]
    end
    
    subgraph "Entry Points"
        GUI_START["sp.py<br/>(GUI Entry)"]
        CLI_START["cli.py<br/>(Headless Entry)"]
    end

    SOURCE --> UV
    UV --> PYTHON
    UV --> FFMPEG
    UV -.-> CUDA
    
    PYTHON --> GUI_START
    PYTHON --> CLI_START
    
    PREBUILT --> GUI_START
```

Sources: [README.md:48-115](), [pyproject.toml:4-5](), [uv.lock:1-24]()

## System Requirements

| Component | Requirement | Details |
| :--- | :--- | :--- |
| **Python** | `==3.10.*` (Locked) | Recommended 3.10 to 3.12 [README.md:68](). `uv.lock` strictly targets 3.10 [uv.lock:3](). |
| **FFmpeg** | Latest Stable | Required for all media processing via `runffmpeg()` [README.md:69](). |
| **GPU (Optional)** | NVIDIA CUDA 12.8 | Required for hardware-accelerated ASR and TTS [README.md:58](). |
| **OS** | Windows, macOS, Linux | Cross-platform support via PySide6 [README.md:17](). |

Sources: [README.md:66-72](), [pyproject.toml:4](), [.python-version:1](), [uv.lock:3]()

## Source Deployment with `uv`

The project has migrated to **`uv`** for faster dependency resolution and strict environment isolation.

### 1. Prerequisites
* **FFmpeg**: Must be in system `PATH` or placed in the project root [README.md:72]().
* **Python**: 3.10 is the locked version in `uv.lock` [uv.lock:3]().

### 2. Environment Setup
Clone the repository and synchronize the environment:
```bash
git clone https://github.com/jianchang512/pyvideotrans.git
cd pyvideotrans
uv sync
```
*Note: To include local models like Qwen-TTS or Chatterbox, use `uv sync --all-extras` [README.md:94]().*

### 3. GPU Acceleration (NVIDIA)
By default, `uv sync` installs CPU versions of Torch. For GPU support:
```bash
uv remove torch torchaudio
uv add torch==2.7 torchaudio==2.7 --index-url https://download.pytorch.org/whl/cu128
uv add nvidia-cublas-cu12 nvidia-cudnn-cu12
```

Sources: [README.md:74-96](), [README.md:117-127](), [uv.lock:17-22]()

## FFmpeg Configuration

FFmpeg is the core engine for audio extraction, vocal separation, and video re-encoding.

### Automatic Setup (Windows)
The application includes a utility to fetch the correct FFmpeg binaries:
1. Run `update_ffmpeg.bat`.
2. This triggers `videotrans/task/update_ffmpeg.py`, which downloads the latest GPL release from GitHub [videotrans/task/update_ffmpeg.py:28-32]().
3. Binaries (`ffmpeg.exe`, `ffprobe.exe`) are moved to the `ffmpeg/` directory relative to the project [videotrans/task/update_ffmpeg.py:68-69]().

### Manual Setup
* **macOS**: `brew install ffmpeg libsndfile git` [README.md:70]().
* **Linux**: `sudo apt-get install ffmpeg libsndfile1-dev` [README.md:71]().

Sources: [update_ffmpeg.bat:5](), [videotrans/task/update_ffmpeg.py:20-74](), [README.md:69-72]()

## Application Bootstrap

The application initializes through `sp.py` (GUI) or `cli.py` (Command Line).

### Bootstrap Sequence Diagram
This diagram shows the transition from environment initialization to the UI/CLI entity space.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant SP as sp.py / cli.py
    participant CFG as videotrans.configure.config
    participant APP as videotrans.main (MainWindow)
    
    OS->>SP: uv run sp.py
    Note over SP: Set Env: KMP_DUPLICATE_LIB_OK
    SP->>CFG: Initialize AppSettings / AppParams
    Note over CFG: Load cfg.json & params.json
    CFG-->>SP: Config Objects Ready
    
    alt GUI Mode (sp.py)
        SP->>APP: Instantiate MainWindow
        APP->>APP: Load QSS (Dark Theme)
        APP-->>OS: Render UI
    else CLI Mode (cli.py)
        SP->>SP: Parse TaskCfg (vtv/stt/tts)
        SP->>SP: Dispatch to Worker Thread
    end
```

### Key Initialization Steps:
1. **Environment Variables**: Sets `KMP_DUPLICATE_LIB_OK=True` to prevent library conflicts during heavy ML inference.
2. **Configuration Loading**: The `videotrans.configure.config` module initializes global singletons `app_cfg`, `params`, and `logger` [videotrans/util/help_misc.py:12]().
3. **Proxy Detection**: Detects system proxy settings for online API calls (Google, Azure, etc.) [videotrans/configure/contants.py:73-112]().

Sources: [README.md:98-115](), [videotrans/util/help_misc.py:11-15](), [videotrans/configure/contants.py:73-112]()

## Troubleshooting the Installation

### Common Issues
* **Path Constraints**: The project directory must not contain spaces or Chinese characters to avoid path resolution errors in C++ based dependencies (like `faster-whisper`) [README.md:87]().
* **Dependency Conflicts**: If `uv sync` fails due to version mismatches, ensure you are using the specific Python version defined in `.python-version` [ .python-version:1]().
* **GPU Visibility**: Verify CUDA installation via `nvidia-smi`. The application expects CUDA 12.8 for optimal performance with the current `uv.lock` configuration [uv.lock:19]().

Sources: [README.md:52-58](), [README.md:87](), [.python-version:1](), [uv.lock:19]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [videotrans/configure/contants.py](videotrans/configure/contants.py)
- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/translator/_minimax.py](videotrans/translator/_minimax.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)

</details>



This document provides a technical overview of the features and capabilities available in the `pyvideotrans` application. It details the core translation pipeline, the expansive list of supported AI providers for ASR, MT, and TTS, and the specialized media processing utilities.

## Core Video Translation Pipeline

The application orchestrates a complex multi-stage pipeline to convert video content between languages. This process is managed primarily by the `TransCreate` workflow, which coordinates data flow between recognition, translation, and synthesis engines.

### Video Translation and Dubbing Workflow

```mermaid
graph TB
    subgraph "Input Processing"
        VIDEO_INPUT["Video Input<br/>(.mp4, .mkv, .mov, etc.)"]
        FFMPEG_EXTRACT["FFmpeg Integration<br/>runffmpeg()"]
        AUDIO_SEP["Vocal Separation<br/>UVR5 / MDX-Net"]
    end
    
    subgraph "Speech Recognition (ASR)"
        RECOGN_RUN["recognition.run()"]
        WHISPER_F["Faster-Whisper"]
        WHISPER_X["WhisperX (Diarization)"]
        QWEN_ASR["Ali Qwen3-ASR"]
        ASR_BASE["BaseRecogn Class"]
    end
    
    subgraph "Translation (MT)"
        TRANS_RUN["translator.run()"]
        LLM_TRANS["LLM (DeepSeek/GPT/Claude)"]
        TRAD_TRANS["Traditional (Google/Baidu)"]
        GLOSSARY["Glossary Injection"]
    end
    
    subgraph "Text-to-Speech (TTS)"
        TTS_BASE["BaseTTS Class"]
        EDGE_TTS["Edge-TTS (Free)"]
        CLONE_TTS["Voice Cloning<br/>(CosyVoice/F5-TTS)"]
        TTS_SYNC["SpeedRate/TtsSpeedRate<br/>Alignment"]
    end
    
    subgraph "Final Assembly"
        FFMPEG_MERGE["FFmpeg Muxing"]
        SUB_EMBED["Subtitle Embedding<br/>(Hard/Soft)"]
        OUT_VIDEO["Translated Video"]
    end
    
    VIDEO_INPUT --> FFMPEG_EXTRACT
    FFMPEG_EXTRACT --> AUDIO_SEP
    AUDIO_SEP --> RECOGN_RUN
    
    RECOGN_RUN -.-> WHISPER_F
    RECOGN_RUN -.-> WHISPER_X
    RECOGN_RUN -.-> QWEN_ASR
    WHISPER_F --> ASR_BASE
    
    ASR_BASE --> TRANS_RUN
    TRANS_RUN -.-> LLM_TRANS
    TRANS_RUN -.-> TRAD_TRANS
    LLM_TRANS --> GLOSSARY
    
    GLOSSARY --> TTS_BASE
    TTS_BASE -.-> EDGE_TTS
    TTS_BASE -.-> CLONE_TTS
    CLONE_TTS --> TTS_SYNC
    
    TTS_SYNC --> FFMPEG_MERGE
    FFMPEG_MERGE --> SUB_EMBED
    SUB_EMBED --> OUT_VIDEO
```

**Sources:** [README.md:32-41](), [videotrans/recognition/__init__.py:158-170](), [videotrans/translator/__init__.py:158-184]()

## Speech Recognition (ASR) Capabilities

The ASR system supports over 20 providers, ranging from local offline models to high-concurrency cloud APIs. It handles voice activity detection (VAD), timestamp alignment, and speaker diarization.

### Supported ASR Engines

| Category | Engines | Key Features |
| :--- | :--- | :--- |
| **Local Offline** | Faster-Whisper, Whisper.cpp, Whisper.NET, FunASR, Qwen-ASR | Privacy, no API costs, GPU acceleration |
| **Cloud API** | OpenAI Whisper, Gemini, Deepgram, Azure, Google, VolcEngine | High accuracy, multi-language auto-detect |
| **Advanced** | WhisperX, Parakeet, Faster-Whisper-XXL | Speaker Diarization, precise word-level timing |

**Sources:** [videotrans/recognition/__init__.py:10-38](), [README.md:136-138]()

## Translation (MT) Services

The translation system distinguishes between traditional Machine Translation (MT) and Large Language Model (LLM) translation. LLMs are preferred for context-aware translations and "re-segmentation" where sentence boundaries are adjusted for better flow.

### Translation Provider Mapping

The `LANG_CODE` dictionary [videotrans/translator/__init__.py:158-184]() maps internal language codes to provider-specific formats (e.g., ISO-639-1 vs. ISO-639-2/T for MP4 embedding).

```mermaid
graph TD
    subgraph "Entity: translator._base.BaseTrans"
        TRANS_DISPATCH["run() Dispatcher"]
        CACHE["MD5 Result Cache"]
        GLOS["Glossary Manager"]
    end

    subgraph "LLM Providers (OpenAICampat)"
        DEEPSEEK["DeepSeek"]
        GPT4["ChatGPT"]
        CLAUDE["Claude"]
        MINIMAX["MiniMax AI"]
    end

    subgraph "Traditional Providers"
        GOOGLE["Google Translate"]
        DEEPL["DeepL / DeepLX"]
        BAIDU["Baidu / Tencent"]
    end

    TRANS_DISPATCH --> DEEPSEEK
    TRANS_DISPATCH --> GPT4
    TRANS_DISPATCH --> GOOGLE
    TRANS_DISPATCH --> DEEPL
```

**Sources:** [videotrans/translator/__init__.py:42-90](), [videotrans/translator/_minimax.py:6-20]()

## Text-to-Speech (TTS) and Voice Cloning

The TTS system supports 30+ providers. A significant feature is **Voice Cloning**, which allows the software to mimic the original speaker's voice in the target language.

### Voice Cloning and Synthesis Features

- **Zero-Shot Cloning**: Integrated support for `F5-TTS`, `CosyVoice`, and `GPT-SoVITS` [videotrans/tts/__init__.py:52-65]().
- **Role Assignment**: Supports multi-role dubbing where different speakers in the video are assigned unique AI voices [README.md:34]().
- **Language Adaptation**: The `CHANGE_BY_LANGUAGE` list [videotrans/tts/__init__.py:69-70]() identifies providers like `Edge-TTS` and `Azure` where available voices change based on the target language.

**Sources:** [videotrans/tts/__init__.py:8-48](), [videotrans/tts/__init__.py:120-144]()

## Specialized Media Tools (Video Toolbox)

Beyond the main pipeline, the application includes a "Toolbox" for standalone media operations.

| Tool | Implementation / Class | Purpose |
| :--- | :--- | :--- |
| **Vocal Separation** | `fn_separate` | Separate background music (BGM) from vocals using UVR5 models. |
| **Subtitle Dubbing** | `fn_peiyinrole` | Generate audio from an existing SRT file with multi-role support. |
| **A/V Merger** | `fn_videoandaudio` | One-to-one or batch merging of video and audio files. |
| **Format Converter** | `fn_vas` | Batch conversion of video/audio formats via FFmpeg. |
| **Subtitle Tools** | `fn_subtitlescover` | Convert between SRT, ASS, VTT, and TXT formats. |

**Sources:** [README.md:41](), [videotrans/language/zh.json:52-63]()

## Hardware Acceleration and Environment

The application is designed for high-performance processing:
- **GPU Acceleration**: Supports NVIDIA CUDA (12.x) for Faster-Whisper and LLM inference [README.md:125-128]().
- **FFmpeg Integration**: Detects and utilizes hardware encoders like `h264_nvenc` (NVIDIA), `h264_qsv` (Intel), and `h264_videotoolbox` (macOS).
- **Network Proxy**: Global proxy support with a built-in whitelist (`no_proxy`) for Chinese cloud providers to ensure low-latency API calls [videotrans/configure/contants.py:73-112]().

**Sources:** [README.md:58](), [videotrans/configure/contants.py:130-132]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [videotrans/__init__.py](videotrans/__init__.py)
- [videotrans/component/onlyone_set_recogn2.py](videotrans/component/onlyone_set_recogn2.py)
- [videotrans/mainwin/main_win.py](videotrans/mainwin/main_win.py)
- [videotrans/process/signelobj.py](videotrans/process/signelobj.py)
- [videotrans/task/_base.py](videotrans/task/_base.py)
- [videotrans/task/dubbing.py](videotrans/task/dubbing.py)
- [videotrans/task/job.py](videotrans/task/job.py)
- [videotrans/task/mult_video.py](videotrans/task/mult_video.py)
- [videotrans/task/only_one.py](videotrans/task/only_one.py)
- [videotrans/task/speech2text.py](videotrans/task/speech2text.py)
- [videotrans/task/trans_create.py](videotrans/task/trans_create.py)
- [videotrans/task/translate_srt.py](videotrans/task/translate_srt.py)
- [videotrans/util/tools.py](videotrans/util/tools.py)

</details>



This document provides a high-level overview of the pyvideotrans system architecture, covering the core components, data flow, and integration patterns that enable video translation and dubbing functionality.

## System Purpose and Scope

The pyvideotrans application is a comprehensive video translation and dubbing tool built around a modular architecture that supports multiple speech recognition engines, translation services, and text-to-speech providers. The system processes video files through a configurable 9-stage pipeline that can extract audio, recognize speech, translate text, generate dubbed audio, and reassemble the final translated video with synchronized subtitles.

## Core System Architecture

The application follows a layered architecture pattern with clear separation between the user interface, orchestration logic, service integrations, and media processing components.

```mermaid
graph TB
    subgraph "Application Entry Points"
        SP["sp.py<br/>Main GUI Entry"]
        CLI["cli.py<br/>Command Line Interface"] 
    end
    
    subgraph "Core Configuration Hub"
        CONFIG["config.py<br/>Global Configuration Manager"]
        APP_CFG["app_cfg (AppCfg)<br/>Runtime State & Queues"]
        SETTINGS["settings (AppSettings)<br/>cfg.json Persistent Settings"]
        PARAMS["params (AppParams)<br/>params.json API Keys"]
    end
    
    subgraph "Workflow Orchestration"
        TRANSCREATE["TransCreate<br/>Main Workflow Controller"]
        BASETASK["BaseTask<br/>Common Task Functionality"]
        JOB["job.py<br/>Multi-Worker Queue System"]
    end
    
    subgraph "Service Integration Layer"
        RECOGN["recognition/__init__.py<br/>Speech Recognition Hub"]
        TRANSLATOR["translator/__init__.py<br/>Translation Services Hub"]
        TTS["tts/__init__.py<br/>Text-to-Speech Hub"]
        TOOLS["tools.py<br/>Media Processing Utilities"]
    end
    
    subgraph "External Service Providers"
        RECOGN_PROVIDERS["Faster-Whisper, WhisperX<br/>FunASR, Deepgram, etc."]
        TRANS_PROVIDERS["ChatGPT, Claude, Gemini<br/>DeepL, Google, etc."]
        TTS_PROVIDERS["Edge-TTS, Azure, OpenAI<br/>ElevenLabs, GPT-SoVITS, etc."]
        FFMPEG["FFmpeg<br/>Media Processing Engine"]
    end
    
    %% Entry point connections
    SP --> CONFIG
    CLI --> CONFIG  
    SP --> TRANSCREATE
    CLI --> TRANSCREATE
    
    %% Configuration dependencies
    CONFIG --> APP_CFG
    CONFIG --> SETTINGS
    CONFIG --> PARAMS
    
    %% Orchestration layer
    TRANSCREATE --> BASETASK
    TRANSCREATE --> JOB
    JOB --> APP_CFG
    
    %% Service integration
    TRANSCREATE --> RECOGN
    TRANSCREATE --> TRANSLATOR
    TRANSCREATE --> TTS
    TRANSCREATE --> TOOLS
    
    %% External service connections
    RECOGN --> RECOGN_PROVIDERS
    TRANSLATOR --> TRANS_PROVIDERS
    TTS --> TTS_PROVIDERS
    TOOLS --> FFMPEG
```

Sources: [videotrans/configure/config.py:1-25](), [videotrans/task/trans_create.py:30-64](), [videotrans/task/job.py:13-68](), [videotrans/mainwin/main_win.py:21-33]()

## Processing Pipeline Architecture

The core video translation workflow is implemented through the `TransCreate` class, which defines the 9-stage pipeline. In standard batch mode, these stages are orchestrated by a multi-worker queue system.

### The 9-Stage Pipeline
1.  **prepare**: Audio/Video separation, vocal/background separation via `vocal_bgm_spleeter`. [videotrans/task/trans_create.py:168-240]()
2.  **recogn**: Speech recognition via `run_recogn`. [videotrans/task/trans_create.py:243-323]()
3.  **diariz**: Speaker diarization to identify different voices. [videotrans/task/trans_create.py:326-347]()
4.  **trans**: Subtitle translation via `run_trans`. [videotrans/task/trans_create.py:350-413]()
5.  **dubbing**: TTS generation via `run_tts`. [videotrans/task/trans_create.py:416-444]()
6.  **align**: Audio-video synchronization using `SpeedRate`. [videotrans/task/trans_create.py:447-495]()
7.  **recogn2pass**: Secondary recognition of dubbed audio for quality verification. [videotrans/task/trans_create.py:498-530]()
8.  **assembling**: Final merging of video, audio, and subtitles. [videotrans/task/trans_create.py:533-564]()
9.  **task_done**: Cleanup of temporary files and success notification. [videotrans/task/trans_create.py:567-586]()

### Multi-Worker Queue System
Tasks are routed between workers using `app_cfg` queues. Each worker is a `QThread` subclass that processes specific stages.

| Worker Class | Input Queue | Next Stage Queue (Typical) |
| :--- | :--- | :--- |
| `WorkerPrepare` | `app_cfg.prepare_queue` | `regcon_queue` |
| `WorkerRegcon` | `app_cfg.regcon_queue` | `diariz_queue` |
| `WorkerDiariz` | `app_cfg.diariz_queue` | `trans_queue` |
| `WorkerTrans` | `app_cfg.trans_queue` | `dubb_queue` |
| `WorkerDubb` | `app_cfg.dubb_queue` | `align_queue` |
| `WorkerAlign` | `app_cfg.align_queue` | `assemb_queue` |
| `WorkerAssemb` | `app_cfg.assemb_queue` | `taskdone_queue` |

Sources: [videotrans/task/job.py:69-205](), [videotrans/task/trans_create.py:31-64]()

## Provider Factory Pattern

The application uses a dynamic loading (lazy loading) pattern to instantiate service providers for TTS, STT, and Translation. This is managed by the `get_class` function in the root package.

```mermaid
graph TD
    subgraph "Factory Logic (videotrans/__init__.py)"
        GC["get_class(channel_id, provider_type)"]
        LOAD["importlib.import_module"]
        CACHE["_loaded_modules dict"]
    end

    subgraph "Code Entities"
        CP["ChannelProvider dataclass"]
        TTS_P["videotrans.TTS.xxx"]
        STT_P["videotrans.STT.xxx"]
        TRANS_P["videotrans.translator.xxx"]
    end

    GC --> CACHE
    CACHE -- "Not Found" --> LOAD
    LOAD --> TTS_P
    LOAD --> STT_P
    LOAD --> TRANS_P
    LOAD -- "Success" --> CACHE
```

Sources: [videotrans/__init__.py:11-36](), [videotrans/task/job.py:10-10]()

## Execution Modes

The architecture supports three primary execution modes:

1.  **Batch Processing (Multi-Video)**: Uses the `Worker` threads in `job.py` to process multiple videos concurrently across a pool of workers. [videotrans/task/job.py:206-235]()
2.  **Interactive (Single-Video)**: Uses `videotrans/task/only_one.py`. This mode includes explicit pause points where the UI waits for user input (e.g., `edit_subtitle_source`, `edit_subtitle_target`) before proceeding to the next stage. [videotrans/task/only_one.py:17-132]()
3.  **CLI Mode**: Minimalist orchestration for headless environments, bypassing the Qt signal system where possible. [videotrans/task/trans_create.py:164-165]()

## Crash Isolation and Subprocesses

To ensure stability when running heavy AI models (which may leak memory or crash), pyvideotrans uses the `GlobalProcessManager` to execute tasks in isolated subprocesses using the `spawn` context.

```mermaid
graph LR
    subgraph "Main Process (Qt UI)"
        TC["TransCreate"]
        GPM["GlobalProcessManager"]
    end

    subgraph "Subprocess Pool (Isolated)"
        P1["Process 1: Whisper Inference"]
        P2["Process 2: Spleeter Separation"]
        P3["Process 3: LLM Rephrase"]
    end

    TC -- "submit_task_gpu" --> GPM
    GPM -- "apply_async" --> P1
    GPM -- "maxtasksperchild=1" --> P2
```

Sources: [videotrans/process/signelobj.py:24-115](), [videotrans/task/speech2text.py:103-104]()

## Configuration Layers

The system state is divided into three distinct layers:
*   **AppSettings (`settings`)**: Persistent user preferences (e.g., UI theme, default paths) stored in `cfg.json`. [videotrans/configure/config.py:24-24]()
*   **AppParams (`params`)**: Service-specific credentials and parameters (e.g., API keys, model names) stored in `params.json`. [videotrans/configure/config.py:24-24]()
*   **AppCfg (`app_cfg`)**: Runtime-only state, including task queues, hardware detection results (`NVIDIA_GPU_NUMS`), and stop signals. [videotrans/configure/config.py:24-24]()

Sources: [videotrans/configure/config.py:21-25](), [videotrans/mainwin/main_win.py:137-171]()

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/configure/base.py](videotrans/configure/base.py)
- [videotrans/configure/config.py](videotrans/configure/config.py)
- [videotrans/process/stt_fun.py](videotrans/process/stt_fun.py)
- [videotrans/translator/_openaicompat.py](videotrans/translator/_openaicompat.py)
- [videotrans/ui/setini.py](videotrans/ui/setini.py)

</details>



The Core System provides the foundational infrastructure that powers pyvideotrans. It encompasses configuration management, application lifecycle orchestration, global state coordination, and essential utility functions that all other components depend on.

## System Overview

The Core System consists of foundational components that establish the runtime environment and provide essential services to all application modules.

### Core System Architecture

```mermaid
graph TD
    subgraph "Core Foundational Systems"
        ConfigSys["config.py"]
        SignalSys["signal_hub.py"] 
        BaseSys["base.py"]
    end
    
    subgraph config_py_module ["videotrans/configure/config.py"]
        AppCfg["AppCfg (Runtime State)"]
        AppSettings["AppSettings (cfg.json)"]
        AppParams["AppParams (params.json)"]
        _set_env["_set_env()"]
        _set_logs["_set_logs()"]
    end
    
    subgraph signal_hub_module ["videotrans/configure/signal_hub.py"]
        SignalHub["SignalHub (Singleton)"]
        push_queue["push_queue()"]
    end
    
    subgraph base_module ["videotrans/configure/base.py"]
        BaseCon["BaseCon (Proxy/Signal Utils)"]
        _signal_of_process["_signal_of_process()"]
    end
    
    ConfigSys --> SignalSys
    BaseSys --> ConfigSys
    
    subgraph "Application Layers"
        UI["UI (MainWindow/setini)"]
        Tasks["Tasks (Worker/TransCreate)"]
        Process["Process (stt_fun/tts_fun)"]
    end
    
    ConfigSys --> UI
    ConfigSys --> Tasks
    SignalSys --> UI
    BaseSys --> Tasks
    Tasks --> Process
```

Sources: [videotrans/configure/config.py:1-250](), [videotrans/configure/signal_hub.py:1-60](), [videotrans/configure/base.py:1-100]()

## Configuration and State Management

The configuration system in `videotrans/configure/config.py` serves as the central state manager. It separates persistent settings from volatile runtime state using structured classes.

### Configuration Hierarchy

*   **AppSettings (`cfg.json`)**: Persistent application-wide settings such as video quality, thread counts, and UI language. [videotrans/configure/config.py:321-350]()
*   **AppParams (`params.json`)**: User-specific service credentials (API keys) and provider endpoints. [videotrans/configure/config.py:415-430]()
*   **AppCfg**: A dataclass holding volatile runtime state, including processing queues, active task UUIDs, and the soft-exit flag. [videotrans/configure/config.py:154-205]()

For a deep dive into the initialization flow and localization, see **[Configuration System](#2.1)**.

## Application Lifecycle and Task Flow

The application manages complex multi-stage tasks through a 9-stage worker queue system defined in `AppCfg`.

### Global Processing Queues
The system coordinates data movement through these sequential `queue.Queue` objects:
1.  `prepare_queue`: Initial media extraction.
2.  `regcon_queue`: Speech-to-text.
3.  `diariz_queue`: Speaker identification.
4.  `trans_queue`: Text translation.
5.  `dubb_queue`: Text-to-speech generation.
6.  `align_queue`: Audio-video synchronization.
7.  `regcon2_queue`: Second-pass recognition (optional).
8.  `assemb_queue`: Final video muxing.
9.  `taskdone_queue`: Cleanup and notification.

Sources: [videotrans/configure/config.py:179-187]()

The transition from startup (via `sp.py`) to the main execution loop is detailed in **[Application Bootstrap and Flow](#2.2)**.

## Messaging and Error Handling

PyVideoTrans uses a centralized messaging system to bridge the gap between heavy-lifting background threads and the PySide6 UI.

### Messaging and Signal Components

| Component | Role | Source |
|-----------|------|--------|
| `SignalHub` | A singleton that emits Qt signals (`update_data`) to the UI. | [videotrans/configure/signal_hub.py:11-20]() |
| `SignMsg` | A dataclass defining the structure of messages (type, uuid, text, etc.). | [videotrans/task/taskcfg.py:30-45]() |
| `VideoTransError` | The base class for the application's exception hierarchy. | [videotrans/configure/excepts.py:1-50]() |

### Cross-Thread Communication
Background tasks invoke `push_queue(uuid, SignMsg)` to send status updates. The UI listens to the `SignalHub` to update progress bars and logs in real-time. [videotrans/configure/signal_hub.py:44-58]()

For details on the exception hierarchy and signal routing, see **[Exception Handling and Signal System](#2.3)**.

## Utility Infrastructure

The application relies on a robust set of utilities for media manipulation and system environment setup.

### Environment and Logging
Upon startup, the system configures essential environment variables for hardware acceleration (CUDA, MPS) and initializes a dual-destination logging system (file and console).
Sources: [videotrans/configure/config.py:44-91]()

### Base Foundations
The `BaseCon` class provides shared functionality for tasks, including:
*   **Proxy Management**: Automatic detection and setting of system proxies. [videotrans/configure/base.py:75-95]()
*   **Process Signaling**: Monitoring log files from subprocesses to relay progress back to the main UI. [videotrans/configure/base.py:170-210]()
*   **Media Conversion**: Standardizing synthesized audio to 48k WAV for downstream processing. [videotrans/configure/base.py:99-125]()

## Child Pages

- **[Configuration System](#2.1)**: AppCfg, AppSettings, AppParams, and localization.
- **[Application Bootstrap and Flow](#2.2)**: Startup sequence, Worker thread management, and lifecycle.
- **[Exception Handling and Signal System](#2.3)**: SignalHub, SignMsg, and the VideoTransError hierarchy.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/configure/config.py](videotrans/configure/config.py)
- [videotrans/task/taskcfg.py](videotrans/task/taskcfg.py)
- [videotrans/ui/setini.py](videotrans/ui/setini.py)
- [videotrans/winform/setini.py](videotrans/winform/setini.py)

</details>



The Configuration System serves as the central hub for managing all application settings, runtime state, and global parameters in pyvideotrans. This system handles persistent user preferences, API configurations, processing queues, path management, and application state coordination across all components.

## System Overview

The configuration system is implemented as a centralized module that provides global access to settings, state, and resources. It manages persistent configuration via `AppSettings` (stored in `cfg.json`) and `AppParams` (stored in `params.json`), while runtime state is handled by the `AppCfg` dataclass.

### Entity Mapping: Configuration Space
The following diagram maps high-level system concepts to their specific code implementations.

```mermaid
graph TB
    subgraph "Data Persistence"
        CFG_JSON["cfg.json"] -- "Loaded by" --> SETTINGS_OBJ["AppSettings class"]
        PARAMS_JSON["params.json"] -- "Loaded by" --> PARAMS_OBJ["AppParams class"]
    end
    
    subgraph "Runtime Coordination"
        APP_CFG["AppCfg dataclass"] -- "Manages" --> QUEUES["Queue instances"]
        APP_CFG -- "Tracks" --> STATUS["current_status"]
        APP_CFG -- "Stores" --> WINDOWS["child_forms dict"]
    end
    
    subgraph "Environment & Localization"
        INIT_ENV["_set_env()"] -- "Configures" --> OS_ENV["os.environ"]
        TR_FUNC["tr() function"] -- "Queries" --> TRANS_DICT["_transobj"]
        INIT_LANG["_init_language()"] -- "Detects" --> DEFAULELANG["defaulelang"]
    end

    SETTINGS_OBJ -.->|Singleton| SETTINGS_INST["settings"]
    PARAMS_OBJ -.->|Singleton| PARAMS_INST["params"]
    APP_CFG -.->|Singleton| APP_CFG_INST["app_cfg"]
```
**Code Entity Association**

Sources: [videotrans/configure/config.py:154-206](), [videotrans/configure/config.py:255-262](), [videotrans/configure/config.py:44-71]()

## Global Configuration Classes

### AppCfg (Runtime State)
The `AppCfg` dataclass manages non-persistent runtime data, including task queues for the 9-stage pipeline and cross-thread communication.

*   **Queues**: Includes `prepare_queue`, `regcon_queue`, `trans_queue`, `dubb_queue`, `align_queue`, `assemb_queue`, and `taskdone_queue` [videotrans/configure/config.py:179-187]().
*   **Status Flags**: `current_status` (e.g., "stop", "ing"), `exit_soft` for graceful shutdown, and `stoped_uuid_set` for task cancellation [videotrans/configure/config.py:162-175]().
*   **UI Registry**: `child_forms` dictionary tracks open specialized windows to prevent duplicate instances [videotrans/configure/config.py:170]().

### AppSettings (cfg.json)
Inheriting from `dict`, this class handles global application preferences. It automatically loads from `cfg.json` and provides a `save()` method to persist changes [videotrans/configure/config.py:255-262]().
*   **Initialization**: The `parse_init()` function merges default values with the user's JSON file [videotrans/configure/config.py:263-425]().
*   **Key Parameters**: Includes video encoding settings (`crf`, `preset`), UI language, and thread limits [videotrans/ui/setini.py:17-105]().

### AppParams (params.json)
This class manages service-specific parameters such as API keys, model selections, and custom prompts [videotrans/configure/config.py:495-502]().
*   **API Management**: Stores keys for OpenAI, Azure, DeepL, etc. [videotrans/configure/config.py:510-600]().
*   **Prompt Templates**: Manages the templates used for LLM-based translation and rephrasing [videotrans/configure/config.py:650-700]().

Sources: [videotrans/configure/config.py:154-206](), [videotrans/configure/config.py:255-425](), [videotrans/configure/config.py:495-983]()

## Environment and Path Initialization

Upon import, `config.py` establishes the application environment and directory structure.

| Variable | Implementation | Purpose |
| :--- | :--- | :--- |
| `ROOT_DIR` | `Path(sys.executable).parent` (Frozen) or `Path(__file__)` | Base path for all resources [videotrans/configure/config.py:33]() |
| `TEMP_ROOT` | `${ROOT_DIR}/tmp` | Root for temporary processing files [videotrans/configure/config.py:34]() |
| `LOGS_DIR` | `${ROOT_DIR}/logs` | Storage for daily log files [videotrans/configure/config.py:35]() |
| `_set_env()` | Function | Configures `os.environ` for FFmpeg paths, CUDA blocking, and proxy bypass [videotrans/configure/config.py:44-71]() |

Sources: [videotrans/configure/config.py:30-42](), [videotrans/configure/config.py:44-71]()

## Localization via tr()

The application uses a custom localization system based on JSON translation files located in `videotrans/language/` [videotrans/configure/config.py:97]().

1.  **Detection**: `_init_language()` determines the language using `PYVIDEOTRANS_LANG` environment variable, the `settings.lang` preference, or system locale [videotrans/configure/config.py:106-121]().
2.  **Loading**: Translation strings are loaded into a global `_transobj` dictionary [videotrans/configure/config.py:124-131]().
3.  **Usage**: The `tr(text)` function looks up the key in `_transobj`. If the key is missing, it returns the original text [videotrans/configure/config.py:246-252]().

Sources: [videotrans/configure/config.py:96-131](), [videotrans/configure/config.py:246-252]()

## Settings UI and Persistence Flow

User interaction with settings is primarily handled through the `SetINIForm` dialog.

```mermaid
sequenceDiagram
    participant User
    participant UI as SetINIForm (videotrans/ui/setini.py)
    participant Logic as winform/setini.py
    participant Settings as AppSettings (settings)
    participant Disk as cfg.json

    User->>UI: Modify Settings (e.g., CRF, Language)
    User->>UI: Click "Save"
    UI->>Logic: save() triggered
    Logic->>Logic: findChildren(QLineEdit, QCheckBox, etc.)
    Logic->>Settings: settings[name] = value
    Settings->>Settings: save()
    Settings->>Disk: json.dump()
    Logic->>UI: close()
```
**Settings Update Flow**

The `save()` function in `videotrans/winform/setini.py` uses Qt's introspection (`findChildren`) to map UI object names directly to keys in the `settings` object [videotrans/winform/setini.py:12-55]().

Sources: [videotrans/ui/setini.py:1-158](), [videotrans/winform/setini.py:12-55]()

## Task Configuration Dataclasses

Task-specific configuration is encapsulated in specialized dataclasses defined in `videotrans/task/taskcfg.py`. These objects are passed through the queues managed by `AppCfg`.

*   **TaskCfgBase**: Common attributes like `uuid`, `source_language_code`, and `cache_folder` [videotrans/task/taskcfg.py:92-119]().
*   **TaskCfgSTT**: Speech-to-Text parameters including `recogn_type` and `model_name` [videotrans/task/taskcfg.py:122-134]().
*   **TaskCfgTTS**: Text-to-Speech parameters including `voice_role`, `pitch`, and `voice_rate` [videotrans/task/taskcfg.py:138-149]().
*   **TaskCfgVTT**: The comprehensive configuration for Video Translation, inheriting from STT, TTS, and STS [videotrans/task/taskcfg.py:160-179]().

Sources: [videotrans/task/taskcfg.py:91-180]()

---

# Page: Application Bootstrap and Flow

# Application Bootstrap and Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cli.py](cli.py)
- [docs/architecture.md](docs/architecture.md)
- [sp.py](sp.py)
- [test.py](test.py)
- [videotrans/component/onlyone_set_recogn2.py](videotrans/component/onlyone_set_recogn2.py)
- [videotrans/mainwin/main_win.py](videotrans/mainwin/main_win.py)
- [videotrans/task/_base.py](videotrans/task/_base.py)
- [videotrans/task/dubbing.py](videotrans/task/dubbing.py)
- [videotrans/task/job.py](videotrans/task/job.py)
- [videotrans/task/mult_video.py](videotrans/task/mult_video.py)
- [videotrans/task/only_one.py](videotrans/task/only_one.py)
- [videotrans/task/speech2text.py](videotrans/task/speech2text.py)
- [videotrans/task/translate_srt.py](videotrans/task/translate_srt.py)

</details>



This document describes how the pyvideotrans application starts up, initializes its core components, and manages the overall execution flow from launch to task completion. It covers the bootstrap sequence, the transition from CLI/GUI entry points to the multi-worker thread system, and the application lifecycle management.

## Application Entry Point and Startup Sequence

The application supports two primary entry points: a graphical user interface (GUI) via `sp.py` and a command-line interface (CLI) via `cli.py`.

### GUI Entry Point (sp.py)

The GUI application starts through [sp.py:166-213](), which initializes the Qt environment and handles high-level process management.

```mermaid
graph TD
    subgraph "Process Initialization [sp.py]"
        START["Entry Point"] --> FREEZE["multiprocessing.freeze_support()"]
        FREEZE --> SPAWN["multiprocessing.set_start_method('spawn')"]
        SPAWN --> ATEXIT["atexit.register(cleanup)"]
        ATEXIT --> QTAPP["QApplication(sys.argv)"]
    end

    subgraph "Visual Bootstrap"
        QTAPP --> SPLASH["StartWindow (Splash Screen)"]
        SPLASH --> TIMER["QTimer.singleShot(100, initialize_full_app)"]
    end

    subgraph "App Initialization [initialize_full_app]"
        TIMER --> LOGS["Redirect sys.stdout/stderr to logs/"]
        LOGS --> ARGS["argparse.parse_known_args()"]
        ARGS --> STYLE["Load style.qss & darkstyle_rc"]
        STYLE --> MAINWIN["Instantiate MainWindow"]
        MAINWIN --> SHOW["MainWindow.show()"]
    end

    SHOW --> EXEC["app.exec()"]
```

**Sources:** [sp.py:166-173](), [sp.py:187-213](), [sp.py:119-164]()

### CLI Entry Point (cli.py)

The CLI provides a non-interactive way to execute tasks by mapping command-line arguments directly to task configurations.

```mermaid
graph LR
    CLI_START["cli.py main()"] --> PARSE["argparse.ArgumentParser"]
    PARSE --> TASK_TYPE{"--task type?"}
    TASK_TYPE -- "vtv" --> VTV["Video Translation Task"]
    TASK_TYPE -- "stt" --> STT["Speech Transcription Task"]
    TASK_TYPE -- "tts" --> TTS["Text-to-Speech Task"]
    VTV --> RUN["Execute via TransCreate"]
```

**Sources:** [cli.py:14-55]()

## Worker Thread Architecture

The application utilizes a multi-queue, multi-worker architecture to handle the 9-stage video processing pipeline. This is managed by `BaseWorker` subclasses in `videotrans/task/job.py`.

### The 9-Worker Pipeline

Upon startup, `MainWindow` calls `start_thread()` [videotrans/task/job.py:206](), which initializes the GPU/CPU limits and starts 9 distinct worker threads, each listening to a specific `queue.Queue` within the `app_cfg` singleton.

| Worker Class | Queue | Stage Purpose |
| :--- | :--- | :--- |
| `WorkerPrepare` | `app_cfg.prepare_queue` | Audio extraction and pre-processing [videotrans/task/job.py:69-71]() |
| `WorkerRegcon` | `app_cfg.regcon_queue` | Speech-to-Text (ASR) [videotrans/task/job.py:90-92]() |
| `WorkerDiariz` | `app_cfg.diariz_queue` | Speaker Diarization [videotrans/task/job.py:104-106]() |
| `WorkerTrans` | `app_cfg.trans_queue` | Subtitle Translation [videotrans/task/job.py:125-127]() |
| `WorkerDubb` | `app_cfg.dubb_queue` | Text-to-Speech (TTS) [videotrans/task/job.py:144-146]() |
| `WorkerAlign` | `app_cfg.align_queue` | Audio-Video Synchronization [videotrans/task/job.py:158-160]() |
| `WorkerRegcon2Pass` | `app_cfg.regcon2_queue` | Secondary ASR for dubbing verification [videotrans/task/job.py:172-174]() |
| `WorkerAssemb` | `app_cfg.assemb_queue` | Final Muxing (FFmpeg) [videotrans/task/job.py:187-189]() |
| `WorkerTaskDone` | `app_cfg.taskdone_queue` | Cleanup and notification [videotrans/task/job.py:199-201]() |

### Thread Lifecycle and Soft-Exit

All workers inherit from `BaseWorker(QThread)`, which implements a `while True` loop [videotrans/task/job.py:23-37]().

1.  **Queue Polling**: Workers poll their respective queues with a 1-second timeout [videotrans/task/job.py:27]().
2.  **Soft-Exit Mechanism**: If `app_cfg.exit_soft` is set to `True`, the worker breaks the loop and terminates gracefully [videotrans/task/job.py:25]().
3.  **Task Routing**: Each `process_task` implementation determines the next queue to put the task into based on boolean flags (e.g., `should_trans`, `should_dubbing`) [videotrans/task/job.py:78-87]().

**Sources:** [videotrans/task/job.py:13-68](), [videotrans/task/job.py:223-233]()

## Application Lifecycle Management

### Initialization (MainWindow)

The `MainWindow` initialization sequence involves setting up the UI and verifying hardware capabilities.

```mermaid
graph TD
    subgraph "MainWindow.__init__ [videotrans/mainwin/main_win.py]"
        INIT["super().__init__()"] --> UI["setupUi(self)"]
        UI --> SET_DEF["QTimer.singleShot(200, _set_default)"]
        SET_DEF --> HW_CHECK["run_in_threadpool(tools.check_hw_on_start)"]
    end

    subgraph "_set_default Flow"
        HW_CHECK --> AI_LOADER["AiLoaderThread (Verify CUDA/Models)"]
        AI_LOADER --> START_WORKERS["_start_workers() -> start_thread()"]
        START_WORKERS --> FILL_UI["Populate ComboBoxes (TTS/ASR/MT)"]
    end
```

**Sources:** [videotrans/mainwin/main_win.py:38-77](), [videotrans/mainwin/main_win.py:80-108]()

### Processing Modes

The application operates in two distinct processing modes:

1.  **Batch Mode (Standard)**: Tasks are pushed into the `prepare_queue` and flow through the 9 workers asynchronously [videotrans/task/job.py:76-87]().
2.  **Single Video Mode (Interactive)**: Uses `videotrans/task/only_one.py`. This mode executes the entire `TransCreate` pipeline in a single thread but introduces "Pause Points" where the application waits for `app_cfg.task_countdown` to reach zero, allowing the user to manually edit subtitles or dubbing before proceeding [videotrans/task/only_one.py:53-61](), [videotrans/task/only_one.py:116-124]().

### Exit and Cleanup

The application handles exits via `atexit` and Qt's `closeEvent`.

1.  **Force Cleanup**: The `cleanup()` function in `sp.py` ensures the `QApplication` instance is quit and deleted [sp.py:47-54]().
2.  **Task Termination**: When a task is stopped, its UUID is added to `app_cfg.stoped_uuid_set` [videotrans/task/_base.py:130](). Workers check this set before processing any task to skip cancelled operations [videotrans/task/job.py:30-32]().
3.  **Resource Release**: The `set_end()` method handles the deletion of temporary cache folders [videotrans/task/_base.py:125-129]().

**Sources:** [sp.py:173](), [videotrans/task/job.py:25](), [videotrans/task/_base.py:113-130]()

---

# Page: Exception Handling and Signal System

# Exception Handling and Signal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_contants.py](tests/test_contants.py)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_excepts.py](tests/test_excepts.py)
- [tests/test_job_helpers.py](tests/test_job_helpers.py)
- [tests/test_mainwin_actions.py](tests/test_mainwin_actions.py)
- [videotrans/mainwin/_actions.py](videotrans/mainwin/_actions.py)
- [videotrans/process/signelobj.py](videotrans/process/signelobj.py)
- [videotrans/winform/fn_recogn.py](videotrans/winform/fn_recogn.py)

</details>



This document describes the internal mechanisms for error propagation and cross-thread communication in pyvideotrans. The system relies on a specialized exception hierarchy for task-level error management and a centralized Qt signal hub for asynchronous messaging between worker threads and the UI.

## Exception Hierarchy

The application defines a custom exception hierarchy to categorize errors occurring during the 9-stage video processing pipeline. This allows specific stages (Recognition, Translation, TTS) to throw errors that can be caught and handled by the task orchestration logic or displayed to the user with appropriate context.

### Core Exception Classes

All custom exceptions inherit from `VideoTransError`, which serves as the base class for application-specific failures.

| Class Name | Inheritance | Purpose |
|:---|:---|:---|
| `VideoTransError` | `Exception` | Base class for all pyvideotrans errors [tests/test_excepts.py:17-18](). |
| `TranslateSrtError` | `VideoTransError` | Raised when subtitle translation fails [tests/test_excepts.py:19-20](). |
| `DubbingSrtError` | `VideoTransError` | Raised during TTS or audio generation failures [tests/test_excepts.py:22-23](). |
| `SpeechToTextError` | `VideoTransError` | Raised when ASR/recognition fails or returns empty results [tests/test_excepts.py:25-26](). |
| `FFmpegError` | `VideoTransError` | Raised when an external FFmpeg process returns a non-zero exit code [tests/test_excepts.py:31-32](). |
| `LLMSegmentError` | `VideoTransError` | Raised when LLM-based sentence re-segmentation fails [tests/test_excepts.py:28-29](). |
| `StopTask` | `VideoTransError` | Signifies a user-initiated task cancellation [tests/test_excepts.py:34-35](). |
| `StopRetry` | `VideoTransError` | Used to break out of retry loops when an error is deemed unrecoverable [tests/test_excepts.py:37-38](). |

### Exception Mapping and Utilities

The system provides utilities to extract human-readable messages from caught exceptions, particularly useful for displaying errors in the GUI.

*   **`get_msg_from_except(e)`**: A mapper function that extracts the error message string from various exception types, ensuring that even standard Python exceptions (like `ValueError`) are formatted consistently for the UI [tests/test_excepts.py:95-108]().
*   **`NO_RETRY_EXCEPT`**: A tuple containing exception types that should immediately halt processing without attempting a retry, such as `ConnectionError` [tests/test_excepts.py:84-93]().

### Exception Data Flow

```mermaid
flowchart TD
    subgraph "Execution Space"
        Task["Task Worker Thread"]
        FFmpeg["FFmpeg Subprocess"]
        API["External API (TTS/Trans)"]
    end

    subgraph "Error Space"
        VE["VideoTransError"]
        FE["FFmpegError"]
        DE["DubbingSrtError"]
    end

    FFmpeg -- "Non-zero exit" --> FE
    API -- "Network/Auth failure" --> DE
    Task -- "Catch Exception" --> Mapper["get_msg_from_except()"]
    Mapper -- "String Message" --> SignalHub["SignalHub.uito.show_error"]
```
Sources: [tests/test_excepts.py:1-108]()

## Signal System and Messaging

Pyvideotrans uses a centralized signal management pattern to handle communication between non-GUI worker threads and the PySide6 main window. This is primarily managed via the `SignalHub` (often referred via the `uito` attribute in tasks).

### SignalHub and SignMsg

The system uses `SignMsg` to wrap messages sent from background tasks to the UI. This ensures a consistent data structure for updating progress bars, logs, and status labels.

*   **`SignMsg`**: A dataclass used to package task updates. It typically includes a `type` (e.g., 'logs', 'error', 'jindu', 'end') and a `text` payload [videotrans/winform/fn_recogn.py:32-59]().
*   **`SignThread`**: A helper class used in specialized windows (like the recognition toolbox) to bridge task signals to the local UI components [videotrans/winform/fn_recogn.py:165-167]().

### Message Types in `SignMsg`

| Type | Purpose | UI Action |
|:---|:---|:---|
| `logs` | General status updates | Updates the status label/log area [videotrans/winform/fn_recogn.py:55-56](). |
| `jindu` | Progress percentage | Updates the progress bar percentage [videotrans/winform/fn_recogn.py:57-58](). |
| `error` | Task failure details | Displays error in red and stops the execution toggle [videotrans/winform/fn_recogn.py:46-54](). |
| `subtitle` | Live transcription | Appends recognized text to a preview text box [videotrans/winform/fn_recogn.py:43-45](). |
| `replace` | Full text update | Clears and replaces the text box content [videotrans/winform/fn_recogn.py:40-42](). |
| `end` | Completion signal | Resets UI buttons and marks the task as done [videotrans/winform/fn_recogn.py:59-66](). |

### Cross-Thread Communication Flow

The following diagram illustrates how a background `SpeechToText` task communicates its progress back to the `fn_recogn` window.

```mermaid
sequenceDiagram
    participant W as Worker Thread (SpeechToText)
    participant S as SignThread (SignalHub)
    participant UI as WinObj (GUI)

    W->>S: emit SignMsg(type='jindu', text='50%')
    S->>UI: feed(dict)
    UI->>UI: Update percent variable
    
    W->>S: emit SignMsg(type='logs', text='Processing audio...')
    S->>UI: feed(dict)
    UI->>UI: winobj.loglabel.setText("50% Processing audio...")
    
    Note over W,UI: If an exception occurs
    W->>S: emit SignMsg(type='error', text='FFmpeg crash')
    S->>UI: feed(dict)
    UI->>UI: winobj.loglabel.setStyleSheet("color:#ff0000")
    UI->>UI: toggle_state(False)
```
Sources: [videotrans/winform/fn_recogn.py:28-66](), [videotrans/winform/fn_recogn.py:165-167]()

## Global Process Management

To prevent UI freezes and handle heavy AI model inference or FFmpeg processing, the application utilizes a `GlobalProcessManager`. This singleton manages process pools for CPU and GPU tasks, providing an additional layer of isolation where crashes in a subprocess do not terminate the main GUI.

### Process Pool Isolation

*   **CPU Pool**: Managed via `get_executor_cpu()`. The number of workers is dynamically calculated based on system memory and CPU count, capped at 8 [videotrans/process/signelobj.py:31-43]().
*   **GPU Pool**: Managed via `get_executor_gpu()`. By default, it limits to 1 worker per GPU to prevent VRAM exhaustion, unless `multi_gpus` is enabled in settings [videotrans/process/signelobj.py:46-61]().
*   **Memory Safety**: Both pools use `maxtasksperchild=1`, forcing the subprocess to exit and release all physical memory after completing a single task [videotrans/process/signelobj.py:71-86]().

### Subprocess Result Handling

The `AsyncResultFutureWrapper` class wraps the `multiprocessing.pool.AsyncResult` to provide a `.result()` method, making it compatible with code expecting a `concurrent.futures.Future` object [videotrans/process/signelobj.py:7-17]().

Sources: [videotrans/process/signelobj.py:24-113]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/component/__init__.py](videotrans/component/__init__.py)
- [videotrans/component/set_form.py](videotrans/component/set_form.py)
- [videotrans/mainwin/_actions.py](videotrans/mainwin/_actions.py)
- [videotrans/styles/style.qss](videotrans/styles/style.qss)
- [videotrans/ui/en.py](videotrans/ui/en.py)
- [videotrans/winform/fn_recogn.py](videotrans/winform/fn_recogn.py)

</details>



This page provides a technical overview of the PyVideoTrans user interface system. Built with **PySide6**, the GUI manages the orchestration of complex video translation workflows, providing a visual frontend for the underlying processing pipeline.

## Architecture Overview

The UI follows a structured hierarchy that separates visual layout from event handling and background task management.

**UI System Architecture**
```mermaid
graph TB
    subgraph "Application Entry"
        sp_py["sp.py<br/>Main Entry Point"]
        splash["StartWindow<br/>Splash Screen"]
    end
    
    subgraph "Main Interface"
        mainwin["MainWindow<br/>mainwin/_main_win.py"]
        ui_mainwindow["Ui_MainWindow<br/>ui/en.py"]
        winaction["WinAction<br/>mainwin/_actions.py"]
    end
    
    subgraph "Specialized Components"
        toolbox["Toolbox Windows<br/>winform/fn_*.py"]
        service_forms["Service Forms<br/>component/set_form.py"]
        reusable_widgets["Custom Widgets<br/>component/progressbar.py"]
    end
    
    subgraph "Signal & Task Layer"
        signal_hub["SignalHub<br/>Cross-thread Messaging"]
        worker_threads["Worker Threads<br/>Task Execution"]
    end

    sp_py --> splash
    splash --> mainwin
    mainwin --> ui_mainwindow
    mainwin --> winaction
    winaction --> worker_threads
    worker_threads --> signal_hub
    signal_hub --> mainwin
    mainwin -.-> toolbox
    mainwin -.-> service_forms
```

The system is organized into three primary layers:
1.  **UI Definition**: Layouts generated or written in Python using PySide6 widgets [videotrans/ui/en.py:11-200]().
2.  **Window Management**: The `MainWindow` class which handles initialization and signal binding [videotrans/mainwin/_main_win.py:24-441]().
3.  **Action Handling**: Logic controllers like `WinAction` that validate user input and dispatch tasks [videotrans/mainwin/_actions.py:22-100]().

Sources: [videotrans/ui/en.py:11-200](), [videotrans/mainwin/_main_win.py:24-441](), [videotrans/mainwin/_actions.py:22-100]()

## Core Components

### Main Window and Layout
The primary interface is a `QSplitter` based layout [videotrans/ui/en.py:26-32](). The left panel contains control groups for Speech Recognition, Translation, and TTS, while the right panel hosts the subtitle editing area.

*   **Control Panel**: Manages input video selection, service provider choices, and hardware acceleration settings [videotrans/ui/en.py:43-150]().
*   **Subtitle Area**: Uses `TextGetdir` for interactive subtitle display and manual correction [videotrans/ui/en.py:537-550]().
*   **Progress Area**: A dynamic `scroll_area` that populates with `ClickableProgressBar` instances as tasks are dispatched [videotrans/ui/en.py:591-600]().

For details on layout and styling, see [Main Window and Components](#3.1).

### Action and Event Logic
User interactions (button clicks, dropdown changes) are routed through `WinAction`. This class handles:
*   **Validation**: `check_start()` ensures all API keys and paths are valid before starting [videotrans/mainwin/_actions.py:568-708]().
*   **Dynamic UI Updates**: Changing the TTS provider via `tts_type_change()` automatically refreshes the `voice_role` list using `tools.role_menu` [videotrans/mainwin/_actions.py:162-174]().
*   **Task Dispatch**: Creates `Worker` or `MultVideo` instances and adds them to the `app_cfg.prepare_queue` [videotrans/mainwin/_actions.py:650-680]().

For details on event processing, see [Actions and Event Handling](#3.2).

### Specialized Windows and Forms
Beyond the main window, the application includes a suite of specialized forms:
*   **Toolbox**: Standalone utilities for tasks like "Speech to Text" (`fn_recogn.py`) or "Video + Subtitle" merging (`fn_videoandsrt.py`) [videotrans/winform/fn_recogn.py:6-20]().
*   **Service Configuration**: Over 30 forms (e.g., `ChatgptForm`, `AzureForm`) defined in `component/set_form.py` for configuring external providers [videotrans/component/set_form.py:100-200]().

For details on these windows, see [Specialized Windows and Forms](#3.3).

## UI-to-Code Mapping

The following diagram maps visual UI concepts to their respective code entities.

**Visual Entity to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language / UI Space"
        UI_Start["'Start' Button"]
        UI_Progress["Task Progress Bar"]
        UI_TTS_Select["TTS Engine Dropdown"]
        UI_Toolbox["'Video Toolbox' Menu"]
    end

    subgraph "Code Entity Space"
        Code_CheckStart["WinAction.check_start()"]
        Code_ProgressBar["ClickableProgressBar"]
        Code_TtsChange["WinAction.tts_type_change()"]
        Code_FnWin["fn_*.openwin()"]
    end

    UI_Start --> Code_CheckStart
    UI_Progress --> Code_ProgressBar
    UI_TTS_Select --> Code_TtsChange
    UI_Toolbox --> Code_FnWin
```

| UI Element | Code Reference | Location |
| :--- | :--- | :--- |
| **Main Layout** | `Ui_MainWindow` | [videotrans/ui/en.py:11]() |
| **Start Logic** | `WinAction.check_start()` | [videotrans/mainwin/_actions.py:568]() |
| **Progress UI** | `ClickableProgressBar` | [videotrans/component/progressbar.py]() |
| **API Forms** | `QDialogBase` / `set_form.py` | [videotrans/component/set_form.py:88]() |
| **Styling** | `style.qss` | [videotrans/styles/style.qss:1]() |

Sources: [videotrans/ui/en.py:11](), [videotrans/mainwin/_actions.py:568](), [videotrans/component/set_form.py:88](), [videotrans/styles/style.qss:1]()

---

# Page: Main Window and Components

# Main Window and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [videotrans/component/__init__.py](videotrans/component/__init__.py)
- [videotrans/component/progressbar.py](videotrans/component/progressbar.py)
- [videotrans/component/set_form.py](videotrans/component/set_form.py)
- [videotrans/mainwin/main_win.py](videotrans/mainwin/main_win.py)
- [videotrans/styles/style.qss](videotrans/styles/style.qss)
- [videotrans/task/dubbing.py](videotrans/task/dubbing.py)
- [videotrans/task/speech2text.py](videotrans/task/speech2text.py)
- [videotrans/task/translate_srt.py](videotrans/task/translate_srt.py)
- [videotrans/tts/_supertonic.py](videotrans/tts/_supertonic.py)
- [videotrans/ui/en.py](videotrans/ui/en.py)
- [videotrans/util/helper_supertonic.py](videotrans/util/helper_supertonic.py)

</details>



The Main Window is the primary interface in PyVideoTrans where users configure, execute, and monitor video translation operations. This central hub connects all subsystems (speech recognition, translation, text-to-speech, and video processing) into a unified control center.

## Interface Structure

The PyVideoTrans main window uses a `QSplitter` widget to create a resizable two-panel layout with comprehensive controls for video translation workflow.

### Core UI Components

| Component | Widget Type | Purpose |
|-----------|-------------|---------|
| `centralwidget` | QWidget | Main container widget |
| `splitter` | QSplitter | Horizontal divider between control and subtitle panels |
| `layoutWidget` | QWidget | Container for control panel |
| `statusBar` | QStatusBar | Bottom status information |
| `menuBar` | QMenuBar | Top menu access |
| `toolBar` | QToolBar | Quick access toolbar |

### Main Window Layout

```mermaid
graph TD
    MainWindow["MainWindow (QMainWindow + Ui_MainWindow)"]
    centralwidget["centralwidget (QWidget)"]
    splitter["splitter (QSplitter)"]
    layoutWidget["layoutWidget (Control Panel)"]
    verticalLayout_3["verticalLayout_3 (Control Stack)"]
    
    MainWindow --> centralwidget
    centralwidget --> horizontalLayout_7["Layout_7"]
    horizontalLayout_7 --> splitter
    
    splitter --> layoutWidget
    splitter --> subtitle_area["subtitle_area (TextGetdir)"]
    
    layoutWidget --> verticalLayout_3
    
    verticalLayout_3 --> row1["File Selection (horizontalLayout_6)"]
    verticalLayout_3 --> row2["Recognition (horizontalLayout_4)"]
    verticalLayout_3 --> row3["Translation (horizontalLayout_5)"]  
    verticalLayout_3 --> row4["TTS (horizontalLayout)"]
    verticalLayout_3 --> row5["Alignment (gaoji_layout_inner)"]
    verticalLayout_3 --> row6["Background (gaoji_layout_inner2)"]
    verticalLayout_3 --> row7["Process Controls (horizontalLayout_3)"]
    verticalLayout_3 --> scroll_area["scroll_area (QScrollArea)"]
    
    scroll_area --> processlayout["processlayout (QVBoxLayout)"]
```
Sources: [videotrans/ui/en.py:20-32](), [videotrans/ui/en.py:101-105](), [videotrans/ui/en.py:596-611]()

## Implementation Architecture

The `MainWindow` class inherits from `QMainWindow` and the generated `Ui_MainWindow`. It manages the lifecycle of worker threads and the UI state.

### Class Hierarchy and Relationships

```mermaid
classDiagram
    class QMainWindow
    class Ui_MainWindow
    class MainWindow {
        +win_action: WinAction
        +app_mode: str
        +worker_threads: list
        +current_rolelist: list
        +setupUi()
        +_set_default()
        +_start_workers()
    }
    
    class ClickableProgressBar {
        +progress_bar: QProgressBar
        +setPrecent(p)
        +setError(text)
        +setText(text)
    }

    class TextGetdir {
        <<Custom QPlainTextEdit>>
    }

    QMainWindow <|-- MainWindow
    Ui_MainWindow <|-- MainWindow
    MainWindow *-- ClickableProgressBar : dynamic creation
    MainWindow *-- TextGetdir : UI component
```
Sources: [videotrans/mainwin/main_win.py:35-48](), [videotrans/component/progressbar.py:12-26](), [videotrans/ui/en.py:603-605]()

## Reusable UI Components

### ClickableProgressBar
Located in `videotrans/component/progressbar.py`, this component wraps a `QProgressBar` and provides advanced status reporting. It handles:
- **Percentage Updates**: `setPrecent(p)` updates the bar and format string [videotrans/component/progressbar.py:70-79]().
- **Status Messaging**: `setText(text)` updates the duration and message labels [videotrans/component/progressbar.py:91-102]().
- **Error Handling**: `setError(text)` changes the visual state to indicate failure [videotrans/component/progressbar.py:82-88]().
- **Interactive Opening**: Clicking the bar after completion opens the target directory via `QDesktopServices` [videotrans/component/progressbar.py:105-109]().

### TextGetdir
A specialized `QPlainTextEdit` used for the `subtitle_area` [videotrans/ui/en.py:603-605](). It is designed to handle SRT content and supports drag-and-drop file operations (inherited from `videotrans.component.controlobj.TextGetdir`).

## Control Panel Sections

### File and Task Management (`horizontalLayout_6`)
Controls basic file input and global task behavior.
- `btn_get_video`: Triggers file/folder selection [videotrans/ui/en.py:47-49]().
- `select_file_type`: Toggles between selecting individual files or entire folders [videotrans/ui/en.py:63-66]().
- `clear_cache`: If checked, deletes intermediate recognized/translated files from previous runs [videotrans/ui/en.py:55-60]().
- `shutdown`: Triggers system shutdown upon task completion [videotrans/ui/en.py:90-94]().

### Speech Recognition (`horizontalLayout_4`)
- `recogn_type`: Selects the ASR engine (e.g., Faster-Whisper, OpenAI API) [videotrans/ui/en.py:113-117]().
- `model_name`: Selects specific models (e.g., `large-v3`, `base`) [videotrans/ui/en.py:122-124]().
- `rephrase`: Options for "Default sentence" or "LLM Rephrase" to improve segmentation [videotrans/ui/en.py:126-129]().
- `recogn2pass`: Secondary recognition of the final dubbed audio to ensure subtitle alignment [videotrans/ui/en.py:135-138]().

### Translation and Language (`horizontalLayout_5`)
- `translate_type`: Provider selection (e.g., Google, ChatGPT, DeepL) [videotrans/ui/en.py:158-160]().
- `source_language` / `target_language`: ComboBoxes populated from `LANGNAME_DICT` [videotrans/mainwin/main_win.py:82-84]().

### Text-to-Speech (`horizontalLayout`)
- `tts_type`: Provider selection [videotrans/ui/en.py:215-217]().
- `voice_role`: Dynamically populated list of voices based on `tts_type` and `target_language` [videotrans/mainwin/main_win.py:116]().
- `voice_rate`, `volume_rate`, `pitch_rate`: Fine-grained control over speech synthesis parameters [videotrans/ui/en.py:230-256]().

## Specialized Windows and Lazy Loading

The application uses a registry of forms in `videotrans/component/set_form.py`. These forms (e.g., `BaiduForm`, `ChatGPTForm`, `AzureTTSForm`) are inherited from `QDialogBase` and specific UI classes [videotrans/component/set_form.py:100-200]().

The `WinAction` class (not shown in provided snippets but referenced) typically handles the instantiation of these forms when users click settings icons or menu items.

## Dark Theme and Styling

The application implements a comprehensive dark theme via a QSS (Qt Style Sheet) system.

### Styling System (`videotrans/styles/style.qss`)
The styling defines the visual identity of the application:
- **Global Colors**: Uses `#19232D` for backgrounds and `#DFE1E2` for text [videotrans/styles/style.qss:17-23]().
- **Selection State**: Highlighted items use `#346792` [videotrans/styles/style.qss:21]().
- **Custom ScrollBars**: Styled with specific handles and borders to match the dark aesthetic [videotrans/styles/style.qss:105-115]().
- **Progress Bar Styling**: Specifically styled for the `ClickableProgressBar` to ensure visibility within the dark theme [videotrans/component/progressbar.py:30-43]().

### Dynamic Styling
Styles are applied during initialization. The `MainWindow` sets its icon from the styles directory [videotrans/mainwin/main_win.py:56](). Custom components like the progress bar have their QSS embedded to maintain look-and-feel regardless of parent container changes [videotrans/component/progressbar.py:30]().

Sources: [videotrans/ui/en.py:11-32](), [videotrans/mainwin/main_win.py:35-60](), [videotrans/component/progressbar.py:12-45](), [videotrans/styles/style.qss:1-120]()

---

# Page: Actions and Event Handling

# Actions and Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/component/onlyone_set_editdubb.py](videotrans/component/onlyone_set_editdubb.py)
- [videotrans/component/onlyone_set_recogn.py](videotrans/component/onlyone_set_recogn.py)
- [videotrans/component/onlyone_set_role.py](videotrans/component/onlyone_set_role.py)
- [videotrans/component/textmatching.py](videotrans/component/textmatching.py)
- [videotrans/mainwin/_actions.py](videotrans/mainwin/_actions.py)
- [videotrans/winform/fn_recogn.py](videotrans/winform/fn_recogn.py)

</details>



This document covers how user interactions are processed within the pyvideotrans GUI system. The action handling system manages the flow from user inputs (clicks, text changes, selections) through validation pipelines, task dispatching via UUID-based tracking, and signal routing for real-time UI updates.

## Architecture Overview

The action handling system is built around PySide6's signal-slot mechanism and follows a centralized controller pattern where most user interactions are routed through `WinAction` and its base class `WinActionBase`.

### Core Action Handler Architecture

```mermaid
graph TD
    MainWindow["MainWindow<br/>_main_win.py"] --> WinAction["WinAction<br/>_actions.py"]
    WinAction --"Inherits"--> WinActionBase["WinActionBase<br/>_actions_base.py"]
    
    MainWindow --> |"Signal Connections"| SignalSlots["Qt Signal/Slot System"]
    SignalSlots --> WinAction
    
    WinAction --> ConfigSystem["config.py<br/>Global State"]
    WinAction --> ValidationLayer["check_start() pipeline"]
    WinAction --> BackgroundTasks["Worker Threads"]
    
    WinActionBase --> CUDA["CUDA Detection"]
    WinActionBase --> Proxy["Proxy Management"]
    WinActionBase --> FileSel["File Selection Utilities"]
```

Sources: [videotrans/mainwin/_actions.py:21-22](), [videotrans/mainwin/_actions_base.py:16-18](), [videotrans/mainwin/_main_win.py:248-277]()

## Task Validation and Dispatch

The `WinAction.check_start()` method serves as the primary validation pipeline before any video processing task is dispatched to the worker queues.

### The check_start() Validation Pipeline

Before execution, the system performs a multi-stage check of the current configuration:

1.  **File Selection**: Ensures at least one video or audio file is selected [videotrans/mainwin/_actions.py:567-570]().
2.  **Proxy Check**: Validates proxy settings if enabled [videotrans/mainwin/_actions.py:575-581]().
3.  **Recognition Check**: Verifies speech recognition settings and model availability [videotrans/mainwin/_actions.py:586-591]().
4.  **Translation Check**: Checks if translation is required and if the selected provider supports the target language [videotrans/mainwin/_actions.py:596-601]().
5.  **TTS Check**: Validates Text-to-Speech settings, including voice role selection [videotrans/mainwin/_actions.py:603-608]().
6.  **CUDA Detection**: If hardware acceleration is enabled, it checks for compatible NVIDIA drivers and libraries [videotrans/mainwin/_actions_base.py:245-259]().

### Task Dispatch via create_btns()

Once validation passes, `create_btns()` is called to initialize the task UI and dispatch work:

*   **UUID Generation**: Each video file is assigned a unique `uuid` for tracking across different processing stages [videotrans/mainwin/_actions.py:710-718]().
*   **Progress Bar Creation**: A `ClickableProgressBar` is dynamically created for each task and added to the `processlayout` [videotrans/mainwin/_actions.py:720-735]().
*   **Queue Injection**: Tasks are wrapped in `TaskCfg` objects and placed into `app_cfg.prepare_queue` for worker consumption [videotrans/mainwin/_actions.py:740-752]().

## Signal Routing and Data Updates

The application uses a centralized `update_data()` method to route signals from background workers back to the UI.

### update_data() Signal Routing

The `update_data()` function processes `SignMsg` objects emitted by workers:

| Message Type | UI Action | Code Reference |
| :--- | :--- | :--- |
| `logs` | Updates the status label for a specific task UUID | [videotrans/mainwin/_actions.py:840-845]() |
| `jindu` | Updates the `ClickableProgressBar` percentage | [videotrans/mainwin/_actions.py:846-851]() |
| `error` | Displays error message and stops task countdown | [videotrans/mainwin/_actions.py:852-865]() |
| `subtitle` | Appends generated subtitles to the main text area | [videotrans/mainwin/_actions.py:870-875]() |
| `end` | Marks the specific task as complete in the UI | [videotrans/mainwin/_actions.py:890-900]() |

### UUID-Based Task Tracking

Because the application supports batch processing, signals must be routed to the correct UI component. This is achieved by mapping task UUIDs to their corresponding widgets in the `self.processbtns` dictionary [videotrans/mainwin/_actions.py:38-39]().

```mermaid
sequenceDiagram
    participant Worker as Worker Thread
    participant Hub as SignalHub
    participant UI as WinAction.update_data()
    participant Bar as ClickableProgressBar
    
    Worker->>Hub: emit(SignMsg(uuid="abc-123", type="jindu", text="45%"))
    Hub->>UI: update_data(msg)
    UI->>UI: Find bar = self.processbtns["abc-123"]
    UI->>Bar: setValue(45)
```

Sources: [videotrans/mainwin/_actions.py:846-851](), [videotrans/task/taskcfg.py:17-25]()

## WinActionBase Utilities

The `WinActionBase` class provides common utility functions used across various windows and forms.

*   **Proxy Management**: `set_proxy()` handles the application-wide proxy configuration, including auto-detection of system settings and credential formatting [videotrans/mainwin/_actions_base.py:164-210]().
*   **CUDA Detection**: `check_cuda()` verifies the presence of `cublas64_11.dll` or `cublas64_12.dll` on Windows to ensure local Whisper models can run on the GPU [videotrans/mainwin/_actions_base.py:245-259]().
*   **Retry Logic**: Implements basic retry mechanisms for network-dependent actions like fetching voice lists or connecting to translation APIs.

## Interactive Event Handling in Specialized Forms

Beyond the main window, specialized forms like `EditRecognResultDialog` and `SpeakerAssignmentDialog` implement interactive event handling for proofreading.

### Proofreading Countdown and Interruption
These dialogs often feature a countdown timer that automatically proceeds to the next step unless interrupted by the user.
*   **stop_countdown()**: Triggered when a user clicks the countdown button, stopping the `QTimer` and allowing manual editing [videotrans/component/onlyone_set_recogn.py:45-50]().
*   **load_table()**: Uses a high-performance loading strategy for SRT data into `QTableWidget` to ensure UI responsiveness during large file processing [videotrans/component/onlyone_set_recogn.py:116-125]().

### Bulk Text Operations
Forms include "Find and Replace" functionality that interacts directly with the underlying data model:
*   **replace_text()**: Iterates through the `QTableWidget` rows, performing regex or string replacement on subtitle text and updating the internal `srt_list_dict` [videotrans/component/onlyone_set_recogn.py:63-69]().

Sources: [videotrans/component/onlyone_set_recogn.py:45-125](), [videotrans/component/onlyone_set_role.py:87-92]()

---

# Page: Specialized Windows and Forms

# Specialized Windows and Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/ui/azure.py](videotrans/ui/azure.py)
- [videotrans/ui/chatgpt.py](videotrans/ui/chatgpt.py)
- [videotrans/ui/elevenlabs.py](videotrans/ui/elevenlabs.py)
- [videotrans/ui/formatcover.py](videotrans/ui/formatcover.py)
- [videotrans/ui/gemini.py](videotrans/ui/gemini.py)
- [videotrans/ui/info.py](videotrans/ui/info.py)
- [videotrans/ui/subtitlescover.py](videotrans/ui/subtitlescover.py)
- [videotrans/ui/vasrt.py](videotrans/ui/vasrt.py)
- [videotrans/ui/videoandaudio.py](videotrans/ui/videoandaudio.py)
- [videotrans/winform/__init__.py](videotrans/winform/__init__.py)
- [videotrans/winform/fn_subtitlescover.py](videotrans/winform/fn_subtitlescover.py)
- [videotrans/winform/fn_vas.py](videotrans/winform/fn_vas.py)
- [videotrans/winform/fn_videoandaudio.py](videotrans/winform/fn_videoandaudio.py)
- [videotrans/winform/fn_videoandsrt.py](videotrans/winform/fn_videoandsrt.py)
- [videotrans/winform/fn_watermark.py](videotrans/winform/fn_watermark.py)
- [videotrans/winform/gemini.py](videotrans/winform/gemini.py)

</details>



## Overview

PyVideoTrans provides a suite of specialized windows and forms that extend the core video translation pipeline. These components include a **Video Toolbox** for standalone media operations (merging, splitting, format conversion), **Configuration Forms** for over 30 external AI services (LLMs, TTS, ASR), and a **Lazy-Loading Registry** pattern that optimizes memory usage by only importing window modules when requested.

Sources: [videotrans/winform/__init__.py:3-68](), [videotrans/winform/fn_vas.py:18-41]()

## Lazy-Loading Registry Pattern

To maintain a responsive UI and low memory footprint, the application uses a dynamic import registry in `videotrans/winform/__init__.py`. Instead of importing all 60+ UI modules at startup, they are mapped in a dictionary and loaded on demand.

### Implementation Flow

```mermaid
sequenceDiagram
    participant UI as MainWindow/Toolbox
    participant Registry as winform.get_win(name)
    participant Loader as importlib
    participant Cache as _loaded_modules

    UI->>Registry: Request window "chatgpt"
    Registry->>Cache: Check if "chatgpt" exists
    alt Not Cached
        Registry->>Loader: import_module(".chatgpt")
        Loader-->>Registry: Module Object
        Registry->>Cache: Store Module
    end
    Registry-->>UI: Return Module
    UI->>UI: Call module.openwin()
```

### Key Registry Components
- **`_module_map`**: A dictionary mapping logical names (e.g., `"azuretts"`) to their relative file paths (e.g., `".azuretts"`). [videotrans/winform/__init__.py:3-68]()
- **`get_win(name)`**: The entry point for retrieving a window module. It uses `importlib.import_module` for lazy loading. [videotrans/winform/__init__.py:73-90]()
- **`_loaded_modules`**: A local cache to ensure each module is only imported once. [videotrans/winform/__init__.py:70]()

Sources: [videotrans/winform/__init__.py:1-90]()

## Video Toolbox (Media Utilities)

The toolbox consists of several specialized utilities found in the `fn_` prefixed modules. These provide standalone functionality for users who do not need the full translation pipeline.

### Video/Audio/Subtitle Merge (`fn_vas`)
This tool allows users to combine a video file with external audio and subtitles. It handles complex synchronization logic, such as video freeze-frames or audio time-stretching if durations do not match.

- **Data Flow**: The UI (`Ui_vasrt`) collects file paths and settings, then spawns a `CompThread` to execute FFmpeg commands. [videotrans/winform/fn_vas.py:22-41]()
- **Audio Processing**:
    - **Truncate**: Cuts audio to match video length. [videotrans/winform/fn_vas.py:103-108]()
    - **Auto Accelerate**: Uses `tools.change_speed_rubberband` to stretch audio. [videotrans/winform/fn_vas.py:109-112]()
    - **Video Copy (Freeze)**: If audio is longer, it creates a `novoice_mp4` and uses FFmpeg `tpad` to freeze the last frame. [videotrans/winform/fn_vas.py:157-170]()

### Subtitle Format Converter (`fn_subtitlescover`)
A utility to batch convert between SRT, ASS, VTT, and TXT formats.
- **Implementation**: It uses `tools.runffmpeg` for most conversions, but implements custom logic for `TXT` extraction by parsing SRT lines and joining the text segments. [videotrans/winform/fn_subtitlescover.py:35-52]()

Sources: [videotrans/winform/fn_vas.py:1-170](), [videotrans/winform/fn_subtitlescover.py:16-65](), [videotrans/ui/vasrt.py:12-172]()

## Service Configuration Forms

PyVideoTrans supports a vast array of external providers. Each provider has a dedicated configuration form (e.g., `ChatgptForm`, `AzureForm`, `GeminiForm`) to manage API keys, model selections, and prompts.

### Common Form Structure
Most configuration forms follow a standardized pattern for consistency:
1. **`setupUi`**: Defines the layout, input fields (QLineEdit), and dropdowns (QComboBox).
2. **`update_ui`**: Loads existing values from `params.json` and `cfg.json` into the form fields. [videotrans/ui/chatgpt.py:124-135]()
3. **`test`**: Executes a sample request (via `TestSrtTrans`) to verify credentials before saving. [videotrans/winform/gemini.py:15-33]()
4. **`save`**: Persists values back to `params` and closes the window. [videotrans/winform/gemini.py:35-54]()

### Form Comparison Table

| Form Class | Key Fields | Special Features |
|:---|:---|:---|
| `Ui_chatgptform` | API URL, SK, Model, Max Token | Custom prompt template editing. [videotrans/ui/chatgpt.py:30-120]() |
| `Ui_geminiform` | Gemini Key, Thinking Budget, TTS Model | Integration for Gemini's built-in TTS. [videotrans/ui/gemini.py:22-132]() |
| `Ui_azureform` | API URL, SK, API Version, Model | Support for Azure's specific preview versions. [videotrans/ui/azure.py:50-66]() |
| `Ui_elevenlabsform` | API_KEY, TTS Model | "Test & get roles" button to fetch available voices. [videotrans/ui/elevenlabs.py:12-89]() |

Sources: [videotrans/ui/chatgpt.py:1-153](), [videotrans/ui/gemini.py:1-165](), [videotrans/ui/azure.py:1-142](), [videotrans/ui/elevenlabs.py:1-89]()

## Information and Donation Form

The `Ui_infoform` handles application metadata and community support.
- **Dynamic Updates**: It uses a `DownloadImg` (QThread) to fetch QR codes for donation (WeChat/Alipay) from a remote server, ensuring the UI remains responsive during network requests. [videotrans/ui/info.py:92-104]()
- **Version Tracking**: Displays current version and checks `app_cfg.new_version_pvt` for updates. [videotrans/ui/info.py:36-40]()

Sources: [videotrans/ui/info.py:11-163]()

## Technical Architecture: Form to Code Mapping

This diagram bridges the visual form names to their underlying implementation classes and data persistence layers.

```mermaid
flowchart LR
    subgraph "UI Form Layer"
        F1["Ui_chatgptform"]
        F2["Ui_geminiform"]
        F3["Ui_vasrt"]
        F4["Ui_subtitlescover"]
    end

    subgraph "Code Entity Space"
        W1["winform/chatgpt.py"]
        W2["winform/gemini.py"]
        W3["winform/fn_vas.py"]
        W4["winform/fn_subtitlescover.py"]
    end

    subgraph "Data Persistence"
        P1[("params.json\n(API Keys)")]
        S1[("cfg.json\n(App Settings)")]
    end

    F1 <--> W1
    F2 <--> W2
    F3 <--> W3
    F4 <--> W4

    W1 --> P1
    W2 --> P1
    W3 --> S1
    W4 --> S1
```

Sources: [videotrans/winform/__init__.py:3-68](), [videotrans/winform/gemini.py:29-53](), [videotrans/ui/chatgpt.py:124-135]()

## Threading and Data Flow in Toolbox

Media processing in the toolbox is isolated in `QThread` subclasses to prevent GUI freezing.

```mermaid
flowchart TD
    subgraph "fn_vas.py"
        Start["openwin() -> winobj.start()"]
        Thread["CompThread(QThread)"]
        Run["CompThread.run()"]
        Post["CompThread.post()"]
    end

    subgraph "Signal Routing"
        Sig["Signal(SignMsg)"]
        Feed["feed(SignMsg)"]
    end

    subgraph "External Process"
        FF["tools.runffmpeg()"]
    end

    Start --> Thread
    Thread --> Run
    Run --> FF
    Run -- "Status Updates" --> Post
    Post --> Sig
    Sig --> Feed
    Feed -->|"Update UI Text"| UI["Label/Button"]
```

Sources: [videotrans/winform/fn_vas.py:22-72](), [videotrans/winform/fn_vas.py:73-204](), [videotrans/winform/fn_vas.py:246-278]()

---

# Page: Video Processing Pipeline

# Video Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/__init__.py](videotrans/__init__.py)
- [videotrans/component/onlyone_set_recogn2.py](videotrans/component/onlyone_set_recogn2.py)
- [videotrans/task/_base.py](videotrans/task/_base.py)
- [videotrans/task/job.py](videotrans/task/job.py)
- [videotrans/task/mult_video.py](videotrans/task/mult_video.py)
- [videotrans/task/only_one.py](videotrans/task/only_one.py)
- [videotrans/task/trans_create.py](videotrans/task/trans_create.py)
- [videotrans/util/tools.py](videotrans/util/tools.py)

</details>



This document describes the core video processing pipeline that transforms input videos into translated and dubbed output videos. The pipeline orchestrates speech recognition, translation, text-to-speech synthesis, and media processing to create fully localized video content.

For information about the main workflow orchestrator class, see [TransCreate Workflow Orchestration](#4.1). For details about media processing and FFmpeg integration, see [Media Processing and FFmpeg Integration](#4.2). For advanced synchronization techniques, see [Audio-Video Synchronization](#4.3).

## Pipeline Overview

The video processing pipeline consists of several main stages that transform a source video into a translated and dubbed target video. In the multi-video mode, these stages are orchestrated by a multi-worker queue architecture.

```mermaid
graph LR
    INPUT["Input Video"] --> PREPARE["WorkerPrepare<br/>prepare()"]
    PREPARE --> RECOGN["WorkerRegcon<br/>recogn()"]
    RECOGN --> DIARIZ["WorkerDiariz<br/>diariz()"]
    DIARIZ --> TRANS["WorkerTrans<br/>trans()"]
    TRANS --> DUBBING["WorkerDubb<br/>dubbing()"]
    DUBBING --> ALIGN["WorkerAlign<br/>align()"]
    ALIGN --> RECOGN2["WorkerRegcon2Pass<br/>recogn2pass()"]
    RECOGN2 --> ASSEMBLY["WorkerAssemb<br/>assembling()"]
    ASSEMBLY --> DONE["WorkerTaskDone<br/>task_done()"]
    
    subgraph "Support Services"
        RECOGNITION["Recognition Services<br/>BaseRecogn Providers"]
        TRANSLATOR["Translation Services<br/>BaseTrans Providers"]
        TTS["TTS Services<br/>BaseTTS Providers"]
        MEDIA["Media Processing<br/>FFmpeg Utilities"]
    end
    
    RECOGN -.-> RECOGNITION
    TRANS -.-> TRANSLATOR
    DUBBING -.-> TTS
    PREPARE -.-> MEDIA
    ASSEMBLY -.-> MEDIA
    
    subgraph "File Artifacts"
        SOURCE_WAV["source_wav<br/>Extracted Audio"]
        SOURCE_SRT["source_sub<br/>Recognized Subtitles"]
        TARGET_SRT["target_sub<br/>Translated Subtitles"]
        TARGET_WAV["target_wav<br/>Dubbed Audio"]
        NOVOICE_MP4["novoice_mp4<br/>Video Without Audio"]
        FINAL_MP4["targetdir_mp4<br/>Complete Output"]
    end
    
    PREPARE --> SOURCE_WAV
    PREPARE --> NOVOICE_MP4
    RECOGN --> SOURCE_SRT
    TRANS --> TARGET_SRT
    DUBBING --> TARGET_WAV
    ASSEMBLY --> FINAL_MP4
```

**Pipeline Stage Overview**

| Stage | Worker Class | Method | Purpose |
|-------|--------------|--------|---------|
| **Prepare** | `WorkerPrepare` | `prepare()` | Audio/video separation and info gathering |
| **Recognition** | `WorkerRegcon` | `recogn()` | Speech-to-text conversion (ASR) |
| **Diarization** | `WorkerDiariz` | `diariz()` | Speaker identification and assignment |
| **Translation** | `WorkerTrans` | `trans()` | Subtitle translation (MT) |
| **Dubbing** | `WorkerDubb` | `dubbing()` | Text-to-speech synthesis (TTS) |
| **Alignment** | `WorkerAlign` | `align()` | Audio-video synchronization and speed adjustment |
| **2nd Pass ASR** | `WorkerRegcon2Pass` | `recogn2pass()` | Recognition of dubbed audio for alignment verification |
| **Assembly** | `WorkerAssemb` | `assembling()` | Final muxing of audio, video, and subtitles |
| **Completion** | `WorkerTaskDone` | `task_done()` | Cleanup and success notification |

Sources: [videotrans/task/job.py:69-205](), [videotrans/task/trans_create.py:168-540]()

## TransCreate Orchestration

The `TransCreate` class (inheriting from `BaseTask`) serves as the primary task object containing the state and logic for a single video translation job. It encapsulates the `TaskCfgVTT` configuration and tracks the progress of subtitles and audio segments.

```mermaid
graph TB
    subgraph "TransCreate Entity"
        TC["TransCreate Class"]
        CFG["cfg: TaskCfgVTT"]
        S_SRT["source_srt_list: List"]
        T_SRT["target_srt_list: List"]
        Q_TTS["queue_tts: List"]
    end

    subgraph "Execution Logic (BaseTask Interface)"
        TC --> PREP["prepare()"]
        TC --> REC["recogn()"]
        TC --> DIA["diariz()"]
        TC --> TRA["trans()"]
        TC --> DUB["dubbing()"]
        TC --> ALI["align()"]
        TC --> ASM["assembling()"]
    end

    subgraph "Control Logic (Flags)"
        SR["should_recogn: bool"]
        ST["should_trans: bool"]
        SD["should_dubbing: bool"]
        SH["should_hebing: bool"]
    end

    CFG --> SR
    CFG --> ST
    CFG --> SD
    CFG --> SH
```

**Key TransCreate Attributes**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `cfg` | `TaskCfgVTT` | Dataclass holding all UI-passed parameters and calculated file paths |
| `video_info` | `Dict` | Metadata retrieved via `get_video_info()` (fps, codec, duration) |
| `source_srt_list` | `List[SrtItem]` | Internal representation of recognized subtitles |
| `target_srt_list` | `List[SrtItem]` | Internal representation of translated subtitles |
| `queue_tts` | `List[Dict]` | Queue of segments for TTS, including timing and role info |
| `should_dubbing` | `bool` | Calculated flag based on `voice_role` and `target_language_code` |

Sources: [videotrans/task/trans_create.py:31-63](), [videotrans/task/_base.py:14-32]()

## Data Flow and File Management

The pipeline manages a complex set of file artifacts within a dedicated cache folder (`self.cfg.cache_folder`) and a target directory (`self.cfg.target_dir`).

**File Path Configuration**

| File Type | Config Attribute | Purpose |
|-----------|------------------|---------|
| **Source Audio** | `cfg.source_wav` | PCM Wav extracted from video for ASR |
| **Source Subtitles** | `cfg.source_sub` | The `.srt` file generated after `recogn()` |
| **Target Subtitles** | `cfg.target_sub` | The `.srt` file generated after `trans()` |
| **Dubbed Audio** | `cfg.target_wav` | The combined dubbed audio file before muxing |
| **Silent Video** | `cfg.novoice_mp4` | Video stream extracted without audio for final assembly |
| **Final Output** | `cfg.targetdir_mp4` | The final localized video file |

Sources: [videotrans/task/trans_create.py:92-111]()

## Interactive Single-Video Mode

While the multi-worker queue handles batch processing, the `Worker` class in `videotrans/task/only_one.py` provides an interactive mode for single videos. This mode allows for human intervention at critical "pause points" to manually correct subtitles or audio before proceeding.

- **Pause Point 1**: After `recogn()` and `diariz()`. Allows editing the source subtitles.
- **Pause Point 2**: After `trans()`. Allows editing the target subtitles before TTS.
- **Pause Point 3**: After `dubbing()`. Allows checking and re-generating specific dubbed segments.
- **Pause Point 4**: After `recogn2pass()`. Allows final subtitle timing verification.

The interaction is managed via `app_cfg.task_countdown`, which holds the pipeline while the user interacts with dialogs like `EditRecognResultDialog2`.

Sources: [videotrans/task/only_one.py:53-125](), [videotrans/component/onlyone_set_recogn2.py:14-36]()

## Error Handling and Progress Tracking

The pipeline uses a robust error handling system defined in `BaseWorker`. When a stage fails, it captures the exception, maps it to a user-friendly message via `get_msg_from_except()`, and notifies the UI.

- **Progress Signals**: A background thread in `TransCreate` periodically emits progress updates to the UI based on `self.precent`.
- **Worker Isolation**: Each stage runs in its own `QThread` (multi-video) or a managed single thread (only-one), preventing UI freezes.
- **Cleanup**: On successful completion or fatal error, `set_end()` handles the deletion of the `cache_folder` if configured.

Sources: [videotrans/task/job.py:42-66](), [videotrans/task/trans_create.py:157-165](), [videotrans/task/_base.py:113-130]()

---

# Page: TransCreate Workflow Orchestration

# TransCreate Workflow Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [videotrans/__init__.py](videotrans/__init__.py)
- [videotrans/component/onlyone_set_recogn2.py](videotrans/component/onlyone_set_recogn2.py)
- [videotrans/mainwin/main_win.py](videotrans/mainwin/main_win.py)
- [videotrans/task/_base.py](videotrans/task/_base.py)
- [videotrans/task/dubbing.py](videotrans/task/dubbing.py)
- [videotrans/task/job.py](videotrans/task/job.py)
- [videotrans/task/mult_video.py](videotrans/task/mult_video.py)
- [videotrans/task/only_one.py](videotrans/task/only_one.py)
- [videotrans/task/speech2text.py](videotrans/task/speech2text.py)
- [videotrans/task/taskcfg.py](videotrans/task/taskcfg.py)
- [videotrans/task/trans_create.py](videotrans/task/trans_create.py)
- [videotrans/task/translate_srt.py](videotrans/task/translate_srt.py)
- [videotrans/util/tools.py](videotrans/util/tools.py)

</details>



This document covers the `TransCreate` class and its orchestration of the complete video translation workflow from input video to final translated output. The `TransCreate` class serves as the main workflow orchestrator that coordinates all processing stages including audio extraction, speech recognition, translation, text-to-speech, and final video assembly.

For information about individual service implementations, see [Speech Recognition System](#5) for recognition engines, [Translation System](#6) for translation services, and [Text-to-Speech System](#7) for TTS providers.

## Workflow Overview

The `TransCreate` class implements a sequential pipeline of processing stages, each with specific responsibilities and dependencies. The workflow is designed to handle various application modes including standard video translation, subtitle extraction, and background music separation.

```mermaid
graph TB
    subgraph "TransCreate Workflow Pipeline"
        INIT["__post_init__()<br/>Flag Calculation"]
        PREPARE["prepare()<br/>Stage 1: Media Separation"]
        RECOGN["recogn()<br/>Stage 2: Speech Recognition"]
        DIARIZ["diariz()<br/>Stage 3: Speaker Diarization"]
        TRANS["trans()<br/>Stage 4: Subtitle Translation"]
        DUBBING["dubbing()<br/>Stage 5: TTS Generation"]
        ALIGN["align()<br/>Stage 6: Sync & Speed Adjustment"]
        RECOGN2["recogn2pass()<br/>Stage 7: Dubbing Verification"]
        ASSEMBLY["assembling()<br/>Stage 8: Final Assembly"]
        DONE["task_done()<br/>Stage 9: Finalization"]
    end
    
    subgraph "External Services"
        RECOGNITION_SERVICES["videotrans.recognition.run()"]
        TRANSLATION_SERVICES["videotrans.translator.run()"]
        TTS_SERVICES["videotrans.tts.run()"]
        FFMPEG_TOOLS["videotrans.util.tools<br/>FFmpeg Integration"]
    end
    
    subgraph "Processing Assets"
        SOURCE_VIDEO["Input Video File"]
        NOVOICE_MP4["novoice.mp4<br/>Muted Video"]
        SOURCE_WAV["source_wav<br/>Extracted Audio"]
        SOURCE_SRT["source_sub<br/>Original SRT"]
        TARGET_SRT["target_sub<br/>Translated SRT"]
        TARGET_WAV["target_wav<br/>Dubbed Audio"]
        FINAL_MP4["targetdir_mp4<br/>Output Video"]
    end
    
    %% Pipeline Flow
    INIT --> PREPARE
    PREPARE --> RECOGN
    RECOGN --> DIARIZ
    DIARIZ --> TRANS
    TRANS --> DUBBING
    DUBBING --> ALIGN
    ALIGN --> RECOGN2
    RECOGN2 --> ASSEMBLY
    ASSEMBLY --> DONE
    
    %% Service Integration
    RECOGN --> RECOGNITION_SERVICES
    TRANS --> TRANSLATION_SERVICES
    DUBBING --> TTS_SERVICES
    PREPARE --> FFMPEG_TOOLS
    ASSEMBLY --> FFMPEG_TOOLS
    
    %% Asset Flow
    SOURCE_VIDEO --> PREPARE
    PREPARE --> NOVOICE_MP4
    PREPARE --> SOURCE_WAV
    RECOGN --> SOURCE_SRT
    TRANS --> TARGET_SRT
    DUBBING --> TARGET_WAV
    ASSEMBLY --> FINAL_MP4
```

**Sources:** [videotrans/task/trans_create.py:31-1160](), [docs/architecture.md:15-27]()

## Task Configuration Hierarchy

The system uses a structured dataclass hierarchy to manage parameters across different task types.

| Dataclass | Purpose | Source |
|-----------|---------|--------|
| `TaskCfgBase` | Common fields (paths, UUID, languages) | [videotrans/task/taskcfg.py:102-132]() |
| `TaskCfgSTT` | Speech-to-Text parameters (models, VAD, LLM) | [videotrans/task/taskcfg.py:135-154]() |
| `TaskCfgTTS` | Text-to-Speech parameters (voices, rates, cloning) | [videotrans/task/taskcfg.py:157-175]() |
| `TaskCfgSTS` | Subtitle Translation parameters | [videotrans/task/taskcfg.py:178-183]() |
| `TaskCfgVTT` | Full Video Translation (Inherits all above) | [videotrans/task/taskcfg.py:186-212]() |

**Sources:** [videotrans/task/taskcfg.py:102-212](), [docs/architecture.md:65-86]()

## Workflow Control Flags

Workflow logic is governed by five boolean flags initialized in `TransCreate.__post_init__()`.

```python
self.should_recogn = True    # Always True for TransCreate
self.should_trans = True     # True if source_lang != target_lang
self.should_dubbing = True   # True if voice_role is set and not 'No'
self.should_hebing = True    # True if not in 'tiqu' mode and (dubbing or subtitles)
self.should_recogn2 = True   # True if recogn2pass enabled and dubbing performed
```

**Sources:** [videotrans/task/trans_create.py:113-150](), [docs/architecture.md:29-39]()

## Multi-Worker Queue Orchestration

Tasks are processed by a pool of `BaseWorker` threads. Each worker listens to a specific `Queue` and routes the task to the next queue based on the task's state.

```mermaid
graph LR
    subgraph "Queue Pipeline (job.py)"
        W_PREP["WorkerPrepare"] -->|prepare_queue| W_REC["WorkerRegcon"]
        W_REC -->|regcon_queue| W_DIA["WorkerDiariz"]
        W_DIA -->|diariz_queue| W_TRANS["WorkerTrans"]
        W_TRANS -->|trans_queue| W_DUB["WorkerDubb"]
        W_DUB -->|dubb_queue| W_ALI["WorkerAlign"]
        W_ALI -->|align_queue| W_REC2["WorkerRegcon2Pass"]
        W_REC2 -->|regcon2_queue| W_ASM["WorkerAssemb"]
        W_ASM -->|assemb_queue| W_DONE["WorkerTaskDone"]
    end
```

**Sources:** [videotrans/task/job.py:69-205](), [docs/architecture.md:93-149]()

## Interactive Worker Mode (Single Video)

In single-video mode, the `Worker` class in `videotrans/task/only_one.py` executes the pipeline linearly with interactive pause points for manual editing.

### Pause Points & Interaction

1.  **Source Subtitle Edit**: Pauses after `recogn()` and `diariz()`. Updates UI with `replace_subtitle` signal. Waits for `app_cfg.task_countdown` to expire or be bypassed.
2.  **Target Subtitle Edit**: Pauses after `trans()` if dubbing is required. Allows users to fix translation errors before TTS generation.
3.  **Dubbing Verification**: Pauses after `dubbing()` to allow review of generated audio segments.
4.  **Secondary Recognition Edit**: Pauses after `recogn2pass()` to allow manual adjustment of verified timing.

**Sources:** [videotrans/task/only_one.py:47-124](), [videotrans/component/onlyone_set_recogn2.py:14-34]()

## Processing Stages Detail

### Stage 7: recogn2pass() - Secondary Recognition
This stage performs ASR on the *generated dubbing audio*. It is used to create a more accurate timeline for the dubbed version, especially when the translated text length differs significantly from the source.

**Sources:** [videotrans/task/trans_create.py:542-576](), [videotrans/task/job.py:172-185]()

### Stage 8: assembling() - Final Video Creation
Combines all processed streams using FFmpeg.
- **Video**: Uses `novoice_mp4` (muted source).
- **Audio**: Merges `target_wav` (dubbing) with optional background music/original audio.
- **Subtitles**: Embeds either hard-coded (burned into video) or soft-coded (stream) subtitles based on `cfg.subtitle_type`.

**Sources:** [videotrans/task/trans_create.py:520-540](), [videotrans/task/job.py:187-197]()

## Error Handling and Cleanup

All workers inherit from `BaseWorker` which implements a centralized `handle_error` method.
- **Error Mapping**: Uses `get_msg_from_except(e)` to translate technical exceptions into localized messages.
- **Task Termination**: Calls `trk.set_end()` and adds the task UUID to `app_cfg.stoped_uuid_set` to prevent further processing in the pipeline.
- **Cleanup**: `task_done()` removes the `cache_folder` (temp files) and moves the final result to the user-specified `target_dir`.

**Sources:** [videotrans/task/job.py:42-66](), [videotrans/task/_base.py:113-130]()

---

# Page: Media Processing and FFmpeg Integration

# Media Processing and FFmpeg Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/__init__.py](videotrans/__init__.py)
- [videotrans/process/prepare_audio.py](videotrans/process/prepare_audio.py)
- [videotrans/recognition/_base.py](videotrans/recognition/_base.py)
- [videotrans/task/_rate.py](videotrans/task/_rate.py)
- [videotrans/task/separate_worker.py](videotrans/task/separate_worker.py)
- [videotrans/task/trans_create.py](videotrans/task/trans_create.py)
- [videotrans/translator/_base.py](videotrans/translator/_base.py)
- [videotrans/tts/_base.py](videotrans/tts/_base.py)
- [videotrans/tts/_edgetts.py](videotrans/tts/_edgetts.py)
- [videotrans/util/help_ffmpeg.py](videotrans/util/help_ffmpeg.py)
- [videotrans/util/tools.py](videotrans/util/tools.py)
- [videotrans/winform/fn_separate.py](videotrans/winform/fn_separate.py)

</details>



This document covers the core media processing capabilities of pyvideotrans and its integration with FFmpeg for video and audio manipulation. The system provides a comprehensive wrapper around FFmpeg functionality, supporting format conversion, hardware acceleration, and complex media processing workflows.

## FFmpeg Binary Integration

The application integrates FFmpeg as external binaries executed through Python subprocess calls. The core integration is managed via `runffmpeg()` which acts as a central dispatcher for all media manipulation tasks.

```mermaid
graph TB
    subgraph "Binary Execution"
        runffmpeg["runffmpeg()<br/>videotrans/util/help_ffmpeg.py"]
        subprocess["subprocess.run()<br/>with CREATE_NO_WINDOW"]
    end
    
    subgraph "Command Construction"
        cmd_init["cmd = ['ffmpeg', '-hide_banner', ...]<br/>threads=0, -y"]
        custom_params["settings.get('ffmpeg_cmd')<br/>Custom user parameters"]
    end
    
    subgraph "Error Management"
        FFmpegError["FFmpegError class<br/>videotrans/configure/excepts.py"]
        extract_err["extract_concise_error()<br/>Parse stderr regex"]
    end
    
    runffmpeg --> cmd_init
    cmd_init --> custom_params
    custom_params --> subprocess
    subprocess -- "on error" --> extract_err
    extract_err --> FFmpegError
```

The system configures FFmpeg binary paths and ensures cross-platform compatibility, specifically handling Windows path length limitations and special character issues.

**Sources:** [videotrans/util/help_ffmpeg.py:33-94](), [videotrans/util/help_ffmpeg.py:19-30](), [videotrans/util/help_ffmpeg.py:98-112]()

## Hardware Acceleration Detection

The application provides intelligent hardware acceleration support that automatically detects available encoders. The system supports NVENC (NVIDIA), QSV (Intel), AMF (AMD), and VideoToolbox (macOS).

```mermaid
graph TB
    subgraph "Detection Logic"
        get_video_codec["get_video_codec(compat)<br/>videotrans/util/help_ffmpeg.py"]
        test_encoder["test_encoder_internal()<br/>Try encoding 1s sample"]
    end
    
    subgraph "Platform Priorities"
        Darwin["Darwin: videotoolbox"]
        Windows["Windows: nvenc, qsv, amf"]
        Linux["Linux: nvenc, vaapi, qsv"]
    end
    
    subgraph "Persistence"
        codec_json["codec.json<br/>Cache detected encoders"]
        app_cfg_cache["app_cfg.codec_cache<br/>Runtime state"]
    end
    
    get_video_codec --> Darwin
    get_video_codec --> Windows
    get_video_codec --> Linux
    Darwin & Windows & Linux --> test_encoder
    test_encoder -- "Success" --> codec_json
    codec_json --> app_cfg_cache
```

Hardware detection is performed on application startup and cached to minimize overhead. If hardware testing fails, the system defaults to software encoders `libx264` or `libx265`.

**Sources:** [videotrans/util/help_ffmpeg.py:120-173](), [videotrans/util/help_ffmpeg.py:175-193](), [videotrans/util/help_ffmpeg.py:135-138]()

## Core Media Processing Functions

The media processing system is built around several utility functions in `videotrans/util/help_ffmpeg.py` and `videotrans/util/help_misc.py` (exposed via `tools.py`).

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `get_video_info()` | Metadata extraction | Uses `ffprobe` to get codec, resolution, fps, and duration. |
| `runffmpeg()` | Execution wrapper | Handles global `threads`, `overwrite`, and custom command injection. |
| `vocal_bgm()` | Audio Separation | Uses `sherpa-onnx` with UVR/Spleeter models to separate vocals/instrumentals. |
| `remove_noise()` | Denoising | Integrates `dpdfnet4.onnx` via `sherpa-onnx` for speech enhancement. |
| `_cut_video_get_duration()` | Video Manipulation | Cuts segments and applies `setpts` filters for speed adjustment. |

**Sources:** [videotrans/task/trans_create.py:178-182](), [videotrans/process/prepare_audio.py:16-89](), [videotrans/process/prepare_audio.py:170-205](), [videotrans/task/_rate.py:96-149]()

## Media Pipeline Integration

The `TransCreate` task coordinates multiple FFmpeg operations to transform the source media into the final translated product.

```mermaid
graph TD
    subgraph "Input Processing"
        prepare["TransCreate.prepare()"]
        extract_audio["Extract WAV/M4A<br/>runffmpeg()"]
        novoice["Create novoice.mp4<br/>-an -c:v copy/transcode"]
    end
    
    subgraph "Audio Processing"
        vocal_sep["vocal_bgm()<br/>Separate background music"]
        tts_gen["BaseTTS.run()<br/>Generate dubbed audio"]
        audio_sync["SpeedRate.mixing_audio()<br/>Mix dubbing + BGM"]
    end
    
    subgraph "Final Assembly"
        assembling["TransCreate.assembling()"]
        embed_soft["Soft Subtitles<br/>-c:s mov_text"]
        embed_hard["Hard Subtitles<br/>-vf subtitles=..."]
        merge_av["Merge A+V<br/>runffmpeg()"]
    end
    
    prepare --> extract_audio
    prepare --> novoice
    extract_audio --> vocal_sep
    tts_gen --> audio_sync
    audio_sync --> assembling
    novoice --> assembling
    assembling --> embed_soft
    assembling --> embed_hard
    embed_soft & embed_hard --> merge_av
```

### Novoice MP4 Creation
The system creates a silent version of the video (`novoice.mp4`) early in the pipeline. It attempts to use `-c:v copy` if possible, but falls back to transcoding if specific processing (like speed adjustment) is required.

**Sources:** [videotrans/task/trans_create.py:93-94](), [videotrans/task/trans_create.py:204-232]()

### Subtitle Embedding
The application supports both "Soft" subtitles (switchable tracks in the container) and "Hard" subtitles (burned into the video frames). Hard subtitles are implemented using the FFmpeg `subtitles` video filter.

**Sources:** [videotrans/task/trans_create.py:117-118](), [videotrans/task/trans_create.py:643-668]()

## Audio Manipulation and Mixing

Audio processing involves duration alignment and background music mixing. If the dubbed audio is longer than the original segment, the system uses `pyrubberband` or FFmpeg's `atempo` filter to speed up the audio.

### Background Music Mixing
If background music was separated during the `prepare` stage, it is mixed back with the dubbed audio using the `amerge` filter or `pydub` operations.

```mermaid
graph LR
    subgraph "Audio Sources"
        dubbed["Dubbed Audio<br/>(TTS)"]
        bgm["Background Music<br/>(Instrumental)"]
    end
    
    subgraph "Mixing Logic"
        mixing["SpeedRate.mixing_audio()"]
        volume["Volume Adjust<br/>(Original vs Dubbing)"]
    end
    
    subgraph "FFmpeg Filter"
        amerge["[0:a][1:a]amerge=inputs=2"]
    end
    
    dubbed --> volume
    bgm --> volume
    volume --> mixing
    mixing --> amerge
```

**Sources:** [videotrans/task/_rate.py:206-234](), [videotrans/task/_rate.py:59-61](), [videotrans/task/trans_create.py:613-640]()

## Subprocess Isolation and Management

Heavy processing tasks (VAD, Denoising, Vocal Separation) are isolated in separate processes via the `GlobalProcessManager` to prevent GUI freezing and manage resource consumption.

**Sources:** [videotrans/task/separate_worker.py:77-81](), [videotrans/recognition/_base.py:181-184](), [videotrans/process/signelobj.py:1-20]()

---

# Page: Audio-Video Synchronization

# Audio-Video Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/process/prepare_audio.py](videotrans/process/prepare_audio.py)
- [videotrans/process/signelobj.py](videotrans/process/signelobj.py)
- [videotrans/recognition/_base.py](videotrans/recognition/_base.py)
- [videotrans/task/_rate.py](videotrans/task/_rate.py)
- [videotrans/task/separate_worker.py](videotrans/task/separate_worker.py)
- [videotrans/translator/_base.py](videotrans/translator/_base.py)
- [videotrans/tts/_base.py](videotrans/tts/_base.py)
- [videotrans/tts/_edgetts.py](videotrans/tts/_edgetts.py)
- [videotrans/util/help_ffmpeg.py](videotrans/util/help_ffmpeg.py)
- [videotrans/winform/fn_separate.py](videotrans/winform/fn_separate.py)

</details>



## Purpose and Scope

The Audio-Video Synchronization system handles the complex task of aligning dubbed audio with video when translation changes the timing characteristics of speech. When subtitles are translated and then converted to speech in a different language, the duration of the generated audio often differs from the original subtitle timing, creating synchronization issues. 

The system provides two primary alignment engines: `SpeedRate` and `TtsSpeedRate`. These engines implement a dual-strategy approach using audio time-stretching (via `pyrubberband` or FFmpeg `atempo`) and video slow-motion (via FFmpeg `setpts`) to maintain proper audio-video sync through intelligent speed adjustments and timeline reconstruction.

## Core Architecture and Process Management

The synchronization system is primarily implemented in `videotrans/task/_rate.py`. To ensure stability during heavy FFmpeg or audio processing tasks, the system utilizes the `GlobalProcessManager` to offload processing to isolated subprocess pools.

```mermaid
graph TB
    subgraph "Process Management"
        GPM["GlobalProcessManager (signelobj.py)"] --> CPU_POOL["CPU Process Pool<br/>(maxtasksperchild=1)"]
        GPM --> GPU_POOL["GPU Process Pool"]
    end

    subgraph "Alignment Engines"
        SR["SpeedRate Class"] --> |"Strategy 1"| AT["Audio Stretching<br/>(pyrubberband/atempo)"]
        SR --> |"Strategy 2"| VS["Video Slowdown<br/>(setpts=X*PTS)"]
        TSR["TtsSpeedRate Class"] --> |"Legacy/Simplified"| TSR_PROC["Basic Alignment"]
    end
    
    subgraph "Heavy Operations"
        SR --> |"submit_task_cpu"| VB["vocal_bgm (prepare_audio.py)"]
        SR --> |"runffmpeg"| FF["FFmpeg Subprocess"]
    end

    CPU_POOL -.-> VB
```
Sources: [videotrans/task/_rate.py:1-67](), [videotrans/process/signelobj.py:24-90](), [videotrans/process/prepare_audio.py:16-85]()

## Synchronization Strategy Logic

The `_calculate_adjustments()` logic determines how to balance audio speed and video duration. A key preprocessing step involves removing silence intervals between subtitles by extending each subtitle's `end_time` to the next subtitle's `start_time`.

### Decision Matrix for Combined Processing
When both audio speedup and video slowdown are enabled, the system follows these rules:
1. **If Dubbing < Original Duration**: No adjustment needed.
2. **If Dubbing > Original Duration**: Calculate the required speedup ratio.
    - **Ratio ≤ 1.2x**: Apply audio speedup only.
    - **Ratio > 1.2x**: Split the burden equally between audio speedup and video slowdown.

| Mode | Dubbing < Original | Dubbing > Original |
| :--- | :--- | :--- |
| **Audio Only** | No change | Speed up audio (max limit applies) |
| **Video Only** | No change (cut to next start) | Slow down video (max `max_video_pts_rate`) |
| **Combined** | No change | Ratio ≤ 1.2: Audio only; Ratio > 1.2: 50/50 split |

Sources: [videotrans/task/_rate.py:19-58](), [videotrans/task/_rate.py:228-299]()

## Implementation Detail: SpeedRate Components

### Audio Time-Stretching
The system prefers `pyrubberband` for high-quality audio stretching. If unavailable, it falls back to FFmpeg's `atempo` filter.

```python
# videotrans/task/_rate.py:206-235
def _change_speed_rubberband(input_path, target_duration):
    # Uses pyrb.time_stretch for high-quality alignment
    y, sr = sf.read(input_path)
    # ... calculation ...
    y_stretch = pyrb.time_stretch(y, sr, ratio)
    sf.write(input_path, y_stretch, sr)
```
Sources: [videotrans/task/_rate.py:79-87](), [videotrans/task/_rate.py:206-235]()

### Video Slow-Motion (PTS Manipulation)
Video segments are extended using the `setpts` filter. The `_cut_video_get_duration` function constructs FFmpeg commands to extract and slow down specific video segments.

```mermaid
graph LR
    subgraph "FFmpeg setpts Logic"
        INPUT["Input Video"] --> SS["-ss (Start Time)"]
        SS --> T["-t (Duration)"]
        T --> VF["-vf setpts=PTS_FACTOR*PTS"]
        VF --> FPS["-fps_mode vfr"]
        FPS --> OUT["Output Clip (.mp4)"]
    end
```
Sources: [videotrans/task/_rate.py:96-149](), [videotrans/util/help_ffmpeg.py:33-69]()

## Subprocess Isolation via GlobalProcessManager

To prevent heavy operations (like UVR vocal separation or VAD) from crashing the main GUI thread, the application uses a `spawn` context multiprocessing pool.

- **Crash Isolation**: `maxtasksperchild=1` ensures that a process is killed and replaced after a single task, completely releasing physical memory.
- **Dynamic Scaling**: `get_cpu_process_nums` calculates the worker count based on available RAM (roughly 1 worker per 4GB) and CPU cores, capped at 8.

```python
# videotrans/process/signelobj.py:64-73
@classmethod
def get_executor_cpu(cls):
    if cls._executor_cpu is None:
        ctx = multiprocessing.get_context('spawn')
        max_workers = cls.get_cpu_process_nums()
        cls._executor_cpu = ctx.Pool(
            processes=int(max_workers), 
            maxtasksperchild=1 
        )
    return cls._executor_cpu
```
Sources: [videotrans/process/signelobj.py:31-43](), [videotrans/process/signelobj.py:64-73]()

## Final Assembly and Silence Padding

After individual segments are processed, the system merges them. If the final audio duration does not match the video duration, the system performs a final alignment:
1. **Audio < Video**: Pad the end of the audio with silence.
2. **Audio > Video**: Extend the final frame of the video (freeze frame) to match the audio.

```mermaid
graph TD
    A["Merge All Audio Segments"] --> B{"Compare Audio vs Video Length"}
    B -->|Audio shorter| C["Pad with Silence<br/>AudioSegment.silent()"]
    B -->|Audio longer| D["Video Freeze Frame<br/>tpad=stop_mode=clone"]
    C --> E["Final Output"]
    D --> E
```
Sources: [videotrans/task/_rate.py:50-55](), [videotrans/task/_rate.py:580-642]()

## Data Flow: Subtitle to Synchronized Media

The following diagram maps the flow from raw subtitles to the final synchronized output, highlighting key code entities.

```mermaid
graph LR
    SRT["SrtItem List"] --> DUB["DubbingSrt (task/_dubbing.py)"]
    DUB --> TTS["BaseTTS (tts/_base.py)"]
    TTS --> WAVS["Individual .wav files"]
    WAVS --> RATE["SpeedRate (task/_rate.py)"]
    
    subgraph "Alignment Engine"
        RATE --> CALC["_calculate_adjustments()"]
        CALC --> RB["_change_speed_rubberband()"]
        CALC --> CUT["_cut_video_get_duration()"]
    end
    
    RB --> MERGE["_recalculate_timeline_and_merge_audio()"]
    CUT --> MERGE
    MERGE --> FFMPEG["runffmpeg (util/help_ffmpeg.py)"]
    FFMPEG --> FINAL["Final MP4"]
```
Sources: [videotrans/task/_rate.py:100-203](), [videotrans/task/_dubbing.py:176-211](), [videotrans/tts/_base.py:25-60]()

---

# Page: Speech Recognition System

# Speech Recognition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/recognition/_funasr.py](videotrans/recognition/_funasr.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)

</details>



The Speech Recognition System is a multi-engine ASR (Automatic Speech Recognition) framework that converts audio tracks from video files into timestamped subtitle text. It supports over 20 different recognition providers, ranging from local high-performance models like `faster-whisper` to cloud-based APIs like OpenAI and Gemini.

For details on specific engines and model selection, see [Recognition Models and Engines](#5.1).
For details on VAD splitting, CJK handling, and subtitle post-processing, see [Recognition Configuration and Processing](#5.2).

## System Architecture

The system utilizes a factory-inspired pattern where the `run()` function in `videotrans/recognition/__init__.py` acts as the central dispatcher. Recognition engines inherit from `BaseRecogn` and are often executed in isolated subprocesses to prevent CUDA memory fragmentation or application crashes during heavy inference.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User selects 'Faster-whisper' in UI"]
        AudioInput["Input Audio File"]
        TaskRequest["Start Recognition Task"]
    end

    subgraph "Code Entity Space"
        Dispatcher["videotrans.recognition.run()"]
        Registry["_ID_NAME_DICT"]
        BaseClass["videotrans.recognition._base.BaseRecogn"]
        
        subgraph "Engine Implementations"
            FW["videotrans.recognition._whisper.FasterAll"]
            FX["videotrans.recognition._xxl.FasterWhisperXXL"]
            FA["videotrans.recognition._funasr.FunasrRecogn"]
            DG["videotrans.recognition._deepgram.DeepgramRecogn"]
        end

        SubProc["videotrans.process.GlobalProcessManager"]
    end

    UserChoice --> Dispatcher
    TaskRequest --> Dispatcher
    Dispatcher --> Registry
    Registry --> FW
    Registry --> FX
    Registry --> FA
    FW -- "Isolated Execution" --> SubProc
    FA -- "Isolated Execution" --> SubProc
    FW -- "Inherits" --> BaseClass
```

Sources: [videotrans/recognition/__init__.py:157-171](), [videotrans/recognition/__init__.py:47-78](), [videotrans/recognition/_funasr.py:14-16]()

## Core Components

### 1. The Dispatcher and Registry
The system maintains a mapping of engine IDs to `ChannelProvider` objects, which define the display name, implementation module, and associated configuration window.

| Engine ID | Constant | Provider Name | Implementation |
|:---|:---|:---|:---|
| 0 | `FASTER_WHISPER` | Faster-whisper | `videotrans.recognition._whisper` |
| 3 | `FUNASR_CN` | FunASR-Chinese | `videotrans.recognition._funasr` |
| 10 | `Deepgram` | Deepgram.com | `videotrans.recognition._deepgram` |
| 13 | `Faster_Whisper_XXL`| Faster-Whisper-XXL | `videotrans.recognition._xxl` |

Sources: [videotrans/recognition/__init__.py:10-38](), [videotrans/recognition/__init__.py:47-78]()

### 2. Execution Flow
When a task is initiated, the `run()` function instantiates the appropriate class and calls its internal logic. Most high-performance local engines utilize a "New Process" pattern to isolate the heavy `torch` or `ctranslate2` environments.

```mermaid
sequenceDiagram
    participant W as Worker Thread
    participant D as recognition.run()
    participant E as Engine Class (e.g. FunasrRecogn)
    participant P as Subprocess (paraformer/funasr_mlt)

    W->>D: run(audio_file, recogn_type, ...)
    D->>E: Instantiate & _exec()
    E->>E: cut_audio() [Optional VAD]
    E->>P: _new_process(callback, kwargs)
    Note over P: Heavy Inference (CUDA/CPU)
    P-->>E: Return Raw Transcription
    E-->>D: Return List[SrtItem]
    D-->>W: Return Subtitles
```

Sources: [videotrans/recognition/__init__.py:157-185](), [videotrans/recognition/_funasr.py:16-60]()

## Key Engine Categories

### Local High-Performance
- **Faster-Whisper**: The default engine, optimized for speed using CTranslate2.
- **FunASR**: Specialized for Chinese speech with `paraformer-zh` and `SenseVoiceSmall` models [videotrans/recognition/_funasr.py:21-40]().
- **Whisper.cpp / Whisper.NET**: High-efficiency C++ implementations for resource-constrained environments.

### Cloud and API-Based
- **OpenAI/Gemini/Zhipu**: Utilizes LLM-based speech-to-text APIs.
- **Deepgram**: Low-latency professional ASR API.
- **302.AI / ElevenLabs**: Third-party API aggregators.

### Specialized Models
- **HuggingFace ASR**: Allows users to specify arbitrary models from the Hugging Face Hub, such as `nvidia/parakeet-ctc-1.1b` or `kotoba-tech/kotoba-whisper` [videotrans/recognition/__init__.py:83-96]().

## Subprocess Isolation
To prevent the main GUI from freezing and to handle potential segmentation faults in deep learning libraries, the system uses a `_new_process` wrapper. This ensures that if a model crash occurs (e.g., Out of Memory on GPU), only the worker process dies while the main application remains stable.

Sources: [videotrans/recognition/_funasr.py:59](), [videotrans/recognition/__init__.py:172-175]()

---

# Page: Recognition Models and Engines

# Recognition Models and Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/configure/base.py](videotrans/configure/base.py)
- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/mosstts/args.py](videotrans/mosstts/args.py)
- [videotrans/process/stt_fun.py](videotrans/process/stt_fun.py)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/recognition/_deepgram.py](videotrans/recognition/_deepgram.py)
- [videotrans/recognition/_funasr.py](videotrans/recognition/_funasr.py)
- [videotrans/recognition/_glmasr.py](videotrans/recognition/_glmasr.py)
- [videotrans/recognition/_huggingface.py](videotrans/recognition/_huggingface.py)
- [videotrans/recognition/_openairecognapi.py](videotrans/recognition/_openairecognapi.py)
- [videotrans/recognition/_parakeet.py](videotrans/recognition/_parakeet.py)
- [videotrans/recognition/_whispernet.py](videotrans/recognition/_whispernet.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/translator/_openaicompat.py](videotrans/translator/_openaicompat.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)
- [videotrans/tts/_piper.py](videotrans/tts/_piper.py)

</details>



This document covers the speech recognition system in pyvideotrans, which provides a multi-engine ASR (Automatic Speech Recognition) architecture. The system supports a wide range of providers including optimized local models (Faster-Whisper, WhisperX, Whisper.cpp), cloud-based APIs (OpenAI, Deepgram, Gemini), and specialized models (FunASR, Qwen3-ASR, Parakeet).

## Architecture Overview

The recognition system is built around the `BaseRecogn` class [videotrans/recognition/_base.py:14](). Recognition tasks are dispatched through the `run()` entry point in `videotrans/recognition/__init__.py`, which maps `recogn_type` integers to specific engine implementations [videotrans/recognition/__init__.py:158-185]().

```mermaid
graph TD
    subgraph "Recognition Orchestration"
        INIT["videotrans/recognition/__init__.py<br/>run()"]
        BASE["BaseRecogn Class<br/>videotrans/recognition/_base.py"]
    end

    subgraph "Local Inference Engines"
        FW["FasterWhisperRecogn<br/>(faster-whisper)"]
        FWX["FasterWhisperXXLRecogn<br/>(xxl.exe)"]
        CPP["WhisperCPPRecogn<br/>(whisper.cpp)"]
        WX["WhisperXRecogn<br/>(WhisperX API)"]
        NET["WhisperNetRecogn<br/>(Whisper.NET)"]
    end

    subgraph "Cloud & Specialized APIs"
        OAI["OpenaiAPIRecogn<br/>(OpenAI Whisper API)"]
        DG["DeepgramRecogn<br/>(Deepgram.com)"]
        FUN["FunasrRecogn<br/>(FunASR/Paraformer)"]
        QWEN["Qwen3ASRRecogn<br/>(Ali Qwen3-ASR)"]
        GLM["GlmASRRecogn<br/>(Zhipu GLM-ASR)"]
    end

    INIT -->|recogn_type| FW & FWX & CPP & WX & NET & OAI & DG & FUN & QWEN & GLM
    FW & FWX & CPP & WX & NET & OAI & DG & FUN & QWEN & GLM --|> BASE
```

Sources: [videotrans/recognition/__init__.py:10-39](), [videotrans/recognition/__init__.py:158-185](), [videotrans/recognition/_base.py:14]()

## Core Recognition Engines

### Faster-Whisper & OpenAI Whisper
The application provides two primary local Whisper implementations:
- **Faster-Whisper**: Uses the `faster_whisper` library for optimized CTranslate2 inference [videotrans/process/stt_fun.py:138](). It supports `BatchedInferencePipeline` for high-throughput processing [videotrans/process/stt_fun.py:214]().
- **OpenAI Whisper**: The original implementation using the `whisper` library [videotrans/process/stt_fun.py:13](). It includes a re-segmentation logic (`_resegment`) to fix sentence boundaries [videotrans/process/stt_fun.py:127]().

### Subprocess Isolation Pattern
To prevent CUDA memory fragmentation and ensure crash-safe inference, heavy local models are often executed in a separate subprocess.
- The `BaseRecogn` class provides `_new_process()` to spawn isolated tasks [videotrans/configure/base.py:203]().
- **Faster-Whisper-XXL**: Specifically uses an external `.exe` for isolation [videotrans/recognition/__init__.py:68]().
- **Whisper.cpp**: Leverages high-performance C++ implementation [videotrans/recognition/__init__.py:67]().

### Cloud-Based Engines
- **OpenAI API**: Supports standard `whisper-1` and the specialized `gpt-4o-transcribe-diarize` model which handles both transcription and speaker identification in one pass [videotrans/recognition/_openairecognapi.py:31-32]().
- **Deepgram**: Utilizes the Deepgram SDK for fast, cloud-based ASR with advanced diarization [videotrans/recognition/__init__.py:63]().
- **Gemini Speech**: Uses Google's Gemini multimodal capabilities for recognition [videotrans/recognition/__init__.py:56]().

Sources: [videotrans/process/stt_fun.py:13-30](), [videotrans/process/stt_fun.py:138-161](), [videotrans/recognition/_openairecognapi.py:20-78](), [videotrans/configure/base.py:203-240]()

## Specialized Models

### FunASR & Paraformer
The `FunasrRecogn` class handles Alibaba's FunASR models, including `paraformer-zh` and `SenseVoiceSmall` [videotrans/recognition/_funasr.py:14-24]().
- It automatically handles model downloading via `tools.check_and_down_ms` [videotrans/recognition/_funasr.py:19]().
- Supports Punc-transformer for punctuation restoration in Chinese [videotrans/recognition/_funasr.py:37]().

### Whisper.NET (Vulkan/GPU Support)
The `WhisperNetRecogn` engine provides a .NET-based bridge for hardware acceleration, particularly useful for non-NVIDIA GPUs (AMD/Intel) via Vulkan [videotrans/recognition/_whispernet.py:42]().
- It initializes `pythonnet` to load `Whisper.net.dll` [videotrans/recognition/_whispernet.py:20-38]().
- Dynamically configures `RuntimeOptions.RuntimeLibraryOrder` to prioritize Vulkan over CPU [videotrans/recognition/_whispernet.py:140-144]().

### NVIDIA Parakeet & HuggingFace
- **Parakeet**: Integrated via `ParakeetRecogn` for high-accuracy English transcription [videotrans/recognition/__init__.py:65]().
- **HuggingFace ASR**: Allows users to specify arbitrary models from the HuggingFace Hub, such as `nvidia/parakeet-ctc-1.1b` or `kotoba-tech/kotoba-whisper-v2.0` [videotrans/recognition/__init__.py:83-96]().

Sources: [videotrans/recognition/_funasr.py:14-60](), [videotrans/recognition/_whispernet.py:42-160](), [videotrans/recognition/__init__.py:83-96]()

## Data Flow: Audio to Subtitles

The following diagram illustrates how raw audio is transformed into `SrtItem` objects through the recognition engines.

```mermaid
sequenceDiagram
    participant W as Worker (TransCreate)
    participant R as Recognition (run)
    participant E as Engine (e.g. FasterWhisper)
    participant P as Subprocess (stt_fun)

    W->>R: call run(audio_file, recogn_type)
    R->>E: instantiate engine class
    E->>E: _exec() logic
    E->>P: _new_process(target=faster_whisper)
    Note over P: Load Model (CUDA/CPU)
    P->>P: Transcribe & VAD
    P-->>E: Return List[SrtItem]
    E-->>R: Return results
    R-->>W: Final List[SrtItem]
```

Sources: [videotrans/recognition/__init__.py:158-185](), [videotrans/recognition/_funasr.py:59](), [videotrans/process/stt_fun.py:138-161](), [videotrans/configure/base.py:203-210]()

## Engine Comparison Table

| Engine ID | Name | Type | Key Capability |
| :--- | :--- | :--- | :--- |
| `0` | Faster-Whisper | Local | High-speed CTranslate2 inference [videotrans/recognition/__init__.py:10]() |
| `12` | Whisper.cpp | Local | Lightweight C++ implementation [videotrans/recognition/__init__.py:26]() |
| `13` | Faster-Whisper-XXL | Local | Isolated EXE for stability [videotrans/recognition/__init__.py:27]() |
| `5` | OpenAI API | Cloud | Official Whisper API + Diarization [videotrans/recognition/__init__.py:16]() |
| `10` | Deepgram | Cloud | Real-time speed & diarization [videotrans/recognition/__init__.py:23]() |
| `3` | FunASR | Local/Hybrid | Best for Chinese (Paraformer) [videotrans/recognition/__init__.py:13]() |
| `19` | Whisper.NET | Local | Vulkan/AMD GPU acceleration [videotrans/recognition/__init__.py:36]() |

Sources: [videotrans/recognition/__init__.py:10-39](), [videotrans/recognition/_whispernet.py:142](), [videotrans/recognition/_openairecognapi.py:31]()

---

# Page: Recognition Configuration and Processing

# Recognition Configuration and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/mainwin/_actions.py](videotrans/mainwin/_actions.py)
- [videotrans/recognition/_base.py](videotrans/recognition/_base.py)
- [videotrans/recognition/_recognapi.py](videotrans/recognition/_recognapi.py)
- [videotrans/recognition/_stt.py](videotrans/recognition/_stt.py)
- [videotrans/task/_rate.py](videotrans/task/_rate.py)
- [videotrans/translator/_base.py](videotrans/translator/_base.py)
- [videotrans/tts/_base.py](videotrans/tts/_base.py)
- [videotrans/tts/_edgetts.py](videotrans/tts/_edgetts.py)
- [videotrans/ui/recogn.py](videotrans/ui/recogn.py)
- [videotrans/util/help_ffmpeg.py](videotrans/util/help_ffmpeg.py)
- [videotrans/winform/fn_recogn.py](videotrans/winform/fn_recogn.py)
- [videotrans/winform/openairecognapi.py](videotrans/winform/openairecognapi.py)
- [videotrans/winform/recognapi.py](videotrans/winform/recognapi.py)

</details>



This document covers the internal logic of the speech recognition system, focusing on the `BaseRecogn` base class, the processing pipeline for audio segmentation (VAD), CJK language handling, and the integration of advanced features like LLM re-segmentation and speaker diarization.

## Core Recognition Architecture

The recognition system is built upon a base class pattern where `BaseRecogn` defines the lifecycle and common utilities, while specific providers (e.g., `APIRecogn`, `SttAPIRecogn`) implement the execution logic.

### Recognition Base Class Workflow

```mermaid
graph TD
    subgraph "BaseRecogn Lifecycle [videotrans/recognition/_base.py]"
        START["`run()` Entry Point"]
        DOWNLOAD["`_download()` Models"]
        EXEC["`_exec()` Provider Logic"]
        POST["`_post_fix()` Post-processing"]
        
        subgraph "Post-Processing Pipeline"
            RE_PUNC["`NON_WORD` Filter"]
            OVERLAP["Fix Overlapping Timestamps"]
            MERGE["`_merge_sub()` Short Subtitles"]
        end
    end

    subgraph "Audio Preparation"
        VAD["`_vad_split()` Segmenting"]
        TENVAD["`get_speech_timestamp` (tenvad)"]
        SILERO["`get_speech_timestamp_silero`"]
    end

    START --> DOWNLOAD
    DOWNLOAD --> EXEC
    EXEC --> POST
    POST --> RE_PUNC
    RE_PUNC --> OVERLAP
    OVERLAP --> MERGE
    
    EXEC -.-> VAD
    VAD --> TENVAD
    VAD --> SILERO
```

Sources: [videotrans/recognition/_base.py:18-140](), [videotrans/recognition/_base.py:147-185]()

## VAD Splitting and Audio Segmentation

For recognition providers that require smaller audio chunks (like certain APIs), the system uses Voice Activity Detection (VAD) to split audio into meaningful segments.

### VAD Implementation Details
The `_vad_split` function manages the segmentation process using either `tenvad` or `silero` engines. It enforces specific constraints to ensure segments are neither too short for recognition nor too long for API limits:

*   **Threshold:** Probability for speech detection, defaults to `0.5` [videotrans/recognition/_base.py:153]().
*   **Min Speech Duration:** Minimum length of a speech segment, typically `1000ms` (or `500ms` for tenvad) [videotrans/recognition/_base.py:154-157]().
*   **Max Speech Duration:** Maximum segment length, capped at `30000ms` [videotrans/recognition/_base.py:160]().
*   **Min Silence Duration:** Minimum silence needed to trigger a split, defaults to `600ms` [videotrans/recognition/_base.py:162]().

Sources: [videotrans/recognition/_base.py:147-180](), [videotrans/process/vad.py:1-50]()

## CJK and Language-Specific Handling

The system adapts its behavior based on the detected language, specifically for Chinese, Japanese, and Korean (CJK).

### Language Adaptation Logic
In the `__post_init__` of `BaseRecogn`, the following logic is applied if `detect_language` is a CJK variant:

1.  **Line Length:** `maxlen` is set via `cjk_len` (default 20 characters) instead of `other_len` (default 60) [videotrans/recognition/_base.py:77-83]().
2.  **Joining Strategy:** `join_word_flag` is set to an empty string `""` for CJK, whereas other languages use a space `" "` [videotrans/recognition/_base.py:71-80]().
3.  **Simplified/Traditional Conversion:** If the language is Chinese (`zh`), it checks the `zh_hant_s` setting to perform conversion [videotrans/recognition/_base.py:78]().

Sources: [videotrans/recognition/_base.py:61-85]()

## Subtitle Refinement and Post-Processing

After raw text is returned from the recognition engine, several functions ensure the subtitles are production-ready.

### Timestamp Correction and Merging
*   **Overlap Fixing:** The `_post_fix` method iterates through the `srt_list`. If a previous subtitle's `end_time` exceeds the current subtitle's `start_time`, it truncates the previous one to match the current start [videotrans/recognition/_base.py:121-127]().
*   **Subtitle Merging:** `_merge_sub` combines subtitles that are shorter than the `min_speech_duration_ms` into adjacent segments to prevent "flickering" subtitles [videotrans/recognition/_base.py:140]().
*   **LLM Re-segmentation:** If `llm_post` is enabled, the system skips standard merging and punctuation removal, delegating sentence boundary logic to a Large Language Model [videotrans/recognition/_base.py:131-138]().

Sources: [videotrans/recognition/_base.py:106-140]()

## Recognition UI and Task Dispatch

The recognition interface (`fn_recogn.py`) orchestrates the transition from user settings to the background task queue.

### Recognition UI to Code Entity Mapping

```mermaid
graph LR
    subgraph "UI Form [videotrans/winform/fn_recogn.py]"
        START_BTN["`shibie_start_fun()`"]
        CFG_STT["`TaskCfgSTT` Dataclass"]
    end

    subgraph "Task Orchestration"
        STT_TASK["`SpeechToText` Class"]
        QUEUE["`app_cfg.prepare_queue`"]
    end

    subgraph "Provider Factory"
        RECOGN_ENUM["`recognition` Constants"]
        API_REC["`APIRecogn`"]
        STT_API_REC["`SttAPIRecogn`"]
    end

    START_BTN --> CFG_STT
    CFG_STT --> STT_TASK
    STT_TASK --> QUEUE
    STT_TASK -.-> RECOGN_ENUM
    RECOGN_ENUM --> API_REC
    RECOGN_ENUM --> STT_API_REC
```

### Key UI Features
*   **Speaker Diarization:** Users can enable speaker classification (`enable_diariz`) and specify the number of speakers (`nums_diariz`). If `spk_insert` is checked, speaker identifiers are prepended to the subtitle text [videotrans/winform/fn_recogn.py:153-161]().
*   **Noise Removal:** Integrates a toggle for pre-recognition noise reduction [videotrans/winform/fn_recogn.py:140]().
*   **LLM Rephrase:** Provides an option to use LLM (OpenAI or DeepSeek) to re-segment the recognized text for better readability [videotrans/winform/fn_recogn.py:114-125]().

Sources: [videotrans/winform/fn_recogn.py:88-164](), [videotrans/ui/recogn.py:62-139]()

## API Provider Implementations

The system supports various external API protocols for recognition.

### Standard API (`APIRecogn`)
This provider sends audio as a binary chunk in a POST request. It includes specialized logic for:
*   **Gladia (WhisperZero):** A multi-step process involving file upload, task creation, and polling for completion [videotrans/recognition/_recognapi.py:90-150]().
*   **VibeVoice ASR:** Handles chunked audio processing for long files (60-minute chunks) and parses custom speaker/timestamp formats [videotrans/recognition/_recognapi.py:152-192]().

### Local/Custom STT API (`SttAPIRecogn`)
A simplified provider designed for self-hosted Whisper API clones. It uses the `tenacity` library for robust retrying of failed requests [videotrans/recognition/_stt.py:36-71]().

Sources: [videotrans/recognition/_recognapi.py:45-192](), [videotrans/recognition/_stt.py:36-71]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/recognition/_gemini.py](videotrans/recognition/_gemini.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/translator/_ai302.py](videotrans/translator/_ai302.py)
- [videotrans/translator/_azure.py](videotrans/translator/_azure.py)
- [videotrans/translator/_chatgpt.py](videotrans/translator/_chatgpt.py)
- [videotrans/translator/_gemini.py](videotrans/translator/_gemini.py)
- [videotrans/translator/_huoshan.py](videotrans/translator/_huoshan.py)
- [videotrans/translator/_localllm.py](videotrans/translator/_localllm.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)

</details>



## Purpose and Scope

The Translation System provides a unified interface for text translation across multiple translation providers, supporting both traditional translation APIs and modern Large Language Model (LLM) services. This system serves as the central translation orchestrator for the video translation pipeline, handling subtitle text translation from source to target languages.

For information about the overall video processing workflow, see [TransCreate Workflow Orchestration](#4.1). For details on the orchestration logic, see [Translation Service Orchestration](#6.1).

## Translation Service Architecture

The translation system uses a centralized dispatcher pattern that routes translation requests to appropriate providers based on configuration and language requirements.

Title: Translation Provider Dispatch Architecture
```mermaid
graph TB
    subgraph "Translation Entry Point"
        RunFunc["translator.run()"]
        TransType["translate_type (index)"]
        TextList["text_list (srt items)"]
    end
    
    subgraph "Validation Layer"
        IsAllow["is_allow_translate()"]
        SourceTarget["get_source_target_code()"]
        LangValidation["Language code validation"]
    end
    
    subgraph "Traditional Translation APIs"
        Google["_google.Google"]
        Microsoft["_microsoft.Microsoft"] 
        Baidu["_baidu.Baidu"]
        DeepL["_deepl.DeepL"]
        Tencent["_tencent.Tencent"]
    end
    
    subgraph "LLM Translation Services"
        ChatGPT["_chatgpt.ChatGPT"]
        Gemini["_gemini.Gemini"]
        AzureGPT["_azure.AzureGPT"]
        LocalLLM["_localllm.LocalLLM"]
        ZhipuAI["_zhipuai.ZhipuAI"]
        HuoShan["_huoshan.HuoShan"]
    end
    
    subgraph "Self-Hosted & Specialized"
        DeepLX["_deeplx.DeepLX"]
        Libre["_libre.Libre"]
        TransAPI["_transapi.TransAPI"]
        CambAI["_camb.Camb"]
    end
    
    RunFunc --> IsAllow
    RunFunc --> SourceTarget
    IsAllow --> LangValidation
    
    RunFunc --> Google
    RunFunc --> Microsoft
    RunFunc --> Baidu
    RunFunc --> DeepL
    RunFunc --> Tencent
    
    RunFunc --> ChatGPT
    RunFunc --> Gemini
    RunFunc --> AzureGPT
    RunFunc --> LocalLLM
    RunFunc --> ZhipuAI
    RunFunc --> HuoShan
    
    RunFunc --> DeepLX
    RunFunc --> Libre
    RunFunc --> TransAPI
    RunFunc --> CambAI
```
**Sources:** [videotrans/translator/__init__.py:11-90](), [videotrans/translator/__init__.py:714-825]()

## Translation Provider Registry

The system maintains a centralized registry of translation providers using indices and `ChannelProvider` metadata.

| Provider Index | Provider Name | Type | Key Configuration Parameter |
|----------------|---------------|------|-----------------------------|
| `GOOGLE_INDEX` (0) | Google | Traditional | None (free) |
| `CHATGPT_INDEX` (3) | OpenAI ChatGPT | LLM | `chatgpt_key` |
| `DEEPL_INDEX` (16) | DeepL | Traditional | `deepl_authkey` |
| `GEMINI_INDEX` (5) | Gemini AI | LLM | `gemini_key` |
| `LOCALLLM_INDEX` (8) | Local LLM | LLM | `localllm_api` |
| `ZIJIE_INDEX` (13) | VolcEngine LLM | LLM | `zijiehuoshan_key` |
| `BAIDU_INDEX` (15) | Baidu | Traditional | `baidu_miyue` |

The `AI_TRANS_CHANNELS` list specifically tracks which providers are LLM-based to apply prompt-based translation logic and glossary injection.

**Sources:** [videotrans/translator/__init__.py:11-57](), [videotrans/translator/__init__.py:60-90]()

## Language Code Management

The translation system implements a sophisticated language code mapping system to handle different provider requirements. The `LANG_CODE` dictionary maps internal language keys to provider-specific formats.

Title: Language Code Mapping Flow
```mermaid
graph LR
    subgraph "Internal Keys"
        ZHC["zh-cn"]
        EN["en"]
        JA["ja"]
    end
    
    subgraph "Resolution"
        LANGCODE["LANG_CODE Dictionary"]
    end
    
    subgraph "Provider-Specific Targets"
        GoogleCode["Index 0: Google (zh-cn)"]
        SubEmbed["Index 1: Subtitle (zho)"] 
        BaiduCode["Index 2: Baidu (zh)"]
        DeepLCode["Index 3: DeepL (ZH-HANS)"]
        AICode["Index 7: AI (Simplified Chinese)"]
        MicrosoftCode["Index 6: Microsoft (zh-Hans)"]
    end
    
    ZHC --> LANGCODE
    EN --> LANGCODE
    JA --> LANGCODE
    
    LANGCODE --> GoogleCode
    LANGCODE --> SubEmbed
    LANGCODE --> BaiduCode
    LANGCODE --> DeepLCode
    LANGCODE --> AICode
    LANGCODE --> MicrosoftCode
```

The `LANG_CODE` list structure (containing 11+ variants) ensures that the same language is correctly identified by services ranging from traditional APIs (using ISO codes) to LLMs (using natural language names).

**Sources:** [videotrans/translator/__init__.py:158-184](), [videotrans/translator/__init__.py:107-143]()

## Provider Categories and Implementation

### Traditional Translation APIs
Traditional providers implement direct API calls to established translation services. These often require specific language codes and API keys.
For details, see [Traditional Translation APIs](#6.3).

### LLM-Based Translation Services
LLM providers use natural language prompts for contextual translation. Many of these (ChatGPT, Azure, LocalLLM, DeepSeek, etc.) inherit from `OpenAICampat` to reuse standard OpenAI-style request logic.
For details, see [LLM-based Translation Services](#6.2).

### Specialized and Custom Services
- **Camb.ai** (`_camb.Camb`): Integrated for specialized high-fidelity translation.
- **TransAPI** (`_transapi.TransAPI`): Allows users to define custom API endpoints for translation.

**Sources:** [videotrans/translator/_openaicompat.py:1-20](), [videotrans/translator/_chatgpt.py:11-18](), [videotrans/translator/_gemini.py:14-23]()

## Configuration and Validation

The system implements comprehensive validation via `is_allow_translate()`. This function checks if the required `params` (like `chatgpt_key` or `baidu_miyue`) are present before initiating a task. If a key is missing, it triggers the corresponding configuration window (`winform.get_win().openwin()`).

**Sources:** [videotrans/translator/__init__.py:531-695](), [videotrans/translator/__init__.py:149-156]()

## Integration Points

The Translation System integrates with other components through:
- **Task Pipeline**: Called during the `trans` stage of the 9-stage video processing pipeline in `TransCreate`.
- **Glossary System**: Injects user-defined terms into LLM prompts via `tools.get_prompt()`.
- **MD5 Caching**: `BaseTrans` handles caching of translated segments to prevent redundant API calls and save costs.

For details on orchestration and caching, see [Translation Service Orchestration](#6.1).

**Sources:** [videotrans/translator/_base.py:1-50](), [videotrans/translator/_gemini.py:21-22]()

---

# Page: Translation Service Orchestration

# Translation Service Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/configure/base.py](videotrans/configure/base.py)
- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/process/stt_fun.py](videotrans/process/stt_fun.py)
- [videotrans/prompts/help.txt](videotrans/prompts/help.txt)
- [videotrans/prompts/srt/chatgpt.txt](videotrans/prompts/srt/chatgpt.txt)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/translator/_openaicompat.py](videotrans/translator/_openaicompat.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)

</details>



This document explains how the PyVideoTrans system manages and coordinates multiple translation services. It covers the service selection process, language code handling, and the execution flow for translating content across different services.

## 1. Translation Service Architecture

The translation subsystem in PyVideoTrans is designed to be modular and extensible, supporting a wide range of translation services from simple APIs to advanced AI models. The architecture enables seamless switching between different translation providers while maintaining a consistent interface for the rest of the application.

### Translation Dispatch Flow
The following diagram illustrates how the `translator` module bridges the Natural Language space (user selections) to the Code Entity space (specific provider implementations).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLang["Target Language Name (e.g. 'Simplified Chinese')"]
        UserProv["Provider Name (e.g. 'DeepL')"]
    end

    subgraph "Orchestration Layer (videotrans/translator/__init__.py)"
        LANGNAME_REV["LANGNAME_DICT_REV: Name -> Code ('zh-cn')"]
        LANG_CODE_MAP["LANG_CODE: Code -> Provider Format (['zh-cn', 'zho', 'zh', 'ZH-HANS'...])"]
        ID_NAME["_ID_NAME_DICT: Provider Index -> ChannelProvider"]
        RUN_ENTRY["run(): Main Dispatcher"]
    end

    subgraph "Code Entity Space (Implementation Classes)"
        BaseTrans["BaseTrans (videotrans/translator/_base.py)"]
        Google["Google (._google)"]
        OpenAICampat["OpenAICampat (._openaicompat)"]
        DeepL["DeepL (._deepl)"]
    end

    UserLang --> LANGNAME_REV
    UserProv --> ID_NAME
    LANGNAME_REV --> RUN_ENTRY
    ID_NAME --> RUN_ENTRY
    RUN_ENTRY -->|get_source_target_code| LANG_CODE_MAP
    RUN_ENTRY -->|dynamic import| Google
    RUN_ENTRY -->|dynamic import| OpenAICampat
    RUN_ENTRY -->|dynamic import| DeepL
    Google --|> BaseTrans
    OpenAICampat --|> BaseTrans
    DeepL --|> BaseTrans
```
Sources: [videotrans/translator/__init__.py:60-90](), [videotrans/translator/__init__.py:107-143](), [videotrans/translator/__init__.py:158-200](), [videotrans/translator/__init__.py:673-777]()

## 2. Available Translation Services

PyVideoTrans supports an extensive collection of translation services, categorized into Traditional APIs and LLM-based services.

### 2.1 Provider Registry
The system uses a central dictionary `_ID_NAME_DICT` to map integer indices to `ChannelProvider` objects, which contain metadata like the display name, configuration key, and the internal module path.

| Index Constant | Service Name | Module Implementation |
|:---|:---|:---|
| `GOOGLE_INDEX` (0) | Google | `videotrans.translator._google` |
| `MICROSOFT_INDEX` (1) | Microsoft | `videotrans.translator._microsoft` |
| `CHATGPT_INDEX` (3) | OpenAI ChatGPT | `videotrans.translator._chatgpt` |
| `DEEPSEEK_INDEX` (4) | DeepSeek | `videotrans.translator._deepseek` |
| `BAIDU_INDEX` (15) | Baidu | `videotrans.translator._baidu` |
| `DEEPL_INDEX` (16) | DeepL | `videotrans.translator._deepl` |

Sources: [videotrans/translator/__init__.py:11-39](), [videotrans/translator/__init__.py:60-90]()

## 3. Language Code Management

A significant challenge is the mapping of 11+ different language code formats required by various providers.

### 3.1 The LANG_CODE Dictionary
The `LANG_CODE` dictionary [videotrans/translator/__init__.py:158-200]() uses a standard key (e.g., `zh-cn`) to point to a list of variant codes. The index within this list determines the target provider:

1.  **Index 0**: Google (e.g., `zh-cn`)
2.  **Index 1**: Subtitle embedding (ISO-639-2/T) (e.g., `zho`)
3.  **Index 2**: Baidu (e.g., `zh`)
4.  **Index 3**: DeepL/DeepLX (e.g., `ZH-HANS`)
5.  **Index 4**: Tencent (e.g., `zh`)
6.  **Index 5**: OTT (e.g., `zh`)
7.  **Index 6**: Microsoft (e.g., `zh-Hans`)
8.  **Index 7**: AI/LLM Full Name (e.g., `Simplified Chinese`)
9.  **Index 8**: Alibaba (e.g., `zh`)
10. **Index 9**: Qwen (e.g., `Chinese`)
11. **Index 10**: M2M100 (e.g., `zh`)

Sources: [videotrans/translator/__init__.py:158-171](), [videotrans/translator/__init__.py:444-460]()

## 4. Execution Flow and Validation

### 4.1 Validation with `is_allow_translate()`
Before translation begins, the system calls `is_allow_translate()` [videotrans/translator/__init__.py:503-653]() to verify:
- **API Credentials**: Checks if the required key (e.g., `chatgpt_key`) is present in `params` [videotrans/translator/__init__.py:510-520]().
- **Language Support**: Checks if the target language is supported by the provider by looking for a `"No"` entry in the `LANG_CODE` list [videotrans/translator/__init__.py:625-640]().

### 4.2 Dispatching with `run()`
The `run()` function [videotrans/translator/__init__.py:673-777]() is the central entry point.

```mermaid
sequenceDiagram
    participant Worker
    participant Orchestrator as translator.run()
    participant Provider as ProviderClass (e.g. Google)

    Worker->>Orchestrator: run(translate_type, text_list, source, target)
    Orchestrator->>Orchestrator: get_source_target_code() mapping
    Orchestrator->>Orchestrator: Dynamic Import module based on _ID_NAME_DICT
    Orchestrator->>Provider: Instantiate(source_code, target_code)
    Orchestrator->>Provider: provider.run(text_list)
    Provider->>Provider: _item_task() with MD5 caching
    Provider-->>Orchestrator: Return translated list
    Orchestrator-->>Worker: Return results
```

Sources: [videotrans/translator/__init__.py:673-777](), [videotrans/translator/_base.py:19-50]()

## 5. BaseTrans and Caching Mechanisms

All translation providers inherit from `BaseTrans` [videotrans/translator/_base.py](). This base class provides:
- **MD5 Caching**: Translations are cached by hashing the source text and parameters to avoid redundant API calls.
- **Signal Handling**: Communicates progress back to the UI via `self.signal()` [videotrans/configure/base.py:37-50]().
- **Glossary Injection**: For AI channels, the `glossary` is injected into the prompt via `tools.get_prompt()` [videotrans/translator/_openaicompat.py:34-35]().

### Strategy: Line-by-line vs. Full-SRT
- **Traditional APIs**: Usually process a `List[str]` in batches.
- **LLMs**: Use the `aisendsrt` flag. If true, the system sends the entire SRT block to maintain context [videotrans/translator/_openaicompat.py:34-35]().

Sources: [videotrans/translator/_base.py:1-50](), [videotrans/translator/_openaicompat.py:21-35](), [videotrans/prompts/srt/chatgpt.txt:1-62]()

## 6. Glossary and Prompt Injection

The system supports a glossary system specifically for LLM-based translation [videotrans/translator/_openaicompat.py:34-35]().
- **Template**: Prompts are stored in `videotrans/prompts/srt/` [videotrans/prompts/srt/chatgpt.txt]().
- **Variables**: The orchestrator replaces `{lang}` with the target language name and `{GLOSSARY_DICT}` with user-defined terms before sending the request to the AI [videotrans/prompts/help.txt:26-39]().

Sources: [videotrans/translator/_openaicompat.py:34-35](), [videotrans/prompts/srt/chatgpt.txt:51-60](), [videotrans/prompts/help.txt:26-39]()

---

# Page: LLM-based Translation Services

# LLM-based Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/prompts/srt/deepseek.txt](videotrans/prompts/srt/deepseek.txt)
- [videotrans/prompts/srt/gemini.txt](videotrans/prompts/srt/gemini.txt)
- [videotrans/prompts/srt/localllm.txt](videotrans/prompts/srt/localllm.txt)
- [videotrans/prompts/srt/openrouter.txt](videotrans/prompts/srt/openrouter.txt)
- [videotrans/recognition/_gemini.py](videotrans/recognition/_gemini.py)
- [videotrans/translator/_ai302.py](videotrans/translator/_ai302.py)
- [videotrans/translator/_azure.py](videotrans/translator/_azure.py)
- [videotrans/translator/_chatgpt.py](videotrans/translator/_chatgpt.py)
- [videotrans/translator/_deepseek.py](videotrans/translator/_deepseek.py)
- [videotrans/translator/_gemini.py](videotrans/translator/_gemini.py)
- [videotrans/translator/_huoshan.py](videotrans/translator/_huoshan.py)
- [videotrans/translator/_localllm.py](videotrans/translator/_localllm.py)
- [videotrans/translator/_openrouter.py](videotrans/translator/_openrouter.py)
- [videotrans/translator/_qwenmt.py](videotrans/translator/_qwenmt.py)
- [videotrans/translator/_siliconflow.py](videotrans/translator/_siliconflow.py)
- [videotrans/translator/_xiaomi.py](videotrans/translator/_xiaomi.py)
- [videotrans/translator/_zhipuai.py](videotrans/translator/_zhipuai.py)
- [videotrans/ui/deepseek.py](videotrans/ui/deepseek.py)
- [videotrans/ui/xiaomi.py](videotrans/ui/xiaomi.py)
- [videotrans/winform/chatgpt.py](videotrans/winform/chatgpt.py)
- [videotrans/winform/deepseek.py](videotrans/winform/deepseek.py)
- [videotrans/winform/localllm.py](videotrans/winform/localllm.py)
- [videotrans/winform/xiaomi.py](videotrans/winform/xiaomi.py)

</details>



This document describes the LLM-based translation system in PyVideoTrans, which leverages Large Language Models to provide high-quality translation for video subtitles and text. This system supports multiple LLM services including OpenAI's ChatGPT, Google's Gemini, Anthropic's Claude, DeepSeek, and others. For information about traditional API-based translation services, see [Traditional Translation APIs](6.3).

## 1. System Overview

PyVideoTrans uses Large Language Models to translate content with several advantages over conventional translation APIs:

- Context-aware translations that maintain the original meaning.
- Better handling of idioms, slang, and cultural references.
- Ability to preserve formatting and structure of subtitle files via strict prompt engineering.
- Support for specialized vocabulary through glossary injection.

The LLM-based translation system integrates with the broader translation architecture while providing enhanced capabilities for complex translation tasks.

**LLM Translation in PyVideoTrans Architecture**

```mermaid
flowchart TD
    subgraph "Translation_System"
        TransInit["translator/__init__.py"]
        BaseTrans["BaseTrans\nAbstract Base Class"]
        OpenAICampat["OpenAICampat\nBase Class"]
        
        subgraph "LLM_Translators"
            ChatGPT["ChatGPT"]
            DeepSeek["DeepSeek"]
            Claude["Claude"]
            AzureGPT["AzureGPT"]
            LocalLLM["LocalLLM"]
            HuoShan["HuoShan"]
            AI302["AI302"]
            Gemini["Gemini"]
        end
    end
    
    TransCreate["TransCreate\n(Task Orchestrator)"]
    Params["params.json\n(API Keys/URLs)"]
    
    TransCreate --> TransInit
    TransInit --> BaseTrans
    BaseTrans --> OpenAICampat
    BaseTrans --> Gemini
    OpenAICampat --> ChatGPT
    OpenAICampat --> DeepSeek
    OpenAICampat --> AzureGPT
    OpenAICampat --> LocalLLM
    OpenAICampat --> HuoShan
    OpenAICampat --> AI302
    
    Params --> LLM_Translators
```

Sources: [videotrans/translator/_chatgpt.py:11-18](), [videotrans/translator/_gemini.py:14-23](), [videotrans/translator/_deepseek.py:7-17](), [videotrans/translator/_azure.py:6-13](), [videotrans/translator/_localllm.py:8-17]()

## 2. LLM Provider Architecture

The architecture relies on two primary branches: the `OpenAICampat` base class (for providers using OpenAI-compatible APIs) and provider-specific implementations like `Gemini` that use dedicated SDKs.

### 2.1 The OpenAICampat Pattern
Most modern LLM providers (DeepSeek, SiliconFlow, LocalLLM/Ollama, ZhipuAI) follow the OpenAI API specification. PyVideoTrans centralizes this logic in `OpenAICampat`. Subclasses simply define their `ainame`, `api_key`, `api_url`, and `model_name` in `__post_init__`.

**Class Hierarchy and Data Sources**

```mermaid
classDiagram
    class BaseTrans {
        <<abstract>>
        +translate(text_list)
        #_item_task(data)
    }
    class OpenAICampat {
        +api_key: str
        +api_url: str
        +model_name: str
        #_item_task(data)
    }
    class ChatGPT {
        +__post_init__()
    }
    class DeepSeek {
        +reasoning_effort: str
        +extra_body: dict
    }
    class Gemini {
        +api_keys: List[str]
        #_item_task(data)
    }

    BaseTrans <|-- OpenAICampat
    BaseTrans <|-- Gemini
    OpenAICampat <|-- ChatGPT
    OpenAICampat <|-- DeepSeek
    OpenAICampat <|-- AzureGPT
    OpenAICampat <|-- LocalLLM
```

Sources: [videotrans/translator/_chatgpt.py:10-18](), [videotrans/translator/_deepseek.py:7-17](), [videotrans/translator/_azure.py:6-13](), [videotrans/translator/_localllm.py:8-17](), [videotrans/translator/_gemini.py:13-23]()

## 3. Supported LLM Services

PyVideoTrans supports a wide array of LLM services. Many are unified under the `OpenAICampat` class to simplify maintenance.

| LLM Service | Class | Implementation Type | Model Configuration |
|-------------|-------|---------------------|---------------------|
| OpenAI | `ChatGPT` | `OpenAICampat` | `chatgpt_model` [videotrans/translator/_chatgpt.py:17-17]() |
| Google Gemini | `Gemini` | Custom (genai SDK) | `gemini_model` [videotrans/translator/_gemini.py:20-20]() |
| DeepSeek | `DeepSeek` | `OpenAICampat` | Supports "thinking" mode [videotrans/translator/_deepseek.py:15-16]() |
| Azure OpenAI | `AzureGPT` | `OpenAICampat` | `azure_model` [videotrans/translator/_azure.py:12-12]() |
| Local (Ollama) | `LocalLLM` | `OpenAICampat` | `localllm_model` [videotrans/translator/_localllm.py:16-16]() |
| ByteDance | `HuoShan` | `OpenAICampat` | `zijiehuoshan_model` [videotrans/translator/_huoshan.py:13-13]() |
| 302.ai | `AI302` | `OpenAICampat` | `ai302_model` [videotrans/translator/_ai302.py:11-11]() |
| XiaoMi | `XiaoMi` | `OpenAICampat` | `xiaomi_model` [videotrans/translator/_xiaomi.py:11-11]() |

## 4. Implementation Details

### 4.1 Prompt Management
The system uses external template files to manage prompts. These templates are loaded via `tools.get_prompt()` and customized with the target language and glossary [videotrans/translator/_gemini.py:21-21]().

**Core Prompt Principles (e.g., Gemini/LocalLLM):**
1. **Strict 1-to-1 Mapping**: The LLM is instructed never to merge subtitle blocks [videotrans/prompts/srt/gemini.txt:11-14]().
2. **Aggressive Conciseness**: To prevent audio-visual desync during TTS, models are told to be "aggressively concise" [videotrans/prompts/srt/localllm.txt:6-6]().
3. **XML Tagging**: Input is wrapped in `<INPUT>` tags, and the model must output only the SRT content within `<TRANSLATE_TEXT>` tags [videotrans/prompts/srt/deepseek.txt:58-60]().

### 4.2 Gemini Specific Features
The Gemini implementation (`_gemini.py`) includes advanced features:
- **Key Rotation**: It accepts a comma-separated list of API keys in `gemini_key` and rotates them for each request to bypass rate limits [videotrans/translator/_gemini.py:29-30]().
- **Thinking Mode**: Supports `thinking_config` for models like Gemini 2.0 Flash Thinking, with configurable budgets [videotrans/translator/_gemini.py:50-56]().
- **Safety Settings**: Explicitly sets all `HarmCategory` thresholds to `BLOCK_NONE` to prevent translation failures on sensitive video content [videotrans/translator/_gemini.py:61-78]().

### 4.3 Error Handling and Retries
All services use the `tenacity` library for robust retries.
- **Retry Logic**: Configured via `settings.get('retry_nums')` [videotrans/translator/_gemini.py:25-25]().
- **Stop Conditions**: Errors like 400, 403, or 429 (Quota) trigger a `StopTask` exception to prevent useless retries [videotrans/translator/_gemini.py:108-109]().

## 5. Gemini-based Recognition (ASR)

Gemini is uniquely used for speech-to-text via the `GeminiRecogn` class. This allows for multimodal transcription where the model "listens" to audio segments.

1. **VAD Cutting**: Audio is split into segments using `cut_audio()` [videotrans/recognition/_gemini.py:95-95]().
2. **Chunking**: Segments are grouped into batches (default 50) to minimize API calls [videotrans/recognition/_gemini.py:98-99]().
3. **Prompting**: Uses a specialized prompt (`gemini_recogn.txt`) to extract text and speaker labels [videotrans/recognition/_gemini.py:102-102]().
4. **Diarization**: If the model returns speaker tags like `[spk0]`, they are extracted and saved to `speaker.json` [videotrans/recognition/_gemini.py:122-145]().

Sources: [videotrans/recognition/_gemini.py:94-147]()

## 6. Configuration Parameters

LLM services are configured via `params.json` (managed in the UI).

| Provider | API URL Param | Key Param | Model Param |
|----------|---------------|-----------|-------------|
| ChatGPT | `chatgpt_api` | `chatgpt_key` | `chatgpt_model` |
| DeepSeek | Hardcoded v1 | `deepseek_key` | `deepseek_model` |
| Gemini | SDK managed | `gemini_key` | `gemini_model` |
| LocalLLM | `localllm_api`| `localllm_key`| `localllm_model`|

Sources: [videotrans/translator/_chatgpt.py:14-17](), [videotrans/translator/_deepseek.py:11-13](), [videotrans/translator/_gemini.py:20-22](), [videotrans/translator/_localllm.py:12-16]()

## 7. Data Flow: From Subtitle to Translation

```mermaid
sequenceDiagram
    participant Worker as TransCreate
    participant Trans as Gemini/ChatGPT
    participant API as LLM Endpoint
    
    Worker->>Trans: translate(srt_blocks)
    Note over Trans: Load Template: videotrans/prompts/srt/xxx.txt
    Trans->>Trans: Replace {batch_input} with SRT text
    Trans->>API: POST Request (with Prompt + Proxy)
    API-->>Trans: Response with <TRANSLATE_TEXT>...
    Trans->>Trans: Regex Extract content from tags
    Trans-->>Worker: Return Translated SrtItem list
```

Sources: [videotrans/translator/_gemini.py:21-21](), [videotrans/translator/_gemini.py:41-49](), [videotrans/translator/_gemini.py:101-104](), [videotrans/prompts/srt/gemini.txt:59-60]()

---

# Page: Traditional Translation APIs

# Traditional Translation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/translator/_deepl.py](videotrans/translator/_deepl.py)
- [videotrans/translator/_deeplx.py](videotrans/translator/_deeplx.py)
- [videotrans/translator/_google.py](videotrans/translator/_google.py)
- [videotrans/translator/_libre.py](videotrans/translator/_libre.py)
- [videotrans/translator/_m2m100.py](videotrans/translator/_m2m100.py)
- [videotrans/translator/_microsoft.py](videotrans/translator/_microsoft.py)
- [videotrans/translator/_tencent.py](videotrans/translator/_tencent.py)
- [videotrans/translator/_transapi.py](videotrans/translator/_transapi.py)
- [videotrans/winform/baidu.py](videotrans/winform/baidu.py)
- [videotrans/winform/deepL.py](videotrans/winform/deepL.py)
- [videotrans/winform/deepLX.py](videotrans/winform/deepLX.py)
- [videotrans/winform/tencent.py](videotrans/winform/tencent.py)
- [videotrans/winform/transapi.py](videotrans/winform/transapi.py)

</details>



Traditional translation APIs in `pyvideotrans` provide integration with established machine translation services. These services typically offer structured REST APIs or SDKs for text-to-text translation, distinguished from LLM-based services by their specialized focus and deterministic output formats.

## Overview

The system supports a wide array of providers, ranging from free web-scraping based solutions to professional paid APIs and local self-hosted models.

### Supported Traditional Translation Services

```mermaid
graph TB
    subgraph "Web/Free Services"
        GOOGLE["Google (Web)"]
        MICROSOFT["Microsoft Edge (Web)"]
    end
    
    subgraph "Commercial APIs"
        BAIDU["Baidu Translate"]
        TENCENT["Tencent TMT"]
        DEEPL["DeepL Pro/Free API"]
        CAMBAI["Camb.ai"]
    end
    
    subgraph "Self-Hosted & Local"
        M2M100["M2M100 (Local CTranslate2)"]
        LIBRE["LibreTranslate"]
        DEEPLX["DeepLX (Proxy)"]
        TRANSAPI["Custom TransAPI"]
    end

    GOOGLE --- _google["_google.py"]
    MICROSOFT --- _microsoft["_microsoft.py"]
    DEEPL --- _deepl["_deepl.py"]
    TENCENT --- _tencent["_tencent.py"]
    M2M100 --- _m2m100["_m2m100.py"]
```

Sources: [videotrans/translator/_google.py:16-16](), [videotrans/translator/_microsoft.py:16-16](), [videotrans/translator/_deepl.py:17-17](), [videotrans/translator/_tencent.py:18-18](), [videotrans/translator/_m2m100.py:56-56]()

## Implementation Architecture

All traditional translators inherit from `BaseTrans` and implement the `_item_task` method. They utilize the `tenacity` library for robust retry logic, governed by the `retry_nums` setting in `cfg.json`.

### Translation Request Flow

```mermaid
sequenceDiagram
    participant Worker as Translation Worker
    participant Provider as Provider Class (e.g., Google)
    participant API as External API Endpoint

    Worker->>Provider: _item_task(data)
    Note over Provider: Join list to string with \n
    Provider->>Provider: _exit() check
    Provider->>API: HTTP Request (requests/tencentcloud-sdk)
    alt Success
        API-->>Provider: Response Data
        Provider-->>Worker: Cleaned Translated Text
    alt Failure (Retryable)
        API-->>Provider: 5xx / Timeout
        Note over Provider: Tenacity Retries (wait_fixed 2s)
    alt Failure (Fatal)
        API-->>Provider: 4xx / Auth Error
        Provider-->>Worker: raise TranslateSrtError
    end
```

Sources: [videotrans/translator/_google.py:19-22](), [videotrans/translator/_microsoft.py:18-20](), [videotrans/translator/_deeplx.py:35-37]()

## Provider Details

### Google & Microsoft (Web-based)
These providers use web-scraping or undocumented internal APIs (like Edge Translation).
- **Google**: Scrapes the mobile translation page using a specific User-Agent [videotrans/translator/_google.py:24-28](). It uses regex to extract the result from `<div class="result-container">` [videotrans/translator/_google.py:33-33]().
- **Microsoft**: First fetches an auth token from `edge.microsoft.com/translate/auth` [videotrans/translator/_microsoft.py:25-25](), then calls the Cognitive Services API [videotrans/translator/_microsoft.py:34-36]().

### DeepL & DeepLX
- **DeepL**: Uses the official `deepl` Python SDK [videotrans/translator/_deepl.py:7-7](). Supports glossary IDs via `deepl_gid` [videotrans/translator/_deepl.py:47-47]().
- **DeepLX**: A proxy for DeepL that requires a custom `api_url` [videotrans/translator/_deeplx.py:19-27](). It maps standard language codes to DeepL-specific variants (e.g., `EN` -> `EN-US`, `ZH-CN` -> `ZH-HANS`) [videotrans/translator/_deeplx.py:38-46]().

### Local: M2M100
M2M100 provides offline translation using the `ctranslate2` engine.
- **Model Loading**: Downloads and loads the `m2m100_12b` model into CPU or CUDA [videotrans/translator/_m2m100.py:66-75]().
- **Tokenization**: Uses `SentencePieceProcessor` for encoding and decoding [videotrans/translator/_m2m100.py:103-115]().
- **Mapping**: Uses a internal `_LANGUAGE_CODE_MAP` to convert ISO codes to M2M100 special tokens like `__zh__` [videotrans/translator/_m2m100.py:16-50]().

### Tencent & Baidu
Commercial Chinese providers requiring API keys.
- **Tencent**: Uses `tencentcloud-sdk-python` [videotrans/translator/_tencent.py:7-10](). Supports terminology lists via `TermRepoIDList` [videotrans/translator/_tencent.py:41-42]().
- **Baidu**: Standard implementation requiring `appid` and `secret` (managed in `baidu.py`).

## Configuration & Testing

Each provider has a corresponding UI form in `videotrans/winform/` for credential management and connectivity testing.

### Configuration UI Mapping

| Provider | Winform Module | Key Parameters |
| :--- | :--- | :--- |
| Tencent | `winform/tencent.py` | `tencent_SecretId`, `tencent_SecretKey` |
| DeepL | `winform/deepL.py` | `deepl_authkey`, `deepl_api` |
| DeepLX | `winform/deepLX.py` | `deeplx_address`, `deeplx_key` |
| Custom API | `winform/transapi.py` | `trans_api_url`, `trans_secret` |

Sources: [videotrans/winform/tencent.py:31-36](), [videotrans/winform/deepL.py:30-35](), [videotrans/winform/deepLX.py:28-33](), [videotrans/winform/transapi.py:27-33]()

### The Test System
The `TestSrtTrans` utility is used across all winforms to validate credentials before saving. It instantiates the translator and attempts a sample translation, emitting results via the `uito` signal [videotrans/winform/deepLX.py:23-25](), [videotrans/winform/transapi.py:23-25]().

## Error Handling
The system uses specialized exceptions defined in `videotrans.configure.excepts`:
- `TranslateSrtError`: Raised when the API returns a successful HTTP code but an error in the JSON body [videotrans/translator/_transapi.py:36-36]().
- `StopTask`: Raised during initialization if the configuration (like URL) is fundamentally invalid [videotrans/translator/_deeplx.py:21-21](), [videotrans/translator/_libre.py:22-22]().
- `NO_RETRY_EXCEPT`: A tuple of exceptions that should bypass the `tenacity` retry loop [videotrans/translator/_google.py:19-19]().

Sources: [videotrans/translator/_google.py:9-10](), [videotrans/translator/_deeplx.py:9-9](), [videotrans/translator/_transapi.py:7-7]()

---

# Page: Text-to-Speech System

# Text-to-Speech System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)
- [videotrans/tts/_ai302tts.py](videotrans/tts/_ai302tts.py)
- [videotrans/tts/_azuretts.py](videotrans/tts/_azuretts.py)
- [videotrans/tts/_elevenlabs.py](videotrans/tts/_elevenlabs.py)
- [videotrans/tts/_minimaxi.py](videotrans/tts/_minimaxi.py)
- [videotrans/tts/_openaitts.py](videotrans/tts/_openaitts.py)

</details>



The Text-to-Speech (TTS) System is responsible for generating dubbed audio from translated subtitles in the pyvideotrans application. This system supports a wide range of providers, from cloud-based services like Azure and OpenAI to local inference engines like F5-TTS, GPT-SoVITS, and ChatTTS.

For information about the overall video processing pipeline, see [Video Processing Pipeline](#4). For subtitle translation that feeds into TTS, see [Translation System](#6). For audio-video synchronization details, see [Audio-Video Synchronization](#4.3).

## TTS System Architecture

The TTS system follows a provider factory pattern. The `videotrans/tts/__init__.py` file acts as a registry, mapping integer IDs to `ChannelProvider` objects that specify implementation modules and UI configuration forms.

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User selects TTS Provider"]
        UI["TTS Settings UI"]
    end

    subgraph "Code Entity Space: videotrans/tts/"
        Init["__init__.py<br/>_ID_NAME_DICT Registry"]
        Base["_base.py<br/>BaseTTS Class"]
        
        subgraph "Engines"
            Edge["_edgetts.py<br/>EDGE_TTS (0)"]
            Azure["_azuretts.py<br/>AZURE_TTS (28)"]
            OpenAI["_openaitts.py<br/>OPENAI_TTS (18)"]
            F5["_f5tts.py<br/>F5_TTS (8)"]
            Clone["_clone.py<br/>CLONE_VOICE_TTS (26)"]
        end
    end

    subgraph "Task Orchestration"
        DubbingSrt["task/_dubbing.py<br/>DubbingSrt Task"]
        RoleMgr["util/help_role.py<br/>Voice Role Management"]
    end

    User --> UI
    UI --> Init
    Init --> Base
    Base --> Edge
    Base --> Azure
    Base --> OpenAI
    Base --> F5
    Base --> Clone
    DubbingSrt --> Init
    RoleMgr -.-> Init
```

**Sources:** [videotrans/tts/__init__.py:8-111](), [videotrans/tts/_base.py:12-25](), [videotrans/task/_dubbing.py:22-45]()

## Base TTS System

The `BaseTTS` class provides the foundation for all TTS implementations, handling common functionality like thread management, audio processing, and speech parameter normalization.

### Core Components and Dispatch
The system utilizes a `ThreadPoolExecutor` to handle concurrent synthesis of multiple subtitle lines. The number of concurrent threads is governed by `params['dubbing_thread']`.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Base Class** | `BaseTTS` | Abstract interface for `_run()` and shared utilities like `convert_to_wav()`. |
| **Data Structure** | `data_item` | Dictionary containing `text`, `role`, `filename`, and timing. |
| **Parameter Normalization** | `_fomat_vrp()` | Standardizes `rate`, `volume`, and `pitch` strings (e.g., adding `+` or `%`). |
| **Multi-threading** | `_local_mul_thread()` | Dispatches tasks to `ThreadPoolExecutor`. |

For deep technical details on the base class and roles, see [TTS Architecture and Base Classes](#7.1).

**Sources:** [videotrans/tts/_base.py:17-217](), [videotrans/tts/_base.py:55-75](), [videotrans/tts/_base.py:134-169]()

## TTS Engines and Providers

The application supports over 30 TTS providers. These are categorized into local built-in engines, local API-based engines, and cloud-based services.

### Provider Classification

```mermaid
graph LR
    subgraph "Local Built-in"
        Piper["Piper"]
        Kokoro["Kokoro"]
        Moss["MOSS-TTS"]
    end

    subgraph "Local API / Clone"
        GPTSoVITS["GPT-SoVITS"]
        F5TTS["F5-TTS"]
        CosyVoice["CosyVoice"]
        ChatTTS["ChatTTS"]
    end

    subgraph "Cloud API"
        Azure["Azure AI"]
        OpenAI["OpenAI TTS"]
        Edge["Edge-TTS (Free)"]
        Eleven["ElevenLabs"]
    end

    Init["videotrans/tts/__init__.py"] --> LocalBuiltin
    Init --> LocalAPI
    Init --> CloudAPI
```

### Voice Role Management
Voice roles are managed via `videotrans/util/help_role.py`. Some providers (like Edge or Azure) have roles that change based on the target language, tracked in `CHANGE_BY_LANGUAGE`. Others support voice cloning, identified in the `SUPPORT_CLONE` list.

| Provider ID | Implementation Class | File |
|-------------|----------------------|------|
| `EDGE_TTS` (0) | `EdgeTTS` | `videotrans/tts/_edgetts.py` |
| `AZURE_TTS` (28) | `AzureTTS` | `videotrans/tts/_azuretts.py` |
| `OPENAI_TTS` (18) | `OPENAITTS` | `videotrans/tts/_openaitts.py` |
| `F5_TTS` (8) | `F5TTS` | `videotrans/tts/_f5tts.py` |
| `AI302_TTS` (29) | `AI302` | `videotrans/tts/_ai302tts.py` |

For details on individual engine implementations and their configuration forms, see [TTS Engines and Providers](#7.2).

**Sources:** [videotrans/tts/__init__.py:52-70](), [videotrans/tts/_azuretts.py:13-15](), [videotrans/tts/_openaitts.py:14-16](), [videotrans/tts/_ai302tts.py:15-18]()

## Task Orchestration and Dubbing

The `DubbingSrt` task class in `videotrans/task/_dubbing.py` orchestrates the dubbing workflow. It prepares the subtitle queue, handles multi-role assignments, invokes the TTS engine, and manages the resulting audio files.

### Multi-role Assignment
The system allows assigning specific voice roles to individual subtitle lines through `is_multi_role` logic. If enabled, it fetches roles from `config.dubbing_role`; otherwise, it uses the global default role.

### Cache and Persistence
To optimize processing, the system uses MD5 hashing of the text and voice parameters to cache generated audio. This prevents redundant API calls for unchanged subtitle lines.

**Sources:** [videotrans/task/_dubbing.py:72-175](), [videotrans/task/_dubbing.py:134-156]()

## Audio-Video Synchronization

After audio generation, the system must align the dubbed audio with the video timeline. This is handled by the `SpeedRate` engine.

*   **Speed Adjustment:** If dubbed audio is longer than the original subtitle duration, the system can automatically accelerate the audio or slow down the video (or both) to maintain synchronization.
*   **Silence Handling:** The `remove_silence` setting allows trimming silence from the end of generated audio segments to improve timing precision.

For details on the synchronization logic, see [Audio-Video Synchronization](#4.3).

**Sources:** [videotrans/task/_rate.py:228-310](), [videotrans/tts/_base.py:116-125]()

---

# Page: TTS Architecture and Base Classes

# TTS Architecture and Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/recognition/_base.py](videotrans/recognition/_base.py)
- [videotrans/task/_rate.py](videotrans/task/_rate.py)
- [videotrans/translator/_base.py](videotrans/translator/_base.py)
- [videotrans/tts/_base.py](videotrans/tts/_base.py)
- [videotrans/tts/_edgetts.py](videotrans/tts/_edgetts.py)
- [videotrans/util/ListenVoice.py](videotrans/util/ListenVoice.py)
- [videotrans/util/TestSTT.py](videotrans/util/TestSTT.py)
- [videotrans/util/help_ffmpeg.py](videotrans/util/help_ffmpeg.py)
- [videotrans/util/help_role.py](videotrans/util/help_role.py)
- [videotrans/winform/fn_peiyin.py](videotrans/winform/fn_peiyin.py)
- [videotrans/winform/fn_peiyinrole.py](videotrans/winform/fn_peiyinrole.py)

</details>



This page documents the Text-to-Speech (TTS) system architecture, focusing on the base classes and common functionality that all TTS providers inherit from. This covers the foundational infrastructure for generating dubbed audio from translated text.

## Architecture Overview

The TTS system is built around a base class architecture that provides common functionality for all TTS providers while allowing specialized implementations for different services. It supports both standard multi-threaded execution and asynchronous event loops for modern providers like Edge TTS.

## TTS Base Class Architecture

### BaseTTS Core Structure

The `BaseTTS` class serves as the foundation for all TTS implementations, providing standardized interfaces and common functionality. It inherits from `BaseCon` to support task control (pause/stop) and UI signaling.

```mermaid
graph TB
    subgraph "TTS Base Architecture"
        BaseCon["BaseCon<br/>videotrans/configure/base.py"]
        BaseTTS["BaseTTS<br/>videotrans/tts/_base.py"]
        
        subgraph "Execution Control"
            RunMethod["run()<br/>Main Entry Point"]
            ExecMethod["_exec()<br/>Subclass Implementation"]
            LocalMulti["_local_mul_thread()<br/>ThreadPool Dispatcher"]
            AsyncLoop["asyncio Event Loop<br/>for Coroutines"]
        end
        
        subgraph "Data Structures"
            QueueTTS["queue_tts<br/>List[Dict]"]
            RoleDict["roledict<br/>Voice Mapping"]
            TaskCfgTTS["TaskCfgTTS<br/>Configuration Dataclass"]
        end
        
        subgraph "Support Classes"
            DubbingSrt["DubbingSrt<br/>videotrans/task/dubbing.py"]
            ListenVoice["ListenVoice<br/>videotrans/util/ListenVoice.py"]
            HelpRole["help_role.py<br/>Role Management"]
        end
    end
    
    BaseCon --> BaseTTS
    BaseTTS --> RunMethod
    RunMethod --> ExecMethod
    ExecMethod --> LocalMulti
    RunMethod -.-> AsyncLoop
    
    DubbingSrt --> BaseTTS
    ListenVoice --> BaseTTS
    BaseTTS --> QueueTTS
    BaseTTS --> HelpRole
```
**Sources:** [videotrans/tts/_base.py:24-61](), [videotrans/tts/_base.py:71-126](), [videotrans/util/ListenVoice.py:4-22]()

### Key Base Class Properties

The `BaseTTS` class manages several critical properties for TTS processing:

| Property | Type | Purpose |
|----------|------|---------|
| `tts_type` | `int` | Integer identifier for the TTS provider |
| `queue_tts` | `List[Dict]` | List of subtitle items to be converted to speech |
| `roledict` | `Dict` | Reference audio or character role dictionary |
| `dub_nums` | `int` | Concurrent thread count (from `settings.get('dubbing_thread')`) |
| `volume` | `str` | Default volume format (e.g., `+0%`) |
| `rate` | `str` | Default speech rate format (e.g., `+0%`) |
| `pitch` | `str` | Default pitch format (e.g., `+0Hz`) |

**Sources:** [videotrans/tts/_base.py:24-60]()

## Processing and Dispatch Strategies

The `BaseTTS.run()` method determines the execution strategy based on the implementation of the `_exec()` method in subclasses.

### Async vs. ThreadPool Dispatch

1.  **Async Strategy (e.g., Edge TTS):** If `_exec` is a coroutine function, `BaseTTS` manages an `asyncio` event loop. It handles loop creation, task cancellation, and graceful shutdown of asynchronous generators.
2.  **ThreadPool Strategy (Standard):** For synchronous providers, `_exec` typically calls `_local_mul_thread()`, which uses a `ThreadPoolExecutor` to process `queue_tts` items concurrently.

**Sources:** [videotrans/tts/_base.py:81-124](), [videotrans/tts/_base.py:152-205](), [videotrans/tts/_edgetts.py:134-188]()

## Voice Role Management (`help_role.py`)

Voice roles are managed through a centralized utility that handles provider-specific fetching, JSON caching, and role mapping.

### Role Data Flow

```mermaid
graph LR
    subgraph "Role Management Space"
        HelpRole["videotrans/util/help_role.py"]
        VoiceJSON["/videotrans/voicejson/*.json<br/>Local Cache"]
        ProviderAPI["External TTS APIs<br/>Azure, ElevenLabs, etc."]
    end

    subgraph "Code Entities"
        GetEdge["get_edge_rolelist()"]
        GetAzure["get_azure_rolelist()"]
        GetPiper["get_piper_role()"]
        GetCamb["get_camb_role()"]
    end

    HelpRole --> GetEdge
    HelpRole --> GetAzure
    GetEdge <--> VoiceJSON
    GetAzure <--> ProviderAPI
    GetPiper --> VoiceJSON
```

**Key Functions:**
- `get_edge_rolelist()`: Fetches and caches roles for Edge TTS. [videotrans/util/help_role.py:150-165]()
- `get_azure_rolelist()`: Manages Microsoft Azure voice lists. [videotrans/util/help_role.py:168-186]()
- `get_camb_role()`: Handles Camb.ai voice cloning roles. [videotrans/util/help_role.py:17-53]()

**Sources:** [videotrans/util/help_role.py:1-189]()

## Task Orchestration

### DubbingSrt and TaskCfgTTS

The `DubbingSrt` class is the primary task executor for dubbing. It utilizes `TaskCfgTTS` for configuration and invokes the TTS system.

- **TaskCfgTTS**: A dataclass holding input files, output paths, and TTS settings. [videotrans/task/taskcfg.py]()
- **DubbingSrt**: Orchestrates the dubbing of an entire SRT file. [videotrans/task/dubbing.py]()

### ListenVoice Preview System

The `ListenVoice` class provides a preview mechanism. It is a `QThread` that calls `tts.run()` with `play=True` and `is_test=True` to generate and immediately play a single audio snippet without processing a full video task.

**Sources:** [videotrans/util/ListenVoice.py:4-30](), [videotrans/winform/fn_peiyin.py:112-150]()

## Audio-Video Synchronization Strategies

During the dubbing phase, the system must align generated audio with the video timeline. This is handled by logic often referred to as `SpeedRate`.

### Synchronization Logic

| Scenario | Audio Strategy | Video Strategy |
| :--- | :--- | :--- |
| **Audio > Subtitle Duration** | Speed up audio (Rubberband/atempo) | Slow down video (`setpts`) |
| **Audio < Subtitle Duration** | No change (or add silence) | No change (cut to next start) |
| **Extreme Mismatch (>1.2x)** | 50% Audio speedup | 50% Video slowdown |

```mermaid
graph TD
    subgraph "Sync Decision Logic"
        Calc["_calculate_adjustments()"]
        AudioLen["Audio Duration"]
        SubLen["Subtitle Duration"]
    end

    subgraph "FFmpeg Implementation"
        PTS["setpts=X*PTS"]
        VFR["-fps_mode vfr"]
        Rubber["pyrubberband"]
    end

    AudioLen --> Calc
    SubLen --> Calc
    Calc -->|Audio > 1.2x| PTS
    Calc -->|Audio <= 1.2x| Rubber
    PTS --> VFR
```

**Sources:** [videotrans/task/_rate.py:23-40](), [videotrans/task/_rate.py:96-149]()

---

# Page: TTS Engines and Providers

# TTS Engines and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/mosstts/args.py](videotrans/mosstts/args.py)
- [videotrans/process/tts_fun.py](videotrans/process/tts_fun.py)
- [videotrans/recognition/_glmasr.py](videotrans/recognition/_glmasr.py)
- [videotrans/recognition/_qwenasrlocal.py](videotrans/recognition/_qwenasrlocal.py)
- [videotrans/recognition/_whispernet.py](videotrans/recognition/_whispernet.py)
- [videotrans/tts/_ai302tts.py](videotrans/tts/_ai302tts.py)
- [videotrans/tts/_azuretts.py](videotrans/tts/_azuretts.py)
- [videotrans/tts/_chatterbox.py](videotrans/tts/_chatterbox.py)
- [videotrans/tts/_chattts.py](videotrans/tts/_chattts.py)
- [videotrans/tts/_clone.py](videotrans/tts/_clone.py)
- [videotrans/tts/_cosyvoice.py](videotrans/tts/_cosyvoice.py)
- [videotrans/tts/_doubao2.py](videotrans/tts/_doubao2.py)
- [videotrans/tts/_elevenlabs.py](videotrans/tts/_elevenlabs.py)
- [videotrans/tts/_f5tts.py](videotrans/tts/_f5tts.py)
- [videotrans/tts/_fishtts.py](videotrans/tts/_fishtts.py)
- [videotrans/tts/_geminitts.py](videotrans/tts/_geminitts.py)
- [videotrans/tts/_gptsovits.py](videotrans/tts/_gptsovits.py)
- [videotrans/tts/_index.py](videotrans/tts/_index.py)
- [videotrans/tts/_kokoro.py](videotrans/tts/_kokoro.py)
- [videotrans/tts/_minimaxi.py](videotrans/tts/_minimaxi.py)
- [videotrans/tts/_mosstts.py](videotrans/tts/_mosstts.py)
- [videotrans/tts/_omnivoice.py](videotrans/tts/_omnivoice.py)
- [videotrans/tts/_openaitts.py](videotrans/tts/_openaitts.py)
- [videotrans/tts/_piper.py](videotrans/tts/_piper.py)
- [videotrans/tts/_qwenttslocal.py](videotrans/tts/_qwenttslocal.py)
- [videotrans/tts/_ttsapi.py](videotrans/tts/_ttsapi.py)
- [videotrans/ui/f5tts.py](videotrans/ui/f5tts.py)
- [videotrans/ui/omnivoice.py](videotrans/ui/omnivoice.py)
- [videotrans/ui/qwenttslocal.py](videotrans/ui/qwenttslocal.py)
- [videotrans/ui/videoandsrt.py](videotrans/ui/videoandsrt.py)
- [videotrans/winform/azuretts.py](videotrans/winform/azuretts.py)
- [videotrans/winform/chatterbox.py](videotrans/winform/chatterbox.py)
- [videotrans/winform/chattts.py](videotrans/winform/chattts.py)
- [videotrans/winform/clone.py](videotrans/winform/clone.py)
- [videotrans/winform/cosyvoice.py](videotrans/winform/cosyvoice.py)
- [videotrans/winform/elevenlabs.py](videotrans/winform/elevenlabs.py)
- [videotrans/winform/f5tts.py](videotrans/winform/f5tts.py)
- [videotrans/winform/fishtts.py](videotrans/winform/fishtts.py)
- [videotrans/winform/gptsovits.py](videotrans/winform/gptsovits.py)
- [videotrans/winform/kokoro.py](videotrans/winform/kokoro.py)
- [videotrans/winform/omnivoice.py](videotrans/winform/omnivoice.py)
- [videotrans/winform/openaitts.py](videotrans/winform/openaitts.py)
- [videotrans/winform/qwentts.py](videotrans/winform/qwentts.py)
- [videotrans/winform/qwenttslocal.py](videotrans/winform/qwenttslocal.py)
- [videotrans/winform/ttsapi.py](videotrans/winform/ttsapi.py)

</details>



This document covers the individual Text-to-Speech (TTS) service implementations and providers available in the pyvideotrans application. Each provider offers different capabilities, voice quality, and integration approaches to convert translated text into speech for video dubbing.

For information about the overall TTS system architecture and base classes, see [TTS Architecture and Base Classes (7.1)](). For service configuration and API key management, see [Service Configuration and Settings (8.1)]().

## Available TTS Providers

The application supports a wide array of TTS providers, ranging from cloud-based APIs to local inference engines. Each provider inherits from `BaseTTS` [videotrans/tts/_base.py:13]() and implements specific logic for its engine.

| Provider | Class Name | Implementation File | Key Features |
|----------|------------|---------------------|--------------|
| **Edge TTS** | `EdgeTTS` | `_edgetts.py` | Async/WebSocket, free high-quality voices |
| **Azure TTS** | `AzureTTS` | `_azuretts.py` | SSML support, high stability [videotrans/tts/_azuretts.py:13]() |
| **OpenAI TTS** | `OPENAITTS` | `_openaitts.py` | Streaming, custom instructions [videotrans/tts/_openaitts.py:14]() |
| **ElevenLabs** | `ElevenLabsC` | `_elevenlabs.py` | Premium quality, voice cloning [videotrans/tts/_elevenlabs.py:15]() |
| **GPT-SoVITS** | `GPTSoVITS` | `_gptsovits.py` | Few-shot voice cloning, local/remote [videotrans/tts/_gptsovits.py:18]() |
| **F5-TTS** | `F5TTS` | `_f5tts.py` | Diffusion-based local cloning [videotrans/tts/_f5tts.py:10]() |
| **CosyVoice** | `CosyVoice` | `_cosyvoice.py` | 3s instant cloning [videotrans/tts/_cosyvoice.py:13]() |
| **Piper** | `PiperTTS` | `_piper.py` | Fast local ONNX inference [videotrans/tts/_piper.py:12]() |
| **Kokoro** | `KokoroTTS` | `_kokoro.py` | Lightweight high-quality local TTS |
| **OmniVoice** | `OmniVoice` | `_omnivoice.py` | Multi-language Gradio-based cloning [videotrans/tts/_omnivoice.py:13]() |

## TTS Provider Data Flow

The following diagram bridges the "Natural Language Space" (user intent) to the "Code Entity Space" (specific classes and functions).

```mermaid
graph TD
    subgraph "User Interface (Natural Language Space)"
        UI_SELECT["Select Voice Role"]
        UI_PREVIEW["Click Preview Button"]
    end

    subgraph "Provider Dispatcher (Code Entity Space)"
        LV["ListenVoice Class<br/>videotrans/util/ListenVoice.py"]
        DSRT["DubbingSrt Class<br/>videotrans/process/tts_fun.py"]
    end

    subgraph "Individual Implementations"
        AZ["AzureTTS._run()<br/>videotrans/tts/_azuretts.py"]
        GS["GPTSoVITS._run()<br/>videotrans/tts/_gptsovits.py"]
        F5["F5TTS._run()<br/>videotrans/tts/_f5tts.py"]
        PP["PiperTTS._exec()<br/>videotrans/tts/_piper.py"]
    end

    UI_SELECT --> LV
    UI_PREVIEW --> LV
    LV --> AZ
    LV --> GS
    LV --> F5
    DSRT --> PP
```

Sources: [videotrans/util/ListenVoice.py](), [videotrans/process/tts_fun.py](), [videotrans/tts/_azuretts.py:16](), [videotrans/tts/_gptsovits.py:28](), [videotrans/tts/_piper.py:38]()

## Local & Clone-based Providers

### GPT-SoVITS Implementation
The `GPTSoVITS` provider supports both standard roles and instant cloning. It communicates via a REST API (typically the GPT-SoVITS WebUI API).

- **Reference Audio**: For cloning (`role == 'clone'`), it requires a `ref_wav` [videotrans/tts/_gptsovits.py:39-43]().
- **Audio Pre-processing**: It automatically truncates reference audio longer than 10s and pads audio shorter than 3s [videotrans/tts/_gptsovits.py:46-53]().
- **API Versions**: Supports both V1 and V2 (via `/tts` endpoint and `speed_factor` param) [videotrans/tts/_gptsovits.py:64-76]().

### Gradio-based Providers (F5-TTS, CosyVoice, OmniVoice)
Many modern local TTS engines are implemented via the `GradioBase` class, which uses `gradio_client` to communicate with local or remote WebUI instances.

- **F5-TTS**: Implements `_run` by sending `ref_audio_input` and `gen_text_input` to the `/basic_tts` endpoint [videotrans/tts/_f5tts.py:21-31]().
- **CosyVoice**: Specifically uses the "3s极速复刻" (3s instant cloning) mode by default [videotrans/tts/_cosyvoice.py:31]().
- **OmniVoice**: Maps standard language codes (e.g., `en`, `zh`) to full language names required by the engine (e.g., `English`, `Chinese`) [videotrans/tts/_omnivoice.py:17-54]().

Sources: [videotrans/tts/_gptsovits.py:18](), [videotrans/tts/_f5tts.py:10](), [videotrans/tts/_cosyvoice.py:13](), [videotrans/tts/_omnivoice.py:13]()

## Cloud-based Providers

### Azure Cognitive Services
The `AzureTTS` implementation uses the `azure.cognitiveservices.speech` SDK.
- **SSML Generation**: It dynamically constructs an SSML string including `<prosody>` tags for `rate`, `pitch`, and `volume` [videotrans/tts/_azuretts.py:28-37]().
- **Retries**: Wrapped in a `@retry` decorator to handle transient network issues [videotrans/tts/_azuretts.py:15]().

### OpenAI TTS
The `OPENAITTS` provider uses the official `OpenAI` Python client.
- **Streaming**: It uses `with_streaming_response` to write audio chunks to disk as they arrive [videotrans/tts/_openaitts.py:28-38]().
- **Format**: Requests `response_format="wav"` to avoid additional conversion steps [videotrans/tts/_openaitts.py:33]().

### ElevenLabs
The `ElevenLabsC` provider integrates the `elevenlabs` SDK.
- **Model Selection**: Uses `elevenlabstts_models` from configuration [videotrans/tts/_elevenlabs.py:32]().
- **Voice Settings**: Hardcodes stability (0.8) and similarity boost (1.0) while allowing dynamic `speed` [videotrans/tts/_elevenlabs.py:37-43]().

Sources: [videotrans/tts/_azuretts.py:13](), [videotrans/tts/_openaitts.py:14](), [videotrans/tts/_elevenlabs.py:15]()

## Local Inference Engines (Direct Integration)

### Piper TTS
`PiperTTS` is a fast, local engine using ONNX models.
- **Model Management**: It automatically downloads `.onnx` and `.json` files from HuggingFace if not present locally [videotrans/tts/_piper.py:19-34]().
- **Execution**: Overrides `_exec` to process the entire queue in one model load cycle for efficiency [videotrans/tts/_piper.py:38-63]().

### Chatterbox
`ChatterBoxTTS` is a multilingual engine integrated via the `chatterbox` library.
- **Device Detection**: Uses `mps_or_cpu()` or `cuda` for inference [videotrans/tts/_chatterbox.py:35]().
- **Configuration**: Exposes `chatterbox_cfg_weight` and `chatterbox_exaggeration` parameters [videotrans/tts/_chatterbox.py:39-40]().

Sources: [videotrans/tts/_piper.py:12](), [videotrans/tts/_chatterbox.py:18]()

## Configuration and UI Forms

Every provider has a corresponding UI form in `videotrans/winform/` that handles user settings and connectivity tests.

```mermaid
graph LR
    subgraph "UI Form Logic"
        F5_WIN["videotrans/winform/f5tts.py"]
        GS_WIN["videotrans/winform/gptsovits.py"]
    end

    subgraph "UI Component"
        F5_UI["F5TTSForm<br/>videotrans/component/set_form.py"]
        GS_UI["GPTSoVITSForm<br/>videotrans/component/set_form.py"]
    end

    subgraph "Persistence"
        PRM["params.json<br/>videotrans/configure/config.py"]
    end

    F5_WIN --> F5_UI
    GS_WIN --> GS_UI
    F5_WIN -- "params.save()" --> PRM
    GS_WIN -- "params.save()" --> PRM
```

### Example: F5-TTS Configuration
The `openwin()` function in `videotrans/winform/f5tts.py` initializes the `F5TTSForm` [videotrans/winform/f5tts.py:73](). It manages URLs for multiple related engines: F5-TTS, Spark-TTS, Index-TTS, and Dia-TTS [videotrans/winform/f5tts.py:78-82]().

### Example: GPT-SoVITS Configuration
The form allows users to define custom roles using a specific format: `audio_name.wav#text#language` [videotrans/winform/gptsovits.py:46-55](). The `test()` function uses `ListenVoice` to verify the API connection before saving [videotrans/winform/gptsovits.py:33-41]().

Sources: [videotrans/winform/f5tts.py:3](), [videotrans/winform/gptsovits.py:1](), [videotrans/ui/f5tts.py:10]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/ui/fanyi.py](videotrans/ui/fanyi.py)
- [videotrans/util/help_role.py](videotrans/util/help_role.py)
- [videotrans/winform/fn_fanyisrt.py](videotrans/winform/fn_fanyisrt.py)
- [videotrans/winform/fn_peiyin.py](videotrans/winform/fn_peiyin.py)
- [videotrans/winform/fn_peiyinrole.py](videotrans/winform/fn_peiyinrole.py)

</details>



This document provides a high-level overview of the advanced functionality and specialized tools available in `pyvideotrans` that extend beyond the standard video translation workflow. These features include sophisticated service configuration, specialized subtitle processing, and a robust testing infrastructure.

## Service Configuration and Settings

The application maintains a complex configuration system to manage API credentials for over 30 external providers, hardware acceleration parameters, and networking preferences.

### Configuration Management
The core of the settings system resides in `AppSettings` and `AppParams`, which persist data to `cfg.json` and `params.json` respectively. The UI entry point for these settings is the `Ui_setini` dialog. Key advanced settings include:
- **Hardware Acceleration**: Support for CUDA, QSV, NVENC, and AMF encoding presets [videotrans/util/tools.py:1001-1050]().
- **Proxy Logic**: Intelligent proxy detection via the Windows registry and a `no_proxy` whitelist specifically for Chinese cloud providers to ensure low-latency API calls [videotrans/util/tools.py:120-155]().

For details, see [Service Configuration and Settings](#8.1).

### Service Integration Map
The following diagram illustrates how the UI configuration forms interact with the underlying parameter persistence layer.

**Service Configuration Flow**
```mermaid
graph TD
    subgraph "UI_Layer"
        SetINI["Ui_setini Dialog"]
        Forms["Provider Forms (Azure, OpenAI, etc.)"]
    end

    subgraph "Persistence_Layer"
        AppSettings["AppSettings (cfg.json)"]
        AppParams["AppParams (params.json)"]
    end

    subgraph "Logic_Layer"
        SetProxy["set_proxy()"]
        CudaDetect["is_cuda()"]
    end

    SetINI --> AppSettings
    Forms --> AppParams
    AppSettings --> SetProxy
    AppParams --> Logic_Layer
    Logic_Layer --> CudaDetect
```
**Sources:** [videotrans/configure/config.py:1-100](), [videotrans/util/tools.py:120-155]()

---

## Subtitle Translation and Processing

Beyond the 9-stage video pipeline, `pyvideotrans` offers standalone tools for manipulating subtitles, dubbing existing SRT files, and merging media streams.

### Specialized Tools
- **Standalone Translation**: The `TranslateSrt` task and `fn_fanyisrt` module allow for batch translation of SRT files using any of the supported LLM or traditional API providers [videotrans/winform/fn_fanyisrt.py:21-157]().
- **Multi-Role Dubbing**: Utilizing `fn_peiyinrole.py` and the `Peiyinformrole` component, users can assign specific TTS voices to different speaker IDs detected in an SRT file [videotrans/winform/fn_peiyinrole.py:18-120]().
- **Format Conversion**: Utilities in `fn_subtitlescover` handle conversions between various subtitle formats.

For details, see [Subtitle Translation and Processing](#8.2).

### Subtitle Processing Architecture
This diagram bridges the natural language concepts of "Dubbing" and "Translation" to the specific code entities that handle them.

**Subtitle Task Dispatcher**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Batch Translation"
        "Role-Based Dubbing"
    end

    subgraph "Code_Entity_Space"
        fn_fanyisrt["fn_fanyisrt.py"]
        fn_peiyinrole["fn_peiyinrole.py"]
        TranslateSrt["TranslateSrt (Task)"]
        DubbingSrt["DubbingSrt (Task)"]
        Peiyinformrole["Peiyinformrole (UI)"]
    end

    "Batch Translation" --> fn_fanyisrt
    fn_fanyisrt --> TranslateSrt
    "Role-Based Dubbing" --> fn_peiyinrole
    fn_peiyinrole --> Peiyinformrole
    Peiyinformrole --> DubbingSrt
```
**Sources:** [videotrans/winform/fn_fanyisrt.py:1-50](), [videotrans/winform/fn_peiyinrole.py:1-50](), [videotrans/task/translate_srt.py:1-30]()

---

## Testing Infrastructure

To ensure stability across dozens of API integrations and hardware configurations, the project employs a comprehensive testing suite.

### Infrastructure Highlights
- **Mock Strategy**: The `conftest.py` file implements a sophisticated mocking strategy for heavy dependencies like `PySide6`, `torch`, and `openai`, allowing tests to run in headless environments [tests/conftest.py:1-50]().
- **Contract Validation**: Tests verify the implementation of base class contracts such as `BaseTrans`, `BaseTTS`, and `BaseRecogn`, ensuring new providers adhere to the expected interface.
- **Exception Coverage**: Dedicated test cases for the `VideoTransError` hierarchy, including `StopTask` and `FFmpegError` handling.

For details, see [Testing Infrastructure](#8.3).

### Test Organization
| Category | Primary Code Entities | Purpose |
| :--- | :--- | :--- |
| **Mocks** | `conftest.py` | Headless execution and API simulation |
| **Interfaces** | `BaseTrans`, `BaseTTS` | Ensuring provider consistency |
| **CLI** | `cli.py` tests | Validating non-GUI execution paths |
| **Utilities** | `help_srt.py`, `tools.py` | Unit testing core helper functions |

**Sources:** [tests/conftest.py:1-100](), [videotrans/task/taskcfg.py:1-50]()

---

# Page: Service Configuration and Settings

# Service Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/whisper_net_setup.md](docs/whisper_net_setup.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [videotrans/configure/config.py](videotrans/configure/config.py)
- [videotrans/configure/whispernet_config.py](videotrans/configure/whispernet_config.py)
- [videotrans/ui/setini.py](videotrans/ui/setini.py)
- [videotrans/util/help_misc.py](videotrans/util/help_misc.py)
- [videotrans/winform/setini.py](videotrans/winform/setini.py)

</details>



This page documents the comprehensive configuration system that manages API keys, service parameters, and application settings throughout the pyvideotrans application. The configuration system handles settings for translation services, TTS providers, speech recognition engines, video processing parameters, and UI preferences.

## Configuration System Architecture

The application uses a centralized configuration system built around the `videotrans.configure.config` module. It manages persistence via `AppSettings` (storing `cfg.json`) and `AppParams` (storing `params.json`), while runtime state is held in the `AppCfg` dataclass.

### Configuration Architecture Overview

```mermaid
graph TB
    subgraph "Persistence Layer"
        CFG_JSON["cfg.json<br/>(AppSettings)"]
        PARAMS_JSON["params.json<br/>(AppParams)"]
        HF_TOKEN["hf_token.txt<br/>HuggingFace Token"]
    end
    
    subgraph "Logic & State"
        CONFIG_MOD["videotrans.configure.config<br/>Global Hub"]
        APP_CFG["AppCfg Dataclass<br/>Runtime Queues & State"]
        SET_INI_LOGIC["videotrans.winform.setini<br/>Save/Load Logic"]
    end
    
    subgraph "UI Configuration"
        SETINI_UI["SetINIForm<br/>Advanced Settings Dialog"]
        UI_SETINI_DEF["videotrans.ui.setini<br/>UI Definitions & Labels"]
    end
    
    subgraph "System Environment"
        ENV_VARS["OS Environment Variables<br/>no_proxy, PATH, HF_HOME"]
        PROXY_CFG["set_proxy()<br/>System/Manual Proxy"]
    end
    
    CFG_JSON <--> CONFIG_MOD
    PARAMS_JSON <--> CONFIG_MOD
    CONFIG_MOD --> APP_CFG
    
    SETINI_UI <--> SET_INI_LOGIC
    SET_INI_LOGIC --> CONFIG_MOD
    UI_SETINI_DEF --> SETINI_UI
    
    CONFIG_MOD --> ENV_VARS
    CONFIG_MOD --> PROXY_CFG
```

Sources: [videotrans/configure/config.py:154-194](), [videotrans/winform/setini.py:12-55](), [videotrans/ui/setini.py:17-144]()

## Environment and Proxy Configuration

The application initializes its environment in `_set_env()` to ensure that internal dependencies like FFmpeg and Torch are correctly located.

### Environment Initialization
- **Path Management**: The application adds its root directory and the `ffmpeg` subdirectory to the system `PATH` [videotrans/configure/config.py:68-71]().
- **Hardware Isolation**: It sets `CUDA_LAUNCH_BLOCKING=1` and `OMP_NUM_THREADS=1` to ensure stable execution [videotrans/configure/config.py:52-54]().
- **Model Caching**: Redirects HuggingFace and ModelScope caches to the local `models` folder [videotrans/configure/config.py:59-61]().

### Proxy and the "No Proxy" Whitelist
The function `set_proxy` manages network connectivity. A critical feature is the `no_proxy` whitelist, which prevents traffic to Chinese cloud providers (Baidu, Tencent, Alibaba) from being routed through international proxies, ensuring low latency and successful authentication for these regional services.

| Category | Domain Whitelist (`no_proxy`) |
| :--- | :--- |
| **Baidu** | `baidu.com, bcebos.com` |
| **Tencent** | `tencentcloudapi.com, myqcloud.com` |
| **Alibaba** | `aliyuncs.com, aliyun.com` |
| **ByteDance** | `volcengineapi.com` |

Sources: [videotrans/configure/config.py:44-71](), [videotrans/configure/contants.py:1-5]()

## Advanced Settings Dialog (`Ui_setini`)

The `SetINIForm` (defined in `videotrans.component.set_form`) is the primary interface for fine-tuning the application. The logic for populating and saving these settings resides in `videotrans.winform.setini`.

### Video Processing & Hardware Acceleration
Settings here control the FFmpeg pipeline used in the final assembly stage.

| Setting | Code Identifier | Technical Detail |
| :--- | :--- | :--- |
| **CRF** | `crf` | Constant Rate Factor (0-51). Lower is higher quality [videotrans/ui/setini.py:39](). |
| **Preset** | `preset` | Encoding speed vs compression ratio (ultrafast to veryslow) [videotrans/ui/setini.py:40](). |
| **Hardware Decode** | `hw_decode` | Forces CUDA decoding during assembly [videotrans/ui/setini.py:44](). |
| **Force Lib** | `force_lib` | Forces software encoding (CPU) for maximum compatibility [videotrans/ui/setini.py:43](). |

### Speech Recognition (Whisper) Parameters
These settings influence how audio is segmented and recognized.

- **VAD Type**: Choice of Voice Activity Detector (e.g., Silero, TenVAD) [videotrans/ui/setini.py:48]().
- **Thresholds**: `threshold` (speech probability) and `no_speech_threshold` (hallucination reduction) [videotrans/ui/setini.py:49-50]().
- **Segmentation**: `min_silence_duration_ms` determines the gap required to split a subtitle [videotrans/ui/setini.py:53]().

Sources: [videotrans/ui/setini.py:38-77](), [videotrans/winform/setini.py:12-50]()

## Configuration Persistence Flow

The saving process in `videotrans.winform.setini.save()` uses a dynamic discovery pattern to collect values from UI widgets and update the global `settings` object.

```mermaid
sequenceDiagram
    participant UI as SetINIForm
    participant Logic as videotrans.winform.setini
    participant CFG as AppSettings (cfg.json)
    participant Hub as tools.set_process
    
    UI->>Logic: Click "Save" (set_ok)
    Note over Logic: Iterate findChildren(QLineEdit)
    Logic->>CFG: settings[name] = text
    Note over Logic: Iterate findChildren(QCheckBox)
    Logic->>CFG: settings[name] = isChecked
    Note over Logic: Special handling for 'hf_token'
    Logic->>CFG: settings.save()
    alt model_list changed
        Logic->>Hub: set_process(type='refreshmodel_list')
    end
    Logic->>UI: close()
```

Sources: [videotrans/winform/setini.py:12-55](), [videotrans/configure/config.py:117-119]()

## Specialized Service Configurations

### Whisper.NET Configuration
For AMD GPU users on Windows, the `WhisperNetConfig` class manages the specialized environment required for Vulkan-based acceleration. It validates the presence of native DLLs in the `deps/native` directory [videotrans/configure/whispernet_config.py:45-65]().

### LLM and AI Settings
- **LLM Chunk Size**: Controls how many subtitle lines are sent to an LLM for re-segmentation at once (`llm_chunk_size`) [videotrans/ui/setini.py:25]().
- **Prompt Initialization**: Custom Whisper prompts can be configured per language to improve recognition accuracy for specific dialects or technical terms [videotrans/ui/setini.py:107-143]().

Sources: [videotrans/configure/whispernet_config.py:11-43](), [videotrans/ui/setini.py:25-27]()

---

# Page: Subtitle Translation and Processing

# Subtitle Translation and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/ui/fanyi.py](videotrans/ui/fanyi.py)
- [videotrans/ui/formatcover.py](videotrans/ui/formatcover.py)
- [videotrans/ui/subtitlescover.py](videotrans/ui/subtitlescover.py)
- [videotrans/ui/vasrt.py](videotrans/ui/vasrt.py)
- [videotrans/ui/videoandaudio.py](videotrans/ui/videoandaudio.py)
- [videotrans/util/help_role.py](videotrans/util/help_role.py)
- [videotrans/util/help_srt.py](videotrans/util/help_srt.py)
- [videotrans/winform/fn_fanyisrt.py](videotrans/winform/fn_fanyisrt.py)
- [videotrans/winform/fn_peiyin.py](videotrans/winform/fn_peiyin.py)
- [videotrans/winform/fn_peiyinrole.py](videotrans/winform/fn_peiyinrole.py)
- [videotrans/winform/fn_subtitlescover.py](videotrans/winform/fn_subtitlescover.py)
- [videotrans/winform/fn_vas.py](videotrans/winform/fn_vas.py)
- [videotrans/winform/fn_videoandaudio.py](videotrans/winform/fn_videoandaudio.py)
- [videotrans/winform/fn_videoandsrt.py](videotrans/winform/fn_videoandsrt.py)
- [videotrans/winform/fn_watermark.py](videotrans/winform/fn_watermark.py)

</details>



This document covers the standalone subtitle translation and processing functionality. This includes dedicated tools for batch subtitle translation, multi-role SRT dubbing, format conversion, and media merging utilities. These tools operate independently from the main 9-stage video processing pipeline but share the same underlying provider factory and utility systems.

## System Overview

The subtitle processing ecosystem consists of specialized GUI windows that dispatch tasks to background workers. It leverages the `translator` and `tts` modules for core logic and `help_srt` for robust parsing.

```mermaid
graph TB
    subgraph "Subtitle Tools Entry Points"
        FANYI["fn_fanyisrt.openwin()"]
        PEIYIN["fn_peiyinrole.openwin()"]
        COVER["fn_subtitlescover.openwin()"]
        VAS["fn_vas.openwin()"]
    end
    
    subgraph "Task Dispatching"
        T_SRT["TranslateSrt Task"]
        D_SRT["DubbingSrt Task"]
        C_TH["CompThread (Conversion/Merge)"]
    end
    
    subgraph "Core Utilities"
        SRT_UTIL["help_srt.py"]
        ROLE_UTIL["help_role.py"]
        FFMPEG["tools.runffmpeg()"]
    end

    FANYI --> T_SRT
    PEIYIN --> D_SRT
    COVER --> C_TH
    VAS --> C_TH
    
    T_SRT --> SRT_UTIL
    D_SRT --> ROLE_UTIL
    C_TH --> FFMPEG
```

**Sources:** [videotrans/winform/fn_fanyisrt.py:7-22](), [videotrans/winform/fn_peiyinrole.py:4-18](), [videotrans/winform/fn_subtitlescover.py:1-12](), [videotrans/winform/fn_vas.py:5-20]()

## Subtitle Translation (fn_fanyisrt)

The `TranslateSrt` task handles batch translation of SRT files. It supports monolingual and bilingual outputs with real-time feedback to the UI via `SignThread`.

### Translation Workflow and Data Flow

```mermaid
sequenceDiagram
    participant UI as "Fanyisrt Window"
    participant Q as "app_cfg.trans_queue"
    participant Task as "TranslateSrt"
    participant Trans as "translator.run()"

    UI->>UI: Select Files & Target Lang
    UI->>Q: Put TranslateSrt(TaskCfgSTS)
    loop Task Execution
        Task->>Trans: Send text blocks
        Trans-->>Task: Return translated text
        Task->>UI: Emit SignMsg(type='subtitle')
    end
    Task->>Task: Save to RESULT_DIR
```

**Sources:** [videotrans/winform/fn_fanyisrt.py:108-158](), [videotrans/ui/fanyi.py:10-101]()

### Key Components
- **Task Configuration:** Uses `TaskCfgSTS` to pass source/target language codes and file paths [videotrans/winform/fn_fanyisrt.py:149-156]().
- **Bilingual Support:** The `out_format` parameter determines if the output is monolingual, target-top bilingual, or target-bottom bilingual [videotrans/ui/fanyi.py:89-93]().
- **AI Integration:** Supports the `aisendsrt` flag, which sends the entire SRT structure to LLMs to preserve context and timing [videotrans/ui/fanyi.py:103-107]().

## Multi-Role SRT Dubbing (fn_peiyinrole)

This tool allows users to assign different TTS voices to different speakers identified in an SRT file. It utilizes `DubbingSrt` for the heavy lifting.

### Role Assignment and Processing

1.  **Parsing:** `help_srt.get_subtitle_from_srt` converts the file into a list of `SrtItem` objects [videotrans/util/help_srt.py:182-203]().
2.  **Role Mapping:** The `Peiyinformrole` UI allows mapping speaker IDs (e.g., "Speaker 0") to specific TTS characters [videotrans/winform/fn_peiyinrole.py:112-145]().
3.  **Voice Fetching:** `help_role.py` provides provider-specific voice lists (Edge, Azure, OpenAI, etc.) and handles caching in `voicejson/*.json` [videotrans/util/help_role.py:17-186]().

**Sources:** [videotrans/winform/fn_peiyinrole.py:63-110](), [videotrans/util/help_role.py:149-165]()

## Subtitle Utilities (help_srt.py)

The `help_srt` module is the central parser for all subtitle operations. It handles format normalization and time-string conversions.

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `get_subtitle_from_srt` | SRT to List[SrtItem] | Handles UTF-8-BOM and GBK encoding fallbacks [videotrans/util/help_srt.py:182-198](). |
| `srt_str_to_listdict` | Regex Parsing | Uses `time_pattern` to extract start/end ms and clean HTML tags [videotrans/util/help_srt.py:111-178](). |
| `ms_to_time_string` | Format Conversion | Converts milliseconds to `HH:MM:SS,mmm` format [videotrans/util/help_srt.py:70-80](). |
| `process_text_to_srt_str` | Plaintext to SRT | Automatically segments long lines (>50 chars) and assigns 1s durations [videotrans/util/help_srt.py:9-35](). |

**Sources:** [videotrans/util/help_srt.py:1-203]()

## Media Merging and Conversion

### Subtitle Format Conversion (fn_subtitlescover)
Converts between SRT, ASS, VTT, and TXT. It uses FFmpeg for ASS/VTT and `help_srt` for TXT extraction.
- **TXT Extraction:** Iterates through `srt_list` and joins only the `text` fields [videotrans/winform/fn_subtitlescover.py:47-51]().
- **FFmpeg Conversion:** Executes `ffmpeg -i input.srt output.vtt` for standard subtitle formats [videotrans/winform/fn_subtitlescover.py:53-58]().

### Video/Audio/Subtitle Merge (fn_vas)
A complex tool for combining disparate media streams into a single MP4.
- **Audio Alignment:** If audio is longer than video, it can truncate, auto-accelerate (via `rubberband`), or perform video freezing [videotrans/winform/fn_vas.py:103-112]().
- **Audio Mixing:** Uses FFmpeg's `amix` filter to blend new dubbing with original background audio if `saveraw` is enabled [videotrans/winform/fn_vas.py:136-148]().
- **Hard/Soft Subtitles:** Supports embedding hard subtitles (via `libx265` and `subtitles` filter) or soft subtitles (as `mov_text` metadata) [videotrans/winform/fn_videoandsrt.py:90-117]().

**Sources:** [videotrans/winform/fn_vas.py:73-168](), [videotrans/winform/fn_videoandsrt.py:56-127]()

## Data Flow: Subtitle Processing

The following diagram maps the transition from user input (Natural Language/Files) to code entities during a merge operation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        INPUT["User selects .srt and .mp4"]
        OPT["User chooses 'Hard Subtitles'"]
    end

    subgraph "Code Entity Space"
        WIN["fn_videoandsrt.openwin()"]
        THREAD["CompThread.run()"]
        UTIL["tools.get_subtitle_from_srt()"]
        WRAP["tools.simple_wrap()"]
        FF["tools.runffmpeg()"]
    end

    INPUT --> WIN
    WIN --> THREAD
    THREAD --> UTIL
    UTIL --> WRAP
    WRAP --> FF
    OPT --> THREAD
```

**Sources:** [videotrans/winform/fn_videoandsrt.py:21-54](), [videotrans/winform/fn_videoandsrt.py:75-88](), [videotrans/winform/fn_videoandsrt.py:119-122]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [tests/test_base_recogn.py](tests/test_base_recogn.py)
- [tests/test_base_trans.py](tests/test_base_trans.py)
- [tests/test_base_tts.py](tests/test_base_tts.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_contants.py](tests/test_contants.py)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_excepts.py](tests/test_excepts.py)
- [tests/test_job_helpers.py](tests/test_job_helpers.py)
- [tests/test_mainwin_actions.py](tests/test_mainwin_actions.py)

</details>



The testing infrastructure of `pyvideotrans` is designed to validate the core logic of the video translation pipeline while minimizing heavy dependencies like PySide6, Torch, and external API connections. The suite focuses on contract validation for base classes, exception hierarchy integrity, and CLI argument parsing.

## Overview and CI Integration

The project utilizes GitHub Actions for continuous integration, specifically targeting Windows environments for build validation.

*   **Workflow**: The `Compile Python` workflow runs on every push to the repository [ .github/workflows/main.yml:1-3]().
*   **Environment**: It utilizes `windows-latest` with Python 3.10 and PyInstaller 6.3.0 [ .github/workflows/main.yml:5-11]().
*   **Dependency Management**: Requirements are pulled from `requirements-win-gpu.txt` to ensure compatibility with hardware acceleration features [ .github/workflows/main.yml:13]().

Sources: [ .github/workflows/main.yml:1-16]()

## Exception Hierarchy and Error Handling

The system uses a structured exception hierarchy based on `VideoTransError` to categorize failures across different stages of the pipeline.

### Exception Contract
All custom exceptions must inherit from `VideoTransError`, which itself is a subclass of the standard `Exception` [ tests/test_excepts.py:16-17]().

| Exception Class | Purpose |
| :--- | :--- |
| `TranslateSrtError` | Errors during subtitle translation [ tests/test_excepts.py:19-20]() |
| `DubbingSrtError` | Errors during the TTS/Dubbing phase [ tests/test_excepts.py:22-23]() |
| `SpeechToTextError` | Errors in the ASR/Recognition phase [ tests/test_excepts.py:25-26]() |
| `FFmpegError` | Failures in external FFmpeg subprocesses [ tests/test_excepts.py:31-32]() |
| `StopTask` | Signal to terminate the current worker task [ tests/test_excepts.py:34-35]() |
| `StopRetry` | Signal to prevent automatic retries of a failed step [ tests/test_excepts.py:37-38]() |

### Error Message Mapping
The utility `get_msg_from_except` is tested to ensure it can extract human-readable strings from both standard Python exceptions and custom `VideoTransError` instances [ tests/test_excepts.py:96-108]().

Sources: [ tests/test_excepts.py:1-108]()

## Base Class Contracts

The testing suite validates the initialization and core utility methods of the three primary abstract base classes.

### BaseRecogn (Speech Recognition)
`BaseRecogn` handles the logic for CJK (Chinese, Japanese, Korean) language detection and subtitle post-processing.
*   **CJK Detection**: The class correctly identifies `zh-cn` and `ja` as CJK, setting `is_cjk` to `True` and the `join_word_flag` to an empty string [ tests/test_base_recogn.py:17-26](). For English, it sets a space as the join flag [ tests/test_base_recogn.py:28-31]().
*   **Post-Fix Logic**: The `_post_fix` method is tested for:
    1.  Removing lines containing only punctuation [ tests/test_base_recogn.py:54-65]().
    2.  Renumbering lines sequentially after filtering [ tests/test_base_recogn.py:66-77]().
    3.  Fixing overlapping timestamps by aligning the end of a segment with the start of the next [ tests/test_base_recogn.py:78-86]().
*   **Merge Pipeline**: Tests validate the multi-phase merging of short speech segments into neighbors to ensure subtitle readability [ tests/test_base_recogn.py:106-143]().

### BaseTrans (Translation)
`BaseTrans` manages text chunking and caching.
*   **Caching Strategy**: The `_get_key` method generates a 32-character MD5 hash based on the input text and target language code to facilitate translation caching [ tests/test_base_trans.py:39-66]().
*   **Chunking**: The class divides `SrtItem` lists into chunks based on the `trans_thread` count to manage parallel API requests [ tests/test_base_trans.py:69-78]().

### BaseTTS (Text-to-Speech)
`BaseTTS` focuses on normalizing audio parameters across different providers.
*   **Parameter Normalization**: The `_cleantts` logic ensures volume and rate strings (e.g., "+20%", "-10%") are correctly formatted for TTS engines [ tests/test_base_tts.py:5-48]().
*   **Speed Calculation**: `get_speed()` converts percentage strings into float multipliers (e.g., "+50%" becomes `1.5`) [ tests/test_base_tts.py:51-62]().

Sources: [ tests/test_base_recogn.py:1-143](), [ tests/test_base_trans.py:1-78](), [ tests/test_base_tts.py:1-113]()

## CLI and Configuration Validation

The infrastructure includes "dependency-light" tests that validate the CLI interface and global constants without loading the full PySide6 GUI.

### CLI Interface
The `cli.py` tests read the source file directly to verify the `TEXT_DB` structure and argument defaults.
*   **Task Choices**: Validates that `stt`, `tts`, `sts`, and `vtv` are the only allowed task types [ tests/test_cli.py:64-65]().
*   **Validation Logic**: Ensures required parameters (like `--name` and `--task`) and task-specific constraints (like `--voice_role` for TTS) are defined [ tests/test_cli.py:56-61](), [ tests/test_cli.py:89-91]().

### Global Constants
Constants in `videotrans.configure.contants` are verified for correctness:
*   **Language Lists**: Verifies CJK language codes and standard language lists for TTS previews [ tests/test_contants.py:5-20](), [ tests/test_contants.py:48-56]().
*   **Punctuation Flags**: Validates sentence terminators used for segmenting speech [ tests/test_contants.py:23-45]().
*   **Proxy Whitelist**: Ensures critical Chinese cloud API domains are included in the `no_proxy` list [ tests/test_contants.py:77-85]().

Sources: [ tests/test_cli.py:1-119](), [ tests/test_contants.py:1-118]()

## Hardware and Job Helpers

### CUDA Detection
The `test_cuda.py` suite utilizes `pytest.importorskip` for `torch` to allow tests to pass on systems without GPU drivers while still logging CUDA and cuDNN availability and versions [ tests/test_cuda.py:1-18]().

### Job Helper Functions
Helper functions in `videotrans.task.job.py` are tested for boundary conditions:
*   **Type Resolvers**: `get_recogn_type`, `get_tanslate_type`, and `get_tts_type` are tested with valid indices, `None` values, and out-of-range indices (which should return a dash `-`) [ tests/test_job_helpers.py:9-58]().

Sources: [ tests/test_cuda.py:1-18](), [ tests/test_job_helpers.py:1-58]()

## Data Flow: Test Mocking Strategy

The following diagram illustrates how the testing infrastructure isolates the "Core Logic" from heavy external dependencies.

**Test Isolation Architecture**
```mermaid
graph TD
    subgraph "Test Suite"
        A["pytest"]
        B["tests/test_base_*.py"]
        C["tests/test_cli.py"]
    end

    subgraph "Mocked/Isolated Space"
        D["PySide6 (GUI)"]
        E["Torch (GPU/Inference)"]
        F["OpenAI/Azure (API)"]
    end

    subgraph "Code Entity Space"
        G["BaseTrans._get_key()"]
        H["BaseRecogn._post_fix()"]
        I["cli.TEXT_DB"]
        J["SrtItem Dataclass"]
    end

    B -- "Direct Calls" --> G
    B -- "Direct Calls" --> H
    C -- "Source Parsing" --> I
    B -- "Instantiates" --> J

    %% Mocking relationship
    B -. "pytest.importorskip" .-> E
    B -. "Pure Logic Testing" .-> D
    B -. "Local String Processing" .-> F
```

Sources: [ tests/test_cuda.py:3](), [ tests/test_cli.py:8-9](), [ tests/test_mainwin_actions.py:3-5](), [ tests/test_base_trans.py:3-4]()

## Summary of Testing Utilities

| Utility/Helper | Test File | Purpose |
| :--- | :--- | :--- |
| `_make_srt` | `test_base_recogn.py` | Factory for creating `SrtItem` objects with calculated timestamps [ tests/test_base_recogn.py:6-13]() |
| `_make_srt_item` | `test_base_trans.py` | Minimal factory for translation-focused `SrtItem` objects [ tests/test_base_trans.py:7-12]() |
| `TestProxyValidation` | `test_mainwin_actions.py` | Validates regex patterns for HTTP/SOCKS proxy strings [ tests/test_mainwin_actions.py:10-33]() |
| `TestVoiceAutorate` | `test_mainwin_actions.py` | Validates boolean logic for UI visibility of speed controls [ tests/test_mainwin_actions.py:35-53]() |

Sources: [ tests/test_base_recogn.py:6-13](), [ tests/test_base_trans.py:7-12](), [ tests/test_mainwin_actions.py:10-53]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [videotrans/__init__.py](videotrans/__init__.py)
- [videotrans/configure/config.py](videotrans/configure/config.py)
- [videotrans/configure/contants.py](videotrans/configure/contants.py)
- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/recognition/_base.py](videotrans/recognition/_base.py)
- [videotrans/task/_rate.py](videotrans/task/_rate.py)
- [videotrans/task/taskcfg.py](videotrans/task/taskcfg.py)
- [videotrans/task/trans_create.py](videotrans/task/trans_create.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/translator/_base.py](videotrans/translator/_base.py)
- [videotrans/translator/_minimax.py](videotrans/translator/_minimax.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)
- [videotrans/tts/_base.py](videotrans/tts/_base.py)
- [videotrans/tts/_edgetts.py](videotrans/tts/_edgetts.py)
- [videotrans/ui/setini.py](videotrans/ui/setini.py)
- [videotrans/util/help_ffmpeg.py](videotrans/util/help_ffmpeg.py)
- [videotrans/util/tools.py](videotrans/util/tools.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the `pyvideotrans` project. It serves as a technical reference for onboarding engineers to understand the underlying implementation logic and data flow.

## 1. Core Architecture Concepts

### 1.1. Task Configuration (TaskCfg)
The `TaskCfg` family of dataclasses represents the immutable (or semi-immutable) state of a translation/dubbing job. It defines the parameters for recognition, translation, and synthesis.

*   **TaskCfgVTT**: The primary configuration for the "Video-to-Video" pipeline. It contains paths for temporary files, language codes, and flags for enabling specific stages like diarization or background music separation. Defined in [videotrans/task/taskcfg.py:26-30]().
*   **Implementation**: `TransCreate` (the main orchestration class) holds an instance of `TaskCfgVTT` as `self.cfg` [videotrans/task/trans_create.py:31-32]().

### 1.2. The 9-Stage Pipeline
The core processing flow in `TransCreate` is divided into nine sequential stages, managed via thread-safe queues.

| Stage | Queue Name | Code Entity | Description |
| :--- | :--- | :--- | :--- |
| **Prepare** | `prepare_queue` | `TransCreate.prepare()` | Splits A/V, extracts audio, detects hardware acceleration [videotrans/task/trans_create.py:168-180](). |
| **Recogn** | `regcon_queue` | `run_recogn()` | Performs Speech-to-Text (ASR) using providers like Faster-Whisper [videotrans/recognition/__init__.py:158-171](). |
| **Diariz** | `diariz_queue` | `TransCreate.diariz()` | Speaker diarization to distinguish different voices [videotrans/task/trans_create.py:79-81](). |
| **Trans** | `trans_queue` | `run_trans()` | Translates SRT items using LLM or traditional MT APIs [videotrans/translator/__init__.py:18-20](). |
| **Dubbing** | `dubb_queue` | `run_tts()` | Generates audio for translated text via TTS engines [videotrans/tts/__init__.py:19-20](). |
| **Align** | `align_queue` | `SpeedRate` | Synchronizes audio and video via time-stretching or frame-rate adjustment [videotrans/task/_rate.py:23-28](). |
| **Recogn2** | `regcon2_queue` | `should_recogn2` | Optional second-pass recognition for improved timing [videotrans/task/trans_create.py:149-150](). |
| **Assembling** | `assemb_queue` | `TransCreate.assembling()` | Final FFmpeg muxing of audio, video, and subtitles. |
| **TaskDone** | `taskdone_queue` | `TransCreate.task_done()` | Cleanup and notification. |

**Sources**: [videotrans/task/trans_create.py:31-150](), [videotrans/configure/config.py:179-187]()

---

## 2. Code Entity Space Mapping

The following diagram bridges natural language concepts to specific code entities (classes, functions, and variables) used in the repository.

### Diagram: System Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Configuration"]
        B["Translation Logic"]
        C["Audio Synthesis"]
        D["Video Processing"]
    end

    subgraph "Code Entity Space"
        A --> E["AppSettings (cfg.json)"]
        A --> F["AppParams (params.json)"]
        E --> G["videotrans/configure/config.py"]
        
        B --> H["BaseTrans Class"]
        H --> I["videotrans/translator/_base.py"]
        
        C --> J["BaseTTS Class"]
        J --> K["videotrans/tts/_base.py"]
        
        D --> L["runffmpeg() Utility"]
        L --> M["videotrans/util/help_ffmpeg.py"]
    end
```
**Sources**: [videotrans/configure/config.py:154-195](), [videotrans/translator/__init__.py:6-9](), [videotrans/tts/__init__.py:4-5]()

---

## 3. Domain Jargon & Abbreviations

### 3.1. ASR (Automated Speech Recognition)
The process of converting audio to text (STT).
*   **Faster-Whisper**: A high-performance implementation of OpenAI's Whisper model using CTranslate2. It is the default engine in `pyvideotrans` [videotrans/recognition/__init__.py:10-11]().
*   **VAD (Voice Activity Detection)**: Used to filter out silence or noise before recognition to improve accuracy and speed [videotrans/ui/setini.py:48-49]().

### 3.2. TTS (Text-to-Speech)
The process of synthesizing spoken audio from text.
*   **Edge-TTS**: A free service leveraging Microsoft Edge's online voices [videotrans/tts/__init__.py:8]().
*   **Voice Cloning**: Creating a digital replica of a specific voice using models like GPT-SoVITS or CosyVoice [videotrans/tts/__init__.py:52-65]().

### 3.3. Synchronization Terms
*   **PTS (Presentation Time Stamp)**: An FFmpeg concept used to adjust video speed. `pyvideotrans` uses `setpts` filters to slow down video to match longer dubbed audio [videotrans/task/_rate.py:7-16]().
*   **Rubberband**: A library used for high-quality audio time-stretching (speeding up/slowing down audio without changing pitch) [videotrans/task/_rate.py:80-86]().

---

## 4. Implementation Patterns

### 4.1. Provider Factory Pattern
The system uses a lazy-loading factory pattern to instantiate recognition, translation, and TTS providers. This minimizes memory usage by only importing required modules.

```mermaid
sequenceDiagram
    participant User as WinAction
    participant Factory as videotrans/__init__.py
    participant Module as videotrans/tts/_edgetts.py

    User->>Factory: get_class(channel_id, provider_type="tts")
    Factory->>Factory: Check _loaded_modules cache
    Factory->>Module: importlib.import_module()
    Module-->>Factory: Return Class Object
    Factory-->>User: Return Class
```
**Sources**: [videotrans/__init__.py:21-35](), [videotrans/tts/__init__.py:150-156]()

### 4.2. Global State Management (`AppCfg`)
The `AppCfg` dataclass serves as the central runtime state holder. It manages the lifecycle of worker threads and task-specific UUID tracking.

*   **stoped_uuid_set**: A set of task UUIDs that have been cancelled by the user. Workers check this set before starting each pipeline stage [videotrans/configure/config.py:162]().
*   **SignalHub**: A singleton for managing cross-thread communication using PySide6 signals [videotrans/configure/config.py:27]().

### 4.3. Language Code Mapping (`LANG_CODE`)
A complex dictionary mapping internal language identifiers (e.g., `zh-cn`) to the specific codes required by different APIs (Google, Baidu, DeepL, OpenAI, etc.) [videotrans/translator/__init__.py:158-171]().

| Internal Code | Google | Subtitle (ISO) | DeepL | AI (LLM) |
| :--- | :--- | :--- | :--- | :--- |
| `zh-cn` | `zh-cn` | `zho` | `ZH-HANS` | `Simplified Chinese` |

**Sources**: [videotrans/translator/__init__.py:158-185]()

---

## 5. Directory Structure & Key Files

| Path | Purpose |
| :--- | :--- |
| `videotrans/configure/` | Configuration logic (`config.py`), constants (`contants.py`), and signal management. |
| `videotrans/task/` | Core business logic for video processing (`trans_create.py`) and speed adjustment (`_rate.py`). |
| `videotrans/recognition/` | ASR provider implementations and orchestration. |
| `videotrans/translator/` | Translation provider implementations and orchestration. |
| `videotrans/tts/` | TTS provider implementations and voice role management. |
| `videotrans/util/` | Helper functions for FFmpeg (`help_ffmpeg.py`), SRT parsing (`help_srt.py`), and roles. |

**Sources**: [videotrans/util/tools.py:4-8](), [videotrans/task/trans_create.py:1-27](), [videotrans/configure/config.py:1-42]()
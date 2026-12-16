<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [buzz/__version__.py](buzz/__version__.py)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/cuda_setup.py](buzz/cuda_setup.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/transcriber/local_whisper_cpp_server_transcriber.py](buzz/transcriber/local_whisper_cpp_server_transcriber.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/installation.md](docs/docs/installation.md)
- [docs/docs/usage/5_transcription_viewer.md](docs/docs/usage/5_transcription_viewer.md)
- [pyproject.toml](pyproject.toml)
- [readme/README.zh_CN.md](readme/README.zh_CN.md)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Buzz application architecture, its core subsystems, and technology stack. It describes what Buzz is, its key capabilities, and how the major components fit together. For detailed information about specific subsystems, see the corresponding section pages: installation procedures ([Installation and Setup]()), architectural details ([Core Architecture]()), feature usage ([Features and Usage]()), build system ([Building and Packaging]()), and development setup ([Development Guide]()).

## What is Buzz

Buzz is an offline audio transcription and translation application built with Python and Qt6. It enables users to transcribe audio and video files, perform real-time microphone transcription, and translate content using OpenAI's Whisper models and compatible alternatives. The application runs entirely on the user's local machine, requiring no cloud services except when using the optional OpenAI Whisper API backend.

Current version: **1.4.5** [pyproject.toml:4](), [buzz/__version__.py:1]()

**Sources:** [README.md:1-103](), [buzz/__version__.py:1-2](), [pyproject.toml:1-15]()

## Key Capabilities

| Feature Category | Capabilities |
|-----------------|-------------|
| **File Processing** | Import audio/video files and YouTube URLs [README.md:19]()<br/>Export transcripts as TXT, SRT, VTT formats [README.md:28]()<br/>Speech separation before transcription [README.md:22]() |
| **Live Transcription** | Real-time microphone transcription [README.md:20]()<br/>System audio capture [README.md:20]()<br/>Presentation window for projector display [README.md:21]() |
| **Transcription Editing** | Search and playback controls [README.md:29]()<br/>Segment editing and merging [docs/docs/index.md:23]()<br/>Speaker identification (diarization) [README.md:23]() |
| **Backend Support** | Whisper (original OpenAI) [pyproject.toml:26]()<br/>Faster Whisper (GPU-optimized) [pyproject.toml:25]()<br/>Whisper.cpp (Vulkan/CPU) [README.md:27]()<br/>HuggingFace Transformers [pyproject.toml:27]()<br/>OpenAI Whisper API [pyproject.toml:17]() |
| **Hardware Acceleration** | CUDA support for Nvidia GPUs [README.md:25]()<br/>Apple Silicon support for Macs [README.md:26]()<br/>Vulkan acceleration support for Whisper.cpp [README.md:27]() |
| **Internationalization** | Multi-language UI support [buzz/widgets/application.py:83]()<br/>Watch folder for automatic transcription [README.md:31]() |

**Sources:** [README.md:18-32](), [docs/docs/index.md:15-33](), [pyproject.toml:11-88]()

## Application Architecture

Buzz follows a three-tier architecture with clear separation between UI, business logic, and data persistence layers. The application uses Qt6's signal-slot mechanism for asynchronous communication and maintains responsiveness through a multi-threaded worker model.

### System Components Map

```mermaid
graph TB
    subgraph "Application Entry Point"
        BuzzPy["buzz.py<br/>main()"]
        AppClass["Application<br/>(buzz/widgets/application.py)"]
    end
    
    subgraph "UI Layer - PyQt6"
        MainWindow["MainWindow<br/>(buzz/widgets/main_window.py)"]
        TaskTable["TranscriptionTasksTableWidget<br/>(buzz/widgets/transcription_tasks_table_widget.py)"]
        ViewerWidget["TranscriptionViewerWidget<br/>(buzz/widgets/transcription_viewer/transcription_viewer_widget.py)"]
        PrefsDialog["PreferencesDialog<br/>(buzz/widgets/preferences_dialog/)"]
    end
    
    subgraph "Business Logic"
        QueueWorker["FileTranscriberQueueWorker<br/>(buzz/file_transcriber_queue_worker.py)"]
        TranscriberClasses["FileTranscriber Implementations<br/>WhisperFileTranscriber<br/>OpenAIWhisperAPIFileTranscriber"]
        ModelLoader["ModelLoader<br/>(buzz/model_loader.py)"]
    end
    
    subgraph "Data Layer"
        TranscriptionService["TranscriptionService<br/>(buzz/db/service/transcription_service.py)"]
        DAOs["DAO Classes<br/>TranscriptionDAO<br/>TranscriptionSegmentDAO"]
        SQLiteDB[("SQLite Database<br/>buzz.db")]
    end
    
    subgraph "External Systems"
        HuggingFace["HuggingFace Hub<br/>Model Downloads"]
        OpenAIAPI["OpenAI API<br/>Cloud Transcription"]
        PostHogAnalytics["PostHog<br/>Anonymous Analytics"]
    end
    
    BuzzPy --> AppClass
    AppClass --> MainWindow
    AppClass --> TranscriptionService
    
    MainWindow --> TaskTable
    MainWindow --> ViewerWidget
    MainWindow --> PrefsDialog
    
    MainWindow --> QueueWorker
    QueueWorker --> TranscriberClasses
    TranscriberClasses --> ModelLoader
    
    ViewerWidget --> TranscriptionService
    MainWindow --> TranscriptionService
    
    TranscriptionService --> DAOs
    DAOs --> SQLiteDB
    
    ModelLoader --> HuggingFace
    TranscriberClasses --> OpenAIAPI
    AppClass --> PostHogAnalytics
```

**Sources:** [buzz/buzz.py:59-109](), [buzz/widgets/application.py:26-97](), [buzz/widgets/main_window.py:56-167](), [buzz/db/service/transcription_service.py:1-20]()

### Core Components

#### Application Bootstrap
The application entry point is `buzz.py` [buzz/buzz.py:59]() which instantiates the `Application` class. The `Application` class (defined in `buzz/widgets/application.py`) handles:
- Settings initialization and persistence via `Settings` [buzz/widgets/application.py:43]()
- Database setup via `setup_app_db()` [buzz/widgets/application.py:69]()
- Environment variable configuration for hardware (e.g., `BUZZ_FORCE_CPU`) [buzz/widgets/application.py:46-51]()
- Telemetry via `Posthog` [buzz/widgets/application.py:76-89]()

#### Main Window
`MainWindow` [buzz/widgets/main_window.py:56]() serves as the primary coordinator, managing:
- File and URL import dialogs [buzz/widgets/main_window.py:104-109]()
- Task queue management via `FileTranscriberQueueWorker` [buzz/widgets/main_window.py:137-152]()
- Folder watching for automated tasks [buzz/widgets/main_window.py:156-161]()
- User preferences loading and saving [buzz/widgets/main_window.py:174-183]()

#### Queue Worker
`FileTranscriberQueueWorker` implements an asynchronous task queue system:
- Runs in a dedicated `QThread` to prevent UI blocking [buzz/widgets/main_window.py:135-152]()
- Emits signals for task progress, errors, and completion [buzz/widgets/main_window.py:140-146]()
- Processes tasks sequentially from the queue.

#### Transcription Service
`TranscriptionService` [buzz/db/service/transcription_service.py:19]() provides the business logic layer, orchestrating `TranscriptionDAO` and `TranscriptionSegmentDAO` to persist task data to the SQLite database [buzz/widgets/application.py:70-72]().

**Sources:** [buzz/buzz.py:59-109](), [buzz/widgets/application.py:26-109](), [buzz/widgets/main_window.py:56-183]()

## Technology Stack

The following diagram maps the major technologies to their roles in the system:

```mermaid
graph LR
    subgraph "UI Framework"
        PyQt6["PyQt6 6.9.1<br/>Qt Widgets + Signals/Slots"]
    end
    
    subgraph "Deep Learning"
        PyTorch["PyTorch 2.2.2-2.8.0<br/>Tensor Operations"]
        TorchAudio["TorchAudio 2.2.2-2.8.0<br/>Audio Processing"]
        Transformers["Transformers >=4.53<br/>Model Loading"]
    end
    
    subgraph "Transcription Backends"
        OpenAIWhisper["openai-whisper 20250625<br/>Original Implementation"]
        FasterWhisper["faster-whisper >=1.2.1<br/>CTranslate2 Backend"]
        WhisperCpp["Whisper.cpp<br/>Vulkan/CPU Backend"]
    end
    
    subgraph "Audio & Video"
        SoundDevice["sounddevice >=0.5.3<br/>Microphone Input"]
        YTDLP["yt-dlp<br/>URL/YouTube Support"]
        FFmpeg["FFmpeg<br/>Media Processing"]
    end
    
    subgraph "Data Persistence"
        SQLite["SQLite<br/>Local Database"]
        Settings["QSettings<br/>App Configuration"]
    end
    
    subgraph "Hardware Acceleration"
        CUDA["CUDA 12.9<br/>Nvidia GPU Support"]
        Vulkan["vulkan >=1.3.275.1<br/>Cross-Platform GPU"]
        CoreML["CoreML<br/>Apple Silicon"]
    end
    
    PyQt6 --> SQLite
    OpenAIWhisper --> PyTorch
    FasterWhisper --> PyTorch
    PyTorch --> CUDA
    PyTorch --> CoreML
    WhisperCpp --> Vulkan
    YTDLP --> FFmpeg
```

**Platform-Specific Dependencies:**

| Platform | Torch Version | GPU Framework |
|----------|---------------|---------------|
| **Windows/Linux** | `2.8.0` [pyproject.toml:44]() | CUDA 12.9 (`pytorch-cu129`) [pyproject.toml:148]() |
| **macOS (Intel)** | `2.2.2` [pyproject.toml:36]() | CPU Only |
| **macOS (ARM)** | `2.8.0` [pyproject.toml:40]() | CoreML (via PyPI native) |

**Sources:** [pyproject.toml:11-88](), [pyproject.toml:132-154](), [README.md:78-85]()

## Backend Architecture

Buzz supports multiple transcription backends, managed through the `ModelType` abstraction:

```mermaid
graph TB
    subgraph "Backend Selection"
        ModelType["ModelType Enum<br/>(buzz/model_loader.py)"]
        ModelType --> WHISPER["WHISPER"]
        ModelType --> FASTER_WHISPER["FASTER_WHISPER"]
        ModelType --> WHISPER_CPP["WHISPER_CPP"]
        ModelType --> HUGGING_FACE["HUGGING_FACE"]
        ModelType --> OPEN_AI_API["OPEN_AI_WHISPER_API"]
    end
    
    subgraph "Implementation Classes"
        WFT["WhisperFileTranscriber"]
        OWFT["OpenAIWhisperAPIFileTranscriber<br/>(buzz/transcriber/openai_whisper_api_file_transcriber.py)"]
        LWCS["LocalWhisperCppServerTranscriber<br/>(buzz/transcriber/local_whisper_cpp_server_transcriber.py)"]
    end
    
    WHISPER --> WFT
    FASTER_WHISPER --> WFT
    WHISPER_CPP --> LWCS
    HUGGING_FACE --> WFT
    OPEN_AI_API --> OWFT
```

### Backend Characteristics

| Backend | Implementation | Key Library | Use Case |
|---------|---------------|-------------|----------|
| **WHISPER** | Original OpenAI | `openai-whisper` [pyproject.toml:26]() | Reference accuracy |
| **FASTER_WHISPER** | CTranslate2 | `faster-whisper` [pyproject.toml:25]() | High performance GPU inference |
| **WHISPER_CPP** | C++ port | `whisper-server.exe` [buzz/transcriber/local_whisper_cpp_server_transcriber.py:25]() | Low memory / Vulkan acceleration |
| **HUGGING_FACE** | Transformers | `transformers` [pyproject.toml:27]() | Custom models and MMS |
| **OPEN_AI_API** | Cloud API | `openai` [pyproject.toml:17]() | Remote processing |

**Sources:** [buzz/transcriber/local_whisper_cpp_server_transcriber.py:17-44](), [pyproject.toml:11-88]()

## Data Flow

The typical file transcription workflow follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant QueueWorker as FileTranscriberQueueWorker
    participant Transcriber as WhisperFileTranscriber
    participant TranscriptionService
    participant SQLite
    
    User->>MainWindow: Import file/URL
    MainWindow->>TranscriptionService: Create Transcription entry
    MainWindow->>QueueWorker: add_task(FileTranscriptionTask)
    QueueWorker->>QueueWorker: task_started signal
    QueueWorker->>Transcriber: Initialize backend
    Transcriber->>Transcriber: Process audio
    loop Progress
        Transcriber-->>QueueWorker: Progress updates
        QueueWorker-->>MainWindow: task_progress signal
    end
    Transcriber-->>QueueWorker: completed(segments)
    QueueWorker->>TranscriptionService: Save segments to DB
    QueueWorker-->>MainWindow: task_completed signal
    MainWindow->>SQLite: Update status to 'completed'
```

**Sources:** [buzz/widgets/main_window.py:137-152](), [buzz/widgets/application.py:102-104](), [buzz/transcriber/local_whisper_cpp_server_transcriber.py:71-75]()

## System Requirements

### Hardware
- **CPU:** x86_64 or ARM64 (Python 3.12 required) [pyproject.toml:7]()
- **GPU (Optional):** Nvidia GPU with CUDA 12.9 support [pyproject.toml:148]() or Vulkan-compatible GPU for Whisper.cpp [README.md:27]().
- **RAM:** Varies by model size (e.g., Tiny to Large). Use `REDUCE_GPU_MEMORY` setting for lower VRAM [buzz/widgets/application.py:54-58]().

### Software
- **FFmpeg:** Required for media decoding [README.md:67]().
- **OS:** Windows, macOS, or Linux (Snap/Flatpak supported) [README.md:48-63]().

**Sources:** [pyproject.toml:7-88](), [README.md:34-85](), [buzz/widgets/application.py:40-67]()

---


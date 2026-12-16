# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [Buzz.desktop](Buzz.desktop)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [appimage/build-appimage.sh](appimage/build-appimage.sh)
- [buzz/cuda_setup.py](buzz/cuda_setup.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/installation.md](docs/docs/installation.md)
- [docs/i18n/zh/docusaurus-plugin-content-docs/current/index.md](docs/i18n/zh/docusaurus-plugin-content-docs/current/index.md)
- [docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md](docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md)
- [readme/README.zh_CN.md](readme/README.zh_CN.md)
- [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml](share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This page provides comprehensive installation instructions for setting up Buzz on different platforms (Windows, macOS, and Linux) and through various package managers. It covers system requirements, platform-specific installation methods, initial configuration, and troubleshooting common setup issues.

## System Requirements

Before installing Buzz, ensure your system meets these requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Windows 10+, macOS 11.7+, Linux (Ubuntu 20.04+ recommended) |
| Python Version | Python 3.12 (required for PyPI/Source installation) |
| Dependencies | `ffmpeg` (required for audio processing and video support) |
| Hardware Support | AVX2 support in CPU (required for modern Whisper implementations) |
| GPU (optional) | NVIDIA GPU (CUDA 12+) for Faster Whisper; Vulkan-compatible GPU for Whisper.cpp |

Sources: [README.md:67-69](), [docs/docs/faq.md:74-74](), [docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md:8-8](), [CONTRIBUTING.md:62-62]()

## Installation by Platform

### macOS
Buzz supports both Intel and Apple Silicon Macs.

1. **Direct Download**: Download the `.dmg` from [SourceForge](https://sourceforge.net/projects/buzz-captions/files/) or the latest [GitHub Release](https://github.com/chidiwilliams/buzz/releases/latest).
2. **Homebrew**: Install via Cask:
   ```shell
   brew install --cask buzz
   ```

Sources: [README.md:38-38](), [docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md:13-13](), [readme/README.zh_CN.md:33-33]()

### Windows
1. **Direct Download**: Get the `.exe` installer from [SourceForge](https://sourceforge.net/projects/buzz-captions/files/).
2. **Security Note**: The application is currently not signed. During installation, Windows SmartScreen may show a warning. Select **"More info"** and then **"Run anyway"**.

Sources: [README.md:42-44](), [docs/docs/installation.md:15-17]()

### Linux
Buzz is distributed via multiple package formats on Linux to ensure compatibility across distributions.

#### Snap (Recommended for Ubuntu)
The Snap package provides a confined environment with bundled dependencies.
```shell
sudo apt-get install libportaudio2 libcanberra-gtk-module libcanberra-gtk3-module
sudo snap install buzz
sudo snap connect buzz:password-manager-service
```
The `password-manager-service` connection is required for Buzz to store API keys (like OpenAI) in the system keyring [snap/snapcraft.yaml:195-195]().

#### Flatpak
Available on Flathub for distributions supporting Flatpak:
```shell
flatpak install flathub io.github.chidiwilliams.Buzz
```

#### AppImage
Recent versions include AppImage support for portability across Linux distributions [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml:73-73](). A build script is provided at [appimage/build-appimage.sh:1-137]().

Sources: [README.md:48-61](), [docs/docs/installation.md:31-35](), [snap/snapcraft.yaml:166-196]()

### PyPI (Python Package Index)
For users who prefer managing Buzz within a Python environment:
1. Install `ffmpeg` on your system.
2. Install the package:
   ```shell
   pip install buzz-captions
   python -m buzz
   ```

Sources: [README.md:65-76](), [docs/docs/installation.md:41-43]()

## Initial Configuration

### Model Storage and Management
Buzz downloads Whisper models on demand. These are stored in platform-specific cache directories.

| Platform | Model Cache Path |
|----------|------------------|
| **Linux** | `~/.cache/Buzz` |
| **macOS** | `~/Library/Caches/Buzz` |
| **Windows** | `%USERPROFILE%\AppData\Local\Buzz\Buzz\Cache` |

Users can view and manage these models via **Help -> Preferences -> Models**.

Sources: [docs/docs/faq.md:6-14]()

### GPU Acceleration Setup
To achieve faster transcription, Buzz can leverage GPU hardware.

*   **NVIDIA GPUs (Windows/Linux)**: Use the **Faster Whisper** backend. The Windows `.exe` installer includes CUDA 12 support. For PyPI installations, you must manually install the CUDA-enabled torch wheels:
    ```shell
    pip3 install -U torch torchaudio --index-url https://download.pytorch.org/whl/cu129
    ```
*   **Universal GPU (Vulkan)**: Use the **Whisper.cpp** backend. This supports most modern GPUs (including integrated ones) via the Vulkan SDK.
*   **Apple Silicon**: macOS users get native acceleration for Whisper models.

Sources: [README.md:25-27](), [README.md:80-85](), [docs/docs/faq.md:40-42](), [CONTRIBUTING.md:111-123]()

## Installation Architecture

The following diagram maps the installation and runtime environment setup to the codebase entities.

```mermaid
graph TD
    subgraph "Installation Artifacts"
        EXE["Buzz.exe / .dmg"]
        Snap["Snap / Flatpak"]
        PyPI["buzz-captions (pip)"]
    end

    subgraph "System Dependencies"
        FFMPEG["FFmpeg (Audio/Video)"]
        PortAudio["libportaudio2 (Mic)"]
        Vulkan["Vulkan SDK (Whisper.cpp)"]
    end

    subgraph "Code Entry Points"
        Main["buzz/__main__.py"]
        CudaSetup["buzz/cuda_setup.py"]
        Snapcraft["snap/snapcraft.yaml"]
    end

    EXE --> Main
    Snap --> Snapcraft
    Snapcraft --> PortAudio
    PyPI --> Main
    Main --> CudaSetup
    CudaSetup -->|"Detects"| CUDA["NVIDIA CUDA Libraries"]
    Main --> FFMPEG
```

Sources: [buzz/__main__.py:1-5](), [snap/snapcraft.yaml:76-116](), [buzz/cuda_setup.py:1-20](), [README.md:67-85]()

## Troubleshooting and Environment

### Common Setup Issues

| Issue | Cause | Resolution |
|-------|-------|------------|
| `PaErrorCode-9999` | Microphone Permissions | Verify Buzz has mic access in System Privacy settings [docs/docs/faq.md:52-61](). |
| Missing `libcudnn_ops_infer.so.8` | CUDA Path | Export `LD_LIBRARY_PATH` to include the `nvidia/cudnn/lib` directory in your venv [CONTRIBUTING.md:64-72](). |
| Slow Transcription | CPU Bottleneck | Switch to **Whisper.cpp** (Vulkan) or a smaller model size (e.g., `tiny` or `base`) [docs/docs/faq.md:16-21](). |
| Theme not applying (Linux) | Flatpak/Snap isolation | Ensure theme is in `~/.themes` and grant filesystem access [docs/docs/faq.md:89-99](). |

### Log Access
Logs are critical for debugging installation or runtime crashes.
*   **Windows**: `%USERPROFILE%\AppData\Local\Buzz\Buzz\Logs`
*   **macOS**: `~/Library/Logs/Buzz`
*   **Linux**: Run from terminal to see standard output.
*   **In-App**: Navigate to **Help -> About Buzz** and click **Show logs**.

Sources: [CONTRIBUTING.md:28-34](), [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml:113-113]()

### Development/Edge Versions
To test the latest features (e.g., from the `main` branch):
*   **Linux (Snap)**: `sudo snap install buzz --channel latest/edge`
*   **Other Platforms**: Download artifacts from the latest successful [GitHub Actions CI run](https://github.com/chidiwilliams/buzz/actions/workflows/ci.yml).

Sources: [CONTRIBUTING.md:35-40](), [docs/docs/faq.md:76-87]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [README.md](README.md)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/cuda_setup.py](buzz/cuda_setup.py)
- [buzz/model_loader.py](buzz/model_loader.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/transcriber/recording_transcriber.py](buzz/transcriber/recording_transcriber.py)
- [buzz/transcriber/whisper_file_transcriber.py](buzz/transcriber/whisper_file_transcriber.py)
- [buzz/transformers_whisper.py](buzz/transformers_whisper.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [docs/docs/installation.md](docs/docs/installation.md)
- [readme/README.zh_CN.md](readme/README.zh_CN.md)
- [tests/gui_test.py](tests/gui_test.py)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



This document explains the overall system architecture of Buzz, including the threading model, process structure, and how major components interact. Buzz follows a three-tier architecture with clear separation between the UI layer, business logic, and data persistence. For detailed information about specific subsystems, see: [Application Bootstrap and Initialization](#3.1), [Transcription System](#3.2), [Model Management System](#3.3), [Database and Persistence Layer](#3.4), [User Interface Components](#3.5), and [Internationalization System](#3.6).

## Three-Tier Architecture

Buzz is organized into three distinct layers:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Presentation** | `MainWindow`, `TranscriptionTasksTableWidget`, `TranscriptionViewerWidget`, `RecordingTranscriberWidget` | User interface, event handling, display updates |
| **Business Logic** | `FileTranscriberQueueWorker`, `TranscriptionService`, Model loaders, Transcription backends | Transcription processing, task management, model operations |
| **Data** | `TranscriptionDAO`, `TranscriptionSegmentDAO`, SQLite database | Data persistence, CRUD operations |

```mermaid
graph TB
    subgraph "Presentation Layer"
        MainWindow["MainWindow<br/>(buzz/widgets/main_window.py)"]
        TasksTable["TranscriptionTasksTableWidget<br/>(buzz/widgets/transcription_tasks_table_widget.py)"]
        Viewer["TranscriptionViewerWidget<br/>(buzz/widgets/transcription_viewer/transcription_viewer_widget.py)"]
    end
    
    subgraph "Business Logic Layer"
        Worker["FileTranscriberQueueWorker<br/>(buzz/file_transcriber_queue_worker.py)"]
        Service["TranscriptionService<br/>(buzz/db/service/transcription_service.py)"]
        ModelLoader["ModelLoader<br/>(buzz/model_loader.py)"]
        Backends["Transcription Backends<br/>(buzz/transcriber/)"]
    end
    
    subgraph "Data Layer"
        TransDAO["TranscriptionDAO<br/>(buzz/db/dao/transcription_dao.py)"]
        SegmentDAO["TranscriptionSegmentDAO<br/>(buzz/db/dao/transcription_segment_dao.py)"]
        DB[("SQLite Database<br/>setup_app_db()")]
    end
    
    MainWindow --> Service
    MainWindow --> Worker
    Worker --> ModelLoader
    Worker --> Backends
    Service --> TransDAO
    Service --> SegmentDAO
    TransDAO --> DB
    SegmentDAO --> DB
```

Sources: [buzz/widgets/application.py:69-74](), [buzz/widgets/main_window.py:56-74](), [buzz/db/service/transcription_service.py:19-19](), [buzz/db/dao/transcription_dao.py:16-16]()

## Application Entry Point and Initialization

The application bootstraps through a multi-stage initialization process starting from `buzz/buzz.py`:

```mermaid
sequenceDiagram
    participant main as buzz/buzz.py
    participant App as buzz/widgets/application.py
    participant DB as buzz/db/db.py
    participant MW as buzz/widgets/main_window.py
    participant QThread as PyQt6.QtCore.QThread
    
    main->>main: Configure logging (logs.txt)
    main->>main: Set HF_HOME & PATH
    main->>App: Application(sys.argv)
    App->>App: Load Settings
    App->>App: Set GPU/CPU Env Vars
    App->>DB: setup_app_db()
    DB-->>App: QSqlDatabase
    App->>MW: MainWindow(transcription_service)
    MW->>QThread: Create transcriber_thread
    MW->>MW: Create FileTranscriberQueueWorker
    App->>MW: show()
    App->>App: exec()
```

Sources: [buzz/buzz.py:59-108](), [buzz/widgets/application.py:29-97](), [buzz/widgets/main_window.py:60-166]()

## Threading Model

Buzz employs a multi-threaded architecture to maintain UI responsiveness while performing computationally expensive transcription tasks.

| Thread Type | Implementation | Purpose |
|-------------|---------------|---------|
| **UI Thread** | `Application` (Qt Event Loop) | Handles all UI interactions, widget updates, signal/slot execution |
| **Worker Thread** | `QThread` with `FileTranscriberQueueWorker` | Processes transcription tasks from queue without blocking UI |
| **Transcription Process** | `multiprocessing.Process` | Isolate Whisper/Torch execution (specifically for `WhisperFileTranscriber`) |

**Thread Creation and Lifecycle:**
The worker thread is created in `MainWindow.__init__` and persists for the application lifetime.

```python
# buzz/widgets/main_window.py:135-152
self.transcriber_thread = QThread()
self.transcriber_worker = FileTranscriberQueueWorker()
self.transcriber_worker.moveToThread(self.transcriber_thread)

# Connect signals for communication
self.transcriber_worker.task_started.connect(self.on_task_started)
self.transcriber_worker.task_progress.connect(self.on_task_progress)
self.transcriber_worker.task_completed.connect(self.on_task_completed)

self.transcriber_thread.started.connect(self.transcriber_worker.run)
self.transcriber_thread.start()
```

Sources: [buzz/widgets/main_window.py:135-152](), [buzz/transcriber/whisper_file_transcriber.py:87-91]()

## Signal-Slot Communication

Qt's signal-slot mechanism enables thread-safe communication between the UI thread and the transcription backends.

```mermaid
sequenceDiagram
    participant UI as buzz/widgets/main_window.py
    participant Worker as buzz/file_transcriber_queue_worker.py
    participant Trans as buzz/transcriber/whisper_file_transcriber.py
    
    UI->>Worker: add_task(FileTranscriptionTask)
    Worker->>Trans: transcribe()
    Note over Trans: Runs in separate process
    Trans-->>Worker: send progress via Pipe
    Worker->>UI: emit task_progress(progress)
    Trans-->>Worker: return List[Segment]
    Worker->>UI: emit task_completed(segments)
    UI->>UI: update database via TranscriptionService
```

Sources: [buzz/widgets/main_window.py:140-146](), [buzz/transcriber/whisper_file_transcriber.py:85-95]()

## Core Components

### Application Class
The `Application` class (`buzz/widgets/application.py`) extends `QApplication` and serves as the application singleton. It manages the global `Settings`, initializes the database connection via `setup_app_db()`, and configures telemetry via PostHog.

Sources: [buzz/widgets/application.py:26-97]()

### MainWindow Class
The `MainWindow` class (`buzz/widgets/main_window.py`) is the primary UI coordinator. It hosts the `TranscriptionTasksTableWidget`, manages the `FileTranscriberQueueWorker`, and handles high-level actions like importing files or opening the transcript viewer.

Sources: [buzz/widgets/main_window.py:56-166]()

### FileTranscriberQueueWorker
The `FileTranscriberQueueWorker` (`buzz/file_transcriber_queue_worker.py`) maintains a queue of `FileTranscriptionTask` objects. It processes tasks sequentially, using `ModelLoader` to prepare the necessary Whisper models and invoking the appropriate transcriber backend.

Sources: [buzz/file_transcriber_queue_worker.py:1-24]()

### Persistence Layer
Buzz uses a SQLite database to persist transcription metadata and segments.
- `TranscriptionDAO`: Manages the `transcription` table.
- `TranscriptionSegmentDAO`: Manages the `transcription_segment` table.
- `TranscriptionService`: Orchestrates DAOs to provide a unified API for the UI.

Sources: [buzz/db/service/transcription_service.py:19-22](), [buzz/widgets/application.py:69-72]()

## Detailed Subsystems

For in-depth technical details on specific components, refer to the child pages:

- **[Application Bootstrap and Initialization](#3.1)**: Startup sequence, logging, and environment setup.
- **[Transcription System](#3.2)**: Task queue, worker threads, and Whisper backends.
- **[Model Management System](#3.3)**: Downloading and caching models from HuggingFace.
- **[Database and Persistence Layer](#3.4)**: SQLite schema and DAO implementation.
- **[User Interface Components](#3.5)**: Qt widget hierarchy and signal coordination.
- **[Internationalization System](#3.6)**: Multi-language support and translation workflow.

---

# Page: Application Bootstrap and Initialization

# Application Bootstrap and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [buzz/action.py](buzz/action.py)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/cache.py](buzz/cache.py)
- [buzz/cuda_setup.py](buzz/cuda_setup.py)
- [buzz/paths.py](buzz/paths.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [buzz/widgets/toolbar.py](buzz/widgets/toolbar.py)
- [docs/docs/installation.md](docs/docs/installation.md)
- [readme/README.zh_CN.md](readme/README.zh_CN.md)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



## Purpose and Scope

This page documents the application startup process, from the initial entry point through environment configuration, logging setup, Settings initialization, and database creation. It covers everything that happens before the main window is shown to the user.

For information about the main window UI and user interactions after startup, see [User Interface Components](#3.5). For details about the database schema and persistence layer, see [Database and Persistence Layer](#3.4).

---

## Bootstrap Sequence Overview

The Buzz application follows a multi-stage initialization process that carefully orders dependencies to avoid import-time failures. The bootstrap process can be divided into five key phases:

1. **Entry Point Invocation** - Python interpreter calls `main.py`
2. **Environment Pre-configuration** - CUDA paths, logging, multiprocessing setup
3. **Application Instance Creation** - `Application` initialization and `Settings` loading
4. **Service Layer Initialization** - Database and business logic setup
5. **UI Presentation** - `MainWindow` creation and display

### Bootstrap Sequence Diagram

```mermaid
sequenceDiagram
    participant Python as "Python Interpreter"
    participant MainPy as "main.py"
    participant BuzzPy as "buzz.buzz.main()"
    participant CudaSetup as "buzz.cuda_setup"
    participant Logging as "logging module"
    participant App as "buzz.widgets.application.Application"
    participant Settings as "buzz.settings.settings.Settings"
    participant DB as "buzz.db.db.setup_app_db()"
    participant Service as "buzz.db.service.transcription_service.TranscriptionService"
    participant MainWin as "buzz.widgets.main_window.MainWindow"
    participant EventLoop as "QApplication.exec()"

    Python->>MainPy: Execute script
    MainPy->>BuzzPy: Call main()
    
    Note over BuzzPy,CudaSetup: Pre-import Environment Setup
    BuzzPy->>CudaSetup: Import (sets CUDA paths)
    BuzzPy->>BuzzPy: Set HF_HOME env var
    BuzzPy->>BuzzPy: Enable faulthandler
    BuzzPy->>BuzzPy: Configure PATH, DLL dirs
    BuzzPy->>BuzzPy: Set multiprocessing method
    
    Note over BuzzPy,Logging: Logging Configuration
    BuzzPy->>Logging: Create log directory
    BuzzPy->>Logging: Configure file handler
    BuzzPy->>Logging: Silence noisy loggers
    
    Note over BuzzPy,App: Application Initialization
    BuzzPy->>App: Application(sys.argv)
    App->>App: Set app name/version
    App->>App: Detect dark mode
    App->>App: Set platform style
    
    App->>Settings: Settings()
    Settings->>Settings: Load QSettings
    Settings-->>App: Return settings
    
    App->>App: Apply FORCE_CPU env var
    App->>App: Apply REDUCE_GPU_MEMORY env var
    App->>App: Configure font
    
    Note over App,Service: Data Layer Setup
    App->>DB: setup_app_db()
    DB-->>App: QSqlDatabase connection
    
    App->>Service: Create TranscriptionService
    Service->>Service: Create TranscriptionDAO
    Service->>Service: Create TranscriptionSegmentDAO
    Service-->>App: Return service
    
    App->>MainWin: MainWindow(service)
    MainWin-->>App: Return window
    
    App->>App: Send PostHog telemetry
    
    Note over BuzzPy,EventLoop: UI Launch
    BuzzPy->>App: parse_command_line()
    BuzzPy->>App: show_main_window()
    BuzzPy->>EventLoop: app.exec()
    EventLoop->>EventLoop: Qt event loop runs
```

**Sources:** [buzz/buzz.py:59-108](), [buzz/widgets/application.py:29-96]()

---

## Entry Point

The application entry point is minimal, delegating immediately to the main bootstrap function.

### main.py

The script entry point imports and calls the `main()` function from `buzz.buzz`. This indirection allows the same entry point to work for both running from source (`python -m buzz`) and PyInstaller frozen executables.

**Sources:** [buzz/buzz.py:59-108]()

---

## Environment Pre-configuration

Before any heavy imports or Qt initialization, `buzz.buzz.main()` performs critical environment setup to ensure proper library loading and multiprocessing behavior.

### CUDA Library Path Setup

The first import in `buzz.buzz` is `buzz.cuda_setup`, which must execute before PyTorch or any CUDA-dependent libraries load [buzz/buzz.py:12](). This module handles:
- **Windows**: Adding NVIDIA library directories to the DLL search path via `os.add_dll_directory()` [buzz/cuda_setup.py:67-75]().
- **Linux**: Preloading CUDA libraries (cuBLAS, cuDNN, etc.) using `ctypes.CDLL` with `RTLD_GLOBAL` mode [buzz/cuda_setup.py:77-112]().

### HuggingFace Cache Directory

All HuggingFace model downloads and cache files are directed to the application's cache directory. If `BUZZ_MODEL_ROOT` is set, `HF_HOME` is derived from it; otherwise, it defaults to the platform-specific cache directory [buzz/buzz.py:19-23]().

### Faulthandler and I/O Fixes

- **Faulthandler**: Enabled for non-frozen builds on non-Windows platforms to aid debugging of segmentation faults [buzz/buzz.py:31-32]().
- **Standard I/O**: `sys.stdout` and `sys.stderr` are redirected to no-op `TextIO` objects if they are `None` (common in Windows GUI mode) to prevent crashes in libraries like `torch.hub` [buzz/buzz.py:37-40]().

### PATH and DLL Configuration

The application ensures `ffmpeg` binaries and other dependencies are findable by adding the application base directory to `os.environ["PATH"]` [buzz/buzz.py:44](). On Windows, additional DLL directories are registered, including `onnxruntime/capi` for ONNX runtime dependencies [buzz/buzz.py:47-56]().

### Multiprocessing Configuration

Linux requires the `spawn` start method to avoid Qt threading issues [buzz/buzz.py:60-61](). The `freeze_support()` call is included to enable Windows frozen executable support [buzz/buzz.py:65]().

**Sources:** [buzz/buzz.py:12-65](), [buzz/cuda_setup.py:1-130]()

---

## Logging Configuration

Logging is configured early in `main()` to capture messages from all subsequent initialization stages.

### Log File Location

Logs are written to `logs.txt` within a platform-specific directory provided by `platformdirs.user_log_dir(appname="Buzz")` [buzz/buzz.py:67-74]().

### Log Format and Handlers

The log format includes timestamp, module, function, line number, level, and message [buzz/buzz.py:70-72](). Two handlers are typically active:
1. **File Handler**: Writes DEBUG level logs to the log file [buzz/buzz.py:73-77]().
2. **Stream Handler**: For non-frozen builds, logs are also piped to `sys.stdout` [buzz/buzz.py:91-95]().

### Third-Party Logger Silencing

Many libraries have noisy logging at default levels. These are explicitly silenced to `WARNING` or `ERROR` levels (e.g., `matplotlib`, `numba`, `nemo_logger`) [buzz/buzz.py:79-89]().

**Sources:** [buzz/buzz.py:67-95]()

---

## Application Class Initialization

The `Application` class extends `PyQt6.QtWidgets.QApplication` and coordinates the high-level initialization.

### Application Class Structure

```mermaid
graph TB
    subgraph "buzz.widgets.application.Application"
        AppInit["Application.__init__(argv)"]
        SetMeta["setApplicationName()<br/>setApplicationVersion()"]
        DarkMode["darkdetect.isDark()"]
        SettingsInit["buzz.settings.settings.Settings()"]
        EnvVars["Apply env vars<br/>BUZZ_FORCE_CPU<br/>BUZZ_REDUCE_GPU_MEMORY"]
        Font["Configure font"]
        DBSetup["buzz.db.db.setup_app_db()"]
        ServiceCreate["buzz.db.service.transcription_service.TranscriptionService"]
        WinCreate["buzz.widgets.main_window.MainWindow"]
    end
    
    subgraph "Data & Persistence"
        QSettings["PyQt6.QtCore.QSettings"]
        SQLite["SQLite DB File"]
        DAOs["TranscriptionDAO<br/>TranscriptionSegmentDAO"]
    end
    
    AppInit-->SetMeta
    SetMeta-->DarkMode
    DarkMode-->SettingsInit
    SettingsInit-->QSettings
    SettingsInit-->EnvVars
    EnvVars-->Font
    Font-->DBSetup
    DBSetup-->SQLite
    DBSetup-->DAOs
    DAOs-->ServiceCreate
    ServiceCreate-->WinCreate
```

**Sources:** [buzz/widgets/application.py:26-97]()

### Theme and Style Configuration

- **Dark Mode**: Uses `darkdetect.isDark()` to set the `Qt.ColorScheme.Dark` and applies a custom stylesheet for checkboxes [buzz/widgets/application.py:36-38]().
- **Windows Styling**: On Windows, the application style is forced to `Fusion` for consistency [buzz/widgets/application.py:40-41]().

### Settings and Environment Propagation

User preferences stored in `Settings` are used to configure the runtime environment:
- **Force CPU**: If enabled, sets `os.environ["BUZZ_FORCE_CPU"] = "true"` [buzz/widgets/application.py:47-51]().
- **Reduce GPU Memory**: If enabled, sets `os.environ["BUZZ_REDUCE_GPU_MEMORY"] = "true"` [buzz/widgets/application.py:53-58]().
- **Font Size**: Loads the user-configured font size and applies it globally [buzz/widgets/application.py:60-67]().

### Data Layer Setup

The application initializes the SQLite database via `setup_app_db()` [buzz/widgets/application.py:69](). It then instantiates the `TranscriptionService`, injecting `TranscriptionDAO` and `TranscriptionSegmentDAO` initialized with the database connection [buzz/widgets/application.py:70-72]().

### Telemetry

Unless `BUZZ_DISABLE_TELEMETRY` is set, the application uses `Posthog` to capture an `app_launched` event containing version, locale, and system metadata [buzz/widgets/application.py:76-89]().

**Sources:** [buzz/widgets/application.py:30-96]()

---

## Settings System

The `Settings` class provides a wrapper around `PyQt6.QtCore.QSettings` for persistent configuration.

### Settings Implementation

The class manages application-wide preferences using a `Key` enum for type-safe access [buzz/settings/settings.py:16-87]().

- **Initialization**: `QSettings(APP_NAME, application)` initializes the underlying storage [buzz/settings/settings.py:12-14]().
- **Value Retrieval**: The `value()` method handles type conversion, specifically ensuring boolean strings like "true" are correctly interpreted as `bool` [buzz/settings/settings.py:128-147]().
- **User Identifier**: Generates and persists a unique `user-identifier` UUID for telemetry purposes [buzz/settings/settings.py:88-93]().
- **Custom Models**: Provides helper methods to save and load HuggingFace model IDs for custom model types [buzz/settings/settings.py:98-126]().

**Sources:** [buzz/settings/settings.py:11-166]()

---

## UI Presentation and Main Window

The final stage of bootstrap involves creating and showing the `MainWindow`.

### MainWindow Initialization

The `MainWindow` is initialized with the `TranscriptionService` [buzz/widgets/main_window.py:60](). During its `__init__`:
1. **Toolbar and Menu**: Creates `MainWindowToolbar` and `MenuBar`, connecting signals for actions like "New Transcription" [buzz/widgets/main_window.py:78-118]().
2. **Tasks Table**: Initializes the `TranscriptionTasksTableWidget` as the central widget [buzz/widgets/main_window.py:120-132]().
3. **Transcription Worker**: Starts a `QThread` and a `FileTranscriberQueueWorker` to handle the background transcription queue [buzz/widgets/main_window.py:135-152]().
4. **Folder Watcher**: Initializes `TranscriptionTaskFolderWatcher` to monitor directories for new audio files based on user preferences [buzz/widgets/main_window.py:156-161]().

### Execution

The `Application` instance is passed to `parse_command_line(app)` to handle CLI arguments, then `app.show_main_window()` is called, followed by the standard Qt event loop `sys.exit(app.exec())` [buzz/buzz.py:105-108]().

**Sources:** [buzz/widgets/main_window.py:60-167](), [buzz/buzz.py:105-108]()

---

# Page: Transcription System

# Transcription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [buzz/db/db.py](buzz/db/db.py)
- [buzz/file_transcriber_queue_worker.py](buzz/file_transcriber_queue_worker.py)
- [buzz/transcriber/file_transcriber.py](buzz/transcriber/file_transcriber.py)
- [buzz/transcriber/openai_whisper_api_file_transcriber.py](buzz/transcriber/openai_whisper_api_file_transcriber.py)
- [buzz/transcriber/recording_transcriber.py](buzz/transcriber/recording_transcriber.py)
- [buzz/transcriber/transcriber.py](buzz/transcriber/transcriber.py)
- [buzz/transcriber/whisper_cpp.py](buzz/transcriber/whisper_cpp.py)
- [buzz/transcriber/whisper_file_transcriber.py](buzz/transcriber/whisper_file_transcriber.py)
- [buzz/transformers_whisper.py](buzz/transformers_whisper.py)
- [buzz/whisper_audio.py](buzz/whisper_audio.py)
- [buzz/widgets/transcriber/languages_combo_box.py](buzz/widgets/transcriber/languages_combo_box.py)
- [buzz/widgets/transcription_task_folder_watcher.py](buzz/widgets/transcription_task_folder_watcher.py)
- [buzz/widgets/transcription_viewer/transcription_resizer_widget.py](buzz/widgets/transcription_viewer/transcription_resizer_widget.py)
- [buzz/widgets/transcription_viewer/transcription_viewer_widget.py](buzz/widgets/transcription_viewer/transcription_viewer_widget.py)
- [docs/docs/preferences.md](docs/docs/preferences.md)
- [tests/transcriber/whisper_cpp_test.py](tests/transcriber/whisper_cpp_test.py)
- [tests/widgets/transcription_task_folder_watcher_test.py](tests/widgets/transcription_task_folder_watcher_test.py)
- [tests/widgets/transcription_viewer_test.py](tests/widgets/transcription_viewer_test.py)

</details>



## Purpose
The Transcription System is the core engine of Buzz, responsible for converting audio from various sources—files, URLs, microphone input, or watched folders—into text. It abstracts multiple backend implementations (OpenAI Whisper, Faster Whisper, Whisper.cpp, HuggingFace, and OpenAI API) into a unified interface for both batch file processing and real-time recording.

## Core Architecture
The system is built around a task-based architecture. Transcription requests are encapsulated in `FileTranscriptionTask` objects and processed by specialized transcriber classes.

### Task Queue and Worker Threads
To keep the UI responsive, file transcriptions are handled by the `FileTranscriberQueueWorker`. This worker runs in a separate thread and manages a `multiprocessing.Queue` of tasks [buzz/file_transcriber_queue_worker.py:66-83]().

```mermaid
flowchart TD
    subgraph "Main Thread (UI)"
        MW["MainWindow / FileTranscriberWidget"] -- "Add Task" --> TQ["tasks_queue (multiprocessing.Queue)"]
    end

    subgraph "Worker Thread"
        Worker["FileTranscriberQueueWorker"] -- "Polls" --> TQ
        Worker -- "Spawns" --> Proc["multiprocessing.Process (WhisperFileTranscriber)"]
    end

    subgraph "Transcription Process"
        Proc -- "Loads" --> Model["Transcription Engine"]
        Model -- "Outputs" --> Segs["List[Segment]"]
    end

    Proc -- "Pipe (stderr)" --> Worker
    Worker -- "Signals" --> MW
```
Sources: [buzz/file_transcriber_queue_worker.py:93-120](), [buzz/transcriber/whisper_file_transcriber.py:87-95]()

## Backend Implementations
Buzz supports five distinct transcription backends, selected via the `ModelType` enum [buzz/model_loader.py:25-30]().

### 1. Whisper (OpenAI)
The original `openai-whisper` implementation. It is used within `WhisperFileTranscriber` when the model type is set to `WHISPER`. It supports both CPU and CUDA execution [buzz/transcriber/whisper_file_transcriber.py:194-204]().

### 2. Faster Whisper
A high-performance implementation using CTranslate2. It is the default for most local file transcriptions due to its speed and memory efficiency. It supports `int8` quantization via the `BUZZ_REDUCE_GPU_MEMORY` environment variable [buzz/transcriber/recording_transcriber.py:123-135]().

### 3. Whisper.cpp
A high-performance C++ port. Buzz interacts with it via a `whisper-cli` subprocess [buzz/transcriber/whisper_cpp.py:37-41]().
- **Vulkan Support**: On Windows and Linux, it checks for Vulkan support to enable GPU acceleration [buzz/transcriber/whisper_cpp.py:13-32]().
- **CoreML**: On macOS, it leverages Apple Silicon optimizations [buzz/transcriber/whisper_cpp.py:25-26]().
- **VAD**: It can utilize a Silero VAD model to filter non-speech segments [buzz/transcriber/whisper_cpp.py:112-115]().

### 4. HuggingFace (Transformers)
Uses the `transformers` library via the `TransformersTranscriber` class. This allows Buzz to support a wide variety of models hosted on Hugging Face, including specialized models like MMS (Massively Multilingual Speech) [buzz/transformers_whisper.py:31-60]().

### 5. OpenAI API
A cloud-based backend that sends audio chunks to OpenAI's servers (or a custom compatible endpoint).
- **Chunking**: If a file exceeds the 25MB API limit, the `OpenAIWhisperAPIFileTranscriber` automatically splits it into chunks using `ffmpeg` before uploading [buzz/transcriber/openai_whisper_api_file_transcriber.py:126-140]().
- **Custom Base URL**: Users can configure a custom API endpoint in Settings [buzz/transcriber/openai_whisper_api_file_transcriber.py:42-45]().

## Data Flow: From Audio to Segments
The system uses `ffmpeg` extensively for pre-processing audio into the 16kHz mono format required by Whisper [buzz/whisper_audio.py:14-16]().

### File Transcription Flow
The `FileTranscriber` base class manages the lifecycle of a file task, including URL downloading via `yt-dlp` [buzz/transcriber/file_transcriber.py:40-84]().

```mermaid
sequenceDiagram
    participant Worker as FileTranscriberQueueWorker
    participant Transcriber as WhisperFileTranscriber
    participant Backend as faster_whisper/whisper
    participant DB as TranscriptionService

    Worker->>Transcriber: transcribe()
    Transcriber->>Transcriber: check_file_has_audio_stream()
    Transcriber->>Backend: model.transcribe(audio_path)
    Backend-->>Transcriber: segments (generator/list)
    Transcriber->>Transcriber: write_output(TXT/SRT/VTT)
    Transcriber-->>Worker: List[Segment]
    Worker->>DB: update_transcription_as_completed(segments)
```
Sources: [buzz/transcriber/file_transcriber.py:124-149](), [buzz/transcriber/whisper_file_transcriber.py:183-200](), [buzz/file_transcriber_queue_worker.py:182-195]()

### Recording (Real-time) Flow
The `RecordingTranscriber` uses `sounddevice` to capture audio. It maintains a buffer (`self.queue`) and processes batches (typically 5 seconds) as they accumulate [buzz/transcriber/recording_transcriber.py:65-72]().

```mermaid
flowchart LR
    Mic[Microphone] --> SD[sounddevice.InputStream]
    SD --> CB[stream_callback]
    CB --> Q[self.queue]
    Q --> Process{Batch Ready?}
    Process -->|Yes| VAD[find_silence_cut_point]
    VAD --> Engine[Transcription Engine]
    Engine --> UI[Emit transcription signal]
```
Sources: [buzz/transcriber/recording_transcriber.py:162-175](), [buzz/transcriber/recording_transcriber.py:228-245]()

## Key Classes and Entities

| Class | Responsibility |
| :--- | :--- |
| `Segment` | Data class holding `start` (ms), `end` (ms), and `text` [buzz/transcriber/transcriber.py:29-35](). |
| `TranscriptionOptions` | Configuration for a task (language, task type, model, prompt) [buzz/transcriber/transcriber.py:142-159](). |
| `FileTranscriptionTask` | State container for a background job, including progress and status [buzz/transcriber/transcriber.py:176-209](). |
| `WhisperCpp` | Static wrapper for executing the `whisper-cli` binary [buzz/transcriber/whisper_cpp.py:35-37](). |
| `TransformersTranscriber` | Wrapper for HuggingFace `pipeline` with progress tracking [buzz/transformers_whisper.py:31-41](). |

## Advanced Features
- **Speech Extraction**: Buzz can use `demucs` to isolate vocals from background noise before transcription [buzz/file_transcriber_queue_worker.py:122-147]().
- **Folder Watching**: The `TranscriptionTaskFolderWatcher` monitors directories for new media files and automatically queues them [buzz/widgets/transcription_task_folder_watcher.py:21-51]().
- **Word-level Timings**: Supported backends can provide precise timestamps for individual words [buzz/transcriber/whisper_cpp.py:188-190]().

Sources: [buzz/file_transcriber_queue_worker.py:122-147](), [buzz/widgets/transcription_task_folder_watcher.py:21-51](), [buzz/transcriber/whisper_cpp.py:188-190]()

---

# Page: Model Management System

# Model Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [buzz/model_loader.py](buzz/model_loader.py)
- [buzz/recording.py](buzz/recording.py)
- [buzz/widgets/audio_meter_widget.py](buzz/widgets/audio_meter_widget.py)
- [buzz/widgets/model_download_progress_dialog.py](buzz/widgets/model_download_progress_dialog.py)
- [buzz/widgets/preferences_dialog/models_preferences_widget.py](buzz/widgets/preferences_dialog/models_preferences_widget.py)
- [buzz/widgets/transcriber/hugging_face_search_line_edit.py](buzz/widgets/transcriber/hugging_face_search_line_edit.py)
- [buzz/widgets/transcriber/transcription_options_group_box.py](buzz/widgets/transcriber/transcription_options_group_box.py)
- [patches/ctc_forced_aligner_windows_mutex.patch](patches/ctc_forced_aligner_windows_mutex.patch)
- [scripts/download-models.py](scripts/download-models.py)
- [tests/gui_test.py](tests/gui_test.py)
- [tests/mock_sounddevice.py](tests/mock_sounddevice.py)
- [tests/model_loader_test.py](tests/model_loader_test.py)
- [tests/widgets/model_download_progress_dialog.py](tests/widgets/model_download_progress_dialog.py)

</details>



The model management system in Buzz handles the lifecycle of transcription models, including selection, downloading from Hugging Face or OpenAI, local caching, and platform-specific optimizations. It provides a unified interface for the transcription backends to access model weights and configurations.

Sources: [buzz/model_loader.py:1-45]()

## Overview

The system abstracts five distinct model backends into a consistent management interface. It handles the complexities of SSL certificate verification in bundled environments, platform-specific filesystem limitations (like Windows symlinks), and the mapping of model sizes across different implementation formats (PyTorch, GGML, CTranslate2).

Sources: [buzz/model_loader.py:13-116](), [buzz/model_loader.py:176-181]()

## Model Entities and Logic Space

The following diagram bridges the natural language concepts of "Models" to the specific code entities used to manage them.

**Model Management Entity Map**
```mermaid
flowchart TD
    subgraph "Logic & Data Space"
        TM["TranscriptionModel (Class)"]
        WMS["WhisperModelSize (Enum)"]
        MT["ModelType (Enum)"]
    end

    subgraph "Code Entity Space"
        TM_Code["buzz/model_loader.py:236-324"]
        WMS_Code["buzz/model_loader.py:127-154"]
        MT_Code["buzz/model_loader.py:176-210"]
    end

    TM -.->|Defines| TM_Code
    WMS -.->|Defines| WMS_Code
    MT -.->|Defines| MT_Code

    TM -->|Uses| WMS
    TM -->|Uses| MT

    subgraph "Operations"
        MD["ModelDownloader (QRunnable)"]
        GLMP["get_local_model_path (Method)"]
    end

    MD_Code["buzz/model_loader.py:539-715"]
    GLMP_Code["buzz/model_loader.py:348-406"]

    MD -.->|Implementation| MD_Code
    GLMP -.->|Implementation| GLMP_Code
```
Sources: [buzz/model_loader.py:127-154](), [buzz/model_loader.py:176-210](), [buzz/model_loader.py:236-324](), [buzz/model_loader.py:348-406](), [buzz/model_loader.py:539-715]()

## Model Selection and Availability

Buzz supports various model sizes and types, with logic to determine availability based on the host operating system and architecture.

### Supported Model Sizes
The `WhisperModelSize` enum defines the available scales, ranging from `TINY` (~73 MB) to `LARGEV3` (~2.9 GB) and the optimized `LARGEV3TURBO` (~1.6 GB).

Sources: [buzz/model_loader.py:127-141](), [buzz/model_loader.py:157-170]()

### Platform-Specific Logic
The `ModelType.is_available()` method restricts certain backends based on platform compatibility:
- **Faster Whisper**: Disabled on macOS x86_64 due to library compatibility issues.
- **Whisper.cpp**: Availability depends on the presence of compiled libraries for the specific architecture.

Sources: [buzz/model_loader.py:193-210]()

## Storage and Caching

Models are stored in a hierarchical directory structure within the user's cache directory.

| Component | Path Logic |
| :--- | :--- |
| **Root Directory** | Determined by `user_cache_dir("Buzz")` or `BUZZ_MODEL_ROOT` env var. |
| **Whisper (OpenAI)** | `[root]/models/whisper/` |
| **Whisper.cpp** | `[root]/models/whisper.cpp/` |
| **Faster Whisper** | `[root]/models/faster-whisper/` |
| **Hugging Face** | `[root]/models/huggingface/` |

Sources: [buzz/model_loader.py:118-121](), [buzz/model_loader.py:348-406]()

### Windows Optimization
On Windows, `huggingface_hub` is monkey-patched to use file copying instead of symlinks. This avoids `[WinError 1314]` which occurs when the user lacks "Developer Mode" or specific symlink privileges.

Sources: [buzz/model_loader.py:76-115]()

## Model Download Workflow

The `ModelDownloader` handles the asynchronous retrieval of model weights. It utilizes `QRunnable` to prevent UI blocking during large downloads.

**Download Implementation Flow**
```mermaid
sequenceDiagram
    participant UI as "ModelsPreferencesWidget"
    participant MD as "ModelDownloader (buzz/model_loader.py)"
    participant HF as "huggingface_hub / requests"
    participant FS as "Local Filesystem"

    UI->>MD: run()
    MD->>MD: Check local cache
    
    alt is Whisper (PyTorch)
        MD->>HF: requests.get(url)
        HF-->>MD: stream content
        MD->>FS: write to .tmp file
        MD->>MD: verify SHA256
    else is Hugging Face / Faster Whisper
        MD->>HF: snapshot_download()
        HF-->>MD: download files
    end

    MD->>FS: write ".buzz_complete" marker
    MD-->>UI: signals.finished.emit(path)
```
Sources: [buzz/model_loader.py:539-715](), [buzz/model_loader.py:125-126]()

### Download Progress Monitoring
For backends like `huggingface_hub` that don't always provide granular progress for multi-file snapshots, Buzz implements a `HuggingfaceDownloadMonitor`. This class runs in a separate thread and polls the filesystem to calculate the total downloaded size against the expected size.

Sources: [buzz/model_loader.py:417-482]()

## Hugging Face Integration

Buzz allows users to search for and use custom models from the Hugging Face Hub.

### Search and Autocomplete
The `HuggingFaceSearchLineEdit` widget provides real-time search against the Hugging Face API. It filters results specifically for models tagged with "whisper".

- **Debouncing**: Uses a `QTimer` with a 250ms interval to limit API requests while typing.
- **API Endpoint**: Queries `https://huggingface.co/api/models`.

Sources: [buzz/widgets/transcriber/hugging_face_search_line_edit.py:41-48](), [buzz/widgets/transcriber/hugging_face_search_line_edit.py:82-95]()

### Custom Faster Whisper Models
Users can input a specific Hugging Face Model ID (e.g., `Systran/faster-whisper-small`) in the `ModelsPreferencesWidget`. The system then validates and downloads the entire repository snapshot to the local cache.

Sources: [buzz/widgets/preferences_dialog/models_preferences_widget.py:97-103](), [buzz/widgets/preferences_dialog/models_preferences_widget.py:168-179]()

## SSL and Network Configuration

To ensure reliable downloads across restricted corporate networks or bundled environments:
1. **Truststore**: Buzz attempts to use `truststore` to inject system certificate stores (Windows Keychain/macOS Keychain) into the SSL context.
2. **Certifi Fallback**: If `truststore` is unavailable, it falls back to the `certifi` CA bundle and configures environment variables like `REQUESTS_CA_BUNDLE`.
3. **HF Backend**: The `huggingface_hub` HTTP backend is explicitly configured to use a `requests.Session` that respects these SSL settings.

Sources: [buzz/model_loader.py:20-40](), [buzz/model_loader.py:58-71]()

---

# Page: Database and Persistence Layer

# Database and Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buzz/conn.py](buzz/conn.py)
- [buzz/db/dao/transcription_dao.py](buzz/db/dao/transcription_dao.py)
- [buzz/db/dao/transcription_segment_dao.py](buzz/db/dao/transcription_segment_dao.py)
- [buzz/db/entity/transcription.py](buzz/db/entity/transcription.py)
- [buzz/db/helpers.py](buzz/db/helpers.py)
- [buzz/db/migrator.py](buzz/db/migrator.py)
- [buzz/db/service/transcription_service.py](buzz/db/service/transcription_service.py)
- [buzz/schema.sql](buzz/schema.sql)
- [buzz/widgets/transcription_record.py](buzz/widgets/transcription_record.py)
- [buzz/widgets/transcription_tasks_table_widget.py](buzz/widgets/transcription_tasks_table_widget.py)
- [tests/widgets/transcription_tasks_table_widget_test.py](tests/widgets/transcription_tasks_table_widget_test.py)

</details>



This page documents the SQLite database schema, Data Access Object (DAO) pattern implementation, service layer, and how persistence integrates with the UI components.

## Purpose and Scope

The database and persistence layer provides durable storage for transcription tasks and their segments. It uses SQLite accessed through PyQt6's `QSql` classes, implementing a three-tier architecture:

1.  **Entity Layer**: Dataclass models representing database tables [buzz/db/entity/transcription.py:12-34](), [buzz/db/entity/transcription_segment.py:6-12]().
2.  **DAO Layer**: Data Access Objects providing CRUD operations [buzz/db/dao/transcription_dao.py:12-16](), [buzz/db/dao/transcription_segment_dao.py:10-15]().
3.  **Service Layer**: Business logic coordinating multiple DAOs [buzz/db/service/transcription_service.py:10-17]().

The persistence layer tracks the complete lifecycle of transcription tasks from queued to completed/failed, stores transcription segments with timestamps, and maintains task metadata including model configuration and progress.

---

## Architecture Overview

The persistence layer follows a layered architecture where the UI communicates through a service layer that coordinates multiple DAOs. Direct database access is restricted to DAO classes.

**Persistence Architecture**
```mermaid
graph TB
    subgraph "UI Layer"
        MainWindow["MainWindow"]
        TasksTable["TranscriptionTasksTableWidget<br/>(QSqlTableModel)"]
        ViewerWidget["TranscriptionViewerWidget"]
    end
    
    subgraph "Service Layer"
        TranscriptionService["TranscriptionService<br/>Business Logic Coordinator"]
    end
    
    subgraph "DAO Layer"
        TranscriptionDAO["TranscriptionDAO<br/>CRUD for transcription table"]
        SegmentDAO["TranscriptionSegmentDAO<br/>CRUD for transcription_segment table"]
        BaseDAO["DAO[T]<br/>Base class with common operations"]
    end
    
    subgraph "Entity Layer"
        TranscriptionEntity["Transcription<br/>@dataclass"]
        SegmentEntity["TranscriptionSegment<br/>@dataclass"]
    end
    
    subgraph "Database"
        SQLite["SQLite Database<br/>QSqlDatabase"]
        TranscriptionTable["transcription table"]
        SegmentTable["transcription_segment table"]
    end
    
    MainWindow --> TranscriptionService
    ViewerWidget --> TranscriptionService
    TasksTable --> SQLite
    
    TranscriptionService --> TranscriptionDAO
    TranscriptionService --> SegmentDAO
    
    TranscriptionDAO --> BaseDAO
    SegmentDAO --> BaseDAO
    
    TranscriptionDAO --> TranscriptionEntity
    SegmentDAO --> SegmentEntity
    
    BaseDAO --> SQLite
    SQLite --> TranscriptionTable
    SQLite --> SegmentTable
```

**Sources:** [buzz/db/service/transcription_service.py:10-17](), [buzz/db/dao/transcription_dao.py:12-16](), [buzz/db/dao/transcription_segment_dao.py:10-15](), [buzz/widgets/transcription_tasks_table_widget.py:241-246]()

---

## Database Schema

The SQLite database contains two primary tables: `transcription` for task metadata and `transcription_segment` for the actual transcribed text segments.

### Schema Definition

**Entity Relationship Diagram**
```mermaid
erDiagram
    "transcription" {
        TEXT id PK "UUID as string"
        TEXT error_message "Error details if failed"
        TEXT export_formats "Comma-separated OutputFormat values"
        TEXT file "Local file path"
        TEXT output_folder "Export directory"
        DOUBLE_PRECISION progress "0.0 to 1.0"
        TEXT language "ISO language code"
        TEXT model_type "ModelType enum value"
        TEXT source "FILE_IMPORT or URL_IMPORT"
        TEXT status "QUEUED, IN_PROGRESS, COMPLETED, FAILED, CANCELED"
        TEXT task "TRANSCRIBE or TRANSLATE"
        TIMESTAMP time_ended "Completion timestamp"
        TIMESTAMP time_queued "Creation timestamp (NOT NULL)"
        TIMESTAMP time_started "Start timestamp"
        TEXT url "Source URL if URL import"
        TEXT whisper_model_size "WhisperModelSize enum value"
        TEXT hugging_face_model_id "HF model identifier"
        BOOLEAN word_level_timings "Enable word-level timestamps"
        BOOLEAN extract_speech "Extract speech from video"
        TEXT name "Custom display name"
        TEXT notes "User notes"
    }
    
    "transcription_segment" {
        INTEGER id PK "Auto-increment"
        INT start_time "Segment start in ms"
        INT end_time "Segment end in ms"
        TEXT text "Transcribed text"
        TEXT translation "AI translation (optional)"
        TEXT transcription_id FK "References transcription.id"
    }
    
    "transcription" ||--o{ "transcription_segment" : "has"
```

**Sources:** [buzz/schema.sql:1-35](), [tests/widgets/transcription_tasks_table_widget_test.py:90-113]()

---

## DAO Pattern Implementation

The DAO (Data Access Object) pattern provides a clean abstraction over database operations. Each table has a dedicated DAO inheriting from a generic base class.

### Class Structure

**DAO Hierarchy**
```mermaid
classDiagram
    class "DAO~T~" {
        +entity: Type[T]
        +table: str
        +db: QSqlDatabase
        +ignore_fields: List[str]
        +insert(entity: T) void
        +update(entity: T) void
        +delete(id: str) void
        +_create_query() QSqlQuery
        +_execute_all(query) List[T]
    }
    
    class "TranscriptionDAO" {
        +entity = Transcription
        +table = "transcription"
        +create_transcription(task: FileTranscriptionTask) void
        +copy_transcription(id: UUID) UUID
        +update_transcription_as_started(id: UUID) void
        +update_transcription_as_failed(id: UUID, error: str) void
        +update_transcription_as_canceled(id: UUID) void
        +update_transcription_progress(id: UUID, progress: float) void
        +update_transcription_as_completed(id: UUID) void
        +reset_transcription_for_restart(id: UUID) void
    }
    
    class "TranscriptionSegmentDAO" {
        +entity = TranscriptionSegment
        +table = "transcription_segment"
        +ignore_fields = ["id"]
        +get_segments(transcription_id: UUID) List[TranscriptionSegment]
        +delete_segments(transcription_id: UUID) void
        +update_segment_translation(segment_id: int, translation: str) void
    }
    
    "DAO~T~" <|-- "TranscriptionDAO"
    "DAO~T~" <|-- "TranscriptionSegmentDAO"
```

**Key Operations:**

*   **TranscriptionDAO** ([buzz/db/dao/transcription_dao.py]()):
    *   `create_transcription(task)` [18-105]: Converts `FileTranscriptionTask` to database record.
    *   `copy_transcription(id)` [107-170]: Duplicates an existing transcription record with a new UUID.
    *   `update_transcription_as_started(id)` [172-186]: Sets status to `IN_PROGRESS`, records `time_started`.
    *   `update_transcription_progress(id, progress)` [221-235]: Updates progress float (0.0-1.0).
    *   `update_transcription_as_completed(id)` [237-251]: Sets status to `COMPLETED`, records `time_ended`.

*   **TranscriptionSegmentDAO** ([buzz/db/dao/transcription_segment_dao.py]()):
    *   `get_segments(transcription_id)` [17-26]: Retrieves all segments for a specific transcription.
    *   `delete_segments(transcription_id)` [28-38]: Removes all segments (typically before replacement).
    *   `update_segment_translation(segment_id, translation)` [40-53]: Updates the translation field for a segment.

**Sources:** [buzz/db/dao/transcription_dao.py:12-251](), [buzz/db/dao/transcription_segment_dao.py:10-54]()

---

## Service Layer

`TranscriptionService` coordinates multiple DAOs to perform complex operations that span multiple tables. It provides the primary API used by UI components.

**Core Service Methods** ([buzz/db/service/transcription_service.py]()):

| Method | Lines | Description |
| :--- | :--- | :--- |
| `create_transcription(task)` | 19-20 | Inserts new transcription from `FileTranscriptionTask` |
| `update_transcription_as_completed(id, segments)` | 37-48 | Marks task completed and inserts all segments via `TranscriptionSegmentDAO` |
| `replace_transcription_segments(id, segments)` | 62-73 | Deletes existing segments and inserts new ones (used during segment editing) |
| `update_transcription_progress(id, progress)` | 34-35 | Updates progress percentage |
| `reset_transcription_for_restart(id)` | 59-60 | Resets status to `QUEUED` and clears errors/timestamps |

**Sources:** [buzz/db/service/transcription_service.py:10-80]()

---

## Transcription Persistence Logic

### Initialization and Migration
The application initializes the SQLite database using `run_sqlite_migrations` [buzz/db/helpers.py:71-76](), which reads the `schema.sql` file and applies it via `dumb_migrate_db` [buzz/db/migrator.py:17-47]().

If a legacy JSON-based cache exists, `copy_transcriptions_from_json_to_sqlite` [buzz/db/helpers.py:10-68]() migrates existing tasks and segments into the SQLite database.

### Task Lifecycle State Transitions

**State Management Logic**
```mermaid
stateDiagram-v2
    [*] --> QUEUED: create_transcription()
    QUEUED --> IN_PROGRESS: update_transcription_as_started()
    IN_PROGRESS --> IN_PROGRESS: update_transcription_progress()
    IN_PROGRESS --> COMPLETED: update_transcription_as_completed()
    IN_PROGRESS --> FAILED: update_transcription_as_failed()
    IN_PROGRESS --> CANCELED: update_transcription_as_canceled()
    FAILED --> QUEUED: reset_transcription_for_restart()
    CANCELED --> QUEUED: reset_transcription_for_restart()
```

**State Definitions:**
*   **QUEUED**: Initial state when a task is added [buzz/db/dao/transcription_dao.py:78]().
*   **IN_PROGRESS**: Active processing, `time_started` is recorded [buzz/db/dao/transcription_dao.py:183-184]().
*   **COMPLETED**: Successful completion, `time_ended` is recorded [buzz/db/dao/transcription_dao.py:248-249]().
*   **FAILED**: Task failed with `error_message` stored [buzz/db/dao/transcription_dao.py:199-201]().

**Sources:** [buzz/db/dao/transcription_dao.py:172-251](), [buzz/db/helpers.py:71-90](), [buzz/db/migrator.py:17-47]()

---

## UI Integration and Table Binding

The `TranscriptionTasksTableWidget` uses a `QSqlTableModel` to bind the UI directly to the `transcription` table [buzz/widgets/transcription_tasks_table_widget.py:13]().

### Column Mapping
The UI maps database columns to display headers via `Column` enum [buzz/widgets/transcription_tasks_table_widget.py:33-55]() and `ColDef` dataclass [buzz/widgets/transcription_tasks_table_widget.py:57-64]().

### Status Formatting
The status text in the table is dynamically generated by `format_record_status_text` [buzz/widgets/transcription_tasks_table_widget.py:67-88](), which combines the `status`, `progress`, and duration (`time_ended` - `time_started`).

**Record Mapping Example:**
*   **File Name**: Derived from `name`, `file`, or `url` columns [buzz/widgets/transcription_tasks_table_widget.py:97-100]().
*   **Model**: Reconstructed into a `TranscriptionModel` object from `model_type`, `whisper_model_size`, and `hugging_face_model_id` [buzz/widgets/transcription_record.py:15-24]().

**Sources:** [buzz/widgets/transcription_tasks_table_widget.py:33-164](), [buzz/widgets/transcription_record.py:9-29]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buzz/buzz.py](buzz/buzz.py)
- [buzz/file_transcriber_queue_worker.py](buzz/file_transcriber_queue_worker.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/audio_player.py](buzz/widgets/audio_player.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [buzz/widgets/menu_bar.py](buzz/widgets/menu_bar.py)
- [buzz/widgets/preferences_dialog/shortcuts_editor_preferences_widget.py](buzz/widgets/preferences_dialog/shortcuts_editor_preferences_widget.py)
- [buzz/widgets/recording_transcriber_widget.py](buzz/widgets/recording_transcriber_widget.py)
- [buzz/widgets/transcriber/advanced_settings_button.py](buzz/widgets/transcriber/advanced_settings_button.py)
- [buzz/widgets/transcription_viewer/transcription_resizer_widget.py](buzz/widgets/transcription_viewer/transcription_resizer_widget.py)
- [buzz/widgets/transcription_viewer/transcription_viewer_widget.py](buzz/widgets/transcription_viewer/transcription_viewer_widget.py)
- [buzz/widgets/video_player.py](buzz/widgets/video_player.py)
- [tests/widgets/audio_player_test.py](tests/widgets/audio_player_test.py)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)
- [tests/widgets/menu_bar_test.py](tests/widgets/menu_bar_test.py)
- [tests/widgets/recording_transcriber_widget_test.py](tests/widgets/recording_transcriber_widget_test.py)
- [tests/widgets/transcription_viewer_test.py](tests/widgets/transcription_viewer_test.py)
- [tests/widgets/video_player_test.py](tests/widgets/video_player_test.py)

</details>



This page documents the user interface architecture of Buzz, focusing on the main window, task management, live recording, and the transcription viewer. The UI is built using PyQt6 and follows a signal-driven architecture to coordinate between the main thread and background workers.

## Overview of UI Structure

The Buzz application follows a hierarchical structure centered around a `MainWindow` that manages a central task table and various specialized widgets.

```mermaid
graph TD
    Application["Application (buzz/widgets/application.py)"] --> |creates| MainWindow["MainWindow (buzz/widgets/main_window.py)"]
    
    MainWindow --> MenuBar["MenuBar (buzz/widgets/menu_bar.py)"]
    MainWindow --> Toolbar["MainWindowToolbar (buzz/widgets/main_window_toolbar.py)"]
    MainWindow --> TasksTable["TranscriptionTasksTableWidget (buzz/widgets/transcription_tasks_table_widget.py)"]
    
    TasksTable --> |double-click| Viewer["TranscriptionViewerWidget (buzz/widgets/transcription_viewer/transcription_viewer_widget.py)"]
    
    MainWindow --> |launches| FileTranscriber["FileTranscriberWidget (buzz/widgets/transcriber/file_transcriber_widget.py)"]
    MainWindow --> |launches| RecordingWidget["RecordingTranscriberWidget (buzz/widgets/recording_transcriber_widget.py)"]
    
    RecordingWidget --> |displays| Presentation["PresentationWindow (buzz/widgets/presentation_window.py)"]
    Viewer --> |launches| Resizer["TranscriptionResizerWidget (buzz/widgets/transcription_viewer/transcription_resizer_widget.py)"]
```

Sources:
- [buzz/widgets/application.py:26-74]()
- [buzz/widgets/main_window.py:56-163]()
- [buzz/widgets/recording_transcriber_widget.py:63-191]()

## Main Window and Task Management

The `MainWindow` acts as the hub for the application. It initializes the `TranscriptionService` for database access and sets up the `FileTranscriberQueueWorker`, which runs in a separate `QThread` to process transcription tasks without freezing the UI [buzz/widgets/main_window.py:135-152]().

### Transcription Tasks Table
The central widget is the `TranscriptionTasksTableWidget`. It uses a SQL-backed model to display the history of transcriptions [buzz/widgets/main_window.py:120-132]().
- **Columns**: Displays file name, model, task type, status, and timestamps [buzz/settings/settings.py:64-75]().
- **Interactions**: Double-clicking a row triggers `open_transcript_viewer`, which instantiates a `TranscriptionViewerWidget` for the selected task [buzz/widgets/main_window.py:122-123]().

## Live Recording Widget

The `RecordingTranscriberWidget` handles real-time audio capture and transcription.

| Component | Class / Entity | Responsibility |
| :--- | :--- | :--- |
| **Audio Input** | `AudioDevicesComboBox` | Lists available system input devices [buzz/widgets/recording_transcriber_widget.py:166-168](). |
| **Visualizer** | `AudioMeterWidget` | Displays live input volume levels [buzz/widgets/recording_transcriber_widget.py:49-49](). |
| **Transcriber** | `RecordingTranscriber` | Logic for chunking audio and calling backends [buzz/widgets/recording_transcriber_widget.py:42-42](). |
| **Display** | `TextDisplayBox` | Shows live-updated text as it is transcribed [buzz/widgets/recording_transcriber_widget.py:174-179](). |

### Recording Data Flow
```mermaid
sequenceDiagram
    participant UI as RecordingTranscriberWidget
    participant T as RecordingTranscriber
    participant S as Settings
    
    UI->>S: Load Recording Mode (Append/Replace)
    UI->>T: Start Recording (Device ID)
    T-->>UI: pyqtSignal: transcription_ready(text)
    UI->>UI: on_next_transcription(text)
    UI->>UI: Update TextDisplayBox
```
Sources:
- [buzz/widgets/recording_transcriber_widget.py:100-164]()
- [buzz/widgets/recording_transcriber_widget.py:180-191]()

## Transcription Viewer and Editor

The `TranscriptionViewerWidget` is a complex editor for completed transcriptions. It supports synchronized media playback and segment editing.

### Key Features
- **Media Playback**: Integrates `AudioPlayer` or `VideoPlayer` depending on the file type [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:174-190]().
- **Segment Editing**: Uses `TranscriptionSegmentsEditorWidget` to allow users to modify text and timestamps directly in the database [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:162-171]().
- **Search**: Built-in debounced search functionality to find text within segments [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:105-112]().

### Transcription Resizer Widget
The `TranscriptionResizerWidget` allows for post-processing segments, such as extending end times or re-segmenting based on character limits [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:135-152]().
- **Regrouping**: Uses `stable_whisper` to regroup segments based on punctuation or max length [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:106-117]().
- **Extension**: Can extend segment endings by a specific duration (default 0.2s) to prevent jarring cuts in subtitles [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:173-195]().

Sources:
- [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:73-150]()
- [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:42-132]()

## Signal and Slot Coordination

Buzz relies on Qt's Signal/Slot mechanism to maintain a responsive UI while performing heavy computations.

### Coordination Pattern: File Transcription
The following diagram maps UI signals to the background worker entities.

```mermaid
graph LR
    subgraph "Main Thread (UI Space)"
        MW["MainWindow"]
        TT["TranscriptionTasksTableWidget"]
    end

    subgraph "Worker Thread (Logic Space)"
        QW["FileTranscriberQueueWorker"]
        FT["FileTranscriber"]
    end

    MW -- "add_task()" --> QW
    QW -- "task_started" --> TT
    QW -- "task_progress(float)" --> TT
    
    FT -- "segments_ready" --> QW
    QW -- "task_completed(segments)" --> MW
    MW -- "update_db()" --> DB[(SQLite)]
```

### Key Signals
- `task_progress(FileTranscriptionTask, float)`: Updates the progress bar in the tasks table [buzz/file_transcriber_queue_worker.py:73-73]().
- `position_ms_changed(int)`: Emitted by `AudioPlayer` to sync the highlighted segment in the `TranscriptionViewerWidget` [buzz/widgets/audio_player.py:16-16]().
- `transcription_options_changed`: Emitted by configuration dialogs to update the current `TranscriptionOptions` object [buzz/widgets/recording_transcriber_widget.py:186-188]().

Sources:
- [buzz/file_transcriber_queue_worker.py:66-80]()
- [buzz/widgets/main_window.py:134-152]()
- [buzz/widgets/audio_player.py:108-111]()

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buzz/assets.py](buzz/assets.py)
- [buzz/locale.py](buzz/locale.py)
- [buzz/locale/ca_ES/LC_MESSAGES/buzz.po](buzz/locale/ca_ES/LC_MESSAGES/buzz.po)
- [buzz/locale/de_DE/LC_MESSAGES/buzz.po](buzz/locale/de_DE/LC_MESSAGES/buzz.po)
- [buzz/locale/en_US/LC_MESSAGES/buzz.po](buzz/locale/en_US/LC_MESSAGES/buzz.po)
- [buzz/locale/es_ES/LC_MESSAGES/buzz.po](buzz/locale/es_ES/LC_MESSAGES/buzz.po)
- [buzz/locale/lv_LV/LC_MESSAGES/buzz.po](buzz/locale/lv_LV/LC_MESSAGES/buzz.po)
- [buzz/locale/zh_CN/LC_MESSAGES/buzz.po](buzz/locale/zh_CN/LC_MESSAGES/buzz.po)
- [buzz/widgets/line_edit.py](buzz/widgets/line_edit.py)
- [buzz/widgets/openai_api_key_line_edit.py](buzz/widgets/openai_api_key_line_edit.py)
- [msgfmt.py](msgfmt.py)
- [tests/widgets/openai_api_key_line_edit_test.py](tests/widgets/openai_api_key_line_edit_test.py)

</details>



This document describes the internationalization (i18n) and localization (l10n) system in Buzz, which enables the user interface to be displayed in multiple languages. The system uses the GNU gettext framework to manage translations, supporting 12+ languages with a workflow that enables community contributions.

For information about user-facing settings and preferences, see [Settings and Preferences](#4.4).

---

## Architecture Overview

Buzz's internationalization system follows the standard gettext workflow, separating translatable strings from code and managing translations through Portable Object (`.po`) and Machine Object (`.mo`) files. The system integrates with the Qt UI framework and requires an application restart when changing languages.

### System Components Diagram

```mermaid
graph TB
    subgraph "Source Code"
        PythonWidgets["Python Widget Files<br/>buzz/widgets/*.py"]
        TranscriberCode["Transcriber Modules<br/>buzz/transcriber/*.py"]
        SettingsCode["Settings Module<br/>buzz/settings/*.py"]
        GetTextCalls["_() function calls<br/>wrapping UI strings"]
    end
    
    subgraph "Build System"
        MakefilePO["Makefile target:<br/>translation_po"]
        XGetText["xgettext extraction<br/>tool"]
        MsgFmt["msgfmt compiler<br/>tool"]
        MakefileMO["Makefile target:<br/>translation_mo"]
    end
    
    subgraph "Translation Files"
        POTemplate["buzz.pot<br/>template file"]
        POFiles["locale/*/LC_MESSAGES/<br/>buzz.po files"]
        MOFiles["locale/*/LC_MESSAGES/<br/>buzz.mo files"]
    end
    
    subgraph "Runtime"
        SettingsUILocale["Settings.UI_LOCALE<br/>user preference"]
        GettextRuntime["gettext runtime<br/>library"]
        TranslatedUI["Translated UI<br/>displayed text"]
    end
    
    PythonWidgets --> GetTextCalls
    TranscriberCode --> GetTextCalls
    SettingsCode --> GetTextCalls
    
    GetTextCalls --> MakefilePO
    MakefilePO --> XGetText
    XGetText --> POTemplate
    POTemplate --> POFiles
    
    POFiles --> MakefileMO
    MakefileMO --> MsgFmt
    MsgFmt --> MOFiles
    
    SettingsUILocale --> GettextRuntime
    MOFiles --> GettextRuntime
    GettextRuntime --> TranslatedUI
```

**Sources:** [buzz/locale.py:1-23](), [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:1-22]()

---

## File Structure

The translation system organizes files in a hierarchical directory structure following gettext conventions. At runtime, the application looks for translations in a `locale` directory relative to the application base [buzz/locale.py:10-11]().

```
buzz/
├── locale/
│   ├── ca_ES/
│   │   └── LC_MESSAGES/
│   │       ├── buzz.po     # Catalan translations (source)
│   │       └── buzz.mo     # Catalan compiled translations
│   ├── de_DE/
│   │   └── LC_MESSAGES/
│   │       ├── buzz.po     # German translations
│   │       └── buzz.mo
│   ├── en_US/
│   │   └── LC_MESSAGES/
│   │       ├── buzz.po     # English (Source/Template)
│   ├── es_ES/
│   │   └── LC_MESSAGES/
│   │       ├── buzz.po     # Spanish translations
│   │       └── buzz.mo
│   ├── lv_LV/
│   │   └── LC_MESSAGES/
│   │       ├── buzz.po     # Latvian translations
│   │       └── buzz.mo
│   ├── zh_CN/
│   │   └── LC_MESSAGES/
│   │       ├── buzz.po     # Chinese Simplified
│   │       └── buzz.mo
├── locale.py               # Runtime initialization
├── assets.py               # Path resolution for assets
└── widgets/
    └── *.py                # UI widgets with _() calls
```

### Locale Identifier Format

Locale identifiers follow the format: `language[_country]`
- `language`: lowercase, two-letter ISO 639 code (e.g., `en`, `es`, `zh`)
- `country`: uppercase, two-letter ISO 3166 code (e.g., `US`, `ES`, `CN`)

**Sources:** [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:14](), [buzz/locale/zh_CN/LC_MESSAGES/buzz.po:14](), [buzz/locale/ca_ES/LC_MESSAGES/buzz.po:14]()

---

## Translation Workflow

### Compilation via msgfmt.py

While `.po` files are used for editing, the application requires binary `.mo` files at runtime. Buzz includes a utility script `msgfmt.py` that uses the `polib` library to convert textual Uniforum-style message catalogs into binary GNU catalogs [msgfmt.py:8-10]().

```python
# Internal logic of msgfmt.py
def make(filename, outfile):
    po = polib.pofile(filename)
    po.save_as_mofile(outfile)
```
**Sources:** [msgfmt.py:36-38]()

### Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant XGetText as xgettext Tool
    participant Translator as Human Translator
    participant MsgFmt as msgfmt.py
    participant App as Buzz Runtime
    
    Dev->>Dev: Wrap string in _("Ok")
    Dev->>XGetText: Extract to buzz.pot
    XGetText-->>Translator: Update buzz.po
    Note over Translator: Edit buzz.po entries<br/>msgid "Ok"<br/>msgstr "Labi"
    Translator->>MsgFmt: Run msgfmt.py buzz.po
    MsgFmt-->>Dev: Generate buzz.mo
    Dev->>App: Launch application
    App->>App: gettext.translation(...)
```

**Sources:** [msgfmt.py:1-40](), [buzz/locale.py:10-23]()

---

## Supported Languages

The following table lists several supported languages and their localization details as defined in the source `.po` files:

| Language | Locale ID | Example Translation ("Ok") | Translator/Team |
|----------|-----------|----------------------------|-----------------|
| English | `en_US` | `Ok` | Source |
| Latvian | `lv_LV` | `Labi` | - [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:34]() |
| Chinese (Simplified) | `zh_CN` | `Ok` | lamb [buzz/locale/zh_CN/LC_MESSAGES/buzz.po:13-34]() |
| Catalan | `ca_ES` | `D’acord` | Jordi Mas i Hernàndez [buzz/locale/ca_ES/LC_MESSAGES/buzz.po:4-34]() |
| Spanish | `es_ES` | `Ok` | Éric Duarte [buzz/locale/es_ES/LC_MESSAGES/buzz.po:12-34]() |
| German | `de_DE` | `OK` | - [buzz/locale/de_DE/LC_MESSAGES/buzz.po:33]() |

**Sources:** [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:1-34](), [buzz/locale/zh_CN/LC_MESSAGES/buzz.po:1-34](), [buzz/locale/ca_ES/LC_MESSAGES/buzz.po:1-34](), [buzz/locale/es_ES/LC_MESSAGES/buzz.po:1-34]()

---

## Runtime Language Selection

### Implementation in locale.py

The runtime initialization occurs in `buzz/locale.py`. It determines the locale to load by checking the application settings for `UI_LOCALE`, falling back to the system locale if not set [buzz/locale.py:13-17]().

```python
# buzz/locale.py
locale_dir = get_path("locale")
gettext.bindtextdomain("buzz", locale_dir)

settings = Settings()
languages = [settings.value(settings.Key.UI_LOCALE, QLocale().name())]

translate = gettext.translation(
    APP_NAME.lower(), locale_dir, languages=languages, fallback=True
)
_ = translate.gettext
```

**Sources:** [buzz/locale.py:10-23]()

### Language Selection Flow

```mermaid
graph LR
    subgraph "Initialization Space"
        Settings[Settings.UI_LOCALE]
        QLoc[QLocale.name]
        LocalePy["buzz/locale.py"]
    end
    
    subgraph "Gettext Space"
        Bind["gettext.bindtextdomain"]
        Trans["gettext.translation"]
        Under["_ = translate.gettext"]
    end
    
    subgraph "Code Entity Space"
        Assets["buzz/assets.get_path('locale')"]
        Widget["buzz/widgets/import_url_dialog.py"]
    end
    
    Settings --> LocalePy
    QLoc --> LocalePy
    LocalePy --> Bind
    Assets --> Bind
    Bind --> Trans
    Trans --> Under
    Under --> Widget
```

**Sources:** [buzz/locale.py:10-23](), [buzz/assets.py:11-12]()

---

## Code Integration

### Marking Strings for Translation

Strings are marked for translation by wrapping them in the `_()` function, which is imported from `buzz.locale`.

| File Path | Code Symbol | Example Usage |
|-----------|-------------|---------------|
| `buzz/widgets/import_url_dialog.py` | `_("Import URL")` | [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:20-21]() |
| `buzz/widgets/presentation_window.py` | `_("Live Transcript Presentation")` | [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:56-57]() |
| `buzz/transcriber/transcriber.py` | `_("English")` | [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:64-66]() |
| `buzz/widgets/main_window.py` | `_("Cancel")` | [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:40-41]() |

### Asset Path Resolution

The `buzz/assets.py` module provides `get_path`, which ensures that the `locale` directory is correctly located whether the application is running from source or as a frozen binary (e.g., PyInstaller) [buzz/assets.py:4-12]().

```python
# buzz/assets.py
APP_BASE_DIR = (
    getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    if getattr(sys, "frozen", False)
    else os.path.dirname(__file__)
)

def get_path(path: str):
    return os.path.join(APP_BASE_DIR, path)
```

**Sources:** [buzz/assets.py:4-12](), [buzz/locale.py:10]()

---

## Translation File Format

### PO File Structure

A `.po` file consists of entries that link a source string (`msgid`) to its translation (`msgstr`). It also includes metadata about the translation team and file generation [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:1-18]().

```po
#: buzz/widgets/import_url_dialog.py:49
msgid "Invalid URL"
msgstr "Adrese nav derīga"

#: buzz/widgets/preferences_dialog/general_preferences_widget.py:141
msgid "Ui Language"
msgstr "Programmas valoda"
```

**Sources:** [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:48-50](), [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:140-142]()

### Multi-line Strings and Context

The system supports complex strings including notes for translators and multi-line explanations, often used in the preferences widgets to explain technical trade-offs [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:188-193]().

```po
#: buzz/widgets/preferences_dialog/general_preferences_widget.py:188
msgid ""
"Note: Live recording export settings will be moved to the Advanced Settings "
"in the Live Recording screen in a future version."
msgstr ""
"Piezīme: Dzīvā ieraksta iestatījumi nākotnes Buzz versijās tiks pārvietoti "
"uz Papildu iestatījumu sadaļu Dzīvā ieraksta logā."
```

**Sources:** [buzz/locale/lv_LV/LC_MESSAGES/buzz.po:187-193]()

---

# Page: Features and Usage

# Features and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buzz/locale/ca_ES/LC_MESSAGES/buzz.po](buzz/locale/ca_ES/LC_MESSAGES/buzz.po)
- [buzz/locale/es_ES/LC_MESSAGES/buzz.po](buzz/locale/es_ES/LC_MESSAGES/buzz.po)
- [buzz/transcriber/local_whisper_cpp_server_transcriber.py](buzz/transcriber/local_whisper_cpp_server_transcriber.py)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/usage/1_file_import.md](docs/docs/usage/1_file_import.md)
- [docs/docs/usage/2_live_recording.md](docs/docs/usage/2_live_recording.md)
- [docs/docs/usage/3_translations.md](docs/docs/usage/3_translations.md)
- [docs/docs/usage/4_edit_and_resize.md](docs/docs/usage/4_edit_and_resize.md)
- [docs/docs/usage/5_speaker_identification.md](docs/docs/usage/5_speaker_identification.md)
- [docs/docs/usage/5_transcription_viewer.md](docs/docs/usage/5_transcription_viewer.md)

</details>



This page provides an overview of Buzz's main user-facing features and how they work together. Buzz is an offline audio transcription and translation application that supports multiple input sources, transcription backends, and export formats.

For detailed information about specific features, see:
- File and URL transcription: [File Transcription](#4.1)
- Real-time microphone transcription: [Live Recording](#4.2)
- Editing and viewing transcripts: [Transcription Viewer and Editor](#4.3)
- Configuration options: [Settings and Preferences](#4.4)

For information about the underlying transcription system architecture, see [Transcription System](#3.2) and [Model Management System](#3.3).

## Feature Categories

Buzz organizes its functionality into four primary feature areas, each accessible through different parts of the application interface:

| Feature Category | Primary UI Component | Key Capabilities | Child Pages |
|-----------------|---------------------|------------------|-------------|
| **File Transcription** | `MainWindow` | Import audio/video files or URLs, queue multiple tasks, track progress | [File Transcription](#4.1) |
| **Live Recording** | `RecordingTranscriberWidget` | Real-time microphone transcription, system audio capture, presentation mode | [Live Recording](#4.2) |
| **Transcript Viewing** | `TranscriptionViewerWidget` | Edit segments, search, playback control, export, translate, speaker ID | [Transcription Viewer and Editor](#4.3) |
| **Configuration** | `PreferencesDialog` | Model selection, shortcuts, folder watch, API keys | [Settings and Preferences](#4.4) |

Sources: [docs/docs/index.md:15-33](), [buzz/widgets/main_window.py](), [docs/docs/usage/5_transcription_viewer.md:1-15]()

## Application Entry Points

Users interact with Buzz through multiple entry points, each leading to different feature workflows:

```mermaid
graph TB
    User[("User")]
    
    subgraph "Application Entry Points"
        MainMenu["Main Window Menu Bar<br/>File menu + Tools menu"]
        ImportButton["Import Button<br/>MainWindow.on_add_file_button_clicked"]
        RecordButton["Record Button<br/>MainWindow.on_record_button_clicked"]
        TableActions["Task Table Actions<br/>Context menu + double-click"]
        PrefsMenu["Preferences Menu Item<br/>MainWindow.on_preferences_triggered"]
    end
    
    subgraph "Feature Workflows"
        FileImport["File Import Dialog<br/>FileTranscriberWidget"]
        URLImport["URL Import Dialog<br/>URLTranscriberWidget"]
        RecordingWindow["Live Recording<br/>RecordingTranscriberWidget"]
        ViewerWindow["Transcription Viewer<br/>TranscriptionViewerWidget"]
        PrefsDialog["Preferences Dialog<br/>PreferencesDialog"]
    end
    
    subgraph "Task Processing"
        TaskQueue["Task Queue<br/>FileTranscriberQueueWorker.tasks_queue"]
        TranscriptionEngine["Transcription Backends<br/>WhisperFileTranscriber<br/>OpenAIWhisperAPIFileTranscriber"]
    end
    
    User --> MainMenu
    MainMenu --> ImportButton
    MainMenu --> RecordButton
    MainMenu --> PrefsMenu
    
    ImportButton --> FileImport
    ImportButton --> URLImport
    RecordButton --> RecordingWindow
    TableActions --> ViewerWindow
    PrefsMenu --> PrefsDialog
    
    FileImport --> TaskQueue
    URLImport --> TaskQueue
    RecordingWindow --> TranscriptionEngine
    
    TaskQueue --> TranscriptionEngine
    TranscriptionEngine --> ViewerWindow
```

**Diagram: Application Entry Points and Feature Workflows**

Sources: [buzz/widgets/main_window.py](), [docs/docs/usage/1_file_import.md:5-12](), [docs/docs/usage/2_live_recording.md:5-9]()

## Core Features

### Input Sources

Buzz supports three primary input sources for transcription:

| Input Type | UI Entry Point | Supported Formats | Implementation |
|-----------|----------------|-------------------|----------------|
| **Local Files** | Import → Audio/Video File | Audio: MP3, WAV, M4A, FLAC, OGG<br/>Video: MP4, MKV, AVI, MOV | [docs/docs/usage/1_file_import.md:7-9]() |
| **URLs** | Import → From URL | YouTube, direct media URLs | [buzz/locale/es_ES/LC_MESSAGES/buzz.po:20-22]() |
| **Microphone** | Record button | System default or selected input device | [docs/docs/usage/2_live_recording.md:17]() |

Sources: [docs/docs/index.md:17-20](), [docs/docs/usage/1_file_import.md:7-9](), [docs/docs/usage/2_live_recording.md:13-17]()

### Transcription Backends

Buzz provides flexibility through five different transcription backends, each optimized for different use cases:

```mermaid
graph LR
    subgraph "Backend Selection"
        ModelType["TranscriptionOptions.model.model_type<br/>enum ModelType"]
    end
    
    subgraph "Backend Implementations"
        WhisperBackend["WHISPER<br/>Original OpenAI Whisper<br/>WhisperFileTranscriber"]
        FasterWhisperBackend["FASTER_WHISPER<br/>Optimized for Nvidia GPUs<br/>faster_whisper library"]
        WhisperCppBackend["WHISPER_CPP<br/>Cross-platform<br/>Vulkan/Metal/CPU"]
        HuggingFaceBackend["HUGGING_FACE<br/>1000+ languages<br/>MMS + PEFT models"]
        OpenAIAPIBackend["OPEN_AI_WHISPER_API<br/>Cloud-based<br/>OpenAIWhisperAPIFileTranscriber"]
    end
    
    subgraph "Hardware Optimizations"
        CUDA["CUDA 12<br/>Nvidia GPU acceleration"]
        Vulkan["Vulkan SDK<br/>Cross-platform GPU"]
        CoreML["CoreML<br/>Apple Silicon M-series"]
        Quantization["8-bit Quantization<br/>Reduced memory usage"]
    end
    
    ModelType --> WhisperBackend
    ModelType --> FasterWhisperBackend
    ModelType --> WhisperCppBackend
    ModelType --> HuggingFaceBackend
    ModelType --> OpenAIAPIBackend
    
    FasterWhisperBackend --> CUDA
    FasterWhisperBackend --> Quantization
    WhisperCppBackend --> Vulkan
    WhisperCppBackend --> CoreML
    HuggingFaceBackend --> Quantization
```

**Diagram: Transcription Backend Selection and Hardware Optimizations**

| Backend | Best For | GPU Support | Performance |
|---------|----------|-------------|-------------|
| **Whisper** | Compatibility, CPU-only systems | CUDA | Baseline |
| **Faster Whisper** | Nvidia GPUs, production use | CUDA, INT8 quantization | 4x faster |
| **Whisper.cpp** | Cross-platform, integrated GPUs | Vulkan, Metal, CPU | 2-3x faster |
| **HuggingFace** | 1000+ languages, fine-tuned models | CUDA, INT8 quantization | Variable |
| **OpenAI API** | No local compute, latest models | Cloud | Fast (network dependent) |

Sources: [docs/docs/index.md:26-29](), [buzz/locale/ca_ES/LC_MESSAGES/buzz.po:197-210](), [buzz/transcriber/local_whisper_cpp_server_transcriber.py:24-31]()

### Task Management

File transcription operates through a queue-based system. Task state is managed via status enums and signaled through the UI.

```mermaid
stateDiagram-v2
    [*] --> QUEUED: User imports file
    QUEUED --> DOWNLOADING: Model not cached
    DOWNLOADING --> IN_PROGRESS: Model ready
    QUEUED --> IN_PROGRESS: Model cached
    
    IN_PROGRESS --> COMPLETED: Success
    IN_PROGRESS --> FAILED: Error
    IN_PROGRESS --> CANCELED: User cancels
    
    COMPLETED --> [*]
    
    note right of QUEUED
        FileTranscriptionTask.Status.QUEUED
    end note
    
    note right of IN_PROGRESS
        FileTranscriptionTask.Status.IN_PROGRESS
    end note
    
    note right of COMPLETED
        FileTranscriptionTask.Status.COMPLETED
    end note
```

**Diagram: Task Lifecycle States**

Sources: [docs/docs/usage/1_file_import.md:11](), [buzz/transcriber/transcriber.py:13]()

### Export Formats

Transcripts can be exported in multiple formats suitable for different use cases:

| Format | Extension | Use Case | Word-Level Timing |
|--------|-----------|----------|-------------------|
| **Plain Text** | `.txt` | Simple text documents, notes | No |
| **SubRip** | `.srt` | Video subtitles, standard format | Yes |
| **WebVTT** | `.vtt` | Web video subtitles, HTML5 | Yes |
| **JSON** | `.json` | Programmatic access | Yes |

Sources: [docs/docs/usage/1_file_import.md:21-22](), [docs/docs/usage/5_transcription_viewer.md:25-28]()

### Pre-processing and Post-processing

Buzz offers advanced options to improve and refine transcriptions:

- **Speech Extraction**: Isolate vocals from background noise to improve accuracy [docs/docs/usage/1_file_import.md:23]().
- **Speaker Identification**: Label different speakers in the transcript [docs/docs/usage/5_speaker_identification.md:1-9]().
- **AI Translation**: Translate existing transcripts using OpenAI-compatible APIs [docs/docs/usage/3_translations.md:5-11]().
- **Subtitle Resizing**: Adjust segment boundaries and split based on punctuation or length [docs/docs/usage/4_edit_and_resize.md:7-13]().

Sources: [docs/docs/usage/1_file_import.md:23](), [docs/docs/usage/3_translations.md:5-11](), [docs/docs/usage/4_edit_and_resize.md:7-13](), [docs/docs/usage/5_speaker_identification.md:1-9]()

## Configuration and Customization

### Transcription Options

Each transcription task accepts a set of parameters:

| Option | Description |
|--------|-------------|
| `Task` | Transcribe or Translate to English [docs/docs/usage/2_live_recording.md:15](). |
| `Language` | Source language or "Detect Language" [docs/docs/usage/2_live_recording.md:16](). |
| `Initial Prompt` | Pass names or context to prevent misspellings [docs/docs/usage/1_file_import.md:16](). |
| `Word-Level Timings` | Generate a subtitle line for every word [docs/docs/usage/1_file_import.md:22](). |

### Environment Variables

Advanced users can control behavior through environment variables:
- `BUZZ_WHISPERCPP_N_THREADS`: Set CPU threads for Whisper.cpp [buzz/transcriber/local_whisper_cpp_server_transcriber.py:28]().
- `BUZZ_FORCE_CPU`: Disable GPU acceleration [buzz/transcriber/local_whisper_cpp_server_transcriber.py:62]().

## Keyboard Shortcuts

Buzz provides keyboard shortcuts for efficient navigation and control:

| Action | Shortcut (Win/Linux) | Shortcut (macOS) |
|--------|---------------------|-----------------|
| **Import File** | `Ctrl+O` | `Cmd+O` |
| **Play/Pause Audio** | `Ctrl+P` | `Cmd+P` |
| **Toggle Search** | `Ctrl+F` | `Cmd+F` |
| **Scroll to Current** | `Ctrl+G` | `Cmd+G` |
| **Toggle Playback Controls** | `Ctrl+Alt+P` | `Cmd+Alt+P` |

Sources: [docs/docs/usage/5_transcription_viewer.md:103-124]()

---

# Page: File Transcription

# File Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.run/pytest.run.xml](.run/pytest.run.xml)
- [buzz/transcriber/file_transcriber.py](buzz/transcriber/file_transcriber.py)
- [buzz/transcriber/openai_whisper_api_file_transcriber.py](buzz/transcriber/openai_whisper_api_file_transcriber.py)
- [buzz/whisper_audio.py](buzz/whisper_audio.py)
- [buzz/widgets/import_url_dialog.py](buzz/widgets/import_url_dialog.py)
- [buzz/widgets/preferences_dialog/folder_watch_preferences_widget.py](buzz/widgets/preferences_dialog/folder_watch_preferences_widget.py)
- [buzz/widgets/transcriber/advanced_settings_dialog.py](buzz/widgets/transcriber/advanced_settings_dialog.py)
- [buzz/widgets/transcriber/file_transcriber_widget.py](buzz/widgets/transcriber/file_transcriber_widget.py)
- [buzz/widgets/transcriber/file_transcription_form_widget.py](buzz/widgets/transcriber/file_transcription_form_widget.py)
- [buzz/widgets/transcriber/tasks_combo_box.py](buzz/widgets/transcriber/tasks_combo_box.py)
- [docs/docs/usage/1_file_import.md](docs/docs/usage/1_file_import.md)
- [docs/docs/usage/2_live_recording.md](docs/docs/usage/2_live_recording.md)
- [docs/docs/usage/3_translations.md](docs/docs/usage/3_translations.md)
- [docs/docs/usage/4_edit_and_resize.md](docs/docs/usage/4_edit_and_resize.md)
- [docs/docs/usage/5_speaker_identification.md](docs/docs/usage/5_speaker_identification.md)
- [tests/transcriber/whisper_file_transcriber_test.py](tests/transcriber/whisper_file_transcriber_test.py)
- [tests/widgets/file_transcriber_widget_test.py](tests/widgets/file_transcriber_widget_test.py)

</details>



File transcription in Buzz converts audio and video files into timestamped text transcriptions. This page documents how users import files or URLs, configure transcription options, and track task progress through completion.

For real-time transcription from microphone input, see [Live Recording](#4.2). For details about transcription engines and model selection, see [Transcription System](#3.2).

## Overview

The file transcription workflow supports:

- **Local files**: Audio and video in formats supported by FFmpeg (MP3, WAV, MP4, etc.) [buzz/whisper_audio.py:19-70]()
- **URL imports**: YouTube videos and other online media via `yt-dlp` [buzz/transcriber/file_transcriber.py:40-88]()
- **Batch processing**: Multiple files queued sequentially.
- **Progress tracking**: Real-time updates as transcription proceeds [buzz/transcriber/file_transcriber.py:29-30]().
- **Output formats**: TXT, SRT, and VTT subtitle files [buzz/transcriber/transcriber.py:20-21]().
- **Persistent storage**: Tasks and segments saved to SQLite database.

## File and URL Import

Users can import files through three methods:

1. **File Menu**: File → Import Media File opens `FileTranscriberWidget`.
2. **Toolbar Button**: "Import Media File" button (shortcut: Ctrl+O).
3. **Drag and Drop**: Dropping files onto the main window.

### Supported File Formats

The application accepts any file format that FFmpeg can decode. Common formats include:

| Category | Formats |
|----------|---------|
| Audio | MP3, WAV, FLAC, M4A, OGG, WMA, AAC |
| Video | MP4, AVI, MKV, MOV, WMV, FLV, WEBM |

Sources:
- [buzz/whisper_audio.py:19-70]()
- [buzz/transcriber/file_transcriber.py:90-119]()

### URL Import and Processing

When a URL is provided, `FileTranscriber` uses `yt-dlp` to extract metadata and download the best available audio stream. The audio is then converted to a 16kHz mono WAV file using FFmpeg before transcription begins.

```mermaid
graph TD
    User["User"] -->|"Enter URL"| ImportURLDialog["ImportURLDialog"]
    ImportURLDialog -->|"URL String"| FileTranscriberWidget["FileTranscriberWidget"]
    FileTranscriberWidget -->|"Run"| FileTranscriber["FileTranscriber.run()"]
    FileTranscriber -->|"extract_info"| YDLP_Info["YoutubeDL (Metadata)"]
    YDLP_Info -->|"download"| YDLP_Down["YoutubeDL (Download)"]
    YDLP_Down -->|"Raw Audio"| FFMPEG["FFmpeg (Resample to 16kHz)"]
    FFMPEG -->|"wav_file"| Transcribe["FileTranscriber.transcribe()"]
```

Sources:
- [buzz/transcriber/file_transcriber.py:40-122]()
- [buzz/whisper_audio.py:9-14]()

## Transcription Configuration

The `FileTranscriberWidget` provides configuration options before starting transcription. It uses `FileTranscriptionFormWidget` to collect user input and `AdvancedSettingsDialog` for specialized parameters.

### Configuration Data Structures

**TranscriptionOptions** [buzz/transcriber/transcriber.py:40-78]() contains model and language settings:
- `model`: `TranscriptionModel` (type and size).
- `task`: `Task.TRANSCRIBE` or `Task.TRANSLATE`.
- `language`: ISO code or `None` (auto-detect).
- `initial_prompt`: Context hint for the model.
- `word_level_timings`: Enable word-level timestamps.
- `extract_speech`: Separate speech from background noise using FFmpeg.
- `enable_llm_translation`: Use AI models (GPT-4o, etc.) for post-processing translation.

**FileTranscriptionOptions** [buzz/transcriber/transcriber.py:100-110]() contains file-specific settings:
- `file_paths`: List of local file paths.
- `url`: Remote media URL.
- `output_formats`: Set of `OutputFormat` (TXT, SRT, VTT).

Sources:
- [buzz/widgets/transcriber/file_transcriber_widget.py:60-75]()
- [buzz/widgets/transcriber/advanced_settings_dialog.py:30-114]()

## Task Lifecycle and Worker Implementation

Transcription is handled by specialized subclasses of `FileTranscriber`. For instance, `OpenAIWhisperAPIFileTranscriber` manages chunking files larger than 25MB to comply with API limits.

### Task Execution Flow

```mermaid
sequenceDiagram
    participant UI as FileTranscriberWidget
    participant FT as FileTranscriber (Base)
    participant API as OpenAIWhisperAPIFileTranscriber
    participant FF as FFmpeg/FFprobe
    
    UI->>FT: run()
    FT->>API: transcribe()
    API->>FF: Get duration & Convert to MP3
    API->>API: Split into chunks if > 25MB
    loop For each chunk
        API->>API: get_segments_for_file()
        API->>FT: progress.emit()
    end
    API-->>FT: Return List[Segment]
    FT->>FT: write_output() (SRT/VTT/TXT)
    FT->>UI: completed.emit(segments)
```

Sources:
- [buzz/transcriber/openai_whisper_api_file_transcriber.py:58-183]()
- [buzz/transcriber/file_transcriber.py:123-150]()

## Progress Tracking

Progress updates are emitted as signals:
- `progress(tuple)`: Current and total progress units (e.g., chunks or percentages) [buzz/transcriber/file_transcriber.py:29]().
- `download_progress(float)`: Percentage of media downloaded via `yt-dlp` [buzz/transcriber/file_transcriber.py:30]().
- `completed(list)`: Emitted when transcription finishes, passing a list of `Segment` objects [buzz/transcriber/file_transcriber.py:31]().

Sources:
- [buzz/transcriber/file_transcriber.py:169-171]()
- [buzz/transcriber/openai_whisper_api_file_transcriber.py:129-181]()

## Export Formats

The `write_output` function handles the serialization of `Segment` lists into files [buzz/transcriber/file_transcriber.py:182-195]().

### Supported Formats
- **TXT**: Plain text. Inserts double newlines for significant gaps if configured [buzz/transcriber/file_transcriber.py:196-198]().
- **SRT**: SubRip format with `00:00:00,000` timestamp syntax.
- **VTT**: WebVTT format for web players.

### Output Naming Convention
The system generates output paths using `get_output_file_path`, which considers the input filename, selected language, model, and task type [buzz/transcriber/transcriber.py:113-146]().

Sources:
- [buzz/transcriber/file_transcriber.py:135-149]()
- [tests/transcriber/whisper_file_transcriber_test.py:77-112]()

## Advanced Features

### AI Translation
Buzz supports post-transcription translation using LLMs. This requires an OpenAI-compatible API key. Users can provide "Instructions for AI" (e.g., "Translate from English to Spanish, maintain subtitle format") in the `AdvancedSettingsDialog` [buzz/widgets/transcriber/advanced_settings_dialog.py:103-114]().

### Word-Level Timings and Resizing
If `word_level_timings` is enabled, the transcription generates segments for individual words. Users can later use the "Resize" tool in the viewer to combine these into readable subtitles based on character limits or punctuation [docs/docs/usage/4_edit_and_resize.md:9-13]().

Sources:
- [buzz/widgets/transcriber/file_transcription_form_widget.py:43-49]()
- [docs/docs/usage/3_translations.md:5-13]()

---

# Page: Live Recording

# Live Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buzz/recording.py](buzz/recording.py)
- [buzz/transcriber/recording_transcriber.py](buzz/transcriber/recording_transcriber.py)
- [buzz/transcriber/whisper_file_transcriber.py](buzz/transcriber/whisper_file_transcriber.py)
- [buzz/transformers_whisper.py](buzz/transformers_whisper.py)
- [buzz/widgets/audio_meter_widget.py](buzz/widgets/audio_meter_widget.py)
- [buzz/widgets/recording_transcriber_widget.py](buzz/widgets/recording_transcriber_widget.py)
- [docs/docs/usage/1_file_import.md](docs/docs/usage/1_file_import.md)
- [docs/docs/usage/2_live_recording.md](docs/docs/usage/2_live_recording.md)
- [docs/docs/usage/3_translations.md](docs/docs/usage/3_translations.md)
- [docs/docs/usage/4_edit_and_resize.md](docs/docs/usage/4_edit_and_resize.md)
- [docs/docs/usage/5_speaker_identification.md](docs/docs/usage/5_speaker_identification.md)
- [patches/ctc_forced_aligner_windows_mutex.patch](patches/ctc_forced_aligner_windows_mutex.patch)
- [tests/mock_sounddevice.py](tests/mock_sounddevice.py)
- [tests/model_loader_test.py](tests/model_loader_test.py)
- [tests/widgets/recording_transcriber_widget_test.py](tests/widgets/recording_transcriber_widget_test.py)

</details>



The Live Recording feature in Buzz enables real-time transcription of audio from a microphone or system audio input. This system captures live audio, processes it through a speech recognition model in real-time, and provides various display and export options.

## Overview

Live Recording is implemented primarily through the `RecordingTranscriberWidget`, which coordinates audio capture, model execution, and UI updates. Key features include:

- **Real-time transcription** using multiple backends (Whisper, Faster Whisper, Whisper.cpp, HuggingFace, OpenAI API).
- **System audio capture** via virtual loopback drivers.
- **Three display modes**: `APPEND_BELOW`, `APPEND_ABOVE`, and `APPEND_AND_CORRECT`.
- **Live AI Translation**: Optional real-time translation using LLMs.
- **Presentation Window**: A dedicated, customizable window for displaying live text during events.
- **Continuous Export**: Real-time saving of transcripts to text files.

Sources: [buzz/widgets/recording_transcriber_widget.py:63-101](), [buzz/transcriber/recording_transcriber.py:37-44]()

## System Architecture

The architecture separates audio capture and model inference from the UI display logic.

### Main Components and Data Flow

```mermaid
graph TD
    RTW["RecordingTranscriberWidget"] -- "initializes" --> RT["RecordingTranscriber"]
    RTW -- "listens to" --> RAL["RecordingAmplitudeListener"]
    RT -- "starts" --> SD["sounddevice.InputStream"]
    
    subgraph "Audio Processing"
        SD -- "stream_callback" --> RT
        RT -- "transcribe()" --> Model["Whisper/Faster-Whisper/etc."]
    end

    subgraph "UI Update Loop"
        RT -- "transcription(str) signal" --> RTW
        RTW -- "on_next_transcription()" --> TBox["transcription_text_box"]
        RTW -- "update_transcripts()" --> PW["PresentationWindow"]
    end

    subgraph "Optional Features"
        RTW -- "enqueue" --> Trans["Translator (LLM)"]
        Trans -- "translation(str) signal" --> RTW
        RTW -- "write" --> Export["Export File (.txt)"]
    end
```

Sources: [buzz/widgets/recording_transcriber_widget.py:459-490](), [buzz/transcriber/recording_transcriber.py:162-168](), [buzz/recording.py:9-12]()

### Audio Capture and Inference
The `RecordingTranscriber` class manages the lifecycle of the audio stream. It uses `sounddevice.InputStream` with a `stream_callback` to collect audio samples into a buffer.

- **Sample Rate**: Defaults to 16,000 Hz as required by Whisper models [buzz/transcriber/recording_transcriber.py:45]().
- **Batching**: Inference is performed on batches of samples. The batch size is determined by the `transcription_step` (default 3.5s or 5s depending on mode) [buzz/transcriber/recording_transcriber.py:65-68]().
- **Silence Detection**: The `find_silence_cut_point` method identifies natural breaks in speech to prevent cutting words mid-sentence [buzz/transcriber/recording_transcriber.py:172-174]().

Sources: [buzz/transcriber/recording_transcriber.py:62-80](), [buzz/transcriber/recording_transcriber.py:162-180]()

## Recording Modes

Buzz offers three modes for handling how new transcription segments are integrated into the existing text.

| Mode | Enum Value | Implementation Detail |
| :--- | :--- | :--- |
| **Append Below** | `APPEND_BELOW` | New text is appended to the end of the text box with a separator [buzz/widgets/recording_transcriber_widget.py:664-673](). |
| **Append Above** | `APPEND_ABOVE` | New text is prepended to the start, useful for "teleprompter" style views [buzz/widgets/recording_transcriber_widget.py:675-688](). |
| **Append and Correct** | `APPEND_AND_CORRECT` | Uses overlapping audio windows to refine previous transcriptions as more context becomes available [buzz/widgets/recording_transcriber_widget.py:599-653](). |

### Append and Correct Logic
This mode is designed to improve accuracy by re-transcribing the most recent few seconds of audio.
1. `RecordingTranscriber` keeps a larger overlap of samples (1.5s) [buzz/transcriber/recording_transcriber.py:69]().
2. `RecordingTranscriberWidget.process_transcription_merge` compares the new transcription with the previous one.
3. It uses `find_common_part` to detect the overlap and replaces the "unconfirmed" text with the new, more accurate version [buzz/widgets/recording_transcriber_widget.py:631-653]().

Sources: [buzz/settings/recording_transcriber_mode.py:1-7](), [buzz/widgets/recording_transcriber_widget.py:599-653]()

## Presentation Window

The `PresentationWindow` is a simplified, high-visibility UI component designed for live events.

- **Customization**: Users can change font size, text color, and background color in real-time [buzz/widgets/recording_transcriber_widget.py:313-356]().
- **Themes**: Supports "Light", "Dark", and "Custom" themes [buzz/widgets/recording_transcriber_widget.py:321-331]().
- **Data Sync**: When `RecordingTranscriberWidget` receives a new transcript, it calls `PresentationWindow.update_transcripts()` to refresh the display [buzz/widgets/recording_transcriber_widget.py:693-697]().

Sources: [buzz/widgets/presentation_window.py:10-50](), [buzz/widgets/recording_transcriber_widget.py:289-311]()

## System Audio Capture

Buzz can capture audio playing from other applications (system audio) by using virtual audio devices.

- **macOS**: Uses `BlackHole` loopback driver. Users create a "Multi-Output Device" in Audio MIDI Setup [docs/docs/usage/2_live_recording.md:34-64]().
- **Windows**: Uses `VB-CABLE`. Users route application output to the "CABLE Input" [docs/docs/usage/2_live_recording.md:66-73]().
- **Implementation**: The `AudioDevicesComboBox` queries available devices using `sounddevice.query_devices()`. The selected device index is then passed to the `RecordingTranscriber` [buzz/widgets/audio_devices_combo_box.py:12-30](), [buzz/transcriber/recording_transcriber.py:164]().

Sources: [docs/docs/usage/2_live_recording.md:34-80](), [buzz/widgets/audio_devices_combo_box.py:12-40]()

## Live Export

If enabled in `Settings`, Buzz exports the live transcript to a file as it is generated.

- **File Naming**: Filenames are generated based on a template including the task, model, and timestamp [buzz/widgets/recording_transcriber_widget.py:380-404]().
- **Export Logic**: 
    - In `APPEND_BELOW`, it appends to the file.
    - In `APPEND_ABOVE`, it reads the whole file and prepends.
    - In `APPEND_AND_CORRECT`, it overwrites the file with the current merged state to ensure corrections are reflected [buzz/widgets/recording_transcriber_widget.py:671-688]().

Sources: [buzz/widgets/recording_transcriber_widget.py:380-404](), [buzz/widgets/recording_transcriber_widget.py:664-691]()

## Real-time Translation

Buzz supports translating live recordings using OpenAI-compatible LLM APIs.

1. **Configuration**: Users enable "Enable AI Translation" and provide a prompt (e.g., "Translate to Spanish") [buzz/widgets/recording_transcriber_widget.py:142-151]().
2. **Execution**: The `Translator` class (running in a separate thread) receives transcription segments via a queue.
3. **OpenAI API**: It sends the segment to the configured LLM endpoint and emits a `translation` signal when the response arrives [buzz/widgets/recording_transcriber_widget.py:702-710]().

Sources: [buzz/widgets/recording_transcriber_widget.py:142-151](), [buzz/widgets/recording_transcriber_widget.py:702-710](), [docs/docs/usage/3_translations.md:5-17]()

---

# Page: Transcription Viewer and Editor

# Transcription Viewer and Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buzz/file_transcriber_queue_worker.py](buzz/file_transcriber_queue_worker.py)
- [buzz/settings/shortcut.py](buzz/settings/shortcut.py)
- [buzz/translator.py](buzz/translator.py)
- [buzz/widgets/audio_player.py](buzz/widgets/audio_player.py)
- [buzz/widgets/icon.py](buzz/widgets/icon.py)
- [buzz/widgets/transcription_viewer/speaker_identification_widget.py](buzz/widgets/transcription_viewer/speaker_identification_widget.py)
- [buzz/widgets/transcription_viewer/transcription_resizer_widget.py](buzz/widgets/transcription_viewer/transcription_resizer_widget.py)
- [buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py](buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py)
- [buzz/widgets/transcription_viewer/transcription_viewer_widget.py](buzz/widgets/transcription_viewer/transcription_viewer_widget.py)
- [buzz/widgets/video_player.py](buzz/widgets/video_player.py)
- [docs/docs/usage/1_file_import.md](docs/docs/usage/1_file_import.md)
- [docs/docs/usage/2_live_recording.md](docs/docs/usage/2_live_recording.md)
- [docs/docs/usage/3_translations.md](docs/docs/usage/3_translations.md)
- [docs/docs/usage/4_edit_and_resize.md](docs/docs/usage/4_edit_and_resize.md)
- [docs/docs/usage/5_speaker_identification.md](docs/docs/usage/5_speaker_identification.md)
- [tests/transcriber/file_transcriber_queue_worker_test.py](tests/transcriber/file_transcriber_queue_worker_test.py)
- [tests/translator_test.py](tests/translator_test.py)
- [tests/widgets/audio_player_test.py](tests/widgets/audio_player_test.py)
- [tests/widgets/export_transcription_menu_test.py](tests/widgets/export_transcription_menu_test.py)
- [tests/widgets/hugging_face_search_line_edit_test.py](tests/widgets/hugging_face_search_line_edit_test.py)
- [tests/widgets/shortcuts_editor_widget_test.py](tests/widgets/shortcuts_editor_widget_test.py)
- [tests/widgets/speaker_identification_widget_test.py](tests/widgets/speaker_identification_widget_test.py)
- [tests/widgets/transcription_viewer/transcription_segments_editor_widget_test.py](tests/widgets/transcription_viewer/transcription_segments_editor_widget_test.py)
- [tests/widgets/transcription_viewer/transcription_viewer_widget_additional_test.py](tests/widgets/transcription_viewer/transcription_viewer_widget_additional_test.py)
- [tests/widgets/transcription_viewer_test.py](tests/widgets/transcription_viewer_test.py)
- [tests/widgets/video_player_test.py](tests/widgets/video_player_test.py)

</details>



## Purpose and Scope

The Transcription Viewer and Editor provides a comprehensive interface for viewing, editing, and manipulating completed transcriptions. It displays transcription segments in an editable table, synchronizes them with media playback, and offers tools for exporting, translating, resizing, and identifying speakers. This document covers the `TranscriptionViewerWidget` and related components that enable post-transcription editing workflows.

For information about the initial transcription process, see [File Transcription](4.1). For live transcription features, see [Live Recording](4.2).

---

## Architecture Overview

The transcription viewer is implemented as `TranscriptionViewerWidget` in [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:73-73](). It coordinates multiple sub-widgets to provide a unified editing experience.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "TranscriptionViewerWidget"
        MainWidget["TranscriptionViewerWidget<br/>(QWidget)"]
        Toolbar["ToolBar<br/>View mode, Export, Translate<br/>Resize, Speaker ID, Find"]
        
        subgraph "Content Area"
            SearchFrame["Search Frame<br/>QLineEdit + Navigation"]
            Splitter["QSplitter<br/>(Vertical)"]
            SegmentEditor["TranscriptionSegmentsEditorWidget<br/>Editable table of segments"]
            MediaStack["QStackedWidget"]
            AudioPlayer["AudioPlayer<br/>(Audio files)"]
            VideoPlayer["VideoPlayer<br/>(Video files)"]
            LoopControls["Loop Controls Frame<br/>Speed, Loop, Follow Audio"]
            TextDisplay["TextDisplayBox<br/>(Plain text view)"]
        end
        
        subgraph "Logic & Dialogs"
            ExportMenu["ExportTranscriptionMenu"]
            TranslatorThread["Translator<br/>(QThread)"]
            ResizerDialog["TranscriptionResizerWidget"]
            SpeakerDialog["SpeakerIdentificationWidget"]
        end
    end
    
    subgraph "Data Layer"
        TranscriptionService["TranscriptionService<br/>DAO Wrapper"]
        Database["SQLite Database<br/>Transcription + Segments"]
    end
    
    MainWidget --> Toolbar
    MainWidget --> Splitter
    Splitter --> SegmentEditor
    Splitter --> MediaStack
    MediaStack --> AudioPlayer
    MediaStack --> VideoPlayer
    MainWidget --> LoopControls
    MainWidget --> TextDisplay
    
    MainWidget --> ExportMenu
    MainWidget --> TranslatorThread
    MainWidget --> ResizerDialog
    MainWidget --> SpeakerDialog
    
    SegmentEditor --> TranscriptionService
    ResizerDialog --> TranscriptionService
    SpeakerDialog --> TranscriptionService
    TranscriptionService --> Database
```

**Sources:** [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:73-383]()

---

## Component Structure

### Core Widget Initialization

The `TranscriptionViewerWidget` constructor initializes all components and establishes signal connections:

| Component | Type | Purpose |
|-----------|------|---------|
| `table_widget` | `TranscriptionSegmentsEditorWidget` | Editable table displaying segments with timestamps and text [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:162-167]() |
| `text_display_box` | `TextDisplayBox` | Plain text view of the entire transcription [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:172-172]() |
| `audio_player` | `AudioPlayer` | Audio playback with timeline scrubbing [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:177-177]() |
| `video_player` | `VideoPlayer` | Video playback (created only if source is video) [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:186-187]() |
| `media_player_stack` | `QStackedWidget` | Switches between audio and video players [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:181-182]() |
| `translator` | `Translator` | Handles AI-powered translation in background thread [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:150-160]() |

**Sources:** [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:78-191]()

---

## View Modes

The viewer supports three distinct view modes via `TranscriptionViewModeToolButton` [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:62-65]():

| View Mode | Visibility |
|-----------|-----------|
| `ViewMode.TIMESTAMPS` | Shows `table_widget` and `media_player_stack`, hides `text_display_box`. |
| `ViewMode.TEXT` | Shows `text_display_box` with original text, hides table and media player. |
| `ViewMode.TRANSLATION` | Shows `text_display_box` with translations, hides table and media player. |

View mode changes are handled in `on_view_mode_changed()` [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:1064-1102]().

**Sources:** [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:103-104](), [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:1064-1102]()

---

## Media Playback Integration

### Dual Player Architecture

The viewer uses a software-based approach for video to avoid GPU artifacts and `sounddevice` for high-quality audio playback.

- **AudioPlayer**: Uses `AudioFilePlayer` (based on `sounddevice`) with a `QMediaPlayer` fallback for UI state synchronization [buzz/widgets/audio_player.py:31-54]().
- **VideoPlayer**: Uses `FfmpegVideoPlayer` for software decoding and `AudioFilePlayer` for audio sync [buzz/widgets/video_player.py:29-45]().

### Position Synchronization

Both players emit `position_ms_changed` signals. In `TranscriptionViewerWidget`, this is connected to `on_audio_player_position_ms_changed()` [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:1104-1132](), which:
1. Highlights the current segment in the `table_widget`.
2. Auto-scrolls the table if "Follow Audio" is enabled.
3. Manages segment looping if `segment_looping_enabled` is True.

**Sources:** [buzz/widgets/audio_player.py:15-16](), [buzz/widgets/video_player.py:17-18](), [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:1104-1132]()

---

## Segment Editing

### Editable Table Widget

`TranscriptionSegmentsEditorWidget` [buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py:19-23]() uses a `QSqlTableModel` to interact directly with the SQLite database.

- **Timestamp Editing**: Handled by `TimeStampEditorDelegate` [buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py:123-123](). It includes overlap prevention: if a user increases a start time past the previous segment's end, the previous segment is automatically adjusted [buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py:168-174]().
- **Keyboard Adjustments**: `TimeStampLineEdit` allows using `+` and `-` keys to shift timestamps by 500ms increments [buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py:94-102]().

**Sources:** [buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py:72-198]()

---

## Speaker Identification

Speaker identification uses `whisper-diarization` and `MSDD` (Multi-scale Diarization Decoder) models to label different speakers.

### Data Flow for Diarization

```mermaid
sequenceDiagram
    participant UI as "SpeakerIdentificationWidget"
    participant Worker as "IdentificationWorker"
    participant Diarizer as "MSDDDiarizer"
    participant DB as "TranscriptionService"

    UI->>Worker: run()
    Worker->>Worker: 1/8 Collecting transcripts
    Worker->>Worker: 3/8 Loading alignment model
    Worker->>Diarizer: Diarize audio
    Diarizer-->>Worker: Speaker timestamps
    Worker->>Worker: 7/8 Mapping speakers to sentences
    Worker-->>UI: finished(list of segments)
    UI->>DB: update_transcription_segments()
```

The worker [buzz/widgets/transcription_viewer/speaker_identification_widget.py:108-108]() processes items in batches [buzz/widgets/transcription_viewer/speaker_identification_widget.py:50-88]() to prevent memory overflow. It requires external libraries like `ctc_forced_aligner` and `deepmultilingualpunctuation` [buzz/widgets/transcription_viewer/speaker_identification_widget.py:154-170]().

**Sources:** [buzz/widgets/transcription_viewer/speaker_identification_widget.py:108-250]()

---

## Resize and Merge Operations

The `TranscriptionResizerWidget` [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:135-135]() provides tools to modify segment boundaries post-transcription.

### Resize vs. Merge Logic

| Feature | Logic Entity | Description |
|---------|--------------|-------------|
| **Extend Endings** | `on_extend_button_clicked` | Adds a fixed duration (default 0.2s) to all segment ends, capped by the next segment's start [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:348-385](). |
| **Resize** | `srt_equalizer` | Splits segments based on a target character count [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:304-347](). |
| **Merge** | `stable_whisper` | Regroups word-level segments based on gap thresholds or punctuation [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:386-439](). |

The `TranscriptionWorker` [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:42-42]() handles the `stable_whisper` regrouping in a separate thread [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:95-132]().

**Sources:** [buzz/widgets/transcription_viewer/transcription_resizer_widget.py:42-439]()

---

## Translation Integration

Buzz supports AI-powered translation via the `Translator` class [buzz/translator.py]().

- **AI Translation**: Uses OpenAI-compatible APIs to translate segments. It can be triggered via the "Translate" button in the viewer [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:285-293]().
- **Background Processing**: The `Translator` is moved to a `QThread` [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:155-160]() to avoid freezing the UI during network requests.
- **Persistence**: Translated text is stored in the `translation` column of the `transcription_segment` table [buzz/widgets/transcription_viewer/transcription_segments_editor_widget.py:30-30]().

**Sources:** [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:150-160](), [buzz/widgets/transcription_viewer/transcription_viewer_widget.py:285-293]()

---

## Keyboard Shortcuts

The viewer utilizes the `Shortcuts` system for rapid editing:

| Action | Default Shortcut |
|--------|------------------|
| Play/Pause Audio | `Ctrl+P` |
| Replay Current Segment | `Ctrl+Shift+P` |
| Search Transcript | `Ctrl+F` |
| Go to Next Result | `Ctrl+Return` |
| Decrease Segment Start | `Ctrl+Left` |
| Increase Segment Start | `Ctrl+Right` |
| Decrease Segment End | `Ctrl+Shift+Left` |
| Increase Segment End | `Ctrl+Shift+Right` |

**Sources:** [tests/widgets/shortcuts_editor_widget_test.py:34-55]()

---

# Page: Settings and Preferences

# Settings and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [buzz/db/db.py](buzz/db/db.py)
- [buzz/store/keyring_store.py](buzz/store/keyring_store.py)
- [buzz/transcriber/transcriber.py](buzz/transcriber/transcriber.py)
- [buzz/transcriber/whisper_cpp.py](buzz/transcriber/whisper_cpp.py)
- [buzz/widgets/menu_bar.py](buzz/widgets/menu_bar.py)
- [buzz/widgets/model_download_progress_dialog.py](buzz/widgets/model_download_progress_dialog.py)
- [buzz/widgets/preferences_dialog/general_preferences_widget.py](buzz/widgets/preferences_dialog/general_preferences_widget.py)
- [buzz/widgets/preferences_dialog/models_preferences_widget.py](buzz/widgets/preferences_dialog/models_preferences_widget.py)
- [buzz/widgets/preferences_dialog/shortcuts_editor_preferences_widget.py](buzz/widgets/preferences_dialog/shortcuts_editor_preferences_widget.py)
- [buzz/widgets/transcriber/advanced_settings_button.py](buzz/widgets/transcriber/advanced_settings_button.py)
- [buzz/widgets/transcriber/hugging_face_search_line_edit.py](buzz/widgets/transcriber/hugging_face_search_line_edit.py)
- [buzz/widgets/transcriber/languages_combo_box.py](buzz/widgets/transcriber/languages_combo_box.py)
- [buzz/widgets/transcriber/transcription_options_group_box.py](buzz/widgets/transcriber/transcription_options_group_box.py)
- [buzz/widgets/transcription_task_folder_watcher.py](buzz/widgets/transcription_task_folder_watcher.py)
- [docs/docs/preferences.md](docs/docs/preferences.md)
- [tests/transcriber/whisper_cpp_test.py](tests/transcriber/whisper_cpp_test.py)
- [tests/widgets/menu_bar_test.py](tests/widgets/menu_bar_test.py)
- [tests/widgets/model_download_progress_dialog.py](tests/widgets/model_download_progress_dialog.py)
- [tests/widgets/transcription_task_folder_watcher_test.py](tests/widgets/transcription_task_folder_watcher_test.py)

</details>



This page documents the settings and preferences system in Buzz, covering configuration options, implementation details, and advanced environment variables.

## Accessing Preferences

The Preferences dialog is managed by the `PreferencesDialog` class [buzz/widgets/preferences_dialog/preferences_dialog.py](). It can be accessed via:
1. **Menu Bar**: `Help` -> `Preferences...` [buzz/widgets/menu_bar.py:73]()
2. **Keyboard Shortcut**: `Ctrl+,` (Windows/Linux) or `Cmd+,` (macOS) [docs/docs/preferences.md:6]()

The dialog is composed of several specialized widgets: `GeneralPreferencesWidget`, `ModelsPreferencesWidget`, `ShortcutsEditorPreferencesWidget`, and `FolderWatchPreferencesWidget`.

```mermaid
flowchart TD
    subgraph "UI Space"
        MB["MenuBar"] -- "on_preferences_action_triggered" --> PD["PreferencesDialog"]
        PD --> GPW["GeneralPreferencesWidget"]
        PD --> MPW["ModelsPreferencesWidget"]
        PD --> SPW["ShortcutsEditorPreferencesWidget"]
        PD --> FPW["FolderWatchPreferencesWidget"]
    end

    subgraph "Code Entity Space"
        PD -- "uses" --> S["Settings Class"]
        GPW -- "get_password" --> KS["KeyringStore"]
        FPW -- "updates" --> FWP["FolderWatchPreferences Model"]
    end

    S -- "persists to" --> INI["QSettings (.ini/Registry)"]
    KS -- "secures" --> OSK["OS Keyring (OpenAI Key)"]
```
Sources: [buzz/widgets/menu_bar.py:79-90](), [buzz/widgets/preferences_dialog/preferences_dialog.py:23-45]()

## General Preferences

### OpenAI API Integration
Buzz supports both the official OpenAI API and compatible alternatives (e.g., self-hosted Whisper servers). 
- **API Key**: Stored securely using the system keyring via `KeyringStore` [buzz/store/keyring_store.py]().
- **Base URL**: Configurable via `Settings.Key.CUSTOM_OPENAI_BASE_URL` [buzz/widgets/preferences_dialog/general_preferences_widget.py:117](). Defaults to `https://api.openai.com/v1/`.
- **Model**: Default is `whisper-1`, but can be overridden [buzz/widgets/preferences_dialog/general_preferences_widget.py:130]().

### Export File Naming
Users can define a template for default export filenames. The `get_output_file_path` function [buzz/transcriber/transcriber.py:227]() processes these templates.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `{{ input_file_name }}` | Base name of source file | `os.path.basename` |
| `{{ task }}` | `transcribe` or `translate` | `Task` Enum |
| `{{ language }}` | ISO language code | `TranscriptionOptions` |
| `{{ model_type }}` | Backend engine name | `ModelType` |
| `{{ date_time }}` | Timestamp (`%d-%b-%Y %H-%M-%S`) | `datetime.now()` |

Sources: [buzz/widgets/preferences_dialog/general_preferences_widget.py:101-148](), [buzz/transcriber/transcriber.py:236-255]()

### Live Recording Settings
- **Export Enabled**: Saves real-time transcripts to a text file for OBS integration [docs/docs/preferences.md:35]().
- **Transcription Mode**: Controlled by `RecordingTranscriberMode` [buzz/settings/recording_transcriber_mode.py]().
    - `APPEND_BELOW`: New text at bottom.
    - `APPEND_ABOVE`: New text at top.
    - `APPEND_AND_CORRECT`: Real-time error correction of previous segments.

Sources: [buzz/widgets/preferences_dialog/general_preferences_widget.py:150-180](), [docs/docs/preferences.md:41-53]()

## Model Management

The `ModelsPreferencesWidget` [buzz/widgets/preferences_dialog/models_preferences_widget.py:34]() handles the lifecycle of local models.

### Custom Models
- **Whisper.cpp**: Supports custom `.bin` files via URL [buzz/widgets/preferences_dialog/models_preferences_widget.py:180]().
- **Faster Whisper**: Supports Hugging Face model IDs [buzz/widgets/preferences_dialog/models_preferences_widget.py:171](). Implementation uses `HuggingFaceSearchLineEdit` [buzz/widgets/transcriber/hugging_face_search_line_edit.py]() to query the HF API.

### Storage and Cleanup
- **Show File Location**: Opens the directory defined by `BUZZ_MODEL_ROOT` or platform defaults [buzz/widgets/preferences_dialog/models_preferences_widget.py:117]().
- **Delete**: Removes model files from local storage [buzz/widgets/preferences_dialog/models_preferences_widget.py:125]().

Sources: [buzz/widgets/preferences_dialog/models_preferences_widget.py:146-185](), [buzz/widgets/transcriber/hugging_face_search_line_edit.py:82-95]()

## Folder Watch

The `TranscriptionTaskFolderWatcher` [buzz/widgets/transcription_task_folder_watcher.py:21]() monitors directories for new media files and automatically triggers transcription.

- **Implementation**: Uses `QFileSystemWatcher` to track directory changes [buzz/widgets/transcription_task_folder_watcher.py:36]().
- **Recursive Watching**: Uses `os.walk` to add all subdirectories to the watcher [buzz/widgets/transcription_task_folder_watcher.py:44]().
- **Filtering**: Ignores hidden files, non-media extensions, and temporary conversion files [buzz/widgets/transcription_task_folder_watcher.py:70-77]().
- **Data Flow**:
    1. File detected in watched folder.
    2. `FolderWatchPreferences` converted to `TranscriptionOptions`.
    3. `FileTranscriptionTask` emitted via `task_found` signal.

Sources: [buzz/widgets/transcription_task_folder_watcher.py:21-116](), [tests/widgets/transcription_task_folder_watcher_test.py:33-55]()

## Advanced Configuration (Environment Variables)

Advanced settings are injected into the application environment. These are often used to override hardware behavior or debug performance.

| Variable | Impact | Code Reference |
| :--- | :--- | :--- |
| `BUZZ_WHISPERCPP_N_THREADS` | Thread count for `whisper-cli` | [buzz/transcriber/whisper_cpp.py:108]() |
| `BUZZ_FORCE_CPU` | Disables GPU/Vulkan/CoreML | [buzz/transcriber/whisper_cpp.py:122]() |
| `BUZZ_MODEL_ROOT` | Custom path for model storage | [docs/docs/preferences.md:103]() |
| `BUZZ_REDUCE_GPU_MEMORY` | Enables 8-bit quantization | [docs/docs/preferences.md:112]() |
| `BUZZ_DISABLE_TELEMETRY` | Opt-out of usage stats | [docs/docs/preferences.md:116]() |

```mermaid
graph LR
    subgraph "Process Environment"
        EV["Env Vars"]
    end

    subgraph "WhisperCpp Implementation"
        WCPP["WhisperCpp.transcribe"]
        CLI["whisper-cli"]
    end

    EV -- "BUZZ_WHISPERCPP_N_THREADS" --> WCPP
    EV -- "BUZZ_FORCE_CPU" --> WCPP
    WCPP -- "--threads X" --> CLI
    WCPP -- "--no-gpu" --> CLI
```
Sources: [buzz/transcriber/whisper_cpp.py:108-124](), [docs/docs/preferences.md:91-118]()

## Implementation Details

### Settings Persistence
The `Settings` class [buzz/settings/settings.py]() abstracts `QSettings`.
- **UI Locale**: Stored under `Settings.Key.UI_LOCALE`. Changes require a restart [buzz/widgets/preferences_dialog/general_preferences_widget.py:87]().
- **Database**: The application DB path is managed in `buzz/db/db.py` [buzz/db/db.py:17](), typically stored in the user data directory.

### Security
Sensitive data like `OPENAI_API_KEY` is never stored in the cleartext `.ini` or Registry. It is handled by `KeyringStore` which interfaces with:
- Windows Credential Manager
- macOS Keychain
- Linux Secret Service (dbus)

Sources: [buzz/db/db.py:16-19](), [buzz/widgets/preferences_dialog/general_preferences_widget.py:62-78](), [buzz/store/keyring_store.py:7]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [Buzz.spec](Buzz.spec)
- [Makefile](Makefile)
- [buzz/__version__.py](buzz/__version__.py)
- [main.py](main.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the build system and distribution strategy for Buzz. It covers how the application is compiled from source, bundled into standalone executables, and deployed via CI/CD. Buzz employs a hybrid build approach to manage its Python core and high-performance C++ transcription backends.

## Overview

Buzz's build system is designed to produce high-performance binaries while maintaining a cross-platform Python codebase. The process involves compiling native whisper.cpp libraries with hardware acceleration (CUDA, Vulkan, CoreML), bundling them with a Python runtime via PyInstaller, and creating platform-specific installers.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Source Space"
        [main.py] --> [buzz/buzz.py]
        [pyproject.toml]
        [whisper.cpp/]
        [Buzz.spec]
    end

    subgraph "Build Phase"
        [uv] -- "syncs" --> Deps["Python Dependencies"]
        [cmake] -- "compiles" --> [buzz/whisper_cpp/]
        [polib] -- "compiles" --> [buzz/locale/]
    end

    subgraph "Bundling Phase"
        [pyinstaller] -- "uses" --> [Buzz.spec]
        [Buzz.spec] -- "collects" --> [main.py]
        [Buzz.spec] -- "collects" --> [buzz/whisper_cpp/]
        [Buzz.spec] -- "collects" --> Deps
    end

    subgraph "Packaging Phase"
        [PyInstaller Output] --> [installer.iss] -- "Windows" --> WinExe["Buzz-x.x.x.exe"]
        [PyInstaller Output] -- "macOS" --> [create-dmg] --> MacDMG["Buzz-x.x.x.dmg"]
        [PyInstaller Output] -- "Linux" --> [fpm] --> AppImage["Buzz.AppImage"]
    end
```
Sources: [pyproject.toml:1-115](), [Makefile:1-114](), [Buzz.spec:1-162](), [main.py:1-4]()

## Dependencies Management

Buzz uses the `uv` package manager to manage Python dependencies and environment isolation. The `pyproject.toml` file defines complex version pinning and platform-specific markers to ensure compatibility with various hardware accelerators like NVIDIA GPUs (CUDA 12.9) and Apple Silicon (CoreML).

For details, see [Dependencies Management](#5.1).

| Component | Role | Source |
|-----------|------|--------|
| `uv` | Fast dependency resolution and lockfile management | [pyproject.toml:117-154]() |
| `torch` | Deep learning backend, pinned for CUDA/CPU compatibility | [pyproject.toml:36-46]() |
| `whisper.cpp` | Native C++ port of Whisper, included as a submodule | [Makefile:60-113]() |

Sources: [pyproject.toml:1-154](), [Makefile:43-48]()

## Build System

The build system is orchestrated via a `Makefile` that handles everything from compiling C++ code to generating translation binaries. The final bundling is performed by `pyinstaller` using a detailed `Buzz.spec` configuration that ensures all native libraries (like `libwhisper.so` or `ffmpeg`) are correctly mapped into the application bundle.

For details, see [Build System](#5.2).

```mermaid
flowchart LR
    subgraph "Native Compilation (Makefile)"
        direction TB
        C1["cmake -DGGML_VULKAN=1"] --> WinLinux["Windows/Linux Vulkan Binaries"]
        C2["cmake -DWHISPER_COREML=1"] --> MacARM["macOS ARM CoreML Binaries"]
    end

    subgraph "PyInstaller Bundling (Buzz.spec)"
        direction TB
        B1["Analysis class"] -- "collects" --> B2["Binaries & Datas"]
        B2 -- "includes" --> B3["buzz/whisper_cpp/*"]
        B2 -- "includes" --> B4["ffmpeg/ffprobe"]
    end

    WinLinux --> B3
    MacARM --> B3
```
Sources: [Makefile:60-113](), [Buzz.spec:103-132](), [Buzz.spec:84-96]()

## CI/CD Pipeline

Buzz utilizes GitHub Actions to automate testing and building across a matrix of five platforms: Windows, macOS (Intel & ARM), and Ubuntu. The pipeline handles complex environment setups, including installing the Vulkan SDK and specific Xcode versions, before running the `Makefile` targets to produce release artifacts.

For details, see [CI/CD Pipeline](#5.3).

- **Triggers**: Pushes to `main` and version tags (`*`). [ .github/workflows/ci.yml:2-8]()
- **Matrix Strategy**: Covers `macos-15-intel`, `macos-latest`, `windows-latest`, and `ubuntu-latest`. [ .github/workflows/ci.yml:104-109]()
- **Hardware Support**: Explicit steps to install Vulkan SDK for Linux/Windows builds. [ .github/workflows/ci.yml:127-133]()

Sources: [.github/workflows/ci.yml:1-216]()

## Distribution Packages

Buzz is distributed through four primary channels to reach users on different platforms. Each channel has a specific build process defined in the `Makefile` or CI workflows.

For details, see [Distribution Packages](#5.4).

| Channel | Format | Build Tool | Target |
|---------|--------|------------|--------|
| **macOS** | DMG | `create-dmg` | `make dmg_mac` [Makefile:119-134]() |
| **Windows** | EXE | `Inno Setup (iscc)` | `make bundle_windows` [Makefile:8-12]() |
| **Linux** | AppImage/Snap | `fpm` / `build-appimage.sh` | `make bundle_appimage` [Makefile:18-19]() |
| **Python** | Wheel | `hatchling` | `pyproject.toml` [pyproject.toml:183-185]() |

Sources: [Makefile:1-158](), [pyproject.toml:169-185](), [.github/workflows/ci.yml:202-205]()

---

# Page: Dependencies Management

# Dependencies Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buzz/__version__.py](buzz/__version__.py)
- [hatch_build.py](hatch_build.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the dependency management approach in Buzz, explaining how Python and native dependencies are organized, managed, and packaged. This covers both development-time dependencies and how they're bundled for distribution.

## Overview

Buzz has transitioned from Poetry to **uv** as its primary dependency manager to handle the complex requirements of cross-platform machine learning libraries. The project structure uses a `pyproject.toml` file to define dependencies, platform-specific markers for hardware acceleration (CUDA, CoreML), and a custom build hook via **Hatchling** to compile native components.

Sources: [pyproject.toml:1-11]()

## uv and pyproject.toml Structure

The project uses `uv` for high-performance dependency resolution and virtual environment management. The configuration in `pyproject.toml` is divided into functional blocks:

```mermaid
flowchart TD
    pyproject["pyproject.toml"] --> project["[project]
    Main Metadata & Runtime Deps"]
    pyproject --> uv["[tool.uv]
    Index & Override Logic"]
    pyproject --> groups["[dependency-groups]
    dev & build"]
    pyproject --> hatch["[tool.hatch]
    Build Targets & Hooks"]
    
    project --> markers["Platform Markers
    (sys_platform, platform_machine)"]
    uv --> sources["[tool.uv.sources]
    Custom WHL Indexes"]
    hatch --> customHook["hatch_build.py
    Native Compilation"]
```

### Dependency Groups
Buzz organizes its dependencies into three primary categories:

1.  **Main Dependencies**: Runtime requirements including `PyQt6` for the GUI, `faster-whisper` for inference, and `torch` for backend processing [pyproject.toml:11-88]().
2.  **Dev Group**: Tools for testing and quality, such as `pytest`, `ruff`, and `pyinstaller` [pyproject.toml:95-111]().
3.  **Build Group**: Requirements for the build-time environment, specifically `cmake` and `polib` [pyproject.toml:112-115]().

Sources: [pyproject.toml:11-115]()

## Platform-Specific Dependencies

Buzz implements a sophisticated version pinning strategy to support various hardware acceleration backends across Windows, macOS, and Linux.

### Hardware Acceleration Strategy
The application uses environment markers to select the correct binary versions at install time:

| Platform | Architecture | Backend | Specific Pinning |
| :--- | :--- | :--- | :--- |
| **Windows/Linux** | x86_64 | CUDA 12.9 | `torch==2.8.0`, `nvidia-cudnn-cu12>=9` [pyproject.toml:44-48]() |
| **macOS** | arm64 | CoreML/MPS | `torch==2.8.0`, `ctranslate2>=4.6.2` [pyproject.toml:40-42]() |
| **macOS** | x86_64 | CPU (Intel) | `torch==2.2.2`, `ctranslate2==4.3.1` [pyproject.toml:36-38]() |

### Dependency Overrides
To ensure compatibility with specific CUDA versions (like 12.9) that some upstream packages (like `nemo-toolkit`) might not yet support, Buzz uses `uv` overrides to force specific versions of low-level libraries like `bitsandbytes`.

Sources: [pyproject.toml:30-50](), [pyproject.toml:124-130]()

## Index Management

Buzz utilizes multiple package indexes to fetch optimized binaries that are not available on standard PyPI:

*   **PyPI**: Default index for standard packages [pyproject.toml:151-154]().
*   **pytorch-cu129**: Specifically for CUDA 12.9 enabled PyTorch wheels [pyproject.toml:147-149]().
*   **nvidia**: For specialized NVIDIA libraries [pyproject.toml:142-145]().

The `tool.uv.sources` section maps specific packages to these indexes based on platform markers [pyproject.toml:132-140]().

## Native Dependencies Management

Buzz relies on native C++ components for high-performance audio processing. These are managed through a custom Hatch build hook defined in `hatch_build.py`.

### The Hatchling Build Flow
When a build is triggered, the `CustomBuildHook` class executes native compilation before the Python wheel is assembled.

```mermaid
sequenceDiagram
    participant H as Hatchling
    participant CB as CustomBuildHook (hatch_build.py)
    participant M as Makefile
    participant S as setup.py (ctc_aligner)

    H->>CB: initialize()
    CB->>M: make buzz/whisper_cpp
    M-->>CB: Compiled whisper.cpp binaries
    CB->>M: make translation_mo
    M-->>CB: Compiled .mo files
    CB->>S: build_ext --inplace
    S-->>CB: ctc_forced_aligner C++ extension
    CB->>H: Update build_data (force_include)
```

Key native components include:
*   **whisper.cpp**: Compiled via `make buzz/whisper_cpp` [hatch_build.py:57-63]().
*   **ctc_forced_aligner**: A C++ extension built using `setup.py build_ext` [hatch_build.py:121-127]().
*   **Localization**: Gettext `.mo` files compiled from `.po` sources [hatch_build.py:70-76]().

Sources: [hatch_build.py:10-131](), [pyproject.toml:181-185]()

## Versioning Strategy

The application version is maintained in three synchronized locations to ensure consistency across the UI, the package metadata, and the build system:
1.  `pyproject.toml`: `version = "1.4.5"` [pyproject.toml:4]()
2.  `buzz/__version__.py`: `VERSION = "1.4.5"` [buzz/__version__.py:1]()
3.  `Makefile`: (Referenced in pyproject comments) [pyproject.toml:3]()

## Packaging and Inclusion

The `pyproject.toml` file explicitly defines which non-Python files must be included in the distribution targets (sdist and wheel). This ensures that compiled binaries and local submodules are available in the final installation.

```toml
[tool.hatch.build.targets.wheel]
include = [
    "buzz",
    "buzz/whisper_cpp/*",
    "buzz/locale/*/LC_MESSAGES/buzz.mo",
    "whisper_diarization",
    "deepmultilingualpunctuation",
    "ctc_forced_aligner",
]
sources = {"demucs_repo/demucs" = "demucs"}
```

Sources: [pyproject.toml:169-179]()

## Development Workflow with uv

To maintain a reproducible environment, `uv.lock` stores the exact resolution of the dependency graph, including hashes for every platform-specific wheel [uv.lock:1-46](). Developers should use:
*   `uv sync`: To synchronize the local virtual environment with the lockfile.
*   `uv add`: To add new dependencies, which automatically updates `pyproject.toml` and `uv.lock`.

Sources: [uv.lock:1-11](), [pyproject.toml:117-122]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [Buzz.spec](Buzz.spec)
- [Makefile](Makefile)
- [buzz/assets/Buzz.exe.local](buzz/assets/Buzz.exe.local)
- [buzz/assets/buzz-icon-1024.png](buzz/assets/buzz-icon-1024.png)
- [buzz/assets/buzz.icns](buzz/assets/buzz.icns)
- [buzz/assets/buzz.ico](buzz/assets/buzz.ico)
- [buzz/assets/buzz.svg](buzz/assets/buzz.svg)
- [entitlements.plist](entitlements.plist)
- [installer.iss](installer.iss)
- [main.py](main.py)

</details>



## Purpose and Scope

This document covers the build system for Buzz, including the Makefile targets, PyInstaller configuration, platform-specific build procedures, and the integration of native dependencies like `whisper.cpp` binaries. The build system transforms source code and dependencies into distributable applications for Windows, macOS, and Linux platforms.

For information about managing Python dependencies, see [Dependencies Management](5.1). For details on how the build system is executed in CI/CD environments, see [CI/CD Pipeline](5.3). For the final packaging and distribution formats, see [Distribution Packages](5.4).

---

## Build System Architecture

The build system uses a two-layer approach: **GNU Make** orchestrates high-level build steps and platform-specific logic, while **PyInstaller** bundles the Python application and its dependencies into standalone executables.

### Build Orchestration Diagram

```mermaid
graph TB
    Makefile["Makefile<br/>(Build orchestration)"]
    BuzzSpec["Buzz.spec<br/>(PyInstaller config)"]
    
    subgraph "Source Code & Assets"
        PythonSrc["Python source<br/>buzz/**/*.py"]
        Assets["Assets<br/>buzz/assets/*"]
        Locale["Translations<br/>buzz/locale/*"]
        Schema["schema.sql"]
    end
    
    subgraph "Native Dependencies"
        WhisperCpp["whisper.cpp<br/>(submodule)"]
        FFmpeg["FFmpeg binaries"]
        SDL2["SDL2.dll (Windows)"]
    end
    
    subgraph "Build Targets"
        TranslationMO["translation_mo<br/>Compile .po → .mo"]
        WhisperBuild["buzz/whisper_cpp<br/>CMake build"]
        PyInstallerExec["pyinstaller Buzz.spec"]
    end
    
    subgraph "Platform Bundles"
        DistBuzz["dist/Buzz<br/>(Windows)"]
        DistBuzzApp["dist/Buzz.app<br/>(macOS)"]
    end
    
    subgraph "Final Artifacts"
        WindowsEXE["Buzz-{version}-windows.exe<br/>(Inno Setup installer)"]
        MacDMG["Buzz-{version}-mac.dmg<br/>(DMG image)"]
        MacZip["Buzz-{version}-mac.zip"]
    end
    
    Makefile --> TranslationMO
    Makefile --> WhisperBuild
    Makefile --> PyInstallerExec
    
    TranslationMO --> Locale
    WhisperBuild --> WhisperCpp
    
    PythonSrc --> BuzzSpec
    Assets --> BuzzSpec
    Locale --> BuzzSpec
    Schema --> BuzzSpec
    WhisperBuild --> BuzzSpec
    FFmpeg --> BuzzSpec
    SDL2 --> BuzzSpec
    
    BuzzSpec --> PyInstallerExec
    
    PyInstallerExec --> DistBuzz
    PyInstallerExec --> DistBuzzApp
    
    DistBuzz --> WindowsEXE
    DistBuzzApp --> MacZip
    DistBuzzApp --> MacDMG
```

**Sources:** [Makefile:1-162](), [Buzz.spec:1-175]()

---

## PyInstaller Configuration

PyInstaller is configured through `Buzz.spec`, which defines how to bundle the Python application into a standalone executable.

### Data Files Collection

PyInstaller collects data files from various Python packages that require non-Python resources at runtime:

| Package Category | Collection Method | Purpose |
|-----------------|-------------------|---------|
| **ML Frameworks** | `collect_data_files("torch")` | PyTorch model loading and operators [Buzz.spec:12]() |
| **Audio Processing** | `collect_data_files("demucs")` | Audio source separation models [Buzz.spec:13]() |
| **Transformers** | `collect_data_files("transformers", include_py_files=True)` | HuggingFace model loading (includes .py for dynamic imports) [Buzz.spec:41]() |
| **Whisper Backends** | `collect_data_files("faster_whisper", include_py_files=True)` | Model configurations and tokenizers [Buzz.spec:43]() |
| **Metadata** | `copy_metadata("huggingface-hub")` | Package version information for runtime checks [Buzz.spec:22]() |

The `include_py_files=True` flag is critical for packages like `transformers` that dynamically load Python modules at runtime [Buzz.spec:39-41]().

**Application-specific data files:**

```python
datas += [("buzz/assets/*", "assets")]        # UI icons and images [Buzz.spec:53]
datas += [("buzz/locale", "locale")]          # Compiled translation files [Buzz.spec:54]
datas += [("buzz/schema.sql", ".")]           # SQLite database schema [Buzz.spec:55]
```

**Sources:** [Buzz.spec:11-56]()

### Binary Dependencies

The build system bundles native executables and libraries:

```mermaid
graph LR
    subgraph "Binary Collection Logic"
        FindDep["find_dependency(name)<br/>Searches PATH + chocolatey shims"]
        FFmpegBin["ffmpeg/ffprobe binaries"]
        WhisperCppBin["buzz/whisper_cpp/*<br/>whisper-cli + shared libs"]
    end
    
    subgraph "Platform Specific"
        WindowsDLL["Windows:<br/>SDL2.dll, msvc-runtime"]
        MacBin["macOS:<br/>dylib files"]
        LinuxSO["Linux:<br/>.so files"]
    end
    
    FindDep --> FFmpegBin
    WhisperCppBin --> WindowsDLL
    WhisperCppBin --> MacBin
    WhisperCppBin --> LinuxSO
    FFmpegBin --> WindowsDLL
    FFmpegBin --> MacBin
    FFmpegBin --> LinuxSO
```

The `find_dependency()` function [Buzz.spec:65-83]() handles multiple installation scenarios on Windows, including Chocolatey shims [Buzz.spec:73-76]().

**Sources:** [Buzz.spec:65-102]()

### PyInstaller Analysis Configuration

The `Analysis` object defines the entry point and hidden imports:

| Parameter | Value/Purpose |
|-----------|---------------|
| **Entry script** | `["main.py"]` [Buzz.spec:104]() → [main.py:1-5]() |
| **hiddenimports** | Packages not auto-detected: `dora`, `julius`, `openunmix`, `lameenc`, `hydra`, etc. [Buzz.spec:108-123]() |
| **debug mode** | Controlled by `PYINSTALLER_DEBUG` env var [Buzz.spec:59-63]() |
| **console** | Hidden unless debug mode enabled [Buzz.spec:146]() |
| **codesign_identity** | `BUZZ_CODESIGN_IDENTITY` for macOS [Buzz.spec:150]() |

**Sources:** [Buzz.spec:103-152]()

---

## Makefile Targets

The Makefile defines the complete build pipeline with platform-specific logic.

### Core Build Flow

```mermaid
graph TD
    Clean["clean<br/>Remove build artifacts"]
    Version["version<br/>Write VERSION to __version__.py"]
    TranslationMO["translation_mo<br/>Compile .po → .mo files"]
    WhisperCpp["buzz/whisper_cpp<br/>Build native binaries"]
    DistTarget["dist/Buzz | dist/Buzz.app<br/>PyInstaller execution"]
    
    Clean --> Version
    Version --> TranslationMO
    TranslationMO --> WhisperCpp
    WhisperCpp --> DistTarget
```

**Target dependencies:**
- `dist/Buzz` and `dist/Buzz.app` both depend on `buzz/whisper_cpp` [Makefile:54]()
- `buzz/whisper_cpp` depends on `translation_mo` [Makefile:60]()
- `pyinstaller --noconfirm Buzz.spec` is the command used for bundling [Makefile:55]()

**Sources:** [Makefile:21-60]()

### Platform-Specific Bundle Targets

| Target | Platform | Steps |
|--------|----------|-------|
| `bundle_windows` | Windows | PyInstaller → OpenSSL sanity check → Inno Setup installer [Makefile:8-12]() |
| `bundle_mac` | macOS (signed) | PyInstaller → codesign → zip → notarize → staple → DMG [Makefile:14]() |
| `bundle_mac_unsigned` | macOS (dev) | PyInstaller → zip → DMG (unsigned) [Makefile:16]() |

**macOS signed bundle flow:**

```mermaid
graph LR
    DistApp["dist/Buzz.app"]
    Codesign["codesign_all_mac<br/>Sign binaries + app bundle"]
    ZipMac["zip_mac<br/>Create .zip archive"]
    NotarizeZip["notarize_zip<br/>Submit to Apple"]
    StapleApp["staple_app_mac<br/>Attach notarization ticket"]
    DMG["dmg_mac<br/>Create signed DMG"]
    
    DistApp --> Codesign
    Codesign --> ZipMac
    ZipMac --> NotarizeZip
    NotarizeZip --> StapleApp
    StapleApp --> DMG
```

**Sources:** [Makefile:8-159]()

---

## Whisper.cpp Build Integration

The `buzz/whisper_cpp` target compiles native `whisper.cpp` binaries with platform-specific optimizations.

### Build Configuration Matrix

| Platform | Flags | Output Binaries |
|----------|-------|-----------------|
| **Windows** | `-DGGML_VULKAN=1 -DGGML_NATIVE=OFF -D_DISABLE_CONSTEXPR_MUTEX_CONSTRUCTOR` | `whisper-cli.exe`, `whisper-server.exe`, `SDL2.dll` [Makefile:67-73]() |
| **Linux** | `-DGGML_VULKAN=1 -DGGML_NATIVE=OFF -DBUILD_SHARED_LIBS=ON` | `whisper-cli`, `whisper-server`, `libwhisper.so*`, `libggml*.so` [Makefile:83-91]() |
| **macOS (ARM)** | `-DWHISPER_COREML=1 -DBUILD_SHARED_LIBS=ON` | `whisper-cli`, `whisper-server`, `libwhisper.dylib`, `libggml*` [Makefile:101-111]() |
| **macOS (Intel)** | `-DGGML_VULKAN=0 -DGGML_METAL=0 -DBUILD_SHARED_LIBS=ON` | Same as ARM [Makefile:104-111]() |

**Key compilation flags:**
- `GGML_NATIVE=OFF`: Disables `-march=native` for portable binaries [Makefile:67, 79]()
- `GGML_VULKAN=1`: Enables Vulkan GPU acceleration on Windows/Linux [Makefile:67, 83]()
- `_DISABLE_CONSTEXPR_MUTEX_CONSTRUCTOR`: Windows workaround for mutex issues [Makefile:67]()
- `DWHISPER_COREML=1`: Enables CoreML on macOS ARM [Makefile:101]()

**Sources:** [Makefile:60-113]()

---

## macOS Code Signing and Notarization

macOS distribution requires signing all binaries and notarizing the app bundle with Apple.

### Code Signing Process

The `codesign_all_mac` target iterates through all binaries in specific order [Makefile:159-162]():
1. **Torch binaries**: `find dist/Buzz.app/Contents/Resources/torch/bin -name "*" -type f` [Makefile:160]()
2. **Libraries and Executables**: Signs all dylibs, so files, and the main bundle [Makefile:161-162]() (truncated in file).

### Notarization Workflow

```mermaid
sequenceDiagram
    participant Make as Makefile
    participant Zip as zip_mac target
    participant Notary as Apple Notary Service
    participant Staple as staple_app_mac
    participant DMG as dmg_mac
    
    Make->>Zip: ditto -c -k Buzz.app → .zip
    Zip-->>Make: Buzz-{version}-mac.zip
    Make->>Notary: xcrun notarytool submit .zip --wait
    Notary-->>Make: Notarization ticket
    Make->>Staple: xcrun stapler staple Buzz.app
    Staple-->>Make: Ticket attached
    Make->>DMG: create-dmg with --notarize flag
    DMG-->>Make: Buzz-{version}-mac.dmg
```

**Notarization steps:**
1. **Zip creation**: `ditto -c -k --keepParent` preserves attributes [Makefile:156-157]().
2. **Submit to Apple**: `xcrun notarytool submit` with keychain profile [Makefile:153-154]().
3. **Staple ticket**: `xcrun stapler staple` embeds approval in .app [Makefile:150-151]().
4. **Create DMG**: `create-dmg` uses APFS and attaches the notarization profile [Makefile:119-134]().

**Sources:** [Makefile:107-162]()

---

## Windows Installer Creation

Windows builds use **Inno Setup** to create an installer executable.

### Inno Setup Integration

The `bundle_windows` target invokes `iscc installer.iss` [Makefile:12]().

**Sanity Check:** Before building the installer, the Makefile checks that both `libssl-3-x64.dll` and `libcrypto-3-x64.dll` are present in the `dist/Buzz` directory to prevent OpenSSL version mismatches [Makefile:9-11]().

### Installer Configuration (`installer.iss`)

The installer script defines the following:
- **Application ID**: `{{574290A2-EF7C-4845-85F3-BFF2F011A580}` [installer.iss:17]()
- **DLL Redirection**: Uses `Buzz.exe.local` to force local DLL resolution [installer.iss:47]().
- **Clean Install**: Deletes the old `Buzz.exe` and `_internal` directory during setup [installer.iss:90-94]().
- **Uninstall Options**: Offers to delete settings and saved files from `%LOCALAPPDATA%\Buzz` [installer.iss:73-86]().

**Sources:** [Makefile:8-12](), [installer.iss:1-95]()

---

## CI/CD Pipeline Integration

The build system is invoked via GitHub Actions in `.github/workflows/ci.yml`.

### Environment Setup

1. **Python**: Version 3.12 [.github/workflows/ci.yml:125]().
2. **Vulkan SDK**: Installed for Ubuntu and Windows builds [.github/workflows/ci.yml:127-132]().
3. **Dependencies**: Managed via `uv sync` [.github/workflows/ci.yml:168]().
4. **FFmpeg**: Platform-specific versions installed via `AnimMouse/setup-ffmpeg` [.github/workflows/ci.yml:175-178]().

### Build Commands

- **macOS**: `uv run make bundle_mac` [.github/workflows/ci.yml:250]().
- **Windows**: `uv run make bundle_windows` [.github/workflows/ci.yml:246]().
- **Linux**: Uses `gem install fpm` for packaging [.github/workflows/ci.yml:203]().

**Sources:** [.github/workflows/ci.yml:97-258]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/gh-pages.yml](.github/workflows/gh-pages.yml)
- [.github/workflows/manual-build.yml](.github/workflows/manual-build.yml)
- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [buzz/widgets/transcription_viewer/export_transcription_menu.py](buzz/widgets/transcription_viewer/export_transcription_menu.py)
- [buzz/widgets/transcription_viewer/transcription_view_mode_tool_button.py](buzz/widgets/transcription_viewer/transcription_view_mode_tool_button.py)
- [docs/.gitignore](docs/.gitignore)
- [docs/README.md](docs/README.md)
- [docs/babel.config.js](docs/babel.config.js)
- [docs/docs/faq.md](docs/docs/faq.md)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



## Purpose and Scope

This document describes the continuous integration and deployment pipeline for Buzz, implemented primarily using GitHub Actions. The pipeline automates testing across multiple platforms, builds platform-specific installers, generates Python wheels, and publishes releases to multiple distribution channels including GitHub Releases, PyPI, and Snapcraft.

The pipeline ensures cross-platform compatibility by executing workflows on Windows, macOS (Intel and ARM), and Linux. It bridges the gap between the source code and the final distribution packages by orchestrating tools like `uv`, `PyInstaller`, `Inno Setup`, and `snapcraft`.

## Workflow Architecture

The primary CI pipeline is defined in [.github/workflows/ci.yml:1-401](). It is triggered by pushes to the `main` branch, version tags, or pull requests [.github/workflows/ci.yml:2-12]().

### Workflow Triggers and Concurrency

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["push to main branch"]
        PushTag["push with version tag (*)"]
        PullRequest["pull_request"]
        Manual["workflow_dispatch (Manual Build)"]
    end
    
    subgraph "Primary Workflows"
        CI["CI Workflow (ci.yml)"]
        Snap["Snapcraft Workflow (snapcraft.yml)"]
        Pages["GitHub Pages (gh-pages.yml)"]
        ManualWF["Manual Build (manual-build.yml)"]
    end
    
    PushMain --> CI
    PushMain --> Snap
    PushMain --> Pages
    
    PushTag --> CI
    PushTag --> Snap
    
    PullRequest --> CI
    PullRequest --> Snap
    
    Manual --> ManualWF
```

**Sources:** [.github/workflows/ci.yml:2-12](), [.github/workflows/snapcraft.yml:3-10](), [.github/workflows/gh-pages.yml:3-6](), [.github/workflows/manual-build.yml:3-3]()

The workflows use concurrency groups to cancel in-progress runs when new commits are pushed to the same PR or branch [.github/workflows/ci.yml:10-12](), [.github/workflows/snapcraft.yml:11-13]().

## Job Matrix and Platform Strategy

The pipeline utilizes a matrix strategy to build and test across five distinct environments [.github/workflows/ci.yml:21-26]().

| Job | Platforms | Purpose |
| :--- | :--- | :--- |
| `test` | `macos-15-intel`, `macos-latest` (ARM), `windows-latest`, `ubuntu-latest` | Executes `pytest` suite and uploads coverage [.github/workflows/ci.yml:15-96]() |
| `build` | `macos-15-intel`, `macos-latest`, `windows-latest`, `ubuntu-latest` | Generates platform-specific installers (.dmg, .exe, .deb) [.github/workflows/ci.yml:97-267]() |
| `build_wheels` | `ubuntu-latest`, `windows-latest`, `macos-15-intel`, `macos-latest` | Builds Python wheels for PyPI [.github/workflows/ci.yml:268-307]() |
| `snapcraft` | `ubuntu-24.04` | Builds and publishes Linux Snaps [.github/workflows/snapcraft.yml:15-107]() |

**Sources:** [.github/workflows/ci.yml:21-26](), [.github/workflows/ci.yml:104-109](), [.github/workflows/snapcraft.yml:17-17]()

## Test Execution and Quality Gate

The `test` job sets up the environment and runs the core test suite.

```mermaid
graph TD
    A["Checkout with submodules"] --> B["Setup Python 3.12"]
    B --> C["Install Vulkan SDK (Win/Linux)"]
    C --> D["Install uv & Load Cache"]
    D --> E["Setup FFmpeg"]
    E --> F["Install apt/msbuild deps"]
    F --> G["uv sync"]
    G --> H["uv run make test"]
    H --> I["Upload to Codecov"]
```

**Sources:** [.github/workflows/ci.yml:27-96]()

- **Environment Setup**: Telemetry is disabled via `BUZZ_DISABLE_TELEMETRY: true` [.github/workflows/ci.yml:18]().
- **Dependency Management**: Uses `uv sync` for fast, reproducible environment creation [.github/workflows/ci.yml:80]().
- **Test Command**: Invokes `make test` [.github/workflows/ci.yml:84](), which executes `pytest` with a coverage threshold (default 70%) defined in [Makefile:41-49]().

## Artifact Generation and Publishing

### Desktop Installers (Build Job)
The `build` job generates the primary distribution artifacts. It integrates with native tools for packaging:
- **Windows**: Uses `choco` to install `innosetup` [.github/workflows/ci.yml:145-148]() and runs `make bundle_windows` [Makefile:8-12](). It also installs specific CUDA/MSVC runtimes for GPU support [.github/workflows/ci.yml:180-191]().
- **macOS**: Installs `create-dmg` [.github/workflows/ci.yml:220]() and executes a complex signing/notarization sequence via `make bundle_mac` [Makefile:14]().
- **Linux**: Installs `fpm` via Ruby gems [.github/workflows/ci.yml:202-204]() to generate `.deb` or `.rpm` packages.

### Python Wheels and PyPI
The `build_wheels` job uses `uv build --wheel` [.github/workflows/ci.yml:299-301]() across the matrix. If the trigger is a tag, the `publish_pypi` job downloads these wheels and uploads them to PyPI using the `pypa/gh-action-pypi-publish` action [.github/workflows/ci.yml:308-328]().

### Linux Snapcraft
The Snapcraft workflow [.github/workflows/snapcraft.yml:1-107]() is specialized for Linux distribution:
1. **Build**: Uses `snapcraft pack` in destructive mode on Ubuntu 24.04 [.github/workflows/snapcraft.yml:67]().
2. **Edge Channel**: Pushes successful builds from `main` to the `edge` channel [.github/workflows/snapcraft.yml:78-92]().
3. **Stable Channel**: Pushes builds from tags to the `stable` channel [.github/workflows/snapcraft.yml:93-107]().

**Sources:** [.github/workflows/snapcraft.yml:67-107](), [snap/snapcraft.yaml:1-200]()

## Data Flow: Code to Artifact

This diagram maps system names to the code entities responsible for the transformation.

```mermaid
graph LR
    subgraph "Source Space"
        PY["pyproject.toml"]
        SPEC["Buzz.spec"]
        MAKE["Makefile"]
        SNAP_YML["snapcraft.yaml"]
    end

    subgraph "Build Engine"
        UV["uv sync / build"]
        PYI["PyInstaller"]
        ISCC["iscc (Inno Setup)"]
        CDMG["create-dmg"]
        SC["snapcraft"]
    end

    subgraph "Artifact Space"
        WHL["dist/*.whl"]
        EXE["dist/Buzz-*-windows.exe"]
        DMG["dist/Buzz-*-mac.dmg"]
        SNAP_FILE["*.snap"]
    end

    PY -- "defines deps" --> UV
    UV -- "produces" --> WHL
    SPEC -- "configures" --> PYI
    MAKE -- "calls" --> PYI
    PYI -- "creates dist/Buzz" --> ISCC
    PYI -- "creates Buzz.app" --> CDMG
    ISCC -- "outputs" --> EXE
    CDMG -- "outputs" --> DMG
    SNAP_YML -- "defines snap" --> SC
    SC -- "outputs" --> SNAP_FILE
```

**Sources:** [Makefile:8-19](), [.github/workflows/ci.yml:299-301](), [snap/snapcraft.yaml:68-71]()

## Conditional Publishing Logic

The pipeline uses GitHub Actions `if` conditions to control the flow of artifacts to production channels.

| Condition | Destination | Job/Step |
| :--- | :--- | :--- |
| `github.ref == 'refs/heads/main'` | Snap Edge Channel | `upload-edge` [.github/workflows/snapcraft.yml:81]() |
| `startsWith(github.ref, 'refs/tags/')` | GitHub Release | `release` [.github/workflows/ci.yml:341]() |
| `startsWith(github.ref, 'refs/tags/')` | PyPI | `publish_pypi` [.github/workflows/ci.yml:316]() |
| `startsWith(github.ref, 'refs/tags/')` | Snap Stable Channel | `upload-stable` [.github/workflows/snapcraft.yml:96]() |

**Sources:** [.github/workflows/ci.yml:316-341](), [.github/workflows/snapcraft.yml:81-96]()

## Manual and Maintenance Workflows

- **Manual Build**: [.github/workflows/manual-build.yml]() allows developers to trigger a build manually via `workflow_dispatch`. It supports macOS and Windows and uses `poetry` (legacy) or `make` targets [.github/workflows/manual-build.yml:11-63]().
- **GitHub Pages**: [.github/workflows/gh-pages.yml]() automates the deployment of the Docusaurus documentation found in the `/docs` directory whenever changes are pushed to `main` [.github/workflows/gh-pages.yml:1-33]().

**Sources:** [.github/workflows/manual-build.yml:3-63](), [.github/workflows/gh-pages.yml:1-33]()

---

# Page: Distribution Packages

# Distribution Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [Buzz.desktop](Buzz.desktop)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [appimage/build-appimage.sh](appimage/build-appimage.sh)
- [buzz/assets/Buzz.exe.local](buzz/assets/Buzz.exe.local)
- [buzz/assets/buzz-icon-1024.png](buzz/assets/buzz-icon-1024.png)
- [buzz/assets/buzz.icns](buzz/assets/buzz.icns)
- [buzz/assets/buzz.ico](buzz/assets/buzz.ico)
- [buzz/assets/buzz.svg](buzz/assets/buzz.svg)
- [docs/docs/faq.md](docs/docs/faq.md)
- [flatpak/run-buzz.sh](flatpak/run-buzz.sh)
- [installer.iss](installer.iss)
- [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml](share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This page documents the different package formats used to distribute Buzz across various platforms. It describes how these packages are built, structured, and released, including the newly supported AppImage format for Linux.

## Package Formats Overview

Buzz is distributed in several package formats to support different operating systems:

| Platform | Package Format | Installer Name | Distribution Channel |
|----------|---------------|----------------|----------------------|
| macOS    | DMG           | `Buzz-[version]-mac.dmg` | GitHub Releases, Homebrew |
| Windows  | EXE (Inno)    | `Buzz-[version]-windows.exe` | GitHub Releases |
| Linux    | Snap          | `buzz_[version]_amd64.snap` | Snap Store |
| Linux    | AppImage      | `Buzz-[version]-x86_64.AppImage` | GitHub Releases |
| Cross-platform | Python Package | `buzz` | PyPI |

Sources: [snap/snapcraft.yaml:4-19](), [installer.iss:26-26](), [appimage/build-appimage.sh:28-29]()

## Build System Architecture

The build process bridges the source code into standalone entities using PyInstaller as the primary bundling engine, followed by platform-specific packaging tools.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Source["Python Source & Assets"]
        Metadata["App Metadata (XML/Desktop)"]
    end

    subgraph "Code Entity Space"
        Spec["Buzz.spec (PyInstaller Config)"]
        Make["Makefile Targets"]
        BuildScript["build-appimage.sh"]
        Inno["installer.iss"]
        SnapYAML["snapcraft.yaml"]
    end

    Source --> Spec
    Metadata --> BuildScript
    Metadata --> SnapYAML

    Spec --> |"dist/Buzz/"| OutDir["Self-contained Directory"]
    
    OutDir --> Inno --> |"ISCC"| WinExe["Buzz-Windows.exe"]
    OutDir --> BuildScript --> |"appimagetool"| AppImage["Buzz.AppImage"]
    Source --> SnapYAML --> |"snapcraft"| Snap["buzz.snap"]
    
    Make --> |"calls"| Spec
    Make --> |"calls"| BuildScript
```

Sources: [Buzz.spec:1-63](), [Makefile:1-20](), [appimage/build-appimage.sh:33-40](), [snap/snapcraft.yaml:68-71]()

## macOS Packages

### DMG Creation Process

Buzz is distributed on macOS as a DMG (Disk Image) file. The DMG package contains the application bundle (`.app`) which is built using PyInstaller. The process involves several steps:

1. **Bundling**: PyInstaller consumes `Buzz.spec` to create the bundle.
2. **Signing**: All dynamic libraries and executables are signed with a Developer ID.
3. **Notarization**: The bundle is submitted to Apple for security scanning.
4. **Stapling**: The notarization ticket is attached to the bundle.
5. **DMG Creation**: The `create-dmg` tool generates the final image with custom icons like `buzz.icns`.

Sources: [buzz/assets/buzz.icns:1-1](), [Buzz.spec:53-55]()

## Windows Packages

### Installer Creation

Windows builds are packaged as executable installers using Inno Setup. The installer script `installer.iss` defines the installation lifecycle and cleanup logic.

- **Dependency Handling**: The script explicitly includes `libssl-3-x64.dll` and `libcrypto-3-x64.dll` in the application root to prevent conflicts with system-wide OpenSSL versions [installer.iss:42-45]().
- **DotLocal Redirection**: Uses a `.local` file to force the Windows loader to prefer bundled DLLs [installer.iss:47-47]().
- **Uninstallation**: Provides an option to delete the SQLite database and model cache located in `%LOCALAPPDATA%\Buzz` [installer.iss:73-86]().

Sources: [installer.iss:1-95](), [CONTRIBUTING.md:113-115]()

## Linux Packages

### Snap Package

The Snap package uses `core24` as a base and is built using the `uv` plugin [snap/snapcraft.yaml:5-70]().

- **Confinement**: Uses `strict` confinement for security [snap/snapcraft.yaml:19-19]().
- **Audio Routing**: Implements a custom ALSA-to-PulseAudio configuration to ensure audio recording and playback work within the sandbox [snap/snapcraft.yaml:27-51]().
- **GPU Support**: Integrates the `gpu-2404` extension and `mesa-vulkan-drivers` to enable hardware-accelerated transcription via Whisper.cpp (Vulkan) and Faster Whisper (CUDA) [snap/snapcraft.yaml:113-116]().
- **Launcher**: A custom `buzz-launcher` script sets up `LD_LIBRARY_PATH` to prioritize the snap's internal libraries over system libraries [snap/snapcraft.yaml:132-136]().

Sources: [snap/snapcraft.yaml:1-200](), [.github/workflows/snapcraft.yml:1-107]()

### AppImage

The AppImage build process is managed by `appimage/build-appimage.sh`. It reuses the PyInstaller output and packages it into a single-file executable using `appimagetool` [appimage/build-appimage.sh:33-40]().

- **Metadata**: Integrates `io.github.chidiwilliams.Buzz.metainfo.xml` for AppStream compatibility [appimage/build-appimage.sh:75-77]().
- **Entry Point**: Uses an `AppRun` script to export `QT_MEDIA_BACKEND=ffmpeg` and set `PULSE_LATENCY_MSEC=30` for optimal audio performance [appimage/build-appimage.sh:80-92]().

Sources: [appimage/build-appimage.sh:1-137](), [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml:1-15]()

## Release Strategies: Edge vs Stable

Buzz employs a dual-channel release strategy managed via GitHub Actions.

| Strategy | Trigger | Snap Channel | Description |
|----------|---------|--------------|-------------|
| **Edge** | Push to `main` | `latest/edge` | Automated builds for testing the latest features and bug fixes [CONTRIBUTING.md:37-39](). |
| **Stable** | Git Tag (v*) | `latest/stable` | Official releases verified for production use [snap/snapcraft.yaml:18-18](). |

### Distribution Logic

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GHA as "GitHub Actions"
    participant Store as "Distribution Stores"

    Dev->>GHA: Push to main
    GHA->>GHA: Run snapcraft.yml (build)
    GHA->>Store: Publish to Snap (edge) [snapcraft.yml:86-91]
    
    Dev->>GHA: Create Tag (v1.4.5)
    GHA->>GHA: Run ci.yml & snapcraft.yml
    GHA->>Store: Publish to Snap (stable) [snapcraft.yml:93-106]
    GHA->>Store: Upload DMG/EXE to GitHub Releases
```

Sources: [.github/workflows/snapcraft.yml:78-107](), [CONTRIBUTING.md:35-39](), [docs/docs/faq.md:76-81]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [pytest.ini](pytest.ini)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



This guide provides an overview of the development workflow for Buzz contributors and maintainers. It covers the essential information needed to set up a development environment, understand the codebase structure, and contribute effectively.

For detailed environment setup instructions, see [Setting Up Development Environment](#6.1). For in-depth technical architecture details, see [Code Architecture Deep Dive](#6.2). For contribution workflows and code style guidelines, see [Contributing Guidelines](#6.3).

---

## Development Workflow Overview

Buzz follows a standard fork-and-pull-request workflow. The development process typically involves:

1.  **Environment Setup**: Install dependencies using the `uv` package manager and platform-specific tools.
2.  **Local Development**: Run Buzz from source with `uv run buzz`.
3.  **Making Changes**: Implement features or fixes in the appropriate modules.
4.  **Testing**: Verify changes work across platforms and backends using the `pytest` suite.
5.  **Internationalization**: Update translation files if UI text changed.
6.  **Submission**: Create a pull request with changes.

The following diagram illustrates the typical development cycle:

```mermaid
graph TD
    Fork["Fork Repository<br/>github.com/chidiwilliams/buzz"]
    Clone["Clone Repository<br/>git clone --recursive"]
    Setup["Setup Environment<br/>uv sync"]
    
    Develop["Make Changes<br/>Edit source files"]
    Test["Test Locally<br/>uv run buzz"]
    
    I18n{"UI Text<br/>Changed?"}
    TranslationPO["Update Translations<br/>make translation_po"]
    TranslationMO["Compile Translations<br/>make translation_mo"]
    
    Commit["Commit Changes<br/>git commit"]
    Push["Push to Fork<br/>git push origin"]
    PR["Create Pull Request"]
    
    CI["CI Pipeline Runs<br/>GitHub Actions"]
    Review["Code Review"]
    Merge["Merge to main"]
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Develop
    Develop --> Test
    Test --> I18n
    
    I18n -->|"Yes"| TranslationPO
    TranslationPO --> TranslationMO
    TranslationMO --> Commit
    
    I18n -->|"No"| Commit
    
    Commit --> Push
    Push --> PR
    PR --> CI
    CI --> Review
    Review --> Merge
```

**Sources**: [CONTRIBUTING.md:1-123]()

---

## Development Environment Requirements

Buzz requires different tools and dependencies depending on the target platform. The application is built on `PyQt6` and requires various system libraries for audio and GPU processing.

| Platform | Package Manager | System Dependencies | Optional GPU Support |
| :--- | :--- | :--- | :--- |
| **Linux** | `uv` | `libyaml-dev`, `libportaudio2`, `libpulse0`, `ffmpeg`, `libxkbcommon-x11-0` | CUDA 12, cuBLAS, cuDNN for Faster Whisper; Vulkan SDK for Whisper.cpp |
| **macOS** | `uv` (via curl/brew) | `ffmpeg` | CoreML (native); Vulkan SDK for Whisper.cpp |
| **Windows** | `uv`, Chocolatey | `make`, `cmake`, `ffmpeg`, VS Build Tools 2022 | CUDA 12, cuBLAS, cuDNN (bundled in installer); Vulkan SDK for Whisper.cpp |

**Sources**: [CONTRIBUTING.md:45-123](), [snap/snapcraft.yaml:76-116]()

---

## Repository Structure and Key Files

The codebase is organized into a main package with several specialized sub-packages for data access, settings, and UI.

```mermaid
graph LR
    subgraph "Repository Root"
        BuzzPy["buzz/buzz.py<br/>Application Entry Point"]
        AppPy["buzz/widgets/application.py<br/>Application Lifecycle"]
        PyProject["pyproject.toml<br/>Dependency Specification"]
    end
    
    subgraph "Source Code (buzz/)"
        DB["db/<br/>DAO and Services"]
        Settings["settings/<br/>QSettings Wrappers"]
        Transcriber["transcriber/<br/>ASR Backends"]
        Widgets["widgets/<br/>Qt UI Components"]
        Locale["locale/<br/>Translation Files"]
    end
    
    subgraph "Development Tools"
        CI[".github/workflows/<br/>CI/CD Pipelines"]
        Tests["tests/<br/>Pytest Suite"]
    end
    
    subgraph "Persistence Layer"
        TDAO["TranscriptionDAO<br/>buzz/db/dao/transcription_dao.py"]
        TService["TranscriptionService<br/>buzz/db/service/transcription_service.py"]
    end
    
    BuzzPy --> AppPy
    AppPy --> TService
    TService --> TDAO
    AppPy --> Widgets
```

**Sources**: [buzz/buzz.py:97-108](), [buzz/widgets/application.py:15-23](), [buzz/widgets/application.py:69-74]()

---

## Running Buzz from Source

The standard workflow for running Buzz during development uses the `uv` package manager for fast dependency resolution and virtual environment management.

### Basic Development Commands

```bash
# Clone repository with submodules
git clone --recursive https://github.com/chidiwilliams/buzz.git
cd buzz

# Install dependencies and create virtual environment
uv sync

# Run Buzz from source
uv run buzz

# Run tests
uv run pytest
```

The application initialization happens in `buzz/buzz.py`, which sets up logging, CUDA paths, and launches the `Application` class [buzz/buzz.py:59-108]().

**Sources**: [CONTRIBUTING.md:47-107](), [buzz/buzz.py:10-58]()

---

## Development Environment by Platform

### Linux Development Setup

Linux requires several system-level libraries for `PyQt6` and audio handling.

1.  **System Packages**: `sudo apt-get install libyaml-dev libportaudio2 libpulse0 ffmpeg` [CONTRIBUTING.md:52-54]().
2.  **GPU Setup**: For Faster Whisper on GPU, you may need to export `LD_LIBRARY_PATH` to point to the `nvidia/cudnn/lib` directory within your `.venv` [CONTRIBUTING.md:64-71]().
3.  **Vulkan**: Install Vulkan SDK for Whisper.cpp hardware acceleration [CONTRIBUTING.md:73-75]().

### macOS Development Setup

1.  **System Packages**: `brew install ffmpeg uv` [CONTRIBUTING.md:81-82]().
2.  **Run**: `uv sync && uv run buzz` [CONTRIBUTING.md:83-84]().

### Windows Development Setup

Windows setup requires the Visual Studio Build Tools with the "Desktop development with C++" workload [CONTRIBUTING.md:98]().

1.  **Build Tools**: Install `make` and `cmake` via Chocolatey [CONTRIBUTING.md:96]().
2.  **Whisper.cpp**: Must be built manually: `uv run make buzz/whisper_cpp` [CONTRIBUTING.md:105]().
3.  **DLLs**: Copy runtime DLLs from `dll_backup` to the `buzz` package directory: `cp -r .\dll_backup\ .\buzz\` [CONTRIBUTING.md:106]().

---

## Common Development Tasks

### Internationalization Workflow

Buzz uses `gettext` for translations. The workflow is managed via the `Makefile`.

*   **Extract Strings**: `make translation_po locale=[locale]` (e.g., `en_US`) [CONTRIBUTING.md:7-14]().
*   **Compile**: `make translation_mo` to generate the `.mo` files used at runtime [CONTRIBUTING.md:17]().

### Model Storage and Caching

During development, models are cached in platform-specific directories:
*   **Linux**: `~/.cache/Buzz`
*   **macOS**: `~/Library/Caches/Buzz`
*   **Windows**: `%USERPROFILE%\AppData\Local\Buzz\Buzz\Cache`

The environment variable `HF_HOME` is used to control where HuggingFace models are stored [buzz/buzz.py:16-23]().

**Sources**: [docs/docs/faq.md:6-12](), [buzz/buzz.py:19-23]()

---

## Debugging and Troubleshooting

### Log File Locations

Logs are essential for debugging application crashes or transcription errors.
*   **Windows**: `%USERPROFILE%\AppData\Local\Buzz\Buzz\Logs\logs.txt` [CONTRIBUTING.md:33]().
*   **macOS**: `~/Library/Logs/Buzz/logs.txt` [CONTRIBUTING.md:32]().
*   **Linux**: Check terminal output or the `user_log_dir` [buzz/buzz.py:67-77]().

### Testing Development Builds

Developers can verify fixes by checking the CI artifacts on GitHub Actions. The `latest/edge` channel on Snap also provides the most recent development version for Linux [CONTRIBUTING.md:37-39]().

---

## Next Steps

*   For detailed environment setup with platform-specific troubleshooting, see [Setting Up Development Environment](#6.1)
*   For deep technical details on module organization and design patterns, see [Code Architecture Deep Dive](#6.2)
*   For code style guidelines and PR submission process, see [Contributing Guidelines](#6.3)

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [buzz/__version__.py](buzz/__version__.py)
- [buzz/cli.py](buzz/cli.py)
- [docs/docs/cli.md](docs/docs/cli.md)
- [docs/docs/faq.md](docs/docs/faq.md)
- [pyproject.toml](pyproject.toml)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This page provides step-by-step instructions for setting up a local development environment to build and run Buzz from source code. It covers prerequisites, dependency installation, and platform-specific configuration for Linux, macOS, and Windows.

---

## Development Setup Overview

The following diagram illustrates the workflow for initializing a development environment across different operating systems, mapping the natural language setup steps to the underlying tools and scripts.

**Development Environment Initialization Flow**

```mermaid
flowchart TD
    Start["Developer Machine"]
    Clone["Clone Repository<br/>(git clone --recursive)"]
    InstallUV["Install uv Package Manager<br/>(astral.sh/uv)"]
    SysDeps["Install System Dependencies"]
    
    PlatformCheck{Platform}
    
    LinuxDeps["Linux Dependencies<br/>(apt-get install)<br/>libyaml-dev, libportaudio2,<br/>libxcb-*, ffmpeg"]
    
    MacDeps["macOS Dependencies<br/>(brew install ffmpeg)"]
    
    WinDeps["Windows Dependencies<br/>(choco install make cmake ffmpeg)<br/>VS Build Tools, Vulkan SDK"]
    
    UVSync["Install Python Dependencies<br/>(uv sync)"]
    
    BuildCheck{Platform}
    
    BuildWhisperCpp["Build whisper.cpp<br/>(make buzz/whisper_cpp)"]
    
    WinDLLCopy["Copy DLL Files<br/>(cp -r dll_backup/ buzz/)"]
    
    Run["Run Buzz<br/>(uv run buzz)"]
    
    Start --> Clone
    Clone --> InstallUV
    InstallUV --> SysDeps
    SysDeps --> PlatformCheck
    
    PlatformCheck -->|Linux| LinuxDeps
    PlatformCheck -->|macOS| MacDeps
    PlatformCheck -->|Windows| WinDeps
    
    LinuxDeps --> UVSync
    MacDeps --> UVSync
    WinDeps --> UVSync
    
    UVSync --> BuildCheck
    
    BuildCheck -->|Windows| BuildWhisperCpp
    BuildCheck -->|Linux/macOS| Run
    
    BuildWhisperCpp --> WinDLLCopy
    WinDLLCopy --> Run
```

**Sources:** [CONTRIBUTING.md:43-123](), [pyproject.toml:117-122]()

---

## Prerequisites

### Required Software

| Component | Purpose | Version/Requirement |
|-----------|---------|-------------------|
| Git | Version control | Must support `--recursive` for submodules |
| Python | Runtime environment | `== 3.12.*` (Excluded: 3.13) [pyproject.toml:7]() |
| uv | Dependency management | Latest from [astral.sh](https://astral.sh/uv) |
| CMake | Building native extensions | `>= 4.2.0, < 5` [pyproject.toml:75]() |
| FFmpeg | Audio/video processing | Required for all backends |

**Sources:** [pyproject.toml:7](), [pyproject.toml:75](), [CONTRIBUTING.md:43-123]()

---

## Platform-Specific Setup

### Linux (Ubuntu/Debian)

#### 1. Clone and uv Installation
```bash
git clone --recursive https://github.com/chidiwilliams/buzz.git
cd buzz
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### 2. System Dependencies
Install required libraries for Qt6 X11 integration, audio handling, and media processing:
```bash
sudo apt-get install --no-install-recommends \
  libyaml-dev libtbb-dev libxkbcommon-x11-0 libxcb-icccm4 libxcb-image0 \
  libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 libxcb-xinerama0 \
  libxcb-shape0 libxcb-cursor0 libportaudio2 gettext libpulse0 ffmpeg
```
*Note: For Ubuntu < 24.04, also install `libegl1-mesa`.* [CONTRIBUTING.md:54-54]()

#### 3. Python Environment and Run
```bash
uv sync
uv run buzz
```
This command resolves dependencies from `pyproject.toml`, including `PyQt6==6.9.1` [pyproject.toml:14]() and `faster-whisper>=1.2.1` [pyproject.toml:25]().

**Sources:** [CONTRIBUTING.md:45-58](), [pyproject.toml:11-30]()

---

### macOS

#### 1. Setup
```bash
git clone --recursive https://github.com/chidiwilliams/buzz.git
cd buzz
brew install uv ffmpeg
```

#### 2. Architecture-Specific Dependencies
Buzz uses platform markers in `pyproject.toml` to handle the transition between Intel and Apple Silicon.

**macOS Dependency Mapping**

```mermaid
graph LR
    subgraph "macOS Intel (x86_64)"
        IntelTorch["torch==2.2.2<br/>torchaudio==2.2.2<br/>ctranslate2==4.3.1"]
    end
    
    subgraph "macOS ARM (arm64)"
        ARMTorch["torch==2.8.0<br/>torchaudio==2.8.0<br/>ctranslate2>=4.6.2"]
        ARMBits["bitsandbytes==0.49.0"]
    end
    
    subgraph "pyproject.toml Logic"
        MarkerIntel["sys_platform == 'darwin' and<br/>platform_machine == 'x86_64'"]
        MarkerARM["sys_platform == 'darwin' and<br/>platform_machine == 'arm64'"]
    end
    
    MarkerIntel --> IntelTorch
    MarkerARM --> ARMTorch
    MarkerARM --> ARMBits
```

**Sources:** [pyproject.toml:35-42](), [pyproject.toml:128-128]()

---

### Windows

Windows setup requires a C++ compiler for `whisper.cpp` and specific DLL management.

#### 1. Build Tools Installation
1. Install [Chocolatey](https://chocolatey.org/install).
2. Install tools: `choco install make cmake ffmpeg` [CONTRIBUTING.md:96-97]().
3. Install **Visual Studio 2022 Build Tools** with the "Desktop development with C++" workload [CONTRIBUTING.md:98-98]().
4. Add `nmake` to PATH (usually in `VC\Tools\MSVC\...bin\Hostx64\x86`) [CONTRIBUTING.md:99-99]().
5. Install **Vulkan SDK** from [vulkan.lunarg.com](https://vulkan.lunarg.com/sdk/home) [CONTRIBUTING.md:100-100]().

#### 2. Source Setup and Compilation
```powershell
git clone --recursive https://github.com/chidiwilliams/buzz.git
cd buzz
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
uv sync
uv run make buzz/whisper_cpp
cp -r .\dll_backup\ .\buzz\
uv run buzz
```

**Sources:** [CONTRIBUTING.md:88-108](), [pyproject.toml:72-72]()

---

## GPU Acceleration Setup

### NVIDIA GPU (Linux/Windows)
Buzz targets CUDA 12.9 compatibility [pyproject.toml:30]().

*   **Linux:** If `libcudnn_ops_infer.so.8` is not found, export the path:
    `export LD_LIBRARY_PATH=/path/to/buzz/.venv/lib/python3.12/site-packages/nvidia/cudnn/lib/:$LD_LIBRARY_PATH` [CONTRIBUTING.md:70-70]().
*   **Windows:** To enable GPU support for source builds, manually add the CUDA-indexed torch:
    `uv add --index https://download.pytorch.org/whl/cu128 torch==2.7.1+cu128 torchaudio==2.7.1+cu128` [CONTRIBUTING.md:117-117]().

### Non-NVIDIA GPU (Whisper.cpp)
Acceleration for non-NVIDIA cards is achieved via **Vulkan**. Ensure the Vulkan SDK is installed on Linux or Windows to enable this path. [CONTRIBUTING.md:73-76](), [docs/docs/faq.md:41-41]().

**Sources:** [CONTRIBUTING.md:59-76](), [pyproject.toml:132-153](), [docs/docs/faq.md:41-41]()

---

## Project Structure and Entry Point

When running `uv run buzz`, the system follows the entry point defined in `pyproject.toml`.

| Entity | Location | Role |
|--------|----------|------|
| Script Entry | `buzz = "buzz.buzz:main"` | CLI/GUI entry point defined in [pyproject.toml:93]() |
| Version | `buzz/__version__.py` | Application versioning [buzz/__version__.py:1]() |
| CLI Parser | `buzz/cli.py` | Handles `add` command and options [buzz/cli.py:39-46]() |
| App Logic | `buzz/widgets/application.py` | Main Qt application class [buzz/cli.py:23]() |

**Sources:** [pyproject.toml:92-93](), [buzz/cli.py:1-24](), [buzz/__version__.py:1]()

---

# Page: Code Architecture Deep Dive

# Code Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/db/entity/transcription.py](buzz/db/entity/transcription.py)
- [buzz/db/helpers.py](buzz/db/helpers.py)
- [buzz/ffmpeg_video_player.py](buzz/ffmpeg_video_player.py)
- [buzz/model_loader.py](buzz/model_loader.py)
- [buzz/schema.sql](buzz/schema.sql)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/sounddevice_player.py](buzz/sounddevice_player.py)
- [buzz/transcriber/recording_transcriber.py](buzz/transcriber/recording_transcriber.py)
- [buzz/transcriber/whisper_file_transcriber.py](buzz/transcriber/whisper_file_transcriber.py)
- [buzz/transformers_whisper.py](buzz/transformers_whisper.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [buzz/widgets/transcription_record.py](buzz/widgets/transcription_record.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/ffmpeg_video_player_test.py](tests/ffmpeg_video_player_test.py)
- [tests/gui_test.py](tests/gui_test.py)
- [tests/transformers_transcriber_test.py](tests/transformers_transcriber_test.py)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



This page provides technical implementation details for developers working on the Buzz codebase. It covers module organization, design patterns, threading architecture, type system usage, and testing strategies.

---

## Module Organization

The codebase follows a layered architecture with clear separation between UI, business logic, and data layers.

```mermaid
graph TB
    subgraph "buzz/ - Application Root"
        BuzzPy["buzz.py<br/>Entry point, bootstrap"]
        Assets["assets.py<br/>Resource paths"]
        CUDASetup["cuda_setup.py<br/>GPU initialization"]
    end
    
    subgraph "buzz/widgets/ - UI Layer"
        Application["application.py<br/>QApplication subclass"]
        MainWindow["main_window.py<br/>Primary window"]
        TaskTable["transcription_tasks_table_widget.py<br/>Task management table"]
        Viewer["transcription_viewer/<br/>Transcript editor"]
        Recorder["recording_transcriber/<br/>Live recording UI"]
    end
    
    subgraph "buzz/db/ - Data Layer"
        DB["db.py<br/>Database setup"]
        
        subgraph "dao/"
            TranscriptionDAO["transcription_dao.py<br/>CRUD operations"]
            SegmentDAO["transcription_segment_dao.py<br/>Segment CRUD"]
        end
        
        subgraph "entity/"
            TranscriptionEntity["transcription.py<br/>@dataclass model"]
        end
        
        subgraph "service/"
            TranscriptionService["transcription_service.py<br/>Business logic facade"]
        end
    end
    
    subgraph "buzz/transcriber/ - Transcription Engine"
        Transcriber["transcriber.py<br/>Core types, Task, Segment"]
        FileTranscriber["file_transcriber.py<br/>File processing"]
        QueueWorker["../file_transcriber_queue_worker.py<br/>Background thread worker"]
        Backends["Backend implementations<br/>(whisper, faster_whisper, etc)"]
    end
    
    subgraph "buzz/settings/ - Configuration"
        Settings["settings.py<br/>QSettings wrapper"]
        Shortcuts["shortcuts.py<br/>Keyboard shortcuts"]
    end
    
    subgraph "buzz/ - Core Utilities"
        ModelLoader["model_loader.py<br/>Model download, caching"]
        Transformers["transformers_whisper.py<br/>HF Pipeline implementation"]
    end
    
    BuzzPy --> Application
    Application --> MainWindow
    Application --> DB
    MainWindow --> TaskTable
    MainWindow --> TranscriptionService
    TranscriptionService --> TranscriptionDAO
    MainWindow --> QueueWorker
    QueueWorker --> Backends
    Settings --> Application
```

**Key architectural principles:**

| Layer | Responsibility | Key Classes |
|-------|---------------|-------------|
| **UI Layer** | Qt widgets, user interaction, signal/slot coordination | `MainWindow`, `TranscriptionTasksTableWidget`, `Application` |
| **Business Logic** | Domain logic, orchestration, validation | `TranscriptionService`, `FileTranscriberQueueWorker` |
| **Data Layer** | Persistence, CRUD operations, database queries | `TranscriptionDAO`, `TranscriptionSegmentDAO` |
| **Engine Layer** | Transcription backends, model loading, audio processing | `WhisperFileTranscriber`, `RecordingTranscriber`, `ModelLoader` |
| **Configuration** | Settings persistence, user preferences | `Settings`, `Shortcuts` |

Sources: [buzz/buzz.py:59-109](), [buzz/widgets/application.py:26-97](), [buzz/widgets/main_window.py:56-167](), [buzz/db/service/transcription_service.py:1-80]()

---

## Design Patterns

### DAO (Data Access Object) Pattern

The codebase uses a DAO pattern to decouple the business logic from the SQLite persistence layer.

```mermaid
classDiagram
    class TranscriptionDAO {
        +insert(transcription)
        +update(transcription)
        +find_by_id(id)
        +update_transcription_progress(id, progress)
        +update_transcription_as_completed(id)
    }
    
    class TranscriptionSegmentDAO {
        +get_segments(transcription_id)
        +delete_segments(transcription_id)
    }
    
    class TranscriptionService {
        -transcription_dao: TranscriptionDAO
        -segment_dao: TranscriptionSegmentDAO
        +create_transcription(task)
        +get_transcription_segments(id)
    }
    
    TranscriptionService --> TranscriptionDAO
    TranscriptionService --> TranscriptionSegmentDAO
```

The `TranscriptionDAO` handles low-level SQL operations for the `transcription` table [buzz/widgets/application.py:16-16](), while `TranscriptionService` provides a high-level API for the UI [buzz/widgets/main_window.py:73-74]().

Sources: [buzz/widgets/application.py:16-19](), [buzz/db/service/transcription_service.py:1-80]()

### Qt Signals and Slots

Buzz uses Qt's signal/slot mechanism for decoupled communication, especially for background thread updates:

| Class | Signal | Purpose |
|-------|--------|---------|
| `RecordingTranscriber` | `transcription(str)` | Emits real-time text during recording [buzz/transcriber/recording_transcriber.py:38-38]() |
| `RecordingTranscriber` | `amplitude_changed(float)` | Updates the audio visualizer [buzz/transcriber/recording_transcriber.py:41-41]() |
| `FileTranscriberQueueWorker` | `task_progress(UUID, float)` | Updates progress bar in the task table [buzz/widgets/main_window.py:141-141]() |
| `MainWindow` | `transcriptions_updated(UUID)` | Triggers UI refresh when data changes [buzz/widgets/main_window.py:58-58]() |

Sources: [buzz/transcriber/recording_transcriber.py:37-43](), [buzz/widgets/main_window.py:56-152]()

---

## Threading Architecture

Buzz employs a multi-threaded design to prevent UI blocking during heavy AI transcription tasks.

```mermaid
graph TB
    subgraph "Main Thread (UI Thread)"
        MainLoop["QApplication.exec()"]
        MainWindow["MainWindow"]
        Signals["on_task_progress()<br/>on_task_completed()"]
    end
    
    subgraph "Worker Thread (QThread)"
        TranscriberThread["QThread<br/>transcriber_thread"]
        QueueWorker["FileTranscriberQueueWorker"]
    end
    
    subgraph "Process Space"
        WhisperProc["multiprocessing.Process<br/>WhisperFileTranscriber.transcribe"]
    end
    
    MainWindow -->|"start()"| TranscriberThread
    QueueWorker -->|"moveToThread()"| TranscriberThread
    QueueWorker -->|"spawn"| WhisperProc
    WhisperProc -->|"Pipe"| QueueWorker
    QueueWorker -->|"emit signal"| Signals
```

**Key Implementation Details:**
- **Queue Worker:** The `FileTranscriberQueueWorker` runs in a dedicated `QThread` to manage the transcription queue [buzz/widgets/main_window.py:135-152]().
- **Process Isolation:** For file transcription, Buzz spawns a `multiprocessing.Process` to execute the actual Whisper engine [buzz/transcriber/whisper_file_transcriber.py:87-92](). This prevents the Global Interpreter Lock (GIL) from impacting UI responsiveness and allows for clean cancellation by terminating the process.
- **Inter-process Communication:** A `multiprocessing.Pipe` is used to send progress and segments from the child transcription process back to the worker thread [buzz/transcriber/whisper_file_transcriber.py:85-88]().

Sources: [buzz/widgets/main_window.py:134-153](), [buzz/transcriber/whisper_file_transcriber.py:76-144]()

---

## Type System and Design Entities

Buzz uses Python enums and dataclasses to define the domain model and ensure type safety across the transcription pipeline.

### Model and Task Definitions

| Code Entity | Type | Purpose |
|-------------|------|---------|
| `ModelType` | `Enum` | Defines backends: WHISPER, FASTER_WHISPER, HUGGING_FACE, etc. [buzz/model_loader.py:176-182]() |
| `WhisperModelSize` | `Enum` | Standard Whisper sizes (tiny to large-v3-turbo) [buzz/model_loader.py:127-142]() |
| `TranscriptionOptions` | `Dataclass` | Container for language, task type, and model settings [buzz/transcriber/transcriber.py:29-29]() |
| `FileTranscriptionTask` | `Dataclass` | Represents a single file job in the queue [buzz/widgets/main_window.py:32-32]() |

Sources: [buzz/model_loader.py:127-191](), [buzz/transcriber/transcriber.py:28-30]()

---

## Model Management System

The `ModelLoader` handles the lifecycle of AI models, including downloading from HuggingFace and local caching.

```mermaid
graph LR
    subgraph "Remote Space"
        HF["HuggingFace Hub"]
        OpenAI["OpenAI API"]
    end

    subgraph "Local Code Space"
        ML["model_loader.py"]
        TTrans["transformers_whisper.py"]
        FW["faster_whisper"]
    end

    subgraph "Storage Space"
        Cache["user_cache_dir/Buzz/models"]
    end

    ML -->|"requests/snapshot_download"| HF
    ML -->|"cache check"| Cache
    TTrans -->|"AutoModelForSpeechSeq2Seq"| Cache
    FW -->|"WhisperModel"| Cache
```

**Platform Specifics:**
- **Windows Symlinks:** On Windows, `huggingface_hub` is patched to use file copying instead of symlinks if Developer Mode is disabled [buzz/model_loader.py:76-115]().
- **SSL Injection:** Uses `truststore` to inject system certificate stores (macOS Keychain/Windows Store) to handle corporate proxies [buzz/model_loader.py:20-29]().

Sources: [buzz/model_loader.py:13-123](), [buzz/transformers_whisper.py:13-18]()

---

## Testing Approach

Buzz utilizes `pytest` with `pytest-qt` for integration and GUI testing.

**Key Testing Patterns:**
- **Mocking Audio:** The `sounddevice` library is mocked to simulate audio input without hardware [tests/gui_test.py:42-49]().
- **GUI Automation:** `qtbot` is used to simulate clicks, text entry, and wait for signals [tests/gui_test.py:105-107]().
- **Process Isolation:** Tests often set the multiprocessing start method to `spawn` on Linux to match production behavior [tests/gui_test.py:35-39]().
- **Coverage:** Coverage is tracked while omitting third-party components like `whisper_cpp` or `demucs` [.coveragerc:1-9]().

Sources: [tests/gui_test.py:1-110](), [.coveragerc:1-20]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [.pylintrc](.pylintrc)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [buzz/locale/ca_ES/LC_MESSAGES/buzz.po](buzz/locale/ca_ES/LC_MESSAGES/buzz.po)
- [buzz/locale/es_ES/LC_MESSAGES/buzz.po](buzz/locale/es_ES/LC_MESSAGES/buzz.po)
- [docs/docs/faq.md](docs/docs/faq.md)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This guide explains how to contribute to the Buzz project through code contributions, translations, and other improvements. For setting up your development environment, see [6.1 Setting Up Development Environment]().

## Overview of Contribution Process

The typical workflow for contributing to Buzz follows a standard fork-and-pull model. Contributors are encouraged to open an issue before starting significant work to ensure alignment with the project's goals.

**Contribution Workflow**

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Clone["Clone to Local"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Code["Write Code/Translation"]
    Code --> Test["Run Tests & Linting"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review -->|Changes Requested| Code
    Review -->|Approved| Merge["Merge to main"]
    Merge --> CI["CI Builds & Tests"]
    CI --> Deploy["Auto-deploy to edge/dev"]
```

Sources: [CONTRIBUTING.md:1-18](), [CONTRIBUTING.md:43-108]()

## Code Contributions

### Finding Issues to Work On

1. Browse the [GitHub Issues](https://github.com/chidiwilliams/buzz/issues) page.
2. Look for issues labeled `good first issue` for beginner-friendly tasks.
3. Provide details when reporting new issues, including Buzz version, OS, reproduction steps, and specific model settings used [CONTRIBUTING.md:24-27]().

### Pull Request Guidelines

When submitting a pull request:

1. **Fork and branch**: Create a feature branch from `main` in your fork.
2. **Make focused changes**: Keep PRs small and focused on a single feature or fix.
3. **Follow code style**: Buzz uses `pylint` for code quality [ .pylintrc:1-5]().
4. **Write tests**: Add tests for new functionality to maintain the stability of the transcription engine.

**Key Components for Contributions**

| Component | Role | Source Pointer |
|-----------|------|----------------|
| UI Widgets | Frontend elements (Qt6) | `buzz/widgets/` |
| Transcriber | Backend logic for Whisper/Faster Whisper | `buzz/transcriber/` |
| Internationalization | Locale files (.po) | `buzz/locale/` |
| Packaging | Snapcraft configuration | `snap/snapcraft.yaml` |

Sources: [CONTRIBUTING.md:1-123](), [snap/snapcraft.yaml:68-152]()

## Code Style and Quality

### Linting and Formatting

Buzz uses `pylint` to maintain code quality. Some rules, such as missing docstrings, are currently disabled to streamline development [ .pylintrc:2-5]().

### Hardware-Specific Dependencies

When contributing code that touches the transcription backends, ensure compatibility with the various hardware acceleration paths:
* **Linux**: Support for Nvidia GPUs via CUDA 12, cuBLAS, and cuDNN [CONTRIBUTING.md:59-62]().
* **Windows**: GPU support is bundled in the `.exe` but requires specific torch versions for source builds [CONTRIBUTING.md:115-119]().
* **macOS**: CoreML and Metal support via `whisper.cpp`.

Sources: [CONTRIBUTING.md:59-76](), [CONTRIBUTING.md:111-123]()

## Adding Translations

Buzz supports a wide range of languages through the gettext internationalization system. Contributing translations is one of the most impactful ways to help the project.

### Translation Workflow

**Translation Logic Space to Code Entity Space**

```mermaid
graph LR
    subgraph "Translation Workflow"
        User["Translator"] -- "1. Run" --> Cmd["make translation_po locale=[locale]"]
        Cmd -- "2. Edits" --> PO["buzz/locale/[locale]/LC_MESSAGES/buzz.po"]
        PO -- "3. Compile" --> MO["buzz/locale/[locale]/LC_MESSAGES/buzz.mo"]
    end

    subgraph "Code Entities"
        PO --> |"Contains"| msgid["msgid (Source String)"]
        PO --> |"Contains"| msgstr["msgstr (Translated String)"]
        MO --> |"Loaded by"| Gettext["Python gettext module"]
    end
```

Sources: [CONTRIBUTING.md:3-18](), [buzz/locale/es_ES/LC_MESSAGES/buzz.po:6-18]()

### Step-by-Step Translation Process

1. **Generate the template file**:
   Run `make translation_po locale=[locale]`. The `[locale]` format is `language[_script][_country]` (e.g., `en_US`, `ca_ES`) [CONTRIBUTING.md:7-14]().
2. **Fill in translations**:
   Open the `.po` file in `buzz/locale/[locale]/LC_MESSAGES/buzz.po` and fill in the `msgstr` fields [CONTRIBUTING.md:16]().
3. **Compile translations**:
   Run `make translation_mo` to generate the binary `.mo` files used by the application [CONTRIBUTING.md:17]().
4. **Test**:
   Run the application and switch the UI language in Preferences.

### Example Translation File Structure
Files like `buzz/locale/ca_ES/LC_MESSAGES/buzz.po` map source strings to localized versions:
* `msgid "Import URL"` -> `msgstr "URL d'importació"` [buzz/locale/ca_ES/LC_MESSAGES/buzz.po:21-22]()
* `msgid "Cancel"` -> `msgstr "Cancel·lar"` [buzz/locale/ca_ES/LC_MESSAGES/buzz.po:41-42]()

Sources: [CONTRIBUTING.md:5-18](), [buzz/locale/ca_ES/LC_MESSAGES/buzz.po:20-43]()

## Reporting Issues and Troubleshooting

### Log Collection
When reporting issues, logs are essential for debugging. They can be found at:
* **Linux**: Standard output in the terminal [CONTRIBUTING.md:31]().
* **macOS**: `~/Library/Logs/Buzz` [CONTRIBUTING.md:32]().
* **Windows**: `%USERPROFILE%\AppData\Local\Buzz\Buzz\Logs` [CONTRIBUTING.md:33]().

### Testing Development Versions
Before submitting a bug report, check if the issue persists in the latest edge version:
* **Linux (Snap)**: `snap install buzz --channel latest/edge` [CONTRIBUTING.md:39]().
* **Other Platforms**: Download artifacts from the latest successful [GitHub Actions build](https://github.com/chidiwilliams/buzz/actions/workflows/ci.yml) [CONTRIBUTING.md:37]().

Sources: [CONTRIBUTING.md:20-40](), [docs/docs/faq.md:76-88]()

## Release Process

Buzz uses a CI/CD pipeline powered by GitHub Actions and Snapcraft for automated distribution.

**Release Pipeline Architecture**

```mermaid
flowchart TD
    subgraph "Source Control"
        Tag["Git Tag (v*.*.*)"]
        Main["Main Branch"]
    end

    subgraph "CI Pipeline (.github/workflows/)"
        Tag --> Release["ci.yml (Production Release)"]
        Main --> Edge["snapcraft.yml (Edge Release)"]
    end

    subgraph "Distribution"
        Release --> PyPI["PyPI Package"]
        Release --> Assets["GitHub Release Assets (EXE, DMG)"]
        Edge --> SnapEdge["Snap Store (edge channel)"]
        Release --> SnapStable["Snap Store (stable channel)"]
    end

    subgraph "Code Components"
        uv["uv (Package Manager)"]
        snapcraft["snapcraft.yaml (Build Config)"]
    end

    uv --> Release
    snapcraft --> SnapEdge
```

Sources: [.github/workflows/snapcraft.yml:1-107](), [snap/snapcraft.yaml:1-21]()

### Snap Distribution
The Snap package is built using `core24` and the `uv` plugin [snap/snapcraft.yaml:5-70](). It bundles critical dependencies like `ffmpeg`, `portaudio`, and `libvulkan1` to ensure offline functionality [snap/snapcraft.yaml:95-115]().

Sources: [snap/snapcraft.yaml:1-200](), [.github/workflows/snapcraft.yml:1-107]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [buzz/cuda_setup.py](buzz/cuda_setup.py)
- [buzz/db/db.py](buzz/db/db.py)
- [buzz/transcriber/whisper_cpp.py](buzz/transcriber/whisper_cpp.py)
- [buzz/widgets/preferences_dialog/general_preferences_widget.py](buzz/widgets/preferences_dialog/general_preferences_widget.py)
- [buzz/widgets/transcriber/languages_combo_box.py](buzz/widgets/transcriber/languages_combo_box.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/installation.md](docs/docs/installation.md)
- [docs/docs/preferences.md](docs/docs/preferences.md)
- [readme/README.zh_CN.md](readme/README.zh_CN.md)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [tests/transcriber/whisper_cpp_test.py](tests/transcriber/whisper_cpp_test.py)

</details>



This page provides technical solutions for common issues encountered when using or developing Buzz. It covers model management, GPU acceleration, audio device problems, and platform-specific quirks.

## General Troubleshooting Workflow

The following diagram outlines the systematic approach to troubleshooting within the Buzz architecture, mapping high-level issues to specific code entities.

```mermaid
flowchart TD
    Start["Issue Encountered"] --> CheckLogs["Check Log Files
    macOS: ~/Library/Logs/Buzz
    Windows: %USERPROFILE%\AppData\Local\Buzz\Buzz\Logs
    Linux: Terminal output"]
    
    CheckLogs --> IdentifyIssue{"Identify Issue Category"}
    
    IdentifyIssue --> ModelIssue["Model/Backend Issue"]
    IdentifyIssue --> AudioIssue["Audio Device Issue"]
    IdentifyIssue --> PerformanceIssue["Performance/GPU Issue"]
    IdentifyIssue --> PlatformIssue["Platform-Specific Issue"]
    
    ModelIssue --> CheckModelCache["Check BUZZ_MODEL_ROOT
    [buzz/model_loader.py:103-108]"]
    AudioIssue --> CheckDevices["Check sounddevice.query_devices()
    [buzz/widgets/audio_devices_combo_box.py]"]
    PerformanceIssue --> CheckEnvVars["Check env variables:
    BUZZ_FORCE_CPU, BUZZ_REDUCE_GPU_MEMORY
    [docs/docs/preferences.md:91-118]"]
    
    CheckModelCache --> ModelSolutions["Solutions:
    - Delete corrupt models via TranscriptionModel.delete_local_file()
    - Verify file size vs WHISPER_MODEL_SIZES
    [buzz/model_loader.py:140-153]"]
    
    CheckDevices --> AudioSolutions["Solutions:
    - Verify permissions for PaErrorCode-9999
    - Check system microphone settings
    [docs/docs/faq.md:52-61]"]
    
    CheckEnvVars --> PerfSolutions["Solutions:
    - Set BUZZ_WHISPERCPP_N_THREADS
    - Check IS_VULKAN_SUPPORTED
    [buzz/transcriber/whisper_cpp.py:13-32]"]
    
    ModelSolutions --> TestFix["Test Fix"]
    AudioSolutions --> TestFix
    PerfSolutions --> TestFix
    
    TestFix --> Resolved{"Issue Resolved?"}
    Resolved -->|"No"| ReportIssue["Report Issue on GitHub
    Include logs, ModelType, and OS details
    [CONTRIBUTING.md:20-38]"]
```

Sources: [buzz/model_loader.py:103-108](), [buzz/model_loader.py:140-153](), [buzz/transcriber/whisper_cpp.py:13-32](), [docs/docs/faq.md:52-61](), [CONTRIBUTING.md:20-38]()

## Model and Backend Issues

### Model Cache and Storage
Models are stored in a platform-specific directory managed by `platformdirs` [buzz/model_loader.py:103-108]().

| Platform | Default Path | Environment Variable |
| :--- | :--- | :--- |
| **Linux** | `~/.cache/Buzz` | `BUZZ_MODEL_ROOT` |
| **macOS** | `~/Library/Caches/Buzz` | `BUZZ_MODEL_ROOT` |
| **Windows** | `%USERPROFILE%\AppData\Local\Buzz\Buzz\Cache` | `BUZZ_MODEL_ROOT` |

### Model Corruption and Validation
Buzz validates Whisper models by comparing the local file size against `WHISPER_MODEL_SIZES` [buzz/model_loader.py:140-153](). If a file is less than 95% of its expected size, it is considered incomplete [buzz/model_loader.py:389-439]().

**Solution**:
1. Open `Help -> Preferences -> Models`.
2. Click `Show file location` [docs/docs/faq.md:6-15]().
3. Delete the problematic model folder and restart the download.

### Whisper.cpp Subprocess Errors
The `WhisperCpp` backend executes a `whisper-cli` subprocess [buzz/transcriber/whisper_cpp.py:35-45](). If it fails:
- **Audio Format**: `whisper-cli` requires 16kHz mono WAV. Buzz attempts to convert using `ffmpeg` [buzz/transcriber/whisper_cpp.py:64-94](). Ensure `ffmpeg` is in your `PATH`.
- **JSON Output**: It generates a temporary `.json` file for results [buzz/transcriber/whisper_cpp.py:175-183](). Permission issues in the source folder can cause failures.

Sources: [buzz/model_loader.py:103-108](), [buzz/model_loader.py:140-153](), [buzz/transcriber/whisper_cpp.py:35-94](), [docs/docs/faq.md:6-15]()

## GPU Acceleration and Performance

### Vulkan Support (Whisper.cpp)
Whisper.cpp uses Vulkan for acceleration on non-NVIDIA GPUs [docs/docs/faq.md:41](). Buzz detects support by attempting to create a Vulkan instance [buzz/transcriber/whisper_cpp.py:13-32]().

**Requirements**:
- **Windows/Linux**: Vulkan 1.2 or higher [buzz/transcriber/whisper_cpp.py:26-27]().
- **macOS**: Intel Macs use Vulkan; Apple Silicon uses CoreML [buzz/transcriber/whisper_cpp.py:25-26]().

### NVIDIA GPU Support (Faster Whisper)
Faster Whisper requires CUDA 12, cuBLAS, and cuDNN [CONTRIBUTING.md:59-63]().

**Common Linux Error**: `Could not load library libcudnn_ops_infer.so.8`
**Solution**: Add the library path to `LD_LIBRARY_PATH` [CONTRIBUTING.md:64-71]():
```bash
export LD_LIBRARY_PATH=/path/to/buzz/.venv/lib/python3.12/site-packages/nvidia/cudnn/lib/:$LD_LIBRARY_PATH
```

### Performance Optimization Environment Variables
Advanced users can tune performance via environment variables [docs/docs/preferences.md:91-118]():

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `BUZZ_WHISPERCPP_N_THREADS` | `CPU_CORES / 2` | Number of threads for Whisper.cpp [buzz/transcriber/whisper_cpp.py:108](). |
| `BUZZ_FORCE_CPU` | `false` | Disables GPU acceleration [buzz/transcriber/whisper_cpp.py:122-124](). |
| `BUZZ_REDUCE_GPU_MEMORY` | `false` | Uses 8-bit quantization for Faster Whisper/HuggingFace [docs/docs/preferences.md:112](). |

Sources: [buzz/transcriber/whisper_cpp.py:13-32](), [CONTRIBUTING.md:59-71](), [docs/docs/preferences.md:91-118](), [docs/docs/faq.md:41]()

## Audio Device Issues

### PaErrorCode-9999 (Unanticipated Host Error)
This error usually indicates that the OS is blocking microphone access [docs/docs/faq.md:52-61]().

**Fixes**:
- **Windows**: Check `Settings -> Privacy -> Microphone`. Ensure "Allow apps to access your microphone" is ON.
- **Antivirus**: Some antivirus software blocks microphone access for unsigned apps.

### System Audio Capture
Buzz cannot capture system audio directly; it requires a virtual loopback device [docs/docs/faq.md:22-31]().

| OS | Recommended Tool |
| :--- | :--- |
| **macOS** | [BlackHole](https://github.com/ExistentialAudio/BlackHole) |
| **Windows** | [VB CABLE](https://vb-audio.com/Cable/) |
| **Linux** | PulseAudio Volume Control (`pavucontrol`) |

Sources: [docs/docs/faq.md:22-31](), [docs/docs/faq.md:52-61]()

## Installation and Platform Quirks

### Windows Symlink Issues
During installation or model loading, Windows users may see "A required privilege is not held by the user".
**Solution**: Run Buzz as Administrator or enable "Developer Mode" in Windows Settings to allow symlink creation.

### Linux Snap Permissions
Snap installations are strictly confined [snap/snapcraft.yaml:19](). To allow Buzz to save API keys in the system keyring:
```bash
sudo snap connect buzz:password-manager-service
```

### Flatpak Theme Issues
If Buzz does not follow the system theme on Linux (Flatpak):
```bash
gsettings set org.gnome.desktop.interface gtk-theme Adwaita-dark
gsettings set org.gnome.desktop.interface color-scheme prefer-dark
```

Sources: [docs/docs/installation.md:34](), [docs/docs/faq.md:89-98](), [snap/snapcraft.yaml:19]()

## Troubleshooting System Architecture

The following diagram maps common failure points to the underlying code components responsible for handling them.

```mermaid
graph TD
    subgraph "External Dependencies"
        FFMPEG["ffmpeg.exe / ffmpeg"]
        VULKAN_SDK["Vulkan SDK / libvulkan.so"]
        CUDA["CUDA 12 / cuDNN"]
    end

    subgraph "Buzz Core Entities"
        MW["MainWindow [buzz/widgets/main_window.py]"]
        TL["TranscriptionModel [buzz/model_loader.py]"]
        WCPP["WhisperCpp [buzz/transcriber/whisper_cpp.py]"]
        FW["FasterWhisperTranscriber"]
        MD["ModelDownloader [buzz/model_loader.py]"]
    end

    MW -- "Failed to load" --> TL
    TL -- "Missing File" --> MD
    WCPP -- "Missing/Old" --> FFMPEG
    WCPP -- "No GPU" --> VULKAN_SDK
    FW -- "Library Error" --> CUDA

    subgraph "Troubleshooting Actions"
        A1["Check BUZZ_MODEL_ROOT"]
        A2["Verify ffmpeg in PATH"]
        A3["Check LD_LIBRARY_PATH"]
    end

    MD -.-> A1
    WCPP -.-> A2
    CUDA -.-> A3
```

Sources: [buzz/model_loader.py:103-108](), [buzz/transcriber/whisper_cpp.py:64-94](), [CONTRIBUTING.md:64-71]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [buzz/__version__.py](buzz/__version__.py)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/db/db.py](buzz/db/db.py)
- [buzz/locale/ca_ES/LC_MESSAGES/buzz.po](buzz/locale/ca_ES/LC_MESSAGES/buzz.po)
- [buzz/locale/es_ES/LC_MESSAGES/buzz.po](buzz/locale/es_ES/LC_MESSAGES/buzz.po)
- [buzz/model_loader.py](buzz/model_loader.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/transcriber/recording_transcriber.py](buzz/transcriber/recording_transcriber.py)
- [buzz/transcriber/whisper_cpp.py](buzz/transcriber/whisper_cpp.py)
- [buzz/transcriber/whisper_file_transcriber.py](buzz/transcriber/whisper_file_transcriber.py)
- [buzz/transformers_whisper.py](buzz/transformers_whisper.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [buzz/widgets/transcriber/languages_combo_box.py](buzz/widgets/transcriber/languages_combo_box.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/preferences.md](docs/docs/preferences.md)
- [pyproject.toml](pyproject.toml)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [tests/gui_test.py](tests/gui_test.py)
- [tests/transcriber/whisper_cpp_test.py](tests/transcriber/whisper_cpp_test.py)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



This glossary defines technical terms, domain concepts, and implementation details specific to the Buzz codebase. It serves as a reference for engineers to understand the interaction between high-level transcription concepts and the underlying Python and C++ logic.

## Core Concepts & Backends

### ASR (Automatic Speech Recognition)
The core functionality of Buzz. The system supports multiple backends for converting speech to text, encapsulated within the `ModelType` enum and various transcriber classes.

*   **Whisper**: The original OpenAI Python implementation. Uses `openai-whisper` and requires `torch`.
    *   *Implementation*: `ModelType.WHISPER` [buzz/model_loader.py:177]().
*   **Faster Whisper**: A reimplementation of Whisper using `CTranslate2`, a fast inference engine for Transformer models. It is significantly more memory-efficient than the original.
    *   *Implementation*: `ModelType.FASTER_WHISPER` [buzz/model_loader.py:180]().
*   **Whisper.cpp**: A high-performance C++ port of Whisper. Buzz interacts with it by building a shared library and using C bindings or CLI wrappers. It supports hardware acceleration via Vulkan and CoreML.
    *   *Implementation*: `ModelType.WHISPER_CPP` [buzz/model_loader.py:178](), `WhisperCpp` class [buzz/transcriber/whisper_cpp.py]().
*   **Hugging Face**: Allows loading arbitrary Whisper-compatible models from the Hugging Face Hub, supporting `transformers` and `PEFT` (Parameter-Efficient Fine-Tuning).
    *   *Implementation*: `ModelType.HUGGING_FACE` [buzz/model_loader.py:179](), `TransformersTranscriber` [buzz/transformers_whisper.py:26]().

### Model Size
Refers to the parameter count of the Whisper model. Buzz supports sizes from `tiny` to `large-v3-turbo`.
*   *Code Pointer*: `WhisperModelSize` enum [buzz/model_loader.py:127-142]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **VAD** | Voice Activity Detection. Used to filter out silence before processing audio. Buzz uses Silero VAD. | [Makefile:74](), [buzz/transcriber/recording_transcriber.py:172]() |
| **MMS** | Multilingual Model Speech. Meta's model family supporting 1000+ languages. | [buzz/model_loader.py:27](), [buzz/transcriber/whisper_file_transcriber.py:25]() |
| **STT** | Speech-to-Text. Synonymous with ASR in this context. | General Domain |
| **SRT/VTT** | Subtitle formats exported by Buzz. | [buzz/transcriber/transcriber.py:28]() |
| **PEFT** | Parameter-Efficient Fine-Tuning. Used to load "adapter" models on top of base Whisper. | [pyproject.toml:29](), [docs/docs/faq.md:42]() |
| **Quantization** | Reducing model weights (e.g., to 8-bit) to save VRAM. | [buzz/transcriber/recording_transcriber.py:126]() |

---

## UI & Qt Patterns

### Signals and Slots
The primary mechanism for inter-thread communication in Buzz. Since transcription happens on worker threads, updates (progress, segments) are sent to the UI via `pyqtSignal`.

*   **Example**: `RecordingTranscriber` emits `transcription` and `amplitude_changed` signals to update the live view.
    *   *Code Pointer*: [buzz/transcriber/recording_transcriber.py:38-43]()

### Task Lifecycle
Transcription jobs are managed as `Task` objects.
*   **FileTranscriptionTask**: Represents a background job for a specific file. [buzz/transcriber/transcriber.py:28]()
*   **RecordingTranscriber**: Manages a continuous stream of audio segments. [buzz/transcriber/recording_transcriber.py:37]()

### Natural Language to Code Entity Mapping

The following diagram maps user-facing concepts to their specific implementation classes and file paths.

**System Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Transcribe a File'"]
        B["'Record Microphone'"]
        C["'Change Model'"]
    end

    subgraph "Code Entity Space"
        A --> A1["WhisperFileTranscriber"]
        A1 --- AP["buzz/transcriber/whisper_file_transcriber.py"]
        
        B --> B1["RecordingTranscriber"]
        B1 --- BP["buzz/transcriber/recording_transcriber.py"]
        
        C --> C1["ModelLoader"]
        C1 --- CP["buzz/model_loader.py"]
    end
```
Sources: [buzz/transcriber/whisper_file_transcriber.py:56](), [buzz/transcriber/recording_transcriber.py:37](), [buzz/model_loader.py:118]()

---

## Build & Audio Processing

### Audio Normalization
Buzz uses a standard sample rate of 16,000 Hz (16kHz) for all Whisper models.
*   *Code Pointer*: `SAMPLE_RATE` in `whisper_audio` [buzz/transcriber/recording_transcriber.py:45]()

### Build Artifacts
*   **`whisper_cpp`**: A directory created during the build process containing `whisper-cli` and `libwhisper` binaries.
    *   *Code Pointer*: [Makefile:60-113]()
*   **`.buzz_complete`**: A marker file used to verify that a model has been fully downloaded to the local cache.
    *   *Code Pointer*: [buzz/model_loader.py:125]()

### Data Flow: Recording to Text
This diagram tracks the flow of audio data from the hardware device through the Qt threading system to the final text output.

**Audio Processing Data Flow**
```mermaid
sequenceDiagram
    participant HW as "SoundDevice (Hardware)"
    participant RT as "RecordingTranscriber (Thread)"
    participant ML as "Model (Whisper/Faster-Whisper)"
    participant UI as "MainWindow (UI Thread)"

    HW->>RT: stream_callback(indata) [recording_transcriber.py:167]
    RT->>RT: append to self.queue [recording_transcriber.py:170]
    Note over RT: If queue size > n_batch_samples
    RT->>ML: transcribe(samples) [recording_transcriber.py:129]
    ML-->>RT: returns text string
    RT->>UI: transcription.emit(text) [recording_transcriber.py:38]
    UI->>UI: Update PresentationWindow
```
Sources: [buzz/transcriber/recording_transcriber.py:38-175](), [buzz/widgets/main_window.py]()

---

## Environment Variables

| Variable | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `BUZZ_MODEL_ROOT` | Overrides the default directory where models are stored. | [buzz/model_loader.py:120]() |
| `BUZZ_FORCE_CPU` | Forces the application to ignore CUDA/GPU even if available. | [buzz/transcriber/recording_transcriber.py:88]() |
| `BUZZ_DISABLE_TELEMETRY` | Prevents PostHog/Sentry events from being sent. | [.github/workflows/ci.yml:18]() |
| `BUZZ_REDUCE_GPU_MEMORY` | Enables 8-bit quantization for Faster Whisper. | [buzz/transcriber/recording_transcriber.py:123]() |

Sources: [buzz/model_loader.py:118-121](), [buzz/transcriber/recording_transcriber.py:88-128](), [.github/workflows/ci.yml:18-101]()
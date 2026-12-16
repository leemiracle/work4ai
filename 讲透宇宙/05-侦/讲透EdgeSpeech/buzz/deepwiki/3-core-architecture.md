<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 3 Core Architecture · fetched 2026-11-25 -->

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


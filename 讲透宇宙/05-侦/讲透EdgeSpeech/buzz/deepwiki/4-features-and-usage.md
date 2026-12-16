<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 4 Features and Usage · fetched 2026-11-25 -->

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


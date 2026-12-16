<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- clone/cfg.py
- clone/logic.py
- runapp.bat

</details>



This document provides a technical overview of the Clone Voice system architecture, explaining how different components interact to provide voice cloning functionality. The architecture enables users to perform text-to-speech (TTS) conversion using any voice sample and speech-to-speech (STS) conversion to transform one voice into another.

## System Overview

Clone Voice is built around the XTTS v2 model from Coqui.ai, providing voice cloning capabilities through a web interface. The system processes user requests through a Flask web application which communicates with worker threads that handle voice processing tasks using the XTTS model.

```mermaid
graph TD
    subgraph "User Interface"
        User["User"] --> |"Interacts with"| WebUI["Web Interface (Flask)"]
    end
    
    subgraph "Request Processing"
        WebUI --> |"Submits requests to"| API["Flask API Routes"]
        API --> |"Calls"| Logic["Process Logic"]
        Logic --> |"Creates tasks"| Queues["Processing Queues"]
    end
    
    subgraph "Backend Processing"
        Queues --> |"Consumed by"| Threads["Worker Threads"]
        Threads --> |"Use"| Models["XTTS Models"]
        Models --> |"Save output to"| Storage["File System"]
    end
    
    API --> |"Returns results from"| Storage
    Storage --> |"Delivers to"| WebUI
```

## Core Components

### Web Interface and API Layer

The web interface is implemented as a Flask application in `app.py`, which handles user requests and manages the system's overall operation. Key API endpoints include:

| Endpoint | Purpose | Implementation |
|----------|---------|----------------|
| `/` | Serves the main web interface | [app.py:64-73]() |
| `/tts` | Processes text-to-speech requests | [app.py:240-336]() |
| `/sts` | Processes speech-to-speech requests | [app.py:344-380]() |
| `/upload` | Handles audio file uploads | [app.py:77-113]() |
| `/apitts` | External API for text-to-speech | [app.py:135-231]() |
| `/onoroff` | Controls model loading/unloading | [app.py:386-407]() |

The Flask application initializes necessary components and starts worker threads during startup:

```mermaid
flowchart TD
    Start["Application Start"] --> |"Initialize"| Config["Load Configuration"]
    Config --> |"Create"| Dirs["Create Directories"]
    Dirs --> |"Start"| TTS["TTS Thread"]
    Dirs --> |"If enabled"| STS["STS Thread"]
    TTS --> |"Listen on"| Web["Web Server"]
    STS --> |"Listen on"| Web
```

Sources: [app.py:419-460](), [clone/cfg.py:33-55]()

### Task Queue System

The system uses Python's queue mechanism to manage asynchronous processing:

```mermaid
flowchart LR
    API["API Endpoints"] --> |"Add tasks to"| Q1["q (TTS Queue)"]
    API --> |"Add tasks to"| Q2["q_sts (STS Queue)"]
    Q1 --> |"Processed by"| T1["ttsloop Thread"]
    Q2 --> |"Processed by"| T2["stsloop Thread"]
    T1 --> |"Updates"| R1["global_tts_result"]
    T2 --> |"Updates"| R2["global_sts_result"]
    API --> |"Checks"| R1
    API --> |"Checks"| R2
```

The queues allow the web interface to remain responsive while voice processing tasks run in the background. Each request generates a unique identifier based on the input parameters, which is used to track the task's status.

Sources: [clone/cfg.py:77-83](), [clone/logic.py:44-75](), [clone/logic.py:78-112]()

### Voice Processing Pipelines

#### Text-to-Speech Pipeline

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant API as Flask API
    participant Queue as TTS Queue
    participant Worker as TTS Thread
    participant XTTS as XTTS Model
    participant FS as File System
    
    User->>WebUI: Input text and select voice
    WebUI->>API: POST /tts
    API->>API: Generate unique filename
    API->>API: Check if output exists
    API->>Queue: Add TTS task
    API->>WebUI: Acknowledge request
    
    loop Until complete
        WebUI->>API: Check task status
    end
    
    Worker->>Queue: Get next task
    Worker->>XTTS: Process with XTTS model
    XTTS->>FS: Save generated audio
    Worker->>API: Update global_tts_result
    
    WebUI->>API: Get result
    API->>WebUI: Return audio file path
    WebUI->>User: Play generated audio
```

The TTS pipeline is implemented in the `ttsloop` function, which:
1. Initializes the TTS model with the XTTS v2 configuration
2. Continuously pulls tasks from the queue
3. Processes each task using the TTS model
4. Updates the global result dictionary when complete

Sources: [clone/logic.py:44-75](), [clone/logic.py:115-136]()

#### Speech-to-Speech Pipeline

The STS pipeline converts one voice to another using the `stsloop` function, which:
1. Initializes the voice conversion model
2. Pulls tasks from the STS queue
3. Processes each task using the voice conversion model
4. Updates the global result dictionary when complete

Sources: [clone/logic.py:78-112]()

### File Management System

The system organizes files into several key directories:

```mermaid
graph TD
    Root["Root Directory"] --> Static["static/"]
    Root --> TTS["tts/"]
    Root --> Clone["clone/"]
    Root --> Templates["templates/"]
    
    Static --> VoiceList["voicelist/: Voice samples"]
    Static --> TTSList["ttslist/: Generated audio"]
    Static --> Tmp["tmp/: Temporary files"]
    
    TTS --> Models["XTTS Model files"]
    TTS --> MyModels["mymodels/: Custom models"]
    
    Clone --> Logic["logic.py: Core processing"]
    Clone --> Config["cfg.py: Configuration"]
```

Sources: [clone/cfg.py:33-55]()

## Implementation Details

### Model Management

The system supports both default and custom models:

```mermaid
flowchart TD
    Default["Default XTTS Model"] --> |"Used by"| TTS["TTS Thread"]
    VC["Voice Conversion Model"] --> |"Used by"| STS["STS Thread"]
    
    Custom["Custom Models"] --> |"Loaded by"| LoadModel["load_model() function"]
    LoadModel --> |"Creates"| ModelQueue["Custom model queue"]
    ModelQueue --> |"Processed by"| RunTTS["run_tts() function"]
    
    subgraph "Custom Model Management"
        LoadModel
        ModelQueue
        RunTTS
    end
```

Custom models are stored in the `tts/mymodels` directory and can be loaded on demand through the `/onoroff` endpoint. The `load_model` function initializes the model and starts a dedicated thread to process requests for that model.

Sources: [clone/logic.py:373-406](), [clone/logic.py:407-451]()

### Audio Processing

The system includes several audio processing capabilities:

1. Format conversion using FFmpeg
2. Speech speed adjustment
3. Audio segment merging for handling longer inputs
4. Subtitle synchronization for generating audio from SRT files

```mermaid
flowchart TD
    Input["Input (Text/Audio)"] --> Process["Process Input"]
    Process --> |"Text input"| TTS["TTS Processing"]
    Process --> |"Audio input"| STS["STS Processing"]
    Process --> |"SRT input"| Parse["Parse Subtitles"]
    
    Parse --> Split["Split into Segments"]
    Split --> |"For each segment"| TTS
    TTS --> Segments["Processed Segments"]
    
    Segments --> Merge["merge_audio_segments()"]
    Merge --> Final["Final Audio Output"]
    
    STS --> Final
```

The `merge_audio_segments` function combines multiple audio segments into a single file, maintaining proper timing for subtitle synchronization.

Sources: [clone/logic.py:139-197](), [clone/logic.py:274-301]()

### Configuration System

The configuration system uses:
- Environment variables loaded through the `dotenv` library
- Configuration variables defined in `clone/cfg.py`
- Dynamic configuration updated at runtime

Key configuration options include:

| Configuration | Purpose | Location |
|---------------|---------|----------|
| `WEB_ADDRESS` | Web interface address | `.env` |
| `ENABLE_STS` | Enable/disable STS functionality | `.env` |
| `DEVICE` | CPU or CUDA for processing | `.env` and `cfg.py` |
| `HTTP_PROXY` | Proxy for model downloads | `.env` |
| Directory paths | File storage locations | `cfg.py` |

Sources: [clone/cfg.py:11-56](), [app.py:23-26]()

## Deployment Architecture

Clone Voice can be deployed in two main ways:

```mermaid
flowchart TD
    Deploy["Deployment Options"] --> Precompiled["Pre-compiled Executable"]
    Deploy --> Source["Source Code"]
    
    Precompiled --> Win["Windows app.exe"]
    Source --> Python["Python Environment"]
    
    Win --> Models["Download and Extract Models"]
    Python --> Dependencies["Install Dependencies"]
    Dependencies --> GPU["GPU Support (Optional)"]
    Dependencies --> Models
    
    Models --> Run["Run Application"]
```

Both deployment methods require the XTTS model files, which must be downloaded and placed in the `tts` directory.

Sources: [README.md:39-51](), [README.md:61-86]()

## Performance Considerations

The system optimizes performance through:

1. **GPU Acceleration**: Uses CUDA when available, configured through the `device` variable
2. **CPU Fallback**: Works on systems without compatible GPUs
3. **Asynchronous Processing**: Queue-based architecture prevents UI blocking
4. **Caching**: The `updatecache` function improves response times by caching model outputs
5. **Memory Management**: The `clear_gpu_cache` function manages GPU memory

```mermaid
flowchart TD
    Start["System Startup"] --> Check["Check for CUDA"]
    Check --> |"Available"| GPU["Use GPU (CUDA)"]
    Check --> |"Not available"| CPU["Use CPU"]
    
    GPU --> Queue["Process Queue"]
    CPU --> Queue
    
    Queue --> |"After processing"| Clear["Clear GPU Cache"]
    Clear --> Queue
```

Sources: [clone/cfg.py:77](), [clone/logic.py:365-368]()

## Communication Flow

The complete communication flow between components can be visualized as:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant Flask as Flask Application
    participant TTS as TTS Pipeline
    participant STS as STS Pipeline
    participant FS as File System
    
    User->>WebUI: Request (Text/Voice)
    WebUI->>Flask: HTTP Request
    
    alt Text-to-Speech
        Flask->>TTS: Add to TTS Queue
        TTS->>FS: Save generated audio
        TTS->>Flask: Update result status
    else Speech-to-Speech
        Flask->>STS: Add to STS Queue
        STS->>FS: Save converted audio
        STS->>Flask: Update result status
    end
    
    loop Until complete
        WebUI->>Flask: Check status
        Flask->>WebUI: Return current status
    end
    
    WebUI->>FS: Get audio file
    FS->>WebUI: Return audio file
    WebUI->>User: Play audio
```

Sources: [app.py:240-336](), [app.py:344-380](), [clone/logic.py:44-75](), [clone/logic.py:78-112]()

## Related Documents

- For installation instructions, see [Installation & Setup](#1.1)
- For API reference, see [API Reference](#2.4)
- For usage guide, see [Usage Guide](#3)

Sources: [README.md:39-106]()

## Summary

The Clone Voice system follows a modular architecture centered around the XTTS v2 model. It uses a queue-based processing system to handle asynchronous voice conversion tasks, with a Flask web application providing the user interface. The system supports both text-to-speech and speech-to-speech conversion, with options for custom voice models and GPU acceleration.

This architecture enables the system to process voice conversion tasks efficiently while maintaining a responsive user interface, making voice cloning technology accessible to users through a simple web interface.

---


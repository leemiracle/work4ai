<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR-Toolkit · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides an overview of the Qwen3-ASR-Toolkit, a Python command-line application for transcribing audio and video files using the Qwen-ASR API. The toolkit's primary purpose is to overcome the API's 3-minute duration limitation by implementing intelligent Voice Activity Detection (VAD) based chunking and parallel processing capabilities.

The toolkit transforms unlimited-length media files into text transcriptions through automated audio preprocessing, smart segmentation, and concurrent API calls. For detailed installation and usage instructions, see [Getting Started](#2). For in-depth technical implementation details, see [System Architecture](#3) and [Core Components](#4).

## System Capabilities

The Qwen3-ASR-Toolkit provides the following core capabilities:

| Capability | Implementation | Purpose |
|------------|----------------|---------|
| **Unlimited Duration Processing** | VAD-based intelligent chunking | Bypasses 3-minute API limitation |
| **Multi-Format Support** | `librosa` + `ffmpeg` fallback | Handles diverse audio/video formats |
| **High-Throughput Processing** | `ThreadPoolExecutor` parallel calls | Reduces transcription time for long files |
| **Smart Segmentation** | `silero_vad` speech detection | Prevents mid-sentence cuts |
| **Automatic Resampling** | 16kHz mono conversion | Ensures API compatibility |

Sources: [README.md:7-16](), [setup.py:8-16]()

## System Architecture Overview

The toolkit consists of three primary Python modules that work together to process audio files and interact with the Qwen-ASR API:

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["`qwen3-asr` command"] --> MAIN["call_api.main()"]
    end
    
    subgraph "Core Processing Modules"
        MAIN --> CALL_API["call_api.py"]
        CALL_API --> AUDIO_TOOLS["audio_tools.py"]
        CALL_API --> QWEN3ASR["qwen3asr.py"]
    end
    
    subgraph "Key Functions"
        AUDIO_TOOLS --> LOAD_AUDIO["load_audio()"]
        AUDIO_TOOLS --> PROCESS_VAD["process_vad()"]
        AUDIO_TOOLS --> SAVE_AUDIO["save_audio_file()"]
        
        QWEN3ASR --> ASR_METHOD["asr()"]
        QWEN3ASR --> QWEN_CLASS["QwenASR class"]
    end
    
    subgraph "External Dependencies"
        LOAD_AUDIO --> LIBROSA["librosa"]
        LOAD_AUDIO --> FFMPEG["ffmpeg subprocess"]
        PROCESS_VAD --> SILERO["silero_vad"]
        ASR_METHOD --> DASHSCOPE["dashscope"]
    end
    
    subgraph "API Service"
        DASHSCOPE --> QWEN_API["Qwen3-ASR-Flash API"]
    end
```

**Primary Module Responsibilities**

Sources: [setup.py:19](), [README.md:18-27]()

## Core Processing Workflow

The toolkit follows a structured pipeline to process audio files from input to final transcription:

```mermaid
sequenceDiagram
    participant User
    participant main as "call_api.main()"
    participant load_audio as "audio_tools.load_audio()"
    participant process_vad as "audio_tools.process_vad()"
    participant ThreadPool as "ThreadPoolExecutor"
    participant QwenASR as "qwen3asr.QwenASR"
    participant API as "Qwen3-ASR API"
    
    User->>main: "qwen3-asr -i audio.mp4"
    main->>load_audio: "file_path"
    load_audio->>main: "wav_array, sample_rate"
    
    alt "Duration > 3 minutes"
        main->>process_vad: "wav_array, vad_model"
        process_vad->>main: "List[wav_chunks]"
    else "Duration ≤ 3 minutes"
        main->>main: "wav_list = [wav_array]"
    end
    
    main->>main: "Create temp directory"
    loop "For each chunk"
        main->>main: "save_audio_file(chunk)"
    end
    
    main->>ThreadPool: "Initialize with num_threads"
    
    par "Parallel API Calls"
        ThreadPool->>QwenASR: "asr(chunk_1_path)"
        QwenASR->>API: "Transcribe chunk_1"
        and
        ThreadPool->>QwenASR: "asr(chunk_2_path)"
        QwenASR->>API: "Transcribe chunk_2"
        and
        ThreadPool->>QwenASR: "asr(chunk_N_path)"
        QwenASR->>API: "Transcribe chunk_N"
    end
    
    API->>QwenASR: "Transcription results"
    QwenASR->>ThreadPool: "Return results"
    ThreadPool->>main: "Aggregated results"
    main->>User: "Display + save .txt file"
```

**Key Processing Stages**

1. **Audio Loading**: Uses `librosa.load()` with `ffmpeg` fallback for format compatibility
2. **Duration Analysis**: Determines if VAD-based chunking is required
3. **Smart Segmentation**: Applies `silero_vad` to find natural speech boundaries
4. **Temporary Storage**: Saves chunks to `~/qwen3-asr-cache/` directory
5. **Parallel Processing**: Concurrent API calls via `ThreadPoolExecutor`
6. **Result Assembly**: Aggregates and orders transcription segments

Sources: [README.md:22-26]()

## Package Structure and Entry Points

The toolkit is distributed as a Python package with the following structure:

```mermaid
graph TB
    subgraph "Python Package: qwen3_asr_toolkit"
        INIT["__init__.py"]
        CALL_API["call_api.py"]
        AUDIO_TOOLS["audio_tools.py"] 
        QWEN3ASR["qwen3asr.py"]
    end
    
    subgraph "Package Configuration"
        SETUP["setup.py"]
        REQUIREMENTS["requirements.txt"]
    end
    
    subgraph "Console Entry Point"
        CLI_CMD["`qwen3-asr` command"]
    end
    
    SETUP --> CLI_CMD
    CLI_CMD --> CALL_API
    SETUP -.-> REQUIREMENTS
    
    CALL_API --> AUDIO_TOOLS
    CALL_API --> QWEN3ASR
```

**Installation and Entry Point**

The package is installed via `pip install qwen3-asr-toolkit` and provides the `qwen3-asr` console command, which maps to `qwen3_asr_toolkit.call_api:main` as defined in `setup.py`.

**Core Dependencies**

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `dashscope` | Qwen-ASR API client | `qwen3asr.py` |
| `librosa` | Audio analysis and loading | `audio_tools.py` |
| `silero_vad` | Voice activity detection | `audio_tools.py` |
| `soundfile` | Audio file I/O | `audio_tools.py` |
| `pydub` | Audio manipulation | `qwen3asr.py` |
| `tqdm` | Progress display | `call_api.py` |

Sources: [setup.py:3-21](), [setup.py:8-16]()

## Key Design Patterns

The toolkit implements several important design patterns for robust audio processing:

**Fallback Audio Loading**: Primary loader (`librosa`) with automatic fallback to `ffmpeg` subprocess for unsupported formats

**Intelligent Chunking**: VAD-based segmentation that respects speech boundaries rather than arbitrary time intervals

**Parallel Processing**: Configurable thread pool for concurrent API calls, optimizing throughput for multi-chunk processing

**Temporary File Management**: Automatic creation and cleanup of temporary audio files in user's cache directory

**Error Resilience**: Multiple retry mechanisms and graceful error handling throughout the processing pipeline

For detailed information about each component's implementation, see [Core Components](#4). For development and extension guidance, see [Development](#5).

Sources: [README.md:11-16](), [README.md:18-27]()

---


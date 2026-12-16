# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide for installing, configuring, and using the Qwen3-ASR-Toolkit CLI tool. It covers the prerequisites, installation methods, basic configuration, and initial usage examples to help you start transcribing audio and video files using the Qwen-ASR API.

For detailed information about the system architecture and internal components, see [System Architecture](#3). For development setup and contributing to the codebase, see [Development](#5).

## Prerequisites

Before installing the toolkit, ensure your system meets the following requirements:

### System Requirements

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.8+ | Core runtime environment |
| FFmpeg | Latest stable | Media file processing and format conversion |
| DashScope API Key | - | Authentication for Qwen-ASR API access |

### FFmpeg Installation

The toolkit requires FFmpeg for handling diverse audio and video formats through the fallback mechanism in [audio_tools.py]().

#### Platform-Specific Installation

**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from the official FFmpeg website and add to system PATH.

### DashScope API Key Setup

Obtain your API key from the [DashScope Console](https://dashscope.console.aliyun.com/apiKey). For security and convenience, set it as an environment variable:

**Linux/macOS:**
```bash
export DASHSCOPE_API_KEY="your_api_key_here"
# Add to ~/.bashrc, ~/.zshrc, or ~/.profile for persistence
```

**Windows (PowerShell):**
```powershell
$env:DASHSCOPE_API_KEY="your_api_key_here"
```

Sources: [README.md:32-58]()

## Installation Methods

The toolkit can be installed via PyPI or from source, as defined in [setup.py]().

### PyPI Installation Flow

```mermaid
graph TD
    USER["User Terminal"] --> PIP["pip install qwen3-asr-toolkit"]
    PIP --> PYPI["PyPI Package Registry"]
    PYPI --> DEPS["Install Dependencies"]
    DEPS --> REQ["requirements.txt"]
    REQ --> DASH["dashscope"]
    REQ --> LIB["librosa"]
    REQ --> VAD["silero_vad"]
    REQ --> PYDUB["pydub"]
    REQ --> SF["soundfile"]
    REQ --> TQDM["tqdm"]
    DEPS --> ENTRY["Create Console Entry Point"]
    ENTRY --> CLI["qwen3-asr command available"]
    CLI --> READY["Installation Complete"]
```

**Recommended Installation:**
```bash
pip install qwen3-asr-toolkit
```

This method installs the package and creates the `qwen3-asr` console command via the entry point defined in [setup.py:17-21]().

### Source Installation Flow

```mermaid
graph TD
    USER["User Terminal"] --> CLONE["git clone https://github.com/QwenLM/Qwen3-ASR-Toolkit.git"]
    CLONE --> CD["cd Qwen3-ASR-Toolkit"]
    CD --> INSTALL["pip install ."]
    INSTALL --> SETUP["setup.py execution"]
    SETUP --> PKG["qwen3_asr_toolkit package"]
    PKG --> ENTRY_SRC["Entry point: qwen3_asr_toolkit.call_api:main"]
    ENTRY_SRC --> CLI_SRC["qwen3-asr command available"]
    CLI_SRC --> READY_SRC["Installation Complete"]
```

**Development Installation:**
```bash
git clone https://github.com/QwenLM/Qwen3-ASR-Toolkit.git
cd Qwen3-ASR-Toolkit
pip install .
```

Sources: [README.md:60-85](), [setup.py:1-33]()

## CLI Interface and Usage

Once installed, the toolkit is accessible through the `qwen3-asr` command, which maps to [qwen3_asr_toolkit.call_api:main]() as defined in [setup.py:19]().

### Command Structure and Arguments

```mermaid
graph LR
    CMD["qwen3-asr"] --> ARGS["Command Arguments"]
    ARGS --> INPUT["-i/--input<br/>REQUIRED<br/>Audio/Video file path"]
    ARGS --> KEY["-key/--dashscope-api-key<br/>OPTIONAL<br/>API authentication"]
    ARGS --> THREADS["-j/--num-threads<br/>OPTIONAL<br/>Default: 4<br/>Parallel processing"]
    ARGS --> VERBOSE["-v/--verbose<br/>OPTIONAL<br/>Detailed logging"]
    
    INPUT --> MAIN["call_api.py:main()"]
    KEY --> MAIN
    THREADS --> MAIN
    VERBOSE --> MAIN
```

### Argument Reference

| Argument | Short Form | Type | Default | Description |
|----------|------------|------|---------|-------------|
| `--input` | `-i` | Required | - | Path to audio/video file |
| `--dashscope-api-key` | `-key` | Optional | `DASHSCOPE_API_KEY` env var | DashScope API key |
| `--num-threads` | `-j` | Optional | 4 | Concurrent API call threads |
| `--verbose` | `-v` | Optional | False | Enable detailed logging |

### Basic Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "qwen3-asr command"
    participant Main as "call_api.py:main()"
    participant ArgParse as "argparse.ArgumentParser"
    participant Pipeline as "Processing Pipeline"
    
    User->>CLI: "qwen3-asr -i audio.mp4"
    CLI->>Main: "Execute entry point"
    Main->>ArgParse: "Parse command arguments"
    ArgParse->>Main: "Parsed arguments object"
    Main->>Pipeline: "Begin audio processing"
    Pipeline->>User: "Output transcription"
```

Sources: [README.md:87-108](), [setup.py:17-21]()

## Usage Examples

### Basic Transcription

Transcribe a video file using default settings with environment variable API key:

```bash
qwen3-asr -i "/path/to/lecture.mp4"
```

This command:
1. Loads the video via [audio_tools.load_audio()]()
2. Processes through [call_api.py:main()]()
3. Outputs to `lecture.txt` in the same directory

### High-Throughput Processing

Increase parallel processing for faster transcription:

```bash
qwen3-asr -i "/path/to/podcast.wav" -j 8 -key "your_api_key"
```

This utilizes 8 concurrent threads in the `ThreadPoolExecutor` within [call_api.py]().

### Debug Mode

Enable verbose logging for troubleshooting:

```bash
qwen3-asr -i "/path/to/meeting.m4a" -v
```

Verbose mode displays:
- VAD chunking details from [audio_tools.process_vad()]()
- API call progress via `tqdm` progress bars
- Processing pipeline status

Sources: [README.md:112-138]()

## Output and Verification

### Output Locations

The toolkit generates output in two locations:

1. **Terminal Display**: Real-time transcription results
2. **Text File**: Saved alongside input file with `.txt` extension

### Output Flow

```mermaid
graph TD
    API["Parallel API Calls"] --> COLLECT["Result Collection"]
    COLLECT --> SORT["Temporal Sorting"]
    SORT --> AGGREGATE["Text Aggregation"]
    AGGREGATE --> TERMINAL["Terminal Output"]
    AGGREGATE --> FILE["Save .txt File"]
    
    FILE --> SAME_DIR["Same directory as input"]
    SAME_DIR --> BASENAME["Input basename + .txt"]
    
    TERMINAL --> USER["User sees results"]
    FILE --> USER
```

### Verification Steps

1. **Check Installation**:
   ```bash
   qwen3-asr --help
   ```

2. **Verify Dependencies**: Ensure all packages from [requirements.txt]() are installed
   
3. **Test API Connectivity**: Run with a short audio file to verify API key and connectivity

4. **Validate FFmpeg**: Test with various audio formats to ensure FFmpeg integration works

Sources: [README.md:106-108]()

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `qwen3-asr: command not found` | Entry point not created | Reinstall package, check Python PATH |
| FFmpeg errors | Missing FFmpeg installation | Install FFmpeg for your platform |
| API authentication errors | Missing/invalid API key | Set `DASHSCOPE_API_KEY` environment variable |
| Memory issues with large files | Insufficient system resources | Reduce thread count with `-j` parameter |

Sources: [README.md:32-41](), [setup.py:17-21]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen3_asr_toolkit/audio_tools.py](qwen3_asr_toolkit/audio_tools.py)
- [qwen3_asr_toolkit/call_api.py](qwen3_asr_toolkit/call_api.py)
- [qwen3_asr_toolkit/qwen3asr.py](qwen3_asr_toolkit/qwen3asr.py)

</details>



This document describes the overall system architecture of the Qwen3-ASR-Toolkit, explaining how the core components interact to process audio through VAD-based chunking and parallel API calls. It covers the high-level design patterns, data flow, and component relationships that enable the toolkit to overcome the Qwen-ASR API's 3-minute limitation.

For detailed implementation specifics of individual components, see [Core Components](#4). For installation and basic usage information, see [Getting Started](#2).

## System Overview

The Qwen3-ASR-Toolkit implements a pipeline architecture that transforms long-form audio/video files into text transcriptions by intelligently segmenting content and processing chunks in parallel. The system consists of three primary layers: the CLI interface layer, the audio processing layer, and the API integration layer.

```mermaid
graph TB
    subgraph CLI["CLI Interface Layer"]
        main["call_api.main()"]
        args["parse_args()"]
        orchestrator["ThreadPoolExecutor coordination"]
    end
    
    subgraph AudioProcessing["Audio Processing Layer"]
        load_audio["audio_tools.load_audio()"]
        process_vad["audio_tools.process_vad()"]
        save_audio_file["audio_tools.save_audio_file()"]
        librosa_loader["librosa.load fallback"]
        ffmpeg_fallback["ffmpeg subprocess fallback"]
        silero_vad["silero_vad.get_speech_timestamps()"]
    end
    
    subgraph APIIntegration["API Integration Layer"]
        qwen_asr["QwenASR.asr()"]
        dashscope_client["dashscope.MultiModalConversation"]
        retry_logic["MAX_API_RETRY loop"]
        pydub_conversion["pydub.AudioSegment compression"]
    end
    
    main --> args
    main --> load_audio
    main --> process_vad
    main --> save_audio_file
    main --> orchestrator
    
    load_audio --> librosa_loader
    load_audio --> ffmpeg_fallback
    process_vad --> silero_vad
    
    orchestrator --> qwen_asr
    qwen_asr --> dashscope_client
    qwen_asr --> retry_logic
    qwen_asr --> pydub_conversion
```

Sources: [qwen3_asr_toolkit/call_api.py:24-97](), [qwen3_asr_toolkit/audio_tools.py:14-123](), [qwen3_asr_toolkit/qwen3asr.py:13-73]()

## Core Processing Pipeline

The system follows a linear pipeline with intelligent branching based on audio duration. Audio files exceeding 180 seconds trigger the VAD-based segmentation pathway, while shorter files proceed directly to API processing.

### Pipeline Flow

```mermaid
flowchart TD
    input_file["Input File Path"]
    load_check{"load_audio() success?"}
    librosa_load["librosa.load(sr=16000)"]
    ffmpeg_load["ffmpeg subprocess conversion"]
    duration_check{"len(wav) / WAV_SAMPLE_RATE >= 180?"}
    vad_init["load_silero_vad(onnx=True)"]
    vad_process["process_vad(wav, worker_vad_model)"]
    single_chunk["wav_list = [wav]"]
    save_chunks["save_audio_file() for each chunk"]
    thread_pool["ThreadPoolExecutor(max_workers=num_threads)"]
    api_calls["QwenASR.asr() parallel execution"]
    result_sort["results.sort(key=lambda x: x[0])"]
    text_join["full_text = ' '.join(text for _, text in results)"]
    save_output["Save to .txt file"]
    
    input_file --> librosa_load
    librosa_load --> load_check
    load_check -->|"Exception"| ffmpeg_load
    load_check -->|"Success"| duration_check
    ffmpeg_load --> duration_check
    
    duration_check -->|"True"| vad_init
    duration_check -->|"False"| single_chunk
    vad_init --> vad_process
    vad_process --> save_chunks
    single_chunk --> save_chunks
    
    save_chunks --> thread_pool
    thread_pool --> api_calls
    api_calls --> result_sort
    result_sort --> text_join
    text_join --> save_output
```

Sources: [qwen3_asr_toolkit/call_api.py:41-97](), [qwen3_asr_toolkit/audio_tools.py:14-42](), [qwen3_asr_toolkit/audio_tools.py:45-118]()

## Component Interaction Model

The three core modules interact through well-defined interfaces, with `call_api.py` serving as the orchestrator that coordinates between audio processing utilities and API client functionality.

### Module Dependencies

```mermaid
classDiagram
    class call_api {
        +main()
        +parse_args()
        -input_file: str
        -num_threads: int
        -tmp_dir: str
        -verbose: bool
    }
    
    class audio_tools {
        +load_audio(file_path: str) np.ndarray
        +process_vad(wav: np.ndarray, vad_model) list[np.ndarray]
        +save_audio_file(wav: np.ndarray, file_path: str)
        +WAV_SAMPLE_RATE: int = 16000
    }
    
    class QwenASR {
        +__init__(model: str)
        +asr(wav_url: str, context: str) str
        -model: str
        +MAX_API_RETRY: int = 10
        +API_RETRY_SLEEP: tuple = (1, 2)
    }
    
    class ThreadPoolExecutor {
        +submit(fn, *args)
        +as_completed(futures)
        +max_workers: int
    }
    
    class silero_vad {
        +load_silero_vad(onnx: bool)
        +get_speech_timestamps(wav, model, **params)
    }
    
    class dashscope {
        +MultiModalConversation.call(model, messages, **options)
        +api_key: str
    }
    
    call_api --> audio_tools : "imports and calls"
    call_api --> QwenASR : "instantiates and calls"
    call_api --> ThreadPoolExecutor : "uses for parallel execution"
    audio_tools --> silero_vad : "imports and uses for VAD"
    QwenASR --> dashscope : "imports and calls API"
```

Sources: [qwen3_asr_toolkit/call_api.py:1-10](), [qwen3_asr_toolkit/qwen3asr.py:1-7](), [qwen3_asr_toolkit/audio_tools.py:1-9]()

## Data Flow Architecture

### Audio Processing Data Flow

The audio processing layer implements a robust loading mechanism with fallback strategies, followed by intelligent segmentation based on voice activity detection.

| Stage | Input | Processing | Output | Error Handling |
|-------|-------|------------|--------|----------------|
| **Audio Loading** | File path | `librosa.load(sr=16000)` | `np.ndarray` | Fallback to `ffmpeg` subprocess |
| **Duration Check** | WAV array | `len(wav) / WAV_SAMPLE_RATE` | Boolean decision | N/A |
| **VAD Processing** | WAV array | `get_speech_timestamps()` | Speech segments | Fallback to fixed chunking |
| **Intelligent Splitting** | Speech timestamps | Segment threshold logic | Split points | Max segment enforcement |
| **Chunk Creation** | Split points | Array slicing | `list[np.ndarray]` | N/A |

The VAD processing implements sophisticated logic in [qwen3_asr_toolkit/audio_tools.py:45-118]() that creates segments at natural speech boundaries while respecting API limitations:

- **Primary threshold**: 120 seconds (`segment_threshold_s`)
- **Maximum threshold**: 180 seconds (`max_segment_threshold_s`) 
- **Fallback behavior**: Fixed chunking when VAD fails

Sources: [qwen3_asr_toolkit/audio_tools.py:14-118]()

### API Processing Data Flow

The API integration layer handles parallel execution, retry logic, and result aggregation through a carefully orchestrated workflow.

```mermaid
sequenceDiagram
    participant Main as "call_api.main()"
    participant TPE as "ThreadPoolExecutor"
    participant QA as "QwenASR"
    participant DS as "dashscope"
    participant API as "Qwen3-ASR-Flash"
    
    Main->>TPE: "Create executor(max_workers=num_threads)"
    loop "For each wav_path in wav_path_list"
        Main->>TPE: "submit(qwen3asr.asr, wav_path)"
        TPE->>QA: "asr(wav_path)"
        
        alt "File size > 10MB"
            QA->>QA: "AudioSegment.export(mp3)"
        end
        
        QA->>QA: "Build messages with file:// URL"
        
        loop "MAX_API_RETRY=10 attempts"
            QA->>DS: "MultiModalConversation.call()"
            DS->>API: "HTTP request with audio"
            API->>DS: "Response with transcription"
            DS->>QA: "response object"
            
            alt "response.status_code == 200"
                QA->>TPE: "Return transcription text"
                break
            else "API error"
                QA->>QA: "time.sleep(random.uniform(1, 2))"
            end
        end
    end
    
    TPE->>Main: "Collect all results"
    Main->>Main: "Sort by index and join text"
```

Sources: [qwen3_asr_toolkit/call_api.py:64-84](), [qwen3_asr_toolkit/qwen3asr.py:17-72]()

## Architectural Patterns

### Fault Tolerance Mechanisms

The system implements multiple layers of fault tolerance to ensure robust operation:

1. **Audio Loading Fallback**: [qwen3_asr_toolkit/audio_tools.py:15-42]()
   - Primary: `librosa.load()` with exception handling
   - Fallback: `ffmpeg` subprocess with proper error checking

2. **VAD Processing Fallback**: [qwen3_asr_toolkit/audio_tools.py:106-117]()
   - Primary: Silero VAD with intelligent splitting
   - Fallback: Fixed-size chunking when VAD fails

3. **API Retry Logic**: [qwen3_asr_toolkit/qwen3asr.py:34-72]()
   - Exponential backoff with random jitter
   - Maximum retry limit (`MAX_API_RETRY = 10`)
   - Graceful degradation for specific error codes

### Resource Management

The system implements careful resource management through several mechanisms:

- **Temporary File Handling**: Creates unique directories in `~/qwen3-asr-cache/` and cleans up automatically
- **Memory Efficiency**: Processes audio chunks rather than loading entire files into memory simultaneously  
- **Thread Pool Management**: Uses `concurrent.futures.ThreadPoolExecutor` with configurable worker count
- **File Size Optimization**: Automatic MP3 conversion for files exceeding 10MB

### Configuration and Extensibility

The architecture supports configuration through command-line arguments and environment variables:

| Parameter | CLI Flag | Environment Variable | Default | Purpose |
|-----------|----------|---------------------|---------|---------|
| API Key | `--dashscope-api-key` | `DASHSCOPE_API_KEY` | Required | Authentication |
| Thread Count | `--num-threads` | N/A | 4 | Parallelism control |
| Temp Directory | `--tmp-dir` | N/A | `~/qwen3-asr-cache` | Storage location |
| Verbose Mode | `--verbose` | N/A | False | Debug output |

Sources: [qwen3_asr_toolkit/call_api.py:12-22](), [qwen3_asr_toolkit/call_api.py:34-38]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen3_asr_toolkit/audio_tools.py](qwen3_asr_toolkit/audio_tools.py)
- [qwen3_asr_toolkit/call_api.py](qwen3_asr_toolkit/call_api.py)
- [qwen3_asr_toolkit/qwen3asr.py](qwen3_asr_toolkit/qwen3asr.py)

</details>



This page documents the three main modules that form the core of the Qwen3-ASR-Toolkit and their specific responsibilities within the audio transcription pipeline. Each component has a distinct role in processing audio files, managing API interactions, and orchestrating the overall workflow.

For detailed implementation specifics of each component, see [CLI Interface](#4.1), [Audio Processing](#4.2), and [API Client](#4.3).

## Component Overview

The toolkit is built around three primary modules that work together to handle the complete audio transcription workflow:

| Component | Module | Primary Purpose | Key Classes/Functions |
|-----------|---------|-----------------|----------------------|
| CLI Orchestrator | `call_api.py` | Main entry point, workflow coordination, parallel processing | `main()`, `parse_args()` |
| Audio Processor | `audio_tools.py` | Audio loading, VAD segmentation, file management | `load_audio()`, `process_vad()`, `save_audio_file()` |
| API Client | `qwen3asr.py` | Qwen3-ASR API interaction, retry logic, format conversion | `QwenASR` class, `asr()` method |

## Component Architecture

```mermaid
graph TB
    subgraph CLI["call_api.py - CLI Orchestrator"]
        MAIN["main()"]
        PARSE["parse_args()"]
        EXECUTOR["ThreadPoolExecutor"]
    end
    
    subgraph AUDIO["audio_tools.py - Audio Processor"]
        LOAD["load_audio()"]
        VAD["process_vad()"]
        SAVE["save_audio_file()"]
        RATE["WAV_SAMPLE_RATE = 16000"]
    end
    
    subgraph API["qwen3asr.py - API Client"]
        QWEN_CLASS["QwenASR class"]
        ASR_METHOD["asr() method"]
        RETRY["MAX_API_RETRY = 10"]
    end
    
    subgraph EXTERNAL["External Dependencies"]
        DASHSCOPE["dashscope"]
        LIBROSA["librosa"]
        SILERO["silero_vad"]
        PYDUB["pydub"]
        SOUNDFILE["soundfile"]
        TQDM["tqdm"]
    end
    
    MAIN --> PARSE
    MAIN --> LOAD
    MAIN --> VAD
    MAIN --> SAVE
    MAIN --> EXECUTOR
    EXECUTOR --> QWEN_CLASS
    
    LOAD --> LIBROSA
    VAD --> SILERO
    SAVE --> SOUNDFILE
    ASR_METHOD --> DASHSCOPE
    ASR_METHOD --> PYDUB
    MAIN --> TQDM
```

**Sources:** [qwen3_asr_toolkit/call_api.py:1-101](), [qwen3_asr_toolkit/audio_tools.py:1-123](), [qwen3_asr_toolkit/qwen3asr.py:1-79]()

## Data Flow Between Components

```mermaid
sequenceDiagram
    participant main as "call_api.main()"
    participant parse_args as "parse_args()"
    participant load_audio as "audio_tools.load_audio()"
    participant process_vad as "audio_tools.process_vad()"
    participant save_audio_file as "audio_tools.save_audio_file()"
    participant ThreadPool as "ThreadPoolExecutor"
    participant QwenASR as "qwen3asr.QwenASR"
    participant asr as "QwenASR.asr()"
    
    main->>parse_args: "Parse CLI arguments"
    parse_args->>main: "Return parsed args"
    
    main->>load_audio: "file_path"
    load_audio->>main: "np.ndarray wav"
    
    alt "len(wav) / WAV_SAMPLE_RATE >= 180"
        main->>process_vad: "wav, worker_vad_model"
        process_vad->>main: "list[np.ndarray] wav_list"
    else "Audio <= 3 minutes"
        main->>main: "wav_list = [wav]"
    end
    
    loop "For each wav in wav_list"
        main->>save_audio_file: "wav_data, wav_path"
    end
    
    main->>ThreadPool: "Create with max_workers=num_threads"
    
    loop "Parallel processing"
        ThreadPool->>QwenASR: "executor.submit(qwen3asr.asr, wav_path)"
        QwenASR->>asr: "wav_url, context"
        asr->>QwenASR: "transcription text"
        QwenASR->>ThreadPool: "result"
    end
    
    ThreadPool->>main: "All results"
    main->>main: "Sort and join transcriptions"
```

**Sources:** [qwen3_asr_toolkit/call_api.py:24-97](), [qwen3_asr_toolkit/audio_tools.py:14-42](), [qwen3_asr_toolkit/audio_tools.py:45-118](), [qwen3_asr_toolkit/qwen3asr.py:17-72]()

## CLI Orchestrator (`call_api.py`)

The main entry point that coordinates the entire transcription workflow. The `main()` function [qwen3_asr_toolkit/call_api.py:24-97]() handles:

- **Argument parsing** via `parse_args()` [qwen3_asr_toolkit/call_api.py:12-21]()
- **Audio duration checking** and VAD model initialization [qwen3_asr_toolkit/call_api.py:44-52]()
- **Temporary file management** in `~/qwen3-asr-cache` directory [qwen3_asr_toolkit/call_api.py:55-62]()
- **Parallel API calls** using `concurrent.futures.ThreadPoolExecutor` [qwen3_asr_toolkit/call_api.py:66-79]()
- **Result aggregation** and output file generation [qwen3_asr_toolkit/call_api.py:81-96]()

Key imports include `QwenASR`, `load_audio`, `process_vad`, and `save_audio_file` from the other core components.

**Sources:** [qwen3_asr_toolkit/call_api.py:1-101]()

## Audio Processor (`audio_tools.py`)

Handles all audio-related operations with robust fallback mechanisms and intelligent segmentation:

### Key Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `load_audio()` | Load audio with format conversion | librosa primary, ffmpeg fallback [qwen3_asr_toolkit/audio_tools.py:14-42]() |
| `process_vad()` | VAD-based intelligent segmentation | Silero VAD, configurable thresholds [qwen3_asr_toolkit/audio_tools.py:45-118]() |
| `save_audio_file()` | Save audio chunks to disk | Creates directories, uses soundfile [qwen3_asr_toolkit/audio_tools.py:120-123]() |

### Constants
- `WAV_SAMPLE_RATE = 16000` - Standard sample rate for processing [qwen3_asr_toolkit/audio_tools.py:11]()

The `process_vad()` function implements sophisticated logic for splitting audio at natural speech boundaries while respecting maximum segment duration constraints [qwen3_asr_toolkit/audio_tools.py:78-98]().

**Sources:** [qwen3_asr_toolkit/audio_tools.py:1-123]()

## API Client (`qwen3asr.py`)

Provides a robust wrapper around the DashScope API with retry mechanisms and format optimization:

### QwenASR Class

The `QwenASR` class [qwen3_asr_toolkit/qwen3asr.py:13-15]() encapsulates API interactions:

- **Model configuration** - Defaults to `"qwen3-asr-flash"` model
- **File preprocessing** - Converts large files (>10MB) to MP3 format [qwen3_asr_toolkit/qwen3asr.py:24-29]()
- **Retry logic** - Up to `MAX_API_RETRY = 10` attempts with randomized sleep [qwen3_asr_toolkit/qwen3asr.py:9-10]()
- **Error handling** - Graceful handling of API failures and data inspection errors [qwen3_asr_toolkit/qwen3asr.py:67-72]()

### API Configuration

The `asr()` method [qwen3_asr_toolkit/qwen3asr.py:17-72]() configures API calls with:
- **Language identification** enabled (`enable_lid: True`)
- **Inverse text normalization** disabled (`enable_itn: False`)
- **System context** support for improved accuracy

**Sources:** [qwen3_asr_toolkit/qwen3asr.py:1-79]()

---

# Page: CLI Interface (call_api.py)

# CLI Interface (call_api.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen3_asr_toolkit/call_api.py](qwen3_asr_toolkit/call_api.py)

</details>



## Purpose and Scope

The `call_api.py` module serves as the main orchestrator and command-line interface for the Qwen3-ASR-Toolkit. It provides the primary entry point for users to transcribe audio and video files by coordinating audio processing, API interactions, and parallel execution workflows. This module handles argument parsing, manages the complete transcription pipeline from input validation to output generation, and implements the core logic for handling long-duration media through intelligent chunking and concurrent processing.

For detailed information about the underlying audio processing capabilities, see [Audio Processing (audio_tools.py)](#4.2). For API client implementation details, see [API Client (qwen3asr.py)](#4.3).

## Command Line Interface Structure

The CLI interface is built around the `parse_args()` function which defines the available command-line options and their validation rules.

### Argument Parser Configuration

```mermaid
graph TD
    subgraph "parse_args() Function"
        PARSER["ArgumentParser()"] --> ARGS_DEF["Argument Definitions"]
        
        ARGS_DEF --> INPUT_FILE["--input-file (-i)<br/>Required: Input media path"]
        ARGS_DEF --> API_KEY["--dashscope-api-key (-key)<br/>Optional: API authentication"]
        ARGS_DEF --> THREADS["--num-threads (-j)<br/>Default: 4 threads"]
        ARGS_DEF --> TMP_DIR["--tmp-dir (-t)<br/>Default: ~/qwen3-asr-cache"]
        ARGS_DEF --> VERBOSE["--verbose (-v)<br/>Flag: Enable detailed output"]
        
        INPUT_FILE --> VALIDATION["File existence validation"]
        API_KEY --> ENV_FALLBACK["DASHSCOPE_API_KEY env fallback"]
        THREADS --> PARALLEL_CONFIG["ThreadPoolExecutor configuration"]
        TMP_DIR --> TEMP_STORAGE["Temporary audio chunk storage"]
        VERBOSE --> PROGRESS_DISPLAY["tqdm progress bars & logging"]
    end
```

**Sources:** [qwen3_asr_toolkit/call_api.py:12-21]()

### CLI Argument Details

| Argument | Short Form | Type | Default | Purpose |
|----------|------------|------|---------|---------|
| `--input-file` | `-i` | `str` | Required | Path to input audio/video file |
| `--dashscope-api-key` | `-key` | `str` | None | DashScope API key (falls back to env var) |
| `--num-threads` | `-j` | `int` | 4 | Number of parallel API call threads |
| `--tmp-dir` | `-t` | `str` | `~/qwen3-asr-cache` | Temporary directory for audio chunks |
| `--verbose` | `-v` | `bool` | False | Enable verbose output and progress bars |

**Sources:** [qwen3_asr_toolkit/call_api.py:16-20]()

## Main Processing Flow

The `main()` function orchestrates the complete transcription workflow through several distinct phases.

### Processing Pipeline Architecture

```mermaid
flowchart TD
    MAIN_START["main()"] --> PARSE["parse_args()"]
    PARSE --> VALIDATE["Input validation"]
    
    VALIDATE --> API_SETUP["dashscope.api_key setup"]
    API_SETUP --> CLIENT_INIT["QwenASR('qwen3-asr-flash')"]
    
    CLIENT_INIT --> LOAD["load_audio(input_file)"]
    LOAD --> DURATION_CHECK{"len(wav) / WAV_SAMPLE_RATE >= 180"}
    
    DURATION_CHECK -->|">= 3 minutes"| VAD_INIT["load_silero_vad(onnx=True)"]
    DURATION_CHECK -->|"< 3 minutes"| SINGLE_CHUNK["wav_list = [wav]"]
    
    VAD_INIT --> VAD_PROCESS["process_vad(wav, worker_vad_model)"]
    VAD_PROCESS --> MULTI_CHUNK["wav_list with multiple segments"]
    
    SINGLE_CHUNK --> TEMP_SAVE
    MULTI_CHUNK --> TEMP_SAVE["Save chunks to tmp_dir"]
    
    TEMP_SAVE --> THREAD_POOL["ThreadPoolExecutor(max_workers=num_threads)"]
    THREAD_POOL --> PARALLEL_API["executor.submit(qwen3asr.asr, wav_path)"]
    PARALLEL_API --> COLLECT["concurrent.futures.as_completed()"]
    
    COLLECT --> SORT["results.sort(key=lambda x: x[0])"]
    SORT --> AGGREGATE["full_text = ' '.join(text for _, text in results)"]
    AGGREGATE --> CLEANUP["rm -rf save_dir"]
    CLEANUP --> OUTPUT["Save to .txt file"]
```

**Sources:** [qwen3_asr_toolkit/call_api.py:24-97]()

### Key Processing Phases

#### 1. Initialization and Validation
The main function begins with argument processing and input validation:
- Parses command-line arguments using `parse_args()` [qwen3_asr_toolkit/call_api.py:25]()
- Validates input file existence [qwen3_asr_toolkit/call_api.py:32]()
- Configures DashScope API key from argument or environment variable [qwen3_asr_toolkit/call_api.py:34-37]()
- Initializes `QwenASR` client with the `qwen3-asr-flash` model [qwen3_asr_toolkit/call_api.py:39]()

#### 2. Audio Loading and Segmentation Decision
- Loads audio using `load_audio()` from `audio_tools` module [qwen3_asr_toolkit/call_api.py:41]()
- Evaluates audio duration against 3-minute API limit [qwen3_asr_toolkit/call_api.py:44]()
- For long audio: initializes Silero VAD model and processes segments [qwen3_asr_toolkit/call_api.py:47-48]()
- For short audio: creates single-element list [qwen3_asr_toolkit/call_api.py:52]()

#### 3. Temporary File Management
- Creates temporary directory structure based on input filename [qwen3_asr_toolkit/call_api.py:55-57]()
- Saves each audio segment as individual WAV files [qwen3_asr_toolkit/call_api.py:59-62]()
- Maintains ordered list of file paths for processing [qwen3_asr_toolkit/call_api.py:58]()

## Parallel Execution Architecture

The system implements concurrent API calls using Python's `concurrent.futures.ThreadPoolExecutor` to maximize throughput while respecting API rate limits.

### Concurrent Processing Implementation

```mermaid
graph TB
    subgraph "ThreadPoolExecutor Context"
        EXECUTOR["ThreadPoolExecutor(max_workers=num_threads)"] --> SUBMIT_LOOP["Submit Tasks Loop"]
        
        SUBMIT_LOOP --> FUTURE_DICT["future_dict = {<br/>executor.submit(qwen3asr.asr, wav_path): idx<br/>for idx, wav_path in enumerate(wav_path_list)<br/>}"]
        
        FUTURE_DICT --> PROGRESS_INIT["tqdm(total=len(future_dict))"]
        PROGRESS_INIT --> COMPLETION_LOOP["as_completed(future_dict)"]
        
        subgraph "Parallel Execution"
            COMPLETION_LOOP --> TASK1["qwen3asr.asr(chunk_0.wav)"]
            COMPLETION_LOOP --> TASK2["qwen3asr.asr(chunk_1.wav)"]
            COMPLETION_LOOP --> TASKN["qwen3asr.asr(chunk_N.wav)"]
        end
        
        TASK1 --> COLLECT["results.append((idx, future.result()))"]
        TASK2 --> COLLECT
        TASKN --> COLLECT
        
        COLLECT --> PROGRESS_UPDATE["pbar.update(1)"]
    end
    
    COLLECT --> SORT_RESULTS["results.sort(key=lambda x: x[0])"]
    SORT_RESULTS --> JOIN_TEXT["full_text = ' '.join(text for _, text in results)"]
```

**Sources:** [qwen3_asr_toolkit/call_api.py:64-83]()

### Threading Strategy Details

The parallel processing implementation follows these key patterns:

1. **Task Submission**: Creates a dictionary mapping futures to segment indices for result ordering [qwen3_asr_toolkit/call_api.py:67-70]()
2. **Progress Tracking**: Uses `tqdm` progress bar when verbose mode is enabled [qwen3_asr_toolkit/call_api.py:72]()
3. **Result Collection**: Collects results as they complete, maintaining index for ordering [qwen3_asr_toolkit/call_api.py:73-77]()
4. **Result Ordering**: Sorts results by original segment index to maintain temporal sequence [qwen3_asr_toolkit/call_api.py:82]()

## Integration Points

The CLI module integrates with several other components in the system through well-defined interfaces.

### Module Dependencies and Data Flow

```mermaid
graph LR
    subgraph "call_api.py Functions"
        PARSE_ARGS["parse_args()"]
        MAIN["main()"]
    end
    
    subgraph "External Module Imports"
        AUDIO_TOOLS["audio_tools"]
        QWEN3ASR["qwen3asr.QwenASR"]
        SILERO_VAD["silero_vad.load_silero_vad"]
        DASHSCOPE["dashscope"]
        TQDM["tqdm"]
        CONCURRENT["concurrent.futures"]
    end
    
    subgraph "audio_tools Functions"
        LOAD_AUDIO["load_audio()"]
        PROCESS_VAD["process_vad()"]
        SAVE_AUDIO["save_audio_file()"]
        WAV_SAMPLE_RATE["WAV_SAMPLE_RATE"]
    end
    
    subgraph "qwen3asr Methods"
        ASR_METHOD["QwenASR.asr()"]
    end
    
    MAIN --> LOAD_AUDIO
    MAIN --> PROCESS_VAD
    MAIN --> SAVE_AUDIO
    MAIN --> WAV_SAMPLE_RATE
    MAIN --> ASR_METHOD
    MAIN --> SILERO_VAD
    MAIN --> DASHSCOPE
    MAIN --> TQDM
    MAIN --> CONCURRENT
    
    LOAD_AUDIO --> MAIN
    PROCESS_VAD --> MAIN
    ASR_METHOD --> MAIN
```

**Sources:** [qwen3_asr_toolkit/call_api.py:1-9]()

### Key Integration Patterns

#### Audio Processing Integration
- Uses `load_audio()` for robust audio loading with format conversion [qwen3_asr_toolkit/call_api.py:41]()
- Leverages `process_vad()` for intelligent audio segmentation [qwen3_asr_toolkit/call_api.py:48]()
- Calls `save_audio_file()` for temporary chunk storage [qwen3_asr_toolkit/call_api.py:61]()
- References `WAV_SAMPLE_RATE` constant for duration calculations [qwen3_asr_toolkit/call_api.py:44]()

#### API Client Integration
- Instantiates `QwenASR` with model specification [qwen3_asr_toolkit/call_api.py:39]()
- Calls `asr()` method for each audio chunk in parallel [qwen3_asr_toolkit/call_api.py:68]()
- Relies on the client's built-in retry and error handling mechanisms

#### External Service Integration
- Configures `dashscope.api_key` for authentication [qwen3_asr_toolkit/call_api.py:35]()
- Uses `load_silero_vad()` for VAD model initialization [qwen3_asr_toolkit/call_api.py:47]()
- Implements `ThreadPoolExecutor` for controlled concurrency [qwen3_asr_toolkit/call_api.py:66]()

### Output and Cleanup Operations

The CLI module handles final output generation and cleanup:
- Aggregates transcription results preserving temporal order [qwen3_asr_toolkit/call_api.py:83]()
- Saves final transcription to `.txt` file alongside input [qwen3_asr_toolkit/call_api.py:92-94]()
- Removes temporary directory and intermediate files [qwen3_asr_toolkit/call_api.py:89]()
- Provides user feedback on completion [qwen3_asr_toolkit/call_api.py:96]()

**Sources:** [qwen3_asr_toolkit/call_api.py:81-97]()

---

# Page: Audio Processing (audio_tools.py)

# Audio Processing (audio_tools.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen3_asr_toolkit/audio_tools.py](qwen3_asr_toolkit/audio_tools.py)

</details>



This document covers the audio processing utilities in `audio_tools.py`, which provide the core audio manipulation capabilities for the Qwen3-ASR-Toolkit. This module handles audio loading with fallback mechanisms, intelligent Voice Activity Detection (VAD) based segmentation, and audio file management. For information about the CLI orchestration that uses these utilities, see [CLI Interface (call_api.py)](#4.1). For details about the API client integration, see [API Client (qwen3asr.py)](#4.3).

## Audio Loading Pipeline

The `load_audio` function provides robust audio file loading with a two-tier fallback mechanism to handle diverse input formats. The primary loader uses `librosa` for standard audio formats, with `ffmpeg` as a fallback for problematic files or unsupported formats.

### Loading Process Flow

```mermaid
flowchart TD
    INPUT["Input file_path"] --> LIBROSA_ATTEMPT["librosa.load(file_path, sr=16000)"]
    LIBROSA_ATTEMPT -->|"Success"| NORMALIZE["Return normalized wav_data"]
    LIBROSA_ATTEMPT -->|"Exception"| FFMPEG_FALLBACK["FFmpeg subprocess conversion"]
    
    FFMPEG_FALLBACK --> FFMPEG_CMD["ffmpeg -i input -ar 16000 -ac 1 -c:a pcm_s16le -f wav -"]
    FFMPEG_CMD --> SUBPROCESS["subprocess.Popen execution"]
    SUBPROCESS -->|"Success"| SOUNDFILE_READ["soundfile.read from BytesIO"]
    SUBPROCESS -->|"Error"| RUNTIME_ERROR["RuntimeError with FFmpeg stderr"]
    
    SOUNDFILE_READ --> NORMALIZE
    RUNTIME_ERROR --> FAILURE["Loading failure"]
    
    NORMALIZE --> OUTPUT["np.ndarray at 16kHz mono"]
```

The audio loading process ensures all output audio is standardized to 16kHz sample rate mono format, which is the required input format for the Qwen3-ASR API.

| Stage | Technology | Purpose |
|-------|------------|---------|
| Primary Loading | `librosa.load` | Fast loading of standard audio formats |
| Format Conversion | `ffmpeg` subprocess | Handles complex formats and video extraction |
| Final Processing | `soundfile.read` | Reads converted audio from memory buffer |

**Sources:** [qwen3_asr_toolkit/audio_tools.py:14-42]()

## VAD-Based Segmentation

The `process_vad` function implements intelligent audio segmentation using Silero VAD to split long audio files at natural speech boundaries while respecting API time limits.

### VAD Segmentation Algorithm

```mermaid
flowchart TD
    WAV_INPUT["Input wav array"] --> VAD_ANALYSIS["get_speech_timestamps with silero_vad"]
    VAD_ANALYSIS --> SPEECH_CHECK{{"Speech detected?"}}
    
    SPEECH_CHECK -->|"No"| VAD_ERROR["ValueError: No speech segments"]
    SPEECH_CHECK -->|"Yes"| POTENTIAL_SPLITS["Create potential_split_points_s from speech starts"]
    
    POTENTIAL_SPLITS --> TARGET_SPLITS["Calculate target splits at segment_threshold_s intervals"]
    TARGET_SPLITS --> CLOSEST_MATCH["Find closest speech boundaries to targets"]
    CLOSEST_MATCH --> MAX_CHECK["Check segments against max_segment_threshold_s"]
    
    MAX_CHECK --> SEGMENT_TOO_LONG{{"Segment > max_threshold?"}}
    SEGMENT_TOO_LONG -->|"Yes"| FORCE_SPLIT["Force equal subsegments"]
    SEGMENT_TOO_LONG -->|"No"| KEEP_SEGMENT["Keep segment boundary"]
    
    FORCE_SPLIT --> FINAL_SPLITS["final_ordered_splits"]
    KEEP_SEGMENT --> FINAL_SPLITS
    FINAL_SPLITS --> SEGMENT_EXTRACTION["Extract wav[start:end] for each segment"]
    SEGMENT_EXTRACTION --> OUTPUT_LIST["Return list[np.ndarray]"]
    
    VAD_ANALYSIS -->|"Exception"| FALLBACK_SPLIT["Simple time-based chunking at max_segment_threshold_s"]
    FALLBACK_SPLIT --> OUTPUT_LIST
```

### Segmentation Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `segment_threshold_s` | 120 | Target segment length in seconds |
| `max_segment_threshold_s` | 180 | Hard limit for segment length |
| `min_speech_duration_ms` | 1500 | Minimum speech segment to detect |
| `min_silence_duration_ms` | 500 | Minimum silence gap between speech |

The algorithm works in three phases:

1. **VAD Analysis**: Uses Silero VAD to detect speech timestamps and natural pause points
2. **Intelligent Splitting**: Places segment boundaries near target intervals but at detected speech boundaries
3. **Length Enforcement**: Ensures no segment exceeds the maximum threshold through forced subdivision

**Sources:** [qwen3_asr_toolkit/audio_tools.py:45-118]()

## Audio File Management

The `save_audio_file` function provides simple audio file output with automatic directory creation for temporary segment storage.

### File Operations

```mermaid
flowchart LR
    WAV_ARRAY["wav: np.ndarray"] --> MKDIR["os.makedirs(dirname, exist_ok=True)"]
    FILE_PATH["file_path: str"] --> MKDIR
    MKDIR --> SOUNDFILE_WRITE["sf.write(file_path, wav, WAV_SAMPLE_RATE)"]
    SOUNDFILE_WRITE --> SAVED_FILE["16kHz WAV file"]
```

This function is used to save audio segments to the temporary cache directory before API processing.

**Sources:** [qwen3_asr_toolkit/audio_tools.py:120-123]()

## Integration with Core System

The audio processing functions integrate with the main CLI orchestrator through a defined call sequence:

### Function Call Relationships

```mermaid
sequenceDiagram
    participant call_api as "call_api.main"
    participant load_audio as "audio_tools.load_audio"
    participant process_vad as "audio_tools.process_vad"
    participant save_audio_file as "audio_tools.save_audio_file"
    participant filesystem as "File System"
    
    call_api->>load_audio: "file_path"
    load_audio->>filesystem: "Read input file"
    load_audio->>call_api: "wav: np.ndarray"
    
    alt "Audio duration > 3 minutes"
        call_api->>process_vad: "wav, vad_model"
        process_vad->>call_api: "wav_list: list[np.ndarray]"
    else "Audio duration ≤ 3 minutes"  
        call_api->>call_api: "wav_list = [wav]"
    end
    
    loop "For each wav segment"
        call_api->>save_audio_file: "segment, temp_path"
        save_audio_file->>filesystem: "Write segment file"
    end
```

### Key Constants and Dependencies

| Constant/Import | Value/Module | Purpose |
|-----------------|--------------|---------|
| `WAV_SAMPLE_RATE` | 16000 | Standard sample rate for API compatibility |
| `librosa` | Audio processing library | Primary audio loading |
| `subprocess` | Python stdlib | FFmpeg execution |
| `soundfile` | Audio I/O library | Audio file writing |
| `silero_vad` | VAD library | Speech detection |
| `numpy` | Numerical library | Array operations |

The module maintains a clean separation of concerns by focusing solely on audio manipulation while providing standardized interfaces for the main processing pipeline.

**Sources:** [qwen3_asr_toolkit/audio_tools.py:1-12]()

---

# Page: API Client (qwen3asr.py)

# API Client (qwen3asr.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen3_asr_toolkit/qwen3asr.py](qwen3_asr_toolkit/qwen3asr.py)

</details>



This module provides the `QwenASR` class, which serves as a wrapper around the DashScope API for interacting with the Qwen3-ASR-Flash speech recognition service. The client handles file preprocessing, size optimization, retry logic, and error management for ASR requests.

For information about the overall CLI orchestration, see [CLI Interface (call_api.py)](#4.1). For audio preprocessing and segmentation, see [Audio Processing (audio_tools.py)](#4.2).

## Class Architecture

The module implements a single class that encapsulates all API interaction logic with built-in resilience features.

### QwenASR Class Structure

```mermaid
classDiagram
    class QwenASR {
        -model: str
        +__init__(model: str)
        +asr(wav_url: str, context: str) str
        -_handle_file_size_optimization()
        -_make_api_request()
        -_process_response()
    }
    
    class AudioSegment {
        +from_file()
        +export()
    }
    
    class dashscope {
        +MultiModalConversation.call()
    }
    
    QwenASR --> AudioSegment : "uses for compression"
    QwenASR --> dashscope : "makes API calls"
    
    note for QwenASR : "Handles retry logic\nFile size optimization\nError management"
```

**QwenASR Class Components:**

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `model` | ASR model identifier | Default: "qwen3-asr-flash" |
| `asr()` method | Main transcription interface | Accepts file paths or URLs |
| Retry mechanism | Handles API failures | MAX_API_RETRY = 10 attempts |
| File optimization | Reduces large file sizes | Converts files >10MB to MP3 |

Sources: [qwen3_asr_toolkit/qwen3asr.py:13-79]()

## API Request Flow

The `asr()` method implements a sophisticated request pipeline with multiple stages of processing and error handling.

### Request Processing Pipeline

```mermaid
flowchart TD
    START["asr(wav_url, context)"] --> URL_CHECK{"wav_url starts with 'http'?"}
    
    URL_CHECK -->|No| FILE_EXISTS{"File exists?"}
    URL_CHECK -->|Yes| BUILD_MSG["Build API messages"]
    
    FILE_EXISTS -->|Yes| SIZE_CHECK{"File size > 10MB?"}
    FILE_EXISTS -->|No| ASSERT_ERROR["AssertionError: file not exists"]
    
    SIZE_CHECK -->|Yes| CONVERT_MP3["Convert to MP3 using AudioSegment"]
    SIZE_CHECK -->|No| ADD_PREFIX["Add 'file://' prefix"]
    
    CONVERT_MP3 --> ADD_PREFIX
    ADD_PREFIX --> BUILD_MSG
    
    BUILD_MSG --> RETRY_LOOP["Retry loop (MAX_API_RETRY=10)"]
    
    RETRY_LOOP --> API_CALL["dashscope.MultiModalConversation.call()"]
    API_CALL --> STATUS_CHECK{"status_code == 200?"}
    
    STATUS_CHECK -->|No| RETRY_SLEEP["Sleep random(1-2s) and retry"]
    STATUS_CHECK -->|Yes| FINISH_CHECK{"finish_reason in ('stop', 'function_call')?"}
    
    FINISH_CHECK -->|No| ERROR_BREAK["Break with error"]
    FINISH_CHECK -->|Yes| EXTRACT_TEXT["Extract transcription text"]
    
    EXTRACT_TEXT --> RETURN["Return recog_text"]
    
    RETRY_SLEEP --> RETRY_LOOP
    ERROR_BREAK --> EXCEPTION["Raise Exception"]
    
    RETRY_LOOP -->|Max retries exceeded| EXCEPTION
```

**Key Processing Stages:**

1. **Input Validation** - Verifies file existence for local paths
2. **Size Optimization** - Converts large files (>10MB) to MP3 format  
3. **URL Formatting** - Adds `file://` prefix for local files
4. **API Request** - Builds multi-modal conversation messages
5. **Response Processing** - Extracts transcription text from API response

Sources: [qwen3_asr_toolkit/qwen3asr.py:17-72]()

## Configuration Parameters

The module defines several constants that control retry behavior and API interaction.

### Retry Configuration

```mermaid
graph LR
    subgraph "Retry Parameters"
        MAX_RETRY["MAX_API_RETRY = 10"]
        SLEEP_RANGE["API_RETRY_SLEEP = (1, 2)"]
    end
    
    subgraph "File Size Limits"
        SIZE_LIMIT["10MB threshold"]
        COMPRESSION["MP3 conversion"]
    end
    
    subgraph "API Options"
        ENABLE_LID["enable_lid: True"]
        ENABLE_ITN["enable_itn: False"]
    end
    
    MAX_RETRY --> SLEEP_RANGE
    SIZE_LIMIT --> COMPRESSION
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MAX_API_RETRY` | 10 | Maximum retry attempts for failed API calls |
| `API_RETRY_SLEEP` | (1, 2) | Random sleep range (seconds) between retries |
| File size threshold | 10MB | Triggers MP3 conversion for size reduction |
| `enable_lid` | True | Enables language identification in ASR |
| `enable_itn` | False | Disables inverse text normalization |

Sources: [qwen3_asr_toolkit/qwen3asr.py:9-11](), [qwen3_asr_toolkit/qwen3asr.py:54-57]()

## Error Handling and Resilience

The client implements comprehensive error handling to manage various failure scenarios during API interaction.

### Error Handling Strategy

```mermaid
stateDiagram-v2
    [*] --> APICall
    
    APICall --> Success : status_code == 200
    APICall --> HTTPError : status_code != 200
    APICall --> Exception : Network/parsing error
    
    HTTPError --> RetryLogic
    Exception --> RetryLogic
    
    RetryLogic --> CheckRetryCount
    CheckRetryCount --> Sleep : retries < MAX_API_RETRY
    CheckRetryCount --> FinalFailure : retries >= MAX_API_RETRY
    
    Sleep --> APICall
    
    Success --> CheckFinishReason
    CheckFinishReason --> ExtractText : finish_reason in ['stop', 'function_call']
    CheckFinishReason --> ErrorBreak : other finish_reason
    
    ExtractText --> [*]
    ErrorBreak --> FinalFailure
    FinalFailure --> [*]
    
    note right of RetryLogic
        Handles:
        - Network timeouts
        - HTTP errors
        - API rate limits
        - Parsing failures
    end note
```

**Error Types Handled:**

- **HTTP Status Errors** - Non-200 response codes trigger retries
- **Network Exceptions** - Connection failures and timeouts  
- **API Response Errors** - Invalid finish reasons or malformed responses
- **Data Validation Errors** - Special handling for "DataInspectionFailed" code
- **File System Errors** - Missing files cause immediate assertion failures

**Special Error Handling:**
- `DataInspectionFailed` errors break the retry loop immediately
- Random sleep intervals prevent API rate limiting
- File existence is validated before any API calls

Sources: [qwen3_asr_toolkit/qwen3asr.py:34-72]()

## Integration with DashScope API

The client integrates with Alibaba's DashScope service using the multi-modal conversation interface for speech recognition.

### API Message Structure

The client constructs multi-modal messages with system context and user audio content:

```mermaid
graph TB
    subgraph "API Message Format"
        MSG["messages[]"]
        
        SYSTEM["System Role"]
        USER["User Role"]
        
        SYSTEM_CONTENT["content: [{'text': context}]"]
        USER_CONTENT["content: [{'audio': wav_url}]"]
        
        MSG --> SYSTEM
        MSG --> USER
        SYSTEM --> SYSTEM_CONTENT
        USER --> USER_CONTENT
    end
    
    subgraph "API Configuration"
        MODEL["model: 'qwen3-asr-flash'"]
        FORMAT["result_format: 'message'"]
        ASR_OPTS["asr_options"]
        
        LID["enable_lid: True"]
        ITN["enable_itn: False"]
        
        ASR_OPTS --> LID
        ASR_OPTS --> ITN
    end
    
    subgraph "Response Processing"
        RESPONSE["response['output']['choices'][0]"]
        TEXT["message.content[0].text"]
        
        RESPONSE --> TEXT
    end
```

**Key Integration Points:**

- Uses `dashscope.MultiModalConversation.call()` for ASR requests
- Supports both local files (`file://` URLs) and remote URLs
- Processes context information through system role messages
- Extracts transcription from nested response structure

Sources: [qwen3_asr_toolkit/qwen3asr.py:36-66]()

## Usage Patterns

The `QwenASR` class is designed to be instantiated once and used for multiple transcription requests within the parallel processing pipeline.

### Typical Usage Flow

```mermaid
sequenceDiagram
    participant CallAPI as "call_api.py"
    participant QwenASR as "QwenASR instance"
    participant AudioSegment as "pydub.AudioSegment"
    participant DashScope as "dashscope API"
    
    CallAPI->>QwenASR: __init__(model="qwen3-asr-flash")
    
    loop For each audio chunk
        CallAPI->>QwenASR: asr(chunk_path, context="")
        
        QwenASR->>QwenASR: Check file size
        
        alt File > 10MB
            QwenASR->>AudioSegment: from_file(chunk_path)
            AudioSegment->>QwenASR: audio object
            QwenASR->>AudioSegment: export(mp3_path)
        end
        
        QwenASR->>DashScope: MultiModalConversation.call()
        DashScope->>QwenASR: API response
        
        QwenASR->>QwenASR: Extract transcription text
        QwenASR->>CallAPI: Return transcription
    end
```

The client is typically used within the thread pool executor managed by `call_api.py`, where multiple instances of the `asr()` method run concurrently to process audio chunks in parallel.

Sources: [qwen3_asr_toolkit/qwen3asr.py:75-78]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen3_asr_toolkit/__init__.py](qwen3_asr_toolkit/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides an overview of the development aspects of the Qwen3-ASR-Toolkit, including package structure, dependency management, and development environment setup. It serves as a guide for developers who want to understand, modify, or extend the toolkit's functionality.

For detailed information about individual core components and their implementation, see [Core Components](#4). For system architecture and data flow understanding, see [System Architecture](#3).

## Development Overview

The Qwen3-ASR-Toolkit is structured as a Python package with a clear separation of concerns across modules and a well-defined build and distribution system. The development structure enables both standalone usage and integration into larger systems.

### Package Development Structure

```mermaid
graph TB
    subgraph "Package Definition"
        SETUP["setup.py"]
        REQUIREMENTS["requirements.txt"]
        INIT["qwen3_asr_toolkit/__init__.py"]
    end
    
    subgraph "Core Implementation"
        CALL_API["qwen3_asr_toolkit/call_api.py"]
        AUDIO_TOOLS["qwen3_asr_toolkit/audio_tools.py"] 
        QWEN3ASR["qwen3_asr_toolkit/qwen3asr.py"]
    end
    
    subgraph "Entry Points"
        CLI_ENTRY["console_scripts: qwen3-asr"]
        MAIN_FUNC["call_api:main"]
    end
    
    subgraph "External Dependencies"
        DASHSCOPE["dashscope"]
        LIBROSA["librosa"]
        SILERO_VAD["silero_vad"]
        SOUNDFILE["soundfile"]
        PYDUB["pydub"]
        TQDM["tqdm"]
        NUMPY["numpy"]
    end
    
    SETUP --> CLI_ENTRY
    CLI_ENTRY --> MAIN_FUNC
    MAIN_FUNC --> CALL_API
    CALL_API --> AUDIO_TOOLS
    CALL_API --> QWEN3ASR
    
    REQUIREMENTS --> DASHSCOPE
    REQUIREMENTS --> LIBROSA
    REQUIREMENTS --> SILERO_VAD
    REQUIREMENTS --> SOUNDFILE
    REQUIREMENTS --> PYDUB
    REQUIREMENTS --> TQDM
    
    SETUP --> NUMPY
    SETUP --> DASHSCOPE
    SETUP --> LIBROSA
    SETUP --> SOUNDFILE
    SETUP --> SILERO_VAD
    SETUP --> PYDUB
    SETUP --> TQDM
```

Sources: [setup.py:1-33](), [requirements.txt:1-9](), [qwen3_asr_toolkit/__init__.py:1]()

### Development Workflow and Build Process

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant SETUPTOOLS as "setuptools.setup()"
    participant FIND_PACKAGES as "find_packages()"
    participant ENTRY_POINTS as "entry_points"
    participant INSTALL_REQUIRES as "install_requires"
    participant CONSOLE_SCRIPTS as "console_scripts"
    
    DEV->>SETUPTOOLS: "Execute setup.py"
    SETUPTOOLS->>FIND_PACKAGES: "Discover qwen3_asr_toolkit package"
    FIND_PACKAGES->>SETUPTOOLS: "Return package list"
    
    SETUPTOOLS->>INSTALL_REQUIRES: "Process dependencies"
    INSTALL_REQUIRES->>SETUPTOOLS: "dashscope, librosa, soundfile, etc."
    
    SETUPTOOLS->>ENTRY_POINTS: "Configure CLI access"
    ENTRY_POINTS->>CONSOLE_SCRIPTS: "qwen3-asr command"
    CONSOLE_SCRIPTS->>SETUPTOOLS: "qwen3_asr_toolkit.call_api:main"
    
    SETUPTOOLS->>DEV: "Package ready for installation"
```

Sources: [setup.py:1-6](), [setup.py:17-20](), [setup.py:8-16]()

## Package Configuration

The toolkit uses standard Python packaging conventions with `setuptools` as the build system. Key configuration elements include:

| Configuration Aspect | Implementation | Location |
|----------------------|----------------|----------|
| Package Discovery | `find_packages()` | [setup.py:6]() |
| CLI Entry Point | `qwen3-asr=qwen3_asr_toolkit.call_api:main` | [setup.py:17-20]() |
| Version Management | `version='1.0.1'` | [setup.py:5]() |
| Python Compatibility | `python_requires='>=3.8'` | [setup.py:32]() |
| Dependency Specification | `install_requires` list | [setup.py:8-16]() |

The package follows semantic versioning and maintains compatibility with Python 3.8 and above. Dependencies are specified both in `install_requires` within `setup.py` and separately in `requirements.txt` for development convenience.

Sources: [setup.py:5](), [setup.py:32](), [setup.py:8-16](), [requirements.txt:1-9]()

## Module Organization

The toolkit implements a three-module architecture within the `qwen3_asr_toolkit` package:

- **`call_api.py`**: Main orchestrator and CLI entry point containing the `main()` function
- **`audio_tools.py`**: Audio processing utilities for loading, VAD analysis, and file operations  
- **`qwen3asr.py`**: API client wrapper for DashScope integration

The `__init__.py` file serves as a package marker without additional functionality, following standard Python package conventions.

Sources: [qwen3_asr_toolkit/__init__.py:1](), [setup.py:19]()

## Development Subsections

For comprehensive development information, refer to the following specialized sections:

- **[Package Structure](#5.1)**: Detailed module organization, import structure, and code organization patterns
- **[Dependencies](#5.2)**: In-depth analysis of external libraries, their integration points, and dependency management strategies  
- **[Development Environment](#5.3)**: Development setup instructions, version control configuration, and licensing information

These subsections provide the technical details necessary for effective development and maintenance of the Qwen3-ASR-Toolkit.

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen3_asr_toolkit/__init__.py](qwen3_asr_toolkit/__init__.py)
- [setup.py](setup.py)

</details>



This document covers the Python package organization of the Qwen3-ASR-Toolkit, including module layout, entry point configuration, and distribution setup. For information about specific module functionality, see [Core Components](#4). For dependency details, see [Dependencies](#5.2).

## Package Organization

The Qwen3-ASR-Toolkit is structured as a standard Python package with a clear separation between the installable package and its configuration files. The package follows Python packaging best practices with a single top-level package containing all functional modules.

### Package Layout

```mermaid
graph TB
    subgraph "Repository Root"
        SETUP["setup.py<br/>Package configuration"]
        README["README.md<br/>Documentation"]
        LICENSE["LICENSE<br/>MIT license"]
        REQUIREMENTS["requirements.txt<br/>Dependencies"]
        GITIGNORE[".gitignore<br/>VCS exclusions"]
    end
    
    subgraph "qwen3_asr_toolkit Package"
        INIT["__init__.py<br/>Package marker"]
        CALL_API["call_api.py<br/>main() function"]
        AUDIO_TOOLS["audio_tools.py<br/>Audio utilities"]
        QWEN3ASR["qwen3asr.py<br/>QwenASR class"]
    end
    
    subgraph "Console Script Entry"
        CLI_COMMAND["qwen3-asr command<br/>Terminal executable"]
    end
    
    SETUP --> INIT
    SETUP --> CLI_COMMAND
    CLI_COMMAND --> CALL_API
    CALL_API --> AUDIO_TOOLS
    CALL_API --> QWEN3ASR
```

**Sources:** [setup.py:1-33](), [qwen3_asr_toolkit/__init__.py:1]()

## Distribution Configuration

The package distribution is configured through `setup.py` using the setuptools framework. The configuration defines both the package metadata and the runtime behavior including console script generation.

### Setup Configuration Details

| Configuration | Value | Description |
|---------------|-------|-------------|
| Package Name | `qwen3-asr-toolkit` | PyPI package name with hyphens |
| Version | `1.0.1` | Current release version |
| Python Requirement | `>=3.8` | Minimum Python version |
| Package Discovery | `find_packages()` | Automatic package detection |
| Author | He Wang | Package maintainer |
| License | MIT | Open source license |

The `setup.py` file also configures the console script entry point that creates the `qwen3-asr` command when the package is installed.

**Sources:** [setup.py:3-33]()

## Entry Point Configuration

The package provides a command-line interface through setuptools' console script mechanism. This creates a system-wide executable that users can run from any directory.

### Console Script Mapping

```mermaid
graph LR
    subgraph "Terminal"
        USER_CMD["qwen3-asr<br/>User command"]
    end
    
    subgraph "setuptools Entry Point"
        ENTRY_CONFIG["console_scripts<br/>qwen3-asr=qwen3_asr_toolkit.call_api:main"]
    end
    
    subgraph "Package Module"
        CALL_API_MODULE["qwen3_asr_toolkit.call_api"]
        MAIN_FUNCTION["main() function"]
    end
    
    USER_CMD --> ENTRY_CONFIG
    ENTRY_CONFIG --> CALL_API_MODULE
    CALL_API_MODULE --> MAIN_FUNCTION
```

The entry point configuration maps the `qwen3-asr` command to the `main` function in `qwen3_asr_toolkit.call_api`, enabling direct execution of the CLI interface after package installation.

**Sources:** [setup.py:17-21]()

## Module Structure

The `qwen3_asr_toolkit` package contains three main functional modules plus an `__init__.py` package marker. Each module has a specific responsibility within the audio transcription pipeline.

### Module Responsibilities

```mermaid
graph TB
    subgraph "qwen3_asr_toolkit Package"
        INIT_MODULE["__init__.py<br/>Empty package marker"]
        
        subgraph "CLI Layer"
            CALL_API_MODULE["call_api.py<br/>main(), argument parsing<br/>ThreadPoolExecutor coordination"]
        end
        
        subgraph "Processing Layer"
            AUDIO_TOOLS_MODULE["audio_tools.py<br/>load_audio(), process_vad()<br/>save_audio_file()"]
        end
        
        subgraph "API Layer"
            QWEN3ASR_MODULE["qwen3asr.py<br/>QwenASR class<br/>asr() method"]
        end
    end
    
    subgraph "External Dependencies"
        DASHSCOPE["dashscope<br/>API client"]
        LIBROSA["librosa<br/>Audio loading"]
        SILERO["silero_vad<br/>Voice detection"]
        SOUNDFILE["soundfile<br/>Audio I/O"]
        PYDUB["pydub<br/>Audio manipulation"]
        TQDM["tqdm<br/>Progress bars"]
    end
    
    CALL_API_MODULE --> AUDIO_TOOLS_MODULE
    CALL_API_MODULE --> QWEN3ASR_MODULE
    CALL_API_MODULE --> TQDM
    
    AUDIO_TOOLS_MODULE --> LIBROSA
    AUDIO_TOOLS_MODULE --> SILERO
    AUDIO_TOOLS_MODULE --> SOUNDFILE
    
    QWEN3ASR_MODULE --> DASHSCOPE
    QWEN3ASR_MODULE --> PYDUB
```

The package structure enables clear separation of concerns with the CLI layer orchestrating calls to specialized processing and API modules.

**Sources:** [setup.py:6](), [qwen3_asr_toolkit/__init__.py:1]()

## Package Installation Behavior

When installed via pip, the package performs several setup operations that enable the CLI functionality and integrate with the Python environment.

### Installation Process

```mermaid
sequenceDiagram
    participant PIP as "pip install"
    participant SETUPTOOLS as "setuptools"
    participant PYTHON_ENV as "Python Environment"
    participant CONSOLE as "Console Scripts"
    
    PIP->>SETUPTOOLS: "Execute setup.py"
    SETUPTOOLS->>SETUPTOOLS: "find_packages() discovery"
    SETUPTOOLS->>PYTHON_ENV: "Install qwen3_asr_toolkit module"
    SETUPTOOLS->>PIP: "Download dependencies from install_requires"
    PIP->>PYTHON_ENV: "Install dependencies"
    SETUPTOOLS->>CONSOLE: "Create qwen3-asr executable"
    CONSOLE->>PYTHON_ENV: "Link to qwen3_asr_toolkit.call_api:main"
```

The installation process creates both the importable Python package and the executable console command, making the toolkit available for both programmatic use and command-line operation.

**Sources:** [setup.py:8-16](), [setup.py:17-21]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document details the external dependencies required by the Qwen3-ASR-Toolkit, explaining their specific roles in the audio processing pipeline and API integration. For information about the overall package structure, see [Package Structure](#5.1). For development environment setup, see [Development Environment](#5.3).

## Purpose and Scope

The Qwen3-ASR-Toolkit relies on several specialized Python libraries to handle audio processing, API communication, and user interface functionality. This page categorizes these dependencies by their function and documents how they integrate into the toolkit's architecture.

## Core Audio Processing Dependencies

The toolkit's audio processing capabilities depend on four primary libraries that handle different aspects of audio manipulation and analysis.

### librosa
Primary audio loading and analysis library that provides robust audio file format support and signal processing capabilities. Used as the main audio loader with advanced resampling and format conversion features.

### silero_vad  
Voice Activity Detection model that enables intelligent audio segmentation. Analyzes audio streams to identify speech segments and natural pause points for optimal chunking.

### soundfile
Low-level audio I/O library for reading and writing audio files. Provides efficient WAV file operations for temporary chunk storage during processing.

### pydub
Audio manipulation library that handles format conversions and basic audio operations. Serves as a preprocessing layer for API-compatible audio formatting.

**Dependency Integration in Audio Pipeline**
```mermaid
graph TB
    subgraph "Audio Processing Layer"
        input[Input_Audio] --> load_audio["load_audio()"]
        load_audio --> librosa_load["librosa.load()"]
        load_audio --> ffmpeg_fallback["ffmpeg_subprocess"]
        
        librosa_load --> vad_check{"Duration > 3min?"}
        ffmpeg_fallback --> vad_check
        
        vad_check -->|Yes| process_vad["process_vad()"]
        vad_check -->|No| single_chunk["Single_Chunk"]
        
        process_vad --> silero_model["silero_vad.load_silero_vad()"]
        process_vad --> silero_detect["silero_vad.get_speech_timestamps()"]
        
        silero_detect --> save_audio["save_audio_file()"]
        single_chunk --> save_audio
        save_audio --> soundfile_write["soundfile.write()"]
        
        soundfile_write --> pydub_convert["pydub.AudioSegment"]
        pydub_convert --> api_ready["API_Ready_Chunks"]
    end
```

Sources: [requirements.txt:1-6]()

## API Integration Dependencies

### dashscope
Official Alibaba Cloud SDK that provides the client interface for the Qwen3-ASR-Flash API. Handles authentication, request formatting, and response parsing for speech recognition services.

**API Client Integration**
```mermaid
graph LR
    subgraph "qwen3asr_module"
        qwen_client["QwenASR.__init__()"] --> dashscope_import["import dashscope"]
        qwen_client --> set_api_key["dashscope.api_key"]
        
        asr_method["QwenASR.asr()"] --> audio_prep["pydub.AudioSegment"]
        audio_prep --> dashscope_call["dashscope.audio.asr.call()"]
        dashscope_call --> api_response["API_Response"]
    end
    
    subgraph "External_Service"
        api_response --> qwen_api["Qwen3-ASR-Flash_API"]
    end
```

Sources: [requirements.txt:1]()

## Utility and Interface Dependencies

### tqdm
Progress bar library that provides visual feedback during long-running operations. Displays processing progress for parallel API calls and chunk processing.

**Progress Tracking Integration**
```mermaid
graph TB
    subgraph "call_api_module"
        thread_pool["ThreadPoolExecutor"] --> submit_tasks["submit_parallel_tasks"]
        submit_tasks --> tqdm_bar["tqdm(total=num_chunks)"]
        
        tqdm_bar --> progress_update["pbar.update(1)"]
        progress_update --> completion_check{"All_chunks_done?"}
        completion_check -->|No| progress_update
        completion_check -->|Yes| tqdm_close["pbar.close()"]
    end
```

Sources: [requirements.txt:6]()

## Build and Packaging Dependencies

### setuptools
Modern Python packaging library that handles package building, dependency management, and distribution. Provides the infrastructure for creating installable packages and console script entry points.

### wheel
Binary package format for Python that enables faster installation and distribution. Creates platform-specific packages that can be installed without compilation.

**Package Build Dependencies**
```mermaid
graph LR
    subgraph "Package_Build_Process"
        setup_py["setup.py"] --> setuptools_import["import setuptools"]
        setuptools_import --> package_config["setuptools.setup()"]
        package_config --> entry_points["console_scripts entry"]
        
        build_wheel["python -m build"] --> wheel_format["wheel.bdist_wheel"]
        wheel_format --> distribution["qwen3_asr_toolkit-*.whl"]
    end
    
    subgraph "Installation"
        distribution --> pip_install["pip install"]
        pip_install --> cli_command["qwen3-asr command"]
    end
```

Sources: [requirements.txt:7-8]()

## Dependency Layer Architecture

The dependencies form a layered architecture where each layer serves specific system functions.

**Dependency Layers and Module Integration**
```mermaid
graph TB
    subgraph "Application_Layer"
        call_api["call_api.py"] --> audio_tools["audio_tools.py"]
        call_api --> qwen3asr["qwen3asr.py"]
    end
    
    subgraph "Interface_Layer"
        call_api --> tqdm["tqdm"]
        audio_tools --> progress_bars["Progress_Bars"]
    end
    
    subgraph "Processing_Layer"
        audio_tools --> librosa["librosa"]
        audio_tools --> silero_vad["silero_vad"]
        audio_tools --> soundfile["soundfile"]
        qwen3asr --> pydub["pydub"]
    end
    
    subgraph "Integration_Layer"
        qwen3asr --> dashscope["dashscope"]
        dashscope --> external_api["Qwen3-ASR-Flash_API"]
    end
    
    subgraph "Build_Layer"
        package_setup["setup.py"] --> setuptools["setuptools"]
        package_setup --> wheel["wheel"]
    end
```

Sources: [requirements.txt:1-8]()

## Dependency Categories Summary

| Category | Dependencies | Primary Module | Function |
|----------|-------------|----------------|----------|
| Audio Processing | `librosa`, `silero_vad`, `soundfile` | `audio_tools.py` | Audio loading, VAD analysis, file I/O |
| Audio Manipulation | `pydub` | `qwen3asr.py` | Format conversion, preprocessing |
| API Integration | `dashscope` | `qwen3asr.py` | Cloud API communication |
| User Interface | `tqdm` | `call_api.py` | Progress visualization |
| Build Tools | `setuptools`, `wheel` | `setup.py` | Package building, distribution |

## Version Management

All dependencies are specified without version constraints in [requirements.txt:1-8](), allowing for flexibility in dependency resolution while maintaining compatibility. The toolkit is designed to work with current stable versions of all listed dependencies.

Sources: [requirements.txt:1-8]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers the setup and configuration requirements for developing the Qwen3-ASR-Toolkit, including development environment preparation, version control exclusions, and licensing information. For information about the package structure and module organization, see [Package Structure](#5.1). For details about external dependencies and their integration, see [Dependencies](#5.2).

## Environment Setup Requirements

The development environment for Qwen3-ASR-Toolkit requires a Python environment with specific dependencies and proper configuration for audio processing, API integration, and machine learning model handling.

### Development File Structure

```mermaid
graph TB
    subgraph "Tracked Files"
        PACKAGE["qwen3_asr_toolkit/"]
        SETUP["setup.py"]
        REQUIREMENTS["requirements.txt"]
        README["README.md"]
        LICENSE_FILE["LICENSE"]
        GITIGNORE[".gitignore"]
    end
    
    subgraph "Excluded from Version Control"
        PYCACHE["__pycache__/"]
        MODELS["*.ckpt, *.pt"]
        AUDIO_FILES["*.wav, *.mp3"]
        OUTPUTS["outputs/"]
        ASSETS["assets/"]
        VENV["venv/, .env"]
        TEST_DATA["test/, /data"]
        SCRIPTS["*.sh"]
    end
    
    subgraph "Development Tools"
        IDE["IDE Configuration"]
        DEBUGGER["Debug Symbols"]
        COVERAGE["Coverage Reports"]
    end
    
    GITIGNORE -.-> PYCACHE
    GITIGNORE -.-> MODELS
    GITIGNORE -.-> AUDIO_FILES
    GITIGNORE -.-> OUTPUTS
    GITIGNORE -.-> ASSETS
    GITIGNORE -.-> VENV
    GITIGNORE -.-> TEST_DATA
    GITIGNORE -.-> SCRIPTS
```

**Sources:** [.gitignore:1-182]()

### Python Environment Configuration

The development environment requires Python with support for audio processing libraries and machine learning frameworks. The toolkit handles audio files and machine learning models that are excluded from version control to maintain repository cleanliness.

| Category | Excluded Files | Purpose |
|----------|----------------|---------|
| Python Runtime | `__pycache__/`, `*.py[cod]`, `*$py.class` | Compiled Python files |
| ML Models | `*.ckpt`, `*.pt` | PyTorch/checkpoint model files |
| Audio Processing | `*.wav`, `*.mp3` | Audio input/output files |
| Build Artifacts | `build/`, `dist/`, `*.egg-info/` | Package distribution files |
| Virtual Environments | `venv/`, `.env`, `ENV/` | Python virtual environments |
| Development Data | `test/`, `/data`, `assets/` | Test data and development assets |

**Sources:** [.gitignore:1-11](), [.gitignore:31-31](), [.gitignore:175-182]()

## Version Control Configuration

The `.gitignore` configuration ensures that temporary files, compiled artifacts, and development-specific content are excluded from the repository while maintaining a clean codebase.

### Critical Exclusions

```mermaid
graph LR
    subgraph "Runtime Exclusions"
        BYTECODE["*.py[cod]<br/>__pycache__/"]
        LOGS["*.log"]
        CACHE[".cache<br/>.pytest_cache/"]
    end
    
    subgraph "ML/Audio Exclusions"
        MODELS["*.ckpt<br/>*.pt"]
        AUDIO["*.wav<br/>*.mp3"]
        OUTPUTS["outputs/"]
    end
    
    subgraph "Development Exclusions"
        VENVS["venv/<br/>.env<br/>ENV/"]
        TESTDATA["test/<br/>/data"]
        SCRIPTS["*.sh"]
        ASSETS["assets/*<br/>/asset<br/>/config"]
    end
    
    subgraph "IDE/Tools Exclusions"
        COVERAGE[".coverage<br/>htmlcov/"]
        MYPY[".mypy_cache/"]
        JUPYTER[".ipynb_checkpoints"]
    end
```

**Sources:** [.gitignore:1-11](), [.gitignore:5-8](), [.gitignore:31-31](), [.gitignore:126-133](), [.gitignore:175-182]()

### Special Development Considerations

The configuration includes several project-specific exclusions that reflect the toolkit's focus on audio processing and machine learning:

1. **Model Files**: PyTorch model files (`*.pt`) and checkpoint files (`*.ckpt`) are excluded as they are typically large binary files downloaded during runtime
2. **Audio Processing**: All audio files (`*.wav`, `*.mp3`) are excluded since the toolkit processes user-provided audio files
3. **Asset Directories**: Multiple asset directories (`assets/*`, `/asset`, `/config`) are excluded, indicating the toolkit may work with external model configurations
4. **Test Data**: Both `test/` and `/data` directories are excluded to prevent large test datasets from being committed

**Sources:** [.gitignore:5-8](), [.gitignore:31-31](), [.gitignore:169-173](), [.gitignore:175-182]()

## Development Workflow

The development environment is configured to support audio processing development with proper isolation of runtime artifacts and model files.

### Development Environment Setup Flow

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant REPO as "Git Repository"
    participant VENV as "Virtual Environment"
    participant DEPS as "Dependencies"
    participant MODELS as "ML Models"
    
    DEV->>REPO: "git clone repository"
    DEV->>VENV: "python -m venv venv"
    DEV->>VENV: "source venv/bin/activate"
    DEV->>DEPS: "pip install -r requirements.txt"
    
    Note over MODELS: "Models downloaded at runtime"
    Note over VENV: "Excluded by .gitignore"
    
    DEV->>REPO: "Develop & test"
    DEV->>REPO: "git add tracked files only"
    
    Note over REPO: "*.wav, *.pt, __pycache__ excluded"
```

**Sources:** [.gitignore:126-133](), [.gitignore:1-11](), [.gitignore:175-182]()

## Licensing

The Qwen3-ASR-Toolkit is released under the MIT License, providing broad permissions for use, modification, and distribution.

### License Details

| Aspect | Details |
|--------|---------|
| License Type | MIT License |
| Copyright Holder | Qwen (2025) |
| Permissions | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| Conditions | Include copyright notice and license text in distributions |
| Limitations | No warranty provided |

The MIT License allows for both commercial and non-commercial use while requiring attribution to the original copyright holder. This licensing choice supports broad adoption and integration into various projects.

**Sources:** [LICENSE:1-22]()

### License Text Location

The complete license text is maintained in the `LICENSE` file at the repository root [LICENSE:1-22](). This file must be included in any distribution of the software to comply with the MIT License requirements [LICENSE:12-13]().

**Sources:** [LICENSE:1-22]()
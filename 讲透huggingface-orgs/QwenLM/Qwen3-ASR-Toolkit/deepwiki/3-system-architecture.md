<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR-Toolkit · page 3 System Architecture · fetched 2026-11-18 -->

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


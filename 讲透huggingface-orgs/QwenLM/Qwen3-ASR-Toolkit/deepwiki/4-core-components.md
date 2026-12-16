<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR-Toolkit · page 4 Core Components · fetched 2026-11-18 -->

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


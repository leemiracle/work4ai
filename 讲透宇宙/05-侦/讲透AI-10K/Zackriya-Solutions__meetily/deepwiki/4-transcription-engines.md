<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 4 Transcription Engines · fetched 2026-11-19 -->

# Transcription Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/constants.rs](frontend/src-tauri/src/audio/constants.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs.backup](frontend/src-tauri/src/audio/recording_commands.rs.backup)
- [frontend/src-tauri/src/audio/transcription/engine.rs](frontend/src-tauri/src/audio/transcription/engine.rs)
- [frontend/src-tauri/src/config.rs](frontend/src-tauri/src/config.rs)
- [frontend/src-tauri/src/parakeet_engine/commands.rs](frontend/src-tauri/src/parakeet_engine/commands.rs)
- [frontend/src-tauri/src/parakeet_engine/mod.rs](frontend/src-tauri/src/parakeet_engine/mod.rs)
- [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs](frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs)
- [frontend/src-tauri/src/whisper_engine/commands.rs](frontend/src-tauri/src/whisper_engine/commands.rs)
- [frontend/src-tauri/src/whisper_engine/whisper_engine.rs](frontend/src-tauri/src/whisper_engine/whisper_engine.rs)
- [frontend/src/components/RecordingStatusBar.tsx](frontend/src/components/RecordingStatusBar.tsx)
- [frontend/src/hooks/useTranscriptionModels.ts](frontend/src/hooks/useTranscriptionModels.ts)

</details>



This page covers the two local speech-to-text engines bundled with Meetily—**Whisper** (GGML-based) and **Parakeet** (ONNX Runtime-based)—along with the shared model lifecycle, Tauri command surfaces, and frontend components that manage them. Both engines run entirely on-device with no external API calls.

For details on how audio samples are captured and routed to these engines, see [Audio Recording System](#3). For model download UI and status state machine specifics, see [Model Download and Status Management](#4.3). For the Whisper engine in full detail, see [Whisper Engine](#4.1). For Parakeet in full detail, see [Parakeet Engine](#4.2).

---

## Engine Overview

Meetily ships two independent transcription engines. The user selects between them via the Settings page (`TranscriptSettings` component). The active engine and model are persisted in SQLite via `api_save_transcript_config`.

| Engine | Backend | Model Format | Quantization | Recommended Use |
|---|---|---|---|---|
| `localWhisper` | `whisper-rs` (whisper.cpp) | GGML `.bin` | f16, Q5_1, Q5_0 | Highest accuracy, multilingual |
| `parakeet` | ONNX Runtime | `.onnx` directory | FP32, Int8 | Real-time, recommended default |

The provider identifier strings `"localWhisper"` and `"parakeet"` are used throughout both Rust and TypeScript code as the canonical engine keys [frontend/src-tauri/src/audio/transcription/engine.rs:90-114]().

Sources: [frontend/src-tauri/src/audio/transcription/engine.rs:15-19](), [frontend/src-tauri/src/config.rs:6-12](), [frontend/src/hooks/useTranscriptionModels.ts:87-92]()

---

## Engine Selection

**Engine selection flow:**

```mermaid
flowchart TD
    TS["TranscriptSettings\n(TranscriptSettings.tsx)"]
    Select["provider Select dropdown\n'parakeet' | 'localWhisper'"]
    Save["invoke('api_save_transcript_config',\n{ provider, model, apiKey })"]
    DB["SQLite settings table"]

    TS --> Select
    Select --> Save
    Save --> DB

    DB --> RecordingStart["Recording start:\nvalidate_transcription_model_ready()"]
    RecordingStart --> EngineInvoke["invoke transcribe_audio\nper VAD speech segment"]
```

Sources: [frontend/src-tauri/src/audio/transcription/engine.rs:55-146](), [frontend/src/hooks/useTranscriptionModels.ts:44-106]()

At recording start, the pipeline calls `validate_transcription_model_ready` [frontend/src-tauri/src/audio/transcription/engine.rs:55-55](), which:
1. Checks the transcript configuration via `api_get_transcript_config` [frontend/src-tauri/src/audio/transcription/engine.rs:57-61]().
2. Ensures the appropriate engine is initialized (`whisper_init` or `parakeet_init`) [frontend/src-tauri/src/audio/transcription/engine.rs:94-117]().
3. Validates the model is ready, or triggers an automatic load of the default model [frontend/src-tauri/src/audio/transcription/engine.rs:103-127]().

---

## WhisperEngine

### Architecture

The `WhisperEngine` struct [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:36-50]() holds:

- `models_dir: PathBuf` — resolved from `app_data_dir/models` at startup.
- `current_context: Arc<RwLock<Option<WhisperContext>>>` — the loaded GGML context [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:38-38]().
- `current_model: Arc<RwLock<Option<String>>>` — name of the currently loaded model.
- `available_models: Arc<RwLock<HashMap<String, ModelInfo>>>` — in-memory discovery cache.
- `cancel_download_flag`, `active_downloads` — prevent concurrent downloads and support cancellation [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:47-49]().

A single global instance is held in `WHISPER_ENGINE: Mutex<Option<Arc<WhisperEngine>>>` [frontend/src-tauri/src/whisper_engine/commands.rs:8-8]().

**WhisperEngine internal structure:**

```mermaid
classDiagram
    class WhisperEngine {
        +models_dir: PathBuf
        +current_context: Arc~RwLock~Option~WhisperContext~~~
        +current_model: Arc~RwLock~Option~String~~~
        +available_models: Arc~RwLock~HashMap~String,ModelInfo~~~
        +cancel_download_flag: Arc~RwLock~Option~String~~~
        +active_downloads: Arc~RwLock~HashSet~String~~~
        +discover_models() Vec~ModelInfo~
        +load_model(model_name) Result
        +unload_model() bool
        +transcribe_audio(audio_data, language) Result~String~
    }
    class ModelInfo {
        +name: String
        +path: PathBuf
        +size_mb: u32
        +accuracy: String
        +speed: String
        +status: ModelStatus
        +description: String
    }
    class ModelStatus {
        Available
        Missing
        Downloading~progress:u8~
        Error~String~
        Corrupted~file_size,expected_min_size~
    }
    WhisperEngine --> ModelInfo
    ModelInfo --> ModelStatus
```

Sources: [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:17-50]()

### Model Variants

`discover_models()` enumerates model configurations from the `WHISPER_MODEL_CATALOG` [frontend/src-tauri/src/config.rs:18-36]():

| Model Name | File | Size | Accuracy | Speed |
|---|---|---|---|---|
| `tiny` | `ggml-tiny.bin` | 74 MB | Decent | Very Fast |
| `base` | `ggml-base.bin` | 142 MB | Good | Fast |
| `small` | `ggml-small.bin` | 466 MB | Good | Medium |
| `large-v3-turbo` | `ggml-large-v3-turbo.bin` | 1549 MB | High | Medium |

Quantized variants (e.g., `tiny-q5_1`, `large-v3-turbo-q5_0`) are also supported for lower memory usage and higher speed [frontend/src-tauri/src/config.rs:27-36]().

### GPU Acceleration

`detect_gpu_acceleration()` identifies hardware capabilities at engine creation [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:54-77]():

- **macOS (Metal)**: Detected via `WhisperCompiledBackend::Metal` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:56-59]().
- **CUDA**: Detected via `WhisperCompiledBackend::Cuda` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:60-63]().
- **Vulkan**: Detected via `WhisperCompiledBackend::Vulkan` [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:64-67]().

---

## ParakeetEngine

### Architecture

The `ParakeetEngine` struct [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:114-122]() holds:

- `models_dir: PathBuf` — resolved to `app_data_dir/models/parakeet` [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:127-146]().
- `current_model: Arc<RwLock<Option<ParakeetModel>>>` — the loaded ONNX model wrapper.
- `current_model_name: Arc<RwLock<Option<String>>>`.
- `available_models: Arc<RwLock<HashMap<String, ModelInfo>>>`.

A single global instance: `PARAKEET_ENGINE: Mutex<Option<Arc<ParakeetEngine>>>` [frontend/src-tauri/src/parakeet_engine/commands.rs:8-8]().

**ParakeetEngine and ParakeetModel structure:**

```mermaid
classDiagram
    class ParakeetEngine {
        +models_dir: PathBuf
        +current_model: Arc~RwLock~Option~ParakeetModel~~~
        +current_model_name: Arc~RwLock~Option~String~~~
        +available_models: Arc~RwLock~HashMap~String,ModelInfo~~~
        +discover_models() Vec~ModelInfo~
        +load_model(model_name) Result
    }
    class ParakeetModel {
        +encoder_session Session
        +decoder_joint_session Session
        +preprocessor_session Session
        +vocab Vec~String~
    }
    class ModelInfo {
        +name: String
        +path: PathBuf
        +size_mb: u32
        +quantization: QuantizationType
        +status: ModelStatus
    }
    ParakeetEngine --> ParakeetModel
    ParakeetEngine --> ModelInfo
```

Sources: [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:114-122](), [frontend/src-tauri/src/parakeet_engine/mod.rs:24-25]()

### Model Variants

Parakeet models are optimized for real-time performance using ONNX Runtime [frontend/src-tauri/src/parakeet_engine/mod.rs:1-12]().

| Model Name | Size | Quantization | Speed Rating |
|---|---|---|---|
| `parakeet-tdt-0.6b-v3-int8` | 670 MB | Int8 | Ultra Fast (v3) |
| `parakeet-tdt-0.6b-v2-int8` | 661 MB | Int8 | Fast (v2) |

Sources: [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:174-177](), [frontend/src-tauri/src/config.rs:12-12]()

---

## Shared Model Lifecycle

Both engines use a consistent `ModelStatus` enum to manage model availability.

**ModelStatus state machine:**

```mermaid
stateDiagram-v2
    [*] --> "Missing": model file/dir absent
    "Missing" --> "Downloading": download_model() called
    "Downloading" --> "Available": download completes
    "Downloading" --> "Error": network/IO failure
    "Available" --> "Corrupted": file size mismatch
```

Sources: [frontend/src-tauri/src/whisper_engine/whisper_engine.rs:17-23](), [frontend/src-tauri/src/parakeet_engine/parakeet_engine.rs:27-34]()

### Frontend Event System

The Rust engines emit Tauri events to update the UI during downloads and model loading.

| Event | Payload | Engine |
|---|---|---|
| `model-loading-started` | `{ modelName }` | Whisper [frontend/src-tauri/src/whisper_engine/commands.rs:138-145]() |
| `parakeet-model-loading-started` | `{ modelName }` | Parakeet [frontend/src-tauri/src/parakeet_engine/commands.rs:83-90]() |

---

## Frontend Components

The frontend provides specialized managers for each engine, integrated into the `TranscriptSettings` page.

**Component-to-command mapping:**

```mermaid
flowchart TD
    subgraph "Settings Page"
        TS["TranscriptSettings"]
        TS -->|"provider === 'localWhisper'"| MM["WhisperModelManager"]
        TS -->|"provider === 'parakeet'"| PMM["ParakeetModelManager"]
    end

    MM -->|"invoke"| WI2["whisper_init"]
    MM -->|"invoke"| WGA2["whisper_get_available_models"]

    PMM -->|"invoke"| PI2["parakeet_init"]
    PMM -->|"invoke"| PGA2["parakeet_get_available_models"]
```

Sources: [frontend/src/hooks/useTranscriptionModels.ts:44-79](), [frontend/src-tauri/src/whisper_engine/commands.rs:40-71](), [frontend/src-tauri/src/parakeet_engine/commands.rs:40-69]()

### Model Discovery

The `useTranscriptionModels` hook [frontend/src/hooks/useTranscriptionModels.ts:31-31]() centralizes model fetching from both engines. It calls `whisper_get_available_models` [frontend/src/hooks/useTranscriptionModels.ts:50-50]() and `parakeet_get_available_models` [frontend/src/hooks/useTranscriptionModels.ts:66-66]() to populate the model selection interface.

Sources: [frontend/src/hooks/useTranscriptionModels.ts:44-80](), [frontend/src-tauri/src/audio/transcription/engine.rs:149-183]()

---


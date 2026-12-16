<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android/moonshine-jni/moonshine-jni.cpp](android/moonshine-jni/moonshine-jni.cpp)
- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/benchmark.cpp](core/benchmark.cpp)
- [core/moonshine-cpp-test.cpp](core/moonshine-cpp-test.cpp)
- [core/moonshine-cpp.h](core/moonshine-cpp.h)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [images/moonshine-voice-architecture.png](images/moonshine-voice-architecture.png)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)

</details>



This page describes the overall system architecture of Moonshine Voice: the C++ core library, the ONNX Runtime inference layer, the language binding hierarchy, and the event-driven processing model. For detailed documentation on individual subsystems, see [Core C++ Library](#2.1), [Processing Pipeline](#2.2), and [ONNX Runtime Integration](#2.3). For API usage, see [Python API](#4), [Swift API](#5), [Android API](#6), and [C++ API](#7).

---

## Overview

Moonshine Voice is structured as a portable C++ core that runs on all supported platforms, exposed through a stable C API, with thin idiomatic wrappers for each supported language. All inference is handled via ONNX Runtime, which abstracts hardware differences across x86, ARM, and mobile targets.

**Layered structure (bottom to top):**

1. **ONNX Runtime** — cross-platform inference engine, vendored as pre-built binaries
2. **libmoonshine** — C++ core: VAD, ASR models, speaker identification, intent recognition
3. **C API** (`moonshine-c-api.h`) — stable ABI boundary; all language bindings call through this
4. **Language bindings** — Python, Swift/iOS/macOS, Android/JNI, C++ header wrapper

**Overall Architecture**

```mermaid
graph TB
  subgraph "Application Layer"
    PY["Python\n(moonshine_voice package)"]
    SW["Swift\n(MoonshineVoice XCFramework)"]
    AND["Android\n(ai.moonshine:moonshine-voice)"]
    CPP["C++\n(moonshine-cpp.h header-only)"]
  end

  subgraph "C ABI Boundary"
    CAPI["moonshine-c-api.h"]
  end

  subgraph "libmoonshine - C++ Core (core/)"
    TR["transcriber.cpp"]
    VAD["voice-activity-detector.cpp\nsilero-vad.cpp"]
    ASR["moonshine-streaming-model.cpp\nmoonshine-model.cpp"]
    SPK["speaker-embedding-model.cpp\nonline-clusterer.cpp"]
    INT["intent-recognizer.cpp\ngemma-embedding-model.cpp"]
    CAPI_IMPL["moonshine-c-api.cpp"]
    RESAMPLER["resampler.cpp"]
    CDIST["cosine-distance.cpp"]
  end

  subgraph "Inference Utilities"
    ORTUTILS["ort-utils/"]
    BINTOK["bin-tokenizer/"]
  end

  subgraph "ONNX Runtime"
    ORT["third-party/onnxruntime/"]
  end

  PY --> CAPI
  SW --> CAPI
  AND --> CAPI
  CPP --> CAPI
  CAPI --> CAPI_IMPL
  CAPI_IMPL --> TR
  TR --> VAD
  TR --> ASR
  TR --> SPK
  CAPI_IMPL --> INT
  VAD --> ORTUTILS
  ASR --> ORTUTILS
  SPK --> ORTUTILS
  INT --> ORTUTILS
  ASR --> BINTOK
  INT --> BINTOK
  ORTUTILS --> ORT
```

Sources: [core/CMakeLists.txt:44-70](), [core/moonshine-cpp.h:1-60](), [android/moonshine-jni/moonshine-jni.cpp:1-15](), [README.md:164-179]()

---

## C++ Core Library

The entire processing logic lives in `core/`. CMake assembles it into a single library target named `moonshine` ([core/CMakeLists.txt:63-70]()). The output is a shared library on Linux, macOS, and Android; a static framework on iOS and Windows.

### Source Modules

| File | Responsibility |
|---|---|
| `moonshine-c-api.cpp` | Implements all public C API functions declared in `moonshine-c-api.h` |
| `transcriber.cpp` | Orchestrates the full pipeline: VAD → ASR → speaker ID → event dispatch |
| `moonshine-streaming-model.cpp` | Streaming ASR with KV caching (encoder, adapter, decoder sessions) |
| `moonshine-model.cpp` | Non-streaming (batch) encoder-decoder ASR model |
| `voice-activity-detector.cpp` | Segments continuous audio into speech regions using configurable thresholds |
| `silero-vad.cpp` | Runs the Silero VAD ONNX model as a sub-component of the detector |
| `resampler.cpp` | Resamples arbitrary input sample rates to the 16 kHz required by models |
| `speaker-embedding-model.cpp` / `speaker-embedding-model-data.cpp` | Generates per-segment speaker embeddings (model weights are compiled in) |
| `online-clusterer.cpp` | Assigns speaker IDs using a Sequential Leader online clustering algorithm |
| `gemma-embedding-model.cpp` | Generates sentence embeddings (Gemma-based) for intent matching |
| `intent-recognizer.cpp` | Compares utterance embeddings to registered trigger phrases via cosine distance |
| `cosine-distance.cpp` | Utility: cosine distance computation used by intent recognizer and clusterer |

Sub-libraries compiled separately and linked into `moonshine`:

| Directory | Role |
|---|---|
| `core/ort-utils/` | Helpers for OrtSession lifecycle: loading, running, and freeing ONNX sessions |
| `core/bin-tokenizer/` | Decodes byte-level token sequences from ASR model output into UTF-8 strings |

Sources: [core/CMakeLists.txt:44-58](), [core/CMakeLists.txt:27-35]()

---

## C API Boundary

`core/moonshine-c-api.h` is the single point of integration for all language bindings. It exposes C-linkage functions that cover:

- Transcriber lifecycle: `moonshine_load_transcriber_from_files`, `moonshine_free_transcriber`
- Non-streaming transcription: `moonshine_transcribe_without_streaming`
- Stream management: `moonshine_create_stream`, `moonshine_start_stream`, `moonshine_stop_stream`, `moonshine_free_stream`
- Audio ingestion: `moonshine_transcribe_add_audio_to_stream`
- Transcription polling: `moonshine_transcribe_stream`
- Intent recognizer: `moonshine_load_intent_recognizer`, `moonshine_free_intent_recognizer`, `moonshine_register_intent`, `moonshine_process_utterance`

All handles are integer `int32_t` values. Error codes are returned as negative integers and mapped to strings via `moonshine_error_to_string`. This C ABI is stable across all platforms and language bindings.

Sources: [core/moonshine-cpp.h:50-60](), [android/moonshine-jni/moonshine-jni.cpp:171-232]()

---

## Language Binding Layers

**Binding Structure Diagram**

```mermaid
graph LR
  subgraph "C++ wrapper (header-only)"
    MTC["moonshine::Transcriber"]
    MTS["moonshine::Stream"]
    MTEL["moonshine::TranscriptEventListener"]
    MTE["moonshine::TranscriptEvent\n(LineStarted / LineUpdated /\nLineTextChanged / LineCompleted / Error)"]
  end

  subgraph "Python wrapper"
    PyT["moonshine_voice.Transcriber"]
    PyMT["moonshine_voice.MicTranscriber"]
    PyS["moonshine_voice.Stream"]
    PyIR["moonshine_voice.IntentRecognizer"]
  end

  subgraph "Swift wrapper"
    SwT["MoonshineVoice.Transcriber"]
    SwMT["MoonshineVoice.MicTranscriber"]
    SwS["MoonshineVoice.Stream"]
  end

  subgraph "Android / JNI"
    JNI["moonshine-jni.cpp\n(Java_ai_moonshine_voice_JNI_*)"]
    JavaT["ai.moonshine.voice.Transcriber"]
  end

  CAPI["moonshine-c-api.h"]

  MTC --> CAPI
  PyT --> CAPI
  SwT --> CAPI
  JNI --> CAPI
  JavaT --> JNI
  PyMT --> PyT
  SwMT --> SwT
  PyIR --> PyT
```

### C++ Header Wrapper (`moonshine-cpp.h`)

`core/moonshine-cpp.h` is a C++11 header-only library that wraps the C API. The main classes are:

- `moonshine::Transcriber` — owns an `int32_t handle_` and a `defaultStream_`; delegates to `moonshine_load_transcriber_from_files` on construction ([core/moonshine-cpp.h:748-758]())
- `moonshine::Stream` — holds an `int32_t handle_`; stores `objectListeners_` and `functionListeners_` vectors; calls `moonshine_transcribe_stream` on `updateTranscription()` ([core/moonshine-cpp.h:513-590]())
- `moonshine::TranscriptEventListener` — abstract base with virtual `onLineStarted`, `onLineUpdated`, `onLineTextChanged`, `onLineCompleted`, `onError`
- `moonshine::ModelArch` — enum: `TINY`, `BASE`, `TINY_STREAMING`, `BASE_STREAMING`, `SMALL_STREAMING`, `MEDIUM_STREAMING`

### Python Binding

Distributed as the `moonshine-voice` PyPI package. Python code calls the native `moonshine` shared library directly using ctypes or cffi. The package ships the `libmoonshine` shared object alongside the Python source. Classes mirror the C++ wrapper.

### Swift Binding

Distributed as the `moonshine-swift` Swift Package. It wraps a prebuilt XCFramework that bundles the static `moonshine.framework` (which includes ONNX Runtime merged in via `libtool`) for both iOS and macOS slices. Swift classes (`MoonshineVoice.Transcriber`, `MoonshineVoice.Stream`, `MoonshineVoice.MicTranscriber`) call through to `moonshine-c-api.h` via a bridging header.

### Android Binding

Published as the Maven artifact `ai.moonshine:moonshine-voice`. The JNI layer at `android/moonshine-jni/moonshine-jni.cpp` exposes functions named `Java_ai_moonshine_voice_JNI_*` that convert between Java objects and the C API structs ([android/moonshine-jni/moonshine-jni.cpp:171-232]()). `transcript_t` / `transcript_line_t` structs are marshalled to/from Java `TranscriptLine` and `Transcript` objects.

| Platform | Distribution | Key Native Entry Point |
|---|---|---|
| Python | PyPI `moonshine-voice` | `libmoonshine.so` / `.dylib` / `.dll` |
| Swift/iOS/macOS | SPM `moonshine-swift` | `moonshine.xcframework` (static) |
| Android | Maven `ai.moonshine:moonshine-voice` | `moonshine-jni.cpp` → `libmoonshine.so` |
| C++ | Binary release / CMake | `moonshine-cpp.h` (header) + `libmoonshine` |

Sources: [core/moonshine-cpp.h:396-507](), [android/moonshine-jni/moonshine-jni.cpp:171-330](), [python/pyproject.toml:1-50](), [build.gradle.kts:47-49](), [core/CMakeLists.txt:62-70]()

---

## Event-Driven Processing Model

The library communicates results to applications entirely through events, not through polling. The flow from audio input to event emission is:

**Processing Pipeline and Event Dispatch**

```mermaid
sequenceDiagram
  participant App as "Application"
  participant Stream as "moonshine::Stream"
  participant CAPI as "moonshine-c-api.h"
  participant Tr as "transcriber.cpp"
  participant VAD as "voice-activity-detector.cpp"
  participant ASR as "moonshine-streaming-model.cpp"
  participant Spk as "speaker-embedding-model.cpp +\nonline-clusterer.cpp"

  App->>Stream: "addAudio(audioData, sampleRate)"
  Stream->>CAPI: "moonshine_transcribe_add_audio_to_stream()"
  CAPI->>Tr: "add audio to ring buffer"
  Tr->>VAD: "detect speech segments"
  VAD->>ASR: "segment audio"
  ASR->>Spk: "transcribed text + audio"
  Spk-->>Tr: "speaker_id assigned to line"

  Note over Stream: "updateInterval_ timer elapses\nor stop() called"
  App->>Stream: "updateTranscription() [or auto-triggered]"
  Stream->>CAPI: "moonshine_transcribe_stream()"
  CAPI-->>Stream: "transcript_t* with updated lines"
  Stream->>Stream: "notifyFromTranscript()"
  Stream-->>App: "onLineStarted(LineStarted&)"
  Stream-->>App: "onLineTextChanged(LineTextChanged&)"
  Stream-->>App: "onLineCompleted(LineCompleted&)"
```

### Event Types

Each event carries a `TranscriptLine` and a `streamHandle`. The four main event types are dispatched based on flags on each `TranscriptLine` returned from the C API:

| Event Class | Condition in `notifyFromTranscript` | Meaning |
|---|---|---|
| `LineStarted` | `line.isNew == true` | A new speech segment began |
| `LineUpdated` | `line.isUpdated && !line.isNew && !line.isComplete` | Non-text properties of an existing line changed |
| `LineTextChanged` | `line.hasTextChanged == true` | The transcript text of a line was updated |
| `LineCompleted` | `line.isComplete && line.isUpdated` | A speech segment is finalized |
| `Error` | On exception in stream operations | Processing error occurred |

Dispatch logic is in `Stream::notifyFromTranscript` ([core/moonshine-cpp.h:645-660]()).

### Listener Registration

Two listener variants are supported on both `Stream` and `Transcriber`:

- **Object listener**: `addListener(TranscriptEventListener*)` — stores raw pointer in `objectListeners_`; caller manages lifetime
- **Function listener**: `addListener(std::function<void(const TranscriptEvent&)>)` — stored in `functionListeners_`

Multiple listeners can be registered; all receive every event. Listener exceptions are caught and re-emitted as `Error` events to avoid breaking the stream ([core/moonshine-cpp.h:662-740]()).

### Stream vs. Transcriber

A `Transcriber` owns one default `Stream` (lazily created) and exposes `start()`, `stop()`, `addAudio()`, and `updateTranscription()` as pass-through methods for the single-source case. For multi-source use, `createStream()` returns independent `Stream` objects that share the underlying model resources but maintain separate audio buffers and transcript state.

```mermaid
graph TD
  T["moonshine::Transcriber\n(handle_: int32_t)"]
  DS["defaultStream_: unique_ptr<Stream>"]
  S1["Stream 1\n(handle_: int32_t)"]
  S2["Stream 2\n(handle_: int32_t)"]
  L1["TranscriptEventListener* (objectListeners_)"]
  L2["function<void(TranscriptEvent)> (functionListeners_)"]

  T --> DS
  T -- "createStream()" --> S1
  T -- "createStream()" --> S2
  DS --> L1
  DS --> L2
  S1 --> L1
  S2 --> L1
```

Sources: [core/moonshine-cpp.h:645-660](), [core/moonshine-cpp.h:513-590](), [core/moonshine-cpp.h:817-830](), [README.md:271-288]()

---

## ONNX Runtime Integration

ONNX Runtime is the sole inference backend. Pre-built binaries for all supported platforms are vendored under `core/third-party/onnxruntime/`. Platform selection is handled at CMake time via `core/third-party/onnxruntime/find-ort-library-path.cmake` ([core/CMakeLists.txt:25]()).

The `ort-utils/` sub-library provides shared helpers for:
- Opening and managing `OrtSession` objects
- Preparing and running inference with named input/output tensors
- Error checking and memory management for ONNX Runtime types

The `bin-tokenizer/` sub-library handles converting model token output (byte-level encoding) back to UTF-8 text, used by both ASR and embedding models.

For iOS/Swift builds, ONNX Runtime is merged into the static framework binary at build time via `libtool` ([core/CMakeLists.txt:131-140]()) so the XCFramework is self-contained.

Sources: [core/CMakeLists.txt:25-35](), [core/CMakeLists.txt:131-140](), [core/CMakeLists.txt:88-94]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 9 Internal Components · fetched 2026-11-19 -->

# Internal Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/bin-tokenizer/bin-tokenizer.cpp](core/bin-tokenizer/bin-tokenizer.cpp)
- [core/moonshine-utils/CMakeLists.txt](core/moonshine-utils/CMakeLists.txt)
- [core/resampler.cpp](core/resampler.cpp)
- [core/third-party/onnxruntime/lib/ios/README.md](core/third-party/onnxruntime/lib/ios/README.md)
- [core/third-party/onnxruntime/lib/ios/arm64/libonnxruntime.a](core/third-party/onnxruntime/lib/ios/arm64/libonnxruntime.a)
- [core/third-party/onnxruntime/lib/ios/simulator/libonnxruntime.a](core/third-party/onnxruntime/lib/ios/simulator/libonnxruntime.a)
- [core/third-party/onnxruntime/lib/macos/arm64/libonnxruntime.a](core/third-party/onnxruntime/lib/macos/arm64/libonnxruntime.a)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)

</details>



This page is a technical reference for contributors and advanced integrators covering the C++ source modules that make up `libmoonshine`. It describes what each module does, how the modules depend on each other, and where shared utilities fit in.

For the public API surfaces that sit on top of these internals, see the [C++ API](#7), [Python API](#4), [Swift API](#5), and [Android API](#6) pages. For ONNX Runtime integration specifically, see [ONNX Runtime Integration](#2.3).

---

## Source Module Inventory

All modules listed below are compiled into `libmoonshine` by [core/CMakeLists.txt:44-58]().

| Source File | Class / Symbol | Role |
|---|---|---|
| `moonshine-c-api.cpp` | C API functions | Public C interface; thin wrappers over `Transcriber` and `IntentRecognizer` |
| `transcriber.cpp` | `Transcriber` | Central pipeline coordinator: VAD → ASR → speaker ID → event emission |
| `moonshine-model.cpp` | `MoonshineModel` | Non-streaming ONNX encoder-decoder inference |
| `moonshine-streaming-model.cpp` | `MoonshineStreamingModel`, `MoonshineStreamingState` | Five-session streaming ONNX inference with KV caching |
| `voice-activity-detector.cpp` | `VoiceActivityDetector` | Segments audio into speech / silence spans |
| `silero-vad.cpp` | `SileroVad` | ONNX wrapper for the Silero VAD model |
| `resampler.cpp` | `resample_audio`, `downsample_audio`, `upsample_audio` | Sample-rate conversion to 16 kHz |
| `speaker-embedding-model.cpp` | `SpeakerEmbeddingModel` | Generates fixed-size speaker embeddings from audio |
| `speaker-embedding-model-data.cpp` | Embedded binary data | Model weights bundled into the library binary |
| `online-clusterer.cpp` | `OnlineClusterer` | Sequential Leader Algorithm for real-time speaker clustering |
| `gemma-embedding-model.cpp` | `GemmaEmbeddingModel` | Text embedding via Gemma ONNX model |
| `intent-recognizer.cpp` | `IntentRecognizer` | Cosine-distance matching of utterances to registered intent phrases |
| `cosine-distance.cpp` | `cosine_distance` | Vector similarity primitive used by `IntentRecognizer` |

Sources: [core/CMakeLists.txt:44-58]()

---

## Component Dependency Diagram

The diagram below maps each major runtime component to its source file and shows compile-time and runtime dependencies between them.

**Diagram: libmoonshine Internal Component Graph**

```mermaid
graph TD
    subgraph "libmoonshine"
        CAPI["moonshine-c-api.cpp\n(C API)"]
        TR["transcriber.cpp\n(Transcriber)"]
        MM["moonshine-model.cpp\n(MoonshineModel)"]
        SM["moonshine-streaming-model.cpp\n(MoonshineStreamingModel)"]
        VAD["voice-activity-detector.cpp\n(VoiceActivityDetector)"]
        SVAD["silero-vad.cpp\n(SileroVad)"]
        RSMP["resampler.cpp\n(resample_audio)"]
        SEM["speaker-embedding-model.cpp\n(SpeakerEmbeddingModel)"]
        SEMD["speaker-embedding-model-data.cpp"]
        OC["online-clusterer.cpp\n(OnlineClusterer)"]
        GEM["gemma-embedding-model.cpp\n(GemmaEmbeddingModel)"]
        IR["intent-recognizer.cpp\n(IntentRecognizer)"]
        CD["cosine-distance.cpp\n(cosine_distance)"]
    end

    subgraph "Utility Libraries"
        ORT["ort-utils\n(OrtSession helpers)"]
        BT["bin-tokenizer\n(BinTokenizer)"]
        MU["moonshine-utils\n(string-utils, debug-utils)"]
    end

    ONNX["ONNX Runtime\n(libonnxruntime)"]

    CAPI --> TR
    CAPI --> IR
    TR --> VAD
    TR --> SM
    TR --> MM
    TR --> SEM
    TR --> OC
    VAD --> SVAD
    VAD --> RSMP
    SVAD --> ORT
    SM --> ORT
    SM --> BT
    MM --> ORT
    MM --> BT
    SEM --> SEMD
    SEM --> RSMP
    IR --> GEM
    IR --> CD
    GEM --> ORT
    GEM --> BT
    ORT --> ONNX
    BT --> MU
    ORT --> MU
```

Sources: [core/CMakeLists.txt:44-161]()

---

## Utility Libraries

Three static libraries are built alongside `libmoonshine` and are not part of its public API.

### `moonshine-utils`

Defined in [core/moonshine-utils/CMakeLists.txt]().

| Source | Contents |
|---|---|
| `string-utils.cpp` | String trimming, `replace_all`, and other text helpers |
| `debug-utils.cpp` | Logging/assertion helpers; Android `log` integration |

Used by `ort-utils` and `bin-tokenizer`.

### `ort-utils`

Wraps the raw ONNX Runtime C API into C++ convenience types. Provides `OrtSession` lifecycle management, tensor creation helpers, and platform-specific library path resolution. See [ONNX Runtime Integration](#2.3) for a full description.

### `bin-tokenizer`

Implements `BinTokenizer` in [core/bin-tokenizer/bin-tokenizer.cpp](). Reads a compact binary file where each token is represented as a length-prefixed byte sequence. Provides:

- `BinTokenizer(const char *path, ...)` — file-based constructor
- `BinTokenizer(const uint8_t *data, size_t size, ...)` — in-memory constructor (used when weights are embedded)
- `tokens_to_text<T>(...)` — converts a token sequence to a UTF-8 string
- `text_to_tokens<T>(...)` — encodes text back to tokens using longest-match search

The `space_string` parameter replaces the ASCII space character with a model-specific sentinel (e.g., `▁`) during encoding.

Sources: [core/bin-tokenizer/bin-tokenizer.cpp:1-82](), [core/moonshine-utils/CMakeLists.txt]()

---

## Resampler

`resampler.cpp` provides three free functions:

| Function | Algorithm |
|---|---|
| `resample_audio` | Dispatches to downsample or upsample based on rates |
| `downsample_audio` | Box (averaging) filter over the input range for each output sample |
| `upsample_audio` | Linear interpolation between adjacent samples |

Both `VoiceActivityDetector` and `SpeakerEmbeddingModel` use this to normalize incoming audio to 16 kHz before inference.

Sources: [core/resampler.cpp:1-87]()

---

## Cosine Distance

`cosine-distance.cpp` provides the `cosine_distance` primitive used by `IntentRecognizer` to compare text embedding vectors. It returns a value in [0, 2] where 0 means identical direction and 2 means opposite.

---

## Major Subsystems

Each subsystem has a dedicated child page with implementation details.

### Voice Activity Detection (VAD)

`VoiceActivityDetector` in `voice-activity-detector.cpp` consumes raw PCM audio and emits `VoiceActivitySegment` structs marking speech boundaries. It delegates ONNX inference to `SileroVad` in `silero-vad.cpp`.

→ See [Voice Activity Detection](#9.1) for threshold parameters, window sizes, and the resampling path.

### Streaming Model

`MoonshineStreamingModel` in `moonshine-streaming-model.cpp` runs five ONNX Runtime sessions (frontend, encoder, adapter, cross KV, decoder KV) and manages `MoonshineStreamingState` KV caches.

→ See [Streaming Model Architecture](#9.2) for session descriptions, KV cache invalidation, and speculative decoding.

### Speaker Identification

`SpeakerEmbeddingModel` in `speaker-embedding-model.cpp` produces embedding vectors from audio frames. `OnlineClusterer` in `online-clusterer.cpp` assigns speaker IDs using the Sequential Leader Algorithm with centroid averaging.

→ See [Speaker Identification](#9.3) for the clustering algorithm, threshold scaling, and `speaker_id` surface on `TranscriptLine`.

### Intent Recognition Engine

`IntentRecognizer` in `intent-recognizer.cpp` embeds utterances with `GemmaEmbeddingModel` and matches them against registered phrases via `cosine_distance`. Results are dispatched through the C API.

→ See [Intent Recognition Engine](#9.4) for embedding generation, threshold configuration, and dispatch mechanics.

---

## Diagram: Source Files Mapped to Subsystems

**Diagram: Source-to-Subsystem Mapping**

```mermaid
graph LR
    subgraph "VAD Subsystem (9.1)"
        SVAD["silero-vad.cpp\n(SileroVad)"]
        VAD["voice-activity-detector.cpp\n(VoiceActivityDetector)"]
        RSMP1["resampler.cpp"]
        VAD --> SVAD
        VAD --> RSMP1
    end

    subgraph "ASR Subsystem (9.2)"
        SM["moonshine-streaming-model.cpp\n(MoonshineStreamingModel)"]
        MM["moonshine-model.cpp\n(MoonshineModel)"]
        BT["bin-tokenizer\n(BinTokenizer)"]
        SM --> BT
        MM --> BT
    end

    subgraph "Speaker ID Subsystem (9.3)"
        SEM["speaker-embedding-model.cpp\n(SpeakerEmbeddingModel)"]
        OC["online-clusterer.cpp\n(OnlineClusterer)"]
        SEMD["speaker-embedding-model-data.cpp"]
        RSMP2["resampler.cpp"]
        SEM --> SEMD
        SEM --> RSMP2
    end

    subgraph "Intent Subsystem (9.4)"
        GEM["gemma-embedding-model.cpp\n(GemmaEmbeddingModel)"]
        IR["intent-recognizer.cpp\n(IntentRecognizer)"]
        CD["cosine-distance.cpp\n(cosine_distance)"]
        IR --> GEM
        IR --> CD
    end

    subgraph "Pipeline Coordinator"
        TR["transcriber.cpp\n(Transcriber)"]
        CAPI["moonshine-c-api.cpp"]
    end

    CAPI --> TR
    TR --> VAD
    TR --> SM
    TR --> MM
    TR --> SEM
    TR --> OC
    CAPI --> IR
```

Sources: [core/CMakeLists.txt:44-58]()

---

## Test Executables

The build system compiles a separate test binary for each major component. These are skipped on Windows shared builds due to symbol export limitations.

| Test Executable | Source |
|---|---|
| `moonshine-c-api-test` | `moonshine-c-api-test.cpp` |
| `moonshine-cpp-test` | `moonshine-cpp-test.cpp` (compiled as C++11 to verify API backwards compatibility) |
| `voice-activity-detector-test` | `voice-activity-detector-test.cpp` |
| `resampler-test` | `resampler-test.cpp` |
| `cosine-distance-test` | `cosine-distance-test.cpp` |
| `transcriber-test` | `transcriber-test.cpp` |
| `intent-recognizer-test` | `intent-recognizer-test.cpp` |
| `gemma-embedding-model-test` | `gemma-embedding-model-test.cpp` |
| `speaker-embedding-model-test` | `speaker-embedding-model-test.cpp` |
| `online-clusterer-test` | `online-clusterer-test.cpp` |

Sources: [core/CMakeLists.txt:163-474]()

---


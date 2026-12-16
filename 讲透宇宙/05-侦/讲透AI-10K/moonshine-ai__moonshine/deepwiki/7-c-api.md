<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 7 C++ API · fetched 2026-11-19 -->

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/moonshine-jni/moonshine-jni.cpp](android/moonshine-jni/moonshine-jni.cpp)
- [core/benchmark.cpp](core/benchmark.cpp)
- [core/moonshine-c-api.h](core/moonshine-c-api.h)
- [core/moonshine-cpp-test.cpp](core/moonshine-cpp-test.cpp)
- [core/moonshine-cpp.h](core/moonshine-cpp.h)
- [scripts/build-pip.bat](scripts/build-pip.bat)

</details>



This page covers direct integration of Moonshine Voice from C or C++ applications. It introduces both available interfaces: the low-level C API defined in `core/moonshine-c-api.h` and the header-only C++ wrapper defined in `core/moonshine-cpp.h`. Detailed reference for each is in the sub-pages: [C++ Transcriber and Stream](#7.1) and [C API Reference](#7.2).

For information on the Python bindings built on top of this C API, see [Python API](#4). For the Swift bindings, see [Swift API](#5). For Android/JNI bindings, see [Android API](#6).

---

## Overview

The Moonshine C++ integration layer is organized into two files:

| File | Language | Style |
|---|---|---|
| `core/moonshine-c-api.h` | C (C99) | Procedural, handle-based |
| `core/moonshine-cpp.h` | C++ (C++11, header-only) | Object-oriented, RAII, event-driven |

All higher-level language bindings (Python, Swift, Android/JNI) wrap `moonshine-c-api.h`. The C++ wrapper `moonshine-cpp.h` is a direct, thin layer over the C API that adds RAII lifetime management, typed event dispatch, and `std::exception`-based error handling.

All C API calls are documented as thread-safe. Calls on a single transcriber handle are serialized internally.

Sources: [core/moonshine-c-api.h:1-69](), [core/moonshine-cpp.h:1-51]()

---

## Architecture

**Diagram: API Layering**

```mermaid
graph TD
    AppCpp["C++ Application"]
    AppC["C Application"]
    CppWrapper["moonshine-cpp.h\n(namespace moonshine)"]
    CAPI["moonshine-c-api.h\n(extern C)"]
    Libmoonshine["libmoonshine\n(core C++ library)"]

    AppCpp --> CppWrapper
    AppC --> CAPI
    CppWrapper --> CAPI
    CAPI --> Libmoonshine
```

**Diagram: Key Types and Their Relationships**

```mermaid
classDiagram
    class Transcriber {
        +Transcriber(modelPath, ModelArch, updateInterval)
        +transcribeWithoutStreaming(audioData, sampleRate, flags) Transcript
        +createStream(updateInterval, flags) Stream
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +updateTranscription(flags) Transcript
        +addListener(TranscriptEventListener*)
        +close()
        -handle_ int32_t
        -defaultStream_ Stream
    }

    class Stream {
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +updateTranscription(flags) Transcript
        +addListener(TranscriptEventListener*)
        +close()
        -handle_ int32_t
        -transcriber_ Transcriber*
    }

    class Transcript {
        +lines vector~TranscriptLine~
    }

    class TranscriptLine {
        +text string
        +startTime float
        +duration float
        +lineId uint64_t
        +isComplete bool
        +isUpdated bool
        +isNew bool
        +hasTextChanged bool
        +hasSpeakerId bool
        +speakerId uint64_t
        +speakerIndex uint32_t
        +audioData vector~float~
    }

    class TranscriptEventListener {
        <<abstract>>
        +onLineStarted(LineStarted)
        +onLineUpdated(LineUpdated)
        +onLineTextChanged(LineTextChanged)
        +onLineCompleted(LineCompleted)
        +onError(Error)
    }

    class TranscriptEvent {
        +line TranscriptLine
        +streamHandle int32_t
        +type Type
    }

    Transcriber "1" --> "0..1" Stream : "defaultStream_"
    Transcriber --> Transcript : "returns"
    Stream --> Transcript : "returns"
    Transcript --> TranscriptLine : "contains"
    TranscriptEvent --> TranscriptLine : "carries"
    Stream --> TranscriptEventListener : "notifies"
```

Sources: [core/moonshine-cpp.h:53-510]()

---

## C++ Wrapper (`moonshine-cpp.h`)

`moonshine-cpp.h` is a single-file, header-only C++11 library. Include it in place of `moonshine-c-api.h`; it includes the C header automatically.

### `ModelArch` Enum

Maps model size/variant selections to the C API integer constants:

| C++ Enum Value | C Constant | Description |
|---|---|---|
| `ModelArch::TINY` | `MOONSHINE_MODEL_ARCH_TINY` | Non-streaming, tiny |
| `ModelArch::BASE` | `MOONSHINE_MODEL_ARCH_BASE` | Non-streaming, base |
| `ModelArch::TINY_STREAMING` | `MOONSHINE_MODEL_ARCH_TINY_STREAMING` | Streaming, tiny |
| `ModelArch::BASE_STREAMING` | `MOONSHINE_MODEL_ARCH_BASE_STREAMING` | Streaming, base |
| `ModelArch::SMALL_STREAMING` | `MOONSHINE_MODEL_ARCH_SMALL_STREAMING` | Streaming, small |
| `ModelArch::MEDIUM_STREAMING` | `MOONSHINE_MODEL_ARCH_MEDIUM_STREAMING` | Streaming, medium |

Sources: [core/moonshine-cpp.h:62-70](), [core/moonshine-c-api.h:97-103]()

### `TranscriptLine` and `Transcript`

`TranscriptLine` wraps `transcript_line_t` from the C API. Its constructor at [core/moonshine-cpp.h:130-149]() copies all fields and converts the `audio_data` pointer into a `std::vector<float>`.

Key fields on `TranscriptLine`:

| Field | Type | Notes |
|---|---|---|
| `text` | `std::string` | UTF-8 transcription |
| `startTime` | `float` | Seconds from start of stream/array |
| `duration` | `float` | Length of this segment in seconds |
| `lineId` | `uint64_t` | Stable 64-bit random identifier |
| `isComplete` | `bool` | Streaming: speaker finished this segment |
| `isUpdated` | `bool` | Streaming: updated since last call |
| `isNew` | `bool` | Streaming: newly appeared since last call |
| `hasTextChanged` | `bool` | Streaming: text changed since last call |
| `hasSpeakerId` | `bool` | Whether speaker diarization is available |
| `speakerId` | `uint64_t` | 64-bit speaker identifier |
| `speakerIndex` | `uint32_t` | Order of this speaker in the transcript |
| `audioData` | `std::vector<float>` | 16 kHz float PCM, –1.0 to 1.0 |
| `lastTranscriptionLatencyMs` | `int32_t` | Streaming: latency of last transcription |

`Transcript` holds a `std::vector<TranscriptLine>` and is constructed from a `transcript_t*` pointer at [core/moonshine-cpp.h:174-183]().

Sources: [core/moonshine-cpp.h:74-193]()

### Event System

**Diagram: Event Dispatch Flow**

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Stream as "moonshine::Stream"
    participant CAPI as "moonshine_transcribe_stream()"
    participant Notify as "notifyFromTranscript()"
    participant Listener as "TranscriptEventListener"

    Caller->>Stream: "addAudio(audioData, sampleRate)"
    Stream->>CAPI: "moonshine_transcribe_add_audio_to_stream()"
    Stream->>CAPI: "moonshine_transcribe_stream() [if interval elapsed]"
    CAPI-->>Stream: "transcript_t*"
    Stream->>Notify: "notifyFromTranscript(transcript)"
    Notify->>Listener: "onLineStarted() [if isNew]"
    Notify->>Listener: "onLineUpdated() [if isUpdated && !isNew && !isComplete]"
    Notify->>Listener: "onLineTextChanged() [if hasTextChanged]"
    Notify->>Listener: "onLineCompleted() [if isComplete && isUpdated]"
```

The five event types in the `moonshine` namespace all extend `TranscriptEvent`:

| Class | Condition Emitted |
|---|---|
| `LineStarted` | `line.isNew == true` |
| `LineUpdated` | `line.isUpdated && !line.isNew && !line.isComplete` |
| `LineTextChanged` | `line.hasTextChanged == true` |
| `LineCompleted` | `line.isComplete && line.isUpdated` |
| `Error` | Exception in transcription or in a listener callback |

Dispatch logic is in `Stream::notifyFromTranscript` at [core/moonshine-cpp.h:645-660]() and `Stream::emit` at [core/moonshine-cpp.h:662-740]().

`TranscriptEventListener` is an abstract base class [core/moonshine-cpp.h:276-294](). All methods have default no-op implementations, so only the events of interest need to be overridden.

Listeners can also be added as `std::function<void(const TranscriptEvent&)>` objects. Note that removal of function-based listeners is best-effort only because `std::function` targets are not reliably comparable; prefer pointer-based listeners when removal is required [core/moonshine-cpp.h:609-630]().

Sources: [core/moonshine-cpp.h:195-294](), [core/moonshine-cpp.h:645-745]()

### `MoonshineException`

Thrown by the C++ wrapper whenever a C API function returns a negative error code. The message is the human-readable string from `moonshine_error_to_string`. See [core/moonshine-cpp.h:299-303]() and the `checkError` helper at [core/moonshine-cpp.h:878-892]().

### `Transcriber` Class

Constructed with a path to a model directory, a `ModelArch`, and an optional `updateInterval` (default 0.5 s). Internally calls `moonshine_load_transcriber_from_files` [core/moonshine-cpp.h:748-758]().

Key behaviors:

- **Copying is disabled.** Only move construction and move assignment are supported.
- `close()` frees the default stream (if any), then frees the transcriber handle via `moonshine_free_transcriber`.
- `start()` / `stop()` / `addAudio()` / `updateTranscription()` / `addListener()` all delegate to an internal default `Stream`, which is lazily created on first use via `getDefaultStream()`.
- `transcribeWithoutStreaming()` bypasses streaming and returns a complete `Transcript` for a full audio buffer in one call.
- `createStream()` returns a new, independent `Stream` object that the caller owns.

Sources: [core/moonshine-cpp.h:396-507](), [core/moonshine-cpp.h:748-884]()

### `Stream` Class

Manages one independent audio stream on a `Transcriber`. A single `Transcriber` can have multiple concurrent `Stream` objects, each processing a separate audio source.

- Constructed via `Transcriber::createStream()` or `Transcriber::getDefaultStream()`.
- Copying is disabled; move is supported.
- `addAudio()` appends audio to the stream buffer and triggers `updateTranscription()` automatically when `updateInterval_` seconds of audio have accumulated since the last update [core/moonshine-cpp.h:567-581]().
- `stop()` calls `moonshine_stop_stream` then calls `updateTranscription(0)` to flush any remaining audio and emit final events [core/moonshine-cpp.h:556-565]().
- `close()` calls `moonshine_free_stream` and clears all listeners.

Sources: [core/moonshine-cpp.h:308-390](), [core/moonshine-cpp.h:512-643]()

---

## C API (`moonshine-c-api.h`)

The C API is the foundation all bindings share. Handles are `int32_t` values. A negative return value indicates an error; pass it to `moonshine_error_to_string` for a human-readable description.

### Constants

| Constant | Value | Purpose |
|---|---|---|
| `MOONSHINE_HEADER_VERSION` | `20000` | Pass to loader functions for compatibility |
| `MOONSHINE_ERROR_NONE` | `0` | No error |
| `MOONSHINE_ERROR_UNKNOWN` | `-1` | Unspecified error |
| `MOONSHINE_ERROR_INVALID_HANDLE` | `-2` | Bad transcriber or stream handle |
| `MOONSHINE_ERROR_INVALID_ARGUMENT` | `-3` | Bad argument |
| `MOONSHINE_FLAG_FORCE_UPDATE` | `1 << 0` | Force full analysis in `moonshine_transcribe_stream` |

Sources: [core/moonshine-c-api.h:87-112]()

### Data Structures

**`transcript_line_t`** — one phrase of speech [core/moonshine-c-api.h:169-202]()

**`transcript_t`** — full result, array of `transcript_line_t` [core/moonshine-c-api.h:205-208]()

**`transcriber_option_t`** — key/value string pair for advanced transcriber configuration [core/moonshine-c-api.h:121-124]()

Memory for `transcript_t` and all data it references is owned by the transcriber and is valid only until the next call to that transcriber or until the transcriber is freed.

### Transcriber Lifecycle Functions

| Function | Description |
|---|---|
| `moonshine_load_transcriber_from_files(path, model_arch, options, options_count, version)` | Load from a model directory on disk |
| `moonshine_load_transcriber_from_memory(encoder_data, ..., decoder_data, ..., tokenizer_data, ..., model_arch, options, options_count, version)` | Load from in-memory buffers |
| `moonshine_free_transcriber(handle)` | Release all resources |
| `moonshine_get_version()` | Returns the loaded library version |
| `moonshine_error_to_string(error)` | Human-readable error message |
| `moonshine_transcript_to_string(transcript)` | Debug string for a transcript |

`moonshine_load_transcriber_from_files` expects these files in the model directory: `encoder_model.ort`, `decoder_model_merged.ort`, and `tokenizer.bin` [core/moonshine-c-api.h:228-265]().

Sources: [core/moonshine-c-api.h:211-282]()

### Non-Streaming Transcription

```
moonshine_transcribe_without_streaming(transcriber_handle, audio_data, audio_length, sample_rate, flags, &out_transcript)
```

Processes a complete audio buffer at once. Suitable for file transcription. Audio must be float PCM in the range –1.0 to 1.0; the library resamples internally to 16 kHz if needed [core/moonshine-c-api.h:284-319]().

### Streaming Transcription

**Diagram: Streaming API Call Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "moonshine-c-api"

    App->>API: "moonshine_load_transcriber_from_files()"
    API-->>App: "transcriber_handle"
    App->>API: "moonshine_create_stream(transcriber_handle, flags)"
    API-->>App: "stream_handle"
    App->>API: "moonshine_start_stream(transcriber_handle, stream_handle)"

    loop "audio loop"
        App->>API: "moonshine_transcribe_add_audio_to_stream(..., audio, length, sample_rate, 0)"
        App->>API: "moonshine_transcribe_stream(..., flags, &out_transcript)"
        API-->>App: "transcript_t*"
    end

    App->>API: "moonshine_stop_stream(transcriber_handle, stream_handle)"
    App->>API: "moonshine_transcribe_stream(..., 0, &out_transcript)"
    App->>API: "moonshine_free_stream(transcriber_handle, stream_handle)"
    App->>API: "moonshine_free_transcriber(transcriber_handle)"
```

| Function | Description |
|---|---|
| `moonshine_create_stream(transcriber_handle, flags)` | Returns a stream handle |
| `moonshine_free_stream(transcriber_handle, stream_handle)` | Release stream resources |
| `moonshine_start_stream(transcriber_handle, stream_handle)` | Begin a fresh recording segment |
| `moonshine_stop_stream(transcriber_handle, stream_handle)` | Signal end of audio |
| `moonshine_transcribe_add_audio_to_stream(...)` | Enqueue audio samples; does not transcribe |
| `moonshine_transcribe_stream(transcriber_handle, stream_handle, flags, &out_transcript)` | Run inference and return updated transcript |

`moonshine_transcribe_add_audio_to_stream` is safe to call from time-critical threads. By default `moonshine_transcribe_stream` skips analysis if fewer than 200 ms of new samples have arrived; use `MOONSHINE_FLAG_FORCE_UPDATE` to bypass this [core/moonshine-c-api.h:455-485]().

Streaming result guarantees (from the C API documentation):
- Lines are never removed, only added.
- Only the last line may be incomplete.
- Line IDs are stable identifiers across repeated calls.
- Updated lines appear only at the end of the list.

Sources: [core/moonshine-c-api.h:322-485]()

### Intent Recognizer Functions

The C API also exposes an intent recognizer backed by an embedding model. These functions are separate from the transcription pipeline but can be integrated with it.

| Function | Description |
|---|---|
| `moonshine_create_intent_recognizer(model_path, model_arch, model_variant, threshold)` | Load embedding model; returns handle |
| `moonshine_free_intent_recognizer(handle)` | Release resources |
| `moonshine_register_intent(handle, trigger_phrase, callback, user_data)` | Register a phrase and callback |
| `moonshine_unregister_intent(handle, trigger_phrase)` | Remove a registered phrase |
| `moonshine_process_utterance(handle, utterance)` | Run similarity check; fires callback if above threshold |
| `moonshine_set_intent_threshold(handle, threshold)` | Update similarity threshold (0.0–1.0) |
| `moonshine_get_intent_threshold(handle)` | Read current threshold |
| `moonshine_get_intent_count(handle)` | Number of registered intents |
| `moonshine_clear_intents(handle)` | Remove all registered intents |

`model_variant` accepts `"fp32"`, `"fp16"`, `"q8"`, `"q4"`, or `"q4f16"` (default: `"q4"`). Only `MOONSHINE_EMBEDDING_MODEL_ARCH_GEMMA_300M` is currently supported [core/moonshine-c-api.h:489-574]().

The `moonshine_intent_callback` type is defined as [core/moonshine-c-api.h:498-501]():

```
typedef void (*moonshine_intent_callback)(void *user_data,
                                          const char *trigger_phrase,
                                          const char *utterance,
                                          float similarity);
```

Sources: [core/moonshine-c-api.h:487-574]()

---

## Choosing Between the C and C++ APIs

| Concern | C API | C++ API |
|---|---|---|
| Language compatibility | C and C++ | C++11 and later |
| Lifetime management | Manual (`free_*` calls) | RAII destructors |
| Error handling | Integer return codes | `MoonshineException` |
| Event dispatch | Poll `transcript_t` fields | Virtual callbacks / `std::function` |
| Header size | Single header | Single header (includes C header) |
| FFI / binding authoring | Preferred starting point | Not needed |

For new C++ projects, `moonshine-cpp.h` is the recommended starting point. For FFI, language binding authorship, or environments without a C++ runtime, use `moonshine-c-api.h` directly.

Sources: [core/moonshine-cpp.h:1-51](), [core/moonshine-c-api.h:1-69]()

---


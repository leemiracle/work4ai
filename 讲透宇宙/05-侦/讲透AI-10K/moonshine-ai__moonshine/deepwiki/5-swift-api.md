<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 5 Swift API · fetched 2026-11-19 -->

# Swift API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/moonshine-utils/test-utils.h](core/moonshine-utils/test-utils.h)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.xcworkspace/contents.xcworkspacedata](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcshareddata/xcschemes/BasicTranscription.xcscheme](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcshareddata/xcschemes/BasicTranscription.xcscheme)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcuserdata/petewarden.xcuserdatad/xcschemes/xcschememanagement.plist](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcuserdata/petewarden.xcuserdatad/xcschemes/xcschememanagement.plist)
- [examples/macos/BasicTranscription/project.yml](examples/macos/BasicTranscription/project.yml)
- [scripts/build-swift.sh](scripts/build-swift.sh)
- [swift/Package.swift](swift/Package.swift)
- [swift/Package.swift.remote](swift/Package.swift.remote)
- [swift/README.md](swift/README.md)
- [swift/Sources/MoonshineVoice/Errors.swift](swift/Sources/MoonshineVoice/Errors.swift)
- [swift/Sources/MoonshineVoice/Events.swift](swift/Sources/MoonshineVoice/Events.swift)
- [swift/Sources/MoonshineVoice/MoonshineAPI.swift](swift/Sources/MoonshineVoice/MoonshineAPI.swift)
- [swift/Sources/MoonshineVoice/Stream.swift](swift/Sources/MoonshineVoice/Stream.swift)
- [swift/Sources/MoonshineVoice/Transcriber.swift](swift/Sources/MoonshineVoice/Transcriber.swift)
- [swift/Sources/MoonshineVoice/Transcript.swift](swift/Sources/MoonshineVoice/Transcript.swift)
- [swift/Tests/MoonshineVoiceTests/TranscriberTests.swift](swift/Tests/MoonshineVoiceTests/TranscriberTests.swift)

</details>



This page covers the `MoonshineVoice` Swift package: its package structure, binary framework dependency, public types, and the relationship between its classes. It targets iOS and macOS developers integrating Moonshine Voice into native Apple platform applications.

For step-by-step integration instructions using Swift Package Manager, see [Swift Package Integration](#5.3). For the `MicTranscriber` class that wraps `AVAudioEngine`, see [MicTranscriber](#5.2). For `Transcriber` and `Stream` API details, see [Transcriber and Stream](#5.1).

---

## Package Structure

The Swift package lives in the `swift/` directory and is defined by [swift/Package.swift]().

| Layer | Target Name | Type | Role |
|---|---|---|---|
| C library wrapper | `Moonshine` | Binary XCFramework | Wraps the compiled C API (`moonshine-c-api.h`) |
| Swift API | `MoonshineVoice` | Static library | Public Swift classes and protocols |
| Tests | `MoonshineVoiceTests` | Test target | XCTest-based integration tests |

**Supported platforms:**
- iOS 14+
- macOS 13+

The `MoonshineVoice` target depends on `Moonshine` (the binary XCFramework) and links `libc++` via linker settings [swift/Package.swift:26-28]().

---

## XCFramework Binary Target

The `Moonshine` binary target bundles the compiled C core for all supported architectures. In development, the local path `Moonshine.xcframework` is used. In released versions distributed via SPM, a remote URL and SHA256 checksum are used instead [swift/Package.swift.remote:14-20]().

The XCFramework contains slices for:
- `ios-arm64` (physical devices)
- `ios-arm64_x86_64-simulator` (simulator)
- `macos-arm64_x86_64` (macOS)

Each slice includes `moonshine-c-api.h` and a `module.modulemap` so that Swift can import the C API directly as `import Moonshine` [scripts/build-swift.sh:59-70]().

---

## Source File Layout

**Title: MoonshineVoice source file organization**

```mermaid
graph TD
    subgraph "swift/Sources/MoonshineVoice"
        A["Transcriber.swift\n(Transcriber)"]
        B["Stream.swift\n(Stream)"]
        C["MoonshineAPI.swift\n(MoonshineAPI, TranscriberOption)"]
        D["Transcript.swift\n(Transcript, TranscriptLine)"]
        E["Events.swift\n(TranscriptEvent, LineStarted,\nLineUpdated, LineTextChanged,\nLineCompleted, TranscriptError)"]
        F["Errors.swift\n(MoonshineError, checkError)"]
        G["MicTranscriber.swift\n(MicTranscriber)"]
    end

    A --> C
    A --> B
    B --> C
    B --> D
    B --> E
    C --> D
    A --> E
    A --> F
    B --> F
    G --> A
```

Sources: [swift/Sources/MoonshineVoice/Transcriber.swift](), [swift/Sources/MoonshineVoice/Stream.swift](), [swift/Sources/MoonshineVoice/MoonshineAPI.swift](), [swift/Sources/MoonshineVoice/Transcript.swift](), [swift/Sources/MoonshineVoice/Events.swift](), [swift/Sources/MoonshineVoice/Errors.swift]()

---

## Public Types Summary

**Title: Public API surface of MoonshineVoice**

```mermaid
classDiagram
    class Transcriber {
        +init(modelPath: String, modelArch: ModelArch, options: [TranscriberOption]?)
        +transcribeWithoutStreaming(audioData: [Float], sampleRate: Int32) Transcript
        +createStream(updateInterval: TimeInterval, flags: UInt32) Stream
        +start()
        +stop()
        +addAudio([Float], sampleRate: Int32)
        +updateTranscription() Transcript
        +addListener(TranscriptEventListener)
        +addListener(closure)
        +close()
    }

    class Stream {
        +start()
        +stop()
        +addAudio([Float], sampleRate: Int32)
        +updateTranscription(flags: UInt32) Transcript
        +addListener(TranscriptEventListener)
        +addListener(closure)
        +removeListener(TranscriptEventListener)
        +removeAllListeners()
        +isActive() Bool
        +close()
    }

    class MicTranscriber {
        +start()
        +stop()
        +addListener(TranscriptEventListener)
    }

    class TranscriptEventListener {
        <<protocol>>
        +onLineStarted(LineStarted)
        +onLineUpdated(LineUpdated)
        +onLineTextChanged(LineTextChanged)
        +onLineCompleted(LineCompleted)
        +onError(TranscriptError)
    }

    class Transcript {
        +lines: [TranscriptLine]
    }

    class TranscriptLine {
        +text: String
        +startTime: Float
        +duration: Float
        +lineId: UInt64
        +isComplete: Bool
        +isUpdated: Bool
        +isNew: Bool
        +hasTextChanged: Bool
        +hasSpeakerId: Bool
        +speakerId: UInt64
        +speakerIndex: UInt32
        +audioData: [Float]?
    }

    class MoonshineError {
        <<enum>>
        unknown
        invalidHandle
        invalidArgument
        custom(message, code)
    }

    class ModelArch {
        <<enum>>
        tiny
        base
    }

    class TranscriberOption {
        +name: String
        +value: String
    }

    Transcriber --> Stream : "creates / delegates to"
    MicTranscriber --> Transcriber : "wraps"
    Stream --> Transcript : "returns"
    Transcript --> TranscriptLine : "contains"
    Stream --> TranscriptEventListener : "notifies"
    Transcriber ..> TranscriberOption : "init param"
    Transcriber ..> ModelArch : "init param"
```

Sources: [swift/Sources/MoonshineVoice/Transcriber.swift](), [swift/Sources/MoonshineVoice/Stream.swift](), [swift/Sources/MoonshineVoice/Transcript.swift](), [swift/Sources/MoonshineVoice/Events.swift](), [swift/Sources/MoonshineVoice/Errors.swift](), [swift/Sources/MoonshineVoice/MoonshineAPI.swift]()

---

## Core Classes

### `Transcriber`

Defined in [swift/Sources/MoonshineVoice/Transcriber.swift](). The primary entry point for transcription. On initialization it calls `MoonshineAPI.shared.loadTranscriberFromFiles(...)`, which invokes the C API function `moonshine_load_transcriber_from_files`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `modelPath` | `String` | — | Path to directory containing model ONNX files |
| `modelArch` | `ModelArch` | `.base` | Model architecture (`.tiny` or `.base`) |
| `options` | `[TranscriberOption]?` | `nil` | Advanced key-value options (e.g. `save_input_wav_path`) |

`Transcriber` maintains a *default stream* internally. Calling `start()`, `stop()`, `addAudio()`, `updateTranscription()`, and `addListener()` directly on a `Transcriber` instance delegates to this default stream. For managing multiple concurrent audio sources, call `createStream()` to obtain independent `Stream` objects [swift/Sources/MoonshineVoice/Transcriber.swift:109-155]().

`transcribeWithoutStreaming(audioData:sampleRate:flags:)` bypasses the streaming pipeline and processes audio as a single batch, returning a `Transcript` directly [swift/Sources/MoonshineVoice/Transcriber.swift:71-82]().

Always call `close()` when finished, or wrap usage with `defer { transcriber.close() }`. The `deinit` also calls `close()` as a safety net.

---

### `Stream`

Defined in [swift/Sources/MoonshineVoice/Stream.swift](). Manages one real-time audio source feeding the transcriber.

**Key behaviors:**

- `addAudio(_:sampleRate:)` accumulates PCM samples (normalized `Float`, −1.0 to 1.0) and triggers `updateTranscription()` automatically when `streamTime - lastUpdateTime >= updateInterval` [swift/Sources/MoonshineVoice/Stream.swift:60-78]().
- `stop()` sets `isActive_` to `false`, calls `moonshine_stop_stream`, then forces a final `updateTranscription(flags: TranscribeStreamFlags.flagForceUpdate)` to emit any remaining audio results [swift/Sources/MoonshineVoice/Stream.swift:40-50]().
- `updateTranscription(flags:)` calls `MoonshineAPI.transcribeStream(...)`, which invokes `moonshine_transcribe_stream`, then calls `notifyFromTranscript(_:)` to dispatch events to all registered listeners [swift/Sources/MoonshineVoice/Stream.swift:84-93]().

**Listener registration** supports two forms:
- Closure: `addListener { event in ... }` — closures may throw; errors are caught and re-emitted as `TranscriptError` events.
- Protocol object: `addListener(myListenerObject)` — the object must conform to `TranscriptEventListener`.

> **Note:** Closure-based listeners cannot be reliably removed by identity due to Swift limitations. Use `TranscriptEventListener` objects if listener removal is required [swift/Sources/MoonshineVoice/Stream.swift:110-122]().

**`TranscribeStreamFlags`**

| Constant | Value | Effect |
|---|---|---|
| `flagForceUpdate` | `1 << 0` | Forces a transcription update even if no new audio was added |

Defined in [swift/Sources/MoonshineVoice/MoonshineAPI.swift:4-6]().

---

### `MoonshineAPI`

Defined in [swift/Sources/MoonshineVoice/MoonshineAPI.swift](). Internal singleton (`MoonshineAPI.shared`) that wraps every call to the C API imported from `import Moonshine`. Not part of the public API surface.

Responsibilities:
- Converts Swift types to C-compatible types (strings to C strings, `[Float]` to `UnsafePointer<Float>`)
- Calls C functions: `moonshine_load_transcriber_from_files`, `moonshine_free_transcriber`, `moonshine_transcribe_without_streaming`, `moonshine_create_stream`, `moonshine_start_stream`, `moonshine_stop_stream`, `moonshine_transcribe_add_audio_to_stream`, `moonshine_transcribe_stream`, `moonshine_free_stream`
- Parses `transcript_t` C structs into Swift `Transcript` / `TranscriptLine` values via `parseTranscript(_:)` [swift/Sources/MoonshineVoice/MoonshineAPI.swift:205-260]()

---

### `TranscriptLine` and `Transcript`

Defined in [swift/Sources/MoonshineVoice/Transcript.swift]().

`TranscriptLine` is a value type (`struct`) carrying all metadata for a single recognized speech segment:

| Property | Type | Description |
|---|---|---|
| `text` | `String` | Recognized UTF-8 text |
| `startTime` | `Float` | Offset from audio start in seconds |
| `duration` | `Float` | Segment duration in seconds |
| `lineId` | `UInt64` | Stable line identifier across updates |
| `isComplete` | `Bool` | True when VAD has closed the segment |
| `isUpdated` | `Bool` | True if changed since last poll |
| `isNew` | `Bool` | True if first appearance since last poll |
| `hasTextChanged` | `Bool` | True if text content changed since last poll |
| `hasSpeakerId` | `Bool` | True if speaker diarization has assigned an ID |
| `speakerId` | `UInt64` | Opaque speaker cluster identifier |
| `speakerIndex` | `UInt32` | Ordinal position of speaker in transcript |
| `audioData` | `[Float]?` | Raw PCM samples for this segment, if available |

`Transcript` is a thin wrapper: `struct Transcript { let lines: [TranscriptLine] }`.

---

## Event System

Defined in [swift/Sources/MoonshineVoice/Events.swift]().

All events conform to `TranscriptEvent`:

```swift
public protocol TranscriptEvent {
    var line: TranscriptLine { get }
    var streamHandle: Int32 { get }
}
```

**Title: Event dispatch flow from Stream to listeners**

```mermaid
sequenceDiagram
    participant Caller
    participant Stream
    participant MoonshineAPI
    participant Listeners

    Caller->>Stream: "addAudio([Float], sampleRate:)"
    Stream->>MoonshineAPI: "addAudioToStream(...)"
    Stream->>Stream: "check updateInterval"
    Stream->>MoonshineAPI: "transcribeStream(...)"
    MoonshineAPI-->>Stream: "Transcript"
    Stream->>Stream: "notifyFromTranscript(_:)"
    Stream->>Listeners: "LineStarted (if isNew)"
    Stream->>Listeners: "LineUpdated (if isUpdated && !isNew && !isComplete)"
    Stream->>Listeners: "LineTextChanged (if hasTextChanged)"
    Stream->>Listeners: "LineCompleted (if isComplete && isUpdated)"
```

Sources: [swift/Sources/MoonshineVoice/Stream.swift:157-172]()

| Event Type | Struct | Emitted When |
|---|---|---|
| `LineStarted` | `struct LineStarted` | `line.isNew == true` |
| `LineUpdated` | `struct LineUpdated` | `line.isUpdated && !line.isNew && !line.isComplete` |
| `LineTextChanged` | `struct LineTextChanged` | `line.hasTextChanged == true` |
| `LineCompleted` | `struct LineCompleted` | `line.isComplete && line.isUpdated` |
| `TranscriptError` | `struct TranscriptError` | Error in C API call or listener closure |

`TranscriptEventListener` is a protocol with one method per event type:

```
onLineStarted(_ event: LineStarted)
onLineUpdated(_ event: LineUpdated)
onLineTextChanged(_ event: LineTextChanged)
onLineCompleted(_ event: LineCompleted)
onError(_ event: TranscriptError)
```

---

## Error Handling

Defined in [swift/Sources/MoonshineVoice/Errors.swift]().

All throwing methods in `Transcriber` and `Stream` throw `MoonshineError`:

| Case | C Error Code | Meaning |
|---|---|---|
| `.unknown` | −1 | Unspecified internal error |
| `.invalidHandle` | −2 | Invalid transcriber or stream handle |
| `.invalidArgument` | −3 | Bad parameter passed to C API |
| `.custom(message:code:)` | other | Error string from `moonshine_error_to_string` |

The internal helper `checkError(_ errorCode: Int32)` converts C return codes to thrown Swift errors [swift/Sources/MoonshineVoice/Errors.swift:40-53]().

---

## `TranscriberOption`

Defined in [swift/Sources/MoonshineVoice/MoonshineAPI.swift:263-272](). A plain key-value struct forwarded to `moonshine_load_transcriber_from_files` as a `transcriber_option_t` array. Used for options like `save_input_wav_path` (debugging WAV input capture).

```
TranscriberOption(name: "save_input_wav_path", value: "output")
```

For the full list of recognized option names, see [C API Reference](#7.2).

---

## Related Pages

- [Transcriber and Stream](#5.1) — detailed API reference for `Transcriber` and `Stream`
- [MicTranscriber](#5.2) — `AVAudioEngine`-based microphone capture
- [Swift Package Integration](#5.3) — SPM setup, version pinning, `ModelArch` enum
- [Swift Examples](#11.2) — `BasicTranscription`, `MicTranscription`, iOS app, `OpenNoteTaker`
- [C API Reference](#7.2) — underlying C functions and `transcriber_option_t` fields

---


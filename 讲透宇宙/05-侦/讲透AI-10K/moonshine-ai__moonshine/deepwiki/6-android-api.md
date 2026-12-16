<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 6 Android API · fetched 2026-11-19 -->

# Android API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/java/main/java/ai/moonshine/voice/JNI.java](android/java/main/java/ai/moonshine/voice/JNI.java)
- [android/java/main/java/ai/moonshine/voice/MicTranscriber.java](android/java/main/java/ai/moonshine/voice/MicTranscriber.java)
- [android/java/main/java/ai/moonshine/voice/Transcriber.java](android/java/main/java/ai/moonshine/voice/Transcriber.java)
- [android/moonshine-jni/moonshine-jni.cpp](android/moonshine-jni/moonshine-jni.cpp)
- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/benchmark.cpp](core/benchmark.cpp)
- [core/moonshine-cpp-test.cpp](core/moonshine-cpp-test.cpp)
- [core/moonshine-cpp.h](core/moonshine-cpp.h)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)

</details>



This page documents the `ai.moonshine:moonshine-voice` Android library: its Gradle dependency, Java class structure, JNI bindings layer, model loading patterns, and event-driven usage. For the underlying C API that the JNI layer wraps, see [C API Reference](#7.2). For the equivalent Swift/iOS API, see [Swift API](#5).

---

## Package Overview

The Android library is published to Maven Central under the coordinates:

```
ai.moonshine:moonshine-voice:0.0.49
```

| Property | Value |
|---|---|
| Group ID | `ai.moonshine` |
| Artifact ID | `moonshine-voice` |
| Java namespace | `ai.moonshine.voice` |
| `minSdk` | 35 |
| `compileSdk` | 35 |
| Supported ABI | `arm64-v8a` |
| NDK version | `25.2.9519653` |
| Java compatibility | 11 |

Sources: [build.gradle.kts:8-52]()

---

## Adding the Dependency

In the consuming app's `libs.versions.toml`:

```toml
[versions]
moonshineVoice = "0.0.49"

[libraries]
moonshine-voice = { group = "ai.moonshine", name = "moonshine-voice", version.ref = "moonshineVoice" }
```

In the app module's `build.gradle` (or `build.gradle.kts`):

```kotlin
dependencies {
    implementation(libs.moonshine.voice)
}
```

Sources: [examples/android/Transcriber/gradle/libs.versions.toml:11-22]()

---

## Architecture

The library is structured in three layers.

**Layer Diagram: Android API Stack**

```mermaid
flowchart TD
    App["Android App (Java/Kotlin)"]
    Transcriber["ai.moonshine.voice.Transcriber"]
    MicTranscriber["ai.moonshine.voice.MicTranscriber"]
    JNIClass["ai.moonshine.voice.JNI (native bridge)"]
    NativeLib["libmoonshine-jni.so"]
    CApi["moonshine-c-api.h (C API)"]
    CoreLib["libmoonshine.so (C++ Core)"]

    App --> Transcriber
    App --> MicTranscriber
    MicTranscriber --> Transcriber
    Transcriber --> JNIClass
    JNIClass --> NativeLib
    NativeLib --> CApi
    CApi --> CoreLib
```

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:1-10](), [android/java/main/java/ai/moonshine/voice/JNI.java:1-64](), [android/moonshine-jni/moonshine-jni.cpp:1-15](), [core/CMakeLists.txt:37-42]()

**Class and File Map**

```mermaid
classDiagram
    class Transcriber {
        +loadFromFiles(modelRootDir, modelArch)
        +loadFromMemory(encoderData, decoderData, tokenizerData, modelArch)
        +loadFromAssets(context, path, modelArch)
        +transcribeWithoutStreaming(audioData, sampleRate) Transcript
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +createStream() int
        +freeStream(streamHandle)
        +startStream(streamHandle)
        +stopStream(streamHandle)
        +addAudioToStream(streamHandle, audioData, sampleRate)
        +addListener(Consumer~TranscriptEvent~)
        +removeListener(Consumer~TranscriptEvent~)
        +removeAllListeners()
    }

    class MicTranscriber {
        +onMicPermissionGranted()
        +start()
        +stop()
    }

    class JNI {
        +moonshineLoadTranscriberFromFiles()
        +moonshineLoadTranscriberFromMemory()
        +moonshineFreeTranscriber()
        +moonshineTranscribeWithoutStreaming()
        +moonshineCreateStream()
        +moonshineFreeStream()
        +moonshineStartStream()
        +moonshineStopStream()
        +moonshineAddAudioToStream()
        +moonshineTranscribeStream()
        +ensureLibraryLoaded()
    }

    class Transcript {
        +List~TranscriptLine~ lines
    }

    class TranscriptLine {
        +String text
        +float startTime
        +float duration
        +long id
        +boolean isComplete
        +boolean isUpdated
        +boolean isNew
        +boolean hasTextChanged
        +boolean hasSpeakerId
        +long speakerId
        +int speakerIndex
        +float[] audioData
    }

    class TranscriptEvent {
        <<sealed>>
        +LineStarted
        +LineUpdated
        +LineTextChanged
        +LineCompleted
    }

    class TranscriberOption {
        +String name
        +String value
    }

    MicTranscriber --|> Transcriber
    Transcriber --> JNI : delegates to
    Transcriber --> TranscriptEvent : emits
    TranscriptEvent --> TranscriptLine : contains
    Transcript --> TranscriptLine : contains
```

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:28-216](), [android/java/main/java/ai/moonshine/voice/MicTranscriber.java:14-117](), [android/java/main/java/ai/moonshine/voice/JNI.java:3-64]()

---

## JNI Layer

The native bridge is implemented in `android/moonshine-jni/moonshine-jni.cpp` and loaded as `libmoonshine-jni.so`. `JNI.ensureLibraryLoaded()` calls `System.loadLibrary("moonshine-jni")` on first use.

[android/java/main/java/ai/moonshine/voice/JNI.java:51-63]()

The JNI functions map directly to their C API counterparts:

| Java (`JNI.java`) | JNI export (`moonshine-jni.cpp`) | C API function |
|---|---|---|
| `moonshineLoadTranscriberFromFiles` | `Java_ai_moonshine_voice_JNI_moonshineLoadTranscriberFromFiles` | `moonshine_load_transcriber_from_files` |
| `moonshineLoadTranscriberFromMemory` | `Java_ai_moonshine_voice_JNI_moonshineLoadTranscriberFromMemory` | `moonshine_load_transcriber_from_memory` |
| `moonshineFreeTranscriber` | `Java_ai_moonshine_voice_JNI_moonshineFreeTranscriber` | `moonshine_free_transcriber` |
| `moonshineTranscribeWithoutStreaming` | `Java_ai_moonshine_voice_JNI_moonshineTranscribeWithoutStreaming` | `moonshine_transcribe_without_streaming` |
| `moonshineCreateStream` | `Java_ai_moonshine_voice_JNI_moonshineCreateStream` | `moonshine_create_stream` |
| `moonshineFreeStream` | `Java_ai_moonshine_voice_JNI_moonshineFreeStream` | `moonshine_free_stream` |
| `moonshineStartStream` | `Java_ai_moonshine_voice_JNI_moonshineStartStream` | `moonshine_start_stream` |
| `moonshineStopStream` | `Java_ai_moonshine_voice_JNI_moonshineStopStream` | `moonshine_stop_stream` |
| `moonshineAddAudioToStream` | `Java_ai_moonshine_voice_JNI_moonshineAddAudioToStream` | `moonshine_transcribe_add_audio_to_stream` |
| `moonshineTranscribeStream` | `Java_ai_moonshine_voice_JNI_moonshineTranscribeStream` | `moonshine_transcribe_stream` |

The JNI layer converts `Transcript` and `TranscriptLine` Java objects to and from C `transcript_t` / `transcript_line_t` structs using reflection in `c_transcript_to_jobject` and `c_transcript_from_jobject`.

[android/moonshine-jni/moonshine-jni.cpp:44-167]()

The CMake build conditionally includes the JNI subdirectory only when building for Android:

[core/CMakeLists.txt:37-42]()

Sources: [android/moonshine-jni/moonshine-jni.cpp:1-393](), [android/java/main/java/ai/moonshine/voice/JNI.java:1-64]()

---

## Constants

`JNI.java` exposes constants for model architectures, error codes, and flags:

**Model Architecture Constants**

| Constant | Value | Description |
|---|---|---|
| `MOONSHINE_MODEL_ARCH_TINY` | `0` | Non-streaming tiny model |
| `MOONSHINE_MODEL_ARCH_BASE` | `1` | Non-streaming base model |
| `MOONSHINE_MODEL_ARCH_TINY_STREAMING` | `2` | Streaming tiny model |
| `MOONSHINE_MODEL_ARCH_BASE_STREAMING` | `3` | Streaming base model |
| `MOONSHINE_MODEL_ARCH_SMALL_STREAMING` | `4` | Streaming small model |
| `MOONSHINE_MODEL_ARCH_MEDIUM_STREAMING` | `5` | Streaming medium model |

**Error Codes**

| Constant | Value |
|---|---|
| `MOONSHINE_ERROR_NONE` | `0` |
| `MOONSHINE_ERROR_UNKNOWN` | `-1` |
| `MOONSHINE_ERROR_INVALID_HANDLE` | `-2` |
| `MOONSHINE_ERROR_INVALID_ARGUMENT` | `-3` |

**Flags**

| Constant | Value | Description |
|---|---|---|
| `MOONSHINE_FLAG_FORCE_UPDATE` | `1 << 0` | Force a transcription update even if nothing has changed |

Sources: [android/java/main/java/ai/moonshine/voice/JNI.java:4-16]()

---

## Transcriber Class

`Transcriber` is the primary class for on-device transcription. It holds a native transcriber handle (`transcriberHandle`) and a default stream handle (`defaultStreamHandle`) allocated on first use.

### Loading the Model

Three loading strategies are available:

**From the filesystem** — use when model files are stored in app-internal or external storage:

```java
Transcriber transcriber = new Transcriber();
transcriber.loadFromFiles("/data/data/com.example/files/moonshine/tiny-en",
                          JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);
```

**From Android assets** — use when model files are bundled in the APK `assets/` directory. This reads `encoder_model.ort`, `decoder_model_merged.ort`, and `tokenizer.bin` from the given asset path, then calls `loadFromMemory` internally:

```java
transcriber.loadFromAssets(this, "models/tiny-en",
                           JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);
```

[android/java/main/java/ai/moonshine/voice/Transcriber.java:69-86]()

**From memory** — use when you have already loaded the model bytes yourself:

```java
transcriber.loadFromMemory(encoderBytes, decoderBytes, tokenizerBytes,
                           JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);
```

### Transcriber Options

`TranscriberOption` (name/value pairs) can be passed to the constructor to configure the transcriber. These map to `transcriber_option_t` in the C API.

```java
List<TranscriberOption> opts = new ArrayList<>();
opts.add(new TranscriberOption("some_option", "value"));
Transcriber transcriber = new Transcriber(opts);
```

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:40-55]()

### Non-Streaming Transcription

```java
float[] audio = /* 16kHz PCM float32 samples, range -1.0 to 1.0 */;
Transcript transcript = transcriber.transcribeWithoutStreaming(audio, 16000);
for (TranscriptLine line : transcript.lines) {
    System.out.println(line.text);
}
```

[android/java/main/java/ai/moonshine/voice/Transcriber.java:100-104]()

### Streaming Transcription

The default stream is created lazily. Use `start()` / `stop()` and `addAudio()` to drive it:

```java
transcriber.addListener(event -> {
    if (event instanceof TranscriptEvent.LineCompleted) {
        TranscriptLine line = ((TranscriptEvent.LineCompleted) event).line;
        System.out.println("Completed: " + line.text);
    }
});
transcriber.start();
// ... loop: transcriber.addAudio(audioChunk, 16000);
transcriber.stop();
```

`addAudioToStream` internally calls `moonshineAddAudioToStream` followed by `moonshineTranscribeStream`, then dispatches events through `notifyFromTranscript`.

[android/java/main/java/ai/moonshine/voice/Transcriber.java:141-157]()

### Event Dispatch

`notifyFromTranscript` maps `TranscriptLine` flags to event types:

| Condition | Event emitted |
|---|---|
| `line.isNew == true` | `TranscriptEvent.LineStarted` |
| `line.isUpdated && !isNew && !isComplete` | `TranscriptEvent.LineUpdated` |
| `line.hasTextChanged` | `TranscriptEvent.LineTextChanged` |
| `line.isComplete && isUpdated` | `TranscriptEvent.LineCompleted` (deduplicated by `completedLines` map) |

`LineCompleted` is guarded by a `ReentrantLock` and a `ConcurrentHashMap` (`completedLines`) so that only one event is emitted per line ID even when `stop()` is called from a separate thread.

[android/java/main/java/ai/moonshine/voice/Transcriber.java:159-188]()

### Multiple Streams

Use `createStream()` / `freeStream()` / `startStream()` / `stopStream()` / `addAudioToStream()` directly to manage multiple independent audio streams on a single `Transcriber` instance.

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:106-157]()

---

## MicTranscriber Class

`MicTranscriber` extends `Transcriber` with built-in Android microphone capture via `MicCaptureProcessor` and `AudioRecord`.

### Initialization and Permission Flow

`MicTranscriber` uses two `CompletableFuture` signals — `isLoadedSignal` and `hasMicPermissionSignal` — that must both complete before audio processing begins. This decouples model loading (which may be slow) from the runtime permission request.

**Startup Sequence Diagram**

```mermaid
sequenceDiagram
    participant App
    participant MicTranscriber
    participant CompletableFuture
    participant MicCaptureProcessor
    participant AudioProcessingThread

    App->>MicTranscriber: "new MicTranscriber(activity)"
    App->>MicTranscriber: "loadFromAssets(...)"
    MicTranscriber->>CompletableFuture: "isLoadedSignal.complete()"
    App->>App: "request RECORD_AUDIO permission"
    App->>MicTranscriber: "onMicPermissionGranted()"
    MicTranscriber->>CompletableFuture: "hasMicPermissionSignal.complete()"
    CompletableFuture->>MicTranscriber: "allOf(...).thenRun(startProcessing)"
    MicTranscriber->>MicCaptureProcessor: "start mic capture thread"
    MicTranscriber->>AudioProcessingThread: "start audio processing thread"
    AudioProcessingThread->>MicTranscriber: "createStream() / startStream()"
    loop "audio loop"
        MicCaptureProcessor->>AudioProcessingThread: "consumeAudio()"
        AudioProcessingThread->>MicTranscriber: "addAudioToStream()"
    end
```

[android/java/main/java/ai/moonshine/voice/MicTranscriber.java:23-116]()

### Usage Pattern

```java
MicTranscriber micTranscriber = new MicTranscriber(this);
micTranscriber.addListener(event -> {
    if (event instanceof TranscriptEvent.LineCompleted) {
        runOnUiThread(() -> textView.setText(
            ((TranscriptEvent.LineCompleted) event).line.text));
    }
});
micTranscriber.loadFromAssets(this, "models/tiny-en",
                              JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);

// In your permission result callback:
if (granted) {
    micTranscriber.onMicPermissionGranted();
}
```

### `start()` / `stop()` Behavior

`start()` and `stop()` set an `isRunning` flag. The internal `audioProcessingLoop` thread polls this flag: when `isRunning` transitions from `false` to `true`, it calls `startStream`; when it transitions from `true` to `false`, it calls `stopStream`. This allows the user to pause and resume capture without destroying the stream.

[android/java/main/java/ai/moonshine/voice/MicTranscriber.java:83-116]()

Sources: [android/java/main/java/ai/moonshine/voice/MicTranscriber.java:1-117]()

---

## Data Structures

### `TranscriptLine`

Fields surfaced from the underlying `transcript_line_t` C struct:

| Field | Type | Description |
|---|---|---|
| `text` | `String` | UTF-8 transcription text |
| `startTime` | `float` | Offset from audio start (seconds) |
| `duration` | `float` | Segment duration (seconds) |
| `id` | `long` | Stable line identifier |
| `isComplete` | `boolean` | Line has been finalized |
| `isUpdated` | `boolean` | Line has changed since the last update |
| `isNew` | `boolean` | Line is newly added |
| `hasTextChanged` | `boolean` | Text content changed since last update |
| `hasSpeakerId` | `boolean` | Speaker ID has been assigned |
| `speakerId` | `long` | Speaker identifier |
| `speakerIndex` | `int` | Speaker order in transcript |
| `audioData` | `float[]` | 16kHz PCM audio for this line |

Sources: [android/moonshine-jni/moonshine-jni.cpp:59-103]()

### `Transcript`

Contains a `List<TranscriptLine> lines`.

### `TranscriptEvent`

Sealed event hierarchy. Each subtype wraps a `TranscriptLine` and a `streamHandle`:

- `TranscriptEvent.LineStarted`
- `TranscriptEvent.LineUpdated`
- `TranscriptEvent.LineTextChanged`
- `TranscriptEvent.LineCompleted`

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:159-188]()

---

## Build System Integration

The CMake build is driven from `core/CMakeLists.txt`. When the `ANDROID` CMake variable is set (i.e., the Android NDK is building), the `android/moonshine-jni` subdirectory is included, which compiles `moonshine-jni.cpp` into `libmoonshine-jni.so`. The shared `libmoonshine.so` is built from the same sources as all other platforms.

[core/CMakeLists.txt:37-42]()

The `build.gradle.kts` at the project root references `core/CMakeLists.txt` as the external native build path and restricts the ABI filter to `arm64-v8a`.

[build.gradle.kts:46-51]()

Sources: [build.gradle.kts:1-52](), [core/CMakeLists.txt:37-42]()

---


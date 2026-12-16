<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 7 Audio Subsystem Deep Dive · fetched 2026-11-26 -->

# Audio Subsystem Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep](iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep)
- [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift](iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift)
- [iOS/LeapAudioDemo/Makefile](iOS/LeapAudioDemo/Makefile)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)

</details>



The audio subsystem provides a unified pipeline for real-time voice interaction with Liquid Foundation Models (LFMs). This system handles the transition from physical sound waves to digital PCM samples, through the LeapSDK inference engine, and back to audible sound via system speakers.

Both Android and iOS implementations follow a symmetrical architecture to ensure consistent behavior for features like 16 kHz recording, 24 kHz streaming playback, and automatic audio focus management.

### High-Level Audio Pipeline

The following diagram illustrates the lifecycle of an audio interaction, bridging the user's voice to the underlying code entities.

**Audio Lifecycle: User to Model to Speaker**

```mermaid
graph TD
    subgraph "Capture Phase (Natural Language Space)"
        "User Voice" --> Mic["Microphone"]
    end

    subgraph "Recording Subsystem (Code Entity Space)"
        Mic --> AR["AudioRecorder"]
        AR --> PS["PCM Float Samples (16kHz)"]
        PS --> CMC["ChatMessageContent.fromFloatSamples"]
    end

    subgraph "Inference Subsystem (LeapSDK)"
        CMC --> CV["Conversation.generateResponse"]
        CV --> MR["MessageResponse.audioSample"]
    end

    subgraph "Playback Subsystem (Code Entity Space)"
        MR --> AP["AudioPlayer / AudioPlaybackManager"]
        AP --> AT["AudioTrack / AVQueuePlayer"]
        AT --> SPK["Speaker"]
    end

    subgraph "Feedback (Natural Language Space)"
        SPK --> "AI Voice"
    end
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:17-21](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:137-139](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:135-136](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:198-200]()

---

## Audio Recording

The recording layer is responsible for capturing high-fidelity audio while maintaining low latency and memory safety. Both platforms standardize on **16 kHz Mono PCM Float** format, which is the native input requirement for the `LFM2.5-Audio-1.5B` model [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:39-39]().

### Platform Implementation
- **Android**: Uses the `AudioRecord` class with `ENCODING_PCM_FLOAT`. It implements a 60-second safety cutoff (`MAX_RECORDING_SECONDS`) to prevent Out-Of-Memory (OOM) errors during long sessions [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:31-34]().
- **iOS**: Leverages `AVFoundation` for capture. The `AudioRecorder` class manages the session lifecycle and returns a structured `AudioCapture` object containing the samples and sample rate [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:103-107]().

For details, see [Audio Recording](#7.1).

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:22-36](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:99-117]()

---

## Audio Playback and Streaming

The playback system is designed for "streaming-first" interactions. Instead of waiting for the entire response to be generated, the SDK emits chunks of audio samples that are immediately queued for playback.

### Key Components
- **Streaming Mode**: Uses a producer-consumer pattern. On Android, this is managed via a `Channel<FloatArray>` with a capacity of 200 (`AUDIO_QUEUE_CAPACITY`) to provide backpressure and prevent OOM if the model generates audio faster than the hardware can play it [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:50-56]().
- **Audio Focus**: Both platforms implement strict focus management. On Android, the `AudioManager.OnAudioFocusChangeListener` stops playback if another app (like a phone call) requests the audio focus [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:70-86]().
- **One-Shot Playback**: Used for re-playing history items. On Android, this is handled by `AudioPlayer` via `AudioTrack`, while iOS uses `AudioPlaybackManager` for data-based playback [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:34-40](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:125-127]().

For details, see [Audio Playback and Streaming](#7.2).

**Streaming Playback Logic Flow**

```mermaid
sequenceDiagram
    participant SDK as LeapSDK (Conversation)
    participant VM as ViewModel / Store
    participant Q as Audio Queue (Channel/AVQueue)
    participant HW as Hardware (AudioTrack/AVAudioEngine)

    SDK->>VM: MessageResponse.audioSample(samples, 24kHz)
    VM->>Q: writeStream(samples) / enqueue(samples)
    Note over Q: Buffer Capacity Check
    Q->>HW: write(buffer)
    HW-->>VM: onStreamingCompleted()
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:119-126](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:163-165](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:198-200]()

---

## Cross-Platform Technical Comparison

| Feature | Android Implementation | iOS Implementation |
| :--- | :--- | :--- |
| **Recording API** | `AudioRecord` [AudioRecorder.kt:23]() | `AVFoundation` [AudioDemoStore.swift:34]() |
| **Playback API** | `AudioTrack` [AudioPlayer.kt:8]() | `AVFoundation` / `AudioPlaybackManager` [AudioDemoStore.swift:33]() |
| **Audio Format** | PCM Float 16kHz [AudioRecorder.kt:31]() | PCM Float 16kHz [AudioDemoStore.swift:135]() |
| **Streaming Buffer** | `Channel<FloatArray>` (200) [AudioPlayer.kt:55]() | `AVQueuePlayer` / Enqueue [AudioDemoStore.swift:199]() |
| **Focus Handling** | `AudioFocusRequest` [AudioPlayer.kt:94]() | `AVAudioSession` [AudioDemoStore.swift:40]() |

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:31-33](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:55-56](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:33-40]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 5 Text-to-Speech · fetched 2026-11-19 -->

# Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackStatus.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackStatus.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/InputStreamPlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/InputStreamPlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt)

</details>



The Text-to-Speech (TTS) system in the Translation Plugin enables users to listen to the pronunciation of translated text. The system integrates multiple TTS engines, manages audio playback via a streaming pipeline, and provides a unified interface for TTS functionality across the plugin.

## Architecture Overview

The TTS system is built around a central service, `TextToSpeech`, which acts as an orchestrator. It manages the lifecycle of `PlaybackController` instances and selects the appropriate engine based on user settings.

### TTS System Components

```mermaid
classDiagram
    class "TextToSpeech" {
        <<Service>>
        -Settings settings
        -PlaybackController currentPlaying
        +speak(Project, String, Lang, Boolean) PlaybackController
        +isSupportLanguage(Lang) Boolean
        +stop()
    }
    
    class "TTSEngine" {
        <<enum>>
        +EDGE
        +GOOGLE
        +OPENAI
    }
    
    class "PlaybackController" {
        <<interface>>
        +statusBinding: Observable~PlaybackStatus~
        +isPlaying: Boolean
        +isCompleted: Boolean
        +start()
        +stop()
    }
    
    class "AudioPlayer" {
        -PlaybackSource playbackSource
        -PlayWorker playWorker
        +start()
        +stop()
    }
    
    class "TTSButton" {
        -PlaybackController ttsController
        -dataSource: () -> Pair~String, Lang~
        +toggle()
    }
    
    TextToSpeech --> TTSEngine : uses
    TextToSpeech --> PlaybackController : manages
    AudioPlayer ..|> PlaybackController : implements
    TTSButton --> TextToSpeech : invokes
    TTSButton --> PlaybackController : monitors
```

Sources: 
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt:18-92]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt:6-25]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:20-40]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:23-40]()

## Audio Playback Infrastructure

The plugin implements a robust audio pipeline to handle various audio sources (network streams, files, memory buffers).

### Playback Pipeline

1.  **AudioPlayer**: A disposable controller that manages a `PlayWorker` thread to read from a `PlaybackSource` and write to a Java `SourceDataLine` [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:96-141]().
2.  **PlaybackSource**: An abstraction for audio data. The `PushablePlaybackSource` allows data to be pushed into a buffer while simultaneously being read by the player [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:18-51]().
3.  **Decoding**: The system includes utilities to decode various streams into PCM format suitable for the Java Sound API [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt:10-35]().

### Source Types
- **DefaultPlaybackSource**: Uses a `PlaybackLoader` to fetch data in chunks [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt:9-11]().
- **FilePlaybackSource**: Plays audio directly from local files [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt:12-18]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:122-139]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:96-122]()

## Supported Engines

The plugin supports three primary TTS engines via the `TTSEngine` enum [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt:59-63]():

### Google TTS
The `GoogleTTSPlayer` fetches audio from Google's translation API. It splits long text into segments of 200 characters to ensure consistent synthesis [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt:82-86](). It requires a `tk` (token) for request authentication [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt:119-159]().

### Microsoft Edge TTS
A high-quality streaming engine. For implementation details involving WebSockets and voice management, see the child page.

### OpenAI TTS
Supports high-fidelity models like `tts-1` and `tts-1-hd`. It allows customization of voices (e.g., Alloy, Echo) and playback speed.

For deep technical details on these implementations, see [TTS Engines](#5.1).

## TTS Button UI Component

The `TTSButton` is a `LinkLabel` that provides the user interface for triggering speech. It manages its own state by observing the `PlaybackController` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:75-93]().

- **States**: It switches icons between `SoundIcon.PASSIVE`, `AnimatedIcon.Default` (loading), and `SoundIcon` (playing) [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:71-91]().
- **Integration**: It uses a `dataSource` provider to dynamically fetch the text and language to be spoken at the moment of the click [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:42-44]().

## Observable Status Tracking

Playback status is managed using a custom `Observable` pattern, ensuring thread-safe UI updates on the Event Dispatch Thread (EDT).

```mermaid
flowchart LR
    subgraph "Logic Space"
        AP["AudioPlayer"]
        PV["ObservableValue<PlaybackStatus>"]
    end
    
    subgraph "UI Space"
        TB["TTSButton"]
        EOL["EDTObservableListener"]
    end
    
    AP -- "updates" --> PV
    PV -- "notifies" --> EOL
    EOL -- "triggers" --> TB
    TB -- "updates Icon" --> TB
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt:128-142]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt:191-200]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:77-92]()

## Child Pages
- [TTS Engines](#5.1) — Detailed documentation on engine-specific synthesis (Google, Edge, OpenAI) and the low-level audio streaming pipeline.

---


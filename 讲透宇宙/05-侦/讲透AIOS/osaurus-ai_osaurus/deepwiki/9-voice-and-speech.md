<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 9 Voice and Speech · fetched 2026-11-16 -->

# Voice and Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/osaurus/OrbShader.metal](App/osaurus/OrbShader.metal)
- [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift](Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift)
- [Packages/OsaurusCore/Models/Voice/TranscriptionConfiguration.swift](Packages/OsaurusCore/Models/Voice/TranscriptionConfiguration.swift)
- [Packages/OsaurusCore/Services/Chat/AgentNameDetector.swift](Packages/OsaurusCore/Services/Chat/AgentNameDetector.swift)
- [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift](Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift)
- [Packages/OsaurusCore/Services/Voice/TranscriptionOverlayWindowService.swift](Packages/OsaurusCore/Services/Voice/TranscriptionOverlayWindowService.swift)
- [Packages/OsaurusCore/Services/Voice/VADService.swift](Packages/OsaurusCore/Services/Voice/VADService.swift)
- [Packages/OsaurusCore/Views/Chat/AgentInlineBlocks.swift](Packages/OsaurusCore/Views/Chat/AgentInlineBlocks.swift)
- [Packages/OsaurusCore/Views/Common/SimpleComponents.swift](Packages/OsaurusCore/Views/Common/SimpleComponents.swift)
- [Packages/OsaurusCore/Views/Model/ModelCacheInspectorView.swift](Packages/OsaurusCore/Views/Model/ModelCacheInspectorView.swift)
- [Packages/OsaurusCore/Views/Settings/StatusPanelView.swift](Packages/OsaurusCore/Views/Settings/StatusPanelView.swift)
- [Packages/OsaurusCore/Views/Voice/TranscriptionOverlayView.swift](Packages/OsaurusCore/Views/Voice/TranscriptionOverlayView.swift)
- [Packages/OsaurusCore/Views/Voice/VoiceComponents.swift](Packages/OsaurusCore/Views/Voice/VoiceComponents.swift)
- [Packages/OsaurusCore/Views/Voice/VoiceInputOverlay.swift](Packages/OsaurusCore/Views/Voice/VoiceInputOverlay.swift)

</details>



This wiki page provides a high-level overview of Osaurus's speech capabilities: on-device transcription via WhisperKit/FluidAudio, VAD wake-word mode, global Transcription Mode, and text-to-speech output.

- For details on the `WhisperKitService` transcription pipeline, audio device management, and `SystemAudioCaptureManager`, see [WhisperKit Integration](#9.1).
- For details on `VADService`, `TranscriptionModeService`, and their configuration UIs, see [VAD Mode and Transcription Mode](#9.2).
- For details on `TTSService`, `TTSConfiguration`, markdown stripping, and text chunking for speech, see [Text to Speech](#9.3).

---

## Voice Modes

Osaurus provides three distinct voice input modes, all backed by on-device transcription engines:

| Mode | Description | Entry Point |
|---|---|---|
| **Voice Input in Chat** | Microphone button in the chat input area; real-time streaming transcription into the message field. | `FloatingInputCard` → `SpeechService` [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:41-44]() |
| **VAD Mode** | Always-on background listening; detects agent names or a custom wake phrase and opens the chat overlay. | `VADService` → `SpeechService` [Packages/OsaurusCore/Services/Voice/VADService.swift:57-58]() |
| **Transcription Mode** | Global hotkey; transcribed text is typed into whatever text field is focused in any macOS application. | `TranscriptionModeService` → `KeyboardSimulationService` [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:41-44]() |

All three modes call `SpeechService.shared` for transcription and read shared `SpeechConfiguration` settings for sensitivity and audio source [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:68-84]().

Sources: [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:41-44](), [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:68-84](), [Packages/OsaurusCore/Services/Voice/VADService.swift:57-58]()

---

## Architecture Overview

**Voice Input Component Map**

```mermaid
graph TD
    subgraph UI["User Interface"]
        VV["VoiceView\n(Management UI)"]
        TMST["TranscriptionModeSettingsTab\n(Hotkey + Accessibility)"]
        VADST["VADModeSettingsTab\n(Wake-word Config)"]
        VIO["VoiceInputOverlay\n(Chat UI)"]
        TOV["TranscriptionOverlayView\n(Global Dictation UI)"]
    end

    subgraph Services["Core Services"]
        SS["SpeechService\n(@MainActor singleton)"]
        SMM["SpeechModelManager\n(Model Selection)"]
        TMS["TranscriptionModeService\n(Hotkey Lifecycle)"]
        VADS["VADService\n(Background VAD)"]
        TCS["TranscriptionCleanupService\n(LLM Post-processing)"]
        TTSS["TTSService\n(PocketTTS Text-to-Speech)"]
        TOWS["TranscriptionOverlayWindowService\n(Manages Global Dictation UI)"]
    end

    subgraph Hardware["OS & Hardware"]
        KSS["KeyboardSimulationService\n(Accessibility API)"]
        THKM["TranscriptionHotKeyManager\n(Global Hotkeys)"]
        WK["WhisperKit / FluidAudio\n(On-device ML)"]
        AVE["AVAudioEngine\n(Audio Playback)"]
    end

    VV --> TMST
    VV --> VADST
    
    TMS --> SS
    TMS --> KSS
    TMS --> THKM
    TMS --> TCS
    TMS --> TOWS
    
    VADS --> SS
    SS --> WK
    SS --> SMM
    
    VIO --> SS
    
    TOWS --> TOV
    
    TTSS --> AVE
```

Sources: [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:41-44](), [Packages/OsaurusCore/Views/Voice/TranscriptionModeSettingsTab.swift:14-19](), [Packages/OsaurusCore/Managers/SpeechService.swift:133-135](), [Packages/OsaurusCore/Managers/TTSService.swift:171-172](), [Packages/OsaurusCore/Services/Voice/TranscriptionOverlayWindowService.swift:15-19]()

---

## Key Components

| Class / Type | File | Role |
|---|---|---|
| `SpeechService` | `Managers/SpeechService.swift` | Core singleton; manages model loading and streaming transcription sessions via `FluidAudio` [Packages/OsaurusCore/Managers/SpeechService.swift:133-135](). |
| `SpeechModelManager` | `Managers/Model/SpeechModelManager.swift` | Manages available ASR models (e.g., Parakeet v2/v3) and legacy Whisper migrations. |
| `TranscriptionModeService` | `Services/Voice/TranscriptionModeService.swift` | Orchestrates global dictation, hotkey handling, and overlay UI [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:25-44](). |
| `TranscriptionCleanupService` | `Services/Voice/TranscriptionCleanupService.swift` | Uses local LLMs to remove filler words ("um", "ah") and fix punctuation. |
| `VADService` | `Services/Voice/VADService.swift` | Always-on background transcription; wake-word matching for agents [Packages/OsaurusCore/Services/Voice/VADService.swift:43-44](). |
| `TTSService` | `Managers/TTSService.swift` | Manages PocketTTS (FluidAudio) for reading AI replies aloud [Packages/OsaurusCore/Managers/TTSService.swift:171-173](). |
| `SpeechConfiguration` | `Models/Voice/SpeechConfiguration.swift` | Codable settings for ASR models, VAD sensitivity, and pause durations [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](). |
| `TranscriptionConfiguration` | `Models/Voice/TranscriptionConfiguration.swift` | Persistence for global transcription hotkeys and enabled state. |
| `VoiceInputOverlay` | `Views/Voice/VoiceInputOverlay.swift` | Floating UI in chat showing waveforms and live transcription. |
| `TranscriptionOverlayWindowService` | `Services/Voice/TranscriptionOverlayWindowService.swift` | Manages the `NSPanel` for the global Transcription Mode overlay [Packages/OsaurusCore/Services/Voice/TranscriptionOverlayWindowService.swift:15-19](). |

Sources: [Packages/OsaurusCore/Managers/SpeechService.swift:133-135](), [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:25-44](), [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](), [Packages/OsaurusCore/Services/Voice/VADService.swift:43-44](), [Packages/OsaurusCore/Managers/TTSService.swift:171-173](), [Packages/OsaurusCore/Services/Voice/TranscriptionOverlayWindowService.swift:15-19]()

---

## Transcription Cleanup Pipeline

When using **Transcription Mode**, the raw text is often processed by an LLM to ensure high-quality output in external applications. This is controlled by the `postProcessTranscription` setting [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:173-175]().

**Cleanup Lifecycle**

```mermaid
sequenceDiagram
    participant TMS as TranscriptionModeService
    participant SS as SpeechService
    participant TCS as TranscriptionCleanupService
    participant LLM as CoreModelService / MLX
    participant KSS as KeyboardSimulationService

    TMS->>SS: stopStreamingTranscription()
    SS-->>TMS: rawText
    TMS->>TCS: clean(rawText)
    TCS->>LLM: generate(systemPrompt: "Clean up transcripts...")
    LLM-->>TCS: cleanedText
    TCS-->>TMS: cleanedText
    TMS->>KSS: pasteText(cleanedText)
```

Sources: [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:147-155](), [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:173-175](), [Packages/OsaurusCore/Services/Voice/TranscriptionCleanupService.swift:66-73]()

---

## Text-to-Speech (TTS)

Osaurus includes an on-device TTS engine powered by **PocketTTS (FluidAudio)**. It streams audio frames into an `AVAudioEngine` pipeline for real-time playback. For details on configuration, chunking, and engine rebuilding, see [Text to Speech](#9.3).

Sources: [Packages/OsaurusCore/Managers/TTSService.swift:5-13]()

---

## Configuration

### SpeechConfiguration
Shared settings that drive both chat voice input and background modes.

| Field | Type | Description |
|---|---|---|
| `modelVersion` | `SpeechModelVersion` | `.v2` (English) or `.v3` (Multilingual) [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](). |
| `sensitivity` | `VoiceSensitivity` | VAD thresholds (`low`, `medium`, `high`) [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](). |
| `transcriptionStopMode`| `TranscriptionStopMode`| `.automatic` (silence detection) or `.manual` [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](). |
| `pauseDuration` | `Double` | Seconds of silence before auto-send (default 1.5s) [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](). |
| `silenceTimeoutSeconds`| `Double` | Idle timeout before closing voice input (default 30s) [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](). |

Sources: [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:55-84](), [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:147-161]()

---

## Setup Requirements

Before voice features can be used, the system verifies several dependencies:

1. **Microphone Permission**: Verified via `speechService.microphonePermissionGranted` [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:107-111]().
2. **Model Availability**: At least one model must be downloaded via `SpeechModelManager` [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:112-117]().
3. **Accessibility Permission**: Required specifically for **Transcription Mode** to simulate typing (`KeyboardSimulationService.hasAccessibilityPermission`) [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:107-111]().
4. **Screen Recording**: Required if the input source is set to `systemAudio` [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:62-64]().

Sources: [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:107-111](), [Packages/OsaurusCore/Services/Voice/TranscriptionModeService.swift:112-117](), [Packages/OsaurusCore/Models/Voice/SpeechConfiguration.swift:62-64]()

---

## UI Components

### Voice Components
Shared visualizations used across all voice overlays:
- **`WaveformView`**: Provides animated audio levels in `.bars`, `.wave`, `.circular`, or `.minimal` styles [Packages/OsaurusCore/Views/Voice/VoiceComponents.swift:24-67]().
- **Timeline Rendering**: Waveforms use `TimelineView` at 30fps to balance visual fluidity with CPU efficiency [Packages/OsaurusCore/Views/Voice/VoiceComponents.swift:122-130]().

### Overlays
- **`VoiceInputOverlay`**: Appears above the chat input. It handles the "Auto-send" countdown and shows the live transcription text [Packages/OsaurusCore/Views/Voice/VoiceInputOverlay.swift:20-54]().
- **`TranscriptionOverlayView`**: A non-activating floating panel that stays on top of other apps during dictation [Packages/OsaurusCore/Services/Voice/TranscriptionOverlayWindowService.swift:15-19]().

Sources: [Packages/OsaurusCore/Views/Voice/VoiceComponents.swift:14-19](), [Packages/OsaurusCore/Views/Voice/VoiceInputOverlay.swift:113-130](), [Packages/OsaurusCore/Services/Voice/TranscriptionOverlayWindowService.swift:15-19]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Voice Activity Detection · fetched 2026-11-19 -->

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/analyze-io-traces/SKILL.md](.agents/skills/analyze-io-traces/SKILL.md)
- [apps/stage-pocket/src/components/DataGui/DualEndRange.vue](apps/stage-pocket/src/components/DataGui/DualEndRange.vue)
- [apps/stage-tamagotchi/src/renderer/widgets/map/components/Map.vue](apps/stage-tamagotchi/src/renderer/widgets/map/components/Map.vue)
- [apps/stage-tamagotchi/src/renderer/widgets/map/index.ts](apps/stage-tamagotchi/src/renderer/widgets/map/index.ts)
- [apps/stage-web/src/components/DataGui/DualEndRange.vue](apps/stage-web/src/components/DataGui/DualEndRange.vue)
- [apps/stage-web/src/workers/vad/index.ts](apps/stage-web/src/workers/vad/index.ts)
- [apps/stage-web/src/workers/vad/manager.ts](apps/stage-web/src/workers/vad/manager.ts)
- [apps/stage-web/src/workers/vad/process.worklet.ts](apps/stage-web/src/workers/vad/process.worklet.ts)
- [apps/stage-web/src/workers/vad/vad.ts](apps/stage-web/src/workers/vad/vad.ts)
- [packages/stage-ui/src/components/gadgets/time-series-chart.vue](packages/stage-ui/src/components/gadgets/time-series-chart.vue)
- [packages/stage-ui/src/composables/speech-output-trace.test.ts](packages/stage-ui/src/composables/speech-output-trace.test.ts)
- [packages/stage-ui/src/composables/speech-output-trace.ts](packages/stage-ui/src/composables/speech-output-trace.ts)
- [packages/stage-ui/src/composables/voice-end-judge.ts](packages/stage-ui/src/composables/voice-end-judge.ts)
- [packages/stage-ui/src/composables/voice-input-trace.test.ts](packages/stage-ui/src/composables/voice-input-trace.test.ts)
- [packages/stage-ui/src/composables/voice-input-trace.ts](packages/stage-ui/src/composables/voice-input-trace.ts)
- [packages/stage-ui/src/composables/voice-rephrase.ts](packages/stage-ui/src/composables/voice-rephrase.ts)
- [packages/stage-ui/src/libs/audio/vad.ts](packages/stage-ui/src/libs/audio/vad.ts)
- [packages/stage-ui/src/libs/voice/speaker-evidence-plugin.ts](packages/stage-ui/src/libs/voice/speaker-evidence-plugin.ts)
- [packages/stage-ui/src/libs/voice/voice-activity-plugin.ts](packages/stage-ui/src/libs/voice/voice-activity-plugin.ts)
- [packages/stage-ui/src/libs/voice/voice-rephrase-plugin.ts](packages/stage-ui/src/libs/voice/voice-rephrase-plugin.ts)
- [packages/stage-ui/src/services/speech/bus.ts](packages/stage-ui/src/services/speech/bus.ts)
- [packages/stage-ui/src/stores/ai/models/vad.test.ts](packages/stage-ui/src/stores/ai/models/vad.test.ts)
- [packages/stage-ui/src/stores/ai/models/vad.ts](packages/stage-ui/src/stores/ai/models/vad.ts)
- [packages/stage-ui/src/stores/voice.ts](packages/stage-ui/src/stores/voice.ts)
- [packages/stage-ui/src/stores/wake-word-detection.ts](packages/stage-ui/src/stores/wake-word-detection.ts)
- [server/apps/api/src/routes/audio-transcription-stream/session.ts](server/apps/api/src/routes/audio-transcription-stream/session.ts)

</details>



Voice Activity Detection (VAD) is a core subsystem within AIRI's audio pipeline responsible for detecting speech boundaries from live microphone inputs. It triggers recording and downstream speech recognition pipelines, minimizing false triggers and enabling fluid voice interactions.

AIRI implements VAD by combining `@ricky0123/vad-web` processing patterns—running via an `AudioWorklet`—with the Silero VAD ONNX Runtime (ORT) model for high-precision inference. This subsystem integrates closely with Vue stores, composables, and OpenTelemetry tracing sinks (`packages/stage-ui/src/stores/ai/models/vad.ts`).

Sources:
- `[packages/stage-ui/src/stores/ai/models/vad.ts:1-204]()`

---

## Architecture Overview

The VAD architecture spans raw audio stream acquisition, worker-based neural inference execution via `SileroVad` and `VAD` implementations, state orchestration via `createVADStates()`, and reactive integration through `useVAD()`.

### Component Architecture and Code Mapping

```mermaid
graph TD
    subgraph AudioCaptureLayer["Audio Capture Layer"]
        MediaStream["MediaStream"]
        AudioContext["AudioContext"]
    end

    subgraph VADProcessingLayer["VAD Processing Layer"]
        createVADStates["createVADStates()"]
        SileroVad["SileroVad"]
        VAD["VAD class apps/stage-web/src/workers/vad/vad.ts"]
        createVAD["createVAD()"]
    end

    subgraph ApplicationLayer["Application Layer"]
        useVAD["useVAD()"]
        resolveVADConfig["resolveVADConfig()"]
        VoiceStore["useVoiceStore()"]
        HearingPipeline["useHearingStore()"]
    end

    MediaStream --> AudioContext
    AudioContext --> createVADStates
    createVADStates --> createVAD
    createVAD --> VAD
    VAD --> SileroVad
    createVAD -- "speech events" --> createVADStates
    createVADStates --> useVAD
    resolveVADConfig --> useVAD

    useVAD -- "onSpeechStart" --> VoiceStore
    useVAD -- "onSpeechEnd" --> VoiceStore
    useVAD -- "onSpeechReady" --> HearingPipeline
```

- **AudioCaptureLayer:** Captures raw microphone input via standard Web APIs (`MediaStream`).
- **VADProcessingLayer:** Manages a dedicated 16kHz `AudioContext` and offloads inference to background worker routines using `createVAD()` and `createVADStates()` (`packages/stage-ui/src/libs/audio/vad.ts`).
- **ApplicationLayer:** Exposes reactive composables like `useVAD()` (`[packages/stage-ui/src/stores/ai/models/vad.ts:51-204]()`) and configuration resolution via `resolveVADConfig()` (`[packages/stage-ui/src/stores/ai/models/vad.ts:34-49]()`).

Sources:
- `[packages/stage-ui/src/stores/ai/models/vad.ts:34-204]()`
- `[packages/stage-ui/src/libs/audio/vad.ts:63-177]()`

---

## Implementation Details

### VAD Configuration

Thresholds and time boundaries are normalized using `resolveVADConfig()` (`[packages/stage-ui/src/stores/ai/models/vad.ts:34-49]()`):

| Parameter | Default Value | Description | Code Symbol |
| :--- | :--- | :--- | :--- |
| `speechThreshold` | `0.52` | Probability threshold for classifying frame as speech | `resolvedThreshold` (`[packages/stage-ui/src/stores/ai/models/vad.ts:40-43]()`) |
| `exitThreshold` | `0.156` | Threshold for exiting speech state (`speechThreshold * 0.3`) | `exitThreshold` (`[packages/stage-ui/src/stores/ai/models/vad.ts:44]()`) |
| `minSilenceDurationMs` | `1200` | Minimum silence length (ms) to declare end of speech | `minSilenceDurationMs` (`[packages/stage-ui/src/stores/ai/models/vad.ts:45]()`) |
| `speechPadMs` | `360` | Padding duration (ms) added around detected speech segments | `speechPadMs` (`[packages/stage-ui/src/stores/ai/models/vad.ts:46]()`) |
| `minSpeechDurationMs` | `300` | Minimum speech duration (ms) to be considered valid | `minSpeechDurationMs` (`[packages/stage-ui/src/stores/ai/models/vad.ts:47]()`) |

Sources:
- `[packages/stage-ui/src/stores/ai/models/vad.ts:34-49]()`

---

### Worker-Based Silero VAD Inference

To maintain high UI frame rates, neural inference execution is isolated:
- **Audio Windows:** Requires mono PCM chunks processed at a 16 kHz sampling rate (`[packages/stage-ui/src/libs/audio/vad.ts:71-74]`).
- **Worker Execution:** Orchestrated by `createVAD()` which instantiates event handlers for speech boundary detection (`speech-start`, `speech-end`, `speech-cancel`, `speech-ready`) (`[packages/stage-ui/src/stores/ai/models/vad.ts:116-146]()`).
- **State Management:** The audio manager created via `createVADStates()` initializes an independent `AudioContext` with `latencyHint: 'interactive'` (`[packages/stage-ui/src/libs/audio/vad.ts:77-102]()`).

Sources:
- `[packages/stage-ui/src/stores/ai/models/vad.ts:108-192]()`
- `[packages/stage-ui/src/libs/audio/vad.ts:63-102]()`

---

### VAD Lifecycle via `useVAD`

The `useVAD` composable manages initialization, worker lifecycles, and event bindings (`[packages/stage-ui/src/stores/ai/models/vad.ts:51-204]()`):
- **Initialization (`init`):** Ensures single-flight initialization promises and guards against race conditions across generations (`[packages/stage-ui/src/stores/ai/models/vad.ts:89-114]()`).
- **Tracing Integration:** Automatically starts and finishes OpenTelemetry trace spans (`VoiceNames.SpeechSegment`) upon speech start and completion (`[packages/stage-ui/src/stores/ai/models/vad.ts:116-146]()`).

Sources:
- `[packages/stage-ui/src/stores/ai/models/vad.ts:51-204]()`

---

## Voice Input Lifecycle and Event Sequence

The interaction between `useVAD`, audio recording, and the hearing pipeline follows a strict event sequence bridging natural language states to concrete code entities.

### Voice Input Sequence and Code Mapping

```mermaid
sequenceDiagram
    participant UI as "SettingsUiComponent index.vue"
    participant AudioDevice as "useSettingsAudioDevice() store"
    participant VAD as "useVAD() vad.ts"
    participant Recorder as "createVADStates() vad.ts"
    participant Hearing as "useHearingStore() hearing.ts"

    UI->>AudioDevice: "enableMicrophone()"
    AudioDevice->>VAD: "init() & start(stream)"
    VAD->>Recorder: "onSpeechStart() event"
    VAD->>Recorder: "onSpeechEnd() event"
    Recorder->>Hearing: "onStopRecord(recording)"
    VAD->>Recorder: "onSpeechCancel() event"
    UI->>AudioDevice: "disableMicrophone()"
    AudioDevice->>VAD: "dispose()"
```

Sources:
- `[packages/stage-ui/src/stores/ai/models/vad.ts:116-146]()`
- `[packages/stage-ui/src/libs/audio/vad.ts:118-176]()`

---

## Visualization and Monitoring

`useVAD()` exposes reactive refs including `isSpeech`, `isSpeechProb`, and an array `isSpeechHistory` (capped at `maxIsSpeechHistory = 50`) which tracks probability distributions for real-time gadget renderers like `TimeSeriesChart` (`[packages/stage-ui/src/stores/ai/models/vad.ts:61-68, 148-158]()`).

Sources:
- `[packages/stage-ui/src/stores/ai/models/vad.ts:61-68, 148-158]()`

---


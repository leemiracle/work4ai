<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Speech Recognition Pipeline · fetched 2026-11-19 -->

# Speech Recognition Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi-kirie/src-web/src/renderer/pages/index.vue](apps/stage-tamagotchi-kirie/src-web/src/renderer/pages/index.vue)
- [apps/stage-tamagotchi/src/main/services/electron/model-asset-storage.test.ts](apps/stage-tamagotchi/src/main/services/electron/model-asset-storage.test.ts)
- [apps/stage-tamagotchi/src/main/services/electron/model-asset-storage.ts](apps/stage-tamagotchi/src/main/services/electron/model-asset-storage.ts)
- [apps/stage-tamagotchi/src/main/services/electron/sherpaw-model-assets.ts](apps/stage-tamagotchi/src/main/services/electron/sherpaw-model-assets.ts)
- [apps/stage-tamagotchi/src/renderer/components/inlay/voice-inlay.browser.test.ts](apps/stage-tamagotchi/src/renderer/components/inlay/voice-inlay.browser.test.ts)
- [apps/stage-tamagotchi/src/renderer/components/inlay/voice-inlay.vue](apps/stage-tamagotchi/src/renderer/components/inlay/voice-inlay.vue)
- [apps/stage-tamagotchi/src/renderer/components/stage-islands/resource-status-island/index.vue](apps/stage-tamagotchi/src/renderer/components/stage-islands/resource-status-island/index.vue)
- [apps/stage-tamagotchi/src/renderer/composables/window-backdrop.browser.test.ts](apps/stage-tamagotchi/src/renderer/composables/window-backdrop.browser.test.ts)
- [apps/stage-tamagotchi/src/renderer/composables/window-backdrop.ts](apps/stage-tamagotchi/src/renderer/composables/window-backdrop.ts)
- [apps/stage-tamagotchi/src/renderer/pages/chat-page-shell.vue](apps/stage-tamagotchi/src/renderer/pages/chat-page-shell.vue)
- [docs/ai/adr/2026-09-22-sherpaw-model-assets.md](docs/ai/adr/2026-09-22-sherpaw-model-assets.md)
- [docs/ai/adr/2026-10-29-backdrop-surfaces.md](docs/ai/adr/2026-10-29-backdrop-surfaces.md)
- [packages/stage-pages/src/pages/settings/modules/hearing/voiceprint.browser.test.ts](packages/stage-pages/src/pages/settings/modules/hearing/voiceprint.browser.test.ts)
- [packages/stage-pages/src/pages/settings/modules/hearing/voiceprint.vue](packages/stage-pages/src/pages/settings/modules/hearing/voiceprint.vue)
- [packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue](packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue)
- [packages/stage-shared/src/model-assets/index.test.ts](packages/stage-shared/src/model-assets/index.test.ts)
- [packages/stage-shared/src/model-assets/index.ts](packages/stage-shared/src/model-assets/index.ts)
- [packages/stage-shared/src/speaker-model.ts](packages/stage-shared/src/speaker-model.ts)
- [packages/stage-shared/src/webgpu/detect.test.ts](packages/stage-shared/src/webgpu/detect.test.ts)
- [packages/stage-shared/src/webgpu/detect.ts](packages/stage-shared/src/webgpu/detect.ts)
- [packages/stage-shared/src/webgpu/index.ts](packages/stage-shared/src/webgpu/index.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/voice-drafts.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/components/voice-drafts.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/voice-drafts.vue](packages/stage-ui/src/components/scenarios/chat/components/voice-drafts.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/voice-presence.vue](packages/stage-ui/src/components/scenarios/chat/components/voice-presence.vue)
- [packages/stage-ui/src/composables/use-inference-preload.ts](packages/stage-ui/src/composables/use-inference-preload.ts)
- [packages/stage-ui/src/composables/use-model-asset-status.ts](packages/stage-ui/src/composables/use-model-asset-status.ts)
- [packages/stage-ui/src/composables/use-model-preload.ts](packages/stage-ui/src/composables/use-model-preload.ts)
- [packages/stage-ui/src/libs/inference/adapters/background-removal.ts](packages/stage-ui/src/libs/inference/adapters/background-removal.ts)
- [packages/stage-ui/src/libs/inference/adapters/kokoro.test.ts](packages/stage-ui/src/libs/inference/adapters/kokoro.test.ts)
- [packages/stage-ui/src/libs/inference/adapters/kokoro.ts](packages/stage-ui/src/libs/inference/adapters/kokoro.ts)
- [packages/stage-ui/src/libs/inference/adapters/whisper.test.ts](packages/stage-ui/src/libs/inference/adapters/whisper.test.ts)
- [packages/stage-ui/src/libs/inference/adapters/whisper.ts](packages/stage-ui/src/libs/inference/adapters/whisper.ts)
- [packages/stage-ui/src/libs/inference/constants.ts](packages/stage-ui/src/libs/inference/constants.ts)
- [packages/stage-ui/src/libs/inference/gpu-resource-coordinator.test.ts](packages/stage-ui/src/libs/inference/gpu-resource-coordinator.test.ts)
- [packages/stage-ui/src/libs/inference/gpu-resource-coordinator.ts](packages/stage-ui/src/libs/inference/gpu-resource-coordinator.ts)
- [packages/stage-ui/src/libs/inference/load-queue.test.ts](packages/stage-ui/src/libs/inference/load-queue.test.ts)
- [packages/stage-ui/src/libs/inference/load-queue.ts](packages/stage-ui/src/libs/inference/load-queue.ts)
- [packages/stage-ui/src/libs/inference/model-assets-opfs.ts](packages/stage-ui/src/libs/inference/model-assets-opfs.ts)
- [packages/stage-ui/src/libs/inference/protocol.test.ts](packages/stage-ui/src/libs/inference/protocol.test.ts)
- [packages/stage-ui/src/libs/inference/protocol.ts](packages/stage-ui/src/libs/inference/protocol.ts)
- [packages/stage-ui/src/libs/providers/providers/sherpaw/model-asset-controls.vue](packages/stage-ui/src/libs/providers/providers/sherpaw/model-asset-controls.vue)
- [packages/stage-ui/src/libs/workers/worker.ts](packages/stage-ui/src/libs/workers/worker.ts)
- [packages/stage-ui/src/workers/background-removal/worker.ts](packages/stage-ui/src/workers/background-removal/worker.ts)
- [packages/stage-ui/src/workers/kokoro/constants.ts](packages/stage-ui/src/workers/kokoro/constants.ts)
- [packages/stage-ui/src/workers/kokoro/types.ts](packages/stage-ui/src/workers/kokoro/types.ts)
- [packages/stage-ui/src/workers/kokoro/worker.ts](packages/stage-ui/src/workers/kokoro/worker.ts)
- [packages/testing-audio/cases/shared/interactions/index.ts](packages/testing-audio/cases/shared/interactions/index.ts)
- [packages/testing-audio/cases/shared/interactions/voice-drafts.ts](packages/testing-audio/cases/shared/interactions/voice-drafts.ts)

</details>



This page documents the technical implementation of AIRI's speech recognition pipeline (`hearing` module), which processes microphone audio input streams and audio files into text transcriptions. It covers streaming versus batch transcription modes, AudioWorklet and audio device processing, local Whisper and Sherpaw ASR adapters, and provider routing.

For related architectural context, see [Voice Activity Detection](3.5.1)() for speech segmentation, and [Speech Synthesis and Lip Sync](3.5.3)() for speech output generation.

---

## Architecture Overview and Provider Routing

The speech recognition pipeline uses modular layers to isolate concerns and support flexible provider bindings:

- **Input Sources**: Microphone streams (`MediaStream`) or audio files (`Blob`/`File`), accessed and orchestrated via `useSettingsAudioDevice` [packages/stage-ui/src/stores/settings/audio-device.ts:23-50]() and `useAudioDevice`.
- **Audio Processing**: Custom audio capture and PCM encoders handle audio conversion suited for VAD and streaming input processing with low latency.
- **Orchestration Layer**: The hearing store manages transcription provider state, stream transcription signatures (`StreamTranscription`), and confidence filtering.
- **Provider Adapters**: Local models via Whisper adapters (`createWhisperAdapter`) employing a dedicated Web Worker leveraging WebGPU or WASM fallbacks [packages/stage-ui/src/libs/inference/adapters/whisper.ts:49-88](); cloud services with SSE streaming; and native/browser fallback providers.
- **Hearing Transcriber**: The core stream converter (`createHearingTranscriber`) converts provider outputs into complete transcript revisions using token and sentence boundaries.

### Diagram: Speech Recognition Architecture (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Mic["Microphone Input Stream"]
        AudioFile["Audio File Blob"]
        VAD["Voice Activity Detection"]
        Whisper["Local Whisper ASR Worker"]
        Sherpaw["Sherpaw ASR Runtime"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MediaStream["MediaStream (native)"]
        BlobFile["Blob / File (native)"]
        AudioDeviceStore["useSettingsAudioDevice()"]
        HearingStore["useHearingStore()"]
        HearingTranscriber["createHearingTranscriber()"]
        WhisperAdapter["createWhisperAdapter()"]
        SherpawAssets["ensureSherpawModelAssets()"]
    end

    Mic --> MediaStream
    AudioFile --> BlobFile
    MediaStream --> AudioDeviceStore
    AudioDeviceStore --> HearingStore
    BlobFile --> HearingTranscriber
    HearingStore --> HearingTranscriber
    HearingTranscriber --> WhisperAdapter
    HearingTranscriber --> SherpawAssets
```

Sources:
- [packages/stage-ui/src/stores/settings/audio-device.ts:23-50]()
- [packages/stage-ui/src/libs/inference/adapters/whisper.ts:49-88]()

---

## Streaming vs Batch Transcription

AIRI supports two primary transcription modes managed by the hearing pipeline:

### Batch Transcription
- Accepts complete audio data (from file recordings or recorded sessions) as `Blob` or `File`.
- Performs audio decoding and chunking before dispatching whole-file transcriptions using provider instances.
- Suitable for non-real-time processing scenarios such as transcribing recorded voice messages or files via playground utilities (`TranscriptionPlayground`).

### Streaming Transcription
- Designed for real-time microphone input transcription, streaming revisions progressively.
- Managed by `createHearingTranscriber`, which coordinates between provider output streams and downstream stream consumers.
- Uses segmenters configured for word and sentence boundaries to produce structured segment objects containing incremental revisions and token arrays.
- Supports robust cancellation handling via `AbortController` composition and span tracking.

Sources:
- [packages/stage-ui/src/components/scenarios/providers/transcription-playground.vue:18-97]()
- [packages/stage-ui/src/libs/audio/hearing-transcriber.ts:29-143]()

---

## AudioWorklet Processing and Device Management

Low-latency handling of microphone audio uses the Web Audio API, AudioWorklet nodes, and dedicated device management stores:

- The `useSettingsAudioDevice` store manages microphone preferences and keeps the selected microphone open while enabled, supporting continuous or conditional listening scopes [packages/stage-ui/src/stores/settings/audio-device.ts:23-86]().
- Audio capture relies on a 16 kHz `AudioContext` configuration (required for Silero VAD and ASR model compatibility), separating processed inputs (with browser echo cancellation, noise suppression, and automatic gain control) from unprocessed inputs (raw streams for keyword spotting).
- AudioWorklet processors chunk audio frames into PCM buffers, dispatching them to worker threads with zero-copy transferable objects when possible.

Sources:
- [packages/stage-ui/src/stores/settings/audio-device.ts:23-116]()
- [packages/stage-ui/src/composables/audio/audio-device.ts:25-127]()

---

## Whisper Adapters, Sherpaw Models, and Local ASR

AIRI leverages local ASR capabilities using Whisper models hosted in Web Workers via `createWhisperAdapter` and Sherpaw recognition pipelines:

- **Whisper Worker Architecture**: The local worker architecture decouples heavy transformer calculations from the Vue renderer thread [packages/stage-ui/src/libs/inference/adapters/whisper.ts:106-115](). It handles model loading via `WhisperForConditionalGeneration.from_pretrained()` with encoder/decoder dtype optimizations [packages/stage-ui/src/workers/worker.ts:124-149]().
- **Hardware Acceleration and Fallback**: Adapts to hardware capabilities by attempting WebGPU acceleration and automatically falling back or recording device-loss telemetry via `getGPUCoordinator().recordDeviceLoss()` when failure thresholds are exceeded [packages/stage-ui/src/libs/inference/adapters/whisper.ts:140-159]().
- **Event Subscriptions**: Provides a robust message handling subscription mechanism (`onMessage()`) to stream progress events and transcription results to the UI [packages/stage-ui/src/libs/inference/adapters/whisper.ts:75-88]().
- **Sherpaw Asset Lifecycle**: Sherpaw model metadata and recognition logic reside in `provider-inference/src/providers/local/sherpaw-transcription` [docs/ai/adr/2026-09-22-sherpaw-model-assets.md:7-15](). Remote models are installed in OPFS for Web/Pocket or user data directories for Desktop, managed through `ensureSherpawModelAssets()` [apps/stage-tamagotchi/src/renderer/components/stage-islands/resource-status-island/index.vue:31-31]().

Sources:
- [packages/stage-ui/src/libs/inference/adapters/whisper.ts:49-190]()
- [packages/stage-ui/src/workers/worker.ts:93-153]()
- [docs/ai/adr/2026-09-22-sherpaw-model-assets.md:7-50]()
- [apps/stage-tamagotchi/src/renderer/components/stage-islands/resource-status-island/index.vue:28-32]()

---

## Data Flow and Code Entity Mapping

The following diagram maps the end-to-end transcription flow to key code entities and functions involved in the speech recognition lifecycle.

### Diagram: Speech Recognition Flow Sequence (Natural Language to Code Entities)

```mermaid
sequenceDiagram
    participant UI as "VoiceDrafts (voice-drafts.vue)"
    participant DEV as "useSettingsAudioDevice()"
    participant TRANS as "createHearingTranscriber()"
    participant WHISPER as "createWhisperAdapter()"
    participant WORKER as "AutomaticSpeechRecognitionPipeline"

    UI->>DEV: startCapture()
    DEV->>TRANS: pushStreamSegment(audioChunk)
    TRANS->>WHISPER: transcribe(input, options)
    WHISPER->>WORKER: postMessage({ type: 'run-inference', ... })
    WORKER-->>WHISPER: Inference Result Text
    WHISPER-->>TRANS: ReadableStream<TranscriptionEvent>
    TRANS-->>UI: voiceSnapshotChanged
```

Sources:
- [packages/stage-ui/src/components/scenarios/chat/components/voice-drafts.vue:42-64]()
- [packages/stage-ui/src/libs/inference/adapters/whisper.ts:63-66]()
- [packages/stage-ui/src/workers/worker.ts:93-153]()

---

# Summary

The AIRI speech recognition pipeline balances low-latency local processing with flexible provider routing. It integrates WebAudio and AudioWorklet processing, Web Workers running transformers via `createWhisperAdapter` and `AutomaticSpeechRecognitionPipeline`, OPFS-backed asset storage for Sherpaw models, and reactive Pinia stores for seamless voice-driven chat orchestration.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Transcription Providers (STT) · fetched 2026-11-19 -->

# Transcription Providers (STT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/src/renderer/components/settings/push-to-talk-shortcut.vue](apps/stage-tamagotchi/src/renderer/components/settings/push-to-talk-shortcut.vue)
- [packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue](packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue)
- [packages/stage-pages/src/pages/settings/modules/hearing/index.browser.test.ts](packages/stage-pages/src/pages/settings/modules/hearing/index.browser.test.ts)
- [packages/stage-pages/src/pages/settings/providers/chat/[providerId].vue](packages/stage-pages/src/pages/settings/providers/chat/[providerId].vue)
- [packages/stage-pages/src/pages/settings/providers/speech/comet-api-speech.vue](packages/stage-pages/src/pages/settings/providers/speech/comet-api-speech.vue)
- [packages/stage-pages/src/pages/settings/providers/speech/openai-audio-speech.vue](packages/stage-pages/src/pages/settings/providers/speech/openai-audio-speech.vue)
- [packages/stage-pages/src/pages/settings/providers/speech/openai-compatible-audio-speech.vue](packages/stage-pages/src/pages/settings/providers/speech/openai-compatible-audio-speech.vue)
- [packages/stage-pages/src/pages/settings/providers/transcription/aliyun-nls-transcription.vue](packages/stage-pages/src/pages/settings/providers/transcription/aliyun-nls-transcription.vue)
- [packages/stage-pages/src/pages/settings/providers/transcription/browser-web-speech-api.vue](packages/stage-pages/src/pages/settings/providers/transcription/browser-web-speech-api.vue)
- [packages/stage-pages/src/pages/settings/providers/transcription/comet-api-transcription.vue](packages/stage-pages/src/pages/settings/providers/transcription/comet-api-transcription.vue)
- [packages/stage-pages/src/pages/settings/providers/transcription/openai-audio-transcription.vue](packages/stage-pages/src/pages/settings/providers/transcription/openai-audio-transcription.vue)
- [packages/stage-pages/src/pages/settings/providers/transcription/openai-compatible-audio-transcription.vue](packages/stage-pages/src/pages/settings/providers/transcription/openai-compatible-audio-transcription.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/voice-input-button.vue](packages/stage-ui/src/components/scenarios/chat/components/voice-input-button.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/voice-input-menu-width.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/components/voice-input-menu-width.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/dialogs/about/about-dialog.vue](packages/stage-ui/src/components/scenarios/dialogs/about/about-dialog.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config-dialog.vue](packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config-dialog.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config.browser.test.ts](packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config.vue](packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/background-picker/background-picker-dialog.vue](packages/stage-ui/src/components/scenarios/dialogs/background-picker/background-picker-dialog.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/model-selector/model-selector-dialog.vue](packages/stage-ui/src/components/scenarios/dialogs/model-selector/model-selector-dialog.vue)
- [packages/stage-ui/src/components/scenarios/providers/transcription-playground.vue](packages/stage-ui/src/components/scenarios/providers/transcription-playground.vue)
- [packages/stage-ui/src/components/scenarios/settings/index.ts](packages/stage-ui/src/components/scenarios/settings/index.ts)
- [packages/stage-ui/src/components/scenarios/settings/microphone-picker.browser.test.ts](packages/stage-ui/src/components/scenarios/settings/microphone-picker.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/settings/microphone-picker.vue](packages/stage-ui/src/components/scenarios/settings/microphone-picker.vue)
- [packages/stage-ui/src/composables/audio/audio-device.ts](packages/stage-ui/src/composables/audio/audio-device.ts)
- [packages/stage-ui/src/stores/providers/config-defaults.test.ts](packages/stage-ui/src/stores/providers/config-defaults.test.ts)
- [packages/stage-ui/src/stores/providers/config-defaults.ts](packages/stage-ui/src/stores/providers/config-defaults.ts)
- [packages/stage-ui/src/stores/settings/audio-device.browser.test.ts](packages/stage-ui/src/stores/settings/audio-device.browser.test.ts)
- [packages/stage-ui/src/stores/settings/audio-device.ts](packages/stage-ui/src/stores/settings/audio-device.ts)

</details>



This page documents the Speech-to-Text (STT) provider system, also known as the "hearing" module within AIRI. AIRI supports multiple transcription providers and modes, including streaming and batch transcription, audio input capture, device selection, and multiplexed transcription event delivery.

Sources: [packages/stage-ui/src/stores/settings/audio-device.ts:1-144](), [packages/stage-ui/src/composables/audio/audio-device.ts:1-143]()

---

## 1. Overview and Architecture

The "hearing" module abstracts multiple Speech-to-Text providers, enabling flexible audio transcription services that support:

- **Streaming Transcription:** Real-time speech transcription by sending incremental audio chunks to backend services over WebSockets or SSE, supporting low-latency partial results and real-time text updates.
- **Batch Transcription:** Transcribing entire recorded audio files or blobs in one invocation by uploading them to batch STT endpoints (e.g., OpenAI Whisper, OpenAI-compatible endpoints, Comet API).
- **Audio Device Management & Input Modes:** Controlling browser audio input streams via `useAudioDevice` and `useSettingsAudioDevice`, supporting `always-on`, `push-to-talk`, and `wake-word` input configurations [packages/stage-ui/src/stores/settings/audio-device.ts:29-54](), [packages/stage-ui/src/composables/audio/audio-device.ts:77-126]().

The module manages audio stream acquisition, chunk normalization, confidence threshold filtering, response normalization, and telemetry via OpenTelemetry spans.

### High-Level Architecture Diagram: Hearing Module Natural Language to Code Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_UI[""User Interface / Voice Composer""] --> NL_Hearing[""Hearing Module & Audio Devices""]
    NL_Hearing --> NL_Streaming[""Streaming Transcriber""]
    NL_Hearing --> NL_Batch[""Batch Transcriber""]
  end

  subgraph "Code Entity Space"
    CE_Store[""useSettingsAudioDevice() <br/> packages/stage-ui/src/stores/settings/audio-device.ts""] --> CE_Device[""useAudioDevice() <br/> packages/stage-ui/src/composables/audio/audio-device.ts""]
    CE_Device --> CE_AudioInput[""AudioInput <br/> packages/pipelines-audio""]
    CE_Store --> CE_Aliyun[""createAliyunNLSProvider() <br/> packages/stage-ui/src/libs/providers/providers/aliyun-nls""]
  end
```

Sources: [packages/stage-ui/src/stores/settings/audio-device.ts:29-144](), [packages/stage-ui/src/composables/audio/audio-device.ts:77-143]()

---

## 2. Audio Capture and Input Modes

Microphone acquisition and input routing are handled by composables and stores that manage permissions, constraints, and buffer processing.

### Key Components:

- **`useAudioDevice` Composable:** Manages device enumeration via `useDevicesList`, setting up processed inputs (with echo cancellation, noise suppression, and auto gain control) and unprocessed inputs (for keyword/wake-word spotting) [packages/stage-ui/src/composables/audio/audio-device.ts:77-126](). It targets a 16kHz sample rate (`MICROPHONE_CONTEXT`) required for VAD processors [packages/stage-ui/src/composables/audio/audio-device.ts:25-25]().
- **`useSettingsAudioDevice` Store:** Persists audio input preferences (`selectedAudioInput`, `enabled`, `off`) and actively holds the microphone stream open when continuous listening is enabled [packages/stage-ui/src/stores/settings/audio-device.ts:30-54]().
- **`HearingConfig` & `MicrophonePicker` Components:** UI views allowing users to toggle microphone permissions, select input devices, and switch between input modes (`always-on`, `push-to-talk`, `wake-word`) [packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config.vue:36-56](), [packages/stage-ui/src/components/scenarios/settings/microphone-picker.vue:49-57]().

### Audio Device Acquisition and State Flow Diagram

```mermaid
flowchart TD
  ConfigUI[""HearingConfigDialog <br/> packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config-dialog.vue""] --> HearingConfig[""HearingConfig Component <br/> packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config.vue""]
  HearingConfig --> AudioDeviceStore[""useSettingsAudioDevice() <br/> packages/stage-ui/src/stores/settings/audio-device.ts""]
  AudioDeviceStore --> AudioDeviceComp[""useAudioDevice() <br/> packages/stage-ui/src/composables/audio/audio-device.ts""]
  AudioDeviceComp --> MediaStreamAPI[""navigator.mediaDevices.getUserMedia()"""]
  MediaStreamAPI --> AudioInputObject[""AudioInput Stream Pipeline <br/> packages/stage-ui/src/composables/audio/audio-device.ts""]
```

Sources: [packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config-dialog.vue:31-92](), [packages/stage-ui/src/components/scenarios/dialogs/audio-input/hearing-config.vue:65-83](), [packages/stage-ui/src/stores/settings/audio-device.ts:29-70](), [packages/stage-ui/src/composables/audio/audio-device.ts:77-126]()

---

## 3. Streaming Transcription Architecture & Normalization

Streaming transcription requires sending audio data incrementally to STT providers and receiving partial and final transcriptions in real time.

### Key Implementation Details:

- **Input Handling & Streaming Options:** Streaming transcriptions accept an input audio stream and execute provider-specific real-time network interactions [packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue:155-180]().
- **Text Normalization & Confidence Filtering:** Responses from endpoints are processed to normalize structural differences and discard low-confidence results.

### Streaming Data Flow and Normalization Diagram

```mermaid
flowchart TD
  AudioInput[""ReadableStream<Uint8Array>""] --> StreamFn[""streamTranscription() <br/> packages/stage-ui/src/libs/providers/stream-transcription""]
  StreamFn --> ProviderCall[""Provider API WebSocket / SSE""]
  ProviderCall --> RawResponse[""Raw Server Event / Response Envelope""]
  RawResponse --> Normalize[""Text Extraction & Normalization""]
  Normalize --> FinalOutput[""Cleaned Transcript Text""]
```

Sources: [packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue:155-182]()

---

## 4. Aliyun NLS Real-Time WebSocket Provider & Devtools

AIRI integrates Aliyun's NLS service as a real-time STT provider using WebSockets for low-latency streaming transcription.

### Key Components:

- **Aliyun NLS Provider:** Instantiated via `createAliyunNLSProvider()`, providing speech recognition sessions over WebSocket configured by region, credentials, and appKey [packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue:155-161]().
- **Audio Worklet Processing:** Audio input is processed in an `AudioContext` at 16kHz (`SAMPLE_RATE = 16000`). The worklet node (`vad-audio-worklet-processor`) captures Float32 audio buffers, converting them to PCM16 chunks via `toPCM16FromFloat32` [packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue:97-120]().
- **Devtools & Settings Pages:** Dedicated devtools pages provide live testing, credential configuration, and event routing (`TranscriptionResultChanged`, `SentenceEnd`) for Aliyun NLS streams [packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue:1-206]().

Sources: [packages/stage-pages/src/pages/devtools/providers-transcription-realtime-aliyun-nls.vue:1-206]()

---

## 5. Batch Transcription & Tracing Integration

Batch transcription providers operate using whole audio files recorded and uploaded for transcription.

### Key Components:

- **Batch Invocations:** Providers like OpenAI Whisper, OpenAI-compatible endpoints, and Comet API use batch endpoints where audio files or blobs are submitted via multipart requests [packages/stage-pages/src/pages/settings/providers/speech/openai-compatible-audio-speech.vue:105-128]().
- **Playground Testing:** Components like `transcription-playground.vue` record audio via `captureAudio()` and `encodeWav()`, submitting blobs to generate sample transcriptions [packages/stage-ui/src/components/scenarios/providers/transcription-playground.vue:53-99]().

Sources: [packages/stage-ui/src/components/scenarios/providers/transcription-playground.vue:53-99]()

---

## 6. Summary

The transcription provider system in AIRI combines:
- Flexible streaming and batch STT adapters across OpenAI, OpenAI-compatible services, Comet API, browser Web Speech API, and Aliyun NLS.
- Device state and microphone permission controls via `useSettingsAudioDevice` and `useAudioDevice`.
- Robust text normalization and confidence threshold filtering.
- Low-latency WebSocket and SSE integrations for real-time speech processing.

Sources: [packages/stage-ui/src/stores/settings/audio-device.ts:29-144](), [packages/stage-ui/src/composables/audio/audio-device.ts:77-143]()

---


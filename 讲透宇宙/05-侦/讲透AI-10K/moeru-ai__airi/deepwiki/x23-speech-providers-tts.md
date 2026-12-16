<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Speech Providers (TTS) · fetched 2026-11-19 -->

# Speech Providers (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/stage-layouts/src/components/Widgets/ChatContainer.vue](packages/stage-layouts/src/components/Widgets/ChatContainer.vue)
- [packages/stage-pages/src/pages/settings/modules/consciousness.vue](packages/stage-pages/src/pages/settings/modules/consciousness.vue)
- [packages/stage-pages/src/pages/settings/modules/hearing/transcriber.vue](packages/stage-pages/src/pages/settings/modules/hearing/transcriber.vue)
- [packages/stage-pages/src/pages/settings/modules/speech.vue](packages/stage-pages/src/pages/settings/modules/speech.vue)
- [packages/stage-pages/src/pages/settings/modules/vision.vue](packages/stage-pages/src/pages/settings/modules/vision.vue)
- [packages/stage-pages/src/pages/settings/providers/index.vue](packages/stage-pages/src/pages/settings/providers/index.vue)
- [packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue](packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue)
- [packages/stage-shared/src/webgpu/detect.test.ts](packages/stage-shared/src/webgpu/detect.test.ts)
- [packages/stage-shared/src/webgpu/detect.ts](packages/stage-shared/src/webgpu/detect.ts)
- [packages/stage-shared/src/webgpu/index.ts](packages/stage-shared/src/webgpu/index.ts)
- [packages/stage-ui/src/components/menu/icon-status-item.vue](packages/stage-ui/src/components/menu/icon-status-item.vue)
- [packages/stage-ui/src/components/menu/radio-card-many-select.vue](packages/stage-ui/src/components/menu/radio-card-many-select.vue)
- [packages/stage-ui/src/components/menu/voice-card-many-select.story.vue](packages/stage-ui/src/components/menu/voice-card-many-select.story.vue)
- [packages/stage-ui/src/components/menu/voice-card-many-select.vue](packages/stage-ui/src/components/menu/voice-card-many-select.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/image-attachment-preview.vue](packages/stage-ui/src/components/scenarios/chat/components/image-attachment-preview.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/index.ts](packages/stage-ui/src/components/scenarios/dialogs/onboarding/index.ts)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-model-selection.vue](packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-model-selection.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-provider-configuration.vue](packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-provider-configuration.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-provider-selection.vue](packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-provider-selection.vue)
- [packages/stage-ui/src/components/scenarios/providers/speech-playground-openai-compatible.vue](packages/stage-ui/src/components/scenarios/providers/speech-playground-openai-compatible.vue)
- [packages/stage-ui/src/components/scenarios/providers/speech-playground.vue](packages/stage-ui/src/components/scenarios/providers/speech-playground.vue)
- [packages/stage-ui/src/composables/index.ts](packages/stage-ui/src/composables/index.ts)
- [packages/stage-ui/src/composables/use-inference-preload.ts](packages/stage-ui/src/composables/use-inference-preload.ts)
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
- [packages/stage-ui/src/libs/inference/protocol.test.ts](packages/stage-ui/src/libs/inference/protocol.test.ts)
- [packages/stage-ui/src/libs/inference/protocol.ts](packages/stage-ui/src/libs/inference/protocol.ts)
- [packages/stage-ui/src/libs/workers/worker.ts](packages/stage-ui/src/libs/workers/worker.ts)
- [packages/stage-ui/src/stores/modules/consciousness.ts](packages/stage-ui/src/stores/modules/consciousness.ts)
- [packages/stage-ui/src/stores/modules/speech.test.ts](packages/stage-ui/src/stores/modules/speech.test.ts)
- [packages/stage-ui/src/stores/modules/speech.ts](packages/stage-ui/src/stores/modules/speech.ts)
- [packages/stage-ui/src/workers/background-removal/worker.ts](packages/stage-ui/src/workers/background-removal/worker.ts)
- [packages/stage-ui/src/workers/kokoro/constants.ts](packages/stage-ui/src/workers/kokoro/constants.ts)
- [packages/stage-ui/src/workers/kokoro/types.ts](packages/stage-ui/src/workers/kokoro/types.ts)
- [packages/stage-ui/src/workers/kokoro/worker.ts](packages/stage-ui/src/workers/kokoro/worker.ts)

</details>



This page documents the text-to-speech (TTS) module powering AIRI, covering cloud providers (ElevenLabs, Azure, VoiceVox, AivisSpeech, Volcengine, Deepgram, Alibaba Cloud Model Studio), managed endpoints, and the local WebGPU-accelerated Kokoro TTS engine (`[packages/stage-ui/src/stores/modules/speech.ts:1-25]()`). For speech recognition (STT), see [Transcription Providers (STT) (3.2.4)](). For the broader provider management architecture, see [Provider Metadata and Configuration (3.2.1)]().

---

## Provider Architecture Overview

The TTS system orchestrates between UI settings components, the Pinia `useSpeechStore` managing speech state and actions (`[packages/stage-ui/src/stores/modules/speech.ts:133-144]()`), provider configuration via `useProviderConfigStore`, and provider instances accessed via `useProviderStore` (`[packages/stage-ui/src/stores/modules/speech.ts:140-142]()`).

The actual speech synthesis requests flow through provider adapters hosted either remotely in cloud services or locally in Web Workers. The system supports multi-voice selection, prosody, SSML parameters, and fallback mechanisms (`[packages/stage-ui/src/stores/modules/speech.ts:98-104]()`).

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["CharacterVoiceLineText"]
        UserVoiceSelection["SelectedVoiceID"]
        UserProsody["ProsodyAndSSMLSettings"]
    end

    subgraph "Code Entity Space"
        SpeechStore["useSpeechStore()<br/>packages/stage-ui/src/stores/modules/speech.ts"]
        ProviderStore["useProviderStore()<br/>packages/stage-ui/src/stores/providers/provider.ts"]
        ConfigStore["useProviderConfigStore()<br/>packages/stage-ui/src/stores/providers/config.ts"]
        ResolveSpeechSelection["resolveSpeechSelection()<br/>packages/stage-ui/src/stores/modules/speech.ts"]
    end

    UserIntent --> SpeechStore
    UserVoiceSelection --> SpeechStore
    UserProsody --> SpeechStore
    SpeechStore --> ProviderStore
    ProviderStore --> ConfigStore
    SpeechStore --> ResolveSpeechSelection
```

Sources:  
`[packages/stage-ui/src/stores/modules/speech.ts:1-144]`,  
`[packages/stage-pages/src/pages/settings/modules/speech.vue:1-78]`

---

## Registered Speech Providers and Categories

The system centrally registers a variety of TTS providers, which are then exposed to UI and orchestration layers (`[packages/stage-pages/src/pages/settings/modules/speech.vue:92-114]()`). Providers fall into cloud-hosted services or local on-device runtimes:

| Provider ID                 | Category      | Implementation Details / Vue Components                                                   |
|-----------------------------|---------------|-----------------------------------------------------------------------------------------|
| `elevenlabs`                | Cloud TTS     | Neural TTS with similarity boost, stability, style parameters                      <br/>`[packages/stage-ui/src/components/scenarios/providers/speech-playground.vue:1-31]()` |
| `azure-speech`              | Cloud TTS     | Microsoft Azure Cognitive Services neural voice integration                      <br/>`[packages/stage-ui/src/stores/modules/speech.ts:1-25]()` |
| `voicevox`                  | Local/Cloud   | VOICEVOX engine integration for anime/character voice styles                      <br/>`[packages/stage-ui/src/stores/modules/speech.ts:1-25]()` |
| `volcengine`                | Cloud TTS     | Requires `appId`, supports `speedRatio` tuning                                    <br/>`[packages/stage-pages/src/pages/settings/providers/speech/official-provider-speech-streaming.vue:1-60]()` |
| `deepgram-tts`              | Cloud TTS     | Deepgram Aura API integration                                                     <br/>`[packages/stage-ui/src/stores/modules/speech.ts:1-25]()` |
| `alibaba-cloud-model-studio`| Cloud TTS     | CosyVoice model with pitch, speed, volume controls                               <br/>`[packages/stage-ui/src/stores/modules/speech.ts:1-25]()` |
| `kokoro-local`              | Local Inference| On-device Web Worker with WebGPU acceleration and WASM fallback                  <br/>`[packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue:1-73]()` |

Sources:  
`[packages/stage-ui/src/stores/modules/speech.ts:1-25]`,  
`[packages/stage-pages/src/pages/settings/modules/speech.vue:92-114]`,  
`[packages/stage-ui/src/components/scenarios/providers/speech-playground.vue:1-31]`,  
`[packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue:1-73]`

---

## Local Inference Pipeline: Kokoro TTS

The Kokoro TTS provider (`kokoro-local`) is a local speech synthesis runtime running fully in a Web Worker (`[packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue:1-73]()`). It leverages WebGPU for GPU-accelerated ONNX model inference with automatic fallback to a WASM backend on unsupported platforms.

The Kokoro adapter manages worker lifecycle, model loading, inference, and resilience to device state changes. It supports multi-voice catalogs and low-latency speech generation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLPrompt["SynthesizeDialogueText"]
        NLGenderVoice["VoiceSelectionKey"]
    end

    subgraph "Code Entity Space"
        KokoroSettings["kokoro-local.vue<br/>packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue"]
        SpeechStore["useSpeechStore()<br/>packages/stage-ui/src/stores/modules/speech.ts"]
        ProviderStore["useProviderStore()<br/>packages/stage-ui/src/stores/providers/provider.ts"]
        SpeechPlayground["SpeechPlayground<br/>packages/stage-ui/src/components/scenarios/providers/speech-playground.vue"]
    end

    NLPrompt --> KokoroSettings
    NLGenderVoice --> KokoroSettings
    KokoroSettings --> ProviderStore
    KokoroSettings --> SpeechStore
    KokoroSettings --> SpeechPlayground
```

Sources:  
`[packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue:1-171]`,  
`[packages/stage-ui/src/stores/modules/speech.ts:133-144]`,  
`[packages/stage-ui/src/components/scenarios/providers/speech-playground.vue:1-31]`

---

## Kokoro Adapter Lifecycle and Execution

During initialization, the Kokoro adapter sets up robust message handling, and integrates retry/restart logic upon WebGPU device loss or fatal errors. Model loading requests are enqueued and coordinated to avoid resource contention.

Cancellation is handled via `AbortSignal`, forwarding cancellations to the worker and rejecting promises with deterministic abort handling. Inference requests are serialized behind a mutex to ensure sequential processing and prevent race conditions. When device loss events surpass a threshold, the adapter automatically falls back to a CPU or WASM backend, balancing performance and reliability.

Sources:  
`[packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue:1-73]`

---

## Provider Settings, Playgrounds, and SSML

Each TTS provider exposes concrete Vue UI settings pages which wrap settings controls and playground testing areas for consistent user experience (`[packages/stage-ui/src/components/scenarios/providers/speech-playground.vue:1-31]()`). They fetch models, validate configs, load voices, and expose per-provider voice synthesis parameters.

The `useSpeechStore` handles speech state, caching available voices in `useSpeechCatalog`, and tracking catalog request states (`[packages/stage-ui/src/stores/modules/speech.ts:119-131]()`).

| Provider                  | Key UI / Config Features                                         | Source File                                               |
|---------------------------|-----------------------------------------------------------------|-----------------------------------------------------------|
| ElevenLabs                | Pitch, speed, volume, style, stability, similarity boost, speaker boost toggle | `[packages/stage-ui/src/components/scenarios/providers/speech-playground.vue:1-31]()` |
| Volcengine                | Requires `appId`, speed ratio control                          | `[packages/stage-pages/src/pages/settings/modules/speech.vue:1-78]()` |
| Deepgram TTS              | Requires API key setup, model selection                        | `[packages/stage-ui/src/stores/modules/speech.ts:1-25]()` |
| Alibaba Cloud Model Studio| Pitch, speed, volume controls                                  | `[packages/stage-ui/src/stores/modules/speech.ts:1-25]()` |
| Kokoro Local              | Model selector constrained by WebGPU/FP16 detection          | `[packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue:1-73]()` |

### SSML and Prosody Formatting

The speech store supports SSML wrapping for injecting prosody adjustments such as pitch and rate into speech inputs when supported by the target provider (`[packages/stage-ui/src/stores/modules/speech.ts:98-104]()`).

Sources:  
`[packages/stage-ui/src/stores/modules/speech.ts:98-144]`,  
`[packages/stage-ui/src/components/scenarios/providers/speech-playground.vue:1-31]`,  
`[packages/stage-pages/src/pages/settings/modules/speech.vue:1-78]`

---

# Appendix: Key Code Entities in TTS Provider Space

```mermaid
graph LR
    SpeechStore["useSpeechStore<br/>packages/stage-ui/src/stores/modules/speech.ts"]
    ProviderStore["useProviderStore<br/>packages/stage-ui/src/stores/providers/provider.ts"]
    ConfigStore["useProviderConfigStore<br/>packages/stage-ui/src/stores/providers/config.ts"]

    SpeechVue["speech.vue<br/>packages/stage-pages/src/pages/settings/modules/speech.vue"]
    KokoroVue["kokoro-local.vue<br/>packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue"]
    SpeechPlayground["SpeechPlayground<br/>packages/stage-ui/src/components/scenarios/providers/speech-playground.vue"]

    SpeechStore --> ProviderStore
    ProviderStore --> ConfigStore

    SpeechVue --> SpeechStore
    KokoroVue --> SpeechStore
    SpeechPlayground --> SpeechStore
```

Sources: All above files cited.

---

# References

- `[packages/stage-ui/src/stores/modules/speech.ts]()`  
- `[packages/stage-ui/src/stores/providers/config.ts]()`  
- `[packages/stage-ui/src/stores/providers/provider.ts]()`  
- `[packages/stage-pages/src/pages/settings/modules/speech.vue]()`  
- `[packages/stage-ui/src/components/scenarios/providers/speech-playground.vue]()`  
- `[packages/stage-pages/src/pages/settings/providers/speech/kokoro-local.vue]()`

---


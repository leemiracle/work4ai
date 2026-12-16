<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Speech Synthesis and Lip Sync · fetched 2026-11-19 -->

# Speech Synthesis and Lip Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-web/src/components/Devtools/orbit-controls.browser.test.ts](apps/stage-web/src/components/Devtools/orbit-controls.browser.test.ts)
- [packages/model-driver-lipsync/package.json](packages/model-driver-lipsync/package.json)
- [packages/pipelines-audio/src/eventa.ts](packages/pipelines-audio/src/eventa.ts)
- [packages/pipelines-audio/src/llm-streaming-control/controller.ts](packages/pipelines-audio/src/llm-streaming-control/controller.ts)
- [packages/pipelines-audio/src/llm-streaming-control/index.test.ts](packages/pipelines-audio/src/llm-streaming-control/index.test.ts)
- [packages/pipelines-audio/src/llm-streaming-control/payloads.ts](packages/pipelines-audio/src/llm-streaming-control/payloads.ts)
- [packages/pipelines-audio/src/managers/playback-manager.test.ts](packages/pipelines-audio/src/managers/playback-manager.test.ts)
- [packages/pipelines-audio/src/managers/playback-manager.ts](packages/pipelines-audio/src/managers/playback-manager.ts)
- [packages/pipelines-audio/src/processors/tts-chunker.test.ts](packages/pipelines-audio/src/processors/tts-chunker.test.ts)
- [packages/pipelines-audio/src/processors/tts-chunker.ts](packages/pipelines-audio/src/processors/tts-chunker.ts)
- [packages/pipelines-audio/src/speech-pipeline.test.ts](packages/pipelines-audio/src/speech-pipeline.test.ts)
- [packages/pipelines-audio/src/speech-pipeline.ts](packages/pipelines-audio/src/speech-pipeline.ts)
- [packages/pipelines-audio/src/types.ts](packages/pipelines-audio/src/types.ts)
- [packages/pipelines-audio/vitest.config.ts](packages/pipelines-audio/vitest.config.ts)
- [packages/stage-ui-three/README.md](packages/stage-ui-three/README.md)
- [packages/stage-ui-three/src/components/Controls/OrbitControls.vue](packages/stage-ui-three/src/components/Controls/OrbitControls.vue)
- [packages/stage-ui-three/src/composables/vrm/animation.test.ts](packages/stage-ui-three/src/composables/vrm/animation.test.ts)
- [packages/stage-ui-three/src/composables/vrm/animation.ts](packages/stage-ui-three/src/composables/vrm/animation.ts)
- [packages/stage-ui-three/src/composables/vrm/core.ts](packages/stage-ui-three/src/composables/vrm/core.ts)
- [packages/stage-ui-three/src/composables/vrm/expression.test.ts](packages/stage-ui-three/src/composables/vrm/expression.test.ts)
- [packages/stage-ui-three/src/composables/vrm/expression.ts](packages/stage-ui-three/src/composables/vrm/expression.ts)
- [packages/stage-ui/src/composables/audio/index.ts](packages/stage-ui/src/composables/audio/index.ts)
- [packages/stage-ui/src/composables/queues.ts](packages/stage-ui/src/composables/queues.ts)
- [packages/stage-ui/src/constants/emotions.ts](packages/stage-ui/src/constants/emotions.ts)
- [packages/stage-ui/src/stores/audio.ts](packages/stage-ui/src/stores/audio.ts)
- [packages/stage-ui/src/utils/stream.ts](packages/stage-ui/src/utils/stream.ts)
- [packages/stage-ui/src/utils/tts.ts](packages/stage-ui/src/utils/tts.ts)

</details>



## Purpose and Scope

This page documents AIRI's speech synthesis (TTS) generation pipeline, text chunking algorithms (`chunkTtsInput` and `chunkTTSInput`), SSML support, emotion queues, audio context stores, and lip sync animation integration. It details the implementation of `@proj-airi/model-driver-lipsync` and associated runtime drivers (`[packages/model-driver-lipsync/package.json:1-24]()`) that map audio streams to character lip movements and facial expressions `[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-99]()`, `[packages/pipelines-audio/src/processors/tts-chunker.ts:56-75]()`.

Sources:  
`[packages/model-driver-lipsync/package.json:1-24]`,  
`[packages/pipelines-audio/src/processors/tts-chunker.ts:56-75]`,  
`[packages/stage-ui/src/utils/tts.ts:42-63]`,  
`[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-99]()`

---

## Text Ingestion, Chunking, and Token Parsing

AIRI ingests text outputs from language models and splits them incrementally into chunks optimized for TTS synthesis latency using `chunkTtsInput` (`[packages/pipelines-audio/src/processors/tts-chunker.ts:56-59]()`) and `chunkTTSInput` (`[packages/stage-ui/src/utils/tts.ts:42-45]()`).

### Chunking Logic (`chunkTtsInput` / `chunkTTSInput`)

- Utilizes `readGraphemeClusters` and `Intl.Segmenter` with word granularity to segment input streams (`[packages/pipelines-audio/src/processors/tts-chunker.ts:66-78]()`, `[packages/stage-ui/src/utils/tts.ts:52-63]()`).
- Enforces minimum and maximum word constraints (`minimumWords = 4`, `maximumWords = 12`) and boost limits (`boost = 2`) (`[packages/pipelines-audio/src/processors/tts-chunker.ts:60-64]()`, `[packages/stage-ui/src/utils/tts.ts:46-50]()`).
- Handles special control markers:
  - `TTS_FLUSH_INSTRUCTION` (`\u200B`): forces immediate buffer flush (`[packages/pipelines-audio/src/processors/tts-chunker.ts:8-8]()`, `[packages/stage-ui/src/utils/tts.ts:5-6]()`).
  - `TTS_SPECIAL_TOKEN` (`\u2063`): surfaces special token metadata for downstream queues (`[packages/pipelines-audio/src/processors/tts-chunker.ts:9-9]()`, `[packages/stage-ui/src/utils/tts.ts:7-8]()`).
- Processes punctuation rules, recognizing hard punctuations (`.`, `!`, `?`, etc.), soft punctuations, and decimal separators in numeric strings (`[packages/pipelines-audio/src/processors/tts-chunker.ts:18-20]`, `[packages/pipelines-audio/src/processors/tts-chunker.ts:95-126]()`, `[packages/stage-ui/src/utils/tts.ts:10-12]`, `[packages/stage-ui/src/utils/tts.ts:91-124]()`).

### Emotion Parsing Queue (`useEmotionsMessageQueue`)

- Parses embedded action emotion payloads using `parseActEmotion` matching the regular expression `/<\|ACT (\{[\s\S]*\})\|>/i` (`[packages/stage-ui/src/composables/queues.ts:23-28]()`).
- Normalizes emotion names against `EMOTION_VALUES` and bounds intensity values between `0` and `1` (`[packages/stage-ui/src/composables/queues.ts:10-21]()`).
- Emits and enqueues normalized `EmotionPayload` structures into the emotions stream queue (`[packages/stage-ui/src/composables/queues.ts:54-64]()`).

```mermaid
graph TD
  TextStream[""AI_Generated_Text""] --> chunkTtsInput[""chunkTtsInput (packages/pipelines-audio/src/processors/tts-chunker.ts)""]
  chunkTtsInput --> YieldChunks[""Yield TtsInputChunk""]
  YieldChunks --> useEmotionsMessageQueue[""useEmotionsMessageQueue (packages/stage-ui/src/composables/queues.ts)""]
  useEmotionsMessageQueue --> parseActEmotion[""parseActEmotion (packages/stage-ui/src/composables/queues.ts)""]
  parseActEmotion --> EnqueueEmotion[""emotionsQueue.enqueue""]
```
*Figure 1: Text chunking and emotion parsing data flow from natural language streams to queue management code entities.*

Sources:  
`[packages/pipelines-audio/src/processors/tts-chunker.ts:1-222]`,  
`[packages/stage-ui/src/utils/tts.ts:1-196]`,  
`[packages/stage-ui/src/composables/queues.ts:1-65]()`

---

## Audio Context and Volume Analysis Stores

The audio processing layer manages active `AudioContext` instances and tracks real-time character speech states (`[packages/stage-ui/src/stores/audio.ts:67-95]()`).

### Volume Calculation and Speaking State

- `useAudioContext` initializes a shallow-ref `AudioContext` and exposes volume calculation algorithms (`calculateVolumeWithLinearNormalize`, `calculateVolumeWithMinMaxNormalize`) that analyze frequency bin data from an `AnalyserNode` (`[packages/stage-ui/src/stores/audio.ts:4-65]`, `[packages/stage-ui/src/stores/audio.ts:67-74]()`).
- `useSpeakingStore` tracks character speech state (`nowSpeaking`), mouth opening dimensions (`mouthOpenSize`), and dynamically computes avatar border opacity based on speaking activity (`[packages/stage-ui/src/stores/audio.ts:76-95]()`).

```mermaid
graph TD
  AnalyserNode[""AnalyserNode""] --> calculateVolume[""calculateVolume (packages/stage-ui/src/stores/audio.ts)""]
  calculateVolume --> LinearOrMinMax[""calculateVolumeWithLinearNormalize / MinMax""]
  LinearOrMinMax --> useSpeakingStore[""useSpeakingStore (packages/stage-ui/src/stores/audio.ts)""]
  useSpeakingStore --> mouthOpenSize[""mouthOpenSize / nowSpeaking""]
```
*Figure 2: Audio frequency analysis and speaking state synchronization via `useAudioContext` and `useSpeakingStore`.*

Sources:  
`[packages/stage-ui/src/stores/audio.ts:1-95]()`

---

## Lip Sync Architecture and `@proj-airi/model-driver-lipsync`

The `@proj-airi/model-driver-lipsync` package provides runtime and shared drivers that convert audio streams into lip sync phoneme weights (`[packages/model-driver-lipsync/package.json:1-24]()`).

### Package Export Structure

As defined in `[packages/model-driver-lipsync/package.json:6-12]()`, the package exposes:
- Root export: `./src/index.ts` (`[packages/model-driver-lipsync/package.json:7-7]()`)
- Live2D driver: `./src/live2d/index.ts` (`[packages/model-driver-lipsync/package.json:8-8]()`)
- Runtime wlipsync driver: `./src/runtime/wlipsync/index.ts` (`[packages/model-driver-lipsync/package.json:9-9]()`)
- Shared profile and utilities: `./src/shared/wlipsync/index.ts` and `profile.json` (`[packages/model-driver-lipsync/package.json:10-11]()`)

### VRM Lip Sync Integration (`useVRMLipSync`)

- `useVRMLipSync` manages the connection between an `AudioBufferSourceNode` and a runtime `WLipSyncAudioNode` created via `createWLipSyncNode` (`[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-62]()`).
- Connects audio sources to the lip-sync processing node (`[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:64-84]()`).
- Computes vowel weight arrays (`A`, `E`, `I`, `O`, `U`) using `createWLipSyncVowelDriver` and maps them to VRM expression morphs via `VRM_EXPRESSION_BY_VOWEL` (`[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:13-19]`, `[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:86-99]()`).

```mermaid
graph TD
  AudioSource[""AudioBufferSourceNode""] --> Connect[""source.connect(node)""]
  Connect --> WLipSyncNode[""WLipSyncAudioNode (wlipsync)""]
  WLipSyncNode --> vowelDriver[""createWLipSyncVowelDriver""]
  vowelDriver --> updateMethod[""useVRMLipSync.update""]
  updateMethod --> ExpressionManager[""vrm.expressionManager.setValue""]
```
*Figure 3: Lip sync execution bridge mapping audio nodes to character expression morphs.*

Sources:  
`[packages/model-driver-lipsync/package.json:1-24]`,  
`[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-99]()`

---

## Emotion States and Morph Integration

Character facial expressions are managed alongside speech output using emotion mappings and state controllers (`[packages/stage-ui-three/src/composables/vrm/expression.ts:15-100]`, `[packages/stage-ui/src/constants/emotions.ts:1-64]()`).

### Emotion Definitions (`useVRMEmote`)

- Defines standard emotion states (`happy`, `sad`, `angry`, `surprised`, `neutral`, `think`, `relaxed`) with associated target expressions, values, and blend durations (`[packages/stage-ui-three/src/composables/vrm/expression.ts:53-100]()`).
- Isolates viseme morphs (`aa`, `ee`, `ih`, `oh`, `ou`) driven by lip sync from emote-owned expressions to prevent phoneme weight overwrites (`[packages/stage-ui-three/src/composables/vrm/expression.ts:117-119]()`).
- Manages emotion intensity clamping and smooth interpolation transitions (`[packages/stage-ui-three/src/composables/vrm/expression.ts:37-47]`, `[packages/stage-ui-three/src/composables/vrm/expression.ts:128-188]()`).

Sources:  
`[packages/stage-ui-three/src/composables/vrm/expression.ts:1-188]`,  
`[packages/stage-ui/src/constants/emotions.ts:1-64]()`

---

## Summary of Key Code Entities

| Entity | Role | Source |
|---|---|---|
| `chunkTtsInput` / `chunkTTSInput` | Splits text streams into TTS-ready chunks using grapheme clustering and punctuation rules | `[packages/pipelines-audio/src/processors/tts-chunker.ts:56-59]`, `[packages/stage-ui/src/utils/tts.ts:42-45]()` |
| `useEmotionsMessageQueue` | Parses `<|ACT ...|>` action payloads and enqueues normalized emotion events | `[packages/stage-ui/src/composables/queues.ts:9-65]()` |
| `useAudioContext` | Manages active `AudioContext` lifecycle and volume calculations | `[packages/stage-ui/src/stores/audio.ts:67-74]()` |
| `useSpeakingStore` | Tracks character speaking state and calculates avatar border opacities | `[packages/stage-ui/src/stores/audio.ts:76-95]()` |
| `@proj-airi/model-driver-lipsync` | Package providing runtime wlipsync drivers and Live2D integration | `[packages/model-driver-lipsync/package.json:1-24]()` |
| `useVRMLipSync` | Composables linking audio source nodes to VRM expression visemes | `[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-99]()` |
| `useVRMEmote` | Manages VRM facial expression states, morph targets, and blending | `[packages/stage-ui-three/src/composables/vrm/expression.ts:15-100]()` |

Sources:  
`[packages/model-driver-lipsync/package.json:1-24]`,  
`[packages/pipelines-audio/src/processors/tts-chunker.ts:56-59]`,  
`[packages/stage-ui/src/utils/tts.ts:42-45]`,  
`[packages/stage-ui/src/composables/queues.ts:9-65]`,  
`[packages/stage-ui/src/stores/audio.ts:67-95]`,  
`[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-108]`,  
`[packages/stage-ui-three/src/composables/vrm/expression.ts:15-100]()`

---


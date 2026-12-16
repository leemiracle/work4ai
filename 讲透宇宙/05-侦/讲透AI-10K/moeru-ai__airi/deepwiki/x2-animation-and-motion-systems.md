<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Animation and Motion Systems · fetched 2026-11-19 -->

# Animation and Motion Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-pocket/package.json](apps/stage-pocket/package.json)
- [apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts](apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts)
- [apps/stage-tamagotchi/src/renderer/beat-sync.main.ts](apps/stage-tamagotchi/src/renderer/beat-sync.main.ts)
- [apps/stage-web/src/components/Devtools/orbit-controls.browser.test.ts](apps/stage-web/src/components/Devtools/orbit-controls.browser.test.ts)
- [packages/i18n/src/locales/en/tamagotchi/settings.yaml](packages/i18n/src/locales/en/tamagotchi/settings.yaml)
- [packages/i18n/src/locales/zh-Hans/tamagotchi/settings.yaml](packages/i18n/src/locales/zh-Hans/tamagotchi/settings.yaml)
- [packages/stage-layouts/package.json](packages/stage-layouts/package.json)
- [packages/stage-pages/package.json](packages/stage-pages/package.json)
- [packages/stage-pages/src/pages/settings/modules/beat-sync.vue](packages/stage-pages/src/pages/settings/modules/beat-sync.vue)
- [packages/stage-shared/package.json](packages/stage-shared/package.json)
- [packages/stage-shared/src/beat-sync/eventa.ts](packages/stage-shared/src/beat-sync/eventa.ts)
- [packages/stage-shared/src/beat-sync/index.ts](packages/stage-shared/src/beat-sync/index.ts)
- [packages/stage-shared/src/index.ts](packages/stage-shared/src/index.ts)
- [packages/stage-shared/tsconfig.json](packages/stage-shared/tsconfig.json)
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
- [packages/stage-ui/src/features/devtools/motion/live2d/components/keyframe-editor.browser.test.ts](packages/stage-ui/src/features/devtools/motion/live2d/components/keyframe-editor.browser.test.ts)
- [packages/stage-ui/src/features/devtools/motion/live2d/components/motion-timeline-lanes.vue](packages/stage-ui/src/features/devtools/motion/live2d/components/motion-timeline-lanes.vue)
- [packages/stage-ui/src/features/devtools/motion/live2d/components/motion-timeline.vue](packages/stage-ui/src/features/devtools/motion/live2d/components/motion-timeline.vue)
- [packages/stage-ui/src/features/devtools/motion/live2d/components/track-header.vue](packages/stage-ui/src/features/devtools/motion/live2d/components/track-header.vue)
- [packages/stage-ui/src/features/devtools/motion/live2d/composables/keyframes.ts](packages/stage-ui/src/features/devtools/motion/live2d/composables/keyframes.ts)
- [packages/stage-ui/src/features/devtools/motion/live2d/composables/timeline-draw.ts](packages/stage-ui/src/features/devtools/motion/live2d/composables/timeline-draw.ts)
- [packages/stage-ui/src/features/devtools/motion/live2d/composables/timeline-geometry.test.ts](packages/stage-ui/src/features/devtools/motion/live2d/composables/timeline-geometry.test.ts)
- [packages/stage-ui/src/features/devtools/motion/live2d/composables/timeline-geometry.ts](packages/stage-ui/src/features/devtools/motion/live2d/composables/timeline-geometry.ts)
- [packages/stage-ui/src/stores/audio.ts](packages/stage-ui/src/stores/audio.ts)
- [packages/stage-ui/src/utils/stream.ts](packages/stage-ui/src/utils/stream.ts)
- [packages/stage-ui/src/utils/tts.ts](packages/stage-ui/src/utils/tts.ts)
- [packages/timeline-canvas/README.md](packages/timeline-canvas/README.md)
- [packages/timeline-canvas/src/draw.ts](packages/timeline-canvas/src/draw.ts)
- [packages/timeline-canvas/src/index.ts](packages/timeline-canvas/src/index.ts)
- [packages/timeline-canvas/src/timeline-canvas.test.ts](packages/timeline-canvas/src/timeline-canvas.test.ts)

</details>



This document describes the animation and motion systems that bring AIRI characters to life through various animation techniques. These systems handle motion playback, lip synchronization, beat sync detection, MediaPipe face tracking, motion-driver-magic, and emotion queues. The animation systems support different character model formats such as Live2D, VRM, and Spine2D, enabling expressive, responsive character behaviors.

For context about rendering engines and autonomous behaviors, see sections **3.6.1 Live2D Rendering**, **3.6.2 VRM 3D Rendering**, and **3.6.3 Character Orchestrator and Spark Protocol**.

---

## 3.6.4.1 System Architecture Overview

The animation and motion systems form an interconnected pipeline bridging the **Natural Language Space** (e.g., speech text with embedded emotion and delay tags) and the **Code Entity Space** (motion drivers, queues, face trackers, and renderers).

### High-Level Pipeline

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SPEECH_TEXT["SpeechIntent / TTS Input Text"]
        ACT_TAGS["Emotion Tags<br/>&lt;|ACT: {emotion: 'joy'}|&gt;"]
        DELAY_TAGS["Delay Tags<br/>&lt;|DELAY: 500|&gt;"]
    end
    
    subgraph "CodeEntitySpace"
        CHUNKER["chunkTTSInput<br/>packages/stage-ui/src/utils/tts.ts"]
        EMO_QUEUE["useEmotionsMessageQueue<br/>packages/stage-ui/src/composables/queues.ts"]
        BEAT_SYNC["createBeatSyncDetector<br/>packages/stage-shared/src/beat-sync/index.ts"]
        MEDIAPIPE_TRACKER["MediaPipe Face Tracking<br/>packages/model-driver-mediapipe"]
        MOTION_MAGIC["useLive2DMotionMagic Driver<br/>packages/stage-ui/src/features/motions/live2d/index.ts"]
    end
    
    subgraph "RenderingTargets"
        VRM_LIP["useVRMLipSync<br/>packages/stage-ui-three/src/composables/vrm/lip-sync.ts"]
        VRM_EMOTE["useVRMEmote Expression<br/>packages/stage-ui-three/src/composables/vrm/expression.ts"]
        AUDIO_STORE["Speaking State Store<br/>packages/stage-ui/src/stores/audio.ts"]
        L2D_MOTION_CONTROL["useLive2DMotionControl<br/>packages/stage-ui-live2d/src/composables/motion-control.ts"]
    end
    
    SPEECH_TEXT --> CHUNKER
    CHUNKER --> EMO_QUEUE
    
    ACT_TAGS --> EMO_QUEUE
    
    EMO_QUEUE --> VRM_EMOTE
    EMO_QUEUE --> L2D_MOTION_CONTROL
    BEAT_SYNC --> L2D_MOTION_CONTROL
    CHUNKER --> VRM_LIP
    CHUNKER --> AUDIO_STORE
    MEDIAPIPE_TRACKER --> L2D_MOTION_CONTROL
    MOTION_MAGIC --> L2D_MOTION_CONTROL
```

This architecture highlights how text input with embedded tags is chunked and parsed to feed into emotion queues, which control motion drivers and parameter stores. The beat synchronization and face tracking systems provide additional real-time inputs to motion control.

Sources:  
[packages/stage-ui/src/utils/tts.ts:42-61](),  
[packages/stage-ui/src/composables/queues.ts:9-65](),  
[apps/stage-tamagotchi/src/renderer/beat-sync.main.ts:14-17](),  
[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-34](),  
[packages/stage-ui-three/src/composables/vrm/expression.ts:15-100]()

---

## 3.6.4.2 Emotion and Delay Queues

AIRI uses specialized message queues that parse and enqueue emotion directives embedded in the speech content. These queues feed into the motion and expression controllers.

### Emotion Queue — `useEmotionsMessageQueue`

This queue parses `<|ACT: {...}|>` tags and normalizes them into emotion payloads used downstream in character animation subsystems.

- **Parsing Logic**: The `parseActEmotion` function uses a regex `/<\|ACT\s*(?::\s*)?(\{[\s\S]*\})\|>/i` to extract JSON payload from text chunks. It supports either a string emotion or an object with name and intensity.
- **Normalization**: Emotion names are normalized via `normalizeEmotionName` to lowercase and validated against `EMOTION_VALUES`.
- **Intensity**: Intensity is clamped between 0 and 1 via `normalizeIntensity` with a default fallback of `1`.
- **Integration**: Valid parsed emotions are emitted on the queue and also enqueued to an external `emotionsQueue` for downstream reaction (`packages/stage-ui/src/composables/queues.ts:54-64]`).

Sources:  
[packages/stage-ui/src/composables/queues.ts:9-65](),  
[packages/stage-ui/src/constants/emotions.ts:1-64]()

---

## 3.6.4.3 Beat Sync System

The Beat Sync subsystem detects rhythmic beats from audio input to synchronize character animations with music or sounds.

### Multi-Process Architecture

- **Dedicated Beat Sync Window**: In Electron-based Desktop (Tamagotchi), a hidden renderer window is created via `setupBeatSync()` for capturing system audio and analyzing beat events (`apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts:9-26`).
- **Detector Instance**: The renderer runs `createBeatSyncDetector()` which hooks into audio streams and emits `beat` and `stateChange` events (`apps/stage-tamagotchi/src/renderer/beat-sync.main.ts:14-21`).
- **Eventa IPC**: Beat events and state changes are dispatched via `Eventa` invoke handlers to main and UI components for responsive UI and animation updates (`packages/stage-shared/src/beat-sync/eventa.ts:12-19`).

### Communication Flow

```mermaid
graph TD
    subgraph "MainProcess"
        WIN_SETUP["setupBeatSync<br/>apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts"]
    end

    subgraph "RendererProcess"
        DETECTOR["createBeatSyncDetector<br/>apps/stage-tamagotchi/src/renderer/beat-sync.main.ts"]
        EV_STATE["beatSyncStateChangedInvokeEventa"]
        EV_BEAT["beatSyncBeatSignaledInvokeEventa"]
    end

    subgraph "UIModule"
        UI_BEAT["listenBeatSyncBeatSignal<br/>packages/stage-pages/src/pages/settings/modules/beat-sync.vue"]
        UI_STATE["listenBeatSyncStateChange"]
        PARAM_UPD["updateBeatSyncParameters"]
    end

    DETECTOR -- "stateChange" --> EV_STATE
    DETECTOR -- "beat" --> EV_BEAT
    EV_STATE -- "Eventa Invoke" --> UI_STATE
    EV_BEAT -- "Eventa Invoke" --> UI_BEAT
    PARAM_UPD -- "Eventa Invoke" --> DETECTOR
```

Sources:  
[apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts:9-26](),  
[apps/stage-tamagotchi/src/renderer/beat-sync.main.ts:1-30](),  
[packages/stage-pages/src/pages/settings/modules/beat-sync.vue:121-139](),  
[packages/stage-shared/src/beat-sync/eventa.ts:12-20]()

---

## 3.6.4.4 MediaPipe Face Tracking Integration

The package `model-driver-mediapipe` provides real-time face tracking to reflect user facial expressions on characters by capturing landmarks and facial poses.

- **Data Flow**: The camera feed is processed by MediaPipe APIs to yield face landmarks (eyes, mouth, head pose).
- **Parameter Mapping**: These landmarks map onto character parameters, e.g., Live2D face parameters or VRM blend shapes, via motion drivers.
- **Expression Control**: Facial pose information can supplement or override emotion and beat-based animations to increase realism.

Sources:  
[packages/model-driver-mediapipe]()

---

## 3.6.4.5 Live2D Motion Magic and VRM Animation Systems

### VRM Animation Clips and Root Re-anchoring (`reAnchorRootPositionTrack`)

- VRM animations (.vrma) are loaded via `loadVRMAnimation()` and transformed into animation clips using `clipFromVRMAnimation()` (`packages/stage-ui-three/src/composables/vrm/animation.ts:18-48`).
- The `reAnchorRootPositionTrack()` function shifts root position tracks to match the rest pose hips position, avoiding parent transformation double-counting during playback (`packages/stage-ui-three/src/composables/vrm/animation.ts:54-90`).
- Blinking and saccades are managed per frame via `useBlink()` and `useIdleEyeSaccades()`, ensuring lid morph targets reset correctly even when suppressed by active emotes (`packages/stage-ui-three/src/composables/vrm/animation.ts:92-185`).

Sources:  
[packages/stage-ui-three/src/composables/vrm/animation.ts:1-188]()

---

## 3.6.4.6 VRM Lip Sync and Expression Management

### VRM Lip Sync (`useVRMLipSync`)

- Creates a lip-sync analysis node using audio processing context and input audio sources (`packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-34`).
- Audio data flows through an `AudioBufferSourceNode` connected to a wLipSync node to extract phoneme weights corresponding to vowels (`packages/stage-ui-three/src/composables/vrm/lip-sync.ts:64-84`).
- These vowel weights drive VRM blend shape expressions for realistic mouth movement (`packages/stage-ui-three/src/composables/vrm/lip-sync.ts:86-103`).

### VRM Emote Expression (`useVRMEmote`)

- Manages VRM blend shape weights to represent character emotions (`packages/stage-ui-three/src/composables/vrm/expression.ts:15-100`).
- Implements interpolation for transitioning expression weights smoothly.
- Stores current values to avoid abrupt blanking when switching emotions (`packages/stage-ui-three/src/composables/vrm/expression.ts:152-177`).

Sources:  
[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-99](),  
[packages/stage-ui-three/src/composables/vrm/expression.ts:15-188]()

---

## 3.6.4.7 Emotion Constants and Mappings

The animation systems rely on a fixed set of emotions enumerated with standardized mappings to model-specific motion or expression keys:

| Emotion Enum   | Live2D Motion Name | VRM Expression Key | Spine Animation Name |
|----------------|---------------------|---------------------|---------------------|
| happy          | "Happy"             | "happy"             | "celebrate"         |
| sad            | "Sad"               | "sad"               | "sad"               |
| angry          | "Angry"             | "angry"             | "angry"             |
| think          | "Think"             | "think"             | "think"             |
| surprised      | "Surprise"          | "surprised"         | "surprise"          |
| awkward        | "Awkward"           | "neutral"           | "awkward"           |
| question       | "Question"          | "think"             | "question"          |
| neutral        | "Idle"              | "neutral"           | "idle"              |
| curious        | "Curious"           | "think"             | "curious"           |

Sources:  
[packages/stage-ui/src/constants/emotions.ts:1-60]()

---

## Summary

This section documents the core animation and motion mechanisms enabling AIRI's virtual characters to express emotions, lip-sync with speech, and interact rhythmically with audio input. Key components include:

- **Emotion Queues** parsing chat and TTS input to control expressive state and timing.
- **Beat Sync Detector** extracting rhythm signals from audio to synchronize movement.
- **MediaPipe Face Tracking** capturing live face pose for natural expressions.
- **Motion Drivers** such as VRM lip sync and emote expressions for real-time parameter control.

---

## System Names to Code Entities

```mermaid
graph TB
    subgraph "EmotionQueue"
        EMO[`useEmotionsMessageQueue()`]
        EMO -- "implemented in" --> Q_SRC["packages/stage-ui/src/composables/queues.ts"]
    end

    subgraph "BeatSyncSystem"
        BS_DETECT[`createBeatSyncDetector()`]
        BS_EV_HANDLER[`beatSyncToggleInvokeEventa`, `beatSyncStateChangedInvokeEventa`]
        WIN_SETUP[`setupBeatSync()`]
        BS_DETECT -- "defined in" --> BS_SRC["apps/stage-tamagotchi/src/renderer/beat-sync.main.ts"]
        BS_EV_HANDLER -- "defined in" --> BS_EVENTA["packages/stage-shared/src/beat-sync/eventa.ts"]
        WIN_SETUP -- "defined in" --> WIN_SRC["apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts"]
    end

    subgraph "MotionDrivers"
        VRM_LIPSYNC[`useVRMLipSync()`]
        VRM_EMOTE[`useVRMEmote()`]
        VRM_LIPSYNC -- "defined in" --> VRM_LIP_SRC["packages/stage-ui-three/src/composables/vrm/lip-sync.ts"]
        VRM_EMOTE -- "defined in" --> VRM_EMOTE_SRC["packages/stage-ui-three/src/composables/vrm/expression.ts"]
    end

    EMO --> VRM_EMOTE
    BS_DETECT --> VRM_LIPSYNC
```

Sources:  
[packages/stage-ui/src/composables/queues.ts:9-65](),  
[apps/stage-tamagotchi/src/renderer/beat-sync.main.ts:14-21](),  
[packages/stage-shared/src/beat-sync/eventa.ts:12-20](),  
[apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts:9-26](),  
[packages/stage-ui-three/src/composables/vrm/lip-sync.ts:27-99](),  
[packages/stage-ui-three/src/composables/vrm/expression.ts:15-188]()

---

## Beat Sync Event Flow between Processes

```mermaid
graph TD
    MAIN["Main Process"]
    RENDERER["Beat Sync Renderer Process"]
    UI["Settings UI Module"]

    MAIN -->|Create Hidden Window| RENDERER
    RENDERER -->|Beat Events, State Change| MAIN
    MAIN -->|Forward Events via Eventa| UI
    UI -->|Eventa Invokes| MAIN
    MAIN -->|Eventa Invokes| RENDERER

    subgraph details
        RENDERER_DETECTOR["createBeatSyncDetector()"]
        RENDERER_BEAT_EVENT["beatSyncBeatSignaledInvokeEventa"]
        RENDERER_STATE_EVENT["beatSyncStateChangedInvokeEventa"]
        UI_LISTEN_BEAT["listenBeatSyncBeatSignal()"]
        UI_LISTEN_STATE["listenBeatSyncStateChange()"]
        UI_PARAM_UPDATE["updateBeatSyncParameters()"]
    end

    RENDERER --> RENDERER_DETECTOR
    RENDERER_DETECTOR -- "stateChange" --> RENDERER_STATE_EVENT
    RENDERER_DETECTOR -- "beat" --> RENDERER_BEAT_EVENT
    RENDERER_STATE_EVENT --> MAIN
    RENDERER_BEAT_EVENT --> MAIN
    MAIN --> UI_LISTEN_BEAT
    MAIN --> UI_LISTEN_STATE
    UI_PARAM_UPDATE --> MAIN
```

Sources:  
[apps/stage-tamagotchi/src/renderer/beat-sync.main.ts:1-30](),  
[apps/stage-tamagotchi/src/main/windows/beat-sync/index.ts:9-26](),  
[packages/stage-pages/src/pages/settings/modules/beat-sync.vue:121-140]()

---

## Code Snippets

### Root Position Re-anchoring (`reAnchorRootPositionTrack`)

```ts
export function reAnchorRootPositionTrack(clip: AnimationClip, _vrm: VRMCore) {
  const hipNode = _vrm.humanoid?.getNormalizedBoneNode('hips')
  if (!hipNode) return
  const defaultHipPos = hipNode.position.clone()
  const hipsTrack = clip.tracks.find(track =>
    track instanceof VectorKeyframeTrack && track.name === `${hipNode.name}.position`,
  )
  if (!(hipsTrack instanceof VectorKeyframeTrack)) return
  const animeHipPos = new Vector3(hipsTrack.values[0], hipsTrack.values[1], hipsTrack.values[2])
  const animeDelta = new Vector3().subVectors(animeHipPos, defaultHipPos)

  clip.tracks.forEach((track) => {
    if (track.name.endsWith('.position') && track instanceof VectorKeyframeTrack) {
      for (let i = 0; i < track.values.length; i += 3) {
        track.values[i] -= animeDelta.x
        track.values[i + 1] -= animeDelta.y
        track.values[i + 2] -= animeDelta.z
      }
    }
  })
}
```

Sources:  
[packages/stage-ui-three/src/composables/vrm/animation.ts:50-90]()

---


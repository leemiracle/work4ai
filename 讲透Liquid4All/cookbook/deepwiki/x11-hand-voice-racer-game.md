<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Hand-Voice Racer Game · fetched 2026-11-26 -->

# Hand-Voice Racer Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hand-voice-racer/README.md](examples/hand-voice-racer/README.md)
- [examples/hand-voice-racer/audio-model.js](examples/hand-voice-racer/audio-model.js)
- [examples/hand-voice-racer/audio-processor.js](examples/hand-voice-racer/audio-processor.js)
- [examples/hand-voice-racer/audio-worker.js](examples/hand-voice-racer/audio-worker.js)
- [examples/hand-voice-racer/index.html](examples/hand-voice-racer/index.html)
- [examples/hand-voice-racer/main.js](examples/hand-voice-racer/main.js)
- [examples/hand-voice-racer/media/demo.png](examples/hand-voice-racer/media/demo.png)
- [examples/hand-voice-racer/package.json](examples/hand-voice-racer/package.json)
- [examples/hand-voice-racer/public/silero_vad_v5.onnx](examples/hand-voice-racer/public/silero_vad_v5.onnx)
- [examples/hand-voice-racer/public/vad.worklet.bundle.min.js](examples/hand-voice-racer/public/vad.worklet.bundle.min.js)
- [examples/hand-voice-racer/vite.config.js](examples/hand-voice-racer/vite.config.js)

</details>



## Purpose and Scope

This document describes the **Hand-Voice Racer** browser game, a demonstration of multi-modal local inference combining computer vision and speech recognition. The game is controlled by hand gestures detected via MediaPipe HandLandmarker and voice commands transcribed by LFM2.5-Audio-1.5B, both running entirely client-side with no server calls.

For general information about WebGPU browser deployment, see [WebGPU Browser Deployment](). For details on the LFM2.5-Audio model architecture, see [Audio Models](). For other WebGPU demos, see [Audio WebGPU Demo]() and [Vision WebGPU Demo]().

Sources: [examples/hand-voice-racer/README.md:1-67]()

---

## System Overview

The Hand-Voice Racer is a 2D driving game where:

- **Steering** is controlled by holding both hands up like a steering wheel. The angle between the two wrists determines the steering direction [examples/hand-voice-racer/README.md:15-16]().
- **Speed, lights, and music** are controlled by voice commands transcribed on-device [examples/hand-voice-racer/README.md:20-30]().
- **All inference runs in-browser** using WebGPU (with WASM fallback) and is cached in IndexedDB for instant subsequent loads [examples/hand-voice-racer/README.md:16-18]().

The game renders a perspective road view with dashboard indicators and responds to both hand position at ~30 fps and voice commands detected via Voice Activity Detection (VAD) [examples/hand-voice-racer/main.js:35-36]().

Sources: [examples/hand-voice-racer/README.md:7-19](), [examples/hand-voice-racer/main.js:35-36]()

---

## Architecture

The application runs across two execution contexts: the main thread handles rendering and hand tracking, while a Web Worker handles audio transcription to avoid blocking the game loop [examples/hand-voice-racer/README.md:50-62]().

### System Architecture Diagram (Code Entity Space)
```mermaid
graph TB
    subgraph MainThread["Main Thread (main.js)"]
        GameLoop["requestAnimationFrame()"]
        MediaPipe["HandLandmarker.detect()"]
        Canvas["Canvas 2D Renderer"]
        WebAudio["Web Audio API Synth"]
        GameState["gameState Object"]
    end
    
    subgraph Worker["Web Worker (audio-worker.js)"]
        VAD["MicVAD.start()"]
        AudioModel["AudioModel.transcribe()"]
        KeywordMatcher["FASTER_WORDS / SLOWER_WORDS Matcher"]
    end
    
    subgraph Storage["Browser Storage"]
        IDB["openIDB() / idbGet() / idbSet()"]
        CacheAPI["caches.open() / cache.match()"]
    end
    
    Webcam["navigator.mediaDevices.getUserMedia()"] --> MediaPipe
    Microphone["navigator.mediaDevices.getUserMedia()"] --> VAD
    
    MediaPipe --> GameState
    VAD --> AudioModel
    AudioModel --> KeywordMatcher
    KeywordMatcher -->|"self.postMessage({keyword})"| GameState
    
    GameState --> Canvas
    GameState --> WebAudio
    
    AudioModel -->|"fetchWithCache()"| IDB
    AudioModel -->|"fetchWithCache()"| CacheAPI
    
    GameLoop --> MediaPipe
    GameLoop --> Canvas
```

Sources: [examples/hand-voice-racer/main.js:1-500](), [examples/hand-voice-racer/audio-worker.js:1-47](), [examples/hand-voice-racer/README.md:48-63]()

---

## Execution Flow

### Initialization Sequence

The game initializes models and media devices in parallel when the user triggers the start sequence [examples/hand-voice-racer/main.js:187-192]().

```mermaid
sequenceDiagram
    participant User
    participant MainThread as "main.js"
    participant AudioWorker as "audio-worker.js"
    participant MediaPipe as "HandLandmarker"
    participant HuggingFace as "HuggingFace CDN"
    
    User->>MainThread: Click "Start Game"
    MainThread->>MediaPipe: FilesetResolver & HandLandmarker.createFromOptions()
    MainThread->>MainThread: navigator.mediaDevices.getUserMedia(video)
    MainThread->>MainThread: navigator.mediaDevices.getUserMedia(audio)
    
    MainThread->>AudioWorker: worker.postMessage({type: 'load'})
    AudioWorker->>HuggingFace: fetchWithCache() for ONNX models (~900 MB)
    HuggingFace-->>AudioWorker: Model chunks
    AudioWorker->>AudioWorker: idbSet() in IndexedDB
    AudioWorker-->>MainThread: self.postMessage({type: 'ready'})
    
    MainThread->>User: Enable game controls
    
    loop Game Loop (requestAnimationFrame)
        MainThread->>MediaPipe: handLandmarker.detectForVideo(videoEl, performance.now())
        MediaPipe-->>MainThread: {landmarks, worldLandmarks}
        MainThread->>MainThread: computeSteeringAngle()
        MainThread->>MainThread: updateGameState()
        MainThread->>MainThread: renderCanvas()
    end
```

Sources: [examples/hand-voice-racer/main.js:100-192](), [examples/hand-voice-racer/audio-worker.js:22-32]()

---

## Component Architecture

### Hand Tracking System

Hand tracking uses MediaPipe HandLandmarker to detect hand positions and compute steering angles [examples/hand-voice-racer/main.js:27-30]().

**Key Code Entities:**
- `HandLandmarker` from `@mediapipe/tasks-vision` [examples/hand-voice-racer/main.js:1]()
- `DETECTION_INTERVAL_MS` set to 33ms (~30 fps) [examples/hand-voice-racer/main.js:35]()
- `HAND_CONNECTIONS` landmark mapping [examples/hand-voice-racer/main.js:8-15]()

**Hand Landmark Processing (Code Entity Space):**

```mermaid
graph LR
    VideoFrame["videoEl Element"]
    Detector["HandLandmarker.detectForVideo()"]
    Landmarks["result.landmarks array"]
    WristPos["landmarks[0] Wrist Node"]
    AngleCalc["Math.atan2(dy, dx)"]
    SteeringValue["smoothedAngle Variable"]
    
    VideoFrame --> Detector
    Detector --> Landmarks
    Landmarks --> WristPos
    WristPos --> AngleCalc
    AngleCalc --> SteeringValue
```

Sources: [examples/hand-voice-racer/main.js:1-15](), [examples/hand-voice-racer/main.js:35](), [examples/hand-voice-racer/README.md:15-16]()

---

### Voice Control System

Voice control uses a three-stage pipeline: VAD detection, ASR transcription, and keyword matching [examples/hand-voice-racer/audio-worker.js:34-46]().

**Key Code Entities:**
- `MicVAD` from `@ricky0123/vad-web` [examples/hand-voice-racer/main.js:2]()
- `AudioModel` class in `audio-model.js` [examples/hand-voice-racer/audio-model.js:1-12]()
- Keyword arrays: `FASTER_WORDS`, `SLOWER_WORDS`, `LIGHTS_ON_WORDS`, `LIGHTS_OFF_WORDS`, `MUSIC_ON_WORDS`, `MUSIC_OFF_WORDS` [examples/hand-voice-racer/audio-worker.js:12-18]()

**Voice Processing Pipeline:**

```mermaid
graph TB
    subgraph Detection["Speech Detection"]
        Mic["navigator.mediaDevices.getUserMedia()"]
        VAD["MicVAD.start()"]
        Segment["Float32Array audioData"]
    end
    
    subgraph Transcription["Speech-to-Text"]
        AudioProc["computeMelSpectrogram()"]
        MelSpec["Mel Spectrogram Tensor"]
        AudioEncoder["audio_encoder.onnx Session"]
        Embeddings["Audio Embeddings Tensor"]
        Decoder["decoder.onnx Session"]
        Tokens["Generated Token IDs"]
        Detokenize["AutoTokenizer.decode()"]
        Transcript["text String"]
    end
    
    subgraph Matching["Keyword Matching"]
        Lower["text.toLowerCase()"]
        Match["Array.some() Pattern Match"]
        Keyword["Keyword String ('speed', etc)"]
    end
    
    Mic --> VAD
    VAD --> Segment
    Segment --> AudioProc
    AudioProc --> MelSpec
    MelSpec --> AudioEncoder
    AudioEncoder --> Embeddings
    Embeddings --> Decoder
    Decoder --> Tokens
    Tokens --> Detokenize
    Detokenize --> Transcript
    Transcript --> Lower
    Lower --> Match
    Match --> Keyword
```

**Voice Command Mappings:**

| Voice Keywords | Command | Effect |
|----------------|---------|--------|
| `speed`, `fast`, `accelerat`, `zoom`, `go`, `start` | `speed` | Accelerate to 120 km/h |
| `slow`, `stop`, `brake`, `deceler`, `easy` | `slow` | Decelerate to 0 km/h |
| `lights on`, `light on`, `headlight`, `brights`, `lines on` | `lights_on` | Enable headlights |
| `lights off`, `light off`, `lines off`, `lines of` | `lights_off` | Disable headlights |
| `music`, `muse`, `play`, `song`, `tune` | `music_on` | Start audio synth |
| `stop music`, `no music`, `silence`, `mute`, `quiet`, `music off` | `music_off` | Stop audio synth |

Sources: [examples/hand-voice-racer/audio-worker.js:12-46](), [examples/hand-voice-racer/README.md:20-30]()

---

## Audio Model Integration

### Model Loading and Caching

The `AudioModel` class manages ONNX Runtime sessions for model components with multi-tier caching [examples/hand-voice-racer/audio-model.js:1-12]().

**ONNX Model Components:**

| Model File | Purpose | Size (Q4) | Input | Output |
|------------|---------|-----------|-------|--------|
| `decoder.onnx` | LFM2 backbone (shared with text) | ~300 MB | Token IDs, KV cache | Logits, updated cache |
| `audio_encoder.onnx` | Conformer ASR encoder | ~200 MB | Mel spectrogram | Audio embeddings |
| `audio_embedding.onnx` | Audio code embeddings | ~100 MB | Audio codes (8×) | Embeddings |
| `audio_detokenizer.onnx` | Audio codes → STFT | ~150 MB | Audio codes | STFT features |
| `vocoder_depthformer.onnx` | Autoregressive codebook | ~150 MB | STFT features | Audio waveform |

**Caching Strategy:**

```mermaid
graph TD
    Request["fetchWithCache() Request"]
    
    CacheCheck1{"caches.match() Cache API"}
    CacheHit1["Return cached Response"]
    
    CacheCheck2{"idbGet() IndexedDB"}
    CacheHit2["Return new Response(cached.data)"]
    
    Fetch["fetch() HuggingFace CDN"]
    Store1["cache.put()"]
    Store2["idbSet()"]
    
    Request --> CacheCheck1
    CacheCheck1 -->|Yes| CacheHit1
    CacheCheck1 -->|No| CacheCheck2
    CacheCheck2 -->|Yes| CacheHit2
    CacheCheck2 -->|No| Fetch
    Fetch --> Store1
    Fetch --> Store2
```

**Key Functions:**
- `fetchWithCache()` handles multi-tier retrieval [examples/hand-voice-racer/audio-model.js:116-177]().
- `openIDB()` initializes the model cache store [examples/hand-voice-racer/audio-model.js:26-42]().
- `idbGet()` and `idbSet()` manage model blob persistence [examples/hand-voice-racer/audio-model.js:44-72]().
- `clearModelCache()` purges all local model data [examples/hand-voice-racer/audio-model.js:182-211]().

Sources: [examples/hand-voice-racer/audio-model.js:18-211](), [examples/hand-voice-racer/audio-worker.js:1-7]()

---

### Audio Preprocessing

Mel spectrogram computation matches the Python `compute_mel_spectrogram_numpy` implementation [examples/hand-voice-racer/audio-processor.js:1-6]().

**Key Functions:**
- `loadMelConfig()` fetches mel parameters [examples/hand-voice-racer/audio-processor.js:30-52]().
- `createMelFilterbank()` generates the frequency transformation matrix [examples/hand-voice-racer/audio-processor.js:63-113]().
- `computeRfftMagnitude()` calculates spectral power [examples/hand-voice-racer/audio-processor.js:196-237]().

**Mel Spectrogram Pipeline:**

```mermaid
graph LR
    Audio["Float32Array input"]
    Resample["resampleAudio()"]
    Preemph["Pre-emphasis Filter"]
    Pad["Padding"]
    Frame["Hann Window Framing"]
    FFT["computeRfftMagnitude()"]
    MelBank["createMelFilterbank()"]
    Log["Log Scale Operation"]
    Normalize["Per-feature Normalization"]
    MelSpec["Mel Spectrogram Tensor"]
    
    Audio --> Resample
    Resample --> Preemph
    Preemph --> Pad
    Pad --> Frame
    Frame --> FFT
    FFT --> MelBank
    MelBank --> Log
    Log --> Normalize
    Normalize --> MelSpec
```

**Mel Configuration (DEFAULT_MEL_CONFIG):**
```javascript
{
  sample_rate: 16000,
  n_fft: 512,
  win_length: 400,
  hop_length: 160,
  n_mels: 128,
  fmin: 0,
  fmax: 8000,
  preemph: 0.97,
  normalize: 'per_feature',
  mel_norm: 'slaney'
}
```

Sources: [examples/hand-voice-racer/audio-processor.js:8-237]()

---

## Game Engine

### Game Loop Structure

The game loop coordinates all subsystems and state transitions [examples/hand-voice-racer/main.js:83-90]().

**Game State Object:**

```javascript
const gameState = {
  roadOffset: 0,
  speedKmh:   100,
  speed:      0.010,   // derived
  lightsOn:   false,
  musicOn:    false,
  objects:    Array.from({ length: N_OBJECTS }, (_, i) => makeObject(i)),
}
```

**Game Loop Execution:**

```mermaid
graph TB
    Start["requestAnimationFrame()"]
    Time["Delta Time Calculation"]
    Detect["handLandmarker.detectForVideo()"]
    UpdateSteering["Update smoothedAngle"]
    UpdateSpeed["Interpolate speedKmh"]
    UpdatePosition["Update roadOffset"]
    Render["renderCanvas() Function"]
    Loop["requestAnimationFrame()"]
    
    Start --> Time
    Time --> Detect
    Detect --> UpdateSteering
    UpdateSteering --> UpdateSpeed
    UpdateSpeed --> UpdatePosition
    UpdatePosition --> Render
    Render --> Loop
```

Sources: [examples/hand-voice-racer/main.js:83-90](), [examples/hand-voice-racer/main.js:35-36]()

---

### Rendering System

The Canvas 2D renderer draws a perspective road view with multiple layers [examples/hand-voice-racer/main.js:42-48]().

**Rendering Layers:**

```mermaid
graph TB
    Clear["ctx.clearRect()"]
    
    subgraph Background["Background Layer"]
        Sky["drawSkyline()"]
        Stars["Star Field"]
    end
    
    subgraph Road["Road Layer"]
        Horizon["HORIZON_Y Line"]
        RoadSegments["Perspective Road Segments"]
        LaneMarkers["Lane Markers"]
    end
    
    subgraph UI["UI Layer"]
        Dashboard["drawDashboard()"]
        Speedometer["Speedometer Display"]
        LightsIndicator["Headlights Indicator"]
        MusicIndicator["Music Beat Indicator"]
    end
    
    subgraph HUD["HUD Layer"]
        VoiceStatus["setVoiceStatus() Output"]
    end
    
    Clear --> Sky
    Sky --> Stars
    Stars --> Horizon
    Horizon --> RoadSegments
    RoadSegments --> LaneMarkers
    LaneMarkers --> Dashboard
    Dashboard --> Speedometer
    Speedometer --> LightsIndicator
    LightsIndicator --> MusicIndicator
    MusicIndicator --> VoiceStatus
```

**Key Rendering Constants:**
- `HORIZON_Y`: GH * 0.40 [examples/hand-voice-racer/main.js:44]()
- `ROAD_BOTTOM`: GH * 0.725 [examples/hand-voice-racer/main.js:45]()
- `ROAD_HW_TOP`: GW * 0.060 [examples/hand-voice-racer/main.js:46]()

Sources: [examples/hand-voice-racer/main.js:42-48](), [examples/hand-voice-racer/main.js:102-144]()

---

## Voice Command Data Flow

### End-to-End Processing

Voice commands flow from microphone to game state update through multiple stages [examples/hand-voice-racer/audio-worker.js:22-47]().

```mermaid
sequenceDiagram
    participant User
    participant VAD as "MicVAD"
    participant Worker as "audio-worker.js"
    participant Model as "AudioModel"
    participant Game as "main.js State"
    
    User->>VAD: Speak command
    VAD->>VAD: Detect speech segment
    VAD->>Worker: postMessage({type: 'transcribe', audioData})
    
    Worker->>Model: model.transcribe(audioData, sampleRate)
    Model->>Model: computeMelSpectrogram()
    Model->>Model: audio_encoder.run()
    Model->>Model: decoder.run()
    Model->>Model: Tokenizer.decode()
    Model-->>Worker: Transcribed text
    
    Worker->>Worker: Keyword matching logic
    Worker-->>Game: postMessage({type: 'result', keyword})
    Game->>Game: gameState.speedKmh = 120
```

Sources: [examples/hand-voice-racer/audio-worker.js:22-47](), [examples/hand-voice-racer/main.js:17-25]()

---

## Dependencies and Build

### Package Dependencies

The application uses five primary NPM packages [examples/hand-voice-racer/package.json:9-18]().

**package.json Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `@huggingface/transformers` | ^3.7.1 | Tokenizer (AutoTokenizer) |
| `@mediapipe/tasks-vision` | ^0.10.14 | HandLandmarker model |
| `@ricky0123/vad-web` | ^0.0.30 | Silero VAD for speech detection |
| `onnxruntime-web` | ^1.23.2 | ONNX model inference |
| `vite` | ^5.4.0 | Dev server (devDependency) |

Sources: [examples/hand-voice-racer/package.json:9-18]()

---

### Development Workflow

The game runs on Vite's development server for hot module reloading [examples/hand-voice-racer/vite.config.js:1-13]().

**Build Commands:**

```bash
npm install          # Install dependencies
npm run dev          # Start dev server (port 3001)
```

**ONNX Runtime WASM Path Override:**

At [examples/hand-voice-racer/audio-worker.js:6](), the WASM paths are configured:

```javascript
ort.env.wasm.wasmPaths = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.24.2/dist/'
```

Sources: [examples/hand-voice-racer/README.md:37-42](), [examples/hand-voice-racer/audio-worker.js:4-7](), [examples/hand-voice-racer/vite.config.js:4-6]()

---

## Browser Requirements

The application requires modern browser features for optimal performance [examples/hand-voice-racer/README.md:31-36]().

**Minimum Requirements:**

| Feature | Requirement | Fallback |
|---------|-------------|----------|
| Browser | Chrome/Edge 113+ | - |
| WebGPU | Supported | Falls back to WASM [examples/hand-voice-racer/audio-worker.js:26]() |
| Webcam | `getUserMedia()` | Required |
| Microphone | `getUserMedia()` | Required |
| IndexedDB | Supported | Fallback in `audio-model.js` [examples/hand-voice-racer/audio-model.js:147-173]() |

Sources: [examples/hand-voice-racer/README.md:31-36](), [examples/hand-voice-racer/audio-worker.js:26](), [examples/hand-voice-racer/audio-model.js:147-173]()

---

## Performance Characteristics

### Model Size and Caching

Total download size for first load (Q4 quantization) [examples/hand-voice-racer/README.md:46-47]().

| Model Component | Compressed Size |
|----------------|-----------------|
| LFM2.5-Audio ONNX models | ~900 MB |
| MediaPipe HandLandmarker | ~8 MB (CDN) |
| Silero VAD | ~3 MB |
| **Total first load** | **~911 MB** |
| **Subsequent loads** | **0 MB (cached)** |

**Cache Info Function:**

At [examples/hand-voice-racer/audio-model.js:216-225]():

```javascript
export async function getCacheInfo() {
  if ('storage' in navigator && 'estimate' in navigator.storage) {
    const estimate = await navigator.storage.estimate();
    return {
      used: estimate.usage || 0,
      available: estimate.quota || 0,
    };
  }
  return null;
}
```

Sources: [examples/hand-voice-racer/README.md:46-47](), [examples/hand-voice-racer/audio-model.js:216-225]()

---

## Related Examples

- **[Audio WebGPU Demo]()**: Standalone ASR and TTS demo with LFM2.5-Audio
- **[Vision WebGPU Demo]()**: Real-time video captioning with LFM2-VL
- **[Audio Car Cockpit]()**: Voice-controlled vehicle simulation combining audio and tool-calling models

Sources: [examples/hand-voice-racer/README.md:1-67]()

---


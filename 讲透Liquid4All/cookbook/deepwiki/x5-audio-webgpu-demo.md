<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Audio WebGPU Demo · fetched 2026-11-26 -->

# Audio WebGPU Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-webgpu-demo/README.md](examples/audio-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/README.md](examples/vl-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/media/local-inference.gif](examples/vl-webgpu-demo/media/local-inference.gif)
- [examples/vl-webgpu-demo/media/remote-inference.gif](examples/vl-webgpu-demo/media/remote-inference.gif)
- [examples/vl-webgpu-demo/media/vite.jpg](examples/vl-webgpu-demo/media/vite.jpg)

</details>



## Purpose and Scope

This page documents the Audio WebGPU Demo, a browser-based application that runs the `LFM2.5-Audio-1.5B` model entirely in the browser using WebGPU and ONNX Runtime Web [examples/audio-webgpu-demo/README.md:1-8](). The demo enables speech recognition (ASR), text-to-speech (TTS), and interleaved audio-text conversations without requiring any server-side inference or external API calls [examples/audio-webgpu-demo/README.md:1-8]().

For information about other WebGPU demos, see Vision WebGPU Demo ([6.4.2]()) and Hand-Voice Racer Game ([6.4.3]()). For general WebGPU deployment concepts, see WebGPU Browser Deployment ([4.3]()). For audio model specifications, see Audio Models ([3.3]()).

Sources: [examples/audio-webgpu-demo/README.md:1-8]()

---

## Architecture Overview

The Audio WebGPU Demo exemplifies the local-first inference pattern, running entirely in the browser without cloud dependencies. This architecture eliminates privacy concerns, API costs, and network latency while enabling offline operation [examples/vl-webgpu-demo/README.md:46-53]().

### Data Flow and Code Component Mapping

```mermaid
graph TB
    subgraph "HuggingFace Model Repository"
        ONNX_MODELS["LiquidAI/LFM2.5-Audio-1.5B-ONNX<br/>Quantized ONNX models"]
    end
    
    subgraph "Browser Runtime Environment"
        subgraph "Application Entry Layer"
            indexHtml["index.html"] --> mainJs["main.js"]
            mainJs --> configJs["config.js"]
            mainJs --> uiJs["ui.js"]
        end
        
        subgraph "Processing and Inference Layer"
            vlProcessorJs["vl-processor.js<br/>Audio preprocessing"] --> inferJs["infer.js<br/>Inference coordinator"]
            inferJs --> webgpuInferenceJs["webgpu-inference.js<br/>ONNX Runtime wrapper"]
        end
        
        subgraph "Hardware Acceleration"
            webgpuApi["WebGPU API"] --> gpu["GPU Hardware"]
        end
    end
    
    ONNX_MODELS -->|"Model download<br/>(cached)"| webgpuInferenceJs
    uiJs -->|"User trigger"| inferJs
    webgpuInferenceJs --> webgpuApi
    webgpuApi --> gpu
```

**Key Architecture Principles:**

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Local-First** | All inference in browser | Privacy, zero API cost [examples/vl-webgpu-demo/README.md:48-50]() |
| **GPU Acceleration** | WebGPU backend via `webgpu-inference.js` | Low latency, real-time processing [examples/vl-webgpu-demo/README.md:49-49]() |
| **Streaming** | Token-by-token generation | Responsive UX [examples/vl-webgpu-demo/README.md:135-135]() |
| **Offline Capable** | Model cached in browser | Works without network [examples/vl-webgpu-demo/README.md:51-51]() |
| **Multi-Modal** | Audio input/output + text | Flexible interaction modes [examples/audio-webgpu-demo/README.md:39-43]() |

Sources: [examples/audio-webgpu-demo/README.md:1-52](), [examples/vl-webgpu-demo/README.md:26-53](), [examples/vl-webgpu-demo/README.md:124-139]()

---

## Deployment Stack Integration

The Audio WebGPU Demo integrates into the broader LFM deployment ecosystem as part of the browser deployment stack [examples/audio-webgpu-demo/README.md:1-8]() [README.md:46-58]().

### Build and Package Entity Mapping

```mermaid
graph LR
    subgraph "Source & Configuration"
        packageJson["package.json<br/>Dependencies & scripts"]
        configJs["config.js<br/>Model URL definitions"]
    end
    
    subgraph "Build System"
        viteBuild["vite build<br/>Vite bundler"]
    end
    
    subgraph "Output Artifacts"
        distDir["dist/ Directory<br/>Static files & assets"]
    end
    
    packageJson --> viteBuild
    configJs --> viteBuild
    viteBuild --> distDir
```

**Stack Comparison:**

| Stack | Format | Runtime | Use Case | This Demo |
|-------|--------|---------|----------|-----------|
| Desktop | GGUF | llama.cpp | CLI tools, agents | ❌ |
| Mobile | .bundle | LEAP SDK | iOS/Android apps | ❌ |
| **Browser** | **ONNX** | **ONNX Runtime Web** | **In-browser inference** | **✅** |

Sources: [examples/audio-webgpu-demo/README.md:50-52](), [examples/vl-webgpu-demo/README.md:143-161]()

---

## Technical Implementation

### Model Loading and Initialization

The demo uses ONNX Runtime Web to load quantized models from HuggingFace [examples/audio-webgpu-demo/README.md:52-52](). The models are cached in the browser's cache storage for subsequent loads [examples/vl-webgpu-demo/README.md:51-51]().

```mermaid
graph TB
    subgraph "Initialization Flow"
        init["main.js bootstrap"]
        checkCache{"Model in Cache?"}
        download["Download from HuggingFace"]
        cacheStore["Browser Cache Storage"]
        loadSession["webgpu-inference.js session creation"]
        webgpuBackend["WebGPU Backend"]
        wasmBackend["WASM Fallback"]
        
        init --> checkCache
        checkCache -->|"No"| download
        checkCache -->|"Yes"| loadSession
        download --> cacheStore
        cacheStore --> loadSession
        loadSession --> webgpuBackend
        loadSession --> wasmBackend
    end
```

**Model Variants:**

The demo supports multiple quantization levels defined in `config.js` [examples/vl-webgpu-demo/README.md:131-131](), trading off model size for inference speed and quality.

| Quantization | Size | Speed | Quality | Use Case |
|--------------|------|-------|---------|----------|
| Q4 | Smallest | Fastest | Good | Low-end devices |
| Q8 | Medium | Fast | Better | Standard usage |
| FP16 | Large | Slower | Best | High-end devices |

Sources: [examples/audio-webgpu-demo/README.md:50-52](), [examples/vl-webgpu-demo/README.md:130-139]()

---

### Audio Processing Pipeline

The demo implements distinct processing pipelines managed by `vl-processor.js` and `infer.js` for ASR, TTS, and interleaved modes [examples/audio-webgpu-demo/README.md:39-43]() [examples/vl-webgpu-demo/README.md:133-136]().

**Mode Characteristics:**

| Mode | Input | Output | Latency | Use Case |
|------|-------|--------|---------|----------|
| **ASR** | Audio | Text | Low | Transcription, dictation [examples/audio-webgpu-demo/README.md:41-41]() |
| **TTS** | Text | Audio | Medium | Voice synthesis [examples/audio-webgpu-demo/README.md:42-42]() |
| **Interleaved** | Audio + Text | Audio + Text | Variable | Conversational AI [examples/audio-webgpu-demo/README.md:43-43]() |

Sources: [examples/audio-webgpu-demo/README.md:39-43](), [examples/vl-webgpu-demo/README.md:136-136]()

---

## Browser Requirements and WebGPU Support

The demo requires WebGPU support, which is available in modern browsers but may need to be explicitly enabled via `chrome://flags/#enable-unsafe-webgpu` [examples/audio-webgpu-demo/README.md:46-48]().

**Browser Support Matrix:**

| Browser | Minimum Version | WebGPU Status | Notes |
|---------|----------------|---------------|-------|
| Chrome | 113+ | ✅ Supported | May need flag [examples/audio-webgpu-demo/README.md:47-48]() |
| Edge | 113+ | ✅ Supported | Chromium-based [examples/audio-webgpu-demo/README.md:47-47]() |
| Firefox | Nightly | ⚠️ Experimental | Behind flags |
| Safari | Technology Preview | ⚠️ Experimental | Limited support |

Sources: [examples/audio-webgpu-demo/README.md:46-48]()

---

## Development Setup

### Local Development

The demo uses a standard Node.js development workflow managed via `package.json` scripts and Vite [examples/audio-webgpu-demo/README.md:18-37]() [examples/vl-webgpu-demo/README.md:143-161]().

**Development Commands:**

| Command | Purpose | Output |
|---------|---------|--------|
| `npm install` | Install dependencies from `package.json` | `node_modules/` [examples/audio-webgpu-demo/README.md:29-29]() |
| `npm run dev` | Start Vite dev server | `http://localhost:5173` [examples/audio-webgpu-demo/README.md:34-37]() |
| `npm run build` | Production build | `dist/` directory [examples/vl-webgpu-demo/README.md:100-100]() |
| `npm run preview` | Preview production bundle | Local server [examples/vl-webgpu-demo/README.md:162-162]() |

Sources: [examples/audio-webgpu-demo/README.md:10-37](), [examples/vl-webgpu-demo/README.md:54-96]()

---

### Project Structure

The application follows a modular JavaScript architecture using ES modules [examples/vl-webgpu-demo/README.md:128-139]().

**Module Responsibilities:**

| Module | Purpose | Key Functions |
|--------|---------|--------------|
| `main.js` | Application bootstrap | Initializes app, sets up event listeners [examples/vl-webgpu-demo/README.md:130-130]() |
| `config.js` | Model definitions | Model definitions, HuggingFace URLs [examples/vl-webgpu-demo/README.md:131-131]() |
| `vl-processor.js` | Preprocessing | Preprocesses audio into model-ready tensors [examples/vl-webgpu-demo/README.md:136-136]() |
| `infer.js` | Inference coordinator | Routes inference requests [examples/vl-webgpu-demo/README.md:133-133]() |
| `webgpu-inference.js` | ONNX Runtime | Manages ONNX Runtime sessions [examples/vl-webgpu-demo/README.md:135-135]() |
| `ui.js` | User interface | Updates DOM elements, displays progress [examples/vl-webgpu-demo/README.md:138-138]() |

Sources: [examples/vl-webgpu-demo/README.md:124-139]()

---

## Deployment Options

### Static Hosting

After running `npm run build`, the demo generates a self-contained `dist/` directory ready for static hosting [examples/vl-webgpu-demo/README.md:100-100]().

**Critical CORS Requirements:**

The application requires specific CORS headers to enable WebGPU and `SharedArrayBuffer` [examples/vl-webgpu-demo/README.md:121-122]():

```
Cross-Origin-Embedder-Policy: require-corp
Cross-Origin-Opener-Policy: same-origin
```

**Note:** GitHub Pages does not support these required isolation headers [examples/vl-webgpu-demo/README.md:121-122]().

Sources: [examples/vl-webgpu-demo/README.md:98-122]()

---

## Privacy and Offline Capabilities

### Local-First Architecture

The demo implements a fully local inference pipeline, ensuring data privacy and enabling offline operation [examples/vl-webgpu-demo/README.md:42-42]().

**Privacy Benefits:**

| Aspect | Traditional API | This Demo |
|--------|----------------|-----------|
| **Data Upload** | Audio sent to server | Stays on device [examples/vl-webgpu-demo/README.md:48-48]() |
| **API Keys** | Required | Not needed |
| **Offline Mode** | Requires internet | Works offline (after cache) [examples/vl-webgpu-demo/README.md:51-51]() |
| **Cost** | Pay per request | Zero inference cost [examples/vl-webgpu-demo/README.md:50-50]() |

Sources: [examples/audio-webgpu-demo/README.md:1-8](), [examples/vl-webgpu-demo/README.md:26-53]()

---


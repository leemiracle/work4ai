<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Vision WebGPU Demo · fetched 2026-11-26 -->

# Vision WebGPU Demo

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

The Vision WebGPU Demo (`examples/vl-webgpu-demo/`) is a browser-based application that performs real-time video captioning using the **LFM2.5-VL-1.6B** vision-language model [examples/vl-webgpu-demo/README.md:1-5](). The entire inference pipeline runs client-side using WebGPU acceleration and ONNX Runtime Web, requiring no backend servers after the initial model download [examples/vl-webgpu-demo/README.md:40-42](). This demo showcases local-first AI deployment for privacy-sensitive visual understanding tasks [examples/vl-webgpu-demo/README.md:46-48]().

For audio-based WebGPU deployment, see [Audio WebGPU Demo](6.4.1). For mobile deployment of vision models, see [LEAP Edge SDK](4.2). For fine-tuning vision models, see [Fine-Tuning Guide](5).

Sources: [examples/vl-webgpu-demo/README.md:1-10](), [examples/vl-webgpu-demo/README.md:40-52]()

## Architecture Overview

The demo follows a modular, client-side architecture where all components run in the browser without external API calls. The application is built as a static web application using **Vite** as the build tool and development server [examples/vl-webgpu-demo/README.md:126-128]().

### High-Level System Architecture

The following diagram illustrates the data flow from the physical webcam to the final text display in the browser DOM, bridging natural language concepts to the underlying JavaScript modules.

```mermaid
graph TB
    subgraph Browser["Browser Runtime"]
        subgraph UI["User Interface Layer"]
            HTML["index.html"]
            UIModule["ui.js"]
        end
        
        subgraph Core["Application Core"]
            Main["main.js"]
            Config["config.js"]
        end
        
        subgraph Pipeline["Inference Pipeline"]
            Infer["infer.js"]
            WebGPUInf["webgpu-inference.js"]
            VLModel["vl-model.js"]
        end
        
        subgraph Processing["Media Processing"]
            VLProc["vl-processor.js"]
            Webcam["Webcam API"]
        end
        
        subgraph Runtime["WebGPU Runtime"]
            ONNX["ONNX Runtime Web"]
            WebGPU["WebGPU API"]
        end
    end
    
    subgraph External["External Resources"]
        HF["HuggingFace CDN"]
    end
    
    HTML --> Main
    Main --> UIModule
    Main --> Config
    Main --> Infer
    
    Infer --> WebGPUInf
    WebGPUInf --> VLModel
    
    Main --> VLProc
    VLProc --> Webcam
    VLProc --> VLModel
    
    VLModel --> ONNX
    ONNX --> WebGPU
    
    Config --> HF
    VLModel --> HF
```

Sources: [examples/vl-webgpu-demo/README.md:124-139]()

### Local-First vs Cloud-Based Inference

| Aspect | Cloud-Based Inference | Vision WebGPU Demo |
|--------|-------------|-------------------|
| **Privacy** | Images/data sent to external servers [examples/vl-webgpu-demo/README.md:34]() | Complete privacy; data stays on device [examples/vl-webgpu-demo/README.md:48]() |
| **Latency** | Network round-trips add delays [examples/vl-webgpu-demo/README.md:35]() | Low latency; no network overhead [examples/vl-webgpu-demo/README.md:49]() |
| **Cost** | API calls accumulate charges [examples/vl-webgpu-demo/README.md:36]() | Zero inference cost after download [examples/vl-webgpu-demo/README.md:50]() |
| **Connectivity** | Requires stable internet [examples/vl-webgpu-demo/README.md:37]() | Works offline after model caching [examples/vl-webgpu-demo/README.md:51]() |

Sources: [examples/vl-webgpu-demo/README.md:26-52]()

## Component Details

### Entry Point and Initialization

The application initializes through `index.html`, which loads `main.js` as an ES module. The main module coordinates between all subsystems including `ui.js`, `config.js`, and the inference pipeline [examples/vl-webgpu-demo/README.md:130-131]().

Sources: [examples/vl-webgpu-demo/README.md:130-138]()

### Inference Pipeline

The inference pipeline consists of three layers that progressively refine the inference request into GPU-executable operations using ONNX Runtime.

| Module | File | Responsibilities |
|--------|------|-----------------|
| **Request Router** | `infer.js` | Routes inference requests to the appropriate processing pipeline [examples/vl-webgpu-demo/README.md:133](). |
| **Lifecycle Manager** | `webgpu-inference.js` | Manages model loading state and model lifecycle [examples/vl-webgpu-demo/README.md:134](). |
| **Model Session** | `vl-model.js` | Handles ONNX Runtime sessions and token generation logic [examples/vl-webgpu-demo/README.md:135](). |

Sources: [examples/vl-webgpu-demo/README.md:132-136]()

### Image Processing

The `vl-processor.js` module is responsible for converting raw webcam frames into the specific tensor format required by the LFM2.5-VL model architecture.

```mermaid
graph LR
    A["WebcamFrame"] --> B["vl-processor.js"]
    B --> C["ResizeResolution"]
    C --> D["PixelNormalization"]
    D --> E["Patchification"]
    E --> F["Float32Tensors"]
    F --> G["vl-model.js"]
```

Sources: [examples/vl-webgpu-demo/README.md:136]()

## Build and Deployment

### Development Workflow

The application uses **Vite** as both a development server and production bundler [examples/vl-webgpu-demo/README.md:126-128]().

**Development commands**:
```bash
npm install          # Install dependencies from package.json [examples/vl-webgpu-demo/README.md:73]()
npm run dev          # Start dev server (typically http://localhost:5173) [examples/vl-webgpu-demo/README.md:78]()
```

**Production build**:
```bash
npm run build        # Creates optimized bundle in dist/ directory [examples/vl-webgpu-demo/README.md:100]()
```

Sources: [examples/vl-webgpu-demo/README.md:54-100](), [examples/vl-webgpu-demo/README.md:143-164]()

### Deployment Requirements

The application requires specific HTTP headers to enable `SharedArrayBuffer` and WebGPU features [examples/vl-webgpu-demo/README.md:121]().

| Header | Required Value |
|--------|---------------|
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Cross-Origin-Embedder-Policy` | `require-corp` |

**Important**: GitHub Pages does not support these headers, so alternative hosting (Nginx, Vercel, Netlify, or HuggingFace Spaces) is required [examples/vl-webgpu-demo/README.md:104-121]().

Sources: [examples/vl-webgpu-demo/README.md:98-122]()

## Model Format and Loading

### ONNX Model Structure

The **LFM2.5-VL-1.6B** model is executed using quantized ONNX weights [examples/vl-webgpu-demo/README.md:42]().

```mermaid
graph TD
    subgraph HF["HuggingFaceRepository"]
        W1["encoder.onnx"]
        W2["decoder_model_merged.onnx"]
    end
    
    subgraph ORT["ONNXRuntimeWeb"]
        S1["EncoderSession"]
        S2["DecoderSession"]
    end
    
    W1 -- "Loads" --> S1
    W2 -- "Loads" --> S2
    
    subgraph Logic["vl-model.js"]
        L1["ProcessImagePatches"]
        L2["AutoregressiveGeneration"]
    end
    
    S1 --> L1
    L1 --> S2
    S2 --> L2
    L2 -- "NextToken" --> S2
```

Sources: [examples/vl-webgpu-demo/README.md:5](), [examples/vl-webgpu-demo/README.md:135]()

### Browser Requirements

- **WebGPU Support**: Requires a modern browser like Chrome or Edge (version 113+) [examples/vl-webgpu-demo/README.md:7]().
- **Offline Capability**: Once the model is cached via the browser's Cache API, the application works without an internet connection [examples/vl-webgpu-demo/README.md:51]().

Sources: [examples/vl-webgpu-demo/README.md:7-51]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo hexgrad/kokoro · page 7 Demo Applications · fetched 2026-11-25 -->

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/app.py](demo/app.py)
- [kokoro.js/demo/README.md](kokoro.js/demo/README.md)

</details>



This document provides an overview of the demonstration applications included with kokoro TTS. These applications showcase the system's capabilities across different deployment environments and provide reference implementations for both Python and JavaScript integrations.

For detailed information about the Python Gradio implementation, see [Python Demo](#7.1). For the JavaScript React implementation, see [JavaScript Demo](#7.2). For general usage patterns, see [Usage Guide](#3).

## Overview

Kokoro includes two primary demonstration applications that illustrate different deployment strategies and target audiences:

| Demo Type | Technology Stack | Target Environment | Primary Use Case |
|-----------|-----------------|-------------------|------------------|
| Python Demo | Gradio + PyTorch | Web app/HuggingFace Spaces | Interactive web interface with full features |
| JavaScript Demo | React + Vite + Transformers.js | Browser/Static hosting | Client-side TTS without server dependencies |

## Demo Application Architecture

```mermaid
graph TB
    subgraph "Python Demo (demo/app.py)"
        GRADIO["Gradio Interface"]
        KPIPELINE["KPipeline instances"]
        KMODEL["KModel instances"]
        SPACES["@spaces.GPU decorator"]
        VOICES_PY["Voice loading & management"]
    end
    
    subgraph "JavaScript Demo (kokoro.js/demo)"
        REACT["React Application"]
        VITE["Vite Build System"]
        KOKOROJS["kokoro-js library"]
        TRANSFORMERS["Transformers.js"]
        ONNX["ONNX Runtime"]
    end
    
    subgraph "Shared Resources"
        HFHUB["HuggingFace Hub Models"]
        VOICEDATA["Voice Data Files"]
        ONNXMODELS["onnx-community/Kokoro-82M-ONNX"]
    end
    
    subgraph "Deployment Targets"
        HFSPACES["HuggingFace Spaces"]
        STATICHOST["Static Hosting"]
        LOCALDEV["Local Development"]
    end
    
    GRADIO --> KPIPELINE
    GRADIO --> KMODEL
    KPIPELINE --> VOICES_PY
    KMODEL --> SPACES
    
    REACT --> KOKOROJS
    KOKOROJS --> TRANSFORMERS
    TRANSFORMERS --> ONNX
    
    KPIPELINE --> HFHUB
    KMODEL --> HFHUB
    KOKOROJS --> ONNXMODELS
    VOICES_PY --> VOICEDATA
    
    GRADIO --> HFSPACES
    GRADIO --> LOCALDEV
    REACT --> STATICHOST
    REACT --> LOCALDEV
```

Sources: [demo/app.py:1-182](), [kokoro.js/demo/README.md:1-57]()

## Implementation Comparison

The two demo applications implement different architectural patterns to achieve similar TTS functionality:

```mermaid
flowchart LR
    subgraph "Python Demo Flow"
        PYTEXT["Input Text"]
        PYPIPELINE["KPipeline.call()"]
        PYMODEL["KModel.forward()"]
        PYAUDIO["Audio Output"]
        PYGPU["@spaces.GPU"]
    end
    
    subgraph "JavaScript Demo Flow"
        JSTEXT["Input Text"]
        JSKOKOROTTS["KokoroTTS.generate()"]
        JSTRANSFORMERS["Transformers.js"]
        JSAUDIO["Audio Output"]
        JSBROWSER["Browser APIs"]
    end
    
    PYTEXT --> PYPIPELINE
    PYPIPELINE --> PYMODEL
    PYMODEL --> PYGPU
    PYGPU --> PYAUDIO
    
    JSTEXT --> JSKOKOROTTS
    JSKOKOROTTS --> JSTRANSFORMERS
    JSTRANSFORMERS --> JSBROWSER
    JSBROWSER --> JSAUDIO
```

Sources: [demo/app.py:18-72](), [kokoro.js/demo/README.md:19-21]()

## Code Entity Mapping

### Python Demo Components

The Python demo implements several key functions that map to core kokoro functionality:

| Function | Purpose | Core Integration |
|----------|---------|------------------|
| `generate_first()` | Single audio generation | `KPipeline.__call__()`, `KModel.__call__()` |
| `generate_all()` | Streaming audio generation | Iterator over `KPipeline.__call__()` |
| `tokenize_first()` | Text tokenization preview | `KPipeline.__call__()` tokenization |
| `forward_gpu()` | GPU-accelerated inference | `@spaces.GPU` decorated `KModel.__call__()` |

The demo initializes models and pipelines at startup:

```mermaid
graph TB
    INIT["App Initialization"]
    MODELS["models = {gpu: KModel().to(device)}"]
    PIPELINES["pipelines = {lang_code: KPipeline()}"]
    VOICES["Voice loading for all CHOICES"]
    LEXICON["Custom lexicon entries"]
    
    INIT --> MODELS
    INIT --> PIPELINES
    PIPELINES --> VOICES
    PIPELINES --> LEXICON
    
    MODELS --> CUDA["CUDA_AVAILABLE check"]
    MODELS --> CPU["CPU fallback"]
    
    VOICES --> CHOICESDICT["CHOICES dictionary"]
    LEXICON --> KOKORO_PRONUNCIATION["kokoro pronunciation"]
```

Sources: [demo/app.py:8-13](), [demo/app.py:87-118]()

### JavaScript Demo Components

The JavaScript demo uses a different architecture focused on browser compatibility:

| Component | File | Purpose |
|-----------|------|---------|
| React App | `kokoro.js/demo/` | User interface framework |
| Vite | Build configuration | Module bundling and development server |
| kokoro-js | NPM package | Main TTS library |
| Transformers.js | Dependency | ONNX model execution |

Sources: [kokoro.js/demo/README.md:21](), [kokoro.js/demo/README.md:34-54]()

## Deployment Patterns

### HuggingFace Spaces Configuration

The JavaScript demo includes HuggingFace Spaces metadata for automatic deployment:

```mermaid
graph LR
    METADATA["HF Spaces Metadata"]
    SDK["sdk: static"]
    MODELS["models: onnx-community/Kokoro-82M-ONNX"]
    HEADERS["CORS Headers"]
    DEPLOYMENT["Automatic Deployment"]
    
    METADATA --> SDK
    METADATA --> MODELS
    METADATA --> HEADERS
    METADATA --> DEPLOYMENT
    
    HEADERS --> COEP["cross-origin-embedder-policy"]
    HEADERS --> COOP["cross-origin-opener-policy"]
    HEADERS --> CORP["cross-origin-resource-policy"]
```

Sources: [kokoro.js/demo/README.md:1-17]()

### Local Development Setup

Both demos support local development with different requirements:

| Demo | Dependencies | Build Steps | Dev Server |
|------|-------------|-------------|------------|
| Python | `kokoro`, `gradio`, `spaces` | Import and run | `python app.py` |
| JavaScript | Node.js, npm | `npm i && npm run build` | `npm run dev` |

Sources: [demo/app.py:1-7](), [kokoro.js/demo/README.md:27-56]()

## Voice Management Integration

Both demos integrate with kokoro's voice system but use different approaches:

```mermaid
graph TB
    subgraph "Python Voice Management"
        CHOICES_PY["CHOICES dictionary"]
        PIPELINE_LOAD["pipeline.load_voice()"]
        VOICE_PACK["Voice pack loading"]
        REF_S["Reference audio selection"]
    end
    
    subgraph "JavaScript Voice Management"
        VOICES_JS["voices.js module"]
        KOKOROTTS_VOICES["KokoroTTS voice loading"]
        BROWSER_CACHE["Browser caching"]
        ONNX_VOICES["ONNX voice models"]
    end
    
    CHOICES_PY --> PIPELINE_LOAD
    PIPELINE_LOAD --> VOICE_PACK
    VOICE_PACK --> REF_S
    
    VOICES_JS --> KOKOROTTS_VOICES
    KOKOROTTS_VOICES --> BROWSER_CACHE
    BROWSER_CACHE --> ONNX_VOICES
```

Sources: [demo/app.py:87-118](), [kokoro.js/demo/README.md:12]()

The Python demo supports 24 voice options across American and British English variants, while the JavaScript demo leverages the ONNX model format for browser compatibility. Both implementations provide similar user experiences despite their different underlying architectures.

---


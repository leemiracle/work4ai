<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 4 Deployment Frameworks · fetched 2026-11-26 -->

# Deployment Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This document provides an overview of the three primary deployment frameworks used to run LFM models across different platforms: **llama.cpp** for local and server deployment, **LEAP SDK** for mobile devices, and **WebGPU with ONNX Runtime** for browser-based inference. Each framework is optimized for specific deployment targets and uses different model formats and runtime architectures.

For detailed implementation guides, see:
- [llama.cpp Local Inference](#4.1) — Guide to using llama.cpp and llama-server for local AI inference, including GGUF format, quantization options, and API usage.
- [LEAP Edge SDK](#4.2) — Comprehensive guide to LEAP SDK for deploying LFM models on mobile devices (Android and iOS).
- [WebGPU Browser Deployment](#4.3) — Guide to running LFM models entirely in-browser using WebGPU, ONNX Runtime, and Transformers.js.

Sources: [README.md:1-147]()

## Deployment Stack Architecture

The repository implements three parallel deployment pipelines, each tailored to specific platform requirements and code-level abstractions:

```mermaid
graph TB
    subgraph "Model Sources"
        HF["HuggingFace Hub<br/>huggingface.co/LiquidAI"]
    end
    
    subgraph "Model Formats"
        GGUF["GGUF Files<br/>Quantized weights<br/>Q4_0, Q8_0, etc"]
        BUNDLE["Model Bundles<br/>.bundle format<br/>iOS/Android"]
        ONNX["ONNX Models<br/>WebGPU-optimized<br/>Graph format"]
    end
    
    subgraph "Inference Runtimes"
        LLAMA_CPP["llama-liquid-audio-cli<br/>ModelDownloader<br/>LFM2AudioWrapper"]
        LEAP_RT["LEAP Runtime<br/>LeapSDK framework<br/>Native mobile"]
        ONNX_RT["ONNX Runtime Web<br/>Transformers.js<br/>WebGPU backend"]
    end
    
    subgraph "Application Layer"
        CLI["CLI Tools<br/>invoice-parser<br/>audio-transcription-cli"]
        AGENTS["AI Agents<br/>flight-search-assistant<br/>localcowork<br/>home-assistant"]
        MOBILE["Mobile Apps<br/>LeapChat<br/>Telco Triage<br/>SloganApp"]
        WEB["Browser Apps<br/>audio-webgpu-demo<br/>vl-webgpu-demo<br/>hand-voice-racer"]
    end
    
    HF --> GGUF
    HF --> BUNDLE
    HF --> ONNX
    
    GGUF --> LLAMA_CPP
    BUNDLE --> LEAP_RT
    ONNX --> ONNX_RT
    
    LLAMA_CPP --> CLI
    LLAMA_CPP --> AGENTS
    LEAP_RT --> MOBILE
    ONNX_RT --> WEB
```

Sources: [README.md:1-147](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]()

## Model Format and Runtime Mapping

Each deployment framework requires models in specific formats, optimized for the target runtime environment:

| Framework | Model Format | File Extension | Quantization Support | Typical Size Range |
|-----------|--------------|----------------|---------------------|-------------------|
| llama.cpp | GGUF | `.gguf` | Q4_0, Q4_K_M, Q8_0, F16 | 700MB - 8GB |
| LEAP SDK | Model Bundle | `.bundle` | Built-in (Q4) | 500MB - 2GB |
| ONNX Runtime | ONNX Graph | `.onnx` | Q4, INT8 | 600MB - 3GB |

### Format Characteristics

**GGUF (GPT-Generated Unified Format)**
- Memory-mapped file format for fast loading [README.md:32-45]().
- Used for high-performance local inference in CLI and desktop apps like `invoice-parser` [README.md:37-37]().
- Primary format for `llama.cpp` integrations [README.md:38-38]().

**Model Bundle (.bundle)**
- Optimized format for the [LEAP Edge SDK](https://leap.liquid.ai/docs/edge-sdk/overview) [README.md:61-61]().
- Designed for mobile hardware acceleration on iOS and Android [README.md:59-61]().
- Used by the `Telco Triage` reference app and `LeapChat` [README.md:67-84]().

**ONNX (Open Neural Network Exchange)**
- Cross-platform graph representation used via ONNX Runtime Web [README.md:48-48]().
- Enables zero-install, browser-based inference via WebGPU [README.md:48-50]().
- Used for `LFM2.5-Audio-1.5B-ONNX` and vision demos [examples/audio-webgpu-demo/README.md:52-52](), [examples/vl-webgpu-demo/README.md:42-42]().

Sources: [README.md:32-47](), [README.md:48-72](), [README.md:61-61](), [examples/vl-webgpu-demo/README.md:42-45]()

## Framework Overview

### llama.cpp

C++-based inference engine providing the foundation for local AI. It is utilized in two primary modes within this repository, interfacing via `ModelDownloader` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]() and `LFM2AudioWrapper` [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-21]():

```mermaid
graph LR
    subgraph "llama.cpp Integration Modes"
        GGUF_FILE["GGUF Model File"]
        
        subgraph "Server Mode"
            LLAMA_SERVER["llama-server<br/>Binary executable<br/>OpenAI-compatible API"]
            HTTP["HTTP Client<br/>requests/httpx"]
        end
        
        subgraph "Library Mode"
            LLAMA_LIB["LFM2AudioWrapper<br/>llama-cpp-python<br/>Direct inference"]
        end
        
        APP_SERVER["Application<br/>invoice-parser<br/>flight-search-assistant<br/>localcowork"]
        APP_LIB["Application<br/>audio-transcription-cli"]
    end
    
    GGUF_FILE --> LLAMA_SERVER
    GGUF_FILE --> LLAMA_LIB
    LLAMA_SERVER --> HTTP
    HTTP --> APP_SERVER
    LLAMA_LIB --> APP_LIB
```

- **Server Mode:** Provides a REST API compatible with OpenAI's format. Used by `invoice-parser` [README.md:37-37]() and `localcowork` [README.md:41-41]().
- **Library Mode:** Direct Python integration via `LFM2AudioWrapper` [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-21]() and `llama-cpp-python`. Used by the `audio-transcription-cli` for real-time speech-to-text [README.md:38-38]().

Sources: [README.md:33-43](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-21]()

### LEAP SDK

Mobile-optimized framework for deploying LFM models on Android and iOS. The goal is to make Small Language Model (SLM) deployment as easy as calling a cloud API [README.md:61-61]().

- **Android:** Built with Kotlin, supporting apps like `LeapChat`, `LeapKoogAgent`, and `VLM Example` [README.md:67-73]().
- **iOS:** Built with Swift/SwiftUI, including the advanced `Telco Triage` support assistant [README.md:79-84]().
- **WebAssembly:** Supports browser-based on-device voice assistants via Wasm [README.md:57-57]().

For details, see [LEAP Edge SDK](#4.2).

Sources: [README.md:59-85]()

### WebGPU and ONNX Runtime

Enables zero-install applications running LFM models directly in the browser via WebGPU and ONNX Runtime Web [README.md:48-48]().

- **Privacy:** Data never leaves the device [examples/vl-webgpu-demo/README.md:48-48]().
- **Real-time Performance:** Low latency for video captioning and audio conversation [examples/vl-webgpu-demo/README.md:49-49](), [examples/audio-webgpu-demo/README.md:41-43]().
- **Demos:** Includes `LFM2.5-VL-1.6B` live video captioning and `LFM2.5-Audio-1.5B` for speech/TTS [README.md:53-54]().

For details, see [WebGPU Browser Deployment](#4.3).

Sources: [README.md:48-58](), [examples/vl-webgpu-demo/README.md:40-52]()

## Framework Selection Guide

| Consideration | llama.cpp | LEAP SDK | WebGPU/ONNX |
|--------------|-----------|----------|-------------|
| **Target Platform** | Desktop, Server, CLI | Android, iOS | Modern browsers (Chrome/Edge) |
| **GPU Support** | CUDA, Metal, Vulkan | CoreML, NNAPI | WebGPU |
| **Model Format** | GGUF | .bundle | ONNX |
| **Primary Language** | Python / C++ | Kotlin / Swift | JavaScript / TypeScript |
| **Connectivity** | Full Offline | Full Offline | Offline after cache |

### Decision Tree

```mermaid
graph TD
    START["Select Deployment<br/>Framework"]
    
    PLATFORM{"Target<br/>Platform?"}
    MOBILE{"Mobile App?"}
    SERVER{"Desktop/CLI<br/>or Server?"}
    BROWSER{"Web Browser?"}
    
    LLAMA["llama-liquid-audio-cli"]
    LEAP["LeapSDK"]
    WEBGPU["ONNX Runtime Web"]
    
    START --> PLATFORM
    PLATFORM -->|"Mobile"| MOBILE
    PLATFORM -->|"Desktop/Server"| SERVER
    PLATFORM -->|"Web Browser"| BROWSER
    
    MOBILE --> LEAP
    SERVER --> LLAMA
    BROWSER --> WEBGPU
```

Sources: [README.md:31-85](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18-23]()

## Performance and Latency

Runtime performance is influenced by quantization and hardware acceleration:
- **llama.cpp:** Leverages Metal on Mac and CUDA on NVIDIA for high-throughput inference [README.md:43-44]().
- **LEAP SDK:** Optimized for mobile NPU/GPU, enabling real-time streaming on edge devices [README.md:61-61]().
- **WebGPU:** Uses browser-native GPU access, avoiding network round-trips for real-time video/audio processing [examples/vl-webgpu-demo/README.md:49-49]().

Sources: [README.md:43-44](), [README.md:61-61](), [examples/vl-webgpu-demo/README.md:46-52]()

---


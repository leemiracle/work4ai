<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM-V · page 4 Deployment and APIs · fetched 2026-11-26 -->

# Deployment and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a high-level overview of the deployment options and API interfaces available for the MiniCPM-V and MiniCPM-o model series. The repository supports a wide range of serving methods, from local Python scripts and Gradio demos to high-performance streaming servers and edge-optimized mobile applications.

For specific implementation details, refer to the child pages linked in each section.

## Deployment Options Overview

MiniCPM models are designed for "ultra-efficient" deployment across diverse hardware. The ecosystem supports several high-performance backends and community-driven deployment paths:

*   **Cloud & Server-side**: High-throughput serving via [vLLM](https://github.com/vllm-project/vllm/pull/23586), [SGLang](https://github.com/sgl-project/sglang/pull/9610), and [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory/pull/9022).
*   **Local & CPU**: Efficient inference on consumer hardware using [llama.cpp](https://github.com/ggml-org/llama.cpp/pull/15575) and [Ollama](https://github.com/ollama/ollama/pull/12078).
*   **Mobile & Edge**: Specialized support for iOS (iPhone/iPad), Android, and HarmonyOS, utilizing on-device NPU/GPU acceleration.

For details, see [Deployment Options Overview](#4.1).

Sources: [README.md:29-32](), [README.md:59-61](), [docs/minicpm_v4dot5_en.md:19-19]()

## Python API and Gradio Demos

The repository provides direct Python interfaces and interactive web demos for rapid prototyping. The core inference logic is often encapsulated in classes like `MiniCPMVChat`, `MiniCPMV2_5`, and `MiniCPMV2_6`.

```mermaid
graph LR
    subgraph "Python Interface"
        A[chat.py] --> B[MiniCPMV2_6 Class]
        A --> C[MiniCPMV2_5 Class]
        A --> D[OmniLMM12B Class]
    end

    subgraph "Web Demos"
        E[web_demo_2.6.py] --> B
        F[web_demo_2.5.py] --> C
    end

    B --> G[AutoModel.chat]
    C --> G
    D --> H[OmniLMMForCausalLM]
```

These demos support features like multi-image input, video understanding, and multi-GPU inference using `accelerate` for device mapping.

For details, see [Python API and Gradio Demos](#4.2).

Sources: [chat.py:163-163](), [chat.py:186-186](), [chat.py:86-86](), [README_zh.md:68-68]()

## Streaming API Server

For real-time applications, particularly the omnimodal **MiniCPM-o** series, a FastAPI-based `model_server.py` is provided. This server handles full-duplex interactions where input and output streams (video, audio, text, speech) do not block each other.

### Server Architecture
```mermaid
graph TB
    subgraph "FastAPI Server"
        A["model_server.py"] --> B["StreamManager"]
        B --> C["VadOptions"]
    end

    subgraph "Endpoints"
        D["/chat/completions (REST)"]
        E["/ws/stream (WebSocket)"]
    end

    subgraph "Omni-modal Logic"
        B --> F["minicpmo_model.init_tts"]
        B --> G["vad_utils.VadOptions"]
    end

    D --> A
    E --> A
```

The server supports session management, Voice Activity Detection (VAD), and integration with a Vue.js frontend for live multimodal "calls."

For details, see [Streaming API Server](#4.3).

Sources: [docs/api.md:7-16](), [docs/api.md:166-168](), [README.md:34-34]()

## CPU and Edge Deployment

MiniCPM-V 4.6 and 4.5 are highly optimized for edge devices. Through the use of **GGUF** formats and frameworks like **llama.cpp**, models can run efficiently on mobile CPUs and GPUs.

*   **iOS/iPadOS**: Native apps are available that leverage the unified 3D-Resampler for high-FPS video understanding on mobile hardware.
*   **Ollama**: One-click deployment for local models on Mac, Linux, and Windows.

For details, see [CPU and Edge Deployment](#4.4).

Sources: [README.md:32-32](), [README.md:60-61](), [docs/minicpm_v4dot5_en.md:10-10]()

## Quantization and Optimization

To reduce memory footprint and improve Time-to-First-Token (TTFT), the repository supports various quantization methods:
*   **Standard Quantization**: `int4`, `int8` (via BitsAndBytes).
*   **Format-Specific**: `GGUF` for llama.cpp, `AWQ` for high-throughput GPU serving.
*   **Techniques**: Intra-ViT early compression in MiniCPM-V 4.6 reduces visual encoding costs by over 50%.

| Method | Target Hardware | Key Benefit |
| :--- | :--- | :--- |
| **INT4** | Mobile/Consumer GPU | Significant VRAM reduction |
| **GGUF** | CPU / Apple Silicon | Portability and local speed |
| **AWQ** | Data Center GPU | High throughput serving |

For details, see [Quantization and Optimization](#4.5).

Sources: [README.md:32-32](), [docs/minicpm_v4dot5_en.md:19-19](), [README_zh.md:59-59]()

---


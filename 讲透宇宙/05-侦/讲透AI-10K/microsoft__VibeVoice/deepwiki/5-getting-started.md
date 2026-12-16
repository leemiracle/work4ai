<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeVoice · page 5 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/web/index.html](demo/web/index.html)
- [pyproject.toml](pyproject.toml)

</details>



This page serves as the entry point for new users to the VibeVoice ecosystem. It provides a high-level overview of system requirements and the primary installation paths for different model variants, including ASR, TTS, and the new Streaming ASR capabilities [README.md:27-71]().

VibeVoice is a family of frontier voice AI models, including **VibeVoice-ASR-7B** for long-form recognition, **VibeVoice-ASR-Streaming-7B** for real-time transcription, and **VibeVoice-Realtime-0.5B** for streaming synthesis [README.md:51-71]().

---

## Prerequisites

To run VibeVoice models effectively, ensure your environment meets these technical specifications.

### Hardware Requirements
| Component | Requirement | Notes |
|-----------|-------------|-------|
| **GPU** | NVIDIA GPU (16GB+ VRAM) | Required for 7B ASR models and low-latency Realtime TTS. |
| **Python** | 3.10+ | Required by `pyproject.toml` [pyproject.toml:13](). |
| **OS** | Linux (Recommended) | Best support for Docker and vLLM deployment. |

### Core Software Dependencies
The project relies on several key libraries defined in the package configuration [pyproject.toml:19-39]():
*   `torch`: Primary deep learning framework.
*   `transformers >= 4.51.3`: Model loading and backbone LLM execution.
*   `diffusers`: Manages the diffusion head generation process.
*   `fastapi` & `uvicorn`: Powers the streaming service backends.
*   `ffmpeg`: System-level dependency required for audio loading and processing.

**Sources**: [pyproject.toml:13-39](), [README.md:51-58]()

---

## Installation Paths

VibeVoice supports multiple installation workflows depending on your target model and deployment scale. For detailed, step-by-step commands, see [Installation and Setup](#5.1).

### 1. Direct Python Installation
Best for research, local experimentation, and standard ASR/TTS inference.
*   **Base Install**: `pip install -e .` [pyproject.toml:54-56]()
*   **Realtime TTS Extras**: `pip install -e .[streamingtts]` [pyproject.toml:42-45]()
*   **Requirement**: Manual installation of `flash-attn` is highly recommended for performance.

### 2. Docker & vLLM (Production ASR)
Recommended for high-throughput ASR deployment using the vLLM engine.
*   **Container**: `nvcr.io/nvidia/pytorch:25.12-py3` (for ASR) or `24.07-py3` (for Realtime TTS).
*   **Plugin**: Uses a custom vLLM plugin registered via entry points to enable multimodal support [pyproject.toml:47-48]().
*   **Capability**: Provides OpenAI-compatible APIs for long-form and streaming transcription [README.md:38-39]().

### 3. Google Colab (Zero Setup)
The fastest way to test **VibeVoice-Realtime-0.5B**.
*   Uses a pre-configured notebook to clone the repo, install dependencies via `uv`, and launch a public tunnel.
*   For details, see [Quick Start with Colab](#5.2).

**Sources**: [pyproject.toml:42-56](), [README.md:27-44]()

---

## System Orientation

The following diagrams bridge the gap between high-level system concepts and the actual code entities you will interact with.

### ASR System Mapping (Code vs. Concept)
This diagram shows how the ASR capabilities map to specific classes and entry points in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ASR["Long-form ASR (60 min)"]
        Streaming["Streaming ASR (Real-time)"]
        Diarization["Who is speaking?"]
        Hotwords["Customized Hotwords"]
    end

    subgraph "Code Entity Space (vibevoice package)"
        InferenceClass["VibeVoiceASRInference"]
        StreamingDemo["vibevoice_asr_streaming_fastapi_demo.py"]
        ConfigClass["VibeVoiceASRConfig"]
        vLLMPlugin["vllm_plugin:register_vibevoice"]
    end

    ASR --> InferenceClass
    Streaming --> StreamingDemo
    Diarization --> InferenceClass
    Hotwords --> ConfigClass
    vLLMPlugin --> InferenceClass
```

### Realtime TTS System Mapping
This diagram illustrates the relationship between the streaming service and its underlying components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        StreamingTTS["Low-latency Streaming TTS"]
        Voices["Multilingual Voices"]
    end

    subgraph "Code Entity Space (vibevoice package)"
        Service["StreamingTTSService"]
        Processor["VibeVoiceTokenizerProcessor"]
        WebUI["demo/web/index.html"]
        VoiceFiles["voices/streaming_model/*.pt"]
    end

    StreamingTTS --> Service
    Voices --> VoiceFiles
    Service --> Processor
    WebUI --> Service
```

**Sources**: [pyproject.toml:47-48](), [README.md:27-71](), [demo/web/index.html:1-4]()

---

## Next Steps

*   **Ready to install?** Proceed to [Installation and Setup](#5.1) for environment-specific commands.
*   **Want a quick demo?** Check out [Quick Start with Colab](#5.2) to run the model in your browser immediately.
*   **Looking for ASR details?** Visit the [VibeVoice-ASR](#3) landing page for 7B model documentation, including the new streaming variant [README.md:27]().
*   **Interested in TTS?** See the [VibeVoice-Realtime TTS](#4) section for synthesis details and experimental voice support [README.md:42]().

**Sources**: [README.md:62-71]()

---


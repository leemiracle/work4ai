<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 5 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/gradio_main.py
- apps/ui_constants.py
- apps/ui_utils.py
- apps/web_stream.py
- client/client.html
- src/vieneu/assets/voices_v3_turbo.json
- src/vieneu_utils/url_extract.py

</details>



VieNeu-TTS provides three primary interfaces designed for different technical needs: an interactive **Gradio Web UI** for experimentation and multi-speaker conversation, a **Streaming Web Server** for real-time GGUF inference on CPUs, and a **Python SDK** for programmatic integration.

For detailed documentation on each interface, see the child pages:
- [Gradio Web UI](#5.1) — Interactive features, voice cloning, and multi-speaker conversation mode.
- [Streaming Web Server](#5.2) — FastAPI-based SSE streaming for GGUF models.
- [Python SDK Usage](#5.3) — Programmatic usage via the `Vieneu` factory.

## Interface Overview

| Interface | Primary File | Backend Target | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Gradio Web UI** | `apps/gradio_main.py` | GPU / CPU / XPU | Interactive testing, voice cloning, podcasting. |
| **Streaming Server** | `apps/web_stream.py` | GGUF (CPU) | Real-time web applications, low-latency CPU inference. |
| **Python SDK** | `src/vieneu/factory.py` | All Backends | Programmatic integration, batch scripts, automation. |

**Sources:** [apps/gradio_main.py:12-46](), [apps/web_stream.py:17-37](), [src/vieneu/factory.py:7-12]()

## Interface Architecture

The following diagram bridges the **Natural Language Space** (User Inputs) to the **Code Entity Space** (Classes and Functions) across the three interfaces.

```mermaid
graph TB
    subgraph "User Interaction Space"
        WebUI["Gradio Web UI<br/>(apps/gradio_main.py)"]
        StreamServer["FastAPI Stream Server<br/>(apps/web_stream.py)"]
        SDK["Python SDK<br/>(Vieneu Factory)"]
    end

    subgraph "Interface Logic (Code Entities)"
        SynthesizeSpeech["synthesize_speech()<br/>(gradio_main.py)"]
        SynthesizeConv["synthesize_conversation()<br/>(gradio_main.py)"]
        AudioGen["audio_generator()<br/>(web_stream.py)"]
        SDKInfer["Vieneu.infer()<br/>(factory.py)"]
    end

    subgraph "Core Backend (Code Entities)"
        V3Turbo["V3TurboVieNeuTTS<br/>(v3_turbo.py)"]
        Standard["VieNeuTTS<br/>(standard.py)"]
        Fast["FastVieNeuTTS<br/>(fast.py)"]
        GGUF["GGUF Inference<br/>(standard.py)"]
    end

    WebUI --> SynthesizeSpeech
    WebUI --> SynthesizeConv
    StreamServer --> AudioGen
    SDK --> SDKInfer

    SynthesizeSpeech --> V3Turbo
    SynthesizeSpeech --> Fast
    AudioGen --> GGUF
    SDKInfer --> Standard
    SDKInfer --> V3Turbo
```

**Sources:** [apps/gradio_main.py:122-132](), [apps/web_stream.py:187-209](), [src/vieneu/factory.py:15-88]()

## Gradio Web UI

The Gradio interface serves as the primary tool for end-users and researchers. It provides a unified dashboard to switch between model generations (v1, v2, v3 Turbo) and execution devices (CPU, CUDA, MPS, XPU) [apps/gradio_main.py:67-92]().

Key capabilities include:
- **Voice Cloning**: Instant cloning from 3-5s audio samples [apps/ui_utils.py:122-134]().
- **Conversation Mode**: Script-based multi-speaker synthesis for podcast or dialogue generation [apps/gradio_main.py:128-129]().
- **Emotion Support**: Experimental support for emotion tags like `[cười]` or `[thở dài]` in v3 Turbo [apps/gradio_main.py:72-76]().
- **Dynamic Optimization**: Toggle for LMDeploy (GPU) or ONNX (CPU) acceleration [apps/gradio_main.py:191-200]().

For details, see [Gradio Web UI](#5.1).

**Sources:** [apps/gradio_main.py:72-111](), [apps/ui_utils.py:122-134]()

## Streaming Web Server

The streaming server is a lightweight FastAPI application optimized for GGUF models running on consumer CPUs [apps/web_stream.py:17-37](). It utilizes Server-Sent Events (SSE) to deliver audio chunks as they are generated.

Key components:
- **GGUF Selection**: Pre-configured support for Q4 and Q8 quantized models [apps/web_stream.py:17-33]().
- **HTML Client**: A standalone `client.html` providing a modern interface for URL text extraction and real-time playback [client/client.html:1-120]().
- **URL Extraction**: Integrated `extract_text_from_url` utility to pull content from news articles for synthesis [src/vieneu_utils/url_extract.py:8-59]().

For details, see [Streaming Web Server](#5.2).

**Sources:** [apps/web_stream.py:6-13](), [apps/web_stream.py:187-209](), [src/vieneu_utils/url_extract.py:8-59]()

## Python SDK

The SDK is the programmatic foundation of the project, exposed via the `Vieneu` factory function. It allows developers to integrate VieNeu-TTS into their own applications with minimal boilerplate.

```mermaid
graph LR
    subgraph "SDK Methods (factory.py)"
        Infer["infer()<br/>Full Audio"]
        InferStream["infer_stream()<br/>Generator"]
        InferBatch["infer_batch()<br/>Parallel"]
        VoiceOps["list_preset_voices()<br/>get_preset_voice()"]
    end

    subgraph "Usage Patterns"
        Script["Simple Scripts"]
        App["Custom Apps"]
        Worker["Background Workers"]
    end

    Script --> Infer
    App --> InferStream
    Worker --> InferBatch
```

**Sources:** [src/vieneu/factory.py:15-88](), [apps/web_stream.py:151-183]()

Key SDK features:
- **Unified API**: Identical method signatures regardless of whether the backend is ONNX, PyTorch, GGUF, or Remote API [src/vieneu/factory.py:15-88]().
- **Voice Management**: APIs for resolving preset voices from `voices.json` or `voices_v3_turbo.json` [src/vieneu/assets/voices_v3_turbo.json:1-16]().
- **Batch Processing**: Native support for processing multiple sentences in parallel on GPU backends.

For details, see [Python SDK Usage](#5.3).

**Sources:** [src/vieneu/factory.py:15-88](), [src/vieneu/assets/voices_v3_turbo.json:1-16]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo QwenAudio/CosyVoice · page 4 Serving Runtimes · fetched 2026-11-19 -->

# Serving Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [runtime/python/fastapi/client.py](runtime/python/fastapi/client.py)
- [runtime/python/fastapi/server.py](runtime/python/fastapi/server.py)
- [runtime/python/grpc/client.py](runtime/python/grpc/client.py)
- [runtime/python/grpc/cosyvoice.proto](runtime/python/grpc/cosyvoice.proto)
- [runtime/python/grpc/server.py](runtime/python/grpc/server.py)
- [webui.py](webui.py)

</details>



CosyVoice provides multiple deployment interfaces to suit different use cases, ranging from interactive exploration to high-throughput production environments. These interfaces wrap the core `AutoModel` [cosyvoice/cli/cosyvoice.py:25-25]() to expose text-to-speech capabilities via Web, REST, and gRPC protocols.

### Runtime Architecture Overview

The codebase supports three primary entry points for inference:
1.  **Gradio WebUI**: A feature-rich interface for human evaluation and testing of all inference modes.
2.  **FastAPI REST Server**: A Python-based HTTP server supporting streaming responses for easy integration with web applications.
3.  **gRPC Server**: A high-performance RPC interface defined by Protobuf, suitable for microservices and low-latency internal communication.

For production workloads requiring maximum efficiency, CosyVoice also supports the **Triton Inference Server** with **TensorRT-LLM** acceleration.

#### Runtime Entity Mapping
The following diagram illustrates how external requests map to internal `AutoModel` methods and serving components.

```mermaid
graph TD
    subgraph "External Interface"
        A["Web Browser / Gradio"]
        B["HTTP Client (REST)"]
        C["gRPC Client"]
    end

    subgraph "Serving Components"
        D["webui.py"]
        E["fastapi/server.py"]
        F["grpc/server.py"]
    end

    subgraph "Natural Language Space to Code Entity Space"
        G["AutoModel.inference_sft"]
        H["AutoModel.inference_zero_shot"]
        I["AutoModel.inference_cross_lingual"]
        J["AutoModel.inference_instruct"]
    end

    A --> D
    B --> E
    C --> F

    D --> G
    D --> H
    D --> I
    D --> J

    E --> G
    E --> H
    E --> I
    E --> J

    F --> G
    F --> H
    F --> I
    F --> J
```
**Sources:** [webui.py:96-115](), [runtime/python/fastapi/server.py:46-81](), [runtime/python/grpc/server.py:39-60]()

---

### Gradio WebUI
The `webui.py` script provides a graphical interface for interacting with CosyVoice. It supports all four primary inference modes: `预训练音色` (SFT), `3s极速复刻` (Zero-shot), `跨语种复刻` (Cross-lingual), and `自然语言控制` (Instruct) [webui.py:29-29]().

Key features include:
*   **Mode Selection**: Dynamic instruction updates based on the selected mode [webui.py:46-47]().
*   **Audio Controls**: Support for both file uploads and direct microphone recording for prompt audio [webui.py:138-139]().
*   **Streaming**: Real-time audio playback using Gradio's streaming components [webui.py:145-145]().
*   **Seed Management**: Reproducibility control via manual seed input or random generation [webui.py:38-43]().

**Sources:** [webui.py:29-145]()

---

### Python Runtimes: FastAPI & gRPC
CosyVoice includes lightweight Python-based servers for programmatic access. These runtimes are ideal for rapid deployment and testing in Python-centric environments.

| Runtime | Protocol | Key Files | Capabilities |
| :--- | :--- | :--- | :--- |
| **FastAPI** | HTTP/REST | `runtime/python/fastapi/server.py` | Supports `StreamingResponse` with PCM `int16` audio chunks [runtime/python/fastapi/server.py:40-43](). |
| **gRPC** | Protobuf | `runtime/python/grpc/server.py`, `cosyvoice.proto` | Uses `stream Response` for efficient binary audio delivery [runtime/python/grpc/cosyvoice.proto:7-7](). |

For implementation details, endpoint definitions, and client examples, see **[Python Runtimes: FastAPI & gRPC](#4.1)**.

**Sources:** [runtime/python/fastapi/server.py:19-22](), [runtime/python/grpc/server.py:34-39](), [runtime/python/grpc/cosyvoice.proto:1-43]()

---

### Triton & TensorRT-LLM Runtime
For large-scale production deployments, CosyVoice provides a high-performance stack based on NVIDIA Triton Inference Server. This runtime optimizes the model pipeline using TensorRT-LLM for the LLM stage and TensorRT for the Flow Matching and Vocoder stages.

#### Production Pipeline Mapping
This diagram shows the disaggregated architecture used in the Triton runtime to achieve low latency.

```mermaid
graph LR
    subgraph "Triton Model Repository"
        LLM["LLM (TensorRT-LLM)"]
        FM["Flow Matching (TensorRT)"]
        VOC["Vocoder (TensorRT)"]
        ST["Speech Tokenizer (ONNX)"]
        SE["Speaker Embedding (ONNX)"]
    end

    Input["Text / Prompt Audio"] --> SE
    Input --> ST
    SE --> LLM
    ST --> LLM
    LLM --> FM
    FM --> VOC
    VOC --> Output["PCM Audio"]
```
**Sources:** [README.md:32-32](), [requirements.txt:33-35]()

For details on Docker deployment, engine building, and performance benchmarks, see **[Triton Inference Server & TensorRT-LLM Runtime](#4.2)**.

**Sources:** [README.md:32-32](), [requirements.txt:33-35]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 6 ONNX Backend · fetched 2026-11-12 -->

# ONNX Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app_onnx.py
- infer_onnx.py
- onnx/export_hf_to_tts_onnx.py
- onnx/export_moss_tts_browser_onnx.py
- onnx_tts_runtime.py
- ort_cpu_runtime.py

</details>



The **ONNX Backend** provides a high-performance inference stack for MOSS-TTS-Nano that eliminates the dependency on PyTorch for production environments. This backend is designed for deployment on edge devices and servers where low latency and minimal resource overhead are critical. It consists of an export pipeline that converts HuggingFace models into optimized ONNX sub-graphs, a native `onnxruntime` implementation for autoregressive generation, and a web adapter for seamless integration into the FastAPI application.

### Architecture Overview

The ONNX backend replaces the `torch`-based `NanoTTSService` with an `OnnxTtsRuntime` that manages model execution via `onnxruntime`.

Title: ONNX Backend Component Relationship
```mermaid
graph TD
    subgraph "Export Pipeline"
        A["export_hf_to_tts_onnx.py"] --> B["ONNX Sub-graphs"]
        B --> C["Shared Weights (.data)"]
    end

    subgraph "Runtime Layer"
        D["OnnxTtsRuntime"] --> E["OrtCpuRuntime"]
        E --> F["ONNX Sessions"]
        F --> G["KV-Cache Management"]
    end

    subgraph "Interface Layer"
        H["app_onnx.py"] --> D
        I["infer_onnx.py"] --> D
    end

    C -.-> F
```
Sources: [onnx/export_hf_to_tts_onnx.py:1-20](), [onnx_tts_runtime.py:1-30](), [app_onnx.py:42-61]()

---

### 6.1 ONNX Model Export
The export process decomposes the monolithic transformer into specialized sub-graphs to optimize for different stages of the generation process (prefill vs. decoding).

*   **Pipeline**: Uses `export_hf_to_tts_onnx.py` to orchestrate the conversion of both the TTS model and the Audio Tokenizer (Codec).
*   **Sub-graphs**: Generates five specific graphs: `prefill`, `decode_step`, `local_decoder`, `local_cached_step`, and `local_fixed_sampled_frame`.
*   **Weight De-duplication**: To reduce disk footprint and memory usage, shared weights are extracted into `moss_tts_global_shared.data` and `moss_tts_local_shared.data`.
*   **Graph Patching**: Includes specialized logic for RoPE (Rotary Positional Embeddings) and KV-cache flattening to ensure compatibility with `onnxruntime`.

For details, see [ONNX Model Export](#6.1).

Sources: [onnx/export_hf_to_tts_onnx.py:147-166](), [onnx/export_moss_tts_browser_onnx.py:85-116]()

---

### 6.2 ONNX Runtime Layer
The runtime layer implements the complex two-level autoregressive generation loop (Text-to-Audio and Audio-to-Waveform) using `onnxruntime` sessions.

*   **OrtCpuRuntime**: A low-level class that manages ONNX sessions, execution providers (CPU/CUDA), and the internal generation state including KV-caches and sampling.
*   **OnnxTtsRuntime**: A high-level interface that handles asset management, HuggingFace auto-downloads, and the full synthesis pipeline. It coordinates inter-chunk pause insertion and reference audio encoding.
*   **Streaming**: Implements `CodecStreamingDecodeSession` for real-time audio playback, allowing audio to be emitted before the entire sequence is generated.

For details, see [ONNX Runtime Layer (OrtCpuRuntime & OnnxTtsRuntime)](#6.2).

Title: Runtime Code Entity Mapping
```mermaid
graph LR
    subgraph "onnx_tts_runtime.py"
        RUNTIME["OnnxTtsRuntime"]
    end

    subgraph "ort_cpu_runtime.py"
        ORT["OrtCpuRuntime"]
        SESS["CodecStreamingDecodeSession"]
        SAMP["_sample_from_scores"]
    end

    RUNTIME -- "calls" --> ORT
    ORT -- "manages" --> SESS
    ORT -- "uses" --> SAMP
```
Sources: [onnx_tts_runtime.py:230-250](), [ort_cpu_runtime.py:137-179](), [ort_cpu_runtime.py:734-760]()

---

### 6.3 ONNX Inference Scripts & Web App
The ONNX backend is exposed through CLI tools and a specialized version of the web application.

*   **infer_onnx.py**: A standalone script for testing ONNX inference. It supports various sampling modes (`greedy`, `fixed`, `full`) and streaming flags.
*   **app_onnx.py**: Adapts the existing FastAPI web application to use the ONNX backend. It uses the `OnnxNanoTTSServiceAdapter` to monkeypatch the UI and handle request management via `OnnxRequestRuntimeManager`.
*   **Execution Providers**: Allows users to select between `cpu` and `cuda` (if `onnxruntime-gpu` is installed) via the `--execution-provider` flag.

For details, see [ONNX Inference Scripts & Web App](#6.3).

Title: Web Application Integration
```mermaid
graph TD
    subgraph "app_onnx.py"
        ADAPT["OnnxNanoTTSServiceAdapter"]
        MGR["OnnxRequestRuntimeManager"]
    end

    subgraph "onnx_tts_runtime.py"
        ONNX_RT["OnnxTtsRuntime"]
    end

    subgraph "infer_onnx.py"
        CLI["main()"]
    end

    ADAPT -- "wraps" --> ONNX_RT
    CLI -- "instantiates" --> ONNX_RT
    MGR -- "allocates threads for" --> ADAPT
```
Sources: [app_onnx.py:42-75](), [infer_onnx.py:151-180](), [app_onnx.py:314-340]()

---


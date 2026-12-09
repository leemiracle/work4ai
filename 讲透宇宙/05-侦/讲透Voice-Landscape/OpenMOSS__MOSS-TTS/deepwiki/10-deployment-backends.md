<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 10 Deployment Backends · fetched 2026-12-09 -->

# Deployment Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [moss_tts_delay/processing_moss_tts_delay_with_codec.py](moss_tts_delay/processing_moss_tts_delay_with_codec.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)
- [scripts/fuse_moss_tts_delay_with_codec.py](scripts/fuse_moss_tts_delay_with_codec.py)

</details>



The MOSS-TTS family supports three primary inference backends designed to cover the spectrum from research and development to high-throughput production serving and edge deployment. While the PyTorch backend serves as the reference implementation for all models, specialized backends like `llama.cpp` and `SGLang` provide significant optimizations for specific hardware and scale requirements.

### Backend Overview

| Backend | Primary Use Case | Key Features | Supported Architectures |
| :--- | :--- | :--- | :--- |
| **PyTorch** | Research, Fine-tuning, Reference | Full feature support, native `transformers` integration | All |
| **llama.cpp** | Edge Deployment, Low VRAM | GGUF quantization, Torch-free, C++ performance | `MossTTSDelay`, `MossTTSLocal` |
| **SGLang** | High-throughput Serving | 3x throughput, fused model/codec, REST API | `MossTTSDelay` |

Sources: [README.md:38-43](), [README.md:106-110]()

---

### Inference Flow and System Architecture

The following diagram illustrates how the different backends bridge the gap between high-level Python processing and low-level execution entities.

**Backend Execution Architecture**
```mermaid
graph TD
    subgraph "Python_Entry_Points"
        A["AutoModel.from_pretrained"]
        B["MossTTSDelayModel"]
        C["MossTTSRealtimeStreamingSession"]
    end

    subgraph "Backends"
        direction TB
        PT["PyTorch (Eager/SDPA/FlashAttn2)"]
        LC["llama.cpp (GGUF + ONNX/TRT)"]
        SG["SGLang (Fused Model + Codec)"]
    end

    subgraph "Code_Entities"
        PT_C["moss_tts_delay/modeling_moss_tts_delay.py"]
        LC_C["moss-tts-llama-cpp CLI"]
        SG_C["scripts/fuse_moss_tts_delay_with_codec.py"]
    end

    A --> PT
    B --> PT
    C --> PT
    
    PT --> PT_C
    LC --> LC_C
    SG --> SG_C
```
Sources: [README.md:106-110](), [moss_tts_delay/modeling_moss_tts_delay.py:1-20](), [scripts/fuse_moss_tts_delay_with_codec.py:24-29]()

---

### 1. llama.cpp (Torch-Free Inference)
The `llama.cpp` backend enables lightweight, PyTorch-free deployment. It utilizes the GGUF format for the LLM backbone and couples it with an ONNX Runtime or TensorRT implementation for the audio tokenizer (Cat). This path is highly optimized for consumer hardware, allowing an 8B model to fit within 8GB of VRAM.

*   **Weight Pipeline**: Uses `extract_weights.py` to decompose the model into backbone, embeddings, and LM heads.
*   **Quantization**: Supports various GGUF formats including `Q4_K_M`, `Q5_K_M`, `Q6_K`, and `Q8_0`.
*   **Bridge**: Implements a C bridge for multi-head decoding required by the delay pattern.

For implementation details, see [llama.cpp Backend](#10.1) and [Weight Conversion and Quantization](#10.2).

Sources: [README.md:38-43](), [README_zh.md:40-45]()

---

### 2. SGLang (High-throughput Serving)
For production environments requiring massive concurrency, MOSS-TTS integrates with SGLang. This backend achieves approximately **3x faster** generation throughput compared to the standard PyTorch implementation.

*   **Fused Architecture**: The `fuse_moss_tts_delay_with_codec.py` script merges the language model and the audio codec into a single computational graph.
*   **Processor**: Uses `MossTTSDelayWithCodecProcessor` to handle the unified token space.
*   **API**: Provides a standard `/generate` REST endpoint accepting JSON payloads.

For setup and API reference, see [SGLang High-throughput Serving](#10.3).

**SGLang Fusing Logic**
```mermaid
graph LR
    subgraph "Source_Components"
        LM["Qwen3 Backbone"]
        CD["Cat Codec"]
    end

    subgraph "Fusing_Process"
        FS["fuse_moss_tts_delay_with_codec.py"]
    end

    subgraph "Deployed_Entity"
        FM["Fused MossTTSDelay Model"]
        PR["MossTTSDelayWithCodecProcessor"]
    end

    LM --> FS
    CD --> FS
    FS --> FM
    FS --> PR
```
Sources: [scripts/fuse_moss_tts_delay_with_codec.py:18-30](), [moss_tts_delay/processing_moss_tts_delay_with_codec.py:14-33]()

---

### 3. PyTorch (Reference Backend)
The PyTorch backend is the primary interface for development. It supports multiple attention backends, including FlashAttention 2, SDPA, and Eager mode, automatically selected based on hardware capabilities.

*   **Key Class**: `MossTTSDelayModel` [moss_tts_delay/modeling_moss_tts_delay.py]().
*   **Streaming**: `MossTTSRealtimeProcessor` [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25]() manages the complex interleaved text/audio token buffers for real-time sessions.

Sources: [README.md:63-67](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-45]()

---


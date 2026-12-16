<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 2 Inference and Generation · fetched 2026-11-12 -->

# Inference and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py
- gradio_demo.py
- inference.py

</details>



This document provides an overview of the inference and generation capabilities in MOSS-TTSD. The system implements multiple execution paths optimized for different use cases, from local batch processing to real-time streaming and accelerated production deployments.

For detailed documentation of specific inference methods, see child pages: [Local Batch Inference](#2.1), [Streaming Inference](#2.2), [Web Interface](#2.3), [API Batch Processing](#2.4), [SGLang Accelerated Inference](#2.5), and [Generation Utilities and Core Processing](#2.6).

## Inference Execution Paths

MOSS-TTSD implements several distinct inference execution paths that share core generation logic but differ in orchestration, memory management, and output delivery.

**Inference Execution Paths Architecture**

```mermaid
graph TB
    subgraph "Path 1: Local Batch CLI"
        LocalEntry["inference.py"]
        LocalWorker["_worker_main()<br/>inference.py:115-179"]
        LocalLoad["_load_model_and_processor()<br/>inference.py:25-58"]
        LocalFlush["_flush_batch()<br/>inference.py:61-112"]
        LocalRun["run_infer_batch()<br/>generation_utils.py"]
    end
    
    subgraph "Path 2: Web UI"
        WebEntry["gradio_demo.py"]
        WebBackend["load_backend()<br/>gradio_demo.py:117-147"]
        WebInfer["generate_audio()<br/>gradio_demo.py"]
        WebRole["Role Audio Mode<br/>(Up to 5 speakers)"]
    end
    
    subgraph "Path 3: SGLang Accelerated"
        SGLEntry["request_sglang_generation.py"]
        SGLServer["SGLang Server<br/>--delay-pattern flag"]
        SGLFuse["Fused Model<br/>fuse_moss_tts_delay_with_codec.py"]
        SGLClient["MossTTSDelayWithCodecProcessor"]
    end
    
    subgraph "Shared Core Components"
        PrepSample["prepare_sample()<br/>generation_utils.py"]
        TextNorm["normalize_text()<br/>generation_utils.py:12-76"]
        JSONLReader["streaming_jsonl_reader()<br/>generation_utils.py:79-108"]
        Sampling["resolve_sampling_args()<br/>generation_utils.py:194-218"]
    end
    
    LocalEntry --> LocalWorker
    LocalWorker --> LocalLoad
    LocalWorker --> JSONLReader
    LocalWorker --> PrepSample
    LocalWorker --> LocalFlush
    LocalFlush --> LocalRun
    
    WebEntry --> WebBackend
    WebBackend --> WebInfer
    WebInfer --> WebRole
    
    SGLEntry --> SGLClient
    SGLClient --> SGLServer
    SGLServer --> SGLFuse
    
    PrepSample --> TextNorm
    LocalWorker --> Sampling
```

Sources: [inference.py:25-179](), [gradio_demo.py:117-147](), [generation_utils.py:12-218]()

### Path 1: Local Batch Inference
The `inference.py` CLI tool is designed for high-throughput local generation. It supports multi-GPU distribution via `mp.spawn` [inference.py:228-238]() and implements an error-resilient batching strategy. If a batch fails, the system automatically falls back to per-sample inference to ensure maximum completion rates [inference.py:90-112]().
For details, see [Local Batch Inference](#2.1).

### Path 2: Streaming Inference
The streaming system utilizes `AudioIteratorStreamer` to provide progressive audio generation. This path is optimized for reducing Time-to-First-Audio (TTFA) by yielding chunks of audio as tokens are generated, rather than waiting for the entire sequence to complete.
For details, see [Streaming Inference](#2.2).

### Path 3: Web Interface
The `gradio_demo.py` tool provides a user-friendly interface for single and multi-speaker generation. It includes a "Role Audio Mode" supporting up to 5 speakers [gradio_demo.py:26-27]() and manages backend selection for SDPA or Flash Attention based on hardware capabilities [gradio_demo.py:90-114]().
For details, see [Web Interface](#2.3).

### Path 4: SGLang Accelerated Inference
For production environments requiring maximum performance, MOSS-TTSD supports SGLang acceleration. This involves a model fusion step [fuse_moss_tts_delay_with_codec.py:1-20]() to combine the TTS model and codec into a single computational graph, enabling up to 16x faster inference.
For details, see [SGLang Accelerated Inference](#2.5).

## Core Generation Pipeline

All local inference methods rely on the core processing utilities defined in `generation_utils.py`. This pipeline handles the transition from raw text and audio inputs to the structured tokens required by the `MossTTSDelay` model.

**Core Generation Data Flow**

```mermaid
graph LR
    subgraph "Input Layer"
        RawJSONL["JSONL Input<br/>(text, prompt_audio)"]
        Reader["streaming_jsonl_reader()<br/>generation_utils.py:79"]
    end

    subgraph "Preprocessing"
        Norm["normalize_text()<br/>generation_utils.py:12"]
        Prep["prepare_sample()<br/>generation_utils.py"]
        MergeTags["_merge_consecutive_speaker_tags()<br/>generation_utils.py:155"]
    end

    subgraph "Model Execution"
        BatchRun["run_infer_batch()<br/>generation_utils.py"]
        Model["MossTTSDelay Model<br/>(AutoModel)"]
        SamplingRes["resolve_sampling_args()<br/>generation_utils.py:194"]
    end

    subgraph "Output"
        WAV["Output WAV<br/>(32kHz)"]
        JSONL_Out["output.jsonl<br/>(metadata)"]
    end

    RawJSONL --> Reader
    Reader --> Prep
    Prep --> Norm
    Norm --> MergeTags
    MergeTags --> BatchRun
    BatchRun --> SamplingRes
    SamplingRes --> Model
    Model --> WAV
    Model --> JSONL_Out
```

Sources: [generation_utils.py:12-218](), [inference.py:132-178]()

### Text Normalization and Speaker Tagging
The system employs a rigorous text normalization pipeline [generation_utils.py:12-76]() that:
- Standardizes speaker tags (e.g., `[1]` to `[S1]`).
- Removes decorative characters and standardizes punctuation.
- Converts laughter patterns into special tokens like `[笑]` or `[laugh]`.
- Merges consecutive text segments belonging to the same speaker to optimize context [generation_utils.py:155-176]().

### Sampling and Configuration
Inference parameters are resolved through a priority chain [generation_utils.py:194-218]():
1. CLI arguments (highest priority).
2. `generation_config.json` found in the model directory.
3. Hardcoded fallbacks (e.g., `temperature=1.1`, `top_p=0.9`).

## Inference Method Comparison

| Method | Use Case | Performance | Hardware |
| :--- | :--- | :--- | :--- |
| **Local Batch** | Large-scale offline generation | High (Multi-GPU) | Local GPU (8GB+ VRAM) |
| **Streaming** | Real-time / Interactive | Low Latency | Local GPU |
| **Web UI** | Prototyping / Demos | Moderate | Local GPU |
| **SGLang** | Production / API Services | Extreme (16x) | Linux + NVIDIA GPU |
| **API Batch** | Cloud-based processing | Scalable | Network Access |

## Performance and Resource Requirements

- **VRAM**: The v1.0 architecture is optimized for long-form generation. Memory usage scales with context length, but the base model (8B parameters) requires approximately 16GB VRAM for comfortable inference of medium-length dialogues in `bf16` precision.
- **Attention Backend**: The system automatically detects and uses the most efficient attention implementation [gradio_demo.py:90-114](). `flash_attention_2` is preferred for speed, while `sdpa` serves as a robust fallback for various GPU architectures.
- **Audio Quality**: All inference paths target 32kHz output, reconstructed via the `MOSS-Audio-Tokenizer` [gradio_demo.py:23]().

Sources: [gradio_demo.py:22-25](), [gradio_demo.py:90-114](), [inference.py:21-22]()

---


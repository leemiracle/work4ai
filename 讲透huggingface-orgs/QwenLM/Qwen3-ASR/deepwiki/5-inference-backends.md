<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 5 Inference Backends · fetched 2026-11-18 -->

# Inference Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page documents the two inference backends available in Qwen3-ASR: **Transformers** and **vLLM**. These backends provide different trade-offs between ease of use, throughput, and feature support. Both backends share the same high-level `transcribe()` API but differ in initialization, performance characteristics, and advanced capabilities.

For information about the Python API for transcription, see [Core API](#4). For deployment patterns using these backends, see [Deployment](#9).

---

## Overview

Qwen3-ASR provides two inference backends that can be selected during model initialization:

| Backend | Initialization Method | Primary Use Case | Streaming Support | Relative Throughput |
|---------|----------------------|------------------|-------------------|---------------------|
| **Transformers** | `Qwen3ASRModel.from_pretrained()` | Development, single-GPU inference, prototyping | No | 1x (baseline) |
| **vLLM** | `Qwen3ASRModel.LLM()` | Production serving, high-concurrency, batch processing | Yes | Up to 2000x at 128 concurrency |

Both backends support:
- Batch inference with mixed audio formats (URLs, base64, NumPy arrays)
- Language auto-detection and forced language output
- Timestamp generation via `Qwen3ForcedAligner`
- GPU acceleration with FlashAttention 2

**Sources:** [README.md:97-143](), [README.md:146-207](), [README.md:208-283]()

---

## Backend Architecture

```mermaid
graph TB
    subgraph UserCode["User Code"]
        API["Qwen3ASRModel.transcribe()"]
    end
    
    subgraph Initialization["Initialization Methods"]
        TF_INIT["from_pretrained()<br/>Transformers Backend"]
        VLLM_INIT["LLM()<br/>vLLM Backend"]
    end
    
    subgraph TransformersBackend["Transformers Backend"]
        TF_LOADER["AutoModelForConditionalGeneration<br/>HuggingFace Transformers"]
        TF_INFERENCE["Standard PyTorch Forward Pass"]
        TF_MEMORY["Per-sample GPU Memory"]
    end
    
    subgraph vLLMBackend["vLLM Backend"]
        VLLM_ENGINE["vllm.LLM<br/>Optimized Engine"]
        VLLM_INFERENCE["PagedAttention + KV Cache<br/>Continuous Batching"]
        VLLM_MEMORY["Shared GPU Memory Pool"]
    end
    
    subgraph Features["Common Features"]
        BATCH["Batch Processing"]
        LANG["Language Detection/Forcing"]
        ALIGNER["Qwen3ForcedAligner<br/>Timestamp Generation"]
    end
    
    API --> TF_INIT
    API --> VLLM_INIT
    
    TF_INIT --> TF_LOADER
    TF_LOADER --> TF_INFERENCE
    TF_INFERENCE --> TF_MEMORY
    
    VLLM_INIT --> VLLM_ENGINE
    VLLM_ENGINE --> VLLM_INFERENCE
    VLLM_INFERENCE --> VLLM_MEMORY
    
    TF_INFERENCE --> BATCH
    VLLM_INFERENCE --> BATCH
    
    BATCH --> LANG
    LANG --> ALIGNER
    
    style TF_INIT fill:#f9f9f9
    style VLLM_INIT fill:#f9f9f9
```

**Figure 1: Backend Architecture and Initialization Paths**

The diagram shows how user code accesses both backends through a unified `transcribe()` API, but the underlying inference engines differ significantly in memory management and batching strategies.

**Sources:** [README.md:146-207](), [README.md:208-243]()

---

## Transformers Backend

The Transformers backend uses standard PyTorch and HuggingFace Transformers for model loading and inference. It is the simplest backend to set up and is recommended for development, experimentation, and single-GPU scenarios.

### Initialization

```mermaid
graph LR
    START["Qwen3ASRModel.from_pretrained()"] --> LOAD["AutoModelForConditionalGeneration.from_pretrained()"]
    LOAD --> CONFIG["Load config.json<br/>tokenizer_config.json"]
    CONFIG --> WEIGHTS["Load safetensors weights"]
    WEIGHTS --> DEVICE["Move to device_map"]
    DEVICE --> ALIGNER{"forced_aligner<br/>specified?"}
    ALIGNER -->|Yes| LOAD_ALIGNER["Load Qwen3ForcedAligner"]
    ALIGNER -->|No| READY
    LOAD_ALIGNER --> READY["Model Ready"]
    
    style START fill:#f9f9f9
    style READY fill:#e8f5e9
```

**Figure 2: Transformers Backend Initialization Flow**

**Sources:** [README.md:148-170](), [examples/example_qwen3_asr_transformers.py:127-141]()

### Configuration Parameters

The Transformers backend accepts standard HuggingFace parameters plus ASR-specific options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dtype` | `torch.dtype` | `torch.float32` | Model precision (use `torch.bfloat16` for efficiency) |
| `device_map` | `str` or `dict` | `"auto"` | GPU device placement (e.g., `"cuda:0"`) |
| `attn_implementation` | `str` | `"eager"` | Set to `"flash_attention_2"` for memory optimization |
| `max_inference_batch_size` | `int` | `32` | Maximum batch size; `-1` for unlimited |
| `max_new_tokens` | `int` | `256` | Maximum tokens to generate per sample |
| `forced_aligner` | `str` or `None` | `None` | Path to ForcedAligner model for timestamps |
| `forced_aligner_kwargs` | `dict` | `{}` | Initialization kwargs for ForcedAligner |

**Sources:** [README.md:154-161](), [examples/example_qwen3_asr_transformers.py:128-141]()

### Example Usage

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    attn_implementation="flash_attention_2",
    max_inference_batch_size=32,
    max_new_tokens=256,
)

results = model.transcribe(
    audio="https://example.com/audio.wav",
    language=None,  # Auto-detect
)
```

**Sources:** [README.md:148-170](), [examples/example_qwen3_asr_transformers.py:1-151]()

### Performance Characteristics

- **Throughput**: Baseline (1x reference)
- **Memory**: Allocates separate GPU memory per batch item
- **Latency**: Suitable for interactive workloads (single audio file)
- **Concurrency**: Limited by GPU memory; no request queuing
- **Best for**: Development, notebooks, single-user scenarios

**Sources:** [README.md:59]()

---

## vLLM Backend

The vLLM backend leverages the vLLM engine for high-throughput serving with optimized memory management, continuous batching, and streaming support. It achieves up to **2000x throughput** improvement for the 0.6B model at 128 concurrent requests.

### Installation Requirements

The vLLM backend requires additional dependencies:

```bash
pip install -U qwen-asr[vllm]
```

Or from source:

```bash
pip install -e ".[vllm]"
```

**Important**: vLLM uses multiprocessing. All code using `Qwen3ASRModel.LLM()` must be wrapped in `if __name__ == '__main__':` to avoid spawn errors.

**Sources:** [README.md:114-118](), [README.md:210]()

### Initialization

```mermaid
graph LR
    START["Qwen3ASRModel.LLM()"] --> GUARD{"Running in<br/>__main__?"}
    GUARD -->|No| ERROR["RuntimeError:<br/>spawn issue"]
    GUARD -->|Yes| ENGINE["vllm.LLM()<br/>Initialize Engine"]
    ENGINE --> PAGED["PagedAttention Setup<br/>KV Cache Allocation"]
    PAGED --> POOL["GPU Memory Pool<br/>gpu_memory_utilization"]
    POOL --> ALIGNER{"forced_aligner<br/>specified?"}
    ALIGNER -->|Yes| LOAD_ALIGNER["Load Qwen3ForcedAligner<br/>(separate model)"]
    ALIGNER -->|No| READY
    LOAD_ALIGNER --> READY["Model Ready"]
    
    style START fill:#f9f9f9
    style READY fill:#e1f5fe
    style ERROR fill:#ffebee
```

**Figure 3: vLLM Backend Initialization Flow with Safeguards**

**Sources:** [README.md:210-241](), [examples/example_qwen3_asr_vllm.py:131-143]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | Required | Model name or path |
| `gpu_memory_utilization` | `float` | `0.9` | Fraction of GPU memory for KV cache (0.0-1.0) |
| `max_inference_batch_size` | `int` | `128` | Maximum concurrent batch size; `-1` for unlimited |
| `max_new_tokens` | `int` | `4096` | Maximum tokens to generate per sample |
| `forced_aligner` | `str` or `None` | `None` | Path to ForcedAligner model |
| `forced_aligner_kwargs` | `dict` | `{}` | Initialization kwargs for ForcedAligner |

Additional vLLM-specific parameters can be passed directly (refer to vLLM documentation).

**Sources:** [README.md:217-228](), [examples/example_qwen3_asr_vllm.py:132-143]()

### Example Usage

```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        max_inference_batch_size=128,
        max_new_tokens=4096,
        forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
        forced_aligner_kwargs=dict(
            dtype=torch.bfloat16,
            device_map="cuda:0",
        ),
    )

    results = model.transcribe(
        audio=["audio1.wav", "audio2.wav"],
        language=["Chinese", "English"],
    )
```

**Sources:** [README.md:212-241](), [examples/example_qwen3_asr_vllm.py:131-152]()

### Performance Characteristics

- **Throughput**: Up to **2000x** higher than Transformers backend at 128 concurrency (0.6B model)
- **Memory**: Shared GPU memory pool with PagedAttention
- **Latency**: Optimized for batch processing and continuous serving
- **Concurrency**: Handles multiple requests efficiently via request queuing
- **Best for**: Production serving, API deployments, high-throughput scenarios

**Sources:** [README.md:59]()

---

## API Server Mode

The vLLM backend can be deployed as a standalone server using the `qwen-asr-serve` command. This provides OpenAI-compatible API endpoints.

```mermaid
graph TB
    CLI["qwen-asr-serve<br/>CLI Command"] --> VLLM_SERVER["vllm serve<br/>(wrapper)"]
    VLLM_SERVER --> ENGINE["vLLM Engine<br/>Continuous Batching"]
    
    subgraph Endpoints["HTTP Endpoints"]
        CHAT["/v1/chat/completions<br/>OpenAI Chat Format"]
        TRANSCRIBE["/v1/audio/transcriptions<br/>OpenAI Transcription API"]
    end
    
    ENGINE --> CHAT
    ENGINE --> TRANSCRIBE
    
    CLIENT["HTTP Client<br/>requests/openai SDK"] --> CHAT
    CLIENT --> TRANSCRIBE
    
    CHAT --> PARSE["parse_asr_output()<br/>Extract language & text"]
    
    style CLI fill:#f9f9f9
    style ENGINE fill:#e1f5fe
```

**Figure 4: vLLM Server Architecture with API Endpoints**

### Starting the Server

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.8 \
  --host 0.0.0.0 \
  --port 8000
```

Any arguments supported by `vllm serve` can be passed directly.

**Sources:** [README.md:243-247]()

### Client Example

```python
import requests
from qwen_asr import parse_asr_output

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    headers={"Content-Type": "application/json"},
    json={
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "audio_url",
                        "audio_url": {
                            "url": "https://example.com/audio.wav"
                        },
                    }
                ],
            }
        ]
    },
    timeout=300,
)

content = response.json()['choices'][0]['message']['content']
language, text = parse_asr_output(content)
```

**Sources:** [README.md:249-283]()

---

## Streaming Inference

Streaming inference is **only available with the vLLM backend**. It allows real-time transcription of audio as it is being spoken, with configurable chunk sizes.

### Limitations

- **No batch inference**: Streaming processes one audio input at a time
- **No timestamps**: `return_time_stamps` must be `False`
- **vLLM only**: Not supported by Transformers backend

### Streaming Flow

```mermaid
sequenceDiagram
    participant Client
    participant Model as "Qwen3ASRModel (vLLM)"
    participant Engine as "vLLM Streaming Engine"
    
    Client->>Model: transcribe(audio, stream=True)
    Model->>Model: Split audio into chunks<br/>(500ms/1s/2s/4s)
    
    loop For each chunk
        Model->>Engine: Process audio chunk
        Engine->>Engine: Generate tokens
        Engine-->>Model: Yield partial result
        Model-->>Client: Yield TranscriptionResult<br/>(partial text)
    end
    
    Engine-->>Model: Final result
    Model-->>Client: Yield TranscriptionResult<br/>(complete text)
```

**Figure 5: Streaming Inference Sequence**

**Sources:** [README.md:285-287]()

### Usage

Streaming inference is demonstrated in detail in the streaming examples and CLI demo. For practical usage:

```bash
qwen-asr-demo-streaming \
  --asr-model-path Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.9 \
  --host 0.0.0.0 \
  --port 8000
```

This launches a Flask-based web UI with real-time microphone transcription. Configurable chunk sizes: 500ms, 1s, 2s, 4s.

**Sources:** [README.md:433-445]()

---

## Backend Comparison Summary

```mermaid
graph TB
    subgraph Decision["When to Use Each Backend"]
        DEV["Development & Testing"]
        PROD["Production Serving"]
        STREAM["Real-time Streaming"]
        BATCH["High-concurrency Batching"]
    end
    
    subgraph Transformers["Transformers Backend"]
        TF_PRO["✓ Simple setup<br/>✓ Standard PyTorch<br/>✓ Good for prototyping"]
        TF_CON["✗ Lower throughput<br/>✗ No streaming<br/>✗ Limited concurrency"]
    end
    
    subgraph vLLM["vLLM Backend"]
        VLLM_PRO["✓ 2000x throughput<br/>✓ Streaming support<br/>✓ Continuous batching<br/>✓ OpenAI-compatible API"]
        VLLM_CON["✗ Extra dependencies<br/>✗ Requires __main__ guard<br/>✗ More complex setup"]
    end
    
    DEV --> TF_PRO
    PROD --> VLLM_PRO
    STREAM --> VLLM_PRO
    BATCH --> VLLM_PRO
    
    TF_PRO --> TF_CON
    VLLM_PRO --> VLLM_CON
```

**Figure 6: Decision Tree for Backend Selection**

### Quick Selection Guide

| Scenario | Recommended Backend | Rationale |
|----------|---------------------|-----------|
| Jupyter notebook exploration | Transformers | Simple setup, no multiprocessing requirements |
| Single audio file transcription | Transformers | Sufficient performance, easier debugging |
| Batch processing <10 files | Transformers | Adequate throughput, simpler code |
| Production API server | vLLM | High throughput, OpenAI compatibility |
| Real-time streaming | vLLM | Only backend with streaming support |
| High concurrency (>10 requests) | vLLM | 2000x throughput at 128 concurrency |

**Sources:** [README.md:59](), [README.md:97-143]()

---

## Code Mapping Reference

For developers working with the codebase, here are the key code entities for each backend:

### Transformers Backend
- Initialization: [examples/example_qwen3_asr_transformers.py:128-141]()
- Usage examples: [examples/example_qwen3_asr_transformers.py:74-146]()
- Documentation: [README.md:146-207]()

### vLLM Backend
- Initialization: [examples/example_qwen3_asr_vllm.py:132-143]()
- Usage examples: [examples/example_qwen3_asr_vllm.py:78-148]()
- Server deployment: [README.md:243-247]()
- Client integration: [README.md:249-283]()
- Documentation: [README.md:208-283]()

### Streaming
- Demo implementation: [README.md:433-445]()
- Limitations: [README.md:285-287]()

**Sources:** [examples/example_qwen3_asr_transformers.py](), [examples/example_qwen3_asr_vllm.py](), [README.md]()

---


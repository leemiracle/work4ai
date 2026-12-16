<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 6 Inference Serving · fetched 2026-11-19 -->

# Inference Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



This page documents the inference serving infrastructure in KTransformers. It covers server architecture, backend types, request processing pipelines, and deployment configurations for production serving of large language models using CPU-GPU heterogeneous computing.

For detailed information on specific serving features, see:
- Multi-concurrency implementation: [balance_serve Multi-Concurrency](#6.1)
- KV cache management: [Prefix Cache System](#6.2)
- Distributed inference: [Multi-GPU Inference](#6.3)
- Optimization guidelines: [Performance Tuning](#6.4)
- Long context support: [Long Context Inference](#6.5)

For integration with the SGLang serving framework, see [SGLang Integration](#4.3).

## Architecture Overview

### Three-Layer Serving Architecture

KTransformers implements a three-layer serving architecture designed to handle concurrent inference requests by offloading heavy Mixture-of-Experts (MoE) computations to the CPU while keeping attention and "hot" experts on the GPU.

```mermaid
graph TB
    subgraph "Layer_1_Server[Layer 1: Server Layer]"
        MainPy["ktransformers/server/main.py"]
        APIEndpoint["/v1/chat/completions<br/>/v1/completions"]
        RESTHandler["FastAPI Request Handler"]
    end
    
    subgraph "Layer_2_Scheduler[Layer 2: Scheduler Layer]"
        RequestQueue["Request Queue<br/>FCFS ordering"]
        ContinuousBatcher["Continuous Batcher<br/>form_batch()"]
        KVCacheAlloc["KV Cache Allocator<br/>allocate_kv_slots()"]
        ThreeLayerCache["3-Layer Cache<br/>GPU/CPU/Disk"]
    end
    
    subgraph "Layer_3_Engine[Layer 3: Inference Engine]"
        BackendSwitch{"backend_type param"}
        KTBackend["ktransformers backend<br/>Single request"]
        BSBackend["balance_serve backend<br/>Multi-concurrent"]
        
        GPUOps["GPU Operators<br/>FlashInfer attention<br/>Hot experts"]
        CPUOps["CPU Operators<br/>kt-kernel MoE<br/>CPUInfer threads"]
    end
    
    MainPy --> APIEndpoint
    APIEndpoint --> RESTHandler
    RESTHandler --> RequestQueue
    RequestQueue --> ContinuousBatcher
    ContinuousBatcher --> KVCacheAlloc
    KVCacheAlloc --> ThreeLayerCache
    ThreeLayerCache --> BackendSwitch
    
    BackendSwitch -->|"--backend_type ktransformers"| KTBackend
    BackendSwitch -->|"--backend_type balance_serve"| BSBackend
    
    KTBackend --> GPUOps
    KTBackend --> CPUOps
    BSBackend --> GPUOps
    BSBackend --> CPUOps
```

**Sources:** [doc/en/balance-serve.md:20-26](), [doc/en/install.md:173-186]()

The architecture consists of:

1.  **Server Layer** ([ktransformers/server/main.py:1-150]()): Handles user requests and serves the OpenAI-compatible API.
2.  **Scheduler Layer**: Manages task scheduling and requests orchestration. Supports continuous batching by organizing queued requests into batches in a First-Come-First-Serve (FCFS) manner and sending them to the inference engine [doc/en/balance-serve.md:25-25]().
3.  **Inference Engine Layer**: Executes model inference using heterogeneous CPU-GPU computing via either `ktransformers` (single-concurrency) or `balance_serve` (multi-concurrency) backends.

## Server Entry Point

### Main Server Script

The main server entry point is `ktransformers/server/main.py`. This script:
- Parses command-line arguments.
- Initializes the model with operator injection rules from YAML files [doc/en/balance-serve.md:118-118]().
- Loads quantized weights from GGUF format or Safetensors [doc/en/balance-serve.md:116-117]().
- Creates the inference engine (either `ktransformers` or `balance_serve` backend).
- Exposes OpenAI-compatible API endpoints via FastAPI.

### Server Module Structure

```mermaid
graph TB
    MainPy["ktransformers/server/main.py<br/>Entry point and CLI argument parser"]
    
    ModelInit["Model Initialization"]
    YAMLRules["YAML Optimization Rules<br/>--optimize_config_path"]
    WeightLoad["Weight Loader<br/>--gguf_path directory"]
    
    EngineFactory{"Engine Factory"}
    KTEngine["KTransformers Engine<br/>Single-concurrency"]
    BSEngine["Balance Serve Engine<br/>Multi-concurrency<br/>C++ scheduler"]
    
    FastAPIServer["FastAPI Server<br/>--port parameter"]
    ChatEndpoint["/v1/chat/completions"]
    CompletionEndpoint["/v1/completions"]
    
    MainPy --> ModelInit
    ModelInit --> YAMLRules
    ModelInit --> WeightLoad
    ModelInit --> EngineFactory
    
    EngineFactory -->|"backend_type='ktransformers'"| KTEngine
    EngineFactory -->|"backend_type='balance_serve'"| BSEngine
    
    MainPy --> FastAPIServer
    FastAPIServer --> ChatEndpoint
    FastAPIServer --> CompletionEndpoint
    
    KTEngine -.-> ChatEndpoint
    BSEngine -.-> ChatEndpoint
```

**Sources:** [doc/en/install.md:176-186](), [doc/en/balance-serve.md:113-140]()

### Command-Line Parameters

| Parameter | Description | Default | Required |
| :--- | :--- | :--- | :--- |
| `--port` | HTTP server port | 10002 | No |
| `--model_path` | Path to model config directory (must be local path) | - | Yes |
| `--gguf_path` | Path to directory containing GGUF quantized weight files | - | Yes |
| `--optimize_config_path` | YAML file defining operator injection rules and device placement | - | Yes |
| `--backend_type` | Backend engine: `ktransformers` (single) or `balance_serve` (multi-concurrent) | `ktransformers` | No |
| `--cpu_infer` | Number of CPU worker threads for expert computation | - | Yes |
| `--max_new_tokens` | Maximum tokens to generate per request | 1024 | No |
| `--chunk_size` | Maximum tokens processed per engine run (chunked prefill) | 256 | No |
| `--cache_lens` | Total KV cache length allocated by scheduler (tokens) | 32768 | No |
| `--max_batch_size` | Maximum concurrent requests (balance_serve only) | 1 | No |
| `--force_think` | Force DeepSeek-R1 to output reasoning tokens | False | No |

**Important Constraints:**
- Since v0.2.4, `--model_path` **MUST** be a local directory containing configuration files; Hugging Face online links are not supported for the server [doc/en/balance-serve.md:136-136]().
- `--max_batch_size` is only supported by the `balance_serve` backend [doc/en/balance-serve.md:131-131]().

**Sources:** [doc/en/install.md:176-186](), [doc/en/balance-serve.md:113-140](), [doc/en/balance-serve.md:136-140]()

## Backend Types

KTransformers supports two backend engines with different concurrency models:

### ktransformers Backend (Single-Concurrency)

The original single-request-at-a-time backend suitable for:
- Interactive single-user scenarios (e.g., `local_chat.py`).
- Development and debugging.
- Maximum per-request throughput with minimal latency for one user.

**Invocation:** `--backend_type ktransformers` [doc/en/balance-serve.md:134-134]()

### balance_serve Backend (Multi-Concurrency)

Introduced in v0.2.4, this backend supports high-performance asynchronous concurrent scheduling implemented in C++ [doc/en/balance-serve.md:6-7]().

**Key Features:**
- **Continuous Batching**: Organizes queued requests into batches in an FCFS manner [doc/en/balance-serve.md:25-25]().
- **Chunked Prefill**: Breaks large prompts into chunks for incremental processing [doc/en/balance-serve.md:24-24]().
- **Variable Batch Size CUDA Graph**: Implemented via `custom_flashinfer` to reduce memory and padding overhead [doc/en/balance-serve.md:17-17]().
- **Throughput Gains**: Improved overall throughput by approximately 130% under 4-way concurrency in benchmarks [doc/en/balance-serve.md:18-18]().

**Build Requirements:**
To enable `balance_serve`, users must set `USE_BALANCE_SERVE=1` during installation [doc/en/install.md:119-119]().

**Sources:** [doc/en/balance-serve.md:1-31](), [doc/en/balance-serve.md:113-141](), [doc/en/install.md:119-125]()

## Request Processing Flow

### Sequence Diagram: balance_serve Multi-Concurrency

```mermaid
sequenceDiagram
    participant Client
    participant MainPy["Server<br/>ktransformers/server/main.py"]
    participant Scheduler["C++ Scheduler<br/>csrc/ components"]
    participant Engine["Inference Engine<br/>balance_serve backend"]
    participant FlashInfer["GPU: FlashInfer Operators<br/>custom_flashinfer"]
    participant CPUInfer["CPU: CPUInfer Thread Pool<br/>kt-kernel workers"]
    participant KVCache["KV Cache Manager<br/>3-layer GPU/CPU/Disk"]
    
    Client->>MainPy: POST /v1/chat/completions
    MainPy->>Scheduler: enqueue_request(messages, temperature, top_p)
    
    Note over Scheduler,KVCache: Prefill Phase (Chunked)
    Scheduler->>Scheduler: form_batch(max_batch_size=4)
    Scheduler->>KVCache: allocate_kv_slots(batch_size * max_new_tokens)
    
    loop For each chunk_size=256 tokens
        Scheduler->>Engine: run_prefill(batch, chunk_size)
        Engine->>FlashInfer: mla_attention(chunk, compressed_kv)
        FlashInfer->>KVCache: store_compressed_kv()
        Engine->>CPUInfer: compute_moe_experts()
        CPUInfer-->>Engine: expert_outputs
        Engine-->>Scheduler: chunk_complete
    end
    
    Note over Scheduler,KVCache: Decode Phase (Auto-regressive)
    loop Until EOS or max_new_tokens
        Scheduler->>Engine: run_decode(batch)
        Engine->>KVCache: fetch_kv(position_ids)
        Engine->>FlashInfer: attention_with_kv_cache()
        Engine->>CPUInfer: route_to_experts()
        CPUInfer-->>Engine: expert_results
        Engine->>KVCache: append_new_kv()
        Engine-->>Scheduler: generated_token_batch
        Scheduler-->>MainPy: stream_tokens
        MainPy-->>Client: SSE: data: {"choices": [...]}
    end
    
    Scheduler->>KVCache: release_slots(request_id)
    MainPy-->>Client: SSE: data: [DONE]
```

**Sources:** [doc/en/balance-serve.md:20-26](), [doc/en/balance-serve.md:7-8](), [doc/en/balance-serve.md:16-17]()

## Key Serving Concepts

### Continuous Batching
The scheduler manages task scheduling and request orchestration by organizing queued requests into batches in a First-Come-First-Serve (FCFS) manner and sending them to the inference engine [doc/en/balance-serve.md:25-25]().

### Chunked Prefill
The inference engine supports chunked prefill, allowing large prompts to be processed in segments defined by `--chunk_size` [doc/en/balance-serve.md:24-24](), [doc/en/balance-serve.md:132-132]().

### 3-Layer Prefix Cache
KTransformers supports prefix cache reuse using a 3-layer scheme (GPU-CPU-Disk) [README.md:37-37]().
- **GPU**: Highest performance, lowest capacity.
- **CPU**: Medium performance, large capacity.
- **Disk**: High capacity, used for long-term storage.

For configuration details, see [Prefix Cache System](#6.2).

## Launching an Inference Server

### Multi-Concurrency Server (balance_serve Backend)

For production deployments with concurrent request handling:

```bash
# Install dependencies
sudo apt install libtbb-dev libssl-dev libcurl4-openssl-dev libaio1 libaio-dev libfmt-dev libgflags-dev zlib1g-dev patchelf
# Build with balance_serve support
USE_BALANCE_SERVE=1 bash ./install.sh

# Run the server
python ktransformers/server/main.py \
  --port 10002 \
  --model_path /path/to/local_config_dir \
  --gguf_path /path/to/gguf_weights \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --max_batch_size 4 \
  --backend_type balance_serve \
  --force_think
```

**Sources:** [doc/en/balance-serve.md:86-105](), [doc/en/balance-serve.md:113-124]()

## Model-Specific Configurations

### DeepSeek-R1 / V3
DeepSeek-R1 and V3 are supported on single (24GB VRAM) or multi-GPU setups.
- **Rule**: Use `DeepSeek-V3-Chat-serve.yaml` or `DeepSeek-V3-Chat-fp8-linear-ggml-experts-serve.yaml` for hybrid quantization [doc/zh/DeepseekR1_V3_tutorial_zh.md:139-139]().
- **Force Think**: Use `--force_think` to ensure R1 outputs reasoning tags [doc/en/balance-serve.md:137-137]().
- **Long Context**: Supports up to 139K context for R1 in 24GB VRAM using FP8 kernels [README.md:43-43]().

### LLaMA 4 (Experimental)
LLaMA 4 models (Scout 17B-16E and Maverick 17B-128E) are experimentally supported via the `support-llama4` branch using the `balance_serve` backend [doc/en/llama4.md:3-5]().
- **Requirement**: `transformers >= 4.51.0` [doc/en/llama4.md:125-125]().
- **Rule**: Use `Llama4-serve.yaml` [doc/en/llama4.md:95-95]().

### MiniMax-M2.5
MiniMax-M2.5 is supported with native FP8 precision and day-0 support [README.md:22-22]().

## Related Documentation

- **[balance_serve Multi-Concurrency](#6.1)**: Detailed scheduler implementation and continuous batching.
- **[Prefix Cache System](#6.2)**: 3-layer KV cache architecture.
- **[Multi-GPU Inference](#6.3)**: Layer distribution and transfer maps for distributed inference.
- **[Performance Tuning](#6.4)**: Optimization guidelines and benchmarking methodologies.
- **[Long Context Inference](#6.5)**: Support for 128K-1M tokens with sparse attention.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/text-generation-inference · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autodocs.yaml](.github/workflows/autodocs.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/openapi.json](docs/openapi.json)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/architecture.md](docs/source/architecture.md)
- [docs/source/basic_tutorials/gated_model_access.md](docs/source/basic_tutorials/gated_model_access.md)
- [docs/source/conceptual/quantization.md](docs/source/conceptual/quantization.md)
- [docs/source/installation_amd.md](docs/source/installation_amd.md)
- [docs/source/installation_inferentia.md](docs/source/installation_inferentia.md)
- [docs/source/installation_intel.md](docs/source/installation_intel.md)
- [docs/source/installation_nvidia.md](docs/source/installation_nvidia.md)
- [docs/source/installation_tpu.md](docs/source/installation_tpu.md)
- [docs/source/multi_backend_support.md](docs/source/multi_backend_support.md)
- [docs/source/quicktour.md](docs/source/quicktour.md)
- [docs/source/reference/api_reference.md](docs/source/reference/api_reference.md)
- [integration-tests/neuron/test_implicit_env.py](integration-tests/neuron/test_implicit_env.py)
- [update_doc.py](update_doc.py)

</details>



This document provides a high-level introduction to Text Generation Inference (TGI), its architecture, and core capabilities. For detailed information about specific components, see the following pages:
- System Architecture details: [System Architecture](#2)
- Model implementation specifics: [Model Implementation](#3)
- Advanced optimization features: [Advanced Features](#4)
- Multi-backend hardware support: [Multi-Backend Support](#5)
- Deployment guides: [Deployment](#6)

## What is Text Generation Inference

Text Generation Inference (TGI) is a production-ready toolkit for deploying and serving Large Language Models (LLMs). Written primarily in Rust (router/launcher) and Python (model server), TGI is designed to maximize throughput and minimize latency for text generation workloads. It is used in production at Hugging Face to power Hugging Chat, the Inference API, and Inference Endpoints.

**Sources:** [README.md:16-17](), [README.md:39-64]()

## Core Capabilities

TGI implements several key features for high-performance LLM serving:

| Feature Category | Capabilities |
|-----------------|--------------|
| **Batching** | Continuous batching of incoming requests for increased throughput |
| **Streaming** | Token streaming using Server-Sent Events (SSE) |
| **Parallelism** | Tensor Parallelism for inference across multiple GPUs |
| **Memory Management** | Paged Attention and prefix caching via RadixAllocator |
| **Attention Optimization** | Flash Attention and custom attention kernels |
| **Quantization** | bitsandbytes (4/8-bit), GPTQ, AWQ, EETQ, Marlin, FP8, EXL2 |
| **Structured Generation** | Grammar-constrained generation, JSON schema validation, tool calling |
| **API Compatibility** | OpenAI Messages API compatible endpoints |
| **Observability** | Distributed tracing (OpenTelemetry), Prometheus metrics |

**Sources:** [README.md:41-64](), [docs/openapi.json:1-50](), [docs/source/conceptual/quantization.md:1-73]()

## Three-Tier Architecture

TGI follows a three-tier architecture where processes communicate via gRPC and HTTP:

```mermaid
graph TB
    subgraph "Client Layer"
        HTTP["HTTP/REST Clients"]
        OpenAI["OpenAI API Compatible Clients"]
    end
    
    subgraph "Launcher Process"
        Launcher["text-generation-launcher<br/>(Rust Binary)"]
    end
    
    subgraph "Router Layer"
        Router["text-generation-router<br/>(Rust HTTP/gRPC Server)"]
        Validation["Request Validation"]
        ChatTemplate["Chat Template Engine<br/>(minijinja)"]
        Queue["RequestQueue"]
        Batcher["InferScheduler"]
        Radix["RadixAllocator<br/>(Prefix Cache)"]
    end
    
    subgraph "Server Layer"
        ModelServer["text-generation-server<br/>(Python gRPC Server)"]
        Models["Model Classes<br/>(FlashCausalLM, FlashVlmCausalLM)"]
        Attention["Attention Kernels<br/>(Flash/Paged)"]
        KVCache["KV Cache Management"]
    end
    
    HTTP -->|"POST /generate<br/>POST /v1/chat/completions"| Router
    OpenAI -->|"OpenAI Schema"| Router
    
    Launcher -->|"Spawns & Configures"| Router
    Launcher -->|"Spawns & Configures"| ModelServer
    
    Router --> Validation
    Router --> ChatTemplate
    Router --> Queue
    Queue --> Batcher
    Batcher --> Radix
    
    Router -->|"gRPC: Prefill/Decode"| ModelServer
    
    ModelServer --> Models
    Models --> Attention
    Models --> KVCache
```

**Architecture Components:**

- **`text-generation-launcher`**: Process orchestrator that spawns and configures both router and model server with compatible parameters. Located in [launcher/src/main.rs]()
- **`text-generation-router`**: Rust-based HTTP server handling client requests, validation, batching, and gRPC communication with model server. Core implementation in [router/src/server.rs]()
- **`text-generation-server`**: Python-based gRPC server performing model inference with hardware-optimized operations. Entry point at [server/text_generation_server/cli.py]()

This separation allows high-concurrency networking in Rust while leveraging Python's ML ecosystem for model execution.

**Sources:** [docs/source/architecture.md:1-14](), [README.md:190-194](), [Cargo.toml:1-21]()

## Request Processing Flow

The following diagram shows how a generation request flows through the system:

```mermaid
sequenceDiagram
    participant Client
    participant Router as "text-generation-router"
    participant Infer as "Infer::generate_stream()"
    participant Queue as "State::queue.append()"
    participant Scheduler as "InferScheduler"
    participant Server as "text-generation-server"
    participant Model as "Model.generate_token()"
    
    Client->>Router: POST /generate_stream
    Router->>Router: "Validate<GenerateRequest>"
    
    alt "Chat Completion API"
        Router->>Router: "apply_chat_template()"
    end
    
    Router->>Infer: "generate_stream()"
    Infer->>Queue: "append(ValidGenerateRequest)"
    
    Queue->>Scheduler: "schedule()"
    Scheduler->>Scheduler: "Build batch<br/>Allocate blocks"
    
    Scheduler->>Server: "gRPC: Prefill(Batch)"
    Server->>Model: "forward(prefill=True)"
    Model-->>Server: "logits + KV cache"
    Server-->>Scheduler: "CachedBatch + tokens"
    
    Scheduler-->>Client: "SSE: first token"
    
    loop "Token Generation"
        Scheduler->>Server: "gRPC: Decode(CachedBatch)"
        Server->>Model: "forward(prefill=False)"
        Model-->>Server: "next token logits"
        Server-->>Scheduler: "tokens + updated cache"
        Scheduler-->>Client: "SSE: next token"
        
        alt "Stopping Criteria Met"
            Scheduler->>Scheduler: "filter_batch()"
        end
    end
    
    Scheduler-->>Client: "SSE: [DONE]"
```

Key stages in request processing:

1. **HTTP Endpoint**: Router receives requests at `/generate`, `/generate_stream`, or `/v1/chat/completions`
2. **Validation**: Request parameters validated against model constraints ([router/src/validation.rs]())
3. **Chat Templates**: For chat endpoints, messages formatted using chat template ([router/src/infer/chat_template.rs]())
4. **Queuing**: Request added to queue managed by `State` ([router/src/queue.rs]())
5. **Batching**: `InferScheduler` creates batches and allocates memory blocks ([router/src/scheduler_v3.rs]())
6. **Prefill**: Initial forward pass processes all input tokens via gRPC to server
7. **Decode Loop**: Iterative token generation with streaming results via Server-Sent Events

**Sources:** [router/src/server.rs:1-100](), [router/src/infer.rs:1-50](), [docs/source/architecture.md:154-234]()

## Model Server Components

The model server is organized around these key abstractions:

```mermaid
graph TB
    subgraph "gRPC Interface"
        GenerateService["TextGenerationService"]
        Methods["Methods:<br/>Prefill()<br/>Decode()<br/>Warmup()<br/>Health()"]
    end
    
    subgraph "Model Hierarchy"
        Model["Model (ABC)"]
        FlashCausalLM["FlashCausalLM"]
        FlashVlm["FlashVlmCausalLM"]
        Seq2Seq["Seq2SeqLM"]
        
        Model --> FlashCausalLM
        Model --> FlashVlm
        Model --> Seq2Seq
        
        FlashCausalLM --> Llama["FlashLlama"]
        FlashCausalLM --> Mistral["FlashMistral"]
        FlashCausalLM --> Mixtral["FlashMixtral"]
        
        FlashVlm --> Idefics["Idefics2/3"]
        FlashVlm --> LlavaNext["LlavaNext"]
    end
    
    subgraph "Batch Management"
        Batch["Batch (ABC)"]
        FlashBatch["FlashCausalLMBatch"]
        VlmBatch["VlmCausalLMBatch"]
    end
    
    subgraph "Core Operations"
        Attention["Attention Layers<br/>(flash_attn, paged_attn)"]
        MLP["MLP/FFN Layers"]
        Embedding["Token Embeddings<br/>Rotary Embeddings"]
    end
    
    GenerateService --> Methods
    Methods --> Model
    Model --> Batch
    
    FlashCausalLM --> Attention
    FlashCausalLM --> MLP
    FlashCausalLM --> Embedding
```

The `Model` base class defines the interface for all model implementations:
- `warmup()`: Initialize model and validate memory requirements
- `generate_token()`: Core generation loop for a batch
- `decode_token()`: Token decoding and sampling

Each model type (e.g., `FlashCausalLM`, `FlashVlmCausalLM`) implements these methods with architecture-specific optimizations.

**Sources:** [server/text_generation_server/models/__init__.py:1-200](), [server/text_generation_server/models/model.py:1-50](), [server/text_generation_server/models/flash_causal_lm.py:1-100]()

## Multi-Backend Hardware Support

TGI supports multiple hardware backends with a unified API interface:

| Backend | Hardware | Container Tag | Key Features |
|---------|----------|---------------|--------------|
| **CUDA** | NVIDIA GPUs | `ghcr.io/huggingface/text-generation-inference:3.3.5` | Flash Attention v2, Paged Attention, FP8, CUDA Graphs |
| **ROCm** | AMD GPUs | `ghcr.io/huggingface/text-generation-inference:3.3.5-rocm` | Custom Paged Attention, TunableOp, CK/Triton Flash Attention |
| **Intel XPU** | Intel GPUs | `ghcr.io/huggingface/text-generation-inference:3.3.5-intel-xpu` | IPEX optimizations |
| **Intel CPU** | Intel CPUs | `ghcr.io/huggingface/text-generation-inference:3.3.5-intel-cpu` | IPEX, OneDNN optimizations |
| **Gaudi** | Intel Gaudi | External repo | HPU Graphs, exponential bucketing |
| **Neuron** | AWS Inferentia | External backend | AWS Neuron SDK integration |
| **TensorRT-LLM** | NVIDIA GPUs | External backend | TensorRT optimizations |

All backends share the same router layer and gRPC protocol, differing only in the model server implementation and optimizations.

**Sources:** [README.md:65-73](), [docs/source/installation_amd.md:1-45](), [docs/source/installation_intel.md:1-37](), [docs/source/multi_backend_support.md:1-17]()

## API Interfaces

TGI exposes two primary API surfaces:

### TGI Native API

REST endpoints for text generation:

- `POST /generate`: Single completion request
- `POST /generate_stream`: Streaming completion with SSE
- `POST /tokenize`: Tokenize input text
- `GET /info`: Model and server information
- `GET /health`: Health check endpoint
- `GET /metrics`: Prometheus metrics

**Sources:** [docs/openapi.json:15-531](), [router/src/server.rs:200-400]()

### OpenAI Compatible API

Compatible with OpenAI client libraries:

- `POST /v1/chat/completions`: Chat completion (streaming/non-streaming)
- `POST /v1/completions`: Text completion
- `GET /v1/models`: List available models

Example usage with OpenAI Python client:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8080/v1",
    api_key="-"  # not required for TGI
)

response = client.chat.completions.create(
    model="tgi",
    messages=[{"role": "user", "content": "What is Deep Learning?"}],
    stream=True
)
```

**Sources:** [docs/source/reference/api_reference.md:1-100](), [docs/openapi.json:532-747]()

## Memory Optimization Systems

TGI implements advanced memory management for efficient KV cache handling:

```mermaid
graph LR
    subgraph "RadixAllocator"
        RadixTrie["RadixTrie<br/>(Prefix Cache)"]
        BlockAllocator["BlockAllocator"]
        LRU["LRU Eviction"]
    end
    
    subgraph "Paged Attention"
        BlockTables["Block Tables<br/>(Virtual→Physical)"]
        CacheEngine["CacheEngine"]
    end
    
    Request["Request"] --> RadixTrie
    RadixTrie -->|"Cache Hit"| BlockTables
    RadixTrie -->|"Cache Miss"| BlockAllocator
    BlockAllocator --> BlockTables
    BlockTables --> CacheEngine
    
    CacheEngine -->|"Memory Full"| LRU
    LRU --> BlockAllocator
```

**RadixAllocator**: Implements prefix caching using a radix tree structure. Common prompt prefixes are cached and reused across requests, avoiding redundant computation. Implementation in [router/src/block_allocator.rs]().

**Paged Attention**: KV cache is divided into fixed-size blocks (pages), allowing non-contiguous memory allocation and efficient memory utilization. Pages are mapped via block tables.

**Sources:** [router/src/block_allocator.rs:1-100](), [README.md:47]()

## Deployment Options

TGI can be deployed in multiple ways:

### Docker (Recommended)

```bash
docker run --gpus all --shm-size 1g -p 8080:80 \
    ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id mistralai/Mistral-7B-Instruct-v0.2
```

### Local Installation

```bash
# Install Rust and Python dependencies
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
pip install -e server/
cargo install --path launcher/
cargo install --path router/

# Run
text-generation-launcher --model-id <model>
```

### Nix

Reproducible builds with pinned dependencies:

```bash
nix run github:huggingface/text-generation-inference -- --model-id <model>
```

**Sources:** [README.md:75-120](), [README.md:196-291](), [docs/source/quicktour.md:1-103]()

## Build System Overview

TGI uses a multi-stage build process:

```mermaid
graph TB
    subgraph "Source"
        Rust["Rust Code<br/>(launcher, router, backends)"]
        Python["Python Code<br/>(server, models)"]
        Proto["Proto Files<br/>(generate.proto)"]
    end
    
    subgraph "Build Tools"
        Cargo["Cargo<br/>(Rust build)"]
        Poetry["poetry-core<br/>(Python packaging)"]
        Protoc["protoc<br/>(gRPC codegen)"]
    end
    
    subgraph "Docker Multi-Stage"
        Chef["Chef Stage<br/>(dependency caching)"]
        Builder["Builder Stage<br/>(compile binaries)"]
        Kernels["Kernel Builders<br/>(Flash Attn, MoE, etc)"]
        Final["Final Runtime Image"]
    end
    
    Rust --> Cargo
    Python --> Poetry
    Proto --> Protoc
    
    Cargo --> Chef
    Chef --> Builder
    Poetry --> Kernels
    Builder --> Final
    Kernels --> Final
```

Platform-specific Dockerfiles:
- `Dockerfile`: NVIDIA CUDA support
- `Dockerfile_amd`: AMD ROCm support
- `Dockerfile_intel`: Intel XPU/CPU support
- `Dockerfile_gaudi`: Intel Gaudi support

CI/CD pipeline uses GitHub Actions with matrix builds for all platforms simultaneously.

**Sources:** [Dockerfile:1-100](), [Cargo.toml:1-55](), [.github/workflows/autodocs.yaml:1-46]()

## Key Configuration Parameters

The launcher accepts numerous configuration parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--model-id` | Hugging Face model ID or local path | Required |
| `--num-shard` | Number of shards for tensor parallelism | 1 |
| `--quantize` | Quantization method (bitsandbytes, gptq, awq, etc) | None |
| `--max-batch-total-tokens` | Maximum tokens in a batch | Auto |
| `--max-input-tokens` | Maximum input sequence length | 1024 |
| `--max-total-tokens` | Maximum total sequence length (input + output) | 2048 |
| `--dtype` | Model precision (float16, bfloat16) | Auto |
| `--trust-remote-code` | Allow custom modeling code | False |

Full list available via:
```bash
text-generation-launcher --help
```

**Sources:** [README.md:126-129](), [launcher/src/main.rs:1-100](), [update_doc.py:32-83]()

## Continuous Batching Mechanism

TGI's continuous batching allows new requests to be merged into active batches without waiting for previous requests to complete:

1. **Request arrives**: Added to queue via `State::queue.append()`
2. **Scheduler checks**: `InferScheduler` evaluates if batch can accommodate new request
3. **Dynamic merging**: If memory available, request added to existing `CachedBatch`
4. **Inference continues**: Model server processes merged batch
5. **Selective filtering**: Completed requests removed via `filter_batch()`

This approach maximizes GPU utilization while maintaining low latency for individual requests.

**Sources:** [router/src/scheduler_v3.rs:1-100](), [README.md:45]()

## Quantization Support

TGI supports multiple quantization schemes:

**Pre-quantized models** (require quantized weights):
- **GPTQ**: 4-bit quantization with group-wise quantization
- **AWQ**: Activation-aware weight quantization
- **Marlin**: Optimized GPTQ kernels
- **EXL2**: Variable bit-width quantization

**On-the-fly quantization** (quantized at model load):
- **bitsandbytes**: 8-bit and 4-bit (NF4/FP4) quantization
- **EETQ**: INT8 quantization
- **FP8**: 8-bit floating point (E4M3/E5M2)

Usage:
```bash
text-generation-launcher --model-id <model> --quantize bitsandbytes-nf4
```

**Sources:** [docs/source/conceptual/quantization.md:1-73](), [README.md:48-54]()

## Observability and Monitoring

TGI provides comprehensive observability:

**Prometheus Metrics**: Available at `/metrics` endpoint, including:
- Request latency (prefill/decode)
- Throughput metrics
- Queue depth
- Batch size statistics
- KV cache utilization

**Distributed Tracing**: OpenTelemetry support via:
```bash
--otlp-endpoint <endpoint> --otlp-service-name tgi
```

**Health Checks**: `/health` endpoint returns 200 when ready to serve requests.

**Sources:** [README.md:42](), [README.md:184-189](), [docs/openapi.json:467-486]()

## Next Steps

For detailed information on specific topics:
- **Architecture deep dive**: See [System Architecture](#2) for router, server, and batching details
- **Model implementation**: See [Model Implementation](#3) for how models are loaded and executed
- **Advanced features**: See [Advanced Features](#4) for quantization, attention mechanisms, and structured generation
- **Hardware backends**: See [Multi-Backend Support](#5) for CUDA, ROCm, Intel, and other backend specifics
- **Deployment**: See [Deployment](#6) for Docker, CLI, and configuration options
- **Development**: See [Development and Testing](#7) for build systems, CI/CD, and testing

**Sources:** [docs/source/_toctree.yml:1-96]()

---


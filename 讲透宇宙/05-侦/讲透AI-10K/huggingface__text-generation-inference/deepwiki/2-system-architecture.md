<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/text-generation-inference · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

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
- [launcher/src/main.rs](launcher/src/main.rs)
- [router/Cargo.toml](router/Cargo.toml)
- [router/src/lib.rs](router/src/lib.rs)
- [router/src/server.rs](router/src/server.rs)
- [router/src/validation.rs](router/src/validation.rs)
- [update_doc.py](update_doc.py)

</details>



This document describes the high-level architecture of Text Generation Inference (TGI), explaining how the three main components—Launcher, Router, and Server—interact to serve large language models efficiently. It focuses on the structural organization and communication patterns between components.

For detailed information about specific subsystems, see:
- Three-tier architecture details: [Three-Tier Architecture](#2.1)
- Router implementation: [Router Component](#2.2)
- Server implementation: [Model Server Component](#2.3)
- Request processing flow: [Request Flow and Batching](#2.4)
- Memory optimization: [Memory Management and Optimization](#2.5)

## Architectural Overview

TGI employs a three-tier architecture that separates concerns between process orchestration, request handling, and model inference. This design enables high-performance text generation through specialized optimization at each layer.

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        HTTPClient["HTTP/REST Clients"]
        OpenAIClient["OpenAI-Compatible Clients"]
    end
    
    subgraph LauncherProcess["Launcher Process"]
        Launcher["text-generation-launcher<br/>(Rust Binary)<br/>launcher/src/main.rs"]
    end
    
    subgraph RouterLayer["Router Layer - Rust"]
        Router["text-generation-router<br/>router/src/server.rs"]
        Validation["Validation<br/>router/src/validation.rs"]
        ChatTemplate["Chat Template Engine<br/>router/src/infer/chat_template.rs"]
        Queue["Request Queue<br/>Continuous Batching"]
    end
    
    subgraph ServerLayer["Server Layer - Python"]
        ModelServer["text-generation-server<br/>gRPC Server"]
        Models["Model Implementations<br/>server/text_generation_server/models/__init__.py"]
        Inference["Inference Engine"]
    end
    
    subgraph Infrastructure["Infrastructure"]
        HFHub["Hugging Face Hub<br/>Model Repository"]
        GPU["GPU Hardware<br/>CUDA/ROCm/TPU/Gaudi"]
    end
    
    HTTPClient --> Router
    OpenAIClient --> Router
    
    Launcher -->|"Spawns & Configures"| Router
    Launcher -->|"Spawns & Configures"| ModelServer
    
    Router --> Validation
    Router --> ChatTemplate
    Router --> Queue
    
    Router -->|"gRPC (Unix Socket)<br/>/tmp/text-generation-server"| ModelServer
    
    ModelServer --> Models
    Models --> Inference
    
    ModelServer -.->|"Downloads Weights"| HFHub
    Inference -.->|"Executes On"| GPU
```

**Sources:** [launcher/src/main.rs](), [router/src/server.rs](), [router/src/lib.rs](), [README.md](), [docs/source/architecture.md]()

## Three-Tier Components

### Launcher Component

The **text-generation-launcher** binary serves as the process orchestrator. It reads configuration parameters, determines optimal runtime settings, and spawns both the router and server processes with appropriate arguments.

| Responsibility | Implementation | Location |
|----------------|----------------|----------|
| Parse CLI arguments | `Args` struct with clap | [launcher/src/main.rs:580-1099]() |
| Read model configuration | `get_config()` function | [launcher/src/main.rs:91-129]() |
| Determine hardware capabilities | `gpu::get_cuda_capability()` | [launcher/src/main.rs:132]() |
| Calculate optimal batch sizes | `compute_optimal()`, `vram_maximum()` | [launcher/src/main.rs:28-89]() |
| Spawn router process | Process spawning logic | [launcher/src/main.rs]() |
| Spawn server process(es) | Multi-shard support | [launcher/src/main.rs]() |

The launcher resolves attention mechanisms and prefix caching settings based on model architecture:

```mermaid
graph LR
    Launcher["Launcher"]
    Config["Model Config<br/>config.json"]
    
    Launcher -->|"Reads"| Config
    Launcher -->|"Analyzes"| HeadDim["Head Dimension<br/>resolve_attention()"]
    Launcher -->|"Determines"| Attention["Attention Type<br/>flashinfer/paged/flashdecoding"]
    Launcher -->|"Configures"| PrefixCache["PREFIX_CACHING<br/>enabled/disabled"]
    
    HeadDim --> Decision{"Head dim<br/>64/128/256?"}
    Decision -->|"Yes"| Attention
    Decision -->|"No"| Fallback["Fallback to Paged"]
```

**Sources:** [launcher/src/main.rs:131-200](), [launcher/src/main.rs:28-89]()

### Router Component

The **text-generation-router** is a Rust-based HTTP/gRPC server that handles all client-facing operations. It provides multiple API endpoints for compatibility with different client libraries.

#### HTTP Endpoints

| Endpoint | Handler Function | Purpose |
|----------|-----------------|---------|
| `POST /` | `compat_generate` | Legacy generate API |
| `POST /generate` | `generate` | Standard generation endpoint |
| `POST /generate_stream` | `generate_stream` | Server-sent events streaming |
| `POST /v1/chat/completions` | `chat_completions` | OpenAI-compatible chat API |
| `POST /v1/completions` | `completions` | OpenAI-compatible completions |
| `GET /health` | `health` | Health check endpoint |
| `GET /info` | `get_model_info` | Model metadata |
| `GET /metrics` | `metrics` | Prometheus metrics |

**Sources:** [router/src/server.rs:103-1925](), [docs/openapi.json]()

#### Request Validation Pipeline

The router implements a multi-stage validation pipeline before requests reach the model server:

```mermaid
graph TD
    Request["HTTP Request"]
    Parse["Parse JSON<br/>GenerateRequest"]
    Validate["Validation::validate()<br/>router/src/validation.rs"]
    
    Request --> Parse
    Parse --> Validate
    
    Validate --> CheckEmpty{"Empty<br/>input?"}
    CheckEmpty -->|"Yes"| ErrEmpty["ValidationError::EmptyInput"]
    CheckEmpty -->|"No"| CheckTemp
    
    CheckTemp{"Temperature<br/>> 0?"}
    CheckTemp -->|"No"| ErrTemp["ValidationError::Temperature"]
    CheckTemp -->|"Yes"| CheckTokens
    
    CheckTokens{"Input + Output<br/>< max_total_tokens?"}
    CheckTokens -->|"No"| ErrTokens["ValidationError::MaxTotalTokens"]
    CheckTokens -->|"Yes"| Tokenize
    
    Tokenize["Tokenization<br/>Validation::tokenize()"]
    Tokenize --> Valid["ValidGenerateRequest"]
    
    Valid --> Queue["Request Queue"]
```

**Sources:** [router/src/validation.rs:203-406]()

### Server Component

The **text-generation-server** is a Python-based gRPC server that performs the actual model inference. It receives batched requests from the router and returns generated tokens.

```mermaid
graph TB
    subgraph ServerProcess["text-generation-server Process"]
        gRPCServer["gRPC Server<br/>generate.proto"]
        
        ModelLoader["Model Loading<br/>get_model()"]
        ModelInit["Model Initialization<br/>Model.from_pretrained()"]
        
        Prefill["Prefill Operation<br/>Model.generate_token()"]
        Decode["Decode Operation<br/>Model.generate_token()"]
        
        gRPCServer --> ModelLoader
        ModelLoader --> ModelInit
        
        gRPCServer --> Prefill
        gRPCServer --> Decode
    end
    
    subgraph ModelTypes["Model Type Registry"]
        FlashCausalLM["FlashCausalLM<br/>Base LLM"]
        FlashVLM["FlashVlmCausalLM<br/>Vision-Language"]
        Seq2Seq["Seq2SeqLM<br/>T5/BART"]
    end
    
    ModelInit --> FlashCausalLM
    ModelInit --> FlashVLM
    ModelInit --> Seq2Seq
```

**Sources:** [server/text_generation_server/models/__init__.py](), [proto/v3/generate.proto]()

## Communication Protocol

The router and server communicate via gRPC over Unix domain sockets. The default socket path is `/tmp/text-generation-server-0` for the primary shard.

### gRPC Service Definition

The communication protocol defines three primary operations:

| RPC Method | Request Type | Response Type | Purpose |
|------------|--------------|---------------|---------|
| `Prefill` | `PrefillRequest` | `PrefillResponse` | Initial token generation pass |
| `Decode` | `DecodeRequest` | `DecodeResponse` | Subsequent token generation |
| `Health` | `HealthRequest` | `HealthResponse` | Server health check |

**Request Flow Sequence:**

```mermaid
sequenceDiagram
    participant Client
    participant Router as Router<br/>(router/src/server.rs)
    participant Validation as Validation<br/>(validation.rs)
    participant Infer as Infer<br/>(infer.rs)
    participant Server as Server<br/>(Python gRPC)
    
    Client->>Router: POST /generate
    Router->>Validation: validate(GenerateRequest)
    Validation->>Validation: tokenize(inputs)
    Validation-->>Router: ValidGenerateRequest
    
    Router->>Infer: generate(ValidRequest)
    Infer->>Infer: Queue request
    
    Note over Infer: Batch assembly
    
    Infer->>Server: gRPC Prefill(Batch)
    Server->>Server: Forward pass
    Server-->>Infer: CachedBatch + tokens
    
    loop Token Generation
        Infer->>Server: gRPC Decode(CachedBatch)
        Server->>Server: Decode forward pass
        Server-->>Infer: Next token
    end
    
    Infer-->>Router: GenerateResponse
    Router-->>Client: JSON response
```

**Sources:** [router/src/server.rs:273-438](), [router/src/infer.rs](), [proto/v3/generate.proto]()

## Process Lifecycle

### Startup Sequence

The launcher orchestrates the complete startup sequence:

```mermaid
graph TB
    Start["text-generation-launcher<br/>starts"]
    
    ParseArgs["Parse CLI Arguments<br/>Args::parse()"]
    
    LoadConfig["Load Model Config<br/>get_config(model_id)"]
    
    ResolveAttn["Resolve Attention<br/>resolve_attention()"]
    
    CalcLimits["Calculate Limits<br/>vram_maximum()<br/>compute_optimal()"]
    
    SpawnServer["Spawn Server Process(es)<br/>MASTER_ADDR, MASTER_PORT"]
    
    WaitReady["Wait for gRPC Ready<br/>Health checks"]
    
    SpawnRouter["Spawn Router Process<br/>--master-shard-uds-path"]
    
    Ready["System Ready<br/>Accept Requests"]
    
    Start --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> ResolveAttn
    ResolveAttn --> CalcLimits
    CalcLimits --> SpawnServer
    SpawnServer --> WaitReady
    WaitReady --> SpawnRouter
    SpawnRouter --> Ready
```

**Sources:** [launcher/src/main.rs](), [docs/source/architecture.md:1-105]()

## Configuration Flow

Environment variables and CLI arguments flow through the system to configure each component:

| Configuration | Source | Router Usage | Server Usage |
|---------------|--------|--------------|--------------|
| `MODEL_ID` | CLI `--model-id` | Passed to validation | Loads model weights |
| `MAX_CONCURRENT_REQUESTS` | CLI | Request queue size | N/A |
| `MAX_INPUT_TOKENS` | CLI | Validation limit | N/A |
| `MAX_TOTAL_TOKENS` | CLI | Validation limit | KV cache allocation |
| `MAX_BATCH_TOTAL_TOKENS` | CLI | Batch assembly | Server batch size |
| `MASTER_SHARD_UDS_PATH` | Generated | gRPC connection path | gRPC bind path |
| `QUANTIZE` | CLI `--quantize` | N/A | Model quantization |
| `NUM_SHARD` | CLI `--num-shard` | N/A | Tensor parallelism |

**Sources:** [launcher/src/main.rs:580-1099](), [router/Cargo.toml:10-78]()

## Multi-Backend Support

TGI supports multiple hardware backends through a unified launcher and router interface. Backend-specific implementations differ at the server layer:

```mermaid
graph TB
    Launcher["text-generation-launcher<br/>(Common)"]
    Router["text-generation-router<br/>(Common)"]
    
    subgraph Backends["Backend Implementations"]
        V3["v3 Backend<br/>CUDA/ROCm"]
        TRTLLM["TensorRT-LLM<br/>backends/trtllm"]
        Llamacpp["llama.cpp<br/>backends/llamacpp"]
        Neuron["AWS Neuron<br/>backends/neuron"]
    end
    
    Launcher --> Router
    Router -->|"gRPC"| V3
    Router -->|"gRPC"| TRTLLM
    Router -->|"gRPC"| Llamacpp
    Router -->|"gRPC"| Neuron
    
    V3 --> CUDA["NVIDIA GPUs"]
    V3 --> ROCm["AMD GPUs"]
    TRTLLM --> NVTRT["TensorRT Optimized"]
    Llamacpp --> CPU["CPU/Universal"]
    Neuron --> Inferentia["AWS Inferentia/Trainium"]
```

The router maintains API compatibility across all backends, with backend selection determined at launch time.

**Sources:** [README.md:65-73](), [docs/source/multi_backend_support.md](), [Cargo.toml:1-55]()

## Key Design Principles

### Separation of Concerns

The architecture strictly separates three concerns:
1. **Process Management** (Launcher) - Handles system configuration and process lifecycle
2. **Request Handling** (Router) - Manages HTTP/gRPC protocol, validation, and scheduling  
3. **Model Inference** (Server) - Executes model computations

This separation enables independent optimization of networking code (Rust) and ML code (Python).

### Language Choice Rationale

| Component | Language | Rationale |
|-----------|----------|-----------|
| Launcher | Rust | System-level operations, process spawning |
| Router | Rust | High-concurrency networking, low latency |
| Server | Python | ML ecosystem integration, model libraries |

**Sources:** [README.md:16](), [docs/source/architecture.md:9-18]()

### Communication via gRPC

The router-server communication uses gRPC for:
- **Binary Protocol**: Efficient serialization of tensors and batches
- **Streaming Support**: Bidirectional streaming for decode operations
- **Type Safety**: Protocol buffer definitions ensure contract compliance
- **Unix Domain Sockets**: Low-latency IPC when co-located

**Sources:** [router/src/server.rs:1-70](), [proto/v3/generate.proto]()

## Deployment Patterns

### Single-GPU Deployment

```mermaid
graph LR
    Launcher["Launcher"]
    Router["Router Process"]
    Server["Server Process<br/>Single GPU"]
    
    Launcher -->|"Spawns"| Router
    Launcher -->|"Spawns"| Server
    Router -->|"UDS"| Server
```

### Multi-GPU Sharded Deployment

```mermaid
graph TB
    Launcher["Launcher<br/>NUM_SHARD=4"]
    Router["Router Process"]
    
    Server0["Server Shard 0<br/>/tmp/tgs-0<br/>RANK=0"]
    Server1["Server Shard 1<br/>/tmp/tgs-1<br/>RANK=1"]
    Server2["Server Shard 2<br/>/tmp/tgs-2<br/>RANK=2"]
    Server3["Server Shard 3<br/>/tmp/tgs-3<br/>RANK=3"]
    
    Launcher -->|"Spawns"| Router
    Launcher -->|"Spawns MASTER_ADDR"| Server0
    Launcher -->|"Spawns"| Server1
    Launcher -->|"Spawns"| Server2
    Launcher -->|"Spawns"| Server3
    
    Router -->|"gRPC<br/>Primary"| Server0
    
    Server0 -.->|"NCCL Sync"| Server1
    Server1 -.->|"NCCL Sync"| Server2
    Server2 -.->|"NCCL Sync"| Server3
```

**Sources:** [launcher/src/main.rs:601-612](), [README.md:158-182]()

## Docker Containerization

The official Docker images package all three components:

| Component | Location in Container |
|-----------|---------------------|
| Launcher | `/usr/local/bin/text-generation-launcher` |
| Router | `/usr/local/bin/text-generation-router` |
| Server | `/opt/conda/bin/text-generation-server` |
| Proto Definitions | `/usr/local/include` |

The container entrypoint launches the `text-generation-launcher` binary, which then spawns the other processes.

**Sources:** [Dockerfile](), [README.md:77-88](), [docs/source/quicktour.md:6-16]()

---


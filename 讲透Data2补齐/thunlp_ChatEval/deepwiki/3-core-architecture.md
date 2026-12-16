<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 3 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/server_arch.png](FastChat/assets/server_arch.png)
- [FastChat/docs/server_arch.md](FastChat/docs/server_arch.md)

</details>



FastChat implements a distributed, multi-component serving architecture designed to efficiently host and serve large language models at scale. This document describes the core architectural patterns, component interactions, and communication protocols that enable FastChat's distributed serving capabilities.

**Scope:** This page covers the overall system architecture, component relationships, and communication patterns. For detailed documentation of individual components, see:
- [Controller](#3.1) - Worker registry and request routing
- [Model Workers](#3.2) - Model hosting and inference execution
- [OpenAI-Compatible API Server](#3.3) - RESTful API endpoints
- [Web Server (Gradio)](#3.4) - Interactive web interface

For deployment and production configurations, see [Deployment](#7).

---

## Architectural Overview

FastChat employs a **hub-and-spoke distributed architecture** where a central `Controller` coordinates multiple `Model Worker` processes. This design enables horizontal scaling, multi-model serving, and flexible deployment across heterogeneous hardware.

### System Components

The architecture consists of three primary component types:

| Component | Module Path | Purpose | Network Port |
|-----------|-------------|---------|--------------|
| Controller | `fastchat.serve.controller` | Worker registry, health monitoring, request routing | 21001 (default) |
| Model Worker | `fastchat.serve.model_worker` | Model loading, inference execution, GPU management | 31000+ (configurable) |
| API Server | `fastchat.serve.openai_api_server` | OpenAI-compatible REST endpoints | 8000 (default) |
| Web Server | `fastchat.serve.gradio_web_server` | Gradio-based user interface | 7860 (default) |

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["CLI Interface<br/>fastchat.serve.cli"]
        Browser["Web Browser<br/>(User)"]
        APIClient["API Clients<br/>(openai-python, curl)"]
    end
    
    subgraph "Frontend Layer"
        GradioServer["Gradio Web Server<br/>fastchat.serve.gradio_web_server<br/>Port: 7860"]
        OpenAIServer["OpenAI API Server<br/>fastchat.serve.openai_api_server<br/>Port: 8000"]
    end
    
    subgraph "Control Plane"
        Controller["Controller<br/>fastchat.serve.controller<br/>Port: 21001<br/><br/>- Worker Registry<br/>- Health Monitoring<br/>- Request Router"]
    end
    
    subgraph "Data Plane"
        Worker1["Model Worker 1<br/>fastchat.serve.model_worker<br/>Port: 31000<br/>Model: vicuna-7b"]
        Worker2["Model Worker 2<br/>fastchat.serve.model_worker<br/>Port: 31001<br/>Model: vicuna-13b"]
        WorkerN["Model Worker N<br/>fastchat.serve.vllm_worker<br/>Port: 3100N<br/>Model: llama-2-13b"]
    end
    
    CLI -.->|Direct Connection| Worker1
    Browser --> GradioServer
    APIClient --> OpenAIServer
    
    GradioServer -->|HTTP| Controller
    OpenAIServer -->|HTTP| Controller
    
    Controller -->|RPC/HTTP| Worker1
    Controller -->|RPC/HTTP| Worker2
    Controller -->|RPC/HTTP| WorkerN
    
    Worker1 -.->|Heartbeat<br/>Registration| Controller
    Worker2 -.->|Heartbeat<br/>Registration| Controller
    WorkerN -.->|Heartbeat<br/>Registration| Controller
```

**Sources:** [FastChat/README.md:175-223](), [FastChat/docs/server_arch.md:1-3]()

---

## Component Launch Sequence

FastChat components must be started in a specific order to establish proper registration and connectivity:

```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant Ctrl as Controller<br/>:21001
    participant W1 as Worker 1<br/>:31000
    participant W2 as Worker 2<br/>:31001
    participant API as API Server<br/>:8000
    participant Web as Web Server<br/>:7860
    
    Admin->>Ctrl: 1. Launch Controller<br/>python3 -m fastchat.serve.controller
    activate Ctrl
    Note over Ctrl: Initialize worker registry<br/>Start HTTP server
    
    Admin->>W1: 2. Launch Worker 1<br/>--model-path vicuna-7b<br/>--controller http://localhost:21001
    activate W1
    W1->>W1: Load model weights<br/>Initialize inference engine
    W1->>Ctrl: Register worker<br/>POST /register_worker<br/>{model_names, speed, queue_length}
    Ctrl-->>W1: Registration confirmed
    
    Admin->>W2: 3. Launch Worker 2<br/>--model-path vicuna-13b<br/>--controller http://localhost:21001
    activate W2
    W2->>W2: Load model weights
    W2->>Ctrl: Register worker
    Ctrl-->>W2: Registration confirmed
    
    Admin->>API: 4. Launch API Server<br/>--controller-address http://localhost:21001
    activate API
    API->>Ctrl: Verify connectivity
    Note over API: Start FastAPI server<br/>Mount OpenAI routes
    
    Admin->>Web: 5. Launch Web Server<br/>--controller-url http://localhost:21001
    activate Web
    Web->>Ctrl: Verify connectivity
    Note over Web: Start Gradio interface
```

**Sources:** [FastChat/README.md:183-210]()

---

## Communication Patterns

### Worker Registration and Heartbeat

Workers maintain connectivity with the Controller through a registration and heartbeat protocol:

```mermaid
sequenceDiagram
    participant Worker as Model Worker
    participant Ctrl as Controller
    
    Note over Worker: Worker startup
    Worker->>Worker: Load model<br/>Initialize GPU
    
    Worker->>Ctrl: POST /register_worker
    Note over Worker,Ctrl: Payload:<br/>{<br/>  "model_names": ["vicuna-7b-v1.3"],<br/>  "speed": 1,<br/>  "queue_length": 0,<br/>  "worker_addr": "http://localhost:31000"<br/>}
    
    Ctrl->>Ctrl: Add to worker_info dict<br/>Key: worker_addr<br/>Value: metadata
    Ctrl-->>Worker: 200 OK
    
    loop Every 15 seconds
        Worker->>Ctrl: POST /receive_heart_beat
        Note over Worker,Ctrl: Payload:<br/>{<br/>  "worker_addr": "http://localhost:31000",<br/>  "queue_length": current_queue_length<br/>}
        Ctrl->>Ctrl: Update worker status<br/>Record timestamp
        Ctrl-->>Worker: 200 OK
    end
    
    Note over Ctrl: If no heartbeat for 60s,<br/>mark worker as dead
```

**Communication Protocol:**
- **Transport:** HTTP/1.1 with JSON payloads
- **Worker → Controller:** Registration and heartbeat (push model)
- **Controller → Worker:** Inference requests (pull model via RPC)

**Sources:** [FastChat/README.md:190-200]()

---

## Request Routing and Inference Flow

### Synchronous Request Flow

```mermaid
sequenceDiagram
    participant Client as API Client
    participant API as OpenAI API Server
    participant Ctrl as Controller
    participant Worker as Model Worker
    
    Client->>API: POST /v1/chat/completions<br/>{model: "vicuna-7b-v1.3", messages: [...]}
    
    API->>Ctrl: POST /get_worker_address<br/>{model: "vicuna-7b-v1.3"}
    
    Ctrl->>Ctrl: Select worker:<br/>1. Filter by model name<br/>2. Check worker health<br/>3. Select least loaded
    
    Ctrl-->>API: {address: "http://localhost:31000"}
    
    API->>Worker: POST /worker_generate_stream<br/>{model, prompt, params, ...}
    
    Worker->>Worker: Tokenize input<br/>Run inference<br/>Generate tokens
    
    loop For each token (streaming)
        Worker-->>API: SSE: data: {text: "token", ...}
        API-->>Client: SSE: data: {choices: [...]}
    end
    
    Worker-->>API: SSE: data: [DONE]
    API-->>Client: SSE: data: [DONE]
```

**Routing Strategy:**
The Controller implements a **least-loaded routing** algorithm that considers:
1. **Model name matching** - Filter workers hosting the requested model
2. **Worker health** - Exclude workers with stale heartbeats
3. **Queue length** - Select worker with shortest queue for load balancing

**Sources:** [FastChat/README.md:225-229]()

---

## Worker Types and Specializations

FastChat supports multiple worker implementations optimized for different use cases:

| Worker Type | Module | Specialization | Use Case |
|-------------|--------|----------------|----------|
| Standard Worker | `fastchat.serve.model_worker` | General-purpose serving | Development, multi-model deployments |
| vLLM Worker | `fastchat.serve.vllm_worker` | High-throughput optimization | Production, high-load scenarios |
| Multi-Model Worker | `fastchat.serve.multi_model_worker` | PEFT adapter switching | LoRA/QLoRA model serving |

### Worker Architecture Comparison

```mermaid
graph TB
    subgraph "Standard Worker"
        SW["ModelWorker<br/>fastchat.serve.model_worker"]
        SWModel["HF Transformers<br/>Model Loading"]
        SWGPU["Single GPU<br/>or Model Parallel"]
        
        SW --> SWModel
        SWModel --> SWGPU
    end
    
    subgraph "vLLM Worker"
        VW["VLLMWorker<br/>fastchat.serve.vllm_worker"]
        VWEngine["vLLM Engine<br/>Continuous Batching<br/>PagedAttention"]
        VWGPU["Optimized GPU<br/>Memory Management"]
        
        VW --> VWEngine
        VWEngine --> VWGPU
    end
    
    subgraph "Multi-Model Worker"
        MW["MultiModelWorker<br/>fastchat.serve.multi_model_worker"]
        MWBase["Base Model<br/>(Shared Weights)"]
        MWAdapters["PEFT Adapters<br/>(LoRA/QLoRA)"]
        MWGPU["Efficient GPU<br/>Adapter Switching"]
        
        MW --> MWBase
        MW --> MWAdapters
        MWBase --> MWGPU
        MWAdapters --> MWGPU
    end
```

**Sources:** [FastChat/README.md:213-219]()

---

## Deployment Topology Patterns

### Single-Node Multi-GPU Configuration

FastChat supports model parallelism across multiple GPUs on a single machine:

```mermaid
graph TB
    Controller["Controller<br/>localhost:21001"]
    
    subgraph "Single Node - Multiple GPUs"
        Worker1["Worker 1<br/>CUDA_VISIBLE_DEVICES=0<br/>Port: 31000<br/>vicuna-7b"]
        Worker2["Worker 2<br/>CUDA_VISIBLE_DEVICES=1<br/>Port: 31001<br/>fastchat-t5-3b"]
        
        GPU0["GPU 0<br/>Vicuna-7B Weights"]
        GPU1["GPU 1<br/>FastChat-T5 Weights"]
        
        Worker1 --> GPU0
        Worker2 --> GPU1
    end
    
    Controller --> Worker1
    Controller --> Worker2
```

**Launch Commands:**
```bash
# Worker 0 on GPU 0
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --controller http://localhost:21001 \
    --port 31000 \
    --worker http://localhost:31000

# Worker 1 on GPU 1
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/fastchat-t5-3b-v1.0 \
    --controller http://localhost:21001 \
    --port 31001 \
    --worker http://localhost:31001
```

**Sources:** [FastChat/README.md:213-219]()

### Multi-Node Distributed Configuration

For production deployments, workers can be distributed across multiple physical nodes:

```mermaid
graph TB
    Client["API Client"]
    
    subgraph "Control Node"
        Controller["Controller<br/>control.example.com:21001"]
        APIServer["API Server<br/>control.example.com:8000"]
    end
    
    subgraph "Worker Node 1 - 4x A100"
        W1["Worker 1<br/>worker1.example.com:31000<br/>vicuna-13b<br/>GPU 0,1"]
    end
    
    subgraph "Worker Node 2 - 8x A100"
        W2["vLLM Worker 2<br/>worker2.example.com:31000<br/>llama-2-70b<br/>GPU 0-7"]
    end
    
    subgraph "Worker Node 3 - 2x A100"
        W3["Multi-Model Worker 3<br/>worker3.example.com:31000<br/>Base + 10 LoRA Adapters<br/>GPU 0,1"]
    end
    
    Client --> APIServer
    APIServer --> Controller
    
    Controller --> W1
    Controller --> W2
    Controller --> W3
    
    W1 -.->|Heartbeat| Controller
    W2 -.->|Heartbeat| Controller
    W3 -.->|Heartbeat| Controller
```

**Configuration Parameters:**
- `--controller`: URL of the controller (e.g., `http://control.example.com:21001`)
- `--worker`: Public address of this worker (e.g., `http://worker1.example.com:31000`)
- `--port`: Local port for the worker to listen on

**Sources:** [FastChat/README.md:213-219]()

---

## Interface Modes

FastChat provides three primary interfaces for model interaction, each utilizing the core architecture differently:

### CLI Mode (Direct Worker Connection)

```mermaid
graph LR
    CLI["CLI Process<br/>fastchat.serve.cli"]
    Worker["In-Process Worker<br/>(No Controller)"]
    Model["Model Weights"]
    
    CLI --> Worker
    Worker --> Model
```

The CLI mode bypasses the controller and runs the model worker in the same process for simplicity.

**Launch:**
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3
```

**Sources:** [FastChat/README.md:94-174]()

### Web UI Mode (Controller-Mediated)

```mermaid
graph TB
    Browser["Web Browser"]
    GradioServer["Gradio Server<br/>gradio_web_server.py<br/>Port: 7860"]
    Controller["Controller<br/>Port: 21001"]
    Worker["Model Worker<br/>Port: 31000"]
    
    Browser --> GradioServer
    GradioServer --> Controller
    Controller --> Worker
```

**Launch Sequence:**
```bash
# 1. Start controller
python3 -m fastchat.serve.controller

# 2. Start worker
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3

# 3. Start web server
python3 -m fastchat.serve.gradio_web_server
```

**Sources:** [FastChat/README.md:175-210]()

### API Mode (OpenAI-Compatible)

```mermaid
graph TB
    APIClient["OpenAI Python SDK<br/>or cURL"]
    APIServer["OpenAI API Server<br/>openai_api_server.py<br/>Port: 8000"]
    Controller["Controller<br/>Port: 21001"]
    Worker["Model Worker<br/>Port: 31000"]
    
    APIClient -->|POST /v1/chat/completions| APIServer
    APIServer --> Controller
    Controller --> Worker
```

**Launch Sequence:**
```bash
# 1. Start controller
python3 -m fastchat.serve.controller

# 2. Start worker
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3

# 3. Start API server
python3 -m fastchat.serve.openai_api_server
```

**Sources:** [FastChat/README.md:225-229]()

---

## Component Communication Summary

| Communication Path | Protocol | Direction | Purpose |
|-------------------|----------|-----------|---------|
| Worker → Controller | HTTP POST | Push | Registration, heartbeat, status updates |
| Controller → Worker | HTTP POST | Pull | Inference requests |
| API Server → Controller | HTTP POST | Request/Response | Worker address lookup |
| Web Server → Controller | HTTP POST | Request/Response | Worker address lookup |
| Client → API Server | HTTP POST | Request/Response | OpenAI-compatible endpoints |
| Client → Web Server | HTTP GET/POST | Request/Response | Gradio interface interaction |

---

## Scalability Characteristics

**Horizontal Scaling:**
- Add workers for the same model to increase throughput
- Controller automatically load-balances across available workers
- No shared state between workers (stateless design)

**Vertical Scaling:**
- Use `--num-gpus` for model parallelism within a worker
- Use `--max-gpu-memory` to control memory allocation per GPU

**Multi-Model Serving:**
- Register workers with different models to the same controller
- Single controller can manage heterogeneous model fleet
- Clients specify model name in requests for automatic routing

**Sources:** [FastChat/README.md:114-127](), [FastChat/README.md:213-219]()

---

## Summary

FastChat's core architecture implements a **distributed hub-and-spoke pattern** that separates concerns across three layers:

1. **Control Plane** (Controller) - Worker registry, health monitoring, request routing
2. **Data Plane** (Workers) - Model hosting and inference execution
3. **Interface Layer** (API Server, Web Server) - Client-facing endpoints

This design enables:
- **Horizontal scalability** through worker addition
- **Multi-model serving** with automatic routing
- **Flexible deployment** across varied hardware topologies
- **High availability** through worker health monitoring
- **OpenAI compatibility** for seamless integration

For component-specific details, see child pages: [Controller](#3.1), [Model Workers](#3.2), [OpenAI-Compatible API Server](#3.3), [Web Server (Gradio)](#3.4).

---


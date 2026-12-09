<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 4 Serving and APIs · fetched 2026-11-28 -->

# Serving and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/engine/mp_engine/base.py](lmdeploy/pytorch/engine/mp_engine/base.py)
- [lmdeploy/pytorch/engine/mp_engine/base_worker.py](lmdeploy/pytorch/engine/mp_engine/base_worker.py)
- [lmdeploy/pytorch/engine/mp_engine/ray_engine.py](lmdeploy/pytorch/engine/mp_engine/ray_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_engine.py](lmdeploy/pytorch/engine/mp_engine/zmq_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py](lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py)
- [lmdeploy/pytorch/ray.py](lmdeploy/pytorch/ray.py)
- [lmdeploy/serve/core/async_engine.py](lmdeploy/serve/core/async_engine.py)
- [lmdeploy/serve/managers/session_manager.py](lmdeploy/serve/managers/session_manager.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/pytorch/engine/test_zmq_rpc.py](tests/pytorch/engine/test_zmq_rpc.py)

</details>



## Overview

This document covers the serving layer and API interfaces in LMDeploy, which provide multiple ways to interact with deployed language models. The serving system enables:

- **Command-line interaction** via `lmdeploy chat` for terminal-based conversations.
- **Python API** through the `pipeline` interface for programmatic inference.
- **HTTP/REST API** via OpenAI-compatible endpoints for client-server deployments.
- **Multi-node serving** with proxy servers for distributed workloads and PD (Prefill-Decode) disaggregation.

For details on the underlying inference engines (TurboMind and PyTorch), see [Inference Engines](#2). For model loading and configuration, see [Model Management](#3). For deployment options including Docker and hardware platforms, see [Deployment and Hardware Support](#6).

Sources: [lmdeploy/serve/openai/api_server.py:1-106](), [lmdeploy/cli/serve.py:1-25](), [lmdeploy/cli/cli.py:15-30]()

---

## System Architecture Overview

The following diagram illustrates the relationship between user-facing entry points and the underlying code entities.

**Serving Architecture and Code Entities**

```mermaid
graph TB
    subgraph "Client_Space"
        CLI["CLI: lmdeploy chat"]
        SDK["Python: lmdeploy.pipeline"]
        HTTP["HTTP: OpenAI SDK / requests"]
    end
    
    subgraph "Serving_Layer_(Code_Entities)"
        ChatMain["lmdeploy.cli.chat:main"]
        PipelineAPI["lmdeploy:pipeline"]
        FastAPIApp["lmdeploy.serve.openai.api_server:router"]
        
        subgraph "Internal_Management"
            VarInterface["VariableInterface"]
            SessionMgr["SessionManager"]
            Protocol["lmdeploy.serve.openai.protocol"]
        end
    end
    
    subgraph "Engine_Space_(Code_Entities)"
        AsyncEngine["lmdeploy.serve.core:AsyncEngine"]
        TM["lmdeploy.turbomind:TurboMind"]
        PT["lmdeploy.pytorch.engine:Engine"]
    end
    
    CLI --> ChatMain
    SDK --> PipelineAPI
    HTTP --> FastAPIApp
    
    ChatMain --> PipelineAPI
    FastAPIApp --> VarInterface
    VarInterface --> AsyncEngine
    PipelineAPI --> AsyncEngine
    
    AsyncEngine --> TM
    AsyncEngine --> PT
    
    VarInterface -- "manages" --> SessionMgr
    FastAPIApp -- "validates_with" --> Protocol
```

Sources: [lmdeploy/serve/openai/api_server.py:103-144](), [lmdeploy/cli/cli.py:164-173](), [lmdeploy/serve/openai/protocol.py:142-208](), [lmdeploy/serve/openai/api_server.py:50-51](), [lmdeploy/serve/core/async_engine.py:79-118]()

---

## Entry Points

### 4.1 Pipeline API and Command-line Interface

The Pipeline API and CLI provide synchronous and interactive ways to use LMDeploy models without running a web server. For details, see [Pipeline API and Command-line Interface](#4.1).

#### CLI Chat Interface

The `lmdeploy chat` command provides an interactive terminal interface:

```bash
lmdeploy chat <model_path> [--backend turbomind|pytorch] [options]
```

**Implementation Flow:**

```mermaid
graph LR
    EntryPoint["cli.py:CLI.chat"]
    ChatMain["lmdeploy.cli.chat:main"]
    Pipeline["lmdeploy:pipeline"]
    EngineConfig["EngineConfig"]
    
    EntryPoint --> ChatMain
    ChatMain --> Pipeline
    Pipeline -- "initializes" --> EngineConfig
```

The chat CLI is implemented in `lmdeploy/cli/chat.py`. It initializes the inference pipeline by converting CLI arguments into internal configurations like `TurbomindEngineConfig` or `PytorchEngineConfig` [lmdeploy/cli/chat.py:17-53]().

Sources: [lmdeploy/cli/cli.py:23-82](), [lmdeploy/cli/cli.py:164-173](), [lmdeploy/cli/chat.py:72-108]()

#### Python Pipeline API

The pipeline API provides programmatic access. It supports various inference parameters and can be used for offline batch inference or interactive sessions via the `pipeline` function [lmdeploy/cli/chat.py:47-52]().

#### Configuration Helpers

Shared configuration utilities in `lmdeploy/cli/utils.py`:

| Helper Function | Purpose | Location |
|----------------|---------|----------|
| `get_chat_template()` | Load `ChatTemplateConfig` from name or JSON | [lmdeploy/cli/utils.py:67-89]() |
| `get_lora_adapters()` | Parse LoRA adapter path specifications | [lmdeploy/cli/utils.py:38-64]() |
| `get_speculative_config()` | Build `SpeculativeConfig` from args | [lmdeploy/cli/utils.py:91-101]() |

Sources: [lmdeploy/cli/utils.py:38-101]()

---

### 4.2 OpenAI-compatible API Server

The API server provides HTTP/REST endpoints compatible with OpenAI's API specification. For details, see [OpenAI-compatible API Server](#4.2).

#### Server Launch

The server is launched via `lmdeploy serve api_server` [lmdeploy/cli/serve.py:30-34](). It uses a `VariableInterface` [lmdeploy/serve/openai/api_server.py:103-113]() to maintain server-wide state, including the `AsyncEngine` [lmdeploy/serve/core/async_engine.py:79]() and an optional `EngineHealthMonitor` [lmdeploy/serve/openai/api_server.py:106]().

Sources: [lmdeploy/cli/serve.py:28-147](), [lmdeploy/serve/openai/api_server.py:103-144](), [lmdeploy/serve/core/async_engine.py:79-118]()

#### OpenAI-Compatible Endpoints

The server implements core endpoints using FastAPI's `APIRouter` [lmdeploy/serve/openai/api_server.py:158](). Protocol models are defined in `lmdeploy/serve/openai/protocol.py`.

| Endpoint | Method | Request Model | Response Model |
|----------|--------|---------------|----------------|
| `/v1/chat/completions` | POST | `ChatCompletionRequest` | `ChatCompletionResponse` |
| `/v1/completions` | POST | `CompletionRequest` | `CompletionResponse` |
| `/v1/models` | GET | - | `ModelList` |
| `/v1/embeddings` | POST | `EmbeddingsRequest` | `PoolingResponse` |

Sources: [lmdeploy/serve/openai/api_server.py:173-180](), [lmdeploy/serve/openai/protocol.py:47-51](), [lmdeploy/serve/openai/protocol.py:142-208]()

---

### 4.3 Proxy Server and Multi-Model Serving

The proxy server enables distributed serving with load balancing across multiple API server nodes and supports advanced disaggregated serving. For details, see [Proxy Server and Multi-Model Serving](#4.3).

**Distributed Serving Flow**

```mermaid
graph TB
    Client["HTTP Client"]
    Proxy["lmdeploy.serve.proxy.proxy:NodeManager"]
    
    subgraph "API_Server_Cluster"
        NodeA["api_server: Node A (Prefill)"]
        NodeB["api_server: Node B (Decode)"]
    end
    
    Client --> Proxy
    Proxy -- "RoutingStrategy" --> NodeA
    Proxy -- "RoutingStrategy" --> NodeB
    
    NodeA -- "MigrationRequest" --> NodeB
```

**Disaggregated Serving (PD Disaggregation)**: Supports separating prefill and decode phases using the `EngineRole` [lmdeploy/serve/proxy/proxy.py:48](). It utilizes a `PDConnectionPool` [lmdeploy/serve/proxy/proxy.py:119]() and `MigrationRequest` [lmdeploy/messages.py:145]() for migrating KV cache data between prefill and decode nodes via protocols like RDMA [lmdeploy/serve/proxy/proxy.py:117-118]().

Sources: [lmdeploy/serve/proxy/proxy.py:71-121](), [lmdeploy/serve/proxy/proxy.py:122-137](), [lmdeploy/messages.py:11-12](), [lmdeploy/messages.py:145]()

---

## Configuration Summary

The serving layer utilizes `GenerationConfig` [lmdeploy/messages.py:36-113]() to control inference behavior.

| Category | Parameters |
|----------|------------|
| **Sampling** | `temperature`, `top_p`, `top_k`, `min_p`, `do_sample` [lmdeploy/messages.py:117-121]() |
| **Penalty** | `repetition_penalty`, `repetition_ngram_size` [lmdeploy/messages.py:122-152]() |
| **Constraints** | `max_new_tokens`, `stop_words`, `bad_words` [lmdeploy/messages.py:116-128]() |
| **Output** | `logprobs`, `response_format`, `include_stop_str_in_output` [lmdeploy/messages.py:132-137]() |

Sources: [lmdeploy/messages.py:36-153](), [lmdeploy/serve/openai/protocol.py:142-185]()

---


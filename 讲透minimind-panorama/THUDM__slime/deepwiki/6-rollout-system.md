<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 6 Rollout System · fetched 2026-11-26 -->

# Rollout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)

</details>



The Rollout System is responsible for generating training data by executing inference on policy models through SGLang engines [slime/ray/rollout.py:36-42](). It coordinates prompt management, batched generation requests via `GenerateState` [slime/rollout/sglang_rollout.py:84-122](), reward computation, dynamic sample filtering, and conversion of generated samples into training-ready formats. This system operates independently fromtraining backends, communicating via Ray ObjectRefs and HTTP endpoints for zero-copy or distributed data transfer.

For information about training with generated rollout data, see [Training System (Megatron Backend)](#5). For weight synchronization from training back to inference engines, see [Weight Synchronization System](#7). For data source configuration and prompt management, see [Data Pipeline](#8).

---

## Architecture Overview

The Rollout System consists of several cooperating components orchestrated by `RolloutManager` [slime/ray/rollout.py:36-44]().

Title: Rollout System Architecture (Code Entity Space)
```mermaid
graph TB
    subgraph "OrchestrationLayer"
        RM["RolloutManager"]
        DS["DataSource"]
    end
    
    subgraph "RouterLayer"
        Router["SlimeRouter"]
    end
    
    subgraph "InferenceEnginePool"
        E1["SGLangEngine0"]
        E2["SGLangEngine1"]
        EN["SGLangEngineN"]
    end
    
    subgraph "GenerationLogic"
        GenRollout["generate_rollout"]
        GenState["GenerateState"]
        GenFn["generate"]
        RMHub["RewardModels"]
    end
    
    subgraph "HealthAndRecovery"
        Monitor["RolloutHealthMonitor"]
        Recovery["recover_rollout_engines"]
    end
    
    RM -->|"get_samples"| DS
    RM -->|"calls"| GenRollout
    GenRollout -->|"manages"| GenState
    GenState -->|"HTTP POST /generate"| Router
    Router -->|"load balance"| E1
    Router -->|"load balance"| E2
    Router -->|"load balance"| EN
    GenFn -->|"async_rm"| RMHub
    
    Monitor -->|"periodic /health_generate"| E1
    Monitor -->|"periodic /health_generate"| E2
    Monitor -->|"periodic /health_generate"| EN
    Monitor -->|"on failure"| Recovery
    Recovery -->|"restart & sync weights"| E1
    
    GenRollout -->|"converts"| RM
    RM -->|"split by DP rank"| TrainActors["MegatronTrainRayActor"]
```
Sources: [slime/ray/rollout.py:36-126](), [slime/rollout/sglang_rollout.py:84-122](), [slime/backends/sglang_utils/sglang_engine.py:33-112]()

**Key Responsibilities:**

- `RolloutManager`: The central Ray actor that coordinates generation, manages engine lifecycle, and converts `Sample` objects into training format [slime/ray/rollout.py:36-44]().
- `SGLangEngine`: A Ray actor that launches and manages individual SGLang HTTP server processes [slime/backends/sglang_utils/sglang_engine.py:33-75](), [slime/backends/sglang_utils/sglang_engine.py:113-182]().
- `ServerGroup`: Organizes engines into logical groups (e.g., regular, prefill, or decode) with placement group constraints [slime/ray/rollout.py:73-86]().
- `GenerateState`: A singleton managed via `SingletonMeta` [slime/utils/misc.py:25-25]() that tracks global generation parameters, tokenizers, processors, and concurrency semaphores [slime/rollout/sglang_rollout.py:84-122]().
- `RolloutHealthMonitor`: Detects engine failures via health endpoints and triggers recovery workflows.

Sources: [slime/ray/rollout.py:36-126](), [slime/rollout/sglang_rollout.py:84-122](), [slime/backends/sglang_utils/sglang_engine.py:33-182](), [slime/utils/misc.py:25-25]()

---

## 6.1. RolloutManager and Generation Pipeline

The `RolloutManager` is the central Ray actor that orchestrates the data generation cycle [slime/ray/rollout.py:36-44](). It manages a pool of `SGLangEngine` actors and handles the high-level generation loop, including weight update triggers, streaming pipelines, and sample collection via `DataSource` [slime/ray/rollout.py:87-126](). 

For details, see [RolloutManager and Generation Pipeline](#6.1).

Title: RolloutManager Initialization Flow (Code Entity Space)
```mermaid
graph LR
    Init["RolloutManager.__init__"]
    LoadDS["Load DataSource"]
    LoadRollout["Load generate_rollout"]
    StartServers["start_rollout_servers"]
    InitEngines["SGLangEngine.init"]
    
    Init --> LoadDS
    Init --> LoadRollout
    Init --> StartServers
    StartServers --> InitEngines
```
Sources: [slime/ray/rollout.py:44-135]()

---

## 6.2. SGLang Engine Integration

Slime integrates with SGLang by launching dedicated `SGLangEngine` Ray actors [slime/backends/sglang_utils/sglang_engine.py:113-140](). These actors wrap SGLang HTTP servers, providing endpoints for generation and advanced features like prefill-decode disaggregation. The integration maps GPU assignments via `get_base_gpu_id` [slime/backends/sglang_utils/sglang_engine.py:23-30]() and supports external pre-launched engines [slime/backends/sglang_utils/sglang_engine.py:178-185]().

For details, see [SGLang Engine Integration](#6.2).

Sources: [slime/backends/sglang_utils/sglang_engine.py:23-30](), [slime/backends/sglang_utils/sglang_engine.py:113-185]()

---

## 6.3. Router Architecture and Load Balancing

The system uses a router (`SlimeRouter` and `sglang-router`) to distribute generation requests across available engines, supporting consistent hashing and session-based routing. The `get_model_url` utility returns specific model router endpoints configured via `--sglang-config` [slime/rollout/sglang_rollout.py:65-81]().

For details, see [Router Architecture and Load Balancing](#6.3).

Sources: [slime/rollout/sglang_rollout.py:65-81]()

---

## 6.4. Generation and Sampling

Generation requests are executed via asynchronous HTTP calls. The `GenerateState` singleton handles sampling configurations (`temperature`, `top_p`, `top_k`, `max_new_tokens`) and request semaphores [slime/rollout/sglang_rollout.py:84-122](). The `generate` function prepares payloads using `_prepare_prompt_ids` [slime/rollout/sglang_rollout.py:43-62]().

For details, see [Generation and Sampling](#6.4).

Sources: [slime/rollout/sglang_rollout.py:43-122]()

---

## 6.5. Reward Models and Evaluation

Generated responses are evaluated and scored using reward models via `async_rm` and `batched_async_rm` [slime/rollout/sglang_rollout.py:34-34](). Reward integration occurs within generation tasks to provide immediate feedback, complemented by custom reward post-processing hooks.

For details, see [Reward Models and Evaluation](#6.5).

Sources: [slime/rollout/sglang_rollout.py:34-34]()

---

## 6.6. Sample Processing and Dynamic Filtering

Generated data is structured using the `Sample` dataclass, which tracks status transitions, token sequences, and log probabilities. The pipeline applies dynamic sampling filters and custom conversion functions to prepare high-quality batches for training.

For details, see [Sample Processing and Dynamic Filtering](#6.6).

Sources: [slime/rollout/sglang_rollout.py:19-20]()

---

## 6.7. Multimodal and Multi-Turn Support

Multimodal inputs (images and videos) are processed via the `processor` loaded in `GenerateState` [slime/rollout/sglang_rollout.py:89-93]() and helper functions like `encode_image_for_rollout_engine` [slime/rollout/sglang_rollout.py:28-28](). The `_prepare_prompt_ids` function handles multimodal prompt expansion and input ID reuse [slime/rollout/sglang_rollout.py:43-62]().

For details, see [Multimodal and Multi-Turn Support](#6.7).

Sources: [slime/rollout/sglang_rollout.py:28-28](), [slime/rollout/sglang_rollout.py:43-62](), [slime/rollout/sglang_rollout.py:89-93]()

---


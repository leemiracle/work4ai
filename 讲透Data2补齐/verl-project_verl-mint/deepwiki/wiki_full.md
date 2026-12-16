# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [pyproject.toml](pyproject.toml)

</details>



`verl-mint` is the commercial open-source edition of the [MinT](https://mint-console.macaron.xin/) training runtime, built in collaboration with [veRL](https://github.com/verl-project/verl) [README.md:16-22](). It provides a high-performance, API-driven execution layer for Large Language Model (LLM) training and Reinforcement Learning (RL) workloads.

The project allows teams to run MinT-style workflows—including session management, checkpointing, and experience collection—on their own infrastructure (GPUs, Ray clusters, or local machines) while maintaining compatibility with the MinT SDK [README.md:18-20]().

### Purpose and Scope
The primary goal of `verl-mint` is to bridge the gap between high-level training mental models (sessions, futures, samplers) and low-level distributed execution engines like veRL and Ray [README.md:162-163](). It exposes a FastAPI-based control plane that manages the lifecycle of training sessions and delegates heavy computation to specialized backends [README.md:161-163]().

### High-Level Architecture
The system is organized into a layered architecture that transitions from a RESTful API boundary down to distributed execution on a Ray cluster.

#### System Flow: API to Execution
The following diagram illustrates how a client request traverses the system layers to reach the execution backends.

**Request Flow Architecture**
```mermaid
graph TD
    subgraph "Client Space"
        SDK["MinT SDK (mindlab-toolkit)"]
    end

    subgraph "FastAPI Application Layer"
        APP["app.py (FastAPI)"]
        FS["InMemoryFutureStore"]
    end

    subgraph "Core Service Layer"
        MS["MintService"]
        BR["BackendRouter"]
    end

    subgraph "Backend Implementation Layer"
        VB["VerlTrainingBackend"]
        QB["QwenSFTTrainingBackend"]
        FB["FakeTrainingBackend"]
    end

    SDK -- "HTTP REST" --> APP
    APP -- "calls" --> MS
    MS -- "delegates" --> BR
    BR -- "routes to" --> VB
    BR -- "routes to" --> QB
    BR -- "routes to" --> FB
    APP -- "polls status" --> FS
```
**Sources:** [README.md:161-163](), [pyproject.toml:38-43](), [README.md:20-22]()

### Major Subsystems

#### 1. Getting Started
The project uses `uv` for dependency management and defines several optional dependency groups (extras) such as `ray`, `server`, and `smoke` to tailor the environment for different roles (e.g., API node vs. compute worker) [pyproject.toml:40-73](). The primary entry point for the service is the `verl-mint serve` CLI command [pyproject.toml:37-38]().

For details, see [Getting Started](#1.1).

#### 2. FastAPI Application Layer
The application layer, centered in `app.py`, provides the HTTP interface. It handles asynchronous task management through an `InMemoryFutureStore`, allowing long-running training operations to return a `request_id` immediately while the client polls for results [README.md:166-173]().

For details, see [FastAPI Application Layer](#3).

#### 3. Core Service Layer
This layer contains the business logic for managing training and inference. The `MintService` orchestrates sub-services like `TrainingService` and `RolloutService`, while the `BackendRouter` maintains the registry of active sessions and ensures requests are routed to the correct backend instance [README.md:161-163]().

For details, see [Core Service Layer](#2).

#### 4. Backend Implementations
`verl-mint` supports multiple backends to accommodate different use cases:
*   **veRL Backend:** The recommended path for model-backed distributed training using Ray [README.md:162-163]().
*   **Qwen SFT Backend:** A local PyTorch-based backend for diagnostic SFT and DPO paths [README.md:86-91]().
*   **Fake Backend:** A lightweight backend used for contract validation and testing [README.md:79-84]().

For details, see [Backend Implementations](#4).

#### 5. Model Registry and Storage
The system includes a centralized `ModelConfig` registry that defines parallelism strategies (TP/PP/DP) for supported models like Qwen [README.md:34-41](). Artifact management is handled via a `LocalStorageRepo` that supports specialized URI schemes like `mint://` and `repo://` for referencing checkpoints across shared filesystems [README.md:62-63]().

For details, see [Model Registry and Storage](#5).

### Support Matrix

| Category | Supported Features |
| :--- | :--- |
| **Algorithms** | SFT (LoRA), GRPO (Group Relative Policy Optimization), DPO (Planned) [README.md:28-32]() |
| **Models** | Qwen series (0.6B, 4B, 30B validated) [README.md:36-41]() |
| **Execution** | Local (Single GPU/CPU), Distributed (Ray + veRL) [README.md:154-158]() |

**Sources:** [README.md:24-42](), [pyproject.toml:5-28]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [src/verl_mint/cli.py](src/verl_mint/cli.py)
- [src/verl_mint/defaults.py](src/verl_mint/defaults.py)
- [uv.lock](uv.lock)
- [uv.toml](uv.toml)

</details>



This page covers the installation, configuration, and initial execution of the `verl-mint` service. `verl-mint` provides a unified HTTP interface for LLM training and inference, supporting multiple backends including `veRL` and `Qwen-SFT`.

## Installation and Dependency Groups

`verl-mint` uses a modular dependency structure defined in `pyproject.toml` to allow for lightweight client installations or heavy, GPU-accelerated server installations [pyproject.toml:40-73]().

### Core Installation
The base package includes only the minimal requirements for the FastAPI application layer [pyproject.toml:28-28]().

```bash
pip install verl-mint
```

### Optional Dependency Groups
You can install specific extras based on your role (client vs. server) and the backend you intend to use:

| Group | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `client` | For SDK usage and interacting with a remote server. | `mindlab-toolkit` |
| `server` | Minimal requirements to run the HTTP gateway. | `uvicorn` |
| `ray` | Required for distributed training via the `veRL` backend. | `ray[default]` |
| `qwen-sft` | Local PyTorch/Transformers/PEFT backend for Qwen models. | `torch`, `transformers`, `peft`, `accelerate` |
| `smoke` | Comprehensive set for running end-to-end smoke tests. | `mindlab-toolkit`, `torch`, `transformers`, `peft` |
| `dev` / `test` | Development tools and testing frameworks. | `pytest`, `httpx`, `build` |

**Sources:** [pyproject.toml:40-73]()

---

## Environment Variables

The runtime behavior of `verl-mint` is controlled via several environment variables. These manage model paths, storage locations, and distributed execution settings.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `VERL_MINT_STORAGE_ROOT` | Filesystem root for checkpoints and weights. | `/tmp/verl-mint-storage` |
| `VERL_MINT_SHARED_STORAGE_ROOTS` | Colon-separated list of roots visible across all nodes. | N/A |
| `VERL_MINT_STORAGE_SHARED` | Set to `1` to bypass shared storage validation. | `0` |
| `VERL_MINT_MODEL_PATH` | Path or HF ID for the base model. | `Qwen/Qwen3-0.6B` |
| `VERL_MINT_QWEN_MODEL_PATH` | Specific override for local Qwen weights. | N/A |
| `VERL_MINT_RUNTIME_ENV_ROOT` | Root for `veRL` runtime environment isolation. | N/A |
| `VERL_CONFIG_DIR` | Directory containing Hydra configurations for `veRL`. | N/A |

**Sources:** [src/verl_mint/cli.py:83-95](), [src/verl_mint/defaults.py:3-7](), [.env.example:1-12]()

---

## The CLI Entrypoint: `verl-mint serve`

The primary way to start the service is via the `verl-mint` CLI [src/verl_mint/cli.py:76-105](), which is registered as a project script [pyproject.toml:37-38]().

### Usage
```bash
verl-mint serve --backend verl --model-path /path/to/model --port 8000
```

### Argument Surface
The `serve` command configures the `MintService` and registers backends before launching the `uvicorn` server [src/verl_mint/cli.py:38-73]().

- `--host` / `--port`: Network interface and port for the FastAPI app [src/verl_mint/cli.py:81-82]().
- `--backend`: Choose between `verl` (distributed) or `qwen` (local Transformers/PEFT) [src/verl_mint/cli.py:84]().
- `--storage-root`: Path for local storage persistence [src/verl_mint/cli.py:83]().
- `--training-backend-id`: The unique identifier for the training backend session [src/verl_mint/cli.py:86]().
- `--verl-config-name`: The Hydra config name (e.g., `ppo_trainer`) when using the `veRL` backend [src/verl_mint/cli.py:89]().

**Sources:** [src/verl_mint/cli.py:76-101](), [pyproject.toml:37-38]()

---

## Implementation Detail: Service Initialization

The `_serve` function in `cli.py` acts as the factory for the runtime. It instantiates the `MintService` with a `LocalStorageRepo` and populates the `BackendRegistry` [src/verl_mint/cli.py:38-73]().

### Data Flow: CLI to Server
The following diagram illustrates how CLI arguments are transformed into internal service components.

Title: CLI Initialization and Backend Registration
```mermaid
graph TD
    subgraph "CLI_Layer [src/verl_mint/cli.py]"
        START["main()"] --> PARSE["argparse.ArgumentParser"]
        PARSE --> SERVE["_serve(args)"]
    end

    subgraph "Service_Layer [src/verl_mint/service.py]"
        MS["MintService"]
        BR["BackendRegistry (via service.backends)"]
    end

    subgraph "Backend_Implementations"
        VTB["VerlTrainingBackend [src/verl_mint/backends/verl.py]"]
        QTB["QwenSFTTrainingBackend [src/verl_mint/backends/qwen_sft.py]"]
        NIB["_NoopInferenceBackend [src/verl_mint/cli.py]"]
    end

    SERVE --> MS
    SERVE -- "if backend=='verl'" --> VTB
    SERVE -- "if backend=='qwen'" --> QTB
    
    VTB --> BR
    QTB --> BR
    NIB --> BR
    
    MS --> APP["create_app(service) [src/verl_mint/app.py]"]
    APP --> UV["uvicorn.run()"]
```
**Sources:** [src/verl_mint/cli.py:38-73](), [src/verl_mint/cli.py:17-20](), [src/verl_mint/service.py:13-13]()

### Model Configuration and Defaults
The system defaults to `Qwen/Qwen3-0.6B` as defined in `defaults.py` [src/verl_mint/defaults.py:3-3](). When the `veRL` backend is selected, the CLI builds a `trainer_config` dictionary that maps CLI flags to `veRL` specific parameters like `run_ppo` and `remote_run_ppo` [src/verl_mint/cli.py:22-35]().

Title: Model Configuration Mapping
```mermaid
graph LR
    subgraph "Input_Space"
        ENV_PATH["ENV: VERL_MINT_MODEL_PATH"]
        CLI_PATH["--model-path"]
        DEF_PATH["DEFAULT_BASE_MODEL_ID"]
    end

    subgraph "Entity_Space"
        CFG["_trainer_config [src/verl_mint/cli.py:22]"]
        VTB_INIT["VerlTrainingBackend.__init__ [src/verl_mint/backends/verl.py]"]
        QTB_INIT["QwenSFTTrainingBackend.__init__ [src/verl_mint/backends/qwen_sft.py]"]
    end

    CLI_PATH --> VTB_INIT
    ENV_PATH --> VTB_INIT
    DEF_PATH --> VTB_INIT

    CLI_PATH --> QTB_INIT
    
    CFG -- "backend_kwargs" --> VTB_INIT
```
**Sources:** [src/verl_mint/cli.py:22-35](), [src/verl_mint/cli.py:85-85](), [src/verl_mint/defaults.py:3-3]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/__init__.py](src/verl_mint/__init__.py)
- [src/verl_mint/app.py](src/verl_mint/app.py)
- [src/verl_mint/router.py](src/verl_mint/router.py)
- [src/verl_mint/service.py](src/verl_mint/service.py)

</details>



The `verl-mint` system is designed as a layered, multi-backend service for Large Language Model (LLM) training and inference. It abstracts complex distributed training frameworks (like Ray and Megatron-LM) behind a unified REST API, enabling clients to perform high-level operations such as Reinforcement Learning from Human Feedback (RLHF), Proximal Policy Optimization (PPO), and Generative Representative Policy Optimization (GRPO) without managing low-level infrastructure.

## System Architecture Layers

The architecture follows a strict delegation pattern from the external interface down to concrete hardware-accelerated implementations.

### 1. Application Layer (FastAPI)
The entry point for the service is `src/verl_mint/app.py`. It provides a FastAPI-based gateway that handles HTTP request parsing, Pydantic schema validation, and asynchronous task management.
*   **Key Class**: `FastAPI` application instance created via `create_app` [src/verl_mint/app.py:530-550]().
*   **Async Management**: Long-running operations (like training steps) are managed by the `InMemoryFutureStore` [src/verl_mint/future_store.py:10-25](), allowing clients to submit a job and poll for results using a `request_id`.

### 2. Service Layer (MintService)
The `MintService` acts as a facade that orchestrates sub-services. It is responsible for high-level business logic, such as resolving URI schemes (`mint://`, `repo://`) and ensuring storage requirements are met for distributed environments.
*   **Key Class**: `MintService` [src/verl_mint/service.py:270-285]().
*   **Sub-Services**:
    *   `TrainingService`: Manages model lifecycle and training operations [src/verl_mint/service.py:58-62]().
    *   `InferenceService`: Handles generation and sampling [src/verl_mint/service.py:42-45]().
    *   `RolloutService`: Manages experience collection for RL [src/verl_mint/service.py:240-245]().
    *   `BackendRegistryService`: Handles backend discovery [src/verl_mint/service.py:31-33]().

### 3. Routing Layer (BackendRouter)
The `BackendRouter` maintains the mapping between logical session IDs and physical backend instances. It tracks `TrainingSessionRecord` and `RolloutSessionRecord` objects to ensure state consistency.
*   **Key Class**: `BackendRouter` [src/verl_mint/router.py:86-90]().
*   **Session Management**: It validates `batch_codec` compatibility and updates `TrainState` after every training operation [src/verl_mint/router.py:173-178]().

### 4. Backend Implementation Layer
Concrete backends implement the `TrainingBackend` or `InferenceBackend` interfaces.
*   **Qwen SFT**: A local, single-GPU backend using Hugging Face `transformers` and `peft` [src/verl_mint/backends/qwen_sft.py]().
*   **veRL**: A distributed backend using Ray to scale Megatron-LM and vLLM across multiple nodes [src/verl_mint/backends/verl.py]().

**Sources**: [src/verl_mint/app.py:530-600](), [src/verl_mint/service.py:1-400](), [src/verl_mint/router.py:1-200](), [src/verl_mint/future_store.py:1-50]().

---

## Data Flow: CLI to Backend

The following diagram traces a `train_step` request from the CLI through the system layers.

### Request Execution Flow
```mermaid
graph TD
    subgraph "Client Space"
        CLI["CLI / SDK"]
    end

    subgraph "FastAPI Application Layer (app.py)"
        API_ROUTE["POST /v1/models/{id}/train_step"]
        F_STORE["InMemoryFutureStore.put()"]
    end

    subgraph "Service Layer (service.py)"
        M_SERV["MintService.training.train_step()"]
        S_RESOLVE["LocalStorageRepo.resolve_for_read()"]
    end

    subgraph "Routing Layer (router.py)"
        ROUTER["BackendRouter.run_train_op()"]
        REGISTRY["BackendRegistry.get(backend_id)"]
    end

    subgraph "Backend Implementation (verl.py / qwen_sft.py)"
        B_EXEC["TrainingBackend.run_train_op()"]
        RAY["Ray Remote Task (if veRL)"]
    end

    CLI --> API_ROUTE
    API_ROUTE --> F_STORE
    API_ROUTE -- "delegates to" --> M_SERV
    M_SERV -- "resolves URIs" --> S_RESOLVE
    M_SERV --> ROUTER
    ROUTER -- "looks up" --> REGISTRY
    ROUTER -- "calls" --> B_EXEC
    B_EXEC --> RAY
```
**Sources**: [src/verl_mint/app.py:1008-1025](), [src/verl_mint/service.py:228-238](), [src/verl_mint/router.py:173-179](), [src/verl_mint/future_store.py:35-45]().

---

## The `mint://` URI Scheme and Storage

MinT uses a specialized URI scheme to handle model weights and checkpoints across different storage backends (Local vs. Shared/S3). The `LocalStorageRepo` resolves these URIs into absolute filesystem paths.

| URI Scheme | Description | Resolution Logic |
| :--- | :--- | :--- |
| `mint://{path}` | Internal MinT storage | Maps to `VERL_MINT_STORAGE_ROOT` [src/verl_mint/storage.py:84-90]() |
| `repo://{path}` | Alias for MinT storage | Maps to `VERL_MINT_STORAGE_ROOT` [src/verl_mint/storage.py:84-90]() |
| `file://{path}` | Standard local path | Resolved via `Path.resolve()` [src/verl_mint/service.py:80-82]() |

### Storage Enforcement
The `TrainingService` enforces `require_shared_path` when a backend (like veRL) indicates that it requires shared storage for distributed checkpoint I/O (`requires_shared_checkpoint_io`) [src/verl_mint/service.py:123-125]().

**Sources**: [src/verl_mint/storage.py:65-120](), [src/verl_mint/service.py:63-112]().

---

## Component Mapping: Code Entities

This diagram bridges the conceptual system components to the specific classes and files that implement them.

### System Entity Map
```mermaid
classDiagram
    class FastAPI_App {
        app.py
        +create_app()
        +InMemoryFutureStore
    }
    class MintService {
        service.py
        +TrainingService
        +InferenceService
        +RolloutService
    }
    class BackendRouter {
        router.py
        +BackendRegistry
        +TrainingSessionRecord
    }
    class TrainingBackend {
        backends/base.py
        +open_session(SessionSpec)
        +run_train_op(TrainOpRequest)
    }
    class LocalStorageRepo {
        storage.py
        +resolve_for_read(uri)
        +resolve_for_write(uri)
    }

    FastAPI_App --> MintService : "uses"
    MintService --> BackendRouter : "delegates to"
    MintService --> LocalStorageRepo : "resolves paths"
    BackendRouter --> TrainingBackend : "executes on"
```
**Sources**: [src/verl_mint/app.py:530-550](), [src/verl_mint/service.py:31-45](), [src/verl_mint/router.py:86-90](), [src/verl_mint/backends/base.py:54-70](), [src/verl_mint/storage.py:65-75]().

---

## Ray and Distributed Execution

When the `VerlTrainingBackend` is used, the architecture extends into a Ray cluster:
1.  **Driver**: The `verl-mint` server runs as a Ray driver process.
2.  **Workers**: Training is executed across Ray Actors managed by `VerlPPOJobRunner` or `VerlTrainingBackend`.
3.  **Isolation**: The backend uses `VERL_MINT_RUNTIME_ENV_ROOT` to manage isolated environments for different training jobs, ensuring that library versions and environment variables do not conflict between sessions [src/verl_mint/backends/verl.py:45-60]().

**Sources**: [src/verl_mint/backends/verl.py:200-250]().

---

# Page: Core Service Layer

# Core Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/__init__.py](src/verl_mint/__init__.py)
- [src/verl_mint/router.py](src/verl_mint/router.py)
- [src/verl_mint/service.py](src/verl_mint/service.py)

</details>



The **Core Service Layer** constitutes the internal business logic of the verl-mint system. It sits between the [FastAPI Application Layer](#3) and the [Backend Implementations](#4), providing a structured API for model lifecycle management, training operations, and inference. This layer is responsible for session management, URI resolution for checkpoints, and routing requests to the appropriate hardware backends.

### Service Architecture Overview

The architecture is centered around the `MintService`, which acts as a facade for four specialized sub-services. These sub-services interact with the `BackendRouter` to dispatch work to registered backends.

#### Service Orchestration
The following diagram illustrates how the core services interact with the router and backends.

**Service-to-Backend Mapping**
```mermaid
graph TD
    subgraph "Service Layer"
        MS["MintService"]
        TS["TrainingService"]
        IS["InferenceService"]
        RS["RolloutService"]
        BRS["BackendRegistryService"]
    end

    subgraph "Routing Layer"
        BR["BackendRouter"]
        REG["BackendRegistry"]
    end

    subgraph "Backends"
        TB["TrainingBackend"]
        IB["InferenceBackend"]
    end

    MS --> TS
    MS --> IS
    MS --> RS
    MS --> BRS

    TS & IS & RS & BRS --> BR
    BR --> REG
    BR -- "dispatch" --> TB
    BR -- "dispatch" --> IB
```
Sources: [src/verl_mint/service.py:31-40](), [src/verl_mint/service.py:42-55](), [src/verl_mint/service.py:58-61](), [src/verl_mint/service.py:1222-1225](), [src/verl_mint/router.py:86-90]()

---

### MintService and Sub-Services

The `MintService` is the primary entry point for the application layer [src/verl_mint/service.py:1222-1241](). It decomposes functionality into four specialized components:

*   **`TrainingService`**: Manages the model lifecycle, including creation from URIs, weight loading/saving, and execution of training operations like `forward_backward` and `train_step` [src/verl_mint/service.py:58-257]().
*   **`InferenceService`**: Provides a high-level interface for text generation using registered inference backends [src/verl_mint/service.py:42-55]().
*   **`RolloutService`**: Orchestrates RL experience collection by bridging an `InferenceBackend` (for sampling) with a `TrainingBackend` (for state tracking) [src/verl_mint/service.py:270-324]().
*   **`BackendRegistryService`**: Handles the registration and discovery of backend implementations [src/verl_mint/service.py:31-40]().

For detailed implementation details of these services, see [MintService and Sub-Services](#2.1).

---

### BackendRouter and Session Management

The `BackendRouter` is the central coordinator that maintains the mapping between virtual session IDs and physical backend instances. It manages two types of session records:
1.  **`TrainingSessionRecord`**: Tracks the active `TrainingBackend`, the current `TrainState`, and the `batch_codec` used for validation [src/verl_mint/router.py:41-51]().
2.  **`RolloutSessionRecord`**: Links an inference backend and a training session for coordinated RL rollouts [src/verl_mint/router.py:54-61]().

The router ensures that operations are only performed on backends that support the required `BackendKind` (e.g., preventing a training call to an inference-only backend) [src/verl_mint/router.py:102-107]().

For details on session lifecycles and error handling, see [BackendRouter and Session Management](#2.2).

---

### Data Contracts and Schemas

Communication between the service layer and backends is strictly governed by frozen dataclasses defined in `contracts.py`. This ensures type safety and consistency across different backend implementations (e.g., Qwen vs. veRL).

**Core Entity Relationships**
```mermaid
classDiagram
    class SessionSpec {
        +str session_id
        +str backend_id
        +str batch_codec
    }
    class TrainOpRequest {
        +TrainOp op
        +str batch_codec
        +Any batch_payload
    }
    class TrainingSessionView {
        +str session_id
        +TrainState state
        +str status
    }
    class GenerateRequest {
        +str prompt
        +dict sampling
    }

    SessionSpec --|> TrainingSessionView : "creates"
    TrainOpRequest --|> TrainOpResult : "produces"
    GenerateRequest --|> GenerateResult : "produces"
```

The service layer also handles the conversion of external Pydantic models (from `schemas.py`) into these internal contracts.

For a full reference of the data structures, see [Data Contracts and Schemas](#2.3).

Sources: [src/verl_mint/contracts.py:1-25](), [src/verl_mint/router.py:109-127](), [src/verl_mint/service.py:193-208]()

---

# Page: MintService and Sub-Services

# MintService and Sub-Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/__init__.py](src/verl_mint/__init__.py)
- [src/verl_mint/service.py](src/verl_mint/service.py)

</details>



The `MintService` acts as the primary orchestration layer of the verl-mint system. It serves as the bridge between the FastAPI application layer and the `BackendRouter`, providing a structured API for training, inference, and rollout operations. Rather than implementing logic directly, `MintService` decomposes its responsibilities into four specialized sub-services that manage specific domains of the model lifecycle.

## MintService Architecture

`MintService` aggregates four sub-services into a single entry point used by the REST API. It initializes these services by passing a shared `BackendRouter` and a `LocalStorageRepo`.

### Service Composition
| Sub-Service | Responsibility | Key Interactions |
| :--- | :--- | :--- |
| `TrainingService` | Model lifecycle, training steps, and state management. | `BackendRouter`, `LocalStorageRepo` |
| `InferenceService` | Stateless text generation and sampling. | `BackendRouter` |
| `RolloutService` | Experience collection and distributed RL rollouts. | `BackendRouter`, `LocalStorageRepo` |
| `BackendRegistryService` | Registration and listing of available backends. | `BackendRouter` |

**Sources:**
- `MintService` definition: [src/verl_mint/service.py:345-364]()
- Sub-service definitions: [src/verl_mint/service.py:31-342]()

## TrainingService

The `TrainingService` manages the lifecycle of training sessions (`TrainingSessionView`) and coordinates execution of training operations. It is responsible for path resolution of checkpoints and ensuring that shared storage requirements are met for specific backend configurations.

### Model Lifecycle and State
`TrainingService` provides methods to create, load, and save model states. It leverages `LocalStorageRepo` to resolve `mint://` and `repo://` URIs into local filesystem paths before passing them to the backend [src/verl_mint/service.py:63-66]().

- **`create_model_from_state`**: A composite operation that opens a session and immediately triggers a `load_weights` call [src/verl_mint/service.py:143-168]().
- **`save_state`**: Captures the current `TrainState` (step, global_step, epoch) and requests a checkpoint from the backend [src/verl_mint/service.py:284-307]().

### Training Operations
It delegates computation to the `BackendRouter` via `TrainOpRequest` objects. It supports several operational modes defined in `TrainOp`:
- **`forward`**: Computes losses or logits [src/verl_mint/service.py:193-208]().
- **`forward_backward`**: Executes a forward pass followed by gradient computation [src/verl_mint/service.py:210-226]().
- **`train_step`**: A complete iteration including forward, backward, and optimizer update [src/verl_mint/service.py:228-244]().
- **`optim_step`**: Updates weights using accumulated gradients [src/verl_mint/service.py:246-261]().

### Portable URI Resolution
For RL workloads (like Reverse KL), the service ensures that reference model paths are accessible across distributed nodes by enforcing `require_shared_path` if the backend indicates `requires_portable_reference_uri` [src/verl_mint/service.py:76-112]().

**Sources:**
- `TrainingService` class: [src/verl_mint/service.py:58-307]()
- `TrainOp` enum: [src/verl_mint/contracts.py:19-25]() (referenced via import)

## InferenceService

The `InferenceService` provides a simplified interface for stateless generation. Unlike the training service, it does not manage session state explicitly but requires a `backend_id` to route requests to an `InferenceBackend`.

- **`generate`**: Accepts a prompt and sampling parameters, wrapping them into a `GenerateRequest` for the router [src/verl_mint/service.py:46-55]().

**Sources:**
- `InferenceService` class: [src/verl_mint/service.py:42-55]()

## RolloutService

The `RolloutService` manages `RolloutSessionRecord` instances. It is specifically designed for Reinforcement Learning workflows where experience collection (sampling) is decoupled from training.

### Experience Collection
The `collect` method triggers the collection of experience batches. It supports `GRPO` reference snapshots by resolving reference model paths before dispatching the request [src/verl_mint/service.py:321-332]().

### Distributed Training
The `train` method allows the service to trigger a training iteration on a rollout session, typically used in PPO/GRPO loops where the backend (e.g., `VerlPPOJobRunner`) manages the distributed synchronization [src/verl_mint/service.py:334-342]().

**Sources:**
- `RolloutService` class: [src/verl_mint/service.py:309-342]()

## BackendRegistryService

This service provides administrative access to the `BackendRegistry` inside the router. It allows for runtime registration of new backend instances and discovery of available hardware/software configurations.

- **`register`**: Adds a `Backend` instance associated with a `BackendSpec` [src/verl_mint/service.py:35-36]().
- **`list`**: Returns all registered `BackendSpec` objects [src/verl_mint/service.py:38-39]().

**Sources:**
- `BackendRegistryService` class: [src/verl_mint/service.py:31-39]()

## Data Flow and Delegation

The following diagram illustrates how `MintService` coordinates between the API requests and the underlying `BackendRouter`.

### System Logic to Code Entity Mapping
| Logical Component | Code Entity | File |
| :--- | :--- | :--- |
| **Service Entry** | `MintService` | `src/verl_mint/service.py` |
| **Training Logic** | `TrainingService` | `src/verl_mint/service.py` |
| **Request Routing** | `BackendRouter` | `src/verl_mint/router.py` |
| **Storage Resolver** | `LocalStorageRepo` | `src/verl_mint/storage.py` |

### Service Delegation Diagram
This diagram shows the flow of a `train_step` request through the service layer.

```mermaid
sequenceDiagram
    participant API as "FastAPI /train_step"
    participant MS as "MintService"
    participant TS as "TrainingService"
    participant BR as "BackendRouter"
    participant LSR as "LocalStorageRepo"

    API->>MS: train_step(model_id, payload)
    MS->>TS: train_step(model_id, payload)
    TS->>BR: get_session_view(model_id)
    BR-->>TS: TrainingSessionView(batch_codec="json")
    TS->>BR: forward_backward_ppo(model_id, TrainOpRequest)
    BR->>BR: validate_session(model_id)
    Note over BR: Routes to Backend Implementation
    BR-->>TS: TrainOpResult
    TS-->>MS: TrainOpResult
    MS-->>API: TrainOpResult
```
**Sources:**
- `MintService` delegation: [src/verl_mint/service.py:386-388]()
- `TrainingService.train_step`: [src/verl_mint/service.py:228-244]()
- `BackendRouter` validation: [src/verl_mint/router.py:150-165]() (implied)

### Model Creation Flow
This diagram bridges the "Model Management" space to the specific `SessionSpec` and `BackendSpec` entities in code.

```mermaid
graph TD
    A["API: create_model_from_state"] --> B["TrainingService.create_model_from_state"]
    B --> C["TrainingService._resolve_checkpoint_uri"]
    C --> D["LocalStorageRepo.resolve_for_read"]
    D -- "Local Path" --> B
    B --> E["BackendRouter.open_training_session"]
    E --> F["SessionSpec"]
    F --> G["BackendRegistry.get_backend"]
    G --> H["Backend.on_session_open"]
```
**Sources:**
- `create_model_from_state` logic: [src/verl_mint/service.py:143-168]()
- `_resolve_checkpoint_uri`: [src/verl_mint/service.py:63-66]()
- `open_training_session`: [src/verl_mint/router.py:207-227]() (implied)

---

# Page: BackendRouter and Session Management

# BackendRouter and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/contracts.py](src/verl_mint/contracts.py)
- [src/verl_mint/errors.py](src/verl_mint/errors.py)
- [src/verl_mint/router.py](src/verl_mint/router.py)

</details>



The `BackendRouter` serves as the central orchestration hub within the `verl-mint` service layer. It manages the lifecycle of training and rollout sessions, validates data contracts between clients and backends, and maintains the `TrainState` for active operations. It acts as a bridge between the high-level `MintService` and the concrete `Backend` implementations.

## Architecture and Core Entities

The `BackendRouter` relies on a `BackendRegistry` to manage available compute backends and uses internal "Record" classes to track the state of active sessions.

### Key Classes

| Class | Description |
| :--- | :--- |
| `BackendRouter` | The main coordinator for dispatching requests to backends and managing session state. |
| `BackendRegistry` | A registry that maps `backend_id` to `RegisteredBackend` instances, ensuring type safety between specs and implementations. |
| `TrainingSessionRecord` | An internal record tracking a `TrainingBackend` instance, its `SessionHandle`, and the current `TrainState`. |
| `RolloutSessionRecord` | An internal record linking an `InferenceBackend` and a `TrainingBackend` for experience collection. |

### Entity Mapping: Code to System Roles

The following diagram illustrates how internal code entities represent system-level concepts.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Compute Engine"]
        B["Training Session"]
        C["Rollout Workflow"]
        D["Model Checkpoint"]
    end

    subgraph "Code Entity Space (verl_mint.router)"
        A --> RA["RegisteredBackend [src/verl_mint/router.py:35-38]"]
        B --> RB["TrainingSessionRecord [src/verl_mint/router.py:41-50]"]
        C --> RC["RolloutSessionRecord [src/verl_mint/router.py:54-60]"]
        D --> RD["ArtifactRef [src/verl_mint/contracts.py:192-195]"]
    end

    subgraph "Backend Implementation"
        RA --> BE["TrainingBackend / InferenceBackend [src/verl_mint/backends/base.py]"]
    end
```
Sources: [src/verl_mint/router.py:35-60](), [src/verl_mint/contracts.py:192-195]()

## Session Lifecycle Management

The `BackendRouter` manages the creation, tracking, and teardown of sessions.

### Training Sessions
Training sessions are initiated via `open_training_session`. This method performs several critical steps:
1.  **Duplicate Check**: Ensures the `session_id` is unique [src/verl_mint/router.py:110-111]().
2.  **Backend Retrieval**: Fetches the backend from the registry and validates that it supports `BackendKind.TRAINING` [src/verl_mint/router.py:113-115]().
3.  **Backend Handshake**: Calls `backend.open_session(spec)` to obtain a `SessionHandle` [src/verl_mint/router.py:118]().
4.  **Record Persistence**: Stores a `TrainingSessionRecord` in the internal `_sessions` map [src/verl_mint/router.py:119-126]().

Sessions are closed using `close_training_session`, which triggers the backend's cleanup logic. If cleanup fails, the session status is updated to `"close_failed"` and the error is captured [src/verl_mint/router.py:134-138]().

### Rollout Sessions
Rollout sessions are logical groupings that link an inference backend (for generation) with a training session (for policy updates).
*   **Open**: `open_rollout_session` validates that the referenced `training_session_id` exists before creating a `RolloutSessionRecord` [src/verl_mint/router.py:218-228]().
*   **Collection**: During `collect_experience`, the router retrieves the inference backend and dispatches the generation request [src/verl_mint/router.py:246-258]().

Sources: [src/verl_mint/router.py:109-141](), [src/verl_mint/router.py:217-258]()

## Operation Dispatch and State Tracking

The router is responsible for dispatching training operations (like `forward`, `train_step`, or `forward_backward_ppo`) and ensuring that the `TrainState` is updated correctly.

### Batch Codec Validation
Before any training operation is dispatched, the router calls `_validate_batch_codec`. This ensures that the `batch_codec` provided in the `TrainOpRequest` matches the codec defined when the session was opened [src/verl_mint/router.py:170](), [src/verl_mint/router.py:285-290]().

### State Updates
For operations that modify model weights (e.g., `run_train_op`, `optimizer_step`), the `BackendRouter` captures the `TrainState` returned by the backend and updates the `TrainingSessionRecord` [src/verl_mint/router.py:176-177]().

**Operation Data Flow**
```mermaid
sequenceDiagram
    participant Client
    participant Router as "BackendRouter [src/verl_mint/router.py]"
    participant Backend as "TrainingBackend [src/verl_mint/backends/base.py]"

    Client->>Router: run_train_op(session_id, TrainOpRequest)
    Router->>Router: _get_active_session(session_id)
    Router->>Router: _validate_batch_codec(record, req.batch_codec)
    Router->>Backend: run_train_op(handle, req)
    Backend-->>Router: TrainOpResult(state, outputs)
    Router->>Router: Update TrainingSessionRecord.state [src/verl_mint/router.py:177]
    Router-->>Client: TrainOpResult
```
Sources: [src/verl_mint/router.py:168-191](), [src/verl_mint/router.py:285-290]()

## Error Handling

The `BackendRouter` uses a specific hierarchy of exceptions defined in `errors.py` to signal failures to the `MintService`.

| Error Type | Triggering Condition |
| :--- | :--- |
| `UnknownBackendError` | Requested `backend_id` does not exist in the registry [src/verl_mint/router.py:82](). |
| `UnknownSessionError` | Requested `session_id` or `rollout_session_id` is not found [src/verl_mint/router.py:277](). |
| `BackendKindMismatchError` | Attempting an inference operation on a training backend, or vice-versa [src/verl_mint/router.py:71-73](). |
| `UnsupportedOperationError` | The backend does not support the requested operation (e.g., `forward` on a backend that only supports `train_step`) [src/verl_mint/errors.py:17](). |

Sources: [src/verl_mint/errors.py:1-19](), [src/verl_mint/router.py:26-31]()

## Registry Implementation

The `BackendRegistry` enforces type constraints during backend registration. It ensures that any backend registered with `BackendKind.INFERENCE` implements the `InferenceBackend` interface, and similarly for `BackendKind.TRAINING` [src/verl_mint/router.py:70-73]().

Backends are stored as `RegisteredBackend` objects which bundle the `BackendSpec` (metadata) with the actual `Backend` instance [src/verl_mint/router.py:35-38]().

Sources: [src/verl_mint/router.py:63-84]()

---

# Page: Data Contracts and Schemas

# Data Contracts and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/contracts.py](src/verl_mint/contracts.py)
- [src/verl_mint/schemas.py](src/verl_mint/schemas.py)

</details>



This page documents the two primary contract layers in `verl-mint`: the internal frozen dataclasses used for backend communication and the Pydantic API schemas used for external REST communication. These layers ensure type safety, immutability within the service logic, and strict validation at the network boundary.

## Architecture Overview

The data flow in `verl-mint` follows a strict transformation pattern. External requests arrive as Pydantic models, are validated, and then converted into internal frozen dataclasses before being passed to the `BackendRouter` and individual backends.

### Data Transformation Flow

The following diagram illustrates how external API requests are mapped to internal service contracts.

**Request Transformation Flow**
```mermaid
graph TD
    subgraph "FastAPI Application Layer (schemas.py)"
        A["CreateModelRequest"]
        B["TrainStepRequest"]
        C["ForwardBackwardRequest"]
    end

    subgraph "Internal Service Layer (contracts.py)"
        D["SessionSpec"]
        E["TrainOpRequest"]
        F["TrainOp (Enum)"]
    end

    subgraph "Backend Implementation"
        G["Backend Implementation"]
    end

    A -- "MintService.create_model" --> D
    B -- "MintService.train_step" --> E
    C -- "MintService.forward_backward" --> E
    E -- "BackendRouter.dispatch" --> G
    F -- "Defines Operation" --> E
```
Sources: [src/verl_mint/schemas.py:152-162](), [src/verl_mint/contracts.py:94-102](), [src/verl_mint/contracts.py:160-170]()

---

## Internal Contracts (`contracts.py`)

The `contracts.py` file defines the core domain entities of the system. These are implemented as **frozen dataclasses** to prevent accidental state mutation as data traverses the service and router layers.

### Immutability and Freezing
Every dataclass in this module uses `frozen=True`. Complex types like `dict` or `list` are converted to `MappingProxyType` or `tuple` during `__post_init__` using the `_freeze_value` helper [src/verl_mint/contracts.py:10-27]().

### Key Entities

| Class | Purpose |
| :--- | :--- |
| `SessionSpec` | Defines the configuration for a new training or inference session, including the backend and codec [src/verl_mint/contracts.py:94-102](). |
| `TrainOpRequest` | Encapsulates a training operation (e.g., forward, backward) and its payload [src/verl_mint/contracts.py:160-170](). |
| `GenerateRequest` | Standardized input for inference backends containing prompt and sampling parameters [src/verl_mint/contracts.py:59-65](). |
| `ExperienceBatch` | Represents a collection of rollouts generated by an inference backend for training [src/verl_mint/contracts.py:213-225](). |
| `TrainState` | Tracks the current iteration (step) and associated metadata for a training session [src/verl_mint/contracts.py:114-120](). |

### Training Operations
The `TrainOp` enumeration defines the supported operations that can be dispatched to a training backend [src/verl_mint/contracts.py:34-43]():
- `FORWARD`: Compute loss/logits.
- `FORWARD_BACKWARD`: Compute gradients.
- `FORWARD_BACKWARD_PPO`: Specialized PPO policy/value gradient computation.
- `OPTIMIZER_STEP`: Update model weights.
- `TRAIN_STEP`: Combined forward, backward, and optimizer update.

Sources: [src/verl_mint/contracts.py:1-225]()

---

## API Schemas (`schemas.py`)

The `schemas.py` module contains Pydantic models that define the external REST API. These schemas handle JSON serialization/deserialization and provide strict field validation.

### Model Input Representation
`verl-mint` uses a multi-modal input format where a `ModelInput` consists of a list of `ModelInputChunk` objects [src/verl_mint/schemas.py:33-38]().

| Chunk Type | Description |
| :--- | :--- |
| `EncodedTextChunk` | Contains a list of integer tokens [src/verl_mint/schemas.py:12-14](). |
| `ImageChunk` | Contains base64 encoded image data [src/verl_mint/schemas.py:24-29](). |
| `ImageAssetPointerChunk` | References an image stored at a specific URI/location [src/verl_mint/schemas.py:17-21](). |

### Training Payloads
Specialized schemas exist for different RL algorithms to ensure all necessary tensors (logprobs, values, advantages) are provided.

**PPO and RL Data Contracts**
```mermaid
classDiagram
    class PPODatum {
        +ModelInput student_input
        +TensorData target_tokens
        +TensorData weights
        +TensorData advantages
        +TensorData returns
        +float reward
    }
    class ReverseKLDatum {
        +ModelInput student_input
        +ModelInput reference_input
        +TensorData target_tokens
        +TensorData reference_logprobs
        +TensorData advantages
    }
    PPODatum --|> MintBaseSchema
    ReverseKLDatum --|> MintBaseSchema
```
Sources: [src/verl_mint/schemas.py:95-108](), [src/verl_mint/schemas.py:110-124]()

### Tensor Serialization
The `TensorData` class is the standard container for passing multi-dimensional arrays across the API. It includes the flat data, shape, and dtype [src/verl_mint/schemas.py:40-43]().

### Configuration Schemas
- **`LoRAConfig`**: Controls Low-Rank Adaptation parameters including rank and target modules (unembed, mlp, attn) [src/verl_mint/schemas.py:55-61]().
- **`SamplingParams`**: Standard LLM generation parameters like `temperature`, `top_p`, and `max_tokens` [src/verl_mint/schemas.py:46-53]().
- **`AdamParams`**: Optimizer settings including `learning_rate`, `betas`, and `grad_clip_norm` [src/verl_mint/schemas.py:73-80]().

Sources: [src/verl_mint/schemas.py:1-250]()

---

## Data Flow Summary

The following table summarizes how key API requests map to internal contracts and which service components handle them.

| API Request (`schemas.py`) | Internal Contract (`contracts.py`) | Handling Service |
| :--- | :--- | :--- |
| `CreateModelRequest` | `SessionSpec` | `MintService.create_model` |
| `ForwardBackwardRequest` | `TrainOpRequest` (Op: `FORWARD_BACKWARD`) | `TrainingService.forward_backward` |
| `GenerateRequest` (via API) | `GenerateRequest` (Internal) | `InferenceService.generate` |
| `SaveStateRequest` | `CheckpointRequest` | `TrainingService.save_state` |

Sources: [src/verl_mint/schemas.py:152-207](), [src/verl_mint/contracts.py:160-189]()

---

# Page: FastAPI Application Layer

# FastAPI Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/app.py](src/verl_mint/app.py)

</details>



The FastAPI Application Layer serves as the primary entry point for the MinT server, acting as a high-level HTTP gateway that exposes the `MintService` logic via a RESTful API. It handles request routing, Pydantic schema validation, asynchronous task management, and in-memory state tracking for sessions and models.

The application is defined in `src/verl-mint/app.py`, where it initializes the core service components and configures the API surface.

### System Architecture Overview

The application layer bridges external HTTP clients with the internal service architecture. It maintains an `InMemoryFutureStore` to handle the transition from synchronous HTTP requests to potentially long-running training and inference tasks.

```mermaid
graph TD
    subgraph "HTTP Client"
        Client["External Client / SDK"]
    end

    subgraph "FastAPI Application Layer (app.py)"
        API["REST API Endpoints"]
        State["app.state (Sessions/Weights)"]
        Store["InMemoryFutureStore"]
    end

    subgraph "Core Service Layer"
        MS["MintService"]
        BR["BackendRouter"]
    end

    Client -- "HTTP Request" --> API
    API -- "Wrap Request" --> Store
    Store -- "Call" --> MS
    MS -- "Route" --> BR
    API -- "Immediate Response (request_id)" --> Client
    Client -- "Poll retrieve_future" --> API
```

**Sources:**
- `src/verl_mint/app.py:84-87` (Imports of `MintService` and `InMemoryFutureStore`)
- `src/verl_mint/app.py:228-232` (FastAPI app initialization and state setup)

### State Management and Service Wrapping

The FastAPI `app` instance holds a persistent `MintService` and an `InMemoryFutureStore` within its `state` object. This allows the application to maintain continuity across stateless HTTP calls.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Service Instance** | `app.state.service` | The singleton `MintService` that orchestrates all backends. |
| **Task Store** | `app.state.future_store` | Manages `UntypedAPIFuture` objects for async execution. |
| **Session Tracking** | `app.state.session_index` | Incremental counter for generating unique session IDs. |
| **Sampling Registry** | `app.state.sampling_sessions` | Map of session IDs to active sampling configurations. |

The application uses helper functions to transform internal `MintService` results into API-compatible formats, such as `_fb_metrics` for training statistics and `_generate_details` for inference metadata.

**Sources:**
- `src/verl_mint/app.py:228-238` (State initialization)
- `src/verl_mint/app.py:140-154` (`_generate_details` implementation)
- `src/verl_mint/app.py:199-211` (`_fb_metrics` implementation)

### Request Flow: Code to API Mapping

The following diagram illustrates how specific code entities in `app.py` map to the logical operations of the system when a training request is received.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Route: /v1/training/forward_backward
    participant F as InMemoryFutureStore
    participant S as MintService
    participant B as Backend (e.g., VerlTrainingBackend)

    C->>R: POST ForwardBackwardRequest
    R->>F: put(service.forward_backward, ...)
    F-->>R: UntypedAPIFuture (request_id)
    R-->>C: 200 OK (ForwardBackwardResponse)
    
    Note over F,B: Asynchronous Execution
    F->>S: training.forward_backward(...)
    S->>B: forward_backward(session, batch)
    B-->>S: TrainOpResult
    S-->>F: Update Future with Result

    C->>R: GET /v1/future/retrieve (request_id)
    R->>F: get(request_id)
    F-->>C: ForwardBackwardOutput
```

**Sources:**
- `src/verl_mint/app.py:448-472` (`forward_backward` endpoint logic)
- `src/verl_mint/app.py:747-759` (`retrieve_future` endpoint logic)
- `src/verl_mint/future_store.py:44-65` (`InMemoryFutureStore.put` logic)

### REST API Endpoints
The application exposes a wide range of endpoints categorized into model lifecycle, training, inference, and rollout management. It supports both modern `/v1/` prefixed routes and legacy path conventions for compatibility.

For a complete reference of all available routes and their expected payloads, see **[REST API Endpoints](#3.1)**.

### Async Future Store and Session State
Because training steps and large-scale rollouts can exceed standard HTTP timeouts, the application employs a "Future" pattern. Every long-running operation returns a `request_id` immediately, while the actual work is executed in the background.

For details on how the `InMemoryFutureStore` manages these tasks and how `app.state` tracks session metadata, see **[Async Future Store and Session State](#3.2)**.

**Sources:**
- `src/verl_mint/app.py:230-230` (Future store initialization)
- `src/verl_mint/future_store.py:15-32` (`UntypedAPIFuture` definition)

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/app.py](src/verl_mint/app.py)
- [src/verl_mint/schemas.py](src/verl_mint/schemas.py)

</details>



This page provides a comprehensive technical reference for the REST API endpoints exposed by the verl-mint service. The API serves as the primary gateway for orchestrating model lifecycles, training operations, reinforcement learning (RL) workflows, and state management.

The API is implemented using **FastAPI** in `src/verl_mint/app.py`, which delegates core logic to the `MintService` [src/verl_mint/app.py:86-86](). It supports both synchronous responses and asynchronous task management via an `InMemoryFutureStore` [src/verl_mint/app.py:85-85]().

### API Architecture and Request Flow

The following diagram illustrates how an incoming REST request is routed through the system, bridging the Natural Language Space (API definitions) to the Code Entity Space (FastAPI routes and Service methods).

**Request Routing and Service Delegation**
```mermaid
graph TD
    subgraph "FastAPI Application Layer (app.py)"
        R1["POST /v1/models"] --> F1["create_model()"]
        R2["POST /v1/train/forward_backward"] --> F2["forward_backward()"]
        R3["POST /v1/inference/sample"] --> F3["sample()"]
        R4["GET /v1/futures/{request_id}"] --> F4["retrieve_future()"]
    end

    subgraph "Core Service Layer (service.py)"
        F1 --> S1["MintService.create_training_session()"]
        F2 --> S2["MintService.training.forward_backward()"]
        F3 --> S3["MintService.inference.generate()"]
    end

    subgraph "Future Management (future_store.py)"
        F2 -.-> FS["InMemoryFutureStore.put()"]
        F4 -.-> FG["InMemoryFutureStore.get()"]
    end

    S1 --> BR["BackendRouter"]
    S2 --> BR
    S3 --> BR
```
Sources: [src/verl_mint/app.py:85-87](), [src/verl_mint/app.py:348-350](), [src/verl_mint/app.py:566-568]()

---

### Model Lifecycle Endpoints

These endpoints manage the initialization, inspection, and unloading of model sessions.

| Endpoint | Method | Request Schema | Description |
| :--- | :--- | :--- | :--- |
| `/v1/models` | `POST` | `CreateModelRequest` | Initializes a new training or inference session. Supports LoRA and rollout configurations [src/verl_mint/schemas.py:152-161](). |
| `/v1/models/create_from_state` | `POST` | `CreateModelFromStateRequest` | Resumes a session from a specific `state_path`. Can optionally load optimizer states [src/verl_mint/schemas.py:171-182](). |
| `/v1/models/{model_id}` | `GET` | - | Returns metadata about a specific model session, including its backend and status [src/verl_mint/app.py:393-408](). |
| `/v1/models/{model_id}` | `DELETE` | - | Unloads the model and frees backend resources [src/verl_mint/app.py:421-430](). |
| `/v1/models` | `GET` | - | Lists all active model sessions [src/verl_mint/app.py:411-418](). |

**Implementation Detail:** Model IDs are generated using the format `session_id:model_seq_id` [src/verl_mint/app.py:89-90]().

Sources: [src/verl_mint/app.py:348-430](), [src/verl_mint/schemas.py:152-182]()

---

### Training and Optimization Endpoints

These endpoints handle the core gradient-based training loop. Most training operations are asynchronous and return a `request_id` for polling via the futures endpoint.

#### Standard Training Operations
*   **Forward (`/v1/train/forward`):** Computes the loss and logprobs for a given batch without calculating gradients [src/verl_mint/app.py:535-562]().
*   **Forward-Backward (`/v1/train/forward_backward`):** Computes loss and performs a backward pass to accumulate gradients [src/verl_mint/app.py:566-593]().
*   **Optimizer Step (`/v1/train/optim_step`):** Updates model weights using accumulated gradients based on `AdamParams` [src/verl_mint/schemas.py:73-80]().
*   **Train Step (`/v1/train/train_step`):** A fused operation that performs forward, backward, and optimizer update in a single call [src/verl_mint/app.py:623-652]().

#### RL-Specific Training
The service provides specialized endpoints for Reinforcement Learning from Human Feedback (RLHF) algorithms like PPO and GRPO.

*   **PPO Forward-Backward (`/v1/train/forward_backward_ppo`):** Implements the clipped policy gradient and value function loss [src/verl_mint/schemas.py:95-108]().
*   **Reverse KL Forward-Backward (`/v1/train/forward_backward_reverse_kl`):** Used for GRPO or KL-regularized training where the reference model logprobs are provided in the payload [src/verl_mint/schemas.py:110-125]().

**Data Flow for Training Operations**
```mermaid
sequenceDiagram
    participant C as Client
    participant A as app.py
    participant F as FutureStore
    participant S as TrainingService
    participant B as Backend

    C->>A: POST /v1/train/forward_backward
    A->>F: put(pending_task)
    A-->>C: 202 Accepted {request_id}
    
    A->>S: async forward_backward(req)
    S->>B: execute_backward()
    B-->>S: return metrics
    S->>F: resolve(request_id, result)
    
    loop Polling
        C->>A: GET /v1/futures/{request_id}
        A->>F: get(request_id)
        F-->>A: result (or Pending)
        A-->>C: 200 OK {output}
    end
```
Sources: [src/verl_mint/app.py:566-593](), [src/verl_mint/app.py:433-462]()

---

### Inference and Rollout Endpoints

Inference endpoints support text generation and logprob computation, while Rollout endpoints manage complex RL experience collection sessions.

*   **Sample (`/v1/inference/sample`):** Generates completions for a list of prompts based on `SamplingParams` (temperature, top_p, max_tokens) [src/verl_mint/schemas.py:46-53]().
*   **Compute Logprobs (`/v1/inference/compute_logprobs`):** Calculates the log-likelihood of specific completion tokens given a prompt [src/verl_mint/app.py:510-532]().
*   **Rollout Collect (`/v1/rollout/collect`):** High-level endpoint for RL backends (like veRL) to collect a batch of experience. It manages prompt distribution across inference workers [src/verl_mint/app.py:683-706]().
*   **Rollout Train (`/v1/rollout/train`):** Processes collected experience (e.g., via GRPO) and performs a training update [src/verl_mint/app.py:709-732]().

Sources: [src/verl_mint/app.py:482-532](), [src/verl_mint/app.py:683-732](), [src/verl_mint/schemas.py:46-53]()

---

### State and Checkpoint Management

These endpoints facilitate model persistence and weight synchronization.

*   **Save State (`/v1/state/save`):** Triggers the backend to save its current weights and optimizer state to a specified path [src/verl_mint/app.py:655-666]().
*   **Load State (`/v1/state/load`):** Updates an existing session's weights from a checkpoint path [src/verl_mint/app.py:669-680]().
*   **List Checkpoints (`/v1/checkpoints`):** Queries the storage layer for available checkpoints associated with a session [src/verl_mint/app.py:808-819]().
*   **Weights Info (`/v1/weights/info`):** Returns mapping information between internal backend weight names and external "tinker" or "mint" paths [src/verl_mint/app.py:794-805]().

Sources: [src/verl_mint/app.py:655-680](), [src/verl_mint/app.py:794-819]()

---

### Legacy vs. v1 Path Conventions

The API maintains compatibility with older path conventions while promoting the `/v1/` prefix for all new integrations.

| Category | v1 Path (Recommended) | Legacy Path (Supported) |
| :--- | :--- | :--- |
| **Model** | `/v1/models` | `/models`, `/create_model` |
| **Training** | `/v1/train/train_step` | `/train_step` |
| **Inference** | `/v1/inference/sample` | `/sample` |
| **Futures** | `/v1/futures/{id}` | `/retrieve_future` |

The `app.py` implementation handles these via explicit route definitions that map both patterns to the same underlying handler functions [src/verl_mint/app.py:348-350](), [src/verl_mint/app.py:355-357]().

Sources: [src/verl_mint/app.py:348-732]()

---

# Page: Async Future Store and Session State

# Async Future Store and Session State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/app.py](src/verl_mint/app.py)
- [src/verl_mint/future_store.py](src/verl_mint/future_store.py)

</details>



Long-running operations in `verl-mint`, such as training steps or large-scale rollouts, utilize an asynchronous polling mechanism to prevent HTTP timeouts. The `InMemoryFutureStore` manages the lifecycle of these background tasks, while the FastAPI `app.state` maintains the session-level metadata and tracking information.

## InMemoryFutureStore Mechanism

The `InMemoryFutureStore` acts as a temporary buffer for results. When a client initiates a complex operation, the server typically returns a `request_id` immediately. The client then polls a retrieval endpoint to fetch the result.

### Lifecycle of a Future
1.  **Creation**: A service function calls `create_resolved` to store a payload and generate a UUID `request_id` [src/verl_mint/future_store.py:38-57]().
2.  **Polling**: The client calls the `/v1/retrieve_future` endpoint with the `request_id` [src/verl_mint/app.py:1026-1044]().
3.  **Resolution**: The store returns the payload and deletes the internal reference to free memory [src/verl_mint/future_store.py:72-74]().

### Metadata and Try-Again Semantics
The store implements several flow-control mechanisms to handle large payloads and simulated latency:
*   **Pending Polls**: If `pending_polls > 0`, the store raises a `PendingFutureError`, signaling the client to wait longer [src/verl_mint/future_store.py:63-65]().
*   **Try-Again**: If `allow_try_again_once` is enabled, the first retrieval attempt returns a `try_again` status, forcing the client to perform at least two round-trips [src/verl_mint/future_store.py:66-68]().
*   **Metadata Threshold**: If the payload size exceeds `metadata_only_threshold` (default 4096 bytes) and `allow_metadata_only` is requested, the store first returns a `complete_metadata` response containing the `response_payload_size` before delivering the actual data on the next poll [src/verl_mint/future_store.py:69-71]().

### Data Flow: Request to Future Store
The following diagram illustrates how a training request is transformed into a future.

**Async Request Resolution Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant A as app.py (FastAPI)
    participant FS as InMemoryFutureStore
    participant S as MintService

    C->>A: POST /v1/train_step
    A->>S: train_step(session_id, ...)
    S-->>A: TrainStepResult
    A->>FS: create_resolved(payload=TrainStepResponse)
    FS-->>A: request_id (UUID)
    A-->>C: {"request_id": "..."} (UntypedAPIFuture)
    
    C->>A: POST /v1/retrieve_future (request_id)
    A->>FS: retrieve(request_id)
    FS-->>A: TrainStepResponse
    A-->>C: 200 OK (Result)
```
Sources: `[src/verl_mint/future_store.py:32-75]()`, `[src/verl_mint/app.py:814-845]()`, `[src/verl_mint/app.py:1026-1044]()`

## Application State Management

The FastAPI `app.state` object is used as a global registry for tracking active sessions, model versions, and checkpoints across the server lifecycle.

### Session Indexing
The server tracks the relationship between session IDs and sequential model IDs.
*   **`app.state.session_index`**: A dictionary mapping `session_id` to the next available `model_seq_id` [src/verl_mint/app.py:1125-1126]().
*   **Model ID Generation**: Model IDs are formatted as `{session_id}:{model_seq_id}` using the `_model_id` helper [src/verl_mint/app.py:89-90]().

### Weights and Sampling Sessions
To support RL workflows where a sampling actor must stay in sync with a training model, the state tracks:
*   **`app.state.weights_info`**: Stores `WeightsInfoResponse` objects, which contain metadata about the current parameter state of a model [src/verl_mint/app.py:1129]().
*   **`app.state.sampling_sessions`**: Tracks sessions specifically dedicated to inference/rollout, mapping `session_id` to `CreateSamplingSessionResponse` [src/verl_mint/app.py:1127]().

### Checkpoint Tracking
The server maintains an in-memory registry of checkpoints created during the session.
*   **`app.state.checkpoints`**: A dictionary mapping `checkpoint_id` to `CheckpointInfo` [src/verl_mint/app.py:1128]().
*   **Checkpoint Metadata**: Includes the `model_id`, `step`, and the underlying storage `path` [src/verl_mint/schemas.py:28-35]().

**Entity Mapping: State to Code**
```mermaid
classDiagram
    class FastAPI_State {
        +dict session_index
        +dict sampling_sessions
        +dict checkpoints
        +dict weights_info
        +InMemoryFutureStore future_store
    }
    class app_py {
        +_model_id(session_id, seq_id)
        +create_session()
        +save_state()
    }
    class InMemoryFutureStore {
        +dict _items
        +create_resolved()
        +retrieve()
    }
    FastAPI_State --> InMemoryFutureStore : "app.state.future_store"
    app_py ..> FastAPI_State : "modifies/reads"
```
Sources: `[src/verl_mint/app.py:1123-1130]()`, `[src/verl_mint/app.py:89-90]()`, `[src/verl_mint/future_store.py:32-36]()`

## Implementation Details

### Future Item Structure
The `FutureItem` dataclass encapsulates the state of a single asynchronous result.

| Field | Type | Description |
| :--- | :--- | :--- |
| `payload` | `Any` | The actual response data (e.g., `TrainStepResponse`). |
| `payload_size` | `int` | Calculated via `len(json.dumps(payload))` during `__post_init__`. |
| `pending_polls` | `int` | Number of times `retrieve` must be called before returning the payload. |
| `metadata_sent` | `bool` | Flag to track if the size metadata has already been returned. |
| `try_again_sent`| `bool` | Flag to track if the "try_again" message has been dispatched. |

Sources: `[src/verl_mint/future_store.py:15-30]()`

### Polling Logic in `retrieve`
The `retrieve` method in `InMemoryFutureStore` enforces the following priority logic:
1.  **Key Check**: Raises `KeyError` if the `request_id` is missing [src/verl_mint/future_store.py:60-61]().
2.  **Latency Simulation**: Decrements `pending_polls` and raises `PendingFutureError` if non-zero [src/verl_mint/future_store.py:63-65]().
3.  **Flow Control**: Returns `try_again` if `allow_try_again_once` is true and not yet sent [src/verl_mint/future_store.py:66-68]().
4.  **Metadata Delivery**: Returns `complete_metadata` if `allow_metadata_only` is true and the payload is large [src/verl_mint/future_store.py:69-71]().
5.  **Final Delivery**: Returns the raw `payload` and purges the item from `_items` [src/verl_mint/future_store.py:72-74]().

Sources: `[src/verl_mint/future_store.py:59-75]()`

---

# Page: Backend Implementations

# Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/backends/__init__.py](src/verl_mint/backends/__init__.py)
- [src/verl_mint/backends/base.py](src/verl_mint/backends/base.py)

</details>



The `verl-mint` backend layer provides a standardized abstraction for different machine learning frameworks and execution engines. By decoupling the API logic from the actual model execution, the system can seamlessly switch between lightweight local training (e.g., single-GPU Qwen SFT) and large-scale distributed RL training (e.g., veRL on Ray).

### Backend Abstraction Layer

All backends are built upon a hierarchy of abstract base classes defined in [src/verl_mint/backends/base.py](). These interfaces ensure that the `BackendRouter` can interact with any implementation using a consistent set of methods for session management, training operations, and checkpointing.

#### Class Hierarchy

The system distinguishes between inference-only and training-capable backends:

- **`Backend`**: The root base class [src/verl_mint/backends/base.py:20-21]().
- **`InferenceBackend`**: Defines the `generate` method for text generation and log-probability computation [src/verl_mint/backends/base.py:24-27]().
- **`TrainingBackend`**: A comprehensive interface for stateful training. It includes methods for session lifecycle (`open_session`, `close_session`), training steps (`run_train_op`, `forward_backward_ppo`), and state management (`save_checkpoint`, `load_checkpoint`) [src/verl_mint/backends/base.py:30-81]().

### Lazy-Loading Registry

To minimize memory footprint and avoid unnecessary dependency conflicts (e.g., loading both `peft` and `megatron-lm` simultaneously), `verl-mint` utilizes a lazy-loading mechanism in the backend registry.

Concrete backend classes are mapped in a `_LAZY_EXPORTS` dictionary [src/verl_mint/backends/__init__.py:8-14](). When a specific backend is requested, the `__getattr__` function dynamically imports the required module and injects the class into the global namespace [src/verl_mint/backends/__init__.py:17-25]().

### Backend Architecture Overview

The following diagram illustrates the relationship between the abstract base classes and the concrete implementations.

**Backend Class Relationships**
```mermaid
classDiagram
    class Backend {
        <<interface>>
    }
    class InferenceBackend {
        <<interface>>
        +generate(req: GenerateRequest)
    }
    class TrainingBackend {
        <<interface>>
        +open_session(spec: SessionSpec)
        +run_train_op(handle: SessionHandle, req: TrainOpRequest)
        +save_checkpoint(handle: SessionHandle, req: CheckpointRequest)
    }

    Backend <|-- InferenceBackend
    Backend <|-- TrainingBackend

    TrainingBackend <|-- QwenSFTTrainingBackend
    InferenceBackend <|-- QwenTextInferenceBackend
    TrainingBackend <|-- VerlTrainingBackend
    InferenceBackend <|-- VerlInferenceBackend
    TrainingBackend <|-- MinTTrainingAdapter

    style Backend stroke-dasharray: 5 5
    style InferenceBackend stroke-dasharray: 5 5
    style TrainingBackend stroke-dasharray: 5 5
```
Sources: [src/verl_mint/backends/base.py:20-81](), [src/verl_mint/backends/__init__.py:8-14]()

---

### Concrete Implementations

The codebase provides three primary backend implementations, each serving a specific use case in the RLHF pipeline.

#### 1. Qwen SFT Backend
The Qwen SFT backend is designed for local, single-node training and inference using standard Hugging Face `transformers` and `peft`. It manages a `_TrainSession` lifecycle and supports LoRA-based fine-tuning, including SFT, DPO, and PPO policy gradients. It is the default choice for smaller models or debugging.

For details, see [Qwen SFT Backend](#4.1).

#### 2. veRL Backend
The veRL backend integrates with the [verl](https://github.com/volcengine/verl) framework to support large-scale distributed training. It utilizes Ray for remote execution and handles complex configurations like Megatron-LM parallelism (TP/PP/CP) and Mixture-of-Experts (MoE) detection. It uses a `VerlBatchAdapter` to convert internal data formats into veRL `DataProto` objects.

For details, see [veRL Backend](#4.2).

#### 3. MinT Training Adapter
The `MinTTrainingAdapter` acts as a specialized wrapper, primarily used to bridge the gap between raw experience collection and the veRL training pipeline. It includes utilities for GRPO-specific data transformations, such as group-centered advantage normalization and reverse KL payload processing.

For details, see [MinT Training Adapter](#4.3).

### Backend Component Mapping

This diagram maps the logical backend concepts to the specific code entities that implement them.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Session Management"]
        B["Training Logic"]
        C["Inference Logic"]
        D["Data Adaptation"]
    end

    subgraph "Code Entity Space"
        A --> E["open_session / close_session"]
        B --> F["run_train_op / forward_backward_ppo"]
        C --> G["generate / compute_logprobs"]
        D --> H["VerlBatchAdapter / build_mint_grpo_datums"]
    end

    E -.-> I["src/verl_mint/backends/base.py"]
    F -.-> I
    G -.-> I
    H -.-> J["src/verl_mint/backends/mint_training.py"]
```
Sources: [src/verl_mint/backends/base.py:30-81](), [src/verl_mint/backends/mint_training.py:6]()

| Backend Component | Abstract Class | Concrete Class (Example) | Key File |
| :--- | :--- | :--- | :--- |
| **Training** | `TrainingBackend` | `VerlTrainingBackend` | [src/verl_mint/backends/verl.py]() |
| **Inference** | `InferenceBackend` | `QwenTextInferenceBackend` | [src/verl_mint/backends/qwen_sft.py]() |
| **Data Adapter** | N/A | `MinTTrainingAdapter` | [src/verl_mint/backends/mint_training.py]() |
| **Registry** | N/A | `_LAZY_EXPORTS` | [src/verl_mint/backends/__init__.py]() |

Sources: [src/verl_mint/backends/base.py:20-81](), [src/verl_mint/backends/__init__.py:8-14]()

---

# Page: Qwen SFT Backend

# Qwen SFT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/backends/qwen_sft.py](src/verl_mint/backends/qwen_sft.py)

</details>



The **Qwen SFT Backend** provides a reference implementation for supervised fine-tuning (SFT) and Reinforcement Learning from Human Feedback (RLHF) using the Qwen model family. It is designed for single-device or small-scale execution, utilizing the Hugging Face `transformers` library for model loading and `peft` for Parameter-Efficient Fine-Tuning (LoRA).

## Overview and Purpose

The backend consists of two primary classes:
1.  **`QwenSFTTrainingBackend`**: Manages the lifecycle of training sessions, including model initialization, LoRA wrapping, optimizer state, and the execution of training operators (SFT, DPO, PPO, GRPO).
2.  **`QwenTextInferenceBackend`**: Provides lightweight inference capabilities for generation and log-probability computation.

This backend serves as a "Gold Standard" implementation for validating algorithm logic before scaling to the more complex distributed `veRL` backend.

---

## Architecture and Data Flow

The following diagram illustrates the relationship between the session management, the underlying model entities, and the data flow during a training step.

### Training Session Entity Mapping
"The `_TrainSession` dataclass acts as the primary container for model state on a specific device."

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Prompt/Completion Text"]
        Loss["Loss Value"]
    end

    subgraph "Code Entity Space (QwenSFTTrainingBackend)"
        Session["_TrainSession (dataclass)"]
        Model["AutoModelForCausalLM (transformers)"]
        LoRA["PeftModel (peft)"]
        Optim["torch.optim.AdamW"]
        
        Session --> Model
        Model --> LoRA
        Session --> Optim
    end

    Input -- "Tokenizer" --> Session
    Session -- "Forward/Backward" --> Loss
    Loss -- "Step" --> Optim
```
Sources: `[src/verl_mint/backends/qwen_sft.py:190-201]()`, `[src/verl_mint/backends/qwen_sft.py:226-240]()`

---

## Implementation Details

### Model Loading and LoRA Wrapping
Models are loaded via `AutoModelForCausalLM` with support for local path overrides via the `QWEN_MODEL_PATH_ENV` environment variable `[src/verl_mint/backends/qwen_sft.py:51-52]()`. 

If a `lora_rank` is specified in the `SessionSpec`, the backend applies a LoRA adapter using `_build_lora_config` `[src/verl_mint/backends/qwen_sft.py:71-87]()`. The target modules are hardcoded to standard Qwen projections: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, and `down_proj` `[src/verl_mint/backends/qwen_sft.py:78-86]()`.

### Training Operators and Loss Functions
The backend implements several training operators within the `train_step` and `forward_backward` methods. It dispatches logic based on the `loss_fn` field in the batch payload `[src/verl_mint/backends/qwen_sft.py:152-155]()`.

| Loss Function | Logic Description | Code Reference |
| :--- | :--- | :--- |
| **SFT** | Standard Cross-Entropy loss on completion tokens. | `[src/verl_mint/backends/qwen_sft.py:440-455]()` |
| **DPO** | Direct Preference Optimization using log-probabilities from a reference model. | `[src/verl_mint/backends/qwen_sft.py:457-495]()` |
| **PPO** | Clipped policy gradient loss with optional value function clipping. | `[src/verl_mint/backends/qwen_sft.py:515-565]()` |
| **GRPO** | Group Relative Policy Optimization; uses group-centered advantage normalization. | `[src/verl_mint/backends/qwen_sft.py:567-610]()` |
| **Reverse KL** | Minimizes KL divergence between the current policy and a target distribution. | `[src/verl_mint/backends/qwen_sft.py:612-640]()` |

### Reference Model Caching
For algorithms like DPO and GRPO that require a static reference model, `QwenSFTTrainingBackend` maintains an internal `_reference_models` cache `[src/verl_mint/backends/qwen_sft.py:237]()`. When a reference model is needed, it is loaded once and moved to the same device as the active training session `[src/verl_mint/backends/qwen_sft.py:380-405]()`.

---

## Inference Operations

The `QwenTextInferenceBackend` handles text generation and log-probability calculation. It uses a simplified tokenization utility `_to_int_tokens` for processing prompt strings `[src/verl_mint/backends/qwen_sft.py:102-103]()`.

### Inference Sequence Diagram
"Interaction between the Inference Backend and the underlying Transformers model."

```mermaid
sequenceDiagram
    participant C as Client
    participant B as QwenTextInferenceBackend
    participant M as AutoModelForCausalLM
    
    C->>B: generate(GenerateRequest)
    B->>B: _to_int_tokens(prompt)
    B->>M: model.generate(input_ids, sampling_params)
    M-->>B: output_ids
    B-->>C: GenerateResult(tokens, logprobs)
    
    C->>B: compute_logprobs(ModelInput)
    B->>M: model.forward(input_ids)
    M-->>B: logits
    B->>B: log_softmax + gather
    B-->>C: list[float] (logprobs)
```
Sources: `[src/verl_mint/backends/qwen_sft.py:688-755]()`, `[src/verl_mint/backends/qwen_sft.py:757-795]()`

---

## Checkpointing and State Management

The backend supports saving and loading state via `save_state` and `load_state`. 

- **LoRA Filtering**: When saving a LoRA-enabled model, the backend filters the `state_dict` to only include keys containing `"lora_"` or `"modules_to_save"`, significantly reducing checkpoint size `[src/verl_mint/backends/qwen_sft.py:98-99]()`.
- **Optimizer State**: The optimizer state is serialized alongside the model weights to ensure training can resume exactly from a specific step `[src/verl_mint/backends/qwen_sft.py:348-360]()`.
- **Artifact Resolution**: It uses `LocalStorageRepo` to resolve `mint://` and `repo://` URIs to local filesystem paths for persistence `[src/verl_mint/backends/qwen_sft.py:340-345]()`.

### Capabilities
The backend advertises its capabilities via the `capabilities` property, indicating it supports LoRA, checkpointing, and specific RLHF loss functions `[src/verl_mint/backends/qwen_sft.py:242-251]()`.

---

## Key Functions Summary

| Function | Role |
| :--- | :--- |
| `_maybe_wrap_with_lora` | Injects LoRA adapters into the base model if a rank is provided. `[src/verl_mint/backends/qwen_sft.py:90-95]()` |
| `_group_advantages` | Implements the normalization logic for GRPO advantages based on `group_id`. `[src/verl_mint/backends/qwen_sft.py:161-181]()` |
| `_weighted_mean` | Calculates loss averages while masking out padding tokens. `[src/verl_mint/backends/qwen_sft.py:147-149]()` |
| `_clear_model_cache` | Clears reference models and empties CUDA cache to prevent OOM. `[src/verl_mint/backends/qwen_sft.py:184-188]()` |

**Sources:**
- `src/verl_mint/backends/qwen_sft.py`
- `src/verl_mint/contracts.py`
- `src/verl_mint/model_registry.py`

---

# Page: veRL Backend

# veRL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/backends/verl.py](src/verl_mint/backends/verl.py)

</details>



The veRL backend provides a robust integration layer between the MinT service and the **veRL** (Versatile REinforcement Learning) library. It leverages Ray for distributed execution and Hydra for complex configuration management, enabling large-scale RL training and inference workflows.

## Overview and Purpose

The veRL backend implementation is centered around three primary classes: `VerlTrainingBackend`, `VerlInferenceBackend`, and `VerlPPOJobRunner`. Unlike the Qwen SFT backend which runs locally, the veRL backend is designed to orchestrate remote Ray jobs, manage isolated runtime environments, and handle the high-dimensional configurations required by Megatron-LM and veRL.

### Key Responsibilities
*   **Environment Isolation**: Dynamically constructing `PYTHONPATH` and Ray `runtime_env` based on a `manifest.json` or root directory to ensure version consistency across distributed nodes [[src/verl_mint/backends/verl.py:87-115](), [src/verl_mint/backends/verl.py:129-154]()].
*   **Configuration Merging**: Unifying Hydra/OmegaConf defaults with model-specific parallelism settings and user-provided overrides [[src/verl_mint/backends/verl.py:228-259](), [src/verl_mint/backends/verl.py:277-313]()].
*   **MoE and Megatron Detection**: Automatically adjusting Megatron-LM configurations based on whether a model is detected as a Mixture-of-Experts (MoE) [[src/verl_mint/backends/verl.py:315-339]()].
*   **Data Adaptation**: Bridging the gap between MinT's `ExperienceBatch` and veRL's `DataProto` using the `VerlBatchAdapter` [[src/verl_mint/backends/verl.py:440-457]()].

---

## Architecture and Data Flow

The following diagram illustrates how a training request moves from the high-level `VerlTrainingBackend` through the configuration layer into a remote Ray task.

### veRL Training Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "MinT Service Layer"
        A["TrainingService"] -- "train_step(TrainOpRequest)" --> B["VerlTrainingBackend"]
    end

    subgraph "Configuration & Environment"
        B -- "resolve root" --> C["_runtime_env_from_root"]
        B -- "merge configs" --> D["_get_verl_config"]
        D -- "detect MoE" --> E["_update_megatron_config_for_moe"]
    end

    subgraph "Ray Remote Execution"
        B -- "ray.remote" --> F["VerlPPOJobRunner.run_ppo"]
        F -- "DataProto" --> G["verl.workers.ppo_trainer"]
    end

    C --> H["manifest.json / PYTHONPATH"]
    D --> I["Hydra / OmegaConf"]
    E --> J["Megatron-LM Config"]

    style B stroke-width:4px
    style F stroke-width:4px
```
**Sources:** [src/verl_mint/backends/verl.py:341-382](), [src/verl_mint/backends/verl.py:534-580](), [src/verl_mint/backends/verl.py:657-695]()

---

## Runtime Environment Isolation

A critical feature of the veRL backend is the ability to run against a specific version of veRL or Megatron-LM without polluting the global environment. This is managed via `VERL_MINT_RUNTIME_ENV_ROOT`.

### Manifest-based Path Resolution
If a `manifest.json` exists in the root, the backend parses it to determine `site-packages` and source directories [[src/verl_mint/backends/verl.py:88-105]()]. Otherwise, it defaults to a standard veRL layout including `Megatron-LM` and `Megatron-Bridge` [[src/verl_mint/backends/verl.py:107-115]()].

| Environment Variable | Role |
| :--- | :--- |
| `VERL_MINT_RUNTIME_ENV_ROOT` | The base directory containing the veRL source and dependencies [[src/verl_mint/backends/verl.py:70-70]()]. |
| `PYTHONPATH` | Dynamically updated to include isolated site-packages and source dirs [[src/verl_mint/backends/verl.py:141-143]()]. |
| `VERL_MINT_HF_MODULES_PATH` | Optional path for custom HuggingFace modules [[src/verl_mint/backends/verl.py:71-71]()]. |

**Sources:** [src/verl_mint/backends/verl.py:87-115](), [src/verl_mint/backends/verl.py:129-154]()

---

## Configuration and MoE Detection

The backend uses `_get_verl_config` to assemble the final configuration for a session. It merges:
1.  Hardcoded defaults (e.g., `ppo_trainer` algorithm) [[src/verl_mint/backends/verl.py:277-285]()].
2.  Model-specific config from the registry (Parallelism settings) [[src/verl_mint/backends/verl.py:291-300]()].
3.  User-provided `config_overrides` from the `SessionSpec` [[src/verl_mint/backends/verl.py:303-310]()].

### Megatron-LM Config Switching
The function `_update_megatron_config_for_moe` detects if a model is MoE (e.g., Qwen2-57B-A14B) by checking `ModelConfig.is_moe` [[src/verl_mint/backends/verl.py:315-321]()]. If true, it automatically sets Megatron flags such as `moe_grouped_gemm` and `moe_router_load_balancing_type` [[src/verl_mint/backends/verl.py:323-339]()].

**Sources:** [src/verl_mint/backends/verl.py:277-313](), [src/verl_mint/backends/verl.py:315-339]()

---

## VerlPPOJobRunner and Ray Execution

The `VerlPPOJobRunner` class acts as the remote entry point on the Ray cluster. It is decorated with `@ray.remote` in the `VerlTrainingBackend` [[src/verl_mint/backends/verl.py:534-534]()].

### PPO Job Lifecycle
1.  **Initialization**: In `__init__`, it applies the runtime environment to the remote process and imports veRL components lazily [[src/verl_mint/backends/verl.py:616-628]()].
2.  **Step Execution**: The `run_ppo` method converts `TrainOpRequest` data into a veRL `DataProto` using `VerlBatchAdapter.to_data_proto` [[src/verl_mint/backends/verl.py:657-674]()].
3.  **Training**: It invokes the veRL trainer's `fit` or `step` methods [[src/verl_mint/backends/verl.py:680-685]()].
4.  **Checkpointing**: It tracks the global step and manages saving/loading via the veRL `CheckpointManager` [[src/verl_mint/backends/verl.py:642-655](), [src/verl_mint/backends/verl.py:697-715]()].

### VerlBatchAdapter Mapping
The `VerlBatchAdapter` ensures that MinT's standardized `ExperienceBatch` is compatible with veRL's internal keys.

| MinT Field | veRL DataProto Key |
| :--- | :--- |
| `input_ids` | `input_ids` |
| `responses` | `responses` |
| `rewards` | `reward` |
| `advantages` | `advantages` |
| `logprobs` | `old_log_probs` |

**Sources:** [src/verl_mint/backends/verl.py:440-457](), [src/verl_mint/backends/verl.py:611-715]()

---

## Backend Factories

The system provides factory functions to instantiate these backends with appropriate defaults.

*   **`default_verl_training_backend`**: Returns a `VerlTrainingBackend` configured with `TrainingCapabilities` for PPO, GRPO, and Reverse KL [[src/verl_mint/backends/verl.py:732-747]()].
*   **`default_verl_inference_backend`**: Returns a `VerlInferenceBackend` [[src/verl_mint/backends/verl.py:750-753]()].

**Sources:** [src/verl_mint/backends/verl.py:732-753]()

---

# Page: MinT Training Adapter

# MinT Training Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/backends/__init__.py](src/verl_mint/backends/__init__.py)
- [src/verl_mint/backends/mint_training.py](src/verl_mint/backends/mint_training.py)

</details>



The MinT Training Adapter acts as the translation layer between the raw experience payloads received via the REST API and the structured data formats required by backends (such as veRL). It specifically handles the transformation of reinforcement learning (RL) data, group-relative advantage estimation for GRPO, and the normalization of heterogeneous input formats into standardized `DataProto` compatible structures.

## Overview and Purpose

The primary role of the MinT Training Adapter is to ensure that training data—often provided as raw token lists and rewards—is correctly formatted for loss functions like Group Relative Policy Optimization (GRPO) and Reverse KL divergence. It abstracts the complexity of advantage normalization and token alignment, allowing the `BackendRouter` to process diverse RL workloads through a unified interface.

Sources: [src/verl_mint/backends/mint_training.py:1-12]()

## Data Transformation Flow

The adapter processes raw JSON-like payloads into a list of "datums" that include model inputs, loss function parameters, and metadata.

### Payload Normalization
The utility `_extract_samples` is used to handle multiple input formats. It can process a single experience batch containing a `samples` list or a flat payload representing a single sample [src/verl_mint/backends/mint_training.py:35-44]().

### GRPO Transformation
For GRPO, the system performs the following steps:
1.  **Extraction**: Pulls `prompt_tokens` and `completion_tokens` from the payload.
2.  **Advantage Calculation**: If advantages are not provided, it calculates group-centered advantages using `_group_centered_advantages`.
3.  **Token Concatenation**: Merges prompt and completion tokens into a single sequence for the model forward pass.
4.  **Structure Building**: Creates a dictionary containing `model_input` (tokens), `loss_fn_inputs` (target_tokens, weights, logprobs, advantages), and `metadata`.

Sources: [src/verl_mint/backends/mint_training.py:74-111]()

## Group-Centered Advantage Normalization

A key feature of the MinT adapter is the implementation of group-relative advantage normalization, which is essential for GRPO. The function `_group_centered_advantages` groups samples by a `group_id` and normalizes rewards within each group.

### Implementation Details
- **Grouping**: Samples are collected into buckets based on their `group_id` [src/verl_mint/backends/mint_training.py:55-58]().
- **Statistics**: For each group, the mean and standard deviation of rewards are calculated [src/verl_mint/backends/mint_training.py:62-64]().
- **Normalization**: The advantage for each completion token is calculated as `(reward - mean) / std`. If the standard deviation is zero, it defaults to `reward - mean` [src/verl_mint/backends/mint_training.py:67-70]().

Sources: [src/verl_mint/backends/mint_training.py:54-71]()

## Natural Language to Code Entity Mapping

The following diagrams bridge the gap between high-level RL concepts and the specific code entities in `mint_training.py`.

### Experience to Datum Mapping
"This diagram shows how a raw experience payload is mapped to the internal datum structure used for training."

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Experience Batch"]
        B["Policy Rewards"]
        C["Prompt/Completion"]
    end

    subgraph "Code Entity Space (mint_training.py)"
        A1["payload: Mapping[str, Any]"]
        B1["_group_centered_advantages()"]
        C1["build_mint_grpo_datum()"]
        D1["loss_fn_inputs"]
        E1["model_input"]
    end

    A --> A1
    B --> B1
    C --> C1
    B1 --> D1
    C1 --> E1
    A1 --> C1
```
Sources: [src/verl_mint/backends/mint_training.py:54-111]()

### Training Adapter Logic
"This diagram illustrates the logical flow within the MinTTrainingAdapter when a training step is invoked."

```mermaid
graph LR
    subgraph "Input"
        REQ["TrainOpRequest"]
    end

    subgraph "MinTTrainingAdapter.step()"
        PROC["_extract_samples()"]
        ADV["_group_centered_advantages()"]
        BUILD["build_mint_grpo_datums()"]
    end

    subgraph "Output"
        DP["DataProto / Batch"]
    end

    REQ --> PROC
    PROC --> ADV
    ADV --> BUILD
    BUILD --> DP
```
Sources: [src/verl_mint/backends/mint_training.py:162-172]()

## Key Functions and Classes

### MinTTrainingAdapter
The `MinTTrainingAdapter` class wraps a specific trainer instance and provides a `step` method that handles the conversion of `TrainOpRequest` objects into training operations [src/verl_mint/backends/mint_training.py:162-172](). It defines default methods for optimization (`optimizer_step`, `optim_step`) and checkpoint exporting (`save_checkpoint`) [src/verl_mint/backends/mint_training.py:166-167]().

### Reverse KL Support
The adapter also supports Reverse KL payloads, identified by the presence of `student_input` and `target_tokens` within the data list [src/verl_mint/backends/mint_training.py:46-51](). The `build_mint_reverse_kl_datums` function constructs the necessary inputs for KL-divergence based training, including `reference_logprobs` and `temperature` [src/verl_mint/backends/mint_training.py:114-158]().

### Utility Functions
| Function | Description |
| :--- | :--- |
| `build_mint_grpo_datums` | High-level entry point to convert a full payload into GRPO-ready datums. |
| `_as_float_list` | Ensures input data (like logprobs or weights) matches the expected completion length. |
| `is_mint_reverse_kl_payload` | Heuristic check to determine if the payload follows the Reverse KL schema. |

Sources: [src/verl_mint/backends/mint_training.py:24-51](), [src/verl_mint/backends/mint_training.py:108-111]()

## Integration with veRL
The `MinTTrainingAdapter` and its utilities are exported via the `verl_mint.backends` module [src/verl_mint/backends/__init__.py:6](). While the adapter handles the data structure, it often works in tandem with the `VerlBatchAdapter` to convert these dictionaries into the `DataProto` format required by the veRL Ray-based trainers [src/verl_mint/backends/__init__.py:11]().

Sources: [src/verl_mint/backends/__init__.py:1-38]()

---

# Page: Model Registry and Storage

# Model Registry and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/model_registry.py](src/verl_mint/model_registry.py)
- [src/verl_mint/storage.py](src/verl_mint/storage.py)

</details>



The Model Registry and Storage modules provide the infrastructure for configuring model architectures and managing the persistence of artifacts (checkpoints, logs, and datasets) across the `verl-mint` ecosystem. These modules ensure that backends have access to consistent hardware parallelism settings and a unified interface for file I/O, whether running on a single node or a distributed cluster.

### Infrastructure Overview

The relationship between the registry and storage modules is centered around the lifecycle of a model. The **Model Registry** defines how a model should be loaded and partitioned across GPUs, while the **Storage** layer defines where the resulting weights and states are saved.

#### Registry-to-Storage Mapping
| Component | Responsibility | Primary Entity |
|:---|:---|:---|
| **Model Registry** | Hardware & Parallelism Config | `ModelConfig` [src/verl_mint/model_registry.py:9-31]() |
| **Storage** | URI Resolution & Path Safety | `LocalStorageRepo` [src/verl_mint/storage.py:24-113]() |

---

## Model Registry

The Model Registry serves as a centralized database of `ModelConfig` objects. It defines critical parameters for both training and inference, such as Tensor Parallelism (`tp`), Pipeline Parallelism (`pp`), and Expert Parallelism (`ep`) for MoE models [src/verl_mint/model_registry.py:15-19]().

The registry supports several Qwen3 variants by default, ranging from 0.6B to 30B-A3B (MoE) models [src/verl_mint/model_registry.py:46-122](). It also provides utility functions like `normalize_model_name` to map local disk paths (e.g., HuggingFace cache directories) back to known registry keys [src/verl_mint/model_registry.py:125-134]().

### Runtime Overrides
A key feature of the registry is the ability to override hardcoded configurations at runtime using the `VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON` environment variable [src/verl_mint/model_registry.py:139-155](). This allows users to adjust parallelism or memory utilization settings without modifying the source code.

For details, see [Model Registry](#5.1).

**Sources:**
- [src/verl_mint/model_registry.py:9-122]()
- [src/verl_mint/model_registry.py:125-160]()

---

## Storage and Artifact Management

The Storage module manages artifact persistence through the `LocalStorageRepo` class [src/verl_mint/storage.py:24](). It abstracts physical file paths behind a URI-based system, primarily using the `mint://` scheme [src/verl_mint/storage.py:90-92]().

### URI Schemes and Resolution
- `mint://`: Resolves relative to the configured storage root [src/verl_mint/storage.py:90]().
- `repo://`: A legacy alias for `mint://` [src/verl_mint/storage.py:93-96]().
- `file://`: Resolves absolute paths, provided they remain within the storage root boundary [src/verl_mint/storage.py:97-100]().

### Shared Storage Detection
In distributed environments (like Ray-based training), `verl-mint` must distinguish between node-local storage (e.g., `/tmp`) and shared network storage (e.g., NFS or Lustre). The system uses environment variables like `VERL_MINT_STORAGE_SHARED` and `VERL_MINT_SHARED_STORAGE_ROOTS` to enforce path safety and ensure that checkpoints are accessible by all participating workers [src/verl_mint/storage.py:44-76]().

For details, see [Storage and Artifact Management](#5.2).

**Sources:**
- [src/verl_mint/storage.py:7-10]()
- [src/verl_mint/storage.py:24-31]()
- [src/verl_mint/storage.py:78-101]()

---

## Infrastructure Entity Map

The following diagram illustrates how the natural language concepts of "Model Configs" and "Artifact Storage" map to specific code entities and environment variables.

### Entity Relationship Diagram
```mermaid
graph TD
    subgraph "Model Registry Space"
        MODEL_CONFIGS["MODEL_CONFIGS (dict)"]
        ModelConfig["class ModelConfig"]
        get_model_config["get_model_config()"]
        ENV_OVERRIDES["VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON"]
    end

    subgraph "Storage Space"
        LocalStorageRepo["class LocalStorageRepo"]
        STORAGE_ROOT["VERL_MINT_STORAGE_ROOT"]
        SHARED_ROOTS["VERL_MINT_SHARED_STORAGE_ROOTS"]
        mint_uri["mint:// URI"]
    end

    subgraph "Backend Integration"
        Backend["Training/Inference Backend"]
    end

    ENV_OVERRIDES -.->|Overrides| get_model_config
    get_model_config -->|Returns| ModelConfig
    MODEL_CONFIGS -->|Stores| ModelConfig
    
    Backend -->|Queries| get_model_config
    Backend -->|Resolves Paths| LocalStorageRepo
    
    LocalStorageRepo -->|Uses| STORAGE_ROOT
    LocalStorageRepo -->|Validates| SHARED_ROOTS
    mint_uri -->|Input to| LocalStorageRepo
```
**Sources:**
- [src/verl_mint/model_registry.py:9-155]()
- [src/verl_mint/storage.py:7-106]()

### Path Resolution Logic
```mermaid
graph LR
    InputURI["Input URI"] --> SchemeMatch{"Scheme?"}
    SchemeMatch -->|"mint://"| SafeJoin["_safe_join(relative)"]
    SchemeMatch -->|"file://"| AbsoluteCheck["_ensure_inside_root(path)"]
    SchemeMatch -->|"raw path"| SafeJoin
    
    SafeJoin --> RootConcat["self.root / relative"]
    RootConcat --> FinalPath["Resolved Path"]
    AbsoluteCheck --> FinalPath
    
    subgraph "Safety Enforcement"
        FinalPath --> RelativeCheck["path.relative_to(self.root)"]
        RelativeCheck -->|Fails| ValueError["raise ValueError"]
    end
```
**Sources:**
- [src/verl_mint/storage.py:89-113]()

---

# Page: Model Registry

# Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/model_registry.py](src/verl_mint/model_registry.py)

</details>



The Model Registry in `verl-mint` serves as the central authority for hardware-aware model configurations. It defines how specific large language models (primarily from the Qwen family) should be partitioned across GPUs for both training and inference tasks. This module ensures that complex parallelism strategies (TP, PP, EP, CP) are consistently applied across different backends.

## ModelConfig Data Structure

The core of the registry is the `ModelConfig` dataclass, which encapsulates architectural details, parallelism constraints, and engine-specific tuning parameters.

### Parallelism Fields
The registry tracks several dimensions of parallelism to support distributed training and inference:
*   **TP (Tensor Parallelism):** Splits individual layers across devices.
*   **PP (Pipeline Parallelism):** Splits layers across devices sequentially.
*   **EP (Expert Parallelism):** Specifically for MoE (Mixture of Experts) models.
*   **CP (Context Parallelism):** Parallelism across the sequence length dimension.
*   **ETP (Expert Tensor Parallelism):** A specialized hybrid for MoE models.

### Field Definitions
| Field | Type | Description |
| :--- | :--- | :--- |
| `num_parameters` | `float` | Size of the model in billions of parameters. |
| `is_moe` | `bool` | Flag indicating if the model uses Mixture of Experts. |
| `inference_tp` / `inference_dp` | `int` | Default Tensor and Data parallelism for inference. |
| `train_tp` / `train_pp` / `train_ep` / `train_cp` | `int` | Parallelism strategy for training sessions. |
| `vllm_engine` | `str` | Specifies the vLLM backend (e.g., `verl_http`, `async`). |
| `gradient_checkpointing` | `bool` | Whether to trade compute for memory during training. |
| `train_lora_rank` / `train_lora_alpha` | `int` | Default LoRA hyperparameters for the specific model. |

Sources: [src/verl_mint/model_registry.py:8-44]()

## Registered Models

The `MODEL_CONFIGS` dictionary contains pre-defined settings for the Qwen3 model family, ranging from 0.6B dense models to 30B MoE variants.

### Natural Language to Code Entity Mapping: Model Definitions
This diagram maps common model identifiers to their internal `ModelConfig` representations and hardware requirements.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q06["Qwen 0.6B"]
        Q4B["Qwen 4B"]
        Q30B["Qwen 30B MoE"]
    end

    subgraph "Code Entity Space (MODEL_CONFIGS)"
        M06["Qwen/Qwen3-0.6B"]
        M4B["Qwen/Qwen3-4B"]
        M30B["Qwen/Qwen3-30B-A3B"]
    end

    subgraph "Hardware Constraints (ModelConfig)"
        C06["TP: 1, PP: 1"]
        C4B["TP: 1, PP: 1, Grad_Checkpoint: True"]
        C30B["TP: 4, EP: 1, MoE: True"]
    end

    Q06 --> M06
    Q4B --> M4B
    Q30B --> M30B

    M06 --> C06
    M4B --> C4B
    M30B --> C30B
```

Sources: [src/verl_mint/model_registry.py:46-122]()

## Resolution and Overrides

The registry provides utility functions to resolve model names and allow for runtime configuration adjustments via environment variables.

### Name Normalization
The `normalize_model_name` function handles the conversion of local filesystem paths (e.g., HuggingFace cache paths) back into standard registry keys using regex patterns. It specifically looks for the `models--{org}--{model}` pattern common in `huggingface_hub` downloads.

### Dynamic Overrides
The registry supports runtime overrides via the `VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON` environment variable. This allows users to change parallelism or memory settings without modifying the source code.

1.  **Fetch Base Config:** Retrieve the hardcoded `ModelConfig` from `MODEL_CONFIGS`.
2.  **Parse JSON:** Read the environment variable.
3.  **Validate Fields:** Ensure override keys exist in `ModelConfig.__dataclass_fields__`.
4.  **Merge:** Return a new instance with overridden values using `dataclasses.replace`.

### Logic Flow: Config Retrieval
This diagram illustrates the data flow from a raw model string to a final `ModelConfig` object.

```mermaid
flowchart TD
    Input["model_name_or_path (string)"] --> Norm["normalize_model_name()"]
    Norm --> BaseCfg["Lookup in MODEL_CONFIGS"]
    
    Env["VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON"] --> CheckEnv{Is Env Set?}
    
    CheckEnv -- No --> ReturnBase["Return Base ModelConfig"]
    CheckEnv -- Yes --> Parse["json.loads()"]
    
    BaseCfg --> Merge["get_model_config() - replace()"]
    Parse --> Merge
    
    Merge --> Final["Final ModelConfig Instance"]
```

Sources: [src/verl_mint/model_registry.py:125-156]()

## GPU Resource Calculation

The `ModelConfig` class includes properties to calculate the total GPU requirement for a given configuration:

*   **`inference_gpus`**: Simple product of `inference_tp * inference_dp`.
*   **`train_gpus`**: A complex calculation accounting for the interaction between TP, PP, EP, CP, and ETP. 
    *   If `train_ep` and `train_tp` are both active, it handles the MoE partitioning logic.
    *   Default behavior returns the product of all training parallelism dimensions: `tp * pp * ep * cp`.

Sources: [src/verl_mint/model_registry.py:32-43]()

## Key Functions

| Function | Role |
| :--- | :--- |
| `normalize_model_name` | Maps paths like `.../models--Qwen--Qwen3-0.6B/...` to `Qwen/Qwen3-0.6B`. |
| `get_model_config` | Returns the `ModelConfig` with environment-based overrides applied. |
| `get_training_parallelism` | Helper that returns a 5-tuple of training parallelism settings (`tp, pp, ep, cp, etp`). |

Sources: [src/verl_mint/model_registry.py:125-161]()

---

# Page: Storage and Artifact Management

# Storage and Artifact Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/storage.py](src/verl_mint/storage.py)

</details>



The storage subsystem in `verl-mint` provides a unified interface for managing model artifacts, checkpoints, and session data. It abstracts the underlying filesystem through the `LocalStorageRepo` class, enforcing path safety and managing shared storage detection across distributed environments (e.g., Ray clusters).

## LocalStorageRepo and URI Schemes

The `LocalStorageRepo` is the primary entity responsible for translating abstract URIs into concrete filesystem paths. It ensures that all file operations remain within a designated storage root to prevent directory traversal attacks and accidental data leakage.

### URI Schemes
The system supports three primary URI schemes:
*   `mint://`: The standard scheme for internal artifacts. Paths are resolved relative to the `LocalStorageRepo.root` [src/verl-mint/storage.py:90-92]().
*   `repo://`: A legacy alias for `mint://`, maintained for backward compatibility with older checkpoints and tests [src/verl-mint/storage.py:93-96]().
*   `file://`: Used for absolute paths. These are still validated to ensure they reside within the configured storage root [src/verl-mint/storage.py:97-100]().

### Resolution Logic
Resolution is handled via two main methods that wrap the internal `_resolve` logic:
*   `resolve_for_write(uri)`: Resolves the URI and ensures the parent directory exists [src/verl-mint/storage.py:78-81]().
*   `resolve_for_read(uri)`: Resolves the URI and verifies that the file or directory actually exists on disk, raising a `FileNotFoundError` otherwise [src/verl-mint/storage.py:83-87]().

### URI Resolution Flow
The following diagram illustrates how a URI string is transformed into a validated `Path` object.

**Diagram: URI Resolution Process**
```mermaid
graph TD
    subgraph "URI Resolution Logic"
        Start["Input URI"] --> SchemeCheck{"Scheme?"}
        SchemeCheck -- "mint:// or repo://" --> RelativeJoin["_safe_join(relative_path)"]
        SchemeCheck -- "file://" --> AbsoluteCheck["_ensure_inside_root(absolute_path)"]
        SchemeCheck -- "None (Raw Path)" --> RelativeJoin
        
        RelativeJoin --> SafePath["(root / relative).resolve()"]
        SafePath --> InsideRootCheck["_ensure_inside_root(path)"]
        InsideRootCheck -- "Pass" --> Result["Return Path"]
        InsideRootCheck -- "Fail" --> Error["ValueError: path escapes storage root"]
        AbsoluteCheck -- "Pass" --> Result
        AbsoluteCheck -- "Fail" --> Error
    end

    style Error stroke-dasharray: 5 5
```
**Sources:** [src/verl-mint/storage.py:78-113]()

## Path Safety and Root Enforcement

To maintain security and organizational consistency, `LocalStorageRepo` implements strict path validation:

*   **`_safe_join`**: Joins a relative path to the root and resolves it to an absolute path before validation [src/verl-mint/storage.py:103-106]().
*   **`_ensure_inside_root`**: Uses `path.relative_to(self.root)` to confirm the resolved path is a child of the root. If the path attempts to escape (e.g., via `..` segments), a `ValueError` is raised [src/verl-mint/storage.py:108-112]().

**Sources:** [src/verl-mint/storage.py:103-113]()

## Shared Storage Detection

In distributed training scenarios (like those using Ray), nodes must often share access to checkpoints. `verl-mint` uses environment variables to detect and enforce shared storage requirements.

### Configuration Environment Variables
| Variable | Description | Default |
| :--- | :--- | :--- |
| `VERL_MINT_STORAGE_ROOT` | The base directory for all mint artifacts. | `/tmp/verl-mint-storage` |
| `VERL_MINT_STORAGE_SHARED` | Boolean flag (`1`, `true`, etc.) to force-mark the root as shared. | `None` |
| `VERL_MINT_SHARED_STORAGE_ROOTS` | A `os.pathsep` delimited list of paths known to be shared (e.g., NFS/Ceph mounts). | `""` |

**Sources:** [src/verl-mint/storage.py:7-10](), [src/verl-mint/storage.py:17-20]()

### Shared Detection Logic
1.  **Explicit Flag**: If `VERL_MINT_STORAGE_SHARED` is truthy, the storage is considered shared regardless of path [src/verl-mint/storage.py:46-47]().
2.  **Known Shared Roots**: The system checks if the storage path resides within any directory listed in `VERL_MINT_SHARED_STORAGE_ROOTS` [src/verl-mint/storage.py:54-61]().
3.  **Local Detection**: `is_probably_node_local()` checks if the root is under `/tmp`, which usually implies non-shared, node-local storage [src/verl-mint/storage.py:36-42]().

### Enforcement Methods
*   `require_shared_storage(reason)`: Validates the global root is shared [src/verl-mint/storage.py:63-69]().
*   `require_shared_path(path, reason)`: Validates a specific path is shared [src/verl-mint/storage.py:70-77]().

**Sources:** [src/verl-mint/storage.py:36-77]()

## Implementation Details

### Data Structures and Constants
The module defines several constants to standardize environment variable access across the codebase:
*   `storage_env_name()` returns `VERL_MINT_STORAGE_ROOT` [src/verl-mint/storage.py:115-116]().
*   `shared_storage_env_name()` returns `VERL_MINT_STORAGE_SHARED` [src/verl-mint/storage.py:119-120]().
*   `shared_storage_roots_env_name()` returns `VERL_MINT_SHARED_STORAGE_ROOTS` [src/verl-mint/storage.py:123-124]().

### System Interaction Diagram
This diagram maps the natural language concepts of "Shared Storage" and "URI Resolution" to the specific classes and environment variables in the code.

**Diagram: Storage System Entity Map**
```mermaid
graph LR
    subgraph "Environment Configuration"
        V_ROOT["VERL_MINT_STORAGE_ROOT"]
        V_SHARED["VERL_MINT_STORAGE_SHARED"]
        V_LIST["VERL_MINT_SHARED_STORAGE_ROOTS"]
    end

    subgraph "Code Entity: LocalStorageRepo"
        RepoClass["LocalStorageRepo"]
        
        subgraph "Methods"
            M_ENV["from_env()"]
            M_READ["resolve_for_read()"]
            M_WRITE["resolve_for_write()"]
            M_SAFE["_safe_join()"]
            M_REQ["require_shared_storage()"]
        end
    end

    V_ROOT -- "Sets root path" --> M_ENV
    V_SHARED -- "Overrides shared check" --> M_REQ
    V_LIST -- "Validated against" --> M_REQ
    
    M_READ -- "Uses" --> M_SAFE
    M_WRITE -- "Uses" --> M_SAFE
    M_SAFE -- "Calls" --> M_INSIDE["_ensure_inside_root()"]

    RepoClass -- "Manages" --> FS["Filesystem Artifacts"]
```
**Sources:** [src/verl-mint/storage.py:7-31](), [src/verl-mint/storage.py:63-113]()

### Initialization
`LocalStorageRepo` is typically initialized via `from_env()`, which resolves the path and expands user home directories (e.g., `~`) [src/verl-mint/storage.py:28-31](). The `ensure()` method is then called to create the root directory if it does not exist [src/verl-mint/storage.py:33-34]().

**Sources:** [src/verl-mint/storage.py:27-34]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_import_boundaries.py](tests/test_import_boundaries.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_verl_backend.py](tests/test_verl_backend.py)
- [tests/verl_fake_runtime.py](tests/verl_fake_runtime.py)

</details>



The `verl-mint` test suite is designed to validate the entire stack from low-level data contracts and lazy-loading boundaries to complex RL training loops. The infrastructure utilizes a combination of **Fake Backends** to test the control plane without heavy dependencies and a **Fake Runtime** to simulate veRL's distributed execution.

## Testing Philosophy and Structure

The testing strategy is divided into three primary tiers:

1.  **Unit Tests & Logic Validation**: Located in `tests/`, these verify the `BackendRouter`, session lifecycle, and strict import boundaries to ensure the client SDK remains lightweight.
2.  **Mocked Backend Integration**: Uses `verl_fake_runtime.py` to simulate complex training behaviors (PPO, GRPO, DPO) and checkpointing without requiring a Ray cluster or GPUs.
3.  **End-to-End Smoke Tests**: Located in `scripts/`, these run full server-client interactions using both real and fake backends.

### Component Relationship Map

The following diagram illustrates how the testing infrastructure bridges the gap between the `MintService` logic and the simulated execution environments.

**Test Component Architecture**
```mermaid
graph TD
    subgraph "Test Suite (tests/)"
        TR["test_router.py"]
        TIB["test_import_boundaries.py"]
        TVB["test_verl_backend.py"]
    end

    subgraph "Simulated Environment"
        FTB["FakeTrainingBackend"]
        FIB["FakeInferenceBackend"]
        VFR["verl_fake_runtime.py"]
    end

    subgraph "Core System"
        BR["BackendRouter"]
        VTB["VerlTrainingBackend"]
        MS["MintService"]
    end

    TR -->|Instantiates| FTB
    TR -->|Tests| BR
    TVB -->|Uses| VFR
    TVB -->|Tests| VTB
    TIB -->|Validates| MS
    BR -->|Routes to| FTB
```
**Sources:** [tests/test_router.py:162-184](), [tests/test_verl_backend.py:62-70](), [tests/verl_fake_runtime.py:21-80]()

---

## Core Test Modules

### 1. Router and Session Logic
The `test_router.py` file serves as the primary validation for the `BackendRouter`. It uses `FakeTrainingBackend` and `FakeInferenceBackend` to ensure that session handles are correctly managed and that `TrainOpRequest` payloads are properly dispatched.

*   **Key Entities**: `FakeTrainingBackend` [tests/test_router.py:66-71](), `FakeInferenceBackend` [tests/test_router.py:47-48]().
*   **Coverage**: Session opening/closing, checkpoint URI resolution, and capability reporting.

For details, see [Unit Tests](#6.1).

### 2. Import Boundary Enforcement
A critical requirement of `verl-mint` is that the client-side SDK does not pull in heavy server-side dependencies like `torch`, `ray`, or `verl`. The `test_import_boundaries.py` script programmatically checks `sys.modules` to ensure that top-level imports remain "clean".

*   **Logic**: It verifies that `import verl_mint` does not trigger the loading of `verl_mint.backends.verl` [tests/test_import_boundaries.py:8-16]().
*   **Client Surface**: It scans `scripts/client_*_smoke.py` to ensure they do not import server-only classes like `MintService` [tests/test_import_boundaries.py:29-53]().

### 3. veRL Simulation (Fake Runtime)
To test the `VerlTrainingBackend` without a Ray cluster, the suite uses a "Fake Runtime". This module provides stubs that mimic the behavior of veRL's distributed runners.

**Fake Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities (verl_fake_runtime.py)"
        VFR_PPO["run_ppo()"]
        VFR_FT["FakeTrainer"]
        VFR_FR["FakeRollout"]
    end

    subgraph "System Roles"
        SR_PPO["PPO Job Runner"]
        SR_TRAIN["Training Engine"]
        SR_INF["Inference Engine"]
    end

    VFR_PPO -.->|Simulates| SR_PPO
    VFR_FT -.->|Simulates| SR_TRAIN
    VFR_FR -.->|Simulates| SR_INF
```
**Sources:** [tests/verl_fake_runtime.py:10-14](), [tests/verl_fake_runtime.py:21-28](), [tests/verl_fake_runtime.py:80-82]()

*   **`FakeTrainer`**: Implements `train_step`, `ppo_step`, and `grpo_step`, returning deterministic loss values and incrementing internal step counters [tests/verl_fake_runtime.py:32-46]().
*   **`run_ppo`**: A standalone function that records calls to `RUN_PPO_CALLS` to verify that the backend correctly passes Hydra configurations and overrides [tests/verl_fake_runtime.py:10-14]().

For details, see [veRL Backend Tests and Fake Runtime](#6.2).

---

## Testing Infrastructure Summary

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Backend Mocking** | `FakeTrainingBackend` | [tests/test_router.py:66]() |
| **Inference Mocking** | `FakeInferenceBackend` | [tests/test_router.py:47]() |
| **Dependency Isolation** | `test_top_level_import_does_not_load_verl_backend` | [tests/test_import_boundaries.py:8]() |
| **Distributed RL Simulation** | `verl_fake_runtime.py` | [tests/verl_fake_runtime.py:1]() |
| **Batch Adaptation** | `test_verl_batch_adapter_builds_dataproto` | [tests/test_verl_backend.py:42]() |

**Sources:** [tests/test_router.py:47-71](), [tests/test_import_boundaries.py:8-16](), [tests/verl_fake_runtime.py:1-86](), [tests/test_verl_backend.py:42-55]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_import_boundaries.py](tests/test_import_boundaries.py)
- [tests/test_router.py](tests/test_router.py)

</details>



The `verl-mint` test suite is designed to validate the core routing logic, session management, and architectural boundaries of the service without necessarily requiring a full Ray cluster or GPU environment for every test. It relies heavily on "Fake" backend implementations to exercise the `BackendRouter` and `MintService` logic.

## Overview and Purpose

The unit testing infrastructure focuses on three primary areas:
1.  **Router Logic**: Ensuring that `BackendRouter` correctly dispatches requests to the appropriate `TrainingBackend` or `InferenceBackend` based on session state [tests/test_router.py:163-184]().
2.  **Session Lifecycle**: Verifying that sessions can be opened, closed, and listed, and that state (like training steps) is tracked correctly [tests/test_router.py:187-215]().
3.  **Import Boundaries**: Enforcing lazy-loading of heavy dependencies (like `verl`) and ensuring the client-side SDK remains decoupled from server-side internal logic [tests/test_import_boundaries.py:8-60]().

## Test Backends

To facilitate testing without hardware dependencies, `tests/test_router.py` defines two mock backends that implement the base interfaces defined in `verl_mint.backends.base`.

### FakeInferenceBackend
Implements `InferenceBackend` to simulate text generation. It performs basic string manipulation (uppercasing) and returns hardcoded logprobs to satisfy the `GenerateResult` contract [tests/test_router.py:47-58]().

### FakeTrainingBackend
Implements `TrainingBackend` and maintains an internal `_Session` map to track training progress [tests/test_router.py:66-75]().
*   **Step Tracking**: Increments internal counters based on the `TrainOp` type (e.g., `OPTIMIZER_STEP` increments by 10, others by 1) [tests/test_router.py:97-107]().
*   **Checkpointing**: Simulates I/O by writing small text files to a temporary directory and returning an `ArtifactRef` [tests/test_router.py:138-143]().
*   **Capabilities**: Reports support for PPO, GRPO, and Reverse KL to allow testing of specialized RL routes [tests/test_router.py:81-89]().

**Sources:** [tests/test_router.py:47-160]()

## Router and Session Management Tests

The `router` fixture initializes a `BackendRouter` with registered fake backends, simulating a heterogeneous environment with both `vllm` (Inference) and `megatron` (Training) providers [tests/test_router.py:162-185]().

### Data Flow: Session Lifecycle
The following diagram illustrates how the `BackendRouter` manages the transition from a `SessionSpec` to an active `TrainingSessionRecord`.

**Router Session Management**
```mermaid
sequenceDiagram
    participant T as Test Function
    participant R as BackendRouter
    participant B as FakeTrainingBackend
    
    T->>R: open_training_session(SessionSpec)
    R->>R: lookup backend_id ("megatron-main")
    R->>B: open_session(spec)
    B-->>R: SessionHandle(backend_session_id)
    R->>R: Create TrainingSessionRecord
    R-->>T: SessionView
    
    T->>R: run_train_op("m1", TrainOpRequest)
    R->>R: Get SessionRecord("m1")
    R->>B: run_train_op(handle, req)
    B-->>R: TrainOpResult(TrainState)
    R-->>T: TrainOpResult
```
**Sources:** [tests/test_router.py:187-215](), [tests/test_router.py:97-107]()

### Key Test Cases
| Test Case | Description | Source |
| :--- | :--- | :--- |
| `test_training_routes_match_mint_shape` | Verifies that the router correctly exposes backend capabilities and tokenizer info. | [tests/test_router.py:187-205]() |
| `test_checkpoint_roundtrip` | Ensures `save_checkpoint` produces a valid URI and `load_checkpoint` restores the expected `TrainState`. | [tests/test_router.py:236-258]() |
| `test_backend_kind_mismatch` | Validates that the router raises `BackendKindMismatchError` if a training session is requested on an inference backend. | [tests/test_router.py:270-279]() |
| `test_rollout_collection` | Tests the coordination between an Inference session and a Training session to produce an `ExperienceBatch`. | [tests/test_router.py:217-234]() |

## Import Boundaries and Client Surface

A critical part of the testing infrastructure is ensuring that the `verl-mint` package does not force users to install the entire `verl` stack if they only need the client or the FastAPI shell.

### Lazy Loading Verification
`test_import_boundaries.py` checks that:
1.  Importing `verl_mint` does not trigger the loading of `verl_mint.backends.verl` into `sys.modules` [tests/test_import_boundaries.py:8-16]().
2.  Accessing the `VerlTrainingBackend` attribute on the top-level module triggers the lazy-load correctly [tests/test_import_boundaries.py:18-27]().

### Client Surface Enforcement
The test `test_client_smokes_use_client_surface` scans the `scripts/client_*_smoke.py` files to ensure they do not import internal server-side components. It forbids imports of `uvicorn`, `TestClient`, `MintService`, or direct backend implementations, forcing the use of the high-level `client_scenarios` SDK [tests/test_import_boundaries.py:29-60]().

**Entity Mapping: Import Boundaries**
```mermaid
graph TD
    subgraph "Client Space (Allowed)"
        C1["client_scenarios.py"]
        C2["contracts.py (Data Classes)"]
        C3["schemas.py (Pydantic)"]
    end

    subgraph "Internal Server Space (Forbidden for Client)"
        S1["app.py (FastAPI)"]
        S2["service.py (MintService)"]
        S3["router.py (BackendRouter)"]
        S4["backends/ (Concrete Backends)"]
    end

    C1 -.->|Enforced by test_client_smokes_use_client_surface| S1
    C1 -.->|Enforced by test_client_smokes_use_client_surface| S2
    C1 -.->|Enforced by test_client_smokes_use_client_surface| S4
```
**Sources:** [tests/test_import_boundaries.py:29-60]()

## Test Configuration (`conftest.py`)

The `tests/conftest.py` file ensures that the `src` directory is added to the `sys.path` before any tests run, allowing for consistent imports regardless of how the test runner is invoked [tests/conftest.py:6-11]().

**Sources:** [tests/conftest.py:1-11]()

---

# Page: veRL Backend Tests and Fake Runtime

# veRL Backend Tests and Fake Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_verl_backend.py](tests/test_verl_backend.py)
- [tests/verl_fake_runtime.py](tests/verl_fake_runtime.py)

</details>



This section covers the testing infrastructure for the `VerlTrainingBackend` and the `VerlInferenceBackend`. Because veRL typically requires a complex Ray cluster and specific hardware (GPUs) for execution, the `verl-mint` codebase utilizes a "Fake Runtime" to simulate these components during unit and integration testing.

## Overview

The testing strategy for the veRL backend relies on two primary components:
1.  **`test_verl_backend.py`**: Integration tests that verify the `VerlTrainingBackend` and `VerlInferenceBackend` correctly interact with the veRL `DataProto` format, handle session lifecycles, and delegate to runners.
2.  **`verl_fake_runtime.py`**: A stub implementation of veRL's trainer and rollout classes. It allows tests to run without a Ray cluster by simulating model training steps (PPO, GRPO, DPO), checkpoint I/O, and inference.

## Fake Runtime Implementation

The `verl_fake_runtime.py` file provides classes and functions that mimic the interface expected by `VerlTrainingBackend` and `VerlPPOJobRunner`.

### FakeTrainer
The `FakeTrainer` class simulates a veRL trainer. It maintains an internal `step` counter and tracks the `last_batch` received to verify data flow.

*   **Initialization**: Sets `initialized = False` and `closed = False` [tests/verl_fake_runtime.py:22-27]().
*   **Step Simulation**: Implements `train_step`, `ppo_step`, `grpo_step`, and `dpo_step`. Each increments the `step` counter and returns a mock loss [tests/verl_fake_runtime.py:32-62]().
*   **Checkpointing**: `save_checkpoint` writes the current step count to a file, and `load_checkpoint` reads it back to restore state [tests/verl_fake_runtime.py:68-74]().

### PPO Job Stubs
To test the `VerlPPOJobRunner` (which normally launches a Ray job), the fake runtime provides:
*   **`run_ppo(config)`**: Appends the config to a global `RUN_PPO_CALLS` list for assertion and returns a mock result dictionary containing the `total_training_steps` [tests/verl_fake_runtime.py:10-14]().
*   **`remote_run_ppo(config)`**: A stub for remote execution that simply calls `run_ppo` [tests/verl_fake_runtime.py:17-18]().

### FakeRollout
The `FakeRollout` class mimics the inference engine used by `VerlInferenceBackend`. It implements a `generate` method that appends " done" to any input prompt [tests/verl_fake_runtime.py:80-85]().

## Integration Tests (`test_verl_backend.py`)

These tests ensure that the backend correctly maps internal `verl-mint` contracts to the veRL-specific execution flow.

### DataProto Mapping
The `VerlBatchAdapter` is tested using a `_FakeDataProto` class to ensure that `tensors`, `non_tensor_batch`, and `meta_info` are correctly transferred from the MinT payload into the veRL-compatible object [tests/test_verl_backend.py:42-55]().

### PPO Job Execution
The test `test_verl_training_backend_runs_ppo_through_verl_job_runner` verifies that:
1.  The backend can be configured to use the fake `run_ppo` function [tests/test_verl_backend.py:62-67]().
2.  Calling `forward_backward_ppo` triggers the runner and correctly updates the training state step count based on the config [tests/test_verl_backend.py:73-87]().
3.  Hydra overrides provided in the `TrainOpRequest` are correctly passed through to the veRL job [tests/test_verl_backend.py:92-95]().

### Session and State Management
The tests verify that opening a session correctly instantiates the trainer and that closing the session invokes the trainer's `shutdown` method [tests/test_verl_backend.py:103-107, 160-161](). It also validates that different training operations (SFT, PPO, GRPO, DPO) are routed to the correct methods on the underlying trainer [tests/test_verl_backend.py:109-147]().

## Data Flow Diagrams

### Training Step Data Flow
This diagram shows how a `TrainOpRequest` flows through the `VerlTrainingBackend` to the `FakeTrainer`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/Client Request"]
    end

    subgraph "Code Entity Space"
        Request["TrainOpRequest (op=FORWARD_BACKWARD)"]
        Backend["VerlTrainingBackend"]
        Adapter["VerlBatchAdapter"]
        Proto["_FakeDataProto (DataProto)"]
        Trainer["FakeTrainer"]
    end

    User --> Request
    Request -->|"run_train_op()"| Backend
    Backend -->|"to_data_proto()"| Adapter
    Adapter --> Proto
    Backend -->|"train_step(Proto)"| Trainer
    Trainer -->|"return {'loss': 0.5}"| Backend
```
Sources: [tests/test_verl_backend.py:109-118](), [tests/verl_fake_runtime.py:32-35]()

### PPO Job Runner Logic
This diagram illustrates how the `VerlPPOJobRunner` uses the `run_ppo` stub to simulate a full RL training job.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RLJob["RL Training Job"]
    end

    subgraph "Code Entity Space"
        VTB["VerlTrainingBackend"]
        VPJ["VerlPPOJobRunner"]
        RPPO["run_ppo (Stub)"]
        RPC["RUN_PPO_CALLS (Global List)"]
    end

    RLJob -->|"forward_backward_ppo()"| VTB
    VTB -->|"execute()"| VPJ
    VPJ -->|"run_ppo(config)"| RPPO
    RPPO -->|"append(config)"| RPC
    RPPO -->|"return {'step': 20}"| VTB
```
Sources: [tests/test_verl_backend.py:58-95](), [tests/verl_fake_runtime.py:10-14]()

## Summary of Key Entities

| Entity | File | Role |
| :--- | :--- | :--- |
| `_FakeDataProto` | `tests/test_verl_backend.py` | Simulates `verl.protocol.DataProto` for testing serialization. |
| `FakeTrainer` | `tests/verl_fake_runtime.py` | Implements `train_step`, `ppo_step`, `save_checkpoint` etc. |
| `run_ppo` | `tests/verl_fake_runtime.py` | Function stub used by `VerlPPOJobRunner` to simulate Ray-based PPO. |
| `VerlBatchAdapter` | `verl_mint/backends/verl.py` | Converts dictionary payloads to `DataProto` objects. |
| `VerlTrainingBackend` | `verl_mint/backends/verl.py` | The concrete backend implementation being tested. |

Sources: [tests/test_verl_backend.py:27-39](), [tests/verl_fake_runtime.py:21-78](), [tests/test_verl_backend.py:42-43]()

---

# Page: Scripts and Smoke Tests

# Scripts and Smoke Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/client_fake_backend_smoke.py](scripts/client_fake_backend_smoke.py)
- [scripts/client_qwen_dpo_smoke.py](scripts/client_qwen_dpo_smoke.py)
- [scripts/client_qwen_grpo_smoke.py](scripts/client_qwen_grpo_smoke.py)
- [scripts/client_qwen_ppo_smoke.py](scripts/client_qwen_ppo_smoke.py)
- [scripts/client_scenarios.py](scripts/client_scenarios.py)
- [scripts/server_smoke.py](scripts/server_smoke.py)

</details>



The `scripts/` directory contains the end-to-end testing infrastructure for the `verl-mint` project. It implements a **two-tier smoke testing pattern**:
1.  **Server-Side Smoke Launchers**: These scripts initialize a local FastAPI application instance with specific backend configurations (e.g., Fake, Qwen, or veRL) and run them in a background thread.
2.  **Client-Side Smoke Scenarios**: These scripts use the `mint.ServiceClient` SDK to execute training and inference workloads against the running server, verifying the entire network and service stack.

### Two-Tier Testing Architecture

The interaction between the server and client scripts allows for verifying complex RL workflows (like GRPO or PPO) without needing a full production cluster.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Server Launcher** | Spins up `uvicorn` with a `MintService` | `scripts/server_smoke.py` [scripts/server_smoke.py:37-49]() |
| **Client Scenario** | Executes SDK calls (create client, forward, optim, save) | `scripts/client_scenarios.py` [scripts/client_scenarios.py:80-120]() |
| **CLI Wrapper** | Simple entry point for specific model/backend combos | `scripts/client_qwen_grpo_smoke.py` [scripts/client_qwen_grpo_smoke.py:8-23]() |

#### Smoke Test Sequence Diagram
This diagram illustrates how a typical smoke test bridges the "Natural Language Space" (the test intent) to the "Code Entity Space" (the actual functions and classes invoked).

```mermaid
sequenceDiagram
    participant CLI as "smoke_qwen_sft.py"
    participant ST as "ServerThread (server_smoke.py)"
    participant MS as "MintService (verl_mint.service)"
    participant CS as "client_scenarios.py"
    participant SDK as "ServiceClient (mint.sdk)"

    CLI->>ST: Start with qwen_app()
    ST->>MS: Initialize LocalStorageRepo
    CLI->>CS: run_qwen_sft_smoke(url)
    CS->>SDK: create_lora_training_client()
    SDK->>MS: POST /v1/training/create
    CS->>SDK: forward_backward(tiny_sft_datum)
    SDK->>MS: POST /v1/training/forward_backward
    MS-->>CS: Return TrainOpResult
```
Sources: [scripts/server_smoke.py:37-49](), [scripts/server_smoke.py:180-200](), [scripts/client_scenarios.py:121-165](), [scripts/client_scenarios.py:9-10]()

---

### Server-Side Smoke Scripts

The server-side infrastructure is centered around `server_smoke.py`, which provides the `ServerThread` class for managing `uvicorn` instances programmatically. It includes factory functions to create different application flavors:
*   `fake_app`: Uses `FakeTrainingBackend` and `FakeInferenceBackend` for fast contract validation [scripts/server_smoke.py:157-177]().
*   `qwen_app`: Initializes `QwenSFTTrainingBackend` and `QwenTextInferenceBackend` for local single-GPU testing [scripts/server_smoke.py:180-200]().
*   `verl_app` & `verl_ppo_app`: Sets up the veRL-based backends for distributed RL testing.

For details on server lifecycle management and backend factory functions, see [Server-Side Smoke Scripts](#7.1).

### Client-Side Smoke Scripts and Scenarios

The client-side logic is decoupled from the server to ensure the `mint` SDK remains a clean, standalone dependency. `client_scenarios.py` defines the core test logic for different training regimes:
*   `run_fake_contract_smoke`: Verifies the basic lifecycle: model creation -> forward/backward -> optimizer step -> save/load state [scripts/client_scenarios.py:80-120]().
*   `run_qwen_grpo_smoke`: Tests the Group Relative Policy Optimization (GRPO) flow, including multi-sample reward processing [scripts/client_scenarios.py:167-202]().
*   `run_qwen_sft_smoke`: Validates Supervised Fine-Tuning with LoRA and sampling handoffs [scripts/client_scenarios.py:121-165]().

The directory also contains thin CLI wrappers like `client_qwen_ppo_smoke.py` which provide a standard interface for external callers [scripts/client_qwen_ppo_smoke.py:8-23]().

For details on SDK usage patterns and data building helpers, see [Client-Side Smoke Scripts and Scenarios](#7.2).

---

### Data Building and Contracts

Smoke tests utilize helper functions to construct the complex `types.Datum` objects required by the API. This ensures that the JSON payloads sent by the client correctly match the expected `schemas.py` on the server.

| Helper Function | Purpose | Key Fields |
| :--- | :--- | :--- |
| `tiny_sft_datum` | Minimal SFT input | `target_tokens`, `loss_mask` [scripts/client_scenarios.py:21-29]() |
| `_rl_datum` | PPO/GRPO experience | `reward`, `advantages`, `old_logprobs` [scripts/client_scenarios.py:31-56]() |
| `_dpo_datum` | Preference pair input | `pair_id`, `role`, `reference_logprobs` [scripts/client_scenarios.py:59-77]() |

#### Model Input to Token Mapping
This diagram shows how natural language concepts (tokens/inputs) are mapped to code entities used in the smoke scripts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["'The prompt text'"]
        Target["'The expected output'"]
    end

    subgraph "Code Entity Space"
        MI["types.ModelInput"]
        ETC["types.EncodedTextChunk"]
        TD["types.TensorData"]
        DT["types.Datum"]
    end

    Prompt --> ETC
    ETC --> MI
    Target --> TD
    MI --> DT
    TD --> DT
```
Sources: [scripts/client_scenarios.py:13-19](), [scripts/client_scenarios.py:21-29]()

### Related Pages
- [Server-Side Smoke Scripts](#7.1) — Detailed documentation of `server_smoke.py` and backend factories.
- [Client-Side Smoke Scripts and Scenarios](#7.2) — Detailed documentation of `client_scenarios.py` and the MinT SDK surface.

---

# Page: Server-Side Smoke Scripts

# Server-Side Smoke Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data/qwen_sft_tiny.jsonl](scripts/data/qwen_sft_tiny.jsonl)
- [scripts/server_smoke.py](scripts/server_smoke.py)
- [scripts/smoke_fake_backend.py](scripts/smoke_fake_backend.py)
- [scripts/smoke_qwen_dpo.py](scripts/smoke_qwen_dpo.py)
- [scripts/smoke_qwen_grpo.py](scripts/smoke_qwen_grpo.py)
- [scripts/smoke_qwen_ppo.py](scripts/smoke_qwen_ppo.py)
- [scripts/smoke_qwen_sft.py](scripts/smoke_qwen_sft.py)
- [scripts/smoke_verl_grpo.py](scripts/smoke_verl_grpo.py)
- [scripts/smoke_verl_ppo.py](scripts/smoke_verl_ppo.py)
- [scripts/smoke_verl_ppo_job.py](scripts/smoke_verl_ppo_job.py)
- [scripts/smoke_verl_ppo_job_20step.py](scripts/smoke_verl_ppo_job_20step.py)
- [scripts/smoke_verl_sft.py](scripts/smoke_verl_sft.py)

</details>



The `verl-mint` project utilizes a two-tier testing strategy for end-to-end verification. Server-side smoke scripts (prefixed with `smoke_`) are responsible for spinning up a local FastAPI instance, configuring specific backends (Fake, Qwen, or veRL), and then invoking client-side scenarios to validate the full stack.

### Server Lifecycle Management

The core of the smoke testing infrastructure is defined in `scripts/server_smoke.py`. It provides the threading and networking utilities required to run a server and client in the same process space or environment.

#### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ServerThread` | A `threading.Thread` subclass that wraps a `uvicorn.Server` to run the FastAPI app asynchronously. | [scripts/server_smoke.py:37-48]() |
| `find_free_port` | Uses `socket.bind` on port 0 to find an available port on the host. | [scripts/server_smoke.py:50-53]() |
| `wait_for_port` | Polls a TCP port with a timeout to ensure the server is ready before starting client scenarios. | [scripts/server_smoke.py:56-64]() |

#### Fake Backends for Protocol Testing
To test the `MintService` and `BackendRouter` without requiring GPUs or heavy dependencies, `server_smoke.py` defines "Fake" implementations:
*   **`FakeInferenceBackend`**: Implements `generate` by simply upper-casing the prompt. [scripts/server_smoke.py:67-69]()
*   **`FakeTrainingBackend`**: Tracks a mock `step` counter and simulates checkpointing by writing dummy text files. [scripts/server_smoke.py:82-154]()

### Application Factory Functions

The scripts use factory functions to assemble the `MintService` with specific backend configurations before passing them to `create_app`.

| Factory | Backend Configuration | Source |
| :--- | :--- | :--- |
| `fake_app` | Registers `FakeInferenceBackend` and `FakeTrainingBackend`. | [scripts/server_smoke.py:157-177]() |
| `qwen_app` | Registers `QwenTextInferenceBackend` and `QwenSFTTrainingBackend`. | [scripts/server_smoke.py:180-202]() |
| `verl_app` | Registers `VerlInferenceBackend` and `VerlTrainingBackend` (Ray-based). | [scripts/server_smoke.py:205-231]() |
| `verl_ppo_app` | Specifically configures `VerlPPOJobRunner` for full PPO job orchestration. | [scripts/server_smoke.py:234-258]() |

**Sources:** [scripts/server_smoke.py:1-258]()

### Smoke Test Execution Flow

Each `smoke_*.py` script follows a standard execution pattern:
1.  Parse CLI arguments (host, port, storage root).
2.  Initialize the FastAPI `app` using a factory.
3.  Start the `ServerThread`.
4.  Wait for the port to become active.
5.  Execute a scenario from `client_scenarios.py`.
6.  Shut down the server and clean up.

#### Data Flow: Server-Side Smoke Setup
This diagram shows how the smoke script bridges the FastAPI application to the underlying backends.

Title: Smoke Script Initialization Flow
```mermaid
graph TD
    subgraph "Script Space"
        S["smoke_verl_ppo.py"] -- "1. find_free_port()" --> P["Free Port"]
        S -- "2. verl_app()" --> FACT["Factory"]
    end

    subgraph "Entity Space"
        FACT -- "registers" --> VTB["VerlTrainingBackend"]
        FACT -- "registers" --> VIB["VerlInferenceBackend"]
        FACT -- "creates" --> MS["MintService"]
        MS -- "wraps" --> APP["FastAPI App"]
    end

    subgraph "Runtime Space"
        S -- "3. ServerThread(APP)" --> ST["Uvicorn Server"]
        ST -- "4. wait_for_port()" --> READY["Server Ready"]
        READY -- "5. run_qwen_ppo_smoke()" --> SDK["MinT SDK Client"]
    end
```
**Sources:** [scripts/smoke_verl_ppo.py:13-42](), [scripts/server_smoke.py:37-48](), [scripts/server_smoke.py:205-231]()

### End-to-End Scenarios

#### Fake Backend Smoke
*   **File:** `scripts/smoke_fake_backend.py`
*   **Purpose:** Validates the `contracts.py` logic and basic HTTP plumbing.
*   **Action:** Calls `run_fake_contract_smoke`. [scripts/smoke_fake_backend.py:30-30]()

#### Qwen Local Backends (Single GPU/CPU)
These scripts test the `QwenSFTTrainingBackend` which uses `transformers` and `peft` directly.
*   **`smoke_qwen_sft.py`**: Validates standard SFT. [scripts/smoke_qwen_sft.py:31-31]()
*   **`smoke_qwen_ppo.py`**: Validates PPO logic using the local Qwen backend. [scripts/smoke_qwen_ppo.py:29-33]()
*   **`smoke_qwen_grpo.py`**: Validates GRPO advantage normalization and training. [scripts/smoke_qwen_grpo.py:29-33]()
*   **`smoke_qwen_dpo.py`**: Validates DPO loss computation. [scripts/smoke_qwen_dpo.py:30-35]()

#### veRL Ray Backends (Distributed)
These scripts test the `VerlTrainingBackend` and `VerlInferenceBackend` which delegate to Ray.
*   **`smoke_verl_sft.py`**: Tests Ray-based SFT. [scripts/smoke_verl_sft.py:34-38]()
*   **`smoke_verl_ppo.py`**: Tests Ray-based PPO collection and training. [scripts/smoke_verl_ppo.py:34-39]()
*   **`smoke_verl_grpo.py`**: Tests Ray-based GRPO. [scripts/smoke_verl_grpo.py:34-39]()

#### veRL PPO Job Runner
The `VerlPPOJobRunner` is a specialized backend that manages the entire veRL PPO lifecycle (Actor, Critic, Rollout, Reference) via Hydra configurations.
*   **`smoke_verl_ppo_job.py`**: Runs a single-step PPO job. It heavily overrides veRL's Hydra config to fit into a smoke test environment (e.g., disabling validation, setting small batch sizes). [scripts/smoke_verl_ppo_job.py:20-73]()
*   **`smoke_verl_ppo_job_20step.py`**: Similar to the above, but executes 20 steps to verify stability and checkpointing over time. [scripts/smoke_verl_ppo_job_20step.py:92-92]()

### Component Association

This diagram maps the smoke script CLI arguments and functions to the specific classes they instantiate.

Title: Smoke Script to Code Entity Mapping
```mermaid
graph LR
    subgraph "CLI / Script Logic"
        VPA["verl_ppo_app()"]
        VO["_overrides()"]
        MAIN["main()"]
    end

    subgraph "Code Entities"
        VPA -- "instantiates" --> VPJ["VerlPPOJobRunner"]
        VPJ -- "uses" --> LSR["LocalStorageRepo"]
        VO -- "configures" --> HYD["Hydra / OmegaConf"]
        MAIN -- "calls" --> RVP["run_verl_ppo_job_smoke"]
    end

    subgraph "Backend Config"
        HYD -- "defines" --> AC["Actor Model"]
        HYD -- "defines" --> CR["Critic Model"]
        HYD -- "defines" --> RO["Rollout (vLLM)"]
    end
```
**Sources:** [scripts/smoke_verl_ppo_job.py:20-146](), [scripts/server_smoke.py:234-258]()

### Summary of Override Logic
In `smoke_verl_ppo_job.py`, the `_overrides` function is critical for making heavy veRL workloads runnable in a test environment. Key overrides include:
*   `actor_rollout_ref.model.lora_rank`: Enables LoRA to reduce memory. [scripts/smoke_verl_ppo_job.py:38-38]()
*   `trainer.n_gpus_per_node`: Constrains the job to the available hardware. [scripts/smoke_verl_ppo_job.py:65-65]()
*   `data.filter_overlong_prompts`: Ensures stability with small models. [scripts/smoke_verl_ppo_job.py:33-33]()
*   `actor_rollout_ref.actor.fsdp_config.param_offload`: Enables CPU offloading for parameter/optimizer states. [scripts/smoke_verl_ppo_job.py:46-47]()

**Sources:** [scripts/smoke_verl_ppo_job.py:20-73]()

---

# Page: Client-Side Smoke Scripts and Scenarios

# Client-Side Smoke Scripts and Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/client_fake_backend_smoke.py](scripts/client_fake_backend_smoke.py)
- [scripts/client_qwen_dpo_smoke.py](scripts/client_qwen_dpo_smoke.py)
- [scripts/client_qwen_grpo_smoke.py](scripts/client_qwen_grpo_smoke.py)
- [scripts/client_qwen_ppo_smoke.py](scripts/client_qwen_ppo_smoke.py)
- [scripts/client_qwen_sft_smoke.py](scripts/client_qwen_sft_smoke.py)
- [scripts/client_scenarios.py](scripts/client_scenarios.py)
- [scripts/client_verl_grpo_smoke.py](scripts/client_verl_grpo_smoke.py)
- [scripts/client_verl_ppo_job_smoke.py](scripts/client_verl_ppo_job_smoke.py)
- [scripts/client_verl_ppo_smoke.py](scripts/client_verl_ppo_smoke.py)
- [scripts/client_verl_sft_smoke.py](scripts/client_verl_sft_smoke.py)

</details>



This page documents the client-side infrastructure used to validate the MinT service. While server-side smoke tests (see Section 7.1) focus on spinning up the service environment, the client-side scripts utilize the `mint.ServiceClient` SDK to execute end-to-end training and inference workflows against a running MinT instance.

## Overview of Client-Side Validation

The client-side validation logic is partitioned into two layers:
1.  **Scenario Logic (`client_scenarios.py`)**: Reusable functions that define complex workflows (e.g., SFT, PPO, GRPO, DPO). These functions handle data preparation using helper builders and interact with the `ServiceClient`.
2.  **CLI Wrappers**: Thin entry point scripts that parse arguments and invoke specific scenarios.

### Import Boundary Rules
The client-side scripts are subject to strict import boundaries enforced by `test_import_boundaries.py`. They are only permitted to import from the `mint` top-level package and `mint.types`. They must not import from internal service modules like `mint.server`, `mint.backends`, or `mint.router`. This ensures that the SDK remains decoupled from the server implementation.

---

## Scenario Logic Implementation

The file `scripts/client_scenarios.py` contains the core logic for all smoke tests. It defines how data is structured for different training objectives and how the `TrainingClient` and `InferenceClient` are used.

### Data Builders
The following helper functions construct `types.Datum` objects with the specific `loss_fn_inputs` required by the backends:

| Function | Purpose | Key Loss Inputs |
| :--- | :--- | :--- |
| `tiny_sft_datum` | SFT validation | `target_tokens`, `loss_mask` |
| `_rl_datum` | PPO/GRPO validation | `reward`, `sample_id`, `reference_logprobs`, `old_logprobs`, `advantages` |
| `_dpo_datum` | DPO validation | `pair_id`, `role`, `prompt_tokens`, `completion_tokens`, `reference_logprobs` |

[scripts/client_scenarios.py:21-78]()

### Scenario: run_fake_contract_smoke
This scenario validates the fundamental SDK contract against the `FakeTrainingBackend`. It tests the full lifecycle: model creation, forward-backward, optimizer steps, checkpointing, and handoff to a sampling client.

[scripts/client_scenarios.py:80-119]()

### Scenario: run_qwen_grpo_smoke
This scenario executes a GRPO (Group Relative Policy Optimization) step. It creates a LoRA training client, prepares RL data with rewards and sample IDs, and executes a `forward_backward` with `loss_fn="grpo"`.

[scripts/client_scenarios.py:167-202]()

### Scenario: run_verl_ppo_job_smoke
Unlike the interactive training scenarios, this script validates the high-level PPO job runner. It utilizes `svc.create_ppo_job_runner` to submit a configuration that the `VerlPPOJobRunner` executes as a monolithic task.

[scripts/client_scenarios.py:253-277]()

**Sources:**
- [scripts/client_scenarios.py:9-19]()
- [scripts/client_scenarios.py:21-78]()
- [scripts/client_scenarios.py:80-119]()
- [scripts/client_scenarios.py:167-202]()
- [scripts/client_scenarios.py:253-277]()

---

## CLI Entry Points

The `scripts/` directory contains multiple CLI wrappers. These scripts follow a standard pattern: they parse a `--base-url` (pointing to the FastAPI server) and optional model parameters, then call the corresponding scenario in `client_scenarios.py`.

### Qwen Backend Wrappers
These scripts target the local `QwenSFTTrainingBackend`.
*   `client_qwen_sft_smoke.py`: Runs `run_qwen_sft_smoke`. [scripts/client_qwen_sft_smoke.py:8-18]()
*   `client_qwen_ppo_smoke.py`: Runs `run_qwen_ppo_smoke`. [scripts/client_qwen_ppo_smoke.py:8-23]()
*   `client_qwen_grpo_smoke.py`: Runs `run_qwen_grpo_smoke`. [scripts/client_qwen_grpo_smoke.py:8-23]()
*   `client_qwen_dpo_smoke.py`: Runs `run_qwen_dpo_smoke`. [scripts/client_qwen_dpo_smoke.py:8-25]()

### veRL Backend Wrappers
These scripts target the `VerlTrainingBackend`. Note that they often reuse the Qwen scenario logic but pass a different `smoke_label` to identify the backend in logs.
*   `client_verl_sft_smoke.py`: Reuses `run_qwen_sft_smoke` with `smoke_label="sdk-client-verl"`. [scripts/client_verl_sft_smoke.py:8-22]()
*   `client_verl_ppo_smoke.py`: Reuses `run_qwen_ppo_smoke` with `smoke_label="sdk-client-verl-ppo"`. [scripts/client_verl_ppo_smoke.py:8-25]()
*   `client_verl_grpo_smoke.py`: Reuses `run_qwen_grpo_smoke` with `smoke_label="sdk-client-verl-grpo"`. [scripts/client_verl_grpo_smoke.py:8-25]()
*   `client_verl_ppo_job_smoke.py`: Specifically invokes `run_verl_ppo_job_smoke`. [scripts/client_verl_ppo_job_smoke.py:8-23]()

**Sources:**
- [scripts/client_qwen_sft_smoke.py:1-18]()
- [scripts/client_qwen_ppo_smoke.py:1-23]()
- [scripts/client_verl_ppo_job_smoke.py:1-23]()
- [scripts/client_verl_sft_smoke.py:1-22]()

---

## Data Flow and SDK Pattern

The following diagram illustrates how a client script interacts with the MinT SDK to drive a training session.

### Client-SDK Interaction Flow
"This diagram maps the CLI scripts to the `ServiceClient` methods and the resulting `TrainingClient` operations."

```mermaid
graph TD
    subgraph "Client CLI Space"
        CLI["client_qwen_sft_smoke.py"]
        Scenario["run_qwen_sft_smoke"]
    end

    subgraph "MinT SDK Space (mint.ServiceClient)"
        SVC["ServiceClient"]
        TC["TrainingClient"]
        SC["SamplingClient"]
    end

    subgraph "Remote Service (FastAPI)"
        API["/v1/model/create"]
        TRAIN_API["/v1/training/forward_backward"]
    end

    CLI -->|calls| Scenario
    Scenario -->|instantiates| SVC
    Scenario -->|create_lora_training_client| SVC
    SVC -->|POST| API
    SVC -.->|returns| TC
    
    Scenario -->|forward_backward| TC
    TC -->|POST| TRAIN_API
    
    Scenario -->|save_weights_and_get_sampling_client| TC
    TC -.->|returns| SC
    
    Scenario -->|sample| SC
```

**Sources:**
- [scripts/client_scenarios.py:9-112]()
- [scripts/client_qwen_sft_smoke.py:14-14]()

---

## RL Datum Construction Detail

The RL data flow is critical for PPO and GRPO. The `_rl_datum` function bridges the gap between raw rewards and the structured tensors expected by the backends.

### RL Datum Mapping
"This diagram shows how `_rl_datum` transforms natural language concepts (Prompt/Completion) into the `types.Datum` structure used by `TrainingClient.forward_backward`."

```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Prompt Tokens"]
        C["Completion Tokens"]
        R["Reward Scalar"]
    end

    subgraph "Code Entity Space (types.Datum)"
        D["types.Datum"]
        MI["types.ModelInput"]
        LFI["loss_fn_inputs"]
    end

    subgraph "Tensor Mapping (_tensor)"
        T1["target_tokens (int64)"]
        T2["reward (float32)"]
        T3["advantages (float32)"]
    end

    P --> MI
    C --> T1
    R --> T2
    R --> T3
    
    MI --> D
    T1 --> LFI
    T2 --> LFI
    T3 --> LFI
    LFI --> D
```

**Sources:**
- [scripts/client_scenarios.py:31-56]()
- [scripts/client_scenarios.py:13-19]()

---

# Page: Contributing and Project Maintenance

# Contributing and Project Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [uv.lock](uv.lock)
- [uv.toml](uv.toml)

</details>



This page documents the guidelines, workflows, and project configurations required for maintaining and contributing to the `verl-mint` codebase. As an alpha-stage project, maintenance focuses on stable dependency management via `uv`, rigorous smoke testing for multi-backend compatibility, and clear versioning for the REST API and SDK integration.

## Development Workflow and Environment

The project uses `uv` for dependency management and environment isolation. This ensures that the `uv.lock` file remains stable across different developer environments [uv.toml:1-3]().

### Dependency Groups and Installation
The environment is partitioned into several logical groups to minimize the footprint for CPU-only development while supporting heavy GPU/Ray workloads.

| Group | Purpose | Installation Command |
|:---|:---|:---|
| **Core** | Minimal runtime for API and routing. | `uv sync` |
| **Dev** | Testing, linting, and build tools. | `uv sync --extra dev` [CONTRIBUTING.md:12-12]() |
| **Smoke** | Dependencies for local server/client smoke tests. | `uv run --extra smoke ...` [CONTRIBUTING.md:54-56]() |
| **SDK** | Remote client communication (MindLab Toolkit). | `uv pip install "git+https://github.com/MindLab-Research/mindlab-toolkit.git"` [CONTRIBUTING.md:33-34]() |

### Manual Dependency Overrides
Because `verl-mint` supports multiple backends (Qwen SFT, veRL, Fake), certain heavy dependencies like `torch` and `transformers` are often installed manually to target specific hardware (e.g., CPU for unit tests, GPU for production) [CONTRIBUTING.md:13-18]().

### Repository Configuration Entities
The following diagram maps the project configuration files to their roles in the build and development lifecycle.

**Project Configuration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Package Metadata"]
        B["Dependency Locking"]
        C["Build Inclusions"]
        D["Environment Isolation"]
    end

    subgraph "Code Entity Space"
        A --> PYP["pyproject.toml"]
        B --> UVL["uv.lock"]
        B --> UVT["uv.toml"]
        C --> MAN["MANIFEST.in"]
        D --> GIT[".gitignore"]
        D --> ENV[".env.example"]
    end

    PYP -- "Defines project.version" --> VER["Version Tracking"]
    UVL -- "Ensures reproducible installs" --> SYNC["uv sync"]
    MAN -- "Includes README/CHANGELOG" --> DIST["uv build"]
```
Sources: [uv.lock:1-17](), [uv.toml:1-3](), [MANIFEST.in:1-9](), [.gitignore:1-12](), [CONTRIBUTING.md:72-80]()

## Testing Standards

Contributors must validate changes across two tiers: CPU-safe unit tests and backend-specific smoke tests.

### 1. Unit Testing
Unit tests cover the `BackendRouter`, session management, and `MintService` logic using fake backends. These must be run before any PR submission [CONTRIBUTING.md:45-49]().
*   **Command**: `uv run --env-file /dev/null pytest -q` [CONTRIBUTING.md:48-48]()

### 2. Smoke Testing
Smoke tests are used for end-to-end validation of specific backends.
*   **Local Smoke**: Validates the server and backend logic in a single process (e.g., `smoke_fake_backend.py`) [CONTRIBUTING.md:54-56]().
*   **Client Smoke**: Validates the `mindlab-toolkit` SDK's ability to communicate with a running `verl-mint` server [CHANGELOG.md:13-15]().

### Test Execution Flow
```mermaid
graph LR
    subgraph "Local Development"
        PR["Pull Request"]
        UT["Unit Tests (CPU)"]
        ST["Smoke Scripts"]
    end

    subgraph "Backend Environments"
        FAKE["Fake Backend"]
        QWEN["Qwen SFT (GPU)"]
        VERL["veRL (Ray/GPU)"]
    end

    PR --> UT
    UT --> FAKE
    PR --> ST
    ST --> QWEN
    ST --> VERL
```
Sources: [CONTRIBUTING.md:43-58](), [CHANGELOG.md:13-15]()

## Release and Versioning

The project follows **PEP 440-compatible semantic versioning** during the `0.x` alpha series [CONTRIBUTING.md:74-75]().

### Versioning Rules
*   **Patch (`0.1.x`)**: Bug fixes and documentation updates [CONTRIBUTING.md:76-76]().
*   **Minor (`0.x.0`)**: New features or breaking API changes [CONTRIBUTING.md:77-77]().
*   **Tags**: Release tags use the `vX.Y.Z` format and must match the `project.version` in `pyproject.toml` [CONTRIBUTING.md:78-78]().

### Release Checklist for Maintainers
1.  **Sync**: Ensure the environment is clean using `uv sync --extra dev` [CONTRIBUTING.md:88-88]().
2.  **SDK Alignment**: Install the specific `mindlab-toolkit` reference required for the release [CONTRIBUTING.md:87-94]().
3.  **Verify**: Run the full unit test suite [CONTRIBUTING.md:95-95]().
4.  **Changelog**: Update `CHANGELOG.md` following the "Keep a Changelog" format [CHANGELOG.md:1-5](), [CONTRIBUTING.md:80-80]().
5.  **Build**: Execute `uv build` to generate distributable artifacts [CONTRIBUTING.md:96-96]().
6.  **Tag**: Create a GitHub Release and attach built artifacts [CONTRIBUTING.md:99-99]().

## Project Maintenance Files

| File | Description |
|:---|:---|
| `CHANGELOG.md` | Chronological record of all notable changes, including additions, changes, and sanitization of artifact paths [CHANGELOG.md:1-42](). |
| `MANIFEST.in` | Controls which non-Python files are included in the source distribution, such as `LICENSE`, `.env.example`, and JSONL data files [MANIFEST.in:1-9](). |
| `.gitignore` | Prevents local artifacts, virtual environments (`.venv/`), and local non-shared storage (`/local-nonshared-storage/`) from being committed [.gitignore:1-12](). |
| `CONTRIBUTING.md` | Detailed setup instructions, PR requirements, and release checklists [CONTRIBUTING.md:1-100](). |

Sources: [CHANGELOG.md:1-42](), [MANIFEST.in:1-9](), [.gitignore:1-12](), [CONTRIBUTING.md:1-100]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/verl_mint/__init__.py](src/verl_mint/__init__.py)
- [src/verl_mint/backends/qwen_sft.py](src/verl_mint/backends/qwen_sft.py)
- [src/verl_mint/backends/verl.py](src/verl_mint/backends/verl.py)
- [src/verl_mint/contracts.py](src/verl_mint/contracts.py)
- [src/verl_mint/future_store.py](src/verl_mint/future_store.py)
- [src/verl_mint/model_registry.py](src/verl_mint/model_registry.py)
- [src/verl_mint/router.py](src/verl_mint/router.py)
- [src/verl_mint/schemas.py](src/verl_mint/schemas.py)
- [src/verl_mint/storage.py](src/verl_mint/storage.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural components within `verl-mint`. It serves as a technical reference for engineers onboarding to the project, mapping high-level concepts to their specific implementations in the code.

## Core Architectural Concepts

### MintService
The central orchestration layer that implements the MinT training mental model. It is composed of four specialized sub-services that delegate complex operations to the `BackendRouter`.
*   **Implementation:** `src/verl_mint/service.py` [src/verl_mint/service.py:100-111]()
*   **Components:**
    *   `TrainingService`: Manages model lifecycle and gradient updates.
    *   `InferenceService`: Handles generation and logprob computation.
    *   `RolloutService`: Orchestrates experience collection for RL.
    *   `BackendRegistryService`: Manages the available compute backends.

### BackendRouter
A routing layer that decouples the service logic from specific execution engines (e.g., veRL, Qwen SFT). It maintains the mapping between `session_id` and the concrete `TrainingBackend` or `InferenceBackend` instance.
*   **Implementation:** `src/verl_mint/router.py` [src/verl_mint/router.py:86-90]()
*   **Key Responsibility:** Validating `batch_codec` compatibility and tracking `TrainState` across operations [src/verl_mint/router.py:173-178]().

### Session (Training vs. Rollout)
*   **Training Session:** Represents a model instance being optimized. It tracks `TrainState` (step count, optimizer state) and is tied to a specific `TrainingBackend`.
    *   **Record:** `TrainingSessionRecord` [src/verl_mint/router.py:41-51]()
*   **Rollout Session:** A logical grouping for collecting experience batches. It bridges an `InferenceBackend` (for sampling) and a `TrainingService` (for updates).
    *   **Record:** `RolloutSessionRecord` [src/verl_mint/router.py:54-61]()

---

## Mapping: Natural Language to Code Entities (Service Layer)

The following diagram bridges the high-level concepts of "Training" and "Inference" to the internal service and router entities.

### Service Flow Diagram
```mermaid
graph TD
    subgraph "API Layer (app.py)"
        A["FastAPI Endpoints"]
    end

    subgraph "Service Layer (service.py)"
        B["MintService"]
        C["TrainingService"]
        D["InferenceService"]
        E["RolloutService"]
    end

    subgraph "Routing Layer (router.py)"
        F["BackendRouter"]
        G["BackendRegistry"]
        H["TrainingSessionRecord"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    C & D & E --> F
    F --> G
    F -- "manages" --> H
```
**Sources:** [src/verl_mint/service.py:100-111](), [src/verl_mint/router.py:86-90](), [src/verl_mint/router.py:41-51]()

---

## Technical Domain Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Batch Codec** | The serialization format for data payloads (e.g., `torch`, `numpy`, `megatron`). Backends validate this to ensure they can parse the incoming tensors. | `src/verl_mint/contracts.py` [src/verl_mint/contracts.py:162-163]() |
| **TrainState** | A frozen record containing the current optimization `step` and any backend-specific `extras`. | `src/verl_mint/contracts.py` [src/verl_mint/contracts.py:114-119]() |
| **Future Store** | An in-memory mechanism (`InMemoryFutureStore`) that allows the FastAPI layer to handle long-running training tasks asynchronously via a `request_id`. | `src/verl_mint/future_store.py` [src/verl_mint/future_store.py:32-37]() |
| **LoRA Config** | Configuration for Low-Rank Adaptation, specifying `rank`, `alpha`, and target modules like `q_proj` or `v_proj`. | `src/verl_mint/schemas.py` [src/verl_mint/schemas.py:55-61]() |
| **DataProto** | The internal data format used by the veRL backend to move batches between Ray actors. | `src/verl_mint/backends/verl.py` [src/verl_mint/backends/verl.py:45-48]() |

---

## Mapping: Backend Implementation Space

This diagram shows how abstract backend interfaces are realized by concrete implementations like the veRL Ray-based runner or the local Qwen SFT runner.

### Backend Implementation Diagram
```mermaid
graph TD
    subgraph "Abstract Base (base.py)"
        Base["Backend"]
        TB["TrainingBackend"]
        IB["InferenceBackend"]
    end

    subgraph "veRL Implementation (verl.py)"
        VTB["VerlTrainingBackend"]
        VIB["VerlInferenceBackend"]
        VPR["VerlPPOJobRunner"]
    end

    subgraph "Qwen SFT Implementation (qwen_sft.py)"
        QTB["QwenSFTTrainingBackend"]
        QIB["QwenTextInferenceBackend"]
        TS["_TrainSession"]
    end

    TB -- "inherits" --> VTB
    TB -- "inherits" --> QTB
    IB -- "inherits" --> VIB
    IB -- "inherits" --> QIB
    VTB -- "uses" --> VPR
    QTB -- "manages" --> TS
```
**Sources:** [src/verl_mint/backends/base.py:5-15](), [src/verl_mint/backends/verl.py:13-30](), [src/verl_mint/backends/qwen_sft.py:191-201](), [src/verl_mint/backends/qwen_sft.py:226-236]()

---

## Storage & Artifacts

### URI Schemes
The `LocalStorageRepo` handles artifact persistence using specific URI prefixes:
*   `mint://`: Resolves relative to the `VERL_MINT_STORAGE_ROOT`.
*   `repo://`: A legacy alias for `mint://`.
*   `file://`: An absolute local filesystem path, validated to ensure it remains within the storage root boundaries.
*   **Implementation:** `src/verl_mint/storage.py` [src/verl_mint/storage.py:89-101]()

### Shared Storage
For multi-node Ray clusters, `verl-mint` requires that checkpoints be stored on a shared filesystem (e.g., NFS, Lustre). This is enforced via `require_shared_storage` and `require_shared_path` checks against the `VERL_MINT_SHARED_STORAGE_ROOTS` environment variable.
*   **Implementation:** `src/verl_mint/storage.py` [src/verl_mint/storage.py:63-76]()

---

## Model Registry Definitions

### ModelConfig
A dataclass defining the compute and parallelism requirements for a model.
*   **Parallelism Fields:** `train_tp` (Tensor Parallel), `train_pp` (Pipeline Parallel), `train_ep` (Expert Parallel for MoE), and `train_cp` (Context Parallel).
*   **Inference Fields:** `inference_tp`, `inference_dp` (Data Parallel).
*   **Implementation:** `src/verl_mint/model_registry.py` [src/verl_mint/model_registry.py:8-31]()

### Overrides
The registry supports runtime overrides via the `VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON` environment variable, allowing users to adjust parallelism without modifying the source code.
*   **Implementation:** `src/verl_mint/model_registry.py` [src/verl_mint/model_registry.py:138-155]()

---
**Sources:**
* `src/verl_mint/service.py`
* `src/verl_mint/router.py`
* `src/verl_mint/contracts.py`
* `src/verl_mint/schemas.py`
* `src/verl_mint/future_store.py`
* `src/verl_mint/storage.py`
* `src/verl_mint/model_registry.py`
* `src/verl_mint/backends/base.py`
* `src/verl_mint/backends/verl.py`
* `src/verl_mint/backends/qwen_sft.py`
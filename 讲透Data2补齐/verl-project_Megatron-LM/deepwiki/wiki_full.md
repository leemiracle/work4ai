# Page: Megatron Lite Overview

# Megatron Lite Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experimental/lite/README.md](experimental/lite/README.md)
- [experimental/lite/docs/runtime.md](experimental/lite/docs/runtime.md)
- [experimental/lite/examples/bench/README.md](experimental/lite/examples/bench/README.md)
- [experimental/lite/examples/bench/__init__.py](experimental/lite/examples/bench/__init__.py)
- [experimental/lite/examples/bench/scripts/run_qwen35_correctness_pair.sh](experimental/lite/examples/bench/scripts/run_qwen35_correctness_pair.sh)
- [experimental/lite/examples/bench/scripts/run_qwen35_pair.sh](experimental/lite/examples/bench/scripts/run_qwen35_pair.sh)
- [experimental/lite/megatron/lite/__init__.py](experimental/lite/megatron/lite/__init__.py)
- [experimental/lite/megatron/lite/runtime/__init__.py](experimental/lite/megatron/lite/runtime/__init__.py)
- [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py](experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py)
- [experimental/lite/megatron/lite/runtime/contracts/__init__.py](experimental/lite/megatron/lite/runtime/contracts/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/config.py](experimental/lite/megatron/lite/runtime/contracts/config.py)

</details>



Megatron Lite (`mlite`) is an experimental, agentic-native training runtime and model implementation layer for Megatron-LM. It is designed to provide high-performance training capabilities (speed-aligned with Megatron-Core) while maintaining a modular architecture that is easy for both humans and AI agents to navigate and modify.

The project serves as a prototype for **Agent Compose (`agent_compose`)**, with the long-term goal of merging validated features into the upstream NVIDIA Megatron-LM `dev` branch [README.md:3-9]().

### Relationship to Upstream and VERL
*   **Upstream Megatron-LM:** `mlite` tracks the `dev` branch of [Megatron-LM](https://github.com/NVIDIA/Megatron-LM/tree/dev) [README.md:13]().
*   **VERL Integration:** `mlite` provides the `MegatronLiteEngine` to VERL, enabling advanced features like MXFP4-QAT, DeepSeek-V4 support, and R3 router replay.
*   **Parity:** `mlite` achieves bitwise parity with Megatron-Core's distributed optimizer (`distopt`) path [experimental/lite/README.md:42-45]().

---

### Three-Layer Architecture

Megatron Lite is organized into three distinct layers to enforce separation of concerns and reviewable contracts [experimental/lite/README.md:37-39]().

| Layer | Description | Key Code Path |
| :--- | :--- | :--- |
| **Runtime** | Manages the training lifecycle, backend registration, and hardware orchestration. | `megatron.lite.runtime` |
| **Model** | Contains native model implementations (e.g., Qwen3.5, DeepSeek-V4) and weight protocols. | `megatron.lite.model` |
| **Primitive** | Reusable building blocks: parallel state, attention kernels, MoE dispatchers, and optimizers. | `megatron.lite.primitive` |

#### Architectural Data Flow
The following diagram illustrates how the `Runtime` uses `Model` implementations built from `Primitive` components.

**System Architecture Overview**
```mermaid
graph TD
    subgraph "Runtime Layer"
        A["create_runtime(RuntimeConfig)"] --> B["MegatronLiteRuntime"]
        B --> C["ModelHandle"]
    end

    subgraph "Model Layer"
        C --> D["ModelProtocol"]
        D --> E["Qwen3_5 / DeepSeek-V4"]
    end

    subgraph "Primitive Layer"
        E --> F["ParallelState"]
        E --> G["Attention / MoE Modules"]
        E --> H["Optimizers (FSDP2 / DistOpt)"]
    end

    [experimental/lite/megatron/lite/runtime/__init__.py:46-49]()
    [experimental/lite/megatron/lite/runtime/contracts/handle.py:1-22]()
```
**Sources:** [experimental/lite/README.md:57-68](), [experimental/lite/megatron/lite/runtime/__init__.py:46-49]()

---

### Runtime Backends

`mlite` supports multiple backends to facilitate performance benchmarking and parity validation [experimental/lite/examples/bench/README.md:3-10]().

*   **`mlite`**: The native Megatron Lite runtime.
*   **`mbridge`**: A reference backend backed by the legacy `mbridge` package, used for Megatron-Core `distopt` parity checks [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:79-82]().
*   **`bridge`**: The real Megatron-Bridge path, requiring the `megatron.bridge` package [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:1-20]().

**Backend Configuration Mapping**
```mermaid
graph LR
    subgraph "Configuration Space"
        RC["RuntimeConfig"] -- "backend='mlite'" --> MLC["MegatronLiteConfig"]
        RC -- "backend='mbridge'" --> BC["BridgeConfig"]
    end

    subgraph "Code Entity Space"
        MLC --> MLR["MegatronLiteRuntime"]
        BC --> MBR["MBridgeRuntime"]
        MLR --> MH["ModelHandle"]
        MBR --> MH
    end

    [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]()
    [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:79-82]()
```
**Sources:** [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86](), [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:79-82]()

---

### Navigation Guide

This wiki is structured to mirror the codebase hierarchy. For detailed technical specifications, refer to the child pages:

#### [Getting Started & Repository Layout](#1.1)
Covers environment setup, the `PYTHONPATH` requirements, and the directory structure spanning `megatron/`, `examples/`, and `skills/`.
*   **Key topics:** `megatron.lite` import boundary, porting rules.
*   **See also:** [experimental/lite/README.md:70-74]()

#### [Core Concepts & Terminology](#1.2)
Defines the technical vocabulary used across the project.
*   **Key topics:** 5D Parallelism (`tp`, `pp`, `cp`, `ep`, `etp`), `PackedBatch`, `ModelBundle`, and `ParallelState`.
*   **See also:** [experimental/lite/megatron/lite/runtime/contracts/config.py:22-35]()

---
**Sources:**
- [README.md:1-13]()
- [experimental/lite/README.md:1-139]()
- [experimental/lite/megatron/lite/runtime/__init__.py:1-83]()
- [experimental/lite/megatron/lite/runtime/contracts/config.py:1-88]()
- [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py:1-167]()

---

# Page: Getting Started & Repository Layout

# Getting Started & Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experimental/lite/docs/architecture.md](experimental/lite/docs/architecture.md)
- [experimental/lite/docs/models.md](experimental/lite/docs/models.md)
- [experimental/lite/docs/porting.md](experimental/lite/docs/porting.md)
- [experimental/lite/megatron/lite/primitive/modules/lora.py](experimental/lite/megatron/lite/primitive/modules/lora.py)
- [experimental/lite/skills/model-compose/qwen.md](experimental/lite/skills/model-compose/qwen.md)
- [experimental/lite/tests/README.md](experimental/lite/tests/README.md)
- [experimental/lite/tests/conftest.py](experimental/lite/tests/conftest.py)
- [experimental/lite/tests/unit/primitive/test_checkpoint_unit.py](experimental/lite/tests/unit/primitive/test_checkpoint_unit.py)
- [experimental/lite/tests/unit/primitive/test_ops_data_trainstep_unit.py](experimental/lite/tests/unit/primitive/test_ops_data_trainstep_unit.py)

</details>



This page provides the technical foundation for working with the Megatron Lite (`mlite`) codebase. It covers environment configuration, the three-layer architecture, naming conventions, and the validation infrastructure.

## Environment Setup & Import Boundary

Megatron Lite is currently organized as an experimental package within the Megatron-LM tree. To ensure that internal imports function correctly and that the package is accessible to external tools like VERL, the `PYTHONPATH` must be configured to point to the experimental root [experimental/lite/docs/porting.md:3-5]().

### PYTHONPATH Configuration
The source root for local use is `experimental/lite`. Adding this directory to your environment exposes the package as `megatron.lite` [experimental/lite/docs/architecture.md:17-19]().

```bash
# From the Megatron-LM repository root
export PYTHONPATH=$PWD/experimental/lite:$PYTHONPATH
```

### Naming Conventions
To maintain consistency during the transition to the upstream **Agent Compose** project, the following naming rules are enforced [experimental/lite/docs/porting.md:7-14]():
*   **Component Name**: `Megatron Lite` (docs/comments).
*   **Import Path**: `megatron.lite`.
*   **Runtime Backend Key**: `mlite`.
*   **Model Implementation Key**: `lite`.

## Repository Structure

The codebase is organized into a three-layer architecture designed to decouple lifecycle management from specific model architectures and low-level primitives [experimental/lite/docs/architecture.md:3-9]().

| Directory | Layer | Responsibility |
| :--- | :--- | :--- |
| `megatron/lite/runtime/` | **Runtime** | Lifecycle, distributed init, microbatch orchestration, and offload hooks [experimental/lite/docs/architecture.md:23-30](). |
| `megatron/lite/model/` | **Model** | Model registry, protocol definitions, and implementation-specific build/load logic [experimental/lite/docs/architecture.md:32-39](). |
| `megatron/lite/primitive/` | **Primitive** | Reusable building blocks: ParallelState, MoE dispatchers, FSDP2, and checkpoint I/O [experimental/lite/docs/architecture.md:8-9](). |
| `examples/` | Examples | Benchmark tools (`bench/`) and VERL integration launchers [experimental/lite/docs/porting.md:25](). |
| `tests/` | Testing | Unit and smoke tests, hardware-aware test harness [experimental/lite/tests/README.md:88-91](). |
| `skills/` | Skills | State-machine definitions for model composition (e.g., Qwen Compose) [experimental/lite/skills/model-compose/qwen.md:8-16](). |

### Code Entity Mapping: Architecture Layers
The following diagram illustrates how high-level system responsibilities map to specific code entities within the directory structure.

"System Architecture to Code Entity Map"
```mermaid
graph TD
    subgraph "Runtime Layer (Lifecycle)"
        R1["MegatronLiteRuntime"]
        R2["forward_backward"]
    end

    subgraph "Model Layer (Protocols)"
        M1["ModelProtocol"]
        M2["registry.py"]
        M3["ModelBundle"]
    end

    subgraph "Primitive Layer (Building Blocks)"
        P1["ParallelState"]
        P2["FSDP2/DistOpt"]
        P3["MoE Dispatcher"]
    end

    R1 -->|loads| M2
    M2 -->|returns| M1
    M1 -->|uses| P1
    M1 -->|uses| P3
    R2 -->|executes| M3
```
Sources: [experimental/lite/docs/architecture.md:3-9](), [experimental/lite/docs/models.md:5-10]().

## Model Registration & Protocol

The `runtime` does not contain architecture-specific logic. Instead, it interacts with models via a **Model Protocol** [experimental/lite/docs/architecture.md:11-13]().

### Required Protocol Symbols
Every model implementation under `megatron.lite.model` must expose these symbols [experimental/lite/docs/models.md:6-10]():
1.  `ImplConfig`: A dataclass for model-specific hyperparameters.
2.  `build_model_config()`: Returns a typed configuration object.
3.  `build_model()`: Returns a `ModelBundle` containing the model chunks and optimizer.

### Adding a New Model
New models are registered in `megatron.lite.model.registry` [experimental/lite/docs/models.md:41-54]():
```python
# megatron/lite/model/registry.py
register_model(
    "my_model",
    package="megatron.lite.model.my_model",
    hf_model_types=["my_model"],
    impls={
        "lite": "megatron.lite.model.my_model.lite.protocol",
    },
)
```

## Testing Infrastructure

The test suite is managed by a hardware-aware harness located in `experimental/lite/tests/run_tests.sh` [experimental/lite/tests/README.md:6-7]().

### Test Discovery and Markers
Tests are organized into `unit/` (focused validation) and `smoke/` (broad integration) [experimental/lite/tests/README.md:88-89](). Execution is controlled by `pytest` markers [experimental/lite/tests/README.md:99-104]():
*   `@pytest.mark.gpus(count)`: Requests a specific number of GPUs (defaults to Hopper/SM90) [experimental/lite/tests/README.md:106]().
*   `min_architecture="blackwell"`: Declares a Blackwell/SM100 requirement [experimental/lite/tests/README.md:107-108]().
*   `@pytest.mark.optional`: Excludes the test from the default no-argument workflow [experimental/lite/tests/README.md:116]().

### Hardware Profiles
The harness automatically detects the visible hardware and filters tests accordingly [experimental/lite/tests/README.md:71-75]():
*   **8x SM90 (H100)**: Runs CPU tests and Hopper-compatible tests.
*   **4x SM100 (GB200)**: Runs Blackwell-compatible tests.

### Test Execution Logic
The following diagram describes the data flow from the `run_tests.sh` entry point to the `Marker` validation in the harness.

"Test Execution and Hardware Discovery Flow"
```mermaid
flowchart LR
    Start["run_tests.sh"] --> Discovery["pytest Discovery"]
    Discovery -->|Collects| Items["pytest.Item"]
    Items --> Markers["markers.py: execution_for_item"]
    
    subgraph Harness ["_test_harness/runner.py"]
        CheckArch["Check min_architecture"]
        CheckGPU["Check GPU count"]
    end
    
    Markers --> CheckArch
    CheckArch -->|Valid| CheckGPU
    CheckGPU -->|Sufficient| Run["Execute Test Process"]
    CheckGPU -->|Insufficient| Skip["Report NOT_RUN/Skip"]
```
Sources: [experimental/lite/tests/README.md:93-113](), [experimental/lite/tests/conftest.py:26-37]().

## Development Container

Validation should be performed inside the standard Megatron-LM development container [experimental/lite/tests/README.md:29-31]().

1.  **Build**: Use the `main` target with the repository-level `Dockerfile.ci.dev` [experimental/lite/tests/README.md:35-42]().
2.  **Run**: Mount the checkout to `/workspace/Megatron-LM` to ensure the current source is used [experimental/lite/tests/README.md:49-57]().

Sources:
* [README.md:1-13]()
* [experimental/lite/docs/architecture.md:1-44]()
* [experimental/lite/docs/models.md:1-58]()
* [experimental/lite/docs/porting.md:1-43]()
* [experimental/lite/tests/README.md:1-154]()
* [experimental/lite/tests/conftest.py:1-115]()
* [experimental/lite/skills/model-compose/qwen.md:1-37]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/bench/__init__.py](experimental/lite/examples/bench/__init__.py)
- [experimental/lite/megatron/lite/__init__.py](experimental/lite/megatron/lite/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/moe.py](experimental/lite/megatron/lite/primitive/modules/moe.py)
- [experimental/lite/megatron/lite/primitive/modules/mrope.py](experimental/lite/megatron/lite/primitive/modules/mrope.py)
- [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py](experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py)
- [experimental/lite/megatron/lite/primitive/parallel/state.py](experimental/lite/megatron/lite/primitive/parallel/state.py)
- [experimental/lite/megatron/lite/primitive/parallel/thd.py](experimental/lite/megatron/lite/primitive/parallel/thd.py)
- [experimental/lite/megatron/lite/runtime/__init__.py](experimental/lite/megatron/lite/runtime/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/__init__.py](experimental/lite/megatron/lite/runtime/contracts/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/config.py](experimental/lite/megatron/lite/runtime/contracts/config.py)

</details>



This page defines the fundamental architectural concepts and technical terminology used within the Megatron Lite (`mlite`) codebase. It covers the parallelism strategy, data layouts, and the core interfaces that bridge the runtime and model layers.

## 5D Parallelism

Megatron Lite implements a "5D" parallelism strategy to scale large models. This extends the standard 3D parallelism (TP/PP/DP) with specialized dimensions for sequence length and Mixture-of-Experts (MoE) scaling.

| Dimension | Abbreviation | Description |
| :--- | :--- | :--- |
| **Tensor Parallel** | `tp` | Splits individual layers (e.g., Row/Column linear) across multiple GPUs [experimental/lite/megatron/lite/primitive/parallel/state.py:111-117](). |
| **Pipeline Parallel** | `pp` | Splits the model's layers across stages. Stages communicate via P2P [experimental/lite/megatron/lite/primitive/parallel/state.py:128-140](). |
| **Data Parallel** | `dp` | Replicates the model and shards data/gradients [experimental/lite/megatron/lite/primitive/parallel/state.py:142-148](). |
| **Context Parallel** | `cp` | Splits the sequence dimension for long-context training, often using a zigzag layout [experimental/lite/megatron/lite/primitive/parallel/state.py:119-126](). |
| **Expert Parallel** | `ep` | Shards MoE experts across GPUs. Combined with `etp` (Expert Tensor Parallel) for 2D expert sharding [experimental/lite/megatron/lite/primitive/parallel/state.py:157-172](). |

### Expert Tensor Parallel (ETP)
Expert Tensor Parallelism (`etp`) allows for sharding experts even further when `ep` alone is insufficient or when large expert layers require TP-style splitting [experimental/lite/megatron/lite/primitive/parallel/state.py:69-72](). The total expert world size is defined as `ETP * EP * PP * expert_DP` [experimental/lite/megatron/lite/primitive/parallel/state.py:62-63]().

**Sources:** [experimental/lite/megatron/lite/primitive/parallel/state.py:57-195]()

---

## ParallelState & Initialization

The `ParallelState` class is the central authority for process groups. It is initialized via `init_parallel`, which uses dual rank decomposition to handle dense and expert layers separately.

### Parallel Hierarchy
The system manages two distinct decomposition paths:
1.  **Dense Layers:** `World = TP × CP × PP × DP` [experimental/lite/megatron/lite/primitive/parallel/state.py:61-61]().
2.  **Expert Layers:** `World = ETP × EP × PP × expert_DP` [experimental/lite/megatron/lite/primitive/parallel/state.py:62-62]().

**Entity Mapping: Parallel State to Code**
```mermaid
graph TD
    subgraph "ParallelState [state.py]"
        PS["ParallelState Class"]
        PS --> TP["tp_group"]
        PS --> CP["cp_group"]
        PS --> PP["pp_group"]
        PS --> EP["ep_group"]
        PS --> ETP["etp_group"]
    end

    subgraph "Initialization Logic [state.py]"
        IP["init_parallel(config)"]
        IP --> DRD["Dual Rank Decomposition"]
        DRD --> D_MAP["_d(tp, cp, dp, pp)"]
        DRD --> E_MAP["_e(etp, ep, edp, pp)"]
    end

    D_MAP -.->|"Dense Path"| TP
    E_MAP -.->|"Expert Path"| EP
```
**Sources:** [experimental/lite/megatron/lite/primitive/parallel/state.py:13-55](), [experimental/lite/megatron/lite/primitive/parallel/state.py:57-109]()

---

## Data Layouts & Packing

Megatron Lite focuses on efficient handling of variable-length sequences through packing, avoiding wasted computation on padding tokens.

### THD Layout
The **THD** (Total-Length, Heads, Dimension) layout represents a jagged batch as a single flattened tensor.
*   **T**: Total number of tokens in the batch (sum of all sequence lengths).
*   **H**: Number of attention heads.
*   **D**: Hidden dimension per head.

### PackedBatch & PackedTHDBatch
*   `PackedBatch`: A container for training data where multiple sequences are concatenated into a single sequence [experimental/lite/megatron/lite/runtime/contracts/data.py]().
*   `PackedTHDBatch`: A specialized dataclass that includes `cu_seqlens` (cumulative sequence lengths) and `PackedSeqParams` to guide kernels like FlashAttention or specialized CP slicing [experimental/lite/megatron/lite/primitive/parallel/thd.py:16-31]().

### Context Parallel (CP) Zigzag Slicing
When `CP > 1`, packed sequences are sliced into "zigzag" shards. The function `split_packed_to_cp_local` handles sharding the THD tensor, while `reconstruct_packed_from_cp_parts` performs the inverse for global operations [experimental/lite/megatron/lite/primitive/parallel/thd.py:132-147]().

**Sources:** [experimental/lite/megatron/lite/primitive/parallel/thd.py:1-147]()

---

## Model Interface & Lifecycle

The relationship between the runtime and the model is governed by several key protocols and configuration objects.

### ModelProtocol & ImplConfig
Every model implementation (e.g., Qwen, DeepSeek) must adhere to a contract:
1.  **Config Building**: `build_model_config` creates the architecture-specific config.
2.  **Model Building**: `build_model` returns a `ModelBundle` [experimental/lite/megatron/lite/runtime/contracts/handle.py]().
3.  **Weight I/O**: Functions like `load_hf_weights` and `export_hf_weights` for interoperability with the HuggingFace ecosystem.

### ModelBundle
The result of `build_model`. It typically contains:
*   The `nn.Module` (or a list of chunks for PP).
*   The `ParallelState` used for the model.
*   The model-specific configuration.

### ImplConfig
A backend-agnostic configuration dictionary or dataclass that defines the model's structural parameters (layers, heads, hidden size) before they are instantiated into a specific framework's module.

**Sources:** [experimental/lite/megatron/lite/runtime/contracts/handle.py](), [experimental/lite/megatron/lite/runtime/contracts/config.py:21-35]()

---

## Runtime Backend Keys

Megatron Lite supports multiple execution backends, selectable via the `backend` key in `RuntimeConfig` [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]().

| Key | Backend Name | Description |
| :--- | :--- | :--- |
| `mlite` | **Megatron Lite** | The native runtime. Optimized for efficiency, supports dynamic CP, and uses a simplified 1F1B/VPP schedule [experimental/lite/megatron/lite/runtime/backends/mlite/config.py](). |
| `bridge` | **Megatron Bridge** | A compatibility layer that wraps standard Megatron-LM or Megatron-Core, used for parity validation [experimental/lite/megatron/lite/runtime/backends/bridge/config.py](). |
| `mbridge` | **MBridge** | A variant of the bridge backend specifically tuned for performance benchmarking against reference implementations. |
| `lite` | **Lite (Legacy)** | Refers to internal legacy paths or aliases for the `mlite` backend. |

**Entity Mapping: Configuration to Runtime**
```mermaid
graph LR
    subgraph "User Configuration"
        RC["RuntimeConfig"]
        RC -->|"backend='mlite'"| MLC["MegatronLiteConfig"]
        RC -->|"backend='bridge'"| BC["BridgeConfig"]
    end

    subgraph "Runtime Factory [runtime/__init__.py]"
        CR["create_runtime(cfg)"]
        REG["RUNTIME_REGISTRY"]
    end

    subgraph "Backends"
        MLR["MegatronLiteRuntime"]
        BR["BridgeRuntime"]
    end

    RC --> CR
    CR --> REG
    REG -->|"mlite path"| MLR
    REG -->|"bridge path"| BR
```
**Sources:** [experimental/lite/megatron/lite/runtime/__init__.py:25-50](), [experimental/lite/megatron/lite/runtime/contracts/config.py:73-88]()

---

## Optimizer & Training Concepts

### DistOpt (Distributed Optimizer)
Megatron Lite integrates with the Megatron-Core `DistributedOptimizer`. This shards optimizer states across the DP/CP domain to reduce memory pressure. The helper `build_dist_opt_stack` handles the wrapping of model chunks into `DistributedDataParallel` (DDP) and initializing the optimizer [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:107-125]().

### Aux Loss Scaling
For MoE models, auxiliary load-balancing losses must be scaled correctly across micro-batches. The `MoEAuxLossAutoScaler` is a `torch.autograd.Function` that applies a `main_loss_backward_scale` (typically `1/num_microbatches`) during the backward pass to ensure gradient consistency [experimental/lite/megatron/lite/primitive/modules/moe.py:23-46]().

**Sources:** [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:107-173](), [experimental/lite/megatron/lite/primitive/modules/moe.py:23-48]()

---

# Page: Runtime Architecture

# Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/bench/__init__.py](experimental/lite/examples/bench/__init__.py)
- [experimental/lite/megatron/lite/__init__.py](experimental/lite/megatron/lite/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/router.py](experimental/lite/megatron/lite/primitive/modules/router.py)
- [experimental/lite/megatron/lite/runtime/__init__.py](experimental/lite/megatron/lite/runtime/__init__.py)
- [experimental/lite/megatron/lite/runtime/backends/__init__.py](experimental/lite/megatron/lite/runtime/backends/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/__init__.py](experimental/lite/megatron/lite/runtime/contracts/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/config.py](experimental/lite/megatron/lite/runtime/contracts/config.py)
- [experimental/lite/megatron/lite/runtime/megatron_utils.py](experimental/lite/megatron/lite/runtime/megatron_utils.py)

</details>



The **Runtime Architecture** provides a unified execution layer that abstracts the complexities of distributed training, model lifecycle management, and hardware orchestration. By decoupling the training loop logic from specific model implementations, it allows the same training script to run across different backends (e.g., Megatron Lite, Megatron-Core, or reference bridges) with minimal changes.

## Runtime Tiers and Interface

All runtime implementations inherit from the `Runtime` abstract base class [experimental/lite/megatron/lite/runtime/backends/__init__.py:36-40](). The API is organized into three capability tiers, allowing backends to gradually opt-in to advanced features like Reinforcement Learning (RL) support.

### API Tiers
| Tier | Name | Required Methods | Purpose |
| :--- | :--- | :--- | :--- |
| **L1** | **Pretrain Ready** | `build_model`, `save_checkpoint`, `load_checkpoint`, `train_mode`, `eval_mode`, `forward_backward`, `zero_grad`, `optimizer_step`, `lr_scheduler_step` | Standard pretraining and SFT workflows. |
| **L2** | **RL Ready** | `export_weights` | Enables RL frameworks to extract weights for inference engines. |
| **L3** | **RL Best** | `to` | Enables GPU memory reclamation by offloading model/optimizer states to CPU. |

Sources: [experimental/lite/megatron/lite/runtime/backends/__init__.py:6-21](), [experimental/lite/megatron/lite/runtime/backends/__init__.py:42-154]()

## Configuration and Factory

The runtime is instantiated via a hierarchical configuration system. Users define a `RuntimeConfig`, which specifies the desired backend and its specific parameters.

### Configuration Entities
*   **`RuntimeConfig`**: The top-level entry point containing the backend name and the path to HuggingFace weights [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]().
*   **`ParallelConfig`**: Defines the 5D parallelism strategy (TP, PP, DP, CP, EP) and VPP (Virtual Pipeline Parallelism) [experimental/lite/megatron/lite/runtime/contracts/config.py:22-35]().
*   **`OptimizerConfig`**: A stable schema for Adam/AdamW parameters, gradient clipping, and LR scheduling, aligned with VERL requirements [experimental/lite/megatron/lite/runtime/contracts/config.py:38-71]().

### Backend Registration
Backends are managed via a central `RUNTIME_REGISTRY` [experimental/lite/megatron/lite/runtime/backends/__init__.py:175-179](). New backends can be added at runtime using `register_runtime` [experimental/lite/megatron/lite/runtime/__init__.py:31-43]().

### Code Entity Mapping: Configuration to Factory
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCfg["User Configuration"]
        Factory["Runtime Factory"]
        Inst["Active Backend Instance"]
    end

    subgraph "Code Entity Space"
        RTC["RuntimeConfig"]
        CR["create_runtime()"]
        RR["RUNTIME_REGISTRY"]
        MLR["MegatronLiteRuntime"]
        BR["BridgeRuntime"]
    end

    UserCfg --> RTC
    RTC -- "backend='mlite'" --> CR
    Factory --> CR
    CR -- "imports via" --> RR
    RR -- "mlite" --> MLR
    RR -- "bridge" --> BR
    MLR --> Inst
    BR --> Inst
```
Sources: [experimental/lite/megatron/lite/runtime/__init__.py:46-50](), [experimental/lite/megatron/lite/runtime/backends/__init__.py:175-179](), [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]()

## Lifecycle of a Training Session

A typical training session follows a structured lifecycle, orchestrated by the `Runtime` methods. The `ModelHandle` serves as an opaque token representing the model and optimizer state across these calls [experimental/lite/megatron/lite/runtime/contracts/handle.py]().

1.  **Initialization**: `create_runtime(cfg)` loads the backend code.
2.  **Model Building**: `rt.build_model()` initializes the model architecture and parallel state, returning a `ModelHandle` [experimental/lite/megatron/lite/runtime/backends/__init__.py:47-55]().
3.  **Weight Loading**: `rt.load_checkpoint(handle, path)` populates the model with weights [experimental/lite/megatron/lite/runtime/backends/__init__.py:61]().
4.  **Training Step**:
    *   `rt.zero_grad(handle)`: Clears gradients [experimental/lite/megatron/lite/runtime/backends/__init__.py:101]().
    *   `rt.forward_backward(handle, data, loss_fn)`: Orchestrates micro-batching and gradient accumulation [experimental/lite/megatron/lite/runtime/backends/__init__.py:74-84]().
    *   `rt.optimizer_step(handle)`: Synchronizes gradients and updates weights [experimental/lite/megatron/lite/runtime/backends/__init__.py:104-110]().
    *   `rt.lr_scheduler_step(handle)`: Updates the learning rate [experimental/lite/megatron/lite/runtime/backends/__init__.py:113]().
5.  **Checkpointing**: `rt.save_checkpoint(handle, path)` persists the state [experimental/lite/megatron/lite/runtime/backends/__init__.py:58]().

### Code Entity Mapping: Session Lifecycle
```mermaid
sequenceDiagram
    participant App as "Application/Trainer"
    participant RT as "Runtime Instance"
    participant MH as "ModelHandle"

    App->>RT: build_model(hf_path, cfg)
    RT-->>MH: return ModelHandle
    App->>RT: load_checkpoint(MH, path)
    
    loop Training Step
        App->>RT: zero_grad(MH)
        App->>RT: forward_backward(MH, data, loss_fn)
        App->>RT: optimizer_step(MH)
        App->>RT: lr_scheduler_step(MH)
    end
    
    App->>RT: save_checkpoint(MH, path)
```
Sources: [experimental/lite/megatron/lite/runtime/backends/__init__.py:42-114](), [experimental/lite/examples/bench/session.py:5-7]()

## Subsystems and Plugins

The runtime layer is extended by specialized backends and plugins that handle specific performance or architectural requirements.

### MegatronLite Runtime Backend (mlite)
The primary backend for Megatron Lite. It implements high-performance pipeline schedules (1F1B, VPP), micro-batch orchestration, and efficient model/optimizer offloading for RL workflows.
For details, see [MegatronLite Runtime Backend (mlite)](#2.1).

### Dynamic Context Parallelism Plugin
A specialized plugin that intercepts the `forward_backward` loop to dynamically resize Context Parallel (CP) groups based on the sequence length of individual micro-batches. This allows for significant throughput improvements in variable-length packing scenarios.
For details, see [Dynamic Context Parallelism Plugin](#2.2).

### Reference Backends: Bridge & MBridge
Reference implementations used for parity validation. The `bridge` backend wraps the upstream Megatron-Core training loop, while `mbridge` provides a bridge for benchmarking and correctness verification against standard baselines.
For details, see [Reference Backends: Bridge & MBridge](#2.3).

### Utilities and Training Hooks
The runtime utilizes `megatron_utils.py` to register necessary Megatron-Core training hooks, such as `finalize_model_grads` and gradient/parameter synchronization functions [experimental/lite/megatron/lite/runtime/megatron_utils.py:45-79](). It also provides zero-copy model offloading utilities that resize GPU buffers to free memory without destroying the underlying storage [experimental/lite/megatron/lite/runtime/megatron_utils.py:123-145]().

Sources: [experimental/lite/megatron/lite/runtime/megatron_utils.py:1-10](), [experimental/lite/megatron/lite/runtime/megatron_utils.py:45-79](), [experimental/lite/megatron/lite/runtime/megatron_utils.py:123-145]()

---

# Page: MegatronLite Runtime Backend (mlite)

# MegatronLite Runtime Backend (mlite)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/bench/__init__.py](experimental/lite/examples/bench/__init__.py)
- [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py](experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py)
- [experimental/lite/megatron/lite/__init__.py](experimental/lite/megatron/lite/__init__.py)
- [experimental/lite/megatron/lite/primitive/parallel/pipeline.py](experimental/lite/megatron/lite/primitive/parallel/pipeline.py)
- [experimental/lite/megatron/lite/primitive/train_step.py](experimental/lite/megatron/lite/primitive/train_step.py)
- [experimental/lite/megatron/lite/runtime/__init__.py](experimental/lite/megatron/lite/runtime/__init__.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py](experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py)
- [experimental/lite/megatron/lite/runtime/contracts/__init__.py](experimental/lite/megatron/lite/runtime/contracts/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/config.py](experimental/lite/megatron/lite/runtime/contracts/config.py)
- [experimental/lite/tests/unit/primitive/optimizers/fsdp2/test_fsdp2_unit.py](experimental/lite/tests/unit/primitive/optimizers/fsdp2/test_fsdp2_unit.py)
- [experimental/lite/tests/unit/runtime/backends/mlite/test_runtime_backend_unit.py](experimental/lite/tests/unit/runtime/backends/mlite/test_runtime_backend_unit.py)

</details>



The `mlite` backend is the primary, high-performance training runtime for Megatron Lite. It provides a lean orchestration layer that bridges model implementations with distributed training primitives. Unlike the reference `bridge` backend which wraps upstream Megatron-LM, `mlite` is designed for maximum flexibility in RLHF and dynamic batching scenarios, supporting advanced features like micro-batch orchestration, pipeline schedules (1F1B/VPP), and FSDP2 integration.

### Runtime Architecture Overview

The `mlite` backend is encapsulated in the `MegatronLiteRuntime` class. It manages the model lifecycle, from initialization and weight loading to the execution of training steps.

#### Code Entity Mapping
The following diagram illustrates the relationship between the runtime configuration and the internal engine components.

```mermaid
graph TD
    subgraph "Configuration Space"
        RT_CFG["RuntimeConfig"] -- "backend='mlite'" --> ML_CFG["MegatronLiteConfig"]
        ML_CFG --> P_CFG["ParallelConfig (TP/PP/CP/EP)"]
        ML_CFG --> O_CFG["OptimizerConfig"]
    end

    subgraph "MegatronLite Runtime Entities"
        RT["MegatronLiteRuntime"] -- "builds" --> MH["ModelHandle"]
        MH -- "contains" --> MB["ModelBundle"]
        RT -- "drives" --> MB_LOOP["run_microbatch_loop"]
        RT -- "orchestrates" --> FB_SCHEDULE["forward_backward_pipelining"]
    end

    RT_CFG -.-> |"passed to"| RT
    ML_CFG -.-> |"configures"| MH
```
**Sources:** 
- `[experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:16-19]()`
- `[experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]()`
- `[experimental/lite/megatron/lite/runtime/backends/mlite/config.py:12-45]()`

---

### The ModelHandle Contract

The `ModelHandle` is the primary interface returned by the runtime's `build_model` method. It acts as a container for the model, optimizer, and metadata required to execute training steps.

| Component | Role | Source |
| :--- | :--- | :--- |
| `model` | The `nn.Module` or list of chunks (for PP). | `[experimental/lite/megatron/lite/runtime/contracts/handle.py:13-25]()` |
| `optimizer` | The training optimizer (e.g., `FSDP2Optimizer`). | `[experimental/lite/megatron/lite/runtime/contracts/handle.py:13-25]()` |
| `parallel_state` | The `ParallelState` object defining the 5D topology. | `[experimental/lite/megatron/lite/runtime/contracts/handle.py:13-25]()` |
| `_extras` | Hooks for model-specific logic (e.g., `forward_step`, `pre_forward_hook`). | `[experimental/lite/megatron/lite/runtime/contracts/handle.py:13-25]()` |

**Sources:**
- `[experimental/lite/megatron/lite/runtime/contracts/handle.py:13-25]()`
- `[experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:16-19]()`

---

### Pipeline Schedules & Orchestration

The `mlite` backend supports multiple execution schedules via `forward_backward_pipelining`. A key differentiator is the support for **Dynamic Shape Exchange**, which prevents NCCL hangs in THD (Tiled-HiDden) layouts where micro-batches have variable sequence lengths.

#### Execution Logic
1.  **PP=1 (No Pipeline):** Uses `run_microbatch_loop` to iterate through micro-batches, accumulating gradients locally `[experimental/lite/megatron/lite/primitive/train_step.py:15-74]()`.
2.  **PP>1 (1F1B):** Implements the standard one-forward, one-backward schedule. For THD batches, it exchanges tensor shapes between stages before `P2P` communication `[experimental/lite/megatron/lite/primitive/parallel/pipeline.py:35-42]()`.
3.  **VPP (Interleaved):** Supports Virtual Pipeline Parallelism to reduce the pipeline bubble, though it typically requires fixed tensor shapes `[experimental/lite/megatron/lite/primitive/parallel/pipeline.py:99-111]()`.

```mermaid
sequenceDiagram
    participant R as MegatronLiteRuntime
    participant P as forward_backward_pipelining
    participant S as _communicate_shapes
    participant C as P2P Comm

    R->>P: Call with PackedBatch
    Note over P: If PP > 1 and THD enabled
    P->>S: Exchange [S, B, H] with peer
    S-->>P: Buffer resized to exact size
    P->>C: send_forward / recv_forward
    Note over C: No NCCL hang due to shape mismatch
```
**Sources:**
- `[experimental/lite/megatron/lite/primitive/parallel/pipeline.py:20-59]()`
- `[experimental/lite/megatron/lite/primitive/parallel/pipeline.py:127-207]()`

---

### Optimizer and Offloading (FSDP2)

Megatron Lite uses `FSDP2` as its primary optimizer backend for `mlite`. This provides advanced sharding and offloading capabilities.

*   **Model/Optimizer Offloading:** The runtime supports offloading optimizer states to CPU via `FSDP2Optimizer.offload_state_to_cpu()` `[experimental/lite/tests/unit/primitive/optimizers/fsdp2/test_fsdp2_unit.py:183-199]()`.
*   **Gradient Clipping:** `compute_and_clip_grad_norm` handles global gradient norm calculation across TP, PP, and DP groups, including specific logic for MoE experts `[experimental/lite/megatron/lite/primitive/train_step.py:77-109]()`.
*   **Distributed Optimizer:** When `use_dist_opt` is enabled, gradient synchronization is overlapped with the backward pass, and `finish_grad_sync()` is called at the end of the micro-batch loop `[experimental/lite/megatron/lite/primitive/train_step.py:58-59]()`.

**Sources:**
- `[experimental/lite/megatron/lite/primitive/train_step.py:77-140]()`
- `[experimental/lite/megatron/lite/primitive/optimizers/fsdp2/optimizer.py:1-200]()` (referenced via `test_fsdp2_unit.py`)

---

### VERL Integration: MegatronLiteEngine

The `MegatronLiteEngine` acts as the bridge between the `verl` trainer and the `mlite` runtime. It implements the `BaseEngine` interface, providing methods for batch execution and checkpointing.

*   **Initialization:** Sets up the `MegatronLiteRuntime` and `ModelHandle` using the `mlite.yaml` configuration `[experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:19-23]()`.
*   **Batch Processing:** The `forward_backward_batch` method converts `verl` `TensorDict` batches into `PackedBatch` objects suitable for the runtime `[experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:21-24]()`.
*   **Loss Context:** It utilizes `LossContext` to pass metadata (like source batches or loss masks) through the pipeline without modifying the model's forward signature `[experimental/lite/megatron/lite/runtime/contracts/loss.py:14-20]()`.

**Sources:**
- `[experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:1-47]()`
- `[experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:149-168]()`

---

# Page: Dynamic Context Parallelism Plugin

# Dynamic Context Parallelism Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/primitive/modules/attention/cp.py](experimental/lite/megatron/lite/primitive/modules/attention/cp.py)
- [experimental/lite/megatron/lite/primitive/parallel/cp.py](experimental/lite/megatron/lite/primitive/parallel/cp.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py](experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py)
- [experimental/lite/megatron/lite/runtime/contracts/handle.py](experimental/lite/megatron/lite/runtime/contracts/handle.py)
- [experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py](experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py)
- [experimental/lite/tests/unit/verl/test_mlite_engine_metrics.py](experimental/lite/tests/unit/verl/test_mlite_engine_metrics.py)

</details>



The `DynamicCPPlugin` is an opt-in runtime extension for the Megatron Lite (`mlite`) backend. It enables dynamic resizing of Context Parallelism (CP) groups on a per-microbatch basis. This allows the system to handle variable sequence lengths efficiently by scaling CP resources to match the computational demand of specific samples within a batch.

When enabled, the plugin intercepts the model building and execution lifecycle to present a logical `DP=1` view to the high-level runtime, while maintaining the physical Data Parallel (DP) and CP groups for gradient synchronization and communication [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:4-8]().

## Implementation Architecture

The plugin operates by wrapping the standard `build_model` and `forward_backward` calls. It manages a pool of process groups and dynamically binds the model to the appropriate group based on the sequence length of the current microbatch.

### DPxCP Pool and Group Management
The plugin requires the Megatron-Core dynamic group APIs to function [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:38-43](). During initialization, it creates a set of potential CP groups within the physical `DP * CP` resource pool.

- **Logical DP Rank**: The plugin assigns a logical DP rank to each process, effectively making the high-level runtime believe it is operating in a single DP shard [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:46-50]().
- **JIT Group Binding**: Groups are created for powers of two (e.g., CP=1, 2, 4...) up to the total pool size [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:53-78]().

### Data Flow and Interception
The following diagram illustrates how the `DynamicCPPlugin` intercepts the execution flow between the `MegatronLiteRuntime` and the underlying model.

**Execution Interception Flow**
```mermaid
graph TD
    subgraph "Runtime Layer"
        A["MegatronLiteRuntime"] -- "calls" --> B["forward_backward"]
    end

    subgraph "DynamicCPPlugin"
        B -- "intercepted by" --> C["wrap_forward_backward"]
        C -- "1. Analyze seq_lens" --> D["_prepare"]
        D -- "2. Select CP Size" --> E["_select_batch"]
        E -- "3. Bind PG" --> F["JIT Binding"]
    end

    subgraph "Model Layer"
        F -- "execute" --> G["Model.forward"]
        G -- "4. Correct Loss" --> H["_LOSS_SCALE_CORRECTION"]
    end
    
    Sources["Sources: [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:204-215](), [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:750-770]()"]
```

## Key Components and Data Structures

### Data Handling
The plugin utilizes specific metadata keys to track dynamic state across microbatches:
- `_mlite_dcp_local_cp_size`: The CP size selected for the current microbatch [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:26]().
- `_mlite_dcp_loss_scale_correction`: A scale factor applied to the loss to ensure gradient parity when DP/CP sizes change dynamically [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:28]().

### Dynamic CP Scheduling
The `DefaultDynamicCPScheduler` (in Megatron-Core) is utilized to partition `PackedBatch` samples across the available ranks. The plugin ensures that:
1. Samples are grouped by their required CP size based on `max_seqlen_per_dp_cp_rank` [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:76-78]().
2. The `PackedBatch` is split into smaller microbatches, each potentially using a different CP group [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:81-134]().

### Loss Scale Correction
Because the plugin fluctuates the effective number of tokens processed per rank (by changing CP size), it must correct the loss scaling to maintain mathematical parity with static parallelism. The correction factor is calculated as:
`correction = (global_num_tokens / local_num_tokens) / physical_dp_size` [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:685-695]().

## System Constraints

The Dynamic CP Plugin has specific architectural requirements:
- **THD Layout Required**: The model must use the `THD` (Total tokens, Heads, Dimension) layout for packed sequences, as static `SBHD` layouts cannot easily accommodate dynamic sequence splitting [experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py:71]().
- **No VPP**: Virtual Pipeline Parallelism (VPP) is currently not supported. The plugin enforces `vpp=1` [experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py:82-83]().
- **Pipeline Parallelism**: Standard Pipeline Parallelism (PP) is supported. The plugin creates separate DPxCP pools for each pipeline stage [experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py:94-119]().

## Code Entity Mapping

The following diagram maps high-level Dynamic CP concepts to specific classes and functions in the codebase.

**Code Entity Map**
```mermaid
classDiagram
    class DynamicCPPlugin {
        +initialize(handle)
        +wrap_forward_backward(fn)
        -_prepare(handle, batch)
    }
    class ModelHandle {
        +dp_group
        +metric_group
        +_extras
    }
    class PackedBatch {
        +seq_lens
        +input_ids
        +routed_experts
    }
    
    DynamicCPPlugin ..> ModelHandle : "modifies _extras"
    DynamicCPPlugin ..> PackedBatch : "parses for scheduling"
    
    link DynamicCPPlugin "experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py"
    link ModelHandle "experimental/lite/megatron/lite/runtime/contracts/handle.py"
    link PackedBatch "experimental/lite/megatron/lite/runtime/contracts/data.py"

    Sources["Sources: [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:750-760](), [experimental/lite/megatron/lite/runtime/contracts/handle.py:9-32](), [experimental/lite/megatron/lite/runtime/contracts/data.py:21-40]()"]
```

## Metric Reduction
When using Dynamic CP, metrics (like MTP loss or throughput) must be reduced across the **physical** DPxCP pool rather than the **logical** DP singleton. The `ModelHandle` provides a `metric_group` property specifically for this purpose, which the `MegatronLiteEngine` uses to perform `all_reduce` operations [experimental/lite/megatron/lite/runtime/contracts/handle.py:62-66](), [tests/unit/verl/test_mlite_engine_metrics.py:16-41]().

Sources:
- [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:1-800]()
- [experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py:1-215]()
- [experimental/lite/megatron/lite/runtime/contracts/handle.py:34-75]()
- [experimental/lite/megatron/lite/primitive/parallel/cp.py:12-170]()
- [experimental/lite/megatron/lite/primitive/modules/attention/cp.py:13-93]()
- [tests/unit/verl/test_mlite_engine_metrics.py:16-41]()

---

# Page: Reference Backends: Bridge & MBridge

# Reference Backends: Bridge & MBridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/README.md](experimental/lite/README.md)
- [experimental/lite/docs/runtime.md](experimental/lite/docs/runtime.md)
- [experimental/lite/examples/bench/README.md](experimental/lite/examples/bench/README.md)
- [experimental/lite/examples/bench/bench.py](experimental/lite/examples/bench/bench.py)
- [experimental/lite/examples/bench/correctness.py](experimental/lite/examples/bench/correctness.py)
- [experimental/lite/examples/bench/results.py](experimental/lite/examples/bench/results.py)
- [experimental/lite/examples/bench/scripts/run_qwen35_correctness_pair.sh](experimental/lite/examples/bench/scripts/run_qwen35_correctness_pair.sh)
- [experimental/lite/examples/bench/scripts/run_qwen35_pair.sh](experimental/lite/examples/bench/scripts/run_qwen35_pair.sh)
- [experimental/lite/examples/bench/session.py](experimental/lite/examples/bench/session.py)
- [experimental/lite/megatron/lite/primitive/data.py](experimental/lite/megatron/lite/primitive/data.py)
- [experimental/lite/megatron/lite/runtime/backends/bridge/config.py](experimental/lite/megatron/lite/runtime/backends/bridge/config.py)
- [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py](experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py)
- [experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py](experimental/lite/megatron/lite/runtime/backends/mbridge/runtime.py)
- [experimental/lite/megatron/lite/runtime/contracts/data.py](experimental/lite/megatron/lite/runtime/contracts/data.py)
- [experimental/lite/tests/unit/examples/test_bench_example.py](experimental/lite/tests/unit/examples/test_bench_example.py)
- [experimental/lite/tests/unit/runtime/test_layering_contracts.py](experimental/lite/tests/unit/runtime/test_layering_contracts.py)

</details>



The Reference Backends (`bridge` and `mbridge`) are specialized runtime implementations designed for parity validation and benchmarking of the native `mlite` implementation. They lower the Megatron Lite runtime contract into Megatron-Bridge and Megatron-Core objects, providing a "golden reference" for loss, gradient, and performance comparisons [experimental/lite/megatron/lite/runtime/backends/bridge/config.py:16-19]().

### Backend Definitions

*   **`mbridge`**: A reference backend backed by the legacy `mbridge` package. It is the primary validated reference for Megatron-Core distributed optimizer (`distopt`) parity [experimental/lite/examples/bench/README.md:19-20]().
*   **`bridge`**: A runtime backend for the standard `megatron.bridge` package. It requires an environment where `megatron.bridge` is installable and is used to verify compatibility with upstream Megatron-Bridge [experimental/lite/examples/bench/README.md:21-22]().

## System Architecture and Data Flow

The following diagram illustrates how the Reference Backends translate the high-level `megatron.lite` API into the underlying Megatron-Core and Bridge components.

### Code Entity Mapping: Runtime to Reference
```mermaid
graph TD
    subgraph "Megatron Lite API"
        A["create_runtime(cfg)"] --> B["BridgeRuntime"]
        B --> C["build_model()"]
    end

    subgraph "Reference Backend (bridge/runtime.py)"
        C --> D["_register_bridge_compat_aliases()"]
        D --> E["model_bridge.AutoBridge"]
        E --> F["MegatronMappingRegistry"]
        F --> G["GPTModel (Megatron-Core)"]
    end

    subgraph "Weight Mapping & Initialization"
        E --> H["hf_to_megatron()"]
        H --> I["ParamMapping (AutoMapping, QKVMapping)"]
    end

    B -.-> J["_MpuParallelState (Adapter)"]
    J --> K["Megatron-Core mpu"]
```
**Sources:** [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:32-78](), [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:128-144](), [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:237-250]()

## Implementation Details

### BridgeRuntime Class
The `BridgeRuntime` class implements the `RuntimeBase` contract. It manages the lifecycle of Megatron-Bridge models, including initialization, forward/backward execution, and optimizer orchestration [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:221-232]().

Key behaviors include:
*   **Lazy Import**: To allow dry-runs without the heavy Bridge dependency, `megatron.bridge` is imported lazily inside `build_model()` [experimental/lite/docs/runtime.md:42-45]().
*   **MPU Adapter**: The `_MpuParallelState` class acts as a shim, exposing Megatron-Core's MPU (Model Parallel Unit) functions through the `ModelHandle` properties (e.g., `tp_rank`, `pp_size`) [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:32-78]().
*   **Configuration Lowering**: The `_configure_provider` function maps `BridgeConfig` fields to the Bridge provider, setting parallelism sizes (TP, PP, CP, EP, ETP) and transformer backends [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:105-127]().

### Weight Mapping Registry
The backends use a `MegatronMappingRegistry` to handle the conversion between Hugging Face parameter layouts and Megatron-Core layouts.
*   **Custom Mappings**: For models like Qwen3.5, the bridge registers specialized mappings such as `Qwen35SplitGDNMapping` to handle Gated Delta Network (GDN) weights, which involve complex merging/splitting logic during TP sharding [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:146-193]().
*   **Aliases**: Compatibility aliases are registered for `qwen3` and `qwen3_moe` to ensure consistent model resolution across different Hugging Face `model_type` values [experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py:204-219]().

## Benchmarking and Parity Validation

The `bench.py` and `correctness.py` tools drive paired runs to ensure `mlite` matches the reference backends.

### Correctness Data Flow
```mermaid
graph LR
    subgraph "bench.py / correctness.py"
        direction TB
        DA["_make_data_iter()"]
        PB["PackedBatch (Model-Agnostic)"]
        DA --> PB
    end

    subgraph "Backend Comparison"
        PB --> ML["mlite Backend"]
        PB --> RB["Reference (mbridge/bridge)"]
        
        ML --> F1["Fingerprint (Loss, Grad, Weights)"]
        RB --> F2["Fingerprint (Loss, Grad, Weights)"]
    end

    subgraph "Validation"
        F1 --> CMP["compare_correctness_artifacts()"]
        F2 --> CMP
        CMP --> RES["SHA256 Mismatch / Scalar Delta"]
    end
```
**Sources:** [experimental/lite/examples/bench/session.py:91-94](), [experimental/lite/examples/bench/correctness.py:167-187](), [experimental/lite/examples/bench/results.py:167-185]()

### Key Validation Functions
*   **`_hash_tensor`**: Generates SHA256 fingerprints of tensors (e.g., logits, weights). It supports `bf16` normalization to ensure parity even if underlying storage dtypes differ slightly [experimental/lite/examples/bench/correctness.py:63-89]().
*   **`compare_correctness_artifacts`**: Performs a deep comparison of run results, checking `atol`/`rtol` for scalars like loss and grad-norm, and bitwise parity for tensor fingerprints [experimental/lite/examples/bench/results.py:167-185]().
*   **Activation Probing**: The `_activation_probe_context` allows the runner to intercept and record intermediate activations and gradients within the model by monkey-patching specific module methods [experimental/lite/examples/bench/correctness.py:147-195]().

### Benchmarking CLI
The `BenchCliConfig` supports several flags to align the `mlite` and `bridge` environments:
*   `--truncate-layers`: Truncates the model to a smaller number of layers for faster validation [experimental/lite/examples/bench/bench.py:154-172]().
*   `--keep-experts`: Limits the number of MoE experts to fit reference runs on smaller GPU topologies [experimental/lite/examples/bench/bench.py:138-152]().
*   `--dry-run`: Validates configuration construction and dry-run plans without initializing distributed state or importing reference packages [experimental/lite/examples/bench/bench.py:4-7]().

**Sources:**
- `experimental/lite/megatron/lite/runtime/backends/bridge/runtime.py`
- `experimental/lite/megatron/lite/runtime/backends/bridge/config.py`
- `experimental/lite/examples/bench/bench.py`
- `experimental/lite/examples/bench/correctness.py`
- `experimental/lite/examples/bench/results.py`
- `experimental/lite/examples/bench/session.py`
- `experimental/lite/docs/runtime.md`
- `experimental/lite/examples/bench/README.md`

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/model/kimi_k2/lite/protocol.py](experimental/lite/megatron/lite/model/kimi_k2/lite/protocol.py)
- [experimental/lite/megatron/lite/model/protocol_utils.py](experimental/lite/megatron/lite/model/protocol_utils.py)
- [experimental/lite/megatron/lite/model/qwen3_5/config.py](experimental/lite/megatron/lite/model/qwen3_5/config.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/protocol.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/protocol.py)
- [experimental/lite/megatron/lite/model/registry.py](experimental/lite/megatron/lite/model/registry.py)
- [experimental/lite/megatron/lite/primitive/ckpt/distckpt.py](experimental/lite/megatron/lite/primitive/ckpt/distckpt.py)
- [experimental/lite/megatron/lite/primitive/modules/router_replay.py](experimental/lite/megatron/lite/primitive/modules/router_replay.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/router_replay.py](experimental/lite/megatron/lite/runtime/backends/mlite/router_replay.py)
- [experimental/lite/tests/unit/model/qwen3_5/lite/test_qwen35_export.py](experimental/lite/tests/unit/model/qwen3_5/lite/test_qwen35_export.py)
- [experimental/lite/tests/unit/model/test_cross_entropy_fusion_unit.py](experimental/lite/tests/unit/model/test_cross_entropy_fusion_unit.py)
- [experimental/lite/tests/unit/model/test_hf_save_protocol_contract.py](experimental/lite/tests/unit/model/test_hf_save_protocol_contract.py)
- [experimental/lite/tests/unit/model/test_qwen_config_unit.py](experimental/lite/tests/unit/model/test_qwen_config_unit.py)
- [experimental/lite/tests/unit/primitive/test_router_replay_mask_unit.py](experimental/lite/tests/unit/primitive/test_router_replay_mask_unit.py)

</details>



The model layer in Megatron Lite defines how specific architectures (e.g., Qwen, DeepSeek, GLM) are instantiated and interfaced with the runtime. It follows a strict **Model Protocol** that decouples the high-level runtime logic (pipeline scheduling, data loading) from the low-level model architecture.

## Model Registry

The `megatron.lite.model.registry` serves as the central hub for discovering and loading model implementations. It maps Hugging Face `model_type` strings to native Megatron Lite packages and their associated protocols [megatron/lite/model/registry.py:11-24]().

### Registration Flow
Models are registered using `register_model`, which populates internal mapping tables for resolution during runtime initialization [megatron/lite/model/registry.py:31-57]().

| Registry Table | Purpose |
| :--- | :--- |
| `MODEL_PACKAGES` | Maps `model_name` to the source package path. |
| `_HF_MODEL_TYPE_MAP` | Maps HF `config.json` `model_type` to Lite names. |
| `TRAIN_RUNTIME_MODULES` | Maps a runtime key to the implementation's `protocol.py`. |

**Sources:** [megatron/lite/model/registry.py:11-24](), [megatron/lite/model/registry.py:31-57]()

## Model Protocol Contract

Every model implementation must provide a `protocol.py` that adheres to the `ModelProtocol` contract. This ensures the `MegatronLiteRuntime` can interact with any model without knowing its internal architecture.

### Core Lifecycle Functions
The protocol requires the following functions:
*   `build_model_config(source, **overrides)`: Resolves architecture parameters from a Hugging Face source or dictionary [megatron/lite/model/qwen3_moe/lite/protocol.py:138-147]().
*   `build_model(model_cfg, *, impl_cfg)`: The primary entry point that initializes `ParallelState`, constructs model chunks (for VPP), and prepares the optimizer [megatron/lite/model/qwen3_moe/lite/protocol.py:171-206]().
*   `load_hf_weights` / `save_hf_weights`: Handles sharded weight I/O between native Megatron Lite layouts and standard Hugging Face formats [megatron/lite/model/qwen3_moe/lite/protocol.py:13-15]().

### ImplConfig
`ImplConfig` is a dataclass defined within each model's protocol. It contains implementation-specific knobs that are populated by the runtime from user configuration (e.g., YAML files) [megatron/lite/model/qwen3_moe/lite/protocol.py:77-100](). Common fields include:
*   `parallel`: A `ParallelConfig` object defining TP/PP/EP/CP sizes.
*   `recompute`: A list of module names for activation checkpointing.
*   `use_thd`: Boolean to enable the THD (Total-length, Head-dim) layout.
*   `qat`: Configuration for Quantization-Aware Training.

### ModelBundle
The `build_model` function returns a `ModelBundle` [megatron/lite/model/qwen3_moe/lite/protocol.py:171](). This container encapsulates all entities required by the runtime:
1.  **Model Chunks**: A list of `nn.Module` objects (one per VPP stage).
2.  **Optimizer**: The initialized optimizer (typically `DistributedOptimizer`).
3.  **Parallel State**: The `ParallelState` object managing process groups.
4.  **Forward/Unpack Functions**: Model-specific closures for processing `PackedBatch` inputs [megatron/lite/model/qwen3_moe/lite/protocol.py:155-169]().

**Sources:** [megatron/lite/model/qwen3_moe/lite/protocol.py:7-19](), [megatron/lite/model/qwen3_moe/lite/protocol.py:77-100](), [megatron/lite/model/qwen3_moe/lite/protocol.py:171-206]()

## Architecture to Protocol Mapping

The following diagram illustrates how the Model Layer bridges the gap between raw Hugging Face configurations and the executable `ModelBundle` used by the Runtime.

### System Mapping: HF Config to ModelBundle
```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        HF["HF config.json"]
        UserYAML["User impl_cfg (YAML)"]
    end

    subgraph "Code Entity Space (megatron.lite.model)"
        Registry["registry.py: resolve_model_type_from_hf"]
        Proto["protocol.py: build_model"]
        CfgClass["config.py: ModelConfig Class"]
        Bundle["ModelBundle (primitive/bundle.py)"]
    end

    HF --> Registry
    Registry --> CfgClass
    UserYAML --> Proto
    CfgClass --> Proto
    Proto --> Bundle
    
    Bundle --> Chunks["List[nn.Module]"]
    Bundle --> Opt["DistributedOptimizer"]
    Bundle --> PS["ParallelState"]
```
**Sources:** [megatron/lite/model/registry.py:143-177](), [megatron/lite/model/qwen3_moe/lite/protocol.py:171-206](), [megatron/lite/primitive/bundle.py:1-43]()

## Shared Model Utilities

To reduce boilerplate, model implementations utilize `protocol_utils.py` for common tasks:
*   **THD Packing**: `pack_thd_forward_kwargs` handles the padding and Context Parallel (CP) splitting required for THD layouts [megatron/lite/model/protocol_utils.py:74-110]().
*   **Loss Context**: `add_loss_context_kwargs` injects runtime-specific loss information into the forward pass [megatron/lite/model/protocol_utils.py:29-32]().
*   **Router Replay (R3)**: Utilities for handling MoE router decision logging and replay during RLHF/GRPO workflows [megatron/lite/model/protocol_utils.py:36-50](), [megatron/lite/primitive/modules/router_replay.py:54-66]().

### Cross-Entropy Fusion
Model protocols use `set_cross_entropy_fusion` to enable memory-efficient fused kernels. This utility ensures that the fusion flag correctly traverses data-parallel wrappers (like `DistributedDataParallel`) which might otherwise hide the attribute from the underlying model chunks [megatron/lite/model/test_cross_entropy_fusion_unit.py:2-18]().

**Sources:** [megatron/lite/model/protocol_utils.py:74-110](), [megatron/lite/primitive/modules/router_replay.py:54-66](), [megatron/lite/model/test_cross_entropy_fusion_unit.py:2-18]()

## Supported Models

For detailed architecture information, weight specs, and implementation-specific constraints, see the following child pages:

*   **[Qwen3 MoE & Qwen3.5 Models](#3.1)**: Hybrid attention, MoE with SharedExperts, and Multi-Token Prediction (MTP) support.
*   **[DeepSeek-V4 Model](#3.2)**: Compressed Sparse Attention (CSA), Multi-Head Hyper-Connection (mHC), and hash routing.
*   **[Kimi K2 & GLM-5 Models](#3.3)**: Multi-head Latent Attention (MLA) and Dynamic Sparse Attention (DSA) with index sharing.

---

# Page: Qwen3 MoE & Qwen3.5 Models

# Qwen3 MoE & Qwen3.5 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/docs/architecture.md](experimental/lite/docs/architecture.md)
- [experimental/lite/docs/models.md](experimental/lite/docs/models.md)
- [experimental/lite/docs/porting.md](experimental/lite/docs/porting.md)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py)
- [experimental/lite/megatron/lite/model/qwen3_5/lite/checkpoint.py](experimental/lite/megatron/lite/model/qwen3_5/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py](experimental/lite/megatron/lite/model/qwen3_5/lite/model.py)
- [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py](experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py)
- [experimental/lite/megatron/lite/primitive/modules/dispatcher.py](experimental/lite/megatron/lite/primitive/modules/dispatcher.py)
- [experimental/lite/megatron/lite/primitive/modules/experts.py](experimental/lite/megatron/lite/primitive/modules/experts.py)
- [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py](experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py)
- [experimental/lite/megatron/lite/primitive/modules/lora.py](experimental/lite/megatron/lite/primitive/modules/lora.py)
- [experimental/lite/megatron/lite/primitive/parallel/__init__.py](experimental/lite/megatron/lite/primitive/parallel/__init__.py)
- [experimental/lite/skills/model-compose/qwen.md](experimental/lite/skills/model-compose/qwen.md)
- [experimental/lite/tests/smoke/model/test_qwen_lite_forward_smoke.py](experimental/lite/tests/smoke/model/test_qwen_lite_forward_smoke.py)
- [experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py](experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py)
- [experimental/lite/tests/unit/model/test_kimi_k2_lite_static.py](experimental/lite/tests/unit/model/test_kimi_k2_lite_static.py)
- [experimental/lite/tests/unit/model/test_qat_all_model_wiring.py](experimental/lite/tests/unit/model/test_qat_all_model_wiring.py)
- [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py](experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py)
- [experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py](experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py)
- [experimental/lite/tests/unit/primitive/test_qat_unit.py](experimental/lite/tests/unit/primitive/test_qat_unit.py)

</details>



This page describes the architecture and implementation of the **Qwen3 MoE** and **Qwen3.5** models within the Megatron Lite (`mlite`) framework. These models leverage a hybrid architecture combining traditional attention mechanisms with Gated Delta Networks (GDN) and Mixture-of-Experts (MoE) layers.

## Architecture Overview

The Qwen implementation in `mlite` is designed for high-performance training and inference, supporting advanced features like Multi-Token Prediction (MTP), Context Parallelism (CP), and Quantization-Aware Training (QAT).

### Qwen3 MoE
The Qwen3 MoE implementation focuses on a standard Transformer composition using `GQAttention` and a sparse `MoELayer` [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:116-173](). It supports Next-N prediction via Multi-Token Prediction (MTP) blocks [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:199-247]().

### Qwen3.5
Qwen3.5 introduces a hybrid layer structure. Depending on the `layer_types` configuration, it alternates between:
*   **Full Attention**: Using `GQAttention` [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:22]().
*   **Linear Attention**: Using the `GatedDeltaNet` (GDN) primitive [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:21]().

Qwen3.5 also utilizes a specialized MoE structure with a **SharedExpert** to capture common knowledge across tokens [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:105-175]().

### System-to-Code Entity Map: Qwen3.5 Layer Composition
The following diagram illustrates how the Qwen3.5 high-level architecture maps to specific code entities in the `mlite` implementation.

```mermaid
graph TD
    subgraph "Qwen35Model [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:236]"
        LayerList["nn.ModuleList (layers)"]
        
        subgraph "Hybrid Layer [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:331]"
            direction TB
            AttnChoice{Layer Type?}
            AttnChoice -- "full_attention" --> FA["GQAttention [experimental/lite/megatron/lite/primitive/modules/gqa.py]"]
            AttnChoice -- "linear_attention" --> LA["GatedDeltaNet [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py]"]
            
            MoESub["MoELayer [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:177]"]
            
            subgraph "MoELayer Components"
                Router["TopKRouter [experimental/lite/megatron/lite/primitive/modules/router.py]"]
                Dispatcher["TokenDispatcher [experimental/lite/megatron/lite/primitive/modules/dispatcher.py]"]
                Experts["Experts [experimental/lite/megatron/lite/primitive/modules/experts.py]"]
                SharedExp["SharedExpert [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:105]"]
            end
            
            MoESub --> Router
            MoESub --> Dispatcher
            MoESub --> Experts
            MoESub --> SharedExp
        end
        
        LayerList --> Layer1["Layer 0"]
        LayerList --> Layer2["Layer 1"]
    end
```
**Sources:** [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:22-31](), [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:105-236](), [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:331-380]().

---

## Gated Delta Network (GDN) Implementation

The `GatedDeltaNet` is a recurrent primitive used in Qwen3.5. It supports two distinct Context Parallel (CP) modes to handle long sequences across multiple GPUs:

| CP Mode | Implementation Detail | Numerical Parity |
| :--- | :--- | :--- |
| `headwise` | Head-parallel All-to-All. Each rank processes the full sequence for a subset of heads. [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:6-13]() | **Bitwise-identical** to CP=1. |
| `chunkwise` | FLA `cp_context` ring path. Shards both sequence and state memory. [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:14-24]() | Matches CP=1 at **bf16 floor**. |

The `GatedDeltaNet` class handles the projection of input states into $Q, K, V, Z, \beta, \alpha$ components via `ColumnParallelLinear` [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:165-173]().

**Sources:** [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:1-173]().

---

## Mixture-of-Experts (MoE) & Dispatching

Qwen models use a sparse MoE architecture coordinated by a `TokenDispatcher`. The dispatcher supports two backends:
1.  **AllToAll**: Standard Megatron-style token exchange [experimental/lite/megatron/lite/primitive/modules/dispatcher.py:11]().
2.  **DeepEP**: Optimized NVLink-aware communication backend [experimental/lite/megatron/lite/primitive/modules/dispatcher.py:60-188]().

### SharedExpert (Qwen3.5)
In Qwen3.5, the `SharedExpert` is applied to all tokens in addition to the routed experts. It uses a `shared_gate` (sigmoid) to scale its output before adding it to the residual stream [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:166-174]().

### Data Flow: MoE Token Dispatching
The following diagram shows the data flow from the `TopKRouter` through the `TokenDispatcher` to the `Experts`.

```mermaid
sequenceDiagram
    participant I as Input (x)
    participant R as TopKRouter
    participant D as TokenDispatcher
    participant E as Experts (Parallel)
    participant C as Combine (Dispatcher)

    I->>R: forward(x) [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:74]
    R-->>I: scores, indices
    I->>D: dispatch(x, scores, indices) [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:75]
    Note over D: AllToAll or DeepEP exchange
    D->>E: forward(dispatched, tpe, probs) [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:78]
    E-->>D: expert_out
    D->>C: combine(expert_out) [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:85]
    C-->>I: combined output
```
**Sources:** [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:43-89](), [experimental/lite/megatron/lite/primitive/modules/dispatcher.py:189-204]().

---

## Multi-Token Prediction (MTP)

Qwen3 MoE and Qwen3.5 support Multi-Token Prediction to improve training efficiency and inference speed.
*   **MTP Block**: Composed of a `MultiTokenPredictionLayer` which includes an `enorm`, `hnorm`, and a shared head projection `eh_proj` [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:202-226]().
*   **Loss Scaling**: The `MTPLossAutoScaler` is used to attach MTP loss gradients to the main language model hidden states, allowing for joint optimization [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:176-198]().
*   **Pipeline Parallelism**: MTP layers are placed according to the `PipelineChunkLayout`. The `has_mtp` flag in the layout determines if a pipeline stage constructs MTP blocks [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:321-325]().

**Sources:** [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py:176-247](), [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py:321-325]().

---

## Checkpointing and Weight Export

The implementation provides mapping functions to convert between Megatron Lite's internal "native" format and HuggingFace (HF) / vLLM compatible formats.

### Weight Mapping
The `Qwen3MoEWeightSpec` and `Qwen3.5` checkpoint logic define how to:
*   **Pack QKV**: Concatenate Query, Key, and Value projections into a single `qkv.linear.weight` [experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py:25-33]().
*   **Expert Sharding**: Map routed experts to individual HF `gate_proj`, `up_proj`, and `down_proj` files [experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py:91-98]().
*   **GDN Sharding**: Handle the specific sharding requirements for Gated DeltaNet parameters (conv1d, A_log, dt_bias) during TP/CP runs [experimental/lite/megatron/lite/model/qwen3_5/lite/checkpoint.py:98-127]().

### Quantization Support
The checkpointing system supports **MXFP4** export. The `quantize_mxfp4` utility is used to convert weights during the `export_hf_weights` process if the `ResyncFormat` is set to `MXFP4` [experimental/lite/megatron/lite/model/qwen3_5/lite/checkpoint.py:17](), [experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py:20-21]().

**Sources:** [experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py:25-135](), [experimental/lite/megatron/lite/model/qwen3_5/lite/checkpoint.py:1-127]().

---

## Implementation Configuration (`ImplConfig`)

The `ImplConfig` class in `protocol.py` defines the runtime behavior for the Qwen models:

*   **Parallelism**: `tp`, `pp`, `cp`, `ep`, and `etp` settings [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py:57]().
*   **MTP**: `mtp_enable`, `mtp_detach_encoder`, and `mtp_loss_scaling_factor` [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py:70-74]().
*   **GDN Mode**: `gdn_cp_mode` (defaulting to `"headwise"`) [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py:81]().
*   **Quantization**: `qat` specification for Quantization-Aware Training [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py:82]().

**Sources:** [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py:55-83]().

---

# Page: DeepSeek-V4 Model

# DeepSeek-V4 Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py)
- [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py](experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/__init__.py](experimental/lite/megatron/lite/primitive/modules/attention/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/csa.py](experimental/lite/megatron/lite/primitive/modules/attention/csa.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/dsa.py](experimental/lite/megatron/lite/primitive/modules/attention/dsa.py)
- [experimental/lite/megatron/lite/primitive/parallel/pp.py](experimental/lite/megatron/lite/primitive/parallel/pp.py)
- [experimental/lite/tests/unit/model/deepseek_v4/lite/test_deepseek_v4_recompute_units.py](experimental/lite/tests/unit/model/deepseek_v4/lite/test_deepseek_v4_recompute_units.py)
- [experimental/lite/tests/unit/model/deepseek_v4/lite/test_thd_packing_consistency.py](experimental/lite/tests/unit/model/deepseek_v4/lite/test_thd_packing_consistency.py)

</details>



The DeepSeek-V4 (ds4flash) model implementation in Megatron Lite provides a native, high-performance architecture optimized for large-scale training. It diverges from previous DeepSeek iterations (like V3/Kimi-K2) by adopting **Compressed Sparse Attention (CSA)** and **Multi-Head Hyper-Connection (mHC)**, while retaining the Multi-Token Prediction (MTP) and Mixture-of-Experts (MoE) capabilities.

## Architecture Overview

DeepSeek-V4 introduces several structural innovations to the decoder-only transformer block:

*   **Compressed Sparse Attention (CSA):** Replaces Multi-head Latent Attention (MLA). CSA utilizes a batch-first layout and relies on explicit `position_ids` for its sliding-window and causal masking [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:9-13]().
*   **Multi-Head Hyper-Connection (mHC):** The hidden state carries multiple parallel residual streams (defined by `hc_mult`). These streams persist across layers and Pipeline Parallel (PP) stages [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:15-21]().
*   **Hash-Routed MoE:** The initial layers use a token-ID based hash route, while subsequent layers transition to a shared sigmoid-topk router [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:23-25]().
*   **TP=1 Constraint:** Due to the CSA implementation, the model currently supports only `TP=1` and `ETP=1`, though it remains fully compatible with PP, DP, and CP [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:27-28]().

### Code Entity Mapping: Architecture to Implementation
The following diagram maps the high-level architectural components to their specific code entities and file locations.

**DeepSeek-V4 Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CSA Attention"]
        B["mHC Residuals"]
        C["MTP Layers"]
        D["Hash MoE"]
    end

    subgraph "Code Entity Space"
        A1["DeepseekV4CSAAttention"]
        A2["CompressedSparseAttention"]
        B1["HyperConnection"]
        B2["MultiHeadHyperConnectionHead"]
        C1["MTPLossAutoScaler"]
        D1["DeepseekV4MoE"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B --- B2
    C --- C1
    D --- D1

    style A1 fill:none,stroke-dasharray: 5 5
    style B1 fill:none,stroke-dasharray: 5 5
    style C1 fill:none,stroke-dasharray: 5 5
    style D1 fill:none,stroke-dasharray: 5 5
```
**Sources:** [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:40-49](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:98-129](), [experimental/lite/megatron/lite/primitive/modules/attention/csa.py:43-43]()

## Model Lifecycle & Protocol

The DeepSeek-V4 implementation follows the `ModelProtocol` contract, ensuring compatibility with the Megatron Lite runtime.

### Configuration and Build
The `build_model_config` function initializes the `DeepseekV4Config` from HuggingFace-style dictionaries or paths [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:98-106](). The `ImplConfig` class manages implementation-specific flags such as `mtp_enable`, `use_thd`, and `qat` (Quantization-Aware Training) specs [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:52-70]().

### Data Flow and Layouts
DeepSeek-V4 uses a **Contiguous CP Layout**. Unlike the zigzag layout used in other models, DS4 requires contiguous slices for Context Parallelism (CP) [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:83-87]().

| Feature | Implementation |
| :--- | :--- |
| **Input Layout** | SBHD `[S, B, H]` (Standard) / `[S, B, hc_mult, H]` (mHC) |
| **Attention Layout** | BSHD `[B, S, H]` (Internal to CSA Shim) |
| **PP Folding** | 4-D hidden folds to 3-D `[S, B, hc_mult * H]` for P2P comms |
| **CP Mode** | Contiguous THD packing |

**Sources:** [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:5-21](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:150-174](), [experimental/lite/megatron/lite/primitive/parallel/mhc.py:1-52]()

## Key Modules

### Compressed Sparse Attention (CSA)
The `DeepseekV4CSAAttention` class acts as an SBHD shim around the batch-first `CompressedSparseAttention` primitive [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:98-107](). It transposes the input from `[S, B, H]` to `[B, S, H]` before calling the CSA kernels [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:120-126]().

*   **Sequence Compressor:** Uses `CompressedSequenceCompressor` to reduce sequence length based on `compress_ratio` [experimental/lite/megatron/lite/primitive/modules/attention/csa.py:154-189]().
*   **Kernels:** Integrates with `fused_indexer_sparse_attn` and `csa_sparse_attn` from Megatron-Core for high-performance sparse operations [experimental/lite/megatron/lite/primitive/modules/attention/csa.py:18-37]().

### Multi-Head Hyper-Connection (mHC)
The `HyperConnection` module manages the parallel residual streams [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:156-159]().
*   **Expansion:** The embedding output is expanded into multiple streams via `MultiHeadHyperConnectionHead` [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:45-45]().
*   **Pipeline Communication:** At PP boundaries, `fold_mhc_hidden_for_pipeline` and `unfold_mhc_hidden_from_pipeline` handle the transformation between 4-D internal states and 3-D P2P buffers [experimental/lite/megatron/lite/primitive/parallel/mhc.py:52]().

### Model Data Flow Diagram
The following diagram illustrates the transformation of tensors as they pass through a DeepSeek-V4 decoder layer.

**Tensor Lifecycle in DeepSeek-V4 Layer**
```mermaid
sequenceDiagram
    participant P as ParallelState
    participant MHC as HyperConnection
    participant CSA as DeepseekV4CSAAttention
    participant MOE as DeepseekV4MoE

    Note over P, MOE: Input Tensor: [S, B, hc_mult, H]
    
    MHC->>CSA: Transpose to BSHD [B, S, H]
    CSA->>CSA: CompressedSparseAttention Kernel
    CSA->>MHC: Transpose back to SBHD [S, B, H]
    
    MHC->>MHC: Parallel Residual Accumulation
    
    MHC->>MOE: Gate & Dispatch (Hash or SigmoidTopK)
    MOE->>MOE: Routed Experts
    MOE->>MHC: Residual Update
    
    Note over P, MOE: Output Tensor: [S, B, hc_mult, H]
```
**Sources:** [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:131-168](), [experimental/lite/megatron/lite/primitive/modules/attention/csa.py:190-210](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py:20-40]()

## Pipeline Parallelism (PP) Layout
DeepSeek-V4 utilizes the `build_pipeline_chunk_layout` utility to distribute layers. It specifically supports MTP layers, which are typically placed on the final pipeline stage alongside the loss calculation [experimental/lite/megatron/lite/primitive/parallel/pp.py:162-174]().

*   **Auto-balancing:** The `_auto_layout` function balances `[Embedding, Decoders, MTP, Loss]` across available PP stages [experimental/lite/megatron/lite/primitive/parallel/pp.py:32-53]().
*   **MTP Placement:** The `has_mtp` flag in `PipelineChunkLayout` determines if a rank builds MTP prediction heads [experimental/lite/megatron/lite/primitive/parallel/pp.py:24-30]().

**Sources:** [experimental/lite/megatron/lite/primitive/parallel/pp.py:1-186](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:54-57]()

---

# Page: Kimi K2 & GLM-5 Models

# Kimi K2 & GLM-5 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/model/glm5/__init__.py](experimental/lite/megatron/lite/model/glm5/__init__.py)
- [experimental/lite/megatron/lite/model/glm5/config.py](experimental/lite/megatron/lite/model/glm5/config.py)
- [experimental/lite/megatron/lite/model/glm5/lite/__init__.py](experimental/lite/megatron/lite/model/glm5/lite/__init__.py)
- [experimental/lite/megatron/lite/model/glm5/lite/model.py](experimental/lite/megatron/lite/model/glm5/lite/model.py)
- [experimental/lite/megatron/lite/model/glm5/lite/protocol.py](experimental/lite/megatron/lite/model/glm5/lite/protocol.py)
- [experimental/lite/megatron/lite/model/kimi_k2/__init__.py](experimental/lite/megatron/lite/model/kimi_k2/__init__.py)
- [experimental/lite/megatron/lite/model/kimi_k2/config.py](experimental/lite/megatron/lite/model/kimi_k2/config.py)
- [experimental/lite/megatron/lite/model/kimi_k2/lite/__init__.py](experimental/lite/megatron/lite/model/kimi_k2/lite/__init__.py)
- [experimental/lite/megatron/lite/model/kimi_k2/lite/model.py](experimental/lite/megatron/lite/model/kimi_k2/lite/model.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/hca.py](experimental/lite/megatron/lite/primitive/modules/attention/hca.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/mhc.py](experimental/lite/megatron/lite/primitive/modules/attention/mhc.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/mla.py](experimental/lite/megatron/lite/primitive/modules/attention/mla.py)
- [experimental/lite/tests/unit/model/test_glm5_lite_static.py](experimental/lite/tests/unit/model/test_glm5_lite_static.py)
- [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py](experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py)

</details>



This section describes the architecture and implementation of the Kimi K2 (DeepSeek-V3) and GLM-5 (DeepSeek-V3.2) models within the Megatron Lite (`mlite`) framework. These models share a common structural foundation, including Multi-Token Prediction (MTP) and Mixture-of-Experts (MoE) components, but diverge in their attention mechanisms: Kimi K2 utilizes **Multi-Head Latent Attention (MLA)**, while GLM-5 employs **Dynamic Sparse Attention (DSA)**.

## Architecture Overview

Kimi K2 and GLM-5 are implemented as "lite" native models, inheriting a shared plumbing system for sequence-parallel (SP) operations, pipeline parallelism (PP), and distributed optimizer integration.

### Shared Components
- **MTP (Multi-Token Prediction):** Both models support MTP via the `MTPLossAutoScaler` and specific layer configurations [experimental/lite/megatron/lite/model/glm5/lite/model.py:45-45]().
- **MoE (Mixture-of-Experts):** Implemented using `SigmoidTopKRouter` and a combination of routed `Experts` and a `SharedExpert` [experimental/lite/megatron/lite/model/kimi_k2/lite/model.py:138-159]().
- **Layout:** The models primarily use the **SBHD** (`[Sequence, Batch, Head, Dimension]`) layout for internal transformer blocks, while the DSA primitive requires a batch-first shim [experimental/lite/megatron/lite/model/glm5/lite/model.py:110-122]().

### Model Differences
| Feature | Kimi K2 | GLM-5 |
| :--- | :--- | :--- |
| **Attention** | Multi-Head Latent Attention (MLA) | Dynamic Sparse Attention (DSA) |
| **TP Support** | Fully TP-capable | **TP=1 / ETP=1 constraint** due to DSA |
| **CP Mode** | Zigzag / THD | Native / Legacy Gather |
| **Indexer** | N/A | Dynamic Index Sharing across stages |

**Sources:** [experimental/lite/megatron/lite/model/glm5/lite/model.py:4-23](), [experimental/lite/megatron/lite/model/glm5/lite/protocol.py:4-15](), [experimental/lite/megatron/lite/model/kimi_k2/lite/model.py:182-205]()

---

## Dynamic Sparse Attention (DSA)

GLM-5 introduces DSA, which uses a dynamic indexer to select a subset of KV blocks. In `mlite`, this is implemented via the `DynamicSparseAttention` primitive and wrapped by `Glm5DSAAttention` to maintain compatibility with the SBHD transformer skeleton.

### DSA Index Sharing
To optimize performance, GLM-5 can share attention indices across layers. The `Glm5Config` determines if a layer builds a "full" indexer or uses a "shared" one from a previous layer [experimental/lite/megatron/lite/model/glm5/config.py:158-180]().

- **Full Indexer:** The layer computes its own Top-K indices for KV selection.
- **Shared Indexer:** The layer reuses indices computed by a designated source layer, reducing computation.

### DSA Context Parallelism (CP)
DSA supports a "native" CP mode that performs sequence-parallel all-gathers only for projected KV and indexer keys, rather than the full hidden state, to minimize communication overhead [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py:123-168]().

### Data Flow: SBHD to DSA Batch-First
The `Glm5DSAAttention` class acts as a shim, handling the necessary transpositions and rotary embedding generation.

```mermaid
graph TD
    subgraph "SBHD Space (Transformer Layer)"
        A["Input Tensor [S, B, H]"] --> B["Glm5DSAAttention.forward"]
    end

    subgraph "DSA Internal (Batch-First)"
        B --> C["Transpose [B, S, H]"]
        C --> D["build_rotary_embeddings"]
        D --> E["DynamicSparseAttention.forward"]
        E --> F["Sparse KV Lookup & Attention"]
    end

    subgraph "Output Reconstruction"
        F --> G["Transpose [S, B, H]"]
        G --> H["Residual Connection"]
    end
    
    style B stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [experimental/lite/megatron/lite/model/glm5/lite/model.py:110-122](), [experimental/lite/megatron/lite/model/glm5/config.py:66-87]()

---

## Multi-Token Prediction (MTP)

MTP allows the model to predict multiple future tokens simultaneously. This is implemented by adding additional prediction heads and managing the loss scaling across these heads.

### Implementation Details
- **Loss Scaling:** The `MTPLossAutoScaler` handles the contribution of MTP heads to the global loss [experimental/lite/megatron/lite/model/glm5/lite/model.py:45-45]().
- **Repeated Layers:** Configurable via `mtp_use_repeated_layer` to share weights between the main trunk and MTP heads [experimental/lite/megatron/lite/model/glm5/config.py:139-139]().

**Sources:** [experimental/lite/megatron/lite/model/glm5/config.py:137-139](), [experimental/lite/megatron/lite/model/glm5/lite/protocol.py:119-123]()

---

## SigmoidTopKRouter & MoE

Both models use a specialized router for Mixture-of-Experts layers.

### SigmoidTopKRouter Features
- **Pre-Softmax Scaling:** Uses sigmoid-based gating before selecting Top-K experts [experimental/lite/megatron/lite/model/kimi_k2/lite/model.py:138-146]().
- **Expert Bias:** Supports persistent expert biases to balance token distribution [experimental/lite/megatron/lite/model/kimi_k2/lite/model.py:145-145]().
- **Auxiliary Loss:** Integrates with `MoEAuxLossAutoScaler` for load balancing during training.

### MoE Forward Path
The MoE layer combines routed experts with a shared expert that processes all tokens.

```mermaid
graph LR
    subgraph "megatron.lite.primitive.modules"
        Input["Input [S, B, H]"] --> Router["SigmoidTopKRouter"]
        Input --> Shared["SharedExpert"]
        Router --> Dispatcher["TokenDispatcher.dispatch"]
        Dispatcher --> Experts["Experts (Routed)"]
        Experts --> Combine["TokenDispatcher.combine"]
        Combine --> Add["Sum"]
        Shared --> Add
        Add --> Output["Output [S, B, H]"]
    end

    style Router fill:none,stroke-dasharray: 5 5
    style Shared fill:none,stroke-dasharray: 5 5
```
**Sources:** [experimental/lite/megatron/lite/model/kimi_k2/lite/model.py:161-180]()

---

## Constraints and Parallelism

### TP=1 Constraint for GLM-5
Due to the implementation of the DSA kernels and index sharing logic, GLM-5 is strictly limited to `TP=1` and `ETP=1`. The model protocol explicitly validates this during initialization [experimental/lite/megatron/lite/model/glm5/lite/protocol.py:12-14]().

### Pipeline Parallelism (PP)
Both models support PP and VPP (Virtual Pipeline Parallelism). The pipeline boundaries are defined using `build_pipeline_chunk_layout`, allowing flexible allocation of layers across ranks [experimental/lite/megatron/lite/model/glm5/lite/model.py:58-58]().

### Context Parallelism (CP)
- **Kimi K2:** Supports standard CP modes including Zigzag.
- **GLM-5:** Implements a specialized `native` CP mode for DSA that optimizes data movement by only gathering necessary KV projections [experimental/lite/megatron/lite/model/glm5/lite/protocol.py:127-131]().

**Sources:** [experimental/lite/megatron/lite/model/glm5/lite/model.py:20-23](), [experimental/lite/megatron/lite/model/glm5/lite/protocol.py:147-180](), [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py:123-168]()

---

## Configuration and Registry

The models are registered in the Megatron Lite model registry, allowing them to be instantiated via the `mlite` runtime.

### Registry Mapping
- **Kimi K2:** Resolves from HF `model_type: "deepseek_v3"` or `deepseek_v3_2`.
- **GLM-5:** Resolves from HF `model_type: "glm_moe_dsa"` [experimental/lite/tests/unit/model/test_glm5_lite_static.py:135-139]().

### Key Configuration Parameters (`Glm5Config`)
- `q_lora_rank`, `kv_lora_rank`: Latent ranks for MLA/DSA.
- `index_topk_freq`: Frequency of full indexer updates in DSA.
- `first_k_dense_replace`: Number of initial layers that are dense (non-MoE).
- `num_nextn_predict_layers`: Number of MTP prediction heads.

**Sources:** [experimental/lite/megatron/lite/model/glm5/config.py:91-141](), [experimental/lite/tests/unit/model/test_glm5_lite_static.py:143-168]()

---

# Page: Primitive Layer

# Primitive Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/primitive/modules/__init__.py](experimental/lite/megatron/lite/primitive/modules/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa.py](experimental/lite/megatron/lite/primitive/modules/gqa.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa_utils.py](experimental/lite/megatron/lite/primitive/modules/gqa_utils.py)
- [experimental/lite/megatron/lite/primitive/modules/moe.py](experimental/lite/megatron/lite/primitive/modules/moe.py)
- [experimental/lite/megatron/lite/primitive/modules/mrope.py](experimental/lite/megatron/lite/primitive/modules/mrope.py)
- [experimental/lite/megatron/lite/primitive/parallel/linear.py](experimental/lite/megatron/lite/primitive/parallel/linear.py)
- [experimental/lite/megatron/lite/primitive/parallel/thd.py](experimental/lite/megatron/lite/primitive/parallel/thd.py)
- [experimental/lite/megatron/lite/primitive/transformer_engine.py](experimental/lite/megatron/lite/primitive/transformer_engine.py)

</details>



The **Primitive Layer** (`megatron.lite.primitive`) provides the reusable, model-agnostic building blocks that form the foundation of the Megatron Lite architecture. These components abstract hardware-specific optimizations (like custom CUDA kernels and Transformer Engine integrations) and distributed computing patterns (like 5D parallelism and MoE dispatching) into a clean API used by the [Model Implementations](#3).

By centralizing these primitives, Megatron Lite ensures that optimizations—such as FP8 support, context-parallel-aware attention, or fused kernels—are implemented once and shared across all supported model families (Qwen, DeepSeek, GLM, etc.).

### System Architecture Overview

The following diagram illustrates how Primitives serve as the bridge between raw hardware/library capabilities (CUDA, NCCL, Transformer Engine) and the high-level Model Layer.

**Primitive Layer Integration Map**
```mermaid
graph TD
    subgraph Model_Layer ["Model Layer (megatron.lite.models)"]
        Qwen["Qwen3/3.5"]
        DS4["DeepSeek-V4"]
        K2["Kimi K2"]
    end

    subgraph Primitive_Layer ["Primitive Layer (megatron.lite.primitive)"]
        PS["ParallelState"]
        Linear["Parallel Linear (TE/Vanilla)"]
        Attn["Attention Library (GQA, MLA, DSA)"]
        MoE["MoE Dispatcher & Experts"]
        Opt["Optimizers (FSDP2/DistOpt)"]
        Quant["Quantization (MXFP4/FP8)"]
    end

    subgraph Backend_Libs ["Backend Libraries"]
        TE["Transformer Engine"]
        NCCL["NCCL / torch.distributed"]
        Kernels["Custom CUDA Kernels"]
    end

    Qwen --> Attn
    Qwen --> MoE
    DS4 --> Linear
    DS4 --> PS
    K2 --> Attn
    
    Attn --> TE
    Attn --> Kernels
    MoE --> NCCL
    Linear --> TE
    PS --> NCCL
```
**Sources:** [experimental/lite/megatron/lite/primitive/modules/__init__.py:6-24](), [experimental/lite/megatron/lite/primitive/transformer_engine.py:12-30]()

---

### Parallelism Primitives
The parallelism subsystem manages the 5D parallel state (TP, PP, DP, CP, EP) and provides the core linear layers that handle tensor sharding. It includes `ParallelState` for group management and `ColumnParallelLinear` / `RowParallelLinear` for distributed GEMMs.

*   **ParallelState:** The source of truth for all process groups.
*   **Linear Layers:** Supports both **Transformer Engine (TE)** paths for high-performance FP8 training and **Vanilla** paths (using `torch.matmul`) for bit-for-bit parity with reference implementations [experimental/lite/megatron/lite/primitive/parallel/linear.py:21-34]().
*   **THD Support:** Utilities for handling "Packed" (variable length) sequences, specifically zigzag slicing for Context Parallelism [experimental/lite/megatron/lite/primitive/parallel/thd.py:17-31]().

For details, see [Parallelism Primitives](#4.1).

### Attention Modules
A library of model-agnostic attention primitives that support modern LLM architectures. These modules are designed to be "CP-aware," meaning they correctly handle sequence partitioning across Context Parallel ranks.

*   **GQAttention:** Grouped Query Attention with support for Multi-modal RoPE (MRoPE) [experimental/lite/megatron/lite/primitive/modules/gqa.py:44-70]().
*   **MLA/CSA/DSA:** Advanced attention mechanisms used in DeepSeek and Kimi models, featuring latent compression and sparse indexing.
*   **MRoPE:** Multimodal Rotary Position Embeddings for vision-language tasks [experimental/lite/megatron/lite/primitive/modules/mrope.py:15-31]().

For details, see [Attention Modules](#4.2).

### Mixture-of-Experts (MoE) Primitives
The MoE subsystem provides the building blocks for sparse models. It decouples routing logic from token dispatching and expert execution.

*   **Routers:** Implements `TopKRouter` and `SigmoidTopKRouter`.
*   **Dispatcher:** Handles token routing via NCCL `AllToAll` or optimized `DeepEP` paths [experimental/lite/megatron/lite/primitive/modules/moe.py:49-64]().
*   **Auxiliary Loss:** The `MoEAuxLossAutoScaler` ensures load balancing loss is correctly scaled during micro-batch orchestration [experimental/lite/megatron/lite/primitive/modules/moe.py:23-42]().

For details, see [Mixture-of-Experts (MoE) Primitives](#4.3).

### Optimizers
Megatron Lite supports two primary optimizer paths:
1.  **DistributedOptimizer:** A wrapper for Megatron-Core's optimizer that handles grad-element sharding.
2.  **FSDP2 Optimizer Suite:** A high-performance suite including `FP32AdamW` and `ChainedOptimizer`, featuring CPU offload and sharded gradient clipping.

For details, see [Optimizers](#4.4).

### Checkpoint & Weight I/O
This subsystem manages the lifecycle of model weights, including loading from HuggingFace, saving in distributed formats (DCP), and streaming weights across pipeline stages. It defines the `HFWeights` protocol used by all models for interoperability.

For details, see [Checkpoint & Weight I/O](#4.5).

### Quantization Primitives
Provides implementation for low-precision training and inference.
*   **MXFP4:** Support for Microscaling formats (E2M1 elements, E8M0 scales) with block size 32.
*   **Block-FP8:** Fine-grained FP8 quantization (E4M3) with 128x128 block scaling.

For details, see [Quantization Primitives](#4.6).

### Custom Kernels & Ops
The lowest level of the primitive layer, containing hand-written CUDA kernels and JIT-compiled operations for bottlenecks not covered by standard libraries.
*   **DSA Kernels:** Fused indexers for Dynamic Sparse Attention.
*   **Gated Delta Rule:** Custom ops for linear recurrence layers.
*   **SwiGLU JIT:** Fused activation kernels for MLP blocks.

For details, see [Custom Kernels & Ops](#4.7).

---

### Code Mapping: Primitives to Entities

The following diagram maps the logical primitive categories to their specific class implementations in the codebase.

**Primitive Entity Map**
```mermaid
graph LR
    subgraph Parallel_Linear ["parallel/linear.py"]
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
        VCPL["VanillaColumnParallelLinear"]
    end

    subgraph Attn_Modules ["modules/gqa.py & mrope.py"]
        GQA["GQAttention"]
        MR["MultimodalRotaryEmbedding"]
    end

    subgraph MoE_System ["modules/moe.py & dispatcher.py"]
        A2A["_AllToAll"]
        ALS["MoEAuxLossAutoScaler"]
        TD["TokenDispatcher"]
    end

    subgraph THD_Utils ["parallel/thd.py"]
        PTB["PackedTHDBatch"]
        PSP["PackedSeqParams"]
    end
```
**Sources:** [experimental/lite/megatron/lite/primitive/parallel/linear.py:170-180](), [experimental/lite/megatron/lite/primitive/modules/gqa.py:44-50](), [experimental/lite/megatron/lite/primitive/modules/moe.py:23-26](), [experimental/lite/megatron/lite/primitive/parallel/thd.py:17-27]()

---

# Page: Parallelism Primitives

# Parallelism Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py](experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py)
- [experimental/lite/megatron/lite/primitive/modules/__init__.py](experimental/lite/megatron/lite/primitive/modules/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/__init__.py](experimental/lite/megatron/lite/primitive/modules/attention/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/cp.py](experimental/lite/megatron/lite/primitive/modules/attention/cp.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/dsa.py](experimental/lite/megatron/lite/primitive/modules/attention/dsa.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa.py](experimental/lite/megatron/lite/primitive/modules/gqa.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa_utils.py](experimental/lite/megatron/lite/primitive/modules/gqa_utils.py)
- [experimental/lite/megatron/lite/primitive/parallel/cp.py](experimental/lite/megatron/lite/primitive/parallel/cp.py)
- [experimental/lite/megatron/lite/primitive/parallel/linear.py](experimental/lite/megatron/lite/primitive/parallel/linear.py)
- [experimental/lite/megatron/lite/primitive/parallel/mhc.py](experimental/lite/megatron/lite/primitive/parallel/mhc.py)
- [experimental/lite/megatron/lite/primitive/parallel/pp.py](experimental/lite/megatron/lite/primitive/parallel/pp.py)
- [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py](experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py)
- [experimental/lite/tests/unit/primitive/parallel/test_parallel_unit.py](experimental/lite/tests/unit/primitive/parallel/test_parallel_unit.py)

</details>



The Primitive Layer provides model-agnostic building blocks for distributed training. These primitives manage the complexity of 5D parallelism (TP, PP, DP, CP, EP) and handle sequence layouts like THD (packed) and SBHD (padded). The core of this system is `ParallelState`, which coordinates process groups and rank identities across all parallel dimensions.

## ParallelState Initialization

`ParallelState` is the central registry for communication groups. It is initialized via `init_parallel`, which partitions the global world into hierarchical groups for tensor, pipeline, context, expert, and data parallelism.

### Key Functionality
*   **Hierarchical Grouping**: Defines `tp_group`, `pp_group`, `cp_group`, `ep_group`, and `dp_group` [experimental/lite/megatron/lite/primitive/parallel/state.py:11-20]().
*   **Expert Parallelism**: Supports Expert Tensor Parallelism (ETP) through `etp_group` and `tp_ep_group` [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py:104-105]().
*   **Neighbor Discovery**: Tracks `pp_next_rank` and `pp_prev_rank` for pipeline P2P communication [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py:107-108]().

### Topology Mapping
The following diagram illustrates how a global rank is mapped to specific parallel identities within the `ParallelState` object.

**Parallel Identity Mapping**
```mermaid
graph TD
    subgraph "ParallelState (Code Entity)"
        PS["ParallelState Object"]
        PS --> TP["tp_rank / tp_group"]
        PS --> PP["pp_rank / pp_group"]
        PS --> CP["cp_rank / cp_group"]
        PS --> EP["ep_rank / ep_group"]
        PS --> DP["dp_rank / dp_group"]
    end

    subgraph "Communication Logic"
        init["init_parallel()"]
        init --> PS
    end

    subgraph "Pipeline Neighbors"
        PS --> Next["pp_next_rank"]
        PS --> Prev["pp_prev_rank"]
    end
```
**Sources:** [experimental/lite/megatron/lite/primitive/parallel/state.py:11-100](), [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py:73-109]()

---

## Parallel Linear Layers

Megatron Lite provides two primary parallel linear implementations: `ColumnParallelLinear` and `RowParallelLinear`. These layers handle weight sharding and communication (All-Reduce or Reduce-Scatter) automatically.

### Implementation Variants
1.  **TE-based**: Uses `transformer_engine` (TE) for fused operations and FP8 support [experimental/lite/megatron/lite/primitive/parallel/linear.py:170-185]().
2.  **Vanilla Matmul**: A `torch.matmul` implementation (`VanillaColumnParallelLinear`) used when bit-for-bit parity with standard PyTorch is required, avoiding TE-specific cuBLAS algorithm variations [experimental/lite/megatron/lite/primitive/parallel/linear.py:21-34]().

### Data Flow: ColumnParallelLinear (Sequence Parallel)
When `sequence_parallel=True`, the input is sharded across the TP dimension. The layer performs an `all_gather` on the input before the GEMM and a `reduce_scatter` on the gradient during backward [experimental/lite/megatron/lite/primitive/parallel/linear.py:63-74]().

**ColumnParallelLinear Data Flow**
```mermaid
sequenceDiagram
    participant In as "Input [S/TP, B, H]"
    participant AG as "All-Gather (TP Group)"
    participant GEMM as "Linear Weight [H, V/TP]"
    participant Out as "Output [S, B, V/TP]"

    In->>AG: Sequence Shard
    AG->>GEMM: Reconstructed Full Sequence [S, B, H]
    GEMM->>Out: Sharded Vocab/Hidden Output
```
**Sources:** [experimental/lite/megatron/lite/primitive/parallel/linear.py:63-108](), [experimental/lite/megatron/lite/primitive/parallel/linear.py:170-200]()

---

## Context Parallelism (CP) Utilities

Context Parallelism splits long sequences across the `cp_group`. Megatron Lite supports both **Contiguous** and **Zigzag** splitting patterns.

### Splitting Patterns
*   **Zigzag Split**: `zigzag_split_for_cp` divides the sequence into $2 \times CP$ chunks. Rank $i$ receives chunks $i$ and $(2 \times CP - 1 - i)$. This balances the causal mask workload [experimental/lite/megatron/lite/primitive/parallel/cp.py:12-26]().
*   **Contiguous Split**: `contiguous_slice_for_cp` simply partitions the sequence into $CP$ equal contiguous blocks [experimental/lite/megatron/lite/primitive/parallel/cp.py:92-102]().

### Layout Conversion
Kernels often require different layouts. `zigzag_to_contiguous_chunks` performs an all-to-all swap to move data from zigzag (workload balanced) to contiguous (memory linear) layouts [experimental/lite/megatron/lite/primitive/parallel/cp.py:172-180]().

**Sources:** [experimental/lite/megatron/lite/primitive/parallel/cp.py:12-43](), [experimental/lite/megatron/lite/primitive/parallel/cp.py:172-189](), [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py:111-128]()

---

## Pipeline Parallelism (PP) & P2P

Pipeline parallelism is managed through `PipelineChunkLayout`, which determines which layers, embeddings, and heads reside on which PP rank.

### Pipeline Layout & Folding
*   **Auto Layout**: `build_pipeline_chunk_layout` balances layers across stages, ensuring non-divisible layer counts are handled [experimental/lite/megatron/lite/primitive/parallel/pp.py:32-53]().
*   **MHC Folding**: For models using Multi-Head Hyper-Connection (mHC), the hidden state may be 4D `[B, S, hc_mult, H]`. Before crossing PP stage boundaries via P2P, `fold_mhc_hidden_for_pipeline` flattens these into 3D `[B, S, hc_mult * H]` to satisfy standard P2P buffer requirements [experimental/lite/megatron/lite/primitive/parallel/mhc.py:13-22]().
*   **Unfolding**: The receiving stage uses `unfold_mhc_hidden_from_pipeline` to restore the 4D stream [experimental/lite/megatron/lite/primitive/parallel/mhc.py:25-34]().

**Pipeline Communication Path**
```mermaid
graph LR
    subgraph "Stage N (PP Rank i)"
        LayerN["Transformer Layer"]
        Fold["fold_mhc_hidden_for_pipeline"]
    end

    subgraph "Communication"
        P2P["P2P Send/Recv"]
    end

    subgraph "Stage N+1 (PP Rank i+1)"
        Unfold["unfold_mhc_hidden_from_pipeline"]
        LayerN1["Transformer Layer"]
    end

    LayerN --> Fold
    Fold -- "3D Tensor" --> P2P
    P2P -- "3D Tensor" --> Unfold
    Unfold -- "4D Tensor" --> LayerN1
```
**Sources:** [experimental/lite/megatron/lite/primitive/parallel/pp.py:162-183](), [experimental/lite/megatron/lite/primitive/parallel/mhc.py:7-34]()

---

## Dynamic Shape Exchange for THD

For packed sequences (THD layout), the shape of tensors can change per microbatch. Megatron Lite supports dynamic shape exchange during P2P communication to handle these variations without padding to a global maximum.

### Implementation Details
*   **PackedSeqParams**: Encapsulates `cu_seqlens` and `max_seqlen` for a microbatch [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py:174-175]().
*   **CP-Local Splitting**: `split_packed_to_cp_local` allows slicing a packed THD tensor into CP-specific shards while respecting the sequence boundaries defined in `cu_seqlens` [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py:178-184]().

**Sources:** [experimental/lite/megatron/lite/primitive/modules/gqa.py:30-41](), [experimental/lite/tests/smoke/primitive/parallel/test_parallel_topologies_smoke.py:130-196]()

---

# Page: Attention Modules

# Attention Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py)
- [experimental/lite/megatron/lite/model/kimi_k2/lite/model.py](experimental/lite/megatron/lite/model/kimi_k2/lite/model.py)
- [experimental/lite/megatron/lite/primitive/modules/__init__.py](experimental/lite/megatron/lite/primitive/modules/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/csa.py](experimental/lite/megatron/lite/primitive/modules/attention/csa.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/hca.py](experimental/lite/megatron/lite/primitive/modules/attention/hca.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/mhc.py](experimental/lite/megatron/lite/primitive/modules/attention/mhc.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/mla.py](experimental/lite/megatron/lite/primitive/modules/attention/mla.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa.py](experimental/lite/megatron/lite/primitive/modules/gqa.py)
- [experimental/lite/megatron/lite/primitive/modules/gqa_utils.py](experimental/lite/megatron/lite/primitive/modules/gqa_utils.py)
- [experimental/lite/megatron/lite/primitive/parallel/linear.py](experimental/lite/megatron/lite/primitive/parallel/linear.py)
- [experimental/lite/tests/unit/primitive/modules/attention/test_csa_thd_cp.py](experimental/lite/tests/unit/primitive/modules/attention/test_csa_thd_cp.py)
- [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py](experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py)

</details>



The attention primitive library in Megatron Lite provides a collection of high-performance, model-agnostic attention mechanisms. These modules support various parallelism strategies, including Tensor Parallelism (TP), Context Parallelism (CP), and THD (packed sequence) layouts.

## 1. Grouped Query Attention (GQA)

The `GQAttention` module is a model-agnostic implementation of Grouped Query Attention that leverages Transformer Engine's `DotProductAttention` for optimized execution.

### Architecture and Data Flow
The module manages the full lifecycle of an attention block, including projection, normalization, rotary embeddings, and the core attention operation.

*   **Projections**: Uses `ColumnParallelLinear` for QKV projection and `RowParallelLinear` for the output projection [experimental/lite/megatron/lite/primitive/modules/gqa.py:99-112]().
*   **QKV Splitting**: Handles the logic for splitting a combined QKV tensor into separate Q, K, and V components, accounting for TP sharding and GQA groups [experimental/lite/megatron/lite/primitive/modules/gqa_utils.py:11-54]().
*   **Rotary Embeddings**: Integrates both standard `RotaryEmbedding` and `MultimodalRotaryEmbedding` (MRoPE) [experimental/lite/megatron/lite/primitive/modules/gqa.py:148-163]().

### Diagram: GQA Data Flow
The following diagram maps the logical flow of GQA to the specific code entities in `GQAttention`.

```mermaid
graph TD
    Input["Input Tensor [S, B, H]"] --> QKV_Proj["ColumnParallelLinear (qkv)"]
    QKV_Proj --> Split["split_grouped_qkvg_for_tp"]
    
    subgraph "Normalization & RoPE"
        Split --> Q_Norm["te.RMSNorm (q_norm)"]
        Split --> K_Norm["te.RMSNorm (k_norm)"]
        Q_Norm --> RoPE["_apply_rotary_pos_emb"]
        K_Norm --> RoPE
    end
    
    RoPE --> Core["te.DotProductAttention (core_attn)"]
    Core --> Out_Proj["RowParallelLinear (proj)"]
    Out_Proj --> Output["Output Tensor [S, B, H]"]

    style QKV_Proj stroke-dasharray: 5 5
    style Out_Proj stroke-dasharray: 5 5
```
**Sources:** [experimental/lite/megatron/lite/primitive/modules/gqa.py:44-190](), [experimental/lite/megatron/lite/primitive/modules/gqa_utils.py:29-54]()

---

## 2. Multi-head Latent Attention (MLA)

`MultiLatentAttention` implements the DeepSeek-style latent compression mechanism. It reduces the KV cache footprint by projecting keys and values into a low-rank latent space.

### Key Implementation Details
*   **Compression**: Uses `linear_q_down_proj` and `linear_kv_down_proj` to compress hidden states into latent vectors [experimental/lite/megatron/lite/primitive/modules/attention/mla.py:113-126]().
*   **Decoupled RoPE**: Separates the rotary-embedded part of the keys from the non-rotary part (`qk_nope_head_dim` vs `qk_rope_head_dim`) [experimental/lite/megatron/lite/primitive/modules/attention/mla.py:102-105]().
*   **CP Awareness**: Supports Context Parallelism by slicing and reconstructing tensors using `zigzag_slice_for_cp` or `split_packed_to_cp_local` depending on the layout [experimental/lite/megatron/lite/primitive/modules/attention/mla.py:29-36]().

**Sources:** [experimental/lite/megatron/lite/primitive/modules/attention/mla.py:74-208]()

---

## 3. Compressed Sparse Attention (CSA)

`CompressedSparseAttention` is the attention primitive used in DeepSeek-V4. It operates on a batch-first `[B, S, H]` layout and requires explicit `position_ids` [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:98-106]().

### Implementation Components
*   **Sequence Compressor**: The `CompressedSequenceCompressor` class handles the compression of sequences into blocks, supporting overlapping transforms [experimental/lite/megatron/lite/primitive/modules/attention/csa.py:154-189]().
*   **Kernels**: Reuses Megatron Core's differentiable kernels and CP row-mapping utilities, specifically `csa_sparse_attn` and `FusedCSAIndexerSparseAttnFromTopkFunc` [experimental/lite/megatron/lite/primitive/modules/attention/csa.py:13-33]().
*   **CP Layout**: Uses a contiguous CP layout where logical boundaries are handled via `cu_seqlens` [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py:34-47]().

**Sources:** [experimental/lite/megatron/lite/primitive/modules/attention/csa.py:1-189](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:98-128]()

---

## 4. Dynamic Sparse Attention (DSA)

DSA provides a sparse attention mechanism where the sparsity pattern is determined dynamically per-token. It is utilized in Kimi K2 and GLM-5 models.

### CP-Aware Forward Path
DSA implements a specialized native forward path for Context Parallelism:
1.  **Local Projection**: Inputs are projected to query and KV spaces locally [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py:130-139]().
2.  **Global KV Gathering**: Projected KV tensors are gathered across the CP group [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py:141-144]().
3.  **Sparse Computation**: The `_run_cp_sparse_segment` function executes the attention on the gathered KV pool using a causal mask that respects CP boundaries [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py:146-150]().

**Sources:** [experimental/lite/tests/unit/primitive/test_dsa_cp_native_unit.py:123-174](), [experimental/lite/megatron/lite/primitive/modules/attention/dsa.py:20-80]()

---

## 5. Hyper-Connection (HCA)

`HyperConnection` implements the Multi-Head Hyper-Connection (mHC) used in DeepSeek-V4 to manage parallel residual streams.

### Data Flow
*   **Pre-mix**: The module collapses the multiple hidden streams into a single stream for attention/FFN processing [experimental/lite/megatron/lite/primitive/modules/attention/hca.py:61-62]().
*   **Sinkhorn Iterations**: Uses Sinkhorn normalization to compute the mixing coefficients (`pre`, `post`, `comb`) for the residual connections [experimental/lite/megatron/lite/primitive/modules/attention/hca.py:9-30]().
*   **Post-mix**: The `post` static method applies the computed mixing weights to the sublayer output and the residual stream [experimental/lite/megatron/lite/primitive/modules/attention/hca.py:64-71]().

### Diagram: HCA Model-to-Code Mapping

```mermaid
graph LR
    subgraph "Model Space (DeepSeek-V4)"
        Residual["mHC Residual Stream"]
        Sublayer["Attention / FFN"]
    end

    subgraph "Code Entity Space (hca.py)"
        HC_Class["HyperConnection Class"]
        HC_Forward["forward()"]
        HC_Post["post()"]
        Sinkhorn["split_sinkhorn()"]
    end

    Residual --> HC_Forward
    HC_Forward --> Sinkhorn
    Sinkhorn --> HC_Post
    Sublayer --> HC_Post
    HC_Post --> Output["Updated Residual Stream"]

    HC_Forward -- "mixes = F.linear(xf, self.fn)" --> HC_Class
```
**Sources:** [experimental/lite/megatron/lite/primitive/modules/attention/hca.py:33-71](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py:15-21]()

---

## 6. Summary of Attention Primitives

| Module | Primary Model | Key Feature | File Path |
| :--- | :--- | :--- | :--- |
| `GQAttention` | Qwen / Llama | Optimized GQA with MRoPE | [experimental/lite/megatron/lite/primitive/modules/gqa.py]() |
| `MultiLatentAttention` | Kimi K2 / V3 | KV Cache Compression | [experimental/lite/megatron/lite/primitive/modules/attention/mla.py]() |
| `CompressedSparseAttention` | DeepSeek-V4 | Block-based sparsity | [experimental/lite/megatron/lite/primitive/modules/attention/csa.py]() |
| `DynamicSparseAttention` | GLM-5 | Token-level dynamic sparsity | [experimental/lite/megatron/lite/primitive/modules/attention/dsa.py]() |
| `HyperConnection` | DeepSeek-V4 | Multi-head residual mixing | [experimental/lite/megatron/lite/primitive/modules/attention/hca.py]() |

---

# Page: Mixture-of-Experts (MoE) Primitives

# Mixture-of-Experts (MoE) Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/miles/README.md](experimental/lite/examples/miles/README.md)
- [experimental/lite/examples/miles/miles_mlite/__init__.py](experimental/lite/examples/miles/miles_mlite/__init__.py)
- [experimental/lite/examples/miles/miles_mlite/launch.py](experimental/lite/examples/miles/miles_mlite/launch.py)
- [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh](experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py)
- [experimental/lite/megatron/lite/model/protocol_utils.py](experimental/lite/megatron/lite/model/protocol_utils.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py)
- [experimental/lite/megatron/lite/primitive/modules/dispatcher.py](experimental/lite/megatron/lite/primitive/modules/dispatcher.py)
- [experimental/lite/megatron/lite/primitive/modules/experts.py](experimental/lite/megatron/lite/primitive/modules/experts.py)
- [experimental/lite/megatron/lite/primitive/modules/router.py](experimental/lite/megatron/lite/primitive/modules/router.py)
- [experimental/lite/megatron/lite/primitive/modules/router_replay.py](experimental/lite/megatron/lite/primitive/modules/router_replay.py)
- [experimental/lite/megatron/lite/primitive/utils/moe.py](experimental/lite/megatron/lite/primitive/utils/moe.py)
- [experimental/lite/megatron/lite/runtime/backends/__init__.py](experimental/lite/megatron/lite/runtime/backends/__init__.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/router_replay.py](experimental/lite/megatron/lite/runtime/backends/mlite/router_replay.py)
- [experimental/lite/skills/application/miles.md](experimental/lite/skills/application/miles.md)
- [experimental/lite/tests/unit/model/test_cross_entropy_fusion_unit.py](experimental/lite/tests/unit/model/test_cross_entropy_fusion_unit.py)
- [experimental/lite/tests/unit/primitive/modules/test_attention_moe_unit.py](experimental/lite/tests/unit/primitive/modules/test_attention_moe_unit.py)
- [experimental/lite/tests/unit/primitive/modules/test_router_aux_loss_gate.py](experimental/lite/tests/unit/primitive/modules/test_router_aux_loss_gate.py)
- [experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py](experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py)
- [experimental/lite/tests/unit/primitive/test_router_replay_mask_unit.py](experimental/lite/tests/unit/primitive/test_router_replay_mask_unit.py)

</details>



The Mixture-of-Experts (MoE) subsystem provides reusable components for building sparse transformer models. It manages the lifecycle of a token from routing and dispatching to expert computation and recombination. The implementation supports standard **AllToAll** communication and the high-performance **DeepEP** backend for NVLink/RDMA environments.

## Architecture Overview

The MoE primitive layer is organized into three primary stages:
1.  **Routing**: Determining which experts should process each token using `TopKRouter` or `SigmoidTopKRouter`.
2.  **Dispatching**: Moving tokens across the Expert Parallel (EP) group using the `TokenDispatcher`.
3.  **Experts**: Executing expert computation using `GroupedLinear` layers and `SwiGLU` activations.

### Code Entity Map: MoE Data Flow

The following diagram maps the natural language MoE concepts to their specific code entities and data flow paths.

```mermaid
graph TD
    subgraph "Routing Layer"
        A["Input Tensor [S, H]"] --> B["TopKRouter / SigmoidTopKRouter"]
        B --> C["gate (nn.Linear)"]
        C --> D["topk_routing_with_score_function"]
        D --> E["scores, indices"]
    end

    subgraph "Dispatching Layer"
        E --> F["TokenDispatcher.dispatch()"]
        F --> G["_DeepEPDispatch (DeepEP Path)"]
        F --> H["_AllToAll (Standard Path)"]
        G --> I["Dispatched Tokens"]
        H --> I
    end

    subgraph "Expert Compute"
        I --> J["Experts.forward()"]
        J --> K["fc1 (te.GroupedLinear)"]
        K --> L["swiglu_with_probs"]
        L --> M["fc2 (te.GroupedLinear)"]
        M --> N["Expert Output"]
    end

    subgraph "Combining Layer"
        N --> O["TokenDispatcher.combine()"]
        O --> P["_DeepEPCombine / _AllToAll"]
        P --> Q["Final Output [S, H]"]
    end

    Sources: ["megatron/lite/primitive/modules/router.py:58-163"](), ["megatron/lite/primitive/modules/dispatcher.py:189-204"](), ["megatron/lite/primitive/modules/experts.py:71-122"]()
```

## Routers

Megatron Lite provides two main router implementations:

*   **`TopKRouter`**: Implements standard Softmax-based Top-K routing. It supports `moe_router_fusion` for optimized kernel execution via Transformer Engine [megatron/lite/primitive/modules/router.py:58-94]().
*   **`SigmoidTopKRouter`**: Implements Sigmoid-based routing, commonly used in DeepSeek-style architectures. It includes support for `expert_bias` and `routed_scaling_factor` [megatron/lite/primitive/modules/router.py:166-210]().

### Auxiliary Loss Handling
Load balancing is managed via `MoEAuxLossAutoScaler`, which attaches the auxiliary loss gradient to the main hidden states during the backward pass [megatron/lite/primitive/modules/moe.py:12-25](). The loss is calculated using `switch_load_balancing_loss_func`, which supports both native PyTorch and fused TE implementations [megatron/lite/primitive/utils/moe.py:59-86]().

**Sources:** [megatron/lite/primitive/modules/router.py:58-210](), [megatron/lite/primitive/utils/moe.py:59-86]()

## Token Dispatcher

The `TokenDispatcher` handles the movement of tokens between the local rank and the ranks owning the assigned experts.

| Feature | AllToAll Path | DeepEP Path |
| :--- | :--- | :--- |
| **Communication** | `torch.distributed.all_to_all` | `deep_ep.Buffer.dispatch/combine` |
| **Permutation** | Manual `permute` / `unpermute` | Fused in kernel |
| **Async** | Synchronous | Supports `async_finish` & `EventOverlap` |
| **Use Case** | General TCP/NCCL | NVLink / RDMA (DeepSeek-V3/V4) |

The dispatcher determines the layout using `num_tokens_per_expert` and manages the permutation of hidden states to group tokens by expert ID before communication [megatron/lite/primitive/modules/dispatcher.py:189-240]().

**Sources:** [megatron/lite/primitive/modules/dispatcher.py:1-240](), [megatron/lite/primitive/utils/moe.py:89-157]()

## Experts and ETP

The `Experts` class implements the compute logic for a set of local experts.

*   **Grouped GEMM**: Uses `te.GroupedLinear` to process multiple experts in a single call, significantly improving throughput over sequential `nn.Linear` calls [megatron/lite/primitive/modules/experts.py:88-101]().
*   **Expert Tensor Parallelism (ETP)**: When `etp_size > 1`, the intermediate dimension of experts is sharded across the ETP group. An All-Reduce is performed via `_AllReduceETP` to synchronize results [megatron/lite/primitive/modules/experts.py:57-69](), [megatron/lite/primitive/modules/experts.py:86-91]().
*   **SwiGLU Fusion**: Activations are processed via `swiglu_with_probs`, which applies the SiLU gating and scales by router probabilities in a single operation [megatron/lite/primitive/modules/experts.py:40-55]().

**Sources:** [megatron/lite/primitive/modules/experts.py:40-101](), [megatron/lite/primitive/modules/experts.py:136-190]()

## Router Replay (R2/R3)

Router Replay is a specialized mechanism for RLHF (e.g., GRPO) where expert decisions made during the Rollout phase must be exactly replicated during the Learn phase to ensure mathematical consistency.

### Replay State Machine
The `RouterReplay` class manages a global state of `RouterReplayAction`:
1.  **RECORD**: Captures indices during forward pass.
2.  **REPLAY_FORWARD**: Overrides router indices with provided `target_topk_idx`.
3.  **REPLAY_BACKWARD**: Matches indices during re-computation for activation checkpointing [megatron/lite/primitive/modules/router_replay.py:54-137]().

### Causal Masking
`build_r3_replay_mask` ensures that only causal rows affecting the response log probabilities are replayed. The final token of a response (which has no predicted next-token route in rollout) is excluded [megatron/lite/primitive/modules/router_replay.py:19-51]().

```mermaid
graph LR
    subgraph "RouterReplay.apply()"
        IN["Native Probs/Indices"] --> ACT{"Action?"}
        ACT -- "RECORD" --> REC["Store Indices"]
        ACT -- "REPLAY" --> MASK["Apply Causal Mask"]
        MASK --> SUB["Substitute Indices"]
        SUB --> GAT["Gather Live Scores"]
        GAT --> OUT["Replayed Scores/Indices"]
    end
    
    Sources: ["megatron/lite/primitive/modules/router_replay.py:138-175"]()
```

**Sources:** [megatron/lite/primitive/modules/router_replay.py:1-175](), [megatron/lite/model/protocol_utils.py:127-175]()

## Shared Expert

Models like Qwen3 MoE and DeepSeek-V4 utilize a **SharedExpert** (or `shared_experts`) which is a dense MLP processed in parallel with the routed experts. The output of the `TokenDispatcher.combine()` is summed with the `shared_experts` output [megatron/lite/model/deepseek_v4/lite/moe.py:100-102]().

**Sources:** [megatron/lite/model/deepseek_v4/lite/moe.py:43-52](), [megatron/lite/model/deepseek_v4/lite/moe.py:100-102]()

---

# Page: Optimizers

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/primitive/modules/mtp.py](experimental/lite/megatron/lite/primitive/modules/mtp.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/__init__.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/__init__.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/optimizer.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/optimizer.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py)
- [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py](experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py)
- [experimental/lite/megatron/lite/primitive/parallel/state.py](experimental/lite/megatron/lite/primitive/parallel/state.py)
- [experimental/lite/tests/unit/primitive/optimizers/fsdp2/test_fsdp2_offload_gpu.py](experimental/lite/tests/unit/primitive/optimizers/fsdp2/test_fsdp2_offload_gpu.py)
- [experimental/lite/tests/unit/primitive/optimizers/test_dist_opt_validation.py](experimental/lite/tests/unit/primitive/optimizers/test_dist_opt_validation.py)

</details>



Megatron Lite provides two primary optimizer backends to handle distributed training states: a wrapper for the **Megatron-Core DistributedOptimizer** and a custom **FSDP2 optimizer suite**. These backends manage parameter sharding, gradient clipping, and state offloading across the 5D parallelism domains.

## Megatron-Core DistributedOptimizer Wrapper

The `megatron_wrap.py` module integrates the Megatron-Core (MCore) optimizer stack. It handles the wrapping of model chunks into `DistributedDataParallel` (DDP) and ensures that optimizer states are sharded according to the model's parallel topology.

### Initialization Flow
The `build_dist_opt_stack` function is the entry point for configuring the MCore stack. It performs the following steps:
1.  **Validation**: Ensures configuration consistency, such as requiring `pp > 1` if `vpp > 1` is enabled [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:16-20]().
2.  **Parallel State Alignment**: If `deterministic` mode is requested, it initializes or validates the MCore global `parallel_state` to match the Megatron Lite `ParallelState` [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:30-60]().
3.  **DDP Wrapping**: Wraps model chunks in `megatron.core.distributed.DistributedDataParallel`. It marks parameters with specific attributes (e.g., `.allreduce` for dense params) to inform the optimizer how to shard gradients [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:155-173]().
4.  **Optimizer Construction**: Builds a `CoreOptimizerConfig` and returns the final Megatron optimizer via `get_megatron_optimizer` [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:63-104]().

### Data Flow: Megatron-Core Wrap
```mermaid
graph TD
    subgraph "Megatron Lite Runtime"
        ModelChunks["Model Chunks (nn.Module)"]
        EngineCfg["MegatronLiteConfig"]
    end

    subgraph "megatron_wrap.py"
        Validate["validate_dist_opt_config"]
        MarkAttrs["_mark_dist_opt_parallel_attrs"]
        WrapDDP["DistributedDataParallel (MCore)"]
        BuildOpt["get_megatron_optimizer"]
    end

    EngineCfg --> Validate
    ModelChunks --> MarkAttrs
    MarkAttrs --> WrapDDP
    WrapDDP --> BuildOpt
    BuildOpt --> FinalOpt["DistributedOptimizer"]
```
**Sources:** [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:107-177](), [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:63-104]()

---

## FSDP2 Optimizer Suite

The FSDP2 suite is designed for use with PyTorch's `fully_shard` (FSDP2) and `DTensor` primitives. It provides specialized implementations for AdamW, gradient clipping, and CPU offloading.

### FP32AdamW and Master Parameters
`FP32AdamW` maintains master parameters in `float32` even when the model weights are in `bfloat16`. This is critical for maintaining precision during long-running training sessions.

*   **Master Parameter Management**: Master weights are initialized by cloning model parameters into `float32` [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py:163-173]().
*   **DTensor Awareness**: The optimizer uses `to_local_tensor` to operate directly on the local shards of `DTensors`, avoiding reconstruction overhead that can cause sizing errors on unevenly sharded meshes [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py:35-42](), [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py:68-73]().
*   **CPU Update**: Supports performing the optimizer update on CPU by moving master states and performing calculations there, which is useful for memory-constrained environments [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py:164-166]().

### Sharded Gradient Clipping
The FSDP2 backend implements sharded gradient norm calculation that is aware of `DTensor` placements.

1.  **Local Sum**: Calculates the local squared sum of gradients on each rank [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py:187-192]().
2.  **DTensor Reduction**: For `DTensors`, it reduces scalars across mesh dimensions that are not replicated [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py:45-48]().
3.  **Global Norm**: Aggregates sums across Pipeline Parallel (`pp_group`) and Expert Parallel groups to get the true global norm [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py:79-81]().

### CPU Offload State Management
The `OffloadedStateEntry` dataclass and associated helpers allow moving optimizer states (moments) to CPU memory during the forward/backward pass and fetching them back to GPU for the optimizer step.

*   **`move_optimizer_state_to_cpu`**: Captures `DTensor` metadata (mesh, placements, global shape) so the sharded state can be perfectly reconstructed when reloaded [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py:30-65]().
*   **`move_offloaded_optimizer_state_to_device`**: Uses `dtensor_from_local` to restore sharded states to the GPU with original sharding properties [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py:67-97]().

### Code Entity Space: FSDP2 Implementation
```mermaid
graph LR
    subgraph "Optimizer Interface"
        FSDP2Opt["FSDP2Optimizer (Class)"]
    end

    subgraph "Core Logic (adamw.py)"
        FP32AdamW["FP32AdamW (Class)"]
        ToLocal["to_local_tensor (Fn)"]
        Chained["ChainedOptimizer (Class)"]
    end

    subgraph "Grad Logic (grad_clip.py)"
        ShardedNorm["sharded_grad_norm (Fn)"]
        ClipGrads["clip_grads_with_sharded_norm_ (Fn)"]
    end

    subgraph "Offload Logic (state.py)"
        OffloadEntry["OffloadedStateEntry (Dataclass)"]
        MoveToCPU["move_optimizer_state_to_cpu (Fn)"]
    end

    FSDP2Opt --> FP32AdamW
    FSDP2Opt --> ShardedNorm
    FSDP2Opt --> MoveToCPU
    FP32AdamW --> ToLocal
    ShardedNorm --> ClipGrads
```
**Sources:** [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/optimizer.py:57-80](), [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py:117-140](), [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py:56-63](), [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py:18-28]()

---

## Optimizer Backend Comparison

| Feature | Megatron-Core Wrapper | FSDP2 Optimizer |
| :--- | :--- | :--- |
| **Primary Target** | TP/PP/DP (Legacy/MCore) | FSDP2 / DTensor |
| **Parameter Sharding** | Bucket-based DDP | DTensor-based `fully_shard` |
| **Precision** | Master weights in BF16/FP32 | Explicit FP32 Master Weights |
| **Offloading** | MCore native offload | `OffloadedStateEntry` based |
| **Expert Support** | EP/ETP aware | EP/Expert-sharded aware |

**Sources:** [experimental/lite/megatron/lite/primitive/optimizers/megatron_wrap.py:77-91](), [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/optimizer.py:68-75](), [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py:117-129]()

---

# Page: Checkpoint & Weight I/O

# Checkpoint & Weight I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py](experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py](experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/kimi_k2/lite/protocol.py](experimental/lite/megatron/lite/model/kimi_k2/lite/protocol.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/protocol.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/protocol.py)
- [experimental/lite/megatron/lite/primitive/ckpt/__init__.py](experimental/lite/megatron/lite/primitive/ckpt/__init__.py)
- [experimental/lite/megatron/lite/primitive/ckpt/dcp.py](experimental/lite/megatron/lite/primitive/ckpt/dcp.py)
- [experimental/lite/megatron/lite/primitive/ckpt/distckpt.py](experimental/lite/megatron/lite/primitive/ckpt/distckpt.py)
- [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py](experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py)
- [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_probe.py](experimental/lite/megatron/lite/primitive/ckpt/weight_sync_probe.py)
- [experimental/lite/skills/primitive/checkpoint/distckpt.md](experimental/lite/skills/primitive/checkpoint/distckpt.md)
- [experimental/lite/tests/smoke/workflows/checkpoint/test_save_load_export_smoke.py](experimental/lite/tests/smoke/workflows/checkpoint/test_save_load_export_smoke.py)
- [experimental/lite/tests/unit/model/test_hf_save_protocol_contract.py](experimental/lite/tests/unit/model/test_hf_save_protocol_contract.py)
- [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_gpu.py](experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_gpu.py)
- [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_stream_load.py](experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_stream_load.py)
- [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_streaming.py](experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_streaming.py)
- [experimental/lite/tests/unit/primitive/ckpt/test_weight_sync_fingerprint.py](experimental/lite/tests/unit/primitive/ckpt/test_weight_sync_fingerprint.py)

</details>



The Megatron Lite checkpoint subsystem manages the lifecycle of model weights across three primary domains: high-performance distributed training (DCP), industry-standard interoperability (HF/Safetensors), and runtime weight synchronization (Probing/Fingerprinting).

## 1. HFWeights Protocol & Safetensors I/O

The `HFWeights` protocol defines the contract for converting between Megatron Lite's internal native tensors (often fused for performance, e.g., QKV or Gate+Up) and HuggingFace-compatible formats.

### Core Protocol Contract
Models must implement the `HFWeights` protocol to support loading and exporting. The implementation is strictly mathematical and does not perform distributed communication [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:115-165]().

| Method | Role |
| :--- | :--- |
| `weight_map()` | Maps native param names to lists of HF names (supporting concatenation) [121-123](). |
| `hf_to_native()` | Merges HF tensors into a single native tensor (e.g., QKV fusion) [125-129](). |
| `native_to_hf()` | Splits a native tensor back into multiple HF-compliant tensors [131-135](). |
| `tp_spec()` | Returns `(split_dim, type)` for Tensor Parallel sharding [137-139](). |
| `qkv_spec()` | Provides GQA metadata for independent sharding of Q, K, and V [141-147](). |

### SafeTensorReader
The `SafeTensorReader` class provides efficient, memory-mapped access to HF checkpoints. It uses an `ExitStack` to manage multiple lazy `mmap` handles across shard files, ensuring handles are closed only when the context exits [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:172-198]().

### Weight Export Flow
The `export_hf_weights` function orchestrates a streaming export process. It gathers shards across Pipeline Parallel (PP), Tensor Parallel (TP), and Expert Parallel (EP) ranks into a consolidated CPU or GPU memory buffer [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:532-628]().

**Diagram: HF Export Data Flow**
```mermaid
graph TD
    subgraph "Parallel Ranks"
        R0["Rank 0 (TP0, EP0)"]
        R1["Rank 1 (TP1, EP1)"]
    end

    R0 -- "Local Shard" --> BG["Bucket Gather"]
    R1 -- "Local Shard" --> BG
    
    BG -- "All-Gather (TP/EP)" --> AG["Materialized Native Tensor"]
    AG -- "native_to_hf()" --> HF["HF Tensors"]
    
    HF -- "PP Stream (all_gather_object)" --> R0_Only["Rank 0 Consolidation"]
    R0_Only -- "SafeTensorWriter" --> Disk[".safetensors"]

    Sources["Sources: experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:532-628"]
```

Sources: [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:1-165](), [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:172-198]()

---

## 2. Distributed Checkpointing (DCP) Bridge

For training persistence, Megatron Lite leverages the `torch.distributed.checkpoint` (DCP) framework combined with a bridge to `Megatron-Core`.

### Sharded State Management
The system uses `ShardedTensor` to describe how parameters are distributed across the 5D parallel mesh. The `attach_model_sharded_state_dict` function monkey-patches model chunks with a `sharded_state_dict` method that understands MLite's `ParallelState` [experimental/lite/megatron/lite/primitive/ckpt/distckpt.py:32-46]().

### dist_opt Integration
When using the `DistributedOptimizer`, MLite routes checkpointing through `save_dist_opt_checkpoint`. This ensures that optimizer states (like Adam moments) are correctly sharded and aligned with model parameters [experimental/lite/megatron/lite/primitive/ckpt/distckpt.py:61-92]().

**Key Functions:**
* `save_training_checkpoint`: High-level entry point that detects if `dist_opt` or standard DCP should be used [experimental/lite/megatron/lite/primitive/ckpt/dcp.py:34-97]().
* `_build_meshes`: Constructs `DeviceMesh` objects for both dense and expert parameters to handle EP sharding [experimental/lite/megatron/lite/primitive/ckpt/dcp.py:214-230]().

Sources: [experimental/lite/megatron/lite/primitive/ckpt/distckpt.py:1-92](), [experimental/lite/megatron/lite/primitive/ckpt/dcp.py:34-170]()

---

## 3. Model-Specific Implementations

Every model architecture provides its own weight mapping logic via a `WeightSpec` or `checkpoint.py` module.

### Qwen3 / DeepSeek-V4 Logic
* **DeepSeek-V4**: Handles CSA (Compressed Sparse Attention) and mHC (Multi-Head Hyper-Connection) mappings. Native names like `self_attn.sinks` map to HF `attn.attn_sink` [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:104-120]().
* **Kimi K2 / GLM-5**: These models share a structural similarity in MoE and MTP (Multi-Token Prediction) layouts. GLM-5 specifically adapts the attention mapping for the `DynamicSparseAttention` primitive [experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py:1-22]().

### Placement Functions
Models define a `PLACEMENT_FN` to instruct DCP on how to shard tensors. For example, in MoE models, `fc1` weights are sharded by `Shard(0)` across the EP mesh, while replicated parameters use `Replicate()` [experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py:20-45]().

Sources: [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:72-136](), [experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py:20-45]()

---

## 4. Weight Sync & Fingerprinting

To ensure correctness during runtime weight updates (e.g., in RLHF rollout-to-actor synchronization), MLite includes a diagnostic probing system.

### Weight Sync Probe
The `WeightSyncProbe` (accessed via `get_weight_sync_probe`) measures the latency and throughput of `d2h` (Device-to-Host) transfers and `ep_gather` operations [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:57-80]().

### Fingerprinting
The system can generate SHA256 fingerprints of model weights. This is used in `correctness.py` and smoke tests to verify that a loaded checkpoint is bit-identical to the source or that a weight sync successfully updated all ranks [experimental/lite/tests/unit/primitive/ckpt/test_weight_sync_fingerprint.py]().

**Diagram: Checkpoint Subsystem Entities**
```mermaid
classDiagram
    class HFWeights {
        <<interface>>
        +weight_map()
        +hf_to_native()
        +native_to_hf()
        +tp_spec()
    }
    class SafeTensorReader {
        +get_tensor()
        +has_tensor()
    }
    class distckpt {
        +attach_model_sharded_state_dict()
        +save_dist_opt_checkpoint()
    }
    class dcp {
        +save_training_checkpoint()
        +load_training_checkpoint()
    }

    HFWeights <|.. Qwen35WeightSpec
    HFWeights <|.. DeepseekV4WeightSpec
    SafeTensorReader --* HFWeights : uses
    dcp --* distckpt : delegates to
    dcp --* ParallelState : requires

    Sources["Sources: experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py, experimental/lite/megatron/lite/primitive/ckpt/distckpt.py"]
```

Sources: [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:36-87](), [experimental/lite/megatron/lite/primitive/ckpt/distckpt.py:32-46]()

---

# Page: Quantization Primitives

# Quantization Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/verl/QAT.md](experimental/lite/examples/verl/QAT.md)
- [experimental/lite/examples/verl/scripts/run_qwen3moe_mxfp4_qat.sh](experimental/lite/examples/verl/scripts/run_qwen3moe_mxfp4_qat.sh)
- [experimental/lite/examples/verl/sitecustomize.py](experimental/lite/examples/verl/sitecustomize.py)
- [experimental/lite/examples/verl/verl_mlite/compat.py](experimental/lite/examples/verl/verl_mlite/compat.py)
- [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py](experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py)
- [experimental/lite/megatron/lite/primitive/quantization/__init__.py](experimental/lite/megatron/lite/primitive/quantization/__init__.py)
- [experimental/lite/megatron/lite/primitive/quantization/block_fp8.py](experimental/lite/megatron/lite/primitive/quantization/block_fp8.py)
- [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py](experimental/lite/megatron/lite/primitive/quantization/mxfp4.py)
- [experimental/lite/tests/unit/model/qwen3_5/test_checkpoint_load_spec.py](experimental/lite/tests/unit/model/qwen3_5/test_checkpoint_load_spec.py)
- [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_fp8_scale.py](experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_fp8_scale.py)
- [experimental/lite/tests/unit/primitive/quantization/test_block_fp8_roundtrip.py](experimental/lite/tests/unit/primitive/quantization/test_block_fp8_roundtrip.py)
- [experimental/lite/tests/unit/primitive/test_mxfp4_modelopt_parity_unit.py](experimental/lite/tests/unit/primitive/test_mxfp4_modelopt_parity_unit.py)

</details>



The Megatron Lite quantization library provides high-performance, deployment-aligned primitives for weight-only Quantization-Aware Training (QAT) and checkpoint serialization. It focuses on bit-accurate parity with deployment engines (e.g., vLLM, ModelOpt) to ensure that the quantization error learned during training matches the distortion produced in production.

### Core Implementation Philosophy
*   **ModelOpt Parity**: MXFP4 numerics are strictly locked to `nvidia-modelopt` behavior to prevent training/deployment mismatch [experimental/lite/tests/unit/primitive/test_mxfp4_modelopt_parity_unit.py:9-18]().
*   **Parameter Preservation**: Training uses `torch.nn.utils.parametrize` to maintain a high-precision BF16 master weight while injecting fake-quantization logic into the forward pass [experimental/lite/examples/verl/QAT.md:69-73]().
*   **Format Diversity**: Supports MXFP4, Block-FP8, and standard integer (Int8/Int4) formats [experimental/lite/megatron/lite/primitive/quantization/qat.py:28-42]().

---

### MXFP4 (Microscaling FP4)

MXFP4 implementation in Megatron Lite follows the OCP (Open Compute Project) specification using E2M1 elements and E8M0 shared scales.

#### Key Numerics
*   **Block Size**: Fixed at 32 elements [megatron/lite/primitive/quantization/mxfp4.py:30]().
*   **E8M0 Scale**: The scale exponent $e$ is calculated as $\lceil \max(\log_2(\frac{amax}{6}), -127) \rceil$ [megatron/lite/primitive/quantization/mxfp4.py:43-52](). This rule ensures the block maximum is never saturated, unlike the OCP Alg. 1 floor-based approach [megatron/lite/primitive/quantization/mxfp4.py:54-59]().
*   **E2M1 Rounding**: Implements **round-down on ties** to match ModelOpt's `cast_fp4` behavior [megatron/lite/primitive/quantization/mxfp4.py:76-81]().

#### MXFP4 Data Flow
The following diagram illustrates the transformation from high-precision weights to packed MXFP4 storage.

**Diagram: MXFP4 Quantization Pipeline**
```mermaid
graph TD
    subgraph "Input Space (BF16/FP32)"
        W["Weight Tensor [..., N]"]
    end

    subgraph "mx_shared_scale_exponent [mxfp4.py:43]"
        B["Block amax (N/32)"] --> SE["Scale Exponent 'e'"]
        SE --> S["Scale 2^e"]
    end

    subgraph "e2m1_round_index [mxfp4.py:76]"
        W --> NORM["Normalize: W / 2^e"]
        NORM --> RI["Round to E2M1 Index (0-7)"]
        RI --> SIGN["Inject Sign Bit"]
    end

    subgraph "Packed Output"
        SIGN --> NIB["4-bit Nibbles"]
        NIB --> PACK["quantize_mxfp4 [mxfp4.py:120]"]
        PACK --> PW["Packed int8 [..., N/2]"]
        SE --> PS["Scale float8_e8m0fnu"]
    end

    Sources["Sources: megatron/lite/primitive/quantization/mxfp4.py:43-131"]
```

**Sources:** [megatron/lite/primitive/quantization/mxfp4.py:30-131](), [experimental/lite/tests/unit/primitive/test_mxfp4_modelopt_parity_unit.py:9-38]()

---

### Block-FP8

Block-FP8 provides 2D block-based quantization using the E4M3 format. It is primarily used for routed experts in models like DeepSeek-V4 [experimental/lite/tests/unit/primitive/quantization/test_block_fp8_roundtrip.py:6-8]().

*   **Block Shape**: Defaults to 128x128 blocks [megatron/lite/primitive/quantization/block_fp8.py:39]().
*   **Scale Formats**: Supports `float32` or `e8m0` (UE8M0) scales [megatron/lite/primitive/quantization/block_fp8.py:10]().
*   **Saturation**: Elements are clamped to the E4M3 maximum (448.0) before conversion [megatron/lite/primitive/quantization/block_fp8.py:67]().

| Feature | MXFP4 | Block-FP8 |
| :--- | :--- | :--- |
| **Element Format** | E2M1 (4-bit) | E4M3 (8-bit) |
| **Block Size** | 32 (1D) | 128x128 (2D) |
| **Scale Format** | E8M0 | float32 or E8M0 |
| **Primary Use** | General QAT / Deployment | DeepSeek-V4 Experts |

**Sources:** [megatron/lite/primitive/quantization/block_fp8.py:10-68](), [experimental/lite/tests/unit/primitive/quantization/test_block_fp8_roundtrip.py:25-32]()

---

### QAT Fake Quantization

QAT is implemented via the `WeightFakeQuant` class, which acts as a `torch.nn.utils.parametrize` hook.

#### QATSpec Configuration
The `QATSpec` dataclass controls the behavior of the fake quantizer [megatron/lite/primitive/quantization/qat.py:28-42]():
*   `enabled`: Explicit opt-in for quantization.
*   `format`: `int8`, `int4`, `fp8_e4m3`, or `mxfp4`.
*   `ignore_patterns`: List of module names (e.g., `lm_head`, `embedding`) to exclude from quantization to maintain accuracy [experimental/lite/examples/verl/QAT.md:52-57]().

#### Data Flow and Gradients
During training, `fake_quantize_weight` is called in the forward pass. It performs a round-trip (quantize then dequantize) to simulate quantization noise while using the **Straight-Through Estimator (STE)** to pass gradients back to the high-precision master weight [experimental/lite/examples/verl/QAT.md:84-89]().

**Diagram: QAT Code Entity Relationship**
```mermaid
graph LR
    subgraph "Configuration"
        QS["QATSpec [qat.py:28]"]
    end

    subgraph "Parametrization"
        WFQ["WeightFakeQuant [qat.py:650]"]
        WFQ -- "calls" --> FQW["fake_quantize_weight [qat.py:612]"]
    end

    subgraph "Format Logic"
        FQW -- "if mxfp4" --> MFQ["_mxfp4_fake_quantize_weight [qat.py:557]"]
        FQW -- "if fp8" --> FFQ["_fp8_fake_quantize_weight [qat.py:535]"]
    end

    subgraph "Checkpointing"
        QW["quantize_weight [qat.py:726]"] -- "returns" --> RD["Resync Dict: qweight/scale/format"]
    end

    QS --> WFQ
    Sources["Sources: megatron/lite/primitive/quantization/qat.py:28-745"]
```

**Sources:** [megatron/lite/primitive/quantization/qat.py:28-745](), [experimental/lite/examples/verl/QAT.md:1-65]()

---

### ResyncFormat and Export

For deployment, Megatron Lite provides the `ResyncFormat` (implicitly defined by the return value of `quantize_weight`) to export weights in a format compatible with vLLM's `compressed-tensors` [experimental/lite/examples/verl/QAT.md:91-103]().

#### Export Target Structure
When `quantize_weight` is called for MXFP4, it returns a dictionary:
*   `qweight`: `uint8` tensor containing E2M1 nibbles.
*   `scale`: `uint8` tensor containing E8M0 exponents.
*   `format`: The string `"mxfp4"`.

#### SafeTensor Integration
The `SafeTensorReader` in the checkpointing layer handles dequantizing these formats when loading back into a high-precision model for validation or further training [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:28-34](). It specifically looks for `weight_scale_inv` or `scale` suffixes to automatically apply descaling during load [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_fp8_scale.py:19-34]().

**Sources:** [megatron/lite/primitive/quantization/qat.py:726-745](), [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:28-34](), [experimental/lite/examples/verl/QAT.md:91-99]()

---

# Page: Custom Kernels & Ops

# Custom Kernels & Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/primitive/kernels/__init__.py](experimental/lite/megatron/lite/primitive/kernels/__init__.py)
- [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py](experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py)
- [experimental/lite/megatron/lite/primitive/kernels/grouped_gemm.py](experimental/lite/megatron/lite/primitive/kernels/grouped_gemm.py)
- [experimental/lite/megatron/lite/primitive/kernels/jit.py](experimental/lite/megatron/lite/primitive/kernels/jit.py)
- [experimental/lite/megatron/lite/primitive/kernels/swiglu.py](experimental/lite/megatron/lite/primitive/kernels/swiglu.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/__init__.py](experimental/lite/megatron/lite/primitive/modules/attention/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/dsa.py](experimental/lite/megatron/lite/primitive/modules/attention/dsa.py)
- [experimental/lite/megatron/lite/primitive/ops/gated_delta_rule.py](experimental/lite/megatron/lite/primitive/ops/gated_delta_rule.py)
- [experimental/lite/megatron/lite/primitive/ops/linear_cross_entropy.py](experimental/lite/megatron/lite/primitive/ops/linear_cross_entropy.py)
- [experimental/lite/megatron/lite/primitive/parallel/pp.py](experimental/lite/megatron/lite/primitive/parallel/pp.py)

</details>



The custom kernels and operations layer provides optimized CUDA implementations and JIT-compiled shims for performance-critical components. This layer includes specialized attention kernels for Dynamic Sparse Attention (DSA), fused activation functions, and efficient cross-entropy implementations used across the Megatron Lite models.

## Dynamic Sparse Attention (DSA) Kernels

The DSA kernel suite supports the Compressed Sparse Attention mechanism used in models like Kimi K2 and GLM-5. It integrates multiple specialized backends including `cuDNN Frontend`, `FlashMLA`, and `TRT-LLM`.

### Implementation Paths
The kernels support three primary integration paths for sparse attention:
*   **Path A/C Step 2**: Differentiable sparse attention via `dsa_sparse_attn` [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py:18-18]().
*   **Path B**: Fused indexer loss and sparse attention with a shared backward pass via `fused_indexer_sparse_attn` [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py:20-21]().
*   **Path C Inference**: Indexer scoring and Top-K selection via `indexer_topk` [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py:19-19]().

### FlashMLA Integration
Megatron Lite uses `FlashMLA` for the production sparse-attention forward kernel. The implementation includes an adapter `_dsa_fwd_flash_mla` that handles DSA-specific tensor shapes and pads the `TopK` dimension to meet hardware alignment requirements (128 for SM90, 64 for SM100) [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py:95-152]().

### DSA Data Flow
The following diagram illustrates how the `DynamicSparseAttention` primitive interacts with the underlying CUDA kernels.

**DSA Kernel Interaction Map**
```mermaid
graph TD
    subgraph "Primitive Layer"
        DSA["DynamicSparseAttention (dsa.py)"]
    end

    subgraph "Kernel Wrappers (dsa_kernels.py)"
        FISA["fused_indexer_sparse_attn"]
        DSA_S["dsa_sparse_attn"]
        IDX_T["indexer_topk"]
    end

    subgraph "External CUDA Kernels"
        FMLA["FlashMLA (flash_mla_sparse_fwd)"]
        CUDNN["cuDNN Frontend (DSA Namespace)"]
        TRT["TRT-LLM (Radix Top-K)"]
    end

    DSA -- "Training Fused" --> FISA
    DSA -- "Forward Only" --> DSA_S
    DSA -- "Inference Scoring" --> IDX_T

    FISA --> FMLA
    FISA --> CUDNN
    DSA_S --> FMLA
    IDX_T --> CUDNN
    IDX_T --> TRT
```
*Sources: [experimental/lite/megatron/lite/primitive/modules/attention/dsa.py:35-54](), [experimental/lite/megatron/lite/primitive/kernels/dsa_kernels.py:1-22]()*

## SwiGLU JIT Kernels

The SwiGLU implementation utilizes a `jit_fuser` decorator to generate optimized fused kernels at runtime. This fuser defaults to `torch.compile` if available, falling back to `torch.jit.script` [experimental/lite/megatron/lite/primitive/kernels/jit.py:15-24]().

### Fused Operations
The `swiglu.py` module provides several fused variants:
*   **`swiglu`**: Basic $SiLU(y_1) \times y_2$ fusion [experimental/lite/megatron/lite/primitive/kernels/swiglu.py:12-15]().
*   **`bias_swiglu`**: Fuses bias addition with the SwiGLU activation [experimental/lite/megatron/lite/primitive/kernels/swiglu.py:18-21]().
*   **`weighted_swiglu`**: Applies a weighting factor to the SwiGLU output [experimental/lite/megatron/lite/primitive/kernels/swiglu.py:24-29]().

### Autograd Functions
To minimize memory overhead, `BiasSwiGLUFunction` and `SwiGLUFunction` support optional FP8 storage for activations during the forward pass (`fp8_input_store`) and CPU offloading (`cpu_offload_input`) [experimental/lite/megatron/lite/primitive/kernels/swiglu.py:55-93]().

*Sources: [experimental/lite/megatron/lite/primitive/kernels/swiglu.py:1-141](), [experimental/lite/megatron/lite/primitive/kernels/jit.py:1-27]()*

## Linear Cross-Entropy

The `linear_cross_entropy` op provides an optimized path for calculating token log-probabilities and entropy.

| Feature | Implementation |
| :--- | :--- |
| **Fast Path** | Delegates to `verl.utils.kernel.linear_cross_entropy` (Triton kernel) [experimental/lite/megatron/lite/primitive/ops/linear_cross_entropy.py:58-60](). |
| **Fallback** | Pure PyTorch implementation using `vocab_parallel_cross_entropy` [experimental/lite/megatron/lite/primitive/ops/linear_cross_entropy.py:62-67](). |
| **Entropy** | Calculated via `_vocab_parallel_entropy` with TP-aware all-reduces for max and sum-exp [experimental/lite/megatron/lite/primitive/ops/linear_cross_entropy.py:23-36](). |

*Sources: [experimental/lite/megatron/lite/primitive/ops/linear_cross_entropy.py:1-70]()*

## Gated Delta Rule

The `torch_chunk_gated_delta_rule` function implements the math for gated recurrent updates in a chunk-wise manner.

*   **Logic**: It processes queries, keys, and values in chunks (default size 64), applying a decay mask derived from the gate `g` [experimental/lite/megatron/lite/primitive/ops/gated_delta_rule.py:25-53]().
*   **Recurrence**: It maintains a `last_recurrent_state` that is updated across chunks, allowing the operation to model long-range dependencies [experimental/lite/megatron/lite/primitive/ops/gated_delta_rule.py:79-99]().
*   **L2 Norm**: Includes an optimized `l2norm` helper that can delegate to the `fla` (Flash Linear Attention) package if available [experimental/lite/megatron/lite/primitive/ops/gated_delta_rule.py:19-22]().

*Sources: [experimental/lite/megatron/lite/primitive/ops/gated_delta_rule.py:1-108]()*

## Grouped GEMM Wrappers

For Mixture-of-Experts (MoE) layers, Megatron Lite provides a thin wrapper around the `grouped_gemm` package.

**Grouped GEMM Code Structure**
```mermaid
classDiagram
    class GroupedGemmWrapper {
        +grouped_gemm_is_available() bool
        +assert_grouped_gemm_is_available() void
        +ops
    }
    GroupedGemmWrapper ..> External_grouped_gemm : imports
```
*Sources: [experimental/lite/megatron/lite/primitive/kernels/grouped_gemm.py:1-26]()*

---

# Page: VERL Integration

# VERL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/verl/README.md](experimental/lite/examples/verl/README.md)
- [experimental/lite/examples/verl/scripts/run_qwen3moe_sft.sh](experimental/lite/examples/verl/scripts/run_qwen3moe_sft.sh)
- [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml](experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml)
- [experimental/lite/examples/verl/verl_mlite/engine/config.py](experimental/lite/examples/verl/verl_mlite/engine/config.py)
- [experimental/lite/examples/verl/verl_mlite/launch.py](experimental/lite/examples/verl/verl_mlite/launch.py)
- [experimental/lite/megatron/lite/runtime/contracts/weights.py](experimental/lite/megatron/lite/runtime/contracts/weights.py)
- [experimental/lite/tests/unit/verl/test_mlite_qat_yaml_unit.py](experimental/lite/tests/unit/verl/test_mlite_qat_yaml_unit.py)

</details>



The VERL integration layer provides a bridge between the Megatron Lite (`mlite`) runtime and the [VERL](https://github.com/volcengine/verl) framework. This integration allows Megatron Lite to serve as a high-performance training engine for Actor and Reference models within Reinforcement Learning from Human Feedback (RLHF) pipelines, such as PPO and GRPO.

The integration is encapsulated in the `verl_mlite` Python package, which registers a custom engine backend and provides a compatibility layer to handle dependency gaps between Megatron-LM, Transformers, and vLLM.

## Architecture Overview

The integration follows a decoupled design where the `verl_mlite` package acts as a plugin to VERL. It registers the `mlite` engine strategy, allowing users to select Megatron Lite via Hydra configurations.

### System-to-Code Mapping

The following diagram illustrates how high-level RLHF components map to specific classes and modules within the `verl_mlite` and `megatron.lite` namespaces.

**Diagram: RLHF Engine Mapping**
```mermaid
graph TD
    subgraph "VERL Framework Space"
        A["verl.workers.actor.BasePPOActor"]
        B["verl.workers.ref.BasePPORef"]
    end

    subgraph "VERL Integration Layer (verl_mlite)"
        C["MegatronLiteEngine"]
        D["MegatronLiteEngineConfig"]
        E["verl_mlite.compat.apply_runtime_patches"]
    end

    subgraph "Megatron Lite Runtime Space"
        F["megatron.lite.runtime.MegatronLiteRuntime"]
        G["megatron.lite.runtime.MegatronLiteEngine"]
    end

    A -->|"uses strategy='mlite'"| C
    B -->|"uses strategy='mlite'"| C
    C -->|"instantiates"| F
    D -->|"configures"| C
    E -->|"monkey-patches"| A
    F -->|"contains"| G
```
Sources: [experimental/lite/examples/verl/verl_mlite/engine/config.py:15-19](), [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:12-13](), [experimental/lite/examples/verl/verl_mlite/launch.py:12-22]()

## The verl_mlite Package

The `verl_mlite` package is the entry point for using Megatron Lite with VERL. It performs three primary functions:
1.  **Backend Registration**: It registers the `mlite` engine with VERL's `EngineRegistry` [experimental/lite/examples/verl/verl_mlite/launch.py:18-20]().
2.  **Configuration Management**: It provides a Hydra-compatible `MegatronLiteEngineConfig` that mirrors the parameters of the underlying `mlite` runtime [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:1-27]().
3.  **Runtime Compatibility**: It applies patches to the environment to ensure interoperability between different versions of Transformers and vLLM [experimental/lite/examples/verl/verl_mlite/launch.py:17-17]().

### Package Layout
| Path | Description |
| :--- | :--- |
| `verl_mlite/engine/` | Implementation of the `BaseEngine` and Hydra config objects. |
| `verl_mlite/config/` | Hydra YAML files for engines, actors, and references. |
| `verl_mlite/compat/` | Runtime patches for site-packages and dependency bridging. |
| `scripts/` | Runnable shell scripts for SFT and GRPO. |

Sources: [experimental/lite/examples/verl/README.md:10-21]()

## Key Integration Components

### MegatronLiteEngine & Engine Config
The `MegatronLiteEngine` implements the VERL `BaseEngine` interface. It manages the lifecycle of the model, including initialization, forward/backward passes, and checkpointing. It supports advanced features like Parameter/Optimizer offloading to CPU and Quantization-Aware Training (QAT).

For details, see [MegatronLiteEngine & VERL Engine Config](#5.1).

### Compatibility Layer & Weight Resync
Because RLHF involves multiple models (Actor, Rollout, Reference, Critic) potentially running in different processes or frameworks, `verl_mlite` includes a compatibility layer. This layer handles "weight resync"—the process of moving updated weights from the training Actor (Megatron Lite) to the inference Rollout (typically vLLM). It supports multiple formats including `BF16`, `BLOCK_FP8`, and `MXFP4`.

For details, see [Compatibility Layer & Weight Resync](#5.2).

### Launch Scripts & Recipes
The integration provides production-ready recipes for training state-of-the-art models. This includes support for Qwen3 MoE and DeepSeek-V4 using SFT and GRPO. These scripts manage the complex environment setup, including `PYTHONPATH` adjustments and hardware-specific optimizations.

For details, see [VERL Launch Scripts & Recipes](#5.3).

## Integration Lifecycle

The following diagram shows the initialization and execution flow when launching a VERL task with the `mlite` backend.

**Diagram: Integration Execution Flow**
```mermaid
sequenceDiagram
    participant Shell as "scripts/run_qwen3moe_sft.sh"
    participant Launch as "verl_mlite.launch"
    participant Compat as "verl_mlite.compat"
    participant Engine as "verl_mlite.engine.mlite_engine"
    participant MLite as "megatron.lite.runtime"

    Shell->>Launch: python -m verl_mlite.launch verl.trainer.main
    Launch->>Compat: apply_runtime_patches()
    Launch->>Engine: Import (Register "mlite" strategy)
    Launch->>Engine: MegatronLiteEngine.initialize()
    Engine->>MLite: MegatronLiteRuntime.build_runtime()
    Engine->>MLite: MegatronLiteEngine.load_hf_weights()
    Note over Engine, MLite: Training Loop Starts
    Engine->>MLite: forward_backward_batch()
```
Sources: [experimental/lite/examples/verl/verl_mlite/launch.py:12-22](), [experimental/lite/examples/verl/scripts/run_qwen3moe_sft.sh:105-131](), [experimental/lite/examples/verl/README.md:12-13]()

## Summary of Sub-Pages

### [MegatronLiteEngine & VERL Engine Config](#5.1)
Deep dive into the `BaseEngine` implementation. Covers `initialize()`, `forward_backward_batch()`, and the `mlite.yaml` Hydra schema.

### [Compatibility Layer & Weight Resync](#5.2)
Covers the `sitecustomize.py` patching strategy, Transformers/vLLM bridging, and the `ResyncFormat` contracts for weight streaming.

### [VERL Launch Scripts & Recipes](#5.3)
Details on the runnable scripts for Qwen3 and DeepSeek, including dynamic context parallelism (CP) and router replay (R3) configurations.

---

# Page: MegatronLiteEngine & VERL Engine Config

# MegatronLiteEngine & VERL Engine Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml](experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml)
- [experimental/lite/examples/verl/verl_mlite/engine/config.py](experimental/lite/examples/verl/verl_mlite/engine/config.py)
- [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py](experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py)
- [experimental/lite/examples/verl/verl_mlite/qat_export.py](experimental/lite/examples/verl/verl_mlite/qat_export.py)
- [experimental/lite/megatron/lite/primitive/parallel/pipeline.py](experimental/lite/megatron/lite/primitive/parallel/pipeline.py)
- [experimental/lite/megatron/lite/primitive/train_step.py](experimental/lite/megatron/lite/primitive/train_step.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py](experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py)
- [experimental/lite/megatron/lite/runtime/contracts/weights.py](experimental/lite/megatron/lite/runtime/contracts/weights.py)
- [experimental/lite/tests/unit/examples/test_verl_mlite_engine_config.py](experimental/lite/tests/unit/examples/test_verl_mlite_engine_config.py)
- [experimental/lite/tests/unit/primitive/parallel/test_pipeline_thd_shape_unit.py](experimental/lite/tests/unit/primitive/parallel/test_pipeline_thd_shape_unit.py)
- [experimental/lite/tests/unit/verl/test_mlite_engine_loss_mask_packing.py](experimental/lite/tests/unit/verl/test_mlite_engine_loss_mask_packing.py)
- [experimental/lite/tests/unit/verl/test_mlite_qat_export.py](experimental/lite/tests/unit/verl/test_mlite_qat_export.py)

</details>



The `MegatronLiteEngine` serves as the primary integration point between the **VERL** (Versatile Reinforcement Learning) framework and the **Megatron Lite** runtime. It implements the `BaseEngine` interface required by VERL actors and rollouts, allowing models defined in the Lite model layer to be used for RLHF, SFT, and GRPO workflows.

## Overview and Initialization

`MegatronLiteEngine` orchestrates the lifecycle of a training or inference worker. During `initialize()`, it resolves the model type from the Hugging Face configuration, sets up the 5D parallel state (TP/PP/DP/CP/EP), and constructs the `MegatronLiteRuntime` backend [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:15-20]().

The engine bridges VERL's `EngineConfig` and `OptimizerConfig` into the internal `MegatronLiteConfig` and `OptimizerConfig` structures used by the runtime [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:20-23]().

### Data Flow: Config to Engine
The following diagram illustrates how user-provided Hydra configs are transformed into a live `MegatronLiteEngine`.

**Diagram: Configuration and Engine Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space (User Config)"
        A["mlite.yaml (Hydra)"]
    end

    subgraph "Code Entity Space (Engine Implementation)"
        B["MegatronLiteEngineConfig"]
        C["MegatronLiteEngine.initialize()"]
        D["create_runtime()"]
        E["MegatronLiteRuntime"]
        F["ModelHandle"]
    end

    A -- "defines knobs" --> B
    B -- "passed to" --> C
    C -- "calls" --> D
    D -- "instantiates" --> E
    E -- "manages" --> F
    C -- "populates" --> F
```
**Sources:** [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:1-36](), [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:47-60]()

---

## The Forward-Backward Loop

The core execution logic resides in `forward_backward_batch()`. This method handles the orchestration of micro-batches and gradient accumulation [experimental/lite/megatron/lite/primitive/train_step.py:15-25]().

1.  **Batch Preparation**: It uses `_make_runtime_batch()` to convert incoming `TensorDict` objects into `PackedBatch` objects suitable for THD (Total-Head-Dimension) processing [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:25-30]().
2.  **Loss Masking**: The engine applies `_loss_mask_for_packing()` to ensure that only relevant tokens (e.g., response tokens in RLHF) contribute to the gradient [experimental/lite/tests/unit/verl/test_mlite_engine_loss_mask_packing.py:13-31]().
3.  **Pipeline Orchestration**: If Pipeline Parallelism (PP) > 1, it delegates to `forward_backward_pipelining` which implements 1F1B or interleaved VPP schedules [experimental/lite/megatron/lite/primitive/parallel/pipeline.py:20-59]().
4.  **Gradient Sync**: For Distributed Optimizer support, it manages `grad_sync_fn` calls to overlap gradient reductions with the final micro-batch backward pass [experimental/lite/megatron/lite/primitive/train_step.py:58-60]().

### Pipeline Shape Exchange
Under THD and dynamic batching, each micro-batch contains a different number of tokens. `MegatronLiteEngine` leverages **dynamic shape exchange** where the sender transmits the exact tensor `size()` before the data transfer, allowing the receiver to dynamically resize its buffer and avoid NCCL hangs [experimental/lite/megatron/lite/primitive/parallel/pipeline.py:34-42]().

**Sources:** [experimental/lite/megatron/lite/primitive/train_step.py:15-74](), [experimental/lite/megatron/lite/primitive/parallel/pipeline.py:20-124](), [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:83-130]()

---

## Weight Management and Resync

`MegatronLiteEngine` provides high-performance weight synchronization between the training Actor and the inference Rollout.

### get_per_tensor_param()
This method is used to stream weights to rollouts. It supports:
*   **Bounded Streaming**: Limiting the memory overhead by streaming in chunks [experimental/lite/tests/unit/examples/test_verl_mlite_engine_config.py:178-206]().
*   **Quantization-Aware Export**: If `qat` is enabled, weights are transformed into **MXFP4** format during the sync to reduce communication bandwidth and rollout memory footprint [experimental/lite/examples/verl/verl_mlite/qat_export.py:66-73]().

### QAT Export Logic
The `export_qat_weights` utility wraps the BF16 weight stream. It applies `quantize_mxfp4` to weights while preserving fragile layers like `lm_head` and `embed_tokens` in BF16 based on `ignore_patterns` [experimental/lite/examples/verl/verl_mlite/qat_export.py:23-27](), [experimental/lite/examples/verl/verl_mlite/qat_export.py:47-64]().

**Diagram: Weight Synchronization Data Flow**
```mermaid
graph LR
    subgraph "Training Actor (MegatronLiteEngine)"
        W["BF16 Weights"]
        Q["qat_export.py"]
    end

    subgraph "Rollout Worker (vLLM/Lite)"
        R["MXFP4 Weights"]
    end

    W --> Q
    Q -- "quantize_mxfp4" --> R
    Q -- "ignore_patterns" --> R
```
**Sources:** [experimental/lite/examples/verl/verl_mlite/qat_export.py:66-93](), [experimental/lite/tests/unit/verl/test_mlite_qat_export.py:39-72]()

---

## Hydra Config Schema (`mlite.yaml`)

The engine is configured via a Hydra schema defined in `MegatronLiteEngineConfig`.

| Key | Type | Description |
| :--- | :--- | :--- |
| `strategy` | `str` | Must be `"mlite"` for this engine [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:3](). |
| `tp`, `pp`, `cp`, `ep` | `int` | Parallelism degrees for Tensor, Pipeline, Context, and Expert parallelism [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:21-28](). |
| `param_offload` | `bool` | Enables CPU offloading of model parameters [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:5](). |
| `optimizer_offload`| `bool` | Enables CPU offloading of optimizer states [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:6](). |
| `attention_backend_override` | `str` | Forces a specific backend (e.g., `"flash"`, `"fused"`) [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:60-81](). |
| `qat` | `dict` | Configuration for MXFP4 Quantization-Aware Training export [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:34-36](). |

**Sources:** [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:1-36](), [experimental/lite/examples/verl/verl_mlite/engine/config.py:15-73]()

---

## Checkpointing

The engine integrates with Megatron Lite's primitive checkpointing system.
*   **save_checkpoint()**: Invokes `save_training_checkpoint`, which handles distributed state saving for both standard and `DistributedOptimizer` backends [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:16]().
*   **load_checkpoint()**: Invokes `load_training_checkpoint`. It supports loading from Hugging Face weights or previously saved distributed checkpoints [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:16]().

**Sources:** [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:1-25]()

---

# Page: Compatibility Layer & Weight Resync

# Compatibility Layer & Weight Resync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/verl/sitecustomize.py](experimental/lite/examples/verl/sitecustomize.py)
- [experimental/lite/examples/verl/verl_mlite/compat.py](experimental/lite/examples/verl/verl_mlite/compat.py)
- [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py](experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py)
- [experimental/lite/megatron/lite/primitive/quantization/__init__.py](experimental/lite/megatron/lite/primitive/quantization/__init__.py)
- [experimental/lite/megatron/lite/primitive/quantization/block_fp8.py](experimental/lite/megatron/lite/primitive/quantization/block_fp8.py)
- [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py](experimental/lite/megatron/lite/primitive/quantization/mxfp4.py)
- [experimental/lite/tests/unit/examples/test_verl_compat_dense_recreate.py](experimental/lite/tests/unit/examples/test_verl_compat_dense_recreate.py)
- [experimental/lite/tests/unit/examples/test_verl_compat_fp8_prepare_state.py](experimental/lite/tests/unit/examples/test_verl_compat_fp8_prepare_state.py)
- [experimental/lite/tests/unit/examples/test_verl_compat_native_layerwise_reload.py](experimental/lite/tests/unit/examples/test_verl_compat_native_layerwise_reload.py)
- [experimental/lite/tests/unit/examples/test_verl_compat_post_reload_fixups.py](experimental/lite/tests/unit/examples/test_verl_compat_post_reload_fixups.py)

</details>



The Compatibility Layer and Weight Resync system provides the glue between the Megatron Lite training runtime and downstream inference/rollout engines (specifically vLLM within the VERL framework). It manages the transition between different library versions (Transformers v4/v5), handles hardware-specific binary overlays, and ensures bit-accurate weight transfers through a diagnostic fingerprinting system.

## Runtime Patches & sitecustomize

Megatron Lite uses a `sitecustomize.py` hook to automatically apply environment-specific patches upon Python process initialization. This ensures that all workers in a distributed job—including Ray actors—have a consistent view of the patched dependency tree.

### Automated Patching Logic
The entry point `apply_runtime_patches` in `verl_mlite.compat` orchestrates several critical fixes:
*   **Transformers v4/v5 Alias**: Restores the `AutoModelForVision2Seq` class name which was removed in Transformers v5, preventing import errors in `verl.utils.model` [experimental/lite/examples/verl/verl_mlite/compat.py:133-170]().
*   **HF Config Registration**: Allows VERL to recognize and preserve custom MLite model types (e.g., Qwen3, DeepSeek-V4) by registering them with `transformers.AutoConfig` [experimental/lite/examples/verl/verl_mlite/compat.py:67-87]().
*   **vLLM Site Finding**: Manages the injection of `vllm` into the `sys.meta_path` for environments using thin/fat overlays [experimental/lite/examples/verl/verl_mlite/compat.py:104-130]().

Sources: [experimental/lite/examples/verl/sitecustomize.py:1-9](), [experimental/lite/examples/verl/verl_mlite/compat.py:1-170]()

## vLLM Overlay Handling

Megatron Lite supports two types of rollout engine deployments via the `_VllmThinFinder` [experimental/lite/examples/verl/verl_mlite/compat.py:90-102]():

1.  **Thin Overlay**: Ships only the `vllm` package. The training container's `torch` and `CUDA` libraries are shared. The `_VllmThinFinder` redirects all `import vllm` calls to the overlay site [experimental/lite/examples/verl/verl_mlite/compat.py:108-110]().
2.  **Fat Overlay**: Bundles a complete stack including a specific `torch` version (e.g., 2.11+cu130) and `vllm` 0.25+. Because this stack is ABI-incompatible with the training driver (Transformers v4 vs v5), the finder is **not** installed globally. Instead, the overlay is scoped to the rollout Ray actor [experimental/lite/examples/verl/verl_mlite/compat.py:110-121]().

The `_vllm_importable()` utility safely checks if the current process can load the vLLM engine by attempting to access `vllm.LLM`, which triggers the full lazy-loading chain of C++ extensions [experimental/lite/examples/verl/verl_mlite/compat.py:34-64]().

Sources: [experimental/lite/examples/verl/verl_mlite/compat.py:34-130]()

## DeepSeek-V4 Layerwise Reload

For DeepSeek-V4 (DS4) models, the standard weight loading mechanism is bypassed in favor of a "native layerwise reload" strategy to optimize memory and handle specific architectural constraints like Attention Sinks.

### DS4 Reload Lifecycle
The system patches `verl.utils.vllm.vllm_fp8_utils.prepare_quanted_weights_for_loading` to implement the following flow:
1.  **Initialization**: Calls `vllm.model_executor.model_loader.reload.initialize_layerwise_reload` [experimental/lite/tests/unit/examples/test_verl_compat_native_layerwise_reload.py:50-52]().
2.  **Attention Sink Restoration**: DeepSeek-V4 requires restoring padding for attention sinks that are often stripped during transport [experimental/lite/tests/unit/examples/test_verl_compat_native_layerwise_reload.py:68-71]().
3.  **Finalization**: Invokes `finalize_layerwise_processing` and clears the CUDA cache to prevent fragmentation [experimental/lite/tests/unit/examples/test_verl_compat_native_layerwise_reload.py:53-55]().

### Weight Re-creation
Dense FP8 linear parameters are recreated during the reload to ensure compatibility with vLLM's internal FP8 methods [experimental/lite/tests/unit/examples/test_verl_compat_dense_recreate.py:43-69]().

### DS4 Reload Logic Flow
```mermaid
graph TD
    subgraph ["Code Entity Space: verl_mlite.compat"]
        [Start] --> A["prepare_quanted_weights_for_loading"]
        A --> B["_patch_verl_dsv4_native_layerwise_reload"]
        B --> C["initialize_layerwise_reload"]
        C --> D["_restore_dsv4_attn_sink_padding"]
        D --> E["finalize_layerwise_processing"]
        E --> F["torch.cuda.empty_cache"]
    end
```
Sources: [experimental/lite/tests/unit/examples/test_verl_compat_native_layerwise_reload.py:20-106](), [experimental/lite/tests/unit/examples/test_verl_compat_dense_recreate.py:43-69](), [experimental/lite/tests/unit/examples/test_verl_compat_post_reload_fixups.py:18-70]()

## Weight Sync Fingerprinting

To diagnose weight corruption or mismatch during high-speed online rollout transfers, Megatron Lite implements a low-overhead fingerprinting system in `megatron.lite.primitive.ckpt.weight_sync_fingerprint`.

### Sampling Mechanism
Rather than hashing entire multi-gigabyte tensors, the system samples a stable subset:
*   **Important Tensors**: Tensors containing `embed_tokens`, `lm_head`, `attn_sink`, `expert_bias`, or `tid2eid` are always sampled [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py:24-27]().
*   **Stochastic Sampling**: Approximately 1/16 of all other tensors are sampled based on a hash of their name [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py:28]().
*   **Index Selection**: For large tensors, 256 bytes are selected using linear spacing across the flattened tensor [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py:33-43]().

### Fingerprint Record
A record includes the tensor metadata (shape, dtype, nbytes) and a SHA256 digest of the metadata + sampled payload [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py:55-68]().

### Fingerprint Generation Flow
```mermaid
sequenceDiagram
    participant W as WeightSender
    participant F as FingerprintSystem
    participant R as RolloutWorker

    W->>F: tensor_fingerprint_record(name, tensor)
    F->>F: _sample_payload()
    F-->>W: metadata + sha256
    W->>R: Send Weights + Fingerprint
    R->>F: stream_fingerprint(records)
    F-->>R: aggregate_sha256
    Note over R: Compare aggregate_sha256 with Sender
```
Sources: [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py:1-98]()

## Quantization Primitives (MXFP4 & Block-FP8)

The compatibility layer ensures that training-time fake quantization matches the numerics of the rollout engine exactly.

### MXFP4 (E2M1 + E8M0)
The `mxfp4.py` module is the "single source of truth" for MXFP4 numerics, mirroring the logic used in ModelOpt and vLLM:
*   **Shared Scale**: Computed as $2^e$ where $e = \lceil \max(\log_2(\text{amax} / 6), -127) \rceil$ [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py:43-68]().
*   **Rounding**: Uses `torch.bucketize` with `right=False` to implement "ties round down" for the E2M1 grid [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py:76-92]().

### Block-FP8
Supports 2D block-based quantization (typically 128x128) to `float8_e4m3fn` with scales stored in either `float32` or `e8m0` format [experimental/lite/megatron/lite/primitive/quantization/block_fp8.py:37-68]().

| Feature | MXFP4 | Block-FP8 |
| :--- | :--- | :--- |
| **Element Type** | E2M1 (Nibble) | E4M3 (Byte) |
| **Block Size** | 32 (1D) | 128x128 (2D) |
| **Scale Format** | E8M0 (Power of 2) | float32 or E8M0 |
| **Clamping** | No upper clamp | Clamped to E4M3 max |

Sources: [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py:1-167](), [experimental/lite/megatron/lite/primitive/quantization/block_fp8.py:1-95](), [experimental/lite/megatron/lite/primitive/quantization/__init__.py:1-34]()

---

# Page: VERL Launch Scripts & Recipes

# VERL Launch Scripts & Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/verl/REQUIRED_VERL.txt](experimental/lite/examples/verl/REQUIRED_VERL.txt)
- [experimental/lite/examples/verl/scripts/deepseek_v4_chat_template.jinja](experimental/lite/examples/verl/scripts/deepseek_v4_chat_template.jinja)
- [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh](experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh)
- [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh](experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh)
- [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_sft.sh](experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_sft.sh)
- [experimental/lite/examples/verl/scripts/validate_deepseek_v4_dapo.py](experimental/lite/examples/verl/scripts/validate_deepseek_v4_dapo.py)
- [experimental/lite/examples/verl/verl_mlite/config/ref/__init__.py](experimental/lite/examples/verl/verl_mlite/config/ref/__init__.py)
- [experimental/lite/examples/verl/verl_mlite/config/ref/mlite_ref.yaml](experimental/lite/examples/verl/verl_mlite/config/ref/mlite_ref.yaml)
- [experimental/lite/examples/verl/verl_mlite/rollout/__init__.py](experimental/lite/examples/verl/verl_mlite/rollout/__init__.py)
- [experimental/lite/examples/verl/verl_mlite/rollout/layer_cluster.py](experimental/lite/examples/verl/verl_mlite/rollout/layer_cluster.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/__init__.py](experimental/lite/megatron/lite/model/deepseek_v4/__init__.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/config.py](experimental/lite/megatron/lite/model/deepseek_v4/config.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py)
- [experimental/lite/tests/unit/model/deepseek_v4/lite/test_deepseek_v4_hf_load_local_to_global.py](experimental/lite/tests/unit/model/deepseek_v4/lite/test_deepseek_v4_hf_load_local_to_global.py)
- [experimental/lite/tests/unit/model/test_deepseek_v4_resync.py](experimental/lite/tests/unit/model/test_deepseek_v4_resync.py)
- [experimental/lite/tests/unit/primitive/modules/test_router_replay_unit.py](experimental/lite/tests/unit/primitive/modules/test_router_replay_unit.py)

</details>



This section covers the runnable launch scripts and integration recipes for using Megatron Lite with the **verl** framework. These scripts provide validated "hero" configurations for large-scale RLHF (GRPO, PPO) and SFT, specifically optimized for DeepSeek-V4 and Qwen3 MoE architectures.

## Overview

The launch scripts automate the setup of the `MegatronLiteEngine` within the `verl` ecosystem. They handle:
1.  **Environment Validation**: Ensuring specific versions of PyTorch, vLLM, and FlashInfer are present.
2.  **Parallelism Geometry**: Configuring TP, PP, CP, EP, and ETP groups across Actor, Rollout, and Reference workers.
3.  **Data Pipeline**: Configuring `RLHFDataset` with appropriate chat templates and packing logic.
4.  **Optimization Recipes**: Selecting between `dist_opt` (Megatron-Core) and `fsdp2` backends, along with offloading strategies.

## DeepSeek-V4 DAPO Recipe

The DeepSeek-V4 (DS4) recipe is designed for Direct Alignment via Policy Optimization (DAPO) and GRPO. It includes a rigorous dependency contract and advanced features like Router Replay (R3) and MXFP4/FP8 weight resync.

### Dependency Contract & Validation
DS4 requires a specific software stack to support its fused DSA (Dynamic Sparse Attention) kernels and hash routing. The `validate_deepseek_v4_dapo.py` script enforces this before execution [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:15-15]().

| Dependency | Required Version | Purpose |
| :--- | :--- | :--- |
| **Python** | 3.12 | Language runtime [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:6-6]() |
| **PyTorch** | 2.12.0a0 nv26.05 | CUDA 13.2 support [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:7-7]() |
| **vLLM** | 0.25.1 | Rollout engine [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:8-8]() |
| **FlashInfer** | 0.6.13 | Attention kernels [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:11-11]() |
| **cuDNN Frontend** | >= 1.27.0 | Fused DSA with `q_causal_offsets` [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:10-10]() |

### R3 Router Replay
To ensure consistency between the vLLM Rollout (which uses non-deterministic hash routing) and the Megatron Lite Actor, the script enables **R3 (Router Replay)** [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:26-28](). This records vLLM's expert choices and replays them during Actor recomputation [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:120-136]().

### Weight Resync & Quantization
The script supports two primary rollout quantization modes to maintain training-inference consistency:
*   **MXFP4 (4-bit)**: Uses `mxfp4` resync format, `ue8m0` scales, and `marlin` MoE backend [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:101-106]().
*   **Block-FP8 (8-bit)**: Uses `block_fp8` resync format with `float32` scales and `flashinfer_cutlass` backend [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:108-112]().

**Sources:** [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:1-157](), [experimental/lite/examples/verl/scripts/validate_deepseek_v4_dapo.py:20-112]()

## Qwen3 MoE / Qwen3.5 GRPO Recipe

The Qwen3 recipes focus on high-throughput GRPO training for reasoning tasks like GSM8K.

### Geometry & Parallelism
The script allows flexible configuration of the Actor's 5D parallelism mesh:
*   **Actor TP/PP/CP/EP/ETP**: Configurable via environment variables (e.g., `ACTOR_TP=2`, `ACTOR_EP=8`) [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh:77-82]().
*   **Rollout TP**: Decoupled from the Actor to optimize inference throughput [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh:53-53]().

### Optimizer Selection
Users can toggle between two primary optimizer backends:
1.  `dist_opt`: Megatron-Core Distributed Optimizer [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh:128-130]().
2.  `fsdp2`: Megatron Lite's FSDP2 implementation [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh:131-133]().

### Data & Token Management
The recipe calculates dynamic token limits to prevent OOM while maximizing GPU utilization, using `PPO_MAX_TOKEN_LEN_PER_GPU` [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh:49-49]() and calculating `ROLLOUT_MAX_NUM_BATCHED_TOKENS` [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh:59-66]().

**Sources:** [experimental/lite/examples/verl/scripts/run_qwen3moe_gsm8k_grpo.sh:1-183]()

## Reference Model Configuration

A critical component of the integration is the `mlite_ref.yaml` configuration. In VERL's `ActorRolloutRefWorker` path, the reference policy must mirror the Actor's parallel layout to ensure log-probs are computed on the same mesh [experimental/lite/examples/verl/verl_mlite/config/ref/mlite_ref.yaml:1-11]().

The reference model is configured as `forward_only: True` and typically enables `param_offload: True` to minimize GPU memory footprint during the Actor's backward pass [experimental/lite/examples/verl/verl_mlite/config/ref/mlite_ref.yaml:26-39]().

**Sources:** [experimental/lite/examples/verl/verl_mlite/config/ref/mlite_ref.yaml:1-44]()

## System Data Flow: Launch to Execution

The following diagram illustrates how a launch script translates high-level user intent into the specific code entities that drive the training loop.

### Launch Script to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI_DAPO["Run DeepSeek-V4 DAPO"]
        UI_GRPO["Run Qwen3.5 GRPO"]
        UI_Quant["Export MXFP4 Weights"]
    end

    subgraph "Code Entity Space (verl_mlite & Scripts)"
        LS_DS4["run_deepseek_v4_dapo.sh"]
        LS_QWEN["run_qwen3moe_gsm8k_grpo.sh"]
        VAL_DS4["validate_deepseek_v4_dapo.py"]
        
        REF_CFG["mlite_ref.yaml"]
        
        subgraph "Primitive & Model Layer"
            R3_REPLAY["RouterReplay (router_replay.py)"]
            RESYNC["export_resync_weights (resync.py)"]
            QUANT_MX["quantize_mxfp4 (mxfp4.py)"]
        end
    end

    UI_DAPO --> LS_DS4
    UI_GRPO --> LS_QWEN
    
    LS_DS4 --> VAL_DS4
    LS_DS4 --> R3_REPLAY
    LS_DS4 --> REF_CFG
    
    UI_Quant --> RESYNC
    RESYNC --> QUANT_MX
    
    LS_QWEN --> REF_CFG
```
**Sources:** [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:1-34](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py:76-81](), [experimental/lite/examples/verl/verl_mlite/config/ref/mlite_ref.yaml:1-23]()

## Data Pipeline & Weight Resync Details

### RLHF Dataset Integration
The scripts utilize `verl.utils.dataset.rlhf_dataset.RLHFDataset`. Inputs must follow a specific schema (prompt, data_source, ground_truth) [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:197-201](). Chat templates are injected via Jinja2 files [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh:81-81]().

### DeepSeek-V4 Weight Resync Logic
When exporting weights from the Megatron Lite Actor to the vLLM Rollout, the `export_resync_weights` function identifies which weights require quantization [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py:76-81]().
*   **Unquantized Weights**: Embedding, head, and norm weights are matched via `is_release_unquantized_weight` and skipped [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py:29-39]().
*   **Routed Experts**: Specifically identified via `is_routed_expert` to apply MXFP4 when `expert_dtype="fp4"` [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py:25-26, 101-102]().

### Weight Resync Flow
```mermaid
graph LR
    subgraph "Actor (Megatron Lite)"
        BF16_W["BF16 Weights"]
    end

    subgraph "Resync Logic (resync.py)"
        MATCH{"is_routed_expert?"}
        Q_MX["quantize_mxfp4"]
        Q_B8["quantize_block_fp8"]
    end

    subgraph "Rollout (vLLM)"
        V_W["Quantized Weights + Scales"]
    end

    BF16_W --> MATCH
    MATCH -- "Yes (and fp4)" --> Q_MX
    MATCH -- "No" --> Q_B8
    Q_MX --> V_W
    Q_B8 --> V_W
```
**Sources:** [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py:11-108](), [experimental/lite/tests/unit/model/test_deepseek_v4_resync.py:46-83]()

---

# Page: Miles Integration

# Miles Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/miles/README.md](experimental/lite/examples/miles/README.md)
- [experimental/lite/examples/miles/REQUIRED_MILES.txt](experimental/lite/examples/miles/REQUIRED_MILES.txt)
- [experimental/lite/examples/miles/miles_mlite/__init__.py](experimental/lite/examples/miles/miles_mlite/__init__.py)
- [experimental/lite/examples/miles/miles_mlite/arguments.py](experimental/lite/examples/miles/miles_mlite/arguments.py)
- [experimental/lite/examples/miles/miles_mlite/backend_patch.py](experimental/lite/examples/miles/miles_mlite/backend_patch.py)
- [experimental/lite/examples/miles/miles_mlite/config/qwen3moe.yaml](experimental/lite/examples/miles/miles_mlite/config/qwen3moe.yaml)
- [experimental/lite/examples/miles/miles_mlite/data.py](experimental/lite/examples/miles/miles_mlite/data.py)
- [experimental/lite/examples/miles/miles_mlite/launch.py](experimental/lite/examples/miles/miles_mlite/launch.py)
- [experimental/lite/examples/miles/miles_mlite/loss.py](experimental/lite/examples/miles/miles_mlite/loss.py)
- [experimental/lite/examples/miles/miles_mlite/reward_log.py](experimental/lite/examples/miles/miles_mlite/reward_log.py)
- [experimental/lite/examples/miles/miles_mlite/weight_update.py](experimental/lite/examples/miles/miles_mlite/weight_update.py)
- [experimental/lite/examples/miles/scripts/run_qwen3moe_grpo.sh](experimental/lite/examples/miles/scripts/run_qwen3moe_grpo.sh)
- [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh](experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh)
- [experimental/lite/megatron/lite/primitive/utils/moe.py](experimental/lite/megatron/lite/primitive/utils/moe.py)
- [experimental/lite/skills/application/miles.md](experimental/lite/skills/application/miles.md)

</details>



The Miles integration enables using **Megatron Lite (mlite)** as the training backend for the [radixark/miles](https://github.com/radixark/miles) RLHF framework. This integration is implemented as a non-invasive monkey-patch that redirects Miles' native Megatron actor allocations to the `MLiteTrainRayActor`.

## Architecture Overview

The integration relies on a "Backend Patch" strategy to intercept Miles' internal actor creation. Instead of modifying the Miles source code, the integration injects `MLiteTrainRayActor` into the `miles.backends.megatron_utils.actor` namespace before the Ray actor group is initialized [experimental/lite/examples/miles/miles_mlite/backend_patch.py:1-40]().

### Data and Control Flow

The following diagram illustrates how the Miles driver interacts with the patched Megatron Lite actors during a training loop (e.g., GRPO or SFT).

**Figure 1: Miles to MLite Execution Flow**
```mermaid
graph TD
    subgraph "Miles Driver (CPU/Ray Head)"
        [Miles_Launch] --> |"patch_miles_backend()"| [Backend_Patch]
        [Miles_Launch] --> |"asyncio.run(train)"| [Miles_Train_Loop]
    end

    subgraph "Ray Actor Group (GPU Workers)"
        [Miles_Train_Loop] --> |"Ray.remote"| [MLiteTrainRayActor]
        [MLiteTrainRayActor] --> |"init_runtime()"| [MegatronLiteRuntime]
        [MLiteTrainRayActor] --> |"train()"| [MegatronLiteEngine]
    end

    subgraph "Weight Synchronization"
        [MLiteTrainRayActor] --> |"update_weights()"| [RawHFWeightUpdater]
        [RawHFWeightUpdater] --> |"IPC/Gloo"| [Rollout_Engines]
    end

    [Backend_Patch] -.-> |"Monkey-patch"| [MLiteTrainRayActor]
```
Sources: [experimental/lite/examples/miles/miles_mlite/launch.py:37-50](), [experimental/lite/examples/miles/miles_mlite/backend_patch.py:28-38](), [experimental/lite/examples/miles/miles_mlite/weight_update.py:125-145]()

## Key Components

### 1. Backend Patching Strategy
The integration is activated via the `--mlite-backend-patch` flag [experimental/lite/examples/miles/miles_mlite/arguments.py:24-29](). The function `patch_miles_backend` replaces the `MegatronTrainRayActor` symbol in Miles with `MLiteTrainRayActor`. This allows users to keep `--train-backend megatron` in the Miles CLI while actually executing the Megatron Lite runtime [experimental/lite/skills/application/miles.md:5-12]().

### 2. MLiteTrainRayActor
This class implements the `TrainRayActor` interface required by Miles. It manages the lifecycle of the `MegatronLiteRuntime` and `MegatronLiteEngine` within a Ray actor [experimental/lite/examples/miles/REQUIRED_MILES.txt:7-11]().
*   **Initialization**: Configures parallel state (TP, PP, CP, EP, ETP) and builds the model using the `lite` implementation [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:141-154]().
*   **Training**: Converts Miles rollout data into `PackedBatch` formats using `build_runtime_microbatches` [experimental/lite/examples/miles/miles_mlite/data.py:103-111]().

### 3. RawHFWeightUpdater
Located in `weight_update.py`, this component handles the synchronization of weights from the training actors back to the rollout engines (inference actors).
*   **HF-Format Resync**: Unlike standard Megatron-LM which requires a bridge for weight conversion, MLite exports weights directly in HuggingFace (HF) format [experimental/lite/examples/miles/miles_mlite/weight_update.py:149-160]().
*   **IPC Mechanism**: Uses Gloo-based groups for colocated engines and `update_weights_from_distributed` for remote engines [experimental/lite/examples/miles/miles_mlite/weight_update.py:98-105]().

### 4. Data Transformation
The `miles_mlite.data` module bridges Miles' sample format to MLite's `PackedBatch`.
*   **`RuntimeMicroBatch`**: A container holding the `PackedBatch` and a `LossContext` which carries RL-specific metadata like `advantages` and `returns` [experimental/lite/examples/miles/miles_mlite/data.py:15-26]().
*   **Dynamic Batching**: The `_group_microbatches` function aggregates samples into micro-batches based on a token budget (`max_tokens_per_gpu`) rather than a fixed sample count [experimental/lite/examples/miles/miles_mlite/data.py:42-70]().

**Figure 2: Code Entity Relationship for Weight Update**
```mermaid
classDiagram
    class RawHFWeightUpdater {
        +connect_rollout_engines()
        +update_weights()
        -_export_weight_chunks()
    }
    class MLiteTrainRayActor {
        +runtime: MegatronLiteRuntime
        +engine: MegatronLiteEngine
        +weight_updater: RawHFWeightUpdater
    }
    class PackedBatch {
        +input_ids: Tensor
        +loss_mask: Tensor
        +seq_lens: Tensor
    }
    MLiteTrainRayActor *-- RawHFWeightUpdater
    MLiteTrainRayActor ..> PackedBatch : "builds from rollout data"
```
Sources: [experimental/lite/examples/miles/miles_mlite/weight_update.py:19-35](), [experimental/lite/examples/miles/miles_mlite/data.py:152-158]()

## Launching and Recipes

The integration provides two primary recipes for Qwen3 MoE models.

### SFT (Supervised Fine-Tuning)
The `run_qwen3moe_sft.sh` script configures a standard SFT run. It supports optimizer offloading and parameter offloading to handle large models on limited GPU memory [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:148-154]().
*   **Backend Args**: Sets `--mlite-impl lite` and `--mlite-optimizer-backend dist_opt` [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:144-147]().

### GRPO (Group Relative Policy Optimization)
The `run_qwen3moe_grpo.sh` script enables RLHF training.
*   **Reward Logging**: Uses `miles_mlite.reward_log.log_rollout_data` to surface reward mean and pass-rate markers in the logs [experimental/lite/examples/miles/miles_mlite/reward_log.py:22-38]().
*   **Loss Function**: Configures `--loss-type policy_loss` and `--advantage-estimator grpo` [experimental/lite/examples/miles/README.md:58-60]().

| Feature | SFT Configuration | GRPO Configuration |
| :--- | :--- | :--- |
| **Loss Type** | `sft_loss` | `policy_loss` |
| **Weight Export** | `raw` (HF format) | `raw` (HF format) |
| **Advantage** | Disabled | `grpo` |
| **Log Probs** | Optional | Required (`use_rollout_logprobs`) |

Sources: [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:162-175](), [experimental/lite/examples/miles/README.md:58-62](), [experimental/lite/examples/miles/miles_mlite/reward_log.py:5-10]()

## Implementation Details

### Reward Log Utility
The `reward_log.py` utility is a hook wired through Miles' `--custom-rollout-log-function-path`. It calculates the `reward/score/mean` and `reward/passrate` metrics from the samples collected by the rollout manager before they are cleared [experimental/lite/examples/miles/miles_mlite/reward_log.py:5-11]().

### Loss Context Handling
The `LossContext` created in `data.py` ensures that RL-specific tensors (like `advantages` and `ref_log_probs`) are correctly routed to the loss functions defined in `miles_mlite/loss.py` (not shown in full, but referenced) [experimental/lite/examples/miles/miles_mlite/data.py:20-26]().

Sources:
*   `experimental/lite/examples/miles/miles_mlite/backend_patch.py`
*   `experimental/lite/examples/miles/miles_mlite/weight_update.py`
*   `experimental/lite/examples/miles/miles_mlite/data.py`
*   `experimental/lite/examples/miles/miles_mlite/launch.py`
*   `experimental/lite/examples/miles/miles_mlite/reward_log.py`
*   `experimental/lite/examples/miles/miles_mlite/arguments.py`
*   `experimental/lite/skills/application/miles.md`
*   `experimental/lite/examples/miles/README.md`

---

# Page: Testing Infrastructure

# 7. Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/tests/README.md](experimental/lite/tests/README.md)
- [experimental/lite/tests/_test_harness/markers.py](experimental/lite/tests/_test_harness/markers.py)
- [experimental/lite/tests/_test_harness/pytest_worker.py](experimental/lite/tests/_test_harness/pytest_worker.py)
- [experimental/lite/tests/_test_harness/runner.py](experimental/lite/tests/_test_harness/runner.py)
- [experimental/lite/tests/conftest.py](experimental/lite/tests/conftest.py)
- [experimental/lite/tests/run_tests.sh](experimental/lite/tests/run_tests.sh)
- [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_cp_smoke.py](experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_cp_smoke.py)
- [experimental/lite/tests/unit/primitive/test_checkpoint_unit.py](experimental/lite/tests/unit/primitive/test_checkpoint_unit.py)
- [experimental/lite/tests/unit/primitive/test_init_device.py](experimental/lite/tests/unit/primitive/test_init_device.py)
- [experimental/lite/tests/unit/primitive/test_ops_data_trainstep_unit.py](experimental/lite/tests/unit/primitive/test_ops_data_trainstep_unit.py)
- [experimental/lite/tests/unit/runtime/test_local_validation_runner.py](experimental/lite/tests/unit/runtime/test_local_validation_runner.py)

</details>



The Megatron Lite (MLite) testing infrastructure provides a unified local-validation framework designed to ensure model correctness, primitive stability, and runtime reliability across different hardware generations (H100/GB200). It utilizes a centralized test harness that manages hardware profiles, distributed execution via `torchrun`, and strict result policies.

## Test Framework Overview

The primary entry point for validation is the `run_tests.sh` script, which wraps a Python-based orchestrator. The framework is designed to be zero-configuration for developers: adding a new test file under the `unit/` or `smoke/` directories automatically includes it in discovery without requiring manual registration in the runner [experimental/lite/tests/README.md:93-95]().

### Hardware Profiles
The harness automatically detects the visible hardware and selects a corresponding profile. If the hardware does not match a known reference, the suite exits to prevent misleading results on non-standard topologies.

| Visible Hardware | Default Profile | Behavior |
| :--- | :--- | :--- |
| 8x H100 (SM90) | `standard` | Runs CPU and Hopper-compatible tests [experimental/lite/tests/README.md:73]() |
| 4x GB200 (SM100) | `blackwell` | Runs Blackwell-specific tests [experimental/lite/tests/README.md:74]() |

### Execution Logic
The harness implements a tiered execution strategy to optimize resource usage:
*   **CPU Tests**: Tests without a `gpus` marker share a single pytest process to minimize overhead [experimental/lite/tests/README.md:125-127]().
*   **GPU Tests**: Tests requesting GPUs are isolated into separate `torchrun` or pytest processes. The harness restricts `CUDA_VISIBLE_DEVICES` to match the requested count [experimental/lite/tests/README.md:127-129]().
*   **Environment Sanitization**: The harness unsets distributed variables (e.g., `RANK`, `WORLD_SIZE`) and applies allowlisted overrides defined in the test markers [experimental/lite/tests/_test_harness/runner.py:57-78]().

### System Architecture Diagram
The following diagram illustrates the relationship between the shell entry point, the Python orchestrator, and the worker processes.

**Testing Infrastructure Execution Flow**
```mermaid
graph TD
    subgraph "Entry Layer"
        SH["run_tests.sh"] --> Runner["_test_harness/runner.py"]
    end

    subgraph "Orchestration Space"
        Runner --> Marker["markers.py: ExecutionSpec"]
        Runner --> Discovery["pytest --collect-only"]
        Discovery --> Plan["MLITE_TEST_PLAN_PATH"]
    end

    subgraph "Execution Space (Workers)"
        Plan --> Worker["_test_harness/pytest_worker.py"]
        Worker --> CPU["CPU Worker (Shared Process)"]
        Worker --> GPU["GPU Worker (torchrun isolated)"]
    end

    subgraph "Result Space"
        CPU --> Report["rank-N.json"]
        GPU --> Report
        Report --> Summary["runner.py: SuiteResult"]
    end
```
**Sources:** [experimental/lite/tests/run_tests.sh:14](), [experimental/lite/tests/_test_harness/runner.py:25-53](), [experimental/lite/tests/_test_harness/pytest_worker.py:92-106](), [experimental/lite/tests/conftest.py:26-48]()

## Execution Markers

MLite uses `pytest` markers to declare resource requirements and constraints. These are strictly enforced via `--strict-markers` [experimental/lite/tests/_test_harness/runner.py:47]().

*   `@pytest.mark.gpus(count, min_architecture="hopper")`: Requests a specific number of GPUs. Defaults to Hopper if not specified [experimental/lite/tests/_test_harness/markers.py:19-21]().
*   `@pytest.mark.env(NAME="value")`: Sets an allowlisted environment variable (e.g., `CUDA_DEVICE_MAX_CONNECTIONS`) for the duration of the test [experimental/lite/tests/_test_harness/markers.py:22-23]().
*   `@pytest.mark.timeout(seconds=N)`: Overrides the default 600-second suite timeout [experimental/lite/tests/_test_harness/markers.py:24-26]().
*   `@pytest.mark.optional`: Excludes the test from the default `run_tests.sh` flow; it must be targeted by path explicitly [experimental/lite/tests/README.md:96-98]().

**Sources:** [experimental/lite/tests/_test_harness/markers.py:18-30](), [experimental/lite/tests/README.md:99-123]()

## Test Categories

The suite is divided into two main hierarchies to balance development speed with integration confidence.

### 7.1 Unit Tests
Located in `tests/unit/`, these are focused tests for individual components.
*   **Model Units**: Verify static wiring, configuration logic, and contract adherence (e.g., QAT/R3 router replay).
*   **Primitive Units**: Test individual modules like Attention (GQA/MLA), MoE dispatchers, and custom kernels (e.g., Gated Delta Rule).
*   **Runtime Units**: Validate the `MegatronLiteRuntime` lifecycle, including checkpoint saving/loading and micro-batch loop orchestration [experimental/lite/tests/unit/primitive/test_checkpoint_unit.py:45-71]().

For details, see [Unit Tests](#7.1).

### 7.2 Smoke Tests & Benchmark Correctness
Located in `tests/smoke/`, these are end-to-end integration tests.
*   **Model Smokes**: Run short training steps for GLM-5, Kimi K2, and Qwen models to verify numerical stability and CP/TP/PP compatibility [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_cp_smoke.py:179-214]().
*   **Checkpoint Smokes**: Validate full save/load/export cycles, including FSDP2 offloading and distributed optimizer state.
*   **Bench Correctness**: A specialized tool (`correctness.py`) for comparing SHA256 fingerprints of weights and activations against reference implementations.

For details, see [Smoke Tests & Benchmark Correctness](#7.2).

## Result Policy

The framework enforces a strict "fail-fast" policy to maintain CI integrity:
1.  **Inconsistent Ranks**: If multiple ranks in a distributed test report different outcomes (e.g., Rank 0 passes, Rank 1 hangs), the test fails [experimental/lite/tests/README.md:129-130]().
2.  **Unexpected Skips**: Skips in mandatory suites (non-optional) result in a workflow failure [experimental/lite/tests/README.md:118-119]().
3.  **Outcome Integrity**: The worker generates an `outcome_digest` (SHA256) of all test results to ensure the runner receives a complete and untampered report from every rank [experimental/lite/tests/_test_harness/pytest_worker.py:78]().

**Sources:** [experimental/lite/tests/README.md:134-154](), [experimental/lite/tests/_test_harness/pytest_worker.py:56-79]()

## Code Entity Mapping

This diagram maps high-level testing concepts to the specific Python classes and functions that implement them.

**Testing Infrastructure Component Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        Discovery["Test Discovery"]
        MarkerDef["Marker Definition"]
        Execution["Process Isolation"]
        Reporting["Result Aggregation"]
    end

    subgraph "Code Entity Space"
        Discovery -- "calls" --> runner_resolve["runner.py: resolve_targets()"]
        MarkerDef -- "defined in" --> spec_class["markers.py: ExecutionSpec"]
        Execution -- "manages" --> worker_main["pytest_worker.py: main()"]
        Reporting -- "summarizes" --> result_class["runner.py: SuiteResult"]
    end
```
**Sources:** [experimental/lite/tests/_test_harness/runner.py:105-142](), [experimental/lite/tests/_test_harness/markers.py:38-53](), [experimental/lite/tests/_test_harness/pytest_worker.py:92-106]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/model/glm5/lite/model.py](experimental/lite/megatron/lite/model/glm5/lite/model.py)
- [experimental/lite/megatron/lite/model/glm5/lite/protocol.py](experimental/lite/megatron/lite/model/glm5/lite/protocol.py)
- [experimental/lite/megatron/lite/model/qwen3_5/config.py](experimental/lite/megatron/lite/model/qwen3_5/config.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/registry.py](experimental/lite/megatron/lite/model/registry.py)
- [experimental/lite/tests/unit/examples/test_verl_layering_contracts.py](experimental/lite/tests/unit/examples/test_verl_layering_contracts.py)
- [experimental/lite/tests/unit/model/qwen3_5/lite/test_qwen35_export.py](experimental/lite/tests/unit/model/qwen3_5/lite/test_qwen35_export.py)
- [experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py](experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py)
- [experimental/lite/tests/unit/model/test_glm5_lite_static.py](experimental/lite/tests/unit/model/test_glm5_lite_static.py)
- [experimental/lite/tests/unit/model/test_kimi_k2_lite_static.py](experimental/lite/tests/unit/model/test_kimi_k2_lite_static.py)
- [experimental/lite/tests/unit/model/test_qat_all_model_wiring.py](experimental/lite/tests/unit/model/test_qat_all_model_wiring.py)
- [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py](experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py)
- [experimental/lite/tests/unit/model/test_qwen_config_unit.py](experimental/lite/tests/unit/model/test_qwen_config_unit.py)
- [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_gpu.py](experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_gpu.py)
- [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_stream_load.py](experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_stream_load.py)
- [experimental/lite/tests/unit/primitive/parallel/test_gdn_chunkwise_thd_reshuffle.py](experimental/lite/tests/unit/primitive/parallel/test_gdn_chunkwise_thd_reshuffle.py)
- [experimental/lite/tests/unit/primitive/test_qat_unit.py](experimental/lite/tests/unit/primitive/test_qat_unit.py)

</details>



The Megatron Lite unit test suite is designed to validate the correctness of the three-layer architecture (Runtime, Model, and Primitive) through isolated, fine-grained tests. The suite emphasizes static wiring checks, contract validation (QAT, R3), and numerical parity for primitives.

## 1. Model Layer Tests

Model tests focus on the `ModelProtocol` contract, ensuring that model configurations, parameter layouts, and specialized features like Quantization-Aware Training (QAT) and Router Replay (R3) are correctly implemented.

### 1.1. Config and Static Wiring
These tests verify that `ModelConfig` classes correctly parse HuggingFace (HF) dictionaries and that the model skeleton (pipeline stages, sequence parallel boundaries) is wired correctly without requiring a GPU.

*   **HF Field Mapping**: Ensures fields like `q_lora_rank`, `kv_lora_rank`, and `rope_theta` are correctly derived from HF `config.json` [experimental/lite/tests/unit/model/test_glm5_lite_static.py:142-178]().
*   **Architecture Validation**: For complex models like GLM-5, tests validate the Dynamic Sparse Attention (DSA) index-sharing schedules [experimental/lite/tests/unit/model/test_glm5_lite_static.py:196-223]().
*   **Import Isolation**: A critical architectural test ensures that "lite" implementations do not transitively import heavy dependencies like `mbridge` or sibling model definitions, maintaining a small footprint [experimental/lite/tests/unit/model/test_kimi_k2_lite_static.py:67-89]().

### 1.2. QAT and R3 Behavior Contracts
The suite uses a unified test harness to verify that all Mixture-of-Experts (MoE) models adhere to the QAT and R3 contracts using CPU-based stubs for `TransformerEngine` (TE) modules [experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py:2-25]().

**Key Verification Steps:**
1.  **QAT Wiring**: Checks that `apply_qat_to_chunks` correctly identifies target modules (e.g., experts, attention projections) and skips inert ones like routers or embeddings [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py:70-86]().
2.  **R3 Replay**: Validates the attachment and detachment of `router_replay` modules, ensuring that during replay, the router uses cached indices instead of performing a new forward pass [experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py:17-20]().
3.  **State Dict Canonicalization**: Verifies that when QAT is enabled, the parameter names in the state dict can be resolved back to their original master weights via `canonical_state_key` [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py:103-117]().

Sources: [experimental/lite/tests/unit/model/test_glm5_lite_static.py:128-223](), [experimental/lite/tests/unit/model/test_kimi_k2_lite_static.py:67-126](), [experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py:1-25](), [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py:70-117]().

## 2. Primitive Layer Tests

Primitive tests cover the fundamental building blocks used across all models.

### 2.1. Quantization Primitives
Tests for `megatron.lite.primitive.quantization` cover the numerical accuracy of fake quantization and the packing/unpacking of low-bit formats.

*   **Numerical Parity**: `test_fake_quant_matches_manual_qdq` ensures that the `WeightFakeQuant` module matches a manual Quantize-Dequantize (QDQ) implementation across various `group_size` settings (0, -1, block-based) [experimental/lite/tests/unit/primitive/test_qat_unit.py:97-116]().
*   **Format Specifics**:
    *   **FP8**: Validates that E4M3 fake quantization matches native `torch.float8_e4m3fn` casts [experimental/lite/tests/unit/primitive/test_qat_unit.py:140-163]().
    *   **MXFP4**: Validates the microscaling block format (E2M1 elements with E8M0 scales) and enforces the mandatory `group_size=32` constraint [experimental/lite/tests/unit/primitive/test_qat_unit.py:70-74]().

### 2.2. Checkpoint and Weight I/O
These tests focus on the `HFWeights` protocol and distributed checkpointing.

*   **Streaming Load**: `SafeTensorReader` is tested for its ability to reuse CPU mmap handles and move tensors to the requested device only when needed, minimizing memory overhead [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_stream_load.py:40-86]().
*   **TP Sharding**: Verifies that fused weights (like QKV or Gate/Up) are correctly interleaved or split according to the `tp_spec` when loading into a Tensor Parallel model [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_stream_load.py:243-245]().
*   **Resync Export**: Tests the `export_hf_weights` logic, particularly for `target="mxfp4"`, ensuring that weights and scales are correctly compressed into `uint8` tensors for export [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py:133-180]().

### 2.3. Parallel Primitives
Covers sequence parallelism (SP), context parallelism (CP), and THD layout reshuffling.
*   **GDN Reshuffle**: Validates the `roll_packed_thd_left` and `roll_packed_thd_right` operations used in Gated Delta Net (GDN) layers to handle CP-aware headwise or chunkwise communication.

Sources: [experimental/lite/tests/unit/primitive/test_qat_unit.py:35-183](), [experimental/lite/tests/unit/primitive/ckpt/test_hf_weights_stream_load.py:40-245](), [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py:133-180]().

## 3. Runtime and Integration Tests

These tests bridge the model/primitive layers with the execution engines.

### 3.1. VERL Layering Contracts
The `verl_mlite` package is tested to ensure it correctly implements the `BaseEngine` interface.
*   **Batch Construction**: Tests `_make_runtime_batch` to ensure `PackedBatch` objects are correctly formed from VERL's internal data structures.
*   **Loss Masking**: Validates `_loss_mask_for_packing` to ensure that padding tokens in a packed sequence do not contribute to the gradient.

### 3.2. Dynamic CP Plugin
Tests for the `DynamicCPPlugin` verify:
*   **JIT Group Binding**: Ensures that communication groups are created and cached on-the-fly when the sequence length changes between micro-batches.
*   **Loss Scaling**: Validates that the loss is correctly scaled by the dynamic CP size to maintain mathematical parity with non-CP execution.

## 4. Technical Mapping: Code to Logic

### Data Flow: HF Weight Loading
The following diagram illustrates the flow from a HuggingFace checkpoint to a sharded Megatron Lite model.

Title: "HF Weight Loading Data Flow"
```mermaid
graph TD
    subgraph "HF Space"
        ST["SafeTensors File"]
        CFG["config.json"]
    end

    subgraph "Megatron Lite Code Space"
        STR["SafeTensorReader"]
        WS["WeightSpec (e.g., Qwen3MoEWeightSpec)"]
        LHW["load_hf_weights"]
        PS["ParallelState"]
    end

    ST --> STR
    CFG --> WS
    STR --> LHW
    WS --> LHW
    PS --> LHW
    LHW -->|"hf_to_native()"| MODEL["nn.Module (Sharded)"]

    style MODEL stroke-width:2px
```
Sources: [experimental/lite/megatron/lite/model/qwen3_moe/lite/checkpoint.py:49-139](), [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:10-14]()

### Implementation Mapping: QAT Contract
This diagram maps the logical QAT states to the specific code entities responsible for them.

Title: "QAT Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NQ["Natural Weight"]
        FQ["Fake Quantization"]
        STE["Straight-Through Estimator"]
    end

    subgraph "Code Entity Space"
        P_ORIG["parametrizations.weight.original"]
        WFQ["WeightFakeQuant"]
        FQ_STE["_FakeQuantizeSTE.backward"]
    end

    NQ --- P_ORIG
    FQ --- WFQ
    STE --- FQ_STE
```
Sources: [experimental/lite/tests/unit/primitive/test_qat_unit.py:15-27](), [experimental/lite/tests/unit/model/test_qat_qwen3_moe_unit.py:70-86]()

## 5. Execution Summary

Tests are categorized by their requirements:
| Category | Marker | Description |
| :--- | :--- | :--- |
| **Static** | None | Runs on CPU, no specialized hardware. |
| **GPU** | `@pytest.mark.gpus` | Requires at least 1 GPU (e.g., `test_hf_weights_gpu`). |
| **Distributed** | `@pytest.mark.distributed` | Requires `torchrun` or multiple GPUs for TP/PP/CP validation. |
| **MLite** | `@pytest.mark.mlite` | General marker for all Megatron Lite unit tests. |

Sources: [experimental/lite/tests/unit/model/test_all_model_qat_r3_contracts.py:27]()

---

# Page: Smoke Tests & Benchmark Correctness

# Smoke Tests & Benchmark Correctness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/bench/correctness.py](experimental/lite/examples/bench/correctness.py)
- [experimental/lite/examples/bench/results.py](experimental/lite/examples/bench/results.py)
- [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_fsdp2_smoke.py](experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_fsdp2_smoke.py)
- [experimental/lite/tests/smoke/model/kimi_k2/lite/test_kimi_k2_lite_cp_smoke.py](experimental/lite/tests/smoke/model/kimi_k2/lite/test_kimi_k2_lite_cp_smoke.py)
- [experimental/lite/tests/smoke/workflows/checkpoint/test_distopt_checkpoint_smoke.py](experimental/lite/tests/smoke/workflows/checkpoint/test_distopt_checkpoint_smoke.py)
- [experimental/lite/tests/smoke/workflows/train_export/test_auto_pipeline_layout_smoke.py](experimental/lite/tests/smoke/workflows/train_export/test_auto_pipeline_layout_smoke.py)
- [experimental/lite/tests/unit/examples/test_bench_example.py](experimental/lite/tests/unit/examples/test_bench_example.py)

</details>



This section covers the automated validation infrastructure for Megatron Lite, focusing on two primary areas: the **Smoke Test Suite** for rapid integration testing across various parallel topologies and model architectures, and the **Benchmark Correctness Tool** for bit-wise parity validation between backends.

## 1. Smoke Test Suite

The smoke tests are designed to exercise the full lifecycle of model building, training, and checkpointing within a single-node multi-GPU environment (typically capped at 8 GPUs) [experimental/lite/tests/smoke/workflows/train_export/test_auto_pipeline_layout_smoke.py:21-22](). Unlike unit tests, these tests instantiate real `MegatronLiteRuntime` objects and perform actual forward/backward passes.

### 1.1 Model & Parallelism Smokes
These tests verify that specific model implementations (GLM-5, Kimi K2, Qwen3) correctly handle complex parallelism configurations.

*   **FSDP2 Smokes**: Validates `FSDP2Optimizer` integration, ensuring models like GLM-5 can build, shard parameters, and execute a training step with finite loss [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_fsdp2_smoke.py:68-114]().
*   **Context Parallel (CP) Smokes**: Exercises `MultiLatentAttention` (MLA) and other attention primitives under CP groups. It compares CP-sliced forward/backward results against a full-sequence reference to ensure mathematical parity [experimental/lite/tests/smoke/model/kimi_k2/lite/test_kimi_k2_lite_cp_smoke.py:197-211]().
*   **Pipeline Layout Smokes**: Tests the `auto` pipeline layout mode by distributing non-divisible layer counts (e.g., 9 layers over PP=4) across stages. It ensures that every decoder layer is correctly accounted for during HF export [experimental/lite/tests/smoke/workflows/train_export/test_auto_pipeline_layout_smoke.py:4-9]().

### 1.2 Checkpoint Workflow Smokes
These tests focus on the `megatron.lite.primitive.ckpt` subsystem to ensure data integrity during distributed state transitions.

*   **DistOpt Smokes**: Verifies that the `DistributedOptimizer` (via `megatron_wrap.py`) correctly shards optimizer states (exp_avg, exp_avg_sq) across the parallel topology and can successfully save/load these states [experimental/lite/tests/smoke/workflows/checkpoint/test_distopt_checkpoint_smoke.py:123-147]().
*   **FSDP2 Offload Smokes**: Tests the checkpointing of FSDP2-managed models, specifically when CPU offloading is enabled for optimizer states.
*   **Save/Load/Export Smokes**: Validates the end-to-end flow from training a sharded model to exporting weights in HuggingFace format using the `HFWeights` protocol.

### 1.3 Smoke Test Execution Flow

The following diagram illustrates how a smoke test orchestrates the runtime and model primitives.

**Smoke Test Orchestration**
```mermaid
graph TD
    subgraph "Test Runner (pytest)"
        A["_init_dist_or_skip()"] --> B["build_model(cfg, impl_cfg)"]
    end

    subgraph "Megatron Lite Core"
        B --> C["init_parallel(ParallelConfig)"]
        C --> D["ModelProtocol.build_model()"]
        D --> E["ModelBundle"]
    end

    subgraph "Execution Loop"
        E --> F["optimizer.zero_grad()"]
        F --> G["model.forward(input_ids)"]
        G --> H["loss.backward()"]
        H --> I["optimizer.step()"]
    end

    I --> J["Assert Finite Loss/GradNorm"]
```
Sources: [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_fsdp2_smoke.py:11-38](), [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_fsdp2_smoke.py:68-114](), [experimental/lite/tests/smoke/workflows/train_export/test_auto_pipeline_layout_smoke.py:25-32]()

---

## 2. Benchmark Correctness Tool (`correctness.py`)

The `correctness.py` tool provides a deterministic environment to compare `mlite` against reference backends (like `bridge` or `mbridge`). It relies on `set_deterministic` to eliminate noise from non-deterministic CUDA kernels [experimental/lite/examples/bench/correctness.py:25]().

### 2.1 Fingerprinting & Hashing
To validate parity without transferring massive tensors between ranks or processes, the tool generates SHA256 fingerprints of activations and gradients.

*   **`_hash_tensor`**: Detaches and moves tensors to CPU, then computes a SHA256 hash of the raw bytes. For floating-point tensors, it also computes a hash of the `bfloat16` representation to allow for minor precision differences if requested [experimental/lite/examples/bench/correctness.py:63-78]().
*   **`_scalar`**: Specifically handles loss and grad-norm values, recording their hex representation and SHA256 hash [experimental/lite/examples/bench/correctness.py:50-60]().
*   **`_activation_probe_context`**: A context manager that uses PyTorch hooks and monkey-patching to capture intermediate activations at specific module boundaries [experimental/lite/examples/bench/correctness.py:148-153]().

### 2.2 The `compare` Subcommand
The `compare_correctness_artifacts` function evaluates two JSON artifacts produced by the runner. It checks for:
1.  **Step Parity**: Loss and grad-norm values across training steps [experimental/lite/examples/bench/results.py:130-153]().
2.  **Tensor Parity**: Shape, dtype, and SHA256 hash matches for all probed activations [experimental/lite/examples/bench/results.py:189-205]().
3.  **Tolerance Support**: While primarily deterministic, the tool allows for `atol` and `rtol` overrides to handle platform-specific floating-point variations [experimental/lite/examples/bench/results.py:171-177]().

### 2.3 Correctness Data Flow

**Bit-wise Parity Validation Flow**
```mermaid
graph LR
    subgraph "Backend A (e.g., Bridge)"
        A1["forward_backward"] --> A2["_activation_probe_context"]
        A2 --> A3["_hash_tensor()"]
        A3 --> A4["Artifact A (JSON)"]
    end

    subgraph "Backend B (mlite)"
        B1["forward_backward"] --> B2["_activation_probe_context"]
        B2 --> B3["_hash_tensor()"]
        B3 --> B4["Artifact B (JSON)"]
    end

    A4 --> C["compare_correctness_artifacts"]
    B4 --> C
    C --> D["Parity Report (SHA256 Match)"]
```
Sources: [experimental/lite/examples/bench/correctness.py:148-194](), [experimental/lite/examples/bench/results.py:167-177]()

---

## 3. Implementation Details

### Key Functions & Classes

| Entity | Location | Description |
| :--- | :--- | :--- |
| `StepTrace` | `results.py` | Dataclass storing loss, grad_norm, and timing for a single step [experimental/lite/examples/bench/results.py:13-20](). |
| `RunResult` | `results.py` | Container for full benchmark results, including topology metadata [experimental/lite/examples/bench/results.py:36-56](). |
| `_activation_probe_context` | `correctness.py` | Patches `named_modules` to intercept inputs/outputs for hashing [experimental/lite/examples/bench/correctness.py:153-196](). |
| `compare_step_traces` | `results.py` | Compares numeric traces with defined `atol`/`rtol` [experimental/lite/examples/bench/results.py:130-164](). |
| `build_runtime_config` | `bench.py` | Maps CLI arguments to `MegatronLiteConfig` for the benchmark session [experimental/lite/tests/unit/examples/test_bench_example.py:25-46](). |

### Determinism Controls
The tool sets `MLITE_CORRECTNESS_INCLUDE_VALUES=1` to include raw values in artifacts for deep debugging when hashes mismatch [experimental/lite/examples/bench/correctness.py:79-80](). It also enforces `set_deterministic(True)` which typically configures `torch.use_deterministic_algorithms(True)` and sets seeds across all parallel groups [experimental/lite/examples/bench/correctness.py:25]().

Sources:
* `experimental/lite/examples/bench/correctness.py`
* `experimental/lite/examples/bench/results.py`
* `experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_fsdp2_smoke.py`
* `experimental/lite/tests/smoke/model/kimi_k2/lite/test_kimi_k2_lite_cp_smoke.py`
* `experimental/lite/tests/smoke/workflows/checkpoint/test_distopt_checkpoint_smoke.py`
* `experimental/lite/tests/smoke/workflows/train_export/test_auto_pipeline_layout_smoke.py`
* `experimental/lite/tests/unit/examples/test_bench_example.py`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh](experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh)
- [experimental/lite/examples/verl/sitecustomize.py](experimental/lite/examples/verl/sitecustomize.py)
- [experimental/lite/examples/verl/verl_mlite/compat.py](experimental/lite/examples/verl/verl_mlite/compat.py)
- [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py](experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py)
- [experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py](experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py](experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py](experimental/lite/megatron/lite/model/qwen3_5/lite/model.py)
- [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py](experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py)
- [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py](experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py)
- [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py](experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/csa.py](experimental/lite/megatron/lite/primitive/modules/attention/csa.py)
- [experimental/lite/megatron/lite/primitive/modules/dispatcher.py](experimental/lite/megatron/lite/primitive/modules/dispatcher.py)
- [experimental/lite/megatron/lite/primitive/modules/experts.py](experimental/lite/megatron/lite/primitive/modules/experts.py)
- [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py](experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/__init__.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/__init__.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py)
- [experimental/lite/megatron/lite/primitive/parallel/pipeline.py](experimental/lite/megatron/lite/primitive/parallel/pipeline.py)
- [experimental/lite/megatron/lite/primitive/quantization/__init__.py](experimental/lite/megatron/lite/primitive/quantization/__init__.py)
- [experimental/lite/megatron/lite/primitive/quantization/block_fp8.py](experimental/lite/megatron/lite/primitive/quantization/block_fp8.py)
- [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py](experimental/lite/megatron/lite/primitive/quantization/mxfp4.py)
- [experimental/lite/megatron/lite/primitive/train_step.py](experimental/lite/megatron/lite/primitive/train_step.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py](experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py](experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py)
- [experimental/lite/megatron/lite/runtime/contracts/handle.py](experimental/lite/megatron/lite/runtime/contracts/handle.py)
- [experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py](experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py)
- [experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py](experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py)
- [experimental/lite/tests/unit/verl/test_mlite_engine_metrics.py](experimental/lite/tests/unit/verl/test_mlite_engine_metrics.py)

</details>



This page defines technical terms, abbreviations, and domain-specific concepts used within the Megatron Lite (`mlite`) codebase. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Architecture & Parallelism

### 5D Parallelism
Megatron Lite supports a multi-dimensional parallelism strategy to scale large models across thousands of GPUs.
*   **TP (Tensor Parallelism):** Shards individual layers (e.g., `ColumnParallelLinear`) across devices [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:165-173]().
*   **PP (Pipeline Parallelism):** Partitions model layers into stages executed sequentially. `mlite` handles P2P communication and micro-batch orchestration [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:83-129]().
*   **DP (Data Parallelism):** Replicates the model across groups to process different data samples.
*   **CP (Context Parallelism):** Shards the sequence dimension. `mlite` implements `headwise` and `chunkwise` modes for SSMs like Gated DeltaNet [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:4-31]().
*   **EP (Expert Parallelism):** Shards MoE experts across devices, typically used in conjunction with `ETP` [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:22-23]().

### ParallelState
A central object managing process groups for all parallelism dimensions. It is initialized via `init_parallel` and used by primitives to determine sharding behavior [experimental/lite/megatron/lite/primitive/parallel/__init__.py:1-20]().

### THD Layout
A data layout where `[Total tokens, Hidden size]` is used for packed sequences of varying lengths. The `thd` module provides utilities like `pack_nested_thd` to handle CP/TP sharding for these packed buffers [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:153-163]().

### Model-to-Code Mapping: Parallelism
The following diagram bridges the abstract parallelism concepts to the specific code entities managing them.

**Parallelism Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tensor Parallel (TP)"]
        B["Context Parallel (CP)"]
        C["Pipeline Parallel (PP)"]
        D["Expert Parallel (EP)"]
    end

    subgraph "Code Entity Space"
        A1["ColumnParallelLinear"]
        A2["RowParallelLinear"]
        B1["zigzag_slice_for_cp"]
        B2["DynamicCPPlugin"]
        C1["_infer_pipeline_tensor_shape"]
        C2["send_forward / recv_forward"]
        D1["ExpertParallelState"]
        D2["TokenDispatcher"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
Sources: [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:46-60](), [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:83-129](), [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:4-8]()

---

## Runtime & Execution

### PackedBatch
A container for training data where multiple sequences are concatenated into a single tensor to avoid padding waste. It includes `input_ids`, `labels`, `seq_lens`, and optional metadata like `routed_experts` for R3 replay [experimental/lite/megatron/lite/runtime/contracts/data.py:1-20]().

### ModelHandle
A contract object returned by the runtime that encapsulates the instantiated `nn.Module`, its `ParallelState`, and the `ImplConfig` used to build it. It serves as the primary interface for the `forward_backward` loop [experimental/lite/megatron/lite/runtime/contracts/handle.py:1-20]().

### Dynamic CP (Context Parallelism)
A plugin that allows the CP size to change dynamically per micro-batch based on sequence length. It uses a `dp_cp_group` pool and JIT-binds ranks to sub-groups [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:37-78]().

### R3 (Router Replay)
A mechanism to record MoE routing decisions during rollout and replay them exactly during training. This ensures training/inference log-prob parity. The `r3_replay_mask` in `PackedBatch` controls which tokens use replayed routes [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:96-134]().

---

## Model Layer Concepts

### ModelProtocol
A set of required functions that every model implementation (e.g., Qwen, DeepSeek) must provide. Key functions include `build_model`, `load_hf_weights`, and `export_hf_weights` [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:98-115]().

### ImplConfig
A dataclass defining model-specific implementation hyperparameters such as `use_thd`, `recompute` strategies, and `qat` (Quantization Aware Training) specifications [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:52-70]().

### MTP (Multi-Token Prediction)
An architecture feature in models like DeepSeek-V4 where the model predicts multiple future tokens simultaneously. In `mlite`, MTP layers are often folded into the decoder namespace for checkpointing [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:20-21]().

---

## Primitives & Kernels

### CSA (Compressed Sparse Attention)
A specialized attention mechanism used in DeepSeek-V4. It involves `compressor` and `indexer` submodules and is typically not TP-capable, requiring `TP=1` [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:15-22]().

### DSA (Dynamic Sparse Attention)
The attention primitive for GLM-5 models. It uses fused kernels for sparse indexing and is constrained to `TP=1` in current implementations [experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py:9-21]().

### HFWeights Protocol
A protocol defining how native Megatron Lite tensors map to HuggingFace (HF) format. It handles tensor math for merging/splitting QKV weights and EP/TP sharding logic [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:115-166]().

### Model Lifecycle: Weight Flow
This diagram tracks how weights move from HuggingFace files into the Megatron Lite runtime.

**Weight Transformation Pipeline**
```mermaid
graph LR
    subgraph "External Space"
        HF[".safetensors files"]
    end

    subgraph "Primitive Layer"
        STR["SafeTensorReader"]
        HFW["HFWeights Protocol"]
    end

    subgraph "Model Layer"
        LHF["load_hf_weights"]
        MAP["weight_map"]
    end

    subgraph "Runtime Layer"
        MB["ModelBundle"]
        MH["ModelHandle"]
    end

    HF --> STR
    STR --> LHF
    LHF --> HFW
    HFW --> MAP
    MAP --> MB
    MB --> MH
```
Sources: [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:8-9](), [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:172-180](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:25-26]()

---

## Quantization & Optimizers

### MXFP4 / Block-FP8
Low-precision formats used for memory-efficient training and rollout.
*   **MXFP4:** Microscaling format with `E2M1` elements and `E8M0` scales, using a block size of 32 [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py:31]().
*   **Block-FP8:** `E4M3` elements with 128x128 scaling blocks [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:41]().

### FSDP2 (Fully Sharded Data Parallel)
A sharding strategy where model parameters, gradients, and optimizer states are sharded across the DP group. In `mlite`, FSDP2 parameters are stored as `DTensor` [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:92-111]().

### ResyncFormat
An enumeration defining the target format for weight synchronization between the training actor and the rollout worker (e.g., `mxfp4`, `block_fp8`) [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:41]().

Sources:
* `experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py`
* `experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py`
* `experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py`
* `experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py`
* `experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py`
* `experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py`
* `experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py`
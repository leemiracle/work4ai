# Page: PithTrain Overview

# PithTrain Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-memory-prints/SKILL.md](.claude/skills/add-memory-prints/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [pyproject.toml](pyproject.toml)

</details>



PithTrain is a compact, agent-native training framework specifically designed for Mixture-of-Experts (MoE) language models. It is built to deliver production-grade performance—including 4D parallelism, compute-communication overlap, and FP8 training—within a codebase of approximately 11,000 lines of Python [README.md:18-19]().

The project prioritizes **local readability** over complex abstractions. It avoids plugin registries and heavy indirection, making the codebase easily navigable for both human developers and AI coding agents [docs/architecture.md:7-13]().

## Design Philosophy

PithTrain is guided by four core principles:
1.  **Compact over Comprehensive:** Focuses on the smallest change that solves a problem rather than broad feature coverage [CONTRIBUTING.md:19-22]().
2.  **Python-native:** Uses Python DSLs like Triton for custom kernels and wraps external libraries (DeepGEMM, FlashAttention) in thin Python operators [CONTRIBUTING.md:24-28]().
3.  **Minimal Implicit Indirection:** Code behavior is discoverable by direct reading; for example, each model is a self-contained file [CONTRIBUTING.md:30-36]().
4.  **Agent-Native Skills:** Ships with dedicated "skills" (found in `.claude/skills/`) to automate recurring developer tasks like memory profiling or adding new models [README.md:18-19](), [CONTRIBUTING.md:38-41]().

## System Architecture

PithTrain is structured into three distinct layers that bridge high-level training tasks down to hardware-optimized operators.

### The Three-Layer Stack

| Layer | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Application** | End-to-end workflows and entry points | `pithtrain.tasks.pretrain_lm`, `pithtrain.tasks.tokenize_corpus` |
| **Engine** | Pipeline scheduling, model protocols, and distributed infra | `DualPipeV`, `ModelProtocol`, `DistributedCtx` |
| **Operator** | Fused Triton kernels and library-backed ops | `deepgemm_fp8_quantize`, `ring_attention`, `ep_dispatch` |

Sources: [docs/architecture.md:29-37](), [docs/architecture.md:46-54]()

### Code Entity Mapping

The following diagram illustrates how high-level system concepts map to specific classes and modules within the `pithtrain/` directory.

**System Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Application Layer"
        TaskPretrain["tasks/pretrain_lm.py"]
        TaskTokenize["tasks/tokenize_corpus.py"]
    end

    subgraph "Engine Layer"
        Scheduler["dualpipe/dualpipev.py: DualPipeV"]
        ModelIntf["models/interface.py: ModelProtocol"]
        DistCtx["modules/distributed.py: DistributedCtx"]
        LayerFact["layers/factory.py: ModelImplMode"]
    end

    subgraph "Operator Layer"
        RingAttn["operators/ring_attention.py"]
        EP["operators/ep_dispatch.py"]
        FP8["operators/deepgemm_fp8_quantize.py"]
    end

    TaskPretrain --> Scheduler
    Scheduler --> ModelIntf
    ModelIntf --> LayerFact
    LayerFact --> EP
    DistCtx -.-> Scheduler
```
Sources: [docs/architecture.md:46-54](), [CLAUDE.md:76-117]()

## The 5-Stage Pipeline Concept

The central innovation in PithTrain is the decomposition of a transformer decoder layer into five stages. This split allows the **DualPipeV** engine to overlap computation with expert-parallel communication [docs/architecture.md:61-66]().

**Decoder Layer Stage Decomposition**
```mermaid
sequenceDiagram
    participant CS as Compute Stream
    participant COMM as Communication Stream (NCCL)

    CS->>CS: "Stage 1: Attention & Routing (forward_attn)"
    Note over CS, COMM: Overlap Window
    COMM->>COMM: "Stage 2: Dispatch (All-to-All)"
    CS->>CS: "Stage 3: MLP / Expert Computation (forward_mlp)"
    Note over CS, COMM: Overlap Window
    COMM->>COMM: "Stage 4: Combine (All-to-All)"
    CS->>CS: "Stage 5: Aggregate & Residual (forward_aggregate)"
```
Sources: [docs/architecture.md:68-78](), [pithtrain/models/interface.py:85-93]()

## Supported Models & Hardware

PithTrain requires **NVIDIA Hopper (SM90)** or **Blackwell (SM100)** GPUs and **CUDA >= 13.0** [README.md:22]().

| Model | Total Params | Active Params | Implementation |
| :--- | :--- | :--- | :--- |
| **DeepSeek-V2-Lite** | ~16B | ~2.4B | `pithtrain/models/deepseek_v2_lite.py` |
| **Qwen3-30B-A3B** | ~30B | ~3B | `pithtrain/models/qwen3_moe.py` |
| **GPT-OSS-20B/120B** | 21B / 117B | 3.6B / 5B | `pithtrain/models/gpt_oss.py` |

Sources: [docs/user-guide.md:37-43](), [CLAUDE.md:103-105]()

## Key Subsystems

*   **DualPipeV Engine:** A V-shaped pipeline scheduler that achieves near-zero bubble overhead by overlapping forward and backward passes across ranks [CLAUDE.md:76-93]().
*   **4D Parallelism:** Composes Pipeline (PP), Data (FSDP2), Context (CP), and Expert (EP) parallelism into a unified device mesh [CLAUDE.md:99-101]().
*   **FP8 Training:** High-performance training path using `deep-gemm` and custom Triton kernels for block-wise scaling [CLAUDE.md:95-97]().
*   **Configuration System:** Uses a `SlottedDefault` base class and a `Cfg`/`Ctx` pattern to manage complex training hyperparameters [CLAUDE.md:120-122]().

## Next Steps

To begin using or developing with PithTrain, refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation, environment setup with `uv`, and running your first training job.
*   **[Configuration System (Cfg / Ctx Pattern)](#1.2)**: Deep dive into how PithTrain handles hierarchical configurations and runtime contexts.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [examples/pretrain_lm/README.md](examples/pretrain_lm/README.md)
- [examples/pretrain_lm/launch.sh](examples/pretrain_lm/launch.sh)
- [examples/tokenize_corpus/README.md](examples/tokenize_corpus/README.md)
- [pyproject.toml](pyproject.toml)

</details>



PithTrain is an agent-native Mixture-of-Experts (MoE) training system designed for high performance with a compact, readable codebase. It supports 4D parallelism (Pipeline, Data, Context, and Expert parallelism) and is optimized for NVIDIA Hopper and Blackwell architectures.

## Hardware and Software Requirements

PithTrain targets modern NVIDIA GPUs and utilizes recent features in PyTorch and CUDA.

*   **GPU Architecture:** NVIDIA Hopper (SM90, e.g., H100/H200) or Blackwell (SM100, e.g., B200) [README.md:22-22](), [docs/user-guide.md:17-18]().
*   **CUDA:** Version 13.0 or higher [README.md:22-22]().
*   **Python:** Version 3.12 or higher [pyproject.toml:5-5]().
*   **Memory Requirements:** High-memory nodes (e.g., 8xH200 or 8xB200) are recommended for large models like Qwen3-30B-A3B when running with low pipeline parallelism [docs/user-guide.md:46-49]().

## Installation and Dependency Management

PithTrain uses `uv` for fast, reproducible dependency management and virtual environment handling.

### Environment Setup
```bash
git clone https://github.com/mlc-ai/pith-train.git && cd pith-train
uv venv  # Creates a virtual environment in .venv
```
[README.md:25-26]()

### Installing Dependencies
The project relies on `torch` (nightly/2.10+), `flash-attn-4`, and `deep-gemm` [pyproject.toml:7-9]().
*   **For Users:** `uv pip install .` [README.md:32-32]()
*   **For Developers:** `uv sync` (installs dev tools like `pytest` and `ruff`) [README.md:38-38](), [pyproject.toml:15-16]().

Sources: [pyproject.toml:1-45](), [README.md:20-40](), [docs/user-guide.md:15-32]()

## End-to-End Workflow

The training workflow consists of four primary stages, typically executed via provided bash scripts in the `examples/` directory.

### 1. Tokenize Corpus
Tokenization is specific to each model's tokenizer. This step converts raw datasets (like DCLM) into memory-mapped (`mmap`) packed sequences for efficient loading [README.md:51-51](), [docs/user-guide.md:59-60]().

```bash
bash examples/tokenize_corpus/launch.sh dclm-qwen3
```
[examples/tokenize_corpus/README.md:8-8]()

### 2. Configure Training
Configurations are defined in `script.py` files within model-specific example directories (e.g., `examples/pretrain_lm/qwen3-30b-a3b/script.py`) [README.md:55-55](). Users modify these files directly to adjust hyperparameters such as learning rate, batch size, and the 4D parallelism mesh [docs/user-guide.md:90-110]().

### 3. Launch Training
The launch script handles single-node and multi-node (SLURM) detection and invokes `torchrun` [README.md:63-63](), [examples/pretrain_lm/launch.sh:22-30]().

```bash
bash examples/pretrain_lm/launch.sh qwen3-30b-a3b
```
[README.md:60-60]()

### 4. Export Checkpoint
Training checkpoints use PyTorch Distributed Checkpoint (DCP). The export script converts these into standard Hugging Face `safetensors` format [README.md:71-71](), [docs/user-guide.md:80-86]().

```bash
bash examples/convert_checkpoint/launch.sh qwen3-30b-a3b
```
[README.md:68-68]()

Sources: [README.md:41-74](), [docs/user-guide.md:53-88](), [examples/pretrain_lm/launch.sh:1-31]()

## Implementation Data Flow

The following diagram bridges the high-level workflow to the specific code entities that handle the data transitions.

### Workflow to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tokenize"] --> B["Configure"]
        B --> C["Train"]
        C --> D["Export"]
    end

    subgraph "Code Entity Space"
        direction TB
        E["pithtrain.tasks.tokenize_corpus"]
        F["examples.pretrain_lm.model_name.script.py"]
        G["pithtrain.tasks.pretrain_lm"]
        H["pithtrain.tasks.convert_checkpoint"]
        
        E -.->|"Produces .bin/.idx (MemmapDataset)"| G
        F -.->|"Initializes PretrainLMCfg"| G
        G -.->|"Saves torch-dcp"| H
    end

    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [docs/architecture.md:29-33](), [docs/architecture.md:46-54](), [docs/user-guide.md:53-88]()

## System Architecture Layers

PithTrain is organized into three distinct layers to maintain a small footprint (~11K lines) while delivering production performance.

| Layer | Responsibility | Key Directories |
| :--- | :--- | :--- |
| **Application** | Entry points for tasks like pretraining and tokenization. | `pithtrain/tasks/` |
| **Engine** | Core logic: DualPipeV scheduler, Model protocols, Distributed infra. | `pithtrain/dualpipe/`, `pithtrain/models/`, `pithtrain/modules/` |
| **Operator** | High-performance kernels (Triton, DeepGEMM, FlashAttention). | `pithtrain/operators/` |

[docs/architecture.md:29-33]()

### 5-Stage Execution Model
The "Engine" layer revolves around a 5-stage decoder layer split that enables compute-communication overlap.

```mermaid
sequenceDiagram
    participant CS as "Compute Stream"
    participant CommS as "Communication Stream"
    
    Note over CS, CommS: Micro-batch N
    CS->>CS: "Stage 1: forward_attn (Attention + Routing)"
    CS->>CommS: "Stage 2: Dispatch (All-to-All)"
    Note over CommS: "Overlap: Dispatching N while Computing N-1"
    CommS->>CS: "Stage 3: forward_mlp (Expert Computation)"
    CS->>CommS: "Stage 4: Combine (All-to-All)"
    CommS->>CS: "Stage 5: forward_aggregate (Residual)"
```
Sources: [docs/architecture.md:68-78](), [pithtrain/models/interface.py:85-93]()

## Reading Training Output

During training, Rank 0 outputs a status line per step. Key metrics include:

*   **`cross-entropy-loss`**: Primary language modeling loss [docs/user-guide.md:159-159]().
*   **`load-balance-loss`**: MoE expert balance. A value of **1.0** indicates perfect balance [docs/user-guide.md:160-162]().
*   **`tokens-per-second`**: Throughput calculated as `(global_batch_size * sequence_length) / step_time` [docs/user-guide.md:163-163]().
*   **`peak-gpu-memory`**: Maximum allocated CUDA memory during the step [docs/user-guide.md:164-164]().

Sources: [docs/user-guide.md:151-168]()

---

# Page: Configuration System (Cfg / Ctx Pattern)

# Configuration System (Cfg / Ctx Pattern)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/operators/fp8/test_deepgemm.py](benchmarks/operators/fp8/test_deepgemm.py)
- [benchmarks/operators/utilities.py](benchmarks/operators/utilities.py)
- [examples/convert_checkpoint/README.md](examples/convert_checkpoint/README.md)
- [pithtrain/config.py](pithtrain/config.py)
- [pithtrain/modules/distributed.py](pithtrain/modules/distributed.py)
- [pithtrain/modules/training.py](pithtrain/modules/training.py)
- [pithtrain/tasks/pretrain_lm.py](pithtrain/tasks/pretrain_lm.py)
- [tests/test_fsdp.sh](tests/test_fsdp.sh)

</details>



PithTrain utilizes a strict **Cfg/Ctx (Configuration/Context)** pattern to manage hyperparameters and runtime state. This system separates static configuration (which can be serialized to JSON) from live runtime objects (like model instances, optimizers, and device meshes).

## SlottedDefault Base Class

The foundation of the configuration system is the `SlottedDefault` class. It provides a mechanism for dataclasses to support both `__slots__` for memory efficiency and automatic default value initialization, which standard Python dataclasses do not natively combine when `init=False`.

Key features of `SlottedDefault`:
*   **Automatic Initialization**: Iterates through fields and applies `default` or `default_factory` values during `__init__` [pithtrain/config.py:19-25]().
*   **JSON Serialization**: Provides `to_json_dict()` to convert complex types like `Path` or `timedelta` into JSON-compatible primitives [pithtrain/config.py:26-39]().
*   **Memory Efficiency**: Requires subclasses to be decorated with `@dataclass(init=False, slots=True)` [pithtrain/config.py:12]().

Sources: [pithtrain/config.py:8-40]()

## Cfg / Ctx Convention

Every major subsystem in PithTrain defines a pair of classes:
1.  **`*Cfg`**: A `SlottedDefault` dataclass containing hyperparameters (e.g., `learning_rate`, `pipeline_parallel_size`).
2.  **`*Ctx`**: A dataclass containing live objects created during setup (e.g., `torch.distributed.DeviceMesh`, `Optimizer`).

### Subsystem Composition

The top-level configuration for a training task, such as `PretrainLMCfg`, composes these per-subsystem configs into a single tree.

| Config Class | Role | Key Fields |
| :--- | :--- | :--- |
| `DistributedCfg` | Parallelism strategy | `pipeline_parallel_size`, `context_parallel_size`, `expert_parallel_size`, `sharding_strategy` [pithtrain/modules/distributed.py:18-67]() |
| `TrainingCfg` | Hyperparameters & Data | `max_lr`, `warmup_steps`, `micro_batch_size`, `model` (HF ID or path) [pithtrain/modules/training.py:33-174]() |
| `LoggingCfg` | Observability | `wandb_project`, `log_interval` [pithtrain/tasks/pretrain_lm.py:52]() |
| `PretrainLMCfg` | Root Configuration | Composes `distributed`, `training`, and `logging` configs [pithtrain/tasks/pretrain_lm.py:43-54]() |

### Entity Mapping: Configuration to Runtime
This diagram illustrates how static configuration fields in `PretrainLMCfg` result in initialized runtime entities within `PretrainLMCtx`.

**Configuration to Context Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        InputConfig["config.json / CLI Args"]
    end

    subgraph "Code Entity Space (Static Config)"
        Cfg["PretrainLMCfg"]
        DCfg["DistributedCfg"]
        TCfg["TrainingCfg"]
    end

    subgraph "Code Entity Space (Runtime Context)"
        Ctx["PretrainLMCtx"]
        DCtx["DistributedCtx"]
        TCtx["TrainingCtx"]
    end

    InputConfig --> Cfg
    Cfg -->|"contains"| DCfg
    Cfg -->|"contains"| TCfg
    
    DCfg -->|"configures"| setup_device_mesh["setup_device_mesh()"]
    setup_device_mesh -->|"populates"| DCtx
    
    TCfg -->|"configures"| setup_model["setup_model()"]
    TCfg -->|"configures"| setup_dataset["setup_dataset()"]
    
    setup_model -->|"populates"| TCtx
    setup_dataset -->|"populates"| TCtx
    
    DCtx -->|"part of"| Ctx
    TCtx -->|"part of"| Ctx
```
Sources: [pithtrain/tasks/pretrain_lm.py:42-69](), [pithtrain/modules/distributed.py:165-193](), [pithtrain/modules/training.py:194-199]()

## The Context Manager Pattern (`*_context`)

Initialization is handled via nested context managers. This ensures that distributed process groups are initialized, device meshes are constructed, and hardware settings (like TF32) are applied before the training loop starts.

The `distributed_context` manager performs several critical setup steps:
1.  **Runtime Tuning**: Enables TF32 and adjusts Dynamo recompile limits [pithtrain/modules/distributed.py:103-108]().
2.  **Process Group**: Calls `init_process_group` and sets the local CUDA device [pithtrain/modules/distributed.py:110-137]().
3.  **Fail-Fast Hook**: Installs a custom `sys.excepthook` to prevent NCCL hangs on failure [pithtrain/modules/distributed.py:139-163]().
4.  **Device Mesh**: Builds the 4D `DeviceMesh` (PP, DP, CP, EP) [pithtrain/modules/distributed.py:165-193]().

### Data Flow in `pretrain_lm.py`
The following diagram shows how the context managers wrap the execution of the training task.

**Context Manager Execution Flow**
```mermaid
sequenceDiagram
    participant App as pretrain_lm.py
    participant LC as logging_context
    participant DC as distributed_context
    participant TC as training_context

    App->>LC: Enter with LoggingCfg
    LC->>App: Yield LoggingCtx
    App->>DC: Enter with DistributedCfg
    DC->>DC: setup_torch_runtime()
    DC->>DC: setup_default_process_group()
    DC->>DC: setup_device_mesh()
    DC->>App: Yield DistributedCtx
    App->>TC: Enter with TrainingCfg
    TC->>TC: setup_model()
    TC->>TC: setup_optimizer()
    TC->>App: Yield TrainingCtx
    Note over App: Start Training Loop
    App->>TC: Exit
    App->>DC: Exit (destroy_process_group)
    App->>LC: Exit (finish wandb)
```
Sources: [pithtrain/tasks/pretrain_lm.py:228-245](), [pithtrain/modules/distributed.py:195-204](), [pithtrain/modules/training.py:348-369]()

## Implementation Details

### Distributed Context State
The `DistributedCtx` class serves as the single source of truth for the 4D mesh. It stores both the global `device_mesh` and the specific rank/size for each dimension (PP, DP, CP, EP) [pithtrain/modules/distributed.py:70-101](). This allows operators like `RingAttention` or `DualPipeV` to query their position in the mesh without re-calculating indices from environment variables.

### Training Context State
The `TrainingCtx` tracks the mutable state of the training process, including the `dataset` (a `ConcatDataset` of memmapped files), the `model` (wrapped in `DualPipeV`), the `optimizer`, and the current `step` counter [pithtrain/modules/training.py:177-192]().

Sources: [pithtrain/modules/distributed.py:70-101](), [pithtrain/modules/training.py:177-192]()

---

# Page: DualPipeV Pipeline Engine

# DualPipeV Pipeline Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [pithtrain/dualpipe/dualpipev.py](pithtrain/dualpipe/dualpipev.py)
- [pithtrain/dualpipe/overlap.py](pithtrain/dualpipe/overlap.py)
- [pithtrain/models/interface.py](pithtrain/models/interface.py)

</details>



The `DualPipeV` engine is a high-performance, bidirectional pipeline parallelism scheduler designed specifically for Mixture-of-Experts (MoE) models. It is derived from DeepSeek's DualPipe and implements a V-shaped pipeline schedule that minimizes pipeline bubbles [pithtrain/dualpipe/dualpipev.py:4-15]().

The engine's primary innovation is the **5-stage layer decomposition**, which breaks down a transformer decoder layer at its expert-parallel communication boundaries. This allows the engine to overlap the computation of one micro-batch with the communication (all-to-all) of another [docs/architecture.md:61-78]().

## V-Shaped Pipeline Strategy

Instead of assigning a single contiguous block of layers to each rank, DualPipeV uses a "cut-in-half" V-shape placement strategy. Each Pipeline Parallel (PP) rank $r$ holds two distinct chunks of the model: chunk $r$ and chunk $2 \cdot PP_{size} - 1 - r$ [pithtrain/dualpipe/dualpipev.py:39-46](), [docs/architecture.md:124-130]().

This bidirectional arrangement ensures that every rank remains active during both the forward and backward sweeps of the pipeline, significantly reducing the idle time (bubble) compared to traditional 1F1B schedules.

### Pipeline Component Mapping

| Entity | Code Implementation | Role |
| :--- | :--- | :--- |
| **Scheduler** | `DualPipeV` [pithtrain/dualpipe/dualpipev.py:39]() | Orchestrates the 8-step algorithm and P2P comms. |
| **Execution Loop** | `overlapped_forward_backward` [pithtrain/dualpipe/overlap.py:67]() | Interleaves the 5-stage compute/comm operations. |
| **Layer Interface** | `DecoderLayerProtocol` [pithtrain/models/interface.py:33]() | Contract for layers to expose stage-based methods. |
| **State Container** | `ExecutionCtx` [pithtrain/dualpipe/execution.py]() | Manages CUDA streams, events, and work handles. |

Sources: [pithtrain/dualpipe/dualpipev.py:39-80](), [docs/architecture.md:124-130](), [pithtrain/models/interface.py:33-68]()

## The 5-Stage Decomposition

The engine achieves fine-grained overlap by splitting the `DecoderLayerProtocol` into five distinct execution stages. Stages 2 and 4 are communication-heavy and are offloaded to a dedicated `comm_stream`, while Stages 1, 3, and 5 run on the `comp_stream` [docs/architecture.md:68-78]().

| Stage | Name | Operation | Stream |
| :--- | :--- | :--- | :--- |
| 1 | **Attention** | LN → Attn → LN → Routing | `comp_stream` |
| 2 | **Dispatch** | All-to-all (Tokens to Experts) | `comm_stream` |
| 3 | **MLP** | Expert computation / MLP | `comp_stream` |
| 4 | **Combine** | All-to-all (Experts to Tokens) | `comm_stream` |
| 5 | **Aggregate** | Weighted sum + Residual | `comp_stream` |

### System-to-Code Entity Mapping: 5-Stage Execution

The following diagram shows how the conceptual 5-stage pipeline maps to specific methods defined in the `DecoderLayerProtocol` and the execution functions in `execution.py`.

```mermaid
graph TD
    subgraph "Compute Stream (comp_stream)"
        S1["stage1_f / forward_attn()"]
        S3["stage3_f / forward_mlp()"]
        S5["stage5_f / forward_aggregate()"]
    end

    subgraph "Communication Stream (comm_stream)"
        S2["stage2_f (P2P All-to-All)"]
        S4["stage4_f (P2P All-to-All)"]
    end

    S1 -->|"ForwardAttnOutput"| S2
    S2 -->|"gathered_tokens"| S3
    S3 -->|"moe_outs"| S4
    S4 -->|"combined_outs"| S5

    style S2 stroke-dasharray: 5 5
    style S4 stroke-dasharray: 5 5
```

Sources: [docs/architecture.md:61-83](), [pithtrain/models/interface.py:7-19](), [pithtrain/dualpipe/overlap.py:127-142]()

## Key Engine Components

### 1. The 8-Step Scheduler
The `DualPipeV.step()` method executes a specialized 8-step algorithm (e.g., `nF0`, `nF0F1`, `nB1W1F1`) to ramp up, sustain, and ramp down the pipeline. It integrates with FSDP2 by suppressing hooks during the loop and manages FP8 weight caching across micro-batches via `FP8WeightCacheControl` [pithtrain/dualpipe/dualpipev.py:47-55]().
For details, see [DualPipeV Scheduler and 8-Step Algorithm](#2.1).

### 2. Overlapped Execution
The core logic for interleaving stages lives in `overlapped_forward_backward()`. It manages dual-stream synchronization using CUDA events and optimizes performance by merging Stage 5 of one layer with Stage 1 of the next when possible [pithtrain/dualpipe/overlap.py:144-172]().
For details, see [Overlapped Forward-Backward Execution](#2.2).

### 3. Intermediate Tensors and Communication
To achieve zero-allocation execution, the engine uses pre-allocated `IntermediateTensors` to store activations and gradients between stages [pithtrain/dualpipe/dualpipev.py:90-112](). Peer-to-peer (P2P) communication is handled via `comm.py` to move data across pipeline ranks.
For details, see [Pipeline Communication and IntermediateTensors](#2.3).

### Code Entity Relationship: Scheduler and Model

```mermaid
graph LR
    subgraph "DualPipeV Engine"
        DPV["DualPipeV Class"]
        OVL["overlapped_forward_backward()"]
        WGS["WeightGradStore"]
        ITC["IntermediateTensors"]
    end

    subgraph "Model Layers"
        MLP["forward_mlp()"]
        ATN["forward_attn()"]
        AGG["forward_aggregate()"]
    end

    DPV -->|"calls"| OVL
    OVL -->|"drives"| ATN
    OVL -->|"drives"| MLP
    OVL -->|"drives"| AGG
    OVL -.->|"reads/writes"| ITC
    MLP -.->|"defers grad"| WGS
```

Sources: [pithtrain/dualpipe/dualpipev.py:115-140](), [pithtrain/dualpipe/overlap.py:67-80](), [pithtrain/models/interface.py:45-66]()

---

# Page: DualPipeV Scheduler and 8-Step Algorithm

# DualPipeV Scheduler and 8-Step Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/dualpipe/dualpipev.py](pithtrain/dualpipe/dualpipev.py)
- [pithtrain/dualpipe/layer_partition.py](pithtrain/dualpipe/layer_partition.py)
- [pithtrain/dualpipe/utils.py](pithtrain/dualpipe/utils.py)
- [tests/test_layer_partition.py](tests/test_layer_partition.py)

</details>



The `DualPipeV` scheduler is a V-shaped bidirectional pipeline parallelism engine derived from DeepSeek-V3. It achieves near-zero bubble overhead by overlapping forward and backward passes across two phases of model chunks assigned to each pipeline rank.

## The 8-Step Scheduling Algorithm

The core logic of `DualPipeV.step()` [pithtrain/dualpipe/dualpipev.py:168-305]() organizes micro-batch execution into eight distinct phases to manage the ramp-up, steady-state, and ramp-down of the V-shaped pipeline.

### Pipeline Structure
In DualPipeV, each physical Pipeline Parallel (PP) rank manages two logical stages (Phase 0 and Phase 1). For a pipeline of size $N$, Rank $i$ holds:
- **Phase 0:** Layers corresponding to stage $i$.
- **Phase 1:** Layers corresponding to stage $2N - 1 - i$.

This creates a "V-shape" where data flows from Rank 0 to Rank $N-1$ in Phase 0, and then back from Rank $N-1$ to Rank 0 in Phase 1 [pithtrain/dualpipe/dualpipev.py:40-55]().

### The 8 Steps
The algorithm executes the following sequence:

| Step | Name | Description |
| :--- | :--- | :--- |
| 1 | `nF0` | Warm-up: Forward passes for Phase 0 micro-batches to fill the pipeline. |
| 2 | `nF0F1` | Transition: Start Forward passes for Phase 1 while continuing Phase 0. |
| 3 | `nB1W1F1` | Backward transition: Start Backward (B) and Weight Gradient (W) for Phase 1. |
| 4 | `Steady State` | The "Overlapped" core: Executes `overlapped_forward_backward` [pithtrain/dualpipe/overlap.py:16-17](). |
| 5 | `nB1W1B0W0` | Ramp-down: Finish Phase 1 Backwards and start Phase 0 Backwards. |
| 6 | `nB0W0` | Ramp-down: Continue Phase 0 Backwards. |
| 7 | `nW0` | Final Weight Gradient calculations for Phase 0. |
| 8 | `FSDP Post-Backward` | Manual invocation of FSDP2 `post_backward` hooks. |

**Sources:** [pithtrain/dualpipe/dualpipev.py:168-305](), [pithtrain/dualpipe/dualpipev.py:40-55]()

## System Architecture and Code Entities

The following diagram maps the high-level scheduling concepts to the specific classes and functions in the codebase.

**DualPipeV Entity Map**
```mermaid
graph TD
    subgraph Scheduler["DualPipeV Scheduler (dualpipev.py)"]
        DPV["DualPipeV Class"]
        STEP["step()"]
        COMP0["_forward_compute_chunk()"]
        COMP1["_backward_compute_chunk()"]
    end

    subgraph Execution["Execution Engine (overlap.py / execution.py)"]
        OVL["overlapped_forward_backward()"]
        S1["stage1_f (Attn)"]
        S2["stage2_f (Dispatch)"]
        S3["stage3_f (MLP)"]
    end

    subgraph Memory["Memory & State (utils.py)"]
        WGS["WeightGradStore"]
        FWC["FP8WeightCacheControl"]
        IT["IntermediateTensors"]
    end

    DPV --> STEP
    STEP -- "Calls during steady state" --> OVL
    OVL -- "Orchestrates 5 stages" --> S1
    OVL -- "Orchestrates 5 stages" --> S2
    OVL -- "Orchestrates 5 stages" --> S3
    STEP -- "Manages" --> WGS
    STEP -- "Manages" --> FWC
    DPV -- "Pre-allocates" --> IT
```
**Sources:** [pithtrain/dualpipe/dualpipev.py:39-55](), [pithtrain/dualpipe/overlap.py:16-130](), [pithtrain/dualpipe/utils.py:24-85]()

## FSDP2 Hook Suppression and Integration

DualPipeV requires manual control over FSDP2 (Fully Sharded Data Parallel) lifecycle to prevent hooks from firing during the overlapped pipeline stages, which would cause synchronization deadlocks.

1.  **Hook Suppression:** During the pipeline loop, standard FSDP backward hooks are suppressed to allow `overlapped_forward_backward` to manage communication [pithtrain/dualpipe/dualpipev.py:51-52]().
2.  **Manual Post-Backward:** After the 8-step loop completes, `DualPipeV` manually iterates through the modules to trigger the `post_backward` logic, ensuring gradients are reduced across the DP/resharding groups [pithtrain/dualpipe/dualpipev.py:302-305]().

**Sources:** [pithtrain/dualpipe/dualpipev.py:51-55](), [pithtrain/dualpipe/dualpipev.py:302-305]()

## Zero-Bubble Mechanics: WeightGradStore

To achieve "zero-bubble" performance, DualPipeV decouples the weight gradient computation ($W$) from the activation gradient computation ($B$). 

- **Deferred W-Grad:** When a backward pass is executed, the weight gradient computation is wrapped in a closure and pushed to the `WeightGradStore` [pithtrain/dualpipe/utils.py:59-66]().
- **Asynchronous Execution:** These closures are popped and executed (`WeightGradStore.pop()`) during communication windows or dedicated "W" steps in the 8-step algorithm [pithtrain/dualpipe/utils.py:74-79](), effectively hiding the $W$ latency behind other computation or communication.

**Sources:** [pithtrain/dualpipe/utils.py:59-85](), [pithtrain/dualpipe/dualpipev.py:115-115]()

## FP8 Weight Caching

For models using FP8, quantizing weights on every micro-batch is redundant. `FP8WeightCacheControl` provides a global versioning mechanism to cache these weights [pithtrain/dualpipe/utils.py:24-35]().

- **Caching:** Within a single `step()`, the weight version remains constant. FP8 linear layers quantize once and store the result in `_wq_cache` [pithtrain/dualpipe/utils.py:55-56]().
- **Invalidation:** At the start of a new training step, `FP8WeightCacheControl.step()` increments the version, invalidating caches for the next iteration [pithtrain/dualpipe/utils.py:41-43]().
- **Memory Management:** `clear_caches()` is called to free the `_wq_cache` tensors before the optimizer runs, ensuring maximum memory availability for optimizer states [pithtrain/dualpipe/utils.py:46-57]().

**Sources:** [pithtrain/dualpipe/utils.py:24-57]()

## Layer Partitioning

To balance memory and compute, `layer_partition` distributes layers across the V-shape stages. Because the first and last stages of the pipeline carry extra components (embeddings and LM heads), the partitioner shifts more decoder layers to the "inner" stages of the V-shape [pithtrain/dualpipe/layer_partition.py:1-8]().

**Partitioning Constraints:**
- The total number of layers must equal `num_layers` [pithtrain/dualpipe/layer_partition.py:61]().
- For any PP rank, the difference in layer counts between its Phase 0 and Phase 1 modules must be $\le 1$ to maintain schedule symmetry [pithtrain/dualpipe/layer_partition.py:66-75]().

**Sources:** [pithtrain/dualpipe/layer_partition.py:15-82](), [tests/test_layer_partition.py:46-57]()

## IntermediateTensors and Data Flow

DualPipeV uses a zero-allocation strategy for activations. The `IntermediateTensors` structure is pre-allocated for every micro-batch chunk to avoid the overhead of the PyTorch caching allocator during the hot loop [pithtrain/dualpipe/dualpipev.py:54-55]().

**IntermediateTensor Flow**
```mermaid
graph LR
    subgraph Alloc["Pre-allocation (dualpipev.py)"]
        ALLOC["_ensure_intermediate_tensors_allocated()"]
    end

    subgraph Exec["Execution Loop"]
        MDL["module[phase](inputs)"]
        SET["Set _intermediate_tensors"]
        CLR["Clear _intermediate_tensors"]
    end

    subgraph Storage["IntermediateTensors (execution.py)"]
        S1_OUT["stage1_out"]
        S2_OUT["stage2_out"]
        S3_OUT["stage3_out"]
    end

    ALLOC -- "Pre-fills" --> Storage
    SET -- "Assign to module" --> Storage
    MDL -- "Reads/Writes" --> Storage
    CLR -- "Release reference" --> Storage
```
**Sources:** [pithtrain/dualpipe/dualpipev.py:90-112](), [pithtrain/dualpipe/dualpipev.py:151-155](), [pithtrain/dualpipe/execution.py:34-34]()

---

# Page: Overlapped Forward-Backward Execution

# Overlapped Forward-Backward Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/dualpipe/execution.py](pithtrain/dualpipe/execution.py)
- [pithtrain/dualpipe/modeling.py](pithtrain/dualpipe/modeling.py)
- [pithtrain/dualpipe/overlap.py](pithtrain/dualpipe/overlap.py)
- [pithtrain/models/interface.py](pithtrain/models/interface.py)

</details>



The core of PithTrain's performance is the **Overlapped Forward-Backward Execution** engine. This system implements a fine-grained interleaving of the forward pass of one model chunk with the backward pass of another. By decomposing the transformer layer into five distinct stages and utilizing dual-stream management, it achieves near-perfect overlap between computation and communication.

### 1. The 5-Stage Execution Model

Each transformer layer is split into five stages to maximize the opportunities for overlapping Expert Parallelism (EP) communication with compute kernels.

| Stage | Name | Computation | Communication |
| :--- | :--- | :--- | :--- |
| **Stage 1** | Attention | LN + Self-Attention + LN + Router | - |
| **Stage 2** | Dispatch | - | `All-to-All` (Tokens to Experts) |
| **Stage 3** | MLP | Feed-Forward / MoE Experts | - |
| **Stage 4** | Combine | - | `All-to-All` (Expert Outs to Rank) |
| **Stage 5** | Aggregate | Top-K Weighting + Residual Add | - |

**Sources:** [pithtrain/dualpipe/execution.py:1-10]()

---

### 2. Dual-Stream Management and `ExecutionCtx`

The execution engine uses two CUDA streams to manage concurrency: the `comp_stream` (default) for heavy compute kernels and the `comm_stream` for asynchronous NCCL operations.

The `ExecutionCtx` class maintains the state required to synchronize these streams and manage memory during the overlapped loop.

#### Key `ExecutionCtx` Members:
- **`comp_stream`**: The main stream for forward and backward kernels [pithtrain/dualpipe/execution.py:27-28]().
- **`comm_stream`**: A dedicated stream for asynchronous `all-to-all` communication [pithtrain/dualpipe/execution.py:29-30]().
- **`fwd_event` / `bwd_event`**: CUDA events used to ensure compute has finished before communication starts (and vice versa) [pithtrain/dualpipe/execution.py:31-34]().
- **`fwd_comm_deferred_free`**: A list of tensors whose memory is freed only after the corresponding communication has completed [pithtrain/dualpipe/execution.py:39-45]().

**Sources:** [pithtrain/dualpipe/execution.py:23-46]()

---

### 3. Implementation of `overlapped_forward_backward`

The `overlapped_forward_backward()` function in `overlap.py` is the main loop driver. It takes two model replicas (or "chunks") and interleaves their execution.

#### Data Flow and Stream Synchronization
The diagram below illustrates how `stage1_f` (Compute) and `stage2_f` (Communication) are coordinated using the `ExecutionCtx`.

**Stream Coordination Diagram**
```mermaid
sequenceDiagram
    participant CP as "comp_stream"
    participant CM as "comm_stream"
    participant EV as "fwd_event"

    Note over CP: stage1_f()
    CP->>CP: layer.forward_attn()
    CP->>EV: record_event()
    
    Note over CM: stage2_f()
    CM->>EV: wait_event()
    Note right of CM: All-to-All Dispatch
    CM->>CM: direct_all_to_all()
    
    Note over CP: stage3_f()
    Note left of CP: wait on comm_work
    CP->>CM: sync with comm_work
    CP->>CP: layer.forward_mlp()
```
**Sources:** [pithtrain/dualpipe/overlap.py:67-142](), [pithtrain/dualpipe/execution.py:89-143]()

---

### 4. Stage Functions and Optimization

The functions in `execution.py` (e.g., `stage1_f`, `stage3_b`) are the atomic units of the schedule. They handle the interaction between the `ModelProtocol` and the `ExecutionCtx`.

#### Deferred Tensor Freeing
To minimize memory footprint without causing race conditions, PithTrain uses "deferred freeing." In MoE layers, the input tokens to an `all-to-all` cannot be freed until the communication is finished.
1. **Stage 2/4 (Comm)**: Launch async communication and add the source tensor to `fwd_comm_deferred_free` [pithtrain/dualpipe/execution.py:159-160]().
2. **Stage 3/5 (Compute)**: Call `_drain_deferred_free()` after the communication work `wait()` is called, which calls `.resize_(0)` on the underlying storage [pithtrain/dualpipe/execution.py:209-215]().

#### Merged Stage Optimization
The engine supports a "merged" mode where `stage5` of layer $L$ and `stage1` of layer $L+1$ are executed in a single kernel call. This reduces launch overhead and improves cache locality.
- **Detection**: The loop detects merged stages by checking if `stage1.outs` is set but `stage1.args` is `None` in the `IntermediateTensors` record [pithtrain/dualpipe/overlap.py:149-154]().
- **Execution**: Calls `stage5_and_stage1_f` or `stage5_and_stage1_b` [pithtrain/dualpipe/overlap.py:168-170]().

---

### 5. Code Entity Mapping

This diagram maps the logical stages of execution to the specific function calls and state objects used in the implementation.

**Execution Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "ExecutionCtx State"
        A["ExecutionCtx"] --> B["comp_stream"]
        A --> C["comm_stream"]
        A --> D["fwd_comm_deferred_free"]
    end

    subgraph "Forward Execution (execution.py)"
        F1["stage1_f()"] -->|"forward_attn"| L1["DecoderLayerProtocol"]
        F2["stage2_f()"] -->|"direct_all_to_all"| COMM["comm.py"]
        F3["stage3_f()"] -->|"forward_mlp"| L1
        F4["stage4_f()"] -->|"direct_all_to_all"| COMM
        F5["stage5_f()"] -->|"forward_aggregate"| L1
    end

    subgraph "Backward Execution (execution.py)"
        B5["stage5_b()"] -->|"run_backward"| U["utils.py"]
        B3["stage3_b()"] -->|"WeightGradStore"| WGS["utils.py"]
    end

    F2 -.->|Wait Event| F1
    F3 -.->|Wait Work| F2
    B2["stage2_b()"] -.->|Wait Event| B3
```

**Sources:** [pithtrain/dualpipe/execution.py:23-46](), [pithtrain/dualpipe/execution.py:75-240](), [pithtrain/models/interface.py:33-68]()

---

### 6. Intermediate Tensors Management

Because the schedule is non-linear (V-shape), activations must be stored across micro-batches. The `IntermediateTensors` and `IntermediateTensorsLayer` classes provide pre-allocated slots for every stage's arguments and outputs.

- **`StageRecord`**: Every stage (1-5) has a corresponding `Record` class (e.g., `Stage1Record`) containing `args` and `outs` [pithtrain/dualpipe/execution.py:69-72]().
- **Clearing**: `_clear_layer_records` is used to nullify tensor references to allow the autograd engine to free memory, while keeping the container structure intact for the next micro-batch [pithtrain/dualpipe/overlap.py:41-47]().

**Sources:** [pithtrain/dualpipe/overlap.py:41-65](), [pithtrain/dualpipe/execution.py:53-73]()

---

# Page: Pipeline Communication and IntermediateTensors

# Pipeline Communication and IntermediateTensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/dualpipe/__init__.py](pithtrain/dualpipe/__init__.py)
- [pithtrain/dualpipe/comm.py](pithtrain/dualpipe/comm.py)
- [pithtrain/dualpipe/execution.py](pithtrain/dualpipe/execution.py)
- [pithtrain/dualpipe/modeling.py](pithtrain/dualpipe/modeling.py)

</details>



This page details the mechanisms for inter-rank communication and the structured management of activation tensors within the DualPipeV engine. The system relies on pre-allocated tensor buffers for Point-to-Point (P2P) communication and a tiered "Record" structure to track activations across the five pipeline stages.

## P2P Communication and Rank Interaction

Communication between pipeline ranks is handled via asynchronous P2P operations. The `pithtrain/dualpipe/comm.py` module provides utilities to manage these transfers, ensuring that ranks in the pipeline mesh can exchange hidden states during the forward and backward passes.

### Global Configuration
To minimize allocation overhead during the training loop, the shapes and data types of tensors exchanged between ranks are globally configured at startup:
*   `set_p2p_tensor_shapes(shapes)`: Sets the expected shapes for micro-batch tensors [pithtrain/dualpipe/comm.py:18-20]().
*   `set_p2p_tensor_dtype(dtype)`: Sets the `torch.dtype` for communication (typically BF16) [pithtrain/dualpipe/comm.py:23-25]().

### Communication Operations
The engine uses `torch.distributed.P2POp` to batch multiple send/receive requests into a single `dist.batch_isend_irecv` call.
*   `append_irecv`: Allocates empty tensors based on the global shapes and appends `irecv` operations to the op list [pithtrain/dualpipe/comm.py:34-40]().
*   `append_isend`: Appends `isend` operations for existing tensors to the op list [pithtrain/dualpipe/comm.py:43-50]().

**Communication Data Flow**
```mermaid
graph LR
    subgraph Rank_N ["Rank N"]
        T1["Hidden States"]
    end
    subgraph Comm_Module ["comm.py"]
        direction TB
        B1["build_from_tensor_shapes"]
        S1["append_isend"]
        R1["append_irecv"]
    end
    subgraph Rank_N_plus_1 ["Rank N+1"]
        T2["Received States"]
    end

    T1 --> S1
    S1 -- "dist.isend" --> T2
    R1 -- "dist.irecv" --> T2
    B1 --> R1
```
**Sources:** [pithtrain/dualpipe/comm.py:1-50](), [pithtrain/dualpipe/__init__.py:1-12]()

## IntermediateTensors and Stage Records

The `IntermediateTensorsLayer` class and its associated "Record" objects serve as the primary data structure for storing activations. This structure is critical for the DualPipeV scheduler because it allows the engine to decouple the execution of the 5 stages while maintaining the necessary references for autograd.

### Structure of a Layer Record
Each decoder layer in a micro-batch is associated with an `IntermediateTensorsLayer`, which contains five stage-specific records [pithtrain/dualpipe/execution.py:23-210]():

| Record Class | Contained Data | Purpose |
| :--- | :--- | :--- |
| `Stage1Record` | `Stage1Args`, `Stage1Outs` | LN, Attention, and Expert Selection |
| `Stage2Record` | `ctx` (Splits, EP Group) | Dispatch (All-to-All) |
| `Stage3Record` | `Stage3Args`, `Stage3Outs` | MLP or MoE Expert Computation |
| `Stage4Record` | `ctx` (Splits, EP Group) | Combine (All-to-All) |
| `Stage5Record` | `Stage5Args`, `Stage5Outs` | Weighted Aggregation and Residual |

### Memory Management: Deferred Freeing
To optimize memory, the system aggressively resizes tensor storage to zero once a tensor is no longer needed for compute, provided the autograd graph has already captured the necessary state. 
*   **Deferred Freeing:** The `ExecutionCtx` maintains a `fwd_comm_deferred_free` list [pithtrain/dualpipe/execution.py:39-46](). 
*   **Drain Mechanism:** The `_drain_deferred_free` function is called during `stage3_f` and `stage5_f` to release storage of tensors used in the preceding All-to-All communication [pithtrain/dualpipe/execution.py:209-214]().

**Sources:** [pithtrain/dualpipe/execution.py:23-214](), [pithtrain/dualpipe/modeling.py:82-183]()

## Autograd Wrappers: Forward/Backward Dispatch

The `modeling.py` module implements the high-level logic for executing a decoder layer within the pipeline. It wraps the `DecoderLayerProtocol` methods in a way that populates the `IntermediateTensorsLayer` structure.

### `decoder_layer_forward`
This function executes the five stages in sequence for a single layer. It explicitly manages `detach()` and `requires_grad_()` calls to ensure that the autograd graph is broken into stage-sized chunks, which allows the DualPipeV scheduler to execute backward stages out of order.

1.  **Stage 1:** Calls `layer.forward_attn` and records inputs/outputs [pithtrain/dualpipe/modeling.py:84-113]().
2.  **Stage 2:** Executes `decoder_layer_forward_dispatch` (All-to-All) [pithtrain/dualpipe/modeling.py:116-124]().
3.  **Stage 3:** Calls `layer.forward_mlp` and resizes `sorted_tokens` storage if communication is complete [pithtrain/dualpipe/modeling.py:127-151]().
4.  **Stage 4:** Executes `decoder_layer_forward_combine` (All-to-All) [pithtrain/dualpipe/modeling.py:154-162]().
5.  **Stage 5:** Calls `layer.forward_aggregate` and cleans up Stage 3 outputs [pithtrain/dualpipe/modeling.py:165-181]().

### `decoder_layer_backward`
This function reverses the forward process. It handles the "Merged Stage" optimization where Stage 5 of layer $L$ and Stage 1 of layer $L+1$ are executed together.
*   **Merged Detection:** If `stage5.outs` is `None`, the function assumes the gradients were already computed by the subsequent layer's Stage 1 backward [pithtrain/dualpipe/modeling.py:205-212]().
*   **Gradient Flow:** It uses `run_backward` (a wrapper for `torch.autograd.backward`) to trigger gradient computation for each stage record [pithtrain/dualpipe/modeling.py:23-23]().

**Mapping Code Entities to Pipeline Stages**
```mermaid
graph TD
    subgraph "Forward Flow (modeling.py)"
        F1["decoder_layer_forward"] --> S1F["layer.forward_attn"]
        S1F --> S2F["decoder_layer_forward_dispatch"]
        S2F --> S3F["layer.forward_mlp"]
        S3F --> S4F["decoder_layer_forward_combine"]
        S4F --> S5F["layer.forward_aggregate"]
    end

    subgraph "State Management (execution.py)"
        S1F -- "store" --> R1["Stage1Record"]
        S2F -- "store" --> R2["Stage2Record"]
        S3F -- "store" --> R3["Stage3Record"]
        S4F -- "store" --> R4["Stage4Record"]
        S5F -- "store" --> R5["Stage5Record"]
    end

    subgraph "Backward Flow (modeling.py)"
        B1["decoder_layer_backward"] --> RB["run_backward(record.outs, dy)"]
        RB -- "consumes" --> R5
        RB -- "..." --> R1
    end
```

**Sources:** [pithtrain/dualpipe/modeling.py:70-212](), [pithtrain/dualpipe/execution.py:1-20]()

---

# Page: Distributed Parallelism (4D Mesh)

# Distributed Parallelism (4D Mesh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [examples/convert_checkpoint/README.md](examples/convert_checkpoint/README.md)
- [pithtrain/modules/distributed.py](pithtrain/modules/distributed.py)
- [tests/test_fsdp.sh](tests/test_fsdp.sh)

</details>



PithTrain utilizes a 4D parallelism strategy to scale Mixture-of-Experts (MoE) models across multiple GPUs and nodes. The system composes Pipeline Parallelism (PP), Data Parallelism (DP), Context Parallelism (CP), and Expert Parallelism (EP) into a unified `DeviceMesh`. This multi-dimensional mesh allows the engine to optimize communication by placing high-frequency collectives (like EP all-to-all and CP ring exchange) on the fastest interconnects (NVLink).

## The 4D Parallelism Dimensions

The device mesh is organized from outer-to-inner dimensions: `(PP, DP, CP, EP)`. This ordering ensures that the most communication-intensive operations stay within the most local domain [pithtrain/modules/distributed.py:165-186]().

| Dimension | Config Knob | Target Sharding | Mechanism |
| :--- | :--- | :--- | :--- |
| **PP** | `pipeline_parallel_size` | Model Layers | DualPipeV V-shaped scheduling [pithtrain/modules/distributed.py:26-32]() |
| **DP** | *Inferred* | Data / Batch | FSDP2 sharding across the mesh [pithtrain/modules/distributed.py:22-24]() |
| **CP** | `context_parallel_size` | Sequence Dim | Zigzag Ring Attention [pithtrain/modules/distributed.py:34-40]() |
| **EP** | `expert_parallel_size` | MoE Experts | EP dispatch/combine all-to-all [pithtrain/modules/distributed.py:42-48]() |

**Sources:** [pithtrain/modules/distributed.py:17-67](), [docs/architecture.md:152-160]()

## Mesh Architecture and Code Mapping

The `DistributedCtx` class serves as the single source of truth for the distributed state, holding the `device_mesh` and the specific ranks/sizes for every dimension [pithtrain/modules/distributed.py:69-101]().

### System to Code Entity Mapping
The following diagram illustrates how the abstract parallelism dimensions are realized as concrete Python objects and runtime configurations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["4D Mesh Strategy"]
        B["NVLink Domain"]
        C["Inter-node Domain"]
    end

    subgraph "Code Entity Space"
        D["DistributedCfg (SlottedDefault)"]
        E["DistributedCtx (State)"]
        F["setup_device_mesh()"]
        G["torch.distributed.DeviceMesh"]
    end

    D -- "Defines PP/CP/EP sizes" --> F
    F -- "Initializes" --> G
    G -- "Stored in" --> E
    E -- "Provides" --> H["ctx.pp_rank / ctx.ep_rank / etc."]

    B -- "Innermost (CP, EP)" --> G
    C -- "Outermost (PP, DP)" --> G

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [pithtrain/modules/distributed.py:17-101](), [pithtrain/modules/distributed.py:165-193]()

## Key Components

### Distributed Context Setup
The `distributed_context` manager initializes the environment, including TF32 matmul tuning, NCCL heartbeat timeouts, and the `failfast_excepthook` to prevent hangs during distributed crashes [pithtrain/modules/distributed.py:194-204]().
For details, see [Distributed Context and Device Mesh Setup](#3.1).

### FSDP2 and Expert Sharding
PithTrain uses PyTorch FSDP2 for parameter sharding. It distinguishes between MoE experts (sharded across DP and CP) and non-expert weights (sharded across DP, CP, and EP) to minimize communication overhead [pithtrain/modules/distributed.py:58-66]().
For details, see [FSDP2 Sharding and Training Setup](#3.2).

### Context Parallelism (Ring Attention)
To handle long sequences, CP shards the sequence dimension. PithTrain implements a specialized "zigzag" ring attention that balances the load for causal masks [pithtrain/modules/distributed.py:34-40]().
For details, see [Context Parallelism and Ring Attention](#3.3).

## Execution Flow

The following diagram traces how a training step interacts with the distributed mesh from the task level down to the communication streams.

```mermaid
sequenceDiagram
    participant Task as "pretrain_lm.py"
    participant DP as "DualPipeV (Engine)"
    participant Mesh as "DistributedCtx (Mesh)"
    participant Comm as "NCCL / Comm Stream"

    Task->>Mesh: distributed_context()
    Mesh-->>Task: setup device_mesh (PP, DP, CP, EP)
    
    Task->>DP: model.step(global_tokens)
    
    Note over DP, Comm: Overlapped Execution
    DP->>Comm: EP All-to-All (Dispatch)
    DP->>DP: Compute MLP (Stage 3)
    Comm-->>DP: Return Gathered Tokens
    
    DP->>Mesh: CP Ring Attention (Attention Stage)
    Mesh->>Comm: P2P K/V Exchange
```
**Sources:** [pithtrain/modules/distributed.py:194-204](), [docs/architecture.md:61-78](), [docs/architecture.md:118-150]()

## Mesh Scaling Examples

The total GPU count must be divisible by `PP * CP * EP`. The remaining GPUs are automatically assigned to `DP` [pithtrain/modules/distributed.py:177-180]().

| Total GPUs | PP | CP | EP | Resulting DP | Use Case |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 8 | 1 | 1 | 8 | 1 | Standard single-node MoE [docs/user-guide.md:130]() |
| 8 | 1 | 2 | 4 | 1 | Long-context single-node [docs/user-guide.md:133]() |
| 16 | 2 | 1 | 8 | 1 | Multi-node (2 nodes) [docs/user-guide.md:132]() |
| 32 | 1 | 1 | 8 | 4 | High throughput (4 nodes) [docs/user-guide.md:131]() |

**Sources:** [pithtrain/modules/distributed.py:172-181](), [docs/user-guide.md:123-134]()

---

# Page: Distributed Context and Device Mesh Setup

# Distributed Context and Device Mesh Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/convert_checkpoint/README.md](examples/convert_checkpoint/README.md)
- [pithtrain/modules/distributed.py](pithtrain/modules/distributed.py)
- [tests/test_fsdp.py](tests/test_fsdp.py)
- [tests/test_fsdp.sh](tests/test_fsdp.sh)

</details>



The distributed infrastructure in PithTrain is designed to support 4D parallelism (PP, DP, CP, EP) on high-performance clusters. It provides a robust initialization sequence that ensures hardware-optimal communication patterns, particularly for NVIDIA NVLink-enabled systems.

## Core Components: Cfg and Ctx

PithTrain follows a strict "Cfg/Ctx" pattern where static configuration is separated from runtime state.

### DistributedCfg
The `DistributedCfg` class defines the desired parallelism degrees and timeout settings.
- **PP (Pipeline Parallelism):** Partitions model layers across ranks [pithtrain/modules/distributed.py:26-32]().
- **CP (Context Parallelism):** Shards the sequence dimension for Ring Attention [pithtrain/modules/distributed.py:34-40]().
- **EP (Expert Parallelism):** Distributes MoE experts while keeping non-expert layers replicated or sharded via DP [pithtrain/modules/distributed.py:42-48]().
- **Sharding Strategy:** Supports `fsdp` (full sharding) or `hsdp` (hybrid sharding within a subgroup) [pithtrain/modules/distributed.py:58-66]().

### DistributedCtx
The `DistributedCtx` class serves as the single source of truth for the runtime environment. It stores global and local rank information, as well as the `torch.distributed.DeviceMesh` object used by FSDP2 and collective operations [pithtrain/modules/distributed.py:69-100]().

### Context Initialization Flow
The `distributed_context` manager orchestrates the startup sequence [pithtrain/modules/distributed.py:194-204]().

| Step | Function | Description |
| :--- | :--- | :--- |
| 1 | `setup_torch_runtime` | Enables TF32 and tunes `torch.compile` [pithtrain/modules/distributed.py:103-108](). |
| 2 | `setup_default_process_group` | Initializes NCCL and sets environment variables for heartbeat/timeouts [pithtrain/modules/distributed.py:110-137](). |
| 3 | `setup_failfast_excepthook` | Overrides the default exception handler to prevent NCCL hangs [pithtrain/modules/distributed.py:139-163](). |
| 4 | `setup_device_mesh` | Constructs the 4D logical mesh from physical ranks [pithtrain/modules/distributed.py:165-192](). |

**Sources:** [pithtrain/modules/distributed.py:17-204]()

---

## Device Mesh Hierarchy and Axis Ordering

The `DeviceMesh` is constructed with a specific axis ordering to minimize communication latency by placing high-bandwidth collectives on the innermost (fastest) links.

### Mesh Axis Rationale
The mesh dimensions are ordered as `(PP, DP, CP, EP)` [pithtrain/modules/distributed.py:184-185]().
1. **PP (Outer):** Pipeline communication is infrequent and involves large point-to-point transfers between stages.
2. **DP:** Data parallelism involves all-reduces that can often be overlapped with computation.
3. **CP/EP (Inner):** Context and Expert parallelism require frequent, latency-sensitive collectives (Ring Attention K/V exchange and MoE All-to-All). By placing these innermost, PithTrain ensures they utilize NVLink/NVSwitch within a node or pod [pithtrain/modules/distributed.py:169-171]().

### Entity Association: Mesh Construction
The following diagram bridges the logical configuration to the physical `DeviceMesh` entity.

**Distributed Setup Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Parallelism Degrees (PP, CP, EP)"]
        B["NVLink Domain Optimization"]
        C["NCCL Timeout & Heartbeat"]
    end

    subgraph "Code Entity Space"
        D["DistributedCfg"]
        E["DistributedCtx"]
        F["setup_device_mesh()"]
        G["torch.distributed.DeviceMesh"]
        H["setup_default_process_group()"]
    end

    A --> D
    D --> F
    F --> G
    G --> E
    B -- "Innermost Axis Logic" --> F
    C --> H
    H --> E
```
**Sources:** [pithtrain/modules/distributed.py:17-100](), [pithtrain/modules/distributed.py:165-192]()

---

## Runtime Tuning and Fail-Fast Mechanisms

### Startup Optimizations
At startup, `setup_torch_runtime` applies global settings to maximize throughput on Hopper and Blackwell architectures:
- **TF32:** `torch.backends.cuda.matmul.allow_tf32 = True` and `torch.set_float32_matmul_precision("high")` are set to enable TensorFloat-32 on NVIDIA GPUs [pithtrain/modules/distributed.py:105-106]().
- **Torch Compile:** The `recompile_limit` is raised to 64 to accommodate the dynamic shapes often encountered in MoE routing and Ring Attention [pithtrain/modules/distributed.py:107]().

### NCCL Heartbeat and Timeouts
To handle large-scale training stability, PithTrain configures NCCL environment variables:
- `TORCH_NCCL_HEARTBEAT_TIMEOUT_SEC` is set to the value of `DistributedCfg.timeout` (default 15 minutes) [pithtrain/modules/distributed.py:128]().
- `TORCH_NCCL_ASYNC_ERROR_HANDLING` is enabled to allow non-blocking error detection [pithtrain/modules/distributed.py:125]().

### Fail-Fast Excepthook
Standard `torch.distributed` teardown can hang indefinitely if one rank crashes while others are waiting on a collective. `setup_failfast_excepthook` installs a custom `sys.excepthook` that calls `os._exit(1)` immediately [pithtrain/modules/distributed.py:149-162](). This forces NCCL on other ranks to fail immediately due to a broken connection, rather than timing out.

**Entity Association: Error Handling and Cleanup**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Uncaught Exception"]
        B["NCCL Hang Prevention"]
        C["Resource Cleanup"]
    end

    subgraph "Code Entity Space"
        D["setup_failfast_excepthook()"]
        E["sys.excepthook"]
        F["os._exit(1)"]
        G["atexit.register()"]
        H["torch.distributed.destroy_process_group"]
    end

    A --> E
    E --> D
    D --> F
    F --> B
    G --> H
    H --> C
```
**Sources:** [pithtrain/modules/distributed.py:110-163]()

---

## Integration with FSDP2

The `DistributedCtx` provides the sub-meshes required for differential sharding in FSDP2.

### Sharding Logic
In a 4D mesh, PithTrain applies different sharding strategies based on parameter type:
- **Non-MoE Parameters:** Sharded across the flattened `(dp, cp, ep)` mesh [tests/test_fsdp.py:126]().
- **MoE Experts:** Only sharded across the `dp` dimension, as they are already partitioned by `ep` [tests/test_fsdp.py:124]().

### Integration Example
The `apply_fsdp` utility uses the `DeviceMesh` from the context to wrap model layers and register specialized forward methods for the DualPipeV 5-stage decomposition [tests/test_fsdp.py:122-161]().

**Sources:** [tests/test_fsdp.py:122-161](), [pithtrain/modules/distributed.py:90-91]()

---

# Page: FSDP2 Sharding and Training Setup

# FSDP2 Sharding and Training Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/modules/load_balance.py](pithtrain/modules/load_balance.py)
- [pithtrain/modules/training.py](pithtrain/modules/training.py)
- [tests/test_fsdp.py](tests/test_fsdp.py)

</details>



This page details the implementation of **Fully Sharded Data Parallelism (FSDP2)** within PithTrain, focusing on the differential sharding logic for MoE vs. non-MoE weights, the integration with the **DualPipeV** pipeline engine, and the initialization of training state.

## Overview of FSDP2 Integration

PithTrain utilizes PyTorch's FSDP2 (via `fully_shard`) to manage model state across the distributed device mesh. The implementation distinguishes between standard weights (sharded across Data Parallel and Expert Parallel dimensions) and MoE expert weights (sharded primarily across the Data Parallel dimension, as they are already partitioned by Expert Parallelism).

### Sharding Strategy Logic

The sharding logic is encapsulated in `apply_fsdp()`. It uses two distinct device meshes derived from the global 4D mesh:
1.  **Other Mesh (`mesh["dp", "ep"]`)**: For non-expert parameters (Embeddings, Attention, Norms, LM Head). These are fully sharded across both DP and EP ranks [tests/test_fsdp.py:125-126]().
2.  **MoE Mesh (`mesh["dp"]`)**: For MoE expert weights. Since these weights are already partitioned by the Expert Parallel (EP) dimension, FSDP only shards them across the DP dimension to avoid redundant communication or incorrect parameter counts [tests/test_fsdp.py:123-124]().

### Code Entity Map: Sharding and Setup

The following diagram maps the logical setup components to their specific code implementations.

**Setup and Sharding Entity Map**

```mermaid
graph TD
    subgraph "Initialization Space"
        A["setup_model()"] --> B["init_weights()"]
        A --> C["apply_fsdp()"]
    end

    subgraph "FSDP Sharding Logic"
        C --> D["fully_shard(layer.mlp.experts)"]
        C --> E["fully_shard(layer)"]
        D -- "Uses" --> F["moe_fsdp_mesh (DP)"]
        E -- "Uses" --> G["other_fsdp_mesh (DP x EP)"]
    end

    subgraph "DualPipe Registration"
        H["register_fsdp_forward_method"] --> I["forward_attn"]
        H --> J["forward_mlp"]
        H --> K["forward_aggregate"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
    style H stroke-width:2px
```
Sources: [tests/test_fsdp.py:122-161](), [pithtrain/modules/training.py:201-240]()

## Implementation of `apply_fsdp()`

The `apply_fsdp()` function performs bottom-up sharding of the model modules. It is critical for the **DualPipeV** engine that specific sub-layer methods are registered with FSDP to ensure parameters are unflattened and synced during the pipeline's 5-stage execution.

| Target Module | Sharding Mesh | Reshard After Forward | Method Registration |
| :--- | :--- | :--- | :--- |
| `embed_tokens` | `other_fsdp_mesh` | `True` | N/A |
| `norm` / `lm_head` | `other_fsdp_mesh` | `True` | N/A |
| `layer.mlp.experts`| `moe_fsdp_mesh` | `False` | N/A |
| `DecoderLayer` | `other_fsdp_mesh` | `False` | `forward_attn`, `forward_mlp`, `forward_aggregate` |

Sources: [tests/test_fsdp.py:136-160]()

### Method Registration for Pipeline Parallelism
Because `DualPipeV` decomposes a layer's forward pass into three distinct calls (`forward_attn`, `forward_mlp`, and `forward_aggregate`), standard FSDP wrapping of the `forward()` method is insufficient. PithTrain uses `torch.distributed.fsdp.register_fsdp_forward_method` to ensure FSDP hooks are triggered for each sub-stage [tests/test_fsdp.py:157-159]().

## Weight Initialization

The `init_weights()` function implements a scaled normal initialization strategy [pithtrain/modules/training.py:201-240]().

*   **Standard Layers**: Parameters such as embeddings, QKV projections, and MoE gates are initialized with $N(0, \text{init\_std})$ [pithtrain/modules/training.py:205-207]().
*   **Output Layers**: Projections that follow a residual add (e.g., attention output `o_proj` and MoE `down_proj`) are scaled by the depth of the model: $N(0, \frac{\text{init\_std}}{\sqrt{2 \times \text{num\_layers}}})$ [pithtrain/modules/training.py:208-210]().

Sources: [pithtrain/modules/training.py:201-240]()

## MoE Load Balance Loss Setup

PithTrain supports three strategies for MoE load balancing, configured via `TrainingCfg.moe_load_balance_type` [pithtrain/modules/training.py:108-119]().

### Load Balance Strategies

| Strategy | Implementation Class | Description |
| :--- | :--- | :--- |
| `micro-batch` | `MicroBatchLoadBalanceLoss` | Standard loss computed per micro-batch [pithtrain/modules/load_balance.py:37-45](). |
| `global-batch` | `GlobalBatchLoadBalanceLoss` | Synchronizes expert counts across DP/EP ranks via all-reduce and accumulates over micro-batches [pithtrain/modules/load_balance.py:70-82](). |
| `sequence` | `SequenceLevelLoadBalanceLoss` | Computes loss per sequence and averages; uses CP-group all-reduce for context-parallel sequences [pithtrain/modules/load_balance.py:135-147](). |

### Gradient Injection
The load balance loss is attached to the computation graph using the `MoELoadBalanceLossInjector` (a `torch.autograd.Function`). This allows the loss to be calculated during the forward pass while its gradient is injected during the backward pass without modifying the primary output tensor [pithtrain/modules/load_balance.py:20-35]().

**MoE Loss Data Flow**

```mermaid
graph LR
    subgraph "Forward Pass"
        A["Router Scores"] --> B["Load Balance Function"]
        B --> C["lb_loss"]
        D["Layer Output"] --> E["MoELoadBalanceLossInjector.forward"]
        C --> E
        E --> F["Final Output"]
    end

    subgraph "Backward Pass"
        G["grad_output"] --> H["MoELoadBalanceLossInjector.backward"]
        H --> I["grad_output (unchanged)"]
        H --> J["grad_lb_loss (1.0)"]
    end

    style E stroke-width:2px
    style H stroke-width:2px
```
Sources: [pithtrain/modules/load_balance.py:20-35](), [pithtrain/modules/training.py:108-119]()

## Training Setup Workflow

The model setup process in `setup_model()` follows a strict sequence to ensure FSDP and DualPipe are correctly initialized:

1.  **Config Loading**: Load model architecture from `AutoConfig` [pithtrain/modules/training.py:255]().
2.  **Model Instantiation**: Create the model (e.g., `DeepseekV2LiteModel`) on the `meta` device or CPU [pithtrain/modules/training.py:265]().
3.  **Initialization**: Call `init_weights()` [pithtrain/modules/training.py:270]().
4.  **FSDP Wrapping**: Apply `apply_fsdp()` with the provided `DeviceMesh` [pithtrain/modules/training.py:274]().
5.  **DualPipe Wrapping**: Wrap the FSDP-sharded model in `DualPipeV` to enable overlapped pipeline execution [pithtrain/modules/training.py:277]().

Sources: [pithtrain/modules/training.py:243-280]()

---

# Page: Context Parallelism and Ring Attention

# Context Parallelism and Ring Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/operators/bench_ring_attention.py](benchmarks/operators/bench_ring_attention.py)
- [benchmarks/operators/bench_ring_attention.sh](benchmarks/operators/bench_ring_attention.sh)
- [pithtrain/layers/deepgemm_fp8_linear.py](pithtrain/layers/deepgemm_fp8_linear.py)
- [pithtrain/operators/ring_attention.py](pithtrain/operators/ring_attention.py)
- [tests/operators/test_ring_attention.py](tests/operators/test_ring_attention.py)
- [tests/utilities.py](tests/utilities.py)

</details>



PithTrain implements **Zigzag Ring Attention** to enable context parallelism (CP). This approach allows training on sequence lengths that exceed the memory capacity of a single GPU by sharding the sequence dimension across the `cp` axis of the device mesh. The implementation focuses on three pillars: causal load balancing via zigzag chunking, compute-communication overlap using asynchronous ring transfers, and specialized optimizations for Multi-head Latent Attention (MLA).

## Zigzag Chunking for Load Balancing

In standard causal attention, tokens at the end of a sequence attend to many more predecessors than tokens at the beginning. A naive linear split of the sequence across ranks would result in severe computational imbalance, where higher-indexed ranks perform significantly more work.

PithTrain solves this using a **zigzag chunking strategy** [pithtrain/operators/ring_attention.py:2-17](). The global sequence $S$ is split into $2 \times \text{cp\_size}$ chunks of size $block = S / (2 \times \text{cp\_size})$. Each rank $r$ is assigned two non-contiguous chunks:
1.  **Front Block**: Chunk $r$
2.  **Back Block**: Chunk $(2 \times \text{cp\_size}) - r - 1$

This pairing ensures that ranks with "light" early chunks also hold "heavy" late chunks, equalizing the total attention work across all ranks in the CP group [pithtrain/operators/ring_attention.py:14-17]().

### Sequence Sharding Logic
The mapping of chunks to ranks for `cp_size = 4`:
| Chunk Index | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Rank Assignment** | Rank 0 | Rank 1 | Rank 2 | Rank 3 | Rank 3 | Rank 2 | Rank 1 | Rank 0 |

Sources: [pithtrain/operators/ring_attention.py:7-17](), [tests/operators/test_ring_attention.py:33-41]()

## Ring Attention Algorithm

The `zigzag_forward` function implements the ring-based attention mechanism [pithtrain/operators/ring_attention.py:141-213](). The Query ($Q$) tensor remains stationary on its home rank, while Key ($K$) and Value ($V$) tensors rotate around the ring.

### Compute-Communication Overlap
To hide communication latency, PithTrain uses `post_ring_kv` to initiate asynchronous P2P transfers [pithtrain/operators/ring_attention.py:77-102]().
1.  **Step $s$**: Rank $r$ holds $K/V$ from rank $kv = (r - s) \pmod{\text{cp\_size}}$.
2.  **Async Send**: The current $K/V$ are sent to rank $(r+1)$ while the next $K/V$ are received from $(r-1)$ using `batch_isend_irecv` [pithtrain/operators/ring_attention.py:101]().
3.  **Kernel Execution**: While the transfer occurs, the rank executes a Flash Attention kernel on the current $K/V$ buffers.
4.  **Wait**: The rank calls `wait_ring` before starting the next iteration [pithtrain/operators/ring_attention.py:105-107]().

### The Three-Case Flash Schedule
The causal mask in a zigzag layout creates three distinct scenarios for the Flash Attention kernel [pithtrain/operators/ring_attention.py:28-48]():

| Case | Condition | Logic |
| :--- | :--- | :--- |
| **Case 1: Local** | `step == 0` | Full local $Q$ attends to local $K/V$ with `causal=True`. |
| **Case 2: Early** | `step <= cp_rank` | $Q$ attends to the front block of the received $K/V$ with `causal=False`. |
| **Case 3: Late** | `step > cp_rank` | Only the back block of $Q$ (`q_back`) attends to the received $K/V$ with `causal=False`. |

Sources: [pithtrain/operators/ring_attention.py:160-185](), [pithtrain/operators/ring_attention.py:28-48]()

## Online Softmax Merging

Since each step of the ring attention produces partial results, they must be merged using the online softmax technique. The `combine_partial` function [pithtrain/operators/ring_attention.py:111-139]() maintains a running Log-Sum-Exp (LSE) and output accumulator in FP32 to ensure numerical stability.

### Merge Logic
```mermaid
graph TD
    subgraph "combine_partial [pithtrain/operators/ring_attention.py:111]"
    A["partial_out, partial_lse"] --> B{"Is first call?"}
    B -- "Yes" --> C["Return partials as initial state"]
    B -- "No" --> D["Compute weight = sigmoid(partial_lse - running_lse)"]
    D --> E["Update out: out + weight * (partial_out - out)"]
    E --> F["Update lse: lse + softplus(partial_lse - lse)"]
    end
```
Sources: [pithtrain/operators/ring_attention.py:111-139]()

## MLA Ring Attention: "Pass the Latent"

For models using Multi-head Latent Attention (MLA) like DeepSeek-V2, rotating the decompressed KV cache is memory-prohibitive. PithTrain implements a specialized `mla_zigzag_forward` [pithtrain/operators/ring_attention.py:348-435]() that optimizes CP communication.

### The Latent Optimization
Instead of passing large $K/V$ tensors, the CP group rotates the **compressed latent** ($KV_{latent}$) [pithtrain/operators/ring_attention.py:350]().
1.  **Rotate**: Pass the small compressed latent tensor (rank $R$) around the ring.
2.  **Decompress**: Each rank performs the $W_{UK}$ projection locally at every step using `fp8_act_weight_gemm` [pithtrain/operators/ring_attention.py:392]().
3.  **Compute**: Run `mla_flash_attn_func` on the freshly decompressed $K/V$.

This "Pass the Latent" strategy significantly reduces CP communication bandwidth requirements at the cost of redundant local compute (decompression), which is typically a favorable trade-off on NVLink-enabled systems.

### MLA Data Flow
```mermaid
graph LR
    subgraph "Rank r Step s"
    A["Recv latent_kv"] --> B["fp8_act_weight_gemm [pithtrain/layers/deepgemm_fp8_linear.py:62]"]
    B --> C["Decompressed k_nope, value"]
    C --> D["mla_flash_attn_func [pithtrain/operators/flash_attn_v4.py:52]"]
    D --> E["combine_partial"]
    end
    E --> F["Next Step"]
    A -- "Concurrent" --> G["Post latent_kv to Rank r+1"]
```
Sources: [pithtrain/operators/ring_attention.py:383-412](), [pithtrain/layers/deepgemm_fp8_linear.py:62-78]()

## Implementation Details

### Key Functions
- `ring_attention_func`: Autograd wrapper for the zigzag ring attention [pithtrain/operators/ring_attention.py:321-345]().
- `mla_ring_attention_func`: Autograd wrapper for MLA-specific ring attention [pithtrain/operators/ring_attention.py:575-609]().
- `zigzag_backward`: Concurrent dual-ring backward pass. One ring rotates $K/V$ (to re-derive partial outputs), while another rotates $dK/dV$ gradients back to their originating ranks [pithtrain/operators/ring_attention.py:216-318]().

### Verification
Correctness is verified by `test_ring_attention_vs_dense`, which compares the CP implementation against a local Flash Attention reference on the full sequence [tests/operators/test_ring_attention.py:98-101](). It uses `cosine_error` to ensure numerical parity within a tolerance (e.g., $1e-5$ for BF16) [tests/operators/test_ring_attention.py:86-88]().

Sources: [pithtrain/operators/ring_attention.py:216-318](), [tests/operators/test_ring_attention.py:1-101](), [tests/utilities.py:20-26]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [pithtrain/dualpipe/overlap.py](pithtrain/dualpipe/overlap.py)
- [pithtrain/models/__init__.py](pithtrain/models/__init__.py)
- [pithtrain/models/interface.py](pithtrain/models/interface.py)

</details>



PithTrain supports several Mixture-of-Experts (MoE) model families, all designed around a unified 5-stage execution contract. This architecture allows the [DualPipeV Pipeline Engine](#2) to interleave computation and communication seamlessly across different hardware configurations (Hopper/Blackwell).

## The 5-Stage Decoder Layer Abstraction

The central design principle of PithTrain is the decomposition of a transformer decoder layer into five distinct stages. This split is strategically placed at expert-parallel (EP) communication boundaries to maximize overlap between the compute stream and the communication stream.

| # | Stage | Responsibility | Execution Stream |
|---|---|---|---|
| 1 | **Attention** | LayerNorm → Attention → LayerNorm → Expert Routing | Compute |
| 2 | **Dispatch** | All-to-all: Send tokens to ranks holding their assigned experts | **Communication** |
| 3 | **MLP** | Expert / MLP computation on received tokens | Compute |
| 4 | **Combine** | All-to-all: Gather expert outputs back to originating ranks | **Communication** |
| 5 | **Aggregate** | Weighted sum of expert outputs + Residual connection | Compute |

For a detailed breakdown of the interface and the `factory.py` mechanism that handles BF16 vs. FP8 linear layers, see **[Model Protocol and Layer Interface](#4.1)**.

Sources: [docs/architecture.md:61-78](), [pithtrain/dualpipe/overlap.py:4-7]()

## Code Entity Mapping: Model Interface

The following diagram bridges the natural language stages to the specific code entities defined in the `ModelProtocol` and `DecoderLayerProtocol`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Stage 1: Attention & Routing"]
        S2["Stage 2: Dispatch (All-to-All)"]
        S3["Stage 3: MLP / Expert Kernels"]
        S4["Stage 4: Combine (All-to-All)"]
        S5["Stage 5: Aggregate & Residual"]
    end

    subgraph "Code Entity Space: DecoderLayerProtocol"
        direction LR
        S1_C["forward_attn()"]
        S3_C["forward_mlp()"]
        S5_C["forward_aggregate()"]
        REF_C["reference_forward()"]
    end

    subgraph "Code Entity Space: DualPipeV Engine"
        S2_C["stage2_f (overlap.py)"]
        S4_C["stage4_f (overlap.py)"]
    end

    S1 --> S1_C
    S2 --> S2_C
    S3 --> S3_C
    S4 --> S4_C
    S5 --> S5_C
    
    style S2_C stroke-dasharray: 5 5
    style S4_C stroke-dasharray: 5 5
```
Sources: [pithtrain/models/interface.py:33-68](), [pithtrain/dualpipe/overlap.py:121-141](), [docs/architecture.md:84-93]()

## Supported Model Families

PithTrain provides self-contained implementations for several major MoE architectures. Each model implements the `ModelProtocol` [pithtrain/models/interface.py:69-76](), allowing them to be swapped into the training task with minimal configuration changes.

### [GPT-OSS Model (20B and 120B)](#4.2)
A robust MoE architecture featuring Grouped Query Attention (GQA) with attention sinks, YaRN rotary embeddings, and clamped SwiGLU activations. It utilizes a token scatter pipeline for efficient grouped GEMMs and supports massive scaling up to 120B parameters.
*   **Key Files:** `pithtrain/models/gpt_oss.py`

### [DeepSeek-V2-Lite Model](#4.3)
Implements Multi-head Latent Attention (MLA) to compress KV latents, significantly reducing memory overhead during inference and training. It integrates with DualPipeV via `IntermediateTensors` and uses a mix of dense and MoE layers.
*   **Key Files:** `pithtrain/models/deepseek_v2_lite.py`

### [Qwen3 MoE Model](#4.4)
The Qwen3 implementation demonstrates a clean application of the 5-stage protocol. It includes a specific 30B-A3B variant optimized for high-memory nodes (H200/B200) and showcases the default parallelism mesh for 8-GPU setups.
*   **Key Files:** `pithtrain/models/qwen3_moe.py`

Sources: [docs/user-guide.md:35-50](), [docs/architecture.md:113-114]()

## Implementation Contract

All models must satisfy the `ModelProtocol`, which ensures they provide the necessary components for the pipeline engine to function across different `PP` (Pipeline Parallel) ranks.

```mermaid
classDiagram
    class ModelProtocol {
        <<interface>>
        +embed_tokens: Optional[nn.Module]
        +norm: Optional[nn.Module]
        +lm_head: Optional[nn.Module]
        +layers: Dict[str, DecoderLayerProtocol]
    }
    class DecoderLayerProtocol {
        <<interface>>
        +idx: int
        +mlp: DecoderLayerMlpProtocol
        +forward_attn(hidden_states) ForwardAttnOutput
        +forward_mlp(gathered_tokens, expert_idxs, expand_idx) Tensor
        +forward_aggregate(moe_outs, moe_local_idxs, topk_weight, residual) Tensor
        +reference_forward(hidden_states) Tensor
    }
    ModelProtocol "1" *-- "many" DecoderLayerProtocol
```
Sources: [pithtrain/models/interface.py:33-76]()

### Reference Forward
Every layer must implement `reference_forward` [pithtrain/models/interface.py:39-43](). This is a standard, non-decomposed forward pass used by the `validate-correctness` tool to ensure that the optimized 5-stage execution produces results identical to a vanilla implementation.

### Layer Factory
Models do not instantiate `nn.Linear` directly. Instead, they use the `LayerFactory` in `pithtrain/layers/factory.py` to toggle between standard BF16 linear layers and optimized FP8 kernels (DeepGEMM) based on the `TrainingCfg`.

Sources: [docs/architecture.md:108-111]()

---

# Page: Model Protocol and Layer Interface

# Model Protocol and Layer Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/dualpipe/overlap.py](pithtrain/dualpipe/overlap.py)
- [pithtrain/layers/__init__.py](pithtrain/layers/__init__.py)
- [pithtrain/layers/factory.py](pithtrain/layers/factory.py)
- [pithtrain/models/interface.py](pithtrain/models/interface.py)

</details>



The PithTrain codebase relies on a strict structural contract to enable the **DualPipeV** pipeline parallelism engine. Unlike standard PyTorch models that define a monolithic `forward` method, models in PithTrain must decompose their transformer layers into specific stages that allow for fine-grained computation-communication overlap.

This page details the protocols defined in `pithtrain/models/interface.py` and the factory mechanism used to switch between BF16 and FP8 backends.

## 1. The 5-Stage Execution Contract

The core of PithTrain's performance is the ability to interleave the forward pass of one micro-batch with the backward pass of another. To achieve this, every decoder layer must implement a set of methods that correspond to the stages of execution.

### Stage Decomposition
The execution loop in `pithtrain/dualpipe/overlap.py` orchestrates these stages. The "5-stage" contract refers to the logical segments of a transformer layer (especially MoE layers):

1.  **Stage 1 (Attention & Dispatch Preparation):** LayerNorm, Attention, and calculating MoE routing/dispatch indices.
2.  **Stage 2 (Dispatch):** Communicating tokens to experts (All-to-All).
3.  **Stage 3 (MLP/Expert Computation):** The actual feed-forward or MoE expert kernels.
4.  **Stage 4 (Combine):** Communicating tokens back from experts (All-to-All).
5.  **Stage 5 (Aggregate):** Applying top-k weights and the final residual connection.

### Code-to-Logic Mapping
The following diagram illustrates how the `DecoderLayerProtocol` methods map to the execution stages in the `overlapped_forward_backward` loop.

**Model Interface to DualPipeV Execution Mapping**
```mermaid
graph TD
    subgraph "DecoderLayerProtocol (interface.py)"
        FA["forward_attn()"]
        FM["forward_mlp()"]
        FAG["forward_aggregate()"]
        REF["reference_forward()"]
    end

    subgraph "DualPipeV Execution (execution.py / overlap.py)"
        S1["stage1_f (Comp: Attn + Routing)"]
        S2["stage2_f (Comm: Dispatch)"]
        S3["stage3_f (Comp: MLP/Experts)"]
        S4["stage4_f (Comm: Combine)"]
        S5["stage5_f (Comp: Residual/Norm)"]
    end

    FA --> S1
    S2 -- "Uses expert_idxs from FA" --> S2
    FM --> S3
    FAG --> S5
    REF -- "Used in" --> TEST["test_fsdp.py (Validation)"]

    style FA stroke-width:2px
    style FM stroke-width:2px
    style FAG stroke-width:2px
```
Sources: [pithtrain/models/interface.py:33-68](), [pithtrain/dualpipe/overlap.py:127-141]()

## 2. Protocol Definitions

### DecoderLayerProtocol
This is the primary interface for any transformer layer. It requires the layer to be "splittable" so the engine can trigger communication (All-to-All) between the attention and MLP blocks.

| Method | Purpose | Key Inputs | Key Outputs |
| :--- | :--- | :--- | :--- |
| `forward_attn` | Executes Attention and prepares MoE routing. | `hidden_states` | `ForwardAttnOutput` (tokens, weights, splits) |
| `forward_mlp` | Executes the MLP or MoE experts. | `gathered_tokens` | `moe_outs` |
| `forward_aggregate` | Finalizes the layer output. | `moe_outs`, `residual` | `hidden_states` (next layer input) |
| `reference_forward` | Standard non-split forward pass. | `hidden_states` | `hidden_states` |

Sources: [pithtrain/models/interface.py:33-68]()

### ForwardAttnOutput
A `NamedTuple` used to pass complex routing metadata from Stage 1 to subsequent stages. It includes `expert_idxs` for dispatching and `topk_weight` for the final aggregation.
Sources: [pithtrain/models/interface.py:7-20]()

### ModelProtocol
The top-level container that DualPipeV interacts with. It expects a dictionary of `layers` and optional embedding/head modules.
Sources: [pithtrain/models/interface.py:69-76]()

## 3. Data Flow and IntermediateTensors

Because the engine interleaves stages, it cannot rely on the standard Python stack to hold activations. Instead, it uses an `IntermediateTensors` object to store data between stages.

**Data Flow through Protocols**
```mermaid
sequenceDiagram
    participant E as DualPipeV Engine
    participant L as DecoderLayer (Protocol)
    participant IT as IntermediateTensors

    E->>L: forward_attn(hidden_states)
    L-->>E: ForwardAttnOutput
    E->>IT: Store ForwardAttnOutput (Stage 1 Outs)
    Note over E, IT: Comm: All-to-All (Stage 2)
    E->>L: forward_mlp(gathered_tokens)
    L-->>E: MLP Output
    E->>IT: Store MLP Output (Stage 3 Outs)
    Note over E, IT: Comm: All-to-All (Stage 4)
    E->>L: forward_aggregate(moe_outs, residual)
    L-->>E: Final Hidden States
```
Sources: [pithtrain/dualpipe/overlap.py:127-141](), [pithtrain/dualpipe/overlap.py:195-201]()

## 4. Layer Factory and Backend Switching

PithTrain supports both standard BF16 training and high-performance FP8 training using the **DeepGEMM** library. This is managed via `pithtrain/layers/factory.py`.

### ModelImplMode
The `ModelImplMode` class acts as a global toggle for the model's behavior:
*   `use_reference_fwd`: When `True`, the engine bypasses the 5-stage split and uses `reference_forward`. This is used primarily in `test_fsdp.py` to verify that the optimized split implementation matches the mathematical reference.
*   `fp8_training`: Switches between `"disabled"` (standard `nn.Linear`) and `"deep-gemm"` (`FP8Linear`).

### Linear Backend Selection
The factory provides helper functions that return the appropriate class based on the current mode:
*   `get_linear_cls()`: Returns `nn.Linear` or `FP8Linear`.
*   `get_group_linear_cls()`: Returns `GroupLinear` (BF16) or `FP8GroupLinear`.

Sources: [pithtrain/layers/factory.py:6-34]()

## 5. Implementation Requirements for New Models

To implement a new model (e.g., Qwen or GPT-OSS) that satisfies these protocols:

1.  **State Management**: The layer must store its `idx` and provide access to its `mlp` (which must satisfy `DecoderLayerMlpProtocol`).
2.  **MoE Awareness**: If the MLP is an MoE, it must expose `ep_size` and `ep_group` for the engine to handle expert parallelism.
3.  **FSDP Compatibility**: The stages (`forward_attn`, `forward_mlp`, etc.) must be compatible with FSDP2 sharding, often requiring specific registration in the model's `setup_model` phase.

Sources: [pithtrain/models/interface.py:22-37]()

---

# Page: GPT-OSS Model (20B and 120B)

# GPT-OSS Model (20B and 120B)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pretrain_lm/gpt-oss-120b/script.py](examples/pretrain_lm/gpt-oss-120b/script.py)
- [examples/pretrain_lm/gpt-oss-20b/script.py](examples/pretrain_lm/gpt-oss-20b/script.py)
- [pithtrain/models/gpt_oss.py](pithtrain/models/gpt_oss.py)
- [pithtrain/operators/token_scatter.py](pithtrain/operators/token_scatter.py)

</details>



The GPT-OSS model family (20B and 120B variants) represents a high-performance Mixture-of-Experts (MoE) architecture optimized for the DualPipeV execution engine. It utilizes Grouped Query Attention (GQA) with attention sinks, YaRN rotary embeddings for long-context stability, and a specialized token scatter pipeline for efficient grouped GEMM expert computation.

## Model Architecture Overview

The `GptOssModel` is designed to be highly modular, splitting its execution into five distinct stages to facilitate the DualPipeV pipeline parallelism schedule [pithtrain/models/gpt_oss.py:202-211](). 

### Key Architectural Constants
* **SWIGLU_ALPHA**: Set to `1.702`, an architectural constant used as a sigmoid approximation of GELU within the SwiGLU activation [pithtrain/models/gpt_oss.py:38-38]().
* **Attention Sinks**: The model supports attention sinks (initial tokens that receive high attention scores) through `indexed_bias_add` [pithtrain/models/gpt_oss.py:25-25]().

### Configuration Variants
The model is typically configured via JSON files, as seen in the pretraining examples:
* **20B Variant**: Often run with a single pipeline stage and 8 expert parallel ranks [examples/pretrain_lm/gpt-oss-20b/script.py:9-10]().
* **120B Variant**: Typically requires a deeper pipeline (e.g., PP=4) and 8 expert parallel ranks [examples/pretrain_lm/gpt-oss-120b/script.py:9-10]().

## YaRN Rotary Embeddings

GPT-OSS implements YaRN (Yet another RoPE extensioN) for rotary position embeddings, allowing the model to scale to sequence lengths up to 128k tokens [pithtrain/models/gpt_oss.py:72-86]().

The implementation calculates frequency corrections based on "fast" and "slow" beta parameters to handle different frequency ranges differently during interpolation [pithtrain/models/gpt_oss.py:110-121](). It also applies a "mscale" concentration factor to maintain activation variance at long contexts [pithtrain/models/gpt_oss.py:125-131]().

### YaRN Implementation Logic
| Component | Function / Logic |
| :--- | :--- |
| **Correction Range** | `_yarn_find_correction_range` determines which dimensions are interpolated vs. extrapolated [pithtrain/models/gpt_oss.py:49-62](). |
| **Ramp Mask** | `_yarn_linear_ramp_mask` creates a smooth transition between interpolated and non-interpolated frequencies [pithtrain/models/gpt_oss.py:65-69](). |
| **Cache Management** | `_set_cos_sin_cache` pre-calculates and buffers `cos_cached` and `sin_cached` [pithtrain/models/gpt_oss.py:98-131](). |

**Sources:** [pithtrain/models/gpt_oss.py:35-140]()

## MoE and Expert Computation

The MoE layer in GPT-OSS uses a clamped SwiGLU activation and per-expert biases.

### Token Scatter Pipeline
To avoid the overhead of individual PyTorch kernel launches for every expert, GPT-OSS uses a "Token Scatter" pipeline for Grouped GEMMs. This pipeline reorders tokens based on their assigned experts into a contiguous buffer with appropriate padding for hardware alignment.

### Logic Flow: Token Dispatch to Grouped GEMM
The following diagram bridges the high-level MoE logic to the low-level Triton operators.

"GPT-OSS MoE Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (Model Logic)"
        A["GptOssMoE.forward"] --> B["Router / Gate"]
        B --> C["Top-K Selection"]
    end

    subgraph "Code Entity Space (Operators)"
        C --> D["moe_ep_prepare_dispatch"]
        D --> E["precompute_group_indices"]
        E --> F["scatter_for_grouped_gemm"]
        F --> G["FP8GroupLinearFunc / GroupLinearFunc"]
    end

    subgraph "Triton Kernels"
        E --> H["_compute_group_offsets_kernel"]
        F --> I["_scatter_for_grouped_gemm_kernel"]
    end

    D -- "Expert Indices" --> E
    E -- "Grouped MM Offsets" --> F
    F -- "Padded/Sorted Tokens" --> G
```
**Sources:** [pithtrain/models/gpt_oss.py:168-198](), [pithtrain/operators/token_scatter.py:35-152]()

## DualPipeV Integration

The `GptOssLayer` implements the `DecoderLayerProtocol`, splitting its forward pass into 5 stages to enable compute-communication overlap.

### 5-Stage Forward Split
1.  **Stage 1 (Attention Prologue)**: RMSNorm and QKV projection [pithtrain/models/gpt_oss.py:410-415]().
2.  **Stage 2 (Attention Core)**: YaRN RoPE application and Flash Attention [pithtrain/models/gpt_oss.py:431-443]().
3.  **Stage 3 (Attention Epilogue & MLP Prologue)**: Attention output projection and MLP RMSNorm [pithtrain/models/gpt_oss.py:456-464]().
4.  **Stage 4 (MLP Core)**: MoE routing, token scattering, and Grouped GEMM for experts [pithtrain/models/gpt_oss.py:483-503]().
5.  **Stage 5 (MLP Epilogue)**: MoE output projection and residual connection [pithtrain/models/gpt_oss.py:516-524]().

### FP8 Weight Caching
To optimize memory bandwidth, GPT-OSS supports FP8 weight caching across micro-batches. The `FP8WeightCacheControl` class manages the lifecycle of these weights, ensuring they are quantized once and reused across the pipeline's V-shape [pithtrain/models/gpt_oss.py:16-16]().

"GptOssLayer Stage Mapping"
```mermaid
graph LR
    subgraph "DualPipeV Execution"
        S1["stage1_f"]
        S2["stage2_f"]
        S3["stage3_f"]
        S4["stage4_f"]
        S5["stage5_f"]
    end

    subgraph "GptOssLayer Methods"
        S1 --> M1["forward_attn_prologue"]
        S2 --> M2["forward_attn_core"]
        S3 --> M3["forward_attn_epilogue_mlp_prologue"]
        S4 --> M4["forward_mlp_core"]
        S5 --> M5["forward_mlp_epilogue"]
    end

    M1 -- "IntermediateTensors" --> M2
    M2 -- "IntermediateTensors" --> M3
    M3 -- "IntermediateTensors" --> M4
    M4 -- "IntermediateTensors" --> M5
```
**Sources:** [pithtrain/models/gpt_oss.py:388-530](), [pithtrain/dualpipe/execution.py:13-13]()

## Data Flow and Grouped GEMM

The MoE component uses `ScatterForGroupedGemm` to prepare tokens for the `GroupLinearFunc` or `FP8GroupLinearFunc`.

*   **`precompute_group_indices`**: Uses an atomic-based Triton kernel to count tokens per expert and compute offsets with `PADDING_ALIGNMENT` (default 1024) [pithtrain/operators/token_scatter.py:20-47]().
*   **`scatter_for_grouped_gemm`**: Reorders the tokens into the destination buffer and explicitly zeroes out padding rows to prevent garbage values from affecting the GEMM [pithtrain/operators/token_scatter.py:106-129]().
*   **WeightGradStore**: In the backward pass, expert weight gradients are accumulated into a `WeightGradStore` to support the zero-bubble pipeline schedule [pithtrain/models/gpt_oss.py:16-16]().

### Memory Alignment
The system enforces a `_GEMM_ALLOC_ALIGNMENT` of 1024 bytes to ensure that the grouped GEMM kernels (like those from DeepGEMM) can operate at peak performance on Hopper/Blackwell architectures [pithtrain/operators/token_scatter.py:20-20]().

**Sources:** [pithtrain/operators/token_scatter.py:1-152](), [pithtrain/models/gpt_oss.py:483-510]()

---

# Page: DeepSeek-V2-Lite Model

# DeepSeek-V2-Lite Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pretrain_lm/deepseek-v2-lite/script.py](examples/pretrain_lm/deepseek-v2-lite/script.py)
- [pithtrain/models/deepseek_v2_lite.py](pithtrain/models/deepseek_v2_lite.py)

</details>



The `DeepseekV2LiteModel` is a high-performance implementation of the DeepSeek-V2 architecture optimized for the PithTrain engine. It features **Multi-head Latent Attention (MLA)** for efficient inference and training, **YaRN** (Yet another RoPE extension) for long-context positional encoding, and a **MoE (Mixture-of-Experts)** MLP layer utilizing Grouped GEMMs.

## Architecture Overview

The model follows the `ModelProtocol` and `DecoderLayerProtocol` required by the DualPipeV engine, enabling it to participate in 5-stage overlapped pipeline execution.

### Multi-head Latent Attention (MLA)
MLA reduces the KV cache bottleneck by compressing Key and Value vectors into a low-rank latent vector. 
- **Latent Compression**: The model projects hidden states into a compressed latent space ($d_{kv}$) before expanding them into multiple heads.
- **Decoupled RoPE**: To maintain positional information, a small portion of the query and key vectors are decoupled and injected with YaRN rotary embeddings [pithtrain/models/deepseek_v2_lite.py:284-301]().
- **Integration**: The implementation supports both standard `mla_flash_attn_func` and `mla_ring_attention_func` for Context Parallelism [pithtrain/models/deepseek_v2_lite.py:345-364]().

### YaRN Positional Encoding
The model utilizes `DeepseekV2LiteYarnRotaryEmbedding`, which implements the YaRN scaling method to extend the effective context window. It calculates frequency masks and "mscale" values to preserve high-frequency information while interpolating lower frequencies [pithtrain/models/deepseek_v2_lite.py:98-157]().

### Mixture-of-Experts (MoE)
The MoE layer in DeepSeek-V2-Lite uses a "DeepSeek-V2" style routing mechanism:
- **Expert Grouping**: Experts are partitioned across the Expert Parallelism (EP) dimension.
- **Grouped GEMM**: Instead of individual expert loops, it uses `GroupLinear` to execute multiple experts in a single kernel launch [pithtrain/models/deepseek_v2_lite.py:246-271]().
- **Load Balancing**: Integrated with `MoELoadBalanceLossInjector` to track and optimize expert utilization [pithtrain/models/deepseek_v2_lite.py:228-230]().

---

## Code Entity Map: Model Structure

The following diagram maps the high-level architecture components to their specific class implementations and data flow paths within `deepseek_v2_lite.py`.

**Model Entity Relationships**
```mermaid
graph TD
    subgraph "Model Shell"
        M["DeepseekV2LiteModel"] -- "contains" --> L["DeepseekV2LiteDecoderLayer"]
    end

    subgraph "Attention Mechanism (MLA)"
        L -- "calls" --> A["DeepseekV2LiteAttention"]
        A -- "uses" --> Y["DeepseekV2LiteYarnRotaryEmbedding"]
        A -- "executes" --> MLA["mla_flash_attn_func / mla_ring_attention_func"]
    end

    subgraph "MLP / MoE"
        L -- "routes to" --> MLP["DeepseekV2LiteMoE"]
        MLP -- "prepares" --> DIS["moe_ep_prepare_dispatch"]
        DIS -- "computes" --> GL["GroupLinear (Expert GEMMs)"]
    end

    subgraph "DualPipe Integration"
        L -- "implements" --> F1["forward_attn"]
        L -- "implements" --> F2["forward_mlp"]
        L -- "implements" --> F3["forward_aggregate"]
    end

    style M stroke-width:2px
    style L stroke-width:2px
```
Sources: [pithtrain/models/deepseek_v2_lite.py:182-184](), [pithtrain/models/deepseek_v2_lite.py:274-276](), [pithtrain/models/deepseek_v2_lite.py:441-443](), [pithtrain/models/deepseek_v2_lite.py:651-653]()

---

## DualPipe Integration and Data Flow

The `DeepseekV2LiteDecoderLayer` partitions its computation into five distinct stages to facilitate the DualPipeV scheduling algorithm. This partitioning allows for overlapping communication (like `all_to_all` for MoE) with computation.

### Layer Partitioning Logic
The model uses `layer_partition` to split the total number of layers across Pipeline Parallel (PP) ranks [pithtrain/models/deepseek_v2_lite.py:688-692]().

### 5-Stage Execution Flow
Each layer implements the following methods to satisfy the `DecoderLayerProtocol`:

| Stage | Function | Description |
| :--- | :--- | :--- |
| **Stage 1** | `forward_attn` | Performs MLA projection, RoPE application, and attention computation [pithtrain/models/deepseek_v2_lite.py:532-581](). |
| **Stage 2** | `forward_mlp` (Part A) | For MoE layers, this performs the `moe_ep_prepare_dispatch` and `all_to_all` to move tokens to experts [pithtrain/models/deepseek_v2_lite.py:214-230](). |
| **Stage 3** | `forward_mlp` (Part B) | Executes the expert GEMMs using `GroupLinear` [pithtrain/models/deepseek_v2_lite.py:246-271](). |
| **Stage 4** | `forward_aggregate` | Performs the return `all_to_all` and combines expert outputs with the residual connection [pithtrain/models/deepseek_v2_lite.py:611-625](). |
| **Stage 5** | N/A | Handled by the engine for gradient accumulation and weight updates. |

**Data Flow with IntermediateTensors**
```mermaid
sequenceDiagram
    participant IT as IntermediateTensors
    participant ATTN as forward_attn
    participant MOE as forward_mlp
    participant AGG as forward_aggregate

    Note over IT, AGG: Micro-batch starts
    IT->>ATTN: input_tensor
    ATTN->>IT: Store attention_output
    IT->>MOE: attention_output
    Note right of MOE: EP Dispatch & GroupGEMM
    MOE->>IT: Store mlp_output
    IT->>AGG: mlp_output
    AGG->>IT: final_layer_output
    Note over IT, AGG: Micro-batch ends
```
Sources: [pithtrain/models/deepseek_v2_lite.py:532-535](), [pithtrain/models/deepseek_v2_lite.py:601-605](), [pithtrain/models/deepseek_v2_lite.py:611-615]()

---

## Implementation Details

### Multi-head Latent Attention (MLA)
The attention mechanism differs significantly from standard Multi-Head Attention (MHA).
1. **KV Compression**: Hidden states are projected into `kv_lora_rank` [pithtrain/models/deepseek_v2_lite.py:306-310]().
2. **Q Compression**: Queries are also compressed into `q_lora_rank` before expansion [pithtrain/models/deepseek_v2_lite.py:315-320]().
3. **Absorbed Weights**: In the forward pass, the expansion weights for keys/values can be mathematically absorbed into the query projection to save memory, though the training implementation keeps them explicit for gradient correctness [pithtrain/models/deepseek_v2_lite.py:330-340]().

### MoE Grouped GEMM Pipeline
The `DeepseekV2LiteMoE` class orchestrates the expert computation:
- **Routing**: Tokens are assigned to `num_experts_per_tok` experts [pithtrain/models/deepseek_v2_lite.py:214-216]().
- **Token Scatter**: `scatter_for_grouped_gemm` reorganizes tokens to be contiguous for the experts they are assigned to [pithtrain/models/deepseek_v2_lite.py:246-250]().
- **Grouped Execution**: `self.experts` (a `GroupLinear` instance) processes all tokens for all local experts in one call [pithtrain/models/deepseek_v2_lite.py:252-262]().

### Training Configuration
A typical training setup for DeepSeek-V2-Lite involves Expert Parallelism (EP) equal to the number of GPUs (e.g., EP=8 on an 8-GPU node) to distribute the 16 experts [examples/pretrain_lm/deepseek-v2-lite/script.py:11-13]().

Sources:
- `pithtrain/models/deepseek_v2_lite.py`
- `examples/pretrain_lm/deepseek-v2-lite/script.py`
- `pithtrain/dualpipe/execution.py`
- `pithtrain/operators/token_scatter.py`

---

# Page: Qwen3 MoE Model

# Qwen3 MoE Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pretrain_lm/qwen3-30b-a3b/config.json](examples/pretrain_lm/qwen3-30b-a3b/config.json)
- [examples/pretrain_lm/qwen3-30b-a3b/script.py](examples/pretrain_lm/qwen3-30b-a3b/script.py)
- [pithtrain/models/qwen3_moe.py](pithtrain/models/qwen3_moe.py)

</details>



The Qwen3 MoE (Mixture of Experts) model is a high-performance transformer architecture implemented within PithTrain, specifically optimized for the 30B-A3B variant. It utilizes a sparse MoE structure to maintain a large parameter count while significantly reducing the active compute per token. This implementation integrates with the `DualPipeV` engine and `ModelProtocol` to support 4D parallelism (PP, DP, CP, EP) and FP8 training.

Sources: [pithtrain/models/qwen3_moe.py:1-30](), [examples/pretrain_lm/qwen3-30b-a3b/config.json:1-33]()

## Architecture Overview

The `Qwen3MoeModel` implements the standard transformer block with specific modifications for Qwen3's MoE routing and attention mechanisms. It follows the 5-stage execution contract required by the `DualPipeV` pipeline engine.

### Core Components

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Rotary Embedding** | `Qwen3MoeRotaryEmbedding` | Implements RoPE with a configurable base (default 1,000,000) and max position embeddings. [pithtrain/models/qwen3_moe.py:31-89]() |
| **Routing Gate** | `Qwen3MoeGate` | A Top-K router that calculates expert scores and probabilities, supporting `norm_topk_prob`. [pithtrain/models/qwen3_moe.py:183-228]() |
| **Sparse MLP** | `Qwen3MoeSparseMlp` | The MoE layer that manages token dispatch via Expert Parallelism (EP) and expert execution via Grouped GEMMs. [pithtrain/models/qwen3_moe.py:231-318]() |
| **Attention** | `Qwen3MoeAttention` | Multi-Head Attention supporting both standard FlashAttention-4 and Zigzag Ring Attention for Context Parallelism. [pithtrain/models/qwen3_moe.py:350-482]() |

### Natural Language to Code Entity Mapping

The following diagram illustrates how the architectural concepts of Qwen3 map to specific classes and functions in the implementation.

**Qwen3 Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Mixture of Experts Layer"]
        B["Top-K Routing"]
        C["Context Parallelism"]
        D["5-Stage Pipeline"]
    end

    subgraph "Code Entity Space"
        A1["Qwen3MoeSparseMlp"]
        A2["Qwen3MoeExperts"]
        B1["Qwen3MoeGate.compute"]
        B2["moe_ep_prepare_dispatch"]
        C1["ring_attention_func"]
        D1["Qwen3MoeLayer.forward_attn"]
        D2["Qwen3MoeLayer.forward_mlp"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C1
    D --- D1
    D --- D2
```
Sources: [pithtrain/models/qwen3_moe.py:231-318](), [pithtrain/models/qwen3_moe.py:201-228](), [pithtrain/models/qwen3_moe.py:350-482]()

---

## MoE Structure and Implementation

The Qwen3 MoE implementation relies on a sophisticated dispatch pipeline to handle Expert Parallelism across the device mesh.

### Routing and Dispatch
The `Qwen3MoeGate` produces routing weights and indices. These are passed to `moe_ep_prepare_dispatch`, which performs token deduplication to minimize communication overhead across the EP group [pithtrain/models/qwen3_moe.py:18-18](), [pithtrain/models/qwen3_moe.py:201-228]().

### Expert Execution
Expert computation is performed using `Qwen3MoeExperts`, which utilizes `GroupLinear` operators. This allows multiple experts assigned to the same GPU to be processed in a single kernel launch using grouped GEMMs, significantly improving throughput [pithtrain/models/qwen3_moe.py:150-181]().

**MoE Data Flow**
```mermaid
sequenceDiagram
    participant TS as "Token Stream"
    participant G as "Qwen3MoeGate"
    participant D as "moe_ep_prepare_dispatch"
    participant E as "Qwen3MoeExperts (GroupLinear)"
    
    TS->>G: forward(hidden_states)
    G->>G: compute(top_k_indices, weights)
    G->>D: Prepare Dispatch Info
    D->>E: Grouped GEMM (gate_proj, up_proj)
    E->>E: silu_mul()
    E->>E: Grouped GEMM (down_proj)
    E->>TS: Combined Output
```
Sources: [pithtrain/models/qwen3_moe.py:201-228](), [pithtrain/models/qwen3_moe.py:169-181](), [pithtrain/models/qwen3_moe.py:265-318]()

---

## Model Protocol Implementation

`Qwen3MoeModel` and `Qwen3MoeLayer` adhere to the `ModelProtocol` and `DecoderLayerProtocol` to enable `DualPipeV` execution. This requires splitting the forward pass into discrete stages that can be overlapped with communication.

### Layer Stages
The `Qwen3MoeLayer` implements the following key methods:
1.  **`forward_attn`**: Computes RMSNorm followed by the self-attention mechanism [pithtrain/models/qwen3_moe.py:650-669]().
2.  **`forward_mlp`**: Computes RMSNorm followed by the MoE (or dense MLP) block [pithtrain/models/qwen3_moe.py:671-692]().
3.  **`forward_aggregate`**: Merges the residuals from the attention and MLP branches [pithtrain/models/qwen3_moe.py:694-699]().

### Load Balancing
The model integrates `MoELoadBalanceLossInjector` within the `forward_mlp` stage to calculate and inject auxiliary losses required to keep expert utilization balanced across the EP ranks [pithtrain/models/qwen3_moe.py:17-17](), [pithtrain/models/qwen3_moe.py:276-279]().

Sources: [pithtrain/models/qwen3_moe.py:610-730]()

---

## Configuration: 30B-A3B Variant

The 30B-A3B variant is the primary example for Qwen3 in PithTrain. It features 128 experts, with 8 experts active per token.

### Example Configuration (`config.json`)
The model is configured with a hidden size of 2048 and 48 layers.

| Parameter | Value |
| :--- | :--- |
| `num_experts` | 128 |
| `num_experts_per_tok` | 8 |
| `hidden_size` | 2048 |
| `num_attention_heads` | 32 |
| `num_key_value_heads` | 4 (GQA) |
| `moe_intermediate_size` | 768 |

Sources: [examples/pretrain_lm/qwen3-30b-a3b/config.json:10-23]()

### Parallelism Mesh
For a single 8-GPU node (H200/B200), the default parallelism strategy uses 8-way Expert Parallelism (EP=8) with no Pipeline Parallelism (PP=1) or Context Parallelism (CP=1). For 80GB H100 nodes, a 2-node setup with PP=2 and EP=8 is recommended to fit the activation state.

```python
distributed = cfg.distributed
distributed.context_parallel_size = 1
distributed.pipeline_parallel_size = 1
distributed.expert_parallel_size = 8
```
Sources: [examples/pretrain_lm/qwen3-30b-a3b/script.py:10-15]()

---

# Page: Operator Library

# Operator Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [pithtrain/operators/__init__.py](pithtrain/operators/__init__.py)

</details>



The `pithtrain/operators/` layer is the foundation of the framework's performance, containing fused Triton kernels and library-backed operators for compute- and communication-critical paths [docs/architecture.md:33-33]().

## Design Philosophy: The Reference Rule

A strict architectural rule in PithTrain is that **every operator must ship with a PyTorch reference implementation** [docs/architecture.md:52-52](). This allows for:
1.  **Correctness Validation**: Optimized kernels can be compared against the reference in single-GPU unit tests (e.g., `test_clamped_swiglu.py`) [docs/architecture.md:108-111]().
2.  **Debugging**: If a fused kernel is suspected of causing instability, the engine can fall back to the reference implementation to isolate the issue.
3.  **Readability**: The reference implementation serves as executable documentation for the mathematical operation being performed.

## Operator Categories

The library is categorized into four main functional areas, each optimized for the specific demands of MoE and transformer training.

### Expert Parallelism (EP) Pipeline
The EP operators handle the complex task of routing tokens to experts across different GPUs. This pipeline is highly optimized to replace dozens of standard PyTorch launches with a few fused kernels.
*   **Key Entities**: `moe_ep_prepare_dispatch`, `direct_all_to_all`, `scatter_for_grouped_gemm`.
*   **Role**: Manages token deduplication, cross-rank communication with padding alignment, and preparing jagged tensors for expert computation.
*   For details, see [Expert Parallelism Operators (Dispatch, All-to-All, Token Scatter)](#5.1).

### FP8 Training Path
PithTrain provides first-class support for FP8 training using DeepGEMM-backed kernels and custom Triton quantization logic.
*   **Key Entities**: `deepgemm_fp8_quantize.py`, `FP8Linear`, `FP8WeightCacheControl`.
*   **Role**: Handles rowwise/blockwise quantization and manages weight caching across micro-batches to maximize throughput on Hopper and Blackwell architectures.
*   For details, see [FP8 Training: Quantization and Linear Layers](#5.2).

### Grouped GEMM
To efficiently process tokens assigned to different experts, PithTrain uses Grouped GEMM operators that operate on "jagged" or "packed" tensor formats.
*   **Key Entities**: `GroupLinear`, `GroupLinearFunc`, `WeightGradStore`.
*   **Role**: Executes multiple independent matrix multiplications in a single kernel launch and manages deferred weight gradient accumulation for zero-bubble pipeline scheduling.
*   For details, see [GroupLinear and Grouped GEMM](#5.3).

### Attention and Activations
Fused kernels for the standard transformer block components, including state-of-the-art attention and specialized MoE activations.
*   **Key Entities**: `flash_attn_v4.py`, `clamped_swiglu.py`, `indexed_bias_add.py`.
*   **Role**: Provides optimized forward and backward passes for SWIGLU (with alpha=1.702), attention sinks, and high-performance attention via FlashAttention-4.
*   For details, see [Attention and Activation Operators](#5.4).

## System-to-Code Mapping

The following diagrams illustrate how natural language concepts in the operator library map to specific code entities and how they interact during a training step.

### Operator Execution Flow
This diagram shows how operators are invoked during the 5-stage decoder layer execution.

```mermaid
graph TD
    subgraph "Compute Stream"
        S1["Stage 1: forward_attn"] --> OP1["flash_attn_v4.py"]
        S1 --> OP2["moe_ep_prepare_dispatch"]
        S3["Stage 3: forward_mlp"] --> OP3["GroupLinear / FP8GroupLinear"]
        S5["Stage 5: forward_aggregate"] --> OP4["clamped_swiglu.py"]
    end

    subgraph "Communication Stream"
        S2["Stage 2: Dispatch"] --> OP5["direct_all_to_all"]
        S4["Stage 4: Combine"] --> OP6["direct_all_to_all"]
    end

    S1 -.->|"Routing Metadata"| S2
    S2 -.->|"Gathered Tokens"| S3
    S3 -.->|"Expert Outputs"| S4
    S4 -.->|"MoE Outs"| S5
```
**Sources:** [docs/architecture.md:68-78](), [pithtrain/models/interface.py:90-93]()

### FP8 Operator Infrastructure
This diagram maps the FP8 training concepts to the specific classes and files implementing them.

```mermaid
graph BT
    subgraph "pithtrain/operators/deepgemm_fp8_quantize.py"
        Q1["Rowwise Quant"]
        Q2["Blockwise Quant"]
    end

    subgraph "pithtrain/layers/factory.py"
        F1["Linear Factory"]
    end

    subgraph "pithtrain/layers/deepgemm_fp8_linear.py"
        L1["FP8Linear"]
        L2["FP8GroupLinear"]
    end

    Q1 --> L1
    Q2 --> L2
    L1 --> F1
    L2 --> F1
```
**Sources:** [docs/architecture.md:108-111](), [pithtrain/layers/factory.py:1-20]()

## Summary Table

| Category | Primary Files | Key Optimization |
| :--- | :--- | :--- |
| **MoE Routing** | `moe_ep_prepare_dispatch.py`, `direct_all_to_all.py` | Fused token deduplication and padded comms |
| **FP8** | `deepgemm_fp8_quantize.py`, `deepgemm_fp8_linear.py` | Architecture-specific scaling (e8m0/fp32) |
| **GEMM** | `group_linear.py`, `weight_grad_store.py` | Over-allocation safety and deferred Wgrad |
| **Core Ops** | `flash_attn_v4.py`, `clamped_swiglu.py` | Fused activation + gate kernels |

**Sources:** [docs/architecture.md:29-33](), [docs/architecture.md:45-54]()

---

# Page: Expert Parallelism Operators (Dispatch, All-to-All, Token Scatter)

# Expert Parallelism Operators (Dispatch, All-to-All, Token Scatter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/models/gpt_oss.py](pithtrain/models/gpt_oss.py)
- [pithtrain/operators/all_to_all.py](pithtrain/operators/all_to_all.py)
- [pithtrain/operators/deepgemm_fp8_quantize.py](pithtrain/operators/deepgemm_fp8_quantize.py)
- [pithtrain/operators/ep_dispatch.py](pithtrain/operators/ep_dispatch.py)
- [pithtrain/operators/token_scatter.py](pithtrain/operators/token_scatter.py)
- [tests/test_ep_dedup_dispatch.py](tests/test_ep_dedup_dispatch.py)

</details>



This page covers the high-performance MoE (Mixture of Experts) token routing pipeline. In Expert Parallelism (EP), tokens are distributed across different GPUs based on the routing decisions of a gating network. To minimize overhead, PithTrain implements a highly optimized dispatch pipeline that replaces dozens of standard PyTorch operations with fused Triton kernels, featuring token deduplication and alignment-aware communication.

## MoE Token Routing Pipeline

The MoE dispatch pipeline transforms a batch of hidden states into a format suitable for grouped GEMMs across multiple experts distributed over an EP process group.

### 1. Dispatch Preparation and Token Deduplication
The first stage involves calculating which tokens go to which experts and performing **token deduplication**. If a token is routed to multiple experts that reside on the same destination GPU, PithTrain sends that token only once to save communication bandwidth.

This is implemented in `moe_ep_prepare_dispatch` [pithtrain/operators/ep_dispatch.py:193-273](), which utilizes three fused Triton kernels to replace approximately 22 standard PyTorch kernel launches (such as `argsort`, `nonzero`, and `searchsorted`).

#### The Three-Kernel Pipeline
1.  **`_dedup_bincount_kernel`**: Performs atomic-free parallel bincounting using per-CTA private histograms [pithtrain/operators/ep_dispatch.py:37-104](). It produces token counts per expert and unique-token counts per EP rank.
2.  **`_reduce_and_prefix_sum_kernel`**: A single-CTA kernel that reduces the histograms and computes exclusive prefix sums to determine buffer offsets [pithtrain/operators/ep_dispatch.py:107-183](). It also constructs the `send_meta` layout for metadata exchange.
3.  **`_dedup_scatter_expand_kernel`**: Builds the `dispatch_token_idxs` (which tokens to send) and the `expand_idx` (how to map received unique tokens back to the experts that requested them) [pithtrain/operators/ep_dispatch.py:330-410]().

**Sources:** [pithtrain/operators/ep_dispatch.py:1-410](), [tests/test_ep_dedup_dispatch.py:108-173]()

### 2. All-to-All Communication
Once dispatch indices are prepared, tokens are moved across the network using `direct_all_to_all`.

The implementation in `direct_all_to_all` [pithtrain/operators/all_to_all.py:20-47]() includes a critical optimization: **Padding Alignment**. It rounds up the output allocation size to multiples of 1024 rows (`_ALLTOALL_PAD_ALIGNMENT`). This strategy reduces CUDA memory fragmentation by ensuring that varying allocation sizes across different micro-batches fall into the same caching-allocator buckets.

**Sources:** [pithtrain/operators/all_to_all.py:1-47]()

### 3. Grouped GEMM Preparation (Token Scatter)
After receiving tokens from other ranks, they must be organized for efficient computation. MoE layers in PithTrain use Grouped GEMMs (via DeepGEMM or GroupLinear) to process all local experts in a single kernel call.

The `scatter_for_grouped_gemm` function [pithtrain/operators/token_scatter.py:186-231]() reorders tokens by expert assignment and applies zero-padding. This ensures that every expert's input block starts at a memory boundary compatible with the GEMM implementation.

#### Key Components:
*   **`_compute_group_offsets_kernel`**: Calculates the starting positions for each expert in the contiguous GEMM buffer, including padding for alignment [pithtrain/operators/token_scatter.py:36-69]().
*   **`_scatter_for_grouped_gemm_kernel`**: Physically moves the tokens into the padded GEMM buffer and zeros out the padding rows [pithtrain/operators/token_scatter.py:72-151]().
*   **`padded_index_gather`**: A helper used to retrieve tokens from the original hidden states based on the dispatch indices [pithtrain/operators/token_scatter.py:307-338]().

**Sources:** [pithtrain/operators/token_scatter.py:1-338]()

---

## Data Flow: From Token to Expert

The following diagram illustrates the transformation of data from the initial `hidden_states` through the dispatch pipeline to the expert computation.

### Token Routing and Deduplication Flow
"Natural Language Space" (Concepts) to "Code Entity Space" (Implementation)

```mermaid
graph TD
    subgraph "Input Processing"
        HS["hidden_states (M, H)"]
        TI["topk_ids (M, K)"]
    end

    subgraph "pithtrain/operators/ep_dispatch.py"
        FDP["fused_dedup_prepare_dispatch"]
        K1["_dedup_bincount_kernel"]
        K2["_reduce_and_prefix_sum_kernel"]
        K3["_dedup_scatter_expand_kernel"]
    end

    subgraph "Communication & Preparation"
        A2A["direct_all_to_all (all_to_all.py)"]
        SGG["scatter_for_grouped_gemm (token_scatter.py)"]
    end

    HS --> FDP
    TI --> FDP
    FDP --> K1
    K1 --> K2
    K2 --> K3
    
    K3 -- "dispatch_token_idxs" --> A2A
    A2A -- "Received Tokens" --> SGG
    SGG -- "Padded Expert Inputs" --> ExpertGEMM["Grouped GEMM (GroupLinear)"]

    style FDP stroke-width:2px
    style A2A stroke-width:2px
    style SGG stroke-width:2px
```
**Sources:** [pithtrain/operators/ep_dispatch.py:24-33](), [pithtrain/operators/token_scatter.py:153-160](), [pithtrain/models/gpt_oss.py:168-185]()

---

## Technical Detail: Deduplication and Expansion

The deduplication logic is essential for models with $K > 1$ (where a token is sent to multiple experts). 

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `dispatch_token_idxs` | Indices of unique tokens to be sent to a specific rank. | [pithtrain/operators/ep_dispatch.py:330]() |
| `expand_idx` | Mapping used by the receiver to replicate unique tokens into the full expert input slots. | [pithtrain/operators/ep_dispatch.py:331]() |
| `send_meta` | Interleaved metadata containing expert counts and unique token counts. | [pithtrain/operators/ep_dispatch.py:138-140]() |
| `pinned_buffers` | Process-global CPU buffers used for async metadata read-back to avoid stream syncs. | [pithtrain/operators/token_scatter.py:19-32]() |

### Expert Dispatch Execution Flow

This diagram tracks how the `GptOssExperts` module utilizes these operators during a forward pass.

```mermaid
sequenceDiagram
    participant M as GptOssExperts (gpt_oss.py)
    participant E as ep_dispatch.py
    participant C as all_to_all.py
    participant S as token_scatter.py

    M->>E: fused_dedup_prepare_dispatch(topk_ids)
    E-->>M: dispatch_token_idxs, expand_idx, send_meta
    
    M->>S: padded_index_gather(hidden_states, dispatch_token_idxs)
    S-->>M: local_dedup_tokens
    
    Note over M,C: All-to-All Metadata Exchange
    
    M->>C: direct_all_to_all(local_dedup_tokens, ...)
    C-->>M: received_dedup_tokens
    
    M->>S: scatter_for_grouped_gemm(received_dedup_tokens, ...)
    S-->>M: expert_inputs (Grouped GEMM Format)
```
**Sources:** [pithtrain/models/gpt_oss.py:221-270](), [pithtrain/operators/ep_dispatch.py:193-210](), [pithtrain/operators/token_scatter.py:186-190]()

---

# Page: FP8 Training: Quantization and Linear Layers

# FP8 Training: Quantization and Linear Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/layers/deepgemm_fp8_linear.py](pithtrain/layers/deepgemm_fp8_linear.py)
- [pithtrain/operators/all_to_all.py](pithtrain/operators/all_to_all.py)
- [pithtrain/operators/deepgemm_fp8_quantize.py](pithtrain/operators/deepgemm_fp8_quantize.py)
- [pithtrain/operators/ep_dispatch.py](pithtrain/operators/ep_dispatch.py)
- [pithtrain/operators/ring_attention.py](pithtrain/operators/ring_attention.py)
- [tests/operators/test_ring_attention.py](tests/operators/test_ring_attention.py)
- [tests/test_deepgemm_fp8_linear_correctness.py](tests/test_deepgemm_fp8_linear_correctness.py)

</details>



The FP8 training path in PithTrain leverages the DeepGEMM library to perform high-performance 8-bit floating point matrix multiplications. This path includes custom Triton kernels for architecture-aware quantization, specialized linear layer implementations for both dense and MoE (grouped) computation, and a weight caching mechanism to optimize pipeline parallelism performance.

## Architecture-Specific Scaling

PithTrain implements architecture-aware scaling for FP8 quantization to maximize precision on different NVIDIA GPU generations.

| Hardware | Scaling Mode | Scaling Factor Type | Implementation |
| :--- | :--- | :--- | :--- |
| **Blackwell (SM100+)** | `e8m0` | Power-of-2 (MXFP8) | PTX `cvt.rp.satfinite.ue8m0x2.f32` [pithtrain/operators/deepgemm_fp8_quantize.py:49-69]() |
| **Hopper (SM90)** | `fp32` | Power-of-2 (via bit manipulation) | IEEE-754 exponent shift [pithtrain/operators/deepgemm_fp8_quantize.py:73-81]() |

Both modes ensure that quantization and dequantization multiplications are exact by using power-of-2 scales, avoiding mantissa rounding errors [pithtrain/operators/deepgemm_fp8_quantize.py:47-53]().

## Quantization Kernels

The `pithtrain/operators/deepgemm_fp8_quantize.py` module provides fused Triton kernels that combine padding, absolute value, maximum (amax), scaling, and casting into a single pass.

### Key Quantization Functions
*   `fused_rowwise_colwise_cast_to_fp8`: Computes rowwise and colwise quantization in a single tile load [pithtrain/operators/deepgemm_fp8_quantize.py:100-119]().
*   `fused_rowwise_transpose_cast_to_fp8`: Produces rowwise FP8 and its transposed counterpart for weight gradients [pithtrain/operators/deepgemm_fp8_quantize.py:13]().
*   `fused_rowwise_blockwise_transpose_cast_to_fp8`: Fuses rowwise quantization of $X$ and blockwise (128-element) quantization of $X^T$ [pithtrain/operators/deepgemm_fp8_quantize.py:14]().
*   `fused_rowwise_kmajor_cast_to_fp8`: Specifically for Hopper grouped wgrad, writing colwise FP8 output directly in K-major flat layout to eliminate separate transpose steps [pithtrain/operators/deepgemm_fp8_quantize.py:127-130]().

**Sources:** [pithtrain/operators/deepgemm_fp8_quantize.py:1-133](), [pithtrain/layers/deepgemm_fp8_linear.py:1-6]()

## FP8 Linear Layers

The `FP8Linear` and `FP8GroupLinear` classes serve as drop-in replacements for standard PyTorch layers.

### Data Flow and Operations
The forward pass uses `fp8_act_weight_gemm`, which rowwise-quantizes the activation and runs an NT (Non-transposed @ Transposed) GEMM [pithtrain/layers/deepgemm_fp8_linear.py:62-79](). The backward pass uses `fp8_dgrad_wgrad` to compute both the input gradient (dgrad) and weight gradient (wgrad) using the transposed weights and activations saved from the forward pass [pithtrain/layers/deepgemm_fp8_linear.py:81-101]().

### Code Entity Map: FP8 Linear Implementation
This diagram maps the high-level operations to the specific internal functions and custom autograd ops.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FWD["Forward Pass"]
        BWD["Backward Pass"]
        QUANT["Quantization"]
    end

    subgraph "Code Entity Space"
        FWD_OP["pithtrain::fp8_linear_fwd"]
        BWD_OP["pithtrain::fp8_linear_bwd"]
        ACT_W_GEMM["fp8_act_weight_gemm"]
        D_W_GRAD["fp8_dgrad_wgrad"]
        FUSED_QUANT["fused_rowwise_blockwise_transpose_cast_to_fp8"]
    end

    FWD --> FWD_OP
    BWD --> BWD_OP
    FWD_OP --> ACT_W_GEMM
    BWD_OP --> D_W_GRAD
    ACT_W_GEMM --> FUSED_QUANT
```
**Sources:** [pithtrain/layers/deepgemm_fp8_linear.py:62-159](), [pithtrain/operators/deepgemm_fp8_quantize.py:16-17]()

## Weight Caching and Gradient Management

### FP8WeightCacheControl
To optimize performance in pipeline parallel (PP) execution, PithTrain implements `FP8WeightCacheControl`. When enabled, weights are quantized once and cached across micro-batches within a single pipeline step [pithtrain/layers/deepgemm_fp8_linear.py:193-195](). This avoids redundant quantization overhead for the same weights across different micro-batches.

### WeightGradStore Integration
FP8 layers integrate with `WeightGradStore` to support zero-bubble scheduling. If `WeightGradStore.enabled` is True, the wgrad computation is deferred [pithtrain/layers/deepgemm_fp8_linear.py:255-265](). Instead of immediately updating `.grad`, the layer pushes the necessary tensors (gradients and activations) to the store for asynchronous processing [pithtrain/layers/deepgemm_fp8_linear.py:270-280]().

### Data Flow: Quantization and Weight Caching
```mermaid
graph LR
    W_BF16["Weight (BF16)"]
    CACHE_CTRL{"FP8WeightCacheControl"}
    QUANT_KERN["Quantization Kernel"]
    CACHE["Weight Cache"]
    GEMM["DeepGEMM NT Kernel"]
    ACT["Activation (FP8)"]

    W_BF16 --> CACHE_CTRL
    CACHE_CTRL -- "Miss" --> QUANT_KERN
    QUANT_KERN --> CACHE
    CACHE_CTRL -- "Hit" --> CACHE
    CACHE --> GEMM
    ACT --> GEMM
```
**Sources:** [pithtrain/layers/deepgemm_fp8_linear.py:188-280](), [pithtrain/dualpipe/utils.py:15]()

## Grouped Linear for MoE
`FP8GroupLinear` extends FP8 support to Mixture-of-Experts (MoE) layers. It uses `m_grouped_fp8_gemm_nt` to dispatch grouped GEMMs [pithtrain/layers/deepgemm_fp8_linear.py:28-42]().
*   **Blackwell:** Uses `m_grouped_fp8_fp4_gemm_nt_contiguous` with `psum` layout [pithtrain/layers/deepgemm_fp8_linear.py:31-38]().
*   **Hopper:** Uses `m_grouped_fp8_gemm_nt_contiguous` with explicit `group_indices` [pithtrain/layers/deepgemm_fp8_linear.py:40-41]().

**Sources:** [pithtrain/layers/deepgemm_fp8_linear.py:28-42](), [tests/test_deepgemm_fp8_linear_correctness.py:44-55]()

---

# Page: GroupLinear and Grouped GEMM

# GroupLinear and Grouped GEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/layers/__init__.py](pithtrain/layers/__init__.py)
- [pithtrain/layers/group_linear.py](pithtrain/layers/group_linear.py)
- [tests/test_grouped_linear_correctness.py](tests/test_grouped_linear_correctness.py)

</details>



The `GroupLinear` module and its associated autograd function, `GroupLinearFunc`, provide a high-performance implementation for Mixture-of-Experts (MoE) MLP layers. Unlike standard linear layers that apply a single weight matrix to an input batch, `GroupLinear` applies a distinct weight matrix to different segments of a packed input tensor. This is achieved using "Grouped GEMM" (General Matrix Multiply), which allows multiple independent matrix multiplications to be launched in a single kernel call, significantly reducing overhead in MoE expert computation.

## Jagged/Packed Tensor Format

In MoE models, different tokens in a sequence are routed to different experts. To process these efficiently, PithTrain uses a packed format where tokens belonging to different experts are concatenated into a single continuous tensor.

*   **Input Tensor**: A 2D tensor of shape `[M_total, K]`, where `M_total` is the total number of tokens across all experts and `K` is the input feature dimension [[pithtrain/layers/group_linear.py:15-15](), [tests/test_grouped_linear_correctness.py:26-26]()].
*   **Weight Tensor**: A 3D tensor of shape `[num_groups, N, K]`, representing `num_groups` (experts), each with an `[N, K]` weight matrix [[pithtrain/layers/group_linear.py:63-63](), [tests/test_grouped_linear_correctness.py:27-27]()].
*   **Offsets (`grouped_mm_offs`)**: A 1D tensor of cumulative sums of group sizes. If expert 0 has 5 tokens and expert 1 has 3 tokens, `grouped_mm_offs` would be `[5, 8]` [[tests/test_grouped_linear_correctness.py:28-28](), [tests/test_grouped_linear_correctness.py:135-135]()].

### Data Flow: From Scatter to GroupLinear

The preparation of these packed tensors is handled by `scatter_for_grouped_gemm`, which rearranges tokens based on routing decisions to feed into `GroupLinear`.

| Component | Role | Source |
| :--- | :--- | :--- |
| `scatter_for_grouped_gemm` | Produces the packed `input` and `grouped_mm_offs`. | [[pithtrain/operators/token_scatter.py:14-14]()] |
| `GroupLinear` | Performs the expert transformations using `F.grouped_mm`. | [[pithtrain/layers/group_linear.py:51-51]()] |
| `F.grouped_mm` | The underlying PyTorch operator for grouped GEMM. | [[pithtrain/layers/group_linear.py:30-30]()] |

**Sources:** [[pithtrain/layers/group_linear.py:11-32](), [tests/test_grouped_linear_correctness.py:17-54]()]

## GroupLinearFunc and Deferred Wgrad

`GroupLinearFunc` implements the autograd logic for the grouped linear layer. A key optimization in PithTrain is the separation of Data Gradient (Dgrad) and Weight Gradient (Wgrad) to support the **DualPipeV** zero-bubble scheduling.

### Autograd Operations
1.  **Forward**: `output = grouped_mm(input, weight.T)` [[pithtrain/layers/group_linear.py:15-15]()].
2.  **Dgrad (Backward to Input)**: `grad_input = grouped_mm(grad_output, weight)` [[pithtrain/layers/group_linear.py:16-16]()].
3.  **Wgrad (Backward to Weight)**: `weight_grad = grouped_mm(grad_output.T, input)` [[pithtrain/layers/group_linear.py:17-17]()].

### WeightGradStore Integration
To minimize the critical path during the backward pass, `GroupLinearFunc` checks if `WeightGradStore` is enabled. If so, it defers the Wgrad computation by wrapping it in a `partial` function and storing it, allowing the pipeline to proceed immediately to the next Dgrad computation [[pithtrain/layers/group_linear.py:39-46]()].

GroupLinear Autograd Flow
```mermaid
graph TD
    subgraph "Forward Pass"
        A["input [M, K]"] --> C["F.grouped_mm"]
        B["weight [G, N, K]"] --> C
        C --> D["output [M, N]"]
    end

    subgraph "Backward Pass (GroupLinearFunc)"
        DY["grad_output (dy)"] --> DGRAD["Dgrad: grouped_mm(dy, weight)"]
        DY --> WGRAD_LOGIC{"WeightGradStore.enabled?"}
        
        WGRAD_LOGIC -- "Yes" --> STORE["WeightGradStore.put(wgrad_fn)"]
        WGRAD_LOGIC -- "No" --> EXEC["Execute wgrad_fn immediately"]
        
        DGRAD --> RET["Return grad_input"]
    end

    subgraph "Deferred Execution"
        STORE -.-> LATER["DualPipeV W-phase"]
        LATER --> WGRAD_OP["grouped_mm(dy.T, input)"]
    end
```
**Sources:** [[pithtrain/layers/group_linear.py:11-50](), [pithtrain/dualpipe/utils.py:8-8]()]

## Over-allocation and Safety Patterns

MoE workloads are dynamic; the number of tokens per expert varies. PithTrain employs specific patterns to handle edge cases like empty experts or memory alignment.

### Zero-Token Safety
If a `GroupLinear` layer receives 0 tokens (e.g., in a micro-batch where no tokens were routed to the local rank's experts), it performs a dummy matmul `input @ self.weight[0].T` [[pithtrain/layers/group_linear.py:73-77]()]. This ensures that the autograd graph remains intact and `grad_fn` is correctly populated, preventing crashes during the backward pass while returning a zero-sized tensor [[pithtrain/layers/group_linear.py:73-77]()].

### Memory Alignment
The `_GEMM_ALLOC_ALIGNMENT` constant (typically 256) is used in the `scatter_for_grouped_gemm` operator to ensure that the memory allocated for grouped GEMM inputs meets hardware requirements, even when the actual token count is small [[tests/test_grouped_linear_correctness.py:14-14]()].

## Implementation Reference

The following diagram maps the logical components of Grouped GEMM to their specific implementations in the codebase.

Code Entity Mapping
```mermaid
classDiagram
    class GroupLinear {
        +weight: nn.Parameter
        +forward(input, offs)
    }
    class GroupLinearFunc {
        +forward(ctx, input, weight, offs)
        +backward(ctx, dy)
    }
    class F_grouped_mm {
        <<External>>
        +grouped_mm(input, weight, offs)
    }
    class WeightGradStore {
        +enabled: bool
        +put(fn)
    }

    GroupLinear ..> GroupLinearFunc : calls apply()
    GroupLinearFunc ..> F_grouped_mm : uses for Fwd/Bwd
    GroupLinearFunc ..> WeightGradStore : defers Wgrad
```

### Reference Comparison
For correctness validation, PithTrain maintains a reference implementation that uses a standard Python loop to iterate over groups and perform individual `torch.matmul` operations [[tests/test_grouped_linear_correctness.py:17-54]()]. This reference is used in unit tests to verify both forward and backward (Dgrad/Wgrad) results against the optimized `F.grouped_mm` path [[tests/test_grouped_linear_correctness.py:110-202]()].

**Sources:** [[pithtrain/layers/group_linear.py:1-79](), [tests/test_grouped_linear_correctness.py:1-202]()]

---

# Page: Attention and Activation Operators

# Attention and Activation Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/operators/clamped_swiglu.py](pithtrain/operators/clamped_swiglu.py)
- [pithtrain/operators/cross_entropy.py](pithtrain/operators/cross_entropy.py)
- [pithtrain/operators/flash_attn_v4.py](pithtrain/operators/flash_attn_v4.py)
- [pithtrain/operators/indexed_bias_add.py](pithtrain/operators/indexed_bias_add.py)
- [pithtrain/operators/silu_mul.py](pithtrain/operators/silu_mul.py)
- [tests/test_clamped_swiglu.py](tests/test_clamped_swiglu.py)
- [tests/test_indexed_bias_add.py](tests/test_indexed_bias_add.py)
- [tests/test_silu_mul.py](tests/test_silu_mul.py)

</details>



This section covers the low-level operator library for attention mechanisms, fused activations, and specialized loss functions. These operators are optimized using Triton and custom PyTorch autograd functions to minimize memory overhead and maximize throughput on Hopper and Blackwell architectures.

## Flash Attention 4 Wrapper

The `pithtrain/operators/flash_attn_v4.py` module provides a wrapper for FlashAttention-4 (CuTeDSL). It utilizes `torch.library.custom_op` to ensure the kernels are traceable by `torch.compile` [pithtrain/operators/flash_attn_v4.py:4-7]().

### Support for MHA/GQA and MLA
The wrapper supports two primary attention layouts:
1.  **Standard MHA/GQA**: Handled via `_mha_fwd` and `_mha_bwd` using a standard `BSHD` layout [pithtrain/operators/flash_attn_v4.py:21-36]().
2.  **Multi-head Latent Attention (MLA)**: Handled via `_mla_fwd` and `_mla_bwd`. This implementation performs a `torch.cat` of the latent (nope) and positional (pe) components before calling the FA4 kernel [pithtrain/operators/flash_attn_v4.py:68-72](). 

The MLA backward pass is specifically wrapped to work around an Inductor SM100 codegen bug that can produce NaNs on asymmetric-dimension gradients [pithtrain/operators/flash_attn_v4.py:63-65](). It manually handles the split and reduction of gradients for the latent and positional embeddings [pithtrain/operators/flash_attn_v4.py:87-90]().

### Data Flow: MLA Attention
The following diagram illustrates the data flow within the MLA wrapper to prepare tensors for the FA4 kernel.

**MLA Tensor Composition**
```mermaid
graph TD
    subgraph "Input Tensors"
        QN["q_nope"]
        QP["q_pe"]
        KN["k_nope"]
        KP["k_pe"]
        V["v"]
    end

    subgraph "MLA Logic (_mla_fwd)"
        CAT_Q["torch.cat"]
        CAT_K["torch.cat"]
        EXP["expand"]
    end

    QN --> CAT_Q
    QP --> CAT_Q
    KN --> CAT_K
    KP --> EXP
    EXP --> CAT_K
    
    CAT_Q -- "q" --> FA4["_flash_attn_fwd"]
    CAT_K -- "k" --> FA4
    V -- "v" --> FA4
    
    FA4 --> O["o"]
    FA4 --> LSE["lse"]
```
Sources: [pithtrain/operators/flash_attn_v4.py:67-72]()

## Fused Activation Kernels

The repository includes specialized fused kernels for SwiGLU-style activations. These kernels avoid saving multiple intermediate tensors (like sigmoid outputs) by recomputing them during the backward pass, significantly reducing activation memory pressure [pithtrain/operators/silu_mul.py:4-8]().

### Clamped SwiGLU
Used in GPT-OSS, this operator implements: `(uc + 1) * gc * sigmoid(alpha * gc)` where `gc` and `uc` are clamped versions of the gate and up projections [pithtrain/operators/clamped_swiglu.py:2-4]().
*   **SWIGLU_ALPHA**: Defaults to `1.702` [tests/test_clamped_swiglu.py:10]().
*   **Clamping**: The gate is clamped at an upper `limit`, and the up-projection is symmetrically clamped to `[-limit, +limit]` [pithtrain/operators/clamped_swiglu.py:39-40]().
*   **Implementation**: A single Triton kernel handles the interleaved `gate_up` layout where even columns are gates and odd columns are up-projections [pithtrain/operators/clamped_swiglu.py:33-34]().

### SiLU Mul
A standard fused SwiGLU `silu(gate) * up` is implemented in `silu_mul.py`.
*   **Memory Efficiency**: Only `gate` and `up` are saved for backward; `silu(gate)` is recomputed [pithtrain/operators/silu_mul.py:17-18]().
*   **Numerical Stability**: Computations are performed in `tl.float32` within the Triton kernel before casting back to the input dtype [pithtrain/operators/silu_mul.py:44-49]().

Sources: [pithtrain/operators/clamped_swiglu.py:95-155](), [pithtrain/operators/silu_mul.py:93-143]()

## Indexed Bias Add (Attention Sinks)

The `indexed_bias_add` operator is a critical optimization for MoE patterns and models using attention sinks. In standard PyTorch, `bias[group_ids]` backward uses `index_put_` with atomic adds, which can consume up to 48% of GPU time in some configurations [pithtrain/operators/indexed_bias_add.py:7-9]().

### Segmented Reduction
The `_segment_sum_kernel` replaces atomic operations with a fused per-group reduction [pithtrain/operators/indexed_bias_add.py:10-12]().
*   **Requirement**: Tokens must be sorted by destination expert (non-decreasing `group_ids`), which is guaranteed post-dispatch [pithtrain/operators/indexed_bias_add.py:3-7]().
*   **Parallelism**: One Triton block processes one `(group, h-tile)` pair [pithtrain/operators/indexed_bias_add.py:11]().
*   **Accuracy**: Accumulation is performed in FP32 to avoid the lossy nature of BF16 atomic adds [pithtrain/operators/indexed_bias_add.py:31-32]().

**Indexed Bias Add Execution**
```mermaid
graph LR
    subgraph "Forward Pass"
        X["x (M, H)"]
        BIAS["bias (E, H)"]
        IDS["group_ids (M)"]
        ADD["x + bias[group_ids]"]
    end

    subgraph "Backward Pass (Segmented Sum)"
        GRAD_OUT["grad_out (M, H)"]
        OFFS["grouped_mm_offs (E)"]
        KERNEL["_segment_sum_kernel"]
        B_GRAD["bias_grad (E, H)"]
    end

    X --> ADD
    BIAS --> ADD
    IDS --> ADD
    
    GRAD_OUT --> KERNEL
    OFFS --> KERNEL
    KERNEL --> B_GRAD
```
Sources: [pithtrain/operators/indexed_bias_add.py:20-53](), [pithtrain/operators/indexed_bias_add.py:100-112]()

## Fused Cross Entropy

The `pithtrain/operators/cross_entropy.py` module implements a memory-efficient loss head.

### In-place Gradient Computation
The `CrossEntropy` autograd function overwrites the input logit tensor with gradients during the forward pass [pithtrain/operators/cross_entropy.py:84-85]().
1.  **Forward**: The `cross_entropy_fwd` kernel performs online softmax (calculating max `m` and sum-of-exp `d`) and then writes `(softmax(x_i) - target) / N` directly into the input tensor `inp` [pithtrain/operators/cross_entropy.py:32-36]().
2.  **Backward**: Since the gradients are already stored in the input tensor, the backward pass simply scales the saved `inp` by the `grad_output` [pithtrain/operators/cross_entropy.py:122-125]().

### Numerical Stability
The kernel uses a two-pass online softmax approach to maintain numerical stability in FP32, even if the input logits are BF16/FP16 [pithtrain/operators/cross_entropy.py:53-79]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Algorithm** | Two-pass online softmax + fused reduction [pithtrain/operators/cross_entropy.py:32-36]() |
| **Memory** | Logits overwritten in-place; no extra activation tensor [pithtrain/operators/cross_entropy.py:118-119]() |
| **Reduction** | Mean reduction across non-ignored tokens [pithtrain/operators/cross_entropy.py:117]() |
| **Dtype** | FP32 accumulation; output gradients match input dtype [pithtrain/operators/cross_entropy.py:137-139]() |

Sources: [pithtrain/operators/cross_entropy.py:16-81](), [pithtrain/operators/cross_entropy.py:82-126]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/modules/training.py](pithtrain/modules/training.py)
- [pithtrain/tasks/pretrain_lm.py](pithtrain/tasks/pretrain_lm.py)

</details>



The training infrastructure in PithTrain provides the orchestration layer that connects the model architecture and distributed engine to the data and logging systems. It manages the lifecycle of a training run, including data ingestion with context-parallel sharding, MoE-specific load balancing, distributed checkpointing, and performance monitoring.

The core of this infrastructure is built on a **Configuration (Cfg) and Context (Ctx)** pattern, where static settings are defined in `SlottedDefault` dataclasses and runtime state is held in corresponding context objects.

### System Overview

The training infrastructure is composed of four primary subsystems:

| Subsystem | Primary Responsibility | Key Entities |
| :--- | :--- | :--- |
| **Training Loop** | Orchestrates the step execution, gradient clipping, and optimization. | `pretrain_lm.py`, `TrainingCtx` |
| **MoE Load Balancing** | Manages expert utilization and auxiliary loss injection. | `MoELoadBalanceLossTracker`, `make_load_balance_loss_fn` |
| **Data Pipeline** | Handles mmap-backed sequence loading and zigzag CP sharding. | `MemmapDataset`, `get_global_batch` |
| **Checkpointing** | Provides reshardable, PP-independent state saving and loading. | `AppState`, `to_canonical_model` |

### Code Entity Relationship

The following diagram illustrates how the training task (`pretrain_lm.py`) composes various infrastructure modules to execute a training step.

**Training Infrastructure Composition**
```mermaid
graph TD
    subgraph "Task Layer"
        Task["pretrain_lm.py"]
    end

    subgraph "Infrastructure Modules"
        DL["dataset.py<br/>(MemmapDataset)"]
        LB["load_balance.py<br/>(MoELoadBalanceLossTracker)"]
        CKP["checkpoint.py<br/>(to_canonical_model)"]
        TR["training.py<br/>(TrainingCtx)"]
    end

    subgraph "Execution Flow"
        Task -->|"1. Load Data"| DL
        Task -->|"2. Track MoE"| LB
        Task -->|"3. Save/Load"| CKP
        Task -->|"4. Step Logic"| TR
    end

    style Task stroke-width:2px
```
Sources: [pithtrain/tasks/pretrain_lm.py:42-68](), [pithtrain/modules/training.py:176-193]()

---

### [Training Loop and Pretraining Task](#6.1)

The training loop is centered around `pretrain_lm.py`, which implements the `get_global_batch` logic and the high-level `train` function. It handles the complexities of **Zigzag Context Parallel (CP) sharding**, where global sequences are split into blocks and assigned to ranks to balance causal attention workloads [pithtrain/tasks/pretrain_lm.py:93-104]().

The loop manages:
* **Gradient Clipping**: A custom `clip_grad_norm_` function that performs an all-reduce across both FSDP and Pipeline Parallel groups [pithtrain/tasks/pretrain_lm.py:135-163]().
* **Context Management**: Uses `training_context`, `distributed_context`, and `logging_context` to ensure clean initialization and teardown of hardware resources [pithtrain/tasks/pretrain_lm.py:35-38]().

For details, see [Training Loop and Pretraining Task](#6.1).

### [MoE Load Balance Loss](#6.2)

For Mixture-of-Experts (MoE) models, PithTrain implements sophisticated load balancing to ensure experts are utilized uniformly. The `MoELoadBalanceLossTracker` manages the lifecycle of these losses, while `make_load_balance_loss_fn` supports multiple strategies including micro-batch, global-batch, and sequence-level balancing [pithtrain/modules/training.py:108-119]().

Key features include:
* **Gradient Injection**: Automated injection of auxiliary losses into the backward pass.
* **Distributed Sync**: Global-batch balancing synchronizes expert frequencies across DP and EP ranks [pithtrain/modules/training.py:114-116]().

For details, see [MoE Load Balance Loss](#6.2).

### [Dataset and Corpus Tokenization](#6.3)

The data pipeline is designed for high-throughput training on large-scale corpora. It utilizes `MemmapDataset` for memory-efficient access to binary-packed tokens [pithtrain/modules/training.py:195-199](). 

The infrastructure supports:
* **ConcatDataset**: Seamlessly combining multiple tokenized sources with deterministic seeding [pithtrain/modules/training.py:198-199]().
* **Tokenization Tasks**: Standardized workflows for preparing DCLM datasets for specific model tokenizers (DeepSeek, Qwen3, GPT-OSS).

For details, see [Dataset and Corpus Tokenization](#6.3).

### [Checkpointing and Checkpoint Conversion](#6.4)

PithTrain uses PyTorch Distributed Checkpoint (DCP) but adds a layer of "canonicalization" to ensure checkpoints are reshardable. The `to_canonical_model` and `to_localized_model` functions strip or restore pipeline-specific prefixes (e.g., `module.{N}.`) so that a model trained with one Pipeline Parallel (PP) degree can be resumed with another [pithtrain/tasks/pretrain_lm.py:185-190]().

The `AppState` class encapsulates the model, optimizer, and scheduler state, ensuring that the training state remains consistent across saves [pithtrain/tasks/pretrain_lm.py:166-179]().

For details, see [Checkpointing and Checkpoint Conversion](#6.4).

---

**Code Entity Map**
```mermaid
graph LR
    subgraph "Data Entities"
        MD["MemmapDataset"]
        CD["ConcatDataset"]
    end

    subgraph "State Entities"
        AS["AppState"]
        TC["TrainingCtx"]
    end

    subgraph "Logic Entities"
        GGB["get_global_batch"]
        MLB["MoELoadBalanceLossTracker"]
    end

    GGB -.-> MD
    AS -.-> TC
    TC -.-> CD
    MLB -.-> TC
```
Sources: [pithtrain/modules/training.py:176-199](), [pithtrain/tasks/pretrain_lm.py:70-126](), [pithtrain/tasks/pretrain_lm.py:166-180]()

---

# Page: Training Loop and Pretraining Task

# Training Loop and Pretraining Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/modules/logging.py](pithtrain/modules/logging.py)
- [pithtrain/modules/training.py](pithtrain/modules/training.py)
- [pithtrain/tasks/pretrain_lm.py](pithtrain/tasks/pretrain_lm.py)

</details>



The training loop in PithTrain is orchestrated by the `pithtrain/tasks/pretrain_lm.py` script, which integrates the 4D parallel engine (DualPipeV, FSDP2, Context Parallelism, and Expert Parallelism) into a unified pretraining workflow. The loop is designed for high-throughput language modeling on Hopper and Blackwell architectures, featuring specialized data loading, gradient management, and distributed synchronization.

### Configuration and Context Management

PithTrain uses a nested configuration pattern where `PretrainLMCfg` composes sub-configs for distributed setup, training hyperparameters, and logging. The corresponding `PretrainLMCtx` holds the live state (model, optimizer, dataset handles) initialized by these configs.

| Component | Configuration Class | Context Class | Primary Role |
| :--- | :--- | :--- | :--- |
| **Distributed** | `DistributedCfg` | `DistributedCtx` | Device mesh, process groups, and rank info. |
| **Training** | `TrainingCfg` | `TrainingCtx` | Model selection, LR schedule, batch sizes, and dataset. |
| **Logging** | `LoggingCfg` | `LoggingCtx` | Stdout and Weights & Biases integration. |

The training environment is initialized using the `training_context` manager, which handles model setup, FSDP2 wrapping, and optimizer/scheduler instantiation [pithtrain/modules/training.py:246-281]().

**Sources:**
- [pithtrain/tasks/pretrain_lm.py:43-68]()
- [pithtrain/modules/training.py:32-174]()
- [pithtrain/modules/training.py:246-281]()

---

### Data Loading and Zigzag CP Sharding

The `get_global_batch` function manages the distribution of data across the device mesh. While Data Parallelism (DP) and Expert Parallelism (EP) follow standard sharding, Context Parallelism (CP) utilizes a "zigzag" strategy to balance the causal workload in Ring Attention.

#### Zigzag Sharding Logic
Instead of a contiguous slice, each CP rank $r$ receives two non-contiguous chunks from the sequence: the $r$-th chunk and the mirror $(2 \cdot \text{cp\_size} - r - 1)$-th chunk [pithtrain/tasks/pretrain_lm.py:93-104](). This ensures that the total number of attention blocks computed is balanced across all ranks in the ring.

#### Global Batch Composition
1. **Effective Batch Size**: Calculated as `micro_batch_size * dp_size * ep_size` [pithtrain/tasks/pretrain_lm.py:89]().
2. **Local Batch Size**: The number of sequences processed by one rank-set per global step, calculated as `global_batch_size // (dp_size * ep_size)` [pithtrain/tasks/pretrain_lm.py:90]().
3. **Memmap Access**: Samples are read from `MemmapDataset` using `get_chunk` to fetch specific sequence blocks directly into pre-allocated host buffers before transferring to GPU [pithtrain/tasks/pretrain_lm.py:113-125]().

**Data Flow Diagram: Global Batch to Device Mesh**

```mermaid
graph TD
    subgraph "Natural Language Space"
        DS["MemmapDataset (.bin files)"]
        SEQ["Global Sequence [L]"]
    end

    subgraph "Code Entity Space: get_global_batch"
        CP_SHARD["Zigzag CP Sharding Logic"]
        FETCH["dataset.get_chunk()"]
        BUF["local_tokens / local_labels"]
    end

    DS --> FETCH
    SEQ --> CP_SHARD
    CP_SHARD --> FETCH
    FETCH --> BUF
    BUF -->|".to(device)"| DP_EP_MESH["DP x EP x CP Mesh"]

    style CP_SHARD stroke-dasharray: 5 5
```

**Sources:**
- [pithtrain/tasks/pretrain_lm.py:70-126]()
- [pithtrain/modules/dataset.py:12-45]()

---

### The Training Step

The core loop iterates through `max_steps`, performing a multi-stage update process. Each step involves the DualPipeV pipeline execution, gradient synchronization, and optimizer updates.

#### 1. Forward and Backward Pass
The model execution is encapsulated in `model.step()`, which triggers the `DualPipeV` 8-step scheduling algorithm [pithtrain/tasks/pretrain_lm.py:284](). This call handles the overlapped execution of forward, backward, and weight-gradient passes across micro-batches.

#### 2. Loss Aggregation and CP All-Reduce
Losses are initially calculated locally. Because Context Parallelism shards the sequence, the cross-entropy loss must be averaged across the CP group to represent the full sequence loss [pithtrain/tasks/pretrain_lm.py:293-296]().

#### 3. Gradient Clipping
Gradient clipping is performed globally across all parallel dimensions. The `clip_grad_norm_` function:
1. Collects local gradients (handling `DTensor` sharding from FSDP2) [pithtrain/tasks/pretrain_lm.py:141-148]().
2. Computes the local L2 norm squared.
3. Performs a global `all_reduce` (SUM) across the entire world group [pithtrain/tasks/pretrain_lm.py:156]().
4. Scales gradients by the global `clip_coef` [pithtrain/tasks/pretrain_lm.py:158-163]().

#### 4. Optimizer and Scheduler Update
The optimizer updates weights, and the `LRScheduler` (typically a `SequentialLR` combining linear warmup and cosine annealing) adjusts the learning rate [pithtrain/modules/training.py:228-244]().

**Sequence Diagram: Single Training Step**

```mermaid
sequenceDiagram
    participant L as Loop (pretrain_lm.py)
    participant D as DualPipeV (model.step)
    participant F as FSDP2/CP
    participant O as Optimizer

    L->>L: get_global_batch()
    L->>D: step(tokens, labels)
    Note over D: Overlapped Fwd/Bwd/Wgrad
    D-->>L: micro-batch losses
    L->>F: CP all_reduce(loss)
    L->>L: clip_grad_norm_()
    Note over L: Global All-Reduce of Norms
    L->>O: optimizer.step()
    L->>O: scheduler.step()
    L->>L: Log to WandB / Stdout
```

**Sources:**
- [pithtrain/tasks/pretrain_lm.py:280-316]()
- [pithtrain/tasks/pretrain_lm.py:136-163]()
- [pithtrain/modules/training.py:228-244]()

---

### Logging and Monitoring

PithTrain implements a lazy logging strategy to ensure metrics are only recorded for successful steps.

- **WandB Activation**: `activate_wandb` is called during the first training step to initialize the run and upload the full `PretrainLMCfg` [pithtrain/modules/logging.py:108-126]().
- **Metric Tracking**: The `LoggingCtx` tracks standard metrics:
    - `train/cross-entropy-loss`
    - `train/load-balance-loss` (for MoE models)
    - `train/gradient-norm`
    - `infra/tokens-per-second` [pithtrain/modules/logging.py:99-106]()
- **Profiling**: The loop supports triggered profiling via Nsight Systems (`nsys_start`/`nsys_stop`) and PyTorch memory snapshots [pithtrain/modules/training.py:133-174]().

**Sources:**
- [pithtrain/modules/logging.py:86-126]()
- [pithtrain/tasks/pretrain_lm.py:318-344]()
- [pithtrain/modules/training.py:133-174]()

---

# Page: MoE Load Balance Loss

# MoE Load Balance Loss

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/modules/load_balance.py](pithtrain/modules/load_balance.py)
- [pithtrain/modules/training.py](pithtrain/modules/training.py)

</details>



The MoE Load Balance Loss system in PithTrain ensures that tokens are distributed effectively across experts in Mixture-of-Experts (MoE) layers. It provides multiple strategies for calculating load balance (LB) loss, handles distributed synchronization across various parallelism groups (DP, EP, CP), and implements a non-intrusive gradient injection mechanism to integrate with the model's computation graph.

### Core Architecture and Data Flow

The system is centered around the `make_load_balance_loss_fn` factory and the `MoELoadBalanceLossTracker`. The tracker manages the lifecycle of loss objects across training steps, while the injector ensures the loss contributes to the backward pass without altering the forward activations.

#### System Entity Mapping

The following diagram maps the conceptual MoE Load Balance components to their specific implementations in the codebase.

**MoE Load Balance Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LB_STRAT["Loss Strategy"]
        LB_INJECT["Gradient Injection"]
        LB_SYNC["Distributed Sync"]
        LB_TRACK["Lifecycle Management"]
    end

    subgraph "Code Entity Space"
        direction TB
        MB_LB["MicroBatchLoadBalanceLoss"]
        GB_LB["GlobalBatchLoadBalanceLoss"]
        SEQ_LB["SequenceLevelLoadBalanceLoss"]
        INJECTOR["MoELoadBalanceLossInjector"]
        TRACKER["MoELoadBalanceLossTracker"]
        FACTORY["make_load_balance_loss_fn"]
    end

    LB_STRAT --> MB_LB
    LB_STRAT --> GB_LB
    LB_STRAT --> SEQ_LB
    LB_INJECT --> INJECTOR
    LB_SYNC --> GB_LB
    LB_SYNC --> SEQ_LB
    LB_TRACK --> TRACKER
    FACTORY -.-> MB_LB
    FACTORY -.-> GB_LB
    FACTORY -.-> SEQ_LB

    style MB_LB stroke-dasharray: 5 5
    style GB_LB stroke-dasharray: 5 5
    style SEQ_LB stroke-dasharray: 5 5
```
**Sources:** [pithtrain/modules/load_balance.py:37-188](), [pithtrain/modules/load_balance.py:205-227]()

### Loss Strategies

PithTrain supports three distinct strategies for calculating the auxiliary load balance loss, configured via `moe_load_balance_type` in `TrainingCfg` [pithtrain/modules/training.py:108-119]().

| Strategy | Class | Description |
| :--- | :--- | :--- |
| **Micro-batch** | `MicroBatchLoadBalanceLoss` | Computed per micro-batch. Follows the standard formulation: $loss = coeff \cdot E \cdot \sum(f_i \cdot P_i)$ [pithtrain/modules/load_balance.py:37-45](). |
| **Global-batch** | `GlobalBatchLoadBalanceLoss` | Synchronizes expert frequencies across DP x EP ranks via all-reduce and accumulates counts across gradient accumulation steps [pithtrain/modules/load_balance.py:70-81](). |
| **Sequence-level** | `SequenceLevelLoadBalanceLoss` | Computes loss independently per sequence then averages over the batch. All-reduces counts across CP ranks to handle sequence chunking [pithtrain/modules/load_balance.py:135-147](). |

**Sources:** [pithtrain/modules/load_balance.py:37-188](), [pithtrain/modules/training.py:108-119]()

### Implementation Details

#### 1. Gradient Injection
The `MoELoadBalanceLossInjector` is a `torch.autograd.Function` that attaches the LB loss to the computation graph. In the `forward` pass, it saves the loss and returns the original output tensor unchanged [pithtrain/modules/load_balance.py:27-29](). In the `backward` pass, it injects the gradient of the loss (a tensor of ones) into the graph [pithtrain/modules/load_balance.py:32-34]().

#### 2. Expert Token Counting
To avoid the synchronous `.item()` call inside standard `torch.bincount`, PithTrain uses `_expert_token_counts`. It utilizes `scatter_add_` with a stride-0 view of a single constant to count occurrences efficiently on the GPU [pithtrain/modules/load_balance.py:9-17]().

#### 3. Distributed Synchronization
The loss functions interact with the `DeviceMesh` to perform necessary reductions:
* **Global-batch:** Performs `all_reduce` on `tokens_per_expert` across the combined DP and EP process group [pithtrain/modules/load_balance.py:117-118]().
* **Sequence-level:** Performs `all_reduce` across the Context Parallel (CP) group to ensure the expert fraction $f$ is normalized by the full sequence length even when the sequence is split across ranks [pithtrain/modules/load_balance.py:161-164]().

**Sources:** [pithtrain/modules/load_balance.py:9-34](), [pithtrain/modules/load_balance.py:117-118](), [pithtrain/modules/load_balance.py:161-164]()

### Lifecycle Management

The `MoELoadBalanceLossTracker` acts as a container for all LB loss instances created across different MoE layers. It provides a centralized `reset()` method called at the end of every optimizer step to clear accumulation buffers (primarily for the Global-batch strategy) [pithtrain/modules/load_balance.py:221-227]().

**Loss Initialization and Tracking Flow**
```mermaid
sequenceDiagram
    participant T as Pretrain Task
    participant F as make_load_balance_loss_fn
    participant TR as MoELoadBalanceLossTracker
    participant L as Loss Instance (e.g. GlobalBatch)

    T->>F: Request Loss Function
    F->>L: Instantiate Loss
    F->>TR: Register Loss Instance
    F->>T: Return Loss Closure
    
    loop Every Micro-Batch
        T->>L: __call__(scores, topk_idx)
        L->>L: Accumulate Counts (In-place)
    end

    T->>TR: reset() after Optimizer Step
    TR->>L: reset()
    L->>L: zero_() buffers
```
**Sources:** [pithtrain/modules/load_balance.py:205-256](), [pithtrain/modules/training.py:535-536]()

### Configuration and Integration

The load balance loss is integrated into the training loop via the `TrainingCfg`. The coefficient `moe_load_balance_coef` determines the strength of the penalty [pithtrain/modules/training.py:102-106](). 

During model setup, `make_load_balance_loss_fn` is called, which captures the distributed context (DP, EP, and CP groups) from the `DistributedCtx` to initialize the loss strategies with the correct process groups [pithtrain/modules/load_balance.py:230-256]().

**Sources:** [pithtrain/modules/training.py:102-119](), [pithtrain/modules/load_balance.py:230-256]()

---

# Page: Dataset and Corpus Tokenization

# Dataset and Corpus Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tokenize_corpus/README.md](examples/tokenize_corpus/README.md)
- [examples/tokenize_corpus/dclm-qwen3/script.py](examples/tokenize_corpus/dclm-qwen3/script.py)
- [pithtrain/modules/dataset.py](pithtrain/modules/dataset.py)
- [pithtrain/tasks/tokenize_corpus.py](pithtrain/tasks/tokenize_corpus.py)

</details>



This page details the infrastructure for preparing and loading large-scale datasets in PithTrain. The system is designed for high-throughput tokenization of raw text into a packed binary format and efficient, memory-mapped data loading during distributed training.

## Tokenization Workflow

The tokenization process converts raw text (typically JSONL or compressed `.zstd` files) into a format optimized for the `MemmapDataset`. This is a one-time preparation step handled by the `tokenize_corpus` task.

### Tokenization Architecture
The system uses a two-level parallelism strategy to balance I/O and compute:
1.  **Leaders**: A set of processes that pull raw files from a shared queue (ordered by size to optimize load balancing) [pithtrain/tasks/tokenize_corpus.py:7-11]().
2.  **Workers**: Each leader manages a `multiprocessing.Pool` of workers that perform the actual tokenization of individual documents within a file [pithtrain/tasks/tokenize_corpus.py:157-158]().

### Data Format
Each input file is transformed into a single `.bin` file containing two concatenated NumPy arrays:
*   **Tokens**: A flat array of token IDs. The system automatically selects the smallest `uint` dtype (uint8, uint16, or uint32) that can accommodate the tokenizer's vocabulary size [pithtrain/tasks/tokenize_corpus.py:105-113]().
*   **Splits**: Cumulative document lengths, allowing for the recovery of document boundaries if needed [pithtrain/tasks/tokenize_corpus.py:127-146]().

### Tokenization Logic (Natural Language to Code)
The following diagram maps the logical flow of raw text to the `Worker` and `Writer` entities.

**Corpus Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW["Raw .jsonl.zst Files"]
        DOCS["Individual Documents"]
    end

    subgraph "Code Entity Space"
        TQ["multiprocessing.Queue"]
        LDR["leader()"]
        WKR["Worker.encode()"]
        WTR["Writer.append()"]
        BIN[".bin file (tokens + splits)"]
    end

    RAW --> TQ
    TQ --> LDR
    LDR --> DOCS
    DOCS --> WKR
    WKR -- "np.ndarray (uintX)" --> WTR
    WTR --> BIN
```
Sources: [pithtrain/tasks/tokenize_corpus.py:71-149](), [pithtrain/tasks/tokenize_corpus.py:151-190]()

## Dataset Classes

PithTrain provides two primary classes for data loading: `MemmapDataset` for individual tokenized files and `ConcatDataset` for combining multiple shards with global shuffling.

### MemmapDataset
The `MemmapDataset` treats a single `.bin` file as a sequence of tokens. It uses `numpy.load(..., mmap_mode="r")` to ensure that only the required pages are read into memory during training [pithtrain/modules/dataset.py:25]().

*   **`__getitem__`**: Returns a tuple of `(tokens, labels)`, where `labels` is the `tokens` array shifted by one position [pithtrain/modules/dataset.py:30-35]().
*   **`get_chunk`**: Specifically designed for Context Parallelism (CP), allowing a rank to read only a specific sub-range of a sequence [pithtrain/modules/dataset.py:37-44]().

### ConcatDataset
`ConcatDataset` aggregates multiple `MemmapDataset` instances and provides a unified index space with global shuffling.

*   **Global Shuffling**: Shuffling is performed on the GPU for speed. `LOCAL_RANK 0` generates a random permutation and saves it to an `indices.npy` file, which all other ranks then memory-map [pithtrain/modules/dataset.py:58-72]().
*   **Index Resolution**: The `_resolve` method uses `np.searchsorted` on a precomputed `offsets` array to map a global index to a specific dataset and its local index [pithtrain/modules/dataset.py:77-82]().

### Data Loading and Shuffling (Natural Language to Code)
This diagram illustrates how global indices are resolved across multiple sharded files.

**Dataset Indexing and Shuffling**
```mermaid
graph TD
    subgraph "Logical View"
        G_IDX["Global Shuffled Index"]
        P_IDX["Permuted Index (indices.npy)"]
    end

    subgraph "Code Entity Space"
        CDS["ConcatDataset"]
        OFF["self.offsets (offsets.npy)"]
        RES["_resolve(idx)"]
        MDS["MemmapDataset"]
        MMAP["np.load(mmap_mode='r')"]
    end

    G_IDX --> CDS
    CDS --> P_IDX
    P_IDX --> RES
    OFF --> RES
    RES --> MDS
    MDS --> MMAP
```
Sources: [pithtrain/modules/dataset.py:47-94]()

## Implementation Details

### Supported Tokenizers and Corpora
PithTrain provides example scripts for tokenizing the DCLM (Data-Centric Language Model) baseline dataset using various model tokenizers:
*   **DeepSeek-V2**: `examples/tokenize_corpus/launch.sh dclm-deepseek-v2` [examples/tokenize_corpus/README.md:9]()
*   **Qwen3**: `examples/tokenize_corpus/launch.sh dclm-qwen3` [examples/tokenize_corpus/README.md:8]()
*   **GPT-OSS**: Compatible with the standard tokenization workflow.

### Tokenization Configuration
The `TokenizeCorpusCfg` class manages the parameters for the tokenization task.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `tokenizer_name` | `str` | Hugging Face model identifier for the tokenizer [pithtrain/tasks/tokenize_corpus.py:47-48](). |
| `source_path` | `Path` | Input directory containing raw text files [pithtrain/tasks/tokenize_corpus.py:50-51](). |
| `output_path` | `Path` | Destination directory for `.bin` files [pithtrain/tasks/tokenize_corpus.py:53-54](). |
| `num_workers` | `int` | Number of parallel processes (defaults to CPU count - 1) [pithtrain/tasks/tokenize_corpus.py:56-57](). |

### Resilience and Resumption
The tokenization task is designed to be resumable. It creates a `.lock` file for every output `.bin` being processed. If the process is interrupted, it skips any `.bin` files that exist without a corresponding `.lock` file on the next run [pithtrain/tasks/tokenize_corpus.py:17-19](), [pithtrain/tasks/tokenize_corpus.py:169-172]().

Sources: [pithtrain/tasks/tokenize_corpus.py:43-62](), [pithtrain/tasks/tokenize_corpus.py:160-190](), [examples/tokenize_corpus/dclm-qwen3/script.py:16-21]()

---

# Page: Checkpointing and Checkpoint Conversion

# Checkpointing and Checkpoint Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/convert_checkpoint/README.md](examples/convert_checkpoint/README.md)
- [examples/convert_checkpoint/gpt-oss-120b/script.py](examples/convert_checkpoint/gpt-oss-120b/script.py)
- [examples/convert_checkpoint/gpt-oss-20b/script.py](examples/convert_checkpoint/gpt-oss-20b/script.py)
- [pithtrain/modules/checkpoint.py](pithtrain/modules/checkpoint.py)
- [pithtrain/modules/distributed.py](pithtrain/modules/distributed.py)
- [pithtrain/tasks/convert_checkpoint/_core.py](pithtrain/tasks/convert_checkpoint/_core.py)
- [pithtrain/tasks/convert_checkpoint/_registry.py](pithtrain/tasks/convert_checkpoint/_registry.py)
- [pithtrain/tasks/convert_checkpoint/gpt_oss.py](pithtrain/tasks/convert_checkpoint/gpt_oss.py)
- [tests/test_fsdp.sh](tests/test_fsdp.sh)

</details>



This section covers the checkpointing infrastructure in PithTrain, focusing on the dual-format strategy (Canonical vs. Localized), the resharding logic required for varying Parallelism (PP/EP/DP) layouts, and the bidirectional conversion between PyTorch Distributed Checkpoint (DCP) and HuggingFace safetensors.

## Checkpoint Formats and Resharding

PithTrain distinguishes between two primary formats for model weights to handle the complexities of Expert Parallelism (EP) and Pipeline Parallelism (PP) during training and storage.

| Format | Scope | Key Characteristics |
| :--- | :--- | :--- |
| **Canonical** | Disk / Storage | No `module.{N}.` prefixes; experts are individually indexed (e.g., `layers.1.mlp.experts.3.weight`). |
| **Localized** | Runtime / GPU | Includes DualPipeV `module.{N}.` prefixes; experts are stacked per EP rank (e.g., `module.0.layers.1.mlp.experts.weight` with shape `[experts_per_rank, ...]`). |

### Canonical vs. Localized Mapping
The mapping between these formats is handled by `pithtrain/modules/checkpoint.py`. This allows a checkpoint saved with one parallelism configuration (e.g., EP=2) to be loaded by another (e.g., EP=4) without manual intervention.

*   **`to_canonical_model`**: Strips DualPipeV stage prefixes and unpacks stacked expert tensors into individual global indices. It uses `unwrap_dtensor_experts` to extract local shards from FSDP2 `DTensor` objects without triggering global `all_gather` operations [pithtrain/modules/checkpoint.py:57-72]().
*   **`to_localized_model`**: Maps canonical FQNs to the current rank's local FQNs and repacks individual experts into the stacked format required by the current EP rank [pithtrain/modules/checkpoint.py:151-162]().

### Data Flow: Checkpoint Resharding
The following diagram illustrates how weights transition from a distributed runtime state to a unified canonical disk format.

**Checkpoint Serialization Flow**
```mermaid
graph TD
    subgraph "Runtime Space (Localized)"
        A["FSDP2 DTensor (Stacked Experts)"]
        B["DualPipeV Stage Prefixes"]
    end

    subgraph "Transformation Logic (checkpoint.py)"
        C["strip_prefix()"]
        D["unwrap_dtensor_experts()"]
        E["unpack()"]
    end

    subgraph "Storage Space (Canonical)"
        F["Individual Expert Keys (0..N)"]
        G["Standard FQNs (no stage prefix)"]
    end

    A --> D
    B --> C
    D --> E
    C --> E
    E --> F
    E --> G
```
Sources: [pithtrain/modules/checkpoint.py:1-30](), [pithtrain/modules/checkpoint.py:111-127]()

## Distributed Checkpoint (DCP) Integration

PithTrain utilizes `torch.distributed.checkpoint` (DCP) for high-performance, sharded I/O. DCP allows each rank to save its portion of the model parameters (sharded by FSDP2) directly to a shared filesystem [pithtrain/tasks/convert_checkpoint/_core.py:80-81]().

### Key Functions
*   **`dcp.save`**: Invoked during training or conversion to write the `state_dict`. In conversion tasks, `no_dist=True` is used to run on a single rank [pithtrain/tasks/convert_checkpoint/_core.py:80]().
*   **`dcp.load`**: Reads sharded data back into a pre-allocated `state_dict`. For conversion, it reads metadata first to determine tensor shapes and dtypes [pithtrain/tasks/convert_checkpoint/_core.py:91-95]().

## Checkpoint Conversion Task

The `convert_checkpoint` task provides bidirectional conversion between HuggingFace (HF) safetensors and PithTrain's DCP format. This is essential for importing pre-trained weights or exporting trained models for inference.

### Conversion Logic Entity Mapping
This diagram bridges the high-level conversion operations to the specific code entities responsible for them.

**Conversion Task Architecture**
```mermaid
graph LR
    subgraph "CLI / Entry"
        CMD["launch(ConvertCheckpointCfg)"]
    end

    subgraph "Core Dispatcher (_core.py)"
        HF2DCP["hf2dcp()"]
        DCP2HF["dcp2hf()"]
    end

    subgraph "Model Specifics (_registry.py)"
        REG["CONVERTERS Registry"]
        GPT_C["GptOssConverter"]
    end

    subgraph "Transformation Hooks"
        DEQ["_dequantize_mxfp4()"]
        POST["postprocess_canonical()"]
    end

    CMD --> HF2DCP
    CMD --> DCP2HF
    HF2DCP --> REG
    DCP2HF --> REG
    REG --> GPT_C
    GPT_C --> DEQ
    GPT_C --> POST
```
Sources: [pithtrain/tasks/convert_checkpoint/_core.py:143-154](), [pithtrain/tasks/convert_checkpoint/_registry.py:39](), [pithtrain/tasks/convert_checkpoint/gpt_oss.py:69-82]()

### Model-Specific Converters
While many models use a generic path, some require specialized handling registered in `CONVERTERS` [pithtrain/tasks/convert_checkpoint/_registry.py:39]().

#### GPT-OSS Converter
The `GptOssConverter` handles unique architectural requirements for the GPT-OSS family:
1.  **MXFP4 Dequantization**: Converts on-disk MXFP4 blocks (with scales biased by 127) into `bfloat16` during `hf2dcp` [pithtrain/tasks/convert_checkpoint/gpt_oss.py:15-43]().
2.  **Expert Transposition**: HF weights for stacked experts are often stored as `[E, in, out]`, while PithTrain's runtime expects `[out, in]` for linear layers. `postprocess_canonical` handles this transpose during `dcp2hf` [pithtrain/tasks/convert_checkpoint/gpt_oss.py:142-169]().

### Usage Examples
Conversion is typically launched via model-specific scripts that download the HF snapshot first.

```python
# Example: hf2dcp for GPT-OSS 20B
cfg = ConvertCheckpointCfg()
cfg.operation = "hf2dcp"
cfg.load_path = Path("workspace/checkpoints/gpt-oss-20b/hf-import")
cfg.save_path = Path("workspace/checkpoints/gpt-oss-20b/torch-dcp/step-00000000")
launch(cfg)
```
Sources: [examples/convert_checkpoint/gpt-oss-20b/script.py:7-14](), [examples/convert_checkpoint/README.md:21-26]()

## Configuration
The conversion process is governed by `ConvertCheckpointCfg`, which defines paths, operations, and shard size limits [pithtrain/tasks/convert_checkpoint/_core.py:28-46]().

| Parameter | Description |
| :--- | :--- |
| `operation` | Either `hf2dcp` or `dcp2hf`. |
| `load_path` | Source directory (safetensors for HF, directory for DCP). |
| `save_path` | Target directory. |
| `max_shard_size` | Maximum size for exported HF safetensor shards (default 8GB). |

Sources: [pithtrain/tasks/convert_checkpoint/_core.py:28-46]()

---

# Page: Developer Tools and Agent Skills

# Developer Tools and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-memory-prints/SKILL.md](.claude/skills/add-memory-prints/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)

</details>



This section provides an overview of the tooling ecosystem surrounding PithTrain. To maintain a high-performance, overlapped pipeline architecture like DualPipeV, the framework provides a suite of tools for memory simulation, performance profiling, and an agent-native workflow system called **Skills**.

The developer tools are designed to bridge the gap between theoretical model configurations and actual hardware execution, ensuring that models fit in memory and utilize GPU compute/communication streams efficiently.

## Memory Estimator

The **Memory Estimator** is a static analysis tool used to predict peak memory usage for a given model and parallelism mesh before launching a training run. It simulates the **8-step DualPipeV schedule** to account for activation storage, weight sharding, and the specific memory overheads of Mixture-of-Experts (MoE) layers.

*   **Core Logic**: Simulates `DualPipeV.step()` to track the lifecycle of `IntermediateTensors`.
*   **MoE Accounting**: Accounts for token deduplication (`m_dedup`), received tokens (`m_recv`), and scattered tokens (`m_scattered`) during expert dispatch.
*   **Reporting**: Provides a categorized breakdown (Weights, Gradients, Optimizer State, Activations) and flags the status as `OK`, `TIGHT`, or `OOM`.

For details, see [Memory Estimator](#7.1).

### Memory Estimation Flow
The diagram below shows how the estimator uses code-defined protocols and schedules to calculate memory.

**Diagram: Memory Estimation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Will Qwen3-30B fit on 8xH100?'"]
    end

    subgraph "Code Entity Space"
        ME["python -m tools.memory_estimator"]
        MPP["ModelMemoryProfile [tools/memory_estimator.py]"]
        AE["ActivationEstimator [tools/memory_estimator.py]"]
        SS["ScheduleSimulator [tools/memory_estimator.py]"]
        DPV["DualPipeV.step() logic [pithtrain/dualpipe/dualpipev.py]"]
    end

    UserReq --> ME
    ME --> MPP
    MPP --> AE
    MPP --> SS
    SS -.->|Simulates| DPV
    AE -.->|References| MPP
```
Sources: [pithtrain/dualpipe/dualpipev.py:100-150](), [tools/memory_estimator.py:1-500]()

---

## Profiling and Benchmarking

PithTrain includes specialized tools for capturing and analyzing **Nsight Systems (nsys)** profiles. Because the framework relies on compute-communication overlap, profiling is focused on verifying that `comm_stream` operations (like Dispatch/Combine) are successfully hidden behind `comp_stream` operations (like Attention/MLP).

*   **Capture**: Automated via `launch_capture.sh` and `capture.py`, using the `cudaProfilerApi` to target specific training steps.
*   **Analysis**: Post-processing scripts classify CUDA streams, compute overlap percentages, and identify bottlenecks in the 5-stage pipeline.
*   **Benchmarks**: Standalone scripts for testing **Ring Attention** (Context Parallelism) and **DeepGEMM FP8** kernels to ensure operator-level performance.

For details, see [Profiling and Benchmarking](#7.2).

Sources: [pithtrain/dualpipe/overlap.py:10-100](), [CLAUDE.md:45-51]()

---

## Agent Skills Reference

PithTrain is designed to be **agent-native**. It includes a `.claude/skills/` directory containing a workflow system that allows AI agents (like Claude Code) to perform complex engineering tasks autonomously. Each "skill" consists of a `SKILL.md` specification and supporting scripts.

### Key Skills
*   **`add-new-model`**: A protocol-driven workflow for implementing `ModelProtocol` and `DecoderLayerProtocol` for new architectures.
*   **`validate-correctness`**: Compares the distributed `DualPipeV` output against a single-GPU `reference_forward` implementation.
*   **`estimate-memory`**: Wraps the memory estimator for rapid iteration on parallelism configurations.
*   **`add-memory-prints`**: Instruments the codebase with `_mem_gb()` and `_SavedTensorsProfiler` to debug OOM issues in real-time.

For details, see [Agent Skills Reference](#7.3).

### Agent-to-Code Mapping
This diagram illustrates how agent skills map natural language intents to specific codebase operations.

**Diagram: Agent Skill Execution Workflow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Intent["'Instrument memory for Qwen3'"]
    end

    subgraph "Agent Skill Space"
        Skill[".claude/skills/add-memory-prints/SKILL.md"]
    end

    subgraph "Code Entity Space"
        DPV_Mod["pithtrain/dualpipe/dualpipev.py"]
        MOD_Mod["pithtrain/dualpipe/modeling.py"]
        LMem["_lmem() helper"]
        STP["_SavedTensorsProfiler class"]
    end

    Intent --> Skill
    Skill -->|Instruments| DPV_Mod
    Skill -->|Instruments| MOD_Mod
    MOD_Mod --> LMem
    MOD_Mod --> STP
```
Sources: [.claude/skills/add-memory-prints/SKILL.md:1-155](), [pithtrain/models/interface.py:1-106]()

---

## Tooling Summary Table

| Category | Tool / Skill | Primary File(s) | Purpose |
| :--- | :--- | :--- | :--- |
| **Memory** | `memory_estimator` | [tools/memory_estimator.py]() | Predict peak GiB for (PP, DP, CP, EP) meshes. |
| **Memory** | `add-memory-prints` | [.claude/skills/add-memory-prints/SKILL.md]() | Inject live memory logging into `DualPipeV`. |
| **Profiling** | `capture-nsys-profile` | [.claude/skills/capture-nsys-profile/SKILL.md]() | Automate Nsight Systems trace generation. |
| **Profiling** | `analyze-nsys-profile` | [.claude/skills/analyze-nsys-profile/SKILL.md]() | Calculate compute/comm overlap ratios. |
| **Models** | `add-new-model` | [.claude/skills/add-new-model/SKILL.md]() | Guide implementation of `ModelProtocol`. |
| **Testing** | `validate-correctness` | [.claude/skills/validate-correctness/SKILL.md]() | Compare distributed vs. reference gradients. |

Sources: [CLAUDE.md:68-73](), [docs/architecture.md:45-54](), [.claude/skills/add-memory-prints/SKILL.md:38-133]()

---

# Page: Memory Estimator

# Memory Estimator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/estimate-memory/SKILL.md](.claude/skills/estimate-memory/SKILL.md)
- [tools/__init__.py](tools/__init__.py)
- [tools/memory_estimator/__init__.py](tools/memory_estimator/__init__.py)
- [tools/memory_estimator/__main__.py](tools/memory_estimator/__main__.py)
- [tools/memory_estimator/activation_profile.py](tools/memory_estimator/activation_profile.py)
- [tools/memory_estimator/model_profile.py](tools/memory_estimator/model_profile.py)
- [tools/memory_estimator/report.py](tools/memory_estimator/report.py)
- [tools/memory_estimator/schedule_simulator.py](tools/memory_estimator/schedule_simulator.py)
- [tools/memory_estimator/tensor_spec.py](tools/memory_estimator/tensor_spec.py)
- [tools/tests/test_memory_estimator.py](tools/tests/test_memory_estimator.py)

</details>



The Memory Estimator is a CPU-only analytical tool designed to simulate the full **DualPipeV** 8-step pipeline schedule and estimate peak GPU memory usage per rank. It accounts for model parameters, FSDP sharding, optimizer states, activations, autograd saved tensors, gradients, communication buffers, and non-PyTorch overheads like CUDA context and `torch.compile` codegen.

## Architecture and Data Flow

The estimator is built as a modular system that mirrors the execution logic of the training engine without requiring a GPU or distributed environment. It translates high-level configuration into symbolic `TensorSpec` objects to calculate memory consumption at every event boundary of the pipeline schedule.

### System Entity Map

The following diagram maps the logical components of the memory estimator to their implementation classes and files.

```mermaid
graph TD
    subgraph "CLI Layer"
        CLI["python -m tools.memory_estimator"] --> RunEstimate["run_estimate()"]
    end

    subgraph "Profiling Engines"
        RunEstimate --> MP["ModelMemoryProfile"]
        RunEstimate --> AE["ActivationEstimator"]
        RunEstimate --> SS["ScheduleSimulator"]
    end

    subgraph "Logic & Specs"
        MP -- "Static Memory" --> TS["TensorSpec / MemoryBucket"]
        AE -- "Dynamic Memory" --> TS
        SS -- "Schedule Replay" --> MS["MemorySnapshot"]
    end

    subgraph "Output & Reporting"
        SS --> SR["ScheduleResult"]
        SR --> Report["report.py: print_summary / print_detail"]
    end

    style CLI stroke-width:2px
    style RunEstimate stroke-width:2px
```
Sources: `tools/memory_estimator/__main__.py:1-18`(), `tools/memory_estimator/tensor_spec.py:25-65`(), `tools/memory_estimator/schedule_simulator.py:19-38`()

## Model Profiling (`ModelMemoryProfile`)

The `ModelMemoryProfile` class replicates the layer distribution and FSDP sharding logic used in the actual training engine.

1.  **Layer Distribution**: It matches the algorithm in `pithtrain/dualpipe/layer_partition.py` to distribute decoder layers across pipeline stages, ensuring that edge stages (containing embeddings or heads) stay lighter to compensate for overhead [[tools/memory_estimator/model_profile.py:74-98]]().
2.  **V-Shape Mapping**: It assigns layers to `module0` and `module1` based on the PP rank and the total number of stages ($2 \times PP\_Size$) [[tools/memory_estimator/model_profile.py:132-138]]().
3.  **Static Memory Calculation**:
    *   **Parameters**: Calculates BF16 weights for Attention and MLP/MoE layers [[tools/memory_estimator/model_profile.py:162-212]]().
    *   **FSDP Sharding**: Simulates FSDP2 sharding by dividing parameter sizes by the DP size [[tools/memory_estimator/model_profile.py:237-251]]().
    *   **Optimizer States**: Accounts for Adam optimizer states (Master Weights in FP32 + Momentum + Variance), typically totaling 16 bytes per sharded parameter [[tools/memory_estimator/model_profile.py:253-271]]().

Sources: `tools/memory_estimator/model_profile.py:117-155`(), `tools/memory_estimator/model_profile.py:237-271`()

## MoE Activation Estimation

The `ActivationEstimator` computes the memory required for activations and autograd saved tensors. A critical component is the `TokenCounts` logic, which models the Expert Parallel (EP) communication pipeline.

### MoE Token Accounting
For MoE layers, the estimator accounts for the following token counts:
*   **m_dedup**: Unique tokens after EP deduplication, calculated using the probability that a token is not sent to a specific EP rank: $1 - (\frac{EP-1}{EP})^k$ [[tools/memory_estimator/activation_profile.py:62-66]]().
*   **m_recv**: The average tokens received per EP rank ($m \times k / EP$) [[tools/memory_estimator/activation_profile.py:68-70]]().
*   **m_scattered**: Tokens after expansion for grouped GEMMs, including padding for expert alignment. It applies a `routing_overhead` factor (default 1.2) to account for finite-sample routing variance [[tools/memory_estimator/activation_profile.py:83-89]]().

### Implementation Detail: `ActivationEstimator`
```mermaid
graph LR
    subgraph "ActivationEstimator Flow"
        S1["Stage 1: Attn + Gate"] --> S2["Stage 2: Dispatch"]
        S2 --> S3["Stage 3: Expert MLP"]
        S3 --> S4["Stage 4: Combine"]
        S4 --> S5["Stage 5: Aggregate"]
    end

    S1 -- "Saves" --> AG1["QKV, TopK IDs/Weights"]
    S3 -- "Saves" --> AG3["Scattered Tokens, Expert Outs"]
```
Sources: `tools/memory_estimator/activation_profile.py:121-230`()

## Schedule Simulation (`ScheduleSimulator`)

The `ScheduleSimulator` replays the 8-step DualPipeV algorithm from `dualpipev.py` to track the high-water mark of memory usage.

### 8-Step Simulation Process
The simulator tracks the lifecycle of micro-batches (chunks) across two modules (`module0`, `module1`):
1.  **Forward Chunks**: Increments live activation and autograd records.
2.  **Backward Chunks**: Frees activations, allocates gradients (if not already present), and tracks **WeightGradStore** deferred tensors [[tools/memory_estimator/schedule_simulator.py:102-105]]().
3.  **PP Transfers**: Tracks detached tensors at the last PP rank that persist until the corresponding phase 1 forward starts [[tools/memory_estimator/schedule_simulator.py:184-185]]().

The simulator produces a `ScheduleResult` containing a timeline of `MemorySnapshot` objects [[tools/memory_estimator/schedule_simulator.py:19-35]]().

Sources: `tools/memory_estimator/schedule_simulator.py:93-112`(), `tools/memory_estimator/schedule_simulator.py:174-205`()

## Non-PyTorch Overhead Estimation

The tool includes calibrated estimates for memory consumed outside of PyTorch's caching allocator, based on H100 measurements:

| Phase | Description | Estimated Size (GiB) |
| :--- | :--- | :--- |
| **CUDA Context** | Driver, cuBLAS/cuDNN handles | 0.52 |
| **NCCL World** | Global process group | 0.39 |
| **Device Mesh** | PP, EP, DP groups (scaled by active dims) | 0.40 per dim |
| **FSDP Internal** | Reduce-scatter buffers and state | 0.96 |
| **Runtime** | `torch.compile`, Triton cache, FlashAttn workspace | 2.97 |

Sources: `tools/memory_estimator/__main__.py:32-81`()

## Reporting System

The estimator provides a three-tiered reporting system via `report.py`:

1.  **Summary**: A high-level view of static vs. dynamic memory, total peak, and status (`OK`, `TIGHT`, or `OOM`) [[tools/memory_estimator/report.py:27-108]]().
2.  **Detail**: Per-parameter breakdown and per-chunk activation records (enabled via `--detail`) [[tools/memory_estimator/report.py:111-190]]().
3.  **Timeline**: A step-by-step trace of memory changes through the 8-step schedule (enabled via `--timeline`) [[tools/memory_estimator/report.py:214-239]]().

### Status Definitions
*   **OK**: Fits with >5% headroom.
*   **TIGHT**: Fits but with <5% headroom; vulnerable to routing variance.
*   **OOM**: Estimated peak exceeds GPU capacity [[tools/memory_estimator/report.py:102-107]]().

Sources: `tools/memory_estimator/report.py:1-108`()

---

# Page: Profiling and Benchmarking

# Profiling and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/analyze-nsys-profile/SKILL.md](.claude/skills/analyze-nsys-profile/SKILL.md)
- [.claude/skills/analyze-nsys-profile/scripts/classify_streams.py](.claude/skills/analyze-nsys-profile/scripts/classify_streams.py)
- [.claude/skills/analyze-nsys-profile/scripts/compute_overlap.py](.claude/skills/analyze-nsys-profile/scripts/compute_overlap.py)
- [.claude/skills/capture-nsys-profile/SKILL.md](.claude/skills/capture-nsys-profile/SKILL.md)
- [.claude/skills/capture-nsys-profile/scripts/capture.py](.claude/skills/capture-nsys-profile/scripts/capture.py)
- [.claude/skills/capture-nsys-profile/scripts/launch_capture.sh](.claude/skills/capture-nsys-profile/scripts/launch_capture.sh)
- [.claude/skills/setup-benchmark-inputs/scripts/launch_setup.sh](.claude/skills/setup-benchmark-inputs/scripts/launch_setup.sh)
- [.claude/skills/setup-benchmark-inputs/scripts/setup.py](.claude/skills/setup-benchmark-inputs/scripts/setup.py)
- [.claude/skills/validate-correctness/scripts/launch_validate.sh](.claude/skills/validate-correctness/scripts/launch_validate.sh)
- [benchmarks/operators/bench_ring_attention.py](benchmarks/operators/bench_ring_attention.py)
- [benchmarks/operators/bench_ring_attention.sh](benchmarks/operators/bench_ring_attention.sh)
- [benchmarks/operators/fp8/test_deepgemm.py](benchmarks/operators/fp8/test_deepgemm.py)
- [benchmarks/operators/utilities.py](benchmarks/operators/utilities.py)
- [pithtrain/config.py](pithtrain/config.py)
- [tests/utilities.py](tests/utilities.py)

</details>



This page details the infrastructure for performance analysis and operator benchmarking in PithTrain. The system is designed to provide high-fidelity insights into the DualPipeV scheduler's compute-communication overlap, Expert Parallelism (EP) dispatch overheads, and the efficiency of FP8 kernels.

## Nsight Systems Profiling

PithTrain utilizes NVIDIA Nsight Systems (nsys) for detailed performance tracing. The profiling workflow is integrated into the `.claude/skills/` system to allow for automated capture and analysis of training steps.

### Capture Workflow

Profiling is managed by `launch_capture.sh` and `capture.py`. The system uses the `cudaProfilerApi` to limit trace collection to a specific "steady-state" window, avoiding the overhead of initialization and NCCL startup [[.claude/skills/capture-nsys-profile/scripts/launch_capture.sh:18-19](), [.claude/skills/capture-nsys-profile/scripts/capture.py:67-68]()].

1.  **Warmup**: The training loop runs for 5 warmup steps to ensure CUDA graphs are captured (if enabled) and memory pools are initialized [[.claude/skills/capture-nsys-profile/scripts/capture.py:67-68]()].
2.  **Trigger**: `torch.cuda.profiler.start()` is triggered at the start of step 5 [[.claude/skills/capture-nsys-profile/scripts/capture.py:67-68]()].
3.  **Collection**: The trace captures CUDA kernels, NVTX markers, and CUDA graph nodes [[.claude/skills/capture-nsys-profile/scripts/launch_capture.sh:14-17]()].

### Profile Analysis Skills

Once a `.nsys-rep` file is generated, it is exported to a SQLite database for querying via a set of analysis scripts [[.claude/skills/analyze-nsys-profile/SKILL.md:16-22]()].

| Script | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| `find_window.py` | Locates the median DualPipeV chunk to identify a representative steady-state window [[.claude/skills/analyze-nsys-profile/SKILL.md:31-34]()]. | `extract_window` |
| `classify_streams.py` | Categorizes CUDA streams into `compute` or `communication` (`ep_a2a`, `cp_ring`, `pp_p2p`) [[.claude/skills/analyze-nsys-profile/scripts/classify_streams.py:1-16]()]. | `classify_stream` |
| `compute_overlap.py` | Measures the time-weighted hidden fraction of communication kernels against compute kernels per DualPipeV stage [[.claude/skills/analyze-nsys-profile/scripts/compute_overlap.py:1-8]()]. | `extract_overlap` |

#### Trace Analysis Data Flow
The following diagram illustrates how raw Nsight data is transformed into PithTrain-specific performance metrics.

Title: Nsys Analysis Data Flow
```mermaid
graph TD
    subgraph "Capture Space"
        A["launch_capture.sh"] --> B["capture.py"]
        B --> C["nsys-rep File"]
    end

    subgraph "SQL Space"
        C --> D["nsys export (SQLite)"]
        D --> E["NVTX_EVENTS Table"]
        D --> F["CUDA_KERNELS Table"]
    end

    subgraph "Logic Space"
        E --> G["find_window.py"]
        G --> H["Steady-state Window (start, end)"]
        H --> I["classify_streams.py"]
        F --> J["compute_overlap.py"]
        I --> K["Stream Purpose (ep_a2a, cp_ring, etc.)"]
        J --> L["Exposed Comm Metrics"]
    end
```
Sources: [[.claude/skills/analyze-nsys-profile/SKILL.md:16-45](), [.claude/skills/analyze-nsys-profile/scripts/classify_streams.py:28-32](), [.claude/skills/analyze-nsys-profile/scripts/compute_overlap.py:26-57]()]

## Operator Benchmarking

PithTrain includes specialized benchmarks for critical path operators, particularly those involving context parallelism and FP8 execution.

### Ring Attention Benchmarks

The `bench_ring_attention.py` script measures the latency of `ring_attention_func` across different Context Parallel (CP) sizes and sequence lengths [[benchmarks/operators/bench_ring_attention.py:12-25]()].

*   **Scenarios**: Defined using a string format like `model-cp<N>-s<N>k` (e.g., `qwen3-30b-a3b-cp4-s32k`) [[benchmarks/operators/bench_ring_attention.py:15-22]()].
*   **Metrics**: It reports average forward and backward latency in milliseconds after a warmup phase [[benchmarks/operators/bench_ring_attention.py:27-73]()].
*   **Profile Integration**: The final iteration of the benchmark automatically triggers an nsys profile capture [[benchmarks/operators/bench_ring_attention.py:77-81]()].

### FP8 and DeepGEMM Benchmarks

FP8 performance is evaluated using `test_deepgemm.py`. These benchmarks validate the throughput of `deepgemm_fp8_quantize` and `FP8Linear` layers on Hopper and Blackwell architectures.

## Benchmark Setup and Validation

To ensure benchmarks reflect real-world training performance, the system provides tools to fetch and prepare actual model artifacts.

### Input Preparation

The `setup.py` script in `setup-benchmark-inputs` automates the preparation of minimal datasets and checkpoints required for a representative run [[.claude/skills/setup-benchmark-inputs/scripts/setup.py:1-11]()]:
1.  **Fetch Corpus**: Downloads a shard of the DCLM baseline dataset [[.claude/skills/setup-benchmark-inputs/scripts/setup.py:31-38]()].
2.  **Tokenize**: Processes the raw text into binary tokens using the model's specific tokenizer [[.claude/skills/setup-benchmark-inputs/scripts/setup.py:41-51]()].
3.  **Import Checkpoint**: Downloads HuggingFace safetensors and converts them to the PithTrain Distributed Checkpoint (DCP) format [[.claude/skills/setup-benchmark-inputs/scripts/setup.py:54-71]()].

### Correctness Validation

Before performance is measured, `launch_validate.sh` ensures the model configuration is numerically sound. It uses `cosine_error` to compare outputs against reference implementations [[tests/utilities.py:20-26](), [.claude/skills/validate-correctness/scripts/launch_validate.sh:1-14]()].

#### Code Entity Mapping: Benchmarking System
This diagram maps the CLI entrypoints to the underlying PithTrain modules and configurations.

Title: Benchmarking Code Entity Mapping
```mermaid
graph LR
    subgraph "CLI Layer"
        CLI1["bench_ring_attention.sh"]
        CLI2["launch_capture.sh"]
        CLI3["launch_setup.sh"]
    end

    subgraph "Configuration Entities"
        CFG1["PretrainLMCfg"]
        CFG2["DistributedCfg"]
    end

    subgraph "Logic Entities"
        L1["ring_attention_func"]
        L2["DistributedCtx"]
        L3["launch() task"]
    end

    CLI1 --> L1
    CLI1 --> CFG2
    CLI2 --> CFG1
    CLI2 --> L3
    CLI3 --> L3
    L3 --> L2
```
Sources: [[benchmarks/operators/bench_ring_attention.py:11-12](), [.claude/skills/capture-nsys-profile/scripts/capture.py:7-44](), [.claude/skills/setup-benchmark-inputs/scripts/setup.py:9-11](), [pithtrain/config.py:8-25]()]

## Measurement Conventions

To maintain consistency across different hardware and model configurations, the following conventions are used:
*   **PID Mapping**: The Linux Process ID (PID) is used as the primary join key for per-rank analysis in SQLite traces [[.claude/skills/analyze-nsys-profile/SKILL.md:50-51]()].
*   **Unanimity Rule**: A communication stream is only labeled with a specific purpose (e.g., `ep_a2a`) if *every* kernel launched on that stream within the window shares the same NVTX context [[.claude/skills/analyze-nsys-profile/scripts/classify_streams.py:35-53]()].
*   **Overlap Calculation**: Overlap is defined as the fraction of communication kernel duration that is covered by at least one concurrent compute kernel on a different stream [[.claude/skills/analyze-nsys-profile/scripts/compute_overlap.py:52-56]()].

Sources:
- [[.claude/skills/capture-nsys-profile/scripts/launch_capture.sh:11-26]()]
- [[.claude/skills/capture-nsys-profile/scripts/capture.py:44-69]()]
- [[.claude/skills/analyze-nsys-profile/SKILL.md:26-70]()]
- [[.claude/skills/analyze-nsys-profile/scripts/classify_streams.py:28-72]()]
- [[.claude/skills/analyze-nsys-profile/scripts/compute_overlap.py:26-76]()]
- [[benchmarks/operators/bench_ring_attention.py:25-82]()]
- [[.claude/skills/setup-benchmark-inputs/scripts/setup.py:15-28]()]
- [[tests/utilities.py:20-26]()]

---

# Page: Agent Skills Reference

# Agent Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-memory-prints/SKILL.md](.claude/skills/add-memory-prints/SKILL.md)
- [.claude/skills/add-new-model/SKILL.md](.claude/skills/add-new-model/SKILL.md)
- [.claude/skills/add-new-model/reference/checkpoint.md](.claude/skills/add-new-model/reference/checkpoint.md)
- [.claude/skills/add-new-model/reference/compile.md](.claude/skills/add-new-model/reference/compile.md)
- [.claude/skills/add-new-model/reference/conventions.md](.claude/skills/add-new-model/reference/conventions.md)
- [.claude/skills/add-new-model/reference/pitfalls.md](.claude/skills/add-new-model/reference/pitfalls.md)
- [.claude/skills/add-new-model/reference/protocol.md](.claude/skills/add-new-model/reference/protocol.md)
- [.claude/skills/add-new-model/reference/testing.md](.claude/skills/add-new-model/reference/testing.md)
- [.claude/skills/add-new-model/templates/inference_test.py](.claude/skills/add-new-model/templates/inference_test.py)
- [.claude/skills/add-new-model/templates/model_skeleton.py](.claude/skills/add-new-model/templates/model_skeleton.py)
- [.claude/skills/launch-with-slurm/SKILL.md](.claude/skills/launch-with-slurm/SKILL.md)
- [.claude/skills/setup-benchmark-inputs/SKILL.md](.claude/skills/setup-benchmark-inputs/SKILL.md)
- [.claude/skills/validate-correctness/SKILL.md](.claude/skills/validate-correctness/SKILL.md)
- [.claude/skills/validate-correctness/scripts/validate.py](.claude/skills/validate-correctness/scripts/validate.py)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CLAUDE.md](CLAUDE.md)

</details>



The PithTrain repository is designed to be **agent-native**, utilizing a structured workflow system located in `.claude/skills/`. These skills provide Claude (and other LLM-based agents) with precise protocols, templates, and scripts to perform complex engineering tasks—such as adding new models, profiling performance, or validating training correctness—with high reliability and consistency.

## Skill Architecture

Each skill follows a standard directory structure that separates high-level instructions from executable logic and reference material.

| Component | Path | Purpose |
|:---|:---|:---|
| **SKILL.md** | `.claude/skills/<name>/SKILL.md` | The entry point for the agent. Contains the skill definition, hard rules, and step-by-step execution flow. |
| **Scripts** | `.claude/skills/<name>/scripts/` | Executable Python or Bash scripts that perform the heavy lifting (e.g., launching jobs, parsing logs). |
| **Templates** | `.claude/skills/<name>/templates/` | Boilerplate code (e.g., `model_skeleton.py`) used to scaffold new features. |
| **Reference** | `.claude/skills/<name>/reference/` | Deep-dive technical docs on specific constraints like `compile.md` or `pitfalls.md`. |

### Natural Language to Code Entity Mapping

The following diagram illustrates how the Agent Skills system bridges natural language requests to specific codebase entities.

**Agent Workflow Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Add support for DeepSeek-V3'"]
        UserRequest2["'Is my change breaking loss?'"]
    end

    subgraph "Agent Skill Space (.claude/skills/)"
        SkillAdd["add-new-model/SKILL.md"]
        SkillVal["validate-correctness/SKILL.md"]
        RefProtocol["reference/protocol.md"]
        RefConventions["reference/conventions.md"]
    end

    subgraph "Code Entity Space (pithtrain/)"
        ModelProto["models/interface.py:ModelProtocol"]
        DualPipe["dualpipe/dualpipev.py:DualPipeV"]
        TaskPretrain["tasks/pretrain_lm.py:launch"]
        FSDPTest["tests/test_fsdp.py"]
    end

    UserRequest --> SkillAdd
    UserRequest2 --> SkillVal

    SkillAdd --> RefProtocol
    SkillAdd --> RefConventions
    
    RefProtocol -.->|"Defines 5-stage contract"| ModelProto
    SkillVal -->|"Triggers training task"| TaskPretrain
    SkillAdd -->|"Verifies via"| FSDPTest
    SkillAdd -->|"Integrates with"| DualPipe
```
Sources: [.claude/skills/add-new-model/SKILL.md:1-95](), [.claude/skills/validate-correctness/SKILL.md:1-10](), [.claude/skills/add-new-model/reference/protocol.md:1-22]()

---

## Core Skills Reference

### 1. add-new-model
This is the most complex skill in the repository, providing an end-to-end workflow for integrating a new MoE architecture. It enforces a strict **Phase Gate** system where an agent must complete one phase (e.g., single-GPU sanity) before proceeding to the next (e.g., FSDP scaling).

*   **Key Protocols**: Every model must implement the 5-stage `DecoderLayerProtocol` defined in `pithtrain/models/interface.py` [pithtrain/models/interface.py:1-50]().
*   **Conventions**: Class names and attribute names must mirror HuggingFace exactly to ensure `state_dict` compatibility [.claude/skills/add-new-model/reference/conventions.md:17-46]().
*   **Hard Rules**:
    1.  `fullgraph=True` for all `@torch.compile` regions [.claude/skills/add-new-model/SKILL.md:42-44]().
    2.  Shared experts must be folded into the residual at the end of `forward_attn` [.claude/skills/add-new-model/SKILL.md:46-49]().
    3.  Expert weights must follow the `[E, out, in]` storage layout [.claude/skills/add-new-model/reference/conventions.md:120-144]().

Sources: [.claude/skills/add-new-model/SKILL.md:1-95](), [.claude/skills/add-new-model/reference/protocol.md:1-114](), [.claude/skills/add-new-model/reference/conventions.md:1-120]()

### 2. validate-correctness
Used for regression testing. It compares the loss curves and metrics of the current branch against a base branch (usually `main`).

*   **Implementation**: It uses `git worktree` to check out the base branch into a temporary directory, runs a short training task (typically 25 steps), and then uses `compare.py` to diff the logs [.claude/skills/validate-correctness/SKILL.md:18-49]().
*   **Data Flow**:
    1.  `launch_validate.sh` triggers `pithtrain.tasks.pretrain_lm.launch` [.claude/skills/validate-correctness/scripts/validate.py:61]().
    2.  Metrics are extracted from logs.
    3.  `compare.py` applies a tolerance (default `5e-3`) to cross-entropy and load-balance loss [.claude/skills/validate-correctness/SKILL.md:45-49]().

Sources: [.claude/skills/validate-correctness/SKILL.md:1-56](), [.claude/skills/validate-correctness/scripts/validate.py:1-62]()

### 3. capture-nsys-profile & analyze-nsys-profile
These skills manage the Nsight Systems (nsys) lifecycle.
*   **Capture**: Uses `launch_capture.sh` to wrap `torchrun`, triggering `cudaProfilerStart()` and `Stop()` around the steady-state steps of the `DualPipeV` loop.
*   **Analysis**: Parsers identify CUDA streams, classify them into `comp_stream` or `comm_stream`, and calculate the percentage of compute-communication overlap achieved by the DualPipeV scheduler.

Sources: [CLAUDE.md:87-94](), [pithtrain/dualpipe/dualpipev.py:1-100]()

### 4. estimate-memory & add-memory-prints
Tools for managing the tight memory budget of MoE models.
*   **estimate-memory**: Invokes `python -m tools.memory_estimator` to simulate the memory consumption of a specific (PP, DP, CP, EP) mesh before actual allocation [CLAUDE.md:70-72]().
*   **add-memory-prints**: A source-code instrumentation skill. It injects `_mem_gb()` and `_SavedTensorsProfiler` helpers into `dualpipev.py` and `modeling.py` to provide a breakdown of activations vs. weights during execution [.claude/skills/add-memory-prints/SKILL.md:38-134]().

Sources: [.claude/skills/add-memory-prints/SKILL.md:1-155](), [CLAUDE.md:68-72]()

---

## Infrastructure Skills

### launch-with-slurm
A utility skill used by other workflows to handle SLURM-based execution.
*   **Mechanism**: Prefers `srun` over raw `torchrun` when `$SLURM_JOB_ID` is detected [.claude/skills/launch-with-slurm/SKILL.md:10-11]().
*   **Flags**: Uses `-W 0` to prevent premature termination of workers and `-o` for distributed-aware log redirection [.claude/skills/launch-with-slurm/SKILL.md:39-46]().

### setup-benchmark-inputs
Ensures idempotency when preparing a workspace. It downloads a single DCLM corpus shard and converts a released HuggingFace checkpoint into the internal Torch Distributed Checkpoint (DCP) format [.claude/skills/setup-benchmark-inputs/SKILL.md:3-8]().

**Memory Profiling Data Flow**
```mermaid
graph LR
    subgraph "Instrumentation (add-memory-prints)"
        DPV["dualpipev.py:_mem_gb()"]
        Model["modeling.py:_SavedTensorsProfiler"]
    end

    subgraph "Execution (DualPipeV.step)"
        Stage1["stage1_f (Attn)"]
        Stage3["stage3_f (MLP)"]
    end

    subgraph "Output"
        Log["workspace/loggings/*.log"]
    end

    Model -->|"Hooks saved_tensors"| Stage1
    Model -->|"Hooks saved_tensors"| Stage3
    DPV -->|"Log GiB"| Stage1
    DPV -->|"Log GiB"| Stage3
    Stage1 --> Log
    Stage3 --> Log
```
Sources: [.claude/skills/add-memory-prints/SKILL.md:38-134](), [pithtrain/dualpipe/execution.py:1-50]()

## Summary of Available Skills

| Skill | Command / Entry Point | Primary Purpose |
|:---|:---|:---|
| `add-new-model` | `add-new-model <hf-id>` | Scaffolds, implements, and scales a new model. |
| `validate-correctness` | `scripts/launch_validate.sh` | Regression testing against a base branch. |
| `capture-nsys-profile` | `scripts/capture.py` | Generates `.nsys-rep` files for performance analysis. |
| `analyze-nsys-profile` | `scripts/analyze.py` | Quantifies compute/communication overlap. |
| `estimate-memory` | `tools.memory_estimator` | Predicts OOM before running training. |
| `add-memory-prints` | N/A (Source Edit) | Instruments code with detailed CUDA memory logs. |
| `setup-benchmark-inputs`| `scripts/launch_setup.sh` | Fetches and tokenizes data/checkpoints for testing. |
| `launch-with-slurm` | `srun` wrapper | Standardizes multi-node execution logic. |

Sources: [.claude/skills/add-new-model/SKILL.md:1-5](), [.claude/skills/validate-correctness/SKILL.md:1-4](), [.claude/skills/add-memory-prints/SKILL.md:1-5](), [.claude/skills/launch-with-slurm/SKILL.md:1-4]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-memory-prints/SKILL.md](.claude/skills/add-memory-prints/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [tests/__init__.py](tests/__init__.py)

</details>



The PithTrain test suite is designed to ensure the correctness of high-performance kernels, distributed orchestration, and model-level integration. It follows a tiered approach, starting from single-operator unit tests and moving up to multi-GPU integration tests that validate the **DualPipeV** pipeline engine and **FSDP** sharding logic.

## Overview of Test Structure

The repository organizes tests into two primary categories based on their hardware requirements and scope:

1.  **Single-GPU Unit Tests**: Focused on individual operators, fused Triton kernels, and layer-level protocols. These are executed via `pytest` and typically compare optimized implementations against PyTorch reference implementations.
2.  **Multi-GPU Integration Tests**: Focused on the interaction between pipeline parallelism (PP), expert parallelism (EP), and data parallelism (FSDP). These use `torchrun` to simulate a distributed environment.

### Testing Workflow

The following diagram illustrates how the testing suite bridges the gap between low-level kernels and the full training system:

**Testing Architecture and Entity Mapping**
```mermaid
graph TD
    subgraph "Unit Testing (Single-GPU)"
        A["pytest"] --> B["Operator Tests"]
        A --> C["Layer Protocol Tests"]
        B --> B1["test_grouped_linear_correctness.py"]
        B --> B2["test_ring_attention.py"]
        B --> B3["test_ep_dedup_dispatch.py"]
        C --> C1["test_layer_partition.py"]
    end

    subgraph "Integration Testing (Multi-GPU)"
        D["test_fsdp.sh"] --> E["torchrun"]
        E --> F["test_fsdp.py"]
        F --> G["DualPipeV Engine"]
        F --> H["FSDP2 Sharding"]
    end

    subgraph "Correctness Validation"
        I["Reference Impls"] -- "Cosine Error" --> J["Validation Logic"]
        K["ModelImplMode.use_reference_fwd"] --> J
    end

    B1 -.-> L["GroupLinear"]
    B2 -.-> M["ring_attention"]
    B3 -.-> N["ep_dispatch"]
    F -.-> O["apply_fsdp"]
```
Sources: [CLAUDE.md:27-43](), [pithtrain/operators/deepgemm_fp8_quantize.py:118-118]()

---

## Unit Tests for Operators and Layers

Unit tests target the `pithtrain/operators/` directory. A strict requirement for every optimized operator (Triton or custom CUDA) is to ship with a PyTorch reference implementation for correctness validation [CLAUDE.md:118-118]().

Key areas covered include:
*   **Grouped GEMMs**: Validating `GroupLinear` with deferred weight gradients (`WeightGradStore`) and over-allocation safety [CLAUDE.md:33-33](), [CLAUDE.md:93-93]().
*   **Attention Kernels**: Testing zigzag ring attention correctness against dense reference implementations using `cosine_error` metrics [CLAUDE.md:36-36]().
*   **MoE Dispatch**: Verifying the 3-kernel dispatch pipeline (deduplication, all-to-all, and scatter) [CLAUDE.md:34-34](), [CLAUDE.md:113-115]().
*   **Fused Activations**: Correctness of `clamped_swiglu`, `silu_mul`, and `indexed_bias_add` [CLAUDE.md:35-35]().

For details, see [Unit Tests for Operators and Layers](#8.1).

---

## Multi-GPU Integration Tests (DualPipeV + FSDP)

Integration tests validate the complex interplay of the 4D parallelism mesh (PP, DP, CP, EP). The primary tool for this is `test_fsdp.sh`, which launches a multi-GPU environment (typically 4 GPUs) to boot a model with `pp=2` and `ep=2` [CLAUDE.md:41-42]().

### Key Integration Components
*   **DualPipeV Validation**: Ensures the 8-step scheduling algorithm correctly overlaps forward and backward passes [CLAUDE.md:87-88]().
*   **FSDP Sharding**: Tests the `apply_fsdp` utility and differential sharding for MoE vs. non-MoE layers [CLAUDE.md:100-101]().
*   **Gradient Correctness**: Uses `ModelImplMode.use_reference_fwd` to compare gradients generated by the optimized pipeline against a standard sequential execution [CLAUDE.md:97-97]().

For details, see [Multi-GPU Integration Tests (DualPipeV + FSDP)](#8.2).

---

## Correctness Validation Workflow

Correctness is primarily measured using **Cosine Difference**. Because FP8 and optimized kernels may have slight numerical variations compared to BF16 references, the suite uses a tolerance-based approach rather than bit-wise equality.

**Validation Logic Flow**
```mermaid
graph LR
    subgraph "Data Generation"
        ID1["Random Seed"] --> ID2["Input Tensors"]
    end
    
    subgraph "Execution Paths"
        ID2 --> ID3["Optimized Path (FP8/DualPipeV)"]
        ID2 --> ID4["Reference Path (BF16/Sequential)"]
    end
    
    subgraph "Comparison"
        ID3 --> ID5["Output/Gradients"]
        ID4 --> ID6["Ref Output/Gradients"]
        ID5 --> ID7["Cosine Similarity Check"]
        ID6 --> ID7
        ID7 --> ID8{"Within Threshold?"}
    end
```
Sources: [CLAUDE.md:41-43](), [pithtrain/layers/factory.py:1-20]()

### Developer Skills for Testing
The repository includes "Agent Skills" to automate complex testing tasks, such as `validate-correctness` and `add-memory-prints` [CLAUDE.md:144-144](). The `add-memory-prints` skill, for example, instruments the codebase to profile memory usage across the pipeline stages to catch leaks or unexpected allocations during testing [.claude/skills/add-memory-prints/SKILL.md:1-10]().

Sources: [CLAUDE.md:1-150](), [.claude/skills/add-memory-prints/SKILL.md:1-155]()

---

# Page: Unit Tests for Operators and Layers

# Unit Tests for Operators and Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/operators/bench_ring_attention.py](benchmarks/operators/bench_ring_attention.py)
- [benchmarks/operators/bench_ring_attention.sh](benchmarks/operators/bench_ring_attention.sh)
- [pithtrain/layers/deepgemm_fp8_linear.py](pithtrain/layers/deepgemm_fp8_linear.py)
- [pithtrain/layers/group_linear.py](pithtrain/layers/group_linear.py)
- [pithtrain/operators/clamped_swiglu.py](pithtrain/operators/clamped_swiglu.py)
- [pithtrain/operators/indexed_bias_add.py](pithtrain/operators/indexed_bias_add.py)
- [pithtrain/operators/ring_attention.py](pithtrain/operators/ring_attention.py)
- [pithtrain/operators/silu_mul.py](pithtrain/operators/silu_mul.py)
- [tests/operators/test_ring_attention.py](tests/operators/test_ring_attention.py)
- [tests/test_clamped_swiglu.py](tests/test_clamped_swiglu.py)
- [tests/test_grouped_linear_correctness.py](tests/test_grouped_linear_correctness.py)
- [tests/test_indexed_bias_add.py](tests/test_indexed_bias_add.py)
- [tests/test_layer_partition.py](tests/test_layer_partition.py)
- [tests/test_silu_mul.py](tests/test_silu_mul.py)
- [tests/utilities.py](tests/utilities.py)

</details>



The PithTrain test suite ensures the correctness of high-performance kernels and distributed operators through a comprehensive set of single-GPU and multi-GPU unit tests. These tests validate custom Triton kernels, distributed communication patterns, and specialized autograd functions against PyTorch reference implementations.

## Overview of Testing Strategy

The operator tests follow a consistent pattern:
1.  **Reference Implementation**: A "ground truth" implementation is defined using standard PyTorch operations (often in FP32) to serve as a baseline [tests/test_grouped_linear_correctness.py:17-32]().
2.  **Correctness Metrics**: Comparison is performed using `torch.testing.assert_close` or `cosine_error` [tests/utilities.py:20-26](). Cosine error is preferred for low-precision operations (BF16/FP8) as it is scale-invariant and prevents magnitude shifts from inflating error reports [tests/utilities.py:23-24]().
3.  **Boundary Conditions**: Tests explicitly exercise zero-token micro-batches, non-power-of-two shapes, and saturated values [tests/test_clamped_swiglu.py:65-71]().

### Data Flow: From Request to Verification

The following diagram illustrates the flow of a typical operator unit test, specifically for distributed operators like Ring Attention.

**Unit Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Configuration Space"
        REQ["Request (B, S, H, D)"] --> PARAMS["pytest.mark.parametrize"]
        CFG["DistributedCfg"] --> LAUNCH["launch()"]
    end

    subgraph "Execution Space (Worker Ranks)"
        LAUNCH --> WORKER["worker(ctx, req)"]
        WORKER --> RECORD["record(ctx, req)"]
        
        subgraph "Comparison Logic"
            RECORD --> REF_EXEC["Reference Execution (Dense/FP32)"]
            RECORD --> IMP_EXEC["Implementation Execution (Ring/FP8)"]
            REF_EXEC --> ZIGZAG["extract_zigzag()"]
            IMP_EXEC --> COMP["cosine_error()"]
            ZIGZAG --> COMP
        end
    end

    subgraph "Assertion Space"
        COMP --> VERIFY["verify()"]
        VERIFY --> ATOL["Assert error < req.atol"]
    end
```
Sources: [tests/operators/test_ring_attention.py:15-101](), [tests/utilities.py:20-70]()

---

## Grouped Linear and MoE Operators

### Grouped GEMM Correctness
`test_grouped_linear_correctness.py` validates the `GroupLinear` layer used in MoE experts. It tests `F.grouped_mm` against a for-loop of standard matmuls [tests/test_grouped_linear_correctness.py:4-6]().

Key features tested:
*   **Jagged Tensor Support**: Handling different token counts per expert [tests/test_grouped_linear_correctness.py:115-120]().
*   **Deferred Wgrad**: Validates that `WeightGradStore` correctly accumulates gradients during the DualPipeV W-phase [pithtrain/layers/group_linear.py:19-21]().
*   **Empty Groups**: Ensures that experts with zero tokens do not crash and produce zero gradients [tests/test_grouped_linear_correctness.py:158-160]().

### Indexed Bias Add
`test_indexed_bias_add.py` verifies the custom Triton kernel for MoE expert biases. This kernel replaces PyTorch's default `index_put_` (which uses slow BF16 atomic adds) with a parallel segmented reduction [pithtrain/operators/indexed_bias_add.py:7-12]().

The test demonstrates that the Triton path is significantly more accurate than the PyTorch BF16 reference because it performs accumulation in FP32 [tests/test_indexed_bias_add.py:114-119]().

Sources: [tests/test_grouped_linear_correctness.py:1-160](), [pithtrain/layers/group_linear.py:11-48](), [pithtrain/operators/indexed_bias_add.py:1-13](), [tests/test_indexed_bias_add.py:114-140]()

---

## Context Parallelism: Ring Attention

`test_ring_attention.py` validates the correctness of the zigzag ring attention implementation across multiple CP ranks.

### Correctness vs. Dense Reference
The test compares `ring_attention_func` against a global `flash_attn_func` run on the full sequence [tests/operators/test_ring_attention.py:46-50](). Since each rank only sees a slice of the sequence in the zigzag layout, the reference output is permuted using `extract_zigzag` before comparison [tests/operators/test_ring_attention.py:67-70]().

### MLA "Pass the Latent" Optimization
For Multi-head Latent Attention (MLA), the test verifies that rotating the compressed latent and decompressing it locally on each rank produces the same result as decompressing globally [tests/operators/test_ring_attention.py:138-142](). It specifically checks the `kv_b` weight gradient, which requires an all-reduce across the CP group to match the reference [tests/operators/test_ring_attention.py:142-143]().

**Ring Attention Verification Logic**
```mermaid
graph LR
    subgraph "Input Tensors"
        Q_FULL["q_full"]
        K_FULL["k_full"]
        V_FULL["v_full"]
    end

    subgraph "Reference Path (Dense)"
        FLASH["flash_attn_func(causal=True)"]
        EXTRACT["extract_zigzag()"]
        Q_FULL --> FLASH
        FLASH --> EXTRACT
    end

    subgraph "Implementation Path (Ring)"
        Z_Q["extract_zigzag(q)"]
        RING["ring_attention_func(cp_group)"]
        Z_Q --> RING
        K_FULL -- "sharded" --> RING
    end

    EXTRACT -- "Result Comparison" --> COSINE["cosine_error()"]
    RING -- "Result Comparison" --> COSINE
```
Sources: [pithtrain/operators/ring_attention.py:1-49](), [tests/operators/test_ring_attention.py:44-80](), [tests/operators/test_ring_attention.py:136-180]()

---

## Specialized Activation Kernels

### Clamped SwiGLU
`test_clamped_swiglu.py` validates the fused Triton kernel for the `(uc + 1) * gc * sigmoid(alpha * gc)` activation used in GPT-OSS [pithtrain/operators/clamped_swiglu.py:2-4]().

*   **Saturation Check**: Verifies that values strictly outside the clamp limits produce exactly zero gradients [tests/test_clamped_swiglu.py:65-71]().
*   **Precision**: Confirms that the fused kernel is more accurate than the PyTorch reference due to internal FP32 accumulation [tests/test_clamped_swiglu.py:51-53]().

### SiLU Mul
`test_silu_mul.py` covers the fused SiLU multiplication kernel. Like the SwiGLU tests, it ensures correctness across various tensor shapes and data types (BF16/FP16).

Sources: [pithtrain/operators/clamped_swiglu.py:1-9](), [tests/test_clamped_swiglu.py:14-20](), [tests/test_clamped_swiglu.py:65-100]()

---

## Infrastructure and Utilities

### Distributed Test Launcher
The `launch` utility in `tests/utilities.py` provides the infrastructure for running unit tests that require multiple GPUs. It handles:
*   **Worker Spawning**: Uses `torch.multiprocessing.spawn` to boot ranks [tests/utilities.py:70]().
*   **Context Initialization**: Wraps the worker in a `distributed_context` to set up the device mesh and process groups [tests/utilities.py:37-38]().
*   **Requirement Checking**: Automatically skips tests if the available GPU count or world size is insufficient for the requested `cp_size` or `ep_size` [tests/utilities.py:61-64]().

### Layer Partitioning
`test_layer_partition.py` validates the logic used to split a model's layers across PP ranks and decide which layers are MoE vs. Dense. This is critical for the DualPipeV scheduler to ensure balanced compute loads.

Sources: [tests/utilities.py:1-70](), [tests/test_layer_partition.py]()

---

# Page: Multi-GPU Integration Tests (DualPipeV + FSDP)

# Multi-GPU Integration Tests (DualPipeV + FSDP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/validate-correctness/scripts/compare.py](.claude/skills/validate-correctness/scripts/compare.py)
- [.claude/skills/validate-correctness/scripts/validate.py](.claude/skills/validate-correctness/scripts/validate.py)
- [examples/convert_checkpoint/README.md](examples/convert_checkpoint/README.md)
- [pithtrain/modules/distributed.py](pithtrain/modules/distributed.py)
- [tests/test_fsdp.py](tests/test_fsdp.py)
- [tests/test_fsdp.sh](tests/test_fsdp.sh)

</details>



This page covers the integration testing suite for validating the correctness of **DualPipeV** pipeline parallelism combined with **FSDP** (Fully Sharded Data Parallelism). The suite ensures that distributed sharding, MoE expert partitioning, and pipeline scheduling produce losses and gradients mathematically consistent with a local reference implementation.

## Overview of Integration Testing

The integration test suite consists of `test_fsdp.py` and its corresponding runner script `test_fsdp.sh`. Unlike unit tests that target individual operators, these tests boot a full distributed environment using `torchrun` to verify the interaction between:
1.  **DualPipeV Scheduler**: The 8-step V-shape pipeline algorithm.
2.  **FSDP Sharding**: Parameter sharding across Data Parallel (DP) and Expert Parallel (EP) dimensions.
3.  **Model Implementation Modes**: Switching between optimized pipeline execution and reference forward passes for validation.

### Key Components and Workflow

The test follows a "Reference vs. Distributed" comparison methodology:
1.  **Initialization**: A model is initialized on Rank 0 and its weights are broadcast to all ranks to ensure a common starting point [tests/test_fsdp.py:28-45]().
2.  **Sharding**: The model is manually sharded for Pipeline Parallelism (PP) and Expert Parallelism (EP) before being wrapped in FSDP [tests/test_fsdp.py:75-121]().
3.  **Reference Step**: One model instance runs a standard sequential forward/backward pass [tests/test_fsdp.py:59-72]().
4.  **Distributed Step**: The `DualPipeV` engine executes the same global batch using the 5-stage pipeline schedule [tests/test_fsdp.py:164-210]().
5.  **Validation**: Losses and gradients are compared using a cosine difference methodology [tests/test_fsdp.py:47-50]().

### Data Flow: Sharding and Execution

The following diagram illustrates how a model is decomposed for a multi-GPU test configuration (e.g., PP=2, EP=2).

**Model Decomposition for Integration Testing**
```mermaid
graph TD
    subgraph "Initialization"
        A["Full Model (Reference)"] --> B["fill_weights()"]
    end

    subgraph "Sharding Logic"
        B --> C["shard_layers()"]
        B --> D["shard_experts()"]
        C --> E["PP Stage 0 (Rank 0,1)"]
        C --> F["PP Stage 1 (Rank 2,3)"]
        D --> G["EP Rank 0 (Rank 0,2)"]
        D --> H["EP Rank 1 (Rank 1,3)"]
    end

    subgraph "FSDP Wrapping"
        E & F & G & H --> I["apply_fsdp()"]
        I --> J["DualPipeV.step()"]
    end

    subgraph "Validation"
        J --> K["calculate_difference()"]
        B --> K
    end
```
Sources: [tests/test_fsdp.py:28-161](), [tests/test_fsdp.py:164-210]()

## Sharding Utilities

Because FSDP and DualPipeV operate on partitioned models, the test suite provides manual sharding utilities to prepare the model before the distributed engine takes over.

### Layer Sharding (`shard_layers`)
This function partitions the model's `nn.ModuleDict` of layers across pipeline stages. It uses a specific logic to handle residuals when the number of layers is not perfectly divisible by the number of stages [tests/test_fsdp.py:75-82]().

### Expert Sharding (`shard_experts`)
For MoE (Mixture of Experts) models, experts must be partitioned across the EP dimension. `shard_experts` recursively traverses the model to find `GroupLinear` modules or expert parameters and slices them based on the `ep_rank` [tests/test_fsdp.py:85-119]().

### FSDP Application (`apply_fsdp`)
The `apply_fsdp` function wraps the model components in FSDP. It distinguishes between:
*   **MoE Parameters**: Sharded only on the `dp` mesh dimension, as they are already sharded by EP [tests/test_fsdp.py:124-124]().
*   **Non-MoE Parameters**: Sharded across the flattened `dp` and `ep` dimensions for maximum memory efficiency [tests/test_fsdp.py:126-126]().
*   **Method Registration**: It registers the 5-stage DualPipeV methods (`forward_attn`, `forward_mlp`, `forward_aggregate`) with FSDP to ensure proper communication hooks are triggered during the pipeline schedule [tests/test_fsdp.py:157-159]().

Sources: [tests/test_fsdp.py:75-161]()

## Comparison Methodology

The primary metric for correctness is the **Cosine Difference**, which is more robust than absolute epsilon checks for floating-point accumulation across different parallelization strategies.

### Difference Calculation
The function `calculate_difference` computes the error as:
$$1 - \frac{2 \cdot (x \cdot y)}{\|x\|^2 + \|y\|^2}$$
This is performed in `double` precision to minimize truncation error during the validation step [tests/test_fsdp.py:47-50]().

### Reference Forward Mode
To validate gradients, the test uses `ModelImplMode.use_reference_fwd`. This mode allows the model to perform a standard autograd-compatible forward pass even when structured for the 5-stage pipeline, enabling a direct comparison between `DualPipeV` gradients and standard PyTorch gradients [tests/test_fsdp.py:20]().

**Code Entity Relationship: Validation Loop**
```mermaid
graph LR
    subgraph "tests/test_fsdp.py"
        Main["main()"] -- "calls" --> Ref["reference_step()"]
        Main -- "calls" --> DP["DualPipeV.step()"]
        Ref -- "uses" --> Crit["criterion()"]
        DP -- "uses" --> Crit
        Main -- "validates" --> Diff["calculate_difference()"]
    end

    subgraph "pithtrain/dualpipe"
        DP -- "manages" --> Engine["DualPipeV"]
    end

    subgraph "pithtrain/layers"
        Engine -- "executes" --> Mode["ModelImplMode.use_reference_fwd"]
    end
```
Sources: [tests/test_fsdp.py:47-72](), [tests/test_fsdp.py:164-210](), [pithtrain/layers/factory.py:20]()

## Execution via `test_fsdp.sh`

The shell script `test_fsdp.sh` provides the standard entry point for running these tests on a single node with 8 GPUs. It configures a typical 4D mesh configuration (PP=2, EP=2, DP=2) for the `DeepSeek-V2-Lite` model.

**Key Configuration Parameters:**
*   **`--nproc-per-node=8`**: Launches 8 processes [tests/test_fsdp.sh:10]().
*   **`--pp-size 2 --ep-size 2`**: Defines the parallelism degrees [tests/test_fsdp.sh:14]().
*   **`OMP_NUM_THREADS=8`**: Prevents CPU oversubscription during sharding [tests/test_fsdp.sh:7]().

Sources: [tests/test_fsdp.sh:1-21]()

## Distributed Context Integration

The tests rely on `DistributedCtx` to manage the 4D device mesh. The mesh axes are ordered `(pp, dp, cp, ep)` to ensure that the most communication-intensive dimensions (CP and EP) are placed innermost, typically mapping to the fastest interconnects (NVLink) [pithtrain/modules/distributed.py:165-192]().

| Axis | Parallelism Type | Purpose |
| :--- | :--- | :--- |
| **PP** | Pipeline | Partitions layers across stages [pithtrain/modules/distributed.py:26-32]() |
| **DP** | Data | Replicates/Shards model for throughput [pithtrain/modules/distributed.py:22-24]() |
| **CP** | Context | Shards sequence length via Ring Attention [pithtrain/modules/distributed.py:34-40]() |
| **EP** | Expert | Shards MoE experts [pithtrain/modules/distributed.py:42-48]() |

Sources: [pithtrain/modules/distributed.py:17-100](), [pithtrain/modules/distributed.py:165-192]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/estimate-memory/SKILL.md](.claude/skills/estimate-memory/SKILL.md)
- [README.md](README.md)
- [examples/convert_checkpoint/README.md](examples/convert_checkpoint/README.md)
- [pithtrain/dualpipe/dualpipev.py](pithtrain/dualpipe/dualpipev.py)
- [pithtrain/dualpipe/execution.py](pithtrain/dualpipe/execution.py)
- [pithtrain/layers/deepgemm_fp8_linear.py](pithtrain/layers/deepgemm_fp8_linear.py)
- [pithtrain/layers/factory.py](pithtrain/layers/factory.py)
- [pithtrain/layers/group_linear.py](pithtrain/layers/group_linear.py)
- [pithtrain/models/deepseek_v2_lite.py](pithtrain/models/deepseek_v2_lite.py)
- [pithtrain/models/gpt_oss.py](pithtrain/models/gpt_oss.py)
- [pithtrain/modules/distributed.py](pithtrain/modules/distributed.py)
- [pithtrain/modules/load_balance.py](pithtrain/modules/load_balance.py)
- [pithtrain/operators/all_to_all.py](pithtrain/operators/all_to_all.py)
- [pithtrain/operators/deepgemm_fp8_quantize.py](pithtrain/operators/deepgemm_fp8_quantize.py)
- [pithtrain/operators/ep_dispatch.py](pithtrain/operators/ep_dispatch.py)
- [pithtrain/operators/ring_attention.py](pithtrain/operators/ring_attention.py)
- [pithtrain/operators/token_scatter.py](pithtrain/operators/token_scatter.py)
- [pyproject.toml](pyproject.toml)
- [tests/operators/test_ring_attention.py](tests/operators/test_ring_attention.py)
- [tests/test_fsdp.sh](tests/test_fsdp.sh)
- [tests/test_grouped_linear_correctness.py](tests/test_grouped_linear_correctness.py)
- [tools/memory_estimator/__main__.py](tools/memory_estimator/__main__.py)
- [tools/tests/test_memory_estimator.py](tools/tests/test_memory_estimator.py)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and abbreviations used throughout PithTrain. It serves as a technical reference for onboarding engineers to understand the mapping between domain concepts and their implementation in the code.

## Distributed Parallelism (4D Mesh)

PithTrain utilizes a 4D parallelism strategy, sharding the model and data across four distinct dimensions. This is managed by the `DistributedCtx` and `DistributedCfg` classes.

| Term | Abbreviation | Description | Implementation Pointer |
| :--- | :--- | :--- | :--- |
| **Pipeline Parallelism** | **PP** | Sharding model layers across different ranks. | `DualPipeV` in [pithtrain/dualpipe/dualpipev.py:39-62]() |
| **Data Parallelism** | **DP** | Replicating the model (or shards) across ranks to process different data samples. | `dp_size` in [pithtrain/modules/distributed.py:180-186]() |
| **Context Parallelism** | **CP** | Sharding the sequence dimension (context) across ranks. | `zigzag_forward` in [pithtrain/operators/ring_attention.py:141-147]() |
| **Expert Parallelism** | **EP** | Distributing MoE experts across different ranks. | `expert_parallel_size` in [pithtrain/modules/distributed.py:42-48]() |

### Device Mesh Axis Ordering
The 4D mesh is initialized with a specific order: `(PP, DP, CP, EP)`. This ordering ensures that the most communication-intensive axes (**CP** for Ring Attention and **EP** for MoE All-to-All) are the innermost dimensions, typically residing within the same NVLink domain to maximize throughput [pithtrain/modules/distributed.py:165-186]().

## Pipeline Engine Concepts

### DualPipeV
A V-shaped bidirectional pipeline parallelism scheduler. Unlike traditional 1F1B schedules, DualPipeV splits the model into two halves (forming a 'V') to overlap the forward and backward passes of different micro-batches [pithtrain/dualpipe/dualpipev.py:40-55]().

### 5-Stage Decomposition
PithTrain decomposes a standard Transformer layer into five discrete stages to enable fine-grained computation-communication overlap [pithtrain/dualpipe/dualpipev.py:17-23]():

1.  **Stage 1 (Attention):** Includes LayerNorm, Attention, and Expert selection [pithtrain/dualpipe/execution.py:75-97]().
2.  **Stage 2 (Dispatch):** The All-to-All communication to send tokens to their assigned experts [pithtrain/dualpipe/execution.py:131-160]().
3.  **Stage 3 (MLP):** The actual computation of the Expert/MLP layers [pithtrain/dualpipe/execution.py:216-248]().
4.  **Stage 4 (Combine):** The All-to-All communication to bring tokens back from experts [pithtrain/dualpipe/execution.py:280-305]().
5.  **Stage 5 (Aggregate):** Final weighted sum and residual connection [pithtrain/dualpipe/execution.py:348-375]().

### IntermediateTensors
A pre-allocated data structure used to store activations and gradients between the 5 stages. This avoids the overhead of dynamic memory allocation during the training loop [pithtrain/dualpipe/dualpipev.py:90-112]().

**Sources:** [pithtrain/dualpipe/dualpipev.py:1-112](), [pithtrain/dualpipe/execution.py:1-375](), [pithtrain/modules/distributed.py:1-204]()

## Operator and Layer Terms

### Grouped GEMM
A technique where multiple independent Matrix Multiplications (GEMMs) with different M-dimensions (but same N and K) are launched in a single kernel. In PithTrain, this is used for MoE expert computation where each expert receives a different number of tokens [pithtrain/layers/group_linear.py:1-19]().

### Token Scatter / Gather
The process of reordering tokens into a packed format suitable for Grouped GEMM.
*   **Scatter:** Reorders tokens by expert assignment and adds zero-padding for alignment [pithtrain/operators/token_scatter.py:153-161]().
*   **Gather:** The reverse operation, returning tokens to their original sequence order.

### Zigzag Ring Attention
A context parallelism implementation where the sequence is split into `2 * cp_size` chunks. Chunks are assigned to ranks in a "zigzag" pattern (e.g., for `cp_size=4`, rank 0 gets chunks 0 and 7) to balance the causal workload across all ranks [pithtrain/operators/ring_attention.py:1-26]().

### MLA (Multi-head Latent Attention)
An attention mechanism that uses a compressed latent vector for Key and Value, significantly reducing KV cache size. PithTrain implements a "pass the latent" optimization for CP, where the compressed latent is rotated around the ring instead of the full KV heads [pithtrain/operators/ring_attention.py:200-220]().

### YaRN (Yet another RoPE extensioN)
A positional embedding scaling technique used to extend the context length of models like DeepSeek and GPT-OSS [pithtrain/models/gpt_oss.py:72-96](), [pithtrain/models/deepseek_v2_lite.py:98-118]().

**Sources:** [pithtrain/operators/token_scatter.py:1-161](), [pithtrain/operators/ring_attention.py:1-220](), [pithtrain/models/gpt_oss.py:1-160](), [pithtrain/models/deepseek_v2_lite.py:1-118]()

## System Architecture Diagrams

### From Natural Language Space to Code Entities (Pipeline)

This diagram maps the conceptual 5-stage pipeline to the specific execution functions and data structures.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Attention Stage"]
        B["EP Dispatch"]
        C["Expert Computation"]
        D["EP Combine"]
        E["Residual Aggregate"]
    end

    subgraph "Code Entity Space (execution.py)"
        A --> S1["stage1_f() / stage1_b()"]
        B --> S2["stage2_f() / stage2_b()"]
        C --> S3["stage3_f() / stage3_b()"]
        D --> S4["stage4_f() / stage4_b()"]
        E --> S5["stage5_f() / stage5_b()"]
    end

    subgraph "State Management"
        S1 & S2 & S3 & S4 & S5 --> IT["IntermediateTensors"]
        S3 --> WGS["WeightGradStore"]
    end
```
**Sources:** [pithtrain/dualpipe/execution.py:5-9](), [pithtrain/dualpipe/dualpipev.py:115-116](), [pithtrain/dualpipe/dualpipev.py:34-36]()

### From Natural Language Space to Code Entities (MoE Dispatch)

This diagram maps the MoE routing logic to the Triton-accelerated operators.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Router["Expert Selection"]
        Prep["Dispatch Preparation"]
        Scatter["Token Reordering"]
        GEMM["Expert MatMul"]
    end

    subgraph "Code Entity Space (operators/)"
        Router --> EP_PREP["moe_ep_prepare_dispatch()"]
        Prep --> CGO["_compute_group_offsets_kernel"]
        Scatter --> SFGG["ScatterForGroupedGemm"]
        GEMM --> GL["GroupLinear / GroupLinearFunc"]
    end
    
    subgraph "Files"
        EP_PREP --- F1["ep_dispatch.py"]
        CGO & SFGG --- F2["token_scatter.py"]
        GL --- F3["layers/group_linear.py"]
    end
```
**Sources:** [pithtrain/operators/ep_dispatch.py:20-24](), [pithtrain/operators/token_scatter.py:35-47](), [pithtrain/operators/token_scatter.py:153-161](), [pithtrain/layers/group_linear.py:13-19]()

## Training Infrastructure Terms

### Load Balance Loss
A penalty term added to the MoE router to ensure tokens are distributed evenly across experts. PithTrain supports three levels:
*   **Micro-batch:** Calculated locally per micro-batch [pithtrain/modules/load_balance.py:37-45]().
*   **Global-batch:** Synchronized across DP/EP ranks via all-reduce [pithtrain/modules/load_balance.py:70-82]().
*   **Sequence-level:** Normalized by full sequence length across CP ranks [pithtrain/modules/load_balance.py:135-147]().

### Fail-fast Excepthook
A custom exception handler that uses `os._exit(1)` to bypass the default NCCL drain. This prevents the training process from hanging indefinitely when one rank crashes while others are waiting for a collective [pithtrain/modules/distributed.py:139-163]().

### SlottedDefault
A base class for configuration objects that uses Python `__slots__` for memory efficiency and provides default value handling [pithtrain/modules/distributed.py:18-24]().

**Sources:** [pithtrain/modules/load_balance.py:1-147](), [pithtrain/modules/distributed.py:139-163](), [pithtrain/modules/distributed.py:18-24]()
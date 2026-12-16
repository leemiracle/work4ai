<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 2 DualPipeV Pipeline Engine · fetched 2026-11-18 -->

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


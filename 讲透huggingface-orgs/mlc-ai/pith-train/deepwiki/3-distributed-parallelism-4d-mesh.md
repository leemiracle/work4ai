<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 3 Distributed Parallelism (4D Mesh) · fetched 2026-11-18 -->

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


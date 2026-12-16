<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 3 Core Concepts · fetched 2026-11-24 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/eplb.py](lplb/eplb.py)
- [lplb/planner.py](lplb/planner.py)

</details>



This page introduces the fundamental concepts underlying LPLB's approach to load balancing in Mixture-of-Experts (MoE) models. It covers the distinction between static and dynamic load imbalance, LPLB's two-stage balancing strategy, the role of expert redundancy and topology configurations, and the key data structures used throughout the system.

For detailed API documentation, see [API Reference](#4). For implementation details of specific components, see [System Architecture](#5).

---

## Overview

LPLB addresses load imbalance in expert-parallel MoE training through a **two-stage approach**:

1. **Static Balancing (EPLB)**: Reorders and replicates experts based on historical workload statistics before training begins or between training phases
2. **Dynamic Balancing (LPLB)**: Solves per-batch token distribution problems using linear programming during training

The system transforms **logical expert indices** (produced by the model's routing function) into **physical expert indices** (actual GPU assignments) to minimize computational imbalance across ranks.

**Key Terms:**

| Term | Definition | Code Reference |
|------|------------|----------------|
| **Logical Expert** | Expert as seen by the model (0 to `n_logical_routed_experts-1`) | `n_logical_routed_experts` in `Planner.__init__` |
| **Physical Expert** | Actual expert replica on a specific GPU (0 to `n_routed_experts-1`) | `n_routed_experts` in `Planner.__init__` |
| **Redundant Expert** | Duplicate copy of an original expert for load balancing | `redundant_to_original` parameter |
| **r2o Matrix** | Maps redundant expert indices to their original logical indices | `self.r2o` in [lplb/planner.py:66]() |
| **Expert Parallelism Group** | Set of GPUs sharing the same logical experts | `ep_group` parameter |

Sources: [README.md:1-80](), [lplb/planner.py:38-102]()

---

## Problem Formulation: Load Imbalance in MoE

### Two Types of Imbalance

```mermaid
graph TB
    subgraph "MoE Router Output"
        Router["Router Network<br/>Selects top-k experts per token"]
        Tokens["Token Batch<br/>(B tokens)"]
        LogicalIndices["Logical Expert Indices<br/>Shape: (B, k)<br/>Range: [0, N_experts)"]
    end
    
    subgraph "Static Imbalance"
        HistDist["Historical Distribution<br/>Consistent patterns"]
        OverloadedExperts["Some experts consistently<br/>receive more tokens"]
        StaticSolution["EPLB Solution<br/>Reorder + Replicate + Pack"]
    end
    
    subgraph "Dynamic Imbalance"
        BatchVar["Per-Batch Variance<br/>Random fluctuations"]
        LocalImbalance["Temporary load spikes<br/>on specific GPUs"]
        DynamicSolution["LPLB Solution<br/>LP-based token redistribution"]
    end
    
    Router --> Tokens
    Tokens --> LogicalIndices
    
    LogicalIndices --> HistDist
    HistDist --> OverloadedExperts
    OverloadedExperts --> StaticSolution
    
    LogicalIndices --> BatchVar
    BatchVar --> LocalImbalance
    LocalImbalance --> DynamicSolution
    
    StaticSolution -.->|"Provides expert topology"| DynamicSolution
```

**Static Imbalance** occurs when certain logical experts consistently receive more tokens due to:
- Dataset bias (e.g., language-specific experts in multilingual models)
- Router learning patterns that favor specific experts
- Non-uniform domain distributions

**Dynamic Imbalance** occurs even after static balancing due to:
- Small batch sizes causing high variance in token assignments
- Stochastic routing decisions during training
- Per-batch fluctuations that cannot be predicted from historical data

Sources: [README.md:59-71]()

---

## LPLB's Two-Stage Architecture

```mermaid
graph LR
    subgraph "Stage 1: EPLB (Static)"
        Input1["Historical Workload<br/>torch.Tensor<br/>[n_logical_experts]"]
        RB["rebalance_experts()<br/>lplb/eplb.py"]
        Output1["phy2log mapping<br/>[n_routed_experts]"]
        
        Input1 --> RB
        RB --> Output1
    end
    
    subgraph "Stage 2: LPLB (Dynamic)"
        Input2A["Logical Indices<br/>torch.Tensor<br/>per batch"]
        Input2B["r2o Topology Matrix<br/>[group_size, num_redundants]"]
        
        Count["count_workload()<br/>Planner method<br/>→ CompiledSolver.count_idx()"]
        Solve["solve_probs()<br/>Planner method<br/>→ CompiledSolver.solve()"]
        Map["weighted_select_target()<br/>Planner method<br/>→ CompiledSolver.map_idx()"]
        
        Output2["Physical Indices<br/>torch.Tensor<br/>per batch"]
        
        Input2A --> Count
        Count --> Solve
        Input2B --> Solve
        Solve --> Map
        Count --> Map
        Map --> Output2
    end
    
    Output1 -.->|"update_redundancy_mapping()<br/>defines expert placement"| Count
    
    style RB fill:#f9f9f9
    style Count fill:#f9f9f9
    style Solve fill:#f9f9f9
    style Map fill:#f9f9f9
```

**Stage 1 (EPLB)** runs infrequently (once per training run or periodically):
- Input: Historical workload statistics per logical expert
- Process: Reorder experts by load, create replicas, pack to GPUs using balanced bin-packing
- Output: `phy2log` mapping defining which physical expert corresponds to which logical expert
- Implementation: [lplb/eplb.py:151-191]()

**Stage 2 (LPLB)** runs every forward pass:
- Input: Current batch's logical expert indices + r2o topology
- Process: Count workload → Solve LP → Map indices
- Output: Physical expert indices optimally distributed
- Implementation: [lplb/planner.py:245-266]()

Sources: [lplb/planner.py:38-266](), [lplb/eplb.py:1-191](), [README.md:57-79]()

---

## Expert Redundancy and Topology

### The r2o Matrix

The **redundant-to-original** (`r2o`) matrix is the core data structure defining expert redundancy topology. It has shape `[group_size, num_redundants]` where:
- `group_size`: Number of GPUs that share redundant experts
- `num_redundants`: Number of redundant expert slots per GPU

**Structure constraints** (from [lplb/planner.py:47-60]()):
1. Each rank has the same number of redundant experts
2. The i-th redundant expert on any rank must be a copy of the i-th expert on another rank
3. Each redundant expert is shared between exactly two ranks (or more if combined)

**Example - Cube topology for 8 GPUs:**

```python
r2o = torch.tensor([
    [3, 0, 1, 2, 7, 4, 5, 6],  # GPU 0's redundants copy from GPUs 3,0,1,2,7,4,5,6
    [6, 7, 4, 5, 0, 1, 2, 3],  # GPU 1's redundants copy from GPUs 6,7,4,5,0,1,2,3
]).T.int().cuda()
```

Each column represents one GPU, each row represents one redundant expert position. The value `r2o[i, j]` indicates that the i-th redundant expert on GPU j is a copy of an expert originally on GPU `r2o[i, j]`.

The **original-to-redundant** (`o2r`) matrix is derived as `self.r2o.argsort(dim=0)` in [lplb/planner.py:67](), providing the inverse mapping.

Sources: [lplb/planner.py:38-91](), [README.md:34-39]()

### How Redundancy Enables Load Balancing

```mermaid
graph TB
    subgraph "Without Redundancy"
        GPU0A["GPU 0<br/>Experts: 0,1,2,3<br/>Load: 100 tokens"]
        GPU1A["GPU 1<br/>Experts: 4,5,6,7<br/>Load: 200 tokens"]
        ProblemA["Imbalance Ratio: 2.0<br/>GPU 1 is bottleneck"]
    end
    
    subgraph "With Redundancy (r2o defined)"
        GPU0B["GPU 0<br/>Original: 0,1,2,3<br/>Redundant: copy of 4,5<br/>Total capacity: 150"]
        GPU1B["GPU 1<br/>Original: 4,5,6,7<br/>Redundant: copy of 0,1<br/>Total capacity: 150"]
        
        Flow["LP Solver decides:<br/>Expert 4: 60% → GPU 1, 40% → GPU 0<br/>Expert 5: 60% → GPU 1, 40% → GPU 0"]
        
        Result["Balanced Load<br/>GPU 0: 120 tokens<br/>GPU 1: 180 tokens<br/>Imbalance: 1.5"]
    end
    
    GPU0A -.-> ProblemA
    GPU1A -.-> ProblemA
    
    GPU0B --> Flow
    GPU1B --> Flow
    Flow --> Result
```

The redundancy creates **edges** between GPUs:
- Each redundant expert forms an edge from its home GPU to the GPU holding the original
- **Edge capacity** = number of tokens routed to that redundant expert in the current batch
- The LP solver distributes tokens along these edges to minimize imbalance

The `solve_probs()` method (implemented in `kernel_solve` CUDA kernel) computes optimal load distribution ratios for each redundant expert, determining what fraction of tokens should be processed by the original vs. redundant copy.

Sources: [README.md:61-65](), [lplb/planner.py:196-217]()

---

## LPLB Pipeline: From Logical to Physical Indices

The complete transformation happens in `Planner.run()`:

```mermaid
graph TB
    Input["Input: Logical Indices<br/>idx: torch.Tensor<br/>Shape: (batch_tokens, topk)<br/>Range: [-1, n_logical_experts)"]
    
    Step1["Step 1: count_workload<br/>CompiledSolver.count_idx()<br/>kernel_count_idx"]
    Step1Result["local_workload: [n_logical_experts]<br/>local_workload_by_sm: [n_sms, n_logical_experts]"]
    
    Step2["Step 2: solve_probs<br/>CompiledSolver.solve()<br/>kernel_solve"]
    Step2Result["o_weight: [num_redundants, combined_experts]<br/>Load distribution ratios"]
    
    Step3["Step 3: weighted_select_target<br/>CompiledSolver.map_idx()<br/>kernel_map_idx"]
    
    Output["Output: Physical Indices<br/>Shape: same as input<br/>Range: [-1, n_routed_experts)"]
    
    Input --> Step1
    Step1 --> Step1Result
    Step1Result --> Step2
    Step2 --> Step2Result
    Step2Result --> Step3
    Step1Result --> Step3
    Step3 --> Output
    
    R2O["r2o matrix<br/>Topology configuration"]
    Phy2Log["phy2log mapping<br/>From update_redundancy_mapping()"]
    
    R2O -.->|"Input to"| Step2
    Phy2Log -.->|"Input to"| Step2
    Phy2Log -.->|"Input to"| Step3
```

### Step 1: Count Workload (`count_workload`)

Implemented in [lplb/planner.py:184-194](), calls `CompiledSolver.count_idx()`:

- **Purpose**: Count how many tokens are assigned to each logical expert in the current batch
- **Method**: Uses `kernel_count_idx` with per-SM histograms for parallelism
- **Output**: Global counts (`local_workload`) and per-SM prefix sums (`local_workload_by_sm`)
- **Optimization**: Handles `-1` (padding) values, uses atomic operations on GPU

### Step 2: Solve LP (`solve_probs`)

Implemented in [lplb/planner.py:196-217](), calls `CompiledSolver.solve()`:

- **Purpose**: Compute optimal token distribution ratios for redundant experts
- **Method**: 5-iteration Interior Point Method with cuSolverDx/cuBLASDx
- **Input**: Workload counts, r2o topology, phy2log mapping
- **Output**: Load distribution matrix `o_weight[num_redundants, combined_experts]`
- **Constraint**: Original + redundant load = 1.0 for each expert
- **Distributed**: Aggregates workload across ranks (via `torch.distributed.all_reduce` or DeepEP)

### Step 3: Map Indices (`weighted_select_target`)

Implemented in [lplb/planner.py:219-243](), calls `CompiledSolver.map_idx()`:

- **Purpose**: Deterministically map each logical index to a physical index
- **Method**: Uses `kernel_map_idx` with per-SM state and distribution ratios
- **Logic**: For each redundant expert, routes tokens proportional to `o_weight` values
- **Determinism**: Uses per-SM counters to ensure consistent mapping within the batch

Sources: [lplb/planner.py:184-266]()

---

## Three Standard Topologies

LPLB provides three predefined topologies optimized for different hardware configurations:

| Topology | GPUs | Structure | Use Case | Communication Pattern |
|----------|------|-----------|----------|----------------------|
| **Cube** | 8 | Cube graph with diagonal edges | Intra-node balancing | 2× redundant per GPU, local NVLink |
| **Hypercube** | 16 | 4D hypercube, no diagonals | 16-GPU expert parallelism | Extends to 2 nodes |
| **Torus** | Flexible | 2D torus with wraparound | Global cross-node balancing | Higher inter-node overhead |

### Topology Selection Criteria

```mermaid
graph TD
    Start["Need to define r2o topology"]
    
    Q1{"Single 8-GPU node?"}
    Q2{"16 GPUs available?"}
    Q3{"Global balancing priority?"}
    Q4{"Custom requirements?"}
    
    Cube["Use Cube Topology<br/>8 GPUs, diagonal edges<br/>Min 2 experts/GPU"]
    Hypercube["Use Hypercube Topology<br/>16 GPUs, 4D structure"]
    Torus["Use Torus Topology<br/>Flexible size, wraparound<br/>Higher inter-node comm"]
    Custom["Define custom r2o matrix<br/>Based on specific needs"]
    
    Start --> Q1
    Q1 -->|"Yes"| Cube
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| Hypercube
    Q2 -->|"No"| Q3
    Q3 -->|"Yes"| Torus
    Q3 -->|"No"| Q4
    Q4 --> Custom
```

**Cube** (8 GPUs): Each GPU has redundant experts from diagonal neighbors and edge neighbors in a cube graph. Optimal for single-node configurations with NVLink. Requires `≥ 2` experts per GPU after balancing.

**Hypercube** (16 GPUs): 4-dimensional hypercube structure. Each GPU connects to 4 other GPUs via redundancy. Suitable for dual-node configurations without sacrificing inter-node communication efficiency.

**Torus** (Flexible): 2D grid with wraparound connections. Each GPU replicates one expert to a same-node neighbor and another to a cross-node neighbor. Enables global balancing but with higher communication costs.

For detailed topology definitions and how to create custom topologies, see [Topology Configurations](#3.4).

Sources: [README.md:73-79]()

---

## Data Flow Summary

The complete LPLB system transforms logical expert assignments into balanced physical assignments through this pipeline:

```mermaid
graph LR
    subgraph "Offline/Initialization"
        History["Historical<br/>Workload"]
        Topology["r2o Matrix<br/>Configuration"]
    end
    
    subgraph "EPLB (Infrequent)"
        Reorder["Expert<br/>Reordering"]
        Replicate["Expert<br/>Replication"]
        Pack["Balanced<br/>Packing"]
        
        History --> Reorder
        Reorder --> Replicate
        Replicate --> Pack
    end
    
    subgraph "LPLB (Per-Batch)"
        Logical["Logical<br/>Indices"]
        Count["Count<br/>Workload"]
        Solve["Solve<br/>LP"]
        MapIdx["Map<br/>Indices"]
        Physical["Physical<br/>Indices"]
        
        Logical --> Count
        Count --> Solve
        Solve --> MapIdx
        Count --> MapIdx
        MapIdx --> Physical
    end
    
    Pack -->|"phy2log<br/>mapping"| Count
    Topology -.->|"defines<br/>redundancy"| Solve
    
    subgraph "Distributed Coordination"
        AllReduce["torch.distributed<br/>all_reduce"]
        DeepEP["DeepEP Buffer<br/>(optional)"]
    end
    
    Count -->|"workload<br/>stats"| AllReduce
    AllReduce --> Solve
    
    Count -.->|"optimized<br/>path"| DeepEP
    DeepEP -.-> Solve
```

**Key Classes and Functions:**

- `Planner`: Main orchestrator [lplb/planner.py:38-267]()
- `rebalance_experts()`: EPLB entry point [lplb/eplb.py:151-191]()
- `balanced_packing()`: Bin-packing algorithm [lplb/eplb.py:6-46]()
- `replicate_experts()`: Creates expert replicas [lplb/eplb.py:49-77]()
- `CompiledSolver`: C++ extension interface [lplb/_cpp (compiled)]()
- `kernel_count_idx`: Workload counting kernel [CUDA]()
- `kernel_solve`: LP solver kernel [CUDA]()
- `kernel_map_idx`: Index mapping kernel [CUDA]()

Sources: [lplb/planner.py:1-267](), [lplb/eplb.py:1-191](), [README.md:1-80]()

---


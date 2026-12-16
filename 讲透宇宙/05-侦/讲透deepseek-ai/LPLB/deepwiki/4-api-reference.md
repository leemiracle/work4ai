<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 4 API Reference · fetched 2026-11-24 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lplb/__init__.py](lplb/__init__.py)
- [lplb/eplb.py](lplb/eplb.py)
- [lplb/planner.py](lplb/planner.py)

</details>



This document provides comprehensive reference documentation for the LPLB public API. The API consists of two main components: the `Planner` class for dynamic per-batch load balancing and the `eplb` module for static expert rebalancing.

For conceptual explanations of how these components work, see [Core Concepts](#3). For internal implementation details, see [System Architecture](#5).

---

## API Surface Overview

The LPLB library exports a minimal, focused API surface designed for integration into Mixture-of-Experts models.

```mermaid
graph TB
    subgraph "Public API (lplb.__init__)"
        PlannerExport["Planner<br/>(exported class)"]
    end
    
    subgraph "lplb.planner module"
        PlannerClass["Planner class"]
        PlannerInit["__init__()"]
        InitDeepEP["init_from_deep_ep()"]
        UpdateMapping["update_redundancy_mapping()"]
        CountWorkload["count_workload()"]
        SolveProbs["solve_probs()"]
        WeightedSelect["weighted_select_target()"]
        Run["run()"]
        
        PlannerClass --> PlannerInit
        PlannerClass --> InitDeepEP
        PlannerClass --> UpdateMapping
        PlannerClass --> CountWorkload
        PlannerClass --> SolveProbs
        PlannerClass --> WeightedSelect
        PlannerClass --> Run
    end
    
    subgraph "lplb.eplb module"
        BalancedPacking["balanced_packing()"]
        ReplicateExperts["replicate_experts()"]
        RebalanceHier["rebalance_experts_hierarchical()"]
        RebalanceExperts["rebalance_experts()"]
        
        RebalanceExperts --> RebalanceHier
        RebalanceHier --> BalancedPacking
        RebalanceHier --> ReplicateExperts
    end
    
    subgraph "Internal Dependencies"
        CompiledSolver["lplb._cpp.CompiledSolver"]
        GetSolver["_get_solver()<br/>(cached factory)"]
    end
    
    PlannerExport -.-> PlannerClass
    PlannerClass --> CompiledSolver
    PlannerClass --> GetSolver
    UpdateMapping --> RebalanceExperts
```

**Sources:** [lplb/__init__.py:1-4](), [lplb/planner.py:1-267](), [lplb/eplb.py:1-191]()

---

## Planner Class

The `Planner` class is the main orchestrator for dynamic load balancing. Users instantiate a `Planner` with topology configuration, then call its methods to perform workload counting, LP optimization, and index mapping.

### Constructor

```python
Planner(
    redundant_to_original: torch.Tensor,
    n_routed_experts: int,
    n_logical_routed_experts: int,
    ep_size: int | None = None,
    group: torch.distributed.ProcessGroup | None = None
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `redundant_to_original` | `torch.Tensor` | Mapping from redundant experts to original indices. Shape: `[group_size, num_redundants]`. Encodes the topology (e.g., Cube, Hypercube, Torus). Each entry specifies which rank's expert the redundant expert is copied from. |
| `n_routed_experts` | `int` | Total number of physical routed experts across all ranks (including redundants). |
| `n_logical_routed_experts` | `int` | Total number of logical routed experts (without redundancy). |
| `ep_size` | `int \| None` | Total number of expert parallelism ranks. Defaults to `group.size()`. Must be provided if `group` is `None`. |
| `group` | `torch.distributed.ProcessGroup \| None` | Expert parallelism communication group. If `None`, no workload reduction is performed (single-rank mode). |

**Initialization Behavior:**

The constructor performs several calculations to derive internal state:

- Converts `redundant_to_original` to integer CUDA tensor stored as `self.r2o`
- Computes the inverse mapping `self.o2r` via `argsort()`
- Derives `group_size` and `num_redundants` from the shape of `r2o`
- Calculates `n_group` as `ep_size / group_size`
- Computes per-rank counts: `n_local_routed_experts`, `n_local_logical_routed_experts`
- Determines `combined_redundant_experts` (number of redundant expert groups per rank)
- Initializes default `phy2log` mapping via `update_redundancy_mapping()`
- Creates a cached `CompiledSolver` instance via `_get_solver()`

**Example:**

```python
import torch
from lplb import Planner

# 8-GPU Cube topology: each GPU has 2 redundants
# r2o[i, j] indicates redundant j on rank i is copied from rank r2o[i, j]
r2o = torch.tensor([
    [1, 2],  # GPU 0's redundants from GPUs 1, 2
    [0, 3],  # GPU 1's redundants from GPUs 0, 3
    [3, 0],  # GPU 2's redundants from GPUs 3, 0
    [2, 1],  # GPU 3's redundants from GPUs 2, 1
], dtype=torch.int32)

planner = Planner(
    redundant_to_original=r2o,
    n_routed_experts=64,  # 8 GPUs × 8 experts per GPU
    n_logical_routed_experts=48,  # 8 GPUs × 6 logical per GPU
    ep_size=8,
    group=None  # single-node, no distributed coordination
)
```

**Sources:** [lplb/planner.py:38-102]()

---

### init_from_deep_ep

```python
def init_from_deep_ep(self, buffer: Buffer) -> None
```

Initializes optimized communication using a DeepEP Buffer. This method should be called once if DeepEP integration is desired for faster workload synchronization.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `buffer` | `deep_ep.Buffer` | DeepEP Buffer instance providing optimized NVLINK/NVSHMEM communication primitives. |

**Behavior:**

- Sets `self.deep_ep_initialized = True` to enable optimized communication paths
- Delegates to `self.solver.init_comm()` with configuration from the buffer:
  - Device: CUDA
  - Use high-latency fallback: `not buffer.low_latency_mode`
  - Disable RDMA: `buffer.num_rdma_bytes == 0`

This method is idempotent; calling it multiple times has no effect after the first call.

**Example:**

```python
from deep_ep import Buffer

buffer = Buffer(...)
planner.init_from_deep_ep(buffer)
```

**Sources:** [lplb/planner.py:104-113]()

---

### update_redundancy_mapping

```python
def update_redundancy_mapping(
    self, 
    workload: torch.Tensor | None = None
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

Updates the expert redundancy mapping based on historical workload statistics. This method runs EPLB (static load balancing) to reorder experts and create optimal redundancy configurations.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `workload` | `torch.Tensor \| None` | Historical workload statistics per logical expert. Shape: `[n_logical_routed_experts]`. If `None`, uses identity mapping without reordering. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `phy2log` | `torch.Tensor` | Physical-to-logical expert mapping. Shape: `[n_routed_experts]`. Each entry indicates the logical expert ID of the corresponding physical expert. |
| `log2phy` | `torch.Tensor` | Logical-to-physical expert mapping. Shape: `[n_logical_routed_experts, max_logcnt]`. Each row contains the physical expert IDs (replicas) for a logical expert, padded with `-1`. |
| `logcnt` | `torch.Tensor` | Replica count per logical expert. Shape: `[n_logical_routed_experts]`. Currently always 2 (one original + one redundant). |

**Algorithm:**

1. If `workload` is `None`, creates identity mapping
2. Otherwise, calls `rebalance_experts()` to:
   - Reorder experts by load
   - Replicate high-load experts
   - Pack experts onto GPUs using balanced bin-packing
3. Sorts experts on each device by descending workload
4. Selects top experts for redundancy creation based on `combined_redundant_experts`
5. Applies topology-based redundancy using `self.r2o`
6. Constructs bidirectional mappings (`phy2log`, `log2phy`)
7. Stores `phy2log` in `self.phy2log` for use by solver

**Example:**

```python
# Update mapping with uniform workload (no reordering)
phy2log, log2phy, logcnt = planner.update_redundancy_mapping()

# Update mapping based on historical workload
workload = torch.rand(48, device='cuda')  # 48 logical experts
phy2log, log2phy, logcnt = planner.update_redundancy_mapping(workload)
```

**Sources:** [lplb/planner.py:115-182]()

---

### count_workload

```python
def count_workload(
    self, 
    idx: torch.Tensor, 
    n_sms: int
) -> tuple[torch.Tensor, torch.Tensor]
```

Counts the workload for each logical expert using a GPU-accelerated kernel that computes per-SM histograms.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `idx` | `torch.Tensor` | Logical expert indices selected by the router. Shape: arbitrary. Values in range `[-1, n_logical_routed_experts)`. Value `-1` indicates no expert (ignored in counting). |
| `n_sms` | `int` | Number of CUDA streaming multiprocessors to use. Typically obtained via `torch.cuda.get_device_properties().multi_processor_count`. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `local_workload` | `torch.Tensor` | Total count per logical expert on this rank. Shape: `[n_logical_routed_experts]`. |
| `local_workload_by_sm` | `torch.Tensor` | Per-SM prefix sum of workload. Shape: `[n_sms, n_logical_routed_experts]`. Used internally by `weighted_select_target()`. |

**Implementation:**

Delegates to `self.solver.count_idx()` which launches `kernel_count_idx` on the GPU. The kernel uses atomic operations to build histograms in shared memory, then writes results to global memory.

**Example:**

```python
idx = torch.randint(0, 48, (1024, 8), device='cuda')  # batch of expert selections
n_sms = 108  # for A100
local_workload, local_workload_by_sm = planner.count_workload(idx, n_sms)
print(local_workload.sum())  # total tokens routed
```

**Sources:** [lplb/planner.py:184-194]()

---

### solve_probs

```python
def solve_probs(
    self,
    workload: torch.Tensor,
    avail_counter: torch.Tensor,
) -> torch.Tensor
```

Solves the linear programming problem to compute optimal load distribution ratios between original and redundant experts.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `workload` | `torch.Tensor` | Per-expert workload statistics. Shape: `[n_group * group_size * n_local_logical_routed_experts]` (flattened), or equivalently the total number of logical experts across all ranks. |
| `avail_counter` | `torch.Tensor` | Feasible solution counter (for validation). Shape: `[1]`. Incremented if LP solver finds valid solution. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `o_weight` | `torch.Tensor` | Load distribution ratio for redundant experts. Shape: `[num_redundants, combined_redundant_experts]`. Values sum to 1 across each redundant pair. |

**Behavior:**

1. Reshapes `workload` into `[n_group, group_size, n_local_logical_routed_experts]`
2. If distributed mode (non-`None` `ep_group`) and DeepEP not initialized:
   - Clones workload and performs `all_reduce()` across ranks
3. Delegates to `self.solver.solve()` which:
   - Normalizes workload (max = 1)
   - Formulates LP constraints
   - Runs 5-iteration Interior Point Method on GPU
   - Validates convergence
   - Returns distribution ratios or uniform fallback (0.5)

**Example:**

```python
local_workload, _ = planner.count_workload(idx, n_sms)
avail_counter = torch.zeros(1, device='cuda', dtype=torch.int32)
o_weight = planner.solve_probs(local_workload, avail_counter)
# o_weight[i, j] indicates ratio of load for redundant i, expert group j
```

**Sources:** [lplb/planner.py:196-217]()

---

### weighted_select_target

```python
def weighted_select_target(
    self,
    idx: torch.Tensor,
    o_weight: torch.Tensor,
    local_workload_by_sm: torch.Tensor,
    n_sms: int,
) -> torch.Tensor
```

Maps logical expert indices to physical expert indices using the computed load distribution ratios. This mapping is deterministic based on per-SM workload prefixes, ensuring consistent load distribution.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `idx` | `torch.Tensor` | Logical expert indices. Shape: arbitrary. Values in range `[-1, n_logical_routed_experts)`. |
| `o_weight` | `torch.Tensor` | Load distribution ratios from `solve_probs()`. Shape: `[num_redundants, combined_redundant_experts]`. |
| `local_workload_by_sm` | `torch.Tensor` | Per-SM workload prefix sum from `count_workload()`. Shape: `[n_sms, n_logical_routed_experts]`. |
| `n_sms` | `int` | Number of CUDA streaming multiprocessors. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `physical_idx` | `torch.Tensor` | Physical expert indices. Same shape as `idx`. Values in range `[-1, n_routed_experts)`. Value `-1` preserved from input. |

**Implementation:**

Delegates to `self.solver.map_idx()` which launches `kernel_map_idx`. The kernel:
1. Looks up the logical expert's redundancy status
2. If not redundant, maps directly via `phy2log`
3. If redundant, uses `o_weight` threshold and per-SM prefix to deterministically select original or replica
4. Applies `o2r` inverse mapping to find physical index

**Example:**

```python
physical_idx = planner.weighted_select_target(
    idx, o_weight, local_workload_by_sm, n_sms
)
# Use physical_idx for expert execution
```

**Sources:** [lplb/planner.py:219-243]()

---

### run

```python
def run(
    self,
    idx: torch.Tensor,
    avail_counter: torch.Tensor,
    n_sms: int | None = None,
) -> torch.Tensor
```

Main entry point that performs the complete load balancing pipeline: count workload, solve LP, and map indices.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `idx` | `torch.Tensor` | Logical expert indices from router. Shape: arbitrary. Values in range `[-1, n_logical_routed_experts)`. |
| `avail_counter` | `torch.Tensor` | Feasible solution counter. Shape: `[1]`. |
| `n_sms` | `int \| None` | Number of CUDA SMs. If `None`, auto-detected from current device. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `physical_idx` | `torch.Tensor` | Physical expert indices. Same shape as `idx`. Values in range `[-1, n_routed_experts)`. |

**Pipeline:**

```mermaid
graph LR
    Input["idx<br/>(logical indices)"]
    Count["count_workload()<br/>→ local_workload,<br/>local_workload_by_sm"]
    Solve["solve_probs()<br/>→ o_weight,<br/>global_workload"]
    Map["weighted_select_target()<br/>→ physical_idx"]
    Output["physical_idx<br/>(for expert execution)"]
    
    Input --> Count
    Count --> Solve
    Solve --> Map
    Count --> Map
    Map --> Output
```

**Example:**

```python
# Simple usage: one-call load balancing
idx = router_output  # logical expert indices
avail_counter = torch.zeros(1, device='cuda', dtype=torch.int32)
physical_idx = planner.run(idx, avail_counter)

# Now execute experts using physical_idx
expert_output = expert_layer(tokens, physical_idx)
```

**Sources:** [lplb/planner.py:245-266]()

---

## EPLB Functions

The `lplb.eplb` module provides static expert rebalancing functions. These are used internally by `Planner.update_redundancy_mapping()` but can also be called directly for offline analysis.

### rebalance_experts

```python
def rebalance_experts(
    weight: torch.Tensor,
    num_replicas: int,
    num_groups: int,
    num_nodes: int,
    num_gpus: int
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

Main entry point for expert-parallelism load balancing. Determines whether to use hierarchical or global balancing policy based on topology.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `weight` | `torch.Tensor` | Load statistics for all logical experts. Shape: `[layers, num_logical_experts]`. Typically token counts per expert. |
| `num_replicas` | `int` | Total number of physical experts after replication. Must be multiple of `num_gpus`. |
| `num_groups` | `int` | Number of expert groups (for topology partitioning). |
| `num_nodes` | `int` | Number of server nodes. Intra-node communication (e.g., NVLink) is faster than inter-node. |
| `num_gpus` | `int` | Total number of GPUs. Must be multiple of `num_nodes`. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `physical_to_logical_map` | `torch.Tensor` | Expert index of each replica. Shape: `[layers, num_replicas]`. |
| `logical_to_physical_map` | `torch.Tensor` | Replica indices for each expert. Shape: `[layers, num_logical_experts, max_replicas]`. Padded with `-1`. |
| `expert_count` | `torch.Tensor` | Number of physical replicas per logical expert. Shape: `[layers, num_logical_experts]`. |

**Policy Selection:**

- If `num_groups % num_nodes == 0`: Uses hierarchical load-balance policy (calls `rebalance_experts_hierarchical`)
- Otherwise: Uses global load-balance policy (calls `rebalance_experts_hierarchical` with `num_groups=1`, `num_nodes=1`)

**Example:**

```python
from lplb.eplb import rebalance_experts

# 8 GPUs, 1 node, 32 logical experts → 48 physical (with redundancy)
weight = torch.rand(4, 32)  # 4 layers, 32 experts
phy2log, log2phy, logcnt = rebalance_experts(
    weight=weight,
    num_replicas=48,
    num_groups=4,
    num_nodes=1,
    num_gpus=8
)
```

**Sources:** [lplb/eplb.py:151-190]()

---

### rebalance_experts_hierarchical

```python
def rebalance_experts_hierarchical(
    weight: torch.Tensor,
    num_physical_experts: int,
    num_groups: int,
    num_nodes: int,
    num_gpus: int
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

Performs hierarchical load balancing with three-stage pipeline: pack groups to nodes, replicate experts within nodes, pack physical experts to GPUs.

**Parameters:**

Same as `rebalance_experts()` except:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_physical_experts` | `int` | Replaces `num_replicas` for clarity. Same meaning. |

**Returns:**

Same as `rebalance_experts()`.

**Algorithm Pipeline:**

```mermaid
graph TB
    Input["weight<br/>[layers, num_logical_experts]"]
    
    Step1["Step 1: Pack Groups to Nodes<br/>balanced_packing()<br/>→ group_pack_index"]
    Step2["Step 2: Replicate Experts<br/>replicate_experts()<br/>→ phy2mlog, phyrank, mlogcnt"]
    Step3["Step 3: Pack Physical to GPUs<br/>balanced_packing()<br/>→ pack_index, rank_in_pack"]
    
    Permute1["Permute: log → mlog<br/>(group-reordered)"]
    Permute2["Permute: phy → pphy<br/>(GPU-reordered)"]
    Output["pphy2log, pphyrank, logcnt"]
    
    Input --> Step1
    Step1 --> Permute1
    Permute1 --> Step2
    Step2 --> Step3
    Step3 --> Permute2
    Permute2 --> Output
```

**Example:**

```python
from lplb.eplb import rebalance_experts_hierarchical

phy2log, rank, logcnt = rebalance_experts_hierarchical(
    weight=weight,
    num_physical_experts=48,
    num_groups=4,
    num_nodes=1,
    num_gpus=8
)
```

**Sources:** [lplb/eplb.py:80-148]()

---

### replicate_experts

```python
def replicate_experts(
    weight: torch.Tensor,
    num_phy: int
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

Replicates experts to minimize maximum load across all replicas. Uses greedy algorithm: repeatedly replicate the highest-loaded expert.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `weight` | `torch.Tensor` | Expert workload. Shape: `[X, num_log]` where `X` is batch dimension (e.g., layers × nodes). |
| `num_phy` | `int` | Total number of physical experts after replication. Must be ≥ `num_log`. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `phy2log` | `torch.Tensor` | Logical expert ID of each physical expert. Shape: `[X, num_phy]`. |
| `rank` | `torch.Tensor` | Replica rank (0 for original, 1+ for copies). Shape: `[X, num_phy]`. |
| `logcnt` | `torch.Tensor` | Number of replicas per logical expert. Shape: `[X, num_log]`. |

**Algorithm:**

1. Initialize first `num_log` physical experts as identity mapping (originals)
2. For each additional physical expert slot:
   - Find logical expert with maximum `weight / logcnt` ratio
   - Create replica with `rank = logcnt`
   - Increment `logcnt` for that logical expert

**Example:**

```python
from lplb.eplb import replicate_experts

weight = torch.tensor([[10.0, 5.0, 8.0]])  # 3 experts
phy2log, rank, logcnt = replicate_experts(weight, num_phy=5)
# phy2log might be [0, 1, 2, 0, 2] (replicate experts 0 and 2)
# rank would be [0, 0, 0, 1, 1]
# logcnt would be [2, 1, 2]
```

**Sources:** [lplb/eplb.py:49-77]()

---

### balanced_packing

```python
def balanced_packing(
    weight: torch.Tensor,
    num_packs: int
) -> tuple[torch.Tensor, torch.Tensor]
```

Packs weighted items into bins such that each bin contains exactly `n/m` items and total weights are balanced. Uses greedy first-fit-decreasing heuristic.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `weight` | `torch.Tensor` | Weight of each item. Shape: `[X, n]` where `X` is batch dimension. |
| `num_packs` | `int` | Number of packs (bins). Must divide `n` evenly. |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `pack_index` | `torch.Tensor` | Pack index of each item. Shape: `[X, n]`. Values in range `[0, num_packs)`. |
| `rank_in_pack` | `torch.Tensor` | Rank of item within its pack. Shape: `[X, n]`. Values in range `[0, n/num_packs)`. |

**Algorithm:**

1. Sort items by weight (descending)
2. For each item:
   - Find pack with minimum total weight that has room
   - Assign item to that pack
   - Update pack weight and item count

**Special Case:**

If `groups_per_pack == 1` (each item goes in its own pack), returns trivial assignment without sorting.

**Example:**

```python
from lplb.eplb import balanced_packing

weight = torch.tensor([[5.0, 2.0, 8.0, 3.0, 6.0, 1.0]])
pack_index, rank_in_pack = balanced_packing(weight, num_packs=2)
# Assigns 3 items per pack, balancing total weights
# pack_index: [0, 1, 0, 1, 0, 1] or similar
```

**Sources:** [lplb/eplb.py:6-46]()

---

## Data Flow Through API

The following diagram illustrates how data flows through the Planner API during a typical load balancing operation:

```mermaid
graph TB
    subgraph "Input Data"
        RouterIdx["router output<br/>idx: logical expert indices<br/>[batch, seq, topk]"]
        Workload["historical workload<br/>(optional, for EPLB)<br/>[n_logical_experts]"]
        Topology["topology config<br/>r2o matrix<br/>[group_size, num_redundants]"]
    end
    
    subgraph "Planner State"
        R2O["self.r2o<br/>(redundant→original)"]
        O2R["self.o2r<br/>(original→redundant)"]
        Phy2Log["self.phy2log<br/>(physical→logical)"]
        Solver["self.solver<br/>(CompiledSolver)"]
    end
    
    subgraph "API Methods"
        Init["__init__()<br/>Setup topology"]
        Update["update_redundancy_mapping()<br/>Run EPLB"]
        Count["count_workload()<br/>Count per-expert tokens"]
        Solve["solve_probs()<br/>LP optimization"]
        Map["weighted_select_target()<br/>Deterministic mapping"]
    end
    
    subgraph "Intermediate Results"
        LocalWL["local_workload<br/>[n_logical_experts]"]
        LocalWLBySM["local_workload_by_sm<br/>[n_sms, n_logical_experts]"]
        OWeight["o_weight<br/>[num_redundants, combined]"]
    end
    
    subgraph "Output Data"
        PhysicalIdx["physical expert indices<br/>[batch, seq, topk]<br/>ready for expert execution"]
    end
    
    Topology --> Init
    Init --> R2O
    Init --> O2R
    Init --> Solver
    
    Workload --> Update
    Update --> Phy2Log
    
    RouterIdx --> Count
    Count --> LocalWL
    Count --> LocalWLBySM
    
    LocalWL --> Solve
    R2O --> Solve
    Phy2Log --> Solve
    Solve --> OWeight
    
    RouterIdx --> Map
    OWeight --> Map
    LocalWLBySM --> Map
    O2R --> Map
    Phy2Log --> Map
    
    Map --> PhysicalIdx
```

**Sources:** [lplb/planner.py:245-266](), [lplb/planner.py:184-243]()

---

## Type Reference

### Key Data Structures

| Type | Shape | Description |
|------|-------|-------------|
| `redundant_to_original` (r2o) | `[group_size, num_redundants]` | Topology matrix. Entry `[i,j]` indicates which rank's expert is copied as redundant `j` on rank `i`. |
| `original_to_redundant` (o2r) | `[group_size, num_redundants]` | Inverse of r2o via `argsort()`. Used for reverse lookup during index mapping. |
| `phy2log` | `[n_routed_experts]` | Maps each physical expert to its logical expert ID. |
| `log2phy` | `[n_logical_experts, max_replicas]` | Maps each logical expert to its physical replica IDs. Padded with `-1`. |
| `logcnt` | `[n_logical_experts]` | Count of physical replicas per logical expert. |
| `o_weight` | `[num_redundants, combined]` | Load distribution ratios from LP solver. Values sum to 1 for each redundant pair. |
| `local_workload` | `[n_logical_experts]` | Per-expert token count on current rank. |
| `local_workload_by_sm` | `[n_sms, n_logical_experts]` | Per-SM prefix sum of workload. Used for deterministic mapping. |

**Sources:** [lplb/planner.py:38-267]()

---

## Relationship to Internal Components

The public API delegates to internal components that perform the actual computation:

```mermaid
graph TB
    subgraph "User Code"
        UserCode["MoE Model Integration"]
    end
    
    subgraph "Public API"
        PlannerAPI["Planner class<br/>(lplb.planner)"]
        EPLBAPI["EPLB functions<br/>(lplb.eplb)"]
    end
    
    subgraph "Internal Layer"
        GetSolver["_get_solver()<br/>cached factory"]
        CompiledSolver["CompiledSolver<br/>(lplb._cpp)"]
    end
    
    subgraph "CUDA Kernels"
        CountKernel["kernel_count_idx"]
        SolveKernel["kernel_solve"]
        MapKernel["kernel_map_idx"]
    end
    
    subgraph "Math Libraries"
        cuSolverDx["cuSolverDx<br/>(Cholesky solver)"]
        cuBLASDx["cuBLASDx<br/>(Matrix ops)"]
    end
    
    UserCode --> PlannerAPI
    PlannerAPI --> EPLBAPI
    PlannerAPI --> GetSolver
    GetSolver --> CompiledSolver
    
    CompiledSolver --> CountKernel
    CompiledSolver --> SolveKernel
    CompiledSolver --> MapKernel
    
    SolveKernel --> cuSolverDx
    SolveKernel --> cuBLASDx
```

For details on the internal implementation, see:
- [C++ Extension and Runtime Compilation](#5.3)
- [CUDA Kernel Implementation](#5.4)
- [Linear Programming Solver](#5.5)

**Sources:** [lplb/planner.py:17-35](), [lplb/planner.py:95-102]()

---


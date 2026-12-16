<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/__init__.py](lplb/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to LPLB (Linear-Programming-Based Load Balancer), explaining what it is, the problem it solves, and how it fits into the Mixture-of-Experts (MoE) model optimization landscape. For installation instructions, see [Getting Started](#2). For detailed architecture information, see [System Architecture](#5). For API usage, see [API Reference](#4).

## What is LPLB?

LPLB is a parallel load balancer that optimizes expert-parallel workload distribution in Mixture-of-Experts (MoE) models using linear programming. It addresses **dynamic load imbalance** that occurs on a per-batch basis during training, complementing static load balancing strategies.

The system consists of three main components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **EPLB** | Static load balancing via expert reordering and replication | Python module `lplb.eplb` |
| **LPLB** | Dynamic per-batch load balancing via LP optimization | C++ extension + CUDA kernels |
| **LP Solver** | Interior Point Method solver for optimization | CUDA kernel with cuSolverDx/cuBLASDx |

Sources: [README.md:1-80]()

## The Load Imbalance Problem in MoE

In Mixture-of-Experts models with expert parallelism, tokens are routed to different experts across GPUs based on a routing mechanism. This creates two types of load imbalance:

1. **Static Imbalance**: Consistent workload skew across experts due to data distribution (e.g., Expert 0 always receives 2x tokens). EPLB handles this through expert reordering and balanced packing.

2. **Dynamic Imbalance**: Per-batch fluctuations in token distribution caused by small-batch randomness during training. Even with perfect static balancing, individual batches can exhibit severe imbalance.

LPLB targets the dynamic imbalance problem by redistributing tokens between redundant expert replicas on a per-batch basis.

Sources: [README.md:59-79]()

## LPLB's Solution Approach

### Redundancy-Based Load Balancing

```mermaid
graph TB
    subgraph "Problem Formulation"
        Experts["Original Experts<br/>(distributed across GPUs)"]
        Workload["Per-batch Token<br/>Assignments"]
        Imbalance["Load Imbalance<br/>(some GPUs overloaded)"]
    end
    
    subgraph "EPLB: Static Setup"
        Reorder["rebalance_experts()<br/>Expert Reordering"]
        Replicate["Topology-based<br/>Replication"]
        R2O["r2o Matrix<br/>(redundant_to_original)"]
    end
    
    subgraph "LPLB: Dynamic Optimization"
        Count["count_workload()<br/>Per-SM Histogram"]
        Solve["solve_probs()<br/>LP Optimization"]
        Remap["weighted_select_target()<br/>Index Remapping"]
    end
    
    subgraph "Output"
        Physical["Physical Expert<br/>Indices"]
        Balanced["Balanced Workload<br/>across GPUs"]
    end
    
    Experts --> Workload
    Workload --> Imbalance
    
    Imbalance --> Reorder
    Reorder --> Replicate
    Replicate --> R2O
    
    R2O --> Count
    Workload --> Count
    Count --> Solve
    Solve --> Remap
    Workload --> Remap
    
    Remap --> Physical
    Physical --> Balanced
```

**LPLB's Solution Strategy**

LPLB creates redundant expert replicas according to a topology (defined by the `r2o` matrix). Each redundant expert is linked to an original expert, forming "edges" between GPUs. For each batch:

1. **Count Workload**: The `count_workload()` method aggregates token assignments per expert across all SMs
2. **Solve LP**: The `solve_probs()` method formulates and solves a linear program to determine optimal token distribution ratios between original and redundant experts
3. **Remap Indices**: The `weighted_select_target()` method deterministically redirects tokens from logical expert indices to physical indices

The LP solver minimizes maximum GPU load while respecting edge capacities (number of tokens assigned to each redundant expert).

Sources: [README.md:57-80](), [lplb/__init__.py:1-5]()

## System Architecture Overview

### Three-Layer Architecture

```mermaid
graph TB
    subgraph "Layer 1: Python API"
        Planner["lplb.Planner<br/>planner.py"]
        EPLB["lplb.eplb module<br/>eplb.py"]
        PlannerRun["Planner.run()"]
        PlannerCount["Planner.count_workload()"]
        PlannerSolve["Planner.solve_probs()"]
        PlannerSelect["Planner.weighted_select_target()"]
    end
    
    subgraph "Layer 2: C++ Extension"
        CompiledSolver["lplb._cpp.CompiledSolver<br/>plugin.cpp"]
        NVRTC["NVRTC Compiler<br/>Runtime Compilation"]
        Cache["Kernel Cache<br/>~/.lplb/"]
    end
    
    subgraph "Layer 3: CUDA Execution"
        KernelSolve["kernel_solve<br/>minilp.cu"]
        KernelCount["kernel_count_idx<br/>minilp.cu"]
        KernelMap["kernel_map_idx<br/>minilp.cu"]
        cuSolver["cuSolverDx<br/>Linear System Solver"]
        cuBLAS["cuBLASDx<br/>Matrix Operations"]
    end
    
    subgraph "Distributed Communication"
        TorchDist["torch.distributed<br/>ProcessGroup"]
        NVSHMEM["NVSHMEM<br/>Inter-node RDMA"]
        CUDAIPC["CUDA IPC<br/>Intra-node P2P"]
        DeepEP["DeepEP Buffer<br/>(optional)"]
    end
    
    Planner --> PlannerRun
    PlannerRun --> PlannerCount
    PlannerRun --> PlannerSolve
    PlannerRun --> PlannerSelect
    
    Planner --> EPLB
    PlannerCount --> CompiledSolver
    PlannerSolve --> CompiledSolver
    PlannerSelect --> CompiledSolver
    
    CompiledSolver --> NVRTC
    NVRTC --> Cache
    CompiledSolver --> KernelCount
    CompiledSolver --> KernelSolve
    CompiledSolver --> KernelMap
    
    KernelSolve --> cuSolver
    KernelSolve --> cuBLAS
    
    Planner --> TorchDist
    KernelSolve --> NVSHMEM
    KernelSolve --> CUDAIPC
    Planner -.->|optional| DeepEP
    DeepEP --> NVSHMEM
```

**Layer Responsibilities**

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **Python API** | `Planner`, `eplb` module | Orchestration, static balancing, distributed coordination |
| **C++ Extension** | `CompiledSolver`, NVRTC, cache | Runtime kernel compilation, module loading, memory management |
| **CUDA Execution** | Three kernels, math libraries | Workload counting, LP solving, index remapping |
| **Communication** | torch.distributed, NVSHMEM, IPC | Workload synchronization, cross-GPU data exchange |

The `Planner` class in [lplb/planner.py]() serves as the main entry point. It delegates static balancing to the `eplb` module and dynamic balancing to the `CompiledSolver` C++ extension. The extension uses NVRTC to compile specialized CUDA kernels at runtime, caching them in `~/.lplb/` for reuse.

Sources: [README.md:1-80](), [lplb/__init__.py:1-5]()

## Key Components

### Planner Class

The `Planner` class is the primary API users interact with. It encapsulates the entire load balancing pipeline:

```python
# From lplb/__init__.py
from lplb.planner import Planner
```

**Core Methods**:
- `__init__()`: Initializes topology, creates `CompiledSolver`, configures communication
- `run()`: Main entry point that orchestrates counting, solving, and remapping
- `count_workload()`: Aggregates per-SM token counts into global histograms
- `solve_probs()`: Invokes LP solver to compute optimal distribution ratios
- `weighted_select_target()`: Remaps logical to physical expert indices
- `update_redundancy_mapping()`: Updates the `r2o` topology matrix
- `init_from_deep_ep()`: Optional integration with DeepEP buffer

For complete API documentation, see [Planner Class](#4.1).

Sources: [lplb/__init__.py:1-5]()

### EPLB Module

The `eplb` module handles static load balancing through expert reordering and replication:

- `rebalance_experts()`: Main function that reorders experts by load and assigns them to GPUs
- `replicate_experts()`: Creates redundant experts based on topology
- `balanced_packing()`: Bin-packing algorithm for distributing experts across GPUs

EPLB runs once during initialization or when expert statistics change significantly. For details, see [EPLB: Static Load Balancing](#3.2).

Sources: [README.md:59-80]()

### CompiledSolver (C++ Extension)

The `CompiledSolver` class in `plugin.cpp` provides the interface between Python and CUDA:

- Manages NVRTC-based runtime kernel compilation
- Loads pre-compiled cuSolverDx and cuBLASDx libraries
- Implements kernel caching with hash-based collision detection
- Coordinates NVSHMEM communication (if enabled)

The extension is built at install time via `setup.py` and loads dynamically as `lplb._cpp`. For build details, see [Build System](#6).

Sources: [README.md:1-80]()

### LP Solver Implementation

The LP solver implements a **5-iteration Interior Point Method** in the `kernel_solve` CUDA kernel:

**Problem Formulation**:
- **Variables**: Load distribution ratios for original experts, replicas, slack variables, and max-load tracking
- **Constraints**: (1) Total load per rank equals max load, (2) Original + replica load = 1 for each expert
- **Objective**: Minimize maximum GPU load (minimize imbalance)

**Algorithm**:
1. Initialize variables to uniform distribution
2. For 5 iterations:
   - Compute diagonal scaling (`x²`)
   - Perform matrix multiplications using cuBLASDx
   - Solve linear system using cuSolverDx Cholesky decomposition
   - Update solution with computed descent direction
3. Validate convergence and return solution

The solver runs entirely on a single SM, completing in ~100 µs for intra-node optimization. For detailed algorithm explanation, see [Linear Programming Solver](#5.5).

Sources: [README.md:59-80]()

### Distributed Communication

LPLB uses a three-tier communication architecture:

| Tier | Mechanism | Use Case |
|------|-----------|----------|
| **Intra-SM** | CUDA shared memory (`__shared__`) | Thread coordination within kernel |
| **Intra-Node** | CUDA IPC (`cudaIpcOpenMemHandle`) | GPU-to-GPU within same node |
| **Inter-Node** | NVSHMEM (`nvshmem_putmem_signal`) | RDMA across network |

Communication is coordinated via `torch.distributed.ProcessGroup`, with optional DeepEP integration for optimized NVLINK/NVSHMEM paths. For details, see [Distributed Communication Architecture](#5.6).

Sources: [README.md:1-80]()

## Topology Configurations

LPLB supports three predefined topologies encoded in the `r2o` (redundant-to-original) matrix:

| Topology | GPU Count | Characteristics | Use Case |
|----------|-----------|-----------------|----------|
| **Cube** | 8 | Cube graph with diagonals | Intra-node balancing |
| **Hypercube** | 16 | Hypercube without diagonals | 2-node EP parallelism |
| **Torus** | Flexible | 2D torus with wraparound | Global cross-node balancing |

Custom topologies can be defined by specifying a custom `r2o` matrix. For detailed topology documentation, see [Topology Configurations](#3.4).

Sources: [README.md:73-79]()

## When to Use LPLB

**Use LPLB when**:
- Training MoE models with expert parallelism across multiple GPUs
- Experiencing dynamic load imbalance despite static balancing
- Batch sizes are small enough that per-batch variance is significant
- Communication overhead (~100 µs solver + sync) is acceptable relative to compute time

**Consider alternatives when**:
- Batch sizes are very large (static imbalance dominates)
- Expert load distribution is already uniform
- Solver overhead exceeds compute savings (extremely small batches)
- Expert parallelism is not used (no cross-GPU load balancing needed)

**Current Limitations** (see [README.md:67-71]()):
- Balances only total token count, not grouped matmul non-linearity
- Solver takes ~100 µs, which may be significant for very small batches
- Under extreme global imbalance, LPLB may underperform pure EPLB

Sources: [README.md:67-71]()

## Research Stage Disclaimer

LPLB is currently in the **early research stage**. Performance improvements and API stability are still under evaluation. The system is functional for experimental use but may undergo significant changes in future releases.

Sources: [README.md:5]()

---


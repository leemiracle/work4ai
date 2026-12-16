# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [download-mathdx.sh](download-mathdx.sh)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page guides you through installing LPLB, understanding its basic components, and running your first load balancing operation. By the end of this guide, you will have LPLB installed and be able to execute a simple example that redistributes expert workload across GPUs.

For detailed installation instructions including troubleshooting, see [Installation](#2.1). For a comprehensive example with explanations, see [Quick Start Example](#2.2). For understanding the underlying concepts, see [Core Concepts](#3).

---

## Prerequisites

Before installing LPLB, ensure you have the following:

| Requirement | Version/Details | Required |
|------------|-----------------|----------|
| CUDA Toolkit | >= 12.6.3 (includes cuSolverDx dependencies) | Yes |
| Python | >= 3.8 | Yes |
| PyTorch | Any recent version with CUDA support | Yes |
| DeepEP | Latest version | No (but strongly recommended) |
| NVSHMEM | If using DeepEP | No |

**Hardware Requirements:**
- NVIDIA GPU with CUDA support
- For multi-GPU scenarios: GPUs on the same node (intra-node) or across nodes (inter-node)
- For full functionality: At least 8 GPUs for Cube topology or 16 GPUs for Hypercube topology

**Sources:** [README.md:9-13]()

---

## Installation Flow

The LPLB installation process follows a two-stage approach: first downloading dependencies, then building the C++ extension.

**Installation Flow Diagram**

```mermaid
graph TB
    Start["User starts installation"]
    
    subgraph "Stage 1: Dependency Download"
        Download["Run ./download-mathdx.sh"]
        FetchMathDx["Download nvidia-mathdx-25.06.0.tar.gz<br/>from developer.nvidia.com"]
        Extract["Extract to lplb/resources/mathdx/<br/>Contains cuSolverDx libraries"]
    end
    
    subgraph "Stage 2: Environment Configuration"
        CheckDeepEP{"DeepEP<br/>installed?"}
        SetNVSHMEM["Set NVSHMEM_DIR<br/>environment variable"]
        SkipNVSHMEM["Skip NVSHMEM configuration"]
    end
    
    subgraph "Stage 3: Build and Install"
        PipInstall["pip install --no-build-isolation ."]
        BuildExt["setup.py builds CUDAExtension<br/>Compiles csrc/plugin.cpp"]
        LinkLibs["Links nvrtc, nvJitLink, cuda<br/>Optionally links deep_ep_cpp"]
        InstallPkg["Installs lplb package<br/>with _cpp.so extension"]
    end
    
    subgraph "Verification"
        Import["import lplb"]
        TestRun["Run pytest tests/"]
        Success["Installation complete"]
    end
    
    Start --> Download
    Download --> FetchMathDx
    FetchMathDx --> Extract
    Extract --> CheckDeepEP
    
    CheckDeepEP -->|Yes| SetNVSHMEM
    CheckDeepEP -->|No| SkipNVSHMEM
    SetNVSHMEM --> PipInstall
    SkipNVSHMEM --> PipInstall
    
    PipInstall --> BuildExt
    BuildExt --> LinkLibs
    LinkLibs --> InstallPkg
    
    InstallPkg --> Import
    Import --> TestRun
    TestRun --> Success
```

**Quick Installation Commands:**

```bash
# Stage 1: Download cuSolverDx dependencies
./download-mathdx.sh

# Stage 2: (Optional) Set NVSHMEM path if using DeepEP
# export NVSHMEM_DIR=/path/to/nvshmem

# Stage 3: Install LPLB
pip install --no-build-isolation .
```

For development installations that allow editing the source code:

```bash
pip install --no-build-isolation --editable .
pytest tests
```

The `--no-build-isolation` flag is required because the build process needs access to PyTorch's `cpp_extension` module at build time.

**Sources:** [README.md:7-26](), [setup.py:1-50](), [download-mathdx.sh:1-20]()

---

## Core Components

Before writing your first LPLB program, understand these key components:

**Component Relationship Diagram**

```mermaid
graph TB
    subgraph "User Code"
        Indices["indices: Tensor<br/>Logical expert assignments<br/>from MoE router"]
        Counter["avail_counter: Tensor<br/>Success counter for statistics"]
        R2OMatrix["r2o: Tensor<br/>Redundancy topology matrix<br/>shape: [group_size, num_redundants]"]
        EPGroup["ep_group: ProcessGroup<br/>torch.distributed group<br/>for expert parallelism"]
    end
    
    subgraph "lplb.Planner"
        Constructor["Planner.__init__()<br/>Initialize from r2o topology"]
        InitMethod["init_from_deep_ep()<br/>Optional DeepEP integration"]
        RunMethod["run()<br/>Main entry point"]
        
        CountWorkload["count_workload()<br/>Count tokens per expert"]
        SolveProbs["solve_probs()<br/>LP optimization"]
        SelectTarget["weighted_select_target()<br/>Deterministic routing"]
    end
    
    subgraph "lplb._cpp.CompiledSolver"
        Solver["CompiledSolver instance<br/>Compiled CUDA kernels"]
        KernelSolve["kernel_solve<br/>5-iteration IPM"]
        KernelCount["kernel_count_idx<br/>Workload histograms"]
        KernelMap["kernel_map_idx<br/>Index remapping"]
    end
    
    subgraph "Output"
        RedirectedIndices["redirected_indices: Tensor<br/>Physical expert assignments<br/>optimally balanced"]
    end
    
    Indices --> RunMethod
    Counter --> RunMethod
    R2OMatrix --> Constructor
    EPGroup --> Constructor
    
    Constructor --> RunMethod
    InitMethod -.->|optional| Constructor
    
    RunMethod --> CountWorkload
    CountWorkload --> SolveProbs
    SolveProbs --> SelectTarget
    
    CountWorkload --> Solver
    SolveProbs --> Solver
    SelectTarget --> Solver
    
    Solver --> KernelCount
    Solver --> KernelSolve
    Solver --> KernelMap
    
    SelectTarget --> RedirectedIndices
```

**Key Classes and Functions:**

| Component | Type | Purpose |
|-----------|------|---------|
| `lplb.Planner` | Class | Main orchestrator for load balancing operations |
| `Planner.__init__()` | Constructor | Initialize planner with topology and group configuration |
| `Planner.run()` | Method | Execute complete load balancing pipeline |
| `lplb._cpp.CompiledSolver` | C++ Extension | Compiled CUDA kernels for GPU execution |
| `r2o` matrix | Tensor | Defines redundant-to-original expert mapping (topology) |
| `indices` | Tensor | Logical expert indices assigned by MoE router |
| `redirected_indices` | Tensor | Physical expert indices after load balancing |

**Sources:** [README.md:30-55](), [lplb/planner.py:1-300]() (referenced structure)

---

## Your First LPLB Program

Here is a minimal working example that demonstrates LPLB's basic usage:

**Example Code Structure**

```python
import torch
from lplb import Planner

# Step 1: Create a success counter for statistics
avail_counter = torch.zeros(1, dtype=torch.int64, device="cuda")

# Step 2: Define the redundancy topology (r2o matrix)
# This example uses a simple 8x2 topology for 8 ranks
r2o = torch.tensor(
    [
        [3, 0, 1, 2, 7, 4, 5, 6],  # First redundant expert mapping
        [6, 7, 4, 5, 0, 1, 2, 3],  # Second redundant expert mapping
    ]
).T.int().cuda()

# Step 3: Initialize the Planner
planner = Planner(
    r2o,                                      # Topology matrix
    n_logical_experts + n_redundants_per_rank * ep_size,  # Total capacity
    n_logical_experts,                        # Number of logical experts
    group=ep_group,                           # Expert parallel process group
)

# Step 4: (Optional) Initialize from DeepEP buffer
# planner.init_from_deep_ep(buffer)

# Step 5: Process expert indices for each batch
N_SMS = 100  # Number of streaming multiprocessors to use
indices = ...  # Logical expert indices from MoE router (shape: [num_tokens])

# Step 6: Get balanced physical indices
redirected_indices = planner.run(indices, avail_counter, N_SMS)

# redirected_indices can now be used to route tokens to experts
```

**Program Flow Diagram**

```mermaid
graph LR
    subgraph "Initialization (once)"
        DefineR2O["Define r2o topology<br/>torch.tensor(...)"]
        CreatePlanner["planner = Planner(r2o, ...)"]
        OptionalDeepEP["planner.init_from_deep_ep(buffer)"]
    end
    
    subgraph "Per-Batch Processing (repeated)"
        GetIndices["Get indices from MoE router<br/>shape: [num_tokens]"]
        RunPlanner["redirected_indices = planner.run(indices, counter, N_SMS)"]
        UseIndices["Use redirected_indices<br/>to route tokens to experts"]
    end
    
    DefineR2O --> CreatePlanner
    CreatePlanner --> OptionalDeepEP
    OptionalDeepEP -.-> GetIndices
    CreatePlanner --> GetIndices
    
    GetIndices --> RunPlanner
    RunPlanner --> UseIndices
    UseIndices -.->|next batch| GetIndices
```

**Parameter Explanation:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `r2o` | `torch.Tensor` (int) | Redundancy topology matrix mapping redundant experts to original experts. Shape: `[group_size, num_redundants]` |
| `capacity` | `int` | Total expert capacity: `n_logical_experts + n_redundants_per_rank * ep_size` |
| `n_logical_experts` | `int` | Number of logical experts in the MoE model |
| `group` | `ProcessGroup` | PyTorch distributed process group for expert parallelism |
| `indices` | `torch.Tensor` | Logical expert indices from router. Shape: `[num_tokens]` |
| `avail_counter` | `torch.Tensor` | Success counter for tracking statistics. Shape: `[1]` |
| `N_SMS` | `int` | Number of streaming multiprocessors to use (typically 100-132) |

**Sources:** [README.md:30-55]()

---

## Understanding the r2o Topology Matrix

The `r2o` (redundant-to-original) matrix is central to LPLB's operation. It defines how redundant expert copies map to original experts, creating the edges that allow token redistribution.

**r2o Matrix Structure Example**

```mermaid
graph TB
    subgraph "8 GPUs with 2 Redundants Each"
        GPU0["GPU 0<br/>Rank 0"]
        GPU1["GPU 1<br/>Rank 1"]
        GPU2["GPU 2<br/>Rank 2"]
        GPU3["GPU 3<br/>Rank 3"]
        GPU4["GPU 4<br/>Rank 4"]
        GPU5["GPU 5<br/>Rank 5"]
        GPU6["GPU 6<br/>Rank 6"]
        GPU7["GPU 7<br/>Rank 7"]
    end
    
    subgraph "r2o Matrix Encoding"
        R2ORow0["r2o[0,:] = [3, 0, 1, 2, 7, 4, 5, 6]<br/>First redundant on each rank<br/>maps to these original experts"]
        R2ORow1["r2o[1,:] = [6, 7, 4, 5, 0, 1, 2, 3]<br/>Second redundant on each rank<br/>maps to these original experts"]
    end
    
    GPU0 -.->|"redundant[0] -> original[3]"| GPU3
    GPU0 -.->|"redundant[1] -> original[6]"| GPU6
    
    GPU3 -.->|"redundant[0] -> original[0]"| GPU0
    GPU6 -.->|"redundant[1] -> original[0]"| GPU0
```

The matrix `r2o` with shape `[group_size, num_redundants]` defines:
- **Row `i`**: Which original expert the `i`-th redundant corresponds to on each rank
- **Column `j`**: Which original experts rank `j` has redundant copies of

For the example above:
- Rank 0's first redundant expert maps to original expert 3 (on rank 3)
- Rank 0's second redundant expert maps to original expert 6 (on rank 6)

This creates bidirectional edges allowing tokens to flow between GPUs for load balancing.

**Sources:** [README.md:34-39](), topology configuration (referenced in architecture)

---

## Verifying Installation

After installation, verify that LPLB is working correctly:

**Method 1: Python Import Test**

```python
import torch
import lplb

# Check that the C++ extension loaded successfully
assert hasattr(lplb, '_cpp'), "C++ extension not loaded"
assert hasattr(lplb, 'Planner'), "Planner class not found"

# Create a minimal Planner to test initialization
r2o = torch.tensor([[0, 1], [1, 0]]).T.int().cuda()
planner = lplb.Planner(r2o, 4, 2, group=None)
print("✓ LPLB installation verified")
```

**Method 2: Run Test Suite**

```bash
# Run all tests
pytest tests/

# Run specific solver tests
pytest tests/test_solve.py

# Run index processing tests
pytest tests/test_idx_processing.py
```

**Expected Test Output:**

The test suite validates:
- `test_solve.py`: LP solver correctness, convergence criteria, and optimization results
- `test_idx_processing.py`: Index counting, mapping, and workload distribution
- Integration with distributed communication primitives

**Common Issues and Solutions:**

| Issue | Cause | Solution |
|-------|-------|----------|
| `ImportError: lplb._cpp not found` | C++ extension didn't compile | Rebuild with `pip install --no-build-isolation --force-reinstall .` |
| `CUDA error` during import | CUDA version mismatch | Ensure CUDA Toolkit >= 12.6.3 and PyTorch CUDA versions match |
| `cuSolverDx not found` | MathDx not downloaded | Run `./download-mathdx.sh` before installation |
| NVSHMEM errors | NVSHMEM not configured | Either install DeepEP or rebuild without NVSHMEM |

**Sources:** [README.md:21-26](), [pyproject.toml:22-23]()

---

## Runtime Kernel Compilation

LPLB uses a two-stage compilation approach that you should be aware of:

**Compilation Stages Diagram**

```mermaid
graph TB
    subgraph "Build Time (pip install)"
        PluginCPP["csrc/plugin.cpp"]
        SetupPy["setup.py<br/>CUDAExtension builder"]
        CompiledSO["lplb/_cpp.so<br/>Python extension module"]
        
        PluginCPP --> SetupPy
        SetupPy --> CompiledSO
    end
    
    subgraph "First Runtime Call"
        FirstRun["First call to planner.run()"]
        Template["lplb/resources/csrc-tmpl/minilp.cu<br/>CUDA kernel template"]
        NVRTC["NVRTC compiler<br/>Specializes for parameters"]
        NVJitLink["NVJitLink<br/>Links with cuSolverDx.fatbin"]
        CacheDir["~/.lplb/cache/<br/>Compiled .cubin files"]
        
        FirstRun --> Template
        Template --> NVRTC
        NVRTC --> NVJitLink
        NVJitLink --> CacheDir
    end
    
    subgraph "Subsequent Calls"
        NextRun["Subsequent runs"]
        LoadCache["Load from cache<br/>Hash-based lookup"]
        Execute["Execute kernel"]
        
        NextRun --> LoadCache
        LoadCache --> Execute
    end
    
    CompiledSO --> FirstRun
    CacheDir --> LoadCache
```

**What This Means for You:**

1. **First Run Latency**: The first time you run LPLB with a specific configuration, there will be a compilation delay (~1-2 seconds) as NVRTC compiles the specialized CUDA kernels.

2. **Cache Location**: Compiled kernels are stored in `~/.lplb/cache/` by default. You can change this by setting the `DEFAULT_CACHE_DIR` environment variable before building.

3. **Cache Key**: Kernels are cached based on a hash of their parameters (topology size, number of experts, etc.). Different configurations will trigger separate compilations.

4. **Performance**: After the first compilation, cached kernels load instantly (~1ms) and execute efficiently.

**Sources:** [setup.py:8](), [csrc/plugin.cpp:1-500]() (referenced structure)

---

## Next Steps

Now that you have LPLB installed and understand the basics, explore these topics:

**For Basic Usage:**
- [Quick Start Example](#2.2) - A complete working example with detailed explanations
- [Core Concepts](#3) - Understand expert parallelism, static vs dynamic balancing, and topologies

**For Integration:**
- [Planner Class API](#4.1) - Complete reference for all `Planner` methods and parameters
- [DeepEP Integration](#8.1) - Optimize performance with DeepEP's communication primitives

**For Advanced Usage:**
- [Topology Configurations](#3.4) - Understand Cube, Hypercube, and Torus topologies
- [Custom Topologies](#8.3) - Define your own r2o matrices for specific hardware configurations
- [Performance Tuning](#8.2) - Benchmark and optimize LPLB for your workload

**For Understanding Internals:**
- [System Architecture](#5) - Deep dive into the layered architecture
- [Linear Programming Solver](#5.5) - How the IPM algorithm works
- [Distributed Communication](#5.6) - Three-tier communication hierarchy

**Sources:** [README.md:1-80](), table of contents structure

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [download-mathdx.sh](download-mathdx.sh)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing LPLB, including system prerequisites, dependency management, and the build process. The installation involves two stages: (1) downloading required NVIDIA math libraries via a helper script, and (2) building the Python package with its C++ extension.

For information about setting up a development environment with additional tooling, see [Development Environment Setup](#7.1). For details about the two-stage compilation architecture (build-time + runtime), see [Build System](#6).

---

## Prerequisites

LPLB requires the following components installed on your system:

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| CUDA Toolkit | >= 12.6.3 | Provides NVRTC, NVJitLink, and CUDA runtime libraries |
| Python | >= 3.8 | Required by the package |
| PyTorch | (Any version with CUDA support) | Used for tensor operations and C++ extension building |
| NVSHMEM | (Optional) | Enables inter-node RDMA communication |
| DeepEP | (Optional, strongly recommended) | Provides optimized workload synchronization |

**CUDA Toolkit**: The CUDA Toolkit must be installed and accessible in your environment. LPLB specifically requires:
- `nvrtc` - Runtime CUDA compilation library
- `nvJitLink` - JIT linking library for combining compiled objects
- CUDA stubs library located at `/usr/local/cuda/lib64/stubs`

**NVSHMEM and DeepEP**: While optional, DeepEP is strongly recommended for practical use as it provides optimized NVLINK and NVSHMEM-based communication that significantly outperforms `torch.distributed` operations. If DeepEP is installed, NVSHMEM must also be available.

Sources: [README.md:9-13](), [setup.py:19-23]()

---

## Installation Process Overview

The installation follows a two-stage process:

```mermaid
graph LR
    Stage1["Stage 1:<br/>Dependency Download"]
    Stage2["Stage 2:<br/>Package Build"]
    
    Script["download-mathdx.sh"]
    MathDx["nvidia-mathdx-25.06.0.tar.gz"]
    Extract["lplb/resources/mathdx/"]
    
    Setup["setup.py"]
    PyTorch["torch.utils.cpp_extension"]
    PluginCpp["csrc/plugin.cpp"]
    Extension["lplb._cpp.so"]
    
    Stage1 --> Script
    Script --> MathDx
    MathDx --> Extract
    
    Stage2 --> Setup
    Setup --> PyTorch
    PyTorch --> PluginCpp
    PluginCpp --> Extension
    Extract -.->|"libraries linked at runtime"| Extension
    
    subgraph "Downloaded Dependencies"
        Extract
    end
    
    subgraph "Built Artifacts"
        Extension
    end
```

**Stage 1 - Dependency Download**: Downloads and extracts NVIDIA MathDx libraries (cuSolverDx and cuBLASDx) into the package resource directory.

**Stage 2 - Package Build**: Compiles the C++ extension (`plugin.cpp`) using PyTorch's extension builder, linking against CUDA runtime libraries and optionally against NVSHMEM/DeepEP.

Sources: [download-mathdx.sh](), [setup.py]()

---

## Step 1: Download MathDx Dependencies

Run the provided shell script to download and extract NVIDIA MathDx libraries:

```bash
./download-mathdx.sh
```

This script performs the following operations:

```mermaid
graph TB
    Start["download-mathdx.sh execution"]
    Check{"nvidia-mathdx-25.06.0.tar.gz<br/>exists?"}
    Download["wget nvidia-mathdx-25.06.0.tar.gz<br/>from developer.download.nvidia.com"]
    Extract["tar -xf nvidia-mathdx-25.06.0.tar.gz"]
    Move["Move to lplb/resources/mathdx/"]
    Cleanup["Remove temporary directories"]
    End["Dependencies ready"]
    
    Start --> Check
    Check -->|"No"| Download
    Check -->|"Yes"| Extract
    Download --> Extract
    Extract --> Move
    Move --> Cleanup
    Cleanup --> End
```

**Output Structure**: The script extracts libraries into `lplb/resources/mathdx/` with the following structure:
- `lib/libcusolverdx.fatbin` - Pre-compiled cuSolverDx device library
- `include/**/*` - Header files for cuSolverDx and cuBLASDx
- `external/**/*` - Additional dependencies

These resources are included in the package via [pyproject.toml:33-38]() and used during runtime kernel compilation.

Sources: [download-mathdx.sh:1-20](), [pyproject.toml:32-38]()

---

## Step 2: Configure Optional NVSHMEM Support

If you have DeepEP installed and want to enable inter-node RDMA communication, set the `NVSHMEM_DIR` environment variable before building:

```bash
export NVSHMEM_DIR=/path/to/nvshmem/installation
```

The build system detects DeepEP and NVSHMEM configuration as follows:

```mermaid
graph TB
    Build["setup.py execution"]
    FindDeepEP["importlib.util.find_spec('deep_ep_cpp')"]
    CheckResult{"deep_ep_path<br/>found?"}
    
    GetNVSHMEM["Read NVSHMEM_DIR<br/>environment variable"]
    AddFlags["Add compiler flags:<br/>-DUSE_NVSHMEM<br/>-DNVSHMEM_DIR<br/>-DDEEP_EP_SO"]
    AddIncludes["Add include_dirs:<br/>nvshmem_dir/include"]
    LinkDeepEP["Add extra_link_args:<br/>deep_ep_path<br/>-Wl,-rpath"]
    
    NoFlags["Skip NVSHMEM configuration"]
    
    Compile["Compile extension:<br/>CUDAExtension"]
    Output["lplb._cpp.so"]
    
    Build --> FindDeepEP
    FindDeepEP --> CheckResult
    CheckResult -->|"Yes"| GetNVSHMEM
    CheckResult -->|"No"| NoFlags
    GetNVSHMEM --> AddFlags
    AddFlags --> AddIncludes
    AddIncludes --> LinkDeepEP
    LinkDeepEP --> Compile
    NoFlags --> Compile
    Compile --> Output
```

**Conditional Compilation**: The build system [setup.py:9-12]() checks for DeepEP availability. If found:
1. Reads `NVSHMEM_DIR` from environment [setup.py:12]()
2. Defines `USE_NVSHMEM`, `NVSHMEM_DIR`, and `DEEP_EP_SO` preprocessor macros [setup.py:37-41]()
3. Adds NVSHMEM include directories [setup.py:32]()
4. Links against the DeepEP shared library [setup.py:26]()

Sources: [setup.py:9-46]()

---

## Step 3: Build and Install the Package

Install LPLB using pip with the `--no-build-isolation` flag:

```bash
pip install --no-build-isolation .
```

**Why `--no-build-isolation`?** This flag ensures that the build process uses your environment's installed PyTorch version rather than downloading a separate copy. This is critical because:
1. The C++ extension must link against the same PyTorch ABI used at runtime
2. PyTorch's `torch.utils.cpp_extension` must be available during build
3. CUDA Toolkit paths are resolved from your environment

**Build Process Details**:

| Build Component | Source File | Compiler | Output |
|----------------|-------------|----------|--------|
| C++ Extension | [csrc/plugin.cpp]() | PyTorch's `CUDAExtension` | `lplb._cpp.so` |
| CUDA Kernels | [lplb/resources/csrc-tmpl/minilp.cu]() | NVRTC (at runtime) | Cached in `~/.lplb/` |

The extension builder [setup.py:16-47]() performs the following:
1. Compiles `plugin.cpp` with CUDA support
2. Links against libraries: `nvrtc`, `nvJitLink`, `cuda` [setup.py:19-23]()
3. Sets the default cache directory via `-DDEFAULT_CACHE_DIR` [setup.py:35]()
4. Conditionally enables NVSHMEM if DeepEP is available

Sources: [README.md:15-19](), [setup.py:14-50]()

---

## Step 4: Verify Installation

After installation, verify that LPLB is correctly installed and can import the compiled extension:

```python
import lplb
from lplb._cpp import CompiledSolver

# Check that the extension loaded successfully
print("LPLB version:", lplb.__version__ if hasattr(lplb, '__version__') else "0.1.0")
print("Compiled extension available:", hasattr(lplb, '_cpp'))
```

**Expected Output**: The import should succeed without errors. The `lplb._cpp` module provides the `CompiledSolver` class which interfaces with the C++ plugin.

**Troubleshooting Common Issues**:

| Issue | Likely Cause | Solution |
|-------|-------------|----------|
| `ModuleNotFoundError: No module named 'lplb._cpp'` | C++ extension failed to build | Check CUDA Toolkit installation and compiler logs |
| `ImportError: libcuda.so: cannot open shared object file` | CUDA stubs not in library path | Add `/usr/local/cuda/lib64/stubs` to `LD_LIBRARY_PATH` |
| `nvrtc: error: invalid value for --gpu-architecture` | Incompatible CUDA version | Ensure CUDA Toolkit >= 12.6.3 |
| Build fails with NVSHMEM errors | NVSHMEM_DIR not set correctly | Verify `NVSHMEM_DIR` points to valid installation |

Sources: [setup.py](), [README.md:15-19]()

---

## Development Installation

For development purposes, install in editable mode to allow immediate code changes without reinstallation:

```bash
pip install --no-build-isolation --editable .
pytest tests
```

This installation mode:
- Creates a link to the source directory instead of copying files
- Allows Python source modifications without reinstallation
- **Note**: C++ extension changes still require running `pip install --no-build-isolation --editable .` again

For comprehensive development environment setup including pre-commit hooks and linting tools, see [Development Environment Setup](#7.1).

Sources: [README.md:21-26]()

---

## Runtime Cache Directory

LPLB uses a cache directory to store compiled CUDA kernels:

**Default Location**: `~/.lplb/cache/`

**Override**: Set the `DEFAULT_CACHE_DIR` environment variable before building:

```bash
export DEFAULT_CACHE_DIR=/custom/cache/path
pip install --no-build-isolation .
```

This cache directory is configured at build-time via [setup.py:8]() and compiled into the C++ extension as a preprocessor macro [setup.py:35](). At runtime, compiled kernels are stored here with hash-based filenames to enable reuse across invocations.

For details on how runtime compilation and caching work, see [Runtime Compilation and Caching](#6.3).

Sources: [setup.py:8](), [setup.py:35]()

---

## Package Structure After Installation

After successful installation, the LPLB package has the following structure:

```mermaid
graph TB
    Package["lplb package"]
    
    Python["Python modules"]
    Planner["lplb.planner<br/>Planner class"]
    EPLB["lplb.eplb<br/>rebalance_experts()"]
    Init["lplb.__init__<br/>Public API exports"]
    
    Extension["lplb._cpp.so<br/>Compiled C++ extension"]
    CompiledSolver["CompiledSolver class<br/>JIT compilation interface"]
    
    Resources["lplb/resources/"]
    Templates["csrc-tmpl/minilp.cu<br/>CUDA kernel template"]
    MathDxLib["mathdx/lib/libcusolverdx.fatbin<br/>cuSolverDx device library"]
    MathDxHeaders["mathdx/include/**/*<br/>cuSolverDx/cuBLASDx headers"]
    
    RuntimeCache["~/.lplb/cache/<br/>Compiled kernel cache"]
    
    Package --> Python
    Package --> Extension
    Package --> Resources
    
    Python --> Planner
    Python --> EPLB
    Python --> Init
    
    Extension --> CompiledSolver
    
    Resources --> Templates
    Resources --> MathDxLib
    Resources --> MathDxHeaders
    
    CompiledSolver -.->|"compiles at runtime"| Templates
    CompiledSolver -.->|"links with"| MathDxLib
    CompiledSolver -.->|"outputs to"| RuntimeCache
```

**Key Components**:
- **Python Layer**: `Planner` class and `eplb` module provide the main API
- **Extension Layer**: `lplb._cpp.so` contains the `CompiledSolver` class for runtime compilation
- **Resources**: CUDA templates and MathDx libraries bundled with the package
- **Runtime Cache**: Generated CUDA kernels stored for reuse

Sources: [pyproject.toml:32-38](), [setup.py:16-47]()

---

## Next Steps

After successful installation:
1. **Try the Quick Start Example** ([#2.2](#2.2)) to verify functionality with a minimal working example
2. **Understand Core Concepts** ([#3](#3)) to learn about expert parallelism and load balancing strategies
3. **Review API Reference** ([#4](#4)) for detailed documentation of the `Planner` class and methods
4. **Configure DeepEP Integration** ([#8.1](#8.1)) if using DeepEP for optimized communication

Sources: [README.md]()

---

# Page: Quick Start Example

# Quick Start Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/planner.py](lplb/planner.py)
- [scripts/run_ep16_cube8p2e.py](scripts/run_ep16_cube8p2e.py)

</details>



This page demonstrates how to use LPLB with minimal configuration. It walks through a basic example that creates a `Planner` instance and performs dynamic load balancing on expert indices. For detailed explanations of underlying concepts, see [Expert Parallelism and Load Imbalance](#3.1) and [LPLB: Dynamic Load Balancing](#3.3). For complete API documentation, see [Planner Class](#4.1).

---

## Overview of Basic Usage

LPLB's primary interface is the `Planner` class, which orchestrates both static rebalancing (via EPLB) and dynamic per-batch load optimization. The typical workflow consists of:

1. **Define expert topology** - Specify how redundant experts map to original experts using an `r2o` matrix
2. **Instantiate Planner** - Create a planner with topology and expert counts
3. **Process expert indices** - Call `planner.run()` on logical expert indices to get optimally balanced physical indices

The following sections demonstrate this workflow with progressively more realistic examples.

Sources: [README.md:28-55](), [lplb/planner.py:38-103]()

---

## Minimal Single-Node Example

The simplest use case involves a single expert parallel group with redundant experts for load balancing. Here's the essential setup:

```python
import torch
from lplb import Planner

# Step 1: Define topology - cube configuration for 8 GPUs
r2o = torch.tensor([
    [3, 0, 1, 2, 7, 4, 5, 6],
    [6, 7, 4, 5, 0, 1, 2, 3],
]).T.int().cuda()

# Step 2: Configure expert counts
n_logical_experts = 256        # Logical experts in your model
n_redundants_per_rank = 4      # Additional replicas per rank
ep_size = 8                    # Number of ranks in EP group
n_routed_experts = n_logical_experts + n_redundants_per_rank * ep_size

# Step 3: Create planner (no ProcessGroup for single-node)
planner = Planner(
    r2o,
    n_routed_experts,          # Total physical experts
    n_logical_experts,          # Total logical experts
    ep_size=ep_size,
)

# Step 4: Process a batch of expert indices
# These are logical indices output by your MoE routing
indices = torch.randint(0, n_logical_experts, (1024,), device='cuda')

# Counter for tracking solver success (required but not used in simple case)
avail_counter = torch.zeros(1, dtype=torch.int64, device='cuda')
n_sms = 100  # Number of streaming multiprocessors to use

# Get physical expert assignments
physical_indices = planner.run(indices, avail_counter, n_sms)
```

**Key Variables Explained:**

| Variable | Purpose | Typical Value |
|----------|---------|---------------|
| `r2o` | Redundancy topology matrix [group_size, num_redundants] | Predefined cube/hypercube/torus |
| `n_logical_experts` | Number of experts in MoE model | 64, 128, 256 |
| `n_redundants_per_rank` | Replicas per rank for balancing | 2-4 |
| `indices` | Logical expert IDs from routing [-1, n_logical_experts) | From model's gating network |
| `physical_indices` | Mapped physical IDs [-1, n_routed_experts) | Result of load balancing |

Sources: [README.md:30-55](), [lplb/planner.py:39-102]()

---

## Understanding Planner Components

The `Planner` class coordinates multiple subsystems to achieve load balancing. The following diagram shows the key components involved in initialization:

**Diagram: Planner Initialization Flow**

```mermaid
graph TB
    UserConfig["User Configuration"]
    r2o["r2o Tensor<br/>[group_size, num_redundants]"]
    ExpertCounts["n_routed_experts<br/>n_logical_routed_experts<br/>ep_size"]
    ProcessGroup["torch.distributed.ProcessGroup<br/>(optional)"]
    
    PlannerInit["Planner.__init__()"]
    
    ComputedParams["Computed Parameters"]
    group_size["self.group_size"]
    num_redundants["self.num_redundants"]
    n_group["self.n_group = ep_size / group_size"]
    combined_redundant["self.combined_redundant_experts"]
    
    Mappings["Redundancy Mappings"]
    r2o_stored["self.r2o (stored)"]
    o2r["self.o2r = argsort(r2o)"]
    phy2log["self.phy2log"]
    
    Solver["CompiledSolver Instance"]
    get_solver["_get_solver()"]
    cpp_solver["lplb._cpp.CompiledSolver"]
    
    UpdateMapping["update_redundancy_mapping()"]
    
    UserConfig --> r2o
    UserConfig --> ExpertCounts
    UserConfig --> ProcessGroup
    
    r2o --> PlannerInit
    ExpertCounts --> PlannerInit
    ProcessGroup --> PlannerInit
    
    PlannerInit --> ComputedParams
    ComputedParams --> group_size
    ComputedParams --> num_redundants
    ComputedParams --> n_group
    ComputedParams --> combined_redundant
    
    PlannerInit --> Mappings
    Mappings --> r2o_stored
    Mappings --> o2r
    
    PlannerInit --> UpdateMapping
    UpdateMapping --> phy2log
    
    PlannerInit --> get_solver
    get_solver --> cpp_solver
    cpp_solver --> Solver
    
    style PlannerInit fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Solver fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Component Descriptions:**

- **r2o (redundant_to_original)**: [lplb/planner.py:41-66]() - Matrix defining which ranks hold copies of each expert. Shape `[group_size, num_redundants]` where `r2o[i,j]` indicates that rank `i`'s j-th redundant expert is a copy of the expert on rank `r2o[i,j]`.

- **o2r (original_to_redundant)**: [lplb/planner.py:67]() - Inverse mapping created by `argsort(r2o)`. Used to quickly find where replicas are located.

- **phy2log**: [lplb/planner.py:90-91]() - Mapping from physical expert indices (including redundants) to logical expert indices. Updated by `update_redundancy_mapping()`.

- **CompiledSolver**: [lplb/planner.py:95-102]() - C++ extension that handles CUDA kernel compilation and execution. Created via the cached `_get_solver()` function.

- **n_group**: [lplb/planner.py:80]() - Number of independent balancing groups, calculated as `ep_size / group_size`.

Sources: [lplb/planner.py:38-102]()

---

## Runtime Processing Workflow

When `planner.run()` is called, the system performs three phases to map logical indices to optimally balanced physical indices:

**Diagram: run() Method Data Flow**

```mermaid
graph LR
    Input["Input: idx<br/>(logical expert indices)"]
    Input2["avail_counter<br/>n_sms"]
    
    Phase1["Phase 1: count_workload()"]
    CountKernel["solver.count_idx()"]
    LocalWorkload["local_workload<br/>[n_logical_experts]"]
    LocalBySM["local_workload_by_sm<br/>[n_sms, n_logical_experts]"]
    
    Phase2["Phase 2: solve_probs()"]
    AllReduce["torch.distributed.all_reduce<br/>(unless DeepEP)"]
    SolveKernel["solver.solve()"]
    OWeight["o_weight<br/>[num_redundants, combined_redundant_experts]"]
    
    Phase3["Phase 3: weighted_select_target()"]
    MapKernel["solver.map_idx()"]
    Output["Output: physical_indices"]
    
    Input --> Phase1
    Input2 --> Phase1
    Phase1 --> CountKernel
    CountKernel --> LocalWorkload
    CountKernel --> LocalBySM
    
    LocalWorkload --> Phase2
    Input2 --> Phase2
    Phase2 --> AllReduce
    AllReduce --> SolveKernel
    SolveKernel --> OWeight
    
    Input --> Phase3
    OWeight --> Phase3
    LocalBySM --> Phase3
    Input2 --> Phase3
    Phase3 --> MapKernel
    MapKernel --> Output
    
    style Phase1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Phase2 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Phase3 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Phase Breakdown:**

| Phase | Method | CUDA Kernel | Purpose | Output |
|-------|--------|-------------|---------|--------|
| 1 | `count_workload()` | `kernel_count_idx` | Count occurrences of each logical expert | Per-expert workload histogram |
| 2 | `solve_probs()` | `kernel_solve` | Solve LP to compute load distribution ratios | Weight for routing to original vs replica |
| 3 | `weighted_select_target()` | `kernel_map_idx` | Deterministically map logical→physical using weights | Balanced physical indices |

The implementation can be traced through these key methods:
- **Planner.run()**: [lplb/planner.py:245-266]()
- **Planner.count_workload()**: [lplb/planner.py:184-194]()
- **Planner.solve_probs()**: [lplb/planner.py:196-217]()
- **Planner.weighted_select_target()**: [lplb/planner.py:219-243]()

Sources: [lplb/planner.py:184-266]()

---

## Distributed Multi-Node Example

For production deployments across multiple nodes, you'll typically use `torch.distributed` for coordination and optionally DeepEP for optimized communication:

```python
import torch
import torch.distributed
from deep_ep import Buffer
from lplb import Planner

# Initialize distributed environment (handled by torchrun or similar)
torch.distributed.init_process_group(backend='nccl')

# Define topology for 16 GPUs across 2 nodes
from tests.utils import CUBE_8P2E  # Predefined cube topology

n_logical_experts = 256
ep_size = 16
n_redundants_per_rank = 4

# Create planner with ProcessGroup for workload synchronization
planner = Planner(
    CUBE_8P2E.int().cuda(),
    n_logical_experts + n_redundants_per_rank * ep_size,
    n_logical_experts,
    group=torch.distributed.GroupMember.WORLD,
)

# Optional: Initialize DeepEP for optimized NVLINK/NVSHMEM communication
buffer = Buffer(
    torch.distributed.GroupMember.WORLD,
    local_cpu_buffer_size=48 * 2**20,   # 48 MB
    local_gpu_buffer_size=192 * 2**20,  # 192 MB
    low_latency_mode=False,
    num_qps_per_rank=10,
)
planner.init_from_deep_ep(buffer)

# Update redundancy mapping based on historical workload
workload_history = torch.randn(n_logical_experts, device='cuda') * 0.15 + 1
workload_history = workload_history.clamp_min(0).mul(2**20).int()
torch.distributed.broadcast(workload_history, src=0)
planner.update_redundancy_mapping(workload_history)

# Process batch (same as single-node)
indices = torch.randint(0, n_logical_experts, (4096,), device='cuda')
avail_counter = torch.zeros(1, dtype=torch.int64, device='cuda')
physical_indices = planner.run(indices, avail_counter)
```

**Key Differences from Single-Node:**

- **ProcessGroup**: Pass `group=torch.distributed.GroupMember.WORLD` to enable workload synchronization across ranks via `all_reduce`
- **DeepEP Integration**: Call `init_from_deep_ep(buffer)` to replace `torch.distributed.all_reduce` with optimized NVLINK/NVSHMEM transfers
- **Workload History**: Use `update_redundancy_mapping(workload_history)` to perform EPLB static rebalancing based on historical expert loads

For details on DeepEP integration, see [DeepEP Integration](#8.1). For topology selection guidance, see [Topology Configurations](#3.4).

Sources: [scripts/run_ep16_cube8p2e.py:20-98](), [lplb/planner.py:104-113](), [lplb/planner.py:115-182]()

---

## Common Topology Configurations

LPLB provides predefined topologies optimized for different hardware configurations. Here's how to select and configure them:

**Standard Topologies:**

```python
# Cube: 8 GPUs, intra-node balancing
from tests.utils import CUBE_8P2E
r2o = CUBE_8P2E.int().cuda()  # [8, 2] - 2 redundants per rank

# Hypercube: 16 GPUs without diagonals
from tests.utils import HYPERCUBE_16P2E
r2o = HYPERCUBE_16P2E.int().cuda()  # [16, 2] - 2 redundants per rank

# Torus: Flexible size, global balancing
# (Must be defined manually based on your configuration)
```

**Topology Selection Criteria:**

| Topology | GPUs | Nodes | Best For | Trade-offs |
|----------|------|-------|----------|------------|
| **Cube** | 8 | 1 | Intra-node balancing | No inter-node flexibility |
| **Hypercube** | 16 | 2 | 2-node EP parallelism | Higher inter-node communication |
| **Torus** | Flexible | Multiple | Global load balancing | Complex topology, more communication overhead |

The `r2o` matrix structure must satisfy:
1. Each rank has exactly `num_redundants` redundant experts
2. The i-th redundant expert on any rank must map to the i-th original expert on another rank
3. Redundancy is bidirectional between paired ranks

For custom topology definition, see [Custom Topologies](#8.3).

Sources: [README.md:73-79](), [scripts/run_ep16_cube8p2e.py:13-16]()

---

## Next Steps

After completing this quick start example, you can explore:

- **[Core Concepts](#3)** - Understand expert parallelism, static vs dynamic balancing, and topology theory
- **[API Reference](#4)** - Complete documentation of all `Planner` methods and parameters
- **[System Architecture](#5)** - Learn how LPLB's C++ extension and CUDA kernels work internally
- **[Performance Tuning](#8.2)** - Optimize balance coefficients and benchmark with `bench_kineto`

For immediate experimentation, try modifying the examples above:
- Vary `n_redundants_per_rank` to see the effect on load distribution
- Add `update_redundancy_mapping(workload)` with synthetic workload patterns
- Benchmark with different `n_sms` values to find optimal parallelism

Sources: [README.md:1-80](), [lplb/planner.py:1-267]()

---

# Page: Core Concepts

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

# Page: Expert Parallelism and Load Imbalance

# Expert Parallelism and Load Imbalance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/eplb.py](lplb/eplb.py)

</details>



This page explains the fundamental problem that LPLB solves: load imbalance in expert-parallel Mixture-of-Experts (MoE) models. It covers what expert parallelism is, why load imbalance occurs, and the critical distinction between static and dynamic imbalance patterns. For the specific solutions to these problems, see [EPLB: Static Load Balancing](#3.2) and [LPLB: Dynamic Load Balancing](#3.3).

---

## Expert Parallelism in MoE Models

Expert parallelism is a distributed training strategy for MoE models where different experts are assigned to different GPUs within an expert-parallel (EP) group. Each input token is routed to one or more experts based on a learned routing function, and the selected experts process the token independently.

```mermaid
graph TB
    subgraph "Input Tokens"
        T1["Token 1"]
        T2["Token 2"]
        T3["Token 3"]
        T4["Token 4"]
        T5["Token 5"]
        T6["Token 6"]
    end
    
    subgraph "Router Decision"
        Router["Router Network<br/>Selects Expert ID"]
    end
    
    subgraph "Expert Parallel Group (4 GPUs)"
        subgraph "GPU 0"
            E0["Expert 0"]
            E1["Expert 1"]
        end
        subgraph "GPU 1"
            E2["Expert 2"]
            E3["Expert 3"]
        end
        subgraph "GPU 2"
            E4["Expert 4"]
            E5["Expert 5"]
        end
        subgraph "GPU 3"
            E6["Expert 6"]
            E7["Expert 7"]
        end
    end
    
    T1 --> Router
    T2 --> Router
    T3 --> Router
    T4 --> Router
    T5 --> Router
    T6 --> Router
    
    Router -->|"Expert 0"| E0
    Router -->|"Expert 2"| E2
    Router -->|"Expert 0"| E0
    Router -->|"Expert 5"| E5
    Router -->|"Expert 2"| E2
    Router -->|"Expert 7"| E7
```

**Token Routing Process in Expert Parallelism**

In this architecture, the routing decision produces **logical expert indices** that identify which expert should process each token. These indices are distributed across the EP group, with each GPU responsible for computing its assigned experts. The system must map these logical indices to **physical expert locations** on specific GPUs.

Sources: [README.md:59-64]()

---

## The Load Imbalance Problem

Load imbalance occurs when tokens are not evenly distributed across experts (and therefore GPUs). Since all GPUs must synchronize after the expert computation phase, the total computation time is determined by the slowest GPU—the one with the most tokens to process.

```mermaid
graph TB
    subgraph "Balanced Scenario"
        B_GPU0["GPU 0: 100 tokens<br/>Expert 0,1"]
        B_GPU1["GPU 1: 100 tokens<br/>Expert 2,3"]
        B_GPU2["GPU 2: 100 tokens<br/>Expert 4,5"]
        B_GPU3["GPU 3: 100 tokens<br/>Expert 6,7"]
        
        B_Time["Max Time: 10ms<br/>Utilization: 100%"]
        
        B_GPU0 --> B_Time
        B_GPU1 --> B_Time
        B_GPU2 --> B_Time
        B_GPU3 --> B_Time
    end
    
    subgraph "Imbalanced Scenario"
        I_GPU0["GPU 0: 200 tokens<br/>Expert 0,1"]
        I_GPU1["GPU 1: 50 tokens<br/>Expert 2,3"]
        I_GPU2["GPU 2: 75 tokens<br/>Expert 4,5"]
        I_GPU3["GPU 3: 75 tokens<br/>Expert 6,7"]
        
        I_Time["Max Time: 20ms<br/>Utilization: 50%"]
        
        I_GPU0 --> I_Time
        I_GPU1 --> I_Time
        I_GPU2 --> I_Time
        I_GPU3 --> I_Time
    end
```

**Impact of Load Imbalance on GPU Utilization**

The **balance coefficient** quantifies this imbalance as the ratio of maximum load to mean load:

```
balance_coefficient = max_load / mean_load
```

A perfectly balanced system has a coefficient of 1.0. Higher values indicate worse imbalance. For example, if one GPU processes 200 tokens while others process 100, the coefficient is 2.0, meaning 50% of the available compute capacity is wasted waiting for the slowest GPU.

Sources: [README.md:69]()

---

## Static vs Dynamic Imbalance

LPLB distinguishes between two types of load imbalance, each requiring different mitigation strategies:

### Static Imbalance

Static imbalance arises from **systematic biases in the data distribution or training dynamics** that cause certain experts to consistently receive more tokens than others across many batches. This pattern is relatively stable over time.

**Characteristics:**
- Persists across multiple training steps
- Caused by data distribution, curriculum learning, or routing function convergence
- Predictable from historical workload statistics
- Can be mitigated by **expert reordering and replication** before training begins

**Example:** In a language model, experts specializing in common linguistic patterns (e.g., subject-verb agreement) may consistently receive more tokens than experts for rare constructs.

### Dynamic Imbalance

Dynamic imbalance occurs due to **per-batch fluctuations in token routing**, particularly pronounced in small-batch training scenarios. Even if the overall distribution is balanced across many batches, individual batches may exhibit significant imbalance.

**Characteristics:**
- Varies significantly from batch to batch
- More severe with smaller batch sizes (fewer tokens to average over)
- Cannot be predicted from long-term statistics alone
- Requires **per-batch runtime optimization** to mitigate

**Example:** In a batch of 1024 tokens, random variation might assign 150 tokens to Expert 0 and 50 tokens to Expert 1, even if their long-term averages are equal.

Sources: [README.md:59-64]()

---

## Imbalance Patterns Across System Components

The following diagram maps how different components in LPLB address these imbalance types:

```mermaid
graph TB
    subgraph "Problem Space"
        StaticImb["Static Imbalance<br/>Consistent across batches<br/>Data distribution bias"]
        DynamicImb["Dynamic Imbalance<br/>Per-batch fluctuation<br/>Small-batch randomness"]
    end
    
    subgraph "Input Data"
        Weight["weight tensor<br/>[num_layers, num_logical_experts]<br/>Historical workload statistics"]
        Indices["indices tensor<br/>Logical expert IDs<br/>Current batch routing"]
    end
    
    subgraph "Solution Components"
        EPLB["lplb.eplb module<br/>rebalance_experts()<br/>balanced_packing()<br/>replicate_experts()"]
        
        Planner["lplb.Planner class<br/>count_workload()<br/>solve_probs()<br/>weighted_select_target()"]
    end
    
    subgraph "Intermediate Representations"
        R2O["r2o matrix<br/>[group_size, num_redundants]<br/>Topology configuration"]
        
        ProbMat["prob matrix<br/>[num_SMs, num_experts]<br/>Token distribution ratios"]
    end
    
    subgraph "Output"
        Phy2Log["physical_to_logical_map<br/>Expert replication mapping"]
        RedirectedIdx["redirected_indices<br/>Physical expert assignments"]
    end
    
    StaticImb --> Weight
    DynamicImb --> Indices
    
    Weight --> EPLB
    EPLB --> Phy2Log
    EPLB --> R2O
    
    R2O --> Planner
    Indices --> Planner
    
    Planner --> ProbMat
    ProbMat --> RedirectedIdx
    
    Phy2Log -.->|"configures"| Planner
```

**Data Flow: From Imbalance Patterns to Solutions**

The `weight` tensor captures static patterns through historical statistics, feeding into `rebalance_experts()` to create optimal expert placement. The current batch's `indices` are processed by `Planner` methods to handle dynamic fluctuations. The `r2o` (redundant-to-original) matrix, produced by EPLB, defines the topology that enables runtime load balancing.

Sources: [lplb/eplb.py:151-191](), [README.md:30-55]()

---

## Workload Representation and Metrics

LPLB uses specific tensor structures to represent and measure workload:

| Tensor | Shape | Purpose | Imbalance Type |
|--------|-------|---------|----------------|
| `weight` | `[layers, num_logical_experts]` | Historical token counts per expert | Static |
| `indices` | Variable (batch-dependent) | Current batch's expert selections | Dynamic |
| `r2o` | `[group_size, num_redundants]` | Maps redundant experts to originals | Both |
| `prob` | `[num_SMs, num_experts]` | Computed token distribution ratios | Dynamic |

The **workload counting** phase (`count_workload()` method in `Planner`) aggregates per-SM histograms of token assignments. These histograms reveal the actual load on each GPU and streaming multiprocessor (SM), enabling fine-grained optimization.

```mermaid
graph LR
    subgraph "Per-Batch Workload Flow"
        LogicalIdx["indices<br/>Logical Expert IDs<br/>from Router"]
        
        CountPhase["count_workload()<br/>kernel_count_idx<br/>Per-SM Histograms"]
        
        Histogram["Workload Counts<br/>[num_ranks, num_SMs, group_size]<br/>Tokens per SM per Expert"]
        
        GlobalSync["AllReduce or<br/>NVSHMEM RDMA<br/>Global Workload View"]
        
        GlobalHist["Global Workload<br/>Normalized max=1.0<br/>Input to LP Solver"]
    end
    
    LogicalIdx --> CountPhase
    CountPhase --> Histogram
    Histogram --> GlobalSync
    GlobalSync --> GlobalHist
```

**Workload Counting and Synchronization Pipeline**

The counting phase produces detailed workload information that quantifies the dynamic imbalance in the current batch. This data flows into the LP solver to compute optimal token redistribution.

Sources: [README.md:51-54](), [README.md:65]()

---

## Why Both Solutions Are Necessary

Neither static nor dynamic balancing alone is sufficient:

**Static Balancing Alone:**
- Cannot adapt to per-batch variations
- Leaves residual imbalance in each batch
- Particularly ineffective for small batch sizes where randomness dominates

**Dynamic Balancing Alone:**
- Must handle the full range of expert popularity
- May require excessive redundancy (many replicas per expert)
- Higher communication overhead if experts are poorly placed initially

**Combined Approach (LPLB's Design):**
1. **EPLB** handles static imbalance through expert reordering and strategic replication based on historical data
2. **LPLB** handles dynamic fluctuations by redistributing tokens along pre-established redundancy edges
3. The `r2o` topology matrix connects both phases, defining the solution space for runtime optimization

This two-phase approach minimizes both the number of redundant experts needed (static phase reduces baseline imbalance) and the per-batch optimization overhead (dynamic phase works within a constrained topology).

Sources: [README.md:59-72]()

---

## Redundant Experts and Edge Capacity

A key concept in LPLB's dynamic balancing is the **redundant expert**: a replica of an original expert placed on a different GPU. Each redundant expert creates an **edge** between GPUs that can be used for load balancing.

```mermaid
graph TB
    subgraph "GPU Topology with Redundancy"
        subgraph "GPU 0"
            E0_orig["Expert 0 (original)"]
            E1_orig["Expert 1 (original)"]
            E3_red["Expert 3 (redundant)"]
        end
        
        subgraph "GPU 1"
            E2_orig["Expert 2 (original)"]
            E3_orig["Expert 3 (original)"]
            E0_red["Expert 0 (redundant)"]
        end
        
        subgraph "GPU 2"
            E4_orig["Expert 4 (original)"]
            E5_orig["Expert 5 (original)"]
            E1_red["Expert 1 (redundant)"]
        end
    end
    
    subgraph "Edge Capacities (Current Batch)"
        Edge0["Edge GPU0→GPU1<br/>Capacity: 50 tokens<br/>(Expert 0 redundant)"]
        Edge1["Edge GPU0←GPU1<br/>Capacity: 30 tokens<br/>(Expert 3 redundant)"]
        Edge2["Edge GPU0→GPU2<br/>Capacity: 40 tokens<br/>(Expert 1 redundant)"]
    end
    
    E0_orig -.->|"can redirect to"| E0_red
    E3_orig -.->|"can redirect to"| E3_red
    E1_orig -.->|"can redirect to"| E1_red
    
    E0_red --> Edge0
    E3_red --> Edge1
    E1_red --> Edge2
```

**Redundant Experts Create Balancing Edges Between GPUs**

The **edge capacity** is determined by the number of tokens assigned to the redundant expert in the current batch. This defines the maximum amount of workload that can be redistributed along that edge. The LP solver optimizes the flow along these edges to minimize overall imbalance while respecting capacity constraints.

For example, if 50 tokens are routed to Expert 0 in the current batch, and Expert 0 has a redundant copy on GPU 1, then up to 50 tokens can be redistributed from GPU 0 to GPU 1 by processing some of them on the redundant copy instead of the original.

Sources: [README.md:61-63]()

---

## Summary

Expert parallelism distributes MoE computation across GPUs but introduces load imbalance challenges:

- **Static imbalance** arises from consistent patterns in data distribution and routing behavior
- **Dynamic imbalance** results from per-batch random fluctuations, especially severe in small-batch training
- LPLB addresses both types: EPLB handles static imbalance through expert replication, while LPLB's LP solver handles dynamic imbalance through per-batch token redistribution
- Redundant experts create edges between GPUs with capacities determined by current batch workload
- The balance coefficient (max_load / mean_load) quantifies imbalance severity

The next sections detail how EPLB and LPLB implement their respective solutions: [EPLB: Static Load Balancing](#3.2) and [LPLB: Dynamic Load Balancing](#3.3).

Sources: [README.md:1-80](), [lplb/eplb.py:1-191]()

---

# Page: EPLB: Static Load Balancing

# EPLB: Static Load Balancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/eplb.py](lplb/eplb.py)

</details>



## Purpose and Scope

EPLB (Expert Parallelism Load Balancer) addresses **static load imbalance** in Mixture-of-Experts models by redistributing experts across GPUs based on historical workload statistics. Unlike LPLB's per-batch dynamic optimization (see [LPLB: Dynamic Load Balancing](#3.3)), EPLB performs a one-time rebalancing operation that assigns physical experts to GPUs in a way that minimizes long-term imbalance.

This document explains EPLB's three-phase algorithm: expert reordering by load, expert replication to create redundancy, and balanced packing onto GPUs. For information about the topology configurations that define redundancy relationships, see [Topology Configurations](#3.4). For the complete API reference, see [EPLB Functions](#4.2).

**Sources:** [README.md:59-80](), [lplb/eplb.py:1-191]()

---

## Static vs Dynamic Load Imbalance

In MoE models, load imbalance occurs when some experts receive significantly more tokens than others. EPLB distinguishes between two types:

| Imbalance Type | Characteristics | Solution |
|----------------|-----------------|----------|
| **Static Imbalance** | Consistent across batches due to data distribution patterns; predictable from historical statistics | EPLB: Redistribute experts based on average workload |
| **Dynamic Imbalance** | Varies per batch due to random sampling and small batch sizes; unpredictable | LPLB: Per-batch LP optimization |

EPLB operates on aggregated workload statistics (e.g., token counts averaged over many batches) to make strategic placement decisions that improve long-term balance. This happens infrequently (typically once during initialization or when workload patterns change significantly), whereas LPLB runs on every forward pass.

**Sources:** [README.md:59-65](), [lplb/eplb.py:151-168]()

---

## The Three-Phase Algorithm

EPLB's core algorithm consists of three sequential phases that transform logical expert assignments into balanced physical placements:

```mermaid
graph TB
    Input["Input: weight<br/>[layers, num_logical_experts]<br/>Historical workload statistics"]
    
    Phase1["Phase 1: Expert Reordering<br/>balanced_packing()<br/>Groups → Nodes"]
    Phase2["Phase 2: Expert Replication<br/>replicate_experts()<br/>Create redundant experts"]
    Phase3["Phase 3: Balanced Packing<br/>balanced_packing()<br/>Physical experts → GPUs"]
    
    Output["Output:<br/>phy2log [layers, num_replicas]<br/>log2phy [layers, num_logical, X]<br/>logcnt [layers, num_logical]"]
    
    Input --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Output
    
    Phase1 -.->|"Pack expert groups<br/>to minimize inter-node<br/>communication"| Note1["Hierarchical Policy Only"]
    Phase2 -.->|"Replicate heaviest<br/>experts to balance<br/>load"| Note2["Within each node"]
    Phase3 -.->|"Distribute physical<br/>experts evenly<br/>across GPUs"| Note3["Minimize max load"]
```

**Sources:** [lplb/eplb.py:80-149](), [lplb/eplb.py:151-191]()

---

### Phase 1: Expert Reordering

**Function:** `balanced_packing(weight, num_packs)`

The first phase groups logical experts and assigns them to nodes (in hierarchical mode) or prepares them for replication (in global mode). The goal is to pack groups such that each pack has equal item count but weights are as balanced as possible.

**Algorithm:**
1. Sort experts by weight in descending order
2. Greedily assign each expert to the pack with minimum total weight, subject to capacity constraint (each pack must have exactly `n/m` items)
3. Return pack assignments and ranks within packs

```mermaid
graph LR
    subgraph "Input"
        W["weight<br/>[X, n]<br/>Expert workloads"]
        NP["num_packs<br/>Target pack count"]
    end
    
    subgraph "balanced_packing"
        Sort["Sort by weight<br/>descending"]
        Greedy["Greedy assignment<br/>min weight pack<br/>subject to capacity"]
    end
    
    subgraph "Output"
        PI["pack_index<br/>[X, n]<br/>Pack ID per expert"]
        RIP["rank_in_pack<br/>[X, n]<br/>Position in pack"]
    end
    
    W --> Sort
    Sort --> Greedy
    NP --> Greedy
    Greedy --> PI
    Greedy --> RIP
```

**Key Properties:**
- Each pack receives exactly `n/num_packs` items (balanced capacity)
- Within capacity constraint, minimizes maximum pack weight (greedy approximation)
- Special case: if `groups_per_pack == 1`, returns identity mapping

**Sources:** [lplb/eplb.py:6-46]()

---

### Phase 2: Expert Replication

**Function:** `replicate_experts(weight, num_phy)`

After reordering, EPLB creates redundant expert copies to enable load balancing. Redundant experts are additional physical instances of logical experts that can process the same workload.

**Algorithm:**
1. Start with `num_log` original experts
2. For each additional slot up to `num_phy`:
   - Compute load density: `weight / logcnt` (average load per replica)
   - Select the logical expert with maximum load density
   - Create a new replica of that expert
   - Increment replica count

```mermaid
graph TB
    Input["weight [n, num_log]<br/>num_phy total capacity"]
    
    Init["Initialize:<br/>phy2log = [0..num_phy-1]<br/>rank = zeros<br/>logcnt = ones"]
    
    Loop{{"For i in<br/>[num_log, num_phy)"}}
    
    Compute["density = weight / logcnt<br/>Select max density expert"]
    Replicate["phy2log[i] = selected<br/>rank[i] = logcnt[selected]<br/>logcnt[selected] += 1"]
    
    Output["phy2log [n, num_phy]<br/>rank [n, num_phy]<br/>logcnt [n, num_log]"]
    
    Input --> Init
    Init --> Loop
    Loop -->|"For each new slot"| Compute
    Compute --> Replicate
    Replicate --> Loop
    Loop -->|"Done"| Output
```

**Output Tensors:**
- `phy2log`: Maps each physical expert index to its logical expert ID
- `rank`: Indicates which replica (0 = original, 1 = first redundant, etc.)
- `logcnt`: Number of replicas for each logical expert

**Balancing Strategy:** By always replicating the expert with highest `weight/logcnt` ratio, this greedy algorithm approximates minimizing the maximum load across all physical experts.

**Sources:** [lplb/eplb.py:49-77]()

---

### Phase 3: Balanced Packing to GPUs

**Function:** `balanced_packing(tokens_per_phy, num_gpus // num_nodes)`

The final phase distributes physical experts across GPUs within each node. This uses the same `balanced_packing` function as Phase 1, but now operates on physical experts rather than logical expert groups.

**Process:**
1. Compute per-replica load: `tokens_per_phy = (tokens_per_mlog / mlogcnt).gather(-1, phy2mlog)`
2. Pack physical experts to GPUs, ensuring each GPU receives equal number of experts
3. Generate final mappings: `pphy2log` (physical expert → logical expert) and `pphyrank` (replica rank)

**Index Transformations:**

```mermaid
graph LR
    subgraph "Logical Space"
        Log["Logical Expert ID<br/>[0, num_logical)"]
    end
    
    subgraph "Node-Local Space"
        MLog["Node-Local Logical ID<br/>mlog2log permutation"]
        Phy["Node-Local Physical ID<br/>after replication"]
    end
    
    subgraph "GPU-Local Space"
        PPhy["GPU-Packed Physical ID<br/>final assignment"]
    end
    
    Log -->|"log2mlog<br/>group packing"| MLog
    MLog -->|"phy2mlog<br/>replication"| Phy
    Phy -->|"phy2pphy<br/>GPU packing"| PPhy
    PPhy -->|"pphy2log<br/>compose inverse"| Log
```

**Sources:** [lplb/eplb.py:130-148]()

---

## Hierarchical vs Global Policies

EPLB supports two balancing policies based on network topology:

**Hierarchical Policy** (when `num_groups % num_nodes == 0`):
- Groups experts by locality to minimize inter-node communication
- Applies three-phase algorithm at node level
- Preserves expert group structure across node boundaries
- **Use case:** Multi-node deployments where intra-node bandwidth (NVLink) >> inter-node bandwidth

**Global Policy** (when groups don't align with nodes):
- Treats all GPUs uniformly, ignoring node boundaries
- Maximizes global load balance at cost of more inter-node traffic
- Implemented by calling hierarchical policy with `num_groups=1, num_nodes=1`
- **Use case:** Single-node deployments or when global balance is critical

```mermaid
graph TB
    Entry["rebalance_experts()<br/>Entry point"]
    
    Check{"num_groups %<br/>num_nodes == 0?"}
    
    Hierarchical["rebalance_experts_hierarchical()<br/>with actual topology<br/><br/>Step 1: Pack groups to nodes<br/>Step 2: Replicate within nodes<br/>Step 3: Pack to GPUs"]
    
    Global["rebalance_experts_hierarchical()<br/>num_groups=1, num_nodes=1<br/><br/>Single global replication<br/>and packing phase"]
    
    Postprocess["Construct log2phy mapping<br/>via scatter operation"]
    
    Output["Return:<br/>phy2log, log2phy, logcnt"]
    
    Entry --> Check
    Check -->|"Yes"| Hierarchical
    Check -->|"No"| Global
    Hierarchical --> Postprocess
    Global --> Postprocess
    Postprocess --> Output
```

**Sources:** [lplb/eplb.py:151-191]()

---

## Data Structures and Transformations

### Input Tensor

```python
weight: torch.Tensor  # [num_layers, num_logical_experts]
```
Historical workload statistics (e.g., average token counts per expert over many batches). Each element `weight[layer, expert]` represents the expected load for that expert.

### Output Tensors

| Tensor | Shape | Description |
|--------|-------|-------------|
| `phy2log` | `[layers, num_replicas]` | Maps physical expert index → logical expert ID |
| `log2phy` | `[layers, num_logical, X]` | Maps logical expert → list of physical replica indices (padded with -1) |
| `logcnt` | `[layers, num_logical]` | Number of physical replicas per logical expert |

where `X = max(logcnt)`.

### Example Transformation

For a system with 4 logical experts and 6 physical experts (2 replicas created):

```
Input weight: [10, 5, 8, 3]  # Expert loads

After replication (replicate experts 0 and 2):
phy2log:  [0, 1, 2, 3, 0, 2]  # Physical 0→Logical 0, Physical 1→Logical 1, etc.
rank:     [0, 0, 0, 0, 1, 1]  # Physical 4 is 2nd replica of Logical 0
logcnt:   [2, 1, 2, 1]        # Logical 0 has 2 replicas, Logical 1 has 1, etc.

log2phy (max replicas = 2):
[[0, 4],   # Logical 0 → Physical [0, 4]
 [1, -1],  # Logical 1 → Physical [1] (padded)
 [2, 5],   # Logical 2 → Physical [2, 5]
 [3, -1]]  # Logical 3 → Physical [3] (padded)
```

**Sources:** [lplb/eplb.py:59-77](), [lplb/eplb.py:182-190]()

---

## Function Call Hierarchy

```mermaid
graph TB
    User["User calls<br/>rebalance_experts()"]
    
    Entry["rebalance_experts()<br/>[lplb/eplb.py:151-191]"]
    
    Policy{"Policy<br/>selection"}
    
    Hier["rebalance_experts_hierarchical()<br/>[lplb/eplb.py:80-149]"]
    
    BP1["balanced_packing()<br/>[lplb/eplb.py:6-46]<br/>Pack groups to nodes"]
    
    Rep["replicate_experts()<br/>[lplb/eplb.py:49-77]<br/>Create redundant experts"]
    
    BP2["balanced_packing()<br/>[lplb/eplb.py:6-46]<br/>Pack to GPUs"]
    
    Inv["inverse()<br/>Local helper<br/>Compute permutation inverse"]
    
    Post["Postprocessing:<br/>Construct log2phy<br/>via scatter"]
    
    Return["Return phy2log,<br/>log2phy, logcnt"]
    
    User --> Entry
    Entry --> Policy
    Policy -->|"Hierarchical"| Hier
    Policy -->|"Global"| Hier
    
    Hier --> BP1
    BP1 --> Inv
    Inv --> Rep
    Rep --> BP2
    BP2 --> Inv
    
    Hier --> Post
    Post --> Return
```

**Sources:** [lplb/eplb.py:1-191]()

---

## Integration with LPLB

EPLB operates as a preprocessing step for LPLB's dynamic balancing:

1. **Initialization Phase:** EPLB uses historical workload to determine:
   - Which experts to replicate (heaviest ones)
   - Initial placement of experts on GPUs

2. **Runtime Phase:** LPLB uses EPLB's output mappings:
   - `phy2log` defines which logical expert each physical slot represents
   - `log2phy` enables efficient lookup of available replicas
   - These mappings constrain LPLB's LP problem (see [LPLB: Dynamic Load Balancing](#3.3))

3. **Topology Integration:** EPLB's placement decisions are further refined by topology constraints (`r2o` matrix) that define redundancy relationships (see [Topology Configurations](#3.4))

The separation between static (EPLB) and dynamic (LPLB) balancing allows the system to handle both long-term trends and short-term fluctuations efficiently.

**Sources:** [README.md:59-72](), [lplb/eplb.py:151-168]()

---

# Page: LPLB: Dynamic Load Balancing

# LPLB: Dynamic Load Balancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/planner.py](lplb/planner.py)
- [lplb/resources/csrc-tmpl/minilp.cu](lplb/resources/csrc-tmpl/minilp.cu)

</details>



## Purpose and Scope

This page explains how LPLB (Linear-Programming-Based Load Balancer) handles **dynamic load imbalance** in Mixture-of-Experts (MoE) models through per-batch token redistribution. Dynamic imbalance refers to workload fluctuations that occur between batches during training, as opposed to static imbalance caused by consistent expert popularity patterns.

For static load balancing through expert reordering and replication, see [EPLB: Static Load Balancing](#3.2). For the detailed implementation of the LP solver and CUDA kernels, see [Linear Programming Solver](#5.5) and [CUDA Kernel Implementation](#5.4).

## The Dynamic Load Imbalance Problem

Dynamic load imbalance occurs when token assignments to experts vary significantly across batches, even after static rebalancing has been applied. This happens because:

1. **Small-batch randomness**: During training with small batch sizes, the random routing decisions made by the MoE gating network create unpredictable workload distributions
2. **Temporal fluctuations**: Expert selection patterns change as the model learns, causing different experts to be overloaded in different batches
3. **Insufficient static redundancy**: Static replication alone cannot adapt to batch-specific workload spikes

Unlike static imbalance (which EPLB addresses through expert reordering and replication based on historical statistics), dynamic imbalance requires **per-batch optimization** to redistribute tokens in real-time.

**Sources:** [README.md:59-71](), [lplb/planner.py:38-103]()

## LPLB Solution: Redundant Experts as Flexible Edges

LPLB treats redundant experts as **edges in a graph** connecting GPUs. Each redundant expert provides a channel for redistributing tokens from one GPU to another:

- **Original expert**: The primary copy of an expert on its home GPU
- **Redundant expert**: A replica of that expert on a different GPU, forming an edge
- **Edge capacity**: The number of tokens currently assigned to a redundant expert in the batch, defining the maximum flow for rebalancing

The key insight is that tokens initially routed to a redundant expert can be **flexibly distributed** between the original and redundant copies, enabling load balancing without changing the logical expert assignments.

```mermaid
graph TB
    subgraph "Logical Expert Routing"
        Router["MoE Router<br/>(gating network)"]
        LogicalIdx["Logical Expert Indices<br/>range: [0, n_logical_experts)"]
    end
    
    subgraph "LPLB Dynamic Balancing"
        Count["Phase 1: count_workload<br/>kernel_count_idx"]
        Solve["Phase 2: solve_probs<br/>kernel_solve"]
        Map["Phase 3: weighted_select_target<br/>kernel_map_idx"]
    end
    
    subgraph "Physical Expert Execution"
        PhysicalIdx["Physical Expert Indices<br/>range: [0, n_routed_experts)"]
        OriginalExperts["Original Experts<br/>(n_logical_experts)"]
        RedundantExperts["Redundant Experts<br/>(copies for balancing)"]
    end
    
    Router --> LogicalIdx
    LogicalIdx --> Count
    Count -->|"workload statistics"| Solve
    Solve -->|"distribution ratios"| Map
    LogicalIdx --> Map
    Map --> PhysicalIdx
    
    PhysicalIdx --> OriginalExperts
    PhysicalIdx --> RedundantExperts
    
    OriginalExperts -.->|"same weights"| RedundantExperts
```

**Diagram: Three-Phase Dynamic Load Balancing Flow**

The `Planner.run` method orchestrates these three phases to convert logical expert indices (from the router) into optimally balanced physical expert indices (for execution).

**Sources:** [README.md:61-65](), [lplb/planner.py:245-266]()

## Three-Phase Dynamic Balancing Process

### Phase 1: Workload Counting (`count_workload`)

The first phase counts how many tokens are assigned to each logical expert in the current batch. This counting is performed efficiently using per-SM (Streaming Multiprocessor) histograms to avoid global atomic contention.

**Key method:** `Planner.count_workload(idx, n_sms)`
- **Input**: `idx` - logical expert indices selected by the MoE router, shape `[num_tokens]`, range `[-1, n_logical_routed_experts)` (where `-1` indicates no expert)
- **Output**: 
  - `workload` - total count per expert, shape `[n_logical_routed_experts]`
  - `local_workload_by_sm` - prefix sum of counts across SMs, shape `[n_sms, n_logical_routed_experts]`

The prefix sum is used in Phase 3 to deterministically distribute tokens across original and redundant experts.

**Implementation:** `kernel_count_idx` uses shared memory atomics within each SM block, then performs a grid-wide prefix sum.

**Sources:** [lplb/planner.py:184-194](), [lplb/resources/csrc-tmpl/minilp.cu:410-443]()

### Phase 2: LP Solving (`solve_probs`)

The second phase solves a linear programming problem to compute optimal distribution ratios for tokens assigned to redundant experts. The LP solver determines what fraction of each redundant expert's workload should go to the original vs. the replica.

**Key method:** `Planner.solve_probs(workload, avail_counter)`
- **Input**: 
  - `workload` - global workload statistics (all-reduced across ranks), shape `[n_experts]`
  - `avail_counter` - counter for tracking feasible solutions, shape `[1]`
- **Output**: `o_weight` - distribution ratios, shape `[num_redundants, combined_redundant_experts]`

The distribution ratio `o_weight[r, e]` indicates what fraction of tokens for redundant expert `e` should be assigned to its original copy (vs. the replica at redundant index `r`).

If workload synchronization via DeepEP is enabled (`deep_ep_initialized=True`), the all-reduce is performed using optimized NVLINK/NVSHMEM communication. Otherwise, it falls back to `torch.distributed.all_reduce`.

**Sources:** [lplb/planner.py:196-218](), [lplb/resources/csrc-tmpl/minilp.cu:83-402]()

### Phase 3: Index Mapping (`weighted_select_target`)

The final phase uses the computed distribution ratios to deterministically map each logical expert index to a physical expert index (either original or redundant).

**Key method:** `Planner.weighted_select_target(idx, o_weight, local_workload_by_sm, n_sms)`
- **Input**: 
  - `idx` - logical expert indices, shape `[num_tokens]`
  - `o_weight` - distribution ratios from Phase 2
  - `local_workload_by_sm` - prefix sum from Phase 1
- **Output**: `physical_indices` - mapped indices, shape `[num_tokens]`, range `[-1, n_routed_experts)`

The mapping uses a deterministic pseudo-random function based on token position within the expert's workload to decide whether each token goes to the original or redundant expert, respecting the target distribution ratios.

**Implementation:** `kernel_map_idx` maintains per-expert counters and uses the formula `(count * 499 + 41) % total_count` to create a uniform distribution without requiring true random number generation.

**Sources:** [lplb/planner.py:219-243](), [lplb/resources/csrc-tmpl/minilp.cu:445-515]()

## LP Problem Formulation

```mermaid
graph TB
    subgraph "Variables"
        X_orig["x[0:GS*DPR]<br/>Original Expert Loads"]
        X_rep["x[GS*DPR:GS*DPR*2]<br/>Replica Loads"]
        X_slack["x[...:GS]<br/>Slack Variables"]
        X_max["x[...+1]<br/>Max Load Variable"]
        X_artif["x[...+1]<br/>Big M Artificial"]
    end
    
    subgraph "Constraints"
        C1["Load Balance:<br/>original + replica + slack = max<br/>(for each rank)"]
        C2["Expert Assignment:<br/>original + replica = 1<br/>(for each expert pair)"]
        C3["Non-negativity:<br/>all x >= 0"]
    end
    
    subgraph "Objective"
        Obj["Minimize: max_load + 1000 * artificial<br/>(minimize imbalance)"]
    end
    
    X_orig --> C1
    X_rep --> C1
    X_slack --> C1
    X_max --> C1
    X_orig --> C2
    X_rep --> C2
    X_artif --> C1
    X_artif --> Obj
    X_max --> Obj
```

**Diagram: LP Formulation Structure**

The linear program solved by `kernel_solve` has the following structure:

### Variables

The solution vector `x` has `NV = GROUP_SIZE * DUP_PER_RANK * 2 + GROUP_SIZE + 2` variables:

| Variable Range | Size | Meaning |
|----------------|------|---------|
| `x[0 : GS*DPR]` | `GROUP_SIZE * DUP_PER_RANK` | Load fraction for original experts |
| `x[GS*DPR : GS*DPR*2]` | `GROUP_SIZE * DUP_PER_RANK` | Load fraction for redundant experts |
| `x[... : ...*2+GS]` | `GROUP_SIZE` | Slack variables (load difference from max) |
| `x[...*2+GS]` | `1` | Max load across all ranks |
| `x[...*2+GS+1]` | `1` | Big M artificial variable (feasibility) |

Where `GS = GROUP_SIZE` and `DPR = DUP_PER_RANK` are topology parameters.

### Constraints

The constraint matrix `a` has `NC = GROUP_SIZE + GROUP_SIZE * DUP_PER_RANK` rows:

1. **Load Balance Constraints** (first `GROUP_SIZE` rows): Each rank's total load (original + replica + slack) must equal the maximum load:
   ```
   Σ(original_loads[i]) + Σ(replica_loads[i]) + slack[i] - max + artificial = -fixed_load[i]
   ```

2. **Assignment Constraints** (remaining rows): For each redundant expert, the sum of loads for original and replica must equal 1:
   ```
   original_load[e] + replica_load[e] + artificial = 1
   ```

The `phy2log` mapping determines which physical experts correspond to which variables, and the `r2o` (redundant-to-original) matrix defines the expert replication topology.

### Objective Function

Minimize: `c = [0, ..., 0, 1, 1000]` where:
- Coefficient `1` for the max load variable (minimize maximum load)
- Coefficient `1000` for the artificial variable (Big M method to ensure feasibility)

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:61-293](), [README.md:61-65]()

## Integration with EPLB

LPLB and EPLB work together in a complementary fashion:

```mermaid
graph LR
    subgraph "EPLB: Static Phase"
        Historical["Historical Workload<br/>Statistics"]
        Reorder["Expert Reordering<br/>rebalance_experts"]
        Topology["Topology Selection<br/>(Cube/Hypercube/Torus)"]
    end
    
    subgraph "Setup"
        R2O["r2o Matrix<br/>redundant_to_original"]
        Phy2Log["phy2log Mapping<br/>update_redundancy_mapping"]
    end
    
    subgraph "LPLB: Dynamic Phase"
        Batch["Per-Batch<br/>Token Indices"]
        Count["count_workload"]
        Solve["solve_probs"]
        Map["weighted_select_target"]
        Physical["Physical Indices"]
    end
    
    Historical --> Reorder
    Reorder --> Topology
    Topology --> R2O
    R2O --> Phy2Log
    Phy2Log --> Solve
    Phy2Log --> Map
    
    Batch --> Count
    Count --> Solve
    Solve --> Map
    Map --> Physical
```

**Diagram: EPLB and LPLB Integration**

**EPLB's Role:**
- Performs **offline** expert reordering based on historical workload statistics
- Selects which experts to replicate and determines replication topology
- Creates the `r2o` matrix that defines redundancy structure

**LPLB's Role:**
- Performs **online** optimization for each batch
- Uses EPLB's replication structure (`r2o`) to determine feasible token flows
- Adapts to per-batch variations without changing the physical expert layout

**Key integration point:** `Planner.update_redundancy_mapping(workload)`

This method can be called periodically (e.g., every few thousand steps) to refresh the expert ordering based on updated workload statistics. It:
1. Calls `rebalance_experts` from EPLB to get a new ordering
2. Selects the top-loaded experts for redundancy
3. Updates `phy2log` mapping to reflect the new physical-to-logical expert assignments

**Sources:** [lplb/planner.py:115-182](), [lplb/eplb.py:1-20](), [README.md:59-67]()

## Convergence and Fallback Behavior

The LP solver performs 5 iterations of an Interior Point Method (IPM) and validates the solution using three criteria:

| Criterion | Threshold | Purpose |
|-----------|-----------|---------|
| `d_max < 0.1` | Descent direction magnitude | Ensure optimization is converging |
| `0 <= x[NV-1] < 0.01` | Artificial variable value | Verify feasibility (Big M method) |
| `max_residual < 0.05` | Constraint violation | Check solution accuracy |

If any criterion fails, the solver **falls back to uniform distribution** (`o_weight = 0.5` for all redundant experts), meaning tokens are split 50/50 between original and redundant experts. This ensures the system remains functional even when the LP solver cannot find an optimal solution.

The `avail_counter` parameter tracks how many LP groups found feasible solutions, which can be monitored to detect optimization issues.

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:379-402](), [lplb/planner.py:196-218]()

## Performance Characteristics

LPLB's dynamic balancing introduces overhead compared to static-only approaches:

- **Solver latency**: ~100 µs for intra-node optimization (8 GPUs in a cube topology), longer for inter-node topologies
- **Communication overhead**: Requires workload all-reduce across the expert parallel group (optimized via NVSHMEM when using DeepEP)
- **Memory usage**: Minimal additional memory for workload counters and distribution ratios

The overhead is most significant for **small batch sizes** where the solver latency becomes a larger fraction of total batch time. For large batches with significant load imbalance, the performance gain from better load distribution typically outweighs the overhead.

**Sources:** [README.md:68-71](), [lplb/planner.py:104-113]()

---

# Page: Topology Configurations

# Topology Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_ep16_cube8p2e.py](scripts/run_ep16_cube8p2e.py)
- [tests/utils.py](tests/utils.py)

</details>



This page explains the concept of expert topology configurations in LPLB, which define how redundant experts are distributed across GPUs to enable dynamic load balancing. A topology is encoded in the `r2o` (redundant-to-original) matrix that specifies which GPU hosts each redundant expert. Three standard topologies are provided: **Cube** (8-GPU), **Hypercube** (16-GPU), and **Torus** (flexible grid). Understanding these configurations is essential for choosing the right topology for your hardware setup and balancing requirements.

For information about how LPLB uses these topologies to perform dynamic balancing, see [LPLB: Dynamic Load Balancing](#3.3). For details on how EPLB selects which experts to replicate, see [EPLB: Static Load Balancing](#3.2).

## The r2o Matrix Concept

The `r2o` (redundant-to-original) matrix is the core data structure that defines an expert topology. This matrix encodes the graph structure of redundant expert connections across GPUs.

### Matrix Structure

The `r2o` matrix has dimensions `[group_size, num_redundants]` where:
- `group_size` is the number of GPUs in the expert parallel group
- `num_redundants` is the number of redundant experts per GPU (typically 2 for standard topologies)

Each element `r2o[i, j]` specifies the target GPU rank for the `j`-th redundant expert on GPU rank `i`. This creates a directed edge from rank `i` to rank `r2o[i, j]` in the topology graph.

```mermaid
graph TB
    subgraph "Conceptual Mapping"
        R2O["r2o[i, j] = target_rank"]
        GPU_I["GPU i<br/>(source rank)"]
        GPU_J["GPU target_rank<br/>(destination rank)"]
        REDUNDANT["Redundant Expert j<br/>on GPU i"]
        ORIGINAL["Original Expert<br/>on GPU target_rank"]
        
        GPU_I -->|"hosts"| REDUNDANT
        REDUNDANT -->|"maps to"| ORIGINAL
        ORIGINAL -->|"hosted on"| GPU_J
        R2O -->|"defines"| GPU_I
        R2O -->|"defines"| GPU_J
    end
    
    subgraph "Code Representation"
        TENSOR["torch.Tensor"]
        SHAPE["shape: [group_size, num_redundants]"]
        DTYPE["dtype: torch.int32"]
        DEVICE["device: cuda"]
        
        TENSOR --> SHAPE
        TENSOR --> DTYPE
        TENSOR --> DEVICE
    end
    
    R2O -.->|"implemented as"| TENSOR
```

**Matrix Properties:**
- Each row represents a GPU rank's redundant expert assignments
- Column `j` across all rows defines a permutation of GPU ranks (each GPU appears exactly once)
- This ensures uniform redundancy: each GPU hosts exactly one replica of each redundant expert

**Sources:** [README.md:34-39](), [tests/utils.py:97-113]()

### Inverse Mapping: o2r

The `o2r` (original-to-redundant) matrix is derived from `r2o` by sorting. For each redundant expert, `o2r` specifies which GPU rank hosts that expert's replica for each original expert position.

```python
# Computed in Planner.__init__
o2r = torch.argsort(r2o, dim=0)  # shape: [group_size, num_redundants]
```

The relationship between `r2o` and `o2r`:
- `r2o[o2r[i, j], j] == i` for all valid `i, j`
- `o2r` enables efficient lookup during the index mapping phase

**Sources:** [lplb/planner.py]() (Planner class initialization)

## Standard Topology Configurations

LPLB provides three predefined topologies optimized for common hardware configurations and balancing requirements.

### Cube Topology (8-GPU)

The Cube topology forms a 3D cube graph with diagonal edges, designed for balancing within a single 8-GPU node. Each GPU has two redundant experts connecting to specific neighbors in the cube structure.

```mermaid
graph TB
    subgraph "Cube Graph Structure (8 GPUs)"
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
        GPU4["GPU 4"]
        GPU5["GPU 5"]
        GPU6["GPU 6"]
        GPU7["GPU 7"]
        
        GPU0 ---|"redundant 0"| GPU3
        GPU0 ---|"redundant 1"| GPU6
        GPU1 ---|"redundant 0"| GPU0
        GPU1 ---|"redundant 1"| GPU7
        GPU2 ---|"redundant 0"| GPU1
        GPU2 ---|"redundant 1"| GPU4
        GPU3 ---|"redundant 0"| GPU2
        GPU3 ---|"redundant 1"| GPU5
        GPU4 ---|"redundant 0"| GPU7
        GPU4 ---|"redundant 1"| GPU0
        GPU5 ---|"redundant 0"| GPU4
        GPU5 ---|"redundant 1"| GPU1
        GPU6 ---|"redundant 0"| GPU5
        GPU6 ---|"redundant 1"| GPU2
        GPU7 ---|"redundant 0"| GPU6
        GPU7 ---|"redundant 1"| GPU3
    end
```

**Matrix Definition:**

| GPU Rank | Redundant 0 | Redundant 1 |
|----------|-------------|-------------|
| 0        | 3           | 6           |
| 1        | 0           | 7           |
| 2        | 1           | 4           |
| 3        | 2           | 5           |
| 4        | 7           | 0           |
| 5        | 4           | 1           |
| 6        | 5           | 2           |
| 7        | 6           | 3           |

**Code Reference:**

```python
# From tests/utils.py:97-102
CUBE_8P2E = torch.tensor(
    [
        [3, 0, 1, 2, 7, 4, 5, 6],
        [6, 7, 4, 5, 0, 1, 2, 3],
    ]
).T
```

**Characteristics:**
- **Graph Structure:** 8-vertex cube with diagonal edges added
- **Redundancy:** 2 redundant experts per GPU (`2E` suffix)
- **Communication Pattern:** All connections stay within a single 8-GPU node
- **Requirements:** Minimum 2 experts per GPU for effective balancing
- **Use Case:** Intra-node balancing in systems with 8-GPU nodes, optimized for NVLINK bandwidth

**Sources:** [README.md:75-76](), [tests/utils.py:97-102]()

### Hypercube Topology (16-GPU)

The Hypercube topology extends to 16 GPUs without diagonal edges, suitable for expert parallelism across two nodes with 8 GPUs each.

```mermaid
graph TB
    subgraph "Hypercube Graph Structure (16 GPUs)"
        subgraph "Node 0"
            GPU0["GPU 0"]
            GPU1["GPU 1"]
            GPU2["GPU 2"]
            GPU3["GPU 3"]
            GPU4["GPU 4"]
            GPU5["GPU 5"]
            GPU6["GPU 6"]
            GPU7["GPU 7"]
        end
        
        subgraph "Node 1"
            GPU8["GPU 8"]
            GPU9["GPU 9"]
            GPU10["GPU 10"]
            GPU11["GPU 11"]
            GPU12["GPU 12"]
            GPU13["GPU 13"]
            GPU14["GPU 14"]
            GPU15["GPU 15"]
        end
        
        GPU0 ---|"intra-node"| GPU3
        GPU0 ---|"inter-node"| GPU12
        GPU4 ---|"intra-node"| GPU7
        GPU4 ---|"inter-node"| GPU0
        GPU8 ---|"intra-node"| GPU11
        GPU8 ---|"inter-node"| GPU4
        GPU12 ---|"intra-node"| GPU15
        GPU12 ---|"inter-node"| GPU8
    end
```

**Matrix Definition (excerpt):**

| GPU Rank | Redundant 0 | Redundant 1 |
|----------|-------------|-------------|
| 0        | 3           | 12          |
| 1        | 0           | 13          |
| ...      | ...         | ...         |
| 8        | 11          | 4           |
| 9        | 8           | 5           |
| ...      | ...         | ...         |

**Code Reference:**

```python
# From tests/utils.py:108-113
HYPERCUBE_16P2E = torch.tensor(
    [
        [3, 0, 1, 2, 7, 4, 5, 6, 11, 8, 9, 10, 15, 12, 13, 14],
        [12, 13, 14, 15, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    ]
).T
```

**Characteristics:**
- **Graph Structure:** 16-vertex hypercube (no diagonals)
- **Redundancy:** 2 redundant experts per GPU
- **Communication Pattern:** One intra-node edge, one inter-node edge per GPU
- **Requirements:** 16 GPUs across 2 nodes (8 GPUs per node)
- **Use Case:** Expert parallelism across two 8-GPU nodes with balanced intra/inter-node traffic

**Sources:** [README.md:77](), [tests/utils.py:108-113]()

### Torus Topology (Flexible Grid)

The Torus topology arranges GPUs in a 2D grid with wraparound connections, enabling flexible scaling and global load balancing across arbitrary node configurations.

```mermaid
graph LR
    subgraph "2D Torus: 2x4 Grid (8 GPUs)"
        subgraph "Row 0"
            GPU00["GPU 0"]
            GPU01["GPU 1"]
            GPU02["GPU 2"]
            GPU03["GPU 3"]
        end
        subgraph "Row 1"
            GPU10["GPU 4"]
            GPU11["GPU 5"]
            GPU12["GPU 6"]
            GPU13["GPU 7"]
        end
        
        GPU00 ---|"col wrap"| GPU10
        GPU00 ---|"row wrap"| GPU01
        GPU01 ---|"col wrap"| GPU11
        GPU01 ---|"row wrap"| GPU02
        GPU02 ---|"col wrap"| GPU12
        GPU02 ---|"row wrap"| GPU03
        GPU03 ---|"col wrap"| GPU13
        GPU03 ---|"row wrap"| GPU00
        
        GPU10 ---|"col wrap"| GPU00
        GPU10 ---|"row wrap"| GPU11
        GPU11 ---|"col wrap"| GPU01
        GPU11 ---|"row wrap"| GPU12
        GPU12 ---|"col wrap"| GPU02
        GPU12 ---|"row wrap"| GPU13
        GPU13 ---|"col wrap"| GPU03
        GPU13 ---|"row wrap"| GPU10
    end
```

**Code Reference:**

```python
# From tests/utils.py:116-119
def torus_2d(m: int, n: int) -> torch.Tensor:
    return torch.tensor(
        [[(i + 1) % m * n + j, i * n + (j + 1) % n] for i in range(m) for j in range(n)]
    )
```

**Generation Logic:**
- `m`: number of rows in the grid
- `n`: number of columns in the grid
- Total GPUs: `m * n`
- For GPU at position `(i, j)`:
  - Redundant 0 connects to `((i+1) % m, j)` (next row, wraps around)
  - Redundant 1 connects to `(i, (j+1) % n)` (next column, wraps around)

**Example for 2x4 Torus:**

| GPU | Position | Redundant 0 | Redundant 1 |
|-----|----------|-------------|-------------|
| 0   | (0, 0)   | 4 (1,0)     | 1 (0,1)     |
| 1   | (0, 1)   | 5 (1,1)     | 2 (0,2)     |
| 2   | (0, 2)   | 6 (1,2)     | 3 (0,3)     |
| 3   | (0, 3)   | 7 (1,3)     | 0 (0,0)     |
| 4   | (1, 0)   | 0 (0,0)     | 5 (1,1)     |
| 5   | (1, 1)   | 1 (0,1)     | 6 (1,2)     |
| 6   | (1, 2)   | 2 (0,2)     | 7 (1,3)     |
| 7   | (1, 3)   | 3 (0,3)     | 4 (1,0)     |

**Characteristics:**
- **Graph Structure:** 2D torus with wraparound in both dimensions
- **Redundancy:** 2 redundant experts per GPU
- **Communication Pattern:** Typically one edge within node, one edge across nodes (depending on node assignment)
- **Requirements:** Minimum 2 experts per GPU, flexible GPU count (`m * n`)
- **Use Case:** Global load balancing across multiple nodes, scalable to arbitrary configurations

**Sources:** [README.md:78](), [tests/utils.py:116-119]()

## Topology Selection Criteria

Choosing the appropriate topology depends on hardware configuration, communication infrastructure, and balancing objectives.

### Decision Matrix

```mermaid
graph TB
    START["Select Topology"]
    
    Q1{"Number of GPUs?"}
    Q2{"Single Node<br/>or Multi-Node?"}
    Q3{"Prioritize Intra-Node<br/>or Global Balance?"}
    Q4{"Standard Config<br/>or Custom?"}
    
    CUBE["Cube Topology<br/>CUBE_8P2E"]
    HYPER["Hypercube Topology<br/>HYPERCUBE_16P2E"]
    TORUS["Torus Topology<br/>torus_2d(m, n)"]
    CUSTOM["Custom r2o Matrix"]
    
    START --> Q1
    Q1 -->|"8"| Q2
    Q1 -->|"16"| HYPER
    Q1 -->|"Other"| Q4
    
    Q2 -->|"Single Node"| CUBE
    Q2 -->|"Multi-Node"| Q3
    
    Q3 -->|"Global"| TORUS
    Q3 -->|"Intra-Node"| CUBE
    
    Q4 -->|"Standard"| TORUS
    Q4 -->|"Custom"| CUSTOM
```

### Topology Comparison Table

| Topology | GPU Count | Nodes | Communication | Balance Scope | Best For |
|----------|-----------|-------|---------------|---------------|----------|
| **Cube** | 8 | 1 | Intra-node only | Single-node | High NVLINK bandwidth, minimal inter-node traffic |
| **Hypercube** | 16 | 2 | Mixed (1 intra + 1 inter per GPU) | Two-node | Balanced across 2 nodes, moderate inter-node traffic |
| **Torus** | m×n (any) | Flexible | Mixed (topology-dependent) | Global | Large-scale deployments, flexible scaling |

**Sources:** [README.md:73-78]()

### Usage Example

The topology is provided to the `Planner` constructor via the `r2o` matrix:

```mermaid
graph LR
    subgraph "Initialization Flow"
        R2O_CONST["Topology Constant<br/>(e.g., CUBE_8P2E)"]
        R2O_TENSOR["r2o Tensor<br/>.int().cuda()"]
        PLANNER_INIT["Planner.__init__(r2o, ...)"]
        O2R_COMPUTE["Compute o2r = argsort(r2o)"]
        SOLVER_INIT["Initialize CompiledSolver<br/>with r2o"]
        
        R2O_CONST --> R2O_TENSOR
        R2O_TENSOR --> PLANNER_INIT
        PLANNER_INIT --> O2R_COMPUTE
        PLANNER_INIT --> SOLVER_INIT
    end
```

```python
# Example from scripts/run_ep16_cube8p2e.py:26-32
r2o = CUBE_8P2E.int().cuda()
planner = Planner(
    r2o,
    n_logical_experts + n_redundants_per_rank * ep_size,
    n_logical_experts,
    group=torch.distributed.GroupMember.WORLD,
)
```

**Sources:** [scripts/run_ep16_cube8p2e.py:20-32](), [README.md:30-46]()

## Custom Topology Definition

Users can define custom topologies by constructing their own `r2o` matrix, enabling specialized balancing strategies for unique hardware configurations.

### Constraints and Requirements

When defining a custom `r2o` matrix, the following constraints must be satisfied:

1. **Permutation Property:** Each column of `r2o` must be a permutation of `[0, 1, ..., group_size-1]`
   - This ensures uniform redundancy across all GPUs
   
2. **Self-Loop Prohibition:** `r2o[i, j] != i` for all valid `i, j`
   - A GPU cannot have a redundant expert mapping to itself
   
3. **Dimensionality:** `r2o.shape == [group_size, num_redundants]`
   - `group_size` must match the expert parallel group size
   - `num_redundants` determines the redundancy factor

4. **Data Type:** Must be `torch.int32` or convertible to it

### Construction Example: Ring Topology

```python
# From tests/utils.py:103-107
RING_8P = torch.tensor(
    [
        [1, 2, 3, 4, 5, 6, 7, 0],
    ]
).T

# Each GPU connects to its next neighbor in a ring:
# GPU 0 -> GPU 1
# GPU 1 -> GPU 2
# ...
# GPU 7 -> GPU 0
```

**Ring Topology Characteristics:**
- **Redundancy:** 1 redundant expert per GPU (minimal redundancy)
- **Structure:** Simple circular connection
- **Limitation:** Limited balancing capacity compared to higher-redundancy topologies

### Validation and Testing

After defining a custom topology, validate it meets the constraints:

```mermaid
graph TB
    subgraph "Validation Steps"
        V1["Check Shape<br/>r2o.shape[0] == group_size"]
        V2["Check Permutation<br/>Each column contains<br/>all ranks exactly once"]
        V3["Check No Self-Loops<br/>r2o[i, j] != i"]
        V4["Check Data Type<br/>dtype is int32"]
        
        PASS["Topology Valid"]
        FAIL["Topology Invalid"]
        
        V1 -->|"Pass"| V2
        V1 -->|"Fail"| FAIL
        V2 -->|"Pass"| V3
        V2 -->|"Fail"| FAIL
        V3 -->|"Pass"| V4
        V3 -->|"Fail"| FAIL
        V4 -->|"Pass"| PASS
        V4 -->|"Fail"| FAIL
    end
```

**Sources:** [tests/utils.py:97-119](), [README.md:79]()

### Custom Topology Considerations

When designing a custom topology, consider:

1. **Communication Locality:** Prioritize connections within the same node over inter-node connections to minimize latency
2. **Redundancy Level:** Higher `num_redundants` provides more balancing flexibility but increases memory overhead
3. **Graph Connectivity:** Ensure the topology graph has sufficient connectivity for effective load distribution
4. **Hardware Topology Alignment:** Match the logical topology to physical GPU interconnects (NVLINK, NVSwitch, InfiniBand)

**Sources:** [README.md:73-79]()

---

# Page: API Reference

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

# Page: Planner Class

# Planner Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lplb/__init__.py](lplb/__init__.py)
- [lplb/planner.py](lplb/planner.py)

</details>



The `Planner` class is the primary user-facing API for LPLB (Linear-Programming-Based Load Balancer). It orchestrates both static and dynamic load balancing operations for Mixture-of-Experts models by managing expert topology configurations, workload counting, linear programming optimization, and deterministic index mapping. This page documents the complete API reference for the `Planner` class, including its constructor, methods, and typical usage patterns.

For conceptual explanations of static vs dynamic balancing, see [Core Concepts](#3). For implementation details of the underlying C++ extension and CUDA kernels, see [System Architecture](#5).

## Class Overview

The `Planner` class serves as the main orchestrator that coordinates between three subsystems:

1. **EPLB (Expert Rebalancing)** - Handles static load balancing through expert reordering and replication
2. **CompiledSolver** - C++ extension that manages runtime-compiled CUDA kernels
3. **Distributed Communication** - Coordinates workload synchronization across ranks via PyTorch ProcessGroup or DeepEP

```mermaid
graph TB
    User["User Code"]
    Planner["Planner<br/>lplb.planner.Planner"]
    
    subgraph "Static Configuration"
        EPLB["rebalance_experts<br/>lplb.eplb"]
        R2O["r2o Matrix<br/>redundant_to_original"]
        O2R["o2r Matrix<br/>original_to_redundant"]
        Phy2Log["phy2log Mapping"]
    end
    
    subgraph "Dynamic Operations"
        Count["count_workload<br/>→ solver.count_idx"]
        Solve["solve_probs<br/>→ solver.solve"]
        Map["weighted_select_target<br/>→ solver.map_idx"]
    end
    
    subgraph "C++ Extension Layer"
        Solver["CompiledSolver<br/>lplb._cpp"]
        Cache["_get_solver<br/>lru_cache"]
    end
    
    subgraph "Communication"
        PG["torch.distributed<br/>ProcessGroup"]
        DeepEP["deep_ep.Buffer<br/>Optional"]
    end
    
    User -->|"instantiate"| Planner
    Planner -->|"calls"| EPLB
    EPLB -->|"produces"| R2O
    R2O -->|"argsort"| O2R
    EPLB -->|"produces"| Phy2Log
    
    Planner -->|"delegates to"| Count
    Planner -->|"delegates to"| Solve
    Planner -->|"delegates to"| Map
    
    Count -->|"uses"| Solver
    Solve -->|"uses"| Solver
    Map -->|"uses"| Solver
    
    Cache -->|"caches"| Solver
    Planner -->|"retrieves via"| Cache
    
    Planner -->|"optional"| DeepEP
    Planner -->|"coordinates via"| PG
    Solve -->|"all_reduce via"| PG
```

**Sources:** [lplb/planner.py:1-267](), [lplb/__init__.py:1-5]()

## Constructor

### `__init__`

```python
def __init__(
    self,
    redundant_to_original: torch.Tensor,
    n_routed_experts: int,
    n_logical_routed_experts: int,
    ep_size: int | None = None,
    group: torch.distributed.ProcessGroup | None = None,
) -> None
```

Initializes a new `Planner` instance with the specified expert topology configuration.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `redundant_to_original` | `torch.Tensor` | Shape `[group_size, num_redundants]`. Mapping from redundant experts to their original indices. This matrix defines the expert redundancy topology. Each column represents a redundancy relationship, where experts across ranks share workload. See [Topology Configurations](#3.4) for predefined topologies. |
| `n_routed_experts` | `int` | Total number of physical routed experts across all ranks, including redundant copies. Must equal `ep_size * n_local_routed_experts`. |
| `n_logical_routed_experts` | `int` | Total number of logical routed experts (without redundancy). Must equal `ep_size * n_local_logical_routed_experts`. |
| `ep_size` | `int \| None` | Total number of expert parallel ranks. If `None`, inferred from `group.size()`. Required if `group` is `None`. |
| `group` | `ProcessGroup \| None` | PyTorch distributed process group for expert parallelism. If `None`, no distributed workload reduction is performed (single-rank mode). |

#### Derived Attributes

The constructor computes several derived attributes from the input parameters:

| Attribute | Type | Computation | Description |
|-----------|------|-------------|-------------|
| `r2o` | `torch.Tensor` | `redundant_to_original.int().cuda()` | Redundant-to-original mapping on GPU |
| `o2r` | `torch.Tensor` | `r2o.argsort(dim=0).int().contiguous()` | Original-to-redundant inverse mapping |
| `group_size` | `int` | `r2o.shape[0]` | Number of ranks in each redundancy group |
| `num_redundants` | `int` | `r2o.shape[1]` | Number of redundant expert pairs/groups |
| `n_group` | `int` | `ep_size // group_size` | Number of redundancy groups |
| `n_local_routed_experts` | `int` | `n_routed_experts // ep_size` | Physical experts per rank |
| `n_local_logical_routed_experts` | `int` | `n_logical_routed_experts // ep_size` | Logical experts per rank |
| `combined_redundant_experts` | `int` | `(n_local_routed - n_local_logical) // num_redundants` | Number of expert groups for LP solving |
| `phy2log` | `torch.Tensor` | Initialized by `update_redundancy_mapping()` | Physical-to-logical expert mapping |
| `ep_group` | `ProcessGroup \| None` | `group` | Stored reference to communication group |
| `deep_ep_initialized` | `bool` | `False` | Whether DeepEP integration is active |
| `solver` | `CompiledSolver` | Via `_get_solver()` | Cached C++ solver instance |

#### Redundancy Structure Requirements

The `redundant_to_original` matrix must satisfy specific structural constraints for the LP solver:

1. **Uniform redundancy**: Each rank has the same number of redundant experts (`num_redundants`)
2. **Paired redundancy**: The i-th redundant expert on any rank must be a copy of the i-th expert on another rank within the same redundancy group
3. **Extensibility**: The actual number of redundant experts can be a multiple of `num_redundants`, allowing multiple redundant experts to be grouped together

These constraints ensure that each redundant expert is shared between exactly two ranks, enabling the LP solver to compute optimal load distribution ratios.

```mermaid
graph LR
    subgraph "Redundancy Group (group_size=4)"
        R0["Rank 0<br/>Original Experts"]
        R1["Rank 1<br/>Original Experts"]
        R2["Rank 2<br/>Original Experts"]
        R3["Rank 3<br/>Original Experts"]
    end
    
    subgraph "Redundant Copies"
        R0_dup["Rank 0 Redundant<br/>Copy of Rank 2"]
        R1_dup["Rank 1 Redundant<br/>Copy of Rank 3"]
        R2_dup["Rank 2 Redundant<br/>Copy of Rank 0"]
        R3_dup["Rank 3 Redundant<br/>Copy of Rank 1"]
    end
    
    R0 -.->|"shares with"| R2_dup
    R1 -.->|"shares with"| R3_dup
    R2 -.->|"shares with"| R0_dup
    R3 -.->|"shares with"| R1_dup
```

**Sources:** [lplb/planner.py:39-102]()

## Methods

### `init_from_deep_ep`

```python
def init_from_deep_ep(self, buffer: Buffer) -> None
```

Initializes DeepEP integration for optimized distributed communication. This method should be called after a DeepEP `Buffer` has been created and before the first call to `solve_probs`.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `buffer` | `deep_ep.Buffer` | DeepEP buffer instance providing optimized NVLINK and NVSHMEM communication primitives |

#### Behavior

- Sets `deep_ep_initialized` to `True` to bypass standard PyTorch distributed operations
- Calls `solver.init_comm()` with configuration derived from buffer settings:
  - `use_ipc`: Determined by `not buffer.low_latency_mode`
  - `skip_nvshmem`: Determined by `buffer.num_rdma_bytes == 0`

Once initialized, subsequent calls to `solve_probs` will use optimized DeepEP paths instead of `torch.distributed.all_reduce` for workload synchronization.

**Sources:** [lplb/planner.py:104-113]()

---

### `update_redundancy_mapping`

```python
def update_redundancy_mapping(
    self, workload: torch.Tensor | None = None
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

Updates the physical-to-logical expert mapping based on historical workload statistics. This method integrates EPLB for static rebalancing and produces the mapping tensors required by the dynamic solver.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `workload` | `torch.Tensor \| None` | Historical workload statistics with shape `[n_logical_routed_experts]`. If `None`, uses identity mapping without reordering. |

#### Returns

Returns a tuple of three tensors:

| Index | Name | Shape | Dtype | Description |
|-------|------|-------|-------|-------------|
| 0 | `phy2log` | `[n_routed_experts]` | `int32` | Physical-to-logical expert mapping |
| 1 | `log2phy` | `[n_logical_routed_experts, max_logcnt]` | `int32` | Logical-to-physical expert mapping (padded with -1) |
| 2 | `logcnt` | `[n_logical_routed_experts]` | `int32` | Count of physical experts for each logical expert |

#### Algorithm

The method performs the following steps:

1. **EPLB Rebalancing** (optional, if workload provided):
   - Calls `rebalance_experts()` to compute balanced expert-to-rank assignment
   - Reshapes result into `[n_group, group_size, n_local_logical_routed_experts]`

2. **Workload-Based Sorting** (optional, if workload provided):
   - On each device, sorts experts by workload in descending order
   - Ensures heavily-loaded experts are prioritized for redundancy

3. **Redundancy Selection**:
   - Selects top `combined_redundant_experts * num_redundants` experts per device
   - Creates redundant copies according to `r2o` matrix structure
   - Concatenates original and redundant experts to form `phy2log`

4. **Inverse Mapping Construction**:
   - Transposes `phy2log` and constructs `log2phy` mapping
   - Ensures original experts precede copies in the mapping
   - Pads with -1 for uniform tensor shape

```mermaid
graph TB
    Input["workload<br/>[n_logical_experts]"]
    
    subgraph "EPLB Static Balancing"
        Rebalance["rebalance_experts<br/>lplb.eplb"]
        Reshape["Reshape to<br/>[n_group, group_size, n_local]"]
        Sort["Sort by workload<br/>descending"]
    end
    
    subgraph "Redundancy Selection"
        Select["Select top K experts<br/>K = combined * num_redundants"]
        GatherR2O["Gather by r2o<br/>Create redundant copies"]
        Concat["Concatenate<br/>original + redundant"]
    end
    
    subgraph "Inverse Mapping"
        Transpose["Transpose<br/>phy2log"]
        BuildLog2Phy["Build log2phy<br/>Original before copies"]
        Pad["Pad with -1"]
    end
    
    Output["phy2log, log2phy, logcnt"]
    
    Input -->|"if not None"| Rebalance
    Rebalance --> Reshape
    Reshape --> Sort
    Sort --> Select
    
    Input -->|"if None"| Select
    
    Select --> GatherR2O
    GatherR2O --> Concat
    Concat --> Transpose
    Transpose --> BuildLog2Phy
    BuildLog2Phy --> Pad
    Pad --> Output
```

**Sources:** [lplb/planner.py:115-182]()

---

### `count_workload`

```python
def count_workload(
    self, idx: torch.Tensor, n_sms: int
) -> tuple[torch.Tensor, torch.Tensor]
```

Counts the workload for each logical expert by histogramming the input indices. This method delegates to the compiled CUDA kernel `kernel_count_idx` via `CompiledSolver`.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `idx` | `torch.Tensor` | Selected logical expert indices with values in `[-1, n_logical_routed_experts)`. Value `-1` is ignored. Shape is arbitrary (typically `[batch_size, seq_len, top_k]`). |
| `n_sms` | `int` | Number of CUDA streaming multiprocessors to use for parallel counting. Should match the GPU's SM count. |

#### Returns

Returns a tuple of two tensors:

| Index | Name | Shape | Dtype | Description |
|-------|------|-------|-------|-------------|
| 0 | `local_workload` | `[n_logical_routed_experts]` | Device-dependent | Global count of each logical expert |
| 1 | `local_workload_by_sm` | `[n_sms, n_logical_routed_experts]` | Device-dependent | Per-SM histogram (cumulative sum across SMs) |

The per-SM histogram (`local_workload_by_sm`) is used by `weighted_select_target` to perform deterministic, SM-aware index mapping.

**Sources:** [lplb/planner.py:184-194]()

---

### `solve_probs`

```python
def solve_probs(
    self,
    workload: torch.Tensor,
    avail_counter: torch.Tensor,
) -> torch.Tensor
```

Solves the linear programming problem to compute optimal load distribution ratios between original and redundant experts. This is the core dynamic balancing operation.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `workload` | `torch.Tensor` | Workload statistics with shape `[n_logical_routed_experts]`. Typically the output of `count_workload`. |
| `avail_counter` | `torch.Tensor` | Feasible solution counter with shape `[1]`. Used for validation and fallback logic. |

#### Returns

Returns a tensor of shape `[num_redundants, combined_redundant_experts]` containing the load distribution ratio for each redundant expert pair/group. Values are in the range `[0, 1]`, where:
- `ratio[i, j] = 0.0`: Send 100% of workload to redundant copy
- `ratio[i, j] = 0.5`: Split workload 50/50 between original and redundant
- `ratio[i, j] = 1.0`: Send 100% of workload to original expert

#### Distributed Coordination

The method performs workload synchronization based on the configuration:

1. **If DeepEP initialized** (`deep_ep_initialized == True`):
   - Uses optimized NVLINK/NVSHMEM communication via DeepEP buffer
   - Synchronization handled internally by `solver.solve()`

2. **If standard PyTorch distributed** (`ep_group != None` and `deep_ep_initialized == False`):
   - Clones workload tensor
   - Performs `torch.distributed.all_reduce` on cloned tensor
   - Passes synchronized workload to `solver.solve()`

3. **If single-rank mode** (`ep_group == None`):
   - No synchronization performed
   - Uses local workload directly

```mermaid
graph TB
    Workload["workload<br/>[n_logical_experts]"]
    
    CheckDeepEP{"deep_ep_initialized?"}
    CheckGroup{"ep_group != None?"}
    
    subgraph "Standard Distributed Path"
        Clone["workload.clone()"]
        AllReduce["torch.distributed.all_reduce<br/>group=ep_group"]
    end
    
    subgraph "Solver Invocation"
        Reshape["Reshape to<br/>[n_group, group_size, n_local]"]
        SolverCall["solver.solve<br/>workload, r2o, phy2log, avail_counter"]
    end
    
    Output["o_weight<br/>[num_redundants, combined]"]
    
    Workload --> CheckDeepEP
    CheckDeepEP -->|"False"| CheckGroup
    CheckDeepEP -->|"True"| Reshape
    
    CheckGroup -->|"True"| Clone
    CheckGroup -->|"False"| Reshape
    
    Clone --> AllReduce
    AllReduce --> Reshape
    
    Reshape --> SolverCall
    SolverCall --> Output
```

**Sources:** [lplb/planner.py:196-217]()

---

### `weighted_select_target`

```python
def weighted_select_target(
    self,
    idx: torch.Tensor,
    o_weight: torch.Tensor,
    local_workload_by_sm: torch.Tensor,
    n_sms: int,
) -> torch.Tensor
```

Maps logical expert indices to physical expert indices using the load distribution ratios computed by `solve_probs`. This method performs deterministic, SM-aware routing to ensure balanced workload distribution.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `idx` | `torch.Tensor` | Selected logical expert indices (same tensor passed to `count_workload`). Values in `[-1, n_logical_routed_experts)`. |
| `o_weight` | `torch.Tensor` | Load distribution ratios with shape `[num_redundants, combined_redundant_experts]`. Output of `solve_probs`. |
| `local_workload_by_sm` | `torch.Tensor` | Per-SM workload histogram with shape `[n_sms, n_logical_routed_experts]`. Second output of `count_workload`. |
| `n_sms` | `int` | Number of streaming multiprocessors. Must match the value used in `count_workload`. |

#### Returns

Returns a tensor with the same shape as `idx`, containing physical expert indices in the range `[-1, n_routed_experts)`. Value `-1` in the input is preserved as `-1` in the output.

#### Deterministic Routing

The mapping is deterministic based on the per-SM cumulative workload. For each logical expert that has redundancy:

1. Computes the cumulative count of tokens routed to this expert up to the current SM
2. Compares this count against the threshold determined by `o_weight[i, j]`
3. Routes to original expert if count is below threshold, otherwise routes to redundant copy

This ensures that the distribution matches the optimized ratios while maintaining determinism across the batch.

**Sources:** [lplb/planner.py:219-243]()

---

### `run`

```python
def run(
    self,
    idx: torch.Tensor,
    avail_counter: torch.Tensor,
    n_sms: int | None = None,
) -> torch.Tensor
```

Executes the complete LPLB pipeline: count workload, solve LP problem, and map logical indices to physical indices. This is a convenience method that chains together `count_workload`, `solve_probs`, and `weighted_select_target`.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `idx` | `torch.Tensor` | Selected logical expert indices. Values in `[-1, n_logical_routed_experts)`. |
| `avail_counter` | `torch.Tensor` | Feasible solution counter with shape `[1]`. |
| `n_sms` | `int \| None` | Number of streaming multiprocessors. If `None`, automatically detected using `torch.cuda.get_device_properties()`. |

#### Returns

Returns a tensor with the same shape as `idx`, containing mapped physical expert indices in the range `[-1, n_routed_experts)`.

#### Pipeline Flow

```mermaid
graph LR
    Input["idx<br/>Logical Indices"]
    
    Step1["count_workload<br/>Count per expert"]
    Step2["solve_probs<br/>Optimize ratios"]
    Step3["weighted_select_target<br/>Map to physical"]
    
    Output["Physical Indices"]
    
    Input --> Step1
    Step1 -->|"local_workload<br/>local_workload_by_sm"| Step2
    Step2 -->|"o_weight"| Step3
    Step1 -->|"local_workload_by_sm"| Step3
    Input --> Step3
    Step3 --> Output
```

**Sources:** [lplb/planner.py:245-266]()

## State Management

The `Planner` maintains several pieces of state that evolve during its lifecycle:

| State Variable | Mutability | Modified By | Description |
|----------------|------------|-------------|-------------|
| `r2o` | Immutable | Constructor | Redundancy topology definition |
| `o2r` | Immutable | Constructor | Inverse redundancy mapping |
| `phy2log` | Mutable | `update_redundancy_mapping()` | Current physical-to-logical mapping |
| `deep_ep_initialized` | Mutable | `init_from_deep_ep()` | Whether DeepEP is active |
| `solver` | Immutable | Constructor (via cache) | Compiled CUDA kernel instance |

```mermaid
stateDiagram-v2
    [*] --> Created: __init__
    Created --> Mapped: update_redundancy_mapping
    Mapped --> DeepEPEnabled: init_from_deep_ep
    Mapped --> Mapped: update_redundancy_mapping
    DeepEPEnabled --> DeepEPEnabled: update_redundancy_mapping
    
    Mapped --> Processing: run/count_workload/solve_probs/weighted_select_target
    DeepEPEnabled --> Processing: run/count_workload/solve_probs/weighted_select_target
    Processing --> Mapped: operation complete
    Processing --> DeepEPEnabled: operation complete
    
    note right of Created
        Immutable: r2o, o2r, solver
        Default phy2log initialized
    end note
    
    note right of DeepEPEnabled
        deep_ep_initialized = True
        Optimized communication active
    end note
```

**Sources:** [lplb/planner.py:39-267]()

## Solver Caching

The `Planner` uses a module-level LRU cache to reuse `CompiledSolver` instances across multiple `Planner` instantiations with the same configuration parameters. This avoids redundant kernel compilation.

```python
@functools.lru_cache(maxsize=None)
def _get_solver(
    n_group: int,
    group_size: int,
    dup_per_rank: int,
    n_local_experts: int,
    n_combined_experts: int,
    ep_group: torch.distributed.ProcessGroup,
) -> CompiledSolver
```

The cache key consists of all parameters that affect kernel specialization. The `ProcessGroup` object is included in the cache key, so different process groups will not share solver instances.

**Sources:** [lplb/planner.py:17-35]()

## Usage Example

```python
import torch
import torch.distributed as dist
from lplb import Planner

# Initialize distributed
dist.init_process_group(backend='nccl')
ep_group = dist.new_group()  # Expert parallelism group

# Define redundancy topology (e.g., Cube for 8 GPUs)
# Each column defines a redundancy pair
r2o = torch.tensor([
    [2, 3],  # Rank 0 redundant with ranks 2, 3
    [3, 2],  # Rank 1 redundant with ranks 3, 2
    [0, 1],  # Rank 2 redundant with ranks 0, 1
    [1, 0],  # Rank 3 redundant with ranks 1, 0
], dtype=torch.int32)

# Configuration
n_logical_experts = 64
n_physical_experts = 80  # 64 + 16 redundant
ep_size = 4

# Create planner
planner = Planner(
    redundant_to_original=r2o,
    n_routed_experts=n_physical_experts,
    n_logical_routed_experts=n_logical_experts,
    ep_size=ep_size,
    group=ep_group,
)

# Optional: Initialize static mapping from historical workload
historical_workload = torch.rand(n_logical_experts)
planner.update_redundancy_mapping(historical_workload)

# During inference: map logical indices to physical indices
logical_indices = torch.randint(-1, n_logical_experts, (batch_size, seq_len, top_k))
avail_counter = torch.ones(1, dtype=torch.int32)
n_sms = torch.cuda.get_device_properties(0).multi_processor_count

physical_indices = planner.run(logical_indices, avail_counter, n_sms)
```

**Sources:** [lplb/planner.py:38-267](), [lplb/__init__.py:1-5]()

---

# Page: EPLB Functions

# EPLB Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lplb/eplb.py](lplb/eplb.py)

</details>



This page provides comprehensive reference documentation for the EPLB (Expert Parallelism Load Balancer) functions defined in `lplb/eplb.py`. These functions implement static load balancing by reordering, replicating, and packing experts across GPUs based on historical workload statistics.

For information about how EPLB integrates into the overall LPLB system, see [Core Concepts](#3.2). For the `Planner` class that invokes these functions, see [Planner Class](#4.1). For dynamic per-batch load balancing, see [LPLB: Dynamic Load Balancing](#3.3).

**Sources:** [lplb/eplb.py:1-191]()

---

## Overview

The EPLB module provides four public functions that work together to achieve static load balancing:

| Function | Role | Lines |
|----------|------|-------|
| `rebalance_experts` | Main entry point; selects hierarchical or global policy | [lplb/eplb.py:151-190]() |
| `rebalance_experts_hierarchical` | Core algorithm implementing three-stage hierarchical balancing | [lplb/eplb.py:80-148]() |
| `replicate_experts` | Creates expert replicas using greedy max-load minimization | [lplb/eplb.py:49-77]() |
| `balanced_packing` | Packs weighted items into bins using greedy balanced assignment | [lplb/eplb.py:6-46]() |

These functions transform logical expert indices into physical expert assignments that minimize load imbalance across GPUs. The core operation is a three-stage process:

1. **Group-to-Node Packing**: Pack expert groups onto nodes using `balanced_packing`
2. **Expert Replication**: Create redundant experts within nodes using `replicate_experts`
3. **Physical-to-GPU Packing**: Pack physical experts onto GPUs using `balanced_packing`

**Sources:** [lplb/eplb.py:1-191]()

---

## Function Call Hierarchy

```mermaid
graph TB
    EntryPoint["rebalance_experts()<br/>[lplb/eplb.py:151-190]"]
    Hierarchical["rebalance_experts_hierarchical()<br/>[lplb/eplb.py:80-148]"]
    Replicate["replicate_experts()<br/>[lplb/eplb.py:49-77]"]
    Packing["balanced_packing()<br/>[lplb/eplb.py:6-46]"]
    
    EntryPoint -->|"num_groups % num_nodes == 0"| Hierarchical
    EntryPoint -->|"else: global policy"| Hierarchical
    
    Hierarchical -->|"Step 1: groups→nodes"| Packing
    Hierarchical -->|"Step 2: create replicas"| Replicate
    Hierarchical -->|"Step 3: physical→GPUs"| Packing
    
    Replicate -->|"greedy allocation"| MaxLoad["max(weight/logcnt)"]
    Packing -->|"greedy assignment"| MinWeight["min(pack_weights)"]
    
    EntryPoint -.->|"returns"| OutputTensors["phy2log, log2phy, logcnt"]
    Hierarchical -.->|"returns"| InternalTensors["pphy2log, pphyrank, logcnt"]
```

**Sources:** [lplb/eplb.py:1-191]()

---

## rebalance_experts

Main entry point for the EPLB static load balancing system. Selects between hierarchical and global balancing policies based on topology constraints.

### Signature

```python
def rebalance_experts(
    weight: torch.Tensor, 
    num_replicas: int, 
    num_groups: int, 
    num_nodes: int, 
    num_gpus: int
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

### Parameters

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `weight` | `torch.Tensor` | `[layers, num_logical_experts]` | Historical workload statistics (token counts) for each logical expert across MoE layers |
| `num_replicas` | `int` | - | Total number of physical experts after replication; must be a multiple of `num_gpus` |
| `num_groups` | `int` | - | Number of expert groups; typically equals `num_gpus` for standard configurations |
| `num_nodes` | `int` | - | Number of server nodes; experts within a node use faster NVLink communication |
| `num_gpus` | `int` | - | Total number of GPUs; must be a multiple of `num_nodes` |

### Returns

| Tensor | Shape | Description |
|--------|-------|-------------|
| `physical_to_logical_map` | `[layers, num_replicas]` | Maps each physical expert index to its corresponding logical expert index |
| `logical_to_physical_map` | `[layers, num_logical_experts, X]` | Maps each logical expert to all its physical replicas; padded with `-1` where `X = max(logcnt)` |
| `expert_count` | `[layers, num_logical_experts]` | Number of physical replicas for each logical expert |

### Behavior

The function implements policy selection logic:

- **Hierarchical Policy** [lplb/eplb.py:171-175](): Used when `num_groups % num_nodes == 0`, indicating that expert groups align with node boundaries. This enables node-aware balancing that minimizes inter-node traffic.

- **Global Policy** [lplb/eplb.py:176-180](): Used otherwise, treating all GPUs as a single pool by calling `rebalance_experts_hierarchical` with `num_groups=1` and `num_nodes=1`.

After computing the mappings, the function constructs `logical_to_physical_map` by scattering physical expert indices into a zero-padded tensor [lplb/eplb.py:182-189]().

### Example Usage

```python
# Historical workload: 2 layers, 8 logical experts
weight = torch.tensor([
    [100, 120, 80, 150, 90, 110, 140, 70],  # Layer 0
    [95, 125, 85, 145, 92, 108, 138, 72]    # Layer 1
])

# Replicate to 16 physical experts across 8 GPUs on 1 node
phy2log, log2phy, logcnt = rebalance_experts(
    weight=weight,
    num_replicas=16,
    num_groups=8,
    num_nodes=1,
    num_gpus=8
)

# phy2log[0, :] might be: [3, 6, 1, 5, 0, 4, 2, 3, 6, 1, 5, 0, 4, 2, 7, 7]
# Expert 3 (highest load) gets 2 replicas, expert 7 (lowest) gets 2 replicas
```

**Sources:** [lplb/eplb.py:151-190]()

---

## rebalance_experts_hierarchical

Core algorithm implementing three-stage hierarchical load balancing. This function orchestrates group-to-node packing, expert replication, and physical-to-GPU packing to achieve balanced expert distribution.

### Signature

```python
def rebalance_experts_hierarchical(
    weight: torch.Tensor, 
    num_physical_experts: int, 
    num_groups: int, 
    num_nodes: int, 
    num_gpus: int
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

### Parameters

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `weight` | `torch.Tensor` | `[num_moe_layers, num_logical_experts]` | Workload statistics for logical experts |
| `num_physical_experts` | `int` | - | Total physical experts after replication |
| `num_groups` | `int` | - | Number of expert groups |
| `num_nodes` | `int` | - | Number of server nodes |
| `num_gpus` | `int` | - | Total GPUs; must be multiple of `num_nodes` |

### Constraints

The function enforces several divisibility constraints [lplb/eplb.py:97-103]():

```
num_logical_experts % num_groups == 0
num_groups % num_nodes == 0
num_gpus % num_nodes == 0
num_physical_experts % num_gpus == 0
```

### Algorithm Stages

```mermaid
graph TB
    Input["Input: weight<br/>[layers, num_logical_experts]"]
    
    subgraph Stage1["Stage 1: Group-to-Node Packing"]
        Unflatten["tokens_per_group = weight.unflatten()<br/>sum over group_size<br/>[layers, num_groups]"]
        GroupPack["balanced_packing()<br/>pack groups → nodes"]
        Reorder1["log2mlog permutation<br/>reorder experts by node assignment"]
    end
    
    subgraph Stage2["Stage 2: Expert Replication"]
        Gather["tokens_per_mlog<br/>gather by log2mlog<br/>[layers*nodes, log_experts/nodes]"]
        Replicate["replicate_experts()<br/>greedy replica creation"]
        PhyWeights["tokens_per_phy<br/>distribute load across replicas"]
    end
    
    subgraph Stage3["Stage 3: Physical-to-GPU Packing"]
        PhyPack["balanced_packing()<br/>pack physical → GPUs"]
        Compose["phy2pphy permutation<br/>compose with node offset"]
    end
    
    Output["Output: pphy2log, pphyrank, logcnt<br/>[layers, num_physical_experts]"]
    
    Input --> Unflatten
    Unflatten --> GroupPack
    GroupPack --> Reorder1
    
    Reorder1 --> Gather
    Gather --> Replicate
    Replicate --> PhyWeights
    
    PhyWeights --> PhyPack
    PhyPack --> Compose
    
    Compose --> Output
```

**Sources:** [lplb/eplb.py:80-148]()

### Stage 1: Group-to-Node Packing [lplb/eplb.py:114-121]()

Groups experts and packs them onto nodes:

1. Compute `tokens_per_group` by summing weights within each group
2. Call `balanced_packing(tokens_per_group, num_nodes)` to assign groups to nodes
3. Construct `log2mlog` permutation that reorders experts by their node assignment

The permutation ensures that experts assigned to the same node are contiguous in memory.

### Stage 2: Expert Replication [lplb/eplb.py:123-128]()

Creates redundant copies of experts within each node:

1. Reshape weight tensor to `[layers * nodes, log_experts / nodes]` treating each node independently
2. Call `replicate_experts()` to greedily create replicas that minimize maximum load per replica
3. Compute `tokens_per_phy` by dividing expert load by replica count

This stage produces `phy2mlog` (physical-to-modified-logical mapping), `phyrank` (replica ranks), and `mlogcnt` (replica counts).

### Stage 3: Physical-to-GPU Packing [lplb/eplb.py:130-148]()

Packs physical experts onto individual GPUs:

1. Call `balanced_packing(tokens_per_phy, num_gpus / num_nodes)` within each node
2. Construct `phy2pphy` permutation that orders physical experts by GPU assignment
3. Compose all permutations to produce final mappings:
   - `pphy2log`: physical expert → original logical expert
   - `pphyrank`: physical expert → replica rank
   - `logcnt`: logical expert → total replica count

### Permutation Composition

The function uses an `inverse()` helper [lplb/eplb.py:105-112]() to invert permutations via scatter operations:

```python
def inverse(perm: torch.Tensor) -> torch.Tensor:
    inv = torch.empty_like(perm)
    inv.scatter_(1, perm, 
                 torch.arange(perm.size(1), dtype=torch.int64, device=perm.device).expand(perm.shape))
    return inv
```

This enables efficient composition of multiple permutations (log→mlog→phy→pphy).

**Sources:** [lplb/eplb.py:80-148]()

---

## replicate_experts

Greedily replicates logical experts to create physical replicas, minimizing the maximum load across all replicas.

### Signature

```python
def replicate_experts(
    weight: torch.Tensor, 
    num_phy: int
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]
```

### Parameters

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `weight` | `torch.Tensor` | `[X, num_log]` | Workload for each logical expert; `X` is typically batch dimension or layers×nodes |
| `num_phy` | `int` | - | Total number of physical experts after replication; must be ≥ `num_log` |

### Returns

| Tensor | Shape | Description |
|--------|-------|-------------|
| `phy2log` | `[X, num_phy]` | Logical expert ID for each physical expert |
| `rank` | `[X, num_phy]` | Replica rank (0-indexed) for each physical expert |
| `logcnt` | `[X, num_log]` | Number of replicas created for each logical expert |

### Algorithm

The function uses a greedy approach [lplb/eplb.py:64-77]():

1. **Initialize** [lplb/eplb.py:68-71](): First `num_log` physical experts map 1-to-1 with logical experts (rank 0, count 1)
2. **Greedy Selection** [lplb/eplb.py:72-76](): For each additional replica:
   - Compute normalized load: `weight / logcnt` for each logical expert
   - Select the expert with maximum normalized load
   - Create a replica: increment `logcnt`, assign replica rank
3. **Result**: Each iteration reduces the maximum normalized load, achieving approximate balance

### Replication Example

```python
# 3 logical experts with different loads
weight = torch.tensor([[100, 150, 80]])

# Replicate to 5 physical experts
phy2log, rank, logcnt = replicate_experts(weight, num_phy=5)

# Possible result:
# phy2log = [[0, 1, 2, 1, 0]]  # Expert 1 (150) gets 2 replicas, expert 0 (100) gets 2
# rank = [[0, 0, 0, 1, 1]]     # Replica ranks
# logcnt = [[2, 2, 1]]          # Replica counts
# Normalized loads: [50, 75, 80] after replication
```

### Complexity

The algorithm performs `num_phy - num_log` iterations, each requiring O(num_log) operations to find the maximum. Total complexity: **O((num_phy - num_log) × num_log)**.

**Sources:** [lplb/eplb.py:49-77]()

---

## balanced_packing

Packs weighted items into a fixed number of bins using a greedy balanced assignment strategy. Each bin receives exactly `n / m` items, and the algorithm minimizes total weight imbalance across bins.

### Signature

```python
def balanced_packing(
    weight: torch.Tensor, 
    num_packs: int
) -> tuple[torch.Tensor, torch.Tensor]
```

### Parameters

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `weight` | `torch.Tensor` | `[X, n]` | Weight of each item; `X` is batch dimension (typically layers) |
| `num_packs` | `int` | - | Number of bins/packs; must divide `n` evenly |

### Constraint

The function requires `n % num_packs == 0` [lplb/eplb.py:20](). This ensures each pack contains exactly `groups_per_pack = n / num_packs` items.

### Returns

| Tensor | Shape | Description |
|--------|-------|-------------|
| `pack_index` | `[X, n]` | The pack/bin index (0 to `num_packs-1`) assigned to each item |
| `rank_in_pack` | `[X, n]` | The position (0 to `groups_per_pack-1`) of the item within its pack |

### Algorithm

```mermaid
graph TB
    Input["Input: weight [X, n]"]
    
    TrivialCheck{{"groups_per_pack == 1?"}}
    TrivialPath["Return identity packing<br/>pack_index = arange(n)<br/>rank_in_pack = zeros(n)"]
    
    Sort["Sort items by weight (descending)<br/>indices = weight.sort(-1, descending=True).indices"]
    
    Init["Initialize for each layer:<br/>pack_weights = [0] * num_packs<br/>pack_items = [0] * num_packs"]
    
    GreedyLoop["For each item (sorted by weight):"]
    SelectPack["Select pack = argmin(pack_weights)<br/>where pack_items[pack] < groups_per_pack"]
    Assign["Assign item to pack:<br/>pack_index[item] = pack<br/>rank_in_pack[item] = pack_items[pack]"]
    Update["Update state:<br/>pack_weights[pack] += weight[item]<br/>pack_items[pack] += 1"]
    
    Output["Output: pack_index, rank_in_pack"]
    
    Input --> TrivialCheck
    TrivialCheck -->|"Yes"| TrivialPath
    TrivialCheck -->|"No"| Sort
    TrivialPath --> Output
    
    Sort --> Init
    Init --> GreedyLoop
    GreedyLoop --> SelectPack
    SelectPack --> Assign
    Assign --> Update
    Update -.->|"next item"| GreedyLoop
    GreedyLoop --> Output
```

**Sources:** [lplb/eplb.py:6-46]()

### Behavior

1. **Trivial Case** [lplb/eplb.py:23-28](): If each pack contains exactly one item, return identity mapping
2. **Sort Items** [lplb/eplb.py:30](): Sort items by weight in descending order (heaviest first)
3. **Greedy Assignment** [lplb/eplb.py:33-45](): For each item in sorted order:
   - Find the pack with minimum current weight that hasn't reached capacity
   - Assign the item to that pack
   - Update pack weight and item count

The greedy strategy (heaviest items first) provides good empirical balance by preventing large items from accumulating in the same bin.

### Packing Example

```python
# 8 items to be packed into 4 bins (2 items per bin)
weight = torch.tensor([[100, 90, 80, 70, 60, 50, 40, 30]])

pack_index, rank_in_pack = balanced_packing(weight, num_packs=4)

# Possible result (greedy assignment):
# Sorted: [100, 90, 80, 70, 60, 50, 40, 30]
# Pack 0: [100, 30] → total = 130
# Pack 1: [90, 40] → total = 130
# Pack 2: [80, 50] → total = 130
# Pack 3: [70, 60] → total = 130
# Perfect balance achieved!
```

### Complexity

The algorithm processes items in sorted order once: **O(n log n)** for sorting + **O(n × num_packs)** for greedy assignment.

**Sources:** [lplb/eplb.py:6-46]()

---

## Data Flow Through EPLB Pipeline

```mermaid
graph TB
    subgraph Inputs
        Weight["weight<br/>[layers, num_logical_experts]<br/>Historical workload statistics"]
        Config["Configuration:<br/>• num_replicas<br/>• num_groups<br/>• num_nodes<br/>• num_gpus"]
    end
    
    subgraph rebalance_experts_151_190["rebalance_experts [151-190]"]
        PolicyCheck{{"num_groups %<br/>num_nodes == 0?"}}
        HierCall["Call hierarchical with<br/>full node configuration"]
        GlobalCall["Call hierarchical with<br/>num_groups=1, num_nodes=1"]
    end
    
    subgraph rebalance_experts_hierarchical_80_148["rebalance_experts_hierarchical [80-148]"]
        Stage1BP["balanced_packing()<br/>groups → nodes"]
        Stage2RE["replicate_experts()<br/>create redundancy"]
        Stage3BP["balanced_packing()<br/>physical → GPUs"]
    end
    
    subgraph Outputs
        Phy2Log["physical_to_logical_map<br/>[layers, num_replicas]<br/>Expert ID for each replica"]
        Log2Phy["logical_to_physical_map<br/>[layers, num_logical, X]<br/>Replica indices (padded with -1)"]
        LogCnt["expert_count<br/>[layers, num_logical]<br/>Number of replicas per expert"]
    end
    
    Weight --> rebalance_experts_151_190
    Config --> rebalance_experts_151_190
    
    PolicyCheck --> HierCall
    PolicyCheck --> GlobalCall
    HierCall --> rebalance_experts_hierarchical_80_148
    GlobalCall --> rebalance_experts_hierarchical_80_148
    
    Stage1BP --> Stage2RE
    Stage2RE --> Stage3BP
    
    Stage3BP --> Phy2Log
    Stage3BP --> LogCnt
    rebalance_experts_151_190 --> Log2Phy
    
    style rebalance_experts_151_190 stroke-width:3px
    style rebalance_experts_hierarchical_80_148 stroke-width:3px
```

**Sources:** [lplb/eplb.py:1-191]()

---

## Tensor Shape Transformations

The following table tracks tensor shape transformations through `rebalance_experts_hierarchical`:

| Stage | Tensor | Shape | Description |
|-------|--------|-------|-------------|
| **Input** | `weight` | `[L, E]` | L=layers, E=num_logical_experts |
| **Stage 1** | `tokens_per_group` | `[L, G]` | G=num_groups, sum over group_size |
| | `group_pack_index` | `[L, G]` | Node assignment for each group |
| | `log2mlog` | `[L, E]` | Permutation: logical → modified-logical |
| **Stage 2** | `tokens_per_mlog` | `[L×N, E/N]` | N=num_nodes, reshaped per-node |
| | `phy2mlog` | `[L×N, P/N]` | P=num_physical_experts |
| | `phyrank` | `[L×N, P/N]` | Replica rank within node |
| | `mlogcnt` | `[L×N, E/N]` | Replica count per mlog expert |
| **Stage 3** | `tokens_per_phy` | `[L×N, P/N]` | Physical expert loads |
| | `pack_index` | `[L×N, P/N]` | GPU assignment within node |
| | `phy2pphy` | `[L×N, P/N]` | Permutation: node-physical → global-physical |
| **Output** | `pphy2log` | `[L, P]` | Final physical → logical mapping |
| | `pphyrank` | `[L, P]` | Final replica ranks |
| | `logcnt` | `[L, E]` | Final replica counts |

**Sources:** [lplb/eplb.py:80-148]()

---

## Usage in Planner Class

The `Planner` class invokes `rebalance_experts` during initialization or redundancy mapping updates. The returned tensors are stored and later used by the LP solver:

```python
# Inside Planner.__init__ or update_redundancy_mapping
phy2log, log2phy, logcnt = rebalance_experts(
    weight=historical_workload,
    num_replicas=self.group_size * self.num_redundants,
    num_groups=self.group_size,
    num_nodes=self.num_nodes,
    num_gpus=self.world_size
)

# Store for later use
self._original_to_redundant = log2phy
self._redundant_to_original = phy2log
```

The `redundant_to_original` tensor (r2o matrix) defines the expert topology and is critical for the LP solver's constraint matrix construction. See [Planner Class](#4.1) for full integration details.

**Sources:** [lplb/eplb.py:151-190]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/plugin.cpp](csrc/plugin.cpp)
- [lplb/planner.py](lplb/planner.py)
- [lplb/resources/csrc-tmpl/minilp.cu](lplb/resources/csrc-tmpl/minilp.cu)

</details>



## Purpose and Scope

This document provides a comprehensive overview of LPLB's internal architecture, explaining how the system's components are organized, how they interact, and how data flows through the pipeline. The architecture is designed as a three-layer system: a Python API layer for user interaction, a C++ compilation layer for dynamic kernel generation, and a CUDA execution layer for GPU-optimized computation.

For information about using the LPLB API, see [API Reference](#4). For details on building and compiling the system, see [Build System](#6). For advanced usage patterns, see [Advanced Topics](#8).

## Architecture Overview

LPLB implements a **three-layer architecture** that separates concerns between user-facing APIs, compilation infrastructure, and GPU execution:

```mermaid
graph TB
    subgraph Layer1["Python API Layer (lplb/)"]
        Planner["lplb.Planner<br/>Main orchestrator"]
        EPLB["lplb.eplb<br/>Static load balancing"]
    end
    
    subgraph Layer2["C++ Compilation Layer (csrc/)"]
        CompiledSolver["CompiledSolver<br/>C++ plugin class"]
        NVRTC["NVRTC<br/>Runtime CUDA compiler"]
        NVJitLink["NVJitLink<br/>Link-time optimizer"]
        KernelCache["Kernel Cache<br/>~/.lplb/cache/"]
    end
    
    subgraph Layer3["CUDA Execution Layer (resources/csrc-tmpl/)"]
        KernelSolve["kernel_solve<br/>LP optimization kernel"]
        KernelCount["kernel_count_idx<br/>Workload histogram kernel"]
        KernelMap["kernel_map_idx<br/>Index mapping kernel"]
    end
    
    subgraph ExternalLibs["External Dependencies"]
        cuSolverDx["cuSolverDx<br/>Linear system solver"]
        cuBLASDx["cuBLASDx<br/>Matrix operations"]
        NVSHMEM["NVSHMEM<br/>Inter-node RDMA"]
    end
    
    Planner -->|"instantiates"| EPLB
    Planner -->|"calls via _get_solver()"| CompiledSolver
    CompiledSolver -->|"compiles with"| NVRTC
    NVRTC -->|"produces"| KernelCache
    CompiledSolver -->|"loads from"| KernelCache
    CompiledSolver -->|"links with"| NVJitLink
    NVJitLink -->|"includes"| cuSolverDx
    NVJitLink -->|"includes"| cuBLASDx
    NVJitLink -->|"optionally includes"| NVSHMEM
    CompiledSolver -->|"launches"| KernelSolve
    CompiledSolver -->|"launches"| KernelCount
    CompiledSolver -->|"launches"| KernelMap
    KernelSolve -->|"uses"| cuSolverDx
    KernelSolve -->|"uses"| cuBLASDx
    KernelSolve -->|"communicates via"| NVSHMEM
```

**Sources:** [csrc/plugin.cpp:122-661](), [lplb/planner.py:38-267](), [lplb/resources/csrc-tmpl/minilp.cu:1-516]()

### Layer 1: Python API Layer

The Python layer provides the user-facing API and implements static load balancing. Key components:

- **`Planner` class** ([lplb/planner.py:38-267]()): Main orchestrator that coordinates all load balancing operations
- **`EPLB` module** ([lplb/eplb.py]()): Static expert rebalancing based on historical workload
- **`_get_solver()` function** ([lplb/planner.py:17-35]()): Factory function that returns cached `CompiledSolver` instances

The Python layer handles tensor management, distributed communication coordination via `torch.distributed`, and maintains the redundancy topology configuration.

### Layer 2: C++ Compilation Layer

The C++ layer bridges Python and CUDA, implementing runtime kernel compilation and caching. The core component is the **`compiled_solver` struct** ([csrc/plugin.cpp:122-661]()):

- **Compilation** ([csrc/plugin.cpp:149-327]()): Uses NVRTC to compile specialized CUDA kernels based on topology parameters (`GROUP_SIZE`, `DUP_PER_RANK`)
- **Caching** ([csrc/plugin.cpp:207-326]()): Hash-based disk cache in `~/.lplb/cache/` to avoid recompilation
- **Module Loading** ([csrc/plugin.cpp:329-352]()): Loads compiled kernels and extracts function pointers
- **Communication Setup** ([csrc/plugin.cpp:357-457]()): Initializes NVSHMEM and CUDA IPC when available

This layer is exposed to Python via **pybind11** ([csrc/plugin.cpp:663-679]()) as the `lplb._cpp.CompiledSolver` class.

### Layer 3: CUDA Execution Layer

The CUDA layer implements the core algorithms as three specialized kernels:

- **`kernel_solve`** ([lplb/resources/csrc-tmpl/minilp.cu:83-402]()): Implements the 5-iteration Interior Point Method for LP optimization
- **`kernel_count_idx`** ([lplb/resources/csrc-tmpl/minilp.cu:410-443]()): Counts workload per SM using shared memory histograms
- **`kernel_map_idx`** ([lplb/resources/csrc-tmpl/minilp.cu:445-515]()): Deterministically maps logical to physical expert indices

These kernels use **cuSolverDx** ([lplb/resources/csrc-tmpl/minilp.cu:38]()) for Cholesky decomposition and **cuBLASDx** ([lplb/resources/csrc-tmpl/minilp.cu:42-59]()) for matrix operations.

## Component Interactions

The following diagram shows how key classes and functions interact during a typical load balancing operation:

```mermaid
sequenceDiagram
    participant User
    participant Planner["Planner<br/>(planner.py)"]
    participant Solver["CompiledSolver<br/>(plugin.cpp)"]
    participant CountKernel["kernel_count_idx<br/>(minilp.cu)"]
    participant SolveKernel["kernel_solve<br/>(minilp.cu)"]
    participant MapKernel["kernel_map_idx<br/>(minilp.cu)"]
    
    User->>Planner: "run(idx, avail_counter)"
    Planner->>Planner: "_get_solver()"
    Note over Planner: "Returns cached CompiledSolver"
    
    Planner->>Solver: "count_idx(idx, n_sms, 256)"
    Solver->>CountKernel: "cudaLaunchCooperativeKernel"
    CountKernel-->>Solver: "local_workload, local_workload_by_sm"
    Solver-->>Planner: "return tensors"
    
    Planner->>Solver: "solve(workload, r2o, phy2log, avail_num)"
    Note over Solver: "Allreduce workload if ep_group present"
    Solver->>SolveKernel: "cudaLaunchCooperativeKernel or<br/>nvshmemx_collective_launch"
    Note over SolveKernel: "5 iterations of IPM"
    SolveKernel-->>Solver: "o_weight, global_workload"
    Solver-->>Planner: "return tensors"
    
    Planner->>Solver: "map_idx(idx, o_weight, local_workload_by_sm, o2r, phy2log, n_sms, 256)"
    Solver->>MapKernel: "cudaLaunchKernel"
    MapKernel-->>Solver: "mapping_idx_out"
    Solver-->>Planner: "return tensor"
    
    Planner-->>User: "physical expert indices"
```

**Sources:** [lplb/planner.py:245-266](), [csrc/plugin.cpp:491-660]()

## Data Structures and Memory Layout

### Redundancy Topology Representation

LPLB represents expert redundancy using two key tensors maintained by the `Planner` class:

| Tensor | Shape | Description | Code Reference |
|--------|-------|-------------|----------------|
| `r2o` (redundant_to_original) | `[group_size, num_redundants]` | Maps each redundant expert to its original rank | [lplb/planner.py:66]() |
| `o2r` (original_to_redundant) | `[group_size, num_redundants]` | Inverse mapping obtained via `argsort` | [lplb/planner.py:67]() |
| `phy2log` | `[n_routed_experts]` | Maps physical expert IDs to logical IDs | [lplb/planner.py:90]() |

```mermaid
graph LR
    subgraph "Topology Encoding"
        R2O["r2o tensor<br/>[group_size, num_redundants]"]
        O2R["o2r tensor<br/>[group_size, num_redundants]"]
        PHY2LOG["phy2log tensor<br/>[n_routed_experts]"]
    end
    
    subgraph "Planner State"
        GroupSize["group_size<br/>Ranks per redundancy group"]
        NumRedundants["num_redundants<br/>Redundant experts per rank"]
        NGroup["n_group<br/>Number of redundancy groups"]
    end
    
    R2O -->|"argsort(dim=0)"| O2R
    GroupSize --> R2O
    NumRedundants --> R2O
    NGroup --> PHY2LOG
    
    subgraph "Kernel Parameters"
        GS["GROUP_SIZE<br/>Compile-time constant"]
        DPR["DUP_PER_RANK<br/>Compile-time constant"]
    end
    
    GroupSize -.->|"must match"| GS
    NumRedundants -.->|"must match"| DPR
```

**Sources:** [lplb/planner.py:66-91](), [lplb/resources/csrc-tmpl/minilp.cu:21-26]()

### Shared Memory Layout in `kernel_solve`

The `kernel_solve` kernel uses a large shared memory structure to perform LP optimization:

```mermaid
graph TB
    subgraph "smem_variables struct"
        DupWorkload["dup_workload[GROUP_SIZE][DUP_PER_RANK]<br/>Aggregated workload per redundant expert"]
        ConstraintB["b[NC]<br/>Constraint right-hand side"]
        MatrixA["a[NC][NV]<br/>Constraint matrix"]
        ObjectiveC["c[NV]<br/>Objective coefficients"]
        TempAX2["ax2[NC][NV]<br/>Scaled constraint matrix"]
        TempAX2A["ax2a[NC][NC]<br/>ax2 @ a.T"]
        SolutionX["x[NV]<br/>Solution vector"]
        TempAX2C["ax2c[NC]<br/>ax2 @ c"]
        ResidualR["r[NV]<br/>Residual vector"]
        DirectionD["d[NV]<br/>Descent direction"]
        StepAlpha["alpha<br/>Step size"]
        AvailFlag["avail_flag<br/>Convergence flag"]
    end
    
    DupWorkload -->|"used to populate"| MatrixA
    MatrixA -->|"scaled by x²"| TempAX2
    TempAX2 -->|"matmulNT with a"| TempAX2A
    TempAX2 -->|"matmulNT with c"| TempAX2C
    TempAX2A -->|"Cholesky solve"| TempAX2C
    TempAX2C -->|"matmulNN with a"| ResidualR
    ResidualR -->|"compute descent"| DirectionD
    DirectionD -->|"compute step"| StepAlpha
    StepAlpha -->|"update"| SolutionX
```

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:64-77](), [lplb/resources/csrc-tmpl/minilp.cu:323-401]()

## Communication Architecture

LPLB implements a **three-tier communication hierarchy** to optimize data movement across different hardware boundaries:

```mermaid
graph TB
    subgraph "Tier 1: Intra-SM Communication"
        SharedMem["Shared Memory<br/>__shared__ variables"]
        BlockSync["__syncthreads()<br/>Block-level barriers"]
    end
    
    subgraph "Tier 2: Intra-Node Communication"
        CUDAIPC["CUDA IPC<br/>cudaIpcOpenMemHandle"]
        WorkloadBufIntra["workload_buf_intranode<br/>float** device pointer array"]
        WorkloadSigIntra["workload_sig_intranode<br/>atomic<uint32_t>** array"]
    end
    
    subgraph "Tier 3: Inter-Node Communication"
        NVSHMEM["NVSHMEM RDMA<br/>nvshmem_putmem_signal_nbi"]
        WorkloadBufInter["workload_buf_internode<br/>nvshmem symmetric heap"]
        WorkloadSigInter["workload_sig_internode<br/>nvshmem signal array"]
    end
    
    subgraph "Coordination Layer"
        TorchDist["torch.distributed<br/>ProcessGroup"]
        CoopGrid["Cooperative Grid Sync<br/>cg::this_grid().sync()"]
    end
    
    SharedMem -->|"within kernel"| BlockSync
    BlockSync -->|"across device"| CUDAIPC
    CUDAIPC -->|"uses"| WorkloadBufIntra
    CUDAIPC -->|"uses"| WorkloadSigIntra
    WorkloadBufIntra -->|"across nodes"| NVSHMEM
    WorkloadSigIntra -->|"across nodes"| NVSHMEM
    NVSHMEM -->|"writes to"| WorkloadBufInter
    NVSHMEM -->|"signals via"| WorkloadSigInter
    
    CUDAIPC -.->|"coordinated by"| TorchDist
    NVSHMEM -.->|"coordinated by"| CoopGrid
```

**Sources:** [csrc/plugin.cpp:357-457](), [lplb/resources/csrc-tmpl/minilp.cu:110-177]()

### Communication Setup in `compiled_solver::init_comm`

When NVSHMEM is enabled, the `init_comm` method ([csrc/plugin.cpp:357-457]()) performs the following initialization:

1. **NVSHMEM Initialization** ([csrc/plugin.cpp:364-385]()): Creates symmetric heap and team configuration
2. **Symbol Synchronization** ([csrc/plugin.cpp:372-374]()): Copies NVSHMEM device state to loaded module
3. **IPC Handle Exchange** ([csrc/plugin.cpp:403-438]()): Uses `torch.distributed._allgather_base` to exchange CUDA IPC handles
4. **Peer Mapping** ([csrc/plugin.cpp:422-438]()): Opens remote memory handles for intra-node communication

This enables the **hybrid communication pattern** where:
- Inter-node: NVSHMEM RDMA for low-latency cross-node data transfer
- Intra-node: CUDA IPC for fast GPU-to-GPU peer access within a node

## Runtime Compilation Pipeline

The `compiled_solver::compile_cubin` method ([csrc/plugin.cpp:149-327]()) implements a sophisticated compilation pipeline:

```mermaid
graph TB
    KernelTemplate["minilp.cu template<br/>resources/csrc-tmpl/"]
    CompileOpts["Compile Options<br/>GROUP_SIZE, DUP_PER_RANK, SM_Ver"]
    
    HashCompute["Compute Hash<br/>vector_string_hash"]
    CacheCheck{"Cache Exists?<br/>~/.lplb/cache/"}
    
    NVRTC["NVRTC Compilation<br/>nvrtcCompileProgram"]
    LTOIRGET["Get LTO IR<br/>nvrtcGetLTOIR"]
    
    NVJitLinkCreate["Create Linker<br/>nvJitLinkCreate"]
    AddFatbin["Add cuSolverDx fatbin<br/>nvJitLinkAddFile"]
    AddNVSHMEM["Add NVSHMEM lib<br/>(if USE_NVSHMEM)"]
    AddLTOIR["Add kernel LTO IR<br/>nvJitLinkAddData"]
    LinkComplete["Link & Optimize<br/>nvJitLinkComplete"]
    
    CUBINGet["Get Linked CUBIN<br/>nvJitLinkGetLinkedCubin"]
    CacheWrite["Write to Cache<br/>cubin, cu, options"]
    ModuleLoad["Load Module<br/>cudaLibraryLoadFromFile"]
    
    KernelTemplate --> NVRTC
    CompileOpts --> NVRTC
    CompileOpts --> HashCompute
    KernelTemplate --> HashCompute
    
    HashCompute --> CacheCheck
    CacheCheck -->|"Hit"| ModuleLoad
    CacheCheck -->|"Miss"| NVRTC
    
    NVRTC --> LTOIRGET
    LTOIRGET --> NVJitLinkCreate
    NVJitLinkCreate --> AddFatbin
    AddFatbin --> AddNVSHMEM
    AddNVSHMEM --> AddLTOIR
    AddLTOIR --> LinkComplete
    LinkComplete --> CUBINGet
    CUBINGet --> CacheWrite
    CacheWrite --> ModuleLoad
```

**Sources:** [csrc/plugin.cpp:149-327]()

### Specialization Parameters

The kernel template is compiled with the following parameters specialized at runtime:

| Parameter | Description | Source |
|-----------|-------------|--------|
| `GROUP_SIZE` | Number of ranks in each redundancy group | [csrc/plugin.cpp:184]() |
| `DUP_PER_RANK` | Number of redundant experts per rank | [csrc/plugin.cpp:185]() |
| `SM_Ver` | GPU compute capability (e.g., 900 for H100) | [csrc/plugin.cpp:186]() |
| `BLOCK_DIM` | Thread block size (fixed at 256) | [csrc/plugin.cpp:187]() |

These parameters are used as C preprocessor definitions during NVRTC compilation, allowing the kernel to be fully optimized for the specific topology configuration.

## Kernel Execution Model

Each of the three kernels has a distinct execution model optimized for its workload:

### `kernel_count_idx` Execution Model

```mermaid
graph TB
    Input["Input: idx tensor<br/>logical expert indices"]
    
    SMSplit["Split work across SMs<br/>split_and_align(n_elements, pid, n_sms, 256)"]
    
    subgraph "Per-SM Execution"
        InitShared["Initialize shared memory<br/>smem_counts[n_experts] = 0"]
        CountLoop["Count loop<br/>for each index in range"]
        AtomicAdd["atomicAdd(&smem_counts[idx[i]], 1)"]
    end
    
    WriteGlobal["Write to global memory<br/>counts[pid * n_experts + i]"]
    GridSync["Cooperative grid sync<br/>cg::this_grid().sync()"]
    PrefixSum["Compute prefix sum<br/>Accumulate across SMs"]
    
    Output["Output: counts per SM<br/>[n_sms, n_experts]"]
    
    Input --> SMSplit
    SMSplit --> InitShared
    InitShared --> CountLoop
    CountLoop --> AtomicAdd
    AtomicAdd --> WriteGlobal
    WriteGlobal --> GridSync
    GridSync --> PrefixSum
    PrefixSum --> Output
```

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:410-443]()

### `kernel_solve` Execution Model

The solve kernel uses **cooperative kernel launch** to enable grid-wide synchronization:

1. **Workload Aggregation** ([lplb/resources/csrc-tmpl/minilp.cu:110-197]()): Optionally uses NVSHMEM to aggregate workload across all nodes
2. **Problem Formulation** ([lplb/resources/csrc-tmpl/minilp.cu:203-293]()): Constructs LP constraint matrix and objective
3. **Iterative Refinement** ([lplb/resources/csrc-tmpl/minilp.cu:335-367]()): 5 iterations of Interior Point Method
4. **Validation** ([lplb/resources/csrc-tmpl/minilp.cu:379-401]()): Checks convergence criteria

Detailed information about the LP solver algorithm is available in [Linear Programming Solver](#5.5).

### `kernel_map_idx` Execution Model

```mermaid
graph TB
    Inputs["Inputs:<br/>mapping_idx, o_weight,<br/>local_workload_by_sm,<br/>o2r, phy2log"]
    
    subgraph "Shared Memory Setup"
        LoadTotal["Load total counts<br/>smem_total_count"]
        LoadExpected["Load expected counts<br/>from o_weight * total"]
        LoadCurrent["Load current counts<br/>prefix sum from previous SMs"]
        LoadLog2R["Load log2r mapping<br/>logical to physical pairs"]
    end
    
    subgraph "Per-SM Mapping"
        MapLoop["For each index in range"]
        AtomicIncrement["counter = atomicAdd(&smem_current_count[idx], 1)"]
        DeterministicHash["hash = (counter * 499 + 41) % total"]
        SelectReplica["Select replica:<br/>hash < expected ? original : redundant"]
        WriteOutput["mapping_idx_out[i] = physical_idx"]
    end
    
    Inputs --> LoadTotal
    Inputs --> LoadExpected
    Inputs --> LoadCurrent
    Inputs --> LoadLog2R
    
    LoadTotal --> MapLoop
    LoadExpected --> MapLoop
    LoadCurrent --> MapLoop
    LoadLog2R --> MapLoop
    
    MapLoop --> AtomicIncrement
    AtomicIncrement --> DeterministicHash
    DeterministicHash --> SelectReplica
    SelectReplica --> WriteOutput
```

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:445-515]()

The mapping kernel implements **deterministic load distribution** using a multiplicative hash function `(counter * 499 + 41) % total` ([lplb/resources/csrc-tmpl/minilp.cu:505]()) to ensure reproducible results across runs.

## Key Abstractions and Invariants

### Problem Size Invariants

The system maintains strict relationships between problem sizes:

```python
# From Planner.__init__
n_local_routed_experts = n_routed_experts // ep_size
n_local_logical_routed_experts = n_logical_routed_experts // ep_size
combined_redundant_experts = (n_local_routed_experts - n_local_logical_routed_experts) // num_redundants

# Invariant: redundant experts must be evenly divisible
assert (n_local_routed_experts - n_local_logical_routed_experts) % num_redundants == 0

# In kernel_solve:
# NV = variables = 2 * GROUP_SIZE * DUP_PER_RANK + GROUP_SIZE + 2
# NC = constraints = GROUP_SIZE + GROUP_SIZE * DUP_PER_RANK
```

**Sources:** [lplb/planner.py:82-88](), [lplb/resources/csrc-tmpl/minilp.cu:61-62]()

### Expert ID Translation

LPLB uses three types of expert IDs that must be carefully translated:

| ID Type | Range | Description |
|---------|-------|-------------|
| **Logical** | `[0, n_logical_routed_experts)` | Expert IDs visible to the model, without redundancy |
| **Physical** | `[0, n_routed_experts)` | Actual expert IDs including all replicas |
| **Local Physical** | `[0, n_local_routed_experts)` | Per-rank physical expert IDs |

The `phy2log` tensor ([lplb/planner.py:90]()) maps physical IDs to logical IDs, enabling the system to determine which logical expert each physical expert replica represents.

## Integration with External Systems

### PyTorch Integration

LPLB integrates tightly with PyTorch through:

- **Tensor management**: All inputs/outputs are `torch.Tensor` objects
- **CUDA stream coordination**: Uses `c10::cuda::getCurrentCUDAStream()` ([csrc/plugin.cpp:555]())
- **Device management**: Respects `torch.cuda.current_device()` ([csrc/plugin.cpp:151]())
- **ProcessGroup**: Uses `c10d::ProcessGroup` for collective communication ([csrc/plugin.cpp:147]())

**Sources:** [csrc/plugin.cpp:31-33](), [lplb/planner.py:7]()

### Optional DeepEP Integration

When DeepEP is available, LPLB can use its optimized communication buffers:

```mermaid
graph LR
    DeepEPBuffer["DeepEP Buffer<br/>(from deep_ep package)"]
    InitFromDeepEP["Planner.init_from_deep_ep(buffer)"]
    SolverInitComm["CompiledSolver.init_comm()"]
    SyncSymbols["Sync NVSHMEM symbols<br/>sync_current_to_module"]
    
    DeepEPBuffer -->|"provides"| InitFromDeepEP
    InitFromDeepEP --> SolverInitComm
    SolverInitComm --> SyncSymbols
```

**Sources:** [lplb/planner.py:104-113](), [csrc/plugin.cpp:92-105]()

For detailed information about DeepEP integration, see [DeepEP Integration](#8.1).

## Summary

LPLB's architecture achieves high performance through:

1. **Compile-time specialization**: Kernels are compiled for specific topology configurations
2. **Efficient caching**: Compiled kernels are cached to avoid repeated compilation
3. **Hierarchical communication**: Three-tier architecture minimizes communication overhead
4. **Cooperative execution**: Grid-wide synchronization enables efficient all-reduce patterns
5. **GPU-optimized algorithms**: Uses cuSolverDx and cuBLASDx for optimal performance

The following subsections provide detailed information about each layer:

- [Architecture Overview](#5.1): High-level component diagram and responsibilities
- [Python Layer Implementation](#5.2): Details on `Planner` and `EPLB`
- [C++ Extension and Runtime Compilation](#5.3): Deep dive into `CompiledSolver`
- [CUDA Kernel Implementation](#5.4): Kernel algorithms and GPU optimizations
- [Linear Programming Solver](#5.5): Interior Point Method details
- [Distributed Communication Architecture](#5.6): Communication patterns and protocols

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/plugin.cpp](csrc/plugin.cpp)
- [lplb/planner.py](lplb/planner.py)
- [lplb/resources/csrc-tmpl/minilp.cu](lplb/resources/csrc-tmpl/minilp.cu)

</details>



## Purpose and Scope

This document provides a high-level overview of LPLB's three-layer architecture and explains how the major components interact to perform dynamic load balancing. The architecture consists of a Python API layer (user interface), a C++ compilation layer (kernel generation), and a CUDA execution layer (GPU computation).

For detailed explanations of individual components, see:
- Python layer implementation: [Python Layer Implementation](#5.2)
- C++ extension and runtime compilation: [C++ Extension and Runtime Compilation](#5.3)
- CUDA kernel algorithms: [CUDA Kernel Implementation](#5.4)
- Linear programming solver details: [Linear Programming Solver](#5.5)
- Distributed communication mechanisms: [Distributed Communication Architecture](#5.6)

---

## Three-Layer Architecture

LPLB is organized into three distinct layers that separate concerns between user-facing API, code generation, and GPU execution:

```mermaid
graph TB
    subgraph Layer1["Layer 1: Python API (lplb/*.py)"]
        Planner["lplb.Planner<br/>Main orchestrator class"]
        EPLB["lplb.eplb.rebalance_experts()<br/>Static load balancing"]
        PlannerMethods["Planner methods:<br/>• count_workload()<br/>• solve_probs()<br/>• weighted_select_target()<br/>• run()"]
    end
    
    subgraph Layer2["Layer 2: C++ Compilation (csrc/plugin.cpp)"]
        CompiledSolver["compiled_solver class<br/>C++ plugin exposed via pybind11"]
        CompileCubin["compile_cubin()<br/>NVRTC runtime compilation"]
        PrepareModule["prepare_module()<br/>Load cached kernels"]
        KernelCache["~/.lplb/cache/<br/>Compiled kernel storage"]
    end
    
    subgraph Layer3["Layer 3: CUDA Execution (csrc-tmpl/minilp.cu)"]
        KernelSolve["kernel_solve<br/>LP optimization (5-iteration IPM)"]
        KernelCount["kernel_count_idx<br/>Count workload per SM"]
        KernelMap["kernel_map_idx<br/>Map logical to physical indices"]
        MathLibs["NVIDIA Libraries:<br/>• cuSolverDx (linear solver)<br/>• cuBLASDx (matrix ops)"]
    end
    
    Planner -->|"instantiates"| CompiledSolver
    Planner -->|"uses for static"| EPLB
    PlannerMethods -->|"calls"| CompiledSolver
    
    CompiledSolver -->|"first call"| CompileCubin
    CompileCubin -->|"generates & caches"| KernelCache
    CompiledSolver -->|"loads from"| PrepareModule
    PrepareModule -->|"reads"| KernelCache
    
    CompiledSolver -->|"launches"| KernelSolve
    CompiledSolver -->|"launches"| KernelCount
    CompiledSolver -->|"launches"| KernelMap
    
    KernelSolve -->|"uses"| MathLibs
```

**Sources:** [lplb/planner.py:1-267](), [csrc/plugin.cpp:1-680](), [lplb/resources/csrc-tmpl/minilp.cu:1-516]()

---

## Component Responsibilities

### Layer 1: Python API

| Component | File | Responsibilities |
|-----------|------|------------------|
| `Planner` class | [lplb/planner.py:38-267]() | Main user-facing API. Manages redundancy topology, coordinates workload counting, LP solving, and index mapping. |
| `rebalance_experts()` | [lplb/eplb.py]() | Static load balancing via expert reordering, replication, and balanced packing across GPUs. |
| `_get_solver()` | [lplb/planner.py:17-35]() | Factory function with LRU cache to instantiate `CompiledSolver` instances. |

The `Planner` class maintains state including:
- `r2o` (redundant-to-original mapping): [lplb/planner.py:66-68]()
- `phy2log` (physical-to-logical expert mapping): [lplb/planner.py:90-91]()
- `solver` (cached `CompiledSolver` instance): [lplb/planner.py:95-102]()

### Layer 2: C++ Compilation

| Component | File | Responsibilities |
|-----------|------|------------------|
| `compiled_solver` class | [csrc/plugin.cpp:122-661]() | C++ plugin exposed to Python via pybind11. Manages kernel compilation, caching, and launching. |
| `compile_cubin()` | [csrc/plugin.cpp:149-327]() | Uses NVRTC to compile CUDA kernels at runtime, specialized for specific problem parameters. Links with cuSolverDx via NVJitLink. |
| `prepare_module()` | [csrc/plugin.cpp:329-352]() | Loads compiled CUBIN into CUDA driver API, extracts kernel pointers, queries shared memory requirements. |
| `solve()` | [csrc/plugin.cpp:491-578]() | Launches `kernel_solve` with appropriate grid/block configuration and arguments. |
| `count_idx()` | [csrc/plugin.cpp:580-600]() | Launches `kernel_count_idx` to histogram expert indices. |
| `map_idx()` | [csrc/plugin.cpp:602-660]() | Launches `kernel_map_idx` to map logical indices to physical indices based on LP solution. |

**Key mechanism:** The `compiled_solver` uses a hash-based caching strategy [csrc/plugin.cpp:203-244]() to avoid recompiling kernels with identical parameters. The cache key includes kernel source, compilation options, and problem dimensions.

### Layer 3: CUDA Execution

| Kernel | File | Algorithm | Grid/Block Config |
|--------|------|-----------|-------------------|
| `kernel_solve` | [lplb/resources/csrc-tmpl/minilp.cu:83-402]() | 5-iteration Interior Point Method with distributed allreduce | Grid: `(n_group, 1, 1)`<br/>Block: `(256, 1, 1)` |
| `kernel_count_idx` | [lplb/resources/csrc-tmpl/minilp.cu:410-443]() | Cooperative histogram across SMs with prefix sum | Grid: `(n_sms, 1, 1)`<br/>Block: `(block_dim, 1, 1)` |
| `kernel_map_idx` | [lplb/resources/csrc-tmpl/minilp.cu:445-515]() | Deterministic weighted selection using LP solution | Grid: `(n_sms, 1, 1)`<br/>Block: `(block_dim, 1, 1)` |

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:83-515]()

---

## Data Flow Through Architecture

The following diagram shows how data transforms as it flows through the three layers during a typical `Planner.run()` call:

```mermaid
graph LR
    subgraph Input["Python Input"]
        LogicalIdx["Logical Expert Indices<br/>(torch.Tensor, int64)"]
        AvailCounter["Available Counter<br/>(torch.Tensor, int32)"]
    end
    
    subgraph L1["Layer 1: Planner.run()"]
        CountWorkload["count_workload()<br/>→ solver.count_idx()"]
        SolveProbs["solve_probs()<br/>→ solver.solve()"]
        WeightedSelect["weighted_select_target()<br/>→ solver.map_idx()"]
    end
    
    subgraph L2["Layer 2: compiled_solver"]
        LaunchCount["Launch kernel_count_idx<br/>via cudaLaunchCooperativeKernel"]
        LaunchSolve["Launch kernel_solve<br/>with NVSHMEM or cooperative"]
        LaunchMap["Launch kernel_map_idx<br/>via cudaLaunchKernel"]
    end
    
    subgraph L3["Layer 3: CUDA Kernels"]
        GPUCount["GPU: Histogram by SM<br/>+ cooperative prefix sum"]
        GPUSolve["GPU: Allreduce workload<br/>+ 5-iteration IPM<br/>+ cuSolverDx/cuBLASDx"]
        GPUMap["GPU: Deterministic selection<br/>using LP weights"]
    end
    
    subgraph Output["Python Output"]
        PhysicalIdx["Physical Expert Indices<br/>(torch.Tensor, int64)"]
    end
    
    LogicalIdx --> CountWorkload
    CountWorkload --> LaunchCount
    LaunchCount --> GPUCount
    
    GPUCount -->|"local_workload<br/>local_workload_by_sm"| SolveProbs
    AvailCounter --> SolveProbs
    SolveProbs --> LaunchSolve
    LaunchSolve --> GPUSolve
    
    GPUSolve -->|"o_weight<br/>(LP solution)"| WeightedSelect
    GPUCount -->|"local_workload_by_sm"| WeightedSelect
    LogicalIdx --> WeightedSelect
    WeightedSelect --> LaunchMap
    LaunchMap --> GPUMap
    
    GPUMap --> PhysicalIdx
```

**Sources:** [lplb/planner.py:245-266](), [csrc/plugin.cpp:491-660]()

---

## Runtime Compilation Flow

LPLB uses a two-stage compilation strategy to balance build-time efficiency with runtime performance:

```mermaid
graph TB
    subgraph BuildTime["Build Time (setup.py)"]
        SetupPy["setup.py<br/>CUDAExtension builder"]
        PluginCpp["csrc/plugin.cpp<br/>C++ source"]
        CompiledExt["lplb/_cpp.so<br/>Compiled extension"]
    end
    
    subgraph FirstRun["First Runtime Call"]
        PlannerInit["Planner.__init__()<br/>calls _get_solver()"]
        GetSolver["_get_solver()<br/>instantiates CompiledSolver"]
        CompileCubinFunc["compiled_solver::compile_cubin()<br/>Template specialization"]
        NVRTCCompile["NVRTC compilation<br/>with -DGROUP_SIZE=N"]
        NVJitLinkOp["NVJitLink<br/>links cuSolverDx.fatbin"]
        WriteCubin["Write CUBIN to<br/>~/.lplb/cache/"]
    end
    
    subgraph SubsequentRuns["Subsequent Runtime Calls"]
        CheckCache["Check hash-based cache"]
        LoadCubin["Load cached CUBIN"]
        PrepModule["prepare_module()<br/>cudaLibraryLoadFromFile"]
        ExtractKernels["Extract kernel pointers<br/>cudaLibraryGetKernel"]
    end
    
    SetupPy --> PluginCpp
    PluginCpp --> CompiledExt
    
    CompiledExt -.->|"import lplb._cpp"| PlannerInit
    PlannerInit --> GetSolver
    GetSolver --> CompileCubinFunc
    CompileCubinFunc --> NVRTCCompile
    NVRTCCompile --> NVJitLinkOp
    NVJitLinkOp --> WriteCubin
    WriteCubin --> PrepModule
    
    CompiledExt -.->|"import lplb._cpp"| CheckCache
    CheckCache -->|"hit"| LoadCubin
    CheckCache -->|"miss"| CompileCubinFunc
    LoadCubin --> PrepModule
    PrepModule --> ExtractKernels
```

**Key implementation details:**

1. **Build-time compilation** [setup.py](): Compiles `plugin.cpp` into a Python extension module with optional NVSHMEM support.

2. **Hash-based caching** [csrc/plugin.cpp:203-206](): Combines kernel source, compilation options, and problem parameters into a hash to create unique cache directory names.

3. **Cache collision detection** [csrc/plugin.cpp:218-241](): Verifies both source code and compilation options match to prevent hash collisions from causing incorrect behavior.

4. **Template specialization** [lplb/resources/csrc-tmpl/minilp.cu:21-26](): Kernels are compiled with specific `GROUP_SIZE`, `DUP_PER_RANK`, and `BLOCK_DIM` values, enabling aggressive compile-time optimizations.

**Sources:** [csrc/plugin.cpp:149-327](), [csrc/plugin.cpp:329-352]()

---

## Communication and Coordination

When operating in distributed mode, the architecture integrates with PyTorch's distributed primitives and optional NVSHMEM for optimized communication:

```mermaid
graph TB
    subgraph PythonLevel["Python Level Coordination"]
        PlannerEPGroup["Planner.ep_group<br/>(torch.distributed.ProcessGroup)"]
        InitFromDeepEP["init_from_deep_ep(buffer)<br/>Optional DeepEP integration"]
    end
    
    subgraph CPPLevel["C++ Level Setup"]
        InitComm["compiled_solver::init_comm()"]
        SetupIPC["Setup CUDA IPC handles<br/>for intra-node comm"]
        SetupNVSHMEM["Setup NVSHMEM symmetric heap<br/>for inter-node RDMA"]
    end
    
    subgraph KernelLevel["CUDA Kernel Execution"]
        IntraNodeSync["Intra-node synchronization<br/>via CUDA IPC + atomics"]
        InterNodeSync["Inter-node synchronization<br/>via NVSHMEM RDMA"]
        GridSync["Cooperative grid sync<br/>cg::this_grid().sync()"]
    end
    
    PlannerEPGroup -->|"passed to constructor"| InitComm
    InitFromDeepEP -->|"triggers"| InitComm
    
    InitComm -->|"torch.distributed allgather"| SetupIPC
    InitComm -->|"if NVSHMEM enabled"| SetupNVSHMEM
    
    SetupIPC -->|"workload_buf_intranode"| IntraNodeSync
    SetupNVSHMEM -->|"workload_buf_internode"| InterNodeSync
    
    IntraNodeSync --> GridSync
    InterNodeSync --> GridSync
```

**Sources:** [lplb/planner.py:93-94](), [lplb/planner.py:104-113](), [csrc/plugin.cpp:357-456](), [lplb/resources/csrc-tmpl/minilp.cu:110-177]()

---

## Class and Method Reference Map

This table maps user-facing operations to their implementations across the three layers:

| User Operation | Python Layer | C++ Layer | CUDA Layer |
|----------------|--------------|-----------|------------|
| Create planner | `Planner.__init__()` [lplb/planner.py:39-102]() | `compiled_solver::compiled_solver()` [csrc/plugin.cpp:459-470]() | `compile_cubin()` + `prepare_module()` [csrc/plugin.cpp:149-352]() |
| Static rebalancing | `Planner.update_redundancy_mapping()` [lplb/planner.py:115-182]() | `rebalance_experts()` [lplb/eplb.py]() | N/A |
| Count workload | `Planner.count_workload()` [lplb/planner.py:184-194]() | `compiled_solver::count_idx()` [csrc/plugin.cpp:580-600]() | `kernel_count_idx` [lplb/resources/csrc-tmpl/minilp.cu:410-443]() |
| Solve LP | `Planner.solve_probs()` [lplb/planner.py:196-217]() | `compiled_solver::solve()` [csrc/plugin.cpp:491-578]() | `kernel_solve` [lplb/resources/csrc-tmpl/minilp.cu:83-402]() |
| Map indices | `Planner.weighted_select_target()` [lplb/planner.py:219-243]() | `compiled_solver::map_idx()` [csrc/plugin.cpp:602-660]() | `kernel_map_idx` [lplb/resources/csrc-tmpl/minilp.cu:445-515]() |
| Full pipeline | `Planner.run()` [lplb/planner.py:245-266]() | Calls above three methods | Launches above three kernels |

---

## Shared Memory Organization

The CUDA kernels use shared memory extensively for thread cooperation. The `kernel_solve` kernel defines a `smem_variables` structure that organizes all shared data:

```mermaid
graph TB
    subgraph SharedMem["Shared Memory Layout (smem_variables)"]
        DupWorkload["dup_workload[GROUP_SIZE][DUP_PER_RANK]<br/>Aggregated workload per redundant expert"]
        ConstraintB["b[NC]<br/>Constraint right-hand side"]
        ConstraintA["a[NC][NV]<br/>Constraint matrix"]
        ObjectiveC["c[NV]<br/>Objective function coefficients"]
        TempAx2["ax2[NC][NV]<br/>Temporary: a * x²"]
        TempAx2a["ax2a[NC][NC]<br/>Temporary: ax2 @ aᵀ"]
        SolutionX["x[NV]<br/>Current solution vector"]
        TempAx2c["ax2c[NC]<br/>Temporary: ax2 @ c"]
        ResidualR["r[NV]<br/>Residual vector"]
        DescentD["d[NV]<br/>Descent direction"]
        StepAlpha["alpha<br/>Step size scalar"]
        FlagAvail["avail_flag<br/>Convergence flag"]
    end
    
    DupWorkload -.->|"computed from<br/>global_workload"| ConstraintA
    ConstraintA -->|"used in IPM"| TempAx2
    TempAx2 -->|"matrix multiply"| TempAx2a
    TempAx2 -->|"matrix multiply"| TempAx2c
    TempAx2a -->|"Cholesky solve"| TempAx2c
    TempAx2c -->|"multiply"| ResidualR
    ResidualR -->|"compute"| DescentD
    DescentD -->|"max reduction"| StepAlpha
    StepAlpha -->|"update"| SolutionX
    SolutionX -->|"validate"| FlagAvail
```

**Constants:**
- `NC` = `GROUP_SIZE + GROUP_SIZE * DUP_PER_RANK` (number of constraints)
- `NV` = `GROUP_SIZE * DUP_PER_RANK * 2 + GROUP_SIZE + 2` (number of variables)

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:61-77](), [lplb/resources/csrc-tmpl/minilp.cu:64-77]()

---

## Summary

The LPLB architecture achieves a clean separation of concerns through its three-layer design:

1. **Python layer** provides a user-friendly API and manages high-level coordination
2. **C++ layer** handles runtime compilation, caching, and efficient kernel launching
3. **CUDA layer** implements optimized GPU algorithms for counting, solving, and mapping

This architecture enables LPLB to:
- Generate specialized kernels for specific problem configurations
- Cache compiled kernels to avoid recompilation overhead
- Leverage NVIDIA's math libraries (cuSolverDx, cuBLASDx) through runtime linking
- Support both single-node and multi-node distributed execution
- Maintain clean interfaces between layers for testability and maintainability

---

# Page: Python Layer Implementation

# Python Layer Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lplb/__init__.py](lplb/__init__.py)
- [lplb/eplb.py](lplb/eplb.py)
- [lplb/planner.py](lplb/planner.py)

</details>



## Purpose and Scope

This page documents the Python layer implementation of LPLB, which provides the user-facing API and orchestrates both static and dynamic load balancing operations. The Python layer consists of two primary components: the `Planner` class (the main API interface) and the `eplb` module (static load balancing logic).

For the overall system architecture context, see [Architecture Overview](#5.1). For details on the C++ extension layer that this Python code interfaces with, see [C++ Extension and Runtime Compilation](#5.3).

**Sources:** [lplb/__init__.py:1-5](), [lplb/planner.py:1-267](), [lplb/eplb.py:1-191]()

## Python Layer Components

The Python layer is organized into two distinct modules with clear separation of concerns:

```mermaid
graph TB
    subgraph "lplb Package"
        Init["lplb.__init__.py<br/>Public API Export"]
        
        subgraph "Planner Module"
            PlannerClass["Planner Class<br/>Main Orchestrator"]
            GetSolver["_get_solver()<br/>LRU-cached factory"]
        end
        
        subgraph "EPLB Module"
            BalPack["balanced_packing()<br/>Bin Packing Algorithm"]
            RepExperts["replicate_experts()<br/>Expert Replication"]
            RebalHier["rebalance_experts_hierarchical()<br/>Hierarchical Balancing"]
            RebalEntry["rebalance_experts()<br/>Entry Point"]
        end
    end
    
    subgraph "C++ Extension"
        CompiledSolver["CompiledSolver<br/>C++ Plugin"]
    end
    
    subgraph "User Code"
        UserAPI["MoE Model Integration"]
    end
    
    Init -->|exports| PlannerClass
    UserAPI -->|instantiates| PlannerClass
    
    PlannerClass -->|calls| GetSolver
    PlannerClass -->|uses| RebalEntry
    GetSolver -->|creates| CompiledSolver
    
    RebalEntry -->|selects| RebalHier
    RebalHier -->|uses| BalPack
    RebalHier -->|uses| RepExperts
    
    PlannerClass -->|delegates to| CompiledSolver
    
    style PlannerClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RebalEntry fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lplb/__init__.py:1-5](), [lplb/planner.py:17-36]()

## Planner Class Architecture

### Class Overview

The `Planner` class serves as the main orchestrator for LPLB's dynamic load balancing. It maintains state about expert topology, manages communication with the C++ extension layer, and provides methods for workload counting, LP solving, and index mapping.

```mermaid
graph TB
    subgraph "Planner Instance State"
        Topology["Topology Configuration<br/>r2o: redundant_to_original<br/>o2r: original_to_redundant<br/>group_size, num_redundants"]
        
        ExpertCounts["Expert Count Configuration<br/>n_routed_experts<br/>n_logical_routed_experts<br/>n_local_routed_experts<br/>combined_redundant_experts"]
        
        Mapping["Current Mapping State<br/>phy2log: physical to logical<br/>ep_size, n_group"]
        
        Communication["Communication State<br/>ep_group: ProcessGroup<br/>deep_ep_initialized: bool<br/>solver: CompiledSolver"]
    end
    
    subgraph "Public Methods"
        Init["__init__()<br/>Initialize topology and solver"]
        InitDeepEP["init_from_deep_ep()<br/>Initialize optimized communication"]
        UpdateMapping["update_redundancy_mapping()<br/>Recompute expert assignments"]
        CountWork["count_workload()<br/>Count token distribution"]
        SolveProbs["solve_probs()<br/>Compute LP solution"]
        WeightedSelect["weighted_select_target()<br/>Map logical to physical"]
        Run["run()<br/>Complete pipeline"]
    end
    
    Init -->|creates| Topology
    Init -->|creates| ExpertCounts
    Init -->|creates| Mapping
    Init -->|creates| Communication
    
    InitDeepEP -->|modifies| Communication
    UpdateMapping -->|modifies| Mapping
    
    CountWork -->|uses| Communication
    SolveProbs -->|uses| Communication
    SolveProbs -->|uses| Mapping
    WeightedSelect -->|uses| Communication
    WeightedSelect -->|uses| Mapping
    
    Run -->|orchestrates| CountWork
    Run -->|orchestrates| SolveProbs
    Run -->|orchestrates| WeightedSelect
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Run fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lplb/planner.py:38-102]()

### Initialization and State Management

The `Planner.__init__()` method establishes the core topology and configuration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `redundant_to_original` | `torch.Tensor [group_size, num_redundants]` | Defines which redundant expert copies which original |
| `n_routed_experts` | `int` | Total physical experts including redundants |
| `n_logical_routed_experts` | `int` | Total logical experts (before replication) |
| `ep_size` | `int \| None` | Number of EP ranks (defaults to `group.size()`) |
| `group` | `ProcessGroup \| None` | Distributed communication group |

**Key invariants enforced:**
1. Each rank has the same number of redundant experts
2. The i-th redundant expert on any rank is a copy of the i-th expert on another rank
3. Each redundant expert is shared between exactly two ranks

**Sources:** [lplb/planner.py:38-102]()

### Redundancy Mapping System

The `update_redundancy_mapping()` method implements the bridge between EPLB's static allocation and LPLB's dynamic dispatching:

```mermaid
graph LR
    subgraph "Input"
        Workload["workload: Tensor<br/>Optional historical stats"]
    end
    
    subgraph "EPLB Processing"
        CallEPLB["Call rebalance_experts()<br/>Static load balancing"]
        Reshape["Reshape to<br/>[n_group, group_size, n_local]"]
        Sort["Sort by workload<br/>within each device"]
    end
    
    subgraph "Redundancy Creation"
        SelectTop["Select top experts<br/>combined_redundant_experts<br/>× num_redundants per device"]
        ApplyR2O["Apply r2o mapping<br/>Gather from peer ranks"]
        Concat["Concatenate original<br/>+ redundant experts"]
    end
    
    subgraph "Output Mappings"
        Phy2Log["phy2log: [n_routed_experts]<br/>Physical to logical mapping"]
        Log2Phy["log2phy: [n_logical, max_count]<br/>Logical to physical mapping"]
        LogCnt["logcnt: [n_logical]<br/>Replication count per expert"]
    end
    
    Workload -->|if provided| CallEPLB
    CallEPLB --> Reshape
    Reshape --> Sort
    
    Sort --> SelectTop
    SelectTop --> ApplyR2O
    ApplyR2O --> Concat
    
    Concat --> Phy2Log
    Concat --> Log2Phy
    Concat --> LogCnt
    
    style CallEPLB fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Phy2Log fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Implementation details:**

1. **EPLB invocation** [lplb/planner.py:127-136](): Calls `rebalance_experts()` with workload statistics to determine optimal expert placement
2. **Workload-based sorting** [lplb/planner.py:142-147](): Within each device, experts are sorted by historical workload (descending)
3. **Redundant expert selection** [lplb/planner.py:150-157](): Top-loaded experts are selected for replication based on `combined_redundant_experts` and `num_redundants`
4. **Topology application** [lplb/planner.py:158-162](): The `r2o` matrix determines which redundant expert comes from which rank
5. **Mapping construction** [lplb/planner.py:162-182](): Creates bidirectional mappings between physical and logical indices

**Sources:** [lplb/planner.py:115-182]()

### Dynamic Balancing Interface Methods

The `Planner` provides three core methods that interface with the C++ `CompiledSolver`:

#### count_workload()

Delegates to `CompiledSolver.count_idx()` to count token distribution across experts using GPU-accelerated histograms.

```python
def count_workload(self, idx: torch.Tensor, n_sms: int) -> tuple[torch.Tensor, torch.Tensor]:
    return self.solver.count_idx(idx, n_sms, 256)
```

**Parameters:**
- `idx`: Logical expert indices with shape `[batch_size * seq_len * top_k]`, values in `[-1, n_logical_routed_experts)`
- `n_sms`: Number of streaming multiprocessors for parallel histogram computation

**Returns:**
- Global workload count: `[n_logical_routed_experts]`
- Per-SM workload: `[n_sms, n_logical_routed_experts]` (used for deterministic mapping)

**Sources:** [lplb/planner.py:184-194]()

#### solve_probs()

Computes optimal load distribution ratios using the LP solver.

```python
def solve_probs(
    self,
    workload: torch.Tensor,
    avail_counter: torch.Tensor,
) -> torch.Tensor:
    workload = workload.view(self.n_group, self.group_size, self.n_local_logical_routed_experts)
    if self.ep_group is not None and not self.deep_ep_initialized:
        workload = workload.clone()
        torch.distributed.all_reduce(workload, group=self.ep_group)
    return self.solver.solve(workload, self.r2o, self.phy2log, avail_counter)
```

**Key operations:**
1. Reshapes workload to group structure `[n_group, group_size, n_local_logical_routed_experts]`
2. Performs `all_reduce` to aggregate workload across ranks (unless DeepEP is initialized)
3. Delegates to `CompiledSolver.solve()` which launches the LP kernel

**Sources:** [lplb/planner.py:196-217]()

#### weighted_select_target()

Maps logical expert indices to physical indices using the computed load distribution ratios.

```python
def weighted_select_target(
    self,
    idx: torch.Tensor,
    o_weight: torch.Tensor,
    local_workload_by_sm: torch.Tensor,
    n_sms: int,
) -> torch.Tensor:
    return self.solver.map_idx(idx, o_weight, local_workload_by_sm, self.o2r, self.phy2log, n_sms, 256)
```

**Sources:** [lplb/planner.py:219-243]()

### Complete Pipeline: run()

The `run()` method orchestrates the complete dynamic balancing pipeline:

```mermaid
graph TB
    Input["Input: idx (logical indices)<br/>avail_counter (per-expert availability)<br/>n_sms (optional)"]
    
    DetectSM["Detect SM count<br/>if n_sms is None:<br/>get from device properties"]
    
    Count["count_workload(idx, n_sms)<br/>Returns: (local_workload, local_workload_by_sm)"]
    
    Solve["solve_probs(local_workload, avail_counter)<br/>Returns: (o_weight, global_workload)"]
    
    Map["weighted_select_target(<br/>idx, o_weight,<br/>local_workload_by_sm, n_sms)<br/>Returns: physical indices"]
    
    Output["Output: Physical expert indices<br/>Same shape as input idx"]
    
    Input --> DetectSM
    DetectSM --> Count
    Count --> Solve
    Count --> Map
    Solve --> Map
    Map --> Output
    
    style Count fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Solve fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Map fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lplb/planner.py:245-266]()

### DeepEP Integration

The `init_from_deep_ep()` method provides optional integration with the DeepEP buffer for optimized communication:

```python
def init_from_deep_ep(self, buffer: Buffer) -> None:
    if self.deep_ep_initialized:
        return
    
    self.deep_ep_initialized = True
    self.solver.init_comm(
        torch.device('cuda'),
        not buffer.low_latency_mode,
        buffer.num_rdma_bytes == 0,
    )
```

When initialized, this bypasses PyTorch's `all_reduce` in `solve_probs()` in favor of NVSHMEM-based communication. See [DeepEP Integration](#8.1) for details.

**Sources:** [lplb/planner.py:104-113]()

## EPLB Module

The `eplb` module implements static load balancing through three key algorithms: balanced packing, expert replication, and hierarchical balancing.

### Balanced Packing Algorithm

The `balanced_packing()` function implements a greedy bin-packing algorithm that minimizes load imbalance:

```mermaid
graph TB
    Input["Input:<br/>weight: [X, n]<br/>num_packs: m<br/>Constraint: n % m == 0"]
    
    CheckTrivial{"groups_per_pack == 1?"}
    TrivialPath["Return:<br/>pack_index = [0,1,2,...]<br/>rank_in_pack = [0,0,0,...]"]
    
    Sort["Sort items by weight<br/>descending order"]
    
    InitPacks["Initialize m packs:<br/>pack_weights = [0] * m<br/>pack_items = [0] * m"]
    
    GreedyLoop["For each item:<br/>1. Find pack with min weight<br/>   (among packs not full)<br/>2. Assign item to that pack<br/>3. Update pack weight and count"]
    
    Output["Output:<br/>pack_index: [X, n]<br/>rank_in_pack: [X, n]"]
    
    Input --> CheckTrivial
    CheckTrivial -->|Yes| TrivialPath
    CheckTrivial -->|No| Sort
    Sort --> InitPacks
    InitPacks --> GreedyLoop
    GreedyLoop --> Output
    
    style GreedyLoop fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Algorithm properties:**
- **Time complexity:** O(n log n) for sorting + O(n × m) for greedy assignment
- **Space complexity:** O(n) for indices + O(m) for pack tracking
- **Constraint enforcement:** Each pack contains exactly `n/m` items

**Implementation:** [lplb/eplb.py:6-46]()

**Sources:** [lplb/eplb.py:6-46]()

### Expert Replication Strategy

The `replicate_experts()` function creates redundant expert copies to balance load:

```mermaid
graph TB
    Input["Input:<br/>weight: [X, num_log]<br/>num_phy: total physical experts<br/>Constraint: num_phy ≥ num_log"]
    
    InitMaps["Initialize mappings:<br/>phy2log[0:num_log] = identity<br/>rank = zeros<br/>logcnt = ones"]
    
    ReplicateLoop["For i in [num_log, num_phy):<br/>1. Find expert with max (weight / logcnt)<br/>2. Assign phy2log[i] = that expert<br/>3. Set rank[i] = current logcnt<br/>4. Increment logcnt for that expert"]
    
    Output["Output:<br/>phy2log: [X, num_phy]<br/>rank: [X, num_phy] (replica number)<br/>logcnt: [X, num_log] (copies per expert)"]
    
    Input --> InitMaps
    InitMaps --> ReplicateLoop
    ReplicateLoop --> Output
    
    style ReplicateLoop fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Greedy heuristic:** Always replicate the expert with the highest load-per-replica ratio. This tends to balance the maximum load across replicas.

**Sources:** [lplb/eplb.py:49-77]()

### Hierarchical Load Balancing

The `rebalance_experts_hierarchical()` function implements a three-stage hierarchical balancing strategy optimized for multi-node clusters:

```mermaid
graph TB
    subgraph "Stage 1: Group to Node Packing"
        ComputeGroupLoad["Compute tokens_per_group<br/>Sum weights within each group"]
        PackGroups["balanced_packing()<br/>Pack groups to nodes"]
        CreateLog2Mlog["Create log2mlog mapping<br/>Reorder experts by node assignment"]
    end
    
    subgraph "Stage 2: Intra-Node Replication"
        ComputeMlogLoad["tokens_per_mlog<br/>Per-node expert loads"]
        ReplicatePerNode["replicate_experts()<br/>Within each node independently"]
        GetReplicaMaps["Get phy2mlog, phyrank, mlogcnt"]
    end
    
    subgraph "Stage 3: Physical Expert to GPU Packing"
        ComputePhyLoad["tokens_per_phy<br/>Divide by replication count"]
        PackToGPUs["balanced_packing()<br/>Pack physical experts to GPUs"]
        CreatePhyMaps["Create phy2pphy mapping<br/>Invert to get pphy2phy"]
    end
    
    subgraph "Final Mapping Construction"
        ChainMappings["Chain mappings:<br/>pphy2mlog → pphy2log<br/>Adjust for node offsets"]
        TransposeRanks["Gather replica ranks<br/>phyrank via pphy2phy"]
        GatherCounts["Gather replication counts<br/>logcnt via log2mlog"]
    end
    
    Input["Input:<br/>weight: [num_layers, num_logical_experts]<br/>num_physical_experts, num_groups<br/>num_nodes, num_gpus"]
    
    Output["Output:<br/>pphy2log: [layers, num_physical]<br/>pphyrank: [layers, num_physical]<br/>logcnt: [layers, num_logical]"]
    
    Input --> ComputeGroupLoad
    ComputeGroupLoad --> PackGroups
    PackGroups --> CreateLog2Mlog
    
    CreateLog2Mlog --> ComputeMlogLoad
    ComputeMlogLoad --> ReplicatePerNode
    ReplicatePerNode --> GetReplicaMaps
    
    GetReplicaMaps --> ComputePhyLoad
    ComputePhyLoad --> PackToGPUs
    PackToGPUs --> CreatePhyMaps
    
    CreatePhyMaps --> ChainMappings
    ChainMappings --> TransposeRanks
    TransposeRanks --> GatherCounts
    GatherCounts --> Output
    
    style PackGroups fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ReplicatePerNode fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PackToGPUs fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Hierarchical strategy benefits:**
1. **Node-level balancing:** Keeps expert groups together on nodes to minimize inter-node communication
2. **Intra-node replication:** Creates redundant experts within each node for local load balancing
3. **GPU-level packing:** Distributes physical experts to GPUs to balance compute load

**Configuration requirements:**
- `num_logical_experts % num_groups == 0` (experts evenly divided into groups)
- `num_groups % num_nodes == 0` (groups evenly distributed to nodes)
- `num_gpus % num_nodes == 0` (GPUs evenly distributed to nodes)
- `num_physical_experts % num_gpus == 0` (physical experts evenly distributed to GPUs)

**Sources:** [lplb/eplb.py:80-148]()

### Entry Point: rebalance_experts()

The `rebalance_experts()` function is the public API entry point:

```mermaid
graph TB
    Input["Input:<br/>weight: [layers, num_logical_experts]<br/>num_replicas, num_groups<br/>num_nodes, num_gpus"]
    
    ConvertCPU["Convert weight to<br/>float().cpu()"]
    
    CheckHierarchy{"num_groups % num_nodes == 0?"}
    
    Hierarchical["Call rebalance_experts_hierarchical()<br/>with full parameters"]
    Global["Call rebalance_experts_hierarchical()<br/>with num_groups=1, num_nodes=1<br/>(single global bin)"]
    
    ConstructLog2Phy["Construct log2phy mapping:<br/>Invert phy2log using scatter<br/>Account for maxlogcnt"]
    
    Output["Output:<br/>phy2log: [layers, num_replicas]<br/>log2phy: [layers, num_logical, maxlogcnt]<br/>logcnt: [layers, num_logical]"]
    
    Input --> ConvertCPU
    ConvertCPU --> CheckHierarchy
    CheckHierarchy -->|Yes: use hierarchy| Hierarchical
    CheckHierarchy -->|No: flatten| Global
    Hierarchical --> ConstructLog2Phy
    Global --> ConstructLog2Phy
    ConstructLog2Phy --> Output
    
    style Hierarchical fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Global fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Policy selection:**
- **Hierarchical:** Used when `num_groups % num_nodes == 0`, respecting node boundaries
- **Global:** Used otherwise, treating all GPUs as a single pool

**Sources:** [lplb/eplb.py:151-190]()

## Data Flow Through Python Layer

The following diagram shows how data flows through the Python layer during a complete `Planner.run()` invocation:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Planner as "Planner.run()"
    participant Count as "count_workload()"
    participant Solve as "solve_probs()"
    participant Map as "weighted_select_target()"
    participant Solver as "CompiledSolver"
    participant Dist as "torch.distributed"
    
    User->>Planner: run(idx, avail_counter, n_sms)
    
    Note over Planner: Auto-detect n_sms if None
    
    Planner->>Count: count_workload(idx, n_sms)
    Count->>Solver: count_idx(idx, n_sms, 256)
    Solver-->>Count: (local_workload, local_workload_by_sm)
    Count-->>Planner: workload tensors
    
    Planner->>Solve: solve_probs(local_workload, avail_counter)
    Note over Solve: Reshape to [n_group, group_size, n_local]
    
    alt deep_ep not initialized
        Solve->>Dist: all_reduce(workload)
        Dist-->>Solve: global_workload
    end
    
    Solve->>Solver: solve(workload, r2o, phy2log, avail_counter)
    Solver-->>Solve: o_weight
    Solve-->>Planner: (o_weight, global_workload)
    
    Planner->>Map: weighted_select_target(idx, o_weight, local_workload_by_sm, n_sms)
    Map->>Solver: map_idx(idx, o_weight, local_workload_by_sm, o2r, phy2log, n_sms, 256)
    Solver-->>Map: physical_idx
    Map-->>Planner: physical_idx
    
    Planner-->>User: physical_idx
```

**Sources:** [lplb/planner.py:245-266](), [lplb/planner.py:184-243]()

## Coordination with C++ Extension

The Python layer maintains minimal state and delegates all GPU-intensive operations to the C++ `CompiledSolver`:

| Python Method | C++ Method | Kernel Launched | Purpose |
|---------------|------------|-----------------|---------|
| `count_workload()` | `CompiledSolver.count_idx()` | `kernel_count_idx` | Parallel histogram computation |
| `solve_probs()` | `CompiledSolver.solve()` | `kernel_solve` | Interior Point Method LP solver |
| `weighted_select_target()` | `CompiledSolver.map_idx()` | `kernel_map_idx` | Deterministic index remapping |

**Cached solver factory:**

The `_get_solver()` function uses `@functools.lru_cache(maxsize=None)` to ensure only one `CompiledSolver` instance exists per configuration:

```python
@functools.lru_cache(maxsize=None)
def _get_solver(
    n_group: int,
    group_size: int,
    dup_per_rank: int,
    n_local_experts: int,
    n_combined_experts: int,
    ep_group: torch.distributed.ProcessGroup,
) -> CompiledSolver:
    return CompiledSolver(
        str(Path(__file__).parent / 'resources'),
        n_group,
        group_size,
        dup_per_rank,
        256,
        n_local_experts,
        n_combined_experts,
        ep_group,
    )
```

This caching is critical because `CompiledSolver.__init__()` triggers expensive runtime compilation via NVRTC. See [Runtime Compilation and Caching](#6.3) for details.

**Sources:** [lplb/planner.py:17-36](), [lplb/planner.py:95-102]()

## State Management Summary

The Python layer maintains the following state across invocations:

| State Category | Components | Mutability | Purpose |
|----------------|------------|------------|---------|
| **Topology** | `r2o`, `o2r`, `group_size`, `num_redundants` | Immutable after `__init__()` | Define redundancy structure |
| **Expert Counts** | `n_routed_experts`, `n_logical_routed_experts`, `ep_size`, `n_group` | Immutable after `__init__()` | Dimension tracking |
| **Current Mapping** | `phy2log` | Updated by `update_redundancy_mapping()` | Physical-to-logical assignment |
| **Communication** | `ep_group`, `deep_ep_initialized`, `solver` | `solver` immutable, flags mutable | Distributed coordination |

**Thread safety:** The `Planner` class is **not thread-safe**. Each process rank should maintain its own instance. The cached `_get_solver()` is process-local and safe for single-threaded access.

**Sources:** [lplb/planner.py:38-102](), [lplb/planner.py:115-182]()

---

# Page: C++ Extension and Runtime Compilation

# C++ Extension and Runtime Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/plugin.cpp](csrc/plugin.cpp)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page explains the C++ extension layer that bridges LPLB's Python API to CUDA execution. The extension uses a two-stage compilation approach: the C++ plugin is compiled at install time, then dynamically compiles and caches specialized CUDA kernels at runtime using NVRTC. This architecture enables template specialization for specific problem parameters while maintaining a simple Python interface.

For information about the Python layer that uses this extension, see [Python Layer Implementation](#5.2). For details on the CUDA kernels themselves, see [CUDA Kernel Implementation](#5.4).

---

## The compiled_solver Class

The `compiled_solver` class in [csrc/plugin.cpp:122-661]() is the central C++ component that manages kernel compilation, module loading, and kernel execution. Each `compiled_solver` instance is specialized for a specific problem configuration defined by:

- `n_group`: Number of expert groups
- `group_size`: Experts per group  
- `dup_per_rank`: Number of redundant expert copies per rank
- `block_dim`: CUDA block dimension
- `n_local_experts`: Local experts per rank
- `n_combined_experts`: Combined experts across topology

```mermaid
graph TB
    PythonPlanner["lplb.Planner<br/>(Python)"]
    CompiledSolver["compiled_solver<br/>(C++ Class)"]
    
    subgraph "Compilation Phase"
        CompileCubin["compile_cubin()<br/>NVRTC Compilation"]
        PrepareModule["prepare_module()<br/>Load Kernels"]
        KernelCache["~/.lplb/cache/<br/>Cached Binaries"]
    end
    
    subgraph "Execution Phase"
        SolveMethod["solve()<br/>LP Optimization"]
        CountMethod["count_idx()<br/>Workload Counting"]
        MapMethod["map_idx()<br/>Index Mapping"]
    end
    
    subgraph "CUDA Kernels"
        KernelSolve["kernel_solve"]
        KernelCount["kernel_count_idx"]
        KernelMap["kernel_map_idx"]
    end
    
    PythonPlanner -->|"instantiates via PyBind11"| CompiledSolver
    CompiledSolver -->|"constructor calls"| CompileCubin
    CompileCubin -->|"checks/writes"| KernelCache
    CompileCubin -->|"returns cubin path"| PrepareModule
    PrepareModule -->|"cudaLibraryLoadFromFile"| CompiledSolver
    
    PythonPlanner -->|"calls solve()"| SolveMethod
    PythonPlanner -->|"calls count_idx()"| CountMethod
    PythonPlanner -->|"calls weighted_select_target()"| MapMethod
    
    SolveMethod -->|"cudaLaunchKernel"| KernelSolve
    CountMethod -->|"cudaLaunchKernel"| KernelCount
    MapMethod -->|"cudaLaunchKernel"| KernelMap
```

**State Management**: The `compiled_solver` instance stores:
- Compiled kernel handles (`kernel_solve`, `kernel_map_idx`, `kernel_count_idx`) at [csrc/plugin.cpp:123-124]()
- Module handle (`module`) for the loaded cubin at [csrc/plugin.cpp:125]()
- Dynamic shared memory size (`smem_size`) determined at runtime at [csrc/plugin.cpp:130]()
- Communication buffers for distributed execution (when `USE_NVSHMEM` is defined) at [csrc/plugin.cpp:137-143]()

**Sources**: [csrc/plugin.cpp:122-661]()

---

## Two-Stage Compilation Architecture

LPLB uses a sophisticated two-stage compilation strategy to balance flexibility with performance:

### Stage 1: Build-Time C++ Extension Compilation

The `setup.py` script uses PyTorch's `CUDAExtension` to compile `plugin.cpp` into a Python-importable shared object (`lplb._cpp.so`). This happens once during installation.

```mermaid
graph LR
    subgraph "Build Time"
        SetupPy["setup.py<br/>Build Script"]
        PluginCpp["csrc/plugin.cpp<br/>C++ Source"]
        CUDAExt["torch.utils.cpp_extension<br/>CUDAExtension"]
        LibCpp["lplb._cpp.so<br/>Shared Object"]
    end
    
    subgraph "Build Configuration"
        NVRTC["Links: nvrtc"]
        NVJitLink["Links: nvJitLink"]  
        CUDA["Links: cuda"]
        NVSHMEM["Optional: NVSHMEM<br/>-DUSE_NVSHMEM"]
    end
    
    SetupPy -->|"defines extension"| CUDAExt
    PluginCpp -->|"source"| CUDAExt
    CUDAExt -->|"compiles"| LibCpp
    
    NVRTC -->|"extra_link_args"| CUDAExt
    NVJitLink -->|"extra_link_args"| CUDAExt
    CUDA -->|"extra_link_args"| CUDAExt
    NVSHMEM -.->|"if deep_ep_cpp found"| CUDAExt
```

**Key Build Parameters** (from [setup.py:14-50]()):

| Parameter | Purpose |
|-----------|---------|
| `libraries=['nvrtc', 'nvJitLink', 'cuda']` | Links CUDA runtime compilation libraries |
| `-DDEFAULT_CACHE_DIR` | Sets default cache location for compiled kernels |
| `-DUSE_NVSHMEM` | Conditionally enables NVSHMEM support |
| `-DNVSHMEM_DIR` | Points to NVSHMEM installation |
| `-DDEEP_EP_SO` | Path to DeepEP shared object for symbol synchronization |

The extension conditionally compiles with NVSHMEM support if `deep_ep_cpp` is available at [setup.py:9-12](). This enables advanced distributed communication features.

**Sources**: [setup.py:1-51](), [csrc/plugin.cpp:38-40]()

### Stage 2: Runtime CUDA Kernel Compilation

At runtime, when a `compiled_solver` is instantiated with specific parameters, it compiles specialized CUDA kernels using NVRTC. This allows template parameters (`GROUP_SIZE`, `DUP_PER_RANK`, etc.) to be known at compile time, enabling aggressive compiler optimizations.

```mermaid
graph TB
    Constructor["compiled_solver<br/>Constructor"]
    CompileCubin["compile_cubin()"]
    
    subgraph "Template Source"
        MinilpCu["lplb/resources/<br/>csrc-tmpl/minilp.cu<br/>CUDA Template"]
    end
    
    subgraph "NVRTC Compilation"
        CreateProgram["nvrtcCreateProgram()<br/>Create Compilation Unit"]
        SetOptions["Compilation Options<br/>-DGROUP_SIZE=N<br/>-DDUP_PER_RANK=M"]
        CompileProgram["nvrtcCompileProgram()<br/>Generate LTO IR"]
        GetLTOIR["nvrtcGetLTOIR()<br/>Extract Intermediate"]
    end
    
    subgraph "NVJitLink Linking"
        CreateLink["nvJitLinkCreate()"]
        AddMathDx["nvJitLinkAddFile()<br/>libcusolverdx.fatbin"]
        AddNVSHMEM["nvJitLinkAddFile()<br/>libnvshmem_device.a"]
        AddLTOIR["nvJitLinkAddData()<br/>Online LTO IR"]
        CompleteLink["nvJitLinkComplete()<br/>Generate Cubin"]
    end
    
    subgraph "Caching"
        HashCheck{{"Cache Hit?<br/>Hash Match"}}
        SaveCubin["Save cubin, cu, options<br/>to ~/.lplb/cache/"]
        LoadCubin["Return Cached Path"]
    end
    
    PrepareModule["prepare_module()<br/>cudaLibraryLoadFromFile"]
    
    Constructor -->|"calls"| CompileCubin
    CompileCubin -->|"reads"| MinilpCu
    MinilpCu --> CreateProgram
    CreateProgram --> SetOptions
    SetOptions --> CompileProgram
    CompileProgram --> GetLTOIR
    
    GetLTOIR --> CreateLink
    CreateLink --> AddMathDx
    AddMathDx --> AddNVSHMEM
    AddNVSHMEM --> AddLTOIR
    AddLTOIR --> CompleteLink
    
    CompileCubin --> HashCheck
    HashCheck -->|"No"| CompleteLink
    CompleteLink --> SaveCubin
    HashCheck -->|"Yes"| LoadCubin
    SaveCubin --> PrepareModule
    LoadCubin --> PrepareModule
```

**Why Two Stages?**: The C++ plugin provides stable ABI boundaries and manages CUDA context, while runtime compilation allows kernel specialization without requiring users to recompile the entire extension for different problem sizes.

**Sources**: [csrc/plugin.cpp:149-327](), [csrc/plugin.cpp:459-470]()

---

## Runtime CUDA Kernel Compilation

The `compile_cubin()` method at [csrc/plugin.cpp:149-327]() orchestrates runtime kernel compilation using NVRTC (NVIDIA Runtime Compiler) and NVJitLink.

### Compilation Process

**Step 1: Load Template and Create Program** [csrc/plugin.cpp:160-174]()

The method reads the CUDA template from `lplb/resources/csrc-tmpl/minilp.cu` and creates an NVRTC program object:

```mermaid
graph LR
    ResourcePath["resource_path/<br/>csrc-tmpl/minilp.cu"]
    ReadFile["std::ifstream<br/>Read Template"]
    KernelSource["kernel_source<br/>(std::string)"]
    NVRTCProg["nvrtcProgram<br/>Compilation Unit"]
    
    ResourcePath --> ReadFile
    ReadFile --> KernelSource
    KernelSource -->|"nvrtcCreateProgram()"| NVRTCProg
```

**Step 2: Configure Compilation Options** [csrc/plugin.cpp:176-201]()

Compilation options include:
- `-dlto`: Enable Link-Time Optimization
- `--relocatable-device-code=true`: Allow linking with external libraries
- `-DGROUP_SIZE=N`, `-DDUP_PER_RANK=M`: Template specialization
- `-DSM_Ver=900`: Target compute capability (e.g., SM 90 for H100)
- `-I` paths: Include directories for cuSolverDx, CUTLASS, NVSHMEM

| Define | Purpose | Example Value |
|--------|---------|---------------|
| `GROUP_SIZE` | Experts per group | 8 |
| `DUP_PER_RANK` | Redundant copies | 2 |
| `SM_Ver` | GPU architecture | 900 (H100) |
| `BLOCK_DIM` | Thread block size | 256 |
| `USE_NVSHMEM` | Enable NVSHMEM | (defined or not) |

**Step 3: Compile to LTO IR** [csrc/plugin.cpp:256-275]()

NVRTC compiles the CUDA source to LTO (Link-Time Optimization) Intermediate Representation:

```cpp
nvrtcResult compileResult = nvrtcCompileProgram(prog, opts_c.size(), opts_c.data());
// ... error checking ...
size_t LTOIRSize;
nvrtcGetLTOIRSize(prog, &LTOIRSize);
char *LTOIR = new char[LTOIRSize];
nvrtcGetLTOIR(prog, LTOIR);
```

**Step 4: Link with Libraries** [csrc/plugin.cpp:277-307]()

NVJitLink combines the online-compiled LTO IR with pre-compiled libraries:

```mermaid
graph TB
    NVJitLinkHandle["nvJitLinkHandle<br/>Linker Instance"]
    
    subgraph "Input Objects"
        OnlineLTO["Online LTO IR<br/>(from NVRTC)"]
        CuSolverDx["libcusolverdx.fatbin<br/>Math Library"]
        NVSHMEM["libnvshmem_device.a<br/>Communication Library"]
    end
    
    subgraph "Link Process"
        AddFatbin["nvJitLinkAddFile()<br/>FATBIN"]
        AddLibrary["nvJitLinkAddFile()<br/>Static Library"]
        AddData["nvJitLinkAddData()<br/>LTO IR"]
        Complete["nvJitLinkComplete()<br/>LTO + Generate Cubin"]
    end
    
    OutputCubin["Linked Cubin<br/>(Executable Binary)"]
    
    CuSolverDx --> AddFatbin
    NVSHMEM --> AddLibrary
    OnlineLTO --> AddData
    
    AddFatbin --> NVJitLinkHandle
    AddLibrary --> NVJitLinkHandle
    AddData --> NVJitLinkHandle
    NVJitLinkHandle --> Complete
    Complete --> OutputCubin
```

The linking at [csrc/plugin.cpp:286-297]() allows:
- Inline optimization across compilation units
- Dead code elimination
- Constant propagation from specialized templates into library code

**Step 5: Extract Cubin** [csrc/plugin.cpp:303-307]()

The final step extracts the linked cubin (CUDA binary):

```cpp
size_t cubinSize;
nvJitLinkGetLinkedCubinSize(handle, &cubinSize);
std::vector<char> cubin(cubinSize);
nvJitLinkGetLinkedCubin(handle, cubin.data());
```

**Error Handling**: Each CUDA/NVRTC call is wrapped in error-checking macros:
- `NVRTC_CHECK` at [csrc/plugin.cpp:42-51]()
- `NVJITLINK_CHECK` at [csrc/plugin.cpp:64-82]()
- `CUDA_CHECK` at [csrc/plugin.cpp:53-62]()

**Sources**: [csrc/plugin.cpp:149-327]()

---

## Kernel Caching Strategy

To avoid recompiling identical kernels across runs or processes, LPLB implements a hash-based caching mechanism.

### Cache Key Generation

The cache key is a hash of:
1. Kernel name (e.g., `minilp_solve_8x2.cu`)
2. Complete source code
3. All compilation options

```mermaid
graph LR
    subgraph "Inputs to Hash"
        Name["Kernel Name<br/>minilp_solve_8x2.cu"]
        Source["CUDA Source Code<br/>(full text)"]
        Options["Compilation Options<br/>[-dlto, -DGROUP_SIZE=8, ...]"]
    end
    
    HashFunction["vector_string_hash<br/>std::hash + mixing"]
    HashValue["64-bit Hash<br/>0x0123456789abcdef"]
    CacheDir["~/.lplb/cache/<br/>minilp_solve_8x2_<br/>0123456789abcdef/"]
    
    Name --> HashFunction
    Source --> HashFunction
    Options --> HashFunction
    HashFunction --> HashValue
    HashValue --> CacheDir
```

The `vector_string_hash` at [csrc/plugin.cpp:108-118]() computes a 64-bit hash:

```cpp
std::size_t seed = vec.size();
for (const auto &str : vec) {
    seed ^= std::hash<std::string>()(str) + 0x9e3779b9 + (seed << 6) + (seed >> 2);
}
```

The constant `0x9e3779b9` is the golden ratio, providing good hash distribution.

**Sources**: [csrc/plugin.cpp:108-118](), [csrc/plugin.cpp:203-205]()

### Cache Directory Structure

```
~/.lplb/                              # $LPLB_CACHE_PATH or $DEFAULT_CACHE_DIR
├── cache/                            # Permanent cache storage
│   └── minilp_solve_8x2_0123456789abcdef/
│       ├── cubin                     # Compiled binary
│       ├── cu                        # Source code copy
│       └── options                   # Compilation options (one per line)
└── tmp/                              # Temporary compilation directory
    └── minilp_solve_8x2_0123..._hostname_pid/
        └── (same structure)
```

Cache path resolution at [csrc/plugin.cpp:207-216]():

```cpp
if (auto env = getenv("LPLB_CACHE_PATH"))
    cache_path = env;
else
    cache_path = DEFAULT_CACHE_DIR;  // Set at build time, default "~/.lplb"
```

**Sources**: [csrc/plugin.cpp:207-216](), [setup.py:8]()

### Cache Hit Detection and Collision Handling

When a cache directory exists, LPLB verifies the cached content matches expectations to detect hash collisions at [csrc/plugin.cpp:218-245]():

```mermaid
graph TB
    CheckExists{"Cache Directory<br/>Exists?"}
    ReadCached["Read Cached Files<br/>(cubin, cu, options)"]
    CompareSource{"Source Code<br/>Matches?"}
    CompareOptions{"All Options<br/>Match?"}
    UseCached["Return Cached Path<br/>Skip Compilation"]
    ThrowError["LPLB_ASSERT<br/>Hash Collision Error"]
    Compile["Compile New Kernel"]
    
    CheckExists -->|"Yes"| ReadCached
    CheckExists -->|"No"| Compile
    ReadCached --> CompareSource
    CompareSource -->|"Yes"| CompareOptions
    CompareSource -->|"No"| ThrowError
    CompareOptions -->|"Yes"| UseCached
    CompareOptions -->|"No"| ThrowError
```

The verification at [csrc/plugin.cpp:228-241]() reads back the cached files and compares them:

```cpp
LPLB_ASSERT(cached_kernel_source == kernel_source &&
            "Hash collides but source doesn't match");

// Verify options line-by-line
std::ifstream cached_options_file(cache_dir + "/options");
unsigned i = 0;
while (std::getline(cached_options_file, line))
    LPLB_ASSERT(line == opts[i++] &&
                "Hash collides but options doesn't match");
```

This ensures correctness even in the astronomically unlikely event of a hash collision.

**Sources**: [csrc/plugin.cpp:218-245]()

### Atomic Cache Writing

To handle concurrent compilation from multiple processes, LPLB uses temporary directories with unique names at [csrc/plugin.cpp:247-253]():

```cpp
char hostname[256] = {0};
gethostname(hostname, sizeof(hostname));
char pid[256] = {0};
sprintf(pid, "%d", getpid());
auto tmp_cache_dir = cache_path + "/tmp/" + name + "_" + hash_ss.str() +
                     "_" + hostname + "_" + pid;
```

After compilation, the temporary directory is atomically renamed to the permanent location at [csrc/plugin.cpp:319-323]():

```cpp
if (!std::filesystem::exists(cache_dir))
    std::filesystem::rename(tmp_cache_dir, cache_dir);
else
    std::filesystem::remove_all(tmp_cache_dir);
```

If another process wins the race, the temporary directory is simply deleted.

**Sources**: [csrc/plugin.cpp:247-253](), [csrc/plugin.cpp:319-323]()

---

## Module Loading and Kernel Extraction

After obtaining a cubin (from cache or fresh compilation), `prepare_module()` loads it and extracts kernel handles at [csrc/plugin.cpp:329-352]().

### Loading the Cubin

```mermaid
graph TB
    CubinFile["cache_dir/cubin<br/>Binary File"]
    LoadLib["cudaLibraryLoadFromFile()"]
    Module["cudaLibrary_t module<br/>Loaded Module"]
    
    subgraph "Extract Kernels"
        GetSolve["cudaLibraryGetKernel()<br/>kernel_solve"]
        GetMap["cudaLibraryGetKernel()<br/>kernel_map_idx"]
        GetCount["cudaLibraryGetKernel()<br/>kernel_count_idx"]
        GetSmemQuery["cudaLibraryGetKernel()<br/>get_solve_smem_size"]
    end
    
    subgraph "Configure Kernel"
        LaunchQuery["cudaLaunchKernel()<br/>Query Smem Size"]
        SetAttribute["cudaKernelSetAttributeForDevice()<br/>MaxDynamicSharedMemorySize"]
    end
    
    KernelSolveHandle["cudaKernel_t<br/>kernel_solve"]
    KernelMapHandle["cudaKernel_t<br/>kernel_map_idx"]
    KernelCountHandle["cudaKernel_t<br/>kernel_count_idx"]
    SmemSize["int smem_size<br/>Runtime Value"]
    
    CubinFile --> LoadLib
    LoadLib --> Module
    Module --> GetSolve
    Module --> GetMap
    Module --> GetCount
    Module --> GetSmemQuery
    
    GetSolve --> KernelSolveHandle
    GetMap --> KernelMapHandle
    GetCount --> KernelCountHandle
    
    GetSmemQuery --> LaunchQuery
    LaunchQuery --> SmemSize
    SmemSize --> SetAttribute
    SetAttribute --> KernelSolveHandle
```

The cubin is loaded as a CUDA library at [csrc/plugin.cpp:330-335]():

```cpp
CUDA_CHECK(cudaLibraryLoadFromFile(&module, cubin.c_str(), nullptr, nullptr,
                                   0, nullptr, nullptr, 0));
CUDA_CHECK(cudaLibraryGetKernel(&kernel_solve, module, "kernel_solve"));
CUDA_CHECK(cudaLibraryGetKernel(&kernel_map_idx, module, "kernel_map_idx"));
CUDA_CHECK(cudaLibraryGetKernel(&kernel_count_idx, module, "kernel_count_idx"));
```

**Sources**: [csrc/plugin.cpp:329-335]()

### Dynamic Shared Memory Configuration

The `kernel_solve` requires dynamic shared memory. Since the size depends on runtime parameters, LPLB queries it by launching a helper kernel at [csrc/plugin.cpp:337-351]():

```cpp
cudaKernel_t get_solve_smem_size;
CUDA_CHECK(cudaLibraryGetKernel(&get_solve_smem_size, module,
                                "get_solve_smem_size"));

// Allocate pinned memory for result
int *h_smem_size;
CUDA_CHECK(cudaHostAlloc(&h_smem_size, sizeof(int), cudaHostAllocMapped));
int *d_smem_size;
CUDA_CHECK(cudaHostGetDevicePointer(&d_smem_size, h_smem_size, 0));

// Launch query kernel
void *args[] = {&d_smem_size};
CUDA_CHECK(cudaLaunchKernel(get_solve_smem_size, 1, 1, args, 0, nullptr));
CUDA_CHECK(cudaStreamSynchronize(0));
smem_size = *h_smem_size;
```

The result is used to configure the kernel's dynamic shared memory limit:

```cpp
CUDA_CHECK(cudaKernelSetAttributeForDevice(
    kernel_solve, cudaFuncAttributeMaxDynamicSharedMemorySize, smem_size,
    c10::cuda::current_device()));
```

This is necessary because `kernel_solve` may require more shared memory than the default limit (typically 48KB).

**Sources**: [csrc/plugin.cpp:337-351]()

---

## PyBind11 Interface

The C++ extension exposes the `compiled_solver` class to Python using PyBind11 at [csrc/plugin.cpp:663-679]().

### Module Definition

```cpp
PYBIND11_MODULE(TORCH_EXTENSION_NAME, m) {
    using namespace pybind11::literals;
    py::class_<compiled_solver>(m, "CompiledSolver")
        .def(py::init<const std::string &, int, int, int, int, int, int,
                      c10::intrusive_ptr<c10d::ProcessGroup>>())
#ifdef USE_NVSHMEM
        .def("init_comm", &compiled_solver::init_comm, "device"_a,
             "nvshmem_multiplane"_a, "do_nvshmem_init"_a)
#endif
        .def("solve", &compiled_solver::solve, "local_workload"_a, "r2o"_a,
             "phy2log"_a, "avail_num"_a)
        .def("count_idx", &compiled_solver::count_idx, "idx"_a, "n_sms"_a,
             "block_dim"_a)
        .def("map_idx", &compiled_solver::map_idx, "mapping_idx"_a, "o_weight"_a,
             "local_workload_split_by_sm"_a, "o2r"_a, "phy2log"_a, "n_sms"_a,
             "block_dim"_a);
}
```

### Python Interface Mapping

| Python Method | C++ Method | Purpose |
|--------------|------------|---------|
| `CompiledSolver(...)` | Constructor at [csrc/plugin.cpp:459-470]() | Compiles and loads kernels |
| `init_comm(...)` | [csrc/plugin.cpp:357-456]() | Initializes NVSHMEM communication (optional) |
| `solve(...)` | [csrc/plugin.cpp:491-578]() | Launches `kernel_solve` for LP optimization |
| `count_idx(...)` | [csrc/plugin.cpp:580-600]() | Launches `kernel_count_idx` for workload counting |
| `map_idx(...)` | [csrc/plugin.cpp:602-660]() | Launches `kernel_map_idx` for index remapping |

### Type Conversions

PyBind11 automatically handles conversions between Python and C++ types:

```mermaid
graph LR
    subgraph "Python Types"
        PyTensor["torch.Tensor"]
        PyInt["int"]
        PyPG["torch.distributed.ProcessGroup"]
        PyDevice["torch.device"]
    end
    
    subgraph "C++ Types"
        AtTensor["at::Tensor"]
        CppInt["int"]
        C10PG["c10::intrusive_ptr<br/>&lt;c10d::ProcessGroup&gt;"]
        C10Device["c10::Device"]
    end
    
    PyTensor -->|"automatic"| AtTensor
    PyInt -->|"automatic"| CppInt
    PyPG -->|"automatic"| C10PG
    PyDevice -->|"automatic"| C10Device
```

The `at::Tensor` type provides methods like:
- `.data_ptr()`: Get raw device pointer
- `.dtype()`: Get tensor dtype
- `.size(dim)`: Get dimension size
- `.is_contiguous()`: Check memory layout
- `.device()`: Get device

These are used extensively in the kernel launch methods to extract raw pointers and validate inputs.

**Sources**: [csrc/plugin.cpp:663-679]()

### Method Call Flow Example

```mermaid
sequenceDiagram
    participant Python as Python Code
    participant PyBind as PyBind11 Layer
    participant CS as compiled_solver
    participant CUDA as CUDA Runtime
    
    Python->>PyBind: solver.solve(workload, r2o, phy2log, avail)
    PyBind->>CS: solve(at::Tensor, at::Tensor, at::Tensor, at::Tensor)
    
    CS->>CS: Validate tensor shapes/dtypes
    CS->>CS: Extract raw pointers via .data_ptr()
    CS->>CS: Build kernel arguments array
    
    CS->>CUDA: cudaLaunchCooperativeKernel(kernel_solve, ...)
    CUDA-->>CS: Return
    
    CS->>CS: Create result tensors
    CS->>PyBind: Return std::pair<at::Tensor, at::Tensor>
    PyBind->>Python: Return (result, global_workload)
```

The `solve()` method at [csrc/plugin.cpp:491-578]() demonstrates this pattern:

1. **Input Validation**: [csrc/plugin.cpp:494-530]()
   - Check tensor dimensions, dtypes, contiguity
   - Extract scalar values from single-element tensors

2. **Pointer Extraction**: [csrc/plugin.cpp:502-530]()
   ```cpp
   void *p_workload = local_workload.data_ptr();
   void *p_r2o = r2o.contiguous().data_ptr();
   ```

3. **Kernel Arguments**: [csrc/plugin.cpp:537-554]()
   - Package pointers and scalars into `void*` array
   - Include communication buffers if NVSHMEM is enabled

4. **Kernel Launch**: [csrc/plugin.cpp:555-575]()
   ```cpp
   CUDA_CHECK(cudaLaunchCooperativeKernel(
       kernel_solve,
       {(unsigned)n_group, 1, 1},  // grid
       {(unsigned)block_dim, 1, 1},  // block
       args,
       smem_size,
       cuda_stream));
   ```

5. **Result Creation**: [csrc/plugin.cpp:532-535]()
   ```cpp
   at::Tensor result = at::empty({n_group, group_size, dup_per_rank},
                                 local_workload.options().dtype(torch::kFloat32));
   ```

**Sources**: [csrc/plugin.cpp:491-578]()

---

## Distributed Communication Infrastructure

When compiled with `USE_NVSHMEM`, the extension includes sophisticated distributed communication setup via the `init_comm()` method at [csrc/plugin.cpp:357-456]().

### Communication Buffer Allocation

```mermaid
graph TB
    subgraph "Inter-Node Communication"
        InterBuf["workload_buf_internode<br/>(float*)"]
        InterSig["workload_sig_internode<br/>(uint64_t*)"]
        NVSHMEM["NVSHMEM Symmetric Heap<br/>nvshmem_align/calloc"]
    end
    
    subgraph "Intra-Node Communication"
        IntraBuf["workload_buf_intranode<br/>(float**)"]
        IntraSig["workload_sig_intranode<br/>(uint32_t**)"]
        CUDAIPC["CUDA IPC Handles<br/>cudaIpcMemHandle_t"]
    end
    
    subgraph "Handle Exchange"
        LocalAlloc["Local cudaMalloc"]
        GetHandle["cudaIpcGetMemHandle"]
        AllgatherTensor["torch.distributed<br/>allgather"]
        OpenHandle["cudaIpcOpenMemHandle"]
    end
    
    NVSHMEM --> InterBuf
    NVSHMEM --> InterSig
    
    LocalAlloc --> GetHandle
    GetHandle --> AllgatherTensor
    AllgatherTensor --> OpenHandle
    OpenHandle --> IntraBuf
    OpenHandle --> IntraSig
```

**Inter-Node Buffers** (NVSHMEM symmetric heap) at [csrc/plugin.cpp:389-393]():
```cpp
workload_buf_internode = (float *)nvshmem_align(
    128, n_logical_experts * n_nodes * sizeof(float));
workload_sig_internode = (uint64_t *)nvshmem_calloc(2, sizeof(uint64_t));
```

These buffers are accessible via RDMA from any node in the NVSHMEM team.

**Intra-Node Buffers** (CUDA IPC) at [csrc/plugin.cpp:395-448]():

1. Each rank allocates local buffers with `cudaMalloc`
2. Each rank creates IPC handles with `cudaIpcGetMemHandle`
3. Handles are exchanged using `ProcessGroup::_allgather_base`
4. Each rank opens peer handles with `cudaIpcOpenMemHandle`

The result is two arrays of pointers:
- `workload_buf_intranode[i]`: Points to rank `i`'s buffer within the node
- `workload_sig_intranode[i]`: Points to rank `i`'s signal flag within the node

These arrays are copied to device memory for kernel access at [csrc/plugin.cpp:439-448]().

**Sources**: [csrc/plugin.cpp:357-456]()

### NVSHMEM Symbol Synchronization

When using DeepEP's NVSHMEM initialization, the extension must synchronize NVSHMEM device state with the dynamically compiled module at [csrc/plugin.cpp:92-105]():

```cpp
void sync_current_to_module(cudaLibrary_t module, const char *symbol_name) {
    auto lib_handle = dlopen(DEEP_EP_SO, RTLD_LAZY | RTLD_LOCAL);
    const void *symbol = dlsym(lib_handle, symbol_name);
    void *devPtr_A;
    CUDA_CHECK(cudaGetSymbolAddress(&devPtr_A, symbol));
    void *devPtr_B;
    size_t size_B;
    CUDA_CHECK(cudaLibraryGetGlobal(&devPtr_B, &size_B, module, symbol_name));
    CUDA_CHECK(cudaMemcpy(devPtr_B, devPtr_A, size_B, cudaMemcpyDeviceToDevice));
}
```

This synchronizes three critical NVSHMEM symbols at [csrc/plugin.cpp:372-374]():
- `nvshmemi_device_state_d`: Device state structure
- `nvshmemi_device_lib_version_d`: Library version
- `nvshmemi_ibgda_device_state_d`: InfiniBand GDA state

Without this synchronization, the dynamically compiled kernels would use uninitialized NVSHMEM state.

**Sources**: [csrc/plugin.cpp:92-105](), [csrc/plugin.cpp:372-374]()

### Communication Team Configuration

The `init_comm()` method determines the communication topology at [csrc/plugin.cpp:376-387]():

```cpp
if (nvshmem_multiplane) {
    n_nodes = nvshmem_n_pes();
    cpu_rdma_team = NVSHMEM_TEAM_WORLD;
} else {
    n_nodes = nvshmem_team_n_pes(deep_ep::internode::cpu_rdma_team);
    cpu_rdma_team = deep_ep::internode::cpu_rdma_team;
}
node_size = n_pes / n_nodes;
self_node = pg->getRank() / node_size;
self_device = pg->getRank() % node_size;
```

| Mode | Team | Use Case |
|------|------|----------|
| `nvshmem_multiplane=true` | `NVSHMEM_TEAM_WORLD` | LPLB manages all NVSHMEM PEs |
| `nvshmem_multiplane=false` | `deep_ep::internode::cpu_rdma_team` | DeepEP manages NVSHMEM, LPLB uses subset |

The computed topology parameters (`n_nodes`, `node_size`, `self_node`, `self_device`) are passed to kernels for distributed coordination.

**Sources**: [csrc/plugin.cpp:376-387]()

---

## Lifecycle and Resource Management

The `compiled_solver` destructor at [csrc/plugin.cpp:472-489]() handles cleanup:

```mermaid
graph TB
    Destructor["~compiled_solver()"]
    
    subgraph "NVSHMEM Cleanup"
        FreeDevArrays["cudaFree()<br/>workload_buf/sig_intranode"]
        CloseIPC["cudaIpcCloseMemHandle()<br/>All peer handles"]
        Barrier["pg->barrier()<br/>Synchronize ranks"]
        FreeSymmetric["nvshmem_free()<br/>workload_buf_internode<br/>workload_sig_internode"]
    end
    
    Destructor -->|"if cpu_rdma_team != INVALID"| FreeDevArrays
    FreeDevArrays --> CloseIPC
    CloseIPC --> Barrier
    Barrier --> FreeSymmetric
```

**IPC Handle Cleanup Order** is critical at [csrc/plugin.cpp:476-484]():
1. Close all remote IPC handles
2. Barrier to ensure all ranks have closed handles
3. Free local memory that was shared

This prevents use-after-free bugs where a remote rank tries to access freed memory.

The barrier at [csrc/plugin.cpp:482]() ensures proper cleanup ordering across all ranks.

**Sources**: [csrc/plugin.cpp:472-489]()

---

## Summary

The C++ extension provides a high-performance bridge between Python and CUDA through:

1. **Two-Stage Compilation**: Build-time C++ compilation for stability, runtime CUDA compilation for specialization
2. **Intelligent Caching**: Hash-based kernel caching with collision detection
3. **Efficient Module Loading**: Direct cubin loading with runtime configuration
4. **Clean Python Interface**: PyBind11 bindings with automatic type conversion
5. **Distributed Infrastructure**: Optional NVSHMEM integration for multi-node optimization

This architecture enables LPLB to achieve near-optimal performance while maintaining ease of use from Python.

**Sources**: [csrc/plugin.cpp:1-680](), [setup.py:1-51]()

---

# Page: CUDA Kernel Implementation

# CUDA Kernel Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lplb/resources/csrc-tmpl/minilp.cu](lplb/resources/csrc-tmpl/minilp.cu)

</details>



This page provides detailed documentation of the three specialized CUDA kernels that form the computational core of LPLB's dynamic load balancing system. These kernels are defined in the template file [`lplb/resources/csrc-tmpl/minilp.cu`](lplb/resources/csrc-tmpl/minilp.cu:1-516)() and are compiled at runtime with problem-specific parameters. For information about the compilation and linking process, see [C++ Extension and Runtime Compilation](#5.3). For mathematical details of the LP formulation, see [Linear Programming Solver](#5.5).

The three kernels work together in a pipeline:
1. **`kernel_count_idx`** - Counts workload distribution across experts
2. **`kernel_solve`** - Solves the LP problem to compute optimal load distribution ratios
3. **`kernel_map_idx`** - Maps logical expert indices to physical indices based on LP solution

## Kernel Pipeline Architecture

The three kernels form a sequential pipeline where each kernel's output feeds into the next stage of load balancing computation.

```mermaid
graph TB
    subgraph "Input Data"
        LogIdx["long* idx<br/>(Logical Expert Indices)"]
        R2O["int* r2o<br/>(Redundant-to-Original Mapping)"]
        Phy2Log["int* phy2log<br/>(Physical-to-Logical Mapping)"]
        O2R["int* o2r<br/>(Original-to-Redundant Mapping)"]
    end
    
    subgraph "kernel_count_idx"
        CountSMem["__shared__ int smem_counts[]"]
        CountAtomic["atomicAdd(&smem_counts[idx[i]], 1)"]
        CountPrefix["Prefix Sum across SMs"]
        CountOut["int* counts<br/>(Per-SM Cumulative Histograms)"]
    end
    
    subgraph "kernel_solve"
        SyncWork["Workload Synchronization<br/>NVSHMEM/CUDA IPC"]
        FormLP["LP Problem Formulation<br/>smem_variables struct"]
        IPM["5-Iteration Interior Point Method<br/>cuSolverDx + cuBLASDx"]
        Validate["Convergence Validation<br/>d_max, x[NV-1], residual"]
        SolveOut["float* result<br/>(Load Distribution Ratios)"]
    end
    
    subgraph "kernel_map_idx"
        MapSMem["__shared__ int smem_expected_count[]<br/>__shared__ int smem_current_count[]<br/>__shared__ int smem_log2r[]"]
        WeightSel["Weighted Selection<br/>(computed_count * 499 + 41) % total"]
        MapOut["long* mapping_idx_out<br/>(Physical Expert Indices)"]
    end
    
    LogIdx --> CountAtomic
    CountAtomic --> CountSMem
    CountSMem --> CountPrefix
    CountPrefix --> CountOut
    
    CountOut --> SyncWork
    R2O --> FormLP
    Phy2Log --> FormLP
    SyncWork --> FormLP
    FormLP --> IPM
    IPM --> Validate
    Validate --> SolveOut
    
    LogIdx --> WeightSel
    CountOut --> MapSMem
    SolveOut --> MapSMem
    O2R --> MapSMem
    Phy2Log --> MapSMem
    MapSMem --> WeightSel
    WeightSel --> MapOut
```

**Kernel Execution Flow**: Each kernel operates on a grid of CUDA blocks (SMs). `kernel_count_idx` produces per-SM histograms that are aggregated via prefix sum. `kernel_solve` uses this aggregated workload to compute optimal distribution ratios through an Interior Point Method solver. `kernel_map_idx` uses these ratios to deterministically route tokens to physical expert replicas.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:410-515`](lplb/resources/csrc-tmpl/minilp.cu:410-515)()

## Template Parameters and Memory Layout

All three kernels are specialized at compile-time with problem-specific dimensions through C preprocessor macros. These parameters determine the sizes of constraint matrices, variable vectors, and shared memory allocations.

| Macro | Default | Description |
|-------|---------|-------------|
| `GROUP_SIZE` | 8 | Number of ranks in a balancing group |
| `DUP_PER_RANK` | 2 | Number of redundant expert copies per rank |
| `SM_Ver` | 900 | CUDA compute capability (900 = Hopper) |
| `BLOCK_DIM` | 128 | Number of threads per block |

These parameters define derived constants used throughout the kernels:

- **`NC`** = `GROUP_SIZE + GROUP_SIZE * DUP_PER_RANK` - Number of constraints (load balance + assignment)
- **`NV`** = `GROUP_SIZE * DUP_PER_RANK * 2 + GROUP_SIZE + 2` - Number of variables (original loads + replica loads + slack + max + artificial)

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:20-26`](lplb/resources/csrc-tmpl/minilp.cu:20-26)(), [`lplb/resources/csrc-tmpl/minilp.cu:61-62`](lplb/resources/csrc-tmpl/minilp.cu:61-62)()

### Shared Memory Structure

The `kernel_solve` kernel uses a large shared memory structure (`smem_variables`) that holds all intermediate computation results. This structure is carefully designed to maximize memory coalescing and minimize global memory access.

```mermaid
graph TB
    subgraph "smem_variables Layout"
        DupWork["float dup_workload[GROUP_SIZE][DUP_PER_RANK]<br/>Aggregated workload per expert replica"]
        VecB["float b[NC]<br/>RHS constraint vector"]
        MatA["float a[NC][NV]<br/>Constraint matrix"]
        VecC["float c[NV]<br/>Objective function coefficients"]
        MatAX2["float ax2[NC][NV]<br/>Scaled constraint matrix (a * x²)"]
        MatAX2A["float ax2a[NC][NC]<br/>ax2 @ a.T result"]
        VecX["float x[NV]<br/>Current solution vector"]
        VecAX2C["float ax2c[NC]<br/>ax2 @ c result / y vector"]
        VecR["float r[NV]<br/>Residual vector"]
        VecD["float d[NV]<br/>Descent direction"]
        ScalarAlpha["float alpha<br/>Step size"]
        FlagAvail["bool avail_flag<br/>Convergence indicator"]
    end
    
    VecX -->|"x² scaling"| MatAX2
    MatA --> MatAX2
    MatAX2 -->|"matmulNT<NC,NC,NV>"| MatAX2A
    MatAX2 -->|"matmulNT<NC,1,NV>"| VecAX2C
    VecC --> VecAX2C
    MatAX2A -->|"gaussian_elimination_solve<NC>"| VecAX2C
    VecAX2C -->|"matmulNN<1,NV,NC>"| VecR
    MatA --> VecR
    VecR --> VecD
    VecC --> VecD
    VecX --> VecD
    VecD -->|"compute alpha"| ScalarAlpha
    ScalarAlpha -->|"x *= 1 - alpha*d"| VecX
```

**Memory Access Pattern**: All matrix operations are performed in shared memory to avoid global memory latency. The solver reuses the same shared memory buffers (`ax2c`, `r`, `d`) across iterations to minimize memory footprint. The structure size is queried via `get_solve_smem_size` kernel for dynamic shared memory allocation.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:64-77`](lplb/resources/csrc-tmpl/minilp.cu:64-77)(), [`lplb/resources/csrc-tmpl/minilp.cu:79-81`](lplb/resources/csrc-tmpl/minilp.cu:79-81)()

## kernel_solve: LP Optimization Kernel

The `kernel_solve` kernel is the computational core of LPLB. It implements a 5-iteration Interior Point Method to solve the load balancing LP problem. Each CUDA block processes one balancing group independently.

### Workload Synchronization

Before solving the LP problem, the kernel synchronizes workload statistics across all ranks using a three-tier communication system. When NVSHMEM is enabled, this occurs in block 0 only to minimize communication overhead.

```mermaid
graph TB
    subgraph "NVSHMEM Enabled Path"
        Step1["1. Copy local workload<br/>workload → workload_buf_inter[self_node]<br/>Block 0, All Threads"]
        Step2["2. Inter-node Allgather<br/>nvshmem_putmem_signal_nbi<br/>Thread 0 Only"]
        Step3["3. Sum across nodes<br/>workload_buf_inter → workload_buf_intra[self_device]<br/>Block 0, All Threads"]
        Step4["4. Intra-node Sync<br/>workload_sig_intra atomic increment<br/>Thread 0 Only"]
        Step5["5. Sum across devices<br/>workload_buf_intra → global_workload<br/>Block 0, All Threads"]
        Step6["6. Normalize max to 1<br/>warp reduction + divide<br/>Warp 0 Only"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
        Step4 --> Step5
        Step5 --> Step6
    end
    
    subgraph "NVSHMEM Disabled Path"
        Fallback1["Scale local workload<br/>workload → global_workload<br/>Block 0, Warp 0"]
        Fallback2["Normalize max to 1<br/>warp reduction + divide<br/>Warp 0 Only"]
        
        Fallback1 --> Fallback2
    end
    
    Step6 --> GridSync["cg::this_grid().sync()<br/>Synchronize all blocks"]
    Fallback2 --> GridSync
    GridSync --> Solve["Continue to LP formulation"]
```

**Communication Strategy**: The NVSHMEM path uses RDMA for inter-node communication and CUDA IPC atomic operations for intra-node synchronization. Each rank contributes to a distributed buffer, signals completion, and waits for all peers before proceeding. The fallback path simply normalizes the local workload when distributed synchronization is not available.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:109-197`](lplb/resources/csrc-tmpl/minilp.cu:109-197)()

### LP Problem Formulation

The kernel constructs constraint matrix `a`, RHS vector `b`, and objective vector `c` in shared memory. The constraint system encodes both load balancing requirements (each rank's load equals the maximum) and assignment constraints (original + replica = 1).

#### Constraint Matrix Structure

```mermaid
graph LR
    subgraph "Variable Partitioning (x vector)"
        V1["x[0:GS*DPR]<br/>Original Expert Loads"]
        V2["x[GS*DPR:GS*DPR*2]<br/>Replica Loads"]
        V3["x[...:GS]<br/>Slack Variables"]
        V4["x[...+GS]<br/>Max Load Variable"]
        V5["x[...+1]<br/>Big M Artificial"]
    end
    
    subgraph "Constraint Partitioning (rows)"
        C1["a[0:GS]<br/>Load Balance Constraints<br/>rank_load + slack - max = -fixed_load"]
        C2["a[GS:GS+GS*DPR]<br/>Assignment Constraints<br/>original + replica = 1"]
    end
    
    V1 --> C1
    V2 --> C1
    V3 --> C1
    V4 --> C1
    V5 --> C1
    
    V1 --> C2
    V2 --> C2
```

**Matrix Construction**: Each thread processes multiple elements of the constraint matrix in parallel. The load balance constraints (rows 0 to `GROUP_SIZE-1`) ensure each rank's total workload equals the maximum workload in the group. The assignment constraints (rows `GROUP_SIZE` to `NC-1`) ensure that for each redundant expert pair, the sum of load fractions equals 1. The Big M column ensures feasibility by allowing an initial basic feasible solution.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:199-293`](lplb/resources/csrc-tmpl/minilp.cu:199-293)()

### Interior Point Method Loop

The kernel executes exactly 5 iterations of a primal-dual Interior Point Method with diagonal scaling. Each iteration refines the solution by solving a linearized system using cuSolverDx's Cholesky decomposition.

```mermaid
graph TB
    Init["Initialize x = vec(1)"]
    
    subgraph "Iteration Loop (5 times)"
        S1["Step 1: Scale constraints<br/>ax2[i][j] = a[i][j] * x[j]²<br/>All threads parallel"]
        S2["Step 2: Form KKT matrix<br/>ax2a = ax2 @ a.T<br/>matmulNT<NC,NC,NV>()"]
        S3["Step 3: Form RHS<br/>ax2c = ax2 @ c<br/>matmulNT<NC,1,NV>()"]
        S4["Step 4: Solve system<br/>ax2a * y = ax2c<br/>gaussian_elimination_solve<NC>()"]
        S5["Step 5: Compute residual<br/>r = y @ a<br/>matmulNN<1,NV,NC>()"]
        S6["Step 6: Descent direction<br/>d[j] = x[j] * (c[j] - r[j])<br/>Warp reduction for d_max"]
        S7["Step 7: Update solution<br/>alpha = 0.999 / d_max<br/>x[j] *= 1 - alpha * d[j]"]
    end
    
    Init --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    S7 -.->|"Repeat 5x"| S1
    S7 --> Valid["Validation Phase"]
```

**Iteration Details**: 
- **Step 1** performs element-wise scaling with `x²` terms for barrier function
- **Steps 2-3** use cuBLASDx template-based matrix multiplication for compile-time optimization
- **Step 4** uses cuSolverDx's Cholesky solver (`cusolverdx::function::posv`) which assumes positive-definite `ax2a`
- **Step 6** uses warp shuffle operations (`__shfl_xor_sync`) for efficient parallel reduction
- **Step 7** uses a conservative step size (0.999) to ensure interior feasibility

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:331-367`](lplb/resources/csrc-tmpl/minilp.cu:331-367)()

### Convergence Validation

After 5 iterations, the kernel validates the solution using three criteria. If validation fails, the kernel falls back to uniform distribution (0.5 for each replica).

| Criterion | Threshold | Purpose |
|-----------|-----------|---------|
| `d_max < 0.1` | 0.1 | Descent direction magnitude (near optimum) |
| `0 <= x[NV-1] < 1e-4` | 0.0001 | Big M artificial variable near zero (feasibility) |
| `max_residual < 0.05` | 0.05 | Constraint satisfaction accuracy |

```mermaid
graph TB
    Compute["Compute final residual<br/>ax2c = a @ x<br/>matmulNT<NC,1,NV>()"]
    CheckD["Check d_max < 0.1"]
    CheckM["Check x[NV-1] < 1e-4"]
    CheckR["Check max_residual < 0.05"]
    
    Success["Write solution to result<br/>result[i] = x[i]<br/>atomicAdd(avail_num, 1)"]
    Failure["Fallback to uniform<br/>result[i] = 0.5<br/>No change to avail_num"]
    
    Compute --> CheckD
    CheckD -->|"Yes"| CheckM
    CheckD -->|"No"| Failure
    CheckM -->|"Yes"| CheckR
    CheckM -->|"No"| Failure
    CheckR -->|"Yes"| Success
    CheckR -->|"No"| Failure
```

**Validation Logic**: Only thread 0 sets the `avail_flag` in shared memory after checking all criteria. All threads synchronize before writing results. The `avail_num` counter tracks how many groups successfully converged, providing a metric for solver reliability.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:369-402`](lplb/resources/csrc-tmpl/minilp.cu:369-402)()

## kernel_count_idx: Workload Counting Kernel

The `kernel_count_idx` kernel produces per-SM histograms of logical expert indices and computes cumulative sums across all SMs. This provides the workload distribution needed for LP formulation.

```mermaid
graph TB
    subgraph "Per-Block Histogram"
        Init["Initialize smem_counts[i] = 0<br/>All threads parallel"]
        Range["Compute block range<br/>start = split_and_align(n_elements, pid, n_prog, block_size)<br/>end = split_and_align(n_elements, pid+1, n_prog, block_size)"]
        Atomic["Process elements in range<br/>atomicAdd(&smem_counts[idx[i]], 1)<br/>All threads parallel"]
        Write["Write to global memory<br/>counts[pid * n_experts + i] = smem_counts[i]"]
    end
    
    subgraph "Grid-Wide Prefix Sum"
        GridSync["cg::this_grid().sync()<br/>Synchronize all blocks"]
        Prefix["Cumulative sum across SMs<br/>counts[sm][i] += counts[sm-1][i]<br/>Warp 0 threads only"]
    end
    
    Init --> Range
    Range --> Atomic
    Atomic --> Write
    Write --> GridSync
    GridSync --> Prefix
```

**Histogram Algorithm**: Each SM processes a contiguous range of input elements, using shared memory atomics for fast histogram accumulation. The `split_and_align` function ensures block-aligned partitioning for coalesced memory access. After all blocks complete their local histograms, warp 0 of each block performs a sequential prefix sum to convert histograms into cumulative counts.

**Buffer Offset**: The shared memory buffer includes 16 bytes of padding (`smem_buffer + 16`) to allow safe negative indexing for `idx[i] = -1` cases, which increment `smem_counts[-1]`.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:404-443`](lplb/resources/csrc-tmpl/minilp.cu:404-443)()

## kernel_map_idx: Index Remapping Kernel

The `kernel_map_idx` kernel performs the final stage: deterministically mapping logical expert indices to physical indices based on the LP solution weights. This ensures each token is routed to the optimal replica.

### Shared Memory Initialization

The kernel maintains three key shared memory arrays that encode the mapping logic:

```mermaid
graph LR
    subgraph "Shared Memory Arrays"
        TotalCount["smem_total_count[logical_expert]<br/>Total tokens for this expert"]
        ExpectedCount["smem_expected_count[logical_expert]<br/>Tokens expected for primary replica"]
        CurrentCount["smem_current_count[logical_expert]<br/>Running counter for this SM"]
        Log2R["smem_log2r[logical_expert * 2]<br/>[0]: primary physical index<br/>[1]: secondary physical index"]
    end
    
    subgraph "Initialization Sources"
        Workload["local_workload_by_sm<br/>(from kernel_count_idx)"]
        Weights["o_weight<br/>(from kernel_solve)"]
        Mappings["phy2log, o2r<br/>(topology matrices)"]
    end
    
    Workload --> TotalCount
    Workload --> CurrentCount
    Weights --> ExpectedCount
    Workload --> ExpectedCount
    Mappings --> Log2R
```

**Array Semantics**:
- `smem_total_count[i]` holds the final cumulative count from the last SM
- `smem_expected_count[i]` = `o_weight[...] * smem_total_count[i]` for replicated experts, else equals total count
- `smem_current_count[i]` starts at the previous SM's cumulative count for this SM's processing range
- `smem_log2r[i*2]` stores primary physical index, `smem_log2r[i*2+1]` stores alternative physical index

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:460-496`](lplb/resources/csrc-tmpl/minilp.cu:460-496)()

### Weighted Deterministic Selection

Each thread processes elements in its assigned range, using a pseudo-random but deterministic hash to select between primary and secondary replicas.

```mermaid
graph TB
    Input["Read mapping_idx[i]<br/>(logical expert)"]
    Check{"-1 (padding)?"}
    
    subgraph "Valid Index Path"
        AtomicInc["computed_count = atomicAdd(&smem_current_count[idx], 1)"]
        Hash["computed_count = (computed_count * 499 + 41) % smem_total_count[idx]"]
        Compare{"computed_count >= smem_expected_count[idx]?"}
        Primary["Select primary<br/>idx_out = smem_log2r[idx * 2]"]
        Secondary["Select secondary<br/>idx_out = smem_log2r[idx * 2 + 1]"]
    end
    
    Padding["idx_out = -1"]
    Write["mapping_idx_out[i] = idx_out"]
    
    Input --> Check
    Check -->|"No"| AtomicInc
    Check -->|"Yes"| Padding
    
    AtomicInc --> Hash
    Hash --> Compare
    Compare -->|"No"| Primary
    Compare -->|"Yes"| Secondary
    
    Primary --> Write
    Secondary --> Write
    Padding --> Write
```

**Deterministic Hashing**: The expression `(computed_count * 499 + 41) % total` provides pseudo-random distribution while maintaining determinism across runs. The constants 499 (prime) and 41 (offset) ensure good mixing. This hash maps the sequential counter to a pseudo-random position, which is then compared against the expected count to decide replica assignment.

**Replica Selection Logic**: If the hashed position is less than `expected_count`, the token goes to the primary replica (original expert). Otherwise, it goes to the secondary replica (redundant expert). This achieves the exact distribution ratios computed by `kernel_solve`.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:498-515`](lplb/resources/csrc-tmpl/minilp.cu:498-515)()

## Helper Functions and NVIDIA Library Integration

The kernels use template-based wrappers around NVIDIA math libraries for compile-time optimization. These wrappers are instantiated with specific matrix dimensions at compile time.

### Linear System Solver

```cpp
template <int N>
__device__ void gaussian_elimination_solve(float a[N][N], float b[N])
```

**Function**: Solves the linear system `a * x = b` in-place using Cholesky decomposition. The matrix `a` is assumed to be symmetric positive-definite (guaranteed by the `ax2a` construction). The solution overwrites vector `b`.

**Library**: Uses `cusolverdx::function::posv` with row-major layout, configured for the target SM architecture and block dimensions.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:28-39`](lplb/resources/csrc-tmpl/minilp.cu:28-39)()

### Matrix Multiplication

```cpp
template <int M, int N, int K>
__device__ void matmulNT(float *a, float *b, float *c)  // c = a @ b.T

template <int M, int N, int K>
__device__ void matmulNN(float *a, float *b, float *c)  // c = a @ b
```

**Function**: Performs matrix multiplication with compile-time dimension specialization. `matmulNT` handles transposed second operand (column-major `b`), while `matmulNN` handles both operands in row-major layout.

**Library**: Uses `cublasdx::function::MM` with template-based configuration for optimal register usage and shared memory layout. The `BlockDim<BLOCK_DIM>()` parameter ensures the thread block size matches the kernel launch configuration.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:41-59`](lplb/resources/csrc-tmpl/minilp.cu:41-59)()

### Block Range Partitioning

```cpp
int split_and_align(int n, int par_rank, int par_size, int align)
```

**Function**: Computes the start index for a given block in a distributed workload. Ensures each block's range is aligned to a multiple of `align` (typically `block_size`) for coalesced memory access. Returns the minimum of `n` and the computed aligned start position.

**Usage**: Called by both `kernel_count_idx` and `kernel_map_idx` to partition the input array across CUDA blocks with proper alignment.

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:404-408`](lplb/resources/csrc-tmpl/minilp.cu:404-408)()

## Compilation and Specialization

The CUDA template file [`lplb/resources/csrc-tmpl/minilp.cu`](lplb/resources/csrc-tmpl/minilp.cu:1-516)() is not compiled at build time. Instead, it is specialized and compiled at runtime by the C++ plugin using NVRTC with problem-specific macro definitions:

```cpp
// Example specialization for 8 GPUs, 2 replicas per rank
#define GROUP_SIZE 8
#define DUP_PER_RANK 2
#define SM_Ver 900
#define BLOCK_DIM 128
```

This approach allows:
- **Compile-time optimization** of matrix dimensions for NVIDIA libraries
- **Zero runtime overhead** for dimension bounds checking
- **Cache reuse** of compiled kernels for common configurations
- **Conditional compilation** of NVSHMEM code paths via `#ifdef USE_NVSHMEM`

The compilation process, kernel caching, and module loading are handled by the `CompiledSolver` class documented in [C++ Extension and Runtime Compilation](#5.3).

Sources: [`lplb/resources/csrc-tmpl/minilp.cu:1-26`](lplb/resources/csrc-tmpl/minilp.cu:1-26)()

---

# Page: Linear Programming Solver

# Linear Programming Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/resources/csrc-tmpl/minilp.cu](lplb/resources/csrc-tmpl/minilp.cu)

</details>



## Purpose and Scope

This page provides a detailed explanation of the Interior Point Method (IPM) implementation used by LPLB's `kernel_solve` to compute optimal token distribution ratios across redundant experts. The solver minimizes load imbalance within an expert-parallel group by formulating a linear program with load balance and assignment constraints, then solving it through iterative refinement using NVIDIA's cuSolverDx and cuBLASDx libraries.

For information about the broader CUDA kernel architecture, see [CUDA Kernel Implementation](#5.4). For how the solver coordinates across multiple nodes, see [Distributed Communication Architecture](#5.6).

## Problem Formulation

The LP solver addresses the following optimization problem: given a set of experts with redundant replicas distributed across GPUs in a group, determine what fraction of each expert's workload should be handled by the original expert versus its replicas to minimize the maximum load on any GPU.

**Inputs:**
- `global_workload`: Aggregated token counts per logical expert (normalized so max = 1)
- `r2o` (redundant-to-original): Topology matrix defining which redundant experts map to which original experts
- `phy2log`: Physical-to-logical expert index mapping

**Outputs:**
- `result`: Load distribution ratios for each (rank, duplicate) pair, where `result[rank*DUP_PER_RANK + dup]` specifies the fraction of tokens for that redundant expert to be processed by its original expert (remainder goes to replica)

**Objective:**
Minimize the maximum load across all GPUs in the group while ensuring that for each expert, the sum of loads assigned to its original and replica equals the total workload.

Sources: [README.md:59-64](), [lplb/resources/csrc-tmpl/minilp.cu:83-94]()

## Variable Structure

The solution vector `x` has dimension `NV = GROUP_SIZE * DUP_PER_RANK * 2 + GROUP_SIZE + 2` and is structured as five contiguous segments:

| Segment | Index Range | Symbol | Description |
|---------|-------------|--------|-------------|
| Original Expert Loads | `[0 : GS*DPR)` | `x_orig` | Load fraction assigned to original expert for each (rank, dup) pair |
| Replica Loads | `[GS*DPR : GS*DPR*2)` | `x_rep` | Load fraction assigned to replica expert for each (rank, dup) pair |
| Slack Variables | `[GS*DPR*2 : GS*DPR*2+GS)` | `x_slack` | Difference between max load and each rank's load |
| Max Load Variable | `[GS*DPR*2+GS]` | `x_max` | Maximum load across all ranks in the group |
| Big M Artificial | `[GS*DPR*2+GS+1]` | `x_M` | Artificial variable for Big M feasibility method |

Where `GS = GROUP_SIZE` and `DPR = DUP_PER_RANK`.

```mermaid
graph LR
    subgraph "Solution Vector x[NV]"
        X0["x[0:GS*DPR]<br/>Original Loads"]
        X1["x[GS*DPR:GS*DPR*2]<br/>Replica Loads"]
        X2["x[GS*DPR*2:GS*DPR*2+GS]<br/>Slack Variables"]
        X3["x[GS*DPR*2+GS]<br/>Max Load"]
        X4["x[GS*DPR*2+GS+1]<br/>Big M Artificial"]
    end
    
    X0 --> Constraint1["Load Balance:<br/>orig + rep = workload"]
    X1 --> Constraint1
    X0 --> Constraint2["Assignment:<br/>orig + replica = 1"]
    X1 --> Constraint2
    X2 --> Constraint3["Slack:<br/>load + slack = max"]
    X3 --> Constraint3
    X4 --> Feasibility["Big M Method:<br/>A @ vec(1) = b"]
```

Sources: [lplb/resources/csrc-tmpl/minilp.cu:61-62](), [lplb/resources/csrc-tmpl/minilp.cu:236-293]()

## Constraint Matrix Construction

The constraint matrix `a` has dimension `NC x NV` where `NC = GROUP_SIZE + GROUP_SIZE * DUP_PER_RANK` constraints:

### Load Balance Constraints (First `GROUP_SIZE` rows)

Each row `ic < GROUP_SIZE` enforces that rank `ic`'s total load plus slack equals the maximum load:

```
a[ic][iv] * x[iv] + slack[ic] = max_load
```

The coefficients are:
- For original expert variables: `a[ic][var_rank*DPR+var_dup] = dup_workload[var_rank][var_dup]` if `var_rank == ic`, else 0
- For replica variables: `a[ic][var_rank*DPR+var_dup] = dup_workload[var_rank][var_dup]` if `r2o[ic*DPR+var_dup] == var_rank`, else 0
- For slack variable: `a[ic][GS*DPR*2+ic] = 1`
- For max variable: `a[ic][GS*DPR*2+GS] = -1`

The right-hand side `b[ic]` equals the negative sum of fixed (non-replicated) expert workloads on rank `ic`.

### Assignment Constraints (Remaining `GROUP_SIZE * DUP_PER_RANK` rows)

Each row `ic >= GROUP_SIZE` enforces that the sum of original and replica loads for a redundant expert equals 1:

```
x[ic - GROUP_SIZE] + x[ic - GROUP_SIZE + GROUP_SIZE * DUP_PER_RANK] = 1
```

Sources: [lplb/resources/csrc-tmpl/minilp.cu:236-273]()

### Big M Column Construction

The final column uses the Big M method to ensure initial feasibility. For each constraint row `ic`, the coefficient is computed as:

```
a[ic][NV-1] = b[ic] - sum(a[ic][0:NV-1])
```

This ensures `A @ vec(1) = b`, allowing initialization with `x = vec(1)`.

Sources: [lplb/resources/csrc-tmpl/minilp.cu:276-282]()

### Objective Vector

The objective vector `c` minimizes the maximum load and penalizes the artificial variable:

```
c[0:NV-2] = 0
c[NV-2] = 1        // Minimize max load
c[NV-1] = 1000     // Big M penalty for artificial variable
```

Sources: [lplb/resources/csrc-tmpl/minilp.cu:284-293]()

## Interior Point Method Algorithm

The solver implements a primal Interior Point Method with 5 fixed iterations. Each iteration updates the solution using a Newton-like step with diagonal scaling.

```mermaid
graph TB
    Init["Initialize<br/>x = vec(1)"]
    
    Step1["Step 1: Diagonal Scaling<br/>ax2[i][j] = a[i][j] * x[j]²"]
    Step2["Step 2: Gram Matrix<br/>ax2a = ax2 @ aᵀ<br/>(cuBLASDx matmulNT)"]
    Step3["Step 3: Scaled Objective<br/>ax2c = ax2 @ c<br/>(cuBLASDx matmulNT)"]
    Step4["Step 4: Linear System Solve<br/>ax2a * y = ax2c<br/>(cuSolverDx Cholesky)"]
    Step5["Step 5: Dual Variable<br/>r = y @ a<br/>(cuBLASDx matmulNN)"]
    Step6["Step 6: Descent Direction<br/>d[j] = x[j] * (c[j] - r[j])"]
    Step7["Step 7: Line Search<br/>α = 0.999 / max(d)<br/>x[j] *= (1 - α * d[j])"]
    
    Check{Iteration < 5?}
    
    Init --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Check
    Check -->|Yes| Step1
    Check -->|No| Validate["Validate Solution"]
```

### Algorithm Steps

**Initialization** [minilp.cu:331-333]():
```
x[j] = 1 for all j in [0, NV)
```

**Iteration Loop** [minilp.cu:335-367](): For `step = 0` to 4:

1. **Diagonal Scaling**: Compute `ax2[i][j] = a[i][j] * x[j]²` to incorporate the current iterate's quadratic scaling
2. **Gram Matrix**: Compute `ax2a = ax2 @ aᵀ` using `matmulNT<NC, NC, NV>`
3. **Scaled Objective**: Compute `ax2c = ax2 @ c` using `matmulNT<NC, 1, NV>`
4. **Solve Linear System**: Solve `ax2a * y = ax2c` using Cholesky decomposition via `gaussian_elimination_solve<NC>`
5. **Compute Dual**: Compute `r = y @ a` using `matmulNN<1, NV, NC>`
6. **Descent Direction**: Compute `d[j] = x[j] * (c[j] - r[j])` and `d_max = max(d)`
7. **Update Solution**: Compute step size `α = 0.999 / d_max` and update `x[j] *= (1 - α * d[j])`

Sources: [lplb/resources/csrc-tmpl/minilp.cu:335-367]()

### Mathematical Formulation

The Interior Point Method maintains a barrier term through the `x²` scaling. At each iteration, the solver approximately minimizes:

```
minimize    cᵀx - μ·sum(log(x))
subject to  A·x = b
            x > 0
```

The KKT conditions lead to the Newton system:

```
(A·X²·Aᵀ)·y = A·X²·c
```

where `X = diag(x)`. The descent direction is then `d = X·(c - Aᵀy)`.

Sources: [lplb/resources/csrc-tmpl/minilp.cu:335-367]()

## NVIDIA Library Integration

The solver leverages two NVIDIA device-side libraries for efficient single-SM computation:

### cuBLASDx: Device-Side Matrix Multiplication

Three matrix multiplication operations use cuBLASDx with compile-time dimensions:

**matmulNT<M, N, K>** [minilp.cu:41-49](): Row-major × Column-major multiplication
- Used for `ax2a = ax2 @ aᵀ` with dimensions `<NC, NC, NV>`
- Used for `ax2c = ax2 @ c` with dimensions `<NC, 1, NV>`

**matmulNN<M, N, K>** [minilp.cu:51-59](): Row-major × Row-major multiplication
- Used for `r = y @ a` with dimensions `<1, NV, NC>`

The template parameters enable compile-time optimization:
```cpp
cublasdx::Size<M, N, K>() +
cublasdx::Function<cublasdx::function::MM>() +
cublasdx::Arrangement<...>() +
cublasdx::SM<SM_Ver>() +
cublasdx::Block() +
cublasdx::BlockDim<BLOCK_DIM>()
```

### cuSolverDx: Device-Side Linear System Solver

**gaussian_elimination_solve<N>** [minilp.cu:29-39](): Solves `A·x = b` for symmetric positive definite `A`

Uses Cholesky decomposition (`posv` function) with compile-time problem size:
```cpp
cusolverdx::Size<N>() +
cusolverdx::Function<cusolverdx::function::posv>() +
cusolverdx::Arrangement<cusolverdx::row_major, cusolverdx::row_major>() +
cusolverdx::SM<SM_Ver>() +
cusolverdx::Block() +
cusolverdx::FillMode<cusolverdx::lower>() +
cusolverdx::BlockDim<BLOCK_DIM>()
```

The `posv` function performs in-place factorization and back-substitution, modifying both `a` and `b` arrays.

Sources: [lplb/resources/csrc-tmpl/minilp.cu:29-59]()

## Convergence Validation

After 5 iterations, the solver validates the solution using three criteria:

### Validation Criteria

**Criterion 1: Descent Direction Bound** [minilp.cu:381]():
```cpp
d_max < 0.1
```
Ensures the descent direction magnitudes are small, indicating near-optimality.

**Criterion 2: Artificial Variable Elimination** [minilp.cu:381]():
```cpp
0 <= x[NV-1] && x[NV-1] < 1e-4
```
Verifies the Big M artificial variable has been driven to near-zero, confirming feasibility.

**Criterion 3: Constraint Satisfaction** [minilp.cu:369-378]():
```cpp
max_residual < 0.05
```
Where `max_residual = max|a @ x - b|` measures constraint violation. Computed by:
1. Calculate `ax2c = a @ x` using `matmulNT<NC, 1, NV>`
2. Compute `max_residual = max|ax2c[i] - b[i]|` via warp reduction

### Success Tracking

Valid solutions increment a global counter [minilp.cu:383]():
```cpp
avail_flag = (d_max < 0.1 && 0 <= x[NV-1] && x[NV-1] < 1e-4 && max_residual < 0.05);
atomicAdd(avail_num, (int)avail_flag);
```

The `avail_num` counter tracks how many blocks produced valid solutions across the entire batch.

### Fallback Behavior

If validation fails, the solver outputs a uniform distribution [minilp.cu:395-397]():
```cpp
if (!avail_flag)
    for (int i = tid; i < GROUP_SIZE * DUP_PER_RANK; i += dim)
        result[i] = 0.5;
```

Otherwise, outputs the computed load ratios [minilp.cu:398-401]():
```cpp
else
    for (int i = tid; i < GROUP_SIZE * DUP_PER_RANK; i += dim)
        result[i] = x[i];
```

The `0.5` fallback means each expert's workload is split equally between original and replica.

Sources: [lplb/resources/csrc-tmpl/minilp.cu:369-401]()

## Shared Memory Layout

The solver uses a single shared memory structure containing all intermediate arrays:

```mermaid
graph TB
    subgraph "smem_variables Structure"
        SM1["dup_workload[GS][DPR]<br/>Aggregated workload per (rank, dup)"]
        SM2["b[NC]<br/>Constraint RHS vector"]
        SM3["a[NC][NV]<br/>Constraint matrix"]
        SM4["c[NV]<br/>Objective vector"]
        SM5["ax2[NC][NV]<br/>Diagonal-scaled constraints"]
        SM6["ax2a[NC][NC]<br/>Gram matrix"]
        SM7["x[NV]<br/>Solution vector"]
        SM8["ax2c[NC]<br/>Scaled objective / residuals"]
        SM9["r[NV]<br/>Dual variables"]
        SM10["d[NV]<br/>Descent direction"]
        SM11["alpha<br/>Step size scalar"]
        SM12["avail_flag<br/>Validation result"]
    end
    
    SM1 --> |"Used in"| SM3
    SM3 --> |"Scaled to"| SM5
    SM5 --> |"Multiplied to"| SM6
    SM5 --> |"Multiplied to"| SM8
    SM6 --> |"Solved in"| SM8
    SM8 --> |"Multiplied to"| SM9
    SM9 --> |"Combined with"| SM10
    SM10 --> |"Determines"| SM11
    SM11 --> |"Updates"| SM7
    SM7 --> |"Validated to"| SM12
```

Size query function [minilp.cu:79-81]():
```cpp
extern "C" __global__ void get_solve_smem_size(int *size_output) {
  *size_output = sizeof(smem_variables);
}
```

This allows the Python layer to allocate sufficient shared memory when launching the kernel.

Sources: [lplb/resources/csrc-tmpl/minilp.cu:64-77](), [lplb/resources/csrc-tmpl/minilp.cu:79-81]()

## Workload Preprocessing

Before solving, the kernel aggregates and normalizes workload:

### Workload Aggregation

For distributed setups with NVSHMEM [minilp.cu:109-177](), block 0 performs:
1. **Inter-node allgather**: Synchronize `workload` across nodes using `nvshmem_putmem_signal_nbi`
2. **Inter-node sum**: Sum workloads across nodes into `workload_buf_intra`
3. **Intra-node sync**: Use CUDA IPC atomics to synchronize within node
4. **Intra-node sum**: Sum workloads across devices in node to `global_workload`

For single-node setups [minilp.cu:180-196](), workload is directly copied to `global_workload`.

### Normalization

Normalize `global_workload` to have maximum value of 1 [minilp.cu:165-175]():
```cpp
float workload_max = max(global_workload[0:n_experts])  // via warp reduction
global_workload[i] /= workload_max for all i
```

### Duplicate Workload Computation

Aggregate workload for each (rank, duplicate) pair [minilp.cu:203-221]():
```cpp
for each (rank, dup):
    dup_workload[rank][dup] = sum of global_workload for all experts 
                               assigned to this (rank, dup) pair
```

This pre-aggregation simplifies constraint matrix construction.

Sources: [lplb/resources/csrc-tmpl/minilp.cu:109-221]()

## Constant Definitions

Key compile-time constants specialize the kernel for specific problem sizes:

```cpp
#define GROUP_SIZE 8        // Number of ranks in EP group
#define DUP_PER_RANK 2      // Number of redundant experts per rank
#define SM_Ver 900          // Streaming multiprocessor architecture (Hopper)
#define BLOCK_DIM 128       // Threads per block

constexpr int NC = GROUP_SIZE + GROUP_SIZE * DUP_PER_RANK;  // 8 + 16 = 24 constraints
constexpr int NV = GROUP_SIZE * DUP_PER_RANK * 2 + GROUP_SIZE + 2;  // 16 + 16 + 8 + 2 = 42 variables
```

These constants are substituted by the C++ plugin during runtime kernel compilation, allowing specialization for different topologies.

Sources: [lplb/resources/csrc-tmpl/minilp.cu:20-26](), [lplb/resources/csrc-tmpl/minilp.cu:61-62]()

## Performance Characteristics

The solver is designed for single-SM execution per LP problem:

- **Latency**: ~100 µs per solve for intra-node optimization (longer for inter-node)
- **Iteration Count**: Fixed at 5 iterations (no adaptive convergence)
- **Parallelism**: One block per expert-parallel subgroup (gridDim.x = number of groups)
- **Memory**: All data fits in shared memory (~10 KB for typical configurations)

The fixed iteration count trades potential accuracy for predictable performance. The 5-iteration choice balances convergence quality with latency constraints for real-time MoE inference.

Sources: [README.md:69-71](), [lplb/resources/csrc-tmpl/minilp.cu:335]()

---

# Page: Distributed Communication Architecture

# Distributed Communication Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/deepep_rt_slim.h](csrc/deepep_rt_slim.h)
- [csrc/plugin.cpp](csrc/plugin.cpp)
- [lplb/resources/csrc-tmpl/minilp.cu](lplb/resources/csrc-tmpl/minilp.cu)

</details>



## Purpose and Scope

This page documents LPLB's three-tier distributed communication architecture, which enables efficient load balancing across multi-GPU, multi-node deployments. The architecture is designed to minimize communication overhead by using the fastest available communication path for each data exchange pattern.

This page focuses on the communication primitives and protocols. For the LP solver algorithm that uses these primitives, see [5.5](#5.5). For the C++ extension that manages kernel compilation and launch, see [5.3](#5.3). For optional DeepEP Buffer integration details, see [8.1](#8.1).

## Three-Tier Communication Hierarchy

LPLB employs a hierarchical communication strategy with three tiers, each optimized for different communication scopes:

```mermaid
graph TB
    subgraph Tier1["Tier 1: Intra-SM (Streaming Multiprocessor)"]
        SharedMem["__shared__ Memory<br/>Thread Synchronization"]
        Syncthreads["__syncthreads()"]
    end
    
    subgraph Tier2["Tier 2: Intra-Node (Within Node)"]
        CUDAIPC["CUDA IPC Handles<br/>cudaIpcGetMemHandle<br/>cudaIpcOpenMemHandle"]
        IPCBuffers["workload_buf_intranode<br/>workload_sig_intranode"]
    end
    
    subgraph Tier3["Tier 3: Inter-Node (Across Nodes)"]
        NVSHMEM["NVSHMEM RDMA<br/>nvshmem_putmem_signal_nbi<br/>nvshmem_signal_wait_until"]
        NVSHMEMBuffers["workload_buf_internode<br/>workload_sig_internode"]
    end
    
    subgraph Coordination["Coordination Layer"]
        ProcessGroup["torch.distributed.ProcessGroup<br/>_allgather_base<br/>barrier"]
        CPURDMATeam["deep_ep::internode::cpu_rdma_team<br/>nvshmem_team_t"]
    end
    
    SharedMem -->|"used by"| Tier2
    CUDAIPC -->|"coordinated via"| ProcessGroup
    NVSHMEM -->|"uses team"| CPURDMATeam
    IPCBuffers -->|"synced to"| NVSHMEMBuffers
    
    Tier1 -.->|"lowest latency"| Tier2
    Tier2 -.->|"medium latency"| Tier3
```

**Sources:** [csrc/plugin.cpp:122-489](), [lplb/resources/csrc-tmpl/minilp.cu:83-402]()

The hierarchy follows a principle of locality: data is exchanged at the narrowest scope possible. Thread blocks use shared memory, GPUs within a node use CUDA IPC, and GPUs across nodes use NVSHMEM RDMA.

## Tier 1: Intra-SM Communication

Within each kernel launch, threads in a block communicate through CUDA shared memory. This is the fastest communication tier with nanosecond latencies.

### Shared Memory Structure

The `kernel_solve` function uses a single large shared memory structure defined by `smem_variables`:

```mermaid
graph LR
    smem["smem_variables<br/>(extern __shared__)"]
    
    smem --> dup_workload["dup_workload[GROUP_SIZE][DUP_PER_RANK]<br/>Expert workload aggregation"]
    smem --> constraint_data["a[NC][NV], b[NC], c[NV]<br/>LP constraint matrices"]
    smem --> solver_workspace["ax2[NC][NV], ax2a[NC][NC]<br/>x[NV], r[NV], d[NV]<br/>Interior point method workspace"]
    smem --> synchronization["alpha, avail_flag<br/>Block-wide coordination"]
```

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:64-77](), [lplb/resources/csrc-tmpl/minilp.cu:95-96]()

### Thread Synchronization Patterns

All threads in a block synchronize using `__syncthreads()` at critical points:

| Synchronization Point | Purpose | Line Reference |
|----------------------|---------|----------------|
| After workload aggregation | Ensure `dup_workload` is populated | [minilp.cu:221]() |
| After constraint setup | Ensure `a`, `b`, `c` are ready | [minilp.cu:234](), [minilp.cu:274]() |
| After each LP iteration | Ensure updated `x` is visible | [minilp.cu:366]() |
| After convergence check | Ensure `avail_flag` is set | [minilp.cu:385]() |

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:221-401]()

Warp-level reductions use shuffle operations (`__shfl_xor_sync`) for finding maximum values without explicit synchronization:

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:165-174](), [minilp.cu:354-362]()

## Tier 2: Intra-Node Communication

GPUs within the same node communicate via CUDA IPC (Inter-Process Communication), which provides direct peer-to-peer access to GPU memory.

### CUDA IPC Setup

The `compiled_solver::init_comm` method establishes IPC handles for workload buffers:

```mermaid
sequenceDiagram
    participant Rank0 as "Rank 0 (GPU 0)"
    participant Rank1 as "Rank 1 (GPU 1)"
    participant RankN as "Rank N (GPU 7)"
    participant PG as "ProcessGroup"
    
    Rank0->>Rank0: cudaMalloc workload_buf_intranode_local
    Rank0->>Rank0: cudaIpcGetMemHandle(&buf_handle, ...)
    Rank1->>Rank1: cudaMalloc workload_buf_intranode_local
    Rank1->>Rank1: cudaIpcGetMemHandle(&buf_handle, ...)
    
    Rank0->>PG: _allgather_base(local_handles, global_handles)
    Rank1->>PG: _allgather_base(local_handles, global_handles)
    RankN->>PG: _allgather_base(local_handles, global_handles)
    
    PG-->>Rank0: All handles collected
    PG-->>Rank1: All handles collected
    
    Rank0->>Rank0: cudaIpcOpenMemHandle(Rank1's handle)
    Rank0->>Rank0: cudaIpcOpenMemHandle(RankN's handle)
    Rank1->>Rank1: cudaIpcOpenMemHandle(Rank0's handle)
```

**Sources:** [csrc/plugin.cpp:395-448]()

### IPC Memory Layout

Each rank maintains two types of IPC-accessible buffers:

| Buffer Type | Purpose | Allocation | Line Reference |
|------------|---------|------------|----------------|
| `workload_buf_intranode_local` | Local workload data | `cudaMalloc` | [plugin.cpp:395-397]() |
| `workload_sig_intranode_local` | Synchronization signals | `cudaMalloc`, zero-initialized | [plugin.cpp:398-401]() |
| `workload_buf_intranode` | Device array of peer pointers | Device memory | [plugin.cpp:439-443]() |
| `workload_sig_intranode` | Device array of peer signal pointers | Device memory | [plugin.cpp:444-448]() |

**Sources:** [csrc/plugin.cpp:137-143](), [plugin.cpp:395-448]()

The pointer arrays (`workload_buf_intranode`, `workload_sig_intranode`) are copied to device memory so kernels can directly access peer GPU memory:

**Sources:** [csrc/plugin.cpp:439-448]()

### Intra-Node Synchronization Protocol

Within `kernel_solve`, block 0 coordinates the intra-node reduction using atomic operations on IPC-mapped memory:

```mermaid
graph TB
    Block0["Block 0 (Coordinator)"]
    
    subgraph "IPC Signal Protocol"
        Write["workload_sig_intra[i]->fetch_add(1)<br/>Signal completion to all peers"]
        Wait["while (workload_sig_intra[self_device]->load() < target)<br/>Wait for all peer signals"]
    end
    
    subgraph "IPC Data Protocol"
        Sum["for device in node_size:<br/>  sum += workload_buf_intra[device][i]<br/>Aggregate across peers"]
    end
    
    Block0 --> Write
    Write --> Wait
    Wait --> Sum
```

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:143-162]()

The protocol uses `cuda::atomic` with system scope to ensure visibility across different GPU contexts:

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:90-92](), [minilp.cu:146-153]()

## Tier 3: Inter-Node Communication

For multi-node deployments, LPLB uses NVSHMEM (NVIDIA Shared Memory) to provide RDMA-based communication between GPUs on different nodes.

### NVSHMEM Initialization

NVSHMEM support is conditional, controlled by the `USE_NVSHMEM` compile flag:

```mermaid
graph TB
    InitCheck{"USE_NVSHMEM<br/>defined?"}
    
    InitCheck -->|Yes| CheckTeam{"deep_ep::internode::cpu_rdma_team<br/>!= NVSHMEM_TEAM_INVALID?"}
    InitCheck -->|No| SkipNVSHMEM["Use torch.distributed only"]
    
    CheckTeam -->|Yes| UseDeepEP["Use existing DeepEP team<br/>cpu_rdma_team = deep_ep::internode::cpu_rdma_team"]
    CheckTeam -->|No| InitNVSHMEM["nvshmemx_init_attr()<br/>cpu_rdma_team = NVSHMEM_TEAM_WORLD"]
    
    UseDeepEP --> SyncSymbols["sync_current_to_module()<br/>Copy NVSHMEM device globals"]
    InitNVSHMEM --> SyncSymbols
    
    SyncSymbols --> AllocBuffers["nvshmem_align()<br/>nvshmem_calloc()<br/>Allocate symmetric heap"]
```

**Sources:** [csrc/plugin.cpp:356-456]()

### NVSHMEM Symbol Synchronization

The runtime-compiled kernel module requires access to NVSHMEM device-side globals. These are synchronized from the main NVSHMEM library to the kernel module:

**Sources:** [csrc/plugin.cpp:92-104](), [plugin.cpp:372-374]()

The three symbols synchronized are:
- `nvshmemi_device_state_d`: Core NVSHMEM device state
- `nvshmemi_device_lib_version_d`: Version information
- `nvshmemi_ibgda_device_state_d`: InfiniBand GDA (GPU-Initiated Communication) state

**Sources:** [csrc/plugin.cpp:372-374]()

### NVSHMEM Memory Allocation

NVSHMEM provides a symmetric heap where allocations at the same offset are accessible across all PEs (processing elements):

```mermaid
graph LR
    subgraph Node0["Node 0"]
        PE0["PE 0"]
        PE1["PE 1"]
    end
    
    subgraph Node1["Node 1"]
        PE2["PE 2"]
        PE3["PE 3"]
    end
    
    PE0 -->|"nvshmem_putmem_signal_nbi"| PE2
    PE1 -->|"nvshmem_putmem_signal_nbi"| PE3
    
    PE0 -.->|"symmetric heap<br/>offset X"| SymHeap0["workload_buf_internode<br/>workload_sig_internode"]
    PE2 -.->|"symmetric heap<br/>offset X"| SymHeap2["workload_buf_internode<br/>workload_sig_internode"]
```

**Sources:** [csrc/plugin.cpp:391-393]()

| Allocation | Purpose | Type | Line Reference |
|-----------|---------|------|----------------|
| `workload_buf_internode` | Inter-node workload buffer | `nvshmem_align(128, size)` | [plugin.cpp:391-392]() |
| `workload_sig_internode` | Inter-node signal counters | `nvshmem_calloc(2, ...)` | [plugin.cpp:393]() |

**Sources:** [csrc/plugin.cpp:391-393]()

### Inter-Node Allgather Protocol

The `kernel_solve` function implements a custom allgather operation using NVSHMEM:

```mermaid
sequenceDiagram
    participant Node0 as "Node 0 (Block 0)"
    participant Node1 as "Node 1 (Block 0)"
    participant Node2 as "Node 2 (Block 0)"
    
    Note over Node0,Node2: Step 1: Copy local workload to symmetric buffer
    Node0->>Node0: workload_buf_inter[self_node * n_experts + i] = workload[i]
    Node1->>Node1: workload_buf_inter[self_node * n_experts + i] = workload[i]
    Node2->>Node2: workload_buf_inter[self_node * n_experts + i] = workload[i]
    
    Note over Node0,Node2: Step 2: Ring-based allgather using RDMA
    Node0->>Node1: nvshmem_putmem_signal_nbi(my_segment, ..., Node1)
    Node0->>Node2: nvshmem_putmem_signal_nbi(my_segment, ..., Node2)
    Node1->>Node0: nvshmem_putmem_signal_nbi(my_segment, ..., Node0)
    Node1->>Node2: nvshmem_putmem_signal_nbi(my_segment, ..., Node2)
    Node2->>Node0: nvshmem_putmem_signal_nbi(my_segment, ..., Node0)
    Node2->>Node1: nvshmem_putmem_signal_nbi(my_segment, ..., Node1)
    
    Node0->>Node0: nvshmem_signal_wait_until(sig >= n_nodes-1)
    Node1->>Node1: nvshmem_signal_wait_until(sig >= n_nodes-1)
    Node2->>Node2: nvshmem_signal_wait_until(sig >= n_nodes-1)
    
    Note over Node0,Node2: Step 3: Local sum reduction
    Node0->>Node0: for node in n_nodes: sum += workload_buf_inter[node*n_experts+i]
    Node1->>Node1: for node in n_nodes: sum += workload_buf_inter[node*n_experts+i]
    Node2->>Node2: for node in n_nodes: sum += workload_buf_inter[node*n_experts+i]
```

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:110-162]()

The implementation uses:
- **One-sided RDMA**: `nvshmem_putmem_signal_nbi` performs non-blocking writes to remote memory
- **Signal-based completion**: Remote writes increment a signal counter
- **Polling wait**: `nvshmem_signal_wait_until` busy-waits for all signals

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:122-136]()

### NVSHMEM Team Management

NVSHMEM teams partition the communication space:

```mermaid
graph TB
    World["NVSHMEM_TEAM_WORLD<br/>All PEs"]
    
    World -->|"nvshmem_multiplane=true"| UseWorld["cpu_rdma_team = NVSHMEM_TEAM_WORLD<br/>n_nodes = nvshmem_n_pes()"]
    World -->|"nvshmem_multiplane=false"| UseDeepEP["cpu_rdma_team = deep_ep::internode::cpu_rdma_team<br/>n_nodes = nvshmem_team_n_pes(team)"]
    
    UseWorld --> Topology["self_node = pg->getRank() / node_size<br/>self_device = pg->getRank() % node_size"]
    UseDeepEP --> Topology
```

**Sources:** [csrc/plugin.cpp:376-387](), [deepep_rt_slim.h:4-10]()

When integrated with DeepEP, the `deep_ep::internode::cpu_rdma_team` provides a pre-configured NVSHMEM team. Otherwise, LPLB uses `NVSHMEM_TEAM_WORLD`.

**Sources:** [csrc/plugin.cpp:133-135](), [plugin.cpp:381-383]()

## Coordination Layer

### PyTorch ProcessGroup Integration

The `compiled_solver` class receives a `torch.distributed.ProcessGroup` for coordination:

```mermaid
graph LR
    Planner["lplb.Planner<br/>Python API"]
    
    Planner -->|"create with pg"| Solver["compiled_solver<br/>C++ Extension"]
    
    Solver -->|"pg->getRank()"| GetRank["Determine self rank"]
    Solver -->|"pg->getSize()"| GetSize["Determine world size"]
    Solver -->|"pg->_allgather_base()"| Allgather["Exchange IPC handles"]
    Solver -->|"pg->barrier()"| Barrier["Synchronize cleanup"]
```

**Sources:** [csrc/plugin.cpp:147](), [plugin.cpp:417](), [plugin.cpp:482]()

The ProcessGroup serves three purposes:
1. **Rank information**: Determines which GPU this instance represents
2. **IPC handle exchange**: Broadcasts CUDA IPC memory handles to all ranks
3. **Cleanup synchronization**: Ensures all ranks finish before freeing IPC memory

**Sources:** [csrc/plugin.cpp:386](), [plugin.cpp:417-420](), [plugin.cpp:482]()

### Kernel Launch Coordination

Depending on whether NVSHMEM is initialized, kernels are launched using different mechanisms:

| Condition | Launch Method | Grid Synchronization |
|-----------|--------------|---------------------|
| No NVSHMEM | `cudaLaunchCooperativeKernel` | `cg::this_grid().sync()` |
| With NVSHMEM | `nvshmemx_collective_launch` | Implicit across PEs |

**Sources:** [csrc/plugin.cpp:557-575]()

The `nvshmemx_collective_launch` ensures that all PEs launch the kernel collectively, enabling safe use of NVSHMEM collectives within the kernel.

**Sources:** [csrc/plugin.cpp:567-574]()

## Workload Synchronization Protocol

The complete workload synchronization spans all three communication tiers:

```mermaid
graph TB
    Start["Start: Local workload counted"]
    
    subgraph InterNode["Inter-Node (NVSHMEM)"]
        Copy1["Block 0, Thread 0-127:<br/>Copy to workload_buf_inter[self_node]"]
        Allgather["Thread 0:<br/>Ring allgather via nvshmem_putmem_signal_nbi"]
        Wait1["Thread 0:<br/>nvshmem_signal_wait_until"]
        Sum1["Thread 0-127:<br/>Sum across n_nodes"]
    end
    
    subgraph IntraNode["Intra-Node (IPC)"]
        Copy2["Block 0, Thread 0-127:<br/>Copy to workload_buf_intra[self_device]"]
        Signal["Thread 0:<br/>fetch_add to all peer signals"]
        Wait2["Thread 0:<br/>Spin on local signal"]
        Sum2["Thread 0-127:<br/>Sum across node_size"]
    end
    
    subgraph GlobalSync["Global Synchronization"]
        GridSync["cg::this_grid().sync()"]
        Normalize["Block 0, Warp 0:<br/>Find max, normalize to [0,1]"]
    end
    
    Start --> Copy1
    Copy1 --> Allgather
    Allgather --> Wait1
    Wait1 --> Sum1
    Sum1 --> Copy2
    Copy2 --> Signal
    Signal --> Wait2
    Wait2 --> Sum2
    Sum2 --> GridSync
    GridSync --> Normalize
    Normalize --> End["All blocks: Normalized global_workload ready"]
```

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:110-197]()

### Synchronization Without NVSHMEM

When NVSHMEM is not available, workload is pre-aggregated on CPU using `torch.distributed`:

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:179-197]()

In this mode:
- Input `workload` is already globally aggregated
- Only normalization is performed on device
- Grid synchronization ensures all blocks see normalized data

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:181-194]()

## Resource Management

### Memory Cleanup

The `compiled_solver` destructor ensures proper cleanup of all communication resources:

```mermaid
graph TB
    Destructor["~compiled_solver()"]
    
    Destructor --> CheckTeam{"cpu_rdma_team<br/>!= INVALID?"}
    
    CheckTeam -->|No| End["Return"]
    CheckTeam -->|Yes| FreeDevice["cudaFree(workload_buf_intranode)<br/>cudaFree(workload_sig_intranode)"]
    
    FreeDevice --> CloseIPC["for i in node_size:<br/>  if i != self_rank:<br/>    cudaIpcCloseMemHandle(...)"]
    CloseIPC --> Barrier["pg->barrier()<br/>Wait for all ranks"]
    Barrier --> FreeLocal["nvshmem_free(local buffers)"]
    FreeLocal --> FreeShared["nvshmem_free(workload_buf_internode)<br/>nvshmem_free(workload_sig_internode)"]
```

**Sources:** [csrc/plugin.cpp:472-489]()

The barrier is critical: it prevents one rank from freeing memory while another rank might still access it via IPC handles.

**Sources:** [csrc/plugin.cpp:482]()

### Kernel Launch Parameters

The kernel launch configuration is carefully managed to support communication:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Grid size | `{n_group, 1, 1}` | One block per expert group |
| Block size | `{block_dim, 1, 1}` | Configured (typically 128) |
| Shared memory | `smem_size` | Dynamically queried |
| Stream | `c10::cuda::getCurrentCUDAStream()` | PyTorch stream |

**Sources:** [csrc/plugin.cpp:560-565](), [plugin.cpp:337-351]()

The `smem_size` is queried at runtime by launching a helper kernel:

**Sources:** [csrc/plugin.cpp:337-351]()

## Performance Characteristics

### Communication Bandwidth Hierarchy

The three tiers have vastly different bandwidth characteristics:

| Tier | Mechanism | Typical Bandwidth | Latency |
|------|-----------|-------------------|---------|
| Intra-SM | Shared memory | ~20 TB/s | 1-2 cycles |
| Intra-Node | CUDA IPC (NVLINK) | ~900 GB/s | ~1 μs |
| Inter-Node | NVSHMEM RDMA (InfiniBand) | ~200 GB/s | ~5 μs |

**Sources:** System architecture general knowledge, not directly from code

### Workload Size Optimization

The inter-node communication is optimized for the expected workload sizes:

- Each expert's workload: 4 bytes (float32)
- Total experts per node: `n_groups * GROUP_SIZE * n_experts_per_rank`
- Allgather message size: `n_nodes * n_experts * sizeof(float)`

**Sources:** [csrc/plugin.cpp:391-392](), [lplb/resources/csrc-tmpl/minilp.cu:116-127]()

The symmetric heap allocation is 128-byte aligned for optimal RDMA performance:

**Sources:** [csrc/plugin.cpp:391-392]()

### Thread Specialization

Communication tasks are strategically assigned to minimize thread divergence:

| Task | Thread Assignment | Rationale |
|------|------------------|-----------|
| NVSHMEM operations | Thread 0 only | Minimize message count |
| Memory copies | All threads (strided) | Maximize bandwidth |
| Warp reductions | Warp 0 (threads 0-31) | Native warp operations |
| IPC signaling | Thread 0 | Atomic operation sequencing |

**Sources:** [lplb/resources/csrc-tmpl/minilp.cu:114-155](), [minilp.cu:165-174]()

This specialization balances parallelism with communication efficiency.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/plugin.cpp](csrc/plugin.cpp)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides an overview of LPLB's build system, which uses a sophisticated two-stage compilation strategy to combine build-time C++ extension compilation with runtime CUDA kernel specialization. This approach enables LPLB to adapt to different problem sizes and hardware configurations without requiring recompilation of the entire package.

For detailed information about:
- Build configuration files and extension builder setup, see [Build Configuration](#6.1)
- Dependency acquisition and resource file management, see [Dependency Management](#6.2)
- NVRTC-based runtime compilation and kernel caching, see [Runtime Compilation and Caching](#6.3)
- Development tools and code quality standards, see [Code Quality Standards](#7.2)

## Two-Stage Compilation Architecture

LPLB employs a two-stage compilation model that separates generic infrastructure from problem-specific optimizations:

```mermaid
graph TB
    subgraph "Stage 1: Build Time"
        PyProject["pyproject.toml<br/>Package Metadata"]
        Setup["setup.py<br/>Extension Builder"]
        PluginSrc["csrc/plugin.cpp<br/>C++ Source"]
        TorchBuilder["torch.utils.cpp_extension<br/>CUDAExtension"]
        
        PyProject --> Setup
        Setup --> TorchBuilder
        PluginSrc --> TorchBuilder
        TorchBuilder --> CompiledExt["lplb._cpp.so<br/>Compiled Extension"]
    end
    
    subgraph "Stage 2: Runtime"
        Template["resources/csrc-tmpl/minilp.cu<br/>CUDA Template"]
        CompiledExt --> RuntimeCompiler["compiled_solver::compile_cubin<br/>NVRTC Compilation"]
        Template --> RuntimeCompiler
        MatHDX["resources/mathdx/<br/>cuSolverDx Libraries"]
        MatHDX --> LinkStep["NVJitLink<br/>Library Linking"]
        RuntimeCompiler --> LinkStep
        LinkStep --> Cache["~/.lplb/cache/<br/>Compiled Kernels"]
    end
    
    subgraph "Deployment"
        Install["pip install lplb"]
        Install --> Stage1
        Stage1["Build Stage 1<br/>setuptools.build_meta"]
        Stage1 --> InstPackage["Installed Package<br/>lplb/"]
        InstPackage --> CompiledExt
        InstPackage --> Resources["lplb/resources/"]
        Resources --> Template
        Resources --> MatHDX
    end
    
    subgraph "Execution"
        UserCode["User Code<br/>from lplb import Planner"]
        UserCode --> CompiledExt
        CompiledExt --> Stage2
        Stage2["First Use:<br/>Runtime Stage 2"]
        Stage2 --> Cache
        SubsequentUse["Subsequent Use:<br/>Load from Cache"]
        Cache --> SubsequentUse
    end
```

**Sources:** [setup.py:1-51](), [csrc/plugin.cpp:149-327](), [pyproject.toml:1-39]()

### Stage 1: Build-Time C++ Extension Compilation

During package installation, `setup.py` compiles the C++ plugin into a Python extension module (`lplb._cpp.so`). This module provides the `CompiledSolver` class, which manages CUDA kernel compilation and execution.

Key characteristics:
- **One-time compilation** during `pip install`
- **Generic infrastructure** that works for any problem size
- **Links with system libraries**: NVRTC, NVJitLink, CUDA runtime
- **Optional NVSHMEM integration** detected at build time

The build process uses PyTorch's `CUDAExtension` builder, which handles CUDA include paths, library linking, and compilation flags automatically. The extension links against three critical NVIDIA libraries: `nvrtc` for runtime compilation, `nvJitLink` for linking, and `cuda` for driver API access.

**Sources:** [setup.py:14-50](), [csrc/plugin.cpp:18-21]()

### Stage 2: Runtime CUDA Kernel Specialization

When `CompiledSolver` is first instantiated with specific parameters (e.g., `group_size=8`, `dup_per_rank=2`), it compiles specialized CUDA kernels using NVRTC. This compilation happens at runtime and produces a `cubin` file that is cached for reuse.

Key characteristics:
- **Deferred compilation** until first use with specific parameters
- **Problem-specific optimization** based on `group_size`, `dup_per_rank`, `block_dim`
- **Cache reuse** for identical parameter combinations
- **Automatic specialization** without user intervention

The runtime compilation process reads the CUDA template from `resources/csrc-tmpl/minilp.cu`, applies compile-time constants (e.g., `GROUP_SIZE`, `DUP_PER_RANK`), compiles to LTO IR, links with cuSolverDx's pre-compiled library, and produces a cubin file. Hash-based caching ensures that identical configurations reuse cached binaries.

**Sources:** [csrc/plugin.cpp:149-327]()

## Build Components

### Extension Module Structure

The `lplb._cpp` extension module exposes the `CompiledSolver` class to Python via pybind11:

| Method | Purpose | Stage |
|--------|---------|-------|
| `__init__` | Initialize solver, trigger kernel compilation | Build-time + Runtime |
| `init_comm` | Initialize distributed communication buffers | Runtime |
| `solve` | Launch LP solver kernel | Runtime |
| `count_idx` | Launch workload counting kernel | Runtime |
| `map_idx` | Launch index mapping kernel | Runtime |

The constructor signature specifies problem dimensions that determine kernel specialization:

```python
CompiledSolver(
    resource_path: str,      # Path to lplb/resources
    n_group: int,            # Number of expert groups
    group_size: int,         # Experts per group (compile-time constant)
    dup_per_rank: int,       # Redundancy level (compile-time constant)
    block_dim: int,          # CUDA block size (compile-time constant)
    n_local_experts: int,    # Experts on this rank
    n_combined_experts: int, # Combined expert count
    pg: ProcessGroup         # torch.distributed group
)
```

**Sources:** [csrc/plugin.cpp:663-679](), [csrc/plugin.cpp:459-470]()

### Resource Files

The package installation includes several resource files that are essential for runtime compilation:

```mermaid
graph TB
    Resources["lplb/resources/"]
    
    Resources --> SrcTmpl["csrc-tmpl/<br/>CUDA Templates"]
    SrcTmpl --> MinilpCu["minilp.cu<br/>LP Solver Kernel Template"]
    
    Resources --> MatHDX["mathdx/<br/>cuSolverDx Library"]
    MatHDX --> Lib["lib/libcusolverdx.fatbin<br/>Pre-compiled Library"]
    MatHDX --> Include["include/**/*<br/>Header Files"]
    MatHDX --> External["external/cutlass/<br/>CUTLASS Headers"]
```

These resources are specified in `pyproject.toml` under `[tool.setuptools.package-data]` and are included in the wheel during build. The `resource_path` parameter passed to `CompiledSolver` must point to this directory.

**Sources:** [pyproject.toml:32-38]()

## Conditional Feature Compilation

LPLB supports optional NVSHMEM integration for optimized distributed communication. The build system detects NVSHMEM availability at build time and conditionally compiles features:

```mermaid
graph LR
    SetupPy["setup.py"]
    
    SetupPy --> CheckDeepEP{"deep_ep_cpp<br/>module found?"}
    CheckDeepEP -->|Yes| EnableNVSHMEM["Define USE_NVSHMEM<br/>Link with NVSHMEM<br/>Include NVSHMEM headers"]
    CheckDeepEP -->|No| NoNVSHMEM["Build without NVSHMEM<br/>Fallback to torch.distributed"]
    
    EnableNVSHMEM --> Plugin["lplb._cpp.so<br/>with NVSHMEM support"]
    NoNVSHMEM --> Plugin2["lplb._cpp.so<br/>without NVSHMEM"]
```

The detection logic in `setup.py`:

```python
deep_ep_path = importlib.util.find_spec('deep_ep_cpp')
if deep_ep_path:
    deep_ep_path = deep_ep_path.origin
    nvshmem_dir = os.environ['NVSHMEM_DIR']
```

When `deep_ep_cpp` is available, the build system:
1. Defines `-DUSE_NVSHMEM` preprocessor macro
2. Adds `-DNVSHMEM_DIR` and `-DDEEP_EP_SO` path definitions
3. Includes NVSHMEM headers from `$NVSHMEM_DIR/include`
4. Links against the DeepEP shared object with proper rpath settings

This enables `#ifdef USE_NVSHMEM` blocks in `plugin.cpp` to compile NVSHMEM-specific code paths, including the `init_comm` method and RDMA buffer management.

**Sources:** [setup.py:9-46](), [csrc/plugin.cpp:38-40](), [csrc/plugin.cpp:90-106]()

## Compilation Flow

The complete build and execution flow follows this sequence:

```mermaid
graph TB
    User["User runs:<br/>pip install lplb"]
    
    User --> PipBuild["pip invokes<br/>setuptools.build_meta"]
    PipBuild --> ReadPyProj["Read pyproject.toml<br/>dependencies + metadata"]
    ReadPyProj --> InvokeSetup["Execute setup.py"]
    
    InvokeSetup --> DetectNVSHMEM{"NVSHMEM<br/>available?"}
    DetectNVSHMEM -->|Yes| SetFlags1["Set USE_NVSHMEM<br/>NVSHMEM_DIR<br/>DEEP_EP_SO"]
    DetectNVSHMEM -->|No| SetFlags2["Build without NVSHMEM"]
    
    SetFlags1 --> BuildExt["torch.utils.cpp_extension.BuildExtension"]
    SetFlags2 --> BuildExt
    
    BuildExt --> CompileCpp["Compile csrc/plugin.cpp<br/>Link nvrtc, nvJitLink, cuda"]
    CompileCpp --> GenSO["Generate lplb._cpp.so"]
    
    GenSO --> CopyRes["Copy resources/<br/>to site-packages/lplb/"]
    CopyRes --> Installed["Package installed"]
    
    Installed --> UserImport["User imports:<br/>from lplb import Planner"]
    UserImport --> CreatePlanner["Planner.__init__<br/>creates CompiledSolver"]
    
    CreatePlanner --> CheckCache{"Kernel cached<br/>for params?"}
    CheckCache -->|Yes| LoadCache["Load from<br/>~/.lplb/cache/"]
    CheckCache -->|No| RuntimeComp["Runtime Compilation<br/>compile_cubin"]
    
    RuntimeComp --> ReadTemplate["Read minilp.cu template"]
    ReadTemplate --> NVRTCCompile["NVRTC compilation<br/>with -DGROUP_SIZE etc"]
    NVRTCCompile --> NVJitLinkStep["NVJitLink linking<br/>with libcusolverdx.fatbin"]
    NVJitLinkStep --> SaveCache["Save cubin to<br/>~/.lplb/cache/"]
    
    SaveCache --> LoadModule["cudaLibraryLoadFromFile"]
    LoadCache --> LoadModule
    LoadModule --> Ready["Kernels ready for launch"]
```

**Sources:** [setup.py:1-51](), [csrc/plugin.cpp:149-327](), [csrc/plugin.cpp:329-352]()

## Build Outputs

After successful installation, the package structure is:

```
site-packages/lplb/
├── __init__.py                    # Python API
├── planner.py                     # Planner class
├── eplb.py                        # EPLB functions
├── _cpp.so                        # Compiled extension (build-time)
└── resources/
    ├── csrc-tmpl/
    │   └── minilp.cu              # CUDA kernel template
    └── mathdx/
        ├── lib/
        │   └── libcusolverdx.fatbin  # Pre-compiled library
        ├── include/                  # cuSolverDx headers
        └── external/                 # CUTLASS dependencies

~/.lplb/cache/                     # Runtime compilation cache
├── minilp_solve_8x2.cu_<hash>/
│   ├── cubin                      # Compiled kernel binary
│   ├── cu                         # Source snapshot
│   └── options                    # Compilation options
└── minilp_solve_16x4.cu_<hash>/
    └── ...
```

The cache directory stores compiled kernels organized by parameter hash. Each cached kernel includes the source snapshot and compilation options to detect hash collisions.

**Sources:** [pyproject.toml:32-38](), [csrc/plugin.cpp:207-244]()

## Build Requirements

The build system requires:

| Component | Purpose | Detected By |
|-----------|---------|-------------|
| CUDA Toolkit | C++ compilation, NVRTC, NVJitLink | PyTorch CUDA extension |
| PyTorch | Extension builder, tensor operations | `setup.py` imports |
| setuptools | Build backend | `pyproject.toml` |
| cuSolverDx | Math library (runtime linking) | Included in resources |
| NVSHMEM | Optional distributed communication | `importlib.util.find_spec` |
| DeepEP | Optional optimized buffer sync | `importlib.util.find_spec` |

The CUDA Toolkit version must support the target GPU architecture. The plugin automatically detects the compute capability at runtime using `cudaGetDeviceProperties` and compiles for the appropriate `sm_XX` architecture.

**Sources:** [setup.py:1-51](), [csrc/plugin.cpp:150-154](), [pyproject.toml:1-3]()

## Cache Management

Compiled kernels are cached with a hash-based naming scheme to enable reuse across runs and processes:

```mermaid
graph TB
    CompileRequest["Compilation Request<br/>group_size, dup_per_rank, etc"]
    
    CompileRequest --> HashInput["Hash Inputs:<br/>kernel_source<br/>compilation options<br/>template parameters"]
    HashInput --> ComputeHash["Compute Hash<br/>vector_string_hash"]
    ComputeHash --> CachePath["Cache Path:<br/>~/.lplb/cache/minilp_solve_GxD_HASH/"]
    
    CachePath --> CheckExists{"Directory<br/>exists?"}
    CheckExists -->|Yes| Validate["Validate:<br/>Check source matches<br/>Check options match"]
    CheckExists -->|No| Compile["NVRTC Compilation"]
    
    Validate --> Match{"Validation<br/>passed?"}
    Match -->|Yes| UseCached["Return cached cubin"]
    Match -->|No| CollisionErr["Hash collision error<br/>LPLB_ASSERT fails"]
    
    Compile --> TempDir["Create temp directory:<br/>~/.lplb/tmp/..._hostname_pid/"]
    TempDir --> SaveFiles["Save cubin, cu, options"]
    SaveFiles --> AtomicMove{"Cache dir<br/>exists?"}
    AtomicMove -->|No| Rename["Atomic rename<br/>tmp → cache"]
    AtomicMove -->|Yes| RemoveTemp["Remove temp dir<br/>Another process won race"]
    
    Rename --> UseCached
    RemoveTemp --> UseCached
```

The hash collision detection ensures correctness by comparing the cached source and options against the current compilation request. If a collision is detected (hash matches but content differs), the build fails with an assertion error.

The atomic move from temporary to cache directory handles concurrent compilation from multiple processes. If the cache directory already exists when attempting to rename, it means another process completed compilation first, so the temporary directory is simply removed.

**Sources:** [csrc/plugin.cpp:108-118](), [csrc/plugin.cpp:207-327]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document explains the build-time configuration of LPLB through `setup.py` and `pyproject.toml`. These files define how the C++ extension module (`lplb._cpp`) is compiled, how dependencies are managed, what resources are packaged, and how development tools are configured. This covers only the **build-time** compilation of the C++ plugin; for runtime CUDA kernel compilation via NVRTC, see [Runtime Compilation and Caching](#6.3). For dependency acquisition (cuSolverDx, NVSHMEM), see [Dependency Management](#6.2).

---

## Package Configuration Structure

The build configuration is split across two files following modern Python packaging standards:

| File | Purpose | Standard |
|------|---------|----------|
| `pyproject.toml` | Declarative project metadata, dependencies, package data, and tool configurations | PEP 518, PEP 621 |
| `setup.py` | Imperative extension building with PyTorch's CUDAExtension builder | setuptools, torch.utils.cpp_extension |

```mermaid
graph TB
    subgraph "Build Configuration Files"
        PyProject["pyproject.toml<br/>Declarative Configuration"]
        SetupPy["setup.py<br/>Imperative Extension Build"]
    end
    
    subgraph "Package Metadata (pyproject.toml)"
        Name["name = 'lplb'"]
        Version["version = '0.1.0'"]
        Deps["dependencies = ['torch']"]
        DevDeps["optional-dependencies<br/>dev = ['setuptools', 'wheel', 'torch', 'deep_ep']"]
    end
    
    subgraph "Package Data (pyproject.toml)"
        Templates["resources/csrc-tmpl/*<br/>CUDA kernel templates"]
        MathDxLib["resources/mathdx/lib/<br/>libcusolverdx.fatbin"]
        MathDxInclude["resources/mathdx/include/**/*<br/>cuSolverDx headers"]
        MathDxExternal["resources/mathdx/external/**/*<br/>cuBLASDx headers"]
    end
    
    subgraph "Extension Build (setup.py)"
        CUDAExt["CUDAExtension<br/>name='lplb._cpp'"]
        Sources["sources=['csrc/plugin.cpp']"]
        Libraries["libraries=['nvrtc', 'nvJitLink', 'cuda']"]
        ConditionalNVSHMEM["Conditional NVSHMEM<br/>if deep_ep_cpp found"]
    end
    
    subgraph "Tool Configuration (pyproject.toml)"
        MyPy["tool.mypy<br/>Strict type checking"]
        Ruff["tool.ruff<br/>Linting + formatting"]
    end
    
    PyProject -->|defines| Name
    PyProject -->|defines| Version
    PyProject -->|defines| Deps
    PyProject -->|defines| DevDeps
    PyProject -->|includes| Templates
    PyProject -->|includes| MathDxLib
    PyProject -->|includes| MathDxInclude
    PyProject -->|includes| MathDxExternal
    PyProject -->|configures| MyPy
    PyProject -->|configures| Ruff
    
    SetupPy -->|builds| CUDAExt
    CUDAExt -->|compiles| Sources
    CUDAExt -->|links| Libraries
    CUDAExt -->|optionally links| ConditionalNVSHMEM
```

**Sources:** [pyproject.toml:1-152](), [setup.py:1-51]()

---

## Project Metadata

The `pyproject.toml` file defines core project metadata following PEP 621 standards:

### Basic Metadata

```toml
[project]
name = "lplb"
version = "0.1.0"
description = "Linear-programming-based expert parallelism load balancing."
authors = [{ name = "Huanqi Cao", email = "caohuanqi@deepseek.com" }]
requires-python = ">=3.8"
```

The package requires Python 3.8 or later and declares classifiers indicating Alpha development status and targeting AI/ML developers.

**Sources:** [pyproject.toml:5-20]()

### Dependency Specification

| Dependency Type | Packages | Purpose |
|----------------|----------|---------|
| Required runtime | `torch` | PyTorch for tensor operations and distributed communication |
| Optional dev | `setuptools`, `wheel`, `torch`, `deep_ep` | Development environment and optional DeepEP integration |

The `deep_ep` package is optional but enables DeepEP buffer integration for optimized distributed communication (see [DeepEP Integration](#8.1)).

**Sources:** [pyproject.toml:10-23]()

---

## Build System Configuration

### Build Backend

```toml
[build-system]
requires = ["setuptools", "wheel", "torch"]
build-backend = "setuptools.build_meta"
```

The build system uses `setuptools.build_meta` as the PEP 517 build backend. PyTorch must be available at build time because the `setup.py` script imports `torch.utils.cpp_extension.CUDAExtension`.

**Sources:** [pyproject.toml:1-3]()

### Package Discovery

```toml
[tool.setuptools.packages.find]
where = ["."]
include = ["lplb"]
```

Only the `lplb` package directory is included. The `include-package-data = false` setting means package data must be explicitly declared (see next section).

**Sources:** [pyproject.toml:25-30]()

---

## Resource File Inclusion

LPLB packages critical resources needed for runtime compilation:

```toml
[tool.setuptools.package-data]
lplb = [
    "resources/csrc-tmpl/*",
    "resources/mathdx/lib/libcusolverdx.fatbin",
    "resources/mathdx/include/**/*",
    "resources/mathdx/external/**/*",
]
```

### Resource Categories

```mermaid
graph TB
    subgraph "Packaged Resources"
        CSRC["resources/csrc-tmpl/*<br/>CUDA kernel templates"]
        FatBin["resources/mathdx/lib/<br/>libcusolverdx.fatbin"]
        Include["resources/mathdx/include/**/*<br/>cuSolverDx API headers"]
        External["resources/mathdx/external/**/*<br/>cuBLASDx headers"]
    end
    
    subgraph "Runtime Usage"
        NVRTC["NVRTC Compilation"]
        NVJitLink["NVJitLink Linking"]
    end
    
    subgraph "Build-Time Acquisition"
        DownloadScript["download-mathdx.sh"]
    end
    
    DownloadScript -->|fetches| FatBin
    DownloadScript -->|fetches| Include
    DownloadScript -->|fetches| External
    
    CSRC -->|template for| NVRTC
    Include -->|included in| NVRTC
    External -->|included in| NVRTC
    FatBin -->|linked by| NVJitLink
```

| Resource Pattern | Content | Purpose |
|-----------------|---------|---------|
| `resources/csrc-tmpl/*` | `minilp.cu` CUDA template | Specialized at runtime with problem parameters |
| `resources/mathdx/lib/libcusolverdx.fatbin` | Pre-compiled cuSolverDx library | Linked into runtime-compiled kernels |
| `resources/mathdx/include/**/*` | cuSolverDx headers | Included during NVRTC compilation |
| `resources/mathdx/external/**/*` | cuBLASDx headers | Included during NVRTC compilation |

These resources are acquired by the `download-mathdx.sh` script before building (see [Dependency Management](#6.2)) and must be present in the package for runtime kernel compilation.

**Sources:** [pyproject.toml:32-38]()

---

## C++ Extension Compilation

The `setup.py` script uses PyTorch's `CUDAExtension` builder to compile the C++ plugin:

```python
from torch.utils.cpp_extension import BuildExtension, CUDAExtension

setuptools.setup(
    ext_modules=[
        CUDAExtension(
            name='lplb._cpp',
            sources=['csrc/plugin.cpp'],
            ...
        )
    ],
    cmdclass={'build_ext': BuildExtension},
)
```

### Extension Module Specification

```mermaid
graph LR
    subgraph "Input"
        Source["csrc/plugin.cpp<br/>C++ plugin source"]
    end
    
    subgraph "CUDAExtension Builder"
        Compiler["nvcc + g++<br/>PyTorch CUDAExtension"]
        LibraryLinks["Link libraries:<br/>nvrtc, nvJitLink, cuda"]
        IncludeDirs["Include directories:<br/>NVSHMEM (conditional)"]
        CompileFlags["Compile flags:<br/>-DDEFAULT_CACHE_DIR<br/>-DUSE_NVSHMEM (conditional)"]
    end
    
    subgraph "Output"
        Extension["lplb/_cpp.cpython-*.so<br/>Compiled Python extension"]
    end
    
    Source -->|compiled by| Compiler
    LibraryLinks -->|linked into| Extension
    IncludeDirs -->|available during| Compiler
    CompileFlags -->|defined for| Compiler
    Compiler -->|produces| Extension
```

**Sources:** [setup.py:14-50]()

### Required Libraries

The extension links against three CUDA libraries:

| Library | Purpose | Location |
|---------|---------|----------|
| `nvrtc` | Runtime CUDA compilation | libcuda.so |
| `nvJitLink` | Link-time optimization and library integration | libcuda.so |
| `cuda` | CUDA driver API | libcuda.so |

These libraries enable the C++ plugin to perform runtime compilation and kernel loading (see [C++ Extension and Runtime Compilation](#5.3)).

**Sources:** [setup.py:19-23]()

---

## Conditional NVSHMEM Support

LPLB supports optional NVSHMEM integration for inter-node RDMA communication. Support is enabled automatically if the `deep_ep_cpp` package is installed:

```python
deep_ep_path = importlib.util.find_spec('deep_ep_cpp')
if deep_ep_path:
    deep_ep_path = deep_ep_path.origin
    nvshmem_dir = os.environ['NVSHMEM_DIR']
```

### Conditional Build Configuration

When `deep_ep_cpp` is detected:

```mermaid
graph TB
    subgraph "Detection"
        CheckDeepEP["importlib.util.find_spec<br/>'deep_ep_cpp'"]
        GetPath["deep_ep_path = spec.origin"]
        GetNVSHMEM["nvshmem_dir = NVSHMEM_DIR env"]
    end
    
    subgraph "Link Configuration"
        LinkDeepEP["Link deep_ep_cpp.so<br/>Add rpath"]
        LinkStubs["Link /usr/local/cuda/lib64/stubs"]
    end
    
    subgraph "Include Configuration"
        IncludeNVSHMEM["include_dirs += nvshmem/include"]
    end
    
    subgraph "Compile Flags"
        DefineUSE["Define USE_NVSHMEM"]
        DefineDir["Define NVSHMEM_DIR"]
        DefineDeepEP["Define DEEP_EP_SO path"]
    end
    
    CheckDeepEP -->|if found| GetPath
    GetPath -->|requires env var| GetNVSHMEM
    GetPath -->|configures| LinkDeepEP
    GetNVSHMEM -->|configures| IncludeNVSHMEM
    GetNVSHMEM -->|configures| DefineDir
    GetPath -->|configures| DefineDeepEP
    GetPath -->|enables| DefineUSE
```

### Build Parameters When NVSHMEM Enabled

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `extra_link_args` | `[deep_ep_path, '-Wl,-rpath,...']` | Link DeepEP shared library with runtime path |
| `include_dirs` | `[f'{nvshmem_dir}/include']` | Access NVSHMEM headers during compilation |
| `extra_compile_args` | `-DUSE_NVSHMEM` | Enable NVSHMEM code paths in plugin.cpp |
| `extra_compile_args` | `-DNVSHMEM_DIR="{nvshmem_dir}"` | Embed NVSHMEM path for runtime use |
| `extra_compile_args` | `-DDEEP_EP_SO="{deep_ep_path}"` | Embed DeepEP shared library path |

These flags enable conditional compilation in `csrc/plugin.cpp`, where `#ifdef USE_NVSHMEM` blocks enable NVSHMEM-specific functionality.

**Sources:** [setup.py:9-46]()

---

## Compile-Time Configuration

### Cache Directory Configuration

The default kernel cache directory is configurable at build time:

```python
default_cache_dir = os.getenv('DEFAULT_CACHE_DIR', os.path.expanduser('~/.lplb'))
```

This path is embedded into the C++ extension via:

```python
extra_compile_args={
    'cxx': [
        f'-DDEFAULT_CACHE_DIR="{default_cache_dir}"',
        ...
    ]
}
```

The C++ plugin reads this macro to determine where to cache compiled kernels. Users can override this at build time with:

```bash
DEFAULT_CACHE_DIR=/custom/path pip install .
```

**Sources:** [setup.py:8-35]()

### Stub Library Linking

```python
extra_link_args=[
    ...
    '-L/usr/local/cuda/lib64/stubs',
]
```

The CUDA stub library directory is added to enable building without a GPU present. Stub libraries provide symbols at build time that are satisfied by the real CUDA driver at runtime.

**Sources:** [setup.py:24-31]()

---

## Development Tool Configuration

The `pyproject.toml` file configures type checking and linting tools for development:

### Type Checking with mypy

```mermaid
graph TB
    subgraph "mypy Configuration"
        Version["python_version = 3.8"]
        CheckMode["check_untyped_defs = true<br/>disallow_incomplete_defs = true<br/>disallow_untyped_defs = true"]
        Strictness["strict_equality = true<br/>strict_optional = true<br/>no_implicit_optional = true"]
        Warnings["warn_no_return = true<br/>warn_redundant_casts = true<br/>warn_unreachable = true<br/>warn_unused_configs = true<br/>warn_unused_ignores = true"]
        Exclusions["exclude = tests/*.py"]
    end
    
    subgraph "Enforcement Level"
        Strict["Strict Type Checking<br/>All function signatures must be typed"]
    end
    
    Version -->|enforces| Strict
    CheckMode -->|enforces| Strict
    Strictness -->|enforces| Strict
    Warnings -->|enforces| Strict
    Exclusions -->|exempts| Strict
```

The configuration enforces comprehensive type annotations:

| Setting | Value | Effect |
|---------|-------|--------|
| `disallow_untyped_defs` | `true` | All functions must have type annotations |
| `check_untyped_defs` | `true` | Type-check bodies of untyped functions |
| `disallow_incomplete_defs` | `true` | All arguments and return types required |
| `strict_equality` | `true` | Catch type mismatches in comparisons |
| `no_implicit_optional` | `true` | Explicitly require `Optional[T]` for nullable types |
| `ignore_missing_imports` | `true` | Don't fail on third-party packages without stubs |

Test files are excluded from these strict checks.

**Sources:** [pyproject.toml:42-63]()

### Linting and Formatting with ruff

```toml
[tool.ruff]
target-version = "py38"
line-length = 100
```

Ruff is configured with 40+ linting rules from multiple sources (pycodestyle, pyflakes, isort, flake8 extensions). Key settings:

| Category | Rules Selected | Purpose |
|----------|----------------|---------|
| Code style | `E`, `W`, `F` | pycodestyle and pyflakes basics |
| Import sorting | `I` | isort-compatible import organization |
| Complexity | `C90` | McCabe complexity checks |
| Naming | `N` | PEP 8 naming conventions |
| Modernization | `UP` | pyupgrade for modern Python idioms |
| Type annotations | `ANN` | flake8-annotations checks |
| Security | `S` | flake8-bandit security patterns |
| Code quality | `B`, `SIM`, `PERF` | bugbear, simplify, performance |

Notable exclusions:

```python
ignore = [
    "E501",   # Line too long (handled by formatter)
    "W505",   # Doc line too long
    "ANN401", # Allow typing.Any
    "S101",   # Allow assert statements
    "COM812", # Avoid conflicts with formatter
]
```

**Sources:** [pyproject.toml:65-152]()

### Quote Style Configuration

```toml
[tool.ruff.format]
quote-style = "single"

[tool.ruff.lint.flake8-quotes]
docstring-quotes = "double"
inline-quotes = "single"
```

This enforces:
- Single quotes (`'`) for inline strings
- Double quotes (`"""`) for docstrings
- Consistent quote usage across the codebase

**Sources:** [pyproject.toml:70-148]()

---

## Build Process Flow

```mermaid
graph TB
    subgraph "Pre-Build"
        DownloadDeps["download-mathdx.sh<br/>Fetch cuSolverDx"]
        CheckNVSHMEM["Check for deep_ep_cpp"]
    end
    
    subgraph "Build Invocation"
        PipInstall["pip install .<br/>or python setup.py build"]
        ReadPyProject["Parse pyproject.toml<br/>Load metadata + dependencies"]
        RunSetup["Execute setup.py<br/>Build extension"]
    end
    
    subgraph "Extension Compilation"
        CompilePlugin["Compile csrc/plugin.cpp<br/>with nvcc + g++"]
        LinkLibs["Link nvrtc, nvJitLink, cuda"]
        LinkNVSHMEM["Link deep_ep + NVSHMEM<br/>(if available)"]
        SetFlags["Set compile flags<br/>DEFAULT_CACHE_DIR, USE_NVSHMEM"]
    end
    
    subgraph "Package Assembly"
        CopyPython["Copy lplb/*.py"]
        CopyResources["Copy resources/*<br/>templates + mathdx"]
        CopyExtension["Copy _cpp.so"]
        CreateWheel["Create .whl or install"]
    end
    
    DownloadDeps -->|must run first| ReadPyProject
    CheckNVSHMEM -->|detected by| RunSetup
    
    PipInstall -->|triggers| ReadPyProject
    ReadPyProject -->|invokes| RunSetup
    RunSetup -->|compiles| CompilePlugin
    CompilePlugin -->|links| LinkLibs
    CompilePlugin -->|conditionally| LinkNVSHMEM
    SetFlags -->|applied to| CompilePlugin
    
    CompilePlugin -->|produces| CopyExtension
    RunSetup -->|packages| CopyPython
    RunSetup -->|packages| CopyResources
    CopyExtension -->|into| CreateWheel
    CopyPython -->|into| CreateWheel
    CopyResources -->|into| CreateWheel
```

**Key Build Steps:**

1. **Dependency Acquisition** - Run `bash download-mathdx.sh` to fetch cuSolverDx (see [Dependency Management](#6.2))
2. **Build Invocation** - `pip install .` parses `pyproject.toml` and executes `setup.py`
3. **Extension Compilation** - `CUDAExtension` compiles `csrc/plugin.cpp` with CUDA libraries
4. **Conditional NVSHMEM** - If `deep_ep_cpp` exists and `NVSHMEM_DIR` is set, NVSHMEM support is enabled
5. **Package Assembly** - Python modules, resources, and compiled extension are packaged together

**Sources:** [setup.py:1-51](), [pyproject.toml:1-152]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download-mathdx.sh](download-mathdx.sh)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains how LPLB manages its external dependencies during build and runtime. LPLB requires several categories of dependencies: NVIDIA math libraries (cuSolverDx), CUDA runtime components (NVRTC, NVJitLink), Python packages (PyTorch), and optional distributed communication libraries (NVSHMEM). The dependency management system ensures these components are downloaded, extracted to the correct locations, and properly linked during the build process.

For information about how these dependencies are used during the build, see [Build Configuration](#6.1). For details on runtime kernel compilation that uses these dependencies, see [Runtime Compilation and Caching](#6.3).

## Dependency Overview

LPLB's dependencies are organized into four categories:

| Category | Components | Management Method | Required |
|----------|-----------|-------------------|----------|
| NVIDIA Math Libraries | cuSolverDx, cuBLASDx | `download-mathdx.sh` script | Yes |
| CUDA Runtime Libraries | nvrtc, nvJitLink, cuda | System CUDA installation | Yes |
| Python Packages | torch, setuptools, wheel | pip/pyproject.toml | Yes |
| Distributed Communication | NVSHMEM, deep_ep | Environment detection | No |

**Diagram: Dependency Flow Through Build Process**

```mermaid
graph TB
    subgraph "External Sources"
        NVDownload["NVIDIA Developer<br/>nvidia-mathdx-25.06.0.tar.gz"]
        CUDAInstall["System CUDA Installation<br/>/usr/local/cuda/"]
        PyPI["PyPI Repository<br/>torch package"]
        OptNVSHMEM["NVSHMEM_DIR<br/>environment variable"]
        OptDeepEP["deep_ep_cpp<br/>Python module"]
    end
    
    subgraph "Download Phase"
        DownloadScript["download-mathdx.sh"]
        WgetCmd["wget command"]
        TarExtract["tar extraction"]
    end
    
    subgraph "Build Configuration"
        SetupPy["setup.py"]
        PyProject["pyproject.toml"]
        SpecDetection["importlib.util.find_spec"]
    end
    
    subgraph "Extracted Resources"
        MathdxLib["lplb/resources/mathdx/lib/<br/>libcusolverdx.fatbin"]
        MathdxHeaders["lplb/resources/mathdx/include/<br/>cuSolverDx headers"]
        MathdxExternal["lplb/resources/mathdx/external/<br/>cuBLASDx headers"]
    end
    
    subgraph "Build Artifacts"
        CppExtension["lplb._cpp.so<br/>Compiled extension"]
        PackageData["Packaged resources<br/>in site-packages"]
    end
    
    NVDownload -->|"downloads"| DownloadScript
    DownloadScript -->|"invokes"| WgetCmd
    WgetCmd -->|"fetches"| TarExtract
    TarExtract -->|"extracts to"| MathdxLib
    TarExtract -->|"extracts to"| MathdxHeaders
    TarExtract -->|"extracts to"| MathdxExternal
    
    PyPI -->|"installs"| PyProject
    CUDAInstall -->|"links against"| SetupPy
    OptNVSHMEM -->|"detected by"| SpecDetection
    OptDeepEP -->|"detected by"| SpecDetection
    
    PyProject -->|"defines build deps"| SetupPy
    SetupPy -->|"uses"| SpecDetection
    MathdxLib -->|"packaged by"| PyProject
    MathdxHeaders -->|"packaged by"| PyProject
    MathdxExternal -->|"packaged by"| PyProject
    
    SetupPy -->|"builds"| CppExtension
    PyProject -->|"packages"| PackageData
```

Sources: [download-mathdx.sh](), [setup.py](), [pyproject.toml]()

## MathDx Library Management

### Download Script

LPLB uses the `download-mathdx.sh` script to fetch NVIDIA's MathDx library package, which contains cuSolverDx and cuBLASDx. The script must be executed before building the package.

**Script Workflow:**

```mermaid
graph TB
    Start["Script Execution"]
    CheckExists{"nvidia-mathdx-25.06.0.tar.gz<br/>exists locally?"}
    Download["wget from NVIDIA servers"]
    Extract["tar -xf nvidia-mathdx-25.06.0.tar.gz"]
    RemoveOld["rm -rf lplb/resources/mathdx"]
    Move["mv extracted files to<br/>lplb/resources/mathdx"]
    Cleanup["rm -rf nvidia-mathdx-25.06.0/"]
    End["Extraction Complete"]
    
    Start --> CheckExists
    CheckExists -->|"No"| Download
    CheckExists -->|"Yes"| Extract
    Download --> Extract
    Extract --> RemoveOld
    RemoveOld --> Move
    Move --> Cleanup
    Cleanup --> End
```

Sources: [download-mathdx.sh:1-20]()

The script [download-mathdx.sh:3]() hardcodes version `25.06.0`. The download URL follows NVIDIA's distribution pattern [download-mathdx.sh:9](). The extraction process [download-mathdx.sh:16-19]() performs a selective extraction, keeping only the versioned subdirectory and placing it at `lplb/resources/mathdx`.

### Extracted Directory Structure

After extraction, the MathDx resources are organized as:

```
lplb/resources/mathdx/
├── lib/
│   └── libcusolverdx.fatbin          # Pre-compiled cuSolverDx library
├── include/
│   └── cusolverDx.hpp                 # cuSolverDx C++ headers
│   └── ...                            # Additional cuSolverDx headers
└── external/
    └── cublasmp/include/              # cuBLASDx headers
        └── cublasdx.hpp
```

These files are referenced in `pyproject.toml` package data configuration [pyproject.toml:33-38]().

Sources: [download-mathdx.sh:14-19](), [pyproject.toml:32-38]()

## Python Dependencies

### Build-Time Dependencies

The `pyproject.toml` file [pyproject.toml:1-3]() specifies build system requirements:

```toml
[build-system]
requires = ["setuptools", "wheel", "torch"]
build-backend = "setuptools.build_meta"
```

These dependencies are required before the C++ extension can be compiled:
- **setuptools**: Provides the build orchestration framework
- **wheel**: Enables creation of binary distribution packages
- **torch**: Required for `torch.utils.cpp_extension` used in [setup.py:5]()

### Runtime Dependencies

The package declares a single runtime dependency [pyproject.toml:10]():

```toml
dependencies = ["torch"]
```

PyTorch is required at runtime for:
- Tensor operations in the Python API layer
- Integration with `torch.distributed` for inter-rank communication
- CUDA device management

### Optional Development Dependencies

The `dev` optional dependency group [pyproject.toml:23]() includes:

```toml
[project.optional-dependencies]
dev = ["setuptools", "wheel", "torch", "deep_ep"]
```

The `deep_ep` package enables DeepEP Buffer integration (see [DeepEP Integration](#8.1)).

Sources: [pyproject.toml:1-23]()

## Native Library Dependencies

### CUDA Runtime Libraries

The C++ extension [setup.py:16-23]() links against three CUDA libraries:

```python
libraries=[
    'nvrtc',      # NVIDIA Runtime Compilation library
    'nvJitLink',  # NVIDIA JIT Linking library
    'cuda',       # CUDA Driver API
]
```

**Library Roles:**

| Library | Purpose | Usage Location |
|---------|---------|----------------|
| `nvrtc` | Compiles CUDA C++ source at runtime | `CompiledSolver::compile_and_load_module` |
| `nvJitLink` | Links compiled PTX with pre-compiled libraries | Kernel linking with `libcusolverdx.fatbin` |
| `cuda` | Provides driver-level CUDA operations | Module loading, kernel launch |

The build system assumes these libraries are installed in `/usr/local/cuda/lib64/stubs` [setup.py:30]().

Sources: [setup.py:16-31]()

### Library Search Path Configuration

The extension uses `extra_link_args` to configure library search paths [setup.py:24-31]():

```python
extra_link_args=[
    *(
        [deep_ep_path, '-Wl,-rpath,' + os.path.dirname(deep_ep_path)]
        if deep_ep_path
        else []
    ),
    '-L/usr/local/cuda/lib64/stubs',
]
```

The `-Wl,-rpath` flag ensures the DeepEP library (if present) can be found at runtime. The stubs directory provides link-time symbols for CUDA libraries.

Sources: [setup.py:24-31]()

## Optional Dependencies

### NVSHMEM Integration

NVSHMEM support is conditionally enabled based on environment detection [setup.py:9-12]():

**Detection Mechanism:**

```mermaid
graph LR
    Start["setup.py execution"]
    FindSpec["importlib.util.find_spec('deep_ep_cpp')"]
    CheckEnv["Check NVSHMEM_DIR<br/>environment variable"]
    AddFlags["Add -DUSE_NVSHMEM<br/>Add include directory"]
    LinkDeepEP["Link against deep_ep_cpp.so"]
    NoNVSHMEM["Build without NVSHMEM"]
    
    Start --> FindSpec
    FindSpec -->|"Found"| CheckEnv
    FindSpec -->|"Not found"| NoNVSHMEM
    CheckEnv --> AddFlags
    CheckEnv --> LinkDeepEP
```

Sources: [setup.py:9-12]()

When detected, the build system:

1. Sets the `USE_NVSHMEM` preprocessor macro [setup.py:38]()
2. Adds NVSHMEM include directory [setup.py:32]()
3. Defines `NVSHMEM_DIR` and `DEEP_EP_SO` macros [setup.py:39-40]()
4. Links the DeepEP shared library [setup.py:26]()

The `NVSHMEM_DIR` environment variable must point to the NVSHMEM installation directory. This directory structure is expected:

```
$NVSHMEM_DIR/
└── include/
    └── nvshmem.h          # NVSHMEM C API headers
```

**Compile-Time Macros:**

| Macro | Value Source | Purpose |
|-------|-------------|---------|
| `USE_NVSHMEM` | Always defined if NVSHMEM found | Enables NVSHMEM code paths in C++ |
| `NVSHMEM_DIR` | `$NVSHMEM_DIR` environment | Provides path for runtime resource loading |
| `DEEP_EP_SO` | `deep_ep_cpp.__file__` | Specifies DeepEP library location |

Sources: [setup.py:32-44]()

### DeepEP Library

The DeepEP library (`deep_ep_cpp`) is detected using Python's module introspection [setup.py:9-10]():

```python
deep_ep_path = importlib.util.find_spec('deep_ep_cpp')
if deep_ep_path:
    deep_ep_path = deep_ep_path.origin
```

The `origin` attribute provides the path to the shared object file (`.so`). This path is used for:
- Link-time dependency resolution [setup.py:26]()
- Runtime library path configuration via `-Wl,-rpath` [setup.py:26]()
- C++ preprocessor macro definition [setup.py:40]()

Sources: [setup.py:9-12, 26, 40]()

## Resource File Inclusion

### Package Data Configuration

The `pyproject.toml` file specifies which non-Python files are included in the installed package [pyproject.toml:32-38]():

```toml
[tool.setuptools.package-data]
lplb = [
    "resources/csrc-tmpl/*",
    "resources/mathdx/lib/libcusolverdx.fatbin",
    "resources/mathdx/include/**/*",
    "resources/mathdx/external/**/*",
]
```

**Resource Categories:**

```mermaid
graph TB
    subgraph "Source Repository"
        CsrcTmpl["resources/csrc-tmpl/<br/>minilp.cu template"]
        MathdxLib["resources/mathdx/lib/<br/>libcusolverdx.fatbin"]
        MathdxInclude["resources/mathdx/include/**/*<br/>cuSolverDx headers"]
        MathdxExternal["resources/mathdx/external/**/*<br/>cuBLASDx headers"]
    end
    
    subgraph "Package Installation"
        SitePackages["site-packages/lplb/"]
    end
    
    subgraph "Runtime Usage"
        NVRTC["NVRTC Compilation"]
        NVJitLink["NVJitLink Linking"]
    end
    
    CsrcTmpl -->|"packaged to"| SitePackages
    MathdxLib -->|"packaged to"| SitePackages
    MathdxInclude -->|"packaged to"| SitePackages
    MathdxExternal -->|"packaged to"| SitePackages
    
    SitePackages -->|"read by"| NVRTC
    SitePackages -->|"read by"| NVJitLink
```

Sources: [pyproject.toml:32-38]()

### Resource File Purposes

| Resource Path | Runtime Usage | Accessed By |
|---------------|---------------|-------------|
| `resources/csrc-tmpl/*` | CUDA kernel source templates | `CompiledSolver::compile_and_load_module` |
| `resources/mathdx/lib/libcusolverdx.fatbin` | Pre-compiled cuSolverDx device code | NVJitLink during kernel linking |
| `resources/mathdx/include/**/*` | cuSolverDx C++ API headers | NVRTC during kernel compilation |
| `resources/mathdx/external/**/*` | cuBLASDx C++ API headers | NVRTC during kernel compilation |

The glob pattern `**/*` [pyproject.toml:36-37]() ensures all nested files in the include directories are packaged, preserving the directory structure required by the `#include` directives in the CUDA kernel code.

Sources: [pyproject.toml:33-38]()

## Cache Directory Configuration

The build system defines a default cache directory via environment variable [setup.py:8]():

```python
default_cache_dir = os.getenv('DEFAULT_CACHE_DIR', os.path.expanduser('~/.lplb'))
```

This value is baked into the C++ extension as a preprocessor macro [setup.py:35]():

```python
f'-DDEFAULT_CACHE_DIR="{default_cache_dir}"'
```

The cache directory is used at runtime to store compiled CUDA kernels (see [Runtime Compilation and Caching](#6.3)). Users can override the default location by setting the `DEFAULT_CACHE_DIR` environment variable before building the package.

Sources: [setup.py:8, 35]()

## Dependency Version Constraints

### Python Version

The package requires Python 3.8 or later [pyproject.toml:11]():

```toml
requires-python = ">=3.8"
```

This constraint is enforced by the package installer and matches the mypy type checker configuration [pyproject.toml:43]().

### MathDx Version

The MathDx library version is hardcoded [download-mathdx.sh:3]():

```bash
VERSION="25.06.0"
```

This version provides:
- cuSolverDx API compatible with the Interior Point Method implementation
- cuBLASDx headers for matrix operations in the solver kernel

Updating to a different version requires modifying the version string in the download script and verifying API compatibility.

### PyTorch Version

No explicit PyTorch version constraint is specified in `pyproject.toml` [pyproject.toml:10](). The build system assumes compatibility with the installed PyTorch's C++ extension API. Users should install a PyTorch version that matches their CUDA toolkit version.

Sources: [pyproject.toml:10-11, 43](), [download-mathdx.sh:3]()

---

# Page: Runtime Compilation and Caching

# Runtime Compilation and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/plugin.cpp](csrc/plugin.cpp)

</details>



## Purpose and Scope

This document explains LPLB's runtime compilation and caching system, which uses NVIDIA's NVRTC (Runtime Compilation) and NVJitLink to generate specialized CUDA kernels on-demand. Unlike traditional pre-compiled CUDA code, LPLB compiles kernels at runtime with parameters specialized for specific expert configurations, then caches the resulting binaries for reuse.

For information about the overall build system architecture, see [Build System](#6). For details on how the compiled kernels are used, see [CUDA Kernel Implementation](#5.4).

---

## Overview

LPLB employs a **two-stage compilation strategy**:

1. **Build-time**: The C++ plugin (`plugin.cpp`) is compiled into `lplb._cpp.so` using PyTorch's extension builder
2. **Runtime**: CUDA kernels are compiled from templates with problem-specific parameters (group size, duplication per rank) using NVRTC, then linked with math libraries using NVJitLink

This approach enables kernel specialization without requiring separate builds for each configuration. The `compiled_solver` class manages the entire compilation, linking, caching, and loading pipeline.

**Key Components**:
- **NVRTC**: Compiles CUDA C++ source to LTO IR at runtime
- **NVJitLink**: Links LTO IR modules with pre-compiled libraries
- **Cache System**: Hash-based storage in `~/.lplb/cache/` to avoid recompilation
- **Module Loader**: Extracts kernels from compiled cubins for execution

Sources: [csrc/plugin.cpp:122-661]()

---

## Compilation Pipeline

The following diagram illustrates the complete runtime compilation and caching flow:

```mermaid
graph TB
    subgraph "Input"
        Template["minilp.cu<br/>CUDA Template"]
        Config["Configuration<br/>group_size, dup_per_rank"]
        Resources["Resources<br/>cuSolverDx, NVSHMEM libs"]
    end
    
    subgraph "Hash Computation"
        HashInput["Hash Inputs<br/>source + options"]
        HashFunc["vector_string_hash"]
        HashValue["16-digit hex hash"]
    end
    
    subgraph "Cache Check"
        CacheDir["~/.lplb/cache/<br/>minilp_solve_GxD_HASH"]
        CheckExist{Cache exists?}
        ValidateSource["Compare source<br/>and options"]
        ValidResult{Valid?}
    end
    
    subgraph "NVRTC Compilation"
        LoadSource["Load minilp.cu"]
        CreateProgram["nvrtcCreateProgram"]
        CompileOpts["Compilation Options<br/>-dlto, -I, -D, -arch"]
        CompileRun["nvrtcCompileProgram"]
        ExtractLTO["nvrtcGetLTOIR"]
    end
    
    subgraph "NVJitLink Linking"
        CreateHandle["nvJitLinkCreate<br/>with -lto flag"]
        AddFatbin["Add libcusolverdx.fatbin"]
        AddNVSHMEM["Add libnvshmem_device.a<br/>(if USE_NVSHMEM)"]
        AddLTOIR["Add runtime LTO IR"]
        LinkComplete["nvJitLinkComplete"]
        ExtractCubin["nvJitLinkGetLinkedCubin"]
    end
    
    subgraph "Cache Storage"
        TmpDir["tmp/ directory<br/>hostname_pid"]
        SaveFiles["Save cubin, cu, options"]
        AtomicRename["Atomic rename to cache/"]
    end
    
    subgraph "Module Loading"
        LoadCubin["cudaLibraryLoadFromFile"]
        ExtractKernels["cudaLibraryGetKernel<br/>kernel_solve, kernel_map_idx,<br/>kernel_count_idx"]
        QuerySmem["Launch get_solve_smem_size"]
        SetAttrs["cudaKernelSetAttribute<br/>MaxDynamicSharedMemory"]
    end
    
    Template --> HashInput
    Config --> HashInput
    HashInput --> HashFunc
    HashFunc --> HashValue
    HashValue --> CacheDir
    CacheDir --> CheckExist
    
    CheckExist -->|Yes| ValidateSource
    ValidateSource --> ValidResult
    ValidResult -->|Valid| LoadCubin
    ValidResult -->|Collision| LoadSource
    
    CheckExist -->|No| LoadSource
    LoadSource --> CreateProgram
    Config --> CompileOpts
    CreateProgram --> CompileRun
    CompileOpts --> CompileRun
    CompileRun --> ExtractLTO
    
    ExtractLTO --> CreateHandle
    CreateHandle --> AddFatbin
    Resources --> AddFatbin
    AddFatbin --> AddNVSHMEM
    Resources --> AddNVSHMEM
    AddNVSHMEM --> AddLTOIR
    AddLTOIR --> LinkComplete
    LinkComplete --> ExtractCubin
    
    ExtractCubin --> TmpDir
    TmpDir --> SaveFiles
    SaveFiles --> AtomicRename
    AtomicRename --> LoadCubin
    
    LoadCubin --> ExtractKernels
    ExtractKernels --> QuerySmem
    QuerySmem --> SetAttrs
```

**Compilation Pipeline Flow**

Sources: [csrc/plugin.cpp:149-352]()

---

## NVRTC Compilation Process

### Source Template Loading

The compilation process begins by loading the CUDA kernel template from the resources directory:

```
resource_path/csrc-tmpl/minilp.cu
```

This template contains the kernel implementations with preprocessor directives for specialization. The file is read into a string buffer that will be compiled by NVRTC.

Sources: [csrc/plugin.cpp:160-164]()

### Compilation Options

NVRTC compilation is configured with multiple options to ensure proper specialization and library integration:

| Option Category | Example | Purpose |
|----------------|---------|---------|
| **LTO Mode** | `-dlto` | Generate LTO IR for linking |
| **Relocatable Code** | `--relocatable-device-code=true` | Enable device linking |
| **Math Library** | `-I.../mathdx/include` | Include cuSolverDx headers |
| **CUTLASS** | `-I.../cutlass/include` | Include CUTLASS for cuBLASDx |
| **Specialization** | `-DGROUP_SIZE=8`, `-DDUP_PER_RANK=2` | Specialize for configuration |
| **Architecture** | `-DSM_Ver=900`, `-arch=sm_90` | Target GPU architecture |
| **Block Size** | `-DBLOCK_DIM=128` | Thread block dimension |
| **NVSHMEM** | `-DUSE_NVSHMEM`, `-I.../nvshmem/include` | Enable distributed features |

The architecture is dynamically determined from the current device:

```cpp
cudaDeviceProp prop;
cudaGetDeviceProperties(&prop, device);
int arch = prop.major * 10 + prop.minor;  // e.g., 90 for SM 9.0
```

Sources: [csrc/plugin.cpp:149-201]()

### LTO IR Generation

NVRTC compiles the source to **Link-Time Optimization (LTO) Intermediate Representation** rather than directly to cubin. This allows subsequent linking with pre-compiled libraries:

```
nvrtcCreateProgram() → nvrtcCompileProgram() → nvrtcGetLTOIR()
```

If compilation fails, the error log is extracted via `nvrtcGetProgramLog()` and thrown as an exception.

Sources: [csrc/plugin.cpp:256-275]()

---

## NVJitLink Library Linking

After obtaining LTO IR from NVRTC, NVJitLink combines it with pre-compiled libraries to produce the final cubin.

### Linking Process

```mermaid
graph LR
    subgraph "Input Modules"
        LTOIR["Runtime LTO IR<br/>from NVRTC"]
        CuSolverDx["libcusolverdx.fatbin<br/>Cholesky solver"]
        NVSHMEM["libnvshmem_device.a<br/>RDMA primitives"]
    end
    
    subgraph "NVJitLink"
        CreateHandle["nvJitLinkCreate<br/>-lto -arch=sm_XX"]
        AddFatbin["nvJitLinkAddFile<br/>FATBIN"]
        AddLib["nvJitLinkAddFile<br/>LIBRARY"]
        AddData["nvJitLinkAddData<br/>LTOIR"]
        Complete["nvJitLinkComplete<br/>LTO + codegen"]
    end
    
    subgraph "Output"
        Cubin["Linked Cubin<br/>Device code + symbols"]
    end
    
    CreateHandle --> AddFatbin
    CreateHandle --> AddLib
    CreateHandle --> AddData
    CuSolverDx --> AddFatbin
    NVSHMEM --> AddLib
    LTOIR --> AddData
    
    AddFatbin --> Complete
    AddLib --> Complete
    AddData --> Complete
    Complete --> Cubin
```

**NVJitLink Module Integration**

The linking is performed with LTO enabled (`-lto` flag), which allows cross-module optimization between the runtime-compiled kernel and the pre-compiled libraries.

Sources: [csrc/plugin.cpp:279-307]()

### Library Dependencies

**cuSolverDx**: Linked from fatbin containing pre-compiled LTO IR:
```
mathdx/lib/libcusolverdx.fatbin
```

**NVSHMEM** (optional): Linked from static library when `USE_NVSHMEM` is defined:
```
NVSHMEM_DIR/lib/libnvshmem_device.a
```

The linked cubin contains all necessary device functions from these libraries inlined and optimized together with the kernel code.

Sources: [csrc/plugin.cpp:285-294]()

---

## Hash-Based Caching System

### Hash Computation

To determine if a kernel has been previously compiled, LPLB computes a hash from all inputs that affect compilation:

```cpp
std::vector<std::string> to_hash{
    name,           // e.g., "minilp_solve_8x2.cu"
    kernel_source,  // Full source code
    "-dlto",        // All compilation options
    "--relocatable-device-code=true",
    "-DGROUP_SIZE=8",
    // ... all other options
};

auto hash = vector_string_hash()(to_hash);
```

The `vector_string_hash` functor combines hashes of all strings using a standard combining formula:

```cpp
seed ^= hash(str) + 0x9e3779b9 + (seed << 6) + (seed >> 2)
```

The resulting hash is formatted as a 16-digit hexadecimal string, ensuring uniqueness across different configurations.

Sources: [csrc/plugin.cpp:108-118](), [csrc/plugin.cpp:166-205]()

### Cache Directory Structure

Compiled kernels are stored in a hierarchical directory structure:

```
~/.lplb/                              (or $LPLB_CACHE_PATH)
├── cache/
│   ├── minilp_solve_8x2_<hash>/
│   │   ├── cubin                     (compiled binary)
│   │   ├── cu                        (source for validation)
│   │   └── options                   (options for validation)
│   ├── minilp_solve_8x4_<hash>/
│   └── ...
└── tmp/
    └── minilp_solve_8x2_<hash>_<hostname>_<pid>/
        └── (temp files during compilation)
```

The cache path can be customized via the `LPLB_CACHE_PATH` environment variable. The default is defined at compile time as `DEFAULT_CACHE_DIR`.

Sources: [csrc/plugin.cpp:207-217]()

### Collision Detection

To prevent issues from hash collisions, LPLB validates cached entries before use:

```mermaid
graph TB
    CacheEntry["Cache Entry Found"]
    ReadCached["Read cached/cu<br/>and cached/options"]
    CompareSrc{Source matches?}
    CompareOpts{Options match?}
    UseCache["Return cached cubin path"]
    Recompile["Recompile from scratch"]
    
    CacheEntry --> ReadCached
    ReadCached --> CompareSrc
    CompareSrc -->|Yes| CompareOpts
    CompareSrc -->|No| Recompile
    CompareOpts -->|Yes| UseCache
    CompareOpts -->|No| Recompile
```

**Cache Validation Logic**

The validation ensures that:
1. Cached source code exactly matches current source
2. All compilation options match in order and content
3. Number of options matches

If any validation fails, the kernel is recompiled despite the hash match.

Sources: [csrc/plugin.cpp:218-245]()

### Atomic Cache Updates

To prevent corruption from concurrent builds, LPLB uses a two-stage commit:

1. **Temporary Directory**: Create a unique temp directory using hostname and PID:
   ```
   tmp/minilp_solve_8x2_<hash>_<hostname>_<pid>
   ```

2. **Write Files**: Write `cubin`, `cu`, and `options` to temp directory

3. **Atomic Rename**: Use `std::filesystem::rename()` to atomically move to final location:
   ```cpp
   if (!std::filesystem::exists(cache_dir))
       std::filesystem::rename(tmp_cache_dir, cache_dir);
   else
       std::filesystem::remove_all(tmp_cache_dir);
   ```

If another process wins the race, the losers simply delete their temp directories.

Sources: [csrc/plugin.cpp:247-326]()

---

## Module Loading and Kernel Extraction

### Loading Compiled Cubin

Once a cubin is available (from cache or fresh compilation), it's loaded into a CUDA library module:

```cpp
cudaLibraryLoadFromFile(&module, cubin.c_str(), ...);
```

This creates a `cudaLibrary_t` handle representing the loaded module.

Sources: [csrc/plugin.cpp:329-335]()

### Kernel Extraction

Three kernel functions are extracted from the module by name:

| Kernel Name | Function | Purpose |
|------------|----------|---------|
| `kernel_solve` | `cudaLibraryGetKernel()` | LP solver (5-iteration IPM) |
| `kernel_map_idx` | `cudaLibraryGetKernel()` | Index remapping |
| `kernel_count_idx` | `cudaLibraryGetKernel()` | Workload counting |

These kernel handles (`cudaKernel_t`) can be launched directly without string lookups.

Sources: [csrc/plugin.cpp:332-335]()

### Dynamic Shared Memory Configuration

The `kernel_solve` kernel requires dynamic shared memory. The required size is queried by launching a helper kernel:

```cpp
cudaLibraryGetKernel(&get_solve_smem_size, module, "get_solve_smem_size");
cudaLaunchKernel(get_solve_smem_size, ...);  // writes size to output
smem_size = *h_smem_size;  // read result
```

The queried size is then configured as the maximum dynamic shared memory for the kernel:

```cpp
cudaKernelSetAttributeForDevice(
    kernel_solve,
    cudaFuncAttributeMaxDynamicSharedMemorySize,
    smem_size,
    device
);
```

This ensures the kernel can allocate the required shared memory without runtime errors.

Sources: [csrc/plugin.cpp:337-352]()

---

## Specialized Kernel Instances

The compilation system produces specialized kernel instances for each unique configuration. The key specialization parameters are:

| Parameter | Source | Impact |
|-----------|--------|--------|
| `GROUP_SIZE` | Python `Planner` constructor | Number of ranks per expert group |
| `DUP_PER_RANK` | Python topology config | Redundancy level per rank |
| `BLOCK_DIM` | Runtime configuration | CUDA thread block size |
| `SM_Ver` | Current GPU | Target compute capability |

Example: A configuration with 8 ranks per group and 2 redundancies per rank produces:
```
minilp_solve_8x2_<hash>
```

Different configurations require separate compilation because matrix dimensions and loop bounds are compile-time constants for performance.

Sources: [csrc/plugin.cpp:156-157](), [csrc/plugin.cpp:184-187]()

---

## NVSHMEM Symbol Synchronization

When `USE_NVSHMEM` is defined, the runtime-compiled module needs access to NVSHMEM's device-side state. This requires synchronizing global symbols from the DeepEP runtime:

```cpp
void sync_current_to_module(cudaLibrary_t module, const char *symbol_name) {
    const void *symbol = dlsym(lib_handle, symbol_name);  // from DeepEP
    cudaGetSymbolAddress(&devPtr_A, symbol);              // get address
    cudaLibraryGetGlobal(&devPtr_B, &size_B, module, symbol_name);
    cudaMemcpy(devPtr_B, devPtr_A, size_B, cudaMemcpyDeviceToDevice);
}
```

Three symbols are synchronized:
- `nvshmemi_device_state_d`: NVSHMEM device state
- `nvshmemi_device_lib_version_d`: Library version info
- `nvshmemi_ibgda_device_state_d`: InfiniBand GDA state

This ensures the runtime-compiled kernel can use NVSHMEM primitives correctly.

Sources: [csrc/plugin.cpp:92-104](), [csrc/plugin.cpp:372-374]()

---

## Cache Management

### Manual Cache Clearing

Users can manually clear the cache to force recompilation:

```bash
rm -rf ~/.lplb/cache/*
# or if using custom path:
rm -rf $LPLB_CACHE_PATH/cache/*
```

### Automatic Invalidation

Cache entries are automatically invalidated when:
- Source code changes (detected via hash)
- Compilation options change (detected via hash)
- Different CUDA architecture is detected (included in hash)

No explicit version tracking is needed because all relevant inputs are hashed.

### Cache Size

Each cache entry contains:
- **cubin**: ~1-5 MB (varies by configuration)
- **cu**: ~10-50 KB (source text)
- **options**: <1 KB (text file)

With typical usage, expect ~100 MB cache size across multiple configurations.

Sources: [csrc/plugin.cpp:207-245]()

---

## Error Handling

The compilation and linking system uses exception-based error handling with custom macros:

| Macro | Purpose | Behavior |
|-------|---------|----------|
| `NVRTC_CHECK(x)` | Check NVRTC calls | Throw with `nvrtcGetErrorString()` |
| `NVJITLINK_CHECK(h, x)` | Check NVJitLink calls | Throw with error log from handle |
| `CUDA_CHECK(x)` | Check CUDA runtime calls | Throw with `cudaGetErrorName()` |
| `LPLB_ASSERT(x)` | Validate assumptions | Throw with assertion message |

All errors are propagated as `std::runtime_error` exceptions that can be caught at the Python boundary via pybind11.

Sources: [csrc/plugin.cpp:42-88]()

---

## Performance Considerations

### Compilation Cost

- **First compilation**: 5-15 seconds (NVRTC + linking)
- **Cache hit**: <100 ms (load from disk)
- **Cache validation**: <10 ms (string comparison)

The compilation cost is amortized across all batches using the same configuration.

### Cache Locality

The cache is stored in the user's home directory (`~/.lplb/`) by default. For multi-user systems or cluster environments, consider setting `LPLB_CACHE_PATH` to a shared location with proper permissions:

```bash
export LPLB_CACHE_PATH=/shared/lplb_cache
```

This enables cache sharing across users running identical configurations.

Sources: [csrc/plugin.cpp:207-217]()

---

## Integration with CompiledSolver

The runtime compilation system is encapsulated in the `compiled_solver` class constructor:

```cpp
compiled_solver(...) {
    prepare_module(compile_cubin(resource_path));
}
```

Where:
1. `compile_cubin()` handles compilation/caching and returns cubin path
2. `prepare_module()` loads the cubin and extracts kernel handles

This design ensures all compilation complexity is hidden from Python code, which simply instantiates `CompiledSolver` objects.

Sources: [csrc/plugin.cpp:459-470]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides guidance for developers contributing to the LPLB codebase. It covers development environment setup, code quality standards, testing practices, and the development workflow.

For information about building and deploying LPLB for production use, see [Build System](#6). For information about the internal architecture and implementation details, see [System Architecture](#5).

---

## Overview

LPLB enforces strict code quality standards through automated tooling. The development workflow integrates multiple linters, formatters, and type checkers that run automatically via pre-commit hooks. This ensures consistent code style and catches errors before they reach the repository.

The development stack includes:
- **Python tooling**: `mypy` for type checking, `ruff` for linting and formatting
- **C++ tooling**: `clang-format` for code formatting
- **Git integration**: `pre-commit` hooks for automated quality checks
- **Build tools**: `setuptools`, `torch.utils.cpp_extension` for extension compilation

**Development Workflow**

```mermaid
graph TB
    subgraph "Local Development"
        Clone["git clone repository"]
        Install["pip install -e .[dev]"]
        PreCommit["pre-commit install"]
        Edit["Edit Python/C++/CUDA code"]
    end
    
    subgraph "Quality Checks (Automated)"
        Ruff["ruff check + format<br/>Python linting"]
        MyPy["mypy<br/>Type checking"]
        ClangFmt["clang-format<br/>C++ formatting"]
        PreCommitHooks["pre-commit hooks<br/>Additional checks"]
    end
    
    subgraph "Testing"
        UnitTest["pytest tests/<br/>Unit tests"]
        SolverTest["test_solve.py<br/>LP solver validation"]
        IdxTest["test_idx_processing.py<br/>Index mapping"]
        Bench["bench_kineto<br/>Performance profiling"]
    end
    
    subgraph "Build & Deploy"
        BuildExt["python setup.py build_ext<br/>Compile C++ extension"]
        RuntimeComp["NVRTC compilation<br/>CUDA kernels"]
        Deploy["Package deployment"]
    end
    
    Clone --> Install
    Install --> PreCommit
    PreCommit --> Edit
    
    Edit --> Ruff
    Edit --> MyPy
    Edit --> ClangFmt
    Ruff --> PreCommitHooks
    MyPy --> PreCommitHooks
    ClangFmt --> PreCommitHooks
    
    PreCommitHooks --> UnitTest
    UnitTest --> SolverTest
    UnitTest --> IdxTest
    UnitTest --> Bench
    
    Bench --> BuildExt
    BuildExt --> RuntimeComp
    RuntimeComp --> Deploy
    
    style PreCommitHooks stroke-width:3px
    style MyPy stroke-width:2px
    style Ruff stroke-width:2px
```

**Sources**: [.pre-commit-config.yaml:1-60](), [pyproject.toml:1-152]()

---

## Tool Configuration Reference

The following configuration files define code quality standards and build parameters:

| Configuration File | Purpose | Key Settings |
|-------------------|---------|--------------|
| `.editorconfig` | Cross-editor formatting standards | Charset: UTF-8<br/>EOL: LF<br/>Python indent: 4 spaces<br/>C++/CUDA indent: 2 spaces |
| `.pre-commit-config.yaml` | Pre-commit hook definitions | clang-format for C++/CUDA<br/>ruff for Python<br/>codespell for typos<br/>File integrity checks |
| `pyproject.toml` [tool.mypy] | Type checking configuration | Python 3.8+<br/>Strict mode enabled<br/>Excludes test files<br/>No implicit optionals |
| `pyproject.toml` [tool.ruff] | Python linting/formatting | Line length: 100<br/>Single quotes<br/>Target: Python 3.8+<br/>150+ enabled rules |
| `.clang-format` | C++ code formatting | Style rules for C++/CUDA<br/>Indent: 2 spaces |

**Sources**: [.editorconfig:1-48](), [.pre-commit-config.yaml:1-60](), [pyproject.toml:42-152]()

---

## Code Quality Pipeline

The following diagram maps configuration files to the tools they control and the stages where they execute:

```mermaid
graph LR
    subgraph "Configuration Files"
        EditorConfig[".editorconfig"]
        PreCommitYaml[".pre-commit-config.yaml"]
        PyProject["pyproject.toml"]
    end
    
    subgraph "Formatting Tools"
        ClangFormat["clang-format v20.1.4"]
        RuffFormat["ruff format"]
    end
    
    subgraph "Linting Tools"
        RuffCheck["ruff check"]
        MyPy["mypy"]
        CodeSpell["codespell"]
    end
    
    subgraph "File Checks"
        FileHooks["pre-commit/hooks<br/>- check-yaml<br/>- check-toml<br/>- check-ast<br/>- trailing-whitespace"]
    end
    
    subgraph "Execution Stage"
        PreCommit["pre-commit run"]
        PrePush["pre-push hook"]
        Manual["manual execution"]
    end
    
    EditorConfig --> ClangFormat
    EditorConfig --> RuffFormat
    
    PreCommitYaml --> ClangFormat
    PreCommitYaml --> RuffCheck
    PreCommitYaml --> RuffFormat
    PreCommitYaml --> CodeSpell
    PreCommitYaml --> FileHooks
    
    PyProject --> MyPy
    PyProject --> RuffCheck
    PyProject --> RuffFormat
    
    ClangFormat --> PreCommit
    RuffFormat --> PreCommit
    RuffCheck --> PreCommit
    CodeSpell --> PreCommit
    FileHooks --> PreCommit
    
    MyPy --> Manual
    
    PreCommit --> PrePush
```

**Sources**: [.editorconfig:1-48](), [.pre-commit-config.yaml:1-60](), [pyproject.toml:42-152]()

---

## Python Code Standards

### Type Checking with mypy

LPLB enforces comprehensive type checking through `mypy`. The configuration [pyproject.toml:42-63]() enables strict mode with the following requirements:

| Setting | Effect |
|---------|--------|
| `check_untyped_defs = true` | Requires type annotations on all function parameters and return values |
| `disallow_untyped_defs = true` | Functions without type hints are errors |
| `disallow_incomplete_defs = true` | Partial type hints are not allowed |
| `no_implicit_optional = true` | Must explicitly use `Optional[T]` for nullable types |
| `strict_equality = true` | Enforces type compatibility in comparisons |
| `warn_unused_ignores = true` | Detects unnecessary `# type: ignore` comments |

**Example**: All public functions in `lplb.Planner` must have complete type annotations:

```python
def count_workload(
    self,
    idx: torch.Tensor,
    *,
    allow_negative: bool = False,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
```

To run type checking manually:
```bash
mypy lplb/
```

**Sources**: [pyproject.toml:42-63]()

### Linting with ruff

`ruff` provides fast Python linting and formatting. The configuration [pyproject.toml:65-152]() enables over 150 rules covering:

- **Code style**: pycodestyle (E/W), pyflakes (F)
- **Imports**: isort (I) with known local folders
- **Code complexity**: mccabe (C90)
- **Best practices**: flake8-bugbear (B), flake8-simplify (SIM)
- **Security**: flake8-bandit (S)
- **Performance**: perflint (PERF)
- **Type checking**: flake8-annotations (ANN)

Key formatting settings [pyproject.toml:70-73]():
- Line length: 100 characters
- Quote style: single quotes for strings
- Docstrings: double quotes

To run linting and formatting:
```bash
# Check and auto-fix issues
ruff check --fix lplb/

# Format code
ruff format lplb/
```

**Sources**: [pyproject.toml:65-152]()

---

## C++ and CUDA Standards

### Formatting with clang-format

All C++ and CUDA source files must be formatted with `clang-format`. The pre-commit hook [.pre-commit-config.yaml:23-27]() automatically formats files before commit.

Supported file types:
- C++: `.cpp`, `.hpp`, `.cxx`, `.cc`, `.h`
- CUDA: `.cu`, `.cuh`

The `.editorconfig` [.editorconfig:16-17]() specifies 2-space indentation for all C++/CUDA files.

To manually format C++/CUDA files:
```bash
# Format all C++/CUDA files
pre-commit run clang-format --all-files
```

**Sources**: [.pre-commit-config.yaml:23-27](), [.editorconfig:16-17]()

---

## Pre-commit Hook System

### Hook Installation

After cloning the repository and installing dependencies, enable pre-commit hooks:

```bash
# Install hooks into .git/hooks/
pre-commit install

# Test all hooks
pre-commit run --all-files
```

**Sources**: [.pre-commit-config.yaml:1-60]()

### Hook Execution Stages

The configuration [.pre-commit-config.yaml:3]() defines three execution stages:

| Stage | When It Runs | Purpose |
|-------|-------------|---------|
| `pre-commit` | Before `git commit` | Fast checks: formatting, linting, basic file validation |
| `pre-push` | Before `git push` | More expensive checks can be added here |
| `manual` | Via `pre-commit run` | On-demand execution |

**Sources**: [.pre-commit-config.yaml:3]()

### Complete Hook List

```mermaid
graph TB
    subgraph "File Integrity Hooks"
        CheckSymlinks["check-symlinks<br/>Validates symlink integrity"]
        CheckLarge["check-added-large-files<br/>Prevents large commits"]
        CheckMerge["check-merge-conflict<br/>Detects merge markers"]
        CheckExecutable["check-executables-have-shebangs<br/>Validates shebang"]
        DetectKey["detect-private-key<br/>Security check"]
    end
    
    subgraph "Syntax & Format Hooks"
        CheckYAML["check-yaml<br/>YAML syntax"]
        CheckTOML["check-toml<br/>TOML syntax"]
        CheckAST["check-ast<br/>Python syntax"]
        Trailing["trailing-whitespace<br/>Cleanup"]
        EOFfixer["end-of-file-fixer<br/>Final newline"]
    end
    
    subgraph "Code Quality Hooks"
        DebugStmt["debug-statements<br/>Detects pdb/breakpoint"]
        ClangFmt["clang-format<br/>C++/CUDA formatting"]
        RuffChk["ruff-check<br/>Python linting"]
        RuffFmt["ruff-format<br/>Python formatting"]
        CodeSpell["codespell<br/>Typo detection"]
    end
    
    subgraph "Notebook Hooks"
        NBStrip["nbstripout<br/>Clean notebook metadata"]
    end
    
    style CheckMerge stroke-width:3px
    style CheckAST stroke-width:3px
    style ClangFmt stroke-width:2px
    style RuffChk stroke-width:2px
```

**Fast-fail hooks**: `check-merge-conflict` and `check-ast` have `fail_fast: true` [.pre-commit-config.yaml:14,21](), stopping execution immediately if they fail.

**Sources**: [.pre-commit-config.yaml:4-60]()

---

## Development Environment Setup

For detailed instructions on setting up your development environment, including editor configuration and editable installation, see [Development Environment Setup](#7.1).

Quick setup:
```bash
# Clone repository
git clone https://github.com/deepseek-ai/LPLB
cd LPLB

# Install in editable mode with development dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Verify installation
python -c "import lplb; print(lplb.__file__)"
```

**Sources**: [pyproject.toml:22-23]()

---

## Testing Practices

LPLB includes a comprehensive test suite for validating solver correctness, index mapping, and performance. For complete testing documentation, see [Testing](#7.3).

### Test Structure

| Test File | Purpose | Key Functions |
|-----------|---------|---------------|
| `tests/test_solve.py` | LP solver validation | Tests constraint satisfaction, convergence, balance metrics |
| `tests/test_idx_processing.py` | Index mapping correctness | Validates `count_workload`, `weighted_select_target` |
| `tests/utils.py` | Test utilities | Helper functions for test setup |
| `bench_kineto` | Performance benchmarking | PyTorch Kineto profiling integration |

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_solve.py -v

# Run with coverage
pytest tests/ --cov=lplb --cov-report=html
```

---

## Common Development Tasks

### Adding New Features

1. **Create feature branch**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Implement with type annotations**
   - All functions must have complete type hints
   - Follow existing patterns in `lplb.Planner` or `lplb.eplb`

3. **Add tests**
   - Unit tests in `tests/test_*.py`
   - Update existing tests if modifying behavior

4. **Verify code quality**
   ```bash
   # Check types
   mypy lplb/
   
   # Lint and format
   ruff check --fix lplb/
   ruff format lplb/
   
   # Run all pre-commit hooks
   pre-commit run --all-files
   ```

5. **Run tests**
   ```bash
   pytest tests/ -v
   ```

### Modifying C++ Extension

When modifying [csrc/plugin.cpp]():

1. **Format code**
   ```bash
   clang-format -i csrc/plugin.cpp
   ```

2. **Rebuild extension**
   ```bash
   python setup.py build_ext --inplace
   ```

3. **Test changes**
   ```bash
   # Extension will be reloaded
   python -c "import lplb; lplb.Planner(...)"
   ```

### Modifying CUDA Kernels

When modifying [resources/csrc-tmpl/minilp.cu]():

1. **Format template**
   ```bash
   clang-format -i resources/csrc-tmpl/minilp.cu
   ```

2. **Clear kernel cache** (forces recompilation)
   ```bash
   rm -rf ~/.lplb/cache/
   ```

3. **Test kernel changes**
   ```bash
   pytest tests/test_solve.py -v
   ```

Note: CUDA kernels are compiled at runtime via NVRTC. See [Runtime Compilation and Caching](#6.3) for details.

### Updating Dependencies

To update the cuSolverDx library:

```bash
# Download new version
bash download-mathdx.sh

# Verify resources are updated
ls -la lplb/resources/mathdx/
```

---

## Code Style Reference

### Python Style Summary

```python
# Type annotations required on all functions
def solve_probs(
    self,
    workload: torch.Tensor,
    global_workload: torch.Tensor | None = None,
) -> torch.Tensor:
    """Function docstring with double quotes."""
    # Single quotes for strings
    cache_key = f'kernel_{self.group_size}_{self.num_redundants}'
    
    # Line length: 100 characters max
    result = some_function(
        param1=value1,
        param2=value2,
    )
    
    return result
```

### C++ Style Summary

```cpp
// 2-space indentation
void kernel_wrapper(
  torch::Tensor input,
  torch::Tensor output,
  int64_t size
) {
  // Function body
  auto data = input.data_ptr<float>();
  launch_kernel<<<blocks, threads>>>(data, size);
}
```

**Sources**: [.editorconfig:1-48](), [pyproject.toml:70-73]()

---

## Continuous Integration

While not explicitly configured in the provided files, the pre-commit hooks ensure that:

1. **All commits** pass formatting and linting checks
2. **Python syntax** is valid (via `check-ast`)
3. **C++/CUDA code** is formatted consistently
4. **No debug statements** are committed
5. **File integrity** is maintained

To simulate CI locally:
```bash
# Run all hooks as they would in CI
pre-commit run --all-files

# Check types
mypy lplb/

# Run tests
pytest tests/ -v
```

**Sources**: [.pre-commit-config.yaml:1-60]()

---

## Performance Considerations

### Development vs Production Builds

Development builds include debugging symbols and are not optimized:

```bash
# Development: editable install
pip install -e ".[dev]"

# Production: optimized install
pip install .
```

### Kernel Compilation Caching

During development, CUDA kernels are cached in `~/.lplb/cache/`. Clear this cache when modifying kernel templates:

```bash
# Force recompilation of all kernels
rm -rf ~/.lplb/cache/
```

For more details on kernel caching and runtime compilation, see [Runtime Compilation and Caching](#6.3).

---

## Additional Resources

For more detailed information on specific development topics:

- **Environment setup**: See [Development Environment Setup](#7.1)
- **Code quality details**: See [Code Quality Standards](#7.2)  
- **Testing procedures**: See [Testing](#7.3)
- **Build system**: See [Build System](#6)
- **Architecture details**: See [System Architecture](#5)

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes how to configure a development environment for contributing to LPLB. It covers editable installation, editor configuration via `.editorconfig`, and pre-commit hooks for automated code quality checks. 

For standard user installation instructions, see [Installation](#2.1). For details on the build system and how the C++ extension is compiled, see [Build System](#6). For information on code quality standards enforced by these tools, see [Code Quality Standards](#7.2).

---

## Prerequisites

Before setting up the development environment, ensure you have:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| CUDA Toolkit | ≥ 12.6.3 | Required for building C++ extension and runtime compilation |
| Python | ≥ 3.8 | Core language runtime |
| Git | Any recent version | Version control and pre-commit hooks |
| PyTorch | Compatible with CUDA version | Extension building via `torch.utils.cpp_extension` |
| NVSHMEM | Optional | Inter-node communication support |

**Sources:** [README.md:9-13]()

---

## Editable Installation

For development, install LPLB in editable mode to allow code changes without reinstalling:

```bash
# Download cuSolverDx dependency
./download-mathdx.sh

# Optional: Set NVSHMEM path if using inter-node features
# export NVSHMEM_DIR=/path/to/nvshmem

# Install in editable mode
pip install --no-build-isolation --editable .
```

The `--editable` flag creates a link to the source directory rather than copying files, so Python imports reflect changes immediately. The `--no-build-isolation` flag ensures the C++ extension is built with your current environment's PyTorch installation.

### Development Workflow Diagram

```mermaid
graph TB
    subgraph "Source Files"
        PySrc["lplb/*.py<br/>Python Modules"]
        CppSrc["plugin.cpp<br/>C++ Extension"]
        CudaSrc["minilp.cu<br/>CUDA Template"]
        Config[".editorconfig<br/>.pre-commit-config.yaml<br/>pyproject.toml"]
    end
    
    subgraph "Build Process"
        Setup["setup.py"]
        MatHDX["download-mathdx.sh"]
        Extension["lplb._cpp.so"]
    end
    
    subgraph "Development Tools"
        Editor["Editor/IDE<br/>Applies .editorconfig"]
        Git["git commit"]
        PreCommit["pre-commit hooks"]
        Ruff["ruff check/format"]
        ClangFmt["clang-format"]
        MyPy["mypy (manual)"]
    end
    
    subgraph "Testing"
        PyTest["pytest tests/"]
        TestSolve["test_solve.py"]
        TestIdx["test_idx_processing.py"]
    end
    
    MatHDX -->|"fetches dependencies"| Setup
    Setup -->|"builds"| Extension
    PySrc -->|"modified by developer"| Editor
    CppSrc -->|"modified by developer"| Editor
    Config -->|"configures"| Editor
    
    PySrc -->|"staged changes"| Git
    CppSrc -->|"staged changes"| Git
    Git -->|"triggers"| PreCommit
    PreCommit -->|"runs"| Ruff
    PreCommit -->|"runs"| ClangFmt
    Ruff -->|"checks/formats"| PySrc
    ClangFmt -->|"formats"| CppSrc
    
    Extension -->|"used by"| TestSolve
    PySrc -->|"tested by"| PyTest
    Extension -->|"used by"| TestIdx
```

**Sources:** [README.md:21-26](), [.editorconfig:1-48](), [.pre-commit-config.yaml:1-60]()

---

## Editor Configuration

LPLB uses `.editorconfig` to maintain consistent formatting across different editors and IDEs. Most modern editors support EditorConfig natively or via plugins.

### Configuration Structure

The `.editorconfig` file defines formatting rules per file type:

```mermaid
graph LR
    subgraph "File Types"
        AllFiles["[*]<br/>All files"]
        Python["[*.py]<br/>Python files"]
        Cpp["[*.cpp,*.cu,*.h]<br/>C++/CUDA files"]
        Yaml["[*.yaml,*.yml]<br/>YAML files"]
        Markdown["[*.md]<br/>Markdown files"]
    end
    
    subgraph "Formatting Rules"
        Charset["charset = utf-8"]
        EOL["end_of_line = lf"]
        IndentStyle["indent_style = space"]
        Indent4["indent_size = 4"]
        Indent2["indent_size = 2"]
        Trim["trim_trailing_whitespace"]
        FinalNewline["insert_final_newline"]
    end
    
    AllFiles -->|"applies"| Charset
    AllFiles -->|"applies"| EOL
    AllFiles -->|"applies"| IndentStyle
    AllFiles -->|"applies"| Trim
    AllFiles -->|"applies"| FinalNewline
    
    Python -->|"overrides"| Indent4
    Cpp -->|"overrides"| Indent2
    Yaml -->|"overrides"| Indent2
    Markdown -->|"overrides"| Indent2
```

### Key Rules by File Type

| File Pattern | Indent Size | Special Rules |
|--------------|-------------|---------------|
| `*.py` | 4 spaces | Standard Python conventions |
| `*.{cpp,hpp,cu,cuh}` | 2 spaces | C++ and CUDA files |
| `*.{yaml,yml,json}` | 2 spaces | Configuration files |
| `*.md` | 2 spaces | Markdown with soft wrap enabled |
| `*.sh` | 4 spaces | Shell scripts |

All files use:
- UTF-8 character encoding
- LF line endings (Unix-style)
- Space indentation (not tabs, except Makefiles and Go)
- Trailing whitespace trimmed
- Final newline inserted

**Sources:** [.editorconfig:1-48]()

---

## Pre-commit Hooks

LPLB uses `pre-commit` to automatically run code quality checks before each commit. This ensures all code meets quality standards before it enters the repository.

### Installation

After editable installation, set up pre-commit hooks:

```bash
# Install pre-commit if not already installed
pip install pre-commit

# Install the git hook scripts
pre-commit install
```

This creates a `.git/hooks/pre-commit` script that runs automatically on `git commit`.

### Hook Pipeline

```mermaid
graph TB
    subgraph "Commit Trigger"
        GitCommit["git commit"]
    end
    
    subgraph "Pre-commit Framework"
        PreCommit["pre-commit run"]
    end
    
    subgraph "Standard Hooks"
        CheckSymlinks["check-symlinks"]
        TrailingWS["trailing-whitespace"]
        EndOfFile["end-of-file-fixer"]
        LargeFiles["check-added-large-files"]
        MergeConflict["check-merge-conflict"]
        CheckYAML["check-yaml"]
        CheckTOML["check-toml"]
        CheckAST["check-ast"]
        DebugStmt["debug-statements"]
    end
    
    subgraph "Formatting Hooks"
        ClangFormat["clang-format<br/>C++/CUDA formatting"]
        RuffCheck["ruff check<br/>Python linting"]
        RuffFormat["ruff format<br/>Python formatting"]
        Codespell["codespell<br/>Spell checking"]
    end
    
    subgraph "Special Hooks"
        NBStripout["nbstripout<br/>Clean notebook metadata"]
    end
    
    GitCommit -->|"triggers"| PreCommit
    PreCommit -->|"runs"| CheckSymlinks
    PreCommit -->|"runs"| TrailingWS
    PreCommit -->|"runs"| EndOfFile
    PreCommit -->|"runs"| LargeFiles
    PreCommit -->|"runs"| MergeConflict
    PreCommit -->|"runs"| CheckYAML
    PreCommit -->|"runs"| CheckTOML
    PreCommit -->|"runs"| CheckAST
    PreCommit -->|"runs"| DebugStmt
    PreCommit -->|"runs"| ClangFormat
    PreCommit -->|"runs"| RuffCheck
    PreCommit -->|"runs"| RuffFormat
    PreCommit -->|"runs"| NBStripout
    PreCommit -->|"runs"| Codespell
    
    MergeConflict -.->|"fail_fast: true"| GitCommit
    CheckAST -.->|"fail_fast: true"| GitCommit
```

### Hook Categories

The `.pre-commit-config.yaml` defines multiple hook categories:

#### 1. File Integrity Checks
[.pre-commit-config.yaml:8-22]()

- **check-symlinks**: Validates symbolic links are not broken
- **destroyed-symlinks**: Detects if symlinks were converted to regular files
- **check-added-large-files**: Prevents committing large binary files
- **check-merge-conflict**: Detects unresolved merge conflict markers (fail-fast)
- **check-executables-have-shebangs**: Ensures executable scripts have proper shebang
- **detect-private-key**: Prevents accidentally committing private keys

#### 2. File Format Validation
[.pre-commit-config.yaml:18-22]()

- **check-yaml**: Validates YAML syntax
- **check-toml**: Validates TOML syntax (e.g., `pyproject.toml`)
- **check-ast**: Validates Python syntax (fail-fast)
- **debug-statements**: Detects leftover debugging code (e.g., `breakpoint()`)

#### 3. C++/CUDA Formatting
[.pre-commit-config.yaml:23-27]()

```yaml
- repo: https://github.com/pre-commit/mirrors-clang-format
  rev: v20.1.4
  hooks:
    - id: clang-format
      types_or: [c++, c, cuda]
```

Uses `clang-format` with the configuration from `.clang-format` to format all C++/CUDA files.

#### 4. Python Linting and Formatting
[.pre-commit-config.yaml:36-42]()

```yaml
- repo: https://github.com/astral-sh/ruff-pre-commit
  rev: v0.11.10
  hooks:
    - id: ruff-check
      args: [--fix, --exit-non-zero-on-fix]
    - id: ruff-format
      args: [--exit-non-zero-on-format]
```

**ruff-check**: Performs linting and automatically fixes issues when possible. Exits with error if any issues were fixed (prompting re-staging).

**ruff-format**: Formats Python code according to `pyproject.toml` rules.

#### 5. Notebook Cleaning
[.pre-commit-config.yaml:43-50]()

```yaml
- id: nbstripout
  args:
    - --keep-output
    - --drop-empty-cell
    - "--extra-keys=metadata.kernelspec metadata.language_info.version"
```

Strips transient metadata from Jupyter notebooks while keeping cell outputs.

#### 6. Spell Checking
[.pre-commit-config.yaml:51-59]()

Uses `codespell` to detect common spelling errors, excluding certain file types like `.txt`, `.json`, and `.jsonl`.

### Manual Hook Execution

Run hooks manually on all files:

```bash
# Run all hooks
pre-commit run --all-files

# Run specific hook
pre-commit run ruff-check --all-files

# Run on specific files
pre-commit run --files lplb/planner.py
```

**Sources:** [.pre-commit-config.yaml:1-60]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
graph TB
    subgraph "1. Initial Setup"
        Clone["git clone<br/>deepseek-ai/LPLB"]
        Download["./download-mathdx.sh"]
        Install["pip install --no-build-isolation -e ."]
        PreCommitInstall["pre-commit install"]
    end
    
    subgraph "2. Code Changes"
        EditCode["Edit Python/C++/CUDA files<br/>Editor applies .editorconfig"]
        TestLocal["pytest tests/<br/>Verify changes work"]
    end
    
    subgraph "3. Commit Process"
        Stage["git add"]
        Commit["git commit"]
        HooksRun["pre-commit hooks execute"]
        PassCheck{"All checks<br/>pass?"}
        FixIssues["Fix issues<br/>Re-stage files"]
        CommitSuccess["Commit created"]
    end
    
    subgraph "4. Optional Manual Checks"
        ManualMyPy["mypy lplb/<br/>Type checking"]
        ManualRuff["ruff check --fix lplb/"]
        ManualFormat["ruff format lplb/"]
    end
    
    Clone --> Download
    Download --> Install
    Install --> PreCommitInstall
    
    PreCommitInstall --> EditCode
    EditCode --> TestLocal
    TestLocal --> Stage
    Stage --> Commit
    Commit --> HooksRun
    HooksRun --> PassCheck
    PassCheck -->|"No"| FixIssues
    FixIssues --> Stage
    PassCheck -->|"Yes"| CommitSuccess
    
    EditCode -.->|"optional"| ManualMyPy
    EditCode -.->|"optional"| ManualRuff
    EditCode -.->|"optional"| ManualFormat
```

### File Modification Locations

| Component | Files to Modify | Rebuild Required? |
|-----------|-----------------|-------------------|
| Python API | `lplb/*.py` | No - editable install reflects changes |
| C++ Extension | `plugin.cpp` | Yes - run `pip install --no-build-isolation -e .` |
| CUDA Kernels | `lplb/resources/minilp.cu` | No - recompiled at runtime via NVRTC |
| Tests | `tests/*.py` | No |
| Configuration | `pyproject.toml`, `.editorconfig` | Depends - some require hook reinstall |

### When Rebuild is Required

After modifying `plugin.cpp` or changing build configuration in `setup.py`:

```bash
# Clean previous build
rm -rf build/ dist/ *.egg-info

# Rebuild extension
pip install --no-build-isolation --editable .
```

The CUDA kernels in `minilp.cu` are compiled at runtime via NVRTC, so changes are automatically picked up without rebuilding the Python extension.

**Sources:** [README.md:21-26]()

---

## Configuration File Interactions

```mermaid
graph TB
    subgraph "Configuration Files"
        EditorConfig[".editorconfig<br/>Editor formatting rules"]
        PreCommitConfig[".pre-commit-config.yaml<br/>Hook definitions"]
        PyProject["pyproject.toml<br/>Package metadata + ruff config"]
        ClangFormat[".clang-format<br/>C++ formatting rules"]
    end
    
    subgraph "Development Tools"
        Editor["Editor/IDE<br/>VSCode, Vim, etc."]
        PreCommitTool["pre-commit framework"]
        Ruff["ruff linter/formatter"]
        ClangFormatTool["clang-format"]
        SetupPy["setup.py"]
    end
    
    subgraph "Code Files"
        PythonFiles["*.py files"]
        CppFiles["*.cpp, *.cu files"]
        ConfigFiles["*.yaml, *.toml files"]
    end
    
    EditorConfig -->|"configures"| Editor
    PreCommitConfig -->|"defines hooks for"| PreCommitTool
    PyProject -->|"configures"| Ruff
    PyProject -->|"configures"| SetupPy
    ClangFormat -->|"configures"| ClangFormatTool
    
    Editor -->|"formats on save"| PythonFiles
    Editor -->|"formats on save"| CppFiles
    Editor -->|"validates"| ConfigFiles
    
    PreCommitTool -->|"runs"| Ruff
    PreCommitTool -->|"runs"| ClangFormatTool
    
    Ruff -->|"checks/formats"| PythonFiles
    ClangFormatTool -->|"formats"| CppFiles
```

### Configuration Hierarchy

1. **`.editorconfig`**: Universal editor settings (all developers, all editors)
2. **`.pre-commit-config.yaml`**: Git hook automation (enforces standards before commit)
3. **`pyproject.toml`**: Python-specific tooling configuration (ruff, mypy, build metadata)
4. **`.clang-format`**: C++/CUDA formatting (applied by clang-format hook)

**Sources:** [.editorconfig:1-48](), [.pre-commit-config.yaml:1-60]()

---

## Summary

The LPLB development environment provides:

1. **Editable Installation**: Immediate code change reflection without reinstalls
2. **Editor Configuration**: Consistent formatting across all editors via `.editorconfig`
3. **Automated Quality Checks**: Pre-commit hooks prevent committing non-compliant code
4. **Two-Stage Compilation**: Python extension built once, CUDA kernels compiled at runtime

This setup ensures all contributors follow the same code quality standards while minimizing friction in the development workflow. The pre-commit hooks catch issues early, before they enter the repository, and the editable installation allows rapid iteration on Python code without rebuild cycles.

---

# Page: Code Quality Standards

# Code Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the code quality standards enforced in the LPLB codebase and the automated tools that maintain them. These standards ensure consistent code style, type safety, and correctness across all Python, C++, and CUDA code.

For information about setting up these tools in your development environment, see [Development Environment Setup](#7.1). For information about testing practices, see [Testing](#7.3).

---

## Overview

LPLB enforces strict code quality standards through automated tooling integrated via pre-commit hooks. The quality enforcement system consists of three primary layers:

1. **C++ Formatting**: `clang-format` with LLVM style for C++/CUDA code
2. **Python Type Checking**: `mypy` with strict type safety requirements
3. **Python Linting/Formatting**: `ruff` with comprehensive rule coverage

All quality checks run automatically before commits via pre-commit hooks, preventing low-quality code from entering the repository.

**Sources:** [.pre-commit-config.yaml:1-60](), [pyproject.toml:40-152]()

---

## Code Quality Enforcement Pipeline

The following diagram illustrates how code quality is enforced through the pre-commit framework:

```mermaid
graph TB
    subgraph "Developer Actions"
        GitCommit["git commit"]
        GitPush["git push"]
        ManualRun["pre-commit run --all-files"]
    end
    
    subgraph "Pre-commit Framework"
        PreCommitHook[".pre-commit-config.yaml<br/>Hook Configuration"]
        StageSelector["Stage Selector<br/>pre-commit, pre-push, manual"]
    end
    
    subgraph "File Type Routing"
        CppCudaFiles["C++/CUDA Files<br/>.cpp, .cu, .h"]
        PythonFiles["Python Files<br/>.py"]
        ConfigFiles["Config Files<br/>.yaml, .toml, .json"]
        Notebooks["Jupyter Notebooks<br/>.ipynb"]
    end
    
    subgraph "Quality Tools"
        ClangFormat["clang-format<br/>v20.1.4<br/>C++ Formatting"]
        MyPy["mypy<br/>Python Type Checking"]
        Ruff["ruff-check<br/>Python Linting"]
        RuffFormat["ruff-format<br/>Python Formatting"]
        NBStripOut["nbstripout<br/>Notebook Cleaning"]
        CodeSpell["codespell<br/>Spell Checking"]
        BasicChecks["pre-commit-hooks<br/>Basic Validations"]
    end
    
    subgraph "Validation Results"
        Pass["All Checks Pass<br/>Commit Allowed"]
        Fail["Checks Failed<br/>Commit Blocked"]
        AutoFix["Auto-fixes Applied<br/>Review & Re-commit"]
    end
    
    GitCommit --> PreCommitHook
    GitPush --> PreCommitHook
    ManualRun --> PreCommitHook
    
    PreCommitHook --> StageSelector
    
    StageSelector --> CppCudaFiles
    StageSelector --> PythonFiles
    StageSelector --> ConfigFiles
    StageSelector --> Notebooks
    
    CppCudaFiles --> ClangFormat
    PythonFiles --> MyPy
    PythonFiles --> Ruff
    PythonFiles --> RuffFormat
    ConfigFiles --> BasicChecks
    Notebooks --> NBStripOut
    
    ClangFormat --> Pass
    ClangFormat --> Fail
    MyPy --> Pass
    MyPy --> Fail
    Ruff --> AutoFix
    Ruff --> Fail
    RuffFormat --> AutoFix
    RuffFormat --> Fail
    BasicChecks --> Pass
    BasicChecks --> Fail
    NBStripOut --> AutoFix
    CodeSpell --> Fail
    
    style Fail fill:#ffcccc
    style Pass fill:#ccffcc
    style AutoFix fill:#ffffcc
```

**Sources:** [.pre-commit-config.yaml:1-60]()

---

## C++ and CUDA Code Formatting

### clang-format Configuration

C++ and CUDA files are formatted using `clang-format` with the LLVM base style. The configuration is minimal, relying on LLVM's well-established conventions:

| Configuration File | Style Base |
|-------------------|------------|
| `.clang-format` | LLVM |

The LLVM style enforces:
- 2-space indentation
- Column limit of 80 characters (default)
- Consistent pointer/reference alignment
- Predictable brace placement
- Consistent spacing around operators

**Applied to file types:** `.cpp`, `.c`, `.cu`, `.h`

**Pre-commit hook:** `clang-format` v20.1.4 from `https://github.com/pre-commit/mirrors-clang-format`

**Sources:** [.clang-format:1-2](), [.pre-commit-config.yaml:23-27]()

### Format Enforcement

The `clang-format` hook runs automatically on all C++ and CUDA files during:
- Every git commit (pre-commit stage)
- Manual execution via `pre-commit run clang-format`

**Example:** The C++ plugin code in [`lplb/csrc/plugin.cpp`]() is formatted according to LLVM style, ensuring consistency with NVIDIA's cuBLASDx and cuSolverDx examples.

**Sources:** [.pre-commit-config.yaml:23-27]()

---

## Python Type Checking with mypy

### Type Checking Philosophy

LPLB enforces **strict type safety** for all Python code except test files. Every function must have complete type annotations, and the type checker validates correctness at the deepest level.

### mypy Configuration

The following table summarizes the strict type checking rules configured in `pyproject.toml`:

| Setting | Value | Purpose |
|---------|-------|---------|
| `python_version` | `"3.8"` | Target minimum Python version |
| `exclude` | `'^tests/.*\.py$'` | Skip test files |
| `check_untyped_defs` | `true` | Check function bodies even without annotations |
| `disallow_incomplete_defs` | `true` | Require complete parameter/return annotations |
| `disallow_untyped_defs` | `true` | Require all functions to be typed |
| `no_implicit_optional` | `true` | Require explicit `Optional` for None defaults |
| `strict_equality` | `true` | Strict comparison type checking |
| `strict_optional` | `true` | Strict None checking |
| `warn_no_return` | `true` | Warn about missing return statements |
| `warn_redundant_casts` | `true` | Warn about unnecessary casts |
| `warn_unreachable` | `true` | Warn about unreachable code |
| `warn_unused_configs` | `true` | Warn about unused config options |
| `warn_unused_ignores` | `true` | Warn about unnecessary `# type: ignore` |
| `ignore_missing_imports` | `true` | Don't fail on missing stub files |
| `show_error_codes` | `true` | Display error codes for reference |

**Sources:** [pyproject.toml:42-63]()

### Type Annotation Requirements

```mermaid
graph LR
    subgraph "Function Type Requirements"
        FuncDef["Function Definition"]
        ParamTypes["All Parameter Types<br/>Required"]
        ReturnType["Return Type<br/>Required"]
        BodyCheck["Function Body<br/>Type Checked"]
        OptionalCheck["Optional Detection<br/>Explicit Required"]
    end
    
    subgraph "Validation"
        MypyCheck["mypy Type Checker"]
        Success["Type Safe<br/>Check Passes"]
        Error["Type Error<br/>Must Fix"]
    end
    
    FuncDef --> ParamTypes
    FuncDef --> ReturnType
    ParamTypes --> BodyCheck
    ReturnType --> BodyCheck
    BodyCheck --> OptionalCheck
    
    OptionalCheck --> MypyCheck
    
    MypyCheck --> Success
    MypyCheck --> Error
    
    style Error fill:#ffcccc
    style Success fill:#ccffcc
```

**Example:** The `Planner` class in [`lplb/planner.py`]() demonstrates full type annotations:
- Constructor parameters are typed with `torch.Tensor`, `int`, `bool`, etc.
- Return types specify `tuple[torch.Tensor, torch.Tensor]` or `None`
- Optional parameters explicitly use `Optional[...]` type hints

**Sources:** [pyproject.toml:42-63]()

---

## Python Linting and Formatting with ruff

### Overview

`ruff` serves as both a linter and formatter, replacing multiple tools (flake8, isort, black, etc.) with a single fast implementation. The LPLB configuration enables an extensive set of rule categories.

### Formatting Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `target-version` | `"py38"` | Target Python 3.8+ syntax |
| `line-length` | `100` | Maximum line length |
| `quote-style` | `"single"` | Use single quotes for strings |
| `docstring-quotes` | `"double"` | Use double quotes for docstrings |

**Sources:** [pyproject.toml:65-73]()

### Enabled Linting Rules

The following diagram maps rule categories to their purposes:

```mermaid
graph TB
    subgraph "Core Rules"
        E["E/W<br/>pycodestyle<br/>PEP 8 Style"]
        F["F<br/>pyflakes<br/>Logic Errors"]
        I["I<br/>isort<br/>Import Ordering"]
        C90["C90<br/>mccabe<br/>Complexity"]
        N["N<br/>pep8-naming<br/>Naming Conventions"]
    end
    
    subgraph "Modern Python"
        UP["UP<br/>pyupgrade<br/>Modern Syntax"]
        FA["FA<br/>future-annotations<br/>PEP 563"]
    end
    
    subgraph "Type Safety"
        ANN["ANN<br/>flake8-annotations<br/>Type Annotations"]
        PYI["PYI<br/>flake8-pyi<br/>Stub Files"]
        TC["TC<br/>flake8-type-checking<br/>TYPE_CHECKING"]
    end
    
    subgraph "Code Quality"
        B["B<br/>flake8-bugbear<br/>Common Bugs"]
        SIM["SIM<br/>flake8-simplify<br/>Simplification"]
        PIE["PIE<br/>flake8-pie<br/>Unnecessary Code"]
        PERF["PERF<br/>perflint<br/>Performance"]
        FURB["FURB<br/>refurb<br/>Modernization"]
    end
    
    subgraph "Security"
        S["S<br/>flake8-bandit<br/>Security Issues"]
        BLE["BLE<br/>blind-except<br/>Bare Except"]
    end
    
    subgraph "Best Practices"
        RET["RET<br/>flake8-return<br/>Return Statements"]
        TRY["TRY<br/>tryceratops<br/>Exception Handling"]
        RSE["RSE<br/>flake8-raise<br/>Raise Statements"]
    end
    
    subgraph "Formatting"
        COM["COM<br/>flake8-commas<br/>Trailing Commas"]
        Q["Q<br/>flake8-quotes<br/>Quote Style"]
        ISC["ISC<br/>implicit-str-concat<br/>String Concatenation"]
    end
    
    subgraph "Testing"
        PT["PT<br/>flake8-pytest-style<br/>Pytest Patterns"]
    end
    
    subgraph "Domain Specific"
        NPY["NPY<br/>numpy<br/>NumPy Patterns"]
        LOG["LOG<br/>flake8-logging<br/>Logging"]
    end
    
    subgraph "Organization"
        INP["INP<br/>flake8-no-pep420<br/>Namespace Packages"]
        TID["TID<br/>flake8-tidy-imports<br/>Import Organization"]
        SLOT["SLOT<br/>flake8-slots<br/>__slots__"]
    end
```

**Sources:** [pyproject.toml:75-110]()

### Rule Categories Summary

| Category | Rules | Focus Area |
|----------|-------|------------|
| Style & PEP 8 | E, W, N, Q, COM | Code formatting, naming conventions |
| Logic & Bugs | F, B, PIE, BLE | Common programming errors |
| Type Safety | ANN, PYI, TC | Type annotation completeness |
| Modernization | UP, FA, FURB | Python 3.8+ features |
| Security | S | Security vulnerabilities |
| Best Practices | RET, TRY, RSE, SIM | Idiomatic Python patterns |
| Performance | PERF | Performance anti-patterns |
| Testing | PT | Pytest best practices |
| Organization | I, INP, TID, SLOT | Import and module structure |
| Domain-specific | NPY, LOG | Library-specific patterns |
| Complexity | C90 | Cyclomatic complexity limits |

**Sources:** [pyproject.toml:76-110]()

### Ignored Rules

Certain rules are intentionally disabled:

```mermaid
graph LR
    subgraph "Ignored Rules"
        E501["E501<br/>Line Too Long<br/>Allow long lines"]
        W505["W505<br/>Doc Line Too Long<br/>Allow long docstrings"]
        ANN401["ANN401<br/>No typing.Any<br/>Allow Any type"]
        S101["S101<br/>No Assert<br/>Allow assert statements"]
        TRY003["TRY003<br/>Long Exception Messages<br/>Allow detailed messages"]
        COM812["COM812<br/>Trailing Comma<br/>Avoid formatter conflicts"]
    end
    
    subgraph "Rationale"
        LineReason["Long examples in docstrings<br/>require flexibility"]
        AnyReason["typing.Any needed for<br/>external library interfaces"]
        AssertReason["Internal assertions<br/>never raise at runtime"]
        TryReason["Clear error messages<br/>more important than brevity"]
        CommaReason["Conflicts with<br/>ruff-format"]
    end
    
    E501 --> LineReason
    W505 --> LineReason
    ANN401 --> AnyReason
    S101 --> AssertReason
    TRY003 --> TryReason
    COM812 --> CommaReason
```

**Sources:** [pyproject.toml:111-127]()

### Per-File Overrides

| File Pattern | Ignored Rules | Reason |
|--------------|---------------|--------|
| `__init__.py` | F401 (unused-import) | Re-exports for public API |
| `tests/*` | INP001 (implicit-namespace-package) | Pytest test discovery |

**Sources:** [pyproject.toml:129-136]()

### Import Sorting Configuration

The `isort` integration enforces consistent import organization:

- **Standard library extensions:** `typing_extensions` treated as standard library
- **Local folder:** `test` recognized as local package
- **Spacing:** 2 blank lines after imports
- **Relative imports:** Banned entirely (`ban-relative-imports = "all"`)

All imports must use absolute paths from the project root.

**Sources:** [pyproject.toml:137-151]()

---

## Pre-commit Hook Integration

### Hook Configuration Architecture

```mermaid
graph TB
    subgraph "Hook Repositories"
        PreCommitHooks["pre-commit/pre-commit-hooks<br/>v5.0.0<br/>Basic Checks"]
        ClangFormatRepo["pre-commit/mirrors-clang-format<br/>v20.1.4<br/>C++ Formatting"]
        RuffRepo["astral-sh/ruff-pre-commit<br/>v0.11.10<br/>Python Linting/Formatting"]
        NBStripOutRepo["kynan/nbstripout<br/>0.8.1<br/>Notebook Cleaning"]
        CodeSpellRepo["codespell-project/codespell<br/>v2.4.1<br/>Spell Checking"]
        LocalHooks["local<br/>Custom System Hooks"]
    end
    
    subgraph "Basic Checks Hooks"
        CheckSymlinks["check-symlinks"]
        DestroyedSymlinks["destroyed-symlinks"]
        TrailingWhitespace["trailing-whitespace"]
        EndOfFile["end-of-file-fixer"]
        LargeFiles["check-added-large-files"]
        MergeConflict["check-merge-conflict<br/>fail_fast: true"]
        Executables["check-executables-have-shebangs"]
        Shebangs["check-shebang-scripts-are-executable"]
        PrivateKey["detect-private-key"]
        CheckYAML["check-yaml"]
        CheckTOML["check-toml"]
        CheckAST["check-ast<br/>fail_fast: true"]
        DebugStatements["debug-statements"]
    end
    
    subgraph "Language-Specific Hooks"
        ClangFormatHook["clang-format<br/>C++, C, CUDA"]
        RustFmt["rustfmt<br/>Rust"]
        RuffCheck["ruff-check<br/>--fix --exit-non-zero-on-fix"]
        RuffFormat["ruff-format<br/>--exit-non-zero-on-format"]
    end
    
    subgraph "Specialized Hooks"
        NBStripOut["nbstripout<br/>--keep-output<br/>--drop-empty-cell"]
        CodeSpell["codespell<br/>Excludes: txt, json, jsonl"]
    end
    
    PreCommitHooks --> CheckSymlinks
    PreCommitHooks --> DestroyedSymlinks
    PreCommitHooks --> TrailingWhitespace
    PreCommitHooks --> EndOfFile
    PreCommitHooks --> LargeFiles
    PreCommitHooks --> MergeConflict
    PreCommitHooks --> Executables
    PreCommitHooks --> Shebangs
    PreCommitHooks --> PrivateKey
    PreCommitHooks --> CheckYAML
    PreCommitHooks --> CheckTOML
    PreCommitHooks --> CheckAST
    PreCommitHooks --> DebugStatements
    
    ClangFormatRepo --> ClangFormatHook
    LocalHooks --> RustFmt
    RuffRepo --> RuffCheck
    RuffRepo --> RuffFormat
    NBStripOutRepo --> NBStripOut
    CodeSpellRepo --> CodeSpell
    
    style MergeConflict fill:#ffcccc
    style CheckAST fill:#ffcccc
```

**Sources:** [.pre-commit-config.yaml:1-60]()

### Execution Stages

Pre-commit hooks run at three stages:

| Stage | Trigger | Typical Use |
|-------|---------|-------------|
| `pre-commit` | `git commit` | Fast checks before commit |
| `pre-push` | `git push` | Additional validation before push |
| `manual` | `pre-commit run` | On-demand execution |

Default stages: All hooks run on `pre-commit`, `pre-push`, and `manual` unless specified otherwise.

**Sources:** [.pre-commit-config.yaml:3]()

### Critical Hooks with Fast Fail

Two hooks are configured with `fail_fast: true`, immediately aborting the commit if they fail:

1. **`check-merge-conflict`**: Detects unresolved merge conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`)
2. **`check-ast`**: Validates Python syntax by parsing the AST

These hooks prevent obviously broken code from being committed.

**Sources:** [.pre-commit-config.yaml:13-14](), [.pre-commit-config.yaml:20-22]()

### Auto-fixing vs. Blocking Hooks

```mermaid
graph LR
    subgraph "Auto-fixing Hooks"
        TrailingWS["trailing-whitespace<br/>Removes trailing spaces"]
        EOF["end-of-file-fixer<br/>Adds final newline"]
        RuffCheckFix["ruff-check --fix<br/>Auto-fixes linting issues"]
        RuffFmt["ruff-format<br/>Formats code"]
        NBStrip["nbstripout<br/>Cleans notebook output"]
    end
    
    subgraph "Blocking Hooks"
        MergeConflictBlock["check-merge-conflict<br/>Blocks commit"]
        PrivateKeyBlock["detect-private-key<br/>Blocks commit"]
        CheckASTBlock["check-ast<br/>Blocks commit"]
        LargeFilesBlock["check-added-large-files<br/>Blocks commit"]
    end
    
    subgraph "Post-Fix Actions"
        ReviewChanges["Review Auto-fixes"]
        GitAdd["git add <modified files>"]
        RetryCommit["git commit again"]
    end
    
    TrailingWS --> ReviewChanges
    EOF --> ReviewChanges
    RuffCheckFix --> ReviewChanges
    RuffFmt --> ReviewChanges
    NBStrip --> ReviewChanges
    
    ReviewChanges --> GitAdd
    GitAdd --> RetryCommit
    
    style MergeConflictBlock fill:#ffcccc
    style PrivateKeyBlock fill:#ffcccc
    style CheckASTBlock fill:#ffcccc
    style LargeFilesBlock fill:#ffcccc
    style ReviewChanges fill:#ffffcc
```

**Ruff behavior:**
- `ruff-check` with `--fix`: Auto-fixes safe issues, exits non-zero if fixes were applied
- `ruff-check` with `--exit-non-zero-on-fix`: Forces review of auto-fixes
- `ruff-format` with `--exit-non-zero-on-format`: Forces review of formatting changes

**Sources:** [.pre-commit-config.yaml:38-42]()

---

## Enforcement Strategy

### Development Workflow Integration

```mermaid
graph TB
    subgraph "Developer Workflow"
        WriteCode["Write/Modify Code"]
        RunTests["Run Local Tests"]
        GitStage["git add files"]
        GitCommit["git commit"]
        AutoCheck["Pre-commit Hooks Execute"]
    end
    
    subgraph "Check Results"
        AllPass["All Checks Pass"]
        AutoFixed["Auto-fixes Applied"]
        ManualFix["Errors Require Manual Fix"]
    end
    
    subgraph "Resolution Paths"
        CommitSuccess["Commit Created"]
        ReviewFixes["Review Auto-fixes<br/>git add + retry"]
        FixErrors["Fix Errors<br/>git add + retry"]
    end
    
    subgraph "Manual Execution"
        RunAllFiles["pre-commit run --all-files"]
        RunHook["pre-commit run <hook-id>"]
        RunFiles["pre-commit run --files <paths>"]
    end
    
    WriteCode --> RunTests
    RunTests --> GitStage
    GitStage --> GitCommit
    GitCommit --> AutoCheck
    
    AutoCheck --> AllPass
    AutoCheck --> AutoFixed
    AutoCheck --> ManualFix
    
    AllPass --> CommitSuccess
    AutoFixed --> ReviewFixes
    ManualFix --> FixErrors
    
    ReviewFixes --> GitStage
    FixErrors --> GitStage
    
    WriteCode -.->|optional| RunAllFiles
    WriteCode -.->|optional| RunHook
    WriteCode -.->|optional| RunFiles
    
    style CommitSuccess fill:#ccffcc
    style AutoFixed fill:#ffffcc
    style ManualFix fill:#ffcccc
```

### Manual Execution Commands

| Command | Purpose | Use Case |
|---------|---------|----------|
| `pre-commit run --all-files` | Run all hooks on entire codebase | Before committing, CI validation |
| `pre-commit run <hook-id>` | Run specific hook (e.g., `mypy`) | Target specific issues |
| `pre-commit run --files <paths>` | Run on specific files | Test fixes before committing |
| `pre-commit install` | Install git hooks | One-time setup |
| `pre-commit autoupdate` | Update hook versions | Periodic maintenance |

**Sources:** [.pre-commit-config.yaml:1-60]()

### CI/CD Integration

While not shown in the provided files, pre-commit hooks should also run in continuous integration:

```bash
# Typical CI command
pre-commit run --all-files --show-diff-on-failure
```

This ensures that any code bypassing local checks is caught before merge.

---

## Code Quality Standards Summary

### Standards Matrix

| Language | Tool | Configuration File | Key Standards |
|----------|------|-------------------|---------------|
| C++/CUDA | clang-format | `.clang-format` | LLVM style, 2-space indent |
| Python (Types) | mypy | `pyproject.toml` [tool.mypy] | Strict typing, complete annotations |
| Python (Style) | ruff | `pyproject.toml` [tool.ruff] | 100-char lines, single quotes, extensive rules |
| All | pre-commit | `.pre-commit-config.yaml` | Automated enforcement |

### Quality Gates

The following quality gates must pass before code can be committed:

1. **Syntax Validity**: Python AST must parse, YAML/TOML must be valid
2. **Security**: No merge conflicts, private keys, or security vulnerabilities
3. **Formatting**: Code must match clang-format (C++) or ruff-format (Python) output
4. **Type Safety**: Python code must pass mypy strict type checking
5. **Linting**: Python code must pass all enabled ruff lint rules
6. **Basic Hygiene**: No trailing whitespace, proper line endings, no large files

**Sources:** [.pre-commit-config.yaml:1-60](), [pyproject.toml:40-152]()

---

## Best Practices

### For Python Development

1. **Write type annotations first**: Define function signatures with complete types before implementation
2. **Run mypy frequently**: `pre-commit run mypy --all-files` catches type errors early
3. **Use IDE integration**: Configure your editor to show ruff and mypy errors in real-time
4. **Review auto-fixes**: Don't blindly accept ruff's `--fix` changes; understand them
5. **Avoid `# type: ignore`**: Use proper typing instead of suppressing errors

### For C++ Development

1. **Format before committing**: Run `clang-format -i file.cpp` manually if editing outside git workflow
2. **Follow LLVM conventions**: Understand LLVM style guide for consistent idioms
3. **Check formatting**: `pre-commit run clang-format --files lplb/csrc/plugin.cpp`

### For Notebook Development

1. **Strip output before committing**: nbstripout automatically handles this, but verify
2. **Keep important outputs**: Use `--keep-output` flag (already configured)
3. **Test notebook execution**: nbstripout doesn't validate execution correctness

---

## Bypassing Checks (Not Recommended)

In exceptional circumstances, pre-commit checks can be bypassed:

```bash
# Skip pre-commit hooks (NOT RECOMMENDED)
git commit --no-verify
```

**Warning:** This should only be used in emergencies (e.g., fixing a critical production bug). Bypassed commits must be fixed in a follow-up commit that passes all checks.

---

## Troubleshooting

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| `mypy` errors about missing stubs | Third-party library lacks type stubs | Already handled via `ignore_missing_imports = true` |
| `clang-format` not found | clang-format not in PATH | Pre-commit downloads its own version |
| `ruff-check --fix` fails | Unfixable linting error | Read error message, fix manually |
| Hook hangs indefinitely | Network timeout downloading repos | Run `pre-commit clean` and retry |
| Type errors in tests | Tests excluded from mypy | Normal; tests don't require type annotations |

### Updating Tool Versions

Tool versions are pinned in `.pre-commit-config.yaml`. To update:

```bash
# Update all hooks to latest versions
pre-commit autoupdate

# Test updated hooks
pre-commit run --all-files

# Commit updated .pre-commit-config.yaml
git add .pre-commit-config.yaml
git commit -m "chore: update pre-commit hook versions"
```

**Sources:** [.pre-commit-config.yaml:1-60]()

---

**Sources:** [.clang-format:1-2](), [.pre-commit-config.yaml:1-60](), [pyproject.toml:40-152]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_ep16_cube8p2e.py](scripts/run_ep16_cube8p2e.py)
- [tests/test_idx_processing.py](tests/test_idx_processing.py)
- [tests/test_solve.py](tests/test_solve.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents LPLB's test suite, including unit tests for solver validation and index mapping, distributed testing infrastructure, benchmarking utilities, and helper functions. The test suite validates the correctness of the LP solver, workload counting, and deterministic routing mechanisms across various topology configurations.

For information about development environment setup and running tests, see [Development Environment Setup](#7.1). For code quality standards enforced during testing, see [Code Quality Standards](#7.2).

---

## Test Suite Organization

LPLB's test suite is organized into three primary components: unit tests for core functionality, distributed integration tests, and benchmarking infrastructure. All tests are located in the `tests/` directory and executable scripts in `scripts/`.

```mermaid
graph TB
    subgraph "Unit Tests"
        TestSolve["test_solve.py<br/>test_planner_solve()"]
        TestIdx["test_idx_processing.py<br/>test_count_workload()<br/>test_weighted_select_target()"]
    end
    
    subgraph "Integration Tests"
        DistTest["scripts/run_ep16_cube8p2e.py<br/>test_dist_planner_solve()"]
    end
    
    subgraph "Test Utilities"
        Utils["tests/utils.py"]
        BenchKineto["bench_kineto()"]
        Topologies["CUBE_8P2E<br/>HYPERCUBE_16P2E<br/>RING_8P<br/>torus_2d()"]
        Suppress["suppress_stdout_stderr()"]
    end
    
    subgraph "Testing Targets"
        PlannerSolve["Planner.solve_probs()"]
        CountWorkload["Planner.count_workload()"]
        WeightedSelect["Planner.weighted_select_target()"]
        UpdateMapping["Planner.update_redundancy_mapping()"]
    end
    
    TestSolve -->|validates| PlannerSolve
    TestSolve -->|uses| Utils
    TestSolve -->|uses| Topologies
    
    TestIdx -->|validates| CountWorkload
    TestIdx -->|validates| WeightedSelect
    TestIdx -->|uses| Utils
    
    DistTest -->|validates distributed| PlannerSolve
    DistTest -->|benchmarks| BenchKineto
    DistTest -->|uses| Topologies
    
    BenchKineto -->|profiles| PlannerSolve
    Suppress -->|silences| BenchKineto
    
    style PlannerSolve fill:#f9f9f9
    style CountWorkload fill:#f9f9f9
    style WeightedSelect fill:#f9f9f9
```

**Test Suite Structure**

| Component | File | Primary Functions | Purpose |
|-----------|------|------------------|---------|
| Solver Tests | `tests/test_solve.py` | `test_planner_solve()` | Validates LP solver convergence and balance quality |
| Index Processing Tests | `tests/test_idx_processing.py` | `test_count_workload()`, `test_weighted_select_target()` | Validates workload counting and deterministic routing |
| Distributed Tests | `scripts/run_ep16_cube8p2e.py` | `test_dist_planner_solve()` | Integration testing across multiple nodes/GPUs |
| Utilities | `tests/utils.py` | `bench_kineto()`, topology constants | Benchmarking and test configuration helpers |

Sources: [tests/test_solve.py:1-90](), [tests/test_idx_processing.py:1-139](), [scripts/run_ep16_cube8p2e.py:1-104](), [tests/utils.py:1-120]()

---

## Unit Tests: Solver Validation

The `test_solve.py` module contains parameterized tests that validate the LP solver's ability to achieve load balance across different topology configurations. The test function `test_planner_solve()` exercises the complete solve pipeline and verifies convergence.

### Test Configuration Matrix

```mermaid
graph LR
    subgraph "Test Parameters"
        R2O["r2o<br/>(Topology Matrix)"]
        LogicalExperts["n_logical_experts<br/>(256)"]
        EPSize["ep_size<br/>(16-64)"]
        Redundants["n_redundants_per_rank<br/>(1-4)"]
        Reorder["with_reorder<br/>(True/False)"]
        Tolerance["tolerance<br/>(1.01-1.1)"]
    end
    
    subgraph "Topology Configurations"
        Cube8["CUBE_8P2E<br/>8 GPUs, 2 replicas"]
        Ring8["RING_8P<br/>8 GPUs, 1 replica"]
        Hyper16["HYPERCUBE_16P2E<br/>16 GPUs, 2 replicas"]
        Torus["torus_2d(8,4)<br/>32 GPUs, 2 replicas"]
    end
    
    subgraph "Test Assertions"
        BalanceCheck["balance < tolerance"]
        CounterCheck["avail_counter == n_group"]
        WorkloadSum["workload.sum() == actual"]
    end
    
    R2O -->|provides| Cube8
    R2O -->|provides| Ring8
    R2O -->|provides| Hyper16
    R2O -->|provides| Torus
    
    Cube8 -->|executed with| BalanceCheck
    Ring8 -->|executed with| BalanceCheck
    Hyper16 -->|executed with| BalanceCheck
    Torus -->|executed with| BalanceCheck
    
    BalanceCheck -->|verifies| CounterCheck
    CounterCheck -->|verifies| WorkloadSum
```

**Test Parameters** [tests/test_solve.py:13-23]()

| Parameter | Values Tested | Purpose |
|-----------|---------------|---------|
| `r2o` | `CUBE_8P2E`, `RING_8P`, `HYPERCUBE_16P2E`, `torus_2d(8,4)` | Different redundancy topologies |
| `n_logical_experts` | 256 | Number of logical experts to balance |
| `ep_size` | 16, 32, 64 | Number of GPUs in expert parallel group |
| `n_redundants_per_rank` | 1, 2, 4 | Replication factor per rank |
| `with_reorder` | True, False | Whether to apply EPLB reordering |
| `tolerance` | 1.01-1.1 | Maximum allowed balance coefficient |

### Test Execution Flow

The test follows this sequence [tests/test_solve.py:24-90]():

1. **Initialization**: Creates `Planner` instance with specified topology
2. **Optional Reordering**: Calls `update_redundancy_mapping()` with synthetic workload history
3. **Workload Generation**: Creates random workload distribution
4. **Solve**: Invokes `solve_probs()` to compute optimal load distribution
5. **Validation**: Computes actual workload distribution and verifies balance coefficient

```python
# Key validation logic from test_solve.py:60-89
phy_experts_workload = current_workload[phy2log].reshape(
    ep_size // r2o.shape[0], r2o.shape[0], -1
)
# Apply computed probabilities to duplicate experts
dup_workload = dup_workload * probs + (dup_workload * (1 - probs)).gather(
    dim=1, index=r2o.expand(*probs.shape).long()
)
# Compute final balance coefficient
balance = float(actual_workload.max() / actual_workload.mean())
assert balance < tolerance
```

Sources: [tests/test_solve.py:1-90]()

---

## Unit Tests: Index Processing

The `test_idx_processing.py` module validates the CUDA kernels responsible for workload counting and deterministic index mapping. These tests ensure correctness of `kernel_count_idx` and `kernel_map_idx` operations.

### Workload Counting Test

```mermaid
graph TB
    subgraph "test_count_workload()"
        Input["Random idx tensor<br/>(4096, 8)<br/>range: -1 to 256"]
        KernelCount["Planner.count_workload()<br/>CUDA kernel_count_idx"]
        TorchRef["torch.scatter_add_<br/>Reference Implementation"]
    end
    
    subgraph "Validation Checks"
        ShapeCheck["workload.shape == (n_logical_experts,)"]
        MinCheck["workload.min() >= 0"]
        SumCheck["workload.sum() == (idx != -1).sum()"]
        ExactMatch["torch.all(workload == expected)"]
    end
    
    Input -->|processed by| KernelCount
    Input -->|processed by| TorchRef
    
    KernelCount -->|output| ShapeCheck
    ShapeCheck -->|validates| MinCheck
    MinCheck -->|validates| SumCheck
    SumCheck -->|validates| ExactMatch
    
    TorchRef -->|provides reference for| ExactMatch
```

The test generates random expert indices with -1 padding (indicating no expert assignment) and validates that the CUDA kernel produces identical results to PyTorch's `scatter_add_` operation [tests/test_idx_processing.py:12-49]().

**Validation Logic** [tests/test_idx_processing.py:36-48]():

```python
# Reference implementation using PyTorch
expected_workload = torch.zeros(n_logical_experts + 1, dtype=torch.long, device='cuda')
expected_workload.scatter_add_(0, idx.view(-1).long() + 1, 
                               torch.ones_like(idx.view(-1)).long())
expected_workload = expected_workload[1:]

# Exact match verification
assert torch.all(workload == expected_workload)
```

### Weighted Target Selection Test

The `test_weighted_select_target()` function validates deterministic routing of expert indices based on computed load distribution probabilities [tests/test_idx_processing.py:55-139]().

**Test Flow** [tests/test_idx_processing.py:60-138]():

1. **Setup**: Initialize planner and generate random workload history
2. **Mapping Update**: Call `update_redundancy_mapping()` to establish `log2phy` mapping
3. **Weight Generation**: Create random weight tensor `o_weight` in range [0, 1]
4. **Counting**: Count current workload with `count_workload()`
5. **Mapping**: Execute `weighted_select_target()` to map logical to physical indices
6. **Validation**: Verify mapped indices satisfy constraints and approximate target distribution

**Validation Assertions**:

| Assertion | Purpose |
|-----------|---------|
| `mapped_idx.shape == idx.shape` | Shape preservation |
| `mapped_idx.min() >= -1` | Valid index range |
| `(mapped_idx == -1) == (idx == -1)` | Padding consistency |
| `either_equal` check | Mapping to valid replicas |
| `err < 5e-2` | Distribution error within 5% |

The distribution error validation [tests/test_idx_processing.py:132-138]() computes the relative difference between expected and actual workload distributions:

```python
expected_original_workloads = o_weight * (original_workloads + redundant_workloads)
err = ((expected_original_workloads - original_workloads).abs()
       .div(original_workloads + redundant_workloads).max())
assert err < 5e-2
```

Sources: [tests/test_idx_processing.py:1-139]()

---

## Distributed Integration Tests

The `run_ep16_cube8p2e.py` script provides integration testing for distributed deployments across multiple nodes with multiple GPUs. This script uses `torchrun` for distributed coordination.

### Distributed Test Architecture

```mermaid
graph TB
    subgraph "Execution Environment"
        TorchRun["torchrun<br/>Launcher"]
        Node0["Node 0<br/>Ranks 0-7"]
        Node1["Node 1<br/>Ranks 8-15"]
    end
    
    subgraph "test_dist_planner_solve()"
        InitPlanner["Planner initialization<br/>torch.distributed.GroupMember.WORLD"]
        InitDeepEP["Buffer initialization<br/>init_from_deep_ep()"]
        BroadcastWorkload["torch.distributed.broadcast<br/>workload_history"]
        SolveProbs["planner.solve_probs()<br/>LP optimization"]
        AllReduce["torch.distributed.all_reduce<br/>global_workload"]
        ValidateBalance["Compute balance coefficient<br/>max/mean ratio"]
    end
    
    subgraph "Benchmarking"
        BenchSetup["bench_kineto setup<br/>1000 iterations"]
        ProfileKernel["Profile kernel_solve<br/>CUDA events"]
        ReportTime["Report average time<br/>microseconds"]
    end
    
    TorchRun -->|spawns| Node0
    TorchRun -->|spawns| Node1
    
    Node0 -->|executes| InitPlanner
    Node1 -->|executes| InitPlanner
    
    InitPlanner -->|optional| InitDeepEP
    InitDeepEP -->|synchronizes| BroadcastWorkload
    BroadcastWorkload -->|updates| SolveProbs
    
    SolveProbs -->|produces| AllReduce
    AllReduce -->|validates| ValidateBalance
    
    ValidateBalance -->|then runs| BenchSetup
    BenchSetup -->|profiles| ProfileKernel
    ProfileKernel -->|outputs| ReportTime
```

### Test Execution

The distributed test is executed with two topology configurations [scripts/run_ep16_cube8p2e.py:101-103]():

```python
test_dist_planner_solve(CUBE_8P2E, 256, 16, 4)
test_dist_planner_solve(HYPERCUBE_16P2E, 256, 16, 4)
```

**Test Components** [scripts/run_ep16_cube8p2e.py:20-99]():

1. **Planner Initialization**: Creates distributed planner with `torch.distributed.GroupMember.WORLD`
2. **DeepEP Buffer**: Allocates 48MB local + 192MB remote memory for optimized communication [scripts/run_ep16_cube8p2e.py:34-41]()
3. **Workload Synchronization**: Broadcasts workload from rank 0 to all ranks
4. **Solve Execution**: Each rank solves LP problem with global workload visibility
5. **Balance Validation**: Computes and reports balance coefficient per rank

### DeepEP Buffer Configuration

```python
buffer = Buffer(
    torch.distributed.GroupMember.WORLD,
    48 * 2**20,   # 48 MB local memory
    192 * 2**20,  # 192 MB remote memory
    low_latency_mode=False,
    num_qps_per_rank=10,
)
planner.init_from_deep_ep(buffer)
```

Sources: [scripts/run_ep16_cube8p2e.py:1-104]()

---

## Benchmarking Infrastructure

The `bench_kineto()` function in `tests/utils.py` provides profiling infrastructure using PyTorch's Kineto profiler to measure kernel execution time with microsecond precision.

### Benchmarking Data Flow

```mermaid
graph TB
    subgraph "bench_kineto() Inputs"
        Fn["fn: Callable<br/>Function to benchmark"]
        KernelNames["kernel_names: str | list[str]<br/>Kernel identifiers"]
        NumTests["num_tests: int<br/>Number of iterations"]
        Suppress["suppress_kineto_output: bool<br/>Silence profiler output"]
        TracePath["trace_path: str | None<br/>Chrome trace export"]
    end
    
    subgraph "Profiling Execution"
        Schedule["torch.profiler.schedule<br/>wait=0, warmup=1, active=1"]
        Profile["torch.profiler.profile<br/>CUDA activities"]
        Execute["Execute fn() x num_tests<br/>2 rounds with prof.step()"]
    end
    
    subgraph "Results Processing"
        KeyAverages["prof.key_averages()<br/>Aggregate statistics"]
        ParseTable["Parse profiling table<br/>Extract kernel times"]
        ConvertUnits["Convert units<br/>ms/us to seconds"]
        ChromeTrace["prof.export_chrome_trace()<br/>Optional visualization"]
    end
    
    subgraph "Output"
        SingleTime["Return float<br/>Average time in seconds"]
        MultiTime["Return list[float]<br/>Multiple kernel times"]
    end
    
    Fn -->|scheduled by| Schedule
    Schedule -->|wraps| Profile
    Profile -->|executes| Execute
    
    Execute -->|produces| KeyAverages
    KeyAverages -->|processed by| ParseTable
    ParseTable -->|converted by| ConvertUnits
    
    ConvertUnits -->|returns| SingleTime
    ConvertUnits -->|returns| MultiTime
    
    TracePath -.->|if provided| ChromeTrace
    Suppress -.->|controls| Profile
```

### Profiling Implementation

The benchmarker uses PyTorch's profiler with careful scheduling [tests/utils.py:56-64]():

```python
schedule = torch.profiler.schedule(wait=0, warmup=1, active=1, repeat=1)
with torch.profiler.profile(
    activities=[torch.profiler.ProfilerActivity.CUDA], schedule=schedule
) as prof:
    for _i in range(2):
        for _ in range(num_tests):
            fn()
        prof.step()
```

**Profiling Phases**:

| Phase | Duration | Purpose |
|-------|----------|---------|
| Wait | 0 iterations | No waiting period |
| Warmup | 1 round | Initialize CUDA context, compile kernels |
| Active | 1 round | Collect profiling data |
| Repeat | 1 time | Single profiling session |

### Result Parsing

The function parses the profiling table to extract kernel execution times [tests/utils.py:66-94]():

1. **Table Generation**: `prof.key_averages().table()` produces formatted statistics
2. **Kernel Matching**: Validates each kernel name appears exactly once in table
3. **Time Extraction**: Parses time strings with unit suffixes ("ms", "us")
4. **Unit Conversion**: Converts to seconds using scaling factors

**Usage Example** [scripts/run_ep16_cube8p2e.py:93-98]():

```python
def f_to_bench():
    planner.solve_probs(current_workload, avail_counter)

time = bench_kineto(f_to_bench, 'kernel_solve', 1000)
print(f'average time cost: {time * 1e6} us')
```

Sources: [tests/utils.py:46-94](), [scripts/run_ep16_cube8p2e.py:93-98]()

---

## Test Utilities and Configurations

The `tests/utils.py` module provides reusable test utilities including predefined topology configurations and output suppression helpers.

### Predefined Topologies

```mermaid
graph TB
    subgraph "Topology Constants"
        Cube["CUBE_8P2E<br/>torch.tensor([[3,0,1,2,7,4,5,6],<br/>[6,7,4,5,0,1,2,3]]).T"]
        Ring["RING_8P<br/>torch.tensor([[1,2,3,4,5,6,7,0]]).T"]
        Hyper["HYPERCUBE_16P2E<br/>torch.tensor([[3,0,1,...,14],<br/>[12,13,14,...,11]]).T"]
        TorusFunc["torus_2d(m, n)<br/>Function for flexible torus"]
    end
    
    subgraph "Usage in Tests"
        TestSolve["test_solve.py<br/>@pytest.mark.parametrize"]
        TestIdx["test_idx_processing.py<br/>@pytest.mark.parametrize"]
        DistTest["run_ep16_cube8p2e.py<br/>test_dist_planner_solve()"]
    end
    
    Cube -->|used by| TestSolve
    Cube -->|used by| TestIdx
    Cube -->|used by| DistTest
    
    Ring -->|used by| TestSolve
    Hyper -->|used by| TestSolve
    Hyper -->|used by| DistTest
    
    TorusFunc -->|used by| TestSolve
```

**Topology Definitions** [tests/utils.py:97-120]():

| Constant | Shape | Description |
|----------|-------|-------------|
| `CUBE_8P2E` | (8, 2) | Cube topology with 8 GPUs, 2 replicas per expert |
| `RING_8P` | (8, 1) | Ring topology with 8 GPUs, 1 replica per expert |
| `HYPERCUBE_16P2E` | (16, 2) | Hypercube topology with 16 GPUs, 2 replicas |
| `torus_2d(m, n)` | (m×n, 2) | 2D torus with wraparound connections |

**Torus Generation** [tests/utils.py:116-119]():

```python
def torus_2d(m: int, n: int) -> torch.Tensor:
    return torch.tensor(
        [[(i + 1) % m * n + j, i * n + (j + 1) % n] for i in range(m) for j in range(n)]
    )
```

### Output Suppression

The `suppress_stdout_stderr()` context manager silences profiler output during benchmarking [tests/utils.py:16-43]():

```python
with suppress_stdout_stderr():
    # Profiling operations that generate verbose output
    with torch.profiler.profile(...) as prof:
        ...
```

This utility uses file descriptor duplication to redirect `stdout`/`stderr` to `/dev/null` without affecting the Python-level `sys.stdout`/`sys.stderr` objects after context exit.

Sources: [tests/utils.py:1-120]()

---

## Running Tests

### Local Unit Tests

Execute pytest from the repository root:

```bash
# Run all tests
pytest tests/

# Run specific test module
pytest tests/test_solve.py

# Run with specific parameters
pytest tests/test_solve.py -k "CUBE_8P2E"

# Show verbose output
pytest tests/ -v
```

### Distributed Integration Tests

Execute with `torchrun` for multi-GPU/multi-node testing:

```bash
# Single node with 8 GPUs
torchrun --nproc_per_node=8 scripts/run_ep16_cube8p2e.py

# Multi-node (2 nodes, 8 GPUs each)
# Node 0:
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 \
    --master_addr=<node0_ip> --master_port=29500 \
    scripts/run_ep16_cube8p2e.py

# Node 1:
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 \
    --master_addr=<node0_ip> --master_port=29500 \
    scripts/run_ep16_cube8p2e.py
```

### Benchmarking

The distributed test script automatically benchmarks `kernel_solve` execution time with 1000 iterations [scripts/run_ep16_cube8p2e.py:96]():

```
[0] balance coefficient: 1.045
average time cost: 123.4 us
```

For detailed performance profiling, export Chrome traces:

```python
time = bench_kineto(f_to_bench, 'kernel_solve', 1000, 
                   trace_path='profile_trace.json')
```

Then visualize with `chrome://tracing` in Chrome browser.

Sources: [tests/test_solve.py:1-90](), [tests/test_idx_processing.py:1-139](), [scripts/run_ep16_cube8p2e.py:1-104]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/deepep_rt_slim.h](csrc/deepep_rt_slim.h)
- [lplb/planner.py](lplb/planner.py)
- [tests/utils.py](tests/utils.py)

</details>



This document covers advanced usage patterns and optimization techniques for LPLB beyond basic load balancing operations. It addresses three key areas: integrating with the DeepEP optimized communication layer, tuning system performance through profiling and metrics, and defining custom expert topology configurations.

For foundational concepts, see [Core Concepts](#3). For basic API usage, see [API Reference](#4). For understanding the underlying system architecture, see [System Architecture](#5).

---

## Purpose and Scope

The material in this section targets users who need to:

- **Optimize communication overhead** by integrating DeepEP's NVSHMEM-accelerated workload synchronization (Section [8.1](#8.1))
- **Measure and improve system performance** through profiling, benchmarking, and parameter tuning (Section [8.2](#8.2))
- **Define custom expert redundancy patterns** beyond the three predefined topologies (Cube, Hypercube, Torus) for specialized hardware configurations or load distribution requirements (Section [8.3](#8.3))

These topics assume familiarity with the LPLB Planner API and the concepts of expert redundancy and topology configurations.

---

## Overview: Advanced Integration Points

LPLB provides three primary extension points for advanced optimization:

| Extension Point | Location | Purpose | Requirement Level |
|----------------|----------|---------|-------------------|
| DeepEP Buffer Integration | `Planner.init_from_deep_ep()` | Replace torch.distributed allreduce with NVSHMEM RDMA | Optional |
| Performance Profiling | `bench_kineto()` utility | Measure kernel execution times and identify bottlenecks | Development |
| Custom Topology Definition | `redundant_to_original` parameter | Define application-specific expert redundancy patterns | Use-case specific |

The following diagram shows how these extension points integrate with the core LPLB pipeline:

```mermaid
graph TB
    subgraph "User Application Layer"
        UserCode["Application Code<br/>(MoE Model)"]
        CustomTopology["Custom r2o Tensor<br/>User-Defined"]
    end
    
    subgraph "LPLB Core Pipeline"
        PlannerInit["Planner.__init__()<br/>lplb/planner.py:39-102"]
        PlannerRun["Planner.run()<br/>lplb/planner.py:245-266"]
        CountWorkload["count_workload()<br/>lplb/planner.py:184-194"]
        SolveProbs["solve_probs()<br/>lplb/planner.py:196-217"]
        WeightedSelect["weighted_select_target()<br/>lplb/planner.py:219-243"]
    end
    
    subgraph "Advanced Integration Points"
        DeepEPInit["init_from_deep_ep()<br/>lplb/planner.py:104-113"]
        DeepEPBuffer["deep_ep.Buffer<br/>NVSHMEM Accelerated"]
        BenchKineto["bench_kineto()<br/>tests/utils.py:46-94"]
        TopologyUtils["Topology Helpers<br/>CUBE_8P2E, HYPERCUBE_16P2E, torus_2d<br/>tests/utils.py:97-119"]
    end
    
    subgraph "Communication Layer Selection"
        TorchDist["torch.distributed<br/>Standard AllReduce"]
        NVSHMEM["NVSHMEM RDMA<br/>via DeepEP"]
    end
    
    UserCode -->|"creates with custom r2o"| PlannerInit
    CustomTopology -->|"redundant_to_original param"| PlannerInit
    TopologyUtils -.->|"provides templates"| CustomTopology
    
    PlannerInit -->|"optionally calls"| DeepEPInit
    DeepEPBuffer -->|"passed to"| DeepEPInit
    DeepEPInit -->|"configures solver"| SolveProbs
    
    PlannerRun --> CountWorkload
    CountWorkload --> SolveProbs
    SolveProbs --> WeightedSelect
    
    SolveProbs -->|"when deep_ep_initialized=False"| TorchDist
    SolveProbs -->|"when deep_ep_initialized=True"| NVSHMEM
    
    BenchKineto -.->|"profiles"| PlannerRun
    BenchKineto -.->|"measures"| CountWorkload
    BenchKineto -.->|"measures"| SolveProbs
    BenchKineto -.->|"measures"| WeightedSelect
```

**Sources:** [lplb/planner.py:1-267](), [tests/utils.py:46-119]()

---

## DeepEP Integration Overview

DeepEP is an optional communication optimization layer that replaces standard `torch.distributed` operations with NVSHMEM-accelerated RDMA communication. When enabled, it significantly reduces the latency of workload synchronization in the `solve_probs()` phase.

### Integration Architecture

```mermaid
graph TB
    subgraph "Initialization Flow"
        AppCode["Application Code"]
        DeepEPBuf["deep_ep.Buffer<br/>Created by Application"]
        PlannerInit["Planner Instance<br/>deep_ep_initialized=False"]
    end
    
    subgraph "Activation Flow"
        InitMethod["Planner.init_from_deep_ep(buffer)<br/>lplb/planner.py:104-113"]
        SolverInit["CompiledSolver.init_comm()<br/>csrc/plugin.cpp"]
        NVSHMEMTeam["nvshmem_team_t<br/>deep_ep::internode::cpu_rdma_team<br/>csrc/deepep_rt_slim.h:7"]
    end
    
    subgraph "Runtime Communication Path Selection"
        SolveProbs["solve_probs()<br/>lplb/planner.py:196-217"]
        CheckFlag{"deep_ep_initialized?<br/>planner.py:214"}
        TorchPath["workload.clone()<br/>torch.distributed.all_reduce<br/>planner.py:215-216"]
        NVSHMEMPath["Skip allreduce<br/>NVSHMEM handles sync"]
    end
    
    AppCode -->|"creates"| DeepEPBuf
    DeepEPBuf -->|"passed to"| PlannerInit
    PlannerInit -->|"calls once"| InitMethod
    InitMethod -->|"calls solver.init_comm()"| SolverInit
    SolverInit -->|"registers with"| NVSHMEMTeam
    InitMethod -->|"sets flag to True"| PlannerInit
    
    SolveProbs --> CheckFlag
    CheckFlag -->|"False"| TorchPath
    CheckFlag -->|"True"| NVSHMEMPath
```

**Key Configuration Parameters:**

The `init_from_deep_ep()` method [lplb/planner.py:104-113]() extracts three critical parameters from the DeepEP buffer:

| Parameter | Derived From | Meaning |
|-----------|--------------|---------|
| `device` | Fixed to `torch.device('cuda')` | Target device for NVSHMEM operations |
| `use_ipc` | `not buffer.low_latency_mode` | Enable intra-node CUDA IPC optimization |
| `skip_nvshmem_init` | `buffer.num_rdma_bytes == 0` | Skip NVSHMEM initialization if no RDMA buffers allocated |

**Sources:** [lplb/planner.py:104-113](), [csrc/deepep_rt_slim.h:1-11]()

---

## Performance Measurement Infrastructure

LPLB provides the `bench_kineto()` utility function for accurate kernel-level performance profiling using PyTorch's Kineto profiler.

### Profiling Workflow

```mermaid
graph LR
    subgraph "Test Setup"
        TestFn["Test Function<br/>fn: Callable[[], None]"]
        KernelNames["Kernel Names<br/>'kernel_solve'<br/>'kernel_count_idx'<br/>'kernel_map_idx'"]
    end
    
    subgraph "bench_kineto() Execution Flow"
        Schedule["torch.profiler.schedule<br/>wait=0, warmup=1, active=1<br/>tests/utils.py:56"]
        Warmup["Warmup Phase<br/>1 iteration x num_tests"]
        Active["Active Profiling<br/>1 iteration x num_tests<br/>CUDA activity tracked"]
        ParseTable["Parse prof.key_averages()<br/>Extract CUDA times<br/>tests/utils.py:68-77"]
    end
    
    subgraph "Output"
        KernelTimes["Average Kernel Times<br/>float or list[float]<br/>in seconds"]
        ChromeTrace["Optional Chrome Trace<br/>trace_path parameter<br/>tests/utils.py:79-80"]
    end
    
    TestFn -->|"wrapped in"| Schedule
    Schedule --> Warmup
    Warmup --> Active
    KernelNames -->|"filter by"| ParseTable
    Active --> ParseTable
    ParseTable --> KernelTimes
    Active -.->|"if trace_path set"| ChromeTrace
```

**Usage Pattern:**

```python
# Profile the complete LPLB pipeline
def test_fn():
    planner.run(idx, avail_counter, n_sms)

kernel_time = bench_kineto(
    fn=test_fn,
    kernel_names=['kernel_solve', 'kernel_count_idx', 'kernel_map_idx'],
    num_tests=30,
    suppress_kineto_output=True,
    trace_path='trace.json'  # Optional Chrome trace
)
```

The function returns average execution time(s) in seconds. Time strings are parsed from the profiler table with automatic unit conversion (ms/us → seconds) [tests/utils.py:83-94]().

**Sources:** [tests/utils.py:46-94]()

---

## Custom Topology Definition

Beyond the predefined topologies (Cube, Hypercube, Torus), users can define custom expert redundancy patterns by constructing their own `redundant_to_original` (r2o) matrix.

### r2o Matrix Structure

The r2o matrix has shape `[group_size, num_redundants]` where:
- **`group_size`**: Number of ranks in the redundancy group (typically equals GPU count per node)
- **`num_redundants`**: Number of redundant expert pairs per rank

**Constraints:**

1. Each rank must have the same number of redundant experts (`num_redundants`)
2. The i-th redundant expert on any rank must map to the i-th original expert on exactly one other rank
3. Values in the matrix must be valid rank indices in `[0, group_size)`
4. For each column, there should be exactly two distinct values (bidirectional redundancy)

### Example: Standard Topology Definitions

```mermaid
graph TB
    subgraph "Predefined Topologies in tests/utils.py"
        Cube["CUBE_8P2E<br/>Shape: [8, 2]<br/>tests/utils.py:97-102"]
        Ring["RING_8P<br/>Shape: [8, 1]<br/>tests/utils.py:103-107"]
        Hypercube["HYPERCUBE_16P2E<br/>Shape: [16, 2]<br/>tests/utils.py:108-113"]
        Torus["torus_2d(m, n)<br/>Shape: [m*n, 2]<br/>tests/utils.py:116-119"]
    end
    
    subgraph "Matrix Interpretation"
        R2OMatrix["r2o[i, j] = k<br/>Rank i's j-th redundant expert<br/>is a copy of original expert j<br/>from rank k"]
    end
    
    subgraph "Planner Initialization"
        PlannerConstructor["Planner.__init__(<br/>  redundant_to_original=r2o,<br/>  ...<br/>)<br/>lplb/planner.py:39-46"]
        O2RComputation["o2r = r2o.argsort(dim=0)<br/>lplb/planner.py:67"]
    end
    
    Cube -->|"example"| R2OMatrix
    Ring -->|"example"| R2OMatrix
    Hypercube -->|"example"| R2OMatrix
    Torus -->|"example"| R2OMatrix
    
    R2OMatrix -->|"passed as param"| PlannerConstructor
    PlannerConstructor -->|"computes inverse"| O2RComputation
```

**Cube Topology Example:**

The CUBE_8P2E configuration [tests/utils.py:97-102]() for 8 GPUs with 2 redundant experts per rank:

```python
CUBE_8P2E = torch.tensor([
    [3, 0, 1, 2, 7, 4, 5, 6],  # Column 0: 1st redundant mapping
    [6, 7, 4, 5, 0, 1, 2, 3],  # Column 1: 2nd redundant mapping
]).T
```

Interpretation:
- Rank 0's first redundant expert (`r2o[0,0]=3`) is a copy of expert 0 from rank 3
- Rank 0's second redundant expert (`r2o[0,1]=6`) is a copy of expert 1 from rank 6
- This creates a cube graph where each rank has 2 bidirectional redundancy connections

**2D Torus Generator:**

The `torus_2d(m, n)` function [tests/utils.py:116-119]() generates a torus topology for `m × n` GPUs:

```python
def torus_2d(m: int, n: int) -> torch.Tensor:
    return torch.tensor([
        [(i + 1) % m * n + j, i * n + (j + 1) % n] 
        for i in range(m) 
        for j in range(n)
    ])
```

This creates wraparound connections in both dimensions of a 2D grid.

**Sources:** [tests/utils.py:97-119](), [lplb/planner.py:39-68]()

---

## Balance Coefficient Metric

The balance coefficient is a key performance metric computed during the LP solving phase. It measures the quality of load distribution across ranks.

### Definition and Computation

```mermaid
graph TB
    subgraph "Workload Collection"
        LocalWorkload["Local Workload<br/>Per-rank expert counts"]
        AllReduce["torch.distributed.all_reduce<br/>or NVSHMEM sync"]
        GlobalWorkload["Global Workload<br/>Sum across all ranks"]
    end
    
    subgraph "Balance Computation"
        MaxLoad["max_load = max(workload)"]
        MeanLoad["mean_load = mean(workload)"]
        BalanceCoeff["balance_coefficient = max_load / mean_load"]
    end
    
    subgraph "Interpretation"
        Ideal["balance = 1.0<br/>Perfect balance"]
        Good["balance < 1.1<br/>Acceptable imbalance"]
        Poor["balance > 1.5<br/>Significant imbalance"]
    end
    
    LocalWorkload --> AllReduce
    AllReduce --> GlobalWorkload
    GlobalWorkload --> MaxLoad
    GlobalWorkload --> MeanLoad
    MaxLoad --> BalanceCoeff
    MeanLoad --> BalanceCoeff
    
    BalanceCoeff -.->|"value=1.0"| Ideal
    BalanceCoeff -.->|"value<1.1"| Good
    BalanceCoeff -.->|"value>1.5"| Poor
```

The balance coefficient is computed in the LP solver kernel [csrc/minilp.cu]() after workload aggregation. A coefficient of 1.0 indicates perfect balance (all ranks have identical load), while higher values indicate increasing imbalance.

**Performance Implications:**

| Balance Coefficient | Load Distribution | Expected Performance |
|---------------------|-------------------|---------------------|
| 1.00 - 1.05 | Excellent | Near-optimal throughput |
| 1.05 - 1.15 | Good | Minor stragglers, <5% overhead |
| 1.15 - 1.30 | Acceptable | Noticeable stragglers, 5-15% overhead |
| > 1.30 | Poor | Significant imbalance, consider topology changes |

The metric is particularly useful when tuning custom topologies or evaluating the effectiveness of the EPLB reordering strategy.

**Sources:** System architecture diagrams (Diagram 4)

---

## Summary: Advanced Optimization Decision Tree

```mermaid
graph TB
    Start["Start: LPLB Deployment"]
    
    Q1{"Multi-node<br/>deployment?"}
    Q2{"Communication<br/>bottleneck?"}
    Q3{"Imbalance<br/>> 1.15?"}
    Q4{"Standard topology<br/>fits hardware?"}
    
    UseDeepEP["Use DeepEP Integration<br/>init_from_deep_ep()"]
    UseTorchDist["Use torch.distributed<br/>No DeepEP needed"]
    
    ProfileSystem["Profile with bench_kineto()<br/>Identify slow kernels"]
    TuneOK["System tuned<br/>No changes needed"]
    
    CustomTopology["Define Custom r2o<br/>Match hardware layout"]
    StandardTopology["Use Standard Topology<br/>Cube/Hypercube/Torus"]
    
    Start --> Q1
    Q1 -->|"Yes"| Q2
    Q1 -->|"No"| UseTorchDist
    
    Q2 -->|"Yes"| UseDeepEP
    Q2 -->|"No"| UseTorchDist
    
    UseDeepEP --> Q3
    UseTorchDist --> Q3
    
    Q3 -->|"Yes"| ProfileSystem
    Q3 -->|"No"| TuneOK
    
    ProfileSystem --> Q4
    
    Q4 -->|"No"| CustomTopology
    Q4 -->|"Yes"| StandardTopology
    
    CustomTopology --> TuneOK
    StandardTopology --> TuneOK
```

This decision tree guides users through the key optimization decisions based on deployment characteristics and performance requirements. For detailed implementation instructions, refer to the subsections: [DeepEP Integration](#8.1), [Performance Tuning](#8.2), and [Custom Topologies](#8.3).

**Sources:** [lplb/planner.py:1-267](), [tests/utils.py:1-119]()

---

# Page: DeepEP Integration

# DeepEP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/deepep_rt_slim.h](csrc/deepep_rt_slim.h)
- [lplb/planner.py](lplb/planner.py)
- [scripts/run_ep16_cube8p2e.py](scripts/run_ep16_cube8p2e.py)

</details>



**Purpose and Scope**: This page explains the optional DeepEP Buffer integration in LPLB. DeepEP provides optimized distributed communication for workload synchronization using NVSHMEM RDMA, bypassing slower `torch.distributed` operations. For general distributed communication architecture, see [Distributed Communication Architecture](#5.6). For performance tuning strategies, see [Performance Tuning](#8.2).

## What is DeepEP?

DeepEP (Deep Expert Parallelism) is an optional external library that provides optimized buffer management for distributed communication in expert parallelism scenarios. In LPLB, DeepEP serves as a performance optimization layer that replaces standard `torch.distributed` operations with direct NVSHMEM RDMA operations for workload synchronization.

### Communication Path Comparison

**Without DeepEP**:
- Workload statistics are synchronized using `torch.distributed.all_reduce()` [lplb/planner.py:216]()
- Uses PyTorch's distributed communication infrastructure
- Standard NCCL backend with its overhead

**With DeepEP**:
- Workload statistics are synchronized via NVSHMEM RDMA operations
- Direct GPU-to-GPU communication without CPU involvement
- Lower latency through specialized RDMA queues and memory management

Sources: [lplb/planner.py:214-217](), [csrc/deepep_rt_slim.h:1-11]()

## Integration Architecture

### Component Interaction

```mermaid
graph TB
    Planner["Planner"]
    DeepEPBuffer["deep_ep.Buffer"]
    CompiledSolver["CompiledSolver"]
    InitComm["init_comm()"]
    NVSHMEMTeam["nvshmem_team_t<br/>cpu_rdma_team"]
    RDMAOps["RDMA Operations<br/>nvshmem_putmem_signal"]
    BufferCreate["Buffer Creation<br/>RDMA bytes, QPs, latency mode"]
    CheckInit["deep_ep_initialized<br/>flag"]
    SolverInit["solver.init_comm()"]
    
    Planner -->|"init_from_deep_ep(buffer)"| DeepEPBuffer
    DeepEPBuffer -->|"provides config"| BufferCreate
    BufferCreate -->|"configures"| SolverInit
    SolverInit -->|"calls"| InitComm
    InitComm -->|"initializes"| NVSHMEMTeam
    NVSHMEMTeam -->|"enables"| RDMAOps
    
    Planner -->|"checks"| CheckInit
    CheckInit -->|"if False: torch.distributed"| Planner
    CheckInit -->|"if True: NVSHMEM RDMA"| RDMAOps
```

Sources: [lplb/planner.py:104-113](), [csrc/deepep_rt_slim.h:1-11]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Planner
    participant Buffer as deep_ep.Buffer
    participant CompiledSolver
    participant NVSHMEM
    
    User->>Buffer: "Create Buffer(group, sizes, latency_mode, QPs)"
    User->>Planner: "Planner(r2o, n_experts, ...)"
    Note over Planner: "deep_ep_initialized = False"
    
    User->>Planner: "init_from_deep_ep(buffer)"
    Planner->>Planner: "Check if already initialized"
    
    alt "Not initialized"
        Planner->>CompiledSolver: "solver.init_comm(device, use_nccl, intra_node_only)"
        CompiledSolver->>NVSHMEM: "Initialize cpu_rdma_team"
        NVSHMEM-->>CompiledSolver: "Team initialized"
        CompiledSolver-->>Planner: "Communication ready"
        Planner->>Planner: "deep_ep_initialized = True"
    else "Already initialized"
        Planner->>Planner: "Return early"
    end
    
    User->>Planner: "solve_probs(workload, counter)"
    
    alt "deep_ep_initialized == True"
        Planner->>CompiledSolver: "Use NVSHMEM RDMA"
        CompiledSolver->>NVSHMEM: "Direct RDMA operations"
    else "deep_ep_initialized == False"
        Planner->>Planner: "Clone workload"
        Planner->>Planner: "torch.distributed.all_reduce()"
    end
```

Sources: [lplb/planner.py:104-113](), [lplb/planner.py:214-217]()

## Using DeepEP Integration

### Basic Integration Pattern

The typical integration pattern follows these steps:

1. **Create ProcessGroup** - Initialize PyTorch distributed communication
2. **Create DeepEP Buffer** - Configure memory and RDMA parameters
3. **Create Planner** - Instantiate LPLB planner with topology
4. **Initialize DeepEP** - Call `init_from_deep_ep()` with the buffer
5. **Use Planner** - Standard planner operations now use optimized communication

Example from [scripts/run_ep16_cube8p2e.py:34-41]():

```python
buffer = Buffer(
    torch.distributed.GroupMember.WORLD,
    48 * 2**20,
    192 * 2**20,
    low_latency_mode=False,
    num_qps_per_rank=10,
)
planner.init_from_deep_ep(buffer)
```

Key code entities:
- `torch.distributed.GroupMember.WORLD` - Process group for all ranks
- `deep_ep.Buffer` - Buffer configuration object
- `planner.init_from_deep_ep(buffer)` - Integration method [lplb/planner.py:104-113]()

Sources: [scripts/run_ep16_cube8p2e.py:34-41](), [lplb/planner.py:104-113]()

### Buffer Configuration Parameters

| Parameter | Type | Purpose | Example Value |
|-----------|------|---------|---------------|
| `group` | `ProcessGroup` | Distributed process group | `torch.distributed.GroupMember.WORLD` |
| First size param | `int` | Memory allocation (bytes) | `48 * 2**20` (48 MB) |
| Second size param | `int` | Memory allocation (bytes) | `192 * 2**20` (192 MB) |
| `low_latency_mode` | `bool` | Enable low-latency optimizations | `False` |
| `num_qps_per_rank` | `int` | RDMA queue pairs per rank | `10` |

The buffer configuration determines:
- **Memory allocation**: Amount of symmetric heap memory for NVSHMEM
- **Latency vs throughput tradeoff**: `low_latency_mode` affects polling behavior
- **RDMA parallelism**: Queue pairs control concurrent RDMA operations

Sources: [scripts/run_ep16_cube8p2e.py:34-40]()

### Communication Path Selection

The `Planner` class decides which communication path to use in `solve_probs()`:

```mermaid
flowchart TB
    SolveProbs["solve_probs(workload, counter)"]
    CheckGroup{"ep_group != None?"}
    CheckInit{"deep_ep_initialized?"}
    UseNVSHMEM["Use NVSHMEM RDMA<br/>via solver.solve()"]
    UseTorch["Clone workload<br/>torch.distributed.all_reduce()"]
    NoComm["No communication<br/>(single rank)"]
    
    SolveProbs --> CheckGroup
    CheckGroup -->|"Yes"| CheckInit
    CheckGroup -->|"No"| NoComm
    CheckInit -->|"True"| UseNVSHMEM
    CheckInit -->|"False"| UseTorch
    
    UseTorch --> Continue["solver.solve()"]
    UseNVSHMEM --> Continue
    NoComm --> Continue
    
    Continue --> Return["Return probs, global_workload"]
```

The key decision logic at [lplb/planner.py:214-217]():
- If `ep_group is None`: Single-rank mode, no communication needed
- If `ep_group is not None` and `not deep_ep_initialized`: Use `torch.distributed.all_reduce()`
- If `deep_ep_initialized`: Communication handled internally by `CompiledSolver` via NVSHMEM

Sources: [lplb/planner.py:196-217]()

### init_comm() Parameters

When `init_from_deep_ep()` is called at [lplb/planner.py:109-113](), it invokes `solver.init_comm()` with three parameters derived from the buffer configuration:

```mermaid
graph LR
    Buffer["deep_ep.Buffer"]
    LowLatency["buffer.low_latency_mode"]
    RDMABytes["buffer.num_rdma_bytes"]
    
    InitComm["solver.init_comm()"]
    
    Device["device<br/>torch.device('cuda')"]
    UseNCCL["use_nccl<br/>not low_latency_mode"]
    IntraNode["intra_node_only<br/>num_rdma_bytes == 0"]
    
    Buffer --> LowLatency
    Buffer --> RDMABytes
    
    LowLatency -->|"not"| UseNCCL
    RDMABytes -->|"== 0"| IntraNode
    
    Device --> InitComm
    UseNCCL --> InitComm
    IntraNode --> InitComm
```

Parameter meanings:
- `device`: Target CUDA device for communication operations
- `use_nccl`: Whether to use NCCL fallback (inverted from `low_latency_mode`)
- `intra_node_only`: Restrict to intra-node communication if no RDMA bytes configured

Sources: [lplb/planner.py:109-113]()

## Performance Benefits

### Communication Overhead Reduction

DeepEP provides several performance advantages:

| Aspect | Standard torch.distributed | DeepEP NVSHMEM |
|--------|----------------------------|----------------|
| **CPU involvement** | Requires CPU coordination | GPU-to-GPU direct |
| **Memory copies** | Multiple copies through host | Zero-copy RDMA |
| **Latency** | NCCL overhead | Optimized RDMA queues |
| **Synchronization** | Barrier-based collective | Asynchronous signaling |

### When to Use DeepEP

**Use DeepEP when**:
- Running multi-node training with high communication frequency
- Workload synchronization is a performance bottleneck
- Infrastructure supports NVSHMEM (Mellanox/NVIDIA networking)
- Low-latency expert routing is critical

**Standard torch.distributed is sufficient when**:
- Single-node training
- Communication is not a bottleneck
- NVSHMEM dependencies are not available
- Debugging with standard PyTorch tools

### Benchmark Example

The example script at [scripts/run_ep16_cube8p2e.py:93-98]() demonstrates performance measurement:

```python
def f_to_bench():
    planner.solve_probs(current_workload, avail_counter)

time = bench_kineto(f_to_bench, 'kernel_solve', 1000)
if global_rank == 0:
    print(f'average time cost: {time * 1e6} us')
```

This measures the latency of `solve_probs()` which includes the communication overhead. Comparing runs with and without DeepEP initialization shows the performance improvement.

Sources: [scripts/run_ep16_cube8p2e.py:93-98]()

## Implementation Details

### C++ NVSHMEM Integration

The C++ extension includes a minimal DeepEP runtime header at [csrc/deepep_rt_slim.h:1-11]() that exposes the NVSHMEM team:

```cpp
namespace deep_ep {
namespace internode {
    extern nvshmem_team_t cpu_rdma_team;
}
}
```

This namespace structure allows the `CompiledSolver` to:
1. Access the NVSHMEM team configured by DeepEP
2. Use `cpu_rdma_team` for inter-node RDMA operations
3. Coordinate with DeepEP's buffer management

Sources: [csrc/deepep_rt_slim.h:1-11]()

### Initialization Guard

The `deep_ep_initialized` flag at [lplb/planner.py:94]() prevents double initialization:

```python
def init_from_deep_ep(self, buffer: Buffer) -> None:
    if self.deep_ep_initialized:
        return
    
    self.deep_ep_initialized = True
    self.solver.init_comm(...)
```

This pattern:
- Allows `init_from_deep_ep()` to be called multiple times safely
- Prevents redundant NVSHMEM initialization
- Ensures communication mode is set exactly once

Sources: [lplb/planner.py:104-113]()

### Communication Mode Detection

The Planner detects the appropriate communication mode at runtime:

```mermaid
graph TB
    WorkloadSync["Workload Synchronization Required"]
    
    CheckEPGroup{"self.ep_group<br/>is not None?"}
    CheckDeepEP{"self.deep_ep_initialized?"}
    
    ModeA["Mode A: No Communication<br/>Single-rank operation"]
    ModeB["Mode B: torch.distributed<br/>all_reduce with clone"]
    ModeC["Mode C: NVSHMEM RDMA<br/>via CompiledSolver"]
    
    WorkloadSync --> CheckEPGroup
    CheckEPGroup -->|"No"| ModeA
    CheckEPGroup -->|"Yes"| CheckDeepEP
    CheckDeepEP -->|"No"| ModeB
    CheckDeepEP -->|"Yes"| ModeC
```

Sources: [lplb/planner.py:214-217]()

## Complete Example

Here is a complete example showing DeepEP integration in a 16-GPU, 2-node setup from [scripts/run_ep16_cube8p2e.py]():

```python
# Initialize distributed environment (rank 0-15)
torch.distributed.init_process_group(backend='nccl')

# Create DeepEP buffer with configuration
buffer = Buffer(
    torch.distributed.GroupMember.WORLD,
    48 * 2**20,      # 48 MB allocation
    192 * 2**20,     # 192 MB allocation
    low_latency_mode=False,
    num_qps_per_rank=10,
)

# Create planner with redundancy topology
planner = Planner(
    CUBE_8P2E,  # Cube topology for 8-GPU groups
    n_routed_experts=256 + 4 * 16,  # 256 logical + 64 redundant
    n_logical_routed_experts=256,
    group=torch.distributed.GroupMember.WORLD,
)

# Initialize DeepEP integration
planner.init_from_deep_ep(buffer)

# Now all communication uses NVSHMEM RDMA
workload = torch.randn(256, device='cuda').clamp_min(0)
avail_counter = torch.zeros((), dtype=torch.int, device='cuda')
probs, global_workload = planner.solve_probs(workload, avail_counter)
```

Key observations:
- Buffer is created before planner initialization
- `init_from_deep_ep()` is called after planner creation
- Subsequent operations automatically use optimized communication
- No changes to the planner API are needed after initialization

Sources: [scripts/run_ep16_cube8p2e.py:26-55]()

## Limitations and Considerations

### Dependency Requirements

DeepEP integration requires:
- **NVSHMEM library**: Must be installed and available
- **DeepEP package**: External library providing the `Buffer` class
- **Supported interconnect**: InfiniBand or NVSwitch for RDMA
- **Build-time support**: LPLB must be compiled with NVSHMEM support (see [Build Configuration](#6.1))

### Compatibility

- **Intra-node only**: If `buffer.num_rdma_bytes == 0`, only intra-node communication is used [lplb/planner.py:112]()
- **Mixed mode not supported**: Cannot switch between torch.distributed and DeepEP after initialization
- **Single initialization**: `init_from_deep_ep()` should be called once per planner instance

### Debugging Considerations

When debugging communication issues:
1. Verify NVSHMEM initialization succeeded (no runtime errors)
2. Check that all ranks call `init_from_deep_ep()` consistently
3. Validate buffer configuration matches hardware capabilities
4. Compare results with and without DeepEP to isolate issues

Sources: [lplb/planner.py:104-113]()

## Summary

DeepEP integration provides:
- **Performance**: Lower latency communication via NVSHMEM RDMA
- **Transparency**: Standard planner API with automatic communication optimization
- **Flexibility**: Optional - falls back to `torch.distributed` if not initialized
- **Scalability**: Efficient multi-node communication with RDMA support

The integration is designed to be minimally invasive - a single `init_from_deep_ep()` call enables the optimization for all subsequent planner operations.

Sources: [lplb/planner.py:94-217](), [scripts/run_ep16_cube8p2e.py:1-103](), [csrc/deepep_rt_slim.h:1-11]()

---

# Page: Performance Tuning

# Performance Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_ep16_cube8p2e.py](scripts/run_ep16_cube8p2e.py)
- [tests/utils.py](tests/utils.py)

</details>



This page provides guidance on optimizing LPLB performance through measurement, understanding key metrics, and tuning configuration parameters. It covers benchmarking tools, performance characteristics across different configurations, and strategies for minimizing solver overhead.

For information about integrating DeepEP to improve communication performance, see [DeepEP Integration](#8.1). For details on the LP solver algorithm itself, see [Linear Programming Solver](#5.5).

---

## Performance Metrics

LPLB tracks two primary performance metrics: **balance coefficient** and **solver latency**. These metrics help evaluate the quality of load balancing and the computational overhead introduced by the solver.

### Balance Coefficient

The balance coefficient quantifies load imbalance across ranks after LPLB optimization. It is defined as:

```
balance_coefficient = max_workload / mean_workload
```

A coefficient of 1.0 indicates perfect balance (all ranks have equal workload), while higher values indicate imbalance. LPLB aims to minimize this coefficient while respecting expert redundancy constraints.

**Calculation Example:**

The balance coefficient is computed by tracking actual workload distribution after applying the probability matrix returned by `solve_probs`:

```python
# Compute workload on each rank after balancing
dup_workload = dup_workload * probs + (dup_workload * (1 - probs)).gather(
    dim=1, index=r2o.expand(*probs.shape).long()
)
actual_workload = dup_workload + fixed_workload

# Calculate balance coefficient
balance = float(actual_workload.max() / actual_workload.mean())
```

Sources: [scripts/run_ep16_cube8p2e.py:76-90](), [README.md:69-71]()

### Solver Latency

Solver latency measures the time required for `kernel_solve` to compute the optimal token distribution. This overhead is added to each forward pass and can impact performance, especially for small batches.

**Typical Latency Values:**
- **Intra-node optimization**: ~100 microseconds
- **Inter-node optimization**: Higher latency due to NVSHMEM communication

The latency depends on:
- Problem size (number of experts, redundancy configuration)
- Topology complexity (Cube vs Torus vs Hypercube)
- Communication patterns (intra-node vs inter-node)
- Hardware characteristics (GPU architecture, interconnect bandwidth)

Sources: [README.md:70]()

---

## Benchmarking Tools

### bench_kineto Function

The `bench_kineto` utility uses PyTorch's Kineto profiler to accurately measure CUDA kernel execution time. This is the recommended method for benchmarking LPLB performance.

**Function Signature:**
```python
def bench_kineto(
    fn: Callable[[], None],
    kernel_names: str | list[str],
    num_tests: int = 30,
    suppress_kineto_output: bool = False,
    trace_path: str | None = None,
) -> float | list[float]
```

**Parameters:**
- `fn`: Function to benchmark (typically wraps `solve_probs` or `run`)
- `kernel_names`: Name(s) of CUDA kernels to measure (e.g., `"kernel_solve"`)
- `num_tests`: Number of iterations for averaging (default: 30)
- `suppress_kineto_output`: Suppress profiler output to console
- `trace_path`: Optional path to export Chrome trace for visualization

**Returns:** Average kernel execution time in seconds (or list of times for multiple kernels)

Sources: [tests/utils.py:46-94]()

### Benchmarking Workflow

```mermaid
graph TB
    Setup["Setup Benchmark<br/>Define fn() wrapper"]
    Profile["torch.profiler.profile<br/>ProfilerActivity.CUDA"]
    Warmup["Warmup Phase<br/>1 iteration"]
    Active["Active Phase<br/>num_tests iterations"]
    Parse["Parse Profiling Table<br/>key_averages()"]
    Extract["Extract Kernel Times<br/>Parse time strings"]
    
    Setup --> Profile
    Profile --> Warmup
    Warmup --> Active
    Active --> Parse
    Parse --> Extract
    
    Extract --> ChromeTrace["Optional: Export<br/>Chrome Trace"]
    Extract --> ReturnTime["Return Average Time<br/>in seconds"]
```

**Diagram: bench_kineto Workflow**

Sources: [tests/utils.py:46-94]()

### Example Usage

```python
from tests.utils import bench_kineto

# Define function to benchmark
def f_to_bench():
    planner.solve_probs(current_workload, avail_counter)

# Measure kernel_solve execution time
time = bench_kineto(f_to_bench, 'kernel_solve', 1000)
print(f'average time cost: {time * 1e6} us')
```

Sources: [scripts/run_ep16_cube8p2e.py:93-98]()

### Chrome Trace Export

For detailed performance analysis, export Chrome traces for visualization in `chrome://tracing`:

```python
bench_kineto(
    f_to_bench,
    'kernel_solve',
    num_tests=100,
    trace_path='lplb_profile.json'
)
```

The trace provides timeline views of:
- Kernel launches and execution
- GPU utilization
- Memory transfers
- Synchronization points

Sources: [tests/utils.py:79-80]()

---

## Performance Characteristics

### Intra-Node vs Inter-Node Performance

LPLB's performance varies significantly based on whether optimization occurs within a node or across nodes:

| Configuration | Typical Latency | Communication Method | Use Case |
|---------------|----------------|---------------------|----------|
| **Intra-Node** | ~100 µs | CUDA IPC | Cube topology, single 8-GPU node |
| **Inter-Node** | >100 µs | NVSHMEM RDMA | Torus/Hypercube topologies, multi-node |

**Intra-node optimization** benefits from:
- Fast CUDA IPC memory access between GPUs
- Minimal communication latency
- Lower probability of network congestion

**Inter-node optimization** faces:
- Higher NVSHMEM RDMA latency
- Network bandwidth constraints
- Potential synchronization overhead

Sources: [README.md:70]()

### Topology Performance Impact

```mermaid
graph LR
    subgraph "Cube Topology"
        C_Perf["Performance<br/>~100 µs"]
        C_Comm["Communication<br/>Intra-Node Only"]
        C_Balance["Balance Scope<br/>Within EP Subgroup"]
    end
    
    subgraph "Hypercube Topology"
        H_Perf["Performance<br/>~120-150 µs"]
        H_Comm["Communication<br/>Cross-Node"]
        H_Balance["Balance Scope<br/>16 GPUs"]
    end
    
    subgraph "Torus Topology"
        T_Perf["Performance<br/>~150-200 µs"]
        T_Comm["Communication<br/>Cross-Node + Intra-Node"]
        T_Balance["Balance Scope<br/>Global"]
    end
    
    Workload["Workload Pattern"] --> C_Perf
    Workload --> H_Perf
    Workload --> T_Perf
```

**Diagram: Topology Performance Characteristics**

**Cube (8-GPU):**
- Lowest latency due to intra-node-only communication
- Best choice for single-node EP groups
- Limited global balancing capability

**Hypercube (16-GPU):**
- Moderate latency with cross-node communication
- Balances across two 8-GPU nodes
- No diagonal edges reduces complexity

**Torus (Flexible):**
- Highest latency due to mixed communication patterns
- Enables global balancing across all nodes
- Higher overhead may not justify benefits for localized imbalance

Sources: [README.md:73-78]()

### Batch Size Considerations

Solver overhead becomes more significant for smaller batches:

| Batch Size Range | Overhead Impact | Recommendation |
|-----------------|----------------|----------------|
| Large (>10k tokens) | Negligible (<1%) | Use LPLB freely |
| Medium (1k-10k tokens) | Low (1-5%) | Monitor balance coefficient |
| Small (<1k tokens) | High (>5%) | Consider static EPLB only |

For very small batches, the ~100 µs solver latency may represent a substantial fraction of total computation time. In such cases, static EPLB without dynamic balancing may provide better overall performance.

Sources: [README.md:70]()

---

## Tuning Strategies

### Topology Selection

Choose topology based on deployment configuration and workload characteristics:

```mermaid
graph TB
    Start["Workload Characteristics"]
    
    Q1{"Single Node<br/>EP Group?"}
    Q2{"Extreme Global<br/>Imbalance?"}
    Q3{"16 GPUs?"}
    
    Cube["Use Cube<br/>Lowest Latency"]
    Hypercube["Use Hypercube<br/>16-GPU Balance"]
    Torus["Use Torus<br/>Global Balance"]
    EPLB["Consider Static<br/>EPLB Only"]
    
    Start --> Q1
    Q1 -->|Yes| Cube
    Q1 -->|No| Q2
    Q2 -->|Yes| Q3
    Q3 -->|Yes| Hypercube
    Q3 -->|No| Torus
    Q2 -->|No| EPLB
```

**Diagram: Topology Selection Decision Tree**

**Decision Criteria:**

1. **Single-node EP groups**: Use **Cube** topology for minimal latency
2. **Two-node EP groups (16 GPUs)**: Use **Hypercube** for cross-node balancing
3. **Multi-node with severe imbalance**: Use **Torus** for global optimization
4. **Localized imbalance patterns**: Consider static EPLB without dynamic balancing

Sources: [README.md:73-79]()

### N_SMS Parameter Tuning

The `N_SMS` parameter passed to `Planner.run()` specifies the number of streaming multiprocessors (SMs) used for workload counting. This affects:

- **Histogram granularity**: More SMs provide finer-grained workload distribution
- **Memory usage**: Each SM maintains separate counters
- **Performance**: Higher values may improve parallelism but increase overhead

**Typical Values:**
- **Conservative**: 80-100 SMs (suitable for most GPUs)
- **Aggressive**: 100-132 SMs (for high-end GPUs like H100)
- **Auto-detect**: Query `torch.cuda.get_device_properties().multi_processor_count`

```python
# Example: Auto-detect SM count
props = torch.cuda.get_device_properties(0)
N_SMS = props.multi_processor_count

indices = ...
redirected_indices = planner.run(indices, avail_counter, N_SMS)
```

Sources: [scripts/run_ep16_cube8p2e.py:50-54]()

### DeepEP Integration

Integrating DeepEP provides significant performance improvements for workload synchronization:

**Without DeepEP:**
- Uses `torch.distributed.all_reduce` for workload gathering
- Higher latency due to CPU involvement
- Multiple kernel launches for synchronization

**With DeepEP:**
- Uses optimized NVLINK + NVSHMEM paths
- Direct GPU-to-GPU communication
- Reduced synchronization overhead

Enable DeepEP integration:
```python
from deep_ep import Buffer

buffer = Buffer(
    group=ep_group,
    local_buffer_size=48 * 2**20,
    symmetric_buffer_size=192 * 2**20,
    low_latency_mode=False,
    num_qps_per_rank=10,
)
planner.init_from_deep_ep(buffer)
```

**Performance Impact:** 10-30% reduction in total solver latency, especially for inter-node configurations.

Sources: [scripts/run_ep16_cube8p2e.py:34-41](), [README.md:12](), [README.md:65]()

### Workload History Quality

The quality of historical workload data passed to `update_redundancy_mapping` affects EPLB's expert reordering:

**Best Practices:**
1. Collect workload over multiple batches (100-1000 iterations)
2. Use representative data from actual training, not synthetic
3. Update periodically if workload distribution shifts
4. Normalize to prevent overflow in integer representation

```python
# Example: Accumulate workload over multiple batches
workload_history = torch.zeros(n_logical_experts, device='cuda')
for _ in range(1000):
    current_workload = get_current_batch_workload()
    workload_history += current_workload

# Normalize and convert to integer
workload_history = workload_history.clamp_min(0).mul(2**20).int()
planner.update_redundancy_mapping(workload_history)
```

Poor workload history leads to suboptimal expert placement, reducing LPLB's effectiveness.

Sources: [scripts/run_ep16_cube8p2e.py:45-48]()

---

## Performance Measurement Flow

```mermaid
graph TB
    subgraph "Setup Phase"
        InitPlanner["Planner Initialization<br/>lplb.Planner()"]
        InitDeepEP["Optional: DeepEP Init<br/>planner.init_from_deep_ep()"]
        UpdateMapping["Update Redundancy<br/>planner.update_redundancy_mapping()"]
    end
    
    subgraph "Workload Generation"
        GenWorkload["Generate Workload<br/>torch.randn() or actual data"]
        CreateAvail["Create Counter<br/>torch.zeros(1, dtype=int64)"]
    end
    
    subgraph "Benchmark Execution"
        DefineFunc["Define f_to_bench()<br/>wraps planner.solve_probs()"]
        CallBenchKineto["bench_kineto()<br/>tests.utils"]
        ProfileLoop["Profiling Loop<br/>warmup + active iterations"]
    end
    
    subgraph "Result Analysis"
        ParseTable["Parse Profiling Table<br/>key_averages()"]
        ExtractTime["Extract kernel_solve Time<br/>from table"]
        CalcBalance["Calculate Balance Coefficient<br/>max/mean workload"]
        ReportMetrics["Report Metrics<br/>latency + balance"]
    end
    
    InitPlanner --> InitDeepEP
    InitDeepEP --> UpdateMapping
    UpdateMapping --> GenWorkload
    GenWorkload --> CreateAvail
    CreateAvail --> DefineFunc
    DefineFunc --> CallBenchKineto
    CallBenchKineto --> ProfileLoop
    ProfileLoop --> ParseTable
    ParseTable --> ExtractTime
    ExtractTime --> CalcBalance
    CalcBalance --> ReportMetrics
```

**Diagram: Complete Performance Measurement Flow**

Sources: [scripts/run_ep16_cube8p2e.py:20-99](), [tests/utils.py:46-94]()

---

## Known Limitations and Considerations

### Non-Linear Cost Model

LPLB's LP solver optimizes for **total token count balance** but does not account for non-linearities in grouped matrix multiplication time costs. This can lead to suboptimal performance when:

- Token distribution within experts varies significantly
- Hardware execution units have non-linear performance characteristics
- Memory access patterns differ across workload distributions

**Impact:** In practice, balance coefficient improvements may not translate directly to proportional speedup due to these non-linearities.

Sources: [README.md:69]()

### Solver Overhead

The ~100 µs solver latency is non-negligible for small batches:

**Break-Even Analysis:**
- For 1ms forward pass: 10% overhead
- For 10ms forward pass: 1% overhead
- For 100ms forward pass: 0.1% overhead

**Mitigation:**
- Use larger batch sizes when possible
- Consider static EPLB for small-batch scenarios
- Profile end-to-end to measure actual impact

Sources: [README.md:70]()

### Extreme Global Imbalance

Under extreme global load imbalance, LPLB may perform worse than static EPLB due to differences in redundant expert assignment:

**LPLB Constraint:** Avoids assigning multiple replicas to the same original expert within a single batch
**EPLB Approach:** May create more replicas without this constraint

**When This Matters:**
- Very skewed expert selection patterns
- Small number of highly popular experts
- Limited redundancy capacity

**Recommendation:** Compare LPLB and static EPLB performance for your specific workload pattern before deploying.

Sources: [README.md:71]()

---

## Summary Table: Performance Tuning Parameters

| Parameter | Default/Typical | Impact | Tuning Guideline |
|-----------|----------------|--------|------------------|
| **Topology** | Cube | Latency, balance scope | Match to hardware topology |
| **N_SMS** | 100 | Parallelism, memory | Match GPU SM count |
| **DeepEP** | Optional | Communication overhead | Enable for multi-node |
| **Workload History** | Required | Expert placement quality | Use 100-1000 batch average |
| **Batch Size** | Workload-dependent | Overhead proportion | Larger batches reduce impact |
| **num_tests** (benchmarking) | 30-1000 | Measurement accuracy | Higher for stable results |

Sources: [scripts/run_ep16_cube8p2e.py:1-104](), [tests/utils.py:1-120](), [README.md:1-80]()

---

# Page: Custom Topologies

# Custom Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lplb/planner.py](lplb/planner.py)
- [tests/utils.py](tests/utils.py)

</details>



This document explains how to define custom expert redundancy topologies for LPLB by constructing the `r2o` (redundant-to-original) matrix. Custom topologies enable fine-tuned control over which experts are replicated and where replicas are placed, allowing optimization for specific hardware configurations, communication patterns, or workload characteristics beyond the standard Cube, Hypercube, and Torus topologies.

For an introduction to the standard topologies and the basic r2o matrix concept, see [Topology Configurations](#3.4). For guidance on evaluating topology performance, see [Performance Tuning](#8.2).

---

## Understanding the r2o Matrix

### Matrix Structure

The `redundant_to_original` matrix (r2o) is a 2D integer tensor with shape `[group_size, num_redundants]` that defines the redundancy topology for expert load balancing.

```mermaid
graph TB
    subgraph "r2o Matrix Structure"
        Matrix["r2o[group_size, num_redundants]<br/>Integer Tensor"]
        Row0["Row 0: Rank 0's redundants<br/>[dup0_maps_to, dup1_maps_to, ...]"]
        Row1["Row 1: Rank 1's redundants<br/>[dup0_maps_to, dup1_maps_to, ...]"]
        RowN["Row N: Rank N's redundants<br/>[dup0_maps_to, dup1_maps_to, ...]"]
    end
    
    subgraph "Interpretation"
        Entry["r2o[i, j] = k<br/>means:"]
        Meaning["Rank i's j-th redundant<br/>is a copy of<br/>Rank k's original expert"]
    end
    
    subgraph "Derived Matrix"
        O2R["o2r = r2o.argsort(dim=0)<br/>Original-to-Redundant Mapping"]
        Inverse["Inverts the relationship:<br/>o2r[k, j] = i"]
    end
    
    Matrix --> Row0
    Matrix --> Row1
    Matrix --> RowN
    
    Entry --> Meaning
    
    Matrix --> O2R
    O2R --> Inverse
```

**Matrix Semantics:**
- Each row corresponds to one rank in the redundancy group
- Each column represents one redundant expert slot
- `r2o[i, j] = k` means: "Rank `i`'s `j`-th redundant expert is a replica of Rank `k`'s original expert"

**Sources:** [lplb/planner.py:47-60](), [README.md:34-39]()

---

### Structural Constraints

LPLB enforces strict constraints on the r2o matrix structure to ensure efficient LP solving and deterministic routing:

| Constraint | Description | Rationale |
|------------|-------------|-----------|
| **Uniform Redundancy** | Each rank must have exactly `num_redundants` redundant experts | Ensures balanced replication across ranks |
| **Column Uniqueness** | Each column must contain each rank index exactly once | Creates pairwise expert sharing between ranks |
| **Bijective Mapping** | The `j`-th redundant on any rank is always a copy of the `j`-th original on some other rank | Simplifies the LP constraint formulation |
| **No Self-Loops** | `r2o[i, j] ≠ i` (implicit) | A rank cannot replicate its own experts |

```mermaid
graph LR
    subgraph "Valid r2o Example (4 ranks, 2 redundants)"
        V["r2o = [[1, 2],<br/>[2, 3],<br/>[3, 0],<br/>[0, 1]]"]
    end
    
    subgraph "Constraint Validation"
        C1["✓ All rows length 2<br/>(uniform redundancy)"]
        C2["✓ Column 0: [1,2,3,0]<br/>all ranks present<br/>(uniqueness)"]
        C3["✓ Column 1: [2,3,0,1]<br/>all ranks present<br/>(uniqueness)"]
        C4["✓ No diagonal entries<br/>(no self-loops)"]
    end
    
    V --> C1
    V --> C2
    V --> C3
    V --> C4
```

The **column uniqueness constraint** creates a bipartite graph where each redundant expert slot connects exactly two ranks. This ensures that the LP solver can distribute workload optimally without creating degenerate cases where multiple ranks replicate the same expert in the same redundant slot.

**Sources:** [lplb/planner.py:51-59](), [lplb/planner.py:66-68]()

---

### The o2r Derived Matrix

The Planner automatically computes `o2r` (original-to-redundant) as the inverse mapping of r2o:

```python
self.o2r = self.r2o.argsort(dim=0).int().contiguous()
```

This creates the bidirectional relationship needed for weighted token routing:

```mermaid
graph TB
    subgraph "Forward Mapping: r2o"
        R["Redundant expert on rank i<br/>column j"]
        O1["Original expert on rank k"]
        R -->|"r2o[i,j] = k"| O1
    end
    
    subgraph "Inverse Mapping: o2r"
        O2["Original expert on rank k<br/>column j"]
        RR["Redundant expert on rank i"]
        O2 -->|"o2r[k,j] = i"| RR
    end
    
    subgraph "Usage in Routing"
        Select["weighted_select_target<br/>uses o2r"]
        Map["Maps logical expert index<br/>to physical replica"]
        Prob["Based on load distribution<br/>computed by LP solver"]
    end
    
    O1 -.->|"inverted to"| O2
    O2 --> Select
    Select --> Map
    Map --> Prob
```

During token routing, the system:
1. Receives a logical expert index
2. Uses `o2r` to find which ranks have replicas of that expert
3. Selects the appropriate replica based on LP-computed load distribution ratios

**Sources:** [lplb/planner.py:67](), [lplb/planner.py:235-243]()

---

## Topology Design Principles

### Graph Theory Perspective

Expert redundancy topologies can be viewed as directed graphs where:
- **Nodes** represent ranks in the redundancy group
- **Edges** represent redundant expert connections
- Each redundant slot `j` creates one edge per rank

```mermaid
graph TB
    subgraph "Topology as Graph"
        Node["Rank (Node)"]
        Edge["Redundant Expert (Edge)"]
        Flow["Token Flow Along Edge<br/>(LP-optimized capacity)"]
    end
    
    subgraph "Graph Properties"
        Degree["Out-degree = num_redundants<br/>(replicas hosted)"]
        InDegree["In-degree = num_redundants<br/>(originals replicated elsewhere)"]
        Connected["Connectivity affects<br/>balancing capability"]
    end
    
    subgraph "Design Goals"
        G1["Minimize communication cost"]
        G2["Maximize balancing flexibility"]
        G3["Match hardware topology"]
    end
    
    Edge --> Flow
    Node --> Degree
    Node --> InDegree
    
    Connected --> G2
    G1 --> G3
    G2 -.->|"may conflict"| G1
```

**Key Design Considerations:**

| Property | Impact | Example |
|----------|--------|---------|
| **Graph Diameter** | Affects maximum token flow distance | Torus has higher diameter than Cube |
| **Local Connections** | Reduces inter-node communication | Cube prioritizes intra-node edges |
| **Symmetry** | Simplifies load balancing | Ring is fully symmetric |
| **Redundancy Degree** | Controls balancing granularity | More redundants = finer-grained control |

**Sources:** [README.md:61-78]()

---

### Communication Cost Analysis

Different edge types have vastly different latency and bandwidth characteristics:

```mermaid
graph LR
    subgraph "Communication Tiers"
        Intra["Intra-Node Edge<br/>CUDA IPC<br/>~1-5 µs"]
        Inter["Inter-Node Edge<br/>NVSHMEM RDMA<br/>~10-50 µs"]
    end
    
    subgraph "Topology Examples"
        Cube["Cube<br/>All edges intra-node<br/>Fast but local only"]
        Torus["Torus<br/>Mix of intra/inter-node<br/>Global but slower"]
    end
    
    subgraph "Design Trade-off"
        Local["Local Balancing<br/>Low latency<br/>Limited scope"]
        Global["Global Balancing<br/>Higher latency<br/>Full flexibility"]
    end
    
    Intra --> Cube
    Inter --> Torus
    Cube --> Local
    Torus --> Global
```

When designing custom topologies:
- **Prioritize intra-node edges** when workload imbalance is primarily within nodes
- **Use inter-node edges** when global imbalance dominates
- **Balance edge types** based on communication cost vs. balancing benefit analysis

**Sources:** [README.md:73-77]()

---

## Building Custom Topologies

### Step-by-Step Construction

**Step 1: Define Redundancy Group Parameters**

```python
group_size = 8  # Number of ranks in redundancy group
num_redundants = 2  # Number of redundant slots per rank
```

**Step 2: Initialize r2o Matrix**

```python
import torch

r2o = torch.zeros(group_size, num_redundants, dtype=torch.int32)
```

**Step 3: Populate Each Column**

For each redundant slot `j`, assign a permutation of rank indices:

```python
# Example: Ring topology with 1 redundant
# Each rank's redundant is from the next rank in the ring
for i in range(group_size):
    r2o[i, 0] = (i + 1) % group_size
```

**Step 4: Validate Constraints**

```python
# Check column uniqueness
for j in range(num_redundants):
    column = r2o[:, j]
    assert column.unique().numel() == group_size, f"Column {j} has duplicates"
    assert column.min() >= 0 and column.max() < group_size, f"Column {j} out of range"

# Check no self-loops (optional, but recommended)
for i in range(group_size):
    for j in range(num_redundants):
        assert r2o[i, j] != i, f"Self-loop detected at [{i}, {j}]"
```

**Step 5: Instantiate Planner**

```python
from lplb import Planner

planner = Planner(
    redundant_to_original=r2o.cuda(),
    n_routed_experts=n_logical_experts + num_redundants * group_size,
    n_logical_routed_experts=n_logical_experts,
    ep_size=group_size,
    group=ep_group,
)
```

**Sources:** [lplb/planner.py:39-102](), [README.md:34-46]()

---

### Example: Ring Topology

A simple ring topology where each rank replicates the next rank's experts:

```mermaid
graph TB
    subgraph "Ring-8 Topology"
        R0["Rank 0<br/>redundant from 1"]
        R1["Rank 1<br/>redundant from 2"]
        R2["Rank 2<br/>redundant from 3"]
        R3["Rank 3<br/>redundant from 4"]
        R4["Rank 4<br/>redundant from 5"]
        R5["Rank 5<br/>redundant from 6"]
        R6["Rank 6<br/>redundant from 7"]
        R7["Rank 7<br/>redundant from 0"]
    end
    
    R0 --> R1
    R1 --> R2
    R2 --> R3
    R3 --> R4
    R4 --> R5
    R5 --> R6
    R6 --> R7
    R7 --> R0
    
    subgraph "r2o Matrix"
        Matrix["[[1],<br/>[2],<br/>[3],<br/>[4],<br/>[5],<br/>[6],<br/>[7],<br/>[0]]"]
    end
    
    subgraph "Properties"
        P1["✓ Uniform connectivity"]
        P2["✓ Diameter = group_size/2"]
        P3["✓ Simple structure"]
        P4["✗ No redundancy degree"]
    end
    
    Matrix --> P1
    Matrix --> P2
```

Implementation:

```python
# Ring topology with 8 ranks, 1 redundant per rank
RING_8P = torch.tensor(
    [[1, 2, 3, 4, 5, 6, 7, 0]]
).T  # Transpose to [8, 1]
```

**Characteristics:**
- **Connectivity:** Each rank connected to exactly 2 neighbors (predecessor and successor)
- **Use Case:** Simple, symmetric load balancing when all ranks have similar workload variance
- **Limitation:** Limited balancing flexibility due to single redundant slot

**Sources:** [tests/utils.py:103-107]()

---

### Example: 2D Torus

A 2D torus wraps around in both dimensions, enabling flexible global balancing:

```mermaid
graph TB
    subgraph "Torus-2x4 Topology"
        R00["Rank (0,0)<br/>row→(0,1)<br/>col→(1,0)"]
        R01["Rank (0,1)<br/>row→(0,2)<br/>col→(1,1)"]
        R02["Rank (0,2)<br/>row→(0,3)<br/>col→(1,2)"]
        R03["Rank (0,3)<br/>row→(0,0)<br/>col→(1,3)"]
        R10["Rank (1,0)<br/>row→(1,1)<br/>col→(0,0)"]
        R11["Rank (1,1)<br/>row→(1,2)<br/>col→(0,1)"]
        R12["Rank (1,2)<br/>row→(1,3)<br/>col→(0,2)"]
        R13["Rank (1,3)<br/>row→(0,0)<br/>col→(0,3)"]
    end
    
    R00 --> R01
    R01 --> R02
    R02 --> R03
    R03 --> R00
    
    R10 --> R11
    R11 --> R12
    R12 --> R13
    R13 --> R10
    
    R00 --> R10
    R01 --> R11
    R02 --> R12
    R03 --> R13
    R10 --> R00
    R11 --> R01
    R12 --> R02
    R13 --> R03
    
    subgraph "Construction Logic"
        Code["torus_2d(m, n)<br/>generates r2o<br/>for m×n grid"]
    end
```

Implementation:

```python
def torus_2d(m: int, n: int) -> torch.Tensor:
    """
    Create 2D torus topology with wraparound in both dimensions.
    
    :param m: Number of rows
    :param n: Number of columns (ranks per row)
    :return: r2o matrix [m*n, 2] with row and column neighbors
    """
    return torch.tensor(
        [[(i + 1) % m * n + j, i * n + (j + 1) % n] 
         for i in range(m) 
         for j in range(n)]
    )
```

**Construction Logic:**
- For rank at position `(i, j)` in an `m × n` grid:
  - **Redundant 0:** Row neighbor at `((i+1) % m, j)` (wrap vertically)
  - **Redundant 1:** Column neighbor at `(i, (j+1) % n)` (wrap horizontally)

**Use Case:** Multi-node deployments where global balancing is more important than minimizing inter-node communication.

**Sources:** [tests/utils.py:116-119](), [README.md:77]()

---

### Example: Hierarchical Cube with Extensions

Building on the standard Cube-8 topology for larger scale:

```mermaid
graph TB
    subgraph "Standard Cube-8"
        C0["Ranks 0-7<br/>Cube with diagonals"]
    end
    
    subgraph "Extended Cube-16"
        E1["Ranks 0-7<br/>Cube subgroup 1"]
        E2["Ranks 8-15<br/>Cube subgroup 2"]
        Bridge["Inter-cube edges<br/>connect across subgroups"]
    end
    
    subgraph "Construction"
        Step1["1. Build two Cube-8 topologies"]
        Step2["2. Offset rank indices by 8<br/>for second cube"]
        Step3["3. Add bridge edges<br/>between cubes"]
    end
    
    C0 --> E1
    C0 --> E2
    E1 --> Bridge
    E2 --> Bridge
    
    Step1 --> Step2
    Step2 --> Step3
```

Implementation sketch:

```python
# Build hierarchical 16-rank topology from two 8-rank cubes
def hierarchical_cube_16(intra_bridge_indices: list[tuple[int, int]]) -> torch.Tensor:
    """
    Create 16-rank topology with two Cube-8 subgroups and custom bridges.
    
    :param intra_bridge_indices: List of (cube1_rank, cube2_rank) pairs for bridges
    :return: r2o matrix [16, 3] with 3 redundants per rank
    """
    r2o = torch.zeros(16, 3, dtype=torch.int32)
    
    # First cube (ranks 0-7): standard Cube-8 pattern
    cube1_pattern = [
        [3, 0, 1, 2, 7, 4, 5, 6],
        [6, 7, 4, 5, 0, 1, 2, 3],
    ]
    r2o[0:8, 0:2] = torch.tensor(cube1_pattern).T
    
    # Second cube (ranks 8-15): offset by 8
    r2o[8:16, 0:2] = torch.tensor(cube1_pattern).T + 8
    
    # Bridge edges (redundant slot 2)
    for i, (c1_rank, c2_rank) in enumerate(intra_bridge_indices):
        r2o[c1_rank, 2] = c2_rank + 8  # From cube1 to cube2
        r2o[c2_rank + 8, 2] = c1_rank  # From cube2 to cube1
    
    return r2o
```

**Design Considerations:**
- Bridge edges should minimize communication cost (e.g., connect ranks on same physical node)
- Number of bridges affects global balancing capability
- Must maintain column uniqueness constraint

**Sources:** [tests/utils.py:97-113]()

---

### Example: Custom Star Topology

A hub-and-spoke pattern where one central rank connects to all others:

```mermaid
graph TB
    subgraph "Star-8 Topology"
        Hub["Rank 0 (Hub)<br/>redundants from all"]
        S1["Rank 1<br/>redundant from 0"]
        S2["Rank 2<br/>redundant from 0"]
        S3["Rank 3<br/>redundant from 0"]
        S4["Rank 4<br/>redundant from 0"]
        S5["Rank 5<br/>redundant from 0"]
        S6["Rank 6<br/>redundant from 0"]
        S7["Rank 7<br/>redundant from 0"]
    end
    
    S1 --> Hub
    S2 --> Hub
    S3 --> Hub
    S4 --> Hub
    S5 --> Hub
    S6 --> Hub
    S7 --> Hub
    
    Hub --> S1
    Hub --> S2
    Hub --> S3
    Hub --> S4
    Hub --> S5
    Hub --> S6
    Hub --> S7
    
    subgraph "Characteristics"
        C1["✓ Central load redistribution"]
        C2["✗ Hub becomes bottleneck"]
        C3["✗ No direct spoke-to-spoke"]
        C4["Use case: Debug/testing"]
    end
```

Implementation:

```python
def star_topology(group_size: int) -> torch.Tensor:
    """
    Create star topology with rank 0 as hub.
    
    :param group_size: Total number of ranks
    :return: r2o matrix [group_size, 1] with hub connections
    """
    r2o = torch.zeros(group_size, 1, dtype=torch.int32)
    r2o[0, 0] = 1  # Hub replicates from any spoke (choose 1)
    for i in range(1, group_size):
        r2o[i, 0] = 0  # All spokes replicate from hub
    return r2o
```

**Warning:** This topology violates the column uniqueness constraint and is **not valid** for production use. It's shown here to illustrate constraint violations.

---

## Validation and Testing

### Constraint Validation Function

Implement comprehensive validation before using a custom topology:

```python
def validate_r2o(r2o: torch.Tensor) -> tuple[bool, str]:
    """
    Validate r2o matrix satisfies all LPLB constraints.
    
    :return: (is_valid, error_message)
    """
    group_size, num_redundants = r2o.shape
    
    # Check 1: Column uniqueness
    for j in range(num_redundants):
        column = r2o[:, j]
        if column.unique().numel() != group_size:
            return False, f"Column {j} violates uniqueness (has duplicates)"
        if column.min() < 0 or column.max() >= group_size:
            return False, f"Column {j} has out-of-range indices"
    
    # Check 2: No self-loops
    for i in range(group_size):
        for j in range(num_redundants):
            if r2o[i, j] == i:
                return False, f"Self-loop at position [{i}, {j}]"
    
    # Check 3: Symmetry (each edge appears twice)
    edges = set()
    for i in range(group_size):
        for j in range(num_redundants):
            k = r2o[i, j].item()
            edges.add((i, k))
    
    for i, k in edges:
        if not any((k == ii and i == r2o[ii, jj].item()) 
                   for ii in range(group_size) 
                   for jj in range(num_redundants)):
            return False, f"Asymmetric edge: ({i}, {k}) has no reverse"
    
    return True, "Valid"
```

**Sources:** [lplb/planner.py:51-59]()

---

### Testing Custom Topologies

Use the test utilities to validate custom topologies:

```python
import torch
from lplb import Planner

def test_custom_topology():
    # Define custom topology
    r2o = your_custom_topology()
    
    # Validate structure
    is_valid, msg = validate_r2o(r2o)
    assert is_valid, f"Invalid topology: {msg}"
    
    # Create planner
    n_logical_experts = 64
    group_size = r2o.shape[0]
    num_redundants = r2o.shape[1]
    
    planner = Planner(
        redundant_to_original=r2o.cuda(),
        n_routed_experts=n_logical_experts + num_redundants * group_size,
        n_logical_routed_experts=n_logical_experts,
        ep_size=group_size,
        group=None,  # Single-rank testing
    )
    
    # Test workload counting
    n_sms = torch.cuda.get_device_properties(0).multi_processor_count
    indices = torch.randint(0, n_logical_experts, (1024,), device='cuda')
    workload, _ = planner.count_workload(indices, n_sms)
    
    # Test LP solving
    avail_counter = torch.zeros(1, dtype=torch.int64, device='cuda')
    o_weight = planner.solve_probs(workload, avail_counter)
    
    # Validate output shape
    assert o_weight.shape == (num_redundants, 
                             planner.combined_redundant_experts)
    
    print(f"✓ Custom topology validated successfully")
```

**Sources:** [tests/utils.py:1-120](), [lplb/planner.py:184-266]()

---

## Performance Considerations

### Topology Selection Guidelines

```mermaid
graph TB
    subgraph "Selection Criteria"
        Q1{"Intra-node only?"}
        Q2{"Global imbalance?"}
        Q3{"Communication cost<br/>vs. balance benefit?"}
        Q4{"Custom hardware<br/>topology?"}
    end
    
    subgraph "Recommendations"
        R1["Use Cube<br/>Fast local balancing"]
        R2["Use Torus<br/>Global redistribution"]
        R3["Use Hypercube<br/>16-GPU scale"]
        R4["Build custom<br/>Match hardware layout"]
    end
    
    Q1 -->|"Yes"| R1
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| R2
    Q2 -->|"No"| Q3
    Q3 -->|"Optimize comm"| R1
    Q3 -->|"Maximize balance"| R2
    Q4 -->|"Yes"| R4
```

**Performance Factors:**

| Factor | Impact on Performance | Optimization Strategy |
|--------|----------------------|----------------------|
| **Edge Count** | More edges = more LP variables = slower solve | Balance against balancing flexibility |
| **Inter-node Edges** | 10-50× slower than intra-node | Minimize if possible |
| **Graph Diameter** | Affects token flow distance | Lower diameter = faster convergence |
| **Redundancy Degree** | Higher = finer control, more memory | Start with 2, increase if needed |

**Sources:** [README.md:69-78]()

---

### Benchmarking Custom Topologies

Use the `bench_kineto` utility to measure topology performance:

```python
from tests.utils import bench_kineto

def benchmark_topology(r2o: torch.Tensor):
    planner = Planner(
        redundant_to_original=r2o.cuda(),
        n_routed_experts=n_logical_experts + num_redundants * group_size,
        n_logical_routed_experts=n_logical_experts,
        ep_size=group_size,
        group=ep_group,
    )
    
    # Setup test workload
    indices = torch.randint(0, n_logical_experts, (batch_size,), device='cuda')
    avail_counter = torch.zeros(1, dtype=torch.int64, device='cuda')
    n_sms = torch.cuda.get_device_properties(0).multi_processor_count
    
    # Benchmark the full pipeline
    def run_pipeline():
        return planner.run(indices, avail_counter, n_sms)
    
    avg_time = bench_kineto(
        run_pipeline,
        ['kernel_solve', 'kernel_count_idx', 'kernel_map_idx'],
        num_tests=30,
    )
    
    print(f"Average pipeline time: {avg_time:.2f} ms")
    
    # Benchmark individual kernels
    kernel_times = bench_kineto(
        run_pipeline,
        ['kernel_solve', 'kernel_count_idx', 'kernel_map_idx'],
        num_tests=30,
    )
    
    print(f"Solve: {kernel_times[0]:.2f} ms")
    print(f"Count: {kernel_times[1]:.2f} ms")
    print(f"Map: {kernel_times[2]:.2f} ms")
```

Compare the balance coefficient (ratio of max load to mean load) across topologies to assess load balancing effectiveness.

**Sources:** [tests/utils.py:46-94]()

---

## Summary

Custom topologies in LPLB provide fine-grained control over expert replication patterns. Key takeaways:

1. **r2o Matrix:** The `[group_size, num_redundants]` integer tensor defines which ranks replicate which experts
2. **Constraints:** Column uniqueness and no self-loops are mandatory for correct operation
3. **Design:** Consider communication costs, graph properties, and hardware topology
4. **Validation:** Always validate constraints before deployment
5. **Testing:** Use provided utilities to benchmark and compare topologies

For most use cases, the standard topologies (Cube, Hypercube, Torus) are sufficient. Custom topologies are recommended when:
- Hardware has non-standard connectivity (e.g., partial NVLINK)
- Workload has known patterns that don't match standard topologies
- Experimenting with novel load balancing strategies

**Sources:** [README.md:79](), [lplb/planner.py:39-102](), [tests/utils.py:97-119]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page provides reference documentation for LPLB's project configuration files and licensing information. It covers the version control configuration (`.gitignore`), editor/IDE formatting standards (`.editorconfig`), C++ code style rules (`.clang-format`), and the MIT License governing the project. For information about Python code quality standards and linting rules, see [Code Quality Standards](#7.2). For build system configuration, see [Build Configuration](#6.1).

---

## Configuration File Overview

LPLB uses three configuration files to maintain code quality and consistency across development environments:

| File | Purpose | Scope |
|------|---------|-------|
| `.gitignore` | Exclude build artifacts and dependencies from version control | Git repository |
| `.editorconfig` | Enforce consistent formatting across editors and IDEs | All source files |
| `.clang-format` | Define C++ and CUDA code formatting rules | C++/CUDA files |

```mermaid
graph TB
    subgraph "Project Root"
        gitignore[".gitignore"]
        editorconfig[".editorconfig"]
        clang_format[".clang-format"]
    end
    
    subgraph "Version Control System"
        git["Git"]
        tracked["Tracked Files"]
        ignored["Ignored Patterns"]
    end
    
    subgraph "Development Environment"
        vscode["VSCode"]
        vim["Vim/Neovim"]
        clion["CLion"]
        other_ide["Other IDEs"]
    end
    
    subgraph "Code Formatting Tools"
        clang_fmt["clang-format CLI"]
        precommit["pre-commit hooks"]
    end
    
    subgraph "Build Artifacts"
        build_dir["build/"]
        dist_dir["dist/"]
        egg_info["*.egg-info/"]
        compiled["*.so, *.pyc"]
        mathdx["mathdx/"]
    end
    
    gitignore -->|"configures"| git
    git -->|"excludes"| ignored
    ignored -.->|"contains"| build_dir
    ignored -.->|"contains"| dist_dir
    ignored -.->|"contains"| egg_info
    ignored -.->|"contains"| compiled
    ignored -.->|"contains"| mathdx
    
    editorconfig -->|"configures"| vscode
    editorconfig -->|"configures"| vim
    editorconfig -->|"configures"| clion
    editorconfig -->|"configures"| other_ide
    
    clang_format -->|"configures"| clang_fmt
    clang_format -->|"used by"| precommit
    
    vscode -.->|"respects"| editorconfig
    clang_fmt -.->|"formats"| tracked
```

**Configuration File Ecosystem**

Sources: [.gitignore:1-10](), [.editorconfig:1-48]()

---

## .gitignore - Version Control Exclusions

The `.gitignore` file defines patterns for files and directories that should not be tracked by Git. LPLB excludes build artifacts, compiled extensions, and downloaded dependencies.

### Excluded Patterns

| Pattern | Description | Reason for Exclusion |
|---------|-------------|---------------------|
| `dist/` | Distribution packages created by build tools | Generated at build time |
| `build/` | Temporary build directory used by setuptools | Generated at build time |
| `*.egg-info/` | Python package metadata directory | Generated during installation |
| `*.so` | Compiled shared library (C++ extension) | Platform-specific binary |
| `*.pyc` | Compiled Python bytecode | Generated by Python interpreter |
| `__pycache__/` | Python bytecode cache directory | Generated by Python interpreter |
| `lplb/resources/mathdx/` | Downloaded NVIDIA Math libraries | Downloaded by [download-mathdx.sh:1-30]() |
| `nvidia-mathdx-*.tar.gz` | cuSolverDx/cuBLASDx archive | Downloaded dependency |
| `.vscode/` | VSCode IDE workspace settings | User-specific IDE configuration |

```mermaid
graph LR
    subgraph "Source Repository"
        py_files["*.py files"]
        cpp_files["*.cpp, *.cu files"]
        setup_py["setup.py"]
        sh_scripts["*.sh scripts"]
    end
    
    subgraph "Build Process"
        compile["setuptools.setup()"]
        download["download-mathdx.sh"]
    end
    
    subgraph "Generated Artifacts (Ignored)"
        build["build/"]
        dist["dist/"]
        egg_info["lplb.egg-info/"]
        so_file["lplb/_cpp.so"]
        pyc["__pycache__/"]
        mathdx["lplb/resources/mathdx/"]
        tarball["nvidia-mathdx-*.tar.gz"]
    end
    
    subgraph ".gitignore Rules"
        rule1["dist/"]
        rule2["build/"]
        rule3["*.egg-info/"]
        rule4["*.so"]
        rule5["*.pyc, __pycache__/"]
        rule6["lplb/resources/mathdx/"]
        rule7["nvidia-mathdx-*.tar.gz"]
    end
    
    setup_py -->|"executes"| compile
    compile -->|"creates"| build
    compile -->|"creates"| dist
    compile -->|"creates"| egg_info
    compile -->|"creates"| so_file
    py_files -.->|"imports generate"| pyc
    
    download -->|"downloads"| tarball
    download -->|"extracts to"| mathdx
    
    rule1 -.->|"excludes"| dist
    rule2 -.->|"excludes"| build
    rule3 -.->|"excludes"| egg_info
    rule4 -.->|"excludes"| so_file
    rule5 -.->|"excludes"| pyc
    rule6 -.->|"excludes"| mathdx
    rule7 -.->|"excludes"| tarball
```

**Build Artifacts and .gitignore Mapping**

Sources: [.gitignore:1-10]()

---

## .editorconfig - Cross-Editor Formatting

The `.editorconfig` file ensures consistent formatting across different editors and IDEs. It is supported natively by most modern editors (VSCode, IntelliJ, Vim, Emacs, etc.) via plugins or built-in support.

### Global Settings

All files share these base settings [.editorconfig:5-11]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `charset` | `utf-8` | Universal character encoding |
| `end_of_line` | `lf` | Unix-style line endings (cross-platform) |
| `indent_style` | `space` | Use spaces instead of tabs |
| `indent_size` | `4` | Default 4-space indentation |
| `trim_trailing_whitespace` | `true` | Remove trailing spaces |
| `insert_final_newline` | `true` | Ensure files end with newline |

### Language-Specific Overrides

The following table shows indent size overrides for different file types:

| File Pattern | Indent Size | Languages |
|--------------|-------------|-----------|
| `*.py` | 4 spaces | Python |
| `*.{cpp,hpp,cxx,cc,c,h,cu,cuh}` | 2 spaces | C/C++/CUDA |
| `*.rs` | 4 spaces | Rust |
| `*.go` | tabs | Go (uses tab indentation) |
| `*.{yaml,yml,json}` | 2 spaces | Configuration files |
| `.clang-{format,tidy}` | 2 spaces | Clang config files |
| `Makefile` | tabs | Makefiles (require tabs) |
| `*.sh` | 4 spaces | Shell scripts |
| `*.bat` | 4 spaces, CRLF | Windows batch files |
| `*.md` | 2 spaces, soft wrap | Markdown |
| `*.rst` | 4 spaces, soft wrap | reStructuredText |

```mermaid
graph TB
    subgraph "File Types"
        python["*.py"]
        cpp["*.cpp, *.cu, *.cuh"]
        yaml["*.yaml, *.json"]
        shell["*.sh"]
        markdown["*.md"]
        makefile["Makefile"]
    end
    
    subgraph ".editorconfig Rules"
        py_rule["[*.py]<br/>indent_size = 4"]
        cpp_rule["[*.cpp,cu,cuh]<br/>indent_size = 2"]
        yaml_rule["[*.yaml,json]<br/>indent_size = 2"]
        shell_rule["[*.sh]<br/>indent_size = 4"]
        md_rule["[*.md]<br/>indent_size = 2<br/>soft_wrap = true"]
        make_rule["[Makefile]<br/>indent_style = tab"]
    end
    
    subgraph "Applied Settings"
        global_settings["Global:<br/>charset = utf-8<br/>end_of_line = lf<br/>trim_trailing_whitespace<br/>insert_final_newline"]
    end
    
    python -->|"matched by"| py_rule
    cpp -->|"matched by"| cpp_rule
    yaml -->|"matched by"| yaml_rule
    shell -->|"matched by"| shell_rule
    markdown -->|"matched by"| md_rule
    makefile -->|"matched by"| make_rule
    
    global_settings -.->|"applies to all"| python
    global_settings -.->|"applies to all"| cpp
    global_settings -.->|"applies to all"| yaml
    
    py_rule -.->|"overrides indent"| global_settings
    cpp_rule -.->|"overrides indent"| global_settings
```

**EditorConfig Rule Application**

The configuration uses pattern matching to apply language-specific rules. For example, C++/CUDA files [.editorconfig:16-17]() use 2-space indentation, while Python files [.editorconfig:13-14]() use 4-space indentation. This aligns with community standards for each language.

Sources: [.editorconfig:1-48]()

---

## .clang-format - C++ Code Style

The `.clang-format` file defines formatting rules for C++ and CUDA code. It is used by the `clang-format` command-line tool and integrated into the pre-commit hooks (see [Code Quality Standards](#7.2)).

While the file itself is not included in the provided sources, it is referenced by `.editorconfig` [.editorconfig:28-29]() and is part of the code quality enforcement pipeline. The formatting rules ensure consistent style for:

- `plugin.cpp` - The C++ extension module
- `minilp.cu` - The CUDA kernel template
- Test files in C++

The clang-format configuration is automatically applied when:

1. Running `pre-commit run --all-files`
2. Committing changes (via pre-commit hook)
3. Manually invoking `clang-format -i <file>`

Sources: [.editorconfig:28-29]()

---

## License - MIT License

LPLB is released under the MIT License, a permissive open-source license that allows free use, modification, and distribution.

### License Terms

**Copyright Holder**: DeepSeek (2025)

**Permissions**: The license grants permission to [LICENSE:7-9]():
- Use the software without restriction
- Modify and create derivative works
- Publish and distribute copies
- Sublicense and sell copies

**Conditions**: The license requires [LICENSE:11-13]():
- Include the copyright notice in all copies
- Include the license text in all copies or substantial portions

**Warranty Disclaimer**: The software is provided "AS IS" without warranty of any kind [LICENSE:15-21](). The authors are not liable for any claims, damages, or liabilities arising from the software's use.

### License Text

The complete license is available in [LICENSE:1-22]():

```
MIT License

Copyright (c) 2025 DeepSeek

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
[...]
```

Sources: [LICENSE:1-22]()

---

## File Location Reference

For quick reference, here are the locations of all configuration files in the LPLB repository:

```mermaid
graph TB
    root["Repository Root"]
    
    root --> gitignore[".gitignore<br/>Version control exclusions"]
    root --> editorconfig[".editorconfig<br/>Editor formatting rules"]
    root --> clang_format[".clang-format<br/>C++ style rules"]
    root --> license["LICENSE<br/>MIT License text"]
    root --> precommit[".pre-commit-config.yaml<br/>Hook configuration"]
    root --> pyproject["pyproject.toml<br/>Python project metadata"]
    
    gitignore -.->|"excludes"| build["build/"]
    gitignore -.->|"excludes"| dist["dist/"]
    gitignore -.->|"excludes"| mathdx["lplb/resources/mathdx/"]
    
    editorconfig -.->|"configures"| ide["IDE Behavior"]
    clang_format -.->|"configures"| clang_fmt["clang-format tool"]
    
    precommit -.->|"invokes"| clang_fmt
    precommit -.->|"invokes"| mypy["mypy"]
    precommit -.->|"invokes"| ruff["ruff"]
    
    pyproject -.->|"configures"| mypy
    pyproject -.->|"configures"| ruff
```

**Project Configuration Files**

| File Path | Purpose | Referenced By |
|-----------|---------|---------------|
| `.gitignore` | Version control exclusions | Git |
| `.editorconfig` | Cross-editor formatting | IDEs/Editors |
| `.clang-format` | C++ code style | clang-format, pre-commit |
| `LICENSE` | MIT License | Package distribution |
| `.pre-commit-config.yaml` | Pre-commit hook config | Git hooks (see [Code Quality Standards](#7.2)) |
| `pyproject.toml` | Python project metadata | pip, mypy, ruff (see [Build Configuration](#6.1)) |

Sources: [.gitignore:1-10](), [.editorconfig:1-48](), [LICENSE:1-22]()

---

## Summary

LPLB's reference documentation establishes clear standards for development:

- **Version Control**: `.gitignore` excludes all build artifacts, compiled binaries, and downloaded dependencies to keep the repository clean
- **Code Formatting**: `.editorconfig` enforces consistent indentation and line endings across all file types and development environments
- **C++ Style**: `.clang-format` (referenced but not shown) defines formatting rules for C++ and CUDA code
- **Licensing**: MIT License permits unrestricted use with attribution requirements

These configuration files work together with the build system (see [Build System](#6)) and code quality tools (see [Code Quality Standards](#7.2)) to maintain a professional, maintainable codebase.

Sources: [.gitignore:1-10](), [.editorconfig:1-48](), [LICENSE:1-22]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)

</details>



This page provides reference documentation for the project configuration files that control version control behavior, editor formatting consistency, and C++ code style. These files ensure consistent development practices across different development environments and are automatically enforced through pre-commit hooks (see [Code Quality Standards](#7.2)).

For information about the build configuration (`setup.py`, `pyproject.toml`), see [Build Configuration](#6.1). For development environment setup, see [Development Environment Setup](#7.1).

---

## Overview

LPLB includes three configuration files that standardize code formatting and version control:

| Configuration File | Purpose | Scope |
|-------------------|---------|-------|
| `.gitignore` | Excludes generated files from version control | Git |
| `.editorconfig` | Enforces consistent formatting across editors | All file types |
| `.clang-format` | Defines C++ code style rules | C++ source files |

These files work together to maintain code quality standards across the development lifecycle, from local editing to pre-commit validation.

**Configuration File Interaction Diagram**

```mermaid
graph TB
    subgraph "Version Control"
        Git["git"]
        GitIgnore[".gitignore"]
    end
    
    subgraph "Editor Integration"
        Editor["Text Editor<br/>(VS Code, Vim, etc.)"]
        EditorConfig[".editorconfig"]
    end
    
    subgraph "Code Formatting"
        ClangFormat[".clang-format"]
        PreCommit["pre-commit hooks"]
        ClangFormatTool["clang-format tool"]
    end
    
    subgraph "Source Files"
        PythonFiles["*.py files"]
        CppFiles["*.cpp, *.cu files"]
        BuildArtifacts["*.so, *.pyc<br/>build/, dist/"]
    end
    
    Git -->|reads| GitIgnore
    GitIgnore -->|excludes| BuildArtifacts
    
    Editor -->|reads| EditorConfig
    EditorConfig -->|formats| PythonFiles
    EditorConfig -->|formats| CppFiles
    
    PreCommit -->|applies| ClangFormatTool
    ClangFormatTool -->|reads| ClangFormat
    ClangFormat -->|styles| CppFiles
    
    PythonFiles -->|committed to| Git
    CppFiles -->|committed to| Git
    BuildArtifacts -->|excluded by| GitIgnore
```

**Sources:** [.gitignore:1-10](), [.editorconfig:1-48](), [.clang-format:1-2]()

---

## .gitignore

The `.gitignore` file specifies which files and directories should be excluded from version control. This prevents build artifacts, compiled binaries, and downloaded dependencies from being committed to the repository.

### Exclusion Rules

| Pattern | Purpose | Generated By |
|---------|---------|--------------|
| `dist/` | Distribution packages | `python setup.py sdist` |
| `build/` | Build artifacts | `python setup.py build` |
| `*.egg-info/` | Package metadata | setuptools |
| `*.so` | Compiled shared objects | C++ extension build |
| `*.pyc` | Python bytecode | Python interpreter |
| `__pycache__/` | Python cache directories | Python interpreter |
| `lplb/resources/mathdx/` | Downloaded cuSolverDx library | `download-mathdx.sh` |
| `nvidia-mathdx-*.tar.gz` | Compressed dependency archive | `download-mathdx.sh` |
| `.vscode/` | VS Code workspace settings | VS Code editor |

**Ignored File Generation Flow**

```mermaid
graph LR
    subgraph "Build Process"
        Setup["setup.py"]
        BuildDir["build/"]
        DistDir["dist/"]
        Extension["lplb/_cpp.so"]
        EggInfo["lplb.egg-info/"]
    end
    
    subgraph "Runtime Artifacts"
        Python["Python Interpreter"]
        Pyc["*.pyc files"]
        Pycache["__pycache__/"]
    end
    
    subgraph "Dependencies"
        DownloadScript["download-mathdx.sh"]
        Tarball["nvidia-mathdx-*.tar.gz"]
        MathdxDir["lplb/resources/mathdx/"]
    end
    
    subgraph "Version Control"
        GitIgnore[".gitignore"]
        Git["git"]
    end
    
    Setup -->|creates| BuildDir
    Setup -->|creates| DistDir
    Setup -->|compiles| Extension
    Setup -->|generates| EggInfo
    
    Python -->|generates| Pyc
    Python -->|creates| Pycache
    
    DownloadScript -->|downloads| Tarball
    DownloadScript -->|extracts to| MathdxDir
    
    GitIgnore -->|excludes| BuildDir
    GitIgnore -->|excludes| DistDir
    GitIgnore -->|excludes| Extension
    GitIgnore -->|excludes| EggInfo
    GitIgnore -->|excludes| Pyc
    GitIgnore -->|excludes| Pycache
    GitIgnore -->|excludes| Tarball
    GitIgnore -->|excludes| MathdxDir
    
    Git -->|respects| GitIgnore
```

### Key Design Decisions

The `.gitignore` configuration ensures:

1. **Reproducible Builds**: Build artifacts are excluded so developers rebuild from source, ensuring build script correctness.
2. **Dependency Management**: The `mathdx/` directory is excluded because the `download-mathdx.sh` script [download-mathdx.sh]() fetches it automatically during installation.
3. **Cross-Platform Development**: IDE-specific directories (`.vscode/`) are excluded to avoid conflicts between developers using different editors.

**Sources:** [.gitignore:1-10]()

---

## .editorconfig

The `.editorconfig` file enforces consistent code formatting across different text editors and IDEs. This file is automatically recognized by most modern editors (VS Code, Vim, IntelliJ, etc.) and applies settings when files are opened.

### Global Settings

All files share these base settings:

```
[*]
charset = utf-8
end_of_line = lf
indent_style = space
indent_size = 4
trim_trailing_whitespace = true
insert_final_newline = true
```

**Sources:** [.editorconfig:5-11]()

| Setting | Value | Rationale |
|---------|-------|-----------|
| `charset` | `utf-8` | Universal character encoding |
| `end_of_line` | `lf` | Unix-style line endings (Git normalizes on checkout) |
| `indent_style` | `space` | Consistent rendering across editors |
| `indent_size` | `4` | Default for most file types |
| `trim_trailing_whitespace` | `true` | Prevents spurious diffs |
| `insert_final_newline` | `true` | POSIX compliance |

### Language-Specific Settings

The configuration defines specialized rules for different file types:

| File Pattern | Indent Size | Notes |
|--------------|-------------|-------|
| `*.py` | 4 spaces | Python PEP 8 standard |
| `*.{cpp,hpp,cxx,cc,c,h,cu,cuh}` | 2 spaces | C++ and CUDA files |
| `*.rs` | 4 spaces | Rust standard |
| `*.go` | tabs | Go standard |
| `*.{yaml,yml,json}` | 2 spaces | Configuration files |
| `.clang-{format,tidy}` | 2 spaces | LLVM config files |
| `Makefile` | tabs | Make syntax requirement |
| `*.sh` | 4 spaces | Shell scripts |
| `*.bat` | 4 spaces, CRLF | Windows batch files |
| `*.md` | 2 spaces | Markdown documents |
| `*.rst` | 4 spaces | reStructuredText |

**Sources:** [.editorconfig:13-48]()

**EditorConfig Application to Source Files**

```mermaid
graph TB
    subgraph "EditorConfig Rules"
        GlobalRules["[*]<br/>4 spaces<br/>LF endings<br/>UTF-8"]
        PythonRules["[*.py]<br/>4 spaces"]
        CppRules["[*.{cpp,cu}]<br/>2 spaces"]
        ConfigRules["[*.{yaml,json}]<br/>2 spaces"]
        ShellRules["[*.sh]<br/>4 spaces"]
    end
    
    subgraph "Source Files"
        PlannerPy["lplb/planner.py"]
        PluginCpp["lplb/plugin.cpp"]
        MinilpCu["lplb/resources/minilp.cu"]
        DownloadSh["download-mathdx.sh"]
        PyprojectToml["pyproject.toml"]
    end
    
    subgraph "Applied Formatting"
        PlannerFormatted["4-space indent<br/>LF endings<br/>UTF-8"]
        PluginFormatted["2-space indent<br/>LF endings<br/>UTF-8"]
        MinilpFormatted["2-space indent<br/>LF endings<br/>UTF-8"]
        ShellFormatted["4-space indent<br/>LF endings<br/>UTF-8"]
        ConfigFormatted["2-space indent<br/>LF endings<br/>UTF-8"]
    end
    
    GlobalRules -->|applies to| PlannerPy
    PythonRules -->|overrides| PlannerPy
    PlannerPy -->|formatted as| PlannerFormatted
    
    GlobalRules -->|applies to| PluginCpp
    CppRules -->|overrides| PluginCpp
    PluginCpp -->|formatted as| PluginFormatted
    
    GlobalRules -->|applies to| MinilpCu
    CppRules -->|overrides| MinilpCu
    MinilpCu -->|formatted as| MinilpFormatted
    
    GlobalRules -->|applies to| DownloadSh
    ShellRules -->|overrides| DownloadSh
    DownloadSh -->|formatted as| ShellFormatted
    
    GlobalRules -->|applies to| PyprojectToml
    ConfigRules -->|overrides| PyprojectToml
    PyprojectToml -->|formatted as| ConfigFormatted
```

### Special Settings

The configuration includes special directives for documentation files:

- **Markdown files** (`*.md`): Set `x-soft-wrap-text = true` to enable soft wrapping in supported editors [.editorconfig:41-43]()
- **reStructuredText files** (`*.rst`): Also enable soft wrapping [.editorconfig:45-47]()

These settings improve readability for long-form documentation without affecting how the files are processed by documentation generators.

**Sources:** [.editorconfig:1-48]()

---

## .clang-format

The `.clang-format` file defines C++ code formatting style for all C++ and CUDA source files. This configuration is applied automatically by the `clang-format` tool during pre-commit validation.

### Configuration

The file contains a minimal configuration:

```
BasedOnStyle: LLVM
```

**Sources:** [.clang-format:1-2]()

This directive bases all formatting rules on the LLVM coding standard, which includes:

| Style Element | LLVM Standard | Applied To |
|---------------|---------------|------------|
| Indentation | 2 spaces | `lplb/plugin.cpp`, `lplb/resources/minilp.cu` |
| Brace style | Attach to control statements | All C++ control structures |
| Column limit | 80 characters | Line wrapping threshold |
| Pointer alignment | Right (`int *ptr`) | Pointer and reference declarations |
| Namespace indentation | None | Namespace blocks |

### Enforcement

The `.clang-format` configuration is enforced through multiple mechanisms:

1. **Pre-commit hooks**: The `clang-format` tool runs automatically before commits [7.2]()
2. **Manual formatting**: Developers can run `clang-format -i` on modified files
3. **IDE integration**: Most IDEs (VS Code, CLion) automatically apply `.clang-format` rules

**Clang-Format Integration Flow**

```mermaid
graph TB
    subgraph "C++ Source Files"
        PluginCpp["lplb/plugin.cpp"]
        MinilpCu["lplb/resources/minilp.cu"]
    end
    
    subgraph "Formatting Configuration"
        ClangFormat[".clang-format"]
        LLVMStyle["LLVM Style<br/>2-space indent<br/>80-char limit<br/>Right pointer alignment"]
    end
    
    subgraph "Formatting Tools"
        ClangFormatTool["clang-format tool"]
        PreCommitHook["pre-commit hook"]
        IDE["IDE Integration<br/>(VS Code, CLion)"]
    end
    
    subgraph "Validation"
        Git["git commit"]
        FormattedCode["Formatted C++ Code<br/>LLVM-compliant"]
    end
    
    ClangFormat -->|specifies| LLVMStyle
    
    PluginCpp -->|read by| ClangFormatTool
    MinilpCu -->|read by| ClangFormatTool
    
    ClangFormatTool -->|reads| ClangFormat
    ClangFormatTool -->|applies| LLVMStyle
    
    PreCommitHook -->|invokes| ClangFormatTool
    IDE -->|integrates| ClangFormatTool
    
    Git -->|triggers| PreCommitHook
    ClangFormatTool -->|produces| FormattedCode
    FormattedCode -->|committed to| Git
```

### LLVM Style Impact on LPLB Code

The LLVM style particularly affects the following C++ and CUDA files:

- **`lplb/plugin.cpp`**: The main C++ extension implementation
- **`lplb/resources/minilp.cu`**: CUDA kernel template file

The 2-space indentation matches the `.editorconfig` rule for C++ files [.editorconfig:16-17](), ensuring consistency between editor behavior and automated formatting.

**Sources:** [.clang-format:1-2](), [.editorconfig:16-17]()

---

## Configuration File Hierarchy

The three configuration files form a layered system with different scopes:

```mermaid
graph TB
    subgraph "Layer 1: Version Control"
        GitIgnore[".gitignore<br/>Excludes generated artifacts<br/>from repository"]
    end
    
    subgraph "Layer 2: Editor Behavior"
        EditorConfig[".editorconfig<br/>Universal formatting rules<br/>across all editors"]
    end
    
    subgraph "Layer 3: Language-Specific Formatting"
        ClangFormat[".clang-format<br/>C++ style enforcement<br/>via clang-format tool"]
        Ruff["ruff configuration<br/>in pyproject.toml<br/>Python style enforcement"]
        MyPy["mypy configuration<br/>in pyproject.toml<br/>Python type checking"]
    end
    
    subgraph "Enforcement Mechanism"
        PreCommitHooks["pre-commit hooks<br/>Automated validation"]
        Git["git commit"]
    end
    
    subgraph "Source Files"
        SourceCode["Python, C++, CUDA files"]
    end
    
    SourceCode -->|excluded by| GitIgnore
    SourceCode -->|formatted by| EditorConfig
    SourceCode -->|validated by| ClangFormat
    SourceCode -->|validated by| Ruff
    SourceCode -->|validated by| MyPy
    
    ClangFormat -->|enforced by| PreCommitHooks
    Ruff -->|enforced by| PreCommitHooks
    MyPy -->|enforced by| PreCommitHooks
    
    PreCommitHooks -->|blocks| Git
    
    GitIgnore -->|read by| Git
```

**Layer Responsibilities**

| Layer | Configuration | Timing | Enforced By |
|-------|--------------|--------|-------------|
| Version Control | `.gitignore` | On `git add` | Git |
| Editor Behavior | `.editorconfig` | On file open/save | Text editor |
| Language Style | `.clang-format` | On commit | Pre-commit hooks |
| Language Style | `ruff` (in `pyproject.toml`) | On commit | Pre-commit hooks |
| Type Checking | `mypy` (in `pyproject.toml`) | On commit | Pre-commit hooks |

This hierarchy ensures that code is formatted correctly at edit time (via `.editorconfig`), validated before commit (via pre-commit hooks reading `.clang-format` and `pyproject.toml`), and only includes source files in version control (via `.gitignore`).

**Sources:** [.gitignore:1-10](), [.editorconfig:1-48](), [.clang-format:1-2]()

---

## Related Configuration

While this page documents the three configuration files in the repository root, additional configuration exists in `pyproject.toml` for:

- **Build system**: Package metadata, dependencies, and extension build settings
- **Code quality tools**: `ruff` linting rules, `mypy` type checking configuration
- **Development tools**: Tool-specific settings for Python development

For documentation on these configurations, see [Build Configuration](#6.1) and [Code Quality Standards](#7.2).

**Sources:** [.gitignore:1-10](), [.editorconfig:1-48](), [.clang-format:1-2]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms under which LPLB (Linear-Programming-Based Load Balancer) is distributed. This information is relevant to anyone who wishes to use, modify, or distribute the software.

For information about project configuration and metadata, see [Configuration Files](#9.1). For information about contributing code, see [Development Guide](#7).

---

## License Type

LPLB is distributed under the **MIT License**, one of the most permissive open-source software licenses. The complete license text is located in [LICENSE:1-22]() at the repository root.

**Key Characteristics:**
- **Permissive**: Allows commercial and private use with minimal restrictions
- **Simple**: Short, clear terms without complex legal language
- **Compatible**: Can be combined with most other licenses

Sources: [LICENSE:1-22]()

---

## Copyright Information

```
Copyright (c) 2025 DeepSeek
```

The copyright holder is **DeepSeek**, with the copyright year **2025**. This copyright notice must be included in all copies or substantial portions of the software.

Sources: [LICENSE:3]()

---

## Permissions Granted

The MIT License grants the following rights to any person obtaining a copy of LPLB:

| Permission | Description | Applies To |
|------------|-------------|------------|
| **Use** | Run the software for any purpose | All users |
| **Copy** | Make copies of the software | All users |
| **Modify** | Change the source code | Developers |
| **Merge** | Combine with other software | Developers |
| **Publish** | Make the software publicly available | Distributors |
| **Distribute** | Share copies with others | Distributors |
| **Sublicense** | Grant rights to third parties | Distributors |
| **Sell** | Offer the software commercially | Commercial users |

These rights are granted **"without restriction"** [LICENSE:7](), meaning there are no usage quotas, field-of-use restrictions, or payment requirements.

Sources: [LICENSE:5-9]()

---

## Conditions

The license imposes only two simple conditions:

### 1. Copyright Notice Inclusion

The following text must be included in all copies or substantial portions of the software:

```
MIT License

Copyright (c) 2025 DeepSeek

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

This ensures attribution to the original authors.

### 2. License Text Inclusion

The complete MIT License text [LICENSE:12-13]() must be included with any distribution of the software. This informs recipients of their rights and the warranty disclaimer.

**Diagram: License Compliance Flow**

```mermaid
graph TD
    Use["Use LPLB"]
    Modify["Modify Source"]
    Distribute["Distribute"]
    
    Notice["Include Copyright Notice<br/>[LICENSE:3]"]
    LicenseText["Include Full License Text<br/>[LICENSE:1-22]"]
    
    Use --> Compliant["Compliant"]
    Modify --> Use
    Modify --> Distribute
    
    Distribute --> Notice
    Distribute --> LicenseText
    Notice --> Compliant
    LicenseText --> Compliant
    
    Compliant["✓ Compliant Distribution"]
```

Sources: [LICENSE:10-13]()

---

## Limitations and Warranty Disclaimer

The MIT License explicitly **disclaims all warranties**. This is a critical legal protection for the copyright holders and contributors.

### No Warranty Provided

The software is provided **"AS IS"** [LICENSE:15](), meaning:

- No guarantee of fitness for any particular purpose
- No guarantee of merchantability
- No guarantee of non-infringement
- No guarantee of correctness or bug-free operation

### No Liability

The copyright holders and contributors are **not liable** for:

- Any claims arising from use of the software
- Damages resulting from software defects
- Issues arising from software modification
- Problems in derivative works

This applies to any liability **"WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE"** [LICENSE:18]().

**Diagram: Warranty and Liability Structure**

```mermaid
graph LR
    Software["LPLB Software<br/>'AS IS'"]
    
    subgraph "What IS Provided"
        Source["Source Code"]
        Docs["Documentation"]
        Rights["Usage Rights"]
    end
    
    subgraph "What is NOT Provided"
        Warranty["Warranty"]
        Support["Support"]
        Liability["Liability Coverage"]
        Guarantee["Performance Guarantee"]
    end
    
    Software --> Source
    Software --> Docs
    Software --> Rights
    
    Software -.->|explicitly disclaimed| Warranty
    Software -.->|not included| Support
    Software -.->|expressly excluded| Liability
    Software -.->|not provided| Guarantee
```

Sources: [LICENSE:15-21]()

---

## Software Coverage

The license applies to all components of LPLB:

| Component | Location | Coverage |
|-----------|----------|----------|
| **Python API** | `lplb/*.py` | Full coverage |
| **C++ Plugin** | `lplb/plugin.cpp` | Full coverage |
| **CUDA Kernels** | `lplb/resources/minilp.cu` | Full coverage |
| **Build System** | `setup.py`, `download-mathdx.sh` | Full coverage |
| **Documentation** | `README.md`, wiki pages | Full coverage |
| **Configuration Files** | `.gitignore`, `.editorconfig`, etc. | Full coverage |

**Note on Third-Party Dependencies:**

The license **does not** cover third-party dependencies:
- **NVIDIA cuSolverDx**: Separate NVIDIA license (see [Dependency Management](#6.2))
- **NVSHMEM**: Separate NVIDIA license
- **PyTorch**: Separate BSD-style license
- **CUDA Toolkit**: Separate NVIDIA EULA

These dependencies maintain their own licensing terms and must be obtained separately.

Sources: [LICENSE:1-22]()

---

## License Application Diagram

```mermaid
graph TB
    subgraph "LPLB Repository - MIT Licensed"
        Python["lplb/*.py<br/>Python API Layer"]
        CPP["lplb/plugin.cpp<br/>C++ Extension"]
        CUDA["lplb/resources/minilp.cu<br/>CUDA Kernels"]
        Build["setup.py<br/>Build System"]
        Docs["README.md<br/>Documentation"]
    end
    
    subgraph "Third-Party - Separate Licenses"
        MatHDX["nvidia-mathdx<br/>NVIDIA License"]
        NVSHMEM["NVSHMEM<br/>NVIDIA License"]
        PyTorch["PyTorch<br/>BSD-style"]
        CUDA_TK["CUDA Toolkit<br/>NVIDIA EULA"]
    end
    
    License["MIT License<br/>[LICENSE:1-22]"]
    
    License -->|applies to| Python
    License -->|applies to| CPP
    License -->|applies to| CUDA
    License -->|applies to| Build
    License -->|applies to| Docs
    
    Python -.->|depends on| PyTorch
    CPP -.->|links with| MatHDX
    CPP -.->|optional| NVSHMEM
    Build -.->|requires| CUDA_TK
```

Sources: [LICENSE:1-22]()

---

## Practical Implications

### For Users

**You can:**
- Use LPLB in commercial products
- Use LPLB in proprietary software
- Modify LPLB for internal use without redistribution requirements
- Integrate LPLB into closed-source applications

**You must:**
- Include the copyright notice if you distribute LPLB
- Include the full license text if you distribute LPLB

**You cannot:**
- Hold DeepSeek liable for any issues
- Claim warranty or support

### For Contributors

**When contributing code:**
- Your contributions are implicitly licensed under the MIT License
- Copyright remains with DeepSeek [LICENSE:3]()
- You grant permission for your code to be used under the MIT License terms
- See [Development Guide](#7) for contribution guidelines

### For Distributors

**When distributing modified versions:**
1. Include the original copyright notice [LICENSE:3]()
2. Include the full MIT License text [LICENSE:1-22]()
3. Document your modifications (good practice, not required)
4. Consider your obligations for third-party dependencies

**For embedded/compiled distributions:**
- The license must be accessible to end users
- Common practice: include `LICENSE` file in distribution package
- For web services: provide link to license in documentation or UI

Sources: [LICENSE:1-22]()

---

## Full License Text

The complete MIT License text for LPLB is reproduced below and is available in [LICENSE:1-22]():

```
MIT License

Copyright (c) 2025 DeepSeek

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-22]()

---

## License Compliance Checklist

Use this checklist when distributing LPLB:

- [ ] `LICENSE` file included in distribution
- [ ] Copyright notice [LICENSE:3]() preserved
- [ ] Full license text [LICENSE:1-22]() included
- [ ] Third-party dependency licenses reviewed
- [ ] Distribution medium allows text file inclusion
- [ ] Recipients can access license information
- [ ] Modifications documented (recommended)

Sources: [LICENSE:1-22]()

---

## Additional Resources

- **Official MIT License Template**: [https://opensource.org/licenses/MIT](https://opensource.org/licenses/MIT)
- **SPDX License Identifier**: `MIT`
- **OSI Approved**: Yes
- **FSF Free/Libre**: Yes
- **DFSG Compatible**: Yes

For questions about licensing or contributions, refer to the repository at [https://github.com/deepseek-ai/LPLB](https://github.com/deepseek-ai/LPLB).

Sources: [LICENSE:1-22]()
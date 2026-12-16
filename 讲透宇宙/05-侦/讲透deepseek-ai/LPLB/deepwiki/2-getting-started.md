<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 2 Getting Started · fetched 2026-11-24 -->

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


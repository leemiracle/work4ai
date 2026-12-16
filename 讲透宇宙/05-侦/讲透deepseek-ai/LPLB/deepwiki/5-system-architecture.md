<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 5 System Architecture · fetched 2026-11-24 -->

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


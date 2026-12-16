<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 8 Advanced Topics · fetched 2026-11-24 -->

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


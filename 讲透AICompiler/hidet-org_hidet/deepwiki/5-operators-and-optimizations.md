<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 5 Operators and Optimizations · fetched 2026-11-17 -->

# Operators and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/drivers/build_module.py](python/hidet/drivers/build_module.py)
- [python/hidet/drivers/build_task.py](python/hidet/drivers/build_task.py)
- [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py](python/hidet/graph/ops/fusion/apply_prologue_epilogue.py)
- [python/hidet/graph/ops/matmul/matmul_f16_cute.py](python/hidet/graph/ops/matmul/matmul_f16_cute.py)
- [python/hidet/graph/ops/matmul/matmul_f16_cute_experimental.py](python/hidet/graph/ops/matmul/matmul_f16_cute_experimental.py)
- [python/hidet/graph/ops/matmul/matmul_f16_sm90.py](python/hidet/graph/ops/matmul/matmul_f16_sm90.py)
- [python/hidet/graph/ops/matmul/matmul_f8.py](python/hidet/graph/ops/matmul/matmul_f8.py)
- [python/hidet/graph/ops/matmul/resolve.py](python/hidet/graph/ops/matmul/resolve.py)
- [python/hidet/ir/cute/algorithm.py](python/hidet/ir/cute/algorithm.py)
- [python/hidet/ir/library/tune.py](python/hidet/ir/library/tune.py)
- [python/hidet/utils/multiprocess.py](python/hidet/utils/multiprocess.py)
- [tests/benchmarks/bench_transformer_comptime.py](tests/benchmarks/bench_transformer_comptime.py)
- [tests/cute_fusion/test_epilogue_fusion.py](tests/cute_fusion/test_epilogue_fusion.py)
- [tests/cute_fusion/test_matmul_standalone.py](tests/cute_fusion/test_matmul_standalone.py)
- [tests/cute_ops/test_mma.py](tests/cute_ops/test_mma.py)
- [tests/operators_core/test_identity.py](tests/operators_core/test_identity.py)
- [tests/operators_core/test_matmul.py](tests/operators_core/test_matmul.py)

</details>



This document covers Hidet's operator implementation and optimization systems. It explains how operators are resolved from generic definitions to optimized implementations, the multi-level optimization strategies employed, and the performance tuning mechanisms that enable efficient execution on GPU hardware.

For detailed information about specific matrix operations, see [Matrix Operations](#5.1). For graph-level fusion optimizations, see [Graph Fusion](#5.2). For CUDA-specific kernel optimizations, see [CUDA Optimizations](#5.3).

## Operator Resolution Architecture

Hidet employs a multi-stage operator resolution system that transforms generic operator definitions into highly optimized implementations. The process involves operator resolution rules, implementation selection, and performance tuning.

### Operator Resolution Flow

```mermaid
flowchart TD
    GenericOp["Generic Operator\n(e.g., MatmulOp)"] --> ResolveRule["Resolve Rule\n(MatmulResolveRule)"]
    ResolveRule --> ImplSelect{"Implementation\nSelection"}
    
    ImplSelect --> F16Impl["FP16 Optimized\n(matmul_f16_cute)"]
    ImplSelect --> BatchImpl["Batch Matmul\n(cuda_batch_matmul)"]
    ImplSelect --> GenericImpl["Generic Implementation"]
    
    F16Impl --> TaskGen["Task Generation\n(MatmulF16CuteTask)"]
    BatchImpl --> TaskGen
    GenericImpl --> TaskGen
    
    TaskGen --> TuningSpace["Tuning Space\n(@tune.space)"]
    TuningSpace --> Candidates["IR Module Candidates"]
    Candidates --> Selection["Performance Selection"]
    Selection --> CompiledTask["CompiledTask"]
```

**Sources:** [python/hidet/graph/ops/matmul/resolve.py:86-256](), [python/hidet/ir/library/tune.py:122-183]()

### Optimization Levels

Hidet applies optimizations at multiple levels of the compilation stack, from high-level graph transformations to low-level kernel optimizations.

```mermaid
flowchart TB
    subgraph "Graph Level"
        GraphOpt["Graph Optimization"]
        Fusion["Operator Fusion"]
        PrologueEpilogue["Prologue/Epilogue"]
    end
    
    subgraph "Operator Level"
        OpResolve["Operator Resolution"]
        ImplSelect["Implementation Selection"]
        ParallelK["Parallel-K Optimization"]
    end
    
    subgraph "Kernel Level"
        TaskTuning["Task Tuning"]
        MemoryOpt["Memory Layout"]
        InstructionOpt["Instruction Selection"]
    end
    
    subgraph "Hardware Level"
        TensorCore["Tensor Core Usage"]
        SharedMem["Shared Memory"]
        RegisterOpt["Register Optimization"]
    end
    
    GraphOpt --> OpResolve
    Fusion --> OpResolve
    PrologueEpilogue --> OpResolve
    
    OpResolve --> TaskTuning
    ImplSelect --> TaskTuning
    ParallelK --> TaskTuning
    
    TaskTuning --> TensorCore
    MemoryOpt --> SharedMem
    InstructionOpt --> RegisterOpt
```

**Sources:** [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:102-308](), [python/hidet/graph/ops/matmul/resolve.py:30-83]()

## Performance Tuning System

Hidet's performance tuning system uses a space-based approach where multiple implementation candidates are generated and benchmarked to select the optimal configuration.

### Tuning Space Definition

The tuning system uses decorators to define search spaces for operator implementations:

| Tuning Parameter | Purpose | Example Values |
|------------------|---------|----------------|
| `block_m`, `block_n`, `block_k` | Thread block tile sizes | `[32, 64, 128, 256]` |
| `warp_m`, `warp_n`, `warp_k` | Warp tile sizes | `[16, 32, 48, 64]` |
| `mma` | Matrix multiply instruction | `['m16n8k16', 'm16n8k8']` |
| `parallel_k_parts` | K-dimension parallelization | `[1, 2, 4, 8]` |
| `use_cublas` | Library implementation | `[True, False]` |

**Sources:** [python/hidet/graph/ops/matmul/matmul_f16_cute.py:148-183](), [python/hidet/ir/library/tune.py:30-92]()

### Task Compilation Pipeline

```mermaid
flowchart LR
    Task["Task Definition"] --> TuningSpace["Tuning Space\nGeneration"]
    TuningSpace --> ParallelGen["Parallel IR\nGeneration"]
    ParallelGen --> Compilation["Source\nCompilation"]
    Compilation --> Selection["Performance\nSelection"]
    
    subgraph "Candidate Generation"
        IRMod1["IR Module 1"]
        IRMod2["IR Module 2"]
        IRModN["IR Module N"]
    end
    
    ParallelGen --> IRMod1
    ParallelGen --> IRMod2
    ParallelGen --> IRModN
    
    IRMod1 --> Compilation
    IRMod2 --> Compilation
    IRModN --> Compilation
    
    Selection --> CachedTask["Cached\nCompiledTask"]
```

**Sources:** [python/hidet/drivers/build_task.py:63-166](), [python/hidet/ir/library/tune.py:122-169]()

## Operator Implementation Strategies

### Matrix Multiplication Optimizations

Matrix multiplication operators employ several optimization strategies:

1. **Data Type Specialization**: Separate implementations for `float16`, `bfloat16`, and `float32`
2. **Parallel-K Decomposition**: Splitting the K dimension across multiple thread blocks
3. **Tensor Core Utilization**: Using hardware matrix multiply-accumulate instructions
4. **Memory Layout Optimization**: Swizzled shared memory layouts to avoid bank conflicts

The `MatmulResolveRule` class demonstrates the resolution process:

```python
# Key resolution methods
def resolve_f16(self, op: Operator) -> Optional[List[Tensor]]
def resolve_generic(self, op: Operator) -> Optional[List[Tensor]]
def run_batch_matmul(self, a: Tensor, b: Tensor) -> Tensor
```

**Sources:** [python/hidet/graph/ops/matmul/resolve.py:200-255](), [python/hidet/graph/ops/matmul/matmul_f16_cute.py:66-136]()

### Fusion Optimization Framework

The fusion system combines multiple operators into single kernels to reduce memory traffic:

```mermaid
flowchart TD
    AnchorOp["Anchor Operator\n(e.g., MatMul)"] --> PrologueExtract["Prologue Extraction"]
    AnchorOp --> EpilogueExtract["Epilogue Extraction"]
    
    PrologueExtract --> InputFusion["Input Computation\nFusion"]
    EpilogueExtract --> OutputFusion["Output Computation\nFusion"]
    
    InputFusion --> FusedKernel["Fused Kernel\nGeneration"]
    OutputFusion --> FusedKernel
    
    subgraph "Fusable Operations"
        Elementwise["Elementwise Ops"]
        TensorManip["Tensor Manipulation"]
        Broadcasting["Broadcasting"]
    end
    
    Elementwise --> InputFusion
    TensorManip --> InputFusion
    Broadcasting --> InputFusion
```

**Sources:** [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:159-308](), [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:397-404]()

### Performance Heuristics

The system includes several heuristics for automatic optimization:

1. **Parallel-K Heuristics**: Automatically determine K-dimension parallelization based on problem size and hardware characteristics
2. **Block Size Selection**: Choose thread block dimensions based on shared memory constraints and occupancy
3. **Instruction Selection**: Select between SIMT and Tensor Core instructions based on data types and sizes

```python
def parallel_k_heuristic_nparts(batch_size, m_size, n_size, k_size, device='cuda') -> int:
    estimate_thread_blocks = batch_size * ((m_size + 63) // 64) * ((n_size + 63) // 64)
    num_multi_processors = hidet.cuda.properties().multiProcessorCount
    # Calculate optimal parallelization factor
```

**Sources:** [python/hidet/graph/ops/matmul/resolve.py:30-45](), [python/hidet/graph/ops/matmul/resolve.py:48-83]()

## Build and Caching System

The optimization system includes sophisticated build and caching mechanisms to avoid recompilation:

### Task Build Pipeline

```mermaid
flowchart TD
    TaskDef["Task Definition"] --> HashCalc["Hash Calculation"]
    HashCalc --> CacheCheck{"Cache Hit?"}
    
    CacheCheck -->|Yes| LoadCached["Load Cached\nCompiledTask"]
    CacheCheck -->|No| GenerateCandidates["Generate\nCandidates"]
    
    GenerateCandidates --> ParallelBuild["Parallel Build\nIR Modules"]
    ParallelBuild --> LinkObjects["Link Object\nFiles"]
    LinkObjects --> StoreCache["Store in Cache"]
    
    LoadCached --> CompiledTask["CompiledTask"]
    StoreCache --> CompiledTask
    
    subgraph "Parallel Build Process"
        Worker1["Build Worker 1"]
        Worker2["Build Worker 2"]
        WorkerN["Build Worker N"]
    end
    
    ParallelBuild --> Worker1
    ParallelBuild --> Worker2
    ParallelBuild --> WorkerN
```

**Sources:** [python/hidet/drivers/build_task.py:211-358](), [python/hidet/utils/multiprocess.py:87-122]()

This multi-level optimization approach enables Hidet to generate highly efficient kernels while maintaining reasonable compilation times through intelligent caching and parallel build processes.

---


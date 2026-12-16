<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-en · page 4 Optimization Systems · fetched 2026-11-18 -->

# Optimization Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_auto_program_optimization/index.md](chapter_auto_program_optimization/index.md)
- [chapter_gpu_acceleration/index.md](chapter_gpu_acceleration/index.md)
- [chapter_graph_optimization/index.md](chapter_graph_optimization/index.md)
- [img/hardware_specialization.png](img/hardware_specialization.png)
- [img/hardware_specialization_abc.png](img/hardware_specialization_abc.png)
- [img/relax_func_data_structure.png](img/relax_func_data_structure.png)

</details>



This document covers MLC's multi-layered optimization architecture, which transforms ML models through progressive optimization stages from high-level computational graphs to hardware-specific implementations. The optimization system operates at three primary levels: graph-level transformations using Relax IR, automatic tensor program optimization using MetaSchedule, and hardware-specific acceleration techniques.

For information about the underlying TensorIR representations that these optimizations operate on, see [TensorIR System](#2). For details about integrating optimized modules into end-to-end workflows, see [End-to-End Compilation](#3).

## Multi-Layered Optimization Architecture

MLC employs a hierarchical optimization strategy that applies transformations at different abstraction levels, allowing specialized optimizations at each stage while maintaining composability across the entire compilation pipeline.

**MLC Optimization Layers**

```mermaid
graph TD
    subgraph "High-Level Graph Optimization"
        RelaxIR["`relax.Function`<br/>Computational Graph"]
        PatternMatch["`relax.PyExprMutator`<br/>Pattern Matching"]
        GraphFusion["`MatmulAddFusor`<br/>Operator Fusion"]
    end
    
    subgraph "Tensor Program Optimization"
        TensorIR["`T.prim_func`<br/>Primitive Functions"]
        Schedule["`tvm.tir.Schedule`<br/>Transformation API"]
        MetaSchedule["`ms.tune_tir`<br/>Auto Optimization"]
    end
    
    subgraph "Hardware Specialization"
        CodeGen["`tvm.build`<br/>Code Generation"]
        GPUKernels["GPU Kernels<br/>CUDA/ROCm"]
        Tensorization["Tensorization<br/>Hardware Units"]
    end
    
    RelaxIR --> PatternMatch
    PatternMatch --> GraphFusion
    GraphFusion --> TensorIR
    TensorIR --> Schedule
    Schedule --> MetaSchedule
    MetaSchedule --> CodeGen
    CodeGen --> GPUKernels
    CodeGen --> Tensorization
    
    style RelaxIR fill:#f9f9f9
    style Schedule fill:#f9f9f9
    style CodeGen fill:#f9f9f9
```

The optimization pipeline processes `IRModule` containers that hold both high-level `relax.Function` definitions and low-level `T.prim_func` implementations, allowing transformations to operate across abstraction boundaries.

Sources: [chapter_graph_optimization/index.md:5-15](), [chapter_auto_program_optimization/index.md:5-15]()

## Automatic Program Optimization

MLC's automatic optimization system uses MetaSchedule to search through transformation spaces defined by stochastic schedule transformations, eliminating the need for manual performance tuning.

**MetaSchedule Workflow**

```mermaid
graph LR
    subgraph "Stochastic Transformations"
        OriginalFunc["`MyModule`<br/>Original TensorIR"]
        SampleOps["`sch.sample_perfect_tile`<br/>Random Sampling"]
        TransformOps["`sch.split`, `sch.reorder`<br/>Schedule Operations"]
    end
    
    subgraph "Search Process"
        TuneAPI["`ms.tune_tir`<br/>Search Controller"]
        SpaceGen["`ms.space_generator.ScheduleFn`<br/>Space Definition"]
        Database["`database`<br/>Tuning Results"]
    end
    
    subgraph "Compilation"
        OptimizedSch["`ms.tir_integration.compile_tir`<br/>Best Schedule"]
        BuildTarget["`tvm.build`<br/>Target Code"]
    end
    
    OriginalFunc --> SampleOps
    SampleOps --> TransformOps
    TransformOps --> TuneAPI
    SpaceGen --> TuneAPI
    TuneAPI --> Database
    Database --> OptimizedSch
    OptimizedSch --> BuildTarget
```

The system uses `tvm.tir.Schedule` objects to apply transformations, with sampling operations like `sample_perfect_tile` creating decision variables that define the search space. The `tune_tir` API coordinates parallel search across multiple processes and uses cost models to guide exploration.

**Key Optimization Patterns:**

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| Loop Tiling | `sch.split(loop, factors)` | Cache optimization |
| Loop Reordering | `sch.reorder(i, j_0, k, j_1)` | Memory access patterns |
| Reduction Decomposition | `sch.decompose_reduction` | Parallelization |
| Vectorization | Auto-applied by MetaSchedule | SIMD utilization |
| Parallelization | Auto-applied by MetaSchedule | Multi-core execution |

Sources: [chapter_auto_program_optimization/index.md:129-292](), [chapter_auto_program_optimization/index.md:513-558]()

## Graph-Level Optimization

High-level computational graph optimizations operate on `relax.Function` representations using the visitor pattern to identify and transform operator patterns.

**Graph Transformation Pipeline**

```mermaid
graph TB
    subgraph "Pattern Matching System"
        InputGraph["`MyModule['main']`<br/>Original Relax Function"]
        Mutator["`relax.PyExprMutator`<br/>Base Transformation"]
        FMARewriter["`EwiseFMARewriter`<br/>Specific Pattern"]
        FusorClass["`MatmulAddFusor`<br/>Fusion Logic"]
    end
    
    subgraph "Transformation Operations"
        CallVisitor["`visit_call_`<br/>Node Visitor"]
        PatternCheck["`match_call(node, op)`<br/>Pattern Detection"]
        BindingLookup["`lookup_binding`<br/>Value Resolution"]
        NewCall["`relax.Call`<br/>Replacement Node"]
    end
    
    subgraph "Lowering Process"
        LowerTIR["`LowerToTensorIR`<br/>High to Low Level"]
        OpMapping["`op_map`<br/>Operator Dictionary"]
        CallTE["`bb.call_te(topi.nn.matmul)`<br/>TensorIR Generation"]
        FuseTIR["`relax.transform.FuseTIR`<br/>Final Fusion"]
    end
    
    InputGraph --> Mutator
    Mutator --> FMARewriter
    Mutator --> FusorClass
    FMARewriter --> CallVisitor
    FusorClass --> CallVisitor
    CallVisitor --> PatternCheck
    PatternCheck --> BindingLookup
    BindingLookup --> NewCall
    NewCall --> LowerTIR
    LowerTIR --> OpMapping
    OpMapping --> CallTE
    CallTE --> FuseTIR
```

The transformation process uses `relax.PyExprMutator` subclasses to traverse AST nodes. Pattern matchers like `EwiseFMARewriter` identify sequences such as multiply-add operations and replace them with fused equivalents. The `MatmulAddFusor` demonstrates creating sub-functions for complex fusion patterns.

**Common Graph Optimizations:**

- **Operator Fusion**: Combining adjacent operations (multiply + add → fused_multiply_add)
- **Pattern Replacement**: Converting operation sequences to optimized primitives
- **Constant Folding**: Evaluating constant expressions at compile time
- **Dead Code Elimination**: Removing unused computations via `relax.analysis.remove_all_unused`

Sources: [chapter_graph_optimization/index.md:22-275](), [chapter_graph_optimization/index.md:340-342]()

## Hardware Specialization

The optimization system provides hardware-specific transformations for different target architectures, with particular emphasis on GPU acceleration and tensorization for specialized hardware units.

**Hardware Optimization Architecture**

```mermaid
graph TD
    subgraph "Target Selection"
        CPUTarget["`target='llvm'`<br/>CPU Backend"]
        GPUTarget["`target='cuda'`<br/>GPU Backend"]  
        SpecializedTarget["`target='tensorrt'`<br/>Specialized Hardware"]
    end
    
    subgraph "GPU-Specific Optimizations"
        MemoryHierarchy["Memory Hierarchy<br/>Shared/Global Memory"]
        BlockThreading["Block/Thread Mapping<br/>CUDA Grid Layout"]
        Tensorization["Tensorization<br/>Tensor Cores"]
    end
    
    subgraph "Optimization Techniques"
        TileConfig["Tile Size Optimization<br/>Cache-Aware Blocking"]
        MemoryCoalescing["Memory Coalescing<br/>Access Patterns"]
        WarpOptimization["Warp-Level Optimization<br/>SIMT Efficiency"]
    end
    
    CPUTarget --> TileConfig
    GPUTarget --> MemoryHierarchy
    GPUTarget --> BlockThreading
    SpecializedTarget --> Tensorization
    MemoryHierarchy --> MemoryCoalescing
    BlockThreading --> WarpOptimization
    Tensorization --> WarpOptimization
```

GPU acceleration leverages CUDA-specific scheduling primitives and memory hierarchy optimizations, while tensorization enables efficient use of specialized hardware units like Tensor Cores. The `target` parameter in `tvm.build` determines which hardware-specific optimizations are applied.

Sources: [chapter_gpu_acceleration/index.md:1-9](), [chapter_auto_program_optimization/index.md:296-306]()

## Integration and Workflow

The optimization systems integrate through a modular transformation pipeline that allows selective application of optimizations while maintaining end-to-end compilation compatibility.

**Complete Optimization Workflow**

```mermaid
graph LR
    subgraph "Input Processing"
        SourceModel["`IRModule`<br/>Input Model"]
        GraphOpt["`FuseDenseAddPass`<br/>Graph Optimization"]
        LoweredIR["`LowerToTensorIRPass`<br/>IR Lowering"]
    end
    
    subgraph "Optimization Selection"
        AutoOpt["`ms.tune_tir`<br/>Auto Optimization"]
        ManualOpt["`tvm.tir.Schedule`<br/>Manual Scheduling"]
        HWOpt["Hardware Optimization<br/>Target-Specific"]
    end
    
    subgraph "Final Compilation"
        FinalModule["`relax.transform.FuseTIR`<br/>Fused Module"]
        BuildStep["`relax.build`<br/>Executable"]
        VMExecution["`relax.VirtualMachine`<br/>Runtime"]
    end
    
    SourceModel --> GraphOpt
    GraphOpt --> LoweredIR
    LoweredIR --> AutoOpt
    LoweredIR --> ManualOpt
    AutoOpt --> HWOpt
    ManualOpt --> HWOpt
    HWOpt --> FinalModule
    FinalModule --> BuildStep
    BuildStep --> VMExecution
```

The workflow supports both automatic optimization through MetaSchedule and manual scheduling for specialized cases. Optimizations compose naturally due to the IRModule container format, allowing mix-and-match of different optimization strategies within a single compilation pipeline.

**Integration Points:**

- **Module Replacement**: Using `update_func` to replace optimized functions in `IRModule`
- **Pass Composition**: Chaining optimization passes using `@tvm.ir.transform.module_pass`
- **Target Compatibility**: Ensuring optimizations match target hardware capabilities
- **Performance Validation**: Benchmarking optimized modules using `time_evaluator`

Sources: [chapter_auto_program_optimization/index.md:530-558](), [chapter_graph_optimization/index.md:257-266](), [chapter_graph_optimization/index.md:327-332]()

---


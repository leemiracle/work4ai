<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · page 4 Transpilation System · fetched 2026-11-17 -->

# Transpilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/transpiler/runtime/runtime.h](include/mirage/transpiler/runtime/runtime.h)
- [include/mirage/transpiler/runtime/threadblock/hopper_matmul.h](include/mirage/transpiler/runtime/threadblock/hopper_matmul.h)
- [include/mirage/transpiler/runtime/threadblock/input.h](include/mirage/transpiler/runtime/threadblock/input.h)
- [include/mirage/transpiler/runtime/threadblock/utils.h](include/mirage/transpiler/runtime/threadblock/utils.h)
- [include/mirage/transpiler/structs.h](include/mirage/transpiler/structs.h)
- [include/mirage/transpiler/transpiler.h](include/mirage/transpiler/transpiler.h)
- [include/mirage/transpiler/utils.h](include/mirage/transpiler/utils.h)
- [src/transpiler/plan_stensor_memory.cc](src/transpiler/plan_stensor_memory.cc)
- [src/transpiler/plan_tb_swizzle_hopper.cc](src/transpiler/plan_tb_swizzle_hopper.cc)
- [src/transpiler/resolve_tensor_layout.cc](src/transpiler/resolve_tensor_layout.cc)
- [src/transpiler/transpile.cc](src/transpiler/transpile.cc)
- [src/transpiler/transpiler_kn.cc](src/transpiler/transpiler_kn.cc)
- [src/transpiler/transpiler_tb.cc](src/transpiler/transpiler_tb.cc)
- [src/transpiler/transpiler_tb_hopper.cc](src/transpiler/transpiler_tb_hopper.cc)

</details>



The Transpilation System converts high-level computational graphs into optimized, architecture-specific CUDA code. It takes `kernel::Graph` objects containing both kernel-level (`KNGraph`) and threadblock-level (`TBGraph`) operators and produces executable CUDA source code with associated metadata for compilation and execution.

The transpiler is the bridge between Mirage's graph representation and runnable GPU kernels. It operates through multiple phases: metadata resolution, operator fusion analysis, memory layout optimization, and architecture-specific code generation targeting Ampere (A100), Hopper (H100), and Blackwell (B200) GPUs.

**Related Systems:**
- Input: [Graph API System](#2) defines the `kernel::Graph` and `threadblock::Graph` structures
- Output: [Persistent Kernel System](#3) executes the transpiled code
- Configuration: [Superoptimization](#2.4) produces optimized graphs for transpilation

**Sources:** [include/mirage/transpiler/transpiler.h:34-139](), [src/transpiler/transpiler_kn.cc:24-117]()

## Architecture Overview

The transpiler operates through a multi-phase pipeline that progressively transforms abstract graph representations into executable CUDA code:

```mermaid
graph TB
    Input["KNGraph / TBGraph<br/>Computational Graphs"]
    Config["TranspilerConfig<br/>target_cc, profiling, pipeline_stages"]
    
    subgraph "Transpiler Pipeline"
        Init["Initialization<br/>Transpiler::Transpiler()"]
        ResolveDistributed["Distributed Config<br/>resolve_distributed_config()"]
        ResolveDTensor["DTensor Metadata<br/>resolve_dtensor_meta()"]
        ResolveFusion["Fusion Analysis<br/>resolve_tb_fusion()"]
        ResolveLayout["Tensor Layout<br/>resolve_tensor_layout()"]
        PlanDMem["Device Memory Planning<br/>plan_dtensor_memory()"]
        
        subgraph "Per-Custom-Op Processing"
            Schedule["TB Scheduling<br/>get_threadblock_schedule()"]
            Swizzle["Swizzle Planning<br/>get_threadblock_swizzle_plan_*()"]
            PlanSMem["Shared Memory Planning<br/>get_threadblock_memory_plan()"]
            CodeGen["Code Generation<br/>transpile_kn_custom_op_*()"]
        end
        
        FinalCode["Final Code Assembly<br/>transpile_ugraph()"]
    end
    
    Output["TranspileResult<br/>CUDA code + metadata"]
    
    Input --> Init
    Config --> Init
    Init --> ResolveDistributed
    ResolveDistributed --> ResolveDTensor
    ResolveDTensor --> ResolveFusion
    ResolveFusion --> ResolveLayout
    ResolveLayout --> PlanDMem
    PlanDMem --> Schedule
    Schedule --> Swizzle
    Swizzle --> PlanSMem
    PlanSMem --> CodeGen
    CodeGen --> FinalCode
    FinalCode --> Output
```

For a deep dive into the internal stages and data flow, see [Transpiler Architecture](#4.1).

**Sources:** [include/mirage/transpiler/transpiler.h:34-136](), [src/transpiler/transpiler_kn.cc:85-117](), [src/transpiler/transpiler_kn.cc:91-117]()

## Main Entry Point

The transpilation process begins with the `Transpiler` constructor and `generate_code()` method:

**Diagram: Transpiler Class Interface**
```mermaid
classDiagram
    class Transpiler {
        -shared_ptr~kn_Graph~ g
        -TranspilerConfig config
        -vector~vector~size_t~~ input_strides
        -vector~kn_DTensor~ all_dtensors
        -unordered_map~dguid_t_DTensorMeta~ dtensor_metas
        -unordered_map~sguid_t_STensorMeta~ stensor_metas
        -size_t d_buf_size
        -int num_gpus
        -bool use_nvshmem
        +Transpiler(kn_Graph, TranspilerConfig, input_strides)
        +generate_code() TranspileResult
        -resolve_distributed_config()
        -resolve_dtensor_meta()
        -resolve_tb_fusion()
        -resolve_tensor_layout()
        -plan_dtensor_memory()
        -transpile_ugraph() TranspileResult
        -transpile_kn_custom_op() CustomOPTranspileResult
        -transpile_kn_custom_op_hopper() CustomOPTranspileResult
        -transpile_kn_custom_op_blackwell() CustomOPTranspileResult
        -get_dtensor_ptr() pair~string_string~
        -get_threadblock_schedule() TBSched
        -get_threadblock_swizzle_plan_hopper()
        -get_threadblock_swizzle_plan_blackwell()
        -get_threadblock_memory_plan() TBMemoryPlan
    }
    
    class TranspilerConfig {
        +int target_cc
        +bool profiling
        +int num_consumer_wgs
        +int num_producer_wgs
        +int pipeline_stages
        +bool enable_online_softmax
    }
    
    class TranspileResult {
        +TranspileErrorType error_type
        +string code
        +size_t buf_size
        +size_t max_smem_size
        +size_t profiler_buf_size
        +vector~OutputTensorDirective~ output_directives
    }
    
    Transpiler --> TranspilerConfig
    Transpiler --> TranspileResult
```

The `generate_code()` method orchestrates the entire pipeline by calling internal resolution and planning methods before generating the final `uGraph` code.

**Sources:** [include/mirage/transpiler/transpiler.h:123-136](), [include/mirage/transpiler/structs.h:31-45](), [include/mirage/transpiler/structs.h:63-81]()

## Core Data Structures

### Tensor Metadata

The transpiler maintains metadata for device tensors (`DTensorMeta`) and shared memory tensors (`STensorMeta`):

| Structure | Key Fields | Purpose |
|-----------|------------|---------|
| `DTensorMeta` | `strides[MAX_TENSOR_DIMS]`, `innermost_dim`, `addr`, `num_phy_elems` | Device memory layout and allocation |
| `STensorMeta` | `strides[MAX_TENSOR_DIMS]`, `innermost_dim`, `swizzled_dim`, `xor_swizzle_b/m/s` | Shared memory layout and swizzling |

**Sources:** [include/mirage/transpiler/structs.h:173-203](), [include/mirage/transpiler/structs.h:207-236]()

## Transpilation Phases

### Phase 1: Metadata Resolution

The transpiler resolves metadata for all tensors, determining their physical layout and strides. This involves determining the `innermost_dim` (the dimension with stride 1) and calculating physical element counts considering alignment requirements.

The `resolve_tensor_layout()` method uses a **Z3 optimizer** to find an optimal layout that minimizes costs associated with bank conflicts and inefficient memory copies. For details on how Z3 is used to resolve these constraints, see [Memory Layout Optimization](#4.3).

**Sources:** [src/transpiler/resolve_tensor_layout.cc:121-197](), [src/transpiler/resolve_tensor_layout.cc:78-115]()

### Phase 2: Fusion Analysis

The `resolve_tb_fusion()` method analyzes which threadblock operators can be fused together to reduce shared memory traffic. Fusion chains group consecutive operations that can share accumulator storage or be computed in a single memory transaction.

**Sources:** [include/mirage/transpiler/transpiler.h:67-75]()

### Phase 3: Memory Planning

Device memory is planned via `plan_dtensor_memory()`, while shared memory is allocated using online memory allocation algorithms. The `get_threadblock_memory_plan()` method evaluates multiple heuristics (such as `FirstFitMemoryPlanner`) to minimize peak memory usage. For details on these algorithms, see [Memory Layout Optimization](#4.3).

**Sources:** [include/mirage/transpiler/transpiler.h:78-79](), [src/transpiler/plan_stensor_memory.cc:184-196]()

### Phase 4: Swizzling Optimization

For Hopper and Blackwell architectures, the transpiler applies XOR-based swizzling to avoid shared memory bank conflicts. The swizzling parameters follow the CuTe `Swizzle<B, M, S>` pattern, where parameters like `xor_swizzle_b` determine the swizzle width based on the dimension size.

**Sources:** [src/transpiler/transpiler_tb.cc:83-96](), [include/mirage/transpiler/transpiler.h:92-102]()

### Phase 5: Code Generation

The final phase generates CUDA code for each operator type. Specialized handling is provided for `KN_CUSTOMIZED_OP`, which invokes the threadblock-level transpiler to generate fine-grained kernels. The `CodeKeeper` class is used to emit formatted CUDA code with smart indentation. For details on the generation of `__global__` functions and launch logic, see [CUDA Code Generation](#4.2).

**Sources:** [src/transpiler/transpiler_kn.cc:151-190](), [include/mirage/transpiler/utils.h:120-186]()

## Alternative Backends

Beyond the standard CUDA generator, Mirage supports graph rewriting for specialized operations like online softmax before final code generation.

For details on architecture-specific generators and alternative backends, see [CUDA Code Generation](#4.2) and [Triton and NKI Transpilers](#4.4).

**Sources:** [src/transpiler/transpile.cc:101-182]() (Context for graph rewriting prior to backend-specific generation).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-en · page 2 TensorIR System · fetched 2026-11-18 -->

# TensorIR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_tensor_program/case_study.md](chapter_tensor_program/case_study.md)
- [chapter_tensor_program/index.md](chapter_tensor_program/index.md)

</details>



TensorIR is the low-level tensor program representation that forms the optimization engine of the MLC (Machine Learning Compiler) system. It provides abstractions for representing tensor computations as loops, blocks, and memory operations, along with a transformation system for hardware-specific optimization. TensorIR operates at the primitive tensor function level, handling the final stages of compilation before code generation.

For information about high-level graph representations, see [End-to-End Compilation](#3). For automatic optimization strategies, see [Optimization Systems](#4).

## System Architecture

TensorIR operates as the low-level compilation layer in MLC, transforming high-level tensor operations into optimized hardware-specific code.

**TensorIR System Architecture**

```mermaid
graph TB
    subgraph "TensorIR Core System"
        IRModule["IRModule<br/>Function Container"]
        PrimFunc["T.prim_func<br/>Primitive Functions"]
        
        subgraph "Program Representation"
            TensorAST["TensorIR AST<br/>Loops & Blocks"]
            BufferSystem["T.Buffer<br/>Memory Management"]
            BlockSystem["T.block<br/>Computation Units"]
        end
        
        subgraph "Transformation Engine" 
            Schedule["tvm.tir.Schedule<br/>Transformation API"]
            Primitives["Schedule Primitives<br/>split, fuse, reorder, parallel"]
        end
        
        subgraph "Code Generation"
            BuildSystem["tvm.build<br/>Target Compilation"]
            RuntimeModule["runtime.Module<br/>Executable Functions"]
        end
    end
    
    subgraph "Input Sources"
        TVMScript["TVMScript<br/>Direct Implementation"]
        TensorExpr["te.create_prim_func<br/>Generated from TE"]
        Transformations["Graph Transformations<br/>From Relax IR"]
    end
    
    subgraph "Hardware Targets"
        LLVM["LLVM Target<br/>CPU Backend"]
        CUDA["CUDA Target<br/>GPU Backend"] 
        ROCm["ROCm Target<br/>AMD GPU"]
    end
    
    TVMScript --> IRModule
    TensorExpr --> IRModule  
    Transformations --> IRModule
    
    IRModule --> PrimFunc
    PrimFunc --> TensorAST
    PrimFunc --> BufferSystem
    TensorAST --> BlockSystem
    
    BlockSystem --> Schedule
    Schedule --> Primitives
    Schedule --> BuildSystem
    
    BuildSystem --> LLVM
    BuildSystem --> CUDA
    BuildSystem --> ROCm
    BuildSystem --> RuntimeModule
```

*Sources: [chapter_tensor_program/case_study.md:22-341]()*

## Program Representation

TensorIR represents tensor computations through several key abstractions that capture both the computation pattern and optimization opportunities.

### IRModule and Primitive Functions

The `IRModule` serves as the container for tensor functions, while `T.prim_func` defines individual primitive operations.

**TensorIR Function Structure**

```mermaid
graph TB
    subgraph "IRModule Structure"
        IRMod["@tvm.script.ir_module<br/>class MyModule"]
        
        subgraph "Function Definition"
            PrimFunc["@T.prim_func<br/>def mm_relu"]
            FuncAttr["T.func_attr<br/>global_symbol, tir.noalias"]
            
            subgraph "Parameters"
                BufferA["A: T.Buffer((128, 128), 'float32')"]
                BufferB["B: T.Buffer((128, 128), 'float32')"]
                BufferC["C: T.Buffer((128, 128), 'float32')"]
            end
            
            subgraph "Memory Allocation"
                AllocBuffer["Y = T.alloc_buffer((128, 128), dtype='float32')"]
            end
            
            subgraph "Computation"
                LoopNest["for i, j, k in T.grid(128, 128, 128)"]
                Block["with T.block('Y')"]
                BlockAxes["vi, vj, vk = T.axis.remap('SSR', [i, j, k])"]
            end
        end
    end
    
    IRMod --> PrimFunc
    PrimFunc --> FuncAttr
    PrimFunc --> BufferA
    PrimFunc --> BufferB  
    PrimFunc --> BufferC
    PrimFunc --> AllocBuffer
    PrimFunc --> LoopNest
    LoopNest --> Block
    Block --> BlockAxes
```

*Sources: [chapter_tensor_program/case_study.md:97-119](), [chapter_tensor_program/case_study.md:127-151]()*

### Blocks and Axis Properties

TensorIR blocks are the fundamental computation units, containing axis declarations that describe iteration properties and dependencies.

| Axis Type | Property | Description | Code Example |
|-----------|----------|-------------|--------------|
| Spatial | `T.axis.spatial` | Independent computation points | `vi = T.axis.spatial(128, i)` |
| Reduce | `T.axis.reduce` | Reduction over specified dimension | `vk = T.axis.reduce(128, k)` |
| Remap | `T.axis.remap` | Shorthand for multiple axes | `vi, vj, vk = T.axis.remap("SSR", [i, j, k])` |

**Block Axis Properties and Dependencies**

```mermaid
graph LR
    subgraph "Block Y Computation"
        BlockY["T.block('Y')"]
        
        subgraph "Axis Declarations"
            SpatialI["vi = T.axis.spatial(128, i)<br/>Independent Row"]
            SpatialJ["vj = T.axis.spatial(128, j)<br/>Independent Column"] 
            ReduceK["vk = T.axis.reduce(128, k)<br/>Reduction Dimension"]
        end
        
        subgraph "Memory Access Pattern"
            ReadA["A[vi, vk]<br/>Row Access"]
            ReadB["B[vk, vj]<br/>Column Access"]
            WriteY["Y[vi, vj]<br/>Output Point"]
        end
        
        subgraph "Computation"
            Init["T.init(): Y[vi, vj] = 0"]
            Update["Y[vi, vj] += A[vi, vk] * B[vk, vj]"]
        end
    end
    
    BlockY --> SpatialI
    BlockY --> SpatialJ
    BlockY --> ReduceK
    
    SpatialI --> ReadA
    ReduceK --> ReadA
    ReduceK --> ReadB
    SpatialJ --> ReadB
    SpatialI --> WriteY
    SpatialJ --> WriteY
    
    ReadA --> Update
    ReadB --> Update
    Init --> Update
    Update --> WriteY
```

*Sources: [chapter_tensor_program/case_study.md:167-238](), [chapter_tensor_program/case_study.md:240-253]()*

## Transformation System

TensorIR provides a programmatic transformation system through the `tvm.tir.Schedule` API, enabling automated code optimization without manual rewriting.

### Schedule API Operations

The transformation system operates through schedule primitives that modify loop structure and computation ordering:

```mermaid
graph TB
    subgraph "Schedule Transformation Flow"
        OriginalModule["Original IRModule"]
        Schedule["sch = tvm.tir.Schedule(module)"]
        
        subgraph "Block and Loop Access"
            GetBlock["block_Y = sch.get_block('Y', func_name='mm_relu')"]
            GetLoops["i, j, k = sch.get_loops(block_Y)"]
        end
        
        subgraph "Transformation Primitives"
            Split["j0, j1 = sch.split(j, factors=[None, 4])"]
            Reorder["sch.reorder(j0, k, j1)"]
            ComputeAt["sch.reverse_compute_at(block_C, j0)"]
            Decompose["sch.decompose_reduction(block_Y, k)"]
        end
        
        subgraph "Result"
            TransformedModule["sch.mod<br/>Transformed IRModule"]
        end
    end
    
    OriginalModule --> Schedule
    Schedule --> GetBlock
    GetBlock --> GetLoops
    GetLoops --> Split
    Split --> Reorder
    Reorder --> ComputeAt
    ComputeAt --> Decompose
    Decompose --> TransformedModule
```

*Sources: [chapter_tensor_program/case_study.md:384-436]()*

### Transformation Examples

Key transformation primitives available in the Schedule API:

| Primitive | Function | Effect |
|-----------|----------|--------|
| `split` | `sch.split(loop, factors)` | Divides loop into multiple nested loops |
| `reorder` | `sch.reorder(loop1, loop2, ...)` | Changes loop execution order |
| `reverse_compute_at` | `sch.reverse_compute_at(block, loop)` | Moves computation into specified loop scope |
| `decompose_reduction` | `sch.decompose_reduction(block, axis)` | Separates initialization from reduction update |
| `parallel` | `sch.parallel(loop)` | Marks loop for parallel execution |
| `fuse` | `sch.fuse(loop1, loop2)` | Combines multiple loops into single loop |

*Sources: [chapter_tensor_program/case_study.md:398-436]()*

## Code Generation and Execution

TensorIR programs are compiled to executable code through the `tvm.build` system, which generates hardware-specific implementations.

**Build and Execution Pipeline**

```mermaid
graph TB
    subgraph "TensorIR to Executable"
        IRModule["IRModule<br/>TensorIR Program"]
        BuildTarget["tvm.build(module, target)"]
        
        subgraph "Target Specifications"
            LLVMTarget["target='llvm'<br/>CPU Native"]
            CUDATarget["target='cuda'<br/>NVIDIA GPU"]
            ROCmTarget["target='rocm'<br/>AMD GPU"]
        end
        
        subgraph "Runtime System"
            RuntimeLib["runtime.Module<br/>Compiled Functions"]
            NDArrays["tvm.nd.array<br/>Input/Output Tensors"]
            Execution["func_mm_relu(a_nd, b_nd, c_nd)"]
        end
        
        subgraph "Performance Analysis"
            TimeEvaluator["rt_lib.time_evaluator<br/>Benchmarking"]
            Results["Performance Metrics"]
        end
    end
    
    IRModule --> BuildTarget
    BuildTarget --> LLVMTarget
    BuildTarget --> CUDATarget
    BuildTarget --> ROCmTarget
    
    LLVMTarget --> RuntimeLib
    CUDATarget --> RuntimeLib
    ROCmTarget --> RuntimeLib
    
    RuntimeLib --> NDArrays
    NDArrays --> Execution
    Execution --> TimeEvaluator
    TimeEvaluator --> Results
```

*Sources: [chapter_tensor_program/case_study.md:474-515]()*

## Integration with MLC Pipeline

TensorIR serves as the optimization backend in the MLC compilation pipeline, receiving input from multiple sources and generating optimized code for various hardware targets.

**TensorIR Integration in MLC**

```mermaid
graph TB
    subgraph "Input Sources"
        TVMScriptInput["TVMScript Direct<br/>Manual Implementation"]
        TEGeneration["Tensor Expression<br/>te.create_prim_func"]
        RelaxLowering["Relax IR Lowering<br/>Graph to TensorIR"]
        ExternalFrameworks["Framework Integration<br/>PyTorch, TensorFlow"]
    end
    
    subgraph "TensorIR Processing"
        IRModuleContainer["IRModule<br/>Function Container"]
        ScheduleTransforms["tvm.tir.Schedule<br/>Optimization Transforms"]
        
        subgraph "Optimization Layers"
            ManualScheduling["Manual Scheduling<br/>Expert Knowledge"]
            AutoScheduling["MetaSchedule<br/>Automated Search"]
            GPUOptimization["GPU Acceleration<br/>Tensorization & Memory"]
        end
    end
    
    subgraph "Output Targets"
        CPUCodegen["LLVM Backend<br/>CPU Optimization"]
        GPUCodegen["CUDA/ROCm Backend<br/>GPU Optimization"]
        RuntimeExecution["Runtime.Module<br/>Executable Functions"]
    end
    
    TVMScriptInput --> IRModuleContainer
    TEGeneration --> IRModuleContainer
    RelaxLowering --> IRModuleContainer
    ExternalFrameworks --> RelaxLowering
    
    IRModuleContainer --> ScheduleTransforms
    ScheduleTransforms --> ManualScheduling
    ScheduleTransforms --> AutoScheduling
    ScheduleTransforms --> GPUOptimization
    
    ManualScheduling --> CPUCodegen
    AutoScheduling --> CPUCodegen
    GPUOptimization --> GPUCodegen
    
    CPUCodegen --> RuntimeExecution
    GPUCodegen --> RuntimeExecution
```

*Sources: [chapter_tensor_program/case_study.md:567-612](), [chapter_tensor_program/case_study.md:614-630]()*

## Creation Methods

TensorIR functions can be created through multiple approaches depending on the use case and abstraction level:

### TVMScript Direct Implementation
Direct writing of TensorIR using the TVMScript domain-specific language embedded in Python AST.

### Tensor Expression Generation
Higher-level tensor expression API that generates TensorIR through `te.create_prim_func()`.

### Transformation Results
TensorIR functions created as results of graph-level transformations and lowering from Relax IR.

*Sources: [chapter_tensor_program/case_study.md:567-612]()*

---


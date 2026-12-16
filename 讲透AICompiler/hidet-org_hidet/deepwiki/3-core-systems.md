<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 3 Core Systems · fetched 2026-11-17 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/__init__.py](python/hidet/__init__.py)
- [python/hidet/ffi/__init__.py](python/hidet/ffi/__init__.py)
- [python/hidet/graph/frontend/torch/__init__.py](python/hidet/graph/frontend/torch/__init__.py)
- [python/hidet/graph/frontend/torch/dynamo_backends.py](python/hidet/graph/frontend/torch/dynamo_backends.py)
- [python/hidet/graph/nn/convolutions.py](python/hidet/graph/nn/convolutions.py)
- [python/hidet/option.py](python/hidet/option.py)
- [python/hidet/runtime/compiled_graph.py](python/hidet/runtime/compiled_graph.py)
- [python/hidet/runtime/compiled_task.py](python/hidet/runtime/compiled_task.py)
- [python/hidet/runtime/storage.py](python/hidet/runtime/storage.py)
- [python/hidet/runtime/utils/dispatch_table.py](python/hidet/runtime/utils/dispatch_table.py)
- [tests/operators_core/test_inplace_operator.py](tests/operators_core/test_inplace_operator.py)
- [tests/runtime/test_dispatch_table.py](tests/runtime/test_dispatch_table.py)

</details>



This document provides an overview of the fundamental systems that form the foundation of Hidet's architecture. These core systems handle configuration management, runtime execution, memory allocation, and performance optimization across the entire framework.

For information about graph construction and optimization, see [Graph System](#3.2). For details about the intermediate representation, see [Intermediate Representation](#3.3). For frontend integration specifics, see [Frontend Integration](#2).

## Overview

Hidet's core systems provide the essential infrastructure that supports all higher-level functionality. The core systems work together to manage configuration, execute compiled code, optimize memory usage, and dispatch to the best performing kernels at runtime.

### Core System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        OR["OptionRegistry"]
        OC["OptionContext"]
        ENV["Environment Variables"]
    end
    
    subgraph "Runtime Execution Layer"
        CG["CompiledGraph"]
        CT["CompiledTask"]
        CM["CompiledModule"]
        CF["CompiledFunction"]
    end
    
    subgraph "Memory Management Layer"
        ST["Storage"]
        MP["MemoryPool"]
        API["MemoryAPI (CUDA/CPU/HIP)"]
    end
    
    subgraph "Performance Optimization Layer"
        DT["DispatchTable"]
        IDT["IntervalsDispachTable"]
        PDT["PointsDispachTable"]
        GDT["GraphIntervalDispatchTable"]
    end
    
    subgraph "FFI Layer"
        RA["RuntimeAPI"]
        SL["SharedLibrary"]
        ARR["Array"]
    end
    
    OR --> OC
    ENV --> OC
    OC --> CG
    OC --> CT
    
    CG --> CT
    CT --> CM
    CM --> CF
    
    CG --> ST
    CT --> ST
    ST --> MP
    MP --> API
    
    CT --> DT
    CG --> GDT
    DT --> IDT
    DT --> PDT
    
    CF --> RA
    CM --> SL
    ST --> ARR
    
    style OR fill:#f9f9f9
    style CG fill:#f9f9f9
    style ST fill:#f9f9f9
    style DT fill:#f9f9f9
```

Sources: [python/hidet/option.py:20-150](), [python/hidet/runtime/compiled_graph.py:72-148](), [python/hidet/runtime/compiled_task.py:42-76](), [python/hidet/runtime/storage.py:159-202](), [python/hidet/runtime/utils/dispatch_table.py:32-74](), [python/hidet/ffi/__init__.py:12-20]()

## Configuration System

The configuration system provides centralized management of runtime options and settings through a hierarchical context system. It handles everything from compilation settings to runtime behavior control.

### Configuration Architecture

```mermaid
graph TD
    subgraph "Option Registration"
        OR["OptionRegistry"]
        RH["register_hidet_options()"]
        DEF["Default Values"]
    end
    
    subgraph "Option Context Stack"
        GC["Global Context"]
        UC["User Context"]
        TC["Temporary Context"]
    end
    
    subgraph "Configuration Sources"
        TOML["hidet.toml"]
        ENV_VAR["Environment Variables"]
        API["Python API"]
    end
    
    subgraph "Key Option Categories"
        COMP["Compilation Options"]
        RT["Runtime Options"]
        DBG["Debug Options"]
        CACHE["Cache Options"]
    end
    
    RH --> OR
    OR --> DEF
    
    TOML --> GC
    ENV_VAR --> GC
    API --> UC
    UC --> TC
    
    GC --> UC
    
    OR --> COMP
    OR --> RT
    OR --> DBG
    OR --> CACHE
    
    UC --> COMP
    UC --> RT
    UC --> DBG
    UC --> CACHE
```

The `OptionRegistry` class maintains a global registry of all available options, each with validation rules, default values, and environment variable mappings. The `OptionContext` implements a stack-based scoping system that allows temporary option overrides.

Key configuration categories include:
- **Compilation**: `search_space`, `parallel_build`, `cache_operator`
- **Runtime**: `execution_mode`, `runtime_check`, `parallel_k`
- **Debug**: `debug_enable_var_id`, `debug_show_var_id`, `debug_dump_graph_visual`
- **Cache**: `cache_dir`, `save_lower_ir`, `debug_cache_tuning`

Sources: [python/hidet/option.py:20-51](), [python/hidet/option.py:432-485](), [python/hidet/option.py:152-430]()

## Runtime System

The runtime system executes compiled graphs and tasks, managing the flow from high-level operations to low-level kernel execution. It provides both interpreted and compiled execution paths with automatic optimization.

### Runtime Execution Flow

```mermaid
graph LR
    subgraph "Graph Level"
        CG["CompiledGraph"]
        GMD["GraphMetaData"]
        GE["GraphExecution"]
    end
    
    subgraph "Task Level"
        CT["CompiledTask"]
        TMD["TaskMetaData"]
        CAND["Candidates[]"]
    end
    
    subgraph "Module Level"
        CM["CompiledModule"]
        CF["CompiledFunction"]
        SL["SharedLibrary"]
    end
    
    subgraph "Execution Paths"
        FP["Fast Path (_run_fast_path)"]
        SP["Slow Path (_run_slow_path)"]
        INTERP["Interpreted Execution"]
    end
    
    CG --> GMD
    CG --> GE
    CG --> CT
    
    CT --> TMD
    CT --> CAND
    CT --> CM
    
    CM --> CF
    CM --> SL
    
    CG --> FP
    CG --> SP
    SP --> INTERP
    
    FP --> CT
    SP --> CT
    CT --> CF
```

The `CompiledGraph` serves as the main entry point for execution, containing metadata about inputs/outputs and an execution plan. It maintains two execution paths:

- **Fast Path**: Direct kernel dispatch using pre-compiled kernel arrays
- **Slow Path**: Interpreted execution that benchmarks and records optimal kernels

Each `CompiledTask` manages multiple candidate implementations and uses dispatch tables to select the best performer for given input shapes.

Sources: [python/hidet/runtime/compiled_graph.py:72-148](), [python/hidet/runtime/compiled_graph.py:336-404](), [python/hidet/runtime/compiled_task.py:42-99](), [python/hidet/runtime/compiled_task.py:175-207]()

## Memory Management

The memory management system provides efficient allocation and deallocation across different device types with automatic pooling and garbage collection integration.

### Memory Management Architecture

```mermaid
graph TB
    subgraph "Storage Interface"
        ST["Storage"]
        NEW["Storage.new()"]
        CONV["Storage._convert()"]
    end
    
    subgraph "Memory Pools"
        DMP["DeviceMemoryPools"]
        MP["MemoryPool"]
        BLOCK["Block Management"]
    end
    
    subgraph "Device APIs"
        CUDA_API["CudaMemoryAPI"]
        CPU_API["CpuMemoryAPI"]
        HIP_API["HipMemoryAPI"]
        HOST_API["CUDAHostMemoryAPI"]
    end
    
    subgraph "Low-level Operations"
        MALLOC["malloc()"]
        FREE["free()"]
        MEMCPY["memcpy()"]
        SYNC["synchronize()"]
    end
    
    ST --> NEW
    ST --> CONV
    NEW --> DMP
    DMP --> MP
    MP --> BLOCK
    
    MP --> CUDA_API
    MP --> CPU_API
    MP --> HIP_API
    MP --> HOST_API
    
    CUDA_API --> MALLOC
    CUDA_API --> FREE
    CONV --> MEMCPY
    MP --> SYNC
```

The `Storage` class provides a unified interface for memory management across devices. Memory is allocated through device-specific `MemoryPool` instances that implement block-based allocation with automatic cleanup. The system supports:

- **Cross-device transfers**: Automatic peer-to-peer and host-device copying
- **Memory pooling**: Block-based allocation with configurable reserve limits
- **Async operations**: Non-blocking memory operations with stream support
- **Device abstraction**: Unified API across CUDA, HIP, and CPU backends

Sources: [python/hidet/runtime/storage.py:159-377](), [python/hidet/runtime/storage.py:379-451](), [python/hidet/runtime/storage.py:467-533]()

## Dispatch Table System

The dispatch table system optimizes runtime performance by caching the best kernel implementations for different input configurations, reducing the need for repeated benchmarking.

### Dispatch Table Types and Selection

```mermaid
graph TD
    subgraph "Dispatch Table Selection"
        BASE["DispatchTable (Base)"]
        DECISION{"Dynamic Dimensions?"}
        SINGLE{"Single Dimension?"}
    end
    
    subgraph "Static Dispatch"
        PDT["PointsDispachTable"]
        STATIC_CACHE["Static Key-Value Cache"]
        BENCH["Benchmark on Miss"]
    end
    
    subgraph "Dynamic Dispatch (Single Dim)"
        IDT["IntervalsDispachTable"]
        INTERVALS["Interval Splitting"]
        RANGE_LOOKUP["Range-based Lookup"]
    end
    
    subgraph "Graph-level Dispatch"
        GDT["GraphIntervalDispatchTable"]
        KERNEL_ARRAYS["Prebuilt Kernel Arrays"]
        FAST_LOOKUP["Direct Index Lookup"]
    end
    
    BASE --> DECISION
    DECISION -->|No| PDT
    DECISION -->|Yes| SINGLE
    SINGLE -->|Yes| IDT
    SINGLE -->|Multiple| PDT
    
    PDT --> STATIC_CACHE
    PDT --> BENCH
    
    IDT --> INTERVALS
    IDT --> RANGE_LOOKUP
    
    GDT --> KERNEL_ARRAYS
    GDT --> FAST_LOOKUP
```

The dispatch system uses three main strategies:

1. **PointsDispachTable**: Maps exact symbol value tuples to best candidates, used for static shapes or multiple dynamic dimensions
2. **IntervalsDispachTable**: Splits dynamic range into intervals, each assigned a best candidate, used for single dynamic dimensions  
3. **GraphIntervalDispatchTable**: Pre-builds kernel arrays for graph-level execution with direct integer indexing

Each approach optimizes for different scenarios:
- Points tables handle arbitrary combinations of dynamic values
- Interval tables optimize for single-dimension scaling patterns
- Graph tables provide fastest lookup for compiled graph execution

Sources: [python/hidet/runtime/utils/dispatch_table.py:32-74](), [python/hidet/runtime/utils/dispatch_table.py:121-234](), [python/hidet/runtime/utils/dispatch_table.py:401-488](), [python/hidet/runtime/utils/dispatch_table.py:491-588]()

## Integration Points

The core systems integrate with higher-level Hidet components through well-defined interfaces that maintain separation of concerns while enabling efficient data flow.

### System Integration Flow

```mermaid
graph LR
    subgraph "Frontend Layer"
        TORCH["PyTorch Frontend"]
        ONNX["ONNX Frontend"]
    end
    
    subgraph "Graph Layer"
        FG["FlowGraph"]
        OPT["Graph Optimization"]
    end
    
    subgraph "Core Systems Integration"
        CFG["Configuration"]
        RT["Runtime"]
        MEM["Memory"]
        DISP["Dispatch"]
    end
    
    subgraph "Backend Layer"
        CUDA["CUDA Backend"]
        CPU["CPU Backend"]
        HIP["HIP Backend"]
    end
    
    TORCH --> FG
    ONNX --> FG
    FG --> OPT
    
    OPT --> CFG
    OPT --> RT
    RT --> MEM
    RT --> DISP
    
    RT --> CUDA
    RT --> CPU
    RT --> HIP
    
    CFG -.-> RT
    CFG -.-> MEM
    CFG -.-> DISP
```

Key integration patterns:

- **Configuration Propagation**: Options flow from user APIs through core systems to backend implementations
- **Memory Abstraction**: Storage interface hides device-specific details from higher layers
- **Runtime Dispatch**: Compiled graphs and tasks coordinate through dispatch tables for optimal performance
- **Error Handling**: Runtime checks and validation occur at system boundaries with configurable strictness

The core systems maintain loose coupling through dependency injection and interface-based design, allowing individual components to be tested and optimized independently while ensuring cohesive operation.

Sources: [python/hidet/graph/frontend/torch/dynamo_backends.py:78-99](), [python/hidet/runtime/compiled_graph.py:450-477](), [python/hidet/option.py:432-485]()

---


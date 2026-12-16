<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/developer-guides/contributing.rst](docs/source/developer-guides/contributing.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/python_api/index.rst](docs/source/python_api/index.rst)
- [gallery/getting-started/quick-start.py](gallery/getting-started/quick-start.py)
- [gallery/how-to-guides/visualize-flow-graph.py](gallery/how-to-guides/visualize-flow-graph.py)
- [gallery/tutorials/optimize-onnx-model.py.backup](gallery/tutorials/optimize-onnx-model.py.backup)
- [gallery/tutorials/optimize-pytorch-model.py.backup](gallery/tutorials/optimize-pytorch-model.py.backup)
- [python/hidet/__init__.py](python/hidet/__init__.py)
- [python/hidet/cuda/device.py](python/hidet/cuda/device.py)
- [python/hidet/cuda/event.py](python/hidet/cuda/event.py)
- [python/hidet/cuda/graph.py](python/hidet/cuda/graph.py)
- [python/hidet/cuda/memory.py](python/hidet/cuda/memory.py)
- [python/hidet/cuda/stream.py](python/hidet/cuda/stream.py)
- [python/hidet/ffi/__init__.py](python/hidet/ffi/__init__.py)
- [python/hidet/runtime/storage.py](python/hidet/runtime/storage.py)

</details>



## Purpose and Scope

Hidet is an open-source deep learning compiler that transforms PyTorch and ONNX models into optimized CUDA kernels for high-performance inference on NVIDIA GPUs. This document provides a comprehensive overview of Hidet's architecture, core systems, and execution model.

The system operates through a multi-stage compilation pipeline that accepts models from popular deep learning frameworks, applies graph-level and operator-level optimizations, and generates efficient CUDA kernels. For specific details on PyTorch integration, see [PyTorch Integration](#2.1). For ONNX model support, see [ONNX Integration](#2.2).

## System Architecture

Hidet's architecture consists of several interconnected systems that transform high-level model definitions into optimized GPU execution:

### Core System Components

```mermaid
graph TB
    subgraph "Frontend Layer"
        TorchFE["torch.compile backend<br/>hidet.graph.frontend.torch"]
        ONNXFE["ONNX loader<br/>hidet.graph.frontend.onnx"]
    end
    
    subgraph "Graph Representation"
        FlowGraph["FlowGraph<br/>hidet.graph.FlowGraph"]
        Tensor["Tensor<br/>hidet.Tensor"]
        Operator["Operator<br/>hidet.graph.Operator"]
    end
    
    subgraph "IR System"
        HIR["Hidet IR<br/>hidet.ir"]
        Task["Task<br/>hidet.ir.Task"]
        PassSystem["Pass System<br/>hidet.ir.transforms"]
    end
    
    subgraph "Runtime System"
        CompiledGraph["CompiledGraph<br/>hidet.runtime.compiled_graph"]
        Storage["Storage<br/>hidet.runtime.storage"]
        Device["Device<br/>hidet.runtime.device"]
    end
    
    subgraph "CUDA Backend"
        CudaGraph["CudaGraph<br/>hidet.cuda.graph"]
        Stream["Stream<br/>hidet.cuda.stream"]
        Memory["Memory API<br/>hidet.cuda.memory"]
    end
    
    subgraph "Configuration"
        Option["Option System<br/>hidet.option"]
        DynamoConfig["DynamoConfig<br/>hidet.torch.dynamo_config"]
    end
    
    TorchFE --> FlowGraph
    ONNXFE --> FlowGraph
    FlowGraph --> HIR
    HIR --> Task
    Task --> CompiledGraph
    CompiledGraph --> CudaGraph
    CudaGraph --> Stream
    CudaGraph --> Memory
    
    Option --> CompiledGraph
    DynamoConfig --> TorchFE
    
    FlowGraph -.-> Tensor
    FlowGraph -.-> Operator
    CompiledGraph -.-> Storage
    CompiledGraph -.-> Device
```

Sources: [python/hidet/__init__.py:15-53](), [python/hidet/graph/frontend/torch/__init__.py](), [python/hidet/runtime/compiled_graph.py](), [python/hidet/cuda/graph.py:87-251]()

### Compilation Pipeline Flow

```mermaid
graph LR
    subgraph "Input"
        PyTorchModel["torch.nn.Module"]
        ONNXModel["ONNX Model File"]
    end
    
    subgraph "Frontend Processing"
        TorchCompile["torch.compile<br/>backend='hidet'"]
        ONNXLoader["hidet.graph.frontend.from_onnx"]
        SymbolicExecution["Symbolic Execution<br/>hidet.symbol_like"]
    end
    
    subgraph "Graph Construction"
        TraceFrom["hidet.trace_from"]
        FlowGraphOpt["hidet.graph.optimize"]
        GraphPassSystem["Graph Pass System"]
    end
    
    subgraph "Code Generation"
        TaskBuilding["Task Building<br/>hidet.ir.build_task"]
        IRPasses["IR Pass System<br/>hidet.ir.transforms"]
        CodeGen["Code Generation<br/>hidet.backend"]
    end
    
    subgraph "Execution"
        CompGraph["CompiledGraph.create"]
        CudaGraphCreate["FlowGraph.cuda_graph"]
        KernelExecution["CUDA Kernel Launch"]
    end
    
    PyTorchModel --> TorchCompile
    ONNXModel --> ONNXLoader
    TorchCompile --> SymbolicExecution
    ONNXLoader --> SymbolicExecution
    SymbolicExecution --> TraceFrom
    TraceFrom --> FlowGraphOpt
    FlowGraphOpt --> GraphPassSystem
    GraphPassSystem --> TaskBuilding
    TaskBuilding --> IRPasses
    IRPasses --> CodeGen
    CodeGen --> CompGraph
    CompGraph --> CudaGraphCreate
    CudaGraphCreate --> KernelExecution
```

Sources: [gallery/getting-started/quick-start.py:152-206](), [gallery/tutorials/optimize-onnx-model.py.backup:88-125](), [python/hidet/cuda/graph.py:106-142]()

## Key System Components

### Graph System

The `FlowGraph` class serves as the central representation for computation graphs in Hidet. It manages the dataflow between operators and provides the foundation for graph-level optimizations.

```mermaid
graph TB
    subgraph "Graph Construction"
        SymbolTensor["hidet.symbol_like<br/>Creates symbolic tensors"]
        TraceFrom["hidet.trace_from<br/>Builds FlowGraph from outputs"]
        GraphOps["Graph Operations<br/>hidet.ops.*"]
    end
    
    subgraph "FlowGraph Structure"
        FG["FlowGraph"]
        Inputs["Input Tensors<br/>graph.inputs"]
        Outputs["Output Tensors<br/>graph.outputs"]
        Ops["Operators<br/>graph.nodes"]
    end
    
    subgraph "Optimization"
        PassContext["hidet.graph.PassContext"]
        GraphOptimize["hidet.graph.optimize"]
        FusionPasses["Operator Fusion"]
    end
    
    SymbolTensor --> GraphOps
    GraphOps --> TraceFrom
    TraceFrom --> FG
    FG -.-> Inputs
    FG -.-> Outputs  
    FG -.-> Ops
    FG --> PassContext
    PassContext --> GraphOptimize
    GraphOptimize --> FusionPasses
```

Sources: [gallery/getting-started/quick-start.py:143-191](), [python/hidet/graph/flow_graph.py](), [gallery/how-to-guides/visualize-flow-graph.py:64-116]()

### Runtime and Memory Management

Hidet implements sophisticated memory management through its `Storage` and `MemoryPool` systems, supporting both synchronous and asynchronous CUDA operations.

```mermaid
graph TB
    subgraph "Memory Management"
        Storage["Storage<br/>hidet.runtime.storage.Storage"]
        MemoryPool["MemoryPool<br/>Block-based allocation"]
        MemoryAPI["CudaMemoryAPI<br/>Device-specific allocation"]
    end
    
    subgraph "Device Management"
        Device["Device<br/>hidet.runtime.device.Device"]
        CudaDevice["CUDA Device Context<br/>hidet.cuda.device"]
        StreamMgmt["Stream Management<br/>hidet.cuda.stream"]
    end
    
    subgraph "Execution Context"
        CompiledGraph["CompiledGraph<br/>Cached kernel execution"]
        CudaGraph["CudaGraph<br/>GPU kernel graph"]
        AsyncExecution["Asynchronous Execution"]
    end
    
    Storage --> MemoryPool
    MemoryPool --> MemoryAPI
    MemoryAPI --> CudaDevice
    CudaDevice --> Device
    
    CompiledGraph --> CudaGraph
    CudaGraph --> StreamMgmt
    StreamMgmt --> AsyncExecution
    
    Storage -.-> CompiledGraph
    Device -.-> CompiledGraph
```

Sources: [python/hidet/runtime/storage.py:159-377](), [python/hidet/cuda/device.py:25-142](), [python/hidet/cuda/stream.py:53-252](), [python/hidet/cuda/graph.py:87-251]()

## Compilation and Execution Model

### PyTorch Integration Workflow

Hidet integrates with PyTorch through the `torch.compile` mechanism, providing a seamless backend for model optimization:

```python
# Standard PyTorch integration pattern
model_opt = torch.compile(model, backend='hidet')
```

The integration process involves several key steps managed by the `DynamoConfig` system, which allows fine-tuning of compilation behavior including search space configuration and correctness checking.

### ONNX Model Processing

For ONNX models, Hidet provides direct loading and optimization capabilities:

```python
# ONNX model loading and optimization
hidet_module = hidet.graph.frontend.from_onnx(onnx_path)
graph = hidet.trace_from(hidet_module(symbolic_input))
optimized_graph = hidet.graph.optimize(graph)
```

### Configuration System

Hidet's behavior is controlled through a comprehensive configuration system based on the `Option` class, supporting both global settings and context-specific overrides:

```mermaid
graph LR
    subgraph "Configuration Hierarchy"
        GlobalOptions["hidet.option<br/>Global Settings"]
        ContextOptions["OptionContext<br/>Scoped Settings"]
        DynamoSettings["hidet.torch.dynamo_config<br/>PyTorch-specific"]
    end
    
    subgraph "Key Settings"
        SearchSpace["search_space<br/>Kernel tuning level"]
        CacheControl["cache_dir<br/>Compilation cache"]
        CudaGraph["use_cuda_graph<br/>Execution mode"]
    end
    
    GlobalOptions --> ContextOptions
    ContextOptions --> DynamoSettings
    
    ContextOptions -.-> SearchSpace
    ContextOptions -.-> CacheControl
    DynamoSettings -.-> CudaGraph
```

Sources: [python/hidet/option.py](), [gallery/getting-started/quick-start.py:67-83](), [gallery/tutorials/optimize-pytorch-model.py.backup:36-64]()

## Performance and Optimization

Hidet achieves high performance through multiple optimization layers:

1. **Graph-level optimizations**: Operator fusion, constant folding, and subgraph rewriting
2. **Operator-level optimizations**: Kernel tuning with configurable search spaces
3. **Memory optimizations**: Block-based memory pools and asynchronous allocation
4. **Execution optimizations**: CUDA graphs for reduced dispatch overhead

The system supports three search space levels for kernel optimization:
- Level 0: Default schedules (fastest compilation)
- Level 1: Small search space (balanced performance/compilation time)  
- Level 2: Large search space (best performance, longer compilation)

Sources: [README.md:11-18](), [gallery/getting-started/quick-start.py:67-83](), [python/hidet/runtime/storage.py:379-451]()

---


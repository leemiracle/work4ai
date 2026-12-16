# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/source/developer-guides/contributing.rst](docs/source/developer-guides/contributing.rst)
- [docs/source/getting-started/build-from-source.rst](docs/source/getting-started/build-from-source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/python_api/index.rst](docs/source/python_api/index.rst)
- [gallery/getting-started/quick-start.py](gallery/getting-started/quick-start.py)
- [gallery/how-to-guides/visualize-flow-graph.py](gallery/how-to-guides/visualize-flow-graph.py)
- [gallery/tutorials/optimize-onnx-model.py.backup](gallery/tutorials/optimize-onnx-model.py.backup)
- [gallery/tutorials/optimize-pytorch-model.py.backup](gallery/tutorials/optimize-pytorch-model.py.backup)
- [include/hidet/runtime/cuda/context.h](include/hidet/runtime/cuda/context.h)
- [include/hidet/runtime/torch/stream.h](include/hidet/runtime/torch/stream.h)
- [python/hidet/cuda/device.py](python/hidet/cuda/device.py)
- [python/hidet/cuda/event.py](python/hidet/cuda/event.py)
- [python/hidet/cuda/graph.py](python/hidet/cuda/graph.py)
- [python/hidet/cuda/memory.py](python/hidet/cuda/memory.py)
- [python/hidet/cuda/stream.py](python/hidet/cuda/stream.py)
- [python/hidet/version.py](python/hidet/version.py)
- [setup.py](setup.py)

</details>



This document provides installation instructions, system requirements, and first usage examples for Hidet. It covers the essential steps to get Hidet running on your system and demonstrates basic functionality through simple examples.

For detailed architecture information beyond basic usage, see [Architecture Overview](#1.2). For comprehensive PyTorch integration details, see [PyTorch Integration](#2.1).

## System Requirements

Hidet is designed for GPU-accelerated deep learning inference and has specific system requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux |
| CUDA Toolkit | 11.6+ |
| Python | 3.9+ |
| GPU | NVIDIA GPU with CUDA support |

**Installation Flow Overview**

```mermaid
graph TB
    subgraph "System Check"
        OS["Linux OS"]
        CUDA["CUDA Toolkit 11.6+"]
        PY["Python 3.9+"]
        GPU["NVIDIA GPU"]
    end
    
    subgraph "Installation Method"
        PIP["pip install hidet"]
        SOURCE["Build from Source"]
    end
    
    subgraph "Verification"
        IMPORT["import hidet"]
        COMPILE["torch.compile(backend='hidet')"]
    end
    
    OS --> PIP
    CUDA --> PIP
    PY --> PIP
    GPU --> PIP
    
    OS --> SOURCE
    CUDA --> SOURCE
    PY --> SOURCE
    GPU --> SOURCE
    
    PIP --> IMPORT
    SOURCE --> IMPORT
    IMPORT --> COMPILE
```

Sources: [README.md:15-18](), [docs/source/getting-started/build-from-source.rst:1-39]()

## Installation Methods

### Method 1: Install from PyPI (Recommended)

The simplest installation method uses pip:

```bash
pip install hidet
```

This installs the pre-built Hidet package with all necessary dependencies.

Sources: [README.md:22-26]()

### Method 2: Build from Source

For development or if you encounter issues with the pip installation:

```bash
git clone https://github.com/hidet-org/hidet
cd hidet
pip install -e .
```

The build process uses a custom `CustomBuildCommand` that:
1. Compiles C++/CMake libraries using `cmake` and `make`
2. Copies shared libraries (`libhidet_runtime.so`, `libhidet.so`) to `python/hidet/lib/`
3. Copies headers to `python/hidet/include/`

Sources: [docs/source/getting-started/build-from-source.rst:8-28](), [setup.py:8-68]()

### Installation Verification

Test your installation:

```bash
python -c "import hidet"
```

If no errors appear, Hidet is successfully installed.

Sources: [docs/source/getting-started/build-from-source.rst:32-38]()

## First Usage Examples

### Basic PyTorch Integration

The primary way to use Hidet is through PyTorch's `torch.compile` API:

```python
import torch
import hidet

# Define a PyTorch model
model = torch.hub.load('pytorch/vision:v0.6.0', 'resnet18', pretrained=True).cuda().eval()
x = torch.rand(1, 3, 224, 224).cuda()

# Compile with Hidet backend
model_opt = torch.compile(model, backend='hidet')

# Run optimized model
y = model_opt(x)
```

**PyTorch Integration Architecture**

```mermaid
graph LR
    subgraph "PyTorch Model"
        MODEL["torch.nn.Module"]
        INPUT["torch.Tensor"]
    end
    
    subgraph "Hidet Integration"
        COMPILE["torch.compile(backend='hidet')"]
        DYNAMO["torch.dynamo"]
        BACKEND["hidet backend"]
    end
    
    subgraph "Hidet Runtime"
        FLOWGRAPH["FlowGraph"]
        CUDAGRAPH["CudaGraph"]
        KERNELS["CUDA Kernels"]
    end
    
    MODEL --> COMPILE
    INPUT --> COMPILE
    COMPILE --> DYNAMO
    DYNAMO --> BACKEND
    BACKEND --> FLOWGRAPH
    FLOWGRAPH --> CUDAGRAPH
    CUDAGRAPH --> KERNELS
```

Sources: [README.md:32-48](), [gallery/getting-started/quick-start.py:36-46]()

### Direct Tensor Operations

Hidet provides its own tensor operations for more direct control:

```python
import hidet

# Create tensors
a = hidet.randn([2, 3], device='cuda')
b = hidet.randn([3, 2], device='cuda')
c = hidet.randn([2], device='cuda')

# Perform operations
d = hidet.ops.matmul(a, b)
d = d + c  # Equivalent to hidet.ops.add(d, c)
```

**Tensor Operation Flow**

```mermaid
graph TB
    subgraph "Tensor Creation"
        RANDN["hidet.randn()"]
        ZEROS["hidet.zeros()"]
        FROMTORCH["hidet.from_torch()"]
    end
    
    subgraph "Tensor Properties"
        TENSOR["hidet.Tensor"]
        DTYPE["tensor.dtype"]
        DEVICE["tensor.device"]
        SHAPE["tensor.shape"]
        STORAGE["tensor.storage"]
    end
    
    subgraph "Operations"
        MATMUL["hidet.ops.matmul()"]
        ADD["hidet.ops.add()"]
        CONV["hidet.ops.conv2d()"]
    end
    
    RANDN --> TENSOR
    ZEROS --> TENSOR
    FROMTORCH --> TENSOR
    
    TENSOR --> DTYPE
    TENSOR --> DEVICE
    TENSOR --> SHAPE
    TENSOR --> STORAGE
    
    TENSOR --> MATMUL
    TENSOR --> ADD
    TENSOR --> CONV
```

Sources: [gallery/getting-started/quick-start.py:115-134]()

### Symbolic Computation and Graph Optimization

For advanced usage, Hidet supports symbolic computation and graph optimization:

```python
# Create symbolic tensors
x_sym = hidet.symbol_like(a)
y_sym = hidet.ops.matmul(x_sym, b) + c

# Trace computation graph
graph = hidet.trace_from(y_sym)

# Optimize graph
opt_graph = hidet.graph.optimize(graph)

# Create CUDA graph for efficient execution
cuda_graph = opt_graph.cuda_graph()
outputs = cuda_graph.run([a])
```

Sources: [gallery/getting-started/quick-start.py:143-206]()

## Basic Configuration

### Search Space Configuration

Control kernel optimization intensity:

```python
# 0 - no tuning (default)
# 1 - small search space
# 2 - large search space (best performance, longer compilation)
hidet.torch.dynamo_config.search_space(2)
```

### Correctness Checking

Enable numerical correctness verification:

```python
hidet.torch.dynamo_config.correctness_report()
```

**Configuration System Overview**

```mermaid
graph TB
    subgraph "Configuration Options"
        SEARCH["search_space()"]
        CORRECT["correctness_report()"]
        CUDAGRAPH["use_cuda_graph()"]
        PRINT["print_input_graph()"]
    end
    
    subgraph "Option System"
        DYNAMO["dynamo_config"]
        OPTION["hidet.option"]
        CONTEXT["OptionContext"]
    end
    
    subgraph "Impact Areas"
        COMPILE["Compilation"]
        RUNTIME["Runtime"]
        DEBUG["Debugging"]
    end
    
    SEARCH --> DYNAMO
    CORRECT --> DYNAMO
    CUDAGRAPH --> DYNAMO
    PRINT --> DYNAMO
    
    DYNAMO --> OPTION
    OPTION --> CONTEXT
    
    CONTEXT --> COMPILE
    CONTEXT --> RUNTIME
    CONTEXT --> DEBUG
```

Sources: [gallery/getting-started/quick-start.py:67-76](), [README.md:41-44]()

## Validation and Benchmarking

### Basic Performance Comparison

```python
# Benchmark both eager and compiled models
for name, model in [('eager', model), ('hidet', model_opt)]:
    start_event = torch.cuda.Event(enable_timing=True)
    end_event = torch.cuda.Event(enable_timing=True)
    torch.cuda.synchronize()
    start_event.record()
    for _ in range(100):
        y = model(x)
    end_event.record()
    torch.cuda.synchronize()
    print(f'{name:>10}: {start_event.elapsed_time(end_event) / 100.0:.3f} ms')
```

### Correctness Verification

```python
# Check numerical accuracy
torch.testing.assert_close(actual=y1, expected=y2, rtol=2e-2, atol=2e-2)
```

Sources: [gallery/getting-started/quick-start.py:48-62]()

## Key Runtime Components

**Core Runtime Architecture**

```mermaid
graph TB
    subgraph "CUDA Infrastructure"
        DEVICE["cuda.device"]
        STREAM["cuda.stream"]
        EVENT["cuda.event"]
        MEMORY["cuda.memory"]
        GRAPH["cuda.graph"]
    end
    
    subgraph "Version Management"
        VERSION["version.py"]
        METADATA["importlib.metadata"]
    end
    
    subgraph "Build System"
        SETUP["setup.py"]
        CMAKE["CMakeLists.txt"]
        LIBS["libhidet_runtime.so<br/>libhidet.so"]
    end
    
    VERSION --> METADATA
    SETUP --> CMAKE
    CMAKE --> LIBS
    
    LIBS --> DEVICE
    LIBS --> STREAM
    LIBS --> EVENT
    LIBS --> MEMORY
    LIBS --> GRAPH
```

Sources: [python/hidet/cuda/device.py:25-142](), [python/hidet/cuda/stream.py:53-253](), [python/hidet/cuda/event.py:19-126](), [python/hidet/cuda/memory.py:19-294](), [python/hidet/cuda/graph.py:87-251](), [python/hidet/version.py:12-14](), [setup.py:16-68]()

## Next Steps

After completing this basic setup:

1. **Learn the Architecture**: Read [Architecture Overview](#1.2) to understand Hidet's compilation pipeline
2. **Explore PyTorch Integration**: See [PyTorch Integration](#2.1) for advanced torch.compile usage
3. **Configuration**: Review [Configuration System](#3.1) for optimization settings
4. **Graph Operations**: Study [Graph System](#3.2) for symbolic computation
5. **Performance Tuning**: Check [CUDA Optimizations](#5.3) for GPU-specific optimizations

The [Quick Start tutorial](gallery/getting-started/quick-start.py) provides additional examples and detailed explanations of core concepts.

Sources: [docs/source/index.rst:12-51](), [gallery/getting-started/quick-start.py:1-218]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/__init__.py](python/hidet/__init__.py)
- [python/hidet/drivers/build_graph.py](python/hidet/drivers/build_graph.py)
- [python/hidet/ffi/__init__.py](python/hidet/ffi/__init__.py)
- [python/hidet/graph/flow_graph.py](python/hidet/graph/flow_graph.py)
- [python/hidet/graph/frontend/torch/__init__.py](python/hidet/graph/frontend/torch/__init__.py)
- [python/hidet/graph/frontend/torch/dynamo_backends.py](python/hidet/graph/frontend/torch/dynamo_backends.py)
- [python/hidet/graph/impl/graph_impl.py](python/hidet/graph/impl/graph_impl.py)
- [python/hidet/graph/nn/convolutions.py](python/hidet/graph/nn/convolutions.py)
- [python/hidet/graph/ops/fusion/fused_operator.py](python/hidet/graph/ops/fusion/fused_operator.py)
- [python/hidet/graph/transforms/graph_patterns/matmul_patterns.py](python/hidet/graph/transforms/graph_patterns/matmul_patterns.py)
- [python/hidet/logging.py](python/hidet/logging.py)
- [python/hidet/option.py](python/hidet/option.py)
- [python/hidet/runtime/compiled_graph.py](python/hidet/runtime/compiled_graph.py)
- [python/hidet/runtime/compiled_task.py](python/hidet/runtime/compiled_task.py)
- [python/hidet/runtime/storage.py](python/hidet/runtime/storage.py)
- [python/hidet/runtime/utils/dispatch_table.py](python/hidet/runtime/utils/dispatch_table.py)
- [tests/cuda/test_cuda_graph.py](tests/cuda/test_cuda_graph.py)
- [tests/operators_core/test_inplace_operator.py](tests/operators_core/test_inplace_operator.py)
- [tests/runtime/test_dispatch_table.py](tests/runtime/test_dispatch_table.py)
- [tests/transforms/test_graph_rewrites.py](tests/transforms/test_graph_rewrites.py)
- [tests/unit_tests/test_vllm_hidet_compile.py](tests/unit_tests/test_vllm_hidet_compile.py)

</details>



This document provides a high-level overview of Hidet's system architecture, covering the main components and their interactions. It focuses on the structural organization of the codebase and the flow of data through the compilation and execution pipeline.

For detailed information about specific subsystems, see [Configuration System](#3.1), [Graph System](#3.2), [Intermediate Representation](#3.3), and [Runtime System](#3.4). For framework-specific integration details, see [PyTorch Integration](#2.1) and [ONNX Integration](#2.2).

## System Overview

Hidet is a deep learning compiler that transforms PyTorch models and ONNX graphs into optimized executable code. The system follows a multi-stage compilation pipeline that converts high-level model representations into device-specific kernels while maintaining compatibility with existing ML frameworks.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        PyTorch["PyTorch Frontend<br/>dynamo_backends.py"]
        ONNX["ONNX Frontend"]
        TorchCompile["torch.compile Integration<br/>hidet_backend()"]
    end

    subgraph "Graph Layer"
        FlowGraph["FlowGraph<br/>flow_graph.py"]
        GraphOpt["Graph Optimization<br/>graph_patterns/"]
        Operators["Operators<br/>ops/"]
    end

    subgraph "IR Layer"
        HidetIR["Hidet IR<br/>ir/expr.py, ir/stmt.py"]
        PassSystem["Pass System<br/>transforms/"]
        TaskDef["Task Definition<br/>ir/task.py"]
    end

    subgraph "Compilation Layer"
        TaskCompile["Task Compilation<br/>build_task.py"]
        CodeGen["Code Generation<br/>codegen/"]
        TargetCode["Target Code<br/>CUDA/CPU/HIP"]
    end

    subgraph "Runtime Layer"
        CompiledGraph["CompiledGraph<br/>compiled_graph.py"]
        CompiledTask["CompiledTask<br/>compiled_task.py"]
        DispatchTable["Dispatch Tables<br/>dispatch_table.py"]
        MemoryMgmt["Memory Management<br/>storage.py"]
    end

    subgraph "Configuration"
        OptionSystem["Option System<br/>option.py"]
    end

    PyTorch --> FlowGraph
    ONNX --> FlowGraph
    TorchCompile --> PyTorch
    
    FlowGraph --> GraphOpt
    GraphOpt --> HidetIR
    HidetIR --> PassSystem
    PassSystem --> TaskDef
    TaskDef --> TaskCompile
    TaskCompile --> CodeGen
    CodeGen --> TargetCode
    
    TargetCode --> CompiledTask
    CompiledTask --> CompiledGraph
    CompiledGraph --> DispatchTable
    CompiledGraph --> MemoryMgmt
    
    OptionSystem --> FlowGraph
    OptionSystem --> TaskCompile
    OptionSystem --> CompiledGraph
```

Sources: [python/hidet/__init__.py:1-53](), [python/hidet/graph/frontend/torch/dynamo_backends.py:1-179](), [python/hidet/graph/flow_graph.py:1-602](), [python/hidet/runtime/compiled_graph.py:1-100]()

## Core Data Flow

The compilation pipeline transforms models through several key representations:

### Compilation Pipeline Flow

```mermaid
graph LR
    subgraph "Input"
        TorchModel["torch.nn.Module"]
        OnnxModel["ONNX Model"]
    end

    subgraph "Frontend Processing"
        FXGraph["torch.fx.GraphModule"]
        Interpreter["Interpreter<br/>interpreter.py"]
        SymbolicExec["Symbolic Execution"]
    end

    subgraph "Graph Construction"
        FlowGraphBuild["FlowGraph Construction<br/>trace_from()"]
        GraphAnalysis["Graph Analysis<br/>graph_analyze()"]
        GraphNodes["Operator Nodes"]
    end

    subgraph "Optimization"
        PassContext["PassContext<br/>transforms/"]
        GraphPatterns["Graph Patterns<br/>matmul_patterns.py"]
        OperatorFusion["Operator Fusion<br/>fused_operator.py"]
    end

    subgraph "Compilation"
        TaskBuilding["Task Building<br/>build_task()"]
        IRGeneration["IR Generation"]
        CodeGeneration["Code Generation"]
    end

    subgraph "Execution"
        CompiledGraphExec["CompiledGraph.run_async()"]
        KernelDispatch["Kernel Dispatch"]
        DeviceExecution["Device Execution"]
    end

    TorchModel --> FXGraph
    OnnxModel --> Interpreter
    FXGraph --> Interpreter
    Interpreter --> SymbolicExec
    SymbolicExec --> FlowGraphBuild
    FlowGraphBuild --> GraphAnalysis
    GraphAnalysis --> GraphNodes
    
    GraphNodes --> PassContext
    PassContext --> GraphPatterns
    GraphPatterns --> OperatorFusion
    
    OperatorFusion --> TaskBuilding
    TaskBuilding --> IRGeneration
    IRGeneration --> CodeGeneration
    
    CodeGeneration --> CompiledGraphExec
    CompiledGraphExec --> KernelDispatch
    KernelDispatch --> DeviceExecution
```

Sources: [python/hidet/graph/frontend/torch/dynamo_backends.py:61-99](), [python/hidet/graph/flow_graph.py:604-628](), [python/hidet/drivers/build_graph.py:369-424]()

## Key Components

### FlowGraph System

The `FlowGraph` class serves as the primary intermediate representation for computation graphs. It maintains a list of operators (`nodes`) and tracks data dependencies between tensors.

Key responsibilities:
- **Graph Analysis**: The `update_nodes()` method performs topological sorting and dependency analysis
- **Execution**: The `forward()` method interprets the graph by executing operators in dependency order
- **Compilation**: The `build()` method triggers compilation to `CompiledGraph`

Sources: [python/hidet/graph/flow_graph.py:132-396](), [python/hidet/graph/impl/graph_impl.py:12-104]()

### CompiledGraph System

The `CompiledGraph` represents the final executable form of a computation graph:

```mermaid
graph TD
    subgraph "CompiledGraph Components"
        GraphMeta["GraphMetaData<br/>inputs, outputs, hash"]
        GraphModule["Graph Module<br/>init(), launch(), workspace"]
        CompiledTasks["CompiledTask[]<br/>Individual operators"]
        GraphExecution["GraphExecution<br/>Instruction sequence"]
        DispatchSystem["Dispatch Table<br/>Dynamic shape handling"]
    end

    subgraph "Execution Flow"
        RunAsync["run_async()"]
        UpdateSymbols["_update_symbol_dims()"]
        CheckDispatch{"Symbol dims in<br/>dispatch table?"}
        FastPath["_run_fast_path()"]
        SlowPath["_run_slow_path()"]
        CreateOutputs["_create_outputs()"]
        PrepareWorkspace["_prepare_workspace()"]
        Launch["_launch()"]
    end

    RunAsync --> UpdateSymbols
    UpdateSymbols --> CheckDispatch
    CheckDispatch -->|Yes| FastPath
    CheckDispatch -->|No| SlowPath
    FastPath --> CreateOutputs
    SlowPath --> CreateOutputs
    CreateOutputs --> PrepareWorkspace
    PrepareWorkspace --> Launch

    GraphMeta --> RunAsync
    CompiledTasks --> SlowPath
    DispatchSystem --> CheckDispatch
    GraphExecution --> SlowPath
```

Sources: [python/hidet/runtime/compiled_graph.py:72-478](), [python/hidet/runtime/compiled_task.py:42-255]()

### Configuration System

The option system provides centralized configuration management through `OptionRegistry` and `OptionContext`:

- **Global Options**: Compilation settings, cache directories, search space levels
- **Runtime Options**: Dispatch table configuration, workspace management
- **Debug Options**: IR visualization, graph dumping, verbose output

Key configuration points:
- `search_space`: Controls optimization level (0=default, 1=small, 2=large)
- `cache_operator`: Enables disk caching of compiled operators
- `parallel_build`: Controls parallel compilation
- `debug_*`: Various debugging and visualization options

Sources: [python/hidet/option.py:152-430](), [python/hidet/option.py:432-617]()

### Memory Management

The storage system handles device memory allocation and data movement:

```mermaid
graph TD
    subgraph "Storage Architecture"
        StorageClass["Storage<br/>device, addr, num_bytes"]
        MemoryAPI["MemoryAPI<br/>malloc(), free()"]
        MemoryPool["MemoryPool<br/>block_size, reserved_size"]
        DeviceAPIs["Device APIs<br/>CudaMemoryAPI<br/>CpuMemoryAPI<br/>HipMemoryAPI"]
    end

    subgraph "Memory Operations"
        Allocation["Storage.new()"]
        DeviceTransfer["cpu(), cuda(), hip()"]
        AsyncTransfer["*_async() methods"]
        MemoryPooling["Block-based pooling"]
    end

    StorageClass --> MemoryAPI
    MemoryAPI --> MemoryPool
    MemoryPool --> DeviceAPIs
    
    Allocation --> MemoryPooling
    DeviceTransfer --> AsyncTransfer
```

Sources: [python/hidet/runtime/storage.py:159-377](), [python/hidet/runtime/storage.py:379-451]()

### Dispatch Table System

The dispatch table system optimizes kernel selection for dynamic shapes:

- **PointsDispachTable**: Maps specific shape combinations to best kernels
- **IntervalsDispachTable**: Uses interval-based mapping for single dynamic dimensions
- **Benchmarking**: Automatic performance measurement and candidate selection

Sources: [python/hidet/runtime/utils/dispatch_table.py:32-74](), [python/hidet/runtime/utils/dispatch_table.py:121-200]()

## Framework Integration

### PyTorch Backend

The PyTorch integration operates through the `torch.compile` mechanism via `hidet_backend()`:

1. **Graph Capture**: Receives `torch.fx.GraphModule` from dynamo
2. **Interpretation**: Converts FX graph to Hidet operations via `Interpreter`
3. **Compilation**: Builds `FlowGraph` and compiles to `CompiledGraph`
4. **Execution**: Returns `HidetCompiledModel` for runtime execution

Key configuration options:
- `mode='max-autotune'`: Enables search_space=2 and CUDA graphs
- `mode='reduce-overhead'`: Enables CUDA graphs with minimal search
- Custom options via `options` parameter

Sources: [python/hidet/graph/frontend/torch/dynamo_backends.py:144-176](), [python/hidet/graph/frontend/torch/__init__.py:18-49]()

## Compilation Targets

Hidet supports multiple compilation targets through a unified interface:

- **CUDA**: Primary GPU target with extensive optimizations
- **CPU**: x86-64 target for CPU execution  
- **HIP**: AMD GPU target with ROCm support

Each target implements device-specific memory management, kernel generation, and runtime support.

Sources: [python/hidet/option.py:323-357](), [python/hidet/runtime/storage.py:57-156]()

# Architecture Overview

This document provides a high-level overview of Hidet's system architecture, covering the main components and their interactions. It focuses on the structural organization of the codebase and the flow of data through the compilation and execution pipeline.

For detailed information about specific subsystems, see [Configuration System](#3.1), [Graph System](#3.2), [Intermediate Representation](#3.3), and [Runtime System](#3.4). For framework-specific integration details, see [PyTorch Integration](#2.1) and [ONNX Integration](#2.2).

## System Overview

Hidet is a deep learning compiler that transforms PyTorch models and ONNX graphs into optimized executable code. The system follows a multi-stage compilation pipeline that converts high-level model representations into device-specific kernels while maintaining compatibility with existing ML frameworks.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        PyTorch["PyTorch Frontend<br/>dynamo_backends.py"]
        ONNX["ONNX Frontend"]
        TorchCompile["torch.compile Integration<br/>hidet_backend()"]
    end

    subgraph "Graph Layer"
        FlowGraph["FlowGraph<br/>flow_graph.py"]
        GraphOpt["Graph Optimization<br/>graph_patterns/"]
        Operators["Operators<br/>ops/"]
    end

    subgraph "IR Layer"
        HidetIR["Hidet IR<br/>ir/expr.py, ir/stmt.py"]
        PassSystem["Pass System<br/>transforms/"]
        TaskDef["Task Definition<br/>ir/task.py"]
    end

    subgraph "Compilation Layer"
        TaskCompile["Task Compilation<br/>build_task.py"]
        CodeGen["Code Generation<br/>codegen/"]
        TargetCode["Target Code<br/>CUDA/CPU/HIP"]
    end

    subgraph "Runtime Layer"
        CompiledGraph["CompiledGraph<br/>compiled_graph.py"]
        CompiledTask["CompiledTask<br/>compiled_task.py"]
        DispatchTable["Dispatch Tables<br/>dispatch_table.py"]
        MemoryMgmt["Memory Management<br/>storage.py"]
    end

    subgraph "Configuration"
        OptionSystem["Option System<br/>option.py"]
    end

    PyTorch --> FlowGraph
    ONNX --> FlowGraph
    TorchCompile --> PyTorch
    
    FlowGraph --> GraphOpt
    GraphOpt --> HidetIR
    HidetIR --> PassSystem
    PassSystem --> TaskDef
    TaskDef --> TaskCompile
    TaskCompile --> CodeGen
    CodeGen --> TargetCode
    
    TargetCode --> CompiledTask
    CompiledTask --> CompiledGraph
    CompiledGraph --> DispatchTable
    CompiledGraph --> MemoryMgmt
    
    OptionSystem --> FlowGraph
    OptionSystem --> TaskCompile
    OptionSystem --> CompiledGraph
```

Sources: [python/hidet/__init__.py:1-53](), [python/hidet/graph/frontend/torch/dynamo_backends.py:1-179](), [python/hidet/graph/flow_graph.py:1-602](), [python/hidet/runtime/compiled_graph.py:1-100]()

## Core Data Flow

The compilation pipeline transforms models through several key representations:

### Compilation Pipeline Flow

```mermaid
graph LR
    subgraph "Input"
        TorchModel["torch.nn.Module"]
        OnnxModel["ONNX Model"]
    end

    subgraph "Frontend Processing"
        FXGraph["torch.fx.GraphModule"]
        Interpreter["Interpreter<br/>interpreter.py"]
        SymbolicExec["Symbolic Execution"]
    end

    subgraph "Graph Construction"
        FlowGraphBuild["FlowGraph Construction<br/>trace_from()"]
        GraphAnalysis["Graph Analysis<br/>graph_analyze()"]
        GraphNodes["Operator Nodes"]
    end

    subgraph "Optimization"
        PassContext["PassContext<br/>transforms/"]
        GraphPatterns["Graph Patterns<br/>matmul_patterns.py"]
        OperatorFusion["Operator Fusion<br/>fused_operator.py"]
    end

    subgraph "Compilation"
        TaskBuilding["Task Building<br/>build_task()"]
        IRGeneration["IR Generation"]
        CodeGeneration["Code Generation"]
    end

    subgraph "Execution"
        CompiledGraphExec["CompiledGraph.run_async()"]
        KernelDispatch["Kernel Dispatch"]
        DeviceExecution["Device Execution"]
    end

    TorchModel --> FXGraph
    OnnxModel --> Interpreter
    FXGraph --> Interpreter
    Interpreter --> SymbolicExec
    SymbolicExec --> FlowGraphBuild
    FlowGraphBuild --> GraphAnalysis
    GraphAnalysis --> GraphNodes
    
    GraphNodes --> PassContext
    PassContext --> GraphPatterns
    GraphPatterns --> OperatorFusion
    
    OperatorFusion --> TaskBuilding
    TaskBuilding --> IRGeneration
    IRGeneration --> CodeGeneration
    
    CodeGeneration --> CompiledGraphExec
    CompiledGraphExec --> KernelDispatch
    KernelDispatch --> DeviceExecution
```

Sources: [python/hidet/graph/frontend/torch/dynamo_backends.py:61-99](), [python/hidet/graph/flow_graph.py:604-628](), [python/hidet/drivers/build_graph.py:369-424]()

## Key Components

### FlowGraph System

The `FlowGraph` class serves as the primary intermediate representation for computation graphs. It maintains a list of operators (`nodes`) and tracks data dependencies between tensors.

Key responsibilities:
- **Graph Analysis**: The `update_nodes()` method performs topological sorting and dependency analysis
- **Execution**: The `forward()` method interprets the graph by executing operators in dependency order
- **Compilation**: The `build()` method triggers compilation to `CompiledGraph`

Sources: [python/hidet/graph/flow_graph.py:132-396](), [python/hidet/graph/impl/graph_impl.py:12-104]()

### CompiledGraph System

The `CompiledGraph` represents the final executable form of a computation graph:

```mermaid
graph TD
    subgraph "CompiledGraph Components"
        GraphMeta["GraphMetaData<br/>inputs, outputs, hash"]
        GraphModule["Graph Module<br/>init(), launch(), workspace"]
        CompiledTasks["CompiledTask[]<br/>Individual operators"]
        GraphExecution["GraphExecution<br/>Instruction sequence"]
        DispatchSystem["Dispatch Table<br/>Dynamic shape handling"]
    end

    subgraph "Execution Flow"
        RunAsync["run_async()"]
        UpdateSymbols["_update_symbol_dims()"]
        CheckDispatch{"Symbol dims in<br/>dispatch table?"}
        FastPath["_run_fast_path()"]
        SlowPath["_run_slow_path()"]
        CreateOutputs["_create_outputs()"]
        PrepareWorkspace["_prepare_workspace()"]
        Launch["_launch()"]
    end

    RunAsync --> UpdateSymbols
    UpdateSymbols --> CheckDispatch
    CheckDispatch -->|Yes| FastPath
    CheckDispatch -->|No| SlowPath
    FastPath --> CreateOutputs
    SlowPath --> CreateOutputs
    CreateOutputs --> PrepareWorkspace
    PrepareWorkspace --> Launch

    GraphMeta --> RunAsync
    CompiledTasks --> SlowPath
    DispatchSystem --> CheckDispatch
    GraphExecution --> SlowPath
```

Sources: [python/hidet/runtime/compiled_graph.py:72-478](), [python/hidet/runtime/compiled_task.py:42-255]()

### Configuration System

The option system provides centralized configuration management through `OptionRegistry` and `OptionContext`:

- **Global Options**: Compilation settings, cache directories, search space levels
- **Runtime Options**: Dispatch table configuration, workspace management
- **Debug Options**: IR visualization, graph dumping, verbose output

Key configuration points:
- `search_space`: Controls optimization level (0=default, 1=small, 2=large)
- `cache_operator`: Enables disk caching of compiled operators
- `parallel_build`: Controls parallel compilation
- `debug_*`: Various debugging and visualization options

Sources: [python/hidet/option.py:152-430](), [python/hidet/option.py:432-617]()

### Memory Management

The storage system handles device memory allocation and data movement:

```mermaid
graph TD
    subgraph "Storage Architecture"
        StorageClass["Storage<br/>device, addr, num_bytes"]
        MemoryAPI["MemoryAPI<br/>malloc(), free()"]
        MemoryPool["MemoryPool<br/>block_size, reserved_size"]
        DeviceAPIs["Device APIs<br/>CudaMemoryAPI<br/>CpuMemoryAPI<br/>HipMemoryAPI"]
    end

    subgraph "Memory Operations"
        Allocation["Storage.new()"]
        DeviceTransfer["cpu(), cuda(), hip()"]
        AsyncTransfer["*_async() methods"]
        MemoryPooling["Block-based pooling"]
    end

    StorageClass --> MemoryAPI
    MemoryAPI --> MemoryPool
    MemoryPool --> DeviceAPIs
    
    Allocation --> MemoryPooling
    DeviceTransfer --> AsyncTransfer
```

Sources: [python/hidet/runtime/storage.py:159-377](), [python/hidet/runtime/storage.py:379-451]()

### Dispatch Table System

The dispatch table system optimizes kernel selection for dynamic shapes:

- **PointsDispachTable**: Maps specific shape combinations to best kernels
- **IntervalsDispachTable**: Uses interval-based mapping for single dynamic dimensions
- **Benchmarking**: Automatic performance measurement and candidate selection

Sources: [python/hidet/runtime/utils/dispatch_table.py:32-74](), [python/hidet/runtime/utils/dispatch_table.py:121-200]()

## Framework Integration

### PyTorch Backend

The PyTorch integration operates through the `torch.compile` mechanism via `hidet_backend()`:

1. **Graph Capture**: Receives `torch.fx.GraphModule` from dynamo
2. **Interpretation**: Converts FX graph to Hidet operations via `Interpreter`
3. **Compilation**: Builds `FlowGraph` and compiles to `CompiledGraph`
4. **Execution**: Returns `HidetCompiledModel` for runtime execution

Key configuration options:
- `mode='max-autotune'`: Enables search_space=2 and CUDA graphs
- `mode='reduce-overhead'`: Enables CUDA graphs with minimal search
- Custom options via `options` parameter

Sources: [python/hidet/graph/frontend/torch/dynamo_backends.py:144-176](), [python/hidet/graph/frontend/torch/__init__.py:18-49]()

## Compilation Targets

Hidet supports multiple compilation targets through a unified interface:

- **CUDA**: Primary GPU target with extensive optimizations
- **CPU**: x86-64 target for CPU execution  
- **HIP**: AMD GPU target with ROCm support

Each target implements device-specific memory management, kernel generation, and runtime support.

Sources: [python/hidet/option.py:323-357](), [python/hidet/runtime/storage.py:57-156]()

---

# Page: Frontend Integration

# Frontend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/frontend/torch/interpreter.py](python/hidet/graph/frontend/torch/interpreter.py)
- [python/hidet/graph/frontend/torch/register_functions.py](python/hidet/graph/frontend/torch/register_functions.py)
- [python/hidet/graph/frontend/torch/register_methods.py](python/hidet/graph/frontend/torch/register_methods.py)
- [python/hidet/graph/frontend/torch/register_modules.py](python/hidet/graph/frontend/torch/register_modules.py)
- [python/hidet/graph/frontend/torch/utils.py](python/hidet/graph/frontend/torch/utils.py)
- [python/hidet/graph/ops/__init__.py](python/hidet/graph/ops/__init__.py)
- [python/hidet/graph/ops/arithmetic.py](python/hidet/graph/ops/arithmetic.py)
- [python/hidet/graph/ops/transform.py](python/hidet/graph/ops/transform.py)
- [python/hidet/graph/tensor.py](python/hidet/graph/tensor.py)
- [tests/frontends/torch/test_torch_fxgraph.py](tests/frontends/torch/test_torch_fxgraph.py)
- [tests/frontends/torch/test_torch_interoperability.py](tests/frontends/torch/test_torch_interoperability.py)
- [tests/frontends/torch/test_torch_split.py](tests/frontends/torch/test_torch_split.py)

</details>



This document covers how Hidet integrates with external machine learning frameworks, enabling seamless interoperability and compilation of models from different ecosystems. Frontend integration provides translation layers that convert framework-specific operations and graph representations into Hidet's internal representation for optimization and execution.

For information about Hidet's core graph system and internal operators, see [Core Systems](#3). For details about the compilation pipeline that processes converted graphs, see [Compilation Pipeline](#4).

## Integration Architecture

Hidet provides frontend integration for multiple ML frameworks through a layered architecture that handles function mapping, graph interpretation, and tensor interoperability.

### Framework Support Overview

```mermaid
graph TB
    subgraph "External Frameworks"
        PT["PyTorch Models"]
        ON["ONNX Models"]
        TF["TensorFlow (Future)"]
    end
    
    subgraph "Frontend Layer"
        PTF["PyTorch Frontend"]
        ONF["ONNX Frontend"] 
        TFF["TensorFlow Frontend (Future)"]
    end
    
    subgraph "Registration Systems"
        FR["Function Registry"]
        MR["Method Registry"]
        MOD["Module Registry"]
    end
    
    subgraph "Conversion Layer"
        INT["FX Graph Interpreter"]
        TC["Tensor Conversion"]
        SC["Symbol Conversion"]
    end
    
    subgraph "Hidet Core"
        FG["FlowGraph"]
        OPS["Hidet Operators"]
        IR["Hidet IR"]
    end
    
    PT --> PTF
    ON --> ONF
    TF --> TFF
    
    PTF --> FR
    PTF --> MR  
    PTF --> MOD
    
    FR --> INT
    MR --> INT
    MOD --> INT
    
    INT --> TC
    INT --> SC
    
    TC --> FG
    SC --> FG
    FG --> OPS
    OPS --> IR
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:1-50](), [python/hidet/graph/frontend/torch/register_methods.py:1-30](), [python/hidet/graph/frontend/torch/register_modules.py:1-25](), [python/hidet/graph/frontend/torch/interpreter.py:64-75]()

### PyTorch Integration Components

```mermaid
graph LR
    subgraph "PyTorch Side"
        TM["torch.compile"]
        FX["FX Graph"]
        TT["torch.Tensor"]
        TF["torch.nn.functional"]
        TNM["torch.nn.Module"]
    end
    
    subgraph "Registration System"
        RF["register_function"]
        RM["register_method"] 
        RMD["register_module"]
        REG["Registry"]
    end
    
    subgraph "Interpretation"
        INTERP["Interpreter"]
        CONV["CompileTimeInputConverter"]
        RTC["RuntimeInputConverter"]
    end
    
    subgraph "Hidet Side"
        HT["hidet.Tensor"]
        HOP["hidet.ops"]
        HM["HidetModule"]
        FG["FlowGraph"]
    end
    
    TM --> FX
    FX --> INTERP
    
    TF --> RF
    TT --> RM
    TNM --> RMD
    
    RF --> REG
    RM --> REG
    RMD --> REG
    
    REG --> INTERP
    INTERP --> CONV
    CONV --> RTC
    
    INTERP --> HT
    INTERP --> HOP
    INTERP --> HM
    HOP --> FG
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:29-42](), [python/hidet/graph/frontend/torch/register_methods.py:21-33](), [python/hidet/graph/frontend/torch/register_modules.py:19-24](), [python/hidet/graph/frontend/torch/interpreter.py:127-140]()

## Function Registration System

The registration system provides a mapping layer that translates PyTorch operations to equivalent Hidet operations. This system uses decorators to register functions, methods, and modules.

### Function Registration Pattern

PyTorch functions are mapped to Hidet operators using the `@register_function` decorator:

```python
@register_function(torch.nn.functional.conv2d)
def conv2d(x: Tensor, weight: Tensor, bias: Optional[Tensor] = None, stride=1, padding=0, dilation=1, groups=1):
    y = ops.conv2d(x, weight, stride, dilation, groups, padding=padding)
    if bias is not None:
        y = y + ops.unsqueeze(bias, [0, 2, 3])
    return y
```

### Registration Categories

| Registration Type | Decorator | Purpose | Example |
|------------------|-----------|---------|---------|
| Functions | `@register_function` | Maps `torch.nn.functional` and `torch` functions | `torch.add` → `ops.add` |
| Methods | `@register_method` | Maps `torch.Tensor` methods | `tensor.reshape()` → `ops.reshape()` |
| Modules | `@register_module` | Maps `torch.nn.Module` classes | `torch.nn.Linear` → `HidetLinear` |

### Registry Storage and Lookup

```mermaid
graph TB
    subgraph "Registry Classes"
        REG["Registry"]
        EXP["ExpectedRegistry"]
    end
    
    subgraph "Storage Maps"
        RF_MAP["registered_functions"]
        RM_MAP["registered_methods"]
        RMD_MAP["registered_modules"]
    end
    
    subgraph "Function Types"
        TF["torch functions"]
        TTM["torch.Tensor methods"]
        TNM["torch.nn.Module classes"]
    end
    
    subgraph "Hidet Implementations"
        HF["Hidet functions"]
        HM["Hidet methods"]
        HMOD["HidetModule classes"]
    end
    
    REG --> RF_MAP
    REG --> RM_MAP
    REG --> RMD_MAP
    
    TF --> RF_MAP
    TTM --> RM_MAP
    TNM --> RMD_MAP
    
    RF_MAP --> HF
    RM_MAP --> HM
    RMD_MAP --> HMOD
```

Sources: [python/hidet/graph/frontend/torch/registry.py:1-100](), [python/hidet/graph/frontend/torch/register_functions.py:36-70](), [python/hidet/graph/frontend/torch/register_methods.py:25-50](), [python/hidet/graph/frontend/torch/register_modules.py:25-50]()

## Graph Interpretation Process

The FX graph interpreter processes PyTorch's intermediate representation and converts it to Hidet's FlowGraph representation.

### Interpreter Workflow

```mermaid
graph TD
    subgraph "Input Processing"
        FXG["FX GraphModule"]
        EI["Example Inputs"]
        CTC["CompileTimeInputConverter"]
    end
    
    subgraph "Node Processing"
        PH["placeholder nodes"]
        GA["get_attr nodes"]
        CF["call_function nodes"]
        CM["call_method nodes"]
        CMO["call_module nodes"]
        OUT["output nodes"]
    end
    
    subgraph "Conversion"
        TLU["_lookup_hidet_function"]
        MLU["_lookup_hidet_method"]
        MODLU["_lookup_hidet_module"]
        ENV["hidet_env"]
    end
    
    subgraph "Output"
        HT["Hidet Tensors"]
        SYMB["Symbol Variables"]
        RES["Graph Result"]
    end
    
    FXG --> PH
    EI --> CTC
    CTC --> ENV
    
    PH --> ENV
    GA --> ENV
    CF --> TLU
    CM --> MLU
    CMO --> MODLU
    
    TLU --> ENV
    MLU --> ENV
    MODLU --> ENV
    
    ENV --> OUT
    OUT --> RES
    RES --> HT
    RES --> SYMB
```

### Node Type Processing

| Node Type | Purpose | Processing Method |
|-----------|---------|------------------|
| `placeholder` | Graph inputs | Convert to Hidet tensors or symbols |
| `get_attr` | Model parameters | Extract and convert weights/parameters |
| `call_function` | Function calls | Lookup registered function and execute |
| `call_method` | Method calls | Lookup registered method and execute |
| `call_module` | Module forward | Lookup registered module and execute |
| `output` | Graph outputs | Return final result |

Sources: [python/hidet/graph/frontend/torch/interpreter.py:230-290](), [python/hidet/graph/frontend/torch/interpreter.py:140-160]()

### Error Handling and Diagnostics

The interpreter provides comprehensive error reporting for unsupported operations:

```mermaid
graph LR
    subgraph "Error Detection"
        US["gather_unsupported_ops"]
        CHECK["_check_support_and_raise_error"]
    end
    
    subgraph "Error Types"
        UF["Unsupported Functions"]
        UM["Unsupported Methods"]
        UMOD["Unsupported Modules"]
    end
    
    subgraph "Error Response"
        MSG["Error Message"]
        GUIDE["Implementation Guide"]
        CONTRIB["Contribution Links"]
    end
    
    US --> UF
    US --> UM
    US --> UMOD
    
    CHECK --> MSG
    MSG --> GUIDE
    MSG --> CONTRIB
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:92-125]()

## Tensor Interoperability

Hidet tensors support PyTorch's `__torch_function__` protocol, enabling seamless use of Hidet tensors with PyTorch operations.

### PyTorch Function Protocol

```python
@classmethod
def __torch_function__(cls, func, types, args=(), kwargs=None):
    if not all(issubclass(t, (torch.Tensor, Tensor)) for t in types):
        return NotImplemented
    args = (arg.torch() if isinstance(arg, Tensor) else arg for arg in args)
    kwargs = {k: v.torch() if isinstance(v, Tensor) else v for k, v in kwargs.items()}
    return func(*args, **kwargs)
```

### Interoperability Flow

```mermaid
graph LR
    subgraph "PyTorch Operation"
        PTF["torch.abs(hidet_tensor)"]
        CHK["Type Check"]
        CONV["Convert to torch.Tensor"]
        EXEC["Execute PyTorch Function"]
    end
    
    subgraph "Hidet Tensor"
        HT["hidet.Tensor"]
        TF_PROTO["__torch_function__"]
        TO_TORCH["tensor.torch()"]
    end
    
    subgraph "Result"
        PTR["torch.Tensor Result"]
    end
    
    PTF --> TF_PROTO
    TF_PROTO --> CHK
    CHK --> CONV
    CONV --> TO_TORCH
    TO_TORCH --> EXEC
    EXEC --> PTR
```

### DLPack Support

Hidet tensors implement the DLPack protocol for zero-copy interoperability:

| Method | Purpose | Stream Handling |
|--------|---------|-----------------|
| `__dlpack__` | Export tensor to DLPack | Supports CUDA streams |
| `__dlpack_device__` | Report device info | Returns device type and ID |

Sources: [python/hidet/graph/tensor.py:575-600](), [python/hidet/graph/tensor.py:520-574]()

## Backend Integration

Hidet integrates with PyTorch's compilation system as a backend for `torch.compile`.

### Compilation Backend Flow

```mermaid
graph TD
    subgraph "PyTorch Compilation"
        TC["torch.compile(model, backend='hidet')"]
        DYN["TorchDynamo"]
        FX["FX Graph Generation"]
    end
    
    subgraph "Hidet Backend"
        BE["hidet_backend"]
        INT["Interpreter"]
        FG["FlowGraph Creation"]
    end
    
    subgraph "Optimization"
        OPT["Graph Optimization"]
        COMP["Task Compilation"]
        CG["Code Generation"]
    end
    
    subgraph "Execution"
        EXE["Compiled Function"]
        RT["Runtime Execution"]
    end
    
    TC --> DYN
    DYN --> FX
    FX --> BE
    BE --> INT
    INT --> FG
    FG --> OPT
    OPT --> COMP
    COMP --> CG
    CG --> EXE
    EXE --> RT
```

### Dynamic Shape Support

The backend supports dynamic shapes through symbolic variables and runtime shape resolution:

```mermaid
graph LR
    subgraph "Shape Information"
        FS["FakeTensor Shapes"]
        SYM["torch.SymInt"]
        DYN_MARK["torch._dynamo.mark_dynamic"]
    end
    
    subgraph "Conversion"
        SLT["symbol_like_torch"]
        HSV["hidet.symbol_var"]
        SSV["set_symbol_value"]
    end
    
    subgraph "Runtime"
        RT_CONV["RuntimeInputConverter"]
        SYM_RES["Symbol Resolution"]
        EXEC["Execution"]
    end
    
    FS --> SLT
    SYM --> HSV
    DYN_MARK --> SLT
    
    SLT --> RT_CONV
    HSV --> RT_CONV
    RT_CONV --> SYM_RES
    SYM_RES --> EXEC
```

Sources: [python/hidet/graph/frontend/torch/utils.py:137-162](), [python/hidet/graph/frontend/torch/utils.py:213-294](), [python/hidet/graph/frontend/torch/utils.py:296-350]()

## Configuration and Options

Frontend integration behavior can be controlled through various configuration options and context managers.

### Integration Options

| Option | Purpose | Default |
|--------|---------|---------|
| `steal_weights` | Reuse PyTorch parameter memory | `True` |
| `use_example_input_shapes` | Use example shapes vs FakeTensor | `False` |
| `fail_on_unsupport` | Raise error on unsupported ops | `True` |

### Warning System

The frontend includes a warning system to alert users about unsupported features or behavioral differences:

```python
warnings.warn_once("hidet: batch_norm training=True is not supported, treat it as training=False.")
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:29-57](), [python/hidet/graph/frontend/torch/dynamo_config.py:1-50]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/frontend/torch/interpreter.py](python/hidet/graph/frontend/torch/interpreter.py)
- [python/hidet/graph/frontend/torch/register_functions.py](python/hidet/graph/frontend/torch/register_functions.py)
- [python/hidet/graph/frontend/torch/register_methods.py](python/hidet/graph/frontend/torch/register_methods.py)
- [python/hidet/graph/frontend/torch/register_modules.py](python/hidet/graph/frontend/torch/register_modules.py)
- [python/hidet/graph/frontend/torch/utils.py](python/hidet/graph/frontend/torch/utils.py)
- [python/hidet/graph/ops/__init__.py](python/hidet/graph/ops/__init__.py)
- [python/hidet/graph/ops/arithmetic.py](python/hidet/graph/ops/arithmetic.py)
- [python/hidet/graph/ops/transform.py](python/hidet/graph/ops/transform.py)
- [python/hidet/graph/tensor.py](python/hidet/graph/tensor.py)
- [tests/frontends/torch/test_torch_fxgraph.py](tests/frontends/torch/test_torch_fxgraph.py)
- [tests/frontends/torch/test_torch_interoperability.py](tests/frontends/torch/test_torch_interoperability.py)
- [tests/frontends/torch/test_torch_split.py](tests/frontends/torch/test_torch_split.py)

</details>



This document covers Hidet's comprehensive integration with PyTorch, enabling PyTorch models to be compiled and optimized using Hidet's compiler infrastructure. The integration supports both direct function/operator mapping and serves as a `torch.compile` backend for seamless integration with PyTorch's compilation framework.

For information about the core graph system used by PyTorch integration, see [Graph System](#3.2). For details about the compilation pipeline that processes PyTorch graphs, see [Compilation Pipeline](#4).

## Architecture Overview

Hidet's PyTorch integration operates through multiple complementary systems that work together to convert PyTorch operations into optimized Hidet execution:

### Overall Integration Architecture

```mermaid
graph TB
    subgraph "PyTorch Frontend"
        PT["PyTorch Model"]
        TC["torch.compile"]
        FX["FX Graph"]
        TF["torch functions"]
        TM["torch methods"]
        TN["torch.nn modules"]
    end
    
    subgraph "Registration System"
        RF["register_functions.py<br/>@register_function"]
        RM["register_methods.py<br/>@register_method"] 
        RMD["register_modules.py<br/>@register_module"]
        REG["Registry"]
    end
    
    subgraph "Conversion Layer"
        INT["Interpreter"]
        CONV["Type/Device Converters"]
        UTILS["Utils"]
    end
    
    subgraph "Hidet IR"
        TENS["hidet.Tensor"]
        OPS["hidet.ops"]
        GRAPH["FlowGraph"]
    end
    
    PT --> TC
    TC --> FX
    TF --> RF
    TM --> RM
    TN --> RMD
    RF --> REG
    RM --> REG
    RMD --> REG
    FX --> INT
    INT --> CONV
    CONV --> UTILS
    UTILS --> TENS
    TENS --> OPS
    OPS --> GRAPH
    
    PT -.-> TENS
    TENS -.-> PT
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:1-50](), [python/hidet/graph/frontend/torch/interpreter.py:64-76](), [python/hidet/graph/frontend/torch/utils.py:26-31]()

## Function Registration System

The function registration system maps PyTorch functions to equivalent Hidet operations through decorators and a centralized registry:

### Function Registration Flow

```mermaid
graph LR
    subgraph "PyTorch Functions"
        TF1["torch.relu"]
        TF2["torch.nn.functional.conv2d"]
        TF3["torch.matmul"]
        TF4["operator.add"]
    end
    
    subgraph "Registration Decorators"
        REG1["@register_function"]
        REG2["@register_method"]
    end
    
    subgraph "Hidet Implementations"
        HF1["relu(x: Tensor)"]
        HF2["conv2d(x, weight, bias, ...)"]
        HF3["matmul(x: Tensor, y: Tensor)"]
        HF4["add(x: Tensor, y: Tensor)"]
    end
    
    subgraph "Registry Storage"
        REGISTRY["Registry.registered_functions<br/>Registry.registered_methods"]
    end
    
    TF1 --> REG1
    TF2 --> REG1  
    TF3 --> REG1
    TF4 --> REG1
    REG1 --> HF1
    REG1 --> HF2
    REG1 --> HF3
    REG1 --> HF4
    HF1 --> REGISTRY
    HF2 --> REGISTRY
    HF3 --> REGISTRY
    HF4 --> REGISTRY
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:36-43](), [python/hidet/graph/frontend/torch/register_functions.py:186-192]()

The registration system supports multiple PyTorch function types:

| Function Type | Example | Registration Location |
|---------------|---------|----------------------|
| `torch.nn.functional` | `torch.nn.functional.relu` | [register_functions.py:122-131]() |
| Core torch functions | `torch.matmul` | [register_functions.py:704-708]() |
| Operator overloads | `operator.add` | [register_functions.py:186-192]() |
| Tensor methods | `torch.Tensor.relu` | [register_methods.py:25-27]() |
| ATen operations | `torch.ops.aten.add.Tensor` | [register_functions.py:187]() |

### Key Registration Examples

```python
# Function registration with multiple torch variants
@register_function(torch.nn.functional.relu)
@register_function(torch.relu)
@register_function(torch.relu_)
@register_method(torch.Tensor.relu)
@register_method(torch.Tensor.relu_)
def relu(x: Tensor, inplace: bool = False):
    return ops.relu(x)
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:122-131]()

## Method and Module Registration

### Tensor Method Registration

The system maps PyTorch tensor methods to Hidet equivalents, supporting both data type conversions and tensor operations:

```mermaid
graph TB
    subgraph "PyTorch Tensor Methods"
        TCuda["tensor.cuda()"]
        TTo["tensor.to(device/dtype)"]
        TView["tensor.view(shape)"]
        TReshape["tensor.reshape(shape)"]
    end
    
    subgraph "Hidet Method Implementations"
        HCuda["tensor_cuda(self: Tensor)"]
        HTo["tensor_to(self, *args, **kwargs)"]
        HView["tensor_view(self, *args)"]
        HReshape["tensor_reshape(self, *shape)"]
    end
    
    subgraph "Hidet Operations"
        OpTransfer["ops.transfer"]
        OpCast["ops.cast"] 
        OpReshape["ops.reshape"]
        OpView["ops.view"]
    end
    
    TCuda --> HCuda
    TTo --> HTo
    TView --> HView
    TReshape --> HReshape
    
    HCuda --> OpTransfer
    HTo --> OpCast
    HView --> OpView
    HReshape --> OpReshape
```

Sources: [python/hidet/graph/frontend/torch/register_methods.py:25-27](), [python/hidet/graph/frontend/torch/register_methods.py:75-117](), [python/hidet/graph/frontend/torch/register_methods.py:120-157]()

### Neural Network Module Registration

PyTorch `nn.Module` classes are mapped to Hidet implementations through `HidetModule` wrappers:

| PyTorch Module | Hidet Implementation | Key Features |
|----------------|---------------------|--------------|
| `torch.nn.Conv2d` | `HidetConv2d` | [register_modules.py:56-68]() |
| `torch.nn.Linear` | `HidetLinear` | Weight transposition for optimization [register_modules.py:190-214]() |
| `torch.nn.BatchNorm2d` | `HidetBatchNorm2d` | Inference-only support [register_modules.py:217-231]() |
| `torch.nn.Dropout` | `HidetDropout2d` | Pass-through in inference [register_modules.py:234-241]() |

Sources: [python/hidet/graph/frontend/torch/register_modules.py:19-23]()

## FX Graph Interpretation

The `Interpreter` class processes PyTorch FX graphs node-by-node, converting them to Hidet operations:

### FX Graph Processing Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        FXG["torch.fx.GraphModule"]
        NODES["FX Graph Nodes"]
        META["Node Metadata"]
    end
    
    subgraph "Interpreter Core"
        INT["Interpreter.__call__"]
        ENV["hidet_env: Dict[str, Any]"]
        LOOKUP["Function/Method Lookup"]
    end
    
    subgraph "Node Type Processing"
        PH["placeholder<br/>→ Input Tensor"]
        ATTR["get_attr<br/>→ Model Parameters"]
        FUNC["call_function<br/>→ Registered Functions"]
        METH["call_method<br/>→ Registered Methods"]
        MOD["call_module<br/>→ Registered Modules"]
        OUT["output<br/>→ Graph Output"]
    end
    
    subgraph "Output"
        HOUT["Hidet Graph Output"]
    end
    
    FXG --> INT
    NODES --> INT
    META --> INT
    INT --> ENV
    INT --> LOOKUP
    
    LOOKUP --> PH
    LOOKUP --> ATTR
    LOOKUP --> FUNC
    LOOKUP --> METH
    LOOKUP --> MOD
    LOOKUP --> OUT
    
    PH --> HOUT
    ATTR --> HOUT
    FUNC --> HOUT
    METH --> HOUT
    MOD --> HOUT
    OUT --> HOUT
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:218-295]()

### Node Processing Details

The interpreter handles different FX node types with specific processing logic:

```python
# Core interpretation loop structure
for node in self.graph.nodes:
    if node.op == "placeholder":
        # Convert input tensors
    elif node.op == "get_attr": 
        # Extract model parameters
    elif node.op == "call_function":
        # Look up registered function
    elif node.op == "call_method":
        # Look up registered method  
    elif node.op == "call_module":
        # Look up registered module
    elif node.op == "output":
        # Process graph output
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:230-287]()

## Type and Device Conversion

The conversion utilities enable seamless translation between PyTorch and Hidet type systems:

### Type Conversion Mapping

```mermaid
graph LR
    subgraph "PyTorch Types"
        TF32["torch.float32"]
        TF16["torch.float16"]
        TBF16["torch.bfloat16"]
        TI64["torch.int64"]
        TI32["torch.int32"]
        TBOOL["torch.bool"]
    end
    
    subgraph "Conversion Functions"
        D2T["dtype_to_torch()"]
        T2D["dtype_from_torch()"]
        DEV2T["device_from_torch()"]
    end
    
    subgraph "Hidet Types"
        HF32["dtypes.float32"]
        HF16["dtypes.float16"] 
        HBF16["dtypes.bfloat16"]
        HI64["dtypes.int64"]
        HI32["dtypes.int32"]
        HBOOL["dtypes.boolean"]
    end
    
    TF32 --> T2D
    TF16 --> T2D
    TBF16 --> T2D
    TI64 --> T2D
    TI32 --> T2D
    TBOOL --> T2D
    
    T2D --> HF32
    T2D --> HF16
    T2D --> HBF16
    T2D --> HI64
    T2D --> HI32
    T2D --> HBOOL
    
    HF32 --> D2T
    HF16 --> D2T
    HBF16 --> D2T
    HI64 --> D2T
    HI32 --> D2T
    HBOOL --> D2T
    
    D2T --> TF32
    D2T --> TF16
    D2T --> TBF16
    D2T --> TI64
    D2T --> TI32
    D2T --> TBOOL
```

Sources: [python/hidet/graph/frontend/torch/utils.py:33-69](), [python/hidet/graph/frontend/torch/utils.py:72-91]()

### Device Conversion Support

| PyTorch Device | Hidet Device | Conversion Function |
|----------------|--------------|-------------------|
| `cpu` | `Device('cpu')` | [utils.py:127-128]() |
| `cuda:0` | `Device('cuda', 0)` | [utils.py:129-133]() |
| HIP devices | `Device('hip', index)` | [utils.py:130-131]() |

Sources: [python/hidet/graph/frontend/torch/utils.py:99-134]()

## torch.compile Backend Integration

Hidet serves as a backend for PyTorch's `torch.compile` system, enabling automatic optimization of PyTorch models:

### Compilation Workflow

```mermaid
graph TB
    subgraph "User Code"
        MODEL["model = torch.nn.Linear(...)"]
        COMPILE["compiled_model = torch.compile(model, backend='hidet')"]
        RUN["output = compiled_model(input)"]
    end
    
    subgraph "PyTorch Compilation"
        DYNAMO["torch._dynamo"]
        FXGRAPH["FX Graph Generation"]
        BACKEND["Backend Dispatch"]
    end
    
    subgraph "Hidet Backend Processing"
        INTERP["Graph Interpretation"]
        CONVERT["Input/Output Conversion"]
        OPTIMIZE["Graph Optimization"] 
        COMPILE_HIDET["Hidet Compilation"]
    end
    
    subgraph "Execution"
        CACHED["CompiledGraph"]
        EXEC["GPU Execution"]
    end
    
    MODEL --> COMPILE
    COMPILE --> DYNAMO
    DYNAMO --> FXGRAPH
    FXGRAPH --> BACKEND
    BACKEND --> INTERP
    INTERP --> CONVERT
    CONVERT --> OPTIMIZE
    OPTIMIZE --> COMPILE_HIDET
    COMPILE_HIDET --> CACHED
    RUN --> CACHED
    CACHED --> EXEC
```

Sources: [tests/frontends/torch/test_torch_fxgraph.py:8-24](), [python/hidet/graph/frontend/torch/interpreter.py:64-76]()

## Interoperability Features

### __torch_function__ Protocol

Hidet tensors support PyTorch's `__torch_function__` protocol, enabling direct use in PyTorch operations:

```python
# Hidet tensor can be used directly with PyTorch functions
hidet_tensor = hidet.randn([2, 3], device='cuda')
result = torch.abs(hidet_tensor)  # Automatically converts to PyTorch
```

Sources: [python/hidet/graph/tensor.py:575-599](), [tests/frontends/torch/test_torch_interoperability.py:19-26]()

### Tensor Conversion Utilities

The system provides bidirectional conversion between PyTorch and Hidet tensors:

| Conversion Direction | Function | Usage |
|---------------------|----------|-------|
| PyTorch → Hidet | `tensor_from_torch()` | [utils.py:26-30]() |
| Hidet → PyTorch | `tensor.torch()` | [tensor.py:957-969]() |
| Symbolic tensors | `symbol_like_torch()` | [utils.py:137-161]() |

Sources: [python/hidet/graph/frontend/torch/utils.py:26-30](), [python/hidet/graph/tensor.py:957-969]()

### Dynamic Shape Support

The integration supports PyTorch's dynamic shape compilation through symbol variables and runtime shape tracking:

```python
# Dynamic shape marking and compilation
x = torch.randn(32, 64, device="cuda")
torch._dynamo.mark_dynamic(x, 0)  # Mark batch dimension as dynamic
compiled_model = torch.compile(model, backend='hidet')
```

Sources: [tests/frontends/torch/test_torch_fxgraph.py:32-40](), [python/hidet/graph/frontend/torch/utils.py:137-161]()

---

# Page: ONNX Integration

# ONNX Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/frontend/torch/interpreter.py](python/hidet/graph/frontend/torch/interpreter.py)
- [python/hidet/graph/frontend/torch/register_functions.py](python/hidet/graph/frontend/torch/register_functions.py)
- [python/hidet/graph/frontend/torch/register_methods.py](python/hidet/graph/frontend/torch/register_methods.py)
- [python/hidet/graph/frontend/torch/register_modules.py](python/hidet/graph/frontend/torch/register_modules.py)
- [python/hidet/graph/frontend/torch/utils.py](python/hidet/graph/frontend/torch/utils.py)
- [python/hidet/graph/ops/__init__.py](python/hidet/graph/ops/__init__.py)
- [python/hidet/graph/ops/arithmetic.py](python/hidet/graph/ops/arithmetic.py)
- [python/hidet/graph/ops/transform.py](python/hidet/graph/ops/transform.py)
- [python/hidet/graph/tensor.py](python/hidet/graph/tensor.py)
- [tests/frontends/torch/test_torch_fxgraph.py](tests/frontends/torch/test_torch_fxgraph.py)
- [tests/frontends/torch/test_torch_interoperability.py](tests/frontends/torch/test_torch_interoperability.py)
- [tests/frontends/torch/test_torch_split.py](tests/frontends/torch/test_torch_split.py)

</details>



This page documents how Hidet loads and converts ONNX models into Hidet graphs for compilation and optimization. ONNX integration is part of Hidet's broader frontend integration system that enables models from different ML frameworks to be processed through Hidet's compilation pipeline. For PyTorch-specific integration details, see [PyTorch Integration](#2.1).

## Frontend Integration Architecture

ONNX integration follows the same architectural patterns as other frontend integrations in Hidet, sharing core infrastructure for operator mapping, graph construction, and tensor management.

### Frontend Integration Overview

```mermaid
graph TB
    subgraph "Input Sources"
        ONNX["ONNX Model Files"]
        PT["PyTorch Models"]
    end
    
    subgraph "Frontend Layer"
        OF["ONNX Frontend"]
        PF["PyTorch Frontend<br/>register_functions.py"]
    end
    
    subgraph "Core Graph System"
        FG["FlowGraph<br/>flow_graph.py"]
        OP["Hidet Operators<br/>ops/__init__.py"]
        TEN["Tensor System<br/>tensor.py"]
    end
    
    subgraph "Compilation Pipeline"
        IR["Hidet IR"]
        CG["Code Generation"]
        RT["Runtime"]
    end
    
    ONNX --> OF
    PT --> PF
    OF --> FG
    PF --> FG
    FG --> OP
    FG --> TEN
    OP --> IR
    TEN --> IR
    IR --> CG
    CG --> RT
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:1-70](), [python/hidet/graph/tensor.py:32-58](), [python/hidet/graph/ops/__init__.py:13-70]()

## ONNX Model Loading Process

The ONNX integration process converts ONNX computational graphs into Hidet's internal representation through several key stages:

### Model Loading and Graph Conversion Pipeline

```mermaid
graph LR
    subgraph "ONNX Input"
        OM["ONNX Model"]
        OG["ONNX Graph"]
        ON["ONNX Nodes"]
    end
    
    subgraph "Conversion Layer"
        OP_MAP["Operator Mapping"]
        TEN_CONV["Tensor Conversion"]
        ATTR_PROC["Attribute Processing"]
    end
    
    subgraph "Hidet Graph Construction"
        FG["FlowGraph Construction"]
        HOP["Hidet Operators<br/>ops.matmul, ops.conv2d"]
        HTEN["Hidet Tensors"]
    end
    
    subgraph "Optimization"
        GO["Graph Optimization<br/>fuse_operator.py"]
        OPT["Operator Fusion"]
    end
    
    OM --> OG
    OG --> ON
    ON --> OP_MAP
    ON --> TEN_CONV
    ON --> ATTR_PROC
    
    OP_MAP --> HOP
    TEN_CONV --> HTEN
    ATTR_PROC --> FG
    
    HOP --> FG
    HTEN --> FG
    FG --> GO
    GO --> OPT
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:64-296](), [python/hidet/graph/ops/__init__.py:13-27]()

## Operator Mapping System

ONNX integration leverages the same operator mapping infrastructure used by PyTorch integration, providing a systematic way to convert ONNX operators to Hidet operators.

### Core Operator Categories

| ONNX Operator Category | Hidet Implementation | Example Operators |
|------------------------|---------------------|-------------------|
| **Arithmetic** | `ops.arithmetic` | `Add`, `Mul`, `Sub`, `Div` |
| **Linear Algebra** | `ops.matmul`, `ops.linear` | `MatMul`, `Gemm` |
| **Convolution** | `ops.conv1d`, `ops.conv2d`, `ops.conv3d` | `Conv`, `ConvTranspose` |
| **Activation** | `ops.activation` | `Relu`, `Sigmoid`, `Gelu` |
| **Normalization** | `ops.normalize` | `BatchNormalization`, `LayerNorm` |
| **Transform** | `ops.transform` | `Reshape`, `Transpose`, `Concat` |

### Operator Registration Pattern

The operator mapping follows a similar pattern to PyTorch function registration:

```mermaid
graph TB
    subgraph "ONNX Operator Processing"
        ONNX_OP["ONNX Operator Node"]
        ATTR["Operator Attributes"]
        INPUTS["Input Tensors"]
    end
    
    subgraph "Mapping Layer"
        LOOKUP["Operator Lookup"]
        CONV["Attribute Conversion"]
        VALIDATE["Input Validation"]
    end
    
    subgraph "Hidet Operator Creation"
        HIDET_OP["Hidet Operator<br/>UnaryElementwiseOp<br/>BinaryElementwiseOp"]
        TASK["Task Creation"]
        COMPUTE["Compute Definition"]
    end
    
    ONNX_OP --> LOOKUP
    ATTR --> CONV
    INPUTS --> VALIDATE
    
    LOOKUP --> HIDET_OP
    CONV --> TASK
    VALIDATE --> COMPUTE
    
    HIDET_OP --> TASK
    TASK --> COMPUTE
```

Sources: [python/hidet/graph/ops/arithmetic.py:317-336](), [python/hidet/graph/ops/arithmetic.py:338-346](), [python/hidet/graph/frontend/torch/register_functions.py:36-43]()

## Tensor and Data Type Conversion

ONNX integration uses the same tensor conversion infrastructure as PyTorch, ensuring consistent handling of data types and device placement.

### Data Type Mapping

The conversion system maps ONNX data types to Hidet's internal data type system:

```mermaid
graph LR
    subgraph "ONNX Types"
        F32["FLOAT"]
        F16["FLOAT16"]
        I64["INT64"]
        I32["INT32"]
        BOOL["BOOL"]
    end
    
    subgraph "Hidet Types"
        HF32["dtypes.float32"]
        HF16["dtypes.float16"]
        HI64["dtypes.int64"]
        HI32["dtypes.int32"]
        HBOOL["dtypes.boolean"]
    end
    
    F32 --> HF32
    F16 --> HF16
    I64 --> HI64
    I32 --> HI32
    BOOL --> HBOOL
```

Sources: [python/hidet/graph/frontend/torch/utils.py:47-69](), [python/hidet/graph/tensor.py:59-68]()

## Graph Construction and Execution

ONNX models are converted into Hidet's `FlowGraph` representation, which serves as the intermediate representation for optimization and compilation.

### Graph Construction Flow

```mermaid
graph TB
    subgraph "ONNX Graph Processing"
        OG["ONNX Graph"]
        TOPO["Topological Sort"]
        NODES["Sequential Node Processing"]
    end
    
    subgraph "Hidet Graph Building"
        FG["FlowGraph Creation"]
        SYM_EXEC["Symbolic Execution"]
        OP_TRACE["Operator Tracing"]
    end
    
    subgraph "Optimization Phase"
        FUSE["Operator Fusion<br/>fused_operator"]
        OPT["Graph Optimization"]
        COMPILE["Compilation<br/>CompiledGraph"]
    end
    
    OG --> TOPO
    TOPO --> NODES
    NODES --> FG
    FG --> SYM_EXEC
    SYM_EXEC --> OP_TRACE
    OP_TRACE --> FUSE
    FUSE --> OPT
    OPT --> COMPILE
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:218-296](), [python/hidet/graph/ops/transform.py:238-265]()

## Integration with Core Systems

ONNX integration leverages Hidet's core systems for tensor management, memory allocation, and device execution.

### System Integration Architecture

```mermaid
graph TB
    subgraph "ONNX Frontend"
        LOADER["Model Loader"]
        MAPPER["Operator Mapper"]
        BUILDER["Graph Builder"]
    end
    
    subgraph "Core Tensor System"
        TENSOR["Tensor<br/>tensor.py"]
        STORAGE["Storage Management<br/>storage.py"]
        DEVICE["Device Management"]
    end
    
    subgraph "Operator System"
        OPS["Hidet Operators<br/>ops/__init__.py"]
        TASKS["Task System<br/>Task"]
        COMPUTE["Compute Definitions"]
    end
    
    subgraph "Runtime Execution"
        CG["CompiledGraph"]
        RT["Runtime System"]
        EXEC["GPU/CPU Execution"]
    end
    
    LOADER --> TENSOR
    MAPPER --> OPS
    BUILDER --> TASKS
    
    TENSOR --> STORAGE
    STORAGE --> DEVICE
    OPS --> TASKS
    TASKS --> COMPUTE
    
    COMPUTE --> CG
    CG --> RT
    RT --> EXEC
```

Sources: [python/hidet/graph/tensor.py:32-162](), [python/hidet/graph/ops/__init__.py:1-70](), [python/hidet/graph/ops/transform.py:41-59]()

## Memory and Performance Considerations

ONNX integration benefits from Hidet's optimized memory management and execution strategies, including operator fusion and kernel optimization.

### Optimization Pipeline

The ONNX models undergo the same optimization pipeline as other frontend integrations:

1. **Graph-level optimization** through operator fusion
2. **Memory layout optimization** for efficient data access
3. **Kernel generation** with target-specific optimizations
4. **Runtime optimization** with caching and dispatch tables

Sources: [python/hidet/graph/ops/arithmetic.py:71-115](), [python/hidet/graph/ops/transform.py:165-235]()

---

# Page: Core Systems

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

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/frontend/torch/__init__.py](python/hidet/graph/frontend/torch/__init__.py)
- [python/hidet/graph/frontend/torch/dynamo_backends.py](python/hidet/graph/frontend/torch/dynamo_backends.py)
- [python/hidet/graph/nn/convolutions.py](python/hidet/graph/nn/convolutions.py)
- [python/hidet/option.py](python/hidet/option.py)
- [python/hidet/runtime/compiled_graph.py](python/hidet/runtime/compiled_graph.py)
- [python/hidet/runtime/compiled_task.py](python/hidet/runtime/compiled_task.py)
- [python/hidet/runtime/utils/dispatch_table.py](python/hidet/runtime/utils/dispatch_table.py)
- [tests/operators_core/test_inplace_operator.py](tests/operators_core/test_inplace_operator.py)
- [tests/runtime/test_dispatch_table.py](tests/runtime/test_dispatch_table.py)

</details>



The Configuration System provides centralized management of runtime options and settings that control Hidet's compilation, optimization, and execution behavior. This system manages everything from search space levels and caching policies to debugging flags and device-specific settings, using a stack-based context approach that allows for scoped configuration changes.

For information about runtime execution and compiled graph management, see [Runtime System](#3.4). For details about the compilation pipeline that uses these configuration options, see [Compilation Pipeline](#4).

## Architecture Overview

The configuration system is built around three core components: option registration, context management, and configuration loading from multiple sources.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV["Environment Variables<br/>HIDET_NUM_WORKERS"]
        TOML["TOML Config File<br/>~/.config/hidet/hidet.toml"]
        API["Programmatic API<br/>hidet.option.set_option()"]
    end

    subgraph "Core Components"
        REG["OptionRegistry<br/>registered_options: Dict"]
        CTX["OptionContext<br/>stack: List[OptionContext]"]
        LOAD["Configuration Loader<br/>_load_config(), register_hidet_options()"]
    end

    subgraph "Option Categories"
        COMPILE["Compilation Options<br/>search_space, cache_operator"]
        RUNTIME["Runtime Options<br/>runtime_check, execution_mode"]
        DEBUG["Debug Options<br/>debug_show_var_id, debug_dump_graph_visual"]
        DEVICE["Device Options<br/>cuda.arch, hip.arch, cpu.arch"]
        SERVER["Compile Server<br/>compile_server.addr, compile_server.port"]
    end

    subgraph "System Integration"
        BUILD["Task Building<br/>build_task.py"]
        GRAPH["Compiled Graph<br/>compiled_graph.py"]
        DISPATCH["Dispatch Tables<br/>dispatch_table.py"]
        FRONTEND["Frontend Backends<br/>dynamo_backends.py"]
    end

    ENV --> LOAD
    TOML --> LOAD
    API --> CTX
    LOAD --> REG
    REG --> CTX
    
    CTX --> COMPILE
    CTX --> RUNTIME
    CTX --> DEBUG
    CTX --> DEVICE
    CTX --> SERVER
    
    COMPILE --> BUILD
    RUNTIME --> GRAPH
    DEBUG --> DISPATCH
    DEVICE --> FRONTEND
```

Sources: [python/hidet/option.py:20-151](), [python/hidet/option.py:432-550](), [python/hidet/option.py:152-430]()

## Option Registration System

Options are registered using the `OptionRegistry` class, which stores metadata about each configuration option including type hints, validation rules, and default values.

```mermaid
graph LR
    subgraph "Registration Process"
        FUNC["register_option()<br/>name, type_hint, description"]
        REG["OptionRegistry<br/>__init__()"]
        STORE["registered_options<br/>Dict[str, OptionRegistry]"]
    end
    
    subgraph "Option Metadata"
        NAME["name: str"]
        TYPE["type_hint: str"]
        DESC["description: str"]
        DEFAULT["default_value: Any"]
        NORM["normalizer: Callable"]
        CHOICES["choices: Iterable"]
        CHECK["checker: Callable"]
        ENV_VAR["env: str"]
    end
    
    FUNC --> REG
    REG --> STORE
    REG --> NAME
    REG --> TYPE
    REG --> DESC
    REG --> DEFAULT
    REG --> NORM
    REG --> CHOICES
    REG --> CHECK
    REG --> ENV_VAR
```

The registration system includes validation and normalization capabilities. For example, the `cache_dir` option uses a normalizer to convert relative paths to absolute paths:

Sources: [python/hidet/option.py:20-57](), [python/hidet/option.py:134-151](), [python/hidet/option.py:177-186]()

## Context Management

The configuration system uses a stack-based context approach through the `OptionContext` class, allowing for scoped configuration changes that automatically revert when exiting a context.

```mermaid
graph TD
    subgraph "Context Stack Management"
        GLOBAL["Global Context<br/>OptionContext.stack[0]"]
        ENV_CTX["Environment Context<br/>OptionContext.stack[1]"]
        USER_CTX["User Contexts<br/>OptionContext.stack[2..n]"]
    end
    
    subgraph "Context Operations"
        ENTER["__enter__()<br/>append to stack"]
        EXIT["__exit__()<br/>pop from stack"]
        GET["get_option()<br/>search stack top-down"]
        SET["set_option()<br/>set in current context"]
    end
    
    subgraph "Resolution Order"
        CURRENT["current_context().get_option()"]
        SEARCH["for ctx in reversed(stack)"]
        FOUND["if name in ctx.options"]
        DEFAULT["return registry.default_value"]
    end
    
    GLOBAL --> ENV_CTX
    ENV_CTX --> USER_CTX
    
    ENTER --> USER_CTX
    EXIT --> USER_CTX
    
    CURRENT --> SEARCH
    SEARCH --> FOUND
    FOUND --> DEFAULT
```

The context system enables temporary configuration changes:
- `hidet.option.context()` creates a new context
- Options set within a context only affect that scope
- Exiting a context restores previous option values

Sources: [python/hidet/option.py:432-550](), [python/hidet/option.py:527-548](), [python/hidet/option.py:599-617]()

## Configuration Sources

Configuration options can be set from multiple sources with a defined precedence order: programmatic API calls take highest precedence, followed by environment variables, then TOML configuration files, and finally default values.

| Source | Precedence | Example |
|--------|------------|---------|
| Programmatic API | Highest | `hidet.option.search_space(2)` |
| Environment Variables | High | `HIDET_NUM_WORKERS=8` |
| TOML Configuration | Medium | `~/.config/hidet/hidet.toml` |
| Default Values | Lowest | Defined in registration |

```mermaid
graph TB
    subgraph "Configuration Loading Order"
        DEFAULT["Default Values<br/>registry.default_value"]
        TOML_LOAD["TOML Loading<br/>_load_config()"]
        ENV_LOAD["Environment Loading<br/>register_hidet_options()"]
        API_CALL["API Calls<br/>set_option()"]
    end
    
    subgraph "File System"
        TOML_FILE["~/.config/hidet/hidet.toml<br/>nested sections"]
        ENV_VARS["Environment Variables<br/>HIDET_NUM_WORKERS"]
    end
    
    DEFAULT --> TOML_LOAD
    TOML_LOAD --> ENV_LOAD
    ENV_LOAD --> API_CALL
    
    TOML_FILE --> TOML_LOAD
    ENV_VARS --> ENV_LOAD
```

The TOML configuration file supports nested sections corresponding to option namespaces:

```toml
[cuda]
arch = "sm_80"

[compile_server]
enabled = true
addr = "localhost"
port = 3281
```

Sources: [python/hidet/option.py:106-127](), [python/hidet/option.py:418-430](), [python/hidet/option.py:422-429]()

## Key Option Categories

The configuration system organizes options into several functional categories that control different aspects of Hidet's operation.

### Compilation Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `search_space` | int | 0 | Search space level (0=single, 1=small, 2=large) |
| `cache_operator` | bool | True | Enable operator caching on disk |
| `cache_dir` | path | auto | Cache directory location |
| `parallel_build` | bool | True | Build operators in parallel |
| `num_local_workers` | int | cpu_count() | Worker processes for compilation |

### Runtime Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `runtime_check` | bool | False | Check shapes/dtypes during execution |
| `execution_mode` | str | 'interpreter' | Execution mode: symbolic/interpreter/compilation |
| `parallel_k` | Union[str,int] | 'disabled' | Matrix multiplication k-dimension parallelization |

### Debug Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `debug_enable_var_id` | bool | False | Assign unique IDs to IR variables |
| `debug_show_var_id` | bool | False | Show variable IDs in IR output |
| `debug_dump_graph_visual` | bool | False | Dump graph visualizations |
| `debug_cache_tuning` | bool | False | Cache kernels during tuning |

Sources: [python/hidet/option.py:155-168](), [python/hidet/option.py:169-193](), [python/hidet/option.py:358-364](), [python/hidet/option.py:228-275]()

## Integration with System Components  

The configuration system is deeply integrated with other Hidet components, providing runtime control over compilation and execution behavior.

```mermaid
graph TB
    subgraph "Configuration Flow"
        OPT["Option System<br/>get_option()"]
        CTX["Current Context<br/>OptionContext.current()"]
    end
    
    subgraph "Compilation Integration"
        SEARCH["Search Space<br/>get_search_space()"]
        BUILD["Task Building<br/>build_task()"]
        CACHE["Operator Cache<br/>get_cache_operator()"]
    end
    
    subgraph "Runtime Integration"
        CHECK["Runtime Check<br/>get_runtime_check()"]
        DISPATCH["Dispatch Tables<br/>enabled_idt"]
        EXEC["Execution Mode<br/>get_execution_mode()"]
    end
    
    subgraph "Frontend Integration"
        DYNAMO["Dynamo Backend<br/>process_options()"]
        TORCH["Torch Compile<br/>hidet_backend()"]
    end
    
    CTX --> OPT
    OPT --> SEARCH
    OPT --> CACHE
    OPT --> CHECK
    OPT --> DISPATCH
    OPT --> EXEC
    
    SEARCH --> BUILD
    CHECK --> EXEC
    DISPATCH --> BUILD
    
    DYNAMO --> OPT
    TORCH --> DYNAMO
```

### Frontend Integration

The PyTorch frontend uses configuration options to control compilation behavior:

```python
def process_options(kwargs):
    if mode == 'max-autotune':
        hidet.option.search_space(2)
        hidet.torch.dynamo_config.use_cuda_graph(True)
```

### Runtime Integration

Compiled graphs check runtime options during execution:

```python
if hidet.option.get_runtime_check():
    _check_inputs(self.meta.inputs, inputs)
```

### Dispatch Table Integration

The dispatch table system uses internal options to control optimization strategies:

```python
enabled_idt = hidet.option.internal.dispatch_table.is_interval_dispatch_table_enabled()
split_points = option.internal.dispatch_table.get_split_points()
```

Sources: [python/hidet/graph/frontend/torch/dynamo_backends.py:33-59](), [python/hidet/runtime/compiled_graph.py:464-465](), [python/hidet/runtime/utils/dispatch_table.py:239-240](), [python/hidet/runtime/compiled_task.py:199-200]()

---

# Page: Graph System

# Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/drivers/build_graph.py](python/hidet/drivers/build_graph.py)
- [python/hidet/graph/flow_graph.py](python/hidet/graph/flow_graph.py)
- [python/hidet/graph/impl/graph_impl.py](python/hidet/graph/impl/graph_impl.py)
- [python/hidet/graph/ops/fusion/fused_operator.py](python/hidet/graph/ops/fusion/fused_operator.py)
- [python/hidet/graph/transforms/graph_patterns/matmul_patterns.py](python/hidet/graph/transforms/graph_patterns/matmul_patterns.py)
- [python/hidet/logging.py](python/hidet/logging.py)
- [tests/cuda/test_cuda_graph.py](tests/cuda/test_cuda_graph.py)
- [tests/transforms/test_graph_rewrites.py](tests/transforms/test_graph_rewrites.py)
- [tests/unit_tests/test_vllm_hidet_compile.py](tests/unit_tests/test_vllm_hidet_compile.py)

</details>



The Graph System in Hidet provides the computational graph representation and execution engine. It manages the construction, analysis, optimization, and execution of computation graphs that represent deep learning models. The system transforms symbolic tensor operations into executable kernels while supporting advanced optimizations like operator fusion and memory sharing.

For information about the underlying tensor and operator representations, see [Intermediate Representation](#3.3). For details about graph compilation and kernel generation, see [Compilation Pipeline](#4).

## Core Components

### FlowGraph

The `FlowGraph` class is the central representation of computational graphs in Hidet. It maintains a list of output tensors and optional input tensors, along with the operators that produce them.

```mermaid
graph TB
    subgraph FlowGraph["FlowGraph Class Structure"]
        FG["FlowGraph"]
        FG --> Outputs["outputs: List[Tensor]"]
        FG --> Inputs["inputs: Optional[List[Tensor]]"]
        FG --> Nodes["_nodes: Optional[List[Operator]]"]
        FG --> Usage["_usage_count: Optional[Dict[Tensor, int]]"]
        FG --> Share["_share_map: Optional[Dict[int, int]]"]
    end
    
    subgraph Methods["Key Methods"]
        Forward["forward(inputs) -> List[Tensor]"]
        Build["build(space=0) -> CompiledGraph"]
        Trace["trace_from(tensor, inputs) -> FlowGraph"]
        UpdateNodes["update_nodes()"]
        CudaGraph["cuda_graph() -> CudaGraph"]
    end
    
    FG --> Methods
```

Sources: [python/hidet/graph/flow_graph.py:132-151]()

### Graph Construction and Tracing

Graphs are constructed through symbolic execution, where operations on symbolic tensors create a computation graph. The `trace_from` function walks backward from output tensors to construct the complete graph.

```mermaid
graph LR
    subgraph Construction["Graph Construction Process"]
        ST["Symbolic Tensors"] --> Op["Operators"]
        Op --> OT["Output Tensors"]
        OT --> TF["trace_from()"]
        TF --> FG["FlowGraph"]
    end
    
    subgraph Analysis["Graph Analysis"]
        FG --> GA["graph_analyze()"]
        GA --> FreeVars["Free Variables"]
        GA --> TopoNodes["Topological Order"]
        GA --> UsageCount["Usage Counts"]
    end
```

Sources: [python/hidet/graph/flow_graph.py:604-642](), [python/hidet/graph/impl/graph_impl.py:12-104]()

### Graph Analysis

The graph analysis system performs backward traversal to identify free variables, topologically order operators, and compute tensor usage counts. This analysis is essential for memory optimization and execution planning.

```mermaid
graph TB
    subgraph GraphAnalysis["graph_analyze Function"]
        GA["graph_analyze(outputs, stop_tensors)"]
        GA --> FindNodes["find_all_nodes()"]
        GA --> TopoSort["Topological Sort"]
        GA --> UsageCount["Compute Usage Counts"]
        
        FindNodes --> AllNodes["all_nodes: Dict[Operator, bool]"]
        TopoSort --> SortedNodes["nodes: List[Operator]"]
        UsageCount --> Usage["usage_count: Dict[Tensor, int]"]
    end
    
    subgraph Results["Analysis Results"]
        FreeVars["free_vars: List[Tensor]"]
        SortedNodes
        Usage
    end
    
    GraphAnalysis --> Results
```

Sources: [python/hidet/graph/impl/graph_impl.py:12-104]()

## Graph Execution

Graph execution follows a topological order, running each operator in sequence while managing tensor memory lifecycle based on usage counts.

```mermaid
sequenceDiagram
    participant Client
    participant FlowGraph
    participant MemoryManager
    participant Operators
    participant TensorMap
    
    Client->>FlowGraph: forward(inputs)
    FlowGraph->>FlowGraph: _build_nodes()
    FlowGraph->>TensorMap: Initialize tensor_map
    
    loop For each operator in topological order
        FlowGraph->>TensorMap: Get node inputs
        FlowGraph->>Operators: compiled_task.run_async(inputs)
        Operators-->>FlowGraph: node_outputs
        FlowGraph->>TensorMap: Update tensor_map
        FlowGraph->>MemoryManager: Free unused tensors
    end
    
    FlowGraph-->>Client: Return outputs
```

Sources: [python/hidet/graph/flow_graph.py:226-316]()

## Graph Compilation

The compilation process transforms a `FlowGraph` into a `CompiledGraph` by building kernels for each operator and creating an execution plan.

```mermaid
graph TB
    subgraph Compilation["build_flow_graph Process"]
        FG["FlowGraph"] --> GetWeights["get_graph_weights()"]
        FG --> BuildNodes["graph._build_nodes()"]
        
        GetWeights --> Weights["graph_weights: List[Tensor]"]
        BuildNodes --> Kernels["graph_kernels: List[CompiledTask]"]
        
        Weights --> GraphModule["build_graph_module()"]
        Kernels --> GraphModule
        
        GraphModule --> GM["graph_module: CompiledModule"]
        Weights --> GE["create_graph_execution()"]
        Kernels --> GE
        GE --> GraphExec["graph_execution: GraphExecution"]
        
        GM --> CG["CompiledGraph"]
        GraphExec --> CG
        Weights --> CG
        Kernels --> CG
    end
```

Sources: [python/hidet/drivers/build_graph.py:369-424]()

## Graph Optimization

### Pattern Matching and Rewriting

The system supports sophisticated pattern matching to identify and rewrite computation subgraphs for optimization. Pattern rules are implemented as subclasses of `SubgraphRewriteRule`.

```mermaid
graph TB
    subgraph PatternSystem["Pattern Matching System"]
        SGR["SubgraphRewriteRule"]
        SGR --> TP["TensorPattern"]
        SGR --> MD["MatchDict"]
        SGR --> Source["source() -> List[TensorPattern]"]
        SGR --> Target["target(matched) -> List[Tensor]"]
    end
    
    subgraph Examples["Pattern Examples"]
        MTR["MatmulTransposeRewriteRule"]
        MTR --> Pattern1["transpose(B) + matmul(A, B_T)"]
        Pattern1 --> Rewrite1["matmul_nt(A, B)"]
        
        BMF["BatchedMatmulFlattenRule"]
        BMF --> Pattern2["matmul(A_ND, B_2D)"]
        Pattern2 --> Rewrite2["flatten + matmul + reshape"]
    end
    
    PatternSystem --> Examples
```

Sources: [python/hidet/graph/transforms/graph_patterns/matmul_patterns.py:176-196](), [python/hidet/graph/transforms/graph_patterns/matmul_patterns.py:200-265]()

### Operator Fusion

The fusion system combines multiple operators into a single fused operator to reduce kernel launch overhead and enable advanced optimizations.

```mermaid
graph TB
    subgraph FusionSystem["Operator Fusion System"]
        FusedOp["FusedOperator"]
        FusedTask["FusedTask"]
        FusedGraph["fused_graph: FlowGraph"]
        Anchor["anchor: int"]
        
        FusedOp --> FusedTask
        FusedTask --> FusedGraph
        FusedTask --> Anchor
    end
    
    subgraph FusionProcess["Fusion Process"]
        SelectAnchor["_anchor_op_idx()"]
        SelectAnchor --> NonInjective["Find non-injective ops"]
        NonInjective --> AnchorIdx["anchor_idx: int"]
        
        CreateFused["fused_operator()"]
        CreateFused --> CheckPrologue["Check prologue allowed"]
        CreateFused --> CheckEpilogue["Check epilogue allowed"]
    end
    
    FusionSystem --> FusionProcess
```

Sources: [python/hidet/graph/ops/fusion/fused_operator.py:136-199](), [python/hidet/graph/ops/fusion/fused_operator.py:177-184]()

## Memory Management and Share Maps

The system optimizes memory usage through tensor sharing and usage tracking. Share maps record when output tensors can reuse input tensor memory.

```mermaid
graph TB
    subgraph MemoryOpt["Memory Optimization"]
        ShareMap["share_map: Dict[int, int]"]
        ShareMap --> OutputToInput["output_idx -> input_idx"]
        
        UsageCount["usage_count: Dict[Tensor, int]"]
        UsageCount --> TrackUsage["Track tensor usage"]
        TrackUsage --> FreeMemory["Free when count reaches 0"]
    end
    
    subgraph ShareMapAnalysis["Share Map Analysis"]
        GSMA["graph_analyze_share_map()"]
        GSMA --> NodeShareMap["node.share_map"]
        NodeShareMap --> TensorShareMap["tensor_share_map: Dict[Tensor, Tensor]"]
        TensorShareMap --> GraphShareMap["graph.share_map: Dict[int, int]"]
    end
    
    MemoryOpt --> ShareMapAnalysis
```

Sources: [python/hidet/graph/impl/graph_impl.py:107-138](), [python/hidet/graph/flow_graph.py:196-207]()

## Instrumentation and Debugging

The system provides comprehensive instrumentation for debugging and performance analysis through the `GraphForwardContext` and instrument system.

```mermaid
graph TB
    subgraph Instrumentation["Graph Instrumentation"]
        GFC["GraphForwardContext"]
        GFI["GraphForwardInstrument"]
        
        GFC --> Instruments["instruments: List[GraphForwardInstrument]"]
        GFI --> BeforeGraph["before_graph()"]
        GFI --> AfterGraph["after_graph()"]
        GFI --> BeforeOp["before_operator()"]
        GFI --> AfterOp["after_operator()"]
    end
    
    subgraph InstrumentTypes["Built-in Instruments"]
        Debug["GraphForwardDebugInstrument"]
        Benchmark["GraphForwardBenchmarkInstrument"]
        
        Debug --> DumpOutputs["dump_outputs"]
        Debug --> DumpOps["dump_op"]
        Debug --> PrintSummary["print_summary"]
        
        Benchmark --> Warmup["warmup runs"]
        Benchmark --> Timing["timing measurements"]
    end
    
    Instrumentation --> InstrumentTypes
```

Sources: [python/hidet/graph/flow_graph.py:31-129]()

## Integration with Other Systems

The Graph System integrates closely with other Hidet components:

- **Frontend Integration**: Receives graphs from PyTorch and ONNX frontends (see [Frontend Integration](#2))
- **IR System**: Converts graph operators to Hidet IR tasks (see [Intermediate Representation](#3.3))
- **Runtime System**: Produces CompiledGraph for execution (see [Runtime System](#3.4))
- **CUDA Backend**: Supports CUDA graph creation for GPU acceleration (see [CUDA Backend](#6))

```mermaid
graph LR
    subgraph Integration["System Integration"]
        Frontend["Frontend Systems"] --> FlowGraph["FlowGraph"]
        FlowGraph --> Analysis["Graph Analysis"]
        Analysis --> Optimization["Graph Optimization"]
        Optimization --> Compilation["Graph Compilation"]
        Compilation --> Runtime["Runtime System"]
        
        FlowGraph --> CudaGraph["CUDA Graph"]
        FlowGraph --> HipGraph["HIP Graph"]
    end
```

Sources: [python/hidet/graph/flow_graph.py:420-447](), [python/hidet/graph/flow_graph.py:449-476]()

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/backend/codegen.py](python/hidet/backend/codegen.py)
- [python/hidet/ir/__init__.py](python/hidet/ir/__init__.py)
- [python/hidet/ir/builders/func_builder.py](python/hidet/ir/builders/func_builder.py)
- [python/hidet/ir/dialects/pattern.py](python/hidet/ir/dialects/pattern.py)
- [python/hidet/ir/expr.py](python/hidet/ir/expr.py)
- [python/hidet/ir/func.py](python/hidet/ir/func.py)
- [python/hidet/ir/stmt.py](python/hidet/ir/stmt.py)
- [python/hidet/ir/type.py](python/hidet/ir/type.py)
- [python/hidet/lang/__init__.py](python/hidet/lang/__init__.py)
- [python/hidet/lang/transpiler.py](python/hidet/lang/transpiler.py)

</details>



## Purpose and Scope

Hidet's Intermediate Representation (IR) is the core abstraction layer that represents computations in a target-independent manner. The IR serves as the bridge between frontend frameworks (PyTorch, ONNX) and backend code generation (CUDA, CPU). This document covers the structure, components, and manipulation of Hidet's IR system.

For information about how Python code is transpiled into IR, see [Configuration System](#3.1). For details about IR transformation passes and optimizations, see [Pass System](#4.2). For code generation from IR to target languages, see [Code Generation](#4.3).

## IR Node Hierarchy

All IR components inherit from a common base class and form a structured hierarchy representing different aspects of computation.

### Core IR Structure

```mermaid
graph TD
    Node["Node<br/>(ir.node.Node)"]
    
    Node --> Expr["Expr<br/>(ir.expr.Expr)"]
    Node --> Stmt["Stmt<br/>(ir.stmt.Stmt)"] 
    Node --> BaseType["BaseType<br/>(ir.type.BaseType)"]
    Node --> Function["Function<br/>(ir.func.Function)"]
    Node --> IRModule["IRModule<br/>(ir.module.IRModule)"]
    
    Expr --> BinaryExpr["BinaryExpr"]
    Expr --> UnaryExpr["UnaryExpr"]
    Expr --> Var["Var"]
    Expr --> Constant["Constant"]
    Expr --> Call["Call"]
    Expr --> TensorElement["TensorElement"]
    
    BinaryExpr --> Add["Add"]
    BinaryExpr --> Sub["Sub"] 
    BinaryExpr --> Multiply["Multiply"]
    BinaryExpr --> LessThan["LessThan"]
    
    Stmt --> DeclareStmt["DeclareStmt"]
    Stmt --> AssignStmt["AssignStmt"]
    Stmt --> ForStmt["ForStmt"]
    Stmt --> IfStmt["IfStmt"]
    Stmt --> ReturnStmt["ReturnStmt"]
    
    BaseType --> DataType["DataType"]
    BaseType --> TensorType["TensorType"]
    BaseType --> PointerType["PointerType"]
    BaseType --> FuncType["FuncType"]
```

Sources: [python/hidet/ir/node.py](), [python/hidet/ir/expr.py:29-296](), [python/hidet/ir/stmt.py:184-326](), [python/hidet/ir/type.py:23-344](), [python/hidet/ir/func.py:28-101]()

## Expression System

The expression system represents values, computations, and memory accesses in the IR. All expressions inherit from the `Expr` base class.

### Expression Types and Operations

```mermaid
graph TD
    subgraph "Arithmetic Expressions"
        Add["Add<br/>a + b"]
        Sub["Sub<br/>a - b"] 
        Multiply["Multiply<br/>a * b"]
        Div["Div<br/>a / b"]
        Mod["Mod<br/>a % b"]
    end
    
    subgraph "Comparison Expressions"
        LessThan["LessThan<br/>a < b"]
        LessEqual["LessEqual<br/>a <= b"]
        Equal["Equal<br/>a == b"]
        NotEqual["NotEqual<br/>a != b"]
    end
    
    subgraph "Logical Expressions"
        LogicalAnd["LogicalAnd<br/>a && b"]
        LogicalOr["LogicalOr<br/>a || b"]
        LogicalNot["LogicalNot<br/>!a"]
    end
    
    subgraph "Bitwise Expressions"
        BitwiseAnd["BitwiseAnd<br/>a & b"]
        BitwiseOr["BitwiseOr<br/>a | b"]
        BitwiseXor["BitwiseXor<br/>a ^ b"]
        BitwiseNot["BitwiseNot<br/>~a"]
        LeftShift["LeftShift<br/>a << b"]
        RightShift["RightShift<br/>a >> b"]
    end
    
    subgraph "Memory Access"
        TensorElement["TensorElement<br/>tensor[i, j]"]
        TensorSlice["TensorSlice<br/>tensor[i:j, :]"]
        Address["Address<br/>&expr"]
        Dereference["Dereference<br/>*ptr"]
    end
    
    subgraph "Control Flow"
        IfThenElse["IfThenElse<br/>cond ? then : else"]
        Call["Call<br/>func(args...)"]
    end
    
    subgraph "Values"
        Var["Var<br/>variable reference"]
        Constant["Constant<br/>literal value"]
        Cast["Cast<br/>(type)expr"]
    end
```

Sources: [python/hidet/ir/expr.py:282-408](), [python/hidet/ir/expr.py:410-576]()

### Variable and Constant Representations

Variables (`Var`) represent named storage locations with associated types, while constants (`Constant`) represent literal values with compile-time known values.

| Expression Type | Purpose | Key Fields | Example |
|-----------------|---------|------------|---------|
| `Var` | Named variables | `hint`, `type`, `name` | Thread indices, loop variables |
| `Constant` | Literal values | `value`, `type` | Integer/float literals, arrays |
| `SymbolVar` | Symbolic variables | `name`, `dtype` | Shape dimensions, parameters |
| `TensorElement` | Array indexing | `base`, `indices` | `a[i, j]` tensor access |
| `Call` | Function calls | `func_var`, `args` | Primitive function invocations |

Sources: [python/hidet/ir/expr.py:578-617](), [python/hidet/ir/expr.py:468-532](), [python/hidet/ir/expr.py:410-440](), [python/hidet/ir/expr.py:442-449]()

## Statement System

Statements represent control flow, side effects, and program structure. They form the sequential execution backbone of IR functions.

### Statement Types and Control Flow

```mermaid
graph TD
    subgraph "Declaration and Assignment"
        DeclareStmt["DeclareStmt<br/>type var = init;"]
        AssignStmt["AssignStmt<br/>var = value;"]
        BufferStoreStmt["BufferStoreStmt<br/>buf[indices] = value;"]
    end
    
    subgraph "Control Flow"
        IfStmt["IfStmt<br/>if (cond) { ... } else { ... }"]
        ForStmt["ForStmt<br/>for (var = 0; var < extent; var++) { ... }"]
        WhileStmt["WhileStmt<br/>while (cond) { ... }"]
        ForMappingStmt["ForMappingStmt<br/>parallel/vectorized loops"]
    end
    
    subgraph "Function Control"
        ReturnStmt["ReturnStmt<br/>return value;"]
        BreakStmt["BreakStmt<br/>break;"]
        ContinueStmt["ContinueStmt<br/>continue;"]
    end
    
    subgraph "Specialized Statements"
        LaunchKernelStmt["LaunchKernelStmt<br/>kernel<<<grid, block>>>(args)"]
        AsmStmt["AsmStmt<br/>inline assembly"]
        AssertStmt["AssertStmt<br/>assert(condition)"]
        BlackBoxStmt["BlackBoxStmt<br/>arbitrary code template"]
    end
    
    subgraph "Composition"
        SeqStmt["SeqStmt<br/>sequential composition"]
        LetStmt["LetStmt<br/>local bindings"]
        EvaluateStmt["EvaluateStmt<br/>expression evaluation"]
    end
```

Sources: [python/hidet/ir/stmt.py:194-327](), [python/hidet/ir/stmt.py:328-353]()

### Loop Attributes and Optimization Hints

The `ForStmt` includes an `attr` field of type `ForStmtAttr` that provides optimization hints to the compiler:

| Attribute | Syntax | Purpose | Example |
|-----------|--------|---------|---------|
| Unroll | `u`, `u4`, `u+` | Loop unrolling control | `u4` unrolls with factor 4 |
| Parallel | `p`, `p8` | Parallel execution | `p8` uses 8 threads |
| Default | `.` | No special optimization | Regular sequential loop |

Sources: [python/hidet/ir/stmt.py:58-182](), [python/hidet/ir/stmt.py:242-253]()

## Type System

The type system defines data representations, memory layouts, and function signatures in the IR.

### Type Hierarchy and Relationships

```mermaid
graph TD
    BaseType["BaseType<br/>(base class)"]
    
    BaseType --> DataType["DataType<br/>(scalar types)"]
    BaseType --> TensorType["TensorType<br/>(multi-dimensional arrays)"]
    BaseType --> PointerType["PointerType<br/>(memory pointers)"]
    BaseType --> TensorPointerType["TensorPointerType<br/>(tensor pointers)"]
    BaseType --> FuncType["FuncType<br/>(function signatures)"]
    BaseType --> VoidType["VoidType<br/>(void/unit type)"]
    BaseType --> StringType["StringType<br/>(string literals)"]
    BaseType --> ArrayType["ArrayType<br/>(fixed-size arrays)"]
    BaseType --> ReferenceType["ReferenceType<br/>(references)"]
    BaseType --> OpaqueType["OpaqueType<br/>(external types)"]
    
    DataType --> IntegerTypes["int8, int32, int64<br/>uint8, uint32, uint64"]
    DataType --> FloatTypes["float16, float32, float64<br/>bfloat16, tfloat32"]
    DataType --> VectorTypes["float16x2, float32x4<br/>int8x4, uint32x2"]
    DataType --> SpecialTypes["boolean, complex64<br/>float8_e4m3, float8_e5m2"]
    
    TensorType --> Shape["shape: Tuple[Expr, ...]"]
    TensorType --> Layout["layout: DataLayout"]
    TensorType --> DType["dtype: DataType"]
```

Sources: [python/hidet/ir/type.py:23-344](), [python/hidet/ir/type.py:67-207](), [python/hidet/ir/type.py:209-344]()

### Type Operations and Conversions

The type system supports various operations for creating composite types and performing conversions:

| Operation | Syntax | Purpose | Example |
|-----------|--------|---------|---------|
| Pointer creation | `~type` | Create pointer type | `~int32` → `PointerType(int32)` |
| Array creation | `type[size]` | Create array type | `float32[16]` → `ArrayType(float32, 16)` |
| Tensor creation | `type[shape]` | Create tensor type | `float32[8, 16]` → `TensorType(float32, [8, 16])` |
| Type casting | `type(value)` | Cast or create constant | `int32(42)` → `Constant(42, int32)` |

Sources: [python/hidet/ir/type.py:24-41](), [python/hidet/ir/type.py:118-122](), [python/hidet/ir/type.py:346-428]()

## Function and Module System

Functions and modules provide the organizational structure for IR code, representing callable units and compilation boundaries.

### Function Representation

```mermaid
graph TD
    Function["Function"]
    Function --> FuncName["name: str"]
    Function --> FuncKind["kind: str"]
    Function --> FuncParams["params: List[Var]"]
    Function --> FuncBody["body: Stmt"]
    Function --> FuncRetType["ret_type: BaseType"]
    Function --> FuncAttrs["attrs: Dict[str, Any]"]
    
    FuncKind --> CudaKernel["'cuda_kernel'<br/>GPU kernel function"]
    FuncKind --> CudaInternal["'cuda_internal'<br/>GPU device function"]
    FuncKind --> CpuKernel["'cpu_kernel'<br/>CPU kernel function"]
    FuncKind --> CpuInternal["'cpu_internal'<br/>CPU internal function"]
    FuncKind --> Public["'public'<br/>exported function"]
    FuncKind --> HipKernel["'hip_kernel'<br/>HIP kernel function"]
    
    FuncAttrs --> GridDim["'cuda.grid_dim'<br/>kernel launch grid"]
    FuncAttrs --> BlockDim["'cuda.block_dim'<br/>kernel launch block"]
    FuncAttrs --> ClusterDim["'cuda.cluster_dim'<br/>cluster dimensions"]
    FuncAttrs --> DynSmem["'cuda.dynamic_smem_bytes'<br/>shared memory"]
    FuncAttrs --> MinBlocks["'cuda.min_blocks'<br/>launch bounds"]
```

Sources: [python/hidet/ir/func.py:28-101](), [python/hidet/ir/builders/func_builder.py:22-89]()

### IRModule Structure

An `IRModule` serves as a compilation unit containing multiple functions and their dependencies:

| Component | Type | Purpose |
|-----------|------|---------|
| `functions` | `Dict[str, Function]` | Named functions in the module |
| `global_vars` | `Dict[str, Var]` | Global variable declarations |
| `extern_functions` | `Dict[str, Var]` | External function references |
| `namespace` | `str` | Module namespace for name resolution |
| `include_headers` | `List[str]` | Required header files for codegen |

Sources: [python/hidet/ir/module.py](), [python/hidet/backend/codegen.py:292-325]()

## IR Construction and Manipulation

The IR provides both imperative builders and functional construction methods for creating and transforming IR structures.

### Expression Construction Patterns

```mermaid
graph LR
    subgraph "Direct Construction"
        DirectExpr["Add(a, b)<br/>Var('x', int32)<br/>Constant(42, int32)"]
    end
    
    subgraph "Operator Overloading"
        OpExpr["a + b<br/>a < b<br/>a[i, j]"]
    end
    
    subgraph "Helper Functions"
        HelperExpr["var('x', 'int32')<br/>cast(expr, 'float32')<br/>call(func, args)"]
    end
    
    subgraph "Type Factories"
        TypeExpr["int32(42)<br/>float32[8, 16]<br/>tensor_type('float32', [8, 16])"]
    end
    
    DirectExpr --> IRExpr["IR Expression Tree"]
    OpExpr --> IRExpr
    HelperExpr --> IRExpr
    TypeExpr --> IRExpr
```

Sources: [python/hidet/ir/expr.py:45-173](), [python/hidet/ir/expr.py:664-950](), [python/hidet/ir/type.py:346-428]()

### FunctionBuilder for IR Construction

The `FunctionBuilder` provides an imperative interface for constructing functions with proper scoping and control flow:

```mermaid
graph TD
    FunctionBuilder["FunctionBuilder"]
    FunctionBuilder --> EnterScope["__enter__()<br/>start function scope"]
    FunctionBuilder --> AddParams["extend_params(params)<br/>add function parameters"]
    FunctionBuilder --> BuildBody["Statement building methods<br/>assign(), for_loop(), if_stmt()"]
    FunctionBuilder --> SetAttrs["extend_attrs(attrs)<br/>set function attributes"]
    FunctionBuilder --> ExitScope["__exit__()<br/>finish function"]
    FunctionBuilder --> GetFunc["get() -> Function<br/>retrieve built function"]
    
    BuildBody --> StmtBuilder["StmtBuilder<br/>(inherited methods)"]
    StmtBuilder --> AssignMethod["assign(var, value)"]
    StmtBuilder --> ForMethod["for_loop(var, extent)"]
    StmtBuilder --> IfMethod["if_stmt(condition)"]
    StmtBuilder --> DeclareMethod["declare(var, init)"]
```

Sources: [python/hidet/ir/builders/func_builder.py:22-89](), [python/hidet/ir/builders/stmt_builder.py]()

## Code Generation from IR

The IR is designed to be target-independent, with specialized code generators for different backends.

### Code Generation Pipeline

```mermaid
graph LR
    IRModule["IRModule<br/>(target-independent)"]
    
    IRModule --> CudaCodegen["CUDACodegen<br/>(cuda backend)"]
    IRModule --> HipCodegen["HIPCodegen<br/>(hip backend)"]
    IRModule --> CpuCodegen["CPUCodegen<br/>(cpu backend)"]
    
    CudaCodegen --> CudaHeaders["CUDA Headers<br/>cuda_fp16.h<br/>cooperative_groups.h"]
    CudaCodegen --> CudaCode["CUDA C++ Code<br/>__global__ kernels<br/>__device__ functions"]
    
    HipCodegen --> HipHeaders["HIP Headers<br/>hip/hip_runtime.h"]
    HipCodegen --> HipCode["HIP C++ Code<br/>__global__ kernels<br/>__device__ functions"]
    
    CpuCodegen --> CpuHeaders["CPU Headers<br/>immintrin.h<br/>omp.h"]
    CpuCodegen --> CpuCode["C++ Code<br/>parallel loops<br/>vector operations"]
```

Sources: [python/hidet/backend/codegen.py:41-99](), [python/hidet/backend/codegen.py:801-910](), [python/hidet/backend/codegen.py:912-975]()

### Visitor Pattern for IR Traversal

The code generation uses the visitor pattern implemented through functors to traverse and transform IR nodes:

| Functor Class | Purpose | Key Methods |
|---------------|---------|-------------|
| `ModuleFunctor` | Module-level traversal | `visit_IRModule`, `visit_Function` |
| `StmtFunctor` | Statement traversal | `visit_ForStmt`, `visit_IfStmt`, `visit_DeclareStmt` |
| `ExprFunctor` | Expression traversal | `visit_Add`, `visit_Var`, `visit_Constant` |
| `TypeFunctor` | Type traversal | `visit_DataType`, `visit_TensorType` |

Sources: [python/hidet/ir/functors/](), [python/hidet/backend/codegen.py:41-58]()

---

# Page: Runtime System

# Runtime System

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



## Purpose and Scope

The Runtime System handles the execution of compiled graphs and tasks in Hidet. It manages memory allocation, device contexts, kernel dispatch, and provides the interface between the high-level graph representation and low-level kernel execution. This system is responsible for executing `CompiledGraph` instances that result from the compilation pipeline.

For information about the compilation process that produces these runtime artifacts, see [Task Compilation](#4.1). For details about the underlying graph representation, see [Graph System](#3.2). For configuration options that control runtime behavior, see [Configuration System](#3.1).

## Core Runtime Architecture

The runtime system consists of several interconnected components that manage execution from high-level compiled graphs down to individual kernel launches.

### Runtime Component Overview

```mermaid
graph TB
    subgraph "Execution Layer"
        CG["CompiledGraph<br/>(compiled_graph.py)"]
        CT["CompiledTask<br/>(compiled_task.py)"]
    end
    
    subgraph "Memory Management"
        ST["Storage<br/>(storage.py)"]
        MP["MemoryPool<br/>(storage.py)"]
        WS["Workspace<br/>Management"]
    end
    
    subgraph "Dynamic Dispatch"
        DT["DispatchTable<br/>(dispatch_table.py)"]
        IDT["IntervalsDispatchTable"]
        PDT["PointsDispatchTable"]
        GDT["GraphIntervalDispatchTable"]
    end
    
    subgraph "Device Integration"
        DEV["Device<br/>(device.py)"]
        CUDA["CUDA Backend"]
        HIP["HIP Backend"]
        CPU["CPU Backend"]
    end
    
    subgraph "Configuration"
        OPT["OptionContext<br/>(option.py)"]
        RT_CHECK["Runtime Checks"]
    end
    
    CG --> CT
    CG --> ST
    CG --> DT
    CG --> DEV
    CT --> DT
    CT --> ST
    ST --> MP
    DT --> IDT
    DT --> PDT
    DT --> GDT
    DEV --> CUDA
    DEV --> HIP
    DEV --> CPU
    OPT --> CG
    OPT --> CT
    OPT --> RT_CHECK
```

Sources: [python/hidet/runtime/compiled_graph.py:1-127](), [python/hidet/runtime/compiled_task.py:1-75](), [python/hidet/runtime/storage.py:1-50](), [python/hidet/runtime/utils/dispatch_table.py:32-56]()

## CompiledGraph Execution

`CompiledGraph` is the primary execution unit that represents a complete model ready for inference. It manages the execution of multiple interconnected operators through a planned sequence of kernel launches.

### CompiledGraph Execution Flow

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["Input Tensors"]
        SHAPES["_update_symbol_dims()"]
        CHECK["_check_inputs()"]
    end
    
    subgraph "Execution Path Selection"
        DISPATCH_CHECK["symbol_dims in dispatch_table?"]
        FAST_PATH["_run_fast_path()"]
        SLOW_PATH["_run_slow_path()"]
    end
    
    subgraph "Fast Path Execution"
        CREATE_OUT["_create_outputs()"]
        WORKSPACE["_prepare_workspace()"]
        KERNEL_ARRAY["dispatch_table[symbol_dims]"]
        LAUNCH["_launch(*inputs, *outputs, kernel_array)"]
    end
    
    subgraph "Slow Path Execution"
        INTERPRET["Interpret graph_execution"]
        PROFILE["Profile candidates"]
        UPDATE_DT["dispatch_table.update_symbol_table()"]
    end
    
    INPUT --> SHAPES
    SHAPES --> CHECK
    CHECK --> DISPATCH_CHECK
    DISPATCH_CHECK -->|"Yes"| FAST_PATH
    DISPATCH_CHECK -->|"No"| SLOW_PATH
    FAST_PATH --> CREATE_OUT
    CREATE_OUT --> WORKSPACE
    WORKSPACE --> KERNEL_ARRAY
    KERNEL_ARRAY --> LAUNCH
    SLOW_PATH --> INTERPRET
    INTERPRET --> PROFILE
    PROFILE --> UPDATE_DT
```

Sources: [python/hidet/runtime/compiled_graph.py:450-477](), [python/hidet/runtime/compiled_graph.py:336-348](), [python/hidet/runtime/compiled_graph.py:350-404]()

### Graph Execution Instruction Processing

The `GraphExecution` structure defines how operators are connected and executed within a compiled graph:

| Component | Type | Purpose |
|-----------|------|---------|
| `weights_index` | `List[int]` | Maps weight tensors to execution indices |
| `inputs_index` | `List[int]` | Maps input tensors to execution indices |
| `instructions` | `List[GraphExecutionInstruction]` | Ordered sequence of kernel launches |
| `outputs_index` | `List[int]` | Maps output tensors to execution indices |
| `tensor_device` | `List[str]` | Device placement for each tensor |

Each `GraphExecutionInstruction` contains:
- `task_idx`: Index of the `CompiledTask` to execute
- `inputs`: Execution indices of input tensors
- `outputs`: Execution indices of output tensors  
- `free`: Execution indices of tensors to deallocate

Sources: [python/hidet/runtime/compiled_graph.py:55-70](), [python/hidet/runtime/compiled_graph.py:364-393]()

## CompiledTask Management

`CompiledTask` represents individual operators with potentially multiple implementation candidates. The runtime selects the best candidate based on input shapes and cached performance data.

### CompiledTask Execution Pipeline

```mermaid
graph TB
    subgraph "Task Initialization"
        TASK_DIR["task_dir"]
        META["TaskMetaData"]
        MODULE["CompiledModule"]
        CANDIDATES["List[CompiledFunction]"]
        DT_CONSTRUCT["construct_dispatch_table()"]
    end
    
    subgraph "Runtime Execution"
        INPUTS["Input Tensors"]
        CHECK_INPUTS["_check_inputs()"]
        CREATE_OUTPUTS["create_outputs()"]
        PICK_CANDIDATE["pick_best_candidate()"]
        EXECUTE["candidate(*inputs, *outputs)"]
    end
    
    subgraph "Candidate Selection"
        CACHED["Cached in dispatch_table?"]
        BENCHMARK["Benchmark candidates"]
        UPDATE_CACHE["Update dispatch_table"]
    end
    
    TASK_DIR --> META
    META --> MODULE
    MODULE --> CANDIDATES
    CANDIDATES --> DT_CONSTRUCT
    
    INPUTS --> CHECK_INPUTS
    CHECK_INPUTS --> CREATE_OUTPUTS
    CREATE_OUTPUTS --> PICK_CANDIDATE
    PICK_CANDIDATE --> CACHED
    CACHED -->|"Yes"| EXECUTE
    CACHED -->|"No"| BENCHMARK
    BENCHMARK --> UPDATE_CACHE
    UPDATE_CACHE --> EXECUTE
```

Sources: [python/hidet/runtime/compiled_task.py:68-75](), [python/hidet/runtime/compiled_task.py:182-207](), [python/hidet/runtime/compiled_task.py:175-180]()

## Memory Management System

The storage system provides device-aware memory allocation with pooling and automatic cleanup. It supports cross-device transfers and asynchronous operations.

### Storage and Memory Pool Architecture

```mermaid
graph TB
    subgraph "Storage Interface"
        STORAGE["Storage"]
        NEW["Storage.new()"]
        CONVERT["Storage._convert()"]
    end
    
    subgraph "Memory APIs"
        CUDA_API["CudaMemoryAPI"]
        HIP_API["HipMemoryAPI"]
        CPU_API["CpuMemoryAPI"]
        HOST_API["CUDAHostMemoryAPI"]
    end
    
    subgraph "Memory Pools"
        POOL["MemoryPool"]
        DEVICE_POOLS["DeviceMemoryPools"]
        BLOCKS["memory_blocks"]
        RESERVED["reserved_size"]
    end
    
    subgraph "Allocation Flow"
        MALLOC["malloc(nbytes)"]
        BLOCK_SEARCH["Search memory_blocks"]
        API_MALLOC["memory_api.malloc()"]
        OOM["Out of Memory?"]
        GC["gc.collect() + clear()"]
    end
    
    NEW --> DEVICE_POOLS
    DEVICE_POOLS --> POOL
    POOL --> CUDA_API
    POOL --> HIP_API
    POOL --> CPU_API
    POOL --> HOST_API
    
    MALLOC --> BLOCK_SEARCH
    BLOCK_SEARCH -->|"Found"| STORAGE
    BLOCK_SEARCH -->|"Not Found"| API_MALLOC
    API_MALLOC --> OOM
    OOM -->|"Yes"| GC
    OOM -->|"No"| STORAGE
    GC --> API_MALLOC
```

Sources: [python/hidet/runtime/storage.py:159-202](), [python/hidet/runtime/storage.py:379-451](), [python/hidet/runtime/storage.py:57-157]()

### Workspace Management

Compiled graphs require workspace memory for intermediate computations. The system manages separate workspaces for different device types:

| Workspace Type | Usage | Management |
|----------------|-------|------------|
| CPU Workspace | Host computations | Per-graph allocation via `Storage.new()` |
| CUDA Workspace | GPU computations | Global shared `torch.empty()` buffer |
| HIP Workspace | AMD GPU computations | Per-graph allocation via `Storage.new()` |

Sources: [python/hidet/runtime/compiled_graph.py:308-334](), [python/hidet/runtime/compiled_graph.py:323-328]()

## Dispatch Table System

Dispatch tables enable dynamic kernel selection based on runtime input shapes. Different table types handle various optimization scenarios.

### Dispatch Table Implementations

```mermaid
graph TB
    subgraph "Base Interface"
        DT["DispatchTable"]
        PICK["pick_best_candidate()"]
        RECORD["_record_candidate_selection()"]
    end
    
    subgraph "Points-Based Dispatch"
        PDT["PointsDispatchTable"]
        SYMBOL_VALUES["_get_symbol_values()"]
        CACHE_LOOKUP["dispatch_table[key]"]
        APPEND_ENTRY["_append_dispatch_table_entry()"]
    end
    
    subgraph "Interval-Based Dispatch"
        IDT["IntervalsDispatchTable"]
        INTERVALS["intervals: List[Dict]"]
        SPLIT_POINTS["split_points"]
        RANGE_LOOKUP["range-based lookup"]
    end
    
    subgraph "Graph-Level Dispatch"
        GDT["GraphIntervalDispatchTable"]
        KERNEL_ARRAYS["List[kernel_array]"]
        INTEGER_LOOKUP["dispatch_table[symbol_val]"]
    end
    
    DT --> PDT
    DT --> IDT
    PDT --> SYMBOL_VALUES
    PDT --> CACHE_LOOKUP
    PDT --> APPEND_ENTRY
    
    IDT --> INTERVALS
    IDT --> SPLIT_POINTS
    IDT --> RANGE_LOOKUP
    
    GDT --> KERNEL_ARRAYS
    GDT --> INTEGER_LOOKUP
```

Sources: [python/hidet/runtime/utils/dispatch_table.py:32-74](), [python/hidet/runtime/utils/dispatch_table.py:401-489](), [python/hidet/runtime/utils/dispatch_table.py:121-399](), [python/hidet/runtime/utils/dispatch_table.py:491-624]()

### Dynamic Shape Handling

The interval dispatch table handles operators with dynamic dimensions by:

1. **Identifying Dynamic Dimensions**: Finding string symbols in tensor shapes
2. **Creating Intervals**: Splitting the dynamic range using configurable `split_points`
3. **Benchmarking**: Testing candidates at interval boundaries
4. **Runtime Lookup**: Finding the interval containing the actual shape value

Key configuration options:
- `internal.dispatch_table.enabled_idt`: Enable interval dispatch tables
- `internal.dispatch_table.split_points`: Range boundaries for interval creation

Sources: [python/hidet/runtime/utils/dispatch_table.py:216-234](), [python/hidet/runtime/utils/dispatch_table.py:186-206](), [python/hidet/option.py:379-400]()

## Device and Backend Integration

The runtime system abstracts device management while providing specialized support for CUDA, HIP, and CPU backends.

### Device Context Management

```mermaid
graph TB
    subgraph "Device Abstraction"
        DEVICE["Device(kind, id)"]
        INSTANTIATE["instantiate_device()"]
        CUDA_DEV["Device('cuda', id)"]
        HIP_DEV["Device('hip', id)"]
        CPU_DEV["Device('cpu', None)"]
    end
    
    subgraph "CUDA Integration"
        CUDA_GRAPH["CudaGraph"]
        CUDA_STREAM["Stream"]
        CUDA_WORKSPACE["Global CUDA Workspace"]
        CUDA_MEMCPY["hidet.cuda.memcpy()"]
    end
    
    subgraph "HIP Integration"
        HIP_GRAPH["HipGraph"]
        HIP_STREAM["HIP Stream"]
        HIP_WORKSPACE["HIP Workspace"]
        HIP_MEMCPY["hidet.hip.memcpy()"]
    end
    
    subgraph "CPU Integration"
        CPU_MALLOC["crt.malloc()"]
        CPU_FREE["crt.free()"]
    end
    
    DEVICE --> CUDA_DEV
    DEVICE --> HIP_DEV  
    DEVICE --> CPU_DEV
    
    CUDA_DEV --> CUDA_GRAPH
    CUDA_DEV --> CUDA_STREAM
    CUDA_DEV --> CUDA_WORKSPACE
    CUDA_DEV --> CUDA_MEMCPY
    
    HIP_DEV --> HIP_GRAPH
    HIP_DEV --> HIP_STREAM
    HIP_DEV --> HIP_WORKSPACE
    HIP_DEV --> HIP_MEMCPY
    
    CPU_DEV --> CPU_MALLOC
    CPU_DEV --> CPU_FREE
```

Sources: [python/hidet/runtime/device.py](), [python/hidet/runtime/storage.py:206-239](), [python/hidet/runtime/compiled_graph.py:479-542]()

### CUDA Graph Integration

For static models, the runtime can create CUDA graphs to reduce launch overhead:

1. **Graph Creation**: `CompiledGraph.cuda_graph()` creates a `CudaGraph` instance
2. **Input Preparation**: Generate dummy inputs matching the model's signature
3. **Capture**: Record the kernel launch sequence into a CUDA graph
4. **Execution**: Replay the captured graph for subsequent runs

Requirements for CUDA graph creation:
- All tensors must be on CUDA devices
- No dynamic shapes or symbols
- No CPU tensors in the execution plan

Sources: [python/hidet/runtime/compiled_graph.py:479-542](), [python/hidet/graph/frontend/torch/dynamo_backends.py:123-127]()

## Runtime Configuration and Optimization

The runtime system is controlled by various configuration options that affect performance and behavior.

### Key Runtime Options

| Option | Default | Purpose |
|--------|---------|---------|
| `runtime_check` | `False` | Enable shape/dtype validation |
| `execution_mode` | `'interpreter'` | Operator execution mode |
| `internal.dispatch_table.enabled_idt` | `True` | Enable interval dispatch tables |
| `cache_operator` | `True` | Cache compiled operators |
| `parallel_build` | `True` | Parallel operator compilation |

### Runtime Validation

When `runtime_check` is enabled, the system validates:
- Input tensor shapes match expected signatures
- Device placement consistency
- Data type compatibility
- Symbol value consistency across dynamic dimensions

Sources: [python/hidet/option.py:262-267](), [python/hidet/option.py:1010-1031](), [python/hidet/runtime/compiled_task.py:297-359]()

The runtime system provides the execution foundation for Hidet's compiled models, managing the complex interactions between memory, devices, and dynamic kernel selection while maintaining high performance through caching and optimization strategies.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/backend/build.py](python/hidet/backend/build.py)
- [python/hidet/backend/codegen.py](python/hidet/backend/codegen.py)
- [python/hidet/graph/operator.py](python/hidet/graph/operator.py)
- [python/hidet/graph/transforms/fuse_operator.py](python/hidet/graph/transforms/fuse_operator.py)
- [python/hidet/ir/__init__.py](python/hidet/ir/__init__.py)
- [python/hidet/ir/builders/func_builder.py](python/hidet/ir/builders/func_builder.py)
- [python/hidet/ir/dialects/pattern.py](python/hidet/ir/dialects/pattern.py)
- [python/hidet/ir/expr.py](python/hidet/ir/expr.py)
- [python/hidet/ir/func.py](python/hidet/ir/func.py)
- [python/hidet/ir/stmt.py](python/hidet/ir/stmt.py)
- [python/hidet/ir/task.py](python/hidet/ir/task.py)
- [python/hidet/ir/type.py](python/hidet/ir/type.py)
- [python/hidet/lang/__init__.py](python/hidet/lang/__init__.py)
- [python/hidet/lang/transpiler.py](python/hidet/lang/transpiler.py)

</details>



The compilation pipeline is Hidet's core system that transforms high-level computational graphs and tasks into optimized, executable code for target hardware. This system takes input from the frontend integration layers and produces compiled kernels that can be executed by the runtime system.

For information about graph-level operations and operator fusion, see [Graph System](#3.2). For details about the runtime execution of compiled code, see [Runtime System](#3.4). For specifics about IR transformation passes, see [Pass System](#4.2).

## Pipeline Overview

The compilation pipeline operates on multiple levels, transforming representations from symbolic graphs down to hardware-specific machine code. The process involves graph optimization, task compilation, IR transformation, code generation, and source compilation.

```mermaid
graph TB
    subgraph "Input"
        FG["FlowGraph"]
        TASK["Task"]
    end
    
    subgraph "Graph Level"
        FUSE["FuseOperatorPass"]
        PART["Graph Partitioning"]
    end
    
    subgraph "Task Level"
        IMPL["task.implement()"]
        SCHED["Auto Scheduler"]
        IRMOD["IRModule"]
    end
    
    subgraph "IR Level"
        TRANS["IR Transformations"]
        PASS["Pass Pipeline"]
        OPT["Optimization"]
    end
    
    subgraph "Code Generation"
        CODEGEN["Codegen"]
        CUDA_CG["CUDACodegen"]
        CPU_CG["CPUCodegen"]
        HIP_CG["HIPCodegen"]
    end
    
    subgraph "Source Compilation"
        SRC["Source Code"]
        NVCC["NVCC"]
        GCC["GCC"] 
        HIPCC["HIPCC"]
        BIN["Compiled Binary"]
    end
    
    FG --> FUSE
    FUSE --> PART
    PART --> TASK
    TASK --> IMPL
    IMPL --> SCHED
    SCHED --> IRMOD
    IRMOD --> TRANS
    TRANS --> PASS
    PASS --> OPT
    OPT --> CODEGEN
    CODEGEN --> CUDA_CG
    CODEGEN --> CPU_CG
    CODEGEN --> HIP_CG
    CUDA_CG --> SRC
    CPU_CG --> SRC
    HIP_CG --> SRC
    SRC --> NVCC
    SRC --> GCC
    SRC --> HIPCC
    NVCC --> BIN
    GCC --> BIN
    HIPCC --> BIN
```

Sources: [python/hidet/graph/transforms/fuse_operator.py:333-343](), [python/hidet/ir/task.py:257-278](), [python/hidet/backend/codegen.py:41-58](), [python/hidet/backend/build.py:355-414]()

## Task Compilation

The `Task` class represents the fundamental compilation unit in Hidet. Each task defines a computational operator with inputs, outputs, and implementation logic. The compilation process transforms tasks into executable functions through several stages.

```mermaid
graph LR
    subgraph "Task Structure"
        TASK_NAME["task.name"]
        INPUTS["task.inputs"]
        OUTPUTS["task.outputs"]
        ATTRS["task.attrs"]
        INV_MAP["task.inverse_map"]
    end
    
    subgraph "Implementation Methods"
        IMPL_CUDA["implement_cuda()"]
        IMPL_HIP["implement_hip()"]
        IMPL_CPU["implement_cpu()"]
        AUTO_SCHED["AutoScheduler"]
    end
    
    subgraph "Build Process"
        BUILD["task.build()"]
        TARGET["Target"]
        COMPILED["CompiledTask"]
    end
    
    TASK_NAME --> BUILD
    INPUTS --> IMPL_CUDA
    OUTPUTS --> IMPL_CUDA
    ATTRS --> IMPL_CUDA
    INV_MAP --> IMPL_CUDA
    
    IMPL_CUDA --> BUILD
    IMPL_HIP --> BUILD
    IMPL_CPU --> BUILD
    AUTO_SCHED --> BUILD
    
    BUILD --> TARGET
    TARGET --> COMPILED
```

Sources: [python/hidet/ir/task.py:72-124](), [python/hidet/ir/task.py:279-306](), [python/hidet/ir/task.py:257-278]()

### Task Implementation Pipeline

The task implementation follows a structured approach where each task can provide target-specific implementations or fall back to automatic scheduling:

| Stage | Purpose | Key Classes |
|-------|---------|-------------|
| Task Definition | Define computation and metadata | `Task`, `TensorInput`, `TensorNode` |
| Implementation | Provide target-specific IR modules | `implement_cuda()`, `implement_hip()`, `implement_cpu()` |
| Scheduling | Automatic optimization when no manual implementation | `GpuAutoScheduler`, `CpuAutoScheduler` |
| Module Generation | Produce `IRModule` with functions | `IRModule`, `Function` |

Sources: [python/hidet/ir/task.py:279-306]()

## IR Transformation and Code Generation

The Intermediate Representation (IR) transformation system processes `IRModule` objects through a series of optimization passes before generating target-specific source code.

```mermaid
graph TB
    subgraph "IR Components"
        IRMOD["IRModule"]
        FUNC["Function"]
        STMT["Stmt"]
        EXPR["Expr"]
        TYPE["BaseType"]
    end
    
    subgraph "Transpilation"
        PY_AST["Python AST"]
        TRANS["PythonToHidetTranslator"]
        SCOPE["Scope Management"]
    end
    
    subgraph "Code Generation"
        BASE_CG["Codegen"]
        CUDA_GEN["CUDACodegen"]
        HIP_GEN["HIPCodegen"]
        CPU_GEN["CPUCodegen"]
    end
    
    subgraph "Output"
        CUDA_SRC["CUDA Source"]
        HIP_SRC["HIP Source"] 
        CPU_SRC["C++ Source"]
    end
    
    PY_AST --> TRANS
    TRANS --> SCOPE
    SCOPE --> IRMOD
    
    IRMOD --> FUNC
    FUNC --> STMT
    STMT --> EXPR
    EXPR --> TYPE
    
    IRMOD --> BASE_CG
    BASE_CG --> CUDA_GEN
    BASE_CG --> HIP_GEN
    BASE_CG --> CPU_GEN
    
    CUDA_GEN --> CUDA_SRC
    HIP_GEN --> HIP_SRC
    CPU_GEN --> CPU_SRC
```

Sources: [python/hidet/lang/transpiler.py:341-358](), [python/hidet/backend/codegen.py:41-58](), [python/hidet/backend/codegen.py:801-842](), [python/hidet/ir/module.py]()

### Code Generation Architecture

The code generation system uses a visitor pattern to traverse IR nodes and emit target-specific code. The base `Codegen` class provides common functionality, with specialized subclasses for different targets:

```mermaid
graph LR
    subgraph "Codegen Hierarchy"
        BASE["Codegen"]
        CUDA["CUDACodegen"]
        HIP["HIPCodegen"]
    end
    
    subgraph "Visitor Methods"
        VISIT_FUNC["visit_Function()"]
        VISIT_STMT["visit_*Stmt()"]
        VISIT_EXPR["visit_*Expr()"]
        VISIT_TYPE["visit_*Type()"]
    end
    
    subgraph "Code Emission"
        DOC["Doc"]
        TEXT["Text"]
        NEWLINE["NewLine"]
        HEADERS["require_headers()"]
    end
    
    BASE --> CUDA
    BASE --> HIP
    
    BASE --> VISIT_FUNC
    BASE --> VISIT_STMT
    BASE --> VISIT_EXPR
    BASE --> VISIT_TYPE
    
    VISIT_FUNC --> DOC
    VISIT_STMT --> TEXT
    VISIT_EXPR --> NEWLINE
    VISIT_TYPE --> HEADERS
```

Sources: [python/hidet/backend/codegen.py:41-58](), [python/hidet/backend/codegen.py:292-325](), [python/hidet/backend/codegen.py:801-843]()

## Source Compilation

The final stage transforms generated source code into executable binaries using platform-specific compilers. The compilation system supports multiple toolchains and handles target-specific optimizations.

```mermaid
graph TB
    subgraph "Compiler Classes"
        BASE_COMP["SourceCompiler"]
        NVCC_COMP["NVCC"]
        HIPCC_COMP["HIPCC"]
        GCC_COMP["GCC"]
    end
    
    subgraph "Compilation Process"
        SRC_PATH["source_file"]
        OUT_PATH["output_library_file"]
        TARGET_CFG["Target"]
        CMD["compile_command"]
    end
    
    subgraph "Compiler Features"
        ARCH["Architecture Selection"]
        OPT["Optimization Flags"]
        LIBS["Library Linking"]
        HEADERS["Include Directories"]
    end
    
    subgraph "Output"
        SO_FILE[".so Library"]
        OBJ_FILE[".o Object"]
        LOG["Compilation Log"]
    end
    
    BASE_COMP --> NVCC_COMP
    BASE_COMP --> HIPCC_COMP
    BASE_COMP --> GCC_COMP
    
    SRC_PATH --> CMD
    OUT_PATH --> CMD
    TARGET_CFG --> CMD
    
    NVCC_COMP --> ARCH
    NVCC_COMP --> OPT
    NVCC_COMP --> LIBS
    NVCC_COMP --> HEADERS
    
    CMD --> SO_FILE
    CMD --> OBJ_FILE
    CMD --> LOG
```

Sources: [python/hidet/backend/build.py:39-54](), [python/hidet/backend/build.py:103-204](), [python/hidet/backend/build.py:355-414]()

### Compiler Configuration

The compilation system automatically configures compiler flags and options based on the target platform and user settings:

| Compiler | Target | Key Flags | Purpose |
|----------|--------|-----------|---------|
| NVCC | CUDA | `-gencode`, `-arch`, `--ptxas-options` | GPU architecture targeting |
| HIPCC | HIP/ROCm | `--offload-arch`, `-std=c++11` | AMD GPU compilation |
| GCC | CPU | `-mavx2`, `-fopenmp`, `-march` | CPU optimization |

The compilation process includes:
- Architecture detection and targeting
- Optimization level configuration (`-O3`)
- Library linking (`-lhidet_runtime`)
- Error handling and logging

Sources: [python/hidet/backend/build.py:123-204](), [python/hidet/backend/build.py:226-282](), [python/hidet/backend/build.py:300-352]()

## Pattern Matching and Optimization

The compilation pipeline includes sophisticated pattern matching capabilities for IR optimization and transformation. The pattern matching system enables rule-based transformations and constant folding.

```mermaid
graph LR
    subgraph "Pattern Components"
        PLACEHOLDER["PlaceholderExpr"]
        PATTERN["Pattern Expression"]
        TARGET["Target Expression"]
    end
    
    subgraph "Matching Process"
        MATCHER["PatternMatcher"]
        CONTEXT["MatchContext"]
        DISPATCH["match_dispatch()"]
    end
    
    subgraph "Match Types"
        BINARY["Binary Expressions"]
        COMMUTATIVE["Commutative Operations"]
        CONSTANT["Constant Matching"]
        CONDITIONAL["IfThenElse"]
    end
    
    PLACEHOLDER --> PATTERN
    PATTERN --> MATCHER
    TARGET --> MATCHER
    
    MATCHER --> CONTEXT
    CONTEXT --> DISPATCH
    
    DISPATCH --> BINARY
    DISPATCH --> COMMUTATIVE
    DISPATCH --> CONSTANT
    DISPATCH --> CONDITIONAL
```

Sources: [python/hidet/ir/dialects/pattern.py:22-29](), [python/hidet/ir/dialects/pattern.py:99-125](), [python/hidet/ir/dialects/pattern.py:129-201]()

The compilation pipeline integrates these components to transform high-level computational descriptions into efficient, hardware-optimized executable code, supporting the full spectrum from graph-level operator fusion down to instruction-level optimization.

---

# Page: Task Compilation

# Task Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/backend/build.py](python/hidet/backend/build.py)
- [python/hidet/graph/operator.py](python/hidet/graph/operator.py)
- [python/hidet/graph/transforms/fuse_operator.py](python/hidet/graph/transforms/fuse_operator.py)
- [python/hidet/ir/task.py](python/hidet/ir/task.py)

</details>



Task compilation is the process of transforming Hidet IR tasks into executable machine code. This system bridges the gap between high-level task definitions and low-level executable libraries that can run on target hardware. For information about IR transformations and optimizations that occur before compilation, see [Pass System](#4.2). For details about the code generation process that produces source code, see [Code Generation](#4.3).

## Overview

The task compilation system converts `Task` objects into `CompiledTask` objects through a multi-stage pipeline involving task implementation, source code generation, and native compilation. This process handles target-specific optimizations and generates optimized kernels for different hardware backends including CUDA, HIP, and CPU.

```mermaid
graph TD
    subgraph "Task Definition"
        T["Task"]
        TI["task.inputs"]
        TO["task.outputs"]
        TA["task.attrs"]
    end
    
    subgraph "Implementation Phase"
        IMP["task.implement()"]
        SCHED["Auto Scheduler"]
        IRM["IRModule[]"]
    end
    
    subgraph "Code Generation"
        CG["Code Generator"]
        SRC["Source Code (.cu/.cpp)"]
    end
    
    subgraph "Native Compilation"
        NVCC["NVCC Compiler"]
        HIPCC["HIPCC Compiler"] 
        GCC["GCC Compiler"]
        LIB["Shared Library (.so)"]
    end
    
    subgraph "Runtime Loading"
        CT["CompiledTask"]
        DT["Device Target"]
    end
    
    T --> IMP
    TI --> IMP
    TO --> IMP
    TA --> IMP
    
    IMP --> SCHED
    SCHED --> IRM
    
    IRM --> CG
    CG --> SRC
    
    SRC --> NVCC
    SRC --> HIPCC
    SRC --> GCC
    
    NVCC --> LIB
    HIPCC --> LIB
    GCC --> LIB
    
    LIB --> CT
    DT --> CT
```

**Task Compilation Pipeline**

Sources: [python/hidet/ir/task.py:257-278](), [python/hidet/backend/build.py:355-414]()

## Task Build Process

The compilation process begins when `Task.build()` is called, which delegates to the `build_task()` function in the drivers module. The task undergoes several transformation phases before reaching executable code.

### Task Implementation

Tasks must be implemented for specific target platforms through the `implement()` method, which returns one or more `IRModule` objects containing the optimized implementation.

```mermaid
graph LR
    subgraph "Task Implementation"
        T["Task"]
        IT["implement_target"]
        CUDA["implement_cuda()"]
        HIP["implement_hip()"] 
        CPU["implement_cpu()"]
        AS["AutoScheduler"]
    end
    
    subgraph "Output"
        IRM1["IRModule"]
        IRM2["IRModule"]
        IRM3["IRModule"]
    end
    
    T --> IT
    IT --> CUDA
    IT --> HIP
    IT --> CPU
    IT --> AS
    
    CUDA --> IRM1
    HIP --> IRM2  
    CPU --> IRM3
    AS --> IRM1
    AS --> IRM2
    AS --> IRM3
```

**Task Implementation Flow**

The implementation process follows this pattern:

1. **Target Selection**: Based on the target string ('cuda', 'hip', 'cpu'), the appropriate implementation method is called
2. **Custom Implementation**: If a task provides target-specific implementation, it returns `IRModule` objects directly
3. **Auto-Scheduling**: If no custom implementation exists (`NotImplemented` is returned), the auto-scheduler generates an optimized implementation
4. **Module Association**: Each generated `IRModule` is associated with the original task via `ir_module.task = self`

Sources: [python/hidet/ir/task.py:279-306]()

### Build Target Resolution

Operators determine their build target based on device properties and special cases. The build target influences both scheduling decisions and compiler selection.

| Device Kind | Build Target | Compiler Used |
|-------------|--------------|---------------|
| cuda, vcuda | cuda | NVCC |
| hip, vhip | hip | HIPCC |
| cpu | cpu | GCC |

Sources: [python/hidet/graph/operator.py:111-142]()

## Source Compilation

The source compilation system provides a unified interface for compiling generated source code into executable libraries across different target platforms.

### Compiler Architecture

```mermaid
classDiagram
    class SourceCompiler {
        +compile(src_path, out_lib_path, target, ...)
        +run_compile_command(command, src_path, out_lib_path)
    }
    
    class NVCC {
        -nvcc_path: str
        -include_dirs: List[str]
        -library_dirs: List[str]
        +_resolve_nvcc_path()
        +compile(...)
    }
    
    class HIPCC {
        -hipcc_path: str
        -include_dirs: List[str] 
        -library_dirs: List[str]
        +_resolve_hipcc_path()
        +compile(...)
    }
    
    class GCC {
        -gcc_path: str
        -include_dirs: List[str]
        -library_dirs: List[str]
        +_resolve_gcc_path()
        +compile(...)
    }
    
    SourceCompiler <|-- NVCC
    SourceCompiler <|-- HIPCC
    SourceCompiler <|-- GCC
```

**Compiler Class Hierarchy**

Sources: [python/hidet/backend/build.py:39-54](), [python/hidet/backend/build.py:103-204](), [python/hidet/backend/build.py:206-283](), [python/hidet/backend/build.py:285-353]()

### Compilation Parameters

Each compiler configures target-specific compilation parameters:

**NVCC (CUDA) Configuration:**
- Architecture targeting via `-gencode arch=compute_{cc},code=sm_{cc}`
- Optimization flags: `-O3`, fast math options (`-ftz`, `-prec-div`)
- Host compiler options: `-fPIC`, `-march={cpu_arch}`, `-funroll-loops`
- CUDA runtime linking: `--cudart shared`, `-lhidet_runtime`
- Debug information: `-lineinfo` for profiling support

**HIPCC (HIP) Configuration:**
- Target architecture: `--offload-arch={arch}`
- Platform setting: `HIP_PLATFORM=amd`
- Optimization: `-O3`, `-funroll-loops`, `-ffast-math`
- Runtime linking: `-lhidet_runtime`

**GCC (CPU) Configuration:**
- Architecture targeting: `-march={arch}`
- SIMD support: `-mavx2`
- OpenMP: `-fopenmp` 
- Optimization: `-O3`, `-ffast-math`

Sources: [python/hidet/backend/build.py:123-203](), [python/hidet/backend/build.py:226-282](), [python/hidet/backend/build.py:300-352]()

## Error Handling and Diagnostics

The compilation system provides comprehensive error handling and diagnostic information to aid debugging and optimization.

### Compilation Failure Management

```mermaid
graph TD
    subgraph "Compilation Process"
        CMD["subprocess.run(command)"]
        CHK["Check Return Code"]
        SUC["Success"]
        FAIL["Failure"]
    end
    
    subgraph "Error Handling"
        EXC["CompilationFailed Exception"]
        MSG["Error Message Assembly"]
        STDOUT["stdout content"]
        STDERR["stderr content"]
    end
    
    subgraph "Logging and Output"
        LOG["Compilation Log"]
        WARN["Warning Detection"]
        TIME["Timing Information"]
        SCRIPT["compile.sh Script"]
    end
    
    CMD --> CHK
    CHK --> SUC
    CHK --> FAIL
    
    FAIL --> EXC
    EXC --> MSG
    MSG --> STDOUT
    MSG --> STDERR
    
    SUC --> LOG
    LOG --> WARN
    LOG --> TIME
    LOG --> SCRIPT
```

**Error Handling Flow**

The compilation system captures and processes:

- **Command Recording**: Each compilation command is saved as `compile.sh` for reproducibility
- **Output Logging**: Both stdout and stderr are captured and saved to `{compiler}_output.txt`
- **Warning Detection**: Compilation warnings are extracted and presented as Python warnings
- **Timing Information**: Compilation duration is recorded for performance analysis
- **Error Context**: Failed compilations include full command and error output in the exception

Sources: [python/hidet/backend/build.py:28-37](), [python/hidet/backend/build.py:56-101]()

## Integration with Runtime System

Task compilation integrates closely with the operator and runtime systems to provide seamless execution.

### Operator-Task Integration

```mermaid
graph LR
    subgraph "Operator Level"
        OP["Operator"]
        BT["build_target"]
        CT_PROP["compiled_task property"]
    end
    
    subgraph "Task Level" 
        TSK["Task"]
        BUILD["build()"]
        TARGET["Target Selection"]
    end
    
    subgraph "Compilation"
        BT_FUNC["build_task()"]
        COMP["Compilation Process"]
        CT_OBJ["CompiledTask"]
    end
    
    subgraph "Caching"
        CACHE["_compiled_task cache"]
        LAZY["Lazy Loading"]
    end
    
    OP --> BT
    OP --> CT_PROP
    CT_PROP --> CACHE
    CACHE --> LAZY
    
    TSK --> BUILD
    BUILD --> TARGET
    TARGET --> BT_FUNC
    BT_FUNC --> COMP
    COMP --> CT_OBJ
    
    LAZY --> CT_OBJ
```

**Operator-Task Compilation Integration**

The integration provides:

- **Lazy Compilation**: Tasks are compiled only when first accessed via `operator.compiled_task`
- **Target Inference**: Build targets are automatically determined from operator device properties
- **Caching**: Compiled tasks are cached at the operator level to avoid recompilation
- **Asynchronous Execution**: Compiled tasks support async execution via `run_async()`

Sources: [python/hidet/graph/operator.py:144-147](), [python/hidet/ir/task.py:257-277]()

The task compilation system forms the critical bridge between Hidet's high-level IR representation and executable machine code, enabling efficient execution across diverse hardware targets while maintaining a unified programming interface.

---

# Page: Pass System

# Pass System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/ir/functors/__init__.py](python/hidet/ir/functors/__init__.py)
- [python/hidet/transforms/__init__.py](python/hidet/transforms/__init__.py)
- [python/hidet/transforms/base.py](python/hidet/transforms/base.py)

</details>



The Pass System is Hidet's IR transformation and optimization pipeline that converts high-level Hidet IR into optimized, target-specific code. This system applies a sequence of over 40 transformation passes to optimize performance, lower abstractions, and prepare code for target-specific code generation.

For information about the initial IR construction, see [Intermediate Representation](#3.3). For details about the final code generation step, see [Code Generation](#4.3).

## Architecture Overview

The Pass System is built around a hierarchical class structure with base classes defining common interfaces and specific passes implementing targeted transformations.

### Pass System Class Hierarchy

```mermaid
classDiagram
    class Pass {
        +name: str
        +__call__(ir_module: IRModule) IRModule
        +process_module(ir_module: IRModule) IRModule
        +process_func(func: Function) Function
        +apply_transforms(node, transforms, repeat_limit)
    }
    
    class FunctionPass {
        +process_func(func: Function) Function
    }
    
    class SequencePass {
        +passes: List[Pass]
        +process_module(ir_module: IRModule) IRModule
    }
    
    class RepeatFunctionPass {
        +passes: List[FunctionPass]
        +repeat_limit: int
        +process_func(func: Function) Function
    }
    
    class PassContext {
        +instruments: List[PassInstrument]
        +verbose: bool
        +stack: List[PassContext]
        +current() PassContext
    }
    
    class PassInstrument {
        +before_pass(name, ir_module)
        +after_pass(name, ir_module)
        +before_all_passes(ir_module)
        +after_all_passes(ir_module)
    }
    
    Pass <|-- FunctionPass
    Pass <|-- SequencePass
    FunctionPass <|-- RepeatFunctionPass
    PassContext --> PassInstrument
```

Sources: [python/hidet/transforms/base.py:19-122]()

### Pass System Data Flow

```mermaid
flowchart TD
    IRModule["IRModule"] --> PassContext["PassContext"]
    PassContext --> lower["lower()"]
    
    lower --> cute_generic["cute_generic_transforms"]
    cute_generic --> cute_cuda["cute_cuda_transforms"] 
    cute_cuda --> transforms["main_transforms"]
    
    cute_generic --> inline_function_pass["inline_function_pass()"]
    cute_generic --> canonicalize_arithmetic_expression_pass["canonicalize_arithmetic_expression_pass()"]
    cute_generic --> canonicalize_pass["canonicalize_pass()"]
    cute_generic --> deadcode_elimination_pass["deadcode_elimination_pass()"]
    
    cute_cuda --> lower_cute_dialect_pass["lower_cute_dialect_pass()"]
    cute_cuda --> instruction_selection_pass["instruction_selection_pass()"]
    cute_cuda --> vectorize_elementwise_pass["vectorize_elementwise_pass()"]
    
    transforms --> attach_hash_to_signature["attach_hash_to_signature()"]
    transforms --> flatten_tensor_slice_pass["flatten_tensor_slice_pass()"]
    transforms --> rule_based_simplify_pass["rule_based_simplify_pass()"]
    transforms --> convert_div_to_fastintdiv_pass["convert_div_to_fastintdiv_pass()"]
    
    transforms --> OptimizedIRModule["Optimized IRModule"]
```

Sources: [python/hidet/transforms/__init__.py:75-142]()

## Pass Types and Base Classes

### Base Pass Class

The `Pass` class provides the fundamental interface for all transformations. It implements the visitor pattern with instrumentation hooks and context management.

| Method | Purpose |
|--------|---------|
| `__call__` | Main entry point that handles instrumentation and delegates to `process_module` |
| `process_module` | Processes an entire `IRModule`, typically by iterating over functions |
| `process_func` | Processes individual `Function` objects |
| `apply_transforms` | Static utility for applying multiple transforms with repetition control |

Sources: [python/hidet/transforms/base.py:43-88]()

### FunctionPass

`FunctionPass` specializes `Pass` for transformations that operate on individual functions rather than entire modules. Most optimization passes inherit from this class.

### SequencePass and RepeatFunctionPass

- `SequencePass`: Applies multiple passes in sequence
- `RepeatFunctionPass`: Repeatedly applies a set of function passes until convergence or iteration limit

Sources: [python/hidet/transforms/base.py:90-122]()

### PassContext

`PassContext` manages execution state and instrumentation during pass execution. It uses a stack-based approach to handle nested pass execution.

```mermaid
classDiagram
    class PassContext {
        +stack: List[PassContext]
        +instruments: List[PassInstrument]
        +verbose: bool
        +current() PassContext
        +__enter__()
        +__exit__()
    }
    
    class SaveIRInstrument {
        +before_pass()
        +after_pass()
    }
    
    class ProfileInstrument {
        +before_pass()
        +after_pass()
    }
    
    PassContext --> PassInstrument
    PassInstrument <|-- SaveIRInstrument
    PassInstrument <|-- ProfileInstrument
```

Sources: [python/hidet/transforms/base.py:19-41](), [python/hidet/transforms/instruments.py]()

## Pass Pipeline and Execution

### Main Lowering Pipeline

The `lower()` function defines the complete pass pipeline, organized into three main phases:

1. **CuTe Generic Transforms**: Target-agnostic optimizations for CuTe dialect
2. **CuTe CUDA Transforms**: CUDA-specific CuTe optimizations  
3. **Main Transforms**: General IR lowering and optimization

```mermaid
flowchart TB
    subgraph "Phase 1: CuTe Generic"
        inline1["inline_function_pass()"]
        canonical_arith["canonicalize_arithmetic_expression_pass()"]
        canonical["canonicalize_pass()"]
        deadcode["deadcode_elimination_pass()"]
    end
    
    subgraph "Phase 2: CuTe CUDA"
        lower_cute1["lower_cute_dialect_pass(CollectiveStore)"]
        instantiate_auto["instantiate_auto_annotation_pass()"]
        vectorize["vectorize_elementwise_pass()"]
        instruction_sel1["instruction_selection_pass()"]
        resolve_bank["resolve_bank_conflict_pass()"]
        instruction_sel2["instruction_selection_pass()"]
        annotate_mbar["annotate_mbarrier_pass()"]
        tma_fallback["tma_fallback_copy_pass()"]
        shared_mem["shared_memory_allocation_pass()"]
        gen_launch1["generate_launch_func_pass()"]
        lower_cute2["lower_cute_dialect_pass()"]
    end
    
    subgraph "Phase 3: Main Transforms"
        attach_hash["attach_hash_to_signature()"]
        unify_global["unify_global_objects_pass()"]
        gen_launch2["generate_launch_func_pass()"]
        propagate_bound["propagate_launch_bound_pass()"]
        flatten_slice["flatten_tensor_slice_pass()"]
        lower_protect["lower_protect_access_pass()"]
        spatial_simp["spatial_simplification_pass()"]
        flatten_index["flatten_tensor_index_pass()"]
        bound_check["task_mapping_bound_check()"]
        expand_repeat["expand_repeat_mapping_pass()"]
        lower_mapping["lower_task_mapping_pass()"]
        normalize_const["normalize_const_tensor_pass()"]
        declare_let["declare_to_let_pass()"]
        rule_based1["rule_based_simplify_pass()"]
        flatten_index2["flatten_tensor_index_pass()"]
        lower_cast["lower_special_cast_pass()"]
        inline2["inline_function_pass()"]
        resolve_prim1["resolve_primitive_func_pass()"]
        import_prim1["import_primitive_functions_pass()"]
        resolve_prim2["resolve_primitive_func_pass()"]
        import_prim2["import_primitive_functions_pass()"]
        lower_int["lower_integer_subbyte_pass()"]
        explicit_cast["add_explicit_cast_pass()"]
        declare_let2["declare_to_let_pass()"]
        instantiate_sym["instantiate_symbols_pass()"]
        convert_div["convert_div_to_fastintdiv_pass()"]
        import_prim3["import_primitive_functions_pass()"]
        check_launch["check_launch_configuration_pass()"]
        expand_let["expand_let_expr_pass()"]
        inline_let1["inline_let_stmt_pass()"]
        explicit_unroll["explicit_unroll_pass()"]
        rule_based2["rule_based_simplify_pass()"]
        simplify_add["simplify_addition_chain_pass()"]
        add_hints["add_hints_pass()"]
        inline_let2["inline_let_stmt_pass()"]
        simplify_stmt["simplify_stmt_pass()"]
        annotate_header["annotate_header_and_libs_pass()"]
    end
    
    inline1 --> canonical_arith
    canonical_arith --> canonical
    canonical --> deadcode
    deadcode --> lower_cute1
    
    lower_cute1 --> instantiate_auto
    instantiate_auto --> vectorize
    vectorize --> instruction_sel1
    instruction_sel1 --> resolve_bank
    resolve_bank --> instruction_sel2
    instruction_sel2 --> annotate_mbar
    annotate_mbar --> tma_fallback
    tma_fallback --> shared_mem
    shared_mem --> gen_launch1
    gen_launch1 --> lower_cute2
    lower_cute2 --> attach_hash
    
    attach_hash --> unify_global
    unify_global --> gen_launch2
    gen_launch2 --> propagate_bound
    propagate_bound --> flatten_slice
    flatten_slice --> lower_protect
    lower_protect --> spatial_simp
    spatial_simp --> flatten_index
    flatten_index --> bound_check
    bound_check --> expand_repeat
    expand_repeat --> lower_mapping
    lower_mapping --> normalize_const
    normalize_const --> declare_let
    declare_let --> rule_based1
    rule_based1 --> flatten_index2
    flatten_index2 --> lower_cast
    lower_cast --> inline2
    inline2 --> resolve_prim1
    resolve_prim1 --> import_prim1
    import_prim1 --> resolve_prim2
    resolve_prim2 --> import_prim2
    import_prim2 --> lower_int
    lower_int --> explicit_cast
    explicit_cast --> declare_let2
    declare_let2 --> instantiate_sym
    instantiate_sym --> convert_div
    convert_div --> import_prim3
    import_prim3 --> check_launch
    check_launch --> expand_let
    expand_let --> inline_let1
    inline_let1 --> explicit_unroll
    explicit_unroll --> rule_based2
    rule_based2 --> simplify_add
    simplify_add --> add_hints
    add_hints --> inline_let2
    inline_let2 --> simplify_stmt
    simplify_stmt --> annotate_header
```

Sources: [python/hidet/transforms/__init__.py:77-142]()

### Pass Execution Framework

The `lower_with()` function provides the core execution framework that handles instrumentation around pass execution:

```python
def lower_with(ir_module: IRModule, transforms: Sequence[Pass]) -> IRModule:
    ctx = PassContext.current()
    for instrument in ctx.instruments:
        instrument.before_all_passes(ir_module)
    for transform in transforms:
        ir_module = transform(ir_module)
    for instrument in ctx.instruments:
        instrument.after_all_passes(ir_module)
    return ir_module
```

Sources: [python/hidet/transforms/__init__.py:63-72]()

## Instrumentation System

### PassInstrument Interface

Pass instruments provide hooks for monitoring, debugging, and profiling pass execution:

| Method | Purpose |
|--------|---------|
| `before_all_passes` | Called before the entire pass sequence |
| `after_all_passes` | Called after the entire pass sequence |
| `before_pass` | Called before each individual pass |
| `after_pass` | Called after each individual pass |

### Built-in Instruments

- `SaveIRInstrument`: Saves IR state at each pass for debugging
- `ProfileInstrument`: Measures execution time of each pass

Sources: [python/hidet/transforms/instruments.py]()

## Pass Categories

### Structural Transformations

Passes that modify the structure of the IR:

| Pass | Purpose |
|------|---------|
| `flatten_tensor_slice_pass` | Converts tensor slicing to explicit indexing |
| `flatten_tensor_index_pass` | Flattens multi-dimensional tensor indexing |
| `declare_to_let_pass` | Converts declarations to let statements |
| `expand_let_expr_pass` | Expands let expressions |
| `inline_function_pass` | Inlines function calls |

### Optimization Passes

Passes focused on performance optimization:

| Pass | Purpose |
|------|---------|
| `rule_based_simplify_pass` | Applies algebraic simplification rules |
| `convert_div_to_fastintdiv_pass` | Optimizes integer division |
| `simplify_addition_chain_pass` | Optimizes arithmetic expressions |
| `spatial_simplification_pass` | Simplifies spatial loop computations |
| `vectorize_elementwise_pass` | Vectorizes elementwise operations |

### Lowering Passes

Passes that lower high-level constructs:

| Pass | Purpose |
|------|---------|
| `lower_task_mapping_pass` | Lowers task mapping constructs |
| `lower_protect_access_pass` | Lowers protected memory access |
| `lower_special_cast_pass` | Lowers special casting operations |
| `lower_integer_subbyte_pass` | Handles sub-byte integer operations |
| `lower_cute_dialect_pass` | Lowers CuTe dialect constructs |

### Target-Specific Passes

CUDA-specific optimization passes:

| Pass | Purpose |
|------|---------|
| `instruction_selection_pass` | Selects optimal CUDA instructions |
| `resolve_bank_conflict_pass` | Resolves shared memory bank conflicts |
| `shared_memory_allocation_pass` | Optimizes shared memory allocation |
| `annotate_mbarrier_pass` | Adds memory barrier annotations |
| `tma_fallback_copy_pass` | Handles Tensor Memory Accelerator fallbacks |

Sources: [python/hidet/transforms/__init__.py:18-61]()

## IR Functor Infrastructure

The pass system leverages a comprehensive visitor/rewriter infrastructure for IR traversal and transformation:

```mermaid
classDiagram
    class IRFunctor {
        +visit()
        +rewrite()
    }
    
    class ExprFunctor {
        +visit_expr()
        +rewrite_expr()
    }
    
    class StmtFunctor {
        +visit_stmt()
        +rewrite_stmt()
    }
    
    class ModuleFunctor {
        +visit_module()
        +rewrite_module()
    }
    
    IRFunctor <|-- ExprFunctor
    IRFunctor <|-- StmtFunctor
    IRFunctor <|-- ModuleFunctor
    
    class ExprVisitor {
        +visit()
    }
    
    class ExprRewriter {
        +rewrite()
    }
    
    ExprFunctor <|-- ExprVisitor
    ExprFunctor <|-- ExprRewriter
```

This infrastructure provides the foundation for implementing passes that need to traverse and modify IR structures systematically.

Sources: [python/hidet/ir/functors/__init__.py:12-21]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/backend/codegen.py](python/hidet/backend/codegen.py)
- [python/hidet/ir/__init__.py](python/hidet/ir/__init__.py)
- [python/hidet/ir/builders/func_builder.py](python/hidet/ir/builders/func_builder.py)
- [python/hidet/ir/dialects/pattern.py](python/hidet/ir/dialects/pattern.py)
- [python/hidet/ir/expr.py](python/hidet/ir/expr.py)
- [python/hidet/ir/func.py](python/hidet/ir/func.py)
- [python/hidet/ir/stmt.py](python/hidet/ir/stmt.py)
- [python/hidet/ir/type.py](python/hidet/ir/type.py)
- [python/hidet/lang/__init__.py](python/hidet/lang/__init__.py)
- [python/hidet/lang/transpiler.py](python/hidet/lang/transpiler.py)

</details>



The Code Generation subsystem is responsible for converting Hidet's Intermediate Representation (IR) into target-specific source code (CUDA C++, HIP C++, or CPU C++). This is the final stage of Hidet's compilation pipeline that produces executable source code from optimized IR.

For information about IR transformation and optimization, see [Pass System](#4.2). For the subsequent compilation of generated source code into executables, see [Task Compilation](#4.1).

## Architecture Overview

The code generation system uses a visitor pattern architecture to traverse IR nodes and emit corresponding target-specific code. The system supports multiple backend targets through a pluggable architecture.

### Code Generation Flow

```mermaid
flowchart TD
    IR["IR Module"] --> CG["Codegen Dispatcher"]
    CG --> CUDA["CUDACodegen"]
    CG --> HIP["HIPCodegen"]
    CG --> CPU["CPUCodegen"]
    
    CUDA --> CS["CUDA Source"]
    HIP --> HS["HIP Source"]
    CPU --> CPUS["CPU Source"]
    
    CS --> NV["nvcc Compilation"]
    HS --> HC["hipcc Compilation"]
    CPUS --> GCC["gcc Compilation"]
```

**Code Generation Pipeline Flow**

Sources: [python/hidet/backend/codegen.py:41-801]()

### Core Components

The code generation system consists of several key components that work together to transform IR into executable code:

```mermaid
graph TD
    Codegen["Codegen\n(Base Class)"] --> CUDACodegen["CUDACodegen"]
    Codegen --> HIPCodegen["HIPCodegen"]
    
    Codegen --> MF["ModuleFunctor"]
    Codegen --> SF["StmtFunctor"]
    Codegen --> EF["ExprFunctor"]
    Codegen --> TF["TypeFunctor"]
    
    MF --> IRModule["IRModule Handling"]
    SF --> StmtNodes["Statement Nodes"]
    EF --> ExprNodes["Expression Nodes"]
    TF --> TypeNodes["Type Nodes"]
    
    subgraph "Code Generation"
        Headers["Header Generation"]
        Functions["Function Generation"]
        Declarations["Variable Declarations"]
        Expressions["Expression Translation"]
    end
    
    CUDACodegen --> Headers
    CUDACodegen --> Functions
    CUDACodegen --> Declarations
    CUDACodegen --> Expressions
```

**Code Generation Class Architecture**

Sources: [python/hidet/backend/codegen.py:41-47](), [python/hidet/backend/codegen.py:801-843](), [python/hidet/backend/codegen.py:912-981]()

## Core Code Generation Classes

### Base Codegen Class

The `Codegen` class serves as the foundation for all target-specific code generators. It implements the visitor pattern for different IR node types:

```mermaid
classDiagram
    class Codegen {
        +IRModule ir_module
        +Namer namer
        +TypeInfer type_infer
        +bool require_fp16
        +bool require_bf16
        +bool require_fp8
        +bool require_complex
        +__call__(node) Doc
        +canonize_funcname(name) str
        +scalar_literal(value, dtype) Text
        +param_declare(var) Doc
        +local_var_declare(var) Doc
        +visit_Function(func) Doc
        +visit_IRModule(module) Doc
    }
    
    class CUDACodegen {
        +require_headers() Doc
        +visit_Function(func) Doc
    }
    
    class HIPCodegen {
        +require_headers() Doc
        +visit_Function(func) Doc
    }
    
    Codegen <|-- CUDACodegen
    Codegen <|-- HIPCodegen
```

**Codegen Class Hierarchy**

The base class maintains state for tracking required headers and provides common functionality for function name canonization and type handling.

Sources: [python/hidet/backend/codegen.py:41-94](), [python/hidet/backend/codegen.py:801-910](), [python/hidet/backend/codegen.py:912-981]()

### Target-Specific Generators

Each target has specialized logic for generating appropriate code:

**CUDA Code Generation:**
- Includes CUDA-specific headers (`cuda_fp16.h`, `cuda_bf16.h`, etc.)
- Handles CUDA kernel attributes (`__global__`, `__device__`, `__launch_bounds__`)
- Manages cooperative groups and tensor map features
- Supports cluster dimensions and launch configurations

**HIP Code Generation:**
- Includes HIP runtime headers
- Converts CUDA-specific constructs to HIP equivalents
- Handles different kernel launch syntax (`hipLaunchKernelGGL`)

Sources: [python/hidet/backend/codegen.py:801-910](), [python/hidet/backend/codegen.py:912-981]()

## Code Generation Process

### IR Module Processing

The code generation process begins with an `IRModule` containing functions and global variables:

```mermaid
sequenceDiagram
    participant IR as IRModule
    participant CG as Codegen
    participant CG_Func as Function Visitor
    participant CG_Stmt as Statement Visitor
    participant CG_Expr as Expression Visitor
    
    IR->>CG: visit_IRModule()
    CG->>CG: Generate extern function declarations
    CG->>CG: Generate global variable declarations
    
    loop For each function
        CG->>CG_Func: visit_Function()
        CG_Func->>CG_Stmt: visit function body
        CG_Stmt->>CG_Expr: visit expressions
        CG_Expr-->>CG_Stmt: return expression code
        CG_Stmt-->>CG_Func: return statement code
        CG_Func-->>CG: return function code
    end
    
    CG->>CG: Wrap in namespace if needed
    CG->>CG: Add required headers
```

**Code Generation Sequence**

Sources: [python/hidet/backend/codegen.py:292-325](), [python/hidet/backend/codegen.py:844-909]()

### Function Code Generation

Function generation includes several key aspects:

1. **Function Qualifiers**: `__global__`, `__device__`, `static`, etc.
2. **Launch Bounds**: CUDA-specific performance hints
3. **Parameter Declarations**: Type-specific parameter handling
4. **Body Generation**: Statement-by-statement code emission

```mermaid
graph LR
    subgraph "Function Generation"
        FQ["Function Qualifiers"]
        RT["Return Type"]
        FN["Function Name"]
        PD["Parameter Declarations"]
        FB["Function Body"]
    end
    
    FQ --> RT
    RT --> FN
    FN --> PD
    PD --> FB
    
    subgraph "CUDA Specific"
        LB["__launch_bounds__"]
        CD["__cluster_dims__"]
        GA["__global__"]
        DA["__device__"]
    end
    
    FQ --> LB
    FQ --> CD
    FQ --> GA
    FQ --> DA
```

**Function Generation Components**

Sources: [python/hidet/backend/codegen.py:844-909]()

### Expression and Statement Handling

The code generator handles various IR constructs through specialized visitor methods:

**Expression Types:**
- Arithmetic operations (`Add`, `Sub`, `Multiply`, `Div`)
- Comparison operations (`LessThan`, `Equal`, `NotEqual`)
- Memory operations (`TensorElement`, `Address`, `Dereference`)
- Control flow (`IfThenElse`)
- Function calls (`Call`)

**Statement Types:**
- Variable declarations (`DeclareStmt`)
- Assignments (`AssignStmt`, `BufferStoreStmt`)
- Control flow (`ForStmt`, `IfStmt`, `WhileStmt`)
- Kernel launches (`LaunchKernelStmt`)
- Inline assembly (`AsmStmt`)

Sources: [python/hidet/backend/codegen.py:330-683]()

## Type System and Headers

### Data Type Mapping

The code generator maintains mappings from Hidet data types to target language types:

| Hidet Type | CUDA/C++ Type | Notes |
|------------|---------------|-------|
| `float32` | `float` | Standard floating point |
| `float16` | `half` | Requires `cuda_fp16.h` |
| `bfloat16` | `bfloat16_t` | Requires `cuda_bf16.h` |
| `int32` | `int32_t` | Standard integer |
| `float8_e4m3` | `float8_e4m3` | Requires custom headers |

The type system automatically tracks which headers are needed based on the types used in the IR.

Sources: [python/hidet/backend/codegen.py:95-166](), [python/hidet/backend/codegen.py:702-753]()

### Header Management

```mermaid
graph TD
    TypeUsage["Type Usage Detection"] --> HeaderReqs["Header Requirements"]
    HeaderReqs --> StdHeaders["Standard Headers"]
    HeaderReqs --> CudaHeaders["CUDA Headers"]
    HeaderReqs --> HidetHeaders["Hidet Runtime Headers"]
    
    StdHeaders --> Include1["#include <stdint.h>"]
    CudaHeaders --> Include2["#include <cuda_fp16.h>"]
    CudaHeaders --> Include3["#include <cuda_bf16.h>"]
    HidetHeaders --> Include4["#include <hidet/runtime/cuda/context.h>"]
    
    Include1 --> FinalCode["Generated Source"]
    Include2 --> FinalCode
    Include3 --> FinalCode
    Include4 --> FinalCode
```

**Header Generation Process**

The code generator automatically includes required headers based on feature usage, ensuring that generated code has all necessary dependencies.

Sources: [python/hidet/backend/codegen.py:802-842](), [python/hidet/backend/codegen.py:913-943]()

## Integration with Compilation Pipeline

The code generation system integrates with other compilation pipeline components:

```mermaid
graph LR
    PassSystem["Pass System"] --> OptIR["Optimized IR"]
    OptIR --> CodeGen["Code Generation"]
    CodeGen --> SourceCode["Target Source Code"]
    SourceCode --> TaskComp["Task Compilation"]
    TaskComp --> Executable["Compiled Kernel"]
    
    subgraph "Code Generation"
        CUDA_Gen["CUDA Codegen"]
        HIP_Gen["HIP Codegen"]
        CPU_Gen["CPU Codegen"]
    end
    
    CodeGen --> CUDA_Gen
    CodeGen --> HIP_Gen
    CodeGen --> CPU_Gen
```

**Pipeline Integration**

The generated source code is passed to the task compilation system, which handles the actual compilation to executable kernels using appropriate compilers (nvcc, hipcc, gcc).

Sources: [python/hidet/backend/codegen.py:1-39](), [python/hidet/lang/transpiler.py:1-61]()

---

# Page: Operators and Optimizations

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

# Page: Matrix Operations

# Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/ops/matmul/matmul_f16_cute.py](python/hidet/graph/ops/matmul/matmul_f16_cute.py)
- [python/hidet/graph/ops/matmul/matmul_f16_cute_experimental.py](python/hidet/graph/ops/matmul/matmul_f16_cute_experimental.py)
- [python/hidet/graph/ops/matmul/matmul_f16_sm90.py](python/hidet/graph/ops/matmul/matmul_f16_sm90.py)
- [python/hidet/graph/ops/matmul/matmul_f8.py](python/hidet/graph/ops/matmul/matmul_f8.py)
- [python/hidet/graph/ops/matmul/resolve.py](python/hidet/graph/ops/matmul/resolve.py)
- [python/hidet/ir/cute/algorithm.py](python/hidet/ir/cute/algorithm.py)
- [tests/cute_fusion/test_matmul_standalone.py](tests/cute_fusion/test_matmul_standalone.py)
- [tests/cute_ops/test_mma.py](tests/cute_ops/test_mma.py)
- [tests/operators_core/test_matmul.py](tests/operators_core/test_matmul.py)

</details>



This document covers Hidet's matrix multiplication system, including operator resolution, precision-specific implementations, hardware optimizations, and performance tuning strategies. Matrix operations form the computational core of most deep learning workloads and receive extensive optimization in Hidet.

For graph-level operator fusion involving matrix operations, see [Graph Fusion](#5.2). For low-level CUDA primitives used in matrix implementations, see [CUDA Primitives](#6.1).

## Matrix Operation Resolution System

Hidet implements a hierarchical resolution system that transforms generic matrix multiplication operations into optimized, hardware-specific implementations. The `MatmulResolveRule` serves as the central dispatcher, analyzing input characteristics and selecting appropriate backends.

### Resolution Flow

```mermaid
graph TD
    MatmulOp["MatmulOp<br/>(Generic Matrix Multiply)"]
    
    MatmulResolveRule["MatmulResolveRule<br/>resolve()"]
    
    ResolveF16["resolve_f16()<br/>F16/BF16 Specialization"]
    ResolveGeneric["resolve_generic()<br/>General Backend"]
    
    MatmulF16Cute["matmul_f16_cute<br/>CuTe F16 Implementation"]
    CudaBatchMatmul["cuda_batch_matmul<br/>Batched CUDA Backend"]
    HipBatchMatmul["hip_batch_matmul<br/>HIP Backend"]
    
    ParallelKHeuristic["parallel_k_heuristic_nparts<br/>K-dimension Parallelization"]
    ParallelKSearch["parallel_k_search_nparts<br/>Performance-based Selection"]
    
    MatmulOp --> MatmulResolveRule
    MatmulResolveRule --> ResolveF16
    MatmulResolveRule --> ResolveGeneric
    
    ResolveF16 --> MatmulF16Cute
    ResolveGeneric --> CudaBatchMatmul
    ResolveGeneric --> HipBatchMatmul
    
    ResolveGeneric --> ParallelKHeuristic
    ResolveGeneric --> ParallelKSearch
```

The resolution process evaluates multiple factors including data types, tensor shapes, hardware capabilities, and performance heuristics to select the optimal implementation.

Sources: [python/hidet/graph/ops/matmul/resolve.py:86-255]()

### Parallel K Optimization Strategy

```mermaid
graph LR
    InputTensors["Input Tensors<br/>A[batch, M, K]<br/>B[batch, K, N]"]
    
    KPartitioning["K-dimension Partitioning<br/>parallel_k_parts"]
    
    ReshapeA["A → [batch×nparts, M, K//nparts]"]
    ReshapeB["B → [batch×nparts, K//nparts, N]"]
    
    BatchMatmul["cuda_batch_matmul<br/>Parallel Execution"]
    
    Reduction["Sum Reduction<br/>across K partitions"]
    
    FinalResult["C[batch, M, N]"]
    
    InputTensors --> KPartitioning
    KPartitioning --> ReshapeA
    KPartitioning --> ReshapeB
    ReshapeA --> BatchMatmul
    ReshapeB --> BatchMatmul
    BatchMatmul --> Reduction
    Reduction --> FinalResult
```

Sources: [python/hidet/graph/ops/matmul/resolve.py:30-46](), [python/hidet/graph/ops/matmul/resolve.py:132-137]()

## Implementation Classes and Precision Support

Hidet provides specialized matrix multiplication implementations for different data types and hardware targets, each optimized for specific use cases and compute capabilities.

### Implementation Hierarchy

```mermaid
graph TD
    Task["Task<br/>(Base Class)"]
    
    MatmulF16CuteTask["MatmulF16CuteTask<br/>F16/BF16 with CuTe"]
    MatmulF16SM90Task["MatmulF16SM90Task<br/>Hopper Architecture"]
    MatmulF8Task["MatmulF8Task<br/>8-bit Precision"]
    MatmulF8ScaledTask["MatmulF8ScaledTask<br/>Scaled 8-bit Operations"]
    
    CudaSchedules["CUDA Kernel Schedules"]
    CuteDialect["CuTe Dialect Operations"]
    WGMMAInstructions["WGMMA Instructions"]
    
    Task --> MatmulF16CuteTask
    Task --> MatmulF16SM90Task
    Task --> MatmulF8Task
    Task --> MatmulF8ScaledTask
    
    MatmulF16CuteTask --> CudaSchedules
    MatmulF16CuteTask --> CuteDialect
    
    MatmulF16SM90Task --> WGMMAInstructions
    MatmulF16SM90Task --> CuteDialect
    
    MatmulF8Task --> CudaSchedules
    MatmulF8ScaledTask --> CudaSchedules
```

Sources: [python/hidet/graph/ops/matmul/matmul_f16_cute.py:66-127](), [python/hidet/graph/ops/matmul/matmul_f16_sm90.py:32-102](), [python/hidet/graph/ops/matmul/matmul_f8.py:132-169]()

### Precision and Hardware Support Matrix

| Implementation | Data Types | Hardware | Key Features |
|----------------|------------|----------|--------------|
| `MatmulF16CuteTask` | FP16, BF16 | SM80+ | CuTe dialect, multi-stage pipeline |
| `MatmulF16SM90Task` | FP16, BF16 | SM90+ | WGMMA instructions, TMA access |
| `MatmulF8Task` | F8E4M3 | SM89+ | 8-bit computation, high throughput |
| `MatmulF8ScaledTask` | F8E4M3 | SM89+ | Groupwise scaling, block-wise operations |
| `cuda_batch_matmul` | FP16, FP32 | All CUDA | General SIMT/MMA fallback |

## CuTe Dialect Integration

Hidet extensively uses the CuTe (Cute Template) dialect for expressing efficient tensor operations at the CUDA kernel level. This provides a high-level abstraction for memory access patterns and compute operations.

### CuTe Operation Flow

```mermaid
graph TD
    TensorView["tensor_view<br/>Memory Layout Specification"]
    
    Partition["partition_src/partition_dst<br/>Thread-level Partitioning"]
    
    TiledCopy["TiledCopy<br/>Optimized Copy Patterns"]
    TiledMma["TiledMma<br/>Matrix Multiply Accumulate"]
    
    GlobalMemory["Global Memory<br/>GMEM Access"]
    SharedMemory["Shared Memory<br/>SMEM Staging"]
    RegisterMemory["Register Memory<br/>RMEM Computation"]
    
    Copy["copy()<br/>Asynchronous Transfer"]
    MMA["mma()<br/>Tensor Core Operations"]
    
    TensorView --> Partition
    Partition --> TiledCopy
    Partition --> TiledMma
    
    GlobalMemory --> Copy
    Copy --> SharedMemory
    SharedMemory --> Copy
    Copy --> RegisterMemory
    
    RegisterMemory --> MMA
    MMA --> RegisterMemory
```

Sources: [python/hidet/graph/ops/matmul/matmul_f16_cute_experimental.py:35-50](), [python/hidet/graph/ops/matmul/matmul_f16_cute.py:20-36]()

### Memory Hierarchy and Pipeline Optimization

```mermaid
graph LR
    subgraph "Multi-Stage Pipeline"
        Stage0["Stage 0<br/>GMEM → SMEM"]
        Stage1["Stage 1<br/>SMEM → RMEM"]
        Stage2["Stage 2<br/>MMA Compute"]
        Stage3["Stage 3<br/>RMEM → GMEM"]
    end
    
    subgraph "Memory Hierarchy"
        GMEM["Global Memory<br/>High Latency<br/>High Bandwidth"]
        SMEM["Shared Memory<br/>Low Latency<br/>Software Cache"]
        RMEM["Register Memory<br/>Lowest Latency<br/>Compute Units"]
    end
    
    Stage0 --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    
    GMEM -.-> SMEM
    SMEM -.-> RMEM
```

Sources: [python/hidet/graph/ops/matmul/matmul_f16_cute_experimental.py:662-707](), [python/hidet/graph/ops/matmul/matmul_f16_cute.py:650-707]()

## Hardware-Specific Optimizations

### SM90 (Hopper) Architecture Features

The `MatmulF16SM90Task` leverages Hopper's advanced features including Warpgroup Matrix Multiply Accumulate (WGMMA) and Tensor Memory Accelerator (TMA).

```mermaid
graph TD
    WGMMAConfig["WgmmaConfig<br/>m64n{8-256}k16"]
    
    WarpGroup["Warp Group<br/>128 threads"]
    TMAAccess["TMA Access<br/>Hardware-accelerated"]
    
    SharedMemoryLayout["Swizzled SMEM Layout<br/>Bank Conflict Avoidance"]
    AsyncBarrier["Async Barrier<br/>wgmma_fence/wait"]
    
    WGMMA["wgmma_async<br/>Matrix Instructions"]
    
    WGMMAConfig --> WarpGroup
    WarpGroup --> TMAAccess
    WarpGroup --> SharedMemoryLayout
    
    TMAAccess --> AsyncBarrier
    SharedMemoryLayout --> AsyncBarrier
    AsyncBarrier --> WGMMA
```

Sources: [python/hidet/graph/ops/matmul/matmul_f16_sm90.py:170-183](), [python/hidet/graph/ops/matmul/matmul_f16_sm90.py:390-460]()

### F8 Quantized Operations

F8 matrix multiplication provides significant performance improvements for inference workloads with careful attention to numerical accuracy.

```mermaid
graph TD
    F8Input["F8E4M3 Inputs<br/>A[M,K], B[N,K]"]
    
    ScaleFactors["Scale Factors<br/>scale_a[blocks_K,M]<br/>scale_b[blocks_N,blocks_K]"]
    
    BlockwiseScaling["Blockwise Scaling<br/>group_M=1, group_N=bN, group_K=bK"]
    
    TiledMMA["TiledMMA<br/>m16n8k32.f32.f8e4m3"]
    
    F32Accumulation["F32 Accumulation<br/>High Precision"]
    
    OutputConversion["Output Conversion<br/>F32 → Target Type"]
    
    F8Input --> BlockwiseScaling
    ScaleFactors --> BlockwiseScaling
    
    BlockwiseScaling --> TiledMMA
    TiledMMA --> F32Accumulation
    F32Accumulation --> OutputConversion
```

Sources: [python/hidet/graph/ops/matmul/matmul_f8.py:357-373](), [python/hidet/graph/ops/matmul/matmul_f8.py:456-490]()

## Performance Optimization Techniques

### Tuning Space Configuration

Hidet employs extensive autotuning to find optimal kernel configurations across multiple dimensions:

| Parameter | Options | Impact |
|-----------|---------|--------|
| `block_m` | 32, 64, 128, 256 | Thread block M dimension |
| `block_n` | 32, 64, 128, 256 | Thread block N dimension |
| `block_k` | 8, 16, 32, 64, 128 | K-dimension tile size |
| `warp_m` | 16, 32, 48, 64 | Warp-level M tiling |
| `warp_n` | 16, 32, 48, 64 | Warp-level N tiling |
| `mma` | 'm16n8k8', 'm16n8k16' | Tensor Core instruction |
| `parallel_k_parts` | 1, 2, 4, 8 | K-dimension parallelization |

Sources: [python/hidet/graph/ops/matmul/matmul_f16_cute.py:148-171](), [python/hidet/graph/ops/matmul/matmul_f16_cute_experimental.py:369-384]()

### Memory Access Optimization

```mermaid
graph LR
    subgraph "Vectorized Loading"
        CP_ASYNC["cp_async<br/>16-byte transfers"]
        LDMatrix["ldmatrix<br/>Warp-collective loads"]
        Swizzling["Memory Swizzling<br/>Bank conflict avoidance"]
    end
    
    subgraph "Pipeline Depth"
        MultiStage["Multi-stage Pipeline<br/>3-4 stages"]
        Prefetch["Prefetch Strategy<br/>Hide memory latency"]
        DoubleBuffer["Double Buffering<br/>Overlap compute/memory"]
    end
    
    CP_ASYNC --> MultiStage
    LDMatrix --> Prefetch
    Swizzling --> DoubleBuffer
```

Sources: [python/hidet/graph/ops/matmul/matmul_f16_cute.py:388-405](), [python/hidet/graph/ops/matmul/matmul_f16_cute.py:651-681]()

### Register Pressure Management

The system carefully manages register usage to avoid spilling while maximizing computational throughput:

```python
# Register pressure calculation from matmul_f8.py
registers_per_thread = (
    mma_count_m * mma_count_n * 8 +     # Accumulator registers
    2 * mma_count_m * 4 +               # A operand registers  
    2 * mma_count_n * 2 * 2             # B operand registers
)
```

Sources: [python/hidet/graph/ops/matmul/matmul_f8.py:207-209](), [python/hidet/ir/cute/algorithm.py:191-208]()

## Testing and Validation

### Correctness Testing

The matrix operation system includes comprehensive testing across multiple dimensions:

- **Precision validation**: Numerical accuracy checks for different data types
- **Shape compatibility**: Broadcasting and dimension matching
- **Hardware compatibility**: Compute capability requirements
- **Dynamic shapes**: Runtime shape determination

### Performance Benchmarking

```mermaid
graph TD
    TestSuites["Test Suites<br/>Functional & Performance"]
    
    FunctionalTests["Functional Tests<br/>Correctness Validation"]
    PerformanceTests["Performance Tests<br/>Latency Benchmarking"]
    
    DenseMatmul["Dense Matmul Shapes<br/>LLM Workloads"]
    ComparisonBaseline["torch.compile<br/>max-autotune"]
    
    TestSuites --> FunctionalTests
    TestSuites --> PerformanceTests
    
    PerformanceTests --> DenseMatmul
    PerformanceTests --> ComparisonBaseline
```

Sources: [tests/operators_core/test_matmul.py:22-100](), [tests/cute_fusion/test_matmul_standalone.py:344-395]()

---

# Page: Graph Fusion

# Graph Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/drivers/build_module.py](python/hidet/drivers/build_module.py)
- [python/hidet/drivers/build_task.py](python/hidet/drivers/build_task.py)
- [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py](python/hidet/graph/ops/fusion/apply_prologue_epilogue.py)
- [python/hidet/ir/library/tune.py](python/hidet/ir/library/tune.py)
- [python/hidet/utils/multiprocess.py](python/hidet/utils/multiprocess.py)
- [tests/benchmarks/bench_transformer_comptime.py](tests/benchmarks/bench_transformer_comptime.py)
- [tests/cute_fusion/test_epilogue_fusion.py](tests/cute_fusion/test_epilogue_fusion.py)
- [tests/operators_core/test_identity.py](tests/operators_core/test_identity.py)

</details>



Graph fusion is Hidet's system for combining multiple operators into optimized fused kernels to improve performance and reduce memory traffic. This document covers the operator fusion infrastructure, prologue/epilogue optimization patterns, and the compilation pipeline for fused graphs.

For information about matrix operations and CUDA-specific optimizations that often serve as fusion anchor points, see [Matrix Operations](#5.1) and [CUDA Optimizations](#5.3).

## Overview

Graph fusion in Hidet operates by identifying fusible operator patterns and combining them into single, optimized kernels. The system distinguishes between **prologue operations** (computations that prepare inputs for the main operation) and **epilogue operations** (computations that post-process outputs from the main operation) around an **anchor operator**.

The fusion process transforms sequences of elementwise operations, tensor manipulations, and memory operations into efficient, cache-friendly kernel implementations that minimize global memory accesses.

Sources: [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:102-157]()

## Core Fusion Concepts

### Prologue and Epilogue Patterns

```mermaid
graph TD
    subgraph "Fusion Pattern"
        P1["Prologue Ops<br/>CastOp, UnaryElementwiseOp<br/>BinaryElementwiseOp"]
        A["Anchor Operator<br/>MatmulOp, ConvOp"]
        E1["Epilogue Ops<br/>ReshapeTask, RearrangeTask<br/>CompositeElementwiseOp"]
    end
    
    subgraph "Input Tensors"
        I1["input_tensor_1"]
        I2["input_tensor_2"]
        I3["bias_tensor"]
    end
    
    subgraph "Output Tensors"
        O1["intermediate_result"]
        O2["final_output"]
    end
    
    I1 --> P1
    I2 --> P1
    I3 --> E1
    P1 --> A
    A --> O1
    O1 --> E1
    E1 --> O2
```

The `Prologue` class captures input preprocessing operations, while the `Epilogue` class handles output postprocessing:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `Prologue` | Input tensor computation | `inputs`, `axes`, `expr` |
| `Epilogue` | Output tensor computation | `value`, `out_tensor`, `out_indices`, `out_expr` |
| `FusedTask` | Combined operation | `fused_graph`, `anchor` |

Sources: [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:102-157](), [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:89-99]()

### Fusible Operation Categories

```mermaid
graph LR
    subgraph "Fusible Operations"
        TM["TENSOR_MANIPULATION<br/>ReshapeTask<br/>RearrangeTask<br/>SqueezeTask<br/>UnsqueezeTask"]
        EW["ELEMENTWISE<br/>CastOp<br/>UnaryElementwiseOp<br/>BinaryElementwiseOp<br/>WhereOp variants"]
    end
    
    subgraph "Fusion Predicates"
        F1["is_elementwise()"]
        F2["is_tensor_manipulation()"]
    end
    
    TM --> F2
    EW --> F1
```

Sources: [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:89-99](), [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:397-402]()

## Fusion Pipeline

### Extraction and Analysis Phase

The fusion pipeline begins with the `PrologueEpilogueExtractor` which analyzes the fused graph to identify fusion opportunities:

```mermaid
flowchart TD
    FG["FlowGraph<br/>fused_graph"]
    FT["FusedTask<br/>anchor operator"]
    PE["PrologueEpilogueExtractor"]
    
    subgraph "Extraction Process"
        TM["tensor_map<br/>TensorNode → Tensor"]
        CM["consume_map<br/>producer-consumer relationships"]
        EX["extract()<br/>returns prologues, epilogues"]
    end
    
    subgraph "Output"
        PO["prologues: Dict[Tensor, Prologue]"]
        EO["epilogues: Dict[Tensor, Epilogue]"]
    end
    
    FG --> PE
    FT --> PE
    PE --> TM
    PE --> CM
    PE --> EX
    EX --> PO
    EX --> EO
```

The extractor builds mapping relationships and identifies which tensors can be fused by analyzing data dependencies and operation types.

Sources: [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:159-226]()

### Tile Derivation and Layout Optimization

The `TileDerivation` visitor infers optimal tile layouts for all tensors in the fused graph:

```mermaid
flowchart LR
    subgraph "TileDerivation Process"
        AG["Anchor Graph<br/>anchor_output_tile"]
        FP["Forward Pass<br/>_forward()"]
        BP["Backward Pass<br/>_backward()"]
        TI["Tile Inference<br/>tensor2tile mapping"]
    end
    
    subgraph "Layout Computation"
        TC["_tile_divide()<br/>Layout → TensorLayout"]
        CM["composition()<br/>Layout operations"]
        CL["canonicalize()<br/>Layout normalization"]
    end
    
    AG --> FP
    FP --> BP
    BP --> TI
    TI --> TC
    TC --> CM
    CM --> CL
```

The system performs forward and backward passes to derive efficient tile mappings that improve memory locality and enable vectorization.

Sources: [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:558-758]()

## CUDA-Specific Optimizations

### Collective Store Operations

For CUDA targets, the fusion system includes specialized `CollectiveStore` operations that optimize global memory writes:

```mermaid
graph TD
    subgraph "CollectiveStore Components"
        TC["TiledCopy<br/>task mapping"]
        SRC["src: register tensor"]
        DST["dst: global memory"]
        OFF["offsets: List[Expr]"]
        EXT["extents: List[Expr]"]
    end
    
    subgraph "Thread Block Organization"
        TB["Thread Block<br/>32 threads"]
        TV["TV Layout<br/>((4,8), (2,2)):((32,1), (16,8))"]
        GM["Global Memory<br/>f16[16, 32, 16]"]
    end
    
    TC --> SRC
    TC --> DST
    DST --> OFF
    DST --> EXT
    TB --> TV
    TV --> GM
```

The `CollectiveStoreRecord` captures the mapping from thread-local register data to global memory addresses, enabling efficient vectorized writes.

Sources: [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:408-481](), [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:483-556]()

### Epilogue Visitor and Code Generation

The `EpilogueVisitorRewriter` translates graph-level operations into kernel-level CuTe operations:

```mermaid
flowchart TD
    subgraph "Translation Process"
        GV["Graph Visitor<br/>EpilogueVisitorRewriter"]
        TT["tensor2tile mapping"]
        CS["tensor2collective_store"]
        CG["Code Generation"]
    end
    
    subgraph "Generated Operations"
        RG["Rearrange Operations<br/>rearrange()"]
        LD["Load Operations<br/>load()"]
        AR["Arithmetic Operations<br/>+, -, *, /"]
        ST["Store Operations<br/>store()"]
    end
    
    GV --> TT
    GV --> CS
    GV --> CG
    CG --> RG
    CG --> LD
    CG --> AR
    CG --> ST
```

Sources: [python/hidet/graph/ops/fusion/apply_prologue_epilogue.py:760-1600]()

## Compilation and Execution

### Task Building Integration

Graph fusion integrates with Hidet's task compilation system through the `build_task` infrastructure:

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        FT["FusedTask"]
        TC["Task Compilation<br/>build_task()"]
        IM["IR Module Generation<br/>implement()"]
        CG["Code Generation<br/>codegen()"]
        CS["Source Compilation<br/>compile_source()"]
    end
    
    subgraph "Output Artifacts"
        SO["lib.so<br/>compiled library"]
        MD["meta.json<br/>task metadata"]
        CT["CompiledTask<br/>executable"]
    end
    
    FT --> TC
    TC --> IM
    IM --> CG
    CG --> CS
    CS --> SO
    TC --> MD
    SO --> CT
    MD --> CT
```

The compilation process generates optimized implementations and caches them for reuse across similar fusion patterns.

Sources: [python/hidet/drivers/build_task.py:211-322]()

### Tuning and Search Space

Fused operations benefit from Hidet's auto-tuning infrastructure:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TuningSpace` | Parameter search | `iterate_space()`, `add_sub_space()` |
| `extract_ir_modules()` | Candidate generation | Template instantiation |
| `MetricCollectContext` | Performance tracking | Metric collection |

The system generates multiple implementation candidates and selects the best-performing variant based on empirical measurements.

Sources: [python/hidet/ir/library/tune.py:30-183]()

## Testing and Validation

### Fusion Pattern Testing

The test suite validates fusion correctness across various patterns:

```python
# Example fusion pattern from tests
def test_epilogue_fusion():
    c = a @ b  # Matrix multiplication (anchor)
    c = c.reshape(dim0, M // dim0, N // dim3, dim3)  # Tensor manipulation
    c = c.permute(dims)  # Layout transformation
    c = c.contiguous()  # Memory layout optimization
```

Tests verify numerical correctness and performance improvements across different data types and problem sizes.

Sources: [tests/cute_fusion/test_epilogue_fusion.py:75-122](), [tests/operators_core/test_identity.py:18-74]()

---

# Page: CUDA Optimizations

# CUDA Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/ir/cute/ops/arithmetic.py](python/hidet/ir/cute/ops/arithmetic.py)
- [python/hidet/ir/cute/ops/copy.py](python/hidet/ir/cute/ops/copy.py)
- [python/hidet/ir/cute/ops/partition.py](python/hidet/ir/cute/ops/partition.py)
- [python/hidet/ir/cute/ops/subtensor.py](python/hidet/ir/cute/ops/subtensor.py)
- [python/hidet/transforms/cute/cuda/instantiate_auto_annotation.py](python/hidet/transforms/cute/cuda/instantiate_auto_annotation.py)
- [python/hidet/transforms/cute/cuda/instruction_selection.py](python/hidet/transforms/cute/cuda/instruction_selection.py)
- [python/hidet/transforms/cute/cuda/lower_ops/arithmetic.py](python/hidet/transforms/cute/cuda/lower_ops/arithmetic.py)
- [python/hidet/transforms/cute/cuda/lower_ops/subtensor.py](python/hidet/transforms/cute/cuda/lower_ops/subtensor.py)
- [tests/cute_kernel/test_attention_bwd.py](tests/cute_kernel/test_attention_bwd.py)
- [tests/cute_kernel/test_flash_decoding.py](tests/cute_kernel/test_flash_decoding.py)
- [tests/cute_kernel/test_hopper_gemm_e2e.py](tests/cute_kernel/test_hopper_gemm_e2e.py)

</details>



This document covers CUDA-specific optimizations in Hidet, including instruction selection, memory layout optimization, task mapping inference, and advanced GPU feature utilization. These optimizations transform high-level tensor operations into efficient CUDA kernels by selecting optimal hardware instructions and memory access patterns.

For general graph-level optimizations, see [Graph Fusion](#5.2). For broader compilation pipeline information, see [Code Generation](#4.3).

## Overview

Hidet's CUDA optimization system operates on the CuTe dialect of the intermediate representation, applying hardware-specific transformations to maximize GPU performance. The system consists of several interconnected optimization passes:

```mermaid
graph TB
    subgraph "Input"
        HI["Hidet IR with CuTe Ops"]
    end

    subgraph "CUDA Optimization Pipeline"
        IS["Instruction Selection<br/>instruction_selection.py"]
        LI["Layout Inference<br/>instantiate_auto_annotation.py"]
        BC["Bank Conflict Resolution<br/>resolve_bank_conflict.py"]
        LO["Lower Operations<br/>lower_ops/"]
    end

    subgraph "Output"
        CO["Optimized CUDA Code"]
    end

    HI --> IS
    IS --> LI
    LI --> BC
    BC --> LO
    LO --> CO

    style IS fill:#e1f5fe
    style LI fill:#f3e5f5
    style BC fill:#e8f5e8
    style LO fill:#fff3e0
```

**CUDA Optimization Components Overview**

Sources: [python/hidet/transforms/cute/cuda/instruction_selection.py:1-100](), [python/hidet/transforms/cute/cuda/instantiate_auto_annotation.py:1-50]()

## Instruction Selection System

The instruction selection system maps high-level copy and compute operations to optimal CUDA hardware instructions. This system is implemented through a hierarchy of instruction classes that match operation patterns to specific GPU instructions.

### Instruction Hierarchy

```mermaid
graph TD
    CI["CopyInstruction<br/>Base Class"]
    UC["UniversalCopyInstruction<br/>General purpose copies"]
    AC["AsyncCopyInstruction<br/>Asynchronous copies"]
    LM["LdMatrix<br/>Shared to register"]
    TI["TmaCopyInstruction<br/>Tensor Memory Accelerator"]
    RI["ReduceInstruction<br/>Atomic operations"]
    MI["MmaInstruction<br/>Matrix multiply"]

    CI --> UC
    CI --> AC
    CI --> LM
    CI --> TI
    CI --> RI
    MI

    UC --> |"ldg128, ldg64, ldg32<br/>stg128, stg64, stg32<br/>lds128, lds64, lds32<br/>sts128, sts64, sts32"| HWI["Hardware Instructions"]
    AC --> |"cp_async"| HWI
    LM --> |"ldmatrix"| HWI
    TI --> |"copy_tensor_g2s<br/>copy_tensor_s2g"| HWI
    RI --> |"reduce_add<br/>atomic_add"| HWI
    MI --> |"mma_sync<br/>wgmma_async"| HWI
```

**Instruction Selection Class Hierarchy**

Sources: [python/hidet/transforms/cute/cuda/instruction_selection.py:135-315](), [python/hidet/transforms/cute/cuda/instruction_selection.py:815-890]()

### Instruction Matching Process

The instruction selection process matches tensor operations to hardware instructions based on several criteria:

1. **Scope Compatibility**: Source and destination memory scopes (global, shared, register)
2. **Layout Matching**: Thread-value layout compatibility with instruction requirements
3. **Alignment Requirements**: Memory alignment constraints for vectorized operations
4. **Size Constraints**: Data size limits for specific instructions

```mermaid
graph LR
    subgraph "Matching Pipeline"
        OP["Tensor Operation<br/>(Copy/MMA)"]
        SC["Scope Check<br/>src/dst scopes"]
        LM["Layout Match<br/>TV layout compatibility"]
        AL["Alignment Check<br/>Memory alignment"]
        SI["Size Validation<br/>Element count"]
        IS["Instruction Selected"]
    end

    OP --> SC
    SC --> LM
    LM --> AL
    AL --> SI
    SI --> IS

    SC --> |"Fail"| NEXT["Try Next Instruction"]
    LM --> |"Fail"| NEXT
    AL --> |"Fail"| NEXT
    SI --> |"Fail"| NEXT
    NEXT --> SC
```

**Instruction Matching Process Flow**

Sources: [python/hidet/transforms/cute/cuda/instruction_selection.py:164-252](), [python/hidet/transforms/cute/cuda/instruction_selection.py:430-447]()

## Memory Layout Optimization

Memory layout optimization ensures efficient access patterns and minimal bank conflicts in shared memory. The system automatically infers optimal layouts and applies swizzling patterns where necessary.

### Layout Inference Components

The layout inference system operates through several key classes:

- `InferLogicalShape`: Determines tensor shapes through the IR sequence
- `InferLogicalLayout`: Infers memory layouts based on access patterns  
- `ResolveAuto`: Applies constraints to determine optimal TV layouts
- `MemoryConstraintsUnifier`: Resolves conflicting layout requirements

```mermaid
graph TB
    subgraph "Layout Inference Pipeline"
        MU["MarkUnresolved<br/>Identify auto layouts"]
        ILS["InferLogicalShape<br/>Shape inference"]
        ILL["InferLogicalLayout<br/>Layout inference"]
        RA["ResolveAuto<br/>Constraint solving"]
        MCU["MemoryConstraintsUnifier<br/>Layout unification"]
        MA["MaterializeAuto<br/>Apply resolved layouts"]
    end

    subgraph "Constraint Sources"
        COPY["Copy Operations"]
        MMA["MMA Operations"]
        ELEM["Elementwise Operations"]
    end

    MU --> ILS
    ILS --> ILL
    ILL --> RA
    RA --> MCU
    MCU --> MA

    COPY --> RA
    MMA --> RA
    ELEM --> RA
```

**Memory Layout Inference Pipeline**

Sources: [python/hidet/transforms/cute/cuda/instantiate_auto_annotation.py:183-210](), [python/hidet/transforms/cute/cuda/instantiate_auto_annotation.py:303-315]()

### Swizzling and Bank Conflict Resolution

The system applies swizzling patterns to shared memory layouts to avoid bank conflicts:

```python
# From instruction_selection.py:118-125
if layout_type.startswith("SW32"):
    layout = ComposedTensorLayout(layout, 0, Swizzle(1, 7 - logbits, 3))
elif layout_type.startswith("SW64"):
    layout = ComposedTensorLayout(layout, 0, Swizzle(2, 7 - logbits, 3))
elif layout_type.startswith("SW128"):
    layout = ComposedTensorLayout(layout, 0, Swizzle(3, 7 - logbits, 3))
```

Sources: [python/hidet/transforms/cute/cuda/instruction_selection.py:118-125](), [python/hidet/transforms/cute/cuda/resolve_bank_conflict.py:1-50]()

## Task Mapping and Layout Inference

Task mapping determines how tensor operations are distributed across GPU hardware units (threads, warps, thread blocks). The system uses constraint-based inference to find optimal mappings.

### Constraint-Based Inference

The inference system builds constraints from operation requirements:

```mermaid
graph TD
    subgraph "Constraint Types"
        CC["Copy Constraints<br/>f o p^-1 = g o q^-1"]
        MC["MMA Constraints<br/>a o p^-1 = (f1_m, f1_k)<br/>b o q^-1 = (f2_n, f2_k)<br/>c o r^-1 = (f3_m, f3_n)"]
        EC["Elementwise Constraints<br/>a1.shape = a2.shape = ..."]
    end

    subgraph "Constraint Solving"
        CS["Constraint System"]
        DFS["DFS Search<br/>Multiple solutions"]
        CM["Cost Model<br/>Solution ranking"]
        BS["Best Solution"]
    end

    CC --> CS
    MC --> CS
    EC --> CS
    CS --> DFS
    DFS --> CM
    CM --> BS
```

**Constraint-Based Task Mapping**

Sources: [python/hidet/transforms/cute/cuda/instantiate_auto_annotation.py:84-125](), [python/hidet/transforms/cute/cuda/instantiate_auto_annotation.py:278-295]()

## Advanced GPU Features

### Tensor Memory Accelerator (TMA)

TMA provides high-bandwidth memory transfers between global and shared memory:

```mermaid
graph LR
    subgraph "TMA Pipeline"
        GM["Global Memory<br/>Tensor"]
        TM["Tensor Map<br/>Address calculation"]
        TC["TMA Copy<br/>copy_tensor_g2s/s2g"]
        SM["Shared Memory<br/>Swizzled layout"]
    end

    subgraph "TMA Constraints"
        AL["128-bit Alignment"]
        SH["Contiguous Shape"]
        DIM["≤5 Dimensions"]
        SZ["≤256 elements/dim"]
    end

    GM --> TM
    TM --> TC
    TC --> SM

    AL --> TC
    SH --> TC
    DIM --> TC
    SZ --> TC
```

**TMA Operation Flow**

The TMA instruction validation process checks several constraints:

1. **Alignment**: Memory addresses must be 128-bit aligned
2. **Contiguity**: Shared memory layout must be contiguous
3. **Shape limits**: Maximum 256 elements per dimension
4. **Dimension limits**: Maximum 5 tensor dimensions

Sources: [python/hidet/transforms/cute/cuda/instruction_selection.py:508-707](), [python/hidet/transforms/cute/cuda/lower_ops/tma_layout_utils.py:1-100]()

### Warpgroup Matrix Multiply Accumulate (WGMMA)

WGMMA enables high-throughput matrix operations across warpgroups:

```python
# From test files showing WGMMA usage
a = TensorLayout(((128,), (64, 32)), ((0,), (1, 64)))
b = TensorLayout(((128,), (wgmma_n, 32)), ((0,), (1, wgmma_n)))
c = TensorLayout(((4, 8, 4), (2, 2, wgmma_n // 8)), ((128, 1, 16), (64, 8, 512)))
mma_atom = MmaAtom("warp_group", (64, wgmma_n, 32), a, b, c, c)
```

Sources: [tests/cute_kernel/test_hopper_gemm_e2e.py:94-105](), [python/hidet/transforms/cute/cuda/instruction_selection.py:815-950]()

## Integration with Code Generation

The CUDA optimization system integrates with the broader compilation pipeline through several interfaces:

### Operation Lowering

Operation lowering transforms high-level CuTe operations into concrete CUDA code:

```mermaid
graph TB
    subgraph "Operation Lowering"
        OE["OpEmitter<br/>Base class"]
        CE["CopyEmitter<br/>Copy operations"]
        AE["ArithmeticEmitter<br/>Element-wise ops"]
        ME["MmaEmitter<br/>Matrix multiply"]
        SE["SubTensorEmitter<br/>Tensor slicing"]
    end

    subgraph "Code Generation"
        REG["Register Management"]
        MEM["Memory Instructions"]
        CTL["Control Flow"]
        CUDA["CUDA Source"]
    end

    OE --> CE
    OE --> AE
    OE --> ME
    OE --> SE

    CE --> REG
    AE --> REG
    ME --> MEM
    SE --> CTL

    REG --> CUDA
    MEM --> CUDA
    CTL --> CUDA
```

**Operation Lowering to CUDA Code**

Sources: [python/hidet/transforms/cute/cuda/lower_ops/registry.py:1-50](), [python/hidet/transforms/cute/cuda/lower_ops/arithmetic.py:23-50](), [python/hidet/transforms/cute/cuda/lower_ops/subtensor.py:26-65]()

### Performance Optimizations

The system applies several performance optimizations:

1. **Vectorized Memory Access**: Groups scalar operations into vector instructions
2. **Loop Unrolling**: Reduces loop overhead for small iteration counts
3. **Register Reuse**: Minimizes register pressure through careful scheduling
4. **Shared Memory Banking**: Optimizes shared memory access patterns

Sources: [python/hidet/transforms/cute/cuda/instruction_selection.py:752-812](), [python/hidet/transforms/cute/cuda/lower_ops/arithmetic.py:106-190]()

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/cuda/capability.py](python/hidet/cuda/capability.py)
- [python/hidet/ir/primitives/__init__.py](python/hidet/ir/primitives/__init__.py)
- [python/hidet/ir/primitives/cuda/__init__.py](python/hidet/ir/primitives/cuda/__init__.py)
- [python/hidet/ir/primitives/cuda/barrier.py](python/hidet/ir/primitives/cuda/barrier.py)
- [python/hidet/ir/primitives/cuda/copy_tma.py](python/hidet/ir/primitives/cuda/copy_tma.py)
- [python/hidet/ir/primitives/cuda/smem.py](python/hidet/ir/primitives/cuda/smem.py)
- [python/hidet/ir/primitives/cuda/tcgen05_cp.py](python/hidet/ir/primitives/cuda/tcgen05_cp.py)
- [python/hidet/ir/primitives/cuda/tcgen05_ldst.py](python/hidet/ir/primitives/cuda/tcgen05_ldst.py)
- [python/hidet/ir/primitives/cuda/tmem.py](python/hidet/ir/primitives/cuda/tmem.py)
- [python/hidet/ir/primitives/cuda/wgmma.py](python/hidet/ir/primitives/cuda/wgmma.py)
- [python/hidet/ir/primitives/func.py](python/hidet/ir/primitives/func.py)
- [python/hidet/transforms/cute/cuda/lower_ops/mbarrier.py](python/hidet/transforms/cute/cuda/lower_ops/mbarrier.py)
- [python/hidet/transforms/cute/generic/deadcode_elimination.py](python/hidet/transforms/cute/generic/deadcode_elimination.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/cute_kernel/test_hopper_gemm.py](tests/cute_kernel/test_hopper_gemm.py)
- [tests/cute_ops/test_tensor.py](tests/cute_ops/test_tensor.py)
- [tests/ir/primitives/cuda/test_tcgen05_cp.py](tests/ir/primitives/cuda/test_tcgen05_cp.py)
- [tests/ir/primitives/cuda/test_tcgen05_ldst.py](tests/ir/primitives/cuda/test_tcgen05_ldst.py)
- [tests/ir/primitives/cuda/test_tmem_alloc.py](tests/ir/primitives/cuda/test_tmem_alloc.py)
- [tests/ir/primitives/cuda/test_wgmma.py](tests/ir/primitives/cuda/test_wgmma.py)

</details>



This document covers Hidet's CUDA backend system, which provides low-level GPU programming interfaces and hardware-specific optimizations for NVIDIA GPUs. The CUDA backend implements primitive operations, advanced GPU features, and architecture-specific optimizations that enable high-performance kernel generation.

For information about CUDA-specific operator implementations and optimizations, see [CUDA Optimizations](#5.3). For details about the compilation pipeline that uses these primitives, see [Code Generation](#4.3).

## Architecture Overview

The CUDA backend is organized into several interconnected subsystems that provide different levels of abstraction for GPU programming:

### CUDA Backend Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        IR["Hidet IR Constructs"]
        API["High-level APIs"]
    end
    
    subgraph "Primitive Function System"
        Registry["PrimitiveFunctionPool"]
        Lookup["lookup_primitive_function()"]
        Register["register_primitive_function()"]
    end
    
    subgraph "Core CUDA Primitives"
        Basic["Basic Operations<br/>threadIdx, blockIdx, syncthreads"]
        Memory["Memory Operations<br/>ldg*, stg*, lds*, sts*"]
        Math["Math Functions<br/>sin, cos, sqrt, etc."]
    end
    
    subgraph "Advanced GPU Features"
        WGMMA["WGMMA Instructions<br/>WgmmaConfig, wgmma_async"]
        TMA["TMA Operations<br/>copy_bulk_*, copy_tensor_*"]
        TMEM["Tensor Memory<br/>tcgen05_alloc, tcgen05_ld/st"]
    end
    
    subgraph "Memory Management"
        SMEM["Shared Memory<br/>dynamic_shared_memory"]
        Barriers["Memory Barriers<br/>mbarrier_*, fence_*"]
        CVTA["Address Conversion<br/>cvta_generic_to_shared"]
    end
    
    subgraph "Code Generation"
        ASM["Inline Assembly<br/>asm() statements"]
        PTX["PTX Instructions"]
        NVCC["NVCC Compilation"]
    end

    IR --> Registry
    API --> Registry
    Registry --> Basic
    Registry --> Memory
    Registry --> Math
    Registry --> WGMMA
    Registry --> TMA
    Registry --> TMEM
    Registry --> SMEM
    Registry --> Barriers
    Registry --> CVTA
    
    Basic --> ASM
    Memory --> ASM
    Math --> ASM
    WGMMA --> ASM
    TMA --> ASM
    TMEM --> ASM
    SMEM --> ASM
    Barriers --> ASM
    CVTA --> ASM
    
    ASM --> PTX
    PTX --> NVCC
```

Sources: [python/hidet/ir/primitives/cuda/__init__.py:1-44](), [python/hidet/ir/primitives/func.py:19-151](), [python/hidet/ir/primitives/__init__.py:1-45]()

## Primitive Function System

The CUDA backend uses a centralized primitive function registry system that manages registration and lookup of low-level CUDA operations:

### Primitive Function Registration Flow

```mermaid
graph LR
    subgraph "Registration Process"
        Define["@script<br/>function definition"]
        Register["register_primitive_function()"]
        Pool["PrimitiveFunctionPool<br/>name2func"]
    end
    
    subgraph "Usage Process"
        Call["call_cuda() or<br/>call_primitive_func()"]
        Lookup["lookup_primitive_function()"]
        Execute["Function execution"]
    end
    
    subgraph "Function Types"
        Internal["cuda_internal functions<br/>(PTX assembly)"]
        External["External functions<br/>(CUDA runtime)"]
    end
    
    Define --> Register
    Register --> Pool
    Call --> Lookup
    Lookup --> Pool
    Pool --> Execute
    
    Register --> Internal
    Register --> External
```

The `PrimitiveFunctionRegistry` class manages function metadata including name, type signature, and implementation details. Functions are registered with the naming convention `cuda_<operation_name>` and can be either internal PTX assembly or external CUDA runtime calls.

Sources: [python/hidet/ir/primitives/func.py:19-151](), [python/hidet/ir/primitives/cuda/funcs.py]()

## Core CUDA Primitives

### Basic Operations

The CUDA backend provides fundamental GPU programming primitives:

| Category | Functions | Description |
|----------|-----------|-------------|
| Thread Identification | `threadIdx`, `blockIdx`, `blockDim`, `gridDim` | GPU thread hierarchy access |
| Synchronization | `syncthreads()`, `syncwarp()` | Thread block and warp synchronization |
| Warp Operations | `shfl_sync()`, `shfl_up_sync()`, `active_mask()` | Warp-level communication |
| Memory Access | `ldg*()`, `stg*()`, `lds*()`, `sts*()` | Global and shared memory operations |

Sources: [python/hidet/ir/primitives/cuda/__init__.py:15-43](), [python/hidet/ir/primitives/cuda/vars.py](), [python/hidet/ir/primitives/cuda/sync.py]()

### Memory Operations

The CUDA backend provides vectorized memory operations with different cache policies:

```mermaid
graph TB
    subgraph "Global Memory Operations"
        LDG["ldg* functions<br/>ldg32, ldg64, ldg128, ldg256"]
        STG["stg* functions<br/>stg16, stg32, stg64, stg128"]
        Cache["Cache Policies<br/>_lu (last-use), normal"]
    end
    
    subgraph "Shared Memory Operations"
        LDS["lds* functions<br/>lds8, lds16, lds32, lds64"]
        STS["sts* functions<br/>sts8, sts16, sts32, sts64"]
        SMEM128["lds128/sts128<br/>128-bit operations"]
    end
    
    subgraph "Address Conversion"
        CVTA["cvta_generic_to_shared()"]
        ADDR["Address Space Conversion"]
    end
    
    LDG --> Cache
    STG --> Cache
    LDS --> SMEM128
    STS --> SMEM128
    CVTA --> ADDR
```

Sources: [python/hidet/ir/primitives/cuda/ldst.py](), [python/hidet/ir/primitives/cuda/cvta.py]()

## Advanced GPU Features

### WGMMA (Warpgroup Matrix Multiply Accumulate)

WGMMA is a Hopper architecture feature that enables high-throughput matrix operations across multiple warps:

```mermaid
graph TB
    subgraph "WGMMA Configuration"
        Config["WgmmaConfig<br/>m, n, k dimensions<br/>input/output dtypes"]
        Shapes["Supported Shapes<br/>m64n8k16 to m64n256k32"]
        Dtypes["Data Types<br/>f16, bf16, tf32, f8e4m3, i8"]
    end
    
    subgraph "WGMMA Operations"
        Async["wgmma_async()<br/>Asynchronous execution"]
        Fence["wgmma_fence()<br/>Memory ordering"]
        Commit["wgmma_commit_group()<br/>Group commit"]
        Wait["wgmma_wait_group()<br/>Wait for completion"]
    end
    
    subgraph "Storage Modes"
        Regs["Register Storage<br/>A operand in registers"]
        Shared["Shared Memory Storage<br/>A operand in shared memory"]
        Desc["Matrix Descriptors<br/>B operand descriptors"]
    end
    
    Config --> Async
    Shapes --> Config
    Dtypes --> Config
    Async --> Fence
    Fence --> Commit
    Commit --> Wait
    Regs --> Async
    Shared --> Async
    Desc --> Async
```

The `WgmmaConfig` class defines matrix dimensions, data types, and memory layouts. The system supports various precisions and can operate with either register or shared memory storage for the A operand.

Sources: [python/hidet/ir/primitives/cuda/wgmma.py:47-540](), [tests/ir/primitives/cuda/test_wgmma.py:118-487]()

### Tensor Memory Accelerator (TMA)

TMA provides high-bandwidth data movement between global memory and shared memory:

```mermaid
graph LR
    subgraph "TMA Copy Operations"
        Bulk["copy_bulk_*<br/>Bulk memory transfers"]
        Tensor["copy_tma_*<br/>Tensor-aware copies"]
        Multicast["Multicast Support<br/>Cluster-wide distribution"]
    end
    
    subgraph "TMA Directions"
        G2S["Global to Shared<br/>copy_bulk_g2s"]
        S2G["Shared to Global<br/>copy_bulk_s2g"]
        S2S["Shared to Shared<br/>copy_bulk_s2s"]
    end
    
    subgraph "Tensor Map Support"
        TMap["CUtensorMap<br/>Tensor descriptors"]
        Dims["1D to 5D tensors<br/>copy_tma_{dim}d_*"]
        Coords["Coordinate-based<br/>addressing"]
    end
    
    Bulk --> G2S
    Bulk --> S2G
    Bulk --> S2S
    Tensor --> TMap
    TMap --> Dims
    Dims --> Coords
    Multicast --> G2S
    Multicast --> S2S
```

Sources: [python/hidet/ir/primitives/cuda/copy_tma.py:1-500](), [python/hidet/ir/primitives/cuda/tensor_map.py]()

### Tensor Memory (TMEM) - Blackwell Architecture

TMEM provides on-chip memory for high-bandwidth matrix operations on Blackwell GPUs:

```mermaid
graph TB
    subgraph "TMEM Allocation"
        Alloc["tcgen05_alloc()<br/>Allocate tensor memory"]
        Dealloc["tcgen05_dealloc()<br/>Free tensor memory"]
        Permit["tcgen05_relinquish_alloc_permit()<br/>Release allocation permit"]
    end
    
    subgraph "TMEM Data Movement"
        Load["tcgen05_ld()<br/>Load from TMEM to registers"]
        Store["tcgen05_st()<br/>Store from registers to TMEM"]
        Copy["tcgen05_cp()<br/>Copy from shared memory to TMEM"]
        Wait["tcgen05_wait()<br/>Wait for operations"]
    end
    
    subgraph "TMEM Operations"
        Shift["tcgen05_shift()<br/>Shift matrix rows"]
        Addressing["compute_tmem_address()<br/>Address computation"]
        Formats["Data Formats<br/>16x64b, 32x32b, 16x128b"]
    end
    
    Alloc --> Load
    Alloc --> Store
    Alloc --> Copy
    Load --> Wait
    Store --> Wait
    Copy --> Wait
    Copy --> Shift
    Addressing --> Load
    Addressing --> Store
    Formats --> Load
    Formats --> Store
```

TMEM supports various data formats and provides both warp-wide and CTA-pair allocation modes. Operations are asynchronous and require explicit synchronization.

Sources: [python/hidet/ir/primitives/cuda/tmem.py:1-273](), [python/hidet/ir/primitives/cuda/tcgen05_ldst.py:1-400](), [python/hidet/ir/primitives/cuda/tcgen05_cp.py:1-300]()

## Memory Management

### Shared Memory Operations

The CUDA backend provides dynamic shared memory allocation and management:

```mermaid
graph LR
    subgraph "Shared Memory Allocation"
        Dynamic["dynamic_shared_memory()<br/>Runtime allocation"]
        Static["Compile-time allocation<br/>shared_tensor()"]
        Offset["Byte offset addressing"]
    end
    
    subgraph "Memory Barriers"
        MBar["Memory Barriers<br/>mbarrier_* functions"]
        Fence["Fence Operations<br/>fence_* functions"]
        Async["Asynchronous Operations<br/>cp_async_*"]
    end
    
    subgraph "Address Conversion"
        CVTA["cvta_generic_to_shared()<br/>Address space conversion"]
        Descriptors["Matrix Descriptors<br/>Memory layout encoding"]
    end
    
    Dynamic --> Offset
    Static --> Offset
    MBar --> Fence
    Fence --> Async
    CVTA --> Descriptors
```

The `dynamic_shared_memory()` function provides type-safe access to dynamically allocated shared memory with byte-level offset control.

Sources: [python/hidet/ir/primitives/cuda/smem.py:23-75](), [python/hidet/ir/primitives/cuda/barrier.py:1-491]()

## Synchronization Primitives

### Memory Barriers and Synchronization

The CUDA backend implements various synchronization mechanisms for different scopes:

| Barrier Type | Functions | Scope |
|--------------|-----------|-------|
| Memory Barriers | `mbarrier_init()`, `mbarrier_arrive()`, `mbarrier_wait()` | CTA/Cluster |
| Fence Operations | `fence()` with scopes: cta, cluster, gpu, sys | Memory ordering |
| Async Barriers | `cp_async_barrier_arrive()`, `cp_async_wait_group()` | Async copy operations |
| Named Barriers | `barrier_sync()`, `barrier_arrive()` | CTA synchronization |

The barrier system supports both blocking and non-blocking operations with configurable arrival counts and completion detection.

Sources: [python/hidet/ir/primitives/cuda/barrier.py:285-491](), [python/hidet/ir/primitives/cuda/cp_async.py]()

## Architecture-Specific Features

### GPU Architecture Detection

The CUDA backend includes comprehensive architecture detection and capability management:

```mermaid
graph TB
    subgraph "Architecture Support"
        Volta["Volta (sm_70-72)<br/>Basic tensor cores"]
        Turing["Turing (sm_75)<br/>Enhanced tensor cores"]
        Ampere["Ampere (sm_80-89)<br/>Sparse tensor cores"]
        Hopper["Hopper (sm_90a)<br/>WGMMA, TMA"]
        Blackwell["Blackwell (sm_100a)<br/>TMEM, advanced features"]
    end
    
    subgraph "Capability Detection"
        GetArch["get_arch()<br/>Architecture detection"]
        Capability["CudaComputeCapability<br/>Resource limits"]
        Features["Feature availability<br/>WGMMA, TMA, TMEM"]
    end
    
    subgraph "Test Configuration"
        Markers["pytest markers<br/>requires_cuda_*"]
        Skip["Architecture-based<br/>test skipping"]
        CI["CI/CD integration"]
    end
    
    GetArch --> Capability
    Capability --> Features
    Features --> Markers
    Markers --> Skip
    Skip --> CI
```

The system provides architecture-specific resource limits and feature detection to enable optimal code generation for each GPU generation.

Sources: [python/hidet/cuda/capability.py:1-85](), [tests/conftest.py:63-77](), [python/hidet/option/cuda.py]()

---

# Page: CUDA Primitives

# CUDA Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/cuda/capability.py](python/hidet/cuda/capability.py)
- [python/hidet/ir/primitives/__init__.py](python/hidet/ir/primitives/__init__.py)
- [python/hidet/ir/primitives/cuda/__init__.py](python/hidet/ir/primitives/cuda/__init__.py)
- [python/hidet/ir/primitives/cuda/tcgen05_cp.py](python/hidet/ir/primitives/cuda/tcgen05_cp.py)
- [python/hidet/ir/primitives/cuda/tcgen05_ldst.py](python/hidet/ir/primitives/cuda/tcgen05_ldst.py)
- [python/hidet/ir/primitives/cuda/tmem.py](python/hidet/ir/primitives/cuda/tmem.py)
- [python/hidet/ir/primitives/func.py](python/hidet/ir/primitives/func.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/ir/primitives/cuda/test_tcgen05_cp.py](tests/ir/primitives/cuda/test_tcgen05_cp.py)
- [tests/ir/primitives/cuda/test_tcgen05_ldst.py](tests/ir/primitives/cuda/test_tcgen05_ldst.py)
- [tests/ir/primitives/cuda/test_tmem_alloc.py](tests/ir/primitives/cuda/test_tmem_alloc.py)

</details>



This page documents Hidet's CUDA primitive function system, which provides low-level access to CUDA hardware features and instructions. CUDA primitives are the building blocks for GPU kernel generation and include everything from basic arithmetic operations to advanced tensor core instructions.

For graph-level CUDA optimizations, see [CUDA Optimizations](#5.3). For WGMMA and advanced tensor core features, see [WGMMA and Advanced Features](#6.2).

## Primitive Function System

The CUDA primitive system is built on top of Hidet's general primitive function registry, which provides a unified interface for registering and calling target-specific low-level functions.

### Function Registry Architecture

```mermaid
graph TD
    PFP["PrimitiveFunctionPool"] --> PFR["PrimitiveFunctionRegistry"]
    PFR --> |"stores"| FVar["Function Var"]
    PFR --> |"stores"| FType["FuncType"]
    PFR --> |"stores"| CGName["Codegen Name"]
    
    RF["register_primitive_function()"] --> PFP
    LF["lookup_primitive_function()"] --> PFP
    CPF["call_primitive_func()"] --> PFP
    
    CudaInit["CUDA Module Init"] --> RF
    CudaCall["CUDA Primitive Call"] --> CPF
```

**Sources:** [python/hidet/ir/primitives/func.py:19-96]()

The `PrimitiveFunctionRegistry` class stores metadata for each primitive function, including its name, function type, and codegen name. The `PrimitiveFunctionPool` manages the global registry and provides lookup capabilities.

### Registration Process

| Function | Purpose | Usage |
|----------|---------|-------|
| `register_primitive_function()` | Register a new primitive | Called during module initialization |
| `lookup_primitive_function()` | Find registered primitive | Used during IR processing |
| `call_primitive_func()` | Generate call expression | Used in kernel generation |

**Sources:** [python/hidet/ir/primitives/func.py:112-150]()

## CUDA Primitive Categories

The CUDA primitives are organized into several functional categories, each addressing different aspects of GPU programming.

### Core Categories Overview

```mermaid
graph LR
    CudaPrimitives["CUDA Primitives"] --> Math["Math Operations"]
    CudaPrimitives --> Memory["Memory Operations"] 
    CudaPrimitives --> Sync["Synchronization"]
    CudaPrimitives --> Tensor["Tensor Operations"]
    CudaPrimitives --> Thread["Thread Operations"]
    
    Math --> BasicMath["sin, cos, exp, sqrt"]
    Memory --> LoadStore["ldg, stg, lds, sts"]
    Memory --> AsyncOps["cp_async, memcpy_async"]
    Sync --> ThreadSync["syncthreads, syncwarp"]
    Sync --> BarrierOps["mbarrier_*"]
    Tensor --> WMMA["wmma_*"]
    Tensor --> WGMMA["wgmma_*"]
    Tensor --> TensorCore5["tcgen05_*"]
    Thread --> ThreadVars["threadIdx, blockIdx"]
    Thread --> ShuffleOps["shfl_*"]
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:12-44]()

### Import Structure

The CUDA primitives are imported through a hierarchical module structure:

```python
# Base imports
from . import math, mma
from .cluster import this_cluster
from .smem import set_kernel_max_dynamic_smem_bytes
from .sync import syncthreads, syncwarp, bar_sync
from .ldst import lds128, sts128, ldg256, stg512
from .shfl import shfl_sync, shfl_up_sync, shfl_down_sync
from .vars import threadIdx, blockIdx, blockDim, gridDim
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:12-44]()

## Memory Operations

CUDA primitives provide fine-grained control over GPU memory hierarchies including global memory, shared memory, and tensor memory.

### Load/Store Operations

```mermaid
graph TD
    GlobalMem["Global Memory"] --> LoadGlobal["ldg256, ldg128, ldg64, ldg32"]
    GlobalMem --> StoreGlobal["stg512, stg256, stg128, stg64"]
    SharedMem["Shared Memory"] --> LoadShared["lds128, lds64, lds32, lds16"]  
    SharedMem --> StoreShared["sts128, sts64, sts32, sts16"]
    
    LoadGlobal --> |"with caching"| LoadGlobalLU["ldg256_lu, ldg128_lu"]
    
    AsyncOps["Async Operations"] --> CpAsync["cp_async"]
    AsyncOps --> MemcpyAsync["memcpy_async"]
    AsyncOps --> CpAsyncWait["cp_async_wait_group"]
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:18-22]()

The load/store primitives are named with a pattern indicating the memory type and bit width:
- `ldg`/`stg`: Global memory load/store
- `lds`/`sts`: Shared memory load/store  
- `128`, `64`, `32`: Bit width of the operation
- `_lu`: Last-use cache hint

### Asynchronous Memory Operations

```mermaid
graph LR
    CpAsync["cp_async()"] --> CpAsyncCommit["cp_async_commit_group()"]
    CpAsyncCommit --> CpAsyncWait["cp_async_wait_group()"]
    CpAsyncWait --> CpAsyncWaitAll["cp_async_wait_all()"]
    
    MemcpyAsync["memcpy_async()"] --> |"barrier sync"| CpAsyncBarrier["cp_async_barrier_arrive()"]
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:29-32]()

## Synchronization Primitives

Synchronization primitives coordinate execution between threads and warps within a GPU kernel.

### Thread Synchronization

| Primitive | Scope | Purpose |
|-----------|-------|---------|
| `syncthreads()` | Block-wide | Synchronize all threads in a block |
| `syncwarp()` | Warp-wide | Synchronize threads within a warp |
| `bar_sync()` | Configurable | Synchronize with named barriers |

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:17]()

### Memory Barriers

```mermaid
graph TD
    MBarrier["Memory Barriers"] --> MBarrierInit["mbarrier_init()"]
    MBarrier --> MBarrierArrive["mbarrier_arrive()"]
    MBarrier --> MBarrierWait["mbarrier_wait()"]
    MBarrier --> MBarrierTest["mbarrier_test_wait()"]
    
    MBarrierArrive --> |"with transaction"| MBarrierTx["mbarrier_arrive_and_expect_tx()"]
    MBarrierTx --> MBarrierComplete["mbarrier_complete_transaction()"]
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:30-33]()

## Tensor Memory Operations (TCGen05)

The 5th generation tensor core operations provide advanced tensor memory management and data movement capabilities for modern GPU architectures.

### Tensor Memory Lifecycle

```mermaid
graph LR
    Alloc["tcgen05_alloc()"] --> LoadStore["tcgen05_ld() / tcgen05_st()"]  
    LoadStore --> Copy["tcgen05_cp()"]
    Copy --> Shift["tcgen05_shift()"]
    Shift --> Wait["tcgen05_wait()"]
    Wait --> Dealloc["tcgen05_dealloc()"]
    Dealloc --> Relinquish["tcgen05_relinquish_alloc_permit()"]
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:39-43]()

### Tensor Memory Allocation

The `tcgen05_alloc` function allocates tensor memory with specific column requirements:

```python
def tcgen05_alloc(dst_addr: Expr, num_cols: Union[Expr, int], use_cta_pair: bool = False)
```

- `dst_addr`: Shared memory address to store the returned TMEM address
- `num_cols`: Number of columns to allocate (power of 2, 32-512)
- `use_cta_pair`: Whether to use CTA pair allocation

**Sources:** [python/hidet/ir/primitives/cuda/tmem.py:119-141]()

### Load/Store Operations

```mermaid
graph TD
    TcGen05LD["tcgen05_ld()"] --> Shapes["Shape Support"]
    TcGen05ST["tcgen05_st()"] --> Shapes
    
    Shapes --> Shape32x32["32x32b"]
    Shapes --> Shape16x64["16x64b"] 
    Shapes --> Shape16x128["16x128b"]
    Shapes --> Shape16x256["16x256b"]
    Shapes --> Shape16x32x2["16x32bx2"]
    
    Shape16x32x2 --> |"requires"| ImmOffset["imm_half_splitoff"]
    
    TcGen05LD --> PackMode["pack=True"]
    TcGen05ST --> UnpackMode["unpack=True"]
```

**Sources:** [python/hidet/ir/primitives/cuda/tcgen05_ldst.py:223-427]()

### Supported Shapes and Register Counts

| Shape | x1 | x2 | x4 | x8 | x16 | x32 | x64 | x128 |
|-------|----|----|----|----|-----|-----|-----|------|
| 32x32b | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 |
| 16x64b | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 |
| 16x128b | 2 | 4 | 8 | 16 | 32 | 64 | 128 | - |
| 16x256b | 4 | 8 | 16 | 32 | 64 | 128 | - | - |

**Sources:** [python/hidet/ir/primitives/cuda/tcgen05_ldst.py:22-70]()

### Data Movement Operations

The `tcgen05_cp` function performs asynchronous copy from shared memory to tensor memory:

```python
def tcgen05_cp(
    tmem_addr: Expr,
    shared_desc: Expr, 
    shape: str,
    cta_group: Literal[1, 2] = 1,
    multicast: Optional[str] = None,
    dst_fmt: Optional[str] = None,
    src_fmt: Optional[str] = None
)
```

**Sources:** [python/hidet/ir/primitives/cuda/tcgen05_cp.py:101-205]()

### Copy Shapes and Multicast Support

```mermaid
graph TD
    CopyShapes["Copy Shapes"] --> Basic["128x256b, 4x256b, 128x128b"]
    CopyShapes --> Multicast["64x128b, 32x128b"]
    
    Multicast --> WarpX2["warpx2::02_13, warpx2::01_23"]
    Multicast --> WarpX4["warpx4"]
    
    Basic --> |"no multicast"| SimpleCP["tcgen05_cp()"]
    WarpX2 --> |"64x128b shape"| MulticastCP["tcgen05_cp() with multicast"]
    WarpX4 --> |"32x128b shape"| MulticastCP
```

**Sources:** [python/hidet/ir/primitives/cuda/tcgen05_cp.py:170-181]()

## Thread and Warp Operations

### Thread Variables

The basic thread and block identification primitives:

| Variable | Type | Description |
|----------|------|-------------|
| `threadIdx` | Built-in | Thread index within block |
| `blockIdx` | Built-in | Block index within grid |
| `blockDim` | Built-in | Block dimensions |
| `gridDim` | Built-in | Grid dimensions |

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:24]()

### Warp Shuffle Operations

```mermaid
graph LR
    WarpOps["Warp Operations"] --> ShflSync["shfl_sync()"]
    WarpOps --> ShflUp["shfl_up_sync()"]
    WarpOps --> ShflDown["shfl_down_sync()"]
    WarpOps --> ShflXor["shfl_xor_sync()"]
    
    WarpOps --> ActiveMask["active_mask()"]
    ActiveMask --> |"provides mask for"| ShflSync
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:23]()

## Conversion and Utility Operations

### Data Type Conversion

```mermaid
graph TD
    ConvOps["Conversion Operations"] --> CVT["cvt()"]
    ConvOps --> CVTV["cvtv()"]
    
    CVT --> |"single element"| DataTypes["f32, f16, i32, i16, i8"]
    CVTV --> |"vector elements"| VectorTypes["f16x2, i16x2"]
    
    HalfOps["Half Precision"] --> SubF16x2["sub_f16x2()"]
    HalfOps --> FmaF16x2["fma_f16x2()"]
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:26,35]()

### Bit Manipulation

| Operation | Function | Purpose |
|-----------|----------|---------|
| Logic Operation | `lop3()` | 3-input logic operation |
| Permute | `prmt()` | Byte permutation |

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:36-37]()

## Matrix Operations

### WMMA (Warp Matrix Multiply-Accumulate)

```mermaid
graph LR
    WMMA["WMMA Operations"] --> WMMALoadA["wmma_load_a()"]
    WMMA --> WMMALoadB["wmma_load_b()"]
    WMMA --> WMMAMMA["wmma_mma()"]
    WMMA --> WMMAStore["wmma_store()"]
    
    WMMALoadA --> |"matrix A"| WMMACompute["wmma_mma()"]
    WMMALoadB --> |"matrix B"| WMMACompute
    WMMACompute --> WMMAStore
```

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:25]()

## Error Handling and Debugging

### Error Checking

The `check_cuda_error` primitive provides CUDA error checking capabilities within kernels.

**Sources:** [python/hidet/ir/primitives/cuda/__init__.py:28]()

## Usage Examples

### Basic Tensor Memory Operations

```python
# Allocate tensor memory
tmem_addr = shared_tensor("u32", [1])
tcgen05_alloc(tmem_addr, 64)

# Load data from tensor memory
regs = register_tensor(u32, [4])
tcgen05_ld(regs, tmem_addr[0], shape="32x32b", num="x4")

# Wait for completion
tcgen05_wait("ld")

# Store data to tensor memory  
tcgen05_st(tmem_addr[0], regs, shape="32x32b", num="x4")
tcgen05_wait("st")

# Deallocate
tcgen05_dealloc(tmem_addr[0], 64)
tcgen05_relinquish_alloc_permit()
```

**Sources:** [tests/ir/primitives/cuda/test_tcgen05_ldst.py:90-120]()

### Advanced Copy Operations

```python
# Create descriptor for shared memory
desc = make_tcgen05_cp_desc(
    leading_dim_offset=256,
    stride_dim_offset=512, 
    swizzle_mode=0
)

# Copy with multicast
tcgen05_cp(tmem_addr, desc, shape="64x128b", 
          cta_group=1, multicast="warpx2::02_13")
```

**Sources:** [tests/ir/primitives/cuda/test_tcgen05_cp.py:294-317]()

---

# Page: WGMMA and Advanced Features

# WGMMA and Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/ir/primitives/cuda/barrier.py](python/hidet/ir/primitives/cuda/barrier.py)
- [python/hidet/ir/primitives/cuda/copy_tma.py](python/hidet/ir/primitives/cuda/copy_tma.py)
- [python/hidet/ir/primitives/cuda/smem.py](python/hidet/ir/primitives/cuda/smem.py)
- [python/hidet/ir/primitives/cuda/wgmma.py](python/hidet/ir/primitives/cuda/wgmma.py)
- [python/hidet/transforms/cute/cuda/lower_ops/mbarrier.py](python/hidet/transforms/cute/cuda/lower_ops/mbarrier.py)
- [python/hidet/transforms/cute/generic/deadcode_elimination.py](python/hidet/transforms/cute/generic/deadcode_elimination.py)
- [tests/cute_kernel/test_hopper_gemm.py](tests/cute_kernel/test_hopper_gemm.py)
- [tests/cute_ops/test_tensor.py](tests/cute_ops/test_tensor.py)
- [tests/ir/primitives/cuda/test_wgmma.py](tests/ir/primitives/cuda/test_wgmma.py)

</details>



This document covers Hidet's implementation of Warpgroup Matrix Multiply Accumulate (WGMMA) instructions and related advanced GPU features for NVIDIA Hopper architecture (SM_90a). WGMMA enables high-throughput matrix operations by allowing entire warpgroups (128 threads) to cooperatively perform matrix multiply-accumulate operations using specialized tensor core units.

For general CUDA backend information, see [CUDA Backend](#6). For basic CUDA primitives, see [CUDA Primitives](#6.1). For GPU memory management, see [Memory Management](#6.3).

## WGMMA Architecture Overview

WGMMA operations in Hidet are built around a multi-layered architecture that provides both low-level instruction access and high-level integration with the compilation pipeline.

```mermaid
graph TB
    subgraph "High-Level APIs"
        CuTeOps["CuTe Operations<br/>mma(), copy(), partition()"]
        GemmKernels["GEMM Kernels<br/>gemm_rs(), gemm_ss()"]
    end
    
    subgraph "WGMMA Core System"
        WgmmaConfig["WgmmaConfig<br/>python/hidet/ir/primitives/cuda/wgmma.py:47"]
        InstrGen["Instruction Generation<br/>register_wgmma_instructions_generic()"]
        AsyncAPI["Async API<br/>wgmma_async()"]
    end
    
    subgraph "Memory & Synchronization"
        MatrixDesc["Matrix Descriptors<br/>make_wgmma_desc()"]
        Barriers["Memory Barriers<br/>wgmma_fence(), wgmma_commit_group()"]
        SmemMgr["Shared Memory<br/>dynamic_shared_memory()"]
    end
    
    subgraph "PTX Generation"
        PTXInstr["PTX Instructions<br/>wgmma.mma_async.sync.aligned"]
        AsmTemplate["Assembly Templates<br/>asm() statements"]
    end
    
    CuTeOps --> WgmmaConfig
    GemmKernels --> AsyncAPI
    WgmmaConfig --> InstrGen
    AsyncAPI --> MatrixDesc
    AsyncAPI --> Barriers
    InstrGen --> PTXInstr
    PTXInstr --> AsmTemplate
    MatrixDesc --> SmemMgr
```

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:1-540](), [tests/cute_kernel/test_hopper_gemm.py:1-408]()

## Configuration System

The `WgmmaConfig` class defines the parameters and constraints for WGMMA operations. Each configuration specifies the matrix dimensions, data types, and memory layouts required for a specific WGMMA instruction variant.

```mermaid
graph LR
    subgraph "Configuration Parameters"
        Dims["Matrix Dimensions<br/>m=64, n=8-256, k=8-32"]
        Types["Data Types<br/>f16, bf16, tf32, f8e4m3, f8e5m2, i8, u8"]
        Layouts["Memory Layouts<br/>a_load_map, c_store_map"]
        Arch["Architecture<br/>required_arch=(9,0,'a')"]
    end
    
    subgraph "Generated Configurations"
        ConfigDict["wgmma_configs Dict<br/>register_wgmma_configs()"]
        ConfigLookup["Config Lookup<br/>WgmmaConfig.get()"]
    end
    
    subgraph "Instruction Variants"
        RegInstr["Register Instructions<br/>wgmma_*_regs_*"]
        SmemInstr["Shared Memory Instructions<br/>wgmma_*_shared_*"]
        ScaleInstr["Scaling Variants<br/>scale_a, scale_b, scale_d"]
    end
    
    Dims --> ConfigDict
    Types --> ConfigDict
    Layouts --> ConfigDict
    Arch --> ConfigDict
    ConfigDict --> ConfigLookup
    ConfigLookup --> RegInstr
    ConfigLookup --> SmemInstr
    ConfigLookup --> ScaleInstr
```

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:47-99](), [python/hidet/ir/primitives/cuda/wgmma.py:104-255]()

### Supported Configurations

| Data Type | Matrix Size | K Dimension | Output Types | Special Features |
|-----------|-------------|-------------|--------------|------------------|
| `f16` | 64×(8-256)×16 | 16 | `f16`, `f32` | Transpose support |
| `bf16` | 64×(8-256)×16 | 16 | `f32` | Transpose support |
| `tf32` | 64×(8-256)×8 | 8 | `f32` | High precision |
| `f8e4m3`, `f8e5m2` | 64×(8-256)×32 | 32 | `f16`, `f32` | Compact storage |
| `i8`, `u8` | 64×(8-256)×32 | 32 | `i32` | Integer arithmetic |

The configuration system automatically generates instruction variants based on matrix layouts defined by task mappings. These mappings specify how threads within a warpgroup access matrix elements:

```python
# Example configuration for f16 matrices
a_load_map = row_spatial(4, 1) * col_repeat(2, 2, attrs="u+u+") * row_spatial(8, 4) * row_repeat(1, 2, attrs="u+u+")
c_store_map = row_spatial(4, 1) * col_repeat(2, n_values // 8, attrs="u+u+") * row_spatial(8, 4) * row_repeat(1, 2, attrs="u+u+")
```

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:110-139](), [python/hidet/ir/primitives/cuda/wgmma.py:170-194]()

## Instruction Generation

WGMMA instructions are dynamically generated based on configuration parameters and operand storage locations. The system supports both register-based and shared memory-based operands with various scaling and transpose options.

```mermaid
graph TB
    subgraph "Instruction Factory"
        GenericReg["register_wgmma_instructions_generic()<br/>python/hidet/ir/primitives/cuda/wgmma.py:257"]
        ParamCombos["Parameter Combinations<br/>scale_d × scale_a × scale_b × trans_a × trans_b"]
        TemplateGen["Template Generation<br/>PTX Assembly Templates"]
    end
    
    subgraph "Storage Types"
        RegStorage["Register Storage<br/>a_store_type='regs'"]
        SmemStorage["Shared Memory Storage<br/>a_store_type='shared'"]
    end
    
    subgraph "Generated Functions"
        RegFunc["cuda_wgmma_*_regs_*<br/>@script decorated functions"]
        SmemFunc["cuda_wgmma_*_shared_*<br/>@script decorated functions"]
        PrimReg["Primitive Registration<br/>register_primitive_function()"]
    end
    
    GenericReg --> ParamCombos
    ParamCombos --> RegStorage
    ParamCombos --> SmemStorage
    RegStorage --> TemplateGen
    SmemStorage --> TemplateGen
    TemplateGen --> RegFunc
    TemplateGen --> SmemFunc
    RegFunc --> PrimReg
    SmemFunc --> PrimReg
```

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:257-387]()

### Assembly Template Generation

The instruction generation process creates PTX assembly templates that are parameterized by the WGMMA configuration:

```python
# Example template for register-based operands
template_string = f"{inst_name} {{{', '.join([f'%{i}' for i in range(config.c_regs)])}}}, {{{', '.join([f'%{i}' for i in range(config.c_regs, config.c_regs + config.a_regs)])}}}, %{config.c_regs + config.a_regs}, {scale_d}, {scale_a}, {scale_b};"
```

The system handles different data type constraints:
- **Non-floating point types** (`i8`, `u8`): Only positive scaling factors
- **Transpose-capable types** (`f16`, `bf16`): Support transpose operations for shared memory operands
- **Register operands**: Cannot use transpose options

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:311-349](), [python/hidet/ir/primitives/cuda/wgmma.py:372-387]()

## Memory Management and Descriptors

WGMMA operations require specialized memory descriptors for shared memory operands and careful coordination with Hidet's memory management system.

```mermaid
graph TB
    subgraph "Memory Descriptor System"
        DescFunc["make_wgmma_desc()<br/>python/hidet/ir/primitives/cuda/wgmma.py:534"]
        EncodeFunc["encode_matrix_descriptor()<br/>python/hidet/ir/primitives/cuda/wgmma.py:528"]
        DescFormat["Matrix Descriptor Format<br/>64-bit descriptor encoding"]
    end
    
    subgraph "Shared Memory Management"
        DynSmem["dynamic_shared_memory()<br/>python/hidet/ir/primitives/cuda/smem.py:63"]
        SmemTypes["Supported Types<br/>int8, uint8, float16, float32, etc."]
        ByteOffset["Byte Offset Management<br/>Automatic alignment"]
    end
    
    subgraph "Address Calculation"
        CvtaAddr["cvta_generic_to_shared()<br/>Address conversion"]
        MatrixAddr["Matrix Start Address<br/>(addr & 0x3FFFF) >> 4"]
        SwizzleAddr["Swizzling Address<br/>(addr >> 0x7) & 0x7"]
    end
    
    DescFunc --> EncodeFunc
    EncodeFunc --> DescFormat
    DynSmem --> SmemTypes
    DynSmem --> ByteOffset
    DescFormat --> CvtaAddr
    CvtaAddr --> MatrixAddr
    CvtaAddr --> SwizzleAddr
```

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:527-540](), [python/hidet/ir/primitives/cuda/smem.py:23-66]()

### Matrix Descriptor Encoding

Matrix descriptors pack multiple address and layout parameters into a 64-bit value:

| Bits | Field | Description |
|------|-------|-------------|
| 15:0 | Start Address | Matrix start address (14 bits) |
| 31:16 | Leading Dimension | Offset to next matrix |
| 47:32 | Stride Dimension | Offset within matrix |
| 49:47 | Address High Bits | Additional address bits |
| 63:62 | Layout Type | Swizzling mode (0-3) |

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:533-539]()

## Synchronization Primitives

WGMMA operations require careful synchronization using specialized fence and barrier instructions to ensure correct memory ordering and operation completion.

```mermaid
graph LR
    subgraph "WGMMA Synchronization"
        WgmmaFence["wgmma_fence()<br/>python/hidet/ir/primitives/cuda/wgmma.py:506"]
        WgmmaCommit["wgmma_commit_group()<br/>python/hidet/ir/primitives/cuda/wgmma.py:511"]
        WgmmaWait["wgmma_wait_group()<br/>python/hidet/ir/primitives/cuda/wgmma.py:516"]
    end
    
    subgraph "Memory Barriers"
        MBarrierInit["mbarrier_init()<br/>python/hidet/ir/primitives/cuda/barrier.py:285"]
        MBarrierWait["mbarrier_wait()<br/>python/hidet/ir/primitives/cuda/barrier.py:293"]
        FenceAsync["fence_view_async_shared()<br/>python/hidet/ir/primitives/cuda/barrier.py:386"]
    end
    
    subgraph "PTX Instructions"
        FencePTX["wgmma.fence.sync.aligned;"]
        CommitPTX["wgmma.commit_group.sync.aligned;"]
        WaitPTX["wgmma.wait_group.sync.aligned N;"]
    end
    
    WgmmaFence --> FencePTX
    WgmmaCommit --> CommitPTX
    WgmmaWait --> WaitPTX
    MBarrierInit --> FenceAsync
    MBarrierWait --> FenceAsync
```

**Sources:** [python/hidet/ir/primitives/cuda/wgmma.py:442-487](), [python/hidet/ir/primitives/cuda/barrier.py:285-490]()

### Synchronization Patterns

The typical synchronization pattern for WGMMA operations follows this sequence:

1. **Fence before operation**: `wgmma_fence()` ensures memory visibility
2. **Issue WGMMA**: Multiple `wgmma_async()` calls
3. **Commit group**: `wgmma_commit_group()` batches operations
4. **Wait for completion**: `wgmma_wait_group(N)` waits for completion

**Sources:** [tests/cute_kernel/test_hopper_gemm.py:110-114](), [tests/cute_kernel/test_hopper_gemm.py:195-199]()

## Integration with CuTe

WGMMA operations integrate with Hidet's CuTe (Cute Tensor) system to provide high-level tensor operation APIs while maintaining access to low-level WGMMA performance.

```mermaid
graph TB
    subgraph "CuTe High-Level API"
        MmaOp["mma(tiled_mma, acc, a, b)<br/>High-level matrix multiply"]
        TiledMma["TiledMma<br/>Hierarchical MMA atoms"]
        MmaAtom["MmaAtom('warp_group')<br/>WGMMA atom definition"]
    end
    
    subgraph "Tensor Layout System"
        TensorView["tensor_view()<br/>Global memory tensors"]
        MakeTensor["make_tensor()<br/>Shared/register tensors"]
        Partition["partition_A(), partition_B()<br/>Thread partitioning"]
    end
    
    subgraph "Memory Operations"
        CopyOp["copy(auto_copy())<br/>Data movement"]
        MBarriers["make_mbarriers()<br/>Synchronization objects"]
        TmaCopy["TMA Copy Integration<br/>Tensor Memory Accelerator"]
    end
    
    subgraph "WGMMA Backend"
        WgmmaCall["wgmma_async()<br/>Direct WGMMA calls"]
        ConfigSelect["Automatic config selection"]
        PTXGen["PTX generation"]
    end
    
    MmaOp --> TiledMma
    TiledMma --> MmaAtom
    MmaAtom --> WgmmaCall
    TensorView --> Partition
    MakeTensor --> Partition
    Partition --> CopyOp
    CopyOp --> MBarriers
    MBarriers --> TmaCopy
    WgmmaCall --> ConfigSelect
    ConfigSelect --> PTXGen
```

**Sources:** [tests/cute_kernel/test_hopper_gemm.py:54-56](), [tests/cute_ops/test_tensor.py:17-30]()

### GEMM Implementation Patterns

Hidet provides several GEMM implementation patterns using WGMMA:

**Register-Shared (RS) Pattern:**
- Matrix A loaded into registers
- Matrix B in shared memory
- Suitable for smaller K dimensions

**Shared-Shared (SS) Pattern:**
- Both matrices A and B in shared memory  
- Better for larger tiles and complex layouts
- Requires more shared memory

**Single-Stage Pattern:**
- Simplified pipeline for specific use cases
- Reduced complexity and latency

**Sources:** [tests/cute_kernel/test_hopper_gemm.py:50-129](), [tests/cute_kernel/test_hopper_gemm.py:131-214](), [tests/cute_kernel/test_hopper_gemm.py:216-304]()

## Advanced Features

Beyond basic WGMMA, Hidet implements several advanced GPU features that complement high-performance matrix operations.

```mermaid
graph TB
    subgraph "Tensor Memory Accelerator (TMA)"
        TmaCopy["copy_tensor_g2s()<br/>python/hidet/ir/primitives/cuda/copy_tma.py:706"]
        TmaBulk["copy_bulk_g2s()<br/>python/hidet/ir/primitives/cuda/copy_tma.py:589"]
        TmaMulticast["Multicast Support<br/>Cluster-wide data distribution"]
    end
    
    subgraph "Memory Barrier System"
        MBarrierTypes["Barrier Types<br/>mbarrier_*, cp_async_*, fence_*"]
        ClusterSync["Cluster Synchronization<br/>Cross-CTA coordination"]
        TransactionTrack["Transaction Tracking<br/>Async completion"]
    end
    
    subgraph "Swizzling and Layouts"
        SwizzleModes["Swizzling Modes<br/>SW32, SW64, SW128, NOSW"]
        LayoutOptim["Layout Optimization<br/>Bank conflict avoidance"]
        TestLayout["test_layout class<br/>Swizzling verification"]
    end
    
    TmaCopy --> MBarrierTypes
    TmaBulk --> ClusterSync
    TmaMulticast --> TransactionTrack
    SwizzleModes --> LayoutOptim
    LayoutOptim --> TestLayout
```

**Sources:** [python/hidet/ir/primitives/cuda/copy_tma.py:589-805](), [tests/ir/primitives/cuda/test_wgmma.py:40-109]()

### TMA Integration

The Tensor Memory Accelerator provides high-bandwidth asynchronous data movement that pairs well with WGMMA operations:

| TMA Feature | Description | Integration Point |
|-------------|-------------|-------------------|
| Bulk Copy | Large contiguous transfers | Pre-load operands for WGMMA |
| Tensor Copy | Multi-dimensional transfers | Complex tensor layouts |
| Multicast | Cluster-wide distribution | Shared operand broadcasting |
| Async Completion | Non-blocking operation | Overlap with computation |

**Sources:** [python/hidet/ir/primitives/cuda/copy_tma.py:130-555]()

## Testing and Validation

Hidet includes comprehensive testing infrastructure to validate WGMMA functionality across different configurations and usage patterns.

```mermaid
graph LR
    subgraph "Test Infrastructure"
        WgmmaTests["test_wgmma.py<br/>tests/ir/primitives/cuda/test_wgmma.py"]
        CuTeTests["test_tensor.py<br/>tests/cute_ops/test_tensor.py"]
        GemmTests["test_hopper_gemm.py<br/>tests/cute_kernel/test_hopper_gemm.py"]
    end
    
    subgraph "Test Configuration"
        ParamGen["pytest_generate_tests()<br/>Dynamic test generation"]
        FullTest["--full-wgmma-test<br/>Comprehensive testing"]
        RandomTest["Random configuration<br/>Quick validation"]
    end
    
    subgraph "Validation Areas"
        Correctness["Numerical correctness<br/>np.testing.assert_allclose()"]
        Architecture["Architecture support<br/>SM_90a validation"]
        Performance["Performance verification<br/>Benchmark comparison"]
    end
    
    WgmmaTests --> ParamGen
    CuTeTests --> FullTest
    GemmTests --> RandomTest
    ParamGen --> Correctness
    FullTest --> Architecture
    RandomTest --> Performance
```

**Sources:** [tests/ir/primitives/cuda/test_wgmma.py:263-318](), [tests/cute_ops/test_tensor.py:36-311]()

### Test Coverage

The test suite covers:

- **All supported data types**: f16, bf16, tf32, f8e4m3, f8e5m2, i8, u8
- **Matrix dimensions**: Various M×N×K combinations within WGMMA constraints  
- **Memory layouts**: Register vs shared memory operands
- **Swizzling modes**: SW32, SW64, SW128, NOSW with transpose variants
- **Scaling factors**: Positive/negative scaling for supported types
- **Architecture validation**: SM_90a capability checking

**Sources:** [tests/ir/primitives/cuda/test_wgmma.py:248-257](), [tests/ir/primitives/cuda/test_wgmma.py:322-486]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/__init__.py](python/hidet/__init__.py)
- [python/hidet/ffi/__init__.py](python/hidet/ffi/__init__.py)
- [python/hidet/runtime/storage.py](python/hidet/runtime/storage.py)

</details>



This document covers Hidet's memory management system, which provides unified memory allocation, pooling, and cross-device transfer capabilities across CUDA, HIP, and CPU devices. The system is built around device-specific memory APIs, storage abstractions, and pooled allocation strategies to optimize memory usage and reduce allocation overhead.

For information about CUDA-specific primitives and low-level GPU programming, see [CUDA Primitives](#6.1). For details about advanced GPU features and WGMMA operations, see [WGMMA and Advanced Features](#6.2).

## Architecture Overview

The memory management system consists of several key components that work together to provide efficient memory allocation across different device types.

### Memory Management Architecture

```mermaid
graph TB
    subgraph "API Layer"
        Storage["Storage"]
        MemoryPool["MemoryPool"]
        DeviceMemoryPools["DeviceMemoryPools"]
    end
    
    subgraph "Device APIs"
        MemoryAPI["MemoryAPI"]
        CudaMemoryAPI["CudaMemoryAPI"]
        HipMemoryAPI["HipMemoryAPI"]
        CpuMemoryAPI["CpuMemoryAPI"]
        CUDAHostMemoryAPI["CUDAHostMemoryAPI"]
        HIPHostMemoryAPI["HIPHostMemoryAPI"]
    end
    
    subgraph "Backend Systems"
        HidetCuda["hidet.cuda"]
        HidetHip["hidet.hip"]
        HidetFFI["hidet.ffi.crt"]
    end
    
    Storage --> MemoryPool
    MemoryPool --> DeviceMemoryPools
    DeviceMemoryPools --> MemoryAPI
    MemoryAPI --> CudaMemoryAPI
    MemoryAPI --> HipMemoryAPI
    MemoryAPI --> CpuMemoryAPI
    MemoryAPI --> CUDAHostMemoryAPI
    MemoryAPI --> HIPHostMemoryAPI
    
    CudaMemoryAPI --> HidetCuda
    HipMemoryAPI --> HidetHip
    CpuMemoryAPI --> HidetFFI
    CUDAHostMemoryAPI --> HidetCuda
    HIPHostMemoryAPI --> HidetHip
```

Sources: [python/hidet/runtime/storage.py:1-534]()

## Device-Specific Memory APIs

The memory management system uses device-specific APIs to handle memory allocation and deallocation. Each device type has its own `MemoryAPI` implementation that provides the appropriate backend calls.

### Memory API Hierarchy

```mermaid
graph TB
    MemoryAPI["MemoryAPI<br/>Base Class"]
    
    subgraph "GPU Device APIs"
        CudaMemoryAPI["CudaMemoryAPI<br/>malloc_async/free_async"]
        HipMemoryAPI["HipMemoryAPI<br/>malloc_async/free_async"]
    end
    
    subgraph "Host Memory APIs"
        CUDAHostMemoryAPI["CUDAHostMemoryAPI<br/>malloc_host/free_host"]
        HIPHostMemoryAPI["HIPHostMemoryAPI<br/>malloc_host/free_host"]
        CpuMemoryAPI["CpuMemoryAPI<br/>crt.malloc/crt.free"]
    end
    
    MemoryAPI --> CudaMemoryAPI
    MemoryAPI --> HipMemoryAPI
    MemoryAPI --> CUDAHostMemoryAPI
    MemoryAPI --> HIPHostMemoryAPI
    MemoryAPI --> CpuMemoryAPI
```

### Base Memory API

The `MemoryAPI` class provides the interface that all device-specific implementations must follow:

| Method | Purpose |
|--------|---------|
| `malloc(nbytes)` | Allocate memory and return address |
| `free(addr)` | Free memory at given address |
| `memory_info()` | Get memory usage information |

Each implementation tracks allocated memory in `addr2nbytes` dictionary and maintains statistics for `allocated` and `peak_allocated` bytes.

Sources: [python/hidet/runtime/storage.py:40-56]()

### CUDA Memory API

The `CudaMemoryAPI` uses asynchronous memory operations for optimal performance:

- Uses `hidet.cuda.malloc_async()` and `hidet.cuda.free_async()` for device memory
- Automatically handles device context switching
- Tracks memory usage and reports out-of-memory conditions
- Provides `memory_info()` through `hidet.cuda.memory_info()`

Sources: [python/hidet/runtime/storage.py:57-77]()

### HIP Memory API

The `HipMemoryAPI` provides similar functionality for AMD GPUs:

- Uses `hidet.hip.malloc_async()` and `hidet.hip.free_async()`
- Handles device context management automatically
- Compatible with AMD ROCm runtime

Sources: [python/hidet/runtime/storage.py:97-117]()

### CPU Memory API

The `CpuMemoryAPI` handles host memory allocation:

- Uses `hidet.ffi.crt.malloc()` and `hidet.ffi.crt.free()`
- Provides standard C library memory allocation
- No device context management required

Sources: [python/hidet/runtime/storage.py:137-157]()

## Storage Abstraction

The `Storage` class provides a unified interface for memory blocks across all device types. It encapsulates the memory address, size, device information, and cleanup logic.

### Storage Lifecycle

```mermaid
graph LR
    Creation["Storage.new(device, nbytes)"]
    Usage["Memory Usage"]
    Transfer["Cross-device Transfer"]
    Cleanup["Automatic Cleanup"]
    
    Creation --> Usage
    Usage --> Transfer
    Transfer --> Usage
    Usage --> Cleanup
    
    subgraph "Creation Details"
        Creation --> MemoryPool["current_memory_pool(device)"]
        MemoryPool --> Malloc["pool.malloc(nbytes)"]
    end
    
    subgraph "Transfer Methods"
        Transfer --> CPU["storage.cpu()"]
        Transfer --> CUDA["storage.cuda(device_id)"]
        Transfer --> HIP["storage.hip(device_id)"]
        Transfer --> Async["storage.*_async(stream)"]
    end
```

### Storage Properties

| Property | Type | Description |
|----------|------|-------------|
| `device` | `Device` | Device where memory is allocated |
| `addr` | `int` | Memory address |
| `num_bytes` | `int` | Size of allocated memory |
| `free_handler` | `Callable` | Function to call when storage is freed |

Sources: [python/hidet/runtime/storage.py:159-178]()

### Cross-Device Memory Transfer

The `Storage` class provides methods for transferring memory between devices:

**Synchronous Transfer Methods:**
- `cpu()` - Transfer to CPU
- `cuda(device_id)` - Transfer to CUDA device
- `hip(device_id)` - Transfer to HIP device
- `copy()` - Copy within same device

**Asynchronous Transfer Methods:**
- `cpu_async(stream)` - Asynchronous CPU transfer
- `cuda_async(device_id, stream)` - Asynchronous CUDA transfer
- `copy_async(stream)` - Asynchronous copy within device

The transfer implementation handles various scenarios:
- Peer-to-peer transfers between CUDA devices
- Host-to-device and device-to-host transfers
- Automatic stream management

Sources: [python/hidet/runtime/storage.py:204-377]()

## Memory Pooling

The memory pooling system reduces allocation overhead by reusing memory blocks and maintaining pools of free memory organized by size.

### Memory Pool Architecture

```mermaid
graph TB
    subgraph "MemoryPool Components"
        MemoryAPI["memory_api: MemoryAPI"]
        BlockSize["block_size: int"]
        MaxReserve["max_reserve_size: int"]
        MemoryBlocks["memory_blocks: Dict[int, List[Storage]]"]
    end
    
    subgraph "Pool Operations"
        Malloc["malloc(nbytes)"]
        Free["free(storage)"]
        Clear["clear()"]
        Status["status()"]
    end
    
    subgraph "Allocation Strategy"
        RoundUp["Round up to block_size"]
        CheckPool["Check pool for free blocks"]
        DirectAlloc["Direct allocation if none available"]
        OOMHandle["Out-of-memory handling"]
    end
    
    MemoryAPI --> Malloc
    BlockSize --> RoundUp
    RoundUp --> CheckPool
    CheckPool --> DirectAlloc
    DirectAlloc --> OOMHandle
    
    Free --> MemoryBlocks
    MemoryBlocks --> Clear
    Clear --> Status
```

### Memory Pool Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `block_size` | 4096 | Minimum allocation unit in bytes |
| `max_reserve_size` | 4 GB (GPU) / 512 MB (CPU) | Maximum pooled memory |

### Allocation Strategy

The memory pool uses a block-based allocation strategy:

1. **Size Alignment**: Requested size is rounded up to the nearest multiple of `block_size`
2. **Pool Lookup**: Check if a free block of the required size exists in the pool
3. **Reuse or Allocate**: Return pooled block if available, otherwise allocate new memory
4. **Out-of-Memory Handling**: If allocation fails, trigger garbage collection and clear pool

Sources: [python/hidet/runtime/storage.py:379-451]()

## Device Memory Pool Management

The `DeviceMemoryPools` class manages memory pools across different devices, automatically creating appropriate pool configurations based on device capabilities.

### Device Pool Configuration

```mermaid
graph TB
    subgraph "CUDA Available"
        CudaDevice["cuda device"]
        CudaPool["CudaMemoryAPI<br/>block_size=4096<br/>max_reserve=4GB"]
        
        CUDAHost["cpu/vcuda device"]
        CUDAHostPool["CUDAHostMemoryAPI<br/>block_size=4096<br/>max_reserve=512MB"]
    end
    
    subgraph "HIP Available"
        HipDevice["hip device"]
        HipPool["HipMemoryAPI<br/>block_size=4096<br/>max_reserve=4GB"]
        
        HIPHost["cpu/vhip device"]
        HIPHostPool["HIPHostMemoryAPI<br/>block_size=4096<br/>max_reserve=512MB"]
    end
    
    subgraph "CPU Only"
        CpuDevice["cpu device"]
        CpuPool["CpuMemoryAPI<br/>block_size=4096<br/>max_reserve=512MB"]
    end
    
    CudaDevice --> CudaPool
    CUDAHost --> CUDAHostPool
    HipDevice --> HipPool
    HIPHost --> HIPHostPool
    CpuDevice --> CpuPool
```

### Global Memory Pool Access

The system provides global access to memory pools through:

- `current_memory_pool(device)` - Get the current pool for a device
- `memory_pool(pool)` - Context manager to temporarily change the active pool
- `_device2pool` - Global device-to-pool mapping

Sources: [python/hidet/runtime/storage.py:467-534]()

## Memory Pool Context Management

The memory pool system supports temporary pool switching through the `MemoryPoolContext` class, which allows different parts of the system to use custom memory allocation strategies.

### Context Manager Usage

```mermaid
graph LR
    Enter["__enter__()"]
    SavePrev["Save previous pool"]
    SetNew["Set new pool"]
    Execute["Execute code"]
    Exit["__exit__()"]
    RestorePrev["Restore previous pool"]
    
    Enter --> SavePrev
    SavePrev --> SetNew
    SetNew --> Execute
    Execute --> Exit
    Exit --> RestorePrev
```

This allows for scoped memory pool management where specific operations can use custom allocation strategies without affecting the global pool configuration.

Sources: [python/hidet/runtime/storage.py:453-465]()

## Memory Monitoring and Debugging

The memory management system provides detailed monitoring and debugging capabilities through the memory pool status reporting.

### Memory Status Information

| Metric | Description |
|--------|-------------|
| Allocated | Total memory allocated from underlying API |
| Peak | Maximum memory usage reached |
| Reserved | Memory held in pools but not actively used |
| Active | Currently active memory (Allocated - Reserved) |

The `status()` method provides formatted output with human-readable byte counts and supports colored output for better visibility during debugging.

Sources: [python/hidet/runtime/storage.py:429-446]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/hidet/runtime/int_fastdiv.h](include/hidet/runtime/int_fastdiv.h)
- [python/hidet/graph/ops/linear.py](python/hidet/graph/ops/linear.py)
- [python/hidet/ir/primitives/cuda/fastintdiv.py](python/hidet/ir/primitives/cuda/fastintdiv.py)
- [python/hidet/ir/primitives/runtime.py](python/hidet/ir/primitives/runtime.py)
- [python/hidet/testing/torch_utils.py](python/hidet/testing/torch_utils.py)
- [python/hidet/transforms/convert_div_to_fastintdiv.py](python/hidet/transforms/convert_div_to_fastintdiv.py)
- [src/hidet/runtime/int_fastdiv.cpp](src/hidet/runtime/int_fastdiv.cpp)
- [tests/benchmarks/bench_dynamic.py](tests/benchmarks/bench_dynamic.py)
- [tests/benchmarks/bench_op.py](tests/benchmarks/bench_op.py)
- [tests/benchmarks/bench_op_torch_api.py](tests/benchmarks/bench_op_torch_api.py)
- [tests/benchmarks/bench_transformer.py](tests/benchmarks/bench_transformer.py)
- [tests/benchmarks/bench_vision.py](tests/benchmarks/bench_vision.py)
- [tests/benchmarks/run_configs.json](tests/benchmarks/run_configs.json)
- [tests/benchmarks/run_configs_full.json](tests/benchmarks/run_configs_full.json)
- [tests/frontends/torch/test_torch_dyn_shape.py](tests/frontends/torch/test_torch_dyn_shape.py)

</details>



This document covers Hidet's testing and benchmarking infrastructure, which provides comprehensive tools for validating correctness and measuring performance of compiled models and operators. The system supports both unit-level operator testing and end-to-end model benchmarking across multiple ML frameworks and hardware targets.

For information about the broader development infrastructure and CI/CD processes, see [CI/CD Pipeline](#7.3). For details about specific testing frameworks and utilities, see [Testing Framework](#7.1).

## Testing Infrastructure Overview

Hidet's testing system is built around a unified framework that supports correctness verification, performance measurement, and cross-framework compatibility testing. The core infrastructure provides abstractions for backend compilation, result verification, and benchmark execution.

```mermaid
graph TB
    subgraph "Testing Core"
        TU["torch_utils.py<br/>TestingUtilities"]
        CM["check_module()<br/>CorrectnessVerification"] 
        BE["Backend<br/>CompilationManager"]
        BM["bench_model()<br/>PerformanceMeasurement"]
    end
    
    subgraph "Test Types"
        UT["UnitTests<br/>OperatorLevel"]
        IT["IntegrationTests<br/>ModelLevel"] 
        PT["PerformanceTests<br/>BenchmarkSuite"]
        DT["DynamicTests<br/>ShapeVariation"]
    end
    
    subgraph "Target Frameworks"
        TF["TorchFrontend<br/>torch.compile"]
        OF["ONNXFrontend<br/>ModelImport"]
        HN["HidetNative<br/>DirectAPI"]
    end
    
    TU --> CM
    TU --> BE  
    TU --> BM
    
    CM --> UT
    BM --> PT
    BE --> IT
    BE --> DT
    
    UT --> TF
    IT --> TF
    PT --> TF
    DT --> TF
    
    IT --> OF
    PT --> HN
    
    style TU fill:#f9f9f9
    style CM fill:#e6f3ff  
    style BE fill:#fff2e6
    style BM fill:#e6ffe6
```

Sources: [python/hidet/testing/torch_utils.py:1-253]()

## Core Testing Components

### Backend Management

The `Backend` class provides a unified interface for configuring and managing different compilation backends during testing:

```mermaid
graph LR
    subgraph "Backend Configuration"
        BC["Backend<br/>Class"]
        BCfg["BackendConfig<br/>{backend,mode,dtype,cache}"]
        BINIT["init_hidet()<br/>HidetSetup"]
    end
    
    subgraph "Compilation Targets"
        HID["hidet<br/>HidetBackend"]
        EAG["eager<br/>PyTorchEager"]
        IND["inductor<br/>TorchInductor"]
        CUS["custom<br/>OtherBackends"]
    end
    
    subgraph "Runtime Configuration"
        TC["tensor_core<br/>EnableTensorCore"]
        SW["steal_weights<br/>WeightOptimization"]
        CS["compile_server<br/>RemoteCompilation"]
        CD["cache_dir<br/>CacheManagement"]
    end
    
    BC --> BCfg
    BCfg --> BINIT
    
    BC --> HID
    BC --> EAG
    BC --> IND  
    BC --> CUS
    
    BINIT --> TC
    BINIT --> SW
    BINIT --> CS
    BINIT --> CD
    
    style BC fill:#ffeeee
    style BINIT fill:#eeffee
```

Sources: [python/hidet/testing/torch_utils.py:121-160]()

### Correctness Verification

The `check_module` function performs comprehensive correctness validation by comparing outputs between eager PyTorch execution and compiled Hidet execution:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `torch.nn.Module` | The module to verify |
| `args` | `Sequence[torch.Tensor]` | Input arguments for the model |
| `device` | `str` | Target device ('cuda', 'cpu', 'hip') |
| `atol` | `float` | Absolute tolerance for numerical comparison |
| `rtol` | `float` | Relative tolerance for numerical comparison |
| `dynamic` | `bool` | Enable dynamic shape support |
| `dynamic_indices` | `Dict[int, List[int]]` | Axes to mark as dynamic per argument |

The verification process includes shape validation, dtype consistency checks, and numerical accuracy assessment with automatic precision handling for `bfloat16` data types.

Sources: [python/hidet/testing/torch_utils.py:32-118]()

### Performance Measurement

The benchmarking system provides multiple measurement functions optimized for different use cases:

```mermaid
graph TD
    subgraph "Benchmark Functions"
        BM["bench_model()<br/>StandardBenchmark"]
        BGM["bench_gen_model()<br/>GenerativeModels"]
        _BM["_bench_model()<br/>CoreImplementation"]
        _BGM["_bench_gen_model()<br/>GenerativeCore"]
    end
    
    subgraph "Measurement Process"
        WU["WarmupIterations<br/>SystemStabilization"]
        GC["GarbageCollection<br/>MemoryCleanup"]
        TM["TimeMapping<br/>CUDAEvents/time.time_ns"]
        CC["CorrectnessCheck<br/>OutputValidation"]
    end
    
    subgraph "Optimization Features"
        GCD["gc_disabled()<br/>PythonGCDisabled"]
        CE["CudaEvents<br/>PreciseTiming"]
        CS["CudaSync<br/>FullSynchronization"]
        MC["MemoryCache<br/>CacheClearing"]
    end
    
    BM --> _BM
    BGM --> _BGM
    
    _BM --> WU
    _BM --> GC
    _BM --> TM
    _BM --> CC
    
    WU --> GCD
    TM --> CE
    TM --> CS
    GC --> MC
    
    style BM fill:#e6f3ff
    style _BM fill:#fff2e6
    style GCD fill:#f0f8f0
```

Sources: [python/hidet/testing/torch_utils.py:163-244]()

## Benchmark Suite Architecture

### Configuration-Driven Benchmarking

The benchmark system uses JSON configuration files to define comprehensive test suites covering models, operators, and parameter variations:

```mermaid
graph TB
    subgraph "Configuration Structure"
        RC["run_configs.json<br/>BenchmarkDefinitions"]
        RCF["run_configs_full.json<br/>ExtendedSuite"]
    end
    
    subgraph "Benchmark Categories"
        MOD["Models<br/>EndToEndWorkloads"]
        OPS["Operators<br/>PrimitiveOperations"] 
        PAR["Parameters<br/>InputConfigurations"]
        DTY["DataTypes<br/>PrecisionVariants"]
    end
    
    subgraph "Model Types"
        TRANS["Transformers<br/>bert,llama,gemma"]
        VIS["Vision<br/>resnet,efficientnet,vit"]
        GEN["Generative<br/>CausalLM,MaskedLM"]
    end
    
    subgraph "Operator Types"  
        MAT["MatMul<br/>matmul_f16,batch_matmul"]
        CONV["Convolution<br/>conv2d,conv2d_gemm_f16"]
        ATT["Attention<br/>attn,attn_mask_add"]
        RED["Reduction<br/>reduce,sum"]
        LIN["Linear<br/>linear_static,linear_dynamic"]
    end
    
    RC --> MOD
    RC --> OPS
    RCF --> PAR
    RCF --> DTY
    
    MOD --> TRANS
    MOD --> VIS
    MOD --> GEN
    
    OPS --> MAT
    OPS --> CONV
    OPS --> ATT
    OPS --> RED
    OPS --> LIN
    
    style RC fill:#fff2e6
    style MOD fill:#e6f3ff
    style OPS fill:#f0f8f0
```

Sources: [tests/benchmarks/run_configs.json:1-1252](), [tests/benchmarks/run_configs_full.json:1-3072]()

### Benchmark Execution Pipeline

Each benchmark type follows a standardized execution pattern with specialized implementations for different workload characteristics:

| Benchmark Script | Purpose | Key Features |
|------------------|---------|--------------|
| `bench_transformer.py` | Transformer model benchmarking | Supports both causal and masked LM, generation benchmarks |
| `bench_vision.py` | Computer vision model benchmarking | TorchVision model integration, accuracy validation |
| `bench_op.py` | Operator-level benchmarking | Direct Hidet API usage, CUDA graph optimization |
| `bench_op_torch_api.py` | Torch API operator benchmarking | PyTorch frontend comparison testing |
| `bench_dynamic.py` | Dynamic shape benchmarking | Shape variation and recompilation testing |

Sources: [tests/benchmarks/bench_transformer.py:1-188](), [tests/benchmarks/bench_vision.py:1-67](), [tests/benchmarks/bench_op.py:1-201]()

## Advanced Testing Features

### Dynamic Shape Testing

The dynamic shape testing infrastructure validates Hidet's ability to handle variable input dimensions without recompilation:

```mermaid
graph LR
    subgraph "Dynamic Shape Pipeline"
        DST["DynamicShapeTest<br/>TestFramework"]
        MD["mark_dynamic()<br/>TorchDynamo"]
        NC["no_compilation()<br/>ValidationMode"]
    end
    
    subgraph "Test Phases"
        P1["Phase1<br/>InitialCompilation"]
        P2["Phase2<br/>ShapeVariation"]
        P3["Phase3<br/>NoRecompilation"]
    end
    
    subgraph "Validation Methods"
        MAN["Manual<br/>mark_dynamic()"]
        HEU["Heuristic<br/>AutomaticDetection"]
        VER["Verification<br/>OutputCorrectness"]
    end
    
    DST --> MD
    DST --> NC
    
    MD --> P1
    P1 --> P2
    P2 --> P3
    
    P1 --> MAN
    P2 --> HEU
    P3 --> VER
    
    style DST fill:#ffeeee
    style P2 fill:#eeffee
    style VER fill:#eeeeff
```

Sources: [tests/frontends/torch/test_torch_dyn_shape.py:1-103]()

### Performance Optimization Features

The testing infrastructure includes several optimizations to ensure accurate and reliable performance measurements:

- **Garbage Collection Control**: Uses `gc_disabled()` context manager to prevent Python GC interference during timing
- **CUDA Event Timing**: Leverages CUDA events for high-precision GPU timing measurements  
- **Memory Management**: Automatic cache clearing and workspace management
- **Warmup Iterations**: Configurable warmup phases to ensure stable performance baselines
- **TF32 Control**: Disables TF32 for accuracy testing, enables for performance testing

Sources: [python/hidet/testing/torch_utils.py:91-196]()

This comprehensive testing and benchmarking infrastructure ensures Hidet maintains both correctness and performance across its supported models, operators, and hardware targets while providing developers with robust tools for validation and optimization.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/hidet/runtime/int_fastdiv.h](include/hidet/runtime/int_fastdiv.h)
- [python/hidet/ir/primitives/cuda/fastintdiv.py](python/hidet/ir/primitives/cuda/fastintdiv.py)
- [python/hidet/ir/primitives/runtime.py](python/hidet/ir/primitives/runtime.py)
- [python/hidet/testing/torch_utils.py](python/hidet/testing/torch_utils.py)
- [python/hidet/transforms/convert_div_to_fastintdiv.py](python/hidet/transforms/convert_div_to_fastintdiv.py)
- [src/hidet/runtime/int_fastdiv.cpp](src/hidet/runtime/int_fastdiv.cpp)
- [tests/benchmarks/bench_dynamic.py](tests/benchmarks/bench_dynamic.py)
- [tests/benchmarks/bench_transformer.py](tests/benchmarks/bench_transformer.py)

</details>



This document covers Hidet's testing framework, which provides utilities for verifying correctness and measuring performance of compiled models. The framework enables comparison between PyTorch eager execution and Hidet-compiled execution, supports dynamic shape testing, and includes comprehensive benchmarking capabilities.

For information about the CI/CD pipeline and automated testing infrastructure, see [CI/CD Pipeline](#7.3). For performance measurement tools and benchmark configurations, see [Benchmarking System](#7.2).

## Core Testing Components

The testing framework is primarily implemented in [python/hidet/testing/torch_utils.py]() and provides several key classes and functions for model verification and performance measurement.

### Testing Architecture

```mermaid
graph TB
    subgraph "Testing Framework Core"
        TU["torch_utils.py<br/>Main Testing Module"]
        FM["FunctionalModule<br/>Function Wrapper"]
        BE["Backend<br/>Compilation Manager"]
    end

    subgraph "Verification System"
        CM["check_module()<br/>Correctness Verification"]
        CV["Comparison Logic<br/>Shape/dtype/value checks"]
        DM["Dynamic Marking<br/>torch._dynamo.mark_dynamic"]
    end

    subgraph "Benchmarking System"
        BM["bench_model()<br/>Standard Benchmarking"]
        BG["bench_gen_model()<br/>Generation Benchmarking"]
        GC["gc_disabled()<br/>Memory Management"]
    end

    subgraph "Backend Management"
        HC["Hidet Configuration<br/>dynamo_config settings"]
        CS["Compile Server<br/>Remote compilation"]
        CC["Cache Control<br/>cache_dir management"]
    end

    TU --> FM
    TU --> BE
    TU --> CM
    TU --> BM
    BE --> HC
    BE --> CS
    BE --> CC
    CM --> CV
    CM --> DM
    BM --> BG
    BM --> GC
```

Sources: [python/hidet/testing/torch_utils.py:1-253]()

### Key Testing Classes

The `FunctionalModule` class wraps functional operations as PyTorch modules for testing:

```mermaid
graph LR
    subgraph "FunctionalModule Pattern"
        OP["Functional Operation<br/>torch.matmul, torch.conv2d"]
        FM["FunctionalModule<br/>__init__(op)"]
        FW["forward(*args, **kwargs)<br/>return self.op(*args, **kwargs)"]
    end

    OP --> FM
    FM --> FW
```

The `Backend` class manages compilation configuration and model compilation:

```mermaid
graph TB
    subgraph "Backend Class Structure"
        BE["Backend.__init__()<br/>backend, mode, dtype, cache"]
        IH["init_hidet()<br/>Configure Hidet settings"]
        CO["compile(model)<br/>Apply torch.compile"]
    end

    subgraph "Hidet Configuration"
        TC["dynamo_config.use_tensor_core(True)"]
        SW["dynamo_config.steal_weights(True)"]
        CD["option.cache_dir()"]
        CS["compile_server settings"]
    end

    BE --> IH
    BE --> CO
    IH --> TC
    IH --> SW
    IH --> CD
    IH --> CS
```

Sources: [python/hidet/testing/torch_utils.py:23-30](), [python/hidet/testing/torch_utils.py:121-160]()

## Correctness Verification System

The `check_module()` function provides comprehensive correctness verification by comparing outputs between PyTorch eager execution and Hidet compilation.

### Verification Workflow

```mermaid
graph TD
    subgraph "Input Processing"
        IN["Input Arguments<br/>Sequence[torch.Tensor]"]
        DC["Device Conversion<br/>device_to_torch()"]
        DM["Dynamic Marking<br/>dynamic_indices mapping"]
    end

    subgraph "Model Compilation"
        TC["torch.compile()<br/>backend='hidet'"]
        CF["Compilation Flags<br/>dynamic=True/False"]
    end

    subgraph "Execution Phase"
        EE["Eager Execution<br/>model(*torch_args)"]
        CE["Compiled Execution<br/>model_opt(*hidet_args)"]
        TF["TF32 Control<br/>cudnn.allow_tf32=False"]
    end

    subgraph "Output Verification"
        SC["Shape Comparison<br/>torch_output.shape == hidet_output.shape"]
        DTC["Dtype Comparison<br/>torch_output.dtype == hidet_output.dtype"]
        NC["Numerical Comparison<br/>numpy.testing.assert_allclose"]
    end

    IN --> DC
    DC --> DM
    DM --> TC
    TC --> CF
    CF --> EE
    CF --> CE
    EE --> TF
    CE --> TF
    TF --> SC
    SC --> DTC
    DTC --> NC
```

The verification process includes several key checks:

- **Shape validation**: Ensures output tensors have identical shapes
- **Data type consistency**: Verifies dtype preservation through compilation
- **Numerical accuracy**: Uses configurable absolute and relative tolerances
- **Special handling**: BFloat16 tensors are converted to Float32 for comparison

Sources: [python/hidet/testing/torch_utils.py:32-118]()

### Dynamic Shape Support

The framework supports dynamic shape testing through PyTorch's dynamic marking system:

```mermaid
graph LR
    subgraph "Dynamic Shape Workflow"
        DI["dynamic_indices<br/>Dict[int, List[int]]"]
        AM["Argument Processing<br/>for arg_pos, arg in enumerate(args)"]
        DM["torch._dynamo.mark_dynamic<br/>(tensor, dynamic_axis)"]
        CM["Compilation<br/>dynamic=True"]
    end

    DI --> AM
    AM --> DM
    DM --> CM
```

Sources: [python/hidet/testing/torch_utils.py:78-80]()

## Benchmarking System

The framework provides two main benchmarking functions for different use cases:

### Standard Model Benchmarking

The `bench_model()` function measures execution latency for standard inference workloads:

```mermaid
graph TD
    subgraph "Benchmarking Workflow"
        WU["Warmup Phase<br/>warmup_iters iterations"]
        CC["Cache Clearing<br/>torch.cuda.empty_cache()"]
        CV["Correctness Validation<br/>torch.testing.assert_close()"]
    end

    subgraph "Timing Measurement"
        ST["Start Timing<br/>time.time_ns()"]
        BI["Benchmark Iterations<br/>bench_iters loop"]
        ET["End Timing<br/>torch.cuda.synchronize()"]
        LC["Latency Calculation<br/>(end - start) / bench_iters / 10**6"]
    end

    subgraph "Memory Management"
        GC["gc_disabled()<br/>Context Manager"]
        ME["Memory Cleanup<br/>torch.cuda.empty_cache()"]
    end

    WU --> CC
    CC --> CV
    CV --> ST
    ST --> BI
    BI --> ET
    ET --> LC
    GC --> WU
    GC --> ME
```

Sources: [python/hidet/testing/torch_utils.py:163-197]()

### Generation Model Benchmarking

The `bench_gen_model()` function specializes in benchmarking autoregressive text generation:

```mermaid
graph LR
    subgraph "Generation Benchmarking"
        II["Input Processing<br/>tokenizer, inputs, genlen"]
        GL["Generation Loop<br/>one_iter() function"]
        LO["Logits Processing<br/>torch.softmax(), torch.argmax()"]
        TC["Token Concatenation<br/>torch.cat([inputs, predicted])"]
        EOS["EOS Detection<br/>END_OF_SENTENCE_ID check"]
    end

    II --> GL
    GL --> LO
    LO --> TC
    TC --> EOS
    EOS --> GL
```

Sources: [python/hidet/testing/torch_utils.py:199-244]()

## Backend Configuration Management

The `Backend` class centralizes compilation configuration and supports multiple backends:

### Hidet Backend Configuration

```mermaid
graph TB
    subgraph "Hidet Configuration Options"
        TC["use_tensor_core(True)<br/>Enable Tensor Core usage"]
        SW["steal_weights(True)<br/>Weight optimization"]
        CD["cache_dir()<br/>Cache directory management"]
    end

    subgraph "Compile Server Integration"
        CS["CI_CS_HOSTNAME<br/>Server address"]
        CP["CI_CS_PORT<br/>Server port"]
        CU["CI_CS_USERNAME<br/>Authentication"]
        CR["REPO_NAME, REPO_BRANCH<br/>Repository tracking"]
    end

    subgraph "Debug Options"
        DT["debug_cache_tuning<br/>Tuning diagnostics"]
        SL["save_lower_ir<br/>IR preservation"]
        VF["debug_show_verbose_flow_graph<br/>Graph visualization"]
        GI["dump_graph_ir<br/>IR output"]
    end

    TC --> CS
    SW --> CS  
    CD --> CS
    CS --> DT
    CS --> SL
    CS --> VF
    CS --> GI
```

Sources: [python/hidet/testing/torch_utils.py:130-151]()

## Usage Patterns and Examples

### Transformer Model Testing

The framework is extensively used for testing transformer models across different architectures:

```mermaid
graph TB
    subgraph "Model Categories"
        MLM["Masked Language Models<br/>BERT, ALBERT, DistilBERT"]
        CLM["Causal Language Models<br/>Llama, GPT, Mistral"]
        QA["Question Answering<br/>Specialized architectures"]
    end

    subgraph "Test Configuration"
        MC["model_class mapping<br/>AutoModelForMaskedLM, AutoModelForCausalLM"]
        SN["short_to_full_model_name<br/>Name resolution"]
        BC["Backend Configuration<br/>dtype, backend, mode, cache"]
    end

    subgraph "Benchmarking Functions"
        BML["bench_masked_lm()<br/>Sequence classification tasks"]
        BCL["bench_causal_lm()<br/>Text generation tasks"]
    end

    MLM --> MC
    CLM --> MC
    QA --> MC
    MC --> SN
    SN --> BC
    BC --> BML
    BC --> BCL
```

Sources: [tests/benchmarks/bench_transformer.py:12-44](), [tests/benchmarks/bench_transformer.py:46-76]()

### Dynamic Shape Testing

The framework supports testing with dynamic batch dimensions and sequence lengths:

```mermaid
graph LR
    subgraph "Dynamic Test Patterns"
        RM["ReduceModule<br/>torch.sum operations"]
        MM["MatMulModule<br/>Matrix multiplication"]
        CM["ConvModule<br/>Convolution operations"]
    end

    subgraph "Dynamic Marking"
        MD0["mark_dynamic(tensor, 0)<br/>Batch dimension"]
        MD1["mark_dynamic(tensor, 1)<br/>Sequence/feature dimension"]
    end

    subgraph "Test Execution"
        CO["Backend compilation"]
        EX["Model execution"]
        BM["bench_model() measurement"]
    end

    RM --> MD0
    MM --> MD0
    CM --> MD0
    MD0 --> CO
    MD1 --> CO
    CO --> EX
    EX --> BM
```

Sources: [tests/benchmarks/bench_dynamic.py:6-63]()

The testing framework provides a comprehensive foundation for verifying correctness and measuring performance across Hidet's compilation pipeline, supporting both static and dynamic workloads with flexible backend configuration.

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/ops/linear.py](python/hidet/graph/ops/linear.py)
- [tests/benchmarks/bench_op.py](tests/benchmarks/bench_op.py)
- [tests/benchmarks/bench_op_torch_api.py](tests/benchmarks/bench_op_torch_api.py)
- [tests/benchmarks/bench_vision.py](tests/benchmarks/bench_vision.py)
- [tests/benchmarks/run_configs.json](tests/benchmarks/run_configs.json)
- [tests/benchmarks/run_configs_full.json](tests/benchmarks/run_configs_full.json)
- [tests/frontends/torch/test_torch_dyn_shape.py](tests/frontends/torch/test_torch_dyn_shape.py)

</details>



The benchmarking system provides comprehensive performance measurement capabilities for Hidet's operators, models, and compilation pipeline. It supports both native Hidet operator benchmarks and PyTorch integration benchmarks across different backends, enabling performance comparison and regression testing.

For information about testing functionality and correctness validation, see [Testing Framework](#7.1). For details about CI/CD integration of benchmarks, see [CI/CD Pipeline](#7.3).

## Architecture Overview

The benchmarking system consists of four main components: configuration management, operator benchmarking, model benchmarking, and backend abstraction layers.

```mermaid
graph TB
    subgraph "Configuration Layer"
        RC["run_configs.json<br/>Standard benchmark configs"]
        RCF["run_configs_full.json<br/>Extended benchmark suite"]
    end
    
    subgraph "Benchmark Runners"
        BO["bench_op.py<br/>Native Hidet operators"]
        BOT["bench_op_torch_api.py<br/>PyTorch API benchmarks"]
        BV["bench_vision.py<br/>Vision model benchmarks"]
    end
    
    subgraph "Testing Infrastructure"
        BM["bench_model()<br/>Performance measurement"]
        BE["Backend<br/>Compilation abstraction"]
        IH["init_hidet()<br/>Environment setup"]
    end
    
    subgraph "Hidet Runtime"
        HG["hidet.graph.optimize()"]
        CG["cuda_graph()"]
        OPS["hidet.ops.*"]
    end
    
    RC --> BO
    RCF --> BO
    RC --> BOT
    RC --> BV
    
    BO --> BM
    BOT --> BE
    BV --> BE
    
    BO --> IH
    BO --> HG
    BO --> CG
    BO --> OPS
    
    BE --> BM
```

**Sources:** [tests/benchmarks/run_configs.json:1-1252](), [tests/benchmarks/bench_op.py:1-201](), [tests/benchmarks/bench_op_torch_api.py:1-182](), [tests/benchmarks/bench_vision.py:1-67]()

## Configuration System

The benchmark configuration system uses JSON files to define comprehensive benchmark suites with standardized parameter sets and execution specifications.

### Configuration Structure

Each benchmark configuration contains the following fields:

| Field | Description | Example Values |
|-------|-------------|----------------|
| `type` | Benchmark category | `"model"`, `"operator"` |
| `id` | Numeric identifier | `1`, `2`, `16` |
| `name` | Benchmark name | `"bert-base-uncased"`, `"matmul_f16"` |
| `runfile` | Execution script | `"bench_transformer.py"`, `"bench_op.py"` |
| `param_id` | Parameter set ID | `14`, `15`, `22` |
| `param_name` | Parameter description | `"bs=16,seqlen=256"`, `"1x4096x4096,1x4096x4096"` |
| `dtype_id` | Data type ID | `1`, `2` |
| `dtype_name` | Data type name | `"float16"`, `"bfloat16"` |
| `original_model` | Source model (optional) | `"Llama3.1-8B"`, `"Llama3.1-70B"` |

### Configuration Files

```mermaid
graph LR
    subgraph "Benchmark Configs"
        RC["run_configs.json<br/>Core benchmark suite<br/>~150 configurations"]
        RCF["run_configs_full.json<br/>Extended suite<br/>~1200+ configurations"]
    end
    
    subgraph "Model Categories"
        TRANS["Transformer Models<br/>BERT, GPT, Llama, Gemma"]
        VIS["Vision Models<br/>ResNet, EfficientNet, ViT"]
        OPS["Operators<br/>MatMul, Conv2D, Attention"]
    end
    
    RC --> TRANS
    RC --> VIS  
    RC --> OPS
    RCF --> TRANS
    RCF --> VIS
    RCF --> OPS
```

**Sources:** [tests/benchmarks/run_configs.json:1-1252](), [tests/benchmarks/run_configs_full.json:1-2439]()

## Operator Benchmarking

The operator benchmarking system provides direct performance measurement of Hidet's primitive operations through the `bench_op.py` module.

### Benchmark Function Mapping

The system maintains a registry of benchmark functions accessible through `bench_func_map`:

```python
bench_func_map = {
    'matmul_f16': bench_matmul_f16,
    'batch_matmul': bench_batch_matmul,
    'conv2d': bench_conv2d,
    'transpose2d': bench_transpose2d,
    'conv2d_gemm_f16': bench_conv2d_gemm_f16,
    'attn': bench_attn,
    'attn_mask_add': bench_attn_mask_add,
    'reduce': bench_reduce,
    'linear_static': bench_linear_static,
    'linear_dynamic': bench_linear_dynamic,
}
```

### Benchmark Execution Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        ARGS["Command Line Args<br/>operator, params, dtype"]
        PARSE["Parameter Parsing<br/>Shape extraction"]
    end
    
    subgraph "Graph Construction"
        SYM["hidet.symbol()<br/>Symbolic tensors"]
        OPS["hidet.ops.*<br/>Operation creation"]
        TRACE["hidet.trace_from()<br/>Graph tracing"]
    end
    
    subgraph "Optimization"
        OPT["hidet.graph.optimize()<br/>Graph optimization"]
        CUDA["cuda_graph()<br/>CUDA graph creation"]
    end
    
    subgraph "Measurement"
        BENCH["bench_model()<br/>Performance timing"]
        ASYNC["run_async()<br/>Asynchronous execution"]
    end
    
    ARGS --> PARSE
    PARSE --> SYM
    SYM --> OPS
    OPS --> TRACE
    TRACE --> OPT
    OPT --> CUDA
    CUDA --> BENCH
    BENCH --> ASYNC
```

### Linear Operation Benchmarking

The linear operation benchmarks support both static and dynamic shape scenarios:

- **Static Linear (`bench_linear_static`)**: Fixed input dimensions with standard optimization
- **Dynamic Linear (`bench_linear_dynamic`)**: Variable batch dimensions using symbolic shapes

The dynamic implementation uses a specialized `CudaGraph` construction to handle variable input sizes while maintaining performance benefits.

**Sources:** [tests/benchmarks/bench_op.py:8-201]()

## PyTorch Integration Benchmarking

The `bench_op_torch_api.py` module provides benchmarks using PyTorch's API with different compilation backends, enabling performance comparison between Hidet and other optimization systems.

### Backend Abstraction

The `Backend` class encapsulates different compilation strategies:

```mermaid
graph LR
    subgraph "Backend Types"
        HIDET["hidet<br/>torch.compile backend"]
        MAXAUTO["max-autotune<br/>Triton optimization"]
        EAGER["eager<br/>PyTorch native"]
    end
    
    subgraph "Compilation Modes"
        DEFAULT["default<br/>Standard optimization"]
        MAXAUTOM["max-autotune<br/>Maximum optimization"]
    end
    
    subgraph "Model Creation"
        MOD["PyTorch Module<br/>Operation wrapper"]
        COMP["Compiled Model<br/>Backend-optimized"]
    end
    
    HIDET --> COMP
    MAXAUTO --> COMP
    EAGER --> COMP
    
    DEFAULT --> COMP
    MAXAUTOM --> COMP
    
    MOD --> COMP
```

### Supported Operations

The PyTorch benchmarking system supports the following operation categories:

| Operation | Implementation | Key Features |
|-----------|----------------|--------------|
| Matrix Multiplication | `torch_matmul` | Variable shape support |
| 2D Convolution | `torch_conv2d` | Functional API usage |
| Scaled Dot-Product Attention | `torch_attn` | Optional attention masks |
| Reduction Operations | `torch_sum` | Configurable reduction axes |
| Tensor Reshaping | `torch_reshape` | Shape transformation |
| Tensor Transposition | `torch_transpose` | Multi-dimensional transpose |
| Linear Layers | `SimpleLinearModule` | Bias-free linear transformations |

**Sources:** [tests/benchmarks/bench_op_torch_api.py:8-182]()

## Vision Model Benchmarking

The vision model benchmarking system in `bench_vision.py` provides end-to-end performance measurement for complete computer vision models using the TorchVision model zoo.

### Model Support

```mermaid
graph TB
    subgraph "Vision Model Categories"
        CLASS["Classification Models<br/>ResNet, EfficientNet, MobileNet"]
        SEG["Segmentation Models<br/>DeepLab, FCN, LRASPP"]
        DETECT["Detection Models<br/>YOLOv7 (Hub integration)"]
    end
    
    subgraph "Model Loading"
        TV["torchvision.models<br/>Standard models"]
        TVSEG["torchvision.models.segmentation<br/>Segmentation models"]
        HUB["torch.hub<br/>External models"]
    end
    
    subgraph "Execution Pipeline"
        COMPILE["Backend compilation<br/>torch.compile"]
        BENCH["Performance measurement<br/>bench_model()"]
        VALID["Correctness validation<br/>Output comparison"]
    end
    
    CLASS --> TV
    SEG --> TVSEG
    DETECT --> HUB
    
    TV --> COMPILE
    TVSEG --> COMPILE
    HUB --> COMPILE
    
    COMPILE --> BENCH
    COMPILE --> VALID
```

### Correctness Validation

The vision benchmarking system includes automatic correctness validation by comparing compiled model outputs against eager execution results. Different tolerance levels are applied based on data type and model characteristics:

- **Float16**: `atol=1e-2, rtol=1e-2` with model-specific adjustments
- **Float32**: `atol=1e-4, rtol=1e-4` for higher precision validation

**Sources:** [tests/benchmarks/bench_vision.py:8-67]()

## Performance Measurement Infrastructure

The benchmarking infrastructure relies on the `bench_model` function from `hidet.testing.torch_utils` for consistent performance measurement across all benchmark types.

### Measurement Process

```mermaid
graph LR
    subgraph "Warmup Phase"
        WARM["Model warmup<br/>JIT compilation"]
        STAB["Performance stabilization<br/>Cache population"]
    end
    
    subgraph "Timing Phase"
        SYNC["GPU synchronization<br/>Accurate timing"]
        MULT["Multiple iterations<br/>Statistical reliability"]
        AVG["Average calculation<br/>Final latency"]
    end
    
    subgraph "Output"
        LAT["Latency (ms)<br/>Performance metric"]
    end
    
    WARM --> STAB
    STAB --> SYNC
    SYNC --> MULT
    MULT --> AVG
    AVG --> LAT
```

The measurement infrastructure ensures reliable benchmarking through:

- **GPU Synchronization**: Proper CUDA synchronization for accurate timing
- **Statistical Sampling**: Multiple iterations to reduce measurement variance  
- **CUDA Graph Integration**: Leveraging CUDA graphs for optimal performance
- **Backend Abstraction**: Consistent interface across different compilation backends

**Sources:** [tests/benchmarks/bench_op.py:17-18](), [tests/benchmarks/bench_op_torch_api.py:153-163](), [tests/benchmarks/bench_vision.py:28-32]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/Dockerfile](.github/Dockerfile)
- [.github/actions/build-base-image/action.yaml](.github/actions/build-base-image/action.yaml)
- [.github/scripts/set_test_matrix.py](.github/scripts/set_test_matrix.py)
- [.github/scripts/start_instances.py](.github/scripts/start_instances.py)
- [.github/scripts/stop_instances.py](.github/scripts/stop_instances.py)
- [.github/workflows/check-pr-title.yaml](.github/workflows/check-pr-title.yaml)
- [.github/workflows/launch.yaml](.github/workflows/launch.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [.github/workflows/publish-centml-pypi.yaml](.github/workflows/publish-centml-pypi.yaml)
- [.github/workflows/regression.yaml](.github/workflows/regression.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [docs/source/genindex.rst](docs/source/genindex.rst)
- [scripts/lint/pylintrc](scripts/lint/pylintrc)
- [tests/cute_fusion/test_matmul_residual_bias.py](tests/cute_fusion/test_matmul_residual_bias.py)

</details>



This document covers Hidet's continuous integration and continuous deployment (CI/CD) infrastructure, including automated testing, quality checks, performance regression testing, and release processes. The CI/CD system ensures code quality, maintains performance standards, and automates deployment workflows across multiple GPU architectures.

For information about the testing framework and benchmarking tools used within the CI/CD pipeline, see [Testing Framework](#7.1) and [Benchmarking System](#7.2).

## Overview

Hidet's CI/CD pipeline is built on GitHub Actions and consists of several interconnected workflows that handle different aspects of software quality assurance and deployment:

- **Functional Testing**: Multi-GPU testing across L4, H100, A10, and A100 architectures
- **Code Quality**: Automated linting, formatting, and PR validation
- **Performance Monitoring**: Regression testing with database-backed result tracking
- **Documentation**: Automated documentation building and deployment
- **Release Management**: Wheel building and PyPI publishing

## Main Testing Pipeline

The primary testing workflow is defined in [.github/workflows/tests.yaml:1-330]() and orchestrates comprehensive testing across multiple GPU configurations.

### Workflow Architecture

```mermaid
flowchart TD
    subgraph "Trigger Events"
        A[Push to main] --> E[tests.yaml]
        B[Pull Request] --> E
        C[Schedule Cron] --> E
        D[Manual Dispatch] --> E
    end
    
    subgraph "Setup Phase"
        E --> F[set_gpu_types]
        E --> G[build-and-push-docker]
        F --> H[Dynamic GPU Selection]
        G --> I[Base Container Image]
    end
    
    subgraph "Documentation Build"
        H --> J[build-docs-l4]
        H --> K[build-docs-h100]
        H --> L[build-docs-a10]
        H --> M[build-docs-a100]
    end
    
    subgraph "Test Matrix Generation"
        N[list-test-dirs] --> O[set_test_matrix.py]
        O --> P[Dynamic Test Matrix]
    end
    
    subgraph "Test Execution"
        P --> Q[run-test-l4]
        P --> R[run-test-h100]
        P --> S[run-test-a10]
        P --> T[run-test-a100]
        P --> U[run-test-amdgpu]
    end
    
    subgraph "Final Validation" 
        Q --> V[final-status-indicator]
        R --> V
        S --> V
        T --> V
        U --> V
    end
```

**GPU Type Selection**

The pipeline dynamically selects GPU types based on trigger conditions through [.github/scripts/set_gpu_types.sh:77]():

| GPU Type | Default Trigger | Use Case |
|----------|----------------|----------|
| L4 | Push/PR/Schedule | Standard development testing |
| H100 | Manual dispatch | High-performance validation |
| A10 | Manual dispatch | Mid-range GPU testing |
| A100 | Manual dispatch | Large-scale model testing |
| AMD GPU | PR comment trigger | AMD ROCm compatibility |

**Test Matrix Generation**

Tests are automatically discovered and parallelized using [.github/scripts/set_test_matrix.py:1-38](), which:
- Scans for test files matching `test_*.py` or `*_test.py` patterns
- Groups tests by top-level directory under `tests/`
- Creates a dynamic matrix for parallel execution

Sources: [.github/workflows/tests.yaml:1-330](), [.github/scripts/set_gpu_types.sh:77](), [.github/scripts/set_test_matrix.py:1-38]()

### Container Infrastructure

The testing pipeline uses containerized environments built from [.github/Dockerfile:1-11]():

```mermaid
flowchart LR
    subgraph "Base Image"
        A[nvcr.io/nvidia/pytorch:25.01-py3] --> B[Install Dependencies]
    end
    
    subgraph "Build Process"
        B --> C[build_wheel.sh]
        C --> D[Install Hidet Wheel]
        D --> E[Install Models]
        E --> F[Clear Cache]
    end
    
    subgraph "Execution Environment"
        F --> G[Container with GPU Access]
        G --> H[--gpus all option]
        G --> I[Shared Memory Access]
    end
```

The container setup includes:
- PyTorch CUDA environment from NVIDIA NGC
- Hidet wheel build and installation
- Development dependencies and test models
- GPU access configuration for testing

Sources: [.github/Dockerfile:1-11](), [.github/actions/build-base-image/action.yaml:1-43]()

## Automated Quality Checks

### Code Formatting and Linting

The [.github/workflows/lint.yaml:1-50]() workflow enforces code quality standards:

```mermaid
flowchart TD
    A[Push/PR Trigger] --> B[Setup Python 3.9]
    B --> C[Install Dependencies]
    C --> D[Black Formatting Check]
    C --> E[Pylint Analysis] 
    C --> F[Clang-format Check]
    
    D --> G[Python Code Standards]
    E --> H[Code Quality Analysis]
    F --> I[C++ Code Standards]
    
    G --> J[Build Success/Failure]
    H --> J
    I --> J
```

**Formatting Standards**:
- **Black**: Line length 120, skip string normalization [.github/workflows/lint.yaml:40]()
- **Pylint**: Custom configuration with relaxed rules for ML code [scripts/lint/pylintrc:1-665]()
- **Clang-format**: C++ code formatting for native components [.github/workflows/lint.yaml:48-49]()

### Pull Request Validation

PR titles are validated using [.github/workflows/check-pr-title.yaml:1-48]() to enforce structured commit messages:

- Format: `[Category1][Category2]...[CategoryN] Description`
- Maximum length: 72 characters
- Required space after categories

Sources: [.github/workflows/lint.yaml:1-50](), [scripts/lint/pylintrc:1-665](), [.github/workflows/check-pr-title.yaml:1-48]()

## Performance Regression Testing

The regression testing system in [.github/workflows/regression.yaml:1-172]() provides comprehensive performance monitoring with database-backed result tracking.

### Regression Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Initialization"
        A[Manual Trigger] --> B[start_instances.py]
        B --> C[Launch AWS/GCP Instances]
        B --> D[Configure Hardware]
        C --> E[Instance Status Check]
    end
    
    subgraph "Test Configuration"
        E --> F[Database Query]
        F --> G[Model Configurations]
        F --> H[Operator Configurations]
        G --> I[run_configs.json]
        H --> I
    end
    
    subgraph "Execution"
        I --> J[Docker Container Build]
        J --> K[SLURM Job Execution]
        K --> L[Performance Benchmarks]
        L --> M[Result Collection]
    end
    
    subgraph "Data Management"
        M --> N[upload_results.py] 
        N --> O[Database Storage]
        O --> P[Performance Tracking]
    end
    
    subgraph "Cleanup"
        P --> Q[stop_instances.py]
        Q --> R[Instance Shutdown]
    end
```

**Instance Management**

The system manages cloud instances through [.github/scripts/start_instances.py:1-153]():
- AWS EC2 instances for variable workloads
- Always-on instances for consistent access
- Automatic startup, health checking, and shutdown
- Database-driven configuration management

**Performance Data Collection**

Test configurations are dynamically generated from database queries:
- Model benchmarks with various input parameters [.github/scripts/start_instances.py:62-75]()
- Operator benchmarks with different data types [.github/scripts/start_instances.py:76-90]()
- Hardware-specific result tracking

Sources: [.github/workflows/regression.yaml:1-172](), [.github/scripts/start_instances.py:1-153](), [.github/scripts/stop_instances.py:1-50]()

## Release and Publishing

### PyPI Publishing Pipeline

The [.github/workflows/publish-centml-pypi.yaml:1-182]() workflow handles automated package releases:

```mermaid
flowchart TD
    subgraph "Build Phase"
        A[Manual Trigger] --> B[build-wheel]
        B --> C[Version Configuration]
        C --> D[Wheel Generation]
        D --> E[Artifact Upload]
    end
    
    subgraph "Testing Phase"
        E --> F[list-test-dirs]
        F --> G[Test Matrix]
        G --> H[Release Testing]
        H --> I[Wheel Validation]
    end
    
    subgraph "Publishing Phase"
        I --> J[GCP Authentication]
        J --> K[Artifact Registry Setup]
        K --> L[Version Management]
        L --> M[Twine Upload]
    end
```

**Key Features**:
- Manual version specification for release control
- Optional test skipping for hotfix releases
- GCP Artifact Registry integration
- Automatic cleanup of previous versions

### Nightly Documentation

The [.github/workflows/nightly.yaml:1-39]() workflow maintains up-to-date documentation:
- Scheduled daily builds at midnight UTC
- GPU-accelerated documentation generation
- Automatic deployment to documentation site

Sources: [.github/workflows/publish-centml-pypi.yaml:1-182](), [.github/workflows/nightly.yaml:1-39]()

## Manual CI Control

The [.github/workflows/launch.yaml:1-40]() workflow provides on-demand CI execution through:

- Manual workflow dispatch with instance control options
- Comment-triggered execution via `$hidet-ci launch` in PR comments
- Integration with internal regression testing infrastructure
- Configurable instance shutdown behavior

This enables developers to trigger comprehensive testing on-demand while managing cloud resource costs.

Sources: [.github/workflows/launch.yaml:1-40]()

## Concurrency and Resource Management

The CI/CD system implements sophisticated concurrency control to optimize resource usage:

- **Workflow-level concurrency**: Cancels in-progress runs when new commits are pushed [.github/workflows/tests.yaml:54-56]()
- **Job-level concurrency**: Prevents resource conflicts across GPU types [.github/workflows/tests.yaml:97-99]()
- **Timeout management**: 120-minute limits for documentation builds, 2880-minute limits for regression tests
- **Fail-fast disabled**: Allows partial test results in matrix builds [.github/workflows/tests.yaml:199]()

This approach ensures efficient use of limited GPU resources while maintaining comprehensive test coverage across the development workflow.

Sources: [.github/workflows/tests.yaml:54-56](), [.github/workflows/tests.yaml:97-99](), [.github/workflows/tests.yaml:199]()

---

# Page: Development and Tools

# Development and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/ir/cute/ops/__init__.py](python/hidet/ir/cute/ops/__init__.py)
- [python/hidet/ir/cute/ops/algorithm.py](python/hidet/ir/cute/ops/algorithm.py)
- [python/hidet/ir/cute/ops/misc.py](python/hidet/ir/cute/ops/misc.py)
- [python/hidet/ir/cute/ops/tensor.py](python/hidet/ir/cute/ops/tensor.py)
- [python/hidet/ir/functors/cute_functor.py](python/hidet/ir/functors/cute_functor.py)
- [python/hidet/ir/tools/printer.py](python/hidet/ir/tools/printer.py)
- [python/hidet/kernels/__init__.py](python/hidet/kernels/__init__.py)
- [python/hidet/transforms/cute/cuda/cost_model.py](python/hidet/transforms/cute/cuda/cost_model.py)
- [python/hidet/transforms/cute/cuda/lower_cute_dialect.py](python/hidet/transforms/cute/cuda/lower_cute_dialect.py)
- [python/hidet/transforms/cute/cuda/lower_ops/__init__.py](python/hidet/transforms/cute/cuda/lower_ops/__init__.py)
- [python/hidet/transforms/cute/cuda/lower_ops/copy.py](python/hidet/transforms/cute/cuda/lower_ops/copy.py)
- [python/hidet/transforms/cute/cuda/lower_ops/misc.py](python/hidet/transforms/cute/cuda/lower_ops/misc.py)
- [python/hidet/transforms/cute/cuda/lower_ops/partition.py](python/hidet/transforms/cute/cuda/lower_ops/partition.py)
- [python/hidet/transforms/cute/cuda/lower_ops/registry.py](python/hidet/transforms/cute/cuda/lower_ops/registry.py)
- [python/hidet/transforms/cute/cuda/resolve_bank_conflict.py](python/hidet/transforms/cute/cuda/resolve_bank_conflict.py)
- [python/hidet/transforms/cute/cuda/shared_memory_allocation.py](python/hidet/transforms/cute/cuda/shared_memory_allocation.py)
- [python/hidet/utils/__init__.py](python/hidet/utils/__init__.py)
- [python/hidet/utils/benchmark/__init__.py](python/hidet/utils/benchmark/__init__.py)
- [python/hidet/utils/benchmark/bench.py](python/hidet/utils/benchmark/bench.py)
- [python/hidet/utils/benchmark/gpu_freq.py](python/hidet/utils/benchmark/gpu_freq.py)
- [python/hidet/utils/benchmark/utils.py](python/hidet/utils/benchmark/utils.py)
- [python/hidet/utils/gc.py](python/hidet/utils/gc.py)
- [python/hidet/utils/py.py](python/hidet/utils/py.py)
- [tests/utils/benchmark/example.py](tests/utils/benchmark/example.py)

</details>



This section covers the development tools, utilities, and analysis frameworks that support Hidet's compilation pipeline and debugging workflow. These tools enable developers to profile performance, visualize intermediate representations, analyze transformations, and benchmark kernels.

For information about the core compilation pipeline, see [Compilation Pipeline](#4). For testing and CI/CD infrastructure, see [CI/CD Pipeline](#7.3).

## Overview of Development Infrastructure

Hidet provides a comprehensive suite of development tools organized into three main categories: general utilities and helpers, IR analysis and visualization tools, and development infrastructure for extending the compiler.

```mermaid
graph TB
    subgraph "General Utilities"
        Timer["Timer"]
        Profiler["HidetProfiler"]
        Colors["Color Functions"]
        TableBuilder["TableBuilder"]
        MathUtils["Math Utilities"]
    end
    
    subgraph "Benchmarking Framework"
        Bench["Bench"]
        BenchData["BenchData"]
        GPUFreq["GPUSetFrequencyForBenchmarking"]
        BenchUtils["Benchmark Utils"]
    end
    
    subgraph "IR Tools"
        IRPrinter["IRPrinter"]
        CostModel["LatencyModel"]
        BankConflict["ResolveBankConflict"]
        MemoryAnalysis["SharedMemoryAllocationAnalysis"]
    end
    
    subgraph "Development Infrastructure"
        OpRegistry["OpEmitter Registry"]
        Buffer["Buffer Management"]
        TmaTensor["TMA Tensor Utils"]
        LowerOps["Operation Lowering"]
    end
    
    Timer --> Profiler
    Bench --> BenchData
    Bench --> GPUFreq
    IRPrinter --> CostModel
    CostModel --> BankConflict
    OpRegistry --> Buffer
    Buffer --> TmaTensor
    OpRegistry --> LowerOps
```

**Development Tools Architecture**

Sources: [python/hidet/utils/__init__.py:1-29](), [python/hidet/utils/py.py:1-573](), [python/hidet/utils/benchmark/__init__.py:1-14](), [python/hidet/ir/tools/printer.py:1-825]()

## Utilities and Helpers

### Core Utility Functions

The `hidet.utils.py` module provides essential utility functions for development and debugging:

**Timing and Profiling:**
- `Timer` - Context manager for measuring execution time with human-readable output
- `HidetProfiler` - Python profiler wrapper with automatic result formatting
- `repeat_until_converge` - Utility for iterative algorithms

**Display and Formatting:**
- Color functions (`green`, `red`, `blue`, `cyan`, `bold`) for terminal output
- `TableBuilder` - Formatted table creation with multiple output formats
- `str_indent` - String indentation utility

**Mathematical Utilities:**
- `gcd`, `lcm` - Greatest common divisor and least common multiple
- `factorize` - Integer factorization
- `cdiv` - Ceiling division
- `prod` - Product of sequence elements

```mermaid
graph LR
    subgraph "Timing Tools"
        TimerClass["Timer"]
        ProfilerClass["HidetProfiler"]
    end
    
    subgraph "Display Tools"
        ColorFuncs["Color Functions"]
        TableBuilderClass["TableBuilder"]
    end
    
    subgraph "Math Utils"
        GcdLcm["gcd/lcm"]
        Factorize["factorize"]
        CeilDiv["cdiv"]
    end
    
    TimerClass --> ProfilerClass
    ColorFuncs --> TableBuilderClass
    GcdLcm --> Factorize
```

**Core Utility Classes and Functions**

Sources: [python/hidet/utils/py.py:171-209](), [python/hidet/utils/py.py:288-306](), [python/hidet/utils/py.py:332-357](), [python/hidet/utils/py.py:384-458]()

### Benchmarking Framework

Hidet includes a sophisticated benchmarking framework for performance measurement and comparison:

**Key Components:**
- `Bench` - Main benchmarking class for running comparative performance tests
- `BenchData` - Data container with plotting and analysis capabilities
- `do_bench` - Low-level function benchmarking with statistical analysis
- `GPUSetFrequencyForBenchmarking` - GPU frequency control for consistent measurements

**Benchmarking Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant Bench
    participant GPUFreq as "GPUSetFrequencyForBenchmarking"
    participant BenchData
    
    User->>Bench: "Configure benchmark"
    User->>Bench: "Register functions to test"
    Bench->>GPUFreq: "Set fixed GPU frequency"
    Bench->>Bench: "Run warmup iterations"
    Bench->>Bench: "Measure execution times"
    Bench->>BenchData: "Collect results"
    GPUFreq->>GPUFreq: "Restore original frequency"
    BenchData->>User: "Return analysis results"
```

**Benchmark Execution Flow**

The framework supports both simple function timing and complex comparative analysis with statistical significance testing.

Sources: [python/hidet/utils/benchmark/bench.py:1-385](), [python/hidet/utils/benchmark/gpu_freq.py:1-87](), [python/hidet/utils/benchmark/utils.py:1-190]()

## IR Tools and Analysis

### IR Printing and Visualization

The `IRPrinter` class provides human-readable representation of Hidet's intermediate representation:

**Printer Capabilities:**
- **IR Module Printing** - Complete module structure with functions and metadata
- **Function Printing** - Parameter lists, return types, attributes, and body statements
- **Expression Printing** - All IR expression types with proper precedence
- **Statement Printing** - Control flow, declarations, and operations
- **Type Printing** - Data types, tensor types, and layout representations

```mermaid
graph TB
    subgraph "IR Printer System"
        IRPrinter["IRPrinter"]
        IRFunctor["IRFunctor"]
        Namer["Namer"]
        DocSystem["Doc System"]
    end
    
    subgraph "Printable IR Nodes"
        IRModule["IRModule"]
        Function["Function"]
        Stmt["Statements"]
        Expr["Expressions"]
        Type["Types"]
    end
    
    subgraph "CuTe Dialect Support"
        TiledOps["Tiled Operations"]
        TensorLayout["Tensor Layouts"]
        CuteOps["CuTe Operations"]
    end
    
    IRPrinter --> IRFunctor
    IRPrinter --> Namer
    IRPrinter --> DocSystem
    IRModule --> IRPrinter
    Function --> IRPrinter
    Stmt --> IRPrinter
    Expr --> IRPrinter
    Type --> IRPrinter
    TiledOps --> IRPrinter
    TensorLayout --> IRPrinter
    CuteOps --> IRPrinter
```

**IR Printer Architecture**

The printer uses a visitor pattern to traverse IR nodes and generates formatted text output with proper indentation and syntax highlighting.

Sources: [python/hidet/ir/tools/printer.py:92-825](), [python/hidet/ir/functors/cute_functor.py:1-598]()

### Performance Analysis Tools

**Cost Model for Performance Prediction:**

The `LatencyModel` provides instruction-level performance estimation for CuTe dialect operations:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Instruction Modeling** | Maps operations to PTX instructions | `Opcode`, `independent_cpi_lut`, `dependent_cpi_lut` |
| **Operation Analysis** | Analyzes tile-level operations | `LatencyModel.visit_*` methods |
| **Pipeline Modeling** | Models instruction overlap and dependencies | `ops_on_the_fly`, `var2op` |

**Bank Conflict Analysis:**

The `ResolveBankConflict` pass analyzes and resolves shared memory bank conflicts:

```mermaid
graph LR
    subgraph "Analysis Phase"
        TensorAlias["Tensor Alias Analysis"]
        CopyAnalysis["Copy Operation Analysis"]
        ConflictDetection["Bank Conflict Detection"]
    end
    
    subgraph "Resolution Phase"
        SwizzleGeneration["Swizzle Function Generation"]
        ConflictTesting["Conflict Testing"]
        LayoutUpdate["Layout Update"]
    end
    
    TensorAlias --> CopyAnalysis
    CopyAnalysis --> ConflictDetection
    ConflictDetection --> SwizzleGeneration
    SwizzleGeneration --> ConflictTesting
    ConflictTesting --> LayoutUpdate
```

**Bank Conflict Resolution Pipeline**

Sources: [python/hidet/transforms/cute/cuda/cost_model.py:1-913](), [python/hidet/transforms/cute/cuda/resolve_bank_conflict.py:1-392]()

## Development Infrastructure

### Operation Registry System

The operation lowering infrastructure uses a registry pattern to map high-level operations to implementation emitters:

**Registry Components:**
- `OpEmitter` - Base class for operation implementations
- `register_impl` - Decorator for registering emitter classes
- `Buffer` - Abstraction for memory management during lowering
- `TmaTensor` - Specialized tensor representation for TMA operations

```mermaid
graph TB
    subgraph "Registry System"
        OpEmitter["OpEmitter"]
        RegisterImpl["@register_impl"]
        Registry["_registered_implementations"]
    end
    
    subgraph "Buffer Management"
        Buffer["Buffer"]
        TmaTensor["TmaTensor"]
        SharedMem["Shared Memory Utils"]
    end
    
    subgraph "Operation Emitters"
        CopyEmitter["CopyEmitter"]
        MmaEmitter["MmaEmitter"]
        PartitionEmitter["PartitionEmitter"]
        ArithmeticEmitter["ArithmeticEmitter"]
    end
    
    RegisterImpl --> Registry
    OpEmitter --> Buffer
    Buffer --> TmaTensor
    OpEmitter --> CopyEmitter
    OpEmitter --> MmaEmitter
    OpEmitter --> PartitionEmitter
    OpEmitter --> ArithmeticEmitter
    Registry --> CopyEmitter
    Registry --> MmaEmitter
    Registry --> PartitionEmitter
    Registry --> ArithmeticEmitter
```

**Operation Registry Architecture**

**Buffer Abstraction:**

The `Buffer` class provides a unified interface for memory management during operation lowering:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `buffer` | `Var` | Variable representing the memory buffer |
| `offset` | `Expr` | Offset within the buffer |
| `dtype` | `DataType` | Element data type |
| `layout` | `TensorLayout` | Memory layout specification |
| `scope` | `DeclareScope` | Memory scope (register/shared/global) |

Sources: [python/hidet/transforms/cute/cuda/lower_ops/registry.py:1-217](), [python/hidet/transforms/cute/cuda/lower_ops/__init__.py:1-26]()

### Memory Analysis Infrastructure

**Shared Memory Allocation:**

The shared memory allocation system implements the Gergov algorithm for optimal memory layout:

```mermaid
graph TB
    subgraph "Analysis Phase"
        LivenessAnalysis["Liveness Analysis"]
        TensorAlias["Tensor Alias Analysis"]
        SizeCalculation["Size Calculation"]
    end
    
    subgraph "Allocation Algorithm"
        IntervalSet["Interval Set J"]
        AuxiliarySet["Auxiliary Set H"]
        Allocation["Buffer Allocation"]
    end
    
    subgraph "Conflict Resolution"
        InterferenceGraph["Interference Graph"]
        GraphColoring["Graph Coloring"]
        OffsetUpdate["Offset Update"]
    end
    
    LivenessAnalysis --> IntervalSet
    TensorAlias --> IntervalSet
    SizeCalculation --> IntervalSet
    IntervalSet --> AuxiliarySet
    AuxiliarySet --> Allocation
    Allocation --> InterferenceGraph
    InterferenceGraph --> GraphColoring
    GraphColoring --> OffsetUpdate
```

**Shared Memory Allocation Algorithm**

The system tracks tensor lifetimes and applies the Gergov algorithm to minimize memory usage while avoiding conflicts.

Sources: [python/hidet/transforms/cute/cuda/shared_memory_allocation.py:1-487](), [python/hidet/transforms/cute/cuda/lower_cute_dialect.py:1-473]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-docs/action.yaml](.github/actions/build-docs/action.yaml)
- [.github/actions/build-wheel/action.yaml](.github/actions/build-wheel/action.yaml)
- [.github/actions/run-tests/action.yaml](.github/actions/run-tests/action.yaml)
- [.github/base-image/Dockerfile](.github/base-image/Dockerfile)
- [.github/requirements-ci.txt](.github/requirements-ci.txt)
- [.github/scripts/build_wheel.sh](.github/scripts/build_wheel.sh)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.gitignore](.gitignore)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting-started/build-from-source.rst](docs/source/getting-started/build-from-source.rst)
- [include/hidet/runtime/cuda/context.h](include/hidet/runtime/cuda/context.h)
- [include/hidet/runtime/torch/stream.h](include/hidet/runtime/torch/stream.h)
- [pyproject.toml](pyproject.toml)
- [python/hidet/version.py](python/hidet/version.py)
- [scripts/wheel/build_wheel.sh](scripts/wheel/build_wheel.sh)
- [scripts/wheel/build_wheel_manylinux_2_28_x86_64.sh](scripts/wheel/build_wheel_manylinux_2_28_x86_64.sh)
- [setup.py](setup.py)

</details>



The build system manages Hidet's compilation, packaging, and distribution processes. It handles both Python package building and C++ component compilation, with automated CI/CD pipelines for testing, wheel generation, and PyPI publishing.

For information about compilation pipeline and code generation, see [Compilation Pipeline](#4). For documentation build processes, see [CI/CD Pipeline](#7.3).

## Build System Architecture

The build system consists of several interconnected components that handle different aspects of packaging and distribution:

```mermaid
graph TB
    subgraph "Build Configuration"
        PT["pyproject.toml<br/>Project Metadata"]
        SP["setup.py<br/>CustomBuildCommand"]
        CM["CMake<br/>C++ Components"]
    end
    
    subgraph "Wheel Generation"
        WB["build_wheel.sh<br/>Main Build Script"]
        DK["Docker Build<br/>manylinux_2_28_x86_64"]
        ML["ManyLinux Compatibility<br/>Platform-specific Wheels"]
    end
    
    subgraph "C++ Component Build"
        SRC["include/<br/>C++ Headers"]
        LIB["libhidet_runtime.so<br/>libhidet.so"]
        CPY["File Copy Operations<br/>Headers & Libraries"]
    end
    
    subgraph "CI/CD Integration"
        GHA["GitHub Actions<br/>build-wheel"]
        TEST["Release Tests<br/>Multi-GPU Validation"]
        PUB["PyPI Publishing<br/>Automated Release"]
    end
    
    PT --> SP
    SP --> CM
    SP --> CPY
    CM --> LIB
    SRC --> CPY
    
    WB --> DK
    DK --> ML
    SP --> WB
    
    GHA --> WB
    TEST --> PUB
    ML --> PUB
    
    style PT fill:#f9f9f9
    style SP fill:#f9f9f9
    style WB fill:#f0f8ff
    style GHA fill:#fff5ee
```

**Build System Workflow**

Sources: [setup.py:1-68](), [pyproject.toml:1-100](), [scripts/wheel/build_wheel.sh:1-29](), [.github/actions/build-wheel/action.yaml:1-14]()

## Core Build Configuration

### Project Configuration

The primary build configuration is defined in `pyproject.toml`, which specifies the modern Python packaging standards:

| Configuration Section | Purpose | Key Settings |
|----------------------|---------|--------------|
| `[build-system]` | Build requirements | setuptools, cmake, setuptools-scm |
| `[project]` | Project metadata | name, version, dependencies |
| `[project.dependencies]` | Runtime dependencies | numpy, torch, cuda-python, etc. |
| `[project.optional-dependencies]` | Development tools | pytest, black, pylint, onnx |
| `[project.entry-points]` | Integration points | torch_dynamo_backends |

The build system requires CMake for C++ component compilation and uses setuptools-scm for version management from git tags.

Sources: [pyproject.toml:1-100]()

### Custom Build Process

The build process is customized through the `CustomBuildCommand` class in `setup.py`:

```mermaid
flowchart TD
    START["CustomBuildCommand.run()"]
    MKDIR["Create build/ directory"]
    CMAKE["Run cmake .. in build/"]
    MAKE["Run make -j8"]
    COPYLIB["Copy .so files to<br/>python/hidet/lib/"]
    COPYHEAD["Copy headers to<br/>python/hidet/include/"]
    SUPER["Call super().run()"]
    
    START --> MKDIR
    MKDIR --> CMAKE
    CMAKE --> MAKE
    MAKE --> COPYLIB
    COPYLIB --> COPYHEAD
    COPYHEAD --> SUPER
    
    subgraph "File Operations"
        LIBFILES["libhidet_runtime.so<br/>libhidet.so"]
        HEADERS["include/**/*.h"]
    end
    
    COPYLIB --> LIBFILES
    COPYHEAD --> HEADERS
```

**Custom Build Command Flow**

The build command performs these key operations:
1. Compiles C++ components using CMake and make
2. Copies shared libraries (`libhidet_runtime.so`, `libhidet.so`) to the Python package
3. Recursively copies all header files from `include/` to `python/hidet/include/`
4. Continues with standard Python package building

Sources: [setup.py:8-64]()

## Wheel Building Process

### Local Wheel Building

The primary wheel building script provides a straightforward build process:

```mermaid
graph LR
    SCRIPT["build_wheel.sh"]
    CLEAN["Clean build cache<br/>rm -rf build/"]
    MKDIR["Create built_wheel/<br/>directory"]
    WHEEL["pip3 wheel --no-deps<br/>ROOT_DIR"]
    OUTPUT["Wheel file in<br/>built_wheel/"]
    
    SCRIPT --> CLEAN
    CLEAN --> MKDIR
    MKDIR --> WHEEL
    WHEEL --> OUTPUT
    
    subgraph "Build Artifacts"
        BUILD["build/<br/>(removed)"]
        WHEEL_DIR["built_wheel/<br/>*.whl"]
    end
    
    CLEAN --> BUILD
    OUTPUT --> WHEEL_DIR
```

**Local Wheel Building Process**

Sources: [scripts/wheel/build_wheel.sh:1-29]()

### ManyLinux Wheel Building

For distribution compatibility, the build system uses Docker containers with manylinux specifications:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `manylinux_2_28_x86_64` | Linux compatibility standard | Docker-based build environment |
| `nvidia/cuda:12.6.2-devel` | CUDA development environment | Base image for GPU support |
| `build_wheel_manylinux_2_28_x86_64.sh` | Docker orchestration | Container build and execution |

The Docker-based build ensures wheel compatibility across different Linux distributions while maintaining CUDA toolkit integration.

Sources: [scripts/wheel/build_wheel_manylinux_2_28_x86_64.sh:1-17](), [.github/base-image/Dockerfile:1-50]()

## Dependency Management

### Core Dependencies

The build system manages several categories of dependencies:

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        NP["numpy>=1.23<br/>DLPack support"]
        TH["torch>=2.3.0<br/>PyTorch integration"]
        CU["cuda-python>=11.6.1<br/>CUDA runtime API"]
        HP["hip-python-fork<br/>HIP runtime API"]
        UTIL["psutil, tabulate, tqdm<br/>System utilities"]
    end
    
    subgraph "Build Dependencies"
        ST["setuptools<br/>Package building"]
        CM["cmake<br/>C++ compilation"]
        SC["setuptools-scm<br/>Version management"]
    end
    
    subgraph "Development Dependencies"
        TEST["pytest==7.2<br/>Testing framework"]
        LINT["black==25.1.0<br/>pylint==2.13.9<br/>Code formatting"]
        ONNX["onnx, onnxruntime-gpu<br/>ONNX frontend testing"]
        ML["torch, torchvision<br/>transformers, diffusers<br/>Model zoo support"]
    end
    
    subgraph "Documentation Dependencies"
        SPH["sphinx<br/>Documentation generator"]
        THEME["sphinx-book-theme<br/>Documentation theme"]
        EXT["sphinx-gallery<br/>Example generation"]
    end
    
    style NP fill:#f9f9f9
    style ST fill:#f0f8ff
    style TEST fill:#fff5ee
    style SPH fill:#f5f5f5
```

**Dependency Categories and Integration**

Sources: [pyproject.toml:32-78](), [docs/source/conf.py:53-68]()

### Version Management

The build system uses `setuptools-scm` for automatic version determination from git tags. The version is dynamically retrieved through `importlib.metadata`:

- Git tags determine release versions
- Development builds use git commit information
- Version information is available via `hidet.__version__`

Sources: [python/hidet/version.py:12-14](), [pyproject.toml:99-100]()

## CI/CD Integration

### Automated Wheel Building

The CI/CD system integrates wheel building with comprehensive testing:

```mermaid
flowchart TD
    REL["GitHub Release<br/>Published"]
    BUILD["build-wheel Job<br/>Ubuntu Latest"]
    TEST["list-test-dirs Job<br/>Generate Test Matrix"]
    RUN["run-tests Job<br/>Multi-GPU Testing"]
    DOCS["build-docs Job<br/>Documentation Build"]
    PUB["publish Job<br/>PyPI Release"]
    
    REL --> BUILD
    REL --> TEST
    BUILD --> RUN
    TEST --> RUN
    BUILD --> DOCS
    RUN --> PUB
    DOCS --> PUB
    
    subgraph "Build Process"
        DOCK["Docker Build<br/>manylinux_2_28_x86_64"]
        WHEEL["Wheel Artifact<br/>Upload/Download"]
        VALID["Wheel Validation<br/>Installation Test"]
    end
    
    subgraph "Test Infrastructure"
        GPU["arc-l4 Runners<br/>GPU Testing"]
        MATRIX["Test Matrix<br/>Path-based Testing"]
        PYTEST["pytest Execution<br/>Validation"]
    end
    
    BUILD --> DOCK
    DOCK --> WHEEL
    WHEEL --> VALID
    
    RUN --> GPU
    TEST --> MATRIX
    GPU --> PYTEST
```

**CI/CD Release Pipeline**

### Release Process

The automated release process follows this sequence:

1. **Wheel Building**: Creates platform-compatible wheels using Docker
2. **Testing**: Runs comprehensive test suite on multiple GPU configurations
3. **Documentation**: Builds and deploys updated documentation
4. **Publishing**: Uploads validated wheels to PyPI

The process includes safety measures like heartbeat monitoring, cache cleanup, and artifact retention policies.

Sources: [.github/workflows/release.yaml:1-131](), [.github/actions/build-wheel/action.yaml:1-14](), [.github/actions/run-tests/action.yaml:1-24]()

## Development Setup

### Local Development Build

For development setup, the build system supports editable installs:

```bash
pip install -e .
```

This command:
- Executes the `CustomBuildCommand` to build C++ components
- Installs the package in development mode
- Allows immediate reflection of source code changes

### Build Artifacts

The build process generates several artifacts:

| Artifact Type | Location | Purpose |
|---------------|----------|---------|
| Shared Libraries | `python/hidet/lib/` | Runtime C++ components |
| Header Files | `python/hidet/include/` | Development headers |
| Wheel Files | `scripts/wheel/built_wheel/` | Distribution packages |
| Build Cache | `build/` | CMake build artifacts |

These artifacts are excluded from version control via `.gitignore` entries.

Sources: [setup.py:20-22](), [setup.py:35-60](), [.gitignore:223-225]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/utils/__init__.py](python/hidet/utils/__init__.py)
- [python/hidet/utils/benchmark/__init__.py](python/hidet/utils/benchmark/__init__.py)
- [python/hidet/utils/benchmark/bench.py](python/hidet/utils/benchmark/bench.py)
- [python/hidet/utils/benchmark/gpu_freq.py](python/hidet/utils/benchmark/gpu_freq.py)
- [python/hidet/utils/benchmark/utils.py](python/hidet/utils/benchmark/utils.py)
- [python/hidet/utils/gc.py](python/hidet/utils/gc.py)
- [python/hidet/utils/py.py](python/hidet/utils/py.py)
- [tests/utils/benchmark/example.py](tests/utils/benchmark/example.py)

</details>



This document covers the utility functions, helper classes, and developer tools that support Hidet's core functionality. These utilities provide essential services for development, debugging, benchmarking, and system management across the Hidet codebase.

For information about IR analysis tools and simplification utilities, see [IR Tools and Analysis](#8.3). For build system utilities, see [Build System](#8.1).

## Overview

The `hidet.utils` module provides a comprehensive set of utilities organized into several categories:

```mermaid
graph TB
    subgraph "Utils Module Structure"
        UM["hidet.utils"]
        PY["py.py<br/>General Python Utilities"]
        BM["benchmark/<br/>Benchmarking Framework"]
        CC["cache_utils<br/>Cache Management"]
        NET["net_utils<br/>Network Downloads"]
        GC["gc.py<br/>Garbage Collection"]
        STRUCT["structure<br/>Data Structures"]
        FILES["files<br/>File Operations"]
    end
    
    subgraph "Benchmark Subsystem"
        BENCH["bench.py<br/>Bench Class"]
        UTILS["utils.py<br/>GPU Timing Utils"]
        FREQ["gpu_freq.py<br/>Frequency Control"]
    end
    
    subgraph "Core Utilities"
        TIMER["Timer<br/>Context Manager"]
        COLORS["COLORS<br/>Terminal Colors"]
        PROF["HidetProfiler<br/>Performance Profiling"]
        TABLE["TableBuilder<br/>Report Generation"]
    end
    
    UM --> PY
    UM --> BM
    UM --> CC
    UM --> NET
    UM --> GC
    UM --> STRUCT
    UM --> FILES
    
    BM --> BENCH
    BM --> UTILS
    BM --> FREQ
    
    PY --> TIMER
    PY --> COLORS
    PY --> PROF
    PY --> TABLE
```

Sources: [python/hidet/utils/__init__.py:12-28]()

## General Python Utilities

The `py.py` module provides foundational utilities used throughout the Hidet codebase:

### Mathematical and Computational Helpers

| Function | Purpose | Usage |
|----------|---------|--------|
| `prod(seq)` | Calculate product of sequence | Array size calculations |
| `gcd(a, b)` | Greatest common divisor | Memory alignment |
| `lcm(a, b)` | Least common multiple | Block size optimization |
| `cdiv(n, d)` | Ceiling division | Grid size calculations |
| `factorize(n)` | Find all factors | Tile size enumeration |

### Sequence and Collection Utilities

The module provides several utilities for working with sequences:

- `unique(seq)` - Remove duplicates while preserving order
- `strict_zip(a, b)` - Zip with length validation
- `same_list(lhs, rhs)` - Deep comparison for lists
- `index_of(value, lst)` - Find index by identity comparison

Sources: [python/hidet/utils/py.py:24-286]()

### Terminal Output and Colors

```mermaid
graph LR
    subgraph "Color System"
        COLORS["COLORS<br/>Class"]
        FUNCS["Color Functions"]
        NOCOLOR["nocolor()<br/>Strip Colors"]
    end
    
    subgraph "Color Functions"
        GREEN["green()"]
        RED["red()"]
        BLUE["blue()"]
        CYAN["cyan()"]
        BOLD["bold()"]
        YELLOW["yellow()"]
    end
    
    COLORS --> FUNCS
    FUNCS --> GREEN
    FUNCS --> RED
    FUNCS --> BLUE
    FUNCS --> CYAN
    FUNCS --> BOLD
    FUNCS --> YELLOW
    
    NOCOLOR --> COLORS
```

The color system provides consistent terminal output formatting with ANSI escape codes:

```python
# Usage examples from the codebase:
green("Success message")
red("Error message")  
cyan("Information")
bold("Emphasis")
```

Sources: [python/hidet/utils/py.py:70-163]()

### Timer and Profiling

The `Timer` class provides context manager-based timing:

```mermaid
graph TD
    subgraph "Timer Implementation"
        TIMER["Timer<br/>Context Manager"]
        ENTER["__enter__()<br/>Record Start Time"]
        EXIT["__exit__()<br/>Calculate Duration"]
        FORMAT["time2str()<br/>Human Readable"]
    end
    
    subgraph "HidetProfiler"
        PROF["HidetProfiler<br/>cProfile Wrapper"]
        ENABLE["__enter__()<br/>Enable Profiling"]
        DISABLE["__exit__()<br/>Generate Report"]
        RESULT["result()<br/>Get Statistics"]
    end
    
    TIMER --> ENTER
    TIMER --> EXIT
    EXIT --> FORMAT
    
    PROF --> ENABLE
    PROF --> DISABLE
    DISABLE --> RESULT
```

The `HidetProfiler` class wraps Python's `cProfile` for performance analysis:

```python
with HidetProfiler() as profiler:
    # Code to profile
    pass
# Profiling results automatically displayed
```

Sources: [python/hidet/utils/py.py:171-306]()

### Table Building and Reporting

The `TableBuilder` class provides structured table generation:

```mermaid
graph LR
    subgraph "TableBuilder System"
        TB["TableBuilder<br/>Main Class"]
        RC["TableRowContext<br/>Row Builder"]
        TAB["tabulate<br/>Formatting"]
    end
    
    subgraph "Usage Pattern"
        CREATE["Create Builder"]
        ADDROW["Add Rows"]
        FORMAT["Format Output"]
    end
    
    TB --> RC
    TB --> TAB
    CREATE --> ADDROW
    ADDROW --> FORMAT
```

Usage example:
```python
with TableBuilder(headers=['Name', 'Value']) as tb:
    with tb.new_row() as row:
        row += ['param1', 42]
    tb += ['param2', 84]
print(tb)  # Formatted table output
```

Sources: [python/hidet/utils/py.py:308-357]()

## Benchmarking Framework

The benchmarking system provides comprehensive performance measurement capabilities:

```mermaid
graph TB
    subgraph "Benchmarking Architecture"
        BENCH["Bench<br/>Main Interface"]
        DOBENCH["do_bench()<br/>Function Benchmarking"]
        INTERNAL["_benchmark_func_internal()<br/>Core Implementation"]
        UTILS["GPU Timing Utils"]
    end
    
    subgraph "GPU Utilities"
        EVENT["create_event()<br/>CUDA/HIP Events"]
        SYNC["sync()<br/>Device Synchronization"]
        SLEEP["device_sleep()<br/>Controlled Delays"]
        EMPTY["empty_kernel()<br/>Overhead Measurement"]
    end
    
    subgraph "Frequency Management"
        FREQ["GPUSetFrequencyForBenchmarking<br/>Context Manager"]
        GETFREQ["get_freq_wo_throttling()<br/>Safe Frequency"]
        SETFREQ["set_application_freqs()<br/>Apply Settings"]
    end
    
    BENCH --> DOBENCH
    DOBENCH --> INTERNAL
    INTERNAL --> UTILS
    
    UTILS --> EVENT
    UTILS --> SYNC
    UTILS --> SLEEP
    UTILS --> EMPTY
    
    FREQ --> GETFREQ
    FREQ --> SETFREQ
```

### Core Benchmarking Classes

The `Bench` class provides a high-level interface for comparative benchmarking:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `bench(fn, name)` | Add function to benchmark | Function factory, optional name |
| `measure_flops(byte_fn)` | Enable FLOPS measurement | Byte calculation function |
| `run()` | Execute benchmarks | Returns `BenchData` |

The `BenchData` class encapsulates results:
- `show_plot()` - Generate matplotlib visualization
- `to_dataframe()` - Convert to pandas DataFrame  
- `print_data()` - Display tabular results

Sources: [python/hidet/utils/benchmark/bench.py:332-384]()

### GPU Timing Utilities

The benchmarking system includes sophisticated GPU timing utilities:

```mermaid
graph TD
    subgraph "Timing Infrastructure"
        ACCURACY["get_event_time_accuracy_ms()<br/>1e-3 ms resolution"]
        DURATION["get_cuda_event_duration()<br/>Event Overhead"]
        CPUTIME["get_empty_kernel_cpu_time_ns()<br/>CPU Overhead"]
    end
    
    subgraph "Benchmarking Process"
        FIND["find_number_and_delay_4_benchmark()<br/>Optimize Parameters"]
        BENCH["_benchmark_func_internal()<br/>Execute Measurements"]
        STATS["Statistical Analysis<br/>Median, Percentiles"]
    end
    
    ACCURACY --> FIND
    DURATION --> FIND
    CPUTIME --> FIND
    FIND --> BENCH
    BENCH --> STATS
```

The system automatically optimizes benchmarking parameters:
- `number` - Iterations per measurement group
- `delay` - Initial delay to avoid CPU overhead measurement
- Accounts for CUDA event overhead and timer resolution

Sources: [python/hidet/utils/benchmark/utils.py:146-189]()

### GPU Frequency Management

The `GPUSetFrequencyForBenchmarking` class ensures consistent benchmarking conditions:

```python
with GPUSetFrequencyForBenchmarking():
    # Benchmarking code runs at stable frequency
    results = benchmark_func(my_function)
```

Key features:
- Automatically selects 85% of maximum frequency to avoid throttling
- Caches frequency settings per GPU
- Restores original frequencies on exit
- Handles cases where frequency control is unavailable

Sources: [python/hidet/utils/benchmark/gpu_freq.py:25-86]()

## Cache and Resource Management

### Cache Utilities

The cache system provides persistent storage for compiled operators and graphs:

| Function | Purpose | Usage |
|----------|---------|--------|
| `cache_dir()` | Get cache directory path | Access cache location |
| `cache_file()` | Get specific cache file | Individual cache entries |
| `clear_op_cache()` | Clear operator cache | Development/debugging |
| `clear_cache_dir()` | Clear entire cache | Clean slate rebuilds |

### Garbage Collection Management

The `gc_disabled` context manager prevents garbage collection during performance-critical operations:

```python
from hidet.utils import gc_disabled

with gc_disabled():
    # Performance-critical code
    # GC won't interrupt execution
    pass
```

This is particularly important during benchmarking to ensure consistent timing measurements.

Sources: [python/hidet/utils/gc.py:16-28]()

## Memory and Object Inspection

### Live Object Inspection

The `inspect_live_hidet_objects()` function provides runtime diagnostics:

```mermaid
graph LR
    subgraph "Object Inspection"
        INSPECT["inspect_live_hidet_objects()"]
        GC["gc.get_objects()"]
        FILTER["Filter Hidet Objects"]
        REPORT["Tabulated Report"]
    end
    
    subgraph "Monitored Classes"
        GRAPH["FlowGraph"]
        TENSOR["Tensor"]
        COMPILED["CompiledTask/Graph"]
        IR["IR Objects"]
    end
    
    INSPECT --> GC
    GC --> FILTER
    FILTER --> REPORT
    
    FILTER --> GRAPH
    FILTER --> TENSOR
    FILTER --> COMPILED
    FILTER --> IR
```

The function tracks instances of key Hidet classes:
- `FlowGraph`, `Tensor`, `Operator`
- `CompiledApp`, `CompiledGraph`, `CompiledTask`
- `IRModule`, `Function`, `Stmt`, `Expr`

Sources: [python/hidet/utils/py.py:524-567]()

### Error Tolerance and Testing

The module provides utilities for numerical testing:

- `error_tolerance(a, b)` - Calculate minimal tolerance for `np.allclose`
- `assert_close(actual, expected)` - Tensor comparison with automatic conversion
- Supports Hidet tensors, NumPy arrays, and PyTorch tensors

Sources: [python/hidet/utils/py.py:460-522]()

## Usage Examples

### Benchmarking Example

```python
from hidet.utils.benchmark import Bench
from dataclasses import dataclass

@dataclass
class Config:
    dtype: torch.dtype = torch.float32

def torch_matmul(config: Config, size: int):
    a = torch.randn((size, size), device='cuda', dtype=config.dtype)
    b = torch.randn((size, size), device='cuda', dtype=config.dtype)
    return lambda: torch.matmul(a, b)

# Create benchmark
bench = Bench(x_name='Matrix Size', x_vals=[128, 256, 512], config=Config())
bench.bench(torch_matmul, name='PyTorch')
bench.measure_flops(lambda config, size: size**3 * 2)  # FLOPS calculation

# Run and display results
data = bench.run()
data.show_plot()
data.print_data()
```

### Development Utilities

```python
from hidet.utils import Timer, HidetProfiler, TableBuilder

# Timing operations
with Timer("Operation took"):
    expensive_operation()

# Profiling code
with HidetProfiler():
    code_to_profile()

# Building reports
with TableBuilder(headers=['Operation', 'Time']) as tb:
    tb += ['op1', 1.23]
    tb += ['op2', 2.45]
print(tb)
```

Sources: [tests/utils/benchmark/example.py](), [python/hidet/utils/py.py:171-357]()

---

# Page: IR Tools and Analysis

# IR Tools and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/ops/einops.py](python/hidet/graph/ops/einops.py)
- [python/hidet/ir/compute/primitives.py](python/hidet/ir/compute/primitives.py)
- [python/hidet/ir/cute/ops/__init__.py](python/hidet/ir/cute/ops/__init__.py)
- [python/hidet/ir/cute/ops/algorithm.py](python/hidet/ir/cute/ops/algorithm.py)
- [python/hidet/ir/cute/ops/misc.py](python/hidet/ir/cute/ops/misc.py)
- [python/hidet/ir/cute/ops/tensor.py](python/hidet/ir/cute/ops/tensor.py)
- [python/hidet/ir/functors/cute_functor.py](python/hidet/ir/functors/cute_functor.py)
- [python/hidet/ir/functors/layout_functor.py](python/hidet/ir/functors/layout_functor.py)
- [python/hidet/ir/tools/printer.py](python/hidet/ir/tools/printer.py)
- [python/hidet/ir/tools/simplifier.py](python/hidet/ir/tools/simplifier.py)
- [python/hidet/kernels/__init__.py](python/hidet/kernels/__init__.py)
- [python/hidet/transforms/cute/cuda/cost_model.py](python/hidet/transforms/cute/cuda/cost_model.py)
- [python/hidet/transforms/cute/cuda/lower_cute_dialect.py](python/hidet/transforms/cute/cuda/lower_cute_dialect.py)
- [python/hidet/transforms/cute/cuda/lower_ops/__init__.py](python/hidet/transforms/cute/cuda/lower_ops/__init__.py)
- [python/hidet/transforms/cute/cuda/lower_ops/copy.py](python/hidet/transforms/cute/cuda/lower_ops/copy.py)
- [python/hidet/transforms/cute/cuda/lower_ops/misc.py](python/hidet/transforms/cute/cuda/lower_ops/misc.py)
- [python/hidet/transforms/cute/cuda/lower_ops/partition.py](python/hidet/transforms/cute/cuda/lower_ops/partition.py)
- [python/hidet/transforms/cute/cuda/lower_ops/registry.py](python/hidet/transforms/cute/cuda/lower_ops/registry.py)
- [python/hidet/transforms/cute/cuda/resolve_bank_conflict.py](python/hidet/transforms/cute/cuda/resolve_bank_conflict.py)
- [python/hidet/transforms/cute/cuda/shared_memory_allocation.py](python/hidet/transforms/cute/cuda/shared_memory_allocation.py)
- [python/hidet/transforms/rule_based_simplifier.py](python/hidet/transforms/rule_based_simplifier.py)
- [tests/frontends/torch/test_einops_rearrange.py](tests/frontends/torch/test_einops_rearrange.py)
- [tests/unit_tests/test_dynamic_shape.py](tests/unit_tests/test_dynamic_shape.py)

</details>



This document covers the IR tools and analysis infrastructure in Hidet, including IR printing, simplification, type inference, and program analysis utilities. These tools support IR debugging, optimization, and transformation during compilation.

For information about the broader compilation pipeline, see [Compilation Pipeline](#4). For IR transformation passes, see [Pass System](#4.2).

## IR Printing System

The IR printing system converts Hidet IR nodes into human-readable text representation for debugging and visualization purposes.

### IRPrinter Architecture

The core printing functionality is implemented by the `IRPrinter` class, which uses the visitor pattern to traverse IR nodes and generate formatted output:

```mermaid
graph TD
    IRPrinter["IRPrinter"]
    IRFunctor["IRFunctor"]
    Doc["Doc"]
    Namer["Namer"]
    
    IRPrinter --> IRFunctor
    IRPrinter --> Doc
    IRPrinter --> Namer
    
    IRPrinter --> visit_Function["visit_Function()"]
    IRPrinter --> visit_Expr["visit_Expr()"]
    IRPrinter --> visit_Stmt["visit_Stmt()"]
    IRPrinter --> visit_Type["visit_Type()"]
    
    visit_Function --> func_printing["Function Printing"]
    visit_Expr --> expr_printing["Expression Printing"]
    visit_Stmt --> stmt_printing["Statement Printing"]
    visit_Type --> type_printing["Type Printing"]
```

Sources: [python/hidet/ir/tools/printer.py:92-99]()

### Core Components

The `IRPrinter` maintains several key components:

- **Namer**: Generates unique names for variables and manages naming scopes
- **Doc System**: Builds formatted text with proper indentation and layout
- **Attribute Management**: Handles complex attributes through abbreviations
- **Scope Tracking**: Manages variable scoping during traversal

```mermaid
graph LR
    Node["IR Node"] --> IRPrinter
    IRPrinter --> Doc["Formatted Doc"]
    Doc --> astext["astext()"]
    astext --> output["String Output"]
    
    IRPrinter --> Namer
    IRPrinter --> attributes["Attribute Map"]
    IRPrinter --> scoped_vars["Scoped Variables"]
```

Sources: [python/hidet/ir/tools/printer.py:93-101]()

### Supported IR Constructs

The printer supports comprehensive IR node types:

| Category | Node Types | Visit Methods |
|----------|------------|---------------|
| **Expressions** | `Add`, `Sub`, `Multiply`, `Call`, `Var`, `Constant` | `visit_Add()`, `visit_Sub()`, etc. |
| **Statements** | `ForStmt`, `IfStmt`, `AssignStmt`, `DeclareStmt` | `visit_ForStmt()`, `visit_IfStmt()`, etc. |
| **Types** | `DataType`, `TensorType`, `PointerType` | `visit_DataType()`, `visit_TensorType()`, etc. |
| **CuTe Dialect** | `Tensor`, `Copy`, `Mma`, `TiledTensorLayout` | `visit_Tensor()`, `visit_Copy()`, etc. |

Sources: [python/hidet/ir/tools/printer.py:207-825]()

### Usage Interface

The main entry point for IR printing:

```python
def astext(obj: Node) -> str:
    if isinstance(obj, Node):
        printer = IRPrinter()
        return str(printer.astext(obj))
```

Sources: [python/hidet/ir/tools/printer.py:819-825]()

## IR Simplification Tools

Hidet provides two main approaches to IR simplification: basic algebraic simplification and advanced rule-based simplification.

### Basic Simplifier

The `Simplifier` class performs fundamental algebraic optimizations:

```mermaid
graph TD
    Simplifier["Simplifier"] 
    StmtRewriter["StmtRewriter"]
    ExprRewriter["ExprRewriter"]
    LayoutRewriter["LayoutRewriter"]
    
    Simplifier --> StmtRewriter
    Simplifier --> ExprRewriter  
    Simplifier --> LayoutRewriter
    
    Simplifier --> visit_Binary["visit_Binary()"]
    Simplifier --> visit_Cast["visit_Cast()"]
    Simplifier --> visit_IfStmt["visit_IfStmt()"]
    
    visit_Binary --> algebraic["Algebraic Rules"]
    algebraic --> add_zero["a + 0 → a"]
    algebraic --> mul_one["a * 1 → a"]
    algebraic --> mul_zero["a * 0 → 0"]
```

Sources: [python/hidet/ir/tools/simplifier.py:26-36]()

### Rule-Based Simplifier

The `RuleBasedSimplifier` implements sophisticated pattern matching and transformation rules:

```mermaid
graph TD
    RuleBasedSimplifier["RuleBasedSimplifier"]
    IRRewriter["IRRewriter"]
    BoundAnalyzer["BoundAnalyzer"]
    ConstExprSimplifier["ConstExprSimplifier"]
    
    RuleBasedSimplifier --> IRRewriter
    RuleBasedSimplifier --> BoundAnalyzer
    RuleBasedSimplifier --> ConstExprSimplifier
    
    RuleBasedSimplifier --> patterns["Pattern Rules"]
    RuleBasedSimplifier --> bound_patterns["Bound-Aware Rules"]
    
    patterns --> algebraic_patterns["Algebraic Patterns"]
    patterns --> comparison_patterns["Comparison Patterns"]
    patterns --> logical_patterns["Logic Patterns"]
    
    bound_patterns --> range_analysis["Range Analysis"]
    bound_patterns --> value_propagation["Value Propagation"]
```

Sources: [python/hidet/transforms/rule_based_simplifier.py:96-103]()

### Simplification Patterns

The rule-based simplifier includes extensive pattern libraries:

| Pattern Category | Examples | Purpose |
|------------------|----------|---------|
| **Arithmetic** | `(c1 + e1) + e2 → (e1 + e2) + c1` | Constant folding |
| **Division** | `(e1 * c1) // c1 → e1` | Division simplification |
| **Comparison** | `e1 + c1 < c2 → e1 < c2 - c1` | Inequality normalization |
| **Logic** | `LogicalAnd(ec1, true) → ec1` | Boolean simplification |

Sources: [python/hidet/transforms/rule_based_simplifier.py:111-158]()

### Bound-Aware Analysis

The simplifier incorporates bound analysis for advanced optimizations:

```mermaid
graph LR
    Expression["Expression"] --> BoundAnalyzer
    BoundAnalyzer --> BoundInfo["BoundInfo"]
    BoundInfo --> candidate_set["Candidate Set"]
    candidate_set --> enumeration["Pattern Enumeration"]
    enumeration --> verification["Rule Verification"]
    verification --> optimized["Optimized Expression"]
```

Sources: [python/hidet/transforms/rule_based_simplifier.py:200-231]()

## Analysis Infrastructure

Hidet provides specialized analysis tools for different aspects of IR processing.

### Type Inference System

Type inference propagates type information through IR expressions:

```mermaid
graph TD
    TypeInfer["TypeInfer"] --> visit_node["visit(node)"]
    visit_node --> infer_type["infer_type()"]
    infer_type --> type_cache["Type Cache"]
    
    infer_type --> expr_types["Expression Types"]
    infer_type --> stmt_types["Statement Types"]
    infer_type --> layout_types["Layout Types"]
    
    expr_types --> tensor_type["TensorType"]
    expr_types --> pointer_type["PointerType"]
    expr_types --> data_type["DataType"]
```

Sources: [python/hidet/ir/tools/infer_type.py]() (referenced but not provided)

### Tensor Alias Analysis

For CuTe dialect operations, specialized alias analysis tracks tensor relationships:

```mermaid
graph TD
    TensorAliasAnalysis["TensorAliasAnalysis"] --> tensor_map["Tensor Mapping"]
    tensor_map --> alias_chains["Alias Chains"]
    alias_chains --> conflict_detection["Conflict Detection"]
    
    TensorAliasAnalysis --> visit_Tensor["visit_Tensor()"]
    TensorAliasAnalysis --> visit_Partition["visit_Partition()"]
    TensorAliasAnalysis --> visit_SubTensor["visit_SubTensor()"]
    
    visit_Tensor --> tensor_info["TensorInfo"]
    visit_Partition --> partition_info["Partition Info"]
    visit_SubTensor --> subtensor_info["SubTensor Info"]
```

Sources: [python/hidet/transforms/cute/analysis.py]() (referenced in other files)

### Bank Conflict Analysis

The bank conflict resolver analyzes shared memory access patterns:

```mermaid
graph TD
    ResolveBankConflict["ResolveBankConflict"] --> collect_ops["Collect Copy Ops"]
    collect_ops --> analyze_patterns["Analyze Access Patterns"]
    analyze_patterns --> detect_conflicts["Detect Bank Conflicts"]
    detect_conflicts --> swizzle_generation["Generate Swizzle Options"]
    swizzle_generation --> conflict_resolution["Resolve Conflicts"]
    
    analyze_patterns --> phase_layout["Phase Layout"]
    phase_layout --> bank_mapping["Bank Mapping"]
    bank_mapping --> conflict_ways["Conflict Ways"]
```

Sources: [python/hidet/transforms/cute/cuda/resolve_bank_conflict.py:37-79]()

## Pattern Matching Framework

Hidet includes a sophisticated pattern matching system for IR transformations.

### PlaceholderExpr System

Pattern matching uses placeholder expressions to define rewrite rules:

```mermaid
graph TD
    PlaceholderExpr["PlaceholderExpr"] --> required_type["Required Type"]
    PlaceholderExpr --> require_const["Require Const"]
    PlaceholderExpr --> require_non_const["Require Non-Const"]
    
    match_function["match()"] --> pattern["Pattern"]
    match_function --> target["Target Expression"]
    match_function --> mapping["Variable Mapping"]
    
    mapping --> rewrite_function["rewrite()"]
    rewrite_function --> transformed["Transformed Expression"]
```

Sources: [python/hidet/ir/dialects/pattern.py]() (referenced but not provided)

### Rewrite Rules Implementation

Pattern-based rewriting enables systematic IR transformations:

```python
# Example pattern rule structure
patterns = [
    # Arithmetic normalization
    ((c1 + e1) + e2, (e1 + e2) + c1),
    # Division optimization  
    ((e1 * c1) // c1, e1),
    # Conditional simplification
    (IfThenElse(true, ec1, ec2), ec1),
]
```

Sources: [python/hidet/transforms/rule_based_simplifier.py:111-158]()

## Compute Primitives Analysis

The IR tools support analysis of compute primitives used in task definitions.

### Compute Node Analysis

Compute nodes represent different computation patterns:

```mermaid
graph TD
    ComputeNode["ComputeNode"] --> ScalarNode["ScalarNode"]
    ComputeNode --> TensorNode["TensorNode"]
    
    ScalarNode --> ScalarInput["ScalarInput"]
    ScalarNode --> ReduceCompute["ReduceCompute"]
    ScalarNode --> ArgReduceCompute["ArgReduceCompute"]
    
    TensorNode --> TensorInput["TensorInput"]
    TensorNode --> GridCompute["GridCompute"]
    
    GridCompute --> shape["Shape Analysis"]
    GridCompute --> axes["Axes Analysis"]
    GridCompute --> value["Value Expression"]
```

Sources: [python/hidet/ir/compute/primitives.py:21-124]()

### Reduction Analysis

Special analysis for reduction operations:

| Reduction Type | Analysis | Purpose |
|----------------|----------|---------|
| **ReduceCompute** | Shape, axes, operation type | Standard reductions |
| **ArgReduceCompute** | Extent, axis, comparison | Argmin/argmax operations |
| **Grid-level** | Multi-dimensional iteration | Tensor computations |

Sources: [python/hidet/ir/compute/primitives.py:84-112]()

## Cost Model Integration

Advanced analysis includes performance cost modeling for optimization decisions.

### Latency Modeling

The cost model analyzes instruction-level performance:

```mermaid
graph TD
    LatencyModel["LatencyModel"] --> operation_analysis["Operation Analysis"]
    operation_analysis --> instruction_mapping["Instruction Mapping"]
    instruction_mapping --> cycle_calculation["Cycle Calculation"]
    
    cycle_calculation --> independent_cpi["Independent CPI"]
    cycle_calculation --> dependent_cpi["Dependent CPI"]
    cycle_calculation --> overlap_analysis["Overlap Analysis"]
    
    overlap_analysis --> pipeline_model["Pipeline Model"]
    pipeline_model --> performance_estimate["Performance Estimate"]
```

Sources: [python/hidet/transforms/cute/cuda/cost_model.py:456-495]()

The IR tools and analysis infrastructure provides comprehensive support for IR manipulation, optimization, and performance analysis throughout the Hidet compilation pipeline.
<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page CUDA Graph Capture and Memory Pools · fetched 2026-11-19 -->

# CUDA Graph Capture and Memory Pools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/core/Generator.cpp](aten/src/ATen/core/Generator.cpp)
- [aten/src/ATen/core/Generator.h](aten/src/ATen/core/Generator.h)
- [aten/src/ATen/core/function_schema.h](aten/src/ATen/core/function_schema.h)
- [aten/src/ATen/core/jit_type.h](aten/src/ATen/core/jit_type.h)
- [aten/src/ATen/cuda/CUDAGeneratorImpl.cpp](aten/src/ATen/cuda/CUDAGeneratorImpl.cpp)
- [aten/src/ATen/cuda/CUDAGeneratorImpl.h](aten/src/ATen/cuda/CUDAGeneratorImpl.h)
- [aten/src/ATen/cuda/CUDAGraph.cpp](aten/src/ATen/cuda/CUDAGraph.cpp)
- [aten/src/ATen/cuda/CUDAGraph.h](aten/src/ATen/cuda/CUDAGraph.h)
- [aten/src/ATen/native/quantized/cpu/conv_serialization.h](aten/src/ATen/native/quantized/cpu/conv_serialization.h)
- [c10/core/DeviceType.cpp](c10/core/DeviceType.cpp)
- [c10/core/GeneratorImpl.cpp](c10/core/GeneratorImpl.cpp)
- [c10/core/GeneratorImpl.h](c10/core/GeneratorImpl.h)
- [docs/source/backends.md](docs/source/backends.md)
- [docs/source/cuda.md](docs/source/cuda.md)
- [docs/source/notes/cuda.md](docs/source/notes/cuda.md)
- [docs/source/notes/numerical_accuracy.md](docs/source/notes/numerical_accuracy.md)
- [test/test_cuda_graph_debug.py](test/test_cuda_graph_debug.py)
- [test/test_cuda_graph_utils.py](test/test_cuda_graph_utils.py)
- [test/test_cuda_multigpu.py](test/test_cuda_multigpu.py)
- [torch/_higher_order_ops/cudagraph_conditional_nodes.py](torch/_higher_order_ops/cudagraph_conditional_nodes.py)
- [torch/backends/cuda/__init__.py](torch/backends/cuda/__init__.py)
- [torch/csrc/Exceptions.cpp](torch/csrc/Exceptions.cpp)
- [torch/csrc/cuda/Graph.cpp](torch/csrc/cuda/Graph.cpp)
- [torch/csrc/export/upgrader.cpp](torch/csrc/export/upgrader.cpp)
- [torch/csrc/jit/mobile/type_parser.cpp](torch/csrc/jit/mobile/type_parser.cpp)
- [torch/csrc/jit/mobile/type_parser.h](torch/csrc/jit/mobile/type_parser.h)
- [torch/csrc/jit/passes/freeze_module.cpp](torch/csrc/jit/passes/freeze_module.cpp)
- [torch/csrc/jit/passes/frozen_conv_folding.cpp](torch/csrc/jit/passes/frozen_conv_folding.cpp)
- [torch/csrc/jit/passes/frozen_linear_folding.cpp](torch/csrc/jit/passes/frozen_linear_folding.cpp)
- [torch/csrc/lazy/core/shape.cpp](torch/csrc/lazy/core/shape.cpp)
- [torch/cuda/_graph_annotations.py](torch/cuda/_graph_annotations.py)
- [torch/cuda/_graph_node_callbacks.py](torch/cuda/_graph_node_callbacks.py)
- [torch/cuda/_utils.py](torch/cuda/_utils.py)
- [torch/cuda/gds.py](torch/cuda/gds.py)
- [torch/cuda/graph_annotations.py](torch/cuda/graph_annotations.py)
- [torch/cuda/graphs.py](torch/cuda/graphs.py)
- [torch/cuda/green_contexts.py](torch/cuda/green_contexts.py)
- [torch/utils/_cuda_debug.py](torch/utils/_cuda_debug.py)

</details>



## Purpose and Scope

This page documents PyTorch's CUDA graph capture subsystem, detailing its capture lifecycle, C++ and Python bindings, private memory pool isolation (`MemPool` and `CUDACachingAllocator`), input liveness debugging (`check_input_liveness`), stream/event semantics, and kernel annotation/profiling integration (`torch.cuda._graph_annotations`).

---

## 1. Overview

CUDA graphs enable efficient replay of a sequence of CUDA operations by capturing their kernel launches and synchronization events into a reusable graph structure (`cudaGraph_t`), drastically reducing launch overhead within iterative workloads.

Replaying graphs correctly requires **address stability**: the memory addresses of all GPU tensors used during capture must remain unchanged during replay, even as memory is allocated and freed outside the graph. To achieve this, PyTorch uses **private memory pools** dedicated to each CUDA graph capture session.

Key components of PyTorch's CUDA graph capture and memory pool subsystem include:
- **Capture Lifecycle**: Managed via Python (`torch.cuda.CUDAGraph`, `torch.cuda.graph`) and implemented in C++ (`at::cuda::CUDAGraph`) [torch/cuda/graphs.py:45](), [aten/src/ATen/cuda/CUDAGraph.cpp:72-182]().
- **Private Memory Pools**: Isolated via `at::cuda::MemPool` and `c10::cuda::CUDACachingAllocator` to prevent address reuse conflicts [aten/src/ATen/cuda/CUDAGraph.cpp:161-173]().
- **Kernel Annotations & Profiling**: Annotating graph nodes using `mark_kernels` and retrieving `toolsId` via `cudaGraphNodeGetToolsId` for trace export [torch/cuda/_graph_annotations.py:1-42](), [torch/cuda/_graph_node_callbacks.py:1-22]().
- **Input Liveness Tracking**: Detecting dead tensors or unsafe modifications during replay via `check_input_liveness` [test/test_cuda_graph_debug.py:24-30]().

Sources: [torch/cuda/graphs.py:87-104](), [torch/cuda/_graph_annotations.py:1-42](), [aten/src/ATen/cuda/CUDAGraph.cpp:72-182](), [test/test_cuda_graph_debug.py:24-30]()

---

## 2. CUDA Graph Capture Lifecycle and Private Pools

### Capture Lifecycle

PyTorch exposes CUDA graph captures through the Python API (`torch.cuda.CUDAGraph` and `torch.cuda.graph`), which delegates to underlying C++ methods in `at::cuda::CUDAGraph` [torch/cuda/graphs.py:45](), [aten/src/ATen/cuda/CUDAGraph.h:49-125]().

Title: "CUDA Graph Capture and Resource Flow"
```mermaid
graph TD
    subgraph "Python Interface Space"
        PyAPI["torch.cuda.CUDAGraph\ntorch/cuda/graphs.py:45"]
        PyCtx["torch.cuda.graph\ntorch/cuda/graphs.py:46"]
    end

    subgraph "C++ Core Entity Space"
        CUDAGraphCpp["at::cuda::CUDAGraph\naten/src/ATen/cuda/CUDAGraph.h:49"]
        CaptureBegin["CUDAGraph::capture_begin\naten/src/ATen/cuda/CUDAGraph.cpp:129"]
        CaptureEnd["CUDAGraph::capture_end\naten/src/ATen/cuda/CUDAGraph.cpp:72"]
        Replay["CUDAGraph::replay\naten/src/ATen/cuda/CUDAGraph.h:91"]
    end

    subgraph "Memory and Stream Backend Space"
        MemPool["at::cuda::MemPool\naten/src/ATen/cuda/MemPool.h"]
        CachingAlloc["c10::cuda::CUDACachingAllocator\nc10/cuda/CUDACachingAllocator.h"]
        CaptureStream["at::cuda::CUDAStream\nc10/cuda/CUDAStream.h"]
    end
    
    PyAPI -- "Instantiates" --> CUDAGraphCpp
    PyCtx -- "Invokes capture_begin()" --> CaptureBegin
    CaptureBegin -- "Acquires Pool Id" --> MemPool
    CaptureBegin -- "Routes Allocations via beginAllocateToPool" --> CachingAlloc
    CachingAlloc -- "Allocates in" --> MemPool
    CaptureBegin -- "Binds Stream" --> CaptureStream
    CaptureEnd -- "Finalizes cudaStreamEndCapture" --> CUDAGraphCpp
    Replay -- "Invokes cudaGraphLaunch" --> CUDAGraphCpp
```
Sources: [torch/cuda/graphs.py:45](), [aten/src/ATen/cuda/CUDAGraph.h:49](), [aten/src/ATen/cuda/CUDAGraph.cpp:129]()

- Capture must begin on a non-default stream (`capture_stream_`) to avoid implicit serialization issues [aten/src/ATen/cuda/CUDAGraph.cpp:138-141]().
- `CUDAGraph::capture_begin` requests a private memory pool or joins an existing shared pool handle [aten/src/ATen/cuda/CUDAGraph.cpp:161-173]().
- Allocations during capture are routed to this pool via `beginAllocateToPool`, baking static memory offsets into the captured `cudaGraph_t` [aten/src/ATen/cuda/CUDAGraph.cpp:173-175]().

Sources: [torch/cuda/graphs.py:85-182](), [aten/src/ATen/cuda/CUDAGraph.cpp:72-182](), [aten/src/ATen/cuda/CUDAGraph.h:49-125]()

### Private Pools and Address Stability

CUDA graphs record absolute memory pointers. During replay, these addresses must remain valid.

- **Private Pools**: Isolated from the default caching allocator pool to prevent accidental memory reuse across unrelated tensor operations [aten/src/ATen/cuda/CUDAGraph.cpp:161-173]().
- **Pool Retention**: `CUDAGraph::retain_pool` and `record_retained_pool` manage reference counts on memory pools to guarantee segment persistence [aten/src/ATen/cuda/CUDAGraph.cpp:83-110]().
- **Cleanup**: `CUDAGraph::reset` releases allocated pools and ensures reference counts return to zero to avoid caching allocator leaks [aten/src/ATen/cuda/CUDAGraph.h:92](), [aten/src/ATen/cuda/CUDAGraph.cpp:137-147]().

Sources: [aten/src/ATen/cuda/CUDAGraph.cpp:70-170](), [aten/src/ATen/cuda/CUDAGraph.h:110-162]()

---

## 3. Stream and Event Semantics in CUDA Graphs and Dynamo

CUDA graph capture and execution require strict synchronization semantics.

- **Stream Capturing**: `is_current_stream_capturing` checks whether graph capture is active on the current CUDA stream [torch/cuda/graphs.py:87-92]().
- **Stream/Event Operations**: Operations involving events and streams interact with Dynamo to track dependencies correctly, ensuring operations inside captured regions maintain proper stream-ordered sequencing.

Sources: [torch/cuda/graphs.py:87-104](), [aten/src/ATen/cuda/CUDAGraph.cpp:17-43]()

---

## 4. Graph Annotation, Debugging, and Profiling Integration

### Graph Kernel Annotations

PyTorch provides tools to annotate captured CUDA graph nodes with user metadata for profiling trace analysis [torch/cuda/_graph_annotations.py:1-42]().

Title: "Kernel Annotation Discovery and ToolsId Mapping"
```mermaid
graph LR
    subgraph "Capture Scope"
        MarkKernels["mark_kernels\ntorch/cuda/_graph_annotations.py"]
        Frontier["Snapshot Frontier\n_ExistingDirectDependents"]
        Node["cudaGraphNode_t\n_graph_node_callbacks.py"]
    end

    subgraph "Driver and CUPTI Entities"
        ToolsId["cudaGraphNodeGetToolsId\nruntime.cudaGraphNodeGetToolsId"]
        CUPTI["Cuspy / CUPTI Subscription\ntorch.profiler._cuspy.core"]
    end

    subgraph "Registry and Remap"
        ActiveScopes["_active_scopes\ntorch/cuda/_graph_annotations.py"]
        Remap["remap_to_exec_graph"]
    end

    MarkKernels -- "Scopes execution" --> ActiveScopes
    ActiveScopes -- "Publishes ambient state" --> CUPTI
    CUPTI -- "Fires on GRAPHNODE_CREATED" --> Node
    Node -- "Queries" --> ToolsId
    ToolsId -- "Returns node id" --> Remap
```
Sources: [torch/cuda/_graph_annotations.py:1-42](), [torch/cuda/_graph_node_callbacks.py:44-50]()

- **Mechanism**: `mark_kernels` records the capture frontier on entry and walks dependent edges or listens via CUPTI callbacks (`_on_graph_node_created`) to locate newly created nodes [torch/cuda/_graph_annotations.py:3-8](), [torch/cuda/_graph_node_callbacks.py:44-50]().
- **ToolsId**: Each kernel, memcpy, or memset node is queried via `cudaGraphNodeGetToolsId` to retrieve a unique identifier matching profiler trace events [torch/cuda/_graph_annotations.py:6-8](), [torch/cuda/_graph_node_callbacks.py:80]().

Sources: [torch/cuda/_graph_annotations.py:1-42](), [torch/cuda/_graph_node_callbacks.py:44-101](), [test/test_cuda_graph_utils.py:154-175]()

### Input Liveness Tracking and Debugging

When `check_input_liveness=True` is passed to `torch.cuda.graph`, PyTorch tracks external tensor inputs to verify they remain alive and un-resized during replay [test/test_cuda_graph_debug.py:24-30]().

- **Tracker**: `_CUDAGraphInputLivenessTracker` monitors external tensor storage buffers [test/test_cuda_graph_debug.py:131]().
- **Validation**: Replaying a graph whose input tensors have been garbage collected, re-allocated, or resized triggers a `RuntimeError` ("dead tensor" or "resize detected") [test/test_cuda_graph_debug.py:40-46](), [test/test_cuda_graph_debug.py:193-196]().

Sources: [test/test_cuda_graph_debug.py:24-196]()

---

## 5. Summary of Key Functions and Classes

| Symbol / Function Name | File and Lines | Role / Description |
| :--- | :--- | :--- |
| `CUDAGraph` | [aten/src/ATen/cuda/CUDAGraph.h:49-51]() | C++ class managing the lifecycle of a `cudaGraph_t`. |
| `capture_begin` | [aten/src/ATen/cuda/CUDAGraph.cpp:129-176]() | Initiates stream capture and allocates a private memory pool. |
| `graph_pool_handle` | [torch/cuda/graphs.py:96-104]() | Returns an opaque token representing a graph memory pool ID. |
| `mark_kernels` | [torch/cuda/_graph_annotations.py:28-35]() | Context manager to annotate kernels during graph capture. |
| `_on_graph_node_created` | [torch/cuda/_graph_node_callbacks.py:44-50]() | CUPTI callback handler attributing graph nodes as they are created. |

Sources: [aten/src/ATen/cuda/CUDAGraph.cpp:129-176](), [torch/cuda/graphs.py:96-104](), [torch/cuda/_graph_annotations.py:28-35](), [torch/cuda/_graph_node_callbacks.py:44-50]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page CUDA Graph Trees and Compiled Runtime Output · fetched 2026-11-17 -->

# CUDA Graph Trees and Compiled Runtime Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/cuda/CUDAContextLight.h](aten/src/ATen/cuda/CUDAContextLight.h)
- [aten/src/ATen/cuda/CublasHandlePool.cpp](aten/src/ATen/cuda/CublasHandlePool.cpp)
- [aten/src/ATen/detail/MTIAHooksInterface.h](aten/src/ATen/detail/MTIAHooksInterface.h)
- [aten/src/ATen/test/cuda_cublas_handle_pool_test.cpp](aten/src/ATen/test/cuda_cublas_handle_pool_test.cpp)
- [docs/source/mtia.mtia_graph.md](docs/source/mtia.mtia_graph.md)
- [docs/source/notes/hip.rst](docs/source/notes/hip.rst)
- [test/cpp_extensions/mtia_extension.cpp](test/cpp_extensions/mtia_extension.cpp)
- [test/distributed/fsdp/test_fsdp_memory.py](test/distributed/fsdp/test_fsdp_memory.py)
- [test/dynamo/test_cudagraphs.py](test/dynamo/test_cudagraphs.py)
- [test/dynamo/test_streams.py](test/dynamo/test_streams.py)
- [test/inductor/test_benchmark_fusion.py](test/inductor/test_benchmark_fusion.py)
- [test/inductor/test_control_deps.py](test/inductor/test_control_deps.py)
- [test/inductor/test_control_flow.py](test/inductor/test_control_flow.py)
- [test/inductor/test_cudagraph_trees.py](test/inductor/test_cudagraph_trees.py)
- [test/inductor/test_custom_op_autotune.py](test/inductor/test_custom_op_autotune.py)
- [test/inductor/test_custom_op_out_lowering.py](test/inductor/test_custom_op_out_lowering.py)
- [test/inductor/test_fp8.py](test/inductor/test_fp8.py)
- [test/inductor/test_kernel_benchmark.py](test/inductor/test_kernel_benchmark.py)
- [test/inductor/test_memory.py](test/inductor/test_memory.py)
- [test/inductor/test_pattern_matcher.py](test/inductor/test_pattern_matcher.py)
- [test/inductor/test_torchbind.py](test/inductor/test_torchbind.py)
- [test/inductor/test_user_streams.py](test/inductor/test_user_streams.py)
- [test/inductor/test_utils.py](test/inductor/test_utils.py)
- [test/test_cpp_extensions_mtia_backend.py](test/test_cpp_extensions_mtia_backend.py)
- [test/test_nestedtensor.py](test/test_nestedtensor.py)
- [test/test_triton_utils.py](test/test_triton_utils.py)
- [torch/_dynamo/code_context.py](torch/_dynamo/code_context.py)
- [torch/_dynamo/convert_frame.py](torch/_dynamo/convert_frame.py)
- [torch/_dynamo/device_interface.py](torch/_dynamo/device_interface.py)
- [torch/_dynamo/graph_bytecode_inputs.py](torch/_dynamo/graph_bytecode_inputs.py)
- [torch/_dynamo/output_graph.py](torch/_dynamo/output_graph.py)
- [torch/_dynamo/replay_record.py](torch/_dynamo/replay_record.py)
- [torch/_dynamo/variables/ctx_manager.py](torch/_dynamo/variables/ctx_manager.py)
- [torch/_dynamo/variables/streams.py](torch/_dynamo/variables/streams.py)
- [torch/_functorch/_aot_autograd/graph_capture.py](torch/_functorch/_aot_autograd/graph_capture.py)
- [torch/_functorch/_aot_autograd/streams.py](torch/_functorch/_aot_autograd/streams.py)
- [torch/_inductor/compile_fx.py](torch/_inductor/compile_fx.py)
- [torch/_inductor/cudagraph_trees.py](torch/_inductor/cudagraph_trees.py)
- [torch/_inductor/cudagraph_utils.py](torch/_inductor/cudagraph_utils.py)
- [torch/_inductor/fx_passes/control_dependencies.py](torch/_inductor/fx_passes/control_dependencies.py)
- [torch/_inductor/fx_passes/freezing_patterns.py](torch/_inductor/fx_passes/freezing_patterns.py)
- [torch/_inductor/fx_passes/post_grad.py](torch/_inductor/fx_passes/post_grad.py)
- [torch/_inductor/fx_utils.py](torch/_inductor/fx_utils.py)
- [torch/_inductor/output_code.py](torch/_inductor/output_code.py)
- [torch/_inductor/utils.py](torch/_inductor/utils.py)
- [torch/csrc/mtia/Module.cpp](torch/csrc/mtia/Module.cpp)
- [torch/cuda/__init__.py](torch/cuda/__init__.py)
- [torch/mtia/__init__.py](torch/mtia/__init__.py)
- [torch/mtia/mtia_graph.py](torch/mtia/mtia_graph.py)
- [torch/testing/_internal/inductor_utils.py](torch/testing/_internal/inductor_utils.py)
- [torch/testing/_internal/logging_utils.py](torch/testing/_internal/logging_utils.py)
- [torch/utils/_triton.py](torch/utils/_triton.py)

</details>



## Purpose and Scope
This page details TorchInductor's compiled runtime architecture, focusing on compilation orchestration via `compile_fx`, the `OutputCode` abstraction hierarchy, advanced memory pool reuse across graph replays through CUDA Graph Trees (`torch/_inductor/cudagraph_trees.py`), and the handling of user-annotated streams, events, and control dependencies.

---

## 1. Inductor Compilation Orchestration and OutputCode

TorchInductor transforms FX graphs into optimized runtimes by lowering graph nodes into Inductor IR, optimizing dependencies, scheduling operations, autotuning kernels, and generating Python wrapper code [torch/_inductor/output_code.py:1-21](). 

The central orchestration entry point is `compile_fx_inner` in `torch/_inductor/compile_fx.py`, which coordinates graph partitioning (`min_cut_rematerialization_partition`), pre-grad/post-grad passes, and wrapper codegen. The output of compilation is encapsulated by the `OutputCode` abstract base class [torch/_inductor/output_code.py:102-132]().

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        A["compile_fx_inner"] --> B["GraphLowering"]
        B --> C["CodegenWrapper"]
        C --> D["OutputCode"]
    end
    subgraph "Output Code Implementations"
        D --> E["CompiledFxGraph"]
        D --> F["CompiledAOTI"]
        D --> G["CompiledFxGraphConstantsWithGm"]
    end
    subgraph "Runtime Support"
        E --> H["CompiledFnRunner"]
        H --> I["CudagraphCachedInfo"]
    end
```
*Diagram 1: Inductor Compilation Orchestration bridging system concepts to code entities (`compile_fx_inner`, `OutputCode`, `CompiledFxGraph`, `CompiledFnRunner`)*

### Key Classes and Interfaces
- `OutputCode`: Abstract base class defining the uniform compiled callable interface `__call__`, serialization hooks (`prepare_for_serialization`), and post-compile initialization [torch/_inductor/output_code.py:102-132]().
- `CompiledFxGraph`: Standard Python wrapper runner that coordinates input alignment, device guards, constant handling, and kernel execution [torch/_inductor/output_code.py:83-83]().
- `CompiledFnRunner`: Protocol representing multi-partition execution graphs where individual partitions can be wrapped or replayed independently [torch/_inductor/output_code.py:85-95]().

Sources: `torch/_inductor/compile_fx.py` [torch/_inductor/compile_fx.py:1-21](), `torch/_inductor/output_code.py` [torch/_inductor/output_code.py:80-132]()

---

## 2. CUDA Graph Trees Runtime

Standard CUDA graph capture requires linear sequences and strict replay orders sharing a static memory pool. Inductor's **CUDA Graph Trees** (`torch/_inductor/cudagraph_trees.py`) lift these restrictions, supporting arbitrary tree structures of CUDA graph operations and dynamic transitions between recording and replaying [torch/_inductor/cudagraph_trees.py:1-35]().

```mermaid
graph TD
    subgraph "Execution Flow"
        A["InputTensors"] --> B["tree_cudagraphify_impl"]
        B --> C{"GraphExistsInTree?"}
        C -- "Yes" --> D["ReplayCudaGraph"]
        C -- "No" --> E["clear_cublas_manager"]
        E --> F["RecordNewChildGraph"]
        F --> G["ExecutionStateIntegration"]
        G --> D
    end
```
*Diagram 2: CUDA Graph Trees Replay and Record Control Flow mapping to codebase symbols (`tree_cudagraphify_impl`, `clear_cublas_manager`, `ExecutionState`)*

### Implementation Mechanisms
- `tree_cudagraphify_impl`: Core function responsible for wrapping execution callables into CUDA Graph Tree nodes [torch/_inductor/cudagraph_trees.py:27-27]().
- `ExecutionState`: Manages tree nodes, active memory pools, and state transitions during graph dispatch [torch/_inductor/cudagraph_trees.py:28-28]().
- `_set_cached_tensors_enabled`: Enables caching mechanisms for live tensors across tree boundaries [torch/_inductor/cudagraph_trees.py:118-126]().
- `clear_cublas_manager`: Context manager that clears cuBLAS/HIPBLAS persistent workspaces before warmup and graph recording to prevent stale allocation corruption [torch/_inductor/cudagraph_trees.py:180-188]().

Sources: `torch/_inductor/cudagraph_trees.py` [torch/_inductor/cudagraph_trees.py:1-194]()

---

## 3. Memory Pool Reuse Across Graph Replays

A primary optimization of CUDA Graph Trees is sharing a single underlying CUDA memory pool across multiple graphs and non-graph code segments. When transitioning from replay to record, CPU allocator book-keeping must be explicitly restored.

```mermaid
graph TD
    subgraph "Memory Lifecycle"
        A["GraphAExecution"] --> B["OutputsEvaluated"]
        B --> C{"AreOutputsLive?"}
        C -- "Yes" --> D["cudagraph_trees_clone_live_user_visible_outputs"]
        C -- "No" --> E["RecycleMemoryToPool"]
        D --> F["GraphBExecution"]
        E --> F
    end
```
*Diagram 3: Memory Pool Management and Live Output Protection*

### Safety and Lifetime Tracking
- `cudagraph_trees_clone_live_user_visible_outputs`: Clones user-visible outputs whose lifetime spans across subsequent graph replays, ensuring memory reuse does not clobber active tensors [torch/_inductor/compile_fx.py:68-73]().
- `BoxedDeviceIndex`: Tracks device placement and affinity for memory pool segment allocations [torch/_inductor/compile_fx.py:67-67]().

Sources: `torch/_inductor/compile_fx.py` [torch/_inductor/compile_fx.py:65-73](), `torch/_inductor/output_code.py` [torch/_inductor/output_code.py:37-47]()

---

## 4. User Streams, Events, and Control Dependencies

Inductor and AOT Autograd support user-annotated CUDA streams (`torch.Stream`) and synchronization primitives (`torch.Event`), allowing multi-stream concurrency and explicit fork/join semantics within compiled graphs [torch/_dynamo/variables/streams.py:1-55]().

```mermaid
graph TD
    subgraph "Stream Operations"
        A["fork_stream"] --> B["SetActiveStream"]
        C["record_event"] --> D["RecordEventOnStream"]
        E["wait_event"] --> F["WaitEventOnTargetStream"]
        G["sync_dealloc"] --> H["DelayedDeallocationAfterSync"]
    end
    subgraph "Control Dependencies"
        I["preserve_node_ordering"] --> J["control_depsWrapperNode"]
        J --> K["PreventInvalidOperatorFusion"]
    end
```
*Diagram 4: Stream Custom Operators and Control Dependency Graph Structure*

### Custom Stream Ops and Timeline Scheduling
- `fork_stream` / `join_stream`: Custom operators representing stream concurrency bifurcation and convergence [torch/_dynamo/variables/streams.py:94-127]().
- `record_event` / `wait_event`: Inter-stream synchronization operators [torch/_dynamo/variables/streams.py:129-164]().
- `sync_dealloc`: Defers tensor memory deallocation until an asynchronous event fires on a side stream [torch/_dynamo/variables/streams.py:224-233]().
- `populate_stream_timeline`: Estimates node runtimes along execution streams to optimize deallocation points without relying solely on eager `record_stream` [torch/_functorch/_aot_autograd/streams.py:140-160]().

### Control Dependencies
- Control dependency passes (`torch/_inductor/fx_passes/control_dependencies.py`) inject explicit ordering constraints via higher-order control dependency nodes (`torch.ops.higher_order.control_deps`), preventing illegal operation fusion and ensuring fallback implementations execute in correct program order [test/inductor/test_control_deps.py:23-48]().

Sources: `torch/_dynamo/variables/streams.py` [torch/_dynamo/variables/streams.py:1-233](), `torch/_functorch/_aot_autograd/streams.py` [torch/_functorch/_aot_autograd/streams.py:1-204](), `test/inductor/test_control_deps.py` [test/inductor/test_control_deps.py:1-183]()

---


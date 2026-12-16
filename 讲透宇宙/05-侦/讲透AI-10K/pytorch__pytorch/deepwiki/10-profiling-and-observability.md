<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 10 Profiling and Observability · fetched 2026-11-19 -->

# Profiling and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/cpp/profiler/test_global_state_manager.cpp](test/cpp/profiler/test_global_state_manager.cpp)
- [test/inductor/test_profiler_trace.py](test/inductor/test_profiler_trace.py)
- [test/profiler/test_profiler.py](test/profiler/test_profiler.py)
- [test/profiler/test_record_function.py](test/profiler/test_record_function.py)
- [test/profiler/test_xpu_scope_profiler.py](test/profiler/test_xpu_scope_profiler.py)
- [torch/_C/_autograd.pyi](torch/_C/_autograd.pyi)
- [torch/_C/_profiler.pyi](torch/_C/_profiler.pyi)
- [torch/_inductor/profiler.py](torch/_inductor/profiler.py)
- [torch/autograd/profiler.py](torch/autograd/profiler.py)
- [torch/autograd/profiler_util.py](torch/autograd/profiler_util.py)
- [torch/csrc/autograd/init.cpp](torch/csrc/autograd/init.cpp)
- [torch/csrc/autograd/profiler_kineto.cpp](torch/csrc/autograd/profiler_kineto.cpp)
- [torch/csrc/autograd/profiler_kineto.h](torch/csrc/autograd/profiler_kineto.h)
- [torch/csrc/autograd/profiler_legacy.cpp](torch/csrc/autograd/profiler_legacy.cpp)
- [torch/csrc/jit/runtime/interpreter/code_impl.h](torch/csrc/jit/runtime/interpreter/code_impl.h)
- [torch/csrc/jit/serialization/export_module.cpp](torch/csrc/jit/serialization/export_module.cpp)
- [torch/csrc/profiler/collection.cpp](torch/csrc/profiler/collection.cpp)
- [torch/csrc/profiler/collection.h](torch/csrc/profiler/collection.h)
- [torch/csrc/profiler/kineto_shim.cpp](torch/csrc/profiler/kineto_shim.cpp)
- [torch/csrc/profiler/kineto_shim.h](torch/csrc/profiler/kineto_shim.h)
- [torch/csrc/profiler/orchestration/observer.cpp](torch/csrc/profiler/orchestration/observer.cpp)
- [torch/csrc/profiler/orchestration/observer.h](torch/csrc/profiler/orchestration/observer.h)
- [torch/csrc/profiler/python/init.cpp](torch/csrc/profiler/python/init.cpp)
- [torch/csrc/profiler/standalone/itt_observer.cpp](torch/csrc/profiler/standalone/itt_observer.cpp)
- [torch/csrc/profiler/standalone/nvtx_observer.cpp](torch/csrc/profiler/standalone/nvtx_observer.cpp)
- [torch/profiler/_chrome_trace_export.py](torch/profiler/_chrome_trace_export.py)
- [torch/profiler/profiler.py](torch/profiler/profiler.py)

</details>



The PyTorch profiling and observability infrastructure provides a multi-layered suite of tools for performance analysis, resource monitoring, structured logging, configuration, and distributed system debugging. This subsystem bridges high-level Python execution with low-level hardware activities across CPUs, GPUs, and other accelerators.

### System Overview

The observability stack is centered around the **Kineto-based profiler**, which integrates with the PyTorch Autograd engine to correlate high-level operators with device-level kernels [torch/csrc/autograd/profiler_kineto.cpp:77-82](). This is complemented by specialized observers for execution traces, memory allocation snapshots, distributed communication debugging, structured logging via `torch._logging`, and configuration modules.

Title: Profiling and Observability Architecture
```mermaid
graph TD
    subgraph "Python_Frontend"
        [profile] -- "config" --> [autograd_profiler]
        [ExecutionTraceObserver] -- "collect" --> [Trace_JSON]
        [ConfigModule] -- "configure" --> [torch_utils_config_module]
    end

    subgraph "C++_Core"
        [autograd_profiler] -- "Dispatch" --> [profiler_kineto_cpp]
        [profiler_kineto_cpp] -- "Shim" --> [kineto_shim_cpp]
        [record_function] -- "Callbacks" --> [profiler_kineto_cpp]
        [CUDACachingAllocator] -- "Stats/Trace" --> [memory_snapshot_cpp]
    end

    subgraph "External_Backends"
        [kineto_shim_cpp] -- "Events" --> [libkineto]
        [libkineto] -- "CUPTI" --> [NVIDIA_GPU]
        [libkineto] -- "ITT" --> [Intel_XPU]
    end

    [profiler_kineto_cpp] -- "JSON" --> [Chrome_Trace]
    [memory_snapshot_cpp] -- "Pickle" --> [MemoryViz_js]
```
Sources: [torch/autograd/profiler.py:113-160](), [torch/csrc/autograd/profiler_kineto.cpp:109-136](), [torch/csrc/profiler/kineto_shim.h:1-40](), [torch/profiler/profiler.py:42-47]()

---

### Kineto Profiler and Autograd Profiler

The primary entry point for performance analysis is the `torch.profiler` API [torch/profiler/profiler.py:42-47](). It leverages the **Kineto** library to capture hardware-level events and the **Autograd Profiler** (`torch.autograd.profiler`) to track CPU-side operator execution, input shapes, dtypes, source code stack traces, and module hierarchies [torch/autograd/profiler.py:113-160]().

Specialized configurations such as `CuspyConfig` and `PerformanceMetricsConfig` enable fine-grained collection of CUDA synchronization events, performance counters, and graph dependencies [torch/profiler/profiler.py:139-198](). Execution trace observers hook into the runtime to record structured execution flows [torch/profiler/profiler.py:19-26]().

For details, see [Kineto Profiler and Autograd Profiler](#10.1).

Sources: [torch/autograd/profiler.py:113-132](), [torch/autograd/profiler_util.py:29-96](), [torch/csrc/autograd/profiler_kineto.cpp:103-178](), [torch/profiler/profiler.py:135-198]()

---

### Memory Visualization and Distributed Debugging

PyTorch provides deep visibility into memory usage through the `CUDACachingAllocator` and dedicated snapshot tools, tracking active allocation blocks, reserved segments, out-of-memory events, and user-created memory pools [torch/csrc/autograd/profiler_kineto.cpp:143-175](). These snapshots can be visualized using the MemoryViz frontend and timeline profiling classes [torch/profiler/_memory_profiler.py:29-30]().

For distributed workloads, debugging surfaces such as `DTensor` debug mode, communication debugging (`CommDebugMode`), and the distributed flight recorder capture collective communication primitives and tensor placements across ranks.

For details, see [Memory Visualization and Distributed Debugging](#10.2).

Sources: [torch/profiler/_memory_profiler.py:29-30](), [torch/csrc/autograd/profiler_kineto.cpp:143-175](), [torch/csrc/profiler/collection.cpp:37-71]()

---

### Structured Logging and Configuration System

The `torch._logging` subsystem provides artifact registration and log routing controlled via the `TORCH_LOGS` environment variable, producing `tlparse`-compatible structured trace outputs for compiler and runtime diagnostics. Alongside logging, the `torch.utils._config_module` system manages hierarchical feature flags and runtime configuration parameters across PyTorch components.

For details, see [Structured Logging and Configuration System](#10.3).

Sources: [torch/profiler/profiler.py:42-47]()

---

### Code Entity Mapping

Title: Profiling Code Entities and Relationships
```mermaid
classDiagram
    class profile {
        <<Python Context Manager>>
        +activities: List[ProfilerActivity]
        +record_shapes: bool
        +__enter__()
        +__exit__()
    }
    class EventList {
        <<Python List>>
        +table()
        +export_chrome_trace(path)
        +key_averages()
    }
    class KinetoThreadLocalState {
        <<C++ Class>>
        +reportMemoryUsage()
        +finalizeTrace()
        +reportOutOfMemory()
    }
    class CuspyConfig {
        <<Python Class>>
        +enable_cuda_sync_events: bool
        +enable_environment_counters: bool
    }
    class _ExperimentalConfig {
        <<C++ Struct>>
        +custom_profiler_config: str
        +trace_only: bool
    }

    profile --> EventList : produces
    profile --> KinetoThreadLocalState : drives via autograd
    profile --> CuspyConfig : configures
    profile --> _ExperimentalConfig : passes experimental options
    KinetoThreadLocalState --> _ExperimentalConfig : uses config
```
Sources: [torch/autograd/profiler_util.py:29-96](), [torch/autograd/profiler.py:113-190](), [torch/csrc/autograd/profiler_kineto.cpp:109-178](), [torch/profiler/profiler.py:139-163](), [torch/_C/_profiler.pyi:57-74]()

---


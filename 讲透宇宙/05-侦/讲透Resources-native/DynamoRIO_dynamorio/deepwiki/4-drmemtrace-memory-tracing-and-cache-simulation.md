<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 4 DrMemtrace: Memory Tracing and Cache Simulation · fetched 2026-11-16 -->

# DrMemtrace: Memory Tracing and Cache Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/CMakeLists.txt](clients/drcachesim/CMakeLists.txt)
- [clients/drcachesim/analysis_tool.h](clients/drcachesim/analysis_tool.h)
- [clients/drcachesim/analyzer.cpp](clients/drcachesim/analyzer.cpp)
- [clients/drcachesim/analyzer.h](clients/drcachesim/analyzer.h)
- [clients/drcachesim/analyzer_multi.cpp](clients/drcachesim/analyzer_multi.cpp)
- [clients/drcachesim/common/options.cpp](clients/drcachesim/common/options.cpp)
- [clients/drcachesim/common/options.h](clients/drcachesim/common/options.h)
- [clients/drcachesim/common/utils.h](clients/drcachesim/common/utils.h)
- [clients/drcachesim/docs/drcachesim.dox.in](clients/drcachesim/docs/drcachesim.dox.in)
- [clients/drcachesim/launcher.cpp](clients/drcachesim/launcher.cpp)
- [clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp](clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp)

</details>



DrMemtrace is a comprehensive memory tracing and analysis framework within DynamoRIO. It enables detailed collection of instruction and memory access traces from multi-threaded, multi-process applications and feeds them to extensible analysis tools. The system supports both online tracing (via IPC pipes) and offline tracing (storing to disk for post-mortem analysis).

## System Architecture

DrMemtrace is divided into two primary stages: trace generation (the tracer) and trace analysis (the analyzer). The tracer is a DynamoRIO client that instruments the application, while the analyzer is a standalone framework that drives various tools like cache simulators or reuse distance calculators.

```mermaid
graph TD
    subgraph "Tracer (DynamoRIO Client)"
        A["Application"] -- "Instrumentation" --> B["instru_t Hierarchy"]
        B -- "Trace Buffers" --> C["Buffer Management"]
    end

    subgraph "Communication Layer"
        C -- "Online (IPC)" --> D["ipc_reader_t"]
        C -- "Offline (Files)" --> E["Raw Trace Files"]
    end

    subgraph "Post-Processing (Offline only)"
        E --> F["raw2trace_t Engine"]
        F --> G["Processed Trace Files"]
    end

    subgraph "Analysis Framework"
        D --> H["scheduler_tmpl_t"]
        G --> H
        H -- "memref_t stream" --> I["analyzer_multi_t"]
        I -- "process_memref()" --> J["analysis_tool_tmpl_t"]
    end

    subgraph "Analysis Tools"
        J --> K["cache_simulator_t"]
        J --> L["tlb_simulator_t"]
        J --> M["reuse_distance_t"]
        J --> N["opcode_mix_t"]
    end
```

Sources: [clients/drcachesim/docs/drcachesim.dox.in:78-89](), [clients/drcachesim/analyzer_multi.h:45-55](), [clients/drcachesim/tracer/instru.h:37-55]()

## Trace Generation and Instrumentation

The tracer component (typically `drmemtrace.dll` or `.so`) uses DynamoRIO's instrumentation API to insert code into the application's basic blocks. It manages per-thread buffers to store memory references and instruction fetches.

*   **Online Mode**: Traces are streamed over a named pipe (configured via `op_ipc_name` [clients/drcachesim/common/options.cpp:62-71]()) to a simulator process.
*   **Offline Mode**: Traces are written to thread-specific files in a directory (configured via `op_outdir` [clients/drcachesim/common/options.cpp:72-77]()) for later analysis.
*   **Instrumentation**: The `instru_t` class hierarchy defines how memory references are recorded for different architectures and modes (e.g., online vs offline).

For details, see [Trace Generation and Instrumentation](#4.1).

Sources: [clients/drcachesim/tracer/tracer.cpp:34-38](), [clients/drcachesim/common/options.cpp:56-60](), [clients/drcachesim/tracer/instru.h:37-55]()

## Raw Trace Post-Processing

In offline mode, the tracer produces "raw" traces to minimize instrumentation overhead. These raw traces must be converted into a structured format before analysis.

*   **`raw2trace_t`**: The engine responsible for converting raw data into a sequence of `memref_t` or `trace_entry_t` records [clients/drcachesim/tracer/raw2trace.h:470-500]().
*   **Instruction Decoding**: The converter uses a decoder to fill in implicit information (like instruction encodings and sizes) that was not stored in the raw trace to save space.
*   **Module Mapping**: It maps instruction addresses back to their original modules using `module_mapper_t` and `modules.log`.

For details, see [Raw Trace Post-Processing](#4.2).

Sources: [clients/drcachesim/tracer/raw2trace.cpp:33-35](), [clients/drcachesim/analyzer_multi.cpp:41-42](), [clients/drcachesim/docs/drcachesim.dox.in:113-141]()

## Trace Scheduling System

The `scheduler_tmpl_t` is the core component that manages how trace data is presented to analysis tools. It handles the complexities of multi-threaded traces and multi-core simulation.

*   **Scheduling Strategies**: Supports replaying the trace as it was recorded or dynamically scheduling software threads onto a fixed number of simulated cores (`-cores` option [clients/drcachesim/common/options.h:107-107]()).
*   **Core-Sharded Mode**: Allows parallel analysis where each simulated core is processed by a separate worker thread.
*   **Work Stealing**: Implements mechanisms to balance the load across worker threads during analysis.

For details, see [Trace Scheduling System](#4.3).

Sources: [clients/drcachesim/scheduler.h:55-100](), [clients/drcachesim/analyzer.h:136-136](), [clients/drcachesim/common/options.cpp:120-128]()

## Analysis Tools and Framework

The `analyzer_multi_t` class acts as the top-level driver for analysis. It consumes the trace stream and dispatches records to one or more tools that implement the `analysis_tool_tmpl_t` interface.

### Analysis Tools Overview

| Tool Name | Class / Create Function | Purpose |
| :--- | :--- | :--- |
| `cache_simulator` | `cache_simulator_create()` | Models CPU cache hierarchy (L1, L2, LL) |
| `TLB_simulator` | `tlb_simulator_create()` | Models Translation Lookaside Buffers |
| `reuse_distance` | `drmemtrace_reuse_distance` | Measures temporal locality of memory accesses |
| `histogram` | `drmemtrace_histogram` | Provides frequency counts of memory addresses |
| `opcode_mix` | `drmemtrace_opcode_mix` | Breaks down the distribution of instruction opcodes |
| `view` | `drmemtrace_view` | Human-readable visualization of the trace |

Sources: [clients/drcachesim/analyzer_multi.cpp:56-69](), [clients/drcachesim/CMakeLists.txt:165-176](), [clients/drcachesim/common/options.h:39-55]()

### Framework Features
*   **Interval Analysis**: Supports taking snapshots of tool state at regular instruction or time intervals for time-series analysis [clients/drcachesim/analyzer.h:125-127]().
*   **Invariant Checker**: A specialized tool used to verify that traces do not violate architectural or framework-specific invariants [clients/drcachesim/analyzer_multi.cpp:135-182]().

For details, see [Analysis Tools and Framework](#4.4).

Sources: [clients/drcachesim/analysis_tool.h:111-155](), [clients/drcachesim/analyzer.cpp:33-50](), [clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp:33-43]()

---


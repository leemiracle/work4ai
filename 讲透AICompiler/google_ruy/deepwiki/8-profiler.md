<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 8 Profiler · fetched 2026-11-17 -->

# Profiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/BUILD](example/BUILD)
- [example/README.md](example/README.md)
- [example/example.cc](example/example.cc)
- [example/parametrized_example.cc](example/parametrized_example.cc)
- [ruy/block_map.cc](ruy/block_map.cc)
- [ruy/block_map.h](ruy/block_map.h)
- [ruy/cpuinfo.cc](ruy/cpuinfo.cc)
- [ruy/cpuinfo.h](ruy/cpuinfo.h)
- [ruy/have_built_path_for_avx.cc](ruy/have_built_path_for_avx.cc)
- [ruy/profiler/BUILD](ruy/profiler/BUILD)
- [ruy/profiler/README.md](ruy/profiler/README.md)
- [ruy/profiler/instrumentation.cc](ruy/profiler/instrumentation.cc)
- [ruy/profiler/instrumentation.h](ruy/profiler/instrumentation.h)
- [ruy/profiler/profiler.h](ruy/profiler/profiler.h)
- [ruy/profiler/treeview.cc](ruy/profiler/treeview.cc)
- [ruy/profiler/treeview.h](ruy/profiler/treeview.h)
- [ruy/ruy_test.bzl](ruy/ruy_test.bzl)
- [ruy/trace.h](ruy/trace.h)
- [ruy/tune.cc](ruy/tune.cc)
- [ruy/tune.h](ruy/tune.h)
- [ruy/tune_test.cc](ruy/tune_test.cc)

</details>



ruy includes a minimalistic, built-in sampling profiler designed to provide visibility into the library's internal execution flow with minimal overhead. It uses a "pseudo-stack" approach where code is manually instrumented with labels, which are then sampled by a dedicated background thread.

### System Overview

The profiler architecture consists of three main components:
1.  **Instrumentation**: Macros and RAII classes used to annotate the codebase.
2.  **Thread-Local Storage**: Each thread maintains a `ThreadStack` of active labels.
3.  **Sampling Engine**: A background thread that periodically inspects all registered `ThreadStack` instances and aggregates the data into a call-tree.

The following diagram illustrates the relationship between the instrumentation API and the underlying data structures:

#### Profiler Entity Mapping
```mermaid
graph TD
    subgraph "Instrumentation API"
        SL["profiler::ScopeLabel"]
        L["profiler::Label"]
    end

    subgraph "Code Entity Space"
        TS["detail::ThreadStack"]
        S["detail::Stack"]
        GL["detail::GlobalAllThreadStacks()"]
    end

    SL -- "pushes/pops" --> TS
    TS -- "contains" --> S
    S -- "holds array of" --> L
    GL -- "tracks all" --> TS
```
Sources: [ruy/profiler/instrumentation.h:36-187](), [ruy/profiler/instrumentation.h:85-91]()

### Enabling the Profiler

The profiler is disabled by default to ensure zero overhead in production builds. To enable it, the `RUY_PROFILER` macro must be defined during compilation. In Bazel, this is typically done via the `--define ruy_profiler=true` flag.

*   **Profiling Build**: When `RUY_PROFILER` is defined, `ScopeLabel` and `Label` are fully functional classes that perform mutex-guarded stack operations [ruy/profiler/instrumentation.h:31-188]().
*   **Non-Profiling Build**: When not defined, `ScopeLabel` becomes a no-op stub with an empty constructor and destructor, allowing the compiler to optimize away the instrumentation [ruy/profiler/instrumentation.h:191-201]().

Sources: [ruy/profiler/BUILD:12-35](), [ruy/profiler/instrumentation.h:19-31]()

### Key Components

#### Instrumentation API
The primary way to instrument code is through `ruy::profiler::ScopeLabel`. It uses RAII to push a `Label` onto the current thread's pseudo-stack upon construction and pop it upon destruction. Labels can include a format string and up to 4 integer arguments for dynamic context (e.g., matrix dimensions or block indices).

For details, see [Profiler Instrumentation API](#8.1).

#### Sampling and Serialization
The `Profiler` thread periodically iterates through all `ThreadStack` objects registered in `GlobalAllThreadStacks()`. To ensure thread safety without heavy contention, each `ThreadStack` is protected by its own `std::mutex`. The sampler uses `CopyToBuffer` to serialize the current state of a pseudo-stack into a sample buffer.

The following diagram shows the data flow from sampling to output:

#### Sampling Data Flow
```mermaid
sequenceDiagram
    participant PT as Profiler Thread
    participant TS as ThreadStack (Worker)
    participant TV as TreeView

    PT->>TS: Lock Mutex
    PT->>TS: detail::CopyToBuffer()
    TS-->>PT: Byte Buffer (Sample)
    PT->>TS: Unlock Mutex
    PT->>TV: detail::ReadFromBuffer()
    PT->>TV: Aggregate into Tree
```
Sources: [ruy/profiler/instrumentation.h:103-170](), [ruy/profiler/instrumentation.h:144-165]()

#### TreeView Output
Once samples are collected, they are processed into a `TreeView`. This format aggregates identical stacks and represents them as a weighted call-tree, providing a clear visualization of where time is spent in the library (e.g., in `GetBlockByIndex` or specific kernel paths).

For details, see [Profiler Sampling & TreeView Output](#8.2).

### Usage Example in Code

Ruy uses this profiler internally to track critical paths. For example, in the `BlockMap` logic:

```cpp
void GetBlockByIndex(const BlockMap& block_map, int index, SidePair<int>* block) {
  profiler::ScopeLabel label("GetBlockByIndex");
  // ... logic ...
}
```
Sources: [ruy/block_map.cc:93-95]()

---

## Sub-pages
- [Profiler Instrumentation API](#8.1) — Detailed mechanics of `ScopeLabel`, `Label` formatting, and the `ThreadStack` pseudo-stack.
- [Profiler Sampling & TreeView Output](#8.2) — Technical details on the background sampling thread, buffer serialization, and `TreeView` rendering.

---


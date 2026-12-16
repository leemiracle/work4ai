<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 6 Performance Instrumentation · fetched 2026-12-07 -->

# Performance Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/config.py](packages/host/src/alpagym_host/config.py)

</details>



The `alpagym.perf` package provides a high-performance, low-overhead instrumentation suite designed for distributed RL training. It supports hierarchical timing via scopes, point-in-time markers, and asynchronous resource monitoring (CPU/GPU). The system is designed to minimize interference with the simulation and inference loops by using nanosecond-resolution counters and a background flushing mechanism.

### System Overview

The instrumentation system is centered around a global `PerfStore` that aggregates samples from various instrumentation primitives. It is governed by a `PerfConfig` that controls sampling rates, resource collection, and I/O behavior.

#### Data Flow and Component Interaction

The following diagram illustrates how performance data flows from the instrumentation calls to the final JSON artifacts.

**Performance Data Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instrumentation Call"]
        B["In-Memory Buffer"]
        C["Background Worker"]
        D["JSON Artifact"]
    end

    subgraph "Code Entity Space"
        A -->|measure_perf| E["perf.store.PerfStore"]
        A -->|timed_scope| F["perf.scope.PerfScope"]
        A -->|record_perf_marker| G["perf.marker.PerfMarker"]
        
        F -->|__exit__| E
        G --> E
        
        E -->|flush| H["perf.monitor.PerfMonitor"]
        H -->|JSON Serialization| I["perf_dir/rank_*.json"]
    end

    E -.->|Configured by| J["PerfConfig"]
    H -.->|Polls| K["psutil / pynvml"]
```
Sources: [packages/runtime/src/alpagym_runtime/perf/store.py:1-50](), [packages/runtime/src/alpagym_runtime/perf/monitor.py:1-40](), [packages/host/src/alpagym_host/config.py:32-76]()

---

### Public API

The `alpagym.perf` package exposes a simplified API for developers to instrument code without managing internal state.

| Function | Description |
| :--- | :--- |
| `initialize_perf(config, rank)` | Global entry point to configure the instrumentation engine and start the background monitor. |
| `measure_perf(key, value)` | Records a scalar value (e.g., a counter or custom metric) to the store. |
| `timed_scope(name)` | A context manager that records the wall-clock duration of a code block. |
| `record_perf_marker(name)` | Records a point-in-time timestamp for event sequencing. |

#### Usage Examples
- **Timing a block:**
  ```python
  with timed_scope("inference_forward"):
      output = model(input)
  ```
- **Recording a metric:**
  ```python
  measure_perf("batch_size", len(input))
  ```

Sources: [packages/runtime/src/alpagym_runtime/perf/__init__.py:1-20](), [packages/runtime/src/alpagym_runtime/perf/scope.py:1-30]()

---

### Internal Implementation

#### PerfStore and Sampling
The `PerfStore` maintains multiple time-series buffers. To reduce overhead, it implements a `sample_every_n` logic [packages/host/src/alpagym_host/config.py:43-43](). If instrumentation is disabled via `PerfConfig.enabled = False`, the public API calls return immediately, avoiding calls to `time.perf_counter_ns()` [packages/host/src/alpagym_host/config.py:35-40]().

#### PerfMonitor (Background Thread)
The `PerfMonitor` runs as a daemon thread. Its responsibilities include:
1. **Resource Sampling:** Periodically polling CPU usage via `psutil` and GPU utilization/memory via `pynvml` [packages/host/src/alpagym_host/config.py:48-49]().
2. **Periodic Flushing:** Periodically serializing the `PerfStore` buffers to disk as JSON files to prevent memory bloat during long-running experiments [packages/host/src/alpagym_host/config.py:46-47]().

**Class Relationships**
```mermaid
classDiagram
    class PerfStore {
        +dict series
        +add_sample(key, value)
        +get_all_series()
    }
    class PerfMonitor {
        +PerfStore store
        +Thread monitor_thread
        +run()
        +flush_to_disk()
    }
    class PerfScope {
        +str name
        +int start_ns
        +__enter__()
        +__exit__()
    }
    PerfMonitor --> PerfStore : manages
    PerfScope ..> PerfStore : records to
```
Sources: [packages/runtime/src/alpagym_runtime/perf/store.py:10-30](), [packages/runtime/src/alpagym_runtime/perf/monitor.py:15-55]()

---

### Artifact Contract and Analysis

Performance data is stored in the run directory defined by `ArtifactPaths.perf_dir` [packages/host/src/alpagym_host/config.py:29-29]().

#### JSON Schema
Each rank produces a JSON file containing:
- **Metadata:** Rank ID, hostname, and start timestamp.
- **Series:** A dictionary where keys are metric names (e.g., `scope:inference_forward`) and values are lists of `[timestamp_ns, value]` pairs.
- **Markers:** A list of `[timestamp_ns, marker_name]` pairs.

#### Offline Analysis CLI
The `alpagym_perf` CLI (defined in the `runtime` package) provides tools to process these artifacts. It can:
1. **Aggregate:** Combine JSON files from multiple ranks into a single summary.
2. **Visualize:** Generate flame graphs from `PerfScope` data or timeline plots showing GPU utilization relative to simulation ticks.
3. **Statistics:** Calculate mean, P95, and P99 latencies for critical paths like `alpasim_step` and `inference_batch_wait`.

Sources: [packages/host/src/alpagym_host/config.py:15-30](), [packages/runtime/src/alpagym_runtime/perf/monitor.py:60-80]()

---


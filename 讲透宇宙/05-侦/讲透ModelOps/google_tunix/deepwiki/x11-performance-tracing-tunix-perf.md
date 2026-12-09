<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Performance Tracing (tunix/perf) · fetched 2026-11-28 -->

# Performance Tracing (tunix/perf)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/perf/experimental/export_v2_test.py](tests/perf/experimental/export_v2_test.py)
- [tests/perf/experimental/timeline_test.py](tests/perf/experimental/timeline_test.py)
- [tests/perf/experimental/timeline_utils_test.py](tests/perf/experimental/timeline_utils_test.py)
- [tests/perf/experimental/trace_writer_test.py](tests/perf/experimental/trace_writer_test.py)
- [tests/perf/experimental/tracer_test.py](tests/perf/experimental/tracer_test.py)
- [tests/perf/export_test.py](tests/perf/export_test.py)
- [tests/perf/metrics_test.py](tests/perf/metrics_test.py)
- [tests/perf/perfetto_test.py](tests/perf/perfetto_test.py)
- [tests/perf/span_test.py](tests/perf/span_test.py)
- [tunix/perf/experimental/constants.py](tunix/perf/experimental/constants.py)
- [tunix/perf/experimental/export.py](tunix/perf/experimental/export.py)
- [tunix/perf/experimental/timeline.py](tunix/perf/experimental/timeline.py)
- [tunix/perf/experimental/timeline_utils.py](tunix/perf/experimental/timeline_utils.py)
- [tunix/perf/experimental/trace_writer.py](tunix/perf/experimental/trace_writer.py)
- [tunix/perf/experimental/tracer.py](tunix/perf/experimental/tracer.py)
- [tunix/perf/export.py](tunix/perf/export.py)
- [tunix/perf/metrics.py](tunix/perf/metrics.py)
- [tunix/perf/perfetto.py](tunix/perf/perfetto.py)
- [tunix/perf/span.py](tunix/perf/span.py)

</details>



The `tunix/perf` package provides low-overhead, JAX-native performance tracing, metrics buffering, and trace export infrastructure tailored for distributed LLM post-training workflows (such as reinforcement learning clusters and SFT). The package supports two parallel architectures: a legacy v1 span-group query model (`tunix/perf/metrics.py`) and an experimental v2 asynchronous timeline and tracer stack (`tunix/perf/experimental/tracer.py`) that exports directly to Perfetto protocol buffers (`tunix/perf/experimental/trace_writer.py`).

---

## 1. Core Data Structures: Spans, Timelines, and Metrics Buffers

Performance tracking relies on recording time durations ("spans") across host threads and TPU devices, organizing them into chronological streams ("timelines"), and aggregating them into metrics buffers.

### Metrics Buffers and Configuration
The v1 metrics subsystem defines `MetricsBuffer` to aggregate metrics per global step and `PerfMetricsOptions` to configure tracing behaviors, such as enabling v1/v2 tracing and specifying trace directories [tunix/perf/metrics.py:65-122]().

```python
@dataclasses.dataclass(slots=True)
class MetricsBuffer:
  global_steps: int
  metrics: dict[str, tuple[list[ArrayLike | str], Callable[[ArrayLike], ArrayLike] | None]] = dataclasses.field(default_factory=dict)
  mode: str = "train"
``` [tunix/perf/metrics.py:65-74]()

### Experimental Timelines and Spans
In the experimental v2 subsystem, execution intervals are represented by `Span` objects containing timestamps, IDs, and arbitrary tag dictionaries [tunix/perf/experimental/timeline.py:31-53](). 

Timelines manage thread-safe nested span stacks and step boundaries via `Timeline` [tunix/perf/experimental/timeline.py:142-182]() and `AsyncTimeline` classes. When `commit_step()` is called on a `Timeline`, active steps are archived into `_committed_steps` for lock-free read access [tunix/perf/experimental/timeline.py:149-186]().

```mermaid
title "Timeline and Span Architecture"
graph TD
    PT[PerfTracer] -->|Manages| HT[Timeline Host Thread]
    PT -->|Manages| DT[AsyncTimeline TPU Device]
    HT -->|Contains| CS[_cur_step dict]
    DT -->|Contains| AS[Async Span Stack]
    CS -->|Wraps| SP[Span Dataclass]
    AS -->|Waits On| AW[_async_wait JAX Future]
```
*Sources: [tunix/perf/experimental/timeline.py:31-140](), [tunix/perf/experimental/timeline.py:142-198](), [tunix/perf/experimental/tracer.py:114-168]()*

Sources:
- `tunix/perf/metrics.py:65-122`
- `tunix/perf/experimental/timeline.py:31-186`
- `tunix/perf/experimental/tracer.py:114-168`

---

## 2. Query API and Metrics Extraction

The v1 metrics framework includes `PerfSpanQuery` to extract specific span groups from hierarchical trace collections using a fluent selector pattern [tunix/perf/metrics.py:133-204]().

```python
# Example query pattern
query.timeline("tpu0").group("global_step").group("mini_batch").get()
``` [tunix/perf/metrics.py:147-156]()

### Metrics Export Helpers
`PerfMetricsExport` converts cluster topologies (such as `ClusterConfig` role-to-mesh assignments) into concrete metrics export functions [tunix/perf/export.py:53-150](). It inspects whether rollout, actor, and reference roles are colocated or disaggregated across TPU meshes and selects the appropriate span extraction handler [tunix/perf/export.py:73-125]().

```mermaid
title "Metrics Export and Query Flow"
graph TD
    CC[ClusterConfig role_to_mesh] -->|Passed to| PME[PerfMetricsExport.from_cluster_config]
    PME -->|Inspects Meshes| R2D[Role-to-Devices Mapping]
    R2D -->|Colocated / Disaggregated| EF[MetricsExportFn Callables]
    EF -->|Queries Timelines| PSQ[PerfSpanQuery Builder]
    PSQ -->|Returns| SG[SpanGroup collections]
```
*Sources: [tunix/perf/export.py:53-181](), [tunix/perf/metrics.py:133-204]()*

Sources:
- `tunix/perf/metrics.py:133-204`
- `tunix/perf/export.py:53-181`

---

## 3. Experimental Tracer and Timeline Management

The experimental `PerfTracer` class (`tunix/perf/experimental/tracer.py`) provides context managers for tracking synchronous host operations and asynchronous JAX device computations.

### Asynchronous Execution and Waitlists
Device spans utilize `AsyncWaitlist` to register JAX PyTrees (`waitlist`) that block completion until device execution finishes [tunix/perf/experimental/tracer.py:45-64](). The background function `_async_wait` wraps `jax.block_until_ready` inside a concurrent `futures.Future` callback handler [tunix/perf/experimental/timeline.py:102-140]().

```python
with tracer.span("rollout", mesh.devices) as span:
  # execute jax operations...
  span.async_end(waitlist)
``` [tunix/perf/experimental/tracer.py:126-130]()

Sources:
- `tunix/perf/experimental/tracer.py:45-131`
- `tunix/perf/experimental/timeline.py:102-140`

---

## 4. Perfetto Output and Trace Export

Both legacy and experimental stacks support serializing traces into Perfetto-compatible trace files.

### Experimental v2 Trace Writer (`PerfettoTraceWriter`)
The v2 trace writer (`tunix/perf/experimental/trace_writer.py`) translates captured `Timeline` objects into Perfetto protocol buffers using `TraceProtoBuilder` [tunix/perf/experimental/trace_writer.py:144-187](). 

Because Perfetto requires strictly nested spans on a single track without arbitrary overlaps, `_assign_lanes` sorts spans by start time and allocates non-overlapping lane indices [tunix/perf/experimental/trace_writer.py:79-113](). `_create_span_name` formats descriptive metadata (such as step numbers, micro-batch indices, and role tags) directly into slice names [tunix/perf/experimental/trace_writer.py:42-76]().

```mermaid
title "Trace Export and Serialization Architecture"
graph TD
    PT[PerfTracer] -->|Yields Timelines| PME2[experimental.export.PerfMetricsExport]
    PME2 -->|Submits Task| EE[ThreadPoolExecutor max_workers=1]
    EE -->|Invokes| PTW[PerfettoTraceWriter]
    PTW -->|Assigns Lanes| LA[_assign_lanes]
    LA -->|Builds Protos| TPB[TraceProtoBuilder]
    TPB -->|Serializes to File| FP[perfetto_trace_v2_timestamp.pb]
```
*Sources: [tunix/perf/experimental/export.py:77-143](), [tunix/perf/experimental/trace_writer.py:79-113](), [tunix/perf/experimental/trace_writer.py:144-187]()*

Sources:
- `tunix/perf/experimental/trace_writer.py:42-187`
- `tunix/perf/experimental/export.py:77-161`
- `tunix/perf/perfetto.py:152-192`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 14 Profiling and Performance Analysis · fetched 2026-11-17 -->

# Profiling and Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/core/profiler/backends/gpu/BUILD](tensorflow/core/profiler/backends/gpu/BUILD)
- [tensorflow/core/profiler/convert/BUILD](tensorflow/core/profiler/convert/BUILD)
- [tensorflow/core/profiler/convert/xplane_to_op_stats.h](tensorflow/core/profiler/convert/xplane_to_op_stats.h)
- [tensorflow/core/profiler/utils/BUILD](tensorflow/core/profiler/utils/BUILD)
- [tensorflow/core/profiler/utils/derived_timeline.h](tensorflow/core/profiler/utils/derived_timeline.h)
- [tensorflow/core/profiler/utils/gpu_event_stats.h](tensorflow/core/profiler/utils/gpu_event_stats.h)
- [tensorflow/core/profiler/utils/hlo_module_map.h](tensorflow/core/profiler/utils/hlo_module_map.h)
- [tensorflow/core/profiler/utils/hlo_module_utils.h](tensorflow/core/profiler/utils/hlo_module_utils.h)
- [tensorflow/core/profiler/utils/math_utils.h](tensorflow/core/profiler/utils/math_utils.h)
- [tensorflow/core/profiler/utils/op_utils.h](tensorflow/core/profiler/utils/op_utils.h)
- [tensorflow/core/profiler/utils/xplane_builder.h](tensorflow/core/profiler/utils/xplane_builder.h)
- [tensorflow/core/profiler/utils/xplane_utils.h](tensorflow/core/profiler/utils/xplane_utils.h)
- [tensorflow/core/profiler/utils/xplane_visitor.h](tensorflow/core/profiler/utils/xplane_visitor.h)
- [tensorflow/tools/toolchains/cpus/aarch64/README.md](tensorflow/tools/toolchains/cpus/aarch64/README.md)
- [tensorflow/tools/toolchains/cpus/aarch64/aarch64.bzl](tensorflow/tools/toolchains/cpus/aarch64/aarch64.bzl)
- [tensorflow/tools/toolchains/cpus/aarch64/crosstool/BUILD](tensorflow/tools/toolchains/cpus/aarch64/crosstool/BUILD)
- [tensorflow/tools/toolchains/cpus/aarch64/crosstool/BUILD.tpl](tensorflow/tools/toolchains/cpus/aarch64/crosstool/BUILD.tpl)
- [tensorflow/tools/toolchains/cpus/aarch64/crosstool/cc_toolchain_config.bzl.tpl](tensorflow/tools/toolchains/cpus/aarch64/crosstool/cc_toolchain_config.bzl.tpl)
- [third_party/cpuinfo/BUILD](third_party/cpuinfo/BUILD)
- [third_party/cpuinfo/cpuinfo_ppc64le_support.patch](third_party/cpuinfo/cpuinfo_ppc64le_support.patch)
- [third_party/extensions/BUILD](third_party/extensions/BUILD)
- [third_party/xla/third_party/llvm_openmp/openmp.bzl](third_party/xla/third_party/llvm_openmp/openmp.bzl)
- [third_party/xla/tools/toolchains/cpus/aarch64/aarch64.bzl](third_party/xla/tools/toolchains/cpus/aarch64/aarch64.bzl)
- [third_party/xla/tools/toolchains/cpus/aarch64/crosstool/BUILD](third_party/xla/tools/toolchains/cpus/aarch64/crosstool/BUILD)
- [third_party/xla/xla/py_strict.bzl](third_party/xla/xla/py_strict.bzl)
- [third_party/xla/xla/pytype.bzl](third_party/xla/xla/pytype.bzl)
- [third_party/xla/xla/tsl/profiler/convert/BUILD](third_party/xla/xla/tsl/profiler/convert/BUILD)
- [third_party/xla/xla/tsl/profiler/convert/oss/BUILD](third_party/xla/xla/tsl/profiler/convert/oss/BUILD)
- [third_party/xla/xla/tsl/profiler/convert/oss/xla_op_utils.cc](third_party/xla/xla/tsl/profiler/convert/oss/xla_op_utils.cc)
- [third_party/xla/xla/tsl/profiler/convert/post_process_single_host_xplane.cc](third_party/xla/xla/tsl/profiler/convert/post_process_single_host_xplane.cc)
- [third_party/xla/xla/tsl/profiler/convert/post_process_single_host_xplane.h](third_party/xla/xla/tsl/profiler/convert/post_process_single_host_xplane.h)
- [third_party/xla/xla/tsl/profiler/convert/post_process_single_host_xplane_test.cc](third_party/xla/xla/tsl/profiler/convert/post_process_single_host_xplane_test.cc)
- [third_party/xla/xla/tsl/profiler/convert/trace_events_to_json.cc](third_party/xla/xla/tsl/profiler/convert/trace_events_to_json.cc)
- [third_party/xla/xla/tsl/profiler/convert/xla_op_utils.h](third_party/xla/xla/tsl/profiler/convert/xla_op_utils.h)
- [third_party/xla/xla/tsl/profiler/convert/xla_op_utils_test.cc](third_party/xla/xla/tsl/profiler/convert/xla_op_utils_test.cc)
- [third_party/xla/xla/tsl/profiler/convert/xplane_to_trace_events.cc](third_party/xla/xla/tsl/profiler/convert/xplane_to_trace_events.cc)

</details>



TensorFlow's profiling infrastructure provides a comprehensive suite of components designed for capturing, analyzing, and modeling the performance of machine learning workloads. This infrastructure integrates low-level tracing of hardware and runtime events with higher-level operation statistics and predictive performance models used during compilation and optimization.

Profiling in TensorFlow broadly divides into two interrelated domains:

1. **Observational Profiling**: Captures detailed execution data, such as timestamps, hardware counters, kernel activity, and inter-device communication. This raw data is then converted into human- and tool-readable formats for visualization and analysis.

2. **Predictive Performance Modeling**: Uses analytic and empirical models to estimate the cost (latency and bandwidth) of GPU kernels and fused operations (HLOs). These models guide compiler decisions such as operation fusion and autotuning.

---

## Profiler Infrastructure Overview

The core components of TensorFlow's profiling infrastructure are depicted below:

| Component              | Role                                                                                           | Key Code Entities                             |
|------------------------|------------------------------------------------------------------------------------------------|-----------------------------------------------|
| **XPlane**             | Unified protobuf-based representation to collect detailed tracing data across hosts, devices, and streams. | `XPlane`, `XPlaneBuilder`, `XPlaneVisitor` [tensorflow/core/profiler/utils/xplane_builder.h]() [tensorflow/core/profiler/utils/xplane_visitor.h]() |
| **Device Tracers**     | Backend-specific instrumentation that collects raw events from GPU devices and other environments. | `CuptiTracer` (CUDA), `RocmTracer` (ROCm) [third_party/xla/xla/backends/profiler/gpu/device_tracer_cuda.cc]() |
| **Conversion Pipeline**| Transforms raw device and runtime trace data into op-level statistics and step statistics usable by profiling tools and TensorBoard. | `xplane_to_op_stats` and `xplane_to_step_stats` [tensorflow/core/profiler/convert/xplane_to_op_stats.h]() [tensorflow/core/profiler/convert/xplane_to_step_stats.cc]() |
| **Derived Timelines**  | Compute logical timelines from raw event data highlighting important intervals such as steps or kernel launches. | `derived_timeline` [tensorflow/core/profiler/utils/derived_timeline.h]() |
| **Performance Models** | Analytical and empirical models to predict kernel execution time based on hardware specs and HLO characteristics. | `GpuPerformanceModel`, `GpuIndexingPerformanceModel`, `CoalescingAnalysis` [third_party/xla/xla/service/gpu/model/gpu_performance_model.cc]() |
| **Analysis Utilities** | Helper utilities for analyzing hardware usage, event sorting, and operation categorization. | `gpu_event_stats.h`, `op_utils.h` [tensorflow/core/profiler/utils/gpu_event_stats.h]() |

Sources:  
[tensorflow/core/profiler/utils/BUILD:36-230](), [tensorflow/core/profiler/convert/BUILD:25-45](), [tensorflow/core/profiler/utils/xplane_builder.h:15-33](), [tensorflow/core/profiler/utils/xplane_visitor.h:15-35](), [third_party/xla/xla/tsl/profiler/convert/xla_op_utils.h:1-148]()

---

## XPlane Tracing and Conversion

The **XPlane** format is a hierarchical event log schema designed for high-fidelity multi-device and multi-host profiling. It aggregates hardware and runtime tracing events into planes, each containing lines that represent threads or streams of execution and nested events representing kernels, memcpy operations, or user annotations.

TensorFlow uses multiple classes for building and analyzing XPlanes:

- `XPlaneBuilder`: Helper for constructing XPlane protobufs programmatically during event collection.
- `XPlaneVisitor`: Provides efficient read-only traversal methods with metadata iteration support.
- Device-specific tracers collect raw events and inject them into XPlanes. For instance, CUDA CUPTI APIs are wrapped in `CuptiTracer` and `CuptiTraceCollector`.

The conversion pipeline then processes these XPlanes to create:

- **Op Statistics**: Aggregations of runtime cost keyed by TensorFlow operation, which enable performance attribution.
- **Step Statistics**: Represents computation broken down by execution steps and timelines for visualization.
- **Derived Timelines**: Synthesized logical views showing step boundaries, kernel launches, and overlap.

### Profiler Data Flow Overview

```mermaid
graph TD
    subgraph "Trace Collection Layer"
        CUPTI["CUPTI (device_tracer_cuda.cc)"] -- "Raw GPU Events" --> XBE["XPlaneBuilder"]
        ROCM["ROCm (device_tracer_rocm.cc)"] -- "Raw GPU Events" --> XBE
        HOST["Host Threads (TraceMe API)"] -- "TraceMe Events" --> XBE
    end

    subgraph "XPlane Data Model"
        XBE -- "Finalize" --> XP["XPlane(proto messages)"]
    end

    subgraph "Conversion Pipeline"
        XP -- "Traverse" --> XV["XPlaneVisitor"]
        XV -- "Convert" --> XOS["xplane_to_op_stats"]
        XV -- "Convert" --> XSS["xplane_to_step_stats"]
        XV -- "Compute" --> DT["derived_timeline"]
    end

    XOS --> "Profiling Reports & Tools"
    XSS --> "TensorBoard Profile Plugin"
    DT --> "Timeline Viewers and Trace JSON Output"
```

For in-depth coverage of the XPlane event schema, device tracers (CUPTI/ROCm), timeline computation, trace conversion, and profiler Python APIs, see the child page [XPlane Tracing and Conversion](#14.1).

Sources:  
[tensorflow/core/profiler/utils/xplane_utils.h:15-61](), [tensorflow/core/profiler/convert/xplane_to_op_stats.h:1-21](), [tensorflow/core/profiler/convert/xplane_to_step_stats.cc:25-45](), [tensorflow/core/profiler/utils/derived_timeline.h:15-20](), [third_party/xla/xla/backends/profiler/gpu/device_tracer_cuda.cc:60-80](), [third_party/xla/xla/backends/profiler/gpu/device_tracer_rocm.cc:30-50]()

---

## GPU Performance Modeling

XLA employs detailed GPU performance models, primarily encapsulated in `GpuPerformanceModel` and its derivatives, to predict execution cost of HLO instructions on GPU hardware, guiding autotuning and fusion decisions.

Key modeling components include:

- **GpuPerformanceModelBase**: Base class containing shared utilities for runtime estimation including counting cycles and bytes, evaluating kernel launch overhead, and estimating cache speedup effects.
- **GpuPerformanceModel**: Extends the base to provide runtime estimation for individual HLO instructions and fused kernels.
- **GpuIndexingPerformanceModel**: A refined model that captures memory indexing cost and predicts effective use of GPU bandwidth based on memory access patterns.
- **CoalescingAnalysis**: Analyzes memory accesses to assess whether they are coalesced, impacting memory bandwidth usage and thus performance.
- **GpuHloCostAnalysis**: Computes static cost metrics such as FLOP counts and bytes accessed for HLOs, forming input to performance models.

```mermaid
classDiagram
    class GpuPerformanceModelBase {
        +EstimateLaunchOverhead()
        +ComputeTotalRunTime()
        +EstimateMemoryReadTime()
    }
    class GpuPerformanceModel {
        +EstimateRunTimeForInstruction()
        +EstimateRunTimeForFusion()
    }
    class GpuIndexingPerformanceModel {
        +EstimateRunTimeWithIndexing()
        +CalculateNumBlocks()
    }
    class CoalescingAnalysis {
        +AnalyzeAccessPatterns()
        +CheckIsReadCoalesced()
    }
    class GpuHloCostAnalysis {
        +CalculateFLOPs()
        +CalculateBytesAccessed()
    }

    GpuPerformanceModelBase <|-- GpuPerformanceModel
    GpuPerformanceModel ..> CoalescingAnalysis : uses
    GpuPerformanceModel ..> GpuHloCostAnalysis : uses
    GpuIndexingPerformanceModel --|> GpuPerformanceModelBase
```

Performance modeling incorporates hardware-specific heuristics such as kernel launch overhead (e.g., 1 microsecond per kernel launch), cache speedup factors for L1/L2 caches, and assumptions about the concurrency of compute and memory operations.

For detailed discussions on analytical latency estimation, coalescing analysis, HLO profiling, and their application in fusion decisions and autotuning, refer to [GPU Performance Modeling](#14.2).

Sources:  
[third_party/xla/xla/service/gpu/model/gpu_performance_model.cc:45-115](), [third_party/xla/xla/service/gpu/model/gpu_performance_model_base.h:140-180](), [third_party/xla/xla/service/gpu/model/gpu_indexing_performance_model.cc:150-170]()

---

## Performance Model Caching

The profiling system includes caching mechanisms (`GpuPerformanceModelCache`) to efficiently store and reuse runtime estimates across repeated analysis passes during compilation optimizations.

- The cache stores runtime data keyed by HLO instructions or instruction pairs (for producer-consumer relationships).
- It supports fine-grained invalidation allowing cache entries to be evicted when instructions are deleted or altered.
- Thread safety is ensured by `absl::Mutex` for concurrent access during parallel compilation phases.

This caching mechanism optimizes the expensive cost computations during large-scale autotuning and fusion optimization stages.

Sources:  
[third_party/xla/xla/service/gpu/model/gpu_performance_model_base.cc:78-152](), [third_party/xla/xla/service/gpu/model/gpu_performance_model_base.h:42-142]()

---

# Summary

TensorFlow's profiling and performance analysis infrastructure provides a rich end-to-end solution from raw hardware event capture (via XPlane and device tracers) through detailed conversion pipelines to actionable performance models used by XLA. This enables an integrated experience for both runtime performance insight and compile-time optimization heuristics.

For more comprehensive treatment of each aspect, consult the following child pages:

- **[XPlane Tracing and Conversion](#14.1)**: Detailed design of the XPlane event schema, builder/visitor patterns, device tracers for CUPTI and ROCm, timeline computation, and conversion to op stats and trace events, including the Python profiler API.

- **[GPU Performance Modeling](#14.2)**: Documentation of the GPU performance predictive models, including coalescing analysis, dot fusion cost models, analytical latency estimators, and the HLO operation profiler employed in fusion decision-making and autotuning.

---

This concludes the high-level overview of profiling and performance analysis in TensorFlow.

---


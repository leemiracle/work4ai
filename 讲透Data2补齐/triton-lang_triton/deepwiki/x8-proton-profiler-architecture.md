<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page Proton Profiler Architecture · fetched 2026-11-22 -->

# Proton Profiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/amd/backend/include/rocprofiler-sdk/callback_tracing.h](third_party/amd/backend/include/rocprofiler-sdk/callback_tracing.h)
- [third_party/proton/CMakeLists.txt](third_party/proton/CMakeLists.txt)
- [third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h](third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h)
- [third_party/proton/common/include/TraceDataIO/EntryDecoder.h](third_party/proton/common/include/TraceDataIO/EntryDecoder.h)
- [third_party/proton/common/include/TraceDataIO/TraceWriter.h](third_party/proton/common/include/TraceDataIO/TraceWriter.h)
- [third_party/proton/common/lib/TraceDataIO/CircularLayoutParser.cpp](third_party/proton/common/lib/TraceDataIO/CircularLayoutParser.cpp)
- [third_party/proton/common/lib/TraceDataIO/EntryDecoder.cpp](third_party/proton/common/lib/TraceDataIO/EntryDecoder.cpp)
- [third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp](third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp)
- [third_party/proton/csrc/Proton.cpp](third_party/proton/csrc/Proton.cpp)
- [third_party/proton/csrc/include/Data/Data.h](third_party/proton/csrc/include/Data/Data.h)
- [third_party/proton/csrc/include/Data/Metric.h](third_party/proton/csrc/include/Data/Metric.h)
- [third_party/proton/csrc/include/Data/TraceData.h](third_party/proton/csrc/include/Data/TraceData.h)
- [third_party/proton/csrc/include/Data/TreeData.h](third_party/proton/csrc/include/Data/TreeData.h)
- [third_party/proton/csrc/include/Driver/GPU/RocprofApi.h](third_party/proton/csrc/include/Driver/GPU/RocprofApi.h)
- [third_party/proton/csrc/include/Profiler/Cupti/CuptiProfiler.h](third_party/proton/csrc/include/Profiler/Cupti/CuptiProfiler.h)
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h](third_party/proton/csrc/include/Profiler/GPUProfiler.h)
- [third_party/proton/csrc/include/Profiler/Graph.h](third_party/proton/csrc/include/Profiler/Graph.h)
- [third_party/proton/csrc/include/Profiler/Instrumentation/InstrumentationProfiler.h](third_party/proton/csrc/include/Profiler/Instrumentation/InstrumentationProfiler.h)
- [third_party/proton/csrc/include/Profiler/Profiler.h](third_party/proton/csrc/include/Profiler/Profiler.h)
- [third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKPCSampling.h](third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKPCSampling.h)
- [third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKProfiler.h](third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKProfiler.h)
- [third_party/proton/csrc/include/Profiler/Roctracer/RoctracerProfiler.h](third_party/proton/csrc/include/Profiler/Roctracer/RoctracerProfiler.h)
- [third_party/proton/csrc/include/Session/Session.h](third_party/proton/csrc/include/Session/Session.h)
- [third_party/proton/csrc/lib/Data/Data.cpp](third_party/proton/csrc/lib/Data/Data.cpp)
- [third_party/proton/csrc/lib/Data/Metric.cpp](third_party/proton/csrc/lib/Data/Metric.cpp)
- [third_party/proton/csrc/lib/Data/TraceData.cpp](third_party/proton/csrc/lib/Data/TraceData.cpp)
- [third_party/proton/csrc/lib/Data/TreeData.cpp](third_party/proton/csrc/lib/Data/TreeData.cpp)
- [third_party/proton/csrc/lib/Driver/GPU/RocprofApi.cpp](third_party/proton/csrc/lib/Driver/GPU/RocprofApi.cpp)
- [third_party/proton/csrc/lib/Profiler/CMakeLists.txt](third_party/proton/csrc/lib/Profiler/CMakeLists.txt)
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp](third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/GPUProfiler.cpp](third_party/proton/csrc/lib/Profiler/GPUProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/Graph.cpp](third_party/proton/csrc/lib/Profiler/Graph.cpp)
- [third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp](third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp](third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSampling.cpp](third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSampling.cpp)
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSamplingSourceLocations.cpp](third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSamplingSourceLocations.cpp)
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp](third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp)
- [third_party/proton/csrc/lib/Session/Session.cpp](third_party/proton/csrc/lib/Session/Session.cpp)
- [third_party/proton/proton/metric.py](third_party/proton/proton/metric.py)
- [third_party/proton/proton/profile.py](third_party/proton/proton/profile.py)
- [third_party/proton/proton/scope.py](third_party/proton/proton/scope.py)
- [third_party/proton/test/test_api.py](third_party/proton/test/test_api.py)
- [third_party/proton/test/test_instrumentation.py](third_party/proton/test/test_instrumentation.py)
- [third_party/proton/test/test_lib.py](third_party/proton/test/test_lib.py)
- [third_party/proton/test/test_profile.py](third_party/proton/test/test_profile.py)
- [third_party/proton/test/unittest/TraceDataIO/ChromeTraceWriterTest.cpp](third_party/proton/test/unittest/TraceDataIO/ChromeTraceWriterTest.cpp)
- [third_party/proton/test/unittest/TraceDataIO/CircularLayoutParserTest.cpp](third_party/proton/test/unittest/TraceDataIO/CircularLayoutParserTest.cpp)

</details>



This page details the architecture of Proton, Triton's profiling tool. It covers Proton's session and data model, its integration with GPU profiling backends like CUPTI, RocTracer, and RocprofSDK, the instrumentation profiler, trace data input/output, and the viewer CLI. The goal is to provide a comprehensive understanding of how Proton collects, processes, and presents performance data.

## Session and Data Model

Proton organizes profiling activities into sessions, each associated with a specific output file, context source, data structure, and profiling backend. A session is initiated using `proton.start()` [third_party/proton/proton/profile.py:52-130]() and can be activated, deactivated, and finalized.

### Session Management

The `SessionManager` class [third_party/proton/csrc/include/Session/Session.h]() is responsible for managing multiple profiling sessions. It allows starting, activating, deactivating, and finalizing sessions.

-   **`start(name, context, data, backend, mode, hook)`**: Initializes a new profiling session.
    -   `name`: Output file path.
    -   `context`: Specifies how call stack information is captured.
        -   `"shadow"`: Uses a shadow stack to track Python function calls.
        -   `"python"`: Directly uses Python's `inspect` module to get frame information [third_party/proton/test/test_profile.py:44-75]().
    -   `data`: Determines the data structure for storing profiling results.
        -   `"tree"`: Stores data in a hierarchical tree structure, suitable for call graphs [third_party/proton/csrc/lib/Data/TreeData.cpp:31-137]().
        -   `"trace"`: Stores data as a flat list of events, suitable for timeline views [third_party/proton/csrc/lib/Data/TraceData.cpp]().
    -   `backend`: The GPU profiling backend to use (e.g., `"cupti"`, `"rocprofiler"`, `"roctracer"`, `"instrumentation"`).
    -   `mode`: Backend-specific profiling mode (e.g., `"pcsampling"`, `"periodic_flushing"`, `"mma"`).
    -   `hook`: Mechanism to inject custom logic during profiling events (e.g., `"triton"` for kernel launch metadata).
-   **`activate(sessionId)`**: Enables data collection for a specific session [third_party/proton/proton/profile.py:133-149]().
-   **`deactivate(sessionId, flushing)`**: Disables data collection for a session. If `flushing` is true, pending data is written [third_party/proton/proton/profile.py:152-164]().
-   **`finalize(sessionId, outputFormat)`**: Stops profiling for a session, flushes all collected data, and writes it to the specified output format [third_party/proton/proton/profile.py:167-179]().

### Data Structures

Proton uses two primary data structures for storing profiling information:

1.  **`TreeData`**: Represents profiling data as a call tree.
    -   Each node in the tree (`TreeNode`) [third_party/proton/csrc/lib/Data/TreeData.cpp:33-68]() corresponds to a scope or operation.
    -   Metrics are associated with these nodes [third_party/proton/csrc/lib/Data/TreeData.cpp:66]().
    -   `addNode()` [third_party/proton/csrc/lib/Data/TreeData.cpp:72-88]() adds new nodes to the tree, handling parent-child relationships.
    -   `upsertFlexibleMetric()` [third_party/proton/csrc/lib/Data/TreeData.cpp:101-112]() adds or updates metrics for a given node.
    -   Output formats include Hatchet and Hatchet MsgPack [third_party/proton/csrc/lib/Data/TreeData.cpp:188-197]().

2.  **`TraceData`**: Represents profiling data as a sequence of events, suitable for timeline visualizations.
    -   Events are stored in a `TraceWriter` [third_party/proton/common/include/TraceDataIO/TraceWriter.h]().
    -   Supports Chrome Trace format output.

### Context Sources

Context sources provide information about the execution context, such as function names and call stacks.

-   **`ShadowContextSource`**: Maintains a shadow stack to track Python function calls.
-   **`PythonContextSource`**: Uses Python's `inspect` module to retrieve call stack information.

### Core Data Flow

```mermaid
graph TD
    A[Python Application] --> B{proton.start()}
    B --> C[SessionManager::addSession()]
    C --> D{makeProfiler(backend)}
    C --> E{makeContextSource(context)}
    C --> F{makeData(data, path, contextSource, profiler)}
    D -- "Profiler instance" --> G[Session]
    E -- "ContextSource instance" --> G
    F -- "Data instance" --> G
    G --> H{proton.activate()}
    H --> I[Profiler::start()]
    H --> J[Profiler::registerData()]
    K[GPU Operations/Triton Kernels] --> L[Profiler Backend (CUPTI/RocTracer/RocprofSDK/Instrumentation)]
    L -- "Activity Records/Metrics" --> M[GPUProfiler::correlation]
    M -- "Correlate with Python scopes" --> N[Data::addOp()/upsertMetric()]
    N --> O[TreeData/TraceData]
    P{proton.finalize()} --> Q[Profiler::flush()]
    Q --> R[Profiler::stop()]
    R --> S[Data::dump(outputFormat)]
    S --> T[Output File (Hatchet/Chrome Trace)]

```
Sources:
- [third_party/proton/proton/profile.py:52-130]()
- [third_party/proton/csrc/lib/Session/Session.cpp:110-113]()
- [third_party/proton/csrc/lib/Session/Session.cpp:115-118]()
- [third_party/proton/csrc/lib/Session/Session.cpp:120-123]()
- [third_party/proton/csrc/lib/Session/Session.cpp:25-36]()
- [third_party/proton/csrc/lib/Session/Session.cpp:38-52]()
- [third_party/proton/csrc/lib/Session/Session.cpp:54-63]()
- [third_party/proton/csrc/lib/Data/TreeData.cpp:31-137]()
- [third_party/proton/csrc/lib/Data/TreeData.cpp:188-197]()
- [third_party/proton/csrc/lib/Data/TraceData.cpp]()
- [third_party/proton/common/include/TraceDataIO/TraceWriter.h]()
- [third_party/proton/test/test_profile.py:44-75]()

## GPU Profiling Backends

Proton supports multiple GPU profiling backends, each tailored to specific hardware and APIs.

### CUPTI Backend (NVIDIA GPUs)

The CUPTI backend [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp]() leverages NVIDIA's CUDA Profiling Tools Interface (CUPTI) to collect GPU activity data.

-   **`CuptiProfiler`**: Inherits from `GPUProfiler` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]() and implements NVIDIA-specific logic.
-   **Activity Collection**: CUPTI provides activity records for kernel launches (`CUpti_ActivityKernel5`) [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:42-53]().
-   **Correlation**: `CorrIdToExternIdMap` and `ExternIdToStateMap` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]() are used to correlate CUPTI activity records (identified by `correlationId`) with Proton's internal `externId` and `ExternIdState` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:33-46]().
-   **Graph Kernels**: Special handling for CUDA Graph kernels, where a single graph launch can trigger multiple kernel activities [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:104-171]().
-   **PC Sampling**: Supports PC sampling mode for detailed instruction-level profiling.

```mermaid
graph TD
    A[CUDA Application] --> B[CUDA Driver API Calls]
    B -- "Intercepted by CUPTI" --> C[CUPTI Activity Records]
    C --> D[CuptiProfiler::processActivity()]
    D -- "correlationId" --> E[CorrIdToExternIdMap]
    D -- "externId" --> F[ExternIdToStateMap]
    E & F --> G[ExternIdState]
    G -- "DataToEntryMap" --> H[Data::addOp()/upsertMetric()]
    H --> I[TreeData/TraceData]
    J[CUDA Graph Launch] --> K[CUpti_ActivityKernel5 (graphId != 0)]
    K --> D
```
Sources:
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]()
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:42-53]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:33-46]()
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:104-171]()

### RocTracer Backend (AMD GPUs)

The RocTracer backend [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp]() uses AMD's RocTracer API to collect HIP activity data.

-   **`RoctracerProfiler`**: Inherits from `GPUProfiler` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]() and handles AMD-specific profiling.
-   **Activity Collection**: RocTracer provides activity records (`roctracer_record_t`) for HIP API calls and kernel dispatches [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:71-92]().
-   **Correlation**: Similar to CUPTI, it uses `CorrIdToExternIdMap` and `ExternIdToStateMap` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]() to link RocTracer activities to Proton's internal state.
-   **HIP Graph Support**: Handles HIP graph launches, where a single graph launch can result in multiple kernel dispatches [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:117-134]().
-   **Device ID Mapping**: `DeviceInfo` [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:32-69]() maps RocTracer device IDs to a consistent internal representation.

```mermaid
graph TD
    A[HIP Application] --> B[HIP API Calls]
    B -- "Intercepted by RocTracer" --> C[RocTracer Activity Records]
    C --> D[RoctracerProfiler::processActivity()]
    D -- "correlation_id" --> E[CorrIdToExternIdMap]
    D -- "externId" --> F[ExternIdToStateMap]
    E & F --> G[ExternIdState]
    G -- "DataToEntryMap" --> H[Data::addOp()/upsertMetric()]
    H --> I[TreeData/TraceData]
    J[HIP Graph Launch] --> K[roctracer_record_t (graph)]
    K --> D
```
Sources:
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]()
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:71-92]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]()
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:117-134]()
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:32-69]()

### RocprofSDK Backend (AMD GPUs)

The RocprofSDK backend [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp]() utilizes the newer Rocprofiler-SDK for AMD GPU profiling, offering more advanced features like PC sampling and code object address translation.

-   **`RocprofSDKProfiler`**: Inherits from `GPUProfiler` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]() and integrates with Rocprofiler-SDK.
-   **SDK Integration**: Uses `rocprofiler_context_id_t`, `rocprofiler_buffer_id_t`, and `rocprofiler_callback_thread_t` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:142-145]() for managing profiling contexts and buffers.
-   **HIP Graph Support**: Includes specific structures like `GraphDispatchCorrelation` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:114-121]() and `ActiveGraphLaunch` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:126-130]() for correlating graph replays with profiling data.
-   **PC Sampling**: Supports PC sampling mode, which can provide source location information if `PROTON_ROCPROFILER_SDK_HAS_CODEOBJ_ADDRESS_TRANSLATE` is enabled [third_party/proton/CMakeLists.txt:66-75]().
-   **ROCm Library Promotion**: `promoteRocprofilerLibraries()` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:75-107]() ensures correct loading of Rocprofiler-SDK libraries.

```mermaid
graph TD
    A[HIP Application] --> B[HIP API Calls]
    B -- "Intercepted by Rocprofiler-SDK" --> C[SDK Callback Events/Buffer Tracing]
    C --> D[RocprofSDKProfiler::processActivity()]
    D -- "correlation_id" --> E[CorrIdToExternIdMap]
    D -- "externId" --> F[ExternIdToStateMap]
    E & F --> G[ExternIdState]
    G -- "DataToEntryMap" --> H[Data::addOp()/upsertMetric()]
    H --> I[TreeData/TraceData]
    J[HIP Graph Launch] --> K[GraphDispatchCorrelation]
    K --> D
    L[PC Sampling] --> M[RocprofSDKPCSampling]
    M --> D
```
Sources:
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:142-145]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:114-121]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:126-130]()
- [third_party/proton/CMakeLists.txt:66-75]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:75-107]()

## Instrumentation Profiler

The instrumentation profiler [third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp]() allows for fine-grained, user-defined profiling within Triton kernels. This is achieved by injecting special `proton.record` operations directly into the Triton IR.

-   **`InstrumentationProfiler`**: Manages the instrumentation process.
-   **`pl.scope()` and `pl.enter_scope()`/`pl.exit_scope()`**: Python APIs [third_party/proton/test/test_instrumentation.py:117-124]() that translate into `proton.record` operations in the Triton IR.
-   **`InstrumentationHook`**: A Python hook [third_party/proton/proton/profile.py:128]() that enables host-side buffer management for collecting instrumented data.
-   **Data Collection**: When an instrumented kernel executes, it writes timestamp and tag information into a circular buffer on the GPU. This buffer is then copied back to the host.
-   **Decoding**: The host-side `InstrumentationHook` decodes the raw buffer data to reconstruct the timing and scope information [third_party/proton/test/test_instrumentation.py:136-155]().
-   **IR Transformation**: The Triton compiler inserts `proton.record` instructions into the TTIR and LLIR, which are then lowered to hardware-specific clock instructions (e.g., `clock` on CUDA, `readcyclecounter` on HIP) [third_party/proton/test/test_instrumentation.py:178-185]().

```mermaid
graph TD
    A[Triton Kernel Python Code] --> B[pl.scope() / pl.enter_scope() / pl.exit_scope()]
    B --> C[Triton Compiler]
    C -- "Injects proton.record ops" --> D[Triton IR (TTIR, LLIR)]
    D -- "Lowered to hardware clock instructions" --> E[GPU Binary]
    E --> F[GPU Execution]
    F -- "Writes timestamps/tags to circular buffer" --> G[GPU Memory Buffer]
    G -- "Copied to host" --> H[InstrumentationHook::host_buffer]
    H -- "Decoded by InstrumentationHook" --> I[Profiling Data (timestamps, scope IDs)]
    I --> J[Data::addOp()/upsertMetric()]
    J --> K[TreeData/TraceData]
```
Sources:
- [third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp]()
- [third_party/proton/test/test_instrumentation.py:117-124]()
- [third_party/proton/proton/profile.py:128]()
- [third_party/proton/test/test_instrumentation.py:136-155]()
- [third_party/proton/test/test_instrumentation.py:178-185]()

## Trace Data IO and Viewer CLI

Proton provides mechanisms for writing collected profiling data to various formats and a command-line interface for viewing.

### Data Output Formats

-   **Hatchet**: A Python library for analyzing hierarchical performance data. Proton can output data in a JSON format compatible with Hatchet [third_party/proton/csrc/lib/Data/TreeData.cpp:190-191]().
-   **Hatchet MsgPack**: A more compact MessagePack serialization of the Hatchet format [third_party/proton/csrc/lib/Data/TreeData.cpp:192-193]().
-   **Chrome Trace**: A JSON format compatible with Chrome's `chrome://tracing` tool, ideal for visualizing timeline-based events [third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp]().

### Trace Data IO Components

-   **`TraceWriter`**: An abstract base class for writing trace data [third_party/proton/common/include/TraceDataIO/TraceWriter.h]().
-   **`ChromeTraceWriter`**: Implements `TraceWriter` to output data in Chrome Trace format.
-   **`CircularLayoutParser`**: Used by the instrumentation profiler to parse data from the circular buffer [third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h]().
-   **`EntryDecoder`**: Decodes raw entries from the circular buffer into structured data [third_party/proton/common/include/TraceDataIO/EntryDecoder.h]().

### Viewer CLI

While not explicitly detailed in the provided files, the `triton.profiler.viewer` module [third_party/proton/test/test_profile.py:21]() suggests the existence of a viewer component. This would typically involve:

-   Loading the generated Hatchet or Chrome Trace files.
-   Providing a command-line interface to navigate and display profiling results.
-   Potentially integrating with external tools for visualization.

```mermaid
graph TD
    A[Profiling Data (TreeData/TraceData)] --> B{Data::dump(outputFormat)}
    B -- "OutputFormat::Hatchet" --> C[Hatchet JSON File]
    B -- "OutputFormat::HatchetMsgPack" --> D[Hatchet MsgPack File]
    B -- "OutputFormat::ChromeTrace" --> E[Chrome Trace JSON File]
    E --> F[Chrome Trace Viewer (e.g., chrome://tracing)]
    C & D --> G[Hatchet Python Library]
    G --> H[Profiling Analysis/Visualization]
    I[Raw Instrumentation Buffer] --> J[CircularLayoutParser]
    J --> K[EntryDecoder]
    K --> A
```
Sources:
- [third_party/proton/csrc/lib/Data/TreeData.cpp:190-191]()
- [third_party/proton/csrc/lib/Data/TreeData.cpp:192-193]()
- [third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp]()
- [third_party/proton/common/include/TraceDataIO/TraceWriter.h]()
- [third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h]()
- [third_party/proton/common/include/TraceDataIO/EntryDecoder.h]()
- [third_party/proton/test/test_profile.py:21]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 9 Developer Tools and Profiling · fetched 2026-11-17 -->

# Developer Tools and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/BUILD](xla/backends/gpu/BUILD)
- [xla/backends/gpu/ffi.h](xla/backends/gpu/ffi.h)
- [xla/backends/gpu/runtime/custom_call_thunk.cc](xla/backends/gpu/runtime/custom_call_thunk.cc)
- [xla/backends/gpu/runtime/custom_call_thunk.h](xla/backends/gpu/runtime/custom_call_thunk.h)
- [xla/backends/gpu/runtime/custom_call_thunk_test.cc](xla/backends/gpu/runtime/custom_call_thunk_test.cc)
- [xla/backends/gpu/target_config/specs/rtx6000pro.txtpb](xla/backends/gpu/target_config/specs/rtx6000pro.txtpb)
- [xla/backends/profiler/gpu/BUILD](xla/backends/profiler/gpu/BUILD)
- [xla/backends/profiler/gpu/cuda_test.cu.cc](xla/backends/profiler/gpu/cuda_test.cu.cc)
- [xla/backends/profiler/gpu/cupti_buffer_events.cc](xla/backends/profiler/gpu/cupti_buffer_events.cc)
- [xla/backends/profiler/gpu/cupti_buffer_events.h](xla/backends/profiler/gpu/cupti_buffer_events.h)
- [xla/backends/profiler/gpu/cupti_collector.cc](xla/backends/profiler/gpu/cupti_collector.cc)
- [xla/backends/profiler/gpu/cupti_collector.h](xla/backends/profiler/gpu/cupti_collector.h)
- [xla/backends/profiler/gpu/cupti_collector_test.cc](xla/backends/profiler/gpu/cupti_collector_test.cc)
- [xla/backends/profiler/gpu/cupti_error_manager.cc](xla/backends/profiler/gpu/cupti_error_manager.cc)
- [xla/backends/profiler/gpu/cupti_error_manager.h](xla/backends/profiler/gpu/cupti_error_manager.h)
- [xla/backends/profiler/gpu/cupti_interface.h](xla/backends/profiler/gpu/cupti_interface.h)
- [xla/backends/profiler/gpu/cupti_marker_data_parser.cc](xla/backends/profiler/gpu/cupti_marker_data_parser.cc)
- [xla/backends/profiler/gpu/cupti_marker_data_parser.h](xla/backends/profiler/gpu/cupti_marker_data_parser.h)
- [xla/backends/profiler/gpu/cupti_marker_data_parser_ext.cc](xla/backends/profiler/gpu/cupti_marker_data_parser_ext.cc)
- [xla/backends/profiler/gpu/cupti_nvtx_ext_payload.cc](xla/backends/profiler/gpu/cupti_nvtx_ext_payload.cc)
- [xla/backends/profiler/gpu/cupti_nvtx_ext_payload.h](xla/backends/profiler/gpu/cupti_nvtx_ext_payload.h)
- [xla/backends/profiler/gpu/cupti_pm_sampler_impl.cc](xla/backends/profiler/gpu/cupti_pm_sampler_impl.cc)
- [xla/backends/profiler/gpu/cupti_pm_sampler_impl.h](xla/backends/profiler/gpu/cupti_pm_sampler_impl.h)
- [xla/backends/profiler/gpu/cupti_pm_sampler_utils.cc](xla/backends/profiler/gpu/cupti_pm_sampler_utils.cc)
- [xla/backends/profiler/gpu/cupti_pm_sampler_utils.h](xla/backends/profiler/gpu/cupti_pm_sampler_utils.h)
- [xla/backends/profiler/gpu/cupti_tracer.cc](xla/backends/profiler/gpu/cupti_tracer.cc)
- [xla/backends/profiler/gpu/cupti_tracer.h](xla/backends/profiler/gpu/cupti_tracer.h)
- [xla/backends/profiler/gpu/cupti_tracer_options_utils.cc](xla/backends/profiler/gpu/cupti_tracer_options_utils.cc)
- [xla/backends/profiler/gpu/cupti_wrapper.cc](xla/backends/profiler/gpu/cupti_wrapper.cc)
- [xla/backends/profiler/gpu/cupti_wrapper.h](xla/backends/profiler/gpu/cupti_wrapper.h)
- [xla/backends/profiler/gpu/cupti_wrapper_stub.cc](xla/backends/profiler/gpu/cupti_wrapper_stub.cc)
- [xla/backends/profiler/gpu/device_tracer_cuda.cc](xla/backends/profiler/gpu/device_tracer_cuda.cc)
- [xla/backends/profiler/gpu/mock_cupti.h](xla/backends/profiler/gpu/mock_cupti.h)
- [xla/backends/profiler/gpu/profile_with_cuda_kernels_test.cc](xla/backends/profiler/gpu/profile_with_cuda_kernels_test.cc)
- [xla/ffi/BUILD](xla/ffi/BUILD)
- [xla/ffi/api/api.h](xla/ffi/api/api.h)
- [xla/ffi/api/c_api.h](xla/ffi/api/c_api.h)
- [xla/ffi/api/c_api_internal.h](xla/ffi/api/c_api_internal.h)
- [xla/ffi/api/ffi.h](xla/ffi/api/ffi.h)
- [xla/ffi/api/ffi_test.cc](xla/ffi/api/ffi_test.cc)
- [xla/ffi/execution_state.cc](xla/ffi/execution_state.cc)
- [xla/ffi/execution_state.h](xla/ffi/execution_state.h)
- [xla/ffi/execution_state_test.cc](xla/ffi/execution_state_test.cc)
- [xla/ffi/ffi.h](xla/ffi/ffi.h)
- [xla/ffi/ffi_api.cc](xla/ffi/ffi_api.cc)
- [xla/ffi/ffi_api.h](xla/ffi/ffi_api.h)
- [xla/ffi/ffi_internal_api.cc](xla/ffi/ffi_internal_api.cc)
- [xla/ffi/ffi_registry.cc](xla/ffi/ffi_registry.cc)
- [xla/ffi/ffi_registry.h](xla/ffi/ffi_registry.h)
- [xla/ffi/ffi_structs.h](xla/ffi/ffi_structs.h)
- [xla/ffi/ffi_test.cc](xla/ffi/ffi_test.cc)
- [xla/ffi/type_registry.cc](xla/ffi/type_registry.cc)
- [xla/ffi/type_registry.h](xla/ffi/type_registry.h)
- [xla/ffi/type_registry_test.cc](xla/ffi/type_registry_test.cc)
- [xla/hlo/transforms/collectives/collectives_schedule_linearizer.cc](xla/hlo/transforms/collectives/collectives_schedule_linearizer.cc)
- [xla/pjrt/host_callback.cc](xla/pjrt/host_callback.cc)
- [xla/pjrt/host_callback.h](xla/pjrt/host_callback.h)
- [xla/pjrt/host_callback_test.cc](xla/pjrt/host_callback_test.cc)
- [xla/pjrt/pjrt_client.cc](xla/pjrt/pjrt_client.cc)
- [xla/pjrt/pjrt_client_test.cc](xla/pjrt/pjrt_client_test.cc)
- [xla/service/gpu/custom_call_test.cc](xla/service/gpu/custom_call_test.cc)
- [xla/service/gpu/gb200_cross_compilation_test.cc](xla/service/gpu/gb200_cross_compilation_test.cc)
- [xla/service/xla_aot_compile_cpu_test.cc](xla/service/xla_aot_compile_cpu_test.cc)
- [xla/service/xla_compile.bzl](xla/service/xla_compile.bzl)
- [xla/service/xla_compile_main.cc](xla/service/xla_compile_main.cc)
- [xla/tests/collective_ops_test.cc](xla/tests/collective_ops_test.cc)
- [xla/tools/BUILD](xla/tools/BUILD)
- [xla/tools/collective_perf_table_gen.cc](xla/tools/collective_perf_table_gen.cc)
- [xla/tools/collective_perf_table_gen.h](xla/tools/collective_perf_table_gen.h)
- [xla/tools/collective_perf_table_gen_main.cc](xla/tools/collective_perf_table_gen_main.cc)
- [xla/tools/collective_perf_table_gen_test.cc](xla/tools/collective_perf_table_gen_test.cc)
- [xla/tools/xla_compile_lib.cc](xla/tools/xla_compile_lib.cc)
- [xla/tools/xla_compile_lib.h](xla/tools/xla_compile_lib.h)
- [xla/tools/xla_cpu_compile_lib_test.cc](xla/tools/xla_cpu_compile_lib_test.cc)
- [xla/tools/xla_deviceless_compile_lib_test.cc](xla/tools/xla_deviceless_compile_lib_test.cc)
- [xla/tools/xla_gpu_compile_lib_test.cc](xla/tools/xla_gpu_compile_lib_test.cc)

</details>



XLA provides a robust ecosystem of tools and infrastructure designed for compiler development, performance analysis, and extensibility. This includes command-line utilities for HLO manipulation, a comprehensive profiling system for hardware tracing, and a Foreign Function Interface (FFI) for integrating custom kernels.

## HLO Developer Tools

XLA includes several standalone binaries that allow developers to isolate, optimize, and test HLO modules without running a full framework like TensorFlow or JAX.

*   **`hlo-opt`**: A compiler exploration tool used to run specific HLO optimization passes on an input HLO module [xla/tools/BUILD:83-96]().
*   **`hlo-extractor`**: A utility for extracting subgraphs or specific computations from a larger HLO module for isolated debugging [xla/tools/BUILD:70-74]().
*   **`xla_compile`**: A tool for Ahead-of-Time (AOT) compilation, supporting both CPU and GPU targets. It can produce serialized executables and HLO modules for specific hardware configurations (e.g., Nvidia H100, AMD MI200) without requiring the physical device to be present [xla/tools/xla_compile_lib.cc:110-120]().
*   **`dumped_computation_to_text`**: Converts serialized HLO protos into human-readable text format [xla/tools/BUILD:133-135]().

For details, see [HLO Developer Tools](#9.1).

## Profiling Infrastructure

The profiling infrastructure enables deep performance analysis of XLA computations, particularly on GPU backends. It leverages hardware-specific APIs to capture execution traces and correlates them with the high-level HLO IR.

*   **Device Tracers**: The `device_tracer` library provides a unified interface for GPU profiling. It uses `device_tracer_cuda.cc` (CUPTI-based) for NVIDIA GPUs and `device_tracer_rocm.cc` for AMD GPUs [xla/backends/profiler/gpu/BUILD:18-31]().
*   **CUPTI Integration**: For NVIDIA hardware, `CuptiTracer` captures driver and runtime API calls, kernel launches, and memory copies (H2D, D2H, D2D) [xla/backends/profiler/gpu/cupti_tracer.cc:112-126]().
*   **XPlane Model**: Profiling data is structured using the `XPlane` model, which allows performance data to be visualized in tools like TensorBoard (XProf) [xla/backends/profiler/gpu/cupti_tracer.cc:69-79]().

### Profiling Component Relationship
The following diagram illustrates how profiling events flow from the hardware driver to the XLA analysis tools.

```mermaid
graph TD
    subgraph "Hardware Layer"
        GPU["NVIDIA/AMD GPU"]
    end

    subgraph "Tracing Layer"
        CUPTI["cupti_interface.h"]
        TRACER["CuptiTracer"]
        COLL["CuptiCollector"]
    end

    subgraph "Data Space"
        XP["XPlane (xplane.pb.h)"]
        LOG["Event Logs"]
    end

    GPU -->|Activity Records| CUPTI
    CUPTI -->|Callbacks| TRACER
    TRACER --> COLL
    COLL -->|Serialize| XP
    XP -->|Visualize| XProf["XProf / TensorBoard"]

    style XP stroke-dasharray: 5 5
```
Sources: [xla/backends/profiler/gpu/cupti_tracer.h:1-20](), [xla/backends/profiler/gpu/BUILD:89-103](), [xla/backends/profiler/gpu/cupti_collector.cc:1-30]()

For details, see [Profiling Infrastructure](#9.2).

## Custom Calls and FFI

The XLA Foreign Function Interface (FFI) provides a type-safe mechanism for executing custom C++ or CUDA kernels as part of an XLA computation.

*   **C API/ABI**: A stable C API (`c_api.h`) ensures compatibility across different compiler versions and toolchains [xla/ffi/api/c_api.h:1-50]().
*   **Type-Safe Bindings**: The `ffi.h` header provides C++ templates for decoding call frames, allowing developers to define handlers with standard C++ types (e.g., `Span<const float>`) instead of raw pointers [xla/ffi/api/api.h:42-57]().
*   **Thunk Integration**: On GPUs, custom calls are executed via the `CustomCallThunk`, which manages the transition between XLA's runtime and the FFI handler [xla/backends/gpu/runtime/custom_call_thunk.cc:150-166]().

### FFI Invocation Flow
This diagram bridges the HLO instruction to the actual C++ handler implementation.

```mermaid
graph LR
    HLO["HloInstruction (kCustomCall)"] -->|Target Name| REG["FfiRegistry"]
    REG -->|Lookup| BUNDLE["XLA_FFI_Handler_Bundle"]
    
    subgraph "FFI Runtime"
        THUNK["CustomCallThunk::Execute"]
        FRAME["ffi::CallFrame"]
        INVOKE["ffi::InvokeHandler"]
    end

    BUNDLE --> THUNK
    THUNK --> FRAME
    FRAME --> INVOKE
    INVOKE -->|Decoded Args| USER["User C++ Handler"]

    style USER stroke-width:4px
```
Sources: [xla/backends/gpu/runtime/custom_call_thunk.cc:150-175](), [xla/ffi/api/api.h:42-60](), [xla/ffi/ffi_api.cc:64-73]()

For details, see [Custom Calls and FFI](#9.3).

## Host Offloading

Host offloading allows XLA to move specific parts of a computation from the accelerator (GPU/TPU) back to the host CPU. This is typically used for operations that are not supported on the accelerator or for memory-intensive tasks that benefit from host-side capacity.

*   **Host Callbacks**: Mechanisms in PjRT (`host_callback.h`) allow the device to signal the host to perform work [xla/pjrt/host_callback.h:1-25]().
*   **Layout Analysis**: The system ensures that data transferred between host and device during offloading maintains consistent memory layouts [xla/tools/xla_compile_lib.cc:63-75]().

For details, see [Host Offloading](#9.4).

## Summary of Tools

| Tool | Primary File | Purpose |
| :--- | :--- | :--- |
| `hlo-opt` | [xla/tools/BUILD:83]() | Run HLO passes for debugging. |
| `xla_compile` | [xla/tools/xla_compile_lib.cc:85]() | AOT compile HLO for specific targets. |
| `device_tracer` | [xla/backends/profiler/gpu/BUILD:19]() | Capture hardware execution traces. |
| `FfiRegistry` | [xla/ffi/ffi_api.cc:40]() | Manage custom call registrations. |
| `CustomCallThunk` | [xla/backends/gpu/runtime/custom_call_thunk.cc:150]() | Execute FFI calls on GPU. |

Sources: [xla/tools/BUILD:1-100](), [xla/backends/profiler/gpu/BUILD:1-50](), [xla/ffi/api/api.h:1-60](), [xla/backends/gpu/runtime/custom_call_thunk.cc:1-160]()

---


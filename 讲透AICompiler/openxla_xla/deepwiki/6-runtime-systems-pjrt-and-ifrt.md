<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 6 Runtime Systems (PjRT and IFRT) · fetched 2026-11-17 -->

# Runtime Systems (PjRT and IFRT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/cpu/nanort/BUILD](xla/backends/cpu/nanort/BUILD)
- [xla/backends/cpu/nanort/ifrt_client.cc](xla/backends/cpu/nanort/ifrt_client.cc)
- [xla/backends/cpu/nanort/ifrt_client.h](xla/backends/cpu/nanort/ifrt_client.h)
- [xla/backends/cpu/nanort/ifrt_client_test.cc](xla/backends/cpu/nanort/ifrt_client_test.cc)
- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/pjrt_c_api_client.h](xla/pjrt/pjrt_c_api_client.h)
- [xla/pjrt/pjrt_client.h](xla/pjrt/pjrt_client.h)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)
- [xla/python/compile_only_ifrt/BUILD](xla/python/compile_only_ifrt/BUILD)
- [xla/python/compile_only_ifrt/client.cc](xla/python/compile_only_ifrt/client.cc)
- [xla/python/compile_only_ifrt/client.h](xla/python/compile_only_ifrt/client.h)
- [xla/python/ifrt/BUILD](xla/python/ifrt/BUILD)
- [xla/python/ifrt/array_impl_test_lib.cc](xla/python/ifrt/array_impl_test_lib.cc)
- [xla/python/ifrt/attribute_map.cc](xla/python/ifrt/attribute_map.cc)
- [xla/python/ifrt/attribute_map.h](xla/python/ifrt/attribute_map.h)
- [xla/python/ifrt/attribute_map_test.cc](xla/python/ifrt/attribute_map_test.cc)
- [xla/python/ifrt/client.h](xla/python/ifrt/client.h)
- [xla/python/ifrt/compiler.h](xla/python/ifrt/compiler.h)
- [xla/python/ifrt/executable_serdes.h](xla/python/ifrt/executable_serdes.h)
- [xla/python/ifrt/memory.cc](xla/python/ifrt/memory.cc)
- [xla/python/ifrt/memory.h](xla/python/ifrt/memory.h)
- [xla/python/ifrt/mock.cc](xla/python/ifrt/mock.cc)
- [xla/python/ifrt/mock.h](xla/python/ifrt/mock.h)
- [xla/python/ifrt/serdes.cc](xla/python/ifrt/serdes.cc)
- [xla/python/ifrt/test_util.cc](xla/python/ifrt/test_util.cc)
- [xla/python/ifrt/test_util.h](xla/python/ifrt/test_util.h)
- [xla/python/ifrt/user_context.cc](xla/python/ifrt/user_context.cc)
- [xla/python/ifrt/user_context.h](xla/python/ifrt/user_context.h)
- [xla/python/ifrt/user_context_registry.cc](xla/python/ifrt/user_context_registry.cc)
- [xla/python/ifrt/user_context_registry.h](xla/python/ifrt/user_context_registry.h)
- [xla/python/ifrt/user_context_registry_test.cc](xla/python/ifrt/user_context_registry_test.cc)
- [xla/python/ifrt/user_context_status_util.cc](xla/python/ifrt/user_context_status_util.cc)
- [xla/python/ifrt/user_context_status_util.h](xla/python/ifrt/user_context_status_util.h)
- [xla/python/ifrt/user_context_status_util_test.cc](xla/python/ifrt/user_context_status_util_test.cc)
- [xla/python/ifrt/user_context_test.cc](xla/python/ifrt/user_context_test.cc)
- [xla/python/ifrt/user_context_test_util.h](xla/python/ifrt/user_context_test_util.h)
- [xla/python/ifrt/value.h](xla/python/ifrt/value.h)
- [xla/python/ifrt_proxy/client/array.h](xla/python/ifrt_proxy/client/array.h)
- [xla/python/ifrt_proxy/client/client.h](xla/python/ifrt_proxy/client/client.h)
- [xla/python/ifrt_proxy/client/compiler.h](xla/python/ifrt_proxy/client/compiler.h)
- [xla/python/ifrt_proxy/contrib/pathways/BUILD](xla/python/ifrt_proxy/contrib/pathways/BUILD)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto](xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc)
- [xla/python/ifrt_proxy/integration_tests/array_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/array_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/client_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/client_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/executable_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/executable_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/remap_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/remap_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/scoped_pjrt_cpu_via_proxy.h](xla/python/ifrt_proxy/integration_tests/scoped_pjrt_cpu_via_proxy.h)
- [xla/python/pjrt_ifrt/BUILD](xla/python/pjrt_ifrt/BUILD)
- [xla/python/pjrt_ifrt/basic_string_array.cc](xla/python/pjrt_ifrt/basic_string_array.cc)
- [xla/python/pjrt_ifrt/basic_string_array.h](xla/python/pjrt_ifrt/basic_string_array.h)
- [xla/python/pjrt_ifrt/basic_string_array_test.cc](xla/python/pjrt_ifrt/basic_string_array_test.cc)
- [xla/python/pjrt_ifrt/executable_metadata.proto](xla/python/pjrt_ifrt/executable_metadata.proto)
- [xla/python/pjrt_ifrt/pjrt_array.cc](xla/python/pjrt_ifrt/pjrt_array.cc)
- [xla/python/pjrt_ifrt/pjrt_array.h](xla/python/pjrt_ifrt/pjrt_array.h)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc)
- [xla/python/pjrt_ifrt/pjrt_client.cc](xla/python/pjrt_ifrt/pjrt_client.cc)
- [xla/python/pjrt_ifrt/pjrt_client.h](xla/python/pjrt_ifrt/pjrt_client.h)
- [xla/python/pjrt_ifrt/pjrt_compiler.cc](xla/python/pjrt_ifrt/pjrt_compiler.cc)
- [xla/python/pjrt_ifrt/pjrt_compiler.h](xla/python/pjrt_ifrt/pjrt_compiler.h)
- [xla/python/pjrt_ifrt/pjrt_executable.cc](xla/python/pjrt_ifrt/pjrt_executable.cc)
- [xla/python/pjrt_ifrt/pjrt_executable.h](xla/python/pjrt_ifrt/pjrt_executable.h)
- [xla/python/pjrt_ifrt/pjrt_memory.cc](xla/python/pjrt_ifrt/pjrt_memory.cc)
- [xla/python/pjrt_ifrt/pjrt_tuple.cc](xla/python/pjrt_ifrt/pjrt_tuple.cc)
- [xla/python/pjrt_ifrt/pjrt_tuple.h](xla/python/pjrt_ifrt/pjrt_tuple.h)
- [xla/python/pjrt_ifrt/xla_compiler.h](xla/python/pjrt_ifrt/xla_compiler.h)
- [xla/python/pjrt_ifrt/xla_executable_impl_test_lib.cc](xla/python/pjrt_ifrt/xla_executable_impl_test_lib.cc)
- [xla/python/version.h](xla/python/version.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the **PjRT (Portable Runtime)** and **IFRT (Interim Framework Runtime)** abstractions. These layers provide unified, framework-agnostic interfaces for executing compiled XLA programs across diverse hardware backends (GPU, CPU, TPU). They decouple frontends like JAX, PyTorch, and TensorFlow from backend-specific execution details, enabling portability and distributed scalability.

For detailed technical implementation details, see the child pages:
- [PjRT StreamExecutor Client](#6.1) — Common functionality for StreamExecutor-based implementations.
- [TFRT GPU Client](#6.2) — Asynchronous GPU operations using the TFRT event system.
- [CPU PjRT Client](#6.3) — Buffer management and execution scheduling for CPU.
- [Cross-Host Communication](#6.4) — Distributed collectives and multi-host coordination.
- [PjRT C API and Plugin System](#6.5) — Stable C ABI for hardware vendor plugins.
- [IFRT and Python Bindings](#6.6) — High-level ML runtime API and Python integration.

**Sources:** [xla/pjrt/pjrt_client.h:1-50](), [xla/python/ifrt/client.h:1-50]()

## System Architecture Overview

The runtime system is structured to bridge the gap between high-level framework requests and low-level hardware execution.

```mermaid
graph TB
    subgraph "Frontend & Bindings"
        Python["Python (JAX/IFRT)"]
        Nanobind["Nanobind Bindings"]
        PJRT_C_API["PjRT C API"]
    end
    
    subgraph "Runtime Abstractions"
        IFRT["IFRT (Framework Runtime)"]
        PjRtClient["PjRtClient (Portable Runtime)"]
    end
    
    subgraph "Client Implementations"
        PjRtSEClient["PjRtStreamExecutorClient"]
        PjRtCpuClient["PjRtCpuClient"]
        TfrtGpuClient["TfrtGpuClient"]
    end
    
    subgraph "Hardware Layer"
        SE["StreamExecutor"]
        TFRT["TFRT GPU Runtime"]
        CpuRuntime["CPU Runtime (Thunks)"]
    end

    Python --> Nanobind
    Nanobind --> IFRT
    IFRT --> PjRtClient
    PJRT_C_API --> PjRtClient
    
    PjRtClient --> PjRtSEClient
    PjRtClient --> PjRtCpuClient
    PjRtClient --> TfrtGpuClient
    
    PjRtSEClient --> SE
    TfrtGpuClient --> TFRT
    PjRtCpuClient --> CpuRuntime
```

**Sources:** [xla/pjrt/pjrt_client.h:62-100](), [xla/python/pjrt_ifrt/pjrt_client.h:30-60]()

## Core Runtime Entities

The following table maps the logical runtime concepts to their primary C++ class representations.

| Concept | PjRT Entity | IFRT Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Runtime Entry** | `PjRtClient` | `ifrt::Client` | Entry point for compilation and device management. |
| **Memory Buffer** | `PjRtBuffer` | `ifrt::Array` | Represents data on a device; manages lifecycle and ready states. |
| **Compiled Code** | `PjRtExecutable` | `ifrt::Executable` | A compiled program ready to be loaded or executed. |
| **Physical Unit** | `PjRtDevice` | `ifrt::Device` | Represents a hardware accelerator or CPU core. |
| **Address Space** | `PjRtMemorySpace` | `ifrt::MemorySpace` | Represents specific memory tiers (e.g., HBM, Pinned Host). |

**Sources:** [xla/pjrt/pjrt_client.h:127-146](), [xla/python/ifrt/client.h:25-80](), [xla/pjrt/pjrt_executable.h:1-50]()

## Client Hierarchy and Implementation

XLA provides several specialized client implementations based on the target hardware and execution model.

### PjRT Client Implementations
*   **PjRtStreamExecutorClient**: A base class for clients using the `StreamExecutor` abstraction. It handles multi-stream execution (compute, H2D, D2H) and uses `BufferSequencingEvent` for synchronization. For details, see [PjRT StreamExecutor Client](#6.1).
*   **TfrtGpuClient**: The modern GPU client that leverages the TensorFlow Runtime (TFRT) for asynchronous execution via `AsyncValue`. For details, see [TFRT GPU Client](#6.2).
*   **PjRtCpuClient**: A specialized client for host execution, managing its own thread pools and memory allocation via `CpuDeviceMemory::Allocator`. For details, see [CPU PjRT Client](#6.3).

**Sources:** [xla/pjrt/pjrt_stream_executor_client.h:92-110](), [xla/pjrt/cpu/cpu_client.h:86-110](), [xla/pjrt/gpu/se_gpu_pjrt_client.h:53-80]()

### IFRT (Interim Framework Runtime)
IFRT provides a higher-level abstraction than PjRT, specifically designed for framework needs like multi-device sharding and distributed arrays. It often wraps a `PjRtClient` implementation. For details, see [IFRT and Python Bindings](#6.6).

## Distributed Coordination and Collectives

For multi-node and multi-device execution, the runtime systems provide:
*   **Distributed Key-Value Store**: Used for bootstrapping and exchanging rendezvous information (e.g., NCCL Clique IDs).
*   **GPU Collectives**: Integration with NCCL/RCCL for operations like `AllReduce` and `AllGather`.
*   **CPU Collectives**: Host-based implementations for distributed CPU workloads.

For details, see [Cross-Host Communication](#6.4).

**Sources:** [xla/pjrt/distributed/key_value_store_interface.h:1-50](), [xla/pjrt/gpu/se_gpu_pjrt_client.cc:49-60]()

## Plugin System and C API

The PjRT C API allows third-party hardware vendors to implement XLA support without modifying the core XLA repository.
*   **Stable ABI**: Ensures compatibility between the XLA framework and external plugins.
*   **PjRtCApiClient**: A C++ wrapper that consumes these C-based plugins and exposes them as standard `PjRtClient` objects.

For details, see [PjRT C API and Plugin System](#6.5).

**Sources:** [xla/pjrt/pjrt_c_api_client.h:1-61](), [xla/pjrt/pjrt_abi_version.h:1-25]()

## Buffer Lifecycle and Memory Management

Runtime buffers transition through several states to enable asynchronous execution without host-side stalls.

```mermaid
graph LR
    subgraph "Buffer States"
        Allocated["Allocated (Raw Memory)"]
        Definition["Definition (Linearizing/Transferring)"]
        Ready["Ready (Compute Complete)"]
        Donated["Donated/Released"]
    end

    Allocated -->|"LinearizeInto()"| Definition
    Definition -->|"Ready Event Signal"| Ready
    Ready -->|"Execute(Donation)"| Donated
```

*   **`TrackedDeviceBuffer`**: Tracks when a buffer is valid on a specific stream.
*   **`AsyncValue`**: Used in modern clients to represent values that will be available in the future.
*   **`PjRtMemorySpace`**: Categorizes memory (e.g., `PinnedHostMemorySpace` vs `StreamExecutorGpuHbmMemorySpace`).

**Sources:** [xla/pjrt/tracked_device_buffer.h:1-60](), [xla/pjrt/common_pjrt_client.h:145-170](), [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc:127-145]()

---


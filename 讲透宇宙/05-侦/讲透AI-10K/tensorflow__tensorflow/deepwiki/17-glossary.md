<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/BUILD](tensorflow/BUILD)
- [tensorflow/compiler/jit/ops/BUILD](tensorflow/compiler/jit/ops/BUILD)
- [tensorflow/core/platform/casts.h](tensorflow/core/platform/casts.h)
- [tensorflow/core/platform/ram_file_system.h](tensorflow/core/platform/ram_file_system.h)
- [tensorflow/core/platform/ram_file_system_test.py](tensorflow/core/platform/ram_file_system_test.py)
- [tensorflow/core/public/version.h](tensorflow/core/public/version.h)
- [tensorflow/python/BUILD](tensorflow/python/BUILD)
- [tensorflow/python/__init__.py](tensorflow/python/__init__.py)
- [tensorflow/python/compat/compat.py](tensorflow/python/compat/compat.py)
- [tensorflow/python/keras/__init__.py](tensorflow/python/keras/__init__.py)
- [tensorflow/python/keras/activations.py](tensorflow/python/keras/activations.py)
- [tensorflow/python/keras/backend_config.py](tensorflow/python/keras/backend_config.py)
- [tensorflow/python/keras/mixed_precision/policy.py](tensorflow/python/keras/mixed_precision/policy.py)
- [tensorflow/python/keras/utils/data_utils.py](tensorflow/python/keras/utils/data_utils.py)
- [tensorflow/python/keras/utils/io_utils.py](tensorflow/python/keras/utils/io_utils.py)
- [tensorflow/python/modules_with_exports.py](tensorflow/python/modules_with_exports.py)
- [tensorflow/python/ops/BUILD](tensorflow/python/ops/BUILD)
- [tensorflow/python/ops/gradients_impl.py](tensorflow/python/ops/gradients_impl.py)
- [tensorflow/python/ops/state_ops.py](tensorflow/python/ops/state_ops.py)
- [tensorflow/python/saved_model/registration/tf_registration_test.py](tensorflow/python/saved_model/registration/tf_registration_test.py)
- [tensorflow/python/tools/api/generator/doc_srcs.py](tensorflow/python/tools/api/generator/doc_srcs.py)
- [tensorflow/python/tpu/ops/tpu_ops.py](tensorflow/python/tpu/ops/tpu_ops.py)
- [tensorflow/python/training/experimental/mixed_precision.py](tensorflow/python/training/experimental/mixed_precision.py)
- [tensorflow/python/training/experimental/mixed_precision_test.py](tensorflow/python/training/experimental/mixed_precision_test.py)
- [tensorflow/tensorflow.bzl](tensorflow/tensorflow.bzl)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.mixed_precision.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.mixed_precision.pbtxt)
- [third_party/xla/third_party/tsl/tsl/platform/BUILD](third_party/xla/third_party/tsl/tsl/platform/BUILD)
- [third_party/xla/third_party/tsl/tsl/platform/blocking_counter.h](third_party/xla/third_party/tsl/tsl/platform/blocking_counter.h)
- [third_party/xla/third_party/tsl/tsl/platform/casts.h](third_party/xla/third_party/tsl/tsl/platform/casts.h)
- [third_party/xla/third_party/tsl/tsl/platform/random.cc](third_party/xla/third_party/tsl/tsl/platform/random.cc)
- [third_party/xla/third_party/tsl/tsl/platform/refcount.h](third_party/xla/third_party/tsl/tsl/platform/refcount.h)
- [third_party/xla/third_party/tsl/tsl/platform/unbounded_work_queue_test.cc](third_party/xla/third_party/tsl/tsl/platform/unbounded_work_queue_test.cc)
- [third_party/xla/xla/backends/gpu/runtime/command_buffer_conversion_pass.cc](third_party/xla/xla/backends/gpu/runtime/command_buffer_conversion_pass.cc)
- [third_party/xla/xla/backends/gpu/runtime/command_buffer_conversion_pass.h](third_party/xla/xla/backends/gpu/runtime/command_buffer_conversion_pass.h)
- [third_party/xla/xla/backends/gpu/runtime/command_buffer_conversion_pass_test.cc](third_party/xla/xla/backends/gpu/runtime/command_buffer_conversion_pass_test.cc)
- [third_party/xla/xla/backends/gpu/runtime/thunk_pass_pipeline.cc](third_party/xla/xla/backends/gpu/runtime/thunk_pass_pipeline.cc)
- [third_party/xla/xla/backends/gpu/runtime/thunk_pass_pipeline.h](third_party/xla/xla/backends/gpu/runtime/thunk_pass_pipeline.h)
- [third_party/xla/xla/backends/gpu/runtime/thunk_pass_pipeline_test.cc](third_party/xla/xla/backends/gpu/runtime/thunk_pass_pipeline_test.cc)
- [third_party/xla/xla/debug_options_flags.cc](third_party/xla/xla/debug_options_flags.cc)
- [third_party/xla/xla/debug_options_flags.h](third_party/xla/xla/debug_options_flags.h)
- [third_party/xla/xla/debug_options_flags_test.cc](third_party/xla/xla/debug_options_flags_test.cc)
- [third_party/xla/xla/debug_options_parsers.cc](third_party/xla/xla/debug_options_parsers.cc)
- [third_party/xla/xla/debug_options_parsers.h](third_party/xla/xla/debug_options_parsers.h)
- [third_party/xla/xla/debug_options_parsers_test.cc](third_party/xla/xla/debug_options_parsers_test.cc)
- [third_party/xla/xla/service/compiled_module.h](third_party/xla/xla/service/compiled_module.h)
- [third_party/xla/xla/service/gpu/BUILD](third_party/xla/xla/service/gpu/BUILD)
- [third_party/xla/xla/service/gpu/amdgpu_compiler.cc](third_party/xla/xla/service/gpu/amdgpu_compiler.cc)
- [third_party/xla/xla/service/gpu/amdgpu_compiler.h](third_party/xla/xla/service/gpu/amdgpu_compiler.h)
- [third_party/xla/xla/service/gpu/gpu_aot_compilation_result.cc](third_party/xla/xla/service/gpu/gpu_aot_compilation_result.cc)
- [third_party/xla/xla/service/gpu/gpu_aot_compilation_result.h](third_party/xla/xla/service/gpu/gpu_aot_compilation_result.h)
- [third_party/xla/xla/service/gpu/gpu_aot_compilation_result_test.cc](third_party/xla/xla/service/gpu/gpu_aot_compilation_result_test.cc)
- [third_party/xla/xla/service/gpu/gpu_aot_compilation_test.cc](third_party/xla/xla/service/gpu/gpu_aot_compilation_test.cc)
- [third_party/xla/xla/service/gpu/gpu_compiler.cc](third_party/xla/xla/service/gpu/gpu_compiler.cc)
- [third_party/xla/xla/service/gpu/gpu_compiler.h](third_party/xla/xla/service/gpu/gpu_compiler.h)
- [third_party/xla/xla/service/gpu/gpu_compiler_test.cc](third_party/xla/xla/service/gpu/gpu_compiler_test.cc)
- [third_party/xla/xla/service/gpu/gpu_executable.cc](third_party/xla/xla/service/gpu/gpu_executable.cc)
- [third_party/xla/xla/service/gpu/gpu_executable.h](third_party/xla/xla/service/gpu/gpu_executable.h)
- [third_party/xla/xla/service/gpu/gpu_executable.proto](third_party/xla/xla/service/gpu/gpu_executable.proto)
- [third_party/xla/xla/service/gpu/gpu_executable_test.cc](third_party/xla/xla/service/gpu/gpu_executable_test.cc)
- [third_party/xla/xla/service/gpu/nvptx_compiler.cc](third_party/xla/xla/service/gpu/nvptx_compiler.cc)
- [third_party/xla/xla/service/gpu/nvptx_compiler.h](third_party/xla/xla/service/gpu/nvptx_compiler.h)
- [third_party/xla/xla/service/gpu/ptx_compilation_test.cc](third_party/xla/xla/service/gpu/ptx_compilation_test.cc)
- [third_party/xla/xla/service/mock_compiled_module.h](third_party/xla/xla/service/mock_compiled_module.h)
- [third_party/xla/xla/stream_executor/cuda/cubin_or_ptx_image.h](third_party/xla/xla/stream_executor/cuda/cubin_or_ptx_image.h)
- [third_party/xla/xla/stream_executor/cuda/ptx_compilation_method.h](third_party/xla/xla/stream_executor/cuda/ptx_compilation_method.h)
- [third_party/xla/xla/stream_executor/cuda/ptx_linking_method.h](third_party/xla/xla/stream_executor/cuda/ptx_linking_method.h)
- [third_party/xla/xla/stream_executor/cuda/subprocess_compilation_no_fakes_test.cc](third_party/xla/xla/stream_executor/cuda/subprocess_compilation_no_fakes_test.cc)
- [third_party/xla/xla/tsl/framework/device_id_manager.cc](third_party/xla/xla/tsl/framework/device_id_manager.cc)
- [third_party/xla/xla/tsl/platform/BUILD](third_party/xla/xla/tsl/platform/BUILD)
- [third_party/xla/xla/tsl/platform/cloud/BUILD](third_party/xla/xla/tsl/platform/cloud/BUILD)
- [third_party/xla/xla/tsl/platform/cloud/auth_provider.h](third_party/xla/xla/tsl/platform/cloud/auth_provider.h)
- [third_party/xla/xla/tsl/platform/cloud/compute_engine_metadata_client.h](third_party/xla/xla/tsl/platform/cloud/compute_engine_metadata_client.h)
- [third_party/xla/xla/tsl/platform/cloud/compute_engine_metadata_client_test.cc](third_party/xla/xla/tsl/platform/cloud/compute_engine_metadata_client_test.cc)
- [third_party/xla/xla/tsl/platform/cloud/compute_engine_zone_provider.h](third_party/xla/xla/tsl/platform/cloud/compute_engine_zone_provider.h)
- [third_party/xla/xla/tsl/platform/cloud/compute_engine_zone_provider_test.cc](third_party/xla/xla/tsl/platform/cloud/compute_engine_zone_provider_test.cc)
- [third_party/xla/xla/tsl/platform/cloud/curl_http_request.cc](third_party/xla/xla/tsl/platform/cloud/curl_http_request.cc)
- [third_party/xla/xla/tsl/platform/cloud/curl_http_request.h](third_party/xla/xla/tsl/platform/cloud/curl_http_request.h)
- [third_party/xla/xla/tsl/platform/cloud/curl_http_request_test.cc](third_party/xla/xla/tsl/platform/cloud/curl_http_request_test.cc)
- [third_party/xla/xla/tsl/platform/cloud/gcs_file_system.cc](third_party/xla/xla/tsl/platform/cloud/gcs_file_system.cc)
- [third_party/xla/xla/tsl/platform/cloud/gcs_file_system.h](third_party/xla/xla/tsl/platform/cloud/gcs_file_system.h)
- [third_party/xla/xla/tsl/platform/cloud/gcs_file_system_test.cc](third_party/xla/xla/tsl/platform/cloud/gcs_file_system_test.cc)
- [third_party/xla/xla/tsl/platform/cloud/google_auth_provider.cc](third_party/xla/xla/tsl/platform/cloud/google_auth_provider.cc)
- [third_party/xla/xla/tsl/platform/cloud/google_auth_provider_test.cc](third_party/xla/xla/tsl/platform/cloud/google_auth_provider_test.cc)
- [third_party/xla/xla/tsl/platform/cloud/http_request_fake.h](third_party/xla/xla/tsl/platform/cloud/http_request_fake.h)
- [third_party/xla/xla/tsl/platform/cloud/oauth_client.cc](third_party/xla/xla/tsl/platform/cloud/oauth_client.cc)
- [third_party/xla/xla/tsl/platform/cloud/time_util.cc](third_party/xla/xla/tsl/platform/cloud/time_util.cc)
- [third_party/xla/xla/tsl/platform/cloud/zone_provider.h](third_party/xla/xla/tsl/platform/cloud/zone_provider.h)
- [third_party/xla/xla/tsl/platform/default/BUILD](third_party/xla/xla/tsl/platform/default/BUILD)
- [third_party/xla/xla/tsl/platform/default/env.cc](third_party/xla/xla/tsl/platform/default/env.cc)
- [third_party/xla/xla/tsl/platform/default/env_time.cc](third_party/xla/xla/tsl/platform/default/env_time.cc)
- [third_party/xla/xla/tsl/platform/default/human_readable_json.cc](third_party/xla/xla/tsl/platform/default/human_readable_json.cc)
- [third_party/xla/xla/tsl/platform/default/posix_file_system.cc](third_party/xla/xla/tsl/platform/default/posix_file_system.cc)
- [third_party/xla/xla/tsl/platform/default/posix_file_system.h](third_party/xla/xla/tsl/platform/default/posix_file_system.h)
- [third_party/xla/xla/tsl/platform/default/subprocess.cc](third_party/xla/xla/tsl/platform/default/subprocess.cc)
- [third_party/xla/xla/tsl/platform/default/subprocess.h](third_party/xla/xla/tsl/platform/default/subprocess.h)
- [third_party/xla/xla/tsl/platform/env.cc](third_party/xla/xla/tsl/platform/env.cc)
- [third_party/xla/xla/tsl/platform/env.h](third_party/xla/xla/tsl/platform/env.h)
- [third_party/xla/xla/tsl/platform/env_test.cc](third_party/xla/xla/tsl/platform/env_test.cc)
- [third_party/xla/xla/tsl/platform/errors.cc](third_party/xla/xla/tsl/platform/errors.cc)
- [third_party/xla/xla/tsl/platform/errors.h](third_party/xla/xla/tsl/platform/errors.h)
- [third_party/xla/xla/tsl/platform/errors_test.cc](third_party/xla/xla/tsl/platform/errors_test.cc)
- [third_party/xla/xla/tsl/platform/file_system.cc](third_party/xla/xla/tsl/platform/file_system.cc)
- [third_party/xla/xla/tsl/platform/file_system.h](third_party/xla/xla/tsl/platform/file_system.h)
- [third_party/xla/xla/tsl/platform/ram_file_system.h](third_party/xla/xla/tsl/platform/ram_file_system.h)
- [third_party/xla/xla/tsl/platform/ram_file_system_test.cc](third_party/xla/xla/tsl/platform/ram_file_system_test.cc)
- [third_party/xla/xla/tsl/platform/status_matchers.h](third_party/xla/xla/tsl/platform/status_matchers.h)
- [third_party/xla/xla/tsl/platform/status_test.cc](third_party/xla/xla/tsl/platform/status_test.cc)
- [third_party/xla/xla/tsl/platform/subprocess_test.cc](third_party/xla/xla/tsl/platform/subprocess_test.cc)
- [third_party/xla/xla/tsl/platform/testdata/BUILD](third_party/xla/xla/tsl/platform/testdata/BUILD)
- [third_party/xla/xla/tsl/platform/testdata/test_crash.cc](third_party/xla/xla/tsl/platform/testdata/test_crash.cc)
- [third_party/xla/xla/tsl/platform/testdata/test_getenv.cc](third_party/xla/xla/tsl/platform/testdata/test_getenv.cc)
- [third_party/xla/xla/tsl/platform/testdata/test_pwd.cc](third_party/xla/xla/tsl/platform/testdata/test_pwd.cc)
- [third_party/xla/xla/tsl/platform/windows/BUILD](third_party/xla/xla/tsl/platform/windows/BUILD)
- [third_party/xla/xla/tsl/platform/windows/env.cc](third_party/xla/xla/tsl/platform/windows/env.cc)
- [third_party/xla/xla/tsl/platform/windows/subprocess.h](third_party/xla/xla/tsl/platform/windows/subprocess.h)
- [third_party/xla/xla/tsl/platform/windows/windows_file_system.cc](third_party/xla/xla/tsl/platform/windows/windows_file_system.cc)
- [third_party/xla/xla/tsl/platform/windows/windows_file_system.h](third_party/xla/xla/tsl/platform/windows/windows_file_system.h)
- [third_party/xla/xla/xla.proto](third_party/xla/xla/xla.proto)

</details>



This glossary defines technical terms, architectural components, and jargon specific to the TensorFlow and XLA codebase. It serves as a reference for engineers to map domain concepts to their implementations in the repository.

---

## Core Framework Concepts

### GraphDef
The serialized representation of a TensorFlow computation graph. It describes the structure of computations as a list of nodes (operations) and their connectivity.
- **Implementation**: Defined in `graph.proto` and versioned in `tensorflow/core/public/version.h`, which defines `TF_GRAPH_DEF_VERSION` indicating the current schema version [tensorflow/core/public/version.h:24-96]().
- Graphs carry producer and min_consumer version fields to ensure deserialization compatibility and to mark deprecated consumers.
- Backward and forward compatibility is enforced using these versions during graph loading.

### Forward Compatibility
A mechanism allowing older TensorFlow binaries (consumers) to safely consume serialized graphs or models produced by newer TensorFlow versions (producers).
- Forward compatibility checks are performed using the Python function `compat.forward_compatible(year, month, day)`.
- This function leverages a forward compatibility horizon date beyond which binaries must be updated.
- The horizon date and logic are maintained internally and can be overridden for testing via a context manager `forward_compatibility_horizon`.
- Typical use case: gating new op implementations based on forward compatibility to avoid breaking older consumers [tensorflow/python/compat/compat.py:30-130]().
  
---

## XLA (Accelerated Linear Algebra) Jargon

### HLO (High-Level Optimizer) IR
The intermediate representation used by the XLA compiler, representing computations at a high level.
- Core HLO entities: `HloInstruction`, `HloComputation`, `HloModule`.
- Defined via protobuf in `xla/xla.proto` and further specified in `hlo.proto`.
- Contains operations with opcodes like convolution, dot, custom calls.
- Supports various backend-specific debug and feature flags [third_party/xla/xla/xla.proto:64-165]().
  
### Thunk
An abstraction for a runtime executable unit on a device (e.g., a GPU kernel launch or collective operation).
- Thunks encapsulate specific GPU commands or sequences.
- Base C++ class: `xla::gpu::Thunk` [third_party/xla/xla/service/gpu/gpu_compiler.cc:73]() and related executor `ThunkExecutor`.
- Thunks have typed command buffer commands like `FUSION`, `CUBLAS`, `CUDNN`, `COLLECTIVES`, `WHILE`, and `CUSTOM_CALL`.
- Thunks enable deferred execution and optimizations like command buffering.

### PJRT (Platform-Independent Runtime)
The interface abstraction enabling XLA to target multiple hardware backends using a unified client API.
- Provides device resource management, compilation, and execution facilities.
- The base interface is `xla::PjRtClient`.
- Implementations include CPU client and GPU client (`xla::StreamExecutorGpuClient`) [third_party/xla/xla/pjrt/pjrt_client.h](), [third_party/xla/xla/pjrt/gpu/se_gpu_pjrt_client.cc:100-120]().

### Shardy
A system focused on sharding propagation and partitioning of computation graphs for distributed execution.
- Manages how data and computation shards are placed and communicated across devices.
- Integrated in GPU PJRT client for multi-device execution [third_party/xla/xla/pjrt/gpu/se_gpu_pjrt_client.cc:65-70]().

---

## Compiler Infrastructure

### StableHLO
A standardized and stable version of the HLO dialect designed for interoperability between frameworks and compiler toolchains.
- Acts as a shared intermediate representation with backwards-compatible semantics.
- Used in MLIR-based compilation passes for bridging TensorFlow to XLA [tensorflow/python/BUILD:163]().

### TFRT (TensorFlow Runtime)
A modern, asynchronous, and extensible runtime for TensorFlow execution, designed to supersede legacy graph executors.
- Used notably in SavedModel runtime and TFRT-based graph execution paths.
- Provides kernels and scheduling optimized for ML workloads [third_party/xla/xla/pjrt/BUILD:18]().
  
---

## Data Flow & Architecture Diagrams

### XLA GPU Compilation and Execution Flow

This diagram depicts how TensorFlow computations expressed in high-level terms (Natural Language Space) map onto specific code entities in the `xla::gpu` namespace.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HLO Module"]
        B["Optimization Passes"]
        C["Buffer Assignment"]
        D["Code Generation"]
        E["Runtime Execution"]
    end

    subgraph "Code Entity Space"
        A1["xla::HloModule"]
        B1["xla::gpu::GpuCompiler"]
        C1["xla::BufferAssignment"]
        D1["xla::gpu::Thunk"]
        E1["xla::gpu::ThunkExecutor"]
        F1["xla::gpu::GpuExecutable"]
    end

    A -- "Defined in protobuf and IR" --> A1
    B -- "Performed by compiler passes" --> B1
    C -- "Assigns offsets to buffers" --> C1
    D -- "Generates device-specific kernels and thunks" --> D1
    F1 -- "Manages executable lifecycle" --> E1
    E -- "Managed by GpuExecutable" --> F1
```

**Explanation:**
- The `HloModule` represents the graph input.
- `GpuCompiler` orchestrates optimization passes and code generation for the GPU backend.
- `BufferAssignment` computes memory layout and buffer locations.
- `Thunk` objects represent GPU commands (kernel launches, library calls).
- `ThunkExecutor` orchestrates the runtime execution of thunks.
- `GpuExecutable` provides an interface to execute compiled GPU code by invoking the thunk executor.

Sources: [third_party/xla/xla/service/gpu/gpu_compiler.cc:16-134](), [third_party/xla/xla/service/gpu/gpu_executable.h]()

---

### PJRT Client Architecture

This diagram illustrates how the PJRT abstraction separates device-agnostic client interface from device-specific implementations.

```mermaid
graph LR
    subgraph "Client Interface"
        API["xla::PjRtClient"]
    end

    subgraph "Implementations"
        CPU["xla::CpuClient"]
        GPU["xla::StreamExecutorGpuClient"]
    end

    subgraph "Platform Backends"
        SE["xla::StreamExecutor"]    
        TP["ThreadPool"]
    end

    API --> CPU
    API --> GPU
    CPU --> TP
    GPU --> SE
```

**Explanation:**
- `PjRtClient` defines the unified API for compilation and execution across hardware types.
- CPU and GPU clients implement this interface respectively using appropriate resources.
- GPU client utilizes StreamExecutor as the hardware abstraction layer.
- CPU client relies on a thread pool for parallel execution.

Sources: [third_party/xla/xla/pjrt/pjrt_client.h](), [third_party/xla/xla/pjrt/gpu/se_gpu_pjrt_client.cc:95-115]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Autotuner** | System that searches for optimal GPU kernel configurations for operations like GEMM or convolution to improve performance. | `xla::gpu::GpuCompiler` [third_party/xla/xla/service/gpu/gpu_compiler.cc:60-62]() |
| **BFC Allocator** | GPU memory allocator using "Best-Fit with Coalescing" to reduce fragmentation; used in TensorFlow's GPU memory management. | Referenced in memory management and GPU integration code (not explicitly shown above). |
| **Command Buffer** | GPU feature to batch multiple kernel launches and calls into a single submission; reduces runtime overhead. | Enum `xla::DebugOptions::CommandBufferCmdType` [third_party/xla/xla/xla.proto:84-100]() |
| **Custom Call** | An HLO instruction for user-defined operations outside standard XLA op set; can invoke custom kernels or external functions. | `xla::DebugOptions::CUSTOM_CALL` [third_party/xla/xla/xla.proto:92]() |
| **Fusion** | Optimization combining multiple HLO instructions into one GPU kernel to lower memory traffic. | Example: `GemmFusion` [third_party/xla/xla/service/gpu/gpu_compiler.cc:121]() |
| **Infeed/Outfeed** | Communication mechanisms streaming data into and out of devices during computation. | Typical in CPU/XLA pipeline, see tf.data for data ingestion (not detailed here). |
| **Layout** | Memory layout of tensor data (dimension ordering, strides), affecting kernel behavior and efficiency. | Handled in buffer assignment & GPU compiler backend [third_party/xla/xla/service/gpu/gpu_compiler.cc:127]() |
| **SPMD** | Single Program, Multiple Data model allowing parallel execution of the same program on distributed devices with different data shards. | Mentioned in DebugOptions and backend configs [third_party/xla/xla/xla.proto:174]() |

Sources: [tensorflow/core/public/version.h:24-96](), [tensorflow/python/compat/compat.py:30-130](), [third_party/xla/xla/xla.proto:64-174](), [third_party/xla/xla/service/gpu/gpu_compiler.cc:60-134](), [third_party/xla/xla/pjrt/gpu/se_gpu_pjrt_client.cc:65-120]()

---

This page consolidates and clarifies key concepts for onboarding engineers navigating the TensorFlow and XLA codebases, linking natural language terms to concrete code locations and implementation details.
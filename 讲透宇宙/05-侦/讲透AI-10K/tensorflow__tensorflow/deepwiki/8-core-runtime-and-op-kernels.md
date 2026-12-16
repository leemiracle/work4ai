<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 8 Core Runtime and Op Kernels · fetched 2026-11-19 -->

# Core Runtime and Op Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/core/common_runtime/BUILD](tensorflow/core/common_runtime/BUILD)
- [tensorflow/core/common_runtime/device_mgr_test.cc](tensorflow/core/common_runtime/device_mgr_test.cc)
- [tensorflow/core/common_runtime/device_resolver_local.cc](tensorflow/core/common_runtime/device_resolver_local.cc)
- [tensorflow/core/common_runtime/device_resolver_local.h](tensorflow/core/common_runtime/device_resolver_local.h)
- [tensorflow/core/common_runtime/device_set_test.cc](tensorflow/core/common_runtime/device_set_test.cc)
- [tensorflow/core/common_runtime/direct_session.cc](tensorflow/core/common_runtime/direct_session.cc)
- [tensorflow/core/common_runtime/direct_session.h](tensorflow/core/common_runtime/direct_session.h)
- [tensorflow/core/common_runtime/direct_session_test.cc](tensorflow/core/common_runtime/direct_session_test.cc)
- [tensorflow/core/common_runtime/direct_session_with_tracking_alloc_test.cc](tensorflow/core/common_runtime/direct_session_with_tracking_alloc_test.cc)
- [tensorflow/core/common_runtime/dynamic_device_mgr_test.cc](tensorflow/core/common_runtime/dynamic_device_mgr_test.cc)
- [tensorflow/core/common_runtime/lower_while_op_test.cc](tensorflow/core/common_runtime/lower_while_op_test.cc)
- [tensorflow/core/common_runtime/replicate_constants_pass.cc](tensorflow/core/common_runtime/replicate_constants_pass.cc)
- [tensorflow/core/common_runtime/replicate_constants_pass.h](tensorflow/core/common_runtime/replicate_constants_pass.h)
- [tensorflow/core/common_runtime/replicate_constants_pass_test.cc](tensorflow/core/common_runtime/replicate_constants_pass_test.cc)
- [tensorflow/core/config/BUILD](tensorflow/core/config/BUILD)
- [tensorflow/core/config/__init__.py](tensorflow/core/config/__init__.py)
- [tensorflow/core/config/flag_defs.cc](tensorflow/core/config/flag_defs.cc)
- [tensorflow/core/config/flag_defs.h](tensorflow/core/config/flag_defs.h)
- [tensorflow/core/config/flags.cc](tensorflow/core/config/flags.cc)
- [tensorflow/core/config/flags.h](tensorflow/core/config/flags.h)
- [tensorflow/core/config/flags.py](tensorflow/core/config/flags.py)
- [tensorflow/core/config/flags_api_wrapper.cc](tensorflow/core/config/flags_api_wrapper.cc)
- [tensorflow/core/config/flags_test.cc](tensorflow/core/config/flags_test.cc)
- [tensorflow/core/config/flags_test.py](tensorflow/core/config/flags_test.py)
- [tensorflow/core/kernels/BUILD](tensorflow/core/kernels/BUILD)
- [tensorflow/core/kernels/conv_grad_filter_ops.cc](tensorflow/core/kernels/conv_grad_filter_ops.cc)
- [tensorflow/core/kernels/conv_grad_input_ops.cc](tensorflow/core/kernels/conv_grad_input_ops.cc)
- [tensorflow/core/kernels/conv_ops.cc](tensorflow/core/kernels/conv_ops.cc)
- [tensorflow/core/kernels/conv_ops_3d.cc](tensorflow/core/kernels/conv_ops_3d.cc)
- [tensorflow/core/kernels/conv_ops_fused_impl.h](tensorflow/core/kernels/conv_ops_fused_impl.h)
- [tensorflow/core/kernels/conv_ops_gpu.cc](tensorflow/core/kernels/conv_ops_gpu.cc)
- [tensorflow/core/kernels/conv_ops_gpu.h](tensorflow/core/kernels/conv_ops_gpu.h)
- [tensorflow/core/kernels/gpu_utils.cc](tensorflow/core/kernels/gpu_utils.cc)
- [tensorflow/core/kernels/gpu_utils.h](tensorflow/core/kernels/gpu_utils.h)
- [tensorflow/core/kernels/image/BUILD](tensorflow/core/kernels/image/BUILD)
- [tensorflow/core/kernels/image/extract_image_patches_op.cc](tensorflow/core/kernels/image/extract_image_patches_op.cc)
- [tensorflow/core/kernels/image/extract_volume_patches_op.cc](tensorflow/core/kernels/image/extract_volume_patches_op.cc)
- [tensorflow/core/kernels/sparse/BUILD](tensorflow/core/kernels/sparse/BUILD)
- [tensorflow/core/protobuf/config.proto](tensorflow/core/protobuf/config.proto)
- [tensorflow/core/tfrt/saved_model/tests/gen_saved_model.bzl](tensorflow/core/tfrt/saved_model/tests/gen_saved_model.bzl)
- [tensorflow/core/tfrt/saved_model/tests/gen_saved_model_v1.py](tensorflow/core/tfrt/saved_model/tests/gen_saved_model_v1.py)
- [tensorflow/core/tfrt/tfrt_session/BUILD](tensorflow/core/tfrt/tfrt_session/BUILD)
- [tensorflow/core/tfrt/tfrt_session/tfrt_session.cc](tensorflow/core/tfrt/tfrt_session/tfrt_session.cc)
- [tensorflow/core/tfrt/tfrt_session/tfrt_session.h](tensorflow/core/tfrt/tfrt_session/tfrt_session.h)
- [tensorflow/core/tfrt/tfrt_session/tfrt_session_init.h](tensorflow/core/tfrt/tfrt_session/tfrt_session_init.h)
- [tensorflow/core/tfrt/tfrt_session/tfrt_session_test.cc](tensorflow/core/tfrt/tfrt_session/tfrt_session_test.cc)
- [tensorflow/core/tfrt/utils/debug/BUILD](tensorflow/core/tfrt/utils/debug/BUILD)
- [tensorflow/core/tfrt/utils/debug/node_io_dump_rewriter.cc](tensorflow/core/tfrt/utils/debug/node_io_dump_rewriter.cc)
- [tensorflow/core/tfrt/utils/debug/node_io_dump_rewriter.h](tensorflow/core/tfrt/utils/debug/node_io_dump_rewriter.h)
- [tensorflow/core/tfrt/utils/debug/node_io_dump_rewriter_test.cc](tensorflow/core/tfrt/utils/debug/node_io_dump_rewriter_test.cc)
- [tensorflow/lite/g3doc/guide/build_arm.md](tensorflow/lite/g3doc/guide/build_arm.md)
- [tensorflow/lite/g3doc/guide/build_cmake.md](tensorflow/lite/g3doc/guide/build_cmake.md)
- [tensorflow/lite/g3doc/guide/build_cmake_arm.md](tensorflow/lite/g3doc/guide/build_cmake_arm.md)
- [tensorflow/lite/g3doc/guide/build_cmake_pip.md](tensorflow/lite/g3doc/guide/build_cmake_pip.md)
- [tensorflow/lite/g3doc/guide/op_select_allowlist.md](tensorflow/lite/g3doc/guide/op_select_allowlist.md)
- [tensorflow/lite/g3doc/guide/ops_select.md](tensorflow/lite/g3doc/guide/ops_select.md)
- [tensorflow/lite/g3doc/inference_with_metadata/codegen.md](tensorflow/lite/g3doc/inference_with_metadata/codegen.md)
- [tensorflow/lite/g3doc/inference_with_metadata/lite_support.md](tensorflow/lite/g3doc/inference_with_metadata/lite_support.md)
- [tensorflow/lite/g3doc/inference_with_metadata/overview.md](tensorflow/lite/g3doc/inference_with_metadata/overview.md)
- [tensorflow/lite/ios/allowlist_TensorFlowLiteC.txt](tensorflow/lite/ios/allowlist_TensorFlowLiteC.txt)
- [tensorflow/lite/tools/cmake/download_toolchains.sh](tensorflow/lite/tools/cmake/download_toolchains.sh)
- [tensorflow/lite/tools/cmake/modules/FindFlatBuffers.cmake](tensorflow/lite/tools/cmake/modules/FindFlatBuffers.cmake)
- [tensorflow/lite/tools/cmake/modules/Findfarmhash.cmake](tensorflow/lite/tools/cmake/modules/Findfarmhash.cmake)
- [tensorflow/lite/tools/make/README.md](tensorflow/lite/tools/make/README.md)
- [tensorflow/lite/tools/pip_package/Dockerfile.py3](tensorflow/lite/tools/pip_package/Dockerfile.py3)
- [tensorflow/lite/tools/pip_package/Makefile](tensorflow/lite/tools/pip_package/Makefile)
- [tensorflow/lite/tools/pip_package/README.md](tensorflow/lite/tools/pip_package/README.md)
- [tensorflow/lite/tools/pip_package/build_pip_package_with_bazel.sh](tensorflow/lite/tools/pip_package/build_pip_package_with_bazel.sh)
- [tensorflow/lite/tools/pip_package/build_pip_package_with_cmake.sh](tensorflow/lite/tools/pip_package/build_pip_package_with_cmake.sh)
- [tensorflow/lite/tools/pip_package/setup_with_binary.py](tensorflow/lite/tools/pip_package/setup_with_binary.py)
- [tensorflow/lite/tools/pip_package/with_the_same_user](tensorflow/lite/tools/pip_package/with_the_same_user)
- [tensorflow/python/flags_pybind.pyi](tensorflow/python/flags_pybind.pyi)
- [tensorflow/python/ops/math_ops_linspace_test.py](tensorflow/python/ops/math_ops_linspace_test.py)
- [tensorflow/tools/api/golden/v1/tensorflow.-config-proto.-experimental.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.-config-proto.-experimental.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.-config-proto.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.-config-proto.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.-g-p-u-options.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.-g-p-u-options.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.-run-metadata.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.-run-metadata.pbtxt)
- [tensorflow/tools/ci_build/install/install_cmake.sh](tensorflow/tools/ci_build/install/install_cmake.sh)
- [tensorflow/tools/ci_build/install/install_pi_python3x_toolchain.sh](tensorflow/tools/ci_build/install/install_pi_python3x_toolchain.sh)
- [tensorflow/tools/ci_build/pi/build_raspberry_pi.sh](tensorflow/tools/ci_build/pi/build_raspberry_pi.sh)

</details>



This section documents the core C++ execution engine of TensorFlow. It encompasses the lifecycle of an operation from its abstract definition to its hardware-specific execution. The core runtime manages device placement, memory allocation, and the efficient dispatch of compute kernels across CPUs, GPUs, and specialized accelerators.

## Architecture Overview

The core runtime is built upon a layered architecture that separates graph management, device abstraction, and kernel implementation. At the highest level, the **Executor** coordinates the execution of nodes in a `Graph`. Each node corresponds to an **OpKernel**, which is the C++ implementation of a specific mathematical operation (e.g., `MatMul`, `Conv2D`).

### Core Runtime Components
| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Executor** | Traverses the graph and triggers kernel execution based on dependency readiness. | `tensorflow::Executor` [tensorflow/core/common_runtime/executor.h:16]() |
| **Device** | Abstraction for hardware (CPU, GPU, TPU) and memory management. | `tensorflow::Device` [tensorflow/core/common_runtime/device.h:20](), `tensorflow::GpuDevice` |
| **OpKernel** | The stateless implementation of an operation's logic for a specific device. | `tensorflow::OpKernel` [tensorflow/core/framework/op_kernel.h:100]() |
| **Allocator** | Manages memory buffers, often using the BFC (Best-Fit with Coalescing) algorithm. | `tsl::BFCAllocator` [tensorflow/core/common_runtime/BUILD:176]() |

```mermaid
graph TD
    subgraph "Execution Layer"
        DirectSession["DirectSession"] -- "manages" --> Executor["Executor (tensorflow::Executor)"]
        Executor -- "dispatches" --> OpKernel["OpKernel (tensorflow::OpKernel)"]
    end

    subgraph "Resource Layer"
        OpKernel -- "requests memory" --> Allocator["BFCAllocator (tsl::BFCAllocator)"]
        OpKernel -- "runs on" --> Device["Device (tensorflow::Device)"]
    end

    subgraph "Plugin Layer"
        Device -- "via C ABI" --> PluggableDevice["NextPluggableDevice"]
        PluggableDevice -- "interacts with" --> PJRT["PJRT / StreamExecutor"]
    end
```
**Sources:** [tensorflow/core/common_runtime/BUILD:69-91](), [tensorflow/core/common_runtime/executor.h:16](), [tensorflow/core/common_runtime/device.h:20](), [tensorflow/core/framework/op_kernel.h:100](), [tensorflow/core/common_runtime/BUILD:176]()

---

## C Stable ABI and Plugin System (#8.1)

TensorFlow provides a stable C-based ABI layer to support hardware extensibility and third-party device integration. This system exposes APIs for representing tensors (`TF_Tensor`), graphs (`TF_Graph`), and execution sessions (`TF_Session`). Kernel registration uses `TF_KernelBuilder` to bind operation implementations. The `NextPluggableDevice` interface enables pluggable device support, allowing hardware vendors to integrate accelerators without recompiling TensorFlow itself. Additionally, PJRT plugins provide a unified runtime API to interact with XLA-backed devices.

For comprehensive details, see [C Stable ABI and Plugin System](#8.1).

**Sources:** [tensorflow/core/kernels/BUILD:29](), [tensorflow/core/common_runtime/BUILD:108]()

---

## Op Kernel Framework (#8.2)

The Op Kernel framework defines how individual operations are implemented and registered with the TensorFlow runtime. Each operation is described by an `OpDef` protocol buffer specifying input/output shapes and attributes. The core C++ class `OpKernel` implements the kernel logic targeted for specific device types and data formats.

The `Executor` dispatches kernels during graph execution. Kernel registration macros associate operation names to C++ classes specialized per device and type. For example, convolution kernels for various platforms are implemented in files like `conv_ops.cc` and registered in `tensorflow/core/kernels/BUILD`. Bazel's `tf_kernel_library` rule groups related kernel source files for build convenience.

For full implementation details, see [Op Kernel Framework](#8.2).

**Sources:** [tensorflow/core/kernels/BUILD:129](), [tensorflow/core/kernels/conv_ops.cc:25-149](), [tensorflow/core/common_runtime/executor.cc:16]()

---

## GPU Device and Memory Management (#8.3)

TensorFlow's GPU integration provides specialized device abstractions (`GpuDevice`), memory management, and GPU kernel support. Memory is managed by the BFC allocator that pre-allocates large chunks and sub-allocates them to reduce GPU memory fragmentation and allocation overhead.

GPU kernels benefit from autotuning to select optimal convolution algorithms, leveraging CUDA/cuDNN or ROCm libraries. The runtime manages CUDA streams and device events for efficient GPU concurrency. The implementation uses `StreamExecutor` as an abstraction layer over vendor runtimes to unify GPU interactions.

Key subsystems include:

- **GpuDevice**: Manages GPU contexts, streams, and device-local state.
- **BFCAllocator**: Implements efficient GPU memory reuse.
- **GpuProcessState**: Manages shared per-process GPU resources.
- **cuDNN/cuBLAS Wrappers**: Wrap libraries for optimized convolution and matrix multiplication.

For full details, see [GPU Device and Memory Management](#8.3).

**Sources:** [tensorflow/core/common_runtime/BUILD:107,176](), [tensorflow/core/kernels/conv_ops_gpu.cc:16-62](), [tensorflow/core/kernels/conv_ops.cc:25-149]()

---

## oneDNN/MKL Optimization Layer (#8.4)

TensorFlow integrates Intel's oneDNN (formerly MKL-DNN) to accelerate CPU kernels on x86 platforms. This integration provides specialized kernels for convolutions, matrix multiplies, and batch normalization optimized for Intel architectures.

A Grappler remapper pass fuses common operation sequences (e.g., Conv2D + BiasAdd + Relu) into highly optimized oneDNN operations during graph optimization prior to runtime.

The build configuration uses conditional inclusion (`if_mkl`) to enable oneDNN support and maintains backward compatibility options like disabling MKL-DNN sgemm implementation in Eigen via build flags.

For detailed documentation, see [oneDNN/MKL Optimization Layer](#8.4).

**Sources:** [tensorflow/core/kernels/BUILD:9,103-116]()

---

## System Integration Diagram

This diagram provides a bridge from TensorFlow's runtime subsystem names to their corresponding codebase entities.

```mermaid
graph LR
    subgraph "Core Runtime (tensorflow/core/common_runtime)"
        Exec["Executor (executor.cc)"]
        FLR["FunctionLibraryRuntime (function.cc)"]
        DM["DeviceMgr (device_mgr.h)"]
        Exec -- "uses" --> FLR
        Exec -- "uses" --> DM
    end

    subgraph "Framework (tensorflow/core/framework)"
        Dev["Device (device.h)"]
        OK["OpKernel (op_kernel.h)"]
        Alloc["Allocator (allocator.h)"]
        DM -- "manages" --> Dev
        Dev -- "hosts" --> OK
        OK -- "allocates with" --> Alloc
    end

    subgraph "Kernels (tensorflow/core/kernels)"
        Conv2D["Conv2D (conv_ops.cc)"]
        MatMul["MatMul"]
        ImageOps["Image Ops (image/BUILD)"]
        Conv2D -- "is an" --> OK
        MatMul -- "is an" --> OK
        ImageOps -- "are" --> OK
    end

    subgraph "GPU Integration (tensorflow/core/common_runtime/gpu)"
        GpuDev["GpuDevice (gpu_device.h)"]
        BFCAlloc["BFCAllocator (bfc_allocator.h)"]
        GpuDev -- "is a type of" --> Dev
        GpuDev -- "uses" --> BFCAlloc
    end

    subgraph "C Stable ABI (tensorflow/c)"
        TF_Tensor["TF_Tensor (c_api.h)"]
        TF_KernelBuilder["TF_KernelBuilder (c_api.h)"]
        NextPluggableDevice["NextPluggableDevice (next_pluggable_device/c_api.h)"]
        TF_KernelBuilder -- "registers" --> OK
        NextPluggableDevice -- "implements" --> Dev
    end

    subgraph "Optimization (oneDNN/MKL)"
        oneDNN["oneDNN/MKL (mkl:build_defs.bzl)"]
        oneDNN -- "optimizes" --> Conv2D
        oneDNN -- "optimizes" --> MatMul
    end

    style Exec stroke-width:2px
    style OK stroke-width:2px
    style Alloc stroke-width:2px
    style GpuDev stroke-width:2px
    style BFCAlloc stroke-width:2px
    style TF_KernelBuilder stroke-width:2px
    style NextPluggableDevice stroke-width:2px
    style oneDNN stroke-width:2px
```
**Sources:** [tensorflow/core/common_runtime/executor.cc:16](), [tensorflow/core/common_runtime/function.cc:16](), [tensorflow/core/common_runtime/device_mgr.h:16](), [tensorflow/core/common_runtime/device.h:20](), [tensorflow/core/framework/op_kernel.h:100](), [tensorflow/core/framework/allocator.h:16](), [tensorflow/core/kernels/conv_ops.cc:25](), [tensorflow/core/kernels/image/BUILD:111](), [tensorflow/core/common_runtime/BUILD:107,176](), [tensorflow/core/kernels/BUILD:29,9]()

---


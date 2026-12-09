<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 5 Runtime and HAL · fetched 2026-11-28 -->

# Runtime and HAL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.cpp](compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.h](compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.h)
- [runtime/src/iree/base/allocator.c](runtime/src/iree/base/allocator.c)
- [runtime/src/iree/base/allocator.h](runtime/src/iree/base/allocator.h)
- [runtime/src/iree/base/assert.h](runtime/src/iree/base/assert.h)
- [runtime/src/iree/base/string_view.c](runtime/src/iree/base/string_view.c)
- [runtime/src/iree/base/string_view.h](runtime/src/iree/base/string_view.h)
- [runtime/src/iree/base/string_view_test.cc](runtime/src/iree/base/string_view_test.cc)
- [runtime/src/iree/base/time.h](runtime/src/iree/base/time.h)
- [runtime/src/iree/hal/buffer_view.c](runtime/src/iree/hal/buffer_view.c)
- [runtime/src/iree/hal/buffer_view.h](runtime/src/iree/hal/buffer_view.h)
- [runtime/src/iree/hal/buffer_view_util.c](runtime/src/iree/hal/buffer_view_util.c)
- [runtime/src/iree/hal/buffer_view_util.h](runtime/src/iree/hal/buffer_view_util.h)
- [runtime/src/iree/hal/command_buffer.c](runtime/src/iree/hal/command_buffer.c)
- [runtime/src/iree/hal/command_buffer.h](runtime/src/iree/hal/command_buffer.h)
- [runtime/src/iree/hal/command_buffer_validation.c](runtime/src/iree/hal/command_buffer_validation.c)
- [runtime/src/iree/hal/command_buffer_validation.h](runtime/src/iree/hal/command_buffer_validation.h)
- [runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c](runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c](runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/graph_command_buffer.c](runtime/src/iree/hal/drivers/hip/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.c](runtime/src/iree/hal/drivers/hip/native_executable.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.h](runtime/src/iree/hal/drivers/hip/native_executable.h)
- [runtime/src/iree/hal/drivers/hip/stream_command_buffer.c](runtime/src/iree/hal/drivers/hip/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/metal/direct_command_buffer.m](runtime/src/iree/hal/drivers/metal/direct_command_buffer.m)
- [runtime/src/iree/hal/local/inline_command_buffer.c](runtime/src/iree/hal/local/inline_command_buffer.c)
- [runtime/src/iree/hal/string_util.c](runtime/src/iree/hal/string_util.c)
- [runtime/src/iree/hal/string_util_test.cc](runtime/src/iree/hal/string_util_test.cc)
- [runtime/src/iree/hal/utils/deferred_command_buffer.c](runtime/src/iree/hal/utils/deferred_command_buffer.c)
- [runtime/src/iree/schemas/hip_executable_def.fbs](runtime/src/iree/schemas/hip_executable_def.fbs)
- [runtime/src/iree/tokenizer/regex/internal/lexer.c](runtime/src/iree/tokenizer/regex/internal/lexer.c)
- [tests/e2e/linalg_ext_ops/attention_i1_mask.mlir](tests/e2e/linalg_ext_ops/attention_i1_mask.mlir)
- [tests/e2e/subbyte_types/BUILD.bazel](tests/e2e/subbyte_types/BUILD.bazel)
- [tests/e2e/subbyte_types/CMakeLists.txt](tests/e2e/subbyte_types/CMakeLists.txt)
- [tests/e2e/subbyte_types/subbyte_types.mlir](tests/e2e/subbyte_types/subbyte_types.mlir)
- [tools/test/iree-run-module-inputs.mlir](tools/test/iree-run-module-inputs.mlir)
- [tools/testing/e2e/iree-e2e-matmul-test.cc](tools/testing/e2e/iree-e2e-matmul-test.cc)
- [tools/testing/e2e/test_utils.c](tools/testing/e2e/test_utils.c)
- [tools/testing/e2e/test_utils.h](tools/testing/e2e/test_utils.h)

</details>



The IREE runtime system is a modular infrastructure designed to execute compiled machine learning models efficiently across diverse hardware platforms. At its core is the **Hardware Abstraction Layer (HAL)**, which standardizes interfaces for device interaction such as memory management, command recording and submission, and synchronization mechanisms. Complementing the HAL is the **VM Execution Engine**, a lightweight virtual machine responsible for orchestrating program control flow, executing bytecode modules, and bridging to the HAL and other runtime components. The runtime also provides specialized **drivers** for various hardware backends, **utility libraries**, and bindings for seamless integration with C and Python environments.

## Hardware Abstraction Layer (HAL)

The HAL provides a unified API surface for interacting with heterogeneous hardware, abstracting underlying device and driver details while exposing core hardware concepts.

### Core HAL Entities

| Entity | Code Symbol | Role |
| ------ | ----------- | ---- |
| **Device** | `iree_hal_device_t` | Represents a logical hardware device instance, such as a GPU or CPU device [runtime/src/iree/hal/device.h:26-26](). |
| **Command Buffer** | `iree_hal_command_buffer_t` | Encapsulates recorded commands (memory transfers, dispatches, pipelines) that can be submitted asynchronously for execution [runtime/src/iree/hal/command_buffer.h:26-26](). |
| **Allocator** | `iree_hal_allocator_t` | Manages device-visible memory allocation, including buffer creation and properties control [runtime/src/iree/hal/allocator.h:20-20](). |
| **Semaphore** | `iree_hal_semaphore_t` | Timeline semaphores for host-device synchronization and inter-queue coordination [runtime/src/iree/hal/semaphore.h:21-21](). |

The HAL exposes interfaces allowing drivers to implement these entities while maintaining a consistent API to the rest of the runtime.

### HAL Driver Architecture

IREE's HAL supports multiple drivers that implement the HAL interface virtual tables, enabling seamless hardware support without affecting upper layers. The `iree_hal_device_vtable_t` interface specifies functions for device creation, command buffer management, synchronization primitives, and resource allocation [runtime/src/iree/hal/device.h:350-350]().

Supported HAL drivers include:

- **GPU Drivers:** Providing backends targeting NVIDIA GPUs (CUDA), AMD GPUs (HIP/ROCm), Vulkan-compatible devices, and Apple Metal.
- **Local Drivers:** Execution on CPUs with drivers such as `local-sync` that run work synchronously on the calling thread [runtime/src/iree/hal/drivers/local_sync/sync_device.c:33-80](), and `local-task` which leverages a multi-threaded task system for parallel CPU execution [runtime/src/iree/hal/drivers/local_task/task_device.c:33-93]().

Device creation interfaces abstract all hardware-specific setup and expose consistent device handles to upper layers. Each driver provides its implementations of command buffers (e.g., deferred or immediate execution models), allocators, and synchronization objects.

For detailed HAL driver architecture, including the interface `iree_hal_device_t`, driver registration, and implementations for CUDA, HIP, Vulkan, Metal, and local CPU drivers, see the child page [HAL Device Drivers](#5.1).

---

## AMDGPU HAL Driver

The AMDGPU HAL driver in IREE is a native, low-level driver tailored for AMD GPUs. It bypasses higher-level abstractions to reduce overhead by directly interacting with hardware-specific command buffers and synchronization.

Key features include:

- **Physical and Logical Device Abstractions:** Managing multiple devices and contexts explicitly.
- **AQL Command Buffer Encoding:** Encoding commands into AMD's Architected Queuing Language packets for submission.
- **Host Queue Dispatch & PM4 Command Buffers:** Leveraging AMD's command queue mechanisms and PM4 packet streams.
- **Custom Memory Allocator & Semaphores:** Managing device memory tailored for the AMDGPU platform.
- **Device-Side Binary Infrastructure:** Support for device-resident executable binaries specific to AMDGPU.

Refer to the child page [AMDGPU HAL Driver](#5.2) for comprehensive details on its abstractions, command encoding, and device management.

---

## VM Execution Engine

The IREE VM is a compact, efficient virtual machine designed for executing compiled bytecode modules produced by the IREE compiler. It manages control flow, supports multiple module formats, and integrates closely with the HAL.

### VM Architecture Overview

- **Bytecode Module Format:** Modules compiled from MLIR and other formats are converted into a compact bytecode format that the VM interprets.
- **Interpreter Loop:** The core execution is handled by an interpreter loop defined in `dispatch.c`, managing context, stacks, and instruction dispatch.
- **Module Management:** Supports native modules (e.g., HAL module for device access) and bytecode modules.
- **HAL Module Bindings:** The VM exposes a dedicated HAL module that translates VM calls into HAL C API invocations, enabling device interaction from bytecode.
- **Static Deployment Support:** Includes an EmitC path for static linking without dynamic loaders.

For an in-depth explanation of the VM bytecode format, interpreter mechanics, and module system, consult the child page [VM Execution Engine](#5.3).

---

## Python and C Runtime Bindings

IREE offers comprehensive runtime bindings for both C and Python to facilitate integration and interoperability.

- **C API:** The foundational interface used for embedding IREE runtime into other applications and languages.
- **Python Bindings:** Provide idiomatic Python wrappers over the HAL and VM interfaces via `hal.cc`, `vm.cc`, and the `iree.runtime` package, enabling easy model loading, device management, and invocation with array interoperability (e.g., NumPy).
- **Benchmark and Testing Helpers:** Utilities included for performance benchmarking and validation.
- **Compiler Python Bindings:** Allow interaction with the compiler frontends and backend APIs.

Detailed usage patterns, APIs, and examples are documented in the child page [Python and C Runtime Bindings](#5.4).

---

## Microkernels (UKernels)

Microkernels, or ukernels, are finely tuned, architecture-specific implementations of primitive operations critical to ML workloads, such as matrix multiplication and data packing/unpacking.

- **Tiling and Optimizations:** `mmt4d` implements tiled matrix multiplication optimized for different platforms.
- **Architecture Specific Implementations:** Including x86 AVX-512, AVX2, AArch64 dot-product, SME, i8mm, and RISC-V variants.
- **CPU Feature Detection:** Mechanisms to select optimal kernels based on runtime CPU features.
- **Stable ABI:** Exposes functionality via `exported_bits.h` to allow static linking and cross-module usage.
- **GPU Builtins:** Some GPU backend codegen paths emit calls to specialized ukernels for performance.

For full coverage of the ukernel library details and platform specialization, see the child page [Microkernels (UKernels)](#5.5).

---

## System Integration: Mapping Concepts to Code

### Runtime Execution Flow Diagram

The diagram below illustrates how high-level program execution is mapped down through the IREE VM and HAL layers to device execution.

```mermaid
graph TD
  subgraph "VM Execution Engine (VM Space)"
    VMInvoker["iree_vm_invoker_t"]
    BytecodeModule["iree_vm_module_t\n(Bytecode Module)"]
    HALModule["iree_hal_module_t"]
  end

  subgraph "HAL (Hardware Abstraction Layer)"
    Device["iree_hal_device_t"]
    CommandBuffer["iree_hal_command_buffer_t"]
    Queue["iree_hal_queue_t"]
  end

  subgraph "Hardware"
    Hardware["GPU / CPU Hardware"]
  end

  VMInvoker -->|calls| BytecodeModule
  BytecodeModule -->|imports| HALModule
  HALModule -->|dispatches to| Device
  Device -->|records commands to| CommandBuffer
  CommandBuffer -->|submits| Queue
  Queue -->|native API calls| Hardware

  style VMInvoker stroke-dasharray: 5 5
  style Hardware stroke-width: 4px
```

This flow shows the key runtime objects and their interactions during program execution. The VM interpreter invokes bytecode modules which interface with the HAL module. The HAL module translates VM calls into device-specific commands, which are recorded in command buffers and eventually submitted to hardware queues for execution.

**Sources:** [runtime/src/iree/hal/device.h](), [runtime/src/iree/hal/command_buffer.h](), [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td]().

---

### HAL Driver Interface Implementation

The figure below outlines how concrete HAL drivers implement the generic `iree_hal_device_t` interface, exemplified here by CUDA and HIP drivers.

```mermaid
classDiagram
    class iree_hal_device_t {
        <<Interface>>
        +vtable: iree_hal_device_vtable_t
    }

    class iree_hal_cuda_device_t {
        +cu_context: CUcontext
        +cu_device: CUdevice
        +dispatch_cu_stream: CUstream
        +cuda_symbols: iree_hal_cuda_dynamic_symbols_t
    }

    class iree_hal_hip_device_t {
        +hip_symbols: iree_hal_hip_dynamic_symbols_t
        +device_allocator: iree_hal_allocator_t
    }

    iree_hal_device_t <|-- iree_hal_cuda_device_t : implements
    iree_hal_device_t <|-- iree_hal_hip_device_t : implements
```

This demonstrates a polymorphic design where each HAL device driver provides concrete implementations of device operations, memory management, and command submission via a virtual table. The CUDA and HIP drivers integrate tightly with their respective vendor APIs while exposing uniform HAL device handles.

**Sources:** [runtime/src/iree/hal/drivers/cuda/cuda_device.c:42-110](), [runtime/src/iree/hal/drivers/hip/hip_device.c:55-116]().

---

## Summary

This page provides a high-level overview of the IREE runtime and HAL subsystem, which form the foundation for hardware-agnostic execution of compiled ML models. The HAL offers a unified abstraction over device capabilities implemented by various drivers, the VM execution engine interprets compiled bytecode and dispatches work, and runtime bindings enable easy integration in applications. For the technical deep dives into each component and driver implementation, see the corresponding child pages:

- [HAL Device Drivers](#5.1)
- [AMDGPU HAL Driver](#5.2)
- [VM Execution Engine](#5.3)
- [Python and C Runtime Bindings](#5.4)
- [Microkernels (UKernels)](#5.5)

**Sources:**  
[runtime/src/iree/hal/command_buffer.h](), [runtime/src/iree/hal/command_buffer.c](), [runtime/src/iree/hal/command_buffer_validation.c](), [runtime/src/iree/hal/drivers/hip/native_executable.c](), [runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c](), [runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c](), [runtime/src/iree/hal/drivers/hip/stream_command_buffer.c](), [runtime/src/iree/hal/drivers/metal/direct_command_buffer.m](), [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td](), [runtime/src/iree/hal/device.h]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 7 Runtime Systems · fetched 2026-11-19 -->

# Runtime Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/runtime/vm/executable.h](include/tvm/runtime/vm/executable.h)
- [include/tvm/runtime/vm/vm.h](include/tvm/runtime/vm/vm.h)
- [src/runtime/vm/executable.cc](src/runtime/vm/executable.cc)
- [src/runtime/vm/vm.cc](src/runtime/vm/vm.cc)

</details>



## Purpose and Scope

This overview page introduces TVM's runtime execution environments that run compiled models on target devices. TVM provides several specialized runtime systems optimized for different deployment scenarios:

- **[Relax Virtual Machine](#7.1)**: Native bytecode interpreter for Relax-based execution on CPU/GPU (`src/runtime/vm/vm.cc` [src/runtime/vm/vm.cc:1-191](), `include/tvm/runtime/vm/vm.h` [include/tvm/runtime/vm/vm.h:1-199]()).
- **[Web and WebAssembly Runtime](#7.2)**: Browser and Node.js execution with WebGPU acceleration and TypeScript bindings (`web/` modules).
- **[RPC and Remote Execution](#7.3)**: Infrastructure for cross-compilation and remote device execution (`python/tvm/rpc/`).
- **[Disco Distributed Runtime](#7.4)**: Multi-GPU and multi-node distributed execution framework (`python/tvm/runtime/disco`).
- **[Java Runtime (TVM4J)](#7.5)**: Java frontend and JNI bindings for TVM execution (`jvm/` module).
- **[Runtime Contrib Modules](#7.6)**: Extra runtime contrib modules such as random number generators, sorting, and JSON dispatch (`src/runtime/contrib/`).

For details on code generation that produces runtime artifacts, see [Code Generation and Backends](#6). For compiler transformations that lower models to runtime formats, see [Compiler Transformations](#5).

Sources: [src/runtime/vm/vm.cc:1-191](), [include/tvm/runtime/vm/vm.h:1-199]()

---

## Overview

The TVM runtime system executes compiled models after the compilation pipeline produces executable artifacts. The runtime provides:

- **Bytecode execution** via the `VirtualMachineImpl` interpreter for dynamic models [src/runtime/vm/vm.cc:190-200]().
- **Distributed execution** via Disco for large-scale model inference and multi-GPU management.
- **Device abstraction** for heterogeneous hardware (CPU, CUDA, ROCm, Metal, OpenCL, Vulkan, WebGPU) via `DeviceAPI` [include/tvm/runtime/device_api.h]() and `MemoryManager`.
- **Memory management** with device-specific allocators and tensor memory pools `TensorMemoryPool` [src/runtime/vm/vm.cc:89-99]().
- **Language bindings** for Python, C++, JavaScript, and Java.
- **RPC support** for remote execution, cross-compilation, and benchmarking.

Sources: [src/runtime/vm/vm.cc:89-200](), [include/tvm/runtime/vm/vm.h:1-199]()

---

## Runtime System Architecture

The following diagram bridges high-level execution environments to their underlying C++ code entities in the codebase.

### Diagram: Runtime Component Mapping
```mermaid
graph TB
    subgraph "Execution Environments"
        VM["VirtualMachineImpl<br/>(src/runtime/vm/vm.cc)"]
        Disco["Disco Session<br/>(python/tvm/runtime/disco)"]
        WasmInst["Wasm Instance<br/>(web/src/runtime.ts)"]
    end
    
    subgraph "Device Abstraction Layer"
        DAPI["DeviceAPI<br/>(include/tvm/runtime/device_api.h)"]
        CPUDAPI["CPUDeviceAPI<br/>(src/runtime/cpu_device_api.cc)"]
        CUDADAPI["CUDADeviceAPI<br/>(src/runtime/cuda/cuda_device_api.cc)"]
    end
    
    subgraph "Memory Management"
        MMgr["TensorMemoryPool<br/>(src/runtime/vm/vm.cc)"]
        Alloc["Allocator<br/>(Naive/Pooled)"]
    end

    VM --> DAPI
    Disco --> DAPI
    WasmInst --> DAPI
    
    DAPI --> CPUDAPI
    DAPI --> CUDADAPI
    
    MMgr --> Alloc
    VM --> MMgr
```
Sources: [src/runtime/vm/vm.cc:89-200](), [include/tvm/runtime/vm/vm.h:40-46]()

---

## Runtime Sub-Topics

### 7.1 Relax Virtual Machine
The Virtual Machine is TVM's primary runtime for executing `VMExecutable` bytecode generated from Relax IR. It supports dynamic shapes, control flow, and closure execution through `VMClosureObj` [src/runtime/vm/vm.cc:43-48]().
- **Key classes**: `VirtualMachineImpl`, `VMExecutable`, `VMClosure`, and `VMFrame` [src/runtime/vm/vm.cc:163-190](), [include/tvm/runtime/vm/executable.h:89-162]().
- **Formats**: Serialized bytecode format `kTVMVMBytecodeMagicV2` [src/runtime/vm/executable.cc:43-44]().
- For details, see **[Relax Virtual Machine](#7.1)**.

Sources: [src/runtime/vm/vm.cc:43-190](), [src/runtime/vm/executable.cc:43-44](), [include/tvm/runtime/vm/executable.h:89-162]()

### 7.2 Web and WebAssembly Runtime
The WebAssembly runtime enables TVM execution in browsers and Node.js. It leverages WebGPU for GPU compute and provides a TypeScript/JavaScript interface (`tvmjs`) for model interaction, tensor management, and artifact caching.
- For details, see **[Web and WebAssembly Runtime](#7.2)**.

### 7.3 RPC and Remote Execution
The RPC infrastructure allows a client to execute code on a remote server, supporting cross-compilation, device testing, and benchmark execution. It includes `RPCServer`, `RPCTracker`, `RPCProxy`, and associated protocol message handlers.
- For details, see **[RPC and Remote Execution](#7.3)**.

### 7.4 Disco Distributed Runtime
Disco is TVM's framework for multi-GPU and multi-node execution. It manages worker process pools, collective communication backends (NCCL, NVSHMEM), CCL operations, and IPC allreduce rewrites.
- For details, see **[Disco Distributed Runtime](#7.4)**.

### 7.5 Java Runtime (TVM4J)
The `jvm/` module provides Java bindings for TVM runtime operations, wrapping native modules and tensors via JNI (`Java_org_apache_tvm_*`), along with maven assembly targets and a Java-based RPC server.
- For details, see **[Java Runtime (TVM4J)](#7.5)**.

### 7.6 Runtime Contrib Modules
TVM provides auxiliary contrib modules under `src/runtime/contrib/` offering random number generators, sorting routines, JSON runtime infrastructure, and specialized library dispatch helpers.
- For details, see **[Runtime Contrib Modules](#7.6)**.

---

## Core Runtime Data Structures

The runtime relies on core C++ structures to manage execution state, function tables, instructions, and register files.

### Diagram: Object and Function Interaction
```mermaid
graph LR
    subgraph "Python Frontend"
        PyModule["runtime.Module<br/>(python/tvm/runtime/module.py)"]
        PyVM["VirtualMachine<br/>(python/tvm/runtime/vm.py)"]
    end

    subgraph "C++ FFI Layer"
        FFIMod["ffi::Module<br/>(src/target/codegen.cc)"]
        FFIExec["VMExecutable<br/>(src/runtime/vm/executable.cc)"]
    end

    subgraph "Runtime Objects"
        RTObj["ffi::Object"]
        VMClosure["VMClosureObj<br/>(src/runtime/vm/vm.cc)"]
        RegType["RegType (ffi::Any)<br/>(src/runtime/vm/vm.cc)"]
    end

    PyModule --> FFIMod
    PyVM --> FFIExec
    FFIMod --> RTObj
    FFIExec --> VMClosure
    VMClosure --> RegType
```
Sources: [src/runtime/vm/vm.cc:43-155](), [src/runtime/vm/executable.cc:50-145](), [include/tvm/runtime/vm/executable.h:89-162]()

---

## Compiled Artifact Formats

Runtime systems consume different executable formats depending on the compilation target:

| Format | Description | Target Runtime |
| :--- | :--- | :--- |
| `VMExecutable` | Bytecode instructions + Constant Pool | Virtual Machine [src/runtime/vm/executable.cc:183-203]() |
| `Shared Library` | Compiled `.so` or `.dll` via `export_library` | Native Runtime [python/tvm/runtime/module.py:108-180]() |
| `Binary Bytes` | Serialized module state via `SaveToBytes` | Remote/RPC Runtime [src/runtime/vm/executable.cc:183-203]() |

Sources: [src/runtime/vm/executable.cc:183-203](), [python/tvm/runtime/module.py:108-180]()

---


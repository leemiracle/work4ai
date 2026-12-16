<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 6 Host-Side Programming · fetched 2026-11-17 -->

# Host-Side Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/CHANGELOG.md](crates/cust/CHANGELOG.md)
- [crates/cust/Cargo.toml](crates/cust/Cargo.toml)
- [crates/cust/src/context/legacy.rs](crates/cust/src/context/legacy.rs)
- [crates/cust/src/context/mod.rs](crates/cust/src/context/mod.rs)
- [crates/cust/src/event.rs](crates/cust/src/event.rs)
- [crates/cust/src/graph.rs](crates/cust/src/graph.rs)
- [crates/cust/src/link.rs](crates/cust/src/link.rs)
- [crates/cust/src/memory/array.rs](crates/cust/src/memory/array.rs)
- [crates/cust/src/memory/mod.rs](crates/cust/src/memory/mod.rs)
- [crates/cust/src/module.rs](crates/cust/src/module.rs)
- [crates/cust/src/stream.rs](crates/cust/src/stream.rs)

</details>



This page provides an overview of host-side programming using the `cust` library. Host-side programming refers to code that runs on the CPU and orchestrates GPU work by managing CUDA contexts, allocating device memory, loading compiled kernels, and launching GPU operations.

For information about writing GPU kernels themselves, see [Device-Side Programming](#5). For information about compiling Rust code to PTX, see [Build System](#4).

## Purpose and Scope

The `cust` library provides safe, ergonomic Rust bindings to the CUDA Driver API, enabling host applications to:

- Initialize CUDA contexts and manage GPU devices [crates/cust/src/context/mod.rs:1-32]()
- Allocate and transfer memory between host and device [crates/cust/src/memory/mod.rs:1-14]()
- Load compiled PTX/CUBIN modules containing GPU kernels [crates/cust/src/module.rs:131-167]()
- Launch kernels asynchronously on GPU streams [crates/cust/src/stream.rs:1-12]()
- Synchronize operations using events [crates/cust/src/event.rs:1-12]()
- Manage specialized memory types (textures, surfaces, arrays) [crates/cust/src/memory/array.rs:1-5]()

This page introduces the architecture and key concepts. Detailed information about specific subsystems is available in the child pages ([cust Library Overview](#6.1) through [Textures, Surfaces, and Arrays](#6.7)).

Sources: [crates/cust/src/lib.rs](), [crates/cust/CHANGELOG.md:1-163](), [crates/cust/src/context/mod.rs:1-32](), [crates/cust/src/memory/mod.rs:1-14](), [crates/cust/src/module.rs:131-167](), [crates/cust/src/stream.rs:1-12](), [crates/cust/src/event.rs:1-12](), [crates/cust/src/memory/array.rs:1-5]()

## Library Architecture

The host-side functionality is organized into three layered crates:

```mermaid
graph TB
    UserCode["User Application<br/>(main.rs)"]
    Cust["cust<br/>Safe high-level API"]
    CustCore["cust_core<br/>Shared traits (no_std)"]
    CustRaw["cust_raw<br/>Raw FFI bindings"]
    DriverAPI["CUDA Driver API<br/>(libcuda.so / nvcuda.dll)"]
    
    UserCode -->|uses| Cust
    Cust -->|depends on| CustCore
    Cust -->|wraps| CustRaw
    CustRaw -->|FFI calls| DriverAPI
    
    CustCore -.->|shared by<br/>device code| DeviceCode["Device Kernels<br/>(cuda_std)"]
```

**Diagram: The three-layer architecture of host-side CUDA support**

Sources: [crates/cust/Cargo.toml:1-42](), [crates/cust/Cargo.toml:15-17](), [crates/cust/src/memory/mod.rs:95-96]()

### Layer Descriptions

| Layer | Purpose | Key Features |
|-------|---------|-------------|
| **`cust`** | Safe high-level API | Memory safety, RAII wrappers, ergonomic types like `DeviceBox<T>`, `Stream`, `Module` [crates/cust/Cargo.toml:11-12]() |
| **`cust_core`** | Shared core traits | `DeviceCopy` trait, `#![no_std]` compatible, usable in both host and device code [crates/cust/CHANGELOG.md:50-54]() |
| **`cust_raw`** | Raw FFI bindings | Direct bindings to `cuMemAlloc`, `cuLaunchKernel`, etc., generated via bindgen [crates/cust/Cargo.toml:17-17]() |

Sources: [crates/cust/Cargo.toml:11-17](), [crates/cust/CHANGELOG.md:50-54](), [crates/cust/src/memory/mod.rs:1-97]()

## Core Subsystems

The `cust` library is organized into several key modules, each managing a distinct aspect of GPU interaction:

```mermaid
graph LR
    subgraph "cust Library"
        Context["context<br/>Context, CurrentContext"]
        Memory["memory<br/>DeviceBox, DeviceBuffer<br/>UnifiedBuffer, LockedBuffer"]
        Stream["stream<br/>Stream, StreamFlags"]
        Event["event<br/>Event, EventFlags"]
        Module["module<br/>Module, Function"]
        Array["memory::array<br/>ArrayObject"]
        Texture["texture<br/>Texture"]
        Surface["surface<br/>Surface"]
    end
    
    Context -->|provides execution environment for| Stream
    Context -->|owns allocations in| Memory
    Stream -->|launches functions from| Module
    Stream -->|synchronized by| Event
    Memory -->|can be bound as| Texture
    Array -->|backs| Texture
    Array -->|backs| Surface
```

**Diagram: Key modules in the cust library and their relationships**

Sources: [crates/cust/src/lib.rs](), [crates/cust/src/memory/mod.rs:1-97](), [crates/cust/src/stream.rs:1-60](), [crates/cust/src/context/mod.rs:1-35]()

### Subsystem Overview

| Module | Primary Types | Purpose |
|--------|--------------|---------|
| **`context`** | `Context`, `ContextFlags` | Manage CUDA execution contexts (similar to CPU processes) [crates/cust/src/context/mod.rs:1-32]() |
| **`memory`** | `DeviceBox<T>`, `DeviceBuffer<T>`, `UnifiedBuffer<T>`, `LockedBuffer<T>` | Allocate and transfer memory between host and device [crates/cust/src/memory/mod.rs:1-50]() |
| **`stream`** | `Stream`, `StreamFlags` | Create asynchronous work queues for the GPU [crates/cust/src/stream.rs:1-12]() |
| **`event`** | `Event`, `EventFlags`, `EventStatus` | Track completion and measure timing of GPU operations [crates/cust/src/event.rs:1-12]() |
| **`module`** | `Module`, `Function`, `ModuleJitOption` | Load compiled kernels and access device functions [crates/cust/src/module.rs:1-20]() |
| **`link`** | `Linker` | Link multiple PTX/CUBIN files into a single module [crates/cust/src/link.rs:1-12]() |
| **`memory::array`** | `ArrayObject`, `ArrayDescriptor`, `ArrayFormat` | Create multi-dimensional arrays for texture/surface binding [crates/cust/src/memory/array.rs:1-26]() |
| **`graph`** | `KernelInvocation`, `GraphNode` | Manage CUDA Graphs for deterministic execution [crates/cust/src/graph.rs:1-16]() |

Sources: [crates/cust/src/context/mod.rs:1-32](), [crates/cust/src/memory/mod.rs:1-50](), [crates/cust/src/stream.rs:1-12](), [crates/cust/src/event.rs:1-12](), [crates/cust/src/module.rs:1-20](), [crates/cust/src/link.rs:1-12](), [crates/cust/src/memory/array.rs:1-26](), [crates/cust/src/graph.rs:1-16]()

## Typical Workflow

A typical host application follows this lifecycle:

```mermaid
sequenceDiagram
    participant App as Host Application
    participant Init as cust::init / quick_init
    participant Ctx as Context
    participant Mem as DeviceBuffer<T>
    participant Mod as Module
    participant Func as Function
    participant Stream as Stream
    participant Event as Event
    
    App->>Init: Initialize CUDA driver
    Init-->>App: Ok(())
    
    App->>Ctx: Context::new(device)
    Ctx-->>App: Context handle
    
    App->>Mem: DeviceBuffer::from_slice(&host_data)
    Mem-->>App: DeviceBuffer<T>
    
    App->>Mod: Module::from_ptx(ptx_string, &[])
    Mod-->>App: Module handle
    
    App->>Mod: module.get_function("kernel_name")
    Mod-->>Func: Function handle
    
    App->>Stream: Stream::new(StreamFlags::NON_BLOCKING, None)
    Stream-->>App: Stream handle
    
    App->>Event: Event::new(EventFlags::DEFAULT)
    Event-->>App: Event handle
    
    App->>Event: event.record(&stream)
    App->>Func: launch!(kernel<<<grid, block, 0, stream>>>(...))
    App->>Event: event.synchronize()
    
    App->>Mem: buffer.copy_to(&mut host_result)
    Mem-->>App: Results copied back
    
    Note over App,Event: Resources cleaned up automatically<br/>via RAII when dropped
```

**Diagram: Typical lifecycle of a CUDA application using cust**

Sources: [crates/cust/src/lib.rs](), [crates/cust/src/context/mod.rs:33-44](), [crates/cust/src/memory/mod.rs:1-14](), [crates/cust/src/module.rs:131-151](), [crates/cust/src/stream.rs:69-110]()

### Initialization Pattern

The most common initialization pattern uses `quick_init()` [crates/cust/CHANGELOG.md:47-48]().

For more control:

```rust
// Manual initialization with specific device and flags
cust::init(CudaFlags::empty())?;
let device = Device::get_device(0)?;
let context = Context::new(device)?;
```

Sources: [crates/cust/src/context/mod.rs:33-44](), [crates/cust/CHANGELOG.md:47-48]()

## Key Design Patterns

### RAII Resource Management

All GPU resources implement RAII. When a `Context`, `Module`, `Stream`, or `DeviceBuffer` is dropped, it automatically cleans up the underlying CUDA resource:

- `Context` manages reference counting for primary contexts [crates/cust/src/context/mod.rs:17-31]()
- `Module` wraps `CUmodule` [crates/cust/src/module.rs:18-21]()
- `Stream` wraps `CUstream` [crates/cust/src/stream.rs:61-64]()
- `Linker` wraps `CUlinkState` and calls `cuLinkDestroy` on drop [crates/cust/src/link.rs:138-144]()

Sources: [crates/cust/src/context/mod.rs:17-31](), [crates/cust/src/module.rs:18-21](), [crates/cust/src/stream.rs:61-64](), [crates/cust/src/link.rs:138-144]()

### Thread Safety

Most cust types implement `Send` and `Sync`, enabling safe multi-threaded access [crates/cust/CHANGELOG.md:113-115]():

```rust
unsafe impl Send for Module {}
unsafe impl Sync for Module {}

unsafe impl Send for Stream {}
unsafe impl Sync for Stream {}
```

Sources: [crates/cust/src/module.rs:23-24](), [crates/cust/src/stream.rs:66-67](), [crates/cust/src/link.rs:18-19](), [crates/cust/src/event.rs:71-72](), [crates/cust/CHANGELOG.md:113-115]()

## Memory Model

```mermaid
graph TB
    subgraph Host["Host Memory Space"]
        HostVec["Vec<T><br/>(pageable)"]
        LockedBuf["LockedBuffer<T><br/>(page-locked)"]
    end
    
    subgraph Device["Device Memory Space"]
        DevBox["DeviceBox<T><br/>(single value)"]
        DevBuf["DeviceBuffer<T><br/>(array)"]
        DevSlice["DeviceSlice<T><br/>(borrowed slice)"]
    end
    
    subgraph Unified["Unified Memory Space"]
        UniBuf["UnifiedBuffer<T><br/>(accessible from both)"]
    end
    
    subgraph Specialized["Specialized GPU Memory"]
        Arr["ArrayObject<br/>(multi-dimensional)"]
        Tex["Texture<br/>(sampled access)"]
        Surf["Surface<br/>(read/write access)"]
    end
    
    HostVec -->|"copy_to/from"| DevBuf
    LockedBuf -->|"copy_to/from"| DevBuf
    DevBuf -.->|"as_slice()"| DevSlice
    Arr -->|"bind"| Tex
    Arr -->|"bind"| Surf
```

**Diagram: Memory types and their relationships in cust**

Sources: [crates/cust/src/memory/mod.rs:1-58](), [crates/cust/src/memory/array.rs:1-26](), [crates/cust/CHANGELOG.md:9-16]()

### Memory Type Selection Guide

| Use Case | Recommended Type | Reason |
|----------|-----------------|--------|
| Single GPU value | `DeviceBox<T>` | Allocation for one element [crates/cust/src/memory/mod.rs:8-14]() |
| Array of GPU values | `DeviceBuffer<T>` | Contiguous allocation for arrays [crates/cust/src/memory/mod.rs:8-14]() |
| Borrowing GPU memory | `DeviceSlice<T>` | Represented as `[()]` for safety [crates/cust/CHANGELOG.md:9-10]() |
| Host/Device shared | `UnifiedBuffer<T>` | Seamless migration between RAM and VRAM [crates/cust/src/memory/mod.rs:15-25]() |
| Optimized transfers | `LockedBuffer<T>` | Page-locked for direct DMA [crates/cust/src/memory/mod.rs:40-49]() |
| Texture/Surface data | `ArrayObject` | Specialized format for hardware units [crates/cust/src/memory/array.rs:1-5]() |

Sources: [crates/cust/src/memory/mod.rs:1-58](), [crates/cust/CHANGELOG.md:9-10]()

## Asynchronous Execution Model

CUDA operations can execute asynchronously on streams, allowing overlapping of computation and data transfer [crates/cust/src/stream.rs:1-12]():

### Stream Ordering Guarantees

- Operations within a single stream execute in order [crates/cust/src/stream.rs:7-8]()
- Operations across different streams may execute concurrently [crates/cust/src/stream.rs:8-9]()
- `Event` objects provide synchronization and timing [crates/cust/src/event.rs:1-9]()
- `Stream::add_callback` executes host code after stream work [crates/cust/src/stream.rs:149-159]()

Sources: [crates/cust/src/stream.rs:1-12](), [crates/cust/src/stream.rs:149-159](), [crates/cust/src/event.rs:1-9]()

## Module and Kernel Management

PTX or CUBIN modules are loaded and managed through the `Module` type:

```mermaid
graph TB
    PTXFile["PTX String<br/>or File"]
    CubinFile["CUBIN Bytes"]
    FatbinFile["Fatbin Bytes"]
    
    PTXFile -->|"Module::from_ptx()"| ModLoad["Module Loading"]
    CubinFile -->|"Module::from_cubin()"| ModLoad
    FatbinFile -->|"Module::from_fatbin()"| ModLoad
    
    ModLoad --> Module["Module<br/>(CUmodule)"]
    
    Module -->|"get_function(name)"| Func["Function<br/>(CUfunction)"]
    
    Func -->|"launch! macro"| Kernel["cuLaunchKernel"]
```

**Diagram: Module loading and kernel retrieval flow**

Sources: [crates/cust/src/module.rs:131-167](), [crates/cust/src/module.rs:169-183](), [crates/cust/src/module.rs:205-220](), [crates/cust/CHANGELOG.md:110-112]()

### JIT Compilation Options

When loading PTX, the driver performs Just-In-Time (JIT) compilation. Options are specified via `ModuleJitOption` [crates/cust/src/module.rs:49-69]():

| Option | Purpose |
|--------|---------|
| `MaxRegisters(u32)` | Limit register usage per thread [crates/cust/src/module.rs:53-54]() |
| `OptLevel(OptLevel)` | Set optimization level (O0-O4) [crates/cust/src/module.rs:29-35]() |
| `Target(CUjit_target)` | Specify target architecture [crates/cust/src/module.rs:60-61]() |
| `Fallback(JitFallback)` | Control compatibility fallback strategy [crates/cust/src/module.rs:41-47]() |

Sources: [crates/cust/src/module.rs:29-69]()

## Context Management

The `cust` library uses **primary context management** by default, which simplifies interoperability with runtime API libraries like cuBLAS [crates/cust/src/context/mod.rs:17-31]():

- `Context::new(device)` retains the primary context [crates/cust/CHANGELOG.md:43-44]().
- Primary contexts are reference-counted [crates/cust/src/context/mod.rs:18-20]().
- Legacy stack-based management is available in `cust::context::legacy` [crates/cust/src/context/mod.rs:33-34]().

Sources: [crates/cust/src/context/mod.rs:1-44](), [crates/cust/src/context/legacy.rs:1-15](), [crates/cust/CHANGELOG.md:38-48]()

## Summary

The `cust` library provides a safe, ergonomic interface to the CUDA Driver API, organized into specialized modules for:

- **Context management**: Initialize execution environments [Context Management](#6.2)
- **Memory management**: Type-safe allocation and transfer [Memory Management](#6.3)
- **Stream management**: Asynchronous work queues [Streams and Asynchronous Execution](#6.4)
- **Event synchronization**: Dependency tracking and timing [Events and Synchronization](#6.5)
- **Module loading**: JIT compilation and kernel access [Module Loading and Kernel Launching](#6.6)
- **Specialized memory**: Arrays, textures, and surfaces [Textures, Surfaces, and Arrays](#6.7)

For detailed information about each subsystem, see the child pages:
- [cust Library Overview](#6.1)
- [Context Management](#6.2)
- [Memory Management](#6.3)
- [Streams and Asynchronous Execution](#6.4)
- [Events and Synchronization](#6.5)
- [Module Loading and Kernel Launching](#6.6)
- [Textures, Surfaces, and Arrays](#6.7)

Sources: [crates/cust/src/lib.rs](), [crates/cust/CHANGELOG.md:1-163]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 3 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pjrt/ffi.zig](pjrt/ffi.zig)
- [pjrt/pjrt.zig](pjrt/pjrt.zig)
- [zml/buffer.zig](zml/buffer.zig)
- [zml/pjrtx.zig](zml/pjrtx.zig)
- [zml/platform.zig](zml/platform.zig)

</details>



## Purpose and Scope

The Runtime System is the layer of ZML that manages hardware interaction, device memory, and execution of compiled programs. It provides a unified abstraction over heterogeneous accelerators (CPU, GPU, TPU, etc.) through the PJRT (Portable JAX Runtime) interface.

This document covers the overall runtime architecture, initialization, and execution model. For detailed information about:
- The PJRT C API bindings, error handling, and FFI extensions, see [PJRT Interface](#3.1)
- Platform initialization, device selection, and buffer management, see [Platform and Buffer Management](#3.2)
- Multi-accelerator support and hardware backend plugins, see [Hardware Acceleration](#3.3)
- Asynchronous compilation, synchronization, and async runtime integration, see [Asynchronous Execution](#3.4)
- Mesh topologies, partitioners, and distributed collectives, see [Sharding and Distributed Execution](#3.5)

Sources: [zml/platform.zig:1-60](), [zml/buffer.zig:25-77](), [pjrt/pjrt.zig:85-132](), [zml/pjrtx.zig:14-46](), [zml/exe.zig:13-62]()

## Runtime Architecture

ZML abstracts hardware using a layered approach, moving from low-level C FFI to high-level Zig structures that manage multi-device sharding.

**Runtime Layer Organization**

```mermaid
graph TB
    subgraph "ApplicationLayer"
        UserCode["User Application"]
    end
    
    subgraph "ZMLRuntimeAPI"
        Platform["zml.Platform<br/>platform.zig<br/>pjrt_api, pjrt_client"]
        Buffer["zml.Buffer<br/>buffer.zig<br/>_shape, _shards"]
        Exe["zml.Exe<br/>exe.zig<br/>input/output shapes"]
    end
    
    subgraph "PJRTWrapperLayer"
        PjrtX["pjrtx.zig"]
        ClientX["Client"]
        BufferX["CustomCallBuffer"]
    end
    
    subgraph "PJRTCAPIBindings"
        PjrtCore["pjrt.zig"]
        ApiCore["Api struct"]
        ClientCore["c.PJRT_Api"]
        DeviceCore["c.PJRT_Device"]
        FFI["ffi.zig"]
    end
    
    subgraph "HardwareRuntimePlugins"
        CPU["libpjrt_cpu.so"]
        CUDA["libpjrt_cuda.so"]
        ROCM["libpjrt_rocm.so"]
        TPU["libpjrt_tpu.so"]
    end
    
    UserCode --> Platform
    UserCode --> Buffer
    UserCode --> Exe
    
    Platform --> ClientX
    Buffer --> BufferX
    Exe --> ClientX
    
    PjrtX --> ClientX
    ClientX --> ClientCore
    
    PjrtCore --> ApiCore
    ApiCore --> ClientCore
    ApiCore --> DeviceCore
    
    ApiCore --> CPU
    ApiCore --> CUDA
    ApiCore --> ROCM
    ApiCore --> TPU
    
    PjrtCore --> FFI
```

**ZML Runtime Layers**

| Layer | Components | Responsibility |
|-------|------------|----------------|
| **Application API** | `zml.Platform`, `zml.Buffer`, `zml.Exe` | High-level Zig API for device management and memory [zml/zml.zig:17-42](). |
| **PJRT Wrapper** | `zml.pjrtx` | Ergonomic wrappers for compilation and data type conversion [zml/pjrtx.zig:14-46](). |
| **PJRT C API** | `pjrt` | Low-level C FFI and struct size reflection for the PJRT spec [pjrt/pjrt.zig:85-98](). |
| **FFI Extensions** | `pjrt.ffi` | Support for custom calls, device memory allocation, and streams [pjrt/ffi.zig:81-145](). |
| **Hardware Plugins** | `.so` / `.dylib` | Vendor-specific implementations (XLA, CUDA, ROCm, etc.). |

Sources: [zml/platform.zig:117-147](), [zml/buffer.zig:25-38](), [pjrt/pjrt.zig:85-98](), [zml/pjrtx.zig:14-46](), [pjrt/ffi.zig:1-28]()

## Runtime Initialization

Initialization involves loading the hardware-specific dynamic library and creating a `pjrt.Client` which manages the physical devices.

**Initialization Workflow**

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant P as "zml.Platform"
    participant R as "platforms (pkg)"
    participant Api as "pjrt.Api"
    participant Client as "pjrt.Client"
    
    App->>P: Platform.init(allocator, io, target, opts)
    P->>R: platforms.load(allocator, io, target)
    R->>Api: Api.loadFrom(library_path)
    Note over Api: dlopen() + GetPjrtApi()
    Api-->>P: *const Api
    
    P->>Client: Client.init(api, named_values)
    Note over Client: PJRT_Client_Create
    Client-->>P: *pjrt.Client
    
    P->>P: Enumerate Devices & Memories
    P-->>App: *Platform
```

1. **API Discovery**: `pjrt.Api.loadFrom` uses `std.DynLib` to load the plugin and look up the `GetPjrtApi` symbol [pjrt/pjrt.zig:99-139]().
2. **Client Creation**: `zml.Platform` initialization calls the PJRT API to create a client, typically managed via `loadOrGetApi` [zml/platform.zig:52-61]().
3. **Hardware Enumeration**: The `zml.Platform` queries addressable devices [zml/platform.zig:124-147]() and memories [zml/platform.zig:75-84]() to build a local topology map.

For detailed information on API discovery, client creation, error codes, and FFI extensions, see [PJRT Interface](#3.1).

Sources: [zml/platform.zig:52-61](), [pjrt/pjrt.zig:99-139](), [zml/platform.zig:124-147]()

## Memory and Buffer Management

ZML distinguishes between host-side memory and accelerator `Buffer` objects. A `zml.Buffer` can be sharded across multiple physical devices.

**Buffer Entity Relationship**

```mermaid
graph LR
    subgraph "zml.Buffer (buffer.zig)"
        ZBuffer["Buffer struct"]
        ZShards["_shards: BoundedArray"]
    end
    
    subgraph "pjrt.Buffer (pjrt.zig)"
        PBuffer["*pjrt.Buffer (Opaque)"]
    end
    
    subgraph "Hardware (platform.zig)"
        Device["Device struct"]
        Memory["Memory struct"]
    end
    
    ZBuffer --> ZShards
    ZShards --> PBuffer
    PBuffer --> Device
    Device --> Memory
```

- **Sharding**: A single `zml.Buffer` can represent a tensor distributed across devices. The `_shards` array holds the underlying `pjrt.Buffer` handles [zml/buffer.zig:30-37]().
- **Memory Kinds**: ZML tracks if memory is `.device`, `.host_pinned`, or `.host_unpinned` via `Memory.Kind` to optimize DMA transfers [zml/platform.zig:64-69]().
- **Allocation**: Buffers can be created from raw bytes via `fromBytes` [zml/buffer.zig:158-160](), from existing slices, or as uninitialized placeholders.

For details on platform initialization, device selection, DMA allocators, and buffer pools, see [Platform and Buffer Management](#3.2).

Sources: [zml/buffer.zig:25-37](), [zml/platform.zig:63-69](), [zml/buffer.zig:103-154]()

## Execution Model

Execution is managed by the `zml.Exe` struct, which wraps a `pjrt.LoadedExecutable`. It handles the mapping of high-level ZML Buffers to the flat arrays of pointers required by the PJRT C API.

1. **Compilation**: An MLIR module is compiled into a `pjrt.LoadedExecutable` using `pjrtx.Client.compile` [zml/pjrtx.zig:17-46]().
2. **Argument Preparation**: `Exe.Arguments` translates structured Zig data into sharded buffer pointers for the hardware.
3. **Invocation**: The executable is launched on the hardware. This is typically asynchronous; users can call `buffer.await(io)` to synchronize.

For asynchronous compilation patterns, parallel weight loading, event synchronization, and the `zio` async runtime integration, see [Asynchronous Execution](#3.4).

Sources: [zml/exe.zig:13-62](), [zml/pjrtx.zig:17-46]()

## Supported Backends and Hardware Acceleration

ZML supports multiple hardware backends through its platform abstraction and plugin-based architecture. Availability is determined at build time via Bazel flags and runtime detection.

| Backend | Target Enum | Description |
|---------|-------------|-------------|
| **CPU** | `.cpu` | Default fallback using XLA's CPU runtime [zml/platform.zig:43](). |
| **CUDA** | `.cuda` | NVIDIA GPU support via PJRT plugins [zml/platform.zig:43](). |
| **ROCm** | `.rocm` | AMD GPU support using HIP and ROCm plugins [zml/platform.zig:43](). |
| **TPU** | `.tpu` | Google Cloud TPU acceleration [zml/platform.zig:43](). |
| **Neuron** | `.neuron` | AWS Inferentia and Trainium support [zml/platform.zig:43](). |
| **Metal** | `.metal` | Apple Silicon GPU support [zml/platform.zig:43](). |
| **OneAPI** | `.oneapi` | Intel accelerator support [zml/platform.zig:43](). |

For details on multi-accelerator support, platform preference ordering, and runtime detection, see [Hardware Acceleration](#3.3).

Sources: [zml/platform.zig:7-8](), [zml/platform.zig:37-50](), [zml/platform.zig:92-102]()

## Distributed Execution and Sharding

ZML supports multi-device and multi-node execution through explicit sharding specifications, physical/logical mesh topologies, and automated partitioners (GSPMD and Shardy).

For documentation on `zml.Sharding`, `PhysicalMesh`/`LogicalMesh`, partition specs, collectives (`allReduce`), and sharding examples, see [Sharding and Distributed Execution](#3.5).

Sources: [zml/platform.zig:14-15](), [zml/buffer.zig:15-16]()

---


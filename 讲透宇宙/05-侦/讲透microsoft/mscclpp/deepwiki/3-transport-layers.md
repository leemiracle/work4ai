<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 3 Transport Layers · fetched 2026-11-24 -->

# Transport Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/switch_channel.hpp](include/mscclpp/switch_channel.hpp)
- [python/csrc/switch_channel_py.cpp](python/csrc/switch_channel_py.cpp)
- [python/mscclpp_benchmark/allreduce.cu](python/mscclpp_benchmark/allreduce.cu)
- [python/test/nvls_test.cu](python/test/nvls_test.cu)

</details>



The transport layers in MSCCL++ provide the fundamental communication mechanisms for data transfer between processes and devices. This system abstracts different network and inter-device communication protocols through a common `Connection` interface, enabling efficient data movement across CUDA IPC, InfiniBand, and NVLink Switch (NVLS) transports.

For device-side communication primitives that use these transports, see [Device-Side Primitives](#4). For the higher-level orchestration layer that manages these connections, see [Communicator and Connection](#2.4).

## Transport Architecture Overview

The transport layer implements a design where transport-specific connection types provide a unified interface for data operations regardless of the underlying hardware mechanism. While the base `Connection` class defines the standard host-side interface, specialized handles like `SwitchChannelDeviceHandle` or `MemoryChannelDeviceHandle` are used for direct device-side operations.

### Connection and Channel Entity Mapping

```mermaid
graph TD
    subgraph "Host Space (C++ Classes)"
        C[Connection]
        NC[NvlsConnection]
        SC[SwitchChannel]
    end

    subgraph "Device Space (CUDA Kernels)"
        MCDH["MemoryChannelDeviceHandle"]
        SCDH["SwitchChannelDeviceHandle"]
    end

    subgraph "Transport Implementations"
        IB["InfiniBand (IbQp/IbMr)"]
        IPC["CUDA IPC"]
        NVLS["NVLink Switch (Multicast)"]
    end

    C --> IB
    C --> IPC
    NC --> NVLS
    SC --> SCDH
    MCDH -.-> C
    SCDH -.-> NC
```
Sources: [include/mscclpp/switch_channel.hpp:14-28](), [include/mscclpp/switch_channel.hpp:30-47](), [python/mscclpp_benchmark/allreduce.cu:127-130]()

## Supported Transport Types

MSCCL++ supports three primary transport types, each optimized for specific hardware topologies:

| Transport | Use Case | Key Code Entities | Child Page |
|-----------|----------|-------------------|------------|
| **InfiniBand (IB)** | High-performance inter-node | `IbCtx`, `IbMr`, `IbQp` | [InfiniBand (IB) Transport](#3.1) |
| **CUDA IPC** | Same-node GPU-to-GPU | `CudaIpcConnection` | [CUDA IPC Transport](#3.2) |
| **NVLS** | NVLink Switch Multicast | `NvlsConnection`, `SwitchChannel` | [NVLS (NVLink Switch) Transport](#3.3) |

### InfiniBand (IB) Transport
The IB transport handles high-performance RDMA communication. It manages InfiniBand Contexts (`IbCtx`), Memory Regions (`IbMr`), and Queue Pairs (`IbQp`) to facilitate direct hardware-offloaded data transfers between nodes.
For details, see [InfiniBand (IB) Transport](#3.1).

### CUDA IPC Transport
CUDA Inter-Process Communication is used for high-bandwidth, low-latency data transfers between GPUs on the same node. It allows one process to open a memory handle from another process for direct peer-to-peer access.
For details, see [CUDA IPC Transport](#3.2).

### NVLS (NVLink Switch) Transport
NVLS leverages NVIDIA's Virtual Link Switch hardware to perform multicast operations. This transport uses `NvlsConnection` to manage multicast groups and `SwitchChannel` to provide device-side handles for `multimem` instructions.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Conn as "NvlsConnection"
    participant Dev as "SwitchChannelDeviceHandle"
    
    App->>Conn: bindAllocatedMemory(devicePtr, size)
    Conn-->>App: SwitchChannel
    App->>Dev: deviceHandle()
    Note over Dev: Inside CUDA Kernel
    Dev->>Dev: multimemLoadReduce()
    Dev->>Dev: multimemStore()
```
Sources: [include/mscclpp/switch_channel.hpp:42-42](), [python/test/nvls_test.cu:42-45]()

For details, see [NVLS (NVLink Switch) Transport](#3.3).

## Device-Side Integration

Transports are often consumed on the device through "Channels". For example, `MemoryChannelDeviceHandle` provides `read`, `write`, and `signal/wait` primitives that abstract the underlying transport for the GPU kernel.

```cpp
// Example of transport usage in a kernel via MemoryChannelDeviceHandle
// [python/mscclpp_benchmark/allreduce.cu:153-160]
val = memChans[peerIdx].read<int4>(indexOffset4 + idx);
tmp = add_vectors<TYPE>(tmp, val);
memChans[peerIdx].write<int4>(indexOffset4 + idx, tmp);
```

Similarly, NVLS operations use specialized device handles to invoke hardware multicast:
```cpp
// Example of NVLS multicast usage in a kernel
// [python/test/nvls_test.cu:43-44]
mscclpp::f32x4 val = mscclpp::SwitchChannelDeviceHandle::multimemLoadReduce(mc_ptr + idx);
mscclpp::SwitchChannelDeviceHandle::multimemStore(val, mc_ptr + idx);
```

Sources: [python/mscclpp_benchmark/allreduce.cu:153-160](), [python/test/nvls_test.cu:43-44]()

## Connection Lifecycle

Connections are typically established during the initialization phase of a `Communicator`. For collective-specific transports like NVLS, the `connectNvlsCollective` function orchestrates the setup across all participating ranks.

```cpp
// [include/mscclpp/switch_channel.hpp:60-61]
std::shared_ptr<NvlsConnection> connectNvlsCollective(
    std::shared_ptr<Communicator> comm, 
    std::vector<int> allRanks, 
    size_t bufferSize);
```

Sources: [include/mscclpp/switch_channel.hpp:60-61]()

---


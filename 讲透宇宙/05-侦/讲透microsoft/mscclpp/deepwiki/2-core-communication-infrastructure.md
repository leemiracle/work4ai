<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 2 Core Communication Infrastructure · fetched 2026-11-24 -->

# Core Communication Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/core.hpp](include/mscclpp/core.hpp)

</details>



## Purpose and Scope

This document provides an overview of the fundamental communication components that form the backbone of MSCCL++. The core infrastructure abstracts transport mechanisms, manages resources, and orchestrates inter-process communication between GPU nodes. It provides the necessary primitives for both low-latency signaling and high-throughput data movement.

For detailed coverage of specific subsystems, see the following child pages:
*   [Proxy System and FIFO Mechanism](#2.1) — Details the asynchronous GPU-to-CPU communication via triggers.
*   [Bootstrap and Rank Discovery](#2.2) — Explains the `TcpBootstrap` system for initial process group setup.
*   [Memory Registration and Management](#2.3) — Covers `RegisteredMemory` for inter-process and InfiniBand memory handling.
*   [Communicator and Connection](#2.4) — Describes the orchestration layer and transport abstractions.

## Architecture Overview

The core communication infrastructure is built around several key abstractions that work together to enable efficient GPU-to-GPU communication across different transport mechanisms.

### Core Infrastructure Components

The following diagram maps high-level functional blocks to their corresponding C++ classes and internal components.

```mermaid
graph TB
    subgraph "High-Level Orchestration"
        COMM["Communicator<br/>(src/include/communicator.hpp)"]
        CONTEXT["Context<br/>(src/include/context.hpp)"]
    end
    
    subgraph "Connection Abstraction Layer"
        CONN_BASE["Connection (base class)<br/>(include/mscclpp/connection.hpp)"]
        CUDA_IPC["CudaIpcConnection<br/>(src/connection.cc)"]
        IB_CONN["IBConnection<br/>(src/connection.cc)"]
        ETH_CONN["EthernetConnection<br/>(src/connection.cc)"]
    end
    
    subgraph "Synchronization Primitives"
        H2D_SEM["Host2DeviceSemaphore"]
        H2H_SEM["Host2HostSemaphore"] 
        D2D_SEM["MemoryDevice2DeviceSemaphore"]
        SEM_STUB["Semaphore::Impl::Stub<br/>(src/semaphore.cc)"]
    end
    
    subgraph "Memory Management"
        REG_MEM["RegisteredMemory<br/>(include/mscclpp/registered_memory.hpp)"]
        ENDPOINT["Endpoint<br/>(include/mscclpp/endpoint.hpp)"]
    end
    
    subgraph "Bootstrap & Discovery"
        BOOTSTRAP["TcpBootstrap<br/>(include/mscclpp/core.hpp)"]
        UNIQUE_ID["UniqueId<br/>(include/mscclpp/core.hpp)"]
    end
    
    COMM --> CONTEXT
    COMM --> BOOTSTRAP
    CONTEXT --> CONN_BASE
    CONTEXT --> REG_MEM
    CONTEXT --> ENDPOINT
    
    CONN_BASE --> CUDA_IPC
    CONN_BASE --> IB_CONN
    CONN_BASE --> ETH_CONN
    
    COMM --> H2D_SEM
    COMM --> H2H_SEM
    COMM --> D2D_SEM
    
    H2D_SEM --> SEM_STUB
    H2H_SEM --> SEM_STUB
    D2D_SEM --> SEM_STUB
```

**Sources:** [src/include/communicator.hpp:59-83](), [include/mscclpp/connection.hpp:18-90](), [src/include/context.hpp:38-45](), [include/mscclpp/semaphore.hpp:16-106](), [include/mscclpp/core.hpp:109-172]()

## Core Components

### Context: Resource Management Hub

The `Context` class (defined in [src/include/context.hpp:38-45]()) serves as the central resource manager. It maintains transport-specific resources and provides factory methods for creating communication primitives. It acts as a container for InfiniBand contexts and CUDA IPC streams, ensuring that resources are shared efficiently across multiple connections.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Context::Impl::ibContexts_` | InfiniBand context management | `getIbContext()` |
| `Context::Impl::ipcStreams_` | CUDA IPC stream management | `getIpcStream()` |
| `Context` | Public interface | `registerMemory()`, `createEndpoint()` |

**Sources:** [src/context.cc:46-113](), [src/include/context.hpp:38-45]()

### Communicator: High-Level Orchestration

The `Communicator` (defined in [src/include/communicator.hpp:59-83]()) provides the main interface for establishing connections and coordinating communication between processes. It utilizes the `Bootstrap` for out-of-band metadata exchange (such as memory handles or endpoint information) during the connection phase.

```mermaid
graph TB
    subgraph "Communicator Operations"
        SEND_MEM["sendMemory()"]
        RECV_MEM["recvMemory()"]
        CONNECT["connect()"]
        BUILD_SEM["buildSemaphore()"]
    end
    
    subgraph "Internal State Management"
        LAST_RECV["lastRecvItems_<br/>(std::list&lt;RecvItem&gt;)"]
        LOCAL_MEM["localRecvMemories_<br/>(std::map&lt;int, RegisteredMemory&gt;)"]
        CONN_INFO["connectionInfos_<br/>(std::map&lt;int, ConnectionInfo&gt;)"]
    end
    
    subgraph "Dependencies"
        BOOTSTRAP_DEP["Bootstrap<br/>(include/mscclpp/core.hpp)"]
        CONTEXT_DEP["Context<br/>(src/include/context.hpp)"]
    end
    
    SEND_MEM --> LOCAL_MEM
    RECV_MEM --> LAST_RECV
    CONNECT --> CONN_INFO
    BUILD_SEM --> LAST_RECV
    
    SEND_MEM --> BOOTSTRAP_DEP
    RECV_MEM --> BOOTSTRAP_DEP
    CONNECT --> CONTEXT_DEP
```

**Sources:** [src/communicator.cc:11-172](), [src/include/communicator.hpp:59-83]()

### Connection Abstractions

The `Connection` hierarchy provides a unified interface for different transport mechanisms while handling transport-specific optimizations. All connections support basic RDMA-like operations such as `write()`.

| Connection Type | Transport | Primary Use Case | Key Operations |
|----------------|-----------|------------------|----------------|
| `CudaIpcConnection` | `Transport::CudaIpc` | Same-node GPU communication | `cudaMemcpyAsync` via IPC handles |
| `IBConnection` | InfiniBand (IB) | Cross-node RDMA | `ibv_post_send` for RDMA Write |
| `EthernetConnection` | `Transport::Ethernet` | TCP-based fallback | Buffered socket `send`/`recv` |

**Sources:** [src/connection.cc:21-424](), [include/mscclpp/connection.hpp:18-90]()

### Synchronization Primitives

MSCCL++ provides specialized semaphore types for different synchronization boundaries, all inheriting from a common logic but optimized for their respective paths:

*   **Host2DeviceSemaphore**: Used for host threads to signal GPU kernels. Defined in [include/mscclpp/semaphore.hpp:16-44]().
*   **Host2HostSemaphore**: Facilitates cross-process host coordination using polling. Defined in [include/mscclpp/semaphore.hpp:47-78]().
*   **MemoryDevice2DeviceSemaphore**: Enables direct GPU-to-GPU signaling via memory operations, bypassing the CPU for low-latency synchronization. Defined in [include/mscclpp/semaphore.hpp:81-106]().

**Sources:** [src/semaphore.cc:15-198](), [include/mscclpp/semaphore.hpp:16-106]()

## Communication Flow

Establishing a connection involves an out-of-band exchange of endpoint information via the `Bootstrap` system before the high-performance data path is ready.

### Connection Establishment Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Comm as "Communicator"
    participant Bootstrap as "TcpBootstrap"
    participant Context as "Context"
    participant Conn as "Connection"
    participant Remote as "Remote Process"
    
    App->>Comm: connect(remoteRank, tag, transport)
    Comm->>Context: createEndpoint(transport)
    Context-->>Comm: localEndpoint
    
    Comm->>Bootstrap: send(localEndpoint.serialize(), remoteRank, tag)
    Bootstrap->>Remote: TCP message (UniqueId based)
    
    par Async receive
        Comm->>Bootstrap: recv(data, remoteRank, tag)
        Bootstrap-->>Comm: remoteEndpoint data
        Comm->>Context: connect(localEndpoint, remoteEndpoint)
        Context-->>Comm: Connection object
    end
    
    Context->>Conn: Instantiate transport-specific connection
    alt Transport::CudaIpc
        Conn->>Conn: CudaIpcConnection setup [src/connection.cc:42]
    else Transport::IB
        Conn->>Conn: IBConnection setup [src/connection.cc:118]
    end
    
    Comm-->>App: std::shared_future<Connection>
```

**Sources:** [src/communicator.cc:102-135](), [src/context.cc:71-111](), [include/mscclpp/core.hpp:147-172]()

## Transport Layer Abstraction

The infrastructure selects the appropriate `Connection` implementation based on the requested `Transport` type and hardware availability.

| Transport | Mechanism | Memory Requirements | Synchronization |
|-----------|-----------|-------------------|-----------------|
| **CudaIpc** | Direct GPU memory mapping | CUDA IPC handles | Stream synchronization |
| **InfiniBand** | RDMA operations | Registered host/device memory | Completion queue (CQ) polling |
| **Ethernet** | TCP socket buffering | Host buffer management | Socket blocking/async |

The transport selection logic is encapsulated within `Context::connect()`, which validates compatibility between local and remote endpoints before instantiating the concrete connection type.

**Sources:** [src/context.cc:71-111](), [src/connection.cc:42-114](), [src/connection.cc:118-133](), [src/connection.cc:233-272]()

---


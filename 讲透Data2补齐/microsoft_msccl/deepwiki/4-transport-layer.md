<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl · page 4 Transport Layer · fetched 2026-11-22 -->

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/transport.h](src/include/transport.h)
- [src/transport.cc](src/transport.cc)
- [src/transport/coll_net.cc](src/transport/coll_net.cc)
- [src/transport/net.cc](src/transport/net.cc)
- [src/transport/p2p.cc](src/transport/p2p.cc)
- [src/transport/shm.cc](src/transport/shm.cc)

</details>



The Transport Layer provides an abstraction interface for different peer-to-peer communication methods in MSCCL. It handles the selection, setup, and management of communication channels between GPUs across different connectivity scenarios, from direct GPU-to-GPU communication to network-based transfers. This layer sits between the higher-level collective operations and the actual hardware communication mechanisms.

For information about the topology discovery that informs transport selection, see [Topology Discovery and Hardware Mapping](#2.1). For details about the proxy system that handles network communication offload, see [MSCCL Algorithm System](#3.4).

## Transport Architecture Overview

The transport system is built around a pluggable architecture with four distinct transport types, each optimized for different communication scenarios and hardware topologies.

```mermaid
graph TB
    subgraph "Transport Selection"
        selectTransport["selectTransport&lt;type&gt;()"]
        TransportArray["ncclTransports[NTRANSPORTS]"]
        CanConnect["transport-&gt;canConnect()"]
    end
    
    subgraph "Transport Types"
        P2P["TRANSPORT_P2P<br/>p2pTransport<br/>Priority: 0"]
        SHM["TRANSPORT_SHM<br/>shmTransport<br/>Priority: 1"] 
        NET["TRANSPORT_NET<br/>netTransport<br/>Priority: 2"]
        COLLNET["TRANSPORT_COLLNET<br/>collNetTransport<br/>Priority: 3"]
    end
    
    subgraph "Transport Interface"
        ncclTransport["ncclTransport"]
        ncclTransportComm["ncclTransportComm"]
        SendOps["send: setup, connect, free"]
        RecvOps["recv: setup, connect, free"]
        ProxyOps["proxy: setup, connect, free, progress"]
    end
    
    subgraph "Connection Management"
        ncclConnector["ncclConnector"]
        TransportResources["transportResources"]
        ProxyConnection["proxyConn"]
    end
    
    selectTransport --> TransportArray
    TransportArray --> P2P
    TransportArray --> SHM
    TransportArray --> NET
    TransportArray --> COLLNET
    
    P2P --> ncclTransport
    SHM --> ncclTransport
    NET --> ncclTransport
    COLLNET --> ncclTransport
    
    ncclTransport --> ncclTransportComm
    ncclTransportComm --> SendOps
    ncclTransportComm --> RecvOps
    ncclTransportComm --> ProxyOps
    
    ncclTransportComm --> ncclConnector
    ncclConnector --> TransportResources
    ncclConnector --> ProxyConnection
```

Sources: [src/transport.cc:13-23](), [src/include/transport.h:15-19](), [src/include/transport.h:59-64]()

The core transport selection mechanism iterates through available transports in priority order, checking connectivity and capabilities for each peer pair:

```mermaid
graph LR
    subgraph "Transport Priority Order"
        Start["Transport Selection Start"]
        TryP2P["Try P2P<br/>busIdToCudaDev()<br/>cudaDeviceCanAccessPeer()"]
        TrySHM["Try SHM<br/>hostHash comparison<br/>shmDev comparison"]
        TryNET["Try NET<br/>ncclTopoGetNetDev()<br/>ncclParamNetDisableIntra()"]
        TryCOLLNET["Try COLLNET<br/>Always available"]
        Success["Transport Selected<br/>transportComm assigned"]
        Fail["No Transport Found<br/>ncclSystemError"]
    end
    
    Start --> TryP2P
    TryP2P -->|"canConnect() == 0"| TrySHM
    TryP2P -->|"canConnect() == 1"| Success
    TrySHM -->|"canConnect() == 0"| TryNET
    TrySHM -->|"canConnect() == 1"| Success
    TryNET -->|"canConnect() == 0"| TryCOLLNET
    TryNET -->|"canConnect() == 1"| Success
    TryCOLLNET -->|"canConnect() == 0"| Fail
    TryCOLLNET -->|"canConnect() == 1"| Success
```

Sources: [src/transport.cc:26-45](), [src/transport/p2p.cc:55-118](), [src/transport/shm.cc:37-53](), [src/transport/net.cc:137-148]()

## Transport Selection Process

Transport selection occurs during the P2P setup phase, where the `selectTransport` template function determines the optimal communication method for each peer pair:

```mermaid
graph TD
    subgraph "ncclTransportP2pSetup Process"
        P2pSetup["ncclTransportP2pSetup()"]
        ConnectMasks["connectRecv[], connectSend[]<br/>channel masks"]
        BootstrapLoop["Bootstrap exchange loop<br/>i=1 to nRanks-1"]
        SelectSend["selectTransport&lt;1&gt;()<br/>for send channels"]
        SelectRecv["selectTransport&lt;0&gt;()<br/>for recv channels"]
    end
    
    subgraph "Per-Channel Selection"
        ChannelLoop["for c=0 to MAXCHANNELS"]
        CheckMask["recvMask & (1&lt;&lt;c)"]
        CallCanConnect["transport-&gt;canConnect()"]
        CallSetup["transportComm-&gt;setup()"]
        AssignComm["connector-&gt;transportComm"]
    end
    
    subgraph "Bootstrap Exchange"
        BootstrapSend["bootstrapSend()"]
        BootstrapRecv["bootstrapRecv()"]
        ConnectCall["transportComm-&gt;connect()"]
        DeviceMemcpy["cudaMemcpyAsync to device"]
    end
    
    P2pSetup --> ConnectMasks
    ConnectMasks --> BootstrapLoop
    BootstrapLoop --> SelectSend
    BootstrapLoop --> SelectRecv
    SelectSend --> ChannelLoop
    SelectRecv --> ChannelLoop
    ChannelLoop --> CheckMask
    CheckMask --> CallCanConnect
    CallCanConnect --> CallSetup
    CallSetup --> AssignComm
    AssignComm --> BootstrapSend
    BootstrapSend --> BootstrapRecv
    BootstrapRecv --> ConnectCall
    ConnectCall --> DeviceMemcpy
```

Sources: [src/transport.cc:72-149](), [src/transport.cc:26-45]()

## Individual Transport Types

### P2P Transport

The P2P transport enables direct GPU-to-GPU communication using CUDA IPC mechanisms or direct memory access for same-process scenarios.

| Component | Description | File Location |
|-----------|-------------|---------------|
| `p2pCanConnect` | Validates P2P capability between peers | [src/transport/p2p.cc:55-118]() |
| `p2pSendSetup`/`p2pRecvSetup` | Allocates IPC memory handles and buffers | [src/transport/p2p.cc:166-247]() |
| `p2pSendConnect`/`p2pRecvConnect` | Maps remote memory and sets up buffer pointers | [src/transport/p2p.cc:250-297]() |
| `p2pProxySetup` | Proxy-side memory allocation for IPC | [src/transport/p2p.cc:315-331]() |

Key data structures:
- `p2pConnectInfo`: Contains rank, read flag, and `ncclP2pBuff` with IPC handle
- `p2pSendResources`/`p2pRecvResources`: Manage device memory pointers and IPC handles

Sources: [src/transport/p2p.cc:16-34](), [src/transport/p2p.cc:339-344]()

### Shared Memory Transport  

The SHM transport uses POSIX shared memory segments for intra-node communication between different processes.

| Component | Description | File Location |
|-----------|-------------|---------------|
| `shmCanConnect` | Checks hostHash and shmDev compatibility | [src/transport/shm.cc:37-53]() |
| `shmSendSetup`/`shmRecvSetup` | Creates shared memory segments | [src/transport/shm.cc:58-95]() |
| `shmSendConnect`/`shmRecvConnect` | Maps shared memory and sets up buffer access | [src/transport/shm.cc:98-143]() |

The SHM transport creates separate shared memory regions for send and receive operations, with buffer space allocated based on protocol requirements.

Sources: [src/transport/shm.cc:10-32](), [src/transport/shm.cc:161-166]()

### Network Transport

The NET transport handles communication over network interfaces, supporting both socket-based and InfiniBand communication with optional GPU Direct RDMA (GDR).

```mermaid
graph TB
    subgraph "NET Transport Components"
        NetSetup["sendSetup()/recvSetup()"]
        NetConnect["sendConnect()/recvConnect()"]
        NetProgress["sendProxyProgress()/recvProxyProgress()"]
    end
    
    subgraph "Memory Management"
        ConnectMap["connectMap structure"]
        SharedBuffers["sharedBuffersInit()"]
        GdrMemory["GDR Copy support<br/>ncclGdrCudaCalloc()"]
        NetRegMr["ncclNetRegMr()"]
    end
    
    subgraph "Proxy Operations"
        ProxySetup["sendProxySetup()/recvProxySetup()"]
        ProxyConnect["sendProxyConnect()/recvProxyConnect()"]
        ProxyFree["sendProxyFree()/recvProxyFree()"]
        NetSendComm["ncclNetConnect()"]
        NetRecvComm["ncclNetAccept()"]
    end
    
    NetSetup --> ProxySetup
    NetConnect --> ProxyConnect
    NetProgress --> ProxyFree
    
    ProxySetup --> ConnectMap
    ProxyConnect --> NetSendComm
    ProxyConnect --> NetRecvComm
    ProxyConnect --> SharedBuffers
    ProxyConnect --> GdrMemory
    ProxyConnect --> NetRegMr
```

Sources: [src/transport/net.cc:166-224](), [src/transport/net.cc:355-426](), [src/transport/net.cc:774-1053]()

### Collective Network Transport

The COLLNET transport provides optimized collective operations using specialized network hardware or software implementations.

Key characteristics:
- Groups multiple sub-operations for collective efficiency (`COLLNET_GROUP_NSUBS = 8`)
- Uses `collNetIallreduce` for non-blocking collective operations
- Implements request queues (`reqSlot`) for coordinating operations
- Supports shared buffer management across multiple channels

Sources: [src/transport/coll_net.cc:27-29](), [src/transport/coll_net.cc:555-793]()

## Connection Lifecycle

The connection lifecycle follows a consistent pattern across all transport types:

1. **Setup Phase**: `transportComm->setup()` prepares connection information
2. **Connect Phase**: `transportComm->connect()` establishes the actual connection  
3. **Operational Phase**: Data transfer through established connections
4. **Cleanup Phase**: `transportComm->free()` releases resources

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Transport as "Transport Layer"
    participant Proxy as "Proxy Process"
    participant Network as "Network/Hardware"
    
    App->>Transport: ncclTransportP2pSetup()
    Transport->>Transport: selectTransport()
    Transport->>Proxy: proxySetup()
    Proxy->>Network: Hardware-specific setup
    Network-->>Proxy: Setup complete
    Proxy-->>Transport: Setup response
    Transport->>App: Bootstrap exchange
    App->>Transport: transportComm->connect()
    Transport->>Proxy: proxyConnect()
    Proxy->>Network: Establish connection
    Network-->>Proxy: Connection established
    Proxy-->>Transport: Connection info
    Transport-->>App: Ready for data transfer
```

Sources: [src/transport.cc:72-149](), [src/transport/net.cc:435-598]()

## Proxy Integration

Network-based transports integrate with the proxy system for offloading communication operations from the main application threads. The proxy handles:

- Connection establishment and management
- Progress tracking for asynchronous operations  
- Shared buffer coordination
- Network-specific optimizations (GDR, shared communications)

The proxy interface is defined through the `ncclTransportComm` structure with functions for `proxySetup`, `proxyConnect`, `proxyFree`, and `proxyProgress`.

Sources: [src/include/transport.h:48-57](), [src/transport/net.cc:428-770]()

---


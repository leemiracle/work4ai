<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-elements · page 4 Network and Communication Elements · fetched 2026-11-22 -->

# Network and Communication Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ember/pyember.py](src/sst/elements/ember/pyember.py)
- [src/sst/elements/firefly/hadesSHMEM.cc](src/sst/elements/firefly/hadesSHMEM.cc)
- [src/sst/elements/firefly/hadesSHMEM.h](src/sst/elements/firefly/hadesSHMEM.h)
- [src/sst/elements/firefly/nic.cc](src/sst/elements/firefly/nic.cc)
- [src/sst/elements/firefly/nic.h](src/sst/elements/firefly/nic.h)
- [src/sst/elements/firefly/nicArbitrateDMA.h](src/sst/elements/firefly/nicArbitrateDMA.h)
- [src/sst/elements/firefly/nicEntryBase.cc](src/sst/elements/firefly/nicEntryBase.cc)
- [src/sst/elements/firefly/nicEntryBase.h](src/sst/elements/firefly/nicEntryBase.h)
- [src/sst/elements/firefly/nicEvents.h](src/sst/elements/firefly/nicEvents.h)
- [src/sst/elements/firefly/nicMsgStream.cc](src/sst/elements/firefly/nicMsgStream.cc)
- [src/sst/elements/firefly/nicMsgStream.h](src/sst/elements/firefly/nicMsgStream.h)
- [src/sst/elements/firefly/nicRdmaStream.cc](src/sst/elements/firefly/nicRdmaStream.cc)
- [src/sst/elements/firefly/nicRdmaStream.h](src/sst/elements/firefly/nicRdmaStream.h)
- [src/sst/elements/firefly/nicRecvCtx.cc](src/sst/elements/firefly/nicRecvCtx.cc)
- [src/sst/elements/firefly/nicRecvCtx.h](src/sst/elements/firefly/nicRecvCtx.h)
- [src/sst/elements/firefly/nicRecvEntry.h](src/sst/elements/firefly/nicRecvEntry.h)
- [src/sst/elements/firefly/nicRecvMachine.cc](src/sst/elements/firefly/nicRecvMachine.cc)
- [src/sst/elements/firefly/nicRecvMachine.h](src/sst/elements/firefly/nicRecvMachine.h)
- [src/sst/elements/firefly/nicRecvStream.cc](src/sst/elements/firefly/nicRecvStream.cc)
- [src/sst/elements/firefly/nicRecvStream.h](src/sst/elements/firefly/nicRecvStream.h)
- [src/sst/elements/firefly/nicSendEntry.h](src/sst/elements/firefly/nicSendEntry.h)
- [src/sst/elements/firefly/nicSendMachine.cc](src/sst/elements/firefly/nicSendMachine.cc)
- [src/sst/elements/firefly/nicSendMachine.h](src/sst/elements/firefly/nicSendMachine.h)
- [src/sst/elements/firefly/nicShmem.cc](src/sst/elements/firefly/nicShmem.cc)
- [src/sst/elements/firefly/nicShmem.h](src/sst/elements/firefly/nicShmem.h)
- [src/sst/elements/firefly/nicShmemMove.cc](src/sst/elements/firefly/nicShmemMove.cc)
- [src/sst/elements/firefly/nicShmemMove.h](src/sst/elements/firefly/nicShmemMove.h)
- [src/sst/elements/firefly/nicShmemRecvMachine.h](src/sst/elements/firefly/nicShmemRecvMachine.h)
- [src/sst/elements/firefly/nicShmemSendEntry.h](src/sst/elements/firefly/nicShmemSendEntry.h)
- [src/sst/elements/firefly/nicShmemStream.cc](src/sst/elements/firefly/nicShmemStream.cc)
- [src/sst/elements/firefly/nicShmemStream.h](src/sst/elements/firefly/nicShmemStream.h)
- [src/sst/elements/firefly/thingHeap.h](src/sst/elements/firefly/thingHeap.h)
- [src/sst/elements/firefly/virtNic.cc](src/sst/elements/firefly/virtNic.cc)
- [src/sst/elements/firefly/virtNic.h](src/sst/elements/firefly/virtNic.h)
- [src/sst/elements/kingsley/tests/noc_mesh_32_test.py](src/sst/elements/kingsley/tests/noc_mesh_32_test.py)
- [src/sst/elements/kingsley/tests/refFiles/test_kingsley_noc_mesh_32_test.out](src/sst/elements/kingsley/tests/refFiles/test_kingsley_noc_mesh_32_test.out)
- [src/sst/elements/merlin/Makefile.am](src/sst/elements/merlin/Makefile.am)
- [src/sst/elements/merlin/interfaces/pymerlin-interface.py](src/sst/elements/merlin/interfaces/pymerlin-interface.py)
- [src/sst/elements/merlin/merlin.cc](src/sst/elements/merlin/merlin.cc)
- [src/sst/elements/merlin/pymerlin-base.py](src/sst/elements/merlin/pymerlin-base.py)
- [src/sst/elements/merlin/pymerlin-endpoint.py](src/sst/elements/merlin/pymerlin-endpoint.py)
- [src/sst/elements/merlin/pymerlin.py](src/sst/elements/merlin/pymerlin.py)
- [src/sst/elements/merlin/test/bisection/bisection_test.h](src/sst/elements/merlin/test/bisection/bisection_test.h)
- [src/sst/elements/merlin/tests/dragon_128_test.py](src/sst/elements/merlin/tests/dragon_128_test.py)
- [src/sst/elements/merlin/tests/dragon_128_test_deferred.py](src/sst/elements/merlin/tests/dragon_128_test_deferred.py)
- [src/sst/elements/merlin/tests/hyperx_128_test.py](src/sst/elements/merlin/tests/hyperx_128_test.py)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test.out](src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test.out)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test_deferred.out](src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test_deferred.out)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_hyperx_128_test.out](src/sst/elements/merlin/tests/refFiles/test_merlin_hyperx_128_test.out)
- [src/sst/elements/merlin/topology/dragonfly.cc](src/sst/elements/merlin/topology/dragonfly.cc)
- [src/sst/elements/merlin/topology/dragonfly.h](src/sst/elements/merlin/topology/dragonfly.h)
- [src/sst/elements/merlin/topology/fattree.cc](src/sst/elements/merlin/topology/fattree.cc)
- [src/sst/elements/merlin/topology/fattree.h](src/sst/elements/merlin/topology/fattree.h)
- [src/sst/elements/merlin/topology/hyperx.cc](src/sst/elements/merlin/topology/hyperx.cc)
- [src/sst/elements/merlin/topology/hyperx.h](src/sst/elements/merlin/topology/hyperx.h)
- [src/sst/elements/merlin/topology/mesh.cc](src/sst/elements/merlin/topology/mesh.cc)
- [src/sst/elements/merlin/topology/mesh.h](src/sst/elements/merlin/topology/mesh.h)
- [src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py](src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-fattree.py](src/sst/elements/merlin/topology/pymerlin-topo-fattree.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-hyperx.py](src/sst/elements/merlin/topology/pymerlin-topo-hyperx.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-mesh.py](src/sst/elements/merlin/topology/pymerlin-topo-mesh.py)
- [src/sst/elements/merlin/topology/singlerouter.cc](src/sst/elements/merlin/topology/singlerouter.cc)
- [src/sst/elements/merlin/topology/singlerouter.h](src/sst/elements/merlin/topology/singlerouter.h)
- [src/sst/elements/merlin/topology/torus.cc](src/sst/elements/merlin/topology/torus.cc)
- [src/sst/elements/merlin/topology/torus.h](src/sst/elements/merlin/topology/torus.h)

</details>



This document provides an overview of the network and communication elements in the SST (Structural Simulation Toolkit) framework, focusing on the components that enable network simulation and inter-component communication. It covers the Firefly network interface controller (NIC), Merlin network topologies, and the SHMEM communication API implementation.

## Overview of Network Architecture

The SST network simulation infrastructure consists of several key components that work together to model high-performance computing networks:

```mermaid
graph TB
    subgraph "Network Interface Components"
        NIC["Nic (Firefly)"]
        VNIC["VirtNic (Virtual NIC)"]
        SHMEM["Shmem (PGAS Operations)"]
    end

    subgraph "Network Fabric (Merlin)"
        ROUTER["Router"]
        LINK_CTRL["LinkControl Interface"]
        TOPOLOGIES["Network Topologies"]
    end

    subgraph "Communication Protocols"
        HADES["Hades SHMEM API"]
        SEND_RECV["Send/Receive Operations"]
        RMA["Remote Memory Access"]
    end

    NIC --> LINK_CTRL
    VNIC --> NIC
    HADES --> VNIC
    NIC --> SHMEM
    LINK_CTRL --> ROUTER
    ROUTER --> TOPOLOGIES
```

Sources: [src/sst/elements/firefly/nic.h:57-668](), [src/sst/elements/firefly/nicShmem.h:17-233](), [src/sst/elements/firefly/virtNic.h:17-32]()

## Firefly NIC Component

The Firefly NIC (Network Interface Controller) is the primary component that handles network communication in SST. It provides an interface between compute nodes and the network fabric.

### NIC Architecture

```mermaid
graph TB
    subgraph "Nic Component"
        CORE_LINKS["Core Links (to CPU)"]
        SEND_MACHINES["Send Machines"]
        RECV_MACHINES["Receive Machines"]
        LINK_CONTROL["Link Control"]
        SHMEM_ENGINE["Shmem Engine"]
        MEM_MODEL["Memory Model"]
    end

    subgraph "External Components"
        CPU["CPU Component"]
        NETWORK["Network (Merlin)"]
    end

    CPU --> CORE_LINKS
    CORE_LINKS --> SEND_MACHINES
    CORE_LINKS --> SHMEM_ENGINE
    SEND_MACHINES --> LINK_CONTROL
    LINK_CONTROL --> RECV_MACHINES
    LINK_CONTROL --> NETWORK
    RECV_MACHINES --> CORE_LINKS
    SHMEM_ENGINE --> SEND_MACHINES
    SEND_MACHINES --> MEM_MODEL
    RECV_MACHINES --> MEM_MODEL
```

Sources: [src/sst/elements/firefly/nic.cc:36-356](), [src/sst/elements/firefly/nic.h:57-668]()

The Nic class is the main component that implements the network interface. It handles:

- Communication with CPU cores through virtual NICs (vNics)
- Sending and receiving network packets
- SHMEM (Shared Memory) operations
- Memory operations with configurable latency

Key parameters for the NIC component include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| nid | Node ID on network | -1 |
| verboseLevel | Debug output verbosity | 0 |
| verboseMask | Debug output mask | -1 |
| numVNs | Number of virtual networks | 1 |
| num_vNics | Number of virtual NICs | 1 |
| txDelay_ns | Send delay in nanoseconds | 50 |
| rxMatchDelay_ns | Receive match delay in nanoseconds | 100 |
| hostReadDelay_ns | Host read delay in nanoseconds | 200 |
| numSendMachines | Number of send machines | 1 |
| numRecvNicUnits | Number of receive units | 1 |

Sources: [src/sst/elements/firefly/nic.h:69-126]()

### Send and Receive Machines

The NIC contains dedicated send and receive machines that handle network traffic:

```mermaid
graph TB
    subgraph "Send Machine"
        SEND_ENTRY["SendEntry"]
        IN_Q["InQ (DMA from host)"]
        OUT_Q["OutQ (to network)"]
    end

    subgraph "Receive Machine"
        RECV_CTX["RecvCtx (per vNic)"]
        STREAM_MAP["Stream Map"]
        RECV_ENTRY["RecvEntry"]
    end

    SEND_ENTRY --> IN_Q
    IN_Q --> OUT_Q
    OUT_Q --> NETWORK["Network"]
    
    NETWORK --> RECV_CTX
    RECV_CTX --> STREAM_MAP
    STREAM_MAP --> RECV_ENTRY
```

Sources: [src/sst/elements/firefly/nicSendMachine.h:19-233](), [src/sst/elements/firefly/nicSendMachine.cc:24-176](), [src/sst/elements/firefly/nicRecvMachine.h:17-229]()

The send and receive machines handle different types of traffic:
- **Send Machine**: Manages outgoing packets, handles DMA from host memory, and interfaces with the network
- **Receive Machine**: Processes incoming packets, matches them to posted receives, and delivers data to the appropriate virtual NIC

## SHMEM Implementation

The SHMEM (Shared Memory) implementation provides a PGAS (Partitioned Global Address Space) programming model for communication.

### SHMEM Architecture

```mermaid
graph TB
    subgraph "SHMEM Components"
        HADES_SHMEM["HadesSHMEM API"]
        NIC_SHMEM["Nic::Shmem Engine"]
        SHMEM_STREAM["ShmemStream"]
        SHMEM_SEND["ShmemSendEntry"]
    end

    subgraph "Operations"
        PUT["Put/Putv"]
        GET["Get/Getv"]
        ATOMIC["Atomic (Add/Fadd/Swap)"]
        WAIT["Wait Operations"]
        COLLECTIVE["Collective Operations"]
    end

    HADES_SHMEM --> NIC_SHMEM
    NIC_SHMEM --> SHMEM_SEND
    NIC_SHMEM --> SHMEM_STREAM
    
    PUT --> NIC_SHMEM
    GET --> NIC_SHMEM
    ATOMIC --> NIC_SHMEM
    WAIT --> NIC_SHMEM
    COLLECTIVE --> HADES_SHMEM
```

Sources: [src/sst/elements/firefly/nicShmem.h:17-233](), [src/sst/elements/firefly/nicShmem.cc:23-763](), [src/sst/elements/firefly/hadesSHMEM.h:48-500]()

The SHMEM implementation consists of:

1. **HadesSHMEM**: High-level SHMEM API implementation that interfaces with applications
2. **Nic::Shmem**: NIC-level implementation of SHMEM operations
3. **ShmemStream**: Handles incoming SHMEM operations
4. **ShmemSendEntry**: Manages outgoing SHMEM operations

### SHMEM Operations

SHMEM supports several types of operations:

| Operation Type | Description | Implementation |
|----------------|-------------|----------------|
| Put/Putv | Write data to remote memory | One-sided operation |
| Get/Getv | Read data from remote memory | One-sided operation |
| Atomic | Atomic operations (Add, Fadd, Swap, Cswap) | Atomic memory operations |
| Wait | Wait for memory value to change | Local polling operation |
| Collective | Barrier, Broadcast, Collect, etc. | Group synchronization |

Sources: [src/sst/elements/firefly/nicShmem.cc:183-233](), [src/sst/elements/firefly/hadesSHMEM.cc:492-613]()

## Network Communication Flow

The following diagram illustrates the flow of a network packet through the system:

```mermaid
sequenceDiagram
    participant App as Application
    participant VNIC as VirtNic
    participant NIC as Nic
    participant NET as Network
    participant RNIC as Remote Nic
    participant RVNIC as Remote VirtNic
    participant RApp as Remote Application

    App->>VNIC: Send Request
    VNIC->>NIC: NicCmdEvent
    NIC->>NIC: Create SendEntry
    NIC->>NIC: DMA from host memory
    NIC->>NET: FireflyNetworkEvent
    NET->>RNIC: FireflyNetworkEvent
    RNIC->>RNIC: Process in RecvMachine
    RNIC->>RNIC: Match to RecvEntry
    RNIC->>RVNIC: Notify completion
    RVNIC->>RApp: Deliver data
```

Sources: [src/sst/elements/firefly/nic.cc:399-424](), [src/sst/elements/firefly/nicSendMachine.cc:24-97](), [src/sst/elements/firefly/nicRecvMachine.cc:22-23]()

### Message Types

The NIC handles several types of messages:

1. **Standard Messages**: Point-to-point communication
2. **RDMA Messages**: Remote Direct Memory Access operations
3. **SHMEM Messages**: Shared memory operations

Each message type has its own header format and processing path through the NIC.

Sources: [src/sst/elements/firefly/nicEvents.h:50-59](), [src/sst/elements/firefly/nic.h:208-256]()

## Merlin Network Integration

The Firefly NIC integrates with the Merlin network simulation through the SimpleNetwork interface.

```mermaid
graph TB
    subgraph "Firefly NIC"
        LINK_SEND["LinkSendWidget"]
        LINK_RECV["LinkRecvWidget"]
        SIMPLE_NET["SimpleNetwork Interface"]
    end

    subgraph "Merlin Network"
        LINK_CONTROL["LinkControl"]
        ROUTER["Router"]
        TOPOLOGY["Network Topology"]
    end

    LINK_SEND --> SIMPLE_NET
    LINK_RECV --> SIMPLE_NET
    SIMPLE_NET --> LINK_CONTROL
    LINK_CONTROL --> ROUTER
    ROUTER --> TOPOLOGY
```

Sources: [src/sst/elements/firefly/nic.cc:144-167](), [src/sst/elements/firefly/nic.h:498-502](), [src/sst/elements/merlin/Makefile.am:70-73]()

### Network Topologies

Merlin provides several network topologies that can be used with the Firefly NIC:

| Topology | Description | File |
|----------|-------------|------|
| Torus | n-dimensional torus network | topology/torus.h |
| Mesh | n-dimensional mesh network | topology/mesh.h |
| Fat Tree | Fat tree network | topology/fattree.h |
| Dragonfly | Dragonfly network | topology/dragonfly.h |
| HyperX | HyperX network | topology/hyperx.h |
| PolarFly | PolarFly network | topology/polarfly.h |
| Single Router | Single router network | topology/singlerouter.h |

Sources: [src/sst/elements/merlin/Makefile.am:41-56](), [src/sst/elements/merlin/merlin.cc:68-90]()

## Python Configuration Interface

SST provides Python modules for configuring network simulations:

```mermaid
graph TB
    subgraph "Python Modules"
        PYMERLIN["pymerlin"]
        PYMERLIN_BASE["pymerlin-base"]
        PYMERLIN_ENDPOINT["pymerlin-endpoint"]
        PYMERLIN_ROUTER["pymerlin-router"]
        PYMERLIN_INTERFACE["pymerlin-interface"]
        PYMERLIN_TOPO["pymerlin-topo-*"]
    end

    subgraph "SST Components"
        NIC["Nic Component"]
        ROUTER["Router Component"]
        TOPOLOGY["Topology Component"]
    end

    PYMERLIN --> PYMERLIN_BASE
    PYMERLIN_BASE --> PYMERLIN_ENDPOINT
    PYMERLIN_BASE --> PYMERLIN_ROUTER
    PYMERLIN_BASE --> PYMERLIN_INTERFACE
    PYMERLIN_BASE --> PYMERLIN_TOPO
    
    PYMERLIN_ENDPOINT --> NIC
    PYMERLIN_ROUTER --> ROUTER
    PYMERLIN_TOPO --> TOPOLOGY
```

Sources: [src/sst/elements/merlin/merlin.cc:44-90](), [src/sst/elements/merlin/pymerlin.py:1-55](), [src/sst/elements/merlin/pymerlin-base.py:17-52]()

The Python interface allows users to:
- Configure network topologies
- Set up endpoints (NICs)
- Define traffic patterns
- Configure routers and links
- Create platform definitions for reuse

## Conclusion

The network and communication elements in SST provide a flexible framework for simulating high-performance computing networks. The Firefly NIC and Merlin network components work together to model various network topologies and communication patterns, while the SHMEM implementation provides a high-level programming model for communication.

For more information about specific CPU simulation elements, see [CPU Simulation Elements](#2).

For more information about memory hierarchy elements, see [Memory Hierarchy Elements](#3).

---


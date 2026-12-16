<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 5 Communication Systems · fetched 2026-11-19 -->

# Communication Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/osc/rdma/osc_rdma.h](ompi/mca/osc/rdma/osc_rdma.h)
- [ompi/mca/osc/rdma/osc_rdma_accumulate.c](ompi/mca/osc/rdma/osc_rdma_accumulate.c)
- [ompi/mca/osc/rdma/osc_rdma_active_target.c](ompi/mca/osc/rdma/osc_rdma_active_target.c)
- [ompi/mca/osc/rdma/osc_rdma_comm.c](ompi/mca/osc/rdma/osc_rdma_comm.c)
- [ompi/mca/osc/rdma/osc_rdma_comm.h](ompi/mca/osc/rdma/osc_rdma_comm.h)
- [ompi/mca/osc/rdma/osc_rdma_component.c](ompi/mca/osc/rdma/osc_rdma_component.c)
- [ompi/mca/osc/rdma/osc_rdma_dynamic.c](ompi/mca/osc/rdma/osc_rdma_dynamic.c)
- [ompi/mca/osc/rdma/osc_rdma_frag.c](ompi/mca/osc/rdma/osc_rdma_frag.c)
- [ompi/mca/osc/rdma/osc_rdma_frag.h](ompi/mca/osc/rdma/osc_rdma_frag.h)
- [ompi/mca/osc/rdma/osc_rdma_lock.h](ompi/mca/osc/rdma/osc_rdma_lock.h)
- [ompi/mca/osc/rdma/osc_rdma_module.c](ompi/mca/osc/rdma/osc_rdma_module.c)
- [ompi/mca/osc/rdma/osc_rdma_passive_target.c](ompi/mca/osc/rdma/osc_rdma_passive_target.c)
- [ompi/mca/osc/rdma/osc_rdma_peer.c](ompi/mca/osc/rdma/osc_rdma_peer.c)
- [ompi/mca/osc/rdma/osc_rdma_peer.h](ompi/mca/osc/rdma/osc_rdma_peer.h)
- [ompi/mca/osc/rdma/osc_rdma_request.c](ompi/mca/osc/rdma/osc_rdma_request.c)
- [ompi/mca/osc/rdma/osc_rdma_request.h](ompi/mca/osc/rdma/osc_rdma_request.h)
- [ompi/mca/osc/rdma/osc_rdma_sync.h](ompi/mca/osc/rdma/osc_rdma_sync.h)
- [ompi/mca/osc/rdma/osc_rdma_types.h](ompi/mca/osc/rdma/osc_rdma_types.h)
- [ompi/mca/pml/ob1/pml_ob1.c](ompi/mca/pml/ob1/pml_ob1.c)
- [ompi/mca/pml/ob1/pml_ob1.h](ompi/mca/pml/ob1/pml_ob1.h)
- [ompi/mca/pml/ob1/pml_ob1_component.c](ompi/mca/pml/ob1/pml_ob1_component.c)
- [ompi/mca/pml/ob1/pml_ob1_hdr.h](ompi/mca/pml/ob1/pml_ob1_hdr.h)
- [ompi/mca/pml/ob1/pml_ob1_irecv.c](ompi/mca/pml/ob1/pml_ob1_irecv.c)
- [ompi/mca/pml/ob1/pml_ob1_isend.c](ompi/mca/pml/ob1/pml_ob1_isend.c)
- [ompi/mca/pml/ob1/pml_ob1_rdma.c](ompi/mca/pml/ob1/pml_ob1_rdma.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.c](ompi/mca/pml/ob1/pml_ob1_rdmafrag.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.h](ompi/mca/pml/ob1/pml_ob1_rdmafrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.c](ompi/mca/pml/ob1/pml_ob1_recvfrag.c)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.h](ompi/mca/pml/ob1/pml_ob1_recvfrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.c](ompi/mca/pml/ob1/pml_ob1_recvreq.c)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.h](ompi/mca/pml/ob1/pml_ob1_recvreq.h)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.c](ompi/mca/pml/ob1/pml_ob1_sendreq.c)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.h](ompi/mca/pml/ob1/pml_ob1_sendreq.h)
- [opal/mca/btl/sm/btl_sm_send.c](opal/mca/btl/sm/btl_sm_send.c)

</details>



This document covers the core communication subsystems in Open MPI that handle point-to-point messaging, one-sided communication (RMA), and their supporting transport mechanisms. These systems form the foundation for MPI message passing operations including `MPI_Send`, `MPI_Recv`, `MPI_Put`, `MPI_Get`, and related functions.

For collective communication algorithms, see [Collective Communication](#6). For network transport layer details, see [Network Transport Layers](#7).

## Architecture Overview

The communication systems in Open MPI are organized into several key frameworks that work together to provide efficient message passing capabilities:

```mermaid
graph TB
    subgraph "MPI API Layer"
        SendRecv["MPI_Send/MPI_Recv<br/>MPI_Isend/MPI_Irecv"]
        RMA["MPI_Put/MPI_Get<br/>MPI_Accumulate"]
        IO["MPI_File_read<br/>MPI_File_write"]
    end
    
    subgraph "Communication Frameworks"
        PML["Point-to-Point Message Layer<br/>mca_pml_ob1_t"]
        OSC["One-Sided Communication<br/>ompi_osc_rdma_module_t"]
        OMPIO["MPI-IO Implementation<br/>OMPIO"]
    end
    
    subgraph "Protocol Implementations"
        OB1["OB1 Component<br/>mca_pml_ob1_component_t"]
        MTL["MTL Framework<br/>mca_mtl_base_module_t"]
        OSC_RDMA["OSC RDMA Component<br/>ompi_osc_rdma_component_t"]
    end
    
    subgraph "Transport Layer"
        BTL["Byte Transfer Layer<br/>mca_btl_base_module_t"]
        BML["BTL Management Layer<br/>mca_bml_base_module_t"]
    end
    
    SendRecv --> PML
    RMA --> OSC
    IO --> OMPIO
    
    PML --> OB1
    PML --> MTL
    OSC --> OSC_RDMA
    
    OB1 --> BML
    MTL --> BTL
    OSC_RDMA --> BTL
    BML --> BTL
```

Sources: [ompi/mca/pml/ob1/pml_ob1.c:67-98](), [ompi/mca/osc/rdma/osc_rdma_component.c:94-112]()

## Point-to-Point Messaging (PML Framework)

The Point-to-Point Message Layer (PML) provides the core infrastructure for MPI send and receive operations. The primary implementation is the OB1 (OpenMPI Byte Transfer Layer 1) component.

### PML OB1 Component

The `mca_pml_ob1_t` structure serves as the main module for point-to-point communication:

```mermaid
graph TB
    subgraph "PML OB1 Core Structure"
        PML_OB1["mca_pml_ob1_t<br/>Main PML module"]
        SendReq["mca_pml_ob1_send_request_t<br/>Send request management"]
        RecvReq["mca_pml_ob1_recv_request_t<br/>Receive request management"]
        Comm["mca_pml_ob1_comm_t<br/>Communicator state"]
    end
    
    subgraph "Request Processing"
        SendPath["mca_pml_ob1_isend()<br/>Non-blocking send"]
        RecvPath["mca_pml_ob1_irecv()<br/>Non-blocking receive"]
        MatchEngine["mca_pml_ob1_recv_frag_match()<br/>Message matching"]
    end
    
    subgraph "Protocol Handling"
        EagerProto["Eager Protocol<br/>Small messages"]
        RendezvousProto["Rendezvous Protocol<br/>Large messages"]
        RDMAProto["RDMA Protocol<br/>Zero-copy transfers"]
    end
    
    PML_OB1 --> SendReq
    PML_OB1 --> RecvReq
    PML_OB1 --> Comm
    
    SendReq --> SendPath
    RecvReq --> RecvPath
    RecvPath --> MatchEngine
    
    SendPath --> EagerProto
    SendPath --> RendezvousProto
    SendPath --> RDMAProto
```

Sources: [ompi/mca/pml/ob1/pml_ob1.h:54-98](), [ompi/mca/pml/ob1/pml_ob1_component.c:67-89]()

#### Send Request Lifecycle

Send requests flow through several states managed by the `mca_pml_ob1_send_request_t` structure:

| Component | Function | Purpose |
|-----------|----------|---------|
| `mca_pml_ob1_isend()` | [ompi/mca/pml/ob1/pml_ob1_isend.c:152-217]() | Initiates non-blocking send |
| `mca_pml_ob1_send_inline()` | [ompi/mca/pml/ob1/pml_ob1_isend.c:79-150]() | Fast path for small messages |
| `mca_pml_ob1_send_request_start_btl()` | [ompi/mca/pml/ob1/pml_ob1_sendreq.c:430-503]() | Protocol selection and initiation |
| `mca_pml_ob1_send_request_schedule()` | [ompi/mca/pml/ob1/pml_ob1_sendreq.c:504-580]() | Fragment scheduling |

#### Receive Request Processing

Receive operations use a sophisticated matching engine to handle out-of-order message arrival:

```mermaid
graph LR
    subgraph "Message Arrival"
        Frag["mca_pml_ob1_recv_frag_t<br/>Incoming fragment"]
        Match["mca_pml_ob1_recv_frag_match()<br/>Matching logic"]
    end
    
    subgraph "Queue Management"
        Posted["Posted Receives<br/>specific_receives"]
        Unexpected["Unexpected Messages<br/>unexpected_frags"]
        OutOfOrder["Out-of-order<br/>frags_cant_match"]
    end
    
    subgraph "Request Completion"
        Progress["mca_pml_ob1_recv_request_progress_frag()<br/>Data unpacking"]
        Complete["recv_request_pml_complete_check()<br/>Completion check"]
    end
    
    Frag --> Match
    Match --> Posted
    Match --> Unexpected
    Match --> OutOfOrder
    Posted --> Progress
    Progress --> Complete
```

Sources: [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:296-324](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:557-605]()

### MTL Framework Integration

The Message Transport Layer (MTL) provides an alternative interface for fabrics that support native MPI semantics:

| MTL Component | Interface | Purpose |
|---------------|-----------|---------|
| `mca_mtl_base_module_t` | MTL interface | Direct fabric access |
| `mca_mtl_ofi_module_t` | OFI implementation | OpenFabrics Interface support |
| `mca_pml_ob1_send_inline()` | BTL sendi interface | Optimized small message path |

Sources: [ompi/mca/pml/ob1/pml_ob1_isend.c:125-128](), [ompi/mca/mtl/base/base.h]()

## One-Sided Communication (RMA)

The One-Sided Communication framework enables Remote Memory Access operations through the OSC (One-Sided Communication) RDMA component.

### OSC RDMA Component Architecture

The `ompi_osc_rdma_module_t` structure manages RMA windows and operations:

```mermaid
graph TB
    subgraph "Window Management"
        Module["ompi_osc_rdma_module_t<br/>Window module"]
        State["ompi_osc_rdma_state_t<br/>Window state"]
        Peer["ompi_osc_rdma_peer_t<br/>Remote peer info"]
    end
    
    subgraph "RMA Operations"
        Put["ompi_osc_rdma_put()<br/>Put operation"]
        Get["ompi_osc_rdma_get()<br/>Get operation"]
        Acc["ompi_osc_rdma_accumulate()<br/>Accumulate operation"]
        CAS["ompi_osc_rdma_compare_and_swap()<br/>Atomic CAS"]
    end
    
    subgraph "Synchronization"
        ActiveTarget["Active Target<br/>ompi_osc_rdma_fence()"]
        PassiveTarget["Passive Target<br/>ompi_osc_rdma_lock()"]
        PSCW["Post-Start-Complete-Wait<br/>PSCW synchronization"]
    end
    
    Module --> State
    Module --> Peer
    
    Put --> Module
    Get --> Module
    Acc --> Module
    CAS --> Module
    
    ActiveTarget --> Module
    PassiveTarget --> Module
    PSCW --> Module
```

Sources: [ompi/mca/osc/rdma/osc_rdma.h:133-318](), [ompi/mca/osc/rdma/osc_rdma_component.c:115-150]()

### RMA Operation Implementation

RMA operations are implemented through several key functions in the OSC RDMA component:

| Operation | Implementation | Protocol |
|-----------|----------------|----------|
| `MPI_Put` | `ompi_osc_rdma_put()` | Direct RDMA or fragmented transfer |
| `MPI_Get` | `ompi_osc_rdma_get()` | Direct RDMA read operation |
| `MPI_Accumulate` | `ompi_osc_rdma_accumulate()` | Atomic operations or get-op-put |
| `MPI_Get_accumulate` | `ompi_osc_rdma_get_accumulate()` | Combined get and accumulate |

#### Accumulate Operations

The accumulate implementation uses multiple strategies based on operation characteristics:

```mermaid
graph TB
    subgraph "Accumulate Path Selection"
        AccOp["ompi_osc_rdma_accumulate()"]
        Check["Operation Analysis"]
        Local["ompi_osc_rdma_gacc_local()<br/>Local accumulate"]
        AMO["ompi_osc_rdma_gacc_amo()<br/>Atomic operations"]
        GetOpPut["Get-Op-Put Protocol<br/>ompi_osc_rdma_gacc_contig()"]
    end
    
    AccOp --> Check
    Check -->|"Local target"| Local
    Check -->|"Small + atomic"| AMO
    Check -->|"Large or complex"| GetOpPut
```

Sources: [ompi/mca/osc/rdma/osc_rdma_accumulate.c:67-128](), [ompi/mca/osc/rdma/osc_rdma_accumulate.c:360-427]()

### Synchronization Models

OSC RDMA supports both active and passive target synchronization:

#### Active Target Synchronization

```mermaid
graph LR
    subgraph "Fence Synchronization"
        FenceStart["MPI_Win_fence(start)"]
        RMAOps["RMA Operations"]
        FenceEnd["MPI_Win_fence(end)"]
    end
    
    subgraph "PSCW Synchronization"
        Post["MPI_Win_post()"]
        Start["MPI_Win_start()"]
        Complete["MPI_Win_complete()"]
        Wait["MPI_Win_wait()"]
    end
    
    FenceStart --> RMAOps
    RMAOps --> FenceEnd
    
    Post --> Start
    Start --> Complete
    Complete --> Wait
```

#### Passive Target Synchronization

Passive target operations use locking mechanisms implemented in `ompi_osc_rdma_lock()` and related functions:

| Lock Type | Implementation | Characteristics |
|-----------|----------------|-----------------|
| Exclusive | `OMPI_OSC_RDMA_LOCK_EXCLUSIVE` | Single accessor |
| Shared | `OMPI_OSC_RDMA_LOCK_SHARED` | Multiple readers |
| Lock All | `ompi_osc_rdma_lock_all()` | Global lock acquisition |

Sources: [ompi/mca/osc/rdma/osc_rdma_active_target.c:109-200](), [ompi/mca/osc/rdma/osc_rdma_passive_target.c:100-150](), [ompi/mca/osc/rdma/osc_rdma_lock.h:24-46]()

## Communication Protocols and Data Flow

### Protocol Selection Logic

The communication systems use multiple protocols based on message characteristics:

```mermaid
graph TB
    subgraph "Protocol Decision Tree"
        MsgSize["Message Size Analysis"]
        EagerThresh["< eager_limit"]
        RendezvousThresh["< rendezvous_limit"]
        RDMAThresh["RDMA capable"]
    end
    
    subgraph "Protocol Types"
        Eager["Eager Protocol<br/>Immediate send"]
        Rendezvous["Rendezvous Protocol<br/>Handshake + transfer"]
        RDMA["RDMA Protocol<br/>Zero-copy transfer"]
    end
    
    MsgSize --> EagerThresh
    EagerThresh -->|"Yes"| Eager
    EagerThresh -->|"No"| RendezvousThresh
    RendezvousThresh -->|"Yes"| Rendezvous
    RendezvousThresh -->|"No"| RDMAThresh
    RDMAThresh --> RDMA
```

### Memory Registration and RDMA

For high-performance transfers, the system uses BTL-level RDMA operations:

| Function | Purpose | Usage |
|----------|---------|-------|
| `ompi_osc_rdma_register()` | Memory registration | Pin memory for RDMA |
| `ompi_osc_rdma_btl_get()` | RDMA read operation | Zero-copy get |
| `ompi_osc_rdma_btl_put()` | RDMA write operation | Zero-copy put |
| `ompi_osc_rdma_btl_fop()` | Fetch-and-op atomic | Hardware atomics |

Sources: [ompi/mca/osc/rdma/osc_rdma_comm.c:53-148](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:510-547]()

The communication systems form the core of Open MPI's message passing capabilities, providing optimized protocols for different message sizes and communication patterns while maintaining compatibility across diverse network fabrics and hardware architectures.

---


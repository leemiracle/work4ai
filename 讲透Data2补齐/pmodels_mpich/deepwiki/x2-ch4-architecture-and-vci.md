<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · extra page CH4 Architecture and VCI · fetched 2026-11-22 -->

# CH4 Architecture and VCI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/include/mpidpost.h](src/mpid/ch4/include/mpidpost.h)
- [src/mpid/ch4/include/mpidpre.h](src/mpid/ch4/include/mpidpre.h)
- [src/mpid/ch4/netmod/ofi/init_addrxchg.c](src/mpid/ch4/netmod/ofi/init_addrxchg.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.c](src/mpid/ch4/netmod/ofi/ofi_am_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.h](src/mpid/ch4/netmod/ofi/ofi_am_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_am_impl.h](src/mpid/ch4/netmod/ofi/ofi_am_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_events.c](src/mpid/ch4/netmod/ofi/ofi_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_events.h](src/mpid/ch4/netmod/ofi/ofi_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_impl.h](src/mpid/ch4/netmod/ofi/ofi_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_init.c](src/mpid/ch4/netmod/ofi/ofi_init.c)
- [src/mpid/ch4/netmod/ofi/ofi_pre.h](src/mpid/ch4/netmod/ofi/ofi_pre.h)
- [src/mpid/ch4/netmod/ofi/ofi_probe.h](src/mpid/ch4/netmod/ofi/ofi_probe.h)
- [src/mpid/ch4/netmod/ofi/ofi_progress.h](src/mpid/ch4/netmod/ofi/ofi_progress.h)
- [src/mpid/ch4/netmod/ofi/ofi_recv.h](src/mpid/ch4/netmod/ofi/ofi_recv.h)
- [src/mpid/ch4/netmod/ofi/ofi_rma.c](src/mpid/ch4/netmod/ofi/ofi_rma.c)
- [src/mpid/ch4/netmod/ofi/ofi_rma.h](src/mpid/ch4/netmod/ofi/ofi_rma.h)
- [src/mpid/ch4/netmod/ofi/ofi_send.h](src/mpid/ch4/netmod/ofi/ofi_send.h)
- [src/mpid/ch4/netmod/ofi/ofi_spawn.c](src/mpid/ch4/netmod/ofi/ofi_spawn.c)
- [src/mpid/ch4/netmod/ofi/ofi_types.h](src/mpid/ch4/netmod/ofi/ofi_types.h)
- [src/mpid/ch4/netmod/ofi/ofi_win.h](src/mpid/ch4/netmod/ofi/ofi_win.h)
- [src/mpid/ch4/netmod/ofi/util.c](src/mpid/ch4/netmod/ofi/util.c)
- [src/mpid/ch4/src/ch4_globals.c](src/mpid/ch4/src/ch4_globals.c)
- [src/mpid/ch4/src/ch4_impl.h](src/mpid/ch4/src/ch4_impl.h)
- [src/mpid/ch4/src/ch4_init.c](src/mpid/ch4/src/ch4_init.c)
- [src/mpid/ch4/src/ch4_progress.h](src/mpid/ch4/src/ch4_progress.h)
- [src/mpid/ch4/src/ch4_request.h](src/mpid/ch4/src/ch4_request.h)
- [src/mpid/ch4/src/ch4_types.h](src/mpid/ch4/src/ch4_types.h)
- [src/mpid/ch4/src/ch4_wait.h](src/mpid/ch4/src/ch4_wait.h)
- [src/mpid/ch4/src/mpidig_init.c](src/mpid/ch4/src/mpidig_init.c)
- [src/mpid/ch4/src/mpidig_request.h](src/mpid/ch4/src/mpidig_request.h)

</details>



This document covers the CH4 device architecture in MPICH and the Virtual Communication Interface (VCI) system. CH4 is the modern device layer that provides a unified interface for different network modules while supporting advanced features like multiple communication contexts and multi-NIC configurations.

For information about specific network module implementations, see [OFI Network Module](#3.1.2) and [UCX Network Module](#3.1.3). For legacy device implementations, see [CH3 Device (Legacy)](#3.2).

## CH4 Device Overview

CH4 is the primary device implementation in MPICH that abstracts network communication through pluggable network modules (netmod) and shared memory modules (shm). It provides a modern architecture supporting multiple Virtual Communication Interfaces (VCIs) and multi-NIC configurations for improved performance and scalability.

The CH4 device supports two main transport types:
- **Network modules (netmod)**: Handle inter-node communication (OFI, UCX)
- **Shared memory modules (shm)**: Handle intra-node communication

### CH4 Device Architecture Diagram

```mermaid
graph TB
    subgraph "MPI Application Layer"
        APP["MPI Application"]
    end
    
    subgraph "CH4 Device Layer"
        CH4_CORE["CH4 Core"]
        VCI_MGR["VCI Manager"]
        NETMOD_IF["Netmod Interface"]
        SHM_IF["Shm Interface"]
    end
    
    subgraph "Network Modules"
        OFI_NETMOD["OFI Netmod"]
        UCX_NETMOD["UCX Netmod"]
    end
    
    subgraph "Shared Memory Modules"
        POSIX_SHM["POSIX Shm"]
        IPC_SHM["IPC Shm"]
    end
    
    subgraph "VCI Contexts"
        VCI0["VCI 0"]
        VCI1["VCI 1"]
        VCIN["VCI N"]
    end
    
    APP --> CH4_CORE
    CH4_CORE --> VCI_MGR
    CH4_CORE --> NETMOD_IF
    CH4_CORE --> SHM_IF
    
    VCI_MGR --> VCI0
    VCI_MGR --> VCI1
    VCI_MGR --> VCIN
    
    NETMOD_IF --> OFI_NETMOD
    NETMOD_IF --> UCX_NETMOD
    
    SHM_IF --> POSIX_SHM
    SHM_IF --> IPC_SHM
```

Sources: [src/mpid/ch4/src/ch4_init.c:275-307](), [src/mpid/ch4/include/mpidpre.h:30-45]()

## Virtual Communication Interface (VCI) System

The VCI system provides multiple independent communication contexts within a single MPI process, enabling better parallelization and resource utilization. Each VCI maintains its own progress engine, message queues, and can be associated with different physical network interfaces.

### VCI Core Concepts

- **VCI Isolation**: Each VCI operates independently with its own communication context
- **Multi-threading Support**: Different threads can use different VCIs to avoid contention
- **NIC Affinity**: VCIs can be bound to specific Network Interface Cards (NICs)
- **Progress Independence**: Each VCI has its own progress engine

### VCI Data Structures

The VCI system is built around several key data structures:

```mermaid
graph TB
    subgraph "Global VCI State"
        GLOBAL["MPIDI_OFI_global"]
        PER_VCI["per_vci[MPIDI_CH4_MAX_VCIS]"]
        CTX_ARRAY["ctx[MAX_VCIS * MAX_NICS]"]
    end
    
    subgraph "Per-VCI Structures"
        PER_VCI_STRUCT["MPIDI_OFI_per_vci_t"]
        AM_BUFS["am_bufs"]
        AM_REQS["am_reqs"]
        CQ_BUFFERED["cq_buffered_*"]
        SEQ_TRACKER["am_*_seq_tracker"]
    end
    
    subgraph "Context Structures"
        CTX_STRUCT["MPIDI_OFI_context_t"]
        DOMAIN["domain"]
        AV["av"]
        EP["ep"]
        CQ["cq"]
        COUNTERS["rma_*_cntr"]
    end
    
    GLOBAL --> PER_VCI
    GLOBAL --> CTX_ARRAY
    PER_VCI --> PER_VCI_STRUCT
    CTX_ARRAY --> CTX_STRUCT
    
    PER_VCI_STRUCT --> AM_BUFS
    PER_VCI_STRUCT --> AM_REQS
    PER_VCI_STRUCT --> CQ_BUFFERED
    PER_VCI_STRUCT --> SEQ_TRACKER
    
    CTX_STRUCT --> DOMAIN
    CTX_STRUCT --> AV
    CTX_STRUCT --> EP
    CTX_STRUCT --> CQ
    CTX_STRUCT --> COUNTERS
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:296-336](), [src/mpid/ch4/netmod/ofi/ofi_types.h:337-356]()

## VCI Initialization and Management

### VCI Initialization Process

The VCI system is initialized during CH4 device startup through a multi-step process:

1. **Global Initialization**: Set up global VCI structures
2. **Context Creation**: Create communication contexts for each VCI/NIC combination  
3. **Resource Allocation**: Allocate per-VCI resources (buffers, counters, etc.)
4. **Progress Engine Setup**: Initialize progress mechanisms for each VCI

```mermaid
graph TD
    START["CH4 Device Init"]
    VCI_INIT["MPIDI_OFI_vci_init()"]
    CTX_CREATE["Create VCI Contexts"]
    RES_ALLOC["Allocate VCI Resources"]
    PROG_SETUP["Setup Progress Engines"]
    COMPLETE["VCI System Ready"]
    
    START --> VCI_INIT
    VCI_INIT --> CTX_CREATE
    CTX_CREATE --> RES_ALLOC
    RES_ALLOC --> PROG_SETUP
    PROG_SETUP --> COMPLETE
    
    subgraph "Context Creation Details"
        CTX_CREATE --> CREATE_DOMAIN["fi_domain()"]
        CREATE_DOMAIN --> CREATE_AV["fi_av_open()"]
        CREATE_AV --> CREATE_EP["fi_endpoint()"]
        CREATE_EP --> CREATE_CQ["fi_cq_open()"]
    end
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:710-712](), [src/mpid/ch4/netmod/ofi/ofi_init.c:775-777]()

### VCI Context Index Calculation

The system uses a specific formula to map VCI and NIC indices to context array indices:

```c
// From ofi_impl.h
MPL_STATIC_INLINE_PREFIX int MPIDI_OFI_get_ctx_index(int vci, int nic)
{
    return nic * MPIDI_CH4_MAX_VCIS + vci;
}
```

This mapping allows the system to efficiently locate the appropriate communication context for any VCI/NIC combination.

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:244-247]()

## Multi-NIC Integration with VCI

The VCI system integrates with multi-NIC support to provide optimal network utilization:

### NIC Selection and VCI Binding

```mermaid
graph TB
    subgraph "VCI-NIC Mapping"
        VCI_0["VCI 0"]
        VCI_1["VCI 1"]
        VCI_N["VCI N"]
    end
    
    subgraph "Physical NICs"
        NIC_0["NIC 0"]
        NIC_1["NIC 1"]
        NIC_M["NIC M"]
    end
    
    subgraph "Context Matrix"
        CTX_00["ctx[0,0]"]
        CTX_01["ctx[0,1]"]
        CTX_10["ctx[1,0]"]
        CTX_11["ctx[1,1]"]
        CTX_N0["ctx[N,0]"]
        CTX_NM["ctx[N,M]"]
    end
    
    VCI_0 --> CTX_00
    VCI_0 --> CTX_01
    VCI_1 --> CTX_10
    VCI_1 --> CTX_11
    VCI_N --> CTX_N0
    VCI_N --> CTX_NM
    
    CTX_00 --> NIC_0
    CTX_01 --> NIC_1
    CTX_10 --> NIC_0
    CTX_11 --> NIC_1
    CTX_N0 --> NIC_0
    CTX_NM --> NIC_M
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:492-495](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:244-263]()

## VCI Progress and Threading

### VCI-Specific Progress

Each VCI maintains independent progress state and can be progressed separately:

- **Per-VCI Locks**: `MPIDI_VCI_LOCK(vci)` for thread safety
- **Independent Progress**: Each VCI can make progress without affecting others
- **Completion Queues**: Separate completion queues per VCI/NIC context

### Threading Models

The VCI system supports different threading models:

| Model | Description | VCI Usage |
|-------|-------------|-----------|
| `MPIDI_CH4_MT_DIRECT` | Direct threading with explicit locks | VCIs require explicit locking |
| `MPIDI_CH4_MT_LOCKLESS` | Lockless threading model | VCIs use atomic operations |

Sources: [src/mpid/ch4/include/mpidpre.h:30-45](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:179-191]()

## VCI Resource Management

### Per-VCI Resources

Each VCI maintains its own set of resources:

```mermaid
graph TB
    subgraph "VCI Resources"
        AM_BUFFERS["Active Message Buffers"]
        CQ_BUFFERS["Completion Queue Buffers"]
        SEQ_TRACKERS["Sequence Trackers"]
        PROGRESS_STATE["Progress State"]
        REQUEST_POOLS["Request Pools"]
    end
    
    subgraph "Active Message Support"
        AM_BUFFERS --> AM_IOV["am_iov[]"]
        AM_BUFFERS --> AM_MSG["am_msg[]"]
        AM_BUFFERS --> AM_BUFS_PTR["am_bufs"]
        AM_BUFFERS --> AM_REQS["am_reqs[]"]
    end
    
    subgraph "Sequence Tracking"
        SEQ_TRACKERS --> SEND_SEQ["am_send_seq_tracker"]
        SEQ_TRACKERS --> RECV_SEQ["am_recv_seq_tracker"]
    end
    
    subgraph "Completion Queue Buffering"
        CQ_BUFFERS --> STATIC_LIST["cq_buffered_static_list[]"]
        CQ_BUFFERS --> DYNAMIC_HEAD["cq_buffered_dynamic_head"]
    end
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:296-335](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:632-642]()

## VCI Communication Patterns

### VCI Selection for Operations

The VCI system allows different communication operations to use different VCIs based on:

- **Operation Type**: Point-to-point, collective, RMA operations
- **Target Rank**: Different VCIs for different communication partners
- **Thread Affinity**: Thread-local VCI assignment
- **Load Balancing**: Distribute operations across available VCIs

### VCI Address Resolution

The system provides functions to resolve physical addresses considering both VCI and NIC:

```c
// From ofi_impl.h
fi_addr_t MPIDI_OFI_av_to_phys(MPIDI_av_entry_t * av,
                               int local_vci, int local_nic,
                               int vci, int nic)
```

This function maps abstract addresses to physical OFI addresses considering the VCI and NIC context.

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:444-476]()

---


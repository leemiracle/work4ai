<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · page 3 Communication Devices · fetched 2026-11-22 -->

# Communication Devices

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



This page covers MPICH's communication device abstraction layer, which provides different backend implementations for network communication. The communication devices sit between the high-level MPI API and the underlying network hardware, enabling MPICH to run efficiently on various network fabrics and interconnects.

For information about the overall CH4 architecture, see [Core MPI Implementation](#2). For details about process management and initialization, see [Process Management](#5).

## Device Architecture Overview

MPICH's CH4 device layer provides a pluggable architecture for different communication backends. The primary modern device is the OFI (OpenFabrics Interfaces) netmod, with legacy CH3 device support for older systems.

```mermaid
graph TB
    subgraph "MPI Application Layer"
        MPI_API["MPI API Functions"]
    end
    
    subgraph "CH4 Device Layer"
        CH4_CORE["CH4 Core"]
        DEVICE_SELECT["Device Selection"]
        VCI_MGR["VCI Management"]
    end
    
    subgraph "Network Modules"
        OFI_NETMOD["OFI Netmod"]
        CH3_DEVICE["CH3 Device (Legacy)"]
    end
    
    subgraph "OFI Implementation"
        OFI_INIT["MPIDI_OFI_init_local()"]
        OFI_GLOBAL["MPIDI_OFI_global"]
        OFI_CONTEXTS["MPIDI_OFI_context_t[]"]
        OFI_CAPS["MPIDI_OFI_capabilities_t"]
    end
    
    subgraph "Hardware Layer"
        LIBFABRIC["libfabric Providers"]
        NETWORK_HW["Network Hardware"]
    end
    
    MPI_API --> CH4_CORE
    CH4_CORE --> DEVICE_SELECT
    DEVICE_SELECT --> OFI_NETMOD
    DEVICE_SELECT --> CH3_DEVICE
    OFI_NETMOD --> OFI_INIT
    OFI_NETMOD --> OFI_GLOBAL
    OFI_GLOBAL --> OFI_CONTEXTS
    OFI_GLOBAL --> OFI_CAPS
    OFI_INIT --> LIBFABRIC
    LIBFABRIC --> NETWORK_HW
```

Sources: [src/mpid/ch4/src/ch4_init.c:276-307](), [src/mpid/ch4/netmod/ofi/ofi_init.c:643-806](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531]()

## Device Selection and Configuration

The device selection process determines which communication backend to use based on configuration variables and system capabilities. The selection is performed during MPI initialization.

```mermaid
graph LR
    subgraph "Configuration"
        CVAR_NETMOD["MPIR_CVAR_CH4_NETMOD"]
        CVAR_DEVICE["--with-device"]
        BUILD_CONFIG["Build Configuration"]
    end
    
    subgraph "Selection Logic"
        CHOOSE_NETMOD["choose_netmod()"]
        NETMOD_FUNCS["MPIDI_NM_funcs[]"]
        NETMOD_STRINGS["MPIDI_NM_strings[]"]
    end
    
    subgraph "Available Devices"
        OFI_SELECTED["OFI Selected"]
        CH3_SELECTED["CH3 Selected"]
        DEFAULT_DEVICE["Default: OFI"]
    end
    
    CVAR_NETMOD --> CHOOSE_NETMOD
    BUILD_CONFIG --> CHOOSE_NETMOD
    CHOOSE_NETMOD --> NETMOD_FUNCS
    CHOOSE_NETMOD --> NETMOD_STRINGS
    NETMOD_FUNCS --> OFI_SELECTED
    NETMOD_FUNCS --> CH3_SELECTED
    NETMOD_FUNCS --> DEFAULT_DEVICE
```

Sources: [src/mpid/ch4/src/ch4_init.c:276-307](), [src/mpid/ch4/include/mpidpre.h:24-46]()

## OFI Network Module

The OFI (OpenFabrics Interfaces) netmod is the primary modern communication device in MPICH. It provides high-performance communication through the libfabric library and supports various network providers.

### OFI Global State and Initialization

The OFI netmod maintains global state through the `MPIDI_OFI_global` structure and initializes communication contexts during startup.

```mermaid
graph TB
    subgraph "OFI Initialization Flow"
        INIT_LOCAL["MPIDI_OFI_init_local()"]
        FIND_PROVIDER["MPIDI_OFI_find_provider()"]
        INIT_MULTI_NIC["MPIDI_OFI_init_multi_nic()"]
        CREATE_CONTEXTS["MPIDI_OFI_create_vci_context()"]
    end
    
    subgraph "OFI Global State"
        OFI_GLOBAL_STRUCT["MPIDI_OFI_global_t"]
        PROV_USE["prov_use[MPIDI_OFI_MAX_NICS]"]
        CTX_ARRAY["ctx[MPIDI_CH4_MAX_VCIS * MPIDI_OFI_MAX_NICS]"]
        PER_VCI["per_vci[MPIDI_CH4_MAX_VCIS]"]
        CAPABILITIES["settings: MPIDI_OFI_capabilities_t"]
    end
    
    subgraph "OFI Contexts"
        DOMAIN["fid_domain"]
        ENDPOINT["fid_ep"]
        CQ["fid_cq"]
        AV["fid_av"]
        COUNTERS["fid_cntr"]
    end
    
    INIT_LOCAL --> FIND_PROVIDER
    FIND_PROVIDER --> INIT_MULTI_NIC
    INIT_MULTI_NIC --> CREATE_CONTEXTS
    CREATE_CONTEXTS --> OFI_GLOBAL_STRUCT
    OFI_GLOBAL_STRUCT --> PROV_USE
    OFI_GLOBAL_STRUCT --> CTX_ARRAY
    OFI_GLOBAL_STRUCT --> PER_VCI
    OFI_GLOBAL_STRUCT --> CAPABILITIES
    CTX_ARRAY --> DOMAIN
    CTX_ARRAY --> ENDPOINT
    CTX_ARRAY --> CQ
    CTX_ARRAY --> AV
    CTX_ARRAY --> COUNTERS
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:643-806](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531](), [src/mpid/ch4/netmod/ofi/ofi_types.h:336-356]()

### OFI Communication Operations

The OFI netmod implements various communication operations through libfabric APIs, with support for different message sizes and protocols.

| Operation Type | Implementation | Key Functions |
|---------------|----------------|---------------|
| Point-to-Point Send | [ofi_send.h]() | `MPIDI_OFI_send_lightweight()`, `MPIDI_OFI_send_normal()`, `MPIDI_OFI_send_huge()` |
| Point-to-Point Recv | [ofi_recv.h]() | `MPIDI_OFI_do_irecv()`, `MPIDI_OFI_recv_iov()` |
| RMA Operations | [ofi_rma.h]() | `MPIDI_OFI_do_put()`, `MPIDI_OFI_do_get()`, `MPIDI_OFI_do_accumulate()` |
| Active Messages | [ofi_am_impl.h]() | `MPIDI_OFI_am_isend()`, `MPIDI_OFI_am_recv_event()` |

Sources: [src/mpid/ch4/netmod/ofi/ofi_send.h:122-561](), [src/mpid/ch4/netmod/ofi/ofi_recv.h:100-290](), [src/mpid/ch4/netmod/ofi/ofi_rma.h:176-264]()

## Virtual Communication Interfaces (VCI)

MPICH uses Virtual Communication Interfaces (VCI) to support multiple communication contexts and improved threading performance. Each VCI can have dedicated communication resources.

```mermaid
graph TB
    subgraph "VCI Architecture"
        VCI_0["VCI 0 (Default)"]
        VCI_1["VCI 1"]
        VCI_N["VCI N"]
    end
    
    subgraph "Per-VCI Resources"
        PER_VCI_STRUCT["MPIDI_OFI_per_vci_t"]
        AM_BUFS["am_bufs[]"]
        AM_REQS["am_reqs[]"]
        CQ_BUFFERED["cq_buffered_*"]
        SEQ_TRACKER["am_send/recv_seq_tracker"]
    end
    
    subgraph "OFI Contexts per VCI"
        CTX_CALC["ctx_idx = nic * MPIDI_CH4_MAX_VCIS + vci"]
        OFI_CONTEXT["MPIDI_OFI_context_t"]
        TX_CTX["fid_ep tx"]
        RX_CTX["fid_ep rx"]
        COMPLETION_Q["fid_cq cq"]
    end
    
    VCI_0 --> PER_VCI_STRUCT
    VCI_1 --> PER_VCI_STRUCT
    VCI_N --> PER_VCI_STRUCT
    PER_VCI_STRUCT --> AM_BUFS
    PER_VCI_STRUCT --> AM_REQS
    PER_VCI_STRUCT --> CQ_BUFFERED
    PER_VCI_STRUCT --> SEQ_TRACKER
    VCI_0 --> CTX_CALC
    CTX_CALC --> OFI_CONTEXT
    OFI_CONTEXT --> TX_CTX
    OFI_CONTEXT --> RX_CTX
    OFI_CONTEXT --> COMPLETION_Q
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:296-335](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:244-247](), [src/mpid/ch4/netmod/ofi/ofi_types.h:336-356]()

## Multi-NIC Support

The OFI netmod supports multiple Network Interface Cards (NICs) for improved bandwidth and load distribution across available network resources.

```mermaid
graph LR
    subgraph "Multi-NIC Configuration"
        MAX_NICS["MPIDI_OFI_MAX_NICS"]
        NUM_NICS["MPIDI_OFI_global.num_nics"]
        NIC_INFO["nic_info[MPIDI_OFI_MAX_NICS]"]
    end
    
    subgraph "NIC Selection Strategies"
        PREF_NIC["Preferred NIC Assignment"]
        HASHING["Multi-NIC Hashing"]
        STRIPING["Message Striping"]
    end
    
    subgraph "NIC Selection Functions"
        SENDER_NIC["MPIDI_OFI_multx_sender_nic_index()"]
        RECEIVER_NIC["MPIDI_OFI_multx_receiver_nic_index()"]
        GET_PREF_NIC["MPIDI_OFI_get_pref_nic()"]
    end
    
    subgraph "Communication Context Mapping"
        CTX_INDEX["ctx_idx = nic * MPIDI_CH4_MAX_VCIS + vci"]
        PHYSICAL_ADDR["MPIDI_OFI_av_to_phys()"]
    end
    
    MAX_NICS --> NIC_INFO
    NUM_NICS --> PREF_NIC
    PREF_NIC --> SENDER_NIC
    HASHING --> SENDER_NIC
    STRIPING --> RECEIVER_NIC
    SENDER_NIC --> CTX_INDEX
    RECEIVER_NIC --> CTX_INDEX
    GET_PREF_NIC --> PHYSICAL_ADDR
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:577-622](), [src/mpid/ch4/netmod/ofi/ofi_types.h:438-447](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:444-476]()

## Progress and Event Handling

The OFI netmod implements a sophisticated progress engine to handle completion events and maintain communication progress.

```mermaid
graph TB
    subgraph "Progress Engine"
        PROGRESS_ENTRY["MPIDI_NM_progress()"]
        PROGRESS_UNINLINED["MPIDI_OFI_progress_uninlined()"]
        DISPATCH["MPIDI_OFI_dispatch_function()"]
    end
    
    subgraph "Event Processing"
        CQ_READ["fi_cq_read()"]
        CQ_BUFFERED["CQ Buffering System"]
        EVENT_DISPATCH["Event Handler Dispatch"]
    end
    
    subgraph "Event Types"
        SEND_EVENT["MPIDI_OFI_EVENT_SEND"]
        RECV_EVENT["MPIDI_OFI_EVENT_RECV"]
        RMA_EVENT["MPIDI_OFI_EVENT_CHUNK_DONE"]
        AM_EVENT["MPIDI_OFI_EVENT_AM_RECV"]
        HUGE_EVENT["MPIDI_OFI_EVENT_RECV_HUGE"]
    end
    
    subgraph "Progress Macros"
        OFI_PROGRESS["MPIDI_OFI_PROGRESS(vci)"]
        OFI_PROGRESS_WHILE["MPIDI_OFI_PROGRESS_WHILE(cond, vci)"]
        VCI_PROGRESS["MPIDI_OFI_VCI_PROGRESS(vci)"]
    end
    
    PROGRESS_ENTRY --> PROGRESS_UNINLINED
    PROGRESS_UNINLINED --> CQ_READ
    CQ_READ --> CQ_BUFFERED
    CQ_BUFFERED --> EVENT_DISPATCH
    EVENT_DISPATCH --> DISPATCH
    DISPATCH --> SEND_EVENT
    DISPATCH --> RECV_EVENT
    DISPATCH --> RMA_EVENT
    DISPATCH --> AM_EVENT
    DISPATCH --> HUGE_EVENT
    OFI_PROGRESS --> PROGRESS_ENTRY
    OFI_PROGRESS_WHILE --> PROGRESS_ENTRY
    VCI_PROGRESS --> PROGRESS_ENTRY
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:66-177](), [src/mpid/ch4/netmod/ofi/ofi_events.c:1-50](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:631-708]()

---


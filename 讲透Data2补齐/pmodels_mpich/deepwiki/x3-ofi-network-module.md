<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · extra page OFI Network Module · fetched 2026-11-22 -->

# OFI Network Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maint/Version.base.m4](maint/Version.base.m4)
- [src/mpid/ch4/include/mpidpost.h](src/mpid/ch4/include/mpidpost.h)
- [src/mpid/ch4/include/mpidpre.h](src/mpid/ch4/include/mpidpre.h)
- [src/mpid/ch4/netmod/ofi/globals.c](src/mpid/ch4/netmod/ofi/globals.c)
- [src/mpid/ch4/netmod/ofi/init_addrxchg.c](src/mpid/ch4/netmod/ofi/init_addrxchg.c)
- [src/mpid/ch4/netmod/ofi/init_provider.c](src/mpid/ch4/netmod/ofi/init_provider.c)
- [src/mpid/ch4/netmod/ofi/init_settings.c](src/mpid/ch4/netmod/ofi/init_settings.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.c](src/mpid/ch4/netmod/ofi/ofi_am_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.h](src/mpid/ch4/netmod/ofi/ofi_am_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_am_impl.h](src/mpid/ch4/netmod/ofi/ofi_am_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_capability_sets.h](src/mpid/ch4/netmod/ofi/ofi_capability_sets.h)
- [src/mpid/ch4/netmod/ofi/ofi_events.c](src/mpid/ch4/netmod/ofi/ofi_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_events.h](src/mpid/ch4/netmod/ofi/ofi_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_impl.h](src/mpid/ch4/netmod/ofi/ofi_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_init.c](src/mpid/ch4/netmod/ofi/ofi_init.c)
- [src/mpid/ch4/netmod/ofi/ofi_init.h](src/mpid/ch4/netmod/ofi/ofi_init.h)
- [src/mpid/ch4/netmod/ofi/ofi_nic.c](src/mpid/ch4/netmod/ofi/ofi_nic.c)
- [src/mpid/ch4/netmod/ofi/ofi_pre.h](src/mpid/ch4/netmod/ofi/ofi_pre.h)
- [src/mpid/ch4/netmod/ofi/ofi_probe.h](src/mpid/ch4/netmod/ofi/ofi_probe.h)
- [src/mpid/ch4/netmod/ofi/ofi_progress.h](src/mpid/ch4/netmod/ofi/ofi_progress.h)
- [src/mpid/ch4/netmod/ofi/ofi_recv.h](src/mpid/ch4/netmod/ofi/ofi_recv.h)
- [src/mpid/ch4/netmod/ofi/ofi_rma.c](src/mpid/ch4/netmod/ofi/ofi_rma.c)
- [src/mpid/ch4/netmod/ofi/ofi_rma.h](src/mpid/ch4/netmod/ofi/ofi_rma.h)
- [src/mpid/ch4/netmod/ofi/ofi_send.h](src/mpid/ch4/netmod/ofi/ofi_send.h)
- [src/mpid/ch4/netmod/ofi/ofi_spawn.c](src/mpid/ch4/netmod/ofi/ofi_spawn.c)
- [src/mpid/ch4/netmod/ofi/ofi_types.h](src/mpid/ch4/netmod/ofi/ofi_types.h)
- [src/mpid/ch4/netmod/ofi/ofi_win.c](src/mpid/ch4/netmod/ofi/ofi_win.c)
- [src/mpid/ch4/netmod/ofi/ofi_win.h](src/mpid/ch4/netmod/ofi/ofi_win.h)
- [src/mpid/ch4/netmod/ofi/subconfigure.m4](src/mpid/ch4/netmod/ofi/subconfigure.m4)
- [src/mpid/ch4/netmod/ofi/util.c](src/mpid/ch4/netmod/ofi/util.c)
- [src/mpid/ch4/netmod/ucx/subconfigure.m4](src/mpid/ch4/netmod/ucx/subconfigure.m4)
- [src/mpid/ch4/src/ch4_globals.c](src/mpid/ch4/src/ch4_globals.c)
- [src/mpid/ch4/src/ch4_impl.h](src/mpid/ch4/src/ch4_impl.h)
- [src/mpid/ch4/src/ch4_init.c](src/mpid/ch4/src/ch4_init.c)
- [src/mpid/ch4/src/ch4_progress.h](src/mpid/ch4/src/ch4_progress.h)
- [src/mpid/ch4/src/ch4_request.h](src/mpid/ch4/src/ch4_request.h)
- [src/mpid/ch4/src/ch4_types.h](src/mpid/ch4/src/ch4_types.h)
- [src/mpid/ch4/src/ch4_wait.h](src/mpid/ch4/src/ch4_wait.h)
- [src/mpid/ch4/src/mpidig_init.c](src/mpid/ch4/src/mpidig_init.c)
- [src/mpid/ch4/src/mpidig_request.h](src/mpid/ch4/src/mpidig_request.h)
- [src/mpid/ch4/subconfigure.m4](src/mpid/ch4/subconfigure.m4)

</details>



The OFI (OpenFabrics Interfaces) Network Module is MPICH's high-performance communication backend that provides point-to-point messaging, RMA operations, and active messages through the libfabric library. This netmod is the primary network transport for the modern CH4 device, supporting multiple fabric providers and advanced features like multi-NIC communication, GPU-aware transfers, and scalable endpoints.

For information about the overall CH4 device architecture, see [CH4 Architecture and VCI](#3.1.1). For UCX-based communication, see [UCX Network Module](#3.1.3).

## Architecture Overview

The OFI netmod implements a layered architecture that abstracts libfabric providers while providing high-performance communication primitives for MPI operations.

```mermaid
graph TB
    subgraph "MPI Layer"
        PT2PT["Point-to-Point<br/>MPI_Send/Recv"]
        RMA_OPS["RMA Operations<br/>MPI_Put/Get/Accumulate"]
        COLL["Collective Operations"]
    end
    
    subgraph "OFI Netmod Layer"
        INIT["MPIDI_OFI_init_local"]
        SEND["MPIDI_OFI_send_*"]
        RECV["MPIDI_OFI_recv_*"] 
        RMA["MPIDI_OFI_do_put/get"]
        PROGRESS["MPIDI_OFI_progress"]
    end
    
    subgraph "OFI Core Components"
        PROVIDER["Provider Selection<br/>MPIDI_OFI_find_provider"]
        CTX["Context Management<br/>MPIDI_OFI_context_t"]
        EVENTS["Event Processing<br/>fi_cq_read"]
        AM["Active Messages<br/>MPIDI_OFI_am_*"]
    end
    
    subgraph "Libfabric Interface"
        FABRIC["struct fid_fabric"]
        DOMAIN["struct fid_domain"] 
        EP["struct fid_ep"]
        CQ["struct fid_cq"]
        AV["struct fid_av"]
    end
    
    subgraph "Provider Implementations"
        PSM2["PSM2"]
        VERBS["Verbs/RXM"]
        SOCKETS["Sockets"]
        CXI["CXI"]
        UCX_PROV["UCX Provider"]
    end
    
    PT2PT --> SEND
    PT2PT --> RECV
    RMA_OPS --> RMA
    COLL --> AM
    
    SEND --> CTX
    RECV --> CTX
    RMA --> CTX
    PROGRESS --> EVENTS
    
    INIT --> PROVIDER
    CTX --> EP
    CTX --> CQ
    EVENTS --> CQ
    AM --> EP
    
    EP --> FABRIC
    CQ --> DOMAIN
    AV --> DOMAIN
    DOMAIN --> FABRIC
    
    FABRIC --> PSM2
    FABRIC --> VERBS
    FABRIC --> SOCKETS
    FABRIC --> CXI
    FABRIC --> UCX_PROV
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:1-700](), [src/mpid/ch4/netmod/ofi/ofi_init.c:1-100](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531]()

## Provider Selection and Initialization

The OFI netmod uses a sophisticated provider selection mechanism that matches application requirements with fabric capabilities through predefined capability sets.

```mermaid
graph TB
    subgraph "Initialization Flow"
        START["MPIDI_OFI_init_local"]
        FIND_PROV["MPIDI_OFI_find_provider"]
        MULTI_NIC["MPIDI_OFI_init_multi_nic"]
        CREATE_CTX["MPIDI_OFI_create_vci_context"]
        AM_INIT["MPIDI_OFI_am_init"]
    end
    
    subgraph "Provider Selection"
        HINTS["fi_info hints"]
        GETINFO["fi_getinfo"]
        CAPS["MPIDI_OFI_capabilities_t"]
        MATCH["MPIDI_OFI_match_provider"]
    end
    
    subgraph "Capability Sets"
        DEFAULT["MPIDI_OFI_SET_NUMBER_DEFAULT"]
        PSM2_SET["MPIDI_OFI_SET_NUMBER_PSM2"] 
        VERBS_SET["MPIDI_OFI_SET_NUMBER_VERBS_RXM"]
        SOCKETS_SET["MPIDI_OFI_SET_NUMBER_SOCKETS"]
        CXI_SET["MPIDI_OFI_SET_NUMBER_CXI"]
    end
    
    subgraph "Global State"
        GLOBAL["MPIDI_OFI_global"]
        PROV_USE["prov_use[MPIDI_OFI_MAX_NICS]"]
        NIC_INFO["nic_info[MPIDI_OFI_MAX_NICS]"]
        CONTEXTS["ctx[MPIDI_CH4_MAX_VCIS * MPIDI_OFI_MAX_NICS]"]
    end
    
    START --> FIND_PROV
    FIND_PROV --> HINTS
    HINTS --> GETINFO
    GETINFO --> MATCH
    MATCH --> CAPS
    
    CAPS --> DEFAULT
    CAPS --> PSM2_SET
    CAPS --> VERBS_SET
    CAPS --> SOCKETS_SET
    CAPS --> CXI_SET
    
    FIND_PROV --> MULTI_NIC
    MULTI_NIC --> PROV_USE
    MULTI_NIC --> NIC_INFO
    
    MULTI_NIC --> CREATE_CTX
    CREATE_CTX --> CONTEXTS
    CREATE_CTX --> AM_INIT
    
    GLOBAL --> PROV_USE
    GLOBAL --> NIC_INFO
    GLOBAL --> CONTEXTS
```

The provider selection process evaluates fabric capabilities against predefined sets optimized for specific providers. Each capability set defines required and optional features:

- **Tagged messaging**: `enable_tagged` for MPI point-to-point
- **RMA support**: `enable_rma` for one-sided operations  
- **Atomics**: `enable_atomics` for atomic RMA operations
- **Scalable endpoints**: `enable_scalable_endpoints` for multi-VCI support
- **HMEM support**: `enable_hmem` for GPU-aware communication

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:722-806](), [src/mpid/ch4/netmod/ofi/ofi_capability_sets.h:21-33](), [src/mpid/ch4/netmod/ofi/init_provider.c:1-200]()

## Communication Operations

The OFI netmod provides multiple communication paths optimized for different message sizes and data layouts, supporting both eager and rendezvous protocols.

### Point-to-Point Communication

```mermaid
graph LR
    subgraph "Send Path"
        SEND_API["MPI_Send/Isend"]
        SEND_IMPL["MPIDI_OFI_send"]
        LIGHTWEIGHT["MPIDI_OFI_send_lightweight"]
        NORMAL["MPIDI_OFI_send_normal"] 
        HUGE["MPIDI_OFI_send_huge"]
        IOV["MPIDI_OFI_send_iov"]
    end
    
    subgraph "Receive Path"
        RECV_API["MPI_Recv/Irecv"]
        RECV_IMPL["MPIDI_OFI_do_irecv"]
        RECV_IOV["MPIDI_OFI_recv_iov"]
        RECV_PACK["Pack/Unpack path"]
    end
    
    subgraph "OFI Operations"
        FI_INJECT["fi_tinject"]
        FI_SEND["fi_tsend"]
        FI_SENDMSG["fi_tsendmsg"]
        FI_RECV["fi_trecv"] 
        FI_RECVMSG["fi_trecvmsg"]
    end
    
    SEND_API --> SEND_IMPL
    SEND_IMPL --> LIGHTWEIGHT
    SEND_IMPL --> NORMAL
    SEND_IMPL --> HUGE
    SEND_IMPL --> IOV
    
    RECV_API --> RECV_IMPL  
    RECV_IMPL --> RECV_IOV
    RECV_IMPL --> RECV_PACK
    
    LIGHTWEIGHT --> FI_INJECT
    NORMAL --> FI_SEND
    IOV --> FI_SENDMSG
    HUGE --> FI_SEND
    
    RECV_IOV --> FI_RECVMSG
    RECV_PACK --> FI_RECV
```

The send path selection is based on message size and data contiguity:

- **Lightweight**: Small contiguous messages use `fi_tinject` for zero-copy injection
- **Normal**: Medium messages use `fi_tsend` with optional memory registration
- **IOV**: Non-contiguous data uses scatter-gather with `fi_tsendmsg` 
- **Huge**: Large messages use a control message followed by RMA transfers

Sources: [src/mpid/ch4/netmod/ofi/ofi_send.h:122-256](), [src/mpid/ch4/netmod/ofi/ofi_recv.h:100-300]()

### RMA Operations

```mermaid
graph TB
    subgraph "RMA API"
        PUT["MPI_Put"]
        GET["MPI_Get"] 
        ACC["MPI_Accumulate"]
        GACC["MPI_Get_accumulate"]
    end
    
    subgraph "OFI RMA Implementation"
        DO_PUT["MPIDI_OFI_do_put"]
        DO_GET["MPIDI_OFI_do_get"]
        DO_ACC["MPIDI_OFI_do_accumulate"]
        TARGET_MR["MPIDI_OFI_prepare_target_mr"]
    end
    
    subgraph "Memory Registration"
        WIN_INFO["MPIDI_OFI_winfo_*"]
        MR_KEY["Memory region keys"]
        DYNAMIC_MR["Dynamic MR for GPU"]
    end
    
    subgraph "OFI RMA Calls" 
        FI_WRITE["fi_write/fi_inject_write"]
        FI_READ["fi_read"]
        FI_ATOMIC["fi_atomic/fi_fetch_atomic"]
        FI_COMPARE["fi_compare_atomic"]
    end
    
    PUT --> DO_PUT
    GET --> DO_GET
    ACC --> DO_ACC
    GACC --> DO_ACC
    
    DO_PUT --> TARGET_MR
    DO_GET --> TARGET_MR
    DO_ACC --> TARGET_MR
    
    TARGET_MR --> WIN_INFO
    TARGET_MR --> MR_KEY
    TARGET_MR --> DYNAMIC_MR
    
    DO_PUT --> FI_WRITE
    DO_GET --> FI_READ
    DO_ACC --> FI_ATOMIC
    DO_ACC --> FI_COMPARE
```

RMA operations require careful memory region management and address translation. The `MPIDI_OFI_prepare_target_mr` function handles both static windows (registered at creation) and dynamic windows (per-attachment registration).

Sources: [src/mpid/ch4/netmod/ofi/ofi_rma.h:131-410](), [src/mpid/ch4/netmod/ofi/ofi_win.h:1-200]()

## Configuration and Capabilities

The OFI netmod uses a comprehensive configuration system with CVARs (Configuration Variables) and capability sets to adapt to different fabric providers and application requirements.

### Key Configuration Variables

| CVAR | Default | Purpose |
|------|---------|---------|
| `MPIR_CVAR_CH4_OFI_ENABLE_DATA` | -1 | Enable immediate data fields for source rank |
| `MPIR_CVAR_CH4_OFI_ENABLE_SCALABLE_ENDPOINTS` | -1 | Use OFI scalable endpoints |
| `MPIR_CVAR_CH4_OFI_ENABLE_RMA` | -1 | Enable OFI RMA support |
| `MPIR_CVAR_CH4_OFI_ENABLE_ATOMICS` | -1 | Enable OFI atomics support |
| `MPIR_CVAR_CH4_OFI_ENABLE_HMEM` | 0 | Enable GPU direct RDMA |
| `MPIR_CVAR_CH4_OFI_MAX_NICS` | 1 | Maximum physical NICs to use |
| `MPIR_CVAR_CH4_OFI_EAGER_THRESHOLD` | -1 | Eager/rendezvous threshold |

### Multi-NIC Support

```mermaid
graph TB
    subgraph "Multi-NIC Configuration"
        DETECT["NIC Detection"]
        AFFINITY["Hardware Affinity"]
        SELECTION["NIC Selection"]
    end
    
    subgraph "Communication Strategies"
        STRIPING["Message Striping<br/>ENABLE_MULTI_NIC_STRIPING"]
        HASHING["NIC Hashing<br/>ENABLE_MULTI_NIC_HASHING"] 
        PREFERRED["Preferred NIC<br/>pref_nic array"]
    end
    
    subgraph "Implementation"
        SENDER_NIC["MPIDI_OFI_multx_sender_nic_index"]
        RECEIVER_NIC["MPIDI_OFI_multx_receiver_nic_index"]
        CTX_INDEX["MPIDI_OFI_get_ctx_index"]
    end
    
    DETECT --> AFFINITY
    AFFINITY --> SELECTION
    
    SELECTION --> STRIPING
    SELECTION --> HASHING
    SELECTION --> PREFERRED
    
    STRIPING --> SENDER_NIC
    HASHING --> SENDER_NIC
    PREFERRED --> SENDER_NIC
    
    SENDER_NIC --> CTX_INDEX
    RECEIVER_NIC --> CTX_INDEX
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:22-462](), [src/mpid/ch4/netmod/ofi/ofi_types.h:393-447]()

## Key Data Structures

The OFI netmod maintains state through several critical data structures that coordinate provider capabilities, communication contexts, and request tracking.

### Global State Management

```mermaid
graph TB
    subgraph "MPIDI_OFI_global_t Structure"
        FABRIC["fabric: struct fid_fabric*"]
        PROVS["prov_use[MPIDI_OFI_MAX_NICS]"]
        CONTEXTS["ctx[MPIDI_CH4_MAX_VCIS * MPIDI_OFI_MAX_NICS]"]
        LIMITS["max_msg_size, max_buffered_send, etc."]
        WIN_MAP["win_map: RMA window tracking"]
    end
    
    subgraph "MPIDI_OFI_context_t Structure"
        DOMAIN["domain: struct fid_domain*"]
        EP["ep: struct fid_ep*"]
        TX["tx: struct fid_ep*"] 
        RX["rx: struct fid_ep*"]
        CQ["cq: struct fid_cq*"]
        AV["av: struct fid_av*"]
        CNTR["rma_cmpl_cntr: struct fid_cntr*"]
    end
    
    subgraph "MPIDI_OFI_capabilities_t Structure"
        DATA["enable_data: bool"]
        SCALABLE["enable_scalable_endpoints: bool"]
        RMA["enable_rma: bool"] 
        ATOMICS["enable_atomics: bool"]
        HMEM["enable_hmem: bool"]
        BITS["context_bits, source_bits, tag_bits"]
    end
    
    FABRIC --> PROVS
    PROVS --> CONTEXTS
    CONTEXTS --> DOMAIN
    CONTEXTS --> EP
    CONTEXTS --> CQ
    
    DOMAIN --> TX
    DOMAIN --> RX
    DOMAIN --> AV
    DOMAIN --> CNTR
    
    LIMITS --> DATA
    LIMITS --> SCALABLE
    LIMITS --> RMA
```

### Request Tracking

The OFI netmod extends the base MPI request structure with provider-specific fields for tracking operations through completion queues.

```c
typedef struct MPIDI_OFI_request_t {
    struct fi_context context[MPIDI_OFI_CONTEXT_STRUCTS];
    int event_id;
    union {
        struct {
            void *pack_buffer;
            struct iovec *iovs;
        } noncontig;
        struct {
            MPIDI_OFI_huge_remote_info_t *remote_info;
            struct fid_mr **send_mrs;
        } huge;
        struct {
            void *remote_addr;
            uint64_t cq_data;
            size_t chunk_sz;
        } pipeline_info;
    };
} MPIDI_OFI_request_t;
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:456-694](), [src/mpid/ch4/netmod/ofi/ofi_pre.h:40-150]()

## Progress Engine and Event Processing

The OFI netmod implements a sophisticated progress engine that polls completion queues and processes events to advance communication operations.

```mermaid
graph TB
    subgraph "Progress Entry Points"
        PROGRESS["MPIDI_NM_progress"]
        VCI_PROGRESS["MPIDI_OFI_VCI_PROGRESS"] 
        UNINLINED["MPIDI_OFI_progress_uninlined"]
    end
    
    subgraph "Event Processing"
        CQ_READ["fi_cq_read"]
        DISPATCH["MPIDI_OFI_dispatch_function"]
        HANDLE_ERROR["MPIDI_OFI_handle_cq_error"]
    end
    
    subgraph "Event Types"
        SEND_EVENT["MPIDI_OFI_EVENT_SEND"]
        RECV_EVENT["MPIDI_OFI_EVENT_RECV"]
        RMA_EVENT["MPIDI_OFI_EVENT_CHUNK_DONE"]
        AM_EVENT["MPIDI_OFI_EVENT_AM_RECV"]
        HUGE_EVENT["MPIDI_OFI_EVENT_SEND_HUGE"]
    end
    
    subgraph "Completion Handling"
        REQ_COMPLETE["MPIR_Request_complete"]
        WIN_PROGRESS["MPIDI_OFI_win_do_progress"]
        AM_HANDLER["Active message handlers"]
    end
    
    PROGRESS --> VCI_PROGRESS
    VCI_PROGRESS --> UNINLINED
    UNINLINED --> CQ_READ
    
    CQ_READ --> DISPATCH
    CQ_READ --> HANDLE_ERROR
    
    DISPATCH --> SEND_EVENT
    DISPATCH --> RECV_EVENT  
    DISPATCH --> RMA_EVENT
    DISPATCH --> AM_EVENT
    DISPATCH --> HUGE_EVENT
    
    SEND_EVENT --> REQ_COMPLETE
    RECV_EVENT --> REQ_COMPLETE
    RMA_EVENT --> WIN_PROGRESS
    AM_EVENT --> AM_HANDLER
    HUGE_EVENT --> REQ_COMPLETE
```

The progress engine supports both automatic progress (when available from the provider) and manual progress through periodic polling. Event processing is optimized with completion queue buffering to handle bursts of completions efficiently.

Sources: [src/mpid/ch4/netmod/ofi/ofi_events.c:1-100](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:59-708]()

---


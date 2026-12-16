<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · extra page UCX Network Module · fetched 2026-11-22 -->

# UCX Network Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/ch4_api.txt](src/mpid/ch4/ch4_api.txt)
- [src/mpid/ch4/netmod/ofi/ofi_am.h](src/mpid/ch4/netmod/ofi/ofi_am.h)
- [src/mpid/ch4/netmod/ofi/ofi_comm.c](src/mpid/ch4/netmod/ofi/ofi_comm.c)
- [src/mpid/ch4/netmod/ucx/ucx_am.h](src/mpid/ch4/netmod/ucx/ucx_am.h)
- [src/mpid/ch4/netmod/ucx/ucx_comm.c](src/mpid/ch4/netmod/ucx/ucx_comm.c)
- [src/mpid/ch4/netmod/ucx/ucx_impl.h](src/mpid/ch4/netmod/ucx/ucx_impl.h)
- [src/mpid/ch4/netmod/ucx/ucx_init.c](src/mpid/ch4/netmod/ucx/ucx_init.c)
- [src/mpid/ch4/netmod/ucx/ucx_pre.h](src/mpid/ch4/netmod/ucx/ucx_pre.h)
- [src/mpid/ch4/netmod/ucx/ucx_probe.h](src/mpid/ch4/netmod/ucx/ucx_probe.h)
- [src/mpid/ch4/netmod/ucx/ucx_recv.h](src/mpid/ch4/netmod/ucx/ucx_recv.h)
- [src/mpid/ch4/netmod/ucx/ucx_rma.h](src/mpid/ch4/netmod/ucx/ucx_rma.h)
- [src/mpid/ch4/netmod/ucx/ucx_send.h](src/mpid/ch4/netmod/ucx/ucx_send.h)
- [src/mpid/ch4/netmod/ucx/ucx_types.h](src/mpid/ch4/netmod/ucx/ucx_types.h)
- [src/mpid/ch4/netmod/ucx/ucx_win.c](src/mpid/ch4/netmod/ucx/ucx_win.c)
- [src/mpid/ch4/netmod/ucx/ucx_win.h](src/mpid/ch4/netmod/ucx/ucx_win.h)
- [src/mpid/ch4/shm/posix/posix_rma.h](src/mpid/ch4/shm/posix/posix_rma.h)
- [src/mpid/ch4/shm/src/shm_am.h](src/mpid/ch4/shm/src/shm_am.h)
- [src/mpid/ch4/shm/src/shm_hooks.c](src/mpid/ch4/shm/src/shm_hooks.c)
- [src/mpid/ch4/src/mpidig_win.c](src/mpid/ch4/src/mpidig_win.c)
- [src/mpid/ch4/src/mpidig_win.h](src/mpid/ch4/src/mpidig_win.h)

</details>



The UCX Network Module is a network transport implementation within the CH4 device layer that provides high-performance communication using the Unified Communication X (UCX) library. This module implements the MPICH netmod interface to support point-to-point messaging, active messaging, remote memory access (RMA), and collective operations over various network fabrics.

For information about the overall CH4 device architecture, see [CH4 Architecture and VCI](#3.1.1). For details about the OFI network module alternative, see [OFI Network Module](#3.1.2).

## Architecture Overview

The UCX netmod integrates with the CH4 device layer to provide network communication services. It translates MPI operations into UCX library calls and manages the lifecycle of UCX contexts, workers, and endpoints.

### UCX Netmod Architecture

```mermaid
graph TB
    subgraph "CH4 Device Layer"
        CH4_API["CH4 API Layer"]
        VCI_MGR["VCI Management"]
    end
    
    subgraph "UCX Netmod Implementation"
        UCX_INIT["MPIDI_UCX_init_local<br/>ucx_init.c"]
        UCX_COMM["Communication Ops<br/>ucx_send.h, ucx_recv.h"]
        UCX_AM["Active Messaging<br/>ucx_am.h"]
        UCX_RMA["RMA Operations<br/>ucx_rma.h"]
        UCX_WIN["Window Management<br/>ucx_win.h, ucx_win.c"]
        UCX_PROBE["Message Probing<br/>ucx_probe.h"]
    end
    
    subgraph "UCX Library Layer"
        UCP_CONTEXT["ucp_context_h"]
        UCP_WORKER["ucp_worker_h"]
        UCP_EP["ucp_ep_h endpoints"]
        UCP_MEM["ucp_mem_h memory"]
    end
    
    subgraph "UCX Core Data Structures"
        UCX_GLOBAL["MPIDI_UCX_global"]
        UCX_AV["MPIDI_UCX_addr_t"]
        UCX_REQ["MPIDI_UCX_request_t"]
        UCX_WIN_INFO["MPIDI_UCX_win_info_t"]
    end
    
    CH4_API --> UCX_INIT
    CH4_API --> UCX_COMM
    CH4_API --> UCX_AM
    CH4_API --> UCX_RMA
    VCI_MGR --> UCX_INIT
    
    UCX_INIT --> UCP_CONTEXT
    UCX_INIT --> UCP_WORKER
    UCX_COMM --> UCP_EP
    UCX_AM --> UCP_EP
    UCX_RMA --> UCP_MEM
    UCX_WIN --> UCP_MEM
    
    UCX_INIT --> UCX_GLOBAL
    UCX_COMM --> UCX_AV
    UCX_COMM --> UCX_REQ
    UCX_WIN --> UCX_WIN_INFO
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_init.c:160-234](), [src/mpid/ch4/netmod/ucx/ucx_impl.h:20-42](), [src/mpid/ch4/netmod/ucx/ucx_types.h:32-41]()

## Core Data Structures

The UCX netmod uses several key data structures to manage communication state and interact with the UCX library.

### Global State and Context Management

```mermaid
graph LR
    subgraph "MPIDI_UCX_global_t"
        GLOBAL_CTX["ucp_context_h context"]
        GLOBAL_CTXS["MPIDI_UCX_context_t ctx[MAX_VCIS]"]
        GLOBAL_VCIS["int num_vcis"]
    end
    
    subgraph "MPIDI_UCX_context_t per VCI"
        CTX_WORKER["ucp_worker_h worker"]
        CTX_ADDR["ucp_address_t* if_address"]
        CTX_LEN["size_t addrname_len"]
    end
    
    subgraph "MPIDI_UCX_addr_t per rank"
        AV_DEST["ucp_ep_h dest[vci_src][vci_dst]"]
    end
    
    GLOBAL_CTXS --> CTX_WORKER
    GLOBAL_CTXS --> CTX_ADDR
    GLOBAL_CTXS --> CTX_LEN
    
    CTX_WORKER --> AV_DEST
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_types.h:25-41](), [src/mpid/ch4/netmod/ucx/ucx_pre.h:113-115]()

The `MPIDI_UCX_global` structure maintains the UCX context and per-VCI worker information. Each VCI (Virtual Communication Interface) has its own UCX worker and address, enabling concurrent communication on different VCIs.

## Initialization and Lifecycle

### UCX Netmod Initialization Flow

```mermaid
sequenceDiagram
    participant CH4 as "CH4 Device"
    participant UCX_INIT as "MPIDI_UCX_init_local"
    participant UCX_LIB as "UCX Library"
    participant ADDR_EXCH as "Address Exchange"
    
    CH4->>UCX_INIT: Initialize netmod
    UCX_INIT->>UCX_LIB: ucp_init(&ucp_params, config, &context)
    UCX_INIT->>UCX_INIT: MPIDI_UCX_init_worker(vci=0)
    UCX_INIT->>UCX_LIB: ucp_worker_create(context, &worker_params, &worker)
    UCX_INIT->>UCX_LIB: ucp_worker_get_address(worker, &if_address)
    UCX_INIT->>UCX_LIB: ucp_worker_set_am_handler(worker, handler_id, callback)
    UCX_INIT->>ADDR_EXCH: Insert self address to AV
    UCX_INIT-->>CH4: Return tag_bits capability
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_init.c:160-234](), [src/mpid/ch4/netmod/ucx/ucx_init.c:41-77]()

The initialization process creates a UCX context with features for tagged messaging, RMA, and active messaging. It sets up request callbacks and exchanges addresses with other processes for endpoint creation.

### UCX Configuration and Features

The UCX netmod initializes with specific features and configuration:

- **Tagged messaging** (`UCP_FEATURE_TAG`) for point-to-point communication
- **RMA operations** (`UCP_FEATURE_RMA`) for one-sided communication  
- **Active messaging** (`UCP_FEATURE_AM`) for low-level messaging
- **Multi-threading support** when `MPICH_IS_THREADED` is defined

Sources: [src/mpid/ch4/netmod/ucx/ucx_init.c:177-192]()

## Communication Operations

### Point-to-Point Communication

The UCX netmod implements MPI point-to-point operations through tagged messaging:

```mermaid
graph TD
    subgraph "Send Operations"
        ISEND["MPIDI_NM_mpi_isend"]
        UCX_SEND["MPIDI_UCX_send"]
        UCP_SEND["ucp_tag_send_nbx/ucp_tag_send_sync_nbx"]
    end
    
    subgraph "Receive Operations"  
        IRECV["MPIDI_NM_mpi_irecv"]
        UCX_RECV["MPIDI_UCX_recv"]
        UCP_RECV["ucp_tag_recv_nbx"]
    end
    
    subgraph "Datatype Handling"
        DT_CONTIG["Contiguous Data"]
        DT_NONCONTIG["Non-contiguous Data"]
        UCX_DT["UCX Datatype"]
        PACK_UNPACK["Pack/Unpack"]
        IOV["IOV handling"]
    end
    
    ISEND --> UCX_SEND
    UCX_SEND --> UCP_SEND
    
    IRECV --> UCX_RECV  
    UCX_RECV --> UCP_RECV
    
    UCX_SEND --> DT_CONTIG
    UCX_SEND --> DT_NONCONTIG
    UCX_RECV --> DT_CONTIG
    UCX_RECV --> DT_NONCONTIG
    
    DT_NONCONTIG --> UCX_DT
    DT_NONCONTIG --> PACK_UNPACK
    DT_NONCONTIG --> IOV
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_send.h:131-170](), [src/mpid/ch4/netmod/ucx/ucx_recv.h:122-228]()

### UCX Tag Layout

The UCX netmod uses a 64-bit tag layout to encode MPI message information:

| Context ID (16 bits) | Source Rank (16 bits) | Protocol (1 bit) | Message Tag (31 bits) |

The tag construction and extraction functions handle this encoding:

- `MPIDI_UCX_init_tag()` - Creates UCX tag from MPI parameters
- `MPIDI_UCX_recv_tag()` - Creates receive tag with wildcards  
- `MPIDI_UCX_get_tag()` / `MPIDI_UCX_get_source()` - Extract MPI information

Sources: [src/mpid/ch4/netmod/ucx/ucx_impl.h:43-88](), [src/mpid/ch4/netmod/ucx/ucx_types.h:43-66]()

### Active Messaging

UCX active messaging provides low-level communication for MPICH's internal protocols:

```mermaid
graph TB
    subgraph "AM Send Path"
        AM_ISEND["MPIDI_NM_am_isend"]
        AM_HDR["ucx_hdr preparation"]
        UCP_AM_SEND["ucp_am_send_nbx"]
        AM_CALLBACK["MPIDI_UCX_am_isend_callback_nbx"]
    end
    
    subgraph "AM Receive Path"
        AM_HANDLER["MPIDI_UCX_am_nbx_handler"]
        AM_RECV["MPIDI_UCX_do_am_recv"]
        MPIDIG_CB["MPIDIG handler callback"]
    end
    
    subgraph "Data Handling"
        EAGER["Eager (inline data)"]
        RNDV["Rendezvous (large data)"]
        PACK["Data packing"]
    end
    
    AM_ISEND --> AM_HDR
    AM_HDR --> UCP_AM_SEND
    UCP_AM_SEND --> AM_CALLBACK
    
    UCP_AM_SEND -.-> AM_HANDLER
    AM_HANDLER --> AM_RECV
    AM_RECV --> MPIDIG_CB
    
    AM_ISEND --> EAGER
    AM_ISEND --> RNDV
    AM_HDR --> PACK
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_am.h:11-163](), [src/mpid/ch4/netmod/ucx/ucx_impl.h:134-151]()

## RMA Operations

The UCX netmod implements one-sided RMA operations using UCX's native RMA capabilities for contiguous data and falls back to active messaging for complex cases.

### RMA Operation Flow

```mermaid
graph TD
    subgraph "RMA Interface"
        PUT["MPIDI_NM_mpi_put"]
        GET["MPIDI_NM_mpi_get"]
        RPUT["MPIDI_NM_mpi_rput"]
        RGET["MPIDI_NM_mpi_rget"]
    end
    
    subgraph "UCX RMA Implementation" 
        DO_PUT["MPIDI_UCX_do_put"]
        DO_GET["MPIDI_UCX_do_get"]
        CONTIG_PUT["MPIDI_UCX_contig_put"]
        CONTIG_GET["MPIDI_UCX_contig_get"]
        NONCONTIG_PUT["MPIDI_UCX_noncontig_put"]
    end
    
    subgraph "UCX Library Calls"
        UCP_PUT["ucp_put_nbi/ucp_put_nb"]
        UCP_GET["ucp_get_nbi/ucp_get_nb"]
        UCP_FLUSH["ucp_worker_flush_nb"]
    end
    
    subgraph "Fallback Path"
        MPIDIG_PUT["MPIDIG_mpi_put"]
        MPIDIG_GET["MPIDIG_mpi_get"]
    end
    
    PUT --> DO_PUT
    GET --> DO_GET
    RPUT --> DO_PUT
    RGET --> DO_GET
    
    DO_PUT --> CONTIG_PUT
    DO_PUT --> NONCONTIG_PUT
    DO_GET --> CONTIG_GET
    
    CONTIG_PUT --> UCP_PUT
    CONTIG_GET --> UCP_GET
    NONCONTIG_PUT --> UCP_PUT
    
    DO_PUT -.-> MPIDIG_PUT
    DO_GET -.-> MPIDIG_GET
    
    UCP_PUT --> UCP_FLUSH
    UCP_GET --> UCP_FLUSH
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_rma.h:182-304](), [src/mpid/ch4/netmod/ucx/ucx_rma.h:27-128]()

### Window Memory Management

UCX windows use memory mapping and remote key exchange for efficient RMA:

```mermaid
graph LR
    subgraph "Window Creation"
        WIN_CREATE["Window Create/Allocate"]
        MEM_MAP["ucp_mem_map"]
        RKEY_PACK["ucp_rkey_pack"]
        ALLGATHER["Address/RKey Exchange"]
    end
    
    subgraph "Per-Target Info"
        WIN_INFO["MPIDI_UCX_win_info_t"]
        RKEY["ucp_rkey_h rkey"]
        ADDR["uint64_t addr"]
        DISP["uint32_t disp"]
    end
    
    subgraph "Synchronization"
        TARGET_SYNC["MPIDI_UCX_win_target_sync_t"]
        FLUSH_LOCAL["FLUSH_LOCAL flag"]
        FLUSH_REMOTE["FLUSH flag"]
    end
    
    WIN_CREATE --> MEM_MAP
    MEM_MAP --> RKEY_PACK
    RKEY_PACK --> ALLGATHER
    ALLGATHER --> WIN_INFO
    
    WIN_INFO --> RKEY
    WIN_INFO --> ADDR  
    WIN_INFO --> DISP
    
    WIN_INFO --> TARGET_SYNC
    TARGET_SYNC --> FLUSH_LOCAL
    TARGET_SYNC --> FLUSH_REMOTE
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_win.c:14-177](), [src/mpid/ch4/netmod/ucx/ucx_pre.h:87-110]()

## Datatype and Memory Handling

The UCX netmod supports multiple strategies for handling non-contiguous datatypes:

| Strategy | Condition | Implementation |
|----------|-----------|----------------|
| Contiguous | `dt_contig == true` | Direct pointer to data |
| UCX Datatype | `MPIR_CVAR_UCX_DT_RECV == true` | UCX native datatype |
| IOV | High density, UCX 1.16+ | `ucp_dt_iov_t` array |
| Pack/Unpack | Default fallback | Temporary buffer |

The datatype strategy selection occurs in the receive path with different completion handlers for each approach.

Sources: [src/mpid/ch4/netmod/ucx/ucx_recv.h:167-212]()

## VCI and Threading Integration

The UCX netmod integrates with CH4's VCI system for concurrent communication:

- Each VCI maintains its own UCX worker and endpoints
- Thread-safe access controlled by `MPIDI_UCX_THREAD_CS_ENTER_VCI()`
- Endpoint selection uses `[vci_src][vci_dst]` matrix in address vector
- VCI-aware progress and completion handling

Sources: [src/mpid/ch4/netmod/ucx/ucx_impl.h:29-41](), [src/mpid/ch4/netmod/ucx/ucx_pre.h:114]()

## GPU and Device Memory Support

UCX netmod provides limited GPU memory support:

- GPU device memory detection using `MPIR_GPU_query_pointer_is_dev()`
- GPU RMA operations fall back to MPIDIG for device buffers
- Memory mapping disabled for CUDA device buffers due to UCX limitations

Sources: [src/mpid/ch4/netmod/ucx/ucx_win.c:53-57](), [src/mpid/ch4/netmod/ucx/ucx_rma.h:318-320]()

---


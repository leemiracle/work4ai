<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · extra page UCX Component · fetched 2026-11-19 -->

# UCX Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ompi_check_ucx.m4](config/ompi_check_ucx.m4)
- [ompi/mca/osc/ucx/osc_ucx.h](ompi/mca/osc/ucx/osc_ucx.h)
- [ompi/mca/osc/ucx/osc_ucx_active_target.c](ompi/mca/osc/ucx/osc_ucx_active_target.c)
- [ompi/mca/osc/ucx/osc_ucx_comm.c](ompi/mca/osc/ucx/osc_ucx_comm.c)
- [ompi/mca/osc/ucx/osc_ucx_component.c](ompi/mca/osc/ucx/osc_ucx_component.c)
- [ompi/mca/osc/ucx/osc_ucx_passive_target.c](ompi/mca/osc/ucx/osc_ucx_passive_target.c)
- [ompi/mca/osc/ucx/osc_ucx_request.c](ompi/mca/osc/ucx/osc_ucx_request.c)
- [ompi/mca/osc/ucx/osc_ucx_request.h](ompi/mca/osc/ucx/osc_ucx_request.h)
- [ompi/mca/pml/ucx/pml_ucx.c](ompi/mca/pml/ucx/pml_ucx.c)
- [ompi/mca/pml/ucx/pml_ucx.h](ompi/mca/pml/ucx/pml_ucx.h)
- [ompi/mca/pml/ucx/pml_ucx_component.c](ompi/mca/pml/ucx/pml_ucx_component.c)
- [ompi/mca/pml/ucx/pml_ucx_datatype.c](ompi/mca/pml/ucx/pml_ucx_datatype.c)
- [ompi/mca/pml/ucx/pml_ucx_datatype.h](ompi/mca/pml/ucx/pml_ucx_datatype.h)
- [ompi/mca/pml/ucx/pml_ucx_request.c](ompi/mca/pml/ucx/pml_ucx_request.c)
- [ompi/mca/pml/ucx/pml_ucx_request.h](ompi/mca/pml/ucx/pml_ucx_request.h)
- [opal/mca/common/ucx/Makefile.am](opal/mca/common/ucx/Makefile.am)
- [opal/mca/common/ucx/common_ucx.c](opal/mca/common/ucx/common_ucx.c)
- [opal/mca/common/ucx/common_ucx.h](opal/mca/common/ucx/common_ucx.h)
- [opal/mca/common/ucx/common_ucx_wpool.c](opal/mca/common/ucx/common_ucx_wpool.c)
- [opal/mca/common/ucx/common_ucx_wpool.h](opal/mca/common/ucx/common_ucx_wpool.h)
- [opal/mca/common/ucx/common_ucx_wpool_int.h](opal/mca/common/ucx/common_ucx_wpool_int.h)
- [oshmem/mca/sshmem/ucx/Makefile.am](oshmem/mca/sshmem/ucx/Makefile.am)
- [oshmem/mca/sshmem/ucx/configure.m4](oshmem/mca/sshmem/ucx/configure.m4)
- [oshmem/mca/sshmem/ucx/sshmem_ucx.h](oshmem/mca/sshmem/ucx/sshmem_ucx.h)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_component.c](oshmem/mca/sshmem/ucx/sshmem_ucx_component.c)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_module.c](oshmem/mca/sshmem/ucx/sshmem_ucx_module.c)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_shadow.c](oshmem/mca/sshmem/ucx/sshmem_ucx_shadow.c)

</details>



This document covers the UCX (Unified Communication X) components within Open MPI, including both the PML (Point-to-Point Messaging Layer) UCX component and the OSC (One-Sided Communication) UCX component. These components provide high-performance communication using the UCX library for point-to-point messaging, RMA operations, and atomic operations.

For information about other point-to-point messaging components, see [OB1 Component](#5.1.1) and [MTL Framework](#5.1.3). For details about one-sided communication concepts, see [One-Sided Communication (RMA)](#5.2).

## Architecture Overview

The UCX components in Open MPI are built on a layered architecture that leverages the UCX library's unified communication capabilities. The design includes shared infrastructure through the common UCX framework and specialized implementations for different communication patterns.

```mermaid
graph TB
    subgraph "MPI Application Layer"
        MPI_PT["MPI Point-to-Point<br/>MPI_Send/Recv"]
        MPI_RMA["MPI One-Sided<br/>MPI_Put/Get"]
    end
    
    subgraph "Open MPI UCX Components"
        PML_UCX["mca_pml_ucx_module_t<br/>PML UCX Component"]
        OSC_UCX["ompi_osc_ucx_module_t<br/>OSC UCX Component"]
    end
    
    subgraph "Common UCX Infrastructure"
        WPOOL["opal_common_ucx_wpool_t<br/>Worker Pool"]
        WPMEM["opal_common_ucx_wpmem_t<br/>Memory Management"]
        CTX["opal_common_ucx_ctx_t<br/>Communication Context"]
    end
    
    subgraph "UCX Library"
        UCP_CTX["ucp_context_h<br/>UCP Context"]
        UCP_WORKER["ucp_worker_h<br/>UCP Worker"]
        UCP_EP["ucp_ep_h<br/>UCP Endpoint"]
        UCP_MEM["ucp_mem_h<br/>UCP Memory"]
    end
    
    MPI_PT --> PML_UCX
    MPI_RMA --> OSC_UCX
    
    PML_UCX --> WPOOL
    OSC_UCX --> WPOOL
    OSC_UCX --> WPMEM
    OSC_UCX --> CTX
    
    WPOOL --> UCP_CTX
    WPOOL --> UCP_WORKER
    WPMEM --> UCP_MEM
    CTX --> UCP_EP
```

Sources: [ompi/mca/pml/ucx/pml_ucx.h:39-62](), [ompi/mca/osc/ucx/osc_ucx.h:119-159](), [opal/mca/common/ucx/common_ucx_wpool.h:45-59]()

## PML UCX Component

The PML UCX component (`mca_pml_ucx_module_t`) provides point-to-point messaging functionality using UCX's tag matching capabilities. It implements the standard MPI send/receive operations with optimizations for different message sizes and communication patterns.

### Core Structure and Initialization

```mermaid
graph TB
    subgraph "PML UCX Module"
        MODULE["mca_pml_ucx_module_t<br/>ompi_pml_ucx"]
        CONTEXT["ucp_context_h<br/>ucp_context"]
        WORKER["ucp_worker_h<br/>ucp_worker"]
        DATATYPES["predefined_types[]<br/>UCX datatypes"]
        REQUESTS["persistent_reqs<br/>Request pool"]
    end
    
    subgraph "Communication Operations"
        SEND["mca_pml_ucx_send()<br/>Blocking send"]
        ISEND["mca_pml_ucx_isend()<br/>Non-blocking send"]
        RECV["mca_pml_ucx_recv()<br/>Blocking receive"]
        IRECV["mca_pml_ucx_irecv()<br/>Non-blocking receive"]
    end
    
    subgraph "UCX Operations"
        TAG_SEND["ucp_tag_send_nb()<br/>UCX tag send"]
        TAG_RECV["ucp_tag_recv_nb()<br/>UCX tag receive"]
        EP["ucp_ep_h<br/>Endpoints"]
    end
    
    MODULE --> CONTEXT
    MODULE --> WORKER
    MODULE --> DATATYPES
    MODULE --> REQUESTS
    
    SEND --> TAG_SEND
    ISEND --> TAG_SEND
    RECV --> TAG_RECV
    IRECV --> TAG_RECV
    
    TAG_SEND --> EP
    TAG_RECV --> EP
```

The PML UCX module is initialized through `mca_pml_ucx_init()` which creates the UCP context and worker, sets up datatype mappings, and configures request handling.

Sources: [ompi/mca/pml/ucx/pml_ucx.h:39-62](), [ompi/mca/pml/ucx/pml_ucx.c:287-369]()

### Tag Encoding and Message Matching

UCX PML uses a 64-bit tag encoding scheme for message matching that includes the MPI tag, source rank, and communicator context:

```mermaid
graph LR
    subgraph "64-bit UCX Tag Structure"
        TAG["MPI Tag<br/>(24 bits)"]
        RANK["Source Rank<br/>(20 bits)"]
        CONTEXT["Context ID<br/>(20 bits)"]
    end
    
    TAG --> RANK
    RANK --> CONTEXT
    
    subgraph "Tag Operations"
        MAKE_SEND["PML_UCX_MAKE_SEND_TAG()"]
        MAKE_RECV["PML_UCX_MAKE_RECV_TAG()"]
        GET_SRC["PML_UCX_TAG_GET_SOURCE()"]
        GET_TAG["PML_UCX_TAG_GET_MPI_TAG()"]
    end
```

The tag encoding allows UCX's hardware-accelerated tag matching to efficiently route messages while preserving MPI semantics.

Sources: [ompi/mca/pml/ucx/pml_ucx_request.h:33-74]()

### Request Management and Completion

```mermaid
graph TB
    subgraph "Request Types"
        OMPI_REQ["ompi_request_t<br/>Base MPI request"]
        PERS_REQ["mca_pml_ucx_persistent_request_t<br/>Persistent requests"]
        CONV["mca_pml_ucx_convertor_t<br/>Datatype converters"]
    end
    
    subgraph "Completion Handlers"
        SEND_COMP["mca_pml_ucx_send_completion()"]
        RECV_COMP["mca_pml_ucx_recv_completion()"]
        BSEND_COMP["mca_pml_ucx_bsend_completion()"]
    end
    
    subgraph "Request Lifecycle"
        INIT["mca_pml_ucx_request_init()"]
        FREE["mca_pml_ucx_request_free()"]
        CLEANUP["mca_pml_ucx_request_cleanup()"]
    end
    
    OMPI_REQ --> SEND_COMP
    OMPI_REQ --> RECV_COMP
    PERS_REQ --> SEND_COMP
    
    INIT --> OMPI_REQ
    OMPI_REQ --> FREE
    FREE --> CLEANUP
```

Sources: [ompi/mca/pml/ucx/pml_ucx_request.c:24-48](), [ompi/mca/pml/ucx/pml_ucx_request.h:100-116]()

## OSC UCX Component

The OSC UCX component (`ompi_osc_ucx_module_t`) implements MPI's one-sided communication (RMA) operations using UCX's RMA capabilities and atomic operations.

### Window Management

```mermaid
graph TB
    subgraph "OSC UCX Module"
        MODULE["ompi_osc_ucx_module_t"]
        FLAVOR["flavor<br/>MPI_WIN_FLAVOR_*"]
        MEM["opal_common_ucx_wpmem_t<br/>Memory registration"]
        STATE_MEM["state_mem<br/>State memory"]
        ADDRS["addrs[]<br/>Remote addresses"]
    end
    
    subgraph "Window Operations"
        PUT["ompi_osc_ucx_put()"]
        GET["ompi_osc_ucx_get()"]
        ACCUMULATE["ompi_osc_ucx_accumulate()"]
        CAS["ompi_osc_ucx_compare_and_swap()"]
    end
    
    subgraph "Synchronization"
        FENCE["ompi_osc_ucx_fence()"]
        LOCK["ompi_osc_ucx_lock()"]
        FLUSH["ompi_osc_ucx_flush()"]
    end
    
    MODULE --> MEM
    MODULE --> STATE_MEM
    MODULE --> ADDRS
    
    PUT --> MEM
    GET --> MEM
    ACCUMULATE --> MEM
    CAS --> MEM
    
    FENCE --> FLUSH
    LOCK --> STATE_MEM
```

Sources: [ompi/mca/osc/ucx/osc_ucx.h:119-159](), [ompi/mca/osc/ucx/osc_ucx_comm.c:502-551]()

### RMA Operations Implementation

The OSC UCX component implements RMA operations through a combination of UCX memory operations and atomic operations:

```mermaid
graph LR
    subgraph "RMA Operation Flow"
        CHECK["check_sync_state()"]
        DYNAMIC["CHECK_DYNAMIC_WIN()"]
        OPERATION["UCX RMA Operation"]
        COMPLETION["Operation Completion"]
    end
    
    CHECK --> DYNAMIC
    DYNAMIC --> OPERATION
    OPERATION --> COMPLETION
    
    subgraph "UCX Operations"
        UCP_PUT["ucp_put_nbi()"]
        UCP_GET["ucp_get_nbi()"]
        UCP_ATOMIC["ucp_atomic_fetch_nb()"]
    end
    
    OPERATION --> UCP_PUT
    OPERATION --> UCP_GET
    OPERATION --> UCP_ATOMIC
```

Sources: [ompi/mca/osc/ucx/osc_ucx_comm.c:514-550](), [ompi/mca/osc/ucx/osc_ucx_comm.c:566-603]()

### Epoch and Synchronization Management

```mermaid
graph TB
    subgraph "Epoch Types"
        NONE["NONE_EPOCH"]
        FENCE["FENCE_EPOCH"]
        POST_WAIT["POST_WAIT_EPOCH"]
        START_COMPLETE["START_COMPLETE_EPOCH"]
        PASSIVE["PASSIVE_EPOCH"]
        PASSIVE_ALL["PASSIVE_ALL_EPOCH"]
    end
    
    subgraph "Synchronization State"
        STATE["ompi_osc_ucx_state_t"]
        LOCK_STATE["lock"]
        ACC_LOCK["acc_lock"]
        REQ_FLAG["req_flag"]
        COMPLETE_COUNT["complete_count"]
    end
    
    STATE --> LOCK_STATE
    STATE --> ACC_LOCK
    STATE --> REQ_FLAG
    STATE --> COMPLETE_COUNT
```

Sources: [ompi/mca/osc/ucx/osc_ucx.h:61-87](), [ompi/mca/osc/ucx/osc_ucx.h:102-112]()

## Common UCX Infrastructure

The common UCX infrastructure provides shared functionality for both PML and OSC components through the `opal_common_ucx` framework.

### Worker Pool Architecture

```mermaid
graph TB
    subgraph "Worker Pool (opal_common_ucx_wpool_t)"
        POOL["Worker Pool"]
        UCP_CTX["ucp_context_h<br/>ucp_ctx"]
        DFLT_WINFO["dflt_winfo<br/>Default worker"]
        IDLE["idle_workers<br/>Idle worker list"]
        ACTIVE["active_workers<br/>Active worker list"]
    end
    
    subgraph "Worker Info (opal_common_ucx_winfo_t)"
        WINFO["Worker Info"]
        WORKER["ucp_worker_h<br/>worker"]
        ENDPOINTS["endpoints[]<br/>UCP endpoints"]
        INFLIGHT["inflight_ops[]<br/>Operation tracking"]
    end
    
    subgraph "Thread-Local Storage"
        CTX_REC["_ctx_record_t<br/>Context record"]
        MEM_REC["_mem_record_t<br/>Memory record"]
        TLS_KEY["tls_key<br/>Thread-local key"]
    end
    
    POOL --> UCP_CTX
    POOL --> DFLT_WINFO
    POOL --> IDLE
    POOL --> ACTIVE
    
    IDLE --> WINFO
    ACTIVE --> WINFO
    WINFO --> WORKER
    WINFO --> ENDPOINTS
    WINFO --> INFLIGHT
    
    CTX_REC --> WINFO
    MEM_REC --> WINFO
    TLS_KEY --> CTX_REC
    TLS_KEY --> MEM_REC
```

Sources: [opal/mca/common/ucx/common_ucx_wpool.h:45-59](), [opal/mca/common/ucx/common_ucx_wpool.h:136-146]()

### Memory Management

The UCX components use a sophisticated memory management system that handles memory registration, remote key exchange, and distributed memory access:

```mermaid
graph TB
    subgraph "Memory Management"
        WPMEM["opal_common_ucx_wpmem_t<br/>Memory object"]
        MEMH["ucp_mem_h<br/>UCX memory handle"]
        MEM_ADDRS["mem_addrs[]<br/>Remote memory addresses"]
        RKEYS["rkeys[]<br/>Remote keys"]
    end
    
    subgraph "Operations"
        PUTGET["opal_common_ucx_wpmem_putget()"]
        CMPSWP["opal_common_ucx_wpmem_cmpswp()"]
        FETCH["opal_common_ucx_wpmem_fetch()"]
        FLUSH["opal_common_ucx_wpmem_flush_ep_nb()"]
    end
    
    WPMEM --> MEMH
    WPMEM --> MEM_ADDRS
    WPMEM --> RKEYS
    
    PUTGET --> WPMEM
    CMPSWP --> WPMEM
    FETCH --> WPMEM
    FLUSH --> WPMEM
```

Sources: [opal/mca/common/ucx/common_ucx_wpool.h:112-128](), [opal/mca/common/ucx/common_ucx_wpool.h:369-419]()

## Configuration and Initialization

### UCX Detection and Configuration

UCX support is detected during the configuration phase through the `OMPI_CHECK_UCX` macro, which verifies UCX library availability and feature support:

| Configuration Check | Purpose |
|-------------------|---------|
| `ucp_cleanup` | Basic UCX library presence |
| UCX version | Ensures UCX >= 1.9.x |
| `ucp_tag_send_nbr` | Non-blocking tag operations |
| `UCP_ATOMIC_*` | Atomic operation support |
| `UCP_WORKER_ADDRESS_FLAGS` | Advanced addressing |

Sources: [config/ompi_check_ucx.m4:23-141]()

### Component Priority and Selection

The UCX components use dynamic priority setting based on detected UCX capabilities:

```mermaid
graph LR
    subgraph "Priority Determination"
        DETECT["UCX Detection"]
        TRANSPORT["Transport Support"]
        DEVICE["Device Support"]
        PRIORITY["Final Priority"]
    end
    
    DETECT --> TRANSPORT
    TRANSPORT --> DEVICE
    DEVICE --> PRIORITY
    
    subgraph "Support Levels"
        NONE["SUPPORT_NONE<br/>Priority: 0"]
        TRANS["SUPPORT_TRANSPORT<br/>Priority: 9"]
        DEV["SUPPORT_DEVICE<br/>Priority: 51/60"]
    end
    
    PRIORITY --> NONE
    PRIORITY --> TRANS
    PRIORITY --> DEV
```

Sources: [ompi/mca/pml/ucx/pml_ucx_component.c:51-98](), [ompi/mca/osc/ucx/osc_ucx_component.c:293-337]()

### Initialization Sequence

```mermaid
graph TB
    subgraph "Component Initialization"
        OPEN["component_open()"]
        REGISTER["component_register()"]
        INIT["component_init()"]
        SELECT["component_select()"]
    end
    
    subgraph "UCX Setup"
        CONFIG["ucp_config_read()"]
        CTX_INIT["ucp_init()"]
        WORKER_CREATE["ucp_worker_create()"]
        ADDR_EXCHANGE["Address Exchange"]
    end
    
    OPEN --> REGISTER
    REGISTER --> INIT
    INIT --> SELECT
    
    SELECT --> CONFIG
    CONFIG --> CTX_INIT
    CTX_INIT --> WORKER_CREATE
    WORKER_CREATE --> ADDR_EXCHANGE
```

Sources: [ompi/mca/pml/ucx/pml_ucx.c:198-274](), [ompi/mca/osc/ucx/osc_ucx_component.c:512-700]()

## Key Data Structures and Operations

### UCX-Specific Request Handling

The UCX components implement custom request management to bridge MPI request semantics with UCX's completion model:

| Structure | Purpose |
|-----------|---------|
| `ompi_request_t` | Base MPI request with UCX integration |
| `mca_pml_ucx_persistent_request_t` | Persistent send/receive requests |
| `ompi_osc_ucx_accumulate_request_t` | Non-blocking accumulate operations |
| `mca_pml_ucx_convertor_t` | Datatype conversion context |

Sources: [ompi/mca/pml/ucx/pml_ucx_request.h:100-116](), [ompi/mca/osc/ucx/osc_ucx_request.h:1-91]()

### Threading and Progress

The UCX components support both single-threaded and multi-threaded execution models through the worker pool architecture:

```mermaid
graph TB
    subgraph "Threading Model"
        SINGLE["Single-threaded<br/>Shared worker"]
        MULTI["Multi-threaded<br/>Per-thread workers"]
    end
    
    subgraph "Progress Mechanism"
        CALLBACK["progress_callback()"]
        UCP_PROGRESS["ucp_worker_progress()"]
        OPAL_PROGRESS["opal_progress()"]
    end
    
    SINGLE --> CALLBACK
    MULTI --> CALLBACK
    CALLBACK --> UCP_PROGRESS
    CALLBACK --> OPAL_PROGRESS
```

Sources: [opal/mca/common/ucx/common_ucx_wpool.c:248-283](), [ompi/mca/osc/ucx/osc_ucx_component.c:239-244]()

---


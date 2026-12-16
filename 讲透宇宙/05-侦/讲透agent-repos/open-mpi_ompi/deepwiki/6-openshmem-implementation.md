<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 6 OpenSHMEM Implementation · fetched 2026-11-19 -->

# OpenSHMEM Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/vprotocol/example/vprotocol_example_recv.c](ompi/mca/vprotocol/example/vprotocol_example_recv.c)
- [oshmem/mca/atomic/atomic.h](oshmem/mca/atomic/atomic.h)
- [oshmem/mca/atomic/base/atomic_base_available.c](oshmem/mca/atomic/base/atomic_base_available.c)
- [oshmem/mca/atomic/base/atomic_base_frame.c](oshmem/mca/atomic/base/atomic_base_frame.c)
- [oshmem/mca/atomic/base/atomic_base_select.c](oshmem/mca/atomic/base/atomic_base_select.c)
- [oshmem/mca/atomic/base/base.h](oshmem/mca/atomic/base/base.h)
- [oshmem/mca/atomic/basic/atomic_basic.h](oshmem/mca/atomic/basic/atomic_basic.h)
- [oshmem/mca/atomic/basic/atomic_basic_component.c](oshmem/mca/atomic/basic/atomic_basic_component.c)
- [oshmem/mca/atomic/basic/atomic_basic_module.c](oshmem/mca/atomic/basic/atomic_basic_module.c)
- [oshmem/mca/atomic/ucx/atomic_ucx.h](oshmem/mca/atomic/ucx/atomic_ucx.h)
- [oshmem/mca/atomic/ucx/atomic_ucx_component.c](oshmem/mca/atomic/ucx/atomic_ucx_component.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c](oshmem/mca/atomic/ucx/atomic_ucx_cswap.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_module.c](oshmem/mca/atomic/ucx/atomic_ucx_module.c)
- [oshmem/mca/memheap/base/base.h](oshmem/mca/memheap/base/base.h)
- [oshmem/mca/memheap/base/memheap_base_alloc.c](oshmem/mca/memheap/base/memheap_base_alloc.c)
- [oshmem/mca/memheap/base/memheap_base_frame.c](oshmem/mca/memheap/base/memheap_base_frame.c)
- [oshmem/mca/memheap/base/memheap_base_mkey.c](oshmem/mca/memheap/base/memheap_base_mkey.c)
- [oshmem/mca/memheap/base/memheap_base_register.c](oshmem/mca/memheap/base/memheap_base_register.c)
- [oshmem/mca/memheap/base/memheap_base_select.c](oshmem/mca/memheap/base/memheap_base_select.c)
- [oshmem/mca/memheap/base/memheap_base_static.c](oshmem/mca/memheap/base/memheap_base_static.c)
- [oshmem/mca/scoll/base/base.h](oshmem/mca/scoll/base/base.h)
- [oshmem/mca/scoll/base/scoll_base_frame.c](oshmem/mca/scoll/base/scoll_base_frame.c)
- [oshmem/mca/scoll/mpi/scoll_mpi_debug.h](oshmem/mca/scoll/mpi/scoll_mpi_debug.h)
- [oshmem/mca/scoll/ucc/scoll_ucc_debug.h](oshmem/mca/scoll/ucc/scoll_ucc_debug.h)
- [oshmem/mca/spml/base/base.h](oshmem/mca/spml/base/base.h)
- [oshmem/mca/spml/base/spml_base.c](oshmem/mca/spml/base/spml_base.c)
- [oshmem/mca/spml/base/spml_base_frame.c](oshmem/mca/spml/base/spml_base_frame.c)
- [oshmem/mca/spml/base/spml_base_request.h](oshmem/mca/spml/base/spml_base_request.h)
- [oshmem/mca/spml/base/spml_base_select.c](oshmem/mca/spml/base/spml_base_select.c)
- [oshmem/mca/spml/spml.h](oshmem/mca/spml/spml.h)
- [oshmem/mca/spml/ucx/spml_ucx.c](oshmem/mca/spml/ucx/spml_ucx.c)
- [oshmem/mca/spml/ucx/spml_ucx.h](oshmem/mca/spml/ucx/spml_ucx.h)
- [oshmem/mca/spml/ucx/spml_ucx_component.c](oshmem/mca/spml/ucx/spml_ucx_component.c)
- [oshmem/mca/sshmem/base/sshmem_base_open.c](oshmem/mca/sshmem/base/sshmem_base_open.c)
- [oshmem/op/op.c](oshmem/op/op.c)
- [oshmem/op/op.h](oshmem/op/op.h)
- [oshmem/proc/proc_group_cache.c](oshmem/proc/proc_group_cache.c)
- [oshmem/runtime/oshmem_shmem_exchange.c](oshmem/runtime/oshmem_shmem_exchange.c)
- [oshmem/runtime/runtime.h](oshmem/runtime/runtime.h)
- [oshmem/shmem/c/shmem_addr_accessible.c](oshmem/shmem/c/shmem_addr_accessible.c)
- [oshmem/shmem/c/shmem_lock.c](oshmem/shmem/c/shmem_lock.c)
- [oshmem/shmem/c/shmem_ptr.c](oshmem/shmem/c/shmem_ptr.c)
- [oshmem/shmem/c/shmem_test_ivars.c](oshmem/shmem/c/shmem_test_ivars.c)
- [oshmem/shmem/c/shmem_wait_ivars.c](oshmem/shmem/c/shmem_wait_ivars.c)
- [oshmem/shmem/shmem_api_logger.h](oshmem/shmem/shmem_api_logger.h)
- [oshmem/util/oshmem_util.c](oshmem/util/oshmem_util.c)
- [oshmem/util/oshmem_util.h](oshmem/util/oshmem_util.h)

</details>



This document covers the OpenSHMEM implementation within Open MPI, focusing on the Shared Memory Programming Layer (SPML) architecture, memory management, and UCX-based transport integration. OpenSHMEM provides a partitioned global address space (PGAS) programming model with one-sided communication primitives.

For information about the broader MPI implementation, see [MPI Implementation](#4). For network transport details, see [Network Transport Layers](#7).

## Architecture Overview

The OpenSHMEM implementation is built around a modular architecture with the SPML (Shared Memory Programming Layer) as the core abstraction. The implementation primarily uses UCX (Unified Communication X) as the underlying transport mechanism.

```mermaid
graph TB
    subgraph "OpenSHMEM API Layer"
        SHMEM_API["OpenSHMEM API<br/>shmem.h"]
        CTX["Communication Contexts<br/>shmem_ctx_t"]
    end
    
    subgraph "SPML Layer"
        SPML_UCX["SPML UCX Module<br/>mca_spml_ucx_t"]
        SPML_BASE["SPML Base<br/>mca_spml_base_module_t"]
    end
    
    subgraph "Memory Management"
        MEMHEAP["Memory Heap<br/>mca_memheap_map_t"]
        MKEY["Memory Keys<br/>spml_ucx_mkey_t"]
        SYMMETRIC["Symmetric Memory<br/>sshmem_mkey_t"]
    end
    
    subgraph "Atomic Operations"
        ATOMIC_UCX["Atomic UCX<br/>mca_atomic_ucx_module_t"]
    end
    
    subgraph "UCX Transport"
        UCP_CONTEXT["UCP Context<br/>ucp_context_h"]
        UCP_WORKER["UCP Worker<br/>ucp_worker_h"]
        UCP_EP["UCP Endpoints<br/>ucp_ep_h"]
    end
    
    SHMEM_API --> SPML_UCX
    CTX --> SPML_UCX
    SPML_UCX --> SPML_BASE
    SPML_UCX --> MEMHEAP
    SPML_UCX --> MKEY
    SPML_UCX --> UCP_WORKER
    MEMHEAP --> SYMMETRIC
    ATOMIC_UCX --> SPML_UCX
    UCP_WORKER --> UCP_CONTEXT
    UCP_WORKER --> UCP_EP
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:141-170](), [oshmem/mca/spml/spml.h:69-76](), [oshmem/mca/memheap/base/base.h:56-61]()

## SPML Layer Implementation

The SPML (Shared Memory Programming Layer) provides the core abstraction for OpenSHMEM operations. The UCX-based implementation is the primary SPML component.

### Core SPML Structure

The `mca_spml_ucx_t` structure contains the main UCX SPML implementation:

```mermaid
graph TB
    subgraph "mca_spml_ucx_t Structure"
        BASE["mca_spml_base_module_t super"]
        CONTEXT["ucp_context_h ucp_context"]
        WORKERS["unsigned int ucp_workers"]
        ARRAYS["mca_spml_ucx_ctx_array_t active_array<br/>mca_spml_ucx_ctx_array_t idle_array"]
        PROGRESS["Async Progress Support<br/>async_progress, async_tick"]
        MUTEX["Thread Safety<br/>pthread_mutex_t ctx_create_mutex"]
    end
    
    BASE --> CONTEXT
    CONTEXT --> WORKERS
    WORKERS --> ARRAYS
    ARRAYS --> PROGRESS
    PROGRESS --> MUTEX
```

The SPML interface defines operations for communication, memory registration, and context management:

```mermaid
graph LR
    subgraph "SPML Operations"
        PUT["put/put_nb<br/>mca_spml_ucx_put"]
        GET["get/get_nb<br/>mca_spml_ucx_get"]
        FENCE["fence<br/>mca_spml_ucx_fence"]
        QUIET["quiet<br/>mca_spml_ucx_quiet"]
        REG["register/deregister<br/>mca_spml_ucx_register"]
        CTX_OPS["ctx_create/destroy<br/>mca_spml_ucx_ctx_create"]
    end
    
    PUT --> UCX_PUT["ucp_put_nb/ucp_put_nbx"]
    GET --> UCX_GET["ucp_get_nb/ucp_get_nbx"]
    REG --> UCX_MEM["ucp_mem_map/ucp_rkey_pack"]
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:141-170](), [oshmem/mca/spml/ucx/spml_ucx.c:48-113](), [oshmem/mca/spml/spml.h:229-254]()

### Communication Context Management

OpenSHMEM contexts are implemented through `mca_spml_ucx_ctx_t` structures that encapsulate UCX workers and peer connections:

```mermaid
graph TB
    subgraph "Context Structure"
        CTX["mca_spml_ucx_ctx_t"]
        WORKER["ucp_worker_h *ucp_worker"]
        PEERS["ucp_peer_t *ucp_peers"]
        OPTS["long options"]
        SYNC["Synchronization Support<br/>synchronized_quiet<br/>strong_sync"]
    end
    
    subgraph "Peer Management"
        PEER["ucp_peer_t"]
        CONN["ucp_ep_h ucp_conn"]
        MKEYS_CACHE["spml_ucx_cached_mkey_t **mkeys"]
        MKEYS_CNT["size_t mkeys_cnt"]
    end
    
    CTX --> WORKER
    CTX --> PEERS
    CTX --> OPTS
    CTX --> SYNC
    PEERS --> PEER
    PEER --> CONN
    PEER --> MKEYS_CACHE
    PEER --> MKEYS_CNT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:102-115](), [oshmem/mca/spml/ucx/spml_ucx.h:83-88](), [oshmem/mca/spml/ucx/spml_ucx.c:1029-1124]()

## Memory Management

OpenSHMEM requires symmetric memory allocation across all processing elements (PEs). The memory heap subsystem manages this through segmented memory regions.

### Memory Heap Architecture

```mermaid
graph TB
    subgraph "Memory Heap Map"
        MAP["mca_memheap_map_t"]
        SEGMENTS["map_segment_t *mem_segs"]
        COUNT["int n_segments"]
        TRANSPORTS["int num_transports"]
    end
    
    subgraph "Memory Segment"
        SEG["map_segment_t"]
        VA_BASE["void *va_base"]
        VA_END["void *va_end"]
        MKEYS["sshmem_mkey_t *mkeys"]
        MKEYS_CACHE["sshmem_mkey_t **mkeys_cache"]
        TYPE["MAP_SEGMENT_STATIC<br/>MAP_SEGMENT_ALLOC_UCX"]
    end
    
    subgraph "UCX Memory Key"
        UCX_MKEY["spml_ucx_mkey_t"]
        RKEY["ucp_rkey_h rkey"]
        MEM_H["ucp_mem_h mem_h"]
    end
    
    MAP --> SEGMENTS
    MAP --> COUNT
    MAP --> TRANSPORTS
    SEGMENTS --> SEG
    SEG --> VA_BASE
    SEG --> VA_END
    SEG --> MKEYS
    SEG --> MKEYS_CACHE
    SEG --> TYPE
    MKEYS --> UCX_MKEY
    UCX_MKEY --> RKEY
    UCX_MKEY --> MEM_H
```

Sources: [oshmem/mca/memheap/base/base.h:56-61](), [oshmem/mca/spml/ucx/spml_ucx.h:71-75](), [oshmem/mca/memheap/base/memheap_base_mkey.c:63-66]()

### Memory Registration Process

Memory registration involves registering memory regions with UCX and exchanging memory keys between PEs:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant SPML as "SPML UCX"
    participant UCX as "UCX"
    participant MEMHEAP as "Memory Heap"
    
    APP->>SPML: mca_spml_ucx_register()
    SPML->>UCX: ucp_mem_map()
    UCX-->>SPML: mem_h
    SPML->>UCX: ucp_rkey_pack()
    UCX-->>SPML: packed rkey
    SPML->>MEMHEAP: mca_memheap_modex_recv_all()
    MEMHEAP->>MEMHEAP: Exchange keys via allgatherv
    MEMHEAP-->>SPML: Remote keys cached
    SPML-->>APP: sshmem_mkey_t[]
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.c:859-946](), [oshmem/mca/memheap/base/memheap_base_mkey.c:518-696]()

## Communication Operations

### Put/Get Operations

OpenSHMEM put and get operations are implemented using UCX RMA (Remote Memory Access) operations:

```mermaid
graph TB
    subgraph "Put Operation Flow"
        PUT_API["shmem_put()"]
        PUT_SPML["mca_spml_ucx_put()"]
        MKEY_LOOKUP["mca_spml_ucx_ctx_mkey_by_va()"]
        UCX_PUT["ucp_put_nb/ucp_put_nbx"]
        PROGRESS["Remote operation tracking"]
    end
    
    subgraph "Get Operation Flow"
        GET_API["shmem_get()"]
        GET_SPML["mca_spml_ucx_get()"]
        GET_MKEY["mca_spml_ucx_ctx_mkey_by_va()"]
        UCX_GET["ucp_get_nb/ucp_get_nbx"]
        WAIT["opal_common_ucx_wait_request()"]
    end
    
    PUT_API --> PUT_SPML
    PUT_SPML --> MKEY_LOOKUP
    MKEY_LOOKUP --> UCX_PUT
    UCX_PUT --> PROGRESS
    
    GET_API --> GET_SPML
    GET_SPML --> GET_MKEY
    GET_MKEY --> UCX_GET
    UCX_GET --> WAIT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.c:48-113](), [oshmem/mca/spml/spml.h:229-254]()

### Atomic Operations

Atomic operations are implemented through the UCX atomic interface:

```mermaid
graph TB
    subgraph "Atomic Operations"
        ATOMIC_API["shmem_atomic_add()<br/>shmem_atomic_compare_swap()"]
        ATOMIC_UCX["mca_atomic_ucx_add()<br/>mca_atomic_ucx_cswap()"]
        UCX_ATOMIC["ucp_atomic_op_nbx()<br/>ucp_atomic_fetch_nb()"]
    end
    
    subgraph "Atomic Types"
        POST_OP["Post Operations<br/>UCP_ATOMIC_OP_ADD<br/>UCP_ATOMIC_OP_AND"]
        FETCH_OP["Fetch Operations<br/>UCP_ATOMIC_OP_SWAP<br/>UCP_ATOMIC_OP_CSWAP"]
    end
    
    ATOMIC_API --> ATOMIC_UCX
    ATOMIC_UCX --> UCX_ATOMIC
    UCX_ATOMIC --> POST_OP
    UCX_ATOMIC --> FETCH_OP
```

Sources: [oshmem/mca/atomic/ucx/atomic_ucx_module.c:47-90](), [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c:22-76]()

## Key Data Structures

### Memory Key Management

The UCX SPML maintains a hierarchy of memory key structures for efficient remote memory access:

```mermaid
graph TB
    subgraph "Memory Key Hierarchy"
        CACHED["spml_ucx_cached_mkey_t"]
        BASE_SEG["mkey_segment_t super"]
        UCX_KEY["spml_ucx_mkey_t key"]
        
        UCX_MKEY["spml_ucx_mkey_t"]
        RKEY["ucp_rkey_h rkey"]
        MEM_H["ucp_mem_h mem_h"]
        
        RKEY_STORE["mca_spml_ucx_rkey_store_t"]
        RKEY_ARRAY["mca_spml_ucx_rkey_t *array"]
        REFCNT["Reference counting"]
    end
    
    CACHED --> BASE_SEG
    CACHED --> UCX_KEY
    UCX_KEY --> UCX_MKEY
    UCX_MKEY --> RKEY
    UCX_MKEY --> MEM_H
    RKEY --> RKEY_STORE
    RKEY_STORE --> RKEY_ARRAY
    RKEY_STORE --> REFCNT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:77-81](), [oshmem/mca/spml/ucx/spml_ucx.h:71-75](), [oshmem/mca/spml/ucx/spml_ucx.h:96-100]()

### Context Arrays and Progress Management

The UCX SPML manages multiple contexts and provides asynchronous progress:

```mermaid
graph TB
    subgraph "Context Management"
        ACTIVE_ARRAY["mca_spml_ucx_ctx_array_t active_array"]
        IDLE_ARRAY["mca_spml_ucx_ctx_array_t idle_array"]
        CTXS["mca_spml_ucx_ctx_t **ctxs"]
        COUNT["int ctxs_count"]
    end
    
    subgraph "Progress Management"
        ASYNC_PROGRESS["bool async_progress"]
        ASYNC_TICK["int async_tick"]
        EVENT_BASE["opal_event_base_t *async_event_base"]
        TICK_EVENT["opal_event_t *tick_event"]
        AUX_CTX["mca_spml_ucx_ctx_t *aux_ctx"]
    end
    
    ACTIVE_ARRAY --> CTXS
    ACTIVE_ARRAY --> COUNT
    IDLE_ARRAY --> CTXS
    ASYNC_PROGRESS --> ASYNC_TICK
    ASYNC_TICK --> EVENT_BASE
    EVENT_BASE --> TICK_EVENT
    TICK_EVENT --> AUX_CTX
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:121-125](), [oshmem/mca/spml/ucx/spml_ucx.h:154-159](), [oshmem/mca/spml/ucx/spml_ucx_component.c:352-366]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · extra page CH3 Progress and Channels · fetched 2026-11-22 -->

# CH3 Progress and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/mpichconfconst.h](src/include/mpichconfconst.h)
- [src/include/mpir_refcount.h](src/include/mpir_refcount.h)
- [src/include/mpir_refcount_vci.h](src/include/mpir_refcount_vci.h)
- [src/include/mpir_strerror.h](src/include/mpir_strerror.h)
- [src/include/mpir_thread.h](src/include/mpir_thread.h)
- [src/mpi/init/globals.c](src/mpi/init/globals.c)
- [src/mpi/init/mutex.c](src/mpi/init/mutex.c)
- [src/mpi/misc/f2c_impl.c](src/mpi/misc/f2c_impl.c)
- [src/mpid/ch3/channels/nemesis/include/mpid_nem_inline.h](src/mpid/ch3/channels/nemesis/include/mpid_nem_inline.h)
- [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_impl.h](src/mpid/ch3/channels/nemesis/include/mpidi_ch3_impl.h)
- [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_post.h](src/mpid/ch3/channels/nemesis/include/mpidi_ch3_post.h)
- [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_pre.h](src/mpid/ch3/channels/nemesis/include/mpidi_ch3_pre.h)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/Makefile.mk](src/mpid/ch3/channels/nemesis/netmod/tcp/Makefile.mk)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/socksm.c](src/mpid/ch3/channels/nemesis/netmod/tcp/socksm.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_finalize.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_finalize.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_impl.h](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_impl.h)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_init.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_init.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_send.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_send.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_utility.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_utility.c)
- [src/mpid/ch3/channels/nemesis/src/ch3_progress.c](src/mpid/ch3/channels/nemesis/src/ch3_progress.c)
- [src/mpid/ch3/channels/sock/include/mpidi_ch3_impl.h](src/mpid/ch3/channels/sock/include/mpidi_ch3_impl.h)
- [src/mpid/ch3/channels/sock/include/mpidi_ch3_post.h](src/mpid/ch3/channels/sock/include/mpidi_ch3_post.h)
- [src/mpid/ch3/channels/sock/include/mpidi_ch3_pre.h](src/mpid/ch3/channels/sock/include/mpidi_ch3_pre.h)
- [src/mpid/ch3/channels/sock/include/mpidu_sock.h](src/mpid/ch3/channels/sock/include/mpidu_sock.h)
- [src/mpid/ch3/channels/sock/include/mpidu_socki.h](src/mpid/ch3/channels/sock/include/mpidu_socki.h)
- [src/mpid/ch3/channels/sock/src/ch3_finalize.c](src/mpid/ch3/channels/sock/src/ch3_finalize.c)
- [src/mpid/ch3/channels/sock/src/ch3_isend.c](src/mpid/ch3/channels/sock/src/ch3_isend.c)
- [src/mpid/ch3/channels/sock/src/ch3_isendv.c](src/mpid/ch3/channels/sock/src/ch3_isendv.c)
- [src/mpid/ch3/channels/sock/src/ch3_istartmsg.c](src/mpid/ch3/channels/sock/src/ch3_istartmsg.c)
- [src/mpid/ch3/channels/sock/src/ch3_istartmsgv.c](src/mpid/ch3/channels/sock/src/ch3_istartmsgv.c)
- [src/mpid/ch3/channels/sock/src/ch3_progress.c](src/mpid/ch3/channels/sock/src/ch3_progress.c)
- [src/mpid/ch3/channels/sock/src/sock.c](src/mpid/ch3/channels/sock/src/sock.c)
- [src/mpid/ch3/include/mpid_thread.h](src/mpid/ch3/include/mpid_thread.h)
- [src/mpid/ch3/util/sock/ch3u_connect_sock.c](src/mpid/ch3/util/sock/ch3u_connect_sock.c)
- [src/mpid/ch3/util/sock/ch3u_getinterfaces.c](src/mpid/ch3/util/sock/ch3u_getinterfaces.c)
- [src/mpid/ch3/util/sock/ch3u_init_sock.c](src/mpid/ch3/util/sock/ch3u_init_sock.c)
- [src/mpid/ch3/util/sock/ch3usock.h](src/mpid/ch3/util/sock/ch3usock.h)
- [src/mpid/ch4/include/mpid_thread.h](src/mpid/ch4/include/mpid_thread.h)
- [src/mpid/common/thread/mpidu_thread_fallback.h](src/mpid/common/thread/mpidu_thread_fallback.h)

</details>



## Purpose and Scope

This document covers the CH3 device's progress engine and channel implementations in MPICH. The progress engine is responsible for making progress on communication operations (both send and receive), processing incoming packets, and managing the overall communication state. For information about CH4 device progress, see [CH4 Architecture and VCI](#3.1.1). For CH3 RMA operations, see [RMA Operations in CH3](#3.2.1).

The CH3 progress engine supports multiple channel implementations, primarily the Nemesis channel (for shared memory and netmod-based communication) and the Socket channel (for TCP-based communication). Each channel provides its own optimizations and communication strategies while sharing the common progress engine framework.

## Progress Engine Architecture

The CH3 progress engine is built around a central progress function that handles both blocking and non-blocking communication progress. The architecture is designed to be channel-agnostic while allowing channel-specific optimizations.

### Core Progress Function

```mermaid
graph TB
    subgraph "Progress Entry Points"
        TEST["MPIDI_CH3_Progress_test()"]
        WAIT["MPIDI_CH3_Progress_wait()"]
        POKE["MPIDI_CH3_Progress_poke()"]
    end
    
    subgraph "Main Progress Engine"
        PROGRESS["MPIDI_CH3I_Progress()"]
        STATE_CHECK["Progress State Check"]
        COMPLETION["Completion Count Tracking"]
    end
    
    subgraph "Channel Operations"
        RECV_PROGRESS["Receive Progress"]
        SEND_PROGRESS["Send Progress"]
        PACKET_PROCESS["Packet Processing"]
        HOOK_EXEC["Progress Hook Execution"]
    end
    
    subgraph "Threading Support"
        THREAD_CHECK["Thread State Check"]
        BLOCKING_LOGIC["Blocking Logic"]
        WAKEUP["Wakeup Mechanism"]
    end
    
    TEST --> PROGRESS
    WAIT --> PROGRESS
    POKE --> PROGRESS
    
    PROGRESS --> STATE_CHECK
    PROGRESS --> THREAD_CHECK
    STATE_CHECK --> RECV_PROGRESS
    STATE_CHECK --> SEND_PROGRESS
    STATE_CHECK --> PACKET_PROCESS
    STATE_CHECK --> HOOK_EXEC
    
    THREAD_CHECK --> BLOCKING_LOGIC
    BLOCKING_LOGIC --> WAKEUP
    
    RECV_PROGRESS --> COMPLETION
    SEND_PROGRESS --> COMPLETION
    PACKET_PROCESS --> COMPLETION
```

The progress engine maintains a completion count (`MPIDI_CH3I_progress_completion_count`) that tracks when progress has been made, enabling efficient blocking and wakeup mechanisms in threaded environments.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:274-512](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:47-221]()

### Packet Processing System

```mermaid
graph LR
    subgraph "Packet Reception"
        RECV_PKT["Received Packet"]
        PKT_TYPE["Extract Packet Type"]
        PKT_VALIDATE["Validate Packet"]
    end
    
    subgraph "Handler Dispatch"
        PKT_ARRAY["pktArray[pkt->type]"]
        HANDLER_CALL["Handler Function Call"]
        BUFFER_MGMT["Buffer Management"]
    end
    
    subgraph "Processing Result"
        REQ_CREATE["Request Creation"]
        IMMEDIATE_COMPLETE["Immediate Completion"]
        PARTIAL_RECV["Partial Receive"]
    end
    
    RECV_PKT --> PKT_TYPE
    PKT_TYPE --> PKT_VALIDATE
    PKT_VALIDATE --> PKT_ARRAY
    PKT_ARRAY --> HANDLER_CALL
    HANDLER_CALL --> BUFFER_MGMT
    
    BUFFER_MGMT --> REQ_CREATE
    BUFFER_MGMT --> IMMEDIATE_COMPLETE
    BUFFER_MGMT --> PARTIAL_RECV
```

The packet processing system uses a function pointer array (`pktArray`) indexed by packet type to dispatch packets to appropriate handlers. Each handler can either complete the operation immediately or create a request for continued processing.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:565-771](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:814-827]()

## Channel Implementations

### Nemesis Channel

The Nemesis channel is optimized for high-performance communication using shared memory for local processes and network modules (netmods) for remote communication.

#### Nemesis Progress Implementation

```mermaid
graph TB
    subgraph "Nemesis Progress Components"
        SHM_RECV["Shared Memory Receive"]
        SHM_SEND["MPIDI_CH3I_Shm_send_progress()"]
        NETMOD_RECV["Network Module Receive"]
        LMT_PROGRESS["LMT Progress"]
        FBOX_CHECK["Fastbox Check"]
    end
    
    subgraph "Receive Path"
        CELL_CHECK["Cell Reception Check"]
        FBOX_RECV["Fastbox Reception"]
        QUEUE_RECV["Queue Reception"]
        HANDLE_PKT["MPID_nem_handle_pkt()"]
    end
    
    subgraph "Send Path"
        ACTIVE_SEND["Active Send Check"]
        SEND_QUEUE["Send Queue Processing"]
        IOV_SEND["IOV Send Operations"]
        NONCONTIG_SEND["Non-contiguous Send"]
    end
    
    SHM_RECV --> CELL_CHECK
    CELL_CHECK --> FBOX_RECV
    CELL_CHECK --> QUEUE_RECV
    FBOX_RECV --> HANDLE_PKT
    QUEUE_RECV --> HANDLE_PKT
    
    SHM_SEND --> ACTIVE_SEND
    ACTIVE_SEND --> SEND_QUEUE
    SEND_QUEUE --> IOV_SEND
    SEND_QUEUE --> NONCONTIG_SEND
```

The Nemesis channel implements several key optimizations:
- **Fastbox communication**: Direct shared memory slots for small messages between local processes
- **Queue-based communication**: Fallback mechanism using shared memory queues
- **Network module integration**: Seamless integration with various network transports

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:122-269](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:348-433]()

#### Send Queue Management

```mermaid
graph LR
    subgraph "Send Queue Operations"
        SENDQ_HEAD["MPIDI_CH3I_shm_sendq.head"]
        SENDQ_TAIL["MPIDI_CH3I_shm_sendq.tail"]
        ACTIVE_SEND["MPIDI_CH3I_shm_active_send"]
    end
    
    subgraph "Send Processing"
        CHECK_ACTIVE["Check Active Send"]
        IOV_SEND["Process IOV"]
        SEGMENT_SEND["Process Segments"]
        COMPLETION["Request Completion"]
    end
    
    subgraph "Queue Management"
        ENQUEUE["MPIDI_CH3I_Sendq_enqueue()"]
        DEQUEUE["MPIDI_CH3I_Sendq_dequeue()"]
        REF_COUNT["Reference Counting"]
    end
    
    SENDQ_HEAD --> CHECK_ACTIVE
    ACTIVE_SEND --> IOV_SEND
    ACTIVE_SEND --> SEGMENT_SEND
    IOV_SEND --> COMPLETION
    SEGMENT_SEND --> COMPLETION
    
    ENQUEUE --> REF_COUNT
    DEQUEUE --> REF_COUNT
    COMPLETION --> DEQUEUE
```

Sources: [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_impl.h:20-47](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:436-441]()

### Socket Channel

The Socket channel provides TCP-based communication with connection management and event-driven progress.

#### Socket Progress Implementation

```mermaid
graph TB
    subgraph "Socket Progress Components"
        SOCK_WAIT["MPIDI_CH3I_Sock_wait()"]
        EVENT_HANDLE["MPIDI_CH3I_Progress_handle_sock_event()"]
        HOOK_EXEC["MPIR_Progress_hook_exec_all()"]
    end
    
    subgraph "Socket Events"
        READ_EVENT["SOCK_OP_READ"]
        WRITE_EVENT["SOCK_OP_WRITE"]
        ACCEPT_EVENT["SOCK_OP_ACCEPT"]
        CONNECT_EVENT["SOCK_OP_CONNECT"]
        CLOSE_EVENT["SOCK_OP_CLOSE"]
        WAKEUP_EVENT["SOCK_OP_WAKEUP"]
    end
    
    subgraph "Connection Management"
        CONN_ESTABLISH["Connection Establishment"]
        CONN_TERMINATE["Connection Termination"]
        DATA_TRANSFER["Data Transfer"]
    end
    
    SOCK_WAIT --> EVENT_HANDLE
    EVENT_HANDLE --> READ_EVENT
    EVENT_HANDLE --> WRITE_EVENT
    EVENT_HANDLE --> ACCEPT_EVENT
    EVENT_HANDLE --> CONNECT_EVENT
    EVENT_HANDLE --> CLOSE_EVENT
    EVENT_HANDLE --> WAKEUP_EVENT
    
    READ_EVENT --> DATA_TRANSFER
    WRITE_EVENT --> DATA_TRANSFER
    ACCEPT_EVENT --> CONN_ESTABLISH
    CONNECT_EVENT --> CONN_ESTABLISH
    CLOSE_EVENT --> CONN_TERMINATE
```

The Socket channel uses a poll-based event system to handle multiple connections efficiently. Each socket operation generates events that are processed by specific handlers.

Sources: [src/mpid/ch3/channels/sock/src/ch3_progress.c:47-106](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:356-597]()

## Threading and Synchronization

Both channels support multi-threaded operation with careful synchronization to ensure thread safety and efficient progress.

### Threading Model

```mermaid
graph TB
    subgraph "Thread Safety Mechanisms"
        PROGRESS_BLOCKED["MPIDI_CH3I_progress_blocked"]
        COMPLETION_COUNT["MPIDI_CH3I_progress_completion_count"]
        WAKEUP_SIGNAL["MPIDI_CH3I_progress_wakeup_signalled"]
    end
    
    subgraph "Synchronization Primitives"
        MUTEX["MPIR_THREAD_GLOBAL_ALLFUNC_MUTEX"]
        COND_VAR["MPIDI_CH3I_progress_completion_cond"]
        ATOMIC_OPS["MPL_atomic Operations"]
    end
    
    subgraph "Thread Coordination"
        BLOCKING_CHECK["Blocking Progress Check"]
        DELAY_FUNC["MPIDI_CH3I_Progress_delay()"]
        CONTINUE_FUNC["MPIDI_CH3I_Progress_continue()"]
        WAKEUP_FUNC["MPIDI_CH3I_Progress_wakeup()"]
    end
    
    PROGRESS_BLOCKED --> BLOCKING_CHECK
    COMPLETION_COUNT --> ATOMIC_OPS
    WAKEUP_SIGNAL --> WAKEUP_FUNC
    
    MUTEX --> DELAY_FUNC
    COND_VAR --> DELAY_FUNC
    DELAY_FUNC --> CONTINUE_FUNC
    
    BLOCKING_CHECK --> DELAY_FUNC
    BLOCKING_CHECK --> WAKEUP_FUNC
```

The threading model ensures that only one thread actively makes progress while others either yield or wait on condition variables. The completion count mechanism provides efficient notification of progress events.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:47-58](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:517-551](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:25-36]()

### Thread Granularity Support

| Thread Model | Mutex Usage | Performance Characteristics |
|--------------|-------------|----------------------------|
| `MPICH_THREAD_GRANULARITY__GLOBAL` | Single global mutex | Simple, coarse-grained locking |
| `MPICH_THREAD_GRANULARITY__VCI` | Multiple fine-grained mutexes | Better concurrency, complex coordination |
| `MPICH_THREAD_GRANULARITY__SINGLE` | No locking | Best performance, no thread safety |

Sources: [src/mpid/common/thread/mpidu_thread_fallback.h:220-241](), [src/include/mpir_thread.h:81-90]()

## Connection Management

The CH3 progress engine includes sophisticated connection management for handling VC (Virtual Connection) lifecycles.

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> UNCONNECTED
    UNCONNECTED --> CONNECTING: Connection Request
    CONNECTING --> CONNECTED: Handshake Complete
    CONNECTED --> CLOSING: Termination Request
    CONNECTING --> FAILED: Connection Error
    CONNECTED --> FAILED: Communication Error
    CLOSING --> CLOSED: Cleanup Complete
    FAILED --> CLOSED: Error Handling
    CLOSED --> [*]
```

### Connection Termination Process

```mermaid
graph LR
    subgraph "Termination Initiation"
        TERM_REQ["MPIDI_CH3_Connection_terminate()"]
        VC_STATE["Check VC State"]
        LOCAL_CHECK["Local Connection Check"]
    end
    
    subgraph "Cleanup Operations"
        SENDQ_COMPLETE["Complete Send Queue"]
        SHM_CLEANUP["shm_connection_terminated()"]
        NETMOD_CLEANUP["Netmod Cleanup"]
        HANDLE_CLEANUP["Handle Cleanup"]
    end
    
    subgraph "Queue Management"
        TERM_QUEUE["vc_term_queue"]
        QUEUE_CHECK["check_terminating_vcs()"]
        REQ_COMPLETE["Request Completion"]
    end
    
    TERM_REQ --> VC_STATE
    VC_STATE --> LOCAL_CHECK
    LOCAL_CHECK --> SENDQ_COMPLETE
    SENDQ_COMPLETE --> SHM_CLEANUP
    SHM_CLEANUP --> NETMOD_CLEANUP
    
    NETMOD_CLEANUP --> TERM_QUEUE
    TERM_QUEUE --> QUEUE_CHECK
    QUEUE_CHECK --> REQ_COMPLETE
```

The connection termination process ensures proper cleanup of resources while handling both normal termination and error conditions. The system uses a termination queue to track VCs that are being closed.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:893-963](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:99-119](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:225-242]()

---


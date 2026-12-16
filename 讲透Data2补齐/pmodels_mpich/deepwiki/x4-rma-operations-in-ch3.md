<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · extra page RMA Operations in CH3 · fetched 2026-11-22 -->

# RMA Operations in CH3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c](src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c)
- [src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c](src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c)
- [src/mpid/ch3/include/mpid_rma_issue.h](src/mpid/ch3/include/mpid_rma_issue.h)
- [src/mpid/ch3/include/mpid_rma_oplist.h](src/mpid/ch3/include/mpid_rma_oplist.h)
- [src/mpid/ch3/include/mpid_rma_shm.h](src/mpid/ch3/include/mpid_rma_shm.h)
- [src/mpid/ch3/include/mpid_rma_types.h](src/mpid/ch3/include/mpid_rma_types.h)
- [src/mpid/ch3/include/mpidimpl.h](src/mpid/ch3/include/mpidimpl.h)
- [src/mpid/ch3/include/mpidpkt.h](src/mpid/ch3/include/mpidpkt.h)
- [src/mpid/ch3/include/mpidpre.h](src/mpid/ch3/include/mpidpre.h)
- [src/mpid/ch3/include/mpidrma.h](src/mpid/ch3/include/mpidrma.h)
- [src/mpid/ch3/src/ch3u_handle_recv_pkt.c](src/mpid/ch3/src/ch3u_handle_recv_pkt.c)
- [src/mpid/ch3/src/ch3u_handle_recv_req.c](src/mpid/ch3/src/ch3u_handle_recv_req.c)
- [src/mpid/ch3/src/ch3u_handle_send_req.c](src/mpid/ch3/src/ch3u_handle_send_req.c)
- [src/mpid/ch3/src/ch3u_request.c](src/mpid/ch3/src/ch3u_request.c)
- [src/mpid/ch3/src/ch3u_rma_ops.c](src/mpid/ch3/src/ch3u_rma_ops.c)
- [src/mpid/ch3/src/ch3u_rma_pkthandler.c](src/mpid/ch3/src/ch3u_rma_pkthandler.c)
- [src/mpid/ch3/src/ch3u_rma_progress.c](src/mpid/ch3/src/ch3u_rma_progress.c)
- [src/mpid/ch3/src/ch3u_rma_sync.c](src/mpid/ch3/src/ch3u_rma_sync.c)
- [src/mpid/ch3/src/ch3u_win_fns.c](src/mpid/ch3/src/ch3u_win_fns.c)
- [src/mpid/ch3/src/mpid_rma.c](src/mpid/ch3/src/mpid_rma.c)
- [src/mpid/ch3/src/mpidi_rma.c](src/mpid/ch3/src/mpidi_rma.c)

</details>



## Purpose and Scope

This document covers the Remote Memory Access (RMA) implementation in the CH3 device layer of MPICH. CH3 represents the legacy device architecture that provides RMA functionality through a packet-based communication model with explicit synchronization protocols. This includes window management, synchronization operations (fence, active target, passive target), RMA operations (put, get, accumulate variants), and progress management.

For information about the modern RMA implementation, see [CH4 Device (Modern)](#3.1). For general MPI window and RMA concepts at the API level, see [Core MPI Implementation](#2).

## Overview

The CH3 RMA implementation provides a complete MPI-3 RMA interface through a layered architecture that handles window creation, operation queueing, synchronization protocols, and packet-based communication. The implementation supports both shared memory optimizations for intra-node communication and network-based communication for inter-node operations.

```mermaid
graph TB
    subgraph "MPI RMA API Layer"
        API["MPI_Win_create/allocate<br/>MPI_Put/Get/Accumulate<br/>MPI_Win_fence/lock/unlock"]
    end
    
    subgraph "CH3 RMA Core"
        WIN_MGR["Window Management<br/>MPIR_Win objects<br/>MPIDI_Win_basic_info_t"]
        OP_MGR["Operation Management<br/>MPIDI_RMA_Op_t<br/>MPIDI_RMA_Target_t"]
        SYNC_MGR["Synchronization<br/>MPID_Win_fence<br/>MPID_Win_lock/unlock"]
    end
    
    subgraph "Operation Implementation"
        PUT["MPIDI_CH3I_Put<br/>PUT packets"]
        GET["MPIDI_CH3I_Get<br/>GET packets"]
        ACC["MPIDI_CH3I_Accumulate<br/>ACCUMULATE packets"]
        CAS["Compare and Swap<br/>CAS packets"]
        FOP["Fetch and Op<br/>FOP packets"]
    end
    
    subgraph "Communication Layer"
        PKT_HANDLER["Packet Handlers<br/>MPIDI_CH3_PktHandler_*"]
        PROGRESS["Progress Engine<br/>MPIDI_CH3I_RMA_Make_progress"]
        CH3_COMM["CH3 Communication<br/>MPIDI_CH3_iStartMsg"]
    end
    
    subgraph "Optimizations"
        SHM_OPS["Shared Memory<br/>MPIDI_CH3I_Shm_*_op"]
        IMMED["Immediate Operations<br/>MPIDI_RMA_IMMED_BYTES"]
    end
    
    API --> WIN_MGR
    API --> OP_MGR
    API --> SYNC_MGR
    
    OP_MGR --> PUT
    OP_MGR --> GET
    OP_MGR --> ACC
    OP_MGR --> CAS
    OP_MGR --> FOP
    
    PUT --> PKT_HANDLER
    GET --> PKT_HANDLER
    ACC --> PKT_HANDLER
    
    PKT_HANDLER --> PROGRESS
    PROGRESS --> CH3_COMM
    
    OP_MGR --> SHM_OPS
    OP_MGR --> IMMED
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:1-651](), [src/mpid/ch3/src/ch3u_rma_ops.c:36-194](), [src/mpid/ch3/include/mpidrma.h:1-100]()

## Window Management

CH3 maintains window state through `MPIR_Win` objects that contain device-specific extensions for RMA tracking. Each window includes operation pools, target tracking, and synchronization state management.

### Window Creation and Initialization

```mermaid
graph TB
    CREATE["MPID_Win_create"]
    INIT["win_init"]
    GATHER["MPIDI_CH3U_Win_gather_info"]
    
    subgraph "Window State Initialization"
        POOLS["Operation Pools<br/>op_pool_start<br/>target_pool_start"]
        SLOTS["Target Slots<br/>slots[num_slots]<br/>MPIDI_RMA_Slot_t"]
        SYNC_STATE["Sync State<br/>access_state<br/>exposure_state"]
        COUNTERS["Counters<br/>at_completion_counter<br/>outstanding_locks"]
    end
    
    subgraph "Basic Info Table"
        TABLE["basic_info_table[]<br/>MPIDI_Win_basic_info_t"]
        BASE_ADDR["base_addr"]
        WIN_HANDLE["win_handle"]
        DISP_UNIT["disp_unit"]
    end
    
    CREATE --> INIT
    INIT --> POOLS
    INIT --> SLOTS
    INIT --> SYNC_STATE
    INIT --> COUNTERS
    INIT --> GATHER
    GATHER --> TABLE
    TABLE --> BASE_ADDR
    TABLE --> WIN_HANDLE
    TABLE --> DISP_UNIT
```

The window initialization process creates operation pools for managing pending RMA operations and establishes a slot-based target tracking system for efficient access to target-specific state.

**Sources:** [src/mpid/ch3/src/mpid_rma.c:198-340](), [src/mpid/ch3/src/ch3u_win_fns.c:31-69](), [src/mpid/ch3/include/mpidpre.h:314-359]()

### RMA State Management

CH3 tracks RMA access and exposure states through enumerated state machines:

| Access State | Description | Synchronization Model |
|--------------|-------------|----------------------|
| `MPIDI_RMA_NONE` | No active access epoch | - |
| `MPIDI_RMA_FENCE_ISSUED` | Fence started, barrier in progress | Fence |
| `MPIDI_RMA_FENCE_GRANTED` | Fence completed, operations allowed | Fence |
| `MPIDI_RMA_PSCW_ISSUED` | Start called, waiting for targets | Active Target |
| `MPIDI_RMA_PSCW_GRANTED` | Start completed | Active Target |
| `MPIDI_RMA_PER_TARGET` | Per-target lock mode | Passive Target |
| `MPIDI_RMA_LOCK_ALL_GRANTED` | Lock_all completed | Passive Target |

**Sources:** [src/mpid/ch3/include/mpidpre.h:249-266](), [src/mpid/ch3/src/ch3u_rma_sync.c:454-651]()

## Synchronization Models

CH3 implements three MPI RMA synchronization models with distinct protocols and state management.

### Fence Synchronization

The fence implementation provides collective synchronization with two algorithmic variants:

```mermaid
graph TB
    FENCE_START["MPI_Win_fence"]
    
    subgraph "Algorithm Selection"
        SIZE_CHECK{"comm_size >= MPIR_CVAR_CH3_RMA_SCALABLE_FENCE_PROCESS_NUM?"}
        BASIC["Basic Algorithm<br/>Reduce-scatter"]
        SCALABLE["Scalable Algorithm<br/>Flush + Barrier"]
    end
    
    subgraph "Basic Algorithm Flow"
        MARK_TARGETS["Mark RMA targets<br/>rma_target_marks[]"]
        REDUCE_SCATTER["MPIR_Reduce_scatter_block"]
        UPDATE_COUNTER["at_completion_counter"]
        FLUSH_LOCAL["flush_local_all"]
        WAIT_COMPLETION["Wait completion<br/>at_completion_counter == 0"]
    end
    
    subgraph "Scalable Algorithm Flow"
        FLUSH_ALL["flush_all"]
        WAIT_ACKS["Wait outstanding ACKs"]
        BARRIER["MPIR_Barrier"]
    end
    
    FENCE_START --> SIZE_CHECK
    SIZE_CHECK -->|Yes| SCALABLE
    SIZE_CHECK -->|No| BASIC
    
    BASIC --> MARK_TARGETS
    MARK_TARGETS --> REDUCE_SCATTER
    REDUCE_SCATTER --> UPDATE_COUNTER
    UPDATE_COUNTER --> FLUSH_LOCAL
    FLUSH_LOCAL --> WAIT_COMPLETION
    
    SCALABLE --> FLUSH_ALL
    FLUSH_ALL --> WAIT_ACKS
    WAIT_ACKS --> BARRIER
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:454-651](), [src/mpid/ch3/src/ch3u_rma_sync.c:327-412]()

### Active Target Synchronization (PSCW)

Post-Start-Complete-Wait synchronization uses group-based coordination:

```mermaid
sequenceDiagram
    participant Origin as "Origin Process"
    participant Target as "Target Process"
    
    Note over Target: MPI_Win_post
    Target->>Origin: POST notification
    Note over Origin: MPI_Win_start
    Origin->>Origin: Wait for POST notifications
    
    Note over Origin: RMA Operations
    Origin->>Target: PUT/GET/ACCUMULATE
    
    Note over Origin: MPI_Win_complete
    Origin->>Target: Completion notification
    Note over Target: MPI_Win_wait
    Target->>Target: Wait for completion
```

The implementation handles process group validation and manages completion counters across the group.

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:654-1028]()

### Passive Target Synchronization

Lock-based synchronization supports both exclusive and shared locking with request queuing:

```mermaid
graph TB
    subgraph "Lock Request Processing"
        LOCK_REQ["Lock Request<br/>MPIDI_CH3_PKT_LOCK"]
        CHECK_AVAIL{"Lock Available?"}
        GRANT["Grant Lock<br/>MPIDI_CH3_PKT_LOCK_ACK"]
        QUEUE["Queue Request<br/>target_lock_queue_head"]
    end
    
    subgraph "Lock Types"
        EXCLUSIVE["MPI_LOCK_EXCLUSIVE<br/>current_lock_type"]
        SHARED["MPI_LOCK_SHARED<br/>shared_lock_ref_cnt"]
    end
    
    subgraph "Operation Queuing"
        OP_QUEUE["enqueue_lock_origin<br/>MPIDI_RMA_Target_lock_entry_t"]
        DATA_BUFFER["Lock Data Buffer<br/>current_target_lock_data_bytes"]
    end
    
    LOCK_REQ --> CHECK_AVAIL
    CHECK_AVAIL -->|Yes| GRANT
    CHECK_AVAIL -->|No| QUEUE
    QUEUE --> OP_QUEUE
    OP_QUEUE --> DATA_BUFFER
    
    CHECK_AVAIL --> EXCLUSIVE
    CHECK_AVAIL --> SHARED
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:1031-1800](), [src/mpid/ch3/include/mpidrma.h:271-486]()

## RMA Operations

CH3 implements the core RMA operations through a packet-based protocol with optimizations for small data and shared memory communication.

### Operation Dispatch and Optimization

```mermaid
graph TB
    subgraph "Operation Entry Points"
        PUT["MPIDI_CH3I_Put"]
        GET["MPIDI_CH3I_Get"]
        ACC["MPIDI_CH3I_Accumulate"]
        GACC["MPIDI_CH3I_Get_accumulate"]
        CAS["MPIDI_CH3I_Compare_and_swap"]
        FOP["MPIDI_CH3I_Fetch_and_op"]
    end
    
    subgraph "Optimization Checks"
        LOCAL_CHECK{"target_rank == rank<br/>|| SHM same node?"}
        SIZE_CHECK{"data_sz <= MPIDI_RMA_IMMED_BYTES?"}
        CONTIG_CHECK{"Both datatypes<br/>contiguous & predefined?"}
    end
    
    subgraph "Execution Paths"
        SHM_PATH["MPIDI_CH3I_Shm_*_op<br/>Direct memory access"]
        IMMED_PATH["Immediate packet<br/>Data in packet header"]
        STANDARD_PATH["Standard packet<br/>Separate data transfer"]
    end
    
    PUT --> LOCAL_CHECK
    GET --> LOCAL_CHECK
    ACC --> LOCAL_CHECK
    
    LOCAL_CHECK -->|Yes| SHM_PATH
    LOCAL_CHECK -->|No| SIZE_CHECK
    SIZE_CHECK -->|Yes| CONTIG_CHECK
    CONTIG_CHECK -->|Yes| IMMED_PATH
    SIZE_CHECK -->|No| STANDARD_PATH
    CONTIG_CHECK -->|No| STANDARD_PATH
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_ops.c:36-194](), [src/mpid/ch3/src/ch3u_rma_ops.c:196-347](), [src/mpid/ch3/src/ch3u_rma_ops.c:350-500]()

### Packet Types and Structure

CH3 defines specific packet types for each RMA operation:

| Packet Type | Purpose | Key Fields |
|-------------|---------|------------|
| `MPIDI_CH3_PKT_PUT` | Standard put operation | `addr`, `count`, `datatype`, `target_win_handle` |
| `MPIDI_CH3_PKT_PUT_IMMED` | Small put with inline data | Same as PUT + `info.data[MPIDI_RMA_IMMED_BYTES]` |
| `MPIDI_CH3_PKT_GET` | Get operation | `addr`, `count`, `datatype`, response flags |
| `MPIDI_CH3_PKT_ACCUMULATE` | Accumulate operation | Target info + `op` field |
| `MPIDI_CH3_PKT_GET_ACCUM` | Get-accumulate operation | Combined get/accumulate fields |
| `MPIDI_CH3_PKT_CAS_IMMED` | Compare-and-swap | `addr`, `datatype`, compare/swap data |
| `MPIDI_CH3_PKT_FOP_IMMED` | Fetch-and-op | `addr`, `datatype`, `op`, operand data |

**Sources:** [src/mpid/ch3/include/mpidpkt.h:67-142](), [src/mpid/ch3/include/mpidpkt.h:377-500]()

### Operation Queueing and Progress

RMA operations are queued when they cannot be immediately issued due to synchronization constraints:

```mermaid
graph TB
    subgraph "Operation Lifecycle"
        CREATE_OP["MPIDI_CH3I_Win_get_op<br/>Allocate MPIDI_RMA_Op_t"]
        SETUP_PKT["Setup packet fields<br/>target address, datatypes"]
        ENQUEUE["MPIDI_CH3I_Win_enqueue_op<br/>Add to target queue"]
        PROGRESS["MPIDI_CH3I_RMA_Make_progress_target"]
    end
    
    subgraph "Target State Management"
        TARGET["MPIDI_RMA_Target_t"]
        PENDING_USER["pending_user_ops_list_head"]
        PENDING_NET["pending_net_ops_list_head"]
        SYNC_FLAG["sync.sync_flag"]
    end
    
    subgraph "Progress Conditions"
        SYNC_EVENT{"Sync event?<br/>(flush, unlock, etc.)"}
        MOVE_OPS["Move ops from user<br/>to network queue"]
        ISSUE_OPS["Issue operations<br/>to network"]
    end
    
    CREATE_OP --> SETUP_PKT
    SETUP_PKT --> ENQUEUE
    ENQUEUE --> TARGET
    TARGET --> PENDING_USER
    PROGRESS --> SYNC_EVENT
    SYNC_EVENT -->|Yes| MOVE_OPS
    MOVE_OPS --> PENDING_NET
    MOVE_OPS --> ISSUE_OPS
```

**Sources:** [src/mpid/ch3/include/mpid_rma_oplist.h:111-150](), [src/mpid/ch3/src/ch3u_rma_progress.c:47-200]()

## Packet Handling and Communication

The CH3 RMA implementation uses a comprehensive packet handling system to process incoming RMA requests and responses.

### Packet Handler Registration

```mermaid
graph TB
    subgraph "Packet Handler Table"
        HANDLER_TABLE["MPIDI_CH3_PktHandler_Fcn"]
        PUT_HANDLER["MPIDI_CH3_PktHandler_Put"]
        GET_HANDLER["MPIDI_CH3_PktHandler_Get"]
        ACC_HANDLER["MPIDI_CH3_PktHandler_Accumulate"]
        LOCK_HANDLER["MPIDI_CH3_PktHandler_Lock"]
        RESP_HANDLERS["Response Handlers<br/>*_Resp"]
    end
    
    subgraph "Handler Functions"
        VALIDATE["Validate packet<br/>Check window state"]
        PROCESS_DATA["Process data<br/>Local operations"]
        SEND_RESPONSE["Send response<br/>For GET-like ops"]
        UPDATE_STATE["Update completion<br/>counters & state"]
    end
    
    HANDLER_TABLE --> PUT_HANDLER
    HANDLER_TABLE --> GET_HANDLER
    HANDLER_TABLE --> ACC_HANDLER
    HANDLER_TABLE --> LOCK_HANDLER
    HANDLER_TABLE --> RESP_HANDLERS
    
    PUT_HANDLER --> VALIDATE
    GET_HANDLER --> VALIDATE
    ACC_HANDLER --> VALIDATE
    
    VALIDATE --> PROCESS_DATA
    PROCESS_DATA --> SEND_RESPONSE
    SEND_RESPONSE --> UPDATE_STATE
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_pkthandler.c:200-1000](), [src/mpid/ch3/src/ch3u_handle_recv_pkt.c:1-500]()

### Request Completion Handlers

CH3 uses specialized request completion handlers for different types of RMA operations:

| Handler Function | Purpose | Completion Actions |
|------------------|---------|-------------------|
| `MPIDI_CH3_ReqHandler_PutRecvComplete` | PUT operation completion | Mark complete, call `finish_op_on_target` |
| `MPIDI_CH3_ReqHandler_AccumRecvComplete` | ACCUMULATE completion | Perform accumulate, free temp buffer |
| `MPIDI_CH3_ReqHandler_GaccumRecvComplete` | GET_ACCUMULATE completion | Copy data, accumulate, send response |
| `MPIDI_CH3_ReqHandler_FOPRecvComplete` | FETCH_AND_OP completion | Perform operation, send response |

**Sources:** [src/mpid/ch3/src/ch3u_handle_recv_req.c:76-217](), [src/mpid/ch3/src/ch3u_handle_recv_req.c:376-500]()

## Progress Management and Completion

CH3 implements a sophisticated progress system that manages operation completion across multiple targets and synchronization contexts.

### Progress Engine Architecture

```mermaid
graph TB
    subgraph "Global Progress"
        GLOBAL_HOOK["MPIDI_CH3I_RMA_Make_progress_global<br/>Progress hook in MPIR_Progress"]
        WIN_PROGRESS["MPIDI_CH3I_RMA_Make_progress_win"]
        TARGET_PROGRESS["MPIDI_CH3I_RMA_Make_progress_target"]
    end
    
    subgraph "Window Lists"
        ACTIVE_LIST["MPIDI_RMA_Win_active_list_head<br/>Windows with pending ops"]
        INACTIVE_LIST["MPIDI_RMA_Win_inactive_list_head<br/>Idle windows"]
    end
    
    subgraph "Operation Issuing"
        ISSUE_WIN["issue_ops_win"]
        ISSUE_TARGET["issue_ops_target"]
        STATE_CHECK["check_and_switch_target_state"]
    end
    
    subgraph "Completion Tracking"
        LOCAL_COMPLETE["Local completion<br/>Data sent"]
        REMOTE_COMPLETE["Remote completion<br/>Operation finished at target"]
        CLEANUP["MPIDI_CH3I_RMA_Cleanup_*"]
    end
    
    GLOBAL_HOOK --> ACTIVE_LIST
    ACTIVE_LIST --> WIN_PROGRESS
    WIN_PROGRESS --> TARGET_PROGRESS
    TARGET_PROGRESS --> STATE_CHECK
    STATE_CHECK --> ISSUE_TARGET
    ISSUE_TARGET --> LOCAL_COMPLETE
    LOCAL_COMPLETE --> REMOTE_COMPLETE
    REMOTE_COMPLETE --> CLEANUP
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_progress.c:200-400](), [src/mpid/ch3/include/mpid_rma_oplist.h:22-102]()

### Completion Detection

The completion detection system tracks operations at multiple levels:

```mermaid
graph TB
    subgraph "Completion Levels"
        OP_LEVEL["Operation Level<br/>Individual RMA op"]
        TARGET_LEVEL["Target Level<br/>All ops to one target"]
        WIN_LEVEL["Window Level<br/>All ops on window"]
    end
    
    subgraph "Completion Types"
        LOCAL["Local Completion<br/>Data transferred from origin"]
        REMOTE["Remote Completion<br/>Operation applied at target"]
    end
    
    subgraph "Tracking Mechanisms"
        COUNTERS["Completion Counters<br/>at_completion_counter"]
        FLAGS["Sync Flags<br/>sync.sync_flag"]
        ACKS["Outstanding ACKs<br/>outstanding_acks"]
        NET_OPS["Pending Network Ops<br/>pending_net_ops_list_head"]
    end
    
    OP_LEVEL --> LOCAL
    OP_LEVEL --> REMOTE
    TARGET_LEVEL --> COUNTERS
    TARGET_LEVEL --> FLAGS
    WIN_LEVEL --> ACKS
    WIN_LEVEL --> NET_OPS
    
    LOCAL --> COUNTERS
    REMOTE --> ACKS
```

**Sources:** [src/mpid/ch3/include/mpid_rma_oplist.h:22-102](), [src/mpid/ch3/src/ch3u_rma_progress.c:400-600]()

## Shared Memory Optimizations

CH3 provides significant optimizations for RMA operations when both origin and target processes are located on the same node and share memory.

### SHM Operation Path

```mermaid
graph TB
    subgraph "SHM Detection"
        NODE_CHECK["orig_vc->node_id ==<br/>target_vc->node_id"]
        SHM_ALLOCATED["win_ptr->shm_allocated == TRUE"]
        FLAVOR_CHECK["create_flavor !=<br/>MPI_WIN_FLAVOR_SHARED"]
    end
    
    subgraph "SHM Operations"
        SHM_PUT["MPIDI_CH3I_Shm_put_op"]
        SHM_GET["MPIDI_CH3I_Shm_get_op"]
        SHM_ACC["MPIDI_CH3I_Shm_acc_op"]
        SHM_GACC["MPIDI_CH3I_Shm_gacc_op"]
    end
    
    subgraph "Direct Memory Access"
        ADDR_CALC["Calculate target address<br/>shm_base_addrs[target_rank]"]
        MUTEX_LOCK["MPIDI_CH3I_SHM_MUTEX_LOCK"]
        DIRECT_COPY["Direct memory copy<br/>or accumulate operation"]
        MUTEX_UNLOCK["MPIDI_CH3I_SHM_MUTEX_UNLOCK"]
    end
    
    NODE_CHECK --> SHM_ALLOCATED
    SHM_ALLOCATED --> FLAVOR_CHECK
    FLAVOR_CHECK --> SHM_PUT
    FLAVOR_CHECK --> SHM_GET
    FLAVOR_CHECK --> SHM_ACC
    
    SHM_PUT --> ADDR_CALC
    ADDR_CALC --> MUTEX_LOCK
    MUTEX_LOCK --> DIRECT_COPY
    DIRECT_COPY --> MUTEX_UNLOCK
```

The shared memory path bypasses the packet-based communication entirely, performing direct memory operations with appropriate synchronization.

**Sources:** [src/mpid/ch3/src/ch3u_rma_ops.c:77-89](), [src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c:1-200](), [src/mpid/ch3/include/mpid_rma_shm.h:12-150]()

### Memory Synchronization

CH3 implements careful memory barrier placement for shared memory RMA operations to ensure proper ordering:

```mermaid
graph TB
    subgraph "Memory Barrier Placement"
        FENCE_ENTRY["WIN_FENCE entry<br/>MPL_atomic_read_write_barrier()"]
        FENCE_EXIT["WIN_FENCE exit<br/>MPL_atomic_read_write_barrier()"]
        LOCK_ENTRY["WIN_LOCK entry<br/>After lock granted"]
        UNLOCK_EXIT["WIN_UNLOCK exit<br/>Before lock released"]
    end
    
    subgraph "Synchronization Points"
        PROC_SYNC["Process Synchronization<br/>Messages/barriers"]
        MEM_SYNC["Memory Synchronization<br/>Memory barriers"]
        SHM_MUTEX["SHM Mutex<br/>Per-window protection"]
    end
    
    FENCE_ENTRY --> MEM_SYNC
    FENCE_EXIT --> MEM_SYNC
    LOCK_ENTRY --> MEM_SYNC
    UNLOCK_EXIT --> MEM_SYNC
    
    MEM_SYNC --> SHM_MUTEX
    PROC_SYNC --> MEM_SYNC
```

The implementation ensures that local loads/stores are properly ordered with respect to RMA operations and process synchronization events.

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:9-209](), [src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c:180-190]()

---


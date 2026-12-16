<!-- source: DeepWiki mcp.deepwiki.com · repo srsran/srsRAN_Project · page 5 MAC Scheduler · fetched 2026-11-19 -->

# Scheduler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/scheduler/cell_scheduler.cpp](lib/scheduler/cell_scheduler.cpp)
- [lib/scheduler/cell_scheduler.h](lib/scheduler/cell_scheduler.h)
- [lib/scheduler/logging/scheduler_event_logger.cpp](lib/scheduler/logging/scheduler_event_logger.cpp)
- [lib/scheduler/logging/scheduler_event_logger.h](lib/scheduler/logging/scheduler_event_logger.h)
- [lib/scheduler/scheduler_impl.cpp](lib/scheduler/scheduler_impl.cpp)
- [lib/scheduler/scheduler_impl.h](lib/scheduler/scheduler_impl.h)
- [lib/scheduler/ue_scheduling/ue_event_manager.cpp](lib/scheduler/ue_scheduling/ue_event_manager.cpp)
- [lib/scheduler/ue_scheduling/ue_event_manager.h](lib/scheduler/ue_scheduling/ue_event_manager.h)
- [lib/scheduler/ue_scheduling/ue_scheduler.h](lib/scheduler/ue_scheduling/ue_scheduler.h)
- [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp](lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp)
- [lib/scheduler/ue_scheduling/ue_scheduler_impl.h](lib/scheduler/ue_scheduling/ue_scheduler_impl.h)

</details>



The Scheduler System is the core component responsible for radio resource management and UE coordination in the srsRAN 5G NR implementation. It allocates physical radio resources across time and frequency domains (PDCCH, PDSCH, PUSCH, PUCCH), implements scheduling policies (round-robin, QoS-aware), processes real-time feedback (CRC, UCI, BSR, PHR), and orchestrates multi-cell scheduling with support for carrier aggregation and network slicing.

The scheduler operates hierarchically through three main layers: `scheduler_impl` coordinates cell schedulers, `ue_scheduler_impl` manages per-cell-group UE scheduling, and `intra_slice_scheduler` implements resource allocation strategies within network slices.

For cell and UE configuration details, see [Application Configuration](#2.2). For MAC layer integration, see [User Plane Components](#4).

## System Architecture

### Scheduler Hierarchy

The scheduler implements a three-tier hierarchy: `scheduler_impl` coordinates multiple `cell_scheduler` instances, each managing a `ue_scheduler_impl` that performs actual resource allocation through `intra_slice_scheduler` and `ue_cell_grid_allocator`.

**Scheduler System Component Hierarchy**

```mermaid
graph TB
    SCHED_IMPL["scheduler_impl"]
    
    subgraph "Per Cell"
        CELL_SCHED["cell_scheduler"]
        RES_GRID["cell_resource_allocator"]
    end
    
    subgraph "Per Cell Group"
        UE_SCHED["ue_scheduler_impl"]
        UE_EVENT_MGR["ue_event_manager"]
    end
    
    subgraph "Per Cell Event Processing"
        CELL_EVENT_MGR["ue_cell_event_manager"]
        DL_BO_MGR["ue_dl_buffer_occupancy_manager"]
        PDU_POOL["pdu_indication_pool"]
    end
    
    subgraph "Scheduling Components"
        SLICE_SCHED["inter_slice_scheduler"]
        INTRA_SLICE["intra_slice_scheduler"]
        GRID_ALLOC["ue_cell_grid_allocator"]
        FALLBACK["ue_fallback_scheduler"]
    end
    
    subgraph "Resource Allocators"
        PDCCH_ALLOC["pdcch_resource_allocator_impl"]
        PUCCH_ALLOC["pucch_allocator_impl"]
        UCI_ALLOC["uci_allocator_impl"]
        PUCCH_RES_MGR["pucch_resource_manager"]
    end
    
    SCHED_IMPL --> CELL_SCHED
    CELL_SCHED --> RES_GRID
    CELL_SCHED --> UE_SCHED
    UE_SCHED --> UE_EVENT_MGR
    UE_EVENT_MGR --> CELL_EVENT_MGR
    CELL_EVENT_MGR --> DL_BO_MGR
    CELL_EVENT_MGR --> PDU_POOL
    
    UE_SCHED --> SLICE_SCHED
    UE_SCHED --> INTRA_SLICE
    UE_SCHED --> FALLBACK
    INTRA_SLICE --> GRID_ALLOC
    
    CELL_SCHED --> PDCCH_ALLOC
    CELL_SCHED --> PUCCH_ALLOC
    CELL_SCHED --> UCI_ALLOC
    PUCCH_ALLOC --> PUCCH_RES_MGR
```

Sources: [lib/scheduler/scheduler_impl.h:34-96](), [lib/scheduler/cell_scheduler.cpp:44-114](), [lib/scheduler/ue_scheduling/ue_scheduler_impl.h:41-88]()

### Scheduler Entry Point

The `scheduler_impl` class in [lib/scheduler/scheduler_impl.cpp:30-254]() serves as the main scheduler interface. It manages cell configurations via `sched_config_manager` and dispatches events to the appropriate cell scheduler.

| Method | Purpose |
|--------|---------|
| `handle_cell_configuration_request()` | Creates `cell_scheduler` and `ue_scheduler_impl` instances |
| `handle_ue_creation_request()` | Forwards UE configuration events |
| `handle_ul_bsr_indication()` | Routes BSR to cell feedback handler |
| `handle_crc_indication()` | Routes CRC to cell feedback handler |
| `handle_uci_indication()` | Routes UCI to cell feedback handler |
| `slot_indication()` | Triggers slot processing for specific cell |

The scheduler maintains separate `ue_scheduler` instances per cell group to support carrier aggregation, where UEs can be scheduled across multiple cells simultaneously with coordinated HARQ timing.

Sources: [lib/scheduler/scheduler_impl.cpp:30-254](), [lib/scheduler/scheduler_impl.h:34-96]()

### Per-Slot Processing Pipeline

Each slot undergoes a fixed processing sequence coordinated by `cell_scheduler::run_slot()` in [lib/scheduler/cell_scheduler.cpp:87-142]():

**Slot Processing Sequence**

```mermaid
graph TB
    SLOT_IND["slot_indication(sl_tx)"]
    
    SLOT_IND --> SSB["ssb_scheduler"]
    SSB --> CSI_RS["csi_rs_scheduler"]
    CSI_RS --> SI["si_scheduler"]
    SI --> PRACH["prach_scheduler"]
    PRACH --> RA["ra_scheduler"]
    RA --> PAGING["paging_scheduler"]
    PAGING --> UE_SCHED["ue_scheduler_impl::run_slot()"]
    
    subgraph "UE Scheduler Processing"
        UE_SCHED --> EVENTS["Process UE Events"]
        EVENTS --> UCI_SCHED["UCI Scheduler (SR/CSI)"]
        UCI_SCHED --> SRS_SCHED["SRS Scheduler"]
        SRS_SCHED --> FALLBACK_SCHED["Fallback Scheduler (SRB0)"]
        FALLBACK_SCHED --> SLICE_UPDATE["Slice Priority Update"]
        SLICE_UPDATE --> STRATEGY["run_sched_strategy()"]
        
        subgraph "Scheduling Strategy"
            STRATEGY --> DL_SLICES["DL Slice Candidates"]
            DL_SLICES --> DL_POLICY["Apply DL Policy"]
            DL_POLICY --> UL_SLICES["UL Slice Candidates"]
            UL_SLICES --> UL_POLICY["Apply UL Policy"]
        end
        
        UL_POLICY --> POST["Post-process Results"]
        POST --> PUCCH_CTR["Update PUCCH Counters"]
    end
```

Sources: [lib/scheduler/cell_scheduler.cpp:87-142](), [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp:175-227]()

## Resource Allocation and Grant Selection

### UE Cell Grid Allocator

The `ue_cell_grid_allocator` class in [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:32-1080]() performs time-frequency resource allocation for PDSCH and PUSCH grants. It operates in a two-stage process: allocate control channel resources (PDCCH, PUCCH), then allocate data channel resources while selecting appropriate MCS and TBS.

**DL Grant Allocation Flow**

```mermaid
graph TB
    REQ["allocate_dl_grant(request)"]
    
    REQ --> CTX["get_newtx_dl_sched_context()"]
    CTX --> SETUP["setup_dl_grant_builder()"]
    
    subgraph "setup_dl_grant_builder"
        PDCCH["alloc_dl_pdcch()"]
        PDCCH --> UCI["alloc_uci()"]
        UCI --> HARQ["Allocate DL HARQ"]
        HARQ --> PDU["Create PDSCH PDU"]
    end
    
    SETUP --> BUILDER["dl_newtx_grant_builder"]
    
    subgraph "Grant Builder Usage"
        BUILDER --> VRB["recommended_vrbs()"]
        VRB --> CRB["Convert VRB to CRB"]
        CRB --> SET["set_pdsch_params()"]
        
        subgraph "set_pdsch_params"
            MCS["calculate_dl_mcs_tbs()"]
            MCS --> DCI["build_dci_f1_0/f1_1()"]
            DCI --> PDSCH_PDU["build_pdsch_f1_0/f1_1()"]
            PDSCH_PDU --> GRID["Mark Resource Grid"]
            GRID --> SAVE["h_dl.save_grant_params()"]
        end
    end
```

Sources: [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:136-225](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:227-401]()

### Grant Parameter Selection

The `grant_params_selector` module determines optimal MCS and resource block counts based on channel quality, buffer size, and available resources. Key functions include:

- `calculate_dl_mcs_tbs()`: Computes MCS/TBS for DL considering CSI-RS overhead, DC offset, and code rate limits
- `compute_dl_mcs_tbs()`: Core MCS/TBS derivation from PDSCH configuration
- `compute_ul_mcs_tbs()`: Similar computation for PUSCH with UCI overhead consideration

**MCS and TBS Calculation Process**

```mermaid
graph LR
    INPUT["Inputs:<br/>recommended_mcs<br/>nof_prbs<br/>nof_layers<br/>contains_dc"]
    
    INPUT --> DMRS["Compute DMRS overhead"]
    DMRS --> OH["Apply nof_oh_prb"]
    OH --> RE["Calculate available REs"]
    RE --> TBS["Derive TBS from table"]
    TBS --> RATE["Check code rate <= 0.95"]
    RATE --> RESULT["sch_mcs_tbs{mcs, tbs}"]
    
    RATE -->|"rate > 0.95"| ADJUST["Reduce MCS"]
    ADJUST --> RE
```

For downlink, the function `calculate_dl_mcs_tbs()` in [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:49-88]() adjusts MCS downward when CSI-RS is present to account for reduced RE availability. The max MCS is capped at 26 for QAM64 and 24 for QAM256 when CSI-RS overlaps with PDSCH.

For uplink, similar logic applies in `compute_ul_mcs_tbs()` with additional consideration for UCI bits multiplexed on PUSCH and SRS overhead.

Sources: [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:49-88](), [lib/scheduler/ue_scheduling/grant_params_selector.cpp]()

### Two-Stage Grant Builder Pattern

The allocator uses a builder pattern to separate resource selection from grant finalization:

1. **Stage 1 - Control Resources**: `allocate_dl_grant()` allocates PDCCH, UCI, and HARQ process
2. **Stage 2 - Data Resources**: `dl_newtx_grant_builder::set_pdsch_params()` selects VRBs and finalizes grant

This separation allows the calling code (e.g., `intra_slice_scheduler`) to query available resources and make allocation decisions before committing to specific PRBs.

**Grant Builder Classes**

| Class | Purpose | Methods |
|-------|---------|---------|
| `dl_newtx_grant_builder` | DL newTx grant configuration | `recommended_vrbs()`, `set_pdsch_params()` |
| `ul_newtx_grant_builder` | UL newTx grant configuration | `recommended_vrbs()`, `set_pusch_params()` |
| `dl_grant_info` | Internal DL grant state | Holds PDCCH, PDSCH PDU, HARQ handle |
| `ul_grant_info` | Internal UL grant state | Holds PDCCH, PUSCH PDU, HARQ handle |

Sources: [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h:56-154](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:136-225]()

### HARQ Retransmission Handling

For retransmissions, the allocator in [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:404-439]() reuses MCS and TBS from the original transmission stored in the HARQ process. The function `allocate_dl_grant(ue_retx_dl_grant_request)` allocates PDCCH/UCI resources and selects available VRBs that avoid already-used resources tracked in `used_dl_vrbs`.

Sources: [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:404-439](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:466-494]()

## UE Event and Feedback Management

### Event Manager Architecture

The `ue_event_manager` in [lib/scheduler/ue_scheduling/ue_event_manager.h:55-200]() coordinates asynchronous event processing across multiple cells using lock-free queues and memory pools.

**Event Management System**

```mermaid
graph TB
    UE_EVENT_MGR["ue_event_manager"]
    
    subgraph "Per-Cell Event Processing"
        CELL_EVT_MGR["ue_cell_event_manager"]
        DL_BO_MGR["ue_dl_buffer_occupancy_manager"]
        PDU_POOL["pdu_indication_pool"]
    end
    
    subgraph "Event Types"
        UE_LIFECYCLE["UE Creation/Reconfig/Deletion"]
        FEEDBACK["BSR/CRC/UCI/PHR/SRS"]
        DL_BO["DL Buffer Occupancy"]
    end
    
    subgraph "Storage"
        EVENT_QUEUE["concurrent_queue<event_t>"]
        BO_TABLE["atomic<int> ue_dl_bo_table[]"]
        UE_DB["ue_repository"]
    end
    
    UE_EVENT_MGR --> CELL_EVT_MGR
    CELL_EVT_MGR --> DL_BO_MGR
    CELL_EVT_MGR --> PDU_POOL
    
    UE_LIFECYCLE --> EVENT_QUEUE
    FEEDBACK --> PDU_POOL
    FEEDBACK --> EVENT_QUEUE
    DL_BO --> BO_TABLE
    BO_TABLE --> EVENT_QUEUE
    
    EVENT_QUEUE --> UE_DB
```

Sources: [lib/scheduler/ue_scheduling/ue_event_manager.h:55-200](), [lib/scheduler/ue_scheduling/ue_event_manager.cpp:36-131]()

### DL Buffer Occupancy Management

The `ue_dl_buffer_occupancy_manager` subclass in [lib/scheduler/ue_scheduling/ue_event_manager.cpp:36-131]() implements a deduplication mechanism for RLC DL buffer status indications. Multiple buffer updates for the same bearer within a slot are collapsed into a single event, with the latest value preserved atomically.

**Buffer Occupancy Deduplication**

```mermaid
sequenceDiagram
    participant RLC as "RLC Layer"
    participant BO_MGR as "ue_dl_buffer_occupancy_manager"
    participant TABLE as "ue_dl_bo_table[bearer_key]"
    participant QUEUE as "pending_evs queue"
    participant SCHED as "Slot Processing"
    
    RLC->>BO_MGR: handle_dl_buffer_state_indication(bs=100)
    BO_MGR->>TABLE: atomic_exchange(100)
    TABLE-->>BO_MGR: prev_value=-1 (first update)
    BO_MGR->>QUEUE: try_push(bearer_key)
    
    RLC->>BO_MGR: handle_dl_buffer_state_indication(bs=200)
    BO_MGR->>TABLE: atomic_exchange(200)
    TABLE-->>BO_MGR: prev_value=100 (not first)
    Note over BO_MGR,QUEUE: Skip queue push
    
    Note over SCHED: slot_indication()
    SCHED->>QUEUE: try_pop(bearer_key)
    QUEUE-->>SCHED: bearer_key
    SCHED->>TABLE: atomic_exchange(-1)
    TABLE-->>SCHED: bs=200 (latest value)
    SCHED->>BO_MGR: Forward to UE
```

The bearer key is computed as `lcid * MAX_NOF_DU_UES + ue_index`, allowing O(1) lookup in the fixed-size array `ue_dl_bo_table`.

Sources: [lib/scheduler/ue_scheduling/ue_event_manager.cpp:36-131]()

### Feedback Processing

Feedback indications (CRC, UCI, PHR, SRS) are processed through the `pdu_indication_pool` which manages bounded object pools for each PDU type. The pool sizes are dimensioned based on expected per-slot PDU counts:

| Pool Type | Size | Source |
|-----------|------|--------|
| UCI | `MAX_PUCCH_PDUS_PER_SLOT * 4` | [lib/scheduler/ue_scheduling/ue_event_manager.cpp:137]() |
| CRC | `MAX_PUSCH_PDUS_PER_SLOT * 4` | [lib/scheduler/ue_scheduling/ue_event_manager.cpp:139]() |
| PHR | `MAX_PUSCH_PDUS_PER_SLOT * 4` | [lib/scheduler/ue_scheduling/ue_event_manager.cpp:138]() |
| SRS | `MAX_SRS_PDUS_PER_SLOT * 4` | [lib/scheduler/ue_scheduling/ue_event_manager.cpp:140]() |

When a feedback handler is called, it allocates a PDU from the pool, populates it, and enqueues an event lambda that will process the PDU during the next slot indication. This decouples the reception thread from the scheduler thread.

**CRC Indication Processing Example**

The `handle_crc_indication()` method in [lib/scheduler/ue_scheduling/ue_event_manager.cpp:489-548]() demonstrates the pattern:

1. Allocate CRC PDU from pool: `ind_pdu_pool->create_pdu(crc_ind.crcs[i])`
2. Create event lambda capturing the PDU
3. Push event to queue: `push_event(pcell_index, event_t{"CRC", ...})`
4. During slot indication, process event: update HARQ state, trigger link adaptation

Sources: [lib/scheduler/ue_scheduling/ue_event_manager.cpp:133-199](), [lib/scheduler/ue_scheduling/ue_event_manager.cpp:489-548]()

### Event Processing Results

Event handlers return an `event_result` enum indicating processing status:

- `processed`: Event handled successfully
- `invalid_ue`: UE not found in repository
- `invalid_ue_cc`: UE exists but cell configuration not found

The `ue_cell_event_manager::run_slot()` method in [lib/scheduler/ue_scheduling/ue_event_manager.cpp:246-268]() processes all queued events and logs warnings for invalid UE conditions.

Sources: [lib/scheduler/ue_scheduling/ue_event_manager.cpp:246-268](), [lib/scheduler/ue_scheduling/ue_event_manager.h:120-146]()

## PUCCH and UCI Scheduling

### PUCCH Allocator

The `pucch_allocator_impl` class in [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:150-506]() manages PUCCH resource allocation for HARQ-ACK, SR, and CSI. It coordinates with the `pucch_resource_manager` to track resource usage and prevent collisions.

**PUCCH Allocation Components**

```mermaid
graph TB
    PUCCH_ALLOC["pucch_allocator_impl"]
    
    subgraph "Resource Management"
        RES_MGR["pucch_resource_manager"]
        COLLISION_MGR["pucch_collision_manager"]
        UE_RESERVATION["ue_reservation_guard"]
    end
    
    subgraph "Grant Tracking"
        SLOTS_CTX["slots_ctx[slot]"]
        UE_GRANTS["ue_grants list"]
        PUCCH_GRANT_LIST["pucch_grant_list"]
    end
    
    subgraph "PUCCH Grant Types"
        HARQ_GRANT["harq_resource (Format 1/2)"]
        SR_GRANT["sr_resource (Format 0/1)"]
        CSI_GRANT["csi_resource (Format 2)"]
    end
    
    PUCCH_ALLOC --> RES_MGR
    RES_MGR --> COLLISION_MGR
    RES_MGR --> UE_RESERVATION
    
    PUCCH_ALLOC --> SLOTS_CTX
    SLOTS_CTX --> UE_GRANTS
    UE_GRANTS --> PUCCH_GRANT_LIST
    
    PUCCH_GRANT_LIST --> HARQ_GRANT
    PUCCH_GRANT_LIST --> SR_GRANT
    PUCCH_GRANT_LIST --> CSI_GRANT
```

Sources: [lib/scheduler/pucch_scheduling/pucch_allocator_impl.h:35-327](), [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:150-159]()

### PUCCH Resource Allocation Methods

The allocator provides separate methods for different PUCCH grant types:

| Method | Purpose | Format |
|--------|---------|--------|
| `alloc_common_harq_ack()` | HARQ-ACK with common resources (Msg4, Msg3 retx) | Format 1 |
| `alloc_common_and_ded_harq_ack()` | Fallback mode with both common and dedicated | Format 1 |
| `alloc_ded_harq_ack()` | HARQ-ACK with dedicated resources | Format 1/2 |
| `alloc_sr_opportunity()` | Scheduling Request | Format 0/1 |
| `alloc_csi_opportunity()` | CSI reporting | Format 2 |

**PUCCH HARQ-ACK Allocation Flow**

```mermaid
sequenceDiagram
    participant SCHED as "Scheduler"
    participant ALLOC as "pucch_allocator_impl"
    participant RES_MGR as "pucch_resource_manager"
    participant COLLISION as "pucch_collision_manager"
    participant SLOT_CTX as "slots_ctx[]"
    
    SCHED->>ALLOC: alloc_ded_harq_ack(ue, k1)
    
    ALLOC->>SLOT_CTX: find_ue_grants(rnti)
    
    alt "Existing PUCCH grants"
        ALLOC->>ALLOC: multiplex_and_allocate_pucch()
        Note over ALLOC: Update UCI bits<br/>Change resource if needed
    else "No existing grants"
        ALLOC->>ALLOC: allocate_harq_grant()
    end
    
    ALLOC->>RES_MGR: reserve_harq_set_0/1_resource()
    RES_MGR->>COLLISION: alloc_ded_resource()
    COLLISION-->>RES_MGR: collision_status
    
    alt "Collision detected"
        RES_MGR->>RES_MGR: Try next resource
    end
    
    RES_MGR-->>ALLOC: pucch_resource
    ALLOC->>SLOT_CTX: Update ue_grants_list
    ALLOC-->>SCHED: pucch_res_indicator
```

Sources: [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:288-339](), [lib/scheduler/pucch_scheduling/pucch_resource_manager.cpp:130-276]()

### UCI Multiplexing

The `multiplex_and_allocate_pucch()` method in [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:846-1048]() handles multiplexing of SR, HARQ-ACK, and CSI on a single PUCCH resource. When UCI bits increase beyond the current resource capacity, it selects a new resource from PUCCH resource set 1 (Format 2) capable of carrying more bits.

**UCI Multiplexing Logic**

```mermaid
graph TB
    START["multiplex_and_allocate_pucch(new_uci_bits)"]
    
    START --> CHECK["Check current resource capacity"]
    
    CHECK -->|"Fits in current"| UPDATE["Update UCI bits<br/>Reuse resource"]
    CHECK -->|"Exceeds capacity"| SELECT["Select new resource<br/>from set 1 (F2)"]
    
    SELECT --> RELEASE["Release old PUCCH resource"]
    RELEASE --> RESERVE["Reserve new PUCCH resource"]
    RESERVE --> ALLOC["Allocate new PUCCH grant"]
    
    UPDATE --> DONE["Return pucch_res_indicator"]
    ALLOC --> DONE
```

The allocator tracks PUCCH grants per slot in the `slot_context::ue_grants_list` structure. Each `ue_grants` entry contains a `pucch_grant_list` with up to three optional grants: `harq_resource`, `sr_resource`, and `csi_resource`.

Sources: [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:846-1048](), [lib/scheduler/pucch_scheduling/pucch_allocator_impl.h:149-176]()

### PUCCH Resource Manager

The `pucch_resource_manager` in [lib/scheduler/pucch_scheduling/pucch_resource_manager.cpp:58-88]() maintains per-slot tracking of which RNTIs are using which PUCCH resources. It implements a ring buffer `slots_ctx[]` where each entry contains a vector `ues_using_pucch_res[res_id] = rnti`.

**Resource Reservation Guard Pattern**

The manager uses RAII with `ue_reservation_guard` to ensure resources are properly released even on allocation failure:

```cpp
pucch_resource_manager::ue_reservation_guard guard(&resource_manager, crnti, slot, ue_cfg);
const pucch_resource* res = guard.reserve_sr_resource();
// ... use resource ...
guard.commit(); // Finalize reservation
// Destructor automatically rollbacks if commit() not called
```

Sources: [lib/scheduler/pucch_scheduling/pucch_resource_manager.cpp:112-127](), [lib/scheduler/pucch_scheduling/pucch_resource_manager.h:73-178]()

### UCI Allocator

The `uci_allocator_impl` in [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp:36-41]() coordinates UCI allocation across PUCCH and PUSCH. It tracks scheduled PDSCH transmissions to determine HARQ-ACK timing and multiplexes UCI on PUSCH when available.

**UCI Allocation Methods**

| Method | Purpose |
|--------|---------|
| `alloc_harq_ack()` | Allocates UCI for HARQ-ACK with k1 candidate selection |
| `multiplex_uci_on_pusch()` | Moves UCI from PUCCH to PUSCH when grant available |
| `get_scheduled_pdsch_counter_in_ue_uci()` | Tracks expected HARQ-ACK bits per UE |

The function `alloc_harq_ack()` in [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp:146-238]() iterates through k1 candidates and selects the earliest valid UCI slot that:
- Does not violate timing constraints (k1 >= min_pdsch_to_ack_slot_distance)
- Has an available UL slot
- Does not collide with existing PUSCH grant
- Has available capacity in the PUCCH grant

Sources: [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp:36-145](), [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp:146-238]()

## Scheduling Policies and Slicing

The scheduler supports pluggable scheduling policies and network slicing capabilities through the slice scheduling framework.

### Slice Scheduling Architecture

```mermaid
graph TB
    subgraph "Slice Scheduling Framework"
        SLICE_SCHED["inter_slice_scheduler<br/>Slice Coordinator"]
        
        subgraph "Scheduling Policies"
            POLICY_FACTORY["scheduler_policy_factory<br/>Policy Creation"]
            TIME_RR["scheduler_time_rr<br/>Round-Robin Policy"]
            TIME_QOS["scheduler_time_qos<br/>QoS-Aware Policy"]
            CUSTOM_POLICY["Custom Policies<br/>Pluggable Interface"]
        end
        
        subgraph "Slice Management"
            SLICE_INSTANCE["ran_slice_instance<br/>Per-Slice State"]
            SLICE_UE_REPO["slice_ue_repository<br/>UE-Slice Mapping"]
            UE_CANDIDATE["Slice UE Candidates<br/>DL/UL Candidates"]
        end
        
        subgraph "Intra-Slice Scheduling"
            INTRA_SCHED["intra_slice_scheduler<br/>Within-Slice Scheduling"]
            GRID_ALLOC["ue_cell_grid_allocator<br/>Resource Allocation"]
        end
    end
    
    SLICE_SCHED --> POLICY_FACTORY
    POLICY_FACTORY --> TIME_RR
    POLICY_FACTORY --> TIME_QOS
    POLICY_FACTORY --> CUSTOM_POLICY
    
    SLICE_SCHED --> SLICE_INSTANCE
    SLICE_SCHED --> SLICE_UE_REPO
    SLICE_SCHED --> UE_CANDIDATE
    
    UE_CANDIDATE --> INTRA_SCHED
    INTRA_SCHED --> GRID_ALLOC
```

The slice scheduler implements priority-based scheduling where each slice can have different QoS requirements and scheduling policies. UEs are assigned to slices and scheduled according to the slice's policy and priority.

Sources: [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp:87-102](), [lib/scheduler/policy/scheduler_policy_factory.cpp](), [lib/scheduler/slicing/inter_slice_scheduler.cpp]()

This comprehensive scheduler system provides the foundation for efficient 5G NR resource management, supporting advanced features like carrier aggregation, network slicing, and real-time event processing while maintaining strict timing requirements for radio operations.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo srsran/srsRAN_Project · page 3 Control Plane Components · fetched 2026-11-19 -->

# Control Plane Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/cu_cp/cu_cp.h](include/srsran/cu_cp/cu_cp.h)
- [lib/cu_cp/CMakeLists.txt](lib/cu_cp/CMakeLists.txt)
- [lib/cu_cp/adapters/du_processor_adapters.h](lib/cu_cp/adapters/du_processor_adapters.h)
- [lib/cu_cp/cu_cp_impl.cpp](lib/cu_cp/cu_cp_impl.cpp)
- [lib/cu_cp/cu_cp_impl.h](lib/cu_cp/cu_cp_impl.h)
- [lib/cu_cp/cu_cp_impl_interface.h](lib/cu_cp/cu_cp_impl_interface.h)
- [lib/cu_cp/du_processor/du_processor.h](lib/cu_cp/du_processor/du_processor.h)
- [lib/cu_cp/du_processor/du_processor_factory.cpp](lib/cu_cp/du_processor/du_processor_factory.cpp)
- [lib/cu_cp/du_processor/du_processor_factory.h](lib/cu_cp/du_processor/du_processor_factory.h)
- [lib/cu_cp/du_processor/du_processor_impl.cpp](lib/cu_cp/du_processor/du_processor_impl.cpp)
- [lib/cu_cp/du_processor/du_processor_impl.h](lib/cu_cp/du_processor/du_processor_impl.h)
- [lib/cu_cp/du_processor/du_processor_repository.cpp](lib/cu_cp/du_processor/du_processor_repository.cpp)
- [lib/cu_cp/du_processor/du_processor_repository.h](lib/cu_cp/du_processor/du_processor_repository.h)
- [lib/cu_cp/routines/ue_context_release_routine.cpp](lib/cu_cp/routines/ue_context_release_routine.cpp)
- [lib/cu_cp/routines/ue_context_release_routine.h](lib/cu_cp/routines/ue_context_release_routine.h)
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp)
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h)
- [tests/unittests/cu_cp/test_helpers.h](tests/unittests/cu_cp/test_helpers.h)

</details>



## Purpose and Scope

This page documents the control plane (CP) implementation of the CU-CP (Central Unit - Control Plane) in srsRAN_Project. The control plane is responsible for signaling, UE context management, mobility procedures, and coordination between network elements (AMF, CU-UP, DU). 

The control plane handles:
- Signaling protocols: NGAP (N2 to AMF), E1AP (to CU-UP), F1AP (to DU), and RRC (to UE)
- UE lifecycle management: initial access, context setup/modification/release, handover
- Resource coordination: PDU session establishment, bearer setup, mobility decisions
- Connection management: AMF, CU-UP, and DU connections

For user plane data processing in CU-UP, see [User Plane Components](#4). For MAC scheduling in the DU, see [MAC Scheduler](#5).

**Sources:** [lib/cu_cp/cu_cp_impl.h:1-272](), [lib/cu_cp/cu_cp_impl.cpp:1-170](), [include/srsran/cu_cp/cu_cp.h:1-71]()

---

## Architecture Overview

The CU-CP control plane is organized around a central orchestrator (`cu_cp_impl`) that coordinates multiple subsystems through event-driven adapters. The architecture follows a repository pattern for managing connections to external entities (AMFs, CU-UPs, DUs) and uses asynchronous routines for complex multi-step procedures.

### CU-CP Main Components

```mermaid
graph TB
    subgraph "cu_cp_impl - Main Orchestrator"
        CUCP["cu_cp_impl<br/>[cu_cp_impl.h:64-268]"]
        UE_MNG["ue_manager<br/>UE Context Repository"]
        CTRL["cu_cp_controller<br/>Connection Lifecycle"]
        COMMON_SCHED["cu_cp_common_task_scheduler<br/>Async Task Queue"]
    end
    
    subgraph "Protocol Repositories"
        NGAP_REPO["ngap_repository<br/>AMF Connections"]
        DU_REPO["du_processor_repository<br/>DU Connections"]
        CUUP_REPO["cu_up_processor_repository<br/>CU-UP Connections"]
    end
    
    subgraph "Event Adapters"
        NGAP_ADAPTER["ngap_cu_cp_adapter"]
        E1AP_ADAPTER["e1ap_cu_cp_adapter"]
        DU_ADAPTER["du_processor_cu_cp_adapter"]
        MOB_ADAPTER["mobility_manager_adapter"]
    end
    
    subgraph "External Interfaces"
        AMF["AMF<br/>via NGAP"]
        CUUP["CU-UP<br/>via E1AP"]
        DU["DU<br/>via F1AP"]
    end
    
    CUCP --> UE_MNG
    CUCP --> CTRL
    CUCP --> COMMON_SCHED
    CUCP --> NGAP_REPO
    CUCP --> DU_REPO
    CUUP_REPO --> CUCP
    
    NGAP_ADAPTER --> CUCP
    E1AP_ADAPTER --> CUCP
    DU_ADAPTER --> CUCP
    MOB_ADAPTER --> CUCP
    
    NGAP_REPO --> AMF
    DU_REPO --> DU
    CUUP_REPO --> CUUP
```

**Sources:** [lib/cu_cp/cu_cp_impl.h:64-268](), [lib/cu_cp/cu_cp_impl.cpp:70-124]()

---

## Component Responsibilities

### cu_cp_impl - Central Orchestrator

The `cu_cp_impl` class serves as the main orchestrator, implementing multiple interface handlers and coordinating all control plane activities.

**Key responsibilities:**
- Initialize and manage repositories for NGAP, DU processors, and CU-UP processors
- Dispatch events from external interfaces to appropriate handlers
- Launch asynchronous routines for procedures (context setup, PDU sessions, handover)
- Maintain UE context through `ue_manager`
- Control connection lifecycle through `cu_cp_controller`

**Main data members:**
- `ue_mng` - Tracks all UE contexts [cu_cp_impl.h:208]()
- `ngap_db` - Repository of NGAP/AMF connections [cu_cp_impl.h:249]()
- `du_db` - Repository of DU processors [cu_cp_impl.h:231]()
- `cu_up_db` - Repository of CU-UP processors [cu_cp_impl.h:234]()
- `mobility_mng` - Mobility manager for handover decisions [cu_cp_impl.h:252]()
- `controller` - Connection and setup lifecycle manager [cu_cp_impl.h:255]()

**Implemented interfaces:**
| Interface | Purpose |
|-----------|---------|
| `cu_cp_ngap_handler` | Handle NGAP messages and AMF procedures |
| `cu_cp_e1ap_event_handler` | Handle E1AP events from CU-UP |
| `cu_cp_du_event_handler` | Handle DU events (RRC UE creation, etc.) |
| `cu_cp_rrc_ue_interface` | Handle RRC procedures (reestablishment, etc.) |
| `cu_cp_ue_removal_handler` | Orchestrate UE removal |
| `cu_cp_mobility_manager_handler` | Handle mobility/handover requests |

**Sources:** [lib/cu_cp/cu_cp_impl.h:64-268](), [lib/cu_cp/cu_cp_impl.cpp:70-124](), [lib/cu_cp/cu_cp_impl_interface.h:379-404]()

### DU Processor Repository

The `du_processor_repository` manages multiple `du_processor_impl` instances, one per connected DU. It provides lookup functions by DU index, PCI, or CGI.

```mermaid
graph LR
    subgraph "du_processor_repository"
        REPO["du_processor_repository<br/>[du_processor_repository.h:54-120]"]
        DU_CFG_MGR["du_configuration_manager<br/>Validates DU configs"]
    end
    
    subgraph "DU Contexts"
        DU1["du_context<br/>du_index=0"]
        DU2["du_context<br/>du_index=1"]
        DUN["du_context<br/>du_index=N"]
    end
    
    subgraph "du_context Components"
        DU_PROC["du_processor_impl"]
        F1AP_TX["f1ap_message_notifier"]
        DU_CP_ADAPTER["du_processor_cu_cp_adapter"]
    end
    
    REPO --> DU_CFG_MGR
    REPO --> DU1
    REPO --> DU2
    REPO --> DUN
    
    DU1 -.contains.-> DU_PROC
    DU1 -.contains.-> F1AP_TX
    DU1 -.contains.-> DU_CP_ADAPTER
```

**Key functions:**
- `add_du()` - Creates new DU processor on F1 Setup [du_processor_repository.cpp:43-74]()
- `remove_du()` - Async removal of DU and cleanup [du_processor_repository.cpp:76-99]()
- `find_du(pci_t)` - Lookup DU by physical cell ID [du_processor_repository.cpp:113-123]()
- `find_du(nr_cell_global_id_t)` - Lookup DU by cell global ID [du_processor_repository.cpp:125-135]()

**Sources:** [lib/cu_cp/du_processor/du_processor_repository.h:54-120](), [lib/cu_cp/du_processor/du_processor_repository.cpp:36-194]()

### DU Processor Implementation

Each `du_processor_impl` manages the F1AP and RRC interfaces for a single DU connection.

**Components:**
- `f1ap` - F1AP CU handler for F1AP procedures [du_processor_impl.cpp:99-104]()
- `rrc` - RRC DU handler managing RRC UE entities [du_processor_impl.cpp:107]()
- `f1ap_rrc_ccch_adapters` - CCCH message routing [du_processor_impl.h:117]()
- `f1ap_rrc_dcch_adapters` - DCCH message routing (SRB1/SRB2) [du_processor_impl.h:118]()
- `rrc_ue_f1ap_adapters` - RRC to F1AP message routing [du_processor_impl.h:121]()

**Key procedures:**
| Procedure | Handler Function | Description |
|-----------|-----------------|-------------|
| DU Setup | `handle_du_setup_request` | Validates DU config, extracts cell info [du_processor_impl.cpp:110-184]() |
| UE RRC Context Creation | `handle_ue_rrc_context_creation_request` | Creates RRC UE on Initial UL RRC Message [du_processor_impl.cpp:226-283]() |
| DU-initiated Release | `handle_du_initiated_ue_context_release_request` | Forwards release to CU-CP [du_processor_impl.cpp:285-306]() |

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.h:43-126](), [lib/cu_cp/du_processor/du_processor_impl.cpp:88-365]()

---

## Event-Driven Communication via Adapters

The CU-CP uses adapter classes to decouple components and enable event-driven communication. Adapters implement interface classes and forward calls to the appropriate handlers.

### Adapter Pattern

```mermaid
graph LR
    subgraph "External Component"
        F1AP["F1AP Layer"]
    end
    
    subgraph "Adapter"
        F1AP_ADAPTER["f1ap_du_processor_adapter<br/>[du_processor_impl.cpp:47-84]"]
    end
    
    subgraph "Internal Handler"
        DU_PROC["du_processor_impl"]
    end
    
    F1AP -->|"on_new_du_setup_request()"| F1AP_ADAPTER
    F1AP_ADAPTER -->|"handle_du_setup_request()"| DU_PROC
    
    F1AP -->|"on_ue_rrc_context_creation_request()"| F1AP_ADAPTER
    F1AP_ADAPTER -->|"handle_ue_rrc_context_creation_request()"| DU_PROC
```

### Key Adapter Classes

| Adapter Class | Source Interface | Target Handler | Purpose |
|--------------|------------------|----------------|---------|
| `du_processor_cu_cp_adapter` | DU processor events | `cu_cp_impl` handlers | Notify CU-CP of RRC UE creation, release requests [adapters/du_processor_adapters.h:34-88]() |
| `ngap_cu_cp_adapter` | NGAP events | `cu_cp_impl` handlers | Forward NGAP procedures to CU-CP [adapters/ngap_adapters.h]() |
| `e1ap_cu_cp_adapter` | E1AP events | `cu_cp_impl` handlers | Forward bearer context events [adapters/e1ap_adapters.h]() |
| `f1ap_rrc_ul_ccch_adapter` | F1AP UL messages | RRC UE CCCH handler | Route CCCH messages to RRC [adapters/f1ap_adapters.h]() |
| `f1ap_rrc_ul_dcch_adapter_collection` | F1AP UL messages | RRC UE DCCH handler | Route SRB1/SRB2 messages to RRC [adapters/f1ap_adapters.h]() |

**Example adapter connection:**
```cpp
// From du_processor_repository.cpp:59-60
du_ctxt.du_to_cu_cp_notifier.connect_cu_cp(
    cfg.cu_cp_du_handler, cfg.meas_config_handler, 
    cfg.ue_removal_handler, cfg.ue_context_handler);
```

**Sources:** [lib/cu_cp/adapters/du_processor_adapters.h:34-106](), [lib/cu_cp/adapters/f1ap_adapters.h](), [lib/cu_cp/du_processor/du_processor_repository.cpp:56-68]()

---

## Asynchronous Procedure Routines

Complex multi-step procedures are implemented as coroutine-based asynchronous routines. These routines orchestrate interactions across multiple interfaces (F1AP, E1AP, NGAP, RRC) and ensure proper sequencing and error handling.

### Routine Architecture

```mermaid
graph TB
    subgraph "Procedure Initiation"
        TRIGGER["External Trigger<br/>(NGAP message, F1AP message, etc.)"]
        CUCP_HANDLER["cu_cp_impl Handler<br/>handle_new_xxx()"]
    end
    
    subgraph "Routine Execution"
        ROUTINE["Async Routine<br/>(e.g., pdu_session_resource_setup_routine)"]
        E1AP_CALL["E1AP Call<br/>Bearer Context Setup"]
        F1AP_CALL["F1AP Call<br/>UE Context Modification"]
        RRC_CALL["RRC Call<br/>RRC Reconfiguration"]
    end
    
    subgraph "Completion"
        RESPONSE["Response Message<br/>(Success/Failure)"]
    end
    
    TRIGGER --> CUCP_HANDLER
    CUCP_HANDLER -->|"launch_async<routine>()"| ROUTINE
    ROUTINE --> E1AP_CALL
    ROUTINE --> F1AP_CALL
    ROUTINE --> RRC_CALL
    ROUTINE --> RESPONSE
```

### Common Routine Classes

| Routine Class | File | Purpose |
|--------------|------|---------|
| `initial_context_setup_routine` | [routines/initial_context_setup_routine.cpp]() | Initial Context Setup from AMF |
| `pdu_session_resource_setup_routine` | [routines/pdu_session_resource_setup_routine.cpp]() | Setup PDU sessions and bearers |
| `pdu_session_resource_modification_routine` | [routines/pdu_session_resource_modification_routine.cpp]() | Modify existing PDU sessions |
| `pdu_session_resource_release_routine` | [routines/pdu_session_resource_release_routine.cpp]() | Release PDU sessions |
| `ue_context_release_routine` | [routines/ue_context_release_routine.cpp:30-96]() | Release UE context across all interfaces |
| `intra_cu_handover_routine` | [routines/mobility/intra_cu_handover_routine.cpp]() | Intra-CU handover preparation |
| `inter_cu_handover_target_routine` | [routines/mobility/inter_cu_handover_target_routine.cpp]() | Inter-CU handover at target |

### UE Context Release Routine Example

The `ue_context_release_routine` demonstrates the multi-interface coordination pattern:

**Procedure flow:**
1. Prepare release context from RRC UE [ue_context_release_routine.cpp:56-64]()
2. If E1AP bearer context exists, send Bearer Context Release Command [ue_context_release_routine.cpp:66-74]()
3. Send F1AP UE Context Release Command with optional RRC Release [ue_context_release_routine.cpp:77-87]()
4. Remove UE from UE manager [ue_context_release_routine.cpp:90-93]()

```cpp
// Simplified coroutine structure from ue_context_release_routine.cpp
void operator()(coro_context<async_task<cu_cp_ue_context_release_complete>>& ctx) {
    CORO_BEGIN(ctx);
    
    // Step 1: Get release context from RRC
    release_context = ue_mng.find_du_ue(command.ue_index)
                          ->get_rrc_ue()
                          ->get_rrc_ue_release_context(...);
    
    // Step 2: Release E1AP bearer context if exists
    if (e1ap_bearer_ctxt_mng != nullptr) {
        CORO_AWAIT(e1ap_bearer_ctxt_mng->handle_bearer_context_release_command(...));
    }
    
    // Step 3: Release F1AP UE context
    CORO_AWAIT_VALUE(f1ap_ue_context_release_result,
                     f1ap_ue_ctxt_mng.handle_ue_context_release_command(...));
    
    // Step 4: Remove UE
    CORO_AWAIT(ue_removal_handler.handle_ue_removal_request(command.ue_index));
    
    CORO_RETURN(release_complete);
}
```

**Sources:** [lib/cu_cp/routines/ue_context_release_routine.cpp:30-96](), [lib/cu_cp/routines/ue_context_release_routine.h:33-64]()

---

## Task Scheduling and Execution

The CU-CP uses a multi-tiered task scheduling system to ensure proper execution context and avoid deadlocks.

### Task Scheduling Hierarchy

| Scheduler | Scope | Executor | Usage |
|-----------|-------|----------|-------|
| `cu_cp_common_task_scheduler` | CU-CP global | `cu_cp_executor` | Top-level procedures, cross-UE operations [cu_cp_impl.h:52-62]() |
| UE-specific task scheduler | Per-UE | UE executor | UE-specific procedures to avoid race conditions |
| Component task schedulers | Per-component | Component executor | NGAP, F1AP, E1AP message processing |

**Common task scheduler:**
```cpp
// From cu_cp_impl.h:52-62
class cu_cp_common_task_scheduler : public common_task_scheduler {
public:
  cu_cp_common_task_scheduler() : main_ctrl_loop(128) {}
  
  bool schedule_async_task(async_task<void> task) override { 
    return main_ctrl_loop.schedule(std::move(task)); 
  }

private:
  fifo_async_task_scheduler main_ctrl_loop;
};
```

**UE task scheduling example:**
```cpp
// From cu_cp_impl.cpp:224-230
ue->get_task_sched().schedule_async_task(
    launch_async([this, req](coro_context<async_task<void>>& ctx) mutable {
        CORO_BEGIN(ctx);
        CORO_AWAIT(handle_ue_context_release(req));
        CORO_RETURN();
    }));
```

**Sources:** [lib/cu_cp/cu_cp_impl.h:52-62](), [lib/cu_cp/cu_cp_impl.cpp:224-230](), [lib/cu_cp/ue_manager/ue_task_scheduler_impl.cpp]()

---

## Build System Organization

The CU-CP control plane components are organized into a single library with multiple subdirectories.

### Library Structure

```
lib/cu_cp/
├── CMakeLists.txt                    # Main build configuration
├── cu_cp_impl.cpp                    # CU-CP orchestrator implementation
├── cu_cp_impl.h
├── cu_cp_factory.cpp
├── adapters/                         # Event adapter classes
│   ├── du_processor_adapters.h
│   ├── e1ap_adapters.h
│   ├── ngap_adapters.h
│   └── ...
├── du_processor/                     # DU connection management
│   ├── du_processor_impl.cpp
│   ├── du_processor_repository.cpp
│   └── ...
├── cu_up_processor/                  # CU-UP connection management
├── routines/                         # Asynchronous procedures
│   ├── initial_context_setup_routine.cpp
│   ├── pdu_session_resource_setup_routine.cpp
│   ├── ue_context_release_routine.cpp
│   └── mobility/                     # Handover routines
├── ue_manager/                       # UE context management
└── ngap_repository.cpp               # NGAP/AMF management
```

**Library dependencies:**
```cmake
# From CMakeLists.txt:76-91
target_link_libraries(srsran_cu_cp
    srsran_cu_cp_cell_meas_manager
    srsran_cu_cp_mobility_manager
    srsran_ue_security_manager
    srsran_e1ap_cu_cp
    srsran_f1ap_cu
    srsran_ngap
    srsran_nrppa
    srsran_rrc
    srsran_ran
    srslog
    srsran_support
    srsran_security
    srsran_e2
    ${CMAKE_DL_LIBS}
)
```

**Sources:** [lib/cu_cp/CMakeLists.txt:26-91]()

---

## Related Documentation

For detailed information on specific subsystems within the control plane:

- **[CU-CP Architecture](#3.1)** - Detailed `cu_cp_impl` internal managers and repositories
- **[NGAP and AMF Interface](#3.2)** - NGAP protocol implementation and AMF procedures
- **[DU Processor and F1AP](#3.3)** - F1AP procedures and DU management details
- **[UE Context and Mobility Management](#3.4)** - UE lifecycle, reestablishment, and handover procedures

For related but separate functionalities:
- **[User Plane Components](#4)** - CU-UP PDCP, RLC, and bearer management
- **[Applications and Configuration](#2)** - Application-level initialization and configuration
- **[Protocol Stack and Interfaces](#1.3)** - Overall protocol stack architecture

---


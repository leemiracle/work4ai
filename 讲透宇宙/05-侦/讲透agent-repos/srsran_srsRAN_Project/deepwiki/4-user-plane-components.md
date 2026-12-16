<!-- source: DeepWiki mcp.deepwiki.com · repo srsran/srsRAN_Project · page 4 User Plane Components · fetched 2026-11-19 -->

# User Plane Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/cu_up/cu_up_manager.h](include/srsran/cu_up/cu_up_manager.h)
- [include/srsran/cu_up/cu_up_state.h](include/srsran/cu_up/cu_up_state.h)
- [include/srsran/e1ap/cu_up/e1ap_cu_up.h](include/srsran/e1ap/cu_up/e1ap_cu_up.h)
- [lib/cu_up/adapters/e1ap_adapters.h](lib/cu_up/adapters/e1ap_adapters.h)
- [lib/cu_up/adapters/pdcp_adapters.h](lib/cu_up/adapters/pdcp_adapters.h)
- [lib/cu_up/cu_up_impl.cpp](lib/cu_up/cu_up_impl.cpp)
- [lib/cu_up/cu_up_impl.h](lib/cu_up/cu_up_impl.h)
- [lib/cu_up/cu_up_manager_helpers.h](lib/cu_up/cu_up_manager_helpers.h)
- [lib/cu_up/cu_up_manager_impl.cpp](lib/cu_up/cu_up_manager_impl.cpp)
- [lib/cu_up/cu_up_manager_impl.h](lib/cu_up/cu_up_manager_impl.h)
- [lib/cu_up/drb_context.h](lib/cu_up/drb_context.h)
- [lib/cu_up/pdu_session.h](lib/cu_up/pdu_session.h)
- [lib/cu_up/pdu_session_manager.h](lib/cu_up/pdu_session_manager.h)
- [lib/cu_up/pdu_session_manager_impl.cpp](lib/cu_up/pdu_session_manager_impl.cpp)
- [lib/cu_up/pdu_session_manager_impl.h](lib/cu_up/pdu_session_manager_impl.h)
- [lib/cu_up/routines/cu_up_test_mode_routines.cpp](lib/cu_up/routines/cu_up_test_mode_routines.cpp)
- [lib/cu_up/routines/cu_up_test_mode_routines.h](lib/cu_up/routines/cu_up_test_mode_routines.h)
- [lib/cu_up/ue_context.h](lib/cu_up/ue_context.h)
- [lib/cu_up/ue_manager.cpp](lib/cu_up/ue_manager.cpp)
- [lib/cu_up/ue_manager.h](lib/cu_up/ue_manager.h)
- [lib/cu_up/ue_manager_interfaces.h](lib/cu_up/ue_manager_interfaces.h)
- [lib/e1ap/cu_up/e1ap_cu_up_impl.cpp](lib/e1ap/cu_up/e1ap_cu_up_impl.cpp)
- [lib/e1ap/cu_up/e1ap_cu_up_impl.h](lib/e1ap/cu_up/e1ap_cu_up_impl.h)
- [lib/e1ap/cu_up/procedures/bearer_context_modification_procedure.cpp](lib/e1ap/cu_up/procedures/bearer_context_modification_procedure.cpp)
- [lib/e1ap/cu_up/procedures/bearer_context_modification_procedure.h](lib/e1ap/cu_up/procedures/bearer_context_modification_procedure.h)
- [tests/unittests/cu_up/cu_up_test.cpp](tests/unittests/cu_up/cu_up_test.cpp)
- [tests/unittests/cu_up/cu_up_test_helpers.h](tests/unittests/cu_up/cu_up_test_helpers.h)
- [tests/unittests/cu_up/pdu_session_manager_test.cpp](tests/unittests/cu_up/pdu_session_manager_test.cpp)
- [tests/unittests/cu_up/pdu_session_manager_test.h](tests/unittests/cu_up/pdu_session_manager_test.h)
- [tests/unittests/cu_up/ue_manager_test.cpp](tests/unittests/cu_up/ue_manager_test.cpp)
- [tests/unittests/e1ap/common/test_helpers.h](tests/unittests/e1ap/common/test_helpers.h)

</details>



This document describes the CU-UP (Central Unit - User Plane) implementation in srsRAN_Project, focusing on data packet processing, protocol stack implementation, and bearer management. For control plane functionality including RRC and mobility management, see [Control Plane Components](#3). For MAC scheduling and resource allocation, see [MAC Scheduler](#5).

## Overview

The CU-UP handles all user plane traffic in a 5G gNB, implementing the protocol layers between the 5G Core UPF and the DU. It manages PDU sessions, Data Radio Bearers (DRBs), and QoS flows while providing security, tunneling, and header compression services.

**Sources:** [lib/cu_up/cu_up_impl.h:23-105](), [lib/cu_up/cu_up_impl.cpp:23-300]()

## CU-UP System Architecture

The CU-UP is organized into several hierarchical layers of management and protocol processing components:

```mermaid
graph TB
    subgraph "CU-UP Instance"
        CU_UP["cu_up<br/>(cu_up_impl)"]
        CU_UP_MGR["cu_up_manager<br/>(cu_up_manager_impl)"]
        UE_MGR["ue_manager"]
    end
    
    subgraph "Per-UE Context"
        UE_CTX["ue_context"]
        PDU_MGR["pdu_session_manager_impl"]
    end
    
    subgraph "Per-PDU-Session Context"
        PDU_SESS["pdu_session"]
        SDAP["sdap_entity"]
        GTPU_NGU["gtpu_tunnel_ngu<br/>(N3 tunnel)"]
    end
    
    subgraph "Per-DRB Context"
        DRB_CTX["drb_context"]
        PDCP["pdcp_entity"]
        F1U["f1u_bearer"]
    end
    
    subgraph "External Interfaces"
        E1AP["E1AP<br/>(to CU-CP)"]
        NGU_GW["GTP-U Gateway<br/>(N3 to UPF)"]
        F1U_GW["F1-U Gateway<br/>(to DU)"]
    end
    
    CU_UP --> CU_UP_MGR
    CU_UP --> E1AP
    CU_UP --> NGU_GW
    
    CU_UP_MGR --> UE_MGR
    UE_MGR --> UE_CTX
    UE_CTX --> PDU_MGR
    
    PDU_MGR --> PDU_SESS
    PDU_SESS --> SDAP
    PDU_SESS --> GTPU_NGU
    PDU_SESS --> DRB_CTX
    
    DRB_CTX --> PDCP
    DRB_CTX --> F1U
    
    GTPU_NGU --> NGU_GW
    F1U --> F1U_GW
    
    E1AP -.control.-> CU_UP_MGR
```

**Sources:** [lib/cu_up/cu_up_impl.h:41-102](), [lib/cu_up/cu_up_manager_impl.h:61-134](), [lib/cu_up/ue_manager.h:60-109]()

### Component Responsibilities

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| `cu_up` | Top-level orchestrator, initialization, E1AP/N3 setup | [lib/cu_up/cu_up_impl.cpp:77-300]() |
| `cu_up_manager_impl` | Bearer context management, E1AP message handling | [lib/cu_up/cu_up_manager_impl.cpp:57-270]() |
| `ue_manager` | UE lifecycle, executor allocation | [lib/cu_up/ue_manager.cpp:29-191]() |
| `ue_context` | Per-UE state, PDU session container | [lib/cu_up/ue_context.h:69-224]() |
| `pdu_session_manager_impl` | PDU session/DRB setup/modification/release | [lib/cu_up/pdu_session_manager_impl.cpp:37-808]() |

**Sources:** [lib/cu_up/cu_up_impl.h:41-102](), [lib/cu_up/cu_up_manager_impl.h:61-134](), [lib/cu_up/ue_manager.h:60-109](), [lib/cu_up/ue_context.h:69-224]()

## PDU Session and Bearer Management

### PDU Session Setup Flow

The PDU session setup process involves coordinated creation of protocol entities and tunnel endpoints:

```mermaid
sequenceDiagram
    participant E1AP as "E1AP<br/>(e1ap_cu_up_impl)"
    participant MGR as "cu_up_manager_impl"
    participant UE_MGR as "ue_manager"
    participant UE_CTX as "ue_context"
    participant PDU_MGR as "pdu_session_manager_impl"
    participant PDU_SESS as "pdu_session"
    
    E1AP->>MGR: handle_bearer_context_setup_request
    MGR->>UE_MGR: add_ue(ue_cfg)
    UE_MGR->>UE_CTX: new ue_context
    UE_CTX-->>MGR: ue_context*
    
    MGR->>UE_CTX: setup_pdu_session(session)
    UE_CTX->>PDU_MGR: setup_pdu_session(session)
    
    PDU_MGR->>PDU_MGR: allocate N3 TEID
    PDU_MGR->>PDU_SESS: new pdu_session
    PDU_MGR->>PDU_SESS: create sdap_entity
    PDU_MGR->>PDU_SESS: create gtpu_tunnel_ngu
    
    loop For each DRB
        PDU_MGR->>PDU_MGR: handle_drb_to_setup_item
        PDU_MGR->>PDU_MGR: allocate F1-U TEID
        PDU_MGR->>PDU_MGR: create pdcp_entity
        PDU_MGR->>PDU_MGR: create f1u_bearer
        PDU_MGR->>PDU_MGR: configure security
    end
    
    PDU_MGR-->>UE_CTX: pdu_session_setup_result
    UE_CTX-->>MGR: pdu_session_setup_result
    MGR-->>E1AP: e1ap_bearer_context_setup_response
```

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:72-187](), [lib/cu_up/pdu_session_manager_impl.cpp:189-392](), [lib/cu_up/cu_up_manager_impl.cpp:92-132]()

### PDU Session Context Structure

Each PDU session contains protocol entities and maintains session-wide parameters:

```mermaid
graph TB
    subgraph "pdu_session"
        PSI["pdu_session_id_t<br/>pdu_session_id"]
        SNSSAI["s_nssai_t<br/>snssai"]
        SEC_IND["security_indication_t<br/>security_ind"]
        TEID["gtpu_teid_t<br/>local_teid"]
        
        SDAP_ENT["unique_ptr&lt;sdap_entity&gt;<br/>sdap"]
        GTPU_ENT["unique_ptr&lt;gtpu_tunnel_ngu&gt;<br/>gtpu"]
        
        DRB_MAP["map&lt;drb_id_t,<br/>unique_ptr&lt;drb_context&gt;&gt;<br/>drbs"]
        
        ADAPTERS["Adapters:<br/>gtpu_to_sdap_adapter<br/>sdap_to_gtpu_adapter<br/>gtpu_to_udp_adapter"]
    end
    
    SDAP_ENT --> ADAPTERS
    GTPU_ENT --> ADAPTERS
    DRB_MAP --> SDAP_ENT
```

**Sources:** [lib/cu_up/pdu_session.h:39-103](), [lib/cu_up/pdu_session_manager_impl.cpp:98-154]()

### DRB Context Structure

Each DRB contains PDCP and F1-U entities with QoS flow mappings:

```mermaid
graph TB
    subgraph "drb_context"
        DRB_ID["drb_id_t<br/>drb_id"]
        F1U_TEID["gtpu_teid_t<br/>f1u_ul_teid"]
        
        PDCP_ENT["unique_ptr&lt;pdcp_entity&gt;<br/>pdcp"]
        F1U_ENT["unique_ptr&lt;f1u_bearer&gt;<br/>f1u"]
        F1U_GW_BEARER["unique_ptr&lt;f1u_cu_up_gateway_bearer&gt;<br/>f1u_gw_bearer"]
        
        QOS_FLOWS["map&lt;qos_flow_id_t,<br/>unique_ptr&lt;qos_flow_context&gt;&gt;<br/>qos_flows"]
        
        ADAPTERS2["Adapters:<br/>pdcp_to_sdap_adapter<br/>pdcp_to_f1u_adapter<br/>f1u_to_pdcp_adapter"]
    end
    
    PDCP_ENT --> ADAPTERS2
    F1U_ENT --> ADAPTERS2
    QOS_FLOWS --> PDCP_ENT
```

**Sources:** [lib/cu_up/drb_context.h:38-74](), [lib/cu_up/pdu_session_manager_impl.cpp:269-392]()

## Protocol Stack Implementation

### SDAP Layer

The SDAP (Service Data Adaptation Protocol) maps QoS flows to DRBs. Each PDU session has one SDAP entity that maintains QoS flow-to-DRB mappings.

**Key Operations:**
- **DL**: Receives SDUs from GTP-U, adds SDAP header if configured, maps to DRB
- **UL**: Receives PDUs from DRBs, removes SDAP header, maps to QoS flow

The SDAP entity is created in [lib/cu_up/pdu_session_manager_impl.cpp:119-121]() with configuration from [lib/cu_up/pdu_session_manager_impl.cpp:231-233]().

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:119-121](), [lib/cu_up/pdu_session_manager_impl.cpp:224-233]()

### PDCP Layer

The PDCP layer provides security (ciphering and integrity protection), header compression, and reordering. Each DRB has a dedicated PDCP entity with separate TX and RX paths.

**PDCP Entity Creation:**

The PDCP entity is created with extensive configuration in [lib/cu_up/pdu_session_manager_impl.cpp:269-287]():

- **TX Path**: `pdcp_tx_to_cu_up_mngr_adapter` for control events, `pdcp_to_f1u_adapter` for data output
- **RX Path**: `pdcp_to_sdap_adapter` for DL data, `pdcp_rx_to_cu_up_mngr_adapter` for control events
- **Executors**: Separate executors for DL PDU, UL PDU, control, and crypto operations
- **Timers**: Per-executor timer factories for t-Reordering and discard timers

**Security Configuration:**

Security is applied in [lib/cu_up/pdu_session_manager_impl.cpp:289-305]():

```cpp
security::sec_128_as_config sec_128 = security::truncate_config(security_info);
auto integrity_enabled = 
    new_session.security_ind.integrity_protection_ind == integrity_protection_indication_t::not_needed
        ? security::integrity_enabled::off
        : security::integrity_enabled::on;
auto ciphering_enabled =
    new_session.security_ind.confidentiality_protection_ind == confidentiality_protection_indication_t::not_needed
        ? security::ciphering_enabled::off
        : security::ciphering_enabled::on;

// Configure TX and RX security
pdcp_tx_ctrl.configure_security(sec_128, integrity_enabled, ciphering_enabled);
pdcp_rx_ctrl.configure_security(sec_128, integrity_enabled, ciphering_enabled);
```

**PDCP Status Transfer:**

During handover, PDCP status is transferred via [lib/cu_up/pdu_session_manager_impl.cpp:314-324]() for setup and [lib/cu_up/pdu_session_manager_impl.cpp:534-546]() for modification.

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:269-324](), [lib/cu_up/pdu_session_manager_impl.cpp:289-305]()

### GTP-U Tunneling

GTP-U provides tunneling for both N3 (to UPF) and F1-U (to DU) interfaces.

**N3 GTP-U Tunnel:**

Created per PDU session in [lib/cu_up/pdu_session_manager_impl.cpp:123-139]():

- **TX Configuration**: Peer TEID and address from E1AP, port from `n3_config`
- **RX Configuration**: Local TEID allocated from pool, UE AMBR rate limiting
- **Reordering**: Configurable t-Reordering timer for out-of-order packet handling
- **Adapters**: `gtpu_to_sdap_adapter` for RX, `gtpu_to_udp_adapter` for TX

**F1-U GTP-U Tunnel:**

Created per DRB in [lib/cu_up/pdu_session_manager_impl.cpp:330-380]():

- **Gateway Bearer**: Created via `f1u_gw.create_cu_bearer()` with allocated UL TEID
- **NR-U Bearer**: `f1u_bearer` wraps the gateway bearer with adapters
- **Adapters**: `f1u_to_pdcp_adapter` for bidirectional PDCP connection

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:123-154](), [lib/cu_up/pdu_session_manager_impl.cpp:330-380]()

## Data Flow and Adapter Pattern

The CU-UP uses an extensive adapter pattern to connect protocol layers without direct dependencies:

```mermaid
graph LR
    subgraph "Downlink Data Flow"
        UPF_DL["UPF<br/>(N3 GTP-U)"]
        GTPU_DL["gtpu_tunnel_ngu<br/>RX Interface"]
        ADAPT1["gtpu_to_sdap_adapter"]
        SDAP_DL["sdap_entity<br/>TX Handler"]
        ADAPT2["sdap_to_pdcp_adapter<br/>(via QoS flow)"]
        PDCP_DL["pdcp_entity<br/>TX Data Interface"]
        ADAPT3["pdcp_to_f1u_adapter"]
        F1U_DL["f1u_bearer<br/>TX SDU Handler"]
        DU_DL["DU<br/>(F1-U)"]
    end
    
    UPF_DL -->|"GTP-U PDU"| GTPU_DL
    GTPU_DL -->|"on_new_pdu"| ADAPT1
    ADAPT1 -->|"handle_pdu"| SDAP_DL
    SDAP_DL -->|"mapped to DRB"| ADAPT2
    ADAPT2 -->|"handle_sdu"| PDCP_DL
    PDCP_DL -->|"on_new_pdu"| ADAPT3
    ADAPT3 -->|"handle_sdu"| F1U_DL
    F1U_DL -->|"NR-U DL"| DU_DL
```

```mermaid
graph LR
    subgraph "Uplink Data Flow"
        DU_UL["DU<br/>(F1-U)"]
        F1U_UL["f1u_bearer<br/>RX PDU Handler"]
        ADAPT4["f1u_to_pdcp_adapter"]
        PDCP_UL["pdcp_entity<br/>RX Lower Interface"]
        ADAPT5["pdcp_to_sdap_adapter"]
        SDAP_UL["sdap_entity<br/>RX PDU Handler"]
        ADAPT6["sdap_to_gtpu_adapter"]
        GTPU_UL["gtpu_tunnel_ngu<br/>TX Lower Interface"]
        UPF_UL["UPF<br/>(N3 GTP-U)"]
    end
    
    DU_UL -->|"NR-U UL"| F1U_UL
    F1U_UL -->|"on_new_pdu"| ADAPT4
    ADAPT4 -->|"handle_pdu"| PDCP_UL
    PDCP_UL -->|"on_new_sdu"| ADAPT5
    ADAPT5 -->|"handle_pdu"| SDAP_UL
    SDAP_UL -->|"handle_pdu"| ADAPT6
    ADAPT6 -->|"on_new_pdu"| GTPU_UL
    GTPU_UL -->|"GTP-U PDU"| UPF_UL
```

**Adapter Implementations:**

| Adapter | Interface Implemented | Connects From | Connects To | File |
|---------|----------------------|---------------|-------------|------|
| `gtpu_to_sdap_adapter` | `gtpu_tunnel_common_rx_upper_layer_interface` | GTP-U RX | SDAP TX | [lib/cu_up/adapters/gtpu_adapters.h]() |
| `sdap_to_gtpu_adapter` | `sdap_tx_sdu_notifier` | SDAP | GTP-U TX | [lib/cu_up/adapters/sdap_adapters.h]() |
| `pdcp_sdap_adapter` | `pdcp_rx_upper_data_notifier` | PDCP RX | SDAP RX | [lib/cu_up/adapters/pdcp_adapters.h:36-52]() |
| `pdcp_f1u_adapter` | `pdcp_tx_lower_notifier` | PDCP TX | F1-U TX | [lib/cu_up/adapters/pdcp_adapters.h:92-121]() |
| `f1u_pdcp_adapter` | `f1u_rx_pdu_handler`, `f1u_rx_sdu_handler` | F1-U RX | PDCP RX/TX | [lib/cu_up/adapters/f1u_adapters.h]() |

**Sources:** [lib/cu_up/adapters/pdcp_adapters.h:36-121](), [lib/cu_up/pdu_session_manager_impl.cpp:141-143](), [lib/cu_up/pdu_session_manager_impl.cpp:377-385]()

## Executor Isolation and Threading Model

The CU-UP uses executor isolation to ensure thread safety and optimal performance:

```mermaid
graph TB
    subgraph "UE Executor Mapper"
        CTRL_EXEC["ctrl_executor<br/>(Control Operations)"]
        DL_EXEC["dl_pdu_executor<br/>(Downlink PDU Processing)"]
        UL_EXEC["ul_pdu_executor<br/>(Uplink PDU Processing)"]
        CRYPTO_EXEC["crypto_executor<br/>(Security Operations)"]
    end
    
    subgraph "Protocol Entities"
        PDCP_TX["PDCP TX<br/>ue_dl_executor"]
        PDCP_RX["PDCP RX<br/>ue_ul_executor"]
        PDCP_CTRL["PDCP Control<br/>ue_ctrl_executor"]
        PDCP_CRYPTO["PDCP Security<br/>crypto_executor"]
        
        F1U_DL["F1-U DL<br/>ue_dl_exec"]
        F1U_UL["F1-U UL<br/>ue_ul_exec"]
    end
    
    CTRL_EXEC --> PDCP_CTRL
    DL_EXEC --> PDCP_TX
    DL_EXEC --> F1U_DL
    UL_EXEC --> PDCP_RX
    UL_EXEC --> F1U_UL
    CRYPTO_EXEC --> PDCP_CRYPTO
```

**Executor Assignment:**

Each UE context creates a `ue_executor_mapper` in [lib/cu_up/ue_manager.cpp:98-103]():

```cpp
std::unique_ptr<ue_executor_mapper> ue_exec_mapper = exec_pool.create_ue_executor_mapper();

timer_factory ue_dl_timer_factory   = {timers, ue_exec_mapper->dl_pdu_executor()};
timer_factory ue_ul_timer_factory   = {timers, ue_exec_mapper->ul_pdu_executor()};
timer_factory ue_ctrl_timer_factory = {timers, ue_exec_mapper->ctrl_executor()};
```

These executors are then passed to PDCP entity creation in [lib/cu_up/pdu_session_manager_impl.cpp:282-285]():

```cpp
pdcp_msg.ue_dl_executor       = &ue_dl_exec;
pdcp_msg.ue_ul_executor       = &ue_ul_exec;
pdcp_msg.ue_ctrl_executor     = &ue_ctrl_exec;
pdcp_msg.crypto_executor      = &crypto_exec;
```

**UE Stop Sequence:**

When stopping a UE, the system switches between executors to ensure safe shutdown in [lib/cu_up/ue_context.h:125-153]():

1. Switch to UE control executor, disconnect DRBs and stop timers
2. Switch to UE UL executor, await pending UL crypto tasks
3. Switch to UE DL executor, await pending DL crypto tasks
4. Return to UE control executor
5. Return to original caller executor

**Sources:** [lib/cu_up/ue_context.h:72-108](), [lib/cu_up/ue_manager.cpp:98-123](), [lib/cu_up/pdu_session_manager_impl.cpp:282-285]()

## Bearer Context Modification

Bearer modification supports multiple operations on existing PDU sessions:

```mermaid
graph TB
    START["Bearer Context<br/>Modification Request"]
    
    DRB_SETUP["DRB To Setup List"]
    DRB_MOD["DRB To Modify List"]
    DRB_REM["DRB To Remove List"]
    
    SETUP_PROC["handle_drb_to_setup_item<br/>(same as initial setup)"]
    
    MOD_CHECK{"new_ul_tnl_info<br/>_required?"}
    ALLOC_TEID["Allocate new F1-U UL TEID"]
    CREATE_F1U["Create new f1u_bearer<br/>and f1u_gw_bearer"]
    RELEASE_OLD["Release old UL TEID"]
    
    ATTACH_DL{"dl_up_params<br/>present?"}
    ATTACH_TEID["Attach DL TEID<br/>to F1-U gateway"]
    
    PDCP_STATUS{"pdcp_sn_status<br/>_request?"}
    EXTRACT_STATUS["Extract TX/RX COUNT<br/>from PDCP"]
    
    APPLY_STATUS{"pdcp_sn_status<br/>_info present?"}
    SET_COUNT["Set PDCP TX/RX COUNT"]
    
    REEST{"pdcp_cfg.pdcp_reest<br/>present?"}
    REESTABLISH["Reestablish PDCP<br/>TX and RX"]
    
    REMOVE_PROC["Unmap QoS flows<br/>Disconnect F1-U<br/>Release TEID<br/>Erase DRB"]
    
    START --> DRB_SETUP
    START --> DRB_MOD
    START --> DRB_REM
    
    DRB_SETUP --> SETUP_PROC
    
    DRB_MOD --> MOD_CHECK
    MOD_CHECK -->|Yes| ALLOC_TEID
    ALLOC_TEID --> CREATE_F1U
    CREATE_F1U --> RELEASE_OLD
    
    MOD_CHECK -->|No| ATTACH_DL
    RELEASE_OLD --> ATTACH_DL
    
    ATTACH_DL -->|Yes| ATTACH_TEID
    ATTACH_DL -->|No| PDCP_STATUS
    ATTACH_TEID --> PDCP_STATUS
    
    PDCP_STATUS -->|Yes| EXTRACT_STATUS
    PDCP_STATUS -->|No| APPLY_STATUS
    EXTRACT_STATUS --> APPLY_STATUS
    
    APPLY_STATUS -->|Yes| SET_COUNT
    APPLY_STATUS -->|No| REEST
    SET_COUNT --> REEST
    
    REEST -->|Yes| REESTABLISH
    
    DRB_REM --> REMOVE_PROC
```

**Key Modification Operations:**

1. **New UL TNL Info Required** [lib/cu_up/pdu_session_manager_impl.cpp:438-500](): Creates new F1-U bearer with new TEID, typically for handover
2. **DL TNL Attachment** [lib/cu_up/pdu_session_manager_impl.cpp:504-520](): Attaches DL TEID to enable downlink transmission
3. **PDCP Status Extraction** [lib/cu_up/pdu_session_manager_impl.cpp:523-531](): Reports TX/RX COUNT for handover
4. **PDCP Status Application** [lib/cu_up/pdu_session_manager_impl.cpp:534-546](): Sets COUNT values from source
5. **PDCP Reestablishment** [lib/cu_up/pdu_session_manager_impl.cpp:549-559](): Resets PDCP state for handover

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:394-602](), [lib/e1ap/cu_up/procedures/bearer_context_modification_procedure.cpp:1-149]()

## TEID Allocation

The CU-UP manages two separate TEID pools:

**N3 TEID Allocation:**

For N3 interface (to UPF), TEIDs are allocated in [lib/cu_up/pdu_session_manager_impl.cpp:91-96]():

```cpp
expected<gtpu_teid_t> local_teid = n3_teid_allocator.request_teid();
if (not local_teid.has_value()) {
    logger.log_warning("Failed to create PDU session. Could not allocate local TEID");
    return pdu_session_result;
}
```

Released during PDU session removal in [lib/cu_up/pdu_session.h:58-59]().

**F1-U TEID Allocation:**

For F1-U interface (to DU), TEIDs are allocated per DRB in [lib/cu_up/pdu_session_manager_impl.cpp:333-338]():

```cpp
expected<gtpu_teid_t> ret = f1u_teid_allocator.request_teid();
if (not ret.has_value()) {
    logger.log_error("Could not allocate ul_teid");
    return drb_result;
}
gtpu_teid_t f1u_ul_teid = ret.value();
```

Released during DRB removal in [lib/cu_up/pdu_session_manager_impl.cpp:592-594]() or modification in [lib/cu_up/pdu_session_manager_impl.cpp:498-500]().

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:91-96](), [lib/cu_up/pdu_session_manager_impl.cpp:333-338](), [lib/cu_up/cu_up_impl.cpp:128-135]()

## Control Events and Notifications

The CU-UP handles various control events from PDCP and reports them to CU-CP via E1AP:

**PDCP Max COUNT Reached:**

When PDCP COUNT approaches the maximum value [lib/cu_up/adapters/pdcp_adapters.h:77-85]():

```cpp
void on_max_count_reached() override {
    if (cu_up_mngr == nullptr) {
        return;
    }
    cu_up_mngr->handle_pdcp_max_count_reached(ue_index);
}
```

This triggers a Bearer Context Release Request in [lib/cu_up/cu_up_manager_impl.cpp:213-221]() and [lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:147-168]().

**UE Inactivity:**

When the UE inactivity timer expires [lib/cu_up/ue_context.h:213-223](), a Bearer Context Inactivity Notification is sent via [lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:112-145]().

**Sources:** [lib/cu_up/adapters/pdcp_adapters.h:56-154](), [lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:112-168]()

## Test Mode Support

The CU-UP supports test mode for automated testing, which includes:

- **Test Mode Configuration**: Enabled via `cu_up_test_mode_config` in [lib/cu_up/pdu_session_manager_impl.cpp:308-311]()
- **Infinite Buffer Size**: Sets desired buffer size to `UINT32_MAX` to prevent flow control
- **Periodic Attach/Detach**: Configurable periodic bearer setup/release
- **PDCP Reestablishment**: Periodic PDCP reestablishment testing

Test mode routines are implemented in [lib/cu_up/routines/cu_up_test_mode_routines.cpp:1-150]() and [lib/cu_up/routines/cu_up_test_mode_routines.h:1-100]().

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:308-311](), [lib/cu_up/routines/cu_up_test_mode_routines.cpp:1-150]()

---


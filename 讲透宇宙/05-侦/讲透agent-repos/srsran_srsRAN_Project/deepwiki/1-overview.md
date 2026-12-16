<!-- source: DeepWiki mcp.deepwiki.com · repo srsran/srsRAN_Project · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.gitlab/ci-shared/build.yml](.gitlab/ci-shared/build.yml)
- [.gitlab/ci-shared/plugin.yml](.gitlab/ci-shared/plugin.yml)
- [.gitlab/ci-shared/template.yml](.gitlab/ci-shared/template.yml)
- [.gitlab/ci/build.yml](.gitlab/ci/build.yml)
- [.gitlab/ci/builders.yml](.gitlab/ci/builders.yml)
- [.gitlab/ci/builders/archlinux/Dockerfile](.gitlab/ci/builders/archlinux/Dockerfile)
- [.gitlab/ci/builders/changed_tests.py](.gitlab/ci/builders/changed_tests.py)
- [.gitlab/ci/builders/debian-rtsan/Dockerfile](.gitlab/ci/builders/debian-rtsan/Dockerfile)
- [.gitlab/ci/builders/debian/Dockerfile](.gitlab/ci/builders/debian/Dockerfile)
- [.gitlab/ci/builders/fedora/Dockerfile](.gitlab/ci/builders/fedora/Dockerfile)
- [.gitlab/ci/builders/pyproject.toml](.gitlab/ci/builders/pyproject.toml)
- [.gitlab/ci/builders/ram_reporter.py](.gitlab/ci/builders/ram_reporter.py)
- [.gitlab/ci/builders/rhel/Dockerfile](.gitlab/ci/builders/rhel/Dockerfile)
- [.gitlab/ci/builders/version.yml](.gitlab/ci/builders/version.yml)
- [.gitlab/ci/docker.yml](.gitlab/ci/docker.yml)
- [.gitlab/ci/plugin_version.txt](.gitlab/ci/plugin_version.txt)
- [.gitlab/ci/release.yml](.gitlab/ci/release.yml)
- [.gitlab/ci/release/auto_merge.sh](.gitlab/ci/release/auto_merge.sh)
- [.gitlab/ci/release/update_headers.sh](.gitlab/ci/release/update_headers.sh)
- [.gitlab/ci/schedules.yml](.gitlab/ci/schedules.yml)
- [.gitlab/ci/trx.yml](.gitlab/ci/trx.yml)
- [.gitlab/configuration.json](.gitlab/configuration.json)
- [.gitlab/run_custom_pipeline.py](.gitlab/run_custom_pipeline.py)
- [apps/cu/cu.cpp](apps/cu/cu.cpp)
- [apps/cu/cu_appconfig.h](apps/cu/cu_appconfig.h)
- [apps/cu/cu_appconfig_cli11_schema.cpp](apps/cu/cu_appconfig_cli11_schema.cpp)
- [apps/cu/cu_appconfig_yaml_writer.cpp](apps/cu/cu_appconfig_yaml_writer.cpp)
- [apps/cu_cp/cu_cp.cpp](apps/cu_cp/cu_cp.cpp)
- [apps/cu_up/cu_up.cpp](apps/cu_up/cu_up.cpp)
- [apps/du/du.cpp](apps/du/du.cpp)
- [apps/du/du_appconfig.h](apps/du/du_appconfig.h)
- [apps/du/du_appconfig_cli11_schema.cpp](apps/du/du_appconfig_cli11_schema.cpp)
- [apps/du/du_appconfig_yaml_writer.cpp](apps/du/du_appconfig_yaml_writer.cpp)
- [apps/du_low/du_low_appconfig_translators.cpp](apps/du_low/du_low_appconfig_translators.cpp)
- [apps/gnb/gnb.cpp](apps/gnb/gnb.cpp)
- [apps/gnb/gnb_appconfig.h](apps/gnb/gnb_appconfig.h)
- [apps/gnb/gnb_appconfig_cli11_schema.cpp](apps/gnb/gnb_appconfig_cli11_schema.cpp)
- [apps/gnb/gnb_appconfig_translators.cpp](apps/gnb/gnb_appconfig_translators.cpp)
- [apps/gnb/gnb_appconfig_translators.h](apps/gnb/gnb_appconfig_translators.h)
- [apps/gnb/gnb_appconfig_validators.cpp](apps/gnb/gnb_appconfig_validators.cpp)
- [apps/gnb/gnb_appconfig_yaml_writer.cpp](apps/gnb/gnb_appconfig_yaml_writer.cpp)
- [apps/services/worker_manager/worker_manager_appconfig.h](apps/services/worker_manager/worker_manager_appconfig.h)
- [apps/services/worker_manager/worker_manager_cli11_schema.cpp](apps/services/worker_manager/worker_manager_cli11_schema.cpp)
- [apps/units/o_cu_up/o_cu_up_builder.cpp](apps/units/o_cu_up/o_cu_up_builder.cpp)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/scripts/build_dpdk.sh](docker/scripts/build_dpdk.sh)
- [docker/scripts/build_rohc.sh](docker/scripts/build_rohc.sh)
- [docker/scripts/build_uhd.sh](docker/scripts/build_uhd.sh)
- [docker/scripts/builder.sh](docker/scripts/builder.sh)
- [docker/scripts/install_dependencies.sh](docker/scripts/install_dependencies.sh)
- [docker/scripts/install_dpdk_dependencies.sh](docker/scripts/install_dpdk_dependencies.sh)
- [docker/scripts/install_rohc_dependencies.sh](docker/scripts/install_rohc_dependencies.sh)
- [docker/scripts/install_uhd_dependencies.sh](docker/scripts/install_uhd_dependencies.sh)

</details>



srsRAN_Project is a complete 5G NR gNB (Next Generation NodeB) implementation written in C++ that provides production-grade Radio Access Network (RAN) functionality. The repository located at https://github.com/srsran/srsRAN_Project implements the full 3GPP 5G NR protocol stack and supports flexible deployment architectures ranging from monolithic all-in-one gNB deployments to fully disaggregated network functions.

**Key Capabilities**

- **Full 3GPP Compliance**: Implements 5G NR Release 15/16 protocol stack (RRC, PDCP, RLC, MAC, PHY)
- **Flexible Deployment**: Supports monolithic, CU-DU split, and fully disaggregated CU-CP/CU-UP/DU architectures
- **Multi-Platform**: Runs on Ubuntu, Debian, RHEL, and ArchLinux with amd64 (x86-64) and arm64 architectures
- **Hardware Acceleration**: Supports DPDK for high-performance packet processing and SIMD optimizations (AVX2, AVX-512, NEON)
- **Production Features**: Includes E2 interface for RAN Intelligent Controller (RIC) integration, comprehensive logging, metrics collection, and remote management

The implementation follows the 3GPP functional split architecture with three primary logical nodes:
- **CU-CP** (`cu_cp_impl`): Control plane orchestrator managing RRC, NGAP (N2 to AMF), F1AP (to DU), and E1AP (to CU-UP)
- **CU-UP** (`cu_up_impl`): User plane forwarder handling PDCP, SDAP, GTP-U tunneling on N3 (to UPF) and F1-U (to DU)
- **DU** (`du_high_impl`): Distributed unit containing MAC scheduler, RLC, and interface to PHY layer

Sources: [apps/gnb/gnb.cpp:76-84](), [.gitlab/ci/build.yml:1-119](), [docker/Dockerfile:1-141]()

## Core Implementation Structure

srsRAN's architecture centers on three main implementation classes that provide RAN functionality:

**Primary Implementation Classes**

| Class | Location | Purpose |
|-------|----------|---------|
| `cu_cp_impl` | [lib/cu_cp/cu_cp_impl.cpp]() | CU-CP orchestrator managing UE contexts, DU connections, and mobility |
| `cu_up_impl` | [lib/cu_up/cu_up_impl.cpp]() | CU-UP managing PDU sessions and user plane tunneling |
| `du_high_impl` | DU implementation | MAC scheduling, RLC processing, and PHY coordination |

These implementations are instantiated by application-level "unit" wrappers (`o_cu_cp_application_unit`, `o_cu_up_application_unit`, `flexible_o_du_application_unit`) that handle configuration parsing, worker thread setup, and interface connections.

Sources: [lib/cu_cp/cu_cp_impl.cpp:70-102](), [lib/cu_up/cu_up_impl.cpp:77-84](), [apps/gnb/gnb.cpp:237-244]()

## Repository Structure

The codebase follows a clean separation between applications, libraries, and infrastructure:

**Top-Level Organization**

| Directory | Purpose | Key Contents |
|-----------|---------|--------------|
| `apps/` | Application entry points | `gnb/`, `cu/`, `du/`, `cu_cp/`, `cu_up/` binaries |
| `lib/` | Core protocol implementations | `cu_cp/`, `cu_up/`, `pdcp/`, `rlc/`, `scheduler/`, `ngap/` |
| `include/srsran/` | Public API headers | Interface definitions for all libraries |
| `tests/` | Unit and integration tests | Component-level test suites |
| `.gitlab/ci/` | CI/CD pipeline definitions | Build, test, and release automation |
| `docker/` | Container infrastructure | Dockerfiles, compose files, dependency scripts |

Sources: Directory structure analysis

## Application Architecture

The repository provides six application binaries that instantiate RAN components in different configurations:

**Application Entry Points and Component Instantiation**

```mermaid
graph TB
    subgraph apps["Application Layer (apps/)"]
        gnb["gnb.cpp::main()<br/>Co-located gNB"]
        cu["cu.cpp::main()<br/>Split CU"]
        du["du.cpp::main()<br/>Split DU"]
        cu_cp["cu_cp.cpp::main()<br/>Standalone CU-CP"]
        cu_up["cu_up.cpp::main()<br/>Standalone CU-UP"]
        du_low["du_low.cpp::main()<br/>PHY Split"]
    end
    
    subgraph units["Application Units (apps/units/)"]
        o_cu_cp["o_cu_cp_application_unit"]
        o_cu_up["o_cu_up_application_unit"]
        o_du["flexible_o_du_application_unit"]
    end
    
    subgraph lib_cucp["lib/cu_cp/"]
        cu_cp_impl["cu_cp_impl"]
        ue_manager["ue_manager_impl"]
        du_repo["du_processor_repository"]
        cuup_repo["cu_up_processor_repository"]
        ngap_repo["ngap_repository"]
    end
    
    subgraph lib_cuup["lib/cu_up/"]
        cu_up_impl["cu_up_impl"]
        cu_up_manager["cu_up_manager_impl"]
        ue_mgr_up["ue_manager (CU-UP)"]
        pdu_mgr["pdu_session_manager_impl"]
    end
    
    subgraph lib_du["lib/du/"]
        du_impl["du_high_impl"]
        mac_impl["mac_cell_processor"]
        sched_impl["scheduler_impl"]
        rlc_impl["rlc_tx_am_entity, rlc_rx_am_entity"]
    end
    
    subgraph services["Common Services"]
        workers["worker_manager<br/>(Thread pools)"]
        timers["timer_manager"]
        io["io_broker<br/>(epoll)"]
        metrics["metrics_manager"]
    end
    
    gnb --> o_cu_cp
    gnb --> o_cu_up
    gnb --> o_du
    
    cu --> o_cu_cp
    cu --> o_cu_up
    
    du --> o_du
    
    cu_cp --> o_cu_cp
    cu_up --> o_cu_up
    
    o_cu_cp --> cu_cp_impl
    o_cu_up --> cu_up_impl
    o_du --> du_impl
    
    cu_cp_impl --> ue_manager
    cu_cp_impl --> du_repo
    cu_cp_impl --> cuup_repo
    cu_cp_impl --> ngap_repo
    
    cu_up_impl --> cu_up_manager
    cu_up_manager --> ue_mgr_up
    ue_mgr_up --> pdu_mgr
    
    du_impl --> mac_impl
    du_impl --> sched_impl
    du_impl --> rlc_impl
    
    gnb --> workers
    gnb --> timers
    gnb --> io
    gnb --> metrics
```

Each application follows a common initialization pattern:
1. Parse configuration via CLI11 YAML parser ([apps/gnb/gnb_appconfig_cli11_schema.cpp:58-106]())
2. Instantiate `worker_manager` with CPU affinity configuration ([apps/services/worker_manager/worker_manager.cpp]())
3. Create application units that wrap core implementations
4. Connect units via local connectors (`f1c_local_connector`, `e1_local_connector`) or network gateways
5. Start operation controllers and enter main event loop

**Application Entry Point Implementations**

| Binary | Source File | Configuration Schema | Main Purpose |
|--------|-------------|---------------------|--------------|
| `gnb` | [apps/gnb/gnb.cpp]() | [apps/gnb/gnb_appconfig.h]() | Co-located CU-CP + CU-UP + DU (no SCTP between functions) |
| `srscu` | [apps/cu/cu.cpp]() | [apps/cu/cu_appconfig.h]() | Combined CU-CP + CU-UP (local E1, network F1/N2/N3) |
| `srsdu` | [apps/du/du.cpp]() | [apps/du/du_appconfig.h]() | Standalone DU (network F1-C and F1-U to CU) |
| `srscucp` | [apps/cu_cp/cu_cp.cpp]() | Defined in application unit | Standalone CU-CP (network E1, F1-C, N2) |
| `srscuup` | [apps/cu_up/cu_up.cpp]() | Defined in application unit | Standalone CU-UP (network E1, F1-U, N3) |

All applications follow a common initialization pattern visible in [apps/gnb/gnb.cpp:211-278]():
1. Parse YAML configuration using CLI11 framework
2. Validate configuration via application-specific validators
3. Initialize logging with configurable levels per component
4. Create `worker_manager` with CPU affinity and thread pool configuration
5. Instantiate application units wrapping core protocol implementations
6. Connect units via local connectors (co-located) or network gateways (split)
7. Start operation controllers and enter main event loop

Sources: [apps/gnb/gnb.cpp:211-581](), [apps/cu/cu.cpp:200-506](), [apps/du/du.cpp:165-447](), [apps/gnb/gnb_appconfig.h:52-75]()

## Component Implementation Details

**CU-CP Internal Structure (lib/cu_cp/cu_cp_impl.cpp)**

```mermaid
graph TB
    subgraph cu_cp_impl["cu_cp_impl"]
        cfg["cu_cp_configuration cfg"]
        ue_mng["ue_manager ue_mng"]
        du_db["du_processor_repository du_db"]
        cuup_db["cu_up_processor_repository cu_up_db"]
        ngap_db["ngap_repository ngap_db"]
        mobility["mobility_manager mobility_mng"]
        controller["cu_cp_controller controller"]
    end
    
    subgraph ue_manager_impl["ue_manager_impl"]
        ue_map["slotted_array<ue_index_t, cu_cp_ue>"]
        task_sched["ue_task_scheduler_impl"]
    end
    
    subgraph du_processor_impl["du_processor_impl"]
        f1ap_cu["f1ap_cu"]
        rrc_du_handler["rrc_du_adapters"]
        du_cfg_handler["du_configuration_handler"]
    end
    
    subgraph ngap_impl["ngap_impl"]
        ue_ctxt_list["ngap_ue_context_list"]
        conn_handler["ngap_connection_handler"]
        ev_handler["ngap_event_handler"]
    end
    
    cu_cp_impl --> ue_mng
    cu_cp_impl --> du_db
    cu_cp_impl --> cuup_db
    cu_cp_impl --> ngap_db
    cu_cp_impl --> mobility
    
    ue_mng --> ue_map
    ue_mng --> task_sched
    
    du_db --> du_processor_impl
    du_processor_impl --> f1ap_cu
    du_processor_impl --> rrc_du_handler
    
    ngap_db --> ngap_impl
    ngap_impl --> ue_ctxt_list
    ngap_impl --> conn_handler
```

The `cu_cp_impl` class at [lib/cu_cp/cu_cp_impl.cpp]() serves as the central orchestrator. It maintains repositories (`du_processor_repository`, `cu_up_processor_repository`, `ngap_repository`) of connected network functions. Each DU connection creates a `du_processor_impl` that manages F1AP communication and coordinates with RRC. The `ue_manager` tracks all UE contexts across DUs using a `slotted_array` and provides per-UE task serialization via `ue_task_scheduler_impl` to ensure thread-safe sequential processing of UE-related operations.

Sources: [lib/cu_cp/cu_cp_impl.cpp:70-124](), [lib/cu_cp/cu_cp_impl.h:64-267]()

**CU-UP Internal Structure (lib/cu_up/cu_up_impl.cpp)**

```mermaid
graph TB
    subgraph cu_up_impl["cu_up_impl"]
        e1ap_cuup["e1ap_cu_up"]
        ngu_demux["gtpu_demux (N3 GTP-U)"]
        f1u_demux["gtpu_demux (F1-U GTP-U)"]
        cu_up_mng["cu_up_manager_impl"]
        teid_pool["gtpu_teid_pool"]
    end
    
    subgraph cu_up_manager_impl["cu_up_manager_impl"]
        ue_db["slotted_array<ue_index_t, ue_context*>"]
        pdu_session_setup["handle_bearer_context_setup()"]
    end
    
    subgraph ue_context["ue_context"]
        pdu_sessions["pdu_session_manager_impl"]
        task_sched["fifo_async_task_scheduler"]
    end
    
    subgraph pdu_session_manager_impl["pdu_session_manager_impl"]
        session_map["std::map<pdu_session_id_t, pdu_session>"]
        drb_setup["setup_drb()"]
    end
    
    subgraph pdu_session["pdu_session"]
        sdap_entity["sdap_entity"]
        gtpu_ngu["gtpu_tunnel_ngu"]
        drb_map["std::map<drb_id_t, drb_context>"]
    end
    
    subgraph drb_context["drb_context"]
        pdcp_tx["pdcp_entity_tx"]
        pdcp_rx["pdcp_entity_rx"]
        f1u_bearer["f1u_bearer"]
        qos_flows["std::vector<qos_flow_context>"]
    end
    
    cu_up_impl --> e1ap_cuup
    cu_up_impl --> ngu_demux
    cu_up_impl --> f1u_demux
    cu_up_impl --> cu_up_mng
    cu_up_impl --> teid_pool
    
    cu_up_mng --> ue_db
    cu_up_mng --> pdu_session_setup
    
    ue_db --> ue_context
    ue_context --> pdu_sessions
    ue_context --> task_sched
    
    pdu_sessions --> session_map
    pdu_sessions --> drb_setup
    session_map --> pdu_session
    
    pdu_session --> sdap_entity
    pdu_session --> gtpu_ngu
    pdu_session --> drb_map
    
    drb_map --> drb_context
    drb_context --> pdcp_tx
    drb_context --> pdcp_rx
    drb_context --> f1u_bearer
    drb_context --> qos_flows
```

The `cu_up_impl` at [lib/cu_up/cu_up_impl.cpp:77-163]() instantiates a `cu_up_manager_impl` that maintains UE contexts in a `slotted_array`. Each `ue_context` contains a `pdu_session_manager_impl` that manages PDU sessions for that UE. The `pdu_session_manager_impl` creates DRB contexts as specified by E1AP bearer setup requests. Each DRB has separate TX and RX PDCP entities (`pdcp_entity_tx`, `pdcp_entity_rx`), an F1-U bearer for DU connectivity, and a mapping to QoS flows. The SDAP layer maps QoS flows to DRBs, while GTP-U tunnels on N3 connect to the UPF.

Sources: [lib/cu_up/cu_up_impl.cpp:77-163](), [apps/units/o_cu_up/o_cu_up_builder.cpp:63-142]()

## Protocol Stack Implementation

srsRAN implements the complete 3GPP NR protocol stack with separate control and user plane processing:

**Protocol Layer to Implementation Mapping**

| Protocol Layer | Control Plane | User Plane | Location |
|----------------|---------------|------------|----------|
| **NGAP** | `ngap_impl` | - | [lib/ngap/ngap_impl.cpp]() |
| **RRC** | `rrc_ue_impl` | - | lib/rrc/ |
| **SDAP** | - | `sdap_entity` | lib/sdap/ |
| **PDCP** | `pdcp_entity` (SRBs) | `pdcp_entity_tx/rx` (DRBs) | [lib/pdcp/]() |
| **RLC** | `rlc_entity` (SRBs) | `rlc_tx_am_entity`, `rlc_rx_am_entity` | [lib/rlc/]() |
| **MAC** | `mac_ctrl_configurator` | `mac_dl_processor`, `mac_ul_processor` | lib/mac/ |
| **Scheduler** | - | `scheduler_impl`, `ue_cell_grid_allocator` | lib/scheduler/ |

The control plane stack (NGAP, RRC, PDCP-C, RLC for SRBs) runs in the CU-CP, handling signaling and UE state management. The user plane stack (SDAP, PDCP-U, RLC for DRBs) runs in the CU-UP for data forwarding. The MAC and scheduler run in the DU, managing radio resources.

Key implementation patterns:
- **Adapter Pattern**: Protocol layers connect via adapter classes (e.g., `pdcp_tx_upper_control_notifier_adapter`)
- **Executor Assignment**: Each protocol entity has dedicated executors (DL, UL, control) for thread safety
- **Asynchronous Procedures**: Long-running operations use coroutines (`async_task<T>`) for non-blocking execution

Sources: [lib/cu_cp/cu_cp_impl.cpp:70-124](), [lib/cu_up/pdu_session_manager_impl.cpp:283-406](), [lib/ngap/ngap_impl.cpp:48-67]()

## Interface Connectors

Communication between CU-CP, CU-UP, and DU uses either local connectors (co-located) or network gateways (split):

**Local Connector Implementation**

```mermaid
graph LR
    subgraph gnb_app["gnb application"]
        f1c_conn["f1c_local_connector<br/>(apps/gnb/gnb.cpp:403-404)"]
        e1_conn["e1_local_connector<br/>(apps/gnb/gnb.cpp:405-406)"]
        f1u_conn["f1u_local_connector<br/>(apps/gnb/gnb.cpp:418)"]
    end
    
    subgraph cu_cp_side["CU-CP Side"]
        f1ap["f1ap_cu::get_f1c_handler()"]
        e1ap["e1ap_cu_cp::get_e1_handler()"]
    end
    
    subgraph cu_up_side["CU-UP Side"]
        e1ap_up["e1ap_cu_up"]
        f1u_gw_up["f1u_cu_up_gateway"]
    end
    
    subgraph du_side["DU Side"]
        f1c_du["f1ap_du"]
        f1u_gw_du["f1u_du_gateway"]
    end
    
    f1c_conn -->|"attach_cu_cp()"| f1ap
    f1c_conn -->|"handle_du_connection()"| f1c_du
    
    e1_conn -->|"attach_cu_cp()"| e1ap
    e1_conn -->|"attach_cu_up()"| e1ap_up
    
    f1u_conn -->|"get_f1u_cu_up_gateway()"| f1u_gw_up
    f1u_conn -->|"get_f1u_du_gateway()"| f1u_gw_du
```

When components are split, network gateways replace local connectors:
- **F1-C**: `f1c_connection_server` (SCTP) for control plane
- **F1-U**: `f1u_split_connector` with UDP/GTP-U tunneling  
- **E1**: `e1_connection_client` (SCTP)
- **N2**: `n2_connection_client` (SCTP for NGAP)
- **N3**: `ngu_gateway` (UDP/GTP-U for user plane)

Sources: [apps/gnb/gnb.cpp:403-418](), [apps/cu/cu.cpp:356-396](), [apps/du/du.cpp:266-323]()

## Key Functional Areas

### Control Plane Processing
The CU-CP (`cu_cp_impl`) handles RAN control functions including UE context management, mobility procedures, and session management. Key components include:

- **RRC Layer**: UE state management via `rrc_ue_impl` 
- **NGAP**: Core network interface via `ngap_impl`
- **F1AP**: DU interface management 
- **E1AP**: CU-UP coordination

### User Plane Processing  
The CU-UP (`cu_up_impl`) manages user data forwarding and session handling through:

- **PDU Session Manager**: `pdu_session_manager_impl` for session lifecycle
- **PDCP Layer**: Security and header compression via `pdcp_entity_tx/rx`
- **F1-U Interface**: DU data plane connectivity

### Radio Resource Management
The DU scheduler system (`scheduler_impl`) provides sophisticated resource allocation with:

- **UE Scheduling**: Per-UE resource allocation via `ue_scheduler_impl`
- **Grid Allocation**: Physical resource mapping via `ue_cell_grid_allocator` 
- **Policy Framework**: Pluggable scheduling algorithms (`time_rr`, `time_qos`)

### Worker Management
Centralized execution management via `worker_manager` provides:

- **Thread Pools**: Configurable worker pools with CPU affinity
- **Executor Mapping**: Component-specific execution contexts
- **Real-time Support**: Priority-based task scheduling

Sources: [lib/cu_cp/cu_cp_impl.cpp:70-100](), [lib/cu_up/cu_up_impl.cpp:75-79](), [apps/services/worker_manager/worker_manager.cpp:104-131]()

## Configuration and Management

The system provides comprehensive configuration management through:

- **CLI Schema**: YAML-based configuration via CLI11 integration
- **Application Configs**: Component-specific settings (`gnb_appconfig`, `cu_appconfig`, `du_appconfig`)
- **Validation Framework**: Configuration validators ensure system consistency
- **Metrics Collection**: Performance monitoring and reporting infrastructure

Remote control capabilities enable runtime management and monitoring through JSON interfaces and command-line tools.

Sources: [apps/gnb/gnb_appconfig.h:48-70](), [apps/gnb/gnb_appconfig_validators.cpp:42-57](), [apps/services/worker_manager/worker_manager_config.h]()

---


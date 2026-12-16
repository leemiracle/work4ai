# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [include/srsran/cu_cp/cu_cp.h](include/srsran/cu_cp/cu_cp.h)
- [include/srsran/cu_up/cu_up_manager.h](include/srsran/cu_up/cu_up_manager.h)
- [include/srsran/cu_up/cu_up_state.h](include/srsran/cu_up/cu_up_state.h)
- [include/srsran/e1ap/cu_up/e1ap_cu_up.h](include/srsran/e1ap/cu_up/e1ap_cu_up.h)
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
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp)
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h)
- [tests/unittests/cu_cp/test_helpers.h](tests/unittests/cu_cp/test_helpers.h)
- [tests/unittests/cu_up/cu_up_test.cpp](tests/unittests/cu_up/cu_up_test.cpp)
- [tests/unittests/cu_up/cu_up_test_helpers.h](tests/unittests/cu_up/cu_up_test_helpers.h)
- [tests/unittests/cu_up/pdu_session_manager_test.cpp](tests/unittests/cu_up/pdu_session_manager_test.cpp)
- [tests/unittests/cu_up/pdu_session_manager_test.h](tests/unittests/cu_up/pdu_session_manager_test.h)
- [tests/unittests/cu_up/ue_manager_test.cpp](tests/unittests/cu_up/ue_manager_test.cpp)
- [tests/unittests/e1ap/common/test_helpers.h](tests/unittests/e1ap/common/test_helpers.h)

</details>



## Purpose and Scope

This document describes the overall system architecture of the srsRAN_Project gNB implementation, focusing on the functional decomposition into CU-CP (Centralized Unit - Control Plane), CU-UP (Centralized Unit - User Plane), and DU (Distributed Unit) components, their internal structure, and how they interact through standardized 3GPP interfaces. 

For information about the different ways these components can be deployed (monolithic, split, or fully disaggregated), see [Deployment Modes](#1.2). For details about the protocol stack layers (NGAP, E1AP, F1AP, RRC, PDCP, RLC, MAC) and their implementations, see [Protocol Stack and Interfaces](#1.3).

## Functional Decomposition

The srsRAN gNB follows the 3GPP TS 38.401 functional split architecture, separating the gNB into three distinct functional entities that can be deployed independently or combined:

**Functional Component Decomposition**
```mermaid
graph TB
    subgraph "External 5G Network"
        AMF["AMF<br/>(Access and Mobility Function)"]
        UPF["UPF<br/>(User Plane Function)"]
    end
    
    subgraph "srsRAN gNB Implementation"
        subgraph "CU-CP [lib/cu_cp]"
            CUCP_IMPL["cu_cp_impl<br/>Main orchestrator"]
            NGAP_REPO["ngap_repository<br/>AMF connections"]
            DU_REPO["du_processor_repository<br/>DU connections"]
            CUUP_REPO["cu_up_processor_repository<br/>CU-UP connections"]
            UE_MGR["ue_manager_impl<br/>UE context storage"]
        end
        
        subgraph "CU-UP [lib/cu_up]"
            CUUP_IMPL["cu_up_impl<br/>Main orchestrator"]
            CUUP_MGR["cu_up_manager_impl<br/>UE management"]
            PDU_MGR["pdu_session_manager_impl<br/>Session handling"]
            NGU_MGR["ngu_session_manager_impl<br/>N3 sessions"]
        end
        
        subgraph "DU [lib/du_high, lib/mac, lib/scheduler]"
            DU_IMPL["du_processor_impl<br/>F1AP handler"]
            RRC_DU["rrc_du<br/>RRC for DU"]
            MAC_SCHED["mac_scheduler<br/>Resource allocation"]
            RLC["rlc<br/>Link control"]
        end
    end
    
    AMF -->|"N2 (NGAP)"| NGAP_REPO
    UPF -->|"N3 (GTP-U)"| NGU_MGR
    
    CUCP_IMPL --> NGAP_REPO
    CUCP_IMPL --> DU_REPO
    CUCP_IMPL --> CUUP_REPO
    CUCP_IMPL --> UE_MGR
    
    CUCP_IMPL -->|"E1 (E1AP)"| CUUP_IMPL
    CUCP_IMPL -->|"F1-C (F1AP)"| DU_IMPL
    
    CUUP_IMPL --> CUUP_MGR
    CUUP_MGR --> PDU_MGR
    CUUP_IMPL --> NGU_MGR
    
    CUUP_IMPL -->|"F1-U (GTP-U)"| RLC
    
    DU_IMPL --> RRC_DU
    DU_IMPL --> MAC_SCHED
    MAC_SCHED --> RLC
```

**Sources:** [lib/cu_cp/cu_cp_impl.h:64-268](), [lib/cu_up/cu_up_impl.h:1-100](), [lib/cu_cp/du_processor/du_processor_impl.h:43-100]()

The three components have distinct responsibilities:
- **CU-CP**: Handles control plane signaling, RRC procedures, UE context management, mobility, and session management
- **CU-UP**: Manages user plane data transfer, PDCP processing, QoS enforcement, and tunneling (N3, F1-U)
- **DU**: Performs MAC scheduling, RLC processing, and radio resource management

## CU-CP Architecture

The CU-CP is implemented in the `cu_cp_impl` class and follows a repository pattern for managing connections to external entities (AMFs, CU-UPs, DUs).

**CU-CP Internal Structure**
```mermaid
graph TB
    subgraph "cu_cp_impl [lib/cu_cp/cu_cp_impl.cpp]"
        CONTROLLER["cu_cp_controller<br/>Connection lifecycle mgmt"]
        
        subgraph "Entity Repositories"
            NGAP_DB["ngap_repository<br/>AMF connections by PLMN"]
            DU_DB["du_processor_repository<br/>DU processors by du_index"]
            CUUP_DB["cu_up_processor_repository<br/>CU-UP processors by cu_up_index"]
        end
        
        subgraph "UE Management"
            UE_MANAGER["ue_manager_impl<br/>Central UE registry"]
            UE_TASK_SCHED["ue_task_scheduler_impl<br/>Per-UE task queues"]
        end
        
        subgraph "Mobility & Measurement"
            MOBILITY_MGR["mobility_manager<br/>Handover coordination"]
            CELL_MEAS["cell_meas_manager<br/>Measurement configs"]
        end
        
        subgraph "Event Adapters"
            NGAP_ADAPTER["ngap_cu_cp_adapter<br/>NGAP→CU-CP events"]
            E1AP_ADAPTER["e1ap_cu_cp_adapter<br/>E1AP→CU-CP events"]
            DU_ADAPTER["du_processor_cu_cp_adapter<br/>DU→CU-CP events"]
        end
    end
    
    CONTROLLER --> NGAP_DB
    CONTROLLER --> DU_DB
    CONTROLLER --> CUUP_DB
    
    UE_MANAGER --> UE_TASK_SCHED
    
    NGAP_ADAPTER --> UE_MANAGER
    E1AP_ADAPTER --> UE_MANAGER
    DU_ADAPTER --> UE_MANAGER
    
    NGAP_ADAPTER --> MOBILITY_MGR
    DU_ADAPTER --> CELL_MEAS
```

**Sources:** [lib/cu_cp/cu_cp_impl.h:64-268](), [lib/cu_cp/cu_cp_impl.cpp:70-124]()

### Key CU-CP Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Main Orchestrator | `cu_cp_impl` | Implements all CU-CP handler interfaces and coordinates components |
| Controller | `cu_cp_controller` | Manages AMF/CU-UP/DU connection lifecycle and setup procedures |
| NGAP Repository | `ngap_repository` | Maintains one `ngap_interface` per connected AMF, indexed by PLMN |
| DU Repository | `du_processor_repository` | Manages `du_processor_impl` instances, one per connected DU |
| CU-UP Repository | `cu_up_processor_repository` | Manages `cu_up_processor_impl` instances per CU-UP |
| UE Manager | `ue_manager_impl` | Central registry mapping `ue_index_t` to `cu_cp_ue` objects |
| Mobility Manager | `mobility_manager` | Handles intra/inter-CU handover decision and execution |

**Sources:** [lib/cu_cp/cu_cp_impl.h:200-263](), [lib/cu_cp/ue_manager/ue_manager_impl.cpp:1-200]()

### DU Processor Architecture

Each connected DU is represented by a `du_processor_impl` instance that encapsulates F1AP and RRC-DU:

**DU Processor Structure**
```mermaid
graph TB
    subgraph "du_processor_impl [lib/cu_cp/du_processor]"
        F1AP["f1ap_cu<br/>F1AP protocol handler"]
        RRC_DU["rrc_du<br/>RRC message generation"]
        DU_CFG["du_configuration_manager<br/>Cell/UE config validation"]
        
        F1AP_NOTIF["f1ap_du_processor_adapter<br/>F1AP→DU events"]
        RRC_ADAPTERS["rrc_ue_f1ap_adapters<br/>Per-UE RRC→F1AP"]
    end
    
    F1AP --> F1AP_NOTIF
    F1AP_NOTIF --> DU_CFG
    
    RRC_DU --> RRC_ADAPTERS
    RRC_ADAPTERS --> F1AP
    
    F1AP_NOTIF -.on_ue_rrc_context_creation_request.-> RRC_DU
```

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.h:43-100](), [lib/cu_cp/du_processor/du_processor_impl.cpp:86-108]()

## CU-UP Architecture

The CU-UP manages user plane data flows through PDU sessions and DRBs, with a focus on PDCP processing and GTP-U tunneling.

**CU-UP Internal Structure**
```mermaid
graph TB
    subgraph "cu_up_impl [lib/cu_up/cu_up_impl.cpp]"
        E1AP["e1ap_cu_up<br/>E1AP protocol handler"]
        CUUP_MANAGER["cu_up_manager_impl<br/>Bearer context mgmt"]
        
        subgraph "UE Context Management"
            UE_MGR["ue_manager<br/>Map ue_index→ue_context"]
            UE_CTX["ue_context<br/>Per-UE state"]
            PDU_SESSION_MGR["pdu_session_manager_impl<br/>Session lifecycle"]
        end
        
        subgraph "GTP-U Infrastructure"
            NGU_DEMUX["gtpu_demux<br/>N3 packet demux by TEID"]
            NGU_SESSION["ngu_session_manager_impl<br/>N3 UDP sessions"]
            TEID_ALLOC["gtpu_teid_pool<br/>N3 & F1-U TEID allocation"]
        end
        
        E1AP_ADAPTER["e1ap_cu_up_manager_adapter<br/>E1AP→Manager events"]
    end
    
    E1AP --> E1AP_ADAPTER
    E1AP_ADAPTER --> CUUP_MANAGER
    
    CUUP_MANAGER --> UE_MGR
    UE_MGR --> UE_CTX
    UE_CTX --> PDU_SESSION_MGR
    
    PDU_SESSION_MGR --> NGU_DEMUX
    PDU_SESSION_MGR --> NGU_SESSION
    PDU_SESSION_MGR --> TEID_ALLOC
```

**Sources:** [lib/cu_up/cu_up_impl.h:1-100](), [lib/cu_up/cu_up_impl.cpp:77-164]()

### UE Context and PDU Session Structure

Each UE in the CU-UP is represented by a `ue_context` containing one or more PDU sessions:

**UE and PDU Session Hierarchy**
```mermaid
graph TB
    subgraph "ue_context [lib/cu_up/ue_context.h]"
        UE_EXEC["ue_executor_mapper<br/>DL/UL/Ctrl/Crypto executors"]
        PDU_MGR["pdu_session_manager_impl<br/>Session map"]
        UE_TIMER["ue_inactivity_timer"]
    end
    
    subgraph "pdu_session [lib/cu_up/pdu_session.h]"
        SDAP["sdap_entity<br/>QoS flow mapping"]
        GTPU_NGU["gtpu_tunnel_ngu<br/>N3 GTP-U tunnel"]
        DRB_MAP["drb_context map<br/>DRB ID → drb_context"]
    end
    
    subgraph "drb_context [lib/cu_up/pdu_session.h]"
        PDCP["pdcp_entity<br/>Security, reordering"]
        F1U_BEARER["f1u_bearer<br/>F1-U GTP-U tunnel"]
        QOS_FLOWS["qos_flow_context map<br/>QoS flow ID → context"]
    end
    
    PDU_MGR --> SDAP
    PDU_MGR --> GTPU_NGU
    PDU_MGR --> DRB_MAP
    
    DRB_MAP --> PDCP
    DRB_MAP --> F1U_BEARER
    DRB_MAP --> QOS_FLOWS
```

**Sources:** [lib/cu_up/ue_context.h:69-200](), [lib/cu_up/pdu_session_manager_impl.h:62-120](), [lib/cu_up/pdu_session.h:1-150]()

### Data Flow Through CU-UP

User plane packets traverse several layers with adapter objects connecting them:

| Layer | Implementation | Adapters |
|-------|----------------|----------|
| N3 Interface | `gtpu_tunnel_ngu` | `gtpu_to_sdap_adapter` connects GTP-U RX to SDAP |
| SDAP | `sdap_entity` | `sdap_to_gtpu_adapter` (DL), `sdap_to_pdcp_adapter` per QoS flow (UL) |
| PDCP | `pdcp_entity` | `pdcp_to_f1u_adapter` (DL), `pdcp_to_sdap_adapter` (UL) |
| F1-U Interface | `f1u_bearer` | `f1u_to_pdcp_adapter` connects F1-U RX to PDCP |

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:98-186](), [lib/cu_up/pdu_session.h:1-150]()

## Interface Architecture

Communication between components uses the adapter pattern extensively to decouple protocol handlers from orchestrators.

**Interface Connector Types**
```mermaid
graph LR
    subgraph "Local Connectors (In-Process)"
        E1_LOCAL["e1_local_connector<br/>[lib/e1ap/common/e1_local_connector.cpp]"]
        F1C_LOCAL["f1c_local_connector<br/>[lib/f1ap/common/f1c_local_connector.cpp]"]
        F1U_LOCAL["f1u_local_connector<br/>[lib/f1u/local_connector]"]
    end
    
    subgraph "Network Connectors (Inter-Process)"
        NGAP_CLIENT["n2_connection_client<br/>[lib/ngap/ngap_connection_client.cpp]"]
        F1C_SERVER["f1c_connection_server<br/>[lib/f1ap/cu_cp/f1c_network_server.cpp]"]
        F1U_UDP["f1u_cu_up_udp_gateway<br/>[lib/f1u/cu_up/split_connector]"]
        GTPU_GW["gtpu_gateway<br/>[lib/gtpu/gtpu_gateway_impl.cpp]"]
    end
    
    E1_LOCAL -.CU-CP↔CU-UP.-> E1_LOCAL
    F1C_LOCAL -.CU-CP↔DU.-> F1C_LOCAL
    F1U_LOCAL -.CU-UP↔DU.-> F1U_LOCAL
    
    NGAP_CLIENT -.SCTP.-> AMF_EXT["AMF"]
    F1C_SERVER -.SCTP.-> DU_EXT["External DU"]
    F1U_UDP -.UDP.-> DU_EXT
    GTPU_GW -.UDP.-> UPF_EXT["UPF"]
```

**Sources:** [apps/gnb/gnb.cpp:403-418](), [apps/cu/cu.cpp:356-392]()

### Adapter Pattern Usage

The codebase uses notifier/adapter pairs to translate between interface boundaries:

**Common Adapter Pattern**
```mermaid
graph LR
    PROTOCOL_HANDLER["Protocol Handler<br/>(e.g., f1ap_cu)"]
    ADAPTER["Notifier Adapter<br/>(e.g., f1ap_du_processor_adapter)"]
    ORCHESTRATOR["Orchestrator<br/>(e.g., du_processor_impl)"]
    
    PROTOCOL_HANDLER -->|"Calls interface methods"| ADAPTER
    ADAPTER -->|"Translates and forwards"| ORCHESTRATOR
    ORCHESTRATOR -->|"Returns via interface"| ADAPTER
    ADAPTER -->|"Returns result"| PROTOCOL_HANDLER
```

**Sources:** [lib/cu_cp/adapters/du_processor_adapters.h:34-98](), [lib/cu_cp/du_processor/du_processor_impl.cpp:47-84]()

### Key Adapter Implementations

| Adapter Class | Purpose | Source/Target |
|---------------|---------|---------------|
| `du_processor_cu_cp_adapter` | Forwards DU events to CU-CP handlers | `du_processor` → `cu_cp_impl` |
| `ngap_cu_cp_adapter` | Forwards NGAP events to CU-CP | `ngap_interface` → `cu_cp_impl` |
| `e1ap_cu_cp_adapter` | Forwards E1AP events to CU-CP | `e1ap_cu_cp` → `cu_cp_impl` |
| `e1ap_cu_up_manager_adapter` | Forwards E1AP events to CU-UP manager | `e1ap_cu_up` → `cu_up_manager_impl` |
| `rrc_ue_f1ap_adapter` | Forwards RRC PDUs to F1AP (per UE) | `rrc_ue` → `f1ap_cu` |

**Sources:** [lib/cu_cp/adapters/du_processor_adapters.h:34-98](), [lib/cu_cp/adapters/ngap_adapters.h:1-100](), [lib/cu_cp/adapters/e1ap_adapters.h:1-100]()

## Repository Pattern for Connection Management

The CU-CP uses repositories to manage multiple simultaneous connections to DUs, CU-UPs, and AMFs.

**Repository Architecture Pattern**
```mermaid
graph TB
    subgraph "du_processor_repository [lib/cu_cp/du_processor]"
        DU_MAP["std::map<br/>du_index_t → du_context"]
        DU_CFG_MGR["du_configuration_manager<br/>Validates cell configs"]
        
        DU_CTX1["du_context<br/>du_index=0"]
        DU_CTX2["du_context<br/>du_index=1"]
        
        DU_MAP --> DU_CTX1
        DU_MAP --> DU_CTX2
    end
    
    subgraph "du_context"
        DU_PROC["du_processor_impl<br/>F1AP + RRC-DU"]
        F1AP_TX["f1ap_tx_pdu_notifier<br/>To network"]
        DU_NOTIF["du_to_cu_cp_notifier<br/>Event adapter"]
    end
    
    DU_CTX1 --> DU_PROC
    DU_CTX1 --> F1AP_TX
    DU_CTX1 --> DU_NOTIF
```

**Sources:** [lib/cu_cp/du_processor/du_processor_repository.h:1-150](), [lib/cu_cp/du_processor/du_processor_repository.cpp:36-61]()

Similar patterns are used for:
- `ngap_repository`: Maps `amf_index_t` → `ngap_context` containing `ngap_interface`
- `cu_up_processor_repository`: Maps `cu_up_index_t` → `cu_up_processor_impl`

**Sources:** [lib/cu_cp/ngap_repository.cpp:1-200](), [lib/cu_cp/cu_up_processor/cu_up_processor_repository.cpp:1-200]()

## Application Layer Composition

The application layer composes the components based on deployment mode:

**Monolithic gNB Application Structure (apps/gnb/gnb.cpp)**
```mermaid
graph TB
    GNB_MAIN["main()<br/>Application entry point"]
    
    subgraph "Configuration & Workers"
        CLI11["CLI11 parsing<br/>YAML config"]
        WORKER_MGR["worker_manager<br/>Executor pools"]
        TIMERS["timer_manager<br/>Application timers"]
    end
    
    subgraph "Component Units"
        CUCP_UNIT["o_cu_cp_application_unit<br/>CU-CP factory"]
        CUUP_UNIT["o_cu_up_application_unit<br/>CU-UP factory"]
        DU_UNIT["flexible_o_du_application_unit<br/>DU factory"]
    end
    
    subgraph "Local Connectors"
        E1_CONN["e1_local_connector<br/>CU-CP ↔ CU-UP"]
        F1C_CONN["f1c_local_connector<br/>CU-CP ↔ DU"]
        F1U_CONN["f1u_local_connector<br/>CU-UP ↔ DU"]
    end
    
    subgraph "Component Instances"
        CUCP_OBJ["o_cu_cp object"]
        CUUP_OBJ["o_cu_up object"]
        DU_OBJ["du object"]
    end
    
    GNB_MAIN --> CLI11
    CLI11 --> WORKER_MGR
    WORKER_MGR --> TIMERS
    
    GNB_MAIN --> CUCP_UNIT
    GNB_MAIN --> CUUP_UNIT
    GNB_MAIN --> DU_UNIT
    
    CUCP_UNIT -->|create_o_cu_cp| CUCP_OBJ
    CUUP_UNIT -->|create_o_cu_up_unit| CUUP_OBJ
    DU_UNIT -->|create_flexible_o_du_unit| DU_OBJ
    
    CUCP_OBJ --> E1_CONN
    CUUP_OBJ --> E1_CONN
    CUCP_OBJ --> F1C_CONN
    DU_OBJ --> F1C_CONN
    CUUP_OBJ --> F1U_CONN
    DU_OBJ --> F1U_CONN
```

**Sources:** [apps/gnb/gnb.cpp:211-581](), [apps/gnb/gnb.cpp:403-418]()

The split CU application (`apps/cu/cu.cpp`) creates only CU-CP and CU-UP with network-based F1 connectors, while the DU application (`apps/du/du.cpp`) creates only the DU with F1 client connectors.

**Sources:** [apps/cu/cu.cpp:200-500](), [apps/du/du.cpp:165-450]()

## Asynchronous Task Scheduling

Components use asynchronous task schedulers for non-blocking operations:

| Scheduler Type | Class | Usage |
|----------------|-------|-------|
| Common tasks | `cu_cp_common_task_scheduler` (wraps `fifo_async_task_scheduler`) | CU-CP-wide async procedures |
| Per-UE tasks | `ue_task_scheduler_impl` | Serializes tasks for each UE |
| Main control loop | `fifo_async_task_scheduler` in `cu_up_impl` | CU-UP startup/shutdown |

**Sources:** [lib/cu_cp/cu_cp_impl.h:52-62](), [lib/cu_cp/ue_manager/ue_task_scheduler_impl.h:1-100](), [lib/cu_up/cu_up_impl.cpp:171-213]()

Asynchronous routines (e.g., `initial_context_setup_routine`, `pdu_session_resource_setup_routine`) are launched as coroutines that suspend/resume across component boundaries, enabling complex multi-step procedures while maintaining non-blocking execution.

**Sources:** [lib/cu_cp/routines/initial_context_setup_routine.cpp:1-100](), [lib/cu_cp/routines/pdu_session_resource_setup_routine.cpp:1-100]()

---

# Page: Deployment Modes

# Deployment Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document describes the six deployment modes supported by srsRAN Project, explaining how functional components (CU-CP, CU-UP, DU-high, DU-low) can be deployed either co-located or disaggregated across separate processes and network nodes. Each mode implements the same 3GPP protocol stack but uses different interface implementations (local in-process vs. network SCTP/UDP) to connect components.

For application configuration details, see [Application Configuration](#2.2). For protocol stack implementation, see [Protocol Stack Overview](#1.3). For system architecture fundamentals, see [System Architecture](#1.1).

---

## Deployment Mode Overview

srsRAN Project supports six distinct deployment applications, each representing a different level of functional disaggregation:

| Application | Binary | Components | F1 Interface | E1 Interface | Primary Use Case |
|-------------|--------|------------|--------------|--------------|------------------|
| Co-located gNB | `gnb` | CU-CP + CU-UP + DU | Local | Local | Small cells, testing |
| Split CU | `cu` | CU-CP + CU-UP | N/A (DU external) | Local | Mid-size deployments |
| Standalone DU | `du` | DU-high + DU-low | F1-C/F1-U (SCTP/UDP) | N/A | Distributed RAN |
| Standalone CU-CP | `cu_cp` | CU-CP only | F1-C (SCTP) | E1 (SCTP) | Cloud RAN control plane |
| Standalone CU-UP | `cu_up` | CU-UP only | F1-U (UDP) | E1 (SCTP) | Cloud RAN user plane |
| DU-low PHY Split | `du_low` | DU-low (PHY) | N/A (DU-high external) | N/A | Split 7.x/8 PHY offload |

**Sources:** [apps/gnb/gnb.cpp:76-84](), [apps/cu/cu.cpp:77-84](), [apps/du/du.cpp:73-74](), [apps/cu_cp/cu_cp.cpp:64-70](), [apps/cu_up/cu_up.cpp:71-77](), [apps/du_low/du_low.cpp:61-62]()

---

## Deployment Architecture Diagram

```mermaid
graph TB
    subgraph Mode1["Mode 1: Co-located gNB (gnb)"]
        GNB_APP["gnb application"]
        GNB_CUCP["cu_cp_impl"]
        GNB_CUUP["cu_up_impl"]
        GNB_DU["du_impl"]
        
        GNB_APP --> GNB_CUCP
        GNB_APP --> GNB_CUUP
        GNB_APP --> GNB_DU
        GNB_CUCP -.F1-C local.-> GNB_DU
        GNB_CUCP -.E1 local.-> GNB_CUUP
        GNB_CUUP -.F1-U local.-> GNB_DU
    end
    
    subgraph Mode2["Mode 2: Split CU/DU (cu + du)"]
        CU_APP["cu application"]
        CU_CUCP["cu_cp_impl"]
        CU_CUUP["cu_up_impl"]
        
        DU_APP["du application"]
        DU_DU["du_impl"]
        
        CU_APP --> CU_CUCP
        CU_APP --> CU_CUUP
        CU_CUCP -.E1 local.-> CU_CUUP
        
        DU_APP --> DU_DU
        
        CU_CUCP -->|F1-C SCTP| DU_DU
        CU_CUUP -->|F1-U UDP/GTP-U| DU_DU
    end
    
    subgraph Mode3["Mode 3: Fully Disaggregated (cu_cp + cu_up + du)"]
        CUCP_APP["cu_cp application"]
        CUCP_CUCP["cu_cp_impl"]
        
        CUUP_APP["cu_up application"]
        CUUP_CUUP["cu_up_impl"]
        
        DU3_APP["du application"]
        DU3_DU["du_impl"]
        
        CUCP_APP --> CUCP_CUCP
        CUUP_APP --> CUUP_CUUP
        DU3_APP --> DU3_DU
        
        CUCP_CUCP -->|F1-C SCTP| DU3_DU
        CUCP_CUCP -->|E1 SCTP| CUUP_CUUP
        CUUP_CUUP -->|F1-U UDP/GTP-U| DU3_DU
    end
    
    subgraph Mode4["Mode 4: DU-low PHY Split"]
        DUHIGH["DU-high process"]
        DULOW_APP["du_low application"]
        DULOW_PHY["PHY layer"]
        
        DULOW_APP --> DULOW_PHY
        DUHIGH -->|Split 7.x/8| DULOW_PHY
    end
    
    AMF[5G Core AMF]
    UPF[5G Core UPF]
    
    GNB_CUCP -->|N2| AMF
    GNB_CUUP -->|N3| UPF
    
    CU_CUCP -->|N2| AMF
    CU_CUUP -->|N3| UPF
    
    CUCP_CUCP -->|N2| AMF
    CUUP_CUUP -->|N3| UPF
```

**Sources:** [apps/gnb/gnb.cpp:403-418](), [apps/cu/cu.cpp:357-396](), [apps/du/du.cpp:316-352](), [apps/cu_cp/cu_cp.cpp:298-317](), [apps/cu_up/cu_up.cpp:353-364]()

---

## Mode 1: Co-located gNB (`gnb`)

### Description

The co-located gNB application combines all functional components (CU-CP, CU-UP, DU-high, DU-low) in a single process. This mode uses **local connectors** for F1 and E1 interfaces, avoiding network protocol overhead while maintaining logical separation between functional blocks.

### Implementation Details

**Application Entry Point:** [apps/gnb/gnb.cpp:211-581]()

**Interface Implementations:**
- **F1-C:** `f1c_local_connector` created at [apps/gnb/gnb.cpp:403-404]()
- **E1:** `e1_local_connector` created at [apps/gnb/gnb.cpp:405-406]()
- **F1-U:** `f1u_local_connector` created at [apps/gnb/gnb.cpp:418]()

**Component Creation:**
```
gnb application
├── o_cu_cp_application_unit (line 237)
│   └── cu_cp_impl (line 461-462)
├── o_cu_up_application_unit (line 240)
│   └── cu_up_impl (line 478)
└── flexible_o_du_application_unit (line 243)
    └── du instance (line 493-495)
```

**Key Code Paths:**
1. Local connector setup: [apps/gnb/gnb.cpp:403-418]()
2. CU-CP creation: [apps/gnb/gnb.cpp:452-465]()
3. CU-UP creation: [apps/gnb/gnb.cpp:467-481]()
4. DU creation: [apps/gnb/gnb.cpp:483-499]()
5. Interface attachment: [apps/gnb/gnb.cpp:529-541]()

### Configuration

**Primary Configuration File:** Uses `gnb_appconfig` defined in [apps/gnb/gnb_appconfig.h:52-75]()

**Key Settings:**
- gNB ID and node name (lines 62-64)
- Logger, buffer pool, execution affinity (inherited from base configs)
- HAL configuration for DPDK support (line 70)
- No F1/E1 network addresses required

### Network Interfaces

**External Interfaces Only:**
- **N2 (NGAP):** SCTP to AMF via `ngap_impl`
- **N3 (GTP-U):** UDP to UPF via `gtpu_gateway`
- **E2:** Optional connection to RIC

**Internal Interfaces:**
- All F1 and E1 communication via local function calls

**Sources:** [apps/gnb/gnb.cpp:79-84](), [apps/gnb/gnb.cpp:403-418](), [apps/gnb/gnb_appconfig.h:52-75]()

---

## Mode 2: Split CU/DU (`cu` + `du`)

### Description

This mode separates the DU from a combined CU (containing both CU-CP and CU-UP) across process boundaries. The CU maintains a local E1 connection internally while exposing F1 interfaces to external DUs over the network.

### CU Application (`cu`)

**Application Entry Point:** [apps/cu/cu.cpp:200-523]()

**Interface Implementations:**
- **F1-C Server:** `f1c_gateway_server` at [apps/cu/cu.cpp:357-364]()
- **E1:** `e1_local_connector` at [apps/cu/cu.cpp:395-396]() (internal)
- **F1-U Gateway:** `f1u_split_connector` at [apps/cu/cu.cpp:368-392]()

**Network Configuration:**
- F1-C bind address: `cu_f1ap_appconfig.bind_addr` [apps/cu/cu_appconfig.h:40-43]()
- F1-U sockets: `f1u_sockets_appconfig` for multiple QoS flows
- Binds to F1AP_PORT (SCTP) for control plane
- Binds to configurable UDP port for user plane

### DU Application (`du`)

**Application Entry Point:** [apps/du/du.cpp:165-440]()

**Interface Implementations:**
- **F1-C Client:** `f1c_connection_client` at [apps/du/du.cpp:316-321]()
- **F1-U Gateway:** `f1u_split_connector` at [apps/du/du.cpp:325-352]()

**Network Configuration:**
- CU-CP address: `f1ap_appconfig.cu_cp_address` [apps/du/du_appconfig.h:41-46]()
- DU bind address: `f1ap_appconfig.bind_address`
- F1-U sockets: Multiple UDP gateways per QoS class [apps/du/du.cpp:333-348]()

### Interface Protocol Details

**F1-C (Control Plane):**
- Transport: SCTP with PPID=F1AP_PPID
- Configuration: [apps/cu/cu.cpp:357-361](), [apps/du/du.cpp:316-321]()
- Server in CU, client in DU

**F1-U (User Plane):**
- Transport: UDP with GTP-U encapsulation
- Supports per-QoS-flow socket mapping via `gtpu_gateway_maps`
- TEID-based demultiplexing via `gtpu_demux`
- Configuration includes pool thresholds and DSCP marking

**Sources:** [apps/cu/cu.cpp:77-84](), [apps/cu/cu.cpp:357-396](), [apps/du/du.cpp:73-74](), [apps/du/du.cpp:316-352](), [apps/cu/cu_appconfig.h:40-43](), [apps/du/du_appconfig.h:40-51]()

---

## Mode 3: Fully Disaggregated (`cu_cp` + `cu_up` + `du`)

### Description

Maximum disaggregation with CU-CP, CU-UP, and DU each running in separate processes. All three interfaces (F1-C, F1-U, E1) use network protocols.

### CU-CP Application (`cu_cp`)

**Application Entry Point:** [apps/cu_cp/cu_cp.cpp:166-421]()

**Interface Implementations:**
- **F1-C Server:** `f1c_gateway_server` at [apps/cu_cp/cu_cp.cpp:298-306]()
- **E1 Server:** `e1_gateway_server` at [apps/cu_cp/cu_cp.cpp:308-317]()
- **N2 Client:** NGAP to AMF

**Network Bindings:**
- F1-C: Binds to F1AP_PORT on configurable address
- E1: Binds to E1AP_PORT on configurable address
- Both use SCTP transport

### CU-UP Application (`cu_up`)

**Application Entry Point:** [apps/cu_up/cu_up.cpp:185-442]()

**Interface Implementations:**
- **E1 Client:** `e1_gateway_client` at [apps/cu_up/cu_up.cpp:353-364]()
- **F1-U Gateway:** `f1u_split_connector` at [apps/cu_up/cu_up.cpp:325-351]()
- **N3 Gateway:** GTP-U to UPF

**Connection Configuration:**
- E1: Connects to CU-CP at `e1ap_cfg.cu_cp_address` [apps/cu_up/cu_up.cpp:358]()
- F1-U: Multiple UDP sockets per QoS flow
- N3: UDP GTP-U gateway to core network

### Interface Coordination

```mermaid
sequenceDiagram
    participant DU as "du application"
    participant CUCP as "cu_cp application"
    participant CUUP as "cu_up application"
    participant AMF as "5G Core AMF"
    
    Note over DU,CUCP: F1 Setup
    DU->>CUCP: F1 Setup Request (SCTP)
    CUCP->>DU: F1 Setup Response
    
    Note over CUCP,CUUP: E1 Setup
    CUUP->>CUCP: E1 Setup Request (SCTP)
    CUCP->>CUUP: E1 Setup Response
    
    Note over CUCP,AMF: N2 Setup
    CUCP->>AMF: NG Setup Request (SCTP)
    AMF->>CUCP: NG Setup Response
    
    Note over DU,CUUP: PDU Session Establishment
    CUCP->>CUUP: Bearer Context Setup (E1AP)
    CUUP->>CUCP: Bearer Context Setup Response
    CUCP->>DU: UE Context Setup (F1AP)
    DU->>CUCP: UE Context Setup Response
    
    Note over DU,CUUP: User Plane Data
    DU->>CUUP: UL data (F1-U/GTP-U/UDP)
    CUUP->>DU: DL data (F1-U/GTP-U/UDP)
```

**Sources:** [apps/cu_cp/cu_cp.cpp:64-70](), [apps/cu_cp/cu_cp.cpp:298-317](), [apps/cu_up/cu_up.cpp:71-77](), [apps/cu_up/cu_up.cpp:353-364]()

---

## Mode 4: DU-low PHY Split (`du_low`)

### Description

This mode implements a split between DU-high (MAC/RLC layers) and DU-low (PHY layer), corresponding to 3GPP split options 7.x or 8. The `du_low` application runs the physical layer processing while DU-high runs in a separate process or as part of a higher-level deployment.

### Implementation Details

**Application Entry Point:** [apps/du_low/du_low.cpp:140-333]()

**Component Creation:**
- Application unit: `split6_o_du_low_application_unit_impl` created at [apps/du_low/du_low.cpp:166]()
- Creates DU-low instance at [apps/du_low/du_low.cpp:294-295]()
- Uses worker manager for PHY executors [apps/du_low/du_low.cpp:264-270]()

**Configuration:**
- Uses `du_low_appconfig` defined in [apps/du_low/du_low_appconfig.h:50-67]()
- Minimal configuration: logging, tracing, worker affinity, metrics
- No F1 or network interface configuration (handled by DU-high)

### PHY Split Interface

The split interface between DU-high and DU-low is implementation-specific and not exposed through network protocols in the current codebase. The `du_low` application focuses on:

- **PHY Layer Processing:** Channel coding, modulation, resource mapping
- **Worker Management:** CPU affinity and real-time scheduling for PHY tasks
- **DPDK Support:** Hardware acceleration when available [apps/du_low/du_low.cpp:244-251]()

### Use Cases

- **Separate PHY Hardware:** Offload PHY to specialized hardware (FPGA, GPU)
- **Real-time Isolation:** Run PHY with strict timing in dedicated process
- **Resource Optimization:** Different CPU/memory requirements for MAC vs PHY

**Sources:** [apps/du_low/du_low.cpp:61-62](), [apps/du_low/du_low.cpp:166](), [apps/du_low/du_low.cpp:244-295](), [apps/du_low/du_low_appconfig.h:50-67]()

---

## Interface Implementation Mapping

### Local vs Network Interfaces

The following table shows how each interface is implemented across deployment modes:

| Interface | gnb | cu | du | cu_cp | cu_up |
|-----------|-----|----|----|-------|-------|
| **F1-C** | `f1c_local_connector` | `f1c_gateway_server` | `f1c_connection_client` | `f1c_gateway_server` | N/A |
| **E1** | `e1_local_connector` | `e1_local_connector` | N/A | `e1_gateway_server` | `e1_gateway_client` |
| **F1-U** | `f1u_local_connector` | `f1u_split_connector` | `f1u_split_connector` | N/A | `f1u_split_connector` |

### Connector Factory Functions

```mermaid
graph LR
    subgraph "F1-C Factories"
        F1C_LOCAL["create_f1c_local_connector()"]
        F1C_SERVER["create_f1c_gateway_server()"]
        F1C_CLIENT["create_f1c_client_gateway()"]
    end
    
    subgraph "E1 Factories"
        E1_LOCAL["create_e1_local_connector()"]
        E1_SERVER["create_e1_gateway_server()"]
        E1_CLIENT["create_e1_gateway_client()"]
    end
    
    subgraph "F1-U Factories"
        F1U_LOCAL["f1u_local_connector()"]
        F1U_DU["create_split_f1u_gw() (DU)"]
        F1U_CU["create_split_f1u_gw() (CU-UP)"]
    end
    
    GNB["gnb app"] --> F1C_LOCAL
    GNB --> E1_LOCAL
    GNB --> F1U_LOCAL
    
    CU["cu app"] --> F1C_SERVER
    CU --> E1_LOCAL
    CU --> F1U_CU
    
    DU["du app"] --> F1C_CLIENT
    DU --> F1U_DU
    
    CUCP["cu_cp app"] --> F1C_SERVER
    CUCP --> E1_SERVER
    
    CUUP["cu_up app"] --> E1_CLIENT
    CUUP --> F1U_CU
```

**Sources:** [apps/gnb/gnb.cpp:403-418](), [apps/cu/cu.cpp:357-396](), [apps/du/du.cpp:316-352](), [apps/cu_cp/cu_cp.cpp:298-317](), [apps/cu_up/cu_up.cpp:353-364]()

---

## Configuration Autoderivation

Each deployment mode includes configuration autoderivation logic that sets reasonable defaults based on the deployment topology:

### gnb Autoderivation

**Function:** `autoderive_gnb_parameters_after_parsing()` [apps/gnb/gnb_appconfig_cli11_schema.cpp:108-113]()

**Key Logic:**
- HAL configuration management [apps/gnb/gnb_appconfig_cli11_schema.cpp:110-112]()
- Slice configuration from DU cells [apps/gnb/gnb.cpp:180-199]()
- Supported TAs from DU cells when `--no-core` or testmode [apps/gnb/gnb.cpp:256-265]()
- CU-UP NGU socket from AMF address if not configured [apps/gnb/gnb_appconfig_translators.cpp:201-209]()

### cu Autoderivation

**Function:** `autoderive_cu_up_parameters_after_parsing()` [apps/cu/cu.cpp:183-198]()

**Key Logic:**
- Sets CU-UP NGU socket from CU-CP AMF bind address [apps/cu/cu.cpp:188-192]()
- Creates default F1-U socket if none configured [apps/cu/cu.cpp:194-197]()

### du Autoderivation

**Function:** `autoderive_du_parameters_after_parsing()` [apps/du/du_appconfig_cli11_schema.cpp:127-134]()

**Key Logic:**
- HAL configuration management [apps/du/du_appconfig_cli11_schema.cpp:129-131]()
- Default F1-U socket configuration [apps/du/du_appconfig_cli11_schema.cpp:118-125]()

### cu_up Autoderivation

**Function:** `autoderive_cu_up_parameters_after_parsing()` [apps/cu_up/cu_up.cpp:171-183]()

**Key Logic:**
- Default NGU socket if none provided [apps/cu_up/cu_up.cpp:174-177]()
- Default F1-U socket if none provided [apps/cu_up/cu_up.cpp:179-182]()

**Sources:** [apps/gnb/gnb_appconfig_cli11_schema.cpp:108-137](), [apps/cu/cu.cpp:183-198](), [apps/du/du_appconfig_cli11_schema.cpp:118-134](), [apps/cu_up/cu_up.cpp:171-183]()

---

## Deployment Selection Criteria

### Co-located gNB (`gnb`)

**Advantages:**
- Lowest latency (no network overhead)
- Simplest configuration (no interface addresses)
- Single process management
- Ideal for testing and development

**Disadvantages:**
- No component-level scaling
- All components share resources
- Limited fault isolation

**Use Cases:** Small cells, testing, development environments, embedded deployments

### Split CU/DU (`cu` + `du`)

**Advantages:**
- Centralized control plane management
- DU can be lightweight (no CU logic)
- Moderate complexity

**Disadvantages:**
- CU-CP and CU-UP cannot scale independently
- E1 still internal to CU process

**Use Cases:** Mid-size deployments, regional data centers with distributed cell sites

### Fully Disaggregated (`cu_cp` + `cu_up` + `du`)

**Advantages:**
- Independent scaling of control and user planes
- Maximum flexibility in resource allocation
- Fault isolation between components
- Cloud-native deployment support

**Disadvantages:**
- Most complex configuration
- Network latency between components
- Requires coordination across three processes

**Use Cases:** Cloud RAN deployments, large-scale operators, NFV/containerized environments

### DU-low PHY Split (`du_low`)

**Advantages:**
- PHY offload to specialized hardware
- Real-time isolation for PHY processing
- Independent PHY scaling

**Disadvantages:**
- Split interface overhead
- Requires careful timing coordination
- Additional deployment complexity

**Use Cases:** Hardware acceleration, FPGA-based PHY, real-time requirements

**Sources:** [apps/gnb/gnb.cpp:79-84](), [apps/cu/cu.cpp:77-84](), [apps/cu_cp/cu_cp.cpp:64-70](), [apps/cu_up/cu_up.cpp:71-77](), [apps/du_low/du_low.cpp:61-62]()

---

## Application Binary Locations

All deployment mode binaries are built from the `apps/` directory:

| Binary | Source Directory | CMake Target |
|--------|-----------------|--------------|
| `gnb` | `apps/gnb/` | `gnb` |
| `cu` | `apps/cu/` | `cu` |
| `du` | `apps/du/` | `du` |
| `cu_cp` | `apps/cu_cp/` | `cu_cp` |
| `cu_up` | `apps/cu_up/` | `cu_up` |
| `du_low` | `apps/du_low/` | `srsdu_low` [apps/du_low/CMakeLists.txt:43-48]() |

Each application directory contains:
- `<app>.cpp` - Main application entry point
- `<app>_appconfig.h` - Application-specific configuration structure
- `<app>_appconfig_cli11_schema.cpp` - CLI argument parsing
- `<app>_appconfig_validators.cpp` - Configuration validation
- `<app>_appconfig_translators.cpp` - Configuration translation to internal types
- `<app>_appconfig_yaml_writer.cpp` - YAML configuration output

**Sources:** [apps/gnb/gnb.cpp:1](), [apps/cu/cu.cpp:1](), [apps/du/du.cpp:1](), [apps/cu_cp/cu_cp.cpp:1](), [apps/cu_up/cu_up.cpp:1](), [apps/du_low/CMakeLists.txt:43-48]()

---

# Page: Protocol Stack and Interfaces

# Protocol Stack and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/cu_cp/cu_cp.h](include/srsran/cu_cp/cu_cp.h)
- [include/srsran/f1u/cu_up/f1u_rx_delivery_notifier.h](include/srsran/f1u/cu_up/f1u_rx_delivery_notifier.h)
- [include/srsran/pdcp/pdcp_factory.h](include/srsran/pdcp/pdcp_factory.h)
- [include/srsran/pdcp/pdcp_rx.h](include/srsran/pdcp/pdcp_rx.h)
- [include/srsran/pdcp/pdcp_tx.h](include/srsran/pdcp/pdcp_tx.h)
- [include/srsran/rlc/rlc_tx.h](include/srsran/rlc/rlc_tx.h)
- [include/srsran/security/ciphering.h](include/srsran/security/ciphering.h)
- [include/srsran/support/test_utils.h](include/srsran/support/test_utils.h)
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
- [lib/cu_up/adapters/f1u_adapters.h](lib/cu_up/adapters/f1u_adapters.h)
- [lib/pdcp/pdcp_entity_impl.h](lib/pdcp/pdcp_entity_impl.h)
- [lib/pdcp/pdcp_entity_rx.cpp](lib/pdcp/pdcp_entity_rx.cpp)
- [lib/pdcp/pdcp_entity_rx.h](lib/pdcp/pdcp_entity_rx.h)
- [lib/pdcp/pdcp_entity_tx.cpp](lib/pdcp/pdcp_entity_tx.cpp)
- [lib/pdcp/pdcp_entity_tx.h](lib/pdcp/pdcp_entity_tx.h)
- [lib/pdcp/pdcp_entity_tx_rx_base.h](lib/pdcp/pdcp_entity_tx_rx_base.h)
- [lib/pdcp/pdcp_factory.cpp](lib/pdcp/pdcp_factory.cpp)
- [lib/pdcp/pdcp_pdu.h](lib/pdcp/pdcp_pdu.h)
- [lib/pdcp/pdcp_tx_window.cpp](lib/pdcp/pdcp_tx_window.cpp)
- [lib/pdcp/pdcp_tx_window.h](lib/pdcp/pdcp_tx_window.h)
- [lib/rlc/rlc_am_entity.h](lib/rlc/rlc_am_entity.h)
- [lib/rlc/rlc_am_pdu.cpp](lib/rlc/rlc_am_pdu.cpp)
- [lib/rlc/rlc_am_pdu.h](lib/rlc/rlc_am_pdu.h)
- [lib/rlc/rlc_base_entity.h](lib/rlc/rlc_base_entity.h)
- [lib/rlc/rlc_factory.cpp](lib/rlc/rlc_factory.cpp)
- [lib/rlc/rlc_rx_am_entity.cpp](lib/rlc/rlc_rx_am_entity.cpp)
- [lib/rlc/rlc_rx_am_entity.h](lib/rlc/rlc_rx_am_entity.h)
- [lib/rlc/rlc_rx_entity.h](lib/rlc/rlc_rx_entity.h)
- [lib/rlc/rlc_rx_tm_entity.cpp](lib/rlc/rlc_rx_tm_entity.cpp)
- [lib/rlc/rlc_rx_tm_entity.h](lib/rlc/rlc_rx_tm_entity.h)
- [lib/rlc/rlc_rx_um_entity.cpp](lib/rlc/rlc_rx_um_entity.cpp)
- [lib/rlc/rlc_rx_um_entity.h](lib/rlc/rlc_rx_um_entity.h)
- [lib/rlc/rlc_tm_entity.h](lib/rlc/rlc_tm_entity.h)
- [lib/rlc/rlc_tx_am_entity.cpp](lib/rlc/rlc_tx_am_entity.cpp)
- [lib/rlc/rlc_tx_am_entity.h](lib/rlc/rlc_tx_am_entity.h)
- [lib/rlc/rlc_tx_entity.h](lib/rlc/rlc_tx_entity.h)
- [lib/rlc/rlc_tx_tm_entity.cpp](lib/rlc/rlc_tx_tm_entity.cpp)
- [lib/rlc/rlc_tx_tm_entity.h](lib/rlc/rlc_tx_tm_entity.h)
- [lib/rlc/rlc_tx_um_entity.cpp](lib/rlc/rlc_tx_um_entity.cpp)
- [lib/rlc/rlc_tx_um_entity.h](lib/rlc/rlc_tx_um_entity.h)
- [lib/rlc/rlc_um_entity.h](lib/rlc/rlc_um_entity.h)
- [lib/rlc/rlc_um_pdu.h](lib/rlc/rlc_um_pdu.h)
- [tests/benchmarks/pdcp/pdcp_rx_benchmark.cpp](tests/benchmarks/pdcp/pdcp_rx_benchmark.cpp)
- [tests/benchmarks/pdcp/pdcp_tx_benchmark.cpp](tests/benchmarks/pdcp/pdcp_tx_benchmark.cpp)
- [tests/benchmarks/rlc/rlc_am_rx_benchmark.cpp](tests/benchmarks/rlc/rlc_am_rx_benchmark.cpp)
- [tests/benchmarks/rlc/rlc_handle_status_report.cpp](tests/benchmarks/rlc/rlc_handle_status_report.cpp)
- [tests/integrationtests/rlc/rlc_stress_test_f1.h](tests/integrationtests/rlc/rlc_stress_test_f1.h)
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp)
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h)
- [tests/unittests/cu_cp/test_helpers.h](tests/unittests/cu_cp/test_helpers.h)
- [tests/unittests/pdcp/pdcp_gen_helper.cpp](tests/unittests/pdcp/pdcp_gen_helper.cpp)
- [tests/unittests/pdcp/pdcp_rx_test_helpers.h](tests/unittests/pdcp/pdcp_rx_test_helpers.h)
- [tests/unittests/pdcp/pdcp_tx_empty_pool_test.cpp](tests/unittests/pdcp/pdcp_tx_empty_pool_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_reestablish_test.cpp](tests/unittests/pdcp/pdcp_tx_reestablish_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_status_report_test.cpp](tests/unittests/pdcp/pdcp_tx_status_report_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_test.cpp](tests/unittests/pdcp/pdcp_tx_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_test_helpers.h](tests/unittests/pdcp/pdcp_tx_test_helpers.h)
- [tests/unittests/rlc/rlc_am_pdu_test.cpp](tests/unittests/rlc/rlc_am_pdu_test.cpp)
- [tests/unittests/rlc/rlc_rx_am_test.cpp](tests/unittests/rlc/rlc_rx_am_test.cpp)
- [tests/unittests/rlc/rlc_rx_tm_test.cpp](tests/unittests/rlc/rlc_rx_tm_test.cpp)
- [tests/unittests/rlc/rlc_tx_am_test.cpp](tests/unittests/rlc/rlc_tx_am_test.cpp)
- [tests/unittests/rlc/rlc_tx_tm_test.cpp](tests/unittests/rlc/rlc_tx_tm_test.cpp)
- [tests/unittests/rlc/rlc_um_test.cpp](tests/unittests/rlc/rlc_um_test.cpp)

</details>



## Purpose and Scope

This page documents the 5G NR protocol stack implementation in srsRAN_Project, including the layered architecture of control plane and user plane protocols, their interfaces, and data flow patterns. The protocol stack spans from the 5G Core interfaces (N2, N3) down through RRC, PDCP, RLC, and MAC layers.

For deployment architecture and functional split options, see [System Architecture](#1.1). For control plane component details (CU-CP, NGAP, F1AP), see [Control Plane Components](#3). For user plane component details (CU-UP, PDCP, RLC), see [User Plane Components](#4). For MAC scheduling specifics, see [MAC Scheduler](#5).

## Protocol Stack Architecture

The srsRAN_Project implements the 3GPP-defined 5G NR protocol stack with clear separation between control plane and user plane processing paths. The architecture supports both monolithic and disaggregated deployments through well-defined inter-layer interfaces.

### Layer Organization

```mermaid
graph TB
    subgraph "5G Core Network"
        AMF["AMF<br/>(Access & Mobility)"]
        UPF["UPF<br/>(User Plane)"]
    end
    
    subgraph "CU-CP - Control Plane"
        NGAP["ngap_impl<br/>N2 Interface"]
        E1AP_CP["e1ap_cu_cp_impl<br/>E1 Interface"]
        F1AP_CP["f1ap_cu_impl<br/>F1-C Interface"]
        RRC["rrc_du_impl<br/>Radio Resource Control"]
    end
    
    subgraph "CU-UP - User Plane"
        GTPU_N3["gtpu_tunnel_ngu<br/>N3 GTP-U"]
        SDAP["sdap_entity_impl<br/>QoS Flow Mapping"]
        PDCP["pdcp_entity_tx/rx<br/>Security, Reordering"]
        GTPU_F1["gtpu_tunnel_nru<br/>F1-U GTP-U"]
    end
    
    subgraph "DU - Data Link & Scheduling"
        RLC["rlc_tx/rx_am_entity<br/>Segmentation, ARQ"]
        MAC["mac_dl/ul_processor<br/>Scheduling, HARQ"]
    end
    
    subgraph "PHY Layer"
        PHY["Physical Layer<br/>Modulation, Coding"]
    end
    
    AMF <-->|"N2<br/>NGAP Messages"| NGAP
    UPF <-->|"N3<br/>GTP-U Tunnels"| GTPU_N3
    
    NGAP --> RRC
    E1AP_CP <-->|"Bearer Context<br/>Management"| GTPU_N3
    F1AP_CP <-->|"RRC Container<br/>Transfer"| RRC
    
    GTPU_N3 --> SDAP
    SDAP --> PDCP
    PDCP <--> GTPU_F1
    
    GTPU_F1 --> RLC
    RLC --> MAC
    MAC --> PHY
    
    RRC -.Control.-> F1AP_CP
    RRC -.Control.-> E1AP_CP
```

**Sources:** [lib/cu_cp/cu_cp_impl.h:64-254](), [lib/cu_cp/cu_cp_impl.cpp:70-124](), [lib/pdcp/pdcp_entity_tx.h:109-336](), [lib/rlc/rlc_tx_am_entity.h:98-398]()

### Control Plane vs User Plane Separation

The implementation enforces strict separation between control and user plane processing:

| Aspect | Control Plane | User Plane |
|--------|--------------|------------|
| Primary Components | `cu_cp_impl`, `ngap_impl`, `f1ap_cu_impl`, `rrc_du_impl` | `cu_up_impl`, `pdcp_entity_tx/rx`, `rlc_tx/rx_am_entity` |
| Main Responsibilities | UE context management, mobility, session establishment | Data packet processing, QoS enforcement, security |
| Protocols | NGAP, E1AP, F1AP, RRC | GTP-U, SDAP, PDCP, RLC, MAC |
| Executor Isolation | `cu_cp_executor` | `ue_dl_executor`, `ue_ul_executor`, `crypto_executor` |
| State Management | UE context, security context, bearer configuration | TX/RX windows, sequence numbers, reordering buffers |

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:70-103](), [lib/pdcp/pdcp_entity_tx.cpp:35-119](), [lib/pdcp/pdcp_entity_rx.cpp:33-112]()

## Control Plane Protocols

### NGAP - N2 Interface to AMF

NGAP (NG Application Protocol) provides the interface between the CU-CP and the 5G Core AMF. The implementation is in the `ngap_impl` class and handles:

- **NG Setup:** Initial connection establishment with AMF [lib/cu_cp/cu_cp_impl.cpp:136-144]()
- **UE Context Management:** Initial context setup, modification, release procedures
- **PDU Session Management:** Session establishment, modification, and release signaling
- **Handover Signaling:** Handover preparation and execution messages
- **Paging:** UE paging across cells

Key procedures handled by `ngap_impl`:
- Initial Context Setup Request → `handle_new_initial_context_setup_request()` [lib/cu_cp/cu_cp_impl.cpp:614-641]()
- PDU Session Resource Setup → `handle_new_pdu_session_resource_setup_request()` [lib/cu_cp/cu_cp_impl.cpp:643-663]()
- UE Context Release Command → `handle_ue_context_release_command()` [lib/cu_cp/cu_cp_impl.cpp:574-589]()

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:172-175](), [lib/cu_cp/cu_cp_impl.h:77-133]()

### E1AP - E1 Interface Between CU-CP and CU-UP

E1AP manages bearer contexts between CU-CP and CU-UP in disaggregated deployments. The `e1ap_cu_cp_impl` class coordinates:

- **Bearer Context Setup:** Establishing user plane bearers for PDU sessions
- **Bearer Context Modification:** QoS flow addition/removal, security updates
- **Bearer Context Release:** Teardown of user plane resources

The E1AP adapter connects CU-CP control decisions to CU-UP data path configuration:
- `e1ap_cu_cp_adapter` [lib/cu_cp/adapters/e1ap_adapters.h]() bridges `cu_cp_impl` to E1AP message handlers
- Bearer context operations are invoked via `get_e1ap_bearer_context_manager()` interface

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:110](), [lib/cu_cp/cu_cp_impl.cpp:360-369](), [lib/cu_cp/cu_cp_impl.cpp:542-549]()

### F1AP - F1-C Interface Between CU-CP and DU

F1AP Control Plane (`f1ap_cu_impl`) manages the signaling interface between CU-CP and DU. Key responsibilities:

- **F1 Setup:** DU registration and capability exchange [lib/cu_cp/du_processor/du_processor_impl.cpp:110-184]()
- **UE Context Management:** Creation, modification, and release of F1AP UE contexts
- **RRC Message Transfer:** Transparent forwarding of RRC containers between RRC and UE

The `du_processor_impl` orchestrates F1AP operations:

```mermaid
graph LR
    subgraph "CU-CP"
        CUCP["cu_cp_impl"]
        DUP["du_processor_impl"]
        F1AP["f1ap_cu_impl"]
        RRC["rrc_du_impl"]
    end
    
    subgraph "DU"
        F1AP_DU["F1AP DU"]
    end
    
    CUCP --> DUP
    DUP --> F1AP
    DUP --> RRC
    F1AP <-->|"F1AP Messages"| F1AP_DU
    RRC -.->|"RRC Container"| F1AP
```

F1AP UE context operations include:
- UE Context Setup Request/Response: [lib/cu_cp/du_processor/du_processor_impl.cpp:186-273]()
- UE Context Modification: [lib/cu_cp/cu_cp_impl.cpp:395-412]()
- UE Context Release: [lib/cu_cp/du_processor/du_processor_impl.cpp:275-296]()

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:88-108](), [lib/cu_cp/cu_cp_impl.h:169](), [lib/cu_cp/adapters/du_processor_adapters.h:34-71]()

### RRC - Radio Resource Control

RRC (`rrc_du_impl`) provides radio configuration and manages UE state in the radio access network. The RRC layer interfaces with both F1AP (for message transport) and PDCP (for encryption and delivery).

RRC UE entity management:
- **RRC UE Creation:** `create_rrc_ue()` in [lib/cu_cp/du_processor/du_processor_impl.cpp:186-273]()
- **RRC Context Transfer:** Reestablishment procedures [lib/cu_cp/cu_cp_impl.cpp:290-352]()
- **Security Configuration:** AS security setup [lib/cu_cp/cu_cp_impl.cpp:354-370]()

Adapters connecting RRC to other layers:
- `rrc_ue_f1ap_adapter` [lib/cu_cp/du_processor/du_processor_impl.cpp:192-195](): RRC → F1AP message forwarding
- `rrc_ue_ngap_adapter` [lib/cu_cp/cu_cp_impl.cpp:285](): RRC → NGAP for NAS message delivery

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:186-273](), [lib/cu_cp/cu_cp_impl.cpp:290-352](), [lib/cu_cp/adapters/rrc_ue_adapters.h]()

## User Plane Protocols

### GTP-U - User Plane Tunneling

GTP-U provides IP-in-UDP tunneling for user plane data on two interfaces:
- **N3 Interface (NGU):** Between CU-UP and UPF via `gtpu_tunnel_ngu`
- **F1-U Interface (NRU):** Between CU-UP and DU via `gtpu_tunnel_nru`

Each GTP-U tunnel is identified by a TEID (Tunnel Endpoint Identifier) and encapsulates user plane PDUs:
- PDU Session data flows through N3 tunnels from UPF
- DRB data flows through F1-U tunnels to/from DU

GTP-U tunnels are established during bearer context setup procedures coordinated by E1AP.

**Sources:** Based on architectural diagrams and reference to GTP-U in [lib/cu_cp/cu_cp_impl.cpp:542-549]()

### SDAP - Service Data Adaptation Protocol

SDAP (`sdap_entity_impl`) maps QoS flows to DRBs (Data Radio Bearers). For each PDU session, SDAP:
- Associates QoS Flow IDs (QFIs) with specific DRBs
- Marks uplink packets with QFI for core network QoS handling
- Routes downlink packets to appropriate DRBs based on QFI

SDAP is a thin layer that primarily performs header manipulation and flow-to-bearer mapping as configured by the control plane.

**Sources:** Based on architectural references to SDAP in protocol stack diagrams

### PDCP - Packet Data Convergence Protocol

PDCP provides security, header compression, and in-sequence delivery. The implementation separates TX and RX entities:

#### PDCP TX Entity

The `pdcp_entity_tx` class [lib/pdcp/pdcp_entity_tx.h:109-336]() handles downlink transmission:

```mermaid
graph TB
    subgraph "PDCP TX Processing"
        SDU["handle_sdu()<br/>From upper layer"]
        WINDOW["tx_window<br/>Discard timers"]
        HEADER["write_data_pdu_header()<br/>Add PDCP SN"]
        CRYPTO["apply_security()<br/>crypto_executor"]
        REORDER["apply_reordering()<br/>In-order delivery"]
        LOWER["on_new_pdu()<br/>To RLC"]
    end
    
    SDU --> WINDOW
    WINDOW --> HEADER
    HEADER --> CRYPTO
    CRYPTO --> REORDER
    REORDER --> LOWER
```

Key TX features:
- **Security:** Ciphering and integrity protection via `apply_ciphering_and_integrity_protection()` [lib/pdcp/pdcp_entity_tx.cpp:604-651]()
- **Discard Timers:** Per-SDU timers for DRBs to prevent stale data [lib/pdcp/pdcp_entity_tx.cpp:271-296]()
- **TX Window:** Manages in-flight PDUs awaiting acknowledgment [lib/pdcp/pdcp_entity_tx.cpp:54]()
- **Parallel Crypto:** Multiple security engines for concurrent processing [lib/pdcp/pdcp_entity_tx.cpp:114-118]()
- **Reordering:** Ensures in-order delivery to lower layers after parallel security processing [lib/pdcp/pdcp_entity_tx.cpp:338-403]()

TX state variables [lib/pdcp/pdcp_entity_tx.h:46-89]():
- `tx_next`: COUNT value for next SDU
- `tx_trans_crypto`: Next COUNT awaiting crypto completion
- `tx_reord_crypto`: Trigger for crypto reordering timer
- `tx_trans`: Next COUNT awaiting transmission notification
- `tx_next_ack`: Lower edge of TX window (oldest unacknowledged PDU)

#### PDCP RX Entity

The `pdcp_entity_rx` class [lib/pdcp/pdcp_entity_rx.h:81-239]() handles uplink reception:

```mermaid
graph TB
    subgraph "PDCP RX Processing"
        PDU["handle_pdu()<br/>From RLC"]
        HEADER["read_data_pdu_header()<br/>Extract SN, COUNT"]
        CRYPTO["apply_security()<br/>crypto_executor"]
        RXWIN["rx_window<br/>Reordering buffer"]
        REORDER["apply_reordering()<br/>In-sequence delivery"]
        DELIV["deliver_all_consecutive_counts()<br/>To upper layer"]
    end
    
    PDU --> HEADER
    HEADER --> CRYPTO
    CRYPTO --> RXWIN
    RXWIN --> REORDER
    REORDER --> DELIV
```

Key RX features:
- **Security Verification:** Integrity check and deciphering [lib/pdcp/pdcp_entity_rx.cpp:342-399]()
- **COUNT Calculation:** HFN derivation from SN [lib/pdcp/pdcp_entity_rx.cpp:294-303]()
- **Reordering:** t-Reordering timer and RX window management [lib/pdcp/pdcp_entity_rx.cpp:401-469]()
- **In-Sequence Delivery:** `deliver_all_consecutive_counts()` [lib/pdcp/pdcp_entity_rx.cpp:494-512]()
- **Status Reporting:** For AM DRBs, compiles status reports [lib/pdcp/pdcp_entity_rx.cpp:550-596]()

RX state variables [lib/pdcp/pdcp_entity_rx.h:46-55]():
- `rx_next`: Next expected COUNT
- `rx_deliv`: First COUNT not yet delivered to upper layers
- `rx_reord`: COUNT that triggered t-Reordering

**Configuration Modes:**
- **SRB (Signaling Radio Bearer):** Always 12-bit SN, AM mode, mandatory integrity [lib/pdcp/pdcp_entity_tx.cpp:71-83]()
- **DRB (Data Radio Bearer):** 12-bit or 18-bit SN, AM or UM mode, optional header compression [lib/pdcp/pdcp_entity_tx.cpp:84-103]()

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:35-119](), [lib/pdcp/pdcp_entity_tx.h:46-336](), [lib/pdcp/pdcp_entity_rx.cpp:33-112](), [lib/pdcp/pdcp_entity_rx.h:46-239]()

### RLC - Radio Link Control

RLC provides segmentation, reassembly, and ARQ (Automatic Repeat Request). The implementation supports three modes:

#### RLC Acknowledged Mode (AM)

`rlc_tx_am_entity` and `rlc_rx_am_entity` provide reliable delivery with ARQ:

**TX AM Operations:**
- **Segmentation:** `build_first_sdu_segment()`, `build_continued_sdu_segment()` [lib/rlc/rlc_tx_am_entity.cpp:340-501]()
- **Status Report Processing:** `handle_status_pdu()` evaluates ACKs/NACKs [lib/rlc/rlc_tx_am_entity.cpp:643-823]()
- **Retransmission:** `build_retx_pdu()` rebuilds NACKed segments [lib/rlc/rlc_tx_am_entity.cpp:503-641]()
- **Polling:** `get_polling_bit()` requests status reports [lib/rlc/rlc_tx_am_entity.h:218-222]()

TX AM state variables [lib/rlc/rlc_tx_am_entity.h:69-96]():
- `tx_next_ack`: Lower edge of TX window (next ACK expected)
- `tx_next`: Next SN for new PDU
- `poll_sn`: SN that triggered last poll
- `pdu_without_poll`, `byte_without_poll`: Counters for poll triggering

**RX AM Operations:**
- **Reassembly:** `reassemble_sdu()` combines segments [lib/rlc/rlc_rx_am_entity.cpp:557-621]()
- **Status Generation:** `build_status_pdu()` creates ACK/NACK reports [lib/rlc/rlc_rx_am_entity.cpp:379-555]()
- **Gap Detection:** Identifies missing SNs for NACKs [lib/rlc/rlc_rx_am_entity.cpp:264-355]()

RX AM state variables [lib/rlc/rlc_rx_am_entity.h:66-86]():
- `rx_next`: Lower edge of RX window
- `rx_next_status_trigger`: SN that triggered t-Reassembly
- `rx_highest_status`: Highest SN for status reporting
- `rx_next_highest`: Highest received SN + 1

**Timers:**
- `t_poll_retransmit`: TX timer for status report requests [lib/rlc/rlc_tx_am_entity.h:138-141]()
- `t_reassembly`: RX timer for gap detection [lib/rlc/rlc_rx_am_entity.h:102-105]()
- `t_status_prohibit`: Limits status report frequency [lib/rlc/rlc_rx_am_entity.h:99-101]()

**Sources:** [lib/rlc/rlc_tx_am_entity.cpp:34-92](), [lib/rlc/rlc_tx_am_entity.h:69-398](), [lib/rlc/rlc_rx_am_entity.cpp:29-91](), [lib/rlc/rlc_rx_am_entity.h:64-251]()

#### RLC Unacknowledged Mode (UM)

`rlc_tx_um_entity` and `rlc_rx_um_entity` provide lower latency without ARQ:

**TX UM:** Simpler than AM, no retransmissions or status reports
- SDU segmentation based on grant size [lib/rlc/rlc_tx_um_entity.cpp:118-247]()
- Sequence number wrapping with modulo arithmetic
- No TX window (no ACKs to track)

**RX UM:** Reordering with t-Reassembly but no status reporting
- Out-of-order detection and buffering
- Automatic gap recovery via timer expiration

**Sources:** [lib/rlc/rlc_tx_um_entity.cpp:30-72](), [lib/rlc/rlc_tx_um_entity.h:1-180](), [lib/rlc/rlc_rx_um_entity.cpp](), [lib/rlc/rlc_rx_um_entity.h]()

#### RLC Transparent Mode (TM)

`rlc_tx_tm_entity` provides pass-through with no headers:
- Direct SDU-to-PDU mapping
- No segmentation or reassembly
- Used for specific signaling bearers

**Sources:** [lib/rlc/rlc_tx_tm_entity.h]()

### MAC - Medium Access Control

The MAC layer handles scheduling, HARQ (Hybrid ARQ), and multiplexing. MAC interacts with RLC for logical channel data and with the scheduler for resource allocation decisions. See [MAC Scheduler](#5) for detailed scheduling algorithms.

MAC responsibilities include:
- **Logical Channel Multiplexing:** Combining RLC PDUs from multiple bearers
- **HARQ Management:** Retransmissions at the physical layer
- **Buffer Status Reporting:** Informing the scheduler of pending data [lib/rlc/rlc_tx_am_entity.cpp:1035-1074]()

**Sources:** Based on architectural context and RLC-MAC interface in [lib/rlc/rlc_tx_am_entity.cpp:1035-1074]()

## Interface Definitions

### Upper Layer Interfaces

Protocol layers expose standardized interfaces to their upper layers:

**PDCP Upper Interface:**
- `pdcp_tx_upper_data_interface`: `handle_sdu()` for SDU transmission [lib/pdcp/pdcp_entity_tx.h:176]()
- `pdcp_tx_upper_control_interface`: `configure_security()`, `reestablish()`, `data_recovery()` [lib/pdcp/pdcp_entity_tx.h:106-233]()
- `pdcp_rx_upper_data_notifier`: `on_new_sdu()` callback to deliver received SDUs [lib/pdcp/pdcp_entity_rx.h:83-148]()
- `pdcp_rx_upper_control_notifier`: `on_integrity_failure()`, `on_protocol_failure()` [lib/pdcp/pdcp_entity_rx.cpp:350-379]()

**RLC Upper Interface:**
- `rlc_tx_upper_layer_data_notifier`: Notifies PDCP of transmission/delivery status [lib/rlc/rlc_tx_am_entity.h:173-176]()
  - `on_transmitted_sdu()`: Indicates SDU transmission started [lib/rlc/rlc_tx_am_entity.cpp:282-289]()
  - `on_delivered_sdu()`: Indicates successful delivery (AM mode) [lib/rlc/rlc_tx_am_entity.cpp:766-771]()
  - `on_retransmitted_sdu()`: Indicates PDCP retransmission [lib/rlc/rlc_tx_am_entity.cpp:279-280]()
- `rlc_rx_upper_layer_data_notifier`: `on_new_sdu()` delivers reassembled SDUs [lib/rlc/rlc_rx_am_entity.cpp:224-230]()

**Sources:** [lib/pdcp/pdcp_entity_tx.h:109-176](), [lib/pdcp/pdcp_entity_rx.h:83-168](), [lib/rlc/rlc_tx_am_entity.cpp:278-290]()

### Lower Layer Interfaces

**PDCP Lower Interface:**
- `pdcp_tx_lower_notifier`: `on_new_pdu()` sends PDCP PDUs to RLC [lib/pdcp/pdcp_entity_tx.cpp:458-472]()
- `pdcp_tx_lower_interface`: Receives transmission/delivery notifications from RLC [lib/pdcp/pdcp_entity_tx.h:178-182]()
  - `handle_transmit_notification()`: RLC transmitted the PDU [lib/pdcp/pdcp_entity_tx.cpp:827-835]()
  - `handle_delivery_notification()`: RLC successfully delivered PDU (AM) [lib/pdcp/pdcp_entity_tx.cpp:882-917]()

**RLC Lower Interface:**
- `rlc_tx_lower_layer_notifier`: `on_buffer_state_update()` reports pending data to MAC [lib/rlc/rlc_tx_am_entity.cpp:1035-1074]()
- `pull_pdu()`: MAC pulls RLC PDUs for transmission [lib/rlc/rlc_tx_am_entity.cpp:145-241]()

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:458-472](), [lib/pdcp/pdcp_entity_tx.cpp:827-917](), [lib/rlc/rlc_tx_am_entity.cpp:145-241]()

### Peer-to-Peer Interfaces

RLC AM entities communicate status via TX-RX interconnect:

```mermaid
graph LR
    subgraph "RLC TX AM"
        TX["rlc_tx_am_entity"]
        TX_STATUS["rlc_tx_am_status_handler"]
    end
    
    subgraph "RLC RX AM"
        RX["rlc_rx_am_entity"]
        RX_PROV["rlc_rx_am_status_provider"]
    end
    
    RX --> |"status_report_required()"| TX_STATUS
    RX --> |"get_status_pdu()"| TX_STATUS
    TX --> |"on_status_pdu()"| RX_PROV
```

- `rlc_rx_am_status_provider`: TX queries RX for status report availability [lib/rlc/rlc_tx_am_entity.h:200]()
- `rlc_tx_am_status_handler`: RX delivers status PDUs to TX [lib/rlc/rlc_tx_am_entity.h:212]()

PDCP TX-RX interconnect for AM DRBs:
- `pdcp_rx_status_provider`: TX queries RX for status reports [lib/pdcp/pdcp_entity_tx.h:171]()
- `pdcp_tx_status_handler`: RX delivers status to TX [lib/pdcp/pdcp_entity_rx.h:143]()

**Sources:** [lib/rlc/rlc_tx_am_entity.h:200-214](), [lib/pdcp/pdcp_entity_tx.h:171-172](), [lib/pdcp/pdcp_entity_rx.h:143]()

## Data Flow Paths

### Downlink Data Flow

Downlink user plane data traverses the stack from the 5G Core to the UE:

```mermaid
graph TB
    UPF["UPF<br/>IP Packets"]
    GTP_N3["GTP-U N3 Tunnel<br/>TEID-based routing"]
    SDAP["SDAP Entity<br/>QFI → DRB mapping"]
    PDCP_TX["PDCP TX Entity<br/>pdcp_entity_tx"]
    SEC["Security Engine Pool<br/>Cipher + Integrity"]
    GTP_F1["GTP-U F1-U Tunnel<br/>DRB → TEID"]
    RLC_TX["RLC TX Entity<br/>rlc_tx_am_entity"]
    SEGMENT["Segmentation<br/>build_new_pdu()"]
    MAC["MAC Scheduler<br/>pull_pdu()"]
    PHY["PHY Layer<br/>Physical transmission"]
    
    UPF -->|"IP PDU"| GTP_N3
    GTP_N3 -->|"Extract payload"| SDAP
    SDAP -->|"Select DRB<br/>add QFI"| PDCP_TX
    PDCP_TX -->|"Add PDCP SN<br/>handle_sdu()"| SEC
    SEC -->|"Encrypt + MAC<br/>apply_security()"| PDCP_TX
    PDCP_TX -->|"PDCP PDU<br/>on_new_pdu()"| GTP_F1
    GTP_F1 -->|"Extract payload"| RLC_TX
    RLC_TX -->|"Build RLC PDU<br/>Assign SN"| SEGMENT
    SEGMENT -->|"RLC PDU(s)"| MAC
    MAC -->|"TB Assembly"| PHY
    PHY -->|"Radio transmission"| UE["UE"]
```

Processing steps:
1. **UPF → GTP-U N3:** IP packets encapsulated in GTP-U with session-specific TEID
2. **SDAP:** Maps QFI to DRB, adds SDAP header if configured
3. **PDCP TX:** 
   - Assigns COUNT (TX_NEXT) [lib/pdcp/pdcp_entity_tx.cpp:263-268]()
   - Writes PDCP header [lib/pdcp/pdcp_entity_tx.cpp:306-315]()
   - Queues for crypto executor [lib/pdcp/pdcp_entity_tx.cpp:318-333]()
   - Security engine applies ciphering and integrity [lib/pdcp/pdcp_entity_tx.cpp:543-602]()
   - Reordering ensures in-order delivery [lib/pdcp/pdcp_entity_tx.cpp:338-403]()
4. **GTP-U F1-U:** Encapsulates PDCP PDU with DRB-specific TEID
5. **RLC TX:**
   - Reads from SDU queue [lib/rlc/rlc_tx_am_entity.cpp:258-267]()
   - Assigns RLC SN (TX_NEXT) [lib/rlc/rlc_tx_am_entity.cpp:268-275]()
   - Segments if needed [lib/rlc/rlc_tx_am_entity.cpp:293-337]()
   - Stores in TX window for retransmission [lib/rlc/rlc_tx_am_entity.cpp:268-275]()
6. **MAC:** Multiplexes logical channels, invokes `pull_pdu()` per grant [lib/rlc/rlc_tx_am_entity.cpp:145-241]()

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:185-336](), [lib/rlc/rlc_tx_am_entity.cpp:145-338]()

### Uplink Data Flow

Uplink follows the reverse path:

```mermaid
graph TB
    UE["UE"]
    PHY["PHY Layer<br/>Demodulation"]
    MAC["MAC Processor<br/>Demultiplexing"]
    RLC_RX["RLC RX Entity<br/>rlc_rx_am_entity"]
    REASSEM["Reassembly<br/>reassemble_sdu()"]
    GTP_F1["GTP-U F1-U<br/>Encapsulation"]
    PDCP_RX["PDCP RX Entity<br/>pdcp_entity_rx"]
    SEC_RX["Security Check<br/>Decipher + Verify"]
    SDAP_RX["SDAP<br/>Remove QFI"]
    GTP_N3["GTP-U N3<br/>Session tunnel"]
    UPF["UPF<br/>Route to DN"]
    
    UE -->|"Radio transmission"| PHY
    PHY -->|"Transport Block"| MAC
    MAC -->|"handle_pdu()<br/>Logical channel"| RLC_RX
    RLC_RX -->|"Buffer segments<br/>Update rx_window"| REASSEM
    REASSEM -->|"Complete SDU<br/>on_new_sdu()"| GTP_F1
    GTP_F1 -->|"PDCP PDU"| PDCP_RX
    PDCP_RX -->|"Extract SN<br/>Calc COUNT"| SEC_RX
    SEC_RX -->|"Verify + Decrypt<br/>apply_security()"| PDCP_RX
    PDCP_RX -->|"Reordering<br/>apply_reordering()"| SDAP_RX
    SDAP_RX -->|"IP packet"| GTP_N3
    GTP_N3 -->|"Tunnel to core"| UPF
```

Processing steps:
1. **PHY → MAC:** Physical layer delivers transport block to MAC
2. **MAC → RLC:** Demultiplexes by logical channel ID, calls `handle_pdu()` [lib/rlc/rlc_rx_am_entity.cpp:94-112]()
3. **RLC RX:**
   - Unpacks RLC header [lib/rlc/rlc_rx_am_entity.cpp:144-150]()
   - Checks if within RX window [lib/rlc/rlc_rx_am_entity.cpp:175-181]()
   - Handles full SDU or segment [lib/rlc/rlc_rx_am_entity.cpp:190-194]()
   - Reassembles when complete [lib/rlc/rlc_rx_am_entity.cpp:218-232]()
   - Updates state and generates status reports [lib/rlc/rlc_rx_am_entity.cpp:199-357]()
4. **GTP-U F1-U → PDCP RX:** Extracts PDCP PDU from tunnel
5. **PDCP RX:**
   - Reads PDCP header, extracts SN [lib/pdcp/pdcp_entity_rx.cpp:260-281]()
   - Calculates COUNT using HFN [lib/pdcp/pdcp_entity_rx.cpp:294-303]()
   - Queues for crypto executor [lib/pdcp/pdcp_entity_rx.cpp:328-339]()
   - Security engine verifies integrity and deciphers [lib/pdcp/pdcp_entity_rx.cpp:342-399]()
   - Stores in RX window [lib/pdcp/pdcp_entity_rx.cpp:428-431]()
   - Delivers in-order to upper layer [lib/pdcp/pdcp_entity_rx.cpp:445-465]()
6. **SDAP → GTP-U N3:** Removes SDAP header, encapsulates in session tunnel
7. **GTP-U N3 → UPF:** Delivers to core network

**Sources:** [lib/rlc/rlc_rx_am_entity.cpp:94-357](), [lib/pdcp/pdcp_entity_rx.cpp:168-469]()

### Control Plane Message Flow

RRC signaling (e.g., RRC Reconfiguration) follows a different path:

```mermaid
graph TB
    AMF["AMF"]
    NGAP["NGAP<br/>ngap_impl"]
    CUCP["CU-CP<br/>cu_cp_impl"]
    RRC["RRC<br/>rrc_du_impl"]
    F1AP["F1AP<br/>f1ap_cu_impl"]
    DU["DU F1AP"]
    
    AMF -->|"InitialContextSetupRequest<br/>NGAP"| NGAP
    NGAP -->|"handle_new_initial_context_setup_request()"| CUCP
    CUCP -->|"Security setup<br/>Bearer config"| RRC
    RRC -->|"RRCReconfiguration<br/>RRC container"| F1AP
    F1AP -->|"DLRRCMessageTransfer<br/>F1AP message"| DU
```

Key procedures:
- **Initial Context Setup:** [lib/cu_cp/cu_cp_impl.cpp:614-641]()
- **PDU Session Setup:** [lib/cu_cp/cu_cp_impl.cpp:643-663]()
- **RRC Reconfiguration:** Generated by RRC, wrapped in F1AP

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:614-663](), [lib/cu_cp/du_processor/du_processor_impl.cpp:186-273]()

## Executor and Threading Model

The protocol stack uses executor-based isolation to separate processing paths and ensure thread safety:

| Layer | Primary Executor | Purpose |
|-------|-----------------|---------|
| NGAP, F1AP, E1AP, RRC | `cu_cp_executor` | Control plane message handling |
| PDCP TX | `ue_dl_executor` | Downlink data path, per-UE isolation |
| PDCP RX | `ue_ul_executor` | Uplink data path, per-UE isolation |
| PDCP Security | `crypto_executor` | Parallel security processing |
| RLC (pcell operations) | `pcell_executor` | Per-cell scheduling and status handling |
| RLC (UE operations) | `ue_executor` | UE-specific RLC operations |

**PDCP Crypto Parallelization:**
- Multiple `security_engine_impl` instances in pool [lib/pdcp/pdcp_entity_tx.cpp:114-118]()
- Worker index determined by execution context [lib/pdcp/pdcp_entity_tx.cpp:607]()
- `pdcp_crypto_token` manages concurrent processing [lib/pdcp/pdcp_entity_tx.h:97-98]()

**RLC Executor Separation:**
- `pcell_executor`: Time-critical operations (pull_pdu, status handling) [lib/rlc/rlc_tx_am_entity.h:143-144]()
- `ue_executor`: UE management (SDU handling, metrics) [lib/rlc/rlc_tx_am_entity.h:144]()

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:35-56](), [lib/pdcp/pdcp_entity_rx.cpp:33-54](), [lib/rlc/rlc_tx_am_entity.cpp:34-69](), [lib/pdcp/pdcp_entity_tx.cpp:604-620]()

---

# Page: Applications and Configuration

# Applications and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document covers the application layer of srsRAN, focusing on the main application binaries, their configuration systems, and shared infrastructure services. It describes the application suite (gnb, cu, cu_cp, cu_up, du), the configuration framework using CLI11 and YAML, validation and auto-derivation mechanisms, and the worker management system that provides thread pools and executor mappings for all applications.

For information about how these applications are deployed in different network architectures, see [Deployment Modes](#1.2). For detailed information about the control plane components within these applications, see [Control Plane Components](#3). For user plane components, see [User Plane Components](#4). For scheduler system details, see [MAC Scheduler](#5).

## gNB Application Suite

srsRAN provides five main application binaries, each serving different deployment scenarios. All applications share a common architecture pattern but compose different functional units.

**Application Binaries and Their Composition**

```mermaid
graph TB
    subgraph "Application Binaries"
        GNB["gnb<br/>(apps/gnb/gnb.cpp)"]
        CU["cu<br/>(apps/cu/cu.cpp)"]
        CUCP["cu_cp<br/>(apps/cu_cp/cu_cp.cpp)"]
        CUUP["cu_up<br/>(apps/cu_up/cu_up.cpp)"]
        DU["du<br/>(apps/du/du.cpp)"]
    end
    
    subgraph "Application Units"
        CUCP_UNIT["o_cu_cp_application_unit"]
        CUUP_UNIT["o_cu_up_application_unit"]
        DU_UNIT["flexible_o_du_application_unit"]
    end
    
    subgraph "Configuration Types"
        GNB_CFG["gnb_appconfig"]
        CU_CFG["cu_appconfig"]
        CUCP_CFG["cu_cp_appconfig"]
        CUUP_CFG["cu_up_appconfig"]
        DU_CFG["du_appconfig"]
    end
    
    GNB --> CUCP_UNIT
    GNB --> CUUP_UNIT
    GNB --> DU_UNIT
    GNB --> GNB_CFG
    
    CU --> CUCP_UNIT
    CU --> CUUP_UNIT
    CU --> CU_CFG
    
    CUCP --> CUCP_UNIT
    CUCP --> CUCP_CFG
    
    CUUP --> CUUP_UNIT
    CUUP --> CUUP_CFG
    
    DU --> DU_UNIT
    DU --> DU_CFG
```

**Application Binary Characteristics**

| Application | Source File | Config Type | Application Units | Key Features |
|------------|-------------|-------------|-------------------|--------------|
| **gnb** | `apps/gnb/gnb.cpp` | `gnb_appconfig` | CU-CP, CU-UP, DU | Local F1/E1 connectors, shared timers |
| **cu** | `apps/cu/cu.cpp` | `cu_appconfig` | CU-CP, CU-UP | Local E1, network F1, F1-U/N3 gateways |
| **cu_cp** | `apps/cu_cp/cu_cp.cpp` | `cu_cp_appconfig` | CU-CP only | Network E1/F1 servers, NGAP client |
| **cu_up** | `apps/cu_up/cu_up.cpp` | `cu_up_appconfig` | CU-UP only | Network E1 client, F1-U/N3 gateways |
| **du** | `apps/du/du.cpp` | `du_appconfig` | DU only | F1-C/F1-U clients, E2 agent |

Sources: [apps/gnb/gnb.cpp:78-84](), [apps/cu/cu.cpp:76-84](), [apps/du/du.cpp:72-74](), [apps/cu_cp/cu_cp.cpp:64-70](), [apps/cu_up/cu_up.cpp:71-77](), [apps/gnb/gnb_appconfig.h:52-75](), [apps/cu/cu_appconfig.h:55-76](), [apps/du/du_appconfig.h:64-87]()

## Application Initialization and Lifecycle

### Common Application Initialization Pattern

All applications follow a standardized initialization sequence implemented in their `main()` functions:

**Application Startup Sequence**

```mermaid
graph TD
    START["main() Entry"] --> SETUP_HANDLERS["Setup Signal Handlers<br/>interrupt_signal_handler()<br/>cleanup_signal_handler()"]
    SETUP_HANDLERS --> BACKTRACE["Enable Backtrace<br/>enable_backtrace()"]
    BACKTRACE --> CLI_SETUP["Configure CLI11 Parser<br/>populate_cli11_generic_args()<br/>configure_cli11_with_*_schema()"]
    CLI_SETUP --> UNIT_REG["Register Application Units<br/>unit.on_parsing_configuration_registration()"]
    UNIT_REG --> PARSE["Parse Arguments<br/>CLI11_PARSE()"]
    PARSE --> AUTODERIVE["Auto-derive Parameters<br/>autoderive_*_parameters_after_parsing()"]
    AUTODERIVE --> VALIDATE["Validate Configuration<br/>validate_appconfig()<br/>unit.on_configuration_validation()"]
    VALIDATE --> INIT_LOG["Initialize Logging<br/>initialize_log()<br/>register_app_logs()"]
    INIT_LOG --> TRACER["Setup Tracer<br/>application_tracer.enable_tracer()"]
    TRACER --> BUFFER_POOL["Create Buffer Pool Manager<br/>buffer_pool_manager"]
    BUFFER_POOL --> CPU_CHECK["Validate CPU Features<br/>cpu_supports_included_features()"]
    CPU_CHECK --> TIMERS["Create Timer Manager<br/>timer_manager app_timers"]
    TIMERS --> WORKERS["Create Worker Manager<br/>worker_manager workers"]
    WORKERS --> IO_BROKER["Create IO Broker<br/>create_io_broker()"]
    IO_BROKER --> PCAPS["Initialize PCAPs<br/>create_*_pcaps()"]
    PCAPS --> GATEWAYS["Create Network Gateways<br/>F1-C, F1-U, E1, NGAP, etc."]
    GATEWAYS --> CREATE_UNITS["Create Application Units<br/>create_o_cu_cp()<br/>create_o_cu_up_unit()<br/>create_flexible_o_du_unit()"]
    CREATE_UNITS --> METRICS["Setup Metrics Manager<br/>metrics_manager"]
    METRICS --> START_UNITS["Start Units<br/>unit.get_operation_controller().start()"]
    START_UNITS --> RUNTIME["Main Loop<br/>while(is_app_running)"]
    
    RUNTIME --> INTERRUPT["Interrupt Received"]
    INTERRUPT --> STOP_METRICS["metrics_mngr.stop()"]
    STOP_METRICS --> STOP_UNITS["Stop Units<br/>unit.get_operation_controller().stop()"]
    STOP_UNITS --> EXIT["Application Exit"]
```

**Key Initialization Components:**

| Component | Class/Function | Purpose | Configuration |
|-----------|---------------|---------|---------------|
| Signal Handler | `interrupt_signal_handler()` | Graceful shutdown on SIGINT | Sets `is_app_running = false` |
| CLI Parser | `CLI::App` with `CLI11_PARSE()` | Command-line and YAML parsing | Uses `configure_cli11_with_*_schema()` |
| Logging | `srslog` with `initialize_log()` | Application logging | Configured via `logger_appconfig` |
| Buffer Pool | `buffer_pool_manager` | Byte buffer allocation | Configured via `buffer_pool_appconfig` |
| Worker Manager | `worker_manager` | Thread pool management | Configured via `worker_manager_config` |
| IO Broker | `io_broker` | Asynchronous I/O | Created with `create_io_broker()` |
| Timer Manager | `timer_manager` | Application timers | Used by all units |

Sources: [apps/gnb/gnb.cpp:211-563](), [apps/cu/cu.cpp:200-523](), [apps/du/du.cpp:165-440](), [apps/gnb/gnb.cpp:102-122](), [apps/gnb/gnb.cpp:226-273](), [apps/gnb/gnb.cpp:294-328]()

### Shutdown Sequence

Applications implement graceful shutdown through operation controllers:

```mermaid
graph TD
    SIGNAL["SIGINT/SIGTERM Received"] --> SET_FLAG["is_app_running = false"]
    SET_FLAG --> EXIT_LOOP["Exit Main Loop"]
    EXIT_LOOP --> STOP_METRICS["metrics_mngr.stop()"]
    STOP_METRICS --> STOP_REMOTE["remote_control_server.stop()"]
    STOP_REMOTE --> STOP_DU["du_inst.get_operation_controller().stop()"]
    STOP_DU --> STOP_CUUP["o_cuup_obj.unit.get_operation_controller().stop()"]
    STOP_CUUP --> STOP_CUCP["o_cucp_obj.get_operation_controller().stop()"]
    STOP_CUCP --> CLEANUP["RAII Cleanup<br/>Scope Guards<br/>Destructors"]
    CLEANUP --> FLUSH_LOG["srslog::flush()"]
    FLUSH_LOG --> RETURN["return 0"]
```

**Operation Controllers:**
- DU: `srs_du::du::get_operation_controller()`
- CU-CP: `srs_cu_cp::o_cu_cp::get_operation_controller()`
- CU-UP: `srs_cu_up::o_cu_up::get_operation_controller()`

Sources: [apps/gnb/gnb.cpp:560-580](), [apps/cu/cu.cpp:505-523](), [apps/du/du.cpp:426-440]()

## Application Configuration System

### Configuration Schema and Parsing

Applications use CLI11 for command-line and YAML configuration parsing. Each application defines its configuration schema through specialized schema functions:

**Configuration Schema Definition Flow**

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI_ARGS["Command Line Arguments"]
        YAML_FILES["YAML Configuration Files<br/>(-c config.yml)"]
    end
    
    subgraph "CLI11 Schema Registration"
        APP_SCHEMA["configure_cli11_with_*_appconfig_schema()<br/>- gnb: configure_cli11_with_gnb_appconfig_schema()<br/>- cu: configure_cli11_with_cu_appconfig_schema()<br/>- du: configure_cli11_with_du_appconfig_schema()"]
        
        UNIT_SCHEMA["unit.on_parsing_configuration_registration()<br/>- CU-CP schema<br/>- CU-UP schema<br/>- DU schema"]
    end
    
    subgraph "Configuration Objects"
        APP_CONFIG["Application Config<br/>gnb_appconfig<br/>cu_appconfig<br/>du_appconfig"]
        
        UNIT_CONFIG["Unit Configs<br/>o_cu_cp_unit_config<br/>o_cu_up_unit_config<br/>o_du_high_unit_config"]
    end
    
    CLI_ARGS --> APP_SCHEMA
    YAML_FILES --> APP_SCHEMA
    
    APP_SCHEMA --> APP_CONFIG
    UNIT_SCHEMA --> UNIT_CONFIG
    
    APP_CONFIG --> AUTODERIVE["Auto-derivation Callback"]
    UNIT_CONFIG --> AUTODERIVE
    
    AUTODERIVE --> VALIDATION["Validation Functions"]
```

**Configuration Structure Hierarchy:**

| Level | Configuration Type | Schema Function | Example Fields |
|-------|-------------------|-----------------|----------------|
| Application | `gnb_appconfig` | `configure_cli11_with_gnb_appconfig_schema()` | `gnb_id`, `ran_node_name`, `log_cfg` |
| Logging | `logger_appconfig` | `configure_cli11_with_logger_appconfig_schema()` | `filename`, `all_level`, `hex_max_size` |
| Workers | `expert_execution_appconfig` | `configure_cli11_with_worker_manager_appconfig_schema()` | `threads`, `affinities` |
| Metrics | `metrics_appconfig` | `configure_cli11_with_metrics_appconfig_schema()` | `rusage_config`, `autostart_stdout_metrics` |
| Buffer Pool | `buffer_pool_appconfig` | `configure_cli11_with_buffer_pool_appconfig_schema()` | `nof_segments`, `segment_size` |
| CU-CP Unit | `o_cu_cp_unit_config` | Unit's schema registration | `amf_config`, `supported_tas` |
| CU-UP Unit | `o_cu_up_unit_config` | Unit's schema registration | `ngu_cfg`, `qos` |
| DU Unit | `o_du_high_unit_config` | Unit's schema registration | `cells_cfg`, `pcaps` |

Sources: [apps/gnb/gnb_appconfig_cli11_schema.cpp:58-106](), [apps/cu/cu_appconfig_cli11_schema.cpp:41-70](), [apps/du/du_appconfig_cli11_schema.cpp:59-107](), [apps/gnb/gnb_appconfig.h:52-75]()

### Auto-derivation Mechanism

After parsing, applications invoke auto-derivation functions to compute dependent configuration values:

**Auto-derivation Function Call Chain**

```mermaid
graph TD
    CALLBACK["app.callback() Set During Schema Setup"] --> APP_AUTODERIVE["autoderive_*_parameters_after_parsing()"]
    
    APP_AUTODERIVE --> UNIT_AUTODERIVE["unit.on_configuration_parameters_autoderivation()"]
    
    subgraph "Auto-derivation Examples"
        SLICE_DERIVE["autoderive_slicing_args()<br/>Propagate DU slices to CU-CP"]
        
        TAS_DERIVE["autoderive_supported_tas_for_amf_from_du_cells()<br/>Generate AMF TAs from DU cells"]
        
        CUUP_DERIVE["autoderive_cu_up_parameters_after_parsing()<br/>Default UPF/F1-U configuration"]
        
        HAL_DERIVE["manage_hal_optional()<br/>Remove HAL config if not present"]
        
        F1U_DERIVE["configure_default_f1u()<br/>Default F1-U socket configuration"]
    end
    
    UNIT_AUTODERIVE --> SLICE_DERIVE
    UNIT_AUTODERIVE --> TAS_DERIVE
    UNIT_AUTODERIVE --> CUUP_DERIVE
    APP_AUTODERIVE --> HAL_DERIVE
    APP_AUTODERIVE --> F1U_DERIVE
```

**Key Auto-derivation Functions:**

| Function | Source | Purpose |
|----------|--------|---------|
| `autoderive_slicing_args()` | [apps/gnb/gnb.cpp:180-199]() | Ensure CU-CP knows about all DU cell slices |
| `autoderive_supported_tas_for_amf_from_du_cells()` | [apps/gnb/gnb_appconfig_cli11_schema.cpp:115-137]() | Generate AMF supported TAs from DU cell PLMN/TAC |
| `autoderive_cu_up_parameters_after_parsing()` | [apps/gnb/gnb.cpp:201-209]() | Set default UPF and F1-U socket configuration |
| `manage_hal_optional()` | [apps/du/du_appconfig_cli11_schema.cpp:110-115]() | Remove HAL config if not in YAML |
| `configure_default_f1u()` | [apps/du/du_appconfig_cli11_schema.cpp:118-125]() | Add default F1-U socket if none configured |

Sources: [apps/gnb/gnb.cpp:180-209](), [apps/gnb/gnb.cpp:247-270](), [apps/gnb/gnb_appconfig_cli11_schema.cpp:108-137](), [apps/cu/cu.cpp:183-198](), [apps/du/du_appconfig_cli11_schema.cpp:110-134]()

### Configuration Validation

Validation occurs in two stages: application-level validation and unit-level validation:

**Validation Flow**

```mermaid
graph TD
    START["Validation Entry Point"] --> APP_VALIDATE["Application-Level Validation<br/>validate_appconfig()"]
    
    APP_VALIDATE --> LOG_VALIDATE["validate_logger_appconfig()"]
    APP_VALIDATE --> EXEC_VALIDATE["validate_expert_execution_appconfig()"]
    APP_VALIDATE --> HAL_VALIDATE["validate_hal_config()"]
    
    LOG_VALIDATE --> UNIT_VALIDATE["Unit-Level Validation"]
    EXEC_VALIDATE --> UNIT_VALIDATE
    HAL_VALIDATE --> UNIT_VALIDATE
    
    UNIT_VALIDATE --> CUCP_VALIDATE["o_cu_cp_unit.on_configuration_validation()"]
    UNIT_VALIDATE --> CUUP_VALIDATE["o_cu_up_unit.on_configuration_validation()"]
    UNIT_VALIDATE --> DU_VALIDATE["o_du_unit.on_configuration_validation()"]
    
    CUCP_VALIDATE --> CROSS_VALIDATE["Cross-Validation"]
    CUUP_VALIDATE --> CROSS_VALIDATE
    DU_VALIDATE --> CROSS_VALIDATE
    
    CROSS_VALIDATE --> PLMN_TAC["validate_plmn_and_tacs()<br/>Ensure DU cells match CU-CP TAs"]
    
    PLMN_TAC --> RESULT["Validation Result<br/>true = success<br/>false = error"]
```

**Validation Checks:**

| Validator | Function | Checks Performed |
|-----------|----------|------------------|
| Logger | `validate_logger_appconfig()` | Log file path, log levels |
| Execution | `validate_expert_execution_appconfig()` | Thread counts, CPU affinity masks |
| HAL | `validate_hal_config()` | DPDK EAL arguments when enabled |
| PLMN/TAC | `validate_plmn_and_tacs()` | DU cell PLMN/TAC in CU-CP supported TAs |

Sources: [apps/gnb/gnb_appconfig_validators.cpp:42-96](), [apps/gnb/gnb.cpp:285-292](), [apps/cu/cu.cpp:254-258](), [apps/du/du.cpp:213-216]()

### Configuration Translation to Runtime

After validation, application configurations are translated into runtime configurations for internal components:

**Configuration Translation Example (Worker Manager)**

```mermaid
graph LR
    subgraph "Application Config"
        APP_CFG["gnb_appconfig::expert_execution_cfg"]
        THREADS["threads.main_pool"]
        AFFINITY["affinities.main_pool_cpu_cfg"]
    end
    
    subgraph "Translation Function"
        FILL_FUNC["fill_gnb_worker_manager_config()"]
    end
    
    subgraph "Runtime Config"
        WM_CFG["worker_manager_config"]
        NOF_THREADS["nof_main_pool_threads"]
        QUEUE_SIZE["main_pool_task_queue_size"]
        BACKOFF["main_pool_backoff_period"]
        AFFINITY_CFG["main_pool_affinity_cfg"]
    end
    
    APP_CFG --> FILL_FUNC
    THREADS --> FILL_FUNC
    AFFINITY --> FILL_FUNC
    
    FILL_FUNC --> NOF_THREADS
    FILL_FUNC --> QUEUE_SIZE
    FILL_FUNC --> BACKOFF
    FILL_FUNC --> AFFINITY_CFG
    
    WM_CFG --> WORKER_MANAGER["worker_manager Instance"]
```

**Translation Functions:**

| Source Config | Translator | Target Config | Usage |
|---------------|-----------|---------------|-------|
| `expert_execution_appconfig` | `fill_gnb_worker_manager_config()` | `worker_manager_config` | Thread pool setup |
| `o_cu_up_unit_config` | `generate_cu_up_config()` | `srs_cu_up::o_cu_up_config` | CU-UP creation |
| `e2_base_appconfig` | `generate_e2_config()` | `e2ap_configuration` | E2 agent setup |

Sources: [apps/gnb/gnb_appconfig_translators.cpp:30-40](), [apps/units/o_cu_up/cu_up/cu_up_unit_config_translators.cpp](), [apps/gnb/gnb.cpp:370-378]()

## Worker Management and Executors

### Worker Manager Architecture

All applications use the `worker_manager` class to manage thread pools and provide executor interfaces for different processing priorities:

**Worker Manager Component Structure**

```mermaid
graph TB
    subgraph "worker_manager Instance"
        subgraph "Main Thread Pool"
            POOL["task_worker_pool<br/>Configurable thread count"]
        end
        
        subgraph "Priority Executors"
            RT_EXEC["rt_hi_prio_exec<br/>Priority: 10"]
            NON_RT_HI["non_rt_hi_prio_exec<br/>Priority: 2"]
            NON_RT_MED["non_rt_medium_prio_exec<br/>Priority: 1"]
            NON_RT_LOW["non_rt_low_prio_exec<br/>Priority: 0"]
        end
        
        subgraph "Specialized Executors"
            CTRL_EXEC["cu_cp_io_ul_exec"]
            TIMER_EXEC["timer_source_exec"]
            METRICS_EXEC["metrics_exec"]
            PCAP_EXEC["pcap_exec_mapper"]
            CMD_EXEC["cmd_line_exec"]
        end
        
        subgraph "Unit-Specific Mappers"
            CUCP_MAPPER["cu_cp_executor_mapper"]
            CUUP_MAPPER["cu_up_executor_mapper"]
            DU_HI_MAPPER["du_high_executor_mapper"]
        end
        
        POOL --> RT_EXEC
        POOL --> NON_RT_HI
        POOL --> NON_RT_MED
        POOL --> NON_RT_LOW
        
        NON_RT_HI --> CTRL_EXEC
        NON_RT_LOW --> TIMER_EXEC
        NON_RT_LOW --> METRICS_EXEC
        NON_RT_MED --> PCAP_EXEC
        NON_RT_LOW --> CMD_EXEC
        
        RT_EXEC --> CUCP_MAPPER
        NON_RT_MED --> CUUP_MAPPER
        RT_EXEC --> DU_HI_MAPPER
    end
```

**Thread Pool Configuration:**

The main thread pool size is configured through `worker_manager_config`:

| Configuration Field | Default | Source | Description |
|-------------------|---------|--------|-------------|
| `nof_main_pool_threads` | Auto (based on CPU count) | `expert_execution_cfg.threads.main_pool.nof_threads` | Number of worker threads |
| `main_pool_task_queue_size` | 2048 | `expert_execution_cfg.threads.main_pool.task_queue_size` | Task queue capacity |
| `main_pool_backoff_period` | 50 μs | `expert_execution_cfg.threads.main_pool.backoff_period` | Sleep time when idle |
| `main_pool_affinity_cfg` | No affinity | `expert_execution_cfg.affinities.main_pool_cpu_cfg` | CPU core pinning |

Sources: [apps/services/worker_manager/worker_manager.cpp:104-170](), [apps/services/worker_manager/worker_manager_config.h:31-66](), [apps/services/worker_manager/worker_manager_appconfig.h:29-58](), [apps/gnb/gnb_appconfig_translators.cpp:30-40]()

### Executor Mappings

The `worker_manager` provides unit-specific executor mappers that route tasks to appropriate executors:

**CU-CP Executor Mapper**

```mermaid
graph LR
    subgraph "cu_cp_executor_mapper"
        CTRL["ctrl_executor()"]
        NGAP_RX["ngap_rx_executor()"]
        E1_RX["e1_rx_executor()"]
        F1C_RX["f1c_rx_executor()"]
        DU_MGT["du_management_executor()"]
        UE_MGT["ue_management_executor()"]
        E2_RX["e2_rx_executor()"]
    end
    
    subgraph "Underlying Executors"
        HI_PRIO["non_rt_hi_prio_exec"]
        LOW_PRIO["non_rt_low_prio_exec"]
    end
    
    CTRL --> HI_PRIO
    NGAP_RX --> LOW_PRIO
    E1_RX --> LOW_PRIO
    F1C_RX --> LOW_PRIO
    DU_MGT --> HI_PRIO
    UE_MGT --> HI_PRIO
    E2_RX --> LOW_PRIO
```

**CU-UP Executor Mapper**

```mermaid
graph TB
    subgraph "cu_up_executor_mapper"
        CTRL_EXEC["ctrl_executor()"]
        IO_UL_EXEC["io_ul_executor()"]
        N3_RX["n3_rx_executor()"]
        F1U_RX["f1u_rx_executor()"]
        E1_RX["e1_rx_executor()"]
        E2_RX["e2_rx_executor()"]
        
        UE_MAPPER["create_ue_executor_mapper()"]
    end
    
    subgraph "Per-UE Strand Executors"
        UE_CTRL["ue_ctrl_executor()"]
        UE_UL_PDU["ue_ul_pdu_executor()"]
        UE_DL_PDU["ue_dl_pdu_executor()"]
        UE_CRYPTO["ue_crypto_executor()"]
    end
    
    subgraph "Underlying Executors"
        MED_PRIO["non_rt_medium_prio_exec"]
        LOW_PRIO["non_rt_low_prio_exec"]
    end
    
    CTRL_EXEC --> MED_PRIO
    IO_UL_EXEC --> MED_PRIO
    N3_RX --> LOW_PRIO
    F1U_RX --> LOW_PRIO
    E1_RX --> LOW_PRIO
    E2_RX --> LOW_PRIO
    
    UE_MAPPER --> UE_CTRL
    UE_MAPPER --> UE_UL_PDU
    UE_MAPPER --> UE_DL_PDU
    UE_MAPPER --> UE_CRYPTO
```

**Key Executor Usage Patterns:**

| Executor Type | Usage | Priority | Concurrency Model |
|---------------|-------|----------|-------------------|
| Control | Configuration, management operations | High | Sequential via strand |
| RX (Network) | Packet reception from network interfaces | Low | Parallel |
| UE-specific | Per-UE data processing | Medium | Strand-isolated per UE |
| Crypto | PDCP security operations | Medium | Pool of crypto workers |
| Timer | Timer callbacks | Low | Sequential |
| Metrics | Metrics collection and reporting | Low | Sequential |

Sources: [apps/services/worker_manager/worker_manager.h:49-212](), [apps/services/worker_manager/worker_manager.cpp:321-395](), [apps/services/worker_manager/worker_manager_config.h:97-112]()

### CPU Affinity Management

The worker manager supports CPU core affinity to improve cache locality and reduce context switching:

**CPU Affinity Configuration**

```mermaid
graph TB
    subgraph "Configuration"
        AFFINITY_CFG["os_sched_affinity_config"]
        MASK_TYPE["mask_type<br/>main/low_latency/etc"]
        CPU_MASK["mask<br/>os_sched_affinity_bitmask"]
        POLICY["pinning_policy<br/>mask/isolated_cores"]
    end
    
    subgraph "Affinity Manager"
        MANAGER["os_sched_affinity_manager"]
        CALC["calculate_cpu_mask()"]
        APPLY["push_affinity()"]
    end
    
    subgraph "Thread Application"
        THREAD_1["Worker Thread 1"]
        THREAD_2["Worker Thread 2"]
        THREAD_N["Worker Thread N"]
    end
    
    AFFINITY_CFG --> MANAGER
    MASK_TYPE --> CALC
    CPU_MASK --> CALC
    POLICY --> CALC
    
    CALC --> APPLY
    
    APPLY --> THREAD_1
    APPLY --> THREAD_2
    APPLY --> THREAD_N
```

**Affinity Configuration Options:**

| Policy | Behavior | Use Case |
|--------|----------|----------|
| `mask` | Pin threads to specified CPU cores | Explicit core assignment |
| `isolated_cores` | Use only isolated CPUs from `/sys/devices/system/cpu/isolated` | Real-time workloads |

**Configuration Example:**

```yaml
expert_execution:
  affinities:
    main_pool_cpus: "0,1,2,3"  # Pin to cores 0-3
    main_pool_pinning: mask     # Use explicit mask
```

Sources: [apps/services/worker_manager/os_sched_affinity_manager.h:29-106](), [apps/services/worker_manager/worker_manager_appconfig.h:29-33](), [apps/services/worker_manager/worker_manager_cli11_schema.cpp:45-65]()

## Application Lifecycle and Configuration

### Application Startup Sequence

All applications follow a common startup pattern implemented in their main functions:

```mermaid
graph TD
    START["Application Start"] --> SIGNAL["Setup Signal Handlers"]
    SIGNAL --> CLI["Parse CLI Arguments"]
    CLI --> CONFIG["Load Configuration"]
    CONFIG --> VALIDATE["Validate Configuration"] 
    VALIDATE --> LOG["Initialize Logging"]
    LOG --> RESOURCES["Setup Resources<br/>(Buffer Pools, CPU Features)"]
    RESOURCES --> WORKERS["Create Worker Manager"]
    WORKERS --> UNITS["Initialize Application Units"]
    UNITS --> GATEWAYS["Setup Network Gateways"]
    GATEWAYS --> START_UNITS["Start Application Units"]
    START_UNITS --> RUNTIME["Runtime Loop"]
    
    RUNTIME --> INTERRUPT["Interrupt Signal"]
    INTERRUPT --> STOP_UNITS["Stop Application Units"]
    STOP_UNITS --> CLEANUP["Cleanup Resources"]
    CLEANUP --> EXIT["Application Exit"]
```

**Common Startup Components:**
- Signal handling for graceful shutdown: [apps/gnb/gnb.cpp:102-115]()
- Configuration parsing with CLI11 and YAML: [apps/gnb/gnb.cpp:226-273]()
- CPU feature validation: [apps/gnb/gnb.cpp:342-351]()
- Worker pool initialization: [apps/gnb/gnb.cpp:360-367]()

Sources: [apps/gnb/gnb.cpp:211-563](), [apps/cu/cu.cpp:199-507](), [apps/du/du.cpp:164-425]()

### Configuration Management

Applications use a hierarchical configuration system with auto-derivation:

```mermaid
graph TB
    subgraph "Configuration Flow"
        CLI_ARGS["CLI Arguments"] --> BASE_CONFIG["Base App Config<br/>(gnb_appconfig, cu_appconfig, etc.)"]
        YAML_FILES["YAML Config Files"] --> BASE_CONFIG
        
        BASE_CONFIG --> AUTO_DERIVE["Auto-derivation Functions<br/>(autoderive_*_parameters)"]
        
        subgraph "Unit Configs"
            CUCP_CONFIG["o_cu_cp_unit_config"]
            CUUP_CONFIG["o_cu_up_unit_config"] 
            DU_CONFIG["o_du_high_unit_config"]
        end
        
        AUTO_DERIVE --> CUCP_CONFIG
        AUTO_DERIVE --> CUUP_CONFIG
        AUTO_DERIVE --> DU_CONFIG
        
        subgraph "Validation"
            BASE_VALIDATE["validate_appconfig()"]
            UNIT_VALIDATE["unit.on_configuration_validation()"]
        end
        
        CUCP_CONFIG --> BASE_VALIDATE
        CUUP_CONFIG --> BASE_VALIDATE
        DU_CONFIG --> BASE_VALIDATE
        
        BASE_VALIDATE --> UNIT_VALIDATE
    end
```

**Configuration Auto-derivation Examples:**
- Slice configuration propagation: [apps/gnb/gnb_appconfig_cli11_schema.cpp:180-198]()
- AMF configuration from DU cells: [apps/gnb/gnb_appconfig_cli11_schema.cpp:109-131]()
- Worker manager configuration: [apps/gnb/gnb_appconfig_translators.cpp:30-40]()

Sources: [apps/gnb/gnb_appconfig_cli11_schema.cpp:102-131](), [apps/gnb/gnb_appconfig_translators.cpp:30-40](), [apps/gnb/gnb_appconfig_validators.cpp:42-96]()

## Network Gateway Management

Applications manage various network interfaces through specialized gateway implementations:

| Interface | Protocol | Gateway Implementation | Purpose |
|-----------|----------|----------------------|---------|
| **N2** | NGAP/SCTP | `ngap_gateway` | AMF communication |
| **N3** | GTP-U/UDP | `ngu_gateway` | UPF tunnel management |  
| **F1-C** | F1AP/SCTP | `f1c_connection_server/client` | Control plane signaling |
| **F1-U** | GTP-U/UDP | `f1u_gateway` | User plane tunneling |
| **E1** | E1AP/SCTP | `e1_connection_server/client` | CU-CP to CU-UP interface |
| **E2** | E2AP/SCTP | `e2_connection_client` | RAN Intelligence Controller |

**Gateway Configuration Patterns:**
- Socket-based configuration with multiple interfaces: [apps/helpers/f1u/f1u_appconfig.h:32-48]()
- 5QI-specific gateway mapping: [apps/cu/cu.cpp:376-380]()
- Configurable network parameters (DSCP, buffer sizes, etc.): [apps/helpers/f1u/f1u_cli11_schema.cpp:31-41]()

Sources: [apps/cu/cu.cpp:344-383](), [apps/du/du.cpp:303-344](), [apps/helpers/f1u/f1u_appconfig.h:32-48](), [apps/helpers/f1u/f1u_cli11_schema.cpp:31-66]()

---

# Page: gNB Application Suite

# gNB Application Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This page documents the five main application binaries provided by the srsRAN_Project repository: `gnb`, `cu`, `cu_cp`, `cu_up`, and `du`. These executables implement different deployment models of a 5G NR gNodeB, from monolithic to fully disaggregated architectures. This page covers their entry points, initialization sequences, component wiring, and shutdown procedures.

For details on how these applications are configured, see [Application Configuration System](#2.2). For information about the worker management and executor infrastructure they use, see [Worker Management and Executors](#2.3).

## Application Binaries Overview

The repository provides five application binaries, each supporting different gNB deployment topologies:

| Binary | Description | Main File | Key Characteristics |
|--------|-------------|-----------|---------------------|
| `gnb` | Monolithic gNB | [apps/gnb/gnb.cpp]() | All-in-one: CU-CP, CU-UP, and DU co-located with local F1 and E1 interfaces |
| `cu` | Combined CU | [apps/cu/cu.cpp]() | CU-CP and CU-UP co-located with local E1 interface; exposes F1-C, F1-U, N2, N3 over network |
| `cu_cp` | Standalone CU-CP | [apps/cu_cp/cu_cp.cpp]() | Control plane only; exposes N2, F1-C, E1 over network |
| `cu_up` | Standalone CU-UP | [apps/cu_up/cu_up.cpp]() | User plane only; exposes E1, F1-U, N3 over network |
| `du` | Standalone DU | [apps/du/du.cpp]() | Distributed unit; exposes F1-C and F1-U to connect to remote CU |

**Sources:** [apps/gnb/gnb.cpp:78-84](), [apps/cu/cu.cpp:77-84](), [apps/cu_cp/cu_cp.cpp:64-70](), [apps/cu_up/cu_up.cpp:71-77](), [apps/du/du.cpp:73-74]()

## Common Application Architecture

All five applications follow a consistent architectural pattern with shared infrastructure components and initialization flows.

### Entry Point Structure

Each application's `main()` function follows this general structure:

```mermaid
graph TB
    main["main(argc, argv)"]
    error_handler["set_error_handler(app_error_report_handler)"]
    signals["Register signal handlers<br/>interrupt_signal_handler<br/>cleanup_signal_handler"]
    backtrace["enable_backtrace()"]
    cli_setup["Setup CLI11 parser<br/>populate_cli11_generic_args<br/>configure_cli11_with_*_schema"]
    units["Create application units<br/>create_o_cu_cp_application_unit<br/>create_o_cu_up_application_unit<br/>create_flexible_o_du_application_unit"]
    parse["CLI11_PARSE(app, argc, argv)"]
    dryrun{"enable_dryrun?"}
    validate["Validate configuration<br/>validate_appconfig<br/>unit->on_configuration_validation()"]
    log_init["initialize_log(cfg.log_cfg.filename)<br/>register_app_logs()"]
    services["Create services<br/>buffer_pool_manager<br/>worker_manager<br/>io_broker<br/>timer_manager"]
    components["Create protocol components<br/>gateways, connectors<br/>PCAPs"]
    build["Build units<br/>unit->create_*()"]
    start["Start operation controllers<br/>get_operation_controller().start()"]
    run["Main loop<br/>while (is_app_running)"]
    stop["Stop operation controllers<br/>get_operation_controller().stop()"]
    
    main --> error_handler
    error_handler --> signals
    signals --> backtrace
    backtrace --> cli_setup
    cli_setup --> units
    units --> parse
    parse --> dryrun
    dryrun -->|Yes| stop
    dryrun -->|No| validate
    validate --> log_init
    log_init --> services
    services --> components
    components --> build
    build --> start
    start --> run
    run --> stop
```

**Sources:** [apps/gnb/gnb.cpp:211-581](), [apps/cu/cu.cpp:200-523](), [apps/du/du.cpp:165-440]()

### Signal Handling

All applications implement consistent signal handling for graceful shutdown and emergency cleanup:

| Signal Type | Handler Function | Behavior | Flag/Dispatcher |
|-------------|------------------|----------|-----------------|
| Interrupt (SIGINT, SIGTERM) | `interrupt_signal_handler` | Sets `is_app_running = false` to trigger graceful shutdown | `std::atomic<bool> is_app_running` |
| Cleanup (SIGABRT, etc.) | `cleanup_signal_handler` | Triggers emergency logger flush and PCAP close | `signal_dispatcher cleanup_signal_dispatcher` |
| Error Reports | `app_error_report_handler` | Emergency logger flush on internal errors | Set via `set_error_handler()` |

The interrupt handler simply sets the atomic flag, allowing the main loop to exit gracefully:

```cpp
static void interrupt_signal_handler(int signal)
{
  is_app_running = false;
}
```

**Sources:** [apps/gnb/gnb.cpp:88-115](), [apps/cu/cu.cpp:101-122](), [apps/du/du.cpp:91-112]()

### Configuration System Integration

Each application uses the CLI11 library for configuration parsing with a consistent pattern:

1. **CLI11 Setup**: Create `CLI::App` with YAML formatter and generic arguments (version, config file)
2. **Schema Registration**: Call `configure_cli11_with_*_schema()` to register application-specific options
3. **Unit Configuration**: Application units register their own configuration schemas via `on_parsing_configuration_registration()`
4. **Autoderivation Callback**: Set `app.callback()` to derive default values and inter-dependent parameters
5. **Parsing**: `CLI11_PARSE()` processes command-line arguments and configuration files
6. **Validation**: Call `validate_appconfig()` and unit-specific validators

**Sources:** [apps/gnb/gnb.cpp:227-273](), [apps/gnb/gnb_appconfig_cli11_schema.cpp:58-113]()

### Logging Infrastructure

All applications initialize logging using the srslog library with a two-phase setup:

**Phase 1: Log Sink Initialization**
- Calls `initialize_log()` to create stdout or file sink
- Sets default sink with `srslog::set_default_sink()`
- Calls `srslog::init()`

**Phase 2: Logger Registration**
- Configures levels for common loggers (ALL, SCTP-GW, IO-EPOLL, UDP-GW, PCAP, ASN1)
- Initializes application-specific logger (GNB, CU, CU-CP, CU-UP, DU)
- Registers metrics log channels if enabled
- Calls unit-specific `on_loggers_registration()` methods

**Sources:** [apps/gnb/gnb.cpp:124-178](), [apps/cu/cu.cpp:124-172](), [apps/du/du.cpp:114-163]()

## Monolithic gNB Application

### Component Architecture

The monolithic gNB application (`apps/gnb/gnb.cpp`) instantiates all gNodeB functions in a single process with local (in-memory) connections between CU-CP, CU-UP, and DU.

```mermaid
graph TB
    subgraph "gnb Application Process"
        main["main()"]
        
        subgraph "Infrastructure Services"
            workers["worker_manager<br/>Executor pools for all layers"]
            timers["timer_manager<br/>app_timers"]
            io_broker["io_broker (epoll)<br/>Network I/O events"]
            du_time_ctrl["du_high_clock_controller<br/>PHY-driven timing for DU"]
            buffer_pool["buffer_pool_manager"]
            metrics["metrics_manager"]
        end
        
        subgraph "Local Connectors"
            f1c_local["f1c_local_connector<br/>In-memory F1-C"]
            e1_local["e1_local_connector<br/>In-memory E1"]
            f1u_local["f1u_local_connector<br/>In-memory F1-U"]
        end
        
        subgraph "Protocol Units"
            o_cu_cp["o_cu_cp_unit<br/>CU-CP functions"]
            o_cu_up["o_cu_up_unit<br/>CU-UP functions"]
            o_du["flexible_o_du_unit<br/>DU-high + PHY"]
        end
        
        subgraph "External Interfaces"
            ngap_gw["N2 (NGAP) to AMF"]
            gtpu_gw["N3 (GTP-U) to UPF"]
            phy["Physical Layer Interface"]
        end
    end
    
    main --> workers
    main --> timers
    main --> io_broker
    main --> buffer_pool
    
    workers --> o_cu_cp
    workers --> o_cu_up
    workers --> o_du
    
    timers --> o_cu_cp
    timers --> o_cu_up
    timers --> o_du
    
    f1c_local --> o_cu_cp
    f1c_local --> o_du
    
    e1_local --> o_cu_cp
    e1_local --> o_cu_up
    
    f1u_local --> o_cu_up
    f1u_local --> o_du
    
    o_cu_cp --> ngap_gw
    o_cu_up --> gtpu_gw
    o_du --> phy
    
    du_time_ctrl --> o_du
    io_broker --> ngap_gw
    io_broker --> gtpu_gw
```

**Sources:** [apps/gnb/gnb.cpp:330-581]()

### Initialization Sequence

The monolithic gNB follows this initialization sequence:

1. **Configuration and Logging** ([gnb.cpp:211-320]())
   - Parse CLI arguments and configuration files
   - Initialize logging system
   - Validate configuration
   - Setup tracing if enabled

2. **Hardware Initialization** ([gnb.cpp:330-354]())
   - Initialize DPDK EAL if HAL configuration present
   - Create buffer pool service
   - Check CPU features and architecture

3. **Service Infrastructure** ([gnb.cpp:360-387]())
   - Create `timer_manager` with 1024 timers
   - Create `worker_manager` with executor pools
   - Create `io_broker` (epoll) for network events
   - Create DU-high clock controller driven by PHY timing

4. **PCAP Creation** ([gnb.cpp:389-401]())
   - Create PCAP writers for all interfaces (N2, E1, F1-C, F1-U, N3)
   - Register cleanup handlers for graceful PCAP close

5. **Local Connectors** ([gnb.cpp:403-418]())
   - Create F1-C local connector with PCAP
   - Create E1 local connector with PCAP
   - Create F1-U local connector
   - Create timer manager for CU layers (or dummy in test mode)

6. **E2 and Metrics Setup** ([gnb.cpp:421-429]())
   - Create E2AP gateways for DU, CU-CP, CU-UP if enabled
   - Setup resource usage service
   - Configure buffer pool metrics

7. **CU-CP Creation** ([gnb.cpp:452-465]())
   - Build `o_cu_cp_unit_dependencies` structure
   - Call `o_cu_cp_app_unit->create_o_cu_cp()`
   - Collect metrics configurations

8. **CU-UP Creation** ([gnb.cpp:467-481]())
   - Build `o_cu_up_unit_dependencies` structure
   - Call `o_cu_up_app_unit->create_o_cu_up_unit()`
   - Collect metrics configurations

9. **DU Creation** ([gnb.cpp:483-499]())
   - Build `o_du_unit_dependencies` structure
   - Call `o_du_app_unit->create_flexible_o_du_unit()`
   - Collect metrics configurations and commands

10. **Final Wiring and Startup** ([gnb.cpp:501-557]())
    - Create metrics manager with all collected metrics
    - Connect metrics notifier forwarder
    - Create command-line dispatcher
    - Attach E1 and F1-C connectors to CU-CP
    - Start CU-CP operation controller
    - Verify AMF connection
    - Start CU-UP and DU operation controllers
    - Start metrics manager
    - Create remote control server if enabled
    - Enter main event loop

11. **Main Loop** ([gnb.cpp:560-563]())
    - Sleep for 250ms intervals
    - Check `is_app_running` atomic flag

**Sources:** [apps/gnb/gnb.cpp:211-563]()

### Shutdown Sequence

The shutdown sequence for the monolithic gNB is triggered when `is_app_running` becomes false:

```mermaid
sequenceDiagram
    participant SIG as Signal Handler
    participant MAIN as Main Thread
    participant METRICS as Metrics Manager
    participant REMOTE as Remote Server
    participant DU as DU Operation Controller
    participant CUUP as CU-UP Operation Controller
    participant CUCP as CU-CP Operation Controller
    participant PCAP as PCAP Writers
    participant LOG as Logger
    
    SIG->>MAIN: interrupt_signal_handler()<br/>is_app_running = false
    MAIN->>MAIN: Exit main loop
    MAIN->>METRICS: metrics_mngr.stop()
    MAIN->>REMOTE: remote_control_server->stop()
    MAIN->>DU: du_inst.get_operation_controller().stop()
    Note over DU: Stop DU processing
    MAIN->>CUUP: o_cuup_obj.unit->get_operation_controller().stop()
    Note over CUUP: Stop CU-UP processing
    MAIN->>CUCP: o_cucp_obj.get_operation_controller().stop()
    Note over CUCP: Stop CU-CP processing
    MAIN->>PCAP: Destroy PCAP objects<br/>on_pcap_close_init scope exit
    MAIN->>LOG: log_flusher scope exit<br/>srslog::flush()
    MAIN->>MAIN: return 0
```

**Sources:** [apps/gnb/gnb.cpp:565-581]()

### Special Configuration: Test Mode and No-Core

The monolithic gNB supports special operational modes:

**Test Mode**: When `is_testmode_enabled()` returns true:
- Automatically enables `no_core` option in CU-CP config
- Uses dummy timer manager for CU layers instead of PHY-driven timers
- Generates test AMF configuration

**No-Core Mode**: When `no_core` is enabled:
- Auto-derives supported tracking areas from DU cell configuration
- Operates without external AMF connection

**Sources:** [apps/gnb/gnb.cpp:256-265](), [apps/gnb/gnb.cpp:411-415](), [apps/gnb/gnb_appconfig_cli11_schema.cpp:115-137]()

## Combined CU Application

### Component Architecture

The combined CU application (`apps/cu/cu.cpp`) co-locates CU-CP and CU-UP with a local E1 connection, but exposes F1, N2, and N3 interfaces over the network.

```mermaid
graph TB
    subgraph "cu Application Process"
        main_cu["main()"]
        
        subgraph "Infrastructure"
            workers_cu["worker_manager"]
            timers_cu["timer_manager<br/>System timer driven"]
            io_broker_cu["io_broker"]
            time_source["io_timer_source<br/>1ms tick"]
        end
        
        subgraph "Local Connector"
            e1_local_cu["e1_local_connector"]
        end
        
        subgraph "Units"
            cu_cp["o_cu_cp_unit"]
            cu_up["o_cu_up_unit"]
        end
        
        subgraph "Network Gateways"
            f1c_server["f1c_connection_server<br/>SCTP server on port 38472"]
            f1u_gw["f1u_cu_up_udp_gateway<br/>UDP split connector"]
            ngu_gws["NG-U gateways<br/>UDP to UPF"]
            ngap_client["N2 connection<br/>SCTP to AMF"]
        end
    end
    
    main_cu --> workers_cu
    main_cu --> timers_cu
    main_cu --> io_broker_cu
    
    time_source --> timers_cu
    io_broker_cu --> time_source
    
    e1_local_cu --> cu_cp
    e1_local_cu --> cu_up
    
    cu_cp --> f1c_server
    cu_cp --> ngap_client
    cu_up --> f1u_gw
    cu_up --> ngu_gws
    
    f1c_server -.F1-C.-> DU[External DU]
    f1u_gw -.F1-U.-> DU
    ngap_client -.N2.-> AMF[AMF]
    ngu_gws -.N3.-> UPF[UPF]
```

**Sources:** [apps/cu/cu.cpp:319-521]()

### Key Differences from Monolithic gNB

The combined CU differs from the monolithic gNB in several ways:

1. **No DU Component**: Does not instantiate DU or PHY layers
2. **System Timer**: Uses `io_timer_source` with 1ms tick instead of PHY-driven timing
3. **F1-C Server**: Creates `f1c_connection_server` to accept connections from remote DUs
4. **F1-U Gateway**: Creates UDP-based F1-U gateway with GTP-U demux and split connector
5. **Network Sockets**: Configures multiple UDP sockets for F1-U and N3 with QoS-based routing

**Sources:** [apps/cu/cu.cpp:345-392]()

### F1-U Gateway Configuration

The CU application creates a sophisticated F1-U gateway that routes traffic based on QoS:

```mermaid
graph LR
    subgraph "F1-U Gateway Architecture"
        demux["gtpu_demux<br/>GTP-U packet demultiplexing"]
        
        subgraph "Socket Map by QoS"
            sock1["UDP socket 1<br/>SST=1, SD=1, 5QI=9"]
            sock2["UDP socket 2<br/>SST=1, SD=2, 5QI=8"]
            sockN["UDP socket N<br/>SST=X, SD=Y, 5QI=Z"]
        end
        
        connector["f1u_split_connector<br/>Maps 5QI to sockets"]
    end
    
    demux --> connector
    connector --> sock1
    connector --> sock2
    connector --> sockN
    
    sock1 -.-> DU_PHY["DU PHY<br/>Different bind addresses<br/>per QoS flow"]
    sock2 -.-> DU_PHY
    sockN -.-> DU_PHY
```

**Sources:** [apps/cu/cu.cpp:366-392]()

## Standalone CU-CP Application

### Component Architecture

The standalone CU-CP application (`apps/cu_cp/cu_cp.cpp`) implements only the control plane, exposing N2, F1-C, and E1 interfaces over the network.

```mermaid
graph TB
    subgraph "cu_cp Application"
        main_cp["main()"]
        
        subgraph "Infrastructure"
            workers_cp["worker_manager"]
            timers_cp["timer_manager"]
            io_broker_cp["io_broker"]
            time_source_cp["io_timer_source"]
        end
        
        subgraph "Unit"
            cu_cp_only["o_cu_cp_unit"]
        end
        
        subgraph "Network Servers"
            f1c_srv["f1c_connection_server<br/>Port 38472"]
            e1_srv["e1_connection_server<br/>Port 38462"]
        end
        
        subgraph "Network Client"
            ngap["N2 connection to AMF"]
        end
    end
    
    main_cp --> workers_cp
    main_cp --> timers_cp
    workers_cp --> cu_cp_only
    timers_cp --> cu_cp_only
    
    cu_cp_only --> f1c_srv
    cu_cp_only --> e1_srv
    cu_cp_only --> ngap
    
    f1c_srv -.F1-C.-> DU_EXT["External DU(s)"]
    e1_srv -.E1.-> CUUP_EXT["External CU-UP(s)"]
    ngap -.N2.-> AMF_EXT["AMF"]
```

**Sources:** [apps/cu_cp/cu_cp.cpp:264-412]()

### E1 Server Configuration

Unlike the monolithic and combined CU applications which use local E1 connectors, the standalone CU-CP creates an E1 server:

```cpp
// Instantiate E1 GW
sctp_network_gateway_config e1_sctp_cfg{};
e1_sctp_cfg.if_name      = "E1";
e1_sctp_cfg.bind_address = cu_cp_cfg.e1ap_cfg.bind_addr;
e1_sctp_cfg.bind_port    = E1AP_PORT;
e1_sctp_cfg.ppid         = E1AP_PPID;
// > Create E1 gateway
std::unique_ptr<srs_cu_cp::e1_connection_server> e1_gw = create_e1_gateway_server(/*...*/);
```

This allows external CU-UP instances to connect via SCTP.

**Sources:** [apps/cu_cp/cu_cp.cpp:308-317]()

## Standalone CU-UP Application

### Component Architecture

The standalone CU-UP application (`apps/cu_up/cu_up.cpp`) implements only the user plane, exposing E1, F1-U, and N3 interfaces over the network.

```mermaid
graph TB
    subgraph "cu_up Application"
        main_up["main()"]
        
        subgraph "Infrastructure"
            workers_up["worker_manager"]
            timers_up["timer_manager"]
            io_broker_up["io_broker"]
            time_source_up["io_timer_source"]
        end
        
        subgraph "Unit"
            cu_up_only["o_cu_up_unit"]
        end
        
        subgraph "Network Client"
            e1_client["e1_connection_client<br/>SCTP to CU-CP"]
        end
        
        subgraph "UDP Gateways"
            f1u_gw_up["f1u_cu_up_udp_gateway<br/>Multiple sockets by QoS"]
            ngu_gws_up["NG-U UDP gateways"]
        end
    end
    
    main_up --> workers_up
    main_up --> timers_up
    workers_up --> cu_up_only
    timers_up --> cu_up_only
    
    cu_up_only --> e1_client
    cu_up_only --> f1u_gw_up
    cu_up_only --> ngu_gws_up
    
    e1_client -.E1.-> CUCP_EXT["External CU-CP"]
    f1u_gw_up -.F1-U.-> DU_EXT_UP["External DU(s)"]
    ngu_gws_up -.N3.-> UPF_EXT["UPF"]
```

**Sources:** [apps/cu_up/cu_up.cpp:291-441]()

### E1 Client Connection

The CU-UP acts as an E1 client, connecting to the CU-CP:

```cpp
// Instantiate E1 client gateway.
sctp_network_connector_config e1_sctp{};
e1_sctp.if_name         = "E1";
e1_sctp.dest_name       = "CU-CP";
e1_sctp.connect_address = cu_up_cfg.e1ap_cfg.cu_cp_address;
e1_sctp.connect_port    = E1AP_PORT;
e1_sctp.ppid            = E1AP_PPID;
e1_sctp.bind_address    = cu_up_cfg.e1ap_cfg.bind_address;
// > Create E1 gateway
std::unique_ptr<srs_cu_up::e1_connection_client> e1_gw = create_e1_gateway_client(/*...*/);
```

**Sources:** [apps/cu_up/cu_up.cpp:353-364]()

### NG-U Gateway Creation

The CU-UP creates multiple NG-U gateways for N3 interface, one per configured socket:

```mermaid
graph LR
    subgraph "NG-U Gateway Creation"
        config["cu_up_cfg.ngu_cfg<br/>ngu_socket_cfg array"]
        
        subgraph "Builder Logic"
            loop["for each socket config"]
            create["create_udp_gtpu_gateway()"]
            store["ngu_gws.push_back()"]
        end
        
        subgraph "Created Gateways"
            gw1["UDP gateway 1<br/>bind_addr, bind_interface"]
            gw2["UDP gateway 2"]
            gwN["UDP gateway N"]
        end
        
        pass["Pass to CU-UP<br/>ngu_gws array"]
    end
    
    config --> loop
    loop --> create
    create --> store
    store --> gw1
    store --> gw2
    store --> gwN
    gw1 --> pass
    gw2 --> pass
    gwN --> pass
```

This is done in the `build_o_cu_up()` function, which creates the gateways and passes pointers to the CU-UP configuration.

**Sources:** [apps/units/o_cu_up/o_cu_up_builder.cpp:92-126]()

## Standalone DU Application

### Component Architecture

The standalone DU application (`apps/du/du.cpp`) implements the distributed unit, connecting to a remote CU via F1-C and F1-U.

```mermaid
graph TB
    subgraph "du Application"
        main_du["main()"]
        
        subgraph "Infrastructure"
            workers_du["worker_manager"]
            timers_du["timer_manager<br/>PHY-driven"]
            io_broker_du["io_broker"]
            du_clock["du_high_clock_controller<br/>PHY slot ticks"]
        end
        
        subgraph "Unit"
            o_du_unit["flexible_o_du_unit<br/>DU-high + PHY layers"]
        end
        
        subgraph "Network Clients"
            f1c_client["f1c_connection_client<br/>SCTP to CU-CP"]
            f1u_gw_du["f1u_du_udp_gateway<br/>Multiple sockets by QoS"]
        end
        
        subgraph "Physical Layer"
            phy_iface["PHY interface<br/>Radio hardware"]
        end
    end
    
    main_du --> workers_du
    main_du --> timers_du
    main_du --> du_clock
    
    workers_du --> o_du_unit
    timers_du --> o_du_unit
    du_clock --> o_du_unit
    
    o_du_unit --> f1c_client
    o_du_unit --> f1u_gw_du
    o_du_unit --> phy_iface
    
    f1c_client -.F1-C.-> CU_EXT["External CU-CP"]
    f1u_gw_du -.F1-U.-> CU_UP_EXT["External CU-UP"]
    phy_iface --> RADIO["Radio Frontend"]
```

**Sources:** [apps/du/du.cpp:282-438]()

### F1-C Client Connection

The DU connects to the CU-CP as an F1-C client:

```cpp
// Instantiate F1-C client gateway.
std::unique_ptr<srs_du::f1c_connection_client> f1c_gw =
    create_f1c_client_gateway(du_cfg.f1ap_cfg.cu_cp_address,
                              du_cfg.f1ap_cfg.bind_address,
                              *epoll_broker,
                              workers.get_du_high_executor_mapper().f1c_rx_executor(),
                              *du_pcaps.f1ap);
```

The `cu_cp_address` and `bind_address` are configured in [du_appconfig.h]() as part of `f1ap_appconfig`.

**Sources:** [apps/du/du.cpp:316-321](), [apps/du/du_appconfig.h:41-46]()

### PHY-Driven Timing

Unlike CU applications which use system timers, the DU uses PHY-driven timing:

```cpp
// Create a IO timer source.
auto time_ctrl =
    srs_du::create_du_high_clock_controller(app_timers, *epoll_broker, workers.get_timer_source_executor());
```

The `du_high_clock_controller` receives slot ticks from the physical layer, ensuring tight synchronization between the MAC scheduler and radio timing.

**Sources:** [apps/du/du.cpp:307-308]()

### F1-U Gateway with GTP-U Demux

The DU creates an F1-U gateway with GTP-U demultiplexing similar to the CU:

```cpp
// Create F1-U GW.
// > Create GTP-U Demux.
gtpu_demux_creation_request du_f1u_gtpu_msg   = {};
du_f1u_gtpu_msg.cfg.warn_on_drop              = true;
du_f1u_gtpu_msg.cfg.queue_size                = du_cfg.f1u_cfg.pdu_queue_size;
du_f1u_gtpu_msg.gtpu_pcap                     = du_pcaps.f1u.get();
std::unique_ptr<gtpu_demux> du_f1u_gtpu_demux = create_gtpu_demux(du_f1u_gtpu_msg);

// > Create UDP gateway(s).
gtpu_gateway_maps f1u_gw_maps;
for (const f1u_socket_appconfig& sock_cfg : du_cfg.f1u_cfg.f1u_sockets.f1u_socket_cfg) {
  // ... create UDP gateway per socket config
  f1u_gw_maps.add_gtpu_gateway(sock_cfg.sst, sock_cfg.sd, sock_cfg.five_qi, std::move(f1u_gw));
}

// > Create F1-U split connector.
std::unique_ptr<srs_du::f1u_du_udp_gateway> du_f1u_conn = srs_du::create_split_f1u_gw(/*...*/);
```

**Sources:** [apps/du/du.cpp:324-352]()

## Cross-Cutting Patterns

### Application Unit Pattern

All applications use an "application unit" abstraction that encapsulates the lifecycle of a major component:

| Application | Unit Class | Factory Function | Key Methods |
|-------------|-----------|------------------|-------------|
| All | `o_cu_cp_application_unit` | `create_o_cu_cp_application_unit()` | `on_parsing_configuration_registration()`, `on_configuration_parameters_autoderivation()`, `create_o_cu_cp()` |
| All (except CU-CP) | `o_cu_up_application_unit` | `create_o_cu_up_application_unit()` | `on_parsing_configuration_registration()`, `on_configuration_parameters_autoderivation()`, `create_o_cu_up_unit()` |
| gNB, DU | `flexible_o_du_application_unit` | `create_flexible_o_du_application_unit()` | `on_parsing_configuration_registration()`, `on_configuration_parameters_autoderivation()`, `create_flexible_o_du_unit()` |

These units follow a consistent lifecycle:
1. **Construction**: Created with application name identifier
2. **Configuration Registration**: Register CLI11 schema via `on_parsing_configuration_registration()`
3. **Autoderivation**: Derive default parameters via `on_configuration_parameters_autoderivation()`
4. **Validation**: Validate configuration via `on_configuration_validation()`
5. **Logger Registration**: Register loggers via `on_loggers_registration()`
6. **Creation**: Create the actual unit with dependencies via `create_*()`

**Sources:** [apps/gnb/gnb.cpp:237-244](), [apps/cu/cu.cpp:226-230]()

### Worker Manager Configuration

All applications configure the `worker_manager` with parameters from `expert_execution_appconfig`:

```cpp
void fill_*_worker_manager_config(worker_manager_config& config, const *_appconfig& app_cfg)
{
  config.nof_main_pool_threads     = app_cfg.expert_execution_cfg.threads.main_pool.nof_threads;
  config.main_pool_task_queue_size = app_cfg.expert_execution_cfg.threads.main_pool.task_queue_size;
  config.main_pool_backoff_period =
      std::chrono::microseconds{app_cfg.expert_execution_cfg.threads.main_pool.backoff_period};
  config.main_pool_affinity_cfg = app_cfg.expert_execution_cfg.affinities.main_pool_cpu_cfg;
}
```

Each application has a corresponding translator function:
- `fill_gnb_worker_manager_config()` for gNB
- `fill_cu_worker_manager_config()` for CU and CU-UP
- `fill_cu_cp_worker_manager_config()` for CU-CP
- `fill_du_worker_manager_config()` for DU

**Sources:** [apps/gnb/gnb_appconfig_translators.cpp:30-40](), [apps/cu/cu.cpp:174-181](), [apps/du/du.cpp:164-169]()

### Operation Controller Pattern

All major components use the operation controller interface for lifecycle management:

```mermaid
sequenceDiagram
    participant APP as Application
    participant CTRL as Operation Controller
    participant COMP as Component
    
    Note over APP,COMP: Startup Phase
    APP->>CTRL: get_operation_controller()
    APP->>CTRL: start()
    CTRL->>COMP: Begin processing
    
    Note over APP,COMP: Running Phase
    COMP->>COMP: Process events and data
    
    Note over APP,COMP: Shutdown Phase
    APP->>CTRL: stop()
    CTRL->>COMP: Stop processing
    CTRL->>COMP: Wait for threads
    CTRL->>APP: Return when stopped
```

The sequence is consistent across all components:
1. CU-CP: `o_cucp_obj.get_operation_controller().start()` → ... → `.stop()`
2. CU-UP: `o_cuup_obj.unit->get_operation_controller().start()` → ... → `.stop()`
3. DU: `du_inst.get_operation_controller().start()` → ... → `.stop()`

**Sources:** [apps/gnb/gnb.cpp:532-578](), [apps/cu/cu.cpp:454-520](), [apps/du/du.cpp:412-437]()

### Metrics Infrastructure Pattern

All applications follow the same metrics infrastructure setup:

1. **Create Notifier Proxy**: `metrics_notifier_proxy_impl metrics_notifier_forwarder`
2. **Build Executor Metrics**: `build_executor_metrics_service()` returns service and metrics configs
3. **Collect Unit Metrics**: Each unit's `create_*()` returns metrics in a vector
4. **Create Metrics Manager**: Pass all metrics configs to `metrics_manager` constructor
5. **Connect Forwarder**: `metrics_notifier_forwarder.connect(metrics_mngr)`
6. **Start**: `metrics_mngr.start()` begins periodic collection
7. **Stop**: `metrics_mngr.stop()` on shutdown

**Sources:** [apps/gnb/gnb.cpp:363-509](), [apps/cu/cu.cpp:323-492](), [apps/du/du.cpp:286-417]()

### PCAP Management Pattern

All applications create PCAPs with cleanup handlers:

```cpp
auto on_pcap_close = make_scope_exit([&logger]() { logger.info("PCAP files successfully closed."); });
// ... create PCAPs ...
auto on_pcap_close_init = make_scope_exit([&logger]() { logger.info("Closing PCAP files..."); });
```

The scope guards ensure PCAPs are closed in reverse order of creation. Additionally, PCAPs register with the `cleanup_signal_dispatcher` to handle emergency termination.

**Sources:** [apps/gnb/gnb.cpp:392-401](), [apps/cu/cu.cpp:349-354](), [apps/du/du.cpp:310-313]()

## Summary

The five application binaries in the srsRAN_Project repository provide flexible deployment options for 5G gNodeBs:

- **Monolithic gNB**: Single-process with all functions, ideal for small cells and testing
- **Combined CU**: Split from DU but co-located CU-CP and CU-UP
- **Standalone CU-CP**: Control plane only for disaggregated architectures
- **Standalone CU-UP**: User plane only for disaggregated architectures
- **Standalone DU**: Distributed unit connecting to remote CU

All applications share common patterns: signal handling, configuration parsing with CLI11, logging with srslog, worker management, operation controllers, metrics infrastructure, and PCAP management. The main differences lie in:
- Which protocol units are instantiated
- Whether connections are local (in-memory) or network-based
- Timing source (PHY-driven for DU, system timer for CU)
- Server vs. client roles for F1-C and E1 interfaces

**Sources:** [apps/gnb/gnb.cpp](), [apps/cu/cu.cpp](), [apps/cu_cp/cu_cp.cpp](), [apps/cu_up/cu_up.cpp](), [apps/du/du.cpp]()

---

# Page: Application Configuration System

# Application Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This document describes the configuration system used across all srsRAN applications (gNB, CU, CU-CP, CU-UP, DU). The configuration system handles command-line arguments, YAML configuration files, parameter validation, auto-derivation of dependent parameters, and translation to runtime configurations.

For information about the application binaries and their initialization sequences, see [gNB Application Suite](#2.1). For worker management and executor configuration, see [Worker Management and Executors](#2.3).

## Configuration Lifecycle

The configuration system processes user inputs through a multi-stage pipeline that ensures all parameters are valid and consistent before the application starts.

```mermaid
flowchart TB
    subgraph "Stage 1: Schema Definition"
        A["CLI::App instance<br/>create_yaml_config_parser()"]
        B["configure_cli11_with_*_appconfig_schema()"]
        C["Application Unit Registration<br/>on_parsing_configuration_registration()"]
        A --> B
        B --> C
    end
    
    subgraph "Stage 2: Parsing"
        D["CLI11_PARSE(app, argc, argv)"]
        E["Parse YAML Config Files<br/>-c flag, up to 10 files"]
        F["Parse Command-Line Args<br/>Override YAML values"]
        G["Populate *_appconfig structs"]
        D --> E
        E --> F
        F --> G
    end
    
    subgraph "Stage 3: Autoderivation"
        H["autoderive_*_parameters_after_parsing()"]
        I["Application Unit Autoderivation<br/>on_configuration_parameters_autoderivation()"]
        J["Compute Dependent Parameters"]
        H --> I
        I --> J
    end
    
    subgraph "Stage 4: Validation"
        K["validate_appconfig()"]
        L["Application Unit Validation<br/>on_configuration_validation()"]
        M["validate_logger_appconfig()"]
        N["validate_expert_execution_appconfig()"]
        K --> M
        K --> N
        L --> K
    end
    
    subgraph "Stage 5: Translation & Usage"
        O["fill_*_worker_manager_config()"]
        P["generate_cu_up_config()"]
        Q["Application Components<br/>Use Runtime Configs"]
        O --> Q
        P --> Q
    end
    
    C --> D
    G --> H
    J --> K
    N --> O
```

**Configuration Processing Flow**

The lifecycle progresses through five distinct stages with specific function calls at each stage. Each application (gNB, CU, DU) follows this same pattern.

Sources: [apps/gnb/gnb.cpp:226-292](), [apps/cu/cu.cpp:215-258](), [apps/du/du.cpp:180-216]()

## Configuration Structure Organization

Each application maintains a hierarchical configuration structure with common and application-specific components.

```mermaid
classDiagram
    class gnb_appconfig {
        +logger_appconfig log_cfg
        +tracer_appconfig trace_cfg
        +metrics_appconfig metrics_cfg
        +gnb_id_t gnb_id
        +string ran_node_name
        +buffer_pool_appconfig buffer_pool_config
        +expert_execution_appconfig expert_execution_cfg
        +optional~hal_appconfig~ hal_config
        +remote_control_appconfig remote_control_config
        +bool enable_dryrun
    }
    
    class cu_appconfig {
        +logger_appconfig log_cfg
        +tracer_appconfig trace_cfg
        +expert_execution_appconfig expert_execution_cfg
        +f1u_sockets_appconfig f1u_cfg
        +cu_f1ap_appconfig f1ap_cfg
        +buffer_pool_appconfig buffer_pool_config
        +remote_control_appconfig remote_control_config
        +metrics_appconfig metrics_cfg
        +bool enable_dryrun
    }
    
    class du_appconfig {
        +logger_appconfig log_cfg
        +tracer_appconfig trace_cfg
        +metrics_appconfig metrics_cfg
        +f1ap_appconfig f1ap_cfg
        +f1u_appconfig f1u_cfg
        +buffer_pool_appconfig buffer_pool_config
        +expert_execution_appconfig expert_execution_cfg
        +optional~hal_appconfig~ hal_config
        +remote_control_appconfig remote_control_config
        +bool enable_dryrun
    }
    
    class expert_execution_appconfig {
        +cpu_affinities_appconfig affinities
        +expert_threads_appconfig threads
    }
    
    class metrics_appconfig {
        +app_resource_usage_config rusage_config
        +metrics_appconfig metrics_service_cfg
        +executor_metrics_config executors_metrics_cfg
        +bool autostart_stdout_metrics
    }
    
    class cpu_affinities_appconfig {
        +os_sched_affinity_config main_pool_cpu_cfg
    }
    
    class expert_threads_appconfig {
        +main_thread_pool_appconfig main_pool
    }
    
    gnb_appconfig --> expert_execution_appconfig
    gnb_appconfig --> metrics_appconfig
    cu_appconfig --> expert_execution_appconfig
    du_appconfig --> expert_execution_appconfig
    expert_execution_appconfig --> cpu_affinities_appconfig
    expert_execution_appconfig --> expert_threads_appconfig
```

**Application Configuration Hierarchy**

Each application config struct aggregates common sub-configurations plus application-specific settings. The `expert_execution_appconfig` is shared across all applications.

Sources: [apps/gnb/gnb_appconfig.h:52-76](), [apps/cu/cu_appconfig.h:55-77](), [apps/du/du_appconfig.h:64-88](), [apps/services/worker_manager/worker_manager_appconfig.h:29-58]()

## CLI11 Schema Definition System

The configuration system uses the CLI11 library to define command-line schemas. Each configuration category has a dedicated schema function that registers options with CLI11.

```mermaid
flowchart LR
    subgraph "Top-Level Schema"
        A["configure_cli11_with_gnb_appconfig_schema()"]
    end
    
    subgraph "Common Subsystem Schemas"
        B["configure_cli11_with_logger_appconfig_schema()"]
        C["configure_cli11_with_worker_manager_appconfig_schema()"]
        D["configure_cli11_with_buffer_pool_appconfig_schema()"]
        E["configure_cli11_with_metrics_appconfig_schema()"]
        F["configure_cli11_with_remote_control_appconfig_schema()"]
    end
    
    subgraph "Application Unit Schemas"
        G["o_cu_cp_app_unit->on_parsing_configuration_registration()"]
        H["o_cu_up_app_unit->on_parsing_configuration_registration()"]
        I["o_du_app_unit->on_parsing_configuration_registration()"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
```

**Schema Registration Flow for gNB Application**

The top-level schema function delegates to specialized functions for each configuration subsystem, creating a modular and reusable schema definition.

Sources: [apps/gnb/gnb_appconfig_cli11_schema.cpp:58-106](), [apps/gnb/gnb.cpp:233-244]()

### Schema Definition Pattern

Each schema function follows a consistent pattern:

| Function | CLI11 Method | Description |
|----------|--------------|-------------|
| `add_option(app, name, var, desc)` | `CLI::App::add_option()` | Register a simple configuration option |
| `add_subcommand(app, name, desc)` | `CLI::App::add_subcommand()` | Create a hierarchical configuration section |
| `add_option_function<T>(app, name, callback, desc)` | Custom parsing callback | Parse complex types (e.g., CPU masks) |
| `app.add_flag(name, var, desc)` | `CLI::App::add_flag()` | Register boolean flag options |

The schema functions populate the configuration structs directly through references. For example:

```cpp
// From gnb_appconfig_cli11_schema.cpp
add_option(app, "--gnb_id", gnb_cfg.gnb_id.id, "gNodeB identifier")->capture_default_str();
add_option(app, "--ran_node_name", gnb_cfg.ran_node_name, "RAN node name")->capture_default_str();
```

Sources: [apps/gnb/gnb_appconfig_cli11_schema.cpp:58-106](), [apps/services/worker_manager/worker_manager_cli11_schema.cpp:32-88]()

## YAML Configuration Files

The system supports YAML configuration files through CLI11's custom formatter. Applications can load up to 10 configuration files specified via the `-c` flag, with later files overriding earlier values.

### YAML Parser Initialization

```mermaid
sequenceDiagram
    participant Main as main()
    participant CLI11 as CLI::App
    participant Parser as create_yaml_config_parser()
    participant Schema as configure_cli11_*_schema()
    
    Main->>CLI11: Create CLI::App instance
    Main->>Parser: app.config_formatter()
    Parser-->>CLI11: YAML config parser installed
    Main->>CLI11: app.set_config("-c,", config_file, ...)
    Note over CLI11: Allow up to MAX_CONFIG_FILES (10)
    Main->>Schema: Configure schema
    Main->>CLI11: CLI11_PARSE(app, argc, argv)
    CLI11->>Parser: Parse YAML files
    Parser-->>Schema: Populate config structs
```

**YAML Configuration Loading Sequence**

The YAML parser is registered before schema configuration, allowing CLI11 to automatically parse YAML files when the `-c` flag is encountered.

Sources: [apps/gnb/gnb.cpp:227-229](), [apps/cu/cu.cpp:216-220](), [apps/du/du.cpp:181-185]()

### Configuration File Concatenation

Applications support multiple configuration files through the `MAX_CONFIG_FILES` constant:

```cpp
// From gnb.cpp:91
static constexpr unsigned MAX_CONFIG_FILES = 10;

// From gnb.cpp:98
app.set_config("-c,", config_file, "Read config from file", false)->expected(1, MAX_CONFIG_FILES);
```

When multiple files are provided, they are processed in order, with later files overriding earlier values for the same parameters.

Sources: [apps/gnb/gnb.cpp:91-98](), [apps/cu/cu.cpp:91-98](), [apps/du/du.cpp:81-88]()

## Configuration Autoderivation

Autoderivation automatically computes dependent configuration parameters based on user-provided values. This reduces configuration complexity and prevents inconsistencies.

### Autoderivation Categories

```mermaid
flowchart TB
    subgraph "Application-Level Autoderivation"
        A["autoderive_gnb_parameters_after_parsing()"]
        B["autoderive_du_parameters_after_parsing()"]
        C["Manage optional HAL config<br/>manage_hal_optional()"]
        D["Configure default F1-U<br/>configure_default_f1u()"]
    end
    
    subgraph "Cross-Component Autoderivation"
        E["autoderive_slicing_args()"]
        F["autoderive_supported_tas_for_amf_from_du_cells()"]
        G["autoderive_cu_up_parameters_after_parsing()"]
    end
    
    subgraph "Unit-Level Autoderivation"
        H["o_du_app_unit->on_configuration_parameters_autoderivation()"]
        I["o_cu_cp_app_unit->on_configuration_parameters_autoderivation()"]
        J["o_cu_up_app_unit->on_configuration_parameters_autoderivation()"]
    end
    
    A --> C
    B --> D
    E --> F
    F --> G
    A --> E
    A --> H
    A --> I
    A --> J
```

**Autoderivation Function Call Graph**

Autoderivation occurs at multiple levels: application-specific, cross-component, and unit-specific. Each level handles different aspects of parameter derivation.

Sources: [apps/gnb/gnb.cpp:246-270](), [apps/gnb/gnb_appconfig_cli11_schema.cpp:108-137](), [apps/du/du_appconfig_cli11_schema.cpp:118-134]()

### Autoderivation Examples

**Slicing Configuration Autoderivation**

The gNB application automatically ensures that CU-CP serves all slices configured in DU cells:

```cpp
// From gnb_appconfig_cli11_schema.cpp:180-199
static void autoderive_slicing_args(du_high_unit_config& du_hi_cfg, cu_cp_unit_config& cu_cp_config)
{
  std::vector<s_nssai_t> du_slices;
  // Collect all unique slices from DU cells
  for (const auto& cell_cfg : du_hi_cfg.cells_cfg) {
    for (const auto& slice : cell_cfg.cell.slice_cfg) {
      s_nssai_t nssai{slice_service_type{slice.sst}, slice_differentiator::create(slice.sd).value()};
      if (du_slices.end() == std::find(du_slices.begin(), du_slices.end(), nssai)) {
        du_slices.push_back(nssai);
      }
    }
  }
  // Ensure CU-CP serves all DU slices
  for (const auto& slice : du_slices) {
    if (cu_cp_config.slice_cfg.end() == 
        std::find(cu_cp_config.slice_cfg.begin(), cu_cp_config.slice_cfg.end(), slice)) {
      cu_cp_config.slice_cfg.push_back(slice);
    }
  }
}
```

**Tracking Area Autoderivation**

When no core network is configured (`no_core` mode) or default TAs are used, the system derives supported tracking areas from DU cell configuration:

```cpp
// From gnb_appconfig_cli11_schema.cpp:115-137
void autoderive_supported_tas_for_amf_from_du_cells(const du_high_unit_config& du_hi_cfg,
                                                     cu_cp_unit_config&         cu_cp_cfg)
{
  if (du_hi_cfg.cells_cfg.empty()) {
    return;
  }
  
  // Clear and derive from DU cells
  cu_cp_cfg.amf_config.amf.supported_tas.clear();
  cu_cp_cfg.amf_config.amf.is_default_supported_tas = false;
  
  for (const auto& cell : du_hi_cfg.cells_cfg) {
    cu_cp_unit_supported_ta_item supported_ta;
    supported_ta.tac = cell.cell.tac;
    supported_ta.plmn_list.push_back({cell.cell.plmn, {cu_cp_unit_plmn_item::tai_slice_t{1}}});
    cu_cp_cfg.amf_config.amf.supported_tas.push_back(supported_ta);
  }
}
```

Sources: [apps/gnb/gnb_appconfig_cli11_schema.cpp:115-137](), [apps/gnb/gnb_appconfig_cli11_schema.cpp:180-199]()

## Configuration Validation

After autoderivation, the configuration system validates all parameters to ensure they meet application requirements and are internally consistent.

### Validation Architecture

```mermaid
flowchart TB
    subgraph "Top-Level Validation"
        A["validate_appconfig()"]
        B["Application Unit Validation<br/>on_configuration_validation()"]
    end
    
    subgraph "Component Validators"
        C["validate_logger_appconfig()"]
        D["validate_expert_execution_appconfig()"]
        E["validate_hal_config()"]
        F["validate_plmn_and_tacs()"]
    end
    
    subgraph "Validation Failures"
        G["Log Error Messages"]
        H["report_error()<br/>Exit Application"]
    end
    
    A --> C
    A --> D
    A --> E
    B --> F
    
    C -- "Invalid" --> G
    D -- "Invalid" --> G
    E -- "Invalid" --> G
    F -- "Invalid" --> G
    
    G --> H
```

**Configuration Validation Flow**

Validation functions return boolean success indicators. Any validation failure triggers error logging and application termination via `report_error()`.

Sources: [apps/gnb/gnb_appconfig_validators.cpp:42-96](), [apps/gnb/gnb.cpp:286-292]()

### Cross-Component Validation

The `validate_plmn_and_tacs()` function ensures that all DU cell PLMNs and TACs are present in the CU-CP supported tracking areas:

```cpp
// From gnb_appconfig_validators.cpp:59-96
bool validate_plmn_and_tacs(const du_high_unit_config& du_hi_cfg, const cu_cp_unit_config& cu_cp_cfg)
{
  if (cu_cp_cfg.amf_config.no_core) {
    return true;  // Skip validation in no-core mode
  }
  
  // Collect all supported TAs from CU-CP (including extra AMFs)
  std::vector<cu_cp_unit_supported_ta_item> supported_tas;
  for (const auto& supported_ta : cu_cp_cfg.amf_config.amf.supported_tas) {
    supported_tas.push_back(supported_ta);
  }
  for (const auto& amf : cu_cp_cfg.extra_amfs) {
    for (const auto& supported_ta : amf.supported_tas) {
      supported_tas.push_back(supported_ta);
    }
  }
  
  // Validate each DU cell
  bool ret_val = false;
  for (const auto& cell : du_hi_cfg.cells_cfg) {
    for (const auto& supported_ta : supported_tas) {
      for (const auto& plmn_item : supported_ta.plmn_list) {
        if (plmn_item.plmn_id == cell.cell.plmn && supported_ta.tac == cell.cell.tac) {
          ret_val = true;
        }
      }
    }
    
    if (!ret_val) {
      fmt::print("Could not find cell PLMN '{}' and cell TAC '{}' in the CU-CP supported tracking areas list\n",
                 cell.cell.plmn, cell.cell.tac);
      return false;
    }
  }
  
  return ret_val;
}
```

This cross-component validation prevents runtime failures by catching configuration mismatches early.

Sources: [apps/gnb/gnb_appconfig_validators.cpp:59-96]()

## Configuration Translation to Runtime

After validation, configuration structs are translated into runtime configuration formats used by internal components.

### Translation Functions

```mermaid
flowchart LR
    subgraph "Application Configs"
        A["gnb_appconfig"]
        B["cu_appconfig"]
        C["du_appconfig"]
    end
    
    subgraph "Translation Functions"
        D["fill_gnb_worker_manager_config()"]
        E["fill_cu_worker_manager_config()"]
        F["fill_du_worker_manager_config()"]
        G["generate_cu_up_config()"]
        H["generate_cu_up_qos_config()"]
    end
    
    subgraph "Runtime Configs"
        I["worker_manager_config"]
        J["o_cu_up_config"]
        K["cu_up_qos_config"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> I
    E --> I
    F --> I
    
    B --> G
    G --> J
    G --> H
    H --> K
```

**Configuration Translation Architecture**

Translation functions convert application-level configurations into component-specific runtime configurations. The `worker_manager_config` is a common translation target across all applications.

Sources: [apps/gnb/gnb_appconfig_translators.cpp:30-40](), [apps/units/o_cu_up/o_cu_up_builder.cpp:78-157]()

### Worker Manager Translation

The worker manager configuration translation is standardized across applications:

```cpp
// From gnb_appconfig_translators.cpp:30-40
void fill_gnb_worker_manager_config(worker_manager_config& config, const gnb_appconfig& app_cfg)
{
  config.nof_main_pool_threads = app_cfg.expert_execution_cfg.threads.main_pool.nof_threads;
  config.main_pool_task_queue_size = app_cfg.expert_execution_cfg.threads.main_pool.task_queue_size;
  config.main_pool_backoff_period =
      std::chrono::microseconds{app_cfg.expert_execution_cfg.threads.main_pool.backoff_period};
  config.main_pool_affinity_cfg = app_cfg.expert_execution_cfg.affinities.main_pool_cpu_cfg;
}
```

Similar translation functions exist for CU and DU applications, all following the same pattern of extracting values from `expert_execution_appconfig` and populating the `worker_manager_config`.

Sources: [apps/gnb/gnb_appconfig_translators.cpp:30-40](), [apps/cu/cu.cpp:174-181](), [apps/du/du_low_appconfig_translators.cpp:30-40]()

## Configuration Logging

The system provides comprehensive configuration logging at two detail levels based on the CONFIG logger level.

### Configuration Output Formats

```mermaid
flowchart TB
    subgraph "Configuration Logging Decision"
        A["config_logger.debug.enabled()?"]
    end
    
    subgraph "Debug Mode: Full YAML Dump"
        B["YAML::Node node"]
        C["fill_*_appconfig_in_yaml_schema()"]
        D["o_cu_cp_app_unit->dump_config()"]
        E["o_cu_up_app_unit->dump_config()"]
        F["o_du_app_unit->dump_config()"]
        G["config_logger.debug()<br/>YAML::Dump(node)"]
    end
    
    subgraph "Info Mode: Non-Default Values Only"
        H["app.config_to_str(false, false)"]
        I["config_logger.info()<br/>CLI11 formatted output"]
    end
    
    A -- "true" --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    A -- "false" --> H
    H --> I
```

**Configuration Logging Strategy**

The system logs all configuration values (including defaults) when CONFIG logger is set to DEBUG, or only non-default values at INFO level.

Sources: [apps/gnb/gnb.cpp:309-320](), [apps/cu/cu.cpp:275-285](), [apps/du/du.cpp:232-241]()

### YAML Writer Implementation

Each application provides a YAML writer function that serializes the entire configuration hierarchy:

| Function | Purpose | Application |
|----------|---------|-------------|
| `fill_gnb_appconfig_in_yaml_schema()` | Serialize gNB configuration | gNB |
| `fill_cu_appconfig_in_yaml_schema()` | Serialize CU configuration | CU |
| `fill_du_appconfig_in_yaml_schema()` | Serialize DU configuration | DU |

These functions recursively populate YAML nodes with all configuration values, creating a complete representation that can be used for debugging or generating example configuration files.

Sources: [apps/gnb/gnb_appconfig_yaml_writer.cpp:75-91](), [apps/cu/cu_appconfig_yaml_writer.cpp:55-66](), [apps/du/du_appconfig_yaml_writer.cpp:88-102]()

## File Organization

The configuration system follows a consistent file naming and organization pattern across all applications.

### Configuration File Patterns

Each application (`gnb`, `cu`, `cu_cp`, `cu_up`, `du`) maintains the following configuration files:

| File Pattern | Purpose | Example |
|--------------|---------|---------|
| `*_appconfig.h` | Configuration struct definitions | `gnb_appconfig.h` |
| `*_appconfig_cli11_schema.cpp/h` | CLI11 schema registration | `gnb_appconfig_cli11_schema.cpp` |
| `*_appconfig_validators.cpp/h` | Configuration validation | `gnb_appconfig_validators.cpp` |
| `*_appconfig_translators.cpp/h` | Translation to runtime configs | `gnb_appconfig_translators.cpp` |
| `*_appconfig_yaml_writer.cpp/h` | YAML serialization | `gnb_appconfig_yaml_writer.cpp` |

This consistent structure makes the configuration system predictable and maintainable across different applications.

```mermaid
flowchart TB
    subgraph "apps/gnb/"
        A["gnb_appconfig.h"]
        B["gnb_appconfig_cli11_schema.cpp"]
        C["gnb_appconfig_validators.cpp"]
        D["gnb_appconfig_translators.cpp"]
        E["gnb_appconfig_yaml_writer.cpp"]
        F["gnb.cpp"]
    end
    
    subgraph "apps/cu/"
        G["cu_appconfig.h"]
        H["cu_appconfig_cli11_schema.cpp"]
        I["cu_appconfig_validator.cpp"]
        J["cu.cpp"]
        K["cu_appconfig_yaml_writer.cpp"]
    end
    
    subgraph "apps/du/"
        L["du_appconfig.h"]
        M["du_appconfig_cli11_schema.cpp"]
        N["du_appconfig_validators.cpp"]
        O["du_appconfig_translators.cpp"]
        P["du_appconfig_yaml_writer.cpp"]
        Q["du.cpp"]
    end
    
    subgraph "Shared Configuration Components"
        R["apps/helpers/logger/logger_appconfig*"]
        S["apps/services/worker_manager/worker_manager_appconfig*"]
        T["apps/services/buffer_pool/buffer_pool_appconfig*"]
        U["apps/services/metrics/metrics_appconfig*"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    G --> H
    H --> I
    I --> K
    K --> J
    
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
    
    B -.depends on.-> R
    B -.depends on.-> S
    B -.depends on.-> T
    B -.depends on.-> U
    
    H -.depends on.-> R
    H -.depends on.-> S
    
    M -.depends on.-> R
    M -.depends on.-> S
```

**Configuration File Dependency Structure**

Each application has its own configuration files that depend on shared configuration components for common subsystems like logging, worker management, and metrics.

Sources: [apps/gnb/gnb_appconfig.h](), [apps/gnb/gnb_appconfig_cli11_schema.cpp](), [apps/cu/cu_appconfig.h](), [apps/du/du_appconfig.h]()

---

# Page: Worker Management and Executors

# Worker Management and Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This document describes the worker management architecture in srsRAN_Project, which provides thread pools and executor abstractions for concurrent task execution across all application components. The worker manager creates and manages executor pools for different processing paths (control plane, user plane, scheduling, etc.), handles CPU affinity assignment, and coordinates execution resources across CU-CP, CU-UP, and DU layers.

For information about specific protocol layer implementations that use these executors, see [Control Plane Components](#3), [User Plane Components](#4), and [MAC Scheduler](#5). For configuration of the worker manager, see [Application Configuration System](#2.2).

## Architecture Overview

The worker management system is built around the `worker_manager` class, which acts as a central orchestrator for all concurrent execution in srsRAN applications. The worker manager owns thread pools, creates executors for different processing paths, and manages CPU affinity to optimize performance on multi-core systems.

### Core Components

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application<br/>(gnb, cu, du, etc)"]
        APP_CFG["expert_execution_appconfig<br/>User Configuration"]
    end
    
    subgraph "Worker Manager"
        WM_CONFIG["worker_manager_config<br/>Runtime Configuration"]
        WORKER_MGR["worker_manager<br/>Orchestrator"]
        MAIN_POOL["Main Thread Pool<br/>General Purpose Workers"]
    end
    
    subgraph "Executor Mappers"
        CUCP_MAP["cu_cp_executor_mapper<br/>CU-CP Executors"]
        CUUP_MAP["cu_up_executor_mapper<br/>CU-UP Executors"]
        DU_MAP["du_high_executor_mapper<br/>DU Executors"]
        METRICS_EXEC["metrics_executor"]
        CMD_EXEC["cmd_line_executor"]
        TIMER_EXEC["timer_source_executor"]
        PCAP_EXEC["pcap_executors"]
    end
    
    subgraph "Component Usage"
        CUCP["CU-CP<br/>Control Plane"]
        CUUP["CU-UP<br/>User Plane"]
        DU["DU<br/>Scheduler & MAC"]
        METRICS["Metrics Service"]
        CLI["Command Line"]
    end
    
    APP_CFG --> WM_CONFIG
    APP --> WM_CONFIG
    WM_CONFIG --> WORKER_MGR
    WORKER_MGR --> MAIN_POOL
    
    WORKER_MGR --> CUCP_MAP
    WORKER_MGR --> CUUP_MAP
    WORKER_MGR --> DU_MAP
    WORKER_MGR --> METRICS_EXEC
    WORKER_MGR --> CMD_EXEC
    WORKER_MGR --> TIMER_EXEC
    WORKER_MGR --> PCAP_EXEC
    
    CUCP_MAP --> CUCP
    CUUP_MAP --> CUUP
    DU_MAP --> DU
    METRICS_EXEC --> METRICS
    CMD_EXEC --> CLI
```

**Worker Manager Instantiation Pattern**

The worker manager is instantiated during application startup through a multi-stage configuration process where different application units contribute their executor requirements:

Sources: [apps/gnb/gnb.cpp:370-378](), [apps/cu/cu.cpp:330-337](), [apps/du/du.cpp:292-299]()

### Configuration Aggregation

Each application combines configuration from multiple sources before creating the worker manager:

```mermaid
graph LR
    subgraph "Configuration Sources"
        CUCP_UNIT["o_cu_cp_app_unit<br/>fill_worker_manager_config"]
        CUUP_UNIT["o_cu_up_app_unit<br/>fill_worker_manager_config"]
        DU_UNIT["o_du_app_unit<br/>fill_worker_manager_config"]
        APP_CFG["Application Config<br/>fill_gnb_worker_manager_config"]
    end
    
    subgraph "Aggregated Config"
        WM_CFG["worker_manager_config"]
        MAIN_CFG["Main Pool Config"]
        AFFINITY["CPU Affinity Config"]
        UNIT_CFGS["Unit-Specific Configs"]
    end
    
    subgraph "Additional Dependencies"
        TIMERS["app_timers"]
        METRICS_REG["exec_metrics_channel_registry"]
    end
    
    CUCP_UNIT --> UNIT_CFGS
    CUUP_UNIT --> UNIT_CFGS
    DU_UNIT --> UNIT_CFGS
    APP_CFG --> MAIN_CFG
    APP_CFG --> AFFINITY
    
    UNIT_CFGS --> WM_CFG
    MAIN_CFG --> WM_CFG
    AFFINITY --> WM_CFG
    TIMERS --> WM_CFG
    METRICS_REG --> WM_CFG
    
    WM_CFG --> WORKER_MGR["worker_manager<br/>workers"]
```

Sources: [apps/gnb/gnb.cpp:370-378](), [apps/gnb/gnb_appconfig_translators.cpp:30-40]()

## Configuration System

The worker management configuration flows from user-facing YAML/CLI parameters through multiple translation layers to runtime structures.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "User Configuration"
        YAML["YAML Config File"]
        CLI["CLI Arguments"]
    end
    
    subgraph "Application Config Layer"
        APP_CFG["expert_execution_appconfig"]
        CPU_AFF["cpu_affinities_appconfig"]
        THREADS["expert_threads_appconfig"]
        MAIN_POOL_CFG["main_thread_pool_appconfig"]
    end
    
    subgraph "Translation Layer"
        TRANSLATOR["fill_gnb_worker_manager_config<br/>fill_cu_worker_manager_config<br/>fill_du_worker_manager_config"]
    end
    
    subgraph "Runtime Config"
        WM_CFG["worker_manager_config"]
        NOF_THREADS["nof_main_pool_threads"]
        QUEUE_SIZE["main_pool_task_queue_size"]
        BACKOFF["main_pool_backoff_period"]
        AFFINITY_CFG["main_pool_affinity_cfg"]
    end
    
    YAML --> APP_CFG
    CLI --> APP_CFG
    
    APP_CFG --> CPU_AFF
    APP_CFG --> THREADS
    THREADS --> MAIN_POOL_CFG
    
    CPU_AFF --> TRANSLATOR
    MAIN_POOL_CFG --> TRANSLATOR
    
    TRANSLATOR --> NOF_THREADS
    TRANSLATOR --> QUEUE_SIZE
    TRANSLATOR --> BACKOFF
    TRANSLATOR --> AFFINITY_CFG
    
    NOF_THREADS --> WM_CFG
    QUEUE_SIZE --> WM_CFG
    BACKOFF --> WM_CFG
    AFFINITY_CFG --> WM_CFG
```

Sources: [apps/services/worker_manager/worker_manager_appconfig.h:29-57](), [apps/gnb/gnb_appconfig_translators.cpp:30-40]()

### Configuration Parameters

The `expert_execution_appconfig` structure contains user-configurable parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `affinities.main_pool_cpu_cfg.mask` | `os_sched_affinity_bitmask` | Empty | CPU cores assigned to main thread pool |
| `affinities.main_pool_cpu_cfg.pinning_policy` | `sched_affinity_mask_policy` | `mask` | Policy for CPU pinning (mask/last) |
| `threads.main_pool.nof_threads` | `optional<unsigned>` | `std::nullopt` | Number of worker threads (auto if unset) |
| `threads.main_pool.task_queue_size` | `unsigned` | 2048 | Task queue capacity per worker |
| `threads.main_pool.backoff_period` | `unsigned` | 50 | Backoff period in microseconds when queue is empty |

Sources: [apps/services/worker_manager/worker_manager_appconfig.h:29-57]()

### CLI Configuration Schema

The configuration is exposed through CLI11 command-line arguments and YAML configuration:

```
expert_execution:
  affinities:
    main_pool_cpus: "0-7"           # CPU core list
    main_pool_pinning: "mask"       # Pinning policy
  threads:
    main_pool:
      nof_threads: 8                # Thread count (or "auto")
      task_queue_size: 2048         # Queue size
      backoff_period: 50            # Microseconds
```

Sources: [apps/services/worker_manager/worker_manager_cli11_schema.cpp:32-81]()

## Executor Pools and Types

The worker manager provides different executor pools optimized for specific processing paths. Executors are lightweight handles that submit tasks to underlying thread pools, with isolation guarantees between different types.

### Executor Type Hierarchy

```mermaid
graph TB
    subgraph "Worker Manager"
        WORKER_MGR["worker_manager"]
    end
    
    subgraph "Primary Executor Mappers"
        CUCP_MAPPER["cu_cp_executor_mapper<br/>get_cu_cp_executor_mapper()"]
        CUUP_MAPPER["cu_up_executor_mapper<br/>get_cu_up_executor_mapper()"]
        DU_MAPPER["du_high_executor_mapper<br/>get_du_high_executor_mapper()"]
    end
    
    subgraph "CU-CP Executors"
        CUCP_CTRL["NGAP/F1AP/E1AP<br/>Control Executors"]
        CUCP_UE["UE Context Executors"]
        CUCP_E2["E2 RX Executor"]
        CUCP_F1C["F1-C RX Executor"]
    end
    
    subgraph "CU-UP Executors"
        CUUP_E1["E1 RX Executor"]
        CUUP_F1U["F1-U RX Executor"]
        CUUP_N3["N3 RX Executor"]
        CUUP_IO_UL["IO UL Executor"]
        CUUP_CRYPTO["Crypto Executor Pool"]
        CUUP_UE_DL["UE DL Executors"]
        CUUP_UE_UL["UE UL Executors"]
    end
    
    subgraph "DU Executors"
        DU_CELL["Cell Executors"]
        DU_UE_DL["UE DL Executors"]
        DU_UE_UL["UE UL Executors"]
        DU_F1C_RX["F1-C RX Executor"]
        DU_F1U_RX["F1-U RX Executor"]
        DU_E2_RX["E2 RX Executor"]
    end
    
    subgraph "Shared Service Executors"
        METRICS["metrics_executor<br/>get_metrics_executor()"]
        CMD["cmd_line_executor<br/>get_cmd_line_executor()"]
        TIMER["timer_source_executor<br/>get_timer_source_executor()"]
        PCAP["pcap_executors<br/>get_du_pcap_executors()<br/>get_cu_cp_pcap_executors()<br/>get_cu_up_pcap_executors()"]
    end
    
    WORKER_MGR --> CUCP_MAPPER
    WORKER_MGR --> CUUP_MAPPER
    WORKER_MGR --> DU_MAPPER
    WORKER_MGR --> METRICS
    WORKER_MGR --> CMD
    WORKER_MGR --> TIMER
    WORKER_MGR --> PCAP
    
    CUCP_MAPPER --> CUCP_CTRL
    CUCP_MAPPER --> CUCP_UE
    CUCP_MAPPER --> CUCP_E2
    CUCP_MAPPER --> CUCP_F1C
    
    CUUP_MAPPER --> CUUP_E1
    CUUP_MAPPER --> CUUP_F1U
    CUUP_MAPPER --> CUUP_N3
    CUUP_MAPPER --> CUUP_IO_UL
    CUUP_MAPPER --> CUUP_CRYPTO
    CUUP_MAPPER --> CUUP_UE_DL
    CUUP_MAPPER --> CUUP_UE_UL
    
    DU_MAPPER --> DU_CELL
    DU_MAPPER --> DU_UE_DL
    DU_MAPPER --> DU_UE_UL
    DU_MAPPER --> DU_F1C_RX
    DU_MAPPER --> DU_F1U_RX
    DU_MAPPER --> DU_E2_RX
```

Sources: [apps/gnb/gnb.cpp:380-410](), [apps/cu/cu.cpp:339-392](), [apps/du/du.cpp:301-380]()

### Executor Mapper Access Pattern

Components access executors through mapper interfaces returned by the worker manager:

| Method | Returns | Used By | Purpose |
|--------|---------|---------|---------|
| `get_cu_cp_executor_mapper()` | `cu_cp_executor_mapper*` | CU-CP, NGAP, F1AP, E1AP | Control plane message processing |
| `get_cu_up_executor_mapper()` | `cu_up_executor_mapper*` | CU-UP, PDCP, SDAP, GTP-U | User plane data processing |
| `get_du_high_executor_mapper()` | `du_high_executor_mapper*` | DU, MAC, RLC, Scheduler | Scheduling and data plane |
| `get_metrics_executor()` | `task_executor*` | Metrics service | Metrics collection and reporting |
| `get_cmd_line_executor()` | `task_executor*` | Command dispatcher | CLI command processing |
| `get_timer_source_executor()` | `task_executor*` | Timer manager | Timer tick processing |

Sources: [apps/gnb/gnb.cpp:453-461](), [apps/gnb/gnb.cpp:469-477](), [apps/gnb/gnb.cpp:484-495]()

### CU-CP Executor Usage

The CU-CP executor mapper provides executors for control plane operations:

```mermaid
graph LR
    subgraph "External Interfaces"
        AMF["AMF<br/>N2/NGAP"]
        DU["DU<br/>F1-C"]
        CUUP["CU-UP<br/>E1"]
        RIC["RIC<br/>E2"]
    end
    
    subgraph "CU-CP Executor Mapper"
        NGAP_EXEC["ngap_exec<br/>NGAP Processing"]
        F1C_RX["f1c_rx_executor<br/>F1AP RX"]
        E1_RX["e1_rx_executor<br/>E1AP RX"]
        E2_RX["e2_rx_executor<br/>E2AP RX"]
        UE_EXEC["ue_executors<br/>Per-UE Context"]
    end
    
    subgraph "CU-CP Components"
        NGAP_HANDLER["ngap_impl"]
        F1AP_HANDLER["du_processor"]
        E1AP_HANDLER["e1ap_cu_cp"]
        UE_MGR["ue_manager"]
    end
    
    AMF -->|SCTP Messages| NGAP_EXEC
    DU -->|F1AP Messages| F1C_RX
    CUUP -->|E1AP Messages| E1_RX
    RIC -->|E2AP Messages| E2_RX
    
    NGAP_EXEC --> NGAP_HANDLER
    F1C_RX --> F1AP_HANDLER
    E1_RX --> E1AP_HANDLER
    E2_RX --> UE_MGR
    UE_EXEC --> UE_MGR
```

Sources: [apps/gnb/gnb.cpp:453-458](), [apps/cu/cu.cpp:424-430]()

### CU-UP Executor Usage

The CU-UP executor mapper provides executors for user plane data processing with emphasis on separation between uplink and downlink paths:

```mermaid
graph LR
    subgraph "External Interfaces"
        UPF["UPF<br/>N3/GTP-U"]
        DU_F1U["DU<br/>F1-U"]
        CUCP_E1["CU-CP<br/>E1"]
    end
    
    subgraph "CU-UP Executor Mapper"
        N3_RX["n3_rx_executor<br/>GTP-U RX from UPF"]
        F1U_RX["f1u_rx_executor<br/>GTP-U RX from DU"]
        E1_RX["e1_rx_executor<br/>E1AP RX"]
        IO_UL["io_ul_executor<br/>Socket I/O UL"]
        UE_DL["ue_dl_executors<br/>Per-UE Downlink"]
        UE_UL["ue_ul_executors<br/>Per-UE Uplink"]
        CRYPTO["crypto_executors<br/>Security Offload"]
    end
    
    subgraph "CU-UP Components"
        PDCP_TX["PDCP TX Entities"]
        PDCP_RX["PDCP RX Entities"]
        GTPU_N3["GTP-U N3 Tunnel"]
        GTPU_F1U["GTP-U F1-U Tunnel"]
    end
    
    UPF -->|Downlink Data| N3_RX
    DU_F1U -->|Uplink Data| F1U_RX
    CUCP_E1 -->|Control| E1_RX
    
    N3_RX --> PDCP_TX
    F1U_RX --> PDCP_RX
    UE_DL --> PDCP_TX
    UE_UL --> PDCP_RX
    CRYPTO -->|Security Processing| PDCP_TX
    CRYPTO -->|Security Processing| PDCP_RX
    IO_UL --> GTPU_F1U
```

Sources: [apps/gnb/gnb.cpp:469-476](), [apps/cu/cu.cpp:467-475](), [apps/units/o_cu_up/o_cu_up_builder.cpp:86-91]()

### DU Executor Usage

The DU executor mapper provides executors for scheduling, MAC, and RLC processing:

```mermaid
graph LR
    subgraph "External Interfaces"
        CUCP_F1C["CU-CP<br/>F1-C"]
        CUUP_F1U["CU-UP<br/>F1-U"]
        PHY["PHY Layer<br/>Slot Events"]
    end
    
    subgraph "DU Executor Mapper"
        CELL_EXEC["cell_executors<br/>Per-Cell Scheduling"]
        F1C_RX["f1c_rx_executor<br/>F1AP RX"]
        F1U_RX["f1u_rx_executor<br/>F1-U RX"]
        UE_DL["ue_dl_executors<br/>Per-UE DL Path"]
        UE_UL["ue_ul_executors<br/>Per-UE UL Path"]
    end
    
    subgraph "DU Components"
        SCHEDULER["cell_scheduler<br/>Resource Allocation"]
        MAC["MAC Layer<br/>HARQ, Multiplexing"]
        RLC["RLC Entities<br/>Segmentation, ARQ"]
        F1AP["F1AP Handler"]
    end
    
    PHY -->|Slot Indication| CELL_EXEC
    CUCP_F1C -->|Control Messages| F1C_RX
    CUUP_F1U -->|User Data| F1U_RX
    
    CELL_EXEC --> SCHEDULER
    F1C_RX --> F1AP
    F1U_RX --> RLC
    UE_DL --> MAC
    UE_UL --> MAC
```

Sources: [apps/gnb/gnb.cpp:484-495](), [apps/du/du.cpp:373-383]()

## Main Thread Pool Architecture

The main thread pool is a general-purpose worker pool that processes tasks for upper layers (CU-CP, CU-UP, DU-High). It uses a task-stealing architecture with configurable thread count, task queue sizing, and backoff mechanisms.

### Thread Pool Structure

```mermaid
graph TB
    subgraph "Main Thread Pool"
        subgraph "Worker Threads"
            W1["Worker Thread 1<br/>Priority: RT+5"]
            W2["Worker Thread 2<br/>Priority: RT+5"]
            W3["Worker Thread N<br/>Priority: RT+5"]
        end
        
        subgraph "Task Queues"
            Q1["Task Queue 1<br/>Size: 2048"]
            Q2["Task Queue 2<br/>Size: 2048"]
            Q3["Task Queue N<br/>Size: 2048"]
        end
        
        subgraph "Backoff Mechanism"
            BACKOFF["Backoff Timer<br/>50μs default"]
        end
    end
    
    subgraph "Task Submission"
        CUCP["CU-CP Tasks"]
        CUUP["CU-UP Tasks"]
        DU["DU Tasks"]
        OTHER["Other Tasks"]
    end
    
    CUCP --> Q1
    CUCP --> Q2
    CUCP --> Q3
    CUUP --> Q1
    CUUP --> Q2
    CUUP --> Q3
    DU --> Q1
    DU --> Q2
    DU --> Q3
    OTHER --> Q1
    
    W1 --> Q1
    W2 --> Q2
    W3 --> Q3
    
    W1 -.Steal.-> Q2
    W1 -.Steal.-> Q3
    W2 -.Steal.-> Q1
    W2 -.Steal.-> Q3
    
    Q1 -->|Empty| BACKOFF
    Q2 -->|Empty| BACKOFF
    Q3 -->|Empty| BACKOFF
```

Sources: [apps/gnb/gnb_appconfig_translators.cpp:30-40](), [apps/services/worker_manager/worker_manager_appconfig.h:36-43]()

### Thread Count Configuration

The number of main pool threads can be configured explicitly or automatically determined:

| Configuration | Behavior |
|---------------|----------|
| `nof_threads` = `std::nullopt` (default) | Automatic: Uses `std::thread::hardware_concurrency()` |
| `nof_threads` = N | Explicit: Creates exactly N worker threads |
| `nof_threads` = 1 | Single-threaded mode for debugging |

The automatic configuration attempts to balance thread count with available CPU cores, considering CPU affinity settings.

Sources: [apps/services/worker_manager/worker_manager_appconfig.h:36-43](), [apps/services/worker_manager/worker_manager_cli11_schema.cpp:32-43]()

### Task Queue and Backoff

Each worker thread has an associated task queue with configurable capacity. When a queue is empty, the worker enters a backoff state to reduce CPU usage:

**Queue Configuration:**
- **Default Size**: 2048 tasks per queue
- **Behavior**: Bounded queue; submission blocks when full
- **Purpose**: Prevents unbounded memory growth under load

**Backoff Mechanism:**
- **Default Period**: 50 microseconds
- **Trigger**: Queue empty after polling
- **Purpose**: Reduce CPU consumption during idle periods
- **Implementation**: Uses `std::this_thread::sleep_for()`

Sources: [apps/gnb/gnb_appconfig_translators.cpp:30-40](), [apps/services/worker_manager/worker_manager_appconfig.h:36-43]()

## CPU Affinity Management

The worker manager supports CPU affinity configuration to pin worker threads to specific CPU cores, optimizing cache locality and reducing context switching overhead.

### Affinity Configuration Structure

```mermaid
graph TB
    subgraph "Affinity Configuration"
        AFFINITY_CFG["os_sched_affinity_config"]
        MASK_TYPE["mask_type<br/>sched_affinity_mask_types::main"]
        MASK["mask<br/>os_sched_affinity_bitmask"]
        POLICY["pinning_policy<br/>sched_affinity_mask_policy"]
    end
    
    subgraph "Mask Types"
        MAIN["main<br/>Main thread pool"]
        L2_CELL["l2_cell<br/>Cell-specific L2"]
        RU["ru<br/>Radio Unit"]
        LOW_PHY["low_phy<br/>Lower PHY"]
    end
    
    subgraph "Pinning Policies"
        MASK_POLICY["mask<br/>Use configured CPU mask"]
        LAST_POLICY["last<br/>Allocate from end"]
    end
    
    subgraph "CPU Assignment"
        CPU0["CPU 0"]
        CPU1["CPU 1"]
        CPU2["CPU 2"]
        CPU3["CPU 3"]
        CPUN["CPU N"]
    end
    
    AFFINITY_CFG --> MASK_TYPE
    AFFINITY_CFG --> MASK
    AFFINITY_CFG --> POLICY
    
    MASK_TYPE --> MAIN
    POLICY --> MASK_POLICY
    POLICY --> LAST_POLICY
    
    MASK -->|Affinity| CPU0
    MASK -->|Affinity| CPU1
    MASK -->|Affinity| CPU2
```

Sources: [apps/services/worker_manager/worker_manager_appconfig.h:29-33](), [apps/services/worker_manager/os_sched_affinity_manager.h]()

### Affinity Assignment Patterns

The affinity system supports multiple assignment patterns for different deployment scenarios:

**Explicit Mask Policy:**
```yaml
expert_execution:
  affinities:
    main_pool_cpus: "0-7"        # Workers pinned to cores 0-7
    main_pool_pinning: "mask"
```

Workers are assigned to the specified CPU cores in round-robin fashion. If there are more workers than CPUs in the mask, workers share cores.

**Last Policy:**
```yaml
expert_execution:
  affinities:
    main_pool_cpus: "0-15"       # Available CPU range
    main_pool_pinning: "last"
```

Workers are assigned from the highest-numbered CPUs in the mask, useful for isolating workers from system processes typically pinned to lower-numbered cores.

Sources: [apps/services/worker_manager/worker_manager_cli11_schema.cpp:45-65]()

### Affinity Application in Different Applications

Different applications configure affinity based on their deployment context:

| Application | Typical Affinity | Rationale |
|-------------|------------------|-----------|
| Monolithic gNB | Cores 0-N (all cores) | Needs resources for all layers (CU-CP, CU-UP, DU) |
| Split CU | Cores 0-7 | Control/user plane only, moderate load |
| Split DU | Cores 0-15 | Scheduling and MAC require more resources |
| CU-CP only | Cores 0-3 | Control plane signaling, lower throughput |
| CU-UP only | Cores 0-7 | User plane data processing, higher throughput |

Sources: [apps/gnb/gnb.cpp:380-383](), [apps/cu/cu.cpp:340-342](), [apps/du/du.cpp:302-304]()

## Executor Usage Patterns

Components interact with executors through well-defined patterns that ensure thread safety and isolation between processing paths.

### Task Submission Pattern

```mermaid
sequenceDiagram
    participant Component as "Component<br/>(e.g., NGAP)"
    participant Executor as "task_executor"
    participant Queue as "Task Queue"
    participant Worker as "Worker Thread"
    
    Component->>Executor: execute(task)
    Executor->>Queue: enqueue(task)
    
    alt Queue Full
        Queue-->>Executor: Block until space
        Executor-->>Component: Wait
    end
    
    Queue->>Worker: Pop task
    Worker->>Worker: Execute task
    
    alt Task Completes
        Worker->>Queue: Ready for next
    end
    
    alt Queue Empty
        Worker->>Worker: Backoff (50μs)
        Worker->>Queue: Poll again
    end
```

Sources: [apps/gnb/gnb.cpp:453-495]()

### Executor Isolation Example: PDCP Processing

The CU-UP uses separate executors for uplink and downlink PDCP processing to avoid head-of-line blocking:

```mermaid
graph LR
    subgraph "Downlink Path"
        N3_DL["N3 Interface<br/>UPF → CU-UP"]
        PDCP_TX["PDCP TX Entity"]
        DL_EXEC["UE DL Executor"]
        F1U_DL["F1-U Interface<br/>CU-UP → DU"]
    end
    
    subgraph "Uplink Path"
        F1U_UL["F1-U Interface<br/>DU → CU-UP"]
        PDCP_RX["PDCP RX Entity"]
        UL_EXEC["UE UL Executor"]
        N3_UL["N3 Interface<br/>CU-UP → UPF"]
    end
    
    subgraph "Security Processing"
        CRYPTO_POOL["Crypto Executor Pool<br/>Parallel Security Ops"]
    end
    
    N3_DL --> PDCP_TX
    PDCP_TX -->|Submit Task| DL_EXEC
    DL_EXEC --> PDCP_TX
    PDCP_TX --> CRYPTO_POOL
    CRYPTO_POOL --> PDCP_TX
    PDCP_TX --> F1U_DL
    
    F1U_UL --> PDCP_RX
    PDCP_RX -->|Submit Task| UL_EXEC
    UL_EXEC --> PDCP_RX
    PDCP_RX --> CRYPTO_POOL
    CRYPTO_POOL --> PDCP_RX
    PDCP_RX --> N3_UL
```

This pattern ensures that:
- Downlink processing doesn't block uplink processing
- Security operations can be parallelized across multiple executors
- Per-UE isolation is maintained (each UE has its own executor)

Sources: [apps/units/o_cu_up/o_cu_up_builder.cpp:86-91](), [apps/units/o_cu_up/o_cu_up_builder.cpp:136-149]()

### Executor Isolation Example: Scheduler

The DU uses cell-specific executors for scheduling to ensure that scheduling decisions for one cell don't impact others:

```mermaid
graph TB
    subgraph "Slot Indication"
        PHY["PHY Layer<br/>Slot Events"]
    end
    
    subgraph "Cell 0 Scheduling"
        CELL0_EXEC["Cell 0 Executor"]
        SCHED0["cell_scheduler<br/>Cell 0"]
        UE0_ALLOC["ue_cell_grid_allocator<br/>Cell 0"]
    end
    
    subgraph "Cell 1 Scheduling"
        CELL1_EXEC["Cell 1 Executor"]
        SCHED1["cell_scheduler<br/>Cell 1"]
        UE1_ALLOC["ue_cell_grid_allocator<br/>Cell 1"]
    end
    
    subgraph "Common Resources"
        MAIN_POOL["Main Thread Pool"]
    end
    
    PHY -->|Slot 0| CELL0_EXEC
    PHY -->|Slot 0| CELL1_EXEC
    
    CELL0_EXEC --> SCHED0
    SCHED0 --> UE0_ALLOC
    
    CELL1_EXEC --> SCHED1
    SCHED1 --> UE1_ALLOC
    
    CELL0_EXEC -.Backed by.-> MAIN_POOL
    CELL1_EXEC -.Backed by.-> MAIN_POOL
```

This ensures:
- Cell scheduling is lock-free (no contention between cells)
- Scheduling deadlines can be met independently per cell
- Load balancing across main pool threads

Sources: [apps/gnb/gnb.cpp:484-495](), [apps/du/du.cpp:373-383]()

## Integration with Application Services

The worker manager integrates with several application-level services that require execution resources.

### Metrics Service Integration

```mermaid
graph LR
    subgraph "Metrics Flow"
        PRODUCERS["Metrics Producers<br/>(CU-CP, CU-UP, DU)"]
        METRICS_MGR["metrics_manager"]
        METRICS_EXEC["metrics_executor"]
        CONSUMERS["Metrics Consumers<br/>(Log, JSON, E2)"]
    end
    
    subgraph "Worker Manager"
        WORKER_MGR["worker_manager"]
        MAIN_POOL["Main Thread Pool"]
    end
    
    PRODUCERS -->|Push Metrics| METRICS_MGR
    METRICS_MGR -->|Submit Aggregation| METRICS_EXEC
    METRICS_EXEC --> MAIN_POOL
    MAIN_POOL -->|Execute| METRICS_MGR
    METRICS_MGR -->|Distribute| CONSUMERS
    
    WORKER_MGR -->|Provides| METRICS_EXEC
```

The metrics executor is used for:
- Periodic metrics collection from producers
- Aggregation of metrics across components
- Distribution to consumers (logging, JSON export, E2 reporting)

Sources: [apps/gnb/gnb.cpp:366-368](), [apps/gnb/gnb.cpp:501-509]()

### Command Line Interface Integration

```mermaid
graph LR
    subgraph "CLI Flow"
        STDIN["stdin<br/>User Input"]
        CMD_DISPATCHER["cmdline_command_dispatcher"]
        CMD_EXEC["cmd_line_executor"]
        COMMANDS["Command Handlers<br/>(UE list, metrics, etc)"]
    end
    
    subgraph "Worker Manager"
        WORKER_MGR["worker_manager"]
        MAIN_POOL["Main Thread Pool"]
    end
    
    subgraph "IO Broker"
        IO_BROKER["io_broker<br/>epoll"]
    end
    
    STDIN -->|Read| IO_BROKER
    IO_BROKER -->|Command String| CMD_DISPATCHER
    CMD_DISPATCHER -->|Submit Command| CMD_EXEC
    CMD_EXEC --> MAIN_POOL
    MAIN_POOL -->|Execute| COMMANDS
    
    WORKER_MGR -->|Provides| CMD_EXEC
```

The command line executor ensures:
- CLI commands don't block the main event loop
- Commands execute on dedicated executor context
- Command processing is isolated from protocol processing

Sources: [apps/gnb/gnb.cpp:526](), [apps/cu/cu.cpp:442-443](), [apps/du/du.cpp:408-409]()

### Timer Integration

```mermaid
graph TB
    subgraph "Timer Management"
        APP_TIMERS["timer_manager<br/>app_timers"]
        TIME_SOURCE["io_timer_source<br/>OR<br/>du_high_clock_controller"]
    end
    
    subgraph "Timer Ticking"
        IO_BROKER["io_broker<br/>System Timer"]
        PHY["PHY<br/>Slot Ticks"]
    end
    
    subgraph "Execution"
        TIMER_EXEC["timer_source_executor"]
        MAIN_POOL["Main Thread Pool"]
    end
    
    subgraph "Timer Users"
        CUCP["CU-CP Timers"]
        CUUP["CU-UP Timers"]
        DU["DU Timers"]
    end
    
    IO_BROKER -->|1ms Tick| TIME_SOURCE
    PHY -->|Slot Tick| TIME_SOURCE
    
    TIME_SOURCE -->|Submit Tick| TIMER_EXEC
    TIMER_EXEC --> MAIN_POOL
    MAIN_POOL -->|Tick| APP_TIMERS
    
    APP_TIMERS -->|Expire| CUCP
    APP_TIMERS -->|Expire| CUUP
    APP_TIMERS -->|Expire| DU
```

Two timer tick sources are supported:
- **System Timer**: Used by CU applications via `io_timer_source` with 1ms granularity
- **PHY Slot Ticks**: Used by DU applications via `du_high_clock_controller` for slot-synchronized timing

Sources: [apps/gnb/gnb.cpp:386-387](), [apps/cu/cu.cpp:345-346](), [apps/du/du.cpp:306-308]()

### PCAP Integration

```mermaid
graph LR
    subgraph "Protocol Layers"
        NGAP["NGAP"]
        F1AP["F1AP"]
        E1AP["E1AP"]
        MAC["MAC"]
        RLC["RLC"]
        GTPU["GTP-U"]
    end
    
    subgraph "PCAP Writers"
        NGAP_PCAP["NGAP PCAP Writer"]
        F1AP_PCAP["F1AP PCAP Writer"]
        E1AP_PCAP["E1AP PCAP Writer"]
        MAC_PCAP["MAC PCAP Writer"]
        RLC_PCAP["RLC PCAP Writer"]
        GTPU_PCAP["GTP-U PCAP Writer"]
    end
    
    subgraph "PCAP Executors"
        CUCP_PCAP_EXEC["cu_cp_pcap_executors"]
        CUUP_PCAP_EXEC["cu_up_pcap_executors"]
        DU_PCAP_EXEC["du_pcap_executors"]
    end
    
    NGAP -->|Write| NGAP_PCAP
    F1AP -->|Write| F1AP_PCAP
    E1AP -->|Write| E1AP_PCAP
    MAC -->|Write| MAC_PCAP
    RLC -->|Write| RLC_PCAP
    GTPU -->|Write| GTPU_PCAP
    
    NGAP_PCAP --> CUCP_PCAP_EXEC
    F1AP_PCAP --> CUCP_PCAP_EXEC
    E1AP_PCAP --> CUCP_PCAP_EXEC
    MAC_PCAP --> DU_PCAP_EXEC
    RLC_PCAP --> DU_PCAP_EXEC
    GTPU_PCAP --> CUUP_PCAP_EXEC
```

PCAP executors serialize packet capture writes to avoid contention on file I/O:
- Each protocol layer has a dedicated PCAP writer
- All PCAP writes for a component (CU-CP, CU-UP, DU) go through shared executors
- This prevents blocking of protocol processing on disk I/O

Sources: [apps/gnb/gnb.cpp:395-401](), [apps/cu/cu.cpp:350-354](), [apps/du/du.cpp:310-313]()

---

**Document Sources:**

[apps/gnb/gnb.cpp:1-582](), [apps/gnb/gnb_appconfig.h:1-78](), [apps/gnb/gnb_appconfig_translators.cpp:1-41](), [apps/gnb/gnb_appconfig_translators.h:1-34](), [apps/gnb/gnb_appconfig_cli11_schema.cpp:1-138](), [apps/cu/cu.cpp:1-524](), [apps/cu/cu_appconfig.h:1-79](), [apps/du/du.cpp:1-441](), [apps/du/du_appconfig.h:1-90](), [apps/du/du_appconfig_cli11_schema.cpp:1-135](), [apps/cu_up/cu_up.cpp:1-443](), [apps/cu_cp/cu_cp.cpp:1-452](), [apps/services/worker_manager/worker_manager_appconfig.h:1-60](), [apps/services/worker_manager/worker_manager_cli11_schema.cpp:1-89](), [apps/units/o_cu_up/o_cu_up_builder.cpp:1-158]()

---

# Page: Control Plane Components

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

# Page: CU-CP Architecture

# CU-CP Architecture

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

This page describes the internal architecture of the CU-CP (Central Unit Control Plane) component, focusing on its main orchestrator (`cu_cp_impl`), internal managers and repositories, event-driven communication patterns, and asynchronous routine execution model. The CU-CP is responsible for control plane signaling with the 5G Core (via NGAP), managing DU connections (via F1AP), coordinating with CU-UPs (via E1AP), and orchestrating UE context and mobility procedures.

For information about the NGAP protocol implementation and AMF interface, see [NGAP and AMF Interface](#3.2). For DU processor details and F1AP handling, see [DU Processor and F1AP](#3.3). For UE lifecycle and mobility management, see [UE Context and Mobility Management](#3.4).

---

## Main Orchestrator: cu_cp_impl

The `cu_cp_impl` class is the central orchestrator of the CU-CP, implementing multiple interface handlers and coordinating all internal components. It follows a repository pattern where specialized managers handle different aspects of the system.

### Core Structure

```mermaid
graph TB
    subgraph "cu_cp_impl [lib/cu_cp/cu_cp_impl.h:64-268]"
        CUCP_IMPL["cu_cp_impl<br/>Main Orchestrator"]
        
        subgraph "Internal Managers"
            UE_MNG["ue_manager<br/>UE Context Management"]
            DU_DB["du_processor_repository<br/>DU Connection Management"]
            CUUP_DB["cu_up_processor_repository<br/>CU-UP Connection Management"]
            NGAP_DB["ngap_repository<br/>AMF Connection Management"]
            MOB_MNG["mobility_manager<br/>Handover & Mobility"]
            CELL_MEAS["cell_meas_manager<br/>Measurement Config"]
        end
        
        subgraph "Event Notifiers/Adapters"
            NGAP_ADAPTER["ngap_cu_cp_adapter"]
            E1AP_ADAPTER["e1ap_cu_cp_adapter"]
            DU_ADAPTER["du_processor_cu_cp_connection_adapter"]
            MOB_ADAPTER["mobility_manager_adapter"]
        end
        
        CONTROLLER["cu_cp_controller<br/>Connection Management"]
        TASK_SCHED["cu_cp_common_task_scheduler<br/>Async Task Execution"]
    end
    
    CUCP_IMPL --> UE_MNG
    CUCP_IMPL --> DU_DB
    CUCP_IMPL --> CUUP_DB
    CUCP_IMPL --> NGAP_DB
    CUCP_IMPL --> MOB_MNG
    CUCP_IMPL --> CELL_MEAS
    CUCP_IMPL --> CONTROLLER
    CUCP_IMPL --> TASK_SCHED
    
    NGAP_ADAPTER -.connects.-> CUCP_IMPL
    E1AP_ADAPTER -.connects.-> CUCP_IMPL
    DU_ADAPTER -.connects.-> CUCP_IMPL
    MOB_ADAPTER -.connects.-> CUCP_IMPL
```

**Main Orchestrator Components**

Sources: [lib/cu_cp/cu_cp_impl.h:64-268](), [lib/cu_cp/cu_cp_impl.cpp:70-124]()

### Class Hierarchy and Interface Implementation

The `cu_cp_impl` class implements multiple interface handlers to coordinate different aspects of the CU-CP:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `cu_cp_ngap_handler` | Handle NGAP events from AMF | `handle_new_initial_context_setup_request()`, `handle_new_pdu_session_resource_setup_request()`, `handle_ue_context_release_command()` |
| `cu_cp_e1ap_event_handler` | Handle E1AP events from CU-UP | `handle_bearer_context_release_request()`, `handle_bearer_context_inactivity_notification()` |
| `cu_cp_du_event_handler` | Handle DU processor events | `handle_rrc_ue_creation()`, `handle_target_cell_sib1_required()` |
| `cu_cp_rrc_ue_interface` | Handle RRC UE lifecycle | `handle_rrc_reestablishment_request()`, `handle_ue_context_transfer()` |
| `cu_cp_mobility_manager_handler` | Handle mobility requests | `handle_intra_cu_handover_request()` |
| `cu_cp_ue_removal_handler` | Handle UE removal | `handle_ue_removal_request()`, `handle_pending_ue_task_cancellation()` |

Sources: [lib/cu_cp/cu_cp_impl.h:64-183](), [lib/cu_cp/cu_cp_impl_interface.h:379-404]()

---

## Internal Managers and Repositories

### UE Manager

The `ue_manager` maintains all active UE contexts across connected DUs. Each UE is represented by a `cu_cp_ue` object that contains RRC state, security context, UP resource manager, and protocol adapters.

```mermaid
graph LR
    subgraph "ue_manager [lib/cu_cp/ue_manager/ue_manager_impl.h]"
        UE_MGR["ue_manager"]
        UE_DB["ue_db<br/>Map: ue_index → cu_cp_ue"]
        
        subgraph "cu_cp_ue Object"
            UE_CTX["ue_context<br/>PLMN, DU index"]
            RRC_UE["rrc_ue_interface*"]
            SEC_MGR["ue_security_manager<br/>AS/NAS Security"]
            UP_MGR["up_resource_manager<br/>PDU Sessions, DRBs"]
            TASK_SCHED_UE["ue_task_scheduler<br/>Per-UE Task Queue"]
        end
        
        UE_MGR --> UE_DB
        UE_DB --> UE_CTX
        UE_DB --> RRC_UE
        UE_DB --> SEC_MGR
        UE_DB --> UP_MGR
        UE_DB --> TASK_SCHED_UE
    end
```

**Key Operations:**
- `add_ue()`: Allocate new UE index and create `cu_cp_ue` object
- `find_ue()` / `find_du_ue()`: Retrieve UE by index
- `remove_ue()`: Clean up UE context
- `get_ue_index()`: Lookup UE by PCI and C-RNTI (for reestablishment)

Sources: [lib/cu_cp/ue_manager/ue_manager_impl.h](), [lib/cu_cp/ue_manager/ue_manager_impl.cpp](), [lib/cu_cp/cu_cp_impl.h:208]()

### DU Processor Repository

The `du_processor_repository` manages multiple DU connections. Each DU is assigned a `du_index_t` and has an associated `du_processor` that handles F1AP and RRC-DU operations for that specific DU.

```mermaid
graph TB
    subgraph "du_processor_repository"
        DU_REPO["du_processor_repository<br/>[lib/cu_cp/du_processor/du_processor_repository.h]"]
        DU_MAP["du_db<br/>Map: du_index → du_context"]
        
        subgraph "du_context Structure"
            DU_PROC["du_processor<br/>DU-specific Logic"]
            F1AP_NOTIF["f1ap_message_notifier<br/>TX to DU"]
            DU_CP_ADAPTER["du_processor_cu_cp_adapter<br/>Event Adapter"]
        end
        
        DU_REPO --> DU_MAP
        DU_MAP --> DU_PROC
        DU_MAP --> F1AP_NOTIF
        DU_MAP --> DU_CP_ADAPTER
        
        subgraph "du_processor_impl"
            F1AP_CU["f1ap_cu<br/>F1AP Handler"]
            RRC_DU["rrc_du<br/>RRC DU Handler"]
            DU_CFG["du_configuration_handler<br/>Cell Config"]
        end
        
        DU_PROC --> F1AP_CU
        DU_PROC --> RRC_DU
        DU_PROC --> DU_CFG
    end
```

**Key Operations:**
- `add_du()`: Create new `du_processor` for incoming F1 connection
- `remove_du()`: Stop DU activity and remove from repository
- `find_du()`: Locate DU by PCI or CGI (for handover target selection)
- `get_du_processor()`: Access DU by index

Sources: [lib/cu_cp/du_processor/du_processor_repository.h:54-120](), [lib/cu_cp/du_processor/du_processor_repository.cpp:36-194](), [lib/cu_cp/cu_cp_impl.h:231]()

### DU Processor Internal Architecture

Each `du_processor_impl` encapsulates the F1AP and RRC-DU logic for a single DU connection:

```mermaid
graph TB
    subgraph "du_processor_impl [lib/cu_cp/du_processor/du_processor_impl.h:43-126]"
        DU_PROC_IMPL["du_processor_impl"]
        
        subgraph "Protocol Handlers"
            F1AP_HANDLER["f1ap_cu<br/>F1AP Protocol Stack"]
            RRC_HANDLER["rrc_du<br/>RRC DU Logic"]
        end
        
        subgraph "Adapters (per UE)"
            F1AP_RRC_CCCH["f1ap_rrc_ul_ccch_adapter<br/>SRB0 UL"]
            F1AP_RRC_DCCH["f1ap_rrc_ul_dcch_adapter_collection<br/>SRB1/SRB2 UL"]
            RRC_F1AP["rrc_ue_f1ap_pdu_adapter<br/>DL RRC Messages"]
        end
        
        DU_CFG_HDLR["du_configuration_handler<br/>Cell Database"]
        
        DU_PROC_IMPL --> F1AP_HANDLER
        DU_PROC_IMPL --> RRC_HANDLER
        DU_PROC_IMPL --> DU_CFG_HDLR
        
        F1AP_HANDLER --> F1AP_RRC_CCCH
        F1AP_HANDLER --> F1AP_RRC_DCCH
        RRC_HANDLER --> RRC_F1AP
    end
    
    UE_MGR_EXT["ue_manager<br/>(External)"]
    CU_CP_NOTIFIER["du_processor_cu_cp_notifier<br/>(External)"]
    
    DU_PROC_IMPL -.uses.-> UE_MGR_EXT
    DU_PROC_IMPL -.notifies.-> CU_CP_NOTIFIER
```

**Key Methods:**
- `handle_du_setup_request()`: Process DU setup and validate cell configurations
- `handle_ue_rrc_context_creation_request()`: Create RRC UE entity when C-RNTI is assigned
- `create_rrc_ue()`: Instantiate RRC UE with adapters connecting F1AP ↔ RRC

Sources: [lib/cu_cp/du_processor/du_processor_impl.h:43-126](), [lib/cu_cp/du_processor/du_processor_impl.cpp:86-364]()

### CU-UP and NGAP Repositories

The `cu_up_processor_repository` and `ngap_repository` follow similar patterns to the DU repository:

| Repository | Entity | Index Type | Protocol Handler | Purpose |
|------------|--------|-----------|------------------|---------|
| `cu_up_processor_repository` | `cu_up_processor` | `cu_up_index_t` | E1AP | Manage CU-UP connections for user plane |
| `ngap_repository` | `ngap_interface` | `amf_index_t` | NGAP | Manage AMF connections (one per PLMN) |

Sources: [lib/cu_cp/cu_up_processor/cu_up_processor_repository.h](), [lib/cu_cp/ngap_repository.h](), [lib/cu_cp/cu_cp_impl.h:234-249]()

---

## Event-Driven Communication via Adapters

The CU-CP uses an **adapter pattern** to decouple components and enable event-driven communication. Adapters translate events from one interface to another, allowing components to remain loosely coupled.

### Adapter Architecture Pattern

```mermaid
graph LR
    subgraph "Producer Component"
        PRODUCER["Protocol Handler<br/>(e.g., NGAP)"]
    end
    
    subgraph "Adapter [lib/cu_cp/adapters/]"
        ADAPTER["Event Adapter<br/>Implements Notifier Interface"]
        CONNECT["connect_cu_cp()"]
    end
    
    subgraph "Consumer Component"
        CONSUMER["Handler Interface<br/>(e.g., cu_cp_ngap_handler)"]
        CU_CP_IMPL["cu_cp_impl"]
    end
    
    PRODUCER -->|"Event"| ADAPTER
    ADAPTER -->|"connect_cu_cp()"| CONNECT
    CONNECT -.stores pointer.-> CONSUMER
    ADAPTER -->|"Forward Call"| CONSUMER
    CONSUMER --> CU_CP_IMPL
```

**Example: NGAP to CU-CP Communication**

Sources: [lib/cu_cp/adapters/ngap_adapters.h](), [lib/cu_cp/adapters/du_processor_adapters.h]()

### Key Adapter Types

```mermaid
graph TB
    subgraph "Adapter Types"
        NGAP_ADAPTER["ngap_cu_cp_adapter<br/>[ngap_adapters.h:31-62]<br/>NGAP → cu_cp_impl"]
        E1AP_ADAPTER["e1ap_cu_cp_adapter<br/>[e1ap_adapters.h]<br/>E1AP → cu_cp_impl"]
        DU_ADAPTER["du_processor_cu_cp_adapter<br/>[du_processor_adapters.h:34-88]<br/>DU Processor → cu_cp_impl"]
        MOB_ADAPTER["mobility_manager_adapter<br/>[mobility_manager_adapters.h]<br/>Mobility Manager → cu_cp_impl"]
        RRC_ADAPTER["rrc_ue_cu_cp_adapter<br/>[rrc_ue_adapters.h]<br/>RRC UE → cu_cp_impl"]
    end
    
    NGAP_ADAPTER -.implements.-> NGAP_NOTIF["ngap_cu_cp_du_repository_notifier"]
    E1AP_ADAPTER -.implements.-> E1AP_NOTIF["e1ap_cu_cp_notifier"]
    DU_ADAPTER -.implements.-> DU_NOTIF["du_processor_cu_cp_notifier"]
    MOB_ADAPTER -.implements.-> MOB_NOTIF["mobility_manager_cu_cp_notifier"]
    RRC_ADAPTER -.implements.-> RRC_NOTIF["rrc_ue_cu_cp_notifier"]
```

**Adapter Connection Flow:**
1. Adapter objects are created as members of `cu_cp_impl`
2. During initialization, adapters call `connect_cu_cp()` or similar methods
3. Adapters store pointers to `cu_cp_impl` handler interfaces
4. When events occur, adapters forward calls to the appropriate handler method

Sources: [lib/cu_cp/cu_cp_impl.cpp:106-113](), [lib/cu_cp/adapters/ngap_adapters.h:31-62](), [lib/cu_cp/adapters/du_processor_adapters.h:34-88]()

### Per-UE Adapters

In addition to component-level adapters, each UE has its own set of adapters stored in the `cu_cp_ue` object:

| Adapter | Direction | Purpose |
|---------|-----------|---------|
| `rrc_ue_cu_cp_adapter` | RRC UE → CU-CP | Notify CU-CP of RRC events (reestablishment, measurements) |
| `rrc_ue_ngap_adapter` | RRC UE → NGAP | Forward NAS messages, notify NGAP of UE events |
| `rrc_ue_measurement_adapter` | RRC UE → Cell Meas Mgr | Report measurement results |

Sources: [lib/cu_cp/ue_manager/cu_cp_ue_impl.cpp](), [lib/cu_cp/adapters/rrc_ue_adapters.h]()

---

## Asynchronous Routine Execution

The CU-CP implements complex multi-step procedures as **asynchronous routines** using coroutines. Each routine is a self-contained async task that coordinates multiple protocol exchanges.

### Routine Architecture

```mermaid
graph TB
    subgraph "Routine Execution Model"
        HANDLER["Handler Method<br/>(e.g., handle_new_pdu_session_resource_setup_request)"]
        ROUTINE["Async Routine Class<br/>(e.g., pdu_session_resource_setup_routine)"]
        CORO["Coroutine operator()<br/>CORO_BEGIN/CORO_AWAIT/CORO_RETURN"]
        
        subgraph "Sub-Procedures"
            E1AP_REQ["E1AP Bearer Context Setup<br/>await response"]
            F1AP_REQ["F1AP UE Context Modification<br/>await response"]
            RRC_REQ["RRC Reconfiguration<br/>await complete"]
        end
    end
    
    HANDLER -->|"launch_async"| ROUTINE
    ROUTINE --> CORO
    CORO -->|"CORO_AWAIT"| E1AP_REQ
    E1AP_REQ -->|"CORO_AWAIT"| F1AP_REQ
    F1AP_REQ -->|"CORO_AWAIT"| RRC_REQ
    RRC_REQ -->|"CORO_RETURN"| RESULT["Response to AMF"]
```

**Routine Example: PDU Session Resource Setup**

Sources: [lib/cu_cp/routines/pdu_session_resource_setup_routine.cpp](), [lib/cu_cp/cu_cp_impl.cpp:643-668]()

### Key Routine Types

The CU-CP implements the following major routine categories:

| Routine Type | Examples | Location |
|--------------|----------|----------|
| Session Management | `pdu_session_resource_setup_routine`, `pdu_session_resource_release_routine`, `pdu_session_resource_modification_routine` | [lib/cu_cp/routines/pdu_session_resource_*_routine.cpp]() |
| Context Management | `initial_context_setup_routine`, `ue_context_release_routine` | [lib/cu_cp/routines/initial_context_setup_routine.cpp](), [lib/cu_cp/routines/ue_context_release_routine.cpp]() |
| Mobility | `intra_cu_handover_routine`, `inter_cu_handover_source_routine`, `inter_cu_handover_target_routine` | [lib/cu_cp/routines/mobility/]() |
| Reestablishment | `reestablishment_context_modification_routine` | [lib/cu_cp/routines/reestablishment_context_modification_routine.cpp]() |
| UE Lifecycle | `ue_removal_routine`, `ue_amf_context_release_request_routine` | [lib/cu_cp/routines/ue_removal_routine.cpp](), [lib/cu_cp/routines/ue_amf_context_release_request_routine.cpp]() |
| Connection Management | `amf_connection_setup_routine`, `amf_reconnection_routine`, `cell_activation_routine` | [lib/cu_cp/routines/amf_*_routine.cpp](), [lib/cu_cp/routines/cell_activation_routine.cpp]() |

Sources: [lib/cu_cp/routines/](), [lib/cu_cp/CMakeLists.txt:44-66]()

### Routine Scheduling and Execution

Routines are scheduled on appropriate task schedulers to ensure ordering and isolation:

```mermaid
graph LR
    subgraph "Task Scheduler Hierarchy"
        COMMON["cu_cp_common_task_scheduler<br/>System-level tasks"]
        UE_SCHED["ue_task_scheduler<br/>Per-UE task queue"]
    end
    
    subgraph "Routine Launch Points"
        NGAP_HANDLER["NGAP Handler Method"]
        E1AP_HANDLER["E1AP Handler Method"]
        DU_HANDLER["DU Processor Method"]
    end
    
    NGAP_HANDLER -->|"launch_async<br/>via UE scheduler"| UE_SCHED
    E1AP_HANDLER -->|"launch_async<br/>via UE scheduler"| UE_SCHED
    DU_HANDLER -->|"launch_async<br/>via common scheduler"| COMMON
    
    UE_SCHED -.serializes UE tasks.-> ROUTINE1["Routine 1"]
    UE_SCHED -.serializes UE tasks.-> ROUTINE2["Routine 2"]
    COMMON -.system-wide tasks.-> SYS_ROUTINE["System Routine"]
```

**Scheduling Rules:**
- **UE-specific routines** (PDU session setup, context release, handover) are scheduled on the UE's task scheduler to ensure serialization
- **System-level routines** (AMF connection, cell activation) are scheduled on the common task scheduler
- Each UE has its own `ue_task_scheduler` accessed via `ue->get_task_sched()`

Sources: [lib/cu_cp/cu_cp_impl.cpp:225-230](), [lib/cu_cp/cu_cp_impl.cpp:540-549](), [lib/cu_cp/ue_manager/ue_task_scheduler_impl.h]()

---

## Key Control Flows

### PDU Session Resource Setup Flow

```mermaid
sequenceDiagram
    participant AMF
    participant NGAP
    participant cu_cp_impl
    participant E1AP
    participant CU_UP
    participant F1AP
    participant DU
    participant RRC_UE
    
    AMF->>NGAP: PDU Session Resource Setup Request
    NGAP->>cu_cp_impl: handle_new_pdu_session_resource_setup_request()
    cu_cp_impl->>cu_cp_impl: launch_async<pdu_session_resource_setup_routine>
    
    Note over cu_cp_impl: Routine executes on UE task scheduler
    
    cu_cp_impl->>E1AP: Bearer Context Setup Request
    E1AP->>CU_UP: E1AP Message
    CU_UP->>E1AP: Bearer Context Setup Response
    E1AP->>cu_cp_impl: CORO_AWAIT completes
    
    cu_cp_impl->>F1AP: UE Context Modification Request
    F1AP->>DU: F1AP Message
    DU->>F1AP: UE Context Modification Response
    F1AP->>cu_cp_impl: CORO_AWAIT completes
    
    cu_cp_impl->>RRC_UE: RRC Reconfiguration
    RRC_UE->>F1AP: RRC Reconfiguration (via DL RRC PDU)
    F1AP->>DU: DL RRC Message Transfer
    DU->>UE: RRC Reconfiguration (over air)
    UE->>DU: RRC Reconfiguration Complete
    DU->>F1AP: UL RRC Message Transfer
    F1AP->>RRC_UE: RRC Reconfiguration Complete
    RRC_UE->>cu_cp_impl: CORO_AWAIT completes
    
    cu_cp_impl->>NGAP: PDU Session Resource Setup Response
    NGAP->>AMF: N2 Message
```

Sources: [lib/cu_cp/cu_cp_impl.cpp:643-668](), [lib/cu_cp/routines/pdu_session_resource_setup_routine.cpp]()

### UE Context Release Flow

```mermaid
sequenceDiagram
    participant AMF
    participant NGAP
    participant cu_cp_impl
    participant E1AP
    participant F1AP
    participant ue_manager
    
    AMF->>NGAP: UE Context Release Command
    NGAP->>cu_cp_impl: handle_ue_context_release_command()
    cu_cp_impl->>cu_cp_impl: launch_async<ue_context_release_routine>
    
    Note over cu_cp_impl: Get RRC release context
    cu_cp_impl->>ue_manager: get_rrc_ue()->get_rrc_ue_release_context()
    
    Note over cu_cp_impl: Release bearer context at CU-UP
    cu_cp_impl->>E1AP: Bearer Context Release Command
    E1AP->>cu_cp_impl: CORO_AWAIT completes
    
    Note over cu_cp_impl: Release UE context at DU (with RRC Release)
    cu_cp_impl->>F1AP: UE Context Release Command
    F1AP->>cu_cp_impl: CORO_AWAIT completes
    
    Note over cu_cp_impl: Remove UE from all managers
    cu_cp_impl->>cu_cp_impl: handle_ue_removal_request()
    cu_cp_impl->>ue_manager: remove_ue()
    
    cu_cp_impl->>NGAP: UE Context Release Complete
    NGAP->>AMF: N2 Message
```

Sources: [lib/cu_cp/cu_cp_impl.cpp:709-726](), [lib/cu_cp/routines/ue_context_release_routine.cpp:30-96]()

### RRC Reestablishment Flow

```mermaid
sequenceDiagram
    participant UE
    participant DU
    participant F1AP
    participant RRC_DU
    participant cu_cp_impl
    participant ue_manager
    
    UE->>DU: RRC Reestablishment Request (old PCI, old C-RNTI)
    DU->>F1AP: Initial UL RRC Message Transfer
    F1AP->>cu_cp_impl: handle_ue_rrc_context_creation_request()
    
    Note over cu_cp_impl: Allocate new UE index
    cu_cp_impl->>ue_manager: add_ue() → new_ue_index
    
    Note over RRC_DU: RRC UE created, receives reestablishment request
    RRC_DU->>cu_cp_impl: handle_rrc_reestablishment_request(old_pci, old_c_rnti, new_ue_index)
    
    Note over cu_cp_impl: Look up old UE context
    cu_cp_impl->>ue_manager: get_ue_index(old_pci, old_c_rnti) → old_ue_index
    cu_cp_impl->>ue_manager: find_ue(old_ue_index) → old_ue
    cu_cp_impl->>cu_cp_impl: Validate: DRB setup, SRB2 setup
    cu_cp_impl->>cu_cp_impl: Return reestablishment context
    
    Note over RRC_DU: Send RRC Reestablishment to UE
    
    Note over cu_cp_impl: Modify bearer context with new security keys
    cu_cp_impl->>cu_cp_impl: launch_async<reestablishment_context_modification_routine>
    
    Note over cu_cp_impl: Transfer UE contexts (NGAP, E1AP, F1AP)
    cu_cp_impl->>cu_cp_impl: handle_ue_context_transfer(new_ue_index, old_ue_index)
    
    Note over cu_cp_impl: Remove old UE
    cu_cp_impl->>ue_manager: remove_ue(old_ue_index)
```

Sources: [lib/cu_cp/cu_cp_impl.cpp:290-386](), [lib/cu_cp/cu_cp_impl.cpp:415-529](), [lib/cu_cp/routines/reestablishment_context_modification_routine.cpp]()

---

## Common Task Scheduler

The `cu_cp_common_task_scheduler` provides a system-wide task execution queue for routines that aren't tied to a specific UE.

```mermaid
graph LR
    subgraph "cu_cp_common_task_scheduler [lib/cu_cp/cu_cp_impl.h:52-62]"
        TASK_SCHED["cu_cp_common_task_scheduler"]
        FIFO["fifo_async_task_scheduler<br/>main_ctrl_loop<br/>Capacity: 128"]
    end
    
    TASK_SCHED --> FIFO
    
    AMF_ROUTINE["AMF Connection Routines"]
    CELL_ROUTINE["Cell Activation/Deactivation"]
    TRANS_LOSS["Transaction Info Loss Handling"]
    
    AMF_ROUTINE -.scheduled on.-> TASK_SCHED
    CELL_ROUTINE -.scheduled on.-> TASK_SCHED
    TRANS_LOSS -.scheduled on.-> TASK_SCHED
```

**Usage Pattern:**
```cpp
common_task_sched.schedule_async_task(
    launch_async<amf_connection_setup_routine>(...)
);
```

Sources: [lib/cu_cp/cu_cp_impl.h:52-62](), [lib/cu_cp/cu_cp_impl.cpp:871-872]()

---

## Component Initialization and Startup

The CU-CP initialization follows a structured sequence:

```mermaid
graph TB
    START["cu_cp_impl Constructor"]
    
    subgraph "Configuration Validation"
        ASSERT_CFG["assert_cu_cp_configuration_valid()"]
    end
    
    subgraph "Component Creation"
        CREATE_UE_MGR["Create ue_manager"]
        CREATE_DU_DB["Create du_processor_repository"]
        CREATE_CUUP_DB["Create cu_up_processor_repository"]
        CREATE_NGAP_DB["Create ngap_repository"]
        CREATE_MOB_MGR["Create mobility_manager"]
        CREATE_CONTROLLER["Create cu_cp_controller"]
    end
    
    subgraph "Adapter Connection"
        CONNECT_ADAPTERS["Connect all event adapters:<br/>ngap_cu_cp_ev_notifier.connect_cu_cp()<br/>e1ap_ev_notifier.connect_cu_cp()<br/>mobility_manager_ev_notifier.connect_cu_cp()"]
    end
    
    subgraph "Statistics Timer"
        START_TIMER["Start statistics_report_timer"]
    end
    
    START --> ASSERT_CFG
    ASSERT_CFG --> CREATE_UE_MGR
    CREATE_UE_MGR --> CREATE_DU_DB
    CREATE_DU_DB --> CREATE_CUUP_DB
    CREATE_CUUP_DB --> CREATE_NGAP_DB
    CREATE_NGAP_DB --> CREATE_MOB_MGR
    CREATE_MOB_MGR --> CREATE_CONTROLLER
    CREATE_CONTROLLER --> CONNECT_ADAPTERS
    CONNECT_ADAPTERS --> START_TIMER
    START_TIMER --> READY["CU-CP Ready"]
```

**Startup Sequence:**

After construction, the `start()` method initiates AMF connections:

```cpp
bool cu_cp_impl::start() {
  // Dispatch AMF connection task to CU-CP executor
  cfg.services.cu_cp_executor->execute([this, &p]() {
    controller.amf_connection_handler().connect_to_amf(&p);
  });
  
  // Block until AMF connection completes
  return fut.get();
}
```

Sources: [lib/cu_cp/cu_cp_impl.cpp:70-124](), [lib/cu_cp/cu_cp_impl.cpp:131-144](), [lib/cu_cp/cu_cp_impl.cpp:57-68]()

---

## Summary

The CU-CP architecture is organized around a central `cu_cp_impl` orchestrator that coordinates specialized managers for different aspects of the system:

- **`ue_manager`**: Manages all UE contexts across DUs
- **`du_processor_repository`**: Manages DU connections and F1AP/RRC-DU handlers
- **`cu_up_processor_repository`**: Manages CU-UP connections and E1AP handlers  
- **`ngap_repository`**: Manages AMF connections and NGAP handlers
- **`mobility_manager`**: Coordinates handover procedures
- **`cell_meas_manager`**: Manages measurement configurations

Components communicate through an **adapter pattern** that decouples event producers from consumers, enabling flexible event-driven architecture. Complex procedures are implemented as **asynchronous routines** using coroutines, which coordinate multi-step protocol exchanges while maintaining clean, sequential code structure. Task schedulers (common and per-UE) ensure proper ordering and isolation of concurrent operations.

---

# Page: NGAP and AMF Interface

# NGAP Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/ngap/ngap.h](include/srsran/ngap/ngap.h)
- [include/srsran/ngap/ngap_configuration.h](include/srsran/ngap/ngap_configuration.h)
- [include/srsran/ngap/ngap_configuration_helpers.h](include/srsran/ngap/ngap_configuration_helpers.h)
- [include/srsran/ngap/ngap_handover.h](include/srsran/ngap/ngap_handover.h)
- [lib/cu_cp/adapters/ngap_adapters.h](lib/cu_cp/adapters/ngap_adapters.h)
- [lib/ngap/ngap_asn1_converters.h](lib/ngap/ngap_asn1_converters.h)
- [lib/ngap/ngap_asn1_helpers.h](lib/ngap/ngap_asn1_helpers.h)
- [lib/ngap/ngap_asn1_packer.cpp](lib/ngap/ngap_asn1_packer.cpp)
- [lib/ngap/ngap_asn1_packer.h](lib/ngap/ngap_asn1_packer.h)
- [lib/ngap/ngap_error_indication_helper.h](lib/ngap/ngap_error_indication_helper.h)
- [lib/ngap/ngap_impl.cpp](lib/ngap/ngap_impl.cpp)
- [lib/ngap/ngap_impl.h](lib/ngap/ngap_impl.h)
- [lib/ngap/procedures/ng_setup_procedure.cpp](lib/ngap/procedures/ng_setup_procedure.cpp)
- [lib/ngap/procedures/ng_setup_procedure.h](lib/ngap/procedures/ng_setup_procedure.h)
- [lib/ngap/procedures/ngap_handover_preparation_procedure.cpp](lib/ngap/procedures/ngap_handover_preparation_procedure.cpp)
- [lib/ngap/procedures/ngap_handover_preparation_procedure.h](lib/ngap/procedures/ngap_handover_preparation_procedure.h)
- [lib/ngap/procedures/ngap_handover_resource_allocation_procedure.cpp](lib/ngap/procedures/ngap_handover_resource_allocation_procedure.cpp)
- [lib/ngap/procedures/ngap_handover_resource_allocation_procedure.h](lib/ngap/procedures/ngap_handover_resource_allocation_procedure.h)
- [lib/ngap/ue_context/ngap_ue_context.h](lib/ngap/ue_context/ngap_ue_context.h)
- [tests/unittests/ngap/CMakeLists.txt](tests/unittests/ngap/CMakeLists.txt)
- [tests/unittests/ngap/ngap_asn1_packer_test.cpp](tests/unittests/ngap/ngap_asn1_packer_test.cpp)
- [tests/unittests/ngap/ngap_error_indication_test.cpp](tests/unittests/ngap/ngap_error_indication_test.cpp)
- [tests/unittests/ngap/ngap_handover_test.cpp](tests/unittests/ngap/ngap_handover_test.cpp)
- [tests/unittests/ngap/ngap_nas_message_test.cpp](tests/unittests/ngap/ngap_nas_message_test.cpp)
- [tests/unittests/ngap/ngap_pdu_session_resource_modify_procedure_test.cpp](tests/unittests/ngap/ngap_pdu_session_resource_modify_procedure_test.cpp)
- [tests/unittests/ngap/ngap_pdu_session_resource_release_procedure_test.cpp](tests/unittests/ngap/ngap_pdu_session_resource_release_procedure_test.cpp)
- [tests/unittests/ngap/ngap_pdu_session_resource_setup_procedure_test.cpp](tests/unittests/ngap/ngap_pdu_session_resource_setup_procedure_test.cpp)
- [tests/unittests/ngap/ngap_test_helpers.cpp](tests/unittests/ngap/ngap_test_helpers.cpp)
- [tests/unittests/ngap/ngap_test_helpers.h](tests/unittests/ngap/ngap_test_helpers.h)
- [tests/unittests/ngap/ngap_test_messages.cpp](tests/unittests/ngap/ngap_test_messages.cpp)
- [tests/unittests/ngap/ngap_test_messages.h](tests/unittests/ngap/ngap_test_messages.h)
- [tests/unittests/ngap/ngap_ue_context_management_procedure_test.cpp](tests/unittests/ngap/ngap_ue_context_management_procedure_test.cpp)
- [tests/unittests/ngap/ngap_ue_context_test.cpp](tests/unittests/ngap/ngap_ue_context_test.cpp)
- [tests/unittests/ngap/test_helpers.h](tests/unittests/ngap/test_helpers.h)

</details>



## Overview

The NGAP interface implements the N2 reference point between the CU-CP and the AMF as defined in 3GPP TS 38.413. The primary implementation is `ngap_impl` [lib/ngap/ngap_impl.h:42]() which coordinates message handling, connection management, and UE context lifecycle. This page documents the message processing pipeline, N2 connection establishment via `ngap_connection_handler`, initial UE message flows, PDU session resource procedures, paging message handling, and handover preparation/execution procedures.

Sources: [lib/ngap/ngap_impl.h:42-251](), [lib/ngap/ngap_impl.cpp:48-70]()

## Implementation Structure

### Core Class: ngap_impl

The `ngap_impl` class [lib/ngap/ngap_impl.h:42]() is the main implementation of the NGAP interface. Key member variables:

| Member | Type | Purpose |
|--------|------|---------|
| `context` | `ngap_context_t` | Stores gNB ID, RAN node name, supported TAs |
| `ue_ctxt_list` | `ngap_ue_context_list` | Repository of all UE contexts, indexed by RAN-UE-NGAP-ID |
| `conn_handler` | `ngap_connection_handler` | Manages SCTP connection to AMF |
| `tx_pdu_notifier` | `tx_pdu_notifier_with_logging` | Transmits ASN.1 PDUs to AMF |
| `ev_mng` | `ngap_transaction_manager` | Coordinates procedure transactions |
| `cu_cp_notifier` | `ngap_cu_cp_notifier&` | Interface to CU-CP for UE operations |

Sources: [lib/ngap/ngap_impl.h:230-250](), [lib/ngap/ngap_impl.cpp:48-67]()

### Message Processing Flow

```mermaid
graph TB
    AMF["AMF"]
    
    subgraph ngap_impl["ngap_impl (lib/ngap/ngap_impl.cpp)"]
        handle_message["handle_message()<br/>line 291"]
        handle_initiating_message["handle_initiating_message()<br/>line 316"]
        handle_successful_outcome["handle_successful_outcome()<br/>line 199"]
    end
    
    subgraph "Procedure Dispatchers"
        handle_dl_nas_transport["handle_dl_nas_transport_message()<br/>line 360"]
        handle_initial_context_setup["handle_initial_context_setup_request()<br/>line 420"]
        handle_pdu_session_setup["handle_pdu_session_resource_setup_request()<br/>line 510"]
        handle_pdu_session_modify["handle_pdu_session_resource_modify_request()<br/>line 575"]
        handle_ue_context_release["handle_ue_context_release_command()<br/>line 674"]
        handle_paging["handle_paging()<br/>line 774"]
        handle_handover_request["handle_handover_request()<br/>line 865"]
    end
    
    subgraph "Procedure Implementations"
        ngap_dl_nas_procedure["ngap_dl_nas_message_transfer_procedure"]
        ngap_init_ctxt_procedure["ngap_initial_context_setup_procedure"]
        ngap_pdu_setup_procedure["ngap_pdu_session_resource_setup_procedure"]
        ngap_ue_release_procedure["ngap_ue_context_release_procedure"]
        ngap_ho_alloc_procedure["ngap_handover_resource_allocation_procedure"]
    end
    
    AMF -->|"NGAP PDU"| handle_message
    handle_message -->|"init_msg"| handle_initiating_message
    handle_message -->|"successful_outcome"| handle_successful_outcome
    
    handle_initiating_message --> handle_dl_nas_transport
    handle_initiating_message --> handle_initial_context_setup
    handle_initiating_message --> handle_pdu_session_setup
    handle_initiating_message --> handle_pdu_session_modify
    handle_initiating_message --> handle_ue_context_release
    handle_initiating_message --> handle_paging
    handle_initiating_message --> handle_handover_request
    
    handle_dl_nas_transport --> ngap_dl_nas_procedure
    handle_initial_context_setup --> ngap_init_ctxt_procedure
    handle_pdu_session_setup --> ngap_pdu_setup_procedure
    handle_ue_context_release --> ngap_ue_release_procedure
    handle_handover_request --> ngap_ho_alloc_procedure
```

The `handle_message()` function [lib/ngap/ngap_impl.cpp:291-314]() is the entry point for all incoming NGAP messages. It runs on the control executor via `ctrl_exec.execute()` and dispatches to type-specific handlers based on the ASN.1 PDU type (init_msg, successful_outcome, or unsuccessful_outcome).

Sources: [lib/ngap/ngap_impl.cpp:291-358](), [lib/ngap/ngap_impl.h:143-203]()

### UE Context Structure

The `ngap_ue_context` [lib/ngap/ue_context/ngap_ue_context.h:48-141]() tracks per-UE state and identifier mappings:

```mermaid
graph TB
    subgraph ngap_ue_context_list["ngap_ue_context_list"]
        ue_index_to_ran_ue_id["ue_index_to_ran_ue_id<br/>std::map"]
        amf_ue_id_to_ran_ue_id["amf_ue_id_to_ran_ue_id<br/>std::map"]
        ue_contexts["ue_contexts<br/>std::map<ran_ue_id_t, ngap_ue_context>"]
    end
    
    subgraph ngap_ue_context["ngap_ue_context (per UE)"]
        ue_ids["ue_ids<br/>{ue_index, ran_ue_id, amf_ue_id}"]
        serving_guami["serving_guami<br/>GUAMI"]
        aggregate_max_bit_rate["aggregate_maximum_bit_rate_dl/ul<br/>uint64_t"]
        request_pdu_session_timer["request_pdu_session_timer<br/>unique_timer"]
        release_scheduled["release_scheduled<br/>bool"]
        logger["logger<br/>ngap_ue_logger"]
    end
    
    ngap_ue_context_list --> ue_contexts
    ue_contexts --> ngap_ue_context
    ngap_ue_context --> ue_ids
```

The `ue_ctxt_list` maintains three lookup tables for UE context retrieval: by `ue_index_t` (internal CU-CP ID), by `ran_ue_id_t` (RAN-UE-NGAP-ID), and by `amf_ue_id_t` (AMF-UE-NGAP-ID). The `update_amf_ue_id()` function [lib/ngap/ue_context/ngap_ue_context.cpp:126-137]() updates the AMF UE ID mapping after receiving the first DL NAS Transport or Initial Context Setup Request.

Sources: [lib/ngap/ue_context/ngap_ue_context.h:48-305](), [lib/ngap/ue_context/ngap_ue_context.cpp:48-137]()

## N2 Connection Management

### Connection Establishment

The `handle_amf_tnl_connection_request()` function [lib/ngap/ngap_impl.cpp:97-110]() initiates the SCTP connection to the AMF:

```
1. Disconnect any existing tx_pdu_notifier
2. Call conn_handler.connect_to_amf()
3. Connect the returned notifier to tx_pdu_notifier
```

The `ngap_connection_handler` [lib/ngap/ngap_connection_handler.h]() manages the lifecycle of the N2 connection. It invokes `n2_connection_client::handle_cu_cp_connection_request()` [include/srsran/ngap/gateways/n2_connection_client.h:32-37]() to establish the SCTP transport layer.

Sources: [lib/ngap/ngap_impl.cpp:97-110](), [lib/ngap/ngap_connection_handler.cpp:35-68]()

### NG Setup Procedure

The `handle_ng_setup_request()` function [lib/ngap/ngap_impl.cpp:117-128]() launches the NG Setup procedure as an async task:

```mermaid
graph LR
    subgraph "ng_setup_procedure"
        fill_ng_setup_req["fill_asn1_ng_setup_request()<br/>Populate ASN.1 message"]
        send_request["tx_pdu_notifier.on_new_message()<br/>Send to AMF"]
        wait_response["ev_mng.transactions.create()<br/>Wait for response"]
        handle_response["handle_ng_setup_response()"]
    end
    
    fill_ng_setup_req --> send_request
    send_request --> wait_response
    wait_response --> handle_response
```

The procedure populates the `NGSetupRequest` with the gNB ID, RAN node name, supported TA list, and paging DRX from `context` [lib/ngap/procedures/ng_setup_procedure.cpp:44-58](). If the AMF responds with `NGSetupFailure`, the procedure implements retry logic with exponential backoff [lib/ngap/procedures/ng_setup_procedure.cpp:82-97]().

Sources: [lib/ngap/ngap_impl.cpp:117-128](), [lib/ngap/procedures/ng_setup_procedure.cpp:33-120]()

## Initial UE Message Handling

### Initial UE Message Transmission

The `handle_initial_ue_message()` function [lib/ngap/ngap_impl.cpp:144-187]() processes the first uplink message from a UE:

**Execution Flow:**
1. Check if UE context already exists [line 146]() - reject if duplicate
2. Allocate RAN-UE-NGAP-ID via `ue_ctxt_list.allocate_ran_ue_id()` [line 153]()
3. Notify CU-CP of new NGAP UE via `cu_cp_notifier.on_new_ngap_ue()` [line 160]()
4. Create UE context with `ue_ctxt_list.add_ue()` [line 161]()
5. Populate `InitialUEMessage` ASN.1 structure via `fill_asn1_initial_ue_message()` [line 172]()
6. Start PDU session setup timer [line 175-178]()
7. Transmit message to AMF [line 183]()

**PDU Session Setup Timer:**
The timer [lib/ngap/ngap_impl.cpp:175-182]() triggers `on_request_pdu_session_timer_expired()` if no PDU Session Resource Setup Request is received within the timeout. This releases the UE via `handle_ue_context_release_request()` [lib/ngap/ngap_impl.cpp:1224-1234]().

Sources: [lib/ngap/ngap_impl.cpp:144-187](), [lib/ngap/ngap_impl.cpp:1224-1234]()

### UL NAS Transport

The `handle_ul_nas_transport_message()` function [lib/ngap/ngap_impl.cpp:189-239]() handles subsequent uplink NAS messages:

```mermaid
graph TB
    handle_ul_nas_transport["handle_ul_nas_transport_message()"]
    check_ue_exists["Check ue_ctxt_list.contains(ue_index)"]
    check_release_scheduled["Check ue_ctxt.release_scheduled"]
    get_amf_ue_id["Get ue_ctxt.ue_ids.amf_ue_id"]
    fill_ul_nas_transport["fill_asn1_ul_nas_transport()"]
    schedule_task["ue->schedule_async_task()"]
    tx_pdu_notifier["tx_pdu_notifier.on_new_message()"]
    
    handle_ul_nas_transport --> check_ue_exists
    check_ue_exists -->|"not found"| return_early["Log warning, return"]
    check_ue_exists -->|"found"| check_release_scheduled
    check_release_scheduled -->|"true"| return_early2["Log info, return"]
    check_release_scheduled -->|"false"| get_amf_ue_id
    get_amf_ue_id --> fill_ul_nas_transport
    fill_ul_nas_transport --> schedule_task
    schedule_task --> tx_pdu_notifier
```

The function schedules transmission on the UE task scheduler [line 228]() to ensure proper sequencing of NAS messages. The `fill_asn1_ul_nas_transport()` helper [lib/ngap/ngap_asn1_helpers.cpp:73-82]() populates RAN-UE-NGAP-ID, AMF-UE-NGAP-ID, NAS-PDU, and user location information.

Sources: [lib/ngap/ngap_impl.cpp:189-239](), [lib/ngap/ngap_asn1_helpers.cpp:73-82]()

### DL NAS Transport

The `handle_dl_nas_transport_message()` function [lib/ngap/ngap_impl.cpp:360-418]() receives downlink NAS from the AMF:

**Key Steps:**
1. Validate UE context exists [line 362-371]()
2. Check UE ID consistency via `validate_consistent_ue_id_pair()` [line 375-380]()
3. Update AMF-UE-NGAP-ID if first DL NAS Transport [line 407-410]()
4. Store UE aggregate maximum bit rate if present [line 394-397]()
5. Launch `ngap_dl_nas_message_transfer_procedure` [line 416]() which forwards NAS PDU to RRC

Sources: [lib/ngap/ngap_impl.cpp:360-418](), [lib/ngap/procedures/ngap_dl_nas_message_transfer_procedure.cpp:33-48]()

## PDU Session Resource Procedures

### PDU Session Resource Setup

The `handle_pdu_session_resource_setup_request()` function [lib/ngap/ngap_impl.cpp:510-573]() processes PDU session establishment:

**Implementation:**
```
1. Aggregate requested PDU session metrics [line 513-515]
2. Validate UE context exists [line 517-523]
3. Check UE release not scheduled [line 527-534]
4. Stop PDU session setup timer [line 544]
5. Verify security context enabled [line 546-550]
6. Store UE aggregate max bit rate [line 553-556]
7. Convert ASN.1 to cu_cp_pdu_session_resource_setup_request [line 559-566]
8. Launch ngap_pdu_session_resource_setup_procedure [line 571]
```

The procedure [lib/ngap/procedures/ngap_pdu_session_resource_setup_procedure.cpp:55-133]() invokes `cu_cp_notifier.on_new_pdu_session_resource_setup_request()` which coordinates with CU-UP and DU to establish bearers, then builds the response with `fill_asn1_pdu_session_res_setup_response()` containing setup/failed lists.

Sources: [lib/ngap/ngap_impl.cpp:510-573](), [lib/ngap/procedures/ngap_pdu_session_resource_setup_procedure.cpp:33-133]()

### PDU Session Resource Modify

The `handle_pdu_session_resource_modify_request()` function [lib/ngap/ngap_impl.cpp:575-634]() modifies existing PDU sessions:

**Duplicate Detection:**
The function packs the ASN.1 request [line 596]() and compares it to `ue_ctxt.last_pdu_session_resource_modify_request` [line 597]() to detect and reject duplicate messages [line 598-601]().

**Procedure Execution:**
The `ngap_pdu_session_resource_modify_procedure` [lib/ngap/procedures/ngap_pdu_session_resource_modify_procedure.cpp:46-147]() coordinates modifications through `cu_cp_notifier.on_new_pdu_session_resource_modify_request()`, then handles two cases:
1. If modification fails, sends UE Context Release Request [line 115-131]()
2. If successful, builds response with `fill_asn1_pdu_session_res_modify_response()` [line 138-144]()

Sources: [lib/ngap/ngap_impl.cpp:575-634](), [lib/ngap/procedures/ngap_pdu_session_resource_modify_procedure.cpp:46-147]()

### PDU Session Resource Release

The `handle_pdu_session_resource_release_command()` function [lib/ngap/ngap_impl.cpp:636-672]() tears down PDU sessions:

The `ngap_pdu_session_resource_release_procedure` [lib/ngap/procedures/ngap_pdu_session_resource_release_procedure.cpp:42-79]() converts the ASN.1 command via `fill_cu_cp_pdu_session_resource_release_command()`, invokes `cu_cp_notifier.on_new_pdu_session_resource_release_command()` to release resources at CU-UP and DU, then sends the response with `fill_asn1_pdu_session_resource_release_response()`.

Sources: [lib/ngap/ngap_impl.cpp:636-672](), [lib/ngap/procedures/ngap_pdu_session_resource_release_procedure.cpp:42-79]()

## Initial Context Setup and UE Context Release

### Initial Context Setup

The `handle_initial_context_setup_request()` function [lib/ngap/ngap_impl.cpp:420-508]() establishes UE security and initial PDU sessions:

**Procedure Steps:**
```
1. Aggregate PDU session metrics [line 423-427]
2. Validate UE exists and not scheduled for release [line 429-455]
3. Stop PDU session timer if PDU sessions present [line 465-467]
4. Update AMF-UE-NGAP-ID [line 470-472]
5. Convert ASN.1 via fill_ngap_initial_context_setup_request() [line 475-481]
6. Store serving GUAMI [line 484]
7. Handle UE aggregate max bit rate [line 487-496]
8. Log security keys and algorithms [line 499-503]
9. Launch ngap_initial_context_setup_procedure [line 506]
```

The procedure [lib/ngap/procedures/ngap_initial_context_setup_procedure.cpp:55-136]() first invokes `cu_cp_notifier.on_new_initial_context_setup_request()` which returns either success or failure. On success, it handles optional PDU session setup, UE capability transfer, and RRC reconfiguration. The response is built with `fill_asn1_initial_context_setup_response()` or `fill_asn1_initial_context_setup_failure()`.

Sources: [lib/ngap/ngap_impl.cpp:420-508](), [lib/ngap/procedures/ngap_initial_context_setup_procedure.cpp:33-136]()

### UE Context Release

The `handle_ue_context_release_command()` function [lib/ngap/ngap_impl.cpp:674-752]() releases a UE:

**UE ID Handling:**
The command can specify UE IDs as either `UE-NGAP-ID-pair` (both RAN and AMF IDs) or `AMF-UE-NGAP-ID` alone [line 678-718](). The function validates the UE exists and marks it for release via `ue_ctxt.release_scheduled = true` [line 742]().

**Procedure Execution:**
The `ngap_ue_context_release_procedure` [lib/ngap/procedures/ngap_ue_context_release_procedure.cpp:41-94]() invokes `cu_cp_notifier.on_new_ue_context_release_command()` which coordinates UE removal across F1AP, E1AP, and RRC. The procedure then builds the UE Context Release Complete message with `fill_asn1_ue_context_release_complete()` and transmits to AMF.

Sources: [lib/ngap/ngap_impl.cpp:674-752](), [lib/ngap/procedures/ngap_ue_context_release_procedure.cpp:41-94]()

## Paging Message Handling

### Paging Procedure

The `handle_paging()` function [lib/ngap/ngap_impl.cpp:774-817]() processes paging messages from the AMF:

**Message Processing:**
```mermaid
graph TB
    handle_paging["handle_paging()"]
    get_ue_paging_id["Extract UE Paging Identity"]
    convert_tai_list["Convert TAI List for Paging"]
    fill_cu_cp_paging["fill_cu_cp_paging_message()"]
    notify_cu_cp["cu_cp_notifier.on_paging_message()"]
    
    handle_paging --> get_ue_paging_id
    get_ue_paging_id --> convert_tai_list
    convert_tai_list --> fill_cu_cp_paging["fill_cu_cp_paging_message()<br/>Convert ASN.1 to CU-CP type"]
    fill_cu_cp_paging --> notify_cu_cp["cu_cp_notifier.on_paging_message()<br/>Forward to paging_handler"]
```

The `fill_cu_cp_paging_message()` function [lib/ngap/ngap_asn1_helpers.cpp:190-228]() extracts:
- UE Paging Identity (5G-S-TMSI)
- TAI List for Paging
- Paging DRX
- UE Radio Capability for Paging
- Paging Priority
- Paging Origin (if present)

The CU-CP's `paging_handler` [lib/cu_cp/paging/paging_message_handler.cpp:30-75]() then distributes the paging message to all connected DUs that serve cells in the TAI list.

Sources: [lib/ngap/ngap_impl.cpp:774-817](), [lib/ngap/ngap_asn1_helpers.cpp:190-228](), [lib/cu_cp/paging/paging_message_handler.cpp:30-75]()

## Handover Procedures

### Handover Preparation (Source gNB)

The `handle_handover_preparation_request()` function [lib/ngap/ngap_impl.cpp:1034-1084]() initiates inter-gNB handover:

**Procedure Flow:**
```
1. Notify metrics handler of handover preparation request [line 1036]
2. Validate UE context exists [line 1038-1042]
3. Launch ngap_handover_preparation_procedure [line 1044]
```

The procedure [lib/ngap/procedures/ngap_handover_preparation_procedure.cpp:47-128]() executes:
```
1. Build HandoverRequired message with fill_asn1_handover_required() [line 64-68]
2. Send to AMF via tx_pdu_notifier [line 71]
3. Wait for HandoverCommand or HandoverPreparationFailure [line 76-81]
4. On success:
   - Extract target-to-source transparent container [line 91-99]
   - Notify metrics handler [line 101]
   - Return handover command [line 102]
5. On failure:
   - Log and return failure [line 107-112]
```

Sources: [lib/ngap/ngap_impl.cpp:1034-1084](), [lib/ngap/procedures/ngap_handover_preparation_procedure.cpp:33-128]()

### Handover Resource Allocation (Target gNB)

The `handle_handover_request()` function [lib/ngap/ngap_impl.cpp:865-946]() handles incoming handover:

**Execution Steps:**
```
1. Extract source-to-target transparent container [line 873-880]
2. Request UE index allocation from CU-CP [line 884]
3. Allocate RAN-UE-NGAP-ID [line 888]
4. Create UE context [line 891-892]
5. Convert HandoverRequest to ngap_handover_request [line 897-920]
6. Launch ngap_handover_resource_allocation_procedure [line 924]
```

The procedure [lib/ngap/procedures/ngap_handover_resource_allocation_procedure.cpp:48-166]() coordinates:
```
1. Call cu_cp_notifier.on_ngap_handover_request() [line 65-67]
   - This creates target UE context
   - Sets up bearer contexts via E1AP
   - Triggers F1AP UE Context Setup
2. On success:
   - Build HandoverRequestAcknowledge via fill_asn1_handover_request_ack() [line 96-120]
   - Notify CU-CP of handover execution phase [line 123]
3. On failure:
   - Send HandoverFailure with fill_asn1_handover_failure() [line 136-150]
   - Remove UE context [line 153]
```

Sources: [lib/ngap/ngap_impl.cpp:865-946](), [lib/ngap/procedures/ngap_handover_resource_allocation_procedure.cpp:33-166]()

### DL RAN Status Transfer

The `handle_dl_ran_status_transfer()` function [lib/ngap/ngap_impl.cpp:948-986]() forwards DL RAN status during handover:

The function [lib/ngap/procedures/ngap_dl_ran_status_transfer_procedure.cpp:33-62]() launches a procedure that converts the ASN.1 `DLRANStatusTransfer` message to `cu_cp_dl_ran_status_transfer` format and forwards to the target RRC UE via `cu_cp_notifier`.

Sources: [lib/ngap/ngap_impl.cpp:948-986](), [lib/ngap/procedures/ngap_dl_ran_status_transfer_procedure.cpp:33-62]()

## ASN.1 Processing and Conversion

The NGAP implementation includes comprehensive ASN.1 message processing with type conversion utilities for seamless integration with the CU-CP's internal data structures.

### ASN.1 Helper System

```mermaid
graph TB
    subgraph "ASN.1 Processing Layer"
        ASN1_HELPERS["ngap_asn1_helpers.h<br/>Message Construction"]
        ASN1_CONVERTERS["ngap_asn1_converters.h<br/>Type Conversion"]
        ASN1_UTILS["ngap_asn1_utils.h<br/>Utility Functions"]
    end
    
    subgraph "Conversion Functions"
        CAUSE_CONV["cause_to_asn1()<br/>asn1_to_cause()"]
        QOS_CONV["cu_cp_qos_flow_to_ngap()"]
        SECURITY_CONV["cu_cp_security_result_to_ngap()"]
        UP_INFO_CONV["up_transport_layer_info_to_asn1()"]
    end
    
    subgraph "Message Builders"
        NG_SETUP_BUILDER["fill_asn1_ng_setup_request()"]
        INIT_CTXT_BUILDER["fill_asn1_initial_context_setup_response()"]
        PDU_SETUP_BUILDER["fill_asn1_pdu_session_res_setup_response()"]
        NAS_BUILDER["fill_asn1_initial_ue_message()"]
    end
    
    ASN1_HELPERS --> CAUSE_CONV
    ASN1_CONVERTERS --> QOS_CONV
    ASN1_CONVERTERS --> SECURITY_CONV
    ASN1_CONVERTERS --> UP_INFO_CONV
    
    ASN1_HELPERS --> NG_SETUP_BUILDER
    ASN1_HELPERS --> INIT_CTXT_BUILDER
    ASN1_HELPERS --> PDU_SETUP_BUILDER
    ASN1_HELPERS --> NAS_BUILDER
```

**Key Conversion Categories:**
- **Cause Values**: Maps between NGAP and CU-CP cause enumeration
- **QoS Parameters**: Converts QoS flow configurations and bit rates
- **Security Results**: Transforms security context and results
- **Transport Info**: Handles GTP tunnel and transport layer addressing
- **User Location**: Converts cell identity and tracking area information

Sources: [lib/ngap/ngap_asn1_helpers.h:48-94](), [lib/ngap/ngap_asn1_converters.h:125-155]()

## Integration Points

### CU-CP Integration

The NGAP interface integrates with the CU-CP through a well-defined adapter pattern that abstracts NGAP-specific details from the higher-level CU-CP logic.

**Adapter Classes:**
- `ngap_cu_cp_adapter`: Main integration point for CU-CP operations
- `ngap_cu_cp_ue_adapter`: UE-specific operations and task scheduling  
- `ngap_rrc_ue_adapter`: RRC layer integration for NAS message delivery

**Integration Functions:**
- UE lifecycle management via `on_new_ngap_ue()`
- Async task scheduling through `schedule_async_task()`
- Security context initialization via `init_security_context()`
- Handover coordination with `on_ngap_handover_request()`

Sources: [lib/cu_cp/adapters/ngap_adapters.h:37-227]()

### N2 Gateway Connection

The NGAP interface connects to the AMF through the N2 gateway abstraction, providing connection management and message transport services.

**Connection Management:**
- `handle_amf_tnl_connection_request()`: Establishes SCTP connection
- `handle_amf_disconnection_request()`: Graceful connection teardown
- Connection state tracking via `ngap_connection_handler`

**Message Transport:**
- Outbound: `tx_pdu_notifier_with_logging` for AMF-bound messages
- Inbound: Message reception via `ngap_message_handler` interface
- Error handling with connection loss detection and recovery

Sources: [lib/ngap/ngap_impl.cpp:97-115](), [include/srsran/ngap/ngap.h:72-93]()

---

# Page: DU Processor and F1AP

# DU Processor and F1AP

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

The DU Processor is a component within the CU-CP that manages F1AP communication with Distributed Units (DUs). It orchestrates the F1-C (F1 Control) interface, handles DU setup procedures, coordinates RRC UE context creation, and manages the lifecycle of UE connections through the DU. This document covers the architecture, message flows, and integration patterns of the DU processor and its F1AP interface.

For information about the overall CU-CP architecture and how DU processors fit into the larger system, see [CU-CP Architecture](#3.1). For details on UE context management and lifecycle, see [UE Context and Mobility Management](#3.4).

## Architecture Overview

The DU processor system consists of a repository that manages multiple DU connections, individual DU processor instances for each DU, and adapters that bridge F1AP with RRC and CU-CP components.

### Component Structure

```mermaid
graph TB
    subgraph "CU-CP Core [cu_cp_impl]"
        CUCP["cu_cp_impl<br/>Central Orchestrator"]
        UEMNG["ue_manager<br/>UE Lifecycle"]
    end
    
    subgraph "DU Repository [du_processor_repository]"
        REPO["du_processor_repository<br/>Manages DU Connections"]
        DUCFGMGR["du_configuration_manager<br/>DU Config Storage"]
    end
    
    subgraph "DU Processor Instance [du_processor_impl]"
        DUPROC["du_processor_impl<br/>Per-DU Handler"]
        F1AP["f1ap_cu<br/>F1AP Protocol"]
        RRCDU["rrc_du<br/>RRC DU Logic"]
        DUCFGHDLR["du_configuration_handler<br/>Cell & DU Config"]
    end
    
    subgraph "Adapters"
        F1AP_ADAPTER["f1ap_du_processor_adapter<br/>F1AP to DU Processor"]
        RRC_ADAPTERS["rrc_ue_f1ap_pdu_adapter<br/>RRC UE to F1AP"]
        CUCP_ADAPTER["du_processor_cu_cp_adapter<br/>DU Processor to CU-CP"]
    end
    
    subgraph "External DU"
        DU["Distributed Unit<br/>F1-C Messages"]
    end
    
    CUCP --> REPO
    REPO --> DUPROC
    REPO --> DUCFGMGR
    DUPROC --> F1AP
    DUPROC --> RRCDU
    DUPROC --> DUCFGHDLR
    
    F1AP --> F1AP_ADAPTER
    F1AP_ADAPTER --> DUPROC
    RRCDU --> RRC_ADAPTERS
    DUPROC --> CUCP_ADAPTER
    CUCP_ADAPTER --> CUCP
    
    F1AP <--> DU
    DUPROC --> UEMNG
```

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.h:43-126](), [lib/cu_cp/du_processor/du_processor_repository.h:54-121](), [lib/cu_cp/cu_cp_impl.h:64-268]()

### Class Hierarchy and Responsibilities

| Class | File | Primary Responsibility |
|-------|------|------------------------|
| `du_processor_repository` | [lib/cu_cp/du_processor/du_processor_repository.cpp]() | Manages multiple DU connections, allocates DU indices, routes requests to appropriate DU |
| `du_processor_impl` | [lib/cu_cp/du_processor/du_processor_impl.cpp]() | Handles F1AP and RRC logic for a single DU, orchestrates UE context creation |
| `f1ap_cu` | Created via factory | F1AP protocol implementation for CU side |
| `rrc_du` | Created via factory | RRC DU entity managing RRC contexts for UEs on this DU |
| `du_configuration_manager` | [lib/cu_cp/du_processor/du_processor_repository.cpp:39]() | Stores and validates DU configurations across all DUs |

**Sources:** [lib/cu_cp/du_processor/du_processor_repository.cpp:36-73](), [lib/cu_cp/du_processor/du_processor_impl.cpp:88-108]()

## DU Processor Implementation

The `du_processor_impl` class is instantiated for each connected DU and coordinates F1AP message handling, RRC DU operations, and UE context management.

### Initialization and Component Creation

```mermaid
graph LR
    subgraph "Factory Creation [du_processor_factory.cpp]"
        FACTORY["create_du_processor()"]
    end
    
    subgraph "du_processor_impl Construction"
        CONSTRUCTOR["du_processor_impl constructor"]
        CREATE_F1AP["create_f1ap()<br/>F1AP Protocol Stack"]
        CREATE_RRC["create_rrc_du()<br/>RRC DU Entity"]
        CREATE_ADAPTER["f1ap_du_processor_adapter<br/>Event Notifier"]
    end
    
    subgraph "Configuration"
        DU_CFG["du_processor_config_t<br/>- du_index<br/>- cu_cp_configuration<br/>- du_configuration_handler"]
        RRC_CFG["rrc_cfg_t<br/>- gnb_id<br/>- security config<br/>- bearer config"]
    end
    
    FACTORY --> CONSTRUCTOR
    CONSTRUCTOR --> CREATE_F1AP
    CONSTRUCTOR --> CREATE_RRC
    CONSTRUCTOR --> CREATE_ADAPTER
    
    DU_CFG --> CONSTRUCTOR
    RRC_CFG --> CREATE_RRC
```

The constructor at [lib/cu_cp/du_processor/du_processor_impl.cpp:88-108]() creates the F1AP and RRC DU components:

- **F1AP Creation** [line 99-104](): Uses `create_f1ap()` factory with F1AP configuration, PDU notifier, event notifier, timers, and executor
- **RRC Creation** [line 107](): Uses `create_rrc_du()` factory with RRC configuration derived from CU-CP config
- **Adapter Setup** [line 97](): Creates `f1ap_du_processor_adapter` to bridge F1AP events to DU processor

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:88-108](), [lib/cu_cp/du_processor/du_processor_factory.cpp:32-41]()

### F1AP Event Adapter Pattern

The `f1ap_du_processor_adapter` nested class [lib/cu_cp/du_processor/du_processor_impl.cpp:47-84]() implements the `f1ap_du_processor_notifier` interface to handle F1AP events:

| Method | Trigger | Action |
|--------|---------|--------|
| `on_new_du_setup_request()` | DU sends F1 Setup Request | Calls `handle_du_setup_request()`, validates cells, stores configuration |
| `on_ue_rrc_context_creation_request()` | Initial UE message or handover | Calls `handle_ue_rrc_context_creation_request()`, creates RRC UE |
| `on_du_initiated_ue_context_release_request()` | DU requests UE release | Forwards to CU-CP via `handle_du_initiated_ue_context_release_request()` |
| `schedule_async_task()` | Async operations | Delegates to common task scheduler |
| `on_transaction_info_loss()` | F1AP transaction timeout | Notifies CU-CP of transaction failure |

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:47-84]()

## F1AP Interface

F1AP (F1 Application Protocol) is the 3GPP-defined protocol for communication between CU-CP and DU over the F1-C interface. The DU processor wraps the F1AP protocol stack and coordinates its interactions with RRC and CU-CP.

### F1AP Message Flows

```mermaid
sequenceDiagram
    participant DU as "Distributed Unit"
    participant F1AP as "f1ap_cu"
    participant ADAPTER as "f1ap_du_processor_adapter"
    participant DUPROC as "du_processor_impl"
    participant RRC as "rrc_du"
    participant CUCP as "cu_cp_impl"
    
    Note over DU,CUCP: DU Setup Procedure
    DU->>F1AP: F1 Setup Request
    F1AP->>ADAPTER: on_new_du_setup_request()
    ADAPTER->>DUPROC: handle_du_setup_request()
    DUPROC->>RRC: get_cell_info()
    RRC-->>DUPROC: cell_info_db
    DUPROC->>CUCP: on_cell_config_update_request()
    DUPROC-->>F1AP: du_setup_result
    F1AP-->>DU: F1 Setup Response
    
    Note over DU,CUCP: UE Context Creation
    DU->>F1AP: Initial UL RRC Message
    F1AP->>ADAPTER: on_ue_rrc_context_creation_request()
    ADAPTER->>DUPROC: handle_ue_rrc_context_creation_request()
    DUPROC->>RRC: add_ue()
    RRC-->>DUPROC: rrc_ue_interface
    DUPROC->>CUCP: on_rrc_ue_created()
    DUPROC-->>F1AP: ue_rrc_context_creation_response
```

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:110-184](), [lib/cu_cp/du_processor/du_processor_impl.cpp:226-283]()

### F1AP to RRC UE Adapters

The DU processor maintains adapters that forward F1AP messages to the appropriate RRC UE instance:

```mermaid
graph TB
    subgraph "F1AP Layer"
        F1AP["f1ap_cu<br/>Protocol Handler"]
    end
    
    subgraph "Adapter Maps [du_processor_impl]"
        CCCH["f1ap_rrc_ccch_adapters<br/>map<ue_index, adapter>"]
        DCCH["f1ap_rrc_dcch_adapters<br/>map<ue_index, adapter>"]
        F1AP_TX["rrc_ue_f1ap_adapters<br/>map<ue_index, adapter>"]
    end
    
    subgraph "RRC UE Layer"
        RRC_UE1["rrc_ue (UE 1)<br/>UL PDU Handler"]
        RRC_UE2["rrc_ue (UE 2)<br/>UL PDU Handler"]
    end
    
    F1AP -->|"Initial Message<br/>(CCCH)"| CCCH
    F1AP -->|"DL RRC Message<br/>(DCCH SRB1/SRB2)"| DCCH
    
    CCCH -->|"connect_rrc_ue()"| RRC_UE1
    DCCH -->|"connect_rrc_ue()"| RRC_UE2
    
    RRC_UE1 -->|"TX Messages"| F1AP_TX
    RRC_UE2 -->|"TX Messages"| F1AP_TX
    F1AP_TX --> F1AP
```

These adapters are created at [lib/cu_cp/du_processor/du_processor_impl.cpp:272-275]() during UE context creation:
- `f1ap_rrc_ccch_adapters` - Handles CCCH (Common Control Channel) messages for initial UE access
- `f1ap_rrc_dcch_adapters` - Handles DCCH (Dedicated Control Channel) messages on SRB1 and SRB2
- `rrc_ue_f1ap_adapters` - Reverse direction, sends RRC messages from RRC UE to F1AP

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:117-122](), [lib/cu_cp/du_processor/du_processor_impl.cpp:272-275]()

## DU Setup Procedure

When a DU connects, it sends an F1 Setup Request containing cell configuration information. The DU processor validates this configuration and registers the DU with the CU-CP.

### Setup Message Processing

```mermaid
flowchart TD
    START["F1 Setup Request Received"] --> VALIDATE_CELLS["Extract Cell Info<br/>rrc->get_cell_info()"]
    VALIDATE_CELLS --> CHECK_EMPTY{"Cell Info<br/>Empty?"}
    CHECK_EMPTY -->|Yes| REJECT1["Reject:<br/>Could not extract cell info"]
    CHECK_EMPTY -->|No| COLLECT_PLMN["Collect PLMN IDs and<br/>Measurement Configs"]
    
    COLLECT_PLMN --> CHECK_PLMN["du_setup_notif-><br/>on_du_setup_request()"]
    CHECK_PLMN --> PLMN_OK{"PLMNs<br/>Supported?"}
    PLMN_OK -->|No| REJECT2["Reject:<br/>PLMN not served"]
    PLMN_OK -->|Yes| VALIDATE_CFG["du_cfg_hdlr-><br/>handle_new_du_config()"]
    
    VALIDATE_CFG --> CFG_OK{"Config<br/>Valid?"}
    CFG_OK -->|No| REJECT3["Reject:<br/>Invalid config"]
    CFG_OK -->|Yes| UPDATE_MEAS["Update Cell Measurement<br/>Config in CU-CP"]
    
    UPDATE_MEAS --> STORE_RRC["rrc->store_cell_info_db()"]
    STORE_RRC --> ACCEPT["Accept:<br/>Prepare cells_to_be_activ_list"]
    ACCEPT --> RESPONSE["Return du_setup_result::accepted"]
```

The implementation at [lib/cu_cp/du_processor/du_processor_impl.cpp:110-184]() performs these steps:

1. **Cell Info Extraction** [lines 116-120](): Calls `rrc->get_cell_info()` to parse served cells list and extract RRC-relevant parameters
2. **PLMN Collection** [lines 123-143](): Iterates through cells, collects PLMN IDs, and builds measurement configurations including SSB timing, ARFCN, and PCI
3. **Admission Check** [lines 146-150](): Verifies with `du_setup_notif->on_du_setup_request()` that CU-CP accepts this DU and its PLMNs
4. **Configuration Validation** [lines 153-157](): Calls `du_cfg_hdlr->handle_new_du_config()` to validate and store DU configuration
5. **Measurement Config Update** [lines 160-166](): Updates cell measurement manager with SSB timing and frequency information
6. **Cell Info Storage** [line 169](): Stores validated cell info database in RRC DU for future UE operations
7. **Response Building** [lines 172-181](): Constructs accepted response with GNB-CU name, RRC version, and cells to activate

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:110-184]()

## UE RRC Context Creation

When a UE initiates a connection or is subject to handover, the DU processor creates an RRC UE context that manages RRC procedures for that UE.

### Context Creation Flow

```mermaid
sequenceDiagram
    participant F1AP as "f1ap_cu"
    participant ADAPTER as "f1ap_du_processor_adapter"
    participant DUPROC as "du_processor_impl"
    participant UEMNG as "ue_manager"
    participant RRC as "rrc_du"
    participant CUCP as "cu_cp_impl"
    
    F1AP->>ADAPTER: on_ue_rrc_context_creation_request()
    ADAPTER->>DUPROC: handle_ue_rrc_context_creation_request()
    
    Note over DUPROC: Validate Cell Configuration
    DUPROC->>DUPROC: du_cfg_hdlr->get_context()<br/>.find_cell(cgi)
    
    alt ue_index is invalid
        DUPROC->>UEMNG: add_ue(du_index, ...)
        UEMNG-->>DUPROC: new_ue_index
    else ue_index provided
        DUPROC->>UEMNG: set_ue_du_context()
        UEMNG-->>DUPROC: cu_cp_ue*
    end
    
    DUPROC->>DUPROC: create_rrc_ue()
    Note over DUPROC: Create RRC-F1AP Adapters
    DUPROC->>RRC: add_ue(rrc_ue_creation_message)
    RRC-->>DUPROC: rrc_ue_interface*
    DUPROC->>CUCP: on_rrc_ue_created()
    
    Note over DUPROC: Connect F1AP Adapters to RRC UE
    DUPROC->>DUPROC: f1ap_rrc_ccch_adapters[ue_index]<br/>.connect_rrc_ue()
    DUPROC->>DUPROC: f1ap_rrc_dcch_adapters[ue_index]<br/>.connect_rrc_ue()
    
    DUPROC-->>ADAPTER: ue_rrc_context_creation_response
    ADAPTER-->>F1AP: Response with notifiers
```

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:226-283]()

### RRC UE Creation Implementation

The `create_rrc_ue()` method at [lib/cu_cp/du_processor/du_processor_impl.cpp:186-224]() creates and configures an RRC UE entity:

| Step | Code Location | Action |
|------|---------------|--------|
| Create RRC-F1AP Adapter | [lines 193-195]() | Instantiate `rrc_ue_f1ap_pdu_adapter` for this UE to forward RRC messages to F1AP |
| Prepare Creation Message | [lines 200-212]() | Build `rrc_ue_creation_message` with UE index, C-RNTI, cell info, notifiers, and DU-to-CU container |
| Call RRC Factory | [line 214]() | `rrc->add_ue(rrc_ue_create_msg)` creates RRC UE and returns interface pointer |
| Notify CU-CP | [line 221]() | `cu_cp_notifier.on_rrc_ue_created()` allows CU-CP to connect UE-specific handlers |

The creation message includes:
- `ue_index` - Unique identifier assigned by UE manager
- `c_rnti` - Cell Radio Network Temporary Identifier assigned by DU
- `cell` - Serving cell information (CGI, TAC, PCI, bands)
- `f1ap_pdu_notifier` - Adapter to send DL RRC messages via F1AP
- `ngap_notifier` - Adapter to RRC UE to NGAP (connected by CU-CP after creation)
- `du_to_cu_container` - Initial UE capabilities and configuration from DU

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:186-224]()

## UE Context Release

When a UE disconnects or is released by the network, the DU processor coordinates release procedures across F1AP, E1AP (if CU-UP is involved), and RRC.

### DU-Initiated Release Flow

```mermaid
sequenceDiagram
    participant DU as "Distributed Unit"
    participant F1AP as "f1ap_cu"
    participant ADAPTER as "f1ap_du_processor_adapter"
    participant DUPROC as "du_processor_impl"
    participant CUCP as "cu_cp_impl"
    participant ROUTINE as "ue_context_release_routine"
    
    DU->>F1AP: UE Context Release Request
    F1AP->>ADAPTER: on_du_initiated_ue_context_release_request()
    ADAPTER->>DUPROC: handle_du_initiated_ue_context_release_request()
    
    Note over DUPROC: Convert F1AP cause to NGAP cause
    DUPROC->>DUPROC: f1ap_to_ngap_cause()
    
    DUPROC->>CUCP: on_ue_release_required()<br/>(async_task)
    
    Note over CUCP,ROUTINE: CU-CP launches release routine
    CUCP->>ROUTINE: launch ue_context_release_routine
    
    Note over ROUTINE: Routine coordinates<br/>E1AP, F1AP, and removal
```

The handler at [lib/cu_cp/du_processor/du_processor_impl.cpp:285-306]() processes DU-initiated releases:

1. **Lookup UE** [lines 289-293](): Find the UE by `ue_index` in the UE manager
2. **Schedule Async Task** [lines 298-305](): Launch coroutine on UE's task scheduler that:
   - Calls `cu_cp_notifier.on_ue_release_required()` with release request
   - Includes PDU session list and F1AP-to-NGAP cause conversion

**Sources:** [lib/cu_cp/du_processor/du_processor_impl.cpp:285-306]()

### Network-Initiated Release Flow

When the CU-CP initiates release (e.g., from NGAP), the `ue_context_release_routine` coordinates the multi-interface procedure:

```mermaid
flowchart TD
    START["ue_context_release_routine<br/>started by CU-CP"] --> GET_RELEASE["Get RRC Release Context<br/>rrc_ue->get_rrc_ue_release_context()"]
    
    GET_RELEASE --> CHECK_E1AP{"E1AP Bearer<br/>Context Exists?"}
    CHECK_E1AP -->|Yes| E1AP_RELEASE["e1ap_bearer_ctxt_mng-><br/>handle_bearer_context_release_command()"]
    CHECK_E1AP -->|No| F1AP_RELEASE
    E1AP_RELEASE --> F1AP_RELEASE["f1ap_ue_ctxt_mng-><br/>handle_ue_context_release_command()"]
    
    F1AP_RELEASE --> CHECK_RRC{"Requires<br/>RRC Release?"}
    CHECK_RRC -->|Yes| INCLUDE_RRC["Include rrc_release_pdu<br/>and srb_id in F1AP command"]
    CHECK_RRC -->|No| REMOVE_UE
    INCLUDE_RRC --> REMOVE_UE["ue_removal_handler-><br/>handle_ue_removal_request()"]
    
    REMOVE_UE --> COMPLETE["Return<br/>cu_cp_ue_context_release_complete"]
```

Implementation at [lib/cu_cp/routines/ue_context_release_routine.cpp:46-96]():

1. **Prepare Release Complete** [lines 53-64](): Get PDU session list and RRC release context with location info
2. **E1AP Release** [lines 66-74](): If CU-UP bearers exist, send Bearer Context Release Command with NGAP-to-E1AP cause conversion
3. **F1AP Release** [lines 77-87](): Send UE Context Release Command with:
   - NGAP-to-F1AP cause conversion
   - Optional RRC Release PDU if `requires_rrc_release` is true
   - SRB ID for RRC release transmission
4. **UE Removal** [line 91](): Call `handle_ue_removal_request()` to clean up all UE state

**Sources:** [lib/cu_cp/routines/ue_context_release_routine.cpp:46-96](), [lib/cu_cp/routines/ue_context_release_routine.h:33-64]()

## DU Processor Repository

The `du_processor_repository` manages multiple DU connections and provides lookup/routing functions for the CU-CP.

### Repository Structure

```mermaid
graph TB
    subgraph "du_processor_repository"
        REPO["Repository Core"]
        DU_DB["du_db<br/>map<du_index_t, du_context>"]
        CFG_MGR["du_configuration_manager<br/>Global DU Config State"]
    end
    
    subgraph "du_context (per DU)"
        NOTIFIER["du_processor_cu_cp_adapter<br/>Event Notifier to CU-CP"]
        PROCESSOR["du_processor unique_ptr<br/>DU-specific Logic"]
        TX_NOTIF["f1ap_message_notifier<br/>TX Path to DU"]
    end
    
    subgraph "Operations"
        ADD["add_du()<br/>Allocate du_index"]
        REMOVE["remove_du()<br/>Cleanup async"]
        FIND_PCI["find_du(pci_t)<br/>Lookup by PCI"]
        FIND_CGI["find_du(cgi)<br/>Lookup by CGI"]
        GET["get_du_processor()<br/>By Index"]
    end
    
    REPO --> DU_DB
    REPO --> CFG_MGR
    DU_DB --> NOTIFIER
    DU_DB --> PROCESSOR
    DU_DB --> TX_NOTIF
    
    REPO --> ADD
    REPO --> REMOVE
    REPO --> FIND_PCI
    REPO --> FIND_CGI
    REPO --> GET
```

**Sources:** [lib/cu_cp/du_processor/du_processor_repository.h:54-121](), [lib/cu_cp/du_processor/du_processor_repository.cpp:36-99]()

### DU Addition Process

The `add_du()` method at [lib/cu_cp/du_processor/du_processor_repository.cpp:43-74]() performs:

| Step | Code | Description |
|------|------|-------------|
| Index Allocation | [lines 45-53]() | `get_next_du_index()` finds first available index up to `max_nof_dus` |
| Context Creation | [lines 56-61]() | Insert `du_context` into map, connect adapters to CU-CP handlers |
| DU Processor Creation | [lines 63-71]() | Call `create_du_processor()` factory with config, notifiers, task scheduler, UE manager |

The created DU processor receives:
- `du_index` - Unique identifier for this DU
- `cu_cp_cfg` - Global CU-CP configuration
- `du_cfg_hdlr` - Handler from `du_configuration_manager` for this DU's config state
- `du_conn_notif` - Notifier to report DU connection events to CU-CP controller
- Notifiers for F1AP TX, CU-CP events, and common task scheduling

**Sources:** [lib/cu_cp/du_processor/du_processor_repository.cpp:43-74]()

### DU Removal Process

The `remove_du()` method at [lib/cu_cp/du_processor/du_processor_repository.cpp:76-99]() launches an async task:

```mermaid
sequenceDiagram
    participant CALLER as "CU-CP Controller"
    participant REPO as "du_processor_repository"
    participant F1AP as "f1ap_cu"
    participant DUPROC as "du_processor_impl"
    
    CALLER->>REPO: remove_du(du_index)
    REPO->>REPO: launch_async coroutine
    
    Note over REPO: Stop DU activity
    REPO->>DUPROC: get_f1ap_handler()
    REPO->>F1AP: stop()
    Note over F1AP: Aborts pending transactions,<br/>cleans up UE state
    
    Note over REPO: Erase from database
    REPO->>REPO: du_db.erase(du_index)
    
    REPO-->>CALLER: async_task<void> completes
```

The stop operation at [line 91]() calls `f1ap_handler.stop()` to:
- Cancel all pending F1AP procedures
- Release UE contexts associated with this DU
- Clean up any transaction state

After F1AP stops, the DU context is erased from `du_db` at [line 94](), which triggers destruction of the `du_processor_impl` and its owned components.

**Sources:** [lib/cu_cp/du_processor/du_processor_repository.cpp:76-99]()

### Cell Lookup Operations

The repository provides two cell lookup methods used by mobility and measurement managers:

**Find DU by PCI** [lib/cu_cp/du_processor/du_processor_repository.cpp:113-123]():
```cpp
du_index_t find_du(pci_t pci) {
  for (const auto& du : du_db) {
    if (du.second.processor->has_cell(pci)) {
      return du.first;
    }
  }
  return du_index_t::invalid;
}
```

**Find DU by CGI** [lib/cu_cp/du_processor/du_processor_repository.cpp:125-135]():
```cpp
du_index_t find_du(const nr_cell_global_id_t& cgi) {
  for (const auto& du : du_db) {
    if (du.second.processor->has_cell(cgi)) {
      return du.first;
    }
  }
  return du_index_t::invalid;
}
```

These iterate through all DUs and call the respective DU processor's `has_cell()` method, which queries the `du_configuration_handler` for cell presence.

**Sources:** [lib/cu_cp/du_processor/du_processor_repository.cpp:113-135]()

## Integration with CU-CP

The DU processor integrates with the broader CU-CP system through adapters and event handlers.

### Adapter Pattern Overview

```mermaid
graph LR
    subgraph "CU-CP Domain"
        CUCP["cu_cp_impl"]
        UEMNG["ue_manager"]
        MEAS["cell_meas_manager"]
        UE_REM["ue_removal_handler"]
        UE_CTX["ue_context_handler"]
    end
    
    subgraph "Adapters [adapters/du_processor_adapters.h]"
        DU_CUCP["du_processor_cu_cp_adapter<br/>Implements:<br/>du_processor_cu_cp_notifier"]
        CONN["du_processor_cu_cp_connection_adapter<br/>Implements:<br/>du_connection_notifier"]
    end
    
    subgraph "DU Processor Domain"
        DUPROC["du_processor_impl"]
        REPO["du_processor_repository"]
    end
    
    DUPROC -->|"Events"| DU_CUCP
    REPO -->|"Connection Events"| CONN
    
    DU_CUCP -->|"on_rrc_ue_created()"| CUCP
    DU_CUCP -->|"on_cell_config_update_request()"| MEAS
    DU_CUCP -->|"on_ue_removal_required()"| UE_REM
    DU_CUCP -->|"on_ue_release_required()"| UE_CTX
    DU_CUCP -->|"on_target_cell_sib1_required()"| CUCP
    
    CONN -->|"on_du_setup_request()"| CUCP
```

**Sources:** [lib/cu_cp/adapters/du_processor_adapters.h:33-103]()

### Event Notification Interface

The `du_processor_cu_cp_notifier` interface defines how DU processor events are communicated to CU-CP:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `on_cell_config_update_request()` | Update measurement config for cell | Forwards to `cu_cp_measurement_config_handler` |
| `on_rrc_ue_created()` | Notify of new RRC UE | Forwards to `cu_cp_du_event_handler` for adapter connection |
| `on_target_cell_sib1_required()` | Request SIB1 for handover target | Forwards to `cu_cp_du_event_handler` |
| `on_ue_removal_required()` | Request complete UE removal | Forwards to `cu_cp_ue_removal_handler` |
| `on_ue_release_required()` | Request UE context release | Forwards to `cu_cp_ue_context_manipulation_handler` |
| `on_transaction_info_loss()` | Report F1AP transaction failure | Forwards to `cu_cp_du_event_handler` |

The adapter implementation at [lib/cu_cp/adapters/du_processor_adapters.h:33-88]() uses dependency injection - handlers are connected via `connect_cu_cp()` method, then adapter methods forward calls to the appropriate handler.

**Sources:** [lib/cu_cp/adapters/du_processor_adapters.h:33-88](), [lib/cu_cp/du_processor/du_processor.h:104-135]()

### Connection to cu_cp_impl

In `cu_cp_impl` constructor at [lib/cu_cp/cu_cp_impl.cpp:74-82](), the DU repository is created with connections to CU-CP handlers:

```cpp
du_db(du_repository_config{cfg,
                          *this,                                    // cu_cp_du_handler
                          get_cu_cp_measurement_config_handler(),   // meas_config_handler
                          get_cu_cp_ue_removal_handler(),           // ue_removal_handler
                          get_cu_cp_ue_context_handler(),           // ue_context_handler
                          common_task_sched,
                          ue_mng,
                          conn_notifier,
                          srslog::fetch_basic_logger("CU-CP")})
```

This ensures all DU processor events are properly routed to the appropriate CU-CP subsystems.

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:74-82](), [lib/cu_cp/du_processor/du_processor_repository.h:42-52]()

---

# Page: UE Context and Mobility Management

# Mobility and Handover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/cu_cp/cu_cp.h](include/srsran/cu_cp/cu_cp.h)
- [include/srsran/ngap/ngap.h](include/srsran/ngap/ngap.h)
- [include/srsran/ngap/ngap_configuration.h](include/srsran/ngap/ngap_configuration.h)
- [include/srsran/ngap/ngap_configuration_helpers.h](include/srsran/ngap/ngap_configuration_helpers.h)
- [include/srsran/ngap/ngap_handover.h](include/srsran/ngap/ngap_handover.h)
- [lib/cu_cp/CMakeLists.txt](lib/cu_cp/CMakeLists.txt)
- [lib/cu_cp/adapters/du_processor_adapters.h](lib/cu_cp/adapters/du_processor_adapters.h)
- [lib/cu_cp/adapters/ngap_adapters.h](lib/cu_cp/adapters/ngap_adapters.h)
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
- [lib/ngap/ngap_asn1_converters.h](lib/ngap/ngap_asn1_converters.h)
- [lib/ngap/ngap_asn1_helpers.h](lib/ngap/ngap_asn1_helpers.h)
- [lib/ngap/ngap_asn1_packer.cpp](lib/ngap/ngap_asn1_packer.cpp)
- [lib/ngap/ngap_asn1_packer.h](lib/ngap/ngap_asn1_packer.h)
- [lib/ngap/ngap_error_indication_helper.h](lib/ngap/ngap_error_indication_helper.h)
- [lib/ngap/ngap_impl.cpp](lib/ngap/ngap_impl.cpp)
- [lib/ngap/ngap_impl.h](lib/ngap/ngap_impl.h)
- [lib/ngap/procedures/ng_setup_procedure.cpp](lib/ngap/procedures/ng_setup_procedure.cpp)
- [lib/ngap/procedures/ng_setup_procedure.h](lib/ngap/procedures/ng_setup_procedure.h)
- [lib/ngap/procedures/ngap_handover_preparation_procedure.cpp](lib/ngap/procedures/ngap_handover_preparation_procedure.cpp)
- [lib/ngap/procedures/ngap_handover_preparation_procedure.h](lib/ngap/procedures/ngap_handover_preparation_procedure.h)
- [lib/ngap/procedures/ngap_handover_resource_allocation_procedure.cpp](lib/ngap/procedures/ngap_handover_resource_allocation_procedure.cpp)
- [lib/ngap/procedures/ngap_handover_resource_allocation_procedure.h](lib/ngap/procedures/ngap_handover_resource_allocation_procedure.h)
- [lib/ngap/ue_context/ngap_ue_context.h](lib/ngap/ue_context/ngap_ue_context.h)
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.cpp)
- [tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h](tests/unittests/cu_cp/du_processor/du_processor_test_helpers.h)
- [tests/unittests/cu_cp/test_helpers.h](tests/unittests/cu_cp/test_helpers.h)
- [tests/unittests/ngap/CMakeLists.txt](tests/unittests/ngap/CMakeLists.txt)
- [tests/unittests/ngap/ngap_asn1_packer_test.cpp](tests/unittests/ngap/ngap_asn1_packer_test.cpp)
- [tests/unittests/ngap/ngap_error_indication_test.cpp](tests/unittests/ngap/ngap_error_indication_test.cpp)
- [tests/unittests/ngap/ngap_handover_test.cpp](tests/unittests/ngap/ngap_handover_test.cpp)
- [tests/unittests/ngap/ngap_nas_message_test.cpp](tests/unittests/ngap/ngap_nas_message_test.cpp)
- [tests/unittests/ngap/ngap_pdu_session_resource_modify_procedure_test.cpp](tests/unittests/ngap/ngap_pdu_session_resource_modify_procedure_test.cpp)
- [tests/unittests/ngap/ngap_pdu_session_resource_release_procedure_test.cpp](tests/unittests/ngap/ngap_pdu_session_resource_release_procedure_test.cpp)
- [tests/unittests/ngap/ngap_pdu_session_resource_setup_procedure_test.cpp](tests/unittests/ngap/ngap_pdu_session_resource_setup_procedure_test.cpp)
- [tests/unittests/ngap/ngap_test_helpers.cpp](tests/unittests/ngap/ngap_test_helpers.cpp)
- [tests/unittests/ngap/ngap_test_helpers.h](tests/unittests/ngap/ngap_test_helpers.h)
- [tests/unittests/ngap/ngap_test_messages.cpp](tests/unittests/ngap/ngap_test_messages.cpp)
- [tests/unittests/ngap/ngap_test_messages.h](tests/unittests/ngap/ngap_test_messages.h)
- [tests/unittests/ngap/ngap_ue_context_management_procedure_test.cpp](tests/unittests/ngap/ngap_ue_context_management_procedure_test.cpp)
- [tests/unittests/ngap/ngap_ue_context_test.cpp](tests/unittests/ngap/ngap_ue_context_test.cpp)
- [tests/unittests/ngap/test_helpers.h](tests/unittests/ngap/test_helpers.h)

</details>



## Purpose and Scope

This document describes the mobility and handover functionality in the CU-CP, which enables seamless UE transitions between cells and gNBs. The system implements both intra-CU handovers (UE moves between cells/DUs within the same CU-CP) and inter-CU handovers (UE moves between different CU-CPs). 

For information about cell measurement configuration that feeds handover decisions, see [Cell Measurement Manager](#3.1). For RRC reconfiguration procedures that deliver handover commands to UEs, see [RRC Layer](#3.3). For the broader CU-CP control plane architecture, see [CU-CP Architecture](#3.1).

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:1-1200](), [lib/cu_cp/CMakeLists.txt:60-66]()

## System Architecture

The mobility and handover system consists of several coordinating components within the CU-CP:

```mermaid
graph TB
    subgraph "Mobility Control"
        MM["mobility_manager<br/>(mobility_mng)"]
        CMM["cell_meas_manager<br/>(cell_meas_mng)"]
        CUCP["cu_cp_impl"]
    end
    
    subgraph "Handover Routines"
        INTRA_SRC["intra_cu_handover_routine"]
        INTRA_TGT["intra_cu_handover_target_routine"]
        INTER_SRC["inter_cu_handover_source_routine"]
        INTER_TGT["inter_cu_handover_target_routine"]
        INTER_EXEC["inter_cu_handover_execution_target_routine"]
        HO_RECONFIG["handover_reconfiguration_routine"]
    end
    
    subgraph "Protocol Interfaces"
        NGAP["ngap_impl"]
        F1AP["f1ap_cu"]
        E1AP["e1ap_bearer_context_manager"]
        RRC["rrc_ue_impl"]
    end
    
    subgraph "Resources"
        UEMNG["ue_manager"]
        DUDB["du_processor_repository"]
    end
    
    CMM -->|"measurement reports"| MM
    MM -->|"handover decisions"| CUCP
    
    CUCP -->|"launch"| INTRA_SRC
    CUCP -->|"launch"| INTRA_TGT
    CUCP -->|"launch"| INTER_SRC
    CUCP -->|"launch"| INTER_TGT
    CUCP -->|"launch"| INTER_EXEC
    
    INTRA_SRC -->|"coordinates"| HO_RECONFIG
    INTER_SRC -->|"coordinates"| HO_RECONFIG
    
    INTRA_SRC -->|"F1AP UE Context Setup"| F1AP
    INTRA_TGT -->|"F1AP UE Context Modification"| F1AP
    INTRA_SRC -->|"E1AP Bearer Context Modification"| E1AP
    
    INTER_SRC -->|"Handover Required"| NGAP
    INTER_TGT -->|"Handover Request Ack"| NGAP
    
    HO_RECONFIG -->|"RRC Reconfiguration"| RRC
    
    INTRA_SRC -.->|"query cells"| DUDB
    INTRA_SRC -.->|"context transfer"| UEMNG
```

**Sources:** [lib/cu_cp/cu_cp_impl.h:206-252](), [lib/cu_cp/cu_cp_impl.cpp:70-124](), [lib/cu_cp/CMakeLists.txt:21-23]()

## Mobility Manager

The `mobility_manager` is the central orchestrator for handover decisions and execution. It receives measurement reports from the `cell_meas_manager` and determines when handovers should be triggered based on configured policies.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `mobility_mng` | `mobility_manager` | Main mobility decision engine in `cu_cp_impl` |
| `mobility_manager_config` | Configuration | Handover thresholds, A3 offset parameters |
| `mobility_manager_ev_notifier` | Adapter | Connects mobility manager events to CU-CP handlers |
| `get_metrics_handler()` | Interface | Tracks handover preparation/execution metrics |

The mobility manager is initialized in the CU-CP constructor and connected to other components through adapters:

```mermaid
graph LR
    CONFIG["mobility_manager_config"] -->|"configure"| MM["mobility_manager"]
    CMM["cell_meas_manager"] -->|"measurement_report"| MM
    MM -->|"cu_cp_intra_cu_handover_request"| CUCP["cu_cp_impl"]
    MM -->|"cu_cp_inter_cu_handover_request"| CUCP
    ADAPTER["mobility_manager_adapter"] -->|"notifier interface"| MM
    MM -->|"metrics"| METRICS["handover_metrics_aggregator"]
```

**Sources:** [lib/cu_cp/cu_cp_impl.h:251-252](), [lib/cu_cp/cu_cp_impl.cpp:86-100](), [lib/cu_cp/adapters/mobility_manager_adapters.h:1-50]()

## Handover Types and Procedures

### Intra-CU Handover

Intra-CU handover occurs when a UE moves between cells managed by different DUs under the same CU-CP. This is the most common handover type and does not require core network involvement.

#### Procedure Flow

```mermaid
sequenceDiagram
    participant MM as mobility_manager
    participant CUCP as cu_cp_impl
    participant SRC_DU as Source DU<br/>(F1AP)
    participant TGT_DU as Target DU<br/>(F1AP)
    participant CU_UP as CU-UP<br/>(E1AP)
    participant RRC as rrc_ue_impl
    participant UE as User Equipment
    
    Note over MM,CUCP: Handover Decision Phase
    MM->>CUCP: handle_intra_cu_handover_request
    CUCP->>CUCP: launch intra_cu_handover_routine
    
    Note over CUCP,TGT_DU: Preparation Phase (Source Side)
    CUCP->>TGT_DU: F1AP UE Context Setup Request<br/>(with handover preparation)
    TGT_DU-->>CUCP: F1AP UE Context Setup Response<br/>(with RRC container)
    
    Note over CUCP,CU_UP: Bearer Setup Phase
    CUCP->>CU_UP: E1AP Bearer Context Modification Request<br/>(update DL tunnel endpoints)
    CU_UP-->>CUCP: E1AP Bearer Context Modification Response
    
    Note over CUCP,UE: Execution Phase
    CUCP->>RRC: handover_reconfiguration_routine
    RRC->>UE: RRC Reconfiguration<br/>(with mobility control info)
    
    Note over CUCP,TGT_DU: Target Side Processing
    CUCP->>CUCP: handle_handover_reconfiguration_sent
    CUCP->>CUCP: launch intra_cu_handover_target_routine
    
    UE->>TGT_DU: Random Access + RRC Reconfiguration Complete
    TGT_DU->>CUCP: UL RRC Message Transfer
    
    Note over CUCP,SRC_DU: Source Cleanup
    CUCP->>SRC_DU: F1AP UE Context Release Command
    CUCP->>CU_UP: E1AP Bearer Context Modification<br/>(finalize paths)
```

**Key Routines:**
- `intra_cu_handover_routine` - Coordinates source-side preparation [lib/cu_cp/routines/mobility/intra_cu_handover_routine.cpp:1-200]()
- `intra_cu_handover_target_routine` - Manages target-side completion [lib/cu_cp/routines/mobility/intra_cu_handover_target_routine.cpp:1-150]()
- `handover_reconfiguration_routine` - Delivers RRC reconfiguration to UE [lib/cu_cp/routines/mobility/handover_reconfiguration_routine.cpp:1-100]()

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:896-914](), [lib/cu_cp/cu_cp_impl.cpp:530-549](), [lib/cu_cp/routines/mobility/intra_cu_handover_routine.cpp:1-50]()

### Inter-CU Handover

Inter-CU handover involves moving a UE between cells managed by different CU-CPs. This requires coordination through the AMF via NGAP signaling.

#### Source-Side Procedure

The source CU-CP initiates the handover by sending a Handover Required message to the AMF:

```mermaid
sequenceDiagram
    participant MM as mobility_manager
    participant SRC_CUCP as Source cu_cp_impl
    participant NGAP as ngap_impl
    participant AMF as AMF
    participant RRC as rrc_ue_impl
    participant UE as UE
    
    Note over MM,SRC_CUCP: Decision Phase
    MM->>SRC_CUCP: Inter-CU handover request
    SRC_CUCP->>SRC_CUCP: handle_transmission_of_handover_required
    SRC_CUCP->>SRC_CUCP: launch inter_cu_handover_source_routine
    
    Note over SRC_CUCP,AMF: Preparation Phase
    SRC_CUCP->>RRC: get_packed_handover_preparation_message
    RRC-->>SRC_CUCP: HandoverPreparationInformation container
    SRC_CUCP->>NGAP: handle_handover_preparation_request
    NGAP->>AMF: Handover Required
    
    AMF->>NGAP: Handover Command
    NGAP-->>SRC_CUCP: ngap_handover_preparation_response
    SRC_CUCP->>SRC_CUCP: handle_new_handover_command
    
    Note over SRC_CUCP,UE: Execution Phase
    SRC_CUCP->>RRC: RRC Reconfiguration<br/>(with handover command)
    RRC->>UE: RRC Reconfiguration
    
    Note over SRC_CUCP,AMF: Status Transfer
    SRC_CUCP->>NGAP: UL RAN Status Transfer
    NGAP->>AMF: Uplink RAN Status Transfer
```

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:779-808](), [lib/cu_cp/routines/mobility/inter_cu_handover_source_routine.cpp:1-100]()

#### Target-Side Procedure

The target CU-CP receives the handover request from the AMF and prepares resources:

```mermaid
sequenceDiagram
    participant AMF as AMF
    participant NGAP as ngap_impl
    participant TGT_CUCP as Target cu_cp_impl
    participant TGT_DU as Target DU
    participant CU_UP as CU-UP
    participant UE as UE
    
    Note over AMF,TGT_CUCP: Preparation Phase
    AMF->>NGAP: Handover Request
    NGAP->>NGAP: handle_handover_request
    NGAP->>TGT_CUCP: handle_ue_index_allocation_request
    TGT_CUCP-->>NGAP: New ue_index
    NGAP->>TGT_CUCP: handle_handover_request<br/>(security context setup)
    TGT_CUCP->>TGT_CUCP: launch inter_cu_handover_target_routine
    
    Note over TGT_CUCP,CU_UP: Resource Allocation
    TGT_CUCP->>CU_UP: E1AP Bearer Context Setup Request
    CU_UP-->>TGT_CUCP: Bearer Context Setup Response
    TGT_CUCP->>TGT_DU: F1AP UE Context Setup Request
    TGT_DU-->>TGT_CUCP: UE Context Setup Response
    
    TGT_CUCP->>NGAP: Handover Request Acknowledge
    NGAP->>AMF: Handover Request Acknowledge
    
    Note over TGT_CUCP,UE: Execution Phase
    AMF->>NGAP: DL RAN Status Transfer
    NGAP->>TGT_CUCP: handle_dl_ran_status_transfer
    
    TGT_CUCP->>TGT_CUCP: handle_n2_handover_execution
    TGT_CUCP->>TGT_CUCP: launch inter_cu_handover_execution_target_routine
    
    UE->>TGT_DU: RRC Reconfiguration Complete
    TGT_DU->>TGT_CUCP: UL RRC Message Transfer
    TGT_CUCP->>NGAP: Handover Notify
    NGAP->>AMF: Handover Notify
```

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:731-752](), [lib/cu_cp/cu_cp_impl.cpp:754-777](), [lib/cu_cp/routines/mobility/inter_cu_handover_target_routine.cpp:1-100](), [lib/cu_cp/routines/mobility/inter_cu_handover_execution_target_routine.cpp:1-100]()

## Measurement Management Integration

The `cell_meas_manager` continuously monitors UE measurements and triggers handover decisions:

```mermaid
graph TB
    subgraph "Measurement Collection"
        RRC["rrc_ue_impl"] -->|"rrc_meas_results"| CMM["cell_meas_manager"]
        DUPROC["du_processor"] -->|"serving_cell_meas_config"| CMM
    end
    
    subgraph "Measurement Processing"
        CMM -->|"analyze reports"| EVAL["Evaluation Engine"]
        EVAL -->|"threshold exceeded"| DECISION["Handover Decision"]
    end
    
    subgraph "Handover Trigger"
        DECISION -->|"cell_meas_mobility_notifier"| MM["mobility_manager"]
        MM -->|"handover request"| CUCP["cu_cp_impl"]
    end
    
    subgraph "Configuration"
        CONFIG["meas_manager_config"] -->|"A3 offset, TTT"| CMM
    end
```

**Key Functions:**
- `handle_measurement_report()` - Processes RRC measurement reports [lib/cu_cp/cu_cp_impl.cpp:886-889]()
- `handle_measurement_config_request()` - Generates measurement configuration for UEs [lib/cu_cp/cu_cp_impl.cpp:878-884]()
- `handle_cell_config_update_request()` - Updates cell measurement parameters [lib/cu_cp/cu_cp_impl.cpp:891-894]()

**Sources:** [lib/cu_cp/cu_cp_impl.h:210-211](), [lib/cu_cp/cu_cp_impl.cpp:70-82]()

## UE Context Transfer and State Management

During handover, the UE context must be carefully managed to ensure continuity of service. The system handles multiple aspects of context transfer:

### Context Components

| Component | Transfer Mechanism | Handler |
|-----------|-------------------|---------|
| NGAP Context | `ngap->update_ue_index()` | [lib/cu_cp/cu_cp_impl.cpp:551-570]() |
| E1AP Context | `cu_up_db.find_cu_up_processor()->update_ue_index()` | [lib/cu_cp/cu_cp_impl.cpp:569]() |
| F1AP Context (Intra-DU) | `f1ap_handler.handle_ue_id_update()` | [lib/cu_cp/cu_cp_impl.cpp:469-477]() |
| Security Context | Transferred in handover preparation | [lib/cu_cp/cu_cp_impl.cpp:610-614]() |
| UP Resource Manager | Contains PDU sessions and DRBs | Context maintained |
| RRC State | Transferred via `rrc_ue_transfer_context` | [lib/cu_cp/du_processor/du_processor_impl.cpp:189-214]() |

### Context Push Flow

```mermaid
graph LR
    subgraph "Source UE Context"
        SRC_NGAP["NGAP UE ID<br/>AMF-UE-ID, RAN-UE-ID"]
        SRC_E1AP["E1AP Context<br/>Bearer contexts"]
        SRC_F1AP["F1AP Context<br/>gNB-DU-UE-F1AP-ID"]
        SRC_RRC["RRC State<br/>Security, capabilities"]
    end
    
    subgraph "Transfer Operation"
        PUSH["handle_handover_ue_context_push"]
    end
    
    subgraph "Target UE Context"
        TGT_NGAP["New NGAP Context"]
        TGT_E1AP["New E1AP Context"]
        TGT_F1AP["New F1AP Context"]
        TGT_RRC["New RRC State"]
    end
    
    SRC_NGAP -->|"update_ue_index"| PUSH
    SRC_E1AP -->|"update_ue_index"| PUSH
    SRC_F1AP -.->|"same DU only"| PUSH
    SRC_RRC -->|"via prep message"| PUSH
    
    PUSH --> TGT_NGAP
    PUSH --> TGT_E1AP
    PUSH --> TGT_F1AP
    PUSH --> TGT_RRC
```

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:551-570](), [lib/cu_cp/cu_cp_impl_interface.h:269-297]()

## Handover UE Release Timer

To handle cases where a UE fails to complete handover, the system employs a release timer mechanism:

```mermaid
graph TB
    subgraph "Timer Initialization"
        INIT["initialize_handover_ue_release_timer"]
        CONFIG["handover_ue_release_timeout<br/>(configurable)"]
        REQ["cu_cp_ue_context_release_request"]
    end
    
    subgraph "Timer Management"
        TIMER["Unique Timer<br/>(per UE)"]
        UE["cu_cp_ue<br/>.get_handover_ue_release_timer()"]
    end
    
    subgraph "Timer Expiration"
        EXPIRE["on_timeout()"]
        RELEASE["UE Context Release<br/>to AMF"]
    end
    
    subgraph "Early Completion"
        REEST["RRC Reestablishment"] -.->|"stop timer"| TIMER
        COMPLETE["Handover Success"] -.->|"stop timer"| TIMER
    end
    
    INIT --> TIMER
    CONFIG --> INIT
    REQ --> INIT
    
    TIMER -->|"is_running()"| UE
    TIMER -->|"timeout"| EXPIRE
    EXPIRE --> RELEASE
```

**Key Implementation Points:**
- Timer is checked before processing bearer context release requests [lib/cu_cp/cu_cp_impl.cpp:209-212]()
- Timer is checked and stopped during RRC reestablishment [lib/cu_cp/cu_cp_impl.cpp:306-310]()
- The interface is defined in `cu_cp_ue_context_manipulation_handler` [lib/cu_cp/cu_cp_impl_interface.h:289-296]()

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:209-212](), [lib/cu_cp/cu_cp_impl.cpp:306-310](), [lib/cu_cp/cu_cp_impl_interface.h:289-296]()

## Handover Routine Details

### Routine Hierarchy and Responsibilities

The handover implementation uses a multi-level routine structure where each routine has a specific responsibility:

```mermaid
graph TB
    subgraph "Top-Level Orchestrators"
        INTRA_SRC["intra_cu_handover_routine<br/>Coordinates source side"]
        INTER_SRC["inter_cu_handover_source_routine<br/>Coordinates source side + NGAP"]
        INTER_TGT["inter_cu_handover_target_routine<br/>Coordinates target preparation"]
    end
    
    subgraph "Execution Routines"
        INTRA_TGT["intra_cu_handover_target_routine<br/>Target-side completion"]
        INTER_EXEC["inter_cu_handover_execution_target_routine<br/>Target-side completion + NGAP"]
    end
    
    subgraph "Common Subroutines"
        HO_RECONFIG["handover_reconfiguration_routine<br/>RRC delivery to UE"]
        BEARER_MOD["Bearer context modification<br/>(via E1AP)"]
        UE_CTX_SETUP["UE context setup<br/>(via F1AP)"]
    end
    
    INTRA_SRC -->|"launches"| HO_RECONFIG
    INTRA_SRC -->|"performs"| BEARER_MOD
    INTRA_SRC -->|"performs"| UE_CTX_SETUP
    INTRA_SRC -.->|"triggers via cu_cp"| INTRA_TGT
    
    INTER_SRC -->|"coordinates"| HO_RECONFIG
    INTER_SRC -.->|"AMF initiates"| INTER_TGT
    INTER_TGT -.->|"AMF triggers"| INTER_EXEC
    
    INTER_EXEC -->|"performs"| BEARER_MOD
```

**Sources:** [lib/cu_cp/CMakeLists.txt:60-66](), [lib/cu_cp/routines/mobility/intra_cu_handover_routine.cpp:1-50]()

### Common Helper Functions

The mobility subsystem uses several helper functions defined in `mobility_helpers.cpp`:

| Function | Purpose | Location |
|----------|---------|----------|
| `fill_f1ap_ue_context_setup_request()` | Prepares F1AP context for target cell | [lib/cu_cp/routines/mobility/mobility_helpers.cpp]() |
| `update_ue_context()` | Updates UE context during handover | [lib/cu_cp/routines/mobility/mobility_helpers.cpp]() |
| `create_handover_preparation_message()` | Builds RRC container for inter-CU HO | [lib/cu_cp/routines/mobility/mobility_helpers.cpp]() |

**Sources:** [lib/cu_cp/CMakeLists.txt:60]()

## Protocol Interface Integration

### F1AP Interaction

The F1AP interface handles UE context operations at the DU:

```mermaid
graph LR
    subgraph "Handover Routines"
        HO_ROUTINE["Handover Routine"]
    end
    
    subgraph "F1AP Interface"
        F1AP["f1ap_ue_context_manager"]
        SETUP["handle_ue_context_setup_request<br/>(target cell prep)"]
        MOD["handle_ue_context_modification_request<br/>(path switch)"]
        REL["handle_ue_context_release_command<br/>(source cleanup)"]
    end
    
    HO_ROUTINE -->|"Target preparation"| SETUP
    HO_ROUTINE -->|"Bearer updates"| MOD
    HO_ROUTINE -->|"Source release"| REL
    
    SETUP -->|"f1ap_ue_context_setup_response"| HO_ROUTINE
    MOD -->|"f1ap_ue_context_modification_response"| HO_ROUTINE
    REL -->|"ue_index"| HO_ROUTINE
```

**Sources:** [lib/cu_cp/du_processor/du_processor.h:41-62](), [tests/unittests/cu_cp/test_helpers.h:444-533]()

### E1AP Interaction

The E1AP interface manages bearer contexts at the CU-UP:

```mermaid
graph TB
    subgraph "Handover Events"
        PATH_SWITCH["Path Switch<br/>(tunnel endpoint change)"]
        BEARER_ADD["Add Bearers<br/>(target cell)"]
    end
    
    subgraph "E1AP Bearer Context Manager"
        BEARER_MGR["e1ap_bearer_context_manager"]
        SETUP["handle_bearer_context_setup_request"]
        MOD["handle_bearer_context_modification_request"]
    end
    
    subgraph "E1AP Messages"
        REQ["e1ap_bearer_context_modification_request<br/>{ng_ran_bearer_context_mod_request}"]
        RESP["e1ap_bearer_context_modification_response<br/>{pdu_session_resource_modified_list}"]
    end
    
    PATH_SWITCH --> MOD
    BEARER_ADD --> SETUP
    
    MOD --> REQ
    SETUP --> REQ
    
    REQ -->|"to CU-UP"| BEARER_MGR
    BEARER_MGR -->|"from CU-UP"| RESP
    
    RESP --> PATH_SWITCH
    RESP --> BEARER_ADD
```

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:530-549](), [tests/unittests/cu_cp/test_helpers.h:222-398]()

### NGAP Interaction

For inter-CU handover, NGAP coordinates with the AMF:

```mermaid
graph LR
    subgraph "Source CU-CP"
        SRC_PREP["handle_handover_preparation_request"]
        SRC_CMD["handle_new_handover_command"]
        SRC_STATUS["handle_ul_ran_status_transfer"]
    end
    
    subgraph "NGAP Messages"
        HO_REQ["Handover Required"]
        HO_CMD["Handover Command"]
        UL_STATUS["Uplink RAN Status Transfer"]
        HO_NOTIFY["Handover Notify"]
    end
    
    subgraph "Target CU-CP"
        TGT_ALLOC["handle_ue_index_allocation_request"]
        TGT_REQ["handle_ngap_handover_request"]
        TGT_EXEC["handle_n2_handover_execution"]
        TGT_STATUS["handle_dl_ran_status_transfer_required"]
    end
    
    SRC_PREP -->|"generates"| HO_REQ
    HO_CMD -->|"received"| SRC_CMD
    SRC_STATUS -->|"generates"| UL_STATUS
    
    TGT_ALLOC -->|"prepares"| TGT_REQ
    TGT_REQ -->|"responds to"| HO_REQ
    TGT_EXEC -->|"generates"| HO_NOTIFY
```

**Sources:** [include/srsran/ngap/ngap.h:266-290](), [lib/ngap/ngap_impl.cpp:340-345](), [lib/cu_cp/cu_cp_impl.cpp:731-808]()

## Metrics and Observability

The mobility manager tracks handover performance metrics:

```mermaid
graph TB
    subgraph "Metric Collection Points"
        PREP_REQ["handle_transmission_of_handover_required"]
        PREP_SUCCESS["handle_new_handover_command"]
    end
    
    subgraph "Metrics Handler"
        METRICS["mobility_mng.get_metrics_handler()"]
        PREP_METRIC["aggregate_requested_handover_preparation()"]
        SUCCESS_METRIC["aggregate_successful_handover_preparation()"]
    end
    
    subgraph "Reporting"
        REPORT["Handover success rate"]
        TIMING["Handover latency"]
    end
    
    PREP_REQ -->|"increment"| PREP_METRIC
    PREP_SUCCESS -->|"increment"| SUCCESS_METRIC
    
    PREP_METRIC --> METRICS
    SUCCESS_METRIC --> METRICS
    
    METRICS --> REPORT
    METRICS --> TIMING
```

**Key Tracking Points:**
- Handover preparation requests [lib/cu_cp/cu_cp_impl.cpp:782-783]()
- Successful handover preparations [lib/cu_cp/cu_cp_impl.cpp:787-788]()
- Metrics accessed via `mobility_mng.get_metrics_handler()` [lib/cu_cp/cu_cp_impl.h:162]()

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:779-808](), [lib/cu_cp/cu_cp_impl.h:162]()

## Configuration Parameters

Key configuration parameters for mobility and handover are defined in `mobility_manager_config`:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `a3_offset` | Integer | RSRP offset for A3 event (neighbor better than serving) |
| `time_to_trigger` | Duration | Hysteresis timer before triggering handover |
| `report_cfg_id` | Integer | Measurement report configuration identifier |
| `meas_obj_id` | Integer | Measurement object identifier |

Configuration is passed during mobility manager initialization in the CU-CP constructor:

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:86-100]()

## Error Handling and Fallback

The system handles various failure scenarios during handover:

### Handover Cancellation

```mermaid
graph TB
    ONGOING["Ongoing Handover<br/>(ho_context present)"]
    REEST["RRC Reestablishment Request"]
    CANCEL["Cancel Handover Transaction"]
    TIMER["Stop Handover UE Release Timer"]
    
    ONGOING -->|"UE reconnects"| REEST
    REEST --> CANCEL
    CANCEL --> TIMER
    
    CANCEL -.->|"target_ue->get_rrc_ue()-><br/>cancel_handover_reconfiguration_transaction()"| TARGET["Target UE RRC"]
```

**Implementation:** [lib/cu_cp/cu_cp_impl.cpp:312-323]()

### Context Release During Handover

If context release requests arrive during handover, they are queued or ignored:

- Bearer Context Release Requests are ignored if `handover_ue_release_timer.is_running()` [lib/cu_cp/cu_cp_impl.cpp:209-212]()
- Inactivity notifications are ignored during ongoing handovers [lib/cu_cp/cu_cp_impl.cpp:239-242]()

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:204-264]()

## Summary

The mobility and handover system in srsRAN CU-CP provides comprehensive support for UE mobility across cells and gNBs. Key characteristics include:

- **Dual handover types**: Intra-CU (CU-local) and Inter-CU (via AMF)
- **Multi-phase procedures**: Preparation, execution, and completion phases
- **Context continuity**: Seamless transfer of NGAP, E1AP, F1AP, and RRC contexts
- **Robust error handling**: Handover cancellation, timeout management, and fallback mechanisms
- **Comprehensive metrics**: Tracking of handover success rates and timing
- **Measurement-driven decisions**: Integration with cell measurement management

The implementation follows the 3GPP specifications for handover procedures while providing a clean separation of concerns through well-defined routine classes and protocol interface abstractions.

**Sources:** [lib/cu_cp/cu_cp_impl.cpp:1-1200](), [lib/cu_cp/CMakeLists.txt:60-66]()

---

# Page: User Plane Components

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

# Page: CU-UP Architecture

# CU-UP Architecture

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



## Purpose and Scope

This document describes the internal architecture of the CU-UP (Central Unit - User Plane) component within the srsRAN_Project repository. It covers the orchestration layer, UE management, PDU session lifecycle, and executor isolation model used for data processing.

For information about:
- Control plane components and CU-CP architecture, see [CU-CP Architecture](#3.1)
- PDCP layer implementation details, see [PDCP Layer](#4.3)
- RLC layer implementation, see [RLC Layer](#4.4)
- E1AP protocol handling, see [NGAP and AMF Interface](#3.2) (similar pattern for E1AP in CU-UP)

---

## Overall Architecture

### Component Hierarchy

The CU-UP architecture follows a hierarchical design with clear separation of concerns:

```mermaid
graph TB
    subgraph "Top Level"
        CU_UP["cu_up<br/>(cu_up_impl.h)"]
    end
    
    subgraph "Management Layer"
        CU_UP_MGR["cu_up_manager_impl<br/>Bearer Context Management"]
        UE_MGR["ue_manager<br/>UE Lifecycle"]
    end
    
    subgraph "Per-UE Layer"
        UE_CTX["ue_context<br/>Security & Executors"]
        PDU_MGR["pdu_session_manager_impl<br/>PDU Session Lifecycle"]
    end
    
    subgraph "Per-PDU-Session Layer"
        PDU_SESS["pdu_session<br/>Session-wide entities"]
        DRB_CTX["drb_context<br/>Per-DRB entities"]
    end
    
    subgraph "Protocol Entities"
        SDAP["sdap_entity"]
        GTPU_NGU["gtpu_tunnel_ngu"]
        PDCP["pdcp_entity"]
        F1U["f1u_bearer"]
    end
    
    CU_UP --> CU_UP_MGR
    CU_UP_MGR --> UE_MGR
    UE_MGR --> UE_CTX
    UE_CTX --> PDU_MGR
    PDU_MGR --> PDU_SESS
    PDU_SESS --> SDAP
    PDU_SESS --> GTPU_NGU
    PDU_SESS --> DRB_CTX
    DRB_CTX --> PDCP
    DRB_CTX --> F1U
```

**Sources:** [lib/cu_up/cu_up_impl.h](), [lib/cu_up/cu_up_manager_impl.h](), [lib/cu_up/ue_manager.h](), [lib/cu_up/ue_context.h](), [lib/cu_up/pdu_session_manager_impl.h](), [lib/cu_up/pdu_session.h](), [lib/cu_up/drb_context.h]()

### Main Component Interaction

```mermaid
graph TB
    subgraph "External Interfaces"
        CU_CP["CU-CP<br/>(E1AP)"]
        DU["DU<br/>(F1-U)"]
        UPF["UPF<br/>(N3 GTP-U)"]
    end
    
    subgraph "cu_up (cu_up_impl)"
        E1AP_IF["e1ap_interface<br/>E1AP handler"]
        CU_UP_MNG["cu_up_manager<br/>Bearer orchestrator"]
        NGU_DEMUX["gtpu_demux<br/>N3 GTP-U demux"]
        NGU_ECHO["gtpu_echo<br/>Echo handler"]
        N3_ALLOC["n3_teid_allocator<br/>gtpu_teid_pool"]
        F1U_ALLOC["f1u_teid_allocator<br/>gtpu_teid_pool"]
        MAIN_LOOP["main_ctrl_loop<br/>fifo_async_task_scheduler"]
    end
    
    subgraph "Adapters"
        E1_ADAPT["e1ap_cu_up_manager_adapter"]
        GTPU_ADAPT["gw_data_gtpu_demux_adapter"]
        UDP_ADAPT["gtpu_network_gateway_adapter"]
    end
    
    CU_CP <-->|"E1 Messages"| E1AP_IF
    E1AP_IF <--> E1_ADAPT
    E1_ADAPT <--> CU_UP_MNG
    
    UPF <-->|"GTP-U PDUs"| GTPU_ADAPT
    GTPU_ADAPT <--> NGU_DEMUX
    NGU_DEMUX -->|"Control TEID"| NGU_ECHO
    NGU_ECHO --> UDP_ADAPT
    UDP_ADAPT --> UPF
    
    DU <-->|"F1-U Bearers"| CU_UP_MNG
    
    N3_ALLOC -->|"Allocate TEIDs"| CU_UP_MNG
    F1U_ALLOC -->|"Allocate TEIDs"| CU_UP_MNG
    MAIN_LOOP -->|"Schedule Tasks"| CU_UP_MNG
```

**Sources:** [lib/cu_up/cu_up_impl.cpp:77-164](), [lib/cu_up/adapters/e1ap_adapters.h](), [lib/cu_up/adapters/gtpu_adapters.h](), [lib/cu_up/adapters/gw_adapters.h]()

---

## Core Classes and Their Responsibilities

### cu_up Class

The `cu_up` class ([lib/cu_up/cu_up_impl.h:41-104]()) is the top-level orchestrator that:
- Initializes all CU-UP components during construction
- Manages the E1 Setup procedure and connection to CU-CP
- Handles start/stop lifecycle via asynchronous coroutines
- Provides the main control loop (`fifo_async_task_scheduler`) for coordinating procedures

**Key Members:**
- `e1ap`: E1AP interface for CU-CP communication
- `cu_up_mng`: CU-UP manager for bearer context operations
- `ngu_demux`: GTP-U demux for N3 interface
- `n3_teid_allocator`, `f1u_teid_allocator`: TEID pools for tunnel endpoints
- `main_ctrl_loop`: Task scheduler for asynchronous procedures

**Key Methods:**
- `start()`: Initiates E1 Setup and connects to CU-CP ([lib/cu_up/cu_up_impl.cpp:171-213]())
- `stop()`: Gracefully shuts down CU-UP, releasing all UEs ([lib/cu_up/cu_up_impl.cpp:215-267]())
- `handle_stop_command()`: Stops listening to network traffic and removes UEs ([lib/cu_up/cu_up_impl.cpp:269-288]())

**Sources:** [lib/cu_up/cu_up_impl.h:41-104](), [lib/cu_up/cu_up_impl.cpp:77-300]()

### cu_up_manager_impl Class

The `cu_up_manager_impl` class ([lib/cu_up/cu_up_manager_impl.h:61-135]()) manages bearer context procedures:
- Handles E1AP messages for bearer context setup, modification, and release
- Coordinates with `ue_manager` for UE lifecycle
- Schedules asynchronous tasks on the main control loop

**Key Members:**
- `ue_mng`: Unique pointer to `ue_manager` for UE management
- `e1ap`: Reference to E1AP interface
- `qos`: Map of QoS configurations per 5QI
- `cu_up_task_scheduler`: Reference to main control loop

**Key Methods:**
- `handle_bearer_context_setup_request()`: Creates UE context and sets up PDU sessions ([lib/cu_up/cu_up_manager_impl.cpp:93-132]())
- `handle_bearer_context_modification_request()`: Modifies existing bearer contexts ([lib/cu_up/cu_up_manager_impl.cpp:134-151]())
- `handle_bearer_context_release_command()`: Removes UE context ([lib/cu_up/cu_up_manager_impl.cpp:154-169]())
- `schedule_ue_async_task()`: Schedules task on UE-specific executor ([lib/cu_up/cu_up_manager_impl.cpp:87-90]())

**Sources:** [lib/cu_up/cu_up_manager_impl.h:61-135](), [lib/cu_up/cu_up_manager_impl.cpp:57-270]()

### ue_manager Class

The `ue_manager` class ([lib/cu_up/ue_manager.h:60-111]()) manages the collection of UE contexts:
- Maintains a database (`ue_db`) of UE contexts indexed by `ue_index_t`
- Allocates UE-specific executors for data path isolation
- Provides UE lifecycle operations (add, remove, find)

**Key Members:**
- `ue_db`: Unordered map from `ue_index_t` to `unique_ptr<ue_context>`
- `ue_task_schedulers`: Per-UE task schedulers for asynchronous operations
- `exec_pool`: Reference to CU-UP executor mapper

**Key Methods:**
- `add_ue()`: Creates UE context with dedicated executors ([lib/cu_up/ue_manager.cpp:82-128]())
- `remove_ue()`: Asynchronously stops and deletes UE context ([lib/cu_up/ue_manager.cpp:130-148]())
- `find_ue()`: Looks up UE context by index ([lib/cu_up/ue_manager.cpp:76-80]())
- `stop()`: Stops GTP-U demux and removes all UEs ([lib/cu_up/ue_manager.cpp:51-58]())

**Sources:** [lib/cu_up/ue_manager.h:60-111](), [lib/cu_up/ue_manager.cpp:29-191]()

### ue_context Class

The `ue_context` class ([lib/cu_up/ue_context.h:69-224]()) represents a single UE and:
- Owns UE-specific executors (`ue_exec_mapper`) for DL, UL, control, and crypto paths
- Manages PDU sessions via `pdu_session_manager_impl`
- Handles security configuration updates
- Provides UE inactivity timer management

**Key Members:**
- `ue_exec_mapper`: Maps execution paths to executors
- `pdu_session_manager`: Manages all PDU sessions for this UE
- `task_sched`: UE-specific task scheduler
- `ue_inactivity_timer`: Timer for UE-level activity monitoring

**Key Methods:**
- `stop()`: Switches between executors to gracefully stop all PDU sessions ([lib/cu_up/ue_context.h:125-153]())
- `set_security_config()`: Updates security configuration for all DRBs ([lib/cu_up/ue_context.h:156-160]())
- PDU session control interface methods delegated to `pdu_session_manager`

**Sources:** [lib/cu_up/ue_context.h:69-224]()

### pdu_session_manager_impl Class

The `pdu_session_manager_impl` class ([lib/cu_up/pdu_session_manager_impl.h:62-133]()) manages PDU sessions within a UE:
- Creates and maintains `pdu_session` objects
- Coordinates setup/modification/removal of DRBs and QoS flows
- Handles TEID allocation and tunnel creation

**Key Members:**
- `pdu_sessions`: Map from `pdu_session_id_t` to `unique_ptr<pdu_session>`
- `qos_cfg`: QoS configuration per 5QI
- `n3_teid_allocator`, `f1u_teid_allocator`: TEID allocators
- `gtpu_rx_demux`: GTP-U demux for registering tunnels
- `ue_dl_exec`, `ue_ul_exec`, `ue_ctrl_exec`, `crypto_exec`: UE-specific executors

**Key Methods:**
- `setup_pdu_session()`: Creates PDU session with SDAP, GTP-U tunnel, and DRBs ([lib/cu_up/pdu_session_manager_impl.cpp:72-187]())
- `modify_pdu_session()`: Adds/modifies/removes DRBs in existing session ([lib/cu_up/pdu_session_manager_impl.cpp:394-602]())
- `remove_pdu_session()`: Disconnects and removes PDU session ([lib/cu_up/pdu_session_manager_impl.cpp:604-615]())
- `handle_drb_to_setup_item()`: Creates PDCP, F1-U bearer, and connects QoS flows ([lib/cu_up/pdu_session_manager_impl.cpp:189-392]())

**Sources:** [lib/cu_up/pdu_session_manager_impl.h:62-133](), [lib/cu_up/pdu_session_manager_impl.cpp:37-808]()

---

## Executor Isolation Model

The CU-UP employs strict executor isolation to separate different processing paths and prevent blocking:

```mermaid
graph TB
    subgraph "CU-UP Executors"
        CTRL_EXEC["ctrl_executor<br/>Main control path"]
        IO_UL_EXEC["io_ul_executor<br/>Network I/O UL"]
        N3_RX_EXEC["n3_rx_executor<br/>N3 Rx processing"]
        F1U_RX_EXEC["f1u_rx_executor<br/>F1-U Rx processing"]
        E1_RX_EXEC["e1_rx_executor<br/>E1 Rx processing"]
    end
    
    subgraph "Per-UE Executors"
        UE_CTRL["ue_ctrl_executor<br/>UE control tasks"]
        UE_DL["dl_pdu_executor<br/>DL data path"]
        UE_UL["ul_pdu_executor<br/>UL data path"]
        UE_CRYPTO["crypto_executor<br/>Security operations"]
    end
    
    subgraph "Usage Examples"
        E1AP_MSG["E1AP Message<br/>Processing"]
        PDCP_DL["PDCP DL<br/>Encryption"]
        PDCP_UL["PDCP UL<br/>Decryption"]
        GTPU_RX["GTP-U Rx<br/>Tunneling"]
    end
    
    CTRL_EXEC --> E1AP_MSG
    UE_CTRL --> E1AP_MSG
    UE_DL --> PDCP_DL
    UE_CRYPTO --> PDCP_DL
    UE_UL --> PDCP_UL
    UE_CRYPTO --> PDCP_UL
    N3_RX_EXEC --> GTPU_RX
```

**Executor Mappings:**

| Executor Type | Purpose | Used By |
|--------------|---------|---------|
| `ctrl_executor` | Main CU-UP control logic | Bearer context procedures, E1AP setup |
| `ue_ctrl_executor` | UE-specific control tasks | PDU session setup, timer management |
| `dl_pdu_executor` | Downlink data processing | PDCP DL, SDAP DL, GTP-U transmission |
| `ul_pdu_executor` | Uplink data processing | F1-U reception, PDCP UL, GTP-U reception |
| `crypto_executor` | Security operations | PDCP encryption/decryption, integrity protection |
| `n3_rx_executor` | N3 interface reception | GTP-U demux for N3 |
| `f1u_rx_executor` | F1-U interface reception | F1-U bearer handling |

**Sources:** [lib/cu_up/ue_context.h:72-108](), [include/srsran/cu_up/cu_up_executor_mapper.h](), [tests/unittests/cu_up/cu_up_test_helpers.h:48-87]()

---

## Data Flow and Interfaces

### Protocol Entity Connections

The CU-UP connects protocol entities using adapter classes that implement interface conversion:

```mermaid
graph LR
    subgraph "Downlink Flow (UPF to DU)"
        UPF_N3["UPF"]
        GTPU_NGU_RX["gtpu_tunnel_ngu<br/>RX interface"]
        SDAP_RX["sdap_entity<br/>RX handler"]
        PDCP_TX["pdcp_entity<br/>TX interface"]
        F1U_TX["f1u_bearer<br/>TX handler"]
        DU_F1U["DU"]
        
        UPF_N3 -->|"GTP-U PDU"| GTPU_NGU_RX
        GTPU_NGU_RX -->|"gtpu_to_sdap_adapter"| SDAP_RX
        SDAP_RX -->|"sdap_to_pdcp_adapter"| PDCP_TX
        PDCP_TX -->|"pdcp_to_f1u_adapter"| F1U_TX
        F1U_TX -->|"F1-U PDU"| DU_F1U
    end
    
    subgraph "Uplink Flow (DU to UPF)"
        DU_F1U_UL["DU"]
        F1U_RX["f1u_bearer<br/>RX interface"]
        PDCP_RX["pdcp_entity<br/>RX interface"]
        SDAP_TX["sdap_entity<br/>TX handler"]
        GTPU_NGU_TX["gtpu_tunnel_ngu<br/>TX interface"]
        UPF_N3_UL["UPF"]
        
        DU_F1U_UL -->|"F1-U PDU"| F1U_RX
        F1U_RX -->|"f1u_to_pdcp_adapter"| PDCP_RX
        PDCP_RX -->|"pdcp_to_sdap_adapter"| SDAP_TX
        SDAP_TX -->|"sdap_to_gtpu_adapter"| GTPU_NGU_TX
        GTPU_NGU_TX -->|"GTP-U PDU"| UPF_N3_UL
    end
```

**Adapter Classes:**

| Adapter | Source Interface | Target Interface | File |
|---------|-----------------|------------------|------|
| `gtpu_to_sdap_adapter` | `gtpu_tunnel_ngu` RX | `sdap_rx_pdu_handler` | [lib/cu_up/adapters/gtpu_adapters.h]() |
| `sdap_to_gtpu_adapter` | `sdap_entity` TX | `gtpu_tunnel_ngu` TX | [lib/cu_up/adapters/sdap_adapters.h]() |
| `sdap_to_pdcp_adapter` | `sdap_entity` | `pdcp_tx_upper_data_interface` | [lib/cu_up/adapters/sdap_adapters.h]() |
| `pdcp_to_sdap_adapter` | `pdcp_rx_upper_data_notifier` | `sdap_rx_pdu_handler` | [lib/cu_up/adapters/pdcp_adapters.h:36-52]() |
| `pdcp_to_f1u_adapter` | `pdcp_tx_lower_notifier` | `f1u_tx_sdu_handler` | [lib/cu_up/adapters/pdcp_adapters.h:92-121]() |
| `f1u_to_pdcp_adapter` | `f1u_bearer` RX | `pdcp_rx/tx_lower_interface` | [lib/cu_up/adapters/f1u_adapters.h]() |

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:119-155](), [lib/cu_up/adapters/pdcp_adapters.h](), [lib/cu_up/adapters/sdap_adapters.h](), [lib/cu_up/adapters/gtpu_adapters.h](), [lib/cu_up/adapters/f1u_adapters.h]()

### N3 Interface Architecture

The N3 interface to the UPF uses GTP-U tunneling with demultiplexing:

```mermaid
graph TB
    subgraph "Network Layer"
        UDP_GW["UDP Network Gateway<br/>gtpu_gateway"]
    end
    
    subgraph "GTP-U Processing"
        DEMUX["gtpu_demux<br/>TEID-based dispatch"]
        ECHO["gtpu_echo<br/>Path management TEID"]
        DISPATCH_Q["gtpu_demux_dispatch_queue<br/>Batched dispatch"]
    end
    
    subgraph "Per-PDU-Session Tunnels"
        TUNNEL1["gtpu_tunnel_ngu<br/>PDU Session 1"]
        TUNNEL2["gtpu_tunnel_ngu<br/>PDU Session 2"]
        TUNNEL_N["gtpu_tunnel_ngu<br/>PDU Session N"]
    end
    
    UDP_GW -->|"Rx PDUs"| DEMUX
    DEMUX -->|"Control TEID"| ECHO
    DEMUX -->|"Data TEID 1"| DISPATCH_Q
    DISPATCH_Q --> TUNNEL1
    DEMUX -.->|"Data TEID 2"| TUNNEL2
    DEMUX -.->|"Data TEID N"| TUNNEL_N
    
    ECHO -->|"Echo Response"| UDP_GW
    TUNNEL1 -->|"Tx PDUs"| UDP_GW
```

**N3 Setup Process:**
1. CU-UP creates UDP gateway with bind address and port ([lib/cu_up/cu_up_impl.cpp:114-120]())
2. GTP-U demux is created to dispatch based on TEID ([lib/cu_up/cu_up_impl.cpp:88-94]())
3. GTP-U echo is registered for path management TEID ([lib/cu_up/cu_up_impl.cpp:100-107]())
4. For each PDU session, a new `gtpu_tunnel_ngu` is created ([lib/cu_up/pdu_session_manager_impl.cpp:124-139]())
5. Tunnel is registered with demux using allocated local TEID ([lib/cu_up/pdu_session_manager_impl.cpp:147-154]())

**Sources:** [lib/cu_up/cu_up_impl.cpp:88-125](), [lib/cu_up/pdu_session_manager_impl.cpp:91-154]()

### E1 Interface Architecture

The E1 interface handles bearer context signaling with CU-CP:

```mermaid
graph TB
    subgraph "CU-CP Side"
        CU_CP["CU-CP<br/>E1AP Entity"]
    end
    
    subgraph "E1 Connection"
        E1_CONN["e1_connection_client<br/>Connection Handler"]
        E1_NOTIF["e1ap_message_notifier<br/>Tx/Rx"]
    end
    
    subgraph "CU-UP E1AP"
        E1AP_IMPL["e1ap_cu_up_impl<br/>Message handler"]
        UE_CTXT_LIST["e1ap_cu_up_ue_context_list<br/>E1AP UE contexts"]
        EVENT_MGR["e1ap_event_manager<br/>Transaction manager"]
    end
    
    subgraph "Procedures"
        SETUP_PROC["e1ap_cu_up_setup_procedure<br/>E1 Setup"]
        BC_SETUP["bearer_context_setup<br/>Context creation"]
        BC_MOD["bearer_context_modification_procedure<br/>Context modification"]
        BC_REL["bearer_context_release_procedure<br/>Context release"]
    end
    
    CU_CP <--> E1_CONN
    E1_CONN <--> E1_NOTIF
    E1_NOTIF <--> E1AP_IMPL
    E1AP_IMPL --> UE_CTXT_LIST
    E1AP_IMPL --> EVENT_MGR
    E1AP_IMPL --> SETUP_PROC
    E1AP_IMPL --> BC_SETUP
    E1AP_IMPL --> BC_MOD
    E1AP_IMPL --> BC_REL
```

**E1AP Message Flow:**
1. CU-UP connects to CU-CP via `e1_connection_client` ([lib/cu_up/cu_up_impl.cpp:185-205]())
2. E1 Setup procedure is launched to establish connection ([lib/cu_up/cu_up_impl.cpp:186-191]())
3. Bearer Context Setup creates UE context and PDU sessions ([lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:216-301]())
4. Each E1AP UE has separate context with UE-E1AP-IDs ([lib/e1ap/cu_up/ue_context/e1ap_cu_up_ue_context.h]())
5. Procedures are scheduled on UE-specific executors ([lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:321-323]())

**Sources:** [lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:58-423](), [lib/e1ap/cu_up/e1ap_cu_up_connection_handler.h](), [lib/e1ap/cu_up/procedures/]()

### F1-U Interface Architecture

The F1-U interface connects CU-UP to DU for user plane data:

```mermaid
graph TB
    subgraph "DU Side"
        DU_BEARER["DU F1-U Bearer"]
    end
    
    subgraph "F1-U Gateway"
        F1U_GW["f1u_cu_up_gateway<br/>Bearer factory"]
        GW_BEARER["f1u_cu_up_gateway_bearer<br/>Tunnel endpoint"]
    end
    
    subgraph "CU-UP F1-U"
        F1U_BEARER["f1u_bearer<br/>NR-U protocol"]
        PDCP_ENT["pdcp_entity<br/>PDCP layer"]
    end
    
    DU_BEARER <-->|"UL/DL TEIDs"| GW_BEARER
    GW_BEARER <-->|"RX notifier"| F1U_BEARER
    F1U_BEARER <-->|"Adapters"| PDCP_ENT
```

**F1-U Setup Process:**
1. TEID is allocated from F1-U pool ([lib/cu_up/pdu_session_manager_impl.cpp:333-338]())
2. F1-U gateway creates bearer with UL TEID ([lib/cu_up/pdu_session_manager_impl.cpp:340-347]())
3. F1-U bearer entity is created with configuration ([lib/cu_up/pdu_session_manager_impl.cpp:358-368]())
4. Gateway bearer is connected to NR-U bearer ([lib/cu_up/pdu_session_manager_impl.cpp:375]())
5. F1-U is connected to PDCP via adapters ([lib/cu_up/pdu_session_manager_impl.cpp:378-380]())

**Sources:** [lib/cu_up/pdu_session_manager_impl.cpp:330-386](), [include/srsran/f1u/cu_up/f1u_gateway.h]()

---

## Lifecycle Management

### Initialization Sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant CU_UP as cu_up
    participant E1AP as e1ap_interface
    participant CU_UP_MGR as cu_up_manager_impl
    participant UE_MGR as ue_manager
    participant DEMUX as gtpu_demux
    
    App->>CU_UP: Constructor(config, dependencies)
    activate CU_UP
    CU_UP->>DEMUX: create_gtpu_demux()
    CU_UP->>E1AP: create_e1ap()
    CU_UP->>CU_UP_MGR: new cu_up_manager_impl()
    activate CU_UP_MGR
    CU_UP_MGR->>UE_MGR: new ue_manager()
    deactivate CU_UP_MGR
    deactivate CU_UP
    
    App->>CU_UP: start()
    activate CU_UP
    CU_UP->>E1AP: handle_cu_up_e1_setup_request()
    E1AP-->>CU_UP: Setup Response
    Note over CU_UP: CU-UP running and connected
    deactivate CU_UP
```

**Initialization Steps:**
1. **Constructor** ([lib/cu_up/cu_up_impl.cpp:77-164]()):
   - Create GTP-U demux for N3 interface
   - Create GTP-U echo handler and register control TEID
   - Connect network gateways (NG-U sessions)
   - Create TEID allocators (N3 and F1-U)
   - Create E1AP interface
   - Create CU-UP manager with UE manager

2. **Start** ([lib/cu_up/cu_up_impl.cpp:171-213]()):
   - Execute E1 Setup procedure asynchronously
   - Wait for E1 Setup completion
   - Enable test mode if configured
   - Start statistics reporting timer

**Sources:** [lib/cu_up/cu_up_impl.cpp:77-213]()

### UE and PDU Session Creation

```mermaid
sequenceDiagram
    participant CU_CP as CU-CP
    participant E1AP as e1ap_cu_up_impl
    participant CU_UP_MGR as cu_up_manager_impl
    participant UE_MGR as ue_manager
    participant UE_CTX as ue_context
    participant PDU_MGR as pdu_session_manager_impl
    
    CU_CP->>E1AP: BearerContextSetupRequest
    activate E1AP
    E1AP->>CU_UP_MGR: handle_bearer_context_setup_request()
    activate CU_UP_MGR
    CU_UP_MGR->>UE_MGR: add_ue(ue_cfg)
    activate UE_MGR
    UE_MGR->>UE_CTX: new ue_context(executors)
    activate UE_CTX
    UE_CTX->>PDU_MGR: new pdu_session_manager_impl()
    deactivate UE_CTX
    UE_MGR-->>CU_UP_MGR: ue_context*
    deactivate UE_MGR
    
    CU_UP_MGR->>UE_CTX: setup_pdu_session(session)
    activate UE_CTX
    UE_CTX->>PDU_MGR: setup_pdu_session(session)
    activate PDU_MGR
    
    PDU_MGR->>PDU_MGR: Allocate N3 TEID
    PDU_MGR->>PDU_MGR: Create pdu_session
    PDU_MGR->>PDU_MGR: Create SDAP entity
    PDU_MGR->>PDU_MGR: Create GTP-U tunnel
    PDU_MGR->>PDU_MGR: Register tunnel with demux
    
    loop For each DRB
        PDU_MGR->>PDU_MGR: handle_drb_to_setup_item()
        PDU_MGR->>PDU_MGR: Create PDCP entity
        PDU_MGR->>PDU_MGR: Configure security
        PDU_MGR->>PDU_MGR: Create F1-U bearer
        PDU_MGR->>PDU_MGR: Connect adapters
    end
    
    PDU_MGR-->>UE_CTX: pdu_session_setup_result
    deactivate PDU_MGR
    UE_CTX-->>CU_UP_MGR: setup_result
    deactivate UE_CTX
    CU_UP_MGR-->>E1AP: bearer_context_setup_response
    deactivate CU_UP_MGR
    E1AP->>CU_CP: BearerContextSetupResponse
    deactivate E1AP
```

**Setup Steps:**
1. **UE Context Creation** ([lib/cu_up/ue_manager.cpp:82-128]()):
   - Allocate new UE index
   - Create UE-specific executors (DL, UL, ctrl, crypto)
   - Create UE context with executor mapper
   - Add to UE database

2. **PDU Session Setup** ([lib/cu_up/pdu_session_manager_impl.cpp:72-187]()):
   - Allocate local N3 TEID
   - Create `pdu_session` object
   - Create SDAP entity for QoS flow mapping
   - Create GTP-U tunnel with peer address/TEID
   - Register tunnel with GTP-U demux
   - Setup DRBs with PDCP and F1-U bearers

3. **DRB Setup** ([lib/cu_up/pdu_session_manager_impl.cpp:189-392]()):
   - Create QoS flow contexts
   - Map QoS flows to DRB via SDAP
   - Create PDCP entity with security configuration
   - Allocate F1-U TEID
   - Create F1-U bearer and gateway bearer
   - Connect all entities via adapters

**Sources:** [lib/cu_up/ue_manager.cpp:82-128](), [lib/cu_up/pdu_session_manager_impl.cpp:72-392](), [lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:216-301]()

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant CU_UP as cu_up
    participant CU_UP_MGR as cu_up_manager_impl
    participant UE_MGR as ue_manager
    participant UE_CTX as ue_context
    participant PDU_MGR as pdu_session_manager_impl
    participant DEMUX as gtpu_demux
    
    App->>CU_UP: stop()
    activate CU_UP
    CU_UP->>CU_UP: Stop statistics timer
    CU_UP->>CU_UP: Disconnect adapters
    CU_UP->>CU_UP_MGR: stop()
    activate CU_UP_MGR
    CU_UP_MGR->>UE_MGR: stop()
    activate UE_MGR
    UE_MGR->>DEMUX: stop()
    Note over DEMUX: Stop accepting new PDUs
    
    loop For each UE
        UE_MGR->>UE_CTX: stop(ctrl_executor, timers)
        activate UE_CTX
        
        UE_CTX->>UE_CTX: Switch to UE ctrl executor
        UE_CTX->>PDU_MGR: disconnect_all_pdu_sessions()
        UE_CTX->>UE_CTX: Stop UE inactivity timer
        
        UE_CTX->>UE_CTX: Switch to UE UL executor
        UE_CTX->>PDU_MGR: await_crypto_rx_all_pdu_sessions()
        Note over PDU_MGR: Wait for RX crypto tasks
        
        UE_CTX->>UE_CTX: Switch to UE DL executor
        UE_CTX->>PDU_MGR: await_crypto_tx_all_pdu_sessions()
        Note over PDU_MGR: Wait for TX crypto tasks
        
        UE_CTX->>UE_CTX: Switch back to ctrl executor
        deactivate UE_CTX
    end
    
    deactivate UE_MGR
    deactivate CU_UP_MGR
    CU_UP->>CU_UP: Clear NG-U sessions
    CU_UP->>CU_UP: Stop main control loop
    deactivate CU_UP
```

**Shutdown Steps:**
1. **Stop Command** ([lib/cu_up/cu_up_impl.cpp:215-267]()):
   - Set stop command flag
   - Launch E1 Release procedure
   - Execute `handle_stop_command()` coroutine
   - Wait for main loop completion

2. **Stop CU-UP Manager** ([lib/cu_up/cu_up_impl.cpp:269-288]()):
   - Stop statistics reporting
   - Disconnect GTP-U gateway adapter
   - Disconnect E1AP adapter
   - Call `cu_up_mng->stop()`

3. **Stop UE Manager** ([lib/cu_up/ue_manager.cpp:51-58]()):
   - Stop GTP-U demux (prevents new RX PDUs)
   - Remove all UEs via `remove_all_ues()`

4. **Stop UE Context** ([lib/cu_up/ue_context.h:125-153]()):
   - Switch to UE control executor
   - Disconnect all PDU sessions
   - Stop UE timers
   - Switch to UE UL executor
   - Await all RX crypto tasks completion
   - Switch to UE DL executor
   - Await all TX crypto tasks completion
   - Switch back to control executor

5. **Disconnect PDU Sessions** ([lib/cu_up/pdu_session_manager_impl.cpp:617-643]()):
   - Stop UE AMBR limiter
   - For each PDU session:
     - Disconnect UL tunnels
     - Release F1-U TEIDs
     - Stop DRB entities

**Sources:** [lib/cu_up/cu_up_impl.cpp:215-288](), [lib/cu_up/ue_manager.cpp:51-73](), [lib/cu_up/ue_context.h:125-153](), [lib/cu_up/pdu_session_manager_impl.cpp:604-643]()

---

# Page: PDU Session and Bearer Management

# PDU Session and Bearer Management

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



## Purpose and Scope

This page documents the PDU session and bearer management subsystem within the CU-UP. This subsystem is responsible for:

- Creating, modifying, and releasing PDU sessions in response to E1AP messages from the CU-CP
- Managing Data Radio Bearers (DRBs) within PDU sessions
- Mapping QoS flows to DRBs via SDAP
- Allocating GTP-U tunnel endpoints (TEIDs) for N3 (towards UPF) and F1-U (towards DU) interfaces
- Integrating protocol layers (SDAP, PDCP, GTP-U, F1-U) through adapter objects

For information about the overall CU-UP architecture and initialization, see [CU-UP Architecture](#4.1). For details about PDCP layer implementation, see [PDCP Layer](#4.3). For RLC layer details, see [RLC Layer](#4.4).

## Architecture Overview

The PDU session management system is organized hierarchically, with each UE context containing a PDU session manager, which in turn manages multiple PDU sessions, each containing multiple DRBs and QoS flows.

```mermaid
graph TB
    subgraph "cu_up_manager_impl"
        CU_MGR["cu_up_manager_impl<br/>[lib/cu_up/cu_up_manager_impl.cpp]"]
    end
    
    subgraph "ue_manager"
        UE_MGR["ue_manager<br/>[lib/cu_up/ue_manager.cpp]"]
        UE_DB["ue_db<br/>std::unordered_map<ue_index_t, ue_context>"]
    end
    
    subgraph "ue_context"
        UE_CTX["ue_context<br/>[lib/cu_up/ue_context.h]"]
        PDU_SESS_MGR["pdu_session_manager_impl<br/>[lib/cu_up/pdu_session_manager_impl.cpp]"]
    end
    
    subgraph "pdu_session_manager_impl"
        PDU_SESS_MAP["pdu_sessions<br/>std::map<pdu_session_id_t, pdu_session>"]
    end
    
    subgraph "pdu_session"
        PDU_SESS["pdu_session<br/>[lib/cu_up/pdu_session.h]"]
        SDAP["sdap_entity"]
        GTPU_NGU["gtpu_tunnel_ngu"]
        DRB_MAP["drbs<br/>std::map<drb_id_t, drb_context>"]
    end
    
    subgraph "drb_context"
        DRB["drb_context<br/>[lib/cu_up/drb_context.h]"]
        PDCP["pdcp_entity"]
        F1U["f1u_bearer"]
        QOS_MAP["qos_flows<br/>std::map<qos_flow_id_t, qos_flow_context>"]
    end
    
    E1AP["E1AP Messages<br/>from CU-CP"] --> CU_MGR
    CU_MGR --> UE_MGR
    UE_MGR --> UE_DB
    UE_DB --> UE_CTX
    UE_CTX --> PDU_SESS_MGR
    PDU_SESS_MGR --> PDU_SESS_MAP
    PDU_SESS_MAP --> PDU_SESS
    PDU_SESS --> SDAP
    PDU_SESS --> GTPU_NGU
    PDU_SESS --> DRB_MAP
    DRB_MAP --> DRB
    DRB --> PDCP
    DRB --> F1U
    DRB --> QOS_MAP
```

**Sources**: [lib/cu_up/cu_up_manager_impl.cpp](), [lib/cu_up/ue_manager.cpp](), [lib/cu_up/ue_context.h](), [lib/cu_up/pdu_session_manager_impl.cpp](), [lib/cu_up/pdu_session.h](), [lib/cu_up/drb_context.h]()

### Key Classes and Data Structures

| Class | File | Purpose |
|-------|------|---------|
| `pdu_session_manager_impl` | [lib/cu_up/pdu_session_manager_impl.cpp]() | Manages all PDU sessions for a single UE |
| `pdu_session` | [lib/cu_up/pdu_session.h]() | Context for a single PDU session with SDAP and N3 GTP-U tunnel |
| `drb_context` | [lib/cu_up/drb_context.h]() | Context for a single DRB with PDCP and F1-U bearer |
| `qos_flow_context` | [lib/cu_up/qos_flow_context.h]() | Context for a single QoS flow with SDAP mapping |

**Sources**: [lib/cu_up/pdu_session_manager_impl.h:62-133](), [lib/cu_up/pdu_session.h:39-103](), [lib/cu_up/drb_context.h:38-74]()

## PDU Session Lifecycle

### PDU Session Setup

PDU session setup is initiated when the CU-CP sends an E1AP Bearer Context Setup Request message. The procedure creates the N3 GTP-U tunnel, SDAP entity, and all requested DRBs.

```mermaid
sequenceDiagram
    participant CUCP as "CU-CP<br/>(E1AP)"
    participant E1AP as "e1ap_cu_up_impl<br/>[lib/e1ap/cu_up]"
    participant CUMGR as "cu_up_manager_impl"
    participant UEMGR as "ue_manager"
    participant UECTX as "ue_context"
    participant PDUSESSMGR as "pdu_session_manager_impl"
    participant TEIDPOOL as "gtpu_teid_pool"
    
    CUCP->>E1AP: BearerContextSetupRequest
    E1AP->>CUMGR: handle_bearer_context_setup_request()
    CUMGR->>UEMGR: add_ue(ue_cfg)
    UEMGR-->>CUMGR: ue_context*
    CUMGR->>UECTX: setup_pdu_session(session)
    UECTX->>PDUSESSMGR: setup_pdu_session(session)
    
    PDUSESSMGR->>TEIDPOOL: request_teid()
    TEIDPOOL-->>PDUSESSMGR: N3 TEID
    
    PDUSESSMGR->>PDUSESSMGR: Create pdu_session
    PDUSESSMGR->>PDUSESSMGR: Create SDAP entity
    PDUSESSMGR->>PDUSESSMGR: Create GTP-U tunnel (N3)
    
    loop For each DRB
        PDUSESSMGR->>PDUSESSMGR: handle_drb_to_setup_item()
        PDUSESSMGR->>TEIDPOOL: request_teid()
        TEIDPOOL-->>PDUSESSMGR: F1-U TEID
        PDUSESSMGR->>PDUSESSMGR: Create PDCP entity
        PDUSESSMGR->>PDUSESSMGR: Create F1-U bearer
        PDUSESSMGR->>PDUSESSMGR: Map QoS flows to DRB
    end
    
    PDUSESSMGR-->>UECTX: pdu_session_setup_result
    UECTX-->>CUMGR: pdu_session_setup_result
    CUMGR->>E1AP: BearerContextSetupResponse
    E1AP->>CUCP: BearerContextSetupResponse
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:72-187](), [lib/cu_up/cu_up_manager_impl.cpp:92-132](), [lib/e1ap/cu_up/e1ap_cu_up_impl.cpp:216-301]()

#### PDU Session Setup Implementation Details

The `setup_pdu_session()` method in [lib/cu_up/pdu_session_manager_impl.cpp:72-187]() performs the following steps:

1. **Allocate N3 TEID** [lines 91-96](): Request a TEID from `n3_teid_allocator` for the uplink GTP-U tunnel from UPF
2. **Create PDU Session Object** [lines 98-99](): Instantiate `pdu_session` with session parameters
3. **Create SDAP Entity** [lines 119-121](): Create SDAP for QoS flow to DRB mapping
4. **Create N3 GTP-U Tunnel** [lines 123-139](): Create `gtpu_tunnel_ngu` with peer UPF address/TEID and local TEID
5. **Register Tunnel at Demux** [lines 147-154](): Register the local TEID at `gtpu_rx_demux` for receiving downlink packets
6. **Connect Adapters** [lines 142-144](): Wire SDAP-to-GTP-U and GTP-U-to-SDAP adapters
7. **Setup DRBs** [lines 157-160](): Call `handle_drb_to_setup_item()` for each requested DRB
8. **Handle Security Indication** [lines 170-181](): Report whether integrity/confidentiality protection was performed

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:72-187]()

### PDU Session Modification

PDU session modification handles adding, modifying, or removing DRBs within an existing PDU session.

```mermaid
sequenceDiagram
    participant CUCP as "CU-CP<br/>(E1AP)"
    participant E1AP as "e1ap_cu_up_impl"
    participant CUMGR as "cu_up_manager_impl"
    participant UECTX as "ue_context"
    participant PDUSESSMGR as "pdu_session_manager_impl"
    
    CUCP->>E1AP: BearerContextModificationRequest
    E1AP->>CUMGR: handle_bearer_context_modification_request()
    CUMGR->>UECTX: modify_pdu_session(session, new_ul_tnl_info_required)
    UECTX->>PDUSESSMGR: modify_pdu_session()
    
    alt DRB To Setup List
        loop For each DRB to setup
            PDUSESSMGR->>PDUSESSMGR: handle_drb_to_setup_item()
        end
    end
    
    alt DRB To Modify List
        loop For each DRB to modify
            PDUSESSMGR->>PDUSESSMGR: Modify F1-U tunnel parameters
            PDUSESSMGR->>PDUSESSMGR: Apply PDCP status/reestablishment
        end
    end
    
    alt DRB To Remove List
        loop For each DRB to remove
            PDUSESSMGR->>PDUSESSMGR: Unmap QoS flows from SDAP
            PDUSESSMGR->>PDUSESSMGR: Release F1-U TEID
            PDUSESSMGR->>PDUSESSMGR: Delete DRB context
        end
    end
    
    PDUSESSMGR-->>UECTX: pdu_session_modification_result
    UECTX-->>CUMGR: pdu_session_modification_result
    CUMGR->>E1AP: BearerContextModificationResponse
    E1AP->>CUCP: BearerContextModificationResponse
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:394-602](), [lib/cu_up/ue_context.h:176-180]()

#### DRB Modification Details

When modifying a DRB [lib/cu_up/pdu_session_manager_impl.cpp:417-572]():

1. **F1-U Tunnel Replacement** [lines 438-501](): If `new_ul_tnl_info_required`, allocate new F1-U TEID, create new F1-U bearer, release old TEID
2. **Attach DL Tunnel** [lines 504-520](): Attach downlink F1-U tunnel parameters received from DU
3. **PDCP Status Extraction** [lines 523-531](): If requested, extract PDCP TX/RX counts for handover
4. **PDCP Status Application** [lines 534-546](): If provided, set PDCP TX/RX counts from source gNB
5. **PDCP Reestablishment** [lines 549-559](): If requested, reestablish PDCP entities with new security keys

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:417-572]()

### PDU Session Release

PDU session release disconnects all tunnels and releases resources.

```mermaid
graph LR
    A["remove_pdu_session()<br/>[pdu_session_manager_impl.cpp:604]"] --> B["disconnect_pdu_session()<br/>[line 617]"]
    B --> C["pdu_session::stop()<br/>[pdu_session.h:55]"]
    C --> D["Remove TEID from demux<br/>[line 58]"]
    C --> E["Release N3 TEID<br/>[line 59]"]
    C --> F["Stop GTP-U tunnel<br/>[line 64]"]
    C --> G["Stop all DRBs<br/>[lines 67-69]"]
    G --> H["drb_context::stop()<br/>[drb_context.h:41]"]
    H --> I["Stop PDCP<br/>[line 43]"]
    H --> J["Stop F1-U bearer<br/>[line 44]"]
    H --> K["Stop F1-U gateway bearer<br/>[line 45]"]
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:604-634](), [lib/cu_up/pdu_session.h:55-72](), [lib/cu_up/drb_context.h:41-46]()

## Data Radio Bearer Management

### DRB Setup Process

DRB setup is performed by `handle_drb_to_setup_item()` [lib/cu_up/pdu_session_manager_impl.cpp:189-392]() and involves creating PDCP and F1-U entities for a new DRB.

```mermaid
graph TB
    START["handle_drb_to_setup_item()"] --> CHK_QFI["Check 5QI exists<br/>[lines 202-209]"]
    CHK_QFI --> CREATE_DRB["Create drb_context<br/>[lines 212-213]"]
    CREATE_DRB --> SETUP_QOS["Setup QoS flows<br/>[lines 217-247]"]
    
    SETUP_QOS --> CHK_FLOWS{"Any flows<br/>created?"}
    CHK_FLOWS -->|No| FAIL1["Return failure<br/>[lines 250-257]"]
    CHK_FLOWS -->|Yes| CHK_5QI{"5QI<br/>configured?"}
    CHK_5QI -->|No| FAIL2["Return failure<br/>[lines 260-267]"]
    
    CHK_5QI -->|Yes| CREATE_PDCP["Create PDCP entity<br/>[lines 269-287]"]
    CREATE_PDCP --> CONFIG_SEC["Configure PDCP security<br/>TX/RX [lines 289-305]"]
    CONFIG_SEC --> APPLY_STATUS["Apply PDCP SN status<br/>(if provided) [lines 313-324]"]
    APPLY_STATUS --> CONNECT_E1AP["Connect PDCP to CU-UP manager<br/>[lines 326-328]"]
    
    CONNECT_E1AP --> ALLOC_F1U["Allocate F1-U TEID<br/>[lines 333-338]"]
    ALLOC_F1U --> CREATE_F1U_GW["Create F1-U GW bearer<br/>[lines 340-347]"]
    CREATE_F1U_GW --> CREATE_F1U["Create F1-U bearer<br/>[lines 358-368]"]
    CREATE_F1U --> CONNECT_F1U["Connect F1-U adapters<br/>[lines 375-380]"]
    CONNECT_F1U --> CONNECT_QOS["Connect QoS flows to DRB<br/>[lines 383-386]"]
    CONNECT_QOS --> SUCCESS["Return success<br/>[line 389]"]
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:189-392]()

### DRB Components

Each DRB consists of the following protocol layer entities and adapters:

| Component | Type | Purpose |
|-----------|------|---------|
| `pdcp_entity` | Protocol layer | Provides security (ciphering/integrity), reordering, duplicate detection |
| `f1u_bearer` | Protocol layer | Handles NR-U protocol (data delivery status, discard notifications) |
| `f1u_cu_up_gateway_bearer` | Gateway interface | Manages F1-U UDP socket and TEID binding |
| `pdcp_to_f1u_adapter` | Adapter | Forwards PDCP PDUs to F1-U bearer |
| `f1u_to_pdcp_adapter` | Adapter | Forwards F1-U SDUs to PDCP |
| `pdcp_to_sdap_adapter` | Adapter | Forwards PDCP SDUs to SDAP (uplink) |
| `pdcp_rx_to_cu_up_mngr_adapter` | Adapter | Notifies CU-UP manager of PDCP RX control events |
| `pdcp_tx_to_cu_up_mngr_adapter` | Adapter | Notifies CU-UP manager of PDCP TX control events |

**Sources**: [lib/cu_up/drb_context.h:38-74]()

### DRB Removal Process

DRB removal [lib/cu_up/pdu_session_manager_impl.cpp:575-598]():

1. **Unmap QoS Flows** [line 577](): Remove SDAP mapping for all QoS flows using this DRB
2. **Find DRB** [lines 580-589](): Locate the DRB in the PDU session's DRB map
3. **Release F1-U TEID** [lines 592-594](): Return the uplink F1-U TEID to the allocator
4. **Erase DRB** [line 595](): Delete the DRB context (triggers `drb_context::stop()`)

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:575-598]()

## QoS Flow Management

### QoS Flow to DRB Mapping

QoS flows are mapped to DRBs through the SDAP layer. Multiple QoS flows can be mapped to a single DRB based on their 5QI (5G QoS Identifier).

```mermaid
graph LR
    subgraph "PDU Session"
        SDAP["SDAP Entity"]
        
        subgraph "DRB 1 (5QI=9)"
            QFI1["QoS Flow 1<br/>5QI=9"]
            QFI2["QoS Flow 2<br/>5QI=9"]
        end
        
        subgraph "DRB 2 (5QI=7)"
            QFI3["QoS Flow 3<br/>5QI=7"]
        end
        
        SDAP --> QFI1
        SDAP --> QFI2
        SDAP --> QFI3
    end
    
    QFI1 --> PDCP1["PDCP Entity<br/>DRB 1"]
    QFI2 --> PDCP1
    QFI3 --> PDCP2["PDCP Entity<br/>DRB 2"]
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:224-243]()

### QoS Flow Setup

QoS flow setup [lib/cu_up/pdu_session_manager_impl.cpp:217-247]():

1. **Check Mapping** [line 224](): Verify QoS flow is not already mapped and has matching 5QI
2. **Create Context** [lines 227-229](): Create `qos_flow_context` in DRB's QoS flow map
3. **Add SDAP Mapping** [lines 231-233](): Register QFI-to-DRB mapping in SDAP with SDAP configuration
4. **Return Result** [line 234](): Mark flow setup as successful

If a QoS flow is already mapped or has a mismatched 5QI, the setup fails with cause `multiple_qos_flow_id_instances` or `not_supported_5qi_value` [lines 239-242]().

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:217-247]()

## Protocol Layer Integration

### Adapter Pattern Architecture

The system uses adapter objects to decouple protocol layers. Each adapter implements a specific notifier interface and forwards calls to the connected layer.

```mermaid
graph TB
    subgraph "Downlink Data Path"
        GTPU_TX["GTP-U Tunnel<br/>(N3)"] -->|"on_new_pdu()"| GTPU_SDAP["gtpu_to_sdap_adapter<br/>[pdu_session.h:80]"]
        GTPU_SDAP -->|"handle_pdu()"| SDAP_ENT["SDAP Entity"]
        SDAP_ENT -->|"on_new_sdu()"| SDAP_PDCP["sdap_to_pdcp_adapter<br/>(in qos_flow_context)"]
        SDAP_PDCP -->|"handle_sdu()"| PDCP_TX["PDCP TX<br/>Entity"]
        PDCP_TX -->|"on_new_pdu()"| PDCP_F1U["pdcp_to_f1u_adapter<br/>[drb_context.h:59]"]
        PDCP_F1U -->|"handle_sdu()"| F1U_ENT["F1-U Bearer"]
        F1U_ENT -->|"on_new_pdu()"| F1U_GW["F1-U GW Bearer"]
        F1U_GW --> DU["DU"]
    end
    
    subgraph "Uplink Data Path"
        DU2["DU"] --> F1U_GW2["F1-U GW Bearer"]
        F1U_GW2 -->|"on_new_pdu()"| F1U_GW_ADAPT["f1u_gateway_rx_to_nru_adapter<br/>[drb_context.h:68]"]
        F1U_GW_ADAPT -->|"handle_pdu()"| F1U_RX["F1-U Bearer<br/>RX"]
        F1U_RX -->|"on_new_pdu()"| F1U_PDCP["f1u_to_pdcp_adapter<br/>[drb_context.h:60]"]
        F1U_PDCP -->|"handle_pdu()"| PDCP_RX["PDCP RX<br/>Entity"]
        PDCP_RX -->|"on_new_sdu()"| PDCP_SDAP["pdcp_to_sdap_adapter<br/>[drb_context.h:58]"]
        PDCP_SDAP -->|"handle_pdu()"| SDAP_RX["SDAP RX"]
        SDAP_RX -->|"on_new_pdu()"| SDAP_GTPU["sdap_to_gtpu_adapter<br/>[pdu_session.h:81]"]
        SDAP_GTPU -->|"handle_sdu()"| GTPU_RX["GTP-U Tunnel<br/>(N3) TX"]
        GTPU_RX --> UPF["UPF"]
    end
```

**Sources**: [lib/cu_up/pdu_session.h:39-103](), [lib/cu_up/drb_context.h:38-74](), [lib/cu_up/adapters/pdcp_adapters.h](), [lib/cu_up/adapters/sdap_adapters.h](), [lib/cu_up/adapters/f1u_adapters.h]()

### Adapter Implementations

Key adapter classes:

| Adapter Class | Source Interface | Target Interface | Purpose |
|---------------|------------------|------------------|---------|
| `gtpu_sdap_adapter` | `gtpu_tunnel_common_rx_upper_layer_interface` | `sdap_rx_pdu_handler` | GTP-U to SDAP (downlink) |
| `sdap_gtpu_adapter` | `sdap_tx_pdu_notifier` | `gtpu_tunnel_tx_lower_layer_interface` | SDAP to GTP-U (uplink) |
| `pdcp_sdap_adapter` | `pdcp_rx_upper_data_notifier` | `sdap_rx_pdu_handler` | PDCP to SDAP (uplink) |
| `sdap_pdcp_adapter` | `sdap_tx_sdu_notifier` | `pdcp_tx_upper_data_interface` | SDAP to PDCP (downlink) |
| `pdcp_f1u_adapter` | `pdcp_tx_lower_notifier` | `f1u_tx_sdu_handler` | PDCP to F1-U (downlink) |
| `f1u_pdcp_adapter` | `f1u_rx_sdu_notifier` | `pdcp_rx_lower_interface` + `pdcp_tx_lower_interface` | F1-U to PDCP (uplink) |
| `f1u_gateway_rx_nru_adapter` | `f1u_cu_up_gateway_bearer_rx_notifier` | `f1u_rx_pdu_handler` | F1-U GW to F1-U bearer |

**Sources**: [lib/cu_up/adapters/gtpu_adapters.h](), [lib/cu_up/adapters/sdap_adapters.h](), [lib/cu_up/adapters/pdcp_adapters.h](), [lib/cu_up/adapters/f1u_adapters.h]()

## TEID Allocation and Tunnel Management

### TEID Allocation Strategy

The CU-UP allocates two types of GTP-U TEIDs (Tunnel Endpoint Identifiers):

1. **N3 TEID** (for NG-U tunnel from UPF): Allocated per PDU session [lib/cu_up/pdu_session_manager_impl.cpp:91-96]()
2. **F1-U TEID** (for F1-U bearer from DU): Allocated per DRB [lib/cu_up/pdu_session_manager_impl.cpp:333-338]()

```mermaid
graph LR
    subgraph "TEID Allocation"
        N3_POOL["n3_teid_allocator<br/>gtpu_teid_pool"]
        F1U_POOL["f1u_teid_allocator<br/>gtpu_teid_pool"]
    end
    
    subgraph "PDU Session"
        PDU["pdu_session<br/>local_teid (N3)"]
    end
    
    subgraph "DRB 1"
        DRB1["drb_context<br/>f1u_ul_teid"]
    end
    
    subgraph "DRB 2"
        DRB2["drb_context<br/>f1u_ul_teid"]
    end
    
    N3_POOL -->|"request_teid()"| PDU
    F1U_POOL -->|"request_teid()"| DRB1
    F1U_POOL -->|"request_teid()"| DRB2
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:91-96](), [lib/cu_up/pdu_session_manager_impl.cpp:333-338](), [lib/cu_up/cu_up_impl.cpp:128-135]()

### GTP-U Tunnel Registration

After allocating a TEID, tunnels must be registered with the GTP-U demux to enable packet reception:

**N3 Tunnel Registration** [lib/cu_up/pdu_session_manager_impl.cpp:147-154]():
```
gtpu_rx_demux.add_tunnel(local_teid, ue_dl_exec, gtpu->get_rx_upper_layer_interface())
```

The demux creates a dispatch queue that routes incoming GTP-U packets with the specified TEID to the tunnel's receive interface.

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:147-154]()

### Tunnel Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Allocated: request_teid()
    Allocated --> Registered: add_tunnel(demux)
    Registered --> Connected: Peer TEID known
    Connected --> Disconnected: disconnect_pdu_session()
    Disconnected --> Released: release_teid()
    Released --> [*]
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:72-187](), [lib/cu_up/pdu_session_manager_impl.cpp:617-634]()

## Security Management

### Security Configuration Flow

PDCP security is configured for each DRB based on the security indication in the PDU session setup request.

```mermaid
graph TB
    SEC_INFO["security::sec_as_config<br/>[ue_context_cfg]"] --> PDU_MGR["pdu_session_manager_impl"]
    PDU_IND["security_indication_t<br/>[e1ap_pdu_session_res_to_setup_item]"] --> PDU_MGR
    
    PDU_MGR --> TRUNC["security::truncate_config()<br/>[line 289]"]
    TRUNC --> SEC_128["sec_128_as_config"]
    
    PDU_IND --> INT_EN{"integrity_protection_ind<br/>== not_needed?"}
    INT_EN -->|Yes| INT_OFF["integrity_enabled::off"]
    INT_EN -->|No| INT_ON["integrity_enabled::on"]
    
    PDU_IND --> CIPH_EN{"confidentiality_protection_ind<br/>== not_needed?"}
    CIPH_EN -->|Yes| CIPH_OFF["ciphering_enabled::off"]
    CIPH_EN -->|No| CIPH_ON["ciphering_enabled::on"]
    
    SEC_128 --> PDCP_TX["pdcp_tx_ctrl.configure_security()"]
    INT_OFF --> PDCP_TX
    INT_ON --> PDCP_TX
    CIPH_OFF --> PDCP_TX
    CIPH_ON --> PDCP_TX
    
    SEC_128 --> PDCP_RX["pdcp_rx_ctrl.configure_security()"]
    INT_OFF --> PDCP_RX
    INT_ON --> PDCP_RX
    CIPH_OFF --> PDCP_RX
    CIPH_ON --> PDCP_RX
```

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:289-305](), [lib/cu_up/pdu_session_manager_impl.cpp:645-671]()

### Security Update Procedure

The `update_security_config()` method [lib/cu_up/pdu_session_manager_impl.cpp:645-671]() updates security keys for all PDU sessions and DRBs when the CU-CP sends new security information (e.g., after handover):

1. Store new `security::sec_as_config` [line 648]()
2. Truncate to 128-bit keys [line 650]()
3. For each PDU session and DRB [lines 652-670]():
   - Determine integrity/ciphering enabled flags based on `security_indication_t`
   - Call `pdcp_tx_ctrl.configure_security()` for TX entity
   - Call `pdcp_rx_ctrl.configure_security()` for RX entity

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp:645-671]()

## Summary

The PDU session and bearer management subsystem orchestrates the creation and lifecycle of user plane bearers in the CU-UP. Key responsibilities include:

- **Hierarchical Management**: UE → PDU Session → DRB → QoS Flow
- **TEID Allocation**: Separate pools for N3 and F1-U tunnels
- **Protocol Integration**: Adapter pattern connects SDAP, PDCP, GTP-U, and F1-U layers
- **Security Configuration**: Per-DRB PDCP security based on security indication
- **Lifecycle Management**: Setup, modification, and release procedures synchronized with E1AP messages

The architecture ensures clean separation of concerns through adapter objects and enables flexible configuration of QoS flows, DRBs, and protocol layer parameters as dictated by the 5G Core network via E1AP signaling.

**Sources**: [lib/cu_up/pdu_session_manager_impl.cpp](), [lib/cu_up/pdu_session.h](), [lib/cu_up/drb_context.h](), [lib/cu_up/ue_context.h](), [lib/cu_up/cu_up_manager_impl.cpp]()

---

# Page: PDCP Layer

# PDCP Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/f1u/cu_up/f1u_rx_delivery_notifier.h](include/srsran/f1u/cu_up/f1u_rx_delivery_notifier.h)
- [include/srsran/pdcp/pdcp_factory.h](include/srsran/pdcp/pdcp_factory.h)
- [include/srsran/pdcp/pdcp_rx.h](include/srsran/pdcp/pdcp_rx.h)
- [include/srsran/pdcp/pdcp_tx.h](include/srsran/pdcp/pdcp_tx.h)
- [include/srsran/security/ciphering.h](include/srsran/security/ciphering.h)
- [include/srsran/support/test_utils.h](include/srsran/support/test_utils.h)
- [lib/cu_up/adapters/f1u_adapters.h](lib/cu_up/adapters/f1u_adapters.h)
- [lib/pdcp/pdcp_entity_impl.h](lib/pdcp/pdcp_entity_impl.h)
- [lib/pdcp/pdcp_entity_rx.cpp](lib/pdcp/pdcp_entity_rx.cpp)
- [lib/pdcp/pdcp_entity_rx.h](lib/pdcp/pdcp_entity_rx.h)
- [lib/pdcp/pdcp_entity_tx.cpp](lib/pdcp/pdcp_entity_tx.cpp)
- [lib/pdcp/pdcp_entity_tx.h](lib/pdcp/pdcp_entity_tx.h)
- [lib/pdcp/pdcp_entity_tx_rx_base.h](lib/pdcp/pdcp_entity_tx_rx_base.h)
- [lib/pdcp/pdcp_factory.cpp](lib/pdcp/pdcp_factory.cpp)
- [lib/pdcp/pdcp_pdu.h](lib/pdcp/pdcp_pdu.h)
- [lib/pdcp/pdcp_tx_window.cpp](lib/pdcp/pdcp_tx_window.cpp)
- [lib/pdcp/pdcp_tx_window.h](lib/pdcp/pdcp_tx_window.h)
- [tests/benchmarks/pdcp/pdcp_rx_benchmark.cpp](tests/benchmarks/pdcp/pdcp_rx_benchmark.cpp)
- [tests/benchmarks/pdcp/pdcp_tx_benchmark.cpp](tests/benchmarks/pdcp/pdcp_tx_benchmark.cpp)
- [tests/integrationtests/rlc/rlc_stress_test_f1.h](tests/integrationtests/rlc/rlc_stress_test_f1.h)
- [tests/unittests/pdcp/pdcp_gen_helper.cpp](tests/unittests/pdcp/pdcp_gen_helper.cpp)
- [tests/unittests/pdcp/pdcp_rx_test_helpers.h](tests/unittests/pdcp/pdcp_rx_test_helpers.h)
- [tests/unittests/pdcp/pdcp_tx_empty_pool_test.cpp](tests/unittests/pdcp/pdcp_tx_empty_pool_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_reestablish_test.cpp](tests/unittests/pdcp/pdcp_tx_reestablish_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_status_report_test.cpp](tests/unittests/pdcp/pdcp_tx_status_report_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_test.cpp](tests/unittests/pdcp/pdcp_tx_test.cpp)
- [tests/unittests/pdcp/pdcp_tx_test_helpers.h](tests/unittests/pdcp/pdcp_tx_test_helpers.h)

</details>



## Purpose and Scope

The PDCP (Packet Data Convergence Protocol) layer implements the 3GPP TS 38.323 specification for 5G NR. PDCP provides security services (ciphering and integrity protection), header compression, in-sequence delivery, and duplicate detection for both control plane (SRBs) and user plane (DRBs) radio bearers.

This document covers the PDCP entity implementation including transmit and receive processing, security operations, state management, and threading model. For information about PDU session management and QoS flow mapping, see [PDU Session Management](#4.2). For details on data plane tunneling between PDCP and lower layers, see [Data Plane Tunneling](#4.5).

**Sources:** [lib/pdcp/pdcp_entity_impl.h:35-113](), [lib/pdcp/pdcp_entity_tx.h:109-336](), [lib/pdcp/pdcp_entity_rx.h:81-246]()

---

## Architecture Overview

The PDCP layer is implemented as a pair of unidirectional entities: `pdcp_entity_tx` for downlink transmission and `pdcp_entity_rx` for uplink reception. Both entities share common base functionality through `pdcp_entity_tx_rx_base` and are orchestrated by `pdcp_entity_impl`.

### PDCP Entity Structure

```mermaid
graph TB
    subgraph "pdcp_entity_impl"
        IMPL[pdcp_entity_impl<br/>Entity Orchestrator]
        TX[pdcp_entity_tx<br/>Transmit Entity]
        RX[pdcp_entity_rx<br/>Receive Entity]
        METRICS[pdcp_metrics_aggregator<br/>Metrics Collection]
        
        IMPL -->|owns| TX
        IMPL -->|owns| RX
        IMPL -->|owns| METRICS
        TX -->|provides status to| RX
        RX -->|provides status to| TX
    end
    
    subgraph "Upper Layers"
        SDAP[SDAP/RRC<br/>Data Source]
        UPPER_CN[Control Notifiers<br/>Protocol Failures]
    end
    
    subgraph "Lower Layers"
        F1U[F1-U/RLC<br/>Transport Layer]
        LOWER_NOTIF[Delivery Notifiers<br/>TX/RX Status]
    end
    
    SDAP -->|SDUs| TX
    RX -->|SDUs| SDAP
    TX -->|PDUs| F1U
    F1U -->|PDUs| RX
    TX -.->|protocol failures| UPPER_CN
    RX -.->|integrity failures| UPPER_CN
    F1U -.->|delivery notifications| TX
```

**Key Classes:**
- `pdcp_entity_impl`: Top-level entity that owns TX and RX entities and manages their lifecycle
- `pdcp_entity_tx`: Handles SDU transmission, security application, and discard timers
- `pdcp_entity_rx`: Handles PDU reception, security verification, and reordering
- `pdcp_entity_tx_rx_base`: Base class providing common SN/HFN/COUNT calculations

**Sources:** [lib/pdcp/pdcp_entity_impl.h:35-113](), [lib/pdcp/pdcp_entity_tx.h:109-114](), [lib/pdcp/pdcp_entity_rx.h:81-85](), [lib/pdcp/pdcp_entity_tx_rx_base.h:69-126]()

---

## PDCP TX Entity

The `pdcp_entity_tx` class implements the transmit side of PDCP, processing SDUs from upper layers and outputting secured PDUs to lower layers.

### TX Processing Pipeline

```mermaid
graph LR
    SDU[Upper Layer SDU] --> BUFFER{Buffering<br/>Active?}
    BUFFER -->|Yes| SDU_BUF[sdu_buffer<br/>Ring Buffer]
    BUFFER -->|No| EARLY_CHECK{Early Drop<br/>Check}
    SDU_BUF -->|Flush on end_buffering| EARLY_CHECK
    
    EARLY_CHECK -->|Drop| DROP[Lost SDU<br/>Metric Increment]
    EARLY_CHECK -->|Pass| COUNT_CHECK{COUNT<br/>< max_count?}
    
    COUNT_CHECK -->|No| MAX_COUNT[Notify RRC<br/>Protocol Failure]
    COUNT_CHECK -->|Yes| WINDOW[tx_window.add_sdu<br/>Store SDU Info]
    
    WINDOW --> HEADER[write_data_pdu_header<br/>Pack SN]
    HEADER --> CRYPTO_Q[crypto_executor.execute<br/>Enqueue for Security]
    
    CRYPTO_Q --> APPLY_SEC[apply_security<br/>Worker Thread]
    APPLY_SEC --> CIPHER[apply_ciphering_and_integrity_protection<br/>sec_engine_pool]
    CIPHER --> REORDER_Q[ue_dl_executor.execute<br/>Enqueue for Reordering]
    
    REORDER_Q --> REORDER[apply_reordering<br/>In-Order Delivery]
    REORDER --> DELIVER[write_data_pdu_to_lower_layers<br/>lower_dn.on_new_pdu]
    
    DELIVER --> LOWER[F1-U/RLC]
```

**TX State Variables** (see [lib/pdcp/pdcp_entity_tx.h:46-89]()):

| State Variable | Purpose |
|----------------|---------|
| `tx_next` | COUNT value of next SDU to transmit |
| `tx_trans` | COUNT value of next transmission notification expected |
| `tx_trans_crypto` | COUNT value of next PDU pending crypto completion |
| `tx_reord_crypto` | COUNT value triggering crypto reordering timer |
| `tx_next_ack` | Lower edge of TX window (oldest discard timer) |

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:162-313](), [lib/pdcp/pdcp_entity_tx.h:46-89](), [lib/pdcp/pdcp_entity_tx.h:240-336]()

### TX Window and Discard Timer

The `pdcp_tx_window` maintains SDU information for discard timer management and data recovery procedures.

```mermaid
graph TB
    subgraph "TX Window Management"
        ADD[add_sdu<br/>Insert SDU Info]
        DISCARD[discard_callback<br/>Timer Expiry]
        STATUS[handle_status_report<br/>FMC Bitmap]
        DELIVERY[handle_delivery_notification<br/>Stop Timers]
        
        ADD -->|Count < Window Size?| WINDOW[pdcp_tx_window<br/>std::map of SDU Info]
        DISCARD -->|Remove Oldest| WINDOW
        STATUS -->|Discard Confirmed| WINDOW
        DELIVERY -->|Stop Timer| WINDOW
        
        WINDOW -->|SDU Info| CONTENTS["- count<br/>- time_of_arrival<br/>- sdu (AM only)<br/>- pdu (pending crypto)<br/>- tick_point_of_arrival"]
    end
    
    subgraph "Discard Timer Flow"
        TIMER_START[Start discard_timer<br/>On First SDU]
        TIMER_EXPIRE[discard_callback<br/>Remove tx_next_ack]
        TIMER_RESTART[Restart for Next<br/>Oldest SDU]
        
        TIMER_START --> TIMER_EXPIRE
        TIMER_EXPIRE --> TIMER_RESTART
    end
```

The discard timer is optimized to run a single timer for the entire window, expiring for the oldest SDU and restarting for the next oldest.

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:248-273](), [lib/pdcp/pdcp_tx_window.h:1-200]() (referenced but not in provided files)

---

## PDCP RX Entity

The `pdcp_entity_rx` class implements the receive side of PDCP, processing PDUs from lower layers and delivering decrypted SDUs to upper layers.

### RX Processing Pipeline

```mermaid
graph LR
    PDU[Lower Layer PDU] --> BUFFER{Buffering<br/>Active?}
    BUFFER -->|Yes| PDU_BUF[pdu_buffer<br/>Ring Buffer]
    BUFFER -->|No| DC_CHECK{D/C Field}
    PDU_BUF -->|Flush on end_buffering| DC_CHECK
    
    DC_CHECK -->|Control| CTRL[handle_control_pdu<br/>Status Report]
    DC_CHECK -->|Data| HEADER[read_data_pdu_header<br/>Extract SN]
    
    HEADER --> RCVD_COUNT[Calculate RCVD_COUNT<br/>From SN and HFN]
    RCVD_COUNT --> MAX_CHECK{COUNT<br/>< max_count?}
    
    MAX_CHECK -->|No| MAX_FAIL[Notify RRC<br/>Protocol Failure]
    MAX_CHECK -->|Yes| CRYPTO_Q[crypto_executor.execute<br/>Enqueue for Security]
    
    CRYPTO_Q --> APPLY_SEC[apply_security<br/>Worker Thread]
    APPLY_SEC --> DECIPHER[apply_deciphering_and_integrity_check<br/>sec_engine_pool]
    
    DECIPHER -->|Integrity Fail| INTEG_FAIL[Notify RRC<br/>Integrity Failure]
    DECIPHER -->|Pass| REORDER_Q[ue_ul_executor.execute<br/>Enqueue for Reordering]
    
    REORDER_Q --> REORDER[apply_reordering<br/>Store in rx_window]
    REORDER --> DELIV{COUNT ==<br/>rx_deliv?}
    
    DELIV -->|Yes| CONSECUTIVE[deliver_all_consecutive_counts<br/>In-Sequence SDUs]
    DELIV -->|No| WAIT[Wait in rx_window<br/>Start t-Reordering]
    
    CONSECUTIVE --> UPPER[upper_dn.on_new_sdu<br/>SDAP/RRC]
```

**RX State Variables** (see [lib/pdcp/pdcp_entity_rx.h:46-55]()):

| State Variable | Purpose |
|----------------|---------|
| `rx_next` | COUNT value of next expected PDCP SDU |
| `rx_deliv` | COUNT value of first SDU not delivered to upper layers |
| `rx_reord` | COUNT value following the PDU that triggered t-Reordering |

**Sources:** [lib/pdcp/pdcp_entity_rx.cpp:141-313](), [lib/pdcp/pdcp_entity_rx.h:46-55](), [lib/pdcp/pdcp_entity_rx.h:176-246]()

### RX Window and Reordering Timer

The receive window handles out-of-order PDU arrival and the t-Reordering timer manages delivery timeout.

```mermaid
graph TB
    subgraph "RX Window and Reordering"
        RCVD[Received PDU<br/>RCVD_COUNT]
        
        RCVD --> VALID{RCVD_COUNT<br/>>= rx_deliv?}
        VALID -->|No| DUP_DROP[Drop Duplicate<br/>or Old PDU]
        VALID -->|Yes| STORE[rx_window.add_sn<br/>Store SDU Info]
        
        STORE --> UPDATE[Update rx_next<br/>= max count + 1]
        UPDATE --> MATCH{RCVD_COUNT<br/>== rx_deliv?}
        
        MATCH -->|Yes| DELIVER[deliver_all_consecutive_counts<br/>Loop rx_deliv++]
        MATCH -->|No| TIMER{t-Reordering<br/>Running?}
        
        TIMER -->|No| START_TIMER[Start t-Reordering<br/>rx_reord = rx_next]
        TIMER -->|Yes| CHECK_STOP{rx_deliv<br/>>= rx_reord?}
        CHECK_STOP -->|Yes| STOP_TIMER[Stop t-Reordering]
        
        DELIVER --> CHECK_STOP
    end
    
    subgraph "Timer Expiry"
        EXPIRE[handle_t_reordering_expire]
        EXPIRE --> DELIVER_REORD[Deliver all SDUs<br/>< rx_reord]
        DELIVER_REORD --> DELIVER_CONSEC[deliver_all_consecutive_counts<br/>From rx_reord]
        DELIVER_CONSEC --> RESTART{rx_deliv<br/>< rx_next?}
        RESTART -->|Yes| RESTART_TIMER[Restart t-Reordering<br/>rx_reord = rx_next]
    end
```

**Sources:** [lib/pdcp/pdcp_entity_rx.cpp:374-442](), [lib/pdcp/pdcp_entity_rx.cpp:676-714](), [lib/pdcp/pdcp_entity_rx.h:189-195]()

---

## Security Processing

PDCP applies ciphering and integrity protection to all PDUs. Security processing is parallelized across multiple crypto executor threads using a pool of security engines.

### Security Engine Architecture

```mermaid
graph TB
    subgraph "TX Security Processing"
        TX_SDU[SDU + Header] --> TX_BUFFER[pdcp_tx_buffer_info<br/>count, buf, token]
        TX_BUFFER --> TX_CRYPTO_Q[crypto_executor.execute<br/>Task Queue]
        TX_CRYPTO_Q --> TX_WORKER[Worker Thread<br/>execution_context::get_current_worker_index]
        
        TX_WORKER --> TX_POOL[sec_engine_pool worker_idx<br/>One Engine per Worker]
        TX_POOL --> TX_ENC[sec_engine->encrypt_and_protect_integrity<br/>Cipher then Integrity]
        
        TX_ENC --> TX_RESULT{Security<br/>Success?}
        TX_RESULT -->|Fail| TX_FAIL[Notify Upper Layer<br/>on_protocol_failure]
        TX_RESULT -->|Pass| TX_REORDER_Q[ue_dl_executor.execute<br/>Reordering Queue]
    end
    
    subgraph "RX Security Processing"
        RX_PDU[PDU with Header] --> RX_BUFFER[pdcp_rx_pdu_info<br/>count, buf, token]
        RX_BUFFER --> RX_CRYPTO_Q[crypto_executor.execute<br/>Task Queue]
        RX_CRYPTO_Q --> RX_WORKER[Worker Thread<br/>execution_context::get_current_worker_index]
        
        RX_WORKER --> RX_POOL[sec_engine_pool worker_idx<br/>One Engine per Worker]
        RX_POOL --> RX_DEC[sec_engine->decrypt_and_verify_integrity<br/>Integrity then Decipher]
        
        RX_DEC --> RX_RESULT{Security<br/>Success?}
        RX_RESULT -->|Integrity Fail| RX_INTEG_FAIL[Notify Upper Layer<br/>on_integrity_failure]
        RX_RESULT -->|Pass| RX_REORDER_Q[ue_ul_executor.execute<br/>Reordering Queue]
    end
    
    subgraph "Configuration"
        CFG[configure_security<br/>sec_128_as_config]
        CFG --> NIA[Integrity Algorithm<br/>NIA1/NIA2/NIA3]
        CFG --> NEA[Ciphering Algorithm<br/>NEA0/NEA1/NEA2/NEA3]
        CFG --> KEYS[K_enc, K_int<br/>128-bit Keys]
        
        NIA --> CREATE_ENGINES[Create sec_engine_pool<br/>max_nof_crypto_workers]
        NEA --> CREATE_ENGINES
        KEYS --> CREATE_ENGINES
    end
```

**Security Configuration** (see [lib/pdcp/pdcp_entity_tx.cpp:632-698](), [lib/pdcp/pdcp_entity_rx.cpp:604-671]()):

- **Integrity Protection**: Applied to entire PDU header and data before ciphering
- **Ciphering**: Applied to PDU data and MAC-I (except SDAP header)
- **NULL Algorithms**: NIA0/NEA0 permitted only for SRBs together
- **Engine Pool**: One `security_engine_impl` per crypto worker thread to avoid contention

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:520-627](), [lib/pdcp/pdcp_entity_rx.cpp:315-372](), [lib/pdcp/pdcp_entity_tx.cpp:580-627](), [lib/pdcp/pdcp_entity_rx.cpp:558-599]()

---

## Multi-Executor Threading Model

PDCP uses three separate executors to parallelize processing and avoid blocking:

```mermaid
graph TB
    subgraph "Executor Model"
        UE_DL[ue_dl_executor<br/>TX Reordering]
        UE_UL[ue_ul_executor<br/>RX Reordering]
        UE_CTRL[ue_ctrl_executor<br/>Timers and Metrics]
        CRYPTO[crypto_executor<br/>Security Processing]
    end
    
    subgraph "TX Flow"
        TX_SDU[handle_sdu<br/>UE DL Thread] --> TX_CRYPTO[apply_security<br/>Crypto Thread Pool]
        TX_CRYPTO --> TX_REORDER[apply_reordering<br/>UE DL Thread]
        TX_REORDER --> TX_LOWER[Write to Lower Layer]
        
        TX_TIMER[discard_timer<br/>UE Ctrl Thread] -.->|Timer Expiry| TX_DISCARD[discard_callback<br/>UE DL Thread]
    end
    
    subgraph "RX Flow"
        RX_PDU[handle_pdu<br/>UE UL Thread] --> RX_CRYPTO[apply_security<br/>Crypto Thread Pool]
        RX_CRYPTO --> RX_REORDER[apply_reordering<br/>UE UL Thread]
        RX_REORDER --> RX_UPPER[Deliver to Upper Layer]
        
        RX_TIMER[reordering_timer<br/>UE Ctrl Thread] -.->|Timer Expiry| RX_TIMEOUT[handle_t_reordering_expire<br/>UE UL Thread]
    end
    
    subgraph "Crypto Token Management"
        TOKEN[pdcp_crypto_token_manager<br/>Track In-Flight PDUs]
        TOKEN_ACQUIRE[Token Acquired<br/>On Crypto Enqueue]
        TOKEN_RELEASE[Token Released<br/>On Reordering Complete]
        
        TOKEN_ACQUIRE --> TOKEN
        TOKEN --> TOKEN_RELEASE
        TOKEN -.->|Block on stop| AWAIT[crypto_awaitable<br/>manual_event_flag]
    end
```

**Threading Strategy:**

1. **Crypto Executor**: Parallel pool of workers executing security operations. Each worker has its own `security_engine_impl` indexed by `execution_context::get_current_worker_index()` to avoid mutex contention.

2. **UE DL/UL Executors**: Serialize reordering operations and delivery to lower/upper layers. This ensures in-order delivery even when crypto operations complete out of order.

3. **UE Ctrl Executor**: Handles timer callbacks and metrics aggregation separately from data path.

4. **Token Management**: `pdcp_crypto_token_manager` tracks in-flight PDUs in crypto executor. On entity teardown, it can wait for all tokens to be released via `crypto_awaitable()`.

**Sources:** [lib/pdcp/pdcp_entity_tx.h:240-273](), [lib/pdcp/pdcp_entity_rx.h:176-243](), [lib/pdcp/pdcp_entity_tx.cpp:520-578](), [lib/pdcp/pdcp_entity_rx.cpp:315-372](), [lib/pdcp/pdcp_crypto_token.h:1-100]() (referenced)

---

## Header Processing and SN Calculation

PDCP data PDU headers contain the sequence number (SN) which is part of the 32-bit COUNT value used for security.

### Header Format and COUNT Calculation

```mermaid
graph LR
    subgraph "TX Header Writing"
        TX_SN[SN = tx_next & mask<br/>12 or 18 bits]
        TX_SN --> TX_HDR[write_data_pdu_header<br/>Pack D/C + SN]
        TX_HDR --> TX_12BIT["12-bit: 2 bytes<br/>D/C|0000|SN[11:4]<br/>SN[3:0]"]
        TX_HDR --> TX_18BIT["18-bit: 3 bytes<br/>D/C|000000|SN[17:16]<br/>SN[15:8]<br/>SN[7:0]"]
    end
    
    subgraph "RX Header Reading"
        RX_HDR[read_data_pdu_header<br/>Extract SN]
        RX_HDR --> RX_SN[Received SN<br/>12 or 18 bits]
        RX_SN --> RX_HFN[Estimate HFN<br/>Based on rx_deliv]
        
        RX_HFN --> RULE1{SN < SN rx_deliv - Window?}
        RULE1 -->|Yes| HFN_PLUS[HFN = HFN rx_deliv + 1]
        RULE1 -->|No| RULE2{SN >= SN rx_deliv + Window?}
        RULE2 -->|Yes| HFN_MINUS[HFN = HFN rx_deliv - 1]
        RULE2 -->|No| HFN_SAME[HFN = HFN rx_deliv]
        
        HFN_PLUS --> RCVD_COUNT
        HFN_MINUS --> RCVD_COUNT
        HFN_SAME --> RCVD_COUNT[RCVD_COUNT = HFN << sn_size | SN]
    end
    
    subgraph "COUNT Components"
        COUNT_32[32-bit COUNT]
        COUNT_32 --> HFN_BITS["HFN: Upper bits<br/>32 - sn_size bits"]
        COUNT_32 --> SN_BITS["SN: Lower bits<br/>12 or 18 bits"]
    end
```

**SN/HFN Helpers** (see [lib/pdcp/pdcp_entity_tx_rx_base.h:119-125]()):

| Function | Purpose |
|----------|---------|
| `SN(count)` | Extract sequence number from COUNT |
| `HFN(count)` | Extract hyper frame number from COUNT |
| `COUNT(hfn, sn)` | Reconstruct COUNT from HFN and SN |

**Window Sizes:**
- 12-bit SN: Window size = 2048
- 18-bit SN: Window size = 131072

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:1416-1454]() (referenced), [lib/pdcp/pdcp_entity_rx.cpp:233-276](), [lib/pdcp/pdcp_entity_tx_rx_base.h:31-65](), [lib/pdcp/pdcp_sn.h:28-52]()

---

## Reestablishment and Data Recovery

PDCP supports reestablishment procedures for RRC connection reestablishment and data recovery for PDCP status reporting.

### Reestablishment Procedure

```mermaid
graph TB
    subgraph "TX Reestablishment"
        TX_REEST[reestablish<br/>sec_128_as_config]
        TX_REEST --> TX_SRB_UM{SRB or UM?}
        
        TX_SRB_UM -->|Yes| TX_RESET[reset<br/>Clear tx_window<br/>Reset state to 0]
        TX_SRB_UM -->|No| TX_AM{AM DRB?}
        
        TX_AM -->|Yes| TX_RETX[retransmit_all_pdus<br/>Reapply Security]
        TX_RETX --> TX_RETX_FLOW[For tx_next_ack to tx_next:<br/>- Deep copy SDU from tx_window<br/>- Pack header<br/>- Execute apply_security<br/>- Increment retransmit_id]
        
        TX_RESET --> TX_SEC
        TX_RETX_FLOW --> TX_SEC[configure_security<br/>New keys/algorithms]
    end
    
    subgraph "RX Reestablishment"
        RX_REEST[reestablish<br/>sec_128_as_config]
        RX_REEST --> RX_SRB{SRB?}
        
        RX_SRB -->|Yes| RX_DISCARD[discard_all_sdus<br/>Clear rx_window]
        RX_SRB -->|No| RX_UM{UM DRB?}
        
        RX_UM -->|Yes| RX_STOP_TIMER[Stop t-Reordering]
        RX_STOP_TIMER --> RX_DELIVER[deliver_all_sdus<br/>Ascending COUNT order]
        
        RX_UM -->|No| RX_AM[AM DRB<br/>Header decompression]
        
        RX_DISCARD --> RX_RESET[Reset state<br/>SRB/UM only]
        RX_DELIVER --> RX_RESET
        RX_AM --> RX_RESET
        RX_RESET --> RX_SEC[configure_security<br/>New keys/algorithms]
    end
```

### Data Recovery and Status Reporting

For AM DRBs, PDCP supports status reporting and data recovery:

```mermaid
graph LR
    subgraph "TX Data Recovery"
        TRIGGER[data_recovery<br/>Called by RRC]
        TRIGGER --> SEND_STATUS{status_report_required?}
        SEND_STATUS -->|Yes| STATUS_RPT[send_status_report<br/>Request from RX]
        SEND_STATUS --> RETX_ALL[retransmit_all_pdus<br/>From tx_next_ack]
    end
    
    subgraph "RX Status Report"
        COMPILE[compile_status_report<br/>Called by TX]
        COMPILE --> FMC[FMC = rx_deliv<br/>First Missing COUNT]
        FMC --> BITMAP[Bitmap from rx_deliv+1<br/>Bit=1 if rx_window.has_sn]
        BITMAP --> ENCODE[Encode Control PDU<br/>D/C=0 CPT=000 FMC Bitmap]
    end
    
    subgraph "TX Handle Status Report"
        RX_STATUS[handle_status_report<br/>From RX Entity]
        RX_STATUS --> PARSE_FMC[Parse FMC field]
        PARSE_FMC --> DISCARD_FMC[Discard all COUNT < FMC<br/>discard_pdu]
        DISCARD_FMC --> PARSE_BITMAP[Parse Bitmap]
        PARSE_BITMAP --> DISCARD_BITS[Discard Bit=1 COUNTs<br/>Confirmed Delivery]
    end
```

**Sources:** [lib/pdcp/pdcp_entity_tx.cpp:382-433](), [lib/pdcp/pdcp_entity_rx.cpp:187-231](), [lib/pdcp/pdcp_entity_tx.cpp:714-798](), [lib/pdcp/pdcp_entity_rx.cpp:523-553](), [lib/pdcp/pdcp_entity_tx.cpp:458-515]()

---

## Interface Layer Integration

PDCP integrates with upper and lower layers through well-defined adapter classes that implement the PDCP interface contracts.

### Adapter Architecture

```mermaid
graph TB
    subgraph "Upper Layer Adapters"
        PDCP_SDAP[pdcp_sdap_adapter<br/>pdcp_rx_upper_data_notifier]
        PDCP_SDAP -->|on_new_sdu| SDAP[sdap_rx_pdu_handler<br/>QoS Flow Processing]
        
        PDCP_TX_E1[pdcp_tx_e1ap_adapter<br/>pdcp_tx_upper_control_notifier]
        PDCP_RX_E1[pdcp_rx_e1ap_adapter<br/>pdcp_rx_upper_control_notifier]
        
        PDCP_TX_E1 -->|on_max_count_reached| E1AP_TX[e1ap_pdcp_error_handler]
        PDCP_RX_E1 -->|on_max_count_reached| E1AP_RX[e1ap_pdcp_error_handler]
        PDCP_RX_E1 -->|on_integrity_failure| E1AP_RX
    end
    
    subgraph "Lower Layer Adapters"
        PDCP_F1U[pdcp_f1u_adapter<br/>pdcp_tx_lower_notifier]
        PDCP_F1U -->|on_new_pdu| F1U_TX[f1u_tx_sdu_handler<br/>Tunnel to DU]
        PDCP_F1U -->|on_discard_pdu| F1U_TX
        
        F1U_PDCP[f1u_pdcp_adapter<br/>f1u_rx_sdu_notifier<br/>f1u_rx_delivery_notifier]
        F1U_PDCP -->|on_new_sdu| PDCP_RX[pdcp_rx_lower_interface<br/>handle_pdu]
        F1U_PDCP -->|on_transmit_notification| PDCP_TX_LOWER[pdcp_tx_lower_interface<br/>handle_transmit_notification]
        F1U_PDCP -->|on_delivery_notification| PDCP_TX_LOWER
        F1U_PDCP -->|on_retransmit_notification| PDCP_TX_LOWER
        F1U_PDCP -->|on_delivery_retransmitted_notification| PDCP_TX_LOWER
        F1U_PDCP -->|on_desired_buffer_size_notification| PDCP_TX_LOWER
    end
    
    subgraph "PDCP Entity"
        PDCP_ENT[pdcp_entity_impl]
        PDCP_ENT --> PDCP_TX_ENT[pdcp_entity_tx]
        PDCP_ENT --> PDCP_RX_ENT[pdcp_entity_rx]
    end
    
    PDCP_TX_ENT -.->|notifies| PDCP_TX_E1
    PDCP_RX_ENT -.->|notifies| PDCP_RX_E1
    PDCP_RX_ENT -.->|delivers SDUs| PDCP_SDAP
    PDCP_TX_ENT -.->|delivers PDUs| PDCP_F1U
    F1U_PDCP -.->|delivers PDUs| PDCP_RX_ENT
    F1U_PDCP -.->|notifications| PDCP_TX_ENT
```

**Adapter Classes:**

| Adapter | Source Interface | Destination Interface | File |
|---------|------------------|----------------------|------|
| `pdcp_sdap_adapter` | `pdcp_rx_upper_data_notifier` | `sdap_rx_pdu_handler` | [lib/cu_up/adapters/pdcp_adapters.h:34-50]() |
| `pdcp_f1u_adapter` | `pdcp_tx_lower_notifier` | `f1u_tx_sdu_handler` | [lib/cu_up/adapters/pdcp_adapters.h:90-119]() |
| `f1u_pdcp_adapter` | `f1u_rx_sdu_notifier`, `f1u_rx_delivery_notifier` | `pdcp_rx_lower_interface`, `pdcp_tx_lower_interface` | [lib/cu_up/adapters/f1u_adapters.h:36-82]() |
| `pdcp_tx_e1ap_adapter` | `pdcp_tx_upper_control_notifier` | `e1ap_pdcp_error_handler` | [lib/cu_up/adapters/pdcp_adapters.h:122-152]() |
| `pdcp_rx_e1ap_adapter` | `pdcp_rx_upper_control_notifier` | `e1ap_pdcp_error_handler` | [lib/cu_up/adapters/pdcp_adapters.h:53-87]() |

**Sources:** [lib/cu_up/adapters/pdcp_adapters.h:1-156](), [lib/cu_up/adapters/f1u_adapters.h:36-82](), [include/srsran/pdcp/pdcp_tx.h:54-210](), [include/srsran/pdcp/pdcp_rx.h:55-144]()

---

## Entity Creation and Configuration

PDCP entities are created through a factory pattern that configures executors, timers, and notifiers.

### Factory and Configuration

```mermaid
graph TB
    subgraph "Factory Creation"
        MSG[pdcp_entity_creation_message]
        MSG --> UE_INFO["- ue_index<br/>- rb_id<br/>- config"]
        MSG --> NOTIFIERS["- tx_lower (F1-U)<br/>- tx_upper_cn (E1AP)<br/>- rx_upper_dn (SDAP)<br/>- rx_upper_cn (E1AP)"]
        MSG --> EXECUTORS["- ue_dl_executor<br/>- ue_ul_executor<br/>- ue_ctrl_executor<br/>- crypto_executor"]
        MSG --> TIMERS["- ue_dl_timer_factory<br/>- ue_ul_timer_factory<br/>- ue_ctrl_timer_factory"]
        MSG --> CRYPTO["- max_nof_crypto_workers"]
        
        UE_INFO --> FACTORY[create_pdcp_entity]
        NOTIFIERS --> FACTORY
        EXECUTORS --> FACTORY
        TIMERS --> FACTORY
        CRYPTO --> FACTORY
        
        FACTORY --> IMPL[pdcp_entity_impl]
    end
    
    subgraph "pdcp_entity_impl Construction"
        IMPL --> CREATE_TX[Create pdcp_entity_tx<br/>config.get_tx_config]
        IMPL --> CREATE_RX[Create pdcp_entity_rx<br/>config.get_rx_config]
        IMPL --> CREATE_METRICS[Create pdcp_metrics_aggregator<br/>metrics_period, notifier]
        
        CREATE_TX --> INTERCONNECT[Tx/Rx Interconnect<br/>tx->set_status_provider rx<br/>rx->set_status_handler tx]
        CREATE_RX --> INTERCONNECT
    end
    
    subgraph "Configuration Objects"
        PDCP_CFG[pdcp_config]
        PDCP_CFG --> TX_CFG[pdcp_tx_config<br/>get_tx_config]
        PDCP_CFG --> RX_CFG[pdcp_rx_config<br/>get_rx_config]
        
        TX_CFG --> TX_PARAMS["- rb_type (SRB/DRB)<br/>- rlc_mode (AM/UM)<br/>- sn_size (12/18 bits)<br/>- direction (UL/DL)<br/>- discard_timer<br/>- status_report_required"]
        
        RX_CFG --> RX_PARAMS["- rb_type (SRB/DRB)<br/>- rlc_mode (AM/UM)<br/>- sn_size (12/18 bits)<br/>- direction (UL/DL)<br/>- t_reordering<br/>- out_of_order_delivery"]
    end
```

**Configuration Parameters:**

**TX Configuration:**
- `discard_timer`: When to discard undelivered PDUs (ms10 to ms1500 or infinity)
- `status_report_required`: Enable PDCP status reporting for AM DRBs
- `custom.max_count`: Notify/hard limits for COUNT wrap-around
- `custom.warn_on_drop`: Log level for dropped PDUs

**RX Configuration:**
- `t_reordering`: Reordering timer duration (ms0 to ms1000 or infinity)
- `out_of_order_delivery`: Allow out-of-order delivery to upper layers (not yet implemented)

**Sources:** [lib/pdcp/pdcp_factory.cpp:30-47](), [lib/pdcp/pdcp_entity_impl.h:38-82](), [include/srsran/pdcp/pdcp_factory.h:39-60](), [include/srsran/pdcp/pdcp_config.h:1-300]() (referenced)

---

## Metrics and Monitoring

PDCP collects detailed metrics for transmission, reception, and latency tracking through the `pdcp_metrics_aggregator`.

### Metrics Collection

```mermaid
graph LR
    subgraph "TX Metrics"
        TX_SDU_IN[SDUs Received<br/>add_sdus count, bytes]
        TX_SDU_LOST[Lost SDUs<br/>add_lost_sdus count]
        TX_PDU_OUT[PDUs Transmitted<br/>add_pdus count, bytes]
        TX_LATENCY[PDU Latency<br/>add_pdu_latency_ns]
        TX_CRYPTO_LAT[Crypto Latency<br/>add_crypto_processing_latency]
        
        TX_SDU_IN --> TX_METRICS[pdcp_tx_metrics]
        TX_SDU_LOST --> TX_METRICS
        TX_PDU_OUT --> TX_METRICS
        TX_LATENCY --> TX_METRICS
        TX_CRYPTO_LAT --> TX_METRICS
    end
    
    subgraph "RX Metrics"
        RX_PDU_IN[PDUs Received<br/>add_pdus count, bytes]
        RX_DATA_PDU[Data PDUs<br/>add_data_pdus count, bytes]
        RX_DROPPED[Dropped PDUs<br/>add_dropped_pdus count]
        RX_INTEG_FAIL[Integrity Failures<br/>add_integrity_failed_pdus]
        RX_INTEG_PASS[Integrity Verified<br/>add_integrity_verified_pdus]
        RX_SDU_OUT[SDUs Delivered<br/>add_sdus count, bytes]
        RX_REORDER_LAT[Reordering Delay<br/>add_reordering_delay_us]
        RX_SDU_LAT[SDU Latency<br/>add_sdu_latency_ns]
        RX_CRYPTO_LAT[Crypto Latency<br/>add_crypto_processing_latency]
        RX_TIMEOUT[t-Reordering Timeouts<br/>add_t_reordering_timeouts]
        
        RX_PDU_IN --> RX_METRICS[pdcp_rx_metrics]
        RX_DATA_PDU --> RX_METRICS
        RX_DROPPED --> RX_METRICS
        RX_INTEG_FAIL --> RX_METRICS
        RX_INTEG_PASS --> RX_METRICS
        RX_SDU_OUT --> RX_METRICS
        RX_REORDER_LAT --> RX_METRICS
        RX_SDU_LAT --> RX_METRICS
        RX_CRYPTO_LAT --> RX_METRICS
        RX_TIMEOUT --> RX_METRICS
    end
    
    subgraph "Aggregation"
        TX_METRICS --> AGG[pdcp_metrics_aggregator<br/>Periodic Collection]
        RX_METRICS --> AGG
        AGG --> TIMER[metrics_timer<br/>ue_ctrl_executor]
        TIMER --> NOTIFIER[metrics_notifier<br/>push_tx_metrics, push_rx_metrics]
    end
```

**Key Latency Metrics:**

| Metric | Measurement | Recorded At |
|--------|-------------|-------------|
| PDU Latency (TX) | Time from SDU arrival to PDU delivery to lower layers | [lib/pdcp/pdcp_entity_tx.cpp:445-448]() |
| Crypto Latency (TX/RX) | Time spent in security engine processing | [lib/pdcp/pdcp_entity_tx.cpp:565-567](), [lib/pdcp/pdcp_entity_rx.cpp:361-363]() |
| Reordering Delay (RX) | Time from PDU arrival to SDU delivery | [lib/pdcp/pdcp_entity_rx.cpp:763-768]() |
| SDU Latency (RX) | Total time from PDU reception to SDU delivery | [lib/pdcp/pdcp_entity_rx.cpp:476-478]() |

**Sources:** [lib/pdcp/pdcp_entity_tx.h:334-335](), [lib/pdcp/pdcp_entity_rx.h:241-243](), [lib/pdcp/pdcp_metrics_aggregator.h:1-150]() (referenced), [lib/pdcp/pdcp_tx_metrics_impl.h:1-100]() (referenced), [lib/pdcp/pdcp_rx_metrics_impl.h:1-100]() (referenced)

---

## Summary

The PDCP layer provides a complete implementation of 3GPP TS 38.323 with the following key characteristics:

**Core Features:**
- **Separate TX and RX entities** with independent state machines
- **Security processing** with parallel crypto workers and per-worker engine pools
- **Reordering support** using rx_window and t-Reordering timer
- **Discard timer management** with optimized single-timer approach
- **Data recovery** and status reporting for AM DRBs
- **Comprehensive metrics** tracking latency and throughput

**Threading Model:**
- Crypto operations parallelized across worker pool
- Reordering serialized per UE direction (DL/UL)
- Timers and metrics on separate control executor
- Token-based synchronization for clean teardown

**Integration:**
- Clean adapter pattern for upper layers (SDAP, E1AP)
- Delivery notifications from lower layers (F1-U, RLC)
- Support for both SRB and DRB configurations
- AM and UM RLC mode support

The implementation achieves high throughput through parallelized crypto processing while maintaining strict in-order delivery guarantees through the reordering mechanisms.

**Sources:** [lib/pdcp/pdcp_entity_impl.h:35-113](), [lib/pdcp/pdcp_entity_tx.h:109-336](), [lib/pdcp/pdcp_entity_rx.h:81-246]()

---

# Page: RLC Layer

# RLC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/rlc/rlc_tx.h](include/srsran/rlc/rlc_tx.h)
- [lib/rlc/rlc_am_entity.h](lib/rlc/rlc_am_entity.h)
- [lib/rlc/rlc_am_pdu.cpp](lib/rlc/rlc_am_pdu.cpp)
- [lib/rlc/rlc_am_pdu.h](lib/rlc/rlc_am_pdu.h)
- [lib/rlc/rlc_base_entity.h](lib/rlc/rlc_base_entity.h)
- [lib/rlc/rlc_factory.cpp](lib/rlc/rlc_factory.cpp)
- [lib/rlc/rlc_rx_am_entity.cpp](lib/rlc/rlc_rx_am_entity.cpp)
- [lib/rlc/rlc_rx_am_entity.h](lib/rlc/rlc_rx_am_entity.h)
- [lib/rlc/rlc_rx_entity.h](lib/rlc/rlc_rx_entity.h)
- [lib/rlc/rlc_rx_tm_entity.cpp](lib/rlc/rlc_rx_tm_entity.cpp)
- [lib/rlc/rlc_rx_tm_entity.h](lib/rlc/rlc_rx_tm_entity.h)
- [lib/rlc/rlc_rx_um_entity.cpp](lib/rlc/rlc_rx_um_entity.cpp)
- [lib/rlc/rlc_rx_um_entity.h](lib/rlc/rlc_rx_um_entity.h)
- [lib/rlc/rlc_tm_entity.h](lib/rlc/rlc_tm_entity.h)
- [lib/rlc/rlc_tx_am_entity.cpp](lib/rlc/rlc_tx_am_entity.cpp)
- [lib/rlc/rlc_tx_am_entity.h](lib/rlc/rlc_tx_am_entity.h)
- [lib/rlc/rlc_tx_entity.h](lib/rlc/rlc_tx_entity.h)
- [lib/rlc/rlc_tx_tm_entity.cpp](lib/rlc/rlc_tx_tm_entity.cpp)
- [lib/rlc/rlc_tx_tm_entity.h](lib/rlc/rlc_tx_tm_entity.h)
- [lib/rlc/rlc_tx_um_entity.cpp](lib/rlc/rlc_tx_um_entity.cpp)
- [lib/rlc/rlc_tx_um_entity.h](lib/rlc/rlc_tx_um_entity.h)
- [lib/rlc/rlc_um_entity.h](lib/rlc/rlc_um_entity.h)
- [lib/rlc/rlc_um_pdu.h](lib/rlc/rlc_um_pdu.h)
- [tests/benchmarks/rlc/rlc_am_rx_benchmark.cpp](tests/benchmarks/rlc/rlc_am_rx_benchmark.cpp)
- [tests/benchmarks/rlc/rlc_handle_status_report.cpp](tests/benchmarks/rlc/rlc_handle_status_report.cpp)
- [tests/unittests/rlc/rlc_am_pdu_test.cpp](tests/unittests/rlc/rlc_am_pdu_test.cpp)
- [tests/unittests/rlc/rlc_rx_am_test.cpp](tests/unittests/rlc/rlc_rx_am_test.cpp)
- [tests/unittests/rlc/rlc_rx_tm_test.cpp](tests/unittests/rlc/rlc_rx_tm_test.cpp)
- [tests/unittests/rlc/rlc_tx_am_test.cpp](tests/unittests/rlc/rlc_tx_am_test.cpp)
- [tests/unittests/rlc/rlc_tx_tm_test.cpp](tests/unittests/rlc/rlc_tx_tm_test.cpp)
- [tests/unittests/rlc/rlc_um_test.cpp](tests/unittests/rlc/rlc_um_test.cpp)

</details>



## Purpose and Scope

The RLC (Radio Link Control) Layer provides data transfer services between the PDCP layer above and the MAC layer below in the 5G NR protocol stack. This document covers the RLC layer implementation in srsRAN, focusing on the core entity implementations: `rlc_tx_am_entity` and `rlc_rx_am_entity` for Acknowledged Mode, and `rlc_tx_um_entity` for Unacknowledged Mode. Key topics include SDU segmentation and reassembly, Automatic Repeat Request (ARQ) mechanisms, status reporting, and interaction with MAC layer HARQ.

For information about the PDCP layer above RLC, see [PDCP Layer](#4.3). For information about the MAC layer and scheduler, see [Scheduler System](#5).

## RLC Operational Modes

The RLC layer supports three modes of operation as defined in 3GPP TS 38.322:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Transparent Mode (TM)** | Direct SDU forwarding without headers | System information, paging |
| **Unacknowledged Mode (UM)** | Segmentation/reassembly with sequence numbers, no ARQ | Voice, streaming |
| **Acknowledged Mode (AM)** | Full ARQ with retransmissions and status reports | Data bearers requiring reliability |

Sources: [lib/rlc/rlc_tx_am_entity.h:98-99](), [lib/rlc/rlc_tx_um_entity.h:46-47](), [lib/rlc/rlc_tx_tm_entity.h:31-32]()

## RLC Layer Architecture

### High-Level Entity Structure

```mermaid
graph TD
    subgraph "RLC Layer"
        BASE["rlc_base_entity<br/>Base class"]
        
        subgraph "Mode-Specific Entities"
            AM["rlc_am_entity<br/>Acknowledged Mode"]
            UM["rlc_um_entity<br/>Unacknowledged Mode"] 
            TM["rlc_tm_entity<br/>Transparent Mode"]
        end
        
        subgraph "TX Entities"
            AM_TX["rlc_tx_am_entity<br/>AM transmitter"]
            UM_TX["rlc_tx_um_entity<br/>UM transmitter"]
            TM_TX["rlc_tx_tm_entity<br/>TM transmitter"]
        end
        
        subgraph "RX Entities"
            AM_RX["rlc_rx_am_entity<br/>AM receiver"]
            UM_RX["rlc_rx_um_entity<br/>UM receiver"]
            TM_RX["rlc_rx_tm_entity<br/>TM receiver"]
        end
    end
    
    subgraph "External Interfaces"
        PDCP["PDCP Layer<br/>Upper layer"]
        MAC["MAC Layer<br/>Lower layer"]
    end
    
    BASE --> AM
    BASE --> UM
    BASE --> TM
    
    AM --> AM_TX
    AM --> AM_RX
    UM --> UM_TX
    UM --> UM_RX
    TM --> TM_TX
    TM --> TM_RX
    
    PDCP --> AM
    PDCP --> UM
    PDCP --> TM
    
    AM --> MAC
    UM --> MAC
    TM --> MAC
```

Sources: [lib/rlc/rlc_base_entity.h:39-99](), [lib/rlc/rlc_am_entity.h:31-85](), [lib/rlc/rlc_um_entity.h:31-82](), [lib/rlc/rlc_tm_entity.h:31-85]()

### TX Entity Class Hierarchy

```mermaid
graph TD
    subgraph "TX Entity Architecture"
        TX_BASE["rlc_tx_entity<br/>Base TX class<br/>Interfaces: rlc_tx_upper_layer_data_interface<br/>rlc_tx_lower_layer_interface"]
        
        TX_AM["rlc_tx_am_entity<br/>AM TX implementation<br/>Features: ARQ, status reports<br/>Polling, retransmissions"]
        
        TX_UM["rlc_tx_um_entity<br/>UM TX implementation<br/>Features: segmentation<br/>No ARQ"]
        
        TX_TM["rlc_tx_tm_entity<br/>TM TX implementation<br/>Features: direct forwarding<br/>No headers"]
        
        subgraph "Key TX Operations"
            HANDLE_SDU["handle_sdu()<br/>Process SDU from PDCP"]
            PULL_PDU["pull_pdu()<br/>Generate PDU for MAC"]
            GET_BUFFER_STATE["get_buffer_state()<br/>Report buffer status"]
        end
        
        subgraph "TX State Management"
            TX_AM_STATE["rlc_tx_am_state<br/>tx_next, tx_next_ack<br/>poll_sn, pdu_without_poll"]
            TX_UM_STATE["rlc_tx_um_state<br/>tx_next"]
            SDU_QUEUE["rlc_sdu_queue_lockfree<br/>Lock-free SDU buffering"]
        end
    end
    
    TX_BASE --> TX_AM
    TX_BASE --> TX_UM  
    TX_BASE --> TX_TM
    
    TX_AM --> HANDLE_SDU
    TX_AM --> PULL_PDU
    TX_AM --> GET_BUFFER_STATE
    
    TX_AM --> TX_AM_STATE
    TX_UM --> TX_UM_STATE
    TX_AM --> SDU_QUEUE
    TX_UM --> SDU_QUEUE
    TX_TM --> SDU_QUEUE
```

Sources: [lib/rlc/rlc_tx_entity.h:38-41](), [lib/rlc/rlc_tx_am_entity.h:98-279](), [lib/rlc/rlc_tx_um_entity.h:46-144](), [lib/rlc/rlc_tx_tm_entity.h:31-103]()

## AM Mode Detailed Architecture

### AM TX Entity Core Components

#### rlc_tx_am_entity Internal Structure

```mermaid
graph TD
    subgraph "rlc_tx_am_entity Class"
        ENTITY["rlc_tx_am_entity"]
        
        subgraph "State Variables (rlc_tx_am_state)"
            TX_NEXT["tx_next<br/>Next SN to assign"]
            TX_NEXT_ACK["tx_next_ack<br/>Lower edge of TX window"]
            POLL_SN["poll_sn<br/>SN when last poll sent"]
            PDU_WO_POLL["pdu_without_poll<br/>PDUs since last poll"]
            BYTE_WO_POLL["byte_without_poll<br/>Bytes since last poll"]
        end
        
        subgraph "Buffering Structures"
            SDU_QUEUE["sdu_queue<br/>rlc_sdu_queue_lockfree<br/>Lock-free SDU queue"]
            TX_WINDOW["tx_window<br/>sdu_window<rlc_tx_am_sdu_info><br/>Size: AM_Window_Size"]
            RETX_QUEUE["retx_queue<br/>rlc_retx_queue<br/>Retransmission segments"]
            PDU_RECYCLER["pdu_recycler<br/>rlc_pdu_recycler<br/>Off-critical-path cleanup"]
        end
        
        subgraph "Timers"
            POLL_TIMER["poll_retransmit_timer<br/>t-PollRetransmit<br/>Triggers on expiry"]
        end
        
        subgraph "Segmentation State"
            SN_UNDER_SEG["sn_under_segmentation<br/>Current segmenting SN"]
            HEAD_SIZES["head_min_size / head_max_size<br/>Header size constants"]
        end
        
        subgraph "Executors"
            PCELL_EXEC["pcell_executor<br/>Real-time path"]
            UE_EXEC["ue_executor<br/>Non-critical path"]
        end
    end
    
    ENTITY --> TX_NEXT
    ENTITY --> TX_NEXT_ACK
    ENTITY --> POLL_SN
    ENTITY --> PDU_WO_POLL
    ENTITY --> BYTE_WO_POLL
    ENTITY --> SDU_QUEUE
    ENTITY --> TX_WINDOW
    ENTITY --> RETX_QUEUE
    ENTITY --> PDU_RECYCLER
    ENTITY --> POLL_TIMER
    ENTITY --> SN_UNDER_SEG
    ENTITY --> HEAD_SIZES
    ENTITY --> PCELL_EXEC
    ENTITY --> UE_EXEC
```

Sources: [lib/rlc/rlc_tx_am_entity.h:67-96](), [lib/rlc/rlc_tx_am_entity.h:101-167](), [lib/rlc/rlc_tx_am_entity.cpp:34-92]()

### AM RX Entity Core Components  

```mermaid
graph TD
    subgraph "AM RX Entity Core"
        AM_RX_ENTITY["rlc_rx_am_entity"]
        
        subgraph "State Variables"
            RX_STATE["rlc_rx_am_state<br/>rx_next: Next expected SN<br/>rx_next_status_trigger: Status trigger<br/>rx_highest_status: Highest status SN<br/>rx_next_highest: Highest received SN"]
        end
        
        subgraph "Data Structures"
            RX_WINDOW["sdu_window<rlc_rx_am_sdu_info><br/>Reception window"]
            STATUS_BUFFERS["status_buf[3]<br/>Triple-buffered status reports"]
        end
        
        subgraph "Timers"
            STATUS_PROHIBIT["status_prohibit_timer<br/>t-StatusProhibit"]
            REASSEMBLY["reassembly_timer<br/>t-Reassembly"]
        end
        
        subgraph "Status Management"
            STATUS_EXCHANGE["status_for_exchange<br/>Atomic status exchange"]
            STATUS_SIZE["status_report_size<br/>Cached status size"]
        end
    end
    
    AM_RX_ENTITY --> RX_STATE
    AM_RX_ENTITY --> RX_WINDOW
    AM_RX_ENTITY --> STATUS_BUFFERS
    AM_RX_ENTITY --> STATUS_PROHIBIT
    AM_RX_ENTITY --> REASSEMBLY
    AM_RX_ENTITY --> STATUS_EXCHANGE
    AM_RX_ENTITY --> STATUS_SIZE
```

Sources: [lib/rlc/rlc_rx_am_entity.h:64-86](), [lib/rlc/rlc_rx_am_entity.h:88-151](), [lib/rlc/rlc_rx_am_entity.cpp:29-91]()

## PDU Structure and Processing

### AM PDU Header Structure

```mermaid
graph LR
    subgraph "AM PDU Header Components"
        HEADER["rlc_am_pdu_header<br/>dc: Data/Control field<br/>p: Polling bit<br/>si: Segmentation info<br/>sn_size: 12/18 bit SN<br/>sn: Sequence number<br/>so: Segment offset"]
        
        subgraph "Header Sizes"
            MIN_12["12-bit SN: 2 bytes min"]
            MAX_12["12-bit SN: 4 bytes max (with SO)"]
            MIN_18["18-bit SN: 3 bytes min"]
            MAX_18["18-bit SN: 5 bytes max (with SO)"]
        end
        
        subgraph "Segmentation Info"
            FULL["rlc_si_field::full_sdu"]
            FIRST["rlc_si_field::first_segment"]
            MIDDLE["rlc_si_field::middle_segment"]
            LAST["rlc_si_field::last_segment"]
        end
    end
    
    HEADER --> MIN_12
    HEADER --> MAX_12
    HEADER --> MIN_18
    HEADER --> MAX_18
    
    HEADER --> FULL
    HEADER --> FIRST
    HEADER --> MIDDLE
    HEADER --> LAST
```

Sources: [lib/rlc/rlc_am_pdu.h:72-88](), [lib/rlc/rlc_am_pdu.h:45-70](), [lib/rlc/rlc_am_pdu.cpp:192-259]()

### Status PDU Structure

```mermaid
graph TD
    subgraph "AM Status PDU"
        STATUS_PDU["rlc_am_status_pdu<br/>Control PDU for ARQ"]
        
        subgraph "Status Components"
            ACK_SN["ack_sn<br/>Next expected SN"]
            NACKS["vector<rlc_am_status_nack><br/>NACK information"]
        end
        
        subgraph "NACK Details"
            NACK_STRUCT["rlc_am_status_nack<br/>nack_sn: Missing SN<br/>has_so: Segment NACK flag<br/>so_start: First missing byte<br/>so_end: Last missing byte<br/>has_nack_range: Range flag<br/>nack_range: Range size"]
        end
        
        subgraph "Operations"
            PACK["pack(): Serialize to bytes"]
            UNPACK["unpack(): Parse from bytes"]
            TRIM["trim(): Fit to size limit"]
            MERGE["can_be_merged(): NACK merging"]
        end
    end
    
    STATUS_PDU --> ACK_SN
    STATUS_PDU --> NACKS
    NACKS --> NACK_STRUCT
    STATUS_PDU --> PACK
    STATUS_PDU --> UNPACK
    STATUS_PDU --> TRIM
    STATUS_PDU --> MERGE
```

Sources: [lib/rlc/rlc_am_pdu.h:122-186](), [lib/rlc/rlc_am_pdu.h:90-119](), [lib/rlc/rlc_am_pdu.cpp:32-191]()

## SDU Segmentation and Reassembly

### Segmentation Overview

RLC performs segmentation when an SDU cannot fit into a single MAC grant. The segmentation process creates multiple PDU segments, each with appropriate segmentation information (SI) fields.

| Segment Type | SI Field | SO Field | Description |
|--------------|----------|----------|-------------|
| Full SDU | `rlc_si_field::full_sdu` | Not present | Complete SDU in single PDU |
| First segment | `rlc_si_field::first_segment` | Not present | First segment, SO=0 implied |
| Middle segment | `rlc_si_field::middle_segment` | Present | Intermediate segment |
| Last segment | `rlc_si_field::last_segment` | Present | Final segment of SDU |

Sources: [lib/rlc/rlc_am_pdu.h:72-88](), [lib/rlc/rlc_tx_am_entity.cpp:340-402]()

### AM Segmentation Process

```mermaid
graph TD
    START["build_new_pdu() called"]
    
    CHECK_WINDOW{"TX window<br/>full?"}
    RETURN_ZERO1["Return 0"]
    
    READ_SDU["Read SDU from sdu_queue<br/>Add to tx_window[tx_next]"]
    
    CHECK_SIZE{"SDU + head_min_size<br/>> grant_len?"}
    
    BUILD_FULL["Create full SDU PDU<br/>SI = full_sdu<br/>Header: head_min_size"]
    
    BUILD_FIRST["build_first_sdu_segment()<br/>SI = first_segment<br/>Header: head_min_size<br/>Set sn_under_segmentation"]
    
    UPDATE_SO["Update sdu_info.next_so<br/>Track segmentation progress"]
    
    CONT_SEG["build_continued_sdu_segment()<br/>Called on next pull_pdu()"]
    
    DETERMINE_SI{"Remaining<br/>bytes fit?"}
    
    MIDDLE["SI = middle_segment<br/>Header: head_max_size (with SO)"]
    
    LAST["SI = last_segment<br/>Header: head_max_size (with SO)<br/>Clear sn_under_segmentation<br/>Increment tx_next"]
    
    WRITE_HEADER["Write rlc_am_pdu_header<br/>Pack to PDU buffer"]
    
    COPY_PAYLOAD["copy_segments()<br/>Copy payload bytes"]
    
    RETURN_PDU["Return PDU length"]
    
    START --> CHECK_WINDOW
    CHECK_WINDOW -->|Yes| RETURN_ZERO1
    CHECK_WINDOW -->|No| READ_SDU
    
    READ_SDU --> CHECK_SIZE
    CHECK_SIZE -->|No| BUILD_FULL
    CHECK_SIZE -->|Yes| BUILD_FIRST
    
    BUILD_FULL --> WRITE_HEADER
    BUILD_FIRST --> UPDATE_SO
    UPDATE_SO --> CONT_SEG
    
    CONT_SEG --> DETERMINE_SI
    DETERMINE_SI -->|No| MIDDLE
    DETERMINE_SI -->|Yes| LAST
    
    MIDDLE --> UPDATE_SO
    LAST --> WRITE_HEADER
    WRITE_HEADER --> COPY_PAYLOAD
    COPY_PAYLOAD --> RETURN_PDU
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:243-338](), [lib/rlc/rlc_tx_am_entity.cpp:340-402](), [lib/rlc/rlc_tx_am_entity.cpp:404-501]()

### UM Segmentation

UM mode uses a simpler segmentation approach without ARQ state tracking:

```mermaid
graph LR
    SDU["SDU in sdu member"]
    
    subgraph "UM TX State"
        TX_NEXT["tx_next<br/>Current SN"]
        NEXT_SO["next_so<br/>Segment offset"]
    end
    
    GET_SI["get_si_and_expected_header_size()<br/>Determine SI and header length"]
    
    WRITE_HDR["rlc_um_write_data_pdu_header()<br/>Pack header with SN and SO"]
    
    COPY["copy_segments()<br/>Copy payload from sdu.buf[next_so]"]
    
    UPDATE{"Last<br/>segment?"}
    
    INC_SN["Increment tx_next<br/>Reset next_so = 0"]
    
    INC_SO["Increment next_so"]
    
    SDU --> GET_SI
    TX_NEXT --> GET_SI
    NEXT_SO --> GET_SI
    
    GET_SI --> WRITE_HDR
    WRITE_HDR --> COPY
    COPY --> UPDATE
    UPDATE -->|Yes| INC_SN
    UPDATE -->|No| INC_SO
```

Sources: [lib/rlc/rlc_tx_um_entity.cpp:118-252](), [lib/rlc/rlc_tx_um_entity.cpp:254-292]()

### Reassembly in AM RX

The receiver reassembles segmented SDUs by buffering segments and tracking completion:

```mermaid
graph TD
    RX_PDU["handle_pdu() receives PDU"]
    
    READ_HDR["rlc_am_read_data_pdu_header()<br/>Parse header"]
    
    CHECK_SI{"SI field?"}
    
    FULL["handle_full_data_sdu()<br/>Store complete SDU"]
    
    SEGMENT["handle_segment_data_sdu()<br/>Store segment in rx_window[sn]"]
    
    STORE["store_segment()<br/>Insert into segment_set_t<br/>Handle overlaps"]
    
    UPDATE_INV["update_segment_inventory()<br/>Check if fully received"]
    
    REASSEMBLE{"All segments<br/>received?"}
    
    BUILD_SDU["reassemble_sdu()<br/>Chain all segments<br/>Create byte_buffer_chain"]
    
    DELIVER["upper_dn.on_new_sdu()<br/>Deliver to PDCP"]
    
    UPDATE_STATE["Update rx_next<br/>Update rx_highest_status<br/>Manage reassembly timer"]
    
    RX_PDU --> READ_HDR
    READ_HDR --> CHECK_SI
    CHECK_SI -->|full_sdu| FULL
    CHECK_SI -->|segment| SEGMENT
    
    SEGMENT --> STORE
    STORE --> UPDATE_INV
    UPDATE_INV --> REASSEMBLE
    
    REASSEMBLE -->|Yes| BUILD_SDU
    REASSEMBLE -->|No| UPDATE_STATE
    
    BUILD_SDU --> DELIVER
    FULL --> DELIVER
    DELIVER --> UPDATE_STATE
```

Sources: [lib/rlc/rlc_rx_am_entity.cpp:126-336](), [lib/rlc/rlc_rx_am_entity.cpp:338-360](), [lib/rlc/rlc_rx_am_entity.cpp:362-391](), [lib/rlc/rlc_rx_am_entity.cpp:508-548]()

## Automatic Repeat Request (ARQ)

### ARQ State Variables

The AM mode implements ARQ using state variables defined in TS 38.322:

| Variable | Location | Purpose |
|----------|----------|---------|
| `TX_Next` | TX entity | Next SN to assign to new SDU |
| `TX_Next_Ack` | TX entity | Lower edge of TX window (oldest unacknowledged SN) |
| `POLL_SN` | TX entity | SN when poll was last set |
| `RX_Next` | RX entity | Next in-sequence expected SN (lower edge of RX window) |
| `RX_Next_Highest` | RX entity | SN following highest received SN (upper edge of RX window) |
| `RX_Highest_Status` | RX entity | Highest SN that can be indicated in status PDU |

Sources: [lib/rlc/rlc_tx_am_entity.h:67-96](), [lib/rlc/rlc_rx_am_entity.h:64-86]()

### Retransmission Management

```mermaid
graph TD
    subgraph "Retransmission Triggering"
        STATUS["Receive STATUS PDU"]
        
        PARSE["handle_status_pdu()<br/>Parse ACK_SN and NACKs"]
        
        VALIDATE["Validate SN ranges<br/>Check against TX window"]
        
        PROCESS_ACK["Process ACKs<br/>Remove tx_window[sn]<br/>Update tx_next_ack<br/>Notify PDCP on_delivered_sdu()"]
        
        CLEAR_RETX["Clear old retx_queue<br/>Decrement retx_count"]
        
        PROCESS_NACK["Process each NACK<br/>handle_nack()"]
        
        CREATE_RETX["Create rlc_tx_amd_retx<br/>sn, so, length"]
        
        QUEUE_RETX["retx_queue.try_push(retx)"]
        
        INC_RETX["increment_retx_count(sn)<br/>Track retx attempts"]
        
        CHECK_MAX{"retx_count >=<br/>max_retx_thresh?"}
        
        NOTIFY_FAIL["upper_cn.on_max_retx()<br/>Protocol failure"]
        
        UPDATE_BUF["update_mac_buffer_state()<br/>Notify MAC"]
    end
    
    STATUS --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> PROCESS_ACK
    PROCESS_ACK --> CLEAR_RETX
    CLEAR_RETX --> PROCESS_NACK
    PROCESS_NACK --> CREATE_RETX
    CREATE_RETX --> QUEUE_RETX
    QUEUE_RETX --> INC_RETX
    INC_RETX --> CHECK_MAX
    CHECK_MAX -->|Yes| NOTIFY_FAIL
    CHECK_MAX -->|No| UPDATE_BUF
    NOTIFY_FAIL --> UPDATE_BUF
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:643-846](), [lib/rlc/rlc_tx_am_entity.cpp:853-947]()

### Retransmission PDU Building

```mermaid
graph TD
    START["build_retx_pdu() called"]
    
    GET_RETX["Get retx = retx_queue.front()"]
    
    GET_SDU["Get sdu_info = tx_window[retx.sn]"]
    
    CHECK_BOUNDS{"retx.so + retx.length<br/>< sdu.length?"}
    
    CALC_HDR["get_retx_expected_hdr_len()<br/>head_min_size if SO=0<br/>head_max_size if SO>0"]
    
    CHECK_SPACE{"grant_len ><br/>expected_hdr_len?"}
    
    CALC_PAYLOAD["retx_payload_len = min(<br/>retx.length,<br/>grant_len - hdr_len)"]
    
    DETERMINE_SI["Determine SI field<br/>Based on SO and completion"]
    
    UPDATE_QUEUE{"Complete<br/>RETX?"}
    
    POP["retx_queue.pop()"]
    
    UPDATE["Update retx_queue.front()<br/>Adjust SO and length"]
    
    BUILD_HDR["Build rlc_am_pdu_header<br/>Set P bit via get_polling_bit()"]
    
    COPY["copy_segments()<br/>from sdu_info.sdu"]
    
    METRICS["metrics_low.metrics_add_retx_pdus()"]
    
    RETURN["Return PDU length"]
    
    RETURN_ZERO["Return 0"]
    
    START --> GET_RETX
    GET_RETX --> GET_SDU
    GET_SDU --> CHECK_BOUNDS
    CHECK_BOUNDS -->|No| RETURN_ZERO
    CHECK_BOUNDS -->|Yes| CALC_HDR
    CALC_HDR --> CHECK_SPACE
    CHECK_SPACE -->|No| RETURN_ZERO
    CHECK_SPACE -->|Yes| CALC_PAYLOAD
    CALC_PAYLOAD --> DETERMINE_SI
    DETERMINE_SI --> UPDATE_QUEUE
    UPDATE_QUEUE -->|Yes| POP
    UPDATE_QUEUE -->|No| UPDATE
    POP --> BUILD_HDR
    UPDATE --> BUILD_HDR
    BUILD_HDR --> COPY
    COPY --> METRICS
    METRICS --> RETURN
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:503-641]()

## Status Reporting

### Status PDU Generation

The RX entity generates status reports to inform the TX entity about received and missing PDUs:

```mermaid
graph TD
    TRIGGER["Status report trigger<br/>Poll bit or timer expiry"]
    
    REFRESH["refresh_status_report()<br/>Build status PDU"]
    
    INIT["status_owned_by_writer->reset()<br/>Clear NACK list"]
    
    LOOP["For SN in [rx_next, rx_highest_status)"]
    
    CHECK{"rx_window[sn]<br/>fully_received?"}
    
    SKIP["Continue to next SN"]
    
    NO_SEGMENT{"No segments<br/>received?"}
    
    NACK_FULL["Add NACK for full SDU<br/>has_so = false"]
    
    FIND_GAPS["Iterate segments<br/>Find gaps in SO range"]
    
    NACK_SEGMENT["Add NACK with SO<br/>so_start, so_end"]
    
    SET_ACK["Set status->ack_sn = stop_sn"]
    
    STORE["store_status_report()<br/>Atomic exchange to status_for_exchange"]
    
    SIZE["Update status_report_size"]
    
    TRIGGER --> REFRESH
    REFRESH --> INIT
    INIT --> LOOP
    LOOP --> CHECK
    CHECK -->|Yes| SKIP
    CHECK -->|No| NO_SEGMENT
    NO_SEGMENT -->|Yes| NACK_FULL
    NO_SEGMENT -->|No| FIND_GAPS
    FIND_GAPS --> NACK_SEGMENT
    NACK_FULL --> LOOP
    NACK_SEGMENT --> LOOP
    LOOP -->|Done| SET_ACK
    SET_ACK --> STORE
    STORE --> SIZE
```

Sources: [lib/rlc/rlc_rx_am_entity.cpp:550-640](), [lib/rlc/rlc_rx_am_entity.cpp:642-648]()

### Status PDU Retrieval by TX Entity

The TX entity retrieves the status PDU from RX entity through lock-free exchange:

```mermaid
graph LR
    subgraph "RX Entity"
        WRITER["status_owned_by_writer<br/>Actively building"]
        EXCHANGE["status_for_exchange<br/>std::atomic<ptr>"]
        READER["status_owned_by_reader<br/>Ready for TX"]
    end
    
    subgraph "TX Entity"
        CHECK["status_provider-><br/>status_report_required()"]
        GET["status_provider-><br/>get_status_pdu()"]
        PACK["status.pack(rlc_pdu_buf)"]
    end
    
    WRITER -->|store_status_report| EXCHANGE
    EXCHANGE -->|get_status_pdu| READER
    READER --> GET
    GET --> PACK
```

Sources: [lib/rlc/rlc_rx_am_entity.h:119-131](), [lib/rlc/rlc_rx_am_entity.cpp:650-661](), [lib/rlc/rlc_tx_am_entity.cpp:160-197]()

### Polling Mechanism

The TX entity sets the polling bit (P=1) to request status reports from the peer:

```mermaid
graph TD
    START["get_polling_bit(sn, is_retx, payload_size)"]
    
    CHECK_WINDOW{"TX window<br/>full?"}
    
    CHECK_RETX{"Retransmissions<br/>pending?"}
    
    CHECK_PDU_COUNT{"pdu_without_poll >=<br/>poll_pdu?"}
    
    CHECK_BYTE_COUNT{"byte_without_poll >=<br/>poll_byte?"}
    
    SET_POLL["Set poll_sn = sn<br/>Reset counters<br/>Start t-PollRetransmit<br/>Return P=1"]
    
    NO_POLL["Increment counters<br/>Return P=0"]
    
    START --> CHECK_WINDOW
    CHECK_WINDOW -->|Yes| SET_POLL
    CHECK_WINDOW -->|No| CHECK_RETX
    CHECK_RETX -->|Yes| SET_POLL
    CHECK_RETX -->|No| CHECK_PDU_COUNT
    CHECK_PDU_COUNT -->|Yes| SET_POLL
    CHECK_PDU_COUNT -->|No| CHECK_BYTE_COUNT
    CHECK_BYTE_COUNT -->|Yes| SET_POLL
    CHECK_BYTE_COUNT -->|No| NO_POLL
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:949-1023]()

### Timer t-PollRetransmit

```mermaid
graph TD
    START["poll_retransmit_timer expires"]
    
    CHECK_STATE{"TX state<br/>valid?"}
    
    CHECK_WINDOW{"tx_window has<br/>poll_sn?"}
    
    RETX["Add poll_sn to retx_queue"]
    
    INCREMENT{"poll_sn + 1 in<br/>tx_window?"}
    
    NEXT["Add poll_sn + 1 to retx_queue"]
    
    UPDATE["update_mac_buffer_state()"]
    
    IGNORE["Ignore timer"]
    
    START --> CHECK_STATE
    CHECK_STATE -->|No| IGNORE
    CHECK_STATE -->|Yes| CHECK_WINDOW
    CHECK_WINDOW -->|Yes| RETX
    CHECK_WINDOW -->|No| INCREMENT
    RETX --> UPDATE
    INCREMENT -->|Yes| NEXT
    INCREMENT -->|No| UPDATE
    NEXT --> UPDATE
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:1025-1067]()

## HARQ Interaction

RLC interacts with the MAC layer's Hybrid ARQ (HARQ) mechanism through feedback processing and buffer state management.

### CRC Indication Processing

When MAC receives a NACK from the physical layer (HARQ failure), it does not directly notify RLC. Instead:

1. MAC's HARQ process handles retransmissions at the physical layer
2. If HARQ max retransmissions are exceeded, the MAC discards the TB
3. RLC detects the loss through:
   - Missing sequence numbers at the receiver
   - Status reports (NACKs) from the peer RLC entity
   - Reassembly timer expiry

```mermaid
graph TD
    subgraph "MAC Layer"
        HARQ_TX["HARQ TX Process<br/>MAC retransmits TB"]
        HARQ_RX["HARQ RX Process<br/>Receives CRC indication"]
        CRC_OK["CRC OK"]
        CRC_FAIL["CRC FAIL"]
        HARQ_RETX["HARQ Retransmission"]
        MAX_HARQ{"Max HARQ<br/>retx reached?"}
        DISCARD["Discard TB"]
    end
    
    subgraph "RLC TX"
        TX_PDU["RLC PDU in tx_window"]
        WAIT["Wait for status report"]
        RX_STATUS["Receive STATUS PDU"]
        NACK_DETECT["Detect NACK for SN"]
        RLC_RETX["Add to retx_queue"]
    end
    
    subgraph "RLC RX"
        MISSING["Missing SN detected"]
        TIMER["t-Reassembly expires"]
        GEN_STATUS["Generate STATUS PDU<br/>with NACK"]
    end
    
    HARQ_RX --> CRC_OK
    HARQ_RX --> CRC_FAIL
    CRC_FAIL --> HARQ_RETX
    HARQ_RETX --> MAX_HARQ
    MAX_HARQ -->|No| HARQ_TX
    MAX_HARQ -->|Yes| DISCARD
    
    DISCARD -.->|Loss| MISSING
    MISSING --> TIMER
    TIMER --> GEN_STATUS
    GEN_STATUS -.->|Status PDU| RX_STATUS
    
    TX_PDU --> WAIT
    WAIT --> RX_STATUS
    RX_STATUS --> NACK_DETECT
    NACK_DETECT --> RLC_RETX
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:643-846](), [lib/rlc/rlc_rx_am_entity.cpp:283-336]()

### Buffer State Reporting

RLC reports buffer state to MAC to request transmission opportunities:

```mermaid
graph LR
    subgraph "RLC TX Entity"
        CHANGE["SDU arrival or<br/>status report processed"]
        
        DEFER["handle_changed_buffer_state()<br/>Defer to pcell_executor"]
        
        CALC["get_buffer_state()<br/>Calculate pending bytes"]
        
        NOTIFY["lower_dn.on_buffer_state_update()"]
    end
    
    subgraph "Buffer State Calculation"
        SDU_BYTES["sdu_queue bytes"]
        TX_WIN_BYTES["Bytes in tx_window<br/>not yet transmitted"]
        RETX_BYTES["Bytes in retx_queue"]
        STATUS_BYTES["Status PDU size if required"]
        TOTAL["pending_bytes = sum"]
    end
    
    subgraph "MAC Scheduler"
        RECEIVE["Receive buffer state"]
        ALLOCATE["Allocate grant<br/>in ue_cell_grid_allocator"]
        PULL["Call rlc->pull_pdu()"]
    end
    
    CHANGE --> DEFER
    DEFER --> CALC
    CALC --> SDU_BYTES
    CALC --> TX_WIN_BYTES
    CALC --> RETX_BYTES
    CALC --> STATUS_BYTES
    SDU_BYTES --> TOTAL
    TX_WIN_BYTES --> TOTAL
    RETX_BYTES --> TOTAL
    STATUS_BYTES --> TOTAL
    TOTAL --> NOTIFY
    NOTIFY --> RECEIVE
    RECEIVE --> ALLOCATE
    ALLOCATE --> PULL
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:1215-1283](), [lib/rlc/rlc_tx_um_entity.cpp:294-351]()

### PDU Priority in TX

When MAC grants a transmission opportunity, RLC prioritizes PDUs in the following order:

1. **Status PDU** (if `status_report_required()` returns true)
2. **Retransmission PDU** (from `retx_queue`)
3. **Continued segmentation** (if `sn_under_segmentation != INVALID_RLC_SN`)
4. **New SDU** (from `sdu_queue`)

This ensures that control information and recovery mechanisms take precedence over new data transmission.

Sources: [lib/rlc/rlc_tx_am_entity.cpp:145-241]()

## Key RLC Workflows

### AM TX PDU Generation Flow

```mermaid
graph TD
    START["pull_pdu() called by MAC"]
    
    CHECK_STATUS{"Status report<br/>required?"}
    BUILD_STATUS["Build and send<br/>status PDU"]
    
    CHECK_RETX{"Retransmissions<br/>pending?"}
    BUILD_RETX["build_retx_pdu()<br/>Create retransmission"]
    
    CHECK_SEGMENT{"SDU under<br/>segmentation?"}
    BUILD_SEGMENT["build_continued_sdu_segment()<br/>Continue segmentation"]
    
    CHECK_SDU{"SDUs available<br/>in queue?"}
    BUILD_NEW["build_new_pdu()<br/>Create new PDU"]
    
    SEGMENT_CHECK{"PDU fits<br/>in grant?"}
    BUILD_FIRST["build_first_sdu_segment()<br/>Start segmentation"]
    
    UPDATE_STATE["Update TX state variables<br/>Handle polling bit<br/>Update metrics"]
    
    RETURN_PDU["Return PDU to MAC"]
    RETURN_ZERO["Return 0 (no data)"]
    
    START --> CHECK_STATUS
    CHECK_STATUS -->|Yes| BUILD_STATUS
    CHECK_STATUS -->|No| CHECK_RETX
    BUILD_STATUS --> RETURN_PDU
    
    CHECK_RETX -->|Yes| BUILD_RETX
    CHECK_RETX -->|No| CHECK_SEGMENT
    BUILD_RETX --> UPDATE_STATE
    
    CHECK_SEGMENT -->|Yes| BUILD_SEGMENT
    CHECK_SEGMENT -->|No| CHECK_SDU
    BUILD_SEGMENT --> UPDATE_STATE
    
    CHECK_SDU -->|Yes| BUILD_NEW
    CHECK_SDU -->|No| RETURN_ZERO
    
    BUILD_NEW --> SEGMENT_CHECK
    SEGMENT_CHECK -->|Yes| UPDATE_STATE
    SEGMENT_CHECK -->|No| BUILD_FIRST
    BUILD_FIRST --> UPDATE_STATE
    
    UPDATE_STATE --> RETURN_PDU
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:146-242](), [lib/rlc/rlc_tx_am_entity.cpp:244-339](), [lib/rlc/rlc_tx_am_entity.cpp:341-402]()

### AM Status Report Processing

```mermaid
graph TD
    RX_STATUS["handle_status_pdu()<br/>Receive status from peer"]
    
    VALIDATE["Validate ACK_SN<br/>Check NACK SNs<br/>Verify window bounds"]
    
    STOP_TIMER{"ACK/NACK for<br/>poll_sn received?"}
    STOP_POLL_TIMER["Stop t-PollRetransmit"]
    
    PROCESS_ACKS["Process ACKs<br/>Remove from TX window<br/>Update tx_next_ack<br/>Notify upper layers"]
    
    CLEAR_RETX["Clear existing<br/>retransmission queue"]
    
    PROCESS_NACKS["Process NACKs<br/>Add to retx_queue<br/>Handle NACK ranges<br/>Increment retx_count"]
    
    CHECK_MAX_RETX{"Max retransmissions<br/>reached?"}
    NOTIFY_MAX_RETX["Notify upper layers<br/>on_max_retx()"]
    
    UPDATE_BUFFER["Update buffer state<br/>Notify MAC layer"]
    
    RECYCLE["Recycle PDU buffers<br/>in UE executor"]
    
    RX_STATUS --> VALIDATE
    VALIDATE --> STOP_TIMER
    STOP_TIMER -->|Yes| STOP_POLL_TIMER
    STOP_TIMER -->|No| PROCESS_ACKS
    STOP_POLL_TIMER --> PROCESS_ACKS
    
    PROCESS_ACKS --> CLEAR_RETX
    CLEAR_RETX --> PROCESS_NACKS
    PROCESS_NACKS --> CHECK_MAX_RETX
    CHECK_MAX_RETX -->|Yes| NOTIFY_MAX_RETX
    CHECK_MAX_RETX -->|No| UPDATE_BUFFER
    NOTIFY_MAX_RETX --> UPDATE_BUFFER
    UPDATE_BUFFER --> RECYCLE
```

Sources: [lib/rlc/rlc_tx_am_entity.cpp:644-847](), [lib/rlc/rlc_tx_am_entity.cpp:854-947]()

## Integration and Interfaces

### Upper Layer Integration (PDCP)

The RLC layer provides the following interfaces to PDCP:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `rlc_tx_upper_layer_data_interface` | SDU transmission | `handle_sdu()`, `discard_sdu()` |
| `rlc_tx_upper_layer_data_notifier` | TX notifications | `on_transmitted_sdu()`, `on_delivered_sdu()` |
| `rlc_rx_upper_layer_data_notifier` | RX notifications | `on_new_sdu()` |

Sources: [include/srsran/rlc/rlc_tx.h:139-161](), [include/srsran/rlc/rlc_tx.h:77-137](), [lib/rlc/rlc_base_entity.h:77-79]()

### Lower Layer Integration (MAC) 

The RLC layer provides the following interfaces to MAC:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `rlc_tx_lower_layer_interface` | PDU generation | `pull_pdu()`, `get_buffer_state()` |
| `rlc_tx_lower_layer_notifier` | Buffer state updates | `on_buffer_state_update()` |
| `rlc_rx_lower_layer_interface` | PDU reception | `handle_pdu()` |

### Task Executor Integration

RLC entities use separate executors for different processing contexts:

- **`pcell_executor`**: Real-time critical path (PDU generation, timers)
- **`ue_executor`**: Non-critical path (metrics, cleanup, upper layer notifications)

Sources: [lib/rlc/rlc_tx_entity.h:43-83](), [lib/rlc/rlc_tx_am_entity.cpp:44-55](), [lib/rlc/rlc_rx_am_entity.cpp:146-147]()

---

# Page: Data Plane Tunneling

# Data Plane Tunneling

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



## Purpose and Scope

This page documents the data plane tunneling mechanisms in the CU-UP, covering GTP-U tunneling on the N3 interface (toward the 5G Core UPF) and F1-U tunneling on the F1 user plane interface (toward the DU). The material includes TEID allocation, packet demultiplexing strategies, and the adapter pattern used to connect protocol layers.

For PDU session lifecycle management and DRB setup procedures, see [PDU Session Management](#4.2). For PDCP layer details, see [PDCP Layer](#4.3).

## Architecture Overview

The CU-UP implements two primary data plane tunnels: GTP-U tunnels on the N3 interface connecting to the 5G Core UPF, and F1-U tunnels connecting to the DU. Each PDU session has one GTP-U tunnel on N3 and one or more F1-U tunnels (one per DRB). Both tunnel types use GTP-U encapsulation and TEID-based demultiplexing.

```mermaid
graph TB
    subgraph "5G Core UPF"
        UPF["UPF<br/>IP: peer_addr<br/>TEID: peer_teid"]
    end
    
    subgraph "CU-UP N3 Interface"
        NGTPU["gtpu_tunnel_ngu<br/>(per PDU session)"]
        NGU_DEMUX["gtpu_demux<br/>TEID-based routing"]
        NGU_GW["gtpu_tnl_pdu_session<br/>(UDP gateway)"]
        N3_TEID_POOL["n3_teid_allocator<br/>(gtpu_teid_pool)"]
    end
    
    subgraph "PDU Session"
        SDAP["sdap_entity"]
        PDCP1["pdcp_entity<br/>(DRB 1)"]
        PDCP2["pdcp_entity<br/>(DRB 2)"]
    end
    
    subgraph "CU-UP F1-U Interface"
        F1U_GW["f1u_cu_up_gateway"]
        F1U1["f1u_bearer<br/>(DRB 1)"]
        F1U2["f1u_bearer<br/>(DRB 2)"]
        F1U_TEID_POOL["f1u_teid_allocator<br/>(gtpu_teid_pool)"]
    end
    
    subgraph "DU"
        DU_RLC["RLC/MAC<br/>IP: f1u_bind_addr<br/>TEID: f1u_ul_teid"]
    end
    
    UPF -->|"DL: GTP-U/UDP<br/>dst TEID=local_teid"| NGU_GW
    NGU_GW --> NGU_DEMUX
    NGU_DEMUX -->|"Lookup local_teid"| NGTPU
    NGTPU --> SDAP
    
    SDAP --> PDCP1
    SDAP --> PDCP2
    
    PDCP1 --> F1U1
    PDCP2 --> F1U2
    
    F1U1 --> F1U_GW
    F1U2 --> F1U_GW
    F1U_GW -->|"DL: GTP-U/UDP<br/>dst TEID=f1u_dl_teid"| DU_RLC
    
    DU_RLC -->|"UL: GTP-U/UDP<br/>dst TEID=f1u_ul_teid"| F1U_GW
    F1U_GW -->|"Demux by TEID"| F1U1
    F1U_GW -->|"Demux by TEID"| F1U2
    
    F1U1 --> PDCP1
    F1U2 --> PDCP2
    
    PDCP1 --> SDAP
    PDCP2 --> SDAP
    SDAP --> NGTPU
    NGTPU --> NGU_GW
    NGU_GW -->|"UL: GTP-U/UDP<br/>dst TEID=peer_teid"| UPF
    
    N3_TEID_POOL -.allocates.-> NGTPU
    F1U_TEID_POOL -.allocates.-> F1U1
    F1U_TEID_POOL -.allocates.-> F1U2
```

**GTP-U Tunneling on N3 Interface**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:104-169](), [lib/cu_up/cu_up_impl.cpp:88-130]()

## GTP-U N3 Tunnel Setup

Each PDU session establishes a single GTP-U tunnel on the N3 interface connecting the CU-UP to the 5G Core UPF. The tunnel setup process allocates a local TEID, creates the tunnel entity, registers it with the demultiplexer, and advertises the tunnel endpoint to the UPF via E1AP.

### N3 Tunnel Creation Flow

```mermaid
sequenceDiagram
    participant PSM as pdu_session_manager_impl
    participant N3POOL as n3_teid_allocator
    participant FACTORY as gtpu_tunnel_ngu_factory
    participant DEMUX as gtpu_demux
    participant SESSION as pdu_session
    participant E1AP as E1AP (to CU-CP)
    
    PSM->>N3POOL: request_teid()
    N3POOL-->>PSM: local_teid
    
    PSM->>FACTORY: create_gtpu_tunnel_ngu(msg)
    Note over FACTORY: msg.cfg.rx.local_teid = local_teid<br/>msg.cfg.tx.peer_teid = ul_tunnel_info.gtp_teid<br/>msg.cfg.tx.peer_addr = ul_tunnel_info.tp_address
    FACTORY-->>PSM: gtpu_tunnel_ngu
    
    PSM->>DEMUX: add_tunnel(local_teid, executor, rx_interface)
    DEMUX-->>PSM: dispatch_queue
    
    PSM->>SESSION: Store tunnel + dispatch_queue
    
    PSM->>E1AP: Return gtp_tunnel(n3_bind_addr, local_teid)
    Note over E1AP: Advertises in Bearer Context Setup Response
```

**N3 Tunnel Creation Sequence**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:104-169]()

### N3 TEID Allocation

The N3 TEID allocator (`gtpu_teid_pool`) manages a pool of available TEIDs for incoming N3 traffic. TEIDs are allocated during PDU session setup and released during session teardown.

| Component | Type | Purpose |
|-----------|------|---------|
| `n3_teid_allocator` | `gtpu_teid_pool` | Manages available TEIDs for N3 interface |
| Local TEID | `gtpu_teid_t` | Identifies incoming GTP-U tunnel at CU-UP |
| Peer TEID | `gtpu_teid_t` | UPF's TEID for outgoing traffic |
| Bind Address | `std::string` | CU-UP's IP address on N3 interface |

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:105-110](), [lib/cu_up/cu_up_impl.cpp:128-130]()

### GTP-U Tunnel Configuration

The `gtpu_tunnel_ngu_creation_message` structure configures both TX (uplink to UPF) and RX (downlink from UPF) parameters:

**TX Configuration (Uplink)**
- `peer_teid`: UPF's TEID from E1AP signaling
- `peer_addr`: UPF's IP address
- `peer_port`: UPF's UDP port (configurable via `n3_config.upf_port`)

**RX Configuration (Downlink)**
- `local_teid`: Allocated by `n3_teid_allocator`
- `ue_ambr_limiter`: Token bucket for UE aggregate maximum bit rate enforcement
- `t_reordering`: GTP-U reordering timer from `n3_config.gtpu_reordering_timer`
- `warn_on_drop`: Whether to log warnings on dropped packets

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:138-153]()

### Adapter Connections for N3

The GTP-U tunnel on N3 connects to SDAP and the UDP network gateway through adapters:

```mermaid
graph LR
    SDAP["sdap_entity"]
    SDAP_GTPU["sdap_to_gtpu_adapter"]
    GTPU["gtpu_tunnel_ngu"]
    GTPU_SDAP["gtpu_to_sdap_adapter"]
    GTPU_UDP["gtpu_to_udp_adapter"]
    NGU_GW["gtpu_tnl_pdu_session"]
    
    SDAP -->|"DL SDUs"| SDAP_GTPU
    SDAP_GTPU -->|"get_tx_lower_layer_interface()"| GTPU
    
    GTPU -->|"UL SDUs"| GTPU_SDAP
    GTPU_SDAP -->|"get_sdap_tx_sdu_handler()"| SDAP
    
    GTPU -->|"DL PDUs"| GTPU_UDP
    GTPU_UDP -->|"network_gateway"| NGU_GW
```

**N3 Adapter Pattern**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:155-158](), [lib/cu_up/pdu_session.h:74-98]()

## F1-U Tunnel Setup

Each DRB establishes a separate F1-U tunnel between the CU-UP and DU. Unlike N3 where each PDU session has one tunnel, F1-U operates at the DRB granularity, allowing independent QoS handling per radio bearer.

### F1-U Bearer Creation Flow

```mermaid
sequenceDiagram
    participant PSM as pdu_session_manager_impl
    participant F1U_POOL as f1u_teid_allocator
    participant F1U_GW as f1u_cu_up_gateway
    participant F1U_FACTORY as f1u_bearer_factory
    participant DRB as drb_context
    participant PDCP as pdcp_entity
    
    PSM->>F1U_POOL: request_teid()
    F1U_POOL-->>PSM: f1u_ul_teid
    
    PSM->>F1U_GW: create_cu_bearer(ue_index, snssai, drb_id, five_qi, f1u_cfg, f1u_ul_teid, adapter, executor)
    F1U_GW-->>PSM: f1u_gw_bearer
    
    PSM->>F1U_GW: get_bind_address()
    F1U_GW-->>PSM: bind_addr
    
    PSM->>F1U_FACTORY: create_f1u_bearer(ue_index, drb_id, f1u_ul_tunnel_addr, f1u_cfg, f1u_gw_bearer, adapters, timers, executors)
    F1U_FACTORY-->>PSM: f1u_bearer
    
    PSM->>DRB: Connect f1u_to_pdcp_adapter
    PSM->>DRB: Connect pdcp_to_f1u_adapter
    
    PSM->>PDCP: get_rx_lower_interface()
    PSM->>PDCP: get_tx_lower_interface()
    
    Note over PSM,PDCP: F1-U tunnel fully connected to PDCP
```

**F1-U Bearer Creation Sequence**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:344-394]()

### F1-U TEID Allocation

The F1-U TEID allocator manages TEIDs for uplink traffic from the DU. Each DRB receives a unique TEID.

| Component | Description |
|-----------|-------------|
| `f1u_teid_allocator` | Pool managing F1-U TEIDs |
| `f1u_ul_teid` | Local TEID for UL traffic from DU |
| `f1u_dl_teid` | DU's TEID for DL traffic (attached via modification) |
| `f1u_gw_bearer` | Gateway bearer providing UDP send/receive |

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:347-352](), [lib/cu_up/drb_context.h:38-72]()

### F1-U Tunnel Modification

F1-U tunnels support modification operations to update the DL TEID when the DU provides new tunnel information or during handover:

```mermaid
graph TB
    START["Bearer Modification Request"]
    CHECK_NEW_UL{"new_ul_tnl_info_required?"}
    ALLOC["Allocate new f1u_ul_teid"]
    CREATE_GW["Create new f1u_gw_bearer"]
    CREATE_F1U["Create new f1u_bearer"]
    CONNECT["Connect adapters"]
    RELEASE["Release old f1u_ul_teid"]
    ATTACH{"DL params provided?"}
    ATTACH_DL["f1u_gw.attach_dl_teid()"]
    CONNECT_PDCP["Connect pdcp_to_f1u_adapter"]
    END["Modification Complete"]
    
    START --> CHECK_NEW_UL
    CHECK_NEW_UL -->|Yes| ALLOC
    ALLOC --> CREATE_GW
    CREATE_GW --> CREATE_F1U
    CREATE_F1U --> CONNECT
    CONNECT --> RELEASE
    
    CHECK_NEW_UL -->|No| ATTACH
    RELEASE --> ATTACH
    
    ATTACH -->|Yes| ATTACH_DL
    ATTACH_DL --> CONNECT_PDCP
    ATTACH -->|No| END
    CONNECT_PDCP --> END
```

**F1-U Modification Flow**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:452-534]()

### F1-U Configuration Parameters

The `f1u_config` structure contains QoS-specific parameters for the F1-U tunnel:

```cpp
struct f1u_config {
  std::chrono::milliseconds t_notify;     // Notification timer
  uint32_t                  warn_on_drop; // Drop warning threshold
};
```

These parameters are retrieved from the QoS configuration map (`qos_cfg`) based on the 5QI of the DRB.

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:345-346]()

## TEID Management Architecture

The CU-UP maintains two separate TEID allocation pools: one for N3 tunnels and one for F1-U tunnels. Both use the `gtpu_teid_pool` interface but manage independent TEID spaces.

### TEID Pool Initialization

```mermaid
graph TB
    subgraph "CU-UP Initialization"
        CUUP["cu_up constructor"]
        N3_CFG["N3 Allocator Config<br/>max_nof_teids = MAX_NOF_UES × MAX_NOF_PDU_SESSIONS"]
        F1U_CFG["F1-U Allocator Config<br/>max_nof_teids = MAX_NOF_UES × MAX_NOF_PDU_SESSIONS"]
        N3_ALLOC["n3_teid_allocator<br/>(gtpu_teid_pool)"]
        F1U_ALLOC["f1u_teid_allocator<br/>(gtpu_teid_pool)"]
    end
    
    CUUP --> N3_CFG
    CUUP --> F1U_CFG
    N3_CFG --> N3_ALLOC
    F1U_CFG --> F1U_ALLOC
    
    N3_ALLOC -.passed to.-> PSM["pdu_session_manager_impl"]
    F1U_ALLOC -.passed to.-> PSM
```

**TEID Pool Initialization**

Sources: [lib/cu_up/cu_up_impl.cpp:128-135]()

### TEID Lifecycle

| Operation | N3 TEID | F1-U TEID |
|-----------|---------|-----------|
| **Allocation** | PDU session setup | DRB setup |
| **Usage** | Identify incoming DL packets from UPF | Identify incoming UL packets from DU |
| **Storage** | `pdu_session.local_teid` | `drb_context.f1u_ul_teid` |
| **Release** | PDU session removal | DRB removal |
| **Demux Registration** | `gtpu_rx_demux.add_tunnel()` | `f1u_gw.create_cu_bearer()` |
| **Demux Deregistration** | `gtpu_rx_demux.remove_tunnel()` | Automatic on bearer destruction |

Sources: [lib/cu_up/pdu_session.h:40-72](), [lib/cu_up/drb_context.h:38-46]()

### TEID Allocation Failure Handling

Both N3 and F1-U tunnel creation check for TEID allocation failures:

**N3 TEID Allocation Check:**
```cpp
expected<gtpu_teid_t> local_teid = n3_teid_allocator.request_teid();
if (not local_teid.has_value()) {
  logger.log_warning("Failed to create PDU session. Cause: could not allocate local TEID. {}",
                     session.pdu_session_id);
  return pdu_session_result;
}
```

**F1-U TEID Allocation Check:**
```cpp
expected<gtpu_teid_t> ret = f1u_teid_allocator.request_teid();
if (not ret.has_value()) {
  logger.log_error("Could not allocate ul_teid");
  return drb_result;
}
```

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:105-110](), [lib/cu_up/pdu_session_manager_impl.cpp:347-351]()

## Packet Demultiplexing

Incoming packets must be routed to the correct tunnel based on the destination TEID. The CU-UP implements two demultiplexing mechanisms: one for N3 (GTP-U demux) and one for F1-U (F1-U gateway).

### GTP-U Demux on N3

The `gtpu_demux` component receives all incoming N3 packets from the UDP gateway and routes them based on TEID.

```mermaid
graph TB
    subgraph "Network Layer"
        UDP["UDP Socket<br/>Bind: n3_bind_addr"]
    end
    
    subgraph "GTP-U Demux"
        GW_ADAPTER["network_gateway_data_gtpu_demux_adapter<br/>on_new_pdu()"]
        DEMUX["gtpu_demux<br/>handle_pdu()"]
        TEID_MAP["TEID → Dispatch Queue Map"]
        QUEUE1["dispatch_queue (PDU Session 1)"]
        QUEUE2["dispatch_queue (PDU Session 2)"]
        QUEUEN["dispatch_queue (PDU Session N)"]
    end
    
    subgraph "PDU Sessions"
        GTPU1["gtpu_tunnel_ngu (Session 1)<br/>local_teid = 0x0001"]
        GTPU2["gtpu_tunnel_ngu (Session 2)<br/>local_teid = 0x0002"]
        GTPUN["gtpu_tunnel_ngu (Session N)<br/>local_teid = 0x000N"]
    end
    
    UDP -->|"GTP-U Packet<br/>dst TEID"| GW_ADAPTER
    GW_ADAPTER --> DEMUX
    DEMUX --> TEID_MAP
    TEID_MAP -->|"TEID = 0x0001"| QUEUE1
    TEID_MAP -->|"TEID = 0x0002"| QUEUE2
    TEID_MAP -->|"TEID = 0x000N"| QUEUEN
    QUEUE1 -->|"Execute on UE DL executor"| GTPU1
    QUEUE2 -->|"Execute on UE DL executor"| GTPU2
    QUEUEN -->|"Execute on UE DL executor"| GTPUN
```

**GTP-U Demux Architecture**

Sources: [lib/cu_up/cu_up_impl.cpp:88-110](), [lib/cu_up/adapters/gw_adapters.h:33-54]()

### GTP-U Demux Configuration

The demux is configured during CU-UP initialization with parameters affecting queue behavior:

| Parameter | Configuration Source | Purpose |
|-----------|---------------------|---------|
| `warn_on_drop` | `n3_cfg.warn_on_drop` | Log warnings when packets are dropped |
| `queue_size` | `n3_cfg.gtpu_queue_size` | Size of dispatch queue per TEID |
| `batch_size` | `n3_cfg.gtpu_batch_size` | Batching size for queue processing |
| `test_mode` | `test_mode_cfg.enabled` | Enable test mode special handling |

Sources: [lib/cu_up/cu_up_impl.cpp:88-94]()

### Dispatch Queue and Executor Mapping

Each tunnel registration creates a `gtpu_demux_dispatch_queue` that executes packet processing on a specific executor:

```cpp
expected<std::unique_ptr<gtpu_demux_dispatch_queue>> expected_dispatch_queue =
    gtpu_rx_demux.add_tunnel(new_session->local_teid, 
                            ue_dl_exec, 
                            new_session->gtpu->get_rx_upper_layer_interface());
if (!expected_dispatch_queue) {
  logger.log_error("PDU Session {} cannot be created. TEID {} already exists", 
                   session.pdu_session_id, new_session->local_teid);
  return pdu_session_result;
}
new_session->dispatch_queue = std::move(expected_dispatch_queue.value());
```

The `ue_dl_exec` parameter ensures packets are processed on the UE-specific downlink executor, providing isolation between UEs.

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:161-168]()

### F1-U Gateway Demultiplexing

The F1-U gateway (`f1u_cu_up_gateway`) performs similar demultiplexing for uplink traffic from the DU:

```mermaid
graph TB
    subgraph "F1-U Gateway"
        GW["f1u_cu_up_gateway"]
        BEARER1["f1u_gw_bearer (DRB 1)<br/>ul_teid = 0x0001"]
        BEARER2["f1u_gw_bearer (DRB 2)<br/>ul_teid = 0x0002"]
        BEARERN["f1u_gw_bearer (DRB N)<br/>ul_teid = 0x000N"]
    end
    
    subgraph "F1-U Bearers"
        F1U1["f1u_bearer (DRB 1)"]
        F1U2["f1u_bearer (DRB 2)"]
        F1UN["f1u_bearer (DRB N)"]
    end
    
    subgraph "PDCP Layer"
        PDCP1["pdcp_entity (DRB 1)"]
        PDCP2["pdcp_entity (DRB 2)"]
        PDCPN["pdcp_entity (DRB N)"]
    end
    
    DU["DU RLC/MAC<br/>Sends GTP-U/UDP"] -->|"dst TEID"| GW
    
    GW -->|"ul_teid = 0x0001"| BEARER1
    GW -->|"ul_teid = 0x0002"| BEARER2
    GW -->|"ul_teid = 0x000N"| BEARERN
    
    BEARER1 -->|"f1u_gateway_rx_to_nru_adapter"| F1U1
    BEARER2 -->|"f1u_gateway_rx_to_nru_adapter"| F1U2
    BEARERN -->|"f1u_gateway_rx_to_nru_adapter"| F1UN
    
    F1U1 -->|"f1u_to_pdcp_adapter"| PDCP1
    F1U2 -->|"f1u_to_pdcp_adapter"| PDCP2
    F1UN -->|"f1u_to_pdcp_adapter"| PDCPN
```

**F1-U Gateway Demultiplexing**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:354-361](), [lib/cu_up/pdu_session_manager_impl.cpp:388-394]()

### Echo Request Handling

Both N3 and F1-U support GTP-U echo requests for path management. The CU-UP registers a special echo handler at `GTPU_PATH_MANAGEMENT_TEID`:

```cpp
gtpu_echo_creation_message ngu_echo_msg = {};
ngu_echo_msg.gtpu_pcap                  = dependencies.gtpu_pcap;
ngu_echo_msg.tx_upper                   = &gtpu_gw_adapter;
ngu_echo                                = create_gtpu_echo(ngu_echo_msg);

expected<std::unique_ptr<gtpu_demux_dispatch_queue>> batch_q = 
    ngu_demux->add_tunnel(GTPU_PATH_MANAGEMENT_TEID, 
                         echo_exec_mapper->dl_pdu_executor(), 
                         ngu_echo->get_rx_upper_layer_interface());
```

Sources: [lib/cu_up/cu_up_impl.cpp:100-107]()

## Adapter Pattern for Layer Connectivity

The CU-UP uses adapter classes extensively to decouple protocol layers and enable flexible composition. Each adapter implements the interface expected by one layer and translates calls to another layer.

### N3 Tunnel Adapters

| Adapter Class | Source Interface | Destination Interface | Purpose |
|---------------|------------------|----------------------|---------|
| `sdap_to_gtpu_adapter` | SDAP TX | GTP-U TX lower layer | Forward SDAP SDUs to GTP-U for encapsulation |
| `gtpu_to_sdap_adapter` | GTP-U RX upper layer | SDAP TX SDU handler | Deliver decapsulated IP packets to SDAP |
| `gtpu_to_udp_adapter` | GTP-U TX upper layer | Network gateway | Send GTP-U PDUs to UDP socket |

Sources: [lib/cu_up/pdu_session.h:76-84]()

### F1-U Tunnel Adapters

| Adapter Class | Source Interface | Destination Interface | Purpose |
|---------------|------------------|----------------------|---------|
| `pdcp_to_f1u_adapter` | PDCP TX lower | F1-U TX SDU handler | Forward PDCP PDUs to F1-U tunnel |
| `f1u_to_pdcp_adapter` | F1-U RX/TX PDU handler | PDCP RX/TX lower | Bidirectional connection between F1-U and PDCP |
| `f1u_gateway_rx_to_nru_adapter` | F1-U gateway RX | F1-U bearer RX PDU handler | Connect gateway to NR-U bearer |

Sources: [lib/cu_up/drb_context.h:56-67]()

### Adapter Connection Sequence

The adapter connection sequence ensures all layers are properly wired before traffic flows:

```mermaid
sequenceDiagram
    participant PSM as pdu_session_manager_impl
    participant SESSION as pdu_session
    participant DRB as drb_context
    
    Note over PSM: PDU Session Setup
    PSM->>SESSION: Create SDAP entity
    PSM->>SESSION: Create GTP-U tunnel
    PSM->>SESSION: sdap_to_gtpu_adapter.connect_gtpu(gtpu->get_tx_lower_layer_interface())
    PSM->>SESSION: gtpu_to_sdap_adapter.connect_sdap(sdap->get_sdap_tx_sdu_handler())
    PSM->>SESSION: gtpu_to_udp_adapter.connect_network_gateway(ngu_gw)
    
    Note over PSM: DRB Setup
    PSM->>DRB: Create PDCP entity
    PSM->>DRB: Create F1-U bearer
    PSM->>DRB: f1u_gateway_rx_to_nru_adapter.connect_nru_bearer(f1u->get_rx_pdu_handler())
    PSM->>DRB: f1u_to_pdcp_adapter.connect_pdcp(pdcp->get_rx_lower_interface(), pdcp->get_tx_lower_interface())
    PSM->>DRB: pdcp_to_f1u_adapter.connect_f1u(f1u->get_tx_sdu_handler())
    
    Note over PSM: QoS Flow to DRB Mapping
    PSM->>SESSION: sdap->add_mapping(qfi, drb_id, sdap_cfg, qos_flow->sdap_to_pdcp_adapter)
    PSM->>DRB: qos_flow->sdap_to_pdcp_adapter.connect_pdcp(pdcp->get_tx_upper_data_interface())
    PSM->>DRB: pdcp_to_sdap_adapter.connect_sdap(sdap->get_sdap_rx_pdu_handler(drb_id))
```

**Adapter Connection Sequence**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:155-158](), [lib/cu_up/pdu_session_manager_impl.cpp:388-399]()

### PDCP-E1AP Adapters

The PDCP layer also connects to E1AP for status reporting and control signaling:

| Adapter Class | Purpose |
|---------------|---------|
| `pdcp_tx_to_e1ap_adapter` | Report TX status (data delivery, retransmission count) |
| `pdcp_rx_to_e1ap_adapter` | Report RX status (integrity failures) |

These adapters are connected during DRB setup:

```cpp
new_drb->pdcp_tx_to_e1ap_adapter.connect_e1ap(ue_index, &e1ap);
new_drb->pdcp_rx_to_e1ap_adapter.connect_e1ap(ue_index, &e1ap);
```

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:341-342]()

## Data Flow Examples

### Downlink Data Flow

The downlink path processes packets from the UPF through GTP-U decapsulation, SDAP QoS flow demultiplexing, PDCP processing, and F1-U encapsulation toward the DU:

```mermaid
graph TB
    UPF["UPF<br/>Sends IP packet in GTP-U"] -->|"UDP to n3_bind_addr<br/>dst TEID = local_teid"| UDP["UDP Socket"]
    UDP --> GW_ADAPTER["network_gateway_data_gtpu_demux_adapter"]
    GW_ADAPTER --> DEMUX["gtpu_demux<br/>Lookup TEID"]
    DEMUX --> DISPATCH["dispatch_queue<br/>Route to ue_dl_exec"]
    DISPATCH --> GTPU_RX["gtpu_tunnel_ngu<br/>get_rx_upper_layer_interface()"]
    GTPU_RX -->|"Decapsulate GTP-U header<br/>Extract QFI"| GTPU_SDAP["gtpu_to_sdap_adapter"]
    GTPU_SDAP --> SDAP["sdap_entity<br/>get_sdap_tx_sdu_handler()"]
    SDAP -->|"Map QFI to DRB"| SDAP_PDCP["sdap_to_pdcp_adapter"]
    SDAP_PDCP --> PDCP["pdcp_entity<br/>get_tx_upper_data_interface()"]
    PDCP -->|"Add PDCP header<br/>Encrypt & integrity protect"| PDCP_F1U["pdcp_to_f1u_adapter"]
    PDCP_F1U --> F1U["f1u_bearer<br/>get_tx_sdu_handler()"]
    F1U -->|"Encapsulate in GTP-U"| F1U_GW["f1u_gw_bearer"]
    F1U_GW -->|"UDP to DU<br/>dst TEID = f1u_dl_teid"| DU["DU RLC/MAC"]
```

**Downlink Data Flow Through Protocol Stack**

Sources: [tests/unittests/cu_up/cu_up_test.cpp:268-358]()

### Uplink Data Flow

The uplink path processes packets from the DU through F1-U decapsulation, PDCP processing, SDAP QoS marking, and GTP-U encapsulation toward the UPF:

```mermaid
graph TB
    DU["DU RLC/MAC"] -->|"UDP to f1u_bind_addr<br/>dst TEID = f1u_ul_teid"| F1U_GW["f1u_cu_up_gateway"]
    F1U_GW -->|"Demux by TEID"| GW_BEARER["f1u_gw_bearer"]
    GW_BEARER --> GW_ADAPTER["f1u_gateway_rx_to_nru_adapter"]
    GW_ADAPTER --> F1U["f1u_bearer<br/>get_rx_pdu_handler()"]
    F1U -->|"Decapsulate GTP-U header"| F1U_PDCP["f1u_to_pdcp_adapter"]
    F1U_PDCP --> PDCP["pdcp_entity<br/>get_rx_lower_interface()"]
    PDCP -->|"Decrypt & verify integrity<br/>Remove PDCP header"| PDCP_SDAP["pdcp_to_sdap_adapter"]
    PDCP_SDAP --> SDAP["sdap_entity<br/>get_sdap_rx_pdu_handler()"]
    SDAP -->|"Add QFI marking"| SDAP_GTPU["sdap_to_gtpu_adapter"]
    SDAP_GTPU --> GTPU["gtpu_tunnel_ngu<br/>get_tx_lower_layer_interface()"]
    GTPU -->|"Encapsulate in GTP-U<br/>dst TEID = peer_teid"| GTPU_UDP["gtpu_to_udp_adapter"]
    GTPU_UDP --> NGU_GW["gtpu_tnl_pdu_session"]
    NGU_GW -->|"UDP to UPF"| UPF["UPF"]
```

**Uplink Data Flow Through Protocol Stack**

Sources: [tests/unittests/cu_up/cu_up_test.cpp:360-419]()

### Data Flow Performance Considerations

The CU-UP design includes several optimizations for data plane performance:

1. **Executor Isolation**: Each UE has dedicated DL, UL, and control executors, enabling parallel packet processing across UEs
2. **Batch Processing**: The GTP-U demux uses batched dispatch queues to amortize context switching overhead
3. **Zero-Copy Adapters**: Adapters use move semantics to avoid unnecessary buffer copies
4. **AMBR Enforcement**: Token bucket rate limiting at the GTP-U RX layer enforces UE aggregate maximum bit rate

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:81-83](), [lib/cu_up/pdu_session_manager_impl.cpp:143-146]()

## Tunnel Teardown

### PDU Session Removal

When a PDU session is removed, the following teardown sequence occurs:

```mermaid
graph TB
    START["remove_pdu_session()"] --> DISCONNECT["disconnect_pdu_session()"]
    DISCONNECT --> STOP_SESSION["pdu_session->stop()"]
    STOP_SESSION --> REMOVE_DEMUX["gtpu_rx_demux.remove_tunnel(local_teid)"]
    REMOVE_DEMUX --> STOP_DISPATCH["dispatch_queue->stop()"]
    STOP_DISPATCH --> STOP_GTPU["gtpu->stop()"]
    STOP_GTPU --> STOP_DRBS["Stop all DRBs"]
    STOP_DRBS --> RELEASE_TEID["n3_teid_allocator.release_teid(local_teid)"]
    RELEASE_TEID --> ERASE["pdu_sessions.erase(pdu_session_id)"]
    ERASE --> END["Complete"]
```

**PDU Session Teardown Sequence**

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:618-648](), [lib/cu_up/pdu_session.h:55-72]()

### DRB Removal

DRB removal includes stopping the F1-U bearer and releasing the F1-U TEID:

```cpp
// unmap all QFI that use this DRB
pdu_session->sdap->remove_mapping(drb_to_rem);

// find DRB in PDU session
auto drb_iter = pdu_session->drbs.find(drb_to_rem);
if (drb_iter != pdu_session->drbs.end()) {
  // remove DRB (this will automatically disconnect from F1-U gateway)
  if (not f1u_teid_allocator.release_teid(drb_iter->second->f1u_ul_teid)) {
    logger.log_error("{} drb_id={} could not free ul_teid={}", 
                     session.pdu_session_id, drb_to_rem);
  }
  pdu_session->drbs.erase(drb_iter);
}
```

Sources: [lib/cu_up/pdu_session_manager_impl.cpp:590-612]()

---

# Page: MAC Scheduler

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

# Page: Scheduler Architecture and Event Processing

# Scheduler Architecture and Event Processing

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



## Purpose and Scope

This document describes the scheduler's core architecture and event processing mechanisms. It covers the scheduler's hierarchical component structure, the event-driven design that handles asynchronous inputs from PHY, MAC, and RLC layers, and the slot-synchronized event processing pipeline. This page focuses on the framework-level architecture and event management infrastructure.

For information about resource allocation and grid management within cells, see [Cell Scheduler and Resource Grid](#5.2). For details on UE-specific scheduling algorithms and RAN slicing, see [UE Scheduling and RAN Slicing](#5.3). For uplink control channel scheduling, see [PUCCH and UCI Scheduling](#5.4).

**Sources:** [lib/scheduler/scheduler_impl.h:1-101](), [lib/scheduler/ue_scheduling/ue_event_manager.h:1-206]()

---

## Scheduler System Overview

### Component Hierarchy

The scheduler is organized as a hierarchical system with clear separation between cell-group-level management, cell-specific operations, and UE event handling.

**Diagram: Scheduler Component Hierarchy**

```mermaid
graph TB
    SI["scheduler_impl<br/>(Top-level Orchestrator)"]
    CFG["sched_config_manager<br/>(Configuration Validator)"]
    METRICS["scheduler_metrics_handler<br/>(Metrics Sink)"]
    
    subgraph "Cell Group Container"
        UES1["ue_scheduler_impl<br/>(Cell Group 0)"]
        UES2["ue_scheduler_impl<br/>(Cell Group N)"]
    end
    
    subgraph "Cell Container"
        CS1["cell_scheduler<br/>(Cell 0)"]
        CS2["cell_scheduler<br/>(Cell N)"]
    end
    
    subgraph "UE Scheduler Components"
        UEDB["ue_repository<br/>(UE Database)"]
        EVMGR["ue_event_manager<br/>(Event Coordinator)"]
        CELLEVMGR["ue_cell_event_manager<br/>(Per-cell Event Handler)"]
    end
    
    SI --> CFG
    SI --> METRICS
    SI --> UES1
    SI --> UES2
    SI --> CS1
    SI --> CS2
    
    UES1 --> UEDB
    UES1 --> EVMGR
    EVMGR --> CELLEVMGR
    
    CS1 -.routes events.-> CELLEVMGR
    
    style SI fill:#e1f5ff
    style EVMGR fill:#ffe1e1
    style CELLEVMGR fill:#fff4e1
```

The `scheduler_impl` class serves as the top-level entry point, implementing the `mac_scheduler` interface. It maintains separate containers for cell groups and cells, routing configuration requests and slot indications to the appropriate components.

**Sources:** [lib/scheduler/scheduler_impl.h:34-100](), [lib/scheduler/scheduler_impl.cpp:30-54]()

### Key Architectural Components

| Component | Responsibility | Location |
|-----------|---------------|----------|
| `scheduler_impl` | Top-level orchestrator, routes events to cells and cell groups | [lib/scheduler/scheduler_impl.h:34-100]() |
| `ue_scheduler_impl` | Manages UE scheduling for a cell group, coordinates across cells with carrier aggregation | [lib/scheduler/ue_scheduling/ue_scheduler_impl.h:43-136]() |
| `cell_scheduler` | Orchestrates scheduling for a single cell, runs sub-schedulers in sequence | [lib/scheduler/cell_scheduler.h:46-116]() |
| `ue_event_manager` | Facade for UE event management across cells in a cell group | [lib/scheduler/ue_scheduling/ue_event_manager.h:187-204]() |
| `ue_cell_event_manager` | Handles asynchronous events for UEs in a specific cell | [lib/scheduler/ue_scheduling/ue_event_manager.h:58-182]() |

**Sources:** [lib/scheduler/scheduler_impl.h:34-100](), [lib/scheduler/ue_scheduling/ue_scheduler_impl.h:43-136](), [lib/scheduler/cell_scheduler.h:46-116]()

---

## Event Manager Architecture

### Event Management Overview

The scheduler processes asynchronous events from multiple sources (PHY, MAC, RLC) using an event-driven architecture with two-level event management: a cell-group-level coordinator (`ue_event_manager`) and per-cell event handlers (`ue_cell_event_manager`).

**Diagram: Event Manager Class Structure**

```mermaid
graph TB
    UES["ue_scheduler_impl"]
    EVMGR["ue_event_manager<br/>Facade for cell group"]
    
    subgraph "Per-Cell Event Handlers"
        CELLEVMGR1["ue_cell_event_manager<br/>(Cell 0)"]
        CELLEVMGR2["ue_cell_event_manager<br/>(Cell N)"]
    end
    
    subgraph "Event Handler Interfaces"
        UECONF["sched_ue_configuration_handler<br/>(UE Add/Mod/Remove)"]
        FEEDBACK["scheduler_feedback_handler<br/>(BSR, CRC, UCI, PHR)"]
        DLBO["scheduler_dl_buffer_state_indication_handler<br/>(RLC Buffer State)"]
        POS["scheduler_cell_positioning_handler<br/>(SRS Positioning)"]
    end
    
    subgraph "Event Processing Infrastructure"
        QUEUE["concurrent_queue<br/>event_t<br/>(Lockfree MPMC)"]
        PDUPOOL["pdu_indication_pool<br/>(Object Pool)"]
        DLBOMGR["ue_dl_buffer_occupancy_manager<br/>(Deduplication)"]
    end
    
    UES --> EVMGR
    EVMGR --> CELLEVMGR1
    EVMGR --> CELLEVMGR2
    
    CELLEVMGR1 -.implements.-> UECONF
    CELLEVMGR1 -.implements.-> FEEDBACK
    CELLEVMGR1 -.implements.-> DLBO
    CELLEVMGR1 -.implements.-> POS
    
    CELLEVMGR1 --> QUEUE
    CELLEVMGR1 --> PDUPOOL
    CELLEVMGR1 --> DLBOMGR
    
    style EVMGR fill:#e1f5ff
    style CELLEVMGR1 fill:#ffe1e1
    style QUEUE fill:#fff4e1
```

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.h:187-204](), [lib/scheduler/ue_scheduling/ue_event_manager.h:58-182]()

### ue_event_manager

The `ue_event_manager` acts as a facade that coordinates event handling across all cells in a cell group. It maintains a registry of `ue_cell_event_manager` instances and provides a unified interface for creating cell-specific event handlers.

Key responsibilities:
- Create and register cell-specific event managers
- Maintain cell registry for the cell group
- Provide centralized logging coordination

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.h:187-204](), [lib/scheduler/ue_scheduling/ue_event_manager.cpp:1237-1247]()

### ue_cell_event_manager

The `ue_cell_event_manager` is the core event processing component for a cell. It implements multiple handler interfaces and processes events asynchronously through lock-free concurrent queues.

**Event Handler Interfaces:**

1. **`sched_ue_configuration_handler`**: UE lifecycle management
   - `handle_ue_creation()`: Create new UE context
   - `handle_ue_reconfiguration()`: Update UE configuration
   - `handle_ue_deletion()`: Remove UE and cleanup resources
   - `handle_ue_config_applied()`: Signal configuration application

2. **`scheduler_feedback_handler`**: Physical layer feedback
   - `handle_ul_bsr_indication()`: Buffer Status Reports
   - `handle_crc_indication()`: PUSCH CRC results
   - `handle_uci_indication()`: HARQ-ACK, SR, CSI reports
   - `handle_ul_phr_indication()`: Power Headroom Reports
   - `handle_srs_indication()`: SRS channel measurements

3. **`scheduler_dl_buffer_state_indication_handler`**: RLC layer feedback
   - `handle_dl_buffer_state_indication()`: DL buffer occupancy updates

4. **`scheduler_cell_positioning_handler`**: Positioning support
   - `handle_positioning_measurement_request()`: SRS positioning requests
   - `handle_positioning_measurement_stop()`: Stop positioning measurements

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.h:58-105](), [lib/scheduler/ue_scheduling/ue_event_manager.cpp:206-245]()

---

## Event Types and Sources

### External Event Sources

Events arrive at the scheduler from multiple external systems, each requiring different processing paths and timing guarantees.

**Diagram: Event Sources and Flow**

```mermaid
graph LR
    subgraph "External Systems"
        PHY["PHY Layer"]
        MAC["MAC Layer"]
        RLC["RLC Layer"]
        F1["F1AP/DU Manager"]
    end
    
    subgraph "scheduler_impl"
        SI["scheduler_impl<br/>(Event Router)"]
    end
    
    subgraph "Event Processing"
        CS["cell_scheduler"]
        CELLEVMGR["ue_cell_event_manager"]
    end
    
    PHY -->|"CRC Indication<br/>UCI Indication<br/>SRS Indication<br/>RACH Indication"| SI
    MAC -->|"BSR Indication<br/>PHR Indication<br/>MAC CE Indication"| SI
    RLC -->|"DL Buffer State"| SI
    F1 -->|"UE Add/Reconfig/Remove<br/>Config Applied"| SI
    
    SI -->|"RACH"| CS
    SI -->|"CRC (Msg3)"| CS
    SI -->|"Other Events"| CELLEVMGR
    
    style SI fill:#e1f5ff
    style CELLEVMGR fill:#ffe1e1
```

**Sources:** [lib/scheduler/scheduler_impl.cpp:143-253]()

### Event Type Classification

| Event Type | Source | Handler Method | Frequency | Critical Path |
|-----------|--------|---------------|-----------|---------------|
| **Slot Indication** | PHY | `slot_indication()` | Every slot | Yes |
| **CRC Indication** | PHY | `handle_crc_indication()` | Per PUSCH grant | Yes |
| **UCI Indication** | PHY | `handle_uci_indication()` | Per PUCCH/PUSCH UCI | Yes |
| **BSR Indication** | MAC | `handle_ul_bsr_indication()` | On UL data arrival | No |
| **DL Buffer State** | RLC | `handle_dl_buffer_state_indication()` | On DL data arrival | No |
| **PHR Indication** | MAC | `handle_ul_phr_indication()` | Periodic or event-triggered | No |
| **SRS Indication** | PHY | `handle_srs_indication()` | Per SRS occasion | No |
| **RACH Indication** | PHY | `handle_rach_indication()` | On preamble detection | No |
| **UE Configuration** | DU Manager | `handle_ue_creation()`, etc. | On UE state change | No |
| **MAC CE Indication** | MAC | `handle_dl_mac_ce_indication()` | On MAC CE transmission | No |

**Sources:** [lib/scheduler/scheduler_impl.h:52-81](), [lib/scheduler/ue_scheduling/ue_event_manager.h:84-98]()

---

## Event Processing Pipeline

### Event Structure and Queuing

Events are represented by the `event_t` structure, which encapsulates a callback function, event name, associated UE index, and error handling flags.

```cpp
struct event_t {
    static constexpr size_t callback_capacity = 64;
    using callback_type = unique_function<event_result(), callback_capacity, true>;
    
    callback_type callback;
    const char*   ev_name = "invalid";
    du_ue_index_t ue_index = INVALID_DU_UE_INDEX;
    bool          warn_if_ignored = true;
};
```

Events are stored in a lock-free MPMC (multi-producer, multi-consumer) concurrent queue:

```cpp
using event_queue = concurrent_queue<event_t, 
                                     concurrent_queue_policy::lockfree_mpmc>;
```

This design enables multiple threads to enqueue events concurrently without blocking, while the scheduler thread processes them serially during slot indication.

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.h:113-141]()

### Object Pool for PDU Indications

To minimize memory allocation overhead, the scheduler uses bounded object pools for frequently allocated indication structures:

| Pool Type | Initial Size | Purpose |
|-----------|-------------|---------|
| `uci_pool` | `MAX_PUCCH_PDUS_PER_SLOT * 4` | UCI indication PDUs |
| `phr_pool` | `MAX_PUSCH_PDUS_PER_SLOT * 4` | PHR indication messages |
| `crc_pool` | `MAX_PUSCH_PDUS_PER_SLOT * 4` | CRC indication PDUs |
| `srs_pool` | `MAX_SRS_PDUS_PER_SLOT * 4` | SRS indication PDUs |
| `bsr_pool` | `MAX_PUSCH_PDUS_PER_SLOT * 4` | BSR indication messages |

The factor of 4 provides a safety margin for skipped slot indications, preventing pool exhaustion during temporary system delays.

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.cpp:134-200]()

### DL Buffer Occupancy Deduplication

The `ue_dl_buffer_occupancy_manager` optimizes DL buffer state processing by deduplicating multiple buffer updates that arrive within the same slot for the same bearer.

**Diagram: DL Buffer Occupancy Manager Operation**

```mermaid
sequenceDiagram
    participant RLC as RLC Layer
    participant DLBO as ue_dl_buffer_occupancy_manager
    participant Table as ue_dl_bo_table
    participant Queue as pending_evs Queue
    participant Slot as Slot Indication
    
    RLC->>DLBO: DL BO Update (ue=1, lcid=3, bs=1000)
    DLBO->>Table: atomic_exchange(1000)
    DLBO->>Queue: try_push(key={ue=1,lcid=3})
    
    Note over RLC,DLBO: Multiple updates for same bearer
    
    RLC->>DLBO: DL BO Update (ue=1, lcid=3, bs=1500)
    DLBO->>Table: atomic_exchange(1500)
    Note over DLBO: Already in queue, skip enqueue
    
    RLC->>DLBO: DL BO Update (ue=1, lcid=3, bs=2000)
    DLBO->>Table: atomic_exchange(2000)
    
    Slot->>DLBO: slot_indication()
    DLBO->>Queue: try_pop() -> key
    DLBO->>Table: atomic_exchange(-1) -> 2000
    DLBO->>UE: handle_dl_buffer_state_indication(bs=2000)
```

This approach reduces the number of UE state updates from O(N updates) to O(1 per slot per bearer), significantly improving efficiency when RLC generates multiple buffer state updates within a slot.

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.cpp:37-132]()

---

## Slot-Synchronized Event Processing

### Slot Indication Flow

The slot indication is the primary synchronization point for the scheduler. It triggers a cascading sequence of operations across the scheduler hierarchy.

**Diagram: Slot Processing Sequence**

```mermaid
sequenceDiagram
    participant PHY as PHY Layer
    participant SI as scheduler_impl
    participant CS as cell_scheduler
    participant UES as ue_scheduler_impl
    participant EVMGR as ue_cell_event_manager
    participant UEDB as ue_repository
    
    PHY->>SI: slot_indication(slot_tx, cell_index)
    SI->>CS: run_slot(slot_tx)
    
    Note over CS: Reset resource grid
    
    CS->>CS: Schedule SSB, CSI-RS, SIB
    CS->>CS: Schedule PRACH, RAR, Paging
    
    CS->>UES: run_slot(slot_tx)
    UES->>EVMGR: run_slot(slot_tx)
    
    Note over EVMGR: Process pending events
    
    loop For each pending event
        EVMGR->>EVMGR: Pop event from queue
        EVMGR->>EVMGR: Execute event callback
        EVMGR->>UEDB: Update UE state
    end
    
    EVMGR->>EVMGR: Process DL buffer updates
    
    UES->>UEDB: slot_indication(slot_tx)
    UES->>UES: Run UCI scheduler
    UES->>UES: Run SRS scheduler
    UES->>UES: Run fallback scheduler
    UES->>UES: Run slice scheduler
    UES->>UES: Run intra-slice scheduler
    
    UES-->>CS: Scheduling complete
    CS-->>SI: Return sched_result
```

**Sources:** [lib/scheduler/scheduler_impl.cpp:208-224](), [lib/scheduler/cell_scheduler.cpp:92-147](), [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp:176-228]()

### Event Processing in run_slot

The `ue_cell_event_manager::run_slot()` method processes all pending events for a cell in a deterministic order:

1. **Pop events from concurrent queue**: Events are dequeued and processed serially
2. **Execute event callbacks**: Each event's callback function is invoked
3. **Handle event results**: Check for invalid UE or invalid UE carrier errors
4. **Process DL buffer occupancy updates**: Deduplicated buffer state updates are applied
5. **Update event logger and metrics**: Events are logged for debugging and metrics collection

```cpp
void ue_cell_event_manager::run_slot(slot_point sl_tx)
{
  last_sl_tx = sl_tx;
  
  // Pop and process pending cell-specific events.
  event_t cell_ev;
  while (pending_events.try_pop(cell_ev)) {
    const auto result = cell_ev.callback();
    switch (result) {
      case event_result::invalid_ue:
        log_invalid_ue_index(cell_ev.ue_index, cell_ev.ev_name, ...);
        break;
      case event_result::invalid_ue_cc:
        log_invalid_cc(cell_ev.ue_index, cell_ev.ev_name, ...);
        break;
      default:
        break;
    }
  }
  
  // Process pending DL buffer occupancy updates.
  dl_bo_mng->slot_indication(sl_tx);
}
```

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.cpp:247-269]()

---

## Thread Safety and Concurrency

### Concurrent Event Enqueueing

The scheduler's event system is designed for lock-free concurrent access from multiple threads:

- **Event producers** (PHY, MAC, RLC threads) enqueue events without blocking
- **Event consumer** (scheduler thread) processes events serially during slot indication
- **Lock-free MPMC queue** ensures wait-free progress for producers

The `concurrent_queue` with `lockfree_mpmc` policy provides:
- Non-blocking `try_push()` for producers
- Non-blocking `try_pop()` for the consumer
- Bounded capacity with overflow detection

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.h:140]()

### Cell Group Mutex for Carrier Aggregation

When carrier aggregation is enabled, a cell group may contain multiple cells that must be scheduled jointly. The `ue_scheduler_impl` uses a mutex to ensure only one cell in the group processes a given slot:

```cpp
void ue_scheduler_impl::run_slot_impl(slot_point slot_tx)
{
  std::unique_lock<std::mutex> lock(cell_group_mutex, std::defer_lock);
  if (cells.size() > 1) {
    // Only mutex if the cell group has more than one cell (CA case).
    lock.lock();
  }
  if (last_sl_ind == slot_tx) {
    // This slot has already been processed by a cell of the same cell group.
    return;
  }
  last_sl_ind = slot_tx;
  
  for (auto& group_cell : cells) {
    // Process all cells in the group jointly
    ...
  }
}
```

This ensures that UE state updates and resource allocation decisions are made atomically across all carriers in the aggregation set.

**Sources:** [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp:176-228]()

### Object Pool Thread Safety

The `pdu_indication_pool` uses bounded object pools with atomic reference counting to provide thread-safe allocation:

- **Allocation**: `create_pdu()` returns a smart pointer managing pool object lifetime
- **Deallocation**: Automatic return to pool when smart pointer is destroyed
- **Overflow handling**: Returns `nullptr` when pool is exhausted, preventing allocation failures

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.cpp:134-200]()

---

## Slot Processing Flow

### Complete Slot Processing Pipeline

The following diagram shows the complete flow of operations during a slot indication, from the initial trigger to the final scheduling results.

**Diagram: Complete Slot Processing Pipeline**

```mermaid
graph TB
    START["PHY: slot_indication(slot_tx, cell_idx)"]
    
    subgraph "scheduler_impl"
        ROUTE["Route to cell_scheduler"]
        LOGGER["Update logger context"]
    end
    
    subgraph "cell_scheduler::run_slot()"
        GRID["Reset resource grid<br/>Clear previous allocations"]
        SSB["Schedule SSB<br/>ssb_scheduler::run_slot()"]
        CSI["Schedule CSI-RS<br/>csi_rs_scheduler::run_slot()"]
        SI["Schedule SIB1/SI<br/>si_scheduler::run_slot()"]
        PRACH["Schedule PRACH<br/>prach_scheduler::run_slot()"]
        RAR["Schedule RAR/Msg3<br/>ra_scheduler::run_slot()"]
        PAGING["Schedule Paging<br/>paging_scheduler::run_slot()"]
        UESCHED["Schedule UE Data<br/>ue_scheduler::run_slot()"]
    end
    
    subgraph "ue_scheduler_impl::run_slot_impl()"
        MUTEX["Acquire cell_group_mutex (if CA)"]
        EVENTS["Process UE events<br/>ue_cell_event_manager::run_slot()"]
        UESTATE["Update UE state<br/>ue_repository::slot_indication()"]
        HARQS["Check HARQ timeouts<br/>cell_harq_manager::slot_indication()"]
        UCI["Schedule UCI (SR/CSI)<br/>uci_scheduler::run_slot()"]
        SRS["Schedule SRS<br/>srs_scheduler::run_slot()"]
        FALLBACK["Schedule SRB0<br/>ue_fallback_scheduler::run_slot()"]
        SLICE["Update slice priorities<br/>inter_slice_scheduler::slot_indication()"]
        SCHED["Run scheduling policies<br/>run_sched_strategy()"]
        POST["Post-process results"]
    end
    
    subgraph "ue_cell_event_manager::run_slot()"
        EVLOOP["Pop events from queue"]
        EXECCB["Execute event callbacks"]
        DLBO["Process DL buffer updates<br/>ue_dl_buffer_occupancy_manager"]
        EVLOG["Log events"]
    end
    
    RESULT["Return sched_result<br/>DL/UL grants, PDCCHs, PUCCHs"]
    
    START --> ROUTE
    ROUTE --> LOGGER
    LOGGER --> GRID
    
    GRID --> SSB
    SSB --> CSI
    CSI --> SI
    SI --> PRACH
    PRACH --> RAR
    RAR --> PAGING
    PAGING --> UESCHED
    
    UESCHED --> MUTEX
    MUTEX --> EVENTS
    
    EVENTS --> EVLOOP
    EVLOOP --> EXECCB
    EXECCB --> DLBO
    DLBO --> EVLOG
    
    EVLOG --> UESTATE
    UESTATE --> HARQS
    HARQS --> UCI
    UCI --> SRS
    SRS --> FALLBACK
    FALLBACK --> SLICE
    SLICE --> SCHED
    SCHED --> POST
    
    POST --> RESULT
    
    style START fill:#e1f5ff
    style EVENTS fill:#ffe1e1
    style RESULT fill:#e1ffe1
```

**Sources:** [lib/scheduler/scheduler_impl.cpp:208-224](), [lib/scheduler/cell_scheduler.cpp:92-147](), [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp:176-228](), [lib/scheduler/ue_scheduling/ue_event_manager.cpp:247-269]()

### Event Processing Details

Within the event processing phase (`ue_cell_event_manager::run_slot()`), different event types are handled:

| Event Processing Phase | Operations | Key Classes |
|----------------------|-----------|-------------|
| **Configuration Events** | Create/reconfigure/delete UE contexts | `ue_repository`, `ue` |
| **Feedback Events** | Update HARQ states, CQI, RI, PMI | `dl_harq_process`, `ul_harq_process`, `ue_cell` |
| **Buffer State Events** | Update DL/UL buffer states | `ue`, `ue_dl_buffer_occupancy_manager` |
| **Power Control Events** | Update PHR, timing advance | `pusch_power_controller`, `pucch_power_controller` |
| **Channel State Events** | Update CSI, SRS channel matrices | `ue_channel_state_manager` |

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.cpp:271-949]()

---

## Error Handling and Resilience

### Invalid UE Handling

Events may reference UEs that have been deleted or do not exist in the cell. The event processing system handles these cases gracefully:

```cpp
enum class event_result { 
  processed,      // Event successfully processed
  invalid_ue,     // UE does not exist
  invalid_ue_cc   // UE exists but has no carrier for this cell
};
```

Events that return `invalid_ue` or `invalid_ue_cc` are logged with configurable warning levels. Some events (like UCI indications from UEs being released) have `warn_if_ignored = false` to avoid spurious warnings during transient states.

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.h:110](), [lib/scheduler/ue_scheduling/ue_event_manager.cpp:256-264]()

### Event Queue Overflow

When event queues or object pools are full, the scheduler logs warnings and discards the event:

```cpp
if (not pending_evs.try_push(key)) {
  parent.logger.warning("ue={} lcid={}: Discarding DL buffer occupancy update. "
                        "Cause: Event queue is full", ...);
}
```

This prevents blocking the producer threads while ensuring the system remains responsive under overload conditions.

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.cpp:66-70]()

### Error Indication Handling

When the PHY or lower layers report errors (e.g., late PDCCH submission, discarded grants), the scheduler receives error indications and takes corrective actions:

- **Discarded PUSCH grants**: Reset UL HARQ process or force NACK to avoid timeout
- **Discarded PUCCH grants**: Force NACK on DL HARQ processes expecting ACK feedback
- **Discarded PDCCH**: No action needed (UCI/CRC indications will handle HARQ timeouts)

**Sources:** [lib/scheduler/ue_scheduling/ue_event_manager.cpp:888-949]()

---

# Page: Cell Scheduler and Resource Grid

# Cell Scheduler and Resource Grid

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/adt/slotted_vector.h](include/srsran/adt/slotted_vector.h)
- [lib/scheduler/cell_scheduler.cpp](lib/scheduler/cell_scheduler.cpp)
- [lib/scheduler/cell_scheduler.h](lib/scheduler/cell_scheduler.h)
- [lib/scheduler/logging/scheduler_event_logger.cpp](lib/scheduler/logging/scheduler_event_logger.cpp)
- [lib/scheduler/logging/scheduler_event_logger.h](lib/scheduler/logging/scheduler_event_logger.h)
- [lib/scheduler/policy/scheduler_policy.h](lib/scheduler/policy/scheduler_policy.h)
- [lib/scheduler/policy/scheduler_time_qos.cpp](lib/scheduler/policy/scheduler_time_qos.cpp)
- [lib/scheduler/policy/scheduler_time_qos.h](lib/scheduler/policy/scheduler_time_qos.h)
- [lib/scheduler/policy/scheduler_time_rr.cpp](lib/scheduler/policy/scheduler_time_rr.cpp)
- [lib/scheduler/policy/scheduler_time_rr.h](lib/scheduler/policy/scheduler_time_rr.h)
- [lib/scheduler/scheduler_impl.cpp](lib/scheduler/scheduler_impl.cpp)
- [lib/scheduler/scheduler_impl.h](lib/scheduler/scheduler_impl.h)
- [lib/scheduler/slicing/inter_slice_scheduler.cpp](lib/scheduler/slicing/inter_slice_scheduler.cpp)
- [lib/scheduler/slicing/inter_slice_scheduler.h](lib/scheduler/slicing/inter_slice_scheduler.h)
- [lib/scheduler/slicing/ran_slice_candidate.h](lib/scheduler/slicing/ran_slice_candidate.h)
- [lib/scheduler/slicing/ran_slice_id.h](lib/scheduler/slicing/ran_slice_id.h)
- [lib/scheduler/slicing/ran_slice_instance.cpp](lib/scheduler/slicing/ran_slice_instance.cpp)
- [lib/scheduler/slicing/ran_slice_instance.h](lib/scheduler/slicing/ran_slice_instance.h)
- [lib/scheduler/slicing/slice_ue_repository.cpp](lib/scheduler/slicing/slice_ue_repository.cpp)
- [lib/scheduler/slicing/slice_ue_repository.h](lib/scheduler/slicing/slice_ue_repository.h)
- [lib/scheduler/ue_scheduling/grant_params_selector.cpp](lib/scheduler/ue_scheduling/grant_params_selector.cpp)
- [lib/scheduler/ue_scheduling/grant_params_selector.h](lib/scheduler/ue_scheduling/grant_params_selector.h)
- [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp](lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp)
- [lib/scheduler/ue_scheduling/intra_slice_scheduler.h](lib/scheduler/ue_scheduling/intra_slice_scheduler.h)
- [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp](lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp)
- [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h](lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h)
- [lib/scheduler/ue_scheduling/ue_event_manager.cpp](lib/scheduler/ue_scheduling/ue_event_manager.cpp)
- [lib/scheduler/ue_scheduling/ue_event_manager.h](lib/scheduler/ue_scheduling/ue_event_manager.h)
- [lib/scheduler/ue_scheduling/ue_scheduler.h](lib/scheduler/ue_scheduling/ue_scheduler.h)
- [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp](lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp)
- [lib/scheduler/ue_scheduling/ue_scheduler_impl.h](lib/scheduler/ue_scheduling/ue_scheduler_impl.h)
- [tests/unittests/scheduler/policy/scheduler_policy_test.cpp](tests/unittests/scheduler/policy/scheduler_policy_test.cpp)
- [tests/unittests/scheduler/slicing/slice_scheduler_test.cpp](tests/unittests/scheduler/slicing/slice_scheduler_test.cpp)
- [tests/unittests/scheduler/ue_scheduling/ue_configuration_test.cpp](tests/unittests/scheduler/ue_scheduling/ue_configuration_test.cpp)
- [tests/unittests/scheduler/ue_scheduling/ue_grid_allocator_test.cpp](tests/unittests/scheduler/ue_scheduling/ue_grid_allocator_test.cpp)

</details>



## Purpose and Scope

This document describes the cell scheduler (`cell_scheduler`) and resource grid management within the srsRAN scheduler. The cell scheduler is the per-cell orchestrator that coordinates all slot-level scheduling activities, including common channel scheduling (SSB, SIB, PRACH, paging), resource grid management, PDCCH resource allocation, and UE data scheduling.

**Related pages:**
- For overall scheduler architecture and event processing, see [Scheduler Architecture and Event Processing](#5.1)
- For UE-specific scheduling and RAN slicing, see [UE Scheduling and RAN Slicing](#5.3)
- For PUCCH and UCI resource allocation, see [PUCCH and UCI Scheduling](#5.4)

**Key responsibilities:**
- Orchestrating per-slot scheduling across all channel types
- Managing the cell resource grid (time-frequency resource tracking)
- Scheduling common channels: SSB, SIB1/SI messages, PRACH, RAR, Msg3, Paging
- Allocating PDCCH resources (CCEs in CORESETs)
- Coordinating UE data scheduling via the UE scheduler
- Handling slot synchronization and skipped slots
</thinking>

---

## Cell Scheduler Architecture

The `cell_scheduler` class serves as the per-cell orchestrator that runs the scheduling pipeline for each slot indication.

### Cell Scheduler Components

```mermaid
graph TB
    subgraph "cell_scheduler"
        Coordinator["run_slot(slot_point)<br/>Main slot orchestrator"]
        ResGrid["cell_resource_allocator<br/>res_grid"]
        
        subgraph "Common Channel Schedulers"
            SSB["ssb_scheduler<br/>SSB/MIB"]
            CSI["csi_rs_scheduler<br/>CSI-RS"]
            SI["si_scheduler<br/>SIB1 and SI messages"]
            PRACH["prach_scheduler<br/>PRACH occasions"]
            RA["ra_scheduler<br/>RAR and Msg3"]
            PG["paging_scheduler<br/>Paging messages"]
        end
        
        subgraph "Resource Allocators"
            PDCCH["pdcch_resource_allocator_impl<br/>pdcch_sch"]
            PUCCH["pucch_allocator_impl<br/>pucch_alloc"]
            UCI["uci_allocator_impl<br/>uci_alloc"]
        end
        
        UESched["ue_scheduler<br/>ue_sched"]
    end
    
    Coordinator --> ResGrid
    Coordinator --> SSB
    Coordinator --> CSI
    Coordinator --> SI
    Coordinator --> PRACH
    Coordinator --> RA
    Coordinator --> PG
    Coordinator --> UESched
    
    SSB --> ResGrid
    SI --> PDCCH
    SI --> ResGrid
    RA --> PDCCH
    RA --> ResGrid
    PG --> PDCCH
    PG --> ResGrid
    
    UESched --> PDCCH
    UESched --> PUCCH
    UESched --> UCI
    UESched --> ResGrid
```

**Sources:** [lib/scheduler/cell_scheduler.h:1-97](), [lib/scheduler/cell_scheduler.cpp:29-53]()

### Slot Processing Pipeline

The `cell_scheduler::run_slot()` method executes the following sequence for each slot:

```mermaid
flowchart TB
    Start["slot_indication(slot_tx)"]
    Reset["reset_resource_grid(slot_tx)<br/>Clear previous allocations"]
    SSBSched["ssb_sch.run_slot()<br/>Schedule SSB/MIB"]
    CSISched["csi_sch.run_slot()<br/>Schedule CSI-RS"]
    SISched["si_sch.run_slot()<br/>Schedule SIB1/SI"]
    PRACHSched["prach_sch.run_slot()<br/>Schedule PRACH"]
    RASched["ra_sch.run_slot()<br/>Schedule RAR/Msg3"]
    PGSched["pg_sch.run_slot()<br/>Schedule Paging"]
    UESched["ue_sched->run_slot()<br/>Schedule UE DL/UL data"]
    Log["Log events and results"]
    Metrics["Push metrics"]
    
    Start --> Reset
    Reset --> SSBSched
    SSBSched --> CSISched
    CSISched --> SISched
    SISched --> PRACHSched
    PRACHSched --> RASched
    RASched --> PGSched
    PGSched --> UESched
    UESched --> Log
    Log --> Metrics
```

**Sources:** [lib/scheduler/cell_scheduler.cpp:92-147]()

**Scheduling order rationale:**
1. **SSB/CSI-RS first:** These are periodic and have fixed time-frequency resources defined by configuration
2. **SI/PRACH next:** Broadcast and random access have higher priority than UE data
3. **RAR/Paging:** Time-critical messages scheduled before regular UE data
4. **UE data last:** Fills remaining resources after all higher-priority channels

### Cell Scheduler Creation and Lifecycle

The `cell_scheduler` is created by `scheduler_impl` when a cell configuration is added:

```mermaid
flowchart LR
    Config["sched_cell_configuration_request_message"]
    Validate["config_helpers::validate()"]
    CellCfg["cell_configuration"]
    CellSched["cell_scheduler"]
    UESched["ue_scheduler"]
    
    Config --> Validate
    Validate --> CellCfg
    CellCfg --> CellSched
    CellSched --> UESched
    
    CellSched -.contains.-> SSB["ssb_scheduler"]
    CellSched -.contains.-> SI["si_scheduler"]
    CellSched -.contains.-> RA["ra_scheduler"]
    CellSched -.contains.-> PDCCH["pdcch_resource_allocator_impl"]
    CellSched -.contains.-> ResGrid["cell_resource_allocator"]
```

**Sources:** [lib/scheduler/scheduler_impl.cpp:36-54](), [lib/scheduler/cell_scheduler.cpp:29-53]()

**Lifecycle methods:**
- `start()` - Activates the cell scheduler and enables slot processing [lib/scheduler/cell_scheduler.cpp:169-178]()
- `stop()` - Deactivates the cell scheduler, stops UE scheduling, and clears pending events [lib/scheduler/cell_scheduler.cpp:180-186]()
- `run_slot()` - Processes a single slot [lib/scheduler/cell_scheduler.cpp:92-147]()
- `handle_error_indication()` - Forwards error events to UE scheduler for HARQ cleanup [lib/scheduler/cell_scheduler.cpp:149-152]()

---

## Resource Grid Management

The `cell_resource_allocator` maintains the time-frequency resource grid for multiple slots in advance.

### Resource Grid Structure

```mermaid
graph TB
    subgraph "cell_resource_allocator"
        Config["cell_configuration cfg"]
        SlotGrid["slotted_array<cell_slot_resource_allocator>"]
        
        subgraph "cell_slot_resource_allocator [k=0]"
            Slot0["slot_point slot"]
            Result0["sched_result result<br/>(DL/UL PDUs)"]
            DLGrid0["dl_resource_grid<br/>dl_res_grid"]
            ULGrid0["ul_resource_grid<br/>ul_res_grid"]
        end
        
        subgraph "cell_slot_resource_allocator [k=1]"
            Slot1["slot_point slot"]
            Result1["sched_result result"]
            DLGrid1["dl_resource_grid"]
            ULGrid1["ul_resource_grid"]
        end
        
        subgraph "cell_slot_resource_allocator [k=...]"
            SlotN["..."]
        end
    end
    
    SlotGrid --> Slot0
    SlotGrid --> Slot1
    SlotGrid --> SlotN
```

**Sources:** [lib/scheduler/cell/resource_grid.h]()

### DL and UL Resource Grids

Each `cell_slot_resource_allocator` contains separate downlink and uplink resource grids that track PRB usage per OFDM symbol:

**DL Resource Grid:**
- Tracks PRB occupation for PDSCH, SSB, CSI-RS, SIB1, RAR, Paging
- Implements `collides()` to detect resource conflicts
- Implements `fill()` to mark PRBs as occupied

**UL Resource Grid:**
- Tracks PRB occupation for PUSCH, PUCCH, PRACH, SRS
- Same collision detection and filling APIs as DL grid

```mermaid
graph LR
    subgraph "resource_grid (DL or UL)"
        Symbols["ofdm_symbol_range<br/>(14 symbols per slot)"]
        PRBs["crb_interval<br/>(N_RB PRBs)"]
        Bitmap["bounded_bitset<MAX_NOF_PRBS><br/>per symbol"]
    end
    
    Symbols --> Bitmap
    PRBs --> Bitmap
```

**Key methods:**
- `used_crbs(scs, crb_limits, symbols)` - Returns bitmap of occupied CRBs for given symbols
- `used_prbs(scs, crb_limits, symbols)` - Returns bitmap of occupied PRBs
- `collides(scs, symbols, crbs)` - Checks if allocation would conflict with existing grants
- `fill(grant_info)` - Marks CRBs as occupied for specified symbols

**Sources:** [lib/scheduler/cell/resource_grid.h]()

### Slot Indication and Resource Grid Update

On each slot indication, the resource grid advances to the next slot:

```mermaid
flowchart TB
    SlotInd["slot_indication(slot_tx)"]
    UpdateSlot["Update res_grid.slot_tx"]
    ClearOld["Clear oldest slot results"]
    ResetPDCCH["pdcch_sch.slot_indication()"]
    ResetPUCCH["pucch_alloc.slot_indication()"]
    ResetUCI["uci_alloc.slot_indication()"]
    
    SlotInd --> UpdateSlot
    UpdateSlot --> ClearOld
    ClearOld --> ResetPDCCH
    ResetPDCCH --> ResetPUCCH
    ResetPUCCH --> ResetUCI
```

**Sources:** [lib/scheduler/cell_scheduler.cpp:154-167]()

The `cell_resource_allocator` maintains a circular buffer of `SCHEDULER_MAX_K0 + SCHEDULER_MAX_K1` slots to accommodate:
- Future PDSCH allocations (k0 offset)
- Future HARQ-ACK feedback slots (k1 offset)
- Future PUSCH allocations (k2 offset)

**Skipped slot handling:**
If the scheduler detects a gap in slot sequence (e.g., due to real-time deadline miss), it clears the intermediate slots to maintain grid consistency [lib/scheduler/cell_scheduler.cpp:98-109]().

---

## Common Channel Scheduling

### SSB (Synchronization Signal Block) Scheduling

The `ssb_scheduler` generates SSB and MIB transmissions according to the cell configuration:

**SSB Configuration:**
- SSB periodicity (e.g., 20ms)
- SSB offset within period
- SSB pattern (which symbols/slots contain SSB)
- SSB beam directions (for multi-beam operation)

**Scheduling logic:**
- Determines if SSB should be transmitted in the current slot based on periodicity and pattern
- Allocates fixed time-frequency resources defined by SSB configuration
- Generates `ssb_information` PDU with MIB payload

**Sources:** [lib/scheduler/common_scheduling/ssb_scheduler.cpp]()

### SIB1 and SI Message Scheduling

The `si_scheduler` manages System Information Block transmission:

```mermaid
graph TB
    Config["SI Configuration<br/>(periodicity, window)"]
    Check["Check if SI window active"]
    PDCCH["Allocate PDCCH DCI 1_0"]
    PDSCH["Allocate PDSCH<br/>(Fixed MCS, RBs)"]
    Result["Add to result.dl.bc.sibs"]
    
    Config --> Check
    Check --> PDCCH
    PDCCH --> PDSCH
    PDSCH --> Result
```

**SIB1 scheduling:**
- Transmitted in SI-window with configured periodicity (typically 160ms)
- Uses DCI format 1_0 with SI-RNTI
- Fixed resource allocation parameters (MCS, PRBs)

**SI message scheduling:**
- Configured via `si_scheduling_update_request`
- Each SI message has its own window and periodicity
- Transmitted using SI-RNTI

**Sources:** [lib/scheduler/common_scheduling/si_scheduler.cpp](), [lib/scheduler/cell_scheduler.cpp:55-58]()

### PRACH (Physical Random Access Channel) Scheduling

The `prach_scheduler` identifies PRACH occasions in the slot:

**PRACH Configuration:**
- PRACH format (determines preamble length and bandwidth)
- PRACH configuration index (determines PRACH occasions)
- Frequency domain allocation
- Root sequence index

**Scheduling logic:**
- Checks if current slot contains PRACH occasions based on configuration index
- Generates `prach_occasion_info` PDU with time-frequency resources
- Marks resources as occupied in UL resource grid

**Sources:** [lib/scheduler/common_scheduling/prach_scheduler.cpp]()

### Random Access Scheduler

The `ra_scheduler` handles RAR (Random Access Response) and Msg3 scheduling:

```mermaid
flowchart TB
    RACH["RACH indication<br/>(detected preambles)"]
    Queue["Queue RAR for transmission"]
    CheckWin["Check RAR window"]
    AllocPDCCH["Allocate PDCCH DCI 1_0<br/>(RA-RNTI)"]
    AllocPDSCH["Allocate PDSCH for RAR"]
    AllocMsg3["Allocate UL grant for Msg3"]
    Result["Add to result.dl.rar_grants"]
    
    RACH --> Queue
    Queue --> CheckWin
    CheckWin --> AllocPDCCH
    AllocPDCCH --> AllocPDSCH
    AllocPDSCH --> AllocMsg3
    AllocMsg3 --> Result
```

**RAR scheduling constraints:**
- Must be transmitted within RAR window (typically 10ms)
- Uses DCI format 1_0 with RA-RNTI computed from RACH occasion
- RAR PDU contains timing advance, UL grant for Msg3, and temporary C-RNTI

**Msg3 scheduling:**
- Scheduled k2 slots after RAR transmission
- Uses fixed resource allocation (MCS, PRBs)
- Tracked via Msg3 HARQ process in `ra_scheduler`

**Sources:** [lib/scheduler/common_scheduling/ra_scheduler.cpp](), [lib/scheduler/cell_scheduler.cpp:66-70]()

### Paging Scheduler

The `paging_scheduler` handles paging message transmission:

**Paging Configuration:**
- Paging cycle (DRX cycle for paging)
- Number of paging frames per DRX cycle
- Paging frame offset

**Scheduling logic:**
- Calculates paging frame and paging occasion based on UE identity
- Allocates PDCCH DCI 1_0 with P-RNTI
- Allocates PDSCH for paging message
- Supports paging for multiple UEs in same paging occasion

**Sources:** [lib/scheduler/common_scheduling/paging_scheduler.cpp]()

---

## PDCCH Resource Allocation

The `pdcch_resource_allocator_impl` manages PDCCH resources (Control Channel Elements - CCEs) within CORESETs.

### PDCCH Allocation Architecture

```mermaid
graph TB
    subgraph "pdcch_resource_allocator_impl"
        SlotCtxt["pdcch_slot_allocator<br/>(per-slot context)"]
        
        subgraph "CORESET Management"
            CS0["CORESET#0<br/>(Common SS)"]
            CS1["CORESET#1<br/>(UE-dedicated)"]
        end
        
        subgraph "CCE Allocation"
            Monitor["Monitoring occasions<br/>(per SearchSpace)"]
            Candidates["PDCCH candidates<br/>(per aggregation level)"]
            CCEBitmap["CCE occupation bitmap"]
        end
    end
    
    SlotCtxt --> CS0
    SlotCtxt --> CS1
    Monitor --> Candidates
    Candidates --> CCEBitmap
```

**Sources:** [lib/scheduler/pdcch_scheduling/pdcch_resource_allocator_impl.h](), [lib/scheduler/pdcch_scheduling/pdcch_resource_allocator_impl.cpp]()

### CCE Allocation for Different RNTI Types

The PDCCH allocator supports multiple RNTI types with different allocation strategies:

| RNTI Type | DCI Format | SearchSpace | Aggregation Level | Method |
|-----------|-----------|-------------|-------------------|---------|
| **SI-RNTI** | 1_0 | Common (SS#0) | Fixed (4 or 8) | `alloc_pdcch_common()` |
| **RA-RNTI** | 1_0 | Common (SS#0) | Fixed (4 or 8) | `alloc_pdcch_common()` |
| **P-RNTI** | 1_0 | Common (SS#0) | Fixed (4 or 8) | `alloc_pdcch_common()` |
| **C-RNTI** | 1_0/1_1 (DL)<br/>0_0/0_1 (UL) | UE-dedicated (SS#2) | Dynamic | `alloc_dl_pdcch_ue()`<br/>`alloc_ul_pdcch_ue()` |

**Sources:** [lib/scheduler/pdcch_scheduling/pdcch_resource_allocator_impl.cpp]()

### CCE Search Algorithm

For UE-specific PDCCH allocation, the allocator follows TS 38.213 Section 10.1 to determine PDCCH candidates:

```mermaid
flowchart TB
    Input["aggregation_level<br/>rnti<br/>search_space_id"]
    Hash["Compute hash:<br/>Y_k = (A * Y_{k-1}) % D"]
    Candidates["Generate candidate positions<br/>for aggregation level"]
    CheckFree{"CCEs<br/>available?"}
    Allocate["Allocate CCEs"]
    Fail["Return nullptr"]
    
    Input --> Hash
    Hash --> Candidates
    Candidates --> CheckFree
    CheckFree -->|"Yes"| Allocate
    CheckFree -->|"No"| Fail
```

**Aggregation level selection:**
- Based on channel quality (CQI/SINR)
- Higher aggregation levels used for low channel quality
- Aggregation levels: 1, 2, 4, 8, 16 CCEs

**Sources:** [lib/scheduler/pdcch_scheduling/pdcch_resource_allocator_impl.cpp]()

### CORESET#0 and UE-Dedicated CORESET Coordination

When a UE uses a common search space (CSS) with UE-dedicated CORESET, the allocator enforces special rules:

**CORESET#0 boundary constraint:**
- If UE's dedicated SearchSpace is configured as CSS, allocations must stay within CORESET#0 CRB limits
- This ensures that UEs in fallback mode (using CSS) can receive grants
- Enforced in `ue_cell_grid_allocator` by intersecting CRB limits [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:262-288]()

**Sources:** [tests/unittests/scheduler/ue_scheduling/ue_grid_allocator_test.cpp:262-288]()

---

## Integration with UE Scheduler

The cell scheduler delegates UE-specific data scheduling to the `ue_scheduler`:

```mermaid
flowchart LR
    CellSched["cell_scheduler::run_slot()"]
    UESched["ue_scheduler::run_slot()"]
    EventMgr["ue_event_manager<br/>(process UE events)"]
    SliceSched["inter_slice_scheduler<br/>(slice priorities)"]
    IntraSched["intra_slice_scheduler<br/>(UE grants)"]
    GridAlloc["ue_cell_grid_allocator<br/>(resource allocation)"]
    
    CellSched --> UESched
    UESched --> EventMgr
    UESched --> SliceSched
    SliceSched --> IntraSched
    IntraSched --> GridAlloc
    GridAlloc -.uses.-> CellSched
```

**Division of responsibilities:**

**cell_scheduler:**
- Manages common channels (SSB, SIB, PRACH, RAR, Paging)
- Maintains resource grid
- Provides PDCCH, PUCCH, UCI allocators
- Ensures slot synchronization

**ue_scheduler:**
- Handles UE-specific events (BSR, CRC, UCI)
- Manages UE contexts and HARQ processes
- Implements scheduling policies
- Allocates UE DL/UL grants using resource grid

**Sources:** [lib/scheduler/cell_scheduler.cpp:92-147](), [lib/scheduler/ue_scheduling/ue_scheduler_impl.cpp:176-228]()

### Resource Grid Coordination

The UE scheduler accesses the cell resource grid via the `cell_resource_allocator` reference:

**Resource reservation flow:**
1. Common channel schedulers reserve resources first (SSB, SIB, PRACH, RAR, Paging)
2. UE scheduler queries available resources via `used_crbs()` / `used_prbs()`
3. UE scheduler allocates UE grants using `ue_cell_grid_allocator`
4. `ue_cell_grid_allocator` marks resources as occupied via `fill()`
5. Cell scheduler packages all PDUs into `sched_result` for MAC/PHY

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:175-228]()

---

## Metrics and Logging

### Scheduler Event Logger

The `scheduler_event_logger` captures scheduling events for debugging:

**Logged events:**
- UE creation, reconfiguration, deletion
- Buffer status updates (DL BO, UL BSR)
- HARQ feedback (CRC, UCI)
- Grant allocations (PDSCH, PUSCH)
- SRS and CSI reports

**Log levels:**
- **Info:** High-level events (UE add/remove, major configuration changes)
- **Debug:** Detailed per-slot events (grants, feedback, resource allocation)

**Sources:** [lib/scheduler/logging/scheduler_event_logger.h](), [lib/scheduler/logging/scheduler_event_logger.cpp]()

### Scheduler Result Logger

The `scheduler_result_logger` logs the final scheduling decisions for each slot:

**Logged information:**
- PDCCH allocations (DCI formats, RNTIs, CCE positions)
- PDSCH allocations (VRBs, MCS, TBS, UE identities)
- PUSCH allocations (VRBs, MCS, TBS, UE identities)
- PUCCH allocations (formats, resources, UCI bits)
- Common channel allocations (SSB, SIB, RAR, Paging)
- Slot processing latency

**Sources:** [lib/scheduler/logging/scheduler_result_logger.h](), [lib/scheduler/cell_scheduler.cpp:143]()

### Metrics Reporting

The `cell_metrics_handler` collects and reports scheduling metrics:

**Per-slot metrics:**
- Number of DL/UL grants
- Total scheduled bytes (DL/UL)
- PRB utilization (DL/UL)
- PDCCH utilization
- Grant allocation failures

**Per-UE metrics:**
- Throughput (DL/UL)
- Latency (buffer delay)
- CQI, RI, PMI reports
- HARQ BLER (DL/UL)
- Spectral efficiency

**Sources:** [lib/scheduler/logging/scheduler_metrics_handler.h](), [lib/scheduler/cell_scheduler.cpp:146]()

---

## Two-Stage Grant Allocation Model

The scheduler implements a two-stage allocation model to separate control-plane resource reservation from data-plane resource assignment. This design enables the scheduler to pre-select UEs with the highest priorities before determining the exact resource allocation for each.

```mermaid
flowchart TB
    Policy["Scheduling Policy<br/>(scheduler_time_rr/scheduler_time_qos)"]
    Stage1["Stage 1: Control Plane Reservation<br/>allocate_dl_grant() / allocate_ul_grant()"]
    Builder["Grant Builder<br/>(dl_newtx_grant_builder / ul_newtx_grant_builder)"]
    Stage2["Stage 2: Data Plane Assignment<br/>set_pdsch_params() / set_pusch_params()"]
    Grid["Resource Grid Update"]
    
    Policy -->|"Select UE candidates"| Stage1
    Stage1 -->|"Allocate PDCCH + UCI"| Builder
    Builder -->|"Return builder"| Policy
    Policy -->|"Compute VRBs"| Stage2
    Stage2 -->|"Mark resources"| Grid
    
    Stage1 -.->|"Reserves"| PDCCH["PDCCH CCEs"]
    Stage1 -.->|"Reserves"| UCI["UCI/PUCCH<br/>resources"]
    Stage2 -.->|"Allocates"| VRBs["PDSCH/PUSCH<br/>VRBs"]
```

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h:128-202](), [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:443-573]()

### Stage 1: Control Plane Reservation

In the first stage, the allocator reserves control-plane resources:

| Resource Type | Allocation Function | Purpose |
|--------------|-------------------|---------|
| **PDCCH** | `pdcch_resource_allocator::alloc_dl_pdcch_ue()` / `alloc_ul_pdcch_ue()` | Reserves CCEs for DCI transmission |
| **UCI** | `uci_allocator::alloc_harq_ack()` | Reserves PUCCH resources for HARQ-ACK feedback (DL only) |
| **HARQ** | `ue_cell_harq_manager::alloc_dl_harq()` / `alloc_ul_harq()` | Allocates HARQ process for the transmission |

The allocator returns a grant builder object (`dl_newtx_grant_builder` or `ul_newtx_grant_builder`) that defers the data-plane resource allocation. This allows the scheduling policy to:
1. Pre-select multiple UEs based on priority
2. Determine how to divide available resources among selected UEs
3. Optimize resource utilization before committing to specific RB allocations

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:136-156](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:441-464]()

### Stage 2: Data Plane Assignment

In the second stage, the scheduling policy calls methods on the grant builder to finalize resource allocation:

- **DL:** `dl_newtx_grant_builder::set_pdsch_params(vrbs, crbs, enable_interleaving)` [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:227-401]()
- **UL:** `ul_newtx_grant_builder::set_pusch_params(vrbs)` [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:568-800]()

These methods:
1. Build the DCI based on the selected VRBs and grant parameters
2. Populate the PDSCH/PUSCH PDU with codeword configuration
3. Mark the resource grid as occupied
4. Save grant parameters in the HARQ process for potential retransmissions

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:512-562]()

---

## DL Grant Allocation Architecture

```mermaid
graph TB
    subgraph "intra_slice_scheduler"
        SchedDL["schedule_dl_newtx_candidates()"]
        PrepDL["prepare_newtx_dl_candidates()"]
    end
    
    subgraph "ue_cell_grid_allocator"
        AllocDL["allocate_dl_grant(ue_newtx_dl_grant_request)"]
        SetupDL["setup_dl_grant_builder()"]
        SetPDSCH["set_pdsch_params()"]
    end
    
    subgraph "grant_params_selector"
        GetCtxt["get_newtx_dl_sched_context()"]
        CalcMCS["compute_newtx_required_mcs_and_prbs()"]
        CompVRBs["compute_newtx_dl_vrbs()"]
    end
    
    subgraph "Resource Allocators"
        PDCCH["pdcch_resource_allocator"]
        UCI["uci_allocator"]
        HARQ["ue_cell_harq_manager"]
    end
    
    SchedDL --> PrepDL
    PrepDL --> AllocDL
    AllocDL --> SetupDL
    SetupDL --> GetCtxt
    SetupDL --> PDCCH
    SetupDL --> UCI
    SetupDL --> HARQ
    GetCtxt --> CalcMCS
    SchedDL --> CompVRBs
    SchedDL --> SetPDSCH
```

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:443-573](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:136-225]()

### DL Allocation Flow

The DL allocation process follows these steps:

#### 1. Context Selection

`sched_helper::get_newtx_dl_sched_context()` determines the scheduling parameters:
- Selects search space (typically SearchSpace#2 for UE-dedicated)
- Chooses PDSCH time-domain resource (k0 offset, symbol allocation)
- Calculates recommended MCS based on CQI
- Determines number of layers (RI) from channel state
- Estimates required PRB count

**Sources:** [lib/scheduler/ue_scheduling/grant_params_selector.cpp:199-309]()

#### 2. PDCCH Allocation

The allocator calls `alloc_dl_pdcch()` which:
1. Determines aggregation level based on wideband CQI
2. Calls `pdcch_resource_allocator::alloc_dl_pdcch_ue()` to find available CCEs
3. Returns a pointer to `pdcch_dl_information` or failure status

```mermaid
flowchart LR
    Input["UE CQI + SearchSpace"]
    AggrLvl["Determine<br/>Aggregation Level"]
    FindCCE["Find Available CCEs<br/>in CORESET"]
    Alloc["Allocate PDCCH"]
    Fail["Return skip_slot or skip_ue"]
    
    Input --> AggrLvl
    AggrLvl --> FindCCE
    FindCCE -->|"CCEs available"| Alloc
    FindCCE -->|"No CCEs"| Fail
```

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:90-117]()

#### 3. UCI Allocation

The allocator calls `alloc_uci()` which:
1. Determines k1 candidates from the search space configuration
2. Calls `uci_allocator::alloc_harq_ack()` to reserve PUCCH resources
3. Returns `uci_allocation` with k1 value and PUCCH resource indicator

If UCI allocation fails, the PDCCH allocation is cancelled to maintain atomicity.

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:119-134]()

#### 4. HARQ Process Allocation

For new transmissions:
- Calls `ue_cell_harq_manager::alloc_dl_harq()` with PDSCH slot and k1 offset
- Stores the HARQ-ACK bit index from UCI allocation

For retransmissions:
- Uses existing HARQ process handle
- Calls `dl_harq_process::new_retx()` to update slot and UCI information

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:204-218]()

#### 5. Grant Builder Return

The allocator creates a `dl_grant_info` structure and returns it wrapped in a `dl_newtx_grant_builder`, which provides:
- `recommended_vrbs(used_vrbs, max_nof_rbs)` - Suggests VRB allocation
- `set_pdsch_params(vrbs, crbs, enable_interleaving)` - Finalizes the grant
- Context accessors for the scheduling policy

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h:128-165]()

#### 6. PDSCH Parameter Setting

When the policy calls `set_pdsch_params()`:

1. **MCS/TBS Calculation:**
   - For new Tx: Calls `calculate_dl_mcs_tbs()` which accounts for CSI-RS overhead and DC offset [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:49-88]()
   - For reTx: Retrieves MCS/TBS from HARQ process

2. **Resource Grid Marking:**
   - Calls `resource_grid::fill()` with CRB intervals and symbol allocation
   - Marks both VRB intervals if interleaving is enabled

3. **DCI Building:**
   - Calls `build_dci_f1_0_c_rnti()` or `build_dci_f1_1_c_rnti()` based on DCI format
   - Fills DCI fields: frequency allocation, time allocation, MCS, RV, NDI, HARQ ID, k1, DAI, TPC

4. **PDSCH PDU Population:**
   - Calls `build_pdsch_f1_0_c_rnti()` or `build_pdsch_f1_1_c_rnti()`
   - Configures codewords, DMRS, PRB bundling, antenna ports

5. **Transport Block Building:**
   - For new Tx: Calls `build_dl_transport_block_info()` to select logical channels [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:387-393]()
   - Prioritizes GBR bearers over non-GBR bearers

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:227-401]()

---

## UL Grant Allocation Architecture

```mermaid
graph TB
    subgraph "intra_slice_scheduler"
        SchedUL["schedule_ul_newtx_candidates()"]
        PrepUL["prepare_newtx_ul_candidates()"]
    end
    
    subgraph "ue_cell_grid_allocator"
        AllocUL["allocate_ul_grant(ue_newtx_ul_grant_request)"]
        SetupUL["setup_ul_grant_builder()"]
        SetPUSCH["set_pusch_params()"]
    end
    
    subgraph "grant_params_selector"
        GetULCtxt["get_newtx_ul_sched_context()"]
        CalcULMCS["compute_newtx_required_mcs_and_prbs()"]
        CompULVRBs["compute_newtx_ul_vrbs()"]
    end
    
    subgraph "Resource Allocators"
        PDCCHUL["pdcch_resource_allocator"]
        HARQUL["ue_cell_harq_manager"]
        UCIALLOC["uci_allocator"]
    end
    
    SchedUL --> PrepUL
    PrepUL --> AllocUL
    AllocUL --> SetupUL
    SetupUL --> GetULCtxt
    SetupUL --> PDCCHUL
    SetupUL --> HARQUL
    GetULCtxt --> CalcULMCS
    SchedUL --> CompULVRBs
    SchedUL --> SetPUSCH
    SetPUSCH --> UCIALLOC
```

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:575-673](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:441-566]()

### UL Allocation Flow

#### 1. Context Selection

`sched_helper::get_newtx_ul_sched_context()` determines:
- Search space and PUSCH time-domain resource (k2 offset)
- DCI format (F0_0 or F0_1)
- Number of layers from channel state
- UCI bits to multiplex (HARQ-ACK, CSI)
- PUSCH configuration parameters (DMRS, transform precoding, MCS table)

The function computes `pusch_config_params` which includes:
- Symbol allocation
- DMRS configuration and overhead
- Number of overhead PRBs
- MCS table (QAM64, QAM256, or QAM64 Low SE)
- Transform precoder settings
- Number of layers
- UCI bit counts for rate matching

**Sources:** [lib/scheduler/ue_scheduling/grant_params_selector.cpp:311-442]()

#### 2. PDCCH Allocation

Similar to DL, but calls `pdcch_resource_allocator::alloc_ul_pdcch_ue()`:
- Determines aggregation level based on effective CQI
- Reserves CCEs in CORESET
- Skips allocation if UE has HARQ-ACK on common PUCCH resources (collision avoidance)

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:530-548]()

#### 3. HARQ Process Allocation

For new transmissions:
- Calls `ue_cell_harq_manager::alloc_ul_harq()` with PUSCH slot

For retransmissions:
- Uses existing HARQ process handle
- Calls `ul_harq_process::new_retx()` to update slot

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:550-559]()

#### 4. PUSCH Parameter Setting

When the policy calls `set_pusch_params()`:

1. **MCS/TBS Calculation:**
   - For new Tx: Calls `compute_ul_mcs_tbs()` which considers:
     - PHR limits via `pusch_power_controller::adapt_pusch_prbs_to_phr()` [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:164]()
     - Effective code rate validation
     - Transform precoder PRB constraints
   - For reTx: Retrieves MCS/TBS from HARQ process

2. **DAI Calculation:**
   - Computes total DAI for multiplexed HARQ-ACK bits
   - Follows TS 38.213 Table 9.1.3-2 encoding [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:674-681]()

3. **TPC Computation:**
   - Calls `pusch_power_controller::compute_tpc_command()` [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:685-686]()

4. **DCI Building:**
   - Calls `build_dci_f0_0_c_rnti()` or `build_dci_f0_1_c_rnti()`
   - Fills DCI fields: frequency allocation, time allocation, MCS, RV, NDI, HARQ ID, DAI, TPC

5. **PUSCH PDU Population:**
   - Calls `build_pusch_f0_0_c_rnti()` or `build_pusch_f0_1_c_rnti()`
   - Configures DMRS, transform precoding, UCI multiplexing

6. **UCI Multiplexing:**
   - Calls `uci_allocator::multiplex_uci_on_pusch()` to move pending UCI from PUCCH to PUSCH [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:768]()

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:568-800]()

---

## Grant Parameter Selection

### MCS Selection Strategy

The link adaptation controller determines MCS based on channel quality feedback:

```mermaid
flowchart TB
    Input["Channel State<br/>(CQI, RI, PMI)"]
    OLLA{"OLLA<br/>Enabled?"}
    Offset["Apply OLLA Offset"]
    BaseMCS["Calculate Base MCS<br/>from CQI"]
    Adjust["Apply Adjustments<br/>(CSI-RS overhead,<br/>DC offset)"]
    Final["Final MCS"]
    
    Input --> OLLA
    OLLA -->|"Yes"| Offset
    OLLA -->|"No"| BaseMCS
    Offset --> BaseMCS
    BaseMCS --> Adjust
    Adjust --> Final
```

**Downlink MCS calculation:**
- `link_adaptation_controller::calculate_dl_mcs()` computes base MCS from CQI
- CSI-RS overhead reduces MCS by 1 if CSI-RS is present in the slot [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:56-71]()
- Maximum MCS is capped based on MCS table when CSI-RS is present
- OLLA (Outer Loop Link Adaptation) offset adjusts MCS based on ACK/NACK history

**Uplink MCS calculation:**
- `link_adaptation_controller::calculate_ul_mcs()` considers SNR and transform precoding
- Different MCS tables for transform precoding (limited to QAM64)

**Sources:** [lib/scheduler/ue_scheduling/grant_params_selector.cpp:47-79](), [lib/scheduler/ue_scheduling/grant_params_selector.cpp:139-197]()

### PRB Calculation

The PRB calculator determines the number of PRBs required for a given payload size:

**Inputs:**
- Pending bytes to transmit
- Number of OFDM symbols
- Number of DMRS symbols per PRB
- Number of overhead PRBs
- MCS (modulation scheme and spectral efficiency)
- Number of layers

**Algorithm:**
1. Calculate total number of REs per PRB: `symbols_per_rb = (nof_symbols - nof_dmrs) * NOF_SUBCARRIERS_PER_RB`
2. Compute REs needed: `nof_res = pending_bits / (spectral_efficiency * nof_layers)`
3. Calculate PRBs: `nof_prbs = ceil(nof_res / symbols_per_rb) + nof_oh_prb`

**Constraints applied:**
- Minimum PRB limit from expert configuration
- Maximum PRB limit from BWP size and expert configuration
- PHR-based PRB reduction for UL (to avoid exceeding max TX power)
- Transform precoder PRB validity check for UL

**Sources:** [lib/scheduler/support/prbs_calculator.h](), [lib/scheduler/ue_scheduling/grant_params_selector.cpp:56-78](), [lib/scheduler/ue_scheduling/grant_params_selector.cpp:150-196]()

### Expert Configuration Limits

The scheduler expert configuration provides limits on grant sizing:

| Parameter | Description | Applied In |
|-----------|-------------|-----------|
| `pdsch_nof_rbs` | Min/max PRBs for PDSCH | DL parameter selection |
| `pusch_nof_rbs` | Min/max PRBs for PUSCH | UL parameter selection |
| `pdsch_crb_limits` | CRB range for PDSCH allocation | DL VRB selection |
| `pusch_crb_limits` | CRB range for PUSCH allocation | UL VRB selection |
| `max_pdschs_per_slot` | Maximum DL grants per slot | Allocation loop termination |
| `max_puschs_per_slot` | Maximum UL grants per slot | Allocation loop termination |

The allocator applies these limits in `get_newtx_dl_sched_context()` and `get_newtx_ul_sched_context()` by intersecting:
- BWP limits
- Expert configuration limits
- RRM policy grant size limits

**Sources:** [lib/scheduler/ue_scheduling/grant_params_selector.cpp:232-239](), [tests/unittests/scheduler/ue_scheduling/ue_grid_allocator_test.cpp:598-652]()

---

## VRB Allocation and Resource Grid Management

### VRB Selection Algorithm

The scheduler uses helper functions to select VRBs from the available resource grid:

```mermaid
flowchart LR
    Start["Used VRB Bitmap"]
    Find["Find Contiguous<br/>Free VRBs"]
    Check{"Meets Min<br/>Size?"}
    Expand{"Can Expand<br/>to Max?"}
    Return["Return VRB Interval"]
    Fail["Return Empty"]
    
    Start --> Find
    Find --> Check
    Check -->|"No"| Fail
    Check -->|"Yes"| Expand
    Expand -->|"Yes"| Return
    Expand -->|"No"| Return
```

**DL VRB selection** (`compute_newtx_dl_vrbs`):
1. Finds the first available VRB interval that fits within `dl_crb_lims`
2. Checks if interval meets minimum RB requirement
3. Expands interval up to maximum RB requirement if contiguous VRBs are available
4. Returns interval capped at `max_nof_rbs` parameter

**UL VRB selection** (`compute_newtx_ul_vrbs`):
- Similar to DL but operates within `ul_crb_lims`
- No VRB-to-PRB interleaving (always non-interleaved mapping)

**Sources:** [lib/scheduler/ue_scheduling/grant_params_selector.cpp:568-621](), [lib/scheduler/ue_scheduling/grant_params_selector.cpp:661-707]()

### VRB-to-PRB Mapping

For downlink, two mapping modes are supported:

| Mode | VRB-to-PRB Mapping | Use Case |
|------|-------------------|----------|
| **Non-interleaved** | VRB = PRB | Standard allocation |
| **Interleaved** | VRB mapped via interleaver | Frequency diversity |

When interleaving is enabled:
- `vrb_to_prb_mapper::get_interleaving_mapping()` provides the interleaver
- Returns two disjoint PRB intervals for a given VRB interval
- Both PRB intervals are converted to CRBs and marked in resource grid

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:544-549](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:429-434]()

### Resource Grid Tracking

The `cell_resource_allocator` maintains per-slot resource grids:

**DL Resource Grid:**
- Tracks used CRBs per symbol for PDSCH allocations
- Collision detection via `dl_res_grid.collides(scs, symbols, crbs)`
- Resource marking via `dl_res_grid.fill(grant_info)`

**UL Resource Grid:**
- Tracks used CRBs per symbol for PUSCH allocations
- Separate tracking from DL grid
- Similar collision detection and marking APIs

The scheduler maintains a `used_dl_vrbs` and `used_ul_vrbs` bitmap that is updated incrementally as grants are allocated within a slot. This allows the scheduler to:
1. Quickly check VRB availability during candidate evaluation
2. Avoid resource conflicts between multiple UE grants
3. Coordinate allocation across different phases (reTx, newTx)

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:175-228](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:261-291](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:657-663]()

---

## Retransmission Grant Allocation

Retransmission grants follow a simplified allocation path:

```mermaid
flowchart TB
    RetxReq["Retransmission Request<br/>(HARQ handle)"]
    GetCtxt["get_retx_dl_sched_context() /<br/>get_retx_ul_sched_context()"]
    CheckSym{"Same Symbol<br/>Count?"}
    CompVRB["compute_retx_dl_vrbs() /<br/>compute_retx_ul_vrbs()"]
    AllocCtrl["Allocate PDCCH + UCI"]
    SetParams["set_pdsch_params() /<br/>set_pusch_params()"]
    
    RetxReq --> GetCtxt
    GetCtxt --> CheckSym
    CheckSym -->|"No"| Fail["Skip Retx"]
    CheckSym -->|"Yes"| CompVRB
    CompVRB --> AllocCtrl
    AllocCtrl --> SetParams
```

**Key differences from new transmissions:**

1. **Fixed Parameters:**
   - MCS, TBS, and number of layers are retrieved from HARQ process
   - Number of symbols must match original transmission
   - Same time-domain resource allocation

2. **VRB Selection:**
   - Attempts to allocate same number of PRBs as original transmission
   - Falls back to available VRBs if exact match not possible
   - For DL: `compute_retx_dl_vrbs()` [lib/scheduler/ue_scheduling/grant_params_selector.cpp:623-659]()
   - For UL: `compute_retx_ul_vrbs()` [lib/scheduler/ue_scheduling/grant_params_selector.cpp:709-753]()

3. **RV Sequence:**
   - Redundancy version (RV) is incremented per HARQ attempt
   - Follows sequence: 0 → 2 → 3 → 1

4. **Priority:**
   - Retransmissions are scheduled before new transmissions
   - Ensures HARQ processes don't timeout

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:403-439](), [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp:466-494](), [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:290-337]()

---

## Integration with Scheduling Policies

The resource allocation system integrates with scheduling policies through a well-defined interface:

### Policy-Driven Two-Stage Allocation

**Stage 1:** Policy calls `allocate_dl_grant()` or `allocate_ul_grant()` for candidate UEs:

```cpp
// intra_slice_scheduler creates grant builders
auto result = ue_alloc.allocate_dl_grant(ue_newtx_dl_grant_request{
    .user = *ue_candidate.ue,
    .pdsch_slot = pdsch_slot,
    .pending_bytes = ue_candidate.pending_bytes,
    .interleaving_enabled = false
});

if (result.has_value()) {
    pending_dl_newtxs.push_back(std::move(result.value()));
}
```

**Stage 2:** Policy computes resource distribution and finalizes grants:

```cpp
// Compute max RBs per grant based on available resources
max_rbs_per_grant = rbs_to_alloc / pending_dl_newtxs.size();

for (auto& grant_builder : pending_dl_newtxs) {
    vrb_interval alloc_vrbs = grant_builder.recommended_vrbs(used_dl_vrbs, max_rbs_per_grant);
    grant_builder.set_pdsch_params(alloc_vrbs, alloc_crbs, enable_interleaving);
    used_dl_vrbs.fill(alloc_vrbs.start(), alloc_vrbs.stop());
}
```

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:476-506](), [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:516-562]()

### Allocation Status Feedback

The allocator provides detailed failure reasons to guide policy decisions:

**DL Failure Causes:**
- `other` - General failure (invalid parameters)
- `skip_slot` - Resource exhaustion, stop allocating in this slot
- `pdcch_alloc_failed` - No PDCCH resources available
- `uci_alloc_failed` - No UCI/PUCCH resources available

**UL Failure Causes:**
- `success` - Allocation succeeded
- `skip_slot` - Resource exhaustion
- `skip_ue` - UE-specific constraint (e.g., PUCCH collision)
- `invalid_params` - Invalid configuration

The policy uses these signals to:
- Terminate allocation when slot is full (`skip_slot`)
- Try next UE candidate when current UE cannot be scheduled (`skip_ue`)
- Adjust allocation strategy when PUCCH is saturated (`uci_alloc_failed`)

**Sources:** [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h:85-100](), [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:493-505]()

### Fairness and Resource Distribution

The two-stage model enables fair resource distribution:

1. **Pre-selection Phase:** Policy evaluates all candidates and ranks by priority
2. **Resource Reservation:** Allocator reserves control resources for top-N UEs
3. **Data Allocation:** Policy divides available PRBs equally among selected UEs
4. **Remainder Handling:** Last UE receives any remaining PRBs

This approach ensures:
- High-priority UEs are not starved by early greedy allocation
- Control-plane capacity limits are respected
- Data-plane resources are distributed fairly among selected UEs

**Sources:** [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:461-489](), [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp:512-562]()

---

# Page: UE Scheduling and RAN Slicing

# Scheduling Policies and Slicing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/adt/slotted_vector.h](include/srsran/adt/slotted_vector.h)
- [lib/scheduler/policy/scheduler_policy.h](lib/scheduler/policy/scheduler_policy.h)
- [lib/scheduler/policy/scheduler_time_qos.cpp](lib/scheduler/policy/scheduler_time_qos.cpp)
- [lib/scheduler/policy/scheduler_time_qos.h](lib/scheduler/policy/scheduler_time_qos.h)
- [lib/scheduler/policy/scheduler_time_rr.cpp](lib/scheduler/policy/scheduler_time_rr.cpp)
- [lib/scheduler/policy/scheduler_time_rr.h](lib/scheduler/policy/scheduler_time_rr.h)
- [lib/scheduler/slicing/inter_slice_scheduler.cpp](lib/scheduler/slicing/inter_slice_scheduler.cpp)
- [lib/scheduler/slicing/inter_slice_scheduler.h](lib/scheduler/slicing/inter_slice_scheduler.h)
- [lib/scheduler/slicing/ran_slice_candidate.h](lib/scheduler/slicing/ran_slice_candidate.h)
- [lib/scheduler/slicing/ran_slice_id.h](lib/scheduler/slicing/ran_slice_id.h)
- [lib/scheduler/slicing/ran_slice_instance.cpp](lib/scheduler/slicing/ran_slice_instance.cpp)
- [lib/scheduler/slicing/ran_slice_instance.h](lib/scheduler/slicing/ran_slice_instance.h)
- [lib/scheduler/slicing/slice_ue_repository.cpp](lib/scheduler/slicing/slice_ue_repository.cpp)
- [lib/scheduler/slicing/slice_ue_repository.h](lib/scheduler/slicing/slice_ue_repository.h)
- [lib/scheduler/ue_scheduling/grant_params_selector.cpp](lib/scheduler/ue_scheduling/grant_params_selector.cpp)
- [lib/scheduler/ue_scheduling/grant_params_selector.h](lib/scheduler/ue_scheduling/grant_params_selector.h)
- [lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp](lib/scheduler/ue_scheduling/intra_slice_scheduler.cpp)
- [lib/scheduler/ue_scheduling/intra_slice_scheduler.h](lib/scheduler/ue_scheduling/intra_slice_scheduler.h)
- [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp](lib/scheduler/ue_scheduling/ue_cell_grid_allocator.cpp)
- [lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h](lib/scheduler/ue_scheduling/ue_cell_grid_allocator.h)
- [tests/unittests/scheduler/policy/scheduler_policy_test.cpp](tests/unittests/scheduler/policy/scheduler_policy_test.cpp)
- [tests/unittests/scheduler/slicing/slice_scheduler_test.cpp](tests/unittests/scheduler/slicing/slice_scheduler_test.cpp)
- [tests/unittests/scheduler/ue_scheduling/ue_configuration_test.cpp](tests/unittests/scheduler/ue_scheduling/ue_configuration_test.cpp)
- [tests/unittests/scheduler/ue_scheduling/ue_grid_allocator_test.cpp](tests/unittests/scheduler/ue_scheduling/ue_grid_allocator_test.cpp)

</details>



This page documents the scheduling policy system and RAN slicing mechanisms within the srsRAN scheduler. Scheduling policies determine how UEs are prioritized for resource allocation, while the intra-slice scheduler coordinates policy-based scheduling within RAN slices. The system supports multiple policy implementations including time-domain round-robin (`scheduler_time_rr`) and QoS-aware scheduling (`scheduler_time_qos`).

For resource allocation mechanics, see [Resource Allocation and Grant Selection](#5.2). For cell and UE repository management, see [Cell Configuration](#5.5).

## System Architecture

The scheduling policy system operates within the intra-slice scheduler, determining UE prioritization for resource allocation. Policies are instantiated per RAN slice and interact with the resource allocation subsystem to schedule UEs based on channel state, QoS requirements, and fairness constraints.

```mermaid
graph TB
    subgraph "Policy System"
        POLICY_IF["scheduler_policy<br/>(scheduler_policy.h)"]
        TIME_RR["scheduler_time_rr<br/>(scheduler_time_rr.h)"]
        TIME_QOS["scheduler_time_qos<br/>(scheduler_time_qos.h)"]
        FACTORY["create_scheduler_strategy()<br/>(scheduler_policy_factory.cpp)"]
    end
    
    subgraph "Slice Scheduling"
        INTER_SLICE["inter_slice_scheduler<br/>(inter_slice_scheduler.h)"]
        INTRA_SLICE["intra_slice_scheduler<br/>(intra_slice_scheduler.cpp)"]
        SLICE_UE_REPO["slice_ue_repository<br/>(slice_ue_repository.h)"]
        RAN_SLICE["ran_slice_instance<br/>(ran_slice_instance.h)"]
    end
    
    subgraph "Resource Allocation"
        UE_ALLOC["ue_cell_grid_allocator<br/>(ue_cell_grid_allocator.cpp)"]
        PDCCH_ALLOC["pdcch_resource_allocator"]
        UCI_ALLOC["uci_allocator"]
    end
    
    subgraph "UE Context"
        SLICE_UE["slice_ue<br/>(slice_ue_repository.h)"]
        UE["ue<br/>(ue.h)"]
        UE_CELL["ue_cell<br/>(ue_cell.h)"]
    end
    
    FACTORY --> TIME_RR
    FACTORY --> TIME_QOS
    TIME_RR -.implements.-> POLICY_IF
    TIME_QOS -.implements.-> POLICY_IF
    
    INTER_SLICE --> RAN_SLICE
    RAN_SLICE --> POLICY_IF
    RAN_SLICE --> SLICE_UE_REPO
    
    INTRA_SLICE --> POLICY_IF
    INTRA_SLICE --> UE_ALLOC
    INTRA_SLICE --> SLICE_UE_REPO
    
    UE_ALLOC --> PDCCH_ALLOC
    UE_ALLOC --> UCI_ALLOC
    
    SLICE_UE_REPO --> SLICE_UE
    SLICE_UE --> UE
    UE --> UE_CELL
```

**Scheduling Policy and Slicing Architecture**

Sources: [lib/scheduler/policy/scheduler_policy.h:53-87](), [lib/scheduler/policy/scheduler_policy_factory.cpp:29-39](), [lib/scheduler/ue_scheduling/intra_slice_scheduler.h:36-59]()

## Scheduler Policy Interface

The `scheduler_policy` abstract base class defines the interface that all scheduling policies must implement. Policies are responsible for computing UE priorities for both downlink and uplink scheduling.

```mermaid
graph TB
    subgraph "scheduler_policy Interface"
        POLICY_IF["scheduler_policy"]
        ADD_UE["add_ue(du_ue_index_t)"]
        REM_UE["rem_ue(du_ue_index_t)"]
        COMPUTE_DL["compute_ue_dl_priorities(pdcch_slot, pdsch_slot, candidates)"]
        COMPUTE_UL["compute_ue_ul_priorities(pdcch_slot, pusch_slot, candidates)"]
        SAVE_DL["save_dl_newtx_grants(dl_grants)"]
        SAVE_UL["save_ul_newtx_grants(ul_grants)"]
    end
    
    subgraph "UE Candidate Structure"
        CANDIDATE["ue_newtx_candidate"]
        UE_PTR["slice_ue* ue"]
        UE_CC_PTR["ue_cell* ue_cc"]
        PENDING["unsigned pending_bytes"]
        PRIORITY["ue_sched_priority priority"]
    end
    
    subgraph "Priority Values"
        FORBID["forbid_sched_priority = lowest()"]
        LOWEST["lowest_sched_priority"]
        MAX["max_sched_priority = max()"]
    end
    
    POLICY_IF --> ADD_UE
    POLICY_IF --> REM_UE
    POLICY_IF --> COMPUTE_DL
    POLICY_IF --> COMPUTE_UL
    POLICY_IF --> SAVE_DL
    POLICY_IF --> SAVE_UL
    
    COMPUTE_DL --> CANDIDATE
    COMPUTE_UL --> CANDIDATE
    
    CANDIDATE --> UE_PTR
    CANDIDATE --> UE_CC_PTR
    CANDIDATE --> PENDING
    CANDIDATE --> PRIORITY
    
    PRIORITY --> FORBID
    PRIORITY --> LOWEST
    PRIORITY --> MAX
```

**Scheduler Policy Interface and UE Candidate Structure**

| Method | Purpose | Parameters |
|--------|---------|------------|
| `add_ue()` | Register a new UE with the policy | `ue_index` |
| `rem_ue()` | Deregister a UE from the policy | `ue_index` |
| `compute_ue_dl_priorities()` | Assign DL priorities to UE candidates | `pdcch_slot`, `pdsch_slot`, `ue_candidates` |
| `compute_ue_ul_priorities()` | Assign UL priorities to UE candidates | `pdcch_slot`, `pusch_slot`, `ue_candidates` |
| `save_dl_newtx_grants()` | Update policy state with DL grant results | `dl_grants` |
| `save_ul_newtx_grants()` | Update policy state with UL grant results | `ul_grants` |

The `ue_newtx_candidate` structure passed to priority computation methods contains UE context pointers, pending bytes, and a mutable `priority` field that policies update. Special priority values include `forbid_sched_priority` (UE must not be scheduled) and `max_sched_priority` (highest priority).

Sources: [lib/scheduler/policy/scheduler_policy.h:28-87]()

## Time-Domain Round-Robin Policy

The `scheduler_time_rr` class implements a simple time-domain round-robin scheduling policy that ensures fairness by tracking the allocation count for each UE and prioritizing UEs that have waited the longest.

```mermaid
graph TB
    subgraph "scheduler_time_rr State"
        TIME_RR["scheduler_time_rr"]
        DL_LAST["ue_last_dl_alloc_count[MAX_NOF_DU_UES]"]
        UL_LAST["ue_last_ul_alloc_count[MAX_NOF_DU_UES]"]
        DL_COUNT["dl_alloc_count"]
        UL_COUNT["ul_alloc_count"]
    end
    
    subgraph "DL Priority Computation"
        COMPUTE_DL["compute_ue_dl_priorities()"]
        DL_PRIO_CALC["priority = dl_alloc_count - ue_last_dl_alloc_count[ue_index]"]
    end
    
    subgraph "UL Priority Computation"
        COMPUTE_UL["compute_ue_ul_priorities()"]
        UL_PRIO_CALC["priority = ul_alloc_count - ue_last_ul_alloc_count[ue_index]"]
    end
    
    subgraph "Grant Tracking"
        SAVE_DL["save_dl_newtx_grants()"]
        SAVE_UL["save_ul_newtx_grants()"]
        UPDATE_DL["ue_last_dl_alloc_count[ue_index] = dl_alloc_count<br/>++dl_alloc_count"]
        UPDATE_UL["ue_last_ul_alloc_count[ue_index] = ul_alloc_count<br/>++ul_alloc_count"]
    end
    
    TIME_RR --> DL_LAST
    TIME_RR --> UL_LAST
    TIME_RR --> DL_COUNT
    TIME_RR --> UL_COUNT
    
    COMPUTE_DL --> DL_PRIO_CALC
    DL_PRIO_CALC --> DL_LAST
    DL_PRIO_CALC --> DL_COUNT
    
    COMPUTE_UL --> UL_PRIO_CALC
    UL_PRIO_CALC --> UL_LAST
    UL_PRIO_CALC --> UL_COUNT
    
    SAVE_DL --> UPDATE_DL
    SAVE_UL --> UPDATE_UL
    UPDATE_DL --> DL_LAST
    UPDATE_DL --> DL_COUNT
    UPDATE_UL --> UL_LAST
    UPDATE_UL --> UL_COUNT
```

**Time-Domain Round-Robin Policy State and Operations**

### Round-Robin Priority Algorithm

The round-robin policy computes UE priority as the difference between the current allocation count and the last allocation count for that UE:

```
DL priority = dl_alloc_count - ue_last_dl_alloc_count[ue_index]
UL priority = ul_alloc_count - ue_last_ul_alloc_count[ue_index]
```

This ensures that UEs with the longest time since their last allocation receive the highest priority. When multiple UEs have no allocations, they are prioritized in increasing order of UE index.

| Operation | Implementation | Location |
|-----------|----------------|----------|
| Compute DL priorities | `priority = dl_alloc_count - ue_last_dl_alloc_count[ue_index]` | [lib/scheduler/policy/scheduler_time_rr.cpp:30-39]() |
| Compute UL priorities | `priority = ul_alloc_count - ue_last_ul_alloc_count[ue_index]` | [lib/scheduler/policy/scheduler_time_rr.cpp:41-49]() |
| Save DL grants | Update `ue_last_dl_alloc_count`, increment `dl_alloc_count` | [lib/scheduler/policy/scheduler_time_rr.cpp:51-62]() |
| Save UL grants | Update `ue_last_ul_alloc_count`, increment `ul_alloc_count` | [lib/scheduler/policy/scheduler_time_rr.cpp:64-75]() |

Sources: [lib/scheduler/policy/scheduler_time_rr.h:30-60](), [lib/scheduler/policy/scheduler_time_rr.cpp:28-75]()

## Time-Domain QoS-Aware Policy

The `scheduler_time_qos` class implements a QoS-aware scheduling policy that combines proportional fairness with QoS parameters including GBR (Guaranteed Bit Rate), priority levels, and packet delay budget (PDB).

```mermaid
graph TB
    subgraph "scheduler_time_qos State"
        TIME_QOS["scheduler_time_qos"]
        PARAMS["time_qos_scheduler_config params"]
        UE_HISTORY["ue_history_db[MAX_NOF_DU_UES]"]
        LAST_PDSCH["last_pdsch_slot"]
        LAST_PUSCH["last_pusch_slot"]
    end
    
    subgraph "Per-UE Context (ue_ctxt)"
        UE_CTXT["ue_ctxt"]
        DL_PRIO["double dl_prio"]
        UL_PRIO["double ul_prio"]
        DL_AVG_RATE["exp_average_fast_start<double> total_dl_avg_rate_"]
        UL_AVG_RATE["exp_average_fast_start<double> total_ul_avg_rate_"]
        DL_SUM["unsigned dl_sum_alloc_bytes"]
        UL_SUM["unsigned ul_sum_alloc_bytes"]
    end
    
    subgraph "QoS Weight Computation"
        PF_WEIGHT["Proportional Fair Weight<br/>estim_rate / pow(avg_rate, fairness_coeff)"]
        GBR_WEIGHT["GBR Weight<br/>sum(gbr_dl / dl_avg_rate per LC)"]
        PRIO_WEIGHT["Priority Weight<br/>(max_prio - min_prio) / max_prio"]
        DELAY_WEIGHT["Delay Weight<br/>sum(hol_delay_ms / pdb per LC)"]
        COMBINED["combined = gbr * pf * prio * delay"]
    end
    
    subgraph "Configuration Parameters"
        FAIRNESS["pf_fairness_coeff"]
        GBR_EN["gbr_enabled"]
        PRIO_EN["priority_enabled"]
        PDB_EN["pdb_enabled"]
        COMBINE_FN["combine_function_type"]
    end
    
    TIME_QOS --> PARAMS
    TIME_QOS --> UE_HISTORY
    TIME_QOS --> LAST_PDSCH
    TIME_QOS --> LAST_PUSCH
    
    UE_HISTORY --> UE_CTXT
    UE_CTXT --> DL_PRIO
    UE_CTXT --> UL_PRIO
    UE_CTXT --> DL_AVG_RATE
    UE_CTXT --> UL_AVG_RATE
    UE_CTXT --> DL_SUM
    UE_CTXT --> UL_SUM
    
    DL_PRIO --> COMBINED
    COMBINED --> PF_WEIGHT
    COMBINED --> GBR_WEIGHT
    COMBINED --> PRIO_WEIGHT
    COMBINED --> DELAY_WEIGHT
    
    PARAMS --> FAIRNESS
    PARAMS --> GBR_EN
    PARAMS --> PRIO_EN
    PARAMS --> PDB_EN
    PARAMS --> COMBINE_FN
```

**Time-Domain QoS Policy State and Weight Computation**

### QoS Priority Computation

The QoS-aware policy computes UE priority by combining multiple weighted metrics:

| Metric | Purpose | Formula |
|--------|---------|---------|
| **Proportional Fair (PF)** | Balance throughput and fairness | `estim_rate / pow(avg_rate, fairness_coeff)` |
| **GBR Weight** | Prioritize GBR flows below target rate | `sum(gbr_dl / dl_avg_rate)` per LC |
| **Priority Weight** | Account for QoS and ARP priority levels | `(max_combined_prio - min_combined_prio) / max_combined_prio` |
| **Delay Weight** | Prioritize flows exceeding PDB | `sum(hol_delay_ms / pdb)` per LC |
| **Combined** | Final priority value | `gbr_weight * pf_weight * prio_weight * delay_weight` |

### Proportional Fair Metric

The proportional fair metric is computed as:

```
pf_weight = estim_rate / pow(avg_rate, fairness_coeff)
```

Where:
- `estim_rate` is the estimated instantaneous rate based on CQI/RI and grant parameters
- `avg_rate` is the exponential moving average of achieved throughput
- `fairness_coeff` controls the balance between throughput maximization (low values) and fairness (high values)

For very high fairness coefficients (≥ 10), the implementation uses a simplified formula to avoid precision issues:

```
pf_weight = 1 / avg_rate  // When fairness_coeff >= MAX_PF_COEFF
```

Sources: [lib/scheduler/policy/scheduler_time_qos.cpp:106-125](), [lib/scheduler/policy/scheduler_time_qos.h:32-108]()

### DL QoS Weight Computation

For downlink scheduling, the policy computes QoS weights by examining all logical channels of the UE:

```mermaid
sequenceDiagram
    participant POLICY as scheduler_time_qos
    participant UE_CTXT as ue_ctxt
    participant SLICE_UE as slice_ue
    participant LC as logical_channel_config
    
    POLICY->>UE_CTXT: compute_dl_prio(slice_ue, pdcch_slot, pdsch_slot)
    UE_CTXT->>SLICE_UE: logical_channels()
    
    loop For each logical channel
        UE_CTXT->>LC: Check qos.has_value()
        
        alt Priority enabled
            UE_CTXT->>LC: Track min(qos.priority * arp_priority)
        end
        
        alt PDB enabled
            UE_CTXT->>SLICE_UE: dl_hol_toa(lcid)
            UE_CTXT->>UE_CTXT: delay_weight += hol_delay_ms / pdb
        end
        
        alt GBR enabled and is GBR flow
            UE_CTXT->>SLICE_UE: dl_avg_bit_rate(lcid)
            UE_CTXT->>UE_CTXT: gbr_weight += gbr_dl / dl_avg_rate
        end
    end
    
    UE_CTXT->>UE_CTXT: pf_weight = compute_pf_metric(estim_dl_rate, avg_dl_rate)
    UE_CTXT->>UE_CTXT: dl_prio = combine_qos_metrics(pf, gbr, prio, delay)
    UE_CTXT-->>POLICY: dl_prio
```

**DL QoS Weight Computation Sequence**

The implementation iterates through all logical channels, accumulating weights for GBR flows that have pending data. Priority weight is based on the lowest combined priority (QoS priority × ARP priority) across all active flows.

Sources: [lib/scheduler/policy/scheduler_time_qos.cpp:144-206]()

### UL QoS Weight Computation

For uplink scheduling, the process is similar but operates on logical channel groups (LCGs) rather than individual LCs:

| Special Case | Priority Value | Condition |
|--------------|---------------|-----------|
| Pending SR | `max_sched_priority` | `slice_ue.has_pending_sr()` |
| First allocation | `max_sched_priority` | `avg_ul_rate == 0` |
| Normal case | `gbr * pf * prio * delay` | Otherwise |

Sources: [lib/scheduler/policy/scheduler_time_qos.cpp:208-240]()

### Average Rate Tracking

The policy maintains exponential moving averages of DL and UL throughput per UE using the `exp_average_fast_start` helper:

```
new_avg = alpha * current_value + (1 - alpha) * old_avg
```

The `alpha` coefficient is set to 0.01 by default. The averages are updated each slot based on the sum of allocated bytes for that UE in the slot. This provides a smoothed estimate of recent throughput for the proportional fair metric.

Sources: [lib/scheduler/policy/scheduler_time_qos.h:62-101](), [lib/scheduler/policy/scheduler_time_qos.cpp:243-290]()

## Integration with UE Context

Both the fallback scheduler and DRX controller are integrated within the main `ue` class and interact with the logical channel managers:

### UE Class Integration

```mermaid
graph TB
    subgraph "UE Context (ue.h)"
        UE["ue"]
        DL_LC_MGR["dl_logical_channel_manager<br/>dl_lc_ch_mgr"]
        UL_LC_MGR["ul_logical_channel_manager<br/>ul_lc_ch_mgr"] 
        DRX_CTRL["ue_drx_controller<br/>drx"]
        UE_CELL["ue_cell<br/>pcell"]
    end
    
    subgraph "Fallback State Management"
        FALLBACK_STATE["fallback_state<br/>(bool)"]
        RECONF_ONGOING["reconf_ongoing<br/>(bool)"] 
        REESTABLISHED["reestablished<br/>(bool)"]
    end
    
    subgraph "External Scheduler"
        FALLBACK_SCHED["ue_fallback_scheduler"]
    end
    
    UE --> DL_LC_MGR
    UE --> UL_LC_MGR
    UE --> DRX_CTRL
    UE --> UE_CELL
    
    DL_LC_MGR --> FALLBACK_STATE
    UE --> RECONF_ONGOING
    UE --> REESTABLISHED
    
    UE_CELL --> FALLBACK_SCHED
    DRX_CTRL --> UL_LC_MGR
    
    FALLBACK_SCHED --> DRX_CTRL
```

**UE Context Integration of Fallback and DRX Systems**

The UE context manages the interaction between fallback scheduling and DRX through several key integration points:

| Integration Point | Method/Field | Purpose |
|------------------|--------------|---------|
| Fallback State Entry | `handle_reconfiguration_request()` | Enter fallback mode during reconfig |
| Fallback State Exit | `handle_config_applied()` | Exit fallback mode when config applied |
| DRX Active Time | `drx_controller().is_pdcch_enabled()` | Check if PDCCH monitoring enabled |
| ConRes Timer | `drx.on_con_res_start()` | Start ConRes timer for DRX |
| PDCCH Allocation | `drx.on_new_dl_pdcch_alloc()` | Update DRX timers on PDCCH allocation |

Sources: [lib/scheduler/ue_context/ue.h:98-116](), [lib/scheduler/ue_context/ue.cpp:98-108](), [lib/scheduler/ue_context/ue.cpp:110-116]()

### Fallback Mode Transitions

The fallback mode is controlled through specific UE lifecycle events:

```mermaid
sequenceDiagram
    participant MAC
    participant UE as ue
    participant DL_MGR as dl_logical_channel_manager
    participant DRX as ue_drx_controller
    participant FALLBACK as ue_fallback_scheduler
    
    Note over UE: UE Creation
    MAC->>UE: Create UE (starts_in_fallback=true)
    UE->>DL_MGR: set_fallback_state(true)
    
    Note over UE: RRC Reconfiguration Start
    MAC->>UE: handle_reconfiguration_request()
    UE->>UE: reconf_ongoing = true
    UE->>DL_MGR: set_fallback_state(true)
    
    Note over FALLBACK: Fallback Scheduling Active
    FALLBACK->>DRX: on_new_dl_pdcch_alloc()
    
    Note over UE: Configuration Applied  
    MAC->>UE: handle_config_applied()
    UE->>UE: reconf_ongoing = false
    UE->>DL_MGR: set_fallback_state(false)
    
    Note over UE: Normal Scheduling Resumes
```

**Fallback Mode Lifecycle Sequence**

Sources: [lib/scheduler/ue_context/ue.cpp:98-108](), [lib/scheduler/ue_context/ue.cpp:110-116](), [lib/scheduler/ue_context/dl_logical_channel_manager.cpp:88-96]()

## Key Scheduling Interactions

The fallback scheduler and DRX controller coordinate through several key interaction patterns:

### PDCCH Allocation Coordination

When the fallback scheduler allocates PDCCH resources, it must coordinate with the DRX controller:

```mermaid
sequenceDiagram
    participant FALLBACK as ue_fallback_scheduler
    participant RES_ALLOC as cell_resource_allocator
    participant PDCCH as pdcch_resource_allocator
    participant DRX as ue_drx_controller
    participant UE as ue
    
    FALLBACK->>RES_ALLOC: run_slot()
    FALLBACK->>PDCCH: alloc_dl_pdcch_common()
    PDCCH-->>FALLBACK: pdcch_dl_information
    
    alt PDCCH allocation successful
        FALLBACK->>RES_ALLOC: Fill resource grid
        FALLBACK->>UE: drx_controller()
        FALLBACK->>DRX: on_new_dl_pdcch_alloc(slot)
        DRX->>DRX: update_inactivity_timer()
    else PDCCH allocation failed
        FALLBACK->>FALLBACK: slots_with_no_pdxch_space[slot] = true
    end
```

**PDCCH Allocation and DRX Coordination Sequence**

Sources: [lib/scheduler/ue_scheduling/ue_fallback_scheduler.cpp:631-641](), [lib/scheduler/ue_scheduling/ue_fallback_scheduler.cpp:691-692]()

### Buffer State and Priority Handling

The fallback scheduler handles different types of DL transmissions with specific priorities:

| Priority | Allocation Type | LCID/CE | Condition |
|----------|----------------|---------|-----------|
| 1 | DL Retransmissions | Any | `h_dl.has_pending_retx()` |
| 2 | ConRes CE Only | UE_CON_RES_ID | `u.is_conres_ce_pending()` |
| 3 | SRB0 | LCID_SRB0 | `u.has_pending_dl_newtx_bytes(LCID_SRB0)` |
| 4 | SRB1 | LCID_SRB1 | `u.has_pending_dl_newtx_bytes(LCID_SRB1)` |

Sources: [lib/scheduler/ue_scheduling/ue_fallback_scheduler.cpp:103-120](), [lib/scheduler/ue_scheduling/ue_fallback_scheduler.cpp:259-268]()

This integrated fallback and DRX scheduling system ensures proper UE initial attachment handling while maintaining power efficiency through coordinated active time management.

---

# Page: PUCCH and UCI Scheduling

# PUCCH and UCI Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/srsran/ran/pucch/pucch_constants.h](include/srsran/ran/pucch/pucch_constants.h)
- [include/srsran/ran/pucch/pucch_mapping.h](include/srsran/ran/pucch/pucch_mapping.h)
- [include/srsran/scheduler/config/pucch_resource_generator.h](include/srsran/scheduler/config/pucch_resource_generator.h)
- [lib/scheduler/config/pucch_resource_generator.cpp](lib/scheduler/config/pucch_resource_generator.cpp)
- [lib/scheduler/pucch_scheduling/pucch_allocator.h](lib/scheduler/pucch_scheduling/pucch_allocator.h)
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp](lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp)
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.h](lib/scheduler/pucch_scheduling/pucch_allocator_impl.h)
- [lib/scheduler/pucch_scheduling/pucch_resource_manager.cpp](lib/scheduler/pucch_scheduling/pucch_resource_manager.cpp)
- [lib/scheduler/pucch_scheduling/pucch_resource_manager.h](lib/scheduler/pucch_scheduling/pucch_resource_manager.h)
- [lib/scheduler/uci_scheduling/uci_allocator.h](lib/scheduler/uci_scheduling/uci_allocator.h)
- [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp](lib/scheduler/uci_scheduling/uci_allocator_impl.cpp)
- [lib/scheduler/uci_scheduling/uci_allocator_impl.h](lib/scheduler/uci_scheduling/uci_allocator_impl.h)
- [lib/scheduler/uci_scheduling/uci_scheduler_impl.cpp](lib/scheduler/uci_scheduling/uci_scheduler_impl.cpp)
- [lib/scheduler/uci_scheduling/uci_scheduler_impl.h](lib/scheduler/uci_scheduling/uci_scheduler_impl.h)
- [tests/unittests/scheduler/config/pucch_resource_generator_test.cpp](tests/unittests/scheduler/config/pucch_resource_generator_test.cpp)
- [tests/unittests/scheduler/test_utils/dummy_test_components.h](tests/unittests/scheduler/test_utils/dummy_test_components.h)
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_base_tester.h](tests/unittests/scheduler/uci_and_pucch/pucch_alloc_base_tester.h)
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_common_harq_test.cpp](tests/unittests/scheduler/uci_and_pucch/pucch_alloc_common_harq_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_ded_resources_test.cpp](tests/unittests/scheduler/uci_and_pucch/pucch_alloc_ded_resources_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_0_test.cpp](tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_0_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_3_test.cpp](tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_3_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_4_test.cpp](tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_4_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_harq_sr_csi_test.cpp](tests/unittests/scheduler/uci_and_pucch/pucch_alloc_harq_sr_csi_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/pucch_res_manager_test.cpp](tests/unittests/scheduler/uci_and_pucch/pucch_res_manager_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/uci_allocator_test.cpp](tests/unittests/scheduler/uci_and_pucch/uci_allocator_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/uci_scheduling_test.cpp](tests/unittests/scheduler/uci_and_pucch/uci_scheduling_test.cpp)
- [tests/unittests/scheduler/uci_and_pucch/uci_test_utils.cpp](tests/unittests/scheduler/uci_and_pucch/uci_test_utils.cpp)
- [tests/unittests/scheduler/uci_and_pucch/uci_test_utils.h](tests/unittests/scheduler/uci_and_pucch/uci_test_utils.h)

</details>



This document describes the Physical Uplink Control Channel (PUCCH) and Uplink Control Information (UCI) scheduling system in srsRAN. It covers how the scheduler allocates PUCCH resources for carrying different types of UCI, the resource management approach, and the multiplexing rules when multiple UCI types need to be transmitted simultaneously.

## 1. Overview of PUCCH and UCI

PUCCH is a dedicated channel in 5G NR used to carry uplink control information (UCI) from the UE to the gNB. UCI includes several types of control information:

- **HARQ-ACK**: Hybrid Automatic Repeat Request Acknowledgment feedback for downlink transmissions
- **SR**: Scheduling Requests for uplink transmission resources
- **CSI**: Channel State Information reports for downlink channel quality

The srsRAN scheduler needs to efficiently manage PUCCH resources to ensure all UEs can transmit their control information when needed.

## 2. Component Architecture

The PUCCH and UCI scheduling subsystem consists of several interrelated components that work together to manage uplink control resources.

### UCI Scheduling System Architecture

```mermaid
graph TD
    subgraph "UCI_Scheduling_System"
        UCI_SCHED["uci_scheduler_impl"]
        UCI_ALLOC["uci_allocator_impl"] 
        PUCCH_ALLOC["pucch_allocator_impl"]
        PUCCH_MGR["pucch_resource_manager"]
    end
    
    subgraph "External_Dependencies"
        UE_REPO["ue_repository"]
        CELL_ALLOC["cell_resource_allocator"]
        CELL_CONFIG["cell_configuration"]
    end

    UCI_SCHED -- "run_slot()" --> UCI_ALLOC
    UCI_ALLOC -- "alloc_uci_harq_ue()<br/>multiplex_uci_on_pusch()" --> PUCCH_ALLOC
    PUCCH_ALLOC -- "reserve_next_set_0_harq_res_available()<br/>reserve_sr_res_available()" --> PUCCH_MGR

    UE_REPO --> UCI_SCHED
    CELL_ALLOC --> UCI_ALLOC
    CELL_CONFIG --> PUCCH_ALLOC
```

### Class Relationship Overview

```mermaid
classDiagram
    class uci_scheduler_impl {
        +run_slot(cell_resource_allocator)
        +add_ue(ue_cell_configuration)
        +schedule_slot_ucis()
        -periodic_uci_slot_wheel
    }
    
    class uci_allocator_impl {
        +alloc_uci_harq_ue()
        +multiplex_uci_on_pusch()
        +uci_allocate_sr_opportunity()
        +uci_allocate_csi_opportunity()
        -pucch_alloc
    }
    
    class pucch_allocator_impl {
        +alloc_ded_pucch_harq_ack_ue()
        +alloc_common_pucch_harq_ack_ue()
        +pucch_allocate_sr_opportunity()
        +pucch_allocate_csi_opportunity()
        -resource_manager
        -pucch_grants_alloc_grid
    }
    
    class pucch_resource_manager {
        +reserve_next_set_0_harq_res_available()
        +reserve_next_set_1_harq_res_available()
        +reserve_sr_res_available()
        +reserve_csi_resource()
        -resource_slots
    }
    
    uci_scheduler_impl --> uci_allocator_impl
    uci_allocator_impl --> pucch_allocator_impl
    pucch_allocator_impl --> pucch_resource_manager
```

Sources:
- [lib/scheduler/uci_scheduling/uci_scheduler_impl.h:35-86]()
- [lib/scheduler/uci_scheduling/uci_allocator_impl.h:32-110]()
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.h:33-288]()
- [lib/scheduler/pucch_scheduling/pucch_resource_manager.h:56-185]()

### 2.1 Main Components

1. **UCI Scheduler (`uci_scheduler_impl`)**
   - Manages periodic SR and CSI scheduling through `run_slot()` method
   - Maintains `periodic_uci_slot_wheel` for UCI opportunities based on periodicity/offset
   - Uses `schedule_slot_ucis()` and `schedule_updated_ues_ucis()` for allocation
   - Handles UE lifecycle through `add_ue()`, `reconf_ue()`, and `rem_ue()`

2. **UCI Allocator (`uci_allocator_impl`)**
   - Determines UCI placement via `alloc_uci_harq_ue()` method
   - Implements UCI multiplexing on PUSCH through `multiplex_uci_on_pusch()`
   - Provides `uci_allocate_sr_opportunity()` and `uci_allocate_csi_opportunity()` interfaces
   - Maintains `uci_alloc_grid` for tracking UCI allocations per slot

3. **PUCCH Allocator (`pucch_allocator_impl`)**
   - Allocates dedicated resources via `alloc_ded_pucch_harq_ack_ue()`
   - Allocates common resources via `alloc_common_pucch_harq_ack_ue()`
   - Implements UCI multiplexing through `multiplex_and_allocate_pucch()` method
   - Manages `pucch_grants_alloc_grid` to track per-UE PUCCH grants

4. **PUCCH Resource Manager (`pucch_resource_manager`)**
   - Reserves resources using `reserve_next_set_0_harq_res_available()` and `reserve_next_set_1_harq_res_available()`
   - Manages SR/CSI resources via `reserve_sr_res_available()` and `reserve_csi_resource()`
   - Maintains `resource_slots` circular buffer for slot-based resource tracking
   - Provides resource release methods for cleanup

## 3. UCI Types and Allocation Process

The process of allocating resources for different UCI types follows specific pathways in the system.

### UCI Allocation Flow

```mermaid
sequenceDiagram
    participant MainSched as "Main Scheduler"
    participant UCISched as "uci_scheduler_impl"
    participant UCIAlloc as "uci_allocator_impl"
    participant PUCCHAlloc as "pucch_allocator_impl"
    participant PUCCHMgr as "pucch_resource_manager"

    Note over MainSched, PUCCHMgr: HARQ-ACK Allocation Flow
    MainSched->>UCIAlloc: alloc_uci_harq_ue(k0, k1_list)
    UCIAlloc->>UCIAlloc: alloc_uci_harq_ue_helper()
    UCIAlloc->>PUCCHAlloc: alloc_ded_pucch_harq_ack_ue()
    PUCCHAlloc->>PUCCHAlloc: allocate_harq_grant() or multiplex_and_allocate_pucch()
    PUCCHAlloc->>PUCCHMgr: reserve_next_set_0_harq_res_available()
    PUCCHMgr-->>PUCCHAlloc: pucch_harq_resource_alloc_record
    PUCCHAlloc-->>UCIAlloc: pucch_res_indicator
    UCIAlloc-->>MainSched: uci_allocation

    Note over MainSched, PUCCHMgr: Periodic SR/CSI Allocation
    UCISched->>UCISched: run_slot() → schedule_slot_ucis()
    UCISched->>UCIAlloc: uci_allocate_sr_opportunity()
    UCIAlloc->>PUCCHAlloc: pucch_allocate_sr_opportunity()
    PUCCHAlloc->>PUCCHMgr: reserve_sr_res_available()
    
    UCISched->>UCIAlloc: uci_allocate_csi_opportunity()  
    UCIAlloc->>PUCCHAlloc: pucch_allocate_csi_opportunity()
    PUCCHAlloc->>PUCCHMgr: reserve_csi_resource()
```

### PUCCH Resource Selection Logic

```mermaid
flowchart TD
    START["UCI Allocation Request"]
    
    CHECK_PUSCH{"PUSCH grant exists<br/>in same slot?"}
    MULTIPLEX_PUSCH["multiplex_uci_on_pusch()"]
    
    UCI_BITS{"UCI bit count"}
    SET_0["Use PUCCH Set 0<br/>(Format 0/1)"]
    SET_1["Use PUCCH Set 1<br/>(Format 2/3/4)"]
    
    RESERVE_0["reserve_next_set_0_harq_res_available()"]
    RESERVE_1["reserve_next_set_1_harq_res_available()"]
    
    MULTIPLEX{"Multiple UCI types<br/>in same slot?"}
    MULTIPLEX_LOGIC["multiplex_and_allocate_pucch()"]
    
    START --> CHECK_PUSCH
    CHECK_PUSCH -- "Yes" --> MULTIPLEX_PUSCH
    CHECK_PUSCH -- "No" --> UCI_BITS
    
    UCI_BITS -- "≤2 bits" --> SET_0
    UCI_BITS -- ">2 bits" --> SET_1
    
    SET_0 --> RESERVE_0
    SET_1 --> RESERVE_1
    
    RESERVE_0 --> MULTIPLEX
    RESERVE_1 --> MULTIPLEX
    
    MULTIPLEX -- "Yes" --> MULTIPLEX_LOGIC
    MULTIPLEX -- "No" --> END["Resource Allocated"]
    MULTIPLEX_LOGIC --> END
    
    END
```

Sources:
- [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp:132-169]()
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:154-219]()
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:304-364]()
- [lib/scheduler/pucch_scheduling/pucch_resource_manager.cpp:115-129]()

### 3.1 HARQ-ACK Allocation

HARQ-ACK allocation occurs when a downlink grant is scheduled, implemented through multiple allocation paths:

1. **Common PUCCH Resources** (Fallback Mode)
   - Method: `alloc_common_pucch_harq_ack_ue()` 
   - Uses `alloc_pucch_common_res_harq()` to select from default resource table
   - Resource selection based on CCE index and N_CCE as per TS 38.213
   - Fills grant using `fill_pucch_harq_common_grant()`

2. **Dedicated PUCCH Resources** (Configured UEs)
   - Method: `alloc_ded_pucch_harq_ack_ue()`
   - Calls `allocate_harq_grant()` for new allocations
   - Uses `multiplex_and_allocate_pucch()` when UCI multiplexing needed
   - Resource sets: Set 0 (Format 0/1), Set 1 (Format 2/3/4)

3. **Combined Common and Dedicated** (Special Cases)
   - Method: `alloc_common_and_ded_harq_res()`
   - Used by UE fallback scheduler for seamless transition
   - Finds compatible resource indicators for both resource types

### 3.2 SR Allocation

SR allocation is periodic, managed by `uci_scheduler_impl`:

- Maintains `periodic_uci_slot_wheel` with SR opportunities based on UE configuration
- Method: `pucch_allocate_sr_opportunity()` reserves SR-specific resources
- Uses `reserve_sr_res_available()` to get Format 0/1 resources
- Fills PDU with `fill_pucch_ded_format0_grant()` or `fill_pucch_ded_format1_grant()`
- SR resources identified by `sr_pucch_res_id` from PUCCH configuration

### 3.3 CSI Allocation

CSI follows similar periodic scheduling pattern:

- Method: `pucch_allocate_csi_opportunity()` handles CSI resource allocation
- Uses `reserve_csi_resource()` to get Format 2/3/4 resources typically
- Resource selection via `get_pucch_res_idx_for_csi()` from CSI measurement config
- Supports multiplexing with existing PUCCH grants through `multiplex_and_allocate_pucch()`
- CSI part 1 bits calculated using `get_csi_report_pucch_size()`

## 4. PUCCH Resource Management

The `pucch_resource_manager` tracks and allocates PUCCH resources using a circular buffer approach with `RES_MANAGER_RING_BUFFER_SIZE` slots.

### Resource Management Architecture

```mermaid
graph TD
    subgraph "pucch_resource_manager"
        RESOURCE_SLOTS["resource_slots<br/>[circular buffer]"]
        
        subgraph "rnti_pucch_res_id_slot_record"
            UES_USING["ues_using_pucch_res<br/>[resource_tracker array]"]
            COMMON_RES["used_common_resources<br/>[bool array 0-15]"]
        end
        
        subgraph "Resource Allocation Methods"
            RESERVE_SET0["reserve_next_set_0_harq_res_available()"]
            RESERVE_SET1["reserve_next_set_1_harq_res_available()"]
            RESERVE_SR["reserve_sr_res_available()"]
            RESERVE_CSI["reserve_csi_resource()"]
            RESERVE_COMMON["reserve_common_resource()"]
        end
        
        subgraph "Resource Release Methods"
            RELEASE_SET0["release_harq_set_0_resource()"]
            RELEASE_SET1["release_harq_set_1_resource()"]
            RELEASE_SR["release_sr_resource()"]
            RELEASE_CSI["release_csi_resource()"]
        end
    end
    
    subgraph "pucch_resource_usage Types"
        NOT_USED["NOT_USED"]
        HARQ_SET_0["HARQ_SET_0"]
        HARQ_SET_1["HARQ_SET_1"] 
        SR["SR"]
        CSI["CSI"]
    end
    
    RESOURCE_SLOTS --> UES_USING
    RESOURCE_SLOTS --> COMMON_RES
    
    RESERVE_SET0 --> HARQ_SET_0
    RESERVE_SET1 --> HARQ_SET_1
    RESERVE_SR --> SR
    RESERVE_CSI --> CSI
    RESERVE_COMMON --> COMMON_RES
```

### Resource Tracking Structure

```mermaid
classDiagram
    class resource_tracker {
        +rnti_t rnti
        +pucch_resource_usage resource_usage
    }
    
    class rnti_pucch_res_id_slot_record {
        +resource_tracker ues_using_pucch_res[MAX_NOF_CELL_PUCCH_RESOURCES]
        +bool used_common_resources[16]
    }
    
    class pucch_resource_manager {
        -resource_slots: circular_array~rnti_pucch_res_id_slot_record~
        -last_ue_allocations: latest_reserved_resources_tracker
        +slot_indication()
        +get_slot_resource_counter()
    }
    
    class pucch_harq_resource_alloc_record {
        +pucch_resource* pucch_res
        +unsigned pucch_res_indicator
    }
    
    pucch_resource_manager --> rnti_pucch_res_id_slot_record
    rnti_pucch_res_id_slot_record --> resource_tracker
    pucch_resource_manager ..> pucch_harq_resource_alloc_record
```

Sources:
- [lib/scheduler/pucch_scheduling/pucch_resource_manager.h:141-185]()
- [lib/scheduler/pucch_scheduling/pucch_resource_manager.cpp:55-101]()
- [lib/scheduler/pucch_scheduling/pucch_resource_manager.h:32-40]()

### 4.1 Resource Categories

The resource manager organizes PUCCH resources into distinct categories:

1. **Common Resources (r_PUCCH 0-15)**
   - Used for initial access and fallback DCI format 1_0
   - Checked via `is_common_resource_available()` and reserved with `reserve_common_resource()`
   - Stored in `used_common_resources` boolean array

2. **HARQ-ACK Set 0 Resources**
   - Configured in `pucch_res_set[0]` with Format 0/1 resources
   - Reserved via `reserve_next_set_0_harq_res_available()` returning `pucch_harq_resource_alloc_record`
   - Uses first available resource from UE's resource set, excluding last 2 for SR/CSI

3. **HARQ-ACK Set 1 Resources**  
   - Configured in `pucch_res_set[1]` with Format 2/3/4 resources
   - Reserved via `reserve_next_set_1_harq_res_available()`
   - Supports larger UCI payloads and multiplexing

4. **SR-Dedicated Resources**
   - Retrieved from UE's `sr_res_list[0].pucch_res_id`
   - Reserved via `reserve_sr_res_available()` using configured SR resource ID
   - Typically Format 0/1 resources for 1-bit SR indication

5. **CSI-Dedicated Resources**
   - Retrieved via `get_pucch_res_idx_for_csi()` from CSI measurement configuration
   - Reserved via `reserve_csi_resource()` for periodic CSI reports
   - Typically Format 2/3/4 to accommodate CSI payload

### 4.2 Slot-Based Resource Tracking

Resource state is maintained per slot using `get_slot_resource_counter()`:

| Field | Purpose |
|-------|---------|
| `ues_using_pucch_res[]` | Array of `resource_tracker` entries per resource ID |
| `resource_tracker.rnti` | Which UE is using the resource |
| `resource_tracker.resource_usage` | Type: `HARQ_SET_0`, `HARQ_SET_1`, `SR`, `CSI` |
| `used_common_resources[]` | Boolean flags for common r_PUCCH resources |

The manager provides corresponding release methods:
- `release_harq_set_0_resource()` / `release_harq_set_1_resource()`
- `release_sr_resource()` / `release_csi_resource()`
- Resource cleanup via `slot_indication()` for previous slots

## 5. PUCCH Formats and Payload Capacities

The choice of PUCCH format depends on the amount of UCI data that needs to be transmitted.

```mermaid
graph TD
    subgraph "PUCCH Formats"
        F0["Format 0<br>1-2 bits<br>(HARQ-ACK, SR)"]
        F1["Format 1<br>2-4 bits<br>(HARQ-ACK, SR)"]
        F2["Format 2<br>4-32 bits<br>(HARQ-ACK, SR, CSI)"]
        F3["Format 3<br>4-1706 bits<br>(HARQ-ACK, SR, CSI)"]
        F4["Format 4<br>4-1706 bits<br>(HARQ-ACK, SR, CSI)"]
    end
    
    subgraph "Format Selection Factors"
        PAYLOAD["UCI Payload Size"]
        RELIABILITY["Reliability Requirements"]
        CONFIG["UE Configuration"]
    end
    
    PAYLOAD --> F0
    PAYLOAD --> F1
    PAYLOAD --> F2
    PAYLOAD --> F3
    PAYLOAD --> F4
    
    RELIABILITY --> F0
    RELIABILITY --> F1
    RELIABILITY --> F2
    RELIABILITY --> F3
    RELIABILITY --> F4
    
    CONFIG --> F0
    CONFIG --> F1
    CONFIG --> F2
    CONFIG --> F3
    CONFIG --> F4
```

Sources:
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp]()
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_0_test.cpp]()
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_3_test.cpp]()
- [tests/unittests/scheduler/uci_and_pucch/pucch_alloc_format_4_test.cpp]()

### 5.1 Format Characteristics

1. **Format 0**:
   - Simplest format, used for 1-2 bits
   - Typically for HARQ-ACK or SR
   - Generated from sequence-based design
   - Filled using `fill_pucch_ded_format0_grant()` method

2. **Format 1**:
   - Used for 2-4 bits
   - Typically for HARQ-ACK or SR
   - Higher reliability than Format 0
   - Filled using `fill_pucch_ded_format1_grant()` method

3. **Format 2**:
   - Used for payloads up to 32 bits
   - Can carry HARQ-ACK, SR, and CSI
   - Uses QPSK modulation
   - Number of PRBs varies based on payload size
   - Filled using `fill_pucch_format2_grant()` method

4. **Format 3**:
   - Used for larger payloads
   - Flexible regarding number of symbols and PRBs
   - Can use additional DMRS for better performance
   - Filled using `fill_pucch_format3_grant()` method

5. **Format 4**:
   - Similar to Format 3 but with different sequence design
   - Used for the largest payloads
   - Filled using `fill_pucch_format4_grant()` method

### 5.2 Resource Sizing

For Formats 2 and 3, the number of PRBs allocated depends on the UCI payload size:

- For Format 2, `get_pucch_format2_nof_prbs()` calculates required PRBs
- For Format 3, `get_pucch_format3_nof_prbs()` calculates required PRBs

These functions ensure that the allocated resources are sufficient to carry the UCI payload while respecting the configured code rate.

## 6. UCI Multiplexing Rules

When multiple UCI types need to be transmitted in the same slot, multiplexing rules determine how they are combined, primarily implemented in `multiplex_and_allocate_pucch()`.

### UCI Multiplexing Decision Logic

```mermaid
flowchart TD
    START["Multiple UCI types<br/>in same slot"]
    
    EXISTING_PUSCH{"PUSCH grant exists<br/>for same UE?"}
    MULTIPLEX_PUSCH["multiplex_uci_on_pusch()<br/>remove_ue_uci_from_pucch()"]
    
    GET_PRE_MUX["get_pucch_res_pre_multiplexing()"]
    MULTIPLEX_RESOURCES["multiplex_resources()"]
    
    subgraph "multiplex_resources() Logic"
        CHECK_FORMATS{"Resource formats<br/>compatible?"}
        MERGE_RESOURCES["merge_pucch_resources()"]
        SEPARATE_GRANTS["Keep separate grants"]
    end
    
    ALLOCATE_GRANTS["allocate_grants()"]
    FILL_PDUS["Fill appropriate PUCCH format<br/>(fill_pucch_format2_grant, etc.)"]
    
    START --> EXISTING_PUSCH
    EXISTING_PUSCH -- "Yes" --> MULTIPLEX_PUSCH
    EXISTING_PUSCH -- "No" --> GET_PRE_MUX
    
    GET_PRE_MUX --> MULTIPLEX_RESOURCES
    MULTIPLEX_RESOURCES --> CHECK_FORMATS
    
    CHECK_FORMATS -- "Compatible" --> MERGE_RESOURCES
    CHECK_FORMATS -- "Incompatible" --> SEPARATE_GRANTS
    
    MERGE_RESOURCES --> ALLOCATE_GRANTS
    SEPARATE_GRANTS --> ALLOCATE_GRANTS
    ALLOCATE_GRANTS --> FILL_PDUS
```

### Format-Specific Multiplexing Rules

```mermaid
graph TD
    subgraph "Format_0_1_Multiplexing"
        SR_HARQ_01["SR + HARQ-ACK<br/>≤2 total bits"]
        F01_OUTCOME["Single Format 0/1<br/>PUCCH grant"]
    end
    
    subgraph "Format_2_3_4_Multiplexing"  
        CSI_ONLY["CSI only"]
        CSI_SR["CSI + SR"]
        CSI_HARQ["CSI + HARQ-ACK"]
        CSI_SR_HARQ["CSI + SR + HARQ-ACK"]
        F234_OUTCOME["Single Format 2/3/4<br/>PUCCH grant"]
    end
    
    subgraph "Mixed_Format_Cases"
        SR_F01["SR on Format 0/1"]
        CSI_F234["CSI on Format 2/3/4"]  
        MIXED_OUTCOME["Multiple separate<br/>PUCCH grants"]
    end
    
    SR_HARQ_01 --> F01_OUTCOME
    CSI_ONLY --> F234_OUTCOME
    CSI_SR --> F234_OUTCOME  
    CSI_HARQ --> F234_OUTCOME
    CSI_SR_HARQ --> F234_OUTCOME
    
    SR_F01 --> MIXED_OUTCOME
    CSI_F234 --> MIXED_OUTCOME
```

Sources:
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:188-206]()
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:1189-1226]()
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:1394-1437]()
- [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp:284-312]()

### 6.1 PUCCH Multiplexing Implementation

The `multiplex_and_allocate_pucch()` method implements TS 38.213 Section 9.2.5 multiplexing rules:

1. **HARQ-ACK and SR Multiplexing**:
   - Condition: Combined payload fits in Format 0/1 capacity
   - Method: `merge_pucch_resources()` combines into single resource
   - Result: SR bit + HARQ-ACK bits in one Format 0/1 PUCCH grant
   - Special case: Format 0 with >1 HARQ bit upgrades to Format 2/3/4

2. **CSI with HARQ-ACK/SR**:
   - Default: Multiplexed on Format 2/3/4 CSI resource
   - Resource sizing via `get_pucch_format2_nof_prbs()` or equivalent for Format 3/4
   - All UCI bits combined: CSI part1 + HARQ-ACK + SR
   - PRB allocation increases based on total payload size

3. **Format Compatibility Check**:
   - Same format: Resources can be merged
   - Different formats: Kept as separate grants (e.g., SR Format 1 + CSI Format 2)
   - Implemented in format-specific sections of `merge_pucch_resources()`

4. **Resource Optimization**:
   - Skip multiplexing when HARQ bit count changes don't affect resource (1→2 bits, 3→>3 bits)
   - Implemented via `allocate_without_multiplexing()` to avoid unnecessary reallocation

### 6.2 PUSCH UCI Multiplexing

When PUSCH grant exists, UCI migrates from PUCCH to PUSCH:

1. **Detection**: `multiplex_uci_on_pusch()` called when existing PUSCH found
2. **UCI Transfer**: `remove_ue_uci_from_pucch()` extracts UCI bits and releases PUCCH resources  
3. **Beta Offset Configuration**: 
   - HARQ-ACK: `update_uci_on_pusch_harq_offsets()` sets beta offsets per bit count
   - CSI: `add_csi_to_uci_on_pusch()` configures CSI-specific parameters
4. **PUSCH Integration**: UCI added to `ul_sched_info.uci` field with proper scaling factor

## 7. Implementation Details

### 7.1 UCI Scheduler Implementation

The `uci_scheduler_impl` manages periodic UCI opportunities using a wheel-based approach:

**Periodic UCI Wheel Structure:**
```cpp
std::vector<static_vector<periodic_uci_info, MAX_PUCCH_PDUS_PER_SLOT>> periodic_uci_slot_wheel
```

**Key Methods:**
- `run_slot()`: Main entry point calling `schedule_slot_ucis()` and `schedule_updated_ues_ucis()`
- `add_resource()` / `rem_resource()`: Manage UCI opportunities in wheel based on periodicity/offset
- `schedule_slot_ucis()`: Processes wheel entry for current slot, allocating SR then CSI
- UE lifecycle: `add_ue()`, `reconf_ue()`, `rem_ue()` update wheel entries

**Configuration Integration:**
- SR resources from `ue_cell_cfg.init_bwp().ul_ded->pucch_cfg.sr_res_list`
- CSI configuration from `ue_cell_cfg.csi_meas_cfg()->csi_report_cfg_list`

### 7.2 UCI Allocator Design

The `uci_allocator_impl` serves as the PUCCH/PUSCH decision layer:

**Core Decision Logic:**
- `alloc_uci_harq_ue()`: Iterates through k1 candidates, applying constraints
- `get_min_pdsch_to_ack_slot_distance()`: Enforces TS 38.214 HARQ timing rules
- `alloc_uci_harq_ue_helper()`: Chooses between common/dedicated PUCCH or PUSCH

**UCI Tracking:**
```cpp
circular_array<slot_alloc_list, RING_ALLOCATOR_SIZE> uci_alloc_grid
```
- Tracks `scheduled_dl_pdcch_counter` per UE for DAI calculation
- Provides `get_scheduled_pdsch_counter_in_ue_uci()` for HARQ bit counting

### 7.3 PUCCH Allocation Constraints

Implementation-defined limits ensure system stability:

| Constraint | Method | Purpose |
|------------|---------|---------|
| `max_pucch_grants_per_slot` | `get_max_pucch_grants()` | Prevent PUCCH overload |
| `max_ul_grants_per_slot` | Combined PUCCH+PUSCH check | Total UL resource limit |
| `max_harq_bits_per_uci` (2 bits) | CSI allocation logic | Simplify CSI+HARQ multiplexing |
| `min_pucch_pusch_prb_distance` | `mark_pucch_in_resource_grid()` | Interference avoidance |

**Resource Grid Management:**
- `pucch_grants_alloc_grid`: Tracks per-UE grants using `ue_grants` structure  
- `mark_pucch_in_resource_grid()`: Reserves PRBs with guard bands
- Cleanup via `slot_indication()` for slot wheel advancement

### 7.4 Error Handling and Resource Recovery

**Allocation Failure Handling:**
- `cancel_last_ue_res_reservations()`: Rollback on multiplexing failures
- `reset_latest_reserved_res_tracker()`: Reset allocation state between attempts
- `remove_unused_pucch_res()`: Clean up resources when grants are removed

**Validation Mechanisms:**
- Slot timing validation: Prevent allocation too far in future
- Resource availability checks before reservation
- UCI payload vs. format capacity validation
- UE configuration consistency checks (e.g., `srsran_sanity_check` calls)

**Fallback Strategies:**
- Dedicated→Common resource fallback for critical control information
- Format upgrade (0→1→2) when payload exceeds capacity
- Separate grants when multiplexing fails

Sources:
- [lib/scheduler/uci_scheduling/uci_scheduler_impl.cpp:45-64]()
- [lib/scheduler/uci_scheduling/uci_allocator_impl.cpp:110-130]()
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:276-301]()
- [lib/scheduler/pucch_scheduling/pucch_allocator_impl.cpp:564-585]()

## 8. Configuration and Customization

The PUCCH and UCI scheduling can be customized through:

1. **Cell configuration**: Sets cell-level parameters like PUCCH format common parameters
2. **UE configuration**: Sets UE-specific parameters like:
   - PUCCH resources and formats
   - SR periodicity and offset
   - CSI report configuration

Sources:
- [tests/unittests/scheduler/uci_and_pucch/uci_test_utils.cpp:162-272]()

## 9. Summary

The PUCCH and UCI scheduling system in srsRAN is responsible for managing uplink control channels efficiently. It handles the allocation of resources for HARQ-ACK, SR, and CSI reports, implements complex multiplexing rules, and ensures UCI information is transmitted reliably.

The system consists of four main components:
1. UCI Scheduler: Manages periodic scheduling of SR and CSI
2. UCI Allocator: Determines whether to use PUCCH or PUSCH
3. PUCCH Allocator: Handles detailed PUCCH resource allocation
4. PUCCH Resource Manager: Tracks and reserves PUCCH resources

Together, these components ensure that UEs can transmit their control information efficiently while minimizing resource usage and avoiding conflicts.

---

# Page: Build System, Testing, and CI/CD

# Build System, Testing, and CI/CD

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



## Purpose and Scope

This document describes the development infrastructure used in the srsRAN Project, covering three primary areas:

1. **Build System**: CMake configuration, Docker containerization, and cross-platform compilation
2. **CI/CD Pipeline**: GitLab-based automation for building, testing, and releasing software
3. **E2E Testing**: Comprehensive end-to-end validation using the Retina framework

The infrastructure supports multiple architectures (x86-64 AVX2/AVX512, ARM64), operating systems (Ubuntu, Debian, RHEL, ArchLinux), and deployment scenarios (ZMQ simulation, real RF hardware, professional test equipment). For information about the applications being built, see [Applications and Configuration](#2). For details on protocol stack components being tested, see [Control Plane Components](#3), [User Plane Components](#4), and [MAC Scheduler](#5).

**Sources:** [.gitlab-ci.yml:1-738](), [.gitlab/ci/build.yml:1-1316](), [docker/Dockerfile:1-178]()

## Build System and Docker

The build system provides automated compilation and packaging infrastructure supporting multiple platforms, compilers, and configurations. It consists of CMake build scripts, Docker images for consistent build environments, and helper scripts for dependency management.

### CMake Build Configuration

The build system is orchestrated by `builder.sh` [docker/scripts/builder.sh:1-259](), which provides a unified interface for configuring and building the project:

**builder.sh Command Line Interface:**

```bash
builder.sh -args /folder
  -b | --build-folder    # Build folder, default: build
  -x | --cache-folder    # ccache folder, default: ccache
  -r | --clean-build     # Clean build folder, default: True
  -c | --compiler        # gcc or clang
  -m | --make            # Args to pass to make
  -u | --uhd             # UHD version
  -d | --dpdk            # DPDK version
  [cmake args...]        # Extra args passed to cmake
  /folder                # Source directory (last parameter)
```

**Build Process Flow:**

```mermaid
graph TB
    subgraph "builder.sh Execution Flow"
        PARSE["Parse Arguments<br/>--compiler, --uhd, --dpdk<br/>--make, --build-folder"]
        SETUP_ENV["Setup Environment<br/>export CC/CXX<br/>export ROHC_DIR=/opt/rohc<br/>export UHD_DIR=/opt/uhd/VERSION<br/>export DPDK_DIR=/opt/dpdk/VERSION"]
        SETUP_CACHE["Setup ccache<br/>export CCACHE_BASEDIR<br/>export CCACHE_DIR<br/>export CCACHE_COMPILERCHECK=content"]
        CLEAN["Conditional Clean<br/>rm -Rf build/<br/>if CLEAN_BUILD=True"]
        CMAKE_SETUP["cmake configure<br/>CCACHE_CMAKE_ARGS<br/>cmake [args] ..<br/>Save output to cmake_output.log"]
        EXTRACT_TARGETS["Extract Targets<br/>Parse cmake_output.log<br/>Find 'Adding binary target:'<br/>Build target list"]
        CMAKE_BUILD["cmake build<br/>cmake --build .<br/>-- [make args] [targets]"]
        CACHE_STATS["ccache Statistics<br/>ccache -sv"]
    end
    
    PARSE --> SETUP_ENV
    SETUP_ENV --> SETUP_CACHE
    SETUP_CACHE --> CLEAN
    CLEAN --> CMAKE_SETUP
    CMAKE_SETUP --> EXTRACT_TARGETS
    EXTRACT_TARGETS --> CMAKE_BUILD
    CMAKE_BUILD --> CACHE_STATS
```

**Key Environment Setup:**

The builder script configures multiple dependency paths based on provided versions:

```bash
# ROHC library (always available)
export ROHC_DIR="/opt/rohc"

# UHD setup (if --uhd specified)
if [[ -n "$UHD_VERSION" ]]; then
    export UHD_DIR="/opt/uhd/$UHD_VERSION"
fi

# DPDK setup (if --dpdk specified, with AVX2/AVX512 aliasing)
if [[ -n "$DPDK_VERSION" ]]; then
    # Create symlink for _avx2/_avx512 versions to base name
    if [[ $DPDK_VERSION == *_* ]]; then
        DPDK_VERSION_BASE=${DPDK_VERSION%_*}
        ln -s "/opt/dpdk/$DPDK_VERSION" "/opt/dpdk/$DPDK_VERSION_BASE"
    fi
    export DPDK_DIR="/opt/dpdk/$DPDK_VERSION"
fi

# ARM Performance Libraries (ARM64 only)
if [[ "$ARCH" == "aarch64" ]]; then
    if ARMPL_DIR=$(ls -d /opt/arm/armpl_* 2>/dev/null); then
        export ARMPL_DIR
    fi
fi
```

**Sources:** [docker/scripts/builder.sh:142-209]()

### Multi-Platform Docker Images

The project maintains Docker builder images for multiple platforms, created by [.gitlab/ci/builders.yml:1-1037](). These images provide consistent build environments with pre-installed dependencies.

**Builder Image Structure:**

```mermaid
graph TB
    subgraph "Debian-based Builders"
        UBUNTU_BASE["ubuntu:VERSION<br/>Base OS image"]
        DEBIAN_DEPS["Install Dependencies<br/>cmake, make, gcc, g++<br/>clang, llvm, lld, mold<br/>ccache, gcovr, valgrind<br/>python3, git, gdb"]
        BUILDER_SCRIPTS["Add Build Scripts<br/>/usr/local/bin/builder.sh<br/>/usr/local/bin/install_dependencies.sh<br/>/usr/local/bin/changed_tests.py<br/>/usr/local/bin/ram_reporter.py"]
        PREBUILT_DEPS["Copy Pre-built Dependencies<br/>/opt/rohc (ROHC library)<br/>/opt/uhd (multiple versions)<br/>/opt/dpdk (multiple versions)"]
        
        UBUNTU_BASE --> DEBIAN_DEPS
        DEBIAN_DEPS --> BUILDER_SCRIPTS
        BUILDER_SCRIPTS --> PREBUILT_DEPS
    end
    
    subgraph "ArchLinux Builders"
        ARCH_BASE["archlinux:VERSION<br/>Base OS image"]
        ARCH_DEPS["pacman Install<br/>cmake, base-devel<br/>clang, ccache<br/>python-pip, valgrind"]
        ARCH_SCRIPTS["Add Build Scripts<br/>Same as Debian"]
        
        ARCH_BASE --> ARCH_DEPS
        ARCH_DEPS --> ARCH_SCRIPTS
    end
    
    subgraph "RHEL Builders"
        RHEL_BASE["ubi8:pre-builder<br/>Red Hat base"]
        RHEL_GCC["gcc-toolset-12<br/>Modern compiler"]
        RHEL_GTEST["Build gtest<br/>From source"]
        
        RHEL_BASE --> RHEL_GCC
        RHEL_GCC --> RHEL_GTEST
    end
```

**Supported Platforms Matrix:**

| Platform | Architectures | Compilers | Image Tag Format |
|----------|---------------|-----------|------------------|
| Ubuntu 22.04 | amd64, arm64 | gcc, clang | `builder-ubuntu-22.04:VERSION-ARCH` |
| Ubuntu 24.04 | amd64, arm64 | gcc, clang | `builder-ubuntu-24.04:VERSION-ARCH` |
| Ubuntu 25.04 | amd64, arm64 | gcc, clang | `builder-ubuntu-25.04:VERSION-ARCH` |
| Ubuntu 25.10 | amd64, arm64 | gcc, clang | `builder-ubuntu-25.10:VERSION-ARCH` |
| Debian 12 | amd64 | gcc, clang | `builder-debian-12:VERSION-amd64` |
| ArchLinux | amd64 | gcc, clang | `builder-archlinux-latest:VERSION-amd64` |
| RHEL 8 | amd64 | gcc-toolset-12 | `builder-rhel-8:VERSION-amd64` |

**Sources:** [.gitlab/ci/builders.yml:398-459](), [.gitlab/ci/builders/debian/Dockerfile:1-38](), [.gitlab/ci/builders/archlinux/Dockerfile:1-38](), [.gitlab/ci/builders/rhel/Dockerfile:1-36]()

### Dependency Pre-building

To accelerate CI builds, dependencies are compiled once and cached in the GitLab package registry. The build pipeline has dedicated jobs for each dependency:

**ROHC Build Process:**

```mermaid
graph LR
    CHECK_REGISTRY["Check Registry<br/>curl package API<br/>ubuntu-VERSION-ARCH"]
    REUSE["Reuse Binary<br/>tar -xf rohc.tar.gz<br/>Return cached"]
    BUILD["Build ROHC<br/>install_rohc_dependencies.sh<br/>build_rohc.sh MARCH NCORES<br/>Output: /opt/rohc"]
    PUBLISH["Publish to Registry<br/>tar -czf rohc.tar.gz<br/>curl --upload-file"]
    
    CHECK_REGISTRY -->|200 OK| REUSE
    CHECK_REGISTRY -->|404 Not Found| BUILD
    BUILD --> PUBLISH
```

**UHD Build Process:**

UHD (USRP Hardware Driver) is compiled for specific versions:

```bash
# From docker/scripts/build_uhd.sh
main() {
    local uhd_version=$1  # e.g., 4.7.0.0
    local arch="${2:-native}"  # e.g., x86-64-v3
    local ncores="${3:-$(nproc)}"
    
    cd /tmp
    git clone --depth 1 --branch "v${uhd_version}" https://github.com/EttusResearch/uhd.git
    cd uhd/host
    mkdir build && cd build
    cmake -DCMAKE_INSTALL_PREFIX="/opt/uhd/${uhd_version}" \
          -DCMAKE_CXX_FLAGS="-march=${arch}" ..
    make -j"${ncores}"
    make install
}
```

**DPDK Build Process:**

DPDK (Data Plane Development Kit) uses Meson build system:

```bash
# From docker/scripts/build_dpdk.sh
main() {
    local dpdk_version=$1  # e.g., 24.11.2
    local arch="${2:-native}"  # x86-64-v3, x86-64-v4
    local ncores="${3:-$(nproc)}"
    
    cd /tmp
    curl -L "https://fast.dpdk.org/rel/dpdk-${dpdk_version}.tar.xz" | tar xJf -
    cd dpdk*"${dpdk_version}"
    meson setup build --prefix "/opt/dpdk/${dpdk_version}" \
          -Dcpu_instruction_set="${arch}"
    meson compile -j "${ncores}" -C build
    meson install -C build
}
```

**Dependency Versions Matrix:**

| Dependency | Ubuntu 22.04 | Ubuntu 24.04 | Ubuntu 25.04/25.10 | Purpose |
|------------|-------------|--------------|-------------------|---------|
| **UHD** | 4.3.0.0, 4.4.0.0, 4.6.0.0, 4.7.0.0, 4.8.0.0 | 4.6.0.0 (default), 4.7.0.0, 4.8.0.0 | 4.7.0.0 (default), 4.8.0.0 | USRP radio support |
| **DPDK** | 21.08, 22.11.8, 23.11.4, 24.11.2 | 23.11.4, 24.11.2 | 24.11.2 | High-speed packet I/O |
| **ROHC** | Single version (built for target arch) | Single version | Single version | RoHC compression |

**DPDK ISA-Specific Builds:**

DPDK is built with three different instruction set optimizations for x86-64:

- **No ISA**: `x86-64` baseline, maximum compatibility
- **AVX2**: `x86-64-v3` with `_avx2` suffix, optimized for Haswell+
- **AVX512**: `x86-64-v4` with `_avx512` suffix, optimized for Skylake-X+

The builder script creates symlinks to remove the suffix when used [docker/scripts/builder.sh:186-199]().

**Sources:** [.gitlab/ci/builders.yml:84-230](), [docker/scripts/build_uhd.sh:1-45](), [docker/scripts/build_dpdk.sh:1-45](), [docker/scripts/build_rohc.sh:1-45]()

### Docker Runtime Images

The project provides runtime Docker images for deploying the gNB. The multi-stage Dockerfile [docker/Dockerfile:1-178]() produces optimized images:

**Multi-Stage Docker Build:**

```mermaid
graph TB
    subgraph "Stage 1: builder-base"
        BASE["ubuntu:OS_VERSION"]
        ADD_SRC["ADD . /src<br/>Complete repository"]
        INSTALL_DEPS["Install Build Dependencies<br/>install_dependencies.sh<br/>install_uhd_dependencies.sh<br/>install_dpdk_dependencies.sh"]
    end
    
    subgraph "Stage 2: builder-rohc"
        BUILD_ROHC["Build ROHC<br/>build_rohc.sh MARCH NCORES<br/>Output: /opt/rohc"]
    end
    
    subgraph "Stage 3: builder"
        COPY_ROHC["COPY --from=builder-rohc<br/>/opt/rohc → /opt/rohc"]
        BUILD_UHD_DPDK["Build UHD & DPDK<br/>build_uhd.sh VERSION MARCH<br/>build_dpdk.sh VERSION MARCH"]
        BUILD_SRSRAN["Build srsRAN<br/>builder.sh -c COMPILER<br/>-DBUILD_TESTING=False<br/>-DENABLE_UHD=On -DENABLE_DPDK=On<br/>make install to /opt/srs"]
    end
    
    subgraph "Stage 4: runtime"
        COPY_BINS["COPY --from=builder<br/>/opt/rohc → /opt/rohc<br/>/opt/uhd → /opt/uhd<br/>/opt/dpdk → /opt/dpdk<br/>/opt/srs → /usr/local"]
        INSTALL_RUNTIME["Install Runtime Dependencies<br/>No build tools<br/>Libraries only"]
        SET_LDPATH["ENV LD_LIBRARY_PATH<br/>/opt/rohc/lib<br/>/opt/uhd/VERSION/lib<br/>/opt/dpdk/VERSION/lib"]
    end
    
    subgraph "Stage 5: spdx-merger"
        GEN_SBOM["Generate Container SBOM<br/>syft dir:/rootfs<br/>Output: container.spdx"]
        MERGE_SBOM["Merge Build + Container<br/>spdxmerge<br/>Output: merged-SBoM-deep.spdx"]
    end
    
    subgraph "Stage 6: Final"
        COPY_SPDX["COPY --from=spdx-merger<br/>merged-SBoM-deep.spdx<br/>→ /usr/local/etc/srsran_image.spdx"]
    end
    
    BASE --> ADD_SRC
    ADD_SRC --> INSTALL_DEPS
    INSTALL_DEPS --> BUILD_ROHC
    BUILD_ROHC --> COPY_ROHC
    COPY_ROHC --> BUILD_UHD_DPDK
    BUILD_UHD_DPDK --> BUILD_SRSRAN
    BUILD_SRSRAN --> COPY_BINS
    COPY_BINS --> INSTALL_RUNTIME
    INSTALL_RUNTIME --> SET_LDPATH
    SET_LDPATH --> GEN_SBOM
    GEN_SBOM --> MERGE_SBOM
    MERGE_SBOM --> COPY_SPDX
```

**Build Arguments:**

```dockerfile
# From docker/Dockerfile
ARG OS_VERSION=24.04
ARG UHD_VERSION=4.7.0.0
ARG DPDK_VERSION=24.11.2
ARG MARCH=native           # or x86-64-v3, x86-64-v4, armv8.2-a+crypto
ARG NUM_JOBS=""            # Empty for nproc
ARG EXTRA_CMAKE_ARGS=""    # e.g., -DFORCE_DEBUG_INFO=On
```

**Runtime Image Contents:**

The final image includes:
- Executables: `gnb`, `srscu`, `srsdu`, `gnb_split_8`, `gnb_split_7_2`, `ru_emulator`
- Runtime libraries: UHD, DPDK, ROHC, FFTW, mbedTLS, SCTP, YAML-CPP
- SPDX SBOM: Software Bill of Materials at `/usr/local/etc/srsran_image.spdx`
- No build tools or source code (multi-stage optimization)

**Sources:** [docker/Dockerfile:21-178]()

### Build System Integration with CI

The CI pipeline uses the build system with various configurations:

**CI Build Template:**

```yaml
# From .gitlab/ci-shared/build.yml
.build_and_unit_template:
  image: ${CR_REGISTRY_URI}/srsgnb/builder-${OS}:${DOCKER_BUILDER_VERSION}
  variables:
    OS: "ubuntu-24.04"
    COMPILER: "gcc"
    CMAKE_BUILD_TYPE: ""  # Empty for default
    MARCH: ""             # Empty for native
    ENABLE_FFTW: ""       # Empty for default
    ENABLE_UHD: ""
    ENABLE_DPDK: ""
    ENABLE_GCOV: ""       # Coverage instrumentation
    ENABLE_ASAN: ""       # Address sanitizer
    ENABLE_TSAN: ""       # Thread sanitizer
  before_script:
    - |
      # Construct BUILD_CMD from variables
      for var in CMAKE_BUILD_TYPE LINKER ASSERT_LEVEL ENABLE_FFTW \
                 ENABLE_UHD ENABLE_DPDK MARCH; do
        if [ -n "${!var}" ]; then
          BUILD_ARGS="-D${var}=${!var} ${BUILD_ARGS}"
        fi
      done
    - |
      # Setup library paths
      export LD_LIBRARY_PATH=/opt/rohc/lib:${LD_LIBRARY_PATH}
      if [ -n "${DPDK_VERSION}" ]; then
        BUILD_CMD="-d ${DPDK_VERSION} ${BUILD_CMD}"
        export LD_LIBRARY_PATH=/opt/dpdk/${DPDK_VERSION}/lib/...:${LD_LIBRARY_PATH}
      fi
    - |
      # Define build and test functions
      build_srsran() {
        builder.sh -m "-j${KUBERNETES_CPU_REQUEST} ${SRS_TARGET}" ${BUILD_CMD} ${SRSRANDIR}
      }
      launch_tests_srsran() {
        cd ${SRSRANDIR}/build
        ctest -j${KUBERNETES_CPU_REQUEST} --schedule-random --output-on-failure
      }
```

**Sources:** [.gitlab/ci-shared/build.yml:4-132]()

## CI/CD Pipeline Architecture

The srsRAN Project employs a comprehensive GitLab CI/CD pipeline that orchestrates builds, tests, and releases across multiple environments. The pipeline is defined in [.gitlab-ci.yml:1-738]() with additional configuration in [.gitlab/ci/build.yml:1-1316](), [.gitlab/ci/e2e.yml:1-774](), and [.gitlab/ci/release.yml:1-665]().

### Pipeline Stages and Flow

```mermaid
graph TB
    subgraph "Merge Request Pipeline"
        MR_CI["ci stage<br/>Plugin Resolution<br/>Builder Triggers"]
        MR_STATIC["static stage<br/>Headers Check<br/>Include Guards<br/>Code Format<br/>clang-tidy incremental"]
        MR_BUILD["build and unit tests<br/>smoke relwithdeb cached<br/>intermediate commits<br/>valgrind changed tests"]
        MR_MANUAL["manual stage<br/>smoke zmq<br/>User-triggered tests"]
        MR_DOC["documentation<br/>unit coverage<br/>Coverage Report"]
        MR_POST[".post<br/>validate blocked MRs"]
    end
    
    subgraph "Nightly Pipeline"
        NIGHT_BUILD["build and unit tests<br/>smoke release update cache<br/>Matrix: ubuntu/rhel/archlinux<br/>Matrix: gcc/clang<br/>Matrix: Release/Debug"]
        NIGHT_ZMQ["zmq stage<br/>amari 1-64 UEs<br/>CUDU split tests<br/>RIC tests"]
        NIGHT_TM["test mode stage<br/>test mode ue<br/>test mode ru<br/>sanitizer variants"]
        NIGHT_RF["rf stage<br/>android b200/x300<br/>amari b200<br/>viavi tests"]
        NIGHT_STATIC["static analysis<br/>clang-tidy<br/>cppcheck<br/>clangsa"]
        NIGHT_DOC["documentation<br/>unit coverage dev<br/>pages deployment"]
    end
    
    subgraph "Release Pipeline"
        REL_PRE["pre private<br/>check version updated<br/>generate testvector tar"]
        REL_PRIV["private<br/>update private branch<br/>update plugins"]
        REL_PUB["public<br/>push to GitHub<br/>sync branches"]
        REL_POST["post release<br/>create GitLab release<br/>upload artifacts"]
    end
    
    MR_CI --> MR_STATIC
    MR_STATIC --> MR_BUILD
    MR_BUILD --> MR_MANUAL
    MR_BUILD --> MR_DOC
    MR_DOC --> MR_POST
    
    NIGHT_BUILD --> NIGHT_STATIC
    NIGHT_BUILD --> NIGHT_ZMQ
    NIGHT_ZMQ --> NIGHT_TM
    NIGHT_TM --> NIGHT_RF
    NIGHT_RF --> NIGHT_DOC
    
    REL_PRE --> REL_PRIV
    REL_PRIV --> REL_PUB
    REL_PUB --> REL_POST
```

**Sources:** [.gitlab-ci.yml:44-60](), [.gitlab/ci/build.yml:1-255]()

The pipeline consists of three primary workflows:

| Workflow | Trigger | Purpose | Duration |
|----------|---------|---------|----------|
| Merge Request | Git push to MR | Fast validation of changes | 1-2 hours |
| Nightly | Scheduled at 23:00 CET | Comprehensive testing matrix | 8-12 hours |
| Release | Git tag creation | Package and publish releases | 2-4 hours |

### Build Job Matrix

The build system generates multiple configurations to ensure compatibility across platforms and build types. The primary build job template is `.build_and_unit_template` defined in [.gitlab/ci-shared/build.yml:4-132]().

**Build Configuration Variables:**

```mermaid
graph LR
    subgraph "Platform Variables"
        OS["OS<br/>ubuntu-22.04/24.04/25.04/25.10<br/>debian-11/12<br/>rhel-8<br/>archlinux-latest"]
        COMPILER["COMPILER<br/>gcc<br/>clang"]
        INFRASTRUCTURE_TAG["INFRASTRUCTURE_TAG<br/>amd64 (x86-64 baseline)<br/>amd64-avx2 (x86-64-v3)<br/>amd64-avx2-avx512 (x86-64-v4)<br/>arm64 (armv8-a)"]
        MARCH["MARCH<br/>x86-64 / x86-64-v3 / x86-64-v4<br/>armv8-a / armv8.2-a+crypto+fp16"]
    end
    
    subgraph "Build Type Variables"
        CMAKE_BUILD_TYPE["CMAKE_BUILD_TYPE<br/>Release<br/>RelWithDebInfo<br/>Debug"]
        ASSERT_LEVEL["ASSERT_LEVEL<br/>MINIMAL<br/>NORMAL<br/>PARANOID"]
        LINKER["LINKER<br/>mold (fast)<br/>lld<br/>ld (default)"]
    end
    
    subgraph "Feature Flags"
        ENABLE_FFTW["ENABLE_FFTW<br/>True/False"]
        ENABLE_MKL["ENABLE_MKL<br/>Intel MKL (x86-64)"]
        ENABLE_ARMPL["ENABLE_ARMPL<br/>ARM Perf Libs (arm64)"]
        ENABLE_UHD["ENABLE_UHD<br/>USRP support"]
        ENABLE_DPDK["ENABLE_DPDK<br/>DPDK support"]
        ENABLE_ZEROMQ["ENABLE_ZEROMQ<br/>ZMQ RF simulator"]
    end
    
    subgraph "Testing Flags"
        TEST_MODE["TEST_MODE<br/>default<br/>coverage<br/>valgrind<br/>tsan<br/>asan<br/>none"]
        ENABLE_GCOV["ENABLE_GCOV<br/>Coverage instrumentation"]
        ENABLE_ASAN["ENABLE_ASAN<br/>Address Sanitizer"]
        ENABLE_TSAN["ENABLE_TSAN<br/>Thread Sanitizer"]
        ENABLE_UBSAN["ENABLE_UBSAN<br/>UB Sanitizer"]
    end
    
    subgraph "Output Artifacts"
        BINARIES["Build Artifacts<br/>gnb, srscu, srsdu executables<br/>Stored in build/ directory"]
        XUNIT["Test Results<br/>xunit.xml<br/>JUnit-format test report"]
        COVERAGE["Coverage Report<br/>coverage.xml<br/>Cobertura format"]
        FINGERPRINT["Binary Fingerprints<br/>MD5 hashes of executables<br/>For incremental testing"]
    end
    
    OS --> BINARIES
    COMPILER --> BINARIES
    CMAKE_BUILD_TYPE --> BINARIES
    MARCH --> BINARIES
    ENABLE_FFTW --> BINARIES
    ENABLE_GCOV --> COVERAGE
    TEST_MODE --> XUNIT
    BINARIES --> FINGERPRINT
```

**Key Build Configurations:**

**Smoke Builds (Merge Request):**

These provide fast feedback on merge requests with build caching enabled:

```yaml
# From .gitlab/ci/build.yml:419-433
smoke relwithdeb cached:
  extends: .smoke relwithdeb
  timeout: 1 hour
  variables:
    OS: ubuntu-24.04
    COMPILER: clang
    CMAKE_BUILD_TYPE: RelWithDebInfo
    ASSERT_LEVEL: PARANOID
    MARCH: x86-64-v3
    LINKER: mold
  cache:
    - key: ${OS}-${COMPILER}-${CMAKE_BUILD_TYPE}-${MARCH}
      paths: [ccache]
      policy: pull-push  # Reuse and update cache
```

**Intermediate Commits Validation:**

Validates that each commit in the MR branch builds successfully:

```yaml
# From .gitlab/ci/build.yml:643-673
intermediate commits cached:
  script:
    - git fetch origin $CI_MERGE_REQUEST_TARGET_BRANCH_NAME
    - |
      for rev in $(git rev-list origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME..origin/$CI_MERGE_REQUEST_SOURCE_BRANCH_NAME)
      do
        git checkout $rev
        build_srsgnb
      done
    - launch_tests  # Only run tests on final commit
```

**Nightly Build Matrix:**

Comprehensive validation across all supported platforms:

```yaml
# From .gitlab/ci/build.yml:1035-1051
ubuntu-24.04 amd64 avx2:
  extends: .build_and_unit
  variables:
    OS: ubuntu-24.04
    MARCH: x86-64-v3
    INFRASTRUCTURE_TAG: amd64-avx2
  parallel:
    matrix:
      # Basic matrix: 2 compilers × 3 build types × 3 assert levels = 18 jobs
      - COMPILER: [gcc, clang]
        CMAKE_BUILD_TYPE: [Release, RelWithDebInfo, Debug]
        ASSERT_LEVEL: [MINIMAL, NORMAL, PARANOID]
      # MKL variant: Additional 18 jobs with Intel MKL instead of FFTW
      - COMPILER: [gcc, clang]
        CMAKE_BUILD_TYPE: [Release, RelWithDebInfo, Debug]
        ASSERT_LEVEL: [MINIMAL, NORMAL, PARANOID]
        ENABLE_FFTW: "False"
        ENABLE_MKL: "True"
```

**Sanitizer Builds:**

Special builds for detecting bugs:

```yaml
# Address Sanitizer (from .gitlab/ci/build.yml:886-900)
smoke asan:
  variables:
    OS: ubuntu-24.04
    COMPILER: clang
    CMAKE_BUILD_TYPE: Debug
    ENABLE_ASAN: "True"

# Thread Sanitizer (from .gitlab/ci/build.yml:293-305)
smoke tsan:
  variables:
    OS: ubuntu-25.10
    COMPILER: clang
    CMAKE_BUILD_TYPE: Debug
    ENABLE_TSAN: "True"
    TEST_MODE: tsan

# Valgrind (from .gitlab/ci/build.yml:336-352)
smoke valgrind:
  variables:
    OS: ubuntu-24.04
    COMPILER: gcc
    CMAKE_BUILD_TYPE: Debug
    TEST_MODE: valgrind
    CTEST_TIMEOUT: 3600  # 1 hour per test
```

**Packaging:**

Debian package generation for distribution:

```yaml
# From .gitlab/ci/build.yml:920-964
package:
  extends: .deb-package
  variables:
    PROJECT_NAME: srsran-project
    RELEASE_VERSION: "99.9"
    extraopts: -DMARCH=x86-64-v3
  parallel:
    matrix:
      - OS_VERSION: ["22.04", "24.04", "25.04", "25.10"]
```

**Sources:** [.gitlab/ci/build.yml:258-391](), [.gitlab/ci/build.yml:419-433](), [.gitlab/ci/build.yml:643-673](), [.gitlab/ci/build.yml:1035-1070](), [.gitlab/ci/build.yml:886-916]()

### Static Analysis and Code Quality

The pipeline enforces code quality through multiple static analysis tools running in the `static` stage:

```mermaid
graph TB
    subgraph "Pre-merge Checks"
        HEADERS["headers<br/>License header validation<br/>AGPL compliance"]
        GUARDS["include-guards<br/>Header guard format<br/>Path-based naming"]
        FORMAT["full-code-format<br/>clang-format validation<br/>On .clang-format changes"]
    end
    
    subgraph "Static Analysis Tools"
        TIDY_INC["clang-tidy incremental<br/>Changed files only<br/>Fork point comparison<br/>Manual/auto on approval"]
        TIDY["clang-tidy<br/>Full codebase<br/>Nightly execution<br/>Index generation"]
        CPPCHECK["cppcheck<br/>Static bug detection<br/>Template recursion: 5<br/>2-hour timeout"]
        CLANGSA["clangsa<br/>Cross-translation unit<br/>Manual trigger<br/>8-hour timeout"]
    end
    
    subgraph "Output Formats"
        CODEQUALITY["CodeChecker Reports<br/>code-quality-report.json<br/>HTML visualization"]
        ARTIFACTS["Analysis Artifacts<br/>codechecker-*-html/"]
    end
    
    HEADERS --> FORMAT
    GUARDS --> FORMAT
    
    TIDY_INC --> CODEQUALITY
    TIDY --> CODEQUALITY
    CPPCHECK --> CODEQUALITY
    CLANGSA --> CODEQUALITY
    
    CODEQUALITY --> ARTIFACTS
```

**Sources:** [.gitlab-ci.yml:336-449](), [.gitlab-ci.yml:440-511]()

The static analysis infrastructure uses a custom Docker image with CodeChecker [.gitlab-ci.yml:371-442](). Key features:

- **Incremental Analysis**: `clang-tidy incremental` analyzes only changed files by comparing against the merge request target branch [.gitlab-ci.yml:455-486]()
- **Per-file Timeout**: Analysis processes are monitored and killed after 600 seconds to prevent hangs [.gitlab-ci.yml:394-430]()
- **Skip List**: Excludes test code, external libraries, and auto-generated ASN.1 code [.gitlab-ci.yml:397-410]()


### Build Caching Strategy

The CI system uses ccache (compiler cache) to accelerate rebuilds by caching compilation results:

**Cache Configuration:**

```yaml
# Cache key construction from .gitlab/ci/build.yml:63-71
.cache_build_set: &cache_build_set
  - key: ${OS}-${COMPILER}-${CMAKE_BUILD_TYPE}-${MARCH}
    paths: [ccache]
    policy: push  # Only write, don't read

.cache_build_get: &cache_build_get
  - key: ${OS}-${COMPILER}-${CMAKE_BUILD_TYPE}-${MARCH}
    paths: [ccache]
    policy: pull-push  # Read and update
```

**ccache Setup in builder.sh:**

```bash
# From docker/scripts/builder.sh:212-215
export CCACHE_BASEDIR=${PWD}
export CCACHE_DIR=${PWD}/${CACHE_FOLDER}  # Default: ccache/
export CCACHE_COMPILERCHECK=content       # Hash file contents, not timestamps
```

**Cache Management Strategies:**

| Job Type | Cache Policy | Purpose | Cache Size Limit |
|----------|-------------|---------|------------------|
| **MR Builds** | `pull-push` | Reuse nightly cache, update with MR changes | 3 GB (CCACHE_MAXSIZE) |
| **Nightly Builds** | `push` only | Rebuild cache from scratch for freshness | 3 GB |
| **Manual Builds** | `pull-push` | Standard reuse | 3 GB |

**Cache Key Components:**

The cache key ensures isolation between incompatible build configurations:
- `${OS}`: Prevents mixing Ubuntu 22.04 and 24.04 object files
- `${COMPILER}`: Separates gcc and clang outputs
- `${CMAKE_BUILD_TYPE}`: Isolates Release, Debug, RelWithDebInfo
- `${MARCH}`: Prevents mixing AVX2 (x86-64-v3) and AVX512 (x86-64-v4) code

**Example Cache Keys:**
- `ubuntu-24.04-gcc-Release-x86-64-v3`
- `ubuntu-24.04-clang-RelWithDebInfo-x86-64-v3`
- `ubuntu-24.04-gcc-Release-armv8.2-a+crypto+fp16+dotprod`

**Cache Statistics:**

The build system reports ccache effectiveness:

```bash
# From docker/scripts/builder.sh:228,258
ccache -z  # Zero statistics before build
ccache -sv # Show verbose statistics after build
```

**Sources:** [.gitlab/ci/build.yml:63-71](), [docker/scripts/builder.sh:212-215,228,258](), [.gitlab/ci-shared/build.yml:42-44]()

### Test Fingerprinting and Incremental Testing

The CI system includes a test fingerprinting mechanism to run only tests affected by code changes:

**Fingerprint Generation:**

```python
# From .gitlab/ci/builders/changed_tests.py:24-44
def _get_md5_sum(file_list):
    """Generate MD5 hashes of test executables"""
    args = " ".join(f'"{f}"' for f in file_list)
    stream = os.popen(f"md5sum -b {args}")
    result = [l.split()[0] for l in stream.readlines()]
    return result

def _get_file_info(files):
    """Extract MD5 and modification time for each file"""
    md5 = _get_md5_sum(files)
    mtime = [_get_mod_time(f) for f in files]
    return {"filename": files, "md5": md5, "mtime": mtime}

def _get_ctests(directory):
    """Query CTest for test list"""
    stream = os.popen(f"ctest --test-dir {directory} --show-only=json-v1")
    js = stream.read()
    data = json.loads(js)
    return data
```

**Fingerprint-Based Test Selection:**

Used in `valgrind changed tests` job:

```yaml
# From .gitlab/ci/build.yml:675-725
valgrind changed tests:
  variables:
    FINGERPRINT: "fingerprints.csv"
  script:
    # Build at fork point, generate fingerprints
    - git checkout $FORK_POINT
    - OUTPUT_FINGERPRINT="${FINGERPRINT}" build_srsgnb
    
    # Build at MR head
    - git checkout origin/$CI_MERGE_REQUEST_SOURCE_BRANCH_NAME
    - build_srsgnb
    
    # Run only changed tests with valgrind
    - |
      cd ${CI_PROJECT_DIR}/build
      CTEST_SUBSET=$(/usr/local/builder_tools/bin/python /usr/local/bin/changed_tests.py -b . -i "../${FINGERPRINT}" -d md5)
      if [ -n "${CTEST_SUBSET}" ]; then
        ctest -I 0,0,0,${CTEST_SUBSET} -T memcheck
      fi
```

**Benefits:**
- Reduces valgrind runtime from hours to minutes by testing only affected executables
- Compares MD5 hashes of test binaries before and after code changes
- Avoids redundant memory checking of unchanged components

**Sources:** [.gitlab/ci/builders/changed_tests.py:1-136](), [.gitlab/ci/build.yml:675-728]()

## E2E Testing Framework

The End-to-End (E2E) testing framework, called **Retina**, orchestrates integration tests across multiple testbed types. It manages network components (gNB, 5G Core, UE) and executes comprehensive test scenarios. The framework is implemented in Python using pytest and gRPC.

### Retina Architecture

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        PYTEST["pytest Test Runner<br/>tests/e2e/tests/*.py<br/>Parametrization<br/>Fixtures"]
        RETINA_MGR["RetinaTestManager<br/>Resource allocation<br/>Pod lifecycle<br/>Artifact collection"]
        RETINA_DATA["RetinaTestData<br/>Test configuration<br/>Parameter storage<br/>Result metadata"]
    end
    
    subgraph "Component Control (gRPC Stubs)"
        GNB_STUB["GNBStub<br/>Start/Stop<br/>Configuration<br/>Command execution"]
        UE_STUB["UEStub<br/>Attach/Detach<br/>IPerf/Ping<br/>Mobility<br/>RRC messages"]
        FIVEGC_STUB["FiveGCStub<br/>Subscriber mgmt<br/>Session setup<br/>Network config"]
        RIC_STUB["NearRtRicStub<br/>xApp management<br/>E2 interface<br/>KPM/RC"]
        CE_STUB["ChannelEmulatorStub<br/>NTN scenarios<br/>Fading profiles<br/>Delay injection"]
        VIAVI_STUB["Viavi Client<br/>Campaign execution<br/>Test automation<br/>KPI collection"]
    end
    
    subgraph "Test Step Helpers"
        CONFIG["configure_test_parameters<br/>Band/BW/SCS setup<br/>NTN configuration<br/>Metric server config"]
        STUB_HELPERS["start_and_attach<br/>iperf_parallel<br/>ping_start<br/>ue_move<br/>stop"]
        KPIS["get_kpis<br/>Throughput analysis<br/>Latency stats<br/>Error rates"]
    end
    
    subgraph "Testbed Types"
        ZMQ["ZMQ Testbed<br/>Simulated air interface<br/>Amarisoft UE simulator<br/>1-64 UEs"]
        RF["RF Testbed<br/>Real hardware<br/>USRP B200/N300<br/>Android devices"]
        VIAVI_TB["Viavi Testbed<br/>TS8000 equipment<br/>32 simulated UEs<br/>Fading channels"]
        TEST_MODE["Test Mode<br/>Internal traffic gen<br/>No external UE<br/>PHY validation"]
    end
    
    PYTEST --> RETINA_MGR
    PYTEST --> RETINA_DATA
    
    RETINA_MGR --> GNB_STUB
    RETINA_MGR --> UE_STUB
    RETINA_MGR --> FIVEGC_STUB
    RETINA_MGR --> RIC_STUB
    RETINA_MGR --> CE_STUB
    RETINA_MGR --> VIAVI_STUB
    
    PYTEST --> CONFIG
    PYTEST --> STUB_HELPERS
    PYTEST --> KPIS
    
    CONFIG --> GNB_STUB
    STUB_HELPERS --> UE_STUB
    STUB_HELPERS --> GNB_STUB
    STUB_HELPERS --> FIVEGC_STUB
    
    GNB_STUB -.runs on.-> ZMQ
    GNB_STUB -.runs on.-> RF
    GNB_STUB -.runs on.-> VIAVI_TB
    GNB_STUB -.runs on.-> TEST_MODE
```

**Core Components:**

The Retina framework is located in `tests/e2e/` and consists of:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Test Suite** | `tests/e2e/tests/*.py` | Pytest test implementations (iperf, ping, viavi, etc.) |
| **Test Steps** | `tests/e2e/tests/steps/` | Reusable test helpers (stub.py, configuration.py, kpis.py) |
| **gRPC Stubs** | `tests/e2e/tests/steps/stub.py` | Component control interfaces (GNBStub, UEStub, FiveGCStub) |
| **Configuration** | `tests/e2e/pyproject.toml` | Pytest markers, dependencies, test organization |
| **Test Declarations** | `tests/e2e/tests/viavi/test_declaration.yml` | Viavi test definitions and pass/fail criteria |

**Sources:** [tests/e2e/tests/steps/stub.py:1-174](), [tests/e2e/tests/steps/configuration.py:1-147](), [tests/e2e/tests/iperf.py:1-340]()

### Testbed Configurations

The E2E framework supports four primary testbed types, each optimized for different testing scenarios:

| Testbed | Air Interface | UE Type | Typical Load | Test Duration | Use Case |
|---------|---------------|---------|--------------|---------------|----------|
| **ZMQ** | Simulated (ZeroMQ) | Amarisoft UE simulator | 1-64 UEs | 5-30 min | Functional testing, multi-UE scenarios |
| **RF** | Real (USRP) | Android phones, COTS UE | 1-4 UEs | 10-60 min | Integration testing, real device validation |
| **Viavi** | Simulated (TS8000) | Professional test equipment | 1-32 UEs | 25 min - 24 hrs | Conformance testing, long-duration stability |
| **Test Mode** | Internal loopback | None (internal traffic gen) | N/A | 5-15 min | PHY layer validation, performance benchmarks |

#### ZMQ Testbed

ZMQ tests use the Amarisoft UE simulator connected via ZeroMQ sockets for a fully simulated air interface. This enables high-speed testing without real RF hardware.

**ZMQ Test Examples:**

```python
# From tests/e2e/tests/iperf.py:79-124
@mark.parametrize("direction", (
    param(IPerfDir.DOWNLINK, id="downlink", marks=mark.downlink),
    param(IPerfDir.UPLINK, id="uplink", marks=mark.uplink),
    param(IPerfDir.BIDIRECTIONAL, id="bidirectional", marks=mark.bidirectional),
))
@mark.parametrize("protocol", (
    param(IPerfProto.UDP, id="udp", marks=mark.udp),
    param(IPerfProto.TCP, id="tcp", marks=mark.tcp),
))
@mark.parametrize("band, common_scs, bandwidth", (
    param(3, 15, 10, id="band:%s-scs:%s-bandwidth:%s"),
    param(41, 30, 50, id="band:%s-scs:%s-bandwidth:%s"),
    param(78, 30, 20, id="band:%s-scs:%s-bandwidth:%s"),
))
@mark.zmq
def test_zmq(
    ue_4: Sequence[UEStub],
    fivegc: FiveGCStub,
    gnb: GNBStub,
    band: int,
    common_scs: int,
    bandwidth: int,
    protocol: IPerfProto,
    direction: IPerfDir,
):
    """
    ZMQ 4 UE IPerf test with parametrized band/SCS/BW and traffic direction
    """
```

**CI Job Definitions:**

```yaml
# From .gitlab/ci/e2e.yml:139-157
amari 1UE:
  extends: .zmq
  variables:
    TESTBED: zmq
    MARKERS: "zmq and smoke"  # Run quick smoke tests

amari 4UE:
  extends: .zmq
  variables:
    TESTBED: zmq_4x4_mimo
    MARKERS: "zmq_4x4_mimo"

amari 32UE:
  extends: .zmq
  timeout: 2 hours
  variables:
    TESTBED: zmq_srsue_asan
    MARKERS: "zmq_2x2_mimo or zmq_pucch"

amari 64UE 2x2 mimo:
  extends: .zmq
  timeout: 2 hours
  variables:
    TESTBED: zmq_2x2_mimo
    MARKERS: "zmq_2x2_mimo and not android and not viavi"
```

**Sources:** [tests/e2e/tests/iperf.py:79-157](), [.gitlab/ci/e2e.yml:139-286]()

#### RF Testbed

RF tests use real USRP hardware (B200, N300, X300) and commercial Android devices to validate performance with real radio conditions.

**Testbed Variants:**
- `rf_b200`: Entry-level USRP with single Android device [.gitlab/ci/e2e.yml:466-499]()
- `android_b200`: Standard Android testing [.gitlab/ci/e2e.yml:504-531]()
- `android_x300`: High-performance testing with USRP X300 [.gitlab/ci/e2e.yml:533-544]()

**RF Test Configuration:**

```python
# From tests/e2e/tests/iperf.py:433-468
@mark.rf
@mark.android_hp
def test_android_hp(
    ue: UEStub,
    fivegc: FiveGCStub,
    gnb: GNBStub,
    band: int,
    common_scs: int,
    bandwidth: int,
    protocol: IPerfProto,
    direction: IPerfDir,
):
    """
    High-performance Android UE test with RF-specific tuning
    """
    _iperf(
        ue_array=(ue,),
        gnb=gnb,
        fivegc=fivegc,
        band=band,
        common_scs=common_scs,
        bandwidth=bandwidth,
        sample_rate=None,
        protocol=protocol,
        bitrate=None,
        duration=20,
        direction=direction,
        # RF-specific parameters
        time_alignment_calibration="auto",  # Auto timing adjustment
        warning_as_errors=False,  # RF may have timing warnings
        global_timing_advance=-1,
        gnb_post_cmd=("ru_sdr expert_cfg --low_phy_dl_throttling=0.5",),  # Reduce DL throttling
    )
```

**CI Job Definitions:**

```yaml
# From .gitlab/ci/e2e.yml:466-544
rf b200:
  extends: .rf
  parallel:
    matrix:
      - TESTBED: [rf_b200, rf_b200_tdd]
  variables:
    MARKERS: "rf_b200"

android b200:
  extends: .rf
  parallel:
    matrix:
      - TESTBED: [android_b200, android_b200_tdd]
        MARKERS: "android_b200"
      - TESTBED: [android_b200_asan_tdd, android_b200_asan]
        MARKERS: "android_b200 and smoke"

android x300:
  extends: .rf
  variables:
    TESTBED: android_x300
    MARKERS: "android_x300"
```

**Sources:** [tests/e2e/tests/iperf.py:433-468](), [.gitlab/ci/e2e.yml:466-544]()

#### Viavi Testbed

Viavi tests use professional TS8000 test equipment for certification-grade validation with configurable fading channels and precise measurements.

```mermaid
graph LR
    subgraph "Viavi Test Flow"
        YAML["test_declaration.yml<br/>Test definitions<br/>KPI criteria<br/>GNB config"]
        PYTEST["viavi.py<br/>Test execution<br/>Campaign loader"]
        VIAVI_API["Viavi Client<br/>REST API<br/>Campaign control<br/>Result retrieval"]
        TS8000["TS8000 Equipment<br/>RF generation<br/>UE simulation<br/>Measurement"]
        GNB_DUT["gNB (DUT)<br/>Open RAN FH interface<br/>O-RU connection"]
    end
    
    YAML --> PYTEST
    PYTEST --> VIAVI_API
    VIAVI_API --> TS8000
    TS8000 -.RF/Ethernet.-> GNB_DUT
```

**Test Declaration Format:**
```yaml
# From tests/e2e/tests/viavi/test_declaration.yml
tests:
  - id: "32UE ideal UDP bidirectional"
    campaign_filename: "C:\\ci\\CI 4x4 ORAN-FH-complete.xml"
    test_name: "32UE ideal UDP bidirectional"
    test_timeout: 1500  # 25 minutes
    gnb_extra_config:
      ru_ofh:
        t1a_max_up: 400
        t1a_min_up: 120
      metrics:
        enable_log: true
    # Pass/Fail Criteria
    expected_dl_bitrate: 1.2e+9
    expected_ul_bitrate: 72.0e+6
    expected_max_late_harqs: 4
    expected_nof_kos: 5
    warning_as_errors: true
```

**Viavi Job Variants:**
- `viavi 1UE`: Single UE ideal/fading scenarios [.gitlab/ci/e2e.yml:580-603]()
- `viavi 32UE UDP/TCP`: Multi-UE throughput tests [.gitlab/ci/e2e.yml:605-628]()
- `viavi 1h/3h/24h`: Long-duration stability tests [.gitlab/ci/e2e.yml:630-684]()

**Sources:** [.gitlab/ci/e2e.yml:562-684](), [tests/e2e/tests/viavi/test_declaration.yml:1-544](), [tests/e2e/tests/viavi.py:1-775]()

#### Test Mode

Test mode validates the PHY layer and RU interface without requiring external UEs. The gNB generates internal test traffic.

**Test Mode Variants:**
- `test mode ue`: UE-side test mode [.gitlab/ci/e2e.yml:364-376]()
- `test mode ru`: RU-side test mode with RU emulator [.gitlab/ci/e2e.yml:392-406]()
- `test mode ru acc100`: Hardware FEC acceleration testing [.gitlab/ci/e2e.yml:444-454]()

**Sources:** [.gitlab/ci/e2e.yml:364-461](), [tests/e2e/tests/test_mode.py:1-569]()

### Test Execution Workflow

```mermaid
sequenceDiagram
    participant pytest
    participant retina_manager
    participant gnb_stub as GNBStub
    participant ue_stub as UEStub
    participant fivegc_stub as FiveGCStub
    participant kpis as get_kpis
    
    Note over pytest: Test Function Invocation
    pytest->>retina_manager: configure_artifacts()
    pytest->>retina_manager: Configure test parameters
    
    Note over retina_manager,fivegc_stub: Network Setup
    retina_manager->>fivegc_stub: AddUESubscriber()
    retina_manager->>fivegc_stub: Start(FiveGCStartInfo)
    retina_manager->>gnb_stub: Start(GNBStartInfo)
    gnb_stub-->>retina_manager: Started (timeout: 2s check)
    
    Note over ue_stub: UE Attach Phase
    loop For each UE
        retina_manager->>ue_stub: Start(UEStartInfo)
        ue_stub-->>retina_manager: UEAttachedInfo (timeout: 90s)
    end
    
    Note over ue_stub: Traffic Generation
    alt IPerf Test
        retina_manager->>ue_stub: IPerf(IPerfRequest)
        ue_stub-->>retina_manager: IPerfResponse (bitrate, jitter)
    else Ping Test
        retina_manager->>ue_stub: Ping(PingRequest)
        ue_stub-->>retina_manager: PingResponse (latency, packet loss)
    end
    
    Note over gnb_stub,kpis: KPI Collection
    retina_manager->>gnb_stub: GetMetrics()
    gnb_stub-->>retina_manager: Metrics (throughput, latency, errors)
    retina_manager->>kpis: get_kpis(gnb_metrics)
    kpis-->>retina_manager: KPIs object
    
    Note over retina_manager,fivegc_stub: Teardown
    retina_manager->>ue_stub: Stop(timeout: 5s)
    retina_manager->>gnb_stub: Stop(timeout: 15s)
    retina_manager->>fivegc_stub: Stop()
    
    Note over pytest: Artifact Download
    pytest->>retina_manager: Download logs/pcaps/traces
    pytest->>pytest: Assert KPIs
```

**Sources:** [tests/e2e/tests/steps/stub.py:134-174](), [tests/e2e/tests/iperf.py:616-783]()

### Test Parameterization and Markers

The E2E tests use pytest markers and parameterization to create test matrices:

```python
# From tests/e2e/tests/iperf.py
@mark.parametrize("direction", (
    param(IPerfDir.DOWNLINK, id="downlink", marks=mark.downlink),
    param(IPerfDir.UPLINK, id="uplink", marks=mark.uplink),
    param(IPerfDir.BIDIRECTIONAL, id="bidirectional", marks=mark.bidirectional),
))
@mark.parametrize("protocol", (
    param(IPerfProto.UDP, id="udp", marks=mark.udp),
    param(IPerfProto.TCP, id="tcp", marks=mark.tcp),
))
@mark.parametrize("band, common_scs, bandwidth", (
    param(3, 15, 10, id="band:%s-scs:%s-bandwidth:%s"),
    param(78, 30, 20, id="band:%s-scs:%s-bandwidth:%s"),
))
@mark.android
def test_android(ue, fivegc, gnb, band, common_scs, bandwidth, protocol, direction):
    # Test implementation
```

**Key Pytest Markers:**
- Testbed selection: `zmq`, `rf_b200`, `android`, `viavi`, `test_mode`
- Traffic type: `udp`, `tcp`, `downlink`, `uplink`, `bidirectional`
- Special configs: `zmq_2x2_mimo`, `zmq_4x4_mimo`, `android_hp`, `fr2`
- Test scope: `smoke` (quick validation), standard (full test)

**Sources:** [tests/e2e/tests/iperf.py:79-340](), [tests/e2e/pyproject.toml:31-64]()

### Test Helper Functions

The test framework provides reusable helper functions in `tests/e2e/tests/steps/stub.py`:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `start_and_attach()` | Initialize network and attach UEs | `ue_startup_timeout`, `attach_timeout`, `inter_ue_start_period` |
| `iperf_parallel()` | Run IPerf on multiple UEs simultaneously | `ue_iperf_timeout_per_mb`, `bitrate_threshold` |
| `iperf_sequentially()` | Run IPerf on UEs one by one | `duration`, `protocol`, `direction` |
| `ping_start()` | Initiate ping tests | `count`, `interval`, `packet_size` |
| `ue_move()` | Trigger UE mobility/handover | `target_position`, `initial_position` |
| `ue_reestablishment()` | Force RRC reestablishment | `cause`, `wait_for_completion` |
| `stop()` | Graceful shutdown of all components | `ue_stop_timeout`, `gnb_stop_timeout` |

**Example Usage:**
```python
# From tests/e2e/tests/steps/stub.py
attached_ues = start_and_attach(
    ue_array=ue_array,
    gnb=gnb,
    fivegc=fivegc,
    attach_timeout=90,
    inter_ue_start_period=0.5,  # Stagger UE starts
)

iperf_result = iperf_parallel(
    ue_attached_info_dict=attached_ues,
    fivegc=fivegc,
    duration=30,
    bitrate=50e6,
    protocol=IPerfProto.UDP,
    direction=IPerfDir.BIDIRECTIONAL,
)
```

**Sources:** [tests/e2e/tests/steps/stub.py:134-810]()

## CI/CD Test Execution Strategy

The pipeline executes tests in multiple stages with increasing resource requirements and duration:

### Merge Request Testing

Fast feedback loop for code changes with selective test execution:

```mermaid
graph TB
    subgraph "Immediate Validation (< 10 min)"
        STATIC_MR["Static Checks<br/>headers<br/>include-guards<br/>clang-tidy incremental"]
    end
    
    subgraph "Build Validation (30-60 min)"
        SMOKE_BUILD["smoke relwithdeb cached<br/>Quick compile check<br/>Unit tests"]
        INTERMEDIATE["intermediate commits<br/>Build every commit<br/>Catch build breakage"]
    end
    
    subgraph "Manual Trigger (1 hr)"
        SMOKE_ZMQ["smoke zmq<br/>1 UE basic scenario<br/>Attach + ping + iperf"]
        VALGRIND_CHANGED["valgrind changed tests<br/>Incremental memcheck<br/>20-minute timeout"]
    end
    
    STATIC_MR --> SMOKE_BUILD
    SMOKE_BUILD --> INTERMEDIATE
    SMOKE_BUILD --> SMOKE_ZMQ
    SMOKE_BUILD --> VALGRIND_CHANGED
```

**Key Jobs:**
- `smoke relwithdeb cached`: Primary MR build with ccache [.gitlab/ci/build.yml:376-391]()
- `intermediate commits cached`: Validates buildability of each commit [.gitlab/ci/build.yml:600-630]()
- `smoke zmq`: Quick E2E sanity test, manual or auto on approval [.gitlab/ci/e2e.yml:90-117]()
- `valgrind changed tests`: Memcheck only tests with changed fingerprints [.gitlab/ci/build.yml:632-695]()

**Sources:** [.gitlab/ci/build.yml:372-703](), [.gitlab/ci/e2e.yml:90-117]()

### Nightly Testing

Comprehensive validation across all supported configurations and testbeds:

```mermaid
graph TB
    subgraph "Build Matrix (2-4 hrs)"
        UBUNTU2204["ubuntu-22.04 amd64 avx2<br/>gcc/clang × Release/Debug<br/>18 combinations"]
        UBUNTU2404["ubuntu-24.04 amd64 avx2<br/>gcc/clang × Release/Debug<br/>18 combinations + MKL"]
        UBUNTU2404_512["ubuntu-24.04 amd64 avx512<br/>18 combinations + MKL"]
        RHEL8["rhel-8 amd64 avx2<br/>18 combinations"]
        ARM["ubuntu-24.04 arm64<br/>armv8-a, armv8.2-a+neon"]
    end
    
    subgraph "ZMQ Tests (2-4 hrs)"
        ZMQ_1UE["amari 1UE<br/>Single UE scenarios<br/>FR2 testing"]
        ZMQ_4UE["amari 4UE<br/>RAN slicing<br/>ASAN/TSAN variants"]
        ZMQ_32UE["amari 32UE<br/>iperf/ping/pucch<br/>2x2 MIMO"]
        ZMQ_64UE["amari 64UE 2x2 mimo<br/>Maximum capacity"]
        ZMQ_CUDU["CUDU split tests<br/>8-64 UEs"]
    end
    
    subgraph "RF Tests (4-8 hrs)"
        ANDROID_B200["android b200<br/>Real device tests"]
        ANDROID_X300["android x300<br/>High-performance"]
        AMARI_B200["amari b200 asan<br/>RF with sanitizers"]
    end
    
    subgraph "Test Mode (1-2 hrs)"
        TM_UE["test mode ue<br/>Internal traffic"]
        TM_RU["test mode ru<br/>RU emulation<br/>ASAN/TSAN/memcheck"]
    end
    
    subgraph "Viavi Tests (8+ hrs)"
        VIAVI_1UE["viavi 1UE<br/>Ideal/fading/MIMO"]
        VIAVI_32UE["viavi 32UE<br/>UDP/TCP/TDD"]
        VIAVI_LONG["viavi 1h/3h<br/>Long duration"]
    end
    
    UBUNTU2204 --> ZMQ_1UE
    UBUNTU2404 --> ZMQ_32UE
    UBUNTU2404_512 --> ZMQ_64UE
    
    ZMQ_32UE --> TM_UE
    ZMQ_32UE --> TM_RU
    
    TM_RU --> ANDROID_B200
    TM_RU --> AMARI_B200
    
    ANDROID_B200 --> VIAVI_1UE
    VIAVI_1UE --> VIAVI_32UE
    VIAVI_32UE --> VIAVI_LONG
```

**Nightly Schedule:**
- **23:00 CET**: "Nightly Build Unit Tests Plugin" - Build matrix, sanitizers, static analysis [.gitlab/ci/schedules.yml:23-31]()
- **21:00 CET**: "Nightly E2E Tests Plugin" - ZMQ, RF, Viavi testbeds [.gitlab/ci/schedules.yml:33-41]()

**Sources:** [.gitlab/ci/build.yml:752-1060](), [.gitlab/ci/e2e.yml:119-684](), [.gitlab/ci/schedules.yml:23-41]()

### Weekly Testing

Extended tests that require significant resources or time:

```yaml
# From .gitlab/ci/schedules.yml
Weekly:
  cron: "00 0 * * 6"  # Saturday at midnight
  variables:
    - CI_DESCRIPTION: "Weekly"
```

**Weekly Jobs:**
- `viavi um`: Unacknowledged mode (UM) RLC testing [.gitlab/ci/e2e.yml:652-659]()
- `viavi 3h`: 3-hour stability test [.gitlab/ci/e2e.yml:661-672]()
- `viavi 24h`: 24-hour endurance test [.gitlab/ci/e2e.yml:674-684]()
- Additional sanitizer builds: `clangsa` with cross-translation unit analysis [.gitlab-ci.yml:501-514]()

**Sources:** [.gitlab/ci/schedules.yml:43-51](), [.gitlab/ci/e2e.yml:652-684]()

## Build Artifacts and Packaging

### Artifact Types

The CI system produces multiple artifact types for different purposes:

| Artifact Type | Retention | Purpose | Storage Location |
|--------------|-----------|---------|------------------|
| **Build Binaries** | 10 minutes | Inter-stage communication | GitLab artifacts |
| **Unit Test Results** | 10 minutes | xUnit reports for CI dashboard | GitLab reports |
| **Coverage Reports** | 10 minutes (MR), 1 day (nightly) | Code coverage analysis | GitLab artifacts, registry |
| **Static Analysis** | 10 minutes (MR), 7 days (nightly) | CodeChecker HTML reports | GitLab artifacts |
| **E2E Logs** | Test duration | gNB logs, pcaps, metrics | Downloaded by Retina |
| **Debian Packages** | 30 days | Installation packages | GitLab package registry |
| **Docker Images** | Indefinite | Runtime containers | GitLab container registry |

### Debian Packaging

The project generates `.deb` packages for multiple Ubuntu versions:

```yaml
# From .gitlab/ci/build.yml
package:
  extends: .deb-package
  variables:
    PROJECT_NAME: srsran-project
    RELEASE_VERSION: "99.9"
    extraopts: -DMARCH=x86-64-v3
  parallel:
    matrix:
      - OS_VERSION: ["22.04", "24.04", "25.04", "25.10"]
```

**Package Contents:**
- Binary executables: `gnb`, `srscu`, `srsdu`
- Configuration files: Example YAML configs
- Documentation: Man pages, README
- Dependencies: Linked libraries (UHD, DPDK, FFTW)

**Installation Validation:**
```yaml
install-package:
  script:
    - gnb --version
```

**Sources:** [.gitlab/ci/build.yml:896-941]()

### Docker Image Build

The project maintains Docker images for containerized deployment:

```dockerfile
# From docker/Dockerfile (simplified)
FROM ubuntu:24.04 as builder
RUN apt-get update && apt-get install -y build-essential cmake
COPY . /src
RUN cmake -B/build -S/src && make -C/build

FROM ubuntu:24.04
COPY --from=builder /build/apps/gnb/gnb /usr/local/bin/
COPY docker/scripts/entrypoint.sh /
ENTRYPOINT ["/entrypoint.sh"]
```

**Docker Job:**
```yaml
gnb docker:
  extends: .docker build and push
  variables:
    DOCKER_IMAGE_NAME: ${CI_REGISTRY_IMAGE}
    DOCKER_FILE: docker/Dockerfile
    EXTRA_BUILD_ARGS: --target=gnb
```

**Sources:** [docker/Dockerfile:1-184](), [.gitlab/ci/docker.yml:1-281]()

## Release Process

The release pipeline synchronizes code between private development repositories and public GitHub repositories:

```mermaid
graph TB
    subgraph "Tag Creation"
        TAG_FORMAT["Tag Format<br/>YYYY.MM.DD (daily)<br/>YY.MM (release)<br/>name_YYYY.MM.DD (custom)"]
    end
    
    subgraph "Pre-Release Validation"
        VERSION_CHECK["check version updated<br/>Validate CHANGELOG<br/>Validate cmake version"]
        TESTVECTOR["generate testvector tar<br/>Package PHY test vectors<br/>30-day retention"]
    end
    
    subgraph "Private Branch Update"
        AUTO_MERGE["auto_merge.sh<br/>Merge to private branch<br/>Update submodules"]
        UPDATE_HEADERS["update_headers.sh<br/>Apply AGPL license<br/>Or custom headers"]
        UPDATE_PLUGIN["update plugin<br/>Trigger plugin pipelines<br/>Coordinate releases"]
    end
    
    subgraph "Public Synchronization"
        GITHUB_PUSH["push to public github<br/>Mirror to GitHub<br/>Create GitHub release"]
        RELEASE_NOTES["extract release notes<br/>Parse CHANGELOG<br/>Attach artifacts"]
    end
    
    subgraph "Post-Release"
        PUBLISH_DOCKER["publish docker<br/>Tag container images<br/>Update latest"]
        PUBLISH_DOCS["publish documentation<br/>Generate doxygen<br/>Update GitLab pages"]
    end
    
    TAG_FORMAT --> VERSION_CHECK
    VERSION_CHECK --> TESTVECTOR
    TESTVECTOR --> AUTO_MERGE
    AUTO_MERGE --> UPDATE_HEADERS
    AUTO_MERGE --> UPDATE_PLUGIN
    UPDATE_HEADERS --> GITHUB_PUSH
    UPDATE_PLUGIN --> GITHUB_PUSH
    GITHUB_PUSH --> RELEASE_NOTES
    RELEASE_NOTES --> PUBLISH_DOCKER
    RELEASE_NOTES --> PUBLISH_DOCS
```

**Sources:** [.gitlab/ci/release.yml:1-772](), [.gitlab/ci/release/auto_merge.sh:1-178]()

### Release Branches

The project maintains multiple release variants:

| Branch | Target Repository | License | Content |
|--------|------------------|---------|---------|
| `agpl_main` | `srsran/srsRAN_Project` | AGPL-3.0 | Open source release |
| `dev_<name>` | `softwareradiosystems/srsRAN_<name>` | Custom | Customer-specific variants |

**Release Job:**
```yaml
update private branch:
  variables:
    PRIVATE_BRANCH: ""  # Set from tag
    HEADERS: ""  # "true" for AGPL
    PUBLIC_PUSH_TOKEN: ""  # GitHub access
  script:
    - .gitlab/ci/release/auto_merge.sh ${CI_COMMIT_SHA} ${PRIVATE_BRANCH}
    - git submodule update
    - .gitlab/ci/release/update_headers.sh  # If HEADERS=true
    - git push origin "${PRIVATE_BRANCH}"
```

**Sources:** [.gitlab/ci/release.yml:188-237]()

## Development Workflows

### Local Development and Testing

Developers can run tests locally before pushing to CI:

```bash
# Build with same settings as CI
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DASSERT_LEVEL=PARANOID \
      -DMARCH=x86-64-v3 \
      -DENABLE_FFTW=True ..
make -j$(nproc)

# Run unit tests
ctest -j$(nproc) --output-on-failure

# Run specific test
ctest -R mac_test --verbose

# Run with valgrind
ctest -R mac_test -T memcheck
```

### Code Quality Checks

Run static analysis locally:

```bash
# Format check
git diff -U0 --no-color HEAD^ | clang-format-diff -p1 > format.patch
if [ -s format.patch ]; then
    echo "Code formatting issues found"
    exit 1
fi

# Include guard check
python3 scripts/check_include_guards.py include/srsran

# License header check
.gitlab/ci/release/update_headers.sh
```

**Sources:** [.gitlab-ci.yml:337-365]()

### Triggering Manual CI Jobs

Some CI jobs require manual triggering or are available on-demand:

```bash
# Trigger custom E2E test via GitLab API
curl --request POST \
  --header "PRIVATE-TOKEN: $TOKEN" \
  "${CI_API_V4_URL}/projects/${PROJECT_ID}/pipeline" \
  --form ref=my-branch \
  --form "variables[TESTBED]=zmq" \
  --form "variables[MARKERS]=smoke"
```

**Manual Jobs:**
- `smoke zmq`: Quick E2E validation [.gitlab/ci/e2e.yml:90-117]()
- `clang-tidy incremental`: Incremental static analysis [.gitlab-ci.yml:455-486]()
- `valgrind changed tests`: Memory check on changed tests [.gitlab/ci/build.yml:632-695]()

**Sources:** [.gitlab/ci/e2e.yml:69-84](), [.gitlab-ci.yml:455-486]()

### Debugging Test Failures

The CI system provides multiple mechanisms for debugging:

1. **Artifact Download**: Logs, pcaps, and traces are available in job artifacts
2. **GDB Backtraces**: On timeout, the system collects GDB backtraces [tests/e2e/tests/viavi.py:58]()
3. **Metrics Collection**: Built-in metrics for throughput, latency, error rates [tests/e2e/tests/steps/kpis.py:1-332]()
4. **Log Search**: Automated warning/error detection with configurable allowlists [tests/e2e/tests/viavi/test_declaration.yml:74-76]()

**Example Artifact Structure:**
```
artifacts/
├── gnb_0.log                  # gNB application log
├── gnb_0.pcap                 # Air interface capture
├── gnb_0_metrics.json         # Performance metrics
├── ue_0.log                   # UE simulator log
├── core_dump                  # If crash occurred
└── gdb_backtrace.txt         # Stack trace on hang
```

**Sources:** [tests/e2e/tests/viavi.py:48-58](), [tests/e2e/tests/steps/kpis.py:1-332]()

---

# Page: Build System and Docker

# Build System and Docker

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



## Purpose and Scope

This document describes the CMake build system, multi-platform support, multi-architecture builds, Docker image creation, and dependency management in srsRAN_Project. It covers the builder infrastructure that enables compilation across different operating systems (Ubuntu, Debian, RHEL, ArchLinux), CPU architectures (amd64, arm64), and compiler toolchains (GCC, Clang). For information about CI/CD pipeline orchestration and artifact management in the automated testing flow, see page 6.2.

## CMake Build System

### Build Script Architecture

The core build process is orchestrated by `builder.sh`, a wrapper script that configures CMake with platform-specific settings and manages dependency paths.

**Script Entry Point**: [docker/scripts/builder.sh:1-259]()

**Key Configuration Steps**:

```mermaid
flowchart TD
    ARGS["Parse Arguments\n-c COMPILER (gcc|clang)\n-m MAKE_EXTRA\n-u UHD_VERSION\n-d DPDK_VERSION\n-b BUILD_FOLDER"]
    
    COMPILER["Set Compiler\nCC=$(which gcc|clang)\nCXX=$(which g++|clang++)"]
    
    DEPS["Configure Dependencies\nROHC_DIR=/opt/rohc\nUHD_DIR=/opt/uhd/${UHD_VERSION}\nDPDK_DIR=/opt/dpdk/${DPDK_VERSION}"]
    
    CCACHE["Setup ccache\nCCACHE_DIR=${PWD}/${CACHE_FOLDER}\nCCACHE_BASEDIR=${PWD}\nCCACHE_COMPILERCHECK=content"]
    
    CMAKE["CMake Configuration\ncmake $CCACHE_CMAKE_ARGS"]
    
    BUILD["Build Execution\ncmake --build . -- $MAKE_EXTRA"]
    
    ARGS --> COMPILER
    COMPILER --> DEPS
    DEPS --> CCACHE
    CCACHE --> CMAKE
    CMAKE --> BUILD
```

**Sources**: [docker/scripts/builder.sh:44-53](), [docker/scripts/builder.sh:146-164](), [docker/scripts/builder.sh:169-202](), [docker/scripts/builder.sh:213-258]()

### CMake Variables and Options

The build system exposes extensive configuration through CMake variables, managed by the `.build_and_unit_template` in [.gitlab/ci-shared/build.yml:4-132]().

**Core Build Variables**:

| Variable | Options | Default | Purpose |
|----------|---------|---------|---------|
| `CMAKE_BUILD_TYPE` | Release, RelWithDebInfo, Debug | - | Optimization level |
| `ASSERT_LEVEL` | MINIMAL, NORMAL, PARANOID | - | Runtime assertion density |
| `COMPILER` | gcc, clang | gcc | Compiler toolchain |
| `MARCH` | x86-64, x86-64-v3, x86-64-v4, armv8-a, etc. | - | CPU instruction set |
| `MTUNE` | - | - | CPU tuning target |

**Feature Flags**:

| Variable | Purpose | Default |
|----------|---------|---------|
| `ENABLE_EXPORT` | Export-safe build (no LFS test vectors) | OFF |
| `ENABLE_FFTW` | FFTW library for FFT | ON |
| `ENABLE_MKL` | Intel MKL for FFT | OFF |
| `ENABLE_ARMPL` | ARM Performance Libraries | OFF |
| `ENABLE_UHD` | USRP Hardware Driver | ON |
| `ENABLE_DPDK` | Data Plane Development Kit | OFF |
| `ENABLE_ZEROMQ` | ZeroMQ for RF simulation | ON |

**Sanitizer Options**:

| Variable | Sanitizer Type | Detection |
|----------|---------------|-----------|
| `ENABLE_ASAN` | AddressSanitizer | Memory errors, leaks |
| `ENABLE_TSAN` | ThreadSanitizer | Data races |
| `ENABLE_UBSAN` | UndefinedBehaviorSanitizer | Undefined behavior |
| `ENABLE_RTSAN` | RealtimeSanitizer | RT violations |

**Sources**: [.gitlab/ci-shared/build.yml:7-34](), [.gitlab/ci-shared/build.yml:54-72]()

### Multi-Platform Support

The build system supports five operating system families, each with platform-specific dependency installation:

**Operating System Support**:

| OS Family | Versions | Base Image | Package Manager |
|-----------|----------|------------|-----------------|
| **Ubuntu** | 22.04, 24.04, 25.04, 25.10 | ubuntu:${VERSION} | apt-get |
| **Debian** | 11, 12 | debian:${VERSION} | apt-get |
| **RHEL** | 8 | ubi8 | yum/dnf |
| **Arch Linux** | latest | archlinux:base-* | pacman |
| **Fedora** | 39+ | fedora:${VERSION} | dnf |

**Dependency Installation Script**: [docker/scripts/install_dependencies.sh:1-105]()

The script detects the OS via `/etc/os-release` and installs platform-appropriate packages:

```bash
. /etc/os-release

if [[ "$ID" == "debian" || "$ID" == "ubuntu" ]]; then
    apt-get install -y cmake make gcc g++ pkg-config libfftw3-dev ...
elif [[ "$ID" == "arch" ]]; then
    pacman -Syu --noconfirm cmake make base-devel fftw ...
elif [[ "$ID" == "fedora" ]]; then
    dnf install -y cmake make gcc-c++ fftw-devel ...
```

**Sources**: [docker/scripts/install_dependencies.sh:36-90]()

### Multi-Architecture Support

The build system targets two primary CPU architectures with multiple instruction set variants:

**x86-64 Architecture Variants**:

| MARCH Value | Instruction Sets | Target CPUs | Use Case |
|-------------|------------------|-------------|----------|
| `x86-64` | SSE, SSE2 | Baseline x86-64 | Maximum compatibility |
| `x86-64-v3` | AVX, AVX2, BMI1, BMI2, FMA | Intel Haswell+, AMD Zen+ | Default optimized builds |
| `x86-64-v4` | AVX512F, AVX512BW, AVX512CD, AVX512DQ | Intel Skylake-X+, AMD Zen4+ | High-performance servers |

**ARM Architecture Variants**:

| MARCH Value | Instruction Sets | Target CPUs | Use Case |
|-------------|------------------|-------------|----------|
| `armv8-a` | ARMv8-A baseline | All ARMv8 | Maximum compatibility |
| `armv8.2-a+crypto+fp16+dotprod` | NEON, Crypto, FP16, Dot Product | Cortex-A55+, Neoverse N1+ | Optimized performance |

**Architecture Detection in builder.sh**:

```bash
ARCH=$(uname -m)
if [[ "$ARCH" == "aarch64" ]]; then
    if ARMPL_DIR=$(ls -d /opt/arm/armpl_* 2>/dev/null); then
        export ARMPL_DIR
    fi
fi
```

**Sources**: [docker/scripts/builder.sh:204-209](), [.gitlab/ci/build.yml:311-391]()

## Docker Build Environments

### Builder Image Architecture

The build system uses Docker containers called "builders" that provide consistent, reproducible build environments. Builder images are versioned and stored in the container registry, with the version managed through `DOCKER_BUILDER_VERSION` in [.gitlab/ci/builders/version.yml:10]().

**Supported Configurations**:

| Dimension | Options |
|-----------|---------|
| **Operating Systems** | Ubuntu 22.04, 24.04, 25.04, 25.10; RHEL-8; Arch Linux |
| **Architectures** | AMD64 (AVX2, AVX512), ARM64 (with/without NEON) |
| **Compilers** | GCC, Clang (multiple versions) |
| **Linkers** | mold, lld, gold |

### Builder Construction Flow

```mermaid
flowchart TB
    subgraph "Base_Images"
        UBUNTU["ubuntu:${os_version}"]
        RHEL["rhel-8"]
        ARCH["archlinux-latest"]
    end
    
    subgraph "Dependency_Compilation"
        UHD_BUILDER["ubuntu-uhd-builder\nbuild_uhd.sh"]
        DPDK_BUILDER["ubuntu-dpdk-builder\nbuild_dpdk.sh"]
    end
    
    subgraph "Package_Registry"
        UHD_PKG["packages/generic/uhd/\nubuntu-${os}-${arch}-${ver}"]
        DPDK_PKG["packages/generic/dpdk/\nubuntu-${os}-${arch}-${ver}"]
    end
    
    subgraph "Final_Builder_Images"
        BUILDER_GCC["${CR_REGISTRY_URI}/srsgnb/\nbuilder-ubuntu-${os}:${ver}-gcc"]
        BUILDER_CLANG["${CR_REGISTRY_URI}/srsgnb/\nbuilder-ubuntu-${os}:${ver}-clang"]
    end
    
    subgraph "Builder_Components"
        DEPS["docker/scripts/\ninstall_dependencies.sh"]
        TOOLS["builder_tools/\nram_reporter.py\nchanged_tests.py"]
    end
    
    UBUNTU --> UHD_BUILDER
    UBUNTU --> DPDK_BUILDER
    
    UHD_BUILDER --> UHD_PKG
    DPDK_BUILDER --> DPDK_PKG
    
    UBUNTU --> BUILDER_GCC
    RHEL --> BUILDER_GCC
    ARCH --> BUILDER_GCC
    
    DEPS --> BUILDER_GCC
    TOOLS --> BUILDER_GCC
    UHD_PKG --> BUILDER_GCC
    DPDK_PKG --> BUILDER_GCC
    
    BUILDER_GCC --> BUILDER_CLANG
```

**Sources**: [.gitlab/ci/builders.yml:49-136](), [.gitlab/ci/builders.yml:141-193](), [docker/Dockerfile:1-90]()

### Builder Contents

Each builder image provides:

1. **Build Tools**: CMake, Make, ccache, Ninja, GDB
2. **Compilers**: GCC/Clang with C++17 support
3. **Libraries**: UHD, DPDK, FFTW, ZeroMQ, yaml-cpp, mbedTLS
4. **Analysis Tools**: Valgrind, AddressSanitizer, ThreadSanitizer, CodeChecker, cppcheck, clang-tidy
5. **Python Environment**: pytest, retina client, linters (black, isort, pylint)

**Sources**: [docker/Dockerfile:30-85]()

## Dependency Management

### UHD Builder Process

The UHD (USRP Hardware Driver) builder compiles specific UHD versions with registry caching to avoid recompilation:

```mermaid
flowchart LR
    subgraph "Registry_Check"
        CHECK["download_from_registry()\nCurl from GitLab API"]
        CACHED{"Package\nExists?"}
    end
    
    subgraph "Compilation"
        INSTALL["install_uhd_dependencies.sh build"]
        BUILD["build_uhd.sh ${uhd_version}\n${target_arch}\n${CPU_REQUEST}"]
        PACKAGE["tar -czf uhd.tar.gz\n.gitlab/ci/builders/uhd/${ver}"]
    end
    
    subgraph "Storage"
        PUBLISH["publish_to_registry()\nUpload to packages/generic"]
        ARTIFACT["Artifact:\n.gitlab/ci/builders/uhd/"]
    end
    
    CHECK --> CACHED
    CACHED -->|"200 OK"| USE["Reuse Existing"]
    CACHED -->|"404"| INSTALL
    
    INSTALL --> BUILD
    BUILD --> PACKAGE
    PACKAGE --> PUBLISH
    PACKAGE --> ARTIFACT
```

**UHD Version Matrix**:

| Ubuntu Version | UHD Versions | Default |
|----------------|--------------|---------|
| 22.04 | 4.8.0.0, 4.7.0.0, 4.6.0.0, 4.4.0.0, 4.3.0.0 | 4.1.0.5 |
| 24.04 | 4.8.0.0, 4.7.0.0 | 4.6.0.0 |
| 25.04 | 4.8.0.0 | 4.7.0.0 |
| 25.10 | - | 4.8.0.0 |

**Sources**: [.gitlab/ci/builders.yml:49-120](), [.gitlab/ci/builders.yml:122-136]()

### DPDK Builder Process

The DPDK builder follows the same pattern with architecture-specific optimizations:

**Build Configuration**:

| Variable | Example | Purpose |
|----------|---------|---------|
| `dpdk_version` | "24.11.2_avx2" | Version with arch suffix |
| `target_arch` | "x86-64-v3" | CPU feature level |
| `extra_arch_name` | "_avx2" | Registry key suffix |

The DPDK version is defined in [.gitlab/ci/e2e/.env:12]() as `DPDK_VERSION=24.11.2`.

**Sources**: [.gitlab/ci/builders.yml:141-193]()

## Compiler Configuration

### Supported Compilers

The build system supports GCC and Clang with version-specific features:

**GCC Support**:
- Installed via system packages on Debian/Ubuntu
- RHEL uses `gcc-toolset-12` for modern C++17 support
- Default for most builds due to wider compatibility

**Clang Support**:
- Used for sanitizer builds (ASAN, TSAN, UBSAN, RTSAN)
- Provides better diagnostic messages for static analysis
- Linked with lld or mold for faster linking

**Linker Options**:

| Linker | Speed | Availability | Use Case |
|--------|-------|--------------|----------|
| `mold` | Fastest | Ubuntu 24.04+ | Default for modern systems |
| `lld` | Fast | Clang builds | Fallback when mold unavailable |
| `gold` | Medium | Legacy | Older systems |
| `ld` | Baseline | All | Default fallback |

**Sources**: [.gitlab/ci-shared/build.yml:7-10](), [docker/scripts/builder.sh:146-161](), [.gitlab/ci/builders/debian/Dockerfile:19]()

### Build Type Matrix

Nightly builds test all compiler/build-type/assert-level combinations:

```yaml
.combinations:
  COMPILER: [gcc, clang]
  CMAKE_BUILD_TYPE: [Release, RelWithDebInfo, Debug]
  ASSERT_LEVEL: [MINIMAL, NORMAL, PARANOID]
```

This creates 2 × 3 × 3 = 18 build variants per platform, ensuring code correctness across optimization levels and assertion densities.

**Build Type Characteristics**:

| BUILD_TYPE | Optimization | Debug Info | Use Case |
|------------|--------------|------------|----------|
| Release | -O3 | Minimal | Production, performance testing |
| RelWithDebInfo | -O2 | Full | Profiling, production debugging |
| Debug | -O0 | Full | Development, detailed debugging |

**Sources**: [.gitlab/ci/build.yml:408-411](), [.gitlab/ci/build.yml:1017-1033]()

## Docker Image Creation

### Multi-Stage Dockerfile

The runtime Docker images are built using a multi-stage approach that separates build dependencies from runtime dependencies, minimizing final image size.

**Multi-Stage Build Flow**:

```mermaid
flowchart TB
    subgraph "Stage_1_Build_Dependencies"
        BASE["builder-base\nFROM ubuntu:${OS_VERSION}\nInstall build tools"]
        ROHC["builder-rohc\nCompile ROHC library"]
        BUILDER["builder\nCompile UHD, DPDK, srsRAN"]
    end
    
    subgraph "Stage_2_Runtime"
        RUNTIME["runtime\nFROM ubuntu:${OS_VERSION}\nCopy binaries and libraries"]
    end
    
    subgraph "Stage_3_SPDX"
        SYFT["syft-bin\nSBOM generation tool"]
        SPDX_MERGER["spdx-merger\nMerge container + build SBOMs"]
    end
    
    subgraph "Stage_4_Final"
        FINAL["Final Image\nruntime + merged SPDX"]
    end
    
    BASE --> ROHC
    BASE --> BUILDER
    ROHC --> BUILDER
    
    BUILDER --> RUNTIME
    
    RUNTIME --> SYFT
    BUILDER --> SPDX_MERGER
    SYFT --> SPDX_MERGER
    
    SPDX_MERGER --> FINAL
    RUNTIME --> FINAL
```

**Sources**: [docker/Dockerfile:1-178]()

### Build Stage Details

**Stage 1: builder-base** [docker/Dockerfile:40-53]()
- Base Ubuntu image
- Installs CMake, compilers (gcc, g++, clang), git
- Installs dependency build tools
- Source code added to `/src`

**Stage 2: builder-rohc** [docker/Dockerfile:56-64]()
- Compiles ROHC (Robust Header Compression) library
- Target directory: `/opt/rohc`
- Uses specified `MARCH` for optimization

**Stage 3: builder** [docker/Dockerfile:68-109]()
- Compiles UHD with version `${UHD_VERSION}` → `/opt/uhd/${UHD_VERSION}`
- Compiles DPDK with version `${DPDK_VERSION}` → `/opt/dpdk/${DPDK_VERSION}`
- Compiles srsRAN Project with:
  - `builder.sh -c ${COMPILER} -m "-j${NUM_JOBS} ..."`
  - Builds: `srscu`, `srsdu`, `srsdu_split_8`, `srsdu_split_7_2`, `gnb`, `gnb_split_8`, `gnb_split_7_2`, `ru_emulator`
  - Installs to `/opt/srs`

**Stage 4: runtime** [docker/Dockerfile:114-142]()
- Fresh Ubuntu base
- Copies compiled artifacts:
  - `/opt/rohc` from builder-rohc
  - `/opt/uhd/${UHD_VERSION}` from builder
  - `/opt/dpdk/${DPDK_VERSION}` from builder
  - `/opt/srs` (srsRAN binaries) from builder
- Sets `LD_LIBRARY_PATH` for runtime dependencies
- Installs runtime-only packages (no build tools)

**Stage 5: SPDX Generation** [docker/Dockerfile:147-171]()
- Uses Anchore Syft to generate container SBOM
- Merges build SPDX (`/opt/srs/share/srsran.spdx`) with container SPDX
- Creates unified `merged-SBoM-deep.spdx` for supply chain tracking

**Sources**: [docker/Dockerfile:40-171]()

### Build Arguments

The Dockerfile accepts these build-time arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `OS_VERSION` | 24.04 | Ubuntu version |
| `UHD_VERSION` | 4.7.0.0 | USRP Hardware Driver version |
| `DPDK_VERSION` | 24.11.2 | DPDK version |
| `MARCH` | native | CPU instruction set target |
| `NUM_JOBS` | - | Parallel build jobs (empty = all cores) |
| `COMPILER` | gcc | gcc or clang |
| `EXTRA_CMAKE_ARGS` | - | Additional CMake flags |

**Sources**: [docker/Dockerfile:21-34]()

### Published Docker Images

Docker images are published to both GitLab Container Registry and Docker Hub through CI/CD pipelines.

**GitLab CI Publishing** [.gitlab/ci/release.yml:565-653]():

```yaml
srsran image:
  extends: .docker-builder
  parallel:
    matrix:
      # AMD AVX2
      - SUFFIX: release_avx2
        MARCH: x86-64-v3
        TAG: amd64-avx2
        PLATFORM: amd64
      - SUFFIX: release_with_debug_avx2
        EXTRA_CMAKE_ARGS: -DFORCE_DEBUG_INFO=On
        MARCH: x86-64-v3
      # AMD AVX512
      - SUFFIX: release_avx512
        MARCH: x86-64-v4
        TAG: amd64-avx2-avx512
      # ARM
      - SUFFIX: release_arm
        MARCH: armv8.2-a+crypto+fp16+dotprod
        TAG: arm64
```

**GitHub Actions Publishing** [.github/workflows/docker.yml:1-166]():
- Triggered on push to `main`, `test` branches
- Triggered on release publication
- Tags: `${PREFIX}-${DATE_TAG}`, `${PREFIX}-latest` (main), `${PREFIX}-next` (test)
- Images signed with cosign
- SPDX attestation attached to images

**Image Naming Convention**:
- GitLab: `${GITLAB_REGISTRY_URI}/${SRSRAN_IMAGE_PREFIX}/srsran_${SUFFIX}:${VERSION}`
- Docker Hub: `softwareradiosystems/srsran-project:${TAGNAME}-${DATE_TAG}`

**Sources**: [.gitlab/ci/release.yml:565-653](), [.github/workflows/docker.yml:11-166]()

## Sanitizer Support

The build system provides specialized configurations for detecting runtime errors and undefined behavior.

### Sanitizer Types

| Sanitizer | CMake Flag | Compiler | Detection |
|-----------|------------|----------|-----------|
| AddressSanitizer (ASAN) | `ENABLE_ASAN=True` | Clang | Heap buffer overflow, use-after-free, memory leaks |
| ThreadSanitizer (TSAN) | `ENABLE_TSAN=True` | Clang | Data races, deadlocks, thread safety |
| UndefinedBehaviorSanitizer (UBSAN) | `ENABLE_UBSAN=True` | GCC/Clang | Signed integer overflow, null pointer dereference |
| RealtimeSanitizer (RTSAN) | `ENABLE_RTSAN=True` | Clang (custom) | Blocking system calls in RT threads |

**Sanitizer Build Configurations**:

```yaml
smoke asan:
  variables:
    OS: ubuntu-24.04
    COMPILER: clang
    CMAKE_BUILD_TYPE: Debug
    ASSERT_LEVEL: PARANOID
    ENABLE_ASAN: "True"
    MARCH: x86-64-v3
    INFRASTRUCTURE_TAG: amd64-avx2

smoke tsan:
  variables:
    OS: ubuntu-25.10
    COMPILER: clang
    CMAKE_BUILD_TYPE: Debug
    ENABLE_TSAN: "True"
    TEST_MODE: tsan

smoke rtsan:
  variables:
    OS: ubuntu-24.04-rtsan  # Custom image with RTSAN-enabled Clang
    COMPILER: clang
    ENABLE_RTSAN: "True"
    ENABLE_WERROR: "False"
    TEST_MODE: rtsan
```

**RTSAN Special Builder**: The RTSAN sanitizer requires a custom Clang build from `realtimesanitizer/rtsan-clang` image, configured in [.gitlab/ci/builders/debian-rtsan/Dockerfile:9]().

**Sources**: [.gitlab/ci/build.yml:886-916](), [.gitlab/ci/builders/debian-rtsan/Dockerfile:1-35]()

### Valgrind Memory Checking

Valgrind provides runtime memory profiling:

```yaml
smoke valgrind:
  variables:
    OS: ubuntu-24.04
    CMAKE_BUILD_TYPE: Debug
    TEST_MODE: valgrind
  script:
    - G_DEBUG=gc-friendly G_SLICE=always-malloc
    - CTEST_TIMEOUT=3600
    - ctest -T memcheck -LE NO_MEMCHECK --timeout ${CTEST_TIMEOUT}
```

Tests marked with `NO_MEMCHECK` label are excluded as they have known false positives or take excessive time under Valgrind.

**Sources**: [.gitlab/ci/build.yml:336-352](), [.gitlab/ci-shared/build.yml:94-100]()

## Summary

The build system provides:

1. **Reproducible Environments**: Docker builders with versioned dependencies
2. **Efficient Caching**: Two-tier ccache strategy (nightly warming + MR pull-push)
3. **Comprehensive Testing**: 18 compiler/build-type combinations nightly
4. **Optimized Artifacts**: Minimal storage via cleanup, targeted retention
5. **Dependency Isolation**: Pre-built UHD/DPDK packages cached in registry
6. **Plugin Support**: Dynamic plugin integration with version tracking
7. **Multiple Targets**: Debian packages, TRX drivers, export builds

The system balances fast MR feedback (< 1 hour for smoke builds) with thorough nightly validation across multiple platforms, architectures, and sanitizer configurations.

**Sources**: [.gitlab/ci/build.yml](), [.gitlab/ci/builders.yml](), [.gitlab/ci/trx.yml](), [docker/Dockerfile](), [.gitlab/ci/e2e/.env]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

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



## Purpose and Scope

This document describes the GitLab CI/CD pipeline infrastructure for the srsRAN Project, including build jobs, testing stages, static analysis, and release workflows. The pipeline is defined across multiple YAML configuration files and orchestrates compilation, unit testing, end-to-end testing, and deployment processes. For information about the E2E testing framework itself (Retina), see [E2E Testing Framework](#6.2). For build system artifacts and Docker environments, see [Build System and Artifacts](#6.3).

**Sources:** [.gitlab-ci.yml:1-776]()

---

## Pipeline Architecture

### Stage Organization

The CI/CD pipeline is organized into 12 distinct stages that execute sequentially, with jobs within each stage running in parallel where possible:

| Stage | Purpose | Key Jobs |
|-------|---------|----------|
| `ci` | Initial setup and validation | `get plugin commit`, `trigger builder`, `load retina variables` |
| `static` | Code quality checks | `clang-tidy`, `cppcheck`, `headers`, `include-guards` |
| `build and unit tests` | Compilation and unit test execution | `smoke relwithdeb cached`, `basic relwithdeb`, sanitizer builds |
| `zmq` | ZMQ-based E2E tests | `amari 1UE`, `amari 4UE`, `amari 32UE`, CUDU splits |
| `test mode` | Internal test mode validation | `test mode ue`, `test mode ru` |
| `rf` | RF hardware testing | `android b200`, `android x300`, `amari b200` |
| `manual` | Manually triggered jobs | `custom e2e`, `smoke zmq` (when not approved) |
| `documentation` | Coverage and doc generation | `unit coverage`, `pages` |
| `pre private`-`post release` | Release pipeline stages | Version checks, branch updates, tagging |

**Sources:** [.gitlab-ci.yml:45-61]()

### Pipeline Trigger Conditions

The pipeline uses conditional execution rules based on several predefined variables:

```mermaid
graph TB
    subgraph "Trigger Conditions"
        MR["Merge Request<br/>$ON_MR"]
        NIGHTLY["Nightly Schedule<br/>CI_DESCRIPTION ~ /Nightly/"]
        WEEKLY["Weekly Schedule<br/>CI_DESCRIPTION ~ /Weekly/"]
        TAG["Git Tag<br/>$ON_TAG"]
        WEB["Manual Web Trigger<br/>$ON_WEB"]
        DEFAULT["Default Branch<br/>$ON_DEFAULT_BRANCH"]
    end
    
    subgraph "Job Activation"
        MR --> SMOKE["Smoke Builds<br/>smoke relwithdeb cached"]
        MR --> STATIC["Static Analysis<br/>headers, include-guards"]
        
        NIGHTLY --> FULL_BUILD["Full Build Matrix<br/>ubuntu-24.04 amd64 avx2"]
        NIGHTLY --> SANITIZERS["Sanitizer Builds<br/>smoke asan, smoke tsan"]
        NIGHTLY --> E2E_ZMQ["ZMQ E2E Tests<br/>amari 32UE"]
        
        WEEKLY --> EXTENDED["Extended Tests<br/>viavi 24h"]
        
        TAG --> RELEASE["Release Pipeline<br/>update private branch"]
        
        WEB --> CUSTOM["Custom E2E<br/>custom e2e"]
    end
    
    DEFAULT --> SCHEDULER["Enable Schedules<br/>scheduler"]
```

**Sources:** [.gitlab-ci.yml:63-68](), [.gitlab-ci.yml:746-776]()

---

## Build Jobs

### Build Job Templates

The build system uses a template-based approach defined in `.build_and_unit`:

```mermaid
graph TB
    subgraph "Build Template Hierarchy"
        BASE[".build_and_unit<br/>[build.yml:38-192]"]
        
        BASE --> SMOKE_REL[".smoke release<br/>gcc + coverage"]
        BASE --> SMOKE_RWD[".smoke relwithdeb<br/>clang + cached"]
        BASE --> SMOKE_TSAN[".smoke tsan<br/>Debug + ThreadSanitizer"]
        BASE --> SMOKE_ASAN["smoke asan<br/>Debug + AddressSanitizer"]
        BASE --> SMOKE_DPDK[".smoke dpdk<br/>DPDK enabled"]
        
        SMOKE_RWD --> CACHED["smoke relwithdeb cached<br/>MR + cache pull-push"]
        SMOKE_RWD --> CLEAN["smoke relwithdeb clean<br/>MR + no cache"]
    end
    
    subgraph "Build Steps"
        PLUGIN["Plugin Checkout<br/>Lines 161-189"]
        BUILD["build_srsgnb()<br/>Lines 54-86"]
        TESTS["launch_tests()<br/>Lines 88-159"]
        
        PLUGIN --> BUILD
        BUILD --> TESTS
    end
    
    CACHED --> PLUGIN
    CLEAN --> PLUGIN
```

**Sources:** [.gitlab/ci/build.yml:38-192](), [.gitlab/ci/build.yml:220-253](), [.gitlab/ci/build.yml:376-540]()

### Build Configurations

Jobs are parameterized through environment variables to generate multiple build configurations:

| Variable | Purpose | Example Values |
|----------|---------|----------------|
| `OS` | Operating system version | `ubuntu-24.04`, `ubuntu-22.04`, `archlinux-latest` |
| `COMPILER` | Compiler toolchain | `gcc`, `clang` |
| `CMAKE_BUILD_TYPE` | Build type | `Release`, `RelWithDebInfo`, `Debug` |
| `ASSERT_LEVEL` | Assertion level | `MINIMAL`, `NORMAL`, `PARANOID` |
| `MARCH` | Target architecture | `x86-64-v3`, `x86-64-v4`, `armv8-a` |
| `ENABLE_TSAN`/`ENABLE_ASAN` | Sanitizers | `True`, `False` |
| `LINKER` | Linker to use | `mold`, `lld` |

**Sources:** [.gitlab/ci/build.yml:220-336]()

### Nightly Build Matrix

The nightly pipeline executes an extensive build matrix across OS versions, compilers, and build types:

```mermaid
graph TB
    subgraph "Nightly Build Matrix"
        COMBO["Basic Combinations<br/>Lines 365-368"]
        
        U2504["ubuntu-25.04 amd64 avx2<br/>18 combinations"]
        U2510["ubuntu-25.10 amd64 avx2<br/>18 combinations"]
        U2404["ubuntu-24.04 amd64 avx2<br/>36 combinations (+ MKL)"]
        U2404_512["ubuntu-24.04 amd64 avx512<br/>36 combinations (+ MKL)"]
        U2204["ubuntu-22.04 amd64 avx2<br/>18 combinations"]
        RHEL["rhel-8 amd64 avx2<br/>18 combinations"]
        ARM["ubuntu-24.04 arm neon<br/>18 combinations"]
        
        COMBO --> U2504
        COMBO --> U2510
        COMBO --> U2404
        COMBO --> U2404_512
        COMBO --> U2204
        COMBO --> RHEL
        COMBO --> ARM
    end
    
    subgraph "Parallel Job Matrix"
        MATRIX["parallel.matrix<br/>COMPILER x CMAKE_BUILD_TYPE x ASSERT_LEVEL"]
        GCC["gcc"]
        CLANG["clang"]
        REL["Release"]
        RWD["RelWithDebInfo"]
        DBG["Debug"]
        MIN["MINIMAL"]
        NORM["NORMAL"]
        PAR["PARANOID"]
        
        MATRIX --> GCC
        MATRIX --> CLANG
        MATRIX --> REL
        MATRIX --> RWD
        MATRIX --> DBG
        MATRIX --> MIN
        MATRIX --> NORM
        MATRIX --> PAR
    end
```

**Sources:** [.gitlab/ci/build.yml:363-368](), [.gitlab/ci/build.yml:981-1077]()

### Caching Strategy

The build pipeline uses ccache to accelerate compilation:

```yaml
# Cache definition from build.yml:22-30
cache:
  - key: ${OS}-${COMPILER}-${CMAKE_BUILD_TYPE}-${MARCH}
    paths: [ccache]
    policy: pull-push  # or push for cache updates
```

MR jobs use `pull-push` policy to benefit from existing cache, while nightly jobs use `push` policy to update the cache after clean builds.

**Sources:** [.gitlab/ci/build.yml:22-30](), [.gitlab/ci/build.yml:389-390](), [.gitlab/ci/build.yml:762-777]()

### Build Artifacts

Each build job produces artifacts containing compiled binaries and coverage data:

```mermaid
graph LR
    subgraph "Build Artifacts"
        BUILD["build/"] --> GNB["apps/gnb/gnb"]
        BUILD --> CU["apps/cu/srscu"]
        BUILD --> DU["apps/du/srsdu"]
        BUILD --> LIBS["Shared Libraries"]
        
        COVERAGE["${CI_JOB_ID}_coverage.xml"]
        METRICS["build_time_metrics.txt"]
    end
    
    subgraph "Artifact Processing"
        AFTER["after_script<br/>Lines 195-205"]
        CLEAN["make clean<br/>(keep only binaries)"]
        
        BUILD --> AFTER
        AFTER --> CLEAN
    end
```

Artifacts expire after 10 minutes for standard builds and 3 days for nightly builds to conserve storage.

**Sources:** [.gitlab/ci/build.yml:194-216](), [.gitlab/ci/build.yml:762-766]()

---

## Unit Testing

### Test Execution

Unit tests are executed via CTest within the `launch_tests()` function:

```bash
# From build.yml:88-159
cd ${CI_PROJECT_DIR}/build
CTEST_CMD="ctest -j${KUBERNETES_CPU_REQUEST} \
  --schedule-random \
  --output-on-failure \
  --output-junit xunit.xml"
timeout ${TEST_EXECUTION_TIMEOUT} bash -c "${CTEST_CMD}"
```

The pipeline supports selective test execution using fingerprinting to detect changed tests:

**Sources:** [.gitlab/ci/build.yml:88-159]()

### Changed Test Detection

For Valgrind jobs, the pipeline uses fingerprinting to run only tests affected by code changes:

```mermaid
graph TB
    subgraph "Fingerprint-Based Test Selection"
        FORK["Fork Point Commit<br/>Lines 660-664"]
        BUILD_FORK["Build at Fork Point<br/>OUTPUT_FINGERPRINT=fingerprints.csv"]
        
        HEAD["Current HEAD<br/>Lines 673-679"]
        BUILD_HEAD["Build at HEAD"]
        
        COMPARE["changed_tests.py<br/>Compare MD5 hashes<br/>Lines 90-95"]
        
        SUBSET["CTEST_SUBSET_CMD<br/>-I 0,0,0,${CTEST_SUBSET}"]
        EXECUTE["Run Changed Tests Only<br/>TEST_EXECUTION_TIMEOUT=20m"]
        
        FORK --> BUILD_FORK
        BUILD_FORK --> COMPARE
        HEAD --> BUILD_HEAD
        BUILD_HEAD --> COMPARE
        COMPARE --> SUBSET
        SUBSET --> EXECUTE
    end
```

**Sources:** [.gitlab/ci/build.yml:632-695]()

### Coverage Generation

Code coverage is collected during `smoke release update cache` jobs using gcovr:

```bash
# Coverage generation from build.yml:111-152
gcovr -j${KUBERNETES_CPU_REQUEST} \
  --exclude-unreachable-branches \
  --exclude=${CI_PROJECT_DIR}/tests/* \
  --exclude=${CI_PROJECT_DIR}/external/* \
  --exclude=${CI_PROJECT_DIR}/lib/asn1/* \
  --xml --print-summary \
  -o coverage.xml
```

Coverage reports are aggregated in the `unit coverage` job using ReportGenerator to produce HTML reports with historical trends.

**Sources:** [.gitlab/ci/build.yml:111-152](), [.gitlab-ci.yml:575-663]()

---

## Static Analysis

### Analysis Tools

The pipeline employs multiple static analysis tools:

| Tool | Job Name | Configuration | Runtime |
|------|----------|---------------|---------|
| clang-tidy | `clang-tidy` | [.clang-tidy]() | Nightly, ~2h |
| cppcheck | `cppcheck` | Max recursion: 5 | Nightly, ~2h |
| clangsa | `clangsa` | CTU enabled | Manual (slow) |
| clang-format | `full-code-format` | [.clang-format]() | Nightly |

**Sources:** [.gitlab-ci.yml:444-515]()

### Static Analysis Workflow

```mermaid
graph TB
    subgraph "CodeChecker Base Template"
        BASE[".codechecker<br/>Lines 371-442"]
        
        IMAGE["Image: codechecker:${DOCKER_BUILDER_VERSION}"]
        COMPILE["Generate compile_commands.json<br/>cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON"]
        SKIP["Skip List<br/>/tmp/codechecker_skip<br/>Lines 397-410"]
        MONITOR["monitor_child_process()<br/>Kill stalled analysis<br/>Timeout: 600s"]
        
        BASE --> IMAGE
        IMAGE --> COMPILE
        COMPILE --> SKIP
        SKIP --> MONITOR
    end
    
    subgraph "Analysis Execution"
        TIDY["clang-tidy<br/>--tidy-config .clang-tidy"]
        CPPCHECK["cppcheck<br/>--cppcheck-max-template-recursion 5"]
        CLANGSA["clangsa<br/>--ctu (Cross-Translation Unit)"]
        
        MONITOR --> TIDY
        MONITOR --> CPPCHECK
        MONITOR --> CLANGSA
    end
    
    subgraph "Output"
        HTML["codechecker-${ANALYZER}-html/"]
        JSON["code-quality-report.json<br/>(GitLab Code Quality format)"]
        
        TIDY --> HTML
        TIDY --> JSON
        CPPCHECK --> HTML
        CPPCHECK --> JSON
    end
```

**Sources:** [.gitlab-ci.yml:371-442](), [.gitlab-ci.yml:444-515]()

### Incremental Analysis

For merge requests, `clang-tidy incremental` analyzes only changed code:

```bash
# Lines 469-480
for rev in $CI_MERGE_REQUEST_TARGET_BRANCH_NAME \
           $CI_MERGE_REQUEST_SOURCE_BRANCH_NAME; do
  git checkout $rev
  CodeChecker log -o compile_commands.json \
    --build "builder.sh -j${KUBERNETES_CPU_REQUEST} ..."
done
```

This uses ccache (3GB, slowest compression) to speed up the two-branch build sequence.

**Sources:** [.gitlab-ci.yml:455-486]()

---

## End-to-End Testing

### Test Categories

E2E tests are organized into multiple stages based on testbed requirements:

```mermaid
graph TB
    subgraph "E2E Test Stages"
        ZMQ["ZMQ Stage<br/>Simulated Air Interface"]
        TESTMODE["Test Mode Stage<br/>Internal Traffic Gen"]
        RF["RF Stage<br/>Real Hardware"]
    end
    
    subgraph "ZMQ Tests"
        ZMQ --> SRSUE["srsue<br/>1 UE, srsUE simulator"]
        ZMQ --> AMARI1["amari 1UE<br/>Single UE iperf"]
        ZMQ --> AMARI4["amari 4UE<br/>Multi-UE slicing"]
        ZMQ --> AMARI8["amari 8UE<br/>Attach/Reestablishment"]
        ZMQ --> AMARI32["amari 32UE<br/>High load tests"]
        ZMQ --> AMARI64["amari 64UE 2x2 mimo"]
        ZMQ --> CUDU["cudu amari 32UE<br/>CU-DU split"]
        ZMQ --> MULTI_DU["1cu2du amari 8UE<br/>Inter-DU handover"]
        ZMQ --> MULTI_GNB["2gnb amari<br/>Inter-CU handover"]
        ZMQ --> RIC_TEST["ric<br/>E2 interface validation"]
        ZMQ --> NTN["ntn<br/>NTN scenarios"]
    end
    
    subgraph "Test Mode Tests"
        TESTMODE --> TM_UE["test mode ue<br/>UE side traffic"]
        TESTMODE --> TM_RU["test mode ru<br/>RU side traffic"]
        TESTMODE --> TM_ACC["test mode ru acc100<br/>HW accelerator"]
        TESTMODE --> TM_MANY["test mode ue many ues<br/>Scale testing"]
    end
    
    subgraph "RF Tests"
        RF --> ANDROID_B200["android b200<br/>USRP B200"]
        RF --> ANDROID_X300["android x300<br/>USRP X300"]
        RF --> ANDROID_IMS["android IMS<br/>VoNR testing"]
        RF --> ANDROID_DRX["android drx<br/>Power saving"]
        RF --> VIAVI["viavi 1UE / 32UE<br/>Professional test equipment"]
        RF --> S72["amari s72x<br/>Amarisoft RU"]
    end
```

**Sources:** [.gitlab/ci/e2e.yml:86-721]()

### E2E Job Template

All E2E tests extend the `.e2e-run` template:

```yaml
# From e2e.yml:60-68
.e2e-run:
  extends: .e2e-run-template
  rules:
    - if: $CI_DESCRIPTION =~ /Nightly E2E Tests/
  variables:
    SRSRANDIR: $CI_PROJECT_DIR
  needs:
    - *retina-needs
```

Common variables set for E2E tests:

| Variable | Purpose | Example Values |
|----------|---------|----------------|
| `TESTBED` | Testbed type | `zmq`, `android_b200`, `viavi` |
| `MARKERS` | Pytest markers | `smoke`, `zmq and not smoke` |
| `KEYWORDS` | Pytest keywords | `udp`, `32`, `sequentially` |
| `RETINA_LAUNCHER_ARGS` | Retina options | `-n 2`, `-x` |
| `RETINA_PARAM_ARGS` | GNB parameters | `gnb.all.pcap=True` |
| `E2E_LOG_LEVEL` | Logging verbosity | `info`, `warning` |

**Sources:** [.gitlab/ci/e2e.yml:60-68](), [.gitlab/ci/e2e.yml:119-131]()

### ZMQ Test Parallelization

The ZMQ stage uses pytest parametrization to run multiple test variations in parallel:

```yaml
# From e2e.yml:216-250
amari 8UE:
  variables:
    MARKERS: zmq and not smoke
  parallel:
    matrix:
      - E2E_FILE_OR_DIR: tests/attach_detach.py
      - E2E_FILE_OR_DIR: tests/reestablishment.py
        KEYWORDS: sequentially
      - E2E_FILE_OR_DIR: tests/reestablishment.py
        KEYWORDS: "not sequentially"
      - E2E_FILE_OR_DIR: tests/handover.py
        KEYWORDS: sequentially
```

This creates 4 parallel jobs, each running different test files or keyword selections.

**Sources:** [.gitlab/ci/e2e.yml:216-250](), [.gitlab/ci/e2e.yml:232-250]()

### Viavi Professional Testing

Viavi tests use specialized test equipment with configurable campaigns:

```mermaid
graph TB
    subgraph "Viavi Test Configuration"
        DECL["test_declaration.yml<br/>Test definitions"]
        
        TEST_DEF["Test Definition"]
        CAMPAIGN["campaign_filename<br/>C:\\ci\\CI 4x4 ORAN-FH-complete.xml"]
        TEST_NAME["test_name<br/>'32UE ideal UDP bidirectional'"]
        TIMEOUT["test_timeout: 1500"]
        GNB_CFG["gnb_extra_config<br/>YAML config dict"]
        CRITERIA["Pass/Fail Criteria"]
        
        DECL --> TEST_DEF
        TEST_DEF --> CAMPAIGN
        TEST_DEF --> TEST_NAME
        TEST_DEF --> TIMEOUT
        TEST_DEF --> GNB_CFG
        TEST_DEF --> CRITERIA
    end
    
    subgraph "Pass/Fail Criteria"
        DL_BR["expected_dl_bitrate: 1.2e+9"]
        UL_BR["expected_ul_bitrate: 75.0e+6"]
        HARQ["expected_max_late_harqs: 4"]
        KOS["expected_nof_kos: 5"]
        WARN["warning_as_errors: true"]
        ALLOWLIST["warning_allowlist"]
        
        CRITERIA --> DL_BR
        CRITERIA --> UL_BR
        CRITERIA --> HARQ
        CRITERIA --> KOS
        CRITERIA --> WARN
        CRITERIA --> ALLOWLIST
    end
    
    subgraph "Test Execution"
        VIAVI_CLIENT["Viavi Client<br/>tests/viavi.py"]
        CAMPAIGN_RUN["Run Viavi Campaign"]
        COLLECT["Collect KPIs<br/>ViaviKPIs"]
        VALIDATE["Validate Criteria<br/>_ViaviResult"]
        
        TEST_DEF --> VIAVI_CLIENT
        VIAVI_CLIENT --> CAMPAIGN_RUN
        CAMPAIGN_RUN --> COLLECT
        COLLECT --> VALIDATE
    end
```

**Sources:** [tests/e2e/tests/viavi/test_declaration.yml:1-544](), [tests/e2e/tests/viavi.py:60-290]()

---

## Sanitizer Builds

### Sanitizer Configuration

The pipeline runs multiple sanitizer variants:

| Sanitizer | Job | Build Type | Key Flags |
|-----------|-----|------------|-----------|
| ThreadSanitizer | `smoke tsan cached` | Debug | `ENABLE_TSAN=True` |
| AddressSanitizer | `smoke asan` | Debug | `ENABLE_ASAN=True` |
| RealTimeSanitizer | `smoke rtsan` | Debug | `ENABLE_RTSAN=True` |
| Valgrind | `smoke valgrind update cache` | Debug | `TEST_MODE=valgrind` |

**Sources:** [.gitlab/ci/build.yml:255-267](), [.gitlab/ci/build.yml:862-893](), [.gitlab/ci/build.yml:298-309]()

### Sanitizer Test Execution

Sanitizer builds follow up with E2E test execution:

```yaml
# From e2e.yml:179-201
amari 4UE asan:
  extends: .zmq
  variables:
    MARKERS: smoke
    KEYWORDS: iperf
  needs:
    - job: basic asan
      artifacts: true
```

Smoke tests under sanitizers ensure critical paths are checked for threading issues, memory leaks, and real-time violations.

**Sources:** [.gitlab/ci/e2e.yml:179-201]()

---

## Scheduled Pipelines

### Schedule Types

The project uses multiple scheduled pipelines:

```mermaid
graph TB
    subgraph "Scheduled Pipelines"
        REBASER["Rebaser<br/>*/10 6-20 * * 1-5<br/>Every 10 min, workdays"]
        NIGHTLY_BUILD["Nightly Build Unit Tests Plugin<br/>00 23 * * 1-5<br/>23:00 CET weekdays"]
        NIGHTLY_E2E["Nightly E2E Tests Plugin<br/>00 21 * * 1-5<br/>21:00 CET weekdays"]
        NIGHTLY_E2E_OS["Nightly E2E Tests OpenSource<br/>45 21 * * 1-5"]
        WEEKLY["Weekly<br/>00 4 * * 6<br/>Saturday 04:00"]
        ALT_OS["Alternative OSs<br/>00 1 * * 2,4<br/>Tuesday/Thursday 01:00"]
    end
    
    subgraph "Nightly Build Pipeline"
        NIGHTLY_BUILD --> CACHE["Update Build Cache<br/>smoke * update cache"]
        NIGHTLY_BUILD --> MATRIX["Build Matrix<br/>~162 combinations"]
        NIGHTLY_BUILD --> EXPORT["Export Validation<br/>export on amd64"]
        NIGHTLY_BUILD --> STATIC_N["Static Analysis<br/>clang-tidy, cppcheck"]
        NIGHTLY_BUILD --> COVERAGE["Coverage Report<br/>unit coverage dev"]
        NIGHTLY_BUILD --> PAGES["Publish Pages<br/>Doxygen + Coverage"]
    end
    
    subgraph "Nightly E2E Pipeline"
        NIGHTLY_E2E --> ZMQ_TESTS["ZMQ Tests<br/>1-64 UEs"]
        NIGHTLY_E2E --> TESTMODE_TESTS["Test Mode<br/>UE + RU variants"]
        NIGHTLY_E2E --> RF_TESTS["RF Tests<br/>Android, B200, X300"]
        NIGHTLY_E2E --> VIAVI_TESTS["Viavi Tests<br/>1UE + 32UE variants"]
    end
    
    subgraph "Weekly Pipeline"
        WEEKLY --> LONG_TESTS["Extended Tests<br/>viavi 3h, viavi 24h"]
        WEEKLY --> CLANGSA["clangsa (Manual)"]
    end
```

**Sources:** [.gitlab/ci/schedules.yml:9-95]()

### Schedule Disable Mechanism

Pipelines automatically disable their own schedule after completion to prevent overlapping runs:

```yaml
# From .gitlab-ci.yml:758-776
disable current schedule:
  stage: .post
  extends: .enable-schedule-by-description
  rules:
    - if: $CI_DESCRIPTION =~ /Nightly Build Unit Tests/
      when: always
  variables:
    ENABLE: "false"
    BRANCH: $CI_COMMIT_REF_NAME
    DESCRIPTION: $CI_DESCRIPTION
```

Schedules are re-enabled when commits are pushed to the default branch via the `scheduler` job.

**Sources:** [.gitlab-ci.yml:758-776](), [.gitlab-ci.yml:746-756]()

---

## Release Pipeline

### Release Trigger Types

The release pipeline handles three distinct tag formats:

| Tag Pattern | Example | Target | Process |
|-------------|---------|--------|---------|
| `YYYY.MM.DD` | `2024.01.15` | Public (AGPL) | Update `agpl_main`, push to GitHub |
| `YY.MM` | `24.01` | Public Release | Version validation, testvector tar |
| `KEY_YYYY.MM.DD` | `custom_2024.01.15` | Custom Branch | Update `dev_KEY`, custom repo |

**Sources:** [.gitlab/ci/release.yml:31-34](), [.gitlab/ci/release.yml:38-70]()

### Release Variable Loading

The pipeline dynamically determines target branches and repositories:

```bash
# From release.yml:47-58
if [[ $CI_COMMIT_TAG =~ ^([a-zA-Z0-9_]+)_([0-9]{4})\.([0-9]{2})\.([0-9]{2})$ ]]; then
  KEY="${BASH_REMATCH[1]}"
  echo "PRIVATE_BRANCH=dev_$KEY" >> repo.env
  echo "PUBLIC_REPO=softwareradiosystems/srsRAN_$KEY" >> repo.env
  echo "HEADERS=" >> repo.env  # No header changes
  echo "PUBLIC_PUSH_TOKEN=${!TOKEN_VAR_NAME}" >> repo.env
else
  echo "PRIVATE_BRANCH=agpl_main" >> repo.env
  echo "PUBLIC_REPO=srsran/srsRAN_Project" >> repo.env
  echo "HEADERS=true" >> repo.env  # Update to AGPL
  echo "PUBLIC_PUSH_TOKEN=$PUBLIC_TOKEN" >> repo.env
fi
```

**Sources:** [.gitlab/ci/release.yml:47-69]()

### Release Stages

```mermaid
graph TB
    subgraph "Pre-Private Stage"
        VERSION_CHECK["check version updated<br/>Validate CHANGELOG + version.cmake"]
        TESTVEC["generate testvector tar<br/>Collect *.tar.gz files"]
    end
    
    subgraph "Private Stage"
        UPDATE_PLUGIN["update plugin<br/>Trigger plugin pipelines"]
        UPDATE_PRIVATE["update private branch<br/>Merge to agpl_main/dev_KEY"]
    end
    
    subgraph "Post Private Stage"
        WAIT_PLUGIN["Wait for plugin updates"]
    end
    
    subgraph "Public Stage"
        CREATE_PUBLIC["create public repo branch<br/>Lines 328-344"]
        PUSH_PUBLIC["push to public repo<br/>Push to GitHub"]
        DOCKER_PUBLIC["build docker image public"]
    end
    
    subgraph "Post Public Stage"
        UPDATE_DOCKER["update docker registry<br/>Push to ghcr.io"]
    end
    
    subgraph "Release Stage"
        SYNC["sync repos<br/>Update dev from releases"]
    end
    
    VERSION_CHECK --> UPDATE_PRIVATE
    TESTVEC --> UPDATE_PRIVATE
    UPDATE_PRIVATE --> UPDATE_PLUGIN
    UPDATE_PLUGIN --> WAIT_PLUGIN
    WAIT_PLUGIN --> CREATE_PUBLIC
    CREATE_PUBLIC --> PUSH_PUBLIC
    PUSH_PUBLIC --> DOCKER_PUBLIC
    DOCKER_PUBLIC --> UPDATE_DOCKER
    UPDATE_DOCKER --> SYNC
```

**Sources:** [.gitlab/ci/release.yml:20-27](), [.gitlab/ci/release.yml:134-169](), [.gitlab/ci/release.yml:189-237]()

### Header License Updates

For public AGPL releases, the pipeline updates file headers:

```bash
# From release/update_headers.sh (referenced in release.yml:224)
if [ "$HEADERS" = "true" ]; then
  .gitlab/ci/release/update_headers.sh
fi
```

The script adds AGPL license headers to all source files before pushing to the public repository.

**Sources:** [.gitlab/ci/release.yml:222-225](), [.gitlab-ci.yml:337-352]()

---

## Plugin Management

### Plugin Version Control

Plugin commits are tracked in a dedicated file:

```
# .gitlab/ci/plugin_version.txt
42a0825fe2028c8cc67ed554125d1e50f71d6625
```

**Sources:** [.gitlab/ci/plugin_version.txt:1-2]()

### Plugin Checkout in Builds

The `build_and_unit` template checks out plugins before compilation:

```bash
# From build.yml:161-189
if [[ $CI_DISABLE_PLUGINS != "True" ]]; then
  for index in $PLUGIN_INDEX_ARRAY; do
    PLUGIN_PATH="${PLUGIN_PATH_ARRAY[$index]}"
    PLUGIN_REPO="${PLUGIN_REPO_ARRAY[$index]}"
    PLUGIN_REF="${PLUGIN_REF_ARRAY[$index]}"
    
    git submodule add \
      https://gitlab-ci-token:${CI_JOB_TOKEN}@${CI_SERVER_SHELL_SSH_HOST}/${PLUGIN_REPO}.git \
      plugins/${PLUGIN_PATH}
    cd plugins/${PLUGIN_PATH}
    git checkout ${PLUGIN_REF}
    cd ${CI_PROJECT_DIR}
  done
fi
```

**Sources:** [.gitlab/ci/build.yml:161-189]()

### Blocked MR Validation

For MRs with blocked plugin MRs, the pipeline validates plugin status:

```bash
# From .gitlab-ci.yml:99-124
get plugin commit:
  script:
    - |
      CI_PLUGIN_COMMIT_SHA=$(echo $MR_JSON | jq -r '.sha')
      if [[ -z $CI_PLUGIN_COMMIT_SHA ]]; then
        CI_PLUGIN_COMMIT_SHA=$REPO_PLUGIN_COMMIT_SHA
      fi
```

The `validate blocked MRs` job ensures the plugin MR pipeline is successful and ready for merge.

**Sources:** [.gitlab-ci.yml:99-169]()

---

## TRX Driver Compilation

### Amarisoft TRX Driver

The TRX driver enables interoperability with Amarisoft UE simulators:

```mermaid
graph TB
    subgraph "TRX Driver Build Process"
        DOWNLOAD["download_amarisoft()<br/>Fetch from package registry"]
        UNPACK["unpack_amarisoft()<br/>Extract trx_uhd*.tar.gz"]
        BUILD["build_srsran_trx()<br/>cmake -DENABLE_TRX_DRIVER=True"]
        TEST["test_srsran_trx()<br/>ctest -R trx_srsran_test"]
        
        DOWNLOAD --> UNPACK
        UNPACK --> BUILD
        BUILD --> TEST
    end
    
    subgraph "Configuration"
        CMAKE_FLAGS["CMake Flags"]
        TRX_DIR["-DTRX_DRIVER_DIR=amarisoft/trx_uhd-linux"]
        EXPORT["-DENABLE_EXPORT=True"]
        UHD_OFF["-DENABLE_UHD=False"]
        ZMQ_ON["-DENABLE_ZEROMQ=True"]
        
        CMAKE_FLAGS --> TRX_DIR
        CMAKE_FLAGS --> EXPORT
        CMAKE_FLAGS --> UHD_OFF
        CMAKE_FLAGS --> ZMQ_ON
    end
    
    subgraph "Artifacts"
        SO["build_trx_srsran/libtrx_srsran.so"]
        EXPIRE["Expires: 3 days"]
        
        TEST --> SO
        SO --> EXPIRE
    end
```

**Sources:** [.gitlab/ci/trx.yml:18-89]()

### TRX Usage in E2E Tests

E2E jobs depend on the TRX driver artifact:

```yaml
# From e2e.yml:15-21
.txrx-lib: &txrx-lib
  - job: build trx driver
    optional: true
    artifacts: true
  - job: build amariue zmq driver
    optional: true
    artifacts: true
```

The ZMQ testbed uses this to interface with Amarisoft's UE simulator.

**Sources:** [.gitlab/ci/e2e.yml:15-21](), [.gitlab/ci/e2e.yml:110-117]()

---

## Builder Images

### Builder Image Versioning

Builder Docker images are versioned through a dedicated mechanism:

```yaml
# From builders/version.yml
builder version:
  stage: ci
  script:
    - |
      echo "DOCKER_BUILDER_VERSION=$(<.gitlab/ci/builders/version.txt)" \
        >> version.env
```

**Sources:** [.gitlab/ci/builders/version.yml:1-30]()

### Dependency Builders

The pipeline can compile dependencies (UHD, DPDK) on-demand:

```mermaid
graph TB
    subgraph "UHD Builder"
        UHD_DOWNLOAD["download_from_registry()<br/>Check package registry"]
        UHD_BUILD["build_uhd()<br/>compile + install to /opt/uhd"]
        UHD_PUBLISH["publish_to_registry()<br/>Upload tar.gz"]
        
        UHD_DOWNLOAD -->|Not Found| UHD_BUILD
        UHD_BUILD --> UHD_PUBLISH
        UHD_DOWNLOAD -->|Found| UHD_REUSE["Reuse Existing"]
    end
    
    subgraph "UHD Versions"
        UHD_MATRIX["Parallel Matrix"]
        U2204["ubuntu-22.04: 4.8.0.0, 4.7.0.0, 4.6.0.0, 4.4.0.0, 4.3.0.0"]
        U2404["ubuntu-24.04: 4.8.0.0, 4.7.0.0"]
        U2504["ubuntu-25.04: 4.8.0.0"]
        
        UHD_MATRIX --> U2204
        UHD_MATRIX --> U2404
        UHD_MATRIX --> U2504
    end
    
    subgraph "DPDK Builder"
        DPDK_DOWNLOAD["download_from_registry()<br/>Check package registry"]
        DPDK_BUILD["build_dpdk()<br/>compile + install to /opt/dpdk"]
        DPDK_PUBLISH["publish_to_registry()<br/>Upload tar.gz"]
        
        DPDK_DOWNLOAD -->|Not Found| DPDK_BUILD
        DPDK_BUILD --> DPDK_PUBLISH
    end
```

**Sources:** [.gitlab/ci/builders.yml:48-136](), [.gitlab/ci/builders.yml:140-242]()

---

## Metrics and Monitoring

### Build Time Metrics

Build jobs collect timing and resource usage metrics:

```bash
# From build.yml:54-85
start_time=$(date +%s)
/usr/local/builder_tools/bin/python3 /usr/local/bin/ram_reporter.py \
  ${CI_PROJECT_DIR}/ram_usage.txt &
ram_reporter_pid=$!

build_srsran

end_time=$(date +%s)
execution_time=$((end_time - start_time))
ram_usage=$(cat ${CI_PROJECT_DIR}/ram_usage.txt)

echo "build_time${metric_prefix},pipeline=${CI_PIPELINE_ID},os=${OS} \
  value=${execution_time}" >> build_time_metrics.txt
echo "ram_usage${metric_prefix},pipeline=${CI_PIPELINE_ID},os=${OS} \
  value=${ram_usage}" >> build_time_metrics.txt
```

Metrics are published to InfluxDB by the `unit coverage` job.

**Sources:** [.gitlab/ci/build.yml:54-85](), [.gitlab-ci.yml:630-635]()

### Test KPI Collection

E2E tests collect Key Performance Indicators through the Retina framework:

```python
# From tests/e2e/tests/steps/kpis.py (referenced by tests)
def get_kpis(
    ue_attached_dict: Dict[UEStub, UEAttachedInfo],
    metrics_server: MetricServerInfo,
    warning_as_errors: bool = True,
) -> KPIs:
    """
    Collect KPIs from metrics server
    """
```

KPIs include throughput, latency, packet loss, and protocol-specific metrics like late HARQ events.

**Sources:** [tests/e2e/tests/steps/stub.py:76-77](), [tests/e2e/tests/viavi.py:235-290]()

---

## Documentation Generation

### Doxygen and Pages

The `pages` job generates comprehensive documentation:

```yaml
# From .gitlab-ci.yml:664-712
pages:
  stage: documentation
  script:
    - mkdir public
    - mv coverage_html public/
    - mv codechecker*html public/
    - cmake ..
    - make -j $(nproc) doxygen
    - rsync -a build/docs/html/ public/doxygen/
```

Published artifacts include:
- **Coverage reports** from `unit coverage dev`
- **Static analysis reports** from `cppcheck` and `clang-tidy`
- **Doxygen API documentation**

The pipeline limits total artifact size to 900MB by removing large non-HTML files.

**Sources:** [.gitlab-ci.yml:664-712]()

---

## Artifact Management

### Artifact Lifetimes

Different job types have varying artifact expiration policies:

| Job Type | Expiration | Rationale |
|----------|------------|-----------|
| Build jobs | 10 minutes | Passed to downstream jobs immediately |
| Nightly builds | 3 days | Available for manual investigation |
| Coverage reports | 10 minutes | Aggregated by documentation job |
| Static analysis | 7 days | Long-term review of issues |
| TRX driver | 3 days | Reused across E2E test runs |
| Valgrind failures | 1 day | Temporary debugging |
| Pages | 10 minutes | Uploaded to GitLab Pages |

**Sources:** [.gitlab/ci/build.yml:216](), [.gitlab/ci/build.yml:766](), [.gitlab/ci/build.yml:499](), [.gitlab/ci/trx.yml:89]()

### Package Registry

Build dependencies are cached in GitLab's generic package registry:

```bash
# UHD package URL from builders.yml:73
PACKAGE_URL="${CI_API_V4_URL}/projects/${CI_PROJECT_ID}/packages/generic/uhd/ubuntu-${os_version}-${arch_name}-${uhd_version}/uhd.tar.gz"

# Coverage history from .gitlab-ci.yml:590
PACKAGE_URL="${CI_API_V4_URL}/projects/${CI_PROJECT_ID}/packages/generic/coverage/${CI_COMMIT_BRANCH}/coverage_history.tar.gz"
```

This enables fast builds by reusing pre-compiled dependencies.

**Sources:** [.gitlab/ci/builders.yml:73-96](), [.gitlab-ci.yml:590-608]()

---

## Job Triggering and Dependencies

### Multi-Project Pipelines

The CI system triggers pipelines in other projects:

```yaml
# MATLAB nightly from .gitlab-ci.yml:248-261
matlab nightly:
  trigger:
    project: softwareradiosystems/srsgnb_matlab
    branch: master
  variables:
    ON_SCHEDULE: "true"
    CI_DESCRIPTION: Nightly
    SRSRAN_COMMIT: $CI_COMMIT_SHA
    NOTIFY_SLACK: "true"
```

Additional triggered pipelines:
- **Docker builds**: [.gitlab/ci/docker.yml]()
- **Builder images**: [.gitlab/ci/builders.yml]()
- **Plugin updates**: Dynamic generation in release pipeline
- **Runner management**: Lab infrastructure updates

**Sources:** [.gitlab-ci.yml:185-208](), [.gitlab-ci.yml:248-276]()

### Retina Test Loading

E2E tests load Retina configuration through a dedicated job:

```yaml
# From e2e.yml:23-35
load retina variables:
  extends: .load retina variables
  rules:
    - if: $TESTBED == "none"
      when: never
    - if: $ON_MR
    - if: $CI_DESCRIPTION =~ /Nightly E2E Tests/
  variables:
    SRSRANDIR: $CI_PROJECT_DIR
```

This loads environment variables from [.gitlab/ci/e2e/.env]() including Retina version, container registry URLs, and component versions.

**Sources:** [.gitlab/ci/e2e.yml:23-35](), [.gitlab/ci/e2e/.env:1-16]()

---

## Summary

The srsRAN CI/CD pipeline provides comprehensive automation for:

1. **Multi-platform builds** across 6+ OS versions and architectures
2. **Extensive testing** with unit tests, E2E tests (ZMQ/RF/Viavi), and sanitizers
3. **Code quality** enforcement via static analysis and coverage tracking
4. **Scheduled execution** with nightly and weekly test suites
5. **Release automation** supporting both public AGPL and custom deployments
6. **Artifact management** with intelligent caching and dependency reuse

The pipeline architecture balances speed (fast MR feedback via caching) with thoroughness (comprehensive nightly testing), while maintaining flexibility for both development workflows and production releases.

**Sources:** [.gitlab-ci.yml:1-776](), [.gitlab/ci/build.yml:1-1361](), [.gitlab/ci/e2e.yml:1-774](), [.gitlab/ci/release.yml:1-658]()

---

# Page: E2E Testing Framework

# E2E Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab/ci/e2e.yml](.gitlab/ci/e2e.yml)
- [.gitlab/ci/e2e/.env](.gitlab/ci/e2e/.env)
- [tests/e2e/pyproject.toml](tests/e2e/pyproject.toml)
- [tests/e2e/tests/attach_detach.py](tests/e2e/tests/attach_detach.py)
- [tests/e2e/tests/handover.py](tests/e2e/tests/handover.py)
- [tests/e2e/tests/inter_du_handover.py](tests/e2e/tests/inter_du_handover.py)
- [tests/e2e/tests/iperf.py](tests/e2e/tests/iperf.py)
- [tests/e2e/tests/iperf_alt.py](tests/e2e/tests/iperf_alt.py)
- [tests/e2e/tests/paging.py](tests/e2e/tests/paging.py)
- [tests/e2e/tests/ping.py](tests/e2e/tests/ping.py)
- [tests/e2e/tests/pucch.py](tests/e2e/tests/pucch.py)
- [tests/e2e/tests/reestablishment.py](tests/e2e/tests/reestablishment.py)
- [tests/e2e/tests/slicing.py](tests/e2e/tests/slicing.py)
- [tests/e2e/tests/steps/configuration.py](tests/e2e/tests/steps/configuration.py)
- [tests/e2e/tests/steps/kpis.py](tests/e2e/tests/steps/kpis.py)
- [tests/e2e/tests/steps/stub.py](tests/e2e/tests/steps/stub.py)
- [tests/e2e/tests/test_mode.py](tests/e2e/tests/test_mode.py)
- [tests/e2e/tests/validate_configuration.py](tests/e2e/tests/validate_configuration.py)
- [tests/e2e/tests/viavi.py](tests/e2e/tests/viavi.py)
- [tests/e2e/tests/viavi/test_declaration.yml](tests/e2e/tests/viavi/test_declaration.yml)
- [tests/e2e/tests/viavi/test_declaration_debug.yml](tests/e2e/tests/viavi/test_declaration_debug.yml)
- [tests/e2e/tests/viavi/test_declaration_schema.json](tests/e2e/tests/viavi/test_declaration_schema.json)
- [tests/e2e/tests/viavi/validate_test_declaration.py](tests/e2e/tests/viavi/validate_test_declaration.py)

</details>



The E2E Testing Framework provides comprehensive end-to-end validation of the srsRAN gNB implementation through automated testing against multiple types of UE implementations and test equipment. This includes RF-simulated tests using ZMQ, conformance testing using Viavi TM500 equipment, real RF hardware testing, and commercial Android device validation.

For information about the CI/CD pipeline structure, see [CI/CD Pipeline](#6.2). For build system details, see [Build System and Docker](#6.1).

## Architecture Overview

The E2E testing framework orchestrates testing through the **Retina** framework, which manages the lifecycle of test components including gNB, UE simulators, 5G core network, and test equipment. Tests are written in Python using pytest and execute in GitLab CI/CD pipelines.

### E2E Test System Architecture

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        PYTEST["pytest Framework<br/>tests/e2e/tests/"]
        RETINA["Retina Test Manager<br/>RetinaTestManager"]
        CONFIG["Test Configuration<br/>configure_test_parameters()"]
    end
    
    subgraph "Test Infrastructure"
        FIVEGC["5G Core<br/>FiveGCStub<br/>Open5GS"]
        GNB["gNB Under Test<br/>GNBStub"]
        UE_POOL["UE Pool"]
        EQUIP["Test Equipment"]
    end
    
    subgraph "UE Types"
        AMARISOFT["Amarisoft UE<br/>ZMQ/RF"]
        SRSUE["srsUE<br/>ZMQ"]
        ANDROID["Android Devices<br/>Real RF"]
    end
    
    subgraph "Test Equipment Types"
        VIAVI["Viavi TM500<br/>Conformance Tester"]
        RF_HW["RF Hardware<br/>B200, N300, S72"]
        CHANNEL_EM["Channel Emulator<br/>NTN Support"]
    end
    
    PYTEST --> RETINA
    RETINA --> CONFIG
    
    RETINA --> FIVEGC
    RETINA --> GNB
    RETINA --> UE_POOL
    RETINA --> EQUIP
    
    UE_POOL --> AMARISOFT
    UE_POOL --> SRSUE
    UE_POOL --> ANDROID
    
    EQUIP --> VIAVI
    EQUIP --> RF_HW
    EQUIP --> CHANNEL_EM
    
    GNB -.N2.-> FIVEGC
    GNB -.RF/ZMQ.-> UE_POOL
    GNB -.RF.-> EQUIP
```

**Sources:** [tests/e2e/tests/steps/stub.py:1-86](), [tests/e2e/tests/steps/configuration.py:1-40]()

### Test Category Matrix

The framework implements multiple test categories across different deployment scenarios:

| Test Category | ZMQ | Viavi | RF Hardware | Android | Purpose |
|--------------|-----|-------|-------------|---------|---------|
| **Smoke** | ✓ | - | - | - | Quick validation |
| **Iperf** | ✓ | - | ✓ | ✓ | Throughput testing |
| **Ping** | ✓ | - | ✓ | ✓ | Connectivity validation |
| **Handover** | ✓ | - | ✓ | - | Mobility testing |
| **Reestablishment** | ✓ | - | - | - | Recovery testing |
| **Attach/Detach** | ✓ | - | - | - | UE lifecycle testing |
| **PUCCH** | ✓ | - | - | - | Uplink control channel |
| **Viavi Conformance** | - | ✓ | - | - | 3GPP compliance |
| **Test Mode** | ✓ | ✓ | - | - | Diagnostics |

**Sources:** [.gitlab/ci/e2e.yml:1-745](), [tests/e2e/pyproject.toml:21-65]()

## Test Types and Infrastructure

### ZMQ RF Simulation Tests

ZMQ tests use software-based RF simulation with the Amarisoft UE simulator. The `zmq` marker identifies these tests in pytest configuration.

```mermaid
graph LR
    subgraph "ZMQ Test Flow"
        TEST["test_zmq()<br/>tests/iperf.py"]
        START["start_and_attach()"]
        IPERF["iperf_parallel()"]
        STOP["stop()"]
    end
    
    subgraph "Components"
        GNB_ZMQ["gNB<br/>ZMQ TX/RX"]
        AMARI["Amarisoft UE<br/>ZMQ TX/RX"]
        CORE["Open5GS Core"]
    end
    
    TEST --> START
    START --> IPERF
    IPERF --> STOP
    
    START --> GNB_ZMQ
    START --> AMARI
    START --> CORE
    
    GNB_ZMQ <-.ZMQ Sockets.-> AMARI
```

Key ZMQ test jobs from CI pipeline:

- **smoke zmq** - Fast validation with 4 UEs ([.gitlab/ci/e2e.yml:90-117]())
- **amari 1UE** - Single UE scenarios ([.gitlab/ci/e2e.yml:139-145]())
- **amari 8UE** - Multi-UE tests with handover ([.gitlab/ci/e2e.yml:216-230]())
- **amari 32UE** - High-capacity testing ([.gitlab/ci/e2e.yml:232-263]())
- **cudu amari** - Split architecture tests ([.gitlab/ci/e2e.yml:288-318]())

**Sources:** [.gitlab/ci/e2e.yml:88-359](), [tests/e2e/tests/iperf.py:741-778]()

### Viavi Conformance Testing

Viavi tests execute against the Viavi TM500 commercial 5G test equipment for 3GPP conformance validation. Test declarations are defined in YAML configuration files.

```mermaid
graph TB
    subgraph "Viavi Test Execution"
        YAML["test_declaration.yml<br/>Test Definitions"]
        PYTEST["test_viavi()<br/>tests/viavi.py"]
        VIAVI_CLIENT["Viavi API Client<br/>schedule_campaign()"]
        CAMPAIGN["Viavi TM500<br/>Campaign Execution"]
    end
    
    subgraph "Test Configuration"
        TEST_PARAMS["Test Parameters<br/>- campaign_filename<br/>- test_name<br/>- timeout"]
        GNB_CONFIG["gNB Extra Config<br/>- metrics<br/>- expert_execution<br/>- cell_cfg"]
        CRITERIA["Pass/Fail Criteria<br/>- expected_dl_bitrate<br/>- expected_ul_bitrate<br/>- expected_max_late_harqs"]
    end
    
    subgraph "Components"
        GNB_VIAVI["gNB Under Test"]
        TM500["Viavi TM500<br/>UE Simulator"]
        REPORT["Test Report<br/>KPIs & Results"]
    end
    
    YAML --> TEST_PARAMS
    YAML --> GNB_CONFIG
    YAML --> CRITERIA
    
    TEST_PARAMS --> PYTEST
    GNB_CONFIG --> PYTEST
    CRITERIA --> PYTEST
    
    PYTEST --> VIAVI_CLIENT
    VIAVI_CLIENT --> CAMPAIGN
    
    CAMPAIGN --> GNB_VIAVI
    CAMPAIGN --> TM500
    CAMPAIGN --> REPORT
```

Viavi test declaration structure:

```yaml
tests:
  - id: "32UE ideal UDP bidirectional"
    campaign_filename: "C:\\ci\\CI 4x4 ORAN-FH-complete.xml"
    test_name: "32UE ideal UDP bidirectional"
    test_timeout: 1500
    gnb_extra_config:
      ru_ofh:
        t1a_max_up: 400
      metrics:
        enable_log: true
    expected_dl_bitrate: 1.2e+9
    expected_ul_bitrate: 75.0e+6
    expected_max_late_harqs: 4
    expected_nof_kos: 0
    warning_as_errors: true
```

**Sources:** [tests/e2e/tests/viavi/test_declaration.yml:1-548](), [tests/e2e/tests/viavi.py:96-138]()

### Real RF Hardware Testing

RF hardware tests validate against real radio hardware and commercial UEs.

**RF Hardware Types:**
- **B200** - USRP B200/B210 SDR ([.gitlab/ci/e2e.yml:466-498]())
- **N300** - USRP N300 high-performance SDR
- **S72** - Amarisoft S72 split 7.2x O-RU ([.gitlab/ci/e2e.yml:690-744]())

**Android Device Tests:**
- **android b200** - Android UE with B200 RF ([.gitlab/ci/e2e.yml:504-516]())
- **android x300** - High-throughput Android testing ([.gitlab/ci/e2e.yml:533-544]())
- **android IMS** - IMS/VoNR testing ([.gitlab/ci/e2e.yml:518-531]())

**Sources:** [.gitlab/ci/e2e.yml:464-557](), [tests/e2e/tests/ping.py:82-112]()

## Retina Framework Integration

The Retina framework provides test orchestration through gRPC-based control of distributed test components.

### Core Retina Components

```mermaid
graph TB
    subgraph "Test Script Layer"
        TEST_FUNC["Test Function<br/>test_zmq()"]
        TEST_PARAMS["Test Parameters<br/>band, scs, bandwidth"]
    end
    
    subgraph "Retina Manager"
        RETINA_MGR["RetinaTestManager<br/>Configuration Management"]
        RETINA_DATA["RetinaTestData<br/>Test Artifacts"]
        ARTIFACTS["configure_artifacts()"]
    end
    
    subgraph "Stub Management"
        GNB_STUB["GNBStub<br/>gNB Control"]
        UE_STUB["UEStub<br/>UE Control"]
        CORE_STUB["FiveGCStub<br/>Core Control"]
        VIAVI_STUB["Viavi<br/>Equipment Control"]
    end
    
    subgraph "Test Operations"
        START_NET["start_network()"]
        START_ATTACH["ue_start_and_attach()"]
        TRAFFIC["iperf_parallel()<br/>ping()"]
        STOP_TEST["stop()"]
    end
    
    TEST_FUNC --> RETINA_MGR
    TEST_PARAMS --> RETINA_MGR
    
    RETINA_MGR --> RETINA_DATA
    RETINA_MGR --> ARTIFACTS
    
    RETINA_MGR --> GNB_STUB
    RETINA_MGR --> UE_STUB
    RETINA_MGR --> CORE_STUB
    RETINA_MGR --> VIAVI_STUB
    
    TEST_FUNC --> START_NET
    START_NET --> START_ATTACH
    START_ATTACH --> TRAFFIC
    TRAFFIC --> STOP_TEST
```

**Sources:** [tests/e2e/tests/steps/stub.py:133-174](), [tests/e2e/tests/iperf.py:918-1001]()

### Test Component Lifecycle

The framework manages component startup and teardown through structured phases:

```mermaid
sequenceDiagram
    participant Test as Test Function
    participant Retina as RetinaTestManager
    participant Core as FiveGCStub
    participant gNB as GNBStub
    participant UE as UEStub
    
    Test->>Retina: configure_test_parameters()
    Test->>Retina: configure_artifacts()
    
    Test->>Core: Start(FiveGCStartInfo)
    Core-->>Test: Running
    
    Test->>gNB: Start(GNBStartInfo)
    gNB-->>Test: Running
    
    Test->>UE: Start(UEStartInfo)
    UE-->>Test: Running
    
    Test->>UE: WaitUntilAttached(timeout)
    UE-->>Test: UEAttachedInfo
    
    Test->>UE: Ping() / IPerf()
    UE-->>Test: Results
    
    Test->>UE: Stop()
    Test->>gNB: Stop()
    Test->>Core: Stop()
    
    Test->>Retina: Download Artifacts
```

**Component Start Functions:**
- `start_network()` - Starts 5GC, gNB, and optionally RIC ([tests/e2e/tests/steps/stub.py:188-323]())
- `ue_start_and_attach()` - Starts UE array and waits for attachment ([tests/e2e/tests/steps/stub.py:325-373]())
- `stop()` - Graceful shutdown with log collection ([tests/e2e/tests/steps/stub.py:783-965]())

**Sources:** [tests/e2e/tests/steps/stub.py:133-323]()

## Test Configuration System

The test configuration system translates high-level test parameters into gNB and UE configurations.

### Configuration Flow

```mermaid
graph LR
    subgraph "Test Parameters"
        BAND["Band"]
        SCS["Subcarrier Spacing"]
        BW["Bandwidth"]
        ANTENNAS["Antenna Config"]
    end
    
    subgraph "configure_test_parameters()"
        TRANSLATE["Parameter Translation"]
        ARFCN["ARFCN Calculation<br/>_get_dl_arfcn()"]
        SAMPLE_RATE["Sample Rate<br/>get_minimum_sample_rate()"]
    end
    
    subgraph "Configuration Objects"
        GNB_CONFIG["gnb.parameters<br/>- dl_arfcn<br/>- common_scs<br/>- bandwidth<br/>- nof_antennas_dl"]
        UE_CONFIG["ue.parameters<br/>- cells[]<br/>- global_timing_advance<br/>- nof_antennas_dl"]
        DU_CONFIG["du.parameters"]
    end
    
    subgraph "Retina Manager"
        PARSE["parse_configuration()"]
        PUSH["push_all_config()"]
    end
    
    BAND --> TRANSLATE
    SCS --> TRANSLATE
    BW --> TRANSLATE
    ANTENNAS --> TRANSLATE
    
    TRANSLATE --> ARFCN
    TRANSLATE --> SAMPLE_RATE
    
    ARFCN --> GNB_CONFIG
    SAMPLE_RATE --> UE_CONFIG
    ARFCN --> DU_CONFIG
    
    GNB_CONFIG --> PARSE
    UE_CONFIG --> PARSE
    DU_CONFIG --> PARSE
    
    PARSE --> PUSH
```

Key configuration functions:

- `configure_test_parameters()` - Main configuration entry point ([tests/e2e/tests/steps/configuration.py:116-154]())
- `_get_dl_arfcn()` - Calculates downlink ARFCN from band ([tests/e2e/tests/steps/configuration.py:395-421]())
- `_get_ul_arfcn()` - Calculates uplink ARFCN ([tests/e2e/tests/steps/configuration.py:424-449]())
- `get_minimum_sample_rate_for_bandwidth()` - Determines required sample rate ([tests/e2e/tests/steps/configuration.py:452-469]())

**Sources:** [tests/e2e/tests/steps/configuration.py:116-311]()

## Test Execution Patterns

### IPerf Traffic Testing Pattern

The framework provides standardized traffic testing through iperf integration:

```mermaid
graph TB
    subgraph "IPerf Test Flow"
        TEST["_iperf()<br/>Main Test Function"]
        CONFIG["configure_test_parameters()"]
        ATTACH["start_and_attach()"]
        TRAFFIC["Traffic Generation"]
        VALIDATE["Validation"]
        CLEANUP["stop()"]
    end
    
    subgraph "Traffic Modes"
        PARALLEL["iperf_parallel()<br/>All UEs Simultaneously"]
        SEQUENTIAL["iperf_sequentially()<br/>One UE at a Time"]
        CUSTOM["iperf_start()+<br/>iperf_wait_until_finish()"]
    end
    
    subgraph "Traffic Directions"
        DL["DOWNLINK"]
        UL["UPLINK"]
        BI["BIDIRECTIONAL"]
    end
    
    subgraph "Protocols"
        UDP["UDP<br/>Fixed Bitrate"]
        TCP["TCP<br/>Max Throughput"]
    end
    
    TEST --> CONFIG
    CONFIG --> ATTACH
    ATTACH --> TRAFFIC
    
    TRAFFIC --> PARALLEL
    TRAFFIC --> SEQUENTIAL
    TRAFFIC --> CUSTOM
    
    PARALLEL --> DL
    PARALLEL --> UL
    PARALLEL --> BI
    
    PARALLEL --> UDP
    PARALLEL --> TCP
    
    TRAFFIC --> VALIDATE
    VALIDATE --> CLEANUP
```

**IPerf Functions:**
- `iperf_parallel()` - Launch iperf for all attached UEs ([tests/e2e/tests/steps/stub.py:978-1023]())
- `iperf_start()` - Start iperf asynchronously ([tests/e2e/tests/steps/stub.py:1026-1090]())
- `iperf_wait_until_finish()` - Wait and validate results ([tests/e2e/tests/steps/stub.py:1093-1144]())
- `assess_iperf_bitrate()` - Validate throughput against criteria ([tests/e2e/tests/steps/iperf_helpers.py]())

**Sources:** [tests/e2e/tests/iperf.py:918-1248](), [tests/e2e/tests/steps/stub.py:978-1144]()

### Handover Testing Pattern

Handover tests validate UE mobility by moving UEs between cells:

```mermaid
graph TB
    subgraph "Handover Test Setup"
        SETUP["_handover_multi_ues()"]
        NUM_CELLS["num_cells=2"]
        CELL_POS["cell_position_offset"]
    end
    
    subgraph "UE Movement"
        MOVE["ue_move()<br/>Position Update"]
        EXPECT["ue_expect_handover()<br/>Wait for HO"]
        VALIDATE["ue_validate_no_reattaches()"]
    end
    
    subgraph "Movement Patterns"
        ZIGZAG["Zigzag Pattern<br/>Cell 0 ↔ Cell 1"]
        STEPS["Movement Steps"]
        SLEEP["sleep_between_steps"]
    end
    
    subgraph "Traffic During HO"
        PING["ping_start()<br/>Background Traffic"]
        IPERF["iperf_start()<br/>Data Transfer"]
        WAIT["Wait for Completion"]
    end
    
    SETUP --> NUM_CELLS
    SETUP --> CELL_POS
    
    SETUP --> MOVE
    MOVE --> EXPECT
    EXPECT --> VALIDATE
    
    MOVE --> ZIGZAG
    ZIGZAG --> STEPS
    STEPS --> SLEEP
    
    SETUP --> PING
    SETUP --> IPERF
    MOVE --> WAIT
```

**Handover Functions:**
- `ue_move()` - Update UE position ([tests/e2e/tests/steps/stub.py:1391-1407]())
- `ue_expect_handover()` - Wait for handover completion ([tests/e2e/tests/steps/stub.py:1410-1443]())
- `multi_ue_mobility_iperf()` - Combined mobility and traffic ([tests/e2e/tests/steps/stub.py:1515-1622]())

**Sources:** [tests/e2e/tests/handover.py:172-264](), [tests/e2e/tests/steps/stub.py:1391-1622]()

### Reestablishment Testing Pattern

Reestablishment tests validate RRC connection recovery:

```mermaid
sequenceDiagram
    participant Test as Test Function
    participant UE as UEStub
    participant gNB as gNB
    
    Test->>UE: Start Background Traffic
    
    loop For Each Reestablishment
        Test->>UE: TriggerReestablishment()
        UE->>gNB: RRC Reestablishment Request
        gNB->>UE: RRC Reestablishment
        Test->>Test: sleep(reestablishment_interval)
    end
    
    Test->>Test: Validate Traffic Success
    Test->>UE: Validate No Reattaches
```

**Reestablishment Functions:**
- `ue_reestablishment()` - Single UE reestablishment ([tests/e2e/tests/steps/stub.py:1446-1463]())
- `ue_reestablishment_parallel()` - Multiple UE reestablishments ([tests/e2e/tests/steps/stub.py:1466-1512]())

**Sources:** [tests/e2e/tests/reestablishment.py:142-196](), [tests/e2e/tests/steps/stub.py:1446-1512]()

## CI/CD Pipeline Integration

The E2E tests are integrated into GitLab CI/CD through `.gitlab/ci/e2e.yml`.

### Pipeline Stages

```mermaid
graph LR
    subgraph "Pipeline Flow"
        STATIC["static<br/>Config Validation"]
        MANUAL["manual<br/>Smoke Tests"]
        ZMQ["zmq<br/>RF Simulation"]
        TEST_MODE["test mode<br/>Diagnostics"]
        RF["rf<br/>Hardware Tests"]
    end
    
    STATIC --> MANUAL
    MANUAL --> ZMQ
    ZMQ --> TEST_MODE
    ZMQ --> RF
```

### Key Pipeline Jobs

**Validation Stage:**
```yaml
e2e request and config validation:
  stage: static
  script:
    - retina-request-checker --input *.yml
    - validate_test_declaration.py
```

**Smoke Test:**
```yaml
smoke zmq:
  stage: manual
  variables:
    TESTBED: zmq
    MARKERS: smoke
    RETINA_LAUNCHER_ARGS: -x
  timeout: 1 hour
```

**ZMQ Test Matrix:**
```yaml
amari 32UE:
  stage: zmq
  variables:
    MARKERS: "zmq and not smoke"
  parallel:
    matrix:
      - E2E_FILE_OR_DIR: tests/iperf.py
        KEYWORDS: ["udp and band:3", "tcp and not precoding"]
```

**Viavi Tests:**
```yaml
viavi 1UE:
  stage: rf
  variables:
    KEYWORDS: "1UE and ideal and not MIMO"
  timeout: 8h
```

**Sources:** [.gitlab/ci/e2e.yml:23-745]()

### Environment Configuration

Test environment is configured through `.gitlab/ci/e2e/.env`:

```bash
RETINA_REGISTRY_PREFIX=registry.gitlab.com/softwareradiosystems/ci/retina
RETINA_VERSION=0.90.2
UBUNTU_VERSION=24.04
AMARISOFT_VERSION=2025-09-19
OPEN5GS_VERSION=2.7.0
```

**Sources:** [.gitlab/ci/e2e/.env:1-16]()

## Test Markers and Filtering

Pytest markers enable selective test execution:

| Marker | Purpose | Example Tests |
|--------|---------|---------------|
| `smoke` | Quick validation tests | Basic connectivity, 4 UEs |
| `zmq` | ZMQ RF simulation | Most functional tests |
| `zmq_single_ue` | Single UE scenarios | Configuration validation |
| `viavi` | Viavi conformance | 3GPP compliance tests |
| `rf_b200` | B200 hardware | Real RF with B200 |
| `android` | Android UEs | Commercial device tests |
| `test_mode` | Test mode validation | Diagnostics |

**Usage in CI:**
```bash
pytest -m "zmq and not smoke" tests/iperf.py
pytest -m "viavi" --keywords="1UE and ideal"
```

**Sources:** [tests/e2e/pyproject.toml:31-64](), [.gitlab/ci/e2e.yml:90-150]()

## Test Artifacts and Debugging

The framework collects comprehensive artifacts for debugging:

### Artifact Collection

```mermaid
graph TB
    subgraph "Test Completion"
        STOP["stop() Function"]
        COLLECT["Artifact Collection"]
    end
    
    subgraph "Artifact Types"
        LOGS["Component Logs<br/>- gnb.log<br/>- ue.log<br/>- 5gc.log"]
        PCAPS["PCAP Files<br/>- MAC layer<br/>- RLC layer<br/>- PDCP layer"]
        METRICS["Metrics Data<br/>- Throughput<br/>- BLER<br/>- Latency"]
        CONFIGS["Configurations<br/>- YAML configs<br/>- Runtime params"]
    end
    
    subgraph "Analysis Tools"
        SEARCH["Log Search<br/>_search_in_logs()"]
        WARNINGS["Warning Detection"]
        ERRORS["Error Detection"]
        KPI["KPI Extraction<br/>get_kpis()"]
    end
    
    STOP --> COLLECT
    
    COLLECT --> LOGS
    COLLECT --> PCAPS
    COLLECT --> METRICS
    COLLECT --> CONFIGS
    
    LOGS --> SEARCH
    SEARCH --> WARNINGS
    SEARCH --> ERRORS
    
    METRICS --> KPI
```

**Artifact Functions:**
- `configure_artifacts()` - Setup artifact collection ([retina.launcher.utils.configure_artifacts]())
- `_search_in_logs()` - Log analysis ([tests/e2e/tests/steps/stub.py:1723-1814]())
- `get_kpis()` - Extract KPI metrics ([tests/e2e/tests/steps/kpis.py:85-174]())

**Sources:** [tests/e2e/tests/steps/stub.py:783-965](), [tests/e2e/tests/steps/kpis.py:36-174]()

## Test Execution Examples

### Running Smoke Tests

```bash
# Local execution
cd tests/e2e
pytest -m smoke --testbed=zmq

# CI pipeline trigger
# Automatically runs on MR approval
```

### Running Specific Test Categories

```bash
# IPerf tests only
pytest tests/iperf.py -m "zmq and udp and downlink"

# Handover tests
pytest tests/handover.py -m zmq -k "sequentially"

# Viavi conformance
pytest tests/viavi.py -m viavi -k "32UE and ideal"
```

### Custom Test Execution

```bash
# With custom parameters
pytest tests/ping.py \
  --testbed=zmq \
  -k "band:41-scs:30-bandwidth:50"
```

**Sources:** [tests/e2e/pyproject.toml:21-29](), [.gitlab/ci/e2e.yml:90-117]()

## Advanced Testing Features

### NTN (Non-Terrestrial Network) Testing

The framework supports satellite/NTN scenario testing with channel emulation:

```python
ntn_scenario_def = NtnScenarioDefinition()
ntn_scenario_def.scenario_type = NtnScenarioType.GEO
ntn_scenario_def.ephemeris_info_type = EphemerisInfoType.ECEF
ntn_scenario_def.enable_feeder_link = True
ntn_scenario_def.enable_doppler = True

start_ntn_channel_emulator(
    ue_array=ue_array,
    gnb=gnb,
    channel_emulator=channel_emulator,
    ntn_scenario_def=ntn_scenario_def
)
```

**Sources:** [tests/e2e/tests/ping.py:727-772](), [tests/e2e/tests/steps/stub.py:88-131]()

### RAN Slicing Tests

Tests validate network slicing with multiple slice configurations:

```python
slices = [
    {
        "sst": 1,
        "sd": 1,
        "min_prb_policy_ratio": 10,
        "max_prb_policy_ratio": 90
    }
]

configure_test_parameters(
    slices=slices,
    ue_sds=["1", "1", "2", "2"]  # UE to slice mapping
)
```

**Sources:** [tests/e2e/tests/slicing.py:1-166]()

### Test Mode Validation

Test mode enables diagnostics without real UE:

```bash
# Test UE with rank 2
test_mode test_ue --ri 2

# Test RU with 16 cells
test_mode test_ru --nof_cells 16
```

**Sources:** [tests/e2e/tests/test_mode.py:47-154]()
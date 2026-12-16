<!-- source: DeepWiki mcp.deepwiki.com · repo srsran/srsRAN_Project · page 2 Applications and Configuration · fetched 2026-11-19 -->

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


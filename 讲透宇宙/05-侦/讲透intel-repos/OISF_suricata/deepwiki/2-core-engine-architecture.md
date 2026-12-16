<!-- source: DeepWiki mcp.deepwiki.com · repo OISF/suricata · page 2 Core Engine Architecture · fetched 2026-11-19 -->

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/userguide/capture-hardware/ebpf-xdp.rst](doc/userguide/capture-hardware/ebpf-xdp.rst)
- [doc/userguide/configuration/suricata-yaml.rst](doc/userguide/configuration/suricata-yaml.rst)
- [doc/userguide/performance/high-performance-config.rst](doc/userguide/performance/high-performance-config.rst)
- [doc/userguide/performance/ignoring-traffic.rst](doc/userguide/performance/ignoring-traffic.rst)
- [doc/userguide/performance/tuning-considerations.rst](doc/userguide/performance/tuning-considerations.rst)
- [doc/userguide/upgrade.rst](doc/userguide/upgrade.rst)
- [examples/lib/simple/main.c](examples/lib/simple/main.c)
- [rules/dnp3-events.rules](rules/dnp3-events.rules)
- [src/app-layer-dnp3.c](src/app-layer-dnp3.c)
- [src/app-layer-dnp3.h](src/app-layer-dnp3.h)
- [src/main.c](src/main.c)
- [src/runmodes.c](src/runmodes.c)
- [src/runmodes.h](src/runmodes.h)
- [src/suricata.c](src/suricata.c)
- [src/suricata.h](src/suricata.h)
- [src/tm-modules.c](src/tm-modules.c)
- [src/tm-threads-common.h](src/tm-threads-common.h)
- [src/util-running-modes.c](src/util-running-modes.c)
- [src/util-running-modes.h](src/util-running-modes.h)
- [suricata.yaml.in](suricata.yaml.in)

</details>



This document describes Suricata's fundamental engine architecture, including initialization sequences, thread management, core data structures, and the integration framework that connects major subsystems. For information about specific packet processing pipelines, see [Packet Processing Pipeline](#3). For details about the detection engine internals, see [Detection Engine](#4). For application layer parsing architecture, see [Application Layer Parsing](#5).

## Engine Initialization and Lifecycle

Suricata follows a structured initialization sequence managed by the core engine. The main initialization flow is orchestrated through several key functions that establish the runtime environment.

```mermaid
flowchart TD
    SuricataPreInit["SuricataPreInit()"]
    SCParseCommandLine["SCParseCommandLine()"]
    SCFinalizeRunMode["SCFinalizeRunMode()"]
    SCLoadYamlConfig["SCLoadYamlConfig()"]
    SuricataInit["SuricataInit()"]
    SuricataPostInit["SuricataPostInit()"]
    SuricataMainLoop["SuricataMainLoop()"]
    SuricataShutdown["SuricataShutdown()"]
    
    SuricataPreInit --> SCParseCommandLine
    SCParseCommandLine --> SCFinalizeRunMode
    SCFinalizeRunMode --> SCLoadYamlConfig
    SCLoadYamlConfig --> SuricataInit
    SuricataInit --> SuricataPostInit
    SuricataPostInit --> SuricataMainLoop
    SuricataMainLoop --> SuricataShutdown
```

**Engine Initialization Sequence**

The engine maintains global state through the `SCInstance` structure, which contains configuration parameters, runtime settings, and operational flags. The initialization process progresses through distinct phases controlled by the `engine_stage` atomic variable.

| Phase | Stage | Function | Purpose |
|-------|--------|----------|---------|
| Pre-Init | `SURICATA_INIT` | `SuricataPreInit()` | Initialize global variables and context |
| Configuration | `SURICATA_INIT` | `SCLoadYamlConfig()` | Load and parse configuration files |
| Initialization | `SURICATA_INIT` | `SuricataInit()` | Initialize subsystems and drop privileges |
| Post-Init | `SURICATA_RUNTIME` | `SuricataPostInit()` | Spawn threads and prepare for packet processing |
| Runtime | `SURICATA_RUNTIME` | `SuricataMainLoop()` | Main processing loop |
| Shutdown | `SURICATA_DEINIT` | `SuricataShutdown()` | Clean shutdown of all subsystems |

Sources: [src/suricata.c:1220-1280](), [src/main.c:20-70](), [src/suricata.h:99-103]()

## Engine Modes and Operational Context

Suricata operates in different modes depending on its deployment context. The engine mode determines packet handling behavior and feature availability.

```mermaid
stateDiagram-v2
    [*] --> ENGINE_MODE_UNKNOWN
    ENGINE_MODE_UNKNOWN --> ENGINE_MODE_IDS : EngineModeSetIDS()
    ENGINE_MODE_UNKNOWN --> ENGINE_MODE_IPS : EngineModeSetIPS()
    ENGINE_MODE_UNKNOWN --> ENGINE_MODE_FIREWALL : EngineModeSetFirewall()
    
    ENGINE_MODE_IDS : Detection Only
    ENGINE_MODE_IPS : Detection + Inline
    ENGINE_MODE_FIREWALL : Detection + Inline + NAT
    
    note right of ENGINE_MODE_IPS : EngineModeIsIPS() returns true
    note right of ENGINE_MODE_FIREWALL : EngineModeIsIPS() returns true
```

**Engine Mode Configuration**

The global variable `g_engine_mode` maintains the current operational mode, with corresponding helper functions providing mode-specific behavior:

- `EngineModeIsIDS()` - Returns true for detection-only mode
- `EngineModeIsIPS()` - Returns true for inline processing modes
- `EngineModeIsFirewall()` - Returns true for firewall mode with NAT capabilities

Sources: [src/suricata.c:176-267](), [src/suricata.h:105-122]()

## Core Data Structures and Global State

The engine maintains several critical data structures that coordinate system-wide operation. The primary structure is `SCInstance`, which serves as the central configuration and state repository.

```mermaid
classDiagram
    class SCInstance {
        +SCRunMode run_mode
        +char pcap_dev[128]
        +char* sig_file
        +char* conf_filename
        +bool daemon
        +bool offline
        +int verbose
        +timeval start_time
        +InitializeSubsystems()
    }
    
    class EngineMode {
        <<enumeration>>
        ENGINE_MODE_UNKNOWN
        ENGINE_MODE_IDS
        ENGINE_MODE_IPS
        ENGINE_MODE_FIREWALL
    }
    
    class SCRunMode {
        <<enumeration>>
        RUNMODE_PCAP_DEV
        RUNMODE_PCAP_FILE
        RUNMODE_AFP_DEV
        RUNMODE_NFQ
        RUNMODE_UNIX_SOCKET
    }
    
    SCInstance --> EngineMode : engine_mode
    SCInstance --> SCRunMode : run_mode
```

**Global State Management**

Key global variables coordinate engine-wide behavior:

- `suricata` - Main `SCInstance` containing configuration and runtime state
- `suricata_ctl_flags` - Control flags for engine shutdown and state transitions
- `engine_stage` - Atomic variable tracking initialization phase
- `g_detect_disabled` - Global flag controlling detection engine activation

Sources: [src/suricata.c:166-224](), [src/suricata.h:133-183]()

## Thread Management and Run Modes

Suricata's multi-threaded architecture is managed through the run mode system, which defines how threads are organized and how they interact. Each run mode implements a specific threading model optimized for different deployment scenarios.

```mermaid
flowchart LR
    RunModeDispatch["RunModeDispatch()"]
    RunModeGetCustomMode["RunModeGetCustomMode()"]
    TmValidateQueueState["TmValidateQueueState()"]
    
    subgraph "Thread Management"
        FlowManagerThreadSpawn["FlowManagerThreadSpawn()"]
        FlowRecyclerThreadSpawn["FlowRecyclerThreadSpawn()"]
        StatsSpawnThreads["StatsSpawnThreads()"]
        LogFlushThreads["LogFlushThreads()"]
    end
    
    RunModeDispatch --> RunModeGetCustomMode
    RunModeGetCustomMode --> TmValidateQueueState
    TmValidateQueueState --> FlowManagerThreadSpawn
    FlowManagerThreadSpawn --> FlowRecyclerThreadSpawn
    FlowRecyclerThreadSpawn --> StatsSpawnThreads
    StatsSpawnThreads --> LogFlushThreads
```

**Run Mode Architecture**

The run mode system provides different threading models:

| Run Mode | Description | Thread Model |
|----------|-------------|--------------|
| `workers` | Worker threads handle complete packet processing | Multiple independent workers |
| `autofp` | Auto flow pinned with dedicated receive/decode threads | Specialized thread roles |
| `single` | Single-threaded processing | All processing in one thread |

The `RunMode` structure defines each mode's characteristics:

- `RunModeFunc` - Function implementing the threading model
- `RunModeIsIPSEnabled` - Function determining IPS capability
- `name` - String identifier for the run mode
- `description` - Human-readable description

Sources: [src/runmodes.c:82-95](), [src/runmodes.c:409-461]()

## Subsystem Integration Framework

The core engine provides integration points for major subsystems through standardized interfaces and initialization hooks. This framework ensures consistent initialization ordering and proper resource management.

```mermaid
flowchart TD
    subgraph "Core Integration"
        GlobalsInitPreConfig["GlobalsInitPreConfig()"]
        RegisterAllModules["RegisterAllModules()"]
        InitGlobal["InitGlobal()"]
        PostConfLoadedSetup["PostConfLoadedSetup()"]
    end
    
    subgraph "Subsystem Registration"
        AppLayerSetup["AppLayerSetup()"]
        DetectEngineCtxInit["DetectEngineCtxInit()"]
        OutputRegisterLoggers["OutputRegisterLoggers()"]
        RunModeInitializeOutputs["RunModeInitializeOutputs()"]
    end
    
    GlobalsInitPreConfig --> RegisterAllModules
    RegisterAllModules --> InitGlobal
    InitGlobal --> PostConfLoadedSetup
    PostConfLoadedSetup --> AppLayerSetup
    PostConfLoadedSetup --> DetectEngineCtxInit
    PostConfLoadedSetup --> OutputRegisterLoggers
    PostConfLoadedSetup --> RunModeInitializeOutputs
```

**Module Registration System**

The engine uses a module registration system to manage thread modules (`TmModule`), output modules, and application layer parsers. Key registration functions include:

- `RegisterAllModules()` - Registers all thread modules for packet processing
- `OutputRegisterLoggers()` - Registers output and logging modules
- `AppLayerParserRegister()` - Registers application layer protocol parsers

The `TmModule` structure defines thread module interfaces:
- `Func` - Main processing function
- `ThreadInit` - Per-thread initialization
- `ThreadDeinit` - Per-thread cleanup

Sources: [src/suricata.c:947-1010](), [src/tm-modules.c:29-42](), [src/output.c:157-186]()

## Configuration and Control Flow

The engine integrates with Suricata's YAML-based configuration system and provides runtime control mechanisms through signals and control flags.

```mermaid
stateDiagram-v2
    [*] --> ConfigLoad : SCLoadYamlConfig()
    ConfigLoad --> ValidationMode : -T flag
    ConfigLoad --> NormalMode : Normal startup
    
    ValidationMode --> ConfigTest : Test configuration
    ConfigTest --> [*] : Exit after validation
    
    NormalMode --> RuntimeControl : suricata_ctl_flags
    RuntimeControl --> Shutdown : SURICATA_STOP
    RuntimeControl --> Reload : SIGHUP
    RuntimeControl --> Stats : SIGUSR2
```

**Control Flag Management**

The `suricata_ctl_flags` variable provides runtime control:

- `SURICATA_STOP` - Initiates graceful shutdown
- `SURICATA_DONE` - Indicates packet capture completion

Signal handlers update these flags to coordinate shutdown and operational state changes between threads.

Sources: [src/suricata.c:156-172](), [src/suricata.c:1012-1034](), [src/suricata.c:302-380]()

## Memory Management and Resource Allocation

The core engine implements centralized memory management patterns and resource allocation strategies that are used throughout the system.

```mermaid
flowchart LR
    subgraph "Memory Management"
        SCMalloc["SCMalloc()"]
        SCCalloc["SCCalloc()"]
        SCRealloc["SCRealloc()"] 
        SCFree["SCFree()"]
    end
    
    subgraph "Resource Pools"
        PacketPool["Packet Pool"]
        FlowPool["Flow Pool"]
        AppLayerTxPool["Transaction Pool"]
    end
    
    subgraph "Cleanup"
        GlobalsDestroy["GlobalsDestroy()"]
        OutputFreeList["OutputFreeList()"]
    end
    
    SCMalloc --> PacketPool
    SCCalloc --> FlowPool
    SCRealloc --> AppLayerTxPool
    GlobalsDestroy --> OutputFreeList
```

**Resource Management Patterns**

The engine establishes patterns for resource management that subsystems follow:

- Centralized allocation through `SC*` memory functions
- Pool-based allocation for high-frequency objects
- Standardized cleanup through `*Destroy()` functions
- Thread-local storage for per-thread resources

The `GlobalsDestroy()` function coordinates system-wide cleanup, ensuring proper resource deallocation across all subsystems.

Sources: [src/suricata.c:390-451](), [src/runmodes.c:527-597]()

---


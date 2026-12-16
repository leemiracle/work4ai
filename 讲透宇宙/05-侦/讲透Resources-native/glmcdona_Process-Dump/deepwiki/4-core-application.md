<!-- source: DeepWiki mcp.deepwiki.com · repo glmcdona/Process-Dump · page 4 Core Application · fetched 2026-11-16 -->

# Core Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pd.cpp](pd/pd.cpp)

</details>



The Core Application encompasses the main executable (`pd.exe`) and its primary orchestration logic. This document covers the main entry point, command-line interface, operation mode dispatch, and high-level application flow. For detailed information about specific processing engines, see [Process Dumping Engine](#4.2) and [Hash Database System](#4.3). For advanced monitoring capabilities, see [Advanced Process Monitoring](#6).

## Application Architecture

The core application is implemented as a console application that serves as the primary interface and orchestrator for all Process Dump functionality. It handles command-line parsing, privilege management, operation mode selection, and coordinates multi-threaded execution.

```mermaid
graph TB
    subgraph "Main Application Entry"
        MAIN["_tmain()<br/>pd.cpp:380"]
        PRIVILEGES["get_privileges()<br/>pd.cpp:63"]
        ELEVATED["is_elevated()<br/>pd.cpp:35"]
        CMDPARSE["Command Line Parsing<br/>pd.cpp:438-795"]
    end
    
    subgraph "Operation Modes"
        PID_MODE["Process ID Mode<br/>flagPidDump"]
        NAME_MODE["Process Name Mode<br/>flagProcessNameDump"] 
        SYSTEM_MODE["System Dump Mode<br/>flagSystemDump"]
        CLOSEMON_MODE["Close Monitor Mode<br/>flagDumpCloses"]
        DB_MODES["Database Operations<br/>flagDB_*"]
    end
    
    subgraph "Core Processing"
        DUMP_PROC["dump_process<br/>Single Process"]
        DUMP_SYS["dump_system()<br/>pd.cpp:254"]
        ADD_SYS_HASH["add_system_hashes()<br/>pd.cpp:149"]
        CLOSE_WATCH["close_watcher<br/>Process Monitor"]
    end
    
    subgraph "Supporting Infrastructure"
        PE_HASH_DB["pe_hash_database<br/>Clean Hash Management"]
        WORK_QUEUE["Queue<PROCESSENTRY32><br/>Multi-threading"]
        PD_OPTIONS["PD_OPTIONS<br/>Configuration"]
    end
    
    MAIN --> PRIVILEGES
    MAIN --> ELEVATED
    MAIN --> CMDPARSE
    
    CMDPARSE --> PID_MODE
    CMDPARSE --> NAME_MODE
    CMDPARSE --> SYSTEM_MODE
    CMDPARSE --> CLOSEMON_MODE
    CMDPARSE --> DB_MODES
    
    PID_MODE --> DUMP_PROC
    NAME_MODE --> DUMP_PROC
    SYSTEM_MODE --> DUMP_SYS
    CLOSEMON_MODE --> CLOSE_WATCH
    DB_MODES --> ADD_SYS_HASH
    
    DUMP_SYS --> WORK_QUEUE
    ADD_SYS_HASH --> WORK_QUEUE
    
    DUMP_PROC --> PE_HASH_DB
    DUMP_SYS --> PE_HASH_DB
    CLOSE_WATCH --> PE_HASH_DB
    
    MAIN --> PD_OPTIONS
    PD_OPTIONS --> DUMP_PROC
    PD_OPTIONS --> DUMP_SYS
    PD_OPTIONS --> CLOSE_WATCH
```

Sources: [pd/pd.cpp:1-1085]()

## Command-Line Interface Architecture

The application provides a comprehensive command-line interface that maps user intentions to specific code execution paths. The command parsing logic determines the operation mode and configures the application accordingly.

```mermaid
graph LR
    subgraph "Command Line Arguments"
        HELP["-h/--help<br/>flagHelp"]
        PID["-pid <pid><br/>flagPidDump"]
        PROC_NAME["-p <regex><br/>flagProcessNameDump"]
        SYSTEM["-system<br/>flagSystemDump"]
        CLOSEMON["-closemon<br/>flagDumpCloses"]
        DB_OPS["-db <cmd><br/>flagDB_*"]
        THREADS["-t <count><br/>options.NumberOfThreads"]
        VERBOSE["-v<br/>options.Verbose"]
        OUTPUT["-o <path><br/>options.set_output_path()"]
    end
    
    subgraph "Configuration Structure"
        PD_OPTS["PD_OPTIONS<br/>options"]
        IMPORT_REC["ImportRec<br/>-ni to disable"]
        DUMP_CHUNKS["DumpChunks<br/>-nc to disable"]
        FORCE_GEN["ForceGenHeader<br/>-g to enable"]
        EP_HASH["EntryPointHash<br/>-nep to disable"]
    end
    
    subgraph "Database Configuration"
        CLEAN_DB["clean_database<br/>clean.hashes"]
        EP_DB["ep_database<br/>entrypoints.hashes"] 
        EPSHORT_DB["epshort_database<br/>shortentrypoints.hashes"]
        CDB_PATH["-cdb <path><br/>Custom Clean DB"]
        EDB_PATH["-edb <path><br/>Custom EP DB"]
        ESDB_PATH["-esdb <path><br/>Custom EP Short DB"]
    end
    
    HELP --> PD_OPTS
    PID --> PD_OPTS
    PROC_NAME --> PD_OPTS
    SYSTEM --> PD_OPTS
    CLOSEMON --> PD_OPTS
    DB_OPS --> PD_OPTS
    THREADS --> PD_OPTS
    VERBOSE --> PD_OPTS
    OUTPUT --> PD_OPTS
    
    PD_OPTS --> IMPORT_REC
    PD_OPTS --> DUMP_CHUNKS
    PD_OPTS --> FORCE_GEN
    PD_OPTS --> EP_HASH
    
    CDB_PATH --> CLEAN_DB
    EDB_PATH --> EP_DB
    ESDB_PATH --> EPSHORT_DB
```

Sources: [pd/pd.cpp:438-795](), [pd/pd.cpp:388-401]()

## Multi-Threading Architecture

The application implements a sophisticated multi-threaded processing system using work queues to distribute process analysis tasks across multiple worker threads.

```mermaid
graph TB
    subgraph "Main Thread Coordination"
        MAIN_THREAD["Main Thread<br/>_tmain()"]
        THREAD_FACTORY["Thread Creation<br/>pd.cpp:179-183"]
        QUEUE_MONITOR["Queue Monitoring<br/>pd.cpp:189-209"]
    end
    
    subgraph "Work Queue System"
        PROCESS_QUEUE["Queue<PROCESSENTRY32><br/>work_queue"]
        SNAP_ENUM["CreateToolhelp32Snapshot<br/>Process Enumeration"]
        QUEUE_POP["work_queue.pop(entry)<br/>Thread Safe Access"]
    end
    
    subgraph "Worker Thread Pool"
        WORKER1["Worker Thread 1<br/>dump_process_worker()"]
        WORKER2["Worker Thread 2<br/>dump_process_worker()"]
        WORKERN["Worker Thread N<br/>options.NumberOfThreads"]
    end
    
    subgraph "Processing Functions"
        DUMP_WORKER["dump_process_worker()<br/>pd.cpp:227"]
        HASH_WORKER["add_process_hashes_worker()<br/>pd.cpp:133"]
        DUMP_PROC_INST["dump_process instance<br/>Per Worker"]
    end
    
    MAIN_THREAD --> THREAD_FACTORY
    MAIN_THREAD --> QUEUE_MONITOR
    
    SNAP_ENUM --> PROCESS_QUEUE
    THREAD_FACTORY --> WORKER1
    THREAD_FACTORY --> WORKER2  
    THREAD_FACTORY --> WORKERN
    
    WORKER1 --> QUEUE_POP
    WORKER2 --> QUEUE_POP
    WORKERN --> QUEUE_POP
    
    QUEUE_POP --> DUMP_WORKER
    QUEUE_POP --> HASH_WORKER
    
    DUMP_WORKER --> DUMP_PROC_INST
    HASH_WORKER --> DUMP_PROC_INST
    
    QUEUE_MONITOR --> |"Status Updates"| PROCESS_QUEUE
```

Sources: [pd/pd.cpp:149-224](), [pd/pd.cpp:254-371](), [pd/pd.cpp:227-251]()

## Application Modes and Control Flow

The application supports multiple distinct operation modes, each with specific initialization and execution patterns.

| Mode | Flag | Function | Description |
|------|------|----------|-------------|
| Process ID Dump | `flagPidDump` | Direct `dump_process` instantiation | Dumps specific process by PID |
| Process Name Dump | `flagProcessNameDump` | `process_find()` + iteration | Dumps processes matching regex pattern |
| System Dump | `flagSystemDump` | `dump_system()` | Dumps all accessible processes |
| Close Monitor | `flagDumpCloses` | `close_watcher` instantiation | Monitors and dumps terminating processes |
| Hash Database Gen | `flagDB_gen` | `add_system_hashes()` + folder additions | Generates comprehensive clean hash database |
| Quick Hash Gen | `flagDB_genQuick` | `add_system_hashes()` only | Generates hash database from running processes |

Sources: [pd/pd.cpp:977-1080](), [pd/pd.cpp:851-857]()

## Privilege and Security Management

The application implements comprehensive privilege escalation and security context management to ensure maximum access to target processes.

```mermaid
graph TB
    subgraph "Security Context Setup"
        GET_PRIVS["get_privileges()<br/>pd.cpp:63-89"]
        TOKEN_OPEN["OpenProcessToken()<br/>TOKEN_ADJUST_PRIVILEGES"]
        TOKEN_INFO["GetTokenInformation()<br/>TokenPrivileges"]
        ADJUST_PRIVS["AdjustTokenPrivileges()<br/>SE_PRIVILEGE_ENABLED"]
    end
    
    subgraph "Elevation Detection"
        IS_ELEVATED["is_elevated()<br/>pd.cpp:35-60"]
        TOKEN_ELEV["TokenElevation<br/>t_TokenElevation"]
        ELEV_TYPE["TokenElevationType<br/>e_ElevationType"]
        TYPE_CHECK["TokenElevationTypeFull<br/>TokenElevationTypeDefault"]
    end
    
    subgraph "Platform Detection"
        IS_WIN64["is_win64()<br/>pd.cpp:21-33"]
        WOW64_CHECK["IsWow64Process()<br/>Architecture Detection"]
        ARCH_WARNING["32-bit on 64-bit Warning<br/>pd.cpp:881-884"]
    end
    
    GET_PRIVS --> TOKEN_OPEN
    TOKEN_OPEN --> TOKEN_INFO
    TOKEN_INFO --> ADJUST_PRIVS
    
    IS_ELEVATED --> TOKEN_ELEV
    TOKEN_ELEV --> ELEV_TYPE
    ELEV_TYPE --> TYPE_CHECK
    
    IS_WIN64 --> WOW64_CHECK
    WOW64_CHECK --> ARCH_WARNING
```

Sources: [pd/pd.cpp:21-89](), [pd/pd.cpp:867-884]()

## Console and Signal Handling

The application implements robust console signal handling to ensure clean shutdown and proper resource cleanup, particularly important for the close monitoring mode.

```mermaid
graph LR
    subgraph "Console Control Setup"
        CONSOLE_HANDLER["ConsoleHandler()<br/>pd.cpp:92-114"]
        SET_HANDLER["SetConsoleCtrlHandler()<br/>pd.cpp:1057"]
        GLOBAL_FLAG["ConsoleRequestingClose<br/>pd.cpp:91"]
    end
    
    subgraph "Signal Types"
        CTRL_C["CTRL_C_EVENT<br/>Graceful Close"]
        CTRL_BREAK["CTRL_BREAK_EVENT<br/>Break Signal"]
        CTRL_CLOSE["CTRL_CLOSE_EVENT<br/>Window Close"]
        CTRL_LOGOFF["CTRL_LOGOFF_EVENT<br/>User Logoff"]
        CTRL_SHUTDOWN["CTRL_SHUTDOWN_EVENT<br/>System Shutdown"]
    end
    
    subgraph "Cleanup Process"
        CLEANUP_LOOP["Main Wait Loop<br/>pd.cpp:1071-1074"]
        STOP_MONITOR["watcher->stop_monitor()<br/>pd.cpp:1078"]
        DELETE_WATCHER["delete watcher<br/>pd.cpp:1079"]
    end
    
    SET_HANDLER --> CONSOLE_HANDLER
    
    CTRL_C --> CONSOLE_HANDLER
    CTRL_BREAK --> CONSOLE_HANDLER
    CTRL_CLOSE --> CONSOLE_HANDLER
    CTRL_LOGOFF --> CONSOLE_HANDLER
    CTRL_SHUTDOWN --> CONSOLE_HANDLER
    
    CONSOLE_HANDLER --> GLOBAL_FLAG
    GLOBAL_FLAG --> CLEANUP_LOOP
    CLEANUP_LOOP --> STOP_MONITOR
    STOP_MONITOR --> DELETE_WATCHER
```

Sources: [pd/pd.cpp:91-114](), [pd/pd.cpp:1056-1080]()

## Configuration Structure

The application uses a centralized configuration structure (`PD_OPTIONS`) to manage all operational parameters and settings.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `ImportRec` | `bool` | `true` | Enable import reconstruction |
| `ForceGenHeader` | `bool` | `false` | Force PE header generation from scratch |
| `Verbose` | `bool` | `false` | Enable verbose output |
| `EntryPointOverride` | `int` | `-1` | Override entry point address |
| `ReconstructHeaderAsDll` | `bool` | `false` | Reconstruct headers as DLL format |
| `DumpChunks` | `bool` | `true` | Enable dumping loose code chunks |
| `EntryPointHash` | `bool` | `true` | Enable entry point hashing |
| `NumberOfThreads` | `int` | `16` | Number of worker threads |
| `ForceReconstructEntryPoint` | `bool` | `false` | Force entry point reconstruction |

Sources: [pd/pd.cpp:421-430]()

## Error Handling and Validation

The application implements comprehensive error handling and input validation throughout the command-line parsing and execution phases.

```mermaid
graph TB
    subgraph "Command Validation" 
        ARGC_CHECK["argc <= 1<br/>flagHelp = true"]
        MUTEX_CHECK["Mode Mutual Exclusion<br/>pd.cpp:851-857"]
        ADDR_PID_CHECK["Address requires PID<br/>pd.cpp:859-864"]
    end
    
    subgraph "Numeric Parsing"
        HEX_PREFIX["0x Prefix Detection<br/>pd.cpp:473-483"]
        PID_PARSE["swscanf PID Parsing<br/>pd.cpp:486-496"]
        ADDR_PARSE["swscanf Address Parsing<br/>pd.cpp:528-538"]
        THREAD_PARSE["Thread Count Parsing<br/>pd.cpp:589-604"]
    end
    
    subgraph "Directory Validation"
        DIR_EXIST["opendir() Validation<br/>pd.cpp:730-740"]
        PATH_APPEND["Trailing Slash Append<br/>pd.cpp:724-728"]
    end
    
    ARGC_CHECK --> |"No args"| MUTEX_CHECK
    MUTEX_CHECK --> |"Multiple modes"| ADDR_PID_CHECK
    
    HEX_PREFIX --> PID_PARSE
    HEX_PREFIX --> ADDR_PARSE
    HEX_PREFIX --> THREAD_PARSE
    
    DIR_EXIST --> PATH_APPEND
```

Sources: [pd/pd.cpp:435-436](), [pd/pd.cpp:851-864](), [pd/pd.cpp:473-604](), [pd/pd.cpp:730-740]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ViRb3/magisk-frida · page 4 Module Architecture · fetched 2026-11-16 -->

# Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/action.sh](base/action.sh)
- [base/service.sh](base/service.sh)
- [base/utils.sh](base/utils.sh)

</details>



This document describes the runtime architecture of the MagiskFrida module and how its components operate on Android devices. It covers the shell scripts that manage the Frida server lifecycle, state management, and integration with root frameworks.

For information about building and packaging the module, see [Build System](#3). For installation procedures, see [Getting Started](#2).

## Runtime Component Overview

The MagiskFrida module consists of three primary shell scripts that handle different aspects of the Frida server lifecycle. These components work together to provide automated Frida server management with persistent state tracking.

### Core Component Interaction

```mermaid
graph TB
    subgraph "Root Framework Integration"
        MAGISK["Magisk/KernelSU/APatch"] --> LATESTART["late_start service mode"]
        LATESTART --> SERVICESH["service.sh"]
    end
    
    subgraph "Runtime Scripts"
        SERVICESH --> UTILSSH["utils.sh"]
        ACTIONSH["action.sh"] --> UTILSSH
        UTILSSH --> WAITBOOT["wait_for_boot()"]
        UTILSSH --> CHECKFRIDA["check_frida_is_up()"]
    end
    
    subgraph "Process Management"
        SERVICESH --> FRIDASTART["frida-server -D"]
        ACTIONSH --> FRIDATOGGLE["Start/Stop frida-server"]
        FRIDASTART --> FRIDAPROC["frida-server process"]
        FRIDATOGGLE --> FRIDAPROC
    end
    
    subgraph "State Management"
        CHECKFRIDA --> MODULEPROP["module.prop updates"]
        ACTIONSH --> DISABLEFILE["disable file check"]
        UTILSSH --> LOGFILES["logs/*.log"]
    end
    
    subgraph "External Interface"
        FRIDAPROC --> FRIDACLIENTS["Frida clients"]
        MODULEPROP --> ROOTUI["Root manager UI"]
        LOGFILES --> DEBUGGING["Debug information"]
    end
```

Sources: [base/service.sh:1-17](), [base/action.sh:1-32](), [base/utils.sh:1-45]()

## Process Lifecycle Management

The module implements a sophisticated process lifecycle management system that handles boot integration, process monitoring, and state persistence.

### Boot Sequence and Service Startup

```mermaid
sequenceDiagram
    participant BOOT as "Android Boot"
    participant ROOT as "Root Framework"
    participant SERVICE as "service.sh"
    participant UTILS as "utils.sh"
    participant FRIDA as "frida-server"
    participant PROP as "module.prop"
    
    BOOT->>ROOT: "Boot completed"
    ROOT->>SERVICE: "Execute late_start service"
    SERVICE->>UTILS: "Source utils.sh"
    SERVICE->>UTILS: "wait_for_boot()"
    
    loop "Boot completion check"
        UTILS->>UTILS: "getprop sys.boot_completed"
        alt "Boot not complete"
            UTILS->>UTILS: "sleep 3"
        else "Boot complete"
            UTILS->>SERVICE: "Return"
        end
    end
    
    SERVICE->>FRIDA: "frida-server -D"
    SERVICE->>UTILS: "check_frida_is_up()"
    
    loop "Process verification"
        UTILS->>UTILS: "busybox pgrep frida-server"
        alt "Process found"
            UTILS->>PROP: "Update description (active)"
        else "Process not found"
            UTILS->>UTILS: "sleep 1.5, increment counter"
        end
    end
    
    alt "Timeout reached"
        UTILS->>PROP: "Update description (failed)"
    end
```

Sources: [base/service.sh:9-15](), [base/utils.sh:33-43](), [base/utils.sh:9-31]()

The `wait_for_boot()` function ensures the Frida server only starts after the Android system is fully initialized. It polls the `sys.boot_completed` property with 3-second intervals until the boot process completes.

### Manual Control Interface

The `action.sh` script provides manual control capabilities for users to start or stop the Frida server through root manager interfaces.

```mermaid
flowchart TD
    USER["User action"] --> ACTIONSH["action.sh"]
    ACTIONSH --> DISABLECHECK{"disable file exists?"}
    
    DISABLECHECK -->|Yes| SETDISABLED["Set description: failed"]
    DISABLECHECK -->|No| PROCCHECK["busybox pgrep frida-server"]
    
    PROCCHECK --> RUNNING{"Process running?"}
    RUNNING -->|Yes| KILLPROC["busybox kill -9 $result"]
    RUNNING -->|No| STARTPROC["frida-server -D"]
    
    KILLPROC --> VERIFY["check_frida_is_up(1)"]
    STARTPROC --> VERIFY
    SETDISABLED --> EXIT["exit 0"]
    VERIFY --> UPDATEPROP["Update module.prop"]
```

Sources: [base/action.sh:11-17](), [base/action.sh:19-26](), [base/action.sh:30]()

## State Management System

The module implements file-based state management to provide persistence across reboots and real-time status updates.

### State Tracking Components

| Component | File Path | Purpose | Update Trigger |
|-----------|-----------|---------|----------------|
| Module Status | `module.prop` | User-visible status in root manager | Process state changes |
| Disable State | `disable` | Manual disable flag | User action |
| Service Logs | `logs/service.log` | Boot sequence debugging | Service execution |
| Action Logs | `logs/action.log` | Manual control debugging | User actions |
| Utils Logs | `logs/utils.log` | Utility function debugging | Function calls |

Sources: [base/utils.sh:6](), [base/action.sh:6](), [base/service.sh:6](), [base/action.sh:11](), [base/utils.sh:30]()

### Status Description Updates

The `check_frida_is_up()` function dynamically updates the module description visible in root manager interfaces:

```mermaid
graph LR
    CHECKFUNC["check_frida_is_up()"] --> PGREP["busybox pgrep frida-server"]
    PGREP --> PROCFOUND{"Process found?"}
    
    PROCFOUND -->|Yes| ACTIVEDESC["description=Run frida-server on boot: ✅ (active)"]
    PROCFOUND -->|No| TIMEOUT{"Timeout reached?"}
    
    TIMEOUT -->|Yes| FAILEDDESC["description=Run frida-server on boot: ❌ (failed)"]
    TIMEOUT -->|No| RETRY["Sleep 1.5s, retry"]
    
    ACTIVEDESC --> SEDUPDATE["sed -i update module.prop"]
    FAILEDDESC --> SEDUPDATE
    RETRY --> PGREP
```

Sources: [base/utils.sh:9-31]()

## Integration with Root Frameworks

The module achieves compatibility across multiple root solutions through standardized path management and execution contexts.

### Multi-Root Framework Support

```mermaid
graph TB
    subgraph "Path Configuration"
        PATHVAR["PATH variable"] --> APATCH["/data/adb/ap/bin"]
        PATHVAR --> MAGISK["/data/adb/magisk"]
        PATHVAR --> KSU["/data/adb/ksu/bin"]
    end
    
    subgraph "Execution Contexts"
        LATESTART["late_start service"] --> SERVICESH["service.sh"]
        USERINTERFACE["User interface"] --> ACTIONSH["action.sh"]
        BOTH["Both contexts"] --> UTILSSH["utils.sh"]
    end
    
    subgraph "Framework Detection"
        SERVICESH --> BINPATH["Binary path resolution"]
        ACTIONSH --> BINPATH
        BINPATH --> FRIDAEXEC["frida-server execution"]
        BINPATH --> BUSYBOX["busybox utilities"]
    end
    
    subgraph "Logging System"
        SERVICESH --> SERVICELOG["logs/service.log"]
        ACTIONSH --> ACTIONLOG["logs/action.log"]  
        UTILSSH --> UTILSLOG["logs/utils.log"]
    end
```

Sources: [base/utils.sh:3](), [base/action.sh:3](), [base/service.sh:1-2]()

The `PATH` variable configuration at [base/utils.sh:3]() ensures compatibility with Magisk, KernelSU, and APatch by including all relevant binary directories. This allows the scripts to locate `busybox`, `frida-server`, and other utilities regardless of the root framework in use.

The module operates in two primary execution contexts:
- **Service context**: Automated execution during boot via `service.sh`
- **Action context**: Manual user control via `action.sh`

Both contexts share the utility functions in `utils.sh`, providing consistent behavior and logging across all operations.

---


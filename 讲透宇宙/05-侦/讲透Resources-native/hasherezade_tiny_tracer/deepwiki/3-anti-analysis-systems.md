<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/tiny_tracer · page 3 Anti-Analysis Systems · fetched 2026-11-16 -->

# Anti-Analysis Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AntiDebug.h](AntiDebug.h)
- [EvasionWatch.cpp](EvasionWatch.cpp)
- [EvasionWatch.h](EvasionWatch.h)

</details>



TinyTracer includes comprehensive anti-analysis detection capabilities designed to identify and counteract evasive malware techniques. These systems monitor for anti-debugging tricks, anti-virtual machine detection methods, and other analysis evasion attempts commonly employed by sophisticated malware. The anti-analysis systems operate at the instruction level through Intel PIN's dynamic instrumentation framework, allowing detection of both API-based and low-level assembly techniques.

For detailed information about specific anti-debugging techniques, see [Anti-Debugging Features](#3.1). For anti-virtual machine detection capabilities, see [Anti-VM Detection](#3.2). For the underlying monitoring framework, see [Evasion Monitoring Framework](#3.3).

## System Architecture

The anti-analysis systems are built around a unified `EvasionWatch` framework that provides consistent monitoring and callback mechanisms for different types of evasion techniques.

### Component Overview

```mermaid
graph TB
    subgraph "Anti-Analysis Systems"
        EW["EvasionWatch<br/>Base Framework"]
        AD["AntiDbgWatch<br/>Anti-Debugging Monitor"]
        AV["AntiVmWatch<br/>Anti-VM Monitor"]
    end
    
    subgraph "TinyTracer Core"
        MAIN["TinyTracer.cpp<br/>Main Controller"]
        SETTINGS["Settings System<br/>Configuration"]
        TRACE["TraceLog<br/>Output System"]
    end
    
    subgraph "Intel PIN Framework"
        IMG["Image Callbacks<br/>Function Hooking"]
        INS["Instruction Callbacks<br/>Assembly Monitoring"]
        SYS["Syscall Callbacks<br/>System API Monitoring"]
    end
    
    AD -->|"extends"| EW
    AV -->|"extends"| EW
    
    MAIN -->|"configures"| AD
    MAIN -->|"configures"| AV
    SETTINGS -->|"watch levels"| AD
    SETTINGS -->|"watch levels"| AV
    
    AD -->|"logs to"| TRACE
    AV -->|"logs to"| TRACE
    
    EW -->|"installs"| IMG
    AD -->|"monitors"| INS
    AV -->|"monitors"| INS
    EW -->|"intercepts"| SYS
```

Sources: [EvasionWatch.h:93-110](), [AntiDebug.h:8-16](), [EvasionWatch.cpp:85-125]()

### Detection Categories

```mermaid
graph LR
    subgraph "Anti-Debugging Detection"
        PEB["PEB Flag Access<br/>BeingDebugged"]
        HEAP["Heap Flags<br/>ForceFlags"]
        BRK["Breakpoint Detection<br/>0xCC Comparison"]
        TRAP["Trap Flag<br/>POPF Instruction"]
        API_AD["API Calls<br/>IsDebuggerPresent"]
        INT["Interrupts<br/>INT1, INT3, INT2D"]
    end
    
    subgraph "Anti-VM Detection"
        CPUID["CPUID Instruction<br/>Hypervisor Detection"]
        WMI["WMI Queries<br/>Hardware Information"]
        ACPI["ACPI Table Access<br/>SystemFirmwareTableInformation"]
        API_AV["API Calls<br/>System Information"]
    end
    
    subgraph "Common Framework"
        CALLBACKS["Function Callbacks<br/>Before/After Hooks"]
        LEVELS["t_watch_level<br/>STANDARD/DEEP"]
        LOGGING["Event Logging<br/>Anti-Analysis Labels"]
    end
    
    PEB --> LOGGING
    HEAP --> LOGGING
    BRK --> LOGGING
    TRAP --> LOGGING
    API_AD --> CALLBACKS
    INT --> LOGGING
    
    CPUID --> LOGGING
    WMI --> CALLBACKS
    ACPI --> CALLBACKS
    API_AV --> CALLBACKS
    
    CALLBACKS --> LEVELS
    LEVELS --> LOGGING
```

Sources: [AntiDebug.h:8-16](), [EvasionWatch.h:9-14](), [EvasionWatch.h:74-89]()

## Watch Levels and Configuration

The anti-analysis systems support configurable detection levels defined in the `t_watch_level` enumeration [EvasionWatch.h:9-14](). These levels balance thoroughness against false positive rates.

### Watch Level Definitions

| Level | Value | Description | Usage |
|-------|-------|-------------|-------|
| `WATCH_DISABLED` | 0 | No evasion detection | Performance-critical scenarios |
| `WATCH_STANDARD` | 1 | Common, reliable techniques | Default malware analysis |
| `WATCH_DEEP` | 2 | Additional techniques, may cause false positives | Thorough analysis mode |

Sources: [EvasionWatch.h:9-14](), [EvasionWatch.h:16-23]()

### Function Monitoring Framework

The framework uses the `EvasionFuncInfo` structure [EvasionWatch.h:78-89]() to define targets for monitoring. It allows for capturing arguments before a call and the result after execution.

```mermaid
graph TB
    subgraph "EvasionFuncInfo Structure"
        EFI["EvasionFuncInfo<br/>Function Metadata"]
        DLL["dllName<br/>Target Library"]
        FUNC["funcName<br/>Target Function"]
        PARAMS["paramCount<br/>Argument Count"]
        CBB["callbackBefore<br/>Pre-execution Hook"]
        CBA["callbackAfter<br/>Post-execution Hook"]
        LEVEL["type<br/>t_watch_level"]
    end
    
    subgraph "Callback Execution Flow"
        BEFORE["EvasionWatchBeforeCallBack<br/>Address, TID, Name, Args"]
        STORE["storeData<br/>Save FuncData to Map"]
        EXECUTE["Function Execution<br/>Target API Call"]
        RETRIEVE["retrieveData<br/>Restore FuncData"]
        AFTER["EvasionWatchAfterCallBack<br/>Address, TID, Name, Result"]
    end
    
    EFI --> CBB
    EFI --> CBA
    CBB --> BEFORE
    BEFORE --> STORE
    STORE --> EXECUTE
    EXECUTE --> RETRIEVE
    RETRIEVE --> AFTER
    CBA --> AFTER
```

Sources: [EvasionWatch.h:27-47](), [EvasionWatch.h:51-70](), [EvasionWatch.h:78-89]()

## Integration with Core Systems

The anti-analysis systems integrate with TinyTracer's core instrumentation pipeline through multiple callback mechanisms defined in `AntiDebug.h`.

### Instrumentation Integration Points

| Callback Type | Function in Code | Purpose |
|---------------|------------------|---------|
| Image Loading | `MonitorAntiDbgFunctions(IMG)` | Installs hooks on specific library exports [AntiDebug.h:12]() |
| Instruction | `WatchMemoryAccess` | Monitors access to sensitive structures like PEB [AntiDebug.h:9]() |
| Instruction | `WatchCompareSoftBrk` | Detects checks for software breakpoints (0xCC) [AntiDebug.h:11]() |
| Instruction | `InstrumentFlagsCheck` | Detects manipulation of CPU flags (e.g., Trap Flag) [AntiDebug.h:15]() |
| Syscall | `MonitorSyscallEntry` | Intercepts direct system calls used for evasion [AntiDebug.h:13]() |
| Thread | `WatchThreadStart` | Initializes per-thread evasion tracking [AntiDebug.h:10]() |

Sources: [AntiDebug.h:8-16](), [EvasionWatch.cpp:85-125]()

## Event Logging and Output

Anti-analysis detections are logged with specific labels to distinguish them from standard API traces. The framework utilizes `EvasionWatchBeforeCallBack` [EvasionWatch.h:74]() and `EvasionWatchAfterCallBack` [EvasionWatch.h:76]() to generate these events.

Each detection typically includes:
- **Event Type**: Categorized by `t_watch_level` [EvasionWatch.h:9]().
- **Context**: The `FuncData` structure [EvasionWatch.h:27]() stores arguments (up to 5) to provide context for why a specific call was flagged as evasive.
- **Location**: The `ADDRINT Address` where the evasion attempt was detected.

Sources: [EvasionWatch.h:27-47](), [EvasionWatch.h:51-60](), [EvasionWatch.cpp:6-34]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/tiny_tracer · page 4 Configuration and Settings · fetched 2026-11-16 -->

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Settings.cpp](Settings.cpp)
- [Settings.h](Settings.h)
- [install32_64/TinyTracer.ini](install32_64/TinyTracer.ini)

</details>



This document covers TinyTracer's comprehensive configuration system, which allows users to customize instrumentation behavior, logging options, anti-analysis features, and monitoring parameters. The configuration system is primarily managed through the `Settings` class and INI-based configuration files.

For information about specific function monitoring configuration, see [Function Watch Lists](#4.3). For details about the internal settings architecture, see [Settings System Architecture](#4.1).

## Configuration System Overview

TinyTracer's configuration system provides centralized management of all runtime parameters through the `Settings` class. The system supports INI file-based configuration with key-value pairs, automatic type conversion, and validation.

### Settings Class Architecture

```mermaid
classDiagram
    class Settings {
        +followShellcode: t_shellc_options
        +followChildprocesses: bool
        +traceRDTSC: bool
        +traceSYSCALL: bool
        +antidebug: t_watch_level
        +antivm: t_watch_level
        +syscallsTable: SyscallsTable
        +funcWatch: FuncWatchList
        +excludedFuncs: FuncList~WFuncInfo~
        +stopOffsets: set~StopOffset~
        +loadINI(filename): bool
        +saveINI(filename): bool
        +loadStopOffsetsList(filename, offsetsList): size_t
        +stripComments(str): void
    }
    
    class SyscallsTable {
        -syscallToFuncName: map~int,string~
        +load(file): size_t
        +getName(syscallID): string
        +isSyscallFuncName(name): bool
        +isSyscallDll(dllName): bool
        +convertNameToNt(funcName): string
    }
    
    class StopOffset {
        +rva: ADDRINT
        +times: size_t
        +load(sline, delimiter): bool
    }
    
    class t_shellc_options {
        <<enumeration>>
        SHELLC_DO_NOT_FOLLOW
        SHELLC_FOLLOW_FIRST
        SHELLC_FOLLOW_RECURSIVE
        SHELLC_FOLLOW_ANY
    }
    
    Settings *-- SyscallsTable : "contains"
    Settings *-- StopOffset : "manages set of"
    Settings --> t_shellc_options : "uses"
```

Sources: [Settings.h:145-181](), [Settings.h:23-62](), [Settings.h:66-95](), [Settings.h:11-17]()

### Configuration Loading Flow

```mermaid
flowchart TD
    INI["TinyTracer.ini<br/>Configuration File"] --> LOAD["Settings::loadINI()"]
    LOAD --> PARSE["Parse each line"]
    PARSE --> STRIP["Settings::stripComments()"]
    STRIP --> SPLIT["util::splitList(line, DELIM)"]
    SPLIT --> FILL["fillSettings()"]
    
    FILL --> VALIDATE["Validate parameter"]
    VALIDATE --> CONVERT["Type conversion"]
    CONVERT --> STORE["Store in Settings object"]
    
    SYSCALLS["syscalls.txt"] --> SYSCALL_LOAD["SyscallsTable::load()"]
    OFFSETS["stop_offsets.txt"] --> OFFSET_LOAD["Settings::loadStopOffsetsList()"]
    
    SYSCALL_LOAD --> STORE
    OFFSET_LOAD --> STORE
    
    STORE --> READY["Configuration Ready"]
```

Sources: [Settings.cpp:331-352](), [Settings.cpp:166-228](), [Settings.cpp:273-279](), [Settings.cpp:281-302](), [Settings.cpp:66-90]()

## Configuration Categories

### Shellcode and Process Monitoring

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `followShellcode` | `FOLLOW_SHELLCODES` | `t_shellc_options` | `SHELLC_FOLLOW_FIRST` | Controls shellcode following behavior |
| `followChildprocesses` | `FOLLOW_CHILDPROCESSES` | bool | false | Follow child processes |

The `t_shellc_options` enum provides four levels of shellcode monitoring:
- `SHELLC_DO_NOT_FOLLOW` (0): Trace only the main target module
- `SHELLC_FOLLOW_FIRST` (1): Follow only the first shellcode called from main module  
- `SHELLC_FOLLOW_RECURSIVE` (2): Follow shellcodes called recursively from original shellcode
- `SHELLC_FOLLOW_ANY` (3): Follow any shellcodes

Sources: [Settings.h:185-206](), [Settings.h:11-17](), [Settings.cpp:180-188]()

### Instruction Tracing Options

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `traceRDTSC` | `TRACE_RDTSC` | bool | false | Trace RDTSC instructions |
| `traceINT` | `TRACE_INT` | bool | false | Trace INT instructions |
| `traceSYSCALL` | `TRACE_SYSCALL` | bool | true | Trace syscall instructions |

These options control which instruction types are monitored during execution.

Sources: [Settings.h:207-209](), [Settings.cpp:189-200]()

### Logging Configuration

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `logSectTrans` | `LOG_SECTIONS_TRANSITIONS` | bool | true | Watch transitions between sections |
| `logShelcTrans` | `LOG_SHELLCODES_TRANSITIONS` | bool | true | Watch transitions between shellcodes |
| `shortLogging` | `ENABLE_SHORT_LOGGING` | bool | true | Use short call logging without full DLL path |
| `logIndirect` | `LOG_INDIRECT_CALLS` | bool | false | Log indirect calls |
| `hexdumpSize` | `HEXDUMP_SIZE` | size_t | 8 | Size of memory dumps |
| `logReturn` | `LOG_RETURN_VALUE` | bool | false | Log return values |
| `followArgReturn` | `FOLLOW_ARGS_RETURN` | bool | false | Log changes of args and returns ptr |
| `flushInterval` | `FLUSH_INTERVAL` | long | 1 | Interval for forcing log flush (seconds) |

Sources: [Settings.h:210-228](), [Settings.cpp:201-227](), [Settings.cpp:213-216]()

### Anti-Analysis Features

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `antidebug` | `ANTIDEBUG` | `t_watch_level` | `WATCH_DISABLED` | Anti-debugging detection level |
| `antivm` | `ANTIVM` | `t_watch_level` | `WATCH_DISABLED` | Anti-VM detection level |
| `isHyperVSet` | `EMULATE_HYPERV` | bool | false | Emulate HyperV via CPUID |
| `emulateSingleStep` | `EMULATE_SINGLE_STEP` | bool | true | Emulate single-step exceptions |

The `t_watch_level` enum (defined in `EvasionWatch.h`) controls the intensity of anti-analysis monitoring.

Sources: [Settings.h:220-224](), [Settings.cpp:240-260]()

### Performance and Sleep Configuration

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `hookSleep` | `HOOK_SLEEP` | bool | false | Hook sleep functions |
| `sleepTime` | `SLEEP_TIME` | size_t | 0 | Time passed to hooked sleep (milliseconds) |
| `stopOffsetTime` | `STOP_OFFSET_TIME` | size_t | 30 | Sleep time at stop offsets (seconds) |

Sources: [Settings.h:216-219](), [Settings.cpp:228-238]()

### Disassembly Options

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `disasmCtx` | `DISASM_CTX` | bool | false | Show context in disasm mode |
| `disasmDepth` | `DISASM_DEPTH` | `t_disasm_level` | `DISASM_INNER` | Follow depth for disassembly range |
| `useDebugSym` | `USE_DEBUG_SYMBOLS` | bool | false | Use debug symbols |

Sources: [Settings.h:222-226](), [Settings.cpp:250-270]()

## Configuration File Format

TinyTracer uses a simple INI-style configuration format with key-value pairs separated by equals signs (`=`). Comments are supported using semicolon (`;`) prefixes.

### Example Configuration

The default `TinyTracer.ini` demonstrates the standard structure:

```ini
ENABLE_SHORT_LOGGING=True
FLUSH_INTERVAL=1
USE_DEBUG_SYMBOLS=False
FOLLOW_SHELLCODES=1
FOLLOW_CHILDPROCESSES=False
TRACE_RDTSC=False
TRACE_INT=False
TRACE_SYSCALL=True
LOG_SECTIONS_TRANSITIONS=True
LOG_SHELLCODES_TRANSITIONS=True
LOG_INDIRECT_CALLS=False
HEXDUMP_SIZE=8
HOOK_SLEEP=False
SLEEP_TIME=10
STOP_OFFSET_TIME=30
DISASM_CTX=False
DISASM_DEPTH=3
ANTIDEBUG=0
ANTIVM=0
EMULATE_HYPERV=False
EMULATE_SINGLE_STEP=True
LOG_RETURN_VALUE=False
FOLLOW_ARGS_RETURN=False
PARSE_EXPORTS=False
VOLUME_ID=0
```

Sources: [install32_64/TinyTracer.ini:1-59]()

### Boolean Value Formats

The configuration parser accepts multiple formats for boolean values via `loadBoolean`:
- **True values**: `True`, `on`, `yes`, or any non-zero integer
- **False values**: `False`, `off`, `no`, or `0`

Sources: [Settings.cpp:112-123]()

## Specialized Configuration Components

### Syscalls Table

The `SyscallsTable` class manages mapping between syscall IDs and function names. It supports loading from external files (typically `syscalls.txt`) and automatic name conversion between `Zw` and `Nt` prefixes.

```mermaid
classDiagram
    class SyscallsTable {
        -syscallToFuncName: map~int,string~
        +load(file): size_t
        +getName(syscallID): string
        +isSyscallFuncName(name): bool
        +isSyscallDll(dllName): bool
        +convertNameToNt(funcName): string
    }
    
    note for SyscallsTable "Identifies syscall functions:\n- Names starting with 'Zw'\n- Names starting with 'Nt' + uppercase\n- DLLs: ntdll, win32u"
```

The syscall detection logic identifies function names matching specific patterns and converts `Zw` prefixes to `Nt` for consistency.

Sources: [Settings.h:23-62](), [Settings.cpp:57-90]()

### Stop Offsets

The `StopOffset` structure represents execution breakpoints with optional hit count limits. Stop offsets are loaded from external files and stored as an ordered set in `Settings::stopOffsets`.

```mermaid
classDiagram
    class StopOffset {
        +rva: ADDRINT
        +times: size_t
        +StopOffset(rva, times)
        +load(sline, delimiter): bool
        +operator<(other): bool
    }
    
    note for StopOffset "Format: RVA[,times]\nExample: 0x1000,5\nStops at offset 0x1000 after 5 hits"
```

Stop offsets support comma-separated format with optional hit count specification.

Sources: [Settings.h:66-95](), [Settings.cpp:93-108](), [Settings.cpp:281-302]()

## Integration with TinyTracer Systems

The `Settings` class integrates with multiple TinyTracer subsystems:

```mermaid
flowchart TB
    SETTINGS["Settings Class"] --> FUNCWATCH["FuncWatchList<br/>Function Monitoring"]
    SETTINGS --> EXCLUDES["FuncList&lt;WFuncInfo&gt;<br/>Excluded Functions"]
    SETTINGS --> SYSCALLS["SyscallsTable<br/>Syscall Mapping"]
    SETTINGS --> OFFSETS["StopOffset Set<br/>Execution Breakpoints"]
    
    SETTINGS --> ANTIDEBUG["AntiDebug System"]
    SETTINGS --> ANTIVM["AntiVm System"]
    SETTINGS --> TRACER["TinyTracer Main"]
    SETTINGS --> LOGGING["TraceLog System"]
    
    ANTIDEBUG --> EVASION_WATCH["EvasionWatch<br/>t_watch_level"]
    ANTIVM --> EVASION_WATCH
```

Sources: [Settings.h:231-234](), [Settings.h:8-9]()

---


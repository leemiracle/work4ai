<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/tiny_tracer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FuncWatch.h](FuncWatch.h)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [TinyTracer.cpp](TinyTracer.cpp)

</details>



## Purpose and Scope

TinyTracer is a dynamic binary instrumentation (DBI) tool built on the Intel PIN framework, designed for high-fidelity runtime analysis of Windows and Linux executables. It is primarily utilized for malware analysis and reverse engineering, providing visibility into program behavior without the overhead of a full debugger or the limitations of static analysis.

TinyTracer specializes in monitoring API calls, system calls, instruction execution, and detecting anti-analysis techniques used by evasive malware. It generates structured reports in a `.tag` format, which can be imported into disassemblers like IDA Pro or Ghidra to map dynamic behavior back to static code.

Sources: [README.md:1-19](), [TinyTracer.cpp:1-6]()

## Core Architecture and PIN Integration

TinyTracer operates as a "Pin Tool," a DLL or shared object that is injected into a target process by the PIN engine. The main orchestrator, defined in `TinyTracer.cpp`, coordinates instrumentation through PIN's callback mechanism.

### TinyTracer System Architecture

```mermaid
graph TB
    subgraph PIN_FRAMEWORK["Intel PIN Framework"]
        PIN_ENGINE["PIN Engine"]
        PIN_CALLBACKS["PIN Callbacks"]
    end
    
    subgraph CORE_SYSTEMS["TinyTracer Core Systems"]
        MAIN["TinyTracer.cpp<br/>Main Orchestrator"]
        SETTINGS["Settings m_Settings"]
        TRACELOG["TraceLog traceLog"]
        P_INFO["ProcessInfo pInfo"]
    end
    
    subgraph MONITORING["Monitoring Components"]
        WATCHED_ADDR["isWatchedAddress()"]
        FUNC_WATCH["FuncWatchList<br/>watchedFuncs"]
        DISASM_TRACK["DisasmTraceTracker<br/>g_DisasmTracker"]
    end
    
    subgraph EVASION_SYS["Evasion Systems"]
        ANTIDBG["AntiDebug (Windows)"]
        ANTIVM["AntiVm (Windows)"]
    end
    
    PIN_ENGINE --> PIN_CALLBACKS
    PIN_CALLBACKS --> MAIN
    
    MAIN --> SETTINGS
    MAIN --> TRACELOG
    MAIN --> P_INFO
    MAIN --> WATCHED_ADDR
    MAIN --> FUNC_WATCH
    
    WATCHED_ADDR --> DISASM_TRACK
    MAIN --> ANTIDBG
    MAIN --> ANTIVM
```
Sources: [TinyTracer.cpp:67-72](), [TinyTracer.cpp:130-130](), [TinyTracer.cpp:43-49]()

## Key Capabilities and Monitoring Types

TinyTracer provides comprehensive runtime monitoring across several dimensions of execution:

| Monitoring Category | Specific Capabilities | Code Entity |
|---------------------|----------------------|-------------|
| **API Tracing** | Logs function names and parameters | `_LogFunctionArgs` |
| **Syscall Monitoring** | Tracks inline system calls and IDs | `WSyscallInfo` |
| **Section Transitions** | Detects jumps between PE/ELF sections | `_SaveTransitions` |
| **Shellcode Following** | Tracks execution in non-module memory | `m_tracedShellc` |
| **Disassembly Trace** | Full instruction logging for code regions | `DisasmTraceTracker` |
| **Anti-Analysis** | Evasion of RDTSC, CPUID, and Debug checks | `AntiDebug`, `AntiVm` |

The tool classifies memory regions using the `WatchedType` enumeration to determine the level of instrumentation required:

```mermaid
graph LR
    ADDR["Target Address"] --> CLASSIFY["isWatchedAddress()"]
    
    CLASSIFY --> NOT_WATCHED["WatchedType::NOT_WATCHED"]
    CLASSIFY --> WATCHED_MY["WatchedType::WATCHED_MY_MODULE"]
    CLASSIFY --> WATCHED_SC["WatchedType::WATCHED_SHELLCODE"]
    
    WATCHED_MY --> TRACE["Instrumentation Active"]
    WATCHED_SC --> TRACE
    TRACE --> LOG["TraceLog::logLine"]
```
Sources: [TinyTracer.cpp:190-210](), [TinyTracer.cpp:175-188](), [README.md:11-17]()

## Data Flow and Instrumentation Pipeline

TinyTracer's instrumentation follows a pipeline from raw CPU events to structured logs.

```mermaid
flowchart TD
    subgraph EXECUTION["Process Execution"]
        INSTR["Instruction"]
        IMG["Image Load"]
        SYS["Syscall"]
    end
    
    subgraph INSTRUMENTATION["PIN Instrumentation Pipeline"]
        CB_INSTR["InstrumentInstruction"]
        CB_IMG["ImageLoad"]
        CB_SYS["SyscallCalled"]
    end
    
    subgraph PROCESSING["TinyTracer Logic"]
        WATCH_CHECK["isWatchedAddress()"]
        CACHE_CHECK["DisasmCache::get"]
        ARG_LOG["_LogFunctionArgs"]
    end
    
    subgraph OUTPUT["Logging"]
        TLOG["TraceLog"]
        TAG[".tag File"]
    end
    
    INSTR --> CB_INSTR
    IMG --> CB_IMG
    SYS --> CB_SYS
    
    CB_INSTR --> WATCH_CHECK
    CB_INSTR --> CACHE_CHECK
    CB_IMG --> WATCH_CHECK
    CB_SYS --> ARG_LOG
    
    WATCH_CHECK --> TLOG
    CACHE_CHECK --> TLOG
    ARG_LOG --> TLOG
    TLOG --> TAG
```
Sources: [TinyTracer.cpp:157-157](), [TinyTracer.cpp:77-128](), [README.md:21-39]()

## Configuration and Settings Architecture

TinyTracer uses a global `Settings` object initialized via command-line "Knobs" and `.ini` files.

*   **Global Settings**: Managed by `m_Settings` [TinyTracer.cpp:67]().
*   **Watch Lists**: Managed by `FuncWatchList` for tracking specific APIs [FuncWatch.h:176-181]().
*   **Exclusion Lists**: Managed by `FuncList` to reduce noise [FuncWatch.h:84-115]().

```mermaid
graph TB
    subgraph INPUTS["Configuration Inputs"]
        KNOBS["KNOB Command Line"]
        INI["TinyTracer.ini"]
        WATCH_FILE["params.txt / func.csv"]
    end
    
    subgraph PARSING["Settings Engine"]
        SET_CLASS["Settings Class"]
        FWATCH_CLASS["FuncWatchList"]
    end
    
    KNOBS --> SET_CLASS
    INI --> SET_CLASS
    WATCH_FILE --> FWATCH_CLASS
    
    SET_CLASS --> MAIN_LOGIC["TinyTracer Instrumentation"]
    FWATCH_CLASS --> MAIN_LOGIC
```
Sources: [TinyTracer.cpp:135-152](), [TinyTracer.cpp:55-60]()

## Output Format and Integration

The primary output is the `.tag` file, a semicolon-delimited text file mapping Relative Virtual Addresses (RVA) to events.

**Format:** `RVA;traced event` [README.md:24]()

This format allows TinyTracer to remain lightweight while providing sufficient data for external tools to reconstruct the execution flow. The `TraceLog` class ensures thread-safe writing to this file [TinyTracer.cpp:69]().

## Platform Support

TinyTracer is cross-platform but features Windows-specific enhancements:
*   **Windows**: Full support for API parameter tracing, anti-debug, and anti-VM evasion [TinyTracer.cpp:38-53]().
*   **Linux**: Core tracing and syscall monitoring via `tiny_runner.sh` and Linux-specific syscall tables [README.md:45]().

Sources: [README.md:41-47](), [TinyTracer.cpp:38-41]()

---


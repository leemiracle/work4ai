<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/TitanEngine · page 1 TitanEngine Overview · fetched 2026-11-16 -->

# TitanEngine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/MAINICON.ico](TitanEngine/MAINICON.ico)
- [TitanEngine/TitanEngine.cpp](TitanEngine/TitanEngine.cpp)
- [TitanEngine/TitanEngine.def](TitanEngine/TitanEngine.def)
- [TitanEngine/TitanEngine.rc](TitanEngine/TitanEngine.rc)
- [TitanEngine/TitanEngine.vcxproj](TitanEngine/TitanEngine.vcxproj)
- [TitanEngine/TitanEngine.vcxproj.filters](TitanEngine/TitanEngine.vcxproj.filters)
- [TitanEngine/definitions.h](TitanEngine/definitions.h)

</details>



## Purpose and Scope

TitanEngine is a comprehensive Windows debugging and reverse engineering framework implemented as a dynamic link library (DLL). It provides extensive capabilities for process debugging, PE file analysis and manipulation, code injection, API hooking, and anti-detection techniques. This document provides an architectural overview of the entire TitanEngine system, covering its core structure, major subsystems, and key capabilities.

For specific implementation details of individual subsystems, see the dedicated sections: [Core Architecture](#2), [Debugging System](#3), [Process Manipulation](#4), [PE File Analysis](#5), and [Utilities and Support Systems](#6).

## System Architecture

TitanEngine is structured as a modular Windows DLL that integrates multiple specialized subsystems for debugging and reverse engineering tasks. The system supports both x86 and x64 architectures and provides over 400 exported functions for external applications.

### Core DLL Structure

```mermaid
graph TB
    subgraph "TitanEngine.dll"
        DllMain["DllMain()<br/>(TitanEngine.cpp)"]
        EngineInit["EngineInit()<br/>(Global.Engine)"]
        PublicAPI["Public API Layer<br/>(definitions.h)"]
        
        subgraph "Core Systems"
            Engine["Global.Engine<br/>File Operations & PE Parsing"]
            Debugger["Global.Debugger<br/>Debug State Management"]
            Breakpoints["Global.Breakpoints<br/>BP Management"]
            Threading["Global.Engine.Threading<br/>Synchronization"]
        end
        
        subgraph "Specialized Modules"
            Dumper["TitanEngine.Dumper<br/>Process/Memory Dumping"]
            Importer["TitanEngine.Importer<br/>IAT Reconstruction"]
            Injector["TitanEngine.Injector<br/>DLL Injection"]
            Hider["TitanEngine.Hider<br/>Anti-Detection"]
        end
    end
    
    DllMain --> EngineInit
    DllMain --> Threading
    PublicAPI --> Engine
    PublicAPI --> Debugger
    Engine --> Dumper
    Engine --> Importer
    Debugger --> Breakpoints
    Injector --> Hider
```

**Sources:** [TitanEngine/TitanEngine.cpp:10-27](), [TitanEngine/definitions.h:1-403](), [TitanEngine/TitanEngine.vcxproj:235-297]()

### Function Category Distribution

TitanEngine's extensive API is organized into functional categories, each serving specific reverse engineering and debugging needs:

| Category | Function Count | Key Modules | Primary Purpose |
|----------|----------------|-------------|-----------------|
| PE File Operations | ~80 | `TitanEngine.PE.*`, `TitanEngine.Dumper` | File analysis, section manipulation, overlay handling |
| Debugging & Control | ~60 | `TitanEngine.Debugger.*`, `TitanEngine.Breakpoints` | Process debugging, breakpoint management, execution control |
| Import/Export Management | ~40 | `TitanEngine.Importer`, `TitanEngine.Exporter` | IAT reconstruction, import table analysis |
| Process Manipulation | ~35 | `TitanEngine.Injector`, `TitanEngine.Threader`, `TitanEngine.Hider` | Code injection, thread control, debugger hiding |
| Memory Operations | ~30 | `TitanEngine.Debugger.Memory`, utility functions | Safe memory access, pattern matching, patching |
| File System & Static Analysis | ~25 | `TitanEngine.Static`, `TitanEngine.Realigner` | Static file operations, PE realignment |

**Sources:** [TitanEngine/TitanEngine.def:1-403](), [TitanEngine/definitions.h:10-403]()

## Core Component Integration

The following diagram illustrates how TitanEngine's major components interact during typical debugging and analysis workflows:

```mermaid
sequenceDiagram
    participant Client as "External Application"
    participant API as "TitanEngine Public API"
    participant Engine as "Global.Engine"
    participant Debugger as "Global.Debugger"
    participant DebugLoop as "DebugLoop"
    participant Breakpoints as "Global.Breakpoints"
    participant Memory as "Memory Operations"
    
    Client->>API: InitDebug() / InitDebugEx()
    API->>Engine: EngineInit()
    API->>Debugger: Initialize debug state
    
    Client->>API: SetBPX() / SetAPIBreakPoint()
    API->>Breakpoints: Manage breakpoint
    Breakpoints->>Memory: MemoryWriteSafe() patch
    
    Client->>API: DebugLoop() / DebugLoopEx()
    API->>DebugLoop: Start event processing
    
    loop Debug Event Processing
        DebugLoop->>DebugLoop: WaitForDebugEvent()
        DebugLoop->>Breakpoints: Check breakpoint hit
        DebugLoop->>Client: Trigger callback
        DebugLoop->>DebugLoop: ContinueDebugEvent()
    end
    
    Client->>API: DumpProcess() / DumpModule()
    API->>Memory: MemoryReadSafe()
    API->>Engine: ProcessPEData()
```

**Sources:** [TitanEngine/definitions.h:161-244](), [TitanEngine/TitanEngine.cpp:10-27](), [TitanEngine/TitanEngine.vcxproj:348-350]()

## Key Dependencies and External Libraries

TitanEngine integrates several external libraries to provide comprehensive functionality:

```mermaid
graph LR
    subgraph "TitanEngine Core"
        Core["TitanEngine.dll"]
    end
    
    subgraph "Disassembly"
        DiStorm["distorm_x86.lib<br/>distorm_x64.lib<br/>x86/x64 disassembler"]
    end
    
    subgraph "Import Reconstruction"
        Scylla["scylla_wrapper_x86.lib<br/>scylla_wrapper_x64.lib<br/>IAT rebuilding"]
    end
    
    subgraph "Native APIs"
        NtDll["ntdll_x86.lib<br/>ntdll_x64.lib<br/>Native system calls"]
    end
    
    subgraph "Windows APIs"
        ImageHlp["Imagehlp.lib<br/>PE file support"]
        PsApi["psapi.lib<br/>Process information"]
    end
    
    subgraph "Decompression"
        LZMA["LzmaDec.cpp/LzmaDec.h<br/>LZMA decompression"]
    end
    
    subgraph "Helper Executables"
        LoaderX86["LibraryLoader x32<br/>LOADERX86 resource"]
        LoaderX64["LibraryLoader x64<br/>LOADERX64 resource"]
    end
    
    Core --> DiStorm
    Core --> Scylla
    Core --> NtDll
    Core --> ImageHlp
    Core --> PsApi
    Core --> LZMA
    Core --> LoaderX86
    Core --> LoaderX64
```

**Sources:** [TitanEngine/TitanEngine.vcxproj:115-116](), [TitanEngine/TitanEngine.vcxproj:175-176](), [TitanEngine/TitanEngine.rc:53-54](), [TitanEngine/TitanEngine.vcxproj:267-268]()

## Build Configuration and Target Platforms

TitanEngine supports multiple build configurations optimized for different use cases:

| Configuration | Platform | Toolset | Key Features |
|---------------|----------|---------|--------------|
| Release x32 | Win32 | v141_xp | Full optimization, XP compatibility |
| Debug x32 | Win32 | v141_xp | Debug symbols, XP compatibility |
| Release x64 | x64 | v141_xp | 64-bit optimized, Server 2003 compatibility |
| Debug x64 | x64 | v141_xp | 64-bit debug build |

**Preprocessor Definitions:**
- x32: `WINVER=0x0501`, `_WIN32_WINNT=0x0501`, `NTDDI_VERSION=0x05010000`
- x64: `WINVER=0x0502`, `_WIN32_WINNT=0x0502`, `NTDDI_VERSION=0x05020000`

**Sources:** [TitanEngine/TitanEngine.vcxproj:95-234]()

## System Capabilities Overview

TitanEngine provides a comprehensive suite of capabilities organized into the following major areas:

### Debugging and Process Control
- **Process Debugging**: Full debugging support with `InitDebug()`, `DebugLoop()`, `AttachDebugger()`
- **Breakpoint Management**: Software, hardware, memory, and API breakpoints via `SetBPX()`, `SetMemoryBPX()`, `SetAPIBreakPoint()`
- **Execution Control**: Single stepping, step over/into/out with `StepInto()`, `StepOver()`, `SingleStep()`
- **Context Management**: Full CPU context access including AVX/AVX512 support

### PE File Analysis and Manipulation
- **File Structure Analysis**: Complete PE32/PE64 parsing with `GetPE32Data()`, `SetPE32Data()`
- **Section Management**: Add, delete, resize sections with `AddNewSection()`, `DeleteLastSection()`
- **Import/Export Processing**: IAT reconstruction, export table building
- **File Realignment**: PE file optimization with `RealignPE()`, `FixHeaderCheckSum()`

### Process Manipulation and Injection
- **DLL Injection**: Remote library loading with `RemoteLoadLibrary()`, embedded `LibraryLoader` utilities
- **Code Injection**: Thread creation and code execution via `ThreaderCreateRemoteThread()`, `ThreaderInjectAndExecuteCode()`
- **API Hooking**: Function redirection with `HooksInsertNewRedirection()`, `HooksInsertNewIATRedirection()`
- **Anti-Detection**: Debugger hiding through `HideDebugger()`, PEB/TEB manipulation

### Memory and Pattern Operations
- **Safe Memory Access**: `MemoryReadSafe()`, `MemoryWriteSafe()` with proper error handling
- **Pattern Matching**: `Find()`, `MatchPattern()` for signature scanning
- **Memory Patching**: `Patch()`, `Replace()`, `Fill()` for runtime modification

**Sources:** [TitanEngine/definitions.h:10-403](), [TitanEngine/TitanEngine.def:1-403]()

This architectural overview establishes the foundation for understanding TitanEngine's comprehensive reverse engineering and debugging capabilities. The modular design enables efficient development and maintenance while providing a rich API for external applications requiring advanced Windows process analysis and manipulation capabilities.

---


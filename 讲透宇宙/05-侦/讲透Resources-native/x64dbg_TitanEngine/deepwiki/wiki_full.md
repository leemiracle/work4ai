# Page: TitanEngine Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.cpp](TitanEngine/Global.Engine.cpp)
- [TitanEngine/Global.Engine.h](TitanEngine/Global.Engine.h)
- [TitanEngine/TitanEngine.Engine.cpp](TitanEngine/TitanEngine.Engine.cpp)
- [TitanEngine/TitanEngine.cpp](TitanEngine/TitanEngine.cpp)
- [TitanEngine/TitanEngine.vcxproj](TitanEngine/TitanEngine.vcxproj)
- [TitanEngine/TitanEngine.vcxproj.filters](TitanEngine/TitanEngine.vcxproj.filters)

</details>



This document explains the fundamental structure of TitanEngine, including DLL initialization, core engine systems, and the public API design. It covers how the various subsystems are organized and initialized within the main DLL framework.

For detailed information about specific debugging capabilities, see [Debugging System](#3). For PE file analysis features, see [PE File Analysis](#5). For process manipulation techniques, see [Process Manipulation](#4).

## DLL Foundation and Initialization

TitanEngine is implemented as a Windows Dynamic Link Library (DLL) with a well-defined initialization sequence. The core architecture centers around the `DllMain` entry point and the global engine initialization system.

### DLL Entry Point and Global State

The DLL initialization follows the standard Windows DLL pattern with additional TitanEngine-specific setup:

```mermaid
flowchart TD
    DllMain["DllMain<br/>TitanEngine.cpp:10"]
    ProcessAttach["DLL_PROCESS_ATTACH"]
    EngineHandle["engineHandle = hinstDLL<br/>line 15"]
    CriticalSection["InitializeCriticalSection<br/>engineStepActiveCr<br/>line 16"]
    EngineInit["EngineInit()<br/>line 17"]
    HashInit["HashInit()<br/>Global.Engine.cpp:36"]
    ProcessDetach["DLL_PROCESS_DETACH"]
    Cleanup["CriticalSectionLocker::Deinitialize()<br/>line 23"]
    
    DllMain --> ProcessAttach
    DllMain --> ProcessDetach
    ProcessAttach --> EngineHandle
    EngineHandle --> CriticalSection
    CriticalSection --> EngineInit
    EngineInit --> HashInit
    ProcessDetach --> Cleanup
```

The initialization establishes several critical global components:
- `engineHandle` stores the DLL instance handle for resource access
- `engineStepActiveCr` critical section manages thread synchronization
- `EngineInit()` triggers subsystem initialization including hash table setup

Sources: [TitanEngine/TitanEngine.cpp:10-27](), [TitanEngine/Global.Engine.cpp:34-37]()

### Engine Configuration System

TitanEngine maintains extensive configuration through global boolean flags that control various engine behaviors:

| Configuration Flag | Purpose | Default Value |
|-------------------|---------|---------------|
| `engineCheckForwarders` | Enable DLL forwarder resolution | `true` |
| `engineAlowModuleLoading` | Allow dynamic module loading | `false` |
| `engineBackupForCriticalFunctions` | Backup critical function code | `true` |
| `enginePassAllExceptions` | Pass all exceptions to debuggee | `true` |
| `engineAutoHideFromDebugger` | Automatically hide debugger presence | `false` |
| `engineEnableDebugPrivilege` | Enable debug privilege | `false` |
| `engineSafeStep` | Use safe stepping mode | `true` |

These flags are managed through the `SetEngineVariable()` API and affect the behavior of all engine subsystems.

Sources: [TitanEngine/Global.Engine.cpp:9-22](), [TitanEngine/TitanEngine.Engine.cpp:10-58]()

## Core Engine Subsystems

The core engine implements several fundamental subsystems that provide the foundation for all TitanEngine operations.

### File System Operations

The engine provides comprehensive file system abstraction with both ANSI and Unicode support:

```mermaid
graph TB
    FileOps["File Operations"]
    
    subgraph "Basic Operations"
        EngineFileExists["EngineFileExists()<br/>Basic file existence check"]
        EngineCreatePath["EngineCreatePathForFile()<br/>Directory creation"]
        EngineCreatePathW["EngineCreatePathForFileW()<br/>Unicode directory creation"]
    end
    
    subgraph "Dependency Management"
        IsDependencyPresent["EngineIsDependencyPresent()<br/>Check DLL dependencies"]
        IsDependencyPresentW["EngineIsDependencyPresentW()<br/>Unicode dependency check"]
        GetDependencyLocation["EngineGetDependencyLocation()<br/>Locate dependency files"]
    end
    
    subgraph "Resource Handling"
        ExtractResource["EngineExtractResource()<br/>Extract embedded resources"]
        ExtractFileName["EngineExtractFileNameW()<br/>Parse file names"]
    end
    
    FileOps --> EngineFileExists
    FileOps --> EngineCreatePath
    FileOps --> EngineCreatePathW
    FileOps --> IsDependencyPresent
    FileOps --> IsDependencyPresentW
    FileOps --> GetDependencyLocation
    FileOps --> ExtractResource
    FileOps --> ExtractFileName
```

The dependency management system searches multiple locations for required DLLs:
1. Specified folder path
2. Current directory
3. System32 directory  
4. Windows directory
5. Same directory as the dependent file

Sources: [TitanEngine/Global.Engine.cpp:76-591](), [TitanEngine/Global.Engine.h:30-44]()

### Memory and Validation Operations

The engine implements sophisticated memory validation and string detection capabilities:

```mermaid
flowchart LR
    MemOps["Memory Operations"]
    
    subgraph "Validation"
        IsValidPtr["EngineIsValidReadPtrEx()<br/>Validate memory regions"]
        ValidateHeader["EngineValidateHeader()<br/>PE header validation"]
        ValidateResource["EngineValidateResource()<br/>Resource validation"]
    end
    
    subgraph "String Detection"
        IsMemString["EngineIsPointedMemoryString()<br/>Detect ASCII strings"]
        StringLength["EnginePointedMemoryStringLength()<br/>Calculate string length"]
        CompareResource["EngineCompareResourceString()<br/>Resource string comparison"]
    end
    
    subgraph "Hashing"
        HashString["EngineHashString()<br/>String hashing"]
        HashMemory["EngineHashMemory()<br/>Memory block hashing"]
    end
    
    MemOps --> IsValidPtr
    MemOps --> ValidateHeader
    MemOps --> ValidateResource
    MemOps --> IsMemString
    MemOps --> StringLength
    MemOps --> CompareResource
    MemOps --> HashString
    MemOps --> HashMemory
```

The memory validation system uses `VirtualQuery` to check memory protection and commitment status, ensuring safe memory access patterns throughout the engine.

Sources: [TitanEngine/Global.Engine.cpp:169-266](), [TitanEngine/Global.Engine.cpp:723-775]()

### PE File Processing Core

The engine provides comprehensive PE file manipulation capabilities through several key functions:

```mermaid
graph TB
    PECore["PE Processing Core"]
    
    subgraph "File Loading"
        SimulateNtLoader["EngineSimulateNtLoader()<br/>Simulate NT loader behavior"]
        SimulateDllLoader["EngineSimulateDllLoader()<br/>Simulate DLL loading"]
        GrabDataFromFile["EngineGrabDataFromMappedFile()<br/>Extract file data"]
    end
    
    subgraph "Analysis"
        EstimateRVA["EngineEstimateNewSectionRVA()<br/>Calculate section RVAs"]
        ExtractForwarder["EngineExtractForwarderData()<br/>Parse API forwarders"]
        GetProcAddress["EngineGetProcAddress()<br/>Resolve API addresses"]
    end
    
    subgraph "Validation"
        ValidateHeader["EngineValidateHeader()<br/>PE header validation"]
        CheckAlignment["EngineCheckStructAlignment()<br/>Structure alignment check"]
    end
    
    PECore --> SimulateNtLoader
    PECore --> SimulateDllLoader
    PECore --> GrabDataFromFile
    PECore --> EstimateRVA
    PECore --> ExtractForwarder
    PECore --> GetProcAddress
    PECore --> ValidateHeader
    PECore --> CheckAlignment
```

The PE processing system supports both 32-bit and 64-bit PE files, with automatic detection based on the `OptionalHeader.Magic` field (0x10B for PE32, 0x20B for PE32+).

Sources: [TitanEngine/Global.Engine.cpp:283-952](), [TitanEngine/Global.Engine.h:49-56]()

## Public API Architecture

TitanEngine exposes its functionality through a carefully designed public API that provides both simplicity and comprehensive access to internal capabilities.

### API Export Structure

The public API is organized into several functional categories, each with consistent naming conventions:

```mermaid
graph LR
    PublicAPI["TitanEngine Public API"]
    
    subgraph "Engine Control"
        SetEngineVariable["SetEngineVariable()<br/>Configure engine behavior"]
        CheckStructAlignment["EngineCheckStructAlignment()<br/>Validate structures"]
    end
    
    subgraph "Dependency Management"
        CreateMissingDeps["EngineCreateMissingDependencies()<br/>Generate stub DLLs"]
        CreateMissingDepsW["EngineCreateMissingDependenciesW()<br/>Unicode version"]
        DeleteCreatedDeps["EngineDeleteCreatedDependencies()<br/>Cleanup generated files"]
        FakeMissingDeps["EngineFakeMissingDependencies()<br/>Hook DLL loading"]
    end
    
    subgraph "Unpacker GUI"
        CreateUnpackerWindow["EngineCreateUnpackerWindow()<br/>Create unpacker interface"]
        AddUnpackerLog["EngineAddUnpackerWindowLogMessage()<br/>Add log messages"]
    end
    
    PublicAPI --> SetEngineVariable
    PublicAPI --> CheckStructAlignment
    PublicAPI --> CreateMissingDeps
    PublicAPI --> CreateMissingDepsW
    PublicAPI --> DeleteCreatedDeps
    PublicAPI --> FakeMissingDeps
    PublicAPI --> CreateUnpackerWindow
    PublicAPI --> AddUnpackerLog
```

All public API functions use the `__declspec(dllexport)` decorator and follow the `TITCALL` calling convention for consistent external interface.

Sources: [TitanEngine/TitanEngine.Engine.cpp:10-372]()

### Dependency Creation System

One of the most sophisticated API features is the automatic dependency creation system, which generates stub DLLs for missing dependencies:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "EngineCreateMissingDependencies"
    participant FileMap as "File Mapping"
    participant Exporter as "Export Generator"
    participant Resource as "Resource System"
    
    Client->>API: "Call with PE file and output folder"
    API->>FileMap: "MapFileExW() - Map PE file"
    FileMap-->>API: "Return file mapping"
    
    loop "For each import descriptor"
        API->>API: "Parse import table"
        API->>API: "Check if DLL exists"
        alt "DLL missing"
            API->>Resource: "EngineExtractResource(MODULEx86/x64)"
            Resource-->>API: "Extract stub DLL template"
            API->>Exporter: "ExporterInit() - Initialize export builder"
            
            loop "For each imported function"
                API->>Exporter: "ExporterAddNewExport() or ExporterAddNewOrdinalExport()"
            end
            
            API->>Exporter: "ExporterBuildExportTableExW() - Generate DLL"
        end
    end
    
    API-->>Client: "Return success/failure"
```

This system automatically creates functioning stub DLLs that export all the required functions, enabling analysis of packed or obfuscated executables that have missing dependencies.

Sources: [TitanEngine/TitanEngine.Engine.cpp:78-255]()

### Structure Validation Framework

The API includes a comprehensive structure validation system that ensures binary compatibility across different compilation environments:

| Structure Type | Validation Function | Purpose |
|---------------|-------------------|---------|
| `UE_STRUCT_PE32STRUCT` | `sizeof(PE32Struct)` | PE32 file structure |
| `UE_STRUCT_PE64STRUCT` | `sizeof(PE64Struct)` | PE64 file structure |
| `UE_STRUCT_TITAN_ENGINE_CONTEXT` | `sizeof(TITAN_ENGINE_CONTEXT_t)` | CPU context structure |
| `UE_STRUCT_THREAD_ITEM_DATA` | `sizeof(THREAD_ITEM_DATA)` | Thread information |
| `UE_STRUCT_HOOK_ENTRY` | `sizeof(HOOK_ENTRY)` | API hook data |

This validation system prevents crashes and data corruption when the engine is used with different compilers or compilation settings.

Sources: [TitanEngine/TitanEngine.Engine.cpp:335-372]()

## System Integration and Dependencies

TitanEngine integrates with several external libraries and Windows APIs to provide its comprehensive functionality.

### External Dependencies

```mermaid
graph TB
    TitanEngine["TitanEngine.dll"]
    
    subgraph "Disassembly"
        distorm["distorm_x86.lib / distorm_x64.lib<br/>Instruction disassembly"]
    end
    
    subgraph "Import Reconstruction"
        scylla["scylla_wrapper_x86.lib / scylla_wrapper_x64.lib<br/>Import table fixing"]
    end
    
    subgraph "Windows APIs"
        ntdll["ntdll_x86.lib / ntdll_x64.lib<br/>Native API access"]
        imagehlp["Imagehlp.lib<br/>PE file support"]
        psapi["psapi.lib<br/>Process information"]
    end
    
    subgraph "Resources"
        LibraryLoader["LibraryLoader.exe<br/>x32/x64 variants<br/>DLL injection helper"]
        ModuleTemplates["MODULEx86 / MODULEx64<br/>Stub DLL templates"]
    end
    
    TitanEngine --> distorm
    TitanEngine --> scylla
    TitanEngine --> ntdll
    TitanEngine --> imagehlp
    TitanEngine --> psapi
    TitanEngine --> LibraryLoader
    TitanEngine --> ModuleTemplates
```

The build system automatically selects the appropriate architecture-specific libraries based on the target platform (x86 or x64).

Sources: [TitanEngine/TitanEngine.vcxproj:115-176](), [TitanEngine/TitanEngine.vcxproj:214-230]()

### Critical Section Management

The engine implements a sophisticated critical section management system through the `CriticalSectionLocker` class:

```mermaid
flowchart TD
    CSManager["Critical Section Management"]
    
    subgraph "Initialization"
        DllAttach["DLL_PROCESS_ATTACH"]
        InitCS["InitializeCriticalSection<br/>engineStepActiveCr"]
    end
    
    subgraph "Runtime"
        CSLocker["CriticalSectionLocker<br/>Automatic RAII locking"]
        EngineStepActive["engineStepActiveCr<br/>Step synchronization"]
    end
    
    subgraph "Cleanup"
        DllDetach["DLL_PROCESS_DETACH"]
        Deinitialize["CriticalSectionLocker::Deinitialize<br/>Delete all critical sections"]
    end
    
    DllAttach --> InitCS
    InitCS --> CSLocker
    CSLocker --> EngineStepActive
    DllDetach --> Deinitialize
```

This system ensures thread-safe operation across all engine subsystems, particularly important for debugging operations that may involve multiple threads.

Sources: [TitanEngine/TitanEngine.cpp:16-24](), [TitanEngine/Global.Engine.Threading.h]()

---

# Page: DLL Structure and Initialization

# DLL Structure and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/TitanEngine.cpp](TitanEngine/TitanEngine.cpp)
- [TitanEngine/TitanEngine.vcxproj](TitanEngine/TitanEngine.vcxproj)
- [TitanEngine/TitanEngine.vcxproj.filters](TitanEngine/TitanEngine.vcxproj.filters)

</details>



This document covers the fundamental DLL structure of TitanEngine, including the entry point mechanism, core engine initialization sequence, and the global subsystem architecture that forms the foundation of the debugging framework.

For information about the specific core engine functions and file operations, see [Core Engine Functions](#2.2). For details about the exported public API, see [Public API and SDK](#2.3).

## DLL Entry Point and Lifecycle

TitanEngine is structured as a Windows Dynamic Link Library (DLL) with a standard `DllMain` entry point that manages the library's lifecycle. The entry point handles process attachment, thread management, and cleanup operations.

### DLL Lifecycle Flow

```mermaid
flowchart TD
    A[DLL_PROCESS_ATTACH] --> B["Set engineHandle"]
    B --> C["InitializeCriticalSection(&engineStepActiveCr)"]
    C --> D["EngineInit()"]
    D --> E["Library Ready"]
    
    F[DLL_THREAD_ATTACH] --> G["No Action"]
    H[DLL_THREAD_DETACH] --> I["No Action"]
    
    J[DLL_PROCESS_DETACH] --> K["CriticalSectionLocker::Deinitialize()"]
    K --> L["Library Unloaded"]
    
    E --> M["Runtime Operation"]
    M --> J
```

The `DllMain` function in [TitanEngine/TitanEngine.cpp:10-27]() implements the standard DLL entry point pattern:

- **DLL_PROCESS_ATTACH**: Stores the DLL instance handle in `engineHandle`, initializes the `engineStepActiveCr` critical section, and calls `EngineInit()`
- **DLL_THREAD_ATTACH/DETACH**: No operations performed (contains a documented bug from 2010)
- **DLL_PROCESS_DETACH**: Performs cleanup by calling `CriticalSectionLocker::Deinitialize()`

Sources: [TitanEngine/TitanEngine.cpp:10-27]()

## Global Variable Initialization

The DLL initialization establishes several global variables that serve as the foundation for the engine's operation:

| Variable | Purpose | Initialized During |
|----------|---------|-------------------|
| `engineHandle` | Stores DLL instance handle | DLL_PROCESS_ATTACH |
| `engineStepActiveCr` | Critical section for step operations | DLL_PROCESS_ATTACH |

Sources: [TitanEngine/TitanEngine.cpp:15-16]()

## Core Engine Initialization

The `EngineInit()` function is called during DLL attachment to initialize the core engine subsystems. This function is defined in the Global.Engine module and sets up the fundamental infrastructure required for debugging operations.

### Engine Initialization Sequence

```mermaid
sequenceDiagram
    participant DllMain as "DllMain"
    participant Engine as "EngineInit()"
    participant Threading as "Global.Engine.Threading"
    participant Garbage as "Global.Garbage"
    participant Debugger as "Global.Debugger"
    participant Injector as "Global.Injector"
    
    DllMain->>Engine: "EngineInit()"
    Engine->>Threading: "Initialize Threading System"
    Engine->>Garbage: "Initialize Resource Management"
    Engine->>Debugger: "Initialize Debug State"
    Engine->>Injector: "Initialize Injection System"
    Engine-->>DllMain: "Initialization Complete"
```

Sources: [TitanEngine/TitanEngine.cpp:17](), [TitanEngine/TitanEngine.cpp:3-7]()

## Global Subsystem Architecture

TitanEngine employs a modular architecture with distinct global subsystems, each responsible for specific functionality areas. These subsystems are initialized during the engine startup and remain active throughout the DLL's lifetime.

### Subsystem Organization

```mermaid
graph TB
    subgraph "Core Infrastructure"
        A["Global.Engine"] --> B["File Operations & PE Parsing"]
        A --> C["Memory Management"]
        A --> D["API Resolution"]
    end
    
    subgraph "Debugging Systems"
        E["Global.Debugger"] --> F["Debug State Management"]
        E --> G["Process Control"]
        H["Global.Breakpoints"] --> I["Breakpoint Management"]
    end
    
    subgraph "Process Manipulation"
        J["Global.Injector"] --> K["DLL Injection"]
        L["Global.Engine.Hook"] --> M["API Hooking"]
        N["Global.Engine.Hider"] --> O["Anti-Detection"]
    end
    
    subgraph "Utilities"
        P["Global.Engine.Threading"] --> Q["Critical Section Management"]
        R["Global.Garbage"] --> S["Resource Cleanup"]
        T["Global.Helper"] --> U["Utility Functions"]
    end
    
    A --> E
    E --> J
    J --> L
    P --> H
    R --> A
```

### Key Global Modules

| Module | Header File | Primary Responsibility |
|--------|-------------|----------------------|
| `Global.Engine` | Global.Engine.h | Core engine functionality, file operations |
| `Global.Debugger` | Global.Debugger.h | Debug session management |
| `Global.Breakpoints` | Global.Breakpoints.h | Breakpoint system implementation |
| `Global.Injector` | Global.Injector.h | DLL injection mechanisms |
| `Global.Engine.Threading` | Global.Engine.Threading.h | Thread synchronization |
| `Global.Garbage` | Global.Garbage.h | Resource management and cleanup |
| `Global.Engine.Hider` | Global.Engine.Hider.h | Debugger detection avoidance |

Sources: [TitanEngine/TitanEngine.cpp:3-7](), [TitanEngine/TitanEngine.vcxproj:304-322]()

## Build Configuration

TitanEngine is configured as a Dynamic Library project supporting both x86 and x64 architectures with specific compiler and linker settings optimized for debugging and reverse engineering tasks.

### Architecture Support

```mermaid
graph LR
    subgraph "Build Configurations"
        A["Debug|Win32"] --> B["32-bit Debug Build"]
        C["Release|Win32"] --> D["32-bit Release Build"]
        E["Debug|x64"] --> F["64-bit Debug Build"]
        G["Release|x64"] --> H["64-bit Release Build"]
    end
    
    subgraph "Output Structure"
        B --> I["Debug/x32/TitanEngine.dll"]
        D --> J["Release/x32/TitanEngine.dll"]
        F --> K["Debug/x64/TitanEngine.dll"]
        H --> L["Release/x64/TitanEngine.dll"]
    end
```

### Key Build Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| ConfigurationType | DynamicLibrary | Builds as DLL |
| CharacterSet | Unicode | Unicode string support |
| PlatformToolset | v141_xp | Windows XP compatibility |
| WholeProgramOptimization | true | Link-time optimization |
| RuntimeLibrary | MultiThreaded | Static runtime linking |

Sources: [TitanEngine/TitanEngine.vcxproj:28-51](), [TitanEngine/TitanEngine.vcxproj:95-114]()

## Dependencies and External Libraries

TitanEngine integrates with several external libraries to provide comprehensive debugging and analysis capabilities. The dependency management is handled through the build system with architecture-specific library linking.

### Library Dependencies

```mermaid
graph TD
    subgraph "TitanEngine Core"
        A["TitanEngine.dll"]
    end
    
    subgraph "System Libraries"
        B["ntdll_x86.lib / ntdll_x64.lib"]
        C["Imagehlp.lib"]
        D["psapi.lib"]
    end
    
    subgraph "Third-Party Libraries"
        E["distorm_x86.lib / distorm_x64.lib"]
        F["scylla_wrapper_x86.lib / scylla_wrapper_x64.lib"]
    end
    
    subgraph "External Resources"
        G["LibraryLoader.exe (x32/x64)"]
        H["manifest.xml"]
        I["TitanEngine.def"]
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

### Architecture-Specific Linking

| Architecture | Native API | Disassembler | Import Reconstruction |
|-------------|------------|--------------|---------------------|
| x86 | ntdll_x86.lib | distorm_x86.lib | scylla_wrapper_x86.lib |
| x64 | ntdll_x64.lib | distorm_x64.lib | scylla_wrapper_x64.lib |

The module definition file `TitanEngine.def` controls the exported functions, while `manifest.xml` provides application compatibility settings.

Sources: [TitanEngine/TitanEngine.vcxproj:116-117](), [TitanEngine/TitanEngine.vcxproj:175-176](), [TitanEngine/TitanEngine.vcxproj:336-337]()

## Resource Management and Cleanup

The DLL implements proper resource management through the `CriticalSectionLocker` system and garbage collection mechanisms. During process detach, all critical sections are properly cleaned up to prevent resource leaks.

The cleanup sequence ensures that:
- All critical sections are deleted via `CriticalSectionLocker::Deinitialize()`
- Global resources are properly released
- Memory allocations are freed through the garbage collection system

Sources: [TitanEngine/TitanEngine.cpp:23]()

---

# Page: Core Engine Functions

# Core Engine Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.cpp](TitanEngine/Global.Engine.cpp)
- [TitanEngine/Global.Engine.h](TitanEngine/Global.Engine.h)
- [TitanEngine/TitanEngine.Engine.cpp](TitanEngine/TitanEngine.Engine.cpp)

</details>



The Core Engine Functions form the foundational layer of TitanEngine's PE analysis and debugging capabilities. This module provides essential services including file operations, PE header validation, dependency management, API resolution, and module simulation. These functions support both the debugging system and PE analysis tools by offering low-level utilities for working with Windows executables and their runtime dependencies.

For information about the public API that exposes these functions, see [Public API and SDK](#2.3). For details about how these functions integrate with the debugging system, see [Debugging System](#3).

## Engine Configuration System

The core engine maintains a set of global configuration variables that control various aspects of TitanEngine's behavior. These settings are managed through the `SetEngineVariable` function and affect operations across multiple subsystems.

| Configuration Variable | Purpose | Default Value |
|----------------------|---------|---------------|
| `engineCheckForwarders` | Enable automatic forwarder resolution | `true` |
| `engineAlowModuleLoading` | Allow loading modules into current process | `false` |
| `engineBackupForCriticalFunctions` | Create backups before patching critical functions | `true` |
| `enginePassAllExceptions` | Pass all exceptions to debuggee | `true` |
| `engineEnableDebugPrivilege` | Enable debug privilege for process access | `false` |
| `engineSafeAttach` | Use safer process attachment methods | `false` |
| `engineDisableAslr` | Disable ASLR for debugged processes | `false` |

```mermaid
graph TB
    SetEngineVariable["SetEngineVariable()"] --> ConfigVars["Global Configuration Variables"]
    ConfigVars --> CheckForwarders["engineCheckForwarders"]
    ConfigVars --> ModuleLoading["engineAlowModuleLoading"] 
    ConfigVars --> BackupFunctions["engineBackupForCriticalFunctions"]
    ConfigVars --> PassExceptions["enginePassAllExceptions"]
    ConfigVars --> DebugPrivilege["engineEnableDebugPrivilege"]
    ConfigVars --> SafeAttach["engineSafeAttach"]
    ConfigVars --> DisableAslr["engineDisableAslr"]
    
    CheckForwarders --> APIResolution["API Resolution System"]
    ModuleLoading --> ModuleSimulation["Module Simulation"]
    BackupFunctions --> BreakpointSystem["Breakpoint System"]
    PassExceptions --> DebugLoop["Debug Event Loop"]
```

**Engine Configuration Flow**

Sources: [TitanEngine/Global.Engine.cpp:9-22](), [TitanEngine/TitanEngine.Engine.cpp:10-58](), [TitanEngine/Global.Engine.h:13-25]()

## File Operations and Path Management

The engine provides comprehensive file system utilities for managing paths, validating file existence, and creating directory structures. These functions handle both ANSI and Unicode string formats to ensure compatibility across different Windows versions.

### Core File Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `EngineFileExists` | Check file existence | Thread-safe file handle validation |
| `EngineCreatePathForFile` | Create directory structure | Recursive directory creation |
| `EngineExtractFileNameW` | Extract filename from path | Unicode-aware path parsing |
| `EngineExtractResource` | Extract embedded resources | Binary resource extraction to file |

```mermaid
graph LR
    FileOps["File Operations"]
    FileOps --> Exists["EngineFileExists()"]
    FileOps --> CreatePath["EngineCreatePathForFile()"]
    FileOps --> ExtractName["EngineExtractFileNameW()"]
    FileOps --> ExtractRes["EngineExtractResource()"]
    
    Exists --> HandleValidation["File Handle Validation"]
    CreatePath --> RecursiveCreation["Recursive Directory Creation"]
    ExtractName --> PathParsing["Unicode Path Parsing"]
    ExtractRes --> ResourceExtraction["Binary Resource Extraction"]
    
    HandleValidation --> FileSystem["Windows File System"]
    RecursiveCreation --> FileSystem
    PathParsing --> FileSystem
    ResourceExtraction --> EngineHandle["engineHandle"]
```

**File Operations Architecture**

Sources: [TitanEngine/Global.Engine.cpp:76-167](), [TitanEngine/Global.Engine.cpp:406-438](), [TitanEngine/Global.Engine.h:30-40]()

## PE File Analysis and Validation

The engine includes sophisticated PE file parsing and validation capabilities that work with both memory-mapped files and process memory. The validation system ensures PE headers are properly structured before attempting analysis operations.

### PE Header Validation System

The `EngineValidateHeader` function performs comprehensive validation of DOS and NT headers for both file-based and process-based PE analysis:

```mermaid
flowchart TD
    ValidateHeader["EngineValidateHeader()"] --> IsFile{"IsFile Parameter"}
    IsFile -->|true| FileValidation["File-based Validation"]
    IsFile -->|false| ProcessValidation["Process-based Validation"]
    
    FileValidation --> CheckDOS["Validate DOS Header"]
    ProcessValidation --> GetModuleInfo["GetModuleInformation()"]
    
    CheckDOS --> DOSMagic["Check e_magic == IMAGE_DOS_SIGNATURE"]
    GetModuleInfo --> CheckDOS
    
    DOSMagic --> CheckLfanew["Validate e_lfanew bounds"]
    CheckLfanew --> NTHeader["Access NT Header"]
    NTHeader --> NTSignature["Check Signature == IMAGE_NT_SIGNATURE"]
    
    NTSignature --> Valid["Return true"]
    CheckDOS -->|Invalid| Invalid["Return false"]
    CheckLfanew -->|Invalid| Invalid
    NTSignature -->|Invalid| Invalid
```

**PE Header Validation Flow**

### Section RVA Estimation

The `EngineEstimateNewSectionRVA` function calculates optimal placement for new PE sections by analyzing existing section layout and alignment requirements:

Sources: [TitanEngine/Global.Engine.cpp:777-841](), [TitanEngine/Global.Engine.cpp:283-352](), [TitanEngine/Global.Engine.h:37](), [TitanEngine/Global.Engine.h:49]()

## Module Simulation and Loading

TitanEngine implements sophisticated module simulation capabilities that allow analysis of PE files without actually loading them into the current process. This is critical for malware analysis and reverse engineering scenarios.

### NT Loader Simulation

The `EngineSimulateNtLoader` functions recreate the Windows loader behavior by mapping PE sections according to their virtual addresses:

```mermaid
graph TB
    SimulateLoader["EngineSimulateNtLoaderW()"] --> MapFile["MapFileExW()"]
    MapFile --> ValidateHeader["EngineValidateHeader()"]
    ValidateHeader --> CheckArch{"Check PE Architecture"}
    
    CheckArch -->|PE32| Process32["Process 32-bit PE"]
    CheckArch -->|PE64| Process64["Process 64-bit PE"]
    CheckArch -->|Invalid| Cleanup["Cleanup and Return NULL"]
    
    Process32 --> Allocate32["VirtualAlloc(SizeOfImage)"]
    Process64 --> Allocate64["VirtualAlloc(SizeOfImage)"]
    
    Allocate32 --> CopyHeaders32["Copy PE Headers"]
    Allocate64 --> CopyHeaders64["Copy PE Headers"]
    
    CopyHeaders32 --> MapSections32["Map All Sections to VirtualAddress"]
    CopyHeaders64 --> MapSections64["Map All Sections to VirtualAddress"]
    
    MapSections32 --> Return32["Return Allocated Memory"]
    MapSections64 --> Return64["Return Allocated Memory"]
```

**NT Loader Simulation Process**

### DLL Simulation with Export Processing

The `EngineSimulateDllLoader` functions provide more advanced simulation by processing export tables and adjusting addresses for analysis:

Sources: [TitanEngine/Global.Engine.cpp:843-952](), [TitanEngine/Global.Engine.cpp:954-1127](), [TitanEngine/Global.Engine.h:50-53]()

## Dependency Management System

The dependency management system handles the complex task of locating and validating DLL dependencies across multiple search paths, following Windows DLL loading semantics.

### Dependency Resolution Algorithm

```mermaid
flowchart TD
    CheckDep["EngineIsDependencyPresentW()"] --> SpecificFolder{"szPresentInFolder != NULL"}
    SpecificFolder -->|true| CheckSpecific["Try Specific Folder"]
    SpecificFolder -->|false| CheckCurrent["Try Current Directory"]
    
    CheckSpecific --> FoundSpecific{"File Found?"}
    FoundSpecific -->|true| ReturnTrue["Return true"]
    FoundSpecific -->|false| CheckCurrent
    
    CheckCurrent --> FoundCurrent{"File Found?"}
    FoundCurrent -->|true| ReturnTrue
    FoundCurrent -->|false| CheckSystem["Try System32 Directory"]
    
    CheckSystem --> FoundSystem{"File Found?"}
    FoundSystem -->|true| ReturnTrue
    FoundSystem -->|false| CheckWindows["Try Windows Directory"]
    
    CheckWindows --> FoundWindows{"File Found?"}
    FoundWindows -->|true| ReturnTrue
    FoundWindows -->|false| CheckRelative["Try Relative to Dependency File"]
    
    CheckRelative --> FoundRelative{"File Found?"}
    FoundRelative -->|true| ReturnTrue
    FoundRelative -->|false| ReturnFalse["Return false"]
```

**Dependency Resolution Search Order**

### Missing Dependency Generation

The `EngineCreateMissingDependencies` function can automatically generate stub DLL files for missing dependencies by analyzing import tables and creating minimal export stubs:

Sources: [TitanEngine/Global.Engine.cpp:516-591](), [TitanEngine/Global.Engine.cpp:593-688](), [TitanEngine/TitanEngine.Engine.cpp:60-255](), [TitanEngine/Global.Engine.h:41-44]()

## API Resolution and Global Handler System

The `EngineGlobalAPIHandler` function serves as the central API resolution system, capable of locating functions across loaded modules, handling forwarders, and providing various return types for different analysis needs.

### API Resolution Process

```mermaid
graph TB
    GlobalAPI["EngineGlobalAPIHandler()"] --> EnumModules["Enumerate Process Modules"]
    EnumModules --> LoadModule{"Module Loaded in Current Process?"}
    
    LoadModule -->|No| SimulateLoad["EngineSimulateDllLoader()"]
    LoadModule -->|Yes| UseExisting["Use Existing Module"]
    
    SimulateLoad --> ProcessExports["Process Export Table"]
    UseExisting --> ProcessExports
    
    ProcessExports --> SearchType{"Search Type"}
    SearchType -->|By Name| SearchByName["Search Export Names"]
    SearchType -->|By Address| SearchByAddress["Search Export Addresses"] 
    SearchType -->|Nearest| FindNearest["Find Nearest Export"]
    
    SearchByName --> CheckForwarder{"Is Forwarder?"}
    SearchByAddress --> RealignAddress["Realign Address"]
    FindNearest --> CalculateDistance["Calculate Address Distance"]
    
    CheckForwarder -->|Yes| ProcessForwarder["EngineExtractForwarderData()"]
    CheckForwarder -->|No| ReturnAddress["Return API Address"]
    
    ProcessForwarder --> RecursiveSearch["Recursive API Search"]
    RealignAddress --> ReturnAddress
    CalculateDistance --> ReturnAddress
```

**Global API Handler Resolution Flow**

### Forwarder Processing

API forwarders redirect function calls to other DLLs. The engine handles these transparently:

Sources: [TitanEngine/Global.Engine.cpp:1250-1678](), [TitanEngine/Global.Engine.cpp:354-395](), [TitanEngine/Global.Engine.cpp:1129-1201](), [TitanEngine/Global.Engine.h:54-56]()

## String and Memory Utilities

The engine provides specialized string and memory analysis functions optimized for reverse engineering tasks:

### Memory String Analysis

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `EngineIsPointedMemoryString` | Validate memory contains string | ASCII range validation, memory boundary checks |
| `EnginePointedMemoryStringLength` | Calculate string length safely | Protected memory access with bounds checking |
| `EngineHashString` | Generate string hash | Rotating hash algorithm for fast comparison |
| `EngineHashMemory` | Generate memory region hash | Supports initial hash values for chaining |

### Memory Validation System

```mermaid
graph LR
    MemValidation["Memory Validation"]
    MemValidation --> StringCheck["EngineIsPointedMemoryString()"]
    MemValidation --> LengthCheck["EnginePointedMemoryStringLength()"]
    MemValidation --> ReadCheck["EngineIsValidReadPtrEx()"]
    
    StringCheck --> VirtualQuery["VirtualQueryEx()"]
    LengthCheck --> VirtualQuery
    ReadCheck --> MemoryBasicInfo["MEMORY_BASIC_INFORMATION"]
    
    VirtualQuery --> CommitCheck["Check MEM_COMMIT State"]
    MemoryBasicInfo --> ProtectionCheck["Check Protection Flags"]
    
    CommitCheck --> ASCIIValidation["ASCII Range Validation"]
    ProtectionCheck --> RegionIteration["Iterate Memory Regions"]
```

**Memory Validation Architecture**

Sources: [TitanEngine/Global.Engine.cpp:169-266](), [TitanEngine/Global.Engine.cpp:690-746](), [TitanEngine/Global.Engine.h:34-47]()

---

# Page: Public API and SDK

# Public API and SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/TitanEngine.def](TitanEngine/TitanEngine.def)
- [TitanEngine/definitions.h](TitanEngine/definitions.h)

</details>



This document covers TitanEngine's public API and SDK interface, which provides external applications with comprehensive access to Windows debugging, reverse engineering, and PE file manipulation capabilities. The API is exposed through exported functions defined in the main TitanEngine.dll library.

For information about the internal core engine implementation, see [Core Engine Functions](#2.2). For details about the debugging system's internal architecture, see [Debugging System](#3).

## API Architecture and Export Structure

TitanEngine's public API is structured as a comprehensive C-style interface with over 400 exported functions organized into functional categories. The API design follows a modular approach where each subsystem provides a cohesive set of related operations.

```mermaid
graph TB
    subgraph "TitanEngine.dll Public Interface"
        DefHeader["definitions.h<br/>Function Declarations"]
        DefFile["TitanEngine.def<br/>Export Definitions"] 
        TITCALL["TITCALL Calling Convention"]
    end
    
    subgraph "API Categories"
        Dumper["Dumper APIs<br/>DumpProcess, DumpMemory<br/>PastePEHeader"]
        Debugger["Debugger APIs<br/>InitDebug, SetBPX<br/>StepInto, GetContextData"]
        Importer["Importer APIs<br/>ImporterAutoFixIAT<br/>ImporterAddNewDll"]
        Engine["Engine APIs<br/>StaticFileLoad<br/>EngineCreateMissingDependencies"]
        Hooks["Hook APIs<br/>HooksInsertNewRedirection<br/>HooksRemoveRedirection"]
        Handler["Handler APIs<br/>HandlerEnumerateOpenHandles<br/>HandlerCloseRemoteHandle"]
    end
    
    subgraph "Client Applications"
        Debuggers["Debugger Tools"]
        Unpackers["Unpacker Applications"] 
        Analysis["Static Analysis Tools"]
        Injectors["Code Injection Tools"]
    end
    
    DefHeader --> Dumper
    DefHeader --> Debugger
    DefHeader --> Importer
    DefHeader --> Engine
    DefHeader --> Hooks
    DefHeader --> Handler
    
    DefFile --> DefHeader
    TITCALL --> DefHeader
    
    Dumper --> Debuggers
    Dumper --> Unpackers
    Debugger --> Debuggers
    Debugger --> Analysis
    Importer --> Unpackers
    Engine --> Analysis
    Hooks --> Injectors
    Handler --> Analysis
```

Sources: [TitanEngine/definitions.h:1-448](), [TitanEngine/TitanEngine.def:1-403]()

## Function Categories and Organization

The API is organized into logical functional groups, each prefixed with their subsystem name. This organization provides clear separation of concerns and makes the API easier to navigate.

### Core Function Groups

| Category | Prefix | Function Count | Primary Purpose |
|----------|--------|----------------|-----------------|
| Process Dumping | `Dump*` | 18 | Memory and process dumping to files |
| PE File Operations | `GetPE32*`, `SetPE32*` | 12 | PE header manipulation and analysis |
| Debugging Control | `InitDebug*`, `SetBPX*` | 25 | Debug session management and breakpoints |
| Context Management | `GetContext*`, `SetContext*` | 15 | CPU register and context operations |
| Import Reconstruction | `Importer*` | 45 | IAT analysis and reconstruction |
| Code Injection | `RemoteLoadLibrary*`, `ThreaderInject*` | 8 | DLL injection and remote execution |
| API Hooking | `Hooks*` | 20 | Function hooking and redirection |
| Static Analysis | `StaticFile*`, `StaticMemory*` | 18 | File analysis without execution |

```mermaid
graph LR
    subgraph "API Function Naming Convention"
        Base["Base Function<br/>e.g., DumpProcess"]
        Wide["Wide Character Variant<br/>e.g., DumpProcessW"]
        Extended["Extended Variant<br/>e.g., DumpProcessEx"]
        WideExt["Wide Extended<br/>e.g., DumpProcessExW"]
    end
    
    subgraph "Common Parameters"
        Handles["HANDLE hProcess<br/>HANDLE hThread"]
        Addresses["ULONG_PTR Address<br/>LPVOID BaseAddress"]
        Callbacks["LPVOID CallBack<br/>Function Pointers"]
        Sizes["DWORD Size<br/>SIZE_T ByteCount"]
    end
    
    Base --> Wide
    Base --> Extended
    Extended --> WideExt
    
    Handles --> Base
    Addresses --> Base
    Callbacks --> Base
    Sizes --> Base
```

Sources: [TitanEngine/definitions.h:10-448]()

## Key API Entry Points

### Debug Session Management

The debugging API provides comprehensive control over debug sessions with multiple initialization modes and event handling capabilities.

```mermaid
flowchart TD
    InitDebug["InitDebug()<br/>InitDebugW()"]
    InitDebugEx["InitDebugEx()<br/>InitDebugExW()"]
    InitDLLDebug["InitDLLDebug()<br/>InitDLLDebugW()"]
    InitNativeDebug["InitNativeDebug()<br/>InitNativeDebugW()"]
    
    DebugLoop["DebugLoop()<br/>DebugLoopEx()"]
    AttachDebugger["AttachDebugger()"]
    StopDebug["StopDebug()"]
    DetachDebugger["DetachDebugger()<br/>DetachDebuggerEx()"]
    
    SetBPX["SetBPX()<br/>SetAPIBreakPoint()<br/>SetMemoryBPX()"]
    GetContextData["GetContextData()<br/>GetContextDataEx()"]
    StepInto["StepInto()<br/>StepOver()<br/>SingleStep()"]
    
    InitDebug --> DebugLoop
    InitDebugEx --> DebugLoop
    InitDLLDebug --> DebugLoop
    InitNativeDebug --> DebugLoop
    AttachDebugger --> DebugLoop
    
    DebugLoop --> SetBPX
    DebugLoop --> GetContextData
    DebugLoop --> StepInto
    
    DebugLoop --> StopDebug
    DebugLoop --> DetachDebugger
```

Sources: [TitanEngine/definitions.h:161-243]()

### Process and Memory Operations

TitanEngine provides extensive memory manipulation capabilities for both live processes and static files.

```mermaid
graph TB
    subgraph "Process Memory Operations"
        DumpProcess["DumpProcess()<br/>DumpProcessEx()"]
        DumpMemory["DumpMemory()<br/>DumpMemoryEx()"]
        DumpModule["DumpModule()<br/>DumpModuleEx()"]
        MemoryReadSafe["MemoryReadSafe()"]
        MemoryWriteSafe["MemoryWriteSafe()"]
    end
    
    subgraph "PE File Operations"
        GetPE32Data["GetPE32Data()<br/>GetPE32DataEx()"]
        SetPE32Data["SetPE32Data()<br/>SetPE32DataEx()"]
        ConvertVAtoFileOffset["ConvertVAtoFileOffset()<br/>ConvertVAtoFileOffsetEx()"]
        RealignPE["RealignPE()<br/>RealignPEEx()"]
    end
    
    subgraph "Static File Operations"
        StaticFileLoad["StaticFileLoad()<br/>StaticFileLoadW()"]
        StaticMemoryDecrypt["StaticMemoryDecrypt()<br/>StaticMemoryDecryptEx()"]
        StaticMemoryDecompress["StaticMemoryDecompress()"]
        StaticHashFile["StaticHashFile()<br/>StaticHashFileW()"]
    end
    
    DumpProcess --> GetPE32Data
    DumpMemory --> SetPE32Data
    StaticFileLoad --> ConvertVAtoFileOffset
    StaticMemoryDecrypt --> RealignPE
```

Sources: [TitanEngine/definitions.h:11-76](), [TitanEngine/definitions.h:404-425]()

## Data Structures and Type Definitions

The API utilizes several key data structures for context management and debugging operations. These structures are primarily defined in the core headers but exposed through the public interface.

### Context and Register Management

```mermaid
classDiagram
    class TITAN_ENGINE_CONTEXT_t {
        +General Purpose Registers
        +Segment Registers
        +Debug Registers DR0-DR7
        +FPU State
        +XMM/YMM/ZMM Registers
        +Architecture-specific fields
    }
    
    class TITAN_ENGINE_CONTEXT_AVX512_t {
        +Extended AVX-512 Support
        +ZMM Registers 0-31
        +Mask Registers K0-K7
        +Additional State
    }
    
    class x87FPURegister_t {
        +FPU Register Data
        +Tag Information
        +Control/Status Words
    }
    
    TITAN_ENGINE_CONTEXT_t --> x87FPURegister_t : "contains"
    TITAN_ENGINE_CONTEXT_AVX512_t --|> TITAN_ENGINE_CONTEXT_t : "extends"
```

### API Function Signatures

The public API consistently uses specific parameter patterns and calling conventions:

| Function Type | Return Type | Common Parameters |
|---------------|-------------|-------------------|
| Debug Control | `void*` or `bool` | `char* szFileName`, `LPVOID CallBack` |
| Memory Operations | `bool` | `HANDLE hProcess`, `LPVOID Address`, `SIZE_T Size` |
| Context Access | `ULONG_PTR` or `bool` | `HANDLE hThread`, `DWORD RegisterIndex` |
| File Operations | `bool` | `char* szFileName`, file parameters |
| Import/Export | `bool` or `long` | PE manipulation parameters |

Sources: [TitanEngine/definitions.h:183-196]()

## Integration Patterns and Usage

### Typical Debug Session Workflow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "TitanEngine API"
    participant Engine as "Core Engine"
    
    Client->>API: InitDebugEx(szFileName, CallBack)
    API->>Engine: Initialize debug session
    API-->>Client: Process handle
    
    Client->>API: SetBPX(address, callback)
    API->>Engine: Install breakpoint
    
    Client->>API: DebugLoop()
    
    loop Debug Events
        Engine->>API: Debug event occurred
        API->>Client: Trigger callback
        Client->>API: GetContextData()
        API-->>Client: Register values
        Client->>API: Continue execution
    end
    
    Client->>API: StopDebug()
    API->>Engine: Cleanup session
```

### Static Analysis Integration

```mermaid
flowchart LR
    subgraph "Static Analysis Workflow"
        Load["StaticFileLoad()"]
        Validate["IsPE32FileValidEx()"]
        Analyze["GetPE32DataEx()"]
        Decrypt["StaticMemoryDecrypt()"]
        Decompress["StaticMemoryDecompress()"]
        Hash["StaticHashFile()"]
        Unload["StaticFileUnload()"]
    end
    
    Load --> Validate
    Validate --> Analyze
    Analyze --> Decrypt
    Decrypt --> Decompress
    Decompress --> Hash
    Hash --> Unload
```

Sources: [TitanEngine/definitions.h:161-169](), [TitanEngine/definitions.h:404-407]()

## Export Definition and Calling Conventions

TitanEngine uses standard Windows DLL export mechanisms with consistent calling conventions across all public functions.

### Export Mechanism

```mermaid
graph LR
    subgraph "Export Definition Structure"
        DefFile["TitanEngine.def<br/>403 exported functions"]
        Aliases["Function Aliases<br/>GetProcessInformation = TitanGetProcessInformation"]
        TITCALL["TITCALL Macro<br/>Calling Convention"]
        DeclSpec["__declspec(dllexport)<br/>Export Attribute"]
    end
    
    DefFile --> Aliases
    TITCALL --> DeclSpec
    DeclSpec --> DefFile
```

The `TITCALL` macro is defined as empty but serves as a placeholder for potential calling convention specifications. All functions use the `__declspec(dllexport)` attribute for explicit export control.

### Function Naming Conventions

- **Base Functions**: Core functionality (e.g., `DumpProcess`)
- **Wide Character Variants**: Unicode support with `W` suffix (e.g., `DumpProcessW`)  
- **Extended Variants**: Additional parameters with `Ex` suffix (e.g., `DumpProcessEx`)
- **Combined Variants**: Both wide and extended (e.g., `DumpProcessExW`)

Sources: [TitanEngine/definitions.h:4-8](), [TitanEngine/TitanEngine.def:1-403]()

---

# Page: Debugging System

# Debugging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Debugger.cpp](TitanEngine/Global.Debugger.cpp)
- [TitanEngine/Global.Debugger.h](TitanEngine/Global.Debugger.h)
- [TitanEngine/TitanEngine.Debugger.Control.cpp](TitanEngine/TitanEngine.Debugger.Control.cpp)
- [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp](TitanEngine/TitanEngine.Debugger.DebugLoop.cpp)
- [TitanEngine/TitanEngine.Debugger.cpp](TitanEngine/TitanEngine.Debugger.cpp)

</details>



The Debugging System forms the core functionality of TitanEngine, providing comprehensive debugging capabilities for Windows processes and DLLs. This system handles process attachment, debug event processing, breakpoint management, and debugger state control. It implements both traditional Win32 debugging APIs and native NT debugging interfaces for maximum compatibility and control.

For information about breakpoint implementation details, see [Breakpoint Management](#3.3). For process control and manipulation features, see [Process Manipulation](#4).

## Core Architecture

The debugging system is built around a central event loop that processes Windows debug events, with supporting subsystems for state management and control operations.

### Debug System Overview

```mermaid
graph TB
    subgraph "Public API Layer"
        InitDebug["InitDebug()<br/>InitDebugW()"]
        AttachDebugger["AttachDebugger()"]
        StepControls["StepInto()<br/>StepOver()<br/>StepOut()"]
    end
    
    subgraph "Core Debug Loop"
        DebugLoop["DebugLoop()<br/>Main Event Processing"]
        EventDispatch["Debug Event Dispatcher"]
        EventHandlers["Event Handlers<br/>CREATE_PROCESS<br/>EXCEPTION<br/>LOAD_DLL"]
    end
    
    subgraph "State Management"
        DBGEvent["DBGEvent<br/>Current Debug Event"]
        ProcessInfo["dbgProcessInformation<br/>Process State"]
        CustomHandlers["DBGCustomHandler<br/>User Callbacks"]
    end
    
    subgraph "Process Control"
        ProcessInit["Process Initialization<br/>CREATE_PROCESS handling"]
        ThreadMgmt["Thread Management<br/>hListThread"]
        LibraryMgmt["Library Tracking<br/>hListLibrary"]
    end
    
    InitDebug --> DebugLoop
    AttachDebugger --> DebugLoop
    DebugLoop --> EventDispatch
    EventDispatch --> EventHandlers
    EventHandlers --> ProcessInit
    EventHandlers --> ThreadMgmt
    EventHandlers --> LibraryMgmt
    StepControls --> ProcessInfo
    EventHandlers --> DBGEvent
    ProcessInfo --> DBGEvent
    CustomHandlers --> EventHandlers
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:43-103](), [TitanEngine/TitanEngine.Debugger.cpp:12-44](), [TitanEngine/Global.Debugger.h:1-53]()

### Debug Event Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "TitanEngine API"
    participant Loop as "DebugLoop()"
    participant WinAPI as "Windows Debug API"
    participant Target as "Target Process"
    
    Client->>API: InitDebug() or AttachDebugger()
    API->>WinAPI: CreateProcess() or DebugActiveProcess()
    API->>Loop: Start DebugLoop()
    
    rect rgb(240,240,240)
        note over Loop: Main Debug Event Loop
        loop Event Processing
            Loop->>WinAPI: WaitForDebugEvent()
            WinAPI->>Loop: Debug Event
            Loop->>Loop: Switch on dwDebugEventCode
            alt CREATE_PROCESS
                Loop->>Loop: Initialize Process State
                Loop->>Loop: Update hListProcess
            else EXCEPTION
                Loop->>Loop: Handle Breakpoints
                Loop->>Loop: Process Hardware/Software BP
            else LOAD_DLL
                Loop->>Loop: Update hListLibrary
                Loop->>Loop: Check Library Breakpoints
            end
            Loop->>Client: Execute Callback if set
            Loop->>WinAPI: ContinueDebugEvent()
        end
    end
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:103-128](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:165-485]()

## Process Initialization and Management

The debugging system supports multiple initialization modes, each tailored for different debugging scenarios.

### Initialization Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `InitDebug()` | Standard process debugging | Creates process with `DEBUG_PROCESS` flag |
| `InitNativeDebug()` | Native NT debugging | Uses `NtCreateUserProcess` and debug objects |
| `InitDLLDebug()` | DLL debugging | Injects DLL via loader process |
| `AttachDebugger()` | Attach to running process | Uses `DebugActiveProcess` |

The `InitDebugW()` function demonstrates the standard initialization flow:

```mermaid
flowchart TD
    Start["InitDebugW()"] --> CheckDLL{"DebugDebuggingDLL?"}
    CheckDLL -->|Yes| DLLFlags["Add CREATE_SUSPENDED<br/>CREATE_NO_WINDOW"]
    CheckDLL -->|No| CheckConsole{"engineRemoveConsoleForDebugee?"}
    CheckConsole -->|Yes| NoConsole["Add CREATE_NO_WINDOW"]
    CheckConsole -->|No| CheckASLR{"engineDisableAslr?"}
    CheckASLR -->|Yes| ASLRFlags["CREATE_SUSPENDED only"]
    
    DLLFlags --> CreateProcess["CreateProcessW()"]
    NoConsole --> CreateProcess
    ASLRFlags --> CreateProcess
    
    CreateProcess --> Success{"Success?"}
    Success -->|Yes| CheckASLRProc{"engineDisableAslr?"}
    Success -->|No| Return["Return NULL"]
    
    CheckASLRProc -->|Yes| Hollow["HollowProcessWithoutASLR()"]
    CheckASLRProc -->|No| SetVars["Set DebugAttachedToProcess = false"]
    
    Hollow --> HollowOK{"Success?"}
    HollowOK -->|Yes| DebugAttach["DebugActiveProcess_()"]
    HollowOK -->|No| Terminate["TerminateProcess()<br/>Retry up to 10 times"]
    
    DebugAttach --> Resume["ResumeThread()"]
    SetVars --> ReturnPI["Return &dbgProcessInformation"]
    Resume --> ReturnPI
```

Sources: [TitanEngine/TitanEngine.Debugger.cpp:241-316](), [TitanEngine/TitanEngine.Debugger.cpp:155-239]()

### Native Debug Implementation

The `InitNativeDebugW()` function provides advanced debugging capabilities using NT native APIs:

- Creates debug port using `NtCreateDebugObject()`
- Uses `NtCreateUserProcess()` for process creation
- Stores debug port in TEB: `NtCurrentTeb()->DbgSsReserved[1] = DebugPort`
- Sets process flags: `PROCESS_CREATE_FLAGS_NO_DEBUG_INHERIT`

Sources: [TitanEngine/TitanEngine.Debugger.cpp:352-586]()

## Debug Event Processing

The core of the debugging system is the `DebugLoop()` function, which processes all debug events in a continuous loop until the target process terminates.

### Event Processing Architecture

```mermaid
graph TB
    subgraph "Event Loop Core"
        WaitEvent["WaitForDebugEvent(&DBGEvent, 100)"]
        Timeout{"Timeout?"}
        ProcessDetached{"engineProcessIsNowDetached?"}
        ProcessAlive{"Process still alive?"}
    end
    
    subgraph "Event Dispatching"
        CustomHandler["DBGCustomHandler->chDebugEvent"]
        EventSwitch["Switch(DBGEvent.dwDebugEventCode)"]
        CreateProcess["CREATE_PROCESS_DEBUG_EVENT"]
        Exception["EXCEPTION_DEBUG_EVENT"]
        LoadDLL["LOAD_DLL_DEBUG_EVENT"]
        ExitProcess["EXIT_PROCESS_DEBUG_EVENT"]
    end
    
    subgraph "Event Continuation"
        ContinueEvent["ContinueDebugEvent(DBGCode)"]
        DBGCode["DBGCode<br/>(DBG_CONTINUE or<br/>DBG_EXCEPTION_NOT_HANDLED)"]
    end
    
    WaitEvent --> Timeout
    Timeout -->|Yes| ProcessDetached
    Timeout -->|No| CustomHandler
    ProcessDetached -->|Yes| ExitLoop["Break from loop"]
    ProcessDetached -->|No| ProcessAlive
    ProcessAlive -->|Dead| CreateFakeExitEvent["Create EXIT_PROCESS event"]
    ProcessAlive -->|Alive| WaitEvent
    
    CustomHandler --> EventSwitch
    EventSwitch --> CreateProcess
    EventSwitch --> Exception
    EventSwitch --> LoadDLL
    EventSwitch --> ExitProcess
    
    CreateProcess --> ContinueEvent
    Exception --> ContinueEvent
    LoadDLL --> ContinueEvent
    ExitProcess --> ContinueEvent
    
    ContinueEvent --> DBGCode
    DBGCode --> WaitEvent
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:103-128](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:158-162]()

### Synchronized Stepping Support

The debug loop includes advanced support for synchronized stepping on Windows 10+ using `DBG_REPLY_LATER`:

```mermaid
flowchart TD
    EventReceived["Debug Event Received"] --> CheckSupport{"IsDbgReplyLaterSupported?"}
    CheckSupport -->|No| ProcessNormally["Process Event Normally"]
    CheckSupport -->|Yes| CheckException{"EXCEPTION_DEBUG_EVENT?"}
    
    CheckException -->|Yes| CheckThread{"ThreadBeingProcessed != 0<br/>AND dwThreadId != ThreadBeingProcessed?"}
    CheckException -->|No| CheckExit{"EXIT_THREAD_DEBUG_EVENT?"}
    
    CheckThread -->|Yes| ReplyLater["DBGCode = DBG_REPLY_LATER<br/>Suspend other threads"]
    CheckThread -->|No| ProcessNormally
    
    CheckExit -->|Yes| CheckExitThread{"dwThreadId == ThreadBeingProcessed?"}
    CheckExit -->|No| ProcessNormally
    
    CheckExitThread -->|Yes| ResumeThreads["Resume all suspended threads<br/>Clear ThreadBeingProcessed"]
    CheckExitThread -->|No| ProcessNormally
    
    ReplyLater --> ContinueEvent["goto continue_dbg_event"]
    ResumeThreads --> ProcessNormally
    ProcessNormally --> ContinueEvent
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:81-87](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:130-155]()

## State Management and Control

The debugging system maintains comprehensive state through global variables and provides control functions for stepping and execution management.

### Global State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `dbgProcessInformation` | `PROCESS_INFORMATION` | Current process being debugged |
| `DBGEvent` | `DEBUG_EVENT` | Current debug event being processed |
| `DBGCode` | `DWORD` | Continue status for debug events |
| `hListProcess` | `std::vector<PROCESS_ITEM_DATA>` | List of all processes |
| `hListThread` | `std::vector<THREAD_ITEM_DATA>` | List of all threads |
| `hListLibrary` | `std::vector<LIBRARY_ITEM_DATAW>` | List of loaded libraries |
| `DebugRegister[4]` | `HARDWARE_DATA` | Hardware breakpoint state |

Sources: [TitanEngine/Global.Debugger.cpp:7-44](), [TitanEngine/Global.Debugger.h:7-44]()

### Step Control Functions

```mermaid
graph LR
    subgraph "Step Control API"
        StepInto["StepInto()"]
        StepOver["StepOver()"]
        StepOut["StepOut()"]
        SingleStep["SingleStep()"]
    end
    
    subgraph "Implementation Details"
        TrapFlag["Set TRAP_FLAG in EFLAGS"]
        Breakpoint["Set temporary breakpoint"]
        Disassemble["StaticDisassembleEx()"]
        StepOutCallback["StepOutStepCallBack()"]
    end
    
    subgraph "Special Cases"
        PUSHF["PUSHF instruction<br/>Use StepOver instead"]
        CALL["CALL instruction<br/>Set BP after instruction"]
        PopSS["POP SS / MOV SS<br/>Set BP to avoid trick"]
        RET["RET instruction<br/>Continue stepping"]
    end
    
    StepInto --> Disassemble
    StepOver --> Disassemble
    StepOut --> StepOutCallback
    SingleStep --> StepInto
    
    Disassemble --> PUSHF
    Disassemble --> CALL
    Disassemble --> PopSS
    Disassemble --> RET
    
    PUSHF --> StepOver
    CALL --> Breakpoint
    PopSS --> Breakpoint
    RET --> StepOutCallback
    
    TrapFlag --> StepInto
    Breakpoint --> StepOver
```

Sources: [TitanEngine/TitanEngine.Debugger.Control.cpp:38-97](), [TitanEngine/Global.Debugger.cpp:104-120]()

The step control system handles special cases like `PUSHF` instructions and `POP SS`/`MOV SS` sequences to prevent common anti-debugging tricks and ensure reliable stepping behavior.

Sources: [TitanEngine/TitanEngine.Debugger.Control.cpp:47-53](), [TitanEngine/Global.Debugger.cpp:104-120]()

---

# Page: Debug Loop and Event Processing

# Debug Loop and Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp](TitanEngine/TitanEngine.Debugger.DebugLoop.cpp)
- [TitanEngine/TitanEngine.Debugger.cpp](TitanEngine/TitanEngine.Debugger.cpp)

</details>



This document covers TitanEngine's central debug event processing system, which forms the core of the debugging functionality. The debug loop manages process attachment, event handling, breakpoint processing, and thread synchronization during debugging sessions.

For information about debugger initialization and process creation, see [Debugger State Management](#3.2). For details about specific breakpoint types and management, see [Breakpoint Management](#3.3).

## Purpose and Architecture

The debug loop system provides the central event processing mechanism that handles all debugging events from the Windows debugging API. It manages the complete debugging session lifecycle, from process attachment through event processing to session termination.

### Core Components

```mermaid
graph TB
    subgraph "Debug Loop System"
        DebugLoop["DebugLoop()"]
        engineStep["engineStep()"]
        WaitForDebugEvent["WaitForDebugEvent()"]
        ContinueDebugEvent["ContinueDebugEvent()"]
    end
    
    subgraph "Event Processing"
        CREATE_PROCESS["CREATE_PROCESS_DEBUG_EVENT"]
        EXCEPTION["EXCEPTION_DEBUG_EVENT"]
        LOAD_DLL["LOAD_DLL_DEBUG_EVENT"]
        CREATE_THREAD["CREATE_THREAD_DEBUG_EVENT"]
        EXIT_PROCESS["EXIT_PROCESS_DEBUG_EVENT"]
    end
    
    subgraph "Breakpoint System"
        BreakPointBuffer["BreakPointBuffer"]
        DebugRegister["DebugRegister[4]"]
        MemoryBreakpointPages["MemoryBreakpointPages"]
    end
    
    subgraph "Thread Management"
        hListThread["hListThread"]
        SuspendedThreads["SuspendedThreads"]
        ThreadBeingProcessed["ThreadBeingProcessed"]
    end
    
    DebugLoop --> WaitForDebugEvent
    WaitForDebugEvent --> CREATE_PROCESS
    WaitForDebugEvent --> EXCEPTION
    WaitForDebugEvent --> LOAD_DLL
    WaitForDebugEvent --> CREATE_THREAD
    WaitForDebugEvent --> EXIT_PROCESS
    
    EXCEPTION --> BreakPointBuffer
    EXCEPTION --> DebugRegister
    EXCEPTION --> MemoryBreakpointPages
    
    CREATE_THREAD --> hListThread
    DebugLoop --> SuspendedThreads
    DebugLoop --> engineStep
    DebugLoop --> ContinueDebugEvent
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:43-1330](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:16-41]()

## Main Debug Loop Flow

The `DebugLoop()` function implements the core event processing loop that handles all debugging events until the debugging session terminates.

### Event Processing Cycle

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant DebugLoop as "DebugLoop()"
    participant WinAPI as "Windows Debug API"
    participant Handlers as "Event Handlers"
    participant Callbacks as "Custom Callbacks"
    
    Client->>DebugLoop: "Start debugging session"
    
    loop "Main Debug Loop"
        DebugLoop->>WinAPI: "WaitForDebugEvent(&DBGEvent, 100)"
        WinAPI->>DebugLoop: "Debug event received"
        
        alt "Custom Debug Handler"
            DebugLoop->>Callbacks: "DBGCustomHandler->chDebugEvent"
            Callbacks->>DebugLoop: "Event processed"
        end
        
        DebugLoop->>Handlers: "Process event by type"
        Handlers->>DebugLoop: "Event handled"
        
        alt "Thread Synchronization"
            DebugLoop->>DebugLoop: "Suspend other threads if needed"
        end
        
        DebugLoop->>WinAPI: "ContinueDebugEvent(pid, tid, DBGCode)"
        
        alt "Process Detached"
            DebugLoop->>DebugLoop: "Break from loop"
        end
    end
    
    DebugLoop->>Client: "Debugging session ended"
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:103-128](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:1309-1321]()

### Loop Control Variables

The debug loop uses several control variables to manage its execution state:

| Variable | Type | Purpose |
|----------|------|---------|
| `BreakDBG` | `bool` | Controls main loop termination |
| `DBGCode` | `DWORD` | Response code for `ContinueDebugEvent()` |
| `DBGEvent` | `DEBUG_EVENT` | Current debug event being processed |
| `engineProcessIsNowDetached` | `bool` | Indicates debugger detachment request |
| `IsDbgReplyLaterSupported` | `bool` | Windows 10+ feature support |

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:45-103]()

## Event Processing System

The debug loop handles various Windows debug events through a large switch statement, with each event type having specialized processing logic.

### Event Type Handling

```mermaid
flowchart TD
    DBGEvent["DBGEvent.dwDebugEventCode"]
    
    CREATE_PROCESS["CREATE_PROCESS_DEBUG_EVENT"]
    EXIT_PROCESS["EXIT_PROCESS_DEBUG_EVENT"]
    CREATE_THREAD["CREATE_THREAD_DEBUG_EVENT"]
    EXIT_THREAD["EXIT_THREAD_DEBUG_EVENT"]
    LOAD_DLL["LOAD_DLL_DEBUG_EVENT"]
    UNLOAD_DLL["UNLOAD_DLL_DEBUG_EVENT"]
    OUTPUT_STRING["OUTPUT_DEBUG_STRING_EVENT"]
    EXCEPTION["EXCEPTION_DEBUG_EVENT"]
    RIP["RIP_EVENT"]
    
    ProcessCreated["Process initialization\nThread list management\nModule base setup"]
    ProcessExit["Process termination\nCleanup resources"]
    ThreadCreated["Thread list update\nHardware BP setup"]
    ThreadExit["Thread list cleanup"]
    DllLoaded["Library list update\nLibrary breakpoints"]
    DllUnloaded["Library cleanup"]
    DebugString["Debug string handling"]
    ExceptionProc["Exception processing\nBreakpoint handling"]
    RipProc["RIP event handling"]
    
    DBGEvent --> CREATE_PROCESS
    DBGEvent --> EXIT_PROCESS
    DBGEvent --> CREATE_THREAD
    DBGEvent --> EXIT_THREAD
    DBGEvent --> LOAD_DLL
    DBGEvent --> UNLOAD_DLL
    DBGEvent --> OUTPUT_STRING
    DBGEvent --> EXCEPTION
    DBGEvent --> RIP
    
    CREATE_PROCESS --> ProcessCreated
    EXIT_PROCESS --> ProcessExit
    CREATE_THREAD --> ThreadCreated
    EXIT_THREAD --> ThreadExit
    LOAD_DLL --> DllLoaded
    UNLOAD_DLL --> DllUnloaded
    OUTPUT_STRING --> DebugString
    EXCEPTION --> ExceptionProc
    RIP --> RipProc
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:165-1269]()

### Process and Thread Management

The debug loop maintains comprehensive lists of processes and threads:

- **Process List**: `hListProcess` contains `PROCESS_ITEM_DATA` structures
- **Thread List**: `hListThread` contains `THREAD_ITEM_DATA` structures
- **Library List**: `hListLibrary` contains `LIBRARY_ITEM_DATAW` structures

Each list is dynamically updated as debug events occur, ensuring accurate tracking of the debugged application's state.

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:213-240](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:277-286](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:342-409]()

## Exception Processing and Breakpoint Handling

The exception processing subsystem handles various exception types and manages different breakpoint implementations.

### Exception Type Processing

```mermaid
graph TD
    EXCEPTION_EVENT["EXCEPTION_DEBUG_EVENT"]
    
    STATUS_BREAKPOINT["STATUS_BREAKPOINT\n(0x80000003)"]
    STATUS_SINGLE_STEP["STATUS_SINGLE_STEP\n(0x80000004)"]
    STATUS_ACCESS_VIOLATION["STATUS_ACCESS_VIOLATION\n(0xC0000005)"]
    STATUS_GUARD_PAGE["STATUS_GUARD_PAGE_VIOLATION\n(0x80000001)"]
    STATUS_ILLEGAL_INSTRUCTION["STATUS_ILLEGAL_INSTRUCTION\n(0xC000001D)"]
    
    SoftwareBreakpoint["Software Breakpoint\nINT3/UD2 handling"]
    HardwareBreakpoint["Hardware Breakpoint\nDR0-DR3 processing"]
    MemoryBreakpoint["Memory Breakpoint\nPage protection"]
    IllegalInstruction["UD2 Breakpoint\nIllegal instruction"]
    
    EXCEPTION_EVENT --> STATUS_BREAKPOINT
    EXCEPTION_EVENT --> STATUS_SINGLE_STEP
    EXCEPTION_EVENT --> STATUS_ACCESS_VIOLATION
    EXCEPTION_EVENT --> STATUS_GUARD_PAGE
    EXCEPTION_EVENT --> STATUS_ILLEGAL_INSTRUCTION
    
    STATUS_BREAKPOINT --> SoftwareBreakpoint
    STATUS_SINGLE_STEP --> HardwareBreakpoint
    STATUS_ACCESS_VIOLATION --> MemoryBreakpoint
    STATUS_GUARD_PAGE --> MemoryBreakpoint
    STATUS_ILLEGAL_INSTRUCTION --> IllegalInstruction
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:511-1235]()

### Software Breakpoint Processing

Software breakpoints (INT3/UD2) are processed through a comprehensive restore-execute-reset cycle:

1. **Breakpoint Detection**: Search `BreakPointBuffer` for matching address
2. **Original Code Restore**: Write original bytes back to memory
3. **Context Adjustment**: Adjust instruction pointer backward
4. **Callback Execution**: Execute user-defined callback
5. **Single Step Setup**: Set trap flag for post-execution cleanup
6. **Breakpoint Reset**: Restore breakpoint after instruction execution

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:513-627](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:1077-1163]()

### Hardware Breakpoint Processing

Hardware breakpoints utilize CPU debug registers DR0-DR3:

```mermaid
graph LR
    DR0["DR0 Register"]
    DR1["DR1 Register"]
    DR2["DR2 Register"]
    DR3["DR3 Register"]
    
    DebugRegister0["DebugRegister[0]"]
    DebugRegister1["DebugRegister[1]"]
    DebugRegister2["DebugRegister[2]"]
    DebugRegister3["DebugRegister[3]"]
    
    ThreadContext["Thread Context\nDRx values"]
    
    DR0 --> DebugRegister0
    DR1 --> DebugRegister1
    DR2 --> DebugRegister2
    DR3 --> DebugRegister3
    
    DebugRegister0 --> ThreadContext
    DebugRegister1 --> ThreadContext
    DebugRegister2 --> ThreadContext
    DebugRegister3 --> ThreadContext
```

Hardware breakpoints are automatically applied to new threads and persist across thread context switches.

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:288-302](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:692-835]()

## Thread Synchronization

The debug loop implements advanced thread synchronization features for Windows 10+ systems using `DBG_REPLY_LATER`.

### Synchronized Single Stepping

When single-stepping is active, the system suspends all other threads to ensure deterministic execution:

| Component | Purpose |
|-----------|---------|
| `ThreadBeingProcessed` | ID of thread currently being stepped |
| `SuspendedThreads` | Map of suspended thread IDs to thread data |
| `synchronizedStep` | Flag indicating single-step synchronization is active |

The synchronization process:
1. Detect single-step condition (trap flag set)
2. Suspend all threads except the one being processed
3. Process the single-step event
4. Resume suspended threads when processing completes

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:130-155](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:1271-1298]()

## Custom Callback System

The debug loop provides extensive callback support through the `DBGCustomHandler` structure:

### Handler Categories

| Handler Type | Purpose |
|-------------|---------|
| `chDebugEvent` | General debug event preprocessing |
| `chCreateProcess` | Process creation events |
| `chExitProcess` | Process termination events |
| `chCreateThread` | Thread creation events |
| `chExitThread` | Thread termination events |
| `chLoadDll` | DLL loading events |
| `chUnloadDll` | DLL unloading events |
| `chBreakPoint` | Breakpoint hit events |
| `chSingleStep` | Single-step events |
| `chAccessViolation` | Access violation exceptions |

Each callback receives appropriate event-specific data and can influence the debugging session's behavior.

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:158-162](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:243-247](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:592-596]()

## Memory Breakpoint Processing

Memory breakpoints use page protection mechanisms and require complex state management:

### Memory Breakpoint State Machine

```mermaid
stateDiagram-v2
    [*] --> PageProtected: "Set memory breakpoint"
    PageProtected --> ExceptionTriggered: "Memory access"
    ExceptionTriggered --> ValidateAccess: "Check access type"
    ValidateAccess --> RestoreProtection: "Valid breakpoint hit"
    ValidateAccess --> PassException: "Invalid access"
    RestoreProtection --> ExecuteCallback: "Call user callback"
    ExecuteCallback --> SingleStep: "Set trap flag"
    SingleStep --> ResetProtection: "After instruction"
    ResetProtection --> PageProtected: "Restore breakpoint"
    PassException --> [*]: "Let debuggee handle"
```

The system maintains `MemoryBreakpointPages` to track page-level protection states and validates that exceptions are caused by legitimate breakpoint hits rather than application-generated faults.

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:848-1074]()

---

# Page: Debugger State Management

# Debugger State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Debugger.cpp](TitanEngine/Global.Debugger.cpp)
- [TitanEngine/Global.Debugger.h](TitanEngine/Global.Debugger.h)
- [TitanEngine/TitanEngine.Debugger.Control.cpp](TitanEngine/TitanEngine.Debugger.Control.cpp)

</details>



This document covers the global state management system that tracks debugging sessions, process lifecycle, and execution control within TitanEngine. The debugger state management system maintains the current debugging context, handles process attachment/detachment states, and coordinates stepping operations across the debugging framework.

For information about the debug event processing loop, see [Debug Loop and Event Processing](#3.1). For details about breakpoint-specific state, see [Breakpoint Management](#3.3). For CPU context structures, see [CPU Context and Data Structures](#3.4).

## Core State Variables

The debugger state is managed through a collection of global variables defined in [Global.Debugger.cpp:7-44]() that track the current debugging session:

### Process and Session State

| Variable | Type | Purpose |
|----------|------|---------|
| `dbgProcessInformation` | `PROCESS_INFORMATION` | Main process being debugged |
| `DBGEvent` | `DEBUG_EVENT` | Current Windows debug event |
| `DebugAttachedToProcess` | `bool` | Whether attached to existing process |
| `engineProcessIsNowDetached` | `bool` | Process detachment status |
| `engineFileIsBeingDebugged` | `bool` | File debugging mode status |

### Debug Control State

| Variable | Type | Purpose |
|----------|------|---------|
| `DBGCode` | `DWORD` | Next debug continuation status |
| `ProcessExitCode` | `DWORD` | Exit code from terminated process |
| `myDBGCustomHandler` | `CustomHandler` | Custom debug event handlers |
| `expertDebug` | `ExpertDebug` | Expert debugging configuration |

### Hardware and Module State

| Variable | Type | Purpose |
|----------|------|---------|
| `DebugRegister[4]` | `HARDWARE_DATA` | Hardware breakpoint registers |
| `DebugModuleImageBase` | `ULONG_PTR` | Base address of debug module |
| `DebugDebuggingDLLBase` | `ULONG_PTR` | Base address of DLL being debugged |

**Debugger State Architecture**
```mermaid
graph TB
    subgraph "Process State"
        dbgProcessInformation["dbgProcessInformation<br/>PROCESS_INFORMATION"]
        DBGEvent["DBGEvent<br/>DEBUG_EVENT"]
        ProcessExitCode["ProcessExitCode<br/>DWORD"]
    end
    
    subgraph "Session Flags"
        DebugAttachedToProcess["DebugAttachedToProcess<br/>bool"]
        engineProcessIsNowDetached["engineProcessIsNowDetached<br/>bool"] 
        engineFileIsBeingDebugged["engineFileIsBeingDebugged<br/>bool"]
        DebugDebuggingDLL["DebugDebuggingDLL<br/>bool"]
    end
    
    subgraph "Control State"
        DBGCode["DBGCode<br/>DWORD"]
        myDBGCustomHandler["myDBGCustomHandler<br/>CustomHandler"]
        expertDebug["expertDebug<br/>ExpertDebug"]
    end
    
    subgraph "Hardware State"
        DebugRegister["DebugRegister[4]<br/>HARDWARE_DATA"]
        DebugModuleImageBase["DebugModuleImageBase<br/>ULONG_PTR"]
    end
    
    dbgProcessInformation --> DBGEvent
    DBGEvent --> ProcessExitCode
    DebugAttachedToProcess --> engineProcessIsNowDetached
    engineFileIsBeingDebugged --> DebugDebuggingDLL
    DBGCode --> myDBGCustomHandler
```

Sources: [Global.Debugger.cpp:7-44](), [Global.Debugger.h:7-44]()

## Step Control State Management

The stepping system maintains its own state variables to coordinate single-step, step-over, and step-out operations:

### Step State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `engineStepActive` | `bool` | Whether stepping is currently active |
| `engineStepCount` | `DWORD` | Remaining steps in multi-step operation |
| `engineStepCallBack` | `LPVOID` | Callback function for step completion |
| `DebugStepFinal` | `bool` | Final step flag for step-out operations |
| `StepOutCallBack` | `LPVOID` | Callback for step-out completion |
| `engineStepActiveCr` | `CRITICAL_SECTION` | Thread synchronization for stepping |

The step control functions in [TitanEngine.Debugger.Control.cpp:38-97]() coordinate these state variables:

- `StepInto()` sets the trap flag and activates stepping mode
- `StepOver()` uses breakpoints for call/rep instructions  
- `StepOut()` implements recursive stepping until return instruction
- `SingleStep()` manages multi-step operations with count tracking

**Step Control State Flow**
```mermaid
stateDiagram-v2
    [*] --> Idle: "engineStepActive = false"
    Idle --> StepInto: "StepInto() called"
    Idle --> StepOver: "StepOver() called"
    Idle --> StepOut: "StepOut() called"
    
    StepInto --> Active: "Set trap flag<br/>engineStepActive = true"
    StepOver --> CheckInstruction: "Analyze instruction"
    CheckInstruction --> SetBreakpoint: "CALL/REP/PUSHF"
    CheckInstruction --> Active: "Other instructions"
    SetBreakpoint --> Idle: "Breakpoint set"
    
    StepOut --> StepOutActive: "DebugStepFinal set<br/>StepOutCallBack set"
    StepOutActive --> CheckReturn: "StepOutStepCallBack()"
    CheckReturn --> Complete: "RET instruction"
    CheckReturn --> StepOutActive: "Continue stepping"
    
    Active --> ProcessStep: "Trap flag exception"
    ProcessStep --> CountCheck: "engineStepCount check"
    CountCheck --> Complete: "Count reached 0"
    CountCheck --> Active: "Continue stepping"
    Complete --> Idle: "Callback executed<br/>engineStepActive = false"
```

Sources: [TitanEngine.Debugger.Control.cpp:38-97](), [Global.Debugger.cpp:32-43]()

## Process Lifecycle State Management

The debugger tracks process lifecycle through several key state transitions managed by the `ForceClose()` function in [TitanEngine.Debugger.Control.cpp:9-36]():

### State Cleanup Operations

1. **Process List Management**: Clears `hListProcess` vector containing `PROCESS_ITEM_DATA` structures
2. **Thread List Management**: Calls `ClearThreadList()` to clean thread tracking
3. **Library List Management**: Unmaps file views and closes handles for loaded libraries
4. **Process Information Reset**: Zeros `dbgProcessInformation` structure
5. **DLL Cleanup**: Removes temporary debugger DLL files when `DebugDebuggingDLL` is true

### Debug Session State Variables

| Variable | Type | State Tracking |
|----------|------|----------------|
| `tlsCallBackList` | `std::vector<ULONG_PTR>` | TLS callback addresses |
| `hListProcess` | `std::vector<PROCESS_ITEM_DATA>` | Attached process information |
| `DebugDebuggingDLLFullFileName` | `wchar_t*` | Full path of DLL being debugged |
| `szDebuggerName[512]` | `wchar_t` | Debugger instance name |

### Debug Continuation State

The `SetNextDbgContinueStatus()` function in [TitanEngine.Debugger.Control.cpp:99-109]() manages how debug events are continued:

```cpp
if(SetDbgCode != DBG_CONTINUE)
{
    DBGCode = DBG_EXCEPTION_NOT_HANDLED;
}
else
{
    DBGCode = DBG_CONTINUE;
}
```

**Process Lifecycle State Management**
```mermaid
flowchart TD
    Start[/"Debug Session Start"/] --> InitVars["Initialize State Variables<br/>dbgProcessInformation<br/>DBGEvent<br/>engineStepActive = false"]
    
    InitVars --> AttachCheck{Attach vs Launch}
    AttachCheck -->|Attach| SetAttached["DebugAttachedToProcess = true<br/>DebugActiveProcess_()"]
    AttachCheck -->|Launch| SetLaunched["DebugAttachedToProcess = false<br/>InitDebugExW()"]
    
    SetAttached --> ActiveDebugging["Active Debugging State<br/>engineFileIsBeingDebugged = true"]
    SetLaunched --> ActiveDebugging
    
    ActiveDebugging --> ProcessEvents["Process Debug Events<br/>Update DBGEvent<br/>Manage stepping state"]
    
    ProcessEvents --> ExitCheck{Process Exit?}
    ExitCheck -->|No| ProcessEvents
    ExitCheck -->|Yes| Cleanup["ForceClose() called"]
    
    Cleanup --> ClearProcessList["ClearProcessList()"]
    ClearProcessList --> ClearThreadList["ClearThreadList()"]
    ClearThreadList --> ClearLibraryList["ClearLibraryList()"]
    ClearLibraryList --> ResetFlags["engineProcessIsNowDetached = true<br/>DebugDebuggingDLL = false"]
    ResetFlags --> End[/"Session Terminated"/]
```

Sources: [TitanEngine.Debugger.Control.cpp:9-36](), [Global.Debugger.cpp:84-102]()

## Thread Safety and Synchronization

The debugger state management implements thread safety through critical sections, particularly for the stepping system:

### Critical Section Usage

The `engineStepActiveCr` critical section in [Global.Debugger.cpp:43]() protects stepping operations:

```cpp
EnterCriticalSection(&engineStepActiveCr);
if (!engineStepActive)
{
    // Stepping logic protected by critical section
    engineStepActive = true;
    engineStepCallBack = StepCallBack;
}
LeaveCriticalSection(&engineStepActiveCr);
```

This prevents race conditions when multiple threads attempt to initiate stepping operations concurrently.

### State Reset Operations

The `DebuggerReset()` function in [Global.Debugger.cpp:84-92]() provides atomic state cleanup:

- Resets custom handler structures if `engineResetCustomHandler` is enabled
- Clears breakpoint buffer using vector swap technique for efficient memory cleanup
- Clears memory breakpoint page mapping

**State Synchronization Architecture**
```mermaid
graph TB
    subgraph "Thread Safety"
        engineStepActiveCr["engineStepActiveCr<br/>CRITICAL_SECTION"]
        StepInto["StepInto()"]
        StepOver["StepOver()"]
        StepOut["StepOut()"]
    end
    
    subgraph "State Reset"
        DebuggerReset["DebuggerReset()"]
        ClearProcessList["ClearProcessList()"]
        ClearThreadList["ClearThreadList()"]
        ClearTlsCallBackList["ClearTlsCallBackList()"]
    end
    
    subgraph "Protected State"
        engineStepActive["engineStepActive<br/>bool"]
        engineStepCallBack["engineStepCallBack<br/>LPVOID"]
        engineStepCount["engineStepCount<br/>DWORD"]
    end
    
    engineStepActiveCr --> StepInto
    engineStepActiveCr --> StepOver  
    engineStepActiveCr --> StepOut
    StepInto --> engineStepActive
    StepOver --> engineStepActive
    StepOut --> engineStepActive
    
    DebuggerReset --> ClearProcessList
    DebuggerReset --> ClearThreadList
    DebuggerReset --> ClearTlsCallBackList
```

Sources: [TitanEngine.Debugger.Control.cpp:40-68](), [Global.Debugger.cpp:84-102]()

---

# Page: Breakpoint Management

# Breakpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Breakpoints.cpp](TitanEngine/Global.Breakpoints.cpp)
- [TitanEngine/Global.Breakpoints.h](TitanEngine/Global.Breakpoints.h)
- [TitanEngine/TitanEngine.Breakpoints.cpp](TitanEngine/TitanEngine.Breakpoints.cpp)
- [TitanEngine/TitanEngine.Debugger.Memory.cpp](TitanEngine/TitanEngine.Debugger.Memory.cpp)

</details>



The Breakpoint Management system provides comprehensive breakpoint functionality for TitanEngine's debugging capabilities. This system handles four types of breakpoints: software breakpoints (INT3/UD2/Long INT3), hardware breakpoints (debug registers), memory breakpoints (page protection), and API breakpoints. It manages breakpoint lifecycle, integrates with memory operations to maintain breakpoint integrity, and provides thread-safe operations across all breakpoint types.

For information about the debug event processing that handles breakpoint hits, see [Debug Loop and Event Processing](#3.1). For details about CPU context and debug register management, see [CPU Context and Data Structures](#3.4).

## Breakpoint System Architecture

The breakpoint management system is built around several core components that work together to provide comprehensive breakpoint functionality:

```mermaid
graph TB
    subgraph "Public API Layer"
        SetBPX["SetBPX()"]
        SetMemBPX["SetMemoryBPX()"]
        SetHWBPX["SetHardwareBreakPoint()"]
        SetAPIBPX["SetAPIBreakPoint()"]
    end
    
    subgraph "Core Data Structures"
        BPBuffer["BreakPointBuffer<br/>std::vector&lt;BreakPointDetail&gt;"]
        MemBPPages["MemoryBreakpointPages<br/>std::unordered_map&lt;ULONG_PTR, MemoryBreakpointPageDetail&gt;"]
        DebugRegs["DebugRegister[4]<br/>Hardware BP State"]
    end
    
    subgraph "Breakpoint Types"
        SoftBP["Software Breakpoints<br/>INT3/UD2/Long INT3"]
        HardBP["Hardware Breakpoints<br/>DR0-DR3 Registers"]
        MemBP["Memory Breakpoints<br/>Page Protection"]
        APIBP["API Breakpoints<br/>Dynamic Resolution"]
    end
    
    subgraph "Memory Integration"
        ReadFilter["BreakPointPostReadFilter()"]
        WritePreFilter["BreakPointPreWriteFilter()"]
        WritePostFilter["BreakPointPostWriteFilter()"]
        MemReadSafe["MemoryReadSafe()"]
        MemWriteSafe["MemoryWriteSafe()"]
    end
    
    subgraph "Synchronization"
        LockBPBuffer["LockBreakPointBuffer<br/>CriticalSection"]
        LockMemProtect["LockMemoryProtection<br/>CriticalSection"]
    end
    
    SetBPX --> SoftBP
    SetMemBPX --> MemBP
    SetHWBPX --> HardBP
    SetAPIBPX --> APIBP
    
    SoftBP --> BPBuffer
    MemBP --> BPBuffer
    MemBP --> MemBPPages
    HardBP --> DebugRegs
    APIBP --> BPBuffer
    
    MemReadSafe --> ReadFilter
    MemWriteSafe --> WritePreFilter
    MemWriteSafe --> WritePostFilter
    
    ReadFilter --> BPBuffer
    WritePreFilter --> BPBuffer
    WritePostFilter --> BPBuffer
    
    BPBuffer --> LockBPBuffer
    MemBPPages --> LockBPBuffer
    MemReadSafe --> LockMemProtect
    MemWriteSafe --> LockMemProtect
```

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:1-997](), [TitanEngine/Global.Breakpoints.cpp:1-291](), [TitanEngine/Global.Breakpoints.h:1-26]()

## Breakpoint Data Structures

The system uses several key data structures to manage breakpoint state and configuration:

```mermaid
classDiagram
    class BreakPointDetail {
        +ULONG_PTR BreakPointAddress
        +DWORD BreakPointType
        +DWORD BreakPointSize
        +BYTE BreakPointActive
        +BYTE AdvancedBreakPointType
        +BYTE OriginalByte[10]
        +BYTE MemoryBpxRestoreOnHit
        +ULONG_PTR ExecuteCallBack
    }
    
    class MemoryBreakpointPageDetail {
        +DWORD origProtect
        +DWORD newProtect
        +int accessBps
        +int readBps
        +int writeBps
        +int executeBps
    }
    
    class DR7 {
        +HWBP_MODE HWBP_MODE[4]
        +HWBP_SIZE HWBP_SIZE[4]
        +HWBP_TYPE HWBP_TYPE[4]
    }
    
    class DebugRegisterData {
        +bool DrxEnabled
        +ULONG_PTR DrxBreakAddress
        +DWORD DrxBreakPointType
        +DWORD DrxBreakPointSize
        +ULONG_PTR DrxCallBack
        +bool DrxExecution
    }
    
    BreakPointDetail --> MemoryBreakpointPageDetail: "memory BPs use"
    DR7 --> DebugRegisterData: "configures"
```

| Field | Purpose | Values |
|-------|---------|--------|
| `BreakPointType` | Breakpoint category | `UE_BREAKPOINT`, `UE_SINGLESHOOT`, `UE_MEMORY`, `UE_MEMORY_READ/WRITE/EXECUTE` |
| `AdvancedBreakPointType` | Software BP variant | `UE_BREAKPOINT_INT3`, `UE_BREAKPOINT_UD2`, `UE_BREAKPOINT_LONG_INT3` |
| `BreakPointActive` | Current state | `UE_BPXACTIVE`, `UE_BPXINACTIVE` |
| `OriginalByte` | Preserved code | Original bytes before BP installation |

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:202-263](), [TitanEngine/Global.Breakpoints.cpp:5-6]()

## Software Breakpoint Management

Software breakpoints modify target process memory by replacing instructions with interrupt opcodes. The system supports three variants with different instruction sizes:

### Breakpoint Types and Configuration

```mermaid
graph LR
    subgraph "Breakpoint Options"
        DefaultType["engineDefaultBreakPointType<br/>Global Default"]
        SetBPXOptions["SetBPXOptions()<br/>Configure Default"]
    end
    
    subgraph "Software BP Types"
        INT3["INT3 (0xCC)<br/>1 byte"]
        UD2["UD2 (0x0F 0x0B)<br/>2 bytes"]
        LongINT3["Long INT3 (0xCD 0x03)<br/>2 bytes"]
    end
    
    subgraph "Operations"
        SetBPX["SetBPX()<br/>Install BP"]
        EnableBPX["EnableBPX()<br/>Activate BP"]
        DisableBPX["DisableBPX()<br/>Deactivate BP"]
        DeleteBPX["DeleteBPX()<br/>Remove BP"]
        IsBPXEnabled["IsBPXEnabled()<br/>Check State"]
    end
    
    DefaultType --> INT3
    DefaultType --> UD2
    DefaultType --> LongINT3
    
    SetBPXOptions --> DefaultType
    
    SetBPX --> EnableBPX
    EnableBPX --> DisableBPX
    DisableBPX --> DeleteBPX
```

The system maintains static breakpoint opcode definitions:

- `INT3BreakPoint = 0xCC` - Single byte interrupt
- `UD2BreakPoint[2] = {0x0F, 0x0B}` - Undefined instruction  
- `INT3LongBreakPoint[2] = {0xCD, 0x03}` - Two-byte interrupt

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:10-25](), [TitanEngine/TitanEngine.Breakpoints.cpp:175-275]()

### Software Breakpoint Lifecycle

The software breakpoint lifecycle involves careful memory management and state tracking:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant SetBPX as "SetBPX()"
    participant Memory as "Process Memory"
    participant BPBuffer as "BreakPointBuffer"
    
    Client->>SetBPX: "SetBPX(addr, type, callback)"
    SetBPX->>BPBuffer: "Check existing BP at addr"
    alt "BP exists and inactive"
        SetBPX->>SetBPX: "Call EnableBPX(addr)"
    else "New breakpoint"
        SetBPX->>Memory: "VirtualProtectEx(PAGE_EXECUTE_READWRITE)"
        SetBPX->>Memory: "ReadProcessMemory(original bytes)"
        SetBPX->>Memory: "WriteProcessMemory(BP opcode)"
        SetBPX->>Memory: "FlushInstructionCache()"
        SetBPX->>BPBuffer: "push_back(NewBreakPoint)"
        SetBPX->>Memory: "VirtualProtectEx(restore protection)"
    end
```

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:175-275](), [TitanEngine/TitanEngine.Breakpoints.cpp:62-133]()

## Hardware Breakpoint Management

Hardware breakpoints use CPU debug registers DR0-DR3 for execution, read, or write monitoring without modifying target memory. The system manages debug register allocation and configuration across all threads:

### Debug Register Management

```mermaid
graph TB
    subgraph "Debug Registers"
        DR0["DR0<br/>Address Register 0"]
        DR1["DR1<br/>Address Register 1"] 
        DR2["DR2<br/>Address Register 2"]
        DR3["DR3<br/>Address Register 3"]
        DR7["DR7<br/>Control Register"]
    end
    
    subgraph "DR7 Configuration"
        EnableBits["Enable Bits<br/>L0,G0,L1,G1,L2,G2,L3,G3"]
        TypeBits["Type Bits<br/>00=Execute, 01=Write, 11=ReadWrite"]
        SizeBits["Size Bits<br/>00=1byte, 01=2byte, 11=4byte, 10=8byte"]
    end
    
    subgraph "Operations"
        SetHWBP["SetHardwareBreakPoint()"]
        SetHWBPEx["SetHardwareBreakPointEx()"] 
        DelHWBP["DeleteHardwareBreakPoint()"]
        GetUnused["GetUnusedHardwareBreakPointRegister()"]
    end
    
    subgraph "State Management"
        DebugRegArray["DebugRegister[4]<br/>Global State Array"]
        ThreadList["hListThread<br/>Thread Handle List"]
    end
    
    DR0 --> DR7
    DR1 --> DR7  
    DR2 --> DR7
    DR3 --> DR7
    
    DR7 --> EnableBits
    DR7 --> TypeBits
    DR7 --> SizeBits
    
    SetHWBP --> DebugRegArray
    SetHWBP --> ThreadList
    DelHWBP --> DebugRegArray
    GetUnused --> DebugRegArray
```

### Hardware Breakpoint Types and Constraints

| Type | Constant | DR7 Type Bits | Size Constraint |
|------|----------|---------------|-----------------|
| Execute | `UE_HARDWARE_EXECUTE` | 00 | 1 byte only |
| Write | `UE_HARDWARE_WRITE` | 01 | 1,2,4,8 bytes |
| Read/Write | `UE_HARDWARE_READWRITE` | 11 | 1,2,4,8 bytes |

Address alignment requirements:
- 2-byte: Address must be even (`(address % 2) == 0`)
- 4-byte: Address must be 4-byte aligned (`(address % 4) == 0`) 
- 8-byte: Address must be 8-byte aligned (`(address % 8) == 0`)

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:646-928](), [TitanEngine/Global.Breakpoints.cpp:8-113]()

## Memory Breakpoint Management

Memory breakpoints use page protection mechanisms to trap memory access. The system modifies page permissions and tracks multiple breakpoints per page:

### Memory Breakpoint Page Management

```mermaid
graph TB
    subgraph "Memory Breakpoint Process"
        SetMemBPX["SetMemoryBPXEx()"]
        CheckOverlap["Check BP Overlap"]
        PageCalc["Calculate Affected Pages<br/>ALIGN_DOWN_BY/ALIGN_UP_BY"]
        ProtectCalc["Calculate New Protection<br/>GetPageProtectionForMemoryBreakpoint()"]
        ApplyProtect["VirtualProtectEx()"]
        UpdateMap["Update MemoryBreakpointPages"]
    end
    
    subgraph "Page Protection Strategy"
        DEPCheck["IsDepEnabled()<br/>Check DEP Status"]
        GuardPage["PAGE_GUARD<br/>General Access"]
        NoAccess["PAGE_NOACCESS<br/>Alternative Mode"]
        RemoveExec["Remove Execute<br/>DEP-based Execute BP"]
        RemoveWrite["Remove Write<br/>Write BP"]
    end
    
    subgraph "Per-Page Counters"
        AccessBPs["accessBps<br/>UE_MEMORY count"]
        ReadBPs["readBps<br/>UE_MEMORY_READ count"] 
        WriteBPs["writeBps<br/>UE_MEMORY_WRITE count"]
        ExecBPs["executeBps<br/>UE_MEMORY_EXECUTE count"]
    end
    
    SetMemBPX --> CheckOverlap
    CheckOverlap --> PageCalc
    PageCalc --> ProtectCalc
    ProtectCalc --> DEPCheck
    ProtectCalc --> GuardPage
    ProtectCalc --> NoAccess
    ProtectCalc --> RemoveExec
    ProtectCalc --> RemoveWrite
    ProtectCalc --> ApplyProtect
    ApplyProtect --> UpdateMap
    
    UpdateMap --> AccessBPs
    UpdateMap --> ReadBPs
    UpdateMap --> WriteBPs
    UpdateMap --> ExecBPs
```

### Memory Breakpoint Protection Logic

The system chooses page protection based on breakpoint types and DEP status:

| Breakpoint Type | DEP Permanent | Protection Strategy |
|-----------------|---------------|-------------------|
| `UE_MEMORY` (access) | Any | `PAGE_GUARD` or `PAGE_NOACCESS` |
| `UE_MEMORY_READ` | Any | `PAGE_GUARD` or `PAGE_NOACCESS` |
| `UE_MEMORY_EXECUTE` | Yes | Remove execute permission |
| `UE_MEMORY_EXECUTE` | No | `PAGE_GUARD` or `PAGE_NOACCESS` |  
| `UE_MEMORY_WRITE` | Any | Remove write permission |

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:437-639](), [TitanEngine/Global.Breakpoints.cpp:187-291]()

## API Breakpoint Management

API breakpoints automatically resolve function addresses and handle API forwarding. The system supports breakpoints at function entry points or return addresses:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant SetAPIBP as "SetAPIBreakPoint()"
    participant Resolver as "EngineGetProcAddressRemote()"
    participant Disasm as "StaticLengthDisassemble()"
    participant SetBPX as "SetBPX()"
    
    Client->>SetAPIBP: "SetAPIBreakPoint(dll, api, type, place, callback)"
    SetAPIBP->>Resolver: "Resolve API address"
    
    alt "kernel32.dll API"
        SetAPIBP->>Resolver: "Check kernelbase.dll forwarding"
        SetAPIBP->>Disasm: "Search for JMP [address] pattern"
        Note over SetAPIBP: "Handle API forwarding to KernelBase"
    end
    
    alt "UE_APIEND placement"
        SetAPIBP->>Disasm: "Search for RET instruction"
        loop "Find RET"
            SetAPIBP->>Disasm: "StaticLengthDisassemble()"
            Note over SetAPIBP: "Look for 0xC3 or 0xC2 opcodes"
        end
    end
    
    SetAPIBP->>SetBPX: "SetBPX(resolved_address, type, callback)"
```

The API breakpoint system handles Windows API forwarding, particularly from `kernel32.dll` to `kernelbase.dll` in modern Windows versions. It uses pattern matching to detect forwarding jump tables and resolves to the actual implementation.

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:315-435]()

## Memory Operation Integration

The breakpoint system integrates with memory operations to maintain breakpoint integrity. When memory is read or written, the system filters breakpoint opcodes to provide transparent operation:

### Memory Operation Breakpoint Filtering

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant MemWrite as "MemoryWriteSafe()"
    participant PreFilter as "BreakPointPreWriteFilter()"
    participant WinAPI as "WriteProcessMemory()"
    participant PostFilter as "BreakPointPostWriteFilter()"
    participant MemRead as "MemoryReadSafe()"
    participant ReadFilter as "BreakPointPostReadFilter()"
    
    Client->>MemWrite: "MemoryWriteSafe(addr, data, size)"
    MemWrite->>PreFilter: "Disable overlapping BPs"
    Note over PreFilter: "DisableBPX() for affected BPs"
    MemWrite->>WinAPI: "WriteProcessMemory()"
    MemWrite->>PostFilter: "Re-enable BPs"
    Note over PostFilter: "EnableBPX() for affected BPs"
    
    Client->>MemRead: "MemoryReadSafe(addr, buffer, size)"
    MemRead->>WinAPI: "ReadProcessMemory()"
    MemRead->>ReadFilter: "Replace BP opcodes with original bytes"
    Note over ReadFilter: "Transparent BP filtering"
```

### Filter Implementation Details

The filtering system operates on overlapping address ranges:

```cpp
// Pseudocode for BreakPointPostReadFilter logic
for each active software breakpoint {
    if (breakpoint.address intersects read_range) {
        replace opcode bytes with original bytes in read buffer
    }
}
```

The write filters handle breakpoint preservation:
- **Pre-write**: Disable any software breakpoints that overlap the write region
- **Post-write**: Re-enable the disabled breakpoints, reading new original bytes if needed

Sources: [TitanEngine/TitanEngine.Debugger.Memory.cpp:326-463](), [TitanEngine/Global.Breakpoints.cpp:115-185]()

## Thread Safety and Synchronization

The breakpoint system uses critical sections to ensure thread-safe operations across multiple debugging threads:

```mermaid
graph TB
    subgraph "Critical Section Locks"
        LockBPBuffer["LockBreakPointBuffer<br/>Protects BreakPointBuffer"]
        LockMemProtect["LockMemoryProtection<br/>Protects VirtualProtectEx calls"]
    end
    
    subgraph "Protected Operations"
        BPOperations["• SetBPX/EnableBPX/DisableBPX<br/>• DeleteBPX/RemoveAllBreakPoints<br/>• SetMemoryBPX/RemoveMemoryBPX<br/>• Memory operation filters"]
        MemOperations["• MemoryReadSafe<br/>• MemoryWriteSafe<br/>• VirtualProtectEx sequences"]
    end
    
    subgraph "Data Structures"
        BPBuffer["BreakPointBuffer<br/>std::vector"]
        MemBPPages["MemoryBreakpointPages<br/>std::unordered_map"]
    end
    
    LockBPBuffer --> BPOperations
    LockMemProtect --> MemOperations
    
    BPOperations --> BPBuffer
    BPOperations --> MemBPPages
```

### Critical Section Usage Patterns

| Operation | Lock Used | Scope |
|-----------|-----------|-------|
| `SetBPX()` | `LockBreakPointBuffer` | Entire function |
| `SetMemoryBPXEx()` | `LockBreakPointBuffer` | Entire function |
| `MemoryWriteSafe()` | `LockBreakPointBuffer` | Filter operations only |
| `MemoryReadSafe()` | `LockMemoryProtection` | VirtualProtectEx sequence |

The `CriticalSectionLocker` RAII class ensures proper lock cleanup even when exceptions occur or early returns happen.

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:29](), [TitanEngine/TitanEngine.Debugger.Memory.cpp:353](), [TitanEngine/Global.Breakpoints.cpp:117]()

## Bulk Breakpoint Operations

The system provides bulk operations for managing multiple breakpoints simultaneously:

```mermaid
flowchart TD
    RemoveAll["RemoveAllBreakPoints(option)"]
    
    subgraph "Options"
        RemoveAllOpt["UE_OPTION_REMOVEALL<br/>Delete all breakpoints"]
        DisableAllOpt["UE_OPTION_DISABLEALL<br/>Disable all breakpoints"]
        RemoveDisabledOpt["UE_OPTION_REMOVEALLDISABLED<br/>Delete inactive breakpoints"]
        RemoveEnabledOpt["UE_OPTION_REMOVEALLENABLED<br/>Delete active breakpoints"]
    end
    
    subgraph "Actions"
        DeleteSoft["DeleteBPX() for software BPs"]
        RemoveMem["RemoveMemoryBPX() for memory BPs"]
        DeleteHW["DeleteHardwareBreakPoint() for HW BPs"]
        DisableSoft["DisableBPX() for software BPs"]
    end
    
    RemoveAll --> RemoveAllOpt
    RemoveAll --> DisableAllOpt
    RemoveAll --> RemoveDisabledOpt
    RemoveAll --> RemoveEnabledOpt
    
    RemoveAllOpt --> DeleteSoft
    RemoveAllOpt --> RemoveMem
    RemoveAllOpt --> DeleteHW
    
    DisableAllOpt --> DisableSoft
    DisableAllOpt --> RemoveMem
    
    RemoveDisabledOpt --> DeleteSoft
    RemoveEnabledOpt --> DeleteSoft
```

The bulk operations iterate through `BreakPointBuffer` in reverse order (from end to beginning) to avoid iterator invalidation when removing elements during iteration.

Sources: [TitanEngine/TitanEngine.Breakpoints.cpp:930-997]()

---

# Page: CPU Context and Data Structures

# CPU Context and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [SDK/C/TitanEngine.h](SDK/C/TitanEngine.h)
- [TitanEngine/Global.Engine.Context.cpp](TitanEngine/Global.Engine.Context.cpp)
- [TitanEngine/Global.Engine.Context.h](TitanEngine/Global.Engine.Context.h)
- [TitanEngine/TitanEngine.Debugger.Context.cpp](TitanEngine/TitanEngine.Debugger.Context.cpp)
- [TitanEngine/stdafx.h](TitanEngine/stdafx.h)

</details>



This document covers TitanEngine's CPU context management system and the core data structures used to represent processor state during debugging operations. The system provides a unified interface for accessing CPU registers, FPU state, and extended processor features across x86 and x64 architectures.

For information about breakpoint management and memory operations that use these context structures, see [Breakpoint Management](#3.3). For details about the debugging event loop that manipulates CPU context, see [Debug Loop and Event Processing](#3.1).

## Purpose and Scope

TitanEngine's context system abstracts the differences between Windows x86 and x64 `CONTEXT` structures, providing a consistent interface for register access and CPU state management. The system handles:

- General-purpose, segment, and debug registers
- x87 FPU and MMX registers  
- SSE/AVX/AVX-512 SIMD registers
- Conversion between Windows native `CONTEXT` and TitanEngine's unified format
- Architecture-specific register access patterns

## Core Context Structure

### TITAN_ENGINE_CONTEXT_t

The central data structure is `TITAN_ENGINE_CONTEXT_t`, defined in [TitanEngine/stdafx.h:153-197](). This structure unifies CPU state representation across architectures:

```mermaid
classDiagram
    class TITAN_ENGINE_CONTEXT_t {
        +ULONG_PTR cax, ccx, cdx, cbx
        +ULONG_PTR csp, cbp, csi, cdi
        +ULONG_PTR r8-r15 (x64 only)
        +ULONG_PTR cip, eflags
        +unsigned short gs,fs,es,ds,cs,ss
        +ULONG_PTR dr0-dr3, dr6, dr7
        +BYTE RegisterArea[80]
        +x87FPU_t x87fpu
        +DWORD MxCsr
        +XmmRegister_t XmmRegisters[]
        +YmmRegister_t YmmRegisters[]
    }
    
    class TITAN_ENGINE_CONTEXT_AVX512_t {
        +ZmmRegister_t ZmmRegisters[]
        +ULONGLONG Opmask[8]
    }
    
    class x87FPU_t {
        +WORD ControlWord, StatusWord, TagWord
        +DWORD ErrorOffset, ErrorSelector
        +DWORD DataOffset, DataSelector
        +DWORD Cr0NpxState
    }
    
    class XmmRegister_t {
        +ULONGLONG Low
        +LONGLONG High
    }
    
    class YmmRegister_t {
        +XmmRegister_t Low
        +XmmRegister_t High
    }
    
    class ZmmRegister_t {
        +YmmRegister_t Low
        +YmmRegister_t High
    }
    
    TITAN_ENGINE_CONTEXT_t --> x87FPU_t
    TITAN_ENGINE_CONTEXT_t --> XmmRegister_t
    TITAN_ENGINE_CONTEXT_t --> YmmRegister_t
    TITAN_ENGINE_CONTEXT_AVX512_t --> ZmmRegister_t
    YmmRegister_t --> XmmRegister_t
    ZmmRegister_t --> YmmRegister_t
```

**Architecture Differences**: The structure conditionally includes x64-specific registers (`r8`-`r15`) and adjusts array sizes for SIMD registers (16 registers on x64, 8 on x86).

Sources: [TitanEngine/stdafx.h:153-207](), [SDK/C/TitanEngine.h:631-685]()

### Register Type Definitions

TitanEngine defines hierarchical register types to handle different SIMD instruction sets:

| Register Type | Size | Purpose |
|---------------|------|---------|
| `XmmRegister_t` | 16 bytes | SSE/SSE2 128-bit registers |
| `YmmRegister_t` | 32 bytes | AVX 256-bit registers (contains XMM) |
| `ZmmRegister_t` | 64 bytes | AVX-512 512-bit registers (contains YMM) |
| `x87FPURegister_t` | 10 bytes + metadata | x87 floating-point registers |

Sources: [TitanEngine/stdafx.h:116-139]()

## Register Access System

### Register Identification Constants

TitanEngine uses numeric constants to identify registers in API calls, defined in [TitanEngine/stdafx.h:647-748]():

```mermaid
graph TB
    subgraph "General Purpose Registers"
        UE_EAX["UE_EAX (1)"]
        UE_EBX["UE_EBX (2)"]
        UE_ECX["UE_ECX (3)"]
        UE_EDX["UE_EDX (4)"]
        UE_ESP["UE_ESP (8)"]
        UE_EIP["UE_EIP (9)"]
    end
    
    subgraph "x64 Extended Registers"
        UE_RAX["UE_RAX (17)"]
        UE_R8["UE_R8 (27)"]
        UE_R15["UE_R15 (34)"]
    end
    
    subgraph "Debug Registers"
        UE_DR0["UE_DR0 (11)"]
        UE_DR7["UE_DR7 (16)"]
    end
    
    subgraph "SIMD Registers"
        UE_XMM0["UE_XMM0 (63)"]
        UE_XMM15["UE_XMM15 (78)"]
        UE_YMM0["UE_YMM0 (87)"]
        UE_YMM15["UE_YMM15 (102)"]
    end
    
    subgraph "Architecture Aliases"
        UE_CIP["UE_CIP (35)"]
        UE_CSP["UE_CSP (36)"]
    end
    
    UE_CIP -.-> UE_EIP
    UE_CIP -.-> UE_R8
    UE_CSP -.-> UE_ESP
```

**Architecture Abstraction**: `UE_CIP` and `UE_CSP` provide architecture-neutral access to instruction pointer and stack pointer, mapping to `EIP`/`RIP` and `ESP`/`RSP` respectively.

Sources: [TitanEngine/stdafx.h:647-748](), [SDK/C/TitanEngine.h:217-323]()

### Context Access Functions

The register access system provides multiple levels of granularity:

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant API as "GetContextData"
    participant APIEx as "GetContextDataEx"
    participant Internal as "_GetFullContextDataEx"
    participant Windows as "Windows GetThreadContext"
    
    Client->>API: GetContextData(UE_EAX)
    API->>APIEx: GetContextDataEx(hThread, UE_EAX)
    APIEx->>Internal: _GetFullContextDataEx(hThread, context, false)
    Internal->>Windows: GetThreadContext(hThread, &CONTEXT)
    Windows-->>Internal: Windows CONTEXT
    Internal-->>APIEx: TITAN_ENGINE_CONTEXT_t
    APIEx-->>API: Extract specific register value
    API-->>Client: ULONG_PTR register value
```

**Function Hierarchy**:
- `GetContextData()` / `SetContextData()` - Single register access using current debug thread
- `GetContextDataEx()` / `SetContextDataEx()` - Single register access with explicit thread handle  
- `GetFullContextDataEx()` / `SetFullContextDataEx()` - Complete context access
- Internal `_GetFullContextDataEx()` / `_SetFullContextDataEx()` - Windows CONTEXT conversion

Sources: [TitanEngine/TitanEngine.Debugger.Context.cpp:350-356](), [TitanEngine/TitanEngine.Debugger.Context.cpp:95-348]()

## Windows API Integration

### Context Conversion Process

TitanEngine converts between its unified format and Windows-specific `CONTEXT` structures:

```mermaid
flowchart LR
    subgraph "TitanEngine Format"
        TitanContext["TITAN_ENGINE_CONTEXT_t"]
        AVXData["YmmRegisters[]"]
        FPUData["x87fpu + RegisterArea"]
    end
    
    subgraph "Windows x86"
        WinContext86["CONTEXT (x86)"]
        ExtRegs["ExtendedRegisters"]
        FloatSave["FloatSave"]
    end
    
    subgraph "Windows x64"
        WinContext64["CONTEXT (x64)"]
        FltSave["FltSave"]
        XmmRegs["XmmRegisters"]
    end
    
    subgraph "Extended State"
        XState["XSTATE (AVX)"]
        Kernel32["kernel32 XState APIs"]
    end
    
    TitanContext <--> WinContext86
    TitanContext <--> WinContext64
    AVXData <--> XState
    XState <--> Kernel32
    
    FPUData <--> FloatSave
    FPUData <--> FltSave
    AVXData <--> ExtRegs
    AVXData <--> XmmRegs
```

**Key Conversion Differences**:
- **x86**: Uses `ExtendedRegisters` array for XMM data, `FloatSave` for FPU
- **x64**: Uses dedicated `XmmRegisters` array, `FltSave` structure  
- **AVX**: Requires separate XSTATE API calls via dynamically loaded kernel32 functions
- **FPU Tag Words**: x64 requires conversion between FXSAVE and FSAVE tag word formats

Sources: [TitanEngine/Global.Engine.Context.cpp:137-239](), [TitanEngine/Global.Engine.Context.cpp:241-339]()

### Extended State Management

For AVX registers, TitanEngine dynamically loads Windows XSTATE APIs:

```mermaid
graph TB
    subgraph "Dynamic API Loading"
        GetEnabledXStateFeatures["_GetEnabledXStateFeatures"]
        InitializeContext["_InitializeContext"]
        LocateXStateFeature["_LocateXStateFeature"]
        SetXStateFeaturesMask["_SetXStateFeaturesMask"]
    end
    
    subgraph "AVX Context Flow"
        InitXState["InitXState()"]
        GetAVXContext["GetAVXContext()"]
        SetAVXContext["SetAVXContext()"]
    end
    
    InitXState --> GetEnabledXStateFeatures
    GetAVXContext --> LocateXStateFeature
    SetAVXContext --> SetXStateFeaturesMask
    
    GetAVXContext --> GetEnabledXStateFeatures
    SetAVXContext --> InitializeContext
```

**Feature Detection**: The system checks `XSTATE_MASK_AVX` to determine AVX support before attempting extended state operations.

Sources: [TitanEngine/Global.Engine.Context.h:15-25](), [TitanEngine/Global.Engine.Context.cpp:341-361](), [TitanEngine/TitanEngine.Debugger.Context.cpp:927-985]()

## Specialized Register Access

### FPU and MMX Register Handling

The x87/MMX register system requires special handling due to the floating-point stack model:

```mermaid
graph TB
    subgraph "x87 Stack Management"
        StatusWord["x87fpu.StatusWord"]
        TOPField["TOP field (bits 13-11)"]
        STValue["GetSTInTOPStackFromStatusWord()"]
    end
    
    subgraph "Register Area Mapping"
        RegisterArea["RegisterArea[80]"]
        PhysicalRegs["Physical registers (8 × 10 bytes)"]
        LogicalST["Logical ST(0)-ST(7)"]
    end
    
    subgraph "Access Functions"
        GetMMXRegisters["GetMMXRegisters()"]
        Getx87FPURegisters["Getx87FPURegisters()"]
        GetRegisterAreaOf87register["GetRegisterAreaOf87register()"]
    end
    
    StatusWord --> TOPField
    TOPField --> STValue
    STValue --> GetRegisterAreaOf87register
    RegisterArea --> PhysicalRegs
    PhysicalRegs --> LogicalST
    
    GetMMXRegisters --> GetRegisterAreaOf87register
    Getx87FPURegisters --> GetRegisterAreaOf87register
```

**Stack Pointer Calculation**: The TOP field in the status word determines which physical register corresponds to ST(0), requiring modulo-8 arithmetic to map logical register numbers to physical locations.

Sources: [TitanEngine/TitanEngine.Debugger.Context.cpp:9-38](), [TitanEngine/TitanEngine.Debugger.Context.cpp:754-865]()

## Supporting Data Structures

### Breakpoint Integration

Context structures integrate with the breakpoint system through several key data types:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `BreakPointDetail` | Software breakpoint state | `BreakPointAddress`, `OriginalByte`, `ExecuteCallBack` |
| `HARDWARE_DATA` | Hardware breakpoint config | `DrxBreakAddress`, `DrxBreakPointType`, `DrxBreakPointSize` |
| `DR7` | Debug register 7 decoder | `HWBP_MODE[]`, `HWBP_TYPE[]`, `HWBP_SIZE[]` |

**Debug Register Integration**: Hardware breakpoints directly manipulate `dr0`-`dr3` (addresses) and `dr6`/`dr7` (control/status) fields in `TITAN_ENGINE_CONTEXT_t`.

Sources: [TitanEngine/stdafx.h:254-312]()

### Thread and Process Context

Context operations integrate with thread management structures:

```mermaid
classDiagram
    class THREAD_ITEM_DATA {
        +HANDLE hThread
        +DWORD dwThreadId  
        +void* TebAddress
        +LONG Priority
        +ULONG ThreadState
    }
    
    class PROCESS_ITEM_DATA {
        +HANDLE hProcess
        +DWORD dwProcessId
        +HANDLE hThread
        +void* BaseOfImage
    }
    
    class TITAN_ENGINE_CONTEXT_t {
        +ULONG_PTR cip
        +ULONG_PTR csp
        +ULONG_PTR dr0_dr7
    }
    
    THREAD_ITEM_DATA --> TITAN_ENGINE_CONTEXT_t : "context operations"
    PROCESS_ITEM_DATA --> THREAD_ITEM_DATA : "contains threads"
```

**Thread Handle Management**: Context functions require `THREAD_GETSETSUSPEND` access rights, obtained through `EngineOpenThread()` with appropriate permissions.

Sources: [TitanEngine/stdafx.h:387-411](), [TitanEngine/TitanEngine.Debugger.Context.cpp:352-355]()

---

# Page: Thread Management and Disassembly

# Thread Management and Disassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Helper.cpp](TitanEngine/Global.Helper.cpp)
- [TitanEngine/TitanEngine.Disassembler.cpp](TitanEngine/TitanEngine.Disassembler.cpp)
- [TitanEngine/TitanEngine.Threader.cpp](TitanEngine/TitanEngine.Threader.cpp)

</details>



This document covers TitanEngine's thread management system and its integration with disassembly capabilities. The thread management system provides enumeration, control, and manipulation of threads within debugged processes, while the disassembly system offers instruction decoding using the diStorm library. Together, these systems enable comprehensive runtime analysis and control of multi-threaded applications during debugging sessions.

For general debugging capabilities, see [3.1](#3.1). For CPU context management, see [3.4](#3.4). For process manipulation techniques, see [4](#4).

## Thread Data Management

TitanEngine maintains a global thread list `hListThread` that stores detailed information about all threads in the target process. The system uses the `THREAD_ITEM_DATA` structure to track comprehensive thread state information.

### Thread Information Structure

The thread management system stores thread data in structured format containing system-level thread information:

| Field | Description |
|-------|-------------|
| `dwThreadId` | Thread identifier |
| `hThread` | Thread handle with THREAD_ALL_ACCESS |
| `BasePriority` | Base priority class |
| `Priority` | Current thread priority |
| `ContextSwitches` | Number of context switches |
| `ThreadState` | Current thread state |
| `WaitReason` | Reason for waiting (if applicable) |
| `WaitTime` | Time spent waiting |
| `TebAddress` | Thread Environment Block address |
| `ThreadStartAddress` | Thread entry point address |

Sources: [TitanEngine/TitanEngine.Threader.cpp:69-125]()

## Thread Enumeration and Information Retrieval

### System Thread Import

The `ThreaderImportRunningThreadData` function populates the global thread list by querying system process information through native APIs. This function supports both active debugging sessions and standalone process analysis.

```mermaid
flowchart TB
    A["ThreaderImportRunningThreadData()"] --> B["NtQuerySystemInformation"]
    B --> C["SystemProcessInformation"]
    C --> D["Iterate Process Threads"]
    D --> E["Create THREAD_ITEM_DATA"]
    E --> F["EngineOpenThread()"]
    F --> G["GetTEBLocation()"]
    G --> H["NtQueryInformationThread"]
    H --> I["updateThreadList()"]
    I --> J["hListThread vector"]
```

**Thread Import Process Flow**

The enumeration process handles memory allocation dynamically, expanding buffers when `STATUS_INFO_LENGTH_MISMATCH` occurs. For each discovered thread, the system opens a handle and retrieves the Thread Environment Block location and start address.

Sources: [TitanEngine/TitanEngine.Threader.cpp:38-154]()

### Thread Information Access

The system provides multiple methods for accessing thread information:

- `ThreaderGetThreadInfo` - Retrieves specific thread data by handle or ID
- `ThreaderEnumThreadInfo` - Enumerates all threads with callback mechanism

```mermaid
graph TB
    A["Thread Info Request"] --> B{"By Handle or ID?"}
    B --> C["ThreaderGetThreadInfo()"]
    C --> D["Search hListThread"]
    D --> E["Return THREAD_ITEM_DATA*"]
    B --> F["ThreaderEnumThreadInfo()"]
    F --> G["Iterate hListThread"]
    G --> H["Callback Function"]
    H --> I["Exception Handling"]
```

**Thread Information Access Pattern**

Sources: [TitanEngine/TitanEngine.Threader.cpp:156-188]()

## Thread Control Operations

### Individual Thread Control

TitanEngine provides granular control over individual threads through suspend, resume, and termination operations. Each operation validates thread existence in the global list before executing.

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `ThreaderPauseThread` | Suspends target thread | Success boolean |
| `ThreaderResumeThread` | Resumes suspended thread | Success boolean |
| `ThreaderTerminateThread` | Terminates thread with exit code | Success boolean |

### Bulk Thread Operations

The system supports process-wide thread control with options to exclude the main thread:

```mermaid
stateDiagram-v2
    [*] --> ActiveProcess
    ActiveProcess --> AllThreadsPaused : ThreaderPauseAllThreads(false)
    ActiveProcess --> MainRunning : ThreaderPauseAllThreads(true)
    AllThreadsPaused --> ActiveProcess : ThreaderResumeAllThreads(false)
    MainRunning --> MainPaused : ThreaderResumeAllThreads(true)
    MainPaused --> ActiveProcess : ThreaderResumeAllThreads(false)
    
    ActiveProcess --> Paused : ThreaderPauseProcess()
    Paused --> ActiveProcess : ThreaderResumeProcess()
```

**Thread State Management**

Sources: [TitanEngine/TitanEngine.Threader.cpp:190-262]()

### Thread State Monitoring

The system provides thread activity monitoring capabilities:

- `ThreaderIsThreadStillRunning` - Tests thread context retrieval
- `ThreaderIsThreadActive` - Checks if thread is currently executing
- `ThreaderIsAnyThreadActive` - Scans all threads for activity

Sources: [TitanEngine/TitanEngine.Threader.cpp:314-340]()

## Remote Thread Operations and Code Injection

### Remote Thread Creation

TitanEngine supports creating threads in remote processes with flexible handle management:

```mermaid
flowchart LR
    A["ThreaderCreateRemoteThread()"] --> B["ThreaderCreateRemoteThreadEx()"]
    B --> C{"AutoCloseHandle?"}
    C -->|Yes| D["CreateRemoteThread()"]
    D --> E["EngineCloseHandle()"]
    E --> F["Return NULL"]
    C -->|No| G["CreateRemoteThread()"]
    G --> H["Return Handle"]
```

**Remote Thread Creation Flow**

### Code Injection and Execution

The `ThreaderInjectAndExecuteCode` system performs dynamic code injection:

1. **Memory Allocation** - `VirtualAllocEx` with `PAGE_EXECUTE_READWRITE`
2. **Code Writing** - `WriteProcessMemory` transfers payload
3. **Thread Creation** - Remote thread executes injected code
4. **Automatic Cleanup** - Handle management based on configuration

```mermaid
sequenceDiagram
    participant Client
    participant Threader
    participant Target as "Target Process"
    
    Client->>Threader: ThreaderInjectAndExecuteCode()
    Threader->>Target: VirtualAllocEx(PAGE_EXECUTE_READWRITE)
    Target-->>Threader: Memory Address
    Threader->>Target: WriteProcessMemory(InjectCode)
    Threader->>Target: CreateRemoteThread(StartDelta)
    Target-->>Threader: Thread Handle
    Threader->>Threader: EngineCloseHandle()
```

**Code Injection Sequence**

Sources: [TitanEngine/TitanEngine.Threader.cpp:264-307]()

## Disassembly Integration

### Disassembly Engine Architecture

TitanEngine integrates the diStorm disassembly library to provide instruction analysis capabilities for both static and dynamic analysis scenarios.

```mermaid
graph TB
    subgraph "Disassembly Functions"
        A["StaticDisassemble()"]
        B["StaticDisassembleEx()"]
        C["Disassemble()"]
        D["DisassembleEx()"]
    end
    
    subgraph "Length Analysis"
        E["StaticLengthDisassemble()"]
        F["LengthDisassemble()"]
        G["LengthDisassembleEx()"]
    end
    
    subgraph "diStorm Integration"
        H["distorm_decode()"]
        I["distorm_decompose()"]
        J["_DecodedInst"]
        K["_DInst"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> I
    F --> I
    G --> I
    H --> J
    I --> K
```

**Disassembly System Architecture**

### Static vs Dynamic Disassembly

The system provides two primary disassembly modes:

| Mode | Functions | Memory Source | Use Case |
|------|-----------|---------------|----------|
| Static | `StaticDisassemble`, `StaticDisassembleEx` | Direct memory access | File analysis, current process |
| Dynamic | `Disassemble`, `DisassembleEx` | `MemoryReadSafe` | Remote process analysis |

### Memory Safety and Validation

The disassembler includes memory validation through `IsBadReadPtrRemote` which performs comprehensive memory region analysis:

```mermaid
flowchart TD
    A["IsBadReadPtrRemote()"] --> B["VirtualQueryEx()"]
    B --> C{"State == MEM_COMMIT?"}
    C -->|No| D["Return 0"]
    C -->|Yes| E["Calculate Available Bytes"]
    E --> F{"Sufficient Length?"}
    F -->|Yes| G["Return Length"]
    F -->|No| H["Check Next Region"]
    H --> I{"Next Region Committed?"}
    I -->|Yes| J["Add Region Size"]
    J --> F
    I -->|No| K["Return Partial Length"]
```

**Memory Validation Process**

Sources: [TitanEngine/TitanEngine.Disassembler.cpp:15-63]()

### Instruction Analysis

The disassembly system supports both instruction decoding and length analysis:

- **Instruction Decoding** - Returns formatted assembly strings combining mnemonics and operands
- **Length Analysis** - Uses `distorm_decompose` for precise instruction size calculation
- **Architecture Support** - Automatic 32-bit/64-bit mode selection based on build configuration

The system maintains a static buffer `engineDisassembledInstruction[128]` for formatted output and supports instruction type filtering for specialized analysis.

Sources: [TitanEngine/TitanEngine.Disassembler.cpp:65-178]()

## Integration with Debugging System

### Thread-Aware Debugging

The thread management system integrates closely with the debugging loop, providing thread-specific event handling:

- `ThreaderIsExceptionInMainThread` - Identifies main thread exceptions
- `ThreaderSetCallBackForNextExitThreadEvent` - Registers exit callbacks
- `ThreaderExecuteOnlyInjectedThreads` - Selective thread execution control

### Process Control Integration

Thread management coordinates with process control systems through the global `dbgProcessInformation` structure, enabling seamless integration between thread operations and debugging state.

Sources: [TitanEngine/TitanEngine.Threader.cpp:309-366]()

---

# Page: Process Manipulation

# Process Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.Hider.cpp](TitanEngine/Global.Engine.Hider.cpp)
- [TitanEngine/TitanEngine.Handler.cpp](TitanEngine/TitanEngine.Handler.cpp)
- [TitanEngine/TitanEngine.Hider.cpp](TitanEngine/TitanEngine.Hider.cpp)
- [TitanEngine/TitanEngine.Injector.cpp](TitanEngine/TitanEngine.Injector.cpp)
- [TitanEngine/ntdll.h](TitanEngine/ntdll.h)
- [TitanEngine/ntdll_x64.lib](TitanEngine/ntdll_x64.lib)
- [TitanEngine/ntdll_x86.lib](TitanEngine/ntdll_x86.lib)

</details>



This section covers TitanEngine's capabilities for runtime process control and modification, including handle management, debugger hiding, and code injection. For debugging-related process control, see [Debugging System](#3). For PE file analysis and static manipulation, see [PE File Analysis](#5).

## Overview

The Process Manipulation subsystem provides comprehensive capabilities for interacting with running processes at a low level. It encompasses four primary areas: system handle enumeration and control, anti-detection mechanisms for debugger hiding, dynamic code injection, and native API access. These components work together to enable advanced process monitoring, stealth debugging, and runtime modification capabilities.

## System Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        HandlerAPI["Handler Functions<br/>HandlerGetActiveHandleCount<br/>HandlerEnumerateOpenHandles<br/>HandlerCloseRemoteHandle"]
        HiderAPI["Hider Functions<br/>HideDebugger<br/>GetPEBLocation<br/>GetTEBLocation"]
        InjectorAPI["Injector Functions<br/>RemoteLoadLibrary<br/>RemoteFreeLibrary<br/>RemoteExitProcess"]
    end
    
    subgraph "Core Implementation"
        HandleCore["Handle Management<br/>NtQuerySysHandleInfo<br/>SYSTEM_HANDLE_INFORMATION<br/>Object enumeration"]
        HiderCore["Anti-Detection Core<br/>ChangeHideDebuggerState<br/>FixPebInProcess<br/>FixAntidebugApiInProcess"]
        InjectorCore["Code Injection<br/>injectedRemoteLoadLibrary<br/>InjectCodeData<br/>Remote thread creation"]
    end
    
    subgraph "Native API Layer"
        NtAPIs["Native APIs<br/>NtQuerySystemInformation<br/>NtQueryInformationProcess<br/>NtSetInformationThread"]
        Structures["System Structures<br/>PEB_CURRENT<br/>THREAD_BASIC_INFORMATION<br/>CLIENT_ID"]
    end
    
    HandlerAPI --> HandleCore
    HiderAPI --> HiderCore
    InjectorAPI --> InjectorCore
    
    HandleCore --> NtAPIs
    HiderCore --> NtAPIs
    InjectorCore --> NtAPIs
    
    HandleCore --> Structures
    HiderCore --> Structures
    InjectorCore --> Structures
```

Sources: [TitanEngine/TitanEngine.Handler.cpp](), [TitanEngine/TitanEngine.Hider.cpp](), [TitanEngine/TitanEngine.Injector.cpp](), [TitanEngine/Global.Engine.Hider.cpp](), [TitanEngine/ntdll.h]()

## Handle Management System

### Handle Enumeration and Control

The handle management system provides comprehensive control over system handles within target processes. It uses native system information queries to enumerate and manipulate handles at the kernel level.

```mermaid
graph LR
    subgraph "Handle Operations"
        Query["NtQuerySystemInformation<br/>SystemHandleInformation"]
        Buffer["SYSTEM_HANDLE_INFORMATION<br/>NumberOfHandles<br/>Handles[]"]
        Process["Handle Processing<br/>Filter by ProcessId<br/>Extract handle data"]
    end
    
    subgraph "Handle Types"
        Files["File Handles<br/>Lock detection<br/>Path translation"]
        Mutexes["Mutex Handles<br/>Mutant objects<br/>Synchronization"]
        General["General Objects<br/>ObjectNameInformation<br/>ObjectTypeInformation"]
    end
    
    subgraph "Operations"
        Enumerate["HandlerEnumerateOpenHandles<br/>HandlerEnumerateOpenMutexes"]
        Query2["HandlerGetHandleDetails<br/>HandlerGetHandleNameW"]
        Control["HandlerCloseRemoteHandle<br/>HandlerCloseAllLockHandles"]
    end
    
    Query --> Buffer
    Buffer --> Process
    Process --> Files
    Process --> Mutexes
    Process --> General
    
    Files --> Enumerate
    Mutexes --> Enumerate
    General --> Query2
    
    Enumerate --> Control
    Query2 --> Control
```

The system operates by querying `SystemHandleInformation` through `NtQuerySystemInformation` [TitanEngine/TitanEngine.Handler.cpp:12](), which returns a `SYSTEM_HANDLE_INFORMATION` structure containing all system handles. Each handle entry includes the owning process ID, handle value, granted access rights, and object type information.

### File Lock Management

File lock detection and management is implemented through handle enumeration with object name resolution:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `HandlerEnumerateLockHandlesW` | Find handles locking a file/folder | Enumerates handles, resolves object names, matches target path |
| `HandlerCloseAllLockHandlesW` | Close all handles to a file/folder | Uses `DuplicateHandle` with `DUPLICATE_CLOSE_SOURCE` |
| `HandlerIsFileLockedW` | Check if file is currently locked | Quick check for any matching handles |

Sources: [TitanEngine/TitanEngine.Handler.cpp:300-596]()

## Anti-Detection System

### Debugger Hiding Architecture

The anti-detection system implements multiple layers of debugger hiding by modifying process structures and patching anti-debugging APIs.

```mermaid
graph TB
    subgraph "Detection Vectors"
        PEB["PEB Flags<br/>BeingDebugged<br/>NtGlobalFlag"]
        Heap["Heap Flags<br/>HEAP_GROWABLE<br/>ForceFlags"]
        APIs["Anti-Debug APIs<br/>CheckRemoteDebuggerPresent<br/>GetTickCount"]
    end
    
    subgraph "Hiding Mechanisms"
        PEBPatch["FixPebInProcess<br/>Clear BeingDebugged<br/>Mask NtGlobalFlag"]
        HeapPatch["Heap Flag Manipulation<br/>Version-specific offsets<br/>Clear debug indicators"]
        APIPatch["FixAntidebugApiInProcess<br/>Patch API functions<br/>Return false values"]
    end
    
    subgraph "Version Handling"
        OSDetect["isAtleastVista<br/>GetVersionEx"]
        ArchDetect["isWindows64<br/>GetNativeSystemInfo"]
        Offsets["getHeapFlagsOffset<br/>getHeapForceFlagsOffset"]
    end
    
    PEB --> PEBPatch
    Heap --> HeapPatch
    APIs --> APIPatch
    
    OSDetect --> HeapPatch
    ArchDetect --> HeapPatch
    Offsets --> HeapPatch
    
    PEBPatch --> ChangeHideDebuggerState
    HeapPatch --> ChangeHideDebuggerState
    APIPatch --> ChangeHideDebuggerState
```

### PEB/TEB Manipulation

The system manipulates Process Environment Block (PEB) and Thread Environment Block (TEB) structures to hide debugger presence:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "HideDebugger"
    participant Core as "ChangeHideDebuggerState"
    participant PEB as "FixPebInProcess"
    participant API_Patch as "FixAntidebugApiInProcess"
    
    Client->>API: HideDebugger(hProcess, level)
    API->>Core: ChangeHideDebuggerState(process, level, true)
    Core->>PEB: Modify PEB flags
    
    Note over PEB: BeingDebugged = FALSE<br/>NtGlobalFlag &= ~0x70<br/>Clear heap flags
    
    alt UE_HIDE_BASIC level
        Core->>API_Patch: Patch anti-debug APIs
        Note over API_Patch: CheckRemoteDebuggerPresent<br/>GetTickCount patches
    end
    
    PEB-->>Core: Success/Failure
    API_Patch-->>Core: Success/Failure
    Core-->>API: Result
    API-->>Client: Hide status
```

### Architecture-Specific Implementation

The hiding system handles both 32-bit and 64-bit processes with version-specific heap flag offsets:

| Windows Version | Architecture | Heap Flags Offset | Heap ForceFlags Offset |
|----------------|--------------|-------------------|----------------------|
| XP and earlier | x86 | 0x0C | 0x10 |
| XP and earlier | x64 | 0x14 | 0x18 |
| Vista+ | x86 | 0x40 | 0x44 |
| Vista+ | x64 | 0x70 | 0x74 |

Sources: [TitanEngine/Global.Engine.Hider.cpp:125-181](), [TitanEngine/TitanEngine.Hider.cpp:6-114]()

## Code Injection System

### DLL Injection Mechanism

The injection system uses remote thread creation with custom assembly code to load/unload libraries in target processes.

```mermaid
graph TB
    subgraph "Injection Data"
        APIData["InjectCodeData<br/>fLoadLibrary<br/>fFreeLibrary<br/>fGetModuleHandle<br/>fGetProcAddress<br/>fVirtualFree<br/>fExitProcess"]
        InjCode["Injection Code<br/>injectedRemoteLoadLibrary<br/>injectedRemoteFreeLibrary<br/>injectedExitProcess"]
        StringData["Target Data<br/>Library path<br/>Parameters"]
    end
    
    subgraph "Remote Process"
        CodeAlloc["VirtualAllocEx<br/>PAGE_EXECUTE_READWRITE<br/>Injection code"]
        DataAlloc["VirtualAllocEx<br/>PAGE_READWRITE<br/>API data + strings"]
        Thread["CreateRemoteThread<br/>ThreadHideFromDebugger<br/>Entry point"]
    end
    
    subgraph "Execution Flow"
        Entry["Remote thread start"]
        LoadAPI["Resolve API addresses"]
        Execute["Execute operation"]
        Cleanup["VirtualFree memory"]
        Exit["Thread termination"]
    end
    
    APIData --> DataAlloc
    InjCode --> CodeAlloc
    StringData --> DataAlloc
    
    CodeAlloc --> Thread
    DataAlloc --> Thread
    
    Thread --> Entry
    Entry --> LoadAPI
    LoadAPI --> Execute
    Execute --> Cleanup
    Cleanup --> Exit
```

### Injection Code Structure

The injection system uses position-independent code that operates in the target process:

| Function | Purpose | Size Calculation |
|----------|---------|------------------|
| `injectedRemoteLoadLibrary` | Load library remotely | `&injectedRemoteFreeLibrary - &injectedRemoteLoadLibrary` |
| `injectedRemoteFreeLibrary` | Free library by name | `&injectedRemoteFreeLibrarySimple - &injectedRemoteFreeLibrary` |
| `injectedRemoteFreeLibrarySimple` | Free library by handle | `&injectedExitProcess - &injectedRemoteFreeLibrarySimple` |
| `injectedExitProcess` | Terminate process | `&injectedTerminator - &injectedExitProcess` |

### Thread Management and Cleanup

The system provides both synchronous and asynchronous injection modes:

```mermaid
graph LR
    subgraph "Synchronous Mode"
        SyncCreate["CreateRemoteThread<br/>CREATE_SUSPENDED"]
        SyncHide["NtSetInformationThread<br/>ThreadHideFromDebugger"]
        SyncRun["ResumeThread<br/>WaitForSingleObject"]
        SyncClean["VirtualFreeEx<br/>Immediate cleanup"]
    end
    
    subgraph "Asynchronous Mode"
        AsyncCreate["CreateRemoteThread<br/>Immediate start"]
        AsyncTrack["engineReservedMemoryLeft[]<br/>Track allocated memory"]
        AsyncCallback["ThreaderSetCallBackForNextExitThreadEvent<br/>injectedTerminator"]
        AsyncClean["Deferred cleanup<br/>On thread exit"]
    end
    
    SyncCreate --> SyncHide
    SyncHide --> SyncRun
    SyncRun --> SyncClean
    
    AsyncCreate --> AsyncTrack
    AsyncTrack --> AsyncCallback
    AsyncCallback --> AsyncClean
```

Sources: [TitanEngine/TitanEngine.Injector.cpp:6-263]()

## Native API Integration

### Core System Structures

The system relies heavily on native Windows structures defined in `ntdll.h`:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `SYSTEM_HANDLE_INFORMATION` | System handle enumeration | `NumberOfHandles`, `Handles[]` |
| `SYSTEM_HANDLE_TABLE_ENTRY_INFO` | Individual handle data | `UniqueProcessId`, `HandleValue`, `GrantedAccess` |
| `PROCESS_BASIC_INFORMATION` | Process information | `PebBaseAddress` |
| `THREAD_BASIC_INFORMATION` | Thread information | `TebBaseAddress` |
| `PEB_CURRENT` | Process Environment Block | `BeingDebugged`, `NtGlobalFlag` |

### Native API Functions

Key native APIs used throughout the process manipulation system:

```mermaid
graph TB
    subgraph "Information Queries"
        QSI["NtQuerySystemInformation<br/>SystemHandleInformation"]
        QIP["NtQueryInformationProcess<br/>ProcessBasicInformation"]
        QIT["NtQueryInformationThread<br/>ThreadBasicInformation"]
        QObj["NtQueryObject<br/>ObjectNameInformation<br/>ObjectTypeInformation"]
    end
    
    subgraph "Process Control"
        SIT["NtSetInformationThread<br/>ThreadHideFromDebugger"]
        RPM["ReadProcessMemory<br/>WriteProcessMemory"]
        VPE["VirtualProtectEx<br/>Memory protection"]
        DH["DuplicateHandle<br/>Handle manipulation"]
    end
    
    subgraph "Memory Management"
        VAE["VirtualAllocEx<br/>Remote allocation"]
        VFE["VirtualFreeEx<br/>Remote deallocation"]
        CRT["CreateRemoteThread<br/>Code execution"]
    end
    
    QSI --> HandleCore
    QIP --> HiderCore
    QIT --> HiderCore
    QObj --> HandleCore
    
    SIT --> InjectorCore
    RPM --> HiderCore
    VPE --> HiderCore
    DH --> HandleCore
    
    VAE --> InjectorCore
    VFE --> InjectorCore
    CRT --> InjectorCore
```

Sources: [TitanEngine/ntdll.h:1-2532]()

---

# Page: Handle Management and Native APIs

# Handle Management and Native APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/TitanEngine.Handler.cpp](TitanEngine/TitanEngine.Handler.cpp)
- [TitanEngine/TitanEngine.Injector.cpp](TitanEngine/TitanEngine.Injector.cpp)
- [TitanEngine/ntdll.h](TitanEngine/ntdll.h)
- [TitanEngine/ntdll_x64.lib](TitanEngine/ntdll_x64.lib)
- [TitanEngine/ntdll_x86.lib](TitanEngine/ntdll_x86.lib)

</details>



This section covers TitanEngine's native Windows API integration and comprehensive handle management capabilities. The system provides low-level access to Windows internal structures and mechanisms for enumerating, inspecting, and manipulating system handles across processes.

For process debugging and attachment functionality, see [3.1](#3.1). For code injection and DLL manipulation, see [4.2](#4.2).

## Native API Integration

TitanEngine integrates directly with Windows NT native APIs through a comprehensive header definition system that exposes undocumented Windows internals.

### Native API Structure Definitions

The system defines extensive Windows internal structures and constants through [TitanEngine/ntdll.h:1-2500](), providing access to:

- **System Information Structures**: `SYSTEM_HANDLE_INFORMATION`, `SYSTEM_PROCESS_INFORMATION`, `SYSTEM_THREAD_INFORMATION`
- **Object Management**: `OBJECT_BASIC_INFORMATION`, `OBJECT_NAME_INFORMATION`, `OBJECT_TYPE_INFORMATION` 
- **Debug Structures**: `DBGKM_EXCEPTION`, `DBGUI_WAIT_STATE_CHANGE`, `DBGSS_THREAD_DATA`
- **Process/Thread Context**: `CLIENT_ID`, `THREAD_BASIC_INFORMATION`, `UNICODE_STRING`

### Core Native API Functions

Key native APIs used for handle management include:

| API Function | Purpose | Usage in TitanEngine |
|--------------|---------|---------------------|
| `NtQuerySystemInformation` | Retrieve system handle information | Handle enumeration and validation |
| `NtQueryObject` | Get object details | Handle name and type resolution |
| `NtSetInformationThread` | Modify thread properties | Hide injected threads from debugger |
| `DuplicateHandle` | Create handle copies | Safe handle access across processes |

**Native API Integration Architecture**

```mermaid
graph TB
    subgraph "TitanEngine Handle Management"
        HandlerAPI["Handler API Functions<br/>TitanEngine.Handler.cpp"]
        NativeWrapper["Native API Wrappers"]
    end
    
    subgraph "Windows NT Layer"
        NtdllLib["ntdll.dll<br/>Native APIs"]
        SystemInfo["SystemHandleInformation"]
        ObjectInfo["ObjectNameInformation<br/>ObjectTypeInformation"]
    end
    
    subgraph "Data Structures"
        HandleInfo["SYSTEM_HANDLE_INFORMATION"]
        ObjectBasic["OBJECT_BASIC_INFORMATION"]
        HandleEntry["SYSTEM_HANDLE_TABLE_ENTRY_INFO"]
    end
    
    HandlerAPI --> NativeWrapper
    NativeWrapper --> NtdllLib
    NtdllLib --> SystemInfo
    NtdllLib --> ObjectInfo
    SystemInfo --> HandleInfo
    ObjectInfo --> ObjectBasic
    HandleInfo --> HandleEntry
```

Sources: [TitanEngine/ntdll.h:1-2500](), [TitanEngine/TitanEngine.Handler.cpp:1-50]()

## Handle Enumeration System

The handle enumeration system provides comprehensive access to system-wide handle information through the `NtQuerySystemInformation` API.

### Core Handle Enumeration

The `NtQuerySysHandleInfo()` function [TitanEngine/TitanEngine.Handler.cpp:6-17]() serves as the foundation for all handle operations:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Handler as "HandlerGetActiveHandleCount"
    participant NtQuery as "NtQuerySysHandleInfo"
    participant System as "NtQuerySystemInformation"
    
    Client->>Handler: ProcessId
    Handler->>NtQuery: Request handle buffer
    NtQuery->>System: SystemHandleInformation, initial size
    System-->>NtQuery: Required buffer size
    NtQuery->>System: SystemHandleInformation, full buffer
    System-->>NtQuery: Complete handle list
    NtQuery-->>Handler: SYSTEM_HANDLE_INFORMATION
    Handler->>Handler: Filter by ProcessId
    Handler-->>Client: Handle count
```

### Handle Count and Validation

**Handle Count Retrieval**: `HandlerGetActiveHandleCount()` [TitanEngine/TitanEngine.Handler.cpp:21-45]() counts active handles for a specific process by iterating through system handle information.

**Handle Validation**: `HandlerIsHandleOpen()` [TitanEngine/TitanEngine.Handler.cpp:46-72]() verifies if a specific handle value exists in a target process.

**Handle Enumeration**: `HandlerEnumerateOpenHandles()` [TitanEngine/TitanEngine.Handler.cpp:151-181]() populates a buffer with handle values for a given process.

Sources: [TitanEngine/TitanEngine.Handler.cpp:6-181]()

## Handle Information Retrieval

The system provides detailed handle information through multiple specialized functions that interact with Windows object management APIs.

### Handle Name Resolution

Handle name resolution supports both ANSI and Unicode through paired functions:

- `HandlerGetHandleName()` [TitanEngine/TitanEngine.Handler.cpp:136-150]() - ANSI version
- `HandlerGetHandleNameW()` [TitanEngine/TitanEngine.Handler.cpp:73-135]() - Unicode version with native name translation

**Handle Name Resolution Process**

```mermaid
flowchart TD
    GetHandleName["HandlerGetHandleNameW()"]
    DupHandle["DuplicateHandle()"]
    QueryObject["NtQueryObject(ObjectNameInformation)"]
    TranslateName["TranslateNativeNameW()"]
    
    GetHandleName --> DupHandle
    DupHandle --> QueryObject
    QueryObject --> TranslateName
    TranslateName --> Return["Return translated path"]
    
    subgraph "Safety Mechanisms"
        GrantedAccess["Check GrantedAccess != 0x0012019F"]
        AvoidDeadlock["Avoid deadlock-prone handles"]
    end
    
    GetHandleName --> GrantedAccess
    GrantedAccess --> DupHandle
```

### Detailed Handle Information

`HandlerGetHandleDetails()` [TitanEngine/TitanEngine.Handler.cpp:182-272]() provides comprehensive handle metadata through the `InformationReturn` parameter:

| Information Type | Constant | Returns |
|------------------|----------|---------|
| Handle Count | `UE_OPTION_HANDLER_RETURN_HANDLECOUNT` | Object reference count |
| Access Rights | `UE_OPTION_HANDLER_RETURN_ACCESS` | Granted access mask |
| Handle Flags | `UE_OPTION_HANDLER_RETURN_FLAGS` | Handle attributes |
| Type Name (ANSI) | `UE_OPTION_HANDLER_RETURN_TYPENAME` | Object type string |
| Type Name (Unicode) | `UE_OPTION_HANDLER_RETURN_TYPENAME_UNICODE` | Object type wide string |

Sources: [TitanEngine/TitanEngine.Handler.cpp:73-272]()

## Remote Handle Operations

The system supports cross-process handle manipulation for debugging and analysis scenarios.

### Remote Handle Closure

`HandlerCloseRemoteHandle()` [TitanEngine/TitanEngine.Handler.cpp:273-284]() enables forceful closure of handles in remote processes using `DUPLICATE_CLOSE_SOURCE` flag with `DuplicateHandle()`.

**Remote Handle Operation Flow**

```mermaid
graph LR
    subgraph "Source Process"
        TargetHandle["Target Handle"]
    end
    
    subgraph "TitanEngine Process"
        DupHandle["DuplicateHandle"]
        CloseSource["DUPLICATE_CLOSE_SOURCE"]
    end
    
    subgraph "Result"
        HandleClosed["Handle Closed in Source"]
        LocalCopy["Local Copy Created & Closed"]
    end
    
    TargetHandle --> DupHandle
    DupHandle --> CloseSource
    CloseSource --> HandleClosed
    CloseSource --> LocalCopy
```

Sources: [TitanEngine/TitanEngine.Handler.cpp:273-284]()

## File Lock Detection

TitanEngine provides sophisticated file locking analysis to identify processes holding file handles that prevent access.

### Lock Enumeration Functions

The system offers paired ANSI/Unicode functions for lock detection:

- `HandlerEnumerateLockHandles()` / `HandlerEnumerateLockHandlesW()` [TitanEngine/TitanEngine.Handler.cpp:285-391]()
- `HandlerIsFileLocked()` / `HandlerIsFileLockedW()` [TitanEngine/TitanEngine.Handler.cpp:496-596]()
- `HandlerCloseAllLockHandles()` / `HandlerCloseAllLockHandlesW()` [TitanEngine/TitanEngine.Handler.cpp:392-495]()

### Lock Detection Algorithm

**File Lock Detection Process**

```mermaid
flowchart TD
    StartEnum["Start Lock Enumeration"]
    GetSysHandles["NtQuerySysHandleInfo()"]
    ProcessLoop["For each process"]
    HandleLoop["For each handle in process"]
    
    DupHandle["DuplicateHandle()"]
    GetObjName["NtQueryObject(ObjectNameInformation)"]
    TranslatePath["TranslateNativeNameW() if needed"]
    ComparePath["Compare with target path"]
    
    StartEnum --> GetSysHandles
    GetSysHandles --> ProcessLoop
    ProcessLoop --> HandleLoop
    HandleLoop --> DupHandle
    DupHandle --> GetObjName
    GetObjName --> TranslatePath
    TranslatePath --> ComparePath
    
    ComparePath -->|Match| StoreResult["Store ProcessId + Handle"]
    ComparePath -->|No Match| HandleLoop
    StoreResult --> HandleLoop
```

### Folder vs File Lock Detection

The system handles both file and folder locks through the `NameIsFolder` parameter, which truncates paths at the specified folder length for directory-level lock detection [TitanEngine/TitanEngine.Handler.cpp:364-370]().

Sources: [TitanEngine/TitanEngine.Handler.cpp:285-596]()

## Mutex Handle Management

TitanEngine provides specialized support for mutex object enumeration and management.

### Mutex-Specific Functions

**Mutex Enumeration**: `HandlerEnumerateOpenMutexes()` [TitanEngine/TitanEngine.Handler.cpp:598-654]() filters handles by object type "Mutant" (Windows internal name for mutex objects).

**Mutex Handle Lookup**: `HandlerGetOpenMutexHandle()` / `HandlerGetOpenMutexHandleW()` [TitanEngine/TitanEngine.Handler.cpp:655-700]() locate specific mutex handles by name with automatic BaseNamedObjects prefix resolution.

**Mutex Owner Detection**: `HandlerGetProcessIdWhichCreatedMutex()` / `HandlerGetProcessIdWhichCreatedMutexW()` [TitanEngine/TitanEngine.Handler.cpp:701-796]() identify the process that created a named mutex.

### Mutex Name Resolution

The system automatically handles Windows mutex naming conventions by prepending `\BaseNamedObjects\` to mutex names for proper system-level resolution [TitanEngine/TitanEngine.Handler.cpp:679-684]().

**Mutex Management Architecture**

```mermaid
graph TB
    subgraph "Mutex Operations"
        EnumMutex["HandlerEnumerateOpenMutexes"]
        GetMutexHandle["HandlerGetOpenMutexHandle"]
        GetOwner["HandlerGetProcessIdWhichCreatedMutex"]
    end
    
    subgraph "Object Type Filtering"
        ObjectType["NtQueryObject(ObjectTypeInformation)"]
        MutantFilter["Filter: TypeName == 'Mutant'"]
    end
    
    subgraph "Name Resolution"
        BaseNamedObjects["\\BaseNamedObjects\\<name>"]
        NameComparison["String comparison with mutex name"]
    end
    
    EnumMutex --> ObjectType
    ObjectType --> MutantFilter
    GetMutexHandle --> BaseNamedObjects
    BaseNamedObjects --> NameComparison
    GetOwner --> NameComparison
```

Sources: [TitanEngine/TitanEngine.Handler.cpp:598-796]()

---

# Page: Code Injection and DLL Loading

# Code Injection and DLL Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/TitanEngine.Handler.cpp](TitanEngine/TitanEngine.Handler.cpp)
- [TitanEngine/TitanEngine.Injector.cpp](TitanEngine/TitanEngine.Injector.cpp)
- [TitanEngine/ntdll.h](TitanEngine/ntdll.h)
- [TitanEngine/ntdll_x64.lib](TitanEngine/ntdll_x64.lib)
- [TitanEngine/ntdll_x86.lib](TitanEngine/ntdll_x86.lib)
- [TitanEngineLoaders/LibraryLoader/LibraryLoader.cpp](TitanEngineLoaders/LibraryLoader/LibraryLoader.cpp)
- [TitanEngineLoaders/LibraryLoader/LibraryLoader.sln](TitanEngineLoaders/LibraryLoader/LibraryLoader.sln)
- [TitanEngineLoaders/LibraryLoader/LibraryLoader.vcxproj](TitanEngineLoaders/LibraryLoader/LibraryLoader.vcxproj)
- [TitanEngineLoaders/LibraryLoader/LibraryLoader.vcxproj.filters](TitanEngineLoaders/LibraryLoader/LibraryLoader.vcxproj.filters)
- [TitanEngineLoaders/LibraryLoader/x32/LibraryLoader.exe](TitanEngineLoaders/LibraryLoader/x32/LibraryLoader.exe)
- [TitanEngineLoaders/LibraryLoader/x64/LibraryLoader.exe](TitanEngineLoaders/LibraryLoader/x64/LibraryLoader.exe)

</details>



## Purpose and Scope

This document covers TitanEngine's code injection and DLL loading capabilities, which enable remote library injection into target processes. The system provides both high-level API functions for injection operations and utility programs that facilitate the injection process. For information about memory manipulation and process control, see [Process Manipulation](#4). For details about API hooking mechanisms, see [API Hooking and Library Management](#4.3).

## System Overview

TitanEngine's injection system consists of three main components: the core injection API, the LibraryLoader utility programs, and inter-process communication mechanisms. The system enables loading DLLs into remote processes using various techniques including remote thread creation and memory-mapped communication.

```mermaid
graph TB
    subgraph "Injection API"
        RemoteLoadLibrary["RemoteLoadLibrary()"]
        RemoteLoadLibraryW["RemoteLoadLibraryW()"]
        RemoteFreeLibrary["RemoteFreeLibrary()"]
        RemoteFreeLibraryW["RemoteFreeLibraryW()"]
    end
    
    subgraph "Utility Programs"
        LibLoader32["LibraryLoader.exe (x32)"]
        LibLoader64["LibraryLoader.exe (x64)"]
        LoaderCpp["LibraryLoader.cpp"]
    end
    
    subgraph "Target Process"
        TargetProc["Target Process Memory"]
        InjectedCode["Injected Code"]
        LoadedDLL["Loaded DLL"]
    end
    
    subgraph "Communication"
        MemMap["Memory Mapping"]
        FileMap["File Mapping Objects"]
    end
    
    RemoteLoadLibrary --> InjectedCode
    RemoteLoadLibraryW --> InjectedCode
    LibLoader32 --> LoadedDLL
    LibLoader64 --> LoadedDLL
    MemMap --> LibLoader32
    MemMap --> LibLoader64
    InjectedCode --> LoadedDLL
```

Sources: [TitanEngine/TitanEngine.Injector.cpp:1-50](), [TitanEngineLoaders/LibraryLoader/LibraryLoader.cpp:1-25]()

## Core Injection Functions

The primary injection API is implemented in `TitanEngine.Injector.cpp` and provides both ANSI and Unicode variants for library loading and unloading operations.

### Library Loading Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `RemoteLoadLibrary` | ANSI version of remote library loading | `HANDLE hProcess`, `char* szLibraryFile`, `bool WaitForThreadExit` |
| `RemoteLoadLibraryW` | Unicode version of remote library loading | `HANDLE hProcess`, `wchar_t* szLibraryFile`, `bool WaitForThreadExit` |
| `RemoteFreeLibrary` | ANSI version of remote library unloading | `HANDLE hProcess`, `char* szLibraryFile`, `bool WaitForThreadExit` |
| `RemoteFreeLibraryW` | Unicode version of remote library unloading | `HANDLE hProcess`, `wchar_t* szLibraryFile`, `bool WaitForThreadExit` |

### Injection Code Structure

The injection mechanism uses a data structure called `InjectCodeData` that contains function pointers for the remote process APIs:

```mermaid
graph TB
    subgraph "InjectCodeData Structure"
        fLoadLibrary["fLoadLibrary"]
        fFreeLibrary["fFreeLibrary"]
        fGetModuleHandle["fGetModuleHandle"]
        fGetProcAddress["fGetProcAddress"]
        fVirtualFree["fVirtualFree"]
        fExitThread["fExitThread"]
    end
    
    subgraph "Remote Process APIs"
        Kernel32["kernel32.dll"]
        LoadLibraryW["LoadLibraryW"]
        FreeLibrary["FreeLibrary"]
        GetModuleHandleA["GetModuleHandleA"]
        GetProcAddress["GetProcAddress"]
        VirtualFree["VirtualFree"]
        ExitThread["ExitThread"]
    end
    
    fLoadLibrary --> LoadLibraryW
    fFreeLibrary --> FreeLibrary
    fGetModuleHandle --> GetModuleHandleA
    fGetProcAddress --> GetProcAddress
    fVirtualFree --> VirtualFree
    fExitThread --> ExitThread
    
    Kernel32 --> LoadLibraryW
    Kernel32 --> FreeLibrary
    Kernel32 --> GetModuleHandleA
    Kernel32 --> GetProcAddress
    Kernel32 --> VirtualFree
    Kernel32 --> ExitThread
```

Sources: [TitanEngine/TitanEngine.Injector.cpp:21-50]()

## LibraryLoader Utility Programs

The LibraryLoader utilities are standalone executables that facilitate DLL injection by providing a simple interface for loading libraries within a target process. These programs are available in both 32-bit and 64-bit versions to match the target process architecture.

### LibraryLoader Implementation

The LibraryLoader program uses a memory-mapped file communication mechanism to receive the library path:

```mermaid
sequenceDiagram
    participant Injector as "TitanEngine Injector"
    participant MemMap as "Memory Mapping"
    participant Loader as "LibraryLoader.exe"
    participant Target as "Target Process"
    
    Injector->>MemMap: "Create mapping with library path"
    Injector->>Target: "Inject LibraryLoader.exe"
    Target->>Loader: "Execute LibraryLoader"
    Loader->>MemMap: "OpenFileMappingW()"
    MemMap->>Loader: "Return mapping handle"
    Loader->>MemMap: "MapViewOfFile()"
    MemMap->>Loader: "Library path string"
    Loader->>Loader: "LoadLibraryW(szLibraryPath)"
    Loader->>Injector: "Return success/failure"
```

### Memory Mapping Communication

The LibraryLoader uses a named memory mapping object to receive the DLL path. The mapping name follows a specific pattern based on the process ID:

```mermaid
graph LR
    subgraph "Communication Protocol"
        ProcID["GetCurrentProcessId()"]
        MapName["Local\\szLibraryName%X"]
        Mapping["File Mapping Object"]
        LibPath["Library Path (wchar_t[512])"]
    end
    
    ProcID --> MapName
    MapName --> Mapping
    Mapping --> LibPath
    LibPath --> LoadLibraryW["LoadLibraryW()"]
```

Sources: [TitanEngineLoaders/LibraryLoader/LibraryLoader.cpp:5-24]()

## Code Injection Techniques

TitanEngine implements sophisticated code injection techniques that involve writing custom injection code into the target process and creating remote threads to execute this code.

### Injection Process Flow

The injection process follows a multi-step procedure involving memory allocation, code injection, and remote thread creation:

```mermaid
graph TB
    subgraph "Injection Steps"
        Step1["1. Allocate remote memory"]
        Step2["2. Write library path string"]
        Step3["3. Write injection code"]
        Step4["4. Resolve API addresses"]
        Step5["5. Create remote thread"]
        Step6["6. Wait for completion"]
    end
    
    subgraph "Memory Layout"
        RemoteString["Remote String Data"]
        RemoteCode["Remote Code Data"]
        APIData["InjectCodeData"]
    end
    
    subgraph "Injection Functions"
        injectedRemoteLoadLibrary["injectedRemoteLoadLibrary"]
        injectedRemoteFreeLibrary["injectedRemoteFreeLibrary"]
    end
    
    Step1 --> RemoteString
    Step1 --> RemoteCode
    Step2 --> RemoteString
    Step3 --> RemoteCode
    Step3 --> injectedRemoteLoadLibrary
    Step4 --> APIData
    Step5 --> RemoteCode
```

### Remote API Resolution

The injection system uses `ImporterGetRemoteAPIAddress` to resolve API function addresses in the target process. This ensures that the injected code calls the correct functions even if ASLR (Address Space Layout Randomization) affects the target process.

```mermaid
graph TB
    subgraph "API Resolution"
        LocalAPI["Local API Address"]
        GetProcAddress["GetProcAddress()"]
        ImporterGetRemoteAPIAddress["ImporterGetRemoteAPIAddress()"]
        RemoteAPI["Remote API Address"]
    end
    
    subgraph "Resolved APIs"
        LoadLibraryW["LoadLibraryW"]
        FreeLibrary["FreeLibrary"]
        GetModuleHandleA["GetModuleHandleA"]
        VirtualFree["VirtualFree"]
        ExitThread["ExitThread"]
    end
    
    GetProcAddress --> LocalAPI
    LocalAPI --> ImporterGetRemoteAPIAddress
    ImporterGetRemoteAPIAddress --> RemoteAPI
    
    RemoteAPI --> LoadLibraryW
    RemoteAPI --> FreeLibrary
    RemoteAPI --> GetModuleHandleA
    RemoteAPI --> VirtualFree
    RemoteAPI --> ExitThread
```

Sources: [TitanEngine/TitanEngine.Injector.cpp:35-45]()

## Build Configuration and Architecture Support

The LibraryLoader utilities are built with specific configurations to support both 32-bit and 64-bit target processes. The build system ensures proper architecture compatibility for injection operations.

### Project Structure

```mermaid
graph TB
    subgraph "Build Targets"
        Win32Debug["Debug|Win32"]
        Win32Release["Release|Win32"]
        x64Debug["Debug|x64"]
        x64Release["Release|x64"]
    end
    
    subgraph "Output Executables"
        Loader32["LibraryLoader.exe (x32)"]
        Loader64["LibraryLoader.exe (x64)"]
    end
    
    subgraph "Build Configuration"
        VS2010["Visual Studio 2010"]
        PlatformToolset["v100"]
        Unicode["Unicode Character Set"]
    end
    
    Win32Release --> Loader32
    x64Release --> Loader64
    VS2010 --> Win32Release
    VS2010 --> x64Release
    PlatformToolset --> VS2010
    Unicode --> VS2010
```

Sources: [TitanEngineLoaders/LibraryLoader/LibraryLoader.vcxproj:30-35](), [TitanEngineLoaders/LibraryLoader/LibraryLoader.sln:1-20]()

## Integration with Handle Management

The injection system integrates with TitanEngine's handle management capabilities to enumerate and manipulate handles within target processes. This integration enables advanced injection scenarios and cleanup operations.

Sources: [TitanEngine/TitanEngine.Handler.cpp:1-50](), [TitanEngine/ntdll.h:1-100]()

---

# Page: API Hooking and Library Management

# API Hooking and Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/TitanEngine.Engine.Simplification.cpp](TitanEngine/TitanEngine.Engine.Simplification.cpp)
- [TitanEngine/TitanEngine.Hooks.cpp](TitanEngine/TitanEngine.Hooks.cpp)
- [TitanEngine/TitanEngine.Librarian.cpp](TitanEngine/TitanEngine.Librarian.cpp)
- [TitanEngine/TitanEngine.Relocator.cpp](TitanEngine/TitanEngine.Relocator.cpp)
- [TitanEngine/TitanEngine.TranslateName.cpp](TitanEngine/TitanEngine.TranslateName.cpp)

</details>



This document covers TitanEngine's comprehensive API hooking system and library management capabilities. The hooking system supports multiple hook types including normal code hooks, Import Address Table (IAT) hooks, and thread-safe hook transitions. The library management system provides breakpoint control and information tracking for loaded modules. Additionally, this section covers PE file relocation capabilities that support the hooking infrastructure.

For PE file analysis and manipulation, see [PE File Analysis](#5). For process injection techniques, see [Code Injection and DLL Loading](#4.2).

## Library Management System

The library management system tracks loaded modules and provides breakpoint functionality specifically for library events. This system maintains a global list of loaded libraries and enables setting conditional breakpoints based on library loading events.

### Library Information Tracking

The system maintains library information through the `LIBRARY_ITEM_DATA` structure and provides both ANSI and Unicode variants for library operations. The core functionality centers around a global library list (`hListLibrary`) that tracks all loaded modules.

```mermaid
graph TB
    LibrarianSetBreakPoint["LibrarianSetBreakPoint()"]
    LibrarianRemoveBreakPoint["LibrarianRemoveBreakPoint()"]
    LibrarianGetLibraryInfo["LibrarianGetLibraryInfo()"]
    LibrarianGetLibraryInfoW["LibrarianGetLibraryInfoW()"]
    LibrarianEnumLibraryInfo["LibrarianEnumLibraryInfo()"]
    
    LibrarianData["static LibrarianData<br/>vector<LIBRARY_BREAK_DATA>"]
    hListLibrary["global hListLibrary<br/>vector<LIBRARY_ITEM_DATAW>"]
    LibraryInfoData["static LibraryInfoData<br/>LIBRARY_ITEM_DATA"]
    
    LibrarianSetBreakPoint --> LibrarianData
    LibrarianRemoveBreakPoint --> LibrarianData
    LibrarianGetLibraryInfo --> hListLibrary
    LibrarianGetLibraryInfoW --> hListLibrary
    LibrarianEnumLibraryInfo --> hListLibrary
    LibrarianGetLibraryInfo --> LibraryInfoData
```

**Library Management Functions**

| Function | Purpose | Parameters |
|----------|---------|------------|
| `LibrarianSetBreakPoint` | Set breakpoint on library events | Library name, breakpoint type, callback |
| `LibrarianRemoveBreakPoint` | Remove library breakpoints | Library name, breakpoint type |
| `LibrarianGetLibraryInfo` | Get library information by name | Library name |
| `LibrarianGetLibraryInfoEx` | Get library information by base address | Base address |
| `LibrarianEnumLibraryInfo` | Enumerate all loaded libraries | Callback function |

Sources: [TitanEngine/TitanEngine.Librarian.cpp:8-169]()

### Library Breakpoint Management

The library breakpoint system uses the `LIBRARY_BREAK_DATA` structure to manage conditional breakpoints that trigger on specific library events. Each breakpoint entry contains the target library name, breakpoint type, callback function, and single-shot configuration.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Librarian as "LibrarianSetBreakPoint"
    participant LibrarianData as "LibrarianData Vector"
    participant DebugLoop as "Debug Event Loop"
    
    Client->>Librarian: "Set breakpoint on library load"
    Librarian->>LibrarianData: "Add LIBRARY_BREAK_DATA entry"
    LibrarianData-->>Librarian: "Entry added"
    Librarian-->>Client: "Breakpoint set"
    
    Note over DebugLoop: "Library load event occurs"
    DebugLoop->>LibrarianData: "Check for matching breakpoints"
    LibrarianData-->>DebugLoop: "Execute callbacks"
```

Sources: [TitanEngine/TitanEngine.Librarian.cpp:8-32]()

## API Hooking System

The API hooking system provides comprehensive code redirection capabilities through multiple hooking mechanisms. The system maintains a global hook registry and supports both traditional code patching and Import Address Table modification.

### Hook Entry Management

The core hooking infrastructure uses a global `std::vector<HOOK_ENTRY>` to track all active hooks. Each hook entry contains the original bytes, hook address, redirection target, and hook-specific metadata.

```mermaid
graph LR
    HooksInsertNewRedirection["HooksInsertNewRedirection()"]
    HooksInsertNewIATRedirection["HooksInsertNewIATRedirection()"]
    HooksRemoveRedirection["HooksRemoveRedirection()"]
    HooksEnableRedirection["HooksEnableRedirection()"]
    HooksDisableRedirection["HooksDisableRedirection()"]
    
    hookEntry["static hookEntry<br/>vector<HOOK_ENTRY>"]
    buffPatchedEntry["static buffPatchedEntry<br/>Trampoline Buffer"]
    
    HooksInsertNewRedirection --> hookEntry
    HooksInsertNewIATRedirection --> hookEntry
    HooksRemoveRedirection --> hookEntry
    HooksEnableRedirection --> hookEntry
    HooksDisableRedirection --> hookEntry
    
    HooksInsertNewRedirection --> buffPatchedEntry
```

**Hook Types and Constants**

| Hook Type | Constant | Description |
|-----------|----------|-------------|
| Normal Jump | `TEE_HOOK_NRM_JUMP` | Standard JMP instruction hook |
| Normal Call | `TEE_HOOK_NRM_CALL` | CALL instruction hook |
| IAT Hook | `TEE_HOOK_IAT` | Import Address Table modification |

Sources: [TitanEngine/TitanEngine.Hooks.cpp:10-23]()

### Normal Code Hooking

Normal code hooks work by overwriting the target function's entry point with a jump or call instruction that redirects to the hook handler. The system preserves the original instructions in a trampoline buffer to enable proper execution flow.

The `HooksInsertNewRedirection` function implements the complex logic for creating trampolines that handle instruction relocation, including conditional jumps, relative calls, and position-dependent instructions.

```mermaid
flowchart TD
    Start["HooksInsertNewRedirection()"]
    ValidateHook["Check existing hook"]
    AllocateTrampoline["Allocate trampoline space"]
    ProcessInstructions["Process original instructions"]
    RelocateJumps["Relocate jump/call targets"]
    PatchOriginal["Patch original function"]
    UpdateRegistry["Update hook registry"]
    
    Start --> ValidateHook
    ValidateHook -->|"No existing hook"| AllocateTrampoline
    ValidateHook -->|"Hook exists"| RemoveExisting["Remove existing hook"]
    RemoveExisting --> AllocateTrampoline
    AllocateTrampoline --> ProcessInstructions
    ProcessInstructions --> RelocateJumps
    RelocateJumps --> PatchOriginal
    PatchOriginal --> UpdateRegistry
```

Sources: [TitanEngine/TitanEngine.Hooks.cpp:126-412]()

### Import Address Table Hooking

IAT hooking modifies the Import Address Table to redirect API calls without patching the original code. This technique is less intrusive and doesn't require instruction disassembly or relocation.

The `HooksInsertNewIATRedirection` function parses the PE file structure to locate import entries and modifies the function pointers in the IAT.

```mermaid
graph TB
    HooksInsertNewIATRedirection["HooksInsertNewIATRedirection()"]
    ModuleHandle["GetModuleHandleA()"]
    MapFileEx["MapFileEx()"]
    ParsePE["Parse PE Headers"]
    FindImport["Locate Import Entry"]
    PatchIAT["Modify IAT Entry"]
    
    HooksInsertNewIATRedirection --> ModuleHandle
    HooksInsertNewIATRedirection --> MapFileEx
    MapFileEx --> ParsePE
    ParsePE --> FindImport
    FindImport --> PatchIAT
    
    subgraph "PE Structure Navigation"
        DOSHeader["IMAGE_DOS_HEADER"]
        NTHeaders["IMAGE_NT_HEADERS"]
        ImportDescriptor["IMAGE_IMPORT_DESCRIPTOR"]
        ThunkData["IMAGE_THUNK_DATA"]
        
        DOSHeader --> NTHeaders
        NTHeaders --> ImportDescriptor
        ImportDescriptor --> ThunkData
    end
    
    ParsePE --> DOSHeader
```

Sources: [TitanEngine/TitanEngine.Hooks.cpp:414-592]()

### Thread-Safe Hook Operations

The hooking system provides thread-safe transitions through `HooksSafeTransition` functions that suspend threads during hook installation or removal to prevent execution of partially modified code.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant HooksSafe as "HooksSafeTransition"
    participant ThreadMgr as "Thread Manager"
    participant Memory as "Memory Protection"
    
    Client->>HooksSafe: "Start safe transition"
    HooksSafe->>ThreadMgr: "Suspend all threads"
    HooksSafe->>ThreadMgr: "Check instruction pointers"
    loop "For each thread"
        ThreadMgr->>ThreadMgr: "Verify IP not in hook range"
    end
    HooksSafe->>Memory: "Modify memory safely"
    HooksSafe->>ThreadMgr: "Resume all threads"
    HooksSafe-->>Client: "Transition complete"
```

Sources: [TitanEngine/TitanEngine.Hooks.cpp:26-89]()

## PE File Relocation System

The relocation system supports dynamic rebasing of PE files and memory blocks, which is essential for hooking operations that require code to be relocated to different base addresses.

### Relocation Table Management

The relocation system uses a dynamically allocated buffer to build new relocation tables. The `RelocaterInit` function initializes this buffer, while `RelocaterAddNewRelocation` adds individual relocation entries.

```mermaid
graph TB
    RelocaterInit["RelocaterInit()"]
    RelocaterAddNewRelocation["RelocaterAddNewRelocation()"]
    RelocaterExportRelocation["RelocaterExportRelocation()"]
    RelocaterCleanup["RelocaterCleanup()"]
    
    RelocationData["static RelocationData<br/>VirtualAlloc'd Buffer"]
    RelocationWritePosition["static RelocationWritePosition"]
    RelocationStartPosition["static RelocationStartPosition"]
    
    RelocaterInit --> RelocationData
    RelocaterAddNewRelocation --> RelocationData
    RelocaterAddNewRelocation --> RelocationWritePosition
    RelocaterExportRelocation --> RelocationData
    RelocaterCleanup --> RelocationData
```

**Relocation Architecture Differences**

| Architecture | Relocation Type | Flag Value |
|--------------|----------------|------------|
| x86 (32-bit) | `IMAGE_REL_BASED_HIGHLOW` | `0x3000` |
| x64 (64-bit) | `IMAGE_REL_BASED_DIR64` | `0x8000` |

Sources: [TitanEngine/TitanEngine.Relocator.cpp:7-27](), [TitanEngine/TitanEngine.Relocator.cpp:88-95]()

### Memory Block Relocation

The `RelocaterRelocateMemoryBlock` function relocates individual memory blocks based on PE relocation table information. This is crucial for hook trampolines that need to maintain correct addressing when copied to different memory locations.

```mermaid
flowchart LR
    InputMemory["Original Memory Block"]
    RelocTable["PE Relocation Table"]
    RelocaterRelocateMemoryBlock["RelocaterRelocateMemoryBlock()"]
    OutputMemory["Relocated Memory Block"]
    
    InputMemory --> RelocaterRelocateMemoryBlock
    RelocTable --> RelocaterRelocateMemoryBlock
    RelocaterRelocateMemoryBlock --> OutputMemory
    
    subgraph "Relocation Process"
        ParseReloc["Parse Relocation Entries"]
        CalcOffset["Calculate Address Offsets"]
        PatchMemory["Patch Memory Locations"]
        
        ParseReloc --> CalcOffset
        CalcOffset --> PatchMemory
    end
    
    RelocaterRelocateMemoryBlock --> ParseReloc
```

Sources: [TitanEngine/TitanEngine.Relocator.cpp:622-727]()

## Hook Management Operations

The system provides comprehensive hook management through enable, disable, and removal operations that can target individual hooks, all hooks, or hooks within specific modules.

### Hook State Management

```mermaid
stateDiagram-v2
    [*] --> Inactive: "Hook Created"
    Inactive --> Active: "HooksEnableRedirection()"
    Active --> Inactive: "HooksDisableRedirection()"
    Active --> [*]: "HooksRemoveRedirection()"
    Inactive --> [*]: "HooksRemoveRedirection()"
    
    note right of Active: "Original bytes replaced<br/>with hook instructions"
    note right of Inactive: "Original bytes restored<br/>hook entry preserved"
```

**Hook Management Functions**

| Operation | Individual | All Hooks | Module-Specific |
|-----------|------------|-----------|----------------|
| Enable | `HooksEnableRedirection` | `HooksEnableRedirection(NULL, true)` | `HooksEnableRedirectionsForModule` |
| Disable | `HooksDisableRedirection` | `HooksDisableRedirection(NULL, true)` | `HooksDisableRedirectionsForModule` |
| Remove | `HooksRemoveRedirection` | `HooksRemoveRedirection(NULL, true)` | `HooksRemoveRedirectionsForModule` |

Sources: [TitanEngine/TitanEngine.Hooks.cpp:594-889]()

### Hook Scanning and Analysis

The `HooksScanModuleMemory` function analyzes loaded modules to detect existing hooks by comparing loaded code against the original file on disk. This capability is essential for analyzing potentially hooked or modified code.

```mermaid
graph TD
    HooksScanModuleMemory["HooksScanModuleMemory()"]
    GetModuleInfo["Get Module Information"]
    MapOriginalFile["Map Original PE File"]
    ParseExports["Parse Export Table"]
    CompareMemory["Compare Memory vs File"]
    DetectHooks["Detect Hook Patterns"]
    CallCallback["Execute Callback"]
    
    HooksScanModuleMemory --> GetModuleInfo
    GetModuleInfo --> MapOriginalFile
    MapOriginalFile --> ParseExports
    ParseExports --> CompareMemory
    CompareMemory --> DetectHooks
    DetectHooks --> CallCallback
```

Sources: [TitanEngine/TitanEngine.Hooks.cpp:891-1504]()

## Supporting Utilities

### Native Name Translation

The `TranslateNativeName` functions convert Windows native device names to DOS device names, supporting the hooking system's need to work with various file path formats.

```mermaid
graph LR
    NativeName["\\Device\\HarddiskVolume1\\..."]
    TranslateNativeName["TranslateNativeName()"]
    QueryDosDevice["QueryDosDeviceA()"]
    DOSName["C:\\..."]
    
    NativeName --> TranslateNativeName
    TranslateNativeName --> QueryDosDevice
    QueryDosDevice --> DOSName
```

The function iterates through drive letters (A: through Z:) and COM ports (COM0 through COM9) to find matching device mappings.

Sources: [TitanEngine/TitanEngine.TranslateName.cpp:5-99]()

---

# Page: Anti-Detection Techniques

# Anti-Detection Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.Hider.cpp](TitanEngine/Global.Engine.Hider.cpp)
- [TitanEngine/TitanEngine.Hider.cpp](TitanEngine/TitanEngine.Hider.cpp)

</details>



This document covers TitanEngine's comprehensive anti-detection system that enables debuggers to remain hidden from target processes. The system implements multiple techniques including Process Environment Block (PEB) manipulation, API patching, and heap flag modification to circumvent common debugger detection methods used by protected applications.

For information about the broader process manipulation capabilities, see [Process Manipulation](#4). For details on API hooking mechanisms used in conjunction with anti-detection techniques, see [API Hooking and Library Management](#4.3).

## System Overview

TitanEngine's anti-detection system operates by modifying key Windows data structures and API functions that malware and protected software commonly use to detect the presence of debuggers. The system provides both basic and advanced hiding capabilities through a layered approach.

```mermaid
flowchart TD
    subgraph "Public API"
        A[HideDebugger] --> B[ChangeHideDebuggerState]
        C[UnHideDebugger] --> B
    end
    
    subgraph "Core Anti-Detection Engine"
        B --> D[FixPebInProcess]
        B --> E[FixAntidebugApiInProcess]
        D --> F["PEB BeingDebugged = FALSE"]
        D --> G["NtGlobalFlag &= ~0x70"]
        D --> H[Heap Flag Manipulation]
        E --> I[Patch CheckRemoteDebuggerPresent]
        E --> J[Patch GetTickCount]
    end
    
    subgraph "Support Functions"
        K[GetPEBLocation] --> D
        L[GetTEBLocation] --> D
        M[isAtleastVista] --> N[getHeapFlagsOffset]
        O[isWindows64] --> E
        N --> H
    end
```

**Anti-Detection Workflow**

Sources: [TitanEngine/Global.Engine.Hider.cpp:261-280](), [TitanEngine/TitanEngine.Hider.cpp:105-113]()

## PEB and TEB Manipulation

The Process Environment Block (PEB) and Thread Environment Block (TEB) contain flags that indicate when a process is being debugged. The anti-detection system locates and modifies these structures to hide debugger presence.

### PEB Location and Access

```mermaid
graph LR
    subgraph "PEB Location Functions"
        A[GetPEBLocation] --> B[NtQueryInformationProcess]
        C[GetPEBLocation64] --> D[NtWow64QueryInformationProcess64]
        B --> E[PROCESS_BASIC_INFORMATION]
        D --> F[PROCESS_BASIC_INFORMATION64]
        E --> G[PebBaseAddress]
        F --> G
    end
    
    subgraph "TEB Location Functions"
        H[GetTEBLocation] --> I[NtQueryInformationThread]
        J[GetTEBLocation64] --> K["TEB32 - 0x2000"]
        I --> L[THREAD_BASIC_INFORMATION]
        L --> M[TebBaseAddress]
    end
```

**PEB/TEB Location Resolution**

The system uses native NT APIs to locate PEB and TEB structures, with special handling for WOW64 processes that maintain both 32-bit and 64-bit versions of these structures.

| Function | Purpose | API Used |
|----------|---------|----------|
| `GetPEBLocation` | Locates 32-bit PEB | `NtQueryInformationProcess` |
| `GetPEBLocation64` | Locates 64-bit PEB in WOW64 | `NtWow64QueryInformationProcess64` |
| `GetTEBLocation` | Locates 32-bit TEB | `NtQueryInformationThread` |
| `GetTEBLocation64` | Locates 64-bit TEB in WOW64 | Calculated offset from TEB32 |

Sources: [TitanEngine/TitanEngine.Hider.cpp:6-103]()

### PEB Flag Modification

The `FixPebInProcess` function modifies critical PEB fields that indicate debugging status:

```mermaid
flowchart TD
    A[FixPebInProcess] --> B["Read PEB Structure"]
    B --> C{Hide Mode?}
    C -->|Yes| D["BeingDebugged = FALSE"]
    C -->|Yes| E["NtGlobalFlag &= ~0x70"]
    C -->|Yes| F[Modify Heap Flags]
    C -->|No| G["BeingDebugged = TRUE"]
    D --> H["Write Modified PEB"]
    E --> H
    F --> H
    G --> H
```

**PEB Modification Process**

The system clears the `BeingDebugged` flag and removes debugging-related bits from `NtGlobalFlag` (specifically bits 0x70 which correspond to `FLG_HEAP_ENABLE_TAIL_CHECK`, `FLG_HEAP_ENABLE_FREE_CHECK`, and `FLG_HEAP_VALIDATE_PARAMETERS`).

Sources: [TitanEngine/Global.Engine.Hider.cpp:183-259]()

## API Patching

TitanEngine patches commonly used anti-debugging APIs to return values that indicate no debugger is present. The system supports both x86 and x64 architectures with appropriate instruction sequences.

### Patched APIs

```mermaid
graph TB
    subgraph "API Patching System"
        A[FixAntidebugApiInProcess] --> B[CheckRemoteDebuggerPresent]
        A --> C[GetTickCount]
        
        B --> D["x86: XOR EAX,EAX; RETN 8"]
        B --> E["x64: XOR RAX,RAX; RETN"]
        
        C --> F["x86: XOR EAX,EAX; RETN"]
        C --> G["x64: XOR RAX,RAX; RETN"]
    end
    
    subgraph "Patch Process"
        H[EngineGetProcAddressRemote] --> I[VirtualProtectEx]
        I --> J[WriteProcessMemory]
        J --> K[VirtualProtectEx - Restore]
        K --> L[FlushInstructionCache]
    end
```

**API Patching Architecture**

| Architecture | CheckRemoteDebuggerPresent Patch | GetTickCount Patch |
|-------------|----------------------------------|-------------------|
| x86 | `33 C0 C2 08 00` (XOR EAX,EAX; RETN 8) | `33 C0 C3` (XOR EAX,EAX; RETN) |
| x64 | `48 31 C0 C3` (XOR RAX,RAX; RETN) | `48 31 C0 C3` (XOR RAX,RAX; RETN) |

The patching process involves:
1. Locating the target API using `EngineGetProcAddressRemote`
2. Changing memory protection to allow writes
3. Writing the patch bytes
4. Restoring original memory protection
5. Flushing the instruction cache

Sources: [TitanEngine/Global.Engine.Hider.cpp:42-123]()

## Heap Flag Manipulation

Windows heap structures contain flags that indicate debugging status. The system modifies these flags based on the Windows version and architecture to hide debugger presence.

### Heap Flag Offsets

The heap flag offsets vary significantly between Windows versions and architectures:

```mermaid
graph TD
    subgraph "Heap Flag Offset Calculation"
        A[getHeapFlagsOffset] --> B{Architecture}
        C[getHeapForceFlagsOffset] --> B
        
        B -->|x64| D{Windows Version}
        B -->|x86| E{Windows Version}
        
        D -->|Vista+| F["Flags: 0x70<br/>ForceFlags: 0x74"]
        D -->|Pre-Vista| G["Flags: 0x14<br/>ForceFlags: 0x18"]
        
        E -->|Vista+| H["Flags: 0x40<br/>ForceFlags: 0x44"]
        E -->|Pre-Vista| I["Flags: 0x0C<br/>ForceFlags: 0x10"]
    end
```

**Heap Flag Offset Matrix**

| Windows Version | Architecture | Flags Offset | ForceFlags Offset |
|----------------|--------------|--------------|-------------------|
| XP and earlier | x86 | 0x0C | 0x10 |
| Vista and later | x86 | 0x40 | 0x44 |
| XP (64-bit) | x64 | 0x14 | 0x18 |
| Vista and later | x64 | 0x70 | 0x74 |

The system modifies heap flags by:
- Setting `heapFlags &= HEAP_GROWABLE` to remove debugging indicators
- Setting `heapForceFlags = 0` to clear forced debugging flags

Sources: [TitanEngine/Global.Engine.Hider.cpp:125-181](), [TitanEngine/Global.Engine.Hider.cpp:222-237]()

## Architecture and OS Version Detection

The anti-detection system includes sophisticated detection of the target environment to apply appropriate patches and offsets.

### Environment Detection Functions

```mermaid
flowchart LR
    subgraph "Environment Detection"
        A[isAtleastVista] --> B[GetVersionEx]
        C[isWindows64] --> D[GetNativeSystemInfo]
        E[IsThisProcessWow64] --> F[IsWow64Process]
        
        B --> G["dwMajorVersion >= 6"]
        D --> H["PROCESSOR_ARCHITECTURE_AMD64"]
        F --> I["WOW64 Process Flag"]
    end
    
    subgraph "Usage in Anti-Detection"
        J[Heap Flag Offsets] --> A
        K[API Patch Selection] --> C
        L[PEB64/TEB64 Access] --> E
    end
```

**Environment Detection Matrix**

| Function | Purpose | Return Condition |
|----------|---------|------------------|
| `isAtleastVista` | Determines heap flag offsets | `dwMajorVersion >= 6` |
| `isWindows64` | Selects x86 vs x64 patches | `PROCESSOR_ARCHITECTURE_AMD64` |
| `IsThisProcessWow64` | Enables 64-bit structure access | WOW64 process detected |

Sources: [TitanEngine/Global.Engine.Hider.cpp:9-40](), [TitanEngine/Global.Engine.Hider.cpp:283-296]()

## Public API Interface

The anti-detection system exposes a simple public interface with two main functions and configurable patch levels.

### API Functions and Patch Levels

```mermaid
graph TB
    subgraph "Public API"
        A[HideDebugger] --> B[ChangeHideDebuggerState]
        C[UnHideDebugger] --> B
    end
    
    subgraph "Patch Levels"
        D[UE_HIDE_BASIC] --> E[PEB Manipulation + API Patching]
        F[Default Level] --> G[PEB Manipulation Only]
    end
    
    B --> H{PatchAPILevel}
    H -->|UE_HIDE_BASIC| D
    H -->|Other| F
```

**Public API Reference**

| Function | Parameters | Description |
|----------|------------|-------------|
| `HideDebugger` | `HANDLE hProcess, DWORD PatchAPILevel` | Enables anti-detection for target process |
| `UnHideDebugger` | `HANDLE hProcess, DWORD PatchAPILevel` | Disables anti-detection for target process |
| `GetPEBLocation` | `HANDLE hProcess` | Returns PEB address for process |
| `GetTEBLocation` | `HANDLE hThread` | Returns TEB address for thread |

The `PatchAPILevel` parameter controls the extent of anti-detection measures:
- `UE_HIDE_BASIC`: Applies both PEB manipulation and API patching
- Other values: Applies only PEB manipulation

Sources: [TitanEngine/TitanEngine.Hider.cpp:105-113](), [TitanEngine/Global.Engine.Hider.cpp:261-280]()

---

# Page: PE File Analysis

# PE File Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SDK/C/TitanEngine.h](SDK/C/TitanEngine.h)
- [TitanEngine/Global.OEPFinder.cpp](TitanEngine/Global.OEPFinder.cpp)
- [TitanEngine/TitanEngine.Debugger.Context.cpp](TitanEngine/TitanEngine.Debugger.Context.cpp)
- [TitanEngine/TitanEngine.Dumper.cpp](TitanEngine/TitanEngine.Dumper.cpp)
- [TitanEngine/TitanEngine.Process.cpp](TitanEngine/TitanEngine.Process.cpp)
- [TitanEngine/TitanEngine.Tracer.cpp](TitanEngine/TitanEngine.Tracer.cpp)
- [TitanEngine/stdafx.h](TitanEngine/stdafx.h)

</details>



TitanEngine provides comprehensive PE (Portable Executable) file analysis capabilities for reverse engineering and debugging Windows executables. This system handles PE file parsing, process memory dumping, code tracing, and Original Entry Point (OEP) detection for packed executables. The PE file analysis functions integrate closely with the debugging system to provide runtime analysis of loaded processes and their memory layouts.

For detailed PE structure manipulation, see [PE File Structure and Parsing](#5.1). For memory dumping operations, see [Process and Memory Dumping](#5.2). For import table handling, see [Import Table Reconstruction](#5.3). For static file operations, see [Static File Operations](#5.4).

## Core PE Data Structures

TitanEngine defines platform-specific PE structures that abstract the differences between 32-bit and 64-bit executables:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `PE32Struct` | 32-bit PE metadata | `ImageBase`, `OriginalEntryPoint`, `ImportTableAddress` |
| `PE64Struct` | 64-bit PE metadata | Same fields with 64-bit `ImageBase` |
| `PEStruct` | Platform-agnostic typedef | Resolves to appropriate struct at compile time |
| `FILE_STATUS_INFO` | PE validation results | `OveralEvaluation`, `FileIs64Bit`, `MissingDependencies` |
| `FILE_FIX_INFO` | PE repair information | `StrippedRelocation`, `StrippedExports`, `StrippedIAT` |

The system uses enumerated constants for accessing PE data fields consistently across different functions:

```mermaid
graph TB
    subgraph "PE Data Access Constants"
        A["UE_PE_OFFSET"] --> B["PE header offset"]
        C["UE_IMAGEBASE"] --> D["Base address"]
        E["UE_OEP"] --> F["Original Entry Point"]
        G["UE_IMPORTTABLEADDRESS"] --> H["Import table RVA"]
        I["UE_SECTIONNAME"] --> J["Section name"]
        K["UE_SECTIONVIRTUALOFFSET"] --> L["Section RVA"]
    end
    
    subgraph "Access Functions"
        M["GetPE32Data"] --> A
        M --> C
        M --> E
        N["GetPE32DataFromMappedFile"] --> G
        N --> I
        N --> K
    end
```

Sources: [TitanEngine/stdafx.h:750-814](), [SDK/C/TitanEngine.h:329-393]()

## PE File Dumping Pipeline

The dumping system reconstructs valid PE files from process memory, handling section alignment and header reconstruction:

```mermaid
flowchart LR
    subgraph "Input Sources"
        A["Process Memory"]
        B["Module Base"]
        C["Memory Regions"]
    end
    
    subgraph "Validation"
        D["EngineValidateHeader"]
        E["DOS/PE Header Check"]
        F["Section Header Validation"]
    end
    
    subgraph "Reconstruction"
        G["Section Alignment Fix"]
        H["File Alignment Adjustment"]  
        I["Entry Point Update"]
        J["ImageBase Correction"]
    end
    
    subgraph "Output"
        K["Reconstructed PE File"]
        L["Memory Dump"]
        M["Module Dump"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    J --> L
    J --> M
```

The core dumping functions handle both 32-bit and 64-bit processes:

- `DumpProcess`/`DumpProcessW` - Dumps entire process image with proper PE reconstruction
- `DumpModule`/`DumpModuleW` - Dumps specific loaded modules  
- `DumpMemory`/`DumpMemoryW` - Raw memory dumps without PE reconstruction
- `DumpRegions`/`DumpRegionsW` - Dumps all accessible memory regions

Sources: [TitanEngine/TitanEngine.Dumper.cpp:7-550]()

## Original Entry Point Detection

TitanEngine implements sophisticated OEP detection for analyzing packed executables through the `GenericOEPTracerData` system:

```mermaid
graph TB
    subgraph "OEP Detection Components"
        A["GenericOEPTracerData"] --> B["Section Monitoring"]
        A --> C["Memory Breakpoints"]
        A --> D["Hash Comparison"]
        A --> E["Access Tracking"]
    end
    
    subgraph "Detection Process"
        F["GenericOEPTraceInit"] --> G["Read Original Sections"]
        G --> H["Set Memory BPX"]
        H --> I["Monitor API Calls"]
        I --> J["GenericOEPTraceHit"]
        J --> K["Compare Hashes"]
        K --> L["Detect Unpacking"]
    end
    
    subgraph "Callback System"
        M["InitCallBack"] --> N["Initialization"]
        O["EPCallBack"] --> P["OEP Found"]
    end
    
    A --> F
    L --> O
```

The OEP detection tracks section modifications by comparing runtime memory against original file contents using hash verification. Key components include:

- `TracerSectionData` - Stores original section data and access flags
- `GenericOEPVirtualProtectHit` - Monitors memory protection changes
- `GenericOEPTraceHited` - Analyzes memory access patterns for unpacking detection

Sources: [TitanEngine/Global.OEPFinder.cpp:10-296](), [TitanEngine/stdafx.h:924-951]()

## Code Tracing and Analysis

The tracing system provides instruction-level analysis for API detection and redirection analysis:

```mermaid
graph LR
    subgraph "Tracing Functions"
        A["TracerLevel1"] --> B["API Detection"]
        C["HashTracerLevel1"] --> D["Instruction Hashing"]
        E["TracerDetectRedirection"] --> F["Packer Detection"]
    end
    
    subgraph "Analysis Engine"
        G["EngineGlobalTracerHandler1"] --> H["Instruction Analysis"]
        H --> I["Jump Detection"]
        H --> J["Call Analysis"]  
        H --> K["Redirection Patterns"]
    end
    
    subgraph "Detection Patterns"
        L["Long JMP (0xE9)"]
        M["Near JMP (0xFF25)"]
        N["PUSH/RET (0x68/0xC3)"]
        O["Various Packers"]
    end
    
    A --> G
    C --> G
    E --> G
    I --> L
    I --> M
    J --> N
    K --> O
```

The tracing engine recognizes multiple instruction patterns and packer signatures:

- **Jump Analysis** - Detects direct and indirect jumps to APIs
- **Instruction Filtering** - Skips garbage instructions (NOPs, redundant MOVs)
- **Packer Detection** - Identifies known redirection patterns from various packers
- **Hash Comparison** - Compares instruction sequences against known API patterns

Sources: [TitanEngine/TitanEngine.Tracer.cpp:11-1157]()

## Integration Architecture

The PE analysis system integrates with TitanEngine's core debugging and process manipulation capabilities:

```mermaid
graph TB
    subgraph "PE Analysis Core"
        A["PE32Struct/PE64Struct"]
        B["DumpProcess Functions"]
        C["TracerLevel1"]
        D["GenericOEPTracer"]
    end
    
    subgraph "Debugging System"
        E["DebugLoop"] 
        F["Breakpoint System"]
        G["Context Management"]
        H["Memory Operations"]
    end
    
    subgraph "Process Control"
        I["Process Attachment"]
        J["Memory Reading"]
        K["Module Enumeration"]
        L["Handle Management"]
    end
    
    subgraph "External Dependencies"
        M["diStorm3 Disassembler"]
        N["Scylla Import Reconstruction"]
        O["LZMA Decompression"]
    end
    
    B --> H
    B --> J
    C --> M
    C --> K
    D --> F
    D --> G
    A --> L
```

Key integration points include:

- **Memory Operations** - Uses `MemoryReadSafe`/`MemoryWriteSafe` for safe process memory access
- **Context Management** - Leverages `TITAN_ENGINE_CONTEXT_t` for register manipulation during tracing
- **Breakpoint System** - Integrates with hardware and memory breakpoints for OEP detection
- **Disassembly** - Uses diStorm3 through `StaticLengthDisassemble` for instruction analysis

Sources: [TitanEngine/stdafx.h:750-814](), [TitanEngine/TitanEngine.Dumper.cpp:7-550](), [TitanEngine/TitanEngine.Tracer.cpp:11-1157](), [TitanEngine/Global.OEPFinder.cpp:10-296]()

---

# Page: PE File Structure and Parsing

# PE File Structure and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SDK/C/TitanEngine.h](SDK/C/TitanEngine.h)
- [TitanEngine/TitanEngine.Debugger.Context.cpp](TitanEngine/TitanEngine.Debugger.Context.cpp)
- [TitanEngine/stdafx.h](TitanEngine/stdafx.h)

</details>



This document covers TitanEngine's comprehensive PE (Portable Executable) file analysis and manipulation capabilities. It explains the core data structures, parsing functions, and validation mechanisms used to work with PE32 and PE64 executables and libraries.

For information about process dumping and memory analysis, see [Process and Memory Dumping](#5.2). For import table reconstruction functionality, see [Import Table Reconstruction](#5.3). For static file operations and unpacking, see [Static File Operations](#5.4).

## PE Structure Overview

TitanEngine provides unified access to both PE32 and PE64 file formats through standardized data structures and accessor functions. The engine abstracts the complexity of PE format differences while maintaining full access to all PE header fields and data directories.

```mermaid
graph TD
    subgraph "PE File Analysis Pipeline"
        A["PE File Input"] --> B["StaticFileLoad()"]
        B --> C["GetPE32Data()"]
        C --> D["PE32Struct/PE64Struct"]
        D --> E["SetPE32Data()"]
        E --> F["Modified PE File"]
        
        G["Memory Mapped PE"] --> H["GetPE32DataFromMappedFile()"]
        H --> D
        D --> I["SetPE32DataForMappedFile()"]
        I --> J["Updated Memory Image"]
    end
    
    subgraph "Address Translation"
        K["Virtual Address"] --> L["ConvertVAtoFileOffset()"]
        L --> M["File Offset"]
        M --> N["ConvertFileOffsetToVA()"]
        N --> K
        
        O["Section Analysis"] --> P["GetPE32SectionNumberFromVA()"]
    end
    
    subgraph "PE Validation"
        Q["Input PE"] --> R["IsPE32FileValidEx()"]
        R --> S["FILE_STATUS_INFO"]
        S --> T["FixBrokenPE32FileEx()"]
        T --> U["FILE_FIX_INFO"]
    end
```

Sources: [SDK/C/TitanEngine.h:742-798](), [TitanEngine/stdafx.h:750-814]()

## Core Data Structures

TitanEngine defines two primary structures for representing PE file metadata: `PE32Struct` for 32-bit executables and `PE64Struct` for 64-bit executables.

### PE32Struct and PE64Struct

| Field | PE32Struct Type | PE64Struct Type | Purpose |
|-------|----------------|----------------|---------|
| PE32Offset/PE64Offset | DWORD | DWORD | Offset to PE header |
| ImageBase | DWORD | DWORD64 | Preferred load address |
| OriginalEntryPoint | DWORD | DWORD | RVA of entry point |
| BaseOfCode | DWORD | DWORD | RVA of code section |
| BaseOfData | DWORD | DWORD | RVA of data section |
| NtSizeOfImage | DWORD | DWORD | Total image size in memory |
| ImportTableAddress | DWORD | DWORD | RVA of import table |
| ExportTableAddress | DWORD | DWORD | RVA of export table |
| RelocationTableAddress | DWORD | DWORD | RVA of relocation table |
| SectionNumber | WORD | WORD | Number of sections |

The engine provides a unified `PEStruct` typedef that automatically selects the appropriate structure based on the target architecture:

```c
#ifdef _WIN64
typedef PE64Struct PEStruct;
#else
typedef PE32Struct PEStruct;
#endif
```

Sources: [SDK/C/TitanEngine.h:329-393](), [TitanEngine/stdafx.h:750-814]()

### PE Data Access Constants

TitanEngine defines constants for accessing specific PE fields through the `GetPE32Data` and `SetPE32Data` functions:

| Constant | Value | Description |
|----------|-------|-------------|
| UE_PE_OFFSET | 0 | PE header offset |
| UE_IMAGEBASE | 1 | Image base address |
| UE_OEP | 2 | Original entry point |
| UE_SIZEOFIMAGE | 3 | Size of loaded image |
| UE_IMPORTTABLEADDRESS | 7 | Import table RVA |
| UE_EXPORTTABLEADDRESS | 11 | Export table RVA |
| UE_RELOCATIONTABLEADDRESS | 15 | Relocation table RVA |
| UE_SECTIONNUMBER | 18 | Number of sections |
| UE_SECTIONNAME | 40 | Section name |
| UE_SECTIONVIRTUALOFFSET | 41 | Section virtual address |
| UE_SECTIONRAWOFFSET | 43 | Section file offset |

Sources: [SDK/C/TitanEngine.h:91-124](), [TitanEngine/stdafx.h:529-562]()

## PE Data Access Functions

The engine provides multiple interfaces for reading and writing PE file data, supporting both file-based and memory-mapped access patterns.

```mermaid
graph LR
    subgraph "File-Based Access"
        A["GetPE32Data()"] --> B["File Path"]
        C["SetPE32Data()"] --> B
        D["GetPE32DataEx()"] --> E["PE32Struct/PE64Struct"]
        F["SetPE32DataEx()"] --> E
    end
    
    subgraph "Memory-Mapped Access"
        G["GetPE32DataFromMappedFile()"] --> H["FileMapVA"]
        I["SetPE32DataForMappedFile()"] --> H
        J["GetPE32DataFromMappedFileEx()"] --> K["PE Structure"]
        L["SetPE32DataForMappedFileEx()"] --> K
    end
    
    subgraph "Address Translation"
        M["ConvertVAtoFileOffset()"] --> N["VA to File Offset"]
        O["ConvertFileOffsetToVA()"] --> P["File Offset to VA"]
        Q["GetPE32SectionNumberFromVA()"] --> R["Section Index"]
    end
```

Sources: [SDK/C/TitanEngine.h:742-758]()

### Individual Field Access

The `GetPE32Data` and `SetPE32Data` functions provide field-level access to PE data:

```c
ULONG_PTR GetPE32Data(const char* szFileName, DWORD WhichSection, DWORD WhichData);
bool SetPE32Data(const char* szFileName, DWORD WhichSection, DWORD WhichData, ULONG_PTR NewDataValue);
```

The `WhichSection` parameter specifies the section index (0 for PE header data), while `WhichData` uses the UE_* constants to identify specific fields.

Sources: [SDK/C/TitanEngine.h:743-750]()

### Bulk Structure Access

For comprehensive PE analysis, the `GetPE32DataEx` and `SetPE32DataEx` functions operate on complete `PE32Struct` or `PE64Struct` instances:

```c
bool GetPE32DataEx(const char* szFileName, LPVOID DataStorage);
bool SetPE32DataEx(const char* szFileName, LPVOID DataStorage);
```

These functions populate or update an entire PE structure in a single operation, providing efficient access to all PE metadata.

Sources: [SDK/C/TitanEngine.h:746-753]()

## Address Conversion Functions

TitanEngine provides comprehensive address translation capabilities for converting between virtual addresses (VAs), relative virtual addresses (RVAs), and file offsets.

### Virtual Address to File Offset

```c
ULONG_PTR ConvertVAtoFileOffset(ULONG_PTR FileMapVA, ULONG_PTR AddressToConvert, bool ReturnType);
ULONG_PTR ConvertVAtoFileOffsetEx(ULONG_PTR FileMapVA, DWORD FileSize, ULONG_PTR ImageBase, 
                                  ULONG_PTR AddressToConvert, bool AddressIsRVA, bool ReturnType);
```

The `ReturnType` parameter controls whether the function returns the converted address or 0 on failure. The extended version supports both VA and RVA inputs through the `AddressIsRVA` parameter.

### File Offset to Virtual Address

```c
ULONG_PTR ConvertFileOffsetToVA(ULONG_PTR FileMapVA, ULONG_PTR AddressToConvert, bool ReturnType);
ULONG_PTR ConvertFileOffsetToVAEx(ULONG_PTR FileMapVA, DWORD FileSize, ULONG_PTR ImageBase, 
                                  ULONG_PTR AddressToConvert, bool ReturnType);
```

### Section Analysis

```c
long GetPE32SectionNumberFromVA(ULONG_PTR FileMapVA, ULONG_PTR AddressToConvert);
```

This function determines which section contains a given virtual address, returning the zero-based section index or -1 if the address is not within any section.

Sources: [SDK/C/TitanEngine.h:754-758]()

## PE Validation and Analysis

TitanEngine includes comprehensive PE validation capabilities that analyze file structure integrity and identify common corruption patterns.

### File Status Analysis

The `FILE_STATUS_INFO` structure provides detailed analysis results:

| Field | Type | Purpose |
|-------|------|---------|
| OveralEvaluation | BYTE | Overall file health assessment |
| FileIs64Bit | bool | Architecture detection |
| FileIsDLL | bool | File type identification |
| SignatureMZ | BYTE | DOS header validation |
| SignaturePE | BYTE | PE header validation |
| ImportTable | BYTE | Import table integrity |
| ExportTable | BYTE | Export table integrity |
| SectionTable | BYTE | Section table validation |

```c
bool IsPE32FileValidEx(const char* szFileName, DWORD CheckDepth, LPVOID FileStatusInfo);
```

The `CheckDepth` parameter controls analysis thoroughness, with higher values performing more comprehensive validation.

Sources: [SDK/C/TitanEngine.h:524-553](), [TitanEngine/stdafx.h:853-882]()

### File Repair Capabilities

The `FILE_FIX_INFO` structure tracks repair operations:

```c
bool FixBrokenPE32FileEx(const char* szFileName, LPVOID FileStatusInfo, LPVOID FileFixInfo);
```

This function attempts to repair identified PE file corruption, documenting all modifications in the `FILE_FIX_INFO` structure for analysis and potential rollback.

Sources: [SDK/C/TitanEngine.h:555-592](), [TitanEngine/stdafx.h:884-921]()

### DLL Detection

```c
bool IsFileDLL(const char* szFileName, ULONG_PTR FileMapVA);
```

This utility function determines whether a PE file is a dynamic link library based on its characteristics field and other indicators.

Sources: [SDK/C/TitanEngine.h:773-774]()

# PE File Structure and Parsing

This document covers TitanEngine's comprehensive PE (Portable Executable) file analysis and manipulation capabilities. It explains the core data structures, parsing functions, and validation mechanisms used to work with PE32 and PE64 executables and libraries.

For information about process dumping and memory analysis, see [Process and Memory Dumping](#5.2). For import table reconstruction functionality, see [Import Table Reconstruction](#5.3). For static file operations and unpacking, see [Static File Operations](#5.4).

## PE Structure Overview

TitanEngine provides unified access to both PE32 and PE64 file formats through standardized data structures and accessor functions. The engine abstracts the complexity of PE format differences while maintaining full access to all PE header fields and data directories.

```mermaid
graph TD
    subgraph "PE File Analysis Pipeline"
        A["PE File Input"] --> B["StaticFileLoad()"]
        B --> C["GetPE32Data()"]
        C --> D["PE32Struct/PE64Struct"]
        D --> E["SetPE32Data()"]
        E --> F["Modified PE File"]
        
        G["Memory Mapped PE"] --> H["GetPE32DataFromMappedFile()"]
        H --> D
        D --> I["SetPE32DataForMappedFile()"]
        I --> J["Updated Memory Image"]
    end
    
    subgraph "Address Translation"
        K["Virtual Address"] --> L["ConvertVAtoFileOffset()"]
        L --> M["File Offset"]
        M --> N["ConvertFileOffsetToVA()"]
        N --> K
        
        O["Section Analysis"] --> P["GetPE32SectionNumberFromVA()"]
    end
    
    subgraph "PE Validation"
        Q["Input PE"] --> R["IsPE32FileValidEx()"]
        R --> S["FILE_STATUS_INFO"]
        S --> T["FixBrokenPE32FileEx()"]
        T --> U["FILE_FIX_INFO"]
    end
```

Sources: [SDK/C/TitanEngine.h:742-798](), [TitanEngine/stdafx.h:750-814]()

## Core Data Structures

TitanEngine defines two primary structures for representing PE file metadata: `PE32Struct` for 32-bit executables and `PE64Struct` for 64-bit executables.

### PE32Struct and PE64Struct

| Field | PE32Struct Type | PE64Struct Type | Purpose |
|-------|----------------|----------------|---------|
| PE32Offset/PE64Offset | DWORD | DWORD | Offset to PE header |
| ImageBase | DWORD | DWORD64 | Preferred load address |
| OriginalEntryPoint | DWORD | DWORD | RVA of entry point |
| BaseOfCode | DWORD | DWORD | RVA of code section |
| BaseOfData | DWORD | DWORD | RVA of data section |
| NtSizeOfImage | DWORD | DWORD | Total image size in memory |
| ImportTableAddress | DWORD | DWORD | RVA of import table |
| ExportTableAddress | DWORD | DWORD | RVA of export table |
| RelocationTableAddress | DWORD | DWORD | RVA of relocation table |
| SectionNumber | WORD | WORD | Number of sections |

The engine provides a unified `PEStruct` typedef that automatically selects the appropriate structure based on the target architecture:

```c
#ifdef _WIN64
typedef PE64Struct PEStruct;
#else
typedef PE32Struct PEStruct;
#endif
```

Sources: [SDK/C/TitanEngine.h:329-393](), [TitanEngine/stdafx.h:750-814]()

### PE Data Access Constants

TitanEngine defines constants for accessing specific PE fields through the `GetPE32Data` and `SetPE32Data` functions:

| Constant | Value | Description |
|----------|-------|-------------|
| UE_PE_OFFSET | 0 | PE header offset |
| UE_IMAGEBASE | 1 | Image base address |
| UE_OEP | 2 | Original entry point |
| UE_SIZEOFIMAGE | 3 | Size of loaded image |
| UE_IMPORTTABLEADDRESS | 7 | Import table RVA |
| UE_EXPORTTABLEADDRESS | 11 | Export table RVA |
| UE_RELOCATIONTABLEADDRESS | 15 | Relocation table RVA |
| UE_SECTIONNUMBER | 18 | Number of sections |
| UE_SECTIONNAME | 40 | Section name |
| UE_SECTIONVIRTUALOFFSET | 41 | Section virtual address |
| UE_SECTIONRAWOFFSET | 43 | Section file offset |

Sources: [SDK/C/TitanEngine.h:91-124](), [TitanEngine/stdafx.h:529-562]()

## PE Data Access Functions

The engine provides multiple interfaces for reading and writing PE file data, supporting both file-based and memory-mapped access patterns.

```mermaid
graph LR
    subgraph "File-Based Access"
        A["GetPE32Data()"] --> B["File Path"]
        C["SetPE32Data()"] --> B
        D["GetPE32DataEx()"] --> E["PE32Struct/PE64Struct"]
        F["SetPE32DataEx()"] --> E
    end
    
    subgraph "Memory-Mapped Access"
        G["GetPE32DataFromMappedFile()"] --> H["FileMapVA"]
        I["SetPE32DataForMappedFile()"] --> H
        J["GetPE32DataFromMappedFileEx()"] --> K["PE Structure"]
        L["SetPE32DataForMappedFileEx()"] --> K
    end
    
    subgraph "Address Translation"
        M["ConvertVAtoFileOffset()"] --> N["VA to File Offset"]
        O["ConvertFileOffsetToVA()"] --> P["File Offset to VA"]
        Q["GetPE32SectionNumberFromVA()"] --> R["Section Index"]
    end
```

Sources: [SDK/C/TitanEngine.h:742-758]()

### Individual Field Access

The `GetPE32Data` and `SetPE32Data` functions provide field-level access to PE data:

```c
ULONG_PTR GetPE32Data(const char* szFileName, DWORD WhichSection, DWORD WhichData);
bool SetPE32Data(const char* szFileName, DWORD WhichSection, DWORD WhichData, ULONG_PTR NewDataValue);
```

The `WhichSection` parameter specifies the section index (0 for PE header data), while `WhichData` uses the UE_* constants to identify specific fields.

Sources: [SDK/C/TitanEngine.h:743-750]()

### Bulk Structure Access

For comprehensive PE analysis, the `GetPE32DataEx` and `SetPE32DataEx` functions operate on complete `PE32Struct` or `PE64Struct` instances:

```c
bool GetPE32DataEx(const char* szFileName, LPVOID DataStorage);
bool SetPE32DataEx(const char* szFileName, LPVOID DataStorage);
```

These functions populate or update an entire PE structure in a single operation, providing efficient access to all PE metadata.

Sources: [SDK/C/TitanEngine.h:746-753]()

## Address Conversion Functions

TitanEngine provides comprehensive address translation capabilities for converting between virtual addresses (VAs), relative virtual addresses (RVAs), and file offsets.

### Virtual Address to File Offset

```c
ULONG_PTR ConvertVAtoFileOffset(ULONG_PTR FileMapVA, ULONG_PTR AddressToConvert, bool ReturnType);
ULONG_PTR ConvertVAtoFileOffsetEx(ULONG_PTR FileMapVA, DWORD FileSize, ULONG_PTR ImageBase, 
                                  ULONG_PTR AddressToConvert, bool AddressIsRVA, bool ReturnType);
```

The `ReturnType` parameter controls whether the function returns the converted address or 0 on failure. The extended version supports both VA and RVA inputs through the `AddressIsRVA` parameter.

### File Offset to Virtual Address

```c
ULONG_PTR ConvertFileOffsetToVA(ULONG_PTR FileMapVA, ULONG_PTR AddressToConvert, bool ReturnType);
ULONG_PTR ConvertFileOffsetToVAEx(ULONG_PTR FileMapVA, DWORD FileSize, ULONG_PTR ImageBase, 
                                  ULONG_PTR AddressToConvert, bool ReturnType);
```

### Section Analysis

```c
long GetPE32SectionNumberFromVA(ULONG_PTR FileMapVA, ULONG_PTR AddressToConvert);
```

This function determines which section contains a given virtual address, returning the zero-based section index or -1 if the address is not within any section.

Sources: [SDK/C/TitanEngine.h:754-758]()

## PE Validation and Analysis

TitanEngine includes comprehensive PE validation capabilities that analyze file structure integrity and identify common corruption patterns.

### File Status Analysis

The `FILE_STATUS_INFO` structure provides detailed analysis results:

| Field | Type | Purpose |
|-------|------|---------|
| OveralEvaluation | BYTE | Overall file health assessment |
| FileIs64Bit | bool | Architecture detection |
| FileIsDLL | bool | File type identification |
| SignatureMZ | BYTE | DOS header validation |
| SignaturePE | BYTE | PE header validation |
| ImportTable | BYTE | Import table integrity |
| ExportTable | BYTE | Export table integrity |
| SectionTable | BYTE | Section table validation |

```c
bool IsPE32FileValidEx(const char* szFileName, DWORD CheckDepth, LPVOID FileStatusInfo);
```

The `CheckDepth` parameter controls analysis thoroughness, with higher values performing more comprehensive validation.

Sources: [SDK/C/TitanEngine.h:524-553](), [TitanEngine/stdafx.h:853-882]()

### File Repair Capabilities

The `FILE_FIX_INFO` structure tracks repair operations:

```c
bool FixBrokenPE32FileEx(const char* szFileName, LPVOID FileStatusInfo, LPVOID FileFixInfo);
```

This function attempts to repair identified PE file corruption, documenting all modifications in the `FILE_FIX_INFO` structure for analysis and potential rollback.

Sources: [SDK/C/TitanEngine.h:555-592](), [TitanEngine/stdafx.h:884-921]()

### DLL Detection

```c
bool IsFileDLL(const char* szFileName, ULONG_PTR FileMapVA);
```

This utility function determines whether a PE file is a dynamic link library based on its characteristics field and other indicators.

Sources: [SDK/C/TitanEngine.h:773-774]()

---

# Page: Process and Memory Dumping

# Process and Memory Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.OEPFinder.cpp](TitanEngine/Global.OEPFinder.cpp)
- [TitanEngine/TitanEngine.Dumper.cpp](TitanEngine/TitanEngine.Dumper.cpp)
- [TitanEngine/TitanEngine.Process.cpp](TitanEngine/TitanEngine.Process.cpp)
- [TitanEngine/TitanEngine.Tracer.cpp](TitanEngine/TitanEngine.Tracer.cpp)

</details>



This document covers TitanEngine's comprehensive process and memory dumping capabilities, including process memory extraction, code tracing for analysis, and Original Entry Point (OEP) detection. These systems work together to analyze running processes, extract executable images, and locate the true entry points of packed or protected executables.

For PE file structure manipulation and static analysis, see [PE File Structure and Parsing](#5.1). For import table reconstruction after dumping, see [Import Table Reconstruction](#5.3).

## Process Dumping System

The process dumping system provides functionality to extract executable images from memory and save them as valid PE files. The core dumping engine handles both 32-bit and 64-bit processes with proper PE header reconstruction.

### Process Dumping Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        DumpProcess["DumpProcess()"]
        DumpProcessEx["DumpProcessEx()"] 
        DumpProcessW["DumpProcessW()"]
        DumpProcessExW["DumpProcessExW()"]
    end
    
    subgraph "Core Dumping Engine"
        HeaderValidation["EngineValidateHeader()"]
        MemoryRead["MemoryReadSafe()"]
        PathCreation["EngineCreatePathForFileW()"]
        HandleManagement["EngineOpenProcess()<br/>EngineCloseHandle()"]
    end
    
    subgraph "PE Processing"
        DOSHeader["PIMAGE_DOS_HEADER"]
        PEHeader32["PIMAGE_NT_HEADERS32"]
        PEHeader64["PIMAGE_NT_HEADERS64"] 
        SectionHeaders["PIMAGE_SECTION_HEADER"]
    end
    
    subgraph "Memory Management"
        DynBuf["DynBuf.Allocate()"]
        ReadProcessMemory["ReadProcessMemory()"]
        WriteFile["WriteFile()"]
    end
    
    DumpProcess --> DumpProcessW
    DumpProcessEx --> DumpProcessExW
    DumpProcessW --> HeaderValidation
    DumpProcessW --> MemoryRead
    DumpProcessW --> PathCreation
    
    HeaderValidation --> DOSHeader
    HeaderValidation --> PEHeader32
    HeaderValidation --> PEHeader64
    
    MemoryRead --> ReadProcessMemory
    MemoryRead --> DynBuf
    
    DOSHeader --> SectionHeaders
    SectionHeaders --> WriteFile
```

Sources: [TitanEngine/TitanEngine.Dumper.cpp:7-255]()

### Process Dumping Implementation

The `DumpProcessW` function performs the core dumping logic with these key steps:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1. Header Reading | `ReadProcessMemory()` with 0x1000 initial size | Read PE headers from process memory |
| 2. Header Validation | `EngineValidateHeader()` | Verify DOS/PE signatures and structure |
| 3. Size Calculation | Calculate `AlignedHeaderSize` | Determine actual header size needed |
| 4. Architecture Detection | Check `IMAGE_NT_OPTIONAL_HDR32_MAGIC` vs `IMAGE_NT_OPTIONAL_HDR64_MAGIC` | Handle PE32 vs PE64 |
| 5. Section Processing | Iterate through `IMAGE_SECTION_HEADER` | Fix section alignments and offsets |
| 6. Memory Dumping | Page-by-page reading with `TITANENGINE_PAGESIZE` | Extract process image data |

The dumping process handles both PE32 and PE64 formats with separate code paths [TitanEngine/TitanEngine.Dumper.cpp:98-245]().

```mermaid
flowchart TD
    Start["Process Handle + ImageBase"] --> ReadHeaders["ReadProcessMemory()<br/>Read initial 0x1000 bytes"]
    ReadHeaders --> ValidateHeaders["EngineValidateHeader()<br/>Check DOS/PE signatures"]
    ValidateHeaders --> CalcSize["Calculate CalculatedHeaderSize<br/>Based on sections"]
    CalcSize --> CheckSize{Size > 0x1000?}
    CheckSize -->|Yes| ReadMore["ReadProcessMemory()<br/>Read AlignedHeaderSize"]
    CheckSize -->|No| DetectArch["Detect PE32 vs PE64<br/>Check OptionalHeader.Magic"]
    ReadMore --> DetectArch
    
    DetectArch --> PE32["PE32 Handler<br/>Process 32-bit image"]
    DetectArch --> PE64["PE64 Handler<br/>Process 64-bit image"]
    
    PE32 --> FixSections32["Fix section headers<br/>PointerToRawData = VirtualAddress"]
    PE64 --> FixSections64["Fix section headers<br/>PointerToRawData = VirtualAddress"]
    
    FixSections32 --> WriteHeaders["WriteFile()<br/>Write fixed headers"]
    FixSections64 --> WriteHeaders
    
    WriteHeaders --> DumpLoop["Page-by-page dumping<br/>TITANENGINE_PAGESIZE chunks"]
    DumpLoop --> MemRead["MemoryReadSafe()<br/>Safe memory reading"]
    MemRead --> WriteData["WriteFile()<br/>Write to dump file"]
    WriteData --> Complete["Dumping Complete"]
```

Sources: [TitanEngine/TitanEngine.Dumper.cpp:42-255]()

## Memory Dumping Operations

Beyond process dumping, TitanEngine provides granular memory dumping capabilities for specific memory regions, modules, and memory analysis.

### Memory Dumping Functions

```mermaid
graph LR
    subgraph "Memory Dumping API"
        DumpMemory["DumpMemory()"]
        DumpMemoryW["DumpMemoryW()"]
        DumpRegions["DumpRegions()"]
        DumpRegionsW["DumpRegionsW()"]
        DumpModule["DumpModule()"]
        DumpModuleW["DumpModuleW()"]
    end
    
    subgraph "Core Operations"
        VirtualQuery["VirtualQueryEx()"]
        EnumModules["EnumProcessModules()"]
        GetModuleInfo["GetModuleInformation()"]
        MemReadSafe["MemoryReadSafe()"]
    end
    
    DumpMemoryW --> MemReadSafe
    DumpRegionsW --> VirtualQuery
    DumpRegionsW --> EnumModules
    DumpModuleW --> EnumModules
    DumpModuleW --> GetModuleInfo
    
    MemReadSafe --> VirtualQuery
```

Sources: [TitanEngine/TitanEngine.Dumper.cpp:290-549]()

The `DumpRegionsW` function performs comprehensive memory region enumeration and selective dumping:

1. **Module Enumeration**: Uses `EnumProcessModules()` to identify loaded modules [TitanEngine/TitanEngine.Dumper.cpp:406]()
2. **Memory Walking**: `VirtualQueryEx()` walks through all memory regions [TitanEngine/TitanEngine.Dumper.cpp:411]()
3. **Filtering Logic**: Excludes `PAGE_NOACCESS` and module base addresses [TitanEngine/TitanEngine.Dumper.cpp:426]()
4. **Selective Dumping**: Optional filtering for regions above image base [TitanEngine/TitanEngine.Dumper.cpp:428]()

## Code Tracing and Analysis

The tracing system provides sophisticated code analysis capabilities for detecting API calls, analyzing instruction patterns, and identifying code redirection techniques used by packers and protectors.

### Tracer Architecture

```mermaid
graph TB
    subgraph "Tracing API"
        TracerInit["TracerInit()"]
        TracerLevel1["TracerLevel1()"]
        HashTracerLevel1["HashTracerLevel1()"]
        TracerDetectRedirection["TracerDetectRedirection()"]
        TracerFixKnownRedirection["TracerFixKnownRedirection()"]
    end
    
    subgraph "Core Tracing Engine"  
        EngineGlobalTracerHandler1["EngineGlobalTracerHandler1()"]
        StaticLengthDisassemble["StaticLengthDisassemble()"]
        ImporterGetAPINameFromDebugee["ImporterGetAPINameFromDebugee()"]
        EngineHashMemory["EngineHashMemory()"]
    end
    
    subgraph "Instruction Analysis"
        JumpAnalysis["Jump Instructions<br/>0xE9, 0xFF25, 0xEB"]
        CallAnalysis["Call Instructions<br/>0xE8"]
        PushRetAnalysis["Push+Ret Pattern<br/>0x68 + 0xC3"]
        MovAnalysis["MOV Optimizations<br/>0x8A-0x8B variants"]
    end
    
    TracerLevel1 --> EngineGlobalTracerHandler1
    HashTracerLevel1 --> EngineGlobalTracerHandler1
    EngineGlobalTracerHandler1 --> StaticLengthDisassemble
    EngineGlobalTracerHandler1 --> ImporterGetAPINameFromDebugee
    EngineGlobalTracerHandler1 --> EngineHashMemory
    
    EngineGlobalTracerHandler1 --> JumpAnalysis
    EngineGlobalTracerHandler1 --> CallAnalysis  
    EngineGlobalTracerHandler1 --> PushRetAnalysis
    EngineGlobalTracerHandler1 --> MovAnalysis
```

Sources: [TitanEngine/TitanEngine.Tracer.cpp:11-525]()

### Redirection Detection Patterns

The tracer system recognizes numerous packer/protector redirection patterns:

| Pattern ID | Packer/Protector | Signature | Detection Logic |
|------------|------------------|-----------|-----------------|
| 0 | PeX 0.99 | `EB 01` + register operations | Jump + register push/immediate |
| 1 | RLP 0.7.4, CryptoPeProtector 0.9.x | `68 ?? ?? ?? ?? 81` | Push + SUB/XOR/ADD operations |
| 2 | tELock 0.80-0.85 | `FF 25` | Near jump through memory |
| 3 | tELock 0.90-0.95 | `FF 35` + `C3` | Push memory + return |
| 4 | tELock 0.96-0.98 | Various `EB` patterns | Short jumps with code obfuscation |
| 5 | tELock 0.99-1.0 | Complex arithmetic patterns | Mathematical obfuscation |
| 8 | AlexProtector 1.x | `EB 01 C9 60 0F 31` | Jump + RDTSC timing |
| 9 | SVKP 1.x | Hash-based detection | Cryptographic hash matching |

Sources: [TitanEngine/TitanEngine.Tracer.cpp:707-1113]()

The `TracerFixKnownRedirection` function provides specific fix routines for each detected pattern [TitanEngine/TitanEngine.Tracer.cpp:1115-1423]().

## Original Entry Point Detection

The OEP (Original Entry Point) finder system monitors memory access patterns and section modifications to detect when packed code unpacks itself and begins execution at the true entry point.

### OEP Detection System

```mermaid
stateDiagram-v2
    [*] --> GenericOEPFileInitW : "Initialize with target file"
    GenericOEPFileInitW --> GenericOEPTraceInit : "Parse PE sections"
    GenericOEPTraceInit --> SetAPIBreakpoints : "Hook VirtualProtect, GetModuleHandleW"
    SetAPIBreakpoints --> WaitForUnpacking : "Monitor memory access"
    
    WaitForUnpacking --> GenericOEPLibraryDetailsHit : "Library load detected"
    GenericOEPLibraryDetailsHit --> SetMemoryBreakpoints : "Set memory BPX on code sections"
    
    SetMemoryBreakpoints --> GenericOEPTraceHit : "Memory access detected"
    GenericOEPTraceHit --> GenericOEPTraceHited : "Single step"
    GenericOEPTraceHited --> HashComparison : "Compare section hashes"
    
    HashComparison --> OEPFound : "Original code modified"
    HashComparison --> WaitForUnpacking : "Continue monitoring"
    
    OEPFound --> [*] : "Callback or stop debug"
```

Sources: [TitanEngine/Global.OEPFinder.cpp:1-296]()

### OEP Detection Data Structures

The `GenericOEPTracerData` structure maintains the state for OEP detection:

```mermaid
classDiagram
    class GenericOEPTracerData {
        +ULONG_PTR OriginalImageBase
        +ULONG_PTR LoadedImageBase  
        +ULONG_PTR OriginalEntryPoint
        +DWORD SizeOfImage
        +int SectionNumber
        +int OriginalEntryPointNum
        +bool FileIsDLL
        +SectionData[MAX_SECTIONS]
        +LPVOID EPCallBack
        +LPVOID InitCallBack
    }
    
    class SectionData {
        +DWORD SectionVirtualOffset
        +DWORD SectionVirtualSize
        +DWORD SectionAttributes
        +LPVOID AllocatedSection
        +bool AccessedAlready
    }
    
    GenericOEPTracerData --> SectionData : "Contains array of"
```

The OEP detection process:

1. **File Analysis**: Parse PE sections and create memory snapshots [TitanEngine/Global.OEPFinder.cpp:215-225]()
2. **API Monitoring**: Hook `VirtualProtect`, `GetModuleHandleW`, `LoadLibraryExW` [TitanEngine/Global.OEPFinder.cpp:226-228]()
3. **Memory Breakpoints**: Set breakpoints on executable sections [TitanEngine/Global.OEPFinder.cpp:179-182]()
4. **Hash Comparison**: Compare current memory with original sections [TitanEngine/Global.OEPFinder.cpp:96-97]()
5. **OEP Detection**: Trigger callback when unpacked code is detected [TitanEngine/Global.OEPFinder.cpp:110-132]()

Sources: [TitanEngine/Global.OEPFinder.cpp:10-296]()

## Integration with Memory Operations

The dumping system integrates with TitanEngine's safe memory operations to handle access violations and protected memory regions gracefully.

### Safe Memory Access Pattern

```mermaid
sequenceDiagram
    participant Client as "Dumping Function"
    participant SafeRead as "MemoryReadSafe()"
    participant WinAPI as "ReadProcessMemory()"
    participant SEH as "Exception Handler"
    
    Client->>SafeRead: Request memory read
    SafeRead->>WinAPI: ReadProcessMemory()
    
    alt Success
        WinAPI->>SafeRead: Data returned
        SafeRead->>Client: Return data
    else Access Violation
        WinAPI->>SEH: Exception raised
        SEH->>SafeRead: Handle gracefully
        SafeRead->>Client: Return partial/zero data
    end
```

The memory dumping functions use `MemoryReadSafe()` throughout to ensure robust operation even when encountering protected or inaccessible memory regions [TitanEngine/TitanEngine.Dumper.cpp:151,225,325,334]().

Sources: [TitanEngine/TitanEngine.Dumper.cpp:7-549](), [TitanEngine/TitanEngine.Tracer.cpp:11-1525](), [TitanEngine/Global.OEPFinder.cpp:1-296](), [TitanEngine/TitanEngine.Process.cpp:1-143]()

---

# Page: Import Table Reconstruction

# Import Table Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.Importer.cpp](TitanEngine/Global.Engine.Importer.cpp)
- [TitanEngine/Global.Engine.Importer.h](TitanEngine/Global.Engine.Importer.h)
- [TitanEngine/TitanEngine.Importer.cpp](TitanEngine/TitanEngine.Importer.cpp)

</details>



## Purpose and Scope

The Import Table Reconstruction system provides comprehensive capabilities for analyzing, reconstructing, and fixing Import Address Tables (IAT) in PE files. This system is essential for unpacking and reconstructing executables where the original import table has been destroyed or obfuscated. The system integrates with the Scylla library to perform advanced IAT reconstruction and supports both automatic and manual import resolution.

For information about PE file structure parsing, see [PE File Structure and Parsing](#5.1). For process dumping capabilities, see [Process and Memory Dumping](#5.2).

## System Architecture

The Import Table Reconstruction system is built around several key components that work together to provide comprehensive IAT management:

```mermaid
graph TB
    subgraph "Public API Layer"
        AddDLL["ImporterAddNewDll<br/>ImporterAddNewAPI"]
        Export["ImporterExportIAT<br/>ImporterExportIATEx"]
        AutoFix["ImporterAutoFixIAT<br/>ImporterAutoFixIATEx"]
        Search["ImporterAutoSearchIAT<br/>ImporterAutoSearchIATEx"]
    end
    
    subgraph "Scylla Integration"
        ScyllaCore["scylla_addModule<br/>scylla_addImport<br/>scylla_fixDump"]
        ScyllaSearch["scylla_searchIAT<br/>scylla_getImports"]
        ScyllaQuery["scylla_getModuleCount<br/>scylla_getImportCount"]
    end
    
    subgraph "Remote Process Operations"
        ModuleOps["EngineGetModuleBaseRemote<br/>EngineGetProcAddressRemote"]
        APIQuery["EngineGetAPINameRemote<br/>EngineGetAPIOrdinalRemote"]
        AddressConv["EngineGetAddressRemote<br/>EngineGetAddressLocal"]
    end
    
    subgraph "File Operations"
        IATCopy["ImporterCopyOriginalIAT<br/>ImporterCopyOriginalIATW"]
        LoadTable["ImporterLoadImportTable<br/>ImporterLoadImportTableW"]
        PEOps["MapFileEx<br/>ConvertVAtoFileOffset"]
    end
    
    AddDLL --> ScyllaCore
    Export --> ScyllaCore
    AutoFix --> ScyllaSearch
    Search --> ScyllaSearch
    
    AutoFix --> ModuleOps
    APIQuery --> PEOps
    ModuleOps -.-> APIQuery
    
    IATCopy --> PEOps
    LoadTable --> PEOps
```

Sources: [TitanEngine/TitanEngine.Importer.cpp:1-677](), [TitanEngine/Global.Engine.Importer.cpp:1-353]()

## Scylla Library Integration

The system heavily relies on the Scylla library for core IAT reconstruction functionality. TitanEngine acts as a wrapper around Scylla, providing a simplified interface:

```mermaid
graph LR
    subgraph "TitanEngine API"
        TEAddDLL["ImporterAddNewDll"]
        TEAddAPI["ImporterAddNewAPI"] 
        TEExport["ImporterExportIAT"]
        TESearch["ImporterAutoSearchIAT"]
        TEFix["ImporterAutoFixIAT"]
    end
    
    subgraph "Scylla Functions"
        SAddMod["scylla_addModule"]
        SAddImp["scylla_addImport"]
        SFixDump["scylla_fixDump"]
        SSearchIAT["scylla_searchIAT"]
        SGetImports["scylla_getImports"]
    end
    
    TEAddDLL --> SAddMod
    TEAddAPI --> SAddImp
    TEExport --> SFixDump
    TESearch --> SSearchIAT
    TEFix --> SGetImports
```

| TitanEngine Function | Scylla Function | Purpose |
|---------------------|-----------------|---------|
| `ImporterAddNewDll` | `scylla_addModule` | Add DLL module to reconstruction list |
| `ImporterAddNewAPI` | `scylla_addImport` | Add API import to reconstruction list |
| `ImporterExportIAT` | `scylla_fixMappedDump` | Export reconstructed IAT to memory-mapped file |
| `ImporterAutoSearchIAT` | `scylla_searchIAT` | Automatically locate IAT in process memory |
| `ImporterAutoFixIAT` | `scylla_getImports` | Automatically reconstruct imports |

Sources: [TitanEngine/TitanEngine.Importer.cpp:11-42](), [TitanEngine/TitanEngine.Importer.cpp:529-546]()

## Import Management API

The system provides functions for manually building import tables by adding modules and APIs:

```mermaid
sequenceDiagram
    participant Client
    participant ImporterAPI as "Importer API"
    participant Scylla
    
    Client->>ImporterAPI: ImporterAddNewDll("kernel32.dll", FirstThunk)
    ImporterAPI->>Scylla: scylla_addModule(L"kernel32.dll", FirstThunk)
    
    Client->>ImporterAPI: ImporterAddNewAPI("GetProcAddress", ThunkValue)
    ImporterAPI->>Scylla: scylla_addImport(L"GetProcAddress", ThunkValue)
    
    Client->>ImporterAPI: ImporterAddNewOrdinalAPI(OrdinalNum, ThunkValue)
    ImporterAPI->>ImporterAPI: Cast ordinal to API name
    ImporterAPI->>Scylla: scylla_addImport(APIName, ThunkValue)
    
    Client->>ImporterAPI: ImporterGetAddedDllCount()
    ImporterAPI->>Scylla: scylla_getModuleCount()
    
    Client->>ImporterAPI: ImporterExportIAT(StorePlace, FileMapVA, hFileMap)
    ImporterAPI->>Scylla: scylla_fixMappedDump(StorePlace, FileMapVA, hFileMap)
```

Sources: [TitanEngine/TitanEngine.Importer.cpp:11-52]()

## Automatic IAT Reconstruction

The `ImporterAutoFixIAT` functions provide comprehensive automatic IAT reconstruction with multiple configuration options:

```mermaid
flowchart TD
    Start["ImporterAutoFixIATEx called"]
    
    Dump{DumpRunningProcess?}
    DumpProc["DumpProcessW()<br/>Dump process to file"]
    
    SearchIAT["scylla_searchIAT()<br/>Locate IAT in memory"]
    
    CheckResult{Search Result}
    ErrorProc["Return 0x401<br/>(Process terminated)"]
    ErrorNoAPI["Return 0x405<br/>(No API found)"]
    
    GetImports["scylla_getImports()<br/>Read import information"]
    
    ValidateImports{scylla_importsValid()}
    ErrorInvalid["Return 0x405<br/>(Invalid imports)"]
    
    FixDump["scylla_fixDump()<br/>Apply IAT to file"]
    
    CheckFix{Fix Result}
    ErrorWrite["Return 0x407<br/>(IAT write error)"]
    
    Realign{RealignFile?}
    RealignPE["RealignPE()<br/>Realign PE sections"]
    
    Success["Return 0x400<br/>(Success)"]
    
    Start --> Dump
    Dump -->|Yes| DumpProc
    Dump -->|No| SearchIAT
    DumpProc --> SearchIAT
    
    SearchIAT --> CheckResult
    CheckResult -->|SCY_ERROR_PROCOPEN| ErrorProc
    CheckResult -->|SCY_ERROR_IATNOTFOUND| ErrorNoAPI
    CheckResult -->|Success| GetImports
    
    GetImports --> ValidateImports
    ValidateImports -->|Invalid| ErrorInvalid
    ValidateImports -->|Valid| FixDump
    
    FixDump --> CheckFix
    CheckFix -->|SCY_ERROR_IATWRITE| ErrorWrite
    CheckFix -->|Success| Realign
    
    Realign -->|Yes| RealignPE
    Realign -->|No| Success
    RealignPE --> Success
```

Sources: [TitanEngine/TitanEngine.Importer.cpp:588-664]()

## Remote Process Operations

The system includes comprehensive functions for querying import information from remote processes:

| Function Category | Key Functions | Purpose |
|------------------|---------------|---------|
| **Module Base Resolution** | `EngineGetModuleBaseRemote` | Get base address of loaded modules |
| **API Address Resolution** | `EngineGetProcAddressRemote` | Get remote API addresses |
| **API Name Resolution** | `EngineGetAPINameRemote` | Resolve API names from addresses |
| **Address Translation** | `EngineGetAddressRemote`<br/>`EngineGetAddressLocal` | Convert between local and remote addresses |
| **Module Information** | `ImporterGetDLLNameFromDebugee` | Get DLL names from process |

```mermaid
graph TB
    subgraph "Remote Process Query"
        GetModBase["EngineGetModuleBaseRemote<br/>Find module containing address"]
        GetAPIName["EngineGetAPINameRemote<br/>Extract API name from exports"]
        GetOrdinal["EngineGetAPIOrdinalRemote<br/>Get API ordinal number"]
    end
    
    subgraph "Windows APIs Used"
        EnumMods["EnumProcessModules<br/>List loaded modules"]
        GetModInfo["GetModuleInformation<br/>Get module details"]
        GetModName["GetModuleFileNameEx<br/>Get module path"]
        MapFile["MapFileEx<br/>Map PE file to memory"]
    end
    
    subgraph "PE Export Analysis"
        ValidateHdr["EngineValidateHeader<br/>Validate PE structure"]
        ConvertVA["ConvertVAtoFileOffset<br/>VA to file offset conversion"] 
        ParseExports["Parse IMAGE_EXPORT_DIRECTORY<br/>Extract export information"]
    end
    
    GetModBase --> EnumMods
    GetModBase --> GetModInfo
    GetAPIName --> GetModName
    GetAPIName --> MapFile
    GetAPIName --> ValidateHdr
    GetAPIName --> ConvertVA
    GetAPIName --> ParseExports
    GetOrdinal --> ParseExports
```

Sources: [TitanEngine/Global.Engine.Importer.cpp:69-137](), [TitanEngine/Global.Engine.Importer.cpp:200-281](), [TitanEngine/Global.Engine.Importer.cpp:283-352]()

## IAT Search and Analysis

The automatic IAT search functionality provides intelligent scanning of process memory to locate Import Address Tables:

```mermaid
graph LR
    subgraph "Search Process"
        AutoSearch["ImporterAutoSearchIAT<br/>Entry point"]
        ScyllaSearch["scylla_searchIAT<br/>Core search algorithm"]
        GetImports["scylla_getImports<br/>Extract import data"]
    end
    
    subgraph "Search Parameters"
        ProcessId["Process ID"]
        SearchStart["Search start address"]
        IATResults["IAT start & size results"]
    end
    
    subgraph "Fallback Method"
        AutoSearchEx["ImporterAutoSearchIATEx<br/>Dump-based search"]
        DumpTemp["Create temporary dump"]
        SearchDump["Search in dumped file"]
    end
    
    ProcessId --> AutoSearch
    SearchStart --> AutoSearch
    AutoSearch --> ScyllaSearch
    ScyllaSearch --> GetImports
    GetImports --> IATResults
    
    AutoSearchEx --> DumpTemp
    DumpTemp --> SearchDump
    SearchDump --> AutoSearch
```

Sources: [TitanEngine/TitanEngine.Importer.cpp:518-566]()

## File-Based Import Operations

The system supports copying and manipulating import tables directly from PE files:

```mermaid
sequenceDiagram
    participant Client
    participant ImporterAPI as "Importer API"
    participant FileSystem as "File System"
    participant PEParser as "PE Parser"
    
    Client->>ImporterAPI: ImporterCopyOriginalIAT(original, dump)
    ImporterAPI->>FileSystem: MapFileEx(original, READ)
    ImporterAPI->>FileSystem: MapFileEx(dump, ALL)
    
    ImporterAPI->>PEParser: EngineValidateHeader()
    PEParser-->>ImporterAPI: Validation result
    
    ImporterAPI->>PEParser: GetPE32SectionNumberFromVA(IAT_VA)
    PEParser-->>ImporterAPI: Section number
    
    ImporterAPI->>PEParser: ConvertVAtoFileOffset(IAT_VA)
    PEParser-->>ImporterAPI: File offset
    
    ImporterAPI->>ImporterAPI: RtlMoveMemory(copy IAT section)
    ImporterAPI->>PEParser: SetPE32DataForMappedFile(update headers)
    
    ImporterAPI->>FileSystem: UnMapFileEx(close files)
```

The `ImporterCopyOriginalIAT` function performs a complete IAT section copy operation, including:

1. **File Mapping**: Maps both source and destination PE files
2. **Header Validation**: Ensures valid PE structure
3. **Section Location**: Identifies IAT section location  
4. **Data Copy**: Copies entire IAT section data
5. **Header Update**: Updates import directory entries

Sources: [TitanEngine/TitanEngine.Importer.cpp:235-337]()

## Error Handling and Return Codes

The automatic IAT fixing functions use a comprehensive error code system:

| Return Code | Meaning | Cause |
|-------------|---------|--------|
| `0x400` | Success | IAT successfully reconstructed |
| `0x401` | Process terminated | Target process no longer accessible |
| `0x405` | No API found | IAT search failed or imports invalid |
| `0x406` | Realign failed | PE realignment operation failed |
| `0x407` | IAT write error | Failed to write reconstructed IAT |

These codes allow clients to distinguish between different failure modes and take appropriate recovery actions.

Sources: [TitanEngine/TitanEngine.Importer.cpp:624-663]()

---

# Page: Static File Operations

# Static File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.GUI.cpp](TitanEngine/Global.Engine.GUI.cpp)
- [TitanEngine/TitanEngine.Debugger.Helper.cpp](TitanEngine/TitanEngine.Debugger.Helper.cpp)
- [TitanEngine/TitanEngine.PE.Overlay.cpp](TitanEngine/TitanEngine.PE.Overlay.cpp)
- [TitanEngine/TitanEngine.Realigner.cpp](TitanEngine/TitanEngine.Realigner.cpp)
- [TitanEngine/TitanEngine.Resourcer.cpp](TitanEngine/TitanEngine.Resourcer.cpp)
- [TitanEngine/TitanEngine.Static.cpp](TitanEngine/TitanEngine.Static.cpp)

</details>



Static File Operations provides TitanEngine's comprehensive file manipulation capabilities for offline analysis and modification of PE files, memory decryption, decompression, resource extraction, and GUI-based unpacking tools. These operations work on files without requiring them to be loaded into a running process, making them ideal for malware analysis, unpacking, and file format analysis.

For dynamic process operations and memory dumping, see [Process and Memory Dumping](#5.2). For PE structure analysis and parsing, see [PE File Structure and Parsing](#5.1).

## File Loading and Management System

The static file loading system provides two modes of operation: direct file mapping and simulated NT loader functionality. The core functions handle both ANSI and Unicode file paths through paired function sets.

```mermaid
flowchart TD
    StaticFileLoad["StaticFileLoad()"] --> SimulateLoadCheck{"SimulateLoad?"}
    StaticFileLoadW["StaticFileLoadW()"] --> SimulateLoadCheck
    
    SimulateLoadCheck -->|false| MapFileEx["MapFileEx()"]
    SimulateLoadCheck -->|true| ResourcerLoad["ResourcerLoadFileForResourceUse()"]
    
    MapFileEx --> FileHandle["File Handle + Map + VA"]
    ResourcerLoad --> EngineSimulate["EngineSimulateNtLoader()"]
    EngineSimulate --> VirtualMemory["Virtual Memory Copy"]
    
    FileHandle --> StaticFileUnload["StaticFileUnload()"]
    VirtualMemory --> StaticFileUnload
    
    StaticFileUnload --> CommitCheck{"CommitChanges?"}
    CommitCheck -->|false| ResourcerFree["ResourcerFreeLoadedFile()"]
    CommitCheck -->|true| PEReconstruct["PE Reconstruction"]
    
    PEReconstruct --> SectionCopy["Copy Sections to File"]
    SectionCopy --> UnMapFileEx["UnMapFileEx()"]
```

**Basic File Operations**

The `StaticFileOpen` and `StaticFileClose` functions provide simple file access for reading content without complex mapping operations.

| Function | Purpose | Parameters |
|----------|---------|------------|
| `StaticFileOpen` | Opens file for basic access | Filename, access mode, handle output |
| `StaticFileGetContent` | Reads file content at position | Handle, position, buffer, size |
| `StaticFileClose` | Closes file handle | File handle |

Sources: [TitanEngine/TitanEngine.Static.cpp:9-243]()

## Memory Decryption System

The memory decryption system supports multiple algorithms and operation modes for analyzing packed or encrypted executables. It provides both built-in algorithms and callback-based custom decryption.

```mermaid
flowchart LR
    subgraph "Built-in Algorithms"
        XOR["XOR Decryption"]
        SUB["SUB Decryption"] 
        ADD["ADD Decryption"]
    end
    
    subgraph "Key Sizes"
        BYTE["1 Byte"]
        WORD["2 Bytes"]
        DWORD["4 Bytes"]
        QWORD["8 Bytes"]
    end
    
    subgraph "Operation Modes"
        Forward["Forward Direction"]
        Backward["Backward Direction"]
        Callback["Custom Callback"]
    end
    
    StaticMemoryDecrypt --> XOR
    StaticMemoryDecrypt --> SUB
    StaticMemoryDecrypt --> ADD
    
    StaticMemoryDecryptEx --> Callback
    StaticMemoryDecryptSpecial --> Backward
    StaticMemoryDecryptSpecial --> Callback
    
    StaticSectionDecrypt --> StaticMemoryDecrypt
```

**Decryption Algorithm Implementation**

The decryption functions operate on memory buffers with configurable key sizes and algorithms:

- **UE_STATIC_DECRYPTOR_XOR**: XOR operation with specified key
- **UE_STATIC_DECRYPTOR_SUB**: Subtraction operation with specified key  
- **UE_STATIC_DECRYPTOR_ADD**: Addition operation with specified key
- **UE_STATIC_DECRYPTOR_BACKWARD**: Processes memory in reverse direction

Key sizes supported: `UE_STATIC_KEY_SIZE_1` (1 byte), `UE_STATIC_KEY_SIZE_2` (2 bytes), `UE_STATIC_KEY_SIZE_4` (4 bytes), `UE_STATIC_KEY_SIZE_8` (8 bytes).

**Section-Specific Decryption**

The `StaticSectionDecrypt` function targets specific PE sections, handling both simulated loads (virtual addresses) and file-based loads (raw file offsets).

Sources: [TitanEngine/TitanEngine.Static.cpp:245-428]()

## Decompression Support

The static decompression system supports multiple compression algorithms commonly used in packed executables and malware.

```mermaid
graph TB
    StaticMemoryDecompress --> AlgorithmCheck{"Algorithm Type"}
    
    AlgorithmCheck -->|UE_STATIC_APLIB| APLIB["APLIB Decompression"]
    AlgorithmCheck -->|UE_STATIC_LZMA| LZMA["LZMA Decompression"]
    
    APLIB --> APLibASM["aP_depack_asm_safe()"]
    APLIB --> APLibSafe["aPsafe_depack()"]
    
    LZMA --> LzmaProps["CLzmaProps Structure"]
    LZMA --> LzmaDecode["LzmaDecode()"]
    LZMA --> ISzAlloc["ISzAlloc Interface"]
    
    LzmaProps --> LzmaAllocMem["LzmaAllocMem()"]
    LzmaProps --> LzmaFreeMem["LzmaFreeMem()"]
```

**Supported Algorithms:**
- **APLIB**: High-compression ratio algorithm with assembly-optimized decompression
- **LZMA**: Lempel-Ziv-Markov chain algorithm with customizable properties

The decompression functions require source buffer, source size, destination buffer, and destination size parameters, returning success/failure status.

Sources: [TitanEngine/TitanEngine.Static.cpp:430-458]()

## Raw Memory Copy Operations

The raw memory copy system provides file extraction capabilities with support for virtual address translation and large file handling.

```mermaid
flowchart TD
    StaticRawMemoryCopy --> AddressCheck{"AddressIsRVA?"}
    
    AddressCheck -->|true| RVAConvert["Convert RVA to VA"]
    AddressCheck -->|false| DirectVA["Use VA directly"]
    
    RVAConvert --> ConvertVA["ConvertVAtoFileOffset()"]
    DirectVA --> ConvertVA
    
    ConvertVA --> SetFilePointer["SetFilePointer()"]
    SetFilePointer --> CopyLoop["Copy Loop (4KB chunks)"]
    
    CopyLoop --> ReadFile["ReadFile()"]
    ReadFile --> WriteFile["WriteFile()"]
    WriteFile --> SizeCheck{"Size > 4KB?"}
    
    SizeCheck -->|true| CopyLoop
    SizeCheck -->|false| Complete["Copy Complete"]
    
    StaticRawMemoryCopyEx --> DirectRaw["Direct Raw Address"]
    StaticRawMemoryCopyEx64 --> LargeFiles["64-bit File Support"]
```

**Copy Operation Variants:**

| Function | Purpose | Address Type |
|----------|---------|--------------|
| `StaticRawMemoryCopy` | Copy from VA/RVA | Virtual/Relative Virtual Address |
| `StaticRawMemoryCopyEx` | Copy from raw offset | Raw file offset (32-bit) |
| `StaticRawMemoryCopyEx64` | Copy from raw offset | Raw file offset (64-bit) |

All copy operations use buffered I/O with 4KB chunks and handle file size validation and path creation automatically.

Sources: [TitanEngine/TitanEngine.Static.cpp:460-739]()

## Hash Calculation Functions

The hashing system provides multiple algorithms for file and memory integrity verification and identification.

```mermaid
graph TB
    subgraph "Hash Functions"
        StaticHashMemory["StaticHashMemory()"]
        StaticHashFile["StaticHashFile()"]
    end
    
    subgraph "Algorithms"
        MD5["MD5 (16 bytes)"]
        SHA1["SHA1 (20 bytes)"]
        CRC32["CRC32 (4 bytes)"]
    end
    
    subgraph "Crypto API"
        CryptAcquireContext["CryptAcquireContext()"]
        CryptCreateHash["CryptCreateHash()"]
        CryptHashData["CryptHashData()"]
        CryptGetHashParam["CryptGetHashParam()"]
    end
    
    subgraph "Output Formats"
        StringOutput["Hex String"]
        BinaryOutput["Binary Data"]
    end
    
    StaticHashMemory --> MD5
    StaticHashMemory --> SHA1  
    StaticHashMemory --> CRC32
    StaticHashFile --> MD5
    StaticHashFile --> SHA1
    StaticHashFile --> CRC32
    
    MD5 --> CryptAcquireContext
    SHA1 --> CryptAcquireContext
    CRC32 --> EngineCrc32PartialCRC["EngineCrc32PartialCRC()"]
    
    CryptAcquireContext --> CryptCreateHash
    CryptCreateHash --> CryptHashData
    CryptHashData --> CryptGetHashParam
    
    CryptGetHashParam --> StringOutput
    CryptGetHashParam --> BinaryOutput
```

**Hash Algorithm Constants:**
- **UE_STATIC_HASH_MD5**: MD5 algorithm (CALG_MD5)
- **UE_STATIC_HASH_SHA1**: SHA1 algorithm (CALG_SHA)  
- **UE_STATIC_HASH_CRC32**: CRC32 algorithm (custom implementation)

Hash functions support both string and binary output formats, with automatic byte order handling for consistent results across platforms.

Sources: [TitanEngine/TitanEngine.Static.cpp:741-1113]()

## Resource Operation System

The resource system provides comprehensive PE resource manipulation capabilities, including extraction, enumeration, and search functionality.

```mermaid
flowchart TD
    subgraph "Resource Loading"
        ResourcerLoadFile["ResourcerLoadFileForResourceUse()"]
        EngineSimulateNtLoader["EngineSimulateNtLoader()"]
    end
    
    subgraph "Resource Operations"
        ResourcerFindResource["ResourcerFindResource()"]
        ResourcerExtractResource["ResourcerExtractResourceFromFile()"]
        ResourcerEnumerateResource["ResourcerEnumerateResource()"]
    end
    
    subgraph "PE Resource Structures"
        ResourceDirectory["IMAGE_RESOURCE_DIRECTORY"]
        ResourceDirectoryEntry["IMAGE_RESOURCE_DIRECTORY_ENTRY"] 
        ResourceDataEntry["IMAGE_RESOURCE_DATA_ENTRY"]
    end
    
    ResourcerLoadFile --> EngineSimulateNtLoader
    EngineSimulateNtLoader --> VirtualFree["VirtualFree() cleanup"]
    
    ResourcerFindResource --> MapFileEx["MapFileEx()"]
    MapFileEx --> ResourceDirectory
    ResourceDirectory --> ResourceDirectoryEntry
    ResourceDirectoryEntry --> ResourceDataEntry
    
    ResourcerExtractResource --> LoadLibrary["LoadLibrary()"]
    LoadLibrary --> FindResourceA["FindResource()"]
    FindResourceA --> LoadResource["LoadResource()"]
    LoadResource --> WriteFile["WriteFile()"]
```

**Resource Search Parameters:**
- **Resource Type**: String name or numeric ID
- **Resource Name**: String name or numeric ID  
- **Resource Language**: Specific language or `UE_RESOURCE_LANGUAGE_ANY`

The resource enumeration system uses callback functions to process each found resource, allowing custom filtering and processing logic.

Sources: [TitanEngine/TitanEngine.Resourcer.cpp:1-357]()

## Unpacker GUI System

The GUI unpacker provides a user-friendly interface for automated unpacking operations with configurable options for file realignment and overlay handling.

```mermaid
flowchart TD
    subgraph "GUI Components"
        DialogBox["Unpacker Dialog"]
        FileSelector["File Selection"]
        OptionsPanel["Options Panel"]
        LogDisplay["Progress Log"]
    end
    
    subgraph "GUI Functions"
        EngineGetFileDialog["EngineGetFileDialog()"]
        EngineWndProc["EngineWndProc()"]
    end
    
    subgraph "Unpacker Options"
        RealignFile["Realign File"]
        CopyOverlay["Copy Overlay"]
    end
    
    subgraph "Callback System"
        StartUnpacking["EngineStartUnpackingCallBack"]
        UnpackingProcess["Unpacking Process"]
    end
    
    DialogBox --> FileSelector
    FileSelector --> EngineGetFileDialog
    OptionsPanel --> RealignFile
    OptionsPanel --> CopyOverlay
    
    EngineWndProc --> IDC_UNPACK["IDC_UNPACK"]
    EngineWndProc --> IDC_BROWSE["IDC_BROWSE"]  
    EngineWndProc --> IDC_ABOUT["IDC_ABOUT"]
    
    IDC_UNPACK --> StartUnpacking
    StartUnpacking --> UnpackingProcess
    UnpackingProcess --> LogDisplay
```

**GUI Message Handling:**

The `EngineWndProc` function handles window messages for:
- **WM_INITDIALOG**: Dialog initialization and icon setup
- **WM_DROPFILES**: Drag-and-drop file handling
- **WM_COMMAND**: Button click processing
- **WM_CLOSE**: Dialog cleanup

**Unpacker Configuration:**
- **File Selection**: Browse dialog or drag-and-drop support
- **Realign File**: Automatically fix PE file alignment
- **Copy Overlay**: Preserve file overlay data
- **Progress Logging**: Real-time unpacking status display

Sources: [TitanEngine/Global.Engine.GUI.cpp:1-114]()

## PE Utility Functions

The PE utilities provide essential file format operations including checksum fixing and overlay management for maintaining PE file integrity.

```mermaid
graph TB
    subgraph "Checksum Operations"
        FixHeaderCheckSum["FixHeaderCheckSum()"]
        CheckSumMappedFile["CheckSumMappedFile()"]
        SetPE32Data["SetPE32Data()"]
    end
    
    subgraph "Overlay Operations"
        FindOverlay["FindOverlay()"]
        ExtractOverlay["ExtractOverlay()"] 
        AddOverlay["AddOverlay()"]
        CopyOverlay["CopyOverlay()"]
        RemoveOverlay["RemoveOverlay()"]
    end
    
    subgraph "File Analysis"
        SectionAnalysis["Section Analysis"]
        FileSize["File Size Calculation"]
        OverlayDetection["Overlay Detection"]
    end
    
    FixHeaderCheckSum --> MapFileEx["MapFileEx()"]
    MapFileEx --> CheckSumMappedFile
    CheckSumMappedFile --> SetPE32Data
    
    FindOverlay --> SectionAnalysis
    SectionAnalysis --> FileSize
    FileSize --> OverlayDetection
    
    ExtractOverlay --> FindOverlay
    AddOverlay --> FileSize
    CopyOverlay --> ExtractOverlay
    CopyOverlay --> AddOverlay
    RemoveOverlay --> FindOverlay
```

**Overlay Management Features:**
- **Detection**: Identifies overlay data beyond the last PE section
- **Extraction**: Saves overlay to separate file
- **Addition**: Appends overlay data to PE file
- **Copying**: Transfers overlay between files
- **Removal**: Truncates file to remove overlay

**Shared Overlay System:**
Global overlay path storage for temporary operations using `SetSharedOverlay` and `GetSharedOverlay` functions with both ANSI and Unicode support.

Sources: [TitanEngine/TitanEngine.Realigner.cpp:1-478](), [TitanEngine/TitanEngine.PE.Overlay.cpp:1-407]()

---

# Page: Utilities and Support Systems

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.Threading.cpp](TitanEngine/Global.Engine.Threading.cpp)
- [TitanEngine/Global.Engine.Threading.h](TitanEngine/Global.Engine.Threading.h)
- [TitanEngine/Global.Garbage.cpp](TitanEngine/Global.Garbage.cpp)

</details>



This document covers the supporting infrastructure that enables TitanEngine's core functionality. The utilities and support systems provide essential services including thread synchronization, resource management, and decompression capabilities that are used throughout the debugging and analysis operations.

For information about the core debugging functionality, see [Debugging System](#3). For details on PE file analysis infrastructure, see [PE File Analysis](#5).

## System Overview

The utilities and support systems form the foundational layer that enables safe multi-threaded operation and proper resource management across TitanEngine's complex debugging operations. These systems include:

- **Threading and Synchronization**: Critical section management for thread-safe operations
- **Resource Management**: Garbage collection system for cleanup operations  
- **LZMA Decompression**: Integrated decompression capabilities for handling compressed data
- **Helper Utilities**: Memory and string manipulation utilities

```mermaid
graph TB
    subgraph "Core Systems"
        DebugLoop["DebugLoop"]
        Breakpoints["Breakpoint Management"]
        ProcessOps["Process Operations"]
        PEAnalysis["PE File Analysis"]
    end
    
    subgraph "Utilities and Support"
        CriticalSectionLocker["CriticalSectionLocker<br/>Thread Synchronization"]
        GarbageSystem["Garbage Collection<br/>Resource Cleanup"]
        LZMADec["LZMA Decompression<br/>Data Handling"]
        HelperUtils["Helper Utilities<br/>Memory & String Ops"]
    end
    
    DebugLoop --> CriticalSectionLocker
    Breakpoints --> CriticalSectionLocker
    ProcessOps --> GarbageSystem
    PEAnalysis --> LZMADec
    ProcessOps --> HelperUtils
    PEAnalysis --> HelperUtils
```

Sources: [TitanEngine/Global.Engine.Threading.h:1-35](), [TitanEngine/Global.Garbage.cpp:1-26]()

## Threading and Synchronization Architecture

The threading system centers around the `CriticalSectionLocker` class, which provides RAII-style thread synchronization using Windows critical sections. This system protects critical resources from concurrent access during debugging operations.

### Critical Section Lock Types

```mermaid
graph LR
    subgraph "CriticalSectionLock Enum"
        LockBreakPointBuffer["LockBreakPointBuffer<br/>Protects breakpoint data"]
        LockMemoryProtection["LockMemoryProtection<br/>Guards memory operations"]
        LockLast["LockLast<br/>Enum boundary marker"]
    end
    
    subgraph "CriticalSectionLocker Class"
        Initialize["Initialize()<br/>Setup critical sections"]
        Deinitialize["Deinitialize()<br/>Cleanup on shutdown"]
        Constructor["Constructor<br/>Auto-lock on creation"]
        Destructor["Destructor<br/>Auto-unlock on destruction"]
        unlock["unlock()<br/>Manual unlock"]
        relock["relock()<br/>Manual relock"]
    end
    
    subgraph "Static Storage"
        locks["locks[LockLast]<br/>CRITICAL_SECTION array"]
        bInitDone["bInitDone<br/>Initialization flag"]
    end
    
    LockBreakPointBuffer --> locks
    LockMemoryProtection --> locks
    Initialize --> locks
    Constructor --> locks
```

| Lock Type | Purpose | Protected Resources |
|-----------|---------|-------------------|
| `LockBreakPointBuffer` | Breakpoint operations | Breakpoint buffer modifications |
| `LockMemoryProtection` | Memory operations | Memory read/write/protect calls |

Sources: [TitanEngine/Global.Engine.Threading.h:10-15](), [TitanEngine/Global.Engine.Threading.cpp:5-6]()

### RAII Lock Management

The `CriticalSectionLocker` implements automatic resource management through constructor/destructor pairs:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Locker as "CriticalSectionLocker" 
    participant WinAPI as "Windows CRITICAL_SECTION"
    
    Client->>Locker: "CriticalSectionLocker(lock_type)"
    Locker->>Locker: "Initialize() if needed"
    Locker->>WinAPI: "EnterCriticalSection(&locks[lock])"
    Note over Locker: "Locked = true"
    
    rect rgb(240, 240, 240)
        Note over Client: "Protected code section executes"
    end
    
    Client->>Locker: "~CriticalSectionLocker()"
    alt "if Locked == true"
        Locker->>WinAPI: "LeaveCriticalSection(&locks[lock])"
    end
```

The class also supports manual lock control through `unlock()` and `relock()` methods for scenarios requiring fine-grained control over synchronization timing.

Sources: [TitanEngine/Global.Engine.Threading.cpp:29-54]()

## Resource Management System

The garbage collection system provides centralized resource cleanup capabilities, though the current implementation contains placeholder functions that suggest future expansion for temporary file and resource management.

### Garbage Collection Interface

```mermaid
graph TB
    subgraph "Global.Garbage Functions"
        CreateGarbageItem["CreateGarbageItem()<br/>void* outGargabeItem<br/>int MaxGargabeStringSize<br/>Returns: bool"]
        RemoveGarbageItem["RemoveGarbageItem()<br/>wchar_t* szGarbageItem<br/>bool RemoveFolder<br/>Returns: bool"]
        FillGarbageItem["FillGarbageItem()<br/>wchar_t* szGarbageItem<br/>wchar_t* szFileName<br/>void* outGargabeItem<br/>int MaxGargabeStringSize<br/>Returns: bool"]
        EmptyGarbage["EmptyGarbage()<br/>void<br/>Cleanup all items"]
    end
    
    subgraph "Dependencies"
        GlobalHandle["Global.Handle"]
        GlobalEngine["Global.Engine"]
    end
    
    CreateGarbageItem --> GlobalHandle
    RemoveGarbageItem --> GlobalEngine
    FillGarbageItem --> GlobalHandle
    EmptyGarbage --> GlobalEngine
```

| Function | Purpose | Current State |
|----------|---------|---------------|
| `CreateGarbageItem` | Create temporary resource tracking | Placeholder implementation |
| `RemoveGarbageItem` | Remove tracked resources and folders | Placeholder implementation |
| `FillGarbageItem` | Populate garbage item with file data | Placeholder implementation |
| `EmptyGarbage` | Clean up all tracked resources | Placeholder implementation |

The system includes dependencies on `Global.Handle` and `Global.Engine`, indicating integration with the core engine's handle management and file operations.

Sources: [TitanEngine/Global.Garbage.cpp:7-25]()

## Integration with Core Systems

The utilities and support systems integrate deeply with TitanEngine's core functionality to provide safe, synchronized operations across all debugging and analysis activities.

### Thread Safety Integration Points

```mermaid
flowchart TB
    subgraph "Protected Operations"
        A["Breakpoint Buffer<br/>Modifications"]
        B["Memory Protection<br/>Changes"]
    end
    
    subgraph "Critical Section Usage"
        C["CriticalSectionLocker<br/>LockBreakPointBuffer"]
        D["CriticalSectionLocker<br/>LockMemoryProtection"]
    end
    
    subgraph "Core Systems"
        E["Breakpoint Management<br/>System"]
        F["Memory Operations<br/>System"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
    
    E --> G["Safe Breakpoint<br/>Installation/Removal"]
    F --> H["Safe Memory<br/>Read/Write/Protect"]
```

The x87 floating-point register manipulation macros defined in the threading header demonstrate the system's low-level CPU context management capabilities:

- `GetSTInTOPStackFromStatusWord`: Extract ST stack top from FPU status word
- `Getx87r0PositionInRegisterArea`: Calculate register position in memory layout
- `GetRegisterAreaOf87register`: Access specific x87 register data

These macros support precise floating-point state management during debugging operations where CPU context preservation is critical.

Sources: [TitanEngine/Global.Engine.Threading.h:4-8]()

The utilities and support systems provide the essential infrastructure that enables TitanEngine's advanced debugging capabilities while maintaining thread safety and proper resource management throughout complex debugging sessions.

---

# Page: Threading and Synchronization

# Threading and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Engine.Threading.cpp](TitanEngine/Global.Engine.Threading.cpp)
- [TitanEngine/Global.Engine.Threading.h](TitanEngine/Global.Engine.Threading.h)

</details>



## Purpose and Scope

This document covers TitanEngine's threading and synchronization infrastructure, which provides thread-safe access to critical shared resources during debugging operations. The system centers around the `CriticalSectionLocker` class that implements RAII-based critical section management for protecting breakpoint buffers and memory protection operations.

For information about thread management and process control, see [Thread Management and Disassembly](#3.5). For details about the broader debugging architecture, see [Debugging System](#3).

## Core Architecture

The threading system is built around a centralized critical section management approach using Windows `CRITICAL_SECTION` objects. The design follows the RAII (Resource Acquisition Is Initialization) pattern to ensure proper lock management even in the presence of exceptions.

### CriticalSectionLocker Class

The `CriticalSectionLocker` class serves as the primary synchronization mechanism, providing automatic lock acquisition and release through constructor/destructor pairs.

```mermaid
classDiagram
    class CriticalSectionLocker {
        -static CRITICAL_SECTION locks[LockLast]
        -static bool bInitDone
        -CriticalSectionLock gLock
        -bool Locked
        +CriticalSectionLocker(CriticalSectionLock lock)
        +~CriticalSectionLocker()
        +static Initialize()
        +static Deinitialize()
        +unlock()
        +relock()
    }
    
    class CriticalSectionLock {
        <<enumeration>>
        LockBreakPointBuffer
        LockMemoryProtection
        LockLast
    }
    
    CriticalSectionLocker --> CriticalSectionLock : uses
```

**CriticalSectionLocker Lifecycle**

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant CSL as "CriticalSectionLocker"
    participant WinAPI as "Windows API"
    
    Client->>CSL: Constructor(LockBreakPointBuffer)
    CSL->>CSL: Initialize() (if first time)
    CSL->>WinAPI: InitializeCriticalSection() (for all locks)
    CSL->>WinAPI: EnterCriticalSection(&locks[gLock])
    Note over CSL: Locked = true
    
    Client->>Client: Protected operations
    
    opt Manual unlock/relock
        Client->>CSL: unlock()
        CSL->>WinAPI: LeaveCriticalSection(&locks[gLock])
        Note over CSL: Locked = false
        Client->>CSL: relock()
        CSL->>WinAPI: EnterCriticalSection(&locks[gLock])
        Note over CSL: Locked = true
    end
    
    Client->>CSL: Destructor
    alt Locked == true
        CSL->>WinAPI: LeaveCriticalSection(&locks[gLock])
    end
```

**Sources:** [TitanEngine/Global.Engine.Threading.h:17-33](), [TitanEngine/Global.Engine.Threading.cpp:29-54]()

## Lock Types and Resource Protection

The system defines specific lock types through the `CriticalSectionLock` enumeration, each protecting different categories of shared resources:

| Lock Type | Purpose | Protected Resources |
|-----------|---------|-------------------|
| `LockBreakPointBuffer` | Protects breakpoint data structures | Breakpoint lists, BP state modifications |
| `LockMemoryProtection` | Protects memory operation state | Memory read/write operations, protection changes |

```mermaid
graph TB
    subgraph "Protected Resources"
        BP["Breakpoint Buffer<br/>Data Structures"]
        MEM["Memory Protection<br/>Operations"]
    end
    
    subgraph "Critical Section Array"
        CS0["locks[0]<br/>LockBreakPointBuffer"]
        CS1["locks[1]<br/>LockMemoryProtection"]
    end
    
    subgraph "Client Operations"
        BPOps["SetBPX()<br/>DeleteBPX()<br/>BP Management"]
        MemOps["MemoryReadSafe()<br/>MemoryWriteSafe()<br/>Memory Operations"]
    end
    
    CS0 --> BP
    CS1 --> MEM
    BPOps --> CS0
    MemOps --> CS1
```

**Sources:** [TitanEngine/Global.Engine.Threading.h:10-15]()

## Implementation Details

### Static Initialization Pattern

The critical sections use lazy initialization with a static boolean flag to ensure they are initialized exactly once:

```mermaid
flowchart TD
    Start["CriticalSectionLocker Constructor"] --> Check{"bInitDone?"}
    Check -->|false| Init["Initialize()"]
    Check -->|true| Skip["Skip initialization"]
    Init --> Loop["for(i=0; i<LockLast; i++)"]
    Loop --> InitCS["InitializeCriticalSection(&locks[i])"]
    InitCS --> SetFlag["bInitDone = true"]
    SetFlag --> Acquire["EnterCriticalSection(&locks[gLock])"]
    Skip --> Acquire
    Acquire --> SetLocked["Locked = true"]
    SetLocked --> End["Constructor Complete"]
```

**Sources:** [TitanEngine/Global.Engine.Threading.cpp:8-15](), [TitanEngine/Global.Engine.Threading.cpp:29-36]()

### Deinitialization and Cleanup

The cleanup process ensures proper resource deallocation by acquiring ownership of each critical section before deletion:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant CSL as "CriticalSectionLocker"
    participant WinAPI as "Windows API"
    
    Client->>CSL: Deinitialize()
    CSL->>CSL: Check bInitDone
    alt bInitDone == true
        loop for each lock
            CSL->>WinAPI: EnterCriticalSection(&locks[i])
            Note over CSL,WinAPI: Acquire ownership before deletion
            CSL->>WinAPI: DeleteCriticalSection(&locks[i])
        end
        CSL->>CSL: bInitDone = false
    end
```

**Sources:** [TitanEngine/Global.Engine.Threading.cpp:17-27]()

## Advanced Usage Patterns

### Manual Lock Control

The class provides `unlock()` and `relock()` methods for fine-grained control over critical section ownership:

| Method | Behavior | Use Case |
|--------|----------|----------|
| `unlock()` | Sets `Locked = false`, calls `LeaveCriticalSection()` | Temporarily release lock for long operations |
| `relock()` | Calls `EnterCriticalSection()`, sets `Locked = true` | Reacquire lock after temporary release |

### RAII Exception Safety

The destructor implementation ensures locks are properly released even during exception unwinding:

```mermaid
flowchart TD
    Destructor["~CriticalSectionLocker()"] --> CheckLocked{"Locked == true?"}
    CheckLocked -->|true| Release["LeaveCriticalSection(&locks[gLock])"]
    CheckLocked -->|false| End["Destructor Complete"]
    Release --> End
    
    Exception["Exception Thrown"] --> Destructor
    Normal["Normal Scope Exit"] --> Destructor
```

**Sources:** [TitanEngine/Global.Engine.Threading.cpp:38-42](), [TitanEngine/Global.Engine.Threading.cpp:44-54]()

## FPU Register Context Utilities

The threading header also includes specialized macros for x87 floating-point register manipulation, which are used during context switching and thread state management:

| Macro | Purpose |
|-------|---------|
| `GetSTInTOPStackFromStatusWord` | Extract ST(TOP) from FPU status word |
| `Getx87r0PositionInRegisterArea` | Calculate ST(0) position in register area |
| `Calculatex87registerPositionInRegisterArea` | Calculate register position for ST(n) |
| `GetRegisterAreaOf87register` | Get memory pointer to specific ST register |
| `GetSTValueFromIndex` | Convert index to ST register number |

**Sources:** [TitanEngine/Global.Engine.Threading.h:4-8]()

## Integration with Debugging System

The threading system integrates closely with TitanEngine's debugging capabilities, particularly:

- **Breakpoint Management**: `LockBreakPointBuffer` protects breakpoint data structures during concurrent access
- **Memory Operations**: `LockMemoryProtection` ensures thread-safe memory read/write operations during debugging
- **Context Management**: FPU register utilities support thread context switching operations

The system is designed to handle the multi-threaded nature of Windows debugging, where debug events, breakpoint management, and memory operations can occur concurrently across different threads.

**Sources:** [TitanEngine/Global.Engine.Threading.h:1-35](), [TitanEngine/Global.Engine.Threading.cpp:1-54]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Garbage.cpp](TitanEngine/Global.Garbage.cpp)

</details>



This document covers TitanEngine's resource management system, specifically the garbage collection mechanism designed to handle cleanup of temporary resources, files, and memory allocations created during debugging and analysis operations.

The resource management system provides a centralized approach to tracking and cleaning up temporary resources that are created during TitanEngine's various operations. For information about memory operations and process manipulation, see [Process Manipulation](#4). For threading synchronization mechanisms, see [Threading and Synchronization](#6.1).

## System Overview

TitanEngine's resource management is implemented through a garbage collection system that tracks temporary items created during debugging sessions. The system is designed to handle cleanup of various resource types including temporary files, memory allocations, and other transient objects that should be removed when debugging operations complete.

### Garbage Collection Architecture

The garbage collection system follows a simple create-track-cleanup pattern:

```mermaid
graph TB
    subgraph "Resource Creation"
        A[CreateGarbageItem] --> B["Track Resource"]
        C[FillGarbageItem] --> B
    end
    
    subgraph "Resource Management"
        B --> D["Garbage Collection List"]
        D --> E[RemoveGarbageItem]
        D --> F[EmptyGarbage]
    end
    
    subgraph "Cleanup Operations"
        E --> G["Remove Individual Item"]
        F --> H["Clean All Resources"]
        G --> I["File/Folder Removal"]
        H --> I
    end
```
**Garbage Collection Flow**

Sources: [TitanEngine/Global.Garbage.cpp:1-26]()

### Core Functions

The garbage collection system exposes four primary functions for resource management:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `CreateGarbageItem` | Initialize a new garbage item for tracking | `outGargabeItem`, `MaxGargabeStringSize` |
| `FillGarbageItem` | Populate garbage item with file information | `szGarbageItem`, `szFileName`, `outGargabeItem`, `MaxGargabeStringSize` |
| `RemoveGarbageItem` | Remove a specific tracked item | `szGarbageItem`, `RemoveFolder` |
| `EmptyGarbage` | Clean up all tracked resources | None |

### Function Interface Details

#### CreateGarbageItem
```cpp
bool CreateGarbageItem(void* outGargabeItem, int MaxGargabeStringSize)
```
Creates a new garbage collection item with the specified buffer size. The function is designed to initialize tracking for a resource that will need cleanup.

#### FillGarbageItem  
```cpp
bool FillGarbageItem(wchar_t* szGarbageItem, wchar_t* szFileName, 
                     void* outGargabeItem, int MaxGargabeStringSize)
```
Associates a filename with a garbage item, establishing the link between the tracked resource and its file system representation.

#### RemoveGarbageItem
```cpp
bool RemoveGarbageItem(wchar_t* szGarbageItem, bool RemoveFolder)
```
Removes a specific garbage item from tracking and optionally removes associated folders from the file system.

#### EmptyGarbage
```cpp
void EmptyGarbage()
```
Performs cleanup of all tracked garbage items, typically called during debugging session termination or system shutdown.

Sources: [TitanEngine/Global.Garbage.cpp:8-25]()

## Implementation Status

The current implementation of the garbage collection system contains only stub functions that return default values without performing actual cleanup operations:

```mermaid
graph LR
    subgraph "Current Implementation"
        A[CreateGarbageItem] --> B["return false"]
        C[FillGarbageItem] --> B
        D[RemoveGarbageItem] --> B
        E[EmptyGarbage] --> F["no operation"]
    end
    
    subgraph "Intended Implementation"
        G[CreateGarbageItem] --> H["Allocate tracking structure"]
        I[FillGarbageItem] --> J["Store file associations"]
        K[RemoveGarbageItem] --> L["Delete files/folders"]
        M[EmptyGarbage] --> N["Cleanup all tracked items"]
    end
```
**Implementation Status Comparison**

All functions in the current implementation either return `false` or perform no operations, indicating this system is either:
- A placeholder for future implementation
- A deprecated system that has been disabled
- A minimal stub used for compatibility

Sources: [TitanEngine/Global.Garbage.cpp:8-25]()

## Integration with Core Systems

The garbage collection system is designed to integrate with TitanEngine's core functionality through several dependency relationships:

```mermaid
graph TB
    subgraph "Core Dependencies"
        A[Global.Engine] --> B[Global.Garbage]
        C[Global.Handle] --> B
        D[stdafx.h] --> B
        E[definitions.h] --> B
    end
    
    subgraph "Potential Integration Points"
        F["Process Dumping"] --> B
        G["Temporary File Creation"] --> B
        H["Memory Allocation"] --> B
        I["Debug Session Cleanup"] --> B
    end
    
    subgraph "Cleanup Triggers"
        J["Session End"] --> K[EmptyGarbage]
        L["Error Conditions"] --> K
        M["Manual Cleanup"] --> N[RemoveGarbageItem]
    end
```
**System Integration Architecture**

The garbage collection system includes headers from:
- `Global.Engine.h` - Core engine functionality
- `Global.Handle.h` - Handle management system  
- `definitions.h` - System-wide definitions
- `stdafx.h` - Precompiled headers and common includes

This integration suggests the system was intended to work closely with core engine operations and handle management for comprehensive resource cleanup.

Sources: [TitanEngine/Global.Garbage.cpp:1-5]()

## Resource Lifecycle Management

The intended resource lifecycle follows a pattern where resources are created, tracked, and cleaned up systematically:

```mermaid
sequenceDiagram
    participant Engine as "TitanEngine Core"
    participant Garbage as "Garbage Collector"
    participant FileSystem as "File System"
    
    Engine->>Garbage: CreateGarbageItem()
    Garbage->>Garbage: Initialize tracking
    
    Engine->>Garbage: FillGarbageItem(filename)
    Garbage->>Garbage: Associate file with item
    
    Note over Engine,FileSystem: Resource usage during debugging
    
    Engine->>Garbage: RemoveGarbageItem() OR EmptyGarbage()
    Garbage->>FileSystem: Delete tracked files/folders
    Garbage->>Garbage: Remove from tracking list
```
**Resource Lifecycle Sequence**

This lifecycle ensures that temporary resources created during debugging operations are properly tracked and cleaned up, preventing resource leaks and maintaining system cleanliness.

Sources: [TitanEngine/Global.Garbage.cpp:8-25]()

---

# Page: LZMA Decompression

# LZMA Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/LzmaDec.cpp](TitanEngine/LzmaDec.cpp)
- [TitanEngine/stdafx.cpp](TitanEngine/stdafx.cpp)

</details>



This document covers TitanEngine's integrated LZMA (Lempel-Ziv-Markov chain Algorithm) decompression capabilities, which provide support for handling compressed data streams and files. The LZMA decoder is primarily used by the static file analysis system for processing compressed executables and data.

For information about other decompression or decryption capabilities in static file operations, see [Static File Operations](#5.4).

## Overview

TitanEngine includes a complete LZMA decoder implementation based on Igor Pavlov's reference implementation. This decoder supports streaming decompression with configurable dictionary sizes and compression parameters, making it suitable for processing packed executables and compressed data streams encountered during reverse engineering tasks.

The LZMA system operates independently of the main debugging engine and provides both high-level convenience functions and low-level streaming interfaces for different use cases.

```mermaid
graph TB
    subgraph "LZMA Decompression System"
        A[LzmaDecode] --> B[LzmaDec_DecodeToBuf]
        A --> C[LzmaDec_DecodeToDic]
        B --> D[LzmaDec_DecodeReal2]
        C --> D
        D --> E[LzmaDec_DecodeReal]
        E --> F["Range Decoder<br/>Probability Models"]
        
        G[LzmaProps_Decode] --> H[CLzmaProps]
        H --> I[LzmaDec_Allocate]
        I --> J[Dictionary Buffer]
        I --> K[Probability Arrays]
        
        L[LzmaAllocMem] --> M["VirtualAlloc<br/>PAGE_READWRITE"]
        N[LzmaFreeMem] --> O["VirtualFree<br/>MEM_RELEASE"]
    end
```

Sources: [TitanEngine/LzmaDec.cpp:986-1016](), [TitanEngine/LzmaDec.cpp:1018-1026]()

## Core Data Structures

The LZMA decoder centers around several key structures that maintain decompression state and configuration parameters.

### CLzmaDec Structure

The main decoder context contains all state needed for streaming decompression:

| Field Category | Purpose |
|---|---|
| Range Decoder State | `code`, `range`, `buf` for arithmetic decoding |
| Dictionary | `dic`, `dicPos`, `dicBufSize` for LZ77 sliding window |
| Probability Models | `probs`, `numProbs` for context modeling |
| Repeat Distances | `reps[4]` for LZ77 match references |
| Processing State | `state`, `remainLen`, `processedPos` |

### CLzmaProps Structure

Configuration parameters extracted from the LZMA header:

```mermaid
classDiagram
    class CLzmaProps {
        +dicSize: UInt32
        +lc: unsigned
        +lp: unsigned  
        +pb: unsigned
    }
    
    class CLzmaDec {
        +prop: CLzmaProps
        +probs: CLzmaProb*
        +dic: Byte*
        +code: UInt32
        +range: UInt32
        +state: unsigned
        +reps[4]: UInt32
    }
    
    class ELzmaStatus {
        <<enumeration>>
        LZMA_STATUS_NOT_SPECIFIED
        LZMA_STATUS_FINISHED_WITH_MARK
        LZMA_STATUS_NOT_FINISHED
        LZMA_STATUS_NEEDS_MORE_INPUT
        LZMA_STATUS_MAYBE_FINISHED_WITHOUT_MARK
    }
    
    CLzmaDec --> CLzmaProps
    CLzmaDec --> ELzmaStatus
```

Sources: [TitanEngine/LzmaDec.cpp:915-939](), [TitanEngine/LzmaDec.cpp:736-737]()

## Decompression Pipeline

The LZMA decoder implements a multi-stage pipeline that handles arithmetic decoding, context modeling, and LZ77 dictionary management.

### High-Level Interface

The primary entry point `LzmaDecode` provides a simplified interface for complete decompression operations:

```mermaid
sequenceDiagram
    participant Client as "Caller"
    participant API as "LzmaDecode"
    participant Decoder as "CLzmaDec"
    participant Memory as "Memory System"
    
    Client->>API: "LzmaDecode(dest, src, props)"
    API->>Decoder: "LzmaDec_Construct()"
    API->>Memory: "LzmaDec_AllocateProbs()"
    Memory-->>API: "Probability arrays allocated"
    API->>Decoder: "LzmaDec_Init()"
    API->>Decoder: "LzmaDec_DecodeToDic()"
    
    loop "While data available"
        Decoder->>Decoder: "LzmaDec_DecodeReal2()"
        Decoder->>Decoder: "Range decode symbols"
        Decoder->>Decoder: "Update probabilities"
        Decoder->>Decoder: "Write to dictionary"
    end
    
    Decoder-->>API: "Decompression status"
    API->>Memory: "LzmaDec_FreeProbs()"
    API-->>Client: "Result + output length"
```

Sources: [TitanEngine/LzmaDec.cpp:986-1016](), [TitanEngine/LzmaDec.cpp:857-895]()

### Streaming Decompression

For large data streams, the decoder supports incremental processing through `LzmaDec_DecodeToDic` and `LzmaDec_DecodeToBuf`:

| Function | Input | Output | Use Case |
|---|---|---|---|
| `LzmaDec_DecodeToDic` | Source bytes | Internal dictionary | Streaming to internal buffer |
| `LzmaDec_DecodeToBuf` | Source bytes | Destination buffer | Direct output streaming |
| `LzmaDec_DecodeReal` | Buffered input | Dictionary updates | Core decoding loop |

Sources: [TitanEngine/LzmaDec.cpp:736-855](), [TitanEngine/LzmaDec.cpp:857-895]()

## Range Decoder Implementation

The LZMA algorithm uses arithmetic coding with a range decoder for entropy coding. The implementation uses several key macros for bit decoding operations.

### Probability Model Management

The decoder maintains context-dependent probability models for different symbol types:

```mermaid
graph TB
    subgraph "Symbol Classification"
        A["IsMatch<br/>Literal vs Match"] --> B["Literal Symbols"]
        A --> C["Match Symbols"]
        
        C --> D["IsRep<br/>New vs Repeat"]
        D --> E["Distance Coding"]
        D --> F["Repeat Distance Selection"]
        
        B --> G["Context-dependent<br/>Probability Arrays"]
        E --> G
        F --> G
    end
    
    subgraph "Probability Updates"
        G --> H["Range Decoder"]
        H --> I["GET_BIT macros"]
        I --> J["UPDATE_0/UPDATE_1"]
        J --> K["Adaptive Model"]
    end
```

Sources: [TitanEngine/LzmaDec.cpp:95-106](), [TitanEngine/LzmaDec.cpp:18-26]()

### Bit Decoding Macros

The core range decoding operations are implemented through preprocessor macros:

| Macro | Purpose |
|---|---|
| `NORMALIZE` | Ensure range stays above threshold |
| `IF_BIT_0(p)` | Test probability bit and branch |
| `UPDATE_0(p)` | Update probability for 0 bit |
| `UPDATE_1(p)` | Update probability for 1 bit |
| `GET_BIT(p, i)` | Decode single bit with probability |
| `TREE_DECODE` | Decode tree-structured symbols |

Sources: [TitanEngine/LzmaDec.cpp:18-30](), [TitanEngine/LzmaDec.cpp:48-58]()

## Memory Management

The LZMA decoder uses custom memory allocation functions that interface directly with Windows virtual memory APIs, providing better control over large dictionary allocations.

### Custom Allocators

```mermaid
graph LR
    subgraph "LZMA Memory Interface"
        A[ISzAlloc] --> B[LzmaAllocMem]
        A --> C[LzmaFreeMem]
    end
    
    subgraph "Windows Memory APIs"
        B --> D["VirtualAlloc<br/>MEM_COMMIT<br/>PAGE_READWRITE"]
        C --> E["VirtualFree<br/>MEM_RELEASE"]
    end
    
    subgraph "Allocated Resources"
        F[Dictionary Buffer] --> G[dicBufSize bytes]
        H[Probability Arrays] --> I[numProbs * sizeof(CLzmaProb)]
    end
    
    D --> F
    D --> H
    E --> F
    E --> H
```

Sources: [TitanEngine/LzmaDec.cpp:1018-1026](), [TitanEngine/LzmaDec.cpp:964-984]()

### Resource Lifecycle

The decoder manages two primary memory allocations:

| Resource | Allocation Function | Size Calculation | Purpose |
|---|---|---|---|
| Dictionary | `LzmaDec_Allocate` | `propNew.dicSize` | LZ77 sliding window |
| Probabilities | `LzmaDec_AllocateProbs` | `LzmaProps_GetNumProbs()` | Context models |

Sources: [TitanEngine/LzmaDec.cpp:941-962](), [TitanEngine/LzmaDec.cpp:111]()

## Error Handling and Status Reporting

The decoder provides comprehensive error reporting and status information for different decompression scenarios.

### Status Enumeration

The `ELzmaStatus` enumeration covers all possible decoder states:

| Status | Meaning | Next Action |
|---|---|---|
| `LZMA_STATUS_FINISHED_WITH_MARK` | Complete with end marker | Success |
| `LZMA_STATUS_NOT_FINISHED` | More data needed | Continue |
| `LZMA_STATUS_NEEDS_MORE_INPUT` | Input buffer exhausted | Provide more input |
| `LZMA_STATUS_MAYBE_FINISHED_WITHOUT_MARK` | Possibly complete | Check application logic |

### Error Conditions

Common error scenarios handled by the decoder:

```mermaid
flowchart TD
    A["Input Validation"] --> B{"Properties Valid?"}
    B -->|No| C["SZ_ERROR_UNSUPPORTED"]
    B -->|Yes| D["Memory Allocation"]
    
    D --> E{"Allocation Success?"}
    E -->|No| F["SZ_ERROR_MEM"]
    E -->|Yes| G["Decompression Loop"]
    
    G --> H{"Data Corrupt?"}
    H -->|Yes| I["SZ_ERROR_DATA"]
    H -->|No| J{"Input Exhausted?"}
    
    J -->|Yes| K["SZ_ERROR_INPUT_EOF"]
    J -->|No| L["SZ_OK"]
```

Sources: [TitanEngine/LzmaDec.cpp:920-921](), [TitanEngine/LzmaDec.cpp:995-996](), [TitanEngine/LzmaDec.cpp:781]()

## Integration with TitanEngine

The LZMA decoder operates as a utility component within TitanEngine's broader file analysis capabilities, particularly supporting the static analysis of compressed executables and data.

### Usage Context

While the LZMA decoder is a standalone component, it integrates with TitanEngine's file processing pipeline through the static file operations system, enabling analysis of packed binaries that use LZMA compression.

Sources: [TitanEngine/LzmaDec.cpp:1-1027]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TitanEngine/LzmaDec.h](TitanEngine/LzmaDec.h)
- [TitanEngine/LzmaTypes.h](TitanEngine/LzmaTypes.h)
- [TitanEngine/TitanEngine.cbp](TitanEngine/TitanEngine.cbp)
- [TitanEngine/distorm.h](TitanEngine/distorm.h)
- [TitanEngine/distorm_x86.lib](TitanEngine/distorm_x86.lib)

</details>



This document covers the build system configuration, dependencies, and development environment setup for TitanEngine. It focuses on the Code::Blocks project configuration, external library integration, and compilation settings required to build the TitanEngine DLL.

For information about the core DLL initialization and architecture, see [DLL Structure and Initialization](#2.1). For details about external library integration and usage, see [Dependencies and External Libraries](#7.2).

## Build System Overview

TitanEngine uses Code::Blocks as its primary build system, configured through the `TitanEngine.cbp` project file. The build system supports dual-architecture compilation targeting both x32 and x64 platforms using Microsoft Visual C++ compilers.

### Code::Blocks Project Configuration

The main project file defines two build targets with architecture-specific settings:

```mermaid
graph TB
    subgraph "TitanEngine.cbp"
        ProjectFile["TitanEngine Project File"]
        
        subgraph "Build Targets"
            X32["x32 Target<br/>Output: ../Release/x32/TitanEngine.dll"]
            X64["x64 Target<br/>Output: ../Release/x64/TitanEngine.dll"]
        end
        
        subgraph "Compiler Settings"
            MSVC10["msvc10<br/>(x32 builds)"]
            MSVC2010X64["microsoft_visual_c_2010_x64<br/>(x64 builds)"]
        end
        
        subgraph "Preprocessor Definitions"
            WIN32["/DWIN32"]
            NDEBUG["/DNDEBUG"] 
            WINDOWS["/D_WINDOWS"]
            USRDLL["/D_USRDLL"]
            EXPORTS["/DUNPACKERENGINE_EXPORTS"]
        end
    end
    
    ProjectFile --> X32
    ProjectFile --> X64
    X32 --> MSVC10
    X64 --> MSVC2010X64
    X32 --> WIN32
    X32 --> NDEBUG
    X32 --> WINDOWS
    X32 --> USRDLL
    X32 --> EXPORTS
    X64 --> WIN32
    X64 --> NDEBUG
    X64 --> WINDOWS
    X64 --> USRDLL
    X64 --> EXPORTS
```

**Sources:** [TitanEngine/TitanEngine.cbp:1-158]()

### Build Target Configuration

Each build target generates a DLL with import library and definition file:

| Target | Output Path | Object Directory | Compiler | Type |
|--------|-------------|------------------|----------|------|
| x32 | `../Release/x32/TitanEngine.dll` | `obj/x32` | `msvc10` | DLL (type 3) |
| x64 | `../Release/x64/TitanEngine.dll` | `obj/x64` | `microsoft_visual_c_2010_x64` | DLL (type 3) |

Both targets automatically generate:
- Import library (`.a` file)
- Definition file (`.def` file) 
- Static library (enabled via `createStaticLib="1"`)

**Sources:** [TitanEngine/TitanEngine.cbp:9-51]()

## External Dependencies and Linking

TitanEngine integrates several external libraries through static linking during compilation:

```mermaid
graph LR
    subgraph "TitanEngine Build"
        TitanEngineDLL["TitanEngine.dll"]
    end
    
    subgraph "External Libraries"
        ScyllaX86["scylla_wrapper_x86.lib"]
        ScyllaX64["scylla_wrapper_x64.lib"]
        DistormX86["distorm_x86.lib"]
        DistormX64["distorm_x64.lib"]
        Imagehlp["Imagehlp.lib"]
        Psapi["psapi.lib"]
    end
    
    subgraph "System Libraries"
        User32["user32"]
        Advapi32["advapi32"]
        Comdlg32["comdlg32"]
        Shell32["shell32"]
    end
    
    subgraph "Architecture-Specific Linking"
        X32Build["x32 Target"]
        X64Build["x64 Target"]
    end
    
    X32Build --> ScyllaX86
    X32Build --> DistormX86
    X64Build --> ScyllaX64
    X64Build --> DistormX64
    
    TitanEngineDLL --> Imagehlp
    TitanEngineDLL --> Psapi
    TitanEngineDLL --> User32
    TitanEngineDLL --> Advapi32
    TitanEngineDLL --> Comdlg32
    TitanEngineDLL --> Shell32
```

### Architecture-Specific Dependencies

The x32 target links against:
- `scylla_wrapper_x86.lib` - Import reconstruction functionality
- `distorm_x86.lib` - x86 disassembly engine

The x64 target links against:
- `scylla_wrapper_x64.lib` - Import reconstruction functionality  
- `distorm_x64.lib` - x64 disassembly engine

**Sources:** [TitanEngine/TitanEngine.cbp:25-49]()

### System Library Dependencies

Both targets link against standard Windows system libraries:
- `Imagehlp.lib` - PE file manipulation
- `psapi.lib` - Process status API
- `user32` - Windows user interface
- `advapi32` - Advanced Windows API
- `comdlg32` - Common dialogs
- `shell32` - Shell functionality

**Sources:** [TitanEngine/TitanEngine.cbp:53-58]()

## Source File Organization

The project includes extensive source file organization across multiple functional modules:

```mermaid
graph TB
    subgraph "Core Files"
        TitanEngineMain["TitanEngine.cpp"]
        StdAfx["stdafx.cpp"]
        ResourceFile["TitanEngine.rc"]
    end
    
    subgraph "Global Modules"
        GlobalEngine["Global.Engine.cpp"]
        GlobalBreakpoints["Global.Breakpoints.cpp"]
        GlobalDebugger["Global.Debugger.cpp"]
        GlobalGarbage["Global.Garbage.cpp"]
        GlobalHelper["Global.Helper.cpp"]
        GlobalInjector["Global.Injector.cpp"]
        GlobalLibrarian["Global.Librarian.cpp"]
        GlobalMapping["Global.Mapping.cpp"]
        GlobalRealigner["Global.Realigner.cpp"]
        GlobalThreader["Global.Threader.cpp"]
    end
    
    subgraph "TitanEngine Modules"
        EngineBreakpoints["TitanEngine.Breakpoints.cpp"]
        EngineDebugger["TitanEngine.Debugger.cpp"]
        EngineDisassembler["TitanEngine.Disassembler.cpp"]
        EngineDumper["TitanEngine.Dumper.cpp"]
        EngineImporter["TitanEngine.Importer.cpp"]
        EngineStatic["TitanEngine.Static.cpp"]
    end
    
    subgraph "External Libraries"
        LzmaDec["LzmaDec.cpp"]
        LzmaTypes["LzmaTypes.h"]
        Distorm["distorm.h"]
        ScyllaWrapper["scylla_wrapper.h"]
    end
```

**Sources:** [TitanEngine/TitanEngine.cbp:59-151]()

## Integrated Libraries

### diStorm3 Disassembly Engine

TitanEngine integrates diStorm3 for instruction disassembly with 64-bit offset support:

```cpp
// From distorm.h
#define SUPPORT_64BIT_OFFSET
typedef unsigned __int64 OFFSET_INTEGER;

// Decode modes supported
typedef enum {
    Decode16Bits = 0, 
    Decode32Bits = 1, 
    Decode64Bits = 2
} _DecodeType;
```

The library provides both text formatting and raw instruction decomposition through functions like `distorm_decode64` and `distorm_decompose64`.

**Sources:** [TitanEngine/distorm.h:38-41](), [TitanEngine/distorm.h:442-453]()

### LZMA Decompression Support

TitanEngine includes LZMA decompression capabilities through integrated headers:

```cpp
// Core LZMA decoder structure
typedef struct {
    CLzmaProps prop;
    CLzmaProb* probs;
    Byte* dic;
    const Byte* buf;
    UInt32 range, code;
    SizeT dicPos;
    SizeT dicBufSize;
    // ... additional fields
} CLzmaDec;
```

The LZMA integration supports multiple decompression interfaces including dictionary, buffer, and one-call modes.

**Sources:** [TitanEngine/LzmaDec.h:46-65](), [TitanEngine/LzmaTypes.h:109-153]()

## Development Environment Requirements

### Compiler Configuration

The build system requires Microsoft Visual Studio 2010 compilers:
- `msvc10` for x32 builds
- `microsoft_visual_c_2010_x64` for x64 builds

### Preprocessor Definitions

All builds use consistent preprocessor definitions:
- `WIN32` - Windows platform targeting
- `NDEBUG` - Release configuration 
- `_WINDOWS` - Windows subsystem
- `_USRDLL` - User DLL export specification
- `DUNPACKERENGINE_EXPORTS` - Engine export definitions

**Sources:** [TitanEngine/TitanEngine.cbp:17-22](), [TitanEngine/TitanEngine.cbp:38-44]()

### Build Output Structure

The build system organizes outputs into architecture-specific directories:

```
Release/
├── x32/
│   ├── TitanEngine.dll
│   ├── TitanEngine.a      (import library)
│   └── TitanEngine.def    (definition file)
└── x64/
    ├── TitanEngine.dll
    ├── TitanEngine.a      (import library)
    └── TitanEngine.def    (definition file)
```

Object files are separated into `obj/x32` and `obj/x64` directories to prevent build conflicts between architectures.

**Sources:** [TitanEngine/TitanEngine.cbp:10-11](), [TitanEngine/TitanEngine.cbp:32-33]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/LzmaDec.h](TitanEngine/LzmaDec.h)
- [TitanEngine/LzmaTypes.h](TitanEngine/LzmaTypes.h)
- [TitanEngine/TitanEngine.cbp](TitanEngine/TitanEngine.cbp)
- [TitanEngine/distorm.h](TitanEngine/distorm.h)
- [TitanEngine/distorm_x86.lib](TitanEngine/distorm_x86.lib)

</details>



This document covers the build system configuration for TitanEngine, including the CodeBlocks project structure, compiler settings, external library dependencies, and integration with the diStorm3 disassembler. For information about external library management and development environment setup, see [Dependencies and External Libraries](#7.2).

## Project Structure and Build System

TitanEngine uses CodeBlocks as its primary build system with Microsoft Visual C++ 2010 as the compiler. The build configuration supports both 32-bit and 64-bit target architectures through separate build targets.

### Build System Architecture

```mermaid
graph TB
    subgraph "CodeBlocks Project"
        CBP["TitanEngine.cbp<br/>Project Configuration"]
    end
    
    subgraph "Build Targets"
        X32["x32 Target<br/>MSVC10 Compiler"]
        X64["x64 Target<br/>MSVC10 x64 Compiler"]
    end
    
    subgraph "Output"
        DLL32["../Release/x32/TitanEngine.dll"]
        DLL64["../Release/x64/TitanEngine.dll"]
        DEF32["TitanEngine.def"]
        DEF64["TitanEngine.def"]
        LIB32["Static Library (.a)"]
        LIB64["Static Library (.a)"]
    end
    
    subgraph "External Dependencies"
        SCYLLA32["scylla_wrapper_x86.lib"]
        SCYLLA64["scylla_wrapper_x64.lib"]
        DISTORM32["distorm_x86.lib"]
        DISTORM64["distorm_x64.lib"]
        WINLIBS["Windows System Libraries<br/>Imagehlp.lib, psapi.lib"]
    end
    
    CBP --> X32
    CBP --> X64
    X32 --> DLL32
    X32 --> DEF32
    X32 --> LIB32
    X64 --> DLL64
    X64 --> DEF64
    X64 --> LIB64
    
    X32 --> SCYLLA32
    X32 --> DISTORM32
    X32 --> WINLIBS
    X64 --> SCYLLA64
    X64 --> DISTORM64
    X64 --> WINLIBS
```

Sources: [TitanEngine/TitanEngine.cbp:1-158]()

## Build Targets Configuration

The project defines two primary build targets with distinct compiler and linker configurations for different architectures.

### Target Specifications

| Target | Compiler | Output Directory | Object Directory | Library Suffix |
|--------|----------|-----------------|------------------|----------------|
| x32 | `msvc10` | `../Release/x32/` | `obj/x32` | `_x86` |
| x64 | `microsoft_visual_c_2010_x64` | `../Release/x64/` | `obj/x64` | `_x64` |

### Compiler Preprocessor Definitions

```mermaid
graph LR
    subgraph "Common Definitions"
        WIN32["WIN32"]
        NDEBUG["NDEBUG"]
        WINDOWS["_WINDOWS"]
        USRDLL["_USRDLL"]
        EXPORTS["UNPACKERENGINE_EXPORTS"]
    end
    
    subgraph "Build Targets"
        X32_TARGET["x32 Target"]
        X64_TARGET["x64 Target"]
    end
    
    WIN32 --> X32_TARGET
    WIN32 --> X64_TARGET
    NDEBUG --> X32_TARGET
    NDEBUG --> X64_TARGET
    WINDOWS --> X32_TARGET
    WINDOWS --> X64_TARGET
    USRDLL --> X32_TARGET
    USRDLL --> X64_TARGET
    EXPORTS --> X32_TARGET
    EXPORTS --> X64_TARGET
```

Sources: [TitanEngine/TitanEngine.cbp:16-22](), [TitanEngine/TitanEngine.cbp:38-44]()

## External Library Dependencies

TitanEngine integrates with several external libraries for disassembly, import reconstruction, and Windows system functionality.

### Library Integration Architecture

```mermaid
graph TB
    subgraph "TitanEngine Core"
        CORE["TitanEngine.dll"]
    end
    
    subgraph "Disassembly Layer"
        DISTORM_H["distorm.h<br/>Header Interface"]
        DISTORM_LIB["distorm_x86.lib / distorm_x64.lib<br/>Binary Library"]
        DISTORM_TYPES["_DInst, _CodeInfo<br/>Core Types"]
    end
    
    subgraph "Import Reconstruction"
        SCYLLA_LIB["scylla_wrapper_x86.lib<br/>scylla_wrapper_x64.lib"]
        SCYLLA_H["scylla_wrapper.h"]
    end
    
    subgraph "Compression Support"
        LZMA_DEC["LzmaDec.h<br/>LZMA Decoder"]
        LZMA_TYPES["LzmaTypes.h<br/>Type Definitions"]
        LZMA_IMPL["LzmaDec.cpp<br/>Implementation"]
    end
    
    subgraph "Windows APIs"
        IMAGEHLP["Imagehlp.lib<br/>PE File Operations"]
        PSAPI["psapi.lib<br/>Process Status"]
        USER32["user32.lib"]
        ADVAPI32["advapi32.lib"]
    end
    
    CORE --> DISTORM_H
    CORE --> DISTORM_LIB
    CORE --> SCYLLA_LIB
    CORE --> LZMA_DEC
    CORE --> IMAGEHLP
    CORE --> PSAPI
    CORE --> USER32
    CORE --> ADVAPI32
    
    DISTORM_H --> DISTORM_TYPES
    LZMA_DEC --> LZMA_TYPES
    LZMA_DEC --> LZMA_IMPL
```

Sources: [TitanEngine/TitanEngine.cbp:25-29](), [TitanEngine/TitanEngine.cbp:46-50](), [TitanEngine/TitanEngine.cbp:53-58]()

### diStorm3 Integration

The build system integrates diStorm3 version 3.3 for x86/AMD64 disassembly capabilities with 64-bit offset support.

```mermaid
graph LR
    subgraph "diStorm3 Configuration"
        SUPPORT_64["SUPPORT_64BIT_OFFSET<br/>Enabled by Default"]
        OFFSET_TYPE["OFFSET_INTEGER<br/>uint64_t / unsigned long"]
        DECODE_TYPES["Decode16Bits<br/>Decode32Bits<br/>Decode64Bits"]
    end
    
    subgraph "Core Structures"
        DINST["_DInst<br/>Decoded Instruction"]
        CODEINFO["_CodeInfo<br/>Code Context"]
        OPERAND["_Operand<br/>Instruction Operands"]
    end
    
    subgraph "API Functions"
        DECOMPOSE["distorm_decompose64<br/>distorm_decompose32"]
        DECODE["distorm_decode64<br/>distorm_decode32"]
        FORMAT["distorm_format64<br/>distorm_format32"]
    end
    
    SUPPORT_64 --> OFFSET_TYPE
    OFFSET_TYPE --> CODEINFO
    DECODE_TYPES --> DINST
    DINST --> OPERAND
    CODEINFO --> DECOMPOSE
    DECOMPOSE --> DECODE
    DECODE --> FORMAT
```

Sources: [TitanEngine/distorm.h:38-41](), [TitanEngine/distorm.h:442-468]()

## Source File Organization

The build configuration includes comprehensive source file organization across multiple functional modules.

### Module Structure

| Module Category | File Pattern | Purpose |
|----------------|--------------|---------|
| Core Engine | `Global.Engine.*` | Core functionality and file operations |
| Debugging | `TitanEngine.Debugger.*` | Debug event handling and control |
| Breakpoints | `Global.Breakpoints.*` | Breakpoint management system |
| Process Manipulation | `Global.Injector.*`, `Global.Hider.*` | DLL injection and anti-detection |
| PE Analysis | `TitanEngine.PE.*` | PE file parsing and manipulation |
| Memory Operations | `TitanEngine.Dumper.*` | Process and memory dumping |
| Disassembly | `TitanEngine.Disassembler.*` | Integration with diStorm3 |
| LZMA Support | `LzmaDec.*`, `LzmaTypes.h` | Compression/decompression |

### Compiler and Linker Flow

```mermaid
graph TB
    subgraph "Source Files"
        GLOBAL_SRC["Global.*.cpp<br/>Core Modules"]
        TITANENGINE_SRC["TitanEngine.*.cpp<br/>API Implementation"]
        LZMA_SRC["LzmaDec.cpp<br/>Compression Support"]
        STDAFX["stdafx.cpp<br/>Precompiled Headers"]
        RC["TitanEngine.rc<br/>Resources"]
    end
    
    subgraph "Headers"
        GLOBAL_H["Global.*.h"]
        TITANENGINE_H["TitanEngine Headers"]
        DISTORM_H["distorm.h"]
        LZMA_H["LzmaDec.h, LzmaTypes.h"]
        STDAFX_H["stdafx.h, definitions.h"]
    end
    
    subgraph "Compilation"
        OBJ_X32["obj/x32/*.obj"]
        OBJ_X64["obj/x64/*.obj"]
    end
    
    subgraph "Linking"
        LINK_X32["x32 Linker<br/>+ External Libraries"]
        LINK_X64["x64 Linker<br/>+ External Libraries"]
    end
    
    subgraph "Output"
        DLL_X32["TitanEngine.dll (x32)"]
        DLL_X64["TitanEngine.dll (x64)"]
        DEF_FILE["TitanEngine.def<br/>Export Definitions"]
    end
    
    GLOBAL_SRC --> OBJ_X32
    GLOBAL_SRC --> OBJ_X64
    TITANENGINE_SRC --> OBJ_X32
    TITANENGINE_SRC --> OBJ_X64
    LZMA_SRC --> OBJ_X32
    LZMA_SRC --> OBJ_X64
    
    GLOBAL_H --> OBJ_X32
    GLOBAL_H --> OBJ_X64
    DISTORM_H --> OBJ_X32
    DISTORM_H --> OBJ_X64
    LZMA_H --> OBJ_X32
    LZMA_H --> OBJ_X64
    
    OBJ_X32 --> LINK_X32
    OBJ_X64 --> LINK_X64
    
    LINK_X32 --> DLL_X32
    LINK_X64 --> DLL_X64
    LINK_X32 --> DEF_FILE
    LINK_X64 --> DEF_FILE
```

Sources: [TitanEngine/TitanEngine.cbp:59-151]()

## LZMA Compression Integration

The build system includes integrated LZMA decompression capabilities for handling compressed data within malware analysis scenarios.

### LZMA Component Structure

```mermaid
graph LR
    subgraph "LZMA Types"
        SZALLOC["ISzAlloc<br/>Memory Allocator"]
        CLZMAPROPS["CLzmaProps<br/>Decoder Properties"]
        CLZMADEC["CLzmaDec<br/>Decoder State"]
    end
    
    subgraph "LZMA Interfaces"
        SEQIN["ISeqInStream<br/>Sequential Input"]
        SEQOUT["ISeqOutStream<br/>Sequential Output"]
        LOOKIN["ILookInStream<br/>Lookahead Input"]
    end
    
    subgraph "LZMA Operations"
        DECODE_PROPS["LzmaProps_Decode"]
        DECODE_BUF["LzmaDec_DecodeToBuf"]
        DECODE_DIC["LzmaDec_DecodeToDic"]
        ONECALL["LzmaDecode<br/>One Call Interface"]
    end
    
    CLZMAPROPS --> CLZMADEC
    SZALLOC --> CLZMADEC
    SEQIN --> DECODE_BUF
    SEQOUT --> DECODE_BUF
    LOOKIN --> DECODE_DIC
    DECODE_PROPS --> CLZMADEC
    CLZMADEC --> DECODE_BUF
    CLZMADEC --> DECODE_DIC
    CLZMADEC --> ONECALL
```

Sources: [TitanEngine/LzmaTypes.h:1-211](), [TitanEngine/LzmaDec.h:1-223]()

## Build Configuration Summary

The TitanEngine build system provides a comprehensive framework supporting:

- **Dual Architecture Support**: Separate x32 and x64 build targets with appropriate compiler toolchains
- **External Library Integration**: Seamless integration with diStorm3 disassembler, Scylla import reconstructor, and LZMA compression
- **Modular Source Organization**: Clear separation of functionality across Global.* and TitanEngine.* modules
- **Windows PE Target**: Optimized for Windows DLL generation with proper export definitions and static library creation
- **Development Flexibility**: CodeBlocks project structure with extensions for code completion, environment variables, and debugging support

Sources: [TitanEngine/TitanEngine.cbp:1-158](), [TitanEngine/distorm.h:1-485](), [TitanEngine/LzmaTypes.h:1-211](), [TitanEngine/LzmaDec.h:1-223]()

---

# Page: Dependencies and External Libraries

# Dependencies and External Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document covers the external dependencies and third-party libraries integrated into TitanEngine. It details the specific libraries used for disassembly, import reconstruction, compression, and Windows system integration, as well as the build environment requirements.

For information about the build configuration and compiler setup, see [Build Configuration](#7.1). For details on the core engine architecture that utilizes these dependencies, see [Core Architecture](#2).

## Core Third-Party Libraries

TitanEngine integrates several specialized libraries to provide its comprehensive reverse engineering capabilities.

### diStorm3 Disassembler

The primary disassembly engine used throughout TitanEngine for x86 and x64 instruction analysis.

| Function | Purpose | Integration Point |
|----------|---------|-------------------|
| `StaticDisassemble` | Static code analysis | Core engine disassembly operations |
| `LengthDisassemble` | Instruction length calculation | Breakpoint management and code patching |
| `distorm_decode` | Low-level instruction decoding | Debug event processing |

### Scylla Import Reconstruction

Provides advanced Import Address Table (IAT) reconstruction capabilities for unpacked executables.

| Component | Purpose | Usage Context |
|-----------|---------|---------------|
| Scylla Wrapper | IAT analysis and reconstruction | `ImporterAutoFixIAT` function |
| Import Scanner | Automated import detection | Process dumping workflows |
| API Database | Windows API signature matching | Static analysis operations |

### LZMA Decompression Engine  

Integrated LZMA decoder for handling compressed data sections and packed executables.

| Class/Structure | Purpose | Implementation |
|-----------------|---------|----------------|
| `CLzmaDec` | LZMA decompression state | `StaticMemoryDecrypt` operations |
| Dictionary Buffer | Decompression workspace | Memory management utilities |
| Range Decoder | LZMA stream processing | File analysis pipelines |

**Dependency Architecture - Core Libraries**

```mermaid
graph TB
    subgraph "TitanEngine Core"
        TitanEngine["TitanEngine.dll"]
        PublicAPI["SDK/TitanEngine.hpp"]
        CoreEngine["Global.Engine"]
    end
    
    subgraph "Disassembly Layer"
        diStorm3["diStorm3 Library"]
        StaticDisasm["StaticDisassemble"]
        LengthDisasm["LengthDisassemble"]        
    end
    
    subgraph "Import Reconstruction"
        ScyllaLib["Scylla Library"]
        ImporterFix["ImporterAutoFixIAT"]
        IATManager["IAT Management"]
    end
    
    subgraph "Compression Support"
        LZMACore["LZMA Decoder"]
        CLzmaDec["CLzmaDec Class"]
        MemDecrypt["StaticMemoryDecrypt"]
    end
    
    TitanEngine --> diStorm3
    PublicAPI --> StaticDisasm
    PublicAPI --> LengthDisasm
    CoreEngine --> ImporterFix
    ImporterFix --> ScyllaLib
    ScyllaLib --> IATManager
    CoreEngine --> MemDecrypt
    MemDecrypt --> CLzmaDec
    CLzmaDec --> LZMACore
```

Sources: High-level architecture diagrams, TitanEngine overview

## Windows System Dependencies

TitanEngine relies on several Windows system libraries for low-level debugging and process manipulation.

### Native API Layer

| Library | Functions Used | Purpose |
|---------|----------------|---------|
| `ntdll.dll` | `NtQueryInformationProcess`, `NtSetInformationProcess` | Process information and manipulation |
| `kernel32.dll` | `DebugActiveProcess`, `WaitForDebugEvent` | Core debugging APIs |
| `psapi.dll` | `EnumProcessModules`, `GetModuleInformation` | Process and module enumeration |
| `imagehlp.dll` | `ImageNtHeader`, `ImageDirectoryEntryToData` | PE file structure analysis |

### Runtime Dependencies

**Windows API Integration Flow**

```mermaid
sequenceDiagram
    participant TE as "TitanEngine Core"
    participant K32 as "kernel32.dll"
    participant NT as "ntdll.dll"
    participant PS as "psapi.dll" 
    participant IH as "imagehlp.dll"
    
    TE->>K32: "DebugActiveProcess()"
    K32-->>TE: "Process attached"
    
    TE->>NT: "NtQueryInformationProcess()"
    NT-->>TE: "Process details"
    
    TE->>PS: "EnumProcessModules()"
    PS-->>TE: "Module list"
    
    TE->>IH: "ImageNtHeader()"
    IH-->>TE: "PE headers"
    
    loop Debug Event Loop
        TE->>K32: "WaitForDebugEvent()"
        K32-->>TE: "Debug event"
        TE->>K32: "ContinueDebugEvent()"
    end
```

Sources: High-level architecture diagrams, system architecture overview

## Build Environment Dependencies

### Development Environment Requirements

| Component | Version/Type | Purpose |
|-----------|--------------|---------|
| Visual Studio | 2019+ recommended | Primary development environment |
| Windows SDK | 10.0+ | Windows API headers and libraries |
| CodeBlocks | Alternative IDE | Cross-platform development support |
| MSVC Compiler | v142+ toolset | C++ compilation and linking |

### Build System Integration

The build process integrates external libraries through static linking and dynamic loading mechanisms.

**Build Dependency Chain**

```mermaid
graph LR
    subgraph "Source Files"
        CPP["TitanEngine.cpp"]
        HPP["TitanEngine.hpp"] 
        STDAFX["stdafx.h"]
    end
    
    subgraph "Static Libraries"
        diStormLib["diStorm3.lib"]
        ScyllaLib["Scylla.lib"]
        LZMALib["LZMA.lib"]
    end
    
    subgraph "System Libraries"
        Kernel32["kernel32.lib"]
        Ntdll["ntdll.lib"]
        Psapi["psapi.lib"]
        Imagehlp["imagehlp.lib"]
    end
    
    subgraph "Output"
        TitanDLL["TitanEngine.dll"]
        LibLoader32["LibraryLoader32.exe"]
        LibLoader64["LibraryLoader64.exe"]
    end
    
    CPP --> TitanDLL
    HPP --> TitanDLL
    STDAFX --> TitanDLL
    
    diStormLib --> TitanDLL
    ScyllaLib --> TitanDLL
    LZMALib --> TitanDLL
    
    Kernel32 --> TitanDLL
    Ntdll --> TitanDLL
    Psapi --> TitanDLL
    Imagehlp --> TitanDLL
    
    TitanDLL --> LibLoader32
    TitanDLL --> LibLoader64
```

Sources: [.gitignore:1-164](), build system analysis

## Library Integration Points

### Runtime Library Loading

TitanEngine uses dynamic loading for certain components to maintain flexibility and reduce static dependencies.

| Component | Loading Method | Purpose |
|-----------|----------------|---------|
| `LibraryLoader32.exe` | Process creation | 32-bit DLL injection helper |
| `LibraryLoader64.exe` | Process creation | 64-bit DLL injection helper |
| Scylla components | Dynamic linking | Import reconstruction services |
| diStorm3 functions | Static linking | Disassembly operations |

### Dependency Initialization

The initialization sequence ensures proper loading and configuration of all external dependencies.

**Library Initialization Sequence**

```mermaid
sequenceDiagram
    participant DllMain as "DllMain"
    participant Engine as "Global.Engine"
    participant diStorm as "diStorm3"
    participant Scylla as "Scylla"
    participant LZMA as "LZMA Decoder"
    
    DllMain->>Engine: "EngineInit()"
    Engine->>diStorm: "Initialize disassembler"
    diStorm-->>Engine: "Ready"
    
    Engine->>Scylla: "Load import scanner"
    Scylla-->>Engine: "Scanner ready"
    
    Engine->>LZMA: "Initialize decoder"
    LZMA-->>Engine: "Decoder ready"
    
    Engine-->>DllMain: "All dependencies loaded"
```

### Error Handling and Fallbacks

TitanEngine implements graceful degradation when optional dependencies are unavailable.

| Dependency | Fallback Behavior | Impact |
|------------|-------------------|---------|
| diStorm3 | Basic length calculation | Limited disassembly features |
| Scylla | Manual IAT reconstruction | Reduced automation |
| LZMA | Skip compressed sections | Cannot process packed files |

Sources: System architecture diagrams, dependency management analysis
<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/TitanEngine · page 2 Core Architecture · fetched 2026-11-16 -->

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


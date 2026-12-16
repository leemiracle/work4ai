<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Detours · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/creatwth.cpp](src/creatwth.cpp)
- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [src/modules.cpp](src/modules.cpp)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This page provides an overview of the primary subsystems that make up the Microsoft Detours library. These core components work together to enable the interception and instrumentation of API calls on Windows systems.

*For detailed API reference, see [Core API](#2). For information about specific function interception mechanisms, see [Function Interception Mechanism](#2.2).*

## Overview of Core Components

Microsoft Detours consists of several key subsystems that collectively enable function interception:

1. **Transaction System**: Ensures atomic application of multiple hooks through a transaction API
2. **Trampoline Mechanism**: Preserves original function behavior while enabling redirection
3. **Instruction Disassembly Engine**: Analyzes and modifies machine code with architecture-specific implementations
4. **Module Management**: Enumerates and interrogates loaded modules
5. **Import Table Manipulation**: Modifies DLL import tables to redirect function calls
6. **Process Creation and DLL Injection**: Enables cross-process function interception

## Component Relationship Diagram

```mermaid
graph TD
    subgraph "Core Components"
        Trans["Transaction System"]
        Tramp["Trampoline Mechanism"]
        Disasm["Instruction Disassembly Engine"]
        Module["Module Management"]
        Import["Import Table Manipulation"]
        Process["Process Creation & DLL Injection"]
    end
    
    Trans --> Disasm
    Trans --> Tramp
    Trans --> Module
    Process --> Import
    Tramp --> Disasm
    
    subgraph "API Layer"
        TransAPI["Transaction API<br>DetourTransactionBegin/Commit"]
        AttachAPI["Attach/Detach API<br>DetourAttach/Detach"]
        ProcAPI["Process API<br>DetourCreateProcessWithDll"]
        ModAPI["Module API<br>DetourEnumerateModules"]
    end
    
    TransAPI --> Trans
    AttachAPI --> Trans
    ProcAPI --> Process
    ModAPI --> Module
    
    subgraph "Application"
        App["Application Code"]
    end
    
    App --> TransAPI
    App --> AttachAPI
    App --> ProcAPI
    App --> ModAPI
```

Sources: [src/detours.cpp](), [src/detours.h]()

## Transaction System

The Transaction System ensures atomic application of multiple function hooks, preventing issues with partially applied detours. It consists of functions for beginning transactions, updating threads, attaching/detaching functions, and committing changes.

Key functions:
- `DetourTransactionBegin()`: Starts a hooking transaction
- `DetourUpdateThread()`: Adds a thread to the transaction
- `DetourAttach()`/`DetourDetach()`: Adds/removes function hooks
- `DetourTransactionCommit()`: Applies all changes atomically

This ensures that all hooks are applied at once, keeping the target program in a consistent state.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Trans as "Transaction System"
    participant Target as "Target Functions"
    
    App->>Trans: DetourTransactionBegin()
    App->>Trans: DetourUpdateThread(thread1)
    App->>Trans: DetourUpdateThread(thread2)
    App->>Trans: DetourAttach(&func1, detour1)
    App->>Trans: DetourAttach(&func2, detour2)
    App->>Trans: DetourTransactionCommit()
    
    Trans->>Target: Apply all hooks atomically
    Target-->>Trans: Hooks applied
    Trans-->>App: Return success/failure
```

Sources: [src/detours.h:562-584](), [src/detours.cpp]()

## Trampoline Mechanism

The trampoline mechanism is central to Detours' function interception capability. The `_DETOUR_TRAMPOLINE` structure preserves the original function behavior while enabling redirection to the detour function.

Key components of the trampoline:
- Space for relocated target code (`rbCode`)
- Original target code backup (`rbRestore`)
- Information about code size and alignment
- Pointers to the remaining code (`pbRemain`) and detour function (`pbDetour`)

```mermaid
graph TD
    subgraph "Trampoline Structure (_DETOUR_TRAMPOLINE)"
        rbCode["rbCode - Relocated target code"]
        cbCode["cbCode - Size of moved code"]
        rbRestore["rbRestore - Original code backup"]
        cbRestore["cbRestore - Size of original code"]
        rAlign["rAlign - Instruction alignment"]
        pbRemain["pbRemain - Pointer to remainder of target"]
        pbDetour["pbDetour - Pointer to detour function"]
    end
    
    subgraph "Execution Flow"
        Target["Target Function"]
        Jump["JMP instruction to Detour"]
        Detour["Detour Function"]
        Original["Call to Original Behavior"]
        Trampoline["Trampoline"]
    end
    
    Target --> Jump
    Jump --> Detour
    Detour --> Original
    Original --> Trampoline
    Trampoline --> pbRemain
```

The trampoline structure varies by architecture and is implemented differently for x86, x64, ARM, ARM64, and IA64.

Sources: [src/detours.cpp:114-127]() for x86, [src/detours.cpp:343-357]() for x64, [src/detours.cpp:762-774]() for ARM, [src/detours.cpp:920-955]() for ARM64, [src/detours.cpp:586-659]() for IA64

## Instruction Disassembly Engine

The Instruction Disassembly Engine analyzes and modifies machine code to safely intercept functions. It has architecture-specific implementations for each supported processor architecture.

Key functions:
- `DetourCopyInstruction()`: Copies and relocates a single instruction
- `detour_skip_jmp()`: Skips over jump instructions to find the actual code
- `detour_find_jmp_bounds()`: Determines viable regions for trampolines
- `detour_does_code_end_function()`: Checks if an instruction ends a function
- `detour_gen_jmp_immediate()`/`detour_gen_jmp_indirect()`: Generates jump instructions

```mermaid
graph TD
    subgraph "Disassembly Engine"
        CopyInst["DetourCopyInstruction"]
        SkipJmp["detour_skip_jmp"]
        FindBounds["detour_find_jmp_bounds"]
        EndFunc["detour_does_code_end_function"]
        GenJmp["detour_gen_jmp_immediate/indirect"]
    end
    
    subgraph "Architecture-Specific Implementations"
        X86["X86 (detours.cpp)"]
        X64["X64 (detours.cpp)"]
        ARM["ARM (detours.cpp)"]
        ARM64["ARM64 (detours.cpp)"]
        IA64["IA64 (detours.cpp)"]
    end
    
    CopyInst --> X86
    CopyInst --> X64
    CopyInst --> ARM
    CopyInst --> ARM64
    CopyInst --> IA64
    
    SkipJmp --> X86
    SkipJmp --> X64
    SkipJmp --> ARM
    SkipJmp --> ARM64
    SkipJmp --> IA64
```

Sources: [src/detours.cpp:110-335]() for x86, [src/detours.cpp:339-578]() for x64, [src/detours.cpp:582-755]() for IA64, [src/detours.cpp:759-913]() for ARM, [src/detours.cpp:918-1076]() for ARM64

## Module Management

The Module Management subsystem handles the enumeration, inspection, and manipulation of loaded modules. It provides functionality for finding modules, locating functions, and managing data payloads.

Key functions:
- `DetourEnumerateModules()`: Finds loaded modules in the process
- `DetourGetContainingModule()`: Determines which module contains a given address
- `DetourGetEntryPoint()`: Retrieves a module's entry point
- `DetourGetModuleSize()`: Gets the size of a loaded module
- `DetourFindFunction()`: Locates a function by name in a module
- `DetourFindPayload()`/`DetourFindPayloadEx()`: Finds data stored in a module's ".detour" section

```mermaid
graph TD
    subgraph "Module Management Functions"
        EnumMod["DetourEnumerateModules"]
        GetCont["DetourGetContainingModule"]
        GetEntry["DetourGetEntryPoint"]
        GetSize["DetourGetModuleSize"]
        FindFunc["DetourFindFunction"]
        FindPayload["DetourFindPayload"]
        FindPayloadEx["DetourFindPayloadEx"]
    end
    
    subgraph "Internal Structures"
        SectionHdr["DETOUR_SECTION_HEADER"]
        SectionRec["DETOUR_SECTION_RECORD"]
        ExeRestore["DETOUR_EXE_RESTORE"]
        CLRHeader["DETOUR_CLR_HEADER"]
    end
    
    EnumMod --> GetCont
    FindFunc --> EnumMod
    FindPayload --> SectionHdr
    SectionHdr --> SectionRec
    FindPayloadEx --> FindPayload
```

Sources: [src/modules.cpp:249-296](), [src/modules.cpp:297-368](), [src/modules.cpp:370-403](), [src/modules.cpp:405-450](), [src/modules.cpp:777-826]()

## Import Table Manipulation

The Import Table Manipulation subsystem modifies the import tables of executable modules to redirect imported functions. This enables interception of calls between modules without modifying the target function code.

Key operations:
- Locating import tables in PE headers
- Creating replacement import tables
- Updating import address tables (IAT)
- Handling both 32-bit and 64-bit modules

```mermaid
graph TD
    subgraph "Import Table Functions"
        UpdateProc["DetourUpdateProcessWithDll"]
        UpdateImports32["UpdateImports32"]
        UpdateImports64["UpdateImports64"]
        FindAlloc["FindAndAllocateNearBase"]
        RecordExe["RecordExeRestore"]
    end
    
    subgraph "PE Structures Manipulated"
        DosHdr["IMAGE_DOS_HEADER"]
        NtHdr["IMAGE_NT_HEADERS"]
        ImportDir["IMAGE_IMPORT_DESCRIPTOR"]
        ThunkData["IMAGE_THUNK_DATA"]
        IAT["Import Address Table"]
    end
    
    UpdateProc --> UpdateImports32
    UpdateProc --> UpdateImports64
    UpdateImports32 --> FindAlloc
    UpdateImports64 --> FindAlloc
    UpdateProc --> RecordExe
    
    UpdateImports32 --> DosHdr
    UpdateImports32 --> NtHdr
    UpdateImports32 --> ImportDir
    UpdateImports32 --> ThunkData
    UpdateImports32 --> IAT
```

Sources: [src/creatwth.cpp:270-346](), [src/creatwth.cpp:458-493](), [src/uimports.cpp]() (included from creatwth.cpp)

## Process Creation and DLL Injection

This subsystem enables the creation of new processes with DLLs already injected, or the injection of DLLs into existing processes. This facilitates function interception across process boundaries.

Key functions:
- `DetourCreateProcessWithDll()`: Creates a new process with DLLs injected
- `DetourUpdateProcessWithDll()`: Injects DLLs into an existing process
- `DetourCopyPayloadToProcess()`: Copies data to a target process
- `DetourFindRemotePayload()`: Locates data in a remote process

```mermaid
graph TD
    subgraph "Process & DLL Injection API"
        CreateProc["DetourCreateProcessWithDll"]
        UpdateProc["DetourUpdateProcessWithDll"]
        CopyPayload["DetourCopyPayloadToProcess"]
        FindRemotePayload["DetourFindRemotePayload"]
        ProcessViaHelper["DetourProcessViaHelper"]
    end
    
    subgraph "Internal Functions"
        LoadNtHeader["LoadNtHeaderFromProcess"]
        EnumMod["EnumerateModulesInProcess"]
        FindDetourSection["FindDetourSectionInRemoteModule"]
        FindPayloadInSection["FindPayloadInRemoteDetourSection"]
    end
    
    CreateProc --> UpdateProc
    UpdateProc --> EnumMod
    UpdateProc --> LoadNtHeader
    FindRemotePayload --> EnumMod
    FindRemotePayload --> FindDetourSection
    FindRemotePayload --> FindPayloadInSection
```

Sources: [src/creatwth.cpp:34-266](), [src/creatwth.cpp:675-895](), [src/creatwth.cpp:897-954](), [src/creatwth.cpp:956-1015]()

## Function Interception Process

The following diagram illustrates how these components work together during the function interception process:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Trans as "Transaction System"
    participant Disasm as "Disassembly Engine"
    participant Tramp as "Trampoline"
    participant Target as "Target Function"
    participant Detour as "Detour Function"
    
    App->>Trans: DetourTransactionBegin()
    App->>Trans: DetourUpdateThread(threads...)
    App->>Trans: DetourAttach(&TargetPtr, DetourFunc)
    Trans->>Disasm: Analyze target function
    Note over Disasm: detour_skip_jmp, detour_find_jmp_bounds
    Disasm-->>Trans: Function analysis
    Trans->>Tramp: Create _DETOUR_TRAMPOLINE
    Tramp->>Target: Copy function prologue (rbCode)
    Trans->>Target: Replace prologue with jump to detour
    App->>Trans: DetourTransactionCommit()
    Trans->>App: Success/failure result
    
    Note over App,Detour: After interception
    App->>Target: Call original function
    Target->>Detour: Jump to detour function (pbDetour)
    Detour->>Tramp: Call original via trampoline
    Tramp->>Target: Execute original code (after prologue)
    Target-->>Tramp: Return to trampoline
    Tramp-->>Detour: Return to detour
    Detour-->>App: Return to application
```

Sources: [src/detours.cpp](), [src/detours.h]()

## Table of Core Components and Key Functions

| Component | Key Structures | Key Functions | Source Files |
|-----------|----------------|---------------|-------------|
| Transaction System | N/A | `DetourTransactionBegin`, `DetourTransactionCommit`, `DetourAttach`, `DetourDetach` | detours.cpp, detours.h |
| Trampoline Mechanism | `_DETOUR_TRAMPOLINE` | Architecture-specific jump generation functions | detours.cpp (varies by architecture) |
| Instruction Disassembly | N/A | `DetourCopyInstruction`, `detour_skip_jmp`, `detour_find_jmp_bounds` | detours.cpp |
| Module Management | `DETOUR_SECTION_HEADER`, `DETOUR_SECTION_RECORD` | `DetourEnumerateModules`, `DetourGetEntryPoint`, `DetourFindFunction` | modules.cpp |
| Import Table Manipulation | N/A | `UpdateImports32`, `UpdateImports64`, `FindAndAllocateNearBase` | creatwth.cpp, uimports.cpp |
| Process Creation & DLL Injection | `DETOUR_EXE_RESTORE` | `DetourCreateProcessWithDll`, `DetourUpdateProcessWithDll` | creatwth.cpp |

Sources: [src/detours.h](), [src/detours.cpp](), [src/modules.cpp](), [src/creatwth.cpp]()

## Additional Resources

For more detailed information about specific components, see:
- [Process Creation and DLL Injection](#3.1)
- [Module Management](#3.2)
- [Import Table Manipulation](#3.3)
- [Instruction Disassembly](#3.4)
- [PE Image Manipulation](#3.5)

---


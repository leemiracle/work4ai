<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/TitanEngine · page 4 Process Manipulation · fetched 2026-11-16 -->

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


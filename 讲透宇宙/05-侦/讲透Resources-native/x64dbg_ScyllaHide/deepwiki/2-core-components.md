<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/ScyllaHide · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/ntdll/ntdll.h](3rdparty/ntdll/ntdll.h)
- [HookLibrary/DllMain.cpp](HookLibrary/DllMain.cpp)
- [HookLibrary/Export.def](HookLibrary/Export.def)
- [HookLibrary/HookHelper.cpp](HookLibrary/HookHelper.cpp)
- [HookLibrary/HookHelper.h](HookLibrary/HookHelper.h)
- [HookLibrary/HookMain.h](HookLibrary/HookMain.h)
- [HookLibrary/HookedFunctions.cpp](HookLibrary/HookedFunctions.cpp)
- [HookLibrary/HookedFunctions.h](HookLibrary/HookedFunctions.h)
- [InjectorCLI/ApplyHooking.cpp](InjectorCLI/ApplyHooking.cpp)
- [InjectorCLI/CliMain.cpp](InjectorCLI/CliMain.cpp)
- [InjectorCLI/RemoteHook.cpp](InjectorCLI/RemoteHook.cpp)
- [InjectorCLI/RemoteHook.h](InjectorCLI/RemoteHook.h)
- [PluginGeneric/Injector.cpp](PluginGeneric/Injector.cpp)
- [Scylla/NtApiShim.h](Scylla/NtApiShim.h)
- [Scylla/Peb.cpp](Scylla/Peb.cpp)
- [Scylla/Peb.h](Scylla/Peb.h)
- [ScyllaHide.sln](ScyllaHide.sln)
- [ScyllaTest/main.cpp](ScyllaTest/main.cpp)

</details>



This page provides a technical overview of the primary components that make up the core functionality of ScyllaHide. These components work together to provide anti-anti-debugging capabilities by intercepting and modifying API calls that malware or protected software typically uses to detect debuggers.

For information about the specific anti-debugging techniques implemented, see [Anti-Debugging Techniques](#4). For details on how these components are integrated into various debuggers, see [Debugger Plugins](#3).

## Architecture Overview

ScyllaHide's core consists of three main components that handle different aspects of debugger concealment:

```mermaid
graph TD
    subgraph "Core Components"
        HookLib["HookLibrary<br>Anti-Debugging Implementation"]
        InjSys["Injection System<br>DLL and PEB Patching"]
        RemHook["Remote Hooking<br>API Interception"]
    end

    HookLib <--> InjSys
    InjSys <--> RemHook
    RemHook --> HookLib

    subgraph "Configuration"
        HDD["HOOK_DLL_DATA<br>Central Configuration Structure"]
    end

    HDD --> HookLib
    HDD --> InjSys
```

Sources: [HookLibrary/HookMain.h:22-177](), [PluginGeneric/Injector.cpp:631-665](), [InjectorCLI/RemoteHook.cpp]()

## HookLibrary - Anti-Debugging Implementation

The HookLibrary is the central component that implements all anti-anti-debugging techniques. It contains dozens of hooked functions that intercept and modify the behavior of Windows API calls that are commonly used for debugger detection.

### HOOK_DLL_DATA Structure

At the heart of the HookLibrary is the `HOOK_DLL_DATA` structure, which serves as the central configuration and state repository:

```mermaid
classDiagram
    class HOOK_DLL_DATA {
        +HMODULE hDllImage
        +BOOLEAN Enable* (Feature flags)
        +ULONG_PTR NtUser*VA (Function addresses)
        +Function pointers dNt* (Original functions)
        +DWORD *BackupSize (Hook backup sizes)
        +DWORD dwProtectedProcessId
        +BOOLEAN isNtdllHooked
        +BOOLEAN isKernel32Hooked
        +BOOLEAN isUserDllHooked
    }
```

This structure contains:
- Feature flags to enable/disable specific hooks
- Addresses of Windows API functions to hook
- Pointers to the original (backed up) functions
- Size of function backups for restoration
- Process protection information
- Hooking state flags

Sources: [HookLibrary/HookMain.h:28-177](), [HookLibrary/HookedFunctions.cpp:5]()

### Hooked Functions Categories

ScyllaHide hooks multiple categories of Windows API functions:

| Category | Functions | Purpose |
|----------|-----------|---------|
| NT API | NtQueryInformationProcess, NtSetInformationThread, etc. | Intercept process/thread information queries |
| User32 API | NtUserBlockInput, NtUserFindWindowEx, NtUserQueryWindow, etc. | Hide debugger windows and UI |
| Debug API | IsDebuggerPresent, CheckRemoteDebuggerPresent, etc. | Directly counter debugger detection |
| Timing | GetTickCount, GetLocalTime, QueryPerformanceCounter, etc. | Prevent timing-based detection |
| Exception Handling | KiUserExceptionDispatcher, NtContinue, etc. | Protect hardware breakpoints |

Sources: [HookLibrary/HookedFunctions.cpp](), [HookLibrary/HookMain.h:37-78]()

### Implementation Pattern

Each hooked function follows a consistent pattern:

```mermaid
flowchart TD
    A["Hooked API Function"] --> B{"Is hook enabled?"}
    B -->|"No"| C["Call original function"]
    B -->|"Yes"| D{"Is debugger detection attempt?"}
    D -->|"No"| C
    D -->|"Yes"| E["Return false/modified data"]
    C --> F["Return result"]
    E --> F
```

For example, the `HookedNtQueryInformationProcess` function intercepts queries about whether a process is being debugged and returns false information to hide the debugger.

Sources: [HookLibrary/HookedFunctions.cpp:199-298](), [HookLibrary/HookedFunctions.cpp:36-47]()

## Injection System

The Injection System is responsible for deploying the HookLibrary into target processes. It provides multiple injection methods and handles process management during the injection process.

### Injection Methods

ScyllaHide supports multiple DLL injection methods:

1. **Normal Injection** - Uses LoadLibrary via CreateRemoteThread
2. **Stealth Injection** - Maps the DLL directly into the process memory

```mermaid
flowchart TD
    subgraph "Normal DLL Injection"
        N1["Allocate memory in target process"] --> N2["Write DLL path to memory"]
        N2 --> N3["Create remote thread calling LoadLibrary"]
        N3 --> N4["Wait for thread completion"]
    end

    subgraph "Stealth DLL Injection"
        S1["Map module to process memory"] --> S2["Get DLL entry point"]
        S2 --> S3["Execute entry point directly"]
    end
```

Sources: [PluginGeneric/Injector.cpp:419-505]()

### Process Suspension and Resumption

During injection, the target process is carefully suspended and later resumed to ensure stable hooking:

```mermaid
sequenceDiagram
    participant Injector
    participant Process
    participant Thread
    
    Injector->>Process: GetProcessInfo (enumerate threads)
    Injector->>Thread: NtOpenThread (each thread)
    Injector->>Thread: NtSuspendThread (each thread)
    
    Note over Injector,Thread: Injection occurs here
    
    Injector->>Thread: NtResumeThread (each thread)
    Injector->>Thread: NtClose (each thread)
```

This approach is more reliable than `NtSuspendProcess` because it tracks the suspend status of each thread individually.

Sources: [PluginGeneric/Injector.cpp:214-262]()

### PEB Patching

Besides DLL injection, the system also directly patches the Process Environment Block (PEB) to hide debugger-related flags:

| PEB Field | Original (Debugged) | Patched Value |
|-----------|---------------------|--------------|
| BeingDebugged | 1 | 0 |
| NtGlobalFlag | FLG_HEAP_ENABLE_TAIL_CHECK etc. | 0 |
| HeapFlags | HEAP_TAIL_CHECKING_ENABLED etc. | Removed |
| ProcessParameters->StartupInfo | Debug flags | Patched |
| OsBuildNumber | Actual value | Modified value |

Sources: [PluginGeneric/Injector.cpp:126-290](), [Scylla/Peb.cpp:63-70]()

## Remote Hooking System

The Remote Hooking system handles the technical details of intercepting API calls in the target process by creating detours that redirect execution flow.

### API Hooking Mechanism

```mermaid
flowchart LR
    A["Target Process"] --> B["Original API"]
    
    subgraph "After Hooking"
        C["Target Process"] --> D["Detour/Jumper"]
        D --> E["Hooked Implementation"]
        E --> F{"Need original behavior?"}
        F -->|"Yes"| G["Trampoline"]
        G --> H["Original API + Jump Back"]
        F -->|"No"| I["Return Modified Result"]
    end
```

This mechanism replaces the beginning of the original function with a jump to the hook implementation. If the original functionality is needed, a trampoline is created to preserve it.

Sources: [InjectorCLI/RemoteHook.cpp:44-75](), [InjectorCLI/RemoteHook.h:6-8]()

### Hooking Implementation

The actual hook creation involves:

1. Analyzing the target function to determine how many bytes need to be overwritten
2. Creating a trampoline if needed (copy of original bytes + jump back)
3. Writing a jump instruction at the start of the original function
4. Ensuring thread safety throughout the process

For x64 systems, the jump is implemented as:
```
mov r10, rcx     ; Original instruction (preserved in trampoline)
jmp [hook_addr]  ; Jump to the hook implementation
```

For x86 systems:
```
mov eax, syscall_number  ; Original instruction
jmp hook_implementation  ; Jump to the hook
```

Sources: [InjectorCLI/RemoteHook.cpp:44-110](), [InjectorCLI/ApplyHooking.cpp:10-18]()

### Hook Application Process

The hook application follows a systematic process:

```mermaid
sequenceDiagram
    participant Injector
    participant ApplyHook
    participant HookDllData as HOOK_DLL_DATA
    participant Target as "Target Process"
    
    Injector->>HookDllData: FillHookDllData (configure enabled hooks)
    Injector->>ApplyHook: ApplyNtdllHook
    
    ApplyHook->>ApplyHook: Get function addresses
    ApplyHook->>Target: Create detours for each enabled hook
    
    ApplyHook->>Injector: ApplyKernel32Hook 
    ApplyHook->>Injector: ApplyUserHook
    
    Injector->>Target: Write HookDllData to mapped memory
```

This ensures all hooks are properly created and the configuration is accessible to the hooked functions.

Sources: [InjectorCLI/ApplyHooking.cpp:77-611](), [PluginGeneric/Injector.cpp:289-331]()

## Integration Between Components

These three core components work together to provide a comprehensive anti-anti-debugging solution:

```mermaid
sequenceDiagram
    participant Plugin as "Debugger Plugin"
    participant Injector as "Injection System"
    participant Hook as "Remote Hooking"
    participant HookLib as "HookLibrary"
    participant Target as "Target Process"
    
    Plugin->>Plugin: Read settings from INI
    Plugin->>Injector: startInjection(pid, dllPath)
    
    Injector->>Target: Suspend process
    Injector->>Injector: ReadFileToMemory (load DLL)
    
    Injector->>Target: Map module to process
    Injector->>Injector: FillHookDllData (configure)
    
    Injector->>Hook: ApplyHook (create hooks)
    Hook->>Target: DetourCreateRemote for each API
    
    Injector->>Target: Write HookDllData to mapped memory
    Injector->>Target: Resume process
    
    Target->>HookLib: API calls intercepted
    HookLib->>Target: Return modified results
```

The Debugger Plugin initiates the process, the Injection System deploys the HookLibrary, the Remote Hooking system creates the API interceptors, and then the HookLibrary takes over within the target process to provide active anti-anti-debugging capabilities.

Sources: [PluginGeneric/Injector.cpp:291-351](), [InjectorCLI/CliMain.cpp:121-193](), [InjectorCLI/ApplyHooking.cpp:77-611]()

## HOOK_DLL_DATA Detailed Structure

The `HOOK_DLL_DATA` structure serves as the central configuration hub, defining which hooks are enabled and storing pointers to original functions:

| Member Group | Purpose | Example Members |
|--------------|---------|-----------------|
| Feature Flags | Enable/disable specific hooks | EnablePebBeingDebugged, EnableNtQueryInformationProcessHook |
| Function Addresses | Store native API addresses | NtUserBlockInputVA, NtUserQueryWindowVA |
| Original Functions | Pointers to original functions | dNtQueryInformationProcess, dGetTickCount |
| Backup Sizes | Size of original function backups | NtQueryInformationProcessBackupSize |
| State Flags | Track hooking status | isNtdllHooked, isKernel32Hooked |
| Protection | Process protection info | dwProtectedProcessId, EnableProtectProcessId |

This comprehensive structure allows fine-grained control over the hooking behavior and maintains all necessary state information for the hooks to function properly.

Sources: [HookLibrary/HookMain.h:28-177](), [HookLibrary/Export.def:1-36]()

---


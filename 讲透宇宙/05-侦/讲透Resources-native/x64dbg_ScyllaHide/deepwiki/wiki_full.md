# Page: ScyllaHide Overview

# ScyllaHide Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Documentation/ScyllaHideDocumentation.tex](Documentation/ScyllaHideDocumentation.tex)
- [LICENSE](LICENSE)
- [PluginGeneric/OptionsDialog.cpp](PluginGeneric/OptionsDialog.cpp)
- [README.md](README.md)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp)
- [ScyllaHideIDAServer/idaserver.cpp](ScyllaHideIDAServer/idaserver.cpp)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp)
- [ScyllaHideOlly1Plugin/olly1patches.cpp](ScyllaHideOlly1Plugin/olly1patches.cpp)
- [ScyllaHideOlly1Plugin/olly1patches.h](ScyllaHideOlly1Plugin/olly1patches.h)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp](ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp)
- [changelog.txt](changelog.txt)
- [release.bat](release.bat)

</details>



ScyllaHide is an advanced open-source anti-anti-debugging tool designed to hide debuggers from detection by target applications. It operates in user mode (ring 3) and provides a comprehensive set of features to counter various anti-debugging techniques employed by software protectors, packers, and malware.

## Purpose and Scope

ScyllaHide aims to facilitate reverse engineering and malware analysis by enabling analysts to debug protected applications without triggering anti-debugging measures. It achieves this by hooking various Windows API functions that applications commonly use to detect the presence of a debugger, intercepting these calls and returning modified results.

This overview document explains the high-level architecture, core components, and general functionality of ScyllaHide. For more detailed information about specific components, see:
- For detailed implementation of anti-debugging techniques, see [Hook Library](#2.1)
- For injection methods, see [Injection System](#2.2)
- For debugger-specific features, see [Debugger Plugins](#3)

## System Architecture

ScyllaHide uses a modular architecture with a central hook library that can be integrated with various debuggers through specialized plugins.

```mermaid
graph TD
    subgraph "Core Components"
        HookLibrary["HookLibrary (Anti-Debugging Implementation)"]
        InjectorCLI["InjectorCLI (Injection System)"]
        Settings["Settings Management"]
    end
    
    subgraph "Debugger Plugins"
        OllyDbg1["ScyllaHideOlly1Plugin"]
        OllyDbg2["ScyllaHideOlly2Plugin"]
        IDAPlugin["ScyllaHideIDAProPlugin"]
        IDAServer["ScyllaHideIDAServer"]
        X64DBGPlugin["ScyllaHideX64DBGPlugin"]
        TEPlugin["ScyllaHideTEPlugin"]
        GenericPlugin["ScyllaHideGenericPlugin"]
    end
    
    HookLibrary --- Settings
    InjectorCLI --- Settings
    InjectorCLI --> HookLibrary
    
    OllyDbg1 --> InjectorCLI
    OllyDbg2 --> InjectorCLI
    IDAPlugin --> InjectorCLI
    X64DBGPlugin --> InjectorCLI
    TEPlugin --> InjectorCLI
    GenericPlugin --> InjectorCLI
    
    IDAPlugin <--> IDAServer
    IDAServer --> InjectorCLI
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:29-42]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:30-42]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:41-46]()
- [README.md:1-14]()

## Core Components

### HookLibrary

The HookLibrary is the central component containing the implementation of anti-anti-debugging techniques. It hooks various Windows API functions to modify their behavior when called by the target application.

```mermaid
graph TD
    subgraph "HookLibrary Structure"
        HOOKDLLDATA["HOOK_DLL_DATA (Configuration)"]
        APIHooks["API Hooking Functions"]
        PEBPatch["PEB Patching Functions"]
    end
    
    subgraph "Hooked API Categories"
        NT["NT API Functions"]
        User["User32 API Functions"]
        Kernel["Kernel32 API Functions"]
        Timing["Timing Functions"]
        Debug["Debug API Functions"]
    end
    
    HOOKDLLDATA --> APIHooks
    APIHooks --> NT & User & Kernel & Timing & Debug
    
    NT --> |"Intercepts"| NTAPIs["NtQueryInformationProcess
    NtSetInformationThread
    NtQuerySystemInformation
    NtQueryObject, etc."]
    
    User --> |"Intercepts"| UserAPIs["NtUserBlockInput
    NtUserFindWindowEx
    NtUserBuildHwndList
    NtUserQueryWindow"]
    
    Kernel --> |"Intercepts"| KernelAPIs["OutputDebugString
    CreateThread"]
    
    Timing --> |"Intercepts"| TimingAPIs["GetTickCount
    GetLocalTime
    QueryPerformanceCounter"]
    
    Debug --> |"Intercepts"| DebugAPIs["IsDebuggerPresent
    CheckRemoteDebuggerPresent"]
```

Sources:
- [PluginGeneric/OptionsDialog.cpp:92-138]()
- [Documentation/ScyllaHideDocumentation.tex:119-252]()

### Injection System

The Injection System is responsible for injecting the HookLibrary DLL into target processes. It supports both standalone operation through InjectorCLI and integration with debugger plugins.

```mermaid
sequenceDiagram
    participant Debugger as "Debugger (OllyDbg/IDA/x64dbg)"
    participant Plugin as "ScyllaHide Plugin"
    participant Injector as "Injection System"
    participant Target as "Target Process"
    participant HookDLL as "HookLibrary DLL"
    
    Debugger->>Plugin: Debug Event (Process Start/Attach)
    Plugin->>Plugin: Load settings from scylla_hide.ini
    Plugin->>Injector: startInjection(ProcessId, settings, dllPath)
    
    Injector->>Target: OpenProcess
    Injector->>Target: Apply PEB patches
    Injector->>Target: Inject HookLibrary DLL
    
    Target->>HookDLL: DllMain executes
    HookDLL->>Target: Install API hooks
    
    Target->>HookDLL: API calls intercepted
    HookDLL->>Target: Return modified results
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:466-496]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:202-213]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:185-199]()

## Debugger Plugins

ScyllaHide provides plugins for various debuggers, allowing it to be integrated seamlessly into different debugging environments.

### Plugin Integration Architecture

```mermaid
graph TD
    subgraph "Common Plugin Components"
        OptionsDialog["Options Dialog (OptionsDlgProc)"]
        AttachDialog["Attach Dialog (AttachProc)"]
        Settings["Settings Manager (scl::Settings)"]
        Logger["Logger (scl::Logger)"]
    end
    
    subgraph "Debugger-Specific Entry Points"
        OllyV1["OllyDbg v1 (_ODBG_Plugininit, _ODBG_Pluginmainloop)"]
        OllyV2["OllyDbg v2 (Similar to OllyV1)"]
        IDA["IDA Pro (IDAP_init, debug_mainloop)"]
        X64DBG["x64dbg (pluginit, cbDebugloop)"]
        TitanEngine["TitanEngine (TitanDebuggingCallBack)"]
        Generic["Generic (ScyllaHideDebugLoop)"]
    end
    
    OllyV1 & OllyV2 & IDA & X64DBG & TitanEngine & Generic --> OptionsDialog
    OllyV1 & OllyV2 & IDA & X64DBG --> AttachDialog
    OptionsDialog & AttachDialog --> Settings
    
    Settings --> IniFile["scylla_hide.ini"]
    Settings --> HOOKDLLDATA["HOOK_DLL_DATA"]
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:208-256]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:303-326]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:216-229]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:106-117]()
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:137-166]()

### Plugin Functionality

Each plugin provides:

1. **Debugger Integration**: Hooks into debugger events to inject ScyllaHide at the appropriate time
2. **Configuration UI**: Provides options dialog for setting anti-anti-debugging features
3. **Profile Management**: Allows saving and loading different configurations
4. **Specialized Features**: Some plugins include debugger-specific enhancements:
   - OllyDbg plugins include bug fixes and UI improvements
   - IDA plugin provides remote debugging support through a server component
   - x64dbg plugin integrates with the plugin menu system

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:299-301]()
- [PluginGeneric/OptionsDialog.cpp:59-186]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:104-289]()

## Anti-Debugging Techniques

ScyllaHide implements a comprehensive suite of anti-anti-debugging techniques to counter various detection methods.

```mermaid
graph TD
    subgraph "Anti-Anti-Debugging Techniques"
        PEB["PEB Modification"]
        APIHook["API Hooking"]
        HWBreak["Hardware Breakpoint Protection"]
        Thread["Thread Manipulation"]
        Timing["Timing Functions"]
        Exceptions["Exception Handling"]
    end
    
    PEB --> PEBFlags["BeingDebugged
    NtGlobalFlag
    HeapFlags
    StartupInfo
    OsBuildNumber"]
    
    APIHook --> NTHooks["NtSetInformationThread
    NtQueryInformationProcess
    NtQuerySystemInformation
    NtQueryObject"]
    
    APIHook --> UserHooks["NtUserBlockInput
    NtUserFindWindowEx
    NtUserBuildHwndList
    NtUserQueryWindow"]
    
    HWBreak --> DRx["NtGetContextThread
    NtSetContextThread
    NtContinue
    KiUserExceptionDispatcher"]
    
    Timing --> TimeFuncs["GetTickCount/GetTickCount64
    GetLocalTime/GetSystemTime
    NtQueryPerformanceCounter"]
    
    Exceptions --> ExceptionTypes["STATUS_BREAKPOINT
    DBG_PRINTEXCEPTION_C
    DBG_RIPEXCEPTION"]
```

Sources:
- [PluginGeneric/OptionsDialog.cpp:92-138]()
- [PluginGeneric/OptionsDialog.cpp:267-382]()
- [Documentation/ScyllaHideDocumentation.tex:119-252]()

## Key Features and Options

ScyllaHide offers a variety of features and options for hiding debuggers, including:

| Category | Features |
|----------|----------|
| PEB Patching | BeingDebugged flag, NtGlobalFlag, HeapFlags, StartupInfo, OsBuildNumber |
| NT API Hooks | NtSetInformationThread, NtQueryInformationProcess, NtQuerySystemInformation, NtQueryObject, etc. |
| User32 Hooks | NtUserBlockInput, NtUserFindWindowEx, NtUserBuildHwndList, NtUserQueryWindow, etc. |
| Timing Functions | GetTickCount, GetLocalTime, QueryPerformanceCounter, etc. |
| Debug Protection | Hardware breakpoint protection, thread hiding, exception handling |
| Special Features | Kill Anti-Attach, RunPE Unpacker, Thread creation prevention |
| Injection Methods | Normal injection, stealth injection, unload after injection |

Sources:
- [PluginGeneric/OptionsDialog.cpp:188-257]()
- [Documentation/ScyllaHideDocumentation.tex:262-285]()

## Debugger-Specific Enhancements

In addition to the core anti-anti-debugging functionality, some plugins provide debugger-specific enhancements:

### OllyDbg v1 Enhancements
- Bug fixes (PE bugs, FPU bug, sprintf bug, etc.)
- x64 compatibility fixes
- TLS breakpoints
- Advanced CTRL+G dialog (with RVA/offset support)
- Skip various warning messages
- Custom keyboard shortcuts and toolbar

### IDA Pro Enhancements
- Remote debugging support through server component
- Auto-start server option
- Cross-architecture support (x86/x64)

### x64dbg Enhancements
- Profile menu integration
- Custom icons

Sources:
- [ScyllaHideOlly1Plugin/olly1patches.cpp:36-93]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:118-167]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:145-184]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:259-285]()

## Configuration System

ScyllaHide stores its configuration in an INI file (`scylla_hide.ini`) that is shared across all plugins. The configuration system supports:

- Saving and loading profiles
- Debugger-specific settings
- Detailed control over which anti-anti-debugging techniques to use
- Options for DLL injection methods

The settings are managed through the `scl::Settings` class and passed to the HookLibrary via the `HOOK_DLL_DATA` structure.

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:216-217]()
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:342-348]()
- [PluginGeneric/OptionsDialog.cpp:188-257]()

## Usage Workflow

The typical workflow for using ScyllaHide is:

1. Start the debugger with the ScyllaHide plugin installed
2. Configure ScyllaHide options through the plugin menu
3. Start debugging the target application
4. When the debugger attaches or the target process is started, ScyllaHide automatically:
   - Injects its HookLibrary DLL into the target process
   - Installs API hooks
   - Patches the PEB
   - Applies configured anti-anti-debugging measures
5. Continue debugging with protection against anti-debugging techniques

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:466-496]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:202-213]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:185-199]()

## Conclusion

ScyllaHide provides a comprehensive solution for bypassing anti-debugging mechanisms in protected software. Its modular architecture allows integration with various debuggers, while its extensive set of anti-anti-debugging techniques covers most common detection methods. Whether used for malware analysis, reverse engineering, or software protection research, ScyllaHide offers the tools needed to hide debuggers from detection.

---

# Page: Core Components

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

# Page: Hook Library

# Hook Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/ntdll/ntdll.h](3rdparty/ntdll/ntdll.h)
- [HookLibrary/DllMain.cpp](HookLibrary/DllMain.cpp)
- [HookLibrary/Export.def](HookLibrary/Export.def)
- [HookLibrary/HookHelper.cpp](HookLibrary/HookHelper.cpp)
- [HookLibrary/HookHelper.h](HookLibrary/HookHelper.h)
- [HookLibrary/HookLibrary.vcxproj](HookLibrary/HookLibrary.vcxproj)
- [HookLibrary/HookMain.h](HookLibrary/HookMain.h)
- [HookLibrary/HookedFunctions.cpp](HookLibrary/HookedFunctions.cpp)
- [HookLibrary/HookedFunctions.h](HookLibrary/HookedFunctions.h)
- [InjectorCLI/InjectorCLI.vcxproj](InjectorCLI/InjectorCLI.vcxproj)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj)

</details>



The Hook Library is the core component of ScyllaHide that implements anti-debugging techniques. It contains the actual code for intercepting and modifying Windows API functions commonly used by applications to detect debuggers. This library is injected into the target process and acts as the foundation for ScyllaHide's anti-anti-debugging capabilities. For information about how the library is injected into a process, see [Injection System](#2.2).

## Architecture Overview

The Hook Library follows a modular design centered around a central data structure that manages the hooks and their configurations. When injected into a target process, it hooks various Windows API functions, intercepts calls to these functions, and modifies their results to hide the presence of a debugger.

```mermaid
graph TD
    subgraph "Hook Library Architecture"
        HookDllData["HOOK_DLL_DATA (Central Data Structure)"]
        HookedFunctions["Hooked Functions Implementation"]
        HookHelper["Support Functions"]
        
        HookDllData --> HookedFunctions
        HookedFunctions --> HookHelper
    end
    
    subgraph "Function Categories"
        NT["NT API Functions"]
        User["User32 API Functions"]
        Timing["Timing Functions"]
        Debug["Debug Functions"]
    end
    
    HookedFunctions --> NT & User & Timing & Debug
    
    NT --> |"e.g."| NT_Examples["NtQueryInformationProcess<br>NtQuerySystemInformation<br>NtSetInformationThread"]
    User --> |"e.g."| User_Examples["NtUserFindWindowEx<br>NtUserBlockInput<br>NtUserQueryWindow"]
    Timing --> |"e.g."| Timing_Examples["GetTickCount<br>GetLocalTime<br>QueryPerformanceCounter"]
    Debug --> |"e.g."| Debug_Examples["Context Management<br>Exception Handling<br>Debug Registers"]
```

Sources:
- [HookLibrary/HookMain.h]()
- [HookLibrary/HookedFunctions.cpp]()
- [HookLibrary/HookHelper.cpp]()

## Central Data Structure: HOOK_DLL_DATA

The `HOOK_DLL_DATA` structure in `HookMain.h` is the central component that controls the behavior of the Hook Library. It contains:

1. Configuration flags that enable/disable specific hooks
2. Function pointers to the original API functions
3. Backup sizes for hook restoration
4. Process protection settings

This structure acts as the control center for the entire hooking mechanism, determining which anti-debugging techniques are active.

```mermaid
classDiagram
    class "HOOK_DLL_DATA" {
        +HMODULE hDllImage
        +BOOLEAN EnablePebBeingDebugged
        +BOOLEAN EnablePebHeapFlags
        +BOOLEAN EnablePebNtGlobalFlag
        +BOOLEAN EnablePebStartupInfo
        +BOOLEAN EnableNtSetInformationThreadHook
        +BOOLEAN EnableNtQuerySystemInformationHook
        +BOOLEAN EnableNtQueryInformationProcessHook
        +Function pointers (original APIs)
        +Backup sizes for hooks
    }
```

Sources:
- [HookLibrary/HookMain.h:28-177]()

## Hooked Function Categories

The Hook Library targets several categories of Windows APIs that malware and protected software commonly use to detect debugging. These are implemented in `HookedFunctions.cpp`.

### NT API Functions

These are core Windows NT API functions that can reveal debugging information:

| Function | Purpose | Anti-Debug Technique |
|----------|---------|----------------------|
| NtSetInformationThread | Can hide threads from debugger | Blocks ThreadHideFromDebugger requests |
| NtQuerySystemInformation | Reports system-wide info including debugger | Modifies debug flags and process info |
| NtQueryInformationProcess | Reports process debugging status | Returns fake non-debugged status |
| NtQueryObject | Can detect debug objects | Filters out debug objects |
| NtYieldExecution | Can detect debugger timing | Returns STATUS_ACCESS_DENIED |
| NtClose | Invalid handle detection | Prevents exceptions from invalid handles |

Sources:
- [HookLibrary/HookedFunctions.cpp:36-152]() - NtSetInformationThread & NtQuerySystemInformation
- [HookLibrary/HookedFunctions.cpp:199-298]() - NtQueryInformationProcess
- [HookLibrary/HookedFunctions.cpp:388-415]() - NtQueryObject
- [HookLibrary/HookedFunctions.cpp:417-421]() - NtYieldExecution
- [HookLibrary/HookedFunctions.cpp:621-641]() - NtClose

### Context and Debug Register Management

These functions deal with thread context and debug registers, which are critical for hardware breakpoints:

| Function | Purpose | Anti-Debug Technique |
|----------|---------|----------------------|
| NtGetContextThread | Gets thread context including debug registers | Removes debug register information |
| NtSetContextThread | Sets thread context including debug registers | Blocks debug register modifications |
| NtContinue | Continues execution after exception | Restores hidden debug registers |
| KiUserExceptionDispatcher | Handles exceptions | Hides debug registers during exceptions |

The library uses an array (`ArrayDebugRegister`) to store debug register values that should be hidden from detection attempts.

Sources:
- [HookLibrary/HookedFunctions.cpp:423-483]() - Context management functions
- [HookLibrary/HookedFunctions.cpp:485-535]() - KiUserExceptionDispatcher
- [HookLibrary/HookedFunctions.cpp:539-570]() - NtContinue

### Timing Functions

These functions are hooked to prevent timing-based detection methods:

| Function | Purpose | Anti-Debug Technique |
|----------|---------|----------------------|
| GetTickCount | Gets system uptime | Returns incrementing but fake values |
| GetTickCount64 | 64-bit version of GetTickCount | Returns incrementing but fake values |
| GetLocalTime | Gets current local time | Returns incrementing but fake values |
| GetSystemTime | Gets current system time | Returns incrementing but fake values |
| NtQuerySystemTime | Gets high-precision system time | Returns incrementing but fake values |
| NtQueryPerformanceCounter | Gets high-resolution timer value | Returns incrementing but fake values |

The hooking of these functions prevents detection techniques that measure time differences between operations, which could reveal the presence of a debugger.

Sources:
- [HookLibrary/HookedFunctions.cpp:670-823]() - Timing functions

### User Interface Functions

These Windows GUI-related functions can be used to detect debugging tools by their windows:

| Function | Purpose | Anti-Debug Technique |
|----------|---------|----------------------|
| NtUserBlockInput | Can block user input | Returns fake success values |
| NtUserFindWindowEx | Find windows by class or title | Hides debugger windows |
| NtUserBuildHwndList | Enumerates windows | Filters out debugger windows |
| NtUserQueryWindow | Gets info about windows | Hides process relationships |

Sources:
- [HookLibrary/HookedFunctions.cpp:828-960]() - User interface functions
- [HookLibrary/HookHelper.cpp:132-154]() - Window detection helpers

## Bad Entities Detection

The Hook Library maintains lists of known debugging tools to hide:

```mermaid
graph LR
    Detection["Detection System"] --> BadProcessList["Bad Process Names"]
    Detection --> BadWindowClassList["Bad Window Classes"]
    Detection --> BadWindowTextList["Bad Window Text"]
    
    BadProcessList --> Examples1["OllyDBG, IDA, x64dbg,<br>WinDBG, etc."]
    BadWindowClassList --> Examples2["OLLYDBG, Zeta Debugger,<br>WinDbgFrameClass, etc."]
    BadWindowTextList --> Examples3["Debug, Disassembly,<br>CPU, etc."]
```

The library uses these lists to identify and hide debugging-related elements from the target application.

Sources:
- [HookLibrary/HookHelper.cpp:8-76]() - Bad entity lists
- [HookLibrary/HookHelper.cpp:87-130]() - Detection functions

## Debug Register Protection

A special mechanism is implemented to protect hardware breakpoints (debug registers) from detection:

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant Hook as "Hooked API Functions"
    participant Storage as "Debug Register Storage"
    
    App->>Hook: GetThreadContext
    Hook->>Storage: Save DR0-DR7 values
    Hook->>App: Return context with DR0-DR7 = 0
    
    App->>Hook: Exception occurs
    Hook->>Storage: Find saved debug registers
    Hook->>App: Process exception hiding DR0-DR7
    
    App->>Hook: NtContinue (after exception)
    Hook->>Storage: Retrieve saved debug registers
    Hook->>App: Continue with restored DR0-DR7
```

This protection prevents applications from detecting hardware breakpoints by examining debug registers.

Sources:
- [HookLibrary/HookedFunctions.cpp:22]() - ArrayDebugRegister declaration
- [HookLibrary/HookedFunctions.cpp:423-483]() - NtGetContextThread and NtSetContextThread
- [HookLibrary/HookedFunctions.cpp:539-570]() - NtContinue
- [HookLibrary/HookHelper.cpp:483-526]() - Debug register management functions

## Integration with ScyllaHide System

The Hook Library is designed to be injected into target processes, where it intercepts API calls within that process. The DLL exports its functions through `Export.def` and has a minimal `DllMain` that simply disables thread callbacks for better performance.

```mermaid
flowchart TD
    subgraph "ScyllaHide System"
        Plugin["Debugger Plugin\n(OllyDBG, x64dbg, IDA)"]
        Injector["InjectorCLI"]
        HookLib["Hook Library"]
        
        Plugin -->|"1. Request injection"| Injector
        Injector -->|"2. Inject DLL"| HookLib
        Injector -->|"3. Configure hooks"| HookLib
    end
    
    subgraph "Target Process"
        API["Windows APIs"]
        Application["Target Application"]
        
        Application -->|"API calls"| HookLib
        HookLib -->|"Modified calls"| API
        API -->|"Modified results"| HookLib
        HookLib -->|"Fake results"| Application
    end
```

The exported `HookDllData` variable allows the injection system to configure which hooks should be enabled, tailoring the anti-anti-debugging protection to the specific needs of each debugging session.

Sources:
- [HookLibrary/Export.def]() - Exported functions
- [HookLibrary/DllMain.cpp]() - DLL entry point
- [HookLibrary/HookedFunctions.cpp:5]() - HookDllData global variable

## Process Environment Block (PEB) Modifications

Another key anti-detection technique is modifying the Process Environment Block (PEB) to remove debugging flags. While PEB modification functions aren't directly implemented in the Hook Library (they're part of the injection process), the library provides supporting functions to ensure these modifications remain effective.

Several flags in the `HOOK_DLL_DATA` structure control PEB-related anti-debugging techniques:

- `EnablePebBeingDebugged` - Hides the `BeingDebugged` flag in PEB
- `EnablePebHeapFlags` - Modifies heap flags that indicate debugging
- `EnablePebNtGlobalFlag` - Changes the NtGlobalFlag that shows debugging traces
- `EnablePebStartupInfo` - Modifies process startup information

Sources:
- [HookLibrary/HookMain.h:31-35]() - PEB-related configuration flags

## Hook Library Compilation and Export

The Hook Library is built as a dynamic-link library (DLL) with different builds for x86 and x64 architectures. The project uses minimal runtime settings to keep the DLL compact and efficient.

Key exports include:
- All hooked function implementations
- The central `HookDllData` structure

Sources:
- [HookLibrary/HookLibrary.vcxproj]() - Project file
- [HookLibrary/Export.def]() - Export definitions

---

# Page: Injection System

# Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HookLibrary/HookLibrary.vcxproj](HookLibrary/HookLibrary.vcxproj)
- [InjectorCLI/ApplyHooking.cpp](InjectorCLI/ApplyHooking.cpp)
- [InjectorCLI/CliMain.cpp](InjectorCLI/CliMain.cpp)
- [InjectorCLI/InjectorCLI.vcxproj](InjectorCLI/InjectorCLI.vcxproj)
- [PluginGeneric/Injector.cpp](PluginGeneric/Injector.cpp)
- [PluginGeneric/Injector.h](PluginGeneric/Injector.h)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj)

</details>



The Injection System is the core component of ScyllaHide responsible for inserting the Hook Library DLL into target processes and configuring its operation. This system enables ScyllaHide to hide debuggers from anti-debugging techniques by intercepting API calls in the target application. For details about the actual anti-debugging techniques implemented, see [Anti-Debugging Techniques](#4).

## Components of the Injection System

The Injection System consists of several key components that work together to deliver the DLL payload and configure hooks:

```mermaid
graph TD
    subgraph "ScyllaHide Injection System"
        InjectorCLI["InjectorCLI
        (Standalone Injector)"]
        PluginInjector["Plugin Injection Module
        (Generic Injector)"]
        RemoteHook["Remote Hooking System"]
        DynamicMapping["Dynamic DLL Mapping"]
    end
    
    InjectorCLI --> RemoteHook
    InjectorCLI --> DynamicMapping
    PluginInjector --> RemoteHook
    PluginInjector --> DynamicMapping
    
    subgraph "External Components"
        Plugins["Debugger Plugins"]
        HookLibrary["Hook Library"]
        TargetProcess["Target Process"]
    end
    
    Plugins --> PluginInjector
    PluginInjector --> HookLibrary
    InjectorCLI --> HookLibrary
    HookLibrary --> TargetProcess
```

Sources:
- [InjectorCLI/InjectorCLI.vcxproj:1-165]()
- [PluginGeneric/Injector.cpp:1-750]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:154-159]()

## Injection Process Flow

The injection process follows a carefully orchestrated sequence to insert and configure the hook library:

```mermaid
sequenceDiagram
    participant Process as "User/Debugger"
    participant Injector as "Injector Module"
    participant Target as "Target Process"
    participant HookDLL as "Hook Library DLL"
    
    Process->>Injector: startInjection(targetPid, hdd, dllPath, newProcess)
    Injector->>Injector: ReadFileToMemory(dllPath)
    Injector->>Target: OpenProcess
    Injector->>Target: SafeSuspendProcess
    
    alt newProcess == true
        Injector->>Target: RemoveDebugPrivileges (if configured)
        Injector->>Target: RestoreHooks
        
        alt Hooks Needed
            Injector->>Target: MapModuleToProcess
            Injector->>Injector: FillHookDllData
            Injector->>Target: StartHooking
            Injector->>Target: WriteProcessMemory (HookDllData)
        else No Hooks Needed
            Injector->>Target: StartHooking(dllMemory=null)
        end
    else Applying hooks again
        alt Hooks Needed
            Injector->>Target: StartHooking
            Injector->>Target: WriteProcessMemory (HookDllData)
        else No Hooks Needed
            Injector->>Target: StartHooking(dllMemory=null)
        end
    end
    
    Injector->>Target: SafeResumeProcess
    HookDLL->>Target: DLL Initialization in target process
```

The injection process begins with `startInjection()` which:
1. Opens a handle to the target process
2. Reads the DLL into memory
3. Calls `startInjectionProcess()` to perform the actual injection

During injection, the system:
1. Safely suspends all threads of the process using `SafeSuspendProcess()`
2. Maps the DLL into the target process's memory space if needed
3. Configures the hooking options through the `HOOK_DLL_DATA` structure
4. Applies hooks and PEB patches using `StartHooking()`
5. Resumes all threads of the process using `SafeResumeProcess()`

Sources:
- [PluginGeneric/Injector.cpp:291-352]()
- [PluginGeneric/Injector.cpp:354-377]()
- [InjectorCLI/CliMain.cpp:195-228]()

## Injection Methods

ScyllaHide implements two distinct DLL injection methods, each with different characteristics:

```mermaid
graph TD
    subgraph "Injection Methods"
        Start["injectDll()"]
        Method{"Injection Method"}
        
        Normal["NormalDllInjection()"]
        Stealth["StealthDllInjection()"]
        
        AllocMem["VirtualAllocEx
        (Remote Memory for DLL Path)"]
        WritePath["WriteProcessMemory
        (Write DLL Path)"]
        CreateThread["CreateAndWaitForThread
        (LoadLibrary as entry point)"]
        
        MapDll["MapModuleToProcess
        (Manual DLL Mapping)"]
        GetEntry["GetAddressOfEntryPoint
        (Find DLL Entry Point)"]
        ExecEntry["CreateAndWaitForThread
        (DllMain as entry point)"]
        
        End["Injection Complete"]
    end
    
    Start --> Method
    Method -->|"dllNormal = true"| Normal
    Method -->|"dllStealth = true"| Stealth
    
    Normal --> AllocMem
    AllocMem --> WritePath
    WritePath --> CreateThread
    CreateThread --> End
    
    Stealth --> MapDll
    MapDll --> GetEntry
    GetEntry --> ExecEntry
    ExecEntry --> End
```

### Normal DLL Injection

The normal injection method uses the standard Windows API approach:

1. Allocates memory in the target process for the DLL path
2. Writes the path string to this memory
3. Creates a remote thread that calls `LoadLibraryW` with the DLL path
4. Waits for thread completion to get the loaded DLL handle

This method relies on the Windows loader to properly load and initialize the DLL.

### Stealth DLL Injection

The stealth injection method performs manual DLL mapping:

1. Maps the entire DLL image directly into the target process
2. Calculates the entry point (DllMain) address
3. Creates a remote thread that starts at the DLL's entry point
4. Optionally suppresses DLL load notifications (THREAD_CREATE_FLAGS_SUPPRESS_DLLMAINS)

This approach bypasses standard DLL loading mechanisms, making it harder to detect the injection.

### DLL Unloading

Both injection methods support optional unloading of the DLL after injection:

- For normal injection: Creates a thread that calls `FreeLibrary`
- For stealth injection: Uses `VirtualFreeEx` to release the allocated memory

Sources:
- [PluginGeneric/Injector.cpp:419-460]()
- [PluginGeneric/Injector.cpp:468-505]()
- [PluginGeneric/Injector.cpp:507-598]()

## Process Suspension and Resumption

ScyllaHide implements custom process suspension and resumption functions that address limitations in the standard Windows API:

```mermaid
graph TD
    subgraph "Safe Process Suspension"
        Suspend["SafeSuspendProcess()"]
        GetProcess["GetProcessInfo()
        (Get Thread IDs)"]
        OpenThreads["Open All Threads in Process"]
        SuspendThreads["Suspend Each Thread
        (NtSuspendThread)"]
        HandleSuspendLimit["Handle STATUS_SUSPEND_COUNT_EXCEEDED"]
    end
    
    subgraph "Safe Process Resumption"
        Resume["SafeResumeProcess()"]
        CheckStatus["Check Each Thread's Suspend Status"]
        ResumeThreads["Resume Only Successfully
        Suspended Threads"]
        CloseHandles["Close Thread Handles"]
    end
    
    Suspend --> GetProcess
    GetProcess --> OpenThreads
    OpenThreads --> SuspendThreads
    SuspendThreads --> HandleSuspendLimit
    
    Resume --> CheckStatus
    CheckStatus --> ResumeThreads
    ResumeThreads --> CloseHandles
```

Unlike `NtSuspendProcess`, which provides no error handling for threads already at their suspension limit, ScyllaHide's approach:

1. Enumerates all threads in the target process
2. Individually suspends each thread and tracks the suspension status
3. On resumption, only resumes threads that were successfully suspended
4. Properly handles error conditions like STATUS_SUSPEND_COUNT_EXCEEDED

This ensures more reliable operation, especially when dealing with protected applications that may already have threads in suspended states.

Sources:
- [PluginGeneric/Injector.cpp:154-210]()
- [PluginGeneric/Injector.cpp:214-244]()
- [PluginGeneric/Injector.cpp:247-262]()

## Hook Configuration and Application

The injection system configures and applies various hooks through a structured process:

```mermaid
graph TD
    subgraph "Hook Configuration and Application"
        StartHook["StartHooking()"]
        ConfigFlags["Configure PEB Patch Flags"]
        ApplyPEB["ApplyPEBPatch()"]
        ApplyVersion["ApplyNtdllVersionPatch()"]
        
        HookNeeded{"DLL Hooks
        Needed?"}
        
        ApplyHook["ApplyHook()"]
        
        NtdllHook["ApplyNtdllHook()"]
        KernelHook["ApplyKernel32Hook()"]
        UserHook["ApplyUserHook()"]
        
        End["Return Success/Failure"]
    end
    
    StartHook --> ConfigFlags
    ConfigFlags --> ApplyPEB
    ApplyPEB --> ApplyVersion
    ApplyVersion --> HookNeeded
    
    HookNeeded -->|"Yes"| ApplyHook
    HookNeeded -->|"No"| End
    
    ApplyHook --> NtdllHook
    NtdllHook --> KernelHook
    KernelHook --> UserHook
    UserHook --> End
```

The hook configuration process includes:

1. **PEB Patching**: Modifies the Process Environment Block to hide debug flags
   - BeingDebugged flag
   - NtGlobalFlag
   - Heap flags
   - Startup information
   - OS build number

2. **Hook Data Configuration**: The `HOOK_DLL_DATA` structure is populated with settings that control which hooks are enabled:
   - NTDLL API hooks (NtQueryInformationProcess, NtSetInformationThread, etc.)
   - Kernel32 API hooks (GetTickCount, OutputDebugString, etc.)
   - User32 API hooks (NtUserBlockInput, NtUserFindWindowEx, etc.)

3. **Hook Application**: The configured hooks are applied using:
   - `DetourCreateRemote` for standard functions
   - `DetourCreateRemoteNative` for native NT functions

Sources:
- [PluginGeneric/Injector.cpp:264-289]()
- [PluginGeneric/Injector.cpp:630-669]()
- [InjectorCLI/ApplyHooking.cpp:760-783]()
- [InjectorCLI/ApplyHooking.cpp:77-349]()
- [InjectorCLI/ApplyHooking.cpp:351-418]()
- [InjectorCLI/ApplyHooking.cpp:420-496]()

## Integration with Debugger Plugins

The injection system is integrated with various debugger plugins through a common interface:

```mermaid
graph TD
    subgraph "Plugin Integration"
        DbgPlugin["Debugger Plugin"]
        EventHandler["Debug Event Handler"]
        PluginInjector["Generic Injector Module"]
        HookDllData["HOOK_DLL_DATA Structure"]
        Settings["Settings from scylla_hide.ini"]
    end
    
    DbgPlugin --> EventHandler
    EventHandler -->|"Debug Event
    (Process Start/Attach)"| PluginInjector
    Settings -->|"Load Configuration"| HookDllData
    HookDllData -->|"Configure Hooks"| PluginInjector
    PluginInjector -->|"startInjection()"| Target["Target Process"]
```

When a debugger event occurs (such as process creation or attachment):

1. The plugin's event handler detects the event
2. Settings are loaded from the configuration file
3. The `HOOK_DLL_DATA` structure is configured based on these settings
4. The injection system is called via `startInjection()` to inject the hook library

The plugins share a common implementation but provide integration with specific debugger APIs (OllyDbg, IDA Pro, x64dbg, etc.).

Sources:
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:158]()

## Special Injection Features

### Anti-Anti-Attach Protection

ScyllaHide includes special protection against anti-attach techniques through the `ApplyAntiAntiAttach` function:

1. Patches key functions in the target process, including:
   - `DbgBreakPoint`
   - `DbgUiRemoteBreakin`
   - `NtContinue`

2. Installs an anti-attach hook through `InstallAntiAttachHook()` which:
   - Hooks `DbgUiIssueRemoteBreakin` to prevent debugger attachment from being detected
   - Replaces the remote breakin handler with custom code that calls `ExitThread`

This protection allows debuggers to attach to processes that actively resist debugging.

Sources:
- [PluginGeneric/Injector.cpp:96-124]()
- [PluginGeneric/Injector.cpp:715-749]()

### Thread Creation Control

The injection system can be configured to prevent the creation of new threads in the target process by:

1. Hooking `NtCreateThread` and `NtCreateThreadEx`
2. Setting `EnablePreventThreadCreation` in the `HOOK_DLL_DATA` structure

This is useful for controlling execution in heavily multi-threaded applications that might use threads for anti-debugging measures.

Sources:
- [InjectorCLI/ApplyHooking.cpp:208-218]()

## Technical Implementation Details

The injection system is primarily implemented in the following files:

| File | Purpose |
|------|---------|
| `PluginGeneric/Injector.cpp` | Contains core injection functions used by plugins |
| `InjectorCLI/CliMain.cpp` | Standalone command-line injector implementation |
| `InjectorCLI/ApplyHooking.cpp` | Hook application and configuration |
| `InjectorCLI/DynamicMapping.cpp` | DLL memory mapping functionality |
| `InjectorCLI/RemoteHook.cpp` | Remote function hooking implementation |
| `HookLibrary/HookLibrary.dll` | The payload DLL containing hook implementations |

The injection system must handle both 32-bit and 64-bit processes, with specific considerations for:
- WOW64 processes (32-bit processes on 64-bit Windows)
- Cross-architecture injection (injecting from 32-bit to 64-bit and vice versa)
- PEB structures that differ between architectures

---

# Page: Remote Hooking

# Remote Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InjectorCLI/DynamicMapping.cpp](InjectorCLI/DynamicMapping.cpp)
- [InjectorCLI/DynamicMapping.h](InjectorCLI/DynamicMapping.h)
- [InjectorCLI/RemoteHook.cpp](InjectorCLI/RemoteHook.cpp)
- [InjectorCLI/RemoteHook.h](InjectorCLI/RemoteHook.h)
- [Scylla/NtApiShim.h](Scylla/NtApiShim.h)
- [Scylla/Peb.cpp](Scylla/Peb.cpp)
- [Scylla/Peb.h](Scylla/Peb.h)
- [ScyllaHide.sln](ScyllaHide.sln)
- [ScyllaTest/main.cpp](ScyllaTest/main.cpp)

</details>



## Purpose and Scope

Remote hooking is a core mechanism in ScyllaHide that allows the interception and modification of API calls in a target (debugged) process. This component is responsible for implementing the actual API hooks that hide debugger presence from anti-debugging checks. This page covers the implementation details of how ScyllaHide creates and manages function hooks in remote processes, with special attention to architecture-specific considerations.

For information about the injection system that facilitates remote hooking, see [Injection System](#2.2).

For details about the specific API functions that are hooked, see [API Hooking Methods](#4.2).

## Overview of Remote Hooking

Remote hooking in ScyllaHide works by modifying the first few bytes of target API functions in the remote process's memory space to redirect execution to ScyllaHide's hook functions. When the target process calls these APIs, the execution flow is redirected to the hook functions, which can modify parameters, change return values, or perform other operations to hide the debugger.

```mermaid
flowchart TD
    subgraph "Target Process Memory"
        OriginalFunction["Original API Function"]
        JumpInstruction["Jump Instruction (Inserted by ScyllaHide)"]
        Trampoline["Trampoline (Optional)"]
    end
    
    subgraph "ScyllaHide Hook Library"
        HookFunction["Hook Function"]
    end
    
    TargetApplication["Target Application"] --> OriginalFunction
    OriginalFunction --> JumpInstruction
    JumpInstruction --> HookFunction
    HookFunction --> |"If original functionality needed"| Trampoline
    Trampoline --> |"Continue original execution"| OriginalFunction
```

Sources: [InjectorCLI/RemoteHook.cpp:42-75](), [InjectorCLI/RemoteHook.cpp:620-699]()

## Hook Implementation Mechanisms

ScyllaHide implements different hooking mechanisms depending on the architecture (x86, x64) and process type (native, WOW64). The system must handle various edge cases, including system calls, breakpoints, and previously hooked functions.

### Core Hook Components

1. **Original Function**: The target API function to be hooked
2. **Jump Instruction**: The code that redirects execution to the hook function
3. **Trampoline (optional)**: A copy of the original function's first few bytes plus a jump back to the remainder of the original function
4. **Hook Function**: The function that handles the intercepted API call

### Jump Instruction Types

```mermaid
flowchart LR
    subgraph "x86 Jump"
        X86JMP["E9 XX XX XX XX\n(Relative Jump)"]
    end
    
    subgraph "x64 Jump"
        X64JMP["FF 25 00 00 00 00\nXX XX XX XX XX XX XX XX\n(Absolute Jump)"]
    end
    
    subgraph "WOW64 Far Jump"
        WOW64JMP["EA XX XX XX XX 33 00\n(Far Jump using segment selector)"]
    end
```

Sources: [InjectorCLI/RemoteHook.cpp:43-85]()

## Hook Creation Process

The hook creation process involves several steps to safely modify code in a running process:

1. Read the original bytes of the target function
2. Clear any breakpoints that might be present in syscall stubs
3. Determine how many bytes need to be overwritten (using disassembly)
4. Optionally create a trampoline that preserves original functionality
5. Write the jump instruction to the target function
6. Ensure memory protections are properly managed

```mermaid
sequenceDiagram
    participant Injector as "InjectorCLI"
    participant Target as "Target Process"
    participant Disasm as "Distorm Disassembler"
    
    Injector->>Target: Read original function bytes
    Injector->>Injector: Check if already hooked
    Injector->>Injector: Clear syscall breakpoints if needed
    Injector->>Disasm: Get minimum detour length
    
    alt Create Trampoline
        Injector->>Target: Allocate memory for trampoline
        Injector->>Target: Write original bytes to trampoline
        Injector->>Target: Add jump back to original function
    end
    
    Injector->>Target: VirtualProtectEx (make target function writable)
    Injector->>Target: Write jump to hook function
    Injector->>Target: VirtualProtectEx (restore original protection)
```

Sources: [InjectorCLI/RemoteHook.cpp:620-699](), [InjectorCLI/RemoteHook.cpp:745-760]()

## Architecture-Specific Implementation

ScyllaHide implements different hooking strategies depending on the process architecture.

### Platform Detection and Routing

```mermaid
flowchart TD
    Start["DetourCreateRemoteNative()"]
    IsWow64["IsWow64Process()?"]
    Win8Check["Windows 8+?"]
    UseRemote32["DetourCreateRemote32()"]
    UseRemote["DetourCreateRemote()"]
    
    Start --> IsWow64
    IsWow64 -->|"Yes"| UseRemote32
    IsWow64 -->|"No"| Win8Check
    Win8Check -->|"Yes"| UseRemote
    Win8Check -->|"No"| UseRemote32
```

Sources: [InjectorCLI/RemoteHook.cpp:551-616]()

### x64 Implementation

For 64-bit processes, the hooking method is straightforward:

1. Use `FF 25 00 00 00 00` followed by an absolute 64-bit address for jumps
2. Minimum detour length is 14 bytes (2 + 4 + 8)
3. No special system call handling is required

### x86 Implementation

For 32-bit processes on 32-bit Windows:

1. Use `E9 XX XX XX XX` (relative jump) instruction
2. Minimum detour length is 5 bytes
3. Special handling for KiFastSystemCall in certain Windows versions

### WOW64 Implementation

For 32-bit processes on 64-bit Windows (WOW64):

1. Hook the WOW64 transition function in wow64cpu.dll
2. Use far jumps with segment selectors (0xEA instruction)
3. Special handling of 32-bit to 64-bit transitions
4. Minimum detour length for WOW64 far jumps is 7 bytes

```mermaid
flowchart TD
    subgraph "WOW64 Process"
        WOW64API["32-bit API Call"]
        KiFastSC["KiFastSystemCall / X86SwitchTo64BitMode"]
    end
    
    subgraph "64-bit Kernel"
        SysCall["System Call Handler"]
    end
    
    subgraph "ScyllaHide"
        HookedNative["HookedNativeCallInternal"]
        NativeCont["NativeCallContinue"]
    end
    
    WOW64API --> KiFastSC
    KiFastSC -->|"Original Path"| SysCall
    KiFastSC -->|"After Hooking"| HookedNative
    HookedNative -->|"If needed"| NativeCont
    NativeCont --> SysCall
```

Sources: [InjectorCLI/RemoteHook.cpp:314-475]()

## System Call Handling

ScyllaHide includes special handling for system calls, which are often used by Windows API functions that need to transition to kernel mode. The system:

1. Identifies syscall instructions and their parameters
2. Extracts the syscall index and ECX value (if applicable)
3. Clears any breakpoints that might be present in syscall stubs
4. Creates hooks that intercept the system call transition

Key components include:

- **GetSysCallIndex32**: Extracts the syscall index from the instruction stream
- **ClearSyscallBreakpoint**: Removes INT3/breakpoint instructions from syscall stubs
- **Special handling for Windows 10 syscall structures**: Handles irregular call structures

Sources: [InjectorCLI/RemoteHook.cpp:87-111](), [InjectorCLI/RemoteHook.cpp:113-178]()

## Integration with the Injection System

Remote hooking is integrated with ScyllaHide's injection system, which maps the HookLibrary DLL into the target process and initializes the hooks. The sequence is:

1. The debugger plugin detects a process start or attach event
2. The injection system maps the HookLibrary DLL into the process
3. Remote hooks are created for the target API functions
4. The DLL's hook functions are called when the target process calls the hooked APIs

```mermaid
sequenceDiagram
    participant Plugin as "Debugger Plugin"
    participant Injector as "InjectorCLI"
    participant ApplyHook as "ApplyHooking"
    participant RemoteHook as "RemoteHook"
    participant Target as "Target Process"
    
    Plugin->>Injector: startInjection(pid, settings)
    Injector->>Injector: ReadFileToMemory(HookLibrary.dll)
    Injector->>Target: DynamicMapping.MapModuleToProcess
    Injector->>ApplyHook: ApplyHook
    
    ApplyHook->>ApplyHook: Determine functions to hook
    
    loop For each function to hook
        ApplyHook->>RemoteHook: DetourCreateRemoteNative()
        RemoteHook->>Target: VirtualAllocEx (for trampoline)
        RemoteHook->>Target: Write jump instruction
    end
```

Sources: [InjectorCLI/RemoteHook.cpp:551-616]()

## Error Handling and Edge Cases

ScyllaHide includes robust error handling for various edge cases:

### Already Hooked Functions

The system detects if a function is already hooked and prevents double-hooking, which could lead to crashes. This is done by examining the first bytes of the target function:

```
x86: Check if first byte is 0xE9 (relative jump)
x64: Check if bytes are 0xFF 0x25 or 0x90 0xFF 0x25 (absolute jump, possibly with NOP prefix)
```

### Breakpoints in Syscall Stubs

Debuggers often place breakpoints in syscall stubs, which can interfere with hooking. ScyllaHide:

1. Identifies common breakpoint patterns (INT3, long INT3, UD2)
2. Restores the original instruction based on architecture conventions
3. Ensures the hook works correctly even if breakpoints were present

### WOW64 Special Handling

For WOW64 processes, special handling is required to intercept the transition from 32-bit to 64-bit code:

1. Locate the transition function in wow64cpu.dll
2. Replace it with a jump to ScyllaHide's hook function
3. Preserve the original transition path for cases where interception isn't needed

Sources: [InjectorCLI/RemoteHook.cpp:620-657](), [InjectorCLI/RemoteHook.cpp:87-111]()

## Technical Considerations

### Memory Protection Management

ScyllaHide carefully manages memory protection during the hooking process:

1. Changes memory protection to allow writing to code pages
2. Performs the hook installation
3. Restores the original memory protection

### Minimum Detour Lengths

The system calculates the minimum number of bytes needed for a detour:

| Architecture | Minimum Detour Length | Jump Instruction |
|--------------|------------------------|------------------|
| x86          | 5 bytes                | E9 XX XX XX XX  |
| x64          | 14 bytes               | FF 25 00 00 00 00 + 8-byte address |
| WOW64 Far    | 7 bytes                | EA XX XX XX XX 33 00 |

### Disassembly Dependency

ScyllaHide uses the distorm disassembly library to:

1. Determine instruction lengths
2. Find safe points to place hooks
3. Extract syscall indices and other parameters

Sources: [InjectorCLI/RemoteHook.cpp:762-782](), [InjectorCLI/RemoteHook.cpp:23-28]()

## Performance Considerations

Remote hooking operations are performance-sensitive because:

1. They modify code in a running process
2. They occur during critical debugging events
3. They must be reliable to prevent crashes

To optimize performance:

1. Hooks are only created when needed
2. Memory allocations are minimized
3. Instruction analysis is optimized using distorm

---

# Page: Debugger Plugins

# Debugger Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PluginGeneric/OptionsDialog.cpp](PluginGeneric/OptionsDialog.cpp)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp)
- [ScyllaHideIDAServer/idaserver.cpp](ScyllaHideIDAServer/idaserver.cpp)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp)
- [ScyllaHideOlly1Plugin/olly1patches.cpp](ScyllaHideOlly1Plugin/olly1patches.cpp)
- [ScyllaHideOlly1Plugin/olly1patches.h](ScyllaHideOlly1Plugin/olly1patches.h)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp](ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp)

</details>



## Purpose and Scope

This page documents the plugin architecture of ScyllaHide and how it integrates with various debugging platforms. ScyllaHide provides plugins for multiple popular debuggers, allowing them to leverage its anti-anti-debugging capabilities while maintaining a consistent user experience. For information about the core anti-debugging techniques implemented in ScyllaHide, see [Anti-Debugging Techniques](#4).

## Plugin Architecture Overview

ScyllaHide follows a modular architecture where debugger-specific plugins serve as bridges between various debugging platforms and the core ScyllaHide functionality.

```mermaid
graph TD
    subgraph "Debugger Plugins"
        OllyDbg1["ScyllaHideOlly1Plugin"]
        OllyDbg2["ScyllaHideOlly2Plugin"]
        IDAPlugin["ScyllaHideIDAProPlugin"]
        X64DBGPlugin["ScyllaHideX64DBGPlugin"]
        TEPlugin["ScyllaHideTEPlugin"]
        GenericPlugin["ScyllaHideGenericPlugin"]
    end
    
    subgraph "Core Components"
        Injector["Injection System"]
        HookLibrary["HookLibrary (Anti-Debugging)"]
        Settings["Settings System"]
    end
    
    subgraph "Debuggers"
        OllyDbg1_D["OllyDbg v1"]
        OllyDbg2_D["OllyDbg v2"]
        IDA_D["IDA Pro"]
        X64DBG_D["x64dbg"]
        TE_D["TitanEngine"]
        Custom_D["Custom Debuggers"]
    end
    
    OllyDbg1 --- OllyDbg1_D
    OllyDbg2 --- OllyDbg2_D
    IDAPlugin --- IDA_D
    X64DBGPlugin --- X64DBG_D
    TEPlugin --- TE_D
    GenericPlugin --- Custom_D
    
    OllyDbg1 --> Injector
    OllyDbg2 --> Injector
    IDAPlugin --> Injector
    X64DBGPlugin --> Injector
    TEPlugin --> Injector
    GenericPlugin --> Injector
    
    OllyDbg1 --> Settings
    OllyDbg2 --> Settings
    IDAPlugin --> Settings
    X64DBGPlugin --> Settings
    TEPlugin --> Settings
    GenericPlugin --> Settings
    
    Injector --> HookLibrary
```

Sources: 
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:1-100]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:1-50]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:1-50]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:1-50]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:1-50]()
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:1-50]()

## Common Plugin Components

Despite targeting different debuggers, all plugins share a common structure and functionality:

```mermaid
classDiagram
    class "DebuggerPlugin" {
        +Initialize()
        +HandleDebugEvent()
        +Reset()
        +Cleanup()
        +ShowOptions()
    }
    
    class "Common Components" {
        +g_settings: scl::Settings
        +g_log: scl::Logger
        +g_scyllaHideDllPath: std::wstring
        +g_hdd: HOOK_DLL_DATA
        +bHooked: bool
        +ProcessId: DWORD
    }
    
    class "Plugin-Specific Features" {
        +DebuggerCallbacks
        +DebuggerPatches
        +CustomUI
    }
    
    "DebuggerPlugin" --> "Common Components"
    "DebuggerPlugin" --> "Plugin-Specific Features"
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:35-52]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:31-45]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:38-52]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-62]()

### Shared Global Variables

All plugins define similar global variables to maintain state:

| Variable | Type | Purpose |
|----------|------|---------|
| `g_settings` | `scl::Settings` | Configuration settings for ScyllaHide |
| `g_log` | `scl::Logger` | Logging facility |
| `g_scyllaHideDllPath` | `std::wstring` | Path to the HookLibrary DLL |
| `g_scyllaHideIniPath` | `std::wstring` | Path to the settings INI file |
| `g_hdd` | `HOOK_DLL_DATA` | Data structure for hook configuration |
| `ProcessId` | `DWORD` | Currently debugged process ID |
| `bHooked` | `bool` | Flag indicating if the target is hooked |

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:35-52]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:31-45]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:38-52]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-62]()

## Plugin Initialization and DLL Entry Point

All plugins follow a similar initialization pattern in their DllMain function:

1. Store the DLL instance handle
2. Set up paths to the HookLibrary DLL and INI file
3. Initialize the logger
4. Load settings from the INI file

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Plugin as "ScyllaHide Plugin"
    participant Settings as "Settings System"
    participant Logger as "Logger"
    
    OS->>Plugin: DLL_PROCESS_ATTACH
    Plugin->>Plugin: Store hInstance
    Plugin->>Plugin: Get module path
    Plugin->>Plugin: Set DLL and INI paths
    Plugin->>Logger: Initialize logger
    Plugin->>Settings: Load settings from INI
    Plugin->>OS: Return TRUE
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:520-542]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:420-440]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:352-386]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:288-309]()

## Debugger-Specific Plugin Integration

Each plugin implements specific integration points required by its host debugger, forming a bridge between the debugger API and ScyllaHide's core functionality.

### Debug Event Handling

All plugins monitor debug events to detect the right moment to apply anti-anti-debugging techniques:

```mermaid
flowchart TD
    Start["Debug Event Received"] --> EventCheck{"Event Type?"}
    
    EventCheck -->|"CREATE_PROCESS_DEBUG_EVENT"| ProcessCreate["Initialize state\nStore ProcessId"]
    EventCheck -->|"LOAD_DLL_DEBUG_EVENT"| DllLoad["Inject into new DLL if already hooked"]
    EventCheck -->|"EXCEPTION_DEBUG_EVENT"| ExceptionCheck{"Exception Type?"}
    
    ExceptionCheck -->|"STATUS_BREAKPOINT"| Breakpoint{"Already Hooked?"}
    Breakpoint -->|"No"| Hook["Read NT API info\nPerform injection\nSet bHooked = true"]
    Breakpoint -->|"Yes"| Skip["Skip (already handled)"]
    
    ProcessCreate --> AntiAttachCheck{"Is Attach && killAntiAttach?"}
    AntiAttachCheck -->|"Yes"| ApplyAntiAttach["Apply AntiAntiAttach"]
    AntiAttachCheck -->|"No"| Skip2["Continue"]
    
    ProcessCreate --> End
    DllLoad --> End
    Skip --> End
    Hook --> End
    Skip2 --> End
    ApplyAntiAttach --> End
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:395-508]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:320-410]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:105-286]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:130-208]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:56-105]()

### Supported Debugger Plugins

#### OllyDbg v1 Plugin

The OllyDbg v1 plugin integrates through OllyDbg's plugin API, providing specialized features and fixes for OllyDbg v1:

```mermaid
graph TD
    subgraph "OllyDbg v1 Plugin API"
        ODBG_Init["_ODBG_Plugininit()"]
        ODBG_Data["_ODBG_Plugindata()"]
        ODBG_Menu["_ODBG_Pluginmenu()"]
        ODBG_Action["_ODBG_Pluginaction()"]
        ODBG_Loop["_ODBG_Pluginmainloop()"]
        ODBG_Close["_ODBG_Pluginclose()"]
        ODBG_Reset["_ODBG_Pluginreset()"]
    end
    
    subgraph "OllyDbg v1 Patches"
        PatchFixes["fixBadPEBugs()\nfixForegroundWindow()\nfixFPUBug()\nfixSprintfBug()\nfixNTSymbols()\nfixFaultyHandleOnExit()"]
        BreakPoints["hookOllyBreakpoints()"]
        EPOutside["patchEPOutsideCode()"]
        CtrlG["advcancedCtrlG()"]
    end
    
    ODBG_Init --> PatchFixes
    ODBG_Init --> LoadSettings["Load settings from INI"]
    ODBG_Loop --> HandleDebugEvent["Handle debug events\nInject ScyllaHide DLL"]
    ODBG_Menu --> SetupMenu["Set up ScyllaHide menu"]
    ODBG_Action --> HandleMenuAction["Handle menu selections"]
    ODBG_Reset --> ResetState["Reset injection state"]
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:202-256]()
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:270-300]()
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:304-391]()
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:395-508]()
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:512-518]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:37-93]()
- [ScyllaHideOlly1Plugin/olly1patches.h:11-35]()

#### OllyDbg v2 Plugin

The OllyDbg v2 plugin follows a similar pattern to v1, but uses OllyDbg v2's updated plugin API:

```mermaid
graph TD
    subgraph "OllyDbg v2 Plugin API"
        ODBG2_Query["ODBG2_Pluginquery()"]
        ODBG2_Init["ODBG2_Plugininit()"]
        ODBG2_Menu["ODBG2_Pluginmenu()"]
        ODBG2_Loop["ODBG2_Pluginmainloop()"]
        ODBG2_Reset["ODBG2_Pluginreset()"]
    end
    
    ODBG2_Query --> ValidateVersion["Validate OllyDbg version"]
    ODBG2_Init --> LoadSettings["Load settings from INI"]
    ODBG2_Init --> KillAntiAttach["Install anti-anti-attach hook if enabled"]
    ODBG2_Menu --> SetupMenu["Set up ScyllaHide menu and profiles"]
    ODBG2_Loop --> HandleDebugEvent["Handle debug events\nInject ScyllaHide DLL"]
    ODBG2_Reset --> ResetState["Reset injection state"]
```

Sources:
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:267-295]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:279-295]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:298-317]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:320-411]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:414-418]()

#### IDA Pro Plugin and Server

The IDA Pro plugin has a more complex architecture due to IDA's support for remote debugging:

```mermaid
graph TD
    subgraph "IDA Pro Plugin API"
        IDAP_init["IDAP_init()"]
        IDAP_run["IDAP_run()"]
        IDAP_term["IDAP_term()"]
        DebugLoop["debug_mainloop()"]
    end
    
    subgraph "IDA Server for Remote Debugging"
        ServerMain["main()"]
        HandleClient["handleClient()"]
        StartListen["startListen()"]
    end
    
    IDAP_init --> RegisterCallback["Register debug_mainloop callback"]
    IDAP_run --> ShowOptions["Show options dialog"]
    IDAP_term --> UnhookCallback["Unhook from notification point"]
    
    DebugLoop --> CheckRemote{"Is remote debugging?"}
    CheckRemote -->|"Yes"| ConnectServer["Connect to IDA Server"]
    CheckRemote -->|"No"| DirectInjection["Inject ScyllaHide directly"]
    
    ConnectServer --> SendEvent["Send debug event to server"]
    
    ServerMain --> SetupServer["Set up server"]
    ServerMain --> StartListen
    StartListen --> AcceptClient["Accept client connections"]
    AcceptClient --> HandleClient
    HandleClient --> ProcessCommand["Process commands from IDA plugin"]
    ProcessCommand --> InjectProcess["Inject into target process"]
```

Sources:
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:105-289]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:292-296]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:298-301]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:304-326]()
- [ScyllaHideIDAServer/idaserver.cpp:185-211]()
- [ScyllaHideIDAServer/idaserver.cpp:213-299]()
- [ScyllaHideIDAServer/idaserver.cpp:61-143]()

#### X64DBG Plugin

The x64dbg plugin utilizes x64dbg's callback-based plugin system:

```mermaid
graph TD
    subgraph "X64DBG Plugin API"
        pluginit["pluginit()"]
        plugsetup["plugsetup()"]
        cbMenuEntry["cbMenuEntry()"]
        cbDebugloop["cbDebugloop()"]
        cbReset["cbReset()"]
    end
    
    pluginit --> RegisterVersionInfo["Set plugin version info"]
    pluginit --> RegisterCallbacks["Register event callbacks"]
    
    plugsetup --> LoadSettings["Load settings from INI"]
    plugsetup --> SetupMenu["Set up ScyllaHide menu"]
    
    cbMenuEntry --> HandleMenuOptions["Handle menu selections"]
    cbMenuEntry --> HandleProfiles["Handle profile loading"]
    
    cbDebugloop --> HandleDebugEvents["Process debug events"]
    cbDebugloop --> InjectOnDebugEvent["Inject ScyllaHide on appropriate events"]
    
    cbReset --> ResetState["Reset plugin state"]
```

Sources:
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:217-229]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:231-286]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:81-128]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:130-208]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:210-215]()

#### TitanEngine Plugin

The TitanEngine plugin provides a simpler integration through TitanEngine's debugging callbacks:

```mermaid
graph TD
    subgraph "TitanEngine Plugin API"
        TitanRegister["TitanRegisterPlugin()"]
        TitanDebugCallback["TitanDebuggingCallBack()"]
    end
    
    TitanRegister --> RegisterPluginInfo["Register plugin name and version"]
    
    TitanDebugCallback --> CheckReason{"Check CallReason"}
    CheckReason -->|"UE_PLUGIN_CALL_REASON_EXCEPTION"| ProcessEvents["Process debug events"]
    ProcessEvents --> HandleCreateProcess["Handle process creation"]
    ProcessEvents --> HandleLoadDll["Handle DLL loading"]
    ProcessEvents --> HandleBreakpoint["Handle breakpoints"]
    HandleBreakpoint --> InjectScyllaHide["Inject ScyllaHide"]
```

Sources:
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:56-105]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:107-117]()

#### Generic Plugin

The Generic Plugin provides a simplified API for integration with custom debuggers:

```mermaid
graph TD
    subgraph "Generic Plugin API"
        ScyllaHideInit["ScyllaHideInit()"]
        ScyllaHideDebugLoop["ScyllaHideDebugLoop()"]
        ScyllaHideReset["ScyllaHideReset()"]
    end
    
    ScyllaHideInit --> SetupPaths["Set up paths to DLL and INI"]
    ScyllaHideInit --> InitLogger["Initialize logger"]
    ScyllaHideInit --> LoadSettings["Load settings"]
    
    ScyllaHideDebugLoop --> ProcessDebugEvent["Process debug event"]
    ProcessDebugEvent --> TrackProcessState["Track process state per PID"]
    ProcessDebugEvent --> HandleEvents["Handle debug events"]
    HandleEvents --> InjectIfNeeded["Inject ScyllaHide if needed"]
    
    ScyllaHideReset --> ClearState["Clear global state"]
```

Sources:
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:137-166]()
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:48-129]()
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:131-135]()

## Plugin User Interface and Settings Integration

All plugins provide a consistent user interface for configuring ScyllaHide options through the OptionsDialog component:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "ScyllaHide Plugin"
    participant OptionsDialog as "OptionsDlgProc"
    participant Settings as "g_settings"
    participant Injector as "Injection System"
    
    User->>Plugin: Select "Options" menu
    Plugin->>OptionsDialog: Create dialog (DialogBox/DialogBoxW)
    OptionsDialog->>Settings: Load current settings
    OptionsDialog->>OptionsDialog: Populate dialog controls
    
    User->>OptionsDialog: Configure options
    User->>OptionsDialog: Click "OK" or "Apply"
    
    OptionsDialog->>Settings: Update settings (SaveOptions)
    OptionsDialog->>Settings: Save to INI file
    
    alt Process is running
        OptionsDialog->>Injector: Re-inject with new settings
        Injector->>User: Show success message
    else No process running
        OptionsDialog->>User: Show "Please start target" message
    end
    
    OptionsDialog->>Plugin: Close dialog
```

Sources:
- [PluginGeneric/OptionsDialog.cpp:189-257]()
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:310-312]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:92-94]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:298-301]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:88-90]()

## Menu Integration

Each plugin adds its own menu entries to the host debugger's menu system:

| Plugin | Menu Items |
|--------|------------|
| OllyDbg v1 | Options, Load Profile, Inject DLL, Attach process, Detach process, About |
| OllyDbg v2 | Options, Load Profile, Inject DLL, Attach process, About |
| IDA Pro | (Alt-X hotkey to show options) |
| x64dbg | Options, Load Profile, Inject DLL, Attach process, About |
| TitanEngine | No UI (programmatic API only) |
| Generic | No UI (programmatic API only) |

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:270-301]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:221-249]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:328-350]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:240-255]()

## Plugin Workflow: Injection Sequence

The key functionality of all plugins is to inject the ScyllaHide DLL into the target process at the appropriate time:

```mermaid
sequenceDiagram
    participant Debugger
    participant Plugin as "ScyllaHide Plugin"
    participant Core as "Injector/Core Logic"
    participant Target as "Target Process"
    
    Debugger->>Plugin: Debug event (CREATE_PROCESS/EXCEPTION)
    
    alt First breakpoint or process creation
        Plugin->>Core: ReadNtApiInformation(&g_hdd)
        Plugin->>Plugin: bHooked = true
        Plugin->>Core: startInjection(ProcessId, &g_hdd, dllPath, true)
        Core->>Target: Inject ScyllaHide DLL
        Core->>Target: Configure hooks based on g_hdd
    else DLL load event and already hooked
        Plugin->>Core: startInjection(ProcessId, &g_hdd, dllPath, false)
        Core->>Target: Apply hooks to newly loaded DLL
    end
    
    Target->>Target: Install API hooks
    Plugin->>Debugger: Continue debugging
```

Sources:
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:489-494]()
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:398-404]()
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:207-209]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:196-199]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:90-92]()
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:116-118]()

## Additional Plugin Features

### OllyDbg Patches

The OllyDbg plugins include various fixes and enhancements for OllyDbg itself:

| Feature | Description |
|---------|-------------|
| `fixBadPEBugs` | Fixes issues in OllyDbg's PE handling |
| `fixForegroundWindow` | Resolves window focus issues |
| `fixX64Bug` | Fixes x64-related bugs in OllyDbg |
| `fixFPUBug` | Corrects floating-point handling issues |
| `fixSprintfBug` | Resolves sprintf-related crashes |
| `patchEPOutsideCode` | Allows breakpoints outside code section |
| `advcancedCtrlG` | Enhances the Goto Address dialog |
| `hookOllyBreakpoints` | Handles TLS callbacks and EP breakpoints |
| `fixNTSymbols` | Fixes NT symbols loading |
| `fixFaultyHandleOnExit` | Resolves handle errors on exit |

Sources:
- [ScyllaHideOlly1Plugin/olly1patches.cpp:37-93]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:96-105]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:108-117]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:120-132]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:134-151]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:196-205]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:313-348]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:208-224]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:664-682]()
- [ScyllaHideOlly1Plugin/olly1patches.cpp:684-693]()

### IDA Remote Debugging Support

The IDA Pro plugin includes specialized handling for remote debugging scenarios:

1. Client side (IDA Pro plugin):
   - Detects if remote debugging is active
   - Connects to ScyllaHide IDA Server
   - Forwards debugging events to the server

2. Server side (ScyllaHideIDAServer):
   - Runs on the remote machine
   - Receives commands from the IDA Pro plugin
   - Injects ScyllaHide into the target process on the remote machine

Sources:
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:132-198]()
- [ScyllaHideIDAServer/idaserver.cpp:213-299]()

## Summary

ScyllaHide's plugin architecture provides seamless integration with multiple debugging platforms while maintaining a consistent feature set across them. Each plugin adapts to its host debugger's specific API while leveraging the shared core functionality for anti-anti-debugging. The modular design allows for easy extension to support additional debuggers through either specialized plugins or the generic plugin interface.

The primary function of all plugins is to monitor debug events and inject the ScyllaHide DLL at the appropriate time, typically at the first breakpoint. After injection, the DLL establishes API hooks that hide the debugger from common anti-debugging techniques. The plugins also provide configuration interfaces that allow users to customize which anti-anti-debugging techniques are enabled.

---

# Page: OllyDbg v1 Plugin

# OllyDbg v1 Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj)
- [ScyllaHideOlly1Plugin/olly1patches.cpp](ScyllaHideOlly1Plugin/olly1patches.cpp)
- [ScyllaHideOlly1Plugin/olly1patches.h](ScyllaHideOlly1Plugin/olly1patches.h)
- [ScyllaHideOlly1Plugin/resource.h](ScyllaHideOlly1Plugin/resource.h)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj](ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj)

</details>



## Introduction

The OllyDbg v1 Plugin is a component of ScyllaHide that integrates anti-anti-debugging functionality into OllyDbg version 1. This plugin allows users to hide debugger presence from applications that employ anti-debugging techniques. The plugin follows the OllyDbg plugin API to seamlessly integrate with the debugger interface while providing ScyllaHide's core functionality.

For information about other debugger plugins, see the following pages:
- OllyDbg v2 Plugin [3.2]()
- IDA Pro Plugin and Server [3.3]()
- Other Plugins (x64dbg and TitanEngine) [3.4]()

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:201-256]()

## Plugin Architecture

The plugin follows OllyDbg's standard plugin API, implementing several required callback functions that allow it to integrate with the debugger.

### OllyDbg Plugin Interface Implementation

```mermaid
flowchart TD
    subgraph "OllyDbg v1 Plugin Interface"
        plugdata["_ODBG_Plugindata()
        Register plugin name"]
        pluginit["_ODBG_Plugininit()
        Initialize plugin"]
        plugclose["_ODBG_Pluginclose()
        Handle plugin termination"]
        plugmenu["_ODBG_Pluginmenu()
        Create menu entries"]
        plugaction["_ODBG_Pluginaction()
        Handle menu actions"]
        plugloop["_ODBG_Pluginmainloop()
        Process debug events"]
        plugreset["_ODBG_Pluginreset()
        Reset state for new targets"]
    end

    plugdata --> pluginit
    pluginit --> plugmenu
    plugmenu --> plugaction
    plugaction --> plugloop
    plugloop --> plugreset
    plugreset -.-> plugclose
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:202-518]()

The plugin implements all required OllyDbg plugin API functions:

| Function | Purpose |
|----------|---------|
| `_ODBG_Plugindata` | Registers the plugin with OllyDbg under the name "ScyllaHide" |
| `_ODBG_Plugininit` | Initializes the plugin, loads settings, and applies OllyDbg fixes |
| `_ODBG_Pluginclose` | Called when OllyDbg is closing to clean up |
| `_ODBG_Pluginmenu` | Defines menu entries and their placement in OllyDbg's menu system |
| `_ODBG_Pluginaction` | Handles user actions when menu items are selected |
| `_ODBG_Pluginmainloop` | Called during each debug loop pass to intercept debug events |
| `_ODBG_Pluginreset` | Resets variables when a new debugging target is started |

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:202-518]()

## Initialization and Setup

When OllyDbg loads the plugin, the initialization process sets up the environment for ScyllaHide to operate.

```mermaid
sequenceDiagram
    participant OllyDbg
    participant Plugin as ScyllaHideOlly1Plugin
    participant Settings as ScyllaHide Settings
    participant Patches as OllyDbg Patches

    OllyDbg->>Plugin: Load Plugin DLL
    Plugin->>Plugin: DllMain() - Initialize paths
    OllyDbg->>Plugin: _ODBG_Plugindata()
    Plugin->>OllyDbg: Return plugin name
    OllyDbg->>Plugin: _ODBG_Plugininit()
    Plugin->>Settings: Load settings from INI
    
    alt OllyFixBugs enabled
        Plugin->>Patches: fixBadPEBugs()
        Plugin->>Patches: fixForegroundWindow()
        Plugin->>Patches: fixFPUBug()
        Plugin->>Patches: fixSprintfBug()
        Plugin->>Patches: fixNTSymbols()
        Plugin->>Patches: fixFaultyHandleOnExit()
    end
    
    alt ollyX64Fix enabled && is Windows 64-bit
        Plugin->>Patches: fixX64Bug()
    end
    
    alt ollySkipEpOutsideCode enabled
        Plugin->>Patches: patchEPOutsideCode()
    end
    
    alt killAntiAttach enabled
        Plugin->>Plugin: InstallAntiAttachHook()
    end
    
    alt ollyAdvancedGoto enabled
        Plugin->>Patches: advcancedCtrlG()
    end
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:208-255](), [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:520-542]()

## OllyDbg Improvements and Fixes

The plugin improves OllyDbg v1's stability and capabilities by applying various patches to fix known bugs in the debugger. These fixes are applied during initialization if the corresponding options are enabled in the settings.

### OllyDbg Bug Fixes

| Fix | Description | Implementation |
|-----|-------------|----------------|
| Bad PE Bugs | Fixes issues with PE header parsing | [ScyllaHideOlly1Plugin/olly1patches.cpp:37-92]() |
| Foreground Window | Fixes focus issues with foreground windows | [ScyllaHideOlly1Plugin/olly1patches.cpp:96-105]() |
| FPU Bug | Fixes floating-point unit operation errors | [ScyllaHideOlly1Plugin/olly1patches.cpp:119-132]() |
| Sprintf Bug | Fixes a bug in string formatting | [ScyllaHideOlly1Plugin/olly1patches.cpp:134-192]() |
| NT Symbols | Fixes issues with loading NT symbols | [ScyllaHideOlly1Plugin/olly1patches.cpp:664-682]() |
| x64 Bug | Fixes single-step breaks on x64 systems | [ScyllaHideOlly1Plugin/olly1patches.cpp:107-117]() |
| EP Outside Code | Removes annoying message about EP outside of code | [ScyllaHideOlly1Plugin/olly1patches.cpp:196-205]() |
| Bad PE Image | Ignores bad PE image errors | [ScyllaHideOlly1Plugin/olly1patches.cpp:606-623]() |
| Faulty Handle | Fixes ERROR_ACCESS_DENIED with faulty handle | [ScyllaHideOlly1Plugin/olly1patches.cpp:684-693]() |

Sources: [ScyllaHideOlly1Plugin/olly1patches.cpp:11-36](), [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:220-245]()

### Enhanced Features

The plugin also adds several enhanced features to OllyDbg v1:

1. **Advanced Ctrl+G**: Improved Go-to address dialog with support for RVA and file offset addressing modes
2. **TLS Callback Detection**: Automatic detection and setting of breakpoints on TLS callbacks
3. **Advanced Infobar**: Enhanced information display about selected memory regions
4. **Compressed Code Handling**: Options to skip or analyze compressed code sections
5. **DLL Loading Control**: Options for controlling how OllyDbg handles DLL loading

Sources: [ScyllaHideOlly1Plugin/olly1patches.cpp:312-576](), [ScyllaHideOlly1Plugin/olly1patches.cpp:624-662]()

## Plugin User Interface

The plugin adds several menu entries to OllyDbg's main menu, allowing users to access ScyllaHide's functionality.

```mermaid
flowchart TD
    subgraph "ScyllaHide Menu Structure"
        MainMenu["ScyllaHide Main Menu"]
        
        Options["Options
        Configure anti-anti-debugging features"]
        
        Profiles["Load Profile
        Quick configuration loading"]
        
        InjectDLL["Inject DLL
        Inject custom DLL"]
        
        Attach["Attach process
        Attach to running process"]
        
        Detach["Detach process
        Detach from debugged process"]
        
        About["About
        Plugin information"]
    end
    
    MainMenu --> Options
    MainMenu --> Profiles
    MainMenu --> InjectDLL
    MainMenu --> Attach
    MainMenu --> Detach
    MainMenu --> About
    
    subgraph "Thread Menu"
        ThreadMenu["Thread Context Menu"]
        ResumeAll["Resume all Threads"]
        SuspendAll["Suspend all Threads"]
    end
    
    ThreadMenu --> ResumeAll
    ThreadMenu --> SuspendAll
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:270-301](), [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:304-391]()

### Menu Actions Handling

When the user selects a menu item, the corresponding action is handled in the `_ODBG_Pluginaction` function:

- **Options**: Opens the options dialog for configuring ScyllaHide features
- **Load Profile**: Loads a saved profile of anti-anti-debugging settings
- **Inject DLL**: Allows injecting a custom DLL into the debugged process
- **Attach process**: Opens a dialog to attach to a running process
- **Detach process**: Detaches from the currently debugged process
- **Thread operations**: Allows resuming or suspending all threads

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:304-391]()

## Debug Event Handling

The plugin intercepts debug events to apply its anti-anti-debugging techniques at the appropriate times. This happens in the `_ODBG_Pluginmainloop` function, which is called for every debug loop pass.

```mermaid
flowchart TD
    subgraph "Debug Event Handling"
        MainLoop["_ODBG_Pluginmainloop()"]
        
        CheckPEB{"Fix PEB\nHeap Flags?"}
        NtdllEvent{"Is NTDLL\nloading?"}
        StartFix["StartFixBeingDebugged\n(with NTDLL check)"]
        
        DebugEvent{"Debug\nEvent Type"}
        
        CreateProcess["Handle CREATE_PROCESS_DEBUG_EVENT
        - Set up hook data
        - Apply anti-anti-attach if needed
        - Hook Olly procedures"]
        
        LoadDLL["Handle LOAD_DLL_DEBUG_EVENT
        - Mark system DLLs on x64
        - Re-apply hooks"]
        
        Exception["Handle EXCEPTION_DEBUG_EVENT
        - Inject on first breakpoint
        - Handle special exceptions"]
    end
    
    MainLoop --> CheckPEB
    
    CheckPEB -- "Yes" --> NtdllEvent
    NtdllEvent -- "Yes" --> StartFix
    
    MainLoop --> DebugEvent
    
    DebugEvent -- "CREATE_PROCESS" --> CreateProcess
    DebugEvent -- "LOAD_DLL" --> LoadDLL
    DebugEvent -- "EXCEPTION" --> Exception
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:395-508]()

Key debug events handled:

1. **CREATE_PROCESS_DEBUG_EVENT**: Sets up initial hook data and configures exception handling
2. **LOAD_DLL_DEBUG_EVENT**: Applies hooks each time a new DLL is loaded
3. **EXCEPTION_DEBUG_EVENT**: Injects ScyllaHide's hook library on first breakpoint

The plugin also specifically watches for the loading of NTDLL.DLL to apply PEB-related fixes at the right time.

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:395-508]()

## Code and Window Hooks

The plugin hooks into various OllyDbg mechanisms to extend and modify its behavior.

### Breakpoint Handling

ScyllaHide hooks OllyDbg's breakpoint handling system to implement features such as:

1. Automatic removal of entry point breakpoints
2. Detection and setting of breakpoints on TLS callbacks

```mermaid
sequenceDiagram
    participant OllyDbg
    participant Hook as Hook Function
    participant TLS as TLS Callback Detection
    participant EP as EP Breakpoint Handler

    OllyDbg->>Hook: Call breakpoint handler
    
    alt ollyRemoveEpBreak enabled
        Hook->>EP: Create thread to remove EP break
        EP->>OllyDbg: _Deletebreakpoints(epaddr)
    end
    
    alt ollyBreakOnTls enabled
        Hook->>TLS: ReadTlsAndSetBreakpoints()
        TLS->>TLS: Parse PE headers
        TLS->>TLS: Find TLS callbacks
        TLS->>OllyDbg: _Tempbreakpoint() for each callback
        TLS->>OllyDbg: _Insertname() to label callbacks
    end
    
    Hook->>OllyDbg: Return to original code
```

Sources: [ScyllaHideOlly1Plugin/olly1patches.cpp:208-310]()

### Window Procedure Hooks

The plugin hooks OllyDbg's window procedures to add functionality such as:

1. Enhanced information display in the status bar
2. Keyboard shortcuts for memory editing (DELETE and INSERT keys)

This is done by calling `SetWindowLong` to replace the window procedures of OllyDbg's dump and disassembly windows.

Sources: [ScyllaHideOlly1Plugin/olly1patches.cpp:694-806]()

## Initialization and Integration with ScyllaHide Core

The plugin initializes all necessary data structures and coordinates with ScyllaHide's core components.

```mermaid
flowchart TD
    subgraph "OllyDbg Plugin Integration"
        DllMain["DllMain()
        Initialize paths and callbacks"]
        Settings["g_settings
        Configuration data"]
        Logging["g_log
        Logging system"]
        HookData["g_hdd
        Hook DLL Data"]
        
        Menu["_ODBG_Pluginmenu()
        Create menu structure"]
        
        StartInject["startInjection()
        Inject hook library"]
        
        InjectionCore["InjectorCLI
        DLL injection system"]
        
        HookLibrary["Hook Library
        Anti-Anti-Debugging implementation"]
    end
    
    DllMain --> Settings
    DllMain --> Logging
    
    Menu --> StartInject
    
    StartInject --> InjectionCore
    InjectionCore --> HookLibrary
    
    HookData --> StartInject
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:520-542](), [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:34-58]()

## Process Handling and Debugging Flow

The plugin implements special handling for attaching to and detaching from processes.

### Process Attachment

The plugin provides a custom Attach Process dialog that allows users to select running processes by their PID (in hex or decimal) or by examining their executable path and window title.

When attaching to a process, if the Kill Anti-Attach option is enabled, the plugin applies anti-anti-attach techniques to bypass protections against debugger attachment.

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:69-79](), [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:437-452]()

### Process Detachment

The plugin implements a safe detach process that:

1. Removes all existing breakpoints
2. Handles exceptions properly before detaching
3. Continues execution of the target process
4. Disables process termination on debugger exit

This allows the target application to continue running normally after the debugger detaches.

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:157-199](), [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:336-337]()

## Summary

The OllyDbg v1 Plugin is a comprehensive extension for OllyDbg that integrates ScyllaHide's anti-anti-debugging capabilities. It not only adds hiding features but also improves OllyDbg's stability and usability through various fixes and enhancements. The plugin follows OllyDbg's plugin API to provide a seamless integration experience.

Key features include:
- Integration with ScyllaHide's core anti-anti-debugging functionality
- Multiple fixes for known OllyDbg bugs and limitations
- Enhanced navigation and information display
- Profile-based configuration management
- Support for TLS callback detection
- Safe process attachment and detachment

By using this plugin, OllyDbg v1 users can effectively analyze and debug applications that employ anti-debugging techniques.

---

# Page: OllyDbg v2 Plugin

# OllyDbg v2 Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters)
- [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters](ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters](ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters)

</details>



## Purpose and Scope

This document details the OllyDbg v2 plugin component of ScyllaHide, which enables anti-anti-debugging capabilities specifically for OllyDbg version 2. The plugin integrates ScyllaHide's core hiding functionality into OllyDbg's debugging environment, allowing users to bypass anti-debugging measures in target applications. For information about other debugger plugins, see [OllyDbg v1 Plugin](#3.1) or [IDA Pro Plugin and Server](#3.3).

## Architecture Overview

The OllyDbg v2 plugin follows a similar structure to other ScyllaHide plugins while implementing the specific plugin API required by OllyDbg v2. It mediates between OllyDbg and ScyllaHide's core components to inject the hiding functionality at the appropriate times during the debugging process.

```mermaid
graph TD
    subgraph "OllyDbg v2 Environment"
        OllyDbg2["OllyDbg v2"]
    end

    subgraph "ScyllaHide OllyDbg v2 Plugin"
        PluginAPI["Plugin API Implementation
        ODBG2_Pluginquery
        ODBG2_Plugininit
        ODBG2_Pluginmenu
        ODBG2_Pluginmainloop
        ODBG2_Pluginreset"]
        
        MenuHandlers["Menu Handlers
        Moptions
        Mprofiles
        MinjectDll
        MattachProcess
        Mthreads
        Mabout"]
        
        EventHandling["Debug Event Handling"]
    end

    subgraph "ScyllaHide Core Components"
        InjectorSystem["Injection System"]
        HookLibrary["HookLibrary"]
        Settings["Settings Manager"]
    end

    OllyDbg2 <--> PluginAPI
    PluginAPI --> MenuHandlers
    PluginAPI --> EventHandling
    EventHandling --> InjectorSystem
    MenuHandlers --> Settings
    MenuHandlers --> InjectorSystem
    InjectorSystem --> HookLibrary
```

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:267-419]()

## Plugin Integration with OllyDbg v2

The plugin integrates with OllyDbg v2 through the standard OllyDbg plugin API. It implements several required functions that OllyDbg calls at specific times during execution:

| Function | Purpose |
|----------|---------|
| `ODBG2_Pluginquery` | Registers the plugin with OllyDbg and provides basic information |
| `ODBG2_Plugininit` | Initializes the plugin when OllyDbg starts |
| `ODBG2_Pluginmenu` | Provides menu structure for the plugin |
| `ODBG2_Pluginmainloop` | Called during each debug loop iteration to handle debug events |
| `ODBG2_Pluginreset` | Called when debugging session is reset or terminated |

The plugin initialization sequence loads settings from the configuration file, displays information in the OllyDbg log, and sets up the custom window title if specified in the settings.

```mermaid
sequenceDiagram
    participant OllyDbg as "OllyDbg v2"
    participant Plugin as "ScyllaHide Plugin"
    participant Settings as "Settings Manager"
    
    OllyDbg->>Plugin: ODBG2_Pluginquery
    Plugin-->>OllyDbg: Return PLUGIN_VERSION
    
    OllyDbg->>Plugin: ODBG2_Plugininit
    Plugin->>Settings: Load settings from INI
    Plugin->>OllyDbg: Add information to log
    Plugin->>OllyDbg: Set custom window title
    
    OllyDbg->>Plugin: ODBG2_Pluginmenu
    Plugin-->>OllyDbg: Return menu structure
    
    loop Debug Loop
        OllyDbg->>Plugin: ODBG2_Pluginmainloop
        Plugin->>Plugin: Process debug events
    end
    
    OllyDbg->>Plugin: ODBG2_Pluginreset
    Plugin->>Plugin: Reset internal state
```

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:267-295](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:298-317](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:320-411](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:414-418]()

## User Interface and Menu Structure

The OllyDbg v2 plugin provides a custom menu in the debugger interface with several options:

1. **Options** - Opens a dialog to configure ScyllaHide settings
2. **Load Profile** - Displays a submenu of available profiles
3. **Inject DLL** - Allows injecting a custom DLL into the debugged process
4. **Attach process** - Opens a dialog to attach to a process
5. **About** - Displays information about ScyllaHide

Additionally, a contextual menu is added to the Threads window with options to suspend or resume all threads:

1. **Resume all Threads** - Resumes execution of all threads
2. **Suspend all Threads** - Suspends execution of all threads

```mermaid
graph LR
    subgraph "Main Menu"
        Options["Options"]
        LoadProfile["Load Profile"]
        InjectDLL["Inject DLL"]
        AttachProcess["Attach Process"]
        About["About"]
    end
    
    subgraph "Thread Menu"
        ResumeThreads["Resume all Threads"]
        SuspendThreads["Suspend all Threads"]
    end
    
    subgraph "Dialogs"
        OptionsDialog["Options Dialog"]
        AttachDialog["Attach Dialog"]
        AboutBox["About Box"]
    end
    
    Options --> OptionsDialog
    LoadProfile --> Profiles["Profile List (Dynamic)"]
    InjectDLL --> FileDialog["File Selection Dialog"]
    AttachProcess --> AttachDialog
    About --> AboutBox
```

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:85-219](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:221-264]()

## Menu Handlers

Each menu item has a corresponding handler function that is called when the user selects the option:

| Menu Item | Handler Function | Purpose |
|-----------|------------------|---------|
| Options | `Moptions` | Displays the options dialog |
| Load Profile | `Mprofiles` | Loads a specific profile and applies it |
| Inject DLL | `MinjectDll` | Allows user to select and inject a DLL |
| Attach Process | `MattachProcess` | Opens the process attach dialog |
| Thread Operations | `Mthreads` | Resumes or suspends all threads |
| About | `Mabout` | Shows information about ScyllaHide |

The menu handlers follow OllyDbg's plugin API pattern, where each handler receives a mode parameter that indicates whether OllyDbg is asking if the menu item should be visible/enabled (`MENU_VERIFY`) or if the user has selected the item (`MENU_EXECUTE`).

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:85-219]()

## Debug Event Handling

The `ODBG2_Pluginmainloop` function processes debug events from OllyDbg. The plugin responds to several key events:

1. **Process Creation** - Sets up exception handling and starts the injection process
2. **DLL Loading** - Re-applies hooks if needed when new DLLs are loaded
3. **Breakpoints** - Initiates the injection when the first breakpoint is hit
4. **PEB Modifications** - Applies special fixes for the Process Environment Block

```mermaid
sequenceDiagram
    participant OllyDbg as "OllyDbg v2"
    participant Plugin as "ScyllaHide Plugin"
    participant Injector as "Injection System"
    participant Target as "Target Process"
    
    OllyDbg->>Plugin: ODBG2_Pluginmainloop(debugEvent)
    
    alt Process Creation Event
        Plugin->>Plugin: Set ProcessId
        Plugin->>Plugin: Reset bHooked flag
        Plugin->>Plugin: Setup exception handling
        
        alt Anti-Anti-Attach Enabled
            Plugin->>Target: Apply Anti-Anti-Attach
        end
        
        Plugin->>OllyDbg: Set custom window title
        
    else DLL Loading Event
        alt Already Hooked
            Plugin->>Injector: Re-apply injection
        end
        
    else Breakpoint Exception
        alt Not Hooked Yet
            Plugin->>Plugin: Read NT API information
            Plugin->>Injector: Start injection
            Plugin->>Plugin: Set bHooked = true
        end
    end
```

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:320-411]()

## Injection Process Flow

The injection process is triggered at specific points during debugging:

1. **First breakpoint** - When the first system breakpoint is hit in the target process
2. **After loading profile** - When the user selects a profile from the menu
3. **On DLL load** - To re-apply hooks when new DLLs are loaded in the target process

The plugin uses the `startInjection` function from the ScyllaHide core to inject the HookLibrary DLL into the target process, which then applies the selected anti-anti-debugging measures.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Plugin as "ScyllaHide Plugin"
    participant Settings as "Settings Manager"
    participant Injector as "Injection System"
    participant HookLib as "HookLibrary"
    participant Target as "Target Process"
    
    alt First Breakpoint Trigger
        Target->>Plugin: STATUS_BREAKPOINT
        Plugin->>Plugin: Read NT API information
        Plugin->>Injector: startInjection(ProcessId, hookData, dllPath, true)
    end
    
    alt Profile Selection Trigger
        User->>Plugin: Select profile from menu
        Plugin->>Settings: Set active profile
        Plugin->>Injector: startInjection(ProcessId, hookData, dllPath, true)
    end
    
    alt DLL Load Trigger
        Target->>Plugin: LOAD_DLL_DEBUG_EVENT
        Plugin->>Injector: startInjection(ProcessId, hookData, dllPath, false)
    end
    
    Injector->>Target: Inject HookLibrary DLL
    Injector->>Target: Configure hook settings
    HookLib->>Target: Apply API hooks
```

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:320-411](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:98-125]()

## Profile Management

The plugin supports loading and applying different configuration profiles. Profiles contain predefined settings for which anti-anti-debugging techniques should be enabled. The profile system works as follows:

1. Profiles are stored in the ScyllaHide INI file
2. Available profiles are displayed in the "Load Profile" submenu
3. When a profile is selected, settings are loaded and applied to the current debugging session
4. The currently active profile is marked with a checkmark in the menu

The profile menu is dynamically built when OllyDbg starts based on the profiles found in the configuration file.

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:98-125](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:298-317]()

## Special Features and Fixes

### PEB Modifications

The plugin includes special handling for Process Environment Block (PEB) modifications, which is a common area that anti-debugging techniques check:

```
if (g_settings.opts().fixPebHeapFlags)
{
    if (specialPebFix)
    {
        StartFixBeingDebugged(ProcessId, false);
        specialPebFix = false;
    }

    if (debugevent->u.LoadDll.lpBaseOfDll == hNtdllModule)
    {
        StartFixBeingDebugged(ProcessId, true);
        specialPebFix = true;
    }
}
```

This code applies special fixes to the PEB when ntdll.dll is loaded to hide debugging-related flags.

### Exception Handling

The plugin can intercept and handle various exceptions that might be used for anti-debugging purposes, such as:

- OutputDebugString exceptions (debug prints)
- RIP (Vectored Exception Handling) exceptions
- Illegal instruction exceptions
- Invalid lock sequence exceptions
- Non-continuable exceptions
- Guard page violations

This is implemented by hooking into OllyDbg's debug loop when debugging starts.

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:326-339](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:343-362]()

## Compatibility Notes

The plugin is specifically designed for OllyDbg version 2.01 and may not work with other versions:

```
if (*pCheck == OLLY201_Attachtoactiveprocess_CHECKVALUE)
{
    int result = _Attachtoactiveprocess((int)dwPID);
    if (result == 0)
    {
        Setstatus(STAT_ATTACHING);
    }
    else
    {
        //Olly displays an error message
    }
}
else
{
    MessageBoxW(hwollymain, L"Your Olly Version is not supported! Please use version 201 http://www.ollydbg.de/odbg201.zip", L"ERROR", MB_ICONERROR);
}
```

This code checks that the user is running the supported version of OllyDbg before attaching to a process.

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:59-83]()

## Global State and Configuration

The plugin maintains several global variables to track its state:

| Variable | Type | Purpose |
|----------|------|---------|
| `g_settings` | `scl::Settings` | Stores configuration settings |
| `g_log` | `scl::Logger` | Manages logging |
| `g_scyllaHideDllPath` | `std::wstring` | Path to the HookLibrary DLL |
| `g_scyllaHideIniPath` | `std::wstring` | Path to the configuration file |
| `g_hdd` | `HOOK_DLL_DATA` | Configuration data for hooks |
| `ProcessId` | `DWORD` | ID of the currently debugged process |
| `bHooked` | `bool` | Flag indicating if hooks are applied |

These variables are initialized when the plugin DLL is loaded and updated throughout the debugging session.

Sources: [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:31-44](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.cpp:420-440]()

---

# Page: IDA Pro Plugin and Server

# IDA Pro Plugin and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/distorm/distorm.vcxproj](3rdparty/distorm/distorm.vcxproj)
- [PluginGeneric/OptionsDialog.cpp](PluginGeneric/OptionsDialog.cpp)
- [Scylla/Scylla.vcxproj](Scylla/Scylla.vcxproj)
- [Scylla/Scylla.vcxproj.filters](Scylla/Scylla.vcxproj.filters)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj)
- [ScyllaHideIDAProPlugin/resource.h](ScyllaHideIDAProPlugin/resource.h)
- [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj](ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj)
- [ScyllaHideIDAServer/idaserver.cpp](ScyllaHideIDAServer/idaserver.cpp)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc)
- [ScyllaHideOlly2Plugin/resource.h](ScyllaHideOlly2Plugin/resource.h)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp](ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc)
- [ScyllaHideX64DBGPlugin/resource.h](ScyllaHideX64DBGPlugin/resource.h)

</details>



The IDA Pro Plugin and Server components of ScyllaHide provide anti-anti-debugging capabilities for IDA Pro debugging sessions. This page explains how these components work together to hide debugger presence, with particular emphasis on the remote debugging scenario where the IDA Server plays a crucial role.

For information about other debugger plugins, see [OllyDbg v1 Plugin](#3.1), [OllyDbg v2 Plugin](#3.2), and [Other Plugins (x64dbg and TitanEngine)](#3.4).

## Architecture Overview

ScyllaHide's IDA Pro implementation consists of two main components:

1. **IDA Pro Plugin** - A plugin that integrates with IDA Pro's debugger interface
2. **IDA Server** - A standalone executable that handles injection for remote debugging sessions

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Local Machine"
        IDAPlugin["ScyllaHideIDAProPlugin.plw"]
        IDAProDebugger["IDA Pro Debugger"]
        Settings["scylla_hide.ini"]
    end
    
    subgraph "Remote/Target Machine"
        IDAServer["ScyllaHideIDAServerx64.exe"]
        Process["Target Process"]
        HookDll["HookLibrary DLL"]
    end
    
    IDAPlugin --> IDAProDebugger
    IDAPlugin --> Settings
    IDAProDebugger -- "Remote Debug" --> IDAServer
    IDAPlugin -- "TCP Connection" --> IDAServer
    IDAServer -- "Injects" --> HookDll
    HookDll -- "Hooks APIs" --> Process
    
    style IDAPlugin fill:#f9f9f9,stroke:#333,stroke-width:1px
    style IDAServer fill:#f9f9f9,stroke:#333,stroke-width:1px
    style HookDll fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Process fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:35-130](), [ScyllaHideIDAServer/idaserver.cpp:12-40]()

## Plugin Implementation

The IDA Pro plugin is implemented as a standard IDA Pro plugin DLL with the extension `.plw` (for 32-bit) or `.p64` (for 64-bit). It integrates with IDA Pro's debugger by hooking into debug notifications and handling debug events.

### Plugin Structure

```mermaid
classDiagram
    class plugin_t {
        int version
        int flags
        init()
        term()
        run()
        char *comment
        char *help
        char *name
        char *hotkey
    }
    
    class ScyllaHidePlugin {
        HOOK_DLL_DATA g_hdd
        scl::Settings g_settings
        DWORD ProcessId
        bool bHooked
        IDAP_init()
        IDAP_term()
        IDAP_run()
        debug_mainloop()
        DllMain()
    }
    
    plugin_t <|-- ScyllaHidePlugin
```

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:290-350]()

### Initialization Process

When the plugin is loaded, its DllMain function initializes paths and settings:

1. Obtains the path to the plugin DLL
2. Constructs paths to the hook library DLL and settings file
3. Sets up logging
4. Loads settings from the INI file
5. Sets debug privileges

Then, `IDAP_init` is called when IDA initializes the plugin:

1. Checks if the target is a PE executable
2. Hooks into IDA's debug notification system
3. Displays initialization message

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:304-326](), [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:352-386]()

### Debug Event Handling

The plugin primarily operates by intercepting debug events through the `debug_mainloop` function. This function is registered as a callback for IDA's debug events and handles various debug notifications:

```mermaid
sequenceDiagram
    participant IDA as IDA Pro
    participant Plugin as ScyllaHideIDAProPlugin
    participant Server as IDAServer
    participant Target as Target Process
    
    IDA->>Plugin: debug_process_start
    alt Remote Debugging
        Plugin->>Plugin: Auto start server if needed
        Plugin->>Server: Connect and send event
        Server->>Target: Inject HookLibrary
    else Local Debugging
        Plugin->>Target: Direct injection
    end
    
    IDA->>Plugin: debug_process_exit
    alt Remote Debugging
        Plugin->>Server: Send exit event
        Plugin->>Server: Close connection
    end
    
    IDA->>Plugin: debug_library_load
    alt Remote Debugging
        Plugin->>Server: Send library load event
    else Local Debugging
        Plugin->>Target: Re-inject if necessary
    end
```

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:105-289]()

### Key Debug Events

1. **Process Start** (`dbg_process_start`):
   - Sets up initial state (ProcessId, bHooked)
   - Checks if debugger is remote
   - For remote debugging, connects to server
   - For local debugging, injects hook library directly

2. **Process Exit** (`dbg_process_exit`):
   - Cleans up (closes server connection, resets state)

3. **Library Load** (`dbg_library_load`):
   - Re-injects the hook library if necessary

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:114-253]()

### Remote Debugging Detection and Server Handling

The plugin detects if IDA is performing remote debugging by checking `dbg->is_remote()`. For remote debugging, it:

1. Extracts the host from IDA's process options
2. Optionally auto-starts the server if configured
3. Connects to the server using the configured port
4. Sends debug events to the server

If configured to automatically start the server, the plugin:
1. Verifies the server executable exists
2. Checks if a server instance is already running
3. Launches the server with the configured port
4. Logs the result of the server startup

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:132-198]()

## IDA Server Implementation

The IDA Server is a standalone executable that runs on the target machine (where the debuggee will execute) and handles injection requests from the IDA Pro plugin.

### Server Startup and Connection Handling

```mermaid
flowchart TD
    A["main()"] --> B["Parse Arguments"]
    B --> C["Set Debug Privileges"]
    C --> D["startListen()"]
    D --> E["Create Socket"]
    E --> F["Bind to Port"]
    F --> G["Listen for Connections"]
    G --> H{"Accept Connection?"}
    H -- Yes --> I["handleClient()"]
    I --> J["Process Commands"]
    J --> H
    H -- No --> K["Clean up and Exit"]
```

Sources: [ScyllaHideIDAServer/idaserver.cpp:338-370](), [ScyllaHideIDAServer/idaserver.cpp:61-143]()

### Command Processing

The server processes commands sent by the plugin through the `handleClient` function:

1. Receives an `IDA_SERVER_EXCHANGE` structure from the client
2. Maps plugin settings to hook library settings
3. Handles specific notification codes:
   - `dbg_process_start`: Injects hook library into the target process
   - `dbg_process_exit`: Terminates the connection
   - `dbg_library_load`: Re-injects hook library if necessary
   - `inject_dll`: Injects a custom DLL specified by the plugin

Sources: [ScyllaHideIDAServer/idaserver.cpp:213-299]()

### Settings Mapping

The server maps settings received from the plugin to the hook library configuration through the `MapSettings` function:

```cpp
void MapSettings()
{
    g_settings.opts().dllUnload = idaExchange.UnloadDllAfterInjection;
    g_settings.opts().dllNormal = idaExchange.DllInjectNormal;
    g_settings.opts().dllStealth = idaExchange.DllInjectStealth;
    // ... many more settings mapped ...
}
```

Sources: [ScyllaHideIDAServer/idaserver.cpp:145-183]()

### Bitness Compatibility Checks

The server performs compatibility checks to ensure the server's bitness matches the target process:

```mermaid
flowchart TD
    A["DoSomeBitCheck()"] --> B{"Is Windows 64-bit?"}
    B -- Yes --> C["Open Target Process"]
    B -- No --> G["Continue"]
    C --> D{"Is 64-bit server?"}
    D -- Yes --> E{"Is target 32-bit?"}
    D -- No --> F{"Is target 64-bit?"}
    E -- Yes --> H["ERROR: 64-bit server with 32-bit target"]
    F -- Yes --> I["ERROR: 32-bit server with 64-bit target"]
    E -- No --> G
    F -- No --> G
    G --> J["Continue with injection"]
```

Sources: [ScyllaHideIDAServer/idaserver.cpp:185-211]()

## Communication Protocol

The plugin and server communicate using a TCP socket connection with a simple protocol based on exchanging structured data.

### Data Exchange Structure

Communication is based on the `IDA_SERVER_EXCHANGE` structure, which contains:

- Notification code (debug event type)
- Process ID
- Various configuration flags
- Result code

Sources: [ScyllaHideIDAServer/IdaServerExchange.h]()

### Communication Flow

```mermaid
sequenceDiagram
    participant Plugin as ScyllaHideIDAProPlugin
    participant Server as IDAServer
    
    Plugin->>Server: Connect to server
    activate Server
    
    Note over Plugin,Server: For each debug event
    
    Plugin->>Server: Send IDA_SERVER_EXCHANGE with event info
    Server->>Server: Process command (inject DLL etc.)
    Server->>Plugin: Return IDA_SERVER_EXCHANGE with result
    
    Note over Plugin,Server: On debug end
    
    Plugin->>Server: Send exit notification
    Plugin->>Server: Close connection
    deactivate Server
```

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:132-198](), [ScyllaHideIDAServer/idaserver.cpp:213-299]()

## Configuration Options

### Plugin Configuration

The IDA Pro plugin supports these specific IDA-related settings:

| Setting | Description |
|---------|-------------|
| `idaServerPort` | Port number for connecting to the IDA Server |
| `idaAutoStartServer` | Automatically start the IDA Server on the remote machine |

These settings are configured through the Options dialog, accessible by pressing Alt-X or through the plugin menu.

Sources: [PluginGeneric/OptionsDialog.cpp:173-180](), [PluginGeneric/OptionsDialog.cpp:252-253]()

### Starting the Server Manually

The IDA Server can be started manually on the remote machine by running:

```
ScyllaHideIDAServerx64.exe [port_number]
```

By default, it uses port 1337 if no port is specified.

Sources: [ScyllaHideIDAServer/idaserver.cpp:354-360]()

## Injection Process

Whether performed locally or through the server, the injection process follows these steps:

1. Verify the hook library DLL exists
2. Open the target process
3. Suspend the process
4. Map the DLL into the process memory
5. Apply PEB patches
6. Configure hook settings
7. Resume the process

The hook library then installs API hooks to hide the debugger from detection.

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:201-209](), [ScyllaHideIDAServer/idaserver.cpp:249-250]()

### Remote Debugging Workflow

For remote debugging sessions, the complete workflow is:

1. User starts IDA Pro and begins remote debugging
2. ScyllaHide plugin detects remote debugging
3. Plugin connects to the IDA Server (auto-starting it if configured)
4. On process start, plugin sends event to server
5. Server injects hook library into the target process
6. Debug session continues with anti-debugging protections

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:132-198]()

## Compilation and Build

The IDA Pro plugin and server are built as separate components:

- **ScyllaHideIDAProPlugin.plw** (32-bit) or **.p64** (64-bit): The plugin loaded by IDA Pro
- **ScyllaHideIDAServerx86.exe** and **ScyllaHideIDAServerx64.exe**: The server components for 32-bit and 64-bit targets

The project files define the build configurations and output names for these components.

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj:58-62](), [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj:95-107]()

---

# Page: Other Plugins (x64dbg and TitanEngine)

# Other Plugins (x64dbg and TitanEngine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HookLibrary/HookLibrary.vcxproj](HookLibrary/HookLibrary.vcxproj)
- [InjectorCLI/InjectorCLI.vcxproj](InjectorCLI/InjectorCLI.vcxproj)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj](ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj)

</details>



This page documents the x64dbg and TitanEngine plugins for ScyllaHide, explaining their architecture, integration points, and usage. These plugins extend ScyllaHide's anti-anti-debugging capabilities to two additional debugging platforms beyond those covered in [OllyDbg v1 Plugin](#3.1), [OllyDbg v2 Plugin](#3.2), and [IDA Pro Plugin and Server](#3.3).

## Overview

The x64dbg and TitanEngine plugins implement ScyllaHide's functionality for their respective debugging platforms. Both plugins follow the general ScyllaHide architecture pattern, where the plugin DLL serves as a bridge between the debugger interface and the core ScyllaHide components (Hook Library and Injection System).

```mermaid
graph TD
    subgraph "ScyllaHide System"
        HookLibrary["HookLibrary
        (Anti-Debugging Techniques)"]
        InjectorCLI["InjectorCLI
        (Injection System)"]
    end
    
    subgraph "X64DBG Integration"
        X64Plugin["ScyllaHideX64DBGPlugin
        (.dp32/.dp64)"]
        X64PluginInit["pluginit()"]
        X64PluginSetup["plugsetup()"]
        X64PluginMenu["Menu Structure"]
        X64PluginCallbacks["Debug Event Callbacks"]
    end

    subgraph "TitanEngine Integration"
        TEPlugin["ScyllaHideTEPlugin
        (.dll)"]
        TEStartup["DllMain()"]
        TEExport["CreateScyllaHide()"]
        TEHooks["TitanEngine API Hooks"]
    end
    
    X64Plugin --> X64PluginInit
    X64Plugin --> X64PluginSetup
    X64Plugin --> X64PluginMenu
    X64Plugin --> X64PluginCallbacks
    
    TEPlugin --> TEStartup
    TEPlugin --> TEExport
    TEPlugin --> TEHooks
    
    X64PluginCallbacks --> InjectorCLI
    TEHooks --> InjectorCLI
    
    InjectorCLI --> HookLibrary
```

Sources: 
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:1-185]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:1-161]()

## x64dbg Plugin

The x64dbg plugin integrates ScyllaHide directly into the x64dbg debugging environment, providing a seamless experience with full UI integration.

### Plugin Structure

The x64dbg plugin is built as a debugging plugin (.dp32/.dp64 extension) for x64dbg's plugin system. It leverages the x64dbg plugin API to register itself, add menu options, and hook into debugging events.

```mermaid
graph TD
    subgraph "Main Plugin Components"
        PLUGEXPORT["Plugin Export Functions
        - pluginit
        - plugstop
        - plugsetup"]
        
        MenuCallback["Menu Callback Functions"]
        
        DebugCallbacks["Debug Event Callbacks
        - CBCREATEPROCESS
        - CBSYSTEMBREAKPOINT
        - CBATTACH"]
        
        AttachDialog["AttachDialog
        (Process Selection)"]
        
        OptionsDialog["OptionsDialog
        (ScyllaHide Configuration)"]
    end
    
    PLUGEXPORT --> MenuCallback
    PLUGEXPORT --> DebugCallbacks
    MenuCallback --> AttachDialog
    MenuCallback --> OptionsDialog
    
    DebugCallbacks --> Injector["Injector"]
    AttachDialog --> Injector
    
    Injector --> ApplyHooking["ApplyHooking"]
    Injector --> RemoteHook["RemoteHook"]
    Injector --> DynamicMapping["DynamicMapping"]
```

Sources: 
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:153-162]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:163-171]()

### Integration with x64dbg

The x64dbg plugin follows the standard x64dbg plugin architecture, with support for both 32-bit and 64-bit debugging:

| Aspect | Details |
|--------|---------|
| File Extension | .dp32 (32-bit) / .dp64 (64-bit) |
| Init Function | `pluginit` - Registers callbacks and initializes the plugin |
| Setup Function | `plugsetup` - Creates the plugin menu structure |
| Debug Callbacks | Hooks into process creation and attach events to inject ScyllaHide |
| Menu Integration | Adds a "ScyllaHide" menu to the x64dbg plugins menu |
| Configuration | Implemented through the shared Options Dialog component |

The plugin hooks into x64dbg's debugging events to automatically inject the ScyllaHide hook library when a debugging session starts, either through process creation or process attachment.

### Platform Support

The x64dbg plugin supports both 32-bit and 64-bit debugging targets, with separate builds for each platform:

| Platform | Target File | Preprocessor Definitions |
|----------|-------------|--------------------------|
| 32-bit (x86) | ScyllaHideX64DBGPlugin.dp32 | X64DBG, WIN32 |
| 64-bit (x64) | ScyllaHideX64DBGPlugin.dp64 | X64DBG |

Sources:
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:95-107]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:111-112]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:122-123]()

## TitanEngine Plugin

The TitanEngine plugin integrates ScyllaHide with the TitanEngine debugging engine, which forms the core of several debugging tools including x64dbg and TitanHide.

### Plugin Structure

Unlike the x64dbg plugin, the TitanEngine plugin is a standard DLL with exported functions for use by debugging tools built on top of TitanEngine.

```mermaid
graph TD
    subgraph "TitanEngine Plugin Components"
        DllMain["DllMain
        (Initialization)"]
        
        CreateScyllaHide["CreateScyllaHide
        (Exported Function)"]
        
        DestroyScyllaHide["DestroyScyllaHide
        (Exported Function)"]
        
        TitanEngineInjector["Injector Integration"]
    end
    
    DllMain --> Settings["Settings Initialization"]
    
    CreateScyllaHide --> TitanEngineInjector
    TitanEngineInjector --> ApplyHooking["ApplyHooking"]
    TitanEngineInjector --> RemoteHook["RemoteHook"]
    TitanEngineInjector --> DynamicMapping["DynamicMapping"]
```

Sources:
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:143-149]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:152-156]()

### Integration with TitanEngine

The TitanEngine plugin is simpler than the other plugins because it doesn't require a complex UI integration. It exposes a minimal API for TitanEngine-based debuggers to utilize ScyllaHide features:

| Component | Purpose |
|-----------|---------|
| CreateScyllaHide | Export function that initializes ScyllaHide for a debugged process |
| DestroyScyllaHide | Export function to clean up ScyllaHide resources |
| Injector Integration | Uses the shared injector code to apply ScyllaHide's hooks |

### Platform Support

Like the x64dbg plugin, the TitanEngine plugin supports both 32-bit and 64-bit targets:

| Platform | Target File | Target Name Suffix |
|----------|-------------|-------------------|
| 32-bit (x86) | ScyllaHideTEPlugin.dll | x86 |
| 64-bit (x64) | ScyllaHideTEPlugin.dll | x64 |

Sources:
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:95-96]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:99-100]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:103-104]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:108-109]()

## Common Components and Shared Code

Both plugins share a significant amount of common code, leveraging the modular architecture of ScyllaHide. These shared components include:

### Injection and Hooking Infrastructure

```mermaid
graph TD
    subgraph "Shared Components"
        Injector["Injector
        (Process Injection Logic)"]
        
        ApplyHooking["ApplyHooking
        (Hook Configuration)"]
        
        DynamicMapping["DynamicMapping
        (DLL Mapping)"]
        
        RemoteHook["RemoteHook
        (Remote Thread Hook)"]
        
        VersionPatch["VersionPatch
        (OS Version Detection)"]
    end
    
    Injector --> ApplyHooking
    Injector --> DynamicMapping
    Injector --> RemoteHook
    
    ApplyHooking --> FillHookData["FillHookDllData()"]
    ApplyHooking --> GetNtApiAddress["GetNtApiAddress()"]
    
    DynamicMapping --> MapModuleToProcess["MapModuleToProcess()"]
    DynamicMapping --> MapSectionToProcess["MapSectionToProcess()"]
    
    RemoteHook --> CopyMemory["CopyMemory()"]
    RemoteHook --> WriteJumper["WriteJumper()"]
    
    VersionPatch --> GetOsVersion["GetOsVersion()"]
```

Sources:
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:154-161]()
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:164-170]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:144-148]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:152-156]()

| Component | Description |
|-----------|-------------|
| Injector | Handles the process of injecting ScyllaHide's hook library into the target process |
| ApplyHooking | Configures which hooks should be active based on user settings |
| DynamicMapping | Maps the hook library DLL into the target process's memory space |
| RemoteHook | Creates and manages the remote hooks in the target process |
| VersionPatch | Detects the OS version to apply platform-specific workarounds |

Both plugins use these components in a similar way, with the main difference being how they're triggered (via x64dbg plugin events or TitanEngine API calls).

### UI Components

The x64dbg plugin includes UI components for configuration that aren't present in the TitanEngine plugin:

| Component | Purpose | Used By |
|-----------|---------|---------|
| OptionsDialog | Configures which anti-anti-debugging techniques to use | x64dbg Plugin |
| AttachDialog | Process selection for direct attach functionality | x64dbg Plugin |

The TitanEngine plugin doesn't include these UI components as it's designed to be used programmatically by the hosting debugger rather than through a direct user interface.

Sources:
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:157-159]()

## Usage and Installation

### x64dbg Plugin

1. Place the appropriate plugin file in the x64dbg plugins directory:
   - `ScyllaHideX64DBGPlugin.dp32` in the `release\x32\plugins` folder (for 32-bit debugging)
   - `ScyllaHideX64DBGPlugin.dp64` in the `release\x64\plugins` folder (for 64-bit debugging)

2. Start x64dbg. The plugin will automatically register itself and add a "ScyllaHide" entry to the plugins menu.

3. Configure ScyllaHide through the options dialog accessed via the plugins menu.

4. When you start debugging a process (either by launching or attaching), ScyllaHide will automatically inject its hook library and apply the configured anti-anti-debugging techniques.

### TitanEngine Plugin

Since TitanEngine is a debugging engine rather than a standalone debugger, the TitanEngine plugin is typically used by other debuggers built on top of TitanEngine:

1. Place the TitanEngine plugin DLL in the appropriate location for your debugger:
   - `ScyllaHideTEPluginx86.dll` for 32-bit debugging
   - `ScyllaHideTEPluginx64.dll` for 64-bit debugging

2. The hosting debugger must explicitly call the exported `CreateScyllaHide` function to initialize ScyllaHide for a debugging session.

3. After the debugging session, the hosting debugger should call `DestroyScyllaHide` to clean up resources.

## Differences from Other Debugger Plugins

While the x64dbg and TitanEngine plugins share the same core functionality as the OllyDbg and IDA Pro plugins, there are some key differences:

1. **Plugin Format**: Each debugger uses a different plugin format:
   - x64dbg: .dp32/.dp64 files
   - TitanEngine: Standard DLL with exports
   - OllyDbg: Plugin DLL with specific exports
   - IDA Pro: Plugin module with IDA-specific exports

2. **Integration API**: Each plugin must conform to the host debugger's API:
   - x64dbg uses the `pluginit` and `plugsetup` functions
   - TitanEngine exposes `CreateScyllaHide` and `DestroyScyllaHide`
   - OllyDbg uses `ODBG_Plugininit` or `ODBG2_Plugininit`
   - IDA Pro uses `IDAP_init` and other IDA-specific functions

3. **Event Handling**: Each plugin hooks into different debugging events specific to the host debugger's architecture

Sources:
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.vcxproj:95-108]()
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:95-109]()

## References

For more information about related components, see:
- [Core Components](#2) - Details on the core ScyllaHide functionality used by these plugins
- [Hook Library](#2.1) - Information about the anti-debugging techniques implemented in the hook library
- [Injection System](#2.2) - Documentation on the DLL injection mechanism

---

# Page: Anti-Debugging Techniques

# Anti-Debugging Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/ntdll/ntdll.h](3rdparty/ntdll/ntdll.h)
- [Documentation/ScyllaHideDocumentation.tex](Documentation/ScyllaHideDocumentation.tex)
- [HookLibrary/DllMain.cpp](HookLibrary/DllMain.cpp)
- [HookLibrary/Export.def](HookLibrary/Export.def)
- [HookLibrary/HookHelper.cpp](HookLibrary/HookHelper.cpp)
- [HookLibrary/HookHelper.h](HookLibrary/HookHelper.h)
- [HookLibrary/HookMain.h](HookLibrary/HookMain.h)
- [HookLibrary/HookedFunctions.cpp](HookLibrary/HookedFunctions.cpp)
- [HookLibrary/HookedFunctions.h](HookLibrary/HookedFunctions.h)
- [InjectorCLI/RemoteHook.cpp](InjectorCLI/RemoteHook.cpp)
- [InjectorCLI/RemoteHook.h](InjectorCLI/RemoteHook.h)
- [LICENSE](LICENSE)
- [Scylla/NtApiShim.h](Scylla/NtApiShim.h)
- [Scylla/Peb.cpp](Scylla/Peb.cpp)
- [Scylla/Peb.h](Scylla/Peb.h)
- [ScyllaHide.sln](ScyllaHide.sln)
- [ScyllaTest/main.cpp](ScyllaTest/main.cpp)
- [changelog.txt](changelog.txt)

</details>



## Introduction

This document provides a comprehensive overview of the anti-debugging techniques implemented in ScyllaHide, an open-source anti-anti-debugging library. ScyllaHide counters a wide range of methods that malware and protected software use to detect the presence of debuggers. For specific implementation details about PEB modification, see [PEB Modification](#4.1). For information about the different API hooking methods used, see [API Hooking Methods](#4.2). For additional protection techniques like thread hiding and timing manipulation, see [Additional Protection Techniques](#4.3).

## Anti-Debugging Overview

Anti-debugging techniques are methods that software developers use to detect when their programs are being analyzed in a debugger. Malware authors and software protectors commonly implement these techniques to make reverse engineering difficult. ScyllaHide's purpose is to bypass these detection mechanisms by hooking relevant Windows API functions and modifying critical data structures.

```mermaid
flowchart TD
    subgraph "ScyllaHide Anti-Anti-Debugging System"
        HookLibrary["HookLibrary (Core Engine)"]
        
        subgraph "Countermeasure Categories"
            PEB["PEB Modification"]
            APIHook["API Hooking"]
            Debug["Debug Objects"]
            Timing["Timing Functions"]
            UserInterface["UI & Window Detection"]
            ThreadContext["Thread Context & Exceptions"]
            Other["Other Techniques"]
        end
        
        HookLibrary --> PEB & APIHook & Debug & Timing & UserInterface & ThreadContext & Other
    end
    
    subgraph "Protected Software"
        Detection["Anti-Debug Detection"]
        Detection --> |"Uses"| Techniques
        
        subgraph "Techniques"
            PEBChecks["PEB Flag Checks"]
            APIDetection["API Detection Calls"]
            DebugObjects["Debug Object Detection"]
            TimingChecks["Timing Anomaly Checks"]
            UIDetection["Debugger Window Detection"]
            ExceptionHandling["Exception-Based Detection"]
            MiscTechniques["Miscellaneous Techniques"]
        end
    end
    
    PEB -.->|"Counters"| PEBChecks
    APIHook -.->|"Counters"| APIDetection
    Debug -.->|"Counters"| DebugObjects
    Timing -.->|"Counters"| TimingChecks
    UserInterface -.->|"Counters"| UIDetection
    ThreadContext -.->|"Counters"| ExceptionHandling
    Other -.->|"Counters"| MiscTechniques
```

Sources: [HookLibrary/HookedFunctions.cpp](). [HookLibrary/HookHelper.cpp](). [Documentation/ScyllaHideDocumentation.tex:117-129]().

## PEB-Based Detection Countermeasures

The Process Environment Block (PEB) contains several fields that can reveal the presence of a debugger. ScyllaHide modifies these fields to hide debugger traces:

1. **BeingDebugged Flag**: Set to 0 to hide debugger presence from `IsDebuggerPresent` calls
2. **NtGlobalFlag**: Removes debug-specific flags that indicate a process was started under a debugger
3. **Heap Flags**: Modifies heap flags that reveal debugging artifacts
4. **Startup Info**: Adjusts process startup information that might reveal debugger presence
5. **OS Build Number**: Patches the OS build number to prevent detection through version-specific checks

```mermaid
classDiagram
    class PEB {
        +BYTE BeingDebugged
        +DWORD NtGlobalFlag
        +PVOID ProcessHeap
        +DWORD NumberOfHeaps
        +PVOID ProcessHeaps
        +RTL_USER_PROCESS_PARAMETERS* ProcessParameters
        +WORD OSBuildNumber
    }
    
    class RTL_USER_PROCESS_PARAMETERS {
        +ULONG Flags
    }
    
    class HeapStructure {
        +DWORD Flags
        +DWORD ForceFlags
    }
    
    PEB --> RTL_USER_PROCESS_PARAMETERS : Contains
    PEB --> HeapStructure : Points to via ProcessHeap and ProcessHeaps
    
    class ScyllaHidePEBPatches {
        +PatchBeingDebugged()
        +PatchNtGlobalFlag()
        +PatchHeapFlags()
        +PatchProcessParameters()
        +PatchOsBuildNumber()
    }
    
    ScyllaHidePEBPatches ..> PEB : Modifies
    ScyllaHidePEBPatches ..> RTL_USER_PROCESS_PARAMETERS : Modifies
    ScyllaHidePEBPatches ..> HeapStructure : Modifies
```

Sources: [ScyllaTest/main.cpp:135-233](). [HookLibrary/HookMain.h:31-35](). [Scylla/Peb.cpp:6-159]().

## Native API Hooking

ScyllaHide hooks numerous native Windows API functions to intercept and modify their behavior. These functions are commonly used by anti-debugging code to detect debuggers.

### Process and Thread Information Functions

| API Function | Anti-Debug Use | ScyllaHide's Countermeasure |
|--------------|----------------|------------------------------|
| NtSetInformationThread | Hide threads from debugger | Intercepts and skips ThreadHideFromDebugger requests |
| NtQueryInformationProcess | Query debug port, debug flags, etc. | Returns fake values indicating no debugger |
| NtSetInformationProcess | Set critical process flags | Emulates the behavior without real system effects |
| NtQuerySystemInformation | Query system-wide debug info | Modifies returned information to hide debugger |
| NtCreateThreadEx | Create hidden threads | Removes THREAD_CREATE_FLAGS_HIDE_FROM_DEBUGGER flag |

### Debug Objects and Handle Management

| API Function | Anti-Debug Use | ScyllaHide's Countermeasure |
|--------------|----------------|------------------------------|
| NtQueryObject | Enumerate debug objects | Filters out debug objects from results |
| NtClose | Trigger exception with invalid handle | Validates handles before closing |
| NtDuplicateObject | Trigger exception with protected handles | Prevents STATUS_HANDLE_NOT_CLOSABLE exceptions |

Sources: [HookLibrary/HookedFunctions.cpp:36-386](). [HookLibrary/HookedFunctions.h:33-47]().

## Debug Register and Exception Handling

ScyllaHide protects hardware breakpoints (debug registers) from detection and manipulation by hooking relevant functions:

```mermaid
flowchart LR
    subgraph "Hardware Breakpoint Protection System"
        NtGetContextThread["HookedNtGetContextThread"]
        NtSetContextThread["HookedNtSetContextThread"]
        KiUserExceptionDispatcher["HookedKiUserExceptionDispatcher"]
        NtContinue["HookedNtContinue"]
        ArrayDebugRegister["ArrayDebugRegister (Storage)"]
        
        KiUserExceptionDispatcher -->|"Saves DR registers"| ArrayDebugRegister
        NtGetContextThread -->|"Filters DR registers"| ArrayDebugRegister
        NtSetContextThread -->|"Filters DR requests"| ArrayDebugRegister
        NtContinue -->|"Restores DR registers"| ArrayDebugRegister
    end
```

When a debugger sets hardware breakpoints, the values are stored in special debug registers (DR0-DR7). Malware can detect these through several methods:

1. Reading thread context via `NtGetContextThread`
2. Clearing breakpoints via `NtSetContextThread`
3. Examining exceptions via `KiUserExceptionDispatcher`

ScyllaHide intercepts these operations to hide the presence of hardware breakpoints:
- Removes DR register values from context structures
- Saves and restores hardware breakpoints during exceptions
- Properly handles context manipulation attempts

Sources: [HookLibrary/HookedFunctions.cpp:423-570](). [HookLibrary/HookHelper.cpp:483-526]().

## Timing Function Protection

Timing-based anti-debugging relies on the fact that execution under a debugger is slower. ScyllaHide counters this by providing consistent time values:

| Function | Hook Implementation | Protection Method |
|----------|-------------------|-------------------|
| GetTickCount | HookedGetTickCount | Returns incrementing counter instead of real time |
| GetTickCount64 | HookedGetTickCount64 | 64-bit version of the same protection |
| GetLocalTime | HookedGetLocalTime | Returns manipulated system time |
| GetSystemTime | HookedGetSystemTime | Returns manipulated system time |
| NtQuerySystemTime | HookedNtQuerySystemTime | Low-level version of system time protection |
| NtQueryPerformanceCounter | HookedNtQueryPerformanceCounter | Provides consistent high-precision timing values |

When these functions are called, ScyllaHide returns time values that increment in a predictable manner rather than returning the actual system time, which would reveal debugger-induced delays.

Sources: [HookLibrary/HookedFunctions.cpp:670-819](). [HookLibrary/HookedFunctions.h:54-59](). [HookLibrary/HookHelper.cpp:530-597]().

## User Interface and Window Detection Countermeasures

Many anti-debugging techniques look for debugger windows or attempt to block user input. ScyllaHide counters these methods:

```mermaid
flowchart TD
    subgraph "Window and UI Detection Protection"
        NtUserBlockInput["HookedNtUserBlockInput"]
        NtUserFindWindowEx["HookedNtUserFindWindowEx"]
        NtUserBuildHwndList["HookedNtUserBuildHwndList"]
        NtUserQueryWindow["HookedNtUserQueryWindow"]
        NtUserGetForegroundWindow["HookedNtUserGetForegroundWindow"]
        
        WindowNameChecks["IsWindowNameBad"]
        ClassNameChecks["IsWindowClassNameBad"] 
        ProcessIdChecks["IsProcessIdProtected"]
        
        NtUserFindWindowEx --> WindowNameChecks & ClassNameChecks & ProcessIdChecks
        NtUserBuildHwndList --> |"FilterHwndList"| WindowNameChecks & ClassNameChecks
        NtUserQueryWindow --> ProcessIdChecks
        NtUserGetForegroundWindow --> WindowNameChecks & ClassNameChecks
    end
```

ScyllaHide implements several techniques:

1. **Window Name and Class Filtering**: Hides windows with names/classes matching debugger patterns (e.g., "OLLYDBG", "x64dbg")
2. **Prevent Input Blocking**: Intercepts `NtUserBlockInput` to prevent malware from blocking user input
3. **Window Enumeration Filtering**: Filters results from window enumeration functions to hide debugger windows
4. **Process Window Association**: Modifies process/window associations to prevent debugger detection

ScyllaHide maintains lists of known debugger window names, class names, and processes to filter from results:
- `BadWindowTextList` includes entries like "OLLYDBG", "disassembly", "x64dbg"
- `BadWindowClassList` includes entries like "OLLYDBG", "WinDbgFrameClass", "idawindow"
- `BadProcessnameList` includes entries like "ollydbg.exe", "ida.exe", "x64dbg.exe"

Sources: [HookLibrary/HookHelper.cpp:8-76](). [HookLibrary/HookHelper.cpp:102-154](). [HookLibrary/HookedFunctions.cpp:826-960]().

## Debug Port and Object Protection

ScyllaHide protects against several advanced detection techniques that examine debug ports and debug objects:

### Debug Port and Debug Object Protection

```mermaid
flowchart TD
    subgraph "Debug Object and Port Protection"
        NtQIP["HookedNtQueryInformationProcess"]
        NtQSI["HookedNtQuerySystemInformation"]
        NtQO["HookedNtQueryObject"]
        
        ProcessDebugPort["ProcessDebugPort check"]
        ProcessDebugObjectHandle["ProcessDebugObjectHandle check"]
        ProcessDebugFlags["ProcessDebugFlags check"]
        SystemKernelDebuggerInformation["SystemKernelDebuggerInformation check"]
        ObjectTypesInformation["ObjectTypesInformation check"]
        
        NtQIP --> ProcessDebugPort & ProcessDebugObjectHandle & ProcessDebugFlags
        NtQSI --> SystemKernelDebuggerInformation 
        NtQO --> ObjectTypesInformation
        
        ProcessDebugPort -->|"Return NULL handle"| Protection
        ProcessDebugObjectHandle -->|"Return STATUS_PORT_NOT_SET"| Protection
        ProcessDebugFlags -->|"Return PROCESS_DEBUG_INHERIT"| Protection
        SystemKernelDebuggerInformation -->|"Set KernelDebuggerNotPresent=TRUE"| Protection
        ObjectTypesInformation -->|"Filter DebugObject references"| Protection
        
        Protection["ScyllaHide Protection System"]
    end
```

ScyllaHide handles these debug object queries by:

1. **Debug Port Information**: Returns NULL when `ProcessDebugPort` information is requested
2. **Debug Object Handles**: Returns STATUS_PORT_NOT_SET when `ProcessDebugObjectHandle` information is requested
3. **Debug Flags**: Modifies `ProcessDebugFlags` results to show PROCESS_DEBUG_INHERIT when appropriate
4. **Debug Object Enumeration**: Filters DebugObject instances from `NtQueryObject` results
5. **Kernel Debugger Information**: Modifies SystemKernelDebuggerInformation to show no debugger

Sources: [HookLibrary/HookedFunctions.cpp:199-296](). [HookLibrary/HookedFunctions.cpp:388-415](). [ScyllaTest/main.cpp:297-343]().

## Object Type and Handle Manipulation

ScyllaHide protects against methods that enumerate system handles or object types to find debugger artifacts:

1. **Object Type Filtering**: Modifies results from `NtQueryObject` to hide debug-related object types
2. **Handle Information Filtering**: Filters out debug, process, and thread handles from system-wide handle queries
3. **Invalid Handle Protection**: Validates handles before operations to prevent exception-based detection

To implement these protections, ScyllaHide uses several techniques:

- Intercepts `NtQueryObject` with `ObjectTypesInformation` and `ObjectTypeInformation` classes
- Maintains information about "bad" object types (debug objects, protected processes, etc.)
- Filters handle lists in `NtQuerySystemInformation` when called with `SystemHandleInformation`
- Safely handles potentially invalid handles in `NtClose` to prevent debugger detection

Sources: [HookLibrary/HookedFunctions.cpp:388-415](). [HookLibrary/HookedFunctions.cpp:621-641](). [HookLibrary/HookedFunctions.cpp:994-1036](). [HookLibrary/HookHelper.cpp:156-224]().

## Thread Creation and Manipulation

Protected software may attempt to create hidden threads or manipulate existing threads to detect debuggers. ScyllaHide counters these techniques:

| Function | Anti-Debug Use | ScyllaHide's Countermeasure |
|----------|----------------|------------------------------|
| NtCreateThread | Create threads in protected processes | Prevents thread creation in current process |
| NtCreateThreadEx | Create hidden threads | Removes THREAD_CREATE_FLAGS_HIDE_FROM_DEBUGGER flag |
| NtSetInformationThread | Hide threads from debugger | Blocks ThreadHideFromDebugger requests |

Additionally, ScyllaHide provides options to:
- Completely prevent thread creation (useful against some protectors like Execryptor)
- Properly handle thread context to protect hardware breakpoints

Sources: [HookLibrary/HookedFunctions.cpp:36-47](). [HookLibrary/HookedFunctions.cpp:963-992](). [changelog.txt:58-62]().

## Parent Process and System Information Manipulation

ScyllaHide modifies information about process relationships and system configuration:

1. **Parent Process ID Spoofing**: Makes the debugged process appear to be a child of Explorer.exe
2. **Process IO Counters**: Modifies OtherOperationCount to prevent detection
3. **System Process List Filtering**: Filters debug-related processes from system process lists
4. **Handle Table Filtering**: Removes debugger-related handles from process handle tables

```mermaid
flowchart TD
    subgraph "Process and System Information Protection"
        NPIP["HookedNtQueryInformationProcess"]
        NPSI["HookedNtQuerySystemInformation"]
        
        PBI["ProcessBasicInformation"]
        IoCounters["ProcessIoCounters"]
        SPI["SystemProcessInformation"]
        
        NPIP --> PBI & IoCounters
        NPSI --> SPI
        
        PBI -->|"FakeParentProcessId"| Explorer["Explorer.exe ProcessId"]
        IoCounters -->|"ModifyOtherOperationCount"| Counter["Value = 1"]
        SPI -->|"FilterProcess"| FilteredProcesses["Hide Debugger Processes"]
        SPI -->|"FakeCurrentParentProcessId"| Explorer
        SPI -->|"FakeCurrentOtherOperationCount"| Counter
    end
```

These techniques help prevent protected software from detecting the debugging environment by:
- Making the process appear to be started normally by Explorer instead of by a debugger
- Hiding anomalies in IO operation counts that would occur during debugging
- Removing debugger-related processes from system-wide process listings

Sources: [HookLibrary/HookedFunctions.cpp:48-147](). [HookLibrary/HookedFunctions.cpp:285-292](). [HookLibrary/HookedFunctions.cpp:994-1036](). [HookLibrary/HookHelper.cpp:412-464]().

## Instrumentation Callback Protection

Newer versions of Windows allow processes to register instrumentation callbacks, which can be used to detect debuggers or hooks. ScyllaHide addresses this by:

1. Installing its own instrumentation callback to prevent applications from using this feature
2. Intercepting and filtering `NtSetInformationProcess` calls with the `ProcessInstrumentationCallback` class
3. Handling platform-specific variations between x86, x64, and WOW64 processes

Sources: [HookLibrary/HookedFunctions.cpp:163-197](). [HookLibrary/HookHelper.cpp:270-333]().

## Implementation Details

The core of ScyllaHide's anti-debugging functionality is implemented in the HookLibrary component. The primary data structure is the `HOOK_DLL_DATA` structure which contains:

1. Configuration flags for each anti-debugging technique
2. Function pointers for original (unhooked) Windows API functions
3. Storage for original bytes that were overwritten by hooks
4. Metadata needed for hook management

When ScyllaHide is injected into a process, it:

1. Initializes the `HOOK_DLL_DATA` structure
2. Applies PEB patches
3. Places hooks on relevant API functions
4. Configures special handlers for timing and exception functions

The hook placement is done using a trampoline technique where the original function's beginning is overwritten with a jump to ScyllaHide's hook function. The hook function then handles the anti-debugging logic before either returning a modified result or calling the original function.

Sources: [HookLibrary/HookMain.h:28-177](). [InjectorCLI/RemoteHook.cpp:43-617](). [HookLibrary/HookedFunctions.cpp:5-7]().

## Testing and Verification

ScyllaHide includes a testing application that verifies its anti-debugging techniques are working correctly. The ScyllaTest application attempts to detect debuggers using multiple techniques and reports whether ScyllaHide successfully countered them.

The test checks:
- PEB BeingDebugged flag
- PEB NtGlobalFlag
- Heap Flags
- IsDebuggerPresent & CheckRemoteDebuggerPresent
- OutputDebugString behavior
- NtQueryInformationProcess for ProcessDebugPort
- NtQuerySystemInformation for SystemKernelDebuggerInformation
- NtClose behavior with invalid handles
- OtherOperationCount manipulation
- And many other anti-debugging techniques

Sources: [ScyllaTest/main.cpp:8-14](). [ScyllaTest/main.cpp:135-436]().

---

# Page: PEB Modification

# PEB Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/ntdll/ntdll.h](3rdparty/ntdll/ntdll.h)
- [ConfigCollection/scylla_hide.ini](ConfigCollection/scylla_hide.ini)
- [HookLibrary/DllMain.cpp](HookLibrary/DllMain.cpp)
- [HookLibrary/Export.def](HookLibrary/Export.def)
- [HookLibrary/HookHelper.cpp](HookLibrary/HookHelper.cpp)
- [HookLibrary/HookHelper.h](HookLibrary/HookHelper.h)
- [HookLibrary/HookMain.h](HookLibrary/HookMain.h)
- [HookLibrary/HookedFunctions.cpp](HookLibrary/HookedFunctions.cpp)
- [HookLibrary/HookedFunctions.h](HookLibrary/HookedFunctions.h)
- [InjectorCLI/RemoteHook.cpp](InjectorCLI/RemoteHook.cpp)
- [InjectorCLI/RemoteHook.h](InjectorCLI/RemoteHook.h)
- [Scylla/NtApiShim.h](Scylla/NtApiShim.h)
- [Scylla/Peb.cpp](Scylla/Peb.cpp)
- [Scylla/Peb.h](Scylla/Peb.h)
- [Scylla/Settings.cpp](Scylla/Settings.cpp)
- [Scylla/Settings.h](Scylla/Settings.h)
- [ScyllaHide.sln](ScyllaHide.sln)
- [ScyllaHideIDAProPlugin/IdaServerClient.cpp](ScyllaHideIDAProPlugin/IdaServerClient.cpp)
- [ScyllaHideIDAProPlugin/IdaServerClient.h](ScyllaHideIDAProPlugin/IdaServerClient.h)
- [ScyllaHideIDAServer/IdaServerExchange.h](ScyllaHideIDAServer/IdaServerExchange.h)
- [ScyllaHideIDAServer/idaserver.h](ScyllaHideIDAServer/idaserver.h)
- [ScyllaTest/main.cpp](ScyllaTest/main.cpp)

</details>



## Overview

The Process Environment Block (PEB) is a key Windows internal data structure that contains information about a running process. Many anti-debugging techniques check specific fields in the PEB to detect the presence of a debugger. ScyllaHide modifies these fields to hide the debugger from the target program, making it a core anti-anti-debugging technique.

This page documents how ScyllaHide identifies and modifies the PEB structure to bypass common anti-debugging checks. For information about other anti-debugging techniques implemented in ScyllaHide, see [API Hooking Methods](#4.2) and [Additional Protection Techniques](#4.3).

## PEB Structure and Anti-Debugging Checks

The PEB contains several fields that can reveal the presence of a debugger. Programs with anti-debugging measures typically check some or all of these fields:

```mermaid
classDiagram
    class "PEB Structure" {
        BYTE BeingDebugged
        DWORD NtGlobalFlag
        PVOID ProcessHeap
        RTL_USER_PROCESS_PARAMETERS* ProcessParameters
        USHORT OSBuildNumber
        ...
    }
    
    class "ProcessHeap" {
        DWORD Flags
        DWORD ForceFlags
        ...
    }
    
    class "RTL_USER_PROCESS_PARAMETERS" {
        ULONG Flags
        UNICODE_STRING WindowTitle
        UNICODE_STRING ImagePathName
        ...
    }
    
    "PEB Structure" --> "ProcessHeap" : Contains pointer to
    "PEB Structure" --> "RTL_USER_PROCESS_PARAMETERS" : Contains pointer to
```

Sources: [Scylla/Peb.h:94-137](), [Scylla/NtApiShim.h:69-102]()

### Key PEB Fields that Reveal Debugging

| PEB Field | Description | When Debugged | ScyllaHide Action |
|-----------|-------------|---------------|-------------------|
| BeingDebugged | Flag set to 1 when process is being debugged | 1 | Sets to 0 |
| NtGlobalFlag | Global flags affecting process behavior | Contains debug flags | Removes debug flags |
| Heap Flags | Flags controlling heap operations | Contains special debug-related flags | Removes debug-related flags |
| ProcessParameters->Flags | Contains debugging information | May have specific flags set | Modifies flags (0x4000) |
| OSBuildNumber | Windows build number | Can be inspected for discrepancies | Can be modified |

Sources: [HookLibrary/HookMain.h:31-35](), [ScyllaTest/main.cpp:135-233]()

## ScyllaHide PEB Modification Implementation

ScyllaHide handles PEB modification through a combination of flag settings and function hooks. When injected into a process, it performs the following modifications to hide debugger presence:

```mermaid
flowchart TD
    A["Injection Process"] --> B["Determine PEB Address"]
    B --> C["Modify PEB Fields"]
    
    subgraph "Modify PEB Fields"
        D["BeingDebugged = 0"]
        E["Clear NtGlobalFlag Debug Bits"]
        F["Clear Heap Flags Debug Bits"]
        G["Set ProcessParameters->Flags"]
        H["Adjust OSBuildNumber if needed"]
    end
    
    C --> D & E & F & G & H
```

Sources: [HookLibrary/HookedFunctions.cpp:198-298](), [InjectorCLI/RemoteHook.cpp:598-658]()

### Getting the PEB Address

ScyllaHide uses the Windows API `NtQueryInformationProcess` with `ProcessBasicInformation` to get the address of the PEB structure:

```mermaid
sequenceDiagram
    participant S as "ScyllaHide"
    participant W as "Windows API"
    participant P as "Process Memory"
    
    S->>W: NtQueryInformationProcess(ProcessBasicInformation)
    W->>S: Return PROCESS_BASIC_INFORMATION
    S->>S: Extract PebBaseAddress
    S->>P: ReadProcessMemory(PebBaseAddress)
    P->>S: Return PEB structure
```

Sources: [Scylla/Peb.cpp:6-13](), [HookLibrary/HookHelper.cpp:335-356]()

### Modifying BeingDebugged Flag

The `BeingDebugged` field is a simple byte at offset 2 in the PEB structure. ScyllaHide sets this byte to 0 to indicate that the process is not being debugged.

Sources: [ScyllaTest/main.cpp:135-140]()

### NtGlobalFlag Modification

The `NtGlobalFlag` contains several bit flags related to debugging. ScyllaHide clears the following debug-related flags:

```
FLG_HEAP_ENABLE_TAIL_CHECK    (0x10)
FLG_HEAP_ENABLE_FREE_CHECK    (0x20)
FLG_HEAP_VALIDATE_PARAMETERS  (0x40)
```

These flags are typically set when a process is launched under a debugger.

Sources: [Scylla/NtApiShim.h:5-15](), [ScyllaTest/main.cpp:150-156]()

### Heap Flags Modification

In addition to the `NtGlobalFlag`, the process heap contains flags that can reveal debugging. ScyllaHide modifies the `Flags` and `ForceFlags` fields of the heap structure to remove the following debug-related flags:

```
HEAP_TAIL_CHECKING_ENABLED       (0x20)
HEAP_FREE_CHECKING_ENABLED       (0x40)
HEAP_SKIP_VALIDATION_CHECKS      (0x10000000)
HEAP_VALIDATE_PARAMETERS_ENABLED (0x40000000)
```

The offset of these fields depends on the Windows version and whether the process is 32-bit or 64-bit. ScyllaHide handles this with helper functions to determine the correct offsets.

Sources: [Scylla/NtApiShim.h:17-23](), [ScyllaTest/main.cpp:166-183](), [Scylla/Peb.cpp:125-159]()

### ProcessParameters Modification

The `ProcessParameters` field in the PEB points to a structure containing various information about how the process was launched. ScyllaHide modifies the `Flags` field in this structure, ensuring that the 0x4000 flag is set, which helps hide the fact that the process is being debugged.

Sources: [ScyllaTest/main.cpp:213-221]()

### OSBuildNumber Modification

The `OSBuildNumber` field in the PEB can sometimes be examined by protection schemes that look for inconsistencies. ScyllaHide can modify this field to provide more consistent values across different environments.

Sources: [HookLibrary/HookMain.h:35]()

## Integration with Query Function Hooks

While direct PEB modification handles basic anti-debugging checks, more sophisticated protection mechanisms may use Windows API functions to query process information. ScyllaHide addresses this by hooking these functions as well.

```mermaid
flowchart TD
    A["Anti-Debugging Protection"] --> B["Direct PEB Examination"]
    A --> C["Windows API Calls"]
    
    B --> D["PEB.BeingDebugged"]
    B --> E["PEB.NtGlobalFlag"]
    B --> F["Heap Flags"]
    
    C --> G["NtQueryInformationProcess"]
    C --> H["IsDebuggerPresent"]
    C --> I["CheckRemoteDebuggerPresent"]
    
    subgraph "ScyllaHide Countermeasures"
        J["Direct PEB Modification"]
        K["API Function Hooks"]
    end
    
    D & E & F --> J
    G & H & I --> K
```

The relationship between direct PEB modification and API hooking is particularly evident in functions like `HookedNtQueryInformationProcess`, which intercepts attempts to query debug-related information and returns sanitized results.

Sources: [HookLibrary/HookedFunctions.cpp:199-298]()

### Handling ProcessDebugPort Query

A common way to detect a debugger is to query the ProcessDebugPort value using `NtQueryInformationProcess`. ScyllaHide hooks this function and returns `nullptr` when this information is requested, indicating no debugger is attached:

```cpp
// Inside HookedNtQueryInformationProcess:
if (ProcessInformationClass == ProcessDebugPort) {
    *((HANDLE *)ProcessInformation) = nullptr;
}
```

Sources: [HookLibrary/HookedFunctions.cpp:254-261]()

### Handling ProcessDebugFlags Query

The ProcessDebugFlags information class gives access to the NoDebugInherit flag. ScyllaHide modifies the return value to indicate that debug inheritance is enabled (which is the default for non-debugged processes):

```cpp
// Inside HookedNtQueryInformationProcess:
if (ProcessInformationClass == ProcessDebugFlags) {
    *((ULONG *)ProcessInformation) = ((ValueProcessDebugFlags & PROCESS_NO_DEBUG_INHERIT) != 0) ? 0 : PROCESS_DEBUG_INHERIT;
}
```

Sources: [HookLibrary/HookedFunctions.cpp:246-253]()

## Handling WOW64 Processes

ScyllaHide provides special handling for WOW64 processes (32-bit processes running on 64-bit Windows). In these cases, there are two PEB structures - a 32-bit PEB used by the process and a 64-bit PEB used by the operating system. ScyllaHide modifies both to ensure complete protection.

```mermaid
flowchart TD
    A["WOW64 Process"] --> B["32-bit PEB"]
    A --> C["64-bit PEB"]
    
    subgraph "ScyllaHide WOW64 Handling"
        D["Modify 32-bit PEB"]
        E["Modify 64-bit PEB"]
    end
    
    B --> D
    C --> E
```

The code includes special functions to access the 64-bit PEB from a 32-bit process:

- `Wow64GetPeb64` - Gets a pointer to the 64-bit PEB
- `Wow64ReadProcessMemory64` - Reads memory in the 64-bit address space
- `Wow64WriteProcessMemory64` - Writes memory in the 64-bit address space

Sources: [Scylla/Peb.cpp:47-86](), [ScyllaTest/main.cpp:142-147](), [ScyllaTest/main.cpp:187-211]()

## Conclusion

PEB modification is a fundamental technique in ScyllaHide's anti-anti-debugging arsenal. By directly modifying the PEB and its related structures, ScyllaHide effectively hides the presence of debuggers from processes that perform these checks.

The technique is complemented by API hooking, which intercepts attempts to query this information through Windows APIs. Together, these approaches provide comprehensive protection against a wide range of anti-debugging techniques that rely on examining the PEB.

For a complete understanding of ScyllaHide's anti-anti-debugging capabilities, this technique should be considered alongside [API Hooking Methods](#4.2) and [Additional Protection Techniques](#4.3).

---

# Page: API Hooking Methods

# API Hooking Methods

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



## Purpose and Scope

This document describes the API hooking techniques used by ScyllaHide to intercept and modify the behavior of Windows API functions that could reveal the presence of a debugger. API hooking is a core component of ScyllaHide's anti-anti-debugging functionality. For information about PEB modifications, see [PEB Modification](#4.1), and for additional protection techniques beyond API hooking, see [Additional Protection Techniques](#4.3).

## Introduction to API Hooking

API hooking refers to the technique of intercepting function calls to modify their behavior. In the context of ScyllaHide, API hooking is used to intercept calls to Windows API functions that anti-debugging mechanisms commonly employ to detect debuggers. When these functions are called, ScyllaHide's hooks return modified results that hide the debugger's presence.

```mermaid
graph TD
    subgraph "API Hooking Concept"
        App["Target Application"]
        API["Windows API"]
        Hook["ScyllaHide Hook"]
        
        App -->|"1. Calls function"| Hook
        Hook -->|"2. Modifies behavior"| API
        API -->|"3. Returns result"| Hook
        Hook -->|"4. Returns modified result"| App
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:1-152](), [InjectorCLI/ApplyHooking.cpp:1-30]()

## Hook Implementation Methods

ScyllaHide employs several hooking techniques, each suited for different scenarios and system architectures. The primary methods are:

### Detour/Trampoline Hooking

This is the most commonly used hooking method in ScyllaHide. It involves:

1. Analyzing the target function to determine the minimum number of bytes needed for a detour jump
2. Saving the original bytes to create a trampoline function
3. Writing a jump instruction at the beginning of the original function that redirects to the hook function
4. When the original function needs to be called, the trampoline function is used

```mermaid
graph TD
    subgraph "Detour Hooking Mechanism"
        OrigFunc["Original Function"]
        HookFunc["Hook Function"]
        Tramp["Trampoline"]
        
        OrigFunc -->|"JMP instruction"| HookFunc
        HookFunc -->|"Call when needed"| Tramp
        Tramp -->|"Original bytes + JMP"| OrigFunc
    end
```

Sources: [InjectorCLI/RemoteHook.cpp:43-86](), [InjectorCLI/RemoteHook.cpp:445-489]()

### Syscall Hooking

Windows NT API functions often use system calls to transition to kernel mode. ScyllaHide has special handling for hooking these functions:

1. Identifying the syscall instruction and system call number
2. Preserving or modifying the syscall instruction as needed
3. Creating a hook that handles the specific system call

The implementation differs between x86 and x64 architectures:

```mermaid
graph TD
    subgraph "Syscall Hooking"
        NtFunc["Nt* API Function"]
        SysCall["Syscall Instruction"]
        KernelFunc["Kernel Function"]
        HookFunc["Hook Function"]
        
        NtFunc -->|"Original flow"| SysCall
        SysCall -->|"Original flow"| KernelFunc
        
        NtFunc -->|"After hooking"| HookFunc
        HookFunc --> SysCall
        HookFunc -->|"Or bypass syscall"| NtFunc
    end
```

Sources: [InjectorCLI/RemoteHook.cpp:87-113](), [InjectorCLI/RemoteHook.cpp:114-163]()

### Wow64 Hooking (32-bit on 64-bit Windows)

For 32-bit processes running on 64-bit Windows (WOW64), special handling is required to hook functions:

1. Identifying WOW64 transition points like `KiFastSystemCallWow64`
2. Hooking these transition functions to intercept system calls
3. Handling the architecture transition (32-bit to 64-bit)

```mermaid
graph TD
    subgraph "WOW64 Hooking"
        NtFunc["32-bit Nt* Function"]
        Transition["WOW64 Transition"]
        Syscall["64-bit Syscall"]
        HookFunc["Hook Function"]
        
        NtFunc -->|"Original flow"| Transition
        Transition -->|"Original flow"| Syscall
        
        NtFunc -->|"After hooking"| HookFunc
        HookFunc -->|"Modified behavior"| Transition
    end
```

Sources: [InjectorCLI/RemoteHook.cpp:311-409]()

## Injection Methods

Before API hooking can occur, the hook code must be injected into the target process. ScyllaHide supports two primary injection methods:

### Normal DLL Injection

This method uses the standard Windows API to load the hooking DLL:

1. Allocate memory in the target process for the DLL path
2. Write the DLL path to the allocated memory
3. Create a remote thread in the target process that calls `LoadLibraryW`
4. The DLL's `DllMain` function initializes the hooks when loaded

```mermaid
sequenceDiagram
    participant Injector as "ScyllaHide Injector"
    participant Target as "Target Process"
    participant Kernel as "Windows Kernel"
    participant HookDLL as "ScyllaHide Hook DLL"
    
    Injector->>Target: VirtualAllocEx (for DLL path)
    Injector->>Target: WriteProcessMemory (DLL path)
    Injector->>Target: CreateRemoteThread
    Target->>Kernel: LoadLibraryW
    Kernel->>Target: Load Hook DLL
    Target->>HookDLL: Call DllMain
    HookDLL->>Target: Initialize hooks
```

Sources: [PluginGeneric/Injector.cpp:419-460]()

### Stealth DLL Injection

This method bypasses the standard DLL loading mechanism to remain more hidden:

1. Map the DLL sections directly into the target process
2. Perform manual relocation and import resolution
3. Call the DLL entry point directly
4. Optionally unload the DLL after initialization

```mermaid
sequenceDiagram
    participant Injector as "ScyllaHide Injector"
    participant Target as "Target Process"
    participant HookDLL as "ScyllaHide Hook DLL"
    
    Injector->>Injector: Parse DLL PE headers
    Injector->>Target: VirtualAllocEx (for DLL image)
    Injector->>Target: WriteProcessMemory (DLL sections)
    Injector->>Target: Fix relocations & imports
    Injector->>Target: CreateRemoteThread (DLL entry point)
    Target->>HookDLL: Execute DllMain directly
    HookDLL->>Target: Initialize hooks
```

Sources: [PluginGeneric/Injector.cpp:468-505]()

## Hook Application Process

The complete process of applying hooks involves several steps:

1. Reading the target DLL into memory
2. Suspending the target process
3. Injecting the hook DLL using one of the injection methods
4. Finding addresses of API functions to hook
5. Applying hooks to those functions
6. Writing hook configuration data
7. Resuming the target process

```mermaid
flowchart TD
    Start["Start Injection"] --> ReadDLL["Read Hook DLL to Memory"]
    ReadDLL --> SuspendProcess["Suspend Target Process"]
    SuspendProcess --> InjectionMethod{"Injection Method?"}
    
    InjectionMethod -->|"Normal"| NormalInj["Use LoadLibrary"]
    InjectionMethod -->|"Stealth"| StealthInj["Map DLL Manually"]
    
    NormalInj --> FillData["Fill Hook DLL Data"]
    StealthInj --> FillData
    
    FillData --> ApplyHooks["Apply API Hooks"]
    ApplyHooks --> WriteData["Write Hook Configuration"]
    WriteData --> ResumeProcess["Resume Target Process"]
    ResumeProcess --> End["Hooking Complete"]
```

Sources: [PluginGeneric/Injector.cpp:291-352](), [InjectorCLI/ApplyHooking.cpp:77-350]()

## Hooked Function Categories

ScyllaHide hooks numerous Windows API functions across different categories. The most important categories are:

| Category | Purpose | Key Functions |
|----------|---------|---------------|
| Process Information | Hide process debugging flags | NtQueryInformationProcess, NtSetInformationProcess |
| Thread Information | Prevent thread hiding and protect context | NtSetInformationThread, NtGetContextThread, NtSetContextThread |
| System Information | Hide debugger from system queries | NtQuerySystemInformation, NtQueryObject |
| Timing Functions | Prevent timing-based detection | GetTickCount, GetTickCount64, NtQuerySystemTime, NtQueryPerformanceCounter |
| Exception Handling | Protect debug registers | KiUserExceptionDispatcher, NtContinue |
| Window Functions | Hide debugger windows | NtUserFindWindowEx, NtUserQueryWindow, NtUserBuildHwndList |

Sources: [HookLibrary/HookedFunctions.cpp:36-47](), [HookLibrary/HookedFunctions.cpp:49-152](), [HookLibrary/HookedFunctions.cpp:422-484](), [HookLibrary/HookedFunctions.cpp:673-819](), [HookLibrary/HookedFunctions.cpp:854-960]()

## Hook Data Structure

All hook configurations and function pointers are stored in the `HOOK_DLL_DATA` structure, which is shared between the injector and the hook DLL:

```mermaid
classDiagram
    class HOOK_DLL_DATA {
        +BOOLEAN Enable* flags
        +Function pointers to original functions
        +Backup sizes for hooks
        +VA addresses for User32/Win32u functions
        +Configuration data
    }
    
    HOOK_DLL_DATA -- "HookedFunctions" : references
    HOOK_DLL_DATA -- "PEBPatches" : controls
    HOOK_DLL_DATA -- "ProtectedProcess" : identifies
```

The structure contains:
- Enable flags for each hook type
- Function pointers to original functions (`dNtFunction`)
- Backup sizes for preserving original function bytes
- Virtual addresses for User32/Win32u functions
- Process protection configuration
- Status flags for different DLL modules

Sources: [HookLibrary/HookMain.h:28-176]()

## Internal Hook Implementation

When a hooked function is called, it follows this general pattern:

1. Check if the call meets criteria for modification (e.g., targeting the current process)
2. If criteria are met, return modified data that hides the debugger
3. Otherwise, call the original function via the saved function pointer

Example from NtQueryInformationProcess hook:

```mermaid
flowchart TD
    Start["NtQueryInformationProcess called"] --> Check{"Is process being debugged?"}
    Check -->|"Yes"| InfoClass{"What information is requested?"}
    Check -->|"No"| Original["Call original function"]
    
    InfoClass -->|"ProcessDebugPort"| ModifyPort["Return NULL port"]
    InfoClass -->|"ProcessDebugFlags"| ModifyFlags["Return modified flags"]
    InfoClass -->|"ProcessBasicInfo"| ModifyParent["Return fake parent PID"]
    
    ModifyPort --> Return["Return STATUS_SUCCESS"]
    ModifyFlags --> Return
    ModifyParent --> Return
    
    Original --> Done["Return result"]
    Return --> Done
```

Sources: [HookLibrary/HookedFunctions.cpp:199-298]()

## Hook Activation in Target Process

The hooks go through several stages of activation:

1. The debugger plugin or injector calls `startInjection`
2. The hook DLL configuration is filled with enabled hooks
3. The DLL is injected and hooks are created
4. Each hook is applied by writing jump instructions
5. The hooks intercept API calls and modify their behavior

```mermaid
sequenceDiagram
    participant Debugger as "Debugger Plugin"
    participant Injector as "ScyllaHide Injector"
    participant HookLib as "Hook Library"
    participant Target as "Target Process"
    
    Debugger->>Injector: startInjection(PID, config)
    Injector->>Injector: ReadFileToMemory(HookDLL)
    Injector->>Target: SuspendProcess
    Injector->>Target: MapModuleToProcess(HookDLL)
    Injector->>Target: FillHookDllData(config)
    
    loop For each enabled hook
        Injector->>Target: DetourCreateRemote/Native
        Target->>Target: Write jump instruction
    end
    
    Injector->>Target: WriteProcessMemory(HookDllData)
    Injector->>Target: ResumeProcess
    
    Target->>HookLib: API calls intercepted
```

Sources: [PluginGeneric/Injector.cpp:291-352](), [InjectorCLI/ApplyHooking.cpp:77-350]()

## Platform-Specific Considerations

The implementation of API hooking differs between x86 and x64 platforms:

### x86 (32-bit) Specifics

- Jump instructions are 5 bytes (E9 + 4-byte relative offset)
- Syscall indexes are stored in EAX register
- WOW64 processes require special handling for native calls

### x64 (64-bit) Specifics

- Jump instructions are 14 bytes (FF 25 + 4-byte zero + 8-byte absolute address)
- Syscall indexes are stored in RAX register
- Longer instructions require more space for detours

```mermaid
graph TD
    subgraph "Architecture Differences"
        X86["x86 (32-bit)"]
        X64["x64 (64-bit)"]
        
        X86 --- JmpX86["5-byte JMP (E9 + offset)"]
        X86 --- SysX86["EAX contains syscall index"]
        X86 --- DetourX86["Minimum detour: 5 bytes"]
        
        X64 --- JmpX64["14-byte JMP (FF 25 + addr)"]
        X64 --- SysX64["RAX contains syscall index"]
        X64 --- DetourX64["Minimum detour: 15 bytes"]
    end
```

Sources: [InjectorCLI/RemoteHook.cpp:17-29](), [InjectorCLI/RemoteHook.cpp:43-86]()

## Integration with the Rest of ScyllaHide

API hooking is one part of ScyllaHide's comprehensive anti-anti-debugging solution. It works in conjunction with:

1. PEB modification techniques
2. Hardware breakpoint protection
3. Thread hiding
4. Timing manipulation

Each debugger plugin initializes and configures the hooking system based on its specific requirements.

```mermaid
graph TD
    subgraph "ScyllaHide Components"
        Plugins["Debugger Plugins"]
        Injector["Injection System"]
        PEBPatch["PEB Patching"]
        APIHook["API Hooking"]
        HWBreak["Hardware Breakpoint Protection"]
        
        Plugins --> Injector
        Injector --> PEBPatch
        Injector --> APIHook
        APIHook --> HWBreak
    end
```

Sources: [PluginGeneric/Injector.cpp:264-289](), [InjectorCLI/ApplyHooking.cpp:351-566]()

## Conclusion

API hooking is a core mechanism in ScyllaHide's anti-anti-debugging capabilities. By intercepting and modifying the behavior of key Windows API functions, ScyllaHide effectively prevents applications from detecting the presence of a debugger. The combination of different hooking techniques allows ScyllaHide to work across different Windows versions and architectures while maintaining stealth.

---

# Page: Additional Protection Techniques

# Additional Protection Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/ntdll/ntdll.h](3rdparty/ntdll/ntdll.h)
- [ConfigCollection/scylla_hide.ini](ConfigCollection/scylla_hide.ini)
- [Documentation/ScyllaHideDocumentation.tex](Documentation/ScyllaHideDocumentation.tex)
- [HookLibrary/DllMain.cpp](HookLibrary/DllMain.cpp)
- [HookLibrary/Export.def](HookLibrary/Export.def)
- [HookLibrary/HookHelper.cpp](HookLibrary/HookHelper.cpp)
- [HookLibrary/HookHelper.h](HookLibrary/HookHelper.h)
- [HookLibrary/HookMain.h](HookLibrary/HookMain.h)
- [HookLibrary/HookedFunctions.cpp](HookLibrary/HookedFunctions.cpp)
- [HookLibrary/HookedFunctions.h](HookLibrary/HookedFunctions.h)
- [LICENSE](LICENSE)
- [Scylla/Settings.cpp](Scylla/Settings.cpp)
- [Scylla/Settings.h](Scylla/Settings.h)
- [ScyllaHideIDAProPlugin/IdaServerClient.cpp](ScyllaHideIDAProPlugin/IdaServerClient.cpp)
- [ScyllaHideIDAProPlugin/IdaServerClient.h](ScyllaHideIDAProPlugin/IdaServerClient.h)
- [ScyllaHideIDAServer/IdaServerExchange.h](ScyllaHideIDAServer/IdaServerExchange.h)
- [ScyllaHideIDAServer/idaserver.h](ScyllaHideIDAServer/idaserver.h)
- [changelog.txt](changelog.txt)

</details>



This page documents the supplementary anti-anti-debugging techniques implemented in ScyllaHide beyond the core PEB patching and API hooking methods. These additional protections help counter more sophisticated debugger detection mechanisms used by malware and protected software. For information about basic PEB modifications, see [PEB Modification](#4.1), and for the primary API hooking approaches, see [API Hooking Methods](#4.2).

## Thread Protection Techniques

ScyllaHide implements several techniques to protect debug-related threads and hide thread debugging information from being detected.

### Hardware Breakpoint Protection

Hardware breakpoints are a powerful debugging feature that malware often tries to detect or manipulate. ScyllaHide protects hardware breakpoints by intercepting and modifying thread context information.

```mermaid
graph TD
    subgraph "Hardware Breakpoint Protection Flow"
        GetContext["NtGetContextThread"] --> CheckThreadOwner["Check if thread belongs to current process"]
        CheckThreadOwner --> ModifyContext["Remove debug register info from ThreadContext"]
        SetContext["NtSetContextThread"] --> CheckThreadOwner2["Check if thread belongs to current process"]
        CheckThreadOwner2 --> PreventDRxChanges["Prevent changes to debug registers"]
        Exception["KiUserExceptionDispatcher"] --> SaveAndCleanRegisters["Save and clean debug registers"]
        NtContinue["NtContinue"] --> CheckReturnPoint["Check if returning from exception"]
        CheckReturnPoint --> RestoreRegisters["Restore debug registers if needed"]
    end

    subgraph "Debug Register Storage"
        SaveAndCleanRegisters --> ArrayDebugRegister["ArrayDebugRegister (storage)"]
        RestoreRegisters --> ArrayDebugRegister
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:417-483](), [HookLibrary/HookedFunctions.cpp:485-570](), [HookLibrary/HookHelper.cpp:483-526]()

ScyllaHide hooks several functions to implement hardware breakpoint protection:

- `NtGetContextThread`: Removes debug register information from the context structure
- `NtSetContextThread`: Prevents changes to debug registers
- `KiUserExceptionDispatcher`: Saves and removes debug register values when exceptions occur
- `NtContinue`: Restores debug register values when execution continues after an exception

The system maintains an array of saved debug register values in `ArrayDebugRegister` to preserve them during exception handling.

### Thread Information Protection

ScyllaHide prevents attempts to detect or manipulate debugged threads:

```mermaid
flowchart TD
    subgraph "Thread Information Protection"
        NtSetInformation["NtSetInformationThread"] --> CheckThreadParam["Check ThreadInformationClass"]
        CheckThreadParam --> |"ThreadHideFromDebugger"| CheckThreadOwner["Check if thread belongs to current process"]
        CheckThreadOwner --> |"Yes"| ReturnSuccess["Return SUCCESS without hiding thread"]
        CheckThreadOwner --> |"No"| CallOriginal["Call original function"]
        
        NtCreateThreadEx["NtCreateThreadEx"] --> CheckFlags["Check CreateFlags"]
        CheckFlags --> |"Contains THREAD_CREATE_FLAGS_HIDE_FROM_DEBUGGER"| RemoveFlag["Remove hide flag"]
        RemoveFlag --> ContinueCreation["Continue thread creation"]
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:36-47](), [HookLibrary/HookedFunctions.cpp:963-992]()

The two primary protections are:

1. **Hide From Debugger Prevention**: Intercepts `NtSetInformationThread` with `ThreadHideFromDebugger` parameter and returns success without actually hiding the thread
2. **Hidden Thread Creation Prevention**: Intercepts `NtCreateThreadEx` and removes the `THREAD_CREATE_FLAGS_HIDE_FROM_DEBUGGER` flag

Additionally, ScyllaHide can completely prevent thread creation in the debugged process, which is useful for handling protectors that use multiple protection threads:

```c
// Thread creation prevention in NtCreateThread/NtCreateThreadEx
if (ProcessHandle == NtCurrentProcess) {
    return STATUS_INSUFFICIENT_RESOURCES; // Block thread creation with error
}
```

Sources: [HookLibrary/HookedFunctions.cpp:963-992](), [HookLibrary/HookMain.h:47]()

## Timing Manipulation Techniques

Timing checks are commonly used to detect debuggers since they slow down execution. ScyllaHide implements hooks for various timing functions to return consistent, manipulated values.

```mermaid
graph TD
    subgraph "Timing Functions Protection"
        Input["Program requests time"] --> TimingFunctions
        
        subgraph "TimingFunctions"
            GetTickCount["GetTickCount/GetTickCount64"]
            GetLocalTime["GetLocalTime"]
            GetSystemTime["GetSystemTime"]
            NtQuerySystemTime["NtQuerySystemTime"]
            NtQueryPerformanceCounter["NtQueryPerformanceCounter"]
        end
        
        TimingFunctions --> FakeTimeLogic["Fake time generator logic"]
        FakeTimeLogic --> ConsistentOutput["Return consistent/incrementing values"]
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:668-823](), [HookLibrary/HookHelper.cpp:530-597]()

The timing protection implements the following key strategies:

1. **Single Instance Storage**: Stores a single time value for each timing function
2. **Incremental Updates**: Slightly increments the stored values on each call
3. **Consistent Reporting**: Returns the stored values rather than actual system time

This table summarizes the hooked timing functions and their handling:

| Function | Implementation Strategy | Storage Variable |
|----------|-------------------------|------------------|
| GetTickCount | Return same or increment by 1 | OneTickCount |
| GetTickCount64 | Return same or increment by 1 | OneTickCount |
| GetLocalTime | Return same or increment slightly | OneLocalTime |
| GetSystemTime | Return same or increment slightly | OneSystemTime |
| NtQuerySystemTime | Return same or increment by 1 | OneNativeSysTime |
| NtQueryPerformanceCounter | Return same or increment by 1 | OnePerformanceCounter |

Sources: [HookLibrary/HookedFunctions.cpp:671-819]()

## Window and UI Protection

Malware often attempts to detect debuggers by enumerating windows, finding debugger-specific windows, or examining window information.

```mermaid
flowchart TD
    subgraph "Window Protection Mechanisms"
        WindowEnum["Window Enumeration Detection"] --> NtUserBuildHwndList["NtUserBuildHwndList Hook"]
        WindowEnum --> NtUserFindWindowEx["NtUserFindWindowEx Hook"]
        
        WindowNameCheck["Window Name/Class Detection"] --> FilterFunction["FilterHwndList function"]
        WindowNameCheck --> NameValidation["IsWindowNameBad check"]
        WindowNameCheck --> ClassValidation["IsWindowClassNameBad check"]
        
        ProcessCheck["Window Owner Process Check"] --> NtUserQueryWindow["NtUserQueryWindow Hook"]
        InputBlocking["Input Blocking Detection"] --> NtUserBlockInput["NtUserBlockInput Hook"]
        ForegroundWindow["Foreground Window Check"] --> NtUserGetForegroundWindow["NtUserGetForegroundWindow Hook"]
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:824-960](), [HookLibrary/HookHelper.cpp:102-154]()

ScyllaHide implements several protections for window-related detection:

1. **Window Filtering**: Removes debugger windows from enumeration results
2. **Window Name/Class Checking**: Detects attempts to find debugger windows by name or class
3. **Process ID Protection**: Prevents discovering the debugger process by window ownership
4. **Input Blocking Manipulation**: Intercepts input blocking attempts

The system maintains lists of suspicious window names, class names, and process names that are typically associated with debuggers:

```
// Examples of bad window class names (from BadWindowClassList)
"OLLYDBG", "Zeta Debugger", "Rock Debugger", "idawindow", "WinDbgFrameClass", etc.

// Examples of bad window names (from BadWindowTextList)
"OLLYDBG", "ida", "disassembly", "Debug", "x64dbg", "WinDbg", etc.
```

Sources: [HookLibrary/HookHelper.cpp:40-76]()

## Exception Handling Protection

Exception handling is a critical area for anti-debugging protection, as debuggers often handle exceptions differently than normal execution.

```mermaid
flowchart TD
    subgraph "Exception Handling Protection"
        KiUserException["KiUserExceptionDispatcher Hook"] --> SaveContext["Save debug registers"]
        SaveContext --> CleanContext["Clean debug registers from context"]
        
        NtContinue["NtContinue Hook"] --> CheckReturnAddr["Check return address"]
        CheckReturnAddr --> |"Coming from exception dispatcher"| RestoreContext["Restore saved debug registers"]
        
        OutputDebugString["OutputDebugStringA Hook"] --> ReturnCode["Return non-zero and change last error"]
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:485-570](), [HookLibrary/HookedFunctions.cpp:845-852]()

The main exception handling protections include:

1. **KiUserExceptionDispatcher Handling**: Intercepts the exception dispatcher to save and clean debug registers
2. **NtContinue Control**: Restores saved debug registers when continuing after an exception
3. **OutputDebugString Handling**: Prevents debugger detection through debug string handling
4. **Exception Swallowing Prevention**: Handles cases where debuggers might consume certain exceptions

## Object and Handle Protection

ScyllaHide includes protections against debug object detection and handle manipulation techniques.

```mermaid
flowchart TD
    subgraph "Object and Handle Protection"
        QueryObject["NtQueryObject Hook"] --> CheckObjectType["Check if ObjectInformationClass is ObjectTypeInformation"]
        CheckObjectType --> |"Yes"| FilterObject["Filter debug object information"]
        
        QuerySystemInfo["NtQuerySystemInformation Hook"] --> CheckInfoClass["Check SystemInformationClass"]
        CheckInfoClass --> |"SystemHandleInformation"| FilterHandles["Filter debug-related handles"]
        
        NtClose["NtClose Hook"] --> ValidateHandle["Validate handle before closing"]
        
        NtDuplicateObject["NtDuplicateObject Hook"] --> CheckOptions["Check for DUPLICATE_CLOSE_SOURCE"]
        CheckOptions --> |"Has ProtectFromClose"| ModifyOptions["Remove DUPLICATE_CLOSE_SOURCE flag"]
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:388-415](), [HookLibrary/HookedFunctions.cpp:621-665](), [HookLibrary/HookedFunctions.cpp:994-1036]()

Key object and handle protections include:

1. **Debug Object Filtering**: Removes or modifies debug object information when queried
2. **Handle Information Filtering**: Filters out debugger-related handles from system handle queries
3. **Handle Validation**: Validates handles before closing to prevent invalid handle detection techniques
4. **Handle Duplication Protection**: Protects against detecting debugger through handle duplication flags

ScyllaHide identifies debug objects and filters them using object type indices:

```c
bool IsObjectTypeBad(USHORT objectTypeIndex) {
    GetBadObjectTypes();
    return objectTypeIndex == DebugObjectTypeIndex ||
        objectTypeIndex == ProcessTypeIndex ||
        objectTypeIndex == ThreadTypeIndex;
}
```

Sources: [HookLibrary/HookHelper.cpp:218-224]()

## Special Protection Mechanisms

ScyllaHide implements several specialized protection mechanisms for specific anti-debugging techniques.

### Instrumentation Callback Protection

Instrumentation callbacks are a advanced debugging feature in modern Windows versions that ScyllaHide protects against detection.

```mermaid
flowchart TD
    subgraph "Instrumentation Callback Protection"
        NtQIP["NtQueryInformationProcess"] --> DetectInstrumentation["Detect instrumentation callback query"]
        DetectInstrumentation --> InstallCallback["Install instrumentation callback hook"]
        
        Callback["InstrumentationCallback function"] --> CheckExeAddress["Check if syscall from exe"]
        CheckExeAddress --> |"Yes"| ReturnError["Return STATUS_PORT_NOT_SET"]
        CheckExeAddress --> |"No"| ReturnOriginal["Return original value"]
        
        Detection["Multiple NtQIP calls"] --> Uninstall["Uninstall callback after sequence"]
    end
```

Sources: [HookLibrary/HookedFunctions.cpp:164-197](), [HookLibrary/HookHelper.cpp:270-333]()

The instrumentation callback protection:
1. Detects calls to query process information that might detect debugging
2. Installs an instrumentation callback that intercepts system calls from the executable
3. Returns error codes to hide debugging status
4. Automatically removes itself after completing the detection sequence

### RunPE Malware Unpacking

ScyllaHide includes a specialized feature to detect and handle RunPE techniques used by malware:

```mermaid
flowchart TD
    subgraph "RunPE Unpacker Flow"
        NtResumeThread["NtResumeThread Hook"] --> Intercept["Intercept resuming suspended process"]
        Intercept --> DumpProcess["Dump process memory"]
        DumpProcess --> Terminate["Terminate injected process"]
        DumpProcess --> WriteToDisk["Write unpacked executable to disk"]
    end
```

Sources: [HookLibrary/HookHelper.cpp:602-710]()

When enabled, this protection:
1. Hooks `NtResumeThread` to intercept the final step of the RunPE technique
2. Dumps the injected process memory before it executes
3. Saves the unpacked executable to disk for analysis
4. Optionally terminates the injected process

## Integration with Configuration System

All additional protection techniques can be selectively enabled or disabled through the ScyllaHide configuration system.

```mermaid
flowchart TD
    subgraph "Protection Configuration Flow"
        Settings["scylla_hide.ini"] --> ProfileSystem["Profile Management System"]
        ProfileSystem --> OptionFlags["Individual Protection Option Flags"]
        OptionFlags --> HookDllData["HOOK_DLL_DATA Structure"]
        HookDllData --> ProtectionImplementation["Protection Implementation"]
    end
```

Sources: [Scylla/Settings.h:1-149](), [HookLibrary/HookMain.h:28-177](), [ConfigCollection/scylla_hide.ini:1-314]()

The configuration system stores protection settings in profiles that can be tailored for specific protectors:

| Profile | Hardware Breakpoint Protection | Thread Protection | Timing Protection | Window Protection |
|---------|----------------------|-------------------|------------------|-------------------|
| VMProtect | Enabled | Partial | Disabled | Disabled |
| Themida | Disabled | Enabled | Disabled | Enabled |
| Obsidium | Disabled | Disabled | Disabled | Enabled |
| Basic | Disabled | Disabled | Disabled | Disabled |

Sources: [ConfigCollection/scylla_hide.ini:3-253]()

The protection options are stored in the `HOOK_DLL_DATA` structure, which is shared between the injection component and the hook library.

---

# Page: Configuration and Customization

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/README.txt](3rdparty/README.txt)
- [ConfigCollection/scylla_hide.ini](ConfigCollection/scylla_hide.ini)
- [PluginGeneric/AttachDialog.cpp](PluginGeneric/AttachDialog.cpp)
- [PluginGeneric/AttachDialog.h](PluginGeneric/AttachDialog.h)
- [Scylla/Settings.cpp](Scylla/Settings.cpp)
- [Scylla/Settings.h](Scylla/Settings.h)
- [ScyllaHideIDAProPlugin/IdaServerClient.cpp](ScyllaHideIDAProPlugin/IdaServerClient.cpp)
- [ScyllaHideIDAProPlugin/IdaServerClient.h](ScyllaHideIDAProPlugin/IdaServerClient.h)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc)
- [ScyllaHideIDAProPlugin/resource.h](ScyllaHideIDAProPlugin/resource.h)
- [ScyllaHideIDAServer/IdaServerExchange.h](ScyllaHideIDAServer/IdaServerExchange.h)
- [ScyllaHideIDAServer/idaserver.h](ScyllaHideIDAServer/idaserver.h)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc)
- [ScyllaHideOlly2Plugin/resource.h](ScyllaHideOlly2Plugin/resource.h)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc)
- [ScyllaHideX64DBGPlugin/resource.h](ScyllaHideX64DBGPlugin/resource.h)

</details>



This document provides a comprehensive guide to configuring and customizing ScyllaHide. It covers the settings system, profile management, available configuration options, and how to interact with the configuration interface. For information about specific anti-debugging techniques implemented by ScyllaHide, see [Anti-Debugging Techniques](#4).

## Settings System Overview

ScyllaHide uses an INI file-based configuration system to store user preferences and multiple profiles for different anti-anti-debugging scenarios. This allows users to quickly switch between different configurations optimized for specific protections.

```mermaid
flowchart TD
    subgraph "Settings System"
        INI["scylla_hide.ini"]
        Settings["scl::Settings Class"]
        Profiles["Profiles Collection"]
        CurrentProfile["Current Active Profile"]
        
        INI --> |"Load"| Settings
        Settings --> |"Parse"| Profiles
        Settings --> |"Select"| CurrentProfile
        CurrentProfile --> |"Apply to"| HookOptions["HOOK_DLL_DATA Options"]
        HookOptions --> |"Control"| HookLibrary["Hook Library Behavior"]
    end
    
    subgraph "Debugger Plugins"
        OptionsDialog["Options Dialog"]
        PluginInit["Plugin Initialization"]
    end
    
    OptionsDialog --> |"Modify"| Settings
    Settings --> |"Save"| INI
    PluginInit --> |"Load"| Settings
```

The settings system is implemented in the `scl::Settings` class, which handles loading and saving settings to the INI file, as well as managing profiles. The main components are:

1. **INI File**: The `scylla_hide.ini` file stores all configuration options and profiles.
2. **Settings Class**: The `scl::Settings` class loads, manages and saves configuration data.
3. **Profiles**: Collections of settings optimized for different anti-debug protections.
4. **Hook Options**: The settings ultimately control which hooks are enabled in the `HOOK_DLL_DATA` structure.

Sources: [Scylla/Settings.h](), [Scylla/Settings.cpp](), [ConfigCollection/scylla_hide.ini]()

## Profile Management

ScyllaHide comes with several pre-configured profiles optimized for specific protectors, making it easy to get started with common anti-debugging scenarios.

### Built-in Profiles

The following profiles are included by default:

| Profile Name | Purpose |
|--------------|---------|
| VMProtect x86/x64 | Optimized for VMProtect-protected applications |
| Obsidium x86/x64 | Optimized for Obsidium-protected applications |
| Themida x86/x64 | Optimized for Themida-protected applications |
| Armadillo x86 | Optimized for Armadillo-protected applications |
| Basic | Minimal configuration with only essential protections |
| Disabled | All protections disabled |

Each profile contains a complete set of configuration options that can be enabled or disabled individually. The configuration system allows switching between profiles or creating new ones to suit your needs.

```mermaid
classDiagram
    class Settings {
        +String current_profile
        +Collection profiles
        +Profile active_profile
        +Load(ini_path)
        +Save()
        +CreateNewProfile(name)
        +RefreshProfileList()
    }
    
    class Profile {
        +Boolean dllNormal
        +Boolean dllStealth
        +Boolean dllUnload
        +Boolean hookGetLocalTime
        +Boolean hookGetSystemTime
        +Boolean hookGetTickCount
        +Boolean hookNtQueryInformationProcess
        +Boolean fixPebBeingDebugged
        +Boolean fixPebHeapFlags
        +... (many more options)
    }
    
    Settings "1" --> "many" Profile : contains
```

### Creating New Profiles

Users can create new profiles through the Options dialog by:
1. Configuring the desired options
2. Clicking "Create new profile..." button
3. Entering a name for the new profile

The new profile will save all current settings and be available for selection in the future.

Sources: [ConfigCollection/scylla_hide.ini](), [Scylla/Settings.h:12-99](), [Scylla/Settings.cpp:12-32]()

## Configuration Options

ScyllaHide offers a comprehensive set of configuration options grouped by functionality. These options control which anti-anti-debugging techniques are active.

### PEB Modification Options

These options control modifications to the Process Environment Block to hide debugger presence:

| Option | Description |
|--------|-------------|
| PebBeingDebugged | Clears the BeingDebugged flag in the PEB |
| PebHeapFlags | Modifies heap flags to hide debugger artifacts |
| PebNtGlobalFlag | Resets the NtGlobalFlag which can indicate a debugged process |
| PebStartupInfo | Modifies process startup information |
| PebOsBuildNumber | Alters the OS build number in the PEB |

### API Hooking Options

ScyllaHide can hook numerous Windows API functions to intercept and modify their results. Some key ones include:

| Category | Hooks |
|----------|-------|
| Information Functions | NtQueryInformationProcess, NtQuerySystemInformation, NtQueryObject |
| Thread Control | NtSetInformationThread, NtCreateThreadEx |
| Window Functions | NtUserBuildHwndList, NtUserFindWindowEx, NtUserQueryWindow, NtUserGetForegroundWindow |
| Timing Functions | GetTickCount, GetTickCount64, GetLocalTime, GetSystemTime, NtQuerySystemTime, NtQueryPerformanceCounter |
| Debug Control | NtClose, OutputDebugString |
| Context Control | NtGetContextThread, NtSetContextThread, NtContinue, KiUserExceptionDispatcher |

### Injection Options

Controls how the ScyllaHide DLL is injected into the target process:

| Option | Description |
|--------|-------------|
| Normal Injection | Standard DLL injection method |
| Stealth Injection | More covert injection to avoid detection |
| Unload after DLLMain | Unloads the DLL after initialization to minimize footprint |

### Debugger-Specific Options

Options specific to certain debuggers:

| Option | Description |
|--------|-------------|
| BreakOnTLS | Break on TLS callbacks |
| FixOllyBugs | Fix common OllyDbg bugs |
| RemoveEPBreak | Remove entry point breakpoint |
| X64Fix | Apply x64-specific fixes |
| WindowTitle | Custom window title for the debugger |

### Exception Handling Options

Controls which exceptions are passed to the debugger:

| Option | Description |
|--------|-------------|
| Don't consume any | Don't handle any exceptions |
| Handle specific exceptions | Configure which exceptions should be handled |

Sources: [ConfigCollection/scylla_hide.ini](), [Scylla/Settings.h:12-99](), [ScyllaHideIDAProPlugin/IdaServerClient.cpp:35-80]()

## Configuration Interface

ScyllaHide provides user interfaces for configuring its behavior through the debugger plugins. These interfaces are consistent across different debugger platforms.

### Options Dialog

The Options dialog is the main interface for configuring ScyllaHide. It provides access to all configuration options and profile management.

```mermaid
flowchart TD
    subgraph "Options Dialog Structure"
        OptionsDialog["Options Dialog"]
        
        OptionsDialog --> PEBSection["PEB Modification Section"]
        OptionsDialog --> DLLSection["DLL Injection Section"]
        OptionsDialog --> HooksSection["API Hooks Section"]
        OptionsDialog --> TimingSection["Timing Hooks Section"]
        OptionsDialog --> ExceptionSection["Exception Handling Section"]
        OptionsDialog --> MiscSection["Miscellaneous Options"]
        OptionsDialog --> ProfileSection["Profile Management Section"]
        
        PEBSection --> PEB_Options["- BeingDebugged\n- HeapFlags\n- NtGlobalFlag\n- StartupInfo\n- OsBuildNumber"]
        HooksSection --> API_Hooks["- NtQueryInformationProcess\n- NtSetInformationThread\n- Many more..."]
        DLLSection --> Injection_Options["- Normal Injection\n- Stealth Injection\n- Unload after DLLMain"]
        ProfileSection --> ProfileDropdown["Profile Selection Dropdown"]
        ProfileSection --> NewProfileButton["Create New Profile Button"]
    end
```

The Options dialog is accessed from the debugger's menu and contains:

1. **PEB Modification Options**: Checkboxes for various PEB-related settings
2. **API Hooking Options**: Checkboxes for various API hooks
3. **DLL Injection Options**: Radio buttons for injection method
4. **Timing Function Options**: Checkboxes for timing-related hooks
5. **Profile Management**: Dropdown to select profiles and button to create new ones
6. **Miscellaneous Options**: Additional debugger-specific settings

### Attach Dialog

The Attach dialog provides a way to select a process to attach to for debugging.

```mermaid
flowchart TD
    AttachDialog["Attach Dialog"]
    PIDInput["Process ID Input (Hex/Dec)"]
    WindowFinder["Window Finder Tool"]
    ProcessDetails["Process Details (Title/Path)"]
    
    AttachDialog --> PIDInput
    AttachDialog --> WindowFinder
    AttachDialog --> ProcessDetails
    
    WindowFinder --> |"Click and drag"| SelectWindow["Select Window Visually"]
    SelectWindow --> |"Window found"| GetProcessInfo["Get Process Information"]
    GetProcessInfo --> ProcessDetails
    GetProcessInfo --> PIDInput
    
    PIDInput --> |"Manual entry"| GetProcessInfo
```

The Attach dialog features:

1. **Process ID Input**: Fields for entering process ID in hexadecimal or decimal
2. **Window Finder Tool**: A visual tool to select windows on screen
3. **Process Details**: Information about the selected process

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc:173-295](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc:173-305](), [PluginGeneric/AttachDialog.cpp]()

## Remote Debugging Configuration

ScyllaHide includes support for remote debugging through the IDA Server component, used when debugging with IDA Pro.

### Server Settings

The IDA Server configuration options include:

| Option | Description |
|--------|-------------|
| AutostartServer | Automatically start the local x64 server |
| ServerPort | The port for the IDA Server (default: 1337) |

### Server Communication

When using remote debugging with IDA, the settings are transferred from the IDA plugin to the ScyllaHide IDA Server, which then applies them to the debugged process.

```mermaid
sequenceDiagram
    participant IDAPlugin as "IDA Plugin"
    participant Settings as "Settings System"
    participant IDAClient as "IDA Server Client"
    participant IDAServer as "IDA Server"
    participant TargetProcess as "Target Process"
    
    IDAPlugin->>Settings: Load configuration
    Settings->>IDAPlugin: Return current profile
    IDAPlugin->>IDAClient: SendEventToServer(inject_dll, ProcessId)
    IDAClient->>IDAClient: Populate idaExchange structure
    IDAClient->>IDAServer: Send configuration data
    IDAServer->>TargetProcess: Apply hooks and settings
    IDAServer->>IDAClient: Return success/failure
    IDAClient->>IDAPlugin: Return result
```

The remote debugging configuration flow:

1. The IDA plugin loads settings from the INI file
2. When a debug event occurs, it calls `SendEventToServer`
3. The client populates the `IDA_SERVER_EXCHANGE` structure with current settings
4. The server receives the settings and applies them to the target process
5. The server returns success/failure status

Sources: [ConfigCollection/scylla_hide.ini:37-38](), [ScyllaHideIDAProPlugin/IdaServerClient.cpp](), [ScyllaHideIDAServer/IdaServerExchange.h]()

## Saving and Applying Configuration

Changes to the configuration can be:

1. **Applied immediately**: Using the "Apply" button to affect the current debugging session
2. **Saved to profile**: Automatically saved to the current profile
3. **Saved as new profile**: Using the "Create new profile..." button

Configuration changes are stored in the `scylla_hide.ini` file, located in the same directory as the plugin.

Sources: [Scylla/Settings.cpp:22-79]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ConfigCollection/scylla_hide.ini](ConfigCollection/scylla_hide.ini)
- [PluginGeneric/OptionsDialog.cpp](PluginGeneric/OptionsDialog.cpp)
- [Scylla/Resource.h](Scylla/Resource.h)
- [Scylla/Settings.cpp](Scylla/Settings.cpp)
- [Scylla/Settings.h](Scylla/Settings.h)
- [Scylla/Util.cpp](Scylla/Util.cpp)
- [Scylla/Util.h](Scylla/Util.h)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp)
- [ScyllaHideIDAProPlugin/IdaServerClient.cpp](ScyllaHideIDAProPlugin/IdaServerClient.cpp)
- [ScyllaHideIDAProPlugin/IdaServerClient.h](ScyllaHideIDAProPlugin/IdaServerClient.h)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp)
- [ScyllaHideIDAServer/IdaServerExchange.h](ScyllaHideIDAServer/IdaServerExchange.h)
- [ScyllaHideIDAServer/idaserver.cpp](ScyllaHideIDAServer/idaserver.cpp)
- [ScyllaHideIDAServer/idaserver.h](ScyllaHideIDAServer/idaserver.h)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp](ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp)

</details>



The Settings System in ScyllaHide is responsible for managing configuration options for all anti-anti-debugging features. It provides a profile-based system that allows users to save different configurations tailored to specific protectors (like VMProtect, Themida, etc.) and easily switch between them when debugging different applications.

## Overview of the Settings System

```mermaid
graph TD
    subgraph "Settings Management"
        INI["scylla_hide.ini"]
        Settings["scl::Settings Class"]
        Profile["Profile Structure"]
        PluginOptions["Options Dialog"]
    end

    subgraph "Integration"
        DebuggerPlugin["Debugger Plugins<br>(IDA/Olly/x64dbg)"]
        HookLibrary["HookLibrary"]
        HDDSTRUCT["HOOK_DLL_DATA Structure"]
    end

    INI <--> Settings
    Settings --> Profile
    Settings --> PluginOptions
    PluginOptions --> Settings
    Settings --> HDDSTRUCT
    HDDSTRUCT --> HookLibrary
    DebuggerPlugin --> Settings
    DebuggerPlugin --> HDDSTRUCT
```

Sources: 
- [Scylla/Settings.h:9-148](Scylla/Settings.h:9-148)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-50](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-50)
- [PluginGeneric/OptionsDialog.cpp:42-188](PluginGeneric/OptionsDialog.cpp:42-188)

## Settings Class Architecture

The `scl::Settings` class serves as the core of the settings system and provides methods for loading/saving configuration data and managing profiles.

```mermaid
classDiagram
    class Settings {
        -string ini_path_
        -vector~string~ profile_names_
        -string profile_name_
        -Profile profile_
        +Load(ini_file)
        +Save()
        +AddProfile(name)
        +SetProfile(name)
        +profile_names()
        +profile_name()
        +opts()
        +hook_dll_needed()
    }
    
    class Profile {
        +BOOL dllNormal
        +BOOL dllStealth
        +BOOL dllUnload
        +BOOL fixPebBeingDebugged
        +BOOL fixPebHeapFlags
        +BOOL fixPebNtGlobalFlag
        +BOOL hookNtQueryInformationProcess
        +BOOL hookNtSetInformationThread
        +BOOL hookGetTickCount
        +BOOL hookGetTickCount64
        +...and many more options
    }
    
    Settings o-- Profile : Contains
```

Sources:
- [Scylla/Settings.h:12-148](Scylla/Settings.h:12-148)
- [Scylla/Settings.cpp:12-57](Scylla/Settings.cpp:12-57)

### Profile Structure

The Profile structure contains boolean flags for all configurable anti-anti-debugging features:

1. **PEB-related options**:
   - `fixPebBeingDebugged`
   - `fixPebHeapFlags`
   - `fixPebNtGlobalFlag`
   - `fixPebStartupInfo`
   - `fixPebOsBuildNumber`

2. **API hooking options**:
   - NT API hooks (NtQueryInformationProcess, NtSetInformationThread, etc.)
   - User32 API hooks (NtUserBlockInput, NtUserFindWindowEx, etc.)
   - Timing function hooks (GetTickCount, GetLocalTime, etc.)

3. **DLL injection options**:
   - `dllNormal`
   - `dllStealth`
   - `dllUnload`

4. **Exception handling options**:
   - `handleExceptionPrint`
   - `handleExceptionRip`
   - `handleExceptionBreakpoint`
   - And others

5. **Debugger-specific options**:
   - OllyDbg options (ollyRemoveEpBreak, ollyFixBugs, etc.)
   - IDA options (idaAutoStartServer, idaServerPort)

Sources:
- [Scylla/Settings.h:12-76](Scylla/Settings.h:12-76)
- [PluginGeneric/OptionsDialog.cpp:89-186](PluginGeneric/OptionsDialog.cpp:89-186)

## Configuration File Format

The settings are stored in an INI file named `scylla_hide.ini`. This file consists of multiple sections:

1. **SETTINGS section**: Contains general settings like the currently active profile
2. **Profile sections**: Each named after a profile, containing the specific anti-anti-debugging options for that profile

Sample INI file structure:

```ini
[SETTINGS]
CurrentProfile=VMProtect x86/x64

[VMProtect x86/x64]
DLLNormal=1
DLLStealth=0
DLLUnload=0
GetLocalTimeHook=0
GetSystemTimeHook=0
...

[Basic]
DLLNormal=1
DLLStealth=0
...
```

The INI file ships with several predefined profiles for common protectors:
- VMProtect x86/x64
- Obsidium x86/x64
- Themida x86/x64
- Armadillo x86
- Basic
- Disabled

Sources:
- [ConfigCollection/scylla_hide.ini:1-315](ConfigCollection/scylla_hide.ini:1-315)
- [Scylla/Settings.cpp:6-10](Scylla/Settings.cpp:6-10)

## Loading and Saving Settings

### Settings Loading Process

```mermaid
sequenceDiagram
    participant DP as "Debugger Plugin"
    participant SC as "scl::Settings"
    participant INI as "scylla_hide.ini"
    
    Note over DP: Initialize plugin
    DP->>SC: Load(iniPath)
    SC->>INI: IniLoadSectionNames()
    INI-->>SC: Return all section names
    SC->>INI: IniLoadString("SETTINGS", "CurrentProfile", ...)
    INI-->>SC: Return current profile name
    SC->>SC: LoadProfile(iniPath, profileName, &profile_)
    SC->>INI: Multiple IniLoadNum/IniLoadString calls
    INI-->>SC: Return profile settings
    Note over SC: Settings loaded successfully
    DP->>DP: Use settings for configuration
```

Sources:
- [Scylla/Settings.cpp:12-20](Scylla/Settings.cpp:12-20)
- [Scylla/Settings.cpp:60-133](Scylla/Settings.cpp:60-133)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:236-237](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:236-237)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:372-372](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:372-372)

### Settings Saving Process

The `Save` method writes the current profile settings back to the INI file:

```mermaid
sequenceDiagram
    participant DP as "Debugger Plugin"
    participant SC as "scl::Settings"
    participant INI as "scylla_hide.ini"
    
    Note over DP: User changes settings
    DP->>SC: Save()
    SC->>SC: Check if file exists
    SC->>INI: SaveProfile(iniPath, profileName, &profile_)
    SC->>INI: Multiple IniSaveNum/IniSaveString calls
    Note over INI: Settings saved successfully
```

Sources:
- [Scylla/Settings.cpp:22-37](Scylla/Settings.cpp:22-37)
- [Scylla/Settings.cpp:135-208](Scylla/Settings.cpp:135-208)
- [PluginGeneric/OptionsDialog.cpp:256-256](PluginGeneric/OptionsDialog.cpp:256-256)

## Profile Management

The Settings class provides methods to manage profiles:

1. **Loading a profile**: `SetProfile(name)` switches to a different profile and loads its settings
2. **Adding a profile**: `AddProfile(name)` creates a new profile
3. **Accessing profiles**: `profile_names()` returns the list of available profiles

```mermaid
sequenceDiagram
    participant UI as "Options Dialog"
    participant SC as "scl::Settings"
    participant INI as "scylla_hide.ini"
    
    Note over UI: User selects a profile
    UI->>SC: SetProfile(profileName)
    SC->>INI: IniSaveString("SETTINGS", "CurrentProfile", profileName)
    SC->>SC: LoadProfile(iniPath, profileName, &profile_)
    SC->>INI: Multiple IniLoadNum/IniLoadString calls
    
    Note over UI: User creates a new profile
    UI->>SC: AddProfile(newProfileName)
    SC->>SC: Add to profile_names_
    UI->>SC: SetProfile(newProfileName)
    SC->>INI: IniSaveString("SETTINGS", "CurrentProfile", newProfileName)
```

Sources:
- [Scylla/Settings.cpp:39-57](Scylla/Settings.cpp:39-57)
- [PluginGeneric/OptionsDialog.cpp:612-674](PluginGeneric/OptionsDialog.cpp:612-674)

## Integration with the UI

The settings system integrates with the Options Dialog UI, allowing users to configure all anti-anti-debugging features through a graphical interface.

### Options Dialog

The Options Dialog shows all available settings and allows users to:
- Select an existing profile
- Create a new profile
- Modify settings
- Save settings

The dialog connects UI controls to the settings in the Profile structure, updating the `g_settings` object when the user makes changes.

```mermaid
graph TD
    subgraph "UI Components"
        Dialog["Options Dialog"]
        ProfileCombo["Profile Combobox"]
        CategoryGroups["Setting Categories"]
        SaveButton["Save Button"]
        ApplyButton["Apply Button"]
        Tooltips["Tooltips"]
    end
    
    subgraph "Settings Management"
        Settings["g_settings Object"]
        INI["scylla_hide.ini"]
    end
    
    Dialog --> ProfileCombo
    Dialog --> CategoryGroups
    Dialog --> SaveButton
    Dialog --> ApplyButton
    Dialog --> Tooltips
    
    ProfileCombo --> Settings
    CategoryGroups --> Settings
    SaveButton --> Settings
    ApplyButton --> Settings
    
    Settings <--> INI
```

Sources:
- [PluginGeneric/OptionsDialog.cpp:573-702](PluginGeneric/OptionsDialog.cpp:573-702)
- [PluginGeneric/OptionsDialog.cpp:259-571](PluginGeneric/OptionsDialog.cpp:259-571)

### Updating Options

The Options Dialog uses two main functions to interact with the settings:
- `UpdateOptions`: Reads settings from the `g_settings` object and updates UI controls
- `SaveOptions`: Reads the state of UI controls and updates the `g_settings` object

These functions ensure that the UI reflects the current settings and that user changes are properly saved.

Sources:
- [PluginGeneric/OptionsDialog.cpp:89-186](PluginGeneric/OptionsDialog.cpp:89-186)
- [PluginGeneric/OptionsDialog.cpp:188-257](PluginGeneric/OptionsDialog.cpp:188-257)

## Integration with Debugger Plugins

Each debugger plugin (IDA, OllyDbg, x64dbg, etc.) initializes its own `g_settings` object and loads settings from the INI file. The settings are used to configure which anti-anti-debugging features to enable when injecting the hook DLL.

### Initialization in Plugins

```mermaid
graph TD
    subgraph "Plugin Initialization"
        DllMain["DllMain/pluginit"]
        GetModulePath["Get Module Path"]
        BuildPaths["Build Paths to Files"]
        LoadSettings["Load Settings"]
    end
    
    subgraph "Debugging"
        DebugEvent["Debug Event Handler"]
        ReadSettings["Read Settings"]
        ConfigureHooks["Configure Hooks"]
        Inject["Inject DLL"]
    end
    
    DllMain --> GetModulePath
    GetModulePath --> BuildPaths
    BuildPaths --> LoadSettings
    
    DebugEvent --> ReadSettings
    ReadSettings --> ConfigureHooks
    ConfigureHooks --> Inject
```

Code examples of initialization in different plugins:

- **x64dbg Plugin**:
  ```cpp
  g_settings.Load(g_scyllaHideIniPath.c_str());
  ```

- **IDA Plugin**:
  ```cpp
  g_settings.Load(g_scyllaHideIniPath.c_str());
  ```

- **IDA Server**:
  ```cpp
  void MapSettings() {
      g_settings.opts().dllUnload = idaExchange.UnloadDllAfterInjection;
      g_settings.opts().dllNormal = idaExchange.DllInjectNormal;
      // ... many more mappings
  }
  ```

Sources:
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:236-237](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:236-237)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:372-372](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:372-372)
- [ScyllaHideIDAServer/idaserver.cpp:145-182](ScyllaHideIDAServer/idaserver.cpp:145-182)

## Using Settings for Hook Configuration

The settings directly control which anti-anti-debugging features are enabled during injection. The `HOOK_DLL_DATA` structure is populated based on the settings and passed to the injection functions.

### Configuring HOOK_DLL_DATA

In each plugin, the HOOK_DLL_DATA structure is configured based on the settings before injection:

- **IDA Server**:
  ```cpp
  void MapSettings() {
      g_settings.opts().dllUnload = idaExchange.UnloadDllAfterInjection;
      // ... other mappings
  }
  ```

- **IDA Client**:
  ```cpp
  bool SendEventToServer(unsigned long notif_code, unsigned long ProcessId) {
      idaExchange.EnablePebBeingDebugged = g_settings.opts().fixPebBeingDebugged;
      // ... other mappings
      
      send(serverSock, (char*)&idaExchange, sizeof(IDA_SERVER_EXCHANGE), 0);
  }
  ```

Sources:
- [ScyllaHideIDAServer/idaserver.cpp:145-182](ScyllaHideIDAServer/idaserver.cpp:145-182)
- [ScyllaHideIDAProPlugin/IdaServerClient.cpp:43-80](ScyllaHideIDAProPlugin/IdaServerClient.cpp:43-80)

## Summary

The Settings System in ScyllaHide provides a flexible and user-friendly way to configure anti-anti-debugging features. It uses an INI file to store profiles with different configurations, allows users to switch between profiles, and integrates with the UI through the Options Dialog. Each debugger plugin loads its own settings from the INI file and uses them to configure which hooks to enable during injection.

The system's profile-based approach makes it easy to maintain different configurations for different protectors, and the centralized `scl::Settings` class provides a clean interface for accessing and modifying settings throughout the codebase.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/README.txt](3rdparty/README.txt)
- [PluginGeneric/AttachDialog.cpp](PluginGeneric/AttachDialog.cpp)
- [PluginGeneric/AttachDialog.h](PluginGeneric/AttachDialog.h)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc)
- [ScyllaHideIDAProPlugin/resource.h](ScyllaHideIDAProPlugin/resource.h)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc)
- [ScyllaHideOlly1Plugin/resource.h](ScyllaHideOlly1Plugin/resource.h)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc)
- [ScyllaHideOlly2Plugin/resource.h](ScyllaHideOlly2Plugin/resource.h)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc)
- [ScyllaHideX64DBGPlugin/resource.h](ScyllaHideX64DBGPlugin/resource.h)

</details>



This document covers the user interface components of ScyllaHide across its various debugger plugins. ScyllaHide provides a consistent user experience while adapting to the specific requirements of each supported debugging platform. For information about the actual configuration options and settings, see [Settings System](#5.1).

## Overview of UI Components

ScyllaHide offers two primary dialog interfaces across all its debugger plugins:

1. **Options Dialog** - Configures anti-anti-debugging features and injection settings
2. **Attach Dialog** - Selects processes to attach to with visual process finder tool

Each supported debugger (OllyDbg v1/v2, IDA Pro, x64dbg) has its own plugin with a slightly customized version of these interfaces, but the core functionality remains consistent.

```mermaid
flowchart TB
    subgraph "ScyllaHide UI Components"
        OptionsDialog["Options Dialog"]
        AttachDialog["Attach Dialog"]
        ProfileSystem["Profile System"]
        
        OptionsDialog -->|"Saves settings to"| ProfileSystem
        ProfileSystem -->|"Loads settings to"| OptionsDialog
    end
    
    subgraph "Debugger Integration"
        OllyPlugin["OllyDbg Plugins"]
        IDAPlugin["IDA Pro Plugin"]
        X64Plugin["x64dbg Plugin"]
        
        OllyPlugin & IDAPlugin & X64Plugin -->|"Provides UI for"| OptionsDialog
        OllyPlugin & IDAPlugin & X64Plugin -->|"Provides UI for"| AttachDialog
    end
```

Sources: 
- ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc
- ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc
- ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc
- ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc

## Options Dialog

The Options dialog is the primary interface for configuring ScyllaHide's anti-anti-debugging features. It's implemented as a modal dialog with multiple sections of checkbox options organized by functionality.

```mermaid
flowchart TD
    subgraph "Options Dialog UI"
        direction TB
        OptionsDialog["IDD_OPTIONS Dialog"] -->|"Contains"| Sections
        
        subgraph Sections
            direction TB
            PEBSection["Debugger Hiding Section"]
            DRxSection["DRx Protection Section"]
            DLLSection["DLL Injection Section"]
            TimingSection["Timing Hooks Section"]
            MiscSection["Misc Section"]
            ProfileSection["Profiles Section"]
        end
        
        PEBSection -->|"Contains"| PEBOptions["PEB Options:
        - BeingDebugged
        - HeapFlags
        - NtGlobalFlag
        - StartupInfo"]
        
        ProfileSection -->|"Contains"| ProfileControls["Profile Controls:
        - Profile dropdown
        - Create profile button"]
    end
```

Sources:
- ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc:221-379
- ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc:173-277

### Options Dialog Implementation

The Options dialog is defined in each plugin's resource file (`.rc`) with control identifiers defined in the corresponding `resource.h` file. The dialog implementation:

1. Organizes anti-debugging features into logical groups
2. Uses checkboxes for toggling individual protections
3. Provides profile management controls
4. Includes apply/ok buttons for immediate or deferred settings application

While each plugin implements its own version of the dialog, the core layout and functionality remain consistent, with only debugger-specific options differing between implementations.

#### IDA Pro Specific UI Elements

The IDA Pro plugin includes additional UI elements for configuring the remote server:

- Server port input field
- Autostart local x64 server option
- Update-Check button

Sources:
- ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc:255-263

## Attach Dialog

The Attach dialog provides a user-friendly interface for selecting processes to attach to. Its signature feature is a visual process finder tool (bullseye icon) that allows users to select processes by clicking on their windows.

```mermaid
flowchart TD
    subgraph "Attach Dialog UI"
        direction TB
        AttachDialog["IDD_ATTACH Dialog"] -->|"Contains"| Controls
        
        subgraph Controls
            PIDHex["PID (hex) input - IDC_PIDHEX"]
            PIDDec["PID (decimal) input - IDC_PIDDEC"]
            FinderTool["Finder Tool - IDC_ICON_FINDER"]
            ExePath["EXE path display - IDC_EXEPATH"]
            Title["Window title display - IDC_TITLE"]
            AttachButton["Attach button - IDOK"]
            CancelButton["Cancel button - IDCANCEL"]
        end
    end
    
    subgraph "Finder Tool Workflow"
        direction LR
        Click["Click on Finder Tool"] -->|"Activates"| MouseCapture["Mouse Capture Mode"]
        MouseCapture -->|"Changes cursor"| SelectWindow["Select Window"]
        SelectWindow -->|"Finds process"| GetProcessInfo["Get Process Info"]
        GetProcessInfo -->|"Displays"| UpdateUI["Update Dialog UI"]
    end
```

Sources:
- ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc:83-115
- PluginGeneric/AttachDialog.cpp:149-320

### Attach Dialog Implementation

The Attach dialog is implemented in `PluginGeneric/AttachDialog.cpp` with the dialog procedure `AttachProc()`. Key functionality includes:

- Process selection via direct PID input (hex or decimal)
- Visual process finder tool that:
  - Changes cursor to a target/bullseye when activated
  - Temporarily hides the debugger window
  - Allows selecting a process window visually
  - Retrieves and displays process information
- Automatic display of executable path and window title information
- Validation of window selection to prevent selecting invalid windows

The window finder tool is particularly useful for identifying processes visually when the process ID is unknown. It works by capturing mouse events and identifying windows under the cursor.

```
Dialog workflow:
1. User enters PID directly or uses the finder tool
2. ScyllaHide retrieves and displays process information
3. User clicks "Attach" to attach the debugger to the selected process
```

Sources:
- PluginGeneric/AttachDialog.cpp:47-321
- PluginGeneric/AttachDialog.h:1-5

## UI Control Flow

The following diagram illustrates how users typically interact with ScyllaHide's UI components:

```mermaid
sequenceDiagram
    actor User
    participant PluginMenu as "Debugger Plugin Menu"
    participant OptionsDialog as "Options Dialog"
    participant AttachDialog as "Attach Dialog"
    participant Debugger as "Debugger"
    participant Target as "Target Process"
    
    User->>PluginMenu: Open ScyllaHide menu
    
    alt Configure ScyllaHide
        User->>PluginMenu: Select "Options"
        PluginMenu->>OptionsDialog: Open dialog
        User->>OptionsDialog: Configure settings
        User->>OptionsDialog: Save profile (optional)
        User->>OptionsDialog: Click OK
        OptionsDialog->>Debugger: Apply settings
    else Attach to process
        User->>PluginMenu: Select "Attach"
        PluginMenu->>AttachDialog: Open dialog
        
        alt Enter PID directly
            User->>AttachDialog: Enter PID
            AttachDialog->>AttachDialog: Display process info
        else Use finder tool
            User->>AttachDialog: Click finder tool
            AttachDialog->>AttachDialog: Hide debugger window
            User->>AttachDialog: Select window on screen
            AttachDialog->>AttachDialog: Show debugger window
            AttachDialog->>AttachDialog: Display process info
        end
        
        User->>AttachDialog: Click "Attach"
        AttachDialog->>Debugger: Attach to process
        Debugger->>Target: Inject ScyllaHide
    end
```

Sources:
- PluginGeneric/AttachDialog.cpp:149-320
- ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc

## User Interface Integration Points

Each debugger plugin integrates ScyllaHide's UI into the host debugger's menu system, providing access to the Options and Attach dialogs. The implementation differs slightly depending on the debugger's plugin API:

| Debugger | Menu Location | Menu Items |
|----------|---------------|------------|
| OllyDbg v1 | Plugins menu | Options, Attach |
| OllyDbg v2 | Plugins menu | Options, Attach |
| IDA Pro | Debugger menu | Options, Attach |
| x64dbg | Plugins menu | Options, Attach |

When the user selects a menu item, the plugin displays the corresponding dialog. Upon confirmation (OK/Attach button), the plugin applies the settings or attaches to the selected process, invoking the core ScyllaHide functionality.

## Resource System

ScyllaHide's UI resources are defined in resource script (`.rc`) files for each plugin:

- `ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.rc` - OllyDbg v1 resources
- `ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.rc` - OllyDbg v2 resources
- `ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.rc` - IDA Pro resources
- `ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.rc` - x64dbg resources

These files define dialogs, controls, bitmaps, and cursors used by the UI. Control identifiers are defined in the corresponding `resource.h` files.

```mermaid
classDiagram
    class ResourceSystem {
        +Dialog Templates
        +Bitmaps
        +Cursors
        +String Resources
    }
    
    class DialogResources {
        +IDD_OPTIONS
        +IDD_ATTACH
    }
    
    class BitmapResources {
        +IDB_FINDERFILLED
        +IDB_FINDEREMPTY
    }
    
    class CursorResources {
        +IDC_CURSOR_SEARCH_WINDOW
    }
    
    ResourceSystem *-- DialogResources
    ResourceSystem *-- BitmapResources
    ResourceSystem *-- CursorResources
```

Sources:
- ScyllaHideOlly1Plugin/resource.h:9-205
- ScyllaHideIDAProPlugin/resource.h:9-205
- ScyllaHideOlly2Plugin/resource.h:9-205
- ScyllaHideX64DBGPlugin/resource.h:9-205

## Summary

ScyllaHide provides a consistent user interface across different debugger plugins through the Options dialog for configuration and the Attach dialog for process selection. The UI components are implemented using standard Windows dialog resources, with the Options dialog focused on configuring anti-debugging techniques and the Attach dialog providing an intuitive way to select processes to attach to. The profile system allows users to save and load different configurations, making it easy to reuse settings for different applications.

While the core UI functionality remains consistent across plugins, each plugin adapts to its host debugger's specific integration points and includes any debugger-specific options when necessary.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Documentation/ScyllaHideDocumentation.tex](Documentation/ScyllaHideDocumentation.tex)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters)
- [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters](ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters](ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters)
- [changelog.txt](changelog.txt)
- [release.bat](release.bat)

</details>



This guide provides essential information for developers who want to build, modify, or extend ScyllaHide. It covers the build system requirements, compilation process, project architecture, and guidance for creating new plugins. For information about specific anti-debugging techniques implemented in ScyllaHide, see [Anti-Debugging Techniques](#4).

## Build Environment Setup

### Requirements

To build ScyllaHide from source, you'll need:

- **Visual Studio 2019** (recommended) or newer
- **Windows SDK**
- **C++ Development Tools**
- **Optional: VC++ 14.27 toolchain** (required for Windows XP compatibility)

The build system uses MSBuild to compile both 32-bit and 64-bit configurations.

### Build Process

ScyllaHide uses a batch script (`release.bat`) to streamline the build process:

```mermaid
flowchart TD
    subgraph "Build Process"
        init["Initialize Environment"]
        detect["Detect Visual Studio"]
        xpTools["Install XP Toolchain (if needed)"]
        build32["Build Win32 Configuration"]
        build64["Build x64 Configuration"]
        structure["Create Release Directory Structure"]
        copy["Copy Files to Appropriate Locations"]
    end

    init --> detect
    detect --> xpTools
    xpTools --> build32
    build32 --> build64
    build64 --> structure
    structure --> copy
```

To build ScyllaHide:

1. Clone the repository
2. Open a Visual Studio Developer Command Prompt
3. Run `release.bat`

The script will:
- Detect your Visual Studio installation
- Install required toolchain components if missing (for XP support)
- Build both 32-bit and 64-bit configurations
- Create the release directory structure
- Copy all required files to their correct locations

Sources: [release.bat:1-143](), [.github/workflows/build.yml:1-54]()

## Project Architecture

ScyllaHide follows a modular architecture pattern with core components and debugger-specific plugins:

```mermaid
flowchart TD
    subgraph "Core Libraries"
        HookLib["HookLibrary<br>Anti-debugging implementation"]
        InjectorCLI["InjectorCLI<br>DLL injection system"]
    end

    subgraph "Generic Components"
        Injector["Injector<br>Generic injection functions"]
        OptionsDialog["OptionsDialog<br>Configuration UI"]
        AttachDialog["AttachDialog<br>Process attachment"]
    end

    subgraph "Debugger Plugins"
        Olly1["OllyDbg v1 Plugin"]
        Olly2["OllyDbg v2 Plugin"]
        IDA["IDA Pro Plugin"]
        IDAServer["IDA Server"]
        x64dbg["x64dbg Plugin"]
        TE["TitanEngine Plugin"]
        Generic["Generic Plugin"]
    end

    HookLib <--> InjectorCLI
    
    InjectorCLI --> Injector
    Injector --> Olly1 & Olly2 & IDA & x64dbg & TE & Generic
    OptionsDialog --> Olly1 & Olly2 & IDA & x64dbg & TE & Generic
    AttachDialog --> Olly1 & Olly2 & IDA & x64dbg & TE & Generic
    
    IDA <--> IDAServer
```

### Directory Structure

After building, the following directory structure is created:

| Directory | Contents |
|-----------|----------|
| `Release/` | Root directory with shared components |
| `Release/Olly1/` | OllyDbg v1 plugin and dependencies |
| `Release/Olly2/` | OllyDbg v2 plugin and dependencies |
| `Release/IDA/` | IDA Pro plugin, server and dependencies |
| `Release/x64dbg/x32/plugins/` | x64dbg 32-bit plugin files |
| `Release/x64dbg/x64/plugins/` | x64dbg 64-bit plugin files |
| `Release/TitanEngine/` | TitanEngine plugin files |
| `Release/Generic/` | Generic plugin and dependencies |

Sources: [release.bat:92-142]()

## Creating New Plugins

To create a new plugin for ScyllaHide, you need to understand the plugin architecture and how it integrates with both the debugger and the core functionality.

### Plugin Architecture

ScyllaHide plugins follow a common structure:

```mermaid
flowchart TD
    subgraph "Plugin Components"
        PluginMain["Plugin Main<br>Entry point & debugger interface"]
        ExceptionHandler["Exception Handler<br>Manages exceptions"]
        UI["User Interface<br>Options & dialogs"]
    end

    subgraph "InjectorCLI Components"
        DynamicMapping["DynamicMapping<br>Maps DLL into process memory"]
        RemoteHook["RemoteHook<br>Remote API hooking"]
        ApplyHooking["ApplyHooking<br>Applies hooks"]
    end

    subgraph "Debugger API"
        DebuggerCallbacks["Debugger Callbacks<br>Event processing"]
        Menus["Menu Integration"]
        Windows["UI Windows"]
    end

    PluginMain --> DebuggerCallbacks
    PluginMain --> Menus
    PluginMain --> Injector["Injector.cpp<br>Handles injection"]
    Injector --> DynamicMapping & RemoteHook & ApplyHooking
    PluginMain --> ExceptionHandler
    UI --> Windows
    UI --> OptionsDialog["OptionsDialog.cpp<br>Settings UI"]
    UI --> AttachDialog["AttachDialog.cpp<br>Process attachment"]
```

### Required Steps

1. **Create a new project**: Use one of the existing plugins as a template
2. **Include common components**:
   - `InjectorCLI/DynamicMapping.cpp`
   - `InjectorCLI/RemoteHook.cpp`
   - `InjectorCLI/ApplyHooking.cpp`
   - `PluginGeneric/Injector.cpp`
   - `PluginGeneric/OptionsDialog.cpp`
   - `PluginGeneric/AttachDialog.cpp`

3. **Implement debugger-specific interface**: Create appropriate entry points and event handlers for the target debugger
4. **Hook into debugger events**: Add code to detect process start/attach events to trigger the injection process

### Plugin Integration Example

Here's a simplified diagram of how plugins integrate with debuggers and the core functionality:

```mermaid
sequenceDiagram
    participant Debugger
    participant Plugin as ScyllaHide Plugin
    participant Core as ScyllaHide Core
    participant Target as Target Process

    Debugger->>Plugin: Debug event (process start/attach)
    Plugin->>Plugin: Load settings from INI
    Plugin->>Core: Call startInjection(pid, options)
    Core->>Target: Open process & suspend threads
    Core->>Target: Map HookLibrary DLL into memory
    Core->>Target: Configure hook settings (HOOK_DLL_DATA)
    Core->>Target: Initialize hooks
    Core->>Target: Resume threads
    Debugger->>Plugin: Continue debugging
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters:1-97](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters:1-94](), [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters:1-57]()

## Debugging and Testing Your Plugin

When developing new plugins or modifying existing ones, you should:

1. **Use a test application**: Create a simple application with known anti-debugging techniques
2. **Test with multiple configurations**: Verify functionality with different hook settings
3. **Debug the plugin**: Attach a second debugger to the first debugger to trace issues in the plugin itself

## Contributing Guidelines

When contributing to ScyllaHide:

1. **Follow existing code style**: Maintain consistent formatting and naming conventions
2. **Document changes**: Update relevant documentation for new features or modifications
3. **Test thoroughly**: Ensure changes work across all supported debuggers and platforms
4. **Build with `release.bat`**: Verify your changes build successfully with the release script

## Windows XP Compatibility

ScyllaHide maintains Windows XP compatibility in release builds through special toolchain requirements:

- Visual Studio 2019 with VC++ 14.27 toolchain
- Specific build flags set in project files

To build with XP support, the environment variable `USE_XP_TOOLCHAIN` must be set to `TRUE` (default in `release.bat`).

Sources: [release.bat:9-25]()

## License Information

ScyllaHide is licensed under the GNU General Public License v3. When modifying or extending ScyllaHide, ensure your changes comply with the GPL license requirements.

Sources: [LICENSE:1-675](), [README.md:18-19]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [3rdparty/distorm/distorm.vcxproj](3rdparty/distorm/distorm.vcxproj)
- [README.md](README.md)
- [Scylla/Scylla.vcxproj](Scylla/Scylla.vcxproj)
- [Scylla/Scylla.vcxproj.filters](Scylla/Scylla.vcxproj.filters)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj)
- [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj](ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj](ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj)
- [release.bat](release.bat)

</details>



This page documents the build system and process for compiling ScyllaHide from source code. The documentation covers requirements, project structure, build configurations, and release processes. For information about extending ScyllaHide with new plugins, see [Creating New Plugins](#6.2).

## Build Requirements

ScyllaHide requires the following tools and software to build:

- **Visual Studio 2019** with:
  - C++ desktop development workload
  - Windows 10 SDK
  - For XP compatibility: VC++ v14.27 toolchain (explained below)
- **Git** (for source code retrieval)
- **Windows 7 or later** (for building, though the compiled binaries support XP with the appropriate toolchain)

Sources: [release.bat:15-21](), [.github/workflows/build.yml:16-22]()

## Project Structure

ScyllaHide uses a Visual Studio solution with multiple projects. Each project represents a specific component of the system:

```mermaid
graph TD
    subgraph "Core Libraries"
        Scylla["Scylla (Static Library)"]
        Distorm["diStorm (3rd party disassembler)"]
    end
    
    subgraph "Plugins"
        Olly1["ScyllaHideOlly1Plugin.dll"]
        Olly2["ScyllaHideOlly2Plugin.dll"]
        IDA["ScyllaHideIDAProPlugin.plw"]
        TE["ScyllaHideTEPlugin"]
        X64["ScyllaHideX64DBGPlugin"]
        Generic["ScyllaHideGenericPlugin"]
    end
    
    subgraph "Components"
        IDAServer["ScyllaHideIDAServer"]
        Hook["HookLibrary"]
        Injector["InjectorCLI"]
    end
    
    Scylla --> Olly1 & Olly2 & IDA & TE & X64 & Generic & IDAServer & Hook & Injector
    Distorm --> Hook & Injector
    
    classDef project fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Scylla,Distorm,Olly1,Olly2,IDA,TE,X64,Generic,IDAServer,Hook,Injector project;
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj:1-114](), [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj:1-116](), [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj:1-116](), [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:1-161](), [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj:1-168](), [Scylla/Scylla.vcxproj:1-180]()

## Build Configuration System

ScyllaHide uses a hierarchical property system with shared property sheets to maintain consistent build settings across all projects.

```mermaid
graph TD
    UserProps["User Property Sheets<br>Microsoft.Cpp.$(Platform).user.props"]
    CommonProps["Common Property Sheet<br>scylla.props"]
    ConfigProps["Configuration Specific Properties<br>scylla.debug.props / scylla.release.props"]
    ProjectProps["Project Specific Properties<br>Within .vcxproj"]
    
    UserProps --> CommonProps
    CommonProps --> ConfigProps
    ConfigProps --> ProjectProps
    
    subgraph "Build Properties Flow"
        UserProps
        CommonProps
        ConfigProps
        ProjectProps
    end
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj:45-54](), [Scylla/Scylla.vcxproj:100-119]()

### Common Build Properties

All projects share these common properties:

| Property | Details |
|---------|---------|
| Character Set | Unicode (`CharacterSet>Unicode</CharacterSet>`) |
| Platform Toolset | v142 (Visual Studio 2019) |
| Spectre Mitigation | Disabled (`<SpectreMitigation>false</SpectreMitigation>`) |
| Windows Target Platform | Windows 10 (`<WindowsTargetPlatformVersion>10.0</WindowsTargetPlatformVersion>`) |
| XP Toolchain | Optional v14.27.29110 (`<VCToolsVersion Condition="'$(USE_XP_TOOLCHAIN)'!=''">14.27.29110</VCToolsVersion>`) |

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj:24-28](), [Scylla/Scylla.vcxproj:61-65]()

## Windows XP Compatibility

ScyllaHide maintains backward compatibility with Windows XP, which requires special build considerations:

1. Uses a specific older toolchain (v14.27) in Visual Studio 2019
2. The `release.bat` script handles the XP toolchain detection/installation automatically
3. Controlled via the `USE_XP_TOOLCHAIN` environment variable (defaults to TRUE for release builds)

```mermaid
flowchart TD
    start["Start Build"]
    checkEnv["Check USE_XP_TOOLCHAIN<br>Environment Variable"]
    findVS["Find Visual Studio 2019<br>Installation"]
    checkTool["Check if v14.27<br>Toolchain is Installed"]
    installTool["Install v14.27<br>Toolchain Components"]
    setupEnv["Setup VS Environment<br>with v14.27 Toolchain"]
    buildNormal["Build with<br>Standard Toolchain"]
    buildXP["Build with<br>XP Toolchain"]
    
    start --> checkEnv
    checkEnv -->|"TRUE (default)"| findVS
    checkEnv -->|"FALSE or unset"| buildNormal
    findVS --> checkTool
    checkTool -->|"Not Found"| installTool
    checkTool -->|"Found"| setupEnv
    installTool --> setupEnv
    setupEnv --> buildXP
```

Sources: [release.bat:9-83](), [.github/workflows/build.yml:19-21]()

## Building ScyllaHide

### Building with Visual Studio

1. Open `ScyllaHide.sln` in Visual Studio 2019
2. Select desired configuration (Debug/Release) and platform (Win32/x64)
3. Build the solution (F7 or Build → Build Solution)

### Building with the Release Script

The recommended way to build a complete release package is by using the included release script:

1. Open a Command Prompt
2. Navigate to the ScyllaHide source directory
3. Run `release.bat`

The script will:
1. Find Visual Studio installation
2. Ensure XP toolchain is available (installing if needed)
3. Build Win32 and x64 platforms in Release configuration
4. Create a Release directory with all binaries properly organized

```mermaid
flowchart TD
    start["Execute release.bat"]
    findVS["Find Visual Studio Tools<br>via vswhere.exe"]
    setupEnv["Setup Build Environment"]
    buildWin32["Build Win32 Platform"]
    buildX64["Build x64 Platform"]
    prepDir["Prepare Release Directory"]
    copyFiles["Copy Files to<br>Destination Folders"]
    finish["Finished Release Package"]
    
    start --> findVS
    findVS --> setupEnv
    setupEnv --> buildWin32
    buildWin32 --> buildX64
    buildX64 --> prepDir
    prepDir --> copyFiles
    copyFiles --> finish
    
    subgraph "Release Process"
        findVS
        setupEnv
        buildWin32
        buildX64
        prepDir
        copyFiles
    end
```

Sources: [release.bat:86-143]()

## Release Output Structure

The release script produces the following directory structure:

```
Release/
├── IDA/                   # IDA Pro plugin files
├── Olly1/                 # OllyDbg v1 plugin files
├── Olly2/                 # OllyDbg v2 plugin files
├── TitanEngine/           # TitanEngine plugin files
├── Generic/               # Generic plugin files
├── x64dbg/                # x64dbg plugin files
│   ├── x32/plugins/       # 32-bit plugin
│   └── x64/plugins/       # 64-bit plugin
├── HookLibraryx86.dll     # 32-bit hook library
├── HookLibraryx64.dll     # 64-bit hook library
├── InjectorCLIx86.exe     # 32-bit injector
├── InjectorCLIx64.exe     # 64-bit injector
└── various config files   # Configuration files
```

Sources: [release.bat:93-142]()

## CI/CD Pipeline

ScyllaHide uses GitHub Actions for continuous integration and automated builds.

```mermaid
flowchart TD
    trigger["Push or Pull Request<br>Triggers Workflow"]
    setup["Setup Windows 2019<br>Build Environment"]
    checkout["Checkout Repository"]
    setupVS["Setup Visual Studio<br>Environment"]
    build["Execute release.bat"]
    artifact["Create Timestamped<br>Build Artifact"]
    tagCheck["Check if<br>Release Tag"]
    createZip["Create ZIP Archive"]
    publish["Publish GitHub Release"]
    
    trigger --> checkout
    checkout --> setupVS
    setupVS --> build
    build --> artifact
    artifact --> tagCheck
    tagCheck -->|"Tagged Commit"| createZip
    createZip --> publish
    tagCheck -->|"Regular Commit"| finish["Finish"]
```

The CI pipeline:
1. Runs on Windows 2019 runner
2. Checks out the repository with full history
3. Sets up Visual Studio environment
4. Builds the project using `release.bat`
5. Uploads artifacts with timestamp
6. For tagged commits, creates a GitHub release with the built package

Sources: [.github/workflows/build.yml:1-54]()

## Building Special Configurations

### Debug Builds

Debug builds are only supported through Visual Studio directly, not through the release script.

### Platform-Specific Builds

Projects support the following platform configurations:
- Win32 (x86) - All components
- x64 - Supported by HookLibrary, InjectorCLI, and some plugins

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj:3-12](), [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj:3-20]()

## Troubleshooting

Common build issues and solutions:

| Issue | Solution |
|-------|----------|
| Missing v14.27 toolchain | Install it through Visual Studio Installer or let `release.bat` install it automatically |
| Build fails with "MSBuild not found" | Ensure Visual Studio 2019 is properly installed |
| Windows XP compatibility issues | Ensure `USE_XP_TOOLCHAIN` is set to TRUE and v14.27 toolchain is installed |

Sources: [release.bat:62-83]()

---

# Page: Creating New Plugins

# Creating New Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PluginGeneric/OptionsDialog.cpp](PluginGeneric/OptionsDialog.cpp)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp)
- [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.vcxproj.filters)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp)
- [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.vcxproj.filters)
- [ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters](ScyllaHideIDAServer/ScyllaHideIDAServer.vcxproj.filters)
- [ScyllaHideIDAServer/idaserver.cpp](ScyllaHideIDAServer/idaserver.cpp)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp)
- [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.vcxproj.filters)
- [ScyllaHideOlly1Plugin/olly1patches.cpp](ScyllaHideOlly1Plugin/olly1patches.cpp)
- [ScyllaHideOlly1Plugin/olly1patches.h](ScyllaHideOlly1Plugin/olly1patches.h)
- [ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters](ScyllaHideOlly2Plugin/ScyllaHideOlly2Plugin.vcxproj.filters)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp](ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp)
- [ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters](ScyllaHideTEPlugin/ScyllaHideTEPlugin.vcxproj.filters)
- [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp)

</details>



This guide describes how to create new debugging platform plugins for ScyllaHide. It covers the essential components required for integrating ScyllaHide's anti-anti-debugging capabilities with other debugging platforms beyond the ones currently supported. For information on using existing plugins or details about the core anti-debugging techniques, see [Core Components](#2) and [Debugger Plugins](#3).

## Plugin Architecture Overview

ScyllaHide follows a modular design where plugins provide the integration between various debugging platforms and the core anti-debugging functionality implemented in the Hook Library component. Each plugin is responsible for:

1. Interfacing with the host debugger's API
2. Handling debug events to inject the Hook Library at the right time
3. Providing user interface elements for configuration
4. Managing settings and configuration persistence

```mermaid
graph TD
    subgraph "ScyllaHide Architecture"
        Core["Core Components"]
        HookLib["HookLibrary (Anti-Debug Implementation)"]
        Injector["InjectorCLI (DLL Injection)"]
        
        subgraph "Plugin Layer"
            PluginGeneric["Generic Plugin Utilities"]
            NewPlugin["New Custom Plugin"]
            ExistingPlugins["Existing Plugins (OllyDbg, IDA, x64dbg, etc.)"]
        end
        
        Core --> HookLib
        Core --> Injector
        
        PluginGeneric --> Injector
        NewPlugin --> PluginGeneric
        ExistingPlugins --> PluginGeneric
    end
    
    subgraph "Host Debuggers"
        DebuggerAPI["Debugger API"]
        DebugEvents["Debug Events"]
        UserInterface["Debugger UI"]
    end
    
    NewPlugin --> DebuggerAPI
    NewPlugin --> DebugEvents
    NewPlugin --> UserInterface
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp), [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp), [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp)

## Required Plugin Components

Every ScyllaHide plugin requires several essential components to properly integrate with both the host debugger and ScyllaHide's core functionality:

```mermaid
classDiagram
    class "Plugin Main" {
        +Initialize()
        +ProcessDebugEvents()
        +ShowOptions()
        +HandlePluginMenu()
        +Cleanup()
    }

    class "Global Data" {
        +g_settings: scl::Settings
        +g_log: scl::Logger
        +g_scyllaHideDllPath: std::wstring
        +g_hdd: HOOK_DLL_DATA
        +ProcessId: DWORD
        +bHooked: bool
    }

    class "Debugger Integration" {
        +RegisterCallbacks()
        +HandleDebugEvents()
        +InterfaceWithDebugger()
    }

    class "UI Components" {
        +OptionsDialog
        +AttachDialog
        +MenuEntries
    }

    class "Injection Logic" {
        +CheckInjectionStatus()
        +StartInjection()
        +ApplyHooks()
    }

    "Plugin Main" --> "Global Data"
    "Plugin Main" --> "Debugger Integration"
    "Plugin Main" --> "UI Components"
    "Plugin Main" --> "Injection Logic"
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:36-50](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:36-50), [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-61](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-61)

### 1. Global Data Structures

All ScyllaHide plugins share common global data structures that need to be included:

```
scl::Settings g_settings;                // Settings object for managing configuration
scl::Logger g_log;                      // Logger for debug information
std::wstring g_scyllaHideDllPath;       // Path to HookLibrary DLL
std::wstring g_scyllaHideIniPath;       // Path to settings INI file
HOOK_DLL_DATA g_hdd;                    // Holds configuration data for the HookLibrary
DWORD ProcessId;                        // Process ID of the debugged target
bool bHooked;                          // Flag indicating if hooks have been applied
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:36-50](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:36-50), [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-61](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:47-61), [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:38-50](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:38-50)

### 2. Core Initialization

Every plugin must implement initialization code that:

1. Determines the paths to the HookLibrary DLL and configuration files
2. Sets up logging
3. Loads settings from the INI file
4. Registers with the host debugger

Here's an example from the x64dbg plugin's initialization function:

```
// From DllMain or initialization function
auto wstrPath = scl::GetModuleFileNameW(hInstDLL);
wstrPath.resize(wstrPath.find_last_of(L'\\') + 1);

g_scyllaHideDllPath = wstrPath + g_scyllaHideDllFilename;
g_scyllaHideIniPath = wstrPath + scl::Settings::kFileName;

auto log_file = wstrPath + scl::Logger::kFileName;
g_log.SetLogFile(log_file.c_str());
g_log.SetLogCb(scl::Logger::Info, LogCallback);
g_log.SetLogCb(scl::Logger::Error, LogCallback);

g_settings.Load(g_scyllaHideIniPath.c_str());
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:520-541](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:520-541), [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:288-309](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:288-309), [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:352-386](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:352-386)

## Implementing Host Debugger Interface

Each plugin must implement the specific interface required by its host debugger. This typically includes functions for initialization, handling debug events, menu creation, and cleanup.

### Host Debugger Integration Patterns

The following table shows the integration patterns for different debuggers:

| Debugger | Key Interface Functions | Integration Method |
|----------|-------------------------|-------------------|
| OllyDbg v1 | `_ODBG_Plugindata`, `_ODBG_Plugininit`, `_ODBG_Pluginmainloop` | Implement exported functions for plugin registration and event handling |
| OllyDbg v2 | `ODBG2_Pluginquery`, `ODBG2_Plugininit`, `ODBG2_Pluginmainloop` | Implement exported functions for plugin registration and event handling |
| IDA Pro | `IDAP_init`, `IDAP_run`, `IDAP_term`, `plugin_t PLUGIN` | Implement exported functions and export a plugin_t structure |
| x64dbg | `pluginit`, `plugsetup` | Register callbacks with `_plugin_registercallback` |
| TitanEngine | `TitanRegisterPlugin`, `TitanDebuggingCallBack` | Implement exported callback functions |
| Generic | `ScyllaHideInit`, `ScyllaHideDebugLoop`, `ScyllaHideReset` | Implement exported functions for manual integration |

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:202-256](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:202-256), [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:304-326](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:304-326), [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:217-256](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:217-256), [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:107-117](ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:107-117)

## Debug Event Handling

A critical aspect of plugin functionality is properly handling debug events to inject the HookLibrary DLL at the appropriate time. The following patterns are used across existing plugins:

```mermaid
sequenceDiagram
    participant HD as "Host Debugger"
    participant DP as "Debug Plugin"
    participant HI as "Hook Injector"
    participant TP as "Target Process"
    
    HD->>DP: Debug Event (Process Start)
    DP->>DP: Initialize Hook Data
    DP->>DP: Store ProcessId
    
    HD->>DP: Debug Event (Breakpoint)
    alt First Breakpoint (not hooked yet)
        DP->>DP: ReadNtApiInformation
        DP->>HI: startInjection(processId, hookData, dllPath, true)
        HI->>TP: Inject HookLibrary
        DP->>DP: Set bHooked = true
    end
    
    HD->>DP: Debug Event (Load DLL)
    alt Already Hooked
        DP->>HI: startInjection(processId, hookData, dllPath, false)
        HI->>TP: Apply additional hooks
    end
    
    HD->>DP: Debug Event (Process Exit)
    DP->>DP: Reset state variables
```

Sources: [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:395-509](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:395-509), [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:130-208](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:130-208), [ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:56-105](ScyllaHideTEPlugin/ScyllaHideTEPlugin.cpp:56-105)

The key debug events to handle include:

1. **Process Creation/Start**: Initialize data structures and store the process ID
2. **First Breakpoint**: Typically used to trigger initial HookLibrary injection
3. **DLL Loading**: Apply additional hooks for newly loaded DLLs
4. **Process Exit**: Reset state variables

## UI Integration

Plugins should provide user interface elements for configuration and interaction. The primary UI components include:

1. **Options Dialog**: Allows users to configure anti-anti-debugging features
2. **Attach Dialog**: Provides an interface to attach to running processes
3. **Menu Entries**: Integration with the host debugger's menu system

### Menu Integration Example

Here's how the x64dbg plugin integrates with the debugger's menu system:

```
// Menu setup in x64dbg plugin
_plugin_menuaddentry(hMenu, MENU_OPTIONS, "&Options");
int hProfile = _plugin_menuadd(hMenu, "&Load Profile");

// Add profiles to menu
for (size_t i = 0; i < g_settings.profile_names().size(); i++)
{
    auto mbstrName = scl::wstr_conv().to_bytes(g_settings.profile_names()[i].c_str());
    _plugin_menuaddentry(hProfile, (int)i + MENU_MAX, mbstrName.c_str());
}

_plugin_menuaddseparator(hMenu);
_plugin_menuaddentry(hMenu, MENU_INJECTDLL, "&Inject DLL");
_plugin_menuaddseparator(hMenu);
_plugin_menuaddentry(hMenu, MENU_ATTACH, "&Attach process");
_plugin_menuaddseparator(hMenu);
_plugin_menuaddentry(hMenu, MENU_ABOUT, "&About");
```

Sources: [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:231-256](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:231-256), [ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:270-301](ScyllaHideOlly1Plugin/ScyllaHideOlly1Plugin.cpp:270-301)

### Options Dialog

All plugins use a common options dialog implementation from `PluginGeneric/OptionsDialog.cpp`. This dialog handles:

1. Displaying and configuring anti-anti-debugging options
2. Saving settings to the INI file
3. Managing profiles
4. Applying settings to the target process

To use the options dialog in your plugin, include `PluginGeneric/OptionsDialog.h` and call `DialogBoxW(hinst, MAKEINTRESOURCE(IDD_OPTIONS), hwnd, &OptionsDlgProc)`.

Sources: [PluginGeneric/OptionsDialog.cpp:59-188](PluginGeneric/OptionsDialog.cpp:59-188), [ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:88](ScyllaHideX64DBGPlugin/ScyllaHideX64DBGPlugin.cpp:88)

## Creating a New Plugin: Step-by-Step Guide

### 1. Set Up Project Structure

Start by creating a new project with the following structure:

```
ScyllaHideNewPlugin/
├── ScyllaHideNewPlugin.cpp        // Main plugin code
├── ScyllaHideNewPlugin.h          // Header file
├── resource.h                     // Resource definitions
└── ScyllaHideNewPlugin.rc         // Resource script
```

### 2. Include Required Headers

```cpp
#include <Windows.h>
#include <Scylla/Logger.h>
#include <Scylla/Settings.h>
#include <Scylla/Util.h>
#include <Scylla/Version.h>

#include "..\PluginGeneric\Injector.h"
#include "..\PluginGeneric\OptionsDialog.h"
#include "..\PluginGeneric\AttachDialog.h"
```

### 3. Define Global Variables

```cpp
// Platform-specific HookLibrary file
#ifdef _WIN64
const WCHAR g_scyllaHideDllFilename[] = L"HookLibraryx64.dll";
#else
const WCHAR g_scyllaHideDllFilename[] = L"HookLibraryx86.dll";
#endif

// Global variables
scl::Settings g_settings;
scl::Logger g_log;
std::wstring g_scyllaHideDllPath;
std::wstring g_scyllaHideIniPath;

HOOK_DLL_DATA g_hdd;

// Plugin state variables
DWORD ProcessId = 0;
bool bHooked = false;
```

### 4. Implement Logger Callback

```cpp
static void LogCallback(const char *msg)
{
    // Log to your debugger's output window
    // Example for a console application:
    printf("[%s] %s\n", SCYLLA_HIDE_NAME_A, msg);
}
```

### 5. Implement Initialization

```cpp
BOOL InitializePlugin()
{
    // Get module path
    auto wstrPath = scl::GetModuleFileNameW(hYourModule);
    wstrPath.resize(wstrPath.find_last_of(L'\\') + 1);

    // Set file paths
    g_scyllaHideDllPath = wstrPath + g_scyllaHideDllFilename;
    g_scyllaHideIniPath = wstrPath + scl::Settings::kFileName;

    // Initialize logger
    auto log_file = wstrPath + scl::Logger::kFileName;
    g_log.SetLogFile(log_file.c_str());
    g_log.SetLogCb(scl::Logger::Info, LogCallback);
    g_log.SetLogCb(scl::Logger::Error, LogCallback);

    // Load settings
    g_settings.Load(g_scyllaHideIniPath.c_str());

    return TRUE;
}
```

### 6. Implement Debug Event Handler

```cpp
void HandleDebugEvent(const DEBUG_EVENT* debugEvent)
{
    switch (debugEvent->dwDebugEventCode)
    {
    case CREATE_PROCESS_DEBUG_EVENT:
    {
        ProcessId = debugEvent->dwProcessId;
        bHooked = false;
        ZeroMemory(&g_hdd, sizeof(HOOK_DLL_DATA));
        break;
    }
    case LOAD_DLL_DEBUG_EVENT:
    {
        if (bHooked)
        {
            startInjection(ProcessId, &g_hdd, g_scyllaHideDllPath.c_str(), false);
        }
        break;
    }
    case EXCEPTION_DEBUG_EVENT:
    {
        if (debugEvent->u.Exception.ExceptionRecord.ExceptionCode == STATUS_BREAKPOINT)
        {
            if (!bHooked)
            {
                ReadNtApiInformation(&g_hdd);
                bHooked = true;
                startInjection(ProcessId, &g_hdd, g_scyllaHideDllPath.c_str(), true);
            }
        }
        break;
    }
    case EXIT_PROCESS_DEBUG_EVENT:
    {
        ProcessId = 0;
        bHooked = false;
        break;
    }
    }
}
```

### 7. Implement Host Debugger Interface

The specific interface will depend on your target debugger. You need to:

1. Register your plugin with the debugger
2. Hook into debug events
3. Create menu entries
4. Show the options dialog when requested

### 8. Implement Menu Handler

```cpp
void HandleMenuSelection(int menuItemId)
{
    switch (menuItemId)
    {
    case MENU_OPTIONS:
        // Show options dialog
        DialogBoxW(hYourModule, MAKEINTRESOURCE(IDD_OPTIONS), hYourMainWindow, &OptionsDlgProc);
        break;
    case MENU_ATTACH:
        // Show attach dialog
        DialogBox(hYourModule, MAKEINTRESOURCE(IDD_ATTACH), hYourMainWindow, &AttachProc);
        break;
    // Handle other menu items...
    }
}
```

## Using the Generic Plugin Interface

For debuggers that don't fit the plugin models of existing supported platforms, ScyllaHide provides a generic plugin interface that can be used as a starting point:

```cpp
// Initialize the generic plugin
DLL_EXPORT void ScyllaHideInit(const WCHAR* Directory, LOGWRAPPER Logger, LOGWRAPPER ErrorLogger)
{
    // Set up paths, logging, and load settings
}

// Handle debug events
DLL_EXPORT void ScyllaHideDebugLoop(const DEBUG_EVENT* DebugEvent)
{
    // Process debug events and inject when appropriate
}

// Reset plugin state
DLL_EXPORT void ScyllaHideReset()
{
    // Reset internal state
}
```

This interface is designed for manual integration with debuggers that don't support a standard plugin architecture.

Sources: [ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:48-166](ScyllaHideGenericPlugin/ScyllaHideGenericPlugin.cpp:48-166)

## Additional Considerations

### Architecture Compatibility

When creating a plugin, consider the architecture (x86/x64) compatibility issues:

```cpp
#ifdef _WIN64
// 64-bit specific code
const WCHAR g_scyllaHideDllFilename[] = L"HookLibraryx64.dll";
#else
// 32-bit specific code
const WCHAR g_scyllaHideDllFilename[] = L"HookLibraryx86.dll";
#endif
```

For remote debugging scenarios, you may need to handle architecture differences between the debugger and the target process, as seen in the IDA Pro plugin and server.

Sources: [ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:132-186](ScyllaHideIDAProPlugin/ScyllaHideIDAProPlugin.cpp:132-186), [ScyllaHideIDAServer/idaserver.cpp:185-210](ScyllaHideIDAServer/idaserver.cpp:185-210)

### Error Handling

Implement proper error handling for scenarios such as:

1. Missing DLL files
2. Failed injection attempts
3. Connection issues (for remote debugging)
4. Permissions problems

Example:
```cpp
if (!scl::FileExistsW(g_scyllaHideDllPath.c_str()))
{
    g_log.LogError(L"HookLibrary DLL not found: %s", g_scyllaHideDllPath.c_str());
    // Handle error...
}
```

Sources: [ScyllaHideIDAServer/idaserver.cpp:36-59](ScyllaHideIDAServer/idaserver.cpp:36-59)

## Conclusion

Creating a new plugin for ScyllaHide involves integrating with the host debugger's API while leveraging ScyllaHide's common plugin utilities. By following the patterns established in existing plugins, you can create a seamless integration between ScyllaHide's anti-anti-debugging capabilities and your target debugging platform.

The key aspects to focus on are:
1. Proper initialization and path setup
2. Debug event handling for timely injection
3. User interface integration for configuration
4. Error handling and architecture compatibility

With these considerations in mind, you can extend ScyllaHide's capabilities to additional debugging platforms.
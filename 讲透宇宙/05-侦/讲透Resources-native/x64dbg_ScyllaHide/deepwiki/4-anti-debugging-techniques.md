<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/ScyllaHide · page 4 Anti-Debugging Techniques · fetched 2026-11-16 -->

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


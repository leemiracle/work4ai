<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/ScyllaHide · page 1 ScyllaHide Overview · fetched 2026-11-16 -->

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


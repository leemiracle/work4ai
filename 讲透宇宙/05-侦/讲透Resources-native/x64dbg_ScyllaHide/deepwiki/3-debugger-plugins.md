<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/ScyllaHide · page 3 Debugger Plugins · fetched 2026-11-16 -->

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


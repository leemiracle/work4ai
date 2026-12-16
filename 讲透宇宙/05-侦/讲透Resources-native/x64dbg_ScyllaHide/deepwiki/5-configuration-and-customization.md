<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/ScyllaHide · page 5 Configuration and Customization · fetched 2026-11-16 -->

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


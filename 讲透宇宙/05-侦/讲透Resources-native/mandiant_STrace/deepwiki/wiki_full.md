# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)
- [blog/Script.txt](blog/Script.txt)

</details>



STrace is a Windows kernel extension that reimplements DTrace functionality for system call (syscall) and Event Tracing for Windows (ETW) probes. It provides a patchguard-compatible mechanism for intercepting and analyzing system calls without traditional SSDT (System Service Descriptor Table) hooking. Unlike the original DTrace implementation, STrace uses a plugin-based architecture with native code execution rather than a scripting language, significantly improving performance.

For detailed information about installation and usage, see [Installation and Usage](#1.2). For specific implementation details of the driver, see [STrace Driver](#2.1).

## System Architecture

STrace consists of multiple components working together to provide a flexible and performant system call tracing solution. The architecture follows a modular design with a core kernel driver that loads and manages plugins.

```mermaid
graph TD
    subgraph "User Mode"
        CLI["STraceCLI"]
        PDBReSym["PDBReSym\n(Symbolication Tool)"]
        UserApp["User Applications"]
    end
    
    subgraph "Kernel Mode"
        Driver["STrace Driver\n(driver.cpp)"]
        ETWLogger["ETW Logger\n(EtwLogger.h/cpp)"]
        DynamicTrace["Dynamic Trace System\n(DynamicTrace.h/cpp)"]
        PluginSystem["Plugin Management"]
        NtStructs["NT Structure Definitions"]
    end
    
    subgraph "Plugins"
        SyscallLogging["LogSyscallsPlugin"]
        FileDelete["FileDeleteRecordPlugin"]
        ETWCallback["EtwCallbackPlugin"]
        AddETWEvent["AddNewEtwEventPlugin"]
    end
    
    CLI --> Driver
    UserApp --> Driver
    Driver --> ETWLogger
    Driver --> DynamicTrace
    Driver --> PluginSystem
    Driver --> NtStructs
    PluginSystem --> SyscallLogging
    PluginSystem --> FileDelete
    PluginSystem --> ETWCallback
    PluginSystem --> AddETWEvent
    ETWLogger --> WindowsETW["Windows ETW Subsystem"]
    DynamicTrace --> WindowsSyscalls["Windows Syscall Interface"]
    CLI -.-> PDBReSym
    ETWLogger -.-> PDBReSym
```

Sources: [README.md:1-19]()

## Core Components

STrace consists of several key components that work together to provide system call tracing capabilities:

| Component | Description | Location |
|-----------|-------------|----------|
| STrace Driver | Kernel-mode driver that intercepts syscalls and handles plugin management | [driver.cpp]() |
| ETW Logger | Manages Event Tracing for Windows functionality | [EtwLogger.h/cpp]() |
| Dynamic Trace System | Handles syscall interception and thread-local storage | [DynamicTrace.h/cpp]() |
| Plugin System | Loads and manages plugin DLLs in the kernel | Various files |
| STraceCLI | User-mode command-line interface to control the driver | CLI folder |
| PDBReSym | Tool for symbolicating log output using PDB files | Rust component |

Sources: [README.md:20-30]()

## Plugin System Architecture

STrace replaces the D scripting language of the original DTrace with a more efficient DLL-based plugin system. This design improves performance by executing native code directly between syscall ENTRY and RETURN events.

```mermaid
sequenceDiagram
    participant User as "STraceCLI"
    participant Driver as "STrace Driver"
    participant Mapper as "Manual Mapper"
    participant Plugin as "Plugin DLL"
    
    User->>Driver: IOCTL_LOADDLL
    Driver->>Mapper: Manual map DLL into kernel
    Mapper-->>Driver: Return DLL base address
    Driver->>Mapper: Resolve exported functions
    Mapper-->>Driver: Return function pointers
    Driver->>Driver: Create PluginApis structure
    Driver->>Plugin: Call StpInitialize(PluginApis)
    Plugin->>Driver: Register callbacks via PluginApis
    Driver-->>User: Return success status
    
    Note over User,Plugin: Plugin now active
    
    User->>Driver: IOCTL_UNLOADDLL
    Driver->>Plugin: Call StpDeInitialize()
    Driver->>Driver: Unregister callbacks
    Driver->>Mapper: Free plugin resources
    Driver-->>User: Return success status
```

Sources: [README.md:9-12]()

## Syscall Interception

STrace intercepts system calls by registering with the DTrace kernel interfaces, similar to the original DTrace implementation but with a more efficient execution model.

```mermaid
graph TD
    Start["System Call\nInvoked"] --> Check{"Is call traced?"}
    Check -->|No| Original["Execute Original\nSystem Call"]
    Check -->|Yes| Entry["Call Entry Callback\n(StpCallbackEntry)"]
    Entry --> PluginEntry["Plugin Entry Callback\n(StpCallbackEntryPlugin)"]
    PluginEntry --> Decision{"Modify syscall?"}
    Decision -->|No| Execute["Execute Original\nSystem Call"]
    Decision -->|Yes| Redirect["Redirect to\nAlternative Implementation"]
    Execute --> Return["Call Return Callback\n(StpCallbackReturn)"]
    Redirect --> Return
    Return --> PluginReturn["Plugin Return Callback\n(StpCallbackReturnPlugin)"]
    PluginReturn --> End["Return to Caller"]
    Original --> End
```

Sources: [README.md:12-16]()

## STrace vs. DTrace

STrace differs from the original Microsoft DTrace implementation in several key ways:

| Feature | STrace | Microsoft DTrace |
|---------|--------|------------------|
| Programming Model | Plugin DLLs (C++) | D scripting language |
| Execution Model | Native code execution | VM-based script interpreter |
| Performance | High (native code) | Lower (interpreted scripts) |
| IRQL Handling | No special IRQL requirements | Runs at high IRQL (15) |
| Memory Access | Standard kernel memory access | Special TraceAccessMemory function |
| Supported Probes | Syscall and ETW only | Syscall, FBT, ETW, profile |
| Symbolication | Post-processing with PDBReSym | Integrated |
| Zw* APIs | Supported | Filtered out |

Sources: [README.md:8-10](), [blog/Script.txt:83-84]()

## Installation Requirements

STrace requires Driver Signature Enforcement (DSE) to be disabled during boot since it acts as a kernel extension. This is because Microsoft considers this type of kernel extension part of the NT kernel and validates that the root signer is Windows.

```mermaid
graph TD
    Start["Install STrace\n(install_as_admin.ps1)"] --> Boot["Reboot System"]
    Boot --> Select["Select STrace Boot Entry"]
    Select --> F8["Press F8 (Not Enter)"]
    F8 --> DisableDSE["Select 'Boot with DSE Disabled'"]
    DisableDSE --> Load["Windows Loads with STrace"]
    Load --> CLI["Use STraceCLI to Load Plugins"]
    CLI --> Trace["Begin Tracing Syscalls"]
```

Sources: [README.md:31-51]()

## Plugin Development

Plugins are implemented as standard Windows DLLs with specific exports to interact with the STrace driver. The driver manually maps these DLLs into kernel space and resolves their imports against kernel APIs.

A standard plugin must export at least these functions:
- `StpInitialize` - Called when the plugin is loaded
- `StpDeInitialize` - Called when the plugin is unloaded
- `StpCallbackEntryPlugin` - Called before syscall execution
- `StpCallbackReturnPlugin` - Called after syscall execution

Plugins can import kernel APIs directly by linking against ntoskrnl.lib and other kernel libraries.

Sources: [README.md:60-62]()

## PDBReSym for Stack Trace Symbolication

STrace includes a Rust-based symbolication tool called PDBReSym that processes stack traces captured during syscall tracing. Unlike Microsoft's DTrace implementation which uses in-kernel symbolication, STrace logs raw memory addresses and module offsets, which are then resolved to symbol names by PDBReSym as a post-processing step.

```mermaid
graph LR
    STrace["STrace Driver"] -->|"Logs raw addresses\nand offsets"| LogFile["Raw Log File"]
    LogFile --> PDBReSym["PDBReSym Tool"]
    PDBReSym -->|"Download PDBs from\nSymbol Server"| SymServer["Microsoft Symbol Server"]
    PDBReSym -->|"Cache PDBs and\nbuild range maps"| SymCache["Symbol Cache"]
    PDBReSym -->|"Resolve symbols"| SymbolicatedLog["Symbolicated Log File"]
```

Sources: [README.md:27-29](), [blog/Script.txt:119-122]()

## WASM-based Experimental Design

In addition to the C++ implementation, STrace includes an experimental Rust-based driver that uses WebAssembly (WASM) for plugins instead of DLLs. This approach is more similar to the original DTrace VM-based design but uses a modern language ecosystem.

```mermaid
graph TD
    subgraph "C++ Implementation (Primary)"
        CPPDriver["C++ Driver"]
        DLLPlugins["DLL-based Plugins"]
        CPPDriver --> DLLPlugins
    end
    
    subgraph "Rust Implementation (Experimental)"
        RustDriver["Rust Driver"]
        WasmPlugins["WASM-based Plugins"]
        WasmiInterpreter["WASMI Interpreter"]
        RustDriver --> WasmiInterpreter
        WasmiInterpreter --> WasmPlugins
    end
    
    CPPDriver -->|"Primary\nImplementation"| Windows["Windows Kernel"]
    RustDriver -->|"Experimental\nImplementation"| Windows
```

The Rust implementation is considered experimental and has performance limitations due to the overhead of interpreting WASM in the kernel environment.

Sources: [README.md:18-19](), [blog/Script.txt:90-96]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/driver.cpp](C/STrace/driver.cpp)
- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)
- [blog/Script.txt](blog/Script.txt)

</details>



## Purpose and Scope

This document describes the high-level architecture of STrace, including how the driver, plugin system, and ETW subsystems interact. It covers the core components, their responsibilities, and the communication flow between them. For information on installing and using STrace, see [Installation and Usage](#1.2).

## High-Level System Architecture

STrace is designed as a kernel extension that implements DTrace-like functionality for syscall and ETW probes. It provides a plugin-based architecture that enables dynamic loading and unloading of tracing modules without system restart.

```mermaid
graph TD
    subgraph "User Mode"
        CLI["STraceCLI"]
        PDBReSym["PDBReSym\n(Symbolication Tool)"]
        UserApp["User Applications"]
    end
    
    subgraph "Kernel Mode"
        Driver["STrace Driver\n(driver.cpp)"]
        ETWLogger["ETW Logger\n(EtwLogger.h/cpp)"]
        DynamicTrace["Dynamic Trace System\n(DynamicTrace.h/cpp)"]
        PluginSystem["Plugin Management"]
        NtStructs["NT Structure Definitions"]
    end
    
    subgraph "Plugins"
        SyscallLogging["LogSyscallsPlugin"]
        FileDelete["FileDeleteRecordPlugin"]
        ETWCallback["EtwCallbackPlugin"]
        AddETWEvent["AddNewEtwEventPlugin"]
    end
    
    CLI --> Driver
    UserApp --> Driver
    Driver --> ETWLogger
    Driver --> DynamicTrace
    Driver --> PluginSystem
    Driver --> NtStructs
    PluginSystem --> SyscallLogging
    PluginSystem --> FileDelete
    PluginSystem --> ETWCallback
    PluginSystem --> AddETWEvent
    ETWLogger --> WindowsETW["Windows ETW Subsystem"]
    DynamicTrace --> WindowsSyscalls["Windows Syscall Interface"]
    CLI -.-> PDBReSym
    ETWLogger -.-> PDBReSym
```

Sources: [C/STrace/driver.cpp:1-613](), [README.md:1-63]()

The architecture consists of the following key components:

| Component | Description | Role |
|-----------|-------------|------|
| STrace Driver | Core kernel-mode component | Intercepts syscalls, manages plugins, and handles user-mode communication |
| ETW Logger | ETW integration module | Registers with Windows ETW system and forwards events to plugins |
| Dynamic Trace System | Syscall interception module | Manages syscall hooking and thread-local storage |
| Plugin Management | Plugin loader and manager | Loads DLLs into kernel space, resolves exports, and manages plugin lifecycle |
| Plugins | Loadable extension modules | Implements specific tracing functionality like syscall logging and file monitoring |
| STraceCLI | User-mode command-line interface | Provides commands to load/unload plugins and control tracing |
| PDBReSym | Symbol resolution tool | Symbolizes addresses in stack traces using PDB files |

## Plugin System Architecture

The plugin system is a central component of STrace, allowing for dynamic extension of functionality without requiring system restarts. Plugins are implemented as DLLs that are manually mapped into kernel space.

```mermaid
sequenceDiagram
    participant User as "User (STraceCLI)"
    participant Driver as "STrace Driver"
    participant Mapper as "Manual Mapper"
    participant Plugin as "Plugin DLL"
    
    User->>Driver: IOCTL_LOADDLL
    Driver->>Mapper: Manual map DLL into kernel
    Mapper-->>Driver: Return DLL base address
    Driver->>Mapper: Resolve exported functions
    Mapper-->>Driver: Return function pointers
    Driver->>Driver: Create PluginApis structure
    Driver->>Plugin: Call StpInitialize(PluginApis)
    Plugin->>Driver: Register callbacks via PluginApis
    Driver-->>User: Return success status
    
    Note over User,Plugin: Plugin now active
    
    User->>Driver: IOCTL_UNLOADDLL
    Driver->>Plugin: Call StpDeInitialize()
    Driver->>Driver: Unregister callbacks
    Driver->>Mapper: Free plugin resources
    Driver-->>User: Return success status
```

Sources: [C/STrace/driver.cpp:371-425](), [C/STrace/driver.cpp:427-454]()

The plugin loading process:

1. The STraceCLI tool sends an IOCTL_LOADDLL request with the plugin DLL data to the driver
2. The driver uses the ManualMapper to load the DLL into kernel space
3. The driver resolves required exported functions from the DLL:
   - `StpInitialize`: Called during plugin initialization
   - `StpDeInitialize`: Called during plugin cleanup
   - `StpIsTarget`: Used to filter which processes to trace
   - `StpCallbackEntry`: Called before syscall execution
   - `StpCallbackReturn`: Called after syscall execution
   - `DtEtwpEventCallback`: Called for ETW events
4. The driver creates a PluginApis structure with function pointers to kernel services
5. The driver calls the plugin's `StpInitialize` function with the PluginApis structure
6. The plugin registers for specific syscalls or ETW providers it wants to monitor

## Plugin API Interface

The plugin API defines the contract between the driver and plugins. This interface allows plugins to access kernel services and register for events.

```mermaid
classDiagram
    class PluginApis {
        +tSetTlsData pSetTlsData
        +tGetTlsData pGetTlsData
        +tLogPrintApi pLogPrint
        +tEtwTraceApi pEtwTrace
        +tSetCallbackApi pSetCallback
        +tUnSetCallbackApi pUnsetCallback
        +tSetEtwCallbackApi pEtwSetCallback
        +tUnSetEtwCallbackApi pEtwUnSetCallback
        +tMmGetSystemRoutineAddress pGetSystemRoutineAddress
        +tTraceAccessMemory pTraceAccessMemory
    }
    
    class MachineState {
        +uint32_t paramCount
        +uint32_t regArgsSize
        +uint64_t* pStackArgs
        +uint64_t* pRegArgs
        +read_argument(uint32_t idx)
        +write_argument(uint32_t idx, T value)
        +redirect_syscall(uint64_t pFn)
        +read_return_value()
        +write_return_value(T value)
    }
    
    class CallerInfo {
        +char processName[100]
        +uint64_t processId
        +StackFrame* frames
        +uint8_t frameDepth
        +bool isWow64
        +CaptureStackTrace()
    }
    
    class PluginCallbacks {
        <<interface>>
        +tStpInitialize(PluginApis&)
        +tStpDeInitialize()
        +tStpIsTarget(CallerInfo&)
        +tStpCallbackEntryPlugin(...)
        +tStpCallbackReturnPlugin(...)
    }
    
    PluginCallbacks ..> PluginApis : consumes
    PluginCallbacks ..> MachineState : manipulates
    PluginCallbacks ..> CallerInfo : uses
```

Sources: [C/STrace/driver.cpp:406-407](), [C/STrace/driver.cpp:148-173](), [C/STrace/driver.cpp:183-208]()

The key structures and interfaces:

- **PluginApis**: A structure containing function pointers to kernel services provided to plugins
- **MachineState**: Represents the CPU state during a syscall, allowing access to arguments and return values
- **CallerInfo**: Contains information about the calling process, including process name, ID, and stack trace
- **PluginCallbacks**: Interface that plugins must implement to receive events

Plugins can use these interfaces to:
- Read and modify syscall arguments and return values
- Log information to the driver's log file
- Generate ETW events
- Access thread-local storage
- Capture stack traces of calling processes
- Register or unregister for syscall and ETW events

## Syscall Interception Flow

The syscall interception mechanism is implemented using callbacks registered with the Windows kernel trace system. These callbacks are invoked before and after syscall execution.

```mermaid
graph TD
    Start["System Call\nInvoked"] --> Check{"Is call traced?"}
    Check -->|No| Original["Execute Original\nSystem Call"]
    Check -->|Yes| Entry["Call Entry Callback\n(StpCallbackEntry)"]
    Entry --> PluginEntry["Plugin Entry Callback\n(StpCallbackEntryPlugin)"]
    PluginEntry --> Decision{"Modify syscall?"}
    Decision -->|No| Execute["Execute Original\nSystem Call"]
    Decision -->|Yes| Redirect["Redirect to\nAlternative Implementation"]
    Execute --> Return["Call Return Callback\n(StpCallbackReturn)"]
    Redirect --> Return
    Return --> PluginReturn["Plugin Return Callback\n(StpCallbackReturnPlugin)"]
    PluginReturn --> End["Return to Caller"]
    Original --> End
```

Sources: [C/STrace/driver.cpp:148-173](), [C/STrace/driver.cpp:183-208]()

The syscall interception process:

1. When a syscall is invoked, the kernel checks if it has a registered callback
2. If yes, the kernel calls `StpCallbackEntry` with syscall information
3. `StpCallbackEntry` checks if the call is coming from inside a probe (to prevent recursion)
4. If a plugin is loaded and the process matches the target filter, the stack trace is captured
5. The plugin's entry callback is called with a `MachineState` object allowing argument access
6. The plugin can modify arguments or completely redirect the syscall to another function
7. The original syscall executes (or the redirected function if modified)
8. The kernel calls `StpCallbackReturn` with the return value
9. The plugin's return callback is invoked, which can modify the return value
10. Control returns to the caller with the (potentially modified) return value

This architecture allows plugins to:
- Monitor syscall arguments and return values
- Modify syscall behavior
- Redirect syscalls to alternative implementations
- Filter which processes are traced
- Capture stack traces for detailed debugging

## ETW Integration System

STrace integrates with Windows Event Tracing for Windows (ETW) to capture and process ETW events. This allows plugins to monitor and respond to a wide range of system activities.

```mermaid
classDiagram
    class EtwProvider {
        -LPCGUID m_guid
        -REGHANDLE m_regHandle
        -MyVector~EtwProviderEvent~ m_events
        +Initialize(const char* name)
        +AddEvent(const char* eventName, ...)
        +WriteEvent(const char* eventName, ...)
    }
    
    class EtwProviderEvent {
        -EVENT_DATA_DESCRIPTOR m_eventMetadataDesc
        +Initialize(const char* eventName, ...)
        +Name() const
        +MetadataDescriptor() const
    }
    
    class EtwTrace {
        +NTSTATUS(providerName, providerGuid, eventName, ...)
    }
    
    class g_ProviderCache {
        MyVector~EtwProvider~
    }
    
    EtwTrace --> g_ProviderCache : uses
    g_ProviderCache --> EtwProvider : contains
    EtwProvider --> EtwProviderEvent : contains
    EtwProvider ..> "Windows ETW API" : interacts with
```

Sources: [C/STrace/driver.cpp:217-231](), [C/STrace/driver.cpp:105-123](), [C/STrace/driver.cpp:125-128]()

The ETW integration components:

- **EtwProvider**: Represents an ETW provider that can generate events
- **EtwProviderEvent**: Represents a specific event type that a provider can generate
- **EtwTrace**: Function to generate an ETW event
- **g_ProviderCache**: Cache of registered ETW providers to avoid redundant registrations

The ETW callback flow:

1. A plugin registers interest in an ETW provider using `SetEtwCallback`
2. The driver creates a tracing session and adds the provider to it
3. When an ETW event occurs, the kernel calls `DtEtwpEventCallback`
4. `DtEtwpEventCallback` checks if the call is from inside a probe
5. If a plugin is loaded and has an ETW callback, it's invoked with the event data
6. The plugin processes the event and performs any necessary actions

## C++ and Rust Implementation Comparison

STrace has two different implementations: a primary C++ implementation and an experimental Rust implementation.

```mermaid
graph LR
    subgraph "C++ Implementation (Primary)"
        CPPDriver["C++ Driver"]
        DLLPlugins["DLL-based Plugins"]
        CPPDriver --> DLLPlugins
    end
    
    subgraph "Rust Implementation (Experimental)"
        RustDriver["Rust Driver"]
        WasmPlugins["WASM-based Plugins"]
        WasmiInterpreter["WASMI Interpreter"]
        RustDriver --> WasmiInterpreter
        WasmiInterpreter --> WasmPlugins
    end
    
    CPPDriver -->|"Primary\nImplementation"| Windows["Windows Kernel"]
    RustDriver -->|"Experimental\nImplementation"| Windows
```

Sources: [README.md:18-30]()

Comparison of the two implementations:

| Feature | C++ Implementation | Rust Implementation |
|---------|-------------------|---------------------|
| Plugin Type | DLL-based plugins | WASM-based plugins |
| Plugin Languages | C++ | Any language that compiles to WASM |
| Performance | Native code performance | Limited by WASMI interpreter performance |
| Memory Safety | Manual memory management | Memory-safe by design |
| Status | Primary implementation | Experimental |
| Plugin Isolation | Limited | Sandboxed execution |

The C++ implementation is the recommended version due to its performance characteristics. The Rust implementation with WASM-based plugins offers better isolation and language flexibility but suffers from performance limitations due to the WASM interpreter.

## Summary

STrace provides a flexible, plugin-based architecture for system call and ETW event tracing on Windows. Its design allows dynamic loading of plugins without system restarts and provides a rich set of APIs for interacting with the kernel. The architecture supports both monitoring and modifying system calls, capturing stack traces, and generating ETW events.

The primary C++ implementation with DLL-based plugins offers excellent performance, while the experimental Rust implementation with WASM-based plugins explores a more sandboxed approach. The modular design allows for future expansion to support additional probe types beyond the current syscall and ETW implementations.

For detailed information on installing and using STrace, see [Installation and Usage](#1.2). For information on developing custom plugins, see [Creating Custom Plugins](#6.2).

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This document covers the installation of STrace and basic usage of the STraceCLI tool. It provides step-by-step instructions for setting up the necessary development environment, installing the STrace driver, and using the CLI to interact with the system. For information about the architectural components of STrace, see [Architecture](#1.1).

## Prerequisites

Before installing STrace, ensure you have the following prerequisites installed:

1. Visual Studio 2022
2. Windows SDK
3. Windows Driver Kit (WDK)

> **Note**: The Windows SDK and WDK versions must match. Install them in the order listed above.

```mermaid
flowchart TD
    A["Prerequisites Installation"] --> B["Install Visual Studio 2022"]
    B --> C["Install Windows SDK"]
    C --> D["Install Windows DDK"]
    D --> E["Configure STrace Project SDK Version"]
    E --> F["Ready to Build"]
```

**SDK Configuration**:
After installing the prerequisites, ensure the STrace driver project Windows SDK settings match your installed WDK version:
- Open STrace in Visual Studio
- Navigate to Project Properties → General → Windows SDK Version
- Set it to your WDK build number

Sources: [README.md:32-34]()

## Installation Process

The installation process requires administrative privileges and involves building the components, installing them, and rebooting with Driver Signature Enforcement (DSE) disabled.

```mermaid
sequenceDiagram
    participant User
    participant VS as "Visual Studio"
    participant PS as "PowerShell (Admin)"
    participant System as "Windows Boot System"
    
    User->>VS: Build STrace driver and CLI
    VS-->>User: Build completed
    User->>PS: Run install_as_admin.ps1
    PS-->>User: Installation completed
    User->>System: Reboot system
    System-->>User: Show boot menu with STrace entry
    User->>System: Select STrace entry and press F8
    System-->>User: Show advanced boot options
    User->>System: Select "Boot with DSE disabled"
    System-->>User: Boot Windows with STrace loaded
```

### Installation Steps

1. **Build the components**:
   - Build the STrace driver and CLI tool in Visual Studio

2. **Install STrace**:
   - Copy the built driver, CLI, and any plugin DLLs to the same folder as the installation script
   - Run the PowerShell script as administrator:
   ```
   ./install_as_admin.ps1
   ```

3. **Configure boot options**:
   - Reboot your system
   - When the boot menu appears, select the STrace boot entry
   - Press F8 (not Enter) to access advanced boot options
   - Select "Boot with DSE disabled" option

4. **Post-installation**:
   - You may need to reboot again after the first successful boot
   - If STrace doesn't start automatically, you may need to set the STrace service to auto-start using a tool like Process Hacker

Sources: [README.md:36-49]()

## Important Notes About DSE

Driver Signature Enforcement (DSE) must be disabled for STrace to function properly. This is a critical requirement because STrace loads early in the kernel initialization process.

- DSE must be disabled **every time** you boot the system to use STrace
- Test signing mode is **not sufficient** - DSE must be fully disabled
- Forgetting to disable DSE will result in boot failure and trigger Automatic Repair
- Boot failures may cause Windows to disable the STrace service's autorun flag

```mermaid
flowchart TD
    A["System Boot"] --> B{"DSE Disabled?"}
    B -->|Yes| C["STrace Loads Successfully"]
    B -->|No| D["Boot Failure / Automatic Repair"]
    D --> E["Need to Manually Boot with DSE Disabled"]
    E --> A
    C --> F["STrace Ready for Use"]
    
    subgraph "Common Issues"
    G["Boot failures may disable\nSTrace autorun flag"]
    H["Need to use Process Hacker\nto re-enable autorun"]
    end
    
    D --> G
    G --> H
```

Sources: [README.md:51-58]()

## Technical Details

STrace uses several Windows mechanisms to integrate with the system:

1. **ApiSet Integration**:
   - STrace copies an apiset DLL to system32 to activate the kernel extension
   - Uses the ext-ms-win-ntos-trace-l1-1-0 → dtrace.sys mapping
   - This is a Microsoft-signed DLL that enables the extension import to work

2. **Driver Installation**:
   - Registers a driver entry to execute the driver's main function at system startup
   - Enables usermode communication with the kernel components

Sources: [README.md:52-56]()

## Using STraceCLI

The STraceCLI tool provides a command-line interface to interact with the STrace driver. It allows loading and unloading plugin DLLs to enable tracing capabilities.

```mermaid
flowchart LR
    A["STraceCLI"] -->|"IOCTL_LOADDLL"| B["STrace Driver"]
    A -->|"IOCTL_UNLOADDLL"| B
    
    B -->|"Load Plugin"| C["Plugin DLLs"]
    B -->|"Unload Plugin"| C
    
    C -->|"Register Callbacks"| D["Syscall Interception"]
    C -->|"Register Callbacks"| E["ETW Events"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### Basic Commands

The STraceCLI supports the following basic operations:

| Command | Description |
|---------|-------------|
| `STraceCLI load <plugin.dll>` | Load a plugin DLL into the STrace driver |
| `STraceCLI unload <plugin.dll>` | Unload a previously loaded plugin DLL |
| `STraceCLI list` | List currently loaded plugins |
| `STraceCLI help` | Display help information |

### Example Usage

To load the Log Syscalls plugin:
```
STraceCLI load LogSyscallsPlugin.dll
```

To unload the plugin:
```
STraceCLI unload LogSyscallsPlugin.dll
```

Sources: [README.md:49-49]()

## Built-in Plugins

STrace comes with several built-in plugins that demonstrate its capabilities:

1. **Log Syscalls Plugin**:
   - Logs system calls and their arguments
   - Useful for general system call tracing and analysis

2. **File Delete Record Plugin**:
   - Monitors file deletion operations
   - Can back up deleted files for recovery or forensic purposes

3. **ETW Callback Plugin**:
   - Handles Event Tracing for Windows events
   - Allows monitoring of ETW-based system activities

4. **Add New ETW Event Plugin**:
   - Generates custom ETW events
   - Useful for extending the Windows event tracing system

For information about developing custom plugins, see [Creating Custom Plugins](#6.2).

Sources: [README.md:20-28](), [README.md:60-62]()

## Troubleshooting

### Common Issues

1. **Boot Failures**:
   - If Windows fails to boot, ensure you selected "Boot with DSE disabled"
   - If boot continues to fail, you may need to manually remove the STrace driver from the drivers folder

2. **STrace Service Not Starting**:
   - Boot failures can cause Windows to disable the STrace service's autostart flag
   - Use Process Hacker or similar tool to set the STrace service to start automatically

3. **Plugins Not Loading**:
   - Ensure plugin DLLs are correctly built as standalone binaries
   - Verify that plugin DLLs are in the same folder as STraceCLI or in a folder in the system path

Sources: [README.md:58-58]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/STrace.vcxproj](C/STrace/STrace.vcxproj)
- [C/STrace/STrace.vcxproj.filters](C/STrace/STrace.vcxproj.filters)
- [C/STrace/driver.cpp](C/STrace/driver.cpp)

</details>



This page provides an overview of the main components that make up the STrace system. These components form the foundation of the STrace architecture, enabling the interception and analysis of Windows system calls and ETW events. For detailed information about the high-level architecture, see [Architecture](#1.1).

The STrace system is built around several key components that work together to provide dynamic tracing capabilities for the Windows kernel. Each component has a specific role in the system, from handling system call interceptions to managing plugins and ETW events.

## Component Overview

```mermaid
classDiagram
    class "STrace Driver" {
        +DriverEntry()
        +DeviceControl()
        +HandleDllLoad()
        +HandleDllUnLoad()
        +StpCallbackEntry()
        +StpCallbackReturn()
        +DtEtwpEventCallback()
    }
    
    class "ETW Logging System" {
        +EtwTrace()
        +EtwProvider
        +EtwProviderEvent
        +SetEtwCallback()
        +UnSetEtwCallback()
    }
    
    class "Dynamic Tracing System" {
        +TLSData
        +MachineState
        +CallerInfo
        +SetCallbackApi()
        +UnSetCallbackApi()
        +TraceAccessMemory()
    }
    
    class "Plugin Management" {
        +PluginData
        +ManualMapper
        +PluginApis
    }
    
    class "NT Structures" {
        +Windows native type definitions
        +Structure helpers
    }
    
    "STrace Driver" --> "ETW Logging System" : uses
    "STrace Driver" --> "Dynamic Tracing System" : uses
    "STrace Driver" --> "Plugin Management" : uses
    "STrace Driver" --> "NT Structures" : uses
    "ETW Logging System" --> "NT Structures" : uses
    "Dynamic Tracing System" --> "NT Structures" : uses
```

Sources: [C/STrace/driver.cpp:1-613](), [C/STrace/STrace.vcxproj:127-151]()

## STrace Driver

The STrace Driver is the central component that orchestrates the entire system. It serves as the entry point to the kernel-mode functionality and handles interactions with user-mode applications through IOCTLs.

Key responsibilities include:
- Driver initialization and setup
- Processing IOCTLs from user-mode applications
- Loading and unloading plugins
- Syscall interception via callback functions
- ETW event handling

The driver implementation contains several crucial functions:

| Function | Purpose |
|----------|---------|
| `DriverEntry` | Entry point for the driver, initializes device objects and sets up dispatch routines |
| `DeviceControl` | Handles IOCTL requests from user-mode applications |
| `HandleDllLoad` | Loads plugin DLLs into kernel space |
| `HandleDllUnLoad` | Unloads plugin DLLs |
| `StpCallbackEntry` | Callback function for system call entry points |
| `StpCallbackReturn` | Callback function for system call return points |
| `DtEtwpEventCallback` | Callback function for ETW events |

The driver also maintains a `PluginData` class which manages the current loaded plugin and its exported functions.

Sources: [C/STrace/driver.cpp:12-73](), [C/STrace/driver.cpp:556-612](), [C/STrace/driver.cpp:456-518]()

## Plugin Management

The plugin management system is responsible for loading, initializing, and managing plugin DLLs. This component enables the extensibility of STrace by allowing custom plugins to be developed and loaded at runtime.

```mermaid
sequenceDiagram
    participant "User Mode" as User
    participant "STrace Driver" as Driver
    participant "ManualMapper" as Mapper
    participant "PluginData" as PluginData
    participant "Plugin DLL" as Plugin
    
    User->>Driver: Send IOCTL_LOADDLL
    Driver->>Mapper: mapImage(dllBuffer, dllSize)
    Mapper-->>Driver: Return mapped base address
    Driver->>Mapper: getExport(base, "StpCallbackEntry")
    Mapper-->>Driver: Return function pointer
    Driver->>Mapper: getExport(base, "StpCallbackReturn")
    Mapper-->>Driver: Return function pointer
    Driver->>Mapper: getExport(base, other exports...)
    Mapper-->>Driver: Return function pointers
    Driver->>PluginData: setPluginData(base, functions...)
    Driver->>Plugin: Call Initialize with PluginApis
    Plugin-->>Driver: Register callbacks
    Driver-->>User: Return success
```

The key components of the plugin management system are:

1. **PluginData**: A class that maintains the loaded plugin's data and function pointers
   - Manages plugin lifecycle (loading/unloading)
   - Stores function pointers to plugin callbacks

2. **ManualMapper**: Responsible for loading DLLs into kernel space
   - Maps DLL images into memory
   - Resolves exported functions from the loaded DLL

3. **PluginApis**: Structure provided to plugins containing function pointers to STrace APIs
   - Allows plugins to interact with the STrace system
   - Provides access to logging, ETW, and syscall manipulation functions

Sources: [C/STrace/driver.cpp:12-73](), [C/STrace/driver.cpp:371-425](), [C/STrace/driver.cpp:427-454]()

## Dynamic Tracing System

The Dynamic Tracing System is responsible for intercepting system calls and providing the ability to analyze and modify their behavior. It maintains thread-local storage (TLS) for each traced thread and provides APIs for plugins to interact with system calls.

Key components of the Dynamic Tracing System include:

1. **TLSData**: Maintains thread-specific data for the current operation
   - Stores caller information
   - Manages call depth for nested operations

2. **MachineState**: Provides an interface to access and modify syscall arguments and return values
   - Allows reading and writing of arguments
   - Enables redirecting syscalls to alternate implementations

3. **CallerInfo**: Contains information about the caller of a system call
   - Process name and ID
   - Stack trace information
   - WOW64 status (32-bit process on 64-bit system)

The dynamic tracing system exposes functions for setting and unsetting syscall callbacks:

```mermaid
flowchart TD
    A["System Call Invoked"] --> B{"Is call traced?"}
    B -->|No| C["Execute Original System Call"]
    B -->|Yes| D["StpCallbackEntry()"]
    D --> E["Plugin Entry Callback"]
    E --> F{"Modify call?"}
    F -->|No| G["Execute Original System Call"]
    F -->|Yes| H["Execute Modified Behavior"]
    G --> I["StpCallbackReturn()"]
    H --> I
    I --> J["Plugin Return Callback"]
    J --> K["Return to Caller"]
    C --> K
```

Sources: [C/STrace/driver.cpp:80-103](), [C/STrace/driver.cpp:148-173](), [C/STrace/driver.cpp:183-208]()

## ETW Logging System

The ETW (Event Tracing for Windows) Logging System provides the ability to register for and process ETW events from various Windows providers. It also enables STrace and its plugins to generate custom ETW events.

Key components include:

1. **EtwProvider**: Manages ETW provider registration and event creation
   - Initializes ETW providers
   - Adds and manages events
   - Writes events to the ETW subsystem

2. **EtwProviderEvent**: Represents an individual ETW event
   - Stores event metadata
   - Provides access to event descriptors

3. **ETW Callback Management**: Functions to register and unregister ETW callbacks
   - `SetEtwCallback()`: Registers a callback for ETW events
   - `UnSetEtwCallback()`: Unregisters ETW callbacks

The ETW system interacts with the Windows ETW subsystem to:
- Start and stop tracing sessions
- Add providers to tracing sessions
- Register for ETW callbacks
- Process incoming ETW events

```mermaid
classDiagram
    class "ETW Subsystem" {
        +SetEtwCallback()
        +UnSetEtwCallback()
        +EtwStartTracingSession()
        +EtwAddProviderToTracingSession()
        +EtwStopTracingSession()
    }
    
    class "EtwProvider" {
        +Initialize()
        +AddEvent()
        +WriteEvent()
    }
    
    class "EtwProviderEvent" {
        +Initialize()
        +Name()
        +MetadataDescriptor()
    }
    
    class "DtEtwpEventCallback()" {
        +Process ETW events
    }
    
    "ETW Subsystem" --> "EtwProvider" : manages
    "EtwProvider" --> "EtwProviderEvent" : contains
    "ETW Subsystem" --> "DtEtwpEventCallback()" : calls
```

Sources: [C/STrace/driver.cpp:105-128](), [C/STrace/driver.cpp:217-231]()

## NT Structure Definitions

The NT Structure Definitions component provides definitions and helper functions for Windows NT kernel structures. These definitions are essential for interacting with the Windows kernel and understanding system call parameters.

This component includes:
- Windows kernel structure definitions
- Type definitions for Windows-specific data types
- Helper functions for working with kernel structures

While not directly involved in the operational flow, these definitions are used extensively throughout the other components to ensure correct interpretation of kernel data structures.

Sources: [C/STrace/STrace.vcxproj:149]()

## Component Interactions

The core components of STrace interact in a cohesive way to provide dynamic tracing capabilities. The following diagram illustrates how these components interact during a typical operation:

```mermaid
sequenceDiagram
    participant UserMode as "User Mode"
    participant Driver as "STrace Driver"
    participant PluginMgmt as "Plugin Management"
    participant DynamicTrace as "Dynamic Tracing System"
    participant ETWLogging as "ETW Logging System"
    participant NTStructs as "NT Structures"
    participant Windows as "Windows Kernel"
    
    UserMode->>Driver: IOCTL_LOADDLL
    Driver->>PluginMgmt: HandleDllLoad()
    PluginMgmt-->>Driver: Plugin loaded
    
    UserMode->>Driver: Set a trace (e.g., NtCreateFile)
    Driver->>DynamicTrace: SetCallbackApi()
    DynamicTrace->>Windows: Register syscall callback
    
    Note over Windows: System call occurs
    Windows->>Driver: StpCallbackEntry()
    Driver->>DynamicTrace: Get TLS data
    DynamicTrace-->>Driver: TLS data
    Driver->>PluginMgmt: Call plugin entry callback
    PluginMgmt->>NTStructs: Access NT structures
    PluginMgmt->>ETWLogging: Log events
    PluginMgmt-->>Driver: Callback complete
    
    Windows->>Driver: StpCallbackReturn()
    Driver->>DynamicTrace: Get TLS data
    DynamicTrace-->>Driver: TLS data
    Driver->>PluginMgmt: Call plugin return callback
    PluginMgmt-->>Driver: Callback complete
    DynamicTrace->>DynamicTrace: Cleanup TLS data
    
    UserMode->>Driver: IOCTL_UNLOADDLL
    Driver->>PluginMgmt: HandleDllUnLoad()
    PluginMgmt-->>Driver: Plugin unloaded
```

Sources: [C/STrace/driver.cpp:371-454](), [C/STrace/driver.cpp:80-103](), [C/STrace/driver.cpp:148-173](), [C/STrace/driver.cpp:183-208]()

This overview provides a foundation for understanding how STrace works. For more detailed information about specific components, please refer to their dedicated wiki pages:
- [STrace Driver](#2.1)
- [ETW Logging System](#2.2)
- [Dynamic Tracing](#2.3)
- [Plugin Interface](#2.4)

---

# Page: STrace Driver

# STrace Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace.sln](C/STrace.sln)
- [C/STrace/Etw.cpp](C/STrace/Etw.cpp)
- [C/STrace/Etw.h](C/STrace/Etw.h)
- [C/STrace/NtStructs.cpp](C/STrace/NtStructs.cpp)
- [C/STrace/NtStructs.h](C/STrace/NtStructs.h)
- [C/STrace/STrace.vcxproj](C/STrace/STrace.vcxproj)
- [C/STrace/STrace.vcxproj.filters](C/STrace/STrace.vcxproj.filters)
- [C/STrace/driver.cpp](C/STrace/driver.cpp)

</details>



The STrace Driver is the core kernel-mode component of the STrace system, providing the foundation for system call tracing and ETW (Event Tracing for Windows) functionality in a PatchGuard-compatible way. This driver implements a patchguard-friendly mechanism for intercepting Windows system calls without using traditional SSDT hooking techniques. It serves as the bridge between user-mode applications and kernel-level monitoring capabilities, while providing an extensible plugin-based architecture for custom monitoring solutions.

## 1. Driver Architecture

The STrace Driver is a Windows kernel-mode driver that loads into the system and provides services through DeviceIoControl calls. It acts as the central component of the STrace system, connecting user-mode applications with kernel-mode functionality.

### 1.1 Core Components

```mermaid
classDiagram
    class "Driver Entry" {
        +DriverEntry()
        +DeviceUnload()
        +DeviceCreate()
        +DeviceClose()
        +DeviceCleanup()
        +DeviceControl()
    }
    
    class "Plugin Management" {
        +PluginData
        +HandleDllLoad()
        +HandleDllUnLoad()
        +ManualMapper
    }
    
    class "Syscall Interception" {
        +StpCallbackEntry()
        +StpCallbackReturn()
        +SetCallbackApi()
        +UnSetCallbackApi()
    }
    
    class "ETW Integration" {
        +DtEtwpEventCallback()
        +SetEtwCallback()
        +UnSetEtwCallback()
        +EtwStartTracingSession()
        +EtwAddProviderToTracingSession()
    }
    
    class "Driver API" {
        +TraceInitSystem()
        +PluginApis
    }
    
    "Driver Entry" --> "Plugin Management" : manages
    "Driver Entry" --> "Syscall Interception" : registers
    "Driver Entry" --> "ETW Integration" : configures
    "Driver Entry" --> "Driver API" : exposes
    "Syscall Interception" --> "Plugin Management" : invokes plugin callbacks
    "ETW Integration" --> "Plugin Management" : triggers plugin ETW callbacks
```

Sources: 
- [C/STrace/driver.cpp:558-612]()
- [C/STrace/driver.cpp:456-518]()
- [C/STrace/driver.cpp:148-208]()
- [C/STrace/driver.cpp:217-230]()

### 1.2 Driver Initialization Flow

```mermaid
sequenceDiagram
    participant System as "Windows System"
    participant DriverEntry as "DriverEntry"
    participant DevObject as "Device Object"
    participant SymLink as "Symbolic Link"
    participant Dispatch as "Dispatch Routines"
    
    System->>DriverEntry: Load driver
    DriverEntry->>DevObject: IoCreateDevice(NT_DEVICE_NAME)
    DriverEntry->>Dispatch: Set MajorFunction handlers
    Note over Dispatch: IRP_MJ_CREATE, IRP_MJ_CLOSE,<br>IRP_MJ_CLEANUP, IRP_MJ_DEVICE_CONTROL
    DriverEntry->>SymLink: IoCreateSymbolicLink(DOS_DEVICES_LINK_NAME)
    DriverEntry-->>System: Return STATUS_SUCCESS
    
    System->>DevObject: Send IRP to device
    DevObject->>Dispatch: Call appropriate handler
    Dispatch-->>System: Complete IRP
```

Sources:
- [C/STrace/driver.cpp:558-612]()
- [C/STrace/driver.cpp:283-306]()
- [C/STrace/driver.cpp:308-335]()
- [C/STrace/driver.cpp:337-369]()

## 2. Syscall Interception Mechanism

STrace uses a callback-based approach to intercept system calls rather than the traditional but risky SSDT hooking method. This makes it more compatible with PatchGuard, which actively monitors for unauthorized SSDT modifications.

### 2.1 Callback Registration

The driver registers callbacks for both the entry and return points of system calls:

```mermaid
flowchart TD
    subgraph "SetCallbackApi Function"
        Start["SetCallbackApi(syscallName, probeId)"] --> CheckAPI["Check TraceSystemApi availability"]
        CheckAPI --> EntryCallback["Register Entry Callback:<br>StpCallbackEntry"]
        EntryCallback --> ReturnCallback["Register Return Callback:<br>StpCallbackReturn"]
        ReturnCallback --> End["Return status"]
    end
    
    subgraph "UnSetCallbackApi Function"
        UStart["UnSetCallbackApi(syscallName)"] --> UCheckAPI["Check TraceSystemApi availability"]
        UCheckAPI --> UEntryCallback["Unregister Entry Callback"]
        UEntryCallback --> UReturnCallback["Unregister Return Callback"]
        UReturnCallback --> UEnd["Return status"]
    end
```

Sources:
- [C/STrace/driver.cpp:80-103]()

### 2.2 Entry and Return Callbacks

The STrace Driver implements two primary callback functions for system call interception:

```mermaid
flowchart TD
    subgraph "StpCallbackEntry"
        Entry["StpCallbackEntry(pService, probeId, paramCount, pArgs, pArgSize, pStackArgs)"] --> IRQL["Check IRQL <= DISPATCH_LEVEL"]
        IRQL --> EnterProbe["TraceSystemApi->EnterProbe()"]
        EnterProbe --> CheckInsideProbe["!isCallFromInsideProbe()"]
        CheckInsideProbe -->|"True"| GetTLS["Get TLS Data"]
        GetTLS --> PluginLoaded["Plugin loaded and targeting this call?"]
        PluginLoaded -->|"Yes"| CaptureStack["Capture stack trace"]
        CaptureStack --> CreateContext["Create MachineState context"]
        CreateContext --> CallPlugin["Call plugin's entry callback"]
        PluginLoaded -->|"No"| Skip["Skip processing"]
        Skip --> Exit["ExitProbe()"]
        CallPlugin --> Exit
        CheckInsideProbe -->|"False"| Exit
    end
    
    subgraph "StpCallbackReturn"
        Return["StpCallbackReturn(pService, probeId, paramCount, pArgs, pArgSize, pStackArgs)"] --> RetIRQL["Check IRQL <= DISPATCH_LEVEL"]
        RetIRQL --> RetEnterProbe["TraceSystemApi->EnterProbe()"]
        RetEnterProbe --> RetCheckInside["!isCallFromInsideProbe()"]
        RetCheckInside -->|"True"| RetGetTLS["Get TLS Data"]
        RetGetTLS --> RetPluginLoaded["Plugin loaded and targeting this call?"]
        RetPluginLoaded -->|"Yes"| RetContext["Create MachineState context"]
        RetContext --> RetCallPlugin["Call plugin's return callback"]
        RetPluginLoaded -->|"No"| RetSkip["Skip processing"]
        RetSkip --> RetExit["ExitProbe(true)"]
        RetCallPlugin --> RetExit
        RetCheckInside -->|"False"| RetExit
    end
```

Sources:
- [C/STrace/driver.cpp:148-172]()
- [C/STrace/driver.cpp:183-208]()

## 3. Plugin Management System

The STrace Driver implements a robust plugin system that allows for dynamically loading and unloading custom functionality at runtime.

### 3.1 Plugin Data Structure

The driver uses a `PluginData` class to manage loaded plugins and their callbacks:

```mermaid
classDiagram
    class PluginData {
        +isLoaded()
        +setPluginData(base, istarget, entry, ret, init, deinit, etw)
        +freePluginData()
        -zero()
        
        +pIsTarget
        +pCallbackEntry
        +pCallbackReturn
        +pDtEtwpEventCallback
        +pInitialize
        +pDeInitialize
        -volatile pImageBase
    }
    
    class PluginApis {
        +pSetTlsData
        +pGetTlsData
        +pLogPrint
        +pEtwTrace
        +pSetCallback
        +pUnsetCallback
        +pEtwSetCallback
        +pEtwUnSetCallback
        +pGetSystemRoutineAddress
        +pTraceAccessMemory
    }
```

Sources:
- [C/STrace/driver.cpp:12-73]()
- [C/STrace/driver.cpp:404-407]()

### 3.2 Plugin Loading Process

When a plugin is loaded through an IOCTL call, the driver performs a sequence of operations to load and initialize it:

```mermaid
sequenceDiagram
    participant User as "User Mode Application"
    participant Driver as "STrace Driver"
    participant ManualMap as "Manual Mapper"
    participant Plugin as "Plugin DLL"
    
    User->>Driver: IOCTL_LOADDLL
    Note over Driver: HandleDllLoad function
    
    Driver->>Driver: Check if plugin already loaded
    Driver->>ManualMap: mapImage(input, inputLen)
    ManualMap-->>Driver: Return mapped base address
    
    Driver->>ManualMap: getExport(dllBase, "StpCallbackEntry")
    ManualMap-->>Driver: Return function pointer
    Driver->>ManualMap: getExport(dllBase, "StpCallbackReturn")
    ManualMap-->>Driver: Return function pointer
    Driver->>ManualMap: getExport(dllBase, "StpInitialize")
    ManualMap-->>Driver: Return function pointer
    Driver->>ManualMap: getExport(dllBase, "StpDeInitialize")
    ManualMap-->>Driver: Return function pointer
    Driver->>ManualMap: getExport(dllBase, "StpIsTarget")
    ManualMap-->>Driver: Return function pointer
    Driver->>ManualMap: getExport(dllBase, "DtEtwpEventCallback")
    ManualMap-->>Driver: Return function pointer
    
    Driver->>Driver: pluginData.setPluginData(...)
    
    Driver->>Driver: Create PluginApis structure
    Driver->>Plugin: Call pInitialize(pluginApis)
    Plugin-->>Driver: Register callbacks
    
    Driver-->>User: Return success status
```

Sources:
- [C/STrace/driver.cpp:371-425]()

### 3.3 Plugin Unloading Process

```mermaid
flowchart TD
    Start["HandleDllUnLoad()"] --> Check["Is plugin loaded?"]
    Check -->|"Yes"| CallDeinit["Call plugin's DeInitialize function"]
    Check -->|"No"| ReturnFail["Return STATUS_UNSUCCESSFUL"]
    CallDeinit --> FreePlugin["pluginData.freePluginData()"]
    FreePlugin -->|"Success"| CleanupLog["Clean up logging if needed"]
    FreePlugin -->|"Failed after multiple tries"| ReturnFail
    CleanupLog --> ReturnSuccess["Return STATUS_SUCCESS"]
```

Sources:
- [C/STrace/driver.cpp:427-454]()

## 4. Device I/O Control Interface

The STrace Driver exposes functionality to user-mode applications through DeviceIoControl calls processed by the `DeviceControl` function.

### 4.1 IOCTL Handlers

```mermaid
flowchart TD
    DeviceControl["DeviceControl()"] --> GetIoctl["Get IOCTL code"]
    GetIoctl --> CheckLogInit["Initialize logger if needed"]
    CheckLogInit --> CheckTlsInit["Initialize TLS lookaside list if needed"]
    CheckTlsInit --> SwitchIoctl["Switch on IOCTL code"]
    
    SwitchIoctl -->|"IOCTL_LOADDLL"| LoadDll["HandleDllLoad()"]
    SwitchIoctl -->|"IOCTL_UNLOADDLL"| UnloadDll["HandleDllUnLoad()"]
    SwitchIoctl -->|"default"| LogWarning["Log unrecognized IOCTL"]
    
    LoadDll --> CompleteIrp["Complete IRP with status"]
    UnloadDll --> CompleteIrp
    LogWarning --> CompleteIrp
```

Sources:
- [C/STrace/driver.cpp:456-518]()

### 4.2 Device Management Functions

The driver implements standard device operation handlers:

| Function | Purpose |
|----------|---------|
| `DeviceCreate` | Handles IRP_MJ_CREATE requests when a handle to the device is opened |
| `DeviceClose` | Handles IRP_MJ_CLOSE requests when a handle is closed |
| `DeviceCleanup` | Handles IRP_MJ_CLEANUP requests, cleaning up resources |
| `DeviceControl` | Handles IRP_MJ_DEVICE_CONTROL requests, processing IOCTLs |
| `DeviceUnload` | Cleans up resources when the driver is unloaded |

Sources:
- [C/STrace/driver.cpp:283-306]()
- [C/STrace/driver.cpp:308-335]()
- [C/STrace/driver.cpp:337-369]()
- [C/STrace/driver.cpp:456-518]()
- [C/STrace/driver.cpp:521-555]()

## 5. ETW Integration

The STrace Driver integrates with the Windows Event Tracing subsystem to monitor and generate ETW events.

### 5.1 ETW Callback Registration

```mermaid
flowchart TD
    SetEtwCallback["SetEtwCallback(providerGuid)"] --> CheckAPI["Check TraceSystemApi availability"]
    CheckAPI --> StartSession["EtwStartTracingSession()"]
    StartSession --> AddProvider["EtwAddProviderToTracingSession()"]
    AddProvider --> RegisterCallback["Register DtEtwpEventCallback"]
    RegisterCallback --> ReturnStatus["Return status"]
    
    UnSetEtwCallback["UnSetEtwCallback()"] --> StopSession["EtwStopTracingSession()"]
    StopSession --> ReturnStopStatus["Return status"]
```

Sources:
- [C/STrace/driver.cpp:105-128]()
- [C/STrace/Etw.cpp:25-49]()
- [C/STrace/Etw.cpp:51-69]()
- [C/STrace/Etw.cpp:71-93]()

### 5.2 ETW Event Callback

```mermaid
flowchart TD
    Callback["DtEtwpEventCallback(pEventHeader, a, pProviderGuid, b)"] --> IrqlCheck["Check IRQL <= DISPATCH_LEVEL"]
    IrqlCheck --> EnterProbe["TraceSystemApi->EnterProbe()"]
    EnterProbe --> CheckInsideAndLoaded["!isCallFromInsideProbe() && plugin loaded with ETW callback?"]
    CheckInsideAndLoaded -->|"Yes"| CallPlugin["Call plugin's ETW callback"]
    CheckInsideAndLoaded -->|"No"| Skip["Skip processing"]
    CallPlugin --> ExitProbe["ExitProbe(true)"]
    Skip --> ExitProbe
```

Sources:
- [C/STrace/driver.cpp:217-230]()

## 6. System Integration

### 6.1 Trace System API Integration

The STrace Driver integrates with the Windows tracing system through the `TraceInitSystem` function:

```mermaid
flowchart TD
    TraceInit["TraceInitSystem(ppTraceApi, pTraceTable, pMemTraceRoutine)"] --> SetTraceAPI["Set pointer to global API table"]
    SetTraceAPI --> RegisterCallbacks["Register various callbacks to the trace table"]
    RegisterCallbacks --> SetMemTraceRoutine["Set memory trace routine pointer"]
    SetMemTraceRoutine --> ReturnSuccess["Return STATUS_SUCCESS"]
```

Sources:
- [C/STrace/driver.cpp:233-279]()

### 6.2 Driver Entry Points

The driver exposes several key functions as its public interface:

| Function | Purpose |
|----------|---------|
| `DriverEntry` | Main entry point when the driver is loaded |
| `TraceInitSystem` | Initializes the trace system integration |
| `StpCallbackEntry` | Callback for system call entries |
| `StpCallbackReturn` | Callback for system call returns |
| `DtEtwpEventCallback` | Callback for ETW events |

Sources:
- [C/STrace/driver.cpp:558-612]()
- [C/STrace/driver.cpp:233-279]()
- [C/STrace/driver.cpp:148-172]()
- [C/STrace/driver.cpp:183-208]()
- [C/STrace/driver.cpp:217-230]()

## 7. Interaction with Other Components

### 7.1 Relationship to Dynamic Tracing and ETW Logging

```mermaid
flowchart TD
    Driver["STrace Driver"] --> DynamicTrace["DynamicTrace System"]
    Driver --> EtwLogger["ETW Logger"]
    Driver --> ManualMapper["Manual Mapper"]
    
    DynamicTrace -->|"Thread-local storage"| TlsData["TLS Data Management"]
    DynamicTrace -->|"System call interception"| Syscalls["Windows Syscall Interface"]
    
    EtwLogger -->|"Event registration"| EtwProviders["ETW Providers"]
    EtwLogger -->|"Event generation"| EtwEvents["ETW Events"]
    
    ManualMapper -->|"DLL loading"| PluginDlls["Plugin DLLs"]
```

Sources:
- [C/STrace/driver.cpp:1-11]()
- [C/STrace/STrace.vcxproj:131-139]()

### 7.2 User Mode Interface

The driver provides a user-mode interface through a device object, allowing applications like STraceCLI to control the driver:

```mermaid
sequenceDiagram
    participant STraceCLI as "STraceCLI"
    participant DevNode as "\\Device\\STrace"
    participant Driver as "STrace Driver"
    
    STraceCLI->>DevNode: CreateFile()
    DevNode->>Driver: IRP_MJ_CREATE
    Driver-->>STraceCLI: Handle
    
    STraceCLI->>DevNode: DeviceIoControl(IOCTL_LOADDLL)
    DevNode->>Driver: IRP_MJ_DEVICE_CONTROL
    Driver->>Driver: HandleDllLoad()
    Driver-->>STraceCLI: Status
    
    STraceCLI->>DevNode: DeviceIoControl(IOCTL_UNLOADDLL)
    DevNode->>Driver: IRP_MJ_DEVICE_CONTROL
    Driver->>Driver: HandleDllUnLoad()
    Driver-->>STraceCLI: Status
    
    STraceCLI->>DevNode: CloseHandle()
    DevNode->>Driver: IRP_MJ_CLEANUP & IRP_MJ_CLOSE
    Driver-->>STraceCLI: Success
```

Sources:
- [C/STrace/driver.cpp:283-306]()
- [C/STrace/driver.cpp:308-335]()
- [C/STrace/driver.cpp:337-369]()
- [C/STrace/driver.cpp:456-518]()

## Summary

The STrace Driver is the core component of the STrace system, providing kernel-level interception of system calls and ETW events in a PatchGuard-compatible way. It manages the loading and execution of plugins, provides an interface for user-mode applications, and handles the complexities of kernel-mode operations. The driver's extensible architecture allows for a wide range of monitoring and tracing capabilities through its plugin system, making it a powerful tool for system analysis and debugging.

For more information about the specific plugin development and interfaces, see [Plugin Interface](#2.4). For details on the dynamic tracing capabilities, see [Dynamic Tracing](#2.3).

---

# Page: ETW Logging System

# ETW Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/EtwLogger.cpp](C/STrace/EtwLogger.cpp)
- [C/STrace/EtwLogger.h](C/STrace/EtwLogger.h)
- [C/STrace/vector.h](C/STrace/vector.h)

</details>



The ETW Logging System in STrace provides a kernel-mode interface to the Windows Event Tracing for Windows (ETW) framework. This system allows the STrace driver and its plugins to emit structured events that can be captured by ETW consumers for monitoring, debugging, and analysis purposes. For information about the broader dynamic tracing capabilities, see [Dynamic Tracing](#2.3).

## 1. Overview

The ETW Logging System enables STrace to emit structured event data that integrates with the Windows event logging infrastructure. It handles the complexities of registering ETW providers, defining event metadata, and efficiently writing events with various field types.

Key capabilities include:
- Creation and registration of ETW providers
- Definition of custom event types with structured fields
- Efficient caching of providers and events
- Support for diverse field types (integers, strings, GUIDs, etc.)
- Thread-safe event emission from kernel mode

Sources: [C/STrace/EtwLogger.h:1-81](), [C/STrace/EtwLogger.cpp:1-30]()

## 2. Architecture

The ETW Logging System consists of several core components that work together to provide a clean interface for event tracing.

```mermaid
classDiagram
    class EtwProvider {
        -LPCGUID m_guid
        -REGHANDLE m_regHandle
        -EVENT_DATA_DESCRIPTOR m_providerMetadataDesc
        -MyVector~EtwProviderEvent~ m_events
        +Initialize(const char* name)
        +AddEvent(const char* eventName, int numberOfFields, va_list fields)
        +WriteEvent(const char* eventName, uint8_t eventLevel, uint8_t eventChannel, uint64_t keyword, int numberOfFields, va_list fields)
        +Guid() const
    }
    
    class EtwProviderEvent {
        -EVENT_DATA_DESCRIPTOR m_eventMetadataDesc
        +Initialize(const char* eventName, int numberOfFields, va_list fields)
        +Name() const
        +MetadataDescriptor() const
    }
    
    class g_ProviderCache {
        <<global>>
        MyVector~EtwProvider~
    }
    
    class EtwTrace {
        <<function>>
        +NTSTATUS(providerName, providerGuid, eventName, eventLevel, eventChannel, keyword, numberOfFields, ...)
    }
    
    EtwTrace --> g_ProviderCache : "uses"
    g_ProviderCache --> EtwProvider : "contains"
    EtwProvider --> EtwProviderEvent : "contains"
```

**Core Components:**

1. **EtwProvider**: Manages registration with the Windows ETW subsystem and maintains a collection of event definitions.
2. **EtwProviderEvent**: Represents a specific event type with metadata defining its structure.
3. **g_ProviderCache**: A global cache of provider instances that prevents unnecessary re-registrations.
4. **EtwTrace**: The primary function for emitting events, handling provider creation if needed.

Sources: [C/STrace/EtwLogger.h:32-65](), [C/STrace/EtwLogger.cpp:121-193](), [C/STrace/EtwLogger.cpp:544-597]()

## 3. Provider Lifecycle

The following diagram illustrates how providers are created, cached, and used for emitting events:

```mermaid
sequenceDiagram
    participant Client as "Driver/Plugin"
    participant EtwTrace as "EtwTrace Function"
    participant Cache as "g_ProviderCache"
    participant Provider as "EtwProvider"
    participant Windows as "Windows ETW Subsystem"
    
    Client->>EtwTrace: Call EtwTrace(providerName, guid, eventName, ...)
    EtwTrace->>Cache: FindProvider(guid)
    
    alt Provider exists
        Cache-->>EtwTrace: Return existing provider
    else Provider doesn't exist
        EtwTrace->>Cache: Create new provider
        Cache->>Provider: Initialize(providerName)
        Provider->>Windows: EtwRegister(guid)
        Windows-->>Provider: Return register handle
        Provider->>Windows: EtwSetInformation(metadata)
        Provider-->>Cache: Provider initialized
        Cache-->>EtwTrace: Return new provider
    end
    
    EtwTrace->>Provider: AddEvent(eventName, ...)
    
    alt Event exists
        Provider-->>EtwTrace: Event already defined
    else Event doesn't exist
        Provider->>Provider: Create and initialize new event
    end
    
    EtwTrace->>Provider: WriteEvent(eventName, ...)
    Provider->>Windows: EtwWrite(eventDescriptor, data)
    Windows-->>Provider: Write result
    Provider-->>EtwTrace: Return status
    EtwTrace-->>Client: Return status
```

Sources: [C/STrace/EtwLogger.cpp:531-597](), [C/STrace/EtwLogger.cpp:143-176](), [C/STrace/EtwLogger.cpp:195-212]()

## 4. ETW Field Types

The ETW Logging System supports a wide range of field types for event data. Each field has an "in type" that specifies how the data is formatted when sent to ETW, and optionally an "out type" that specifies how the data should be displayed by ETW consumers.

### 4.1. Field Type Definitions

Field types are defined as a combination of input and output types:

```
ETW_FIELD(in, out) = (in | 0x80 | out << 8)
```

Where:
- `in` specifies how the data is stored (e.g., INT32, STRING)
- `out` specifies how the data should be displayed (e.g., HEX, STRING)

The system provides many predefined field types for common use cases, such as:

| Field Type | Description | Input Type | Output Type |
|------------|-------------|------------|-------------|
| EtwFieldInt8 | 8-bit signed integer | EtwInInt8 | Default |
| EtwFieldUInt8 | 8-bit unsigned integer | EtwInUInt8 | Default |
| EtwFieldInt32 | 32-bit signed integer | EtwInInt32 | Default |
| EtwFieldHexInt32 | 32-bit integer displayed as hex | EtwInHexInt32 | EtwOutHex |
| EtwFieldString | ASCII string | EtwInAnsiString | Default |
| EtwFieldWideString | Unicode string | EtwInUnicodeString | Default |
| EtwFieldGuid | GUID structure | EtwInGuid | Default |
| EtwFieldPid | Process ID | EtwInUInt32 | EtwOutPid |

Sources: [C/STrace/EtwLogger.cpp:10-112]()

## 5. Event Metadata and Emission

When an event is emitted, the system creates metadata to describe the event structure and its fields. This metadata is essential for consumers to properly interpret the event data.

### 5.1. Event Metadata Structure

Each event has metadata containing:
- Total length of the metadata structure
- Event tag (usually 0)
- Event name
- Field metadata (name, in-type, optional out-type)

```mermaid
graph TD
    subgraph "Event Metadata"
        TotalLength["TotalLength (2 bytes)"]
        Tag["Tag (1 byte)"]
        EventName["EventName (variable)"]
        
        subgraph "Field 1 Metadata"
            Field1Name["Field Name (variable)"]
            Field1InType["In Type (1 byte)"]
            Field1OutType["Out Type (0-1 byte)"]
        end
        
        subgraph "Field 2 Metadata"
            Field2Name["Field Name (variable)"]
            Field2InType["In Type (1 byte)"]
            Field2OutType["Out Type (0-1 byte)"]
        end
    end
    
    TotalLength --> Tag
    Tag --> EventName
    EventName --> Field1Name
    Field1Name --> Field1InType
    Field1InType --> Field1OutType
    Field1OutType --> Field2Name
    Field2Name --> Field2InType
    Field2InType --> Field2OutType
```

Sources: [C/STrace/EtwLogger.cpp:426-506](), [C/STrace/EtwLogger.h:22-27]()

### 5.2. Event Emission Process

When writing an event:

1. The system locates the event metadata in the provider
2. Creates an array of EVENT_DATA_DESCRIPTOR structures
   - First descriptor points to provider metadata
   - Second descriptor points to event metadata
   - Remaining descriptors point to field values
3. Creates an EVENT_DESCRIPTOR with level, channel, and keyword
4. Calls EtwWrite() to emit the event

Sources: [C/STrace/EtwLogger.cpp:213-276]()

## 6. Provider Management

Providers are registered with the Windows ETW subsystem using GUIDs. The system maintains a global cache of providers to avoid redundant registrations.

### 6.1. Provider Caching

The `g_ProviderCache` is a global vector that stores all created ETW providers. When `EtwTrace()` is called, it:

1. Looks for an existing provider with the given GUID in the cache
2. If found, uses that provider
3. If not found, creates a new provider, initializes it, and adds it to the cache

This caching mechanism optimizes performance when multiple events are emitted from the same provider over time.

Sources: [C/STrace/EtwLogger.cpp:8](), [C/STrace/EtwLogger.cpp:531-578]()

## 7. Usage Example

Below is a simplified example of how a plugin might use the ETW Logging System:

```cpp
// Define a provider GUID
const GUID MY_PROVIDER_GUID = { /* ... */ };

// Use EtwTrace to emit an event
EtwTrace(
    "MyProvider",               // Provider name
    &MY_PROVIDER_GUID,          // Provider GUID
    "FileAccess",               // Event name
    1,                          // Event level (1=Critical)
    0,                          // Event channel
    0,                          // Keyword
    3,                          // Number of fields
    "FileName", EtwFieldString, filename,
    "AccessType", EtwFieldUInt32, accessType,
    "ProcessId", EtwFieldPid, processId
);
```

The system handles:
- Creating and registering the provider if needed
- Creating the event metadata if this is the first time this event is emitted
- Properly formatting and emitting the event data to the Windows ETW subsystem

Sources: [C/STrace/EtwLogger.cpp:544-597]()

## 8. Implementation Considerations

The ETW Logging System has several important implementation considerations:

1. **IRQL Constraints**: ETW provider registration can only occur at PASSIVE_LEVEL, so EtwTrace checks the current IRQL.
2. **Memory Management**: The system carefully manages memory, freeing all allocated resources when providers and events are destroyed.
3. **Field Size Determination**: The system includes logic to determine the size of various field types for proper memory allocation.
4. **Provider Metadata**: Each provider includes metadata to identify itself to the ETW subsystem.

Sources: [C/STrace/EtwLogger.cpp:556-558](), [C/STrace/EtwLogger.cpp:296-376]()

## 9. Integration with STrace System

The ETW Logging System is integrated with the STrace system through the Plugin API interface, allowing plugins to emit ETW events when certain conditions are met.

```mermaid
graph TD
    subgraph "STrace Driver"
        Driver["Driver Core"]
        PluginSystem["Plugin Management"]
        DynamicTrace["Dynamic Trace System"]
    end
    
    subgraph "ETW Subsystem"
        EtwTrace["EtwTrace Function"]
        ProviderCache["g_ProviderCache"]
        EtwProviders["EtwProvider Instances"]
        WindowsETW["Windows ETW Subsystem"]
    end
    
    subgraph "Plugins"
        FileDeletePlugin["FileDeleteRecordPlugin"]
        LogSyscallsPlugin["LogSyscallsPlugin"]
        CustomPlugins["Custom Plugins"]
    end
    
    Driver --> PluginSystem
    PluginSystem --> FileDeletePlugin
    PluginSystem --> LogSyscallsPlugin
    PluginSystem --> CustomPlugins
    
    FileDeletePlugin --> EtwTrace
    LogSyscallsPlugin --> EtwTrace
    CustomPlugins --> EtwTrace
    
    EtwTrace --> ProviderCache
    ProviderCache --> EtwProviders
    EtwProviders --> WindowsETW
    
    Driver --> DynamicTrace
```

The `EtwTrace` function is exposed to plugins through the `PluginApis` structure, allowing them to emit ETW events when they detect interesting activities in the system.

Sources: [C/STrace/EtwLogger.h:72-81]()

---

# Page: Dynamic Tracing

# Dynamic Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/DynamicTrace.cpp](C/STrace/DynamicTrace.cpp)
- [C/STrace/DynamicTrace.h](C/STrace/DynamicTrace.h)
- [C/STrace/driver.cpp](C/STrace/driver.cpp)

</details>



## Overview

STrace's Dynamic Tracing subsystem enables the interception and analysis of Windows system calls and ETW events at runtime. This component provides thread-local storage mechanisms, memory access functions, and trace API integration capabilities that allow plugins to safely interact with the Windows kernel without triggering system crashes.

For information about the plugin interface that leverages these capabilities, see [Plugin Interface](#2.4). For ETW event handling, see [ETW Logging System](#2.2).

## Thread-Local Storage System

The Thread-Local Storage (TLS) system maintains per-thread contextual data throughout tracing operations, which is essential for preserving state between entry and exit points of system calls.

### TLSData Structure

```mermaid
classDiagram
    class TLSData {
        +uint64_t calldepth
        +uint64_t arbitraryData[MAX_TLS_SLOT]
        +alignas(CallerInfo) char callerinfo[sizeof(CallerInfo)]
        +getCallerInfo() const CallerInfo&
        +getCallerInfo() CallerInfo&
    }
```

The TLSData structure contains:

- `calldepth`: Tracks recursion depth of trace calls
- `arbitraryData`: Array of 64 slots for storing arbitrary data values
- `callerinfo`: Information about the caller, including process details and stack frames

Sources: [C/STrace/DynamicTrace.h:27-43]()

### TLS Management

The TLS management system uses a Windows kernel lookaside list to efficiently allocate and deallocate TLS structures:

```mermaid
sequenceDiagram
    participant Probe as "System Call Probe"
    participant TLS as "TLS Manager"
    participant Memory as "Lookaside List"
    
    Probe->>TLS: EnterProbe()
    TLS->>TLS: Check existing TLS
    alt TLS doesn't exist
        TLS->>Memory: ExAllocateFromLookasideListEx()
        Memory-->>TLS: Return new TLSData
        TLS->>TLS: Initialize CallerInfo
    end
    TLS->>TLS: Increment call depth
    Probe->>Probe: Process system call
    Probe->>TLS: ExitProbe(shouldFree)
    TLS->>TLS: Decrement call depth
    alt Call depth is zero and shouldFree=true
        TLS->>Memory: ExFreeToLookasideListEx()
        Memory-->>TLS: Free memory
    end
```

Two key functions manage TLS data access:

- `SetTLSData(uint64_t value, uint8_t slot)`: Stores a value in a specific TLS slot
- `GetTLSData(uint64_t& value, uint8_t slot)`: Retrieves a value from a specific TLS slot

Sources: [C/STrace/DynamicTrace.cpp:67-117](), [C/STrace/DynamicTrace.h:112-179]()

## Memory Access Functionality

### TraceAccessMemory Function

The `TraceAccessMemory` function provides a safe way to read or write memory that might be invalid, without causing system crashes:

```mermaid
flowchart TD
    Start["TraceAccessMemory()"] --> PrepParam["Prepare source/dest pointers"]
    PrepParam --> UserSpaceCheck{"Memory in user space?"}
    UserSpaceCheck -->|"Yes"| ProbeMemory["Probe memory"]
    UserSpaceCheck -->|"No"| ReadWriteLoop["Begin read/write loop"]
    ProbeMemory --> ProbeSuccess{"Probe successful?"}
    ProbeSuccess -->|"No"| ReturnFalse1["Return FALSE"]
    ProbeSuccess -->|"Yes"| ReadWriteLoop
    ReadWriteLoop --> ChunkCheck{"NumberOfBytes < ChunkSize?"}
    ChunkCheck -->|"Yes"| ReturnFalse2["Return FALSE"]
    ChunkCheck -->|"No"| SwitchCase{"Switch on ChunkSize"}
    SwitchCase --> Case1["Case 1: byte access"]
    SwitchCase --> Case2["Case 2: word access"]
    SwitchCase --> Case4["Case 4: dword access"]
    SwitchCase --> Case8["Case 8: qword access"]
    Case1 --> UpdatePointers["Update pointers and counters"]
    Case2 --> UpdatePointers
    Case4 --> UpdatePointers
    Case8 --> UpdatePointers
    UpdatePointers --> MoreBytes{"More bytes to process?"}
    MoreBytes -->|"Yes"| ChunkCheck
    MoreBytes -->|"No"| ReturnTrue["Return TRUE"]
```

Key characteristics:
- Supports both read and write operations
- Handles different chunk sizes (1, 2, 4, or 8 bytes)
- Safely probes user-space memory before access
- Uses exception handling to catch and manage access violations

Sources: [C/STrace/DynamicTrace.cpp:5-65](), [C/STrace/DynamicTrace.h:187-204]()

### Kernel Exception Integration

The `TraceAccessMemory` function contains special design elements to integrate with Windows kernel fault handling:

1. Marked as `__declspec(noinline)` to ensure it has distinct function boundaries
2. Uses `__try/__except` blocks to catch memory access violations
3. The Windows kernel identifies this function's boundaries via the unwind information and returns `STATUS_ACCESS_VIOLATION` instead of triggering a bugcheck

This mechanism is documented in the code comment:

```
This is a very special read/write routine that interacts with MmAccessFault to avoid 
PAGE_FAULT_IN_NON_PAGED area bugchecks. When dtrace is loaded this routines start/end 
address is recorded... Any faults that occur within this boundary will _not_ BugCheck due to 
hardcoded logic in the kernel fault routines.
```

Sources: [C/STrace/DynamicTrace.h:187-204]()

## Trace API Integration

The Dynamic Tracing system interfaces with the Windows kernel through the `TraceApi` structure.

### TraceApi Structure

```mermaid
classDiagram
    class TraceApi {
        +uint32_t supported_flags
        +uint32_t kthread_tracingprivatedata_offset
        +uint32_t kthread_tracingprivatedata_arraysize
        +uint32_t kthread_trapframe_offset
        +uint64_t kthread_teb_offset
        +NTSTATUS(*KeSetSystemServiceCallback)(const char*, BOOLEAN, ULONG64, ULONG64)
        +NTSTATUS(*EtwRegisterEventCallback)(UINT32, ULONG64, ULONG64)
        +PKTHREAD(*PsGetBaseTrapFrame)(PKTHREAD, void*)
        +bool EnterProbe()
        +bool ExitProbe(bool shouldFree)
        +bool isCallFromInsideProbe()
        +TLSData* getRawTLSData()
    }
```

The `TraceApi` structure provides:
- Access to kernel thread data structures via offsets
- Functions to register system call and ETW callbacks
- Methods to manage probe entry and exit
- Access to thread-local storage data

Sources: [C/STrace/DynamicTrace.h:49-180]()

### System Call Interception Flow

```mermaid
sequenceDiagram
    participant SysCall as "System Call"
    participant Entry as "StpCallbackEntry"
    participant Plugin as "Plugin Callback"
    participant Exit as "StpCallbackReturn"
    
    SysCall->>Entry: System call invoked
    Entry->>Entry: TraceSystemApi->EnterProbe()
    Entry->>Entry: Check if inside probe
    Entry->>Entry: Get TLS data
    Entry->>Entry: Check if call is targeted
    Entry->>Plugin: Call plugin entry callback
    Plugin->>Plugin: Process parameters
    Plugin->>SysCall: Execute original syscall
    SysCall->>Exit: System call completes
    Exit->>Exit: TraceSystemApi->EnterProbe()
    Exit->>Exit: Check if inside probe
    Exit->>Exit: Get TLS data
    Exit->>Plugin: Call plugin return callback
    Plugin->>Plugin: Process return value
    Exit->>Exit: TraceSystemApi->ExitProbe(true)
```

Sources: [C/STrace/driver.cpp:148-209]()

## Integration with Driver and Plugins

The Dynamic Tracing system is tightly integrated with the STrace driver and plugin architecture.

### Plugin Function Registration

```mermaid
classDiagram
    class PluginData {
        +tStpIsTarget pIsTarget
        +tStpCallbackEntryPlugin pCallbackEntry
        +tStpCallbackReturnPlugin pCallbackReturn
        +tDtEtwpEventCallback pDtEtwpEventCallback
        +tStpInitialize pInitialize
        +tStpDeInitialize pDeInitialize
        +isLoaded() bool
        +setPluginData(...) bool
        +freePluginData() bool
    }
    
    class DriverAPI {
        +SetCallbackApi(const char* syscallName, ULONG64 probeId)
        +UnSetCallbackApi(const char* syscallName)
        +SetEtwCallback(GUID providerGuid)
        +UnSetEtwCallback()
    }
    
    DriverAPI --> "Windows Kernel" : registers callbacks
    PluginData --> DriverAPI : uses
```

When a plugin is loaded:
1. The driver maps the plugin DLL into kernel memory
2. Function pointers are extracted from the plugin exports
3. A `PluginApis` structure is provided to the plugin's initialization function
4. The plugin registers for specific system calls or ETW events

Sources: [C/STrace/driver.cpp:12-73](), [C/STrace/driver.cpp:371-425]()

### TLS Management in Callback Flow

The Thread-Local Storage system is managed throughout the callback flow:

1. When a system call is intercepted, `EnterProbe()` is called to increment the call depth
2. If no TLS data exists, it is allocated from the lookaside list
3. During processing, `SetTLSData()` and `GetTLSData()` allow plugins to store arbitrary data
4. When the system call completes, `ExitProbe(true)` decrements the call depth
5. If the call depth reaches zero, TLS data is freed back to the lookaside list

This approach ensures that TLS data exists precisely for the duration of a system call trace, minimizing memory usage while providing a reliable data storage mechanism for plugins.

Sources: [C/STrace/driver.cpp:148-209](), [C/STrace/DynamicTrace.h:112-179]()

## Initialization and Cleanup

The Dynamic Tracing system requires initialization before use:

```c
// Initialize TLS lookaside list
Status = ExInitializeLookasideListEx(&TLSLookasideList, NULL, NULL, PagedPool,
        EX_LOOKASIDE_LIST_EX_FLAGS_RAISE_ON_FAIL, sizeof(TLSData), 
        DRIVER_POOL_TAG, NULL);
```

During driver shutdown or device cleanup, the lookaside list is properly destroyed:

```c
if (TlsLookasideInitialized) {
    ExDeleteLookasideListEx(&TLSLookasideList);
    TlsLookasideInitialized = false;
}
```

Sources: [C/STrace/driver.cpp:489-497](), [C/STrace/driver.cpp:359-362]()

## Summary

The Dynamic Tracing subsystem of STrace provides the core functionality needed to intercept and monitor Windows system calls and ETW events at runtime. Through its thread-local storage system, safe memory access functions, and kernel integration mechanisms, it enables plugins to safely interact with the Windows kernel while maintaining stability and preventing system crashes.

---

# Page: Plugin Interface

# Plugin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/Interface.h](C/STrace/Interface.h)
- [C/STrace/driver.cpp](C/STrace/driver.cpp)

</details>



The Plugin Interface is the core mechanism that allows STrace to be extended with custom functionality. It defines the communication protocol between the STrace driver and loadable plugins, enabling plugins to intercept and modify system calls and ETW events. This page documents the interface structure, callback mechanisms, and API functions available to plugin developers. For information about specific plugin implementations, see [Plugins](#3).

## Interface Architecture Overview

The STrace Plugin Interface provides a well-defined boundary between the kernel driver and plugin modules. Plugins are implemented as DLLs that are manually mapped into kernel space. Each plugin must export specific functions that the driver calls to initialize the plugin and handle events.

```mermaid
graph TB
    subgraph "STrace Driver"
        PluginApis["PluginApis Structure"]
        PluginData["PluginData Class"]
        CallbackHandlers["Callback Handlers\nStpCallbackEntry\nStpCallbackReturn\nDtEtwpEventCallback"]
        PluginLoader["Plugin Loader\nManualMapper"]
    end
    
    subgraph "Plugin DLL"
        StpIsTarget["StpIsTarget()"]
        StpInitialize["StpInitialize()"]
        StpDeInitialize["StpDeInitialize()"]
        StpCallbackEntryPlugin["StpCallbackEntryPlugin()"]
        StpCallbackReturnPlugin["StpCallbackReturnPlugin()"]
        DtEtwpEventCallback["DtEtwpEventCallback()"]
    end
    
    PluginLoader -->|"Loads and maps"| Plugin["Plugin DLL"]
    PluginApis -->|"Provides APIs"| StpInitialize
    PluginData -->|"Stores function pointers"| Plugin
    CallbackHandlers -->|"Dispatches to"| StpCallbackEntryPlugin
    CallbackHandlers -->|"Dispatches to"| StpCallbackReturnPlugin
    CallbackHandlers -->|"Dispatches to"| DtEtwpEventCallback
    StpIsTarget -->|"Filters events"| CallbackHandlers
```

**Diagram: Plugin Interface Architecture**

Sources: [C/STrace/driver.cpp:12-73](), [C/STrace/driver.cpp:371-425](), [C/STrace/Interface.h:49-78]()

## Core Interface Components

The Plugin Interface consists of several key components that form the contract between the STrace driver and plugins:

### PluginApis Structure

The `PluginApis` class provides plugins with access to driver functionality. It's passed to plugins during initialization and contains function pointers to various driver services:

```mermaid
classDiagram
    class PluginApis {
        +tSetTlsData pSetTlsData
        +tGetTlsData pGetTlsData
        +tLogPrintApi pLogPrint
        +tEtwTraceApi pEtwTrace
        +tSetCallbackApi pSetCallback
        +tUnSetCallbackApi pUnsetCallback
        +tSetEtwCallbackApi pEtwSetCallback
        +tUnSetEtwCallbackApi pEtwUnSetCallback
        +tMmGetSystemRoutineAddress pGetSystemRoutineAddress
        +tTraceAccessMemory pTraceAccessMemory
    }
```

**Diagram: PluginApis Structure**

The `PluginApis` structure provides these essential functions:

| Function | Purpose |
|----------|---------|
| `pSetTlsData` | Store thread-local data for the current operation |
| `pGetTlsData` | Retrieve previously stored thread-local data |
| `pLogPrint` | Write messages to the STrace log file |
| `pEtwTrace` | Generate ETW events |
| `pSetCallback` | Register for syscall notifications |
| `pUnsetCallback` | Unregister from syscall notifications |
| `pEtwSetCallback` | Register for ETW event notifications |
| `pEtwUnSetCallback` | Unregister from ETW event notifications |
| `pGetSystemRoutineAddress` | Locate kernel functions by name |
| `pTraceAccessMemory` | Safely read or write memory |

Sources: [C/STrace/Interface.h:49-78](), [C/STrace/driver.cpp:404-407]()

### MachineState Structure

The `MachineState` structure provides plugins with access to syscall parameters and allows plugins to modify them or redirect the syscall:

```mermaid
classDiagram
    class MachineState {
        +uint32_t paramCount
        +uint32_t regArgsSize
        +uint64_t* pStackArgs
        +uint64_t* pRegArgs
        +read_argument(uint32_t idx)
        +write_argument(uint32_t idx, T value)
        +redirect_syscall(uint64_t pFn)
        +read_return_value()
        +write_return_value(T value)
    }
```

**Diagram: MachineState Structure**

The `MachineState` structure allows plugins to:
- Read syscall arguments (from both registers and stack)
- Modify syscall arguments
- Read and modify return values
- Redirect syscalls to alternative implementations

Sources: [C/STrace/Interface.h:15-36]()

### CallerInfo Structure

The `CallerInfo` structure provides context about the process that initiated the syscall:

```mermaid
classDiagram
    class CallerInfo {
        +char processName[100]
        +uint64_t processId
        +StackFrame* frames
        +uint8_t frameDepth
        +bool isWow64
        +CaptureStackTrace()
        +IsTargetProcId()
        +IsTargetProcName()
    }
    
    class StackFrame {
        +uint64_t frameaddress
        +uint64_t modulebase
        +char modulePath[MAX_PATH]
    }
    
    CallerInfo --> StackFrame
```

**Diagram: CallerInfo Structure**

The `CallerInfo` structure contains:
- Process name and ID
- Information about whether the process is running under WOW64
- Call stack information with module details
- Helper functions for determining if a process is of interest

Sources: [C/STrace/Interface.h:87-303]()

## Plugin Callback Functions

Plugins must implement several callback functions to interact with the STrace driver:

### Required Callbacks

| Callback | Purpose | Prototype |
|----------|---------|-----------|
| `StpIsTarget` | Determines if a process is of interest | `bool(*tStpIsTarget)(CallerInfo& callerinfo)` |
| `StpCallbackEntryPlugin` | Called before syscall execution | `void(*tStpCallbackEntryPlugin)(ULONG64 pService, ULONG32 probeId, MachineState& ctx, CallerInfo& callerinfo)` |
| `StpCallbackReturnPlugin` | Called after syscall execution | `void(*tStpCallbackReturnPlugin)(ULONG64 pService, ULONG32 probeId, MachineState& ctx, CallerInfo& callerinfo)` |

### Optional Callbacks

| Callback | Purpose | Prototype |
|----------|---------|-----------|
| `StpInitialize` | Called when plugin is loaded | `void(*tStpInitialize)(PluginApis& pApis)` |
| `StpDeInitialize` | Called when plugin is unloaded | `void(*tStpDeInitialize)()` |
| `DtEtwpEventCallback` | Called for ETW events | `void(*tDtEtwpEventCallback)(EVENT_HEADER* EventHeader, ULONG32 a, GUID* ProviderGuid, ULONG32 b)` |

Sources: [C/STrace/Interface.h:305-313](), [C/STrace/driver.cpp:76-79]()

## Plugin Lifecycle

Plugins in STrace follow a specific lifecycle from loading to unloading:

```mermaid
sequenceDiagram
    participant CLI as "STraceCLI"
    participant Driver as "STrace Driver"
    participant Plugin as "Plugin DLL"
    
    CLI->>Driver: IOCTL_LOADDLL
    Driver->>Driver: g_DllMapper.mapImage()
    Driver->>Driver: Resolve exported functions
    
    Driver->>Plugin: StpInitialize(PluginApis)
    Plugin-->>Driver: Store API function pointers
    
    Note over Driver,Plugin: Plugin active - processing events
    
    Driver->>Plugin: StpIsTarget()
    Plugin-->>Driver: true/false
    
    alt Process is target
        Driver->>Plugin: StpCallbackEntryPlugin()
        Plugin-->>Driver: Modify parameters (optional)
        
        Driver->>Driver: Execute syscall
        
        Driver->>Plugin: StpCallbackReturnPlugin()
        Plugin-->>Driver: Modify return value (optional)
    end
    
    CLI->>Driver: IOCTL_UNLOADDLL
    Driver->>Plugin: StpDeInitialize()
    Driver->>Driver: Free plugin resources
```

**Diagram: Plugin Lifecycle**

The lifecycle consists of these stages:
1. **Loading**: The plugin DLL is sent from user mode and manually mapped into kernel space
2. **Initialization**: The `StpInitialize` function is called with the `PluginApis` structure
3. **Operation**: Syscalls and ETW events are filtered through `StpIsTarget` and dispatched to the appropriate callback
4. **Deinitialization**: The `StpDeInitialize` function is called to clean up resources
5. **Unloading**: The plugin is removed from memory

Sources: [C/STrace/driver.cpp:371-454]()

## Callback Dispatch Flow

When a syscall or ETW event occurs, STrace processes it through a specific flow to determine if and how to involve plugins:

```mermaid
graph TD
    Start["Syscall/ETW Event"] --> CheckIRQL["Check IRQL <= DISPATCH_LEVEL"]
    CheckIRQL --> EnterProbe["EnterProbe()"]
    EnterProbe --> CheckInsideProbe["isCallFromInsideProbe()"]
    
    CheckInsideProbe -->|"false"| GetTLS["Get TLS Data"]
    CheckInsideProbe -->|"true"| ExitProbe1["ExitProbe()"]
    
    GetTLS --> CheckPluginLoaded["Is plugin loaded?"]
    CheckPluginLoaded -->|"No"| ExitProbe2["ExitProbe()"]
    CheckPluginLoaded -->|"Yes"| IsTarget["Call StpIsTarget()"]
    
    IsTarget -->|"false"| ExitProbe3["ExitProbe()"]
    IsTarget -->|"true"| PrepareContext["Prepare MachineState"]
    
    PrepareContext --> CallPlugin["Call plugin callback"]
    CallPlugin --> ExitProbe4["ExitProbe()"]
    
    ExitProbe1 --> End["End"]
    ExitProbe2 --> End
    ExitProbe3 --> End
    ExitProbe4 --> End
```

**Diagram: Callback Dispatch Flow**

The dispatch flow includes these key steps:
1. Check if the current IRQL allows callback execution
2. Enter the probe tracking system to prevent recursion
3. Check if the call is recursive; if so, exit
4. Retrieve thread-local storage data
5. Check if a plugin is loaded
6. Call `StpIsTarget` to determine if the process is of interest
7. If the process is a target, prepare the execution context and call the appropriate plugin callback

Sources: [C/STrace/driver.cpp:148-172](), [C/STrace/driver.cpp:183-208](), [C/STrace/driver.cpp:217-230]()

## Plugin Implementation Guidelines

When implementing a plugin for STrace, developers should follow these guidelines:

1. **Export the required functions**:
   - `StpIsTarget`
   - `StpCallbackEntryPlugin`
   - `StpCallbackReturnPlugin`

2. **Store the PluginApis structure**:
   - In `StpInitialize`, save a copy of the provided `PluginApis` structure
   - Use the functions from this structure for all interactions with the driver

3. **Implement efficient target filtering**:
   - The `StpIsTarget` function is called frequently, so keep it lightweight
   - Only return `true` for processes that need monitoring

4. **Handle syscall parameters safely**:
   - Use the `MachineState` methods to read and modify parameters
   - Be cautious when modifying memory structures

5. **Clean up resources**:
   - In `StpDeInitialize`, release any resources allocated by the plugin
   - Unregister callbacks using the appropriate API functions

Sources: [C/STrace/driver.cpp:404-411](), [C/STrace/driver.cpp:427-451]()

## Example Plugin Flow

To illustrate how plugins interact with the STrace system, here's a typical flow for a syscall-monitoring plugin:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NT as "NT Kernel"
    participant STrace as "STrace Driver"
    participant Plugin as "Plugin DLL"
    
    App->>NT: System Call
    NT->>STrace: StpCallbackEntry
    STrace->>Plugin: StpIsTarget
    
    alt Process is target
        STrace->>Plugin: StpCallbackEntryPlugin
        Plugin->>Plugin: Examine parameters
        Plugin->>Plugin: Log or modify
        Plugin-->>STrace: Return (possibly with changes)
        
        STrace->>NT: Continue to original function
        NT->>NT: Execute syscall
        NT->>STrace: StpCallbackReturn
        
        STrace->>Plugin: StpCallbackReturnPlugin
        Plugin->>Plugin: Examine return value
        Plugin->>Plugin: Log or modify
        Plugin-->>STrace: Return (possibly with changes)
    else Process is not target
        STrace->>NT: Continue to original function
        NT->>NT: Execute syscall
        NT->>STrace: StpCallbackReturn
    end
    
    STrace->>App: Return to application
```

**Diagram: Example Plugin Flow**

Sources: [C/STrace/driver.cpp:148-172](), [C/STrace/driver.cpp:183-208]()

## Conclusion

The STrace Plugin Interface provides a powerful extension mechanism that allows for customized system call and ETW event monitoring. By implementing the required callback functions and using the provided APIs, plugins can intercept, analyze, and modify system behavior in a safe and structured way.

For more information on implementing specific types of plugins, see [Plugin Architecture](#3.1).

---

# Page: Plugins

# Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/Interface.h](C/STrace/Interface.h)
- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This page provides an overview of the STrace plugin system, explaining its architecture, lifecycle, and how plugins interact with the STrace driver to extend functionality. For information about the plugin interface details, see [Plugin Interface](#2.4). For guidance on creating custom plugins, see [Creating Custom Plugins](#6.2).

The STrace plugin system replaces the D scripting language used in the original DTrace implementation with a more efficient and flexible DLL-based approach. Unlike the original DTrace which uses a VM in the kernel to execute scripts, STrace directly loads compiled DLLs into kernel space, allowing native code execution during syscall interception for improved performance.

## Plugin System Architecture

The STrace plugin system uses a manual mapping mechanism to load usermode DLLs into kernel space. These DLLs contain exported functions that are called when specific events occur, such as syscall entry and exit points or ETW events. The plugin system provides a comprehensive API that allows plugins to access kernel functionality, modify syscall behavior, and log information.

```mermaid
classDiagram
    class "STrace Driver" {
        +LoadPlugin()
        +UnloadPlugin()
        +RegisterCallback()
        +UnregisterCallback()
    }
    
    class "Plugin DLL" {
        +StpInitialize()
        +StpDeInitialize()
        +StpCallbackEntryPlugin()
        +StpCallbackReturnPlugin()
    }
    
    class "PluginApis" {
        +pSetTlsData
        +pGetTlsData
        +pLogPrint
        +pEtwTrace
        +pSetCallback
        +pUnsetCallback
        +pEtwSetCallback
        +pEtwUnSetCallback
        +pGetSystemRoutineAddress
        +pTraceAccessMemory
    }
    
    class "MachineState" {
        +uint32_t paramCount
        +uint32_t regArgsSize
        +uint64_t* pStackArgs
        +uint64_t* pRegArgs
        +read_argument()
    }
    
    class "CallerInfo" {
        +char processName[100]
        +uint64_t processId
        +StackFrame* frames
        +uint8_t frameDepth
        +bool isWow64
        +CaptureStackTrace()
    }
    
    "STrace Driver" --> "Plugin DLL" : loads
    "STrace Driver" --> "PluginApis" : provides to
    "Plugin DLL" --> "PluginApis" : uses
    "Plugin DLL" --> "MachineState" : manipulates
    "Plugin DLL" --> "CallerInfo" : uses
```

Sources: [C/STrace/Interface.h:14-303](). [README.md:10-13]().

### Key Components

The plugin system consists of several key components that enable communication between the STrace driver and the plugins:

1. **Plugin DLL**: A standard Windows DLL with specific exported functions that the STrace driver calls.
2. **PluginApis**: A structure containing function pointers that plugins use to interact with the driver.
3. **MachineState**: A class representing the state of the machine during a syscall, providing access to parameters.
4. **CallerInfo**: A class containing information about the caller, including process name, ID, and stack trace.

These components work together to allow plugins to intercept, analyze, and potentially modify system calls or handle ETW events.

## Plugin Lifecycle

The plugin lifecycle in STrace consists of loading, initialization, operation, and unloading phases.

```mermaid
sequenceDiagram
    participant CLI as "STraceCLI"
    participant Driver as "STrace Driver"
    participant Mapper as "Manual Mapper"
    participant Plugin as "Plugin DLL"
    
    CLI->>Driver: IOCTL_LOADDLL (plugin path)
    Driver->>Mapper: Map DLL into kernel
    Mapper-->>Driver: Return DLL base address
    Driver->>Mapper: Resolve exports (StpInitialize, etc.)
    Mapper-->>Driver: Return function pointers
    Driver->>Driver: Create PluginApis structure
    Driver->>Plugin: Call StpInitialize(PluginApis)
    Plugin->>Driver: Register callbacks via PluginApis
    Driver-->>CLI: Return success status
    
    Note over CLI,Plugin: Plugin now active and processing events
    
    CLI->>Driver: IOCTL_UNLOADDLL
    Driver->>Plugin: Call StpDeInitialize()
    Driver->>Driver: Unregister callbacks
    Driver->>Mapper: Free plugin resources
    Driver-->>CLI: Return success status
```

Sources: [README.md:10-12]().

### Loading and Initialization

When a plugin is loaded:

1. The STrace CLI sends an IOCTL to the driver with the path to the plugin DLL.
2. The driver manually maps the DLL into kernel space without using standard Windows loader mechanisms.
3. The driver resolves the exported functions from the plugin.
4. The driver creates a `PluginApis` structure containing function pointers for the plugin to use.
5. The driver calls the plugin's `StpInitialize` function, passing the `PluginApis` structure.
6. The plugin registers callbacks for specific events (syscalls, ETW events) using the provided APIs.

### Operation

During operation:

1. When a relevant event occurs (e.g., a syscall is made), the driver checks if a plugin has registered for that event.
2. If a plugin is registered, the driver calls the appropriate callback function in the plugin.
3. The plugin can analyze the event, modify parameters (for entry callbacks), or change return values (for return callbacks).
4. The plugin can use the provided APIs to log information, trace memory, or perform other actions.

### Unloading

When a plugin is unloaded:

1. The STrace CLI sends an IOCTL to the driver to unload the plugin.
2. The driver calls the plugin's `StpDeInitialize` function.
3. The driver unregisters all callbacks associated with the plugin.
4. The driver frees the resources used by the plugin.

## Plugin Interface Functions

The plugin interface consists of several key functions that plugins must export:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `StpInitialize` | Initialize the plugin | `PluginApis& pApis` |
| `StpDeInitialize` | Clean up plugin resources | None |
| `StpCallbackEntryPlugin` | Called before syscall execution | `ULONG64 pService, ULONG32 probeId, MachineState& ctx, CallerInfo& callerinfo` |
| `StpCallbackReturnPlugin` | Called after syscall execution | `ULONG64 pService, ULONG32 probeId, MachineState& ctx, CallerInfo& callerinfo` |

A plugin can decide which callbacks to implement based on its purpose. For example, a syscall logging plugin might implement both entry and return callbacks, while a file monitoring plugin might only need the entry callback for specific file-related syscalls.

Sources: [C/STrace/Interface.h:310-314]().

## Plugin APIs

The `PluginApis` structure provides plugins with access to various driver functions:

```mermaid
classDiagram
    class "PluginApis" {
        +tSetTlsData pSetTlsData
        +tGetTlsData pGetTlsData
        +tLogPrintApi pLogPrint
        +tEtwTraceApi pEtwTrace
        +tSetCallbackApi pSetCallback
        +tUnSetCallbackApi pUnsetCallback
        +tSetEtwCallbackApi pEtwSetCallback
        +tUnSetEtwCallbackApi pEtwUnSetCallback
        +tMmGetSystemRoutineAddress pGetSystemRoutineAddress
        +tTraceAccessMemory pTraceAccessMemory
    }
```

These APIs enable plugins to:

1. **Store and retrieve thread-local data**: Using `pSetTlsData` and `pGetTlsData` to maintain state between entry and return callbacks.
2. **Log information**: Using `pLogPrint` to output debugging or informational messages.
3. **Generate ETW events**: Using `pEtwTrace` to create custom ETW events.
4. **Register callbacks**: Using `pSetCallback` and `pEtwSetCallback` to register for syscall and ETW events.
5. **Access memory safely**: Using `pTraceAccessMemory` to safely read or write memory in various contexts.
6. **Resolve kernel functions**: Using `pGetSystemRoutineAddress` to get the address of kernel functions.

Sources: [C/STrace/Interface.h:38-78]().

## Available Plugins

STrace includes several example plugins that demonstrate different use cases:

| Plugin | Purpose |
|--------|---------|
| LogSyscallsPlugin | Logs all system calls and their parameters |
| FileDeleteRecordPlugin | Monitors and backs up deleted files |
| EtwCallbackPlugin | Handles ETW events |
| AddNewEtwEventPlugin | Generates custom ETW events |

These plugins serve as examples for developers who want to create their own plugins. For detailed information about each plugin, see their respective wiki pages ([ETW Callback Plugin](#3.2), [File Delete Record Plugin](#3.3), [Log Syscalls Plugin](#3.4), [Add New ETW Event Plugin](#3.5)).

Sources: [README.md:23-28]().

## C++ vs Rust Implementation

STrace has two implementations of the plugin system:

1. **C++ Implementation**: Uses DLL-based plugins for high performance.
2. **Rust Implementation**: Uses WASM-based plugins for better sandboxing, though with performance limitations.

The C++ implementation is the primary, production-ready version, while the Rust implementation is experimental and demonstrates an alternative approach with different security and performance characteristics.

```mermaid
graph TD
    subgraph "C++ Implementation"
        CPPDriver["STrace Driver (C++)"]
        DLLPlugins["DLL-based Plugins"]
        NativeCode["Native Code Execution"]
        CPPDriver --> DLLPlugins
        DLLPlugins --> NativeCode
    end
    
    subgraph "Rust Implementation"
        RustDriver["STrace Driver (Rust)"]
        WasmPlugins["WASM-based Plugins"]
        WasmiInterpreter["WASMI Interpreter"]
        RustDriver --> WasmiInterpreter
        WasmiInterpreter --> WasmPlugins
    end
    
    CPPDriver -->|"Primary\nImplementation"| Windows["Windows Kernel"]
    RustDriver -->|"Experimental\nImplementation"| Windows
```

The Rust implementation uses a WebAssembly (WASM) interpreter to run WASM scripts in the kernel, providing better sandboxing but at the cost of performance. This approach is more similar to the original DTrace implementation that uses a VM, but with a more modern language than D.

Sources: [README.md:18-19]().

## Best Practices for Plugin Development

When developing plugins for STrace, consider the following best practices:

1. **Minimize kernel execution time**: Keep plugin code efficient, as it runs synchronously with system calls.
2. **Handle errors gracefully**: Always check return values and handle potential failures.
3. **Limit memory allocations**: Excessive memory allocations in the kernel can lead to resource depletion.
4. **Use provided safety mechanisms**: Use `pTraceAccessMemory` for safe memory access rather than direct pointers.
5. **Clean up resources**: Ensure all resources are released in the `StpDeInitialize` function.
6. **Be selective with callbacks**: Only register callbacks for the specific syscalls or events you need to monitor.

For detailed guidance on creating custom plugins, see [Creating Custom Plugins](#6.2).

Sources: [README.md:60-63]().

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/Interface.h](C/STrace/Interface.h)
- [C/STrace/driver.cpp](C/STrace/driver.cpp)
- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This page documents the plugin architecture of STrace, explaining how plugins are loaded, initialized, and how they interact with the STrace driver. STrace uses a plugin-based approach that allows extending the system's functionality without modifying the core driver. For information about specific plugins, see the individual plugin pages: [ETW Callback Plugin](#3.2), [File Delete Record Plugin](#3.3), [Log Syscalls Plugin](#3.4), and [Add New ETW Event Plugin](#3.5).

## Overview

STrace implements a DLL-based plugin system as a replacement for the VM + scripting environment found in the original DTrace. The plugin system manually maps standard Windows DLLs into the kernel address space, allowing the execution of native code between syscall entry and return points. This approach provides better performance than script interpretation while still allowing for runtime loading of tracing functionality.

```mermaid
flowchart TD
    subgraph "User Mode"
        CLI["STraceCLI"]
        DLL["Plugin DLL"]
    end
    
    subgraph "Kernel Mode"
        Driver["STrace Driver"]
        ManualMapper["Manual Mapper"]
        PluginMgr["Plugin Management"]
        Callbacks["System Callbacks"]
    end
    
    CLI -->|"IOCTL_LOADDLL"| Driver
    Driver -->|"Load DLL"| ManualMapper
    ManualMapper -->|"Map into\nkernel space"| PluginMgr
    PluginMgr -->|"Initialize\nPlugin"| PluginMgr
    PluginMgr -->|"Register\nCallbacks"| Callbacks
    Callbacks -->|"Invoke on\nsyscall/ETW"| PluginMgr
```

Sources: [C/STrace/driver.cpp:371-425](), [C/STrace/driver.cpp:427-454](), [README.md:10-11]()

## Plugin Data Structure

The `PluginData` class manages the loaded plugin state in the STrace driver. It maintains function pointers to the plugin's exported functions and uses atomic operations to safely load and unload plugins.

```mermaid
classDiagram
    class PluginData {
        -volatile uint64_t pImageBase
        +tStpIsTarget pIsTarget
        +tStpCallbackEntryPlugin pCallbackEntry
        +tStpCallbackReturnPlugin pCallbackReturn
        +tDtEtwpEventCallback pDtEtwpEventCallback
        +tStpInitialize pInitialize
        +tStpDeInitialize pDeInitialize
        +bool isLoaded()
        +bool setPluginData(...)
        +bool freePluginData()
        -void zero()
    }
```

Sources: [C/STrace/driver.cpp:12-73]()

## Plugin Interface

The plugin interface is defined through a set of function typedefs and the `PluginApis` structure which provides the plugin with access to STrace core functionality.

```mermaid
classDiagram
    class PluginApis {
        +tSetTlsData pSetTlsData
        +tGetTlsData pGetTlsData
        +tLogPrintApi pLogPrint
        +tEtwTraceApi pEtwTrace
        +tSetCallbackApi pSetCallback
        +tUnSetCallbackApi pUnsetCallback
        +tSetEtwCallbackApi pEtwSetCallback
        +tUnSetEtwCallbackApi pEtwUnSetCallback
        +tMmGetSystemRoutineAddress pGetSystemRoutineAddress
        +tTraceAccessMemory pTraceAccessMemory
    }

    class MachineState {
        +uint32_t paramCount
        +uint32_t regArgsSize
        +uint64_t* pStackArgs
        +uint64_t* pRegArgs
        +uint64_t read_argument(uint32_t idx)
    }

    class CallerInfo {
        +char processName[100]
        +uint64_t processId
        +StackFrame* frames
        +uint8_t frameDepth
        +bool isWow64
        +void CaptureStackTrace()
        +bool IsTargetProcId(uint64_t pid)
        +bool IsTargetProcName(const char* procName)
    }

    class RequiredPluginExports {
        <<interface>>
        +void StpInitialize(PluginApis& apis)
        +void StpDeInitialize()
        +bool StpIsTarget(CallerInfo& callerinfo)
        +void StpCallbackEntry(...)
        +void StpCallbackReturn(...)
        +void DtEtwpEventCallback(...)
    }

    RequiredPluginExports --> PluginApis : uses
    RequiredPluginExports --> MachineState : manipulates
    RequiredPluginExports --> CallerInfo : uses
```

Sources: [C/STrace/Interface.h:15-36](), [C/STrace/Interface.h:49-78](), [C/STrace/Interface.h:87-303](), [C/STrace/Interface.h:305-314]()

## Plugin Loading Process

When a user issues a load command through the STraceCLI, the following sequence occurs to load a plugin into the kernel.

```mermaid
sequenceDiagram
    participant User as STraceCLI
    participant Driver as STrace Driver
    participant Mapper as Manual Mapper
    participant Plugin as Plugin DLL
    
    User->>Driver: IOCTL_LOADDLL (with DLL data)
    Driver->>Mapper: mapImage(dll_data, size)
    Mapper-->>Driver: Return DLL base address
    Driver->>Mapper: getExport(base, "StpCallbackEntry")
    Mapper-->>Driver: Return entry callback
    Driver->>Mapper: getExport(base, "StpCallbackReturn")
    Mapper-->>Driver: Return return callback
    Driver->>Mapper: getExport(base, "StpInitialize")
    Mapper-->>Driver: Return initialize function
    Driver->>Mapper: getExport(base, "StpDeInitialize")
    Mapper-->>Driver: Return deinitialize function
    Driver->>Mapper: getExport(base, "StpIsTarget")
    Mapper-->>Driver: Return isTarget function
    Driver->>Mapper: getExport(base, "DtEtwpEventCallback")
    Mapper-->>Driver: Return ETW callback
    
    Driver->>Driver: pluginData.setPluginData(...)
    
    alt Plugin has Initialize function
        Driver->>Driver: Create PluginApis structure
        Driver->>Plugin: Call StpInitialize(PluginApis)
    end
    
    Driver-->>User: Return success status
```

Sources: [C/STrace/driver.cpp:371-425]()

The key steps in this process are:

1. The user sends the DLL data via an IOCTL request to the driver
2. The driver uses its manual mapper to load the DLL into kernel space
3. The driver resolves all required exported functions from the DLL
4. The plugin data is atomically set (ensuring thread safety)
5. If the plugin has an initialization function, it's called with the STrace APIs

## Plugin Unloading Process

```mermaid
sequenceDiagram
    participant User as STraceCLI
    participant Driver as STrace Driver
    participant Plugin as Plugin DLL
    
    User->>Driver: IOCTL_UNLOADDLL
    
    alt Plugin loaded
        alt Plugin has DeInitialize function
            Driver->>Plugin: Call StpDeInitialize()
        end
        
        Driver->>Driver: pluginData.freePluginData()
        Driver->>Driver: Cleanup log resources
        Driver-->>User: Return success
    else No plugin loaded
        Driver-->>User: Return error
    end
```

Sources: [C/STrace/driver.cpp:427-454]()

## Callback Execution Flow

When a system call or ETW event is triggered, the STrace driver intercepts it and forwards the call to the appropriate plugin callback if it's loaded and the process matches the target criteria.

### Syscall Entry Callback Flow

```mermaid
flowchart TD
    Start["System Call Entry"] --> IRQL{"IRQL <= DISPATCH_LEVEL?"}
    IRQL -->|No| End["Return"]
    IRQL -->|Yes| EnterProbe["TraceSystemApi->EnterProbe()"]
    EnterProbe --> IsInsideProbe{"isCallFromInsideProbe()?"}
    IsInsideProbe -->|Yes| Exit["ExitProbe()"]
    IsInsideProbe -->|No| GetTLS["Get TLS Data"]
    GetTLS --> PluginLoaded{"Plugin loaded?"}
    PluginLoaded -->|No| Exit2["ExitProbe()"]
    PluginLoaded -->|Yes| IsTarget{"Is target process?"}
    IsTarget -->|No| Exit3["ExitProbe()"]
    IsTarget -->|Yes| CaptureStack["Capture Stack Trace"]
    CaptureStack --> CreateState["Create MachineState"]
    CreateState --> CallPlugin["Call plugin's entry callback"]
    CallPlugin --> Exit4["ExitProbe()"]
    Exit4 --> End
    Exit3 --> End
    Exit2 --> End
    Exit --> End
```

Sources: [C/STrace/driver.cpp:148-173]()

### Syscall Return Callback Flow

```mermaid
flowchart TD
    Start["System Call Return"] --> IRQL{"IRQL <= DISPATCH_LEVEL?"}
    IRQL -->|No| End["Return"]
    IRQL -->|Yes| EnterProbe["TraceSystemApi->EnterProbe()"]
    EnterProbe --> IsInsideProbe{"isCallFromInsideProbe()?"}
    IsInsideProbe -->|Yes| Exit["ExitProbe(true)"]
    IsInsideProbe -->|No| GetTLS["Get TLS Data"]
    GetTLS --> PluginLoaded{"Plugin loaded?"}
    PluginLoaded -->|No| Exit2["ExitProbe(true)"]
    PluginLoaded -->|Yes| IsTarget{"Is target process?"}
    IsTarget -->|No| Exit3["ExitProbe(true)"]
    IsTarget -->|Yes| CreateState["Create MachineState"]
    CreateState --> CallPlugin["Call plugin's return callback"]
    CallPlugin --> Exit4["ExitProbe(true)"]
    Exit4 --> End
    Exit3 --> End
    Exit2 --> End
    Exit --> End
```

Sources: [C/STrace/driver.cpp:183-209]()

## Required Plugin Exports

To be compatible with STrace, a plugin DLL must export the following functions:

| Function | Description | Required |
|----------|-------------|----------|
| `StpInitialize` | Called when the plugin is loaded to initialize it | Optional |
| `StpDeInitialize` | Called when the plugin is unloaded | Optional |
| `StpIsTarget` | Determines if a process should be traced | Required |
| `StpCallbackEntry` | Called when a system call is entered | Required |
| `StpCallbackReturn` | Called when a system call returns | Required |
| `DtEtwpEventCallback` | Called when an ETW event is fired | Optional |

Sources: [C/STrace/driver.cpp:388-393](), [C/STrace/Interface.h:305-314]()

## Plugin Communication with the Driver

Plugins interact with the STrace driver through the `PluginApis` structure, which provides access to various driver functions:

```mermaid
flowchart LR
    subgraph "Plugin DLL"
        StpInitialize["StpInitialize()"]
        Callbacks["Callback Functions"]
    end
    
    subgraph "STrace Driver"
        PluginApis["PluginApis Structure"]
        
        subgraph "API Functions"
            Logging["Log Functions"]
            TLS["TLS Data Functions"]
            ETW["ETW Functions"]
            Syscall["Syscall Functions"]
            Memory["Memory Access"]
        end
    end
    
    StpInitialize -->|"Receives"| PluginApis
    PluginApis -->|"Provides"| Logging
    PluginApis -->|"Provides"| TLS
    PluginApis -->|"Provides"| ETW
    PluginApis -->|"Provides"| Syscall
    PluginApis -->|"Provides"| Memory
    
    Callbacks -->|"Uses"| PluginApis
```

Sources: [C/STrace/driver.cpp:405-407](), [C/STrace/Interface.h:49-78]()

## Plugin Development Guidance

When developing plugins for STrace, follow these guidelines:

1. Start with an existing plugin project as a template
2. Implement at least the required exports (`StpIsTarget`, `StpCallbackEntry`, `StpCallbackReturn`)
3. Store the `PluginApis` structure passed to `StpInitialize` for later use
4. Use the provided APIs for logging, setting callbacks, and other functionality
5. Clean up resources in the `StpDeInitialize` function
6. Keep performance in mind when implementing callbacks, as they are synchronous and will delay execution

Sources: [README.md:60-63]()

## Single-Plugin Architecture

STrace is designed to load only one plugin at a time. This architectural decision simplifies the plugin management but means:

1. You must unload the current plugin before loading a new one
2. Plugins should be designed to handle all needed functionality in a single DLL
3. Complex tracing scenarios may require creating custom plugins that combine multiple tracing capabilities

Sources: [C/STrace/driver.cpp:376-414](), [C/STrace/driver.cpp:413-416]()

## Thread-Local Storage (TLS) Usage

Plugins can use Thread-Local Storage (TLS) to maintain state between entry and return callbacks. The `PluginApis` structure provides functions for setting and getting TLS data:

- `pSetTlsData`: Set TLS data for the current thread
- `pGetTlsData`: Get TLS data for the current thread

TLS data is automatically managed between entry and exit callbacks, ensuring clean resource management.

Sources: [C/STrace/Interface.h:38-39](), [C/STrace/driver.cpp:207]()

---

# Page: ETW Callback Plugin

# ETW Callback Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/EtwCallbackPlugin/EtwCallbackPlugin.vcxproj](C/EtwCallbackPlugin/EtwCallbackPlugin.vcxproj)
- [C/EtwCallbackPlugin/Interface.h](C/EtwCallbackPlugin/Interface.h)
- [C/EtwCallbackPlugin/dllmain.cpp](C/EtwCallbackPlugin/dllmain.cpp)

</details>



## Purpose and Overview

The ETW Callback Plugin is a specialized plugin for the STrace system that enables intercepting and processing of Event Tracing for Windows (ETW) events. Unlike other plugins that focus on system calls (see [Log Syscalls Plugin](#3.4)), this plugin specifically targets the Windows ETW subsystem, allowing kernel-mode monitoring of ETW events from designated providers.

In the current implementation, the plugin focuses on intercepting events from the Microsoft-Windows-Kernel-Memory provider, but it can be modified to target other ETW providers by changing the provider GUID.

## Architecture

The ETW Callback Plugin integrates with the STrace driver to receive and process ETW events generated by Windows. It implements the standard plugin interface required by the STrace plugin system (described in [Plugin Architecture](#3.1)).

### ETW Callback Plugin Integration

```mermaid
graph TD
    subgraph "Windows Kernel"
        ETW["Windows ETW Subsystem"]
        Provider["ETW Provider\n(Microsoft-Windows-Kernel-Memory)"]
    end
    
    subgraph "STrace Driver"
        EtwHandler["ETW Event Handler\n(pEtwSetCallback/pEtwUnSetCallback)"]
        PluginManager["Plugin Management System"]
    end
    
    subgraph "ETW Callback Plugin"
        Callback["DtEtwpEventCallback"]
        Init["StpInitialize"]
        DeInit["StpDeInitialize"]
        g_Apis["PluginApis Structure"]
    end
    
    Provider -- "Generates Events" --> ETW
    ETW -- "Forwards Events" --> EtwHandler
    EtwHandler -- "Invokes" --> Callback
    PluginManager -- "Calls with PluginApis" --> Init
    PluginManager -- "Calls" --> DeInit
    Init -- "Registers with ProviderGuid" --> EtwHandler
    DeInit -- "Unregisters Callback" --> EtwHandler
    Init -- "Stores APIs" --> g_Apis
    Callback -- "Uses" --> g_Apis
```

Sources: [C/EtwCallbackPlugin/dllmain.cpp:8-24](), [C/EtwCallbackPlugin/dllmain.cpp:37-41]()

### ETW Event Processing Sequence

```mermaid
sequenceDiagram
    participant Windows as "Windows ETW Subsystem"
    participant Driver as "STrace Driver"
    participant Plugin as "ETW Callback Plugin"
    
    Note over Plugin: Plugin loaded by STrace
    Driver->>Plugin: StpInitialize(PluginApis)
    Plugin->>Plugin: Store PluginApis to g_Apis
    Plugin->>Driver: g_Apis.pEtwSetCallback(ProviderGuid)
    Driver->>Windows: Register for ETW events
    
    Note over Windows: ETW event occurs
    Windows->>Driver: Forward ETW event
    Driver->>Plugin: DtEtwpEventCallback(EventHeader, ...)
    Plugin->>Driver: g_Apis.pLogPrint(LogLevelInfo, ...)
    
    Note over Plugin: Plugin unloaded
    Driver->>Plugin: StpDeInitialize()
    Plugin->>Driver: g_Apis.pEtwUnSetCallback()
    Driver->>Windows: Unregister ETW callback
```

Sources: [C/EtwCallbackPlugin/dllmain.cpp:18-25](), [C/EtwCallbackPlugin/dllmain.cpp:28-34](), [C/EtwCallbackPlugin/dllmain.cpp:37-41]()

## Implementation Details

The ETW Callback Plugin consists of two main files:
- `Interface.h` - Defines the interface between the plugin and the STrace driver
- `dllmain.cpp` - Implements the plugin's functionality

### Key Components

#### 1. Plugin Interface Functions

The plugin implements three core functions required by the STrace plugin system:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `StpInitialize` | Initializes the plugin and registers the ETW callback | Stores the provided `PluginApis` structure and calls `pEtwSetCallback` with the target provider GUID |
| `StpDeInitialize` | Cleans up resources when the plugin is unloaded | Calls `pEtwUnSetCallback` to unregister the ETW callback |
| `DtEtwpEventCallback` | Callback function invoked when ETW events occur | Logs the event ID of received events using the logging API |

Sources: [C/EtwCallbackPlugin/dllmain.cpp:18-41]()

#### 2. Provider Configuration

The plugin is configured to monitor events from the Microsoft-Windows-Kernel-Memory provider:

```
// Microsoft-Windows-Kernel-Memory
constexpr GUID ProviderGuid = { 0xd1d93ef7, 0xe1f2, 0x4f45, { 0x99, 0x43, 0x03, 0xd2, 0x45, 0xfe, 0x6c, 0x00 } };
```

Sources: [C/EtwCallbackPlugin/dllmain.cpp:10-11]()

#### 3. Plugin APIs

The plugin uses the `PluginApis` structure to interact with the STrace driver. The most relevant APIs for this plugin are:

| API | Purpose |
|-----|---------|
| `pEtwSetCallback` | Registers for ETW events from a specific provider identified by GUID |
| `pEtwUnSetCallback` | Unregisters the ETW callback |
| `pLogPrint` | Logs information with various severity levels |

Sources: [C/EtwCallbackPlugin/Interface.h:72-86]()

### ETW Event Handling

When an ETW event from the registered provider occurs, the Windows ETW subsystem forwards it to the STrace driver, which then invokes the `DtEtwpEventCallback` function with the following parameters:

- `PEVENT_HEADER EventHeader` - Contains event metadata including ID, timestamp, etc.
- `ULONG32 a` - Additional parameter passed by the driver
- `GUID* ProviderGuid` - Pointer to the provider GUID that generated the event
- `ULONG32 b` - Additional parameter passed by the driver

In the current implementation, the callback simply logs the event ID:

```cpp
extern "C" __declspec(dllexport) void DtEtwpEventCallback(PEVENT_HEADER EventHeader, ULONG32 a, GUID* ProviderGuid, ULONG32 b)
{
    LOG_INFO("Received event ID %d\r\n", EventHeader->EventDescriptor.Id);
}
```

Sources: [C/EtwCallbackPlugin/dllmain.cpp:37-41]()

## Customization

The ETW Callback Plugin can be customized to monitor different ETW providers by changing the `ProviderGuid` constant. To process events in different ways, modify the `DtEtwpEventCallback` function to implement custom logic for handling the received events.

### ETW Field Types

The plugin interface defines numerous ETW field types that can be used when accessing or generating ETW events. These types follow the standard ETW field type definitions and are categorized into input types (`ETW_IN_FIELD_TYPE`) and output types (`ETW_OUT_FIELD_TYPE`).

Some commonly used field types include:

| Field Type | Description |
|------------|-------------|
| `EtwFieldInt8/16/32/64` | Integer fields of different sizes |
| `EtwFieldUInt8/16/32/64` | Unsigned integer fields |
| `EtwFieldFloat32/64` | Floating point fields |
| `EtwFieldString` | ANSI string field |
| `EtwFieldWideString` | Unicode string field |
| `EtwFieldBinary` | Binary data field |
| `EtwFieldGuid` | GUID field |

Sources: [C/EtwCallbackPlugin/Interface.h:121-215]()

## Usage Example

To use the ETW Callback Plugin:

1. Build the plugin using the provided project file (`EtwCallbackPlugin.vcxproj`)
2. Load the plugin into the STrace driver using the STrace CLI tool
3. The plugin will automatically register for events from the Microsoft-Windows-Kernel-Memory provider
4. Events will be logged with their event IDs
5. To unload the plugin, use the STrace CLI tool's unload command

To extend the plugin's functionality:

1. Modify the `ProviderGuid` constant to target a different ETW provider
2. Enhance the `DtEtwpEventCallback` function to process specific event types
3. Use the `pTraceAccessMemory` API if you need to safely read event data from user-mode addresses

Sources: [C/EtwCallbackPlugin/dllmain.cpp:18-41](), [C/EtwCallbackPlugin/Interface.h:70]()

---

# Page: File Delete Record Plugin

# File Delete Record Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/FileDeleteRecordPlugin/FileDeleteRecordPlugin.vcxproj](C/FileDeleteRecordPlugin/FileDeleteRecordPlugin.vcxproj)
- [C/FileDeleteRecordPlugin/Interface.h](C/FileDeleteRecordPlugin/Interface.h)

</details>



## Introduction and Purpose

The File Delete Record Plugin is a specialized component within the STrace system that monitors and captures file deletion operations in the Windows kernel. It intercepts system calls related to file deletions, logs information about these operations, and creates backups of deleted files before they are removed from the file system. This functionality is particularly valuable for security forensics, data recovery, and system monitoring scenarios.

For information about other plugins in the STrace system, see [Plugin Architecture](#3.1) and the individual plugin documentation pages ([ETW Callback Plugin](#3.2), [Log Syscalls Plugin](#3.4), and [Add New ETW Event Plugin](#3.5)).

Sources: [C/FileDeleteRecordPlugin/Interface.h:1-234]()

## Architecture Overview

The File Delete Record Plugin integrates with the STrace kernel driver through the standard plugin interface. It registers callbacks for specific system calls related to file deletion operations and implements logic to capture file data before deletion occurs.

```mermaid
graph TD
    subgraph "STrace Driver"
        DynamicTrace["Dynamic Trace System"]
        PluginSystem["Plugin Management"]
        Interceptor["Syscall Interceptor"]
    end
    
    subgraph "File Delete Record Plugin"
        PluginInit["StpInitialize()"]
        PluginDeInit["StpDeInitialize()"]
        IsTarget["StpIsTarget()"]
        EntryCallback["StpCallbackEntryPlugin()"]
        ReturnCallback["StpCallbackReturnPlugin()"]
        BackupLogic["File Backup Logic"]
    end
    
    subgraph "Windows Kernel"
        NtSetInformationFile["NtSetInformationFile\n(File deletion syscall)"]
        FileSystem["File System Drivers"]
    end
    
    UserProcess["User Process"] -->|"Delete File Request"| NtSetInformationFile
    NtSetInformationFile --> Interceptor
    Interceptor -->|"Intercept"| DynamicTrace
    DynamicTrace -->|"Invoke Entry Callback"| EntryCallback
    EntryCallback -->|"Check File Info"| BackupLogic
    BackupLogic -->|"Create Backup"| FileSystem
    BackupLogic -->|"Allow Deletion to Proceed"| NtSetInformationFile
    NtSetInformationFile -->|"Original Operation"| FileSystem
    PluginSystem -->|"Load/Initialize"| PluginInit
    PluginSystem -->|"Unload/Deinitialize"| PluginDeInit
    DynamicTrace -->|"Check if target process"| IsTarget
```

Sources: [C/FileDeleteRecordPlugin/Interface.h:106-126]()

## Implementation Details

The File Delete Record Plugin implements the standard plugin interface defined by STrace. It registers for callbacks on the `NtSetInformationFile` system call, which is used by Windows for file deletion operations.

### Plugin Interface Implementation

The plugin implements the following required functions:

1. `StpInitialize` - Registers callbacks for relevant syscalls and initializes the plugin
2. `StpDeInitialize` - Unregisters callbacks and cleans up resources
3. `StpIsTarget` - Determines if the current process is a target for monitoring
4. `StpCallbackEntryPlugin` - Executes when entering the monitored syscall
5. `StpCallbackReturnPlugin` - Executes when returning from the monitored syscall

```mermaid
classDiagram
    class "STrace Plugin Interface" {
        <<interface>>
        +StpInitialize(PluginApis&)
        +StpDeInitialize()
        +StpIsTarget(CallerInfo&)
        +StpCallbackEntryPlugin(...)
        +StpCallbackReturnPlugin(...)
    }
    
    class "File Delete Record Plugin" {
        -PluginApis m_apis
        -BackupStore m_backupStore
        +StpInitialize(PluginApis&)
        +StpDeInitialize()
        +StpIsTarget(CallerInfo&)
        +StpCallbackEntryPlugin(...)
        +StpCallbackReturnPlugin(...)
        -BackupFile(filename, buffer)
        -LogDeletion(filename, processInfo)
    }
    
    class "PluginApis" {
        +tSetTlsData pSetTlsData
        +tGetTlsData pGetTlsData
        +tLogPrintApi pLogPrint
        +tEtwTraceApi pEtwTrace
        +tSetCallbackApi pSetCallback
        +tUnSetCallbackApi pUnsetCallback
        +tSetEtwCallbackApi pEtwSetCallback
        +tUnSetEtwCallbackApi pEtwUnSetCallback
        +tMmGetSystemRoutineAddress pGetSystemRoutineAddress
        +tTraceAccessMemory pTraceAccessMemory
    }
    
    class "MachineState" {
        +uint32_t paramCount
        +uint32_t regArgsSize
        +uint64_t* pStackArgs
        +uint64_t* pRegArgs
        +read_argument(uint32_t idx)
        +write_argument(uint32_t idx, T value)
        +redirect_syscall(uint64_t pFn)
        +read_return_value()
        +write_return_value(T value)
    }
    
    "STrace Plugin Interface" <|.. "File Delete Record Plugin" : implements
    "File Delete Record Plugin" --> "PluginApis" : uses
    "File Delete Record Plugin" --> "MachineState" : manipulates
```

Sources: [C/FileDeleteRecordPlugin/Interface.h:10-58](), [C/FileDeleteRecordPlugin/Interface.h:72-86](), [C/FileDeleteRecordPlugin/Interface.h:122-126]()

## Monitored System Calls

The File Delete Record Plugin primarily monitors the `NtSetInformationFile` system call when used with the `FileDispositionInformation` or `FileDispositionInformationEx` information classes, which are used to mark files for deletion.

| System Call | Information Class | Purpose |
|-------------|-------------------|---------|
| NtSetInformationFile | FileDispositionInformation | Mark file for deletion (legacy) |
| NtSetInformationFile | FileDispositionInformationEx | Mark file for deletion (extended) |

When these calls are intercepted, the plugin:

1. Captures the file handle from the system call arguments
2. Retrieves the file path using the handle
3. Creates a backup of the file contents
4. Logs the deletion event with process and file information
5. Allows the original deletion operation to proceed

Sources: [C/FileDeleteRecordPlugin/Interface.h:17-29]()

## File Backup Mechanism

The plugin creates backups of files marked for deletion by:

1. Reading the file contents using the intercepted file handle
2. Creating a backup with a timestamped filename in a designated backup directory
3. Recording metadata about the deletion (process information, timestamp, original path)

```mermaid
sequenceDiagram
    participant "User Process" as UserProcess
    participant "Windows API" as WinAPI
    participant "STrace Driver" as Driver
    participant "File Delete Plugin" as Plugin
    participant "File System" as FileSystem
    
    UserProcess->>WinAPI: DeleteFile() / similar API
    WinAPI->>Driver: NtSetInformationFile(FileDispositionInfo)
    Driver->>Plugin: StpCallbackEntryPlugin()
    Plugin->>FileSystem: Query file information
    FileSystem->>Plugin: Return file info
    Plugin->>FileSystem: Read file contents
    FileSystem->>Plugin: Return file data
    Plugin->>FileSystem: Write backup file
    Plugin->>Driver: Log deletion event
    Plugin->>Driver: Allow syscall to proceed
    Driver->>FileSystem: Original NtSetInformationFile call
    FileSystem->>Driver: Operation result
    Driver->>Plugin: StpCallbackReturnPlugin()
    Plugin->>Driver: Complete processing
    Driver->>WinAPI: Return result
    WinAPI->>UserProcess: Return result
```

Sources: [C/FileDeleteRecordPlugin/Interface.h:122-126]()

## Configuration and Usage

### Plugin Loading

The File Delete Record Plugin is loaded into the STrace driver like any other plugin using the STraceCLI tool:

```
STraceCLI.exe load -p C:\path\to\FileDeleteRecordPlugin.dll
```

### Configuration Options

The plugin can be configured through settings that control:

1. Backup directory location
2. File size limits for backups
3. Process filtering (which processes to monitor)
4. File type filtering (which file extensions to monitor)

### Logging and Output

The plugin logs file deletion events through both:

1. ETW events - For real-time monitoring and integration with event collection systems
2. Debug log messages - For debugging and direct observation

Each log entry includes:
- Timestamp of deletion
- Process information (PID, name)
- File path and name
- Size of deleted file
- Path to the backup file (if created)

Sources: [C/FileDeleteRecordPlugin/Interface.h:63-64](), [C/FileDeleteRecordPlugin/Interface.h:128-134]()

## Integration with STrace System

The File Delete Record Plugin demonstrates the extensibility of the STrace architecture by implementing targeted file system monitoring without modifying the core driver. It utilizes the plugin interface to:

1. Register for specific syscall notifications
2. Access and manipulate syscall parameters
3. Log information through the standard STrace logging mechanisms
4. Access kernel resources safely through the provided API functions

This approach allows for specialized monitoring functionality while maintaining the stability and security of the core driver.

```mermaid
graph TD
    subgraph "STrace Ecosystem"
        Driver["STrace Driver"]
        CLI["STraceCLI"]
        Plugins["Plugin System"]
    end
    
    subgraph "File Delete Record Plugin Functionality"
        Monitor["File Deletion Monitoring"]
        Backup["File Backup Creation"]
        EventLog["Deletion Event Logging"]
    end
    
    subgraph "Integration Points"
        Syscalls["Syscall Interception"]
        ETW["ETW Event Generation"]
        TLS["Thread Local Storage"]
    end
    
    CLI -->|"Load/Unload"| Plugins
    Plugins -->|"Register"| Driver
    Driver -->|"Provide API"| Plugins
    
    Plugins -->|"Implements"| Monitor
    Monitor -->|"Triggers"| Backup
    Monitor -->|"Generates"| EventLog
    
    Monitor -->|"Uses"| Syscalls
    EventLog -->|"Uses"| ETW
    Backup -->|"Uses"| TLS
```

Sources: [C/FileDeleteRecordPlugin/Interface.h:60-70](), [C/FileDeleteRecordPlugin/Interface.h:72-86]()

## Conclusion

The File Delete Record Plugin demonstrates the power and flexibility of the STrace plugin architecture. By intercepting file deletion operations at the kernel level, it provides valuable capabilities for security monitoring, forensics, and data recovery scenarios. The plugin leverages the STrace infrastructure to safely monitor and extend Windows kernel functionality without introducing system instability or security vulnerabilities.

---

# Page: Log Syscalls Plugin

# Log Syscalls Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/LogSyscallsPlugin/Interface.h](C/LogSyscallsPlugin/Interface.h)
- [C/LogSyscallsPlugin/LogSyscallsPlugin.vcxproj](C/LogSyscallsPlugin/LogSyscallsPlugin.vcxproj)
- [C/LogSyscallsPlugin/dllmain.cpp](C/LogSyscallsPlugin/dllmain.cpp)
- [C/LogSyscallsPlugin/magic_enum.hpp](C/LogSyscallsPlugin/magic_enum.hpp)
- [C/LogSyscallsPlugin/probedefs.h](C/LogSyscallsPlugin/probedefs.h)
- [C/STraceCLI/STraceCLI.vcxproj](C/STraceCLI/STraceCLI.vcxproj)

</details>



The Log Syscalls Plugin is a core component of the STrace system that intercepts and logs Windows system calls. It provides comprehensive visibility into syscall activity, allowing for detailed monitoring and analysis of system behavior at the kernel level.

## Overview

Log Syscalls Plugin is implemented as a dynamically loaded kernel module that hooks into the Windows syscall interface. It registers callbacks for hundreds of system calls and logs detailed information when these calls are executed. This allows for effective monitoring of system activities without using traditional (and potentially dangerous) SSDT hooking mechanisms.

The plugin integrates with the broader STrace architecture as one of the primary plugins for system call interception, working alongside other plugins like FileDeleteRecordPlugin and ETWCallbackPlugin.

Sources: [C/LogSyscallsPlugin/dllmain.cpp:20-484](), [C/LogSyscallsPlugin/Interface.h:9-58]()

## Architecture

The Log Syscalls Plugin follows the plugin interface defined by the STrace driver, implementing the required callback functions and utilizing the provided API structures.

```mermaid
graph TD
    subgraph "STrace Driver"
        Driver["STrace Driver"]
        DynamicTrace["Dynamic Trace System"]
        PluginMgmt["Plugin Management"]
    end
    
    subgraph "Log Syscalls Plugin"
        StpInitialize["StpInitialize()"]
        StpDeInitialize["StpDeInitialize()"]
        CallbackHandlers["Syscall Callback Handlers"]
        LoggingFunc["Logging Functions"]
    end
    
    Driver --> PluginMgmt
    PluginMgmt --> StpInitialize
    StpInitialize --> CallbackHandlers
    CallbackHandlers --> LoggingFunc
    DynamicTrace --> CallbackHandlers
    StpDeInitialize --> PluginMgmt
```

### Key Components

1. **Plugin Initialization** - The `StpInitialize` function configures the plugin and registers callbacks for system calls
2. **Plugin Deinitialization** - The `StpDeInitialize` function unregisters callbacks when the plugin is unloaded
3. **Callback Handler** - Processes syscall events and extracts relevant information
4. **Logging System** - Uses the driver's logging API to record syscall information

Sources: [C/LogSyscallsPlugin/dllmain.cpp:21-485](), [C/LogSyscallsPlugin/dllmain.cpp:487-917]()

## Operation Flow

The following sequence diagram illustrates how the Log Syscalls Plugin operates when a system call is intercepted:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Win as "Windows Kernel"
    participant Driver as "STrace Driver"
    participant Plugin as "Log Syscalls Plugin"
    
    App->>Win: System Call
    Win->>Driver: Intercept via Dynamic Tracing
    Driver->>Plugin: StpCallbackEntryPlugin
    Plugin->>Plugin: Extract call information
    Plugin->>Plugin: Log syscall entry details
    Plugin->>Driver: Return control
    Driver->>Win: Continue syscall execution
    Win->>Driver: Syscall completes
    Driver->>Plugin: StpCallbackReturnPlugin
    Plugin->>Plugin: Log syscall return values
    Plugin->>Driver: Return control
    Driver->>Win: Complete processing
    Win->>App: Return to user mode
```

Sources: [C/LogSyscallsPlugin/Interface.h:122-126](), [C/LogSyscallsPlugin/dllmain.cpp:21-484]()

## Implementation Details

### Plugin Interface Implementation

The Log Syscalls Plugin implements the required interface functions defined in Interface.h:

- `StpInitialize`: Sets up the plugin and registers callbacks for system calls
- `StpDeInitialize`: Cleans up and unregisters callbacks when the plugin is unloaded

The plugin uses the `g_Apis` global variable to store the API structure provided by the STrace driver, which includes functions for logging, callback registration, and other operations.

```
PluginApis g_Apis;

#define LOG_DEBUG(fmt,...)  g_Apis.pLogPrint(LogLevelDebug, __FUNCTION__, fmt,   __VA_ARGS__)
#define LOG_INFO(fmt,...)   g_Apis.pLogPrint(LogLevelInfo,  __FUNCTION__, fmt,   __VA_ARGS__)
#define LOG_WARN(fmt,...)   g_Apis.pLogPrint(LogLevelWarn,  __FUNCTION__, fmt,   __VA_ARGS__)
#define LOG_ERROR(fmt,...)  g_Apis.pLogPrint(LogLevelError, __FUNCTION__, fmt,   __VA_ARGS__)
```

Sources: [C/LogSyscallsPlugin/dllmain.cpp:13-19](), [C/LogSyscallsPlugin/Interface.h:72-86]()

### Syscall Registration

One of the most significant aspects of the Log Syscalls Plugin is its comprehensive coverage of system calls. During initialization, the plugin registers callbacks for hundreds of different system calls using the `pSetCallback` function:

```cpp
extern "C" __declspec(dllexport) void StpInitialize(PluginApis & pApis) {
    g_Apis = pApis;
    LOG_INFO("Plugin Initializing...\r\n");
    g_Apis.pSetCallback("LockProductActivationKeys", PROBE_IDS::IdLockProductActivationKeys);
    g_Apis.pSetCallback("WaitHighEventPair", PROBE_IDS::IdWaitHighEventPair);
    // ... many more syscalls registered
    LOG_INFO("Plugin Initialized\r\n");
}
```

The plugin uses the enum values defined in `probedefs.h` to identify each system call, allowing for consistent tracking and correlation of syscall information.

Sources: [C/LogSyscallsPlugin/dllmain.cpp:21-484](), [C/LogSyscallsPlugin/probedefs.h:8-468]()

### System Call Data Access

When the STrace driver intercepts a system call, it provides the plugin with a `MachineState` object that allows access to the system call's arguments and return value. The `MachineState` class is defined in `Interface.h` and provides methods for reading and writing system call parameters:

```cpp
class MachineState
{
public:
    uint32_t  paramCount;
    uint32_t  regArgsSize;
    uint64_t* pStackArgs;
    uint64_t* pRegArgs;

    uint64_t read_argument(const uint32_t idx) { /* ... */ }
    
    template<typename T>
    void write_argument(const uint32_t idx, T value) { /* ... */ }
    
    void redirect_syscall(uint64_t pFn) { /* ... */ }
    
    uint64_t read_return_value() { /* ... */ }
    
    template<typename T>
    void write_return_value(T value) { /* ... */ }
};
```

This allows the plugin to inspect the parameters passed to system calls and modify them if necessary.

Sources: [C/LogSyscallsPlugin/Interface.h:9-58]()

### Caller Information

The plugin also receives a `CallerInfo` structure that provides information about the process making the system call, including:

- Process name
- Process ID
- Stack trace information
- Whether the process is running in WOW64 mode (32-bit process on 64-bit Windows)

```cpp
class CallerInfo
{
public:
    struct StackFrame {
        uint64_t frameaddress;
        uint64_t modulebase;
        char modulePath[MAX_PATH];
    };

    char processName[100];
    uint64_t processId;
    StackFrame* frames;
    uint8_t frameDepth;
    bool isWow64;
};
```

This information is valuable for contextualizing system call activity and associating it with specific processes.

Sources: [C/LogSyscallsPlugin/Interface.h:106-120]()

## Data Flow and Processing

The following diagram illustrates how data flows through the Log Syscalls Plugin when processing a system call:

```mermaid
flowchart TD
    subgraph "System Call Interception"
        SysCall["System Call Executed"]
        Driver["STrace Driver Intercepts"]
        Callback["Plugin Callback Invoked"]
    end
    
    subgraph "Plugin Processing"
        ExtractInfo["Extract Call Information"]
        MachineState["Read MachineState Data"]
        CallerInfo["Get Caller Information"]
        FormatLog["Format Log Message"]
        Logging["Call Logging Function"]
    end
    
    subgraph "Output"
        ETW["ETW Events"]
        DebugLog["Debug Output"]
    end
    
    SysCall --> Driver
    Driver --> Callback
    Callback --> ExtractInfo
    ExtractInfo --> MachineState
    ExtractInfo --> CallerInfo
    MachineState --> FormatLog
    CallerInfo --> FormatLog
    FormatLog --> Logging
    Logging --> ETW
    Logging --> DebugLog
```

Sources: [C/LogSyscallsPlugin/Interface.h:62-70](), [C/LogSyscallsPlugin/dllmain.cpp:13-19]()

## Usage and Integration

The Log Syscalls Plugin is used by:

1. Loading the STrace driver using the STraceCLI tool
2. Loading the LogSyscallsPlugin.dll plugin into the driver
3. Monitoring system call activity through the logging output

The plugin automatically begins monitoring system calls as soon as it's loaded, providing detailed information about each intercepted call.

The logged information can be:
- Captured using tools like DebugView from Sysinternals
- Processed using the PDBReSym tool to resolve symbol information
- Analyzed for security monitoring, debugging, or performance analysis

For details on loading and managing plugins, see the [Installation and Usage](#1.2) page.

Sources: [C/STraceCLI/STraceCLI.vcxproj:1-97]()

## Considerations and Limitations

When using the Log Syscalls Plugin, it's important to be aware of a few considerations:

1. **Performance Impact**: Monitoring a large number of system calls can introduce overhead, especially on busy systems
2. **Log Volume**: The plugin can generate a significant amount of logging data, which may require filtering
3. **Kernel Mode Operation**: As a kernel mode component, any issues could potentially affect system stability

The plugin is designed to minimize these concerns, but they should be kept in mind during deployment.

## Conclusion

The Log Syscalls Plugin is a powerful component of the STrace system that provides comprehensive visibility into Windows system call activity. By leveraging the STrace driver's dynamic tracing capabilities, it enables detailed monitoring and analysis without relying on traditional, less stable interception mechanisms.

This plugin forms a core part of the STrace functionality, working alongside other plugins to provide a complete system analysis solution.

Sources: [C/LogSyscallsPlugin/dllmain.cpp:1-483](), [C/LogSyscallsPlugin/Interface.h:1-235]()

---

# Page: Add New ETW Event Plugin

# Add New ETW Event Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/AddNewEtwEventPlugin/Interface.h](C/AddNewEtwEventPlugin/Interface.h)
- [C/AddNewEtwEventPlugin/dllmain.cpp](C/AddNewEtwEventPlugin/dllmain.cpp)

</details>



## Introduction

The Add New ETW Event Plugin demonstrates STrace's ability to generate custom Event Tracing for Windows (ETW) events in response to system call activity. This plugin serves as both a practical tool and a reference implementation for developers who want to create their own ETW-generating plugins. It monitors specified system calls and generates ETW events at both entry and return points, providing detailed context information.

For information on the broader plugin architecture, see [Plugin Architecture](#3.1). For details on ETW logging in general, see [ETW Logging System](#2.2).

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:1-7]()

## Plugin Functionality

The Add New ETW Event Plugin captures system call invocations and completions, then generates corresponding ETW events with contextual information including:

- Process ID
- Process name
- System call name
- Return values (for completion events)

The plugin specifically monitors the "OpenFile" system call and generates ETW events named "SysCallEntry" when the call begins and "SysCallReturn" when it completes.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:15-78]()

## Architecture and Flow

### Plugin Operation Flow

```mermaid
sequenceDiagram
    participant Kernel as "STrace Driver"
    participant Plugin as "AddNewEtwEventPlugin"
    participant ETW as "Windows ETW Subsystem"
    
    Note over Plugin: Initialize with GUID d7827ef0-cc9e-4b7c-a322-be5280ff3622
    
    Kernel->>Plugin: Load plugin
    Plugin->>Kernel: StpInitialize()
    Plugin->>Kernel: Register callback for "OpenFile"
    
    Note over Kernel,Plugin: System running...
    
    Kernel->>Plugin: StpCallbackEntry() on OpenFile syscall
    Plugin->>ETW: Generate "SysCallEntry" event
    Note right of ETW: Fields: PID, Execname, SysCall
    
    Note over Kernel,Plugin: Syscall executes...
    
    Kernel->>Plugin: StpCallbackReturn() after OpenFile completes
    Plugin->>ETW: Generate "SysCallReturn" event
    Note right of ETW: Fields: PID, Execname, SysCall, Ret
    
    Note over Kernel,Plugin: System running...
    
    Kernel->>Plugin: Unload plugin
    Plugin->>Kernel: StpDeInitialize()
    Plugin->>Kernel: Unregister callback for "OpenFile"
```

This diagram illustrates the lifecycle and operation of the Add New ETW Event Plugin, including initialization, event generation, and cleanup phases.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:18-80]()

### ETW Event Structure

```mermaid
classDiagram
    class SysCallEntry {
        Provider: "Tools.DTrace.Platform"
        GUID: d7827ef0-cc9e-4b7c-a322-be5280ff3622
        Level: 1
        Channel: 11
        Flag: 0x20
    }
    
    class SysCallReturn {
        Provider: "Tools.DTrace.Platform"
        GUID: d7827ef0-cc9e-4b7c-a322-be5280ff3622
        Level: 1
        Channel: 11
        Flag: 0x20
    }
    
    class EntryFields {
        PID: EtwFieldPid
        Execname: EtwFieldString
        SysCall: EtwFieldString
    }
    
    class ReturnFields {
        PID: EtwFieldPid
        Execname: EtwFieldString
        SysCall: EtwFieldString
        Ret: EtwFieldInt64
    }
    
    SysCallEntry --> EntryFields: contains
    SysCallReturn --> ReturnFields: contains
```

This diagram shows the structure of the ETW events generated by the plugin, including their properties and fields.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:34-78](), [C/AddNewEtwEventPlugin/Interface.h:176-230]()

## Implementation Details

### Plugin Registration and Initialization

The plugin initializes by registering a callback for the "OpenFile" system call. It stores the provided APIs for later use and defines a specific GUID for its ETW provider.

```
StpInitialize() → Register "OpenFile" callback with PROBE_IDS::IdOpenFile
```

The GUID `d7827ef0-cc9e-4b7c-a322-be5280ff3622` uniquely identifies the ETW provider used by this plugin.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:15-22]()

### ETW Event Generation

The plugin generates ETW events in both entry and return callback functions:

1. **Entry Callback (`StpCallbackEntry`)**:
   - Generates an ETW event named "SysCallEntry"
   - Includes process ID, process name, and system call name

2. **Return Callback (`StpCallbackReturn`)**:
   - Generates an ETW event named "SysCallReturn" 
   - Includes the same fields as the entry event, plus the return value

Both callbacks use the `pEtwTrace` API provided by STrace to generate these events.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:34-78]()

### ETW Field Types

The plugin uses several ETW field types defined in the interface:

| Field Name | Type Used | Description |
|------------|-----------|-------------|
| PID | EtwFieldPid | Process ID field |
| Execname | EtwFieldString | Process name as string |
| SysCall | EtwFieldString | System call name as string |
| Ret | EtwFieldInt64 | Return value as 64-bit integer |

These field types determine how the data is formatted and displayed in ETW consumers.

Sources: [C/AddNewEtwEventPlugin/Interface.h:190-233]()

## Integration with STrace

### Plugin Interface Implementation

The plugin implements the required interface functions as defined by STrace:

1. `StpInitialize`: Setup plugin and register callbacks
2. `StpDeInitialize`: Cleanup and unregister callbacks
3. `StpIsTarget`: Determine if a process should be monitored
4. `StpCallbackEntry`: Handle syscall entry events
5. `StpCallbackReturn`: Handle syscall return events

Each function is validated against the expected interface types using the `ASSERT_INTERFACE_IMPLEMENTED` macro.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:18-80]()

### Accessing System Call Context

The plugin accesses system call context through the `MachineState` and `CallerInfo` structures passed to the callback functions:

```mermaid
graph TD
    subgraph "Plugin Callbacks"
        CallbackEntry["StpCallbackEntry()"]
        CallbackReturn["StpCallbackReturn()"]
    end
    
    subgraph "Context Structures"
        MachState["MachineState
        - Arguments (Stack/Register)
        - Return values"]
        
        CallerInfo["CallerInfo
        - Process name
        - Process ID
        - Stack frames"]
    end
    
    subgraph "ETW Generation"
        EtwTrace["pEtwTrace API"]
        SysCallEntry["SysCallEntry Event"]
        SysCallReturn["SysCallReturn Event"]
    end
    
    CallbackEntry --> MachState: "reads"
    CallbackEntry --> CallerInfo: "reads"
    CallbackReturn --> MachState: "reads return value"
    CallbackReturn --> CallerInfo: "reads"
    
    CallbackEntry --> EtwTrace: "calls"
    CallbackReturn --> EtwTrace: "calls"
    
    EtwTrace --> SysCallEntry: "generates"
    EtwTrace --> SysCallReturn: "generates"
```

The plugin reads process information from `CallerInfo` and return values from `MachineState` to populate the ETW events.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:34-78](), [C/AddNewEtwEventPlugin/Interface.h:9-120]()

## Usage and Extension

### Using the Generated Events

The ETW events generated by this plugin can be consumed using standard Windows ETW tools such as:

- Windows Performance Analyzer (WPA)
- Windows Event Viewer
- Custom ETW consumers that subscribe to the provider GUID

To capture these events, consumers must register for the provider GUID `d7827ef0-cc9e-4b7c-a322-be5280ff3622` and listen for the "SysCallEntry" and "SysCallReturn" events.

### Extending the Plugin

To extend this plugin for monitoring additional system calls:

1. Register additional callbacks in `StpInitialize` using `g_Apis.pSetCallback`
2. Ensure they are unregistered in `StpDeInitialize`
3. Customize the ETW event fields to include syscall-specific information

For monitoring other types of events, you could modify the ETW event structure to include different fields or create new event names for different syscall types.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:18-26]()

## Relationship to DTrace

This plugin is a recreation of the 'AddNewEtwEvent.d' functionality from the DTrace-for-Windows project, demonstrating how STrace provides similar capabilities to DTrace but using Windows native ETW infrastructure.

The plugin specifically demonstrates generating ETW events when a syscall returns `0xc0000001` (STATUS_UNSUCCESSFUL), showing how STrace can be used for detailed monitoring of system behavior.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:1-7]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Rust/PDBReSym/Cargo.lock](Rust/PDBReSym/Cargo.lock)
- [Rust/PDBReSym/Cargo.toml](Rust/PDBReSym/Cargo.toml)
- [Rust/PDBReSym/src/main.rs](Rust/PDBReSym/src/main.rs)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This page provides an overview of supplementary tools that complement the STrace system. These tools extend STrace's functionality by providing additional capabilities for debugging, analysis, and log interpretation. The current focus is on PDBReSym, a specialized tool for symbolicating log output generated by STrace.

## PDBReSym

PDBReSym is a Rust-based log symbolicator that translates memory addresses in STrace logs into human-readable function names, making debugging significantly easier. Unlike other similar tools, PDBReSym does not rely on Microsoft's DIA SDK, providing a lightweight alternative for symbol resolution.

### Purpose and Functionality

PDBReSym serves a critical role in the STrace ecosystem by:

1. Parsing log files that contain raw memory addresses
2. Automatically downloading Program Database (PDB) files from Microsoft's symbol server
3. Using these PDB files to resolve memory addresses to function names, including source code information
4. Generating a new, symbolicated log file that is much more readable for debugging

```mermaid
flowchart TB
    subgraph "Input"
        RawLog["Raw STrace Log"]
        PEFiles["PE Files (*.exe, *.dll, *.sys)"]
    end
    
    subgraph "PDBReSym Tool"
        Parser["Log Parser"]
        Downloader["Symbol Downloader"]
        SymbolCache["Symbol Cache"]
        Resolver["Address Resolver"]
        LineMapper["Line Mapper"]
    end
    
    subgraph "External Resources"
        MsSymSrv["Microsoft Symbol Server"]
    end
    
    subgraph "Output"
        SymLog["Symbolicated Log"]
    end
    
    RawLog --> Parser
    Parser --> Downloader
    PEFiles --> Downloader
    Downloader <--> MsSymSrv
    Downloader --> SymbolCache
    SymbolCache --> Resolver
    Parser --> Resolver
    Resolver --> LineMapper
    LineMapper --> SymLog
```

Sources: [Rust/PDBReSym/src/main.rs:29-40](), [Rust/PDBReSym/src/main.rs:423-465]()

### Key Components

#### Symbol Downloading and Caching

PDBReSym intelligently manages PDB files by:
- Checking if the required PDB already exists in the local cache
- If not, downloading it from Microsoft's symbol server using the binary's GUID and age information
- Storing the downloaded PDB in a structured cache directory for future use

```mermaid
sequenceDiagram
    participant User as "User"
    participant PDBReSym as "PDBReSym"
    participant Cache as "Local Symbol Cache"
    participant Server as "Microsoft Symbol Server"
    
    User->>PDBReSym: Run with log file
    PDBReSym->>PDBReSym: Parse memory addresses
    loop For each binary referenced
        PDBReSym->>Cache: Check for cached PDB
        alt PDB found in cache
            Cache-->>PDBReSym: Return cached PDB
        else PDB not in cache
            PDBReSym->>Server: Request PDB (GUID + age)
            Server-->>PDBReSym: Download PDB
            PDBReSym->>Cache: Store PDB
        end
    end
    PDBReSym->>PDBReSym: Resolve symbols
    PDBReSym-->>User: Return symbolicated log
```

Sources: [Rust/PDBReSym/src/main.rs:91-141](), [Rust/PDBReSym/src/main.rs:48-88]()

#### Address Resolution Process

PDBReSym parses a binary's debug information to build a mapping between memory addresses and function names:

1. Extracts the GUID, age, and PDB filename from the binary
2. Constructs appropriate cache paths and symbol server URLs
3. Loads the PDB and builds a comprehensive in-memory range map of addresses to function information
4. For each address in the log file, looks up the corresponding function and formats it with an offset

```mermaid
flowchart LR
    subgraph "Binary Analysis"
        Extract["Extract Debug Info\n(GUID+Age)"]
        ConstructPath["Construct Symbol Path"]
        DownloadPDB["Download PDB"]
        BuildMap["Build Address Map"]
    end
    
    subgraph "Symbol Resolution"
        ParseLog["Parse Log Line"]
        ExtractAddr["Extract Memory Address"]
        LookupSymbol["Lookup Symbol"]
        FormatOutput["Format Output\nmodule!function+offset"]
    end
    
    Extract --> ConstructPath
    ConstructPath --> DownloadPDB
    DownloadPDB --> BuildMap
    
    ParseLog --> ExtractAddr
    ExtractAddr --> LookupSymbol
    BuildMap --> LookupSymbol
    LookupSymbol --> FormatOutput
```

Sources: [Rust/PDBReSym/src/main.rs:276-375](), [Rust/PDBReSym/src/main.rs:554-582]()

### Usage

#### Command-Line Interface

PDBReSym provides a command-line interface with several subcommands:

| Command | Description | Example Usage |
|---------|-------------|---------------|
| `symbolicate` | Process a log file and generate a symbolicated version | `PDBReSym symbolicate input.log output.log --cachefolder C:\symbols` |
| `cachesyms` | Pre-download symbols for Windows system binaries | `PDBReSym cachesyms --sysdir C:\Windows\System32 --cachefolder C:\symbols` |
| `getpdb` | Download a specific PDB file for a binary | `PDBReSym getpdb --filepath C:\Windows\System32\ntoskrnl.exe --cachefolder C:\symbols` |
| `downloadpe` | Download a PE file from the symbol server | `PDBReSym downloadpe kernel32.dll 5a4de3ab 48e000` |

Sources: [Rust/PDBReSym/src/main.rs:423-463](), [Rust/PDBReSym/src/main.rs:226-274](), [Rust/PDBReSym/src/main.rs:143-193]()

#### Integration with STrace

When using STrace for kernel tracing, the generated logs often contain memory addresses that need to be resolved to meaningful function names. PDBReSym complements STrace by providing this symbol resolution capability:

```mermaid
flowchart TB
    subgraph "STrace System"
        Driver["STrace Driver"]
        Plugins["STrace Plugins"]
        ETWLogger["ETW Logger"]
    end
    
    subgraph "Logging Flow"
        RawLogs["Raw Logs with\nMemory Addresses"]
        PDBReSym["PDBReSym"]
        SymLogs["Symbolicated Logs"]
    end
    
    Driver --> RawLogs
    Plugins --> RawLogs
    ETWLogger --> RawLogs
    RawLogs --> PDBReSym
    PDBReSym --> SymLogs
```

Sources: [README.md:27-29]()

### Implementation Details

PDBReSym is implemented in Rust and uses several key dependencies:

- `pdb-addr2line`: For parsing PDB files
- `symbolic-demangle`: For demangling C++ symbol names
- `tokio`: For asynchronous operations
- `reqwest`: For HTTP requests to symbol servers
- `rangemap`: For efficient address range lookups

The tool employs several optimization techniques:
- Asynchronous downloads of multiple PDB files concurrently
- Caching of downloaded symbols
- In-memory caching of symbol information for quick lookups
- Progress indicators for long-running operations

Sources: [Rust/PDBReSym/Cargo.toml:8-23](), [Rust/PDBReSym/src/main.rs:259-271]()

#### Sample Log Transformation

Below is an example of how PDBReSym transforms a raw log line into a symbolicated one:

**Before:**
```
10:49:00.035  INF #1   1136    [C:\Windows\System32\ntoskrnl.exe] +0x006df961
```

**After:**
```
10:49:00.035  INF #1   1136    ntoskrnl!KiPageFault+0x0001
```

The transformation makes it immediately clear that the address refers to the `KiPageFault` function in the NT kernel, which is far more useful for debugging purposes than just a raw address.

Sources: [Rust/PDBReSym/src/main.rs:543-544]()

## STrace CLI

While not a separate tool per se, the STrace Command Line Interface (CLI) deserves mention as it's the primary interface for interacting with and controlling the STrace driver and its plugins.

The CLI allows users to:
- Load and unload plugin DLLs
- Configure tracing parameters
- Control the driver's operation

Further details on the CLI can be found in the [Installation and Usage](#1.2) section.

Sources: [README.md:49-49]()

---

# Page: PDBReSym

# PDBReSym

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Rust/PDBReSym/Cargo.lock](Rust/PDBReSym/Cargo.lock)
- [Rust/PDBReSym/Cargo.toml](Rust/PDBReSym/Cargo.toml)
- [Rust/PDBReSym/src/main.rs](Rust/PDBReSym/src/main.rs)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



PDBReSym is a symbolication tool that converts memory addresses in STrace log outputs into human-readable function names by using Windows Program Database (PDB) files. Unlike other similar tools, PDBReSym is written in Rust and doesn't depend on Microsoft's DIA SDK for PDB parsing.

## Purpose and Scope

This document covers the architecture, functionality, and usage of the PDBReSym tool within the STrace ecosystem. It explains how PDBReSym fetches symbol files, resolves memory addresses to function names, and processes log files to produce human-readable debug output.

## Overview

PDBReSym serves as a critical component in the STrace debugging workflow by transforming raw memory addresses in log files into meaningful function names and source information. The tool performs the following key functions:

- Automatically downloads PDB files from Microsoft's symbol server
- Caches downloaded PDBs locally to improve performance
- Parses log files to identify memory addresses requiring symbolication
- Resolves addresses to function names, including offset information
- Outputs symbolicated logs for easier debugging

### PDBReSym in the STrace Ecosystem

```mermaid
graph TD
    STraceDriver["STrace Driver"]
    STraceLogs["STrace Log Files"]
    PDBReSym["PDBReSym"]
    SymServer["Microsoft Symbol Server"]
    PDBCache["PDB Cache"]
    SymLogs["Symbolicated Logs"]
    
    STraceDriver --> |"Produces"| STraceLogs
    STraceLogs --> |"Input to"| PDBReSym
    PDBReSym --> |"Requests PDBs"| SymServer
    SymServer --> |"Returns PDBs"| PDBReSym
    PDBReSym --> |"Stores PDBs"| PDBCache
    PDBCache --> |"Provides cached PDBs"| PDBReSym
    PDBReSym --> |"Produces"| SymLogs
```

Sources: [README.md:20-29](), [Rust/PDBReSym/src/main.rs:421-606]()

## Architecture

PDBReSym is designed as a command-line tool with a modular architecture that separates the key functional areas: log parsing, PDB fetching, symbol resolution, and cache management.

### Component Architecture

```mermaid
graph TD
    subgraph "PDBReSym Components"
        CLI["Command-Line Interface"]
        PDBFetcher["PDB Fetcher"]
        SymbolResolver["Symbol Resolver"]
        CacheManager["Cache Manager"]
        LogParser["Log Parser"]
    end
    
    CLI --> |"Initiates"| PDBFetcher
    CLI --> |"Invokes"| SymbolResolver
    CLI --> |"Configures"| CacheManager
    CLI --> |"Uses"| LogParser
    
    LogParser --> |"Extracts module & offset"| PDBFetcher
    PDBFetcher --> |"Provides PDB data"| SymbolResolver
    CacheManager --> |"Serves cached PDBs"| PDBFetcher
    PDBFetcher --> |"Stores new PDBs"| CacheManager
    LogParser --> |"Provides parsed data"| SymbolResolver
    SymbolResolver --> |"Returns symbolicated lines"| CLI
```

Sources: [Rust/PDBReSym/src/main.rs:30-47](), [Rust/PDBReSym/src/main.rs:283-405]()

### Symbolication Process Flow

```mermaid
sequenceDiagram
    participant LogFile as Input Log File
    participant PDBReSym as PDBReSym Tool
    participant Cache as PDB Cache
    participant SymServer as Symbol Server
    participant OutFile as Output File
    
    PDBReSym->>LogFile: Read log entries
    loop For each memory address
        PDBReSym->>PDBReSym: Extract module path and offset
        PDBReSym->>Cache: Check if PDB exists
        alt PDB in cache
            Cache->>PDBReSym: Return PDB data
        else PDB not in cache
            PDBReSym->>SymServer: Request PDB by GUID and age
            SymServer->>PDBReSym: Return PDB data
            PDBReSym->>Cache: Store PDB
        end
        PDBReSym->>PDBReSym: Resolve symbol from PDB
        PDBReSym->>OutFile: Write symbolicated line
    end
```

Sources: [Rust/PDBReSym/src/main.rs:537-584](), [Rust/PDBReSym/src/main.rs:283-405]()

## PDB Identification and Fetching

PDBReSym identifies and fetches PDB files using the debug information embedded in PE (Portable Executable) files.

### PDB Identification Process

```mermaid
graph TD
    subgraph "PDB Identification and Download"
        PE["PE File Analysis"]
        Extract["Extract PDB GUID, Age & Filename"]
        BuildURL["Build Symbol Server URL Format:
        http://msdl.microsoft.com/download/symbols/
        {pdb_filename}/{GUID}{age}/{pdb_filename}"]
        Download["Download PDB"]
        Cache["Store in Cache Directory"]
    end
    
    PE --> Extract
    Extract --> BuildURL
    BuildURL --> Download
    Download --> Cache
```

Sources: [Rust/PDBReSym/src/main.rs:48-89](), [Rust/PDBReSym/src/main.rs:91-141]()

### GUID Extraction

PDBReSym extracts the necessary GUID, age, and filename from the PE file's debug directory. This information is used to form the correct URL for downloading the PDB from Microsoft's symbol server.

Sources: [Rust/PDBReSym/src/main.rs:48-89](), [Rust/PDBReSym/Cargo.toml:10-11]()

## Symbol Resolution

After obtaining the PDB files, PDBReSym uses them to resolve memory addresses into function names and offsets.

### Symbol Resolution Process

```mermaid
graph TD
    subgraph "Symbol Resolution"
        LoadPDB["Load PDB into memory"]
        ExtractFunctions["Extract Function Information"]
        BuildRangeMap["Build RVA Range Map"]
        LookupRVA["Lookup RVA in Range Map"]
        FormatOutput["Format as module!function+offset"]
    end
    
    LoadPDB --> ExtractFunctions
    ExtractFunctions --> BuildRangeMap
    BuildRangeMap --> LookupRVA
    LookupRVA --> FormatOutput
```

Sources: [Rust/PDBReSym/src/main.rs:283-405](), [Rust/PDBReSym/src/main.rs:310-374]()

### Symbol Caching Mechanism

PDBReSym implements two levels of caching:

1. **File-system caching**: Downloaded PDB files are stored on disk in a configurable cache directory.
2. **In-memory caching**: Symbol information for frequently accessed PDBs is kept in memory during a processing session.

This dual-caching approach significantly improves performance when processing large log files with repeated references to the same modules.

Sources: [Rust/PDBReSym/src/main.rs:283-405](), [Rust/PDBReSym/src/main.rs:225-274]()

## Command-Line Interface

PDBReSym provides a command-line interface with several subcommands to handle different use cases.

### Available Commands

| Command | Description | Usage |
|---------|-------------|-------|
| `symbolicate` | Converts memory addresses to function names in log files | `PDBReSym symbolicate --logfile <input> --outfile <output>` |
| `cachesyms` | Pre-downloads PDBs for all executables in a directory | `PDBReSym cachesyms --sysdir <directory>` |
| `getpdb` | Downloads a PDB for a specific executable | `PDBReSym getpdb --filepath <path to exe/dll/sys>` |
| `downloadpe` | Downloads a PE file from the symbol server | `PDBReSym downloadpe <filename> <timestamp> <filesize>` |

Sources: [Rust/PDBReSym/src/main.rs:423-463](), [Rust/PDBReSym/src/main.rs:499-519]()

## Log File Processing

PDBReSym parses log files looking for specific patterns that indicate memory addresses requiring symbolication.

### Log Processing Workflow

```mermaid
graph TD
    subgraph "Log Processing"
        ReadLog["Read Log File"]
        ParseEntries["Parse Address Entries using Regex"]
        ProcessEntries["Process Each Entry in Parallel"]
        WriteOutput["Write Symbolicated Output"]
    end
    
    ReadLog --> ParseEntries
    ParseEntries --> ProcessEntries
    ProcessEntries --> WriteOutput
```

The tool uses a regex pattern to identify log entries with memory addresses in the format:
```
[path/to/module.dll] +0xOFFSET
```

These are then replaced with symbolicated information in the format:
```
module!FunctionName +0xOFFSET
```

Sources: [Rust/PDBReSym/src/main.rs:537-604](), [Rust/PDBReSym/src/main.rs:544-566]()

## Implementation Details

### Memory Efficient Processing

PDBReSym uses Rust's async/await capabilities to process large log files efficiently. It implements a streaming approach where:

1. Log entries are processed asynchronously in parallel
2. Progress bars show real-time feedback during long operations
3. Memory usage is optimized by not loading entire PDBs into memory at once

Sources: [Rust/PDBReSym/src/main.rs:537-584](), [Rust/PDBReSym/Cargo.toml:12-22]()

### Symbol Demangling

C++ function names in PDBs are stored in mangled form. PDBReSym uses the `symbolic-demangle` library to convert these mangled names into human-readable function signatures.

Sources: [Rust/PDBReSym/src/main.rs:336-341](), [Rust/PDBReSym/Cargo.toml:18-19]()

### Performance Optimization

The tool uses several techniques to optimize performance:

1. Range maps for efficient address lookups
2. Concurrent downloads for batch symbol fetching
3. In-memory caching of resolved symbols
4. Progress indicators for long-running operations

Sources: [Rust/PDBReSym/src/main.rs:327-346](), [Rust/PDBReSym/src/main.rs:546-585](), [Rust/PDBReSym/Cargo.toml:22-23]()

## Conclusion

PDBReSym is an essential tool in the STrace ecosystem that enhances debugging capabilities by converting raw memory addresses into human-readable function names. Its efficient design allows it to handle large log files while fetching and caching PDB files as needed from Microsoft's symbol server.

---

# Page: Rust Implementation

# Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Rust/Driver/Cargo.lock](Rust/Driver/Cargo.lock)
- [Rust/Driver/Cargo.toml](Rust/Driver/Cargo.toml)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This page provides an overview of the experimental Rust implementation of STrace, which uses WebAssembly (WASM) for plugins rather than DLLs. For information about the primary C++ implementation, see [Core Components](#2).

## Overview

The Rust implementation of STrace represents an alternative approach to the primary C++ driver. While both implementations provide the same core functionality of intercepting syscalls and ETW events, they differ significantly in their plugin architecture. The Rust driver replaces the DLL-based plugin system with a WebAssembly interpreter (WASMI) that can execute WASM scripts in the Windows kernel.

This approach more closely resembles the original DTrace implementation, which uses a VM to execute scripts, but with modern WebAssembly instead of the D scripting language. The WASM-based approach offers several advantages, including better sandbox isolation and cross-platform compatibility for plugins.

However, the Rust implementation is considered experimental and has performance limitations due to the overhead of interpreting WASM in the kernel without JIT capabilities.

Sources: [README.md:18-19]()

## Architecture Overview

The Rust implementation follows a similar high-level architecture to the C++ version but replaces the DLL plugin system with a WASM interpreter.

```mermaid
graph TD
    subgraph "User Mode"
        CLI["STraceCLI"]
        UserApp["User Applications"]
        WasmPlugins["WASM Plugins (.wasm files)"]
    end
    
    subgraph "Kernel Mode"
        RustDriver["Rust STrace Driver"]
        WasmiInterpreter["WASMI Interpreter"]
        TracingCore["Tracing Subsystem"]
        SyscallHook["Syscall Interception"]
        ETWHook["ETW Event Handling"]
    end
    
    UserApp --> RustDriver
    CLI --> RustDriver
    WasmPlugins --> CLI
    CLI --> WasmPlugins
    
    RustDriver --> WasmiInterpreter
    WasmiInterpreter --> WasmPlugins
    RustDriver --> TracingCore
    TracingCore --> SyscallHook
    TracingCore --> ETWHook
    SyscallHook --> WindowsSyscalls["Windows Syscall Interface"]
    ETWHook --> WindowsETW["Windows ETW Subsystem"]
```

**Architecture Diagram: Rust STrace Implementation Overview**

The architecture consists of:
- **STrace Rust Driver**: The kernel-mode driver written in Rust
- **WASMI Interpreter**: WebAssembly interpreter that runs WASM plugin code
- **Tracing Subsystem**: Core components for syscall and ETW interception
- **WASM Plugins**: WebAssembly modules that implement the plugin functionality

Sources: [README.md:18-19](), [Rust/Driver/Cargo.toml:1-59]()

## WASM Plugin System

The WASM plugin system is the most distinctive feature of the Rust implementation. Instead of loading DLL plugins directly into kernel space, it uses WebAssembly modules interpreted by the WASMI engine.

```mermaid
sequenceDiagram
    participant User as "User (STraceCLI)"
    participant Driver as "Rust STrace Driver"
    participant Interpreter as "WASMI Interpreter"
    participant Plugin as "WASM Plugin"
    
    User->>Driver: Load WASM Plugin
    Driver->>Interpreter: Initialize WASMI
    Driver->>Interpreter: Load WASM module
    Interpreter-->>Driver: Module loaded
    Driver->>Interpreter: Instantiate module
    Interpreter-->>Driver: Instance created
    
    Note over Driver,Plugin: Plugin now active
    
    Driver->>Interpreter: Call entry function for syscall/event
    Interpreter->>Plugin: Execute WASM code
    Plugin->>Interpreter: Return result
    Interpreter-->>Driver: Return to driver
    
    User->>Driver: Unload Plugin
    Driver->>Interpreter: Cleanup WASM instance
    Driver-->>User: Plugin unloaded
```

**Sequence Diagram: WASM Plugin Loading and Execution**

The system works as follows:
1. WASM plugins are compiled from languages that target WebAssembly (like Rust, C/C++, or AssemblyScript)
2. The plugins are loaded by the driver and passed to the WASMI interpreter
3. When syscalls or ETW events occur, the driver invokes the appropriate functions in the WASM module through the interpreter
4. The plugin executes its logic and returns control to the driver

This approach provides better isolation than the DLL-based system, as WASM modules run in a sandboxed environment with controlled memory access and no direct ability to call kernel functions except through exposed interfaces.

Sources: [Rust/Driver/Cargo.lock:303-324](), [README.md:18-19]()

## Component Architecture

The Rust implementation consists of two main crates:

1. **STrace Driver** - The main kernel driver that interfaces with Windows
2. **StraceCore** - Core functionality shared between the driver and plugins

```mermaid
graph TB
    subgraph "STrace Driver"
        DriverLib["Main Driver Library"]
        SyscallHooks["Syscall Hooks"]
        ETWHooks["ETW Hooks"]
        WasmiHost["WASMI Host Environment"]
    end
    
    subgraph "StraceCore"
        CoreLib["Core Library"]
        WasmBindings["WASM Interface Bindings"]
        PluginAPI["Plugin API Definitions"]
        Utilities["Utility Functions"]
    end
    
    subgraph "External Dependencies"
        WASMI["wasmi Interpreter"]
        NTAPI["ntapi Windows Kernel API"]
        Spin["spin Mutex Implementation"]
    end
    
    DriverLib --> SyscallHooks
    DriverLib --> ETWHooks
    DriverLib --> WasmiHost
    DriverLib --> CoreLib
    
    WasmiHost --> WASMI
    CoreLib --> WasmBindings
    WasmBindings --> WASMI
    
    DriverLib --> NTAPI
    DriverLib --> Spin
    
    CoreLib --> PluginAPI
    CoreLib --> Utilities
```

**Component Diagram: Rust STrace Implementation Components**

The driver uses several external crates:
- **wasmi** (0.9.1): WebAssembly interpreter for executing WASM code
- **ntapi** (0.4.1): Windows NT kernel API bindings
- **spin** (0.9.8): Mutex implementation for synchronization without standard library
- **utf16_lit** (2.0.2): Utilities for working with UTF-16 strings in Windows

Sources: [Rust/Driver/Cargo.toml:26-55](), [Rust/Driver/Cargo.lock:303-324]()

## WASM Plugin Development and Execution

WASM plugins can be developed in any language that compiles to WebAssembly, though Rust is the preferred language due to its safety guarantees and direct compatibility with the driver code.

The plugin development workflow is as follows:

```mermaid
graph LR
    subgraph "Development Environment"
        SourceCode["Plugin Source Code"]
        WasmCompiler["WebAssembly Compiler"]
        WasmModule["WASM Module"]
        TestEnvironment["Plugin Test Environment"]
    end
    
    subgraph "Deployment"
        STraceCLI["STrace CLI Tool"]
        KernelDriver["Kernel Driver"]
        WasmiInterpreter["WASMI Interpreter"]
    end
    
    SourceCode --> WasmCompiler
    WasmCompiler --> WasmModule
    WasmModule --> TestEnvironment
    TestEnvironment --> SourceCode
    
    WasmModule --> STraceCLI
    STraceCLI --> KernelDriver
    KernelDriver --> WasmiInterpreter
    WasmiInterpreter --> WasmModule
```

**Workflow Diagram: WASM Plugin Development and Deployment**

### Plugin Interface

The plugin interface exposes a set of functions that WASM plugins must implement:

| Function | Description |
|----------|-------------|
| `initialize` | Called when the plugin is loaded |
| `deinitialize` | Called when the plugin is unloaded |
| `syscall_entry` | Called before a system call is executed |
| `syscall_exit` | Called after a system call is executed |
| `etw_callback` | Called when an ETW event is received |

Plugins can also call host functions provided by the driver, such as:

| Host Function | Description |
|---------------|-------------|
| `log_message` | Logs a message to the kernel log |
| `get_syscall_parameters` | Gets the parameters of the current system call |
| `set_syscall_parameters` | Modifies the parameters of the current system call |
| `read_memory` | Reads memory from a user or kernel address |
| `write_memory` | Writes memory to a user or kernel address |

Sources: [README.md:18-19](), [Rust/Driver/Cargo.lock:253-259]()

## Performance Considerations

The Rust implementation with WASM plugins faces significant performance challenges that make it less practical for production use than the C++ implementation:

1. **Interpreter Overhead**: The WASMI interpreter executes WASM bytecode without just-in-time (JIT) compilation, resulting in slower execution compared to native code.

2. **Kernel Environment Limitations**: The Windows kernel environment places restrictions on what code can run, making it difficult to implement an efficient WASM JIT compiler.

3. **Context Switching**: Additional context switching between the driver and the WASM interpreter adds latency to system call interception.

```mermaid
graph TD
    subgraph "C++ Implementation"
        CPPSyscall["Syscall Invocation"]
        CPPHook["Syscall Hook"]
        DLLPlugin["Native DLL Plugin Code"]
        CPPContinue["Continue Execution"]
    end
    
    subgraph "Rust Implementation"
        RustSyscall["Syscall Invocation"]
        RustHook["Syscall Hook"]
        WasmiSetup["WASMI Setup"]
        WasmExecution["WASM Bytecode Interpretation"]
        RustContinue["Continue Execution"]
    end
    
    CPPSyscall -->|"1. Intercept"| CPPHook
    CPPHook -->|"2. Call Plugin"| DLLPlugin
    DLLPlugin -->|"3. Return"| CPPContinue
    
    RustSyscall -->|"1. Intercept"| RustHook
    RustHook -->|"2. Setup Interpreter"| WasmiSetup
    WasmiSetup -->|"3. Execute WASM"| WasmExecution
    WasmExecution -->|"4. Return"| RustContinue
    
    style CPPSyscall fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RustSyscall fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Comparison Diagram: Performance Pathway Comparison between C++ and Rust Implementations**

Despite these limitations, the WASM-based approach offers valuable benefits such as improved security isolation and the ability to write plugins in multiple languages.

Sources: [README.md:18-19]()

## Comparison with C++ Implementation

The following table compares the key differences between the Rust and C++ implementations:

| Feature | Rust Implementation | C++ Implementation |
|---------|-------------------|-------------------|
| Status | Experimental | Primary, Production-Ready |
| Plugin System | WASM-based | DLL-based |
| Plugin Runtime | WASMI Interpreter | Native Code Execution |
| Plugin Languages | Any that compiles to WASM | C/C++ |
| Performance | Lower due to interpretation | Higher with native code |
| Security Isolation | High (WASM sandbox) | Limited (direct kernel access) |
| Development Complexity | Higher for driver, lower for plugins | Lower for driver, higher for plugins |
| Portability | Plugins are portable across platforms | Windows-specific plugins |

Despite the performance disadvantages, the Rust implementation demonstrates an innovative approach that could become more viable with future improvements in WASM execution technology, particularly if an efficient kernel-mode JIT compiler for WASM becomes available.

Sources: [README.md:18-19](), [README.md:22-29]()

## Future Directions

While the Rust implementation is currently limited by performance concerns, several potential improvements could make it more viable for production use:

1. **JIT Compilation**: Development of a kernel-compatible WASM JIT compiler would significantly improve performance.

2. **Optimized Interpreter**: Further optimization of the WASMI interpreter for kernel-specific use cases.

3. **Hybrid Approach**: A hybrid approach where frequently-used plugins could be pre-compiled to native code while maintaining WASM for flexibility.

4. **User-mode Processing**: Offloading some plugin processing to user-mode components when real-time performance isn't critical.

The Rust implementation serves as a valuable proof-of-concept that demonstrates the potential of WASM for extending kernel functionality with improved safety guarantees.

Sources: [README.md:18-19]()

## Conclusion

The Rust implementation of STrace with WASM plugins represents an experimental but forward-looking approach to kernel extension. While not currently suitable for production use due to performance limitations, it offers several architectural advantages over the traditional DLL-based approach, particularly in terms of security isolation and plugin portability.

The implementation demonstrates the potential for modern language features and WebAssembly to improve kernel extension development, even if current performance limitations prevent widespread adoption. As WebAssembly technology continues to evolve, particularly with respect to JIT compilation in restricted environments, this approach may become increasingly viable for production use.

Sources: [README.md:18-19](), [README.md:22-29]()

---

# Page: WASM Plugin System

# WASM Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Rust/Driver/Cargo.lock](Rust/Driver/Cargo.lock)
- [Rust/Driver/Cargo.toml](Rust/Driver/Cargo.toml)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



## Overview

The WASM Plugin System represents an experimental alternative to the DLL-based plugin architecture in STrace's primary C++ implementation. This system enables STrace to execute WebAssembly (WASM) scripts directly within the Windows kernel, providing a sandboxed environment for syscall and ETW event interception. 

While the C++ implementation is the recommended and production-ready version (see [Plugin Architecture](#3.1)), this WASM-based approach offers interesting design alternatives that more closely mirror the original DTrace's VM design, replacing the D language with WebAssembly.

## Architecture

The WASM Plugin System consists of several key components that work together to enable WebAssembly execution in the Windows kernel:

```mermaid
graph TD
    subgraph "Kernel Mode"
        RustDriver["Rust STrace Driver"]
        WASMI["WASMI Interpreter"]
        WASMRuntime["WASM Runtime"]
        PluginRegistry["Plugin Registry"]
        PluginAPI["Plugin API"]
    end
    
    subgraph "WASM Plugins"
        Plugin1["Plugin Script 1"]
        Plugin2["Plugin Script 2"]
    end
    
    subgraph "Windows Kernel"
        SyscallInterface["Windows Syscall Interface"]
        ETWSubsystem["Windows ETW Subsystem"]
    end
    
    RustDriver --> PluginRegistry
    RustDriver --> WASMRuntime
    RustDriver --> SyscallInterface
    RustDriver --> ETWSubsystem
    
    WASMRuntime --> WASMI
    PluginRegistry --> Plugin1
    PluginRegistry --> Plugin2
    
    WASMI --> Plugin1
    WASMI --> Plugin2
    
    Plugin1 --> PluginAPI
    Plugin2 --> PluginAPI
    
    PluginAPI --> SyscallInterface
    PluginAPI --> ETWSubsystem
```

The Rust implementation of STrace uses the WASMI interpreter to execute WebAssembly modules. When a syscall or ETW event is triggered, the appropriate WASM plugin is invoked through the WASM runtime, which passes necessary context information about the event to the plugin. The plugin can then inspect and potentially modify the event parameters or return values through the provided Plugin API.

Sources: `README.md:18-18`, `Rust/Driver/Cargo.lock:302-315`, `Rust/Driver/Cargo.toml:53-54`

## WASMI Integration

The WASMI (WebAssembly Interpreter) is the core component that enables the execution of WebAssembly code within the Windows kernel. It provides a way to load and execute WASM modules without requiring compilation to native code.

```mermaid
sequenceDiagram
    participant Driver as "STrace Rust Driver"
    participant Registry as "Plugin Registry"
    participant Runtime as "WASM Runtime"
    participant Interpreter as "WASMI Interpreter"
    participant Plugin as "WASM Plugin"
    participant Syscall as "Windows Syscall"
    
    Driver->>Registry: Load plugin
    Registry->>Runtime: Initialize plugin
    Runtime->>Interpreter: Parse WASM module
    Interpreter-->>Runtime: Return module instance
    
    Note over Driver,Syscall: System call occurs
    
    Driver->>Runtime: Invoke plugin for syscall
    Runtime->>Interpreter: Prepare execution context
    Runtime->>Interpreter: Call exported function
    Interpreter->>Plugin: Execute plugin code
    Plugin->>Interpreter: Return decision/modification
    Interpreter-->>Runtime: Return result
    Runtime-->>Driver: Return plugin result
    Driver->>Syscall: Apply modifications (if any)
```

The integration with WASMI involves several key steps:

1. **Loading WASM Modules**: The WASM binary is loaded from storage and validated by the WASMI validator
2. **Instantiation**: The module is instantiated, creating memory and function tables
3. **Environment Setup**: The host environment provides import functions that the WASM module can call
4. **Execution**: When triggered by a system event, the appropriate exported function in the WASM module is called
5. **Result Handling**: The module's decision on how to handle the intercepted call is returned to the driver

WASMI provides a safe execution environment for the plugins, ensuring memory safety and preventing direct access to kernel resources except through the provided Plugin API.

Sources: `Rust/Driver/Cargo.lock:303-315`, `Rust/Driver/Cargo.toml:53-54`

## Plugin Interface

The plugin interface defines how WASM plugins interact with the STrace driver and the Windows kernel. It provides a set of host functions that WASM plugins can import and call, as well as defining the functions that plugins must export to be called by the driver.

```mermaid
classDiagram
    class WASMPlugin {
        +is_target(process_id, process_name) bool
        +on_syscall_entry(syscall_info) SyscallAction
        +on_syscall_exit(syscall_info, result) SyscallAction
        +on_etw_event(event_info) EventAction
    }
    
    class PluginAPI {
        +log_message(message)
        +read_memory(address, size) bytes
        +write_memory(address, bytes) bool
        +get_syscall_argument(index) value
        +set_syscall_argument(index, value) bool
        +set_syscall_result(value) bool
        +resolve_system_routine(name) address
    }
    
    class SyscallInfo {
        +syscall_number int
        +process_id int
        +thread_id int
        +process_name string
        +arguments array
    }
    
    class SyscallAction {
        +ALLOW
        +MODIFY
        +DENY
    }
    
    class EventAction {
        +PROCESS
        +IGNORE
    }
    
    WASMPlugin --> PluginAPI: uses
    WASMPlugin --> SyscallInfo: receives
    WASMPlugin --> SyscallAction: returns
    WASMPlugin --> EventAction: returns
```

WASM plugins must implement several key exported functions:

1. **is_target**: Determines if the plugin should process events from a specific process
2. **on_syscall_entry**: Called before a system call is executed
3. **on_syscall_exit**: Called after a system call completes
4. **on_etw_event**: Called when an ETW event is triggered

These functions work with structured data representing the context of the event and can return actions indicating how the driver should proceed.

Sources: `README.md:18-19`, `Rust/Driver/Cargo.toml:53-54`

## Plugin Lifecycle

The lifecycle of a WASM plugin follows a defined path from loading to execution and eventual unloading.

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading --> Validation
    Validation --> Instantiation
    Validation --> [*]: Validation Error
    Instantiation --> Ready
    Instantiation --> [*]: Instantiation Error
    Ready --> Executing
    Executing --> Ready
    Ready --> Unloading
    Unloading --> [*]
    
    note right of Loading
        WASM binary read from storage
    end note
    
    note right of Validation
        WASMI validates module structure
    end note
    
    note right of Instantiation
        Memory allocated, imports resolved
    end note
    
    note right of Executing
        Plugin functions called in response
        to syscalls or ETW events
    end note
```

1. **Loading**: The WASM binary is loaded from storage into memory
2. **Validation**: The module is validated for correctness according to the WebAssembly specification
3. **Instantiation**: Memory is allocated, and the module is prepared for execution
4. **Ready**: The plugin waits for events that will trigger its execution
5. **Executing**: The plugin processes an event and returns a result
6. **Unloading**: The plugin is removed from memory when no longer needed

This lifecycle ensures plugins are loaded only when needed and properly initialized before use.

Sources: `README.md:18-19`, `Rust/Driver/Cargo.lock:303-315`

## Performance Considerations

The current WASM plugin system has significant performance limitations compared to the DLL-based system, primarily due to the use of an interpreter rather than compiled native code.

| Aspect | WASM Plugin System | DLL Plugin System |
|--------|-------------------|-------------------|
| Execution Method | Interpreted WebAssembly | Native code |
| Performance | Slower due to interpretation overhead | Near-native speed |
| Sandboxing | Strong isolation through WASM boundary | Limited isolation |
| Memory Safety | Guaranteed by WASM runtime | Dependent on plugin implementation |
| API Access | Limited to exposed functions | Full access to kernel APIs |
| Deployment | WASM binary files | Compiled DLLs |
| Development | Any language that compiles to WASM | C/C++ only |

The README notes that the performance issues make the WASM plugin system impractical for production use, stating that "a NT kernel compatible JIT based wasm engine would be required for this alternative design to be workable."

Sources: `README.md:18-18`

## Comparison with DLL-based System

The WASM plugin system represents a fundamentally different approach to extensibility compared to the primary DLL-based plugin system.

```mermaid
graph LR
    subgraph "C++ Implementation"
        CPPDriver["C++ Driver"]
        DLLPlugins["Native DLL Plugins"]
        KernelMapping["Manual Kernel Mapping"]
        CPPDriver --> KernelMapping
        KernelMapping --> DLLPlugins
    end
    
    subgraph "Rust Implementation"
        RustDriver["Rust Driver"]
        WASMPlugins["WASM Plugins"]
        Interpreter["WASMI Interpreter"]
        RustDriver --> Interpreter
        Interpreter --> WASMPlugins
    end
    
    DLLPlugins -- "Direct calls" --> NativeAPIs["Windows Kernel APIs"]
    WASMPlugins -- "Restricted interfaces" --> PluginAPI["Plugin API Wrapper"]
    PluginAPI --> NativeAPIs
```

Key differences include:

1. **Execution Model**: DLLs execute as native code, while WASM plugins run through an interpreter
2. **Safety**: WASM provides memory safety and isolation, whereas DLLs run with full kernel privileges
3. **API Access**: DLLs can access any kernel API directly, while WASM plugins are restricted to the exposed API
4. **Performance**: DLLs offer significantly better performance than interpreted WASM
5. **Language Support**: WASM plugins can be written in any language that compiles to WebAssembly, while DLLs require C/C++
6. **Development Experience**: WASM offers a simpler development environment with fewer kernel-specific considerations

The DLL-based approach is more suitable for production environments where performance is critical, while the WASM system offers advantages for security and ease of development.

Sources: `README.md:10-19`

## Future Potential

While the current WASM plugin system is described as a "fun novelty" in the README, there are several avenues for potential improvement that could make it more practical for production use.

The most significant improvement would be replacing the WASMI interpreter with a just-in-time (JIT) compiler compatible with the Windows kernel environment. This would address the primary performance limitation of the current implementation.

Other potential enhancements include:

1. **Extended API**: Providing a richer set of functions for WASM plugins to interact with the system
2. **Improved Error Handling**: Better mechanisms for detecting and reporting errors in WASM plugins
3. **Hot Reloading**: Allowing plugins to be updated without restarting the driver
4. **Debugging Support**: Tools to help debug WASM plugins while running in the kernel
5. **Optimization Passes**: Pre-processing WASM modules to improve their execution efficiency

With these improvements, the WASM plugin system could become a viable alternative to the DLL-based approach, particularly for scenarios where security and isolation are more important than raw performance.

Sources: `README.md:18-19`

## Summary

The WASM Plugin System in STrace represents an experimental approach to kernel-level extensibility using WebAssembly. While it offers improved safety and language flexibility compared to the DLL-based plugin system, its current performance limitations make it more of a technical demonstration than a production-ready feature.

The system showcases the potential for using WebAssembly in kernel-mode applications, providing a sandboxed environment for executing user-provided code. With future improvements, particularly in the area of just-in-time compilation, this approach could become more practical for real-world use cases.

For now, the primary C++ implementation with its DLL-based plugin system remains the recommended approach for using STrace in production environments.

Sources: `README.md:10-19`, `Rust/Driver/Cargo.lock:302-315`, `Rust/Driver/Cargo.toml:53-54`

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/STrace.vcxproj](C/STrace/STrace.vcxproj)
- [C/STrace/STrace.vcxproj.filters](C/STrace/STrace.vcxproj.filters)
- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This guide provides comprehensive instructions for developers interested in building STrace from source and developing custom plugins. STrace is a Windows kernel extension that reimplements DTrace functionality for syscall and ETW probes, providing a patchguard-compatible mechanism for analyzing system behavior. For information about using STrace as an end-user, see [Installation and Usage](#1.2).

## Development Environment Setup

Setting up a proper development environment is crucial for working with STrace. Follow these steps to configure your environment:

```mermaid
flowchart TB
    VS["Install Visual Studio 2022"]
    SDK["Install Windows SDK"]
    DDK["Install Windows DDK\n(matching SDK version)"]
    Config["Configure STrace project\nSDK version"]
    
    VS --> SDK
    SDK --> DDK
    DDK --> Config
```

1. **Install Visual Studio 2022** with C++ desktop development workload
2. **Install Windows SDK** (version 10.0.22621.0 recommended)
3. **Install Windows DDK** (Driver Development Kit) with matching build numbers to your SDK
4. **Configure the STrace project** to use the installed WDK version:
   - Open the STrace project properties
   - Navigate to General settings
   - Set Windows SDK Version to match your WDK version

The driver project is set with specific configurations that ensure proper kernel-mode operation, including specific compiler and linker settings.

Sources: [README.md:32-34](), [C/STrace/STrace.vcxproj:21-22]()

## Building STrace from Source

To build STrace from source code, follow these steps:

```mermaid
flowchart LR
    Clone["Clone Repository"]
    Open["Open Solution in VS"]
    Build["Build Driver and CLI"]
    Install["Run install_as_admin.ps1"]
    Reboot["Reboot with DSE disabled"]
    
    Clone --> Open
    Open --> Build
    Build --> Install
    Install --> Reboot
```

1. **Clone the repository** from GitHub
2. **Open the solution** in Visual Studio 2022
3. **Build the driver and CLI components**
   - Select the appropriate configuration (Debug or Release)
   - Build the solution
4. **Install the driver**
   - Move the built files to the same folder as the installation script
   - Run `install_as_admin.ps1` as administrator
   - Reboot and select the STrace boot entry
   - Press F8 to disable DSE

### Important Build Settings

The project uses several specific build settings crucial for developing kernel-mode drivers:

| Setting | Value | Purpose |
|---------|-------|---------|
| TargetVersion | Windows10 | Specifies the target OS |
| ConfigurationType | Driver | Specifies driver project type |
| DriverType | WDM | Windows Driver Model |
| LanguageStandard | stdcpp20 | Uses C++20 standard |
| LanguageStandard_C | stdc17 | Uses C17 standard |
| BufferSecurityCheck | false | Disables buffer security checks for performance |
| ControlFlowGuard | false | Disables control flow guard for compatibility |
| EntryPointSymbol | DriverEntry | Specifies the driver entry point |

These settings are defined in the project file and are critical for ensuring proper driver functionality.

Sources: [C/STrace/STrace.vcxproj:24-49](), [C/STrace/STrace.vcxproj:64-93]()

## Project Structure

Understanding the project structure is essential for effective development. STrace consists of several key components:

```mermaid
classDiagram
    class Driver {
        +DriverEntry()
        +DriverUnload()
        +DriverDispatch()
    }
    
    class DynamicTrace {
        +Initialize()
        +SetCallback()
        +UnsetCallback()
        +SetTlsData()
        +GetTlsData()
    }
    
    class EtwLogger {
        +Initialize()
        +AddEvent()
        +WriteEvent()
        +RegisterProvider()
    }
    
    class PluginSystem {
        +LoadPlugin()
        +UnloadPlugin()
        +ResolveImports()
        +InitializePlugin()
    }
    
    class Interface {
        +PluginApis
        +MachineState
        +CallerInfo
    }
    
    Driver --> DynamicTrace : uses
    Driver --> EtwLogger : uses
    Driver --> PluginSystem : uses
    DynamicTrace --> Interface : implements
    EtwLogger --> Interface : implements
    PluginSystem --> Interface : provides
```

### Key Components

- **Driver (Driver.cpp)**: Main driver implementation and entry point
- **Dynamic Trace System (DynamicTrace.cpp/h)**: Handles syscall interception and thread-local storage
- **ETW Logger (EtwLogger.cpp/h)**: Manages Event Tracing for Windows functionality
- **Plugin System (ManualMap.cpp/h)**: Loads and manages plugin DLLs
- **Interface Definitions (Interface.h)**: Defines the API structure and callbacks for plugins

Sources: [C/STrace/STrace.vcxproj:130-137](), [C/STrace/STrace.vcxproj:139-151]()

## Creating Custom Plugins

STrace uses a DLL-based plugin system for extending functionality. This section explains how to develop custom plugins.

### Plugin Architecture

```mermaid
sequenceDiagram
    participant CLI as "STraceCLI"
    participant Driver as "STrace Driver"
    participant Plugin as "Custom Plugin"
    
    CLI->>Driver: IOCTL_LOADDLL
    Driver->>Plugin: Call StpInitialize(PluginApis)
    Plugin->>Driver: Register callbacks via PluginApis
    Note over Plugin,Driver: Plugin Active
    Driver->>Plugin: Call StpIsTarget(CallerInfo)
    Driver->>Plugin: Call StpCallbackEntryPlugin(MachineState)
    Note over Driver: Execute syscall
    Driver->>Plugin: Call StpCallbackReturnPlugin(MachineState)
    CLI->>Driver: IOCTL_UNLOADDLL
    Driver->>Plugin: Call StpDeInitialize()
```

Plugins interact with the STrace driver through a well-defined interface. They must implement several exported functions:

| Function | Purpose |
|----------|---------|
| StpInitialize | Called when the plugin is loaded, receives PluginApis structure |
| StpDeInitialize | Called when the plugin is unloaded |
| StpIsTarget | Determines if a syscall should be traced based on caller information |
| StpCallbackEntryPlugin | Called before a syscall is executed |
| StpCallbackReturnPlugin | Called after a syscall is executed |

The driver provides a set of APIs through the `PluginApis` structure, which includes:

- Thread-local storage management
- Logging and ETW tracing
- Callback registration
- System routine resolution
- Memory access functions

Sources: [README.md:61-62]()

### Plugin Development Workflow

```mermaid
flowchart TB
    Template["Copy existing plugin project"]
    Implement["Implement plugin logic"]
    Build["Build standalone DLL"]
    Test["Test with STraceCLI"]
    Iterate["Iterate and improve"]
    
    Template --> Implement
    Implement --> Build
    Build --> Test
    Test --> Iterate
    Iterate --> Implement
```

To develop a custom plugin:

1. **Start with an existing plugin** as a template (e.g., LogSyscallsPlugin)
2. **Copy the project** and modify it for your custom plugin
3. **Implement the required exported functions**:
   - `StpInitialize`: Set up your plugin and register required callbacks
   - `StpDeInitialize`: Clean up resources
   - `StpIsTarget`: Filter which syscalls to trace
   - `StpCallbackEntryPlugin`: Pre-syscall execution logic
   - `StpCallbackReturnPlugin`: Post-syscall execution logic
4. **Build the plugin** as a standalone DLL
5. **Test with STraceCLI** by loading your plugin

Sources: [README.md:61-62]()

### Plugin Best Practices

When developing plugins for STrace, follow these best practices for optimal results:

- Use existing plugins as templates to ensure correct project settings
- Maintain minimal dependencies to avoid issues in kernel mode
- Design plugins to be thread-safe and performance-conscious
- Be careful with memory allocation and deallocation in kernel mode
- Test thoroughly in a controlled environment
- Submit useful plugins back to the project via pull requests

### Specific Project Settings for Plugins

Plugins require specific project settings to function properly in kernel mode:

- Standalone DLL with no dependencies
- No CRT or standard library usage
- No exception handling
- No RTTI
- No buffer security checks
- No control flow guard
- Static linking
- No import library generation

These settings ensure that plugins can be safely loaded into kernel space without external dependencies.

Sources: [README.md:61-62]()

## Testing and Debugging

Testing and debugging kernel drivers requires special techniques:

1. **Use logging extensively** in your code
   - The `pLogPrint` API provided by STrace allows for kernel-mode logging
   - ETW events can be used for more structured logging
   
2. **Kernel debugging with WinDbg**
   - Set up a kernel debugging session with WinDbg
   - Use breakpoints and tracing to analyze execution
   
3. **Isolated testing environment**
   - Use a virtual machine for initial testing
   - Ensure you can recover from potential crashes

4. **Incremental development**
   - Start with minimal functionality and build up
   - Test each feature thoroughly before adding new ones

Sources: [README.md:41-49]()

## Cross-Development with Rust (Experimental)

The project also includes an experimental Rust implementation that uses WASM plugins instead of DLLs. While not the primary focus of this guide, developers interested in the Rust implementation should:

1. Set up a Rust development environment
2. Build the Rust driver
3. Create WASM modules for plugins

Note that the Rust implementation uses WASMI for interpreting WASM plugins, which has performance implications as noted in the project README.

For more details on the Rust implementation, see [Rust Implementation](#5).

Sources: [README.md:18-29]()

---

# Page: Building STrace

# Building STrace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/STrace/STrace.vcxproj](C/STrace/STrace.vcxproj)
- [C/STrace/STrace.vcxproj.filters](C/STrace/STrace.vcxproj.filters)
- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This page provides a comprehensive guide to building STrace from source code. It covers the prerequisites, build process, and configuration for both the C++ driver (the primary implementation) and its associated components. For information about creating custom plugins for STrace, see [Creating Custom Plugins](#6.2).

## Prerequisites

Before building STrace, ensure you have the correct development environment set up with the following components:

### Required Software

- **Visual Studio 2022**: The recommended IDE for building STrace
- **Windows SDK**: Must match the Windows DDK build number
- **Windows Driver Development Kit (WDK)**: Must match the Windows SDK build number

The STrace project requires specific versions of these components to ensure compatibility.

```mermaid
flowchart TD
    A["Visual Studio 2022"] --> B["Windows SDK"]
    B --> C["Windows DDK"]
    C --> D["STrace Build Environment"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

### Installation Order

1. Install Visual Studio 2022
2. Install the Windows SDK with a specific build number
3. Install the Windows DDK with a matching build number to the SDK

Sources: [README.md:32-34]()

## Setting Up the Build Environment

### Configuring Visual Studio

After installing the required components, you need to ensure the STrace project is properly configured:

1. Open the STrace solution in Visual Studio 2022
2. Navigate to the STrace driver project properties
3. Update the Windows SDK Version setting to match your installed WDK version:
   - Project > Properties > General > Windows SDK Version

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant VS as "Visual Studio"
    participant SDK as "Windows SDK"
    participant WDK as "Windows DDK"
    participant Build as "Build System"
    
    Dev->>VS: Open STrace solution
    Dev->>VS: Set Windows SDK Version to match WDK
    VS->>SDK: Request SDK components
    VS->>WDK: Request DDK components
    SDK-->>VS: Provide SDK components
    WDK-->>VS: Provide DDK components
    Dev->>VS: Build solution
    VS->>Build: Compile and link with correct SDK/WDK
    Build-->>Dev: Generated driver and tools
```

Sources: [README.md:34](), [C/STrace/STrace.vcxproj:21]()

## Building the STrace C++ Driver

The STrace project is organized with the C++ driver as the primary implementation. The C++ driver uses a DLL-based plugin system for extensibility.

### Project Configuration

The STrace driver project has specific configuration properties:

- **Platform**: x64 (64-bit)
- **Configuration**: Debug or Release
- **Target Windows Version**: Windows 10
- **C++ Language Standard**: C++20
- **C Language Standard**: C17
- **Driver Type**: WDM (Windows Driver Model)

These settings are already configured in the project file and generally don't need modification.

```mermaid
graph TD
    subgraph "STrace Driver Build Configuration"
        A["Visual Studio Project\n(STrace.vcxproj)"]
        B["Platform: x64"]
        C["Windows Target: 10.0.22621.0"]
        D["Language: C++20/C17"]
        E["Driver Type: WDM"]
        F["Build Output: dtrace.sys"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        B & C & D & E --> F
    end
```

Sources: [C/STrace/STrace.vcxproj:4-11](), [C/STrace/STrace.vcxproj:21](), [C/STrace/STrace.vcxproj:75-76]()

### Build Process

To build the STrace driver:

1. Open the solution in Visual Studio 2022
2. Select the desired build configuration (Debug or Release)
3. Build the solution (F7 or Build > Build Solution)

The build process will generate:
- `dtrace.sys` - The kernel mode driver

The driver binary will be generated in the project's output directory, typically `\x64\Debug\` or `\x64\Release\`.

### Important Project Files

The STrace driver consists of several key source files:

| File | Description |
|------|-------------|
| Driver.cpp | Main driver entry point and initialization |
| DynamicTrace.cpp | Dynamic tracing capabilities implementation |
| Etw.cpp | Event Tracing for Windows related functionality |
| EtwLogger.cpp | ETW logging system implementation |
| Logger.cpp | General logging infrastructure |
| ManualMap.cpp | Manual mapping of DLLs into kernel space |
| NtStructs.cpp | NT structure definitions and utilities |

Sources: [C/STrace/STrace.vcxproj:130-137]()

## Building STrace CLI and Plugins

Along with the driver, you'll need to build the STrace CLI (Command Line Interface) tool and any plugins you wish to use.

### STrace CLI

The CLI tool is used to interact with the driver after it's installed. It allows loading and unloading plugins, and configuring tracing operations.

### Plugin Projects

The repository includes several example plugins:

1. **LogSyscallsPlugin**: Logs system calls and their parameters
2. **FileDeleteRecordPlugin**: Monitors and backs up deleted files
3. **EtwCallbackPlugin**: Handles ETW events
4. **AddNewEtwEventPlugin**: Generates custom ETW events

Each plugin is built as a DLL that will be loaded by the driver. The plugins have specific build requirements to ensure they can be safely loaded into the kernel space.

```mermaid
graph TD
    subgraph "STrace Component Relationships"
        A["STrace Driver\n(dtrace.sys)"]
        B["STrace CLI\n(STraceCLI.exe)"]
        C["Plugin DLLs"]
        
        B -->|"Controls via IOCTLs"| A
        A -->|"Loads"| C
        C -->|"Extends"| A
    end
    
    subgraph "Plugin Examples"
        D["LogSyscallsPlugin.dll"]
        E["FileDeleteRecordPlugin.dll"]
        F["EtwCallbackPlugin.dll"]
        G["AddNewEtwEventPlugin.dll"]
    end
    
    C --- D & E & F & G
```

Sources: [README.md:20-28]()

### Plugin Build Requirements

Plugins must be built with specific settings to work correctly:

- No security checks (Buffer Security Check disabled)
- No Control Flow Guard
- Specific optimization settings for speed
- No dependencies on external DLLs
- Proper exports for the plugin interface

These settings are preconfigured in the example plugin projects and should be maintained when creating new plugins.

Sources: [README.md:60-62]()

## Building the Experimental Rust Implementation

STrace also includes an experimental Rust implementation that uses WebAssembly (WASM) plugins instead of DLLs.

### Prerequisites for Rust Build

- Rust toolchain (rustc, cargo, etc.)
- WebAssembly target support
- Appropriate Windows development environment

### Rust Driver and WASM Plugins

The Rust implementation is considered experimental and has performance limitations due to interpreting WASM with WASMI instead of using a JIT compiler.

```mermaid
graph TD
    subgraph "C++ Implementation (Primary)"
        A["C++ Driver"]
        B["DLL-based Plugins"]
        A -->|"Loads"| B
    end
    
    subgraph "Rust Implementation (Experimental)"
        C["Rust Driver"]
        D["WASM Interpreter\n(WASMI)"]
        E["WASM Plugins"]
        
        C -->|"Contains"| D
        D -->|"Interprets"| E
    end
```

Sources: [README.md:18-19](), [README.md:23-28]()

## Testing the Build

After building the components, you should have:

1. `dtrace.sys` - The kernel driver
2. `STraceCLI.exe` - The command-line interface
3. Plugin DLLs - Various plugins for different tracing functions

To test your build, follow the installation instructions in [Installation and Usage](#1.2) to install and use STrace with your newly built components.

## Common Build Issues

### Mismatched SDK and WDK Versions

Ensure that your Windows SDK and Windows DDK versions match exactly. Mismatched versions can cause build errors or runtime issues.

### Visual Studio Configuration

Make sure Visual Studio is properly configured with the correct platform toolset and Windows SDK version as specified in the project file.

### Driver Signing

STrace requires Driver Signature Enforcement (DSE) to be disabled during boot. This is because Microsoft considers this type of kernel extension part of the NT kernel and validates that the root signer is Windows.

Sources: [README.md:12-16](), [README.md:55-58]()

---

# Page: Creating Custom Plugins

# Creating Custom Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [C/AddNewEtwEventPlugin/Interface.h](C/AddNewEtwEventPlugin/Interface.h)
- [C/AddNewEtwEventPlugin/dllmain.cpp](C/AddNewEtwEventPlugin/dllmain.cpp)
- [C/LogSyscallsPlugin/dllmain.cpp](C/LogSyscallsPlugin/dllmain.cpp)
- [C/LogSyscallsPlugin/probedefs.h](C/LogSyscallsPlugin/probedefs.h)
- [C/STrace/Interface.h](C/STrace/Interface.h)
- [README.md](README.md)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This document provides a comprehensive guide on developing custom plugins for the STrace system. STrace plugins allow you to intercept and analyze system calls in the Windows kernel, with the ability to log information, modify parameters, or even redirect execution. For information about the overall STrace architecture, see [Overview](#1) and [Architecture](#1.1).

## Plugin System Architecture

The STrace plugin system is designed to allow usermode DLLs to be loaded into the kernel address space, enabling them to intercept and analyze system calls without requiring custom kernel drivers. Plugins communicate with the STrace driver through a well-defined interface that provides access to kernel functionality while maintaining safety and stability.

```mermaid
flowchart TD
    subgraph "User Mode"
        CLI["STraceCLI"]
        User["User Applications"]
    end
    
    subgraph "Kernel Mode"
        Driver["STrace Driver"]
        PluginManager["Plugin Manager"]
        SyscallInterceptor["Syscall Interceptor"]
        
        subgraph "Plugin DLLs"
            Plugin1["Custom Plugin"]
            Plugin2["LogSyscallsPlugin"]
            Plugin3["FileDeleteRecordPlugin"]
            Plugin4["EtwCallbackPlugin"]
        end
    end
    
    CLI -- "IOCTL_LOADDLL" --> Driver
    User -- "System Calls" --> SyscallInterceptor
    Driver --> PluginManager
    Driver --> SyscallInterceptor
    PluginManager --> Plugin1
    PluginManager --> Plugin2
    PluginManager --> Plugin3
    PluginManager --> Plugin4
    SyscallInterceptor -- "Entry/Return Callbacks" --> Plugin1
    SyscallInterceptor -- "Entry/Return Callbacks" --> Plugin2
    SyscallInterceptor -- "Entry/Return Callbacks" --> Plugin3
    SyscallInterceptor -- "Entry/Return Callbacks" --> Plugin4
```

Sources: [README.md:10-17](), [C/STrace/Interface.h:14-58]()

## Plugin Interface

Plugins communicate with the STrace driver through a standardized interface defined in `Interface.h`. The interface consists of several key components:

1. **PluginApis**: A class containing function pointers to various kernel services that plugins can use
2. **MachineState**: Provides access to system call arguments and return values
3. **CallerInfo**: Contains information about the calling process
4. **Callback Functions**: Exported functions that the driver calls during system call execution

```mermaid
classDiagram
    class PluginApis {
        +tSetTlsData pSetTlsData
        +tGetTlsData pGetTlsData
        +tLogPrintApi pLogPrint
        +tEtwTraceApi pEtwTrace
        +tSetCallbackApi pSetCallback
        +tUnSetCallbackApi pUnsetCallback
        +tSetEtwCallbackApi pEtwSetCallback
        +tUnSetEtwCallbackApi pEtwUnSetCallback
        +tMmGetSystemRoutineAddress pGetSystemRoutineAddress
        +tTraceAccessMemory pTraceAccessMemory
    }
    
    class MachineState {
        +uint32_t paramCount
        +uint32_t regArgsSize
        +uint64_t* pStackArgs
        +uint64_t* pRegArgs
        +read_argument(uint32_t idx)
        +write_argument(uint32_t idx, T value)
        +redirect_syscall(uint64_t pFn)
        +read_return_value()
        +write_return_value(T value)
    }
    
    class CallerInfo {
        +char processName[100]
        +uint64_t processId
        +StackFrame* frames
        +uint8_t frameDepth
        +bool isWow64
        +IsTargetProcId(uint64_t pid)
        +IsTargetProcName(const char* procName)
        +CaptureStackTrace()
    }
    
    class "Plugin Interface" {
        <<interface>>
        +StpInitialize(PluginApis& pApis)
        +StpDeInitialize()
        +StpIsTarget(CallerInfo& callerinfo)
        +StpCallbackEntry(ULONG64 pService, ULONG32 probeId, MachineState& ctx, CallerInfo& callerinfo)
        +StpCallbackReturn(ULONG64 pService, ULONG32 probeId, MachineState& ctx, CallerInfo& callerinfo)
    }
    
    "Plugin Interface" ..> PluginApis : uses
    "Plugin Interface" ..> MachineState : manipulates
    "Plugin Interface" ..> CallerInfo : uses
```

Sources: [C/STrace/Interface.h:14-315](), [C/AddNewEtwEventPlugin/Interface.h:9-236]()

## Creating a Custom Plugin

To create a custom plugin for STrace, you need to create a DLL that exports specific functions and follows the plugin interface. Below, we'll outline the steps to create a basic plugin.

### Required Project Setup

For Visual Studio projects, use one of the existing plugins as a template. The project must be set up with specific settings to generate a free-standing binary with no external dependencies, as the DLL will be loaded directly into the kernel.

Sources: [README.md:60-62]()

### Required Exports

Your plugin DLL must export the following functions:

| Function | Purpose |
|----------|---------|
| `StpInitialize` | Called when the plugin is loaded to initialize and register callbacks |
| `StpDeInitialize` | Called when the plugin is unloaded to clean up resources |
| `StpIsTarget` | Called to determine if a process should be monitored |
| `StpCallbackEntry` | Called before executing a system call |
| `StpCallbackReturn` | Called after executing a system call |

Sources: [C/STrace/Interface.h:305-314](), [C/AddNewEtwEventPlugin/dllmain.cpp:18-80]()

### Initialization and Registration

The `StpInitialize` function is called when your plugin is loaded. It receives a `PluginApis` structure containing function pointers to various kernel services. You should store this structure for later use and register callbacks for the system calls you want to monitor.

```mermaid
sequenceDiagram
    participant User as STrace CLI
    participant Driver as STrace Driver
    participant Plugin as Custom Plugin
    
    User->>Driver: Load Plugin DLL
    Driver->>Plugin: Call StpInitialize(PluginApis)
    Plugin->>Plugin: Store PluginApis
    Plugin->>Driver: Register Callbacks (pSetCallback)
    Driver-->>User: Plugin Loaded Successfully
    
    Note over Driver,Plugin: System Running
    
    User->>Driver: Unload Plugin DLL
    Driver->>Plugin: Call StpDeInitialize()
    Plugin->>Driver: Unregister Callbacks (pUnsetCallback)
    Driver-->>User: Plugin Unloaded Successfully
```

Here's how the initialization function typically looks:

```
extern "C" __declspec(dllexport) void StpInitialize(PluginApis & pApis) {
    // Store the APIs for later use
    g_Apis = pApis;
    
    // Register callbacks for system calls you want to monitor
    g_Apis.pSetCallback("OpenFile", PROBE_IDS::IdOpenFile);
    // Add more callbacks as needed...
}
```

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:18-22]()

### System Call Callbacks

The `StpCallbackEntry` and `StpCallbackReturn` functions are called before and after a system call is executed, respectively. These functions give you access to the system call arguments and return value, which you can read, modify, or log.

```mermaid
flowchart TD
    Start["System Call Invoked"] --> EntryHook["StpCallbackEntry Called"]
    EntryHook --> IsTarget{"StpIsTarget Check"}
    IsTarget -- "No" --> Skip["Skip Processing"]
    IsTarget -- "Yes" --> Process["Process System Call"]
    Process --> Modify{"Modify Parameters?"}
    Modify -- "Yes" --> WriteArgs["Write New Arguments"]
    Modify -- "No" --> Continue["Continue"]
    WriteArgs --> Continue
    Continue --> Execute["Execute Original Syscall"]
    Execute --> ReturnHook["StpCallbackReturn Called"]
    ReturnHook --> ModifyReturn{"Modify Return Value?"}
    ModifyReturn -- "Yes" --> WriteReturn["Write New Return Value"]
    ModifyReturn -- "No" --> Finish["Finish"]
    WriteReturn --> Finish
    Skip --> Execute
```

Here's a simplified example of callback functions:

```
extern "C" __declspec(dllexport) bool StpIsTarget(CallerInfo & callerinfo) {
    // Filter processes you want to monitor
    return true; // Monitor all processes
}

extern "C" __declspec(dllexport) void StpCallbackEntry(ULONG64 pService, ULONG32 probeId, MachineState & ctx, CallerInfo & callerinfo) {
    // This function is called before the system call executes
    // You can read and modify arguments here
    
    // Example: Log the syscall
    g_Apis.pLogPrint(LogLevelInfo, __FUNCTION__, "Process %s (PID: %llu) calling syscall %d\n",
        callerinfo.processName, callerinfo.processId, probeId);
        
    // Example: Read an argument
    uint64_t arg1 = ctx.read_argument(0);
    
    // Example: Modify an argument
    // ctx.write_argument(0, new_value);
}

extern "C" __declspec(dllexport) void StpCallbackReturn(ULONG64 pService, ULONG32 probeId, MachineState & ctx, CallerInfo & callerinfo) {
    // This function is called after the system call executes
    // You can read the return value and modify it if needed
    
    // Example: Log the return value
    g_Apis.pLogPrint(LogLevelInfo, __FUNCTION__, "Syscall %d returned 0x%llx\n",
        probeId, ctx.read_return_value());
        
    // Example: Modify the return value
    // ctx.write_return_value(new_return_value);
}
```

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:29-80]()

### Using the Plugin APIs

The `PluginApis` structure provides various functions that you can use in your plugin:

| API | Purpose |
|-----|---------|
| `pLogPrint` | Log messages to the STrace log |
| `pEtwTrace` | Generate ETW events |
| `pSetCallback` | Register a callback for a system call |
| `pUnsetCallback` | Unregister a callback |
| `pSetTlsData`/`pGetTlsData` | Store and retrieve thread-local data |
| `pGetSystemRoutineAddress` | Resolve kernel function addresses |
| `pTraceAccessMemory` | Safely access memory |

Sources: [C/STrace/Interface.h:38-78](), [C/AddNewEtwEventPlugin/Interface.h:61-86]()

## Example: Creating an ETW Event Plugin

The following example demonstrates how to create a plugin that generates ETW events in response to system calls:

```mermaid
sequenceDiagram
    participant Process as "User Process"
    participant STrace as "STrace Driver"
    participant Plugin as "ETW Event Plugin"
    participant ETW as "ETW Subsystem"
    
    Process->>STrace: OpenFile() syscall
    STrace->>Plugin: StpCallbackEntry(ctx, callinfo)
    Plugin->>ETW: pEtwTrace("SysCallEntry", ...)
    Plugin-->>STrace: Return
    STrace->>Process: Execute syscall
    Process-->>STrace: Return from syscall
    STrace->>Plugin: StpCallbackReturn(ctx, callinfo)
    Plugin->>ETW: pEtwTrace("SysCallReturn", ...)
    Plugin-->>STrace: Return
    STrace-->>Process: Return result
```

This plugin generates ETW events for both the entry and exit of the `OpenFile` system call.

Sources: [C/AddNewEtwEventPlugin/dllmain.cpp:1-93]()

## Example: Advanced System Call Logging

The LogSyscallsPlugin demonstrates how to create a more comprehensive plugin that monitors many system calls:

1. Register callbacks for multiple system calls in `StpInitialize`
2. Log detailed information about the process, arguments, and return values
3. Format and output the information in a readable way

Sources: [C/LogSyscallsPlugin/dllmain.cpp:1-461]()

## Best Practices

When developing plugins for STrace, consider the following best practices:

1. **Performance**: Minimize overhead in your callback functions, especially for frequently called system calls.
2. **Safety**: Use `pTraceAccessMemory` to safely access memory from the kernel.
3. **Error Handling**: Carefully handle errors to prevent kernel crashes.
4. **Resource Management**: Clean up all resources in `StpDeInitialize`.
5. **Process Filtering**: Use `StpIsTarget` to focus on specific processes and reduce overhead.
6. **Testing**: Start with logging-only functionality before implementing more complex behavior.

Sources: [README.md:62-62]()

## Plugin Capabilities and Limitations

STrace plugins can:
- Intercept system calls and ETW events
- Read and modify system call arguments
- Change system call return values
- Redirect system calls to alternate implementations
- Log information via the STrace log or ETW events
- Access kernel services through the PluginApis interface

Limitations:
- Plugins cannot hook Win32k APIs (SSSDT)
- Plugins require DSE (Driver Signature Enforcement) to be disabled
- Complex operations in callbacks may impact system performance

Sources: [README.md:1-12]()

## Troubleshooting

If you encounter issues with your plugin:

1. **Plugin Not Loading**: Ensure your DLL exports all required functions and has no external dependencies.
2. **System Crashes**: Check for memory safety issues in your callback functions.
3. **Logging Issues**: Verify that you're using the correct log level and format strings.
4. **Performance Problems**: Consider filtering processes or reducing the number of monitored system calls.

For further assistance, consider examining the source code of the included example plugins.
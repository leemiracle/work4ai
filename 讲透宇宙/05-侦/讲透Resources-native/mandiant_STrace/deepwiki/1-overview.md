<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/STrace · page 1 Overview · fetched 2026-11-16 -->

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


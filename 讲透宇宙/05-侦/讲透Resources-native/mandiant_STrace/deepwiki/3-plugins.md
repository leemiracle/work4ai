<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/STrace · page 3 Plugins · fetched 2026-11-16 -->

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


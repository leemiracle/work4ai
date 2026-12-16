<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/STrace · page 6 Development Guide · fetched 2026-11-16 -->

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


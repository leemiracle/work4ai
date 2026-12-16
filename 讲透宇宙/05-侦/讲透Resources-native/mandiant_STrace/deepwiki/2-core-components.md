<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/STrace · page 2 Core Components · fetched 2026-11-16 -->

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


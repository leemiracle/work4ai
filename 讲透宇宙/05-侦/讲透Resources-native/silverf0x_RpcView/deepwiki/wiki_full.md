# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RpcView/RpcView.cpp](RpcView/RpcView.cpp)

</details>



This document introduces the RpcView repository, explaining its purpose, main components, and how they work together to enable RPC (Remote Procedure Call) exploration and decompilation in Windows systems.

## Purpose

RpcView is an open-source tool designed to explore and decompile all RPC functionalities present on Microsoft Windows systems. It allows users to inspect RPC interfaces across processes, view endpoint information, and generate human-readable Interface Definition Language (IDL) from binary RPC data.

Sources: [README.md:1-3]()

## Architecture Overview

RpcView is structured with a clear separation between the user interface and core functionality components. This modular design allows for maintainability and support across different Windows versions.

### High-Level Component Diagram

```mermaid
graph TD
    A["RpcView Application"] --> B["GUI Layer"]
    A --> C["Core Layer"]
    
    subgraph "GUI Layer"
    B --> D["MainWindow_C"]
    D --> E["ProcessWidget_C"]
    D --> F["InterfacesWidget_C"]
    D --> G["EndpointsWidget_C"]
    D --> H["ProceduresWidget_C"]
    D --> I["DecompilationWidget_C"]
    end
    
    subgraph "Core Layer"
    C --> L["RpcCoreManager (gRpcCoreManager)"]
    C --> M["RpcDecompiler"]
    
    L --> O["RpcCore_T Interface"]
    L --> P["Version-specific RpcCore Implementations"]
    
    M --> R["RpcDecompilerHelper_T"]
    end
```

Sources: [RpcView/RpcView.cpp:9-16](), [README.md:20-23]()

## Key Components

### GUI Layer

The GUI layer is built with Qt and provides a user-friendly interface to interact with RPC data. It consists of several specialized widgets:

- `MainWindow_C`: The primary window containing all other widgets
- `ProcessWidget_C`: Displays processes with RPC interfaces
- `InterfacesWidget_C`: Shows RPC interfaces for a selected process
- `EndpointsWidget_C`: Displays RPC endpoints for a selected process
- `ProceduresWidget_C`: Lists procedures of a selected interface
- `DecompilationWidget_C`: Shows decompiled IDL code

### Core Layer

The core layer consists of two major components:

1. **RpcCore**: Handles the inspection of processes and extraction of RPC structures
2. **RpcDecompiler**: Transforms binary RPC data into human-readable IDL

#### RpcCoreManager

`RpcCoreManager` is a central component that dynamically loads the appropriate RPC core module based on the Windows version. It provides a unified interface to access different implementations:

```mermaid
classDiagram
    class RpcCore_T {
        +void* RpcCoreInitFn(BOOL bForceLoading)
        +void RpcCoreUninitFn(void* pRpcCoreCtxt)
        +RpcProcessInfo_T* RpcCoreGetProcessInfoFn(void* pRpcCoreCtxt, DWORD Pid, ...)
        +BOOL RpcCoreEnumProcessInterfacesFn(void* pRpcCoreCtxt, DWORD Pid, ...)
    }
    
    class RpcCoreManager {
        +BOOL bForceLoading
        +RpcCore_T interface functions
    }
    
    RpcCoreManager --|> RpcCore_T : implements
    RpcCoreManager --> "1" RpcCore1 : loads for Windows XP
    RpcCoreManager --> "1" RpcCore2 : loads for Windows 7
    RpcCoreManager --> "1" RpcCore3 : loads for Windows 8
    RpcCoreManager --> "1" RpcCore4 : loads for Windows 8.1/10
```

Sources: [RpcView/RpcView.cpp:374-375](), [README.md:20-23]()

#### RPC Data Structures

RpcView works with three primary data structures that mirror Windows internal RPC runtime structures:

```mermaid
classDiagram
    class RPC_SERVER_T {
        +MUTEX_T Mutex
        +BOOL bIsListening
        +SIMPLE_DICT_T InterfaceDict
        +SIMPLE_DICT_T AddressDict
        +SIMPLE_DICT_T AuthenInfoDict
    }
    
    class RPC_INTERFACE_T {
        +RPC_SERVER_T* pRpcServer
        +ULONG Flags
        +MUTEX_T Mutex
        +RPC_SERVER_INTERFACE_T RpcServerInterface
        +CHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
    }
    
    class RPC_ADDRESS_T {
        +VOID* pVtable
        +ULONG TypeOfAddress
        +WCHAR* Name
        +WCHAR* Protocole
        +WCHAR* Address
        +BOOL bNamed
    }
    
    RPC_SERVER_T "1" --> "*" RPC_INTERFACE_T : contains via InterfaceDict
    RPC_SERVER_T "1" --> "*" RPC_ADDRESS_T : contains via AddressDict
    RPC_INTERFACE_T --> "1" RPC_SERVER_T : refers to via pRpcServer
```

For more detailed information about these structures, see [RPC Core Data Structures](#3).

## Component Interaction

The components in RpcView interact through a well-defined workflow:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow_C
    participant RpcCoreManager
    participant RpcDecompilerHelper_T
    
    User->>MainWindow_C: Start application
    MainWindow_C->>RpcCoreManager: RpcCoreInitFn()
    MainWindow_C->>RpcDecompilerHelper_T: LoadDecompilerEngine()
    
    User->>MainWindow_C: Select Process
    MainWindow_C->>RpcCoreManager: RpcCoreGetProcessInfoFn()
    MainWindow_C->>MainWindow_C: Apply ProcessSelectedVisitor_C
    
    User->>MainWindow_C: Select Interface
    MainWindow_C->>RpcCoreManager: RpcCoreEnumProcessInterfacesFn()
    MainWindow_C->>MainWindow_C: Apply InterfaceSelectedVisitor_C
    
    User->>MainWindow_C: Request Decompilation
    MainWindow_C->>RpcDecompilerHelper_T: RpcDecompilerInitFn()
    MainWindow_C->>RpcDecompilerHelper_T: RpcDecompilerPrintAllProceduresFn()
    MainWindow_C->>RpcDecompilerHelper_T: RpcDecompilerUninitFn()
```

At application startup, RpcView initializes the core components:

```cpp
// Load unsupported runtime versions by default
gRpcCoreManager.bForceLoading = TRUE;

// Create the main window with the RpcCoreManager
pMainWindow = new MainWindow_C(&gRpcCoreManager);
```

When the user selects a process or interface, the MainWindow uses the Visitor pattern to update all relevant widgets. For more information about the Visitor pattern implementation, see [Visitor Pattern](#2.2).

Sources: [RpcView/RpcView.cpp:68-107](), [RpcView/RpcView.cpp:374-401]()

## Version Compatibility

RpcView supports different versions of Windows through dedicated RpcCore implementations:

| RpcCore Version | Windows Version |
|-----------------|-----------------|
| RpcCore1        | Windows XP      |
| RpcCore2        | Windows 7       |
| RpcCore3        | Windows 8       |
| RpcCore4        | Windows 8.1 and 10 |

Each RpcCore implementation is tailored to the specific RPC runtime of its target Windows version, ensuring compatibility and accurate analysis. To add support for a new RPC runtime version:

1. Edit the RpcInternals.h file in the corresponding RpcCore directories (32 and 64-bit versions) to add the runtime version in the RPC_CORE_RUNTIME_VERSION table.
2. For better results, reverse-engineer the rpcrt4.dll to define the required structures.

Sources: [README.md:11-23]()

## Building and Running

RpcView is available in both 32-bit (RpcView32) and 64-bit (RpcView64) versions, with special handling for WOW64 scenarios (32-bit processes running on 64-bit Windows).

### Requirements

- Microsoft Visual C++ 2019 Redistributable
- For building from source: Visual Studio 2019, CMake 3.13.2+, and Qt5 (5.15.2 recommended)

### Getting Started

You can download the latest built release from the AppVeyor continuous integration system or build from source using CMake. For detailed build instructions, see [Build System](#7).

Sources: [README.md:5-114]()

## Summary

RpcView provides a comprehensive toolset for exploring and analyzing RPC functionality in Windows systems. Its modular architecture, with separate GUI and Core layers, allows for extensibility and compatibility across different Windows versions. The application uses advanced patterns like the Visitor pattern to manage widget updates and employs a plugin-based approach for decompilation functionality.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RpcCore/RpcCore.h](RpcCore/RpcCore.h)
- [RpcView/InitViewsVisitor.cpp](RpcView/InitViewsVisitor.cpp)
- [RpcView/MainWindow.cpp](RpcView/MainWindow.cpp)
- [RpcView/RpcCoreManager.c](RpcView/RpcCoreManager.c)
- [RpcView/RpcView.cpp](RpcView/RpcView.cpp)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the RpcView architecture, detailing the system's major components, their relationships, and data flows. RpcView is designed as a multi-layered application that inspects and analyzes RPC interfaces across Windows processes, supporting both 32-bit and 64-bit architectures.

For details about specific GUI components, see [GUI Architecture](#2.1). For information about the visitor pattern implementation, see [Visitor Pattern](#2.2).

## High-Level Architecture

RpcView follows a layered architecture pattern with clear separation of concerns between components.

### System Component Hierarchy

```mermaid
graph TD
    A["RpcView Application"] --> B["GUI Layer"]
    A --> C["Core Layer"]
    
    subgraph "GUI Layer"
    B --> D["MainWindow_C"]
    D --> E["ProcessWidget_C"]
    D --> F["InterfacesWidget_C"]
    D --> G["EndpointsWidget_C"]
    D --> H["ProceduresWidget_C"]
    D --> I["DecompilationWidget_C"]
    D --> J["InterfaceInfoWidget_C"]
    D --> K["ProcessInfoWidget_C"]
    end
    
    subgraph "Core Layer"
    C --> L["RpcCoreManager"]
    L --> M["Native RpcCore"]
    L --> N["WOW64 RpcCore"]
    C --> O["RpcDecompiler"]
    end
    
    M --> P["Process Inspection"]
    M --> Q["RPC Interface Analysis"]
    M --> R["Endpoint Enumeration"]
    
    N --> S["WOW64 Process Inspection"]
    N --> T["WOW64 Interface Analysis"]
    N --> U["WOW64 Endpoint Enumeration"]
    
    O --> V["Interface Decompilation"]
    O --> W["MIDL Format Parsing"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style L stroke-width:2px
    style M stroke-width:2px
    style N stroke-width:2px
    style O stroke-width:2px
```

Sources: [RpcView/MainWindow.cpp:713-837](), [RpcView/RpcView.cpp:393-401](), [RpcView/RpcCoreManager.c:90-122]()

## Core Component Architecture

RpcView's architecture centers around three main components: the GUI application, the RpcCore libraries, and the RpcDecompiler. Each component has specific responsibilities and interfaces with others through well-defined APIs.

### Component Relationships

```mermaid
classDiagram
    class MainWindow_C {
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +SendVisitor(ViewVisitor_C&)
        +ProcessSelected(quint32)
        +EndpointSelected(quint32)
        +InterfaceSelected(quint32, RPC_IF_ID*)
        +SlotDecompileInterface(quint32, RPC_IF_ID*)
    }
    
    class RpcCoreManager_T {
        -void* pNativeCoreCtxt
        -RpcCore_T* pNativeCore
        -void* pWow64CoreCtxt
        -RpcCore_T* pWow64Core
    }
    
    class RpcCore_T {
        +BOOL bWow64Helper
        +BOOL bForceLoading
        +RpcCoreInitFn_T RpcCoreInitFn
        +RpcCoreUninitFn_T RpcCoreUninitFn
        +RpcCoreGetProcessInfoFn_T RpcCoreGetProcessInfoFn
        +RpcCoreFreeProcessInfoFn_T RpcCoreFreeProcessInfoFn
        +RpcCoreGetInterfaceInfoFn_T RpcCoreGetInterfaceInfoFn
        +RpcCoreFreeInterfaceInfoFn_T RpcCoreFreeInterfaceInfoFn
        +RpcCoreEnumProcessInterfacesFn_T RpcCoreEnumProcessInterfacesFn
        +RpcCoreEnumProcessEndpointsFn_T RpcCoreEnumProcessEndpointsFn
        +RpcCoreEnumProcessAuthInfoFn_T RpcCoreEnumProcessAuthInfoFn
    }
    
    class RpcDecompilerHelper_T {
        +RpcDecompilerInitFn_T RpcDecompilerInitFn
        +RpcDecompilerPrintAllProceduresFn_T RpcDecompilerPrintAllProceduresFn
        +RpcDecompilerUninitFn_T RpcDecompilerUninitFn
    }
    
    MainWindow_C --> RpcCore_T : "uses"
    RpcCoreManager_T --> RpcCore_T : "contains native/wow64"
    MainWindow_C --> RpcDecompilerHelper_T : "loads dynamically"
```

Sources: [RpcView/MainWindow.cpp:713-722](), [RpcView/RpcCoreManager.c:6-13](), [RpcCore/RpcCore.h:192-206](), [RpcView/RpcView.cpp:66-107]()

## Cross-Architecture Support

A key design feature of RpcView is its ability to analyze both native (64-bit on 64-bit systems, 32-bit on 32-bit systems) and WOW64 (32-bit on 64-bit systems) processes. This is achieved through a manager layer that routes requests to the appropriate RpcCore implementation.

### Architecture Management Flow

```mermaid
flowchart TD
    A["RpcView GUI"] --> B["RpcCoreManager"]
    
    B --> C{"Is Target Process\nWOW64?"}
    
    C -->|"Yes (32-bit on 64-bit)"| D["WOW64 RpcCore"]
    C -->|"No (Native)"| E["Native RpcCore"]
    
    D --> F["WOW64 Process Memory\nAnalysis"]
    E --> G["Native Process Memory\nAnalysis"]
    
    F --> H["RPC Runtime Structures\n(32-bit format)"]
    G --> I["RPC Runtime Structures\n(native format)"]
    
    H --> J["Common Interface\nRepresentation"]
    I --> J
    
    J --> A
```

Sources: [RpcView/RpcCoreManager.c:142-162](), [RpcView/RpcCoreManager.c:186-206](), [RpcView/RpcCoreManager.c:231-251]()

The core mechanism for handling different architectures is implemented in the `RpcCoreManager.c` file. The manager checks if a target process is running under WOW64 (using `IsProcessWow64()`) and routes the request to either the native or WOW64 RpcCore implementation accordingly.

## Windows Version Support

RpcView supports different Windows versions through version-specific RPC core implementations. The architecture allows loading the appropriate implementation at runtime.

### RPC Runtime Version Support

```mermaid
graph LR
    A["RpcCoreManager"] --> B{"Windows\nVersion"}
    
    B -->|"Windows XP"| C["RpcCore1"]
    B -->|"Windows 7"| D["RpcCore2"]
    B -->|"Windows 8"| E["RpcCore3"]
    B -->|"Windows 8.1/10"| F["RpcCore4"]
    
    C --> G["Windows XP\nRPC Structures"]
    D --> H["Windows 7\nRPC Structures"]
    E --> I["Windows 8\nRPC Structures"]
    F --> J["Windows 8.1/10\nRPC Structures"]
```

Sources: [README.md:18-23](), [RpcView/RpcCoreManager.c:45-86]()

## Core Data Structures

The system revolves around several key data structures that represent Windows RPC concepts. These structures are defined in the RpcCore component and are populated through memory analysis of target processes.

### Key Data Structure Relationships

```mermaid
classDiagram
    class RPC_SERVER_T {
        +MUTEX_T Mutex
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +ULONG MaxCalls
        +SIMPLE_DICT_T AddressDict
        +SIMPLE_DICT_T InterfaceDict
        +SIMPLE_DICT_T AuthenInfoDict
        +ULONG InCalls
        +ULONG OutCalls
        +ULONG InPackets
        +ULONG OutPackets
    }
    
    class RPC_INTERFACE_T {
        +RPC_SERVER_T* pRpcServer
        +ULONG Flags
        +MUTEX_T Mutex
        +RPC_MGR_EPV* pMgrEpv
        +RPC_IF_CALLBACK_FN* IfCallbackFn
        +RPC_SERVER_INTERFACE_T RpcServerInterface
        +PMIDL_SYNTAX_INFO pSyntaxInfo
        +UUID_VECTOR* pUuidVector
        +SIMPLE_DICT_T RpcInterfaceManagerDict
        +CHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
    }
    
    class RPC_ADDRESS_T {
        +VOID* pVtable
        +ULONG TypeOfAddress
        +ULONG ReferenceCounter
        +WCHAR* Name
        +WCHAR* Protocole
        +WCHAR* Address
        +BOOL bNamed
        +ULONG NbActiveCalls
        +MUTEX_T Mutex
    }
    
    class RpcProcessInfo_T {
        +DWORD Pid
        +DWORD ParentPid
        +WCHAR Name[MAX_PATH]
        +WCHAR Path[MAX_PATH]
        +RpcProcessType_T RpcProcessType
        +DWORD MaxCalls
        +BOOL bIsServer
        +BOOL bIsListening
        +UINT InterfacesCount
        +UINT EndpointsCount
    }
    
    class RpcInterfaceInfo_T {
        +DWORD Pid
        +RPC_IF_ID If
        +RPC_SYNTAX_IDENTIFIER TransfertSyntax
        +UINT Flags
        +IfType_T IfType
        +BOOL bIsRegistered
        +UCHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
        +UINT NumberOfProcedures
        +NdrInfo_T NdrInfo
    }
    
    RPC_SERVER_T "1" --> "*" RPC_INTERFACE_T : "contains via InterfaceDict"
    RPC_SERVER_T "1" --> "*" RPC_ADDRESS_T : "contains via AddressDict"
    RPC_INTERFACE_T --> "1" RPC_SERVER_T : "refers to via pRpcServer"
    
    RpcProcessInfo_T -- RPC_SERVER_T : "represents in RpcView"
    RpcInterfaceInfo_T -- RPC_INTERFACE_T : "represents in RpcView"
```

Sources: [RpcCore/RpcCore.h:31-62](), [RpcCore/RpcCore.h:95-137]()

## Application Data Flow

The data flow in RpcView follows a specific pattern, starting from user interactions in the GUI and flowing through the core components to retrieve and display RPC information.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as "MainWindow_C"
    participant Visitors as "ViewVisitors"
    participant RpcCore as "RpcCoreManager"
    participant NativeCore as "Native RpcCore"
    participant WOW64Core as "WOW64 RpcCore"
    participant Decompiler as "RpcDecompiler"
    
    User->>MainWindow: Select Process
    MainWindow->>Visitors: Create ProcessSelectedVisitor
    Visitors->>RpcCore: Get Process Info
    
    RpcCore->>+NativeCore: If Native Process
    NativeCore-->>-RpcCore: Process Info
    
    RpcCore->>+WOW64Core: If WOW64 Process
    WOW64Core-->>-RpcCore: Process Info
    
    RpcCore-->>Visitors: Return Process Info
    Visitors->>MainWindow: Update Process Views
    
    User->>MainWindow: Select Interface
    MainWindow->>Visitors: Create InterfaceSelectedVisitor
    Visitors->>RpcCore: Get Interface Info
    
    RpcCore->>+NativeCore: If Native Process
    NativeCore-->>-RpcCore: Interface Info
    
    RpcCore->>+WOW64Core: If WOW64 Process
    WOW64Core-->>-RpcCore: Interface Info
    
    RpcCore-->>Visitors: Return Interface Info
    Visitors->>MainWindow: Update Interface Views
    
    User->>MainWindow: Request Decompilation
    MainWindow->>Decompiler: Load Decompiler Engine
    MainWindow->>RpcCore: Get Full Interface Info
    
    RpcCore-->>MainWindow: Return Interface Info
    MainWindow->>Decompiler: Initialize Decompilation
    Decompiler-->>MainWindow: Return Decompiled Interface
    MainWindow->>User: Display Decompiled Interface
```

Sources: [RpcView/MainWindow.cpp:42-84](), [RpcView/MainWindow.cpp:253-306](), [RpcView/RpcView.cpp:110-201]()

## Module Loading Architecture

RpcView dynamically loads the appropriate core modules based on the detected Windows version and architecture. This design allows for extensibility and compatibility across different Windows releases.

### Module Loading Flow

```mermaid
flowchart TD
    A["RpcView Application"] --> B["RpcCoreManager_Init()"]
    
    B --> C["LoadCoreEngine()\nNative Mode"]
    C --> D{"Search for\nCompatible DLL"}
    
    D -->|"Found"| E["Load Native\nRpcCore"]
    D -->|"Not Found"| F["Error Message"]
    
    B -->|"On 64-bit systems"| G["LoadCoreEngine()\nWOW64 Mode"]
    G --> H{"Search for\nCompatible DLL"}
    
    H -->|"Found"| I["Load WOW64\nRpcCore"]
    H -->|"Not Found"| J["Continue with\nNative Only"]
    
    E --> K["Initialize\nNative Context"]
    I --> L["Initialize\nWOW64 Context"]
    
    K --> M["Return\nRpcCoreManager"]
    L --> M
```

Sources: [RpcView/RpcCoreManager.c:90-122](), [RpcView/RpcCoreManager.c:45-86]()

## Visitor Pattern Implementation

RpcView uses the visitor pattern extensively to facilitate communication between the main window and various widgets, allowing for flexible operations across the UI components.

### Visitor Pattern Class Hierarchy

```mermaid
classDiagram
    class ViewVisitor_C {
        <<abstract>>
        +Visit(ProcessWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(EndpointsWidget_C*)
        +Visit(InterfacesWidget_C*)
        +Visit(InterfaceInfoWidget_C*)
        +Visit(ProceduresWidget_C*)
        +Visit(DecompilationWidget_C*)
    }
    
    class ProcessSelectedVisitor_C {
        -quint32 Pid
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit() implementations
    }
    
    class InterfaceSelectedVisitor_C {
        -quint32 Pid
        -RPC_IF_ID* pIf
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit() implementations
    }
    
    class RefreshVisitor_C {
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit() implementations
    }
    
    class InitViewsVisitor_C {
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit() implementations
    }
    
    ViewVisitor_C <|-- ProcessSelectedVisitor_C
    ViewVisitor_C <|-- InterfaceSelectedVisitor_C
    ViewVisitor_C <|-- RefreshVisitor_C
    ViewVisitor_C <|-- InitViewsVisitor_C
    
    class Widget_C {
        +AcceptVisitor(ViewVisitor_C*)
    }
    
    Widget_C -- ViewVisitor_C : "accepts"
```

Sources: [RpcView/MainWindow.cpp:42-84](), [RpcView/MainWindow.cpp:386-399](), [RpcView/InitViewsVisitor.cpp:18-171]()

For detailed information about the visitor pattern implementation, see [Visitor Pattern](#2.2).

## Decompilation Architecture

The decompilation feature in RpcView is implemented as a plugin that can be loaded dynamically, providing flexibility and extensibility.

### Decompilation Process

```mermaid
flowchart TD
    A["SlotDecompileInterface()"] --> B["LoadDecompilerEngine()"]
    B --> C["Find and Load\nRpcDecompiler DLL"]
    
    C --> D["Get RpcInterfaceInfo\nfrom RpcCore"]
    D --> E["Initialize\nDecompilerInfo struct"]
    
    E --> F["Initialize RpcViewHelper\nwith callback functions"]
    F --> G["Call RpcDecompilerInitFn()"]
    
    G --> H["Call RpcDecompilerPrintAllProceduresFn()"]
    H --> I["Output to\nDecompilationWidget"]
    
    I --> J["Call RpcDecompilerUninitFn()"]
    J --> K["Free Resources"]
```

Sources: [RpcView/MainWindow.cpp:253-306](), [RpcView/RpcView.cpp:68-107](), [RpcView/RpcView.cpp:111-201]()

## Summary

RpcView's architecture is designed with a clear separation between UI (RpcView GUI), core functionality (RpcCore), and decompilation (RpcDecompiler), allowing for modularity and maintainability. The system handles both 32-bit and 64-bit processes, with specific attention to WOW64 scenarios. The visitor pattern is used extensively to facilitate communication between widgets and handle different types of events.

The core data structures mirror the internal Windows RPC runtime structures, allowing for comprehensive analysis of RPC interfaces, endpoints, and procedures. This design allows RpcView to provide a complete view of the RPC environment on Windows systems, with the ability to inspect, analyze, and decompile RPC interfaces across different processes and architectures.

Sources: [RpcView/MainWindow.cpp:713-837](), [RpcView/RpcCoreManager.c:1-297](), [RpcCore/RpcCore.h:1-212]()

---

# Page: GUI Architecture

# GUI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcView/InterfaceSelectedVisitor.cpp](RpcView/InterfaceSelectedVisitor.cpp)
- [RpcView/MainWindow.cpp](RpcView/MainWindow.cpp)
- [RpcView/MainWindow.h](RpcView/MainWindow.h)

</details>



## Purpose and Scope
This document describes the Qt-based Graphical User Interface (GUI) architecture of RpcView. It explains how the main window is organized, how widgets are structured, and how they communicate with each other to display RPC (Remote Procedure Call) interface information from Windows systems.

For information about the visitor pattern implementation used for widget interaction, see [Visitor Pattern](#2.2).

Sources: [RpcView/MainWindow.h:1-120](), [RpcView/MainWindow.cpp:1-838]()

## Main Window Structure

The main window of RpcView is implemented as the `MainWindow_C` class, which inherits from Qt's `QMainWindow`. It serves as the container for all GUI widgets and handles user interactions.

The main window is initialized with specific docking options that provide flexibility in the UI layout:

```cpp
setDockOptions(
    QMainWindow::AllowNestedDocks|
    QMainWindow::AllowTabbedDocks|
    QMainWindow::AnimatedDocks
);
```

### Main Window Components

The diagram below illustrates the main components of the `MainWindow_C` class:

```mermaid
graph TD
    MainWindow["MainWindow_C"] --> ProcessWidget["ProcessWidget_C (Central Widget)"]
    MainWindow --> ProcessInfoWidget["ProcessInfoWidget_C (Right Dock)"]
    MainWindow --> InterfaceInfoWidget["InterfaceInfoWidget_C (Right Dock)"]
    MainWindow --> EndpointsWidget["EndpointsWidget_C (Left Dock)"]
    MainWindow --> DecompilationWidget["DecompilationWidget_C (Left Dock)"]
    MainWindow --> InterfacesWidget["InterfacesWidget_C (Bottom Dock)"]
    MainWindow --> ProceduresWidget["ProceduresWidget_C (Bottom Dock)"]
    MainWindow --> StatusBar["QStatusBar (Status Bar)"]
    MainWindow --> MenuBar["QMenuBar (Menu Bar)"]
    MenuBar --> FileMenu["File Menu"]
    MenuBar --> OptionsMenu["Options Menu"]
    MenuBar --> ViewMenu["View Menu"]
    MenuBar --> FilterMenu["Filter Menu"]
    MenuBar --> HelpMenu["Help Menu"]
```

Sources: [RpcView/MainWindow.cpp:713-749]()

## Widget Organization

RpcView's GUI consists of seven specialized widgets, each displaying different aspects of RPC information. These widgets are organized in a dockable layout that allows users to customize their workspace.

| Widget | Purpose |
|--------|---------|
| `ProcessWidget_C` | Displays a list of processes with RPC interfaces |
| `ProcessInfoWidget_C` | Shows detailed information about a selected process |
| `EndpointsWidget_C` | Displays RPC endpoints for a selected process |
| `InterfacesWidget_C` | Shows RPC interfaces for a selected process |
| `InterfaceInfoWidget_C` | Displays detailed information about a selected interface |
| `ProceduresWidget_C` | Shows procedures exposed by a selected interface |
| `DecompilationWidget_C` | Displays decompiled code for a selected interface |

The widgets are organized as follows in the main window's constructor:

```cpp
setCentralWidget(pProcessWidget);
addDockWidget(Qt::RightDockWidgetArea, pProcessInfoWidget);
addDockWidget(Qt::RightDockWidgetArea, pInterfaceInfoWidget);
addDockWidget(Qt::BottomDockWidgetArea, pInterfacesWidget);
addDockWidget(Qt::LeftDockWidgetArea, pEndpointsWidget);
addDockWidget(Qt::BottomDockWidgetArea, pProceduresWidget);
addDockWidget(Qt::LeftDockWidgetArea, pDecompilationWidget);
```

Sources: [RpcView/MainWindow.cpp:730-749]()

## Widget Communication via Visitor Pattern

RpcView employs the visitor pattern to handle communication between widgets. When an event occurs (such as selecting a process), a visitor is created and passed to all widgets via the `SendVisitor` method.

```mermaid
classDiagram
    class ViewVisitor_C {
        <<abstract>>
        +Visit(ProcessWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(EndpointsWidget_C*)
        +Visit(InterfacesWidget_C*)
        +Visit(InterfaceInfoWidget_C*)
        +Visit(ProceduresWidget_C*)
        +Visit(DecompilationWidget_C*)
    }
    
    class ProcessSelectedVisitor_C {
        -quint32 Pid
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
    }
    
    class EndpointSelectedVisitor_C {
        -quint32 Pid
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
    }
    
    class InterfaceSelectedVisitor_C {
        -quint32 Pid
        -RPC_IF_ID* pIf
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
    }
    
    class RefreshVisitor_C {
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
    }
    
    class ConfigurationVisitor_C {
        -VisitorType_T Type
        -QSettings* pSettings
    }
    
    ViewVisitor_C <|-- ProcessSelectedVisitor_C
    ViewVisitor_C <|-- EndpointSelectedVisitor_C
    ViewVisitor_C <|-- InterfaceSelectedVisitor_C
    ViewVisitor_C <|-- RefreshVisitor_C
    ViewVisitor_C <|-- ConfigurationVisitor_C
```

The `SendVisitor` method in `MainWindow_C` passes the visitor to each widget:

```cpp
void MainWindow_C::SendVisitor(ViewVisitor_C& Visitor)
{
    pProcessWidget->AcceptVisitor(&Visitor);
    pEndpointsWidget->AcceptVisitor(&Visitor);
    pInterfacesWidget->AcceptVisitor(&Visitor);
    pProceduresWidget->AcceptVisitor(&Visitor);
    pInterfaceInfoWidget->AcceptVisitor(&Visitor);
    pProcessInfoWidget->AcceptVisitor(&Visitor);
}
```

Each widget implements an `AcceptVisitor` method that calls the appropriate `Visit` method on the visitor. This allows each widget to respond appropriately to events like process selection, interface selection, or refresh requests.

Sources: [RpcView/MainWindow.cpp:387-399](), [RpcView/MainWindow.cpp:43-84](), [RpcView/InterfaceSelectedVisitor.cpp:1-197]()

## Main Window Initialization

The diagram below shows the initialization sequence of the main window:

```mermaid
sequenceDiagram
    participant MainWindow as "MainWindow_C"
    participant Widgets as "Widgets"
    participant RpcCore as "RpcCore_T"
    participant Settings as "QSettings"
    
    MainWindow->>Widgets: Create Widgets
    MainWindow->>MainWindow: Set Process Widget as Central Widget
    MainWindow->>MainWindow: Add Other Widgets as Dock Widgets
    MainWindow->>MainWindow: SetupMenu()
    MainWindow->>Settings: Create QSettings
    MainWindow->>RpcCore: RpcCoreInitFn()
    MainWindow->>Widgets: SendVisitor(InitViewsVisitor)
    Settings->>MainWindow: Load Saved Settings
    MainWindow->>MainWindow: Create Refresh Timer
    MainWindow->>MainWindow: Start Refresh Timer if Needed
```

The main window constructor [RpcView/MainWindow.cpp:713-838]() performs these steps:
1. Creates all widget instances
2. Organizes the widgets in the main window
3. Sets up the menu system via `SetupMenu()`
4. Initializes the status bar with counters for processes, interfaces, and endpoints
5. Initializes the RPC core functionality
6. Loads saved settings and configures the UI accordingly
7. Sets up the refresh timer

Sources: [RpcView/MainWindow.cpp:713-838]()

## Component Relationships

The diagram below shows the relationships between the main components of RpcView's GUI architecture:

```mermaid
flowchart TD
    MainWindow["MainWindow_C"] --> RpcCore["RpcCore_T (Core Functionality)"]
    MainWindow --> ViewVisitor["ViewVisitor_C (Widget Communication)"]
    MainWindow --> QSettings["QSettings (Configuration)"]
    MainWindow --> QTimer["QTimer (Refresh Timer)"]
    
    MainWindow --> GUIWidgets["GUI Widgets"]
    GUIWidgets --> ProcessWidget["ProcessWidget_C"]
    GUIWidgets --> ProcessInfoWidget["ProcessInfoWidget_C"]
    GUIWidgets --> EndpointsWidget["EndpointsWidget_C"]
    GUIWidgets --> InterfacesWidget["InterfacesWidget_C"]
    GUIWidgets --> InterfaceInfoWidget["InterfaceInfoWidget_C"]
    GUIWidgets --> ProceduresWidget["ProceduresWidget_C"]
    GUIWidgets --> DecompilationWidget["DecompilationWidget_C"]
    
    ViewVisitor --> VisitorTypes["Visitor Types"]
    VisitorTypes --> ProcessSelectedVisitor["ProcessSelectedVisitor_C"]
    VisitorTypes --> EndpointSelectedVisitor["EndpointSelectedVisitor_C"]
    VisitorTypes --> InterfaceSelectedVisitor["InterfaceSelectedVisitor_C"]
    VisitorTypes --> RefreshVisitor["RefreshVisitor_C"]
    VisitorTypes --> ConfigurationVisitor["ConfigurationVisitor_C"]
```

The `MainWindow_C` class serves as the central hub, connecting the widgets to:
- The core RPC functionality via `RpcCore_T`
- The visitor pattern implementation via `ViewVisitor_C`
- The configuration system via `QSettings`
- The refresh system via `QTimer`

Sources: [RpcView/MainWindow.h:23-118](), [RpcView/MainWindow.cpp:1-838]()

## Refresh Mechanism

RpcView includes an automatic refresh mechanism that updates the displayed information at user-configurable intervals. This is implemented using a `QTimer` that triggers the `RefreshViews()` method:

```cpp
void MainWindow_C::RefreshViews()
{
    RefreshVisitor_C RefreshVisitor(
                        pRpcCore,
                        pRpcCoreCtxt
                        );
    SendVisitor(RefreshVisitor);
    
    pEndpointsCountLabel->setText(QString("Endpoints: %1/%2").arg(RefreshVisitor.GetEndpoints()).arg(RefreshVisitor.GetTotalEndpoints()));
    pProcessesCountLabel->setText(QString("Processes: %1/%2").arg(RefreshVisitor.GetProcesses()).arg(RefreshVisitor.GetTotalProcesses()));
    pInterfacesCountLabel->setText(QString("Interfaces: %1/%2").arg(RefreshVisitor.GetInterfaces()).arg(RefreshVisitor.GetTotalInterfaces()));
}
```

Users can configure the refresh speed through the Options menu, with the following options:
- 0.5 seconds (Fast)
- 1 second (Normal)
- 2 seconds (Below Normal)
- 5 seconds (Slow)
- 10 seconds (Very Slow)
- Manual (no automatic refresh)

The refresh timer is created and started in the constructor:

```cpp
pRefreshTimer = new QTimer(this);
connect(pRefreshTimer, SIGNAL(timeout()), this, SLOT(RefreshViews()));
if (this->RefreshSpeedInMs) pRefreshTimer->start(this->RefreshSpeedInMs);
```

Sources: [RpcView/MainWindow.cpp:433-445](), [RpcView/MainWindow.cpp:474-523](), [RpcView/MainWindow.cpp:833-834]()

## Menu Structure

The menu system is created in the `SetupMenu()` method and provides access to the application's functionality:

| Menu | Purpose |
|------|---------|
| File | Contains options for showing details for all processes and exiting the application |
| Options | Contains configuration options for symbols, refresh speed, columns, and address representation |
| View | Contains options for toggling the visibility of various widgets |
| Filter | Contains options for filtering processes, endpoints, and interfaces |
| Help | Contains options for accessing help and information about the application |

The menu actions are connected to slots in the `MainWindow_C` class. For example:

```cpp
pMenuFile->addAction("E&xit", this, SLOT(Exit()));
pMenuOptions->addAction("Configure Sym&bols", this, SLOT(ConfigureSymbols()));
pMenuOptions->addAction("Refresh &Now", this, SLOT(RefreshViews()));
```

The state of certain menu items (like refresh speed and address representation) is stored in `QSettings` and restored when the application starts.

Sources: [RpcView/MainWindow.cpp:579-676](), [RpcView/MainWindow.cpp:782-812]()

## Configuration Management

RpcView uses the `QSettings` class to store and retrieve user preferences. The settings are saved when the application exits and loaded when it starts:

```cpp
void MainWindow_C::Exit()
{
    pSettings->setValue("MainWindow/windowState", saveState());
    pSettings->setValue("MainWindow/geometry", saveGeometry());
    pSettings->setValue("RefreshSpeed", this->RefreshSpeedInMs);
    pSettings->setValue("AddressRepresentation", this->AddressRepresentation);
    
    ConfigurationVisitor_C ConfigurationVisitor(ConfigurationVisitor_C::Save, pSettings);
    SendVisitor(ConfigurationVisitor);
    // ...
}
```

User interface settings like window geometry, visible columns, refresh speed, and address representation are all stored and restored.

Sources: [RpcView/MainWindow.cpp:411-429](), [RpcView/MainWindow.cpp:789-825]()

---

# Page: Visitor Pattern

# Visitor Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcView/ConfigurationVisitor.cpp](RpcView/ConfigurationVisitor.cpp)
- [RpcView/EndpointSelectedVisitor.cpp](RpcView/EndpointSelectedVisitor.cpp)
- [RpcView/InterfaceInfoWidget.cpp](RpcView/InterfaceInfoWidget.cpp)
- [RpcView/InterfaceSelectedVisitor.cpp](RpcView/InterfaceSelectedVisitor.cpp)
- [RpcView/MainWindow.cpp](RpcView/MainWindow.cpp)

</details>



## Purpose and Scope

This document describes the Visitor Pattern implementation in RpcView that enables communication between widgets and allows for centralized handling of UI events, state changes, and configuration. The visitor pattern facilitates decoupled interaction between UI components without creating tight dependencies between them. For information about the overall GUI architecture, see [GUI Architecture](#2.1).

## Overview

RpcView implements the visitor pattern to manage data flow across multiple UI components. This approach allows operations to be performed on various UI elements without modifying their classes, providing a clean separation between UI components and the operations that act upon them.

```mermaid
classDiagram
    class "ViewVisitor_C" {
        <<abstract>>
        +Visit(ProcessWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(EndpointsWidget_C*)
        +Visit(InterfacesWidget_C*)
        +Visit(InterfaceInfoWidget_C*)
        +Visit(ProceduresWidget_C*)
        +Visit(DecompilationWidget_C*)
    }
    
    class "Widget" {
        <<interface>>
        +AcceptVisitor(ViewVisitor_C*)
    }
    
    class "MainWindow_C" {
        -SendVisitor(ViewVisitor_C&)
        -ProcessSelected(quint32)
        -InterfaceSelected(quint32, RPC_IF_ID*)
        -EndpointSelected(quint32)
    }
    
    "ViewVisitor_C" <-- "MainWindow_C" : creates
    "Widget" <-- "MainWindow_C" : sends visitor to
    "Widget" --> "ViewVisitor_C" : accepts
```

Sources: [RpcView/MainWindow.cpp:387-399](), [RpcView/ConfigurationVisitor.cpp:9-145]()

## Core Components

### ViewVisitor Base Class

All visitors inherit from the abstract `ViewVisitor_C` class, which defines virtual `Visit()` methods for each widget type:

```mermaid
classDiagram
    class "ViewVisitor_C" {
        <<abstract>>
        +Visit(ProcessWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(EndpointsWidget_C*)
        +Visit(InterfacesWidget_C*)
        +Visit(InterfaceInfoWidget_C*)
        +Visit(ProceduresWidget_C*)
        +Visit(DecompilationWidget_C*)
    }
    
    class "ProcessSelectedVisitor_C" {
        -quint32 Pid
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit() implementations
    }
    
    class "EndpointSelectedVisitor_C" {
        -quint32 Pid
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit() implementations
    }
    
    class "InterfaceSelectedVisitor_C" {
        -quint32 Pid
        -RPC_IF_ID* pIf
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        -RpcInterfaceInfo_T* pRpcInterfaceInfo
        +Visit() implementations
    }
    
    class "ConfigurationVisitor_C" {
        -ConfigurationType_T ConfigurationType
        -QSettings* pSettings
        +Visit() implementations
    }
    
    class "RefreshVisitor_C" {
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit() implementations
    }
    
    "ViewVisitor_C" <|-- "ProcessSelectedVisitor_C"
    "ViewVisitor_C" <|-- "EndpointSelectedVisitor_C"
    "ViewVisitor_C" <|-- "InterfaceSelectedVisitor_C"
    "ViewVisitor_C" <|-- "ConfigurationVisitor_C"
    "ViewVisitor_C" <|-- "RefreshVisitor_C"
```

Sources: [RpcView/MainWindow.cpp:10-15](), [RpcView/InterfaceSelectedVisitor.cpp:16-23](), [RpcView/EndpointSelectedVisitor.cpp:16-22](), [RpcView/ConfigurationVisitor.cpp:9-14]()

### Visitable Widgets

Each widget implements an `AcceptVisitor()` method that takes a `ViewVisitor_C` object and calls the visitor's corresponding `Visit()` method. For example:

```mermaid
classDiagram
    class "Widget" {
        <<interface>>
        +AcceptVisitor(ViewVisitor_C*)
    }
    
    class "ProcessWidget_C" {
        +AcceptVisitor(ViewVisitor_C*)
        +SelectProcess(quint32)
        +ApplyFilter()
    }
    
    class "InterfacesWidget_C" {
        +AcceptVisitor(ViewVisitor_C*)
        +ApplyProcessFilter(quint32)
        +SetAddressRepresentation()
    }
    
    class "EndpointsWidget_C" {
        +AcceptVisitor(ViewVisitor_C*)
        +ApplyProcessFilter(quint32)
    }
    
    class "InterfaceInfoWidget_C" {
        +AcceptVisitor(ViewVisitor_C*)
        +UpdateInterfaceInfo()
        +SetAddressRepresentation()
    }
    
    "Widget" <|-- "ProcessWidget_C"
    "Widget" <|-- "InterfacesWidget_C"
    "Widget" <|-- "EndpointsWidget_C"
    "Widget" <|-- "InterfaceInfoWidget_C"
```

Sources: [RpcView/InterfaceInfoWidget.cpp:192-195]()

## Implementation Details

### Visitor Creation and Distribution

The `MainWindow_C` class creates visitors in response to UI events and distributes them to widgets:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "MainWindow_C" as MW
    participant "ProcessSelectedVisitor_C" as PSV
    participant "ProcessWidget_C" as PW
    participant "InterfacesWidget_C" as IW
    participant "EndpointsWidget_C" as EW
    
    U->>MW: Select Process
    MW->>PSV: Create(Pid, pRpcCore, pRpcCoreCtxt)
    MW->>MW: SendVisitor(ProcessSelectedVisitor)
    MW->>PW: AcceptVisitor(ProcessSelectedVisitor)
    PW->>PSV: Visit(this)
    PSV->>PW: SelectProcess(Pid)
    MW->>IW: AcceptVisitor(ProcessSelectedVisitor)
    IW->>PSV: Visit(this)
    PSV->>IW: ApplyProcessFilter(Pid)
    MW->>EW: AcceptVisitor(ProcessSelectedVisitor)
    EW->>PSV: Visit(this)
    PSV->>EW: ApplyProcessFilter(Pid)
```

Sources: [RpcView/MainWindow.cpp:76-84](), [RpcView/MainWindow.cpp:387-399]()

### Examples of Concrete Visitors

#### InterfaceSelectedVisitor

When an interface is selected, the `InterfaceSelectedVisitor_C` is created to update all relevant widgets:

```
void MainWindow_C::InterfaceSelected(quint32 Pid, RPC_IF_ID* pIf) {
    // ...
    InterfaceSelectedVisitor_C InterfaceSelectedVisitor(
        Pid,
        pIf,
        pRpcCore,
        pRpcCoreCtxt
    );
    this->SendVisitor(InterfaceSelectedVisitor);
}
```

Sources: [RpcView/MainWindow.cpp:42-60](), [RpcView/InterfaceSelectedVisitor.cpp:41-196]()

#### ConfigurationVisitor

The `ConfigurationVisitor_C` handles configuration changes across all widgets:

```mermaid
flowchart TD
    A["MainWindow_C::UpdateColumns()"] --> B["Create ConfigurationVisitor_C\n(UpdateColumns, NULL)"]
    B --> C["SendVisitor(ConfigurationVisitor)"]
    
    C --> D["EndpointsWidget::AcceptVisitor()"]
    C --> E["InterfacesWidget::AcceptVisitor()"]
    C --> F["ProceduresWidget::AcceptVisitor()"]
    C --> G["ProcessWidget::AcceptVisitor()"]
    
    D --> H["ConfigurationVisitor::Visit(EndpointsWidget)"]
    E --> I["ConfigurationVisitor::Visit(InterfacesWidget)"]
    F --> J["ConfigurationVisitor::Visit(ProceduresWidget)"]
    G --> K["ConfigurationVisitor::Visit(ProcessWidget)"]
    
    H --> L["EndpointsWidget::UpdateColumnsVisibility()"]
    I --> M["InterfacesWidget::UpdateColumnsVisibility()"]
    J --> N["ProceduresWidget::UpdateColumnsVisibility()"]
    K --> O["ProcessWidget::UpdateColumnsVisibility()"]
```

Sources: [RpcView/MainWindow.cpp:133-137](), [RpcView/ConfigurationVisitor.cpp:17-144]()

### Visitor Types

RpcView implements several different visitor types for various purposes:

| Visitor Type | Purpose | Key Methods |
|--------------|---------|-------------|
| `ProcessSelectedVisitor_C` | Updates widgets when a process is selected | `SelectProcess()`, `ApplyProcessFilter()` |
| `EndpointSelectedVisitor_C` | Updates widgets when an endpoint is selected | `ApplyProcessFilter()`, `Reset()` |
| `InterfaceSelectedVisitor_C` | Updates widgets when an interface is selected | `UpdateInterfaceInfo()`, `AddProcedure()` |
| `ConfigurationVisitor_C` | Manages configuration across widgets | `LoadConfiguration()`, `SaveConfiguration()`, `UpdateColumnsVisibility()` |
| `RefreshVisitor_C` | Refreshes all widgets with updated data | `RefreshProcesses()`, `RefreshInterfaces()`, etc. |
| `InitViewsVisitor_C` | Initializes all widgets during startup | `InitProcesses()`, `InitInterfaces()`, etc. |

Sources: [RpcView/MainWindow.cpp:10-15](), [RpcView/MainWindow.cpp:433-445](), [RpcView/ConfigurationVisitor.cpp:9-14]()

## Communication Flow

The visitor pattern enables a coordinated update flow between widgets:

```mermaid
flowchart LR
    A["User Action"] --> B["MainWindow_C"]
    B --> C{{"Create appropriate Visitor"}}
    C --> D["ProcessSelectedVisitor_C"]
    C --> E["EndpointSelectedVisitor_C"]
    C --> F["InterfaceSelectedVisitor_C"]
    C --> G["ConfigurationVisitor_C"]
    C --> H["RefreshVisitor_C"]
    
    D & E & F & G & H --> I["MainWindow_C::SendVisitor()"]
    
    I --> J["ProcessWidget_C"]
    I --> K["EndpointsWidget_C"]
    I --> L["InterfacesWidget_C"]
    I --> M["ProceduresWidget_C"]
    I --> N["InterfaceInfoWidget_C"]
    I --> O["ProcessInfoWidget_C"]
    
    subgraph "Widget Updates"
        J --> J1["Update process view"]
        K --> K1["Update endpoints view"]
        L --> L1["Update interfaces view"]
        M --> M1["Update procedures view"]
        N --> N1["Update interface info"]
        O --> O1["Update process info"]
    end
```

Sources: [RpcView/MainWindow.cpp:387-399](), [RpcView/MainWindow.cpp:76-84](), [RpcView/MainWindow.cpp:64-72](), [RpcView/MainWindow.cpp:42-60](), [RpcView/MainWindow.cpp:433-445]()

## Benefits of the Visitor Pattern in RpcView

1. **Decoupled UI Components**: Widgets don't need direct references to each other
2. **Centralized Update Logic**: Update logic is encapsulated in visitor classes
3. **Extensibility**: New operations can be added without modifying widget classes
4. **Clean Event Handling**: UI events are handled in a consistent way
5. **Single Responsibility**: Each visitor has a specific purpose for clearer code organization

## Usage Example: Address Representation Change

When the user switches between absolute and RVA address representations, a `ConfigurationVisitor_C` is used to update all relevant widgets:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "MainWindow_C" as MW
    participant "ConfigurationVisitor_C" as CV
    participant "InterfacesWidget_C" as IW
    participant "InterfaceInfoWidget_C" as IIW
    participant "ProceduresWidget_C" as PW
    
    U->>MW: Select "RVA" option
    MW->>MW: SetRVA()
    MW->>CV: Create(AddressRVA, NULL)
    MW->>MW: SendVisitor(ConfigurationVisitor)
    MW->>IW: AcceptVisitor(ConfigurationVisitor)
    IW->>CV: Visit(this)
    CV->>IW: SetAddressRepresentation(AddressRepresentation_RVA)
    MW->>IIW: AcceptVisitor(ConfigurationVisitor)
    IIW->>CV: Visit(this)
    CV->>IIW: SetAddressRepresentation(AddressRepresentation_RVA)
    MW->>PW: AcceptVisitor(ConfigurationVisitor)
    PW->>CV: Visit(this)
    CV->>PW: SetAddressRepresentation(AddressRepresentation_RVA)
```

Sources: [RpcView/MainWindow.cpp:569-575](), [RpcView/ConfigurationVisitor.cpp:56-82](), [RpcView/InterfaceInfoWidget.cpp:160-188]()

## Summary

The visitor pattern in RpcView provides a powerful mechanism for coordinating updates across multiple UI components. It enables clean separation of concerns, with widgets focused on display and visitors handling the logic for updating multiple widgets in response to user actions or system events.

---

# Page: RPC Core Data Structures

# RPC Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/CMakeLists.txt](RpcCore/CMakeLists.txt)
- [RpcCore/RpcCore4_32bits/RpcInternals.h](RpcCore/RpcCore4_32bits/RpcInternals.h)
- [RpcCore/RpcCore4_64bits/RpcInternals.h](RpcCore/RpcCore4_64bits/RpcInternals.h)

</details>



## Introduction

This document details the core data structures used by RpcView to represent and manipulate Windows Remote Procedure Call (RPC) components. These structures mirror the internal Windows RPC runtime structures and serve as the foundation for RpcView's ability to inspect, analyze, and decompile RPC interfaces across different Windows processes and architectures.

For information about how these structures are utilized within the overall system architecture, see [System Architecture](#2). For details on how they're accessed during process inspection, see [Process Inspection](#4.1).

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:1-185](), [RpcCore/RpcCore4_32bits/RpcInternals.h:1-183]()

## Structure Relationships

The following diagram illustrates the relationships between the three primary RPC data structures:

```mermaid
classDiagram
    class "RPC_SERVER_T" {
        +MUTEX_T Mutex
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +ULONG MaxCalls
        +SIMPLE_DICT_T AddressDict
        +SIMPLE_DICT_T InterfaceDict
        +SIMPLE_DICT_T AuthenInfoDict
        +ULONG InCalls
        +ULONG OutCalls
        +ULONG InPackets
        +ULONG OutPackets
    }
    
    class "RPC_INTERFACE_T" {
        +RPC_SERVER_T* pRpcServer
        +ULONG Flags
        +MUTEX_T Mutex
        +RPC_MGR_EPV* pMgrEpv
        +RPC_IF_CALLBACK_FN* IfCallbackFn
        +RPC_SERVER_INTERFACE_T RpcServerInterface
        +PMIDL_SYNTAX_INFO pSyntaxInfo
        +UUID_VECTOR* pUuidVector
        +SIMPLE_DICT_T RpcInterfaceManagerDict
        +UCHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
    }
    
    class "RPC_ADDRESS_T" {
        +VOID* pVtable
        +ULONG TypeOfAddress
        +ULONG ReferenceCounter
        +WCHAR* Name
        +WCHAR* Protocole
        +WCHAR* Address
        +BOOL bNamed
        +ULONG NbActiveCalls
        +MUTEX_T Mutex
    }
    
    "RPC_SERVER_T" "1" --> "*" "RPC_INTERFACE_T" : contains via InterfaceDict
    "RPC_SERVER_T" "1" --> "*" "RPC_ADDRESS_T" : contains via AddressDict
    "RPC_INTERFACE_T" --> "1" "RPC_SERVER_T" : refers to via pRpcServer
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122](), [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156](), [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181]()

## Memory Layout and Access Model

The following diagram shows how RpcView interacts with the Windows RPC runtime structures in memory:

```mermaid
flowchart TB
    subgraph "Process Memory Space"
        A["RPC Runtime (rpcrt4.dll)"]
        B["RPC_SERVER_T Instances"]
        C["RPC_INTERFACE_T Instances"]
        D["RPC_ADDRESS_T Instances"]
    end
    
    subgraph "RpcView Application"
        E["RpcCore Component"]
        F["Process Inspector"]
        G["Memory Reader"]
    end
    
    A --> B
    B --> C
    B --> D
    
    E --> F
    F --> G
    G -.-> B
    G -.-> C
    G -.-> D
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:1-10](), [RpcCore/RpcCore4_32bits/RpcInternals.h:1-10]()

## RPC_SERVER_T Structure

The `RPC_SERVER_T` structure represents an RPC server instance within a process. It serves as the central container for RPC interfaces and addresses (endpoints).

### Structure Definition

| Field | Type | Description |
|-------|------|-------------|
| Mutex | MUTEX_T | Synchronization object for thread-safe access |
| bIsListening | ULONG | Flag indicating if the server is actively listening for connections |
| MinimumCallThreads | ULONG | Minimum number of threads allocated for handling calls |
| MaxCalls | ULONG | Maximum number of concurrent calls allowed |
| AddressDict | SIMPLE_DICT_T | Dictionary containing RPC_ADDRESS_T objects (endpoints) |
| InterfaceDict | SIMPLE_DICT_T | Dictionary containing RPC_INTERFACE_T objects (interfaces) |
| AuthenInfoDict | SIMPLE_DICT_T | Dictionary for authentication information |
| InCalls | ULONG | Count of incoming calls |
| OutCalls | ULONG | Count of outgoing calls |
| InPackets | ULONG | Count of incoming packets |
| OutPackets | ULONG | Count of outgoing packets |
| pRpcForwardFunction | RPC_FORWARD_FUNCTION* | Function pointer for RPC forwarding |

### Key Relationships

* Contains multiple `RPC_INTERFACE_T` objects through the `InterfaceDict` dictionary
* Contains multiple `RPC_ADDRESS_T` objects through the `AddressDict` dictionary
* Manages authentication through the `AuthenInfoDict` dictionary

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122](), [RpcCore/RpcCore4_32bits/RpcInternals.h:95-124]()

## RPC_INTERFACE_T Structure

The `RPC_INTERFACE_T` structure represents an RPC interface within a server. Each interface defines a set of procedures that can be called remotely.

### Structure Definition

| Field | Type | Description |
|-------|------|-------------|
| pRpcServer | PRPC_SERVER_T | Pointer to the parent RPC server |
| Flags | ULONG | Interface flags |
| Mutex | MUTEX_T | Synchronization object |
| pMgrEpv | RPC_MGR_EPV* | Manager entry point vector |
| IfCallbackFn | RPC_IF_CALLBACK_FN* | Interface callback function |
| RpcServerInterface | RPC_SERVER_INTERFACE_T | Server interface information |
| pSyntaxInfo | PMIDL_SYNTAX_INFO | Syntax information for the interface |
| pUuidVector | UUID_VECTOR* | Vector of UUIDs for this interface |
| RpcInterfaceManagerDict | SIMPLE_DICT_T | Dictionary of interface managers |
| Annotation | UCHAR[] | Annotation text for the interface |
| MaxRpcSize | ULONG | Maximum RPC message size |

### Key Relationships

* References its parent `RPC_SERVER_T` via the `pRpcServer` pointer
* Contains procedure definitions through the `RpcServerInterface` field
* Links to interface identifiers via the `pUuidVector` field

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156](), [RpcCore/RpcCore4_32bits/RpcInternals.h:126-154]()

## RPC_ADDRESS_T Structure

The `RPC_ADDRESS_T` structure represents an RPC endpoint (address) that can be used to connect to an RPC server.

### Structure Definition

| Field | Type | Description |
|-------|------|-------------|
| pVtable | VOID* | Virtual function table pointer |
| TypeOfAddress | ULONG | Type code for the address (LRPC, TCP, etc.) |
| ReferenceCounter | ULONG | Reference counting for memory management |
| Name | WCHAR* | Name of the endpoint |
| Protocole | WCHAR* | Protocol used (note: spelled "Protocole" in the source) |
| Address | WCHAR* | Address string |
| bNamed | BOOL/ULONG | Flag indicating if this is a named endpoint |
| NbActiveCalls | ULONG | Number of active calls on this endpoint |
| Mutex | MUTEX_T | Synchronization object |

### Address Types

RpcView defines constants for different address types:

| Constant | Value | Description |
|----------|-------|-------------|
| RPC_ADDRESS_TYPE_DG | 0x400000 | Datagram (UDP) |
| RPC_ADDRESS_TYPE_LRPC | 0x800000 | Local RPC |
| RPC_ADDRESS_TYPE_OSF | 0x800 | Open Software Foundation (TCP) |

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:158-181](), [RpcCore/RpcCore4_32bits/RpcInternals.h:156-179]()

## Architecture Differences

RpcView supports both 32-bit and 64-bit architectures, with slightly different implementations for each.

```mermaid
flowchart TD
    subgraph "Architecture Dependencies"
        A["RpcInternals.h"]
        B["32-bit Implementation"]
        C["64-bit Implementation"]
        D["WOW64 Implementation"]
        
        A --> B
        A --> C
        A --> D
    end
    
    subgraph "Pointer Type Definitions"
        E["32-bit: #define PTR_T *"]
        F["64-bit: #define PTR_T *"]
        G["WOW64: #define PTR_T *__ptr32"]
    end
    
    B --> E
    C --> F
    D --> G
```

The key differences include:

1. **Pointer Types**: WOW64 (32-bit processes on 64-bit Windows) uses `*__ptr32` pointers 
2. **Structure Layouts**: Minor differences in field ordering and sizes between architectures
3. **Version Compatibility**: Separate version tables for different Windows releases

### Version Compatibility

RpcView maintains an extensive version table (`RPC_CORE_RUNTIME_VERSION`) to support different Windows versions from Windows 8.1 (6.3.9431.0000) through Windows 11 (10.0.22000.1) and their various updates.

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:7-76](), [RpcCore/RpcCore4_32bits/RpcInternals.h:7-90]()

## Usage in RpcView

These core structures enable RpcView to:

1. **Enumerate RPC Servers**: Find all RPC server instances in a process
2. **Inspect Interfaces**: Extract interface definitions including UUIDs, versions, and procedure counts
3. **List Endpoints**: Identify all endpoints where RPC services can be accessed
4. **Monitor Activity**: Track call and packet counts for diagnostic purposes
5. **Decompile Interfaces**: Generate IDL (Interface Definition Language) code from binary interface information

The RpcCore component loads the appropriate version-specific structure definitions at runtime to ensure compatibility with the target Windows version.

Sources: [RpcCore/CMakeLists.txt:1-34]()

---

# Page: RPC_SERVER_T Structure

# RPC_SERVER_T Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/CMakeLists.txt](RpcCore/CMakeLists.txt)
- [RpcCore/RpcCore2_32bits/RpcInternals.h](RpcCore/RpcCore2_32bits/RpcInternals.h)
- [RpcCore/RpcCore2_64bits/RpcInternals.h](RpcCore/RpcCore2_64bits/RpcInternals.h)
- [RpcCore/RpcCore4_32bits/RpcInternals.h](RpcCore/RpcCore4_32bits/RpcInternals.h)
- [RpcCore/RpcCore4_64bits/RpcInternals.h](RpcCore/RpcCore4_64bits/RpcInternals.h)

</details>



## Overview

The `RPC_SERVER_T` structure is a fundamental component in the Windows RPC runtime system that represents an RPC server instance. This structure serves as the central management point for RPC interfaces, endpoints (addresses), and authentication information within a process. It maintains critical server state such as listening status, call counts, and synchronization primitives.

For information about related RPC interface structures, see [RPC_INTERFACE_T Structure](#3.2) and [RPC_ADDRESS_T Structure](#3.3).

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122](), [RpcCore/RpcCore4_32bits/RpcInternals.h:95-124]()

## Structure Definition

The `RPC_SERVER_T` structure is platform-specific, with slight variations between 32-bit and 64-bit Windows versions. The structure definition shown below is from the Windows 10/11 64-bit version:

```
typedef struct _RPC_SERVER_T{
  MUTEX_T                      Mutex;
  ULONG                        __bIslistening;
  ULONG                        bIsListening;
  ULONG                        MinimumCallThreads;
  ULONG                        Wait;
  ULONG                        OutCalls;
  ULONG                        Unk1;
  ULONG                        InCalls;
  ULONG                        Unk2;
  SIMPLE_DICT_T                AddressDict;
  ULONG                        lAvailableCalls;
  ULONG                        Unk3;
  SIMPLE_DICT_T                _ProtSeqQueue;
  ULONG                        Unk4[8];
  ULONG                        OutPackets;
  ULONG                        Unk5;
  MUTEX_T                      Mutex2;
  ULONG                        MaxCalls;
  ULONG                        Unk6;
  VOID PTR_T                   hEvent;
  ULONG                        Unk7[4];
  SIMPLE_DICT_T                InterfaceDict;
  ULONG                        _bIsListening;
  ULONG                        bIsMaxCalls1234;
  ULONG                        Unk8[6];
  ULONG                        InPackets;
  ULONG                        Unk9;
  RPC_FORWARD_FUNCTION PTR_T   pRpcForwardFunction;
  ULONG                        Unk10[6];
  SIMPLE_DICT_T                AuthenInfoDict;
  LIST_ENTRY_T                 RpcIfGroupListEntry;
  ULONG PTR_T                  __SRWLock;
  LIST_ENTRY_T                 field_1E0;
}RPC_SERVER_T, PTR_T PRPC_SERVER_T;
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122]()

## Member Descriptions

| Member | Type | Description |
|--------|------|-------------|
| `Mutex` | `MUTEX_T` | Primary synchronization primitive for thread-safe access to the structure |
| `__bIslistening` | `ULONG` | Internal flag indicating if server is in listening state (duplicate field) |
| `bIsListening` | `ULONG` | Flag indicating if the server is actively listening for client connections |
| `MinimumCallThreads` | `ULONG` | Minimum number of threads allocated for handling RPC calls |
| `Wait` | `ULONG` | Flag indicating if the server is in a waiting state |
| `OutCalls` | `ULONG` | Counter tracking the number of outgoing RPC calls |
| `InCalls` | `ULONG` | Counter tracking the number of incoming RPC calls |
| `AddressDict` | `SIMPLE_DICT_T` | Dictionary storing RPC endpoints (addresses) |
| `lAvailableCalls` | `ULONG` | Number of call slots currently available |
| `_ProtSeqQueue` | `SIMPLE_DICT_T` | Dictionary of protocol sequences |
| `OutPackets` | `ULONG` | Counter tracking the number of outgoing RPC packets |
| `Mutex2` | `MUTEX_T` | Secondary mutex for synchronization |
| `MaxCalls` | `ULONG` | Maximum number of concurrent calls the server can handle |
| `hEvent` | `VOID PTR_T` | Event handle used for signaling |
| `InterfaceDict` | `SIMPLE_DICT_T` | Dictionary storing RPC interfaces exposed by this server |
| `_bIsListening` | `ULONG` | Another listening state flag (possibly for backward compatibility) |
| `bIsMaxCalls1234` | `ULONG` | Flag related to maximum calls limit |
| `InPackets` | `ULONG` | Counter tracking the number of incoming RPC packets |
| `pRpcForwardFunction` | `RPC_FORWARD_FUNCTION PTR_T` | Pointer to function for forwarding RPC calls |
| `AuthenInfoDict` | `SIMPLE_DICT_T` | Dictionary storing authentication information |
| `RpcIfGroupListEntry` | `LIST_ENTRY_T` | List entry for RPC interface groups |
| `__SRWLock` | `ULONG PTR_T` | Slim Reader/Writer Lock for efficient concurrent access |

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122](), [RpcCore/RpcCore4_32bits/RpcInternals.h:95-124]()

## Key Relationships

The `RPC_SERVER_T` structure maintains relationships with other core RPC structures through its dictionary members:

### Relationship with RPC Interfaces and Addresses

```mermaid
classDiagram
    class "RPC_SERVER_T" {
        +Mutex
        +bIsListening
        +MinimumCallThreads
        +OutCalls
        +InCalls
        +AddressDict
        +MaxCalls
        +InterfaceDict
        +AuthenInfoDict
        +InPackets
        +OutPackets
    }
    
    class "RPC_INTERFACE_T" {
        +pRpcServer
        +Flags
        +RpcServerInterface
        +pSyntaxInfo
        +pUuidVector
        +Annotation
    }
    
    class "RPC_ADDRESS_T" {
        +TypeOfAddress
        +Name
        +Protocole
        +Address
        +bNamed
        +NbActiveCalls
    }
    
    "RPC_SERVER_T" "1" --> "*" "RPC_INTERFACE_T" : contains via InterfaceDict
    "RPC_SERVER_T" "1" --> "*" "RPC_ADDRESS_T" : contains via AddressDict
    "RPC_INTERFACE_T" --> "1" "RPC_SERVER_T" : references via pRpcServer
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122](), [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156](), [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181]()

## Memory Layout

The memory layout of the `RPC_SERVER_T` structure is important for the RpcView tool to properly inspect RPC servers in target processes. The structure is packed to ensure consistent memory layout.

```mermaid
graph TD
    subgraph "RPC_SERVER_T Memory Layout"
        A[Mutex]
        B[Listening Flags]
        C[Thread Management Fields]
        D[Call Counters]
        E["AddressDict (Endpoints)"]
        F["Core Fields"]
        G["InterfaceDict (RPC Interfaces)"]
        H["Statistics Fields"]
        I["AuthenInfoDict (Security)"]
        J["List Entries"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122]()

## Platform Variations

The `RPC_SERVER_T` structure varies slightly between different Windows versions and architectures:

| Platform | Differences |
|----------|-------------|
| Windows 10/11 64-bit | Base reference structure with extended fields |
| Windows 10/11 32-bit | Similar to 64-bit but with different field ordering and WOW64 considerations |
| Windows 7 SP1 64-bit | Fewer fields, lacking some of the newer synchronization primitives |
| Windows 7 SP1 32-bit | WOW64 version with further simplified structure |

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122](), [RpcCore/RpcCore4_32bits/RpcInternals.h:95-124](), [RpcCore/RpcCore2_64bits/RpcInternals.h:43-74](), [RpcCore/RpcCore2_32bits/RpcInternals.h:50-76]()

## Role in the RPC System

The `RPC_SERVER_T` structure plays a central role in the Windows RPC architecture:

```mermaid
graph TD
    A["Windows RPC Runtime (rpcrt4.dll)"] --> B["RPC_SERVER_T"]
    
    B --> C["Interface Management"]
    B --> D["Endpoint Management"]
    B --> E["Authentication"]
    B --> F["Call Processing"]
    
    C --> G["RPC_INTERFACE_T Instances"]
    D --> H["RPC_ADDRESS_T Instances"]
    E --> I["Security Information"]
    F --> J["Thread Management"]
    F --> K["Statistics Tracking"]
    
    G --> L["Procedure Calls"]
    H --> M["Network Endpoints"]
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122]()

## Usage in RpcView

In the RpcView application, the `RPC_SERVER_T` structure is a primary target for inspection. The tool:

1. Locates `RPC_SERVER_T` instances in target processes
2. Extracts interface and endpoint information from the dictionaries
3. Analyzes RPC server state and statistics
4. Builds relationships between servers, interfaces, and endpoints for display

This process allows RpcView to present a comprehensive view of the RPC environment within a Windows system.

Sources: [RpcCore/CMakeLists.txt:1-34]()

## Version Compatibility

RpcView handles different versions of the `RPC_SERVER_T` structure by:

1. Maintaining multiple definitions of the structure for different Windows versions
2. Using runtime detection to identify the appropriate structure version
3. Applying correct memory offsets based on the detected Windows version

```mermaid
flowchart TD
    A["RpcView Process Inspection"] --> B["Detect Windows Version"]
    B --> C{"Select Appropriate\nStructure Definition"}
    
    C --> D["Windows 7 32-bit\nRPC_SERVER_T"]
    C --> E["Windows 7 64-bit\nRPC_SERVER_T"]
    C --> F["Windows 10 32-bit\nRPC_SERVER_T"]
    C --> G["Windows 10 64-bit\nRPC_SERVER_T"]
    
    D & E & F & G --> H["Read RPC_SERVER_T\nFrom Target Process"]
    H --> I["Extract Interfaces"]
    H --> J["Extract Endpoints"]
    H --> K["Analyze Server State"]
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:7-77](), [RpcCore/RpcCore4_32bits/RpcInternals.h:7-77]()

## Related Structures

The `RPC_SERVER_T` structure is closely related to several other key structures:

1. `RPC_INTERFACE_T` - Represents an RPC interface exposed by the server
2. `RPC_ADDRESS_T` - Represents an RPC endpoint where the server listens
3. `SIMPLE_DICT_T` - Dictionary structure used to store collections of objects
4. `LIST_ENTRY_T` - Double-linked list entry for list management

For more detailed information about these structures, see [RPC_INTERFACE_T Structure](#3.2) and [RPC_ADDRESS_T Structure](#3.3).

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-181]()

---

# Page: RPC_INTERFACE_T Structure

# RPC_INTERFACE_T Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/CMakeLists.txt](RpcCore/CMakeLists.txt)
- [RpcCore/RpcCore2_32bits/RpcInternals.h](RpcCore/RpcCore2_32bits/RpcInternals.h)
- [RpcCore/RpcCore2_64bits/RpcInternals.h](RpcCore/RpcCore2_64bits/RpcInternals.h)
- [RpcCore/RpcCore4_32bits/RpcInternals.h](RpcCore/RpcCore4_32bits/RpcInternals.h)
- [RpcCore/RpcCore4_64bits/RpcInternals.h](RpcCore/RpcCore4_64bits/RpcInternals.h)

</details>



## Overview

The `RPC_INTERFACE_T` structure is a fundamental data structure in RpcView that represents an RPC interface within the Windows RPC runtime. This structure contains information about interface registration, syntax, UUIDs, callbacks, and security settings. It serves as a bridge between an RPC server and the procedures it exposes.

For information about the parent RPC server structure, see [RPC_SERVER_T Structure](#3.1). For information about RPC endpoints, see [RPC_ADDRESS_T Structure](#3.3).

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156](), [RpcCore/RpcCore4_32bits/RpcInternals.h:126-154]()

## Structure Definition

The `RPC_INTERFACE_T` structure is defined slightly differently across various Windows versions and architectures, but maintains the same core purpose and main components. The following shows the general structure for Windows 10/11 64-bit systems:

```mermaid
classDiagram
    class "RPC_INTERFACE_T" {
        +PRPC_SERVER_T pRpcServer
        +ULONG Flags
        +MUTEX_T Mutex
        +ULONG EpMapperFlags
        +RPC_MGR_EPV* pMgrEpv
        +RPC_IF_CALLBACK_FN* IfCallbackFn
        +RPC_SERVER_INTERFACE_T RpcServerInterface
        +PMIDL_SYNTAX_INFO pSyntaxInfo
        +VOID* pTransfertSyntaxes
        +ULONG TransfertSyntaxesCount
        +ULONG NbTypeManager
        +ULONG MaxRpcSize
        +UUID_VECTOR* pUuidVector
        +SIMPLE_DICT_T RpcInterfaceManagerDict
        +UCHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
        +ULONG IsCallSizeLimitReached
        +ULONG currentNullManagerCalls
        +ULONG SecurityCallbackInProgress
        +ULONG SecurityCacheEntry
        +SIMPLE_DICT_T FwEpDict
        +struct RPCP_INTERFACE_GROUP* pRpcpInterfaceGroup
    }
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156]()

## Key Components

### Core Fields and Their Purpose

| Field | Type | Purpose |
|-------|------|---------|
| `pRpcServer` | `PRPC_SERVER_T` | Points to the RPC server that hosts this interface |
| `Flags` | `ULONG` | Contains various flags that control interface behavior |
| `Mutex` | `MUTEX_T` | Synchronization object for thread-safe access to the interface |
| `EpMapperFlags` | `ULONG` | Flags used by the endpoint mapper |
| `pMgrEpv` | `RPC_MGR_EPV PTR_T` | Manager EPV (Entry Point Vector) for this interface |
| `IfCallbackFn` | `RPC_IF_CALLBACK_FN PTR_T` | Callback function for interface events |
| `RpcServerInterface` | `RPC_SERVER_INTERFACE_T` | Contains core interface definition data |
| `pSyntaxInfo` | `PMIDL_SYNTAX_INFO` | Points to syntax information for this interface |
| `pUuidVector` | `UUID_VECTOR PTR_T` | Vector of UUIDs associated with this interface |
| `Annotation` | `UCHAR[MAX_RPC_INTERFACE_ANNOTATION]` | Human-readable description of the interface |

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156](), [RpcCore/RpcCore4_32bits/RpcInternals.h:126-154]()

### Dictionaries and Management

The `RPC_INTERFACE_T` structure contains two dictionary structures that organize related objects:

1. `RpcInterfaceManagerDict` - A simple dictionary that manages interface managers
2. `FwEpDict` - A simple dictionary used for firewall endpoint management

These dictionaries use the `SIMPLE_DICT_T` type, which is a custom dictionary implementation for the RPC runtime.

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:142-143](), [RpcCore/RpcCore4_64bits/RpcInternals.h:153]()

### Version-Specific Variations

The structure definition varies between Windows versions and architectures:

| Windows Version | Architecture | Key Differences |
|-----------------|--------------|-----------------|
| Windows 10/11   | 64-bit       | More security-related fields, larger security cache entries array |
| Windows 10/11   | 32-bit       | Different field ordering, separate `IfSecurityCallback` and `IfCallbackFn` fields |
| Windows 7 SP1   | 64/32-bit    | Simpler security management, lacks syntax info pointer |

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156](), [RpcCore/RpcCore4_32bits/RpcInternals.h:126-154](), [RpcCore/RpcCore2_64bits/RpcInternals.h:77-105](), [RpcCore/RpcCore2_32bits/RpcInternals.h:78-104]()

## Structure Relationships

### Relationship with Other Core RPC Structures

```mermaid
graph TD
    subgraph "RPC Runtime Structures"
        A["RPC_SERVER_T"] -->|"contains via InterfaceDict"| B["RPC_INTERFACE_T"]
        B -->|"references via pRpcServer"| A
        A -->|"contains via AddressDict"| C["RPC_ADDRESS_T"]
        B -->|"contains"| D["RPC_SERVER_INTERFACE_T"]
        B -->|"references"| E["MIDL_SYNTAX_INFO"]
        B -->|"references"| F["UUID_VECTOR"]
    end
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:87-122](), [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156](), [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181]()

### Internal Data Structure Organization

```mermaid
classDiagram
    class "RPC_SERVER_T" {
        +SIMPLE_DICT_T InterfaceDict
        +SIMPLE_DICT_T AddressDict
        +SIMPLE_DICT_T AuthenInfoDict
    }
    
    class "RPC_INTERFACE_T" {
        +PRPC_SERVER_T pRpcServer
        +RPC_SERVER_INTERFACE_T RpcServerInterface
        +SIMPLE_DICT_T RpcInterfaceManagerDict
        +SIMPLE_DICT_T FwEpDict
    }
    
    class "RPC_SERVER_INTERFACE_T" {
        +RPC_DISPATCH_TABLE DispatchTable
        +UUID InterfaceId
        +UUID TransferSyntax
    }
    
    class "SIMPLE_DICT_T" {
        +ULONG Magic
        +ULONG NumberOfEntries
        +ULONG NumberOfAllocatedEntries
        +VOID* EntryArray
    }
    
    "RPC_SERVER_T" --> "RPC_INTERFACE_T" : contains
    "RPC_INTERFACE_T" --> "RPC_SERVER_INTERFACE_T" : contains
    "RPC_INTERFACE_T" --> "SIMPLE_DICT_T" : has two instances
    "RPC_SERVER_T" --> "SIMPLE_DICT_T" : has three instances
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:87-122](), [RpcCore/RpcCore4_64bits/RpcInternals.h:124-156]()

## Usage in RpcView

The `RPC_INTERFACE_T` structure is central to RpcView's functionality for several key operations:

### Interface Enumeration and Analysis

RpcView uses the `RPC_INTERFACE_T` structure to enumerate RPC interfaces in processes. It:

1. Locates the RPC runtime in a target process
2. Accesses the `RPC_SERVER_T` structure for each RPC server
3. Traverses the `InterfaceDict` in each server to find all registered interfaces
4. Reads the `RPC_INTERFACE_T` fields to gather information about each interface

### Interface Details Extraction

From the `RPC_INTERFACE_T` structure, RpcView extracts:

- Interface UUID (from `RpcServerInterface.InterfaceId`)
- Transfer syntax (from `RpcServerInterface.TransferSyntax`)
- Version information (from `RpcServerInterface.InterfaceId.VersMajor` and `VerMinor`)
- Procedure count (from `RpcServerInterface.DispatchTable.DispatchTableCount`)
- Annotation/description (from `Annotation` field)

### Decompilation Support

The structure provides critical data needed for decompilation:

- The syntax information pointer (`pSyntaxInfo`) provides type marshaling data
- The UUID information helps identify the interface for proper decompilation
- The procedure count and dispatching information help determine the number of methods to decompile

## Security Considerations

The `RPC_INTERFACE_T` structure contains several security-related fields:

- `SecurityCallbackInProgress` - Indicates if a security callback is currently being processed
- `SecurityCacheEntry` - Caches security validation results
- `__SecurityCacheEntries` - Array of security cache entries for optimization

These fields help manage the security context of RPC calls and optimize security checks for repeated calls.

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:149-152]()

## Compatibility Considerations

Due to differences in the `RPC_INTERFACE_T` structure across Windows versions, RpcView implements version-specific handling. The RpcCore component dynamically selects the appropriate structure definition based on the detected Windows version, ensuring compatibility across:

- Windows 7 SP1 (versions 6.1.7600-6.1.7601)
- Windows 10 and 11 (versions 10.0.10240-10.0.22000)
- Both 32-bit and 64-bit architectures, including WOW64 scenarios

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:7-76](), [RpcCore/CMakeLists.txt:1-34]()

---

# Page: RPC_ADDRESS_T Structure

# RPC_ADDRESS_T Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/CMakeLists.txt](RpcCore/CMakeLists.txt)
- [RpcCore/RpcCore2_32bits/RpcInternals.h](RpcCore/RpcCore2_32bits/RpcInternals.h)
- [RpcCore/RpcCore2_64bits/RpcInternals.h](RpcCore/RpcCore2_64bits/RpcInternals.h)
- [RpcCore/RpcCore4_32bits/RpcInternals.h](RpcCore/RpcCore4_32bits/RpcInternals.h)
- [RpcCore/RpcCore4_64bits/RpcInternals.h](RpcCore/RpcCore4_64bits/RpcInternals.h)

</details>



## Overview

The `RPC_ADDRESS_T` structure represents an RPC endpoint address in the Windows RPC runtime. It is one of the core data structures that RpcView extracts from memory to analyze RPC server configurations. This structure contains information about how an endpoint can be reached, including protocol and address details, endpoint type, and runtime state.

For information about other core RPC structures, see [RPC_SERVER_T Structure](#3.1) and [RPC_INTERFACE_T Structure](#3.2).

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181](), [RpcCore/RpcCore4_32bits/RpcInternals.h:160-179]()

## Structure Definition

The `RPC_ADDRESS_T` structure is defined in various RPC core modules with slight differences depending on the Windows version and architecture. Below is a table showing the common fields across all versions:

| Field | Type | Description |
|-------|------|-------------|
| pVtable | VOID PTR_T | Pointer to virtual function table |
| Magic | ULONG | Magic number identifier |
| TypeOfAddress | ULONG | Type of the RPC address (DG, LRPC, OSF) |
| ReferenceCounter | ULONG | Reference counter for this address |
| Name | WCHAR PTR_T | Name of the endpoint |
| Protocole | WCHAR PTR_T | Protocol used (e.g., ncalrpc, ncacn_ip_tcp) |
| Address | WCHAR PTR_T | Address string |
| bNamed | ULONG/BOOL | Flag indicating if the endpoint is named |
| EpAddAddressFlag | ULONG | Flag related to endpoint mapper |
| __LRPCSassociationSimpleDict | SIMPLE_DICT_T | Dictionary for LRPC associations |
| NbActiveCalls | ULONG | Number of active calls on this endpoint |
| Mutex | MUTEX_T | Mutex for thread synchronization |

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181](), [RpcCore/RpcCore2_64bits/RpcInternals.h:108-126]()

## Address Types

The RPC runtime defines several address types that determine how endpoints communicate:

```c
#define RPC_ADDRESS_TYPE_DG    0x400000  // Datagram
#define RPC_ADDRESS_TYPE_LRPC  0x800000  // Local RPC
#define RPC_ADDRESS_TYPE_OSF   0x800     // OSF format (typically TCP/IP)
```

These constants are used in the `TypeOfAddress` field to determine the communication method:

- **Datagram (DG)**: Uses connectionless protocols like UDP
- **Local RPC (LRPC)**: Optimized interprocess communication on the same machine
- **OSF**: Connection-oriented protocols like TCP/IP, named pipes, etc.

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:158-160](), [RpcCore/RpcCore4_32bits/RpcInternals.h:156-158](), [RpcCore/RpcCore2_64bits/RpcInternals.h:37-39](), [RpcCore/RpcCore2_32bits/RpcInternals.h:45-47]()

## Structure in Memory

### Structure Layout for Windows 10/11 (64-bit)

```mermaid
classDiagram
    class RPC_ADDRESS_T {
        +VOID* pVtable
        +ULONG Magic
        +ULONG TypeOfAddress
        +ULONG ReferenceCounter
        +ULONG Unk1[3]
        +WCHAR* Name
        +WCHAR* Protocole
        +WCHAR* Address
        +ULONG bNamed
        +ULONG EpAddAddressFlag
        +SIMPLE_DICT_T __LRPCSassociationSimpleDict
        +ULONG __Field_68
        +ULONG Unk3
        +ULONG NbActiveCalls
        +ULONG __Field_74
        +ULONG Unk4[6]
        +ULONG __Field_90
        +MUTEX_T Mutex
    }
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181]()

### Structure Layout for Windows 7 SP1 (32-bit)

```mermaid
classDiagram
    class RPC_ADDRESS_T {
        +VOID** pVTable
        +ULONG Magic
        +ULONG TypeOfAddress
        +ULONG ReferenceCounter
        +ULONG unk1
        +WCHAR* Name
        +WCHAR* Protocole
        +WCHAR* Address
        +ULONG bNamed
        +ULONG EpAddAddressFlag
        +SIMPLE_DICT_T __LRPCSassociationDict
        +ULONG unk3[2]
        +ULONG NbActiveCalls
        +ULONG unk4[4]
        +MUTEX_T Mutex
    }
```

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:106-122]()

## Field Descriptions

- **pVtable**: Virtual function table pointer, contains function pointers for operations on the address
- **Magic**: Magic number used for validation
- **TypeOfAddress**: Indicates the address type (DG, LRPC, OSF) using the defined constants
- **ReferenceCounter**: Number of references to this address structure
- **Name**: Unicode string for the endpoint name
- **Protocole**: Unicode string indicating the protocol (like "ncalrpc", "ncacn_ip_tcp")
- **Address**: Unicode string containing the address details
- **bNamed**: Flag indicating if this is a named endpoint
- **EpAddAddressFlag**: Flag related to endpoint mapper registration
- **__LRPCSassociationSimpleDict**: Dictionary for tracking LRPC connections
- **NbActiveCalls**: Counter tracking the number of active calls on this endpoint
- **Mutex**: Mutex for synchronizing access to this structure

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181](), [RpcCore/RpcCore4_32bits/RpcInternals.h:160-179]()

## Relationship with Other RPC Structures

The following diagram illustrates how `RPC_ADDRESS_T` relates to other core RPC structures:

```mermaid
graph TD
    subgraph "RPC Server Structure"
        A["RPC_SERVER_T"] -->|"AddressDict"| B["RPC_ADDRESS_T"]
        A -->|"InterfaceDict"| C["RPC_INTERFACE_T"]
        C -->|"pRpcServer"| A
    end

    subgraph "RPC Address Fields"
        B -->|"TypeOfAddress"| D["Address Type (DG/LRPC/OSF)"]
        B -->|"Protocole"| E["Protocol String"]
        B -->|"Address"| F["Address String"]
        B -->|"NbActiveCalls"| G["Active Calls Counter"]
        B -->|"Mutex"| H["Thread Synchronization"]
    end
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122, 162-181](), [RpcCore/RpcCore4_32bits/RpcInternals.h:95-124, 160-179]()

## Memory Structure Detail

The following diagram shows a detailed view of how an RPC address is organized in memory:

```mermaid
classDiagram
    class RPC_SERVER_T {
        +SIMPLE_DICT_T AddressDict
        +SIMPLE_DICT_T InterfaceDict
        +SIMPLE_DICT_T AuthenInfoDict
        +Other fields...
    }
    
    class SIMPLE_DICT_T {
        +ULONG Count
        +ULONG_PTR pArray
    }
    
    class RPC_ADDRESS_T {
        +VOID* pVtable
        +ULONG TypeOfAddress
        +ULONG ReferenceCounter
        +WCHAR* Name
        +WCHAR* Protocole
        +WCHAR* Address
        +ULONG bNamed
        +ULONG NbActiveCalls
        +MUTEX_T Mutex
    }
    
    RPC_SERVER_T "1" --> "1" SIMPLE_DICT_T : contains
    SIMPLE_DICT_T "1" --> "*" RPC_ADDRESS_T : stores
```

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:88-122, 162-181]()

## Protocol and Address Types

The Windows RPC runtime supports various protocol and address combinations. Here's a summary of common combinations:

| Protocol | Address Type | Description |
|----------|--------------|-------------|
| ncalrpc | LRPC | Local RPC - optimized for same-machine communication |
| ncacn_ip_tcp | OSF | TCP/IP connection-oriented communication |
| ncadg_ip_udp | DG | UDP datagram-based communication |
| ncacn_np | OSF | Named pipes communication |
| ncacn_http | OSF | HTTP-based RPC communication |

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:158-160](), [RpcCore/RpcCore4_32bits/RpcInternals.h:156-158]()

## Usage in RpcView

In RpcView, the `RPC_ADDRESS_T` structure is primarily used to:

1. Enumerate and display endpoints for a given RPC server
2. Show protocol and address information in the Endpoints widget
3. Track active calls on each endpoint
4. Determine the communication method used by each endpoint

The structure is extracted directly from process memory by RpcCore to provide a live view of the endpoint configuration.

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:162-181](), [RpcCore/RpcCore4_32bits/RpcInternals.h:160-179]()

## Architectural Differences

The structure definition varies slightly between different Windows versions and architectures:

- **64-bit vs 32-bit**: Pointer sizes and alignment differ
- **Windows 7 vs Windows 10/11**: Some field names and arrangement differ

In the WOW64 environment (32-bit process on 64-bit Windows), special handling is required for pointer types, which is addressed by:

```c
#define PTR_T *__ptr32  // For WOW64
```

This ensures proper pointer handling when extracting RPC structures from WOW64 processes.

Sources: [RpcCore/RpcCore4_32bits/RpcInternals.h:82-83](), [RpcCore/RpcCore2_32bits/RpcInternals.h:32-34]()

---

# Page: RpcCore

# RpcCore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCommon/Misc.c](RpcCommon/Misc.c)
- [RpcCommon/Misc.h](RpcCommon/Misc.h)
- [RpcCore/RpcCore.c](RpcCore/RpcCore.c)
- [RpcCore/RpcCore.h](RpcCore/RpcCore.h)
- [RpcView/InitViewsVisitor.cpp](RpcView/InitViewsVisitor.cpp)
- [RpcView/RpcCoreManager.c](RpcView/RpcCoreManager.c)

</details>



RpcCore is the central component of RpcView that provides functionality for inspecting and analyzing Remote Procedure Call (RPC) interfaces in Windows processes. Unlike tools that use the official Windows RPC APIs, RpcCore directly reads process memory to access internal RPC structures, allowing it to reveal information not exposed through public interfaces. For more information about how this component is managed across different architectures, see [RpcCoreManager](#4.2).

## Purpose and Functionality

RpcCore serves as the engine that powers RpcView's ability to:

1. Extract RPC server, interface, endpoint, and authentication information from running processes
2. Enumerate registered RPC interfaces within processes
3. Identify protocol sequences and endpoint mappings
4. Gather information about procedures exposed by RPC interfaces
5. Access the internal structures of the Windows RPC runtime (rpcrt4.dll)

The component is designed with version awareness to handle different Windows versions and provides separate implementations for native (64-bit) and WOW64 (32-bit) processes.

Sources: [RpcCore/RpcCore.h:1-212](), [RpcCore/RpcCore.c:1-86]()

## Architecture

RpcCore follows a two-layer architecture:

1. **Public Interface Layer**: Defined by the `RpcCore_T` structure, this layer provides the standardized API for accessing RPC information.
2. **Implementation Layer**: Handles the low-level memory access and structure parsing for specific Windows versions.

### System Context Diagram

The following diagram shows how RpcCore fits into the overall RpcView system:

```mermaid
flowchart TD
    subgraph "RpcView Application"
        G["GUI Layer"]
        R["RpcCoreManager"]
    end
    
    subgraph "RpcCore Components"
        N["Native RpcCore\n(64-bit processes)"]
        W["WOW64 RpcCore\n(32-bit processes)"]
    end
    
    subgraph "Target Processes"
        P1["Process 1\nrpcrt4.dll"]
        P2["Process 2\nrpcrt4.dll"]
        P3["Process 3\nrpcrt4.dll"]
    end
    
    G -- "RPC Queries" --> R
    R -- "64-bit queries" --> N
    R -- "32-bit queries" --> W
    N -- "Memory Reading" --> P1
    N -- "Memory Reading" --> P2
    W -- "Memory Reading" --> P3
```

Sources: [RpcCore/RpcCore.c:72-86](), [RpcView/RpcCoreManager.c:6-42]()

### Core Data Structures

RpcCore exposes several key data structures that represent RPC entities:

```mermaid
classDiagram
    class "RpcCore_T" {
        +UINT64* RuntimeVersion
        +BOOL bWow64Helper
        +BOOL bForceLoading
        +RpcCoreInitFn_T RpcCoreInitFn
        +RpcCoreUninitFn_T RpcCoreUninitFn
        +RpcCoreGetProcessInfoFn_T RpcCoreGetProcessInfoFn
        +RpcCoreGetInterfaceInfoFn_T RpcCoreGetInterfaceInfoFn
        +RpcCoreEnumProcessInterfacesFn_T RpcCoreEnumProcessInterfacesFn
        +RpcCoreEnumProcessEndpointsFn_T RpcCoreEnumProcessEndpointsFn
        +RpcCoreEnumProcessAuthInfoFn_T RpcCoreEnumProcessAuthInfoFn
    }
    
    class "RpcProcessInfo_T" {
        +DWORD Pid
        +DWORD ParentPid
        +WCHAR Name[MAX_PATH]
        +WCHAR Path[MAX_PATH]
        +RpcProcessType_T RpcProcessType
        +BOOL bIsServer
        +BOOL bIsListening
        +UINT InterfacesCount
        +UINT EndpointsCount
        +DWORD InCalls
        +DWORD OutCalls
    }
    
    class "RpcInterfaceInfo_T" {
        +DWORD Pid
        +RPC_IF_ID If
        +IfType_T IfType
        +WCHAR Name[MAX_PATH]
        +WCHAR Location[MAX_PATH]
        +BOOL bIsRegistered
        +UCHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
        +UINT NumberOfProcedures
        +TypeOfStub_T TypeOfStub
    }
    
    class "RpcEndpointInfo_T" {
        +WCHAR* pName
        +WCHAR* pProtocole
    }
    
    class "RpcAuthInfo_T" {
        +ULONG Capabilities
        +ULONG Version
        +WCHAR PrincipalName[MAX_PATH]
        +ULONG AuthSvc
        +WCHAR Name[MAX_PATH]
    }
    
    "RpcCore_T" --> "RpcProcessInfo_T" : Returns
    "RpcCore_T" --> "RpcInterfaceInfo_T" : Returns
    "RpcCore_T" --> "RpcEndpointInfo_T" : Returns
    "RpcCore_T" --> "RpcAuthInfo_T" : Returns
```

Sources: [RpcCore/RpcCore.h:24-166]()

## Internal Implementation

Internally, RpcCore maps directly to Windows' internal RPC data structures by reading process memory. The core structures it accesses include:

```mermaid
classDiagram
    class "RpcCoreInternalCtxt_T" {
        +VOID* pGlobalRpcServer
        +UINT64 ModuleVersion
    }
    
    class "RPC_SERVER_T" {
        +MUTEX_T Mutex
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +ULONG MaxCalls
        +SIMPLE_DICT_T AddressDict
        +SIMPLE_DICT_T InterfaceDict
        +SIMPLE_DICT_T AuthenInfoDict
        +ULONG InCalls
        +ULONG OutCalls
    }
    
    class "RPC_INTERFACE_T" {
        +RPC_SERVER_T* pRpcServer
        +ULONG Flags
        +RPC_SERVER_INTERFACE_T RpcServerInterface
        +SIMPLE_DICT_T RpcInterfaceManagerDict
        +CHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
    }
    
    class "RPC_ADDRESS_T" {
        +ULONG TypeOfAddress
        +WCHAR* Name
        +WCHAR* Protocole
        +BOOL bNamed
        +ULONG NbActiveCalls
    }
    
    "RpcCoreInternalCtxt_T" --> "RPC_SERVER_T" : Points to
    "RPC_SERVER_T" --> "RPC_INTERFACE_T" : Contains via InterfaceDict
    "RPC_SERVER_T" --> "RPC_ADDRESS_T" : Contains via AddressDict
    "RPC_INTERFACE_T" --> "RPC_SERVER_T" : References
```

Sources: [RpcCore/RpcCore.c:32-42]()

### Locating the Global RPC Server

A critical part of RpcCore's functionality is locating the global RPC server in a target process's memory. This is done by scanning the data section of rpcrt4.dll:

```mermaid
flowchart TD
    A["GetRpcServerAddressInProcess()"] --> B["Open Process"]
    B --> C["Enumerate Process Modules"]
    C --> D["Find rpcrt4.dll"]
    D --> E["Get .data Section"]
    E --> F["Scan for RPC Server Pointers"]
    F --> G["Read Potential RPC_SERVER_T"]
    G --> H["Verify via Interface Dictionary"]
    H --> I{"Valid Server?"}
    I -->|"Yes"| J["Store Server Pointer"]
    I -->|"No"| K["Continue Scan"]
    K --> F
    J --> L["Return Success"]
```

Sources: [RpcCore/RpcCore.c:210-269]()

## Key Functions

RpcCore provides several key API functions for retrieving RPC information:

### Initialization

The `RpcCoreInit` function initializes the RpcCore module, verifying compatibility with the current Windows version:

```mermaid
flowchart TD
    A["RpcCoreInit()"] --> B["Get System Directory"]
    B --> C["Locate rpcrt4.dll"]
    C --> D["Get Module Version"]
    D --> E{"Version Supported?"}
    E -->|"Yes"| F["Initialize COM"]
    F --> G["Create Internal Context"]
    G --> H["Set DEBUG Privilege"]
    H --> I["Return Context"]
    E -->|"No"| J["Return NULL"]
```

Sources: [RpcCore/RpcCore.c:274-321]()

### Process Information

The `RpcCoreGetProcessInfo` function retrieves RPC-related information for a specific process:

```mermaid
flowchart TD
    A["RpcCoreGetProcessInfo()"] --> B["Create RpcProcessInfo Structure"]
    B --> C["Fill Basic Process Info"]
    C --> D{"Request RPC Info?"}
    D -->|"No"| H["Return Process Info"]
    D -->|"Yes"| E["Find Global RPC Server"]
    E --> F["Read RPC_SERVER_T"]
    F --> G["Fill RPC-specific Fields"]
    G --> H
```

Sources: [RpcCore/RpcCore.c:387-465]()

### Interface Enumeration

The `RpcCoreEnumProcessInterfaces` function enumerates all RPC interfaces in a process:

```mermaid
flowchart TD
    A["RpcCoreEnumProcessInterfaces()"] --> B["Open Process"]
    B --> C["Get Global RPC Server"]
    C --> D["Read Interface Dictionary"]
    D --> E["For Each Interface"]
    E --> F["Get Interface Information"]
    F --> G["Call User Callback"]
    G --> H{"Continue?"}
    H -->|"Yes"| E
    H -->|"No"| I["Return Success"]
```

Sources: [RpcCore/RpcCore.c:854-899]()

### Endpoint Enumeration

The `RpcCoreEnumProcessEndpoints` function enumerates all RPC endpoints in a process:

```mermaid
flowchart TD
    A["RpcCoreEnumProcessEndpoints()"] --> B["Open Process"]
    B --> C["Get Global RPC Server"]
    C --> D["Read Address Dictionary"]
    D --> E["For Each Address"]
    E --> F["Read RPC_ADDRESS_T"]
    F --> G["Read Protocol and Name"]
    G --> H["Call User Callback"]
    H --> I{"Continue?"}
    I -->|"Yes"| E
    I -->|"No"| J["Return Success"]
```

Sources: [RpcCore/RpcCore.c:903-951]()

### Interface Information

The `RpcCoreGetInterfaceInfo` function retrieves detailed information about a specific interface:

```mermaid
flowchart TD
    A["RpcCoreGetInterfaceInfo()"] --> B["Open Process"]
    B --> C["Find Interface Pointer"]
    C --> D["Get Interface Information"]
    D --> E["Return Interface Info"]
```

Sources: [RpcCore/RpcCore.c:817-835]()

## Memory Reading and Dictionary Traversal

RpcCore uses a key helper function `EnumSimpleDict` to traverse the dictionaries inside the RPC server structure:

```mermaid
flowchart TD
    A["EnumSimpleDict()"] --> B["Check Dictionary Size"]
    B --> C["Allocate Array Memory"]
    C --> D["Read Array from Process Memory"]
    D --> E["For Each Entry"]
    E --> F["Call Callback with Entry"]
    F --> G{"Continue?"}
    G -->|"Yes"| E
    G -->|"No"| H["Return Success"]
```

Sources: [RpcCore/RpcCore.c:97-127]()

## Process Handling

RpcCore includes specialized process handling capabilities to access memory in processes where standard APIs might fail:

```mermaid
flowchart TD
    A["ProcexpOpenProcess()"] --> B["Try Standard OpenProcess()"]
    B --> C{"Success?"}
    C -->|"Yes"| D["Return Handle"]
    C -->|"No"| E["Try PROCEXP152 Device"]
    E --> F["DeviceIoControl IOCTL_OPEN_PROCESS"]
    F --> G["Return Handle"]
```

Sources: [RpcCommon/Misc.c:25-61]()

## Integration with RpcView

RpcCore is integrated with the RpcView application through the RpcCoreManager and various visitor classes:

```mermaid
flowchart TD
    A["RpcView Application"] --> B["RpcCoreManager"]
    B --> C["Native RpcCore"]
    B --> D["WOW64 RpcCore"]
    A --> E["InitViewsVisitor"]
    E --> F["ProcessWidget"]
    E --> G["InterfacesWidget"]
    E --> H["EndpointsWidget"]
    F -.-> |"RpcCoreGetProcessInfo()"| B
    G -.-> |"RpcCoreEnumProcessInterfaces()"| B
    H -.-> |"RpcCoreEnumProcessEndpoints()"| B
```

Sources: [RpcView/RpcCoreManager.c:1-298](), [RpcView/InitViewsVisitor.cpp:1-185]()

## Error Handling and Resource Management

RpcCore includes careful error handling throughout its codebase:

1. All memory allocations are checked for failure
2. Each function attempts to clean up resources even on error paths
3. Process handles are always closed when operations complete
4. NULL checks prevent dereferencing invalid pointers

The module also handles memory freeing through dedicated functions:
- `RpcCoreFreeProcessInfo`
- `RpcCoreFreeInterfaceInfo`

Sources: [RpcCore/RpcCore.c:469-473](), [RpcCore/RpcCore.c:839-850]()

## Version Compatibility

RpcCore is designed to work with specific Windows versions by identifying their RPC runtime versions. It maintains compatibility information in the `RPC_CORE_RUNTIME_VERSION` array and checks the installed rpcrt4.dll version against this array during initialization.

If an unsupported version is detected, RpcCore fails initialization, providing a clear error message to the user.

Sources: [RpcCore/RpcCore.c:274-305]()

## Summary

RpcCore serves as the foundation of RpcView's RPC analysis capabilities by directly accessing and interpreting the internal Windows RPC runtime structures. Through careful memory reading and structure traversal, it extracts detailed information about RPC servers, interfaces, and endpoints that would otherwise be inaccessible. Its version-aware design ensures compatibility across different Windows versions, while its architecture supports both 32-bit and 64-bit processes.

The module provides a comprehensive API for retrieving and analyzing RPC information, enabling RpcView to present a detailed view of the RPC environment on a Windows system. Understanding RpcCore is essential for extending or modifying RpcView's RPC analysis capabilities.

---

# Page: Process Inspection

# Process Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCommon/Misc.c](RpcCommon/Misc.c)
- [RpcCommon/Misc.h](RpcCommon/Misc.h)
- [RpcCore/RpcCore.c](RpcCore/RpcCore.c)

</details>



Process Inspection is a core component of RpcView that enables the examination of Windows processes to retrieve RPC-related information. This includes extracting process metadata, identifying RPC interfaces, enumerating endpoints, and gathering authentication information from running processes.

For information about how Process Inspection is managed across different architectures, see [RpcCoreManager](#4.2).

## Overview

The Process Inspection functionality in RpcView is responsible for:

1. Retrieving general process information (name, path, user, etc.)
2. Determining if a process hosts RPC servers
3. Identifying the process RPC type (pure RPC, DCOM, or hybrid)
4. Enumerating RPC interfaces within a process
5. Enumerating RPC endpoints within a process
6. Collecting RPC authentication information

## Process Inspection Workflow

The diagram below illustrates the high-level workflow of process inspection in RpcView:

```mermaid
flowchart TD
    A["User selects process"] --> B["RpcCoreGetProcessInfo()"]
    B --> C["Open process handle"]
    C --> D["Retrieve basic process info"]
    D --> E["Read RPC_SERVER_T from memory"]
    E --> F["Calculate RPC statistics"]
    
    G["User requests interfaces"] --> H["RpcCoreEnumProcessInterfaces()"]
    H --> I["Enumerate RPC_INTERFACE_T structures"]
    
    J["User requests endpoints"] --> K["RpcCoreEnumProcessEndpoints()"]
    K --> L["Enumerate RPC_ADDRESS_T structures"]
    
    M["User requests auth info"] --> N["RpcCoreEnumProcessAuthInfo()"]
    N --> O["Enumerate RPC_AUTH_INFO_T structures"]
```

Sources: [RpcCore/RpcCore.c:387-465](), [RpcCore/RpcCore.c:854-898](), [RpcCore/RpcCore.c:903-951](), [RpcCore/RpcCore.c:995-1070]()

## Process Information Retrieval

Process information is retrieved using the `RpcCoreGetProcessInfo` function, which accepts a process ID and returns a populated `RpcProcessInfo_T` structure.

### Key Data Structures

```mermaid
classDiagram
    class RpcProcessInfo_T {
        +DWORD Pid
        +DWORD ParentPid
        +WCHAR Name[MAX_PATH]
        +WCHAR Path[MAX_PATH]
        +WCHAR Description[MAX_PATH]
        +WCHAR User[MAX_PATH]
        +WCHAR CmdLine[MAX_PATH]
        +WCHAR Desktop[MAX_PATH]
        +UINT64 Version
        +BOOL bIsWow64
        +BOOL bIsServer
        +BOOL bIsListening
        +RpcProcessType_T RpcProcessType
        +UINT InterfacesCount
        +UINT EndpointsCount
        +UINT SspCount
        +ULONG InCalls
        +ULONG OutCalls
        +ULONG InPackets
        +ULONG OutPackets
        +ULONG MaxCalls
        +HICON hIcon
    }
    
    class RPC_SERVER_T {
        +MUTEX_T Mutex
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +ULONG MaxCalls
        +SIMPLE_DICT_T AddressDict
        +SIMPLE_DICT_T InterfaceDict
        +SIMPLE_DICT_T AuthenInfoDict
        +ULONG InCalls
        +ULONG OutCalls
        +ULONG InPackets
        +ULONG OutPackets
    }
```

Sources: [RpcCore/RpcCore.c:387-465]()

### Process Information Retrieval Process

1. Open the target process using `ProcexpOpenProcess` (which attempts to use enhanced privileges if standard API fails)
2. Check if the process is running in WOW64 mode (32-bit process on 64-bit Windows)
3. Retrieve basic process information:
   - Process name and path using `GetProcessNameFromPid` and `GetProcessPath`
   - Module version and description using `GetModuleVersion` and `GetModuleDescription`
   - User account using `GetUserAndDomainName`
   - Command line and desktop information using `GetProcessPebInfo`
4. Extract RPC-specific information:
   - Locate the global RPC server structure in the process memory
   - Determine if the process is an RPC server
   - Count the number of interfaces, endpoints, and authentication providers
   - Collect RPC call statistics (incoming/outgoing calls and packets)

| Function | Description |
|----------|-------------|
| `RpcCoreGetProcessInfo` | Retrieves general and RPC-specific information about a process |
| `GetProcessNameFromPid` | Retrieves the process name given its PID |
| `GetProcessPath` | Retrieves the full path of the process executable |
| `GetUserAndDomainName` | Retrieves the user account running the process |
| `GetProcessPebInfo` | Reads the Process Environment Block to get command line and desktop information |

Sources: [RpcCore/RpcCore.c:387-465](), [RpcCommon/Misc.c:271-267](), [RpcCommon/Misc.c:297-310](), [RpcCommon/Misc.c:331-360](), [RpcCommon/Misc.c:232-267]()

## RPC Process Type Determination

RpcView categorizes processes into three types:

| Process Type | Description |
|--------------|-------------|
| `RpcProcessType_RPC` | Process exposes only pure RPC interfaces |
| `RpcProcessType_DCOM` | Process exposes only COM/DCOM interfaces |
| `RpcProcessType_HYBRID` | Process exposes both RPC and DCOM interfaces |

The `GetProcessType` function examines the interfaces exposed by a process to determine its type:

```mermaid
flowchart TD
    A["GetProcessType()"] --> B["Read RPC_SERVER_T struct"]
    B --> C["Read InterfaceDict"]
    C --> D["Loop through interfaces"]
    D --> E{"Is interface DCOM/OLE?"}
    E -->|"Yes"| F{"Current type?"}
    F -->|"Unknown/DCOM"| G["Set type = DCOM"]
    F -->|"RPC"| H["Set type = HYBRID"]
    
    E -->|"No"| I{"Current type?"}
    I -->|"Unknown/RPC"| J["Set type = RPC"]
    I -->|"DCOM"| K["Set type = HYBRID"]
    
    G --> L["Continue loop"]
    H --> M["Exit loop (found HYBRID)"]
    J --> L
    K --> M
    
    M --> N["Return process type"]
    L --> D
    D --> N
```

Sources: [RpcCore/RpcCore.c:335-383]()

## Process Interfaces Enumeration

The `RpcCoreEnumProcessInterfaces` function enumerates all RPC interfaces exposed by a process:

### Interface Enumeration Process

1. Open a handle to the target process
2. Read the global RPC server structure
3. Read the interface dictionary from the RPC server
4. For each interface:
   - Read the `RPC_INTERFACE_T` structure
   - Call `InternalGetInterfaceInfo` to extract detailed information
   - Invoke the callback function provided by the caller with the interface information
   - Continue or stop based on the callback's return value

```mermaid
classDiagram
    class RPC_INTERFACE_T {
        +RPC_SERVER_T* pRpcServer
        +ULONG Flags
        +MUTEX_T Mutex
        +RPC_MGR_EPV* pMgrEpv
        +RPC_IF_CALLBACK_FN* IfCallbackFn
        +RPC_SERVER_INTERFACE_T RpcServerInterface
        +PMIDL_SYNTAX_INFO pSyntaxInfo
        +UUID_VECTOR* pUuidVector
        +SIMPLE_DICT_T RpcInterfaceManagerDict
        +CHAR Annotation[MAX_RPC_INTERFACE_ANNOTATION]
    }
    
    class RpcInterfaceInfo_T {
        +DWORD Pid
        +ULONG Flags
        +RPC_IF_ID If
        +RPC_SYNTAX_IDENTIFIER TransfertSyntax
        +WCHAR Name[RPC_MAX_LENGTH]
        +WCHAR Description[MAX_PATH]
        +BOOL bIsRegistered
        +CHAR Annotation[RPC_MAX_ANNOTATION_SIZE]
        +VOID* pLocationBase
        +WCHAR Location[MAX_PATH]
        +DWORD LocationState
        +DWORD LocationType
        +SIZE_T LocationSize
        +TypeOfStub_T TypeOfStub
        +IfType_T IfType
        +VOID* IfCallbackFn
        +ULONG NumberOfProcedures
        +ULONG* ppProcAddressTable
        +USHORT* pFormatStringOffsetTable
        +UCHAR* pProcFormatString
        +UCHAR* pTypeFormatString
        +USHORT* pExprOffset
        +UCHAR* pExprFormatString
        +void* apfnExprEval
        +NDR_VERSION_T NdrInfo
    }
```

Sources: [RpcCore/RpcCore.c:854-898](), [RpcCore/RpcCore.c:584-813]()

## Process Endpoints Enumeration

The `RpcCoreEnumProcessEndpoints` function enumerates all RPC endpoints registered by a process:

### Endpoint Enumeration Process

1. Open a handle to the target process
2. Read the global RPC server structure
3. Read the address dictionary from the RPC server
4. For each address:
   - Read the `RPC_ADDRESS_T` structure
   - Extract the protocol and endpoint name
   - Invoke the callback function provided by the caller with the endpoint information
   - Continue or stop based on the callback's return value

```mermaid
classDiagram
    class RPC_ADDRESS_T {
        +VOID* pVtable
        +ULONG TypeOfAddress
        +ULONG ReferenceCounter
        +WCHAR* Name
        +WCHAR* Protocole
        +WCHAR* Address
        +BOOL bNamed
        +ULONG NbActiveCalls
        +MUTEX_T Mutex
    }
    
    class RpcEndpointInfo_T {
        +WCHAR* pName
        +WCHAR* pProtocole
    }
```

Sources: [RpcCore/RpcCore.c:903-951]()

## Process Authentication Information Enumeration

The `RpcCoreEnumProcessAuthInfo` function collects authentication providers used by a process:

### Authentication Information Enumeration Process

1. Open the registry key for RPC security services
2. Enumerate security packages using `EnumerateSecurityPackagesW`
3. Open a handle to the target process
4. Read the global RPC server structure
5. Read the authentication information dictionary from the RPC server
6. For each authentication entry:
   - Read the `RPC_AUTH_INFO_T` structure
   - Find the matching security package
   - Retrieve the security provider DLL name from registry
   - Invoke the callback function with the authentication information
   - Continue or stop based on the callback's return value

```mermaid
classDiagram
    class RPC_AUTH_INFO_T {
        +ULONG AuthSvc
        +WCHAR* pPrincipalName
        +VOID* pGetKeyFn
        +VOID* pArg
    }
    
    class RpcAuthInfo_T {
        +ULONG AuthSvc
        +VOID* pGetKeyFn
        +VOID* pArg
        +WCHAR Name[RPC_MAX_LENGTH]
        +WCHAR Comment[RPC_MAX_LENGTH]
        +WCHAR DllName[RPC_MAX_DLL_NAME_SIZE]
        +WCHAR PrincipalName[RPC_MAX_LENGTH]
        +ULONG Capabilities
        +USHORT Version
    }
```

Sources: [RpcCore/RpcCore.c:995-1070]()

## Locating the RPC Server Structure

A crucial part of process inspection is locating the global RPC server structure in the target process's memory. This is done by the `GetRpcServerAddressInProcess` function:

```mermaid
flowchart TD
    A["GetRpcServerAddressInProcess()"] --> B["Open process handle"]
    B --> C["Enumerate process modules"]
    C --> D["Find RPCRT4.dll"]
    D --> E["Get .data section"]
    E --> F["Search for potential RPC_SERVER_T pointers"]
    F --> G["For each candidate pointer"]
    G --> H["Verify it's a valid RPC_SERVER_T"]
    H --> I{"Is it valid?"}
    I -->|"Yes"| J["Store address and return"]
    I -->|"No"| K["Try next candidate"]
    K --> G
```

Sources: [RpcCore/RpcCore.c:210-269]()

## Memory Reading Helper Functions

RpcView uses several helper functions to safely read memory from other processes:

| Function | Description |
|----------|-------------|
| `EnumSimpleDict` | Enumerates entries in a `SIMPLE_DICT_T` structure in another process |
| `GetModuleDataSection` | Retrieves information about the .data section of a module |
| `GetLocationInfo` | Gets information about a memory location |
| `ProcexpOpenProcess` | Enhanced version of `OpenProcess` with fallback to ProcExp driver |

These functions handle the complexities of reading memory from another process, including dealing with address space differences between 32-bit and 64-bit processes.

Sources: [RpcCore/RpcCore.c:97-127](), [RpcCore/RpcCore.c:131-170](), [RpcCommon/Misc.c:156-204](), [RpcCommon/Misc.c:25-61]()

## Integration with RpcView Architecture

The Process Inspection functionality is a key part of the RpcCore component and integrates with the wider RpcView architecture:

```mermaid
flowchart TD
    A["RpcView GUI"] --> B["RpcCoreManager"]
    B --> C["Native RpcCore"]
    B --> D["WOW64 RpcCore"]
    
    C --> E["Process Inspection"]
    D --> F["Process Inspection"]
    
    E --> G["RpcCoreGetProcessInfo()"]
    E --> H["RpcCoreEnumProcessInterfaces()"]
    E --> I["RpcCoreEnumProcessEndpoints()"]
    E --> J["RpcCoreEnumProcessAuthInfo()"]
    
    F --> K["RpcCoreGetProcessInfo()"]
    F --> L["RpcCoreEnumProcessInterfaces()"]
    F --> M["RpcCoreEnumProcessEndpoints()"]
    F --> N["RpcCoreEnumProcessAuthInfo()"]
    
    G --> O["ProcessWidget_C"]
    G --> P["ProcessInfoWidget_C"]
    H --> Q["InterfacesWidget_C"]
    I --> R["EndpointsWidget_C"]
    
    K --> O
    K --> P
    L --> Q
    M --> R
```

Sources: [RpcCore/RpcCore.c:54-64](), [RpcCore/RpcCore.c:72-86]()

## Summary

The Process Inspection functionality provides the foundation for RpcView's ability to analyze and display RPC information from running processes. By reading memory from other processes, it extracts detailed information about RPC servers, interfaces, endpoints, and authentication providers. 

This information is then used by other components of RpcView, such as the GUI layer, to present a user-friendly view of the RPC environment on a Windows system. The RpcCoreManager (described in [section 4.2](#4.2)) uses these functions to provide a unified interface for both 32-bit and 64-bit processes.

---

# Page: RpcCoreManager

# RpcCoreManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/RpcCore.c](RpcCore/RpcCore.c)
- [RpcCore/RpcCore.h](RpcCore/RpcCore.h)
- [RpcView/InitViewsVisitor.cpp](RpcView/InitViewsVisitor.cpp)
- [RpcView/RpcCoreManager.c](RpcView/RpcCoreManager.c)

</details>



The RpcCoreManager is a central component in the RpcView system that manages multiple RPC core implementations to support inspection of RPC interfaces across different Windows architectures. It serves as a bridge between the GUI layer and the core RPC inspection functionality, enabling seamless analysis of both 32-bit and 64-bit processes.

For information about the general RPC Core functionality that this manager coordinates, see [RpcCore](#4).

## Purpose and Overview

The RpcCoreManager provides several key capabilities:

1. A unified interface for RPC inspection regardless of process architecture
2. Dynamic loading of appropriate RPC core DLLs based on the Windows version
3. Transparent handling of architectural differences between native and WOW64 processes 
4. Operation delegation to the correct RPC core implementation based on process architecture

This component solves the challenge of inspecting RPC interfaces across different Windows architectures by loading and managing specialized RPC core implementations for different process architectures.

### Architecture Overview

The diagram below illustrates how RpcCoreManager fits within the RpcView system architecture:

```mermaid
flowchart TD
    A["RpcView GUI"] --> B["RpcCoreManager"]
    B --> C["Native RpcCore\n(64-bit)"]
    B --> D["WOW64 RpcCore\n(32-bit on 64-bit Windows)"]
    C --> E["64-bit Processes"]
    D --> F["32-bit Processes on 64-bit Windows"]
```

Sources: [RpcView/RpcCoreManager.c:6-13](), [RpcView/RpcCoreManager.c:27-42]()

## Internal Structure

The RpcCoreManager is implemented as a C structure that maintains contexts for both native and WOW64 RPC cores:

```mermaid
classDiagram
    class RpcCoreManager_T {
        void* pNativeCoreCtxt
        RpcCore_T* pNativeCore
        void* pWow64CoreCtxt
        RpcCore_T* pWow64Core
    }
    
    class RpcCore_T {
        UINT64* RuntimeVersion
        BOOL bWow64Helper
        BOOL bForceLoading
        RpcCoreInitFn_T RpcCoreInitFn
        RpcCoreUninitFn_T RpcCoreUninitFn
        RpcCoreGetProcessInfoFn_T RpcCoreGetProcessInfoFn
        RpcCoreFreeProcessInfoFn_T RpcCoreFreeProcessInfoFn
        RpcCoreGetInterfaceInfoFn_T RpcCoreGetInterfaceInfoFn
        RpcCoreFreeInterfaceInfoFn_T RpcCoreFreeInterfaceInfoFn
        RpcCoreEnumProcessInterfacesFn_T RpcCoreEnumProcessInterfacesFn
        RpcCoreEnumProcessEndpointsFn_T RpcCoreEnumProcessEndpointsFn
        RpcCoreEnumProcessAuthInfoFn_T RpcCoreEnumProcessAuthInfoFn
    }
    
    RpcCoreManager_T --> "1" RpcCore_T : pNativeCore
    RpcCoreManager_T --> "1" RpcCore_T : pWow64Core
```

Sources: [RpcView/RpcCoreManager.c:6-13](), [RpcCore/RpcCore.h:192-206]()

## Core Loading Process

The RpcCoreManager dynamically loads appropriate RPC core DLLs during initialization:

```mermaid
sequenceDiagram
    participant App as "RpcView Application"
    participant CM as "RpcCoreManager"
    participant FS as "File System"
    participant NC as "Native Core"
    participant WC as "WOW64 Core"
    
    App->>CM: RpcCoreInit(bForce)
    CM->>CM: Allocate RpcCoreManager_T
    CM->>FS: Find "*.dll" files
    FS-->>CM: DLL list
    loop for each DLL
        CM->>FS: LoadLibraryA(DLL)
        FS-->>CM: DLL handle
        CM->>CM: GetProcAddress(RPC_CORE_EXPORT_SYMBOL)
        CM->>CM: Check if core is compatible
    end
    CM->>NC: Initialize Native Core
    NC-->>CM: Native Core Context
    alt 64-bit system
        CM->>WC: Initialize WOW64 Core
        WC-->>CM: WOW64 Core Context
    end
    CM-->>App: Return RpcCoreManager_T pointer
```

Sources: [RpcView/RpcCoreManager.c:89-122](), [RpcView/RpcCoreManager.c:45-86]()

### Loading Process Details

The `LoadCoreEngine` function handles the core discovery and loading process:

1. It searches the current directory for DLL files
2. Attempts to load each DLL using `LoadLibraryA`
3. Checks if the DLL exports the `RPC_CORE_EXPORT_SYMBOL` 
4. Verifies if the core is compatible with the current Windows version
5. Confirms if the core matches the required architecture (native or WOW64)

If no compatible core is found for the native architecture, RpcView displays an error message and terminates, asking the user to report the issue.

Sources: [RpcView/RpcCoreManager.c:45-86]()

## API Interface

The RpcCoreManager implements a consistent API that matches the underlying RPC core interface but handles the architectural differences transparently.

### Function Summary

| Function | Description | Implementation |
|----------|-------------|----------------|
| `RpcCoreInit` | Initializes the RPC core manager | [RpcView/RpcCoreManager.c:89-122]() |
| `RpcCoreUninit` | Cleans up resources | [RpcView/RpcCoreManager.c:125-139]() |
| `RpcCoreGetProcessInfo` | Gets information about an RPC process | [RpcView/RpcCoreManager.c:142-162]() |
| `RpcCoreFreeProcessInfo` | Frees process information resources | [RpcView/RpcCoreManager.c:165-183]() |
| `RpcCoreGetInterfaceInfo` | Gets information about an RPC interface | [RpcView/RpcCoreManager.c:186-206]() |
| `RpcCoreFreeInterfaceInfo` | Frees interface information resources | [RpcView/RpcCoreManager.c:209-228]() |
| `RpcCoreEnumProcessInterfaces` | Enumerates interfaces in a process | [RpcView/RpcCoreManager.c:231-251]() |
| `RpcCoreEnumProcessEndpoints` | Enumerates endpoints in a process | [RpcView/RpcCoreManager.c:254-274]() |
| `RpcCoreEnumProcessAuthInfo` | Enumerates authentication information | [RpcView/RpcCoreManager.c:277-297]() |

Sources: [RpcView/RpcCoreManager.c:27-42](), [RpcCore/RpcCore.h:181-189]()

## Architecture Selection Logic

The key feature of RpcCoreManager is its ability to select the appropriate RPC core based on the target process architecture:

```mermaid
flowchart TB
    A["Request for Process PID"] --> B{"Is Process WOW64?"}
    B -->|"Yes"| C["Use WOW64 RpcCore"]
    B -->|"No"| D["Use Native RpcCore"]
    C --> E["WOW64 Core Processing"]
    D --> F["Native Core Processing"]
    E --> G["Return Results"]
    F --> G
```

Sources: [RpcView/RpcCoreManager.c:142-162](), [RpcView/RpcCoreManager.c:186-206]()

This selection logic is implemented in each API function. For example, in `RpcCoreGetProcessInfo`:

```c
#ifdef _WIN64
    if (IsProcessWow64(Pid))
    {
        pRpcProcessInfo = pRpcCoreManager->pWow64Core->RpcCoreGetProcessInfoFn(
            pRpcCoreManager->pWow64CoreCtxt, Pid, Ppid, ProcessInfoMask);
    }
    else
#endif
    {
        pRpcProcessInfo = pRpcCoreManager->pNativeCore->RpcCoreGetProcessInfoFn(
            pRpcCoreManager->pNativeCoreCtxt, Pid, Ppid, ProcessInfoMask);
    }
```

Sources: [RpcView/RpcCoreManager.c:150-159]()

## Error Handling

If the RpcCoreManager cannot find a compatible core for the current Windows version, it displays an error message and terminates:

```c
if (!LoadCoreEngine(&pRpcCoreManager->pNativeCore, 
                   &pRpcCoreManager->pNativeCoreCtxt, FALSE, bForce))
{
    const char Caption[] = "Unsupported runtime version";
#ifdef _WIN64
    const char Msg[] = "Please send us a mail to contact@rpcview.org with your "
                     "rpcrt4.dll files (in System32 and SysWOW64 directories)";
#else
    const char Msg[] = "Please send us a mail to contact@rpcview.org with your "
                     "rpcrt4.dll file (in System32 directory)";
#endif
    MessageBoxA(NULL, Msg, Caption, MB_OK);
    ExitProcess(0);
}
```

Sources: [RpcView/RpcCoreManager.c:97-111]()

## Usage in RpcView

The RpcCoreManager is initialized during RpcView startup and used by various components to inspect RPC interfaces:

```mermaid
sequenceDiagram
    participant IV as "InitViewsVisitor_C"
    participant CM as "RpcCoreManager"
    participant PW as "ProcessWidget_C"
    participant IW as "InterfacesWidget_C"
    participant EW as "EndpointsWidget_C"
    
    IV->>CM: RpcCoreInit()
    CM-->>IV: RpcCoreManager Context
    IV->>CM: RpcCoreGetProcessInfo(PID)
    CM-->>IV: Process Information
    IV->>PW: AddProcess(Process Information)
    IV->>CM: RpcCoreEnumProcessInterfaces(PID)
    CM-->>IV: Interface Information
    IV->>IW: AddInterfaces(Interface Information)
    IV->>CM: RpcCoreEnumProcessEndpoints(PID)
    CM-->>IV: Endpoint Information
    IV->>EW: AddEndpoint(PID, Endpoint Information)
```

Sources: [RpcView/InitViewsVisitor.cpp:30-45](), [RpcView/InitViewsVisitor.cpp:70-90](), [RpcView/InitViewsVisitor.cpp:104-123](), [RpcView/InitViewsVisitor.cpp:152-171]()

The `InitViewsVisitor_C` class initializes the RpcCoreManager during startup and uses it to populate the various widgets with RPC information:

```cpp
InitViewsVisitor_C::InitViewsVisitor_C(RpcCore_T* pRpcCore, void** ppRpcCoreCtxt)
{
    this->pRpcCore = pRpcCore;
    this->NbOfInterfaces = 0;
    this->pRpcCoreCtxt = pRpcCore->RpcCoreInitFn(pRpcCore->bForceLoading);
    if (this->pRpcCoreCtxt == NULL) goto End;
    *ppRpcCoreCtxt = this->pRpcCoreCtxt;
    
    EnumCtxt.pInitViewsVisitor = this;
    EnumProcess((EnumProcessCallbackFn_T)&EnumProc, &EnumCtxt);
End:
    ;
}
```

Sources: [RpcView/InitViewsVisitor.cpp:30-45]()

## Conclusion

The RpcCoreManager is a critical component in RpcView that enables cross-architecture RPC inspection by dynamically loading and managing appropriate RPC core implementations. Its design allows for seamless inspection of both native and WOW64 processes, providing a unified interface for all RPC inspection operations.

This architecture allows RpcView to remain flexible and support various Windows versions by loading version-specific RPC core implementations at runtime, rather than hard-coding version-specific details.

---

# Page: RpcView GUI Components

# RpcView GUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcView/MainWindow.cpp](RpcView/MainWindow.cpp)
- [RpcView/MainWindow.h](RpcView/MainWindow.h)

</details>



This document provides a comprehensive overview of the graphical user interface (GUI) components that make up the RpcView application. It explains the organization of widgets, their relationships, and how they interact using the visitor pattern to display and manipulate RPC data. For more information about the overall system architecture, see [System Architecture](#2), and for details about how the visitor pattern is implemented, see [Visitor Pattern](#2.2).

## GUI Component Overview

RpcView's interface is built using Qt framework and follows a dockable widget architecture that allows users to customize their view layout. The application consists of a main window containing several specialized widgets, each focused on displaying different aspects of RPC information.

```mermaid
graph TD
    subgraph "MainWindow_C"
        A["MainWindow_C"] --> B["ProcessWidget_C"]
        A --> C["ProcessInfoWidget_C"]
        A --> D["EndpointsWidget_C"]
        A --> E["InterfacesWidget_C"]
        A --> F["InterfaceInfoWidget_C"]
        A --> G["ProceduresWidget_C"]
        A --> H["DecompilationWidget_C"]
    end
    
    B --> |"selected process"| C
    B --> |"process selection"| D
    D --> |"endpoint selection"| E
    E --> |"interface selection"| G
    E --> |"interface selection"| F
    E --> |"interface selection"| H
```

Sources: [RpcView/MainWindow.h:67-74](), [RpcView/MainWindow.cpp:730-736]()

## Main Window

The `MainWindow_C` class serves as the container for all other widgets and handles menu creation, configuration, and coordination between widgets. It initializes the RPC core, manages refresh timing, and routes communications between widgets using the visitor pattern.

Key responsibilities:
- Initializes and arranges all dockable widgets
- Sets up the menu system and status bar
- Manages view refresh timing
- Handles configuration settings
- Coordinates communication between widgets using visitors

Widget organization in the main window:
- Central widget: Process Widget
- Docked widgets: All other widgets arranged in various dock areas

```mermaid
classDiagram
    class MainWindow_C {
        +pRpcCoreCtxt: void*
        +pRpcCore: RpcCore_T*
        +RefreshSpeedInMs: uint
        +ProcessWidget_C* pProcessWidget
        +ProcessInfoWidget_C* pProcessInfoWidget
        +EndpointsWidget_C* pEndpointsWidget
        +InterfacesWidget_C* pInterfacesWidget
        +InterfaceInfoWidget_C* pInterfaceInfoWidget
        +ProceduresWidget_C* pProceduresWidget
        +DecompilationWidget_C* pDecompilationWidget
        +SendVisitor(ViewVisitor_C&)
        +ProcessSelected(quint32)
        +EndpointSelected(quint32)
        +InterfaceSelected(quint32, RPC_IF_ID*)
        +RefreshViews()
    }
```

Sources: [RpcView/MainWindow.h:22-118](), [RpcView/MainWindow.cpp:713-837]()

## Core Widget Functionality

### Process Widget

The Process Widget (`ProcessWidget_C`) is the central widget that displays a list of all processes containing RPC servers. It serves as the starting point for RPC exploration by allowing users to select processes for further inspection.

When a process is selected:
1. `MainWindow_C::ProcessSelected()` is called
2. A `ProcessSelectedVisitor_C` is created and sent to all widgets
3. Other widgets update to show information related to the selected process

Sources: [RpcView/MainWindow.cpp:76-84](), [RpcView/MainWindow.cpp:740]()

### Endpoints Widget

The Endpoints Widget (`EndpointsWidget_C`) displays RPC endpoints for the selected process. Endpoints represent the network addresses where RPC servers listen for client connections.

When an endpoint is selected:
1. `MainWindow_C::EndpointSelected()` is called
2. An `EndpointSelectedVisitor_C` is created and sent to all widgets
3. Other widgets update to show information related to the selected endpoint

Sources: [RpcView/MainWindow.cpp:64-72](), [RpcView/MainWindow.cpp:746]()

### Interfaces Widget

The Interfaces Widget (`InterfacesWidget_C`) displays RPC interfaces available in the selected process or endpoint. These interfaces define the set of procedures that can be called remotely.

When an interface is selected:
1. `MainWindow_C::InterfaceSelected()` is called
2. An `InterfaceSelectedVisitor_C` is created and sent to all widgets
3. Other widgets update to show information related to the selected interface

Sources: [RpcView/MainWindow.cpp:43-60](), [RpcView/MainWindow.cpp:730]()

### Procedures Widget

The Procedures Widget (`ProceduresWidget_C`) displays the list of procedures available in a selected RPC interface. These are the actual functions that can be called remotely.

Sources: [RpcView/MainWindow.cpp:732](), [RpcView/MainWindow.cpp:748]()

### Decompilation Widget

The Decompilation Widget (`DecompilationWidget_C`) displays decompiled MIDL (Microsoft Interface Definition Language) for the selected interface. When a user requests decompilation of an interface:

1. The decompiler engine is loaded dynamically
2. The interface information is retrieved from the RPC core
3. The decompiler generates IDL code for the interface
4. The output is displayed in this widget

The decompiler uses callback functions defined in `MainWindow_C` for memory allocation, process memory reading, and text output.

Sources: [RpcView/MainWindow.cpp:736](), [RpcView/MainWindow.cpp:253-306](), [RpcView/MainWindow.cpp:749]()

### Info Widgets

Two specialized widgets provide detailed information:

1. **Process Info Widget** (`ProcessInfoWidget_C`): Displays detailed information about the selected process, including its ID, name, path, and other properties.

2. **Interface Info Widget** (`InterfaceInfoWidget_C`): Displays detailed information about the selected RPC interface, including its UUID, version, and other properties.

Sources: [RpcView/MainWindow.cpp:733-734](), [RpcView/MainWindow.cpp:744-745]()

## Widget Communication via the Visitor Pattern

RpcView uses the visitor pattern extensively to facilitate communication between widgets. This approach allows for decoupled communication where widgets don't need direct references to each other.

```mermaid
sequenceDiagram
    participant MW as "MainWindow_C"
    participant PW as "ProcessWidget_C"
    participant EW as "EndpointsWidget_C"
    participant IW as "InterfacesWidget_C"
    participant PR as "ProceduresWidget_C"
    participant PI as "ProcessInfoWidget_C"
    participant II as "InterfaceInfoWidget_C"
    
    MW->>MW: Create visitor
    MW->>PW: AcceptVisitor()
    MW->>EW: AcceptVisitor()
    MW->>IW: AcceptVisitor()
    MW->>PR: AcceptVisitor()
    MW->>PI: AcceptVisitor()
    MW->>II: AcceptVisitor()
```

When a user selects a process, interface, or endpoint, or when a refresh occurs:

1. The main window creates an appropriate visitor object
2. The visitor is sent to all widgets using `SendVisitor()`
3. Each widget accepts the visitor and responds according to its type
4. This enables coordinated updates across all widgets

Types of visitors used:
- `ProcessSelectedVisitor_C`
- `EndpointSelectedVisitor_C`
- `InterfaceSelectedVisitor_C`
- `RefreshVisitor_C`
- `ConfigurationVisitor_C`
- `InitViewsVisitor_C`

Sources: [RpcView/MainWindow.cpp:387-399](), [RpcView/MainWindow.cpp:10-15]()

## View Refresh Mechanism

RpcView maintains up-to-date information through a configurable refresh mechanism controlled by a timer. The refresh speed can be adjusted through the Options menu:

| Refresh Option | Time Interval |
|----------------|---------------|
| Fast           | 0.5 seconds   |
| Normal         | 1 second      |
| Below Normal   | 2 seconds     |
| Slow           | 5 seconds     |
| Very Slow      | 10 seconds    |
| Manual         | On demand     |

During refresh:
1. A `RefreshVisitor_C` is created and sent to all widgets
2. Each widget updates its data by querying the RPC core
3. Status bar labels are updated with count information

Sources: [RpcView/MainWindow.cpp:17-22](), [RpcView/MainWindow.cpp:433-445](), [RpcView/MainWindow.cpp:474-523]()

## Columns Configuration

RpcView allows customization of which columns are displayed in each widget's view. This is implemented through a dialog that collects column selection preferences for all table views.

```mermaid
graph TD
    subgraph "ColumnsDialog"
        A["ColumnsDialog"] --> B["ProcessColumns"]
        A --> C["EndpointsColumns"]
        A --> D["InterfacesColumns"]
        A --> E["ProceduresColumns"]
        A --> F["ColumnsButtonBox"]
    end
```

The dialog is created in `MainWindow_C::InitColumnsDialog()` and can be accessed via the Options menu or by right-clicking on column headers. When column selections are modified and accepted, a `ConfigurationVisitor_C` is sent to all widgets to update their column visibility.

Sources: [RpcView/MainWindow.cpp:88-116](), [RpcView/MainWindow.cpp:121-137](), [RpcView/MainWindow.cpp:141-169]()

## Menu Structure and Status Bar

The main window provides a comprehensive menu system for accessing RpcView's features:

1. **File Menu**:
   - Show Details for All Processes (requires elevation)
   - Exit

2. **Options Menu**:
   - Configure Symbols
   - Refresh Speed submenu
   - Select Columns
   - Address representation (Absolute or RVA)

3. **View Menu**:
   - Toggle visibility of all dockable widgets

4. **Filter Menu**:
   - Quick access to filter functions for Processes, Endpoints, and Interfaces

5. **Help Menu**:
   - Help information
   - About dialog

The status bar displays summary information:
- Number of processes being monitored
- Number of RPC interfaces found
- Number of RPC endpoints found

Sources: [RpcView/MainWindow.cpp:579-676](), [RpcView/MainWindow.cpp:755-765]()

## Widget Persistence and State

RpcView maintains widget states between sessions using Qt's `QSettings` mechanism. The following items are persisted:

- Main window geometry and docking layout
- Column visibility settings for each widget
- Refresh speed setting
- Address representation preference (Absolute or RVA)
- Symbol path configuration

This state information is loaded when the application starts and saved when it exits.

Sources: [RpcView/MainWindow.cpp:786-825](), [RpcView/MainWindow.cpp:411-428]()

---

# Page: Process Views

# Process Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcView/ProcessInfoWidget.cpp](RpcView/ProcessInfoWidget.cpp)
- [RpcView/ProcessWidget.cpp](RpcView/ProcessWidget.cpp)

</details>



## Purpose and Scope

The Process Views component provides user interface elements for displaying, filtering, and inspecting Windows processes with a focus on RPC-related information. This page documents the `ProcessWidget_C` and `ProcessInfoWidget_C` classes which together form the foundation of process interaction within RpcView. For information about interface and endpoint visualization, see [Interface and Endpoint Views](#5.2).

## Process Widget Architecture

The `ProcessWidget_C` implements a dual-view approach to process visualization, providing both a hierarchical tree view that displays parent-child process relationships and a flat list view with filtering capabilities. The widget automatically switches between views based on user interactions and filtering operations.

### Process Widget Class Structure

```mermaid
classDiagram
    class ProcessWidget_C {
        -QTreeWidget "pProcessTree"
        -QTreeView "pProcessView"
        -QStackedWidget "pStackedWidget"
        -QStandardItemModel "pModel"
        -QSortFilterProxyModel "pProxyModel"
        -FilterWidget_C "pFilterWidget"
        -QGroupBox "pColumnsSelectionWidget"
        +AddProcess(RpcProcessInfo_T*)
        +UpdateProcess(RpcProcessInfo_T*)
        +SelectProcess(quint32)
        +AcceptVisitor(ViewVisitor_C*)
        +Reset()
        +ApplyUserFilter(const QString&)
    }
```

Sources: [RpcView/ProcessWidget.cpp:534-564]()

### Process Column Structure

The process widget displays the following information columns:

| Column | Description | Implementation |
|--------|-------------|----------------|
| Name | Process executable name | [ProcessWidget.cpp:10]() |
| Pid | Process ID | [ProcessWidget.cpp:11]() |
| Path | Full file path | [ProcessWidget.cpp:12]() |
| Description | Process description | [ProcessWidget.cpp:13]() |
| CmdLine | Command line arguments | [ProcessWidget.cpp:14]() |
| User | User account context | [ProcessWidget.cpp:15]() |
| Desktop | Windows desktop | [ProcessWidget.cpp:16]() |
| RpcServer | Whether the process is an RPC server | [ProcessWidget.cpp:17]() |
| IsWow64 | Image architecture (32-bit/64-bit) on 64-bit Windows | [ProcessWidget.cpp:20]() |
| MaxCalls | Maximum allowed concurrent RPC calls | [ProcessWidget.cpp:22]() |

Sources: [RpcView/ProcessWidget.cpp:6-25]()

### Process View Initialization

The Process Widget initializes two separate but synchronized views:

```mermaid
flowchart TB
    subgraph "ProcessWidget_C"
        A["InitProcessTreeWidget()"] --> B["QTreeWidget (Hierarchical View)"]
        C["InitProcessTreeView()"] --> D["QTreeView (Flat View)"]
        E["pStackedWidget"] --> B
        E --> D
        F["FilterWidget_C"] --> G["ApplyUserFilter()"]
        G --> H["Switch Views Based on Filter"]
    end
```

Sources: [RpcView/ProcessWidget.cpp:349-411](), [RpcView/ProcessWidget.cpp:422-456]()

## Process Info Widget Architecture

The `ProcessInfoWidget_C` displays detailed information about a selected process using a tabbed interface. This widget appears as a dockable panel that updates when a process is selected in the main view.

### Process Info Widget Class Structure

```mermaid
classDiagram
    class ProcessInfoWidget_C {
        -quint32 "Pid"
        -QTabWidget "pTabWidget"
        -QWidget "pImageWidget"
        -QWidget "pRpcWidget"
        -QTreeView "pAuthTreeView"
        -QStandardItemModel "pModel"
        -QSortFilterProxyModel "pProxyModel"
        +UpdateProcessInfo(RpcProcessInfo_T*)
        +AddAuthInfo(RpcAuthInfo_T*)
        +AcceptVisitor(ViewVisitor_C*)
        +reset()
    }
```

Sources: [RpcView/ProcessInfoWidget.cpp:179-282]()

### Process Info Tab Structure

The Process Info Widget organizes information into three primary tabs:

1. **Image Tab**
   - Process icon and name
   - Version information
   - File path
   - Command line
   - User context
   - Desktop
   - Image architecture (32/64-bit)

2. **RPC Tab**
   - Interface count
   - Endpoint count
   - MaxCalls setting
   - In/Out calls statistics
   - In/Out packets statistics

3. **SSP (Security Support Provider) Tab**
   - Authentication service ID
   - Service name
   - Comment
   - Principal name

Sources: [RpcView/ProcessInfoWidget.cpp:17-21](), [RpcView/ProcessInfoWidget.cpp:192-276]()

## Process Data Flow and Interactions

The Process Views components interact with each other and the wider system using the Visitor pattern. This enables loose coupling between components while maintaining coordinated updates.

### Process Selection and Update Flow

```mermaid
sequenceDiagram
    User->>ProcessWidget_C: Selects Process
    ProcessWidget_C->>ProcessWidget_C: ProcessSelected(QTreeWidgetItem*)
    ProcessWidget_C->>MainWindow: ProcessSelected(quint32 Pid)
    MainWindow->>ProcessSelectedVisitor_C: Creates visitor with Pid
    ProcessSelectedVisitor_C->>ProcessInfoWidget_C: Visit()
    ProcessInfoWidget_C->>ProcessInfoWidget_C: UpdateProcessInfo()
    ProcessSelectedVisitor_C->>OtherWidgets: Visit()
```

Sources: [RpcView/ProcessWidget.cpp:145-162]()

### Process Visualization Features

The Process Widget handles several specialized visualization tasks:

1. **Process Color Coding**: Sets background colors based on RPC characteristics:
   - RPC processes: Blue background
   - DCOM processes: Yellow background
   - Hybrid processes: Blue background

2. **Process Hierarchy**: The tree view displays parent-child relationships between processes, with expandable nodes.

3. **Filtering**: The widget includes a filter mechanism that enables searching across all columns, automatically switching to list view when filtering is active.

4. **Column Selection**: Users can show/hide columns through a selection interface.

Sources: [RpcView/ProcessWidget.cpp:166-173](), [RpcView/ProcessWidget.cpp:207-226]()

## Process Data Update Mechanism

The Process Widget maintains process information and updates it when changes occur in the system:

```mermaid
flowchart TB
    A["AddProcess()"] -->|"Initial process data"| B["Process Tree/List"]
    C["UpdateProcess()"] -->|"RPC server information"| B
    D["IsProcessPresent()"] -->|"Process existence check"| E["RemoveTerminatedProcesses()"]
    F["SnapProcesses()"] -->|"Take snapshot"| G["Process Lists"]
    E -->|"Remove entries"| G
```

Sources: [RpcView/ProcessWidget.cpp:240-311](), [RpcView/ProcessWidget.cpp:77-141]()

## Process Info Update Mechanism

The Process Info Widget dynamically enables or disables tabs based on the selected process characteristics:

- Image tab: Always enabled
- RPC tab: Enabled only for RPC server processes
- SSP tab: Enabled only when security packages are present

```mermaid
flowchart LR
    A["UpdateProcessInfo()"] --> B{"Is RPC Server?"}
    B -->|"Yes"| C["Enable RPC Tab"]
    B -->|"No"| D["Disable RPC Tab"]
    A --> E{"Has SSP Count?"}
    E -->|"Yes"| F["Enable SSP Tab"]
    E -->|"No"| G["Disable SSP Tab"]
```

Sources: [RpcView/ProcessInfoWidget.cpp:92-168]()

## Integration with the Visitor Pattern

Both `ProcessWidget_C` and `ProcessInfoWidget_C` implement the `AcceptVisitor()` method to participate in the application's Visitor pattern architecture. This enables other components to interact with these widgets without tight coupling.

```mermaid
classDiagram
    class ViewVisitor_C {
        <<abstract>>
        +Visit(ProcessWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(Other Widgets...)
    }
    
    class ProcessSelectedVisitor_C {
        -quint32 Pid
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
    }
    
    class RefreshVisitor_C {
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
    }
    
    ViewVisitor_C <|-- ProcessSelectedVisitor_C
    ViewVisitor_C <|-- RefreshVisitor_C
    
    ProcessWidget_C --> ViewVisitor_C: AcceptVisitor()
    ProcessInfoWidget_C --> ViewVisitor_C: AcceptVisitor()
```

Sources: [RpcView/ProcessWidget.cpp:315-318](), [RpcView/ProcessInfoWidget.cpp:172-175]()

## Configuration Persistence

The Process Views components save and restore their visual state (column widths, visibility, sorting) through application settings. This maintains user customizations between sessions.

Sources: [RpcView/ProcessWidget.cpp:329-346]()

---

# Page: Interface and Endpoint Views

# Interface and Endpoint Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcView/ConfigurationVisitor.cpp](RpcView/ConfigurationVisitor.cpp)
- [RpcView/EndpointSelectedVisitor.cpp](RpcView/EndpointSelectedVisitor.cpp)
- [RpcView/EndpointsWidget.cpp](RpcView/EndpointsWidget.cpp)
- [RpcView/InterfaceInfoWidget.cpp](RpcView/InterfaceInfoWidget.cpp)
- [RpcView/InterfacesWidget.cpp](RpcView/InterfacesWidget.cpp)

</details>



## Purpose and Scope

This document details the Interface and Endpoint Views in RpcView, which are responsible for displaying and interacting with RPC interfaces and endpoints discovered within Windows processes. These views provide a way to browse, filter, and select interfaces and endpoints for further inspection or decompilation.

These components are part of the GUI layer of RpcView (see [System Architecture](#2)) and work in conjunction with other views like [Process Views](#5.1) and [Procedure and Decompilation Views](#5.3) to provide a comprehensive RPC inspection experience.

## Overview

The Interface and Endpoint Views are implemented as dockable widgets within the main RpcView application window. They function as list views that display RPC interfaces and endpoints with various properties, allowing users to:
- Browse available RPC interfaces and endpoints
- Filter the displayed items
- Select items for detailed inspection
- Perform operations like decompilation (for interfaces)

## Interface Views

The Interface Views provide a tabular display of RPC interfaces discovered across processes. 

### Structure and Components

The main components of the Interface Views include:

- **InterfacesWidget**: The main widget class that displays RPC interfaces
- **Interface List**: A tree view displaying interfaces with multiple columns
- **Filter Widget**: Allows filtering of displayed interfaces
- **Column Selection**: Allows customization of visible columns

```mermaid
classDiagram
    class InterfacesWidget_C {
        -QTreeView* pInterfaces
        -QStandardItemModel* pModel
        -QSortFilterProxyModel* pProxyModel
        -FilterWidget_C* pFilterWidget
        -QGroupBox* pColumnsSelectionWidget
        -QCheckBox* ColumnsCheckBoxArray[]
        +AddInterfaces(RpcInterfaceInfo_T*)
        +ApplyProcessFilter(quint32)
        +ApplyUserFilter(QString)
        +AcceptVisitor(ViewVisitor_C*)
    }
    
    class QTreeView {
    }
    
    class QStandardItemModel {
    }
    
    class QSortFilterProxyModel {
    }
    
    class FilterWidget_C {
        +GetText()
        +Reset()
    }
    
    InterfacesWidget_C --> QTreeView : uses
    InterfacesWidget_C --> QStandardItemModel : uses
    InterfacesWidget_C --> QSortFilterProxyModel : uses
    InterfacesWidget_C --> FilterWidget_C : contains
```

Sources: [RpcView/InterfacesWidget.cpp:436-490](), [RpcView/InterfacesWidget.cpp:459-467]()

### Displayed Information

The Interface View displays the following information for each RPC interface:

| Column | Description |
|--------|-------------|
| UUID | Universal Unique Identifier of the interface |
| PID | Process ID where the interface is registered |
| Version | Interface version (major.minor) |
| Flags | Interface flags |
| Name | Interface name |
| Base | Base address of the module containing the interface |
| Location | Module location |
| Description | Interface description |
| Procedures | Number of procedures in the interface |
| Type | Interface type (RPC, OLE, DCOM) |
| EpMapper | Whether the interface is registered with the Endpoint Mapper |
| Annotation | Interface annotation |
| Stub | Type of stub (Interpreted, Inlined, TypeLib, Hybrid) |
| Callback | Interface callback function |
| Syntax | Transfer syntax used by the interface |

Sources: [RpcView/InterfacesWidget.cpp:22-43](), [RpcView/InterfacesWidget.cpp:248-338]()

### Interface Selection and Interaction

When an interface is selected, several actions occur:

1. The interface details are propagated to other views
2. The Interface Info Widget is updated with detailed information
3. The Procedures Widget is populated with the interface's procedures

Right-clicking on an interface allows operations like decompilation.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "InterfacesWidget" as IW
    participant "MainWindow" as MW
    participant "InterfaceSelectedVisitor" as IV
    participant "OtherWidgets" as OW
    
    U->>IW: "Select Interface"
    IW->>MW: "emit InterfaceSelected(PID, &RpcIfId)"
    MW->>IV: "Create InterfaceSelectedVisitor"
    MW->>OW: "AcceptVisitor(pVisitor)"
    OW->>IV: "pVisitor->Visit(this)"
    IV->>OW: "Update UI components"
```

Sources: [RpcView/InterfacesWidget.cpp:47-97](), [RpcView/InterfacesWidget.cpp:472-475]()

### Filtering Capabilities

The Interface View provides two types of filtering:

1. **Process Filtering**: Filters interfaces by process ID
2. **User Filtering**: Allows text-based filtering across all columns

```mermaid
flowchart TD
    A["User Input"] --> B["Filter Request"]
    B --> C{"Filter Type"}
    C -- "Process Filter" --> D["ApplyProcessFilter()"]
    C -- "User Filter" --> E["ApplyUserFilter()"]
    D --> F["Set RegExp on PID column"]
    E --> G["Set RegExp across all columns"]
    F & G --> H["View Updates"]
```

Sources: [RpcView/InterfacesWidget.cpp:101-107](), [RpcView/InterfacesWidget.cpp:164-173]()

## Endpoint Views

The Endpoint Views display the RPC endpoints available in the system, providing information about where interfaces can be accessed.

### Structure and Components

Similar to the Interface Views, the Endpoint Views consist of:

- **EndpointsWidget**: The main widget class that displays RPC endpoints
- **Endpoint List**: A tree view showing endpoints with properties
- **Filter Widget**: For filtering the displayed endpoints
- **Column Selection**: For customizing visible columns

```mermaid
classDiagram
    class EndpointsWidget_C {
        -QTreeView* pEndpoints
        -QStandardItemModel* pModel
        -QSortFilterProxyModel* pProxyModel
        -FilterWidget_C* pFilterWidget
        -QGroupBox* pColumnsSelectionWidget
        -QCheckBox* CheckBoxArray[]
        +AddEndpoint(quint32, RpcEndpointInfo_T*)
        +ApplyProcessFilter(quint32)
        +ApplyUserFilter(QString)
        +AcceptVisitor(ViewVisitor_C*)
    }
    
    class QTreeView {
    }
    
    class QStandardItemModel {
    }
    
    class QSortFilterProxyModel {
    }
    
    class FilterWidget_C {
    }
    
    EndpointsWidget_C --> QTreeView : uses
    EndpointsWidget_C --> QStandardItemModel : uses
    EndpointsWidget_C --> QSortFilterProxyModel : uses
    EndpointsWidget_C --> FilterWidget_C : contains
```

Sources: [RpcView/EndpointsWidget.cpp:215-267]()

### Displayed Information

The Endpoint View has fewer columns than the Interface View, focusing on the connection points:

| Column | Description |
|--------|-------------|
| PID | Process ID hosting the endpoint |
| Protocol | Transport protocol (e.g., ncalrpc, ncacn_ip_tcp) |
| Name | Endpoint name or address |

Sources: [RpcView/EndpointsWidget.cpp:9-18](), [RpcView/EndpointsWidget.cpp:138-148]()

### Endpoint Selection and Interaction

When an endpoint is selected, the EndpointSelectedVisitor is used to update other widgets:

1. The Process Widget selects the corresponding process
2. The Interface Widget applies a process filter to show only interfaces in that process
3. The Process Info Widget is updated with process details

```mermaid
sequenceDiagram
    participant "User" as U
    participant "EndpointsWidget" as EW
    participant "MainWindow" as MW
    participant "EndpointSelectedVisitor" as EV
    participant "InterfacesWidget" as IW
    participant "ProcessInfoWidget" as PIW
    
    U->>EW: "Select Endpoint"
    EW->>MW: "emit EndpointSelected(PID)"
    MW->>EV: "Create EndpointSelectedVisitor"
    MW->>IW: "AcceptVisitor(pVisitor)"
    MW->>PIW: "AcceptVisitor(pVisitor)"
    EV->>IW: "ApplyProcessFilter(PID)"
    EV->>PIW: "UpdateProcessInfo()"
```

Sources: [RpcView/EndpointsWidget.cpp:22-32](), [RpcView/EndpointSelectedVisitor.cpp:26-103]()

## Visitor Pattern Implementation

Both the Interface and Endpoint Views use the Visitor Pattern to enable interactions between different widgets without tight coupling.

### Key Visitors

1. **EndpointSelectedVisitor**: Handles actions when an endpoint is selected
2. **InterfaceSelectedVisitor**: Handles actions when an interface is selected
3. **ConfigurationVisitor**: Handles configuration operations for all widgets
4. **RefreshVisitor**: Handles refreshing data in all widgets

```mermaid
classDiagram
    class ViewVisitor_C {
        <<abstract>>
        +Visit(ProcessWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(EndpointsWidget_C*)
        +Visit(InterfacesWidget_C*)
        +Visit(InterfaceInfoWidget_C*)
        +Visit(ProceduresWidget_C*)
    }
    
    class EndpointSelectedVisitor_C {
        -quint32 Pid
        -RpcCore_T* pRpcCore
        -void* pRpcCoreCtxt
        +Visit(EndpointsWidget_C*)
        +Visit(InterfacesWidget_C*)
        +Visit(InterfaceInfoWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(ProceduresWidget_C*)
        +Visit(ProcessWidget_C*)
    }
    
    class ConfigurationVisitor_C {
        -ConfigurationType_T ConfigurationType
        -QSettings* pSettings
        +Visit(EndpointsWidget_C*)
        +Visit(InterfacesWidget_C*)
        +Visit(InterfaceInfoWidget_C*)
        +Visit(ProcessInfoWidget_C*)
        +Visit(ProceduresWidget_C*)
        +Visit(ProcessWidget_C*)
    }
    
    ViewVisitor_C <|-- EndpointSelectedVisitor_C
    ViewVisitor_C <|-- ConfigurationVisitor_C
```

Sources: [RpcView/EndpointSelectedVisitor.cpp:17-103](), [RpcView/ConfigurationVisitor.cpp:10-145]()

## Implementation Details

### Address Representation

Both widgets support two modes of address representation:

1. **Absolute**: Display addresses as full hexadecimal values
2. **RVA (Relative Virtual Address)**: Display addresses as offsets from the module base

This is controlled through the `SetAddressRepresentation` method and configuration options.

Sources: [RpcView/InterfacesWidget.cpp:400-432](), [RpcView/ConfigurationVisitor.cpp:41-68]()

### Data Model

The widgets use Qt's Model-View-Controller pattern:

- **QStandardItemModel**: Holds the actual data
- **QSortFilterProxyModel**: Provides filtering and sorting capabilities
- **QTreeView**: Displays the data in a tabular format

This separation allows for flexible data manipulation without affecting the display.

```mermaid
flowchart TD
    A["RpcCore"] --> B["RPC Data"]
    B --> C["QStandardItemModel"]
    C --> D["QSortFilterProxyModel"]
    D --> E["QTreeView"]
    F["User Filter"] --> D
    G["Process Filter"] --> D
```

Sources: [RpcView/InterfacesWidget.cpp:448-470](), [RpcView/EndpointsWidget.cpp:225-249]()

### Configuration Management

Both widgets support saving and loading configuration, including:

- Column visibility settings
- Column widths and ordering
- Address representation preferences

This is implemented through the `SaveConfiguration` and `LoadConfiguration` methods and managed by the ConfigurationVisitor.

Sources: [RpcView/InterfacesWidget.cpp:349-359](), [RpcView/EndpointsWidget.cpp:112-122](), [RpcView/ConfigurationVisitor.cpp:18-68]()

## Integration with RPC Core

The Interface and Endpoint Views integrate with the RPC Core layer to retrieve data:

1. The RPC Core provides information about interfaces and endpoints
2. The widgets display this information and allow user interaction
3. When an item is selected, the widgets request additional information from the RPC Core

This integration is mostly handled through the visitor pattern, with visitors having access to the RPC Core.

```mermaid
flowchart TD
    A["RpcCore"] --> B["Process Inspection"]
    A --> C["Interface Analysis"]
    A --> D["Endpoint Enumeration"]
    
    B --> E["ProcessWidget"]
    C --> F["InterfacesWidget"]
    D --> G["EndpointsWidget"]
    
    H["User"] --> F
    H --> G
    
    F --> I["InterfaceSelectedVisitor"]
    G --> J["EndpointSelectedVisitor"]
    
    I --> F
    I --> E
    I --> K["InterfaceInfoWidget"]
    I --> L["ProceduresWidget"]
    
    J --> F
    J --> E
    J --> K
```

Sources: [RpcView/EndpointSelectedVisitor.cpp:77-83](), [RpcView/InterfacesWidget.cpp:248-338]()

---

# Page: Procedure and Decompilation Views

# Procedure and Decompilation Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcView/DecompilationWidget.cpp](RpcView/DecompilationWidget.cpp)
- [RpcView/ProceduresWidget.cpp](RpcView/ProceduresWidget.cpp)

</details>



This document describes the widgets that display procedure information and decompiled code in RpcView. These views are crucial components that help users analyze RPC interfaces by showing procedure details and their decompiled representations. For information about process views, see [Process Views](#5.1), and for interface and endpoint information, see [Interface and Endpoint Views](#5.2).

## Overview

The Procedure and Decompilation views work together to present detailed information about RPC procedures within interfaces. The Procedure view displays a list of procedures with their properties, while the Decompilation view shows the decompiled IDL (Interface Definition Language) representation of selected interfaces.

```mermaid
flowchart TD
    A["User Selects Interface"] --> B["InterfaceSelectedVisitor_C"]
    B --> C["ProceduresWidget_C"]
    B --> E["DecompilationWidget_C"]
    C --> D["Displays Procedure List"]
    E --> F["Displays Decompiled IDL"]
    
    D --> G["User Selects Procedure"]
    G --> F
```

Sources: [RpcView/ProceduresWidget.cpp:123-126](), [RpcView/DecompilationWidget.cpp:9-18]()

## Procedure View Widget

The Procedure View is implemented as `ProceduresWidget_C`, a QDockWidget that displays a list of procedures for a selected RPC interface. It shows details such as procedure index, name, memory address, and format string information.

### User Interface Structure

The Procedure View is organized as a tree widget with configurable columns that can be shown or hidden based on user preference.

```mermaid
classDiagram
    class ProceduresWidget_C {
        -QTreeWidget* pProcedures
        -QGroupBox* pColumnsSelectionWidget
        -QCheckBox* CheckBoxArray[]
        -UINT Pid
        -VOID* pCurrentIntefaceBase
        -AddressRepresentation_T AddressRepresentation
        +AddProcedure(quint32 ProcIdx, WCHAR* pSymbolName, VOID* pBase, ULONG Rva, VOID* pProcFormatString)
        +SetAddressRepresentation(AddressRepresentation_T)
        +reset(ULONG pid)
        +resizeColumnsToContents()
        +AcceptVisitor(ViewVisitor_C* pVisitor)
        +GetPid()
    }
    
    class ProceduresWigetColumn_T {
        <<enumeration>>
        ProceduresWigetColumn_Index
        ProceduresWigetColumn_Name
        ProceduresWigetColumn_Address
        ProceduresWigetColumn_FormatString
        ProceduresWigetColumn_Last
    }
    
    ProceduresWidget_C --> ProceduresWigetColumn_T
```

Sources: [RpcView/ProceduresWidget.cpp:9-19](), [RpcView/ProceduresWidget.cpp:188-226]()

### Column Display

The Procedure View contains the following columns:

| Column | Description |
|--------|-------------|
| Index | Numerical index of the procedure in the interface |
| Name | Name of the procedure (symbol name) |
| Address | Memory address of the procedure (can be displayed as absolute or relative) |
| Format | Address of the procedure's format string |

Users can toggle the visibility of these columns through a column selection widget.

Sources: [RpcView/ProceduresWidget.cpp:151-183]()

### Address Representation

The Procedure View supports two address representation formats:

1. **Absolute Address** - Shows the full memory address (e.g., `0x7FFF1234ABCD`)
2. **Relative Virtual Address (RVA)** - Shows the offset from the base address (e.g., `+0x0000ABCD`)

This feature helps users understand procedure locations in different contexts.

```mermaid
flowchart TD
    A["SetAddressRepresentation()"] --> B{"Address Type?"}
    B -->|"RVA"| C["Display as Offset from Base\n(e.g., +0x1234)"]
    B -->|"Absolute"| D["Display as Full Address\n(e.g., 0x7FFF1234ABCD)"]
```

Sources: [RpcView/ProceduresWidget.cpp:85-119]()

### Adding Procedure Entries

When an interface is selected, the `AddProcedure` method populates the view with procedure information. This method adds entries with procedure index, name, address, and format string details.

Sources: [RpcView/ProceduresWidget.cpp:43-81]()

## Decompilation View Widget

The Decompilation View is implemented as `DecompilationWidget_C`, a QDockWidget that displays the decompiled IDL representation of a selected RPC interface. It provides a text display with syntax highlighting to make the decompiled code more readable.

### User Interface Structure

```mermaid
classDiagram
    class DecompilationWidget_C {
        -QTextEdit* pTextEdit
        -IdlHighlighter_C* pIdlHighlighter
        +InsertText(const char* Txt)
    }
    
    class IdlHighlighter_C {
        <<syntax highlighter>>
    }
    
    DecompilationWidget_C --> IdlHighlighter_C
```

Sources: [RpcView/DecompilationWidget.cpp:21-38]()

### Features

The Decompilation View includes the following features:

1. **Fixed-Width Font** - Uses Courier font for code display
2. **Syntax Highlighting** - Uses IdlHighlighter_C to colorize IDL syntax
3. **No Line Wrapping** - Preserves code formatting with horizontal scrolling
4. **Tab Width Configuration** - Configures tab stops for proper code indentation

Sources: [RpcView/DecompilationWidget.cpp:9-18](), [RpcView/DecompilationWidget.cpp:21-38]()

## Interaction Between Views

The Procedure and Decompilation Views work together as part of RpcView's visitor pattern implementation. When an interface is selected, an `InterfaceSelectedVisitor_C` visits both widgets:

1. It visits the `ProceduresWidget_C` to populate the procedure list for the selected interface
2. It visits the `DecompilationWidget_C` to display the decompiled IDL for the interface

This coordinated update ensures that the procedure list and decompiled code stay synchronized.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant InterfaceSelectedVisitor
    participant ProceduresWidget
    participant DecompilationWidget
    participant RpcDecompiler
    
    User->>MainWindow: Select Interface
    MainWindow->>InterfaceSelectedVisitor: Create visitor with selected interface
    InterfaceSelectedVisitor->>ProceduresWidget: Visit(ProceduresWidget)
    ProceduresWidget->>ProceduresWidget: Clear procedure list
    ProceduresWidget->>ProceduresWidget: Add procedures from interface
    InterfaceSelectedVisitor->>DecompilationWidget: Visit(DecompilationWidget)
    InterfaceSelectedVisitor->>RpcDecompiler: Decompile interface
    RpcDecompiler-->>InterfaceSelectedVisitor: Return decompiled IDL
    InterfaceSelectedVisitor->>DecompilationWidget: InsertText(decompiled IDL)
```

Sources: [RpcView/ProceduresWidget.cpp:123-126](), [RpcView/DecompilationWidget.cpp:9-18]()

## Technical Implementation Details

### Procedure Widget Data Flow

The `ProceduresWidget_C` receives procedure data through its `AddProcedure` method, which takes:

- Procedure index
- Symbol name
- Base address of the interface
- Relative Virtual Address (RVA) of the procedure
- Format string address

This data is stored in the tree widget items using Qt's role-based data system, with both display roles (for rendering) and user roles (for storing raw data).

Sources: [RpcView/ProceduresWidget.cpp:43-81]()

### Decompilation Widget Text Handling

The `DecompilationWidget_C` receives decompiled code through its `InsertText` method, which updates the text editor's content. The implementation uses `setText` rather than `append` to replace the entire content when a new interface is decompiled.

Sources: [RpcView/DecompilationWidget.cpp:9-18]()

## Configuration and Persistence

Both widgets support configuration persistence through the visitor pattern:

1. `ProceduresWidget_C` saves and loads column states and visibility settings
2. Both widgets use the `ConfigurationVisitor_C` to store their state when RpcView exits
3. Both widgets accept the `RefreshVisitor_C` to update their contents

Sources: [RpcView/ProceduresWidget.cpp:137-147]()

## Summary

The Procedure and Decompilation Views provide complementary ways to analyze RPC interfaces:

- The Procedure View offers a structured list of procedures with their properties
- The Decompilation View presents a human-readable representation of the interface definition
- Together, they enable users to understand both the structure and implementation of RPC interfaces

For more information on the decompilation process itself, see [RPC Decompiler](#6).

---

# Page: RPC Decompiler

# RPC Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcDecompiler/IdlFunction.cpp](RpcDecompiler/IdlFunction.cpp)
- [RpcDecompiler/InternalRpcDecompTypeDefs.cpp](RpcDecompiler/InternalRpcDecompTypeDefs.cpp)
- [RpcDecompiler/InternalsRpcUtils.cpp](RpcDecompiler/InternalsRpcUtils.cpp)
- [RpcDecompiler/internalRpcDecompTypeDefs.h](RpcDecompiler/internalRpcDecompTypeDefs.h)

</details>



The RPC Decompiler is a core component within RpcView that transforms binary RPC (Remote Procedure Call) format strings into human-readable Interface Definition Language (IDL) code. This capability allows users to understand and inspect the structure and behavior of RPC interfaces without requiring access to the original source code.

For information about how the decompiler integrates with other RpcView components, see [RpcCore](#4) and [System Architecture](#2).

## Decompilation Process Overview

The RPC decompiler works by parsing RPC format strings extracted from memory, which contain encoded information about RPC interfaces, procedures, and data types. These format strings follow Microsoft's Network Data Representation (NDR) encoding standards and contain detailed information about function signatures, parameter types, and data structures.

**RPC Decompilation Process Flow**
```mermaid
flowchart TD
    A["Binary RPC Format Strings"] --> B["RPC Decompiler"]
    B --> C["Process Format String Parsing"]
    B --> D["Type Format String Parsing"]
    C --> E["Function Structure Analysis"]
    D --> F["Parameter Type Analysis"]
    E --> G["IDL Function Generation"]
    F --> H["IDL Type Generation"]
    G --> I["Complete IDL Interface"]
    H --> I
```

Sources: [RpcDecompiler/IdlFunction.cpp:58-84](), [RpcDecompiler/InternalRpcDecompTypeDefs.cpp:11-69]()

## Decompiler Architecture

The RPC Decompiler uses a context-based architecture where decompilation information and helper functions are passed through a context structure. It processes both procedure format strings and type format strings to construct an in-memory representation of the RPC interface, which is then translated into IDL.

**Decompiler Component Structure**
```mermaid
classDiagram
    class RpcDecompilerCtxt_T {
        +RpcViewHelper_T* pRpcViewHelper
        +RpcDecompilerInfo_T* pRpcDecompilerInfo
        +RpcModuleInfo_T* pRpcModuleInfo
    }
    
    class IdlFunction {
        +unsigned int m_uProcIdx
        +IdlInterface* m_pIdlInterface
        +PROC_HEADER_T m_ProcHeader
        +std::list~IdlType~ m_listArg
        +decode(void* pCtx)
        +decodeProcHeader(void* pCtx)
        +decodeArguments(void* pCtx)
        +dump(std::ostream& o)
    }
    
    class IdlType {
        +ParamID_E m_paramDescrType
        +ProcFormatStringParam_U m_paramContent
        +decode(void* pCtx)
    }
    
    class IdlInterface {
        +std::list~IdlFunction~ m_listFunction
        +std::string m_strInterfaceName
        +GUID m_interfaceGuid
        +decode(void* pCtx)
        +dump(std::ostream& o)
    }
    
    RpcDecompilerCtxt_T --> IdlInterface : Provides context to
    IdlInterface --> IdlFunction : Contains
    IdlFunction --> IdlType : Contains
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:23-28](), [RpcDecompiler/IdlFunction.cpp:10-18]()

## Format String Parsing

The decompiler processes two main types of format strings:

1. **Procedure Format Strings** - Contain information about procedure signatures, including function names, return types, and parameter lists
2. **Type Format Strings** - Contain information about data types used in parameters

### Procedure Format Parsing

Procedure format strings contain headers and parameter descriptions. The decompiler parses these in stages, first decoding the header, then the parameters.

**Procedure Header Structure**
```mermaid
classDiagram
    class PROC_HEADER_T {
        +OI_HEADER_T oiHeader
        +ExplicitHandle_t explicitHandle
        +OIF_HEADER_T oifheader
        +Win2kExt_Header_t win2KextHeader
    }
    
    class OI_HEADER_T {
        +OI_HEADER_BEGINNING_T beginning
        +DWORD dwRpc_flags
        +OI_HEADER_END_T end
    }
    
    class OIF_HEADER_T {
        +WORD constant_client_buffer_size
        +WORD constant_server_buffer_size
        +INTERPRETER_OPT_FLAGS interpreter_opt_flag
        +BYTE number_of_param
    }
    
    class Win2kExt_Header_t {
        +BYTE extension_version
        +INTERPRETER_OPT_FLAGS2 interpreter_opt_flag2
        +WORD clientCorrHint
        +WORD serverCorrHint
        +WORD notifyIndex
        +FloatDoubleMask_t floatDoubleMask
    }
    
    PROC_HEADER_T --> OI_HEADER_T
    PROC_HEADER_T --> OIF_HEADER_T
    PROC_HEADER_T --> Win2kExt_Header_t
```

The procedure header parsing is performed primarily in the `decodeProcHeader` method, which handles:

- OI header parsing (basic RPC function information)
- Explicit handle processing 
- OIF header parsing (intermediate format details)
- Win32 extension parsing (for newer RPC features)

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:329-335](), [RpcDecompiler/IdlFunction.cpp:132-316]()

### Parameter Format Parsing

After the header, the decompiler processes parameters using various parameter descriptor formats depending on the RPC format version (OI or OIF format).

**Parameter Parsing Process**
```mermaid
flowchart TD
    A["Parameter Format String"] --> B["Determine Parameter Type"]
    B --> C{"Format Type?"}
    C -->|"OI Format"| D["Parse OI Parameter Descriptor"]
    C -->|"OIF Format"| E["Parse OIF Parameter Descriptor"]
    D --> F["Determine Parameter Direction"]
    E --> G["Parse Parameter Attributes"]
    F --> H["Parse Parameter Type"]
    G --> H
    H --> I["Simple Type?"]
    I -->|"Yes"| J["Process Built-in Type"]
    I -->|"No"| K["Process Complex Type"]
    K --> L["Parse Type Format String"]
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:405-411](), [RpcDecompiler/internalRpcDecompTypeDefs.h:478-488](), [RpcDecompiler/IdlFunction.cpp:320-366]()

## Type System

The RPC type system supports a wide range of data types, from simple primitives to complex structures, unions, arrays, and pointers. The decompiler maps these binary type representations to their corresponding IDL types.

**RPC Type Hierarchy**
```mermaid
classDiagram
    class FC_TYPE {
        <<enumeration>>
        FC_ZERO
        FC_BYTE
        FC_CHAR
        FC_SMALL
        FC_USMALL
        FC_WCHAR
        FC_SHORT
        FC_USHORT
        FC_LONG
        FC_ULONG
        FC_FLOAT
        FC_HYPER
        FC_DOUBLE
        FC_ENUM16
        FC_ENUM32
        FC_RP
        FC_UP
        FC_OP
        FC_FP
        FC_STRUCT
        FC_PSTRUCT
        FC_CSTRUCT
        FC_CPSTRUCT
        FC_CVSTRUCT
        FC_BOGUS_STRUCT
        FC_CARRAY
        FC_CVARRAY
        FC_SMFARRAY
        FC_LGFARRAY
        ...
    }
    
    class TypeCategory {
        <<enumeration>>
        Simple Types
        Pointer Types
        Array Types
        Structure Types
        Union Types
        String Types
    }
    
    FC_TYPE --> TypeCategory
```

The decompiler handles different type categories:

| Type Category | FC Type Examples | Description |
|---------------|------------------|-------------|
| Simple Types | FC_BYTE, FC_CHAR, FC_SHORT, FC_LONG | Primitive data types like integers and characters |
| Pointer Types | FC_RP, FC_UP, FC_FP, FC_OP | Reference pointers, unique pointers, full pointers, and object pointers |
| Array Types | FC_CARRAY, FC_CVARRAY, FC_SMFARRAY | Conformant arrays, conformant varying arrays, and fixed arrays |
| Structure Types | FC_STRUCT, FC_PSTRUCT, FC_CSTRUCT | Regular structures, pointer-containing structures, and conformant structures |
| Union Types | FC_ENCAPSULATED_UNION, FC_NON_ENCAPSULATED_UNION | Different forms of discriminated unions |
| String Types | FC_C_CSTRING, FC_BSTRING, FC_WSTRING | Character strings, byte strings, and wide strings |

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:537-649]()

## Special Types Handling

The decompiler includes special handling for complex types like pointers, arrays, and structures.

### Pointer Types

Pointers in RPC can be reference pointers, unique pointers, full pointers, or interface pointers, each with different semantics.

**Pointer Type Structure**
```mermaid
classDiagram
    class PointerTypeContent_U {
        +CommonPtrSimple_t commonPtrSimple
        +CommonPtrComplex_t commonPtrComplex
        +InterfacePtrConstantIID_t interfPtrConstantIID
        +InterfacePtrNonConstantIID_t interfPtrNonConstantIID
        +ByteCountPtrSimple_t byteCountPtrSimple
        +ByteCountPtrComplex_t byteCountPtrComplex
    }
    
    class FC_POINTER_ATTRIBUTE {
        <<enumeration>>
        FC_ALLOCATE_ALL_NODES
        FC_DONT_FREE
        FC_ALLOCED_ON_STACK
        FC_SIMPLE_POINTER
        FC_POINTER_DEREF
        FC_MAYBENULL_SIZEIS
    }
    
    class CommonPtrSimple_t {
        +BYTE pointerType
        +BYTE pointer_attributes
        +BYTE simple_type
        +BYTE pad
    }
    
    class CommonPtrComplex_t {
        +BYTE pointerType
        +BYTE pointer_attributes
        +INT16 offset_to_complex_description
    }
    
    PointerTypeContent_U --> CommonPtrSimple_t
    PointerTypeContent_U --> CommonPtrComplex_t
    CommonPtrSimple_t --> FC_POINTER_ATTRIBUTE
    CommonPtrComplex_t --> FC_POINTER_ATTRIBUTE
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:804-819](), [RpcDecompiler/internalRpcDecompTypeDefs.h:879-886]()

### Array Types

The decompiler handles various array types, including fixed-size, conformant, and varying arrays.

**Array Type Structure**
```mermaid
flowchart TD
    A["Array Type"] --> B{"Array Category"}
    B -->|"Fixed-size"| C["SMFixedSizedArrayHeader_t/LGFixedSizedArrayHeader_t"]
    B -->|"Conformant"| D["ConformantArrayHeader_t"]
    B -->|"Conformant Varying"| E["ConformantVaryingArrayHeader_t"]
    B -->|"Varying"| F["SMVaryingArrayHeader_t/LGVaryingArrayHeader_t"]
    B -->|"Complex"| G["ComplexArrayHeader_t"]
    
    C --> H["Element Type"]
    D --> I["Element Type + Conformance Descriptor"]
    E --> J["Element Type + Conformance + Variance Descriptors"]
    F --> K["Element Type + Variance Descriptor"]
    G --> L["Element Type + Complex Conformance"]
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:1016-1035]()

### Correlation Descriptors

Correlation descriptors are used to handle relationships between parameters, such as array sizes or union discriminants.

**Correlation Descriptor Structure**
```mermaid
classDiagram
    class CorrelationDescriptor_U {
        +CorrelationDescriptorNonRobust_t corrDescNonRobust
        +CorrelationDescriptorRobust_t corrDescRobust
    }
    
    class CorrelationDescriptorNonRobust_t {
        +BYTE correlation_type
        +BYTE correlation_operator
        +INT16 offset
    }
    
    class CorrelationDescriptorRobust_t {
        +BYTE correlation_type
        +BYTE correlation_operator
        +INT16 offset
        +NDR_CORRELATION_FLAGS robust_flags
    }
    
    class NDR_CORRELATION_FLAGS {
        +WORD Early: 1
        +WORD Split: 1
        +WORD IsIidIs: 1
        +WORD DontCheck: 1
        +WORD Ranged: 1
        +WORD Unused: 11
    }
    
    CorrelationDescriptor_U --> CorrelationDescriptorNonRobust_t
    CorrelationDescriptor_U --> CorrelationDescriptorRobust_t
    CorrelationDescriptorRobust_t --> NDR_CORRELATION_FLAGS
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:725-754](), [RpcDecompiler/internalRpcDecompTypeDefs.h:756-786](), [RpcDecompiler/internalRpcDecompTypeDefs.h:695-711]()

## IDL Code Generation

The final step in the decompilation process is generating IDL code. This is primarily handled by the `dump` methods in the `IdlFunction` class.

**IDL Generation Process**
```mermaid
sequenceDiagram
    participant Function as "IdlFunction"
    participant Type as "IdlType"
    participant Output as "Output Stream"
    
    Function->>Function: getReturnArg()
    Function->>Output: Output return type
    Function->>Output: Output function name
    Function->>Output: Output opening parenthesis
    loop For each argument
        Function->>Type: Check if argument is return
        alt Not return argument
            Function->>Output: Output parameter direction ([in]/[out])
            Function->>Type: Get type info
            Function->>Output: Output parameter type
            Function->>Output: Output parameter name
        end
    end
    Function->>Output: Output closing parenthesis and semicolon
```

The generated IDL includes:
- Function return type
- Function name
- Parameter directions ([in], [out], [in,out])
- Parameter types
- Parameter names

Sources: [RpcDecompiler/IdlFunction.cpp:369-451](), [RpcDecompiler/InternalsRpcUtils.cpp:43-51]()

## Integration with RpcView

The RPC Decompiler integrates with the main RpcView application through the decompiler context structure (`RpcDecompilerCtxt_T`), which provides access to helper functions, decompiler information, and module information.

**Decompiler Integration**
```mermaid
flowchart TD
    A["RpcView Application"] --> B["RpcCoreManager"]
    B --> C["RpcCore"]
    C --> D["RPC Interface Discovery"]
    D --> E["Extract Format Strings"]
    E --> F["RPC Decompiler"]
    F --> G["IdlInterface Creation"]
    G --> H["IdlFunction Creation"]
    H --> I["IdlType Creation"]
    G --> J["Generated IDL Code"]
    J --> K["DecompilationWidget"]
    K --> A
```

The decompiler works with the following main helper functions:
- `RpcGetProcessData` - Reads memory from the target process
- `RpcAlloc`/`RpcFree` - Memory management
- `RpcPrint` - Output generation
- `RpcDebug` - Debugging

These helpers are provided by the RpcViewHelper structure passed through the decompiler context.

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:41-56]()

## Robust Mode Support

The decompiler includes support for handling RPC interfaces compiled with the `/robust` MIDL switch, which adds additional security features to the RPC format strings.

The primary difference is in the correlation descriptors, where robust mode adds additional fields to enhance security:

| Mode | Correlation Descriptor Size | Additional Fields |
|------|----------------------------|------------------|
| Standard | 4 bytes | None |
| Robust | 6 bytes | `NDR_CORRELATION_FLAGS` |

This support allows the decompiler to handle both older and newer RPC interfaces correctly.

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:789](), [RpcDecompiler/internalRpcDecompTypeDefs.h:1038-1039]()

## Error Handling

The decompiler implements error codes and error handling to manage issues that may arise during the decompilation process.

**Decompiler Error Codes**
```mermaid
classDiagram
    class RpcDecompilerErrorCodes_E {
        <<enumeration>>
        RPC_DECOMP_SUCCESS
        RPC_DECOMP_ERROR
        RPC_DECOMP_NULL_PTR
        RPC_DECOMP_NEED_MORE_SOURCE_BYTE
    }
    
    class DECOMP_STATUS {
        <<enumeration>>
        DS_SUCCESS
        DS_ERR
        DS_ERR_IN_DECODE_PROC_HEADER
        DS_ERR_IN_DECODE_PROC_PARAMS
        DS_ERR_INVALID_PARAM
        DS_ERR_UNABLE_TO_READ_MEMORY
        DS_ERR_INVALID_DATA
        DS_ERR_FUNCTION_NOT_PROPERLY_INITIALIZED
    }
    
    RpcDecompilerErrorCodes_E --> DECOMP_STATUS
```

Error handling functions include:
- `RPC_ERROR_FN` - Reports errors
- `RPC_DEBUG_FN` - Provides debug output
- Error status codes returned by decompilation functions

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:78-84](), [RpcDecompiler/IdlFunction.cpp:58-84]()

## Function Naming

The decompiler attempts to recover original function names when possible. If the procedure name table is available, function names are extracted from it. Otherwise, generic names based on procedure indices are generated.

```cpp
void IdlFunction::setName(void* pCtx)
{
    // Generate base name with procedure index
    std::stringstream ss;
    ss << "Proc" << std::dec << this->m_uProcIdx;
    
    // If procedure name table is available, append the original name
    if (pRpcDecompilerCtxt->pRpcDecompilerInfo->ppProcNameTable != NULL &&
        pRpcDecompilerCtxt->pRpcDecompilerInfo->ppProcNameTable[this->m_uProcIdx] != NULL) {
        // Append original name
        m_strFunctionName = ss.str() + std::string("_") + convertedName;
        // Replace invalid characters
        std::replace(m_strFunctionName.begin(), m_strFunctionName.end(), ':', '_');
    } else {
        // Use generic name
        m_strFunctionName = ss.str();
    }
}
```

Sources: [RpcDecompiler/IdlFunction.cpp:87-127]()

---

# Page: MIDL Format Parsing

# MIDL Format Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcDecompiler/IdlFunction.cpp](RpcDecompiler/IdlFunction.cpp)
- [RpcDecompiler/InternalRpcDecompTypeDefs.cpp](RpcDecompiler/InternalRpcDecompTypeDefs.cpp)
- [RpcDecompiler/internalRpcDecompTypeDefs.h](RpcDecompiler/internalRpcDecompTypeDefs.h)

</details>



## Purpose and Scope

This document details the MIDL (Microsoft Interface Definition Language) format parsing system in RpcView. It explains how the RPC decompiler component parses and interprets the binary format strings used by the Windows RPC runtime to represent interfaces, procedures, and types. This parsing enables RpcView to convert compiled RPC interfaces back into human-readable IDL definitions.

For information about how the parsed data is used to generate IDL code, see [IDL Generation](#6.2).

## MIDL Format String Overview

MIDL format strings are binary representations of RPC interface definitions that the Windows RPC runtime uses for marshaling and unmarshaling data between clients and servers. They consist of two main components:

1. **Procedure Format Strings**: Define procedure signatures, parameters, and calling conventions
2. **Type Format Strings**: Define data types used by procedures, including structures, arrays, and pointers

### Format String Memory Layout

```mermaid
graph TD
    subgraph "MIDL_PROC_FORMAT_STRING"
        A["Procedure Headers"] --> B["Parameter Descriptors"]
    end
    
    subgraph "MIDL_TYPE_FORMAT_STRING"
        C["Type Descriptors"] --> D["Base Types"]
        C --> E["Composite Types"]
        E --> F["Structures"]
        E --> G["Arrays"]
        E --> H["Pointers"]
        E --> I["Unions"]
        E --> J["Strings"]
    end
    
    K["RPC Interface"] --> A
    K --> C
    
    class A,B,C,D,E,F,G,H,I,J,K default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:523-530](), [RpcDecompiler/internalRpcDecompTypeDefs.h:537-649]()

## Procedure Format String Parsing

The procedure format string parsing begins with examining the procedure header, which can have different formats depending on whether it uses OI (older format), OIF (newer format), or Win2kExt (extended format) headers.

### Header Types Hierarchy

```mermaid
graph TD
    A["ProcFormatStringHeader_t"] --> B["HeaderID_E"]
    B --> C["oi"]
    B --> D["oif"]
    B --> E["win2kext"]
    
    A --> F["ProcFormatStringHeader_U"]
    F --> G["Oi_Header_t"]
    F --> H["Oif_Header_t"]
    F --> I["Win2kExt_Header_t"]
    
    G --> J["Handle Type"]
    G --> K["OI Flags"]
    G --> L["RPC Flags (optional)"]
    G --> M["Procedure Number"]
    G --> N["Stack Size"]
    
    H --> O["Client Buffer Size"]
    H --> P["Server Buffer Size"]
    H --> Q["Interpreter Flags"]
    H --> R["Number of Parameters"]
    
    I --> S["Extension Version"]
    I --> T["Interpreter Flags2"]
    I --> U["Client Correlation Hint"]
    I --> V["Server Correlation Hint"]
    I --> W["Notify Index"]
    I --> X["Float Double Mask"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U,V,W,X default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:90-362](), [RpcDecompiler/IdlFunction.cpp:132-316]()

### Parameter Descriptor Formats

The parameter descriptors follow the procedure header and describe each parameter or return value of the procedure. There are two formats for parameter descriptors:

1. **OI Format**: Used in older RPC implementations, not supported on 64-bit platforms
2. **OIF Format**: Used in newer RPC implementations, supported on all platforms

```mermaid
graph TD
    A["ProcFormatStringParam_t"] --> B["ParamID_E"]
    B --> C["paramDescrOi"]
    B --> D["paramDescrOif"]
    
    A --> E["fieldEffectiveSize"]
    A --> F["ProcFormatStringParam_U"]
    
    F --> G["ParamDescriptor_oi_t"]
    F --> H["ParamDescriptor_oif_t"]
    
    G --> I["param_direction"]
    G --> J["OiParamType_U"]
    
    H --> K["PARAM_ATTRIBUTES"]
    H --> L["stack_offset"]
    H --> M["OifParamType_U"]
    
    J --> N["OiParamSimpleType_t"]
    J --> O["OiParamComplexType_t"]
    
    M --> P["ParamDescrOifBaseType_t"]
    M --> Q["ParamDescrOifOtherType_t"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:368-518](), [RpcDecompiler/IdlFunction.cpp:320-366]()

### Parsing Process

The procedure format string parsing happens in `IdlFunction::decodeProcHeader` and `IdlFunction::decodeArguments` methods. The process involves:

1. Reading the OI header part
2. Checking for explicit handle descriptions
3. Reading the OIF header part
4. Reading the Win2kExt header part (if present)
5. Decoding each parameter descriptor

The header information provides metadata about the procedure such as the number of parameters, whether it has a return value, and various flags that affect the interpretation of parameters.

Sources: [RpcDecompiler/IdlFunction.cpp:132-366]()

## Type Format String Parsing

Type format strings describe the data types used by RPC procedures. The parsing begins with identifying the type format character (FC_* constants), which determines how to interpret the subsequent bytes.

### Base Types

Base types are simple data types like integers, characters, and floating-point values. They are represented by single-byte type format characters.

| Format Character | Type              |
|------------------|-------------------|
| FC_BYTE (0x1)    | 8-bit integer     |
| FC_CHAR (0x2)    | 8-bit character   |
| FC_SMALL (0x3)   | 8-bit signed int  |
| FC_USMALL (0x4)  | 8-bit unsigned int|
| FC_SHORT (0x6)   | 16-bit signed int |
| FC_USHORT (0x7)  | 16-bit unsigned int|
| FC_LONG (0x8)    | 32-bit signed int |
| FC_ULONG (0x9)   | 32-bit unsigned int|
| FC_FLOAT (0xA)   | 32-bit float      |
| FC_HYPER (0xB)   | 64-bit signed int |
| FC_DOUBLE (0xC)  | 64-bit float      |
| FC_ENUM16 (0xD)  | 16-bit enum       |
| FC_ENUM32 (0xE)  | 32-bit enum       |

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:537-649]()

### Pointer Types

Pointers are represented by specialized descriptors depending on their characteristics (reference pointer, unique pointer, full pointer, etc.).

```mermaid
graph TD
    A["PointerTypeContent_U"] --> B["CommonPtrSimple_t"]
    A --> C["CommonPtrComplex_t"]
    A --> D["InterfacePtrConstantIID_t"]
    A --> E["InterfacePtrNonConstantIID_t"]
    A --> F["ByteCountPtrSimple_t"]
    A --> G["ByteCountPtrComplex_t"]
    
    B --> H["pointerType (FC_RP, FC_UP, etc.)"]
    B --> I["pointer_attributes"]
    B --> J["simple_type"]
    
    C --> K["pointerType"]
    C --> L["pointer_attributes"]
    C --> M["offset_to_complex_description"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:803-886]()

### Array Types

Arrays are described by headers that specify their type, size, and element characteristics.

```mermaid
graph TD
    A["ArrayDescrHeader_U"] --> B["SMFixedSizedArrayHeader_t"]
    A --> C["LGFixedSizedArrayHeader_t"]
    A --> D["ConformantArrayHeader_t"]
    A --> E["ConformantVaryingArrayHeader_t"]
    A --> F["SMVaryingArrayHeader_t"]
    A --> G["LGVaryingArrayHeader_t"]
    A --> H["ComplexArrayHeader_t"]
    
    B --> I["FC_SMFARRAY"]
    C --> J["FC_LGFARRAY"]
    D --> K["FC_CARRAY"]
    E --> L["FC_CVARRAY"]
    F --> M["FC_SMVARRAY"]
    G --> N["FC_LGVARRAY"]
    H --> O["FC_BOGUS_ARRAY"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:996-1136]()

### String Types

Strings have specialized descriptors based on whether they are conformant (size determined at runtime) or non-conformant (fixed size).

```mermaid
graph TD
    A["StringTypeContent_U"] --> B["ConformantStr_t"]
    A --> C["ConformantSizedStr_t"]
    A --> D["NonConformantStr_t"]
    A --> E["NonConfStructStr_t"]
    A --> F["ConfStructStr_t"]
    A --> G["ConfSizedStructStr_t"]
    
    B --> H["FC_C_CSTRING/FC_C_WSTRING"]
    C --> I["FC_C_CSTRING/FC_C_WSTRING + FC_STRING_SIZED"]
    D --> J["FC_CSTRING/FC_WSTRING"]
    E --> K["FC_SSTRING"]
    F --> L["FC_C_SSTRING"]
    G --> M["FC_C_SSTRING + FC_STRING_SIZED"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:1142-1210]()

### Structure Types

Structures are described by headers that specify their type, size, and member layout.

```mermaid
graph TD
    A["Structure Headers"] --> B["SimpleStructHeader_t"]
    A --> C["SimpleWithPtrsStructHeader_t"]
    A --> D["ConfStructHeader_t"]
    A --> E["ConfWithPtrsStructHeader_t"]
    A --> F["ConfVaryingStructHeader_t"]
    A --> G["HardStructHeader_t (not shown in code)"]
    A --> H["ComplexStructHeader_t (not shown in code)"]
    
    B --> I["FC_STRUCT"]
    C --> J["FC_PSTRUCT"]
    D --> K["FC_CSTRUCT"]
    E --> L["FC_CPSTRUCT"]
    F --> M["FC_CVSTRUCT"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:1218-1312]()

### Correlation Descriptors

Correlation descriptors are used to describe relationships between parameters, such as for size_is, length_is, and switch_is attributes.

```mermaid
graph TD
    A["CorrelationDescriptor_U"] --> B["CorrelationDescriptorNonRobust_t"]
    A --> C["CorrelationDescriptorRobust_t"]
    
    B --> D["correlation_type"]
    B --> E["correlation_operator"]
    B --> F["offset"]
    
    C --> G["correlation_type"]
    C --> H["correlation_operator"]
    C --> I["offset"]
    C --> J["NDR_CORRELATION_FLAGS"]
    
    class A,B,C,D,E,F,G,H,I,J default
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:661-796]()

## MIDL Format Parsing Process

The overall MIDL format parsing process in RpcView involves:

1. Identifying the RPC interface to decompile
2. Reading the procedure format strings to understand procedures and parameters
3. Reading the type format strings to understand data types
4. Building an in-memory representation of the interface
5. Converting this representation into human-readable IDL code

### End-to-End Parsing Flow

```mermaid
flowchart TD
    A["IdlFunction::decode"] --> B["setName"]
    A --> C["decodeProcHeader"]
    A --> D["decodeArguments"]
    
    C --> E["Read OI Header"]
    C --> F["Check for Explicit Handle"]
    C --> G["Read OIF Header"]
    C --> H["Read Win2kExt Header if present"]
    
    D --> I["Process Each Parameter"]
    I --> J["IdlType::decode"]
    J --> K["Parse Parameter Descriptor"]
    J --> L["Determine Type"]
    J --> M["Process Type Format String"]
    
    M --> N["Base Type"]
    M --> O["Pointer Type"]
    M --> P["Array Type"]
    M --> Q["String Type"]
    M --> R["Structure Type"]
    M --> S["Union Type"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S default
```

Sources: [RpcDecompiler/IdlFunction.cpp:58-84](), [RpcDecompiler/IdlFunction.cpp:132-366]()

## Key Data Structures

### Procedure Format String Header

The procedure format string header provides information about the procedure, including:

- Handle type (explicit, auto, callback)
- OI flags (object interface, RPC flags, etc.)
- Procedure number
- Stack size
- Interpreter flags
- Number of parameters

```cpp
typedef struct PROC_HEADER_T
{
    OI_HEADER_T            oiHeader;
    ExplicitHandle_t       explicitHandle;
    OIF_HEADER_T           oifheader;
    Win2kExt_Header_t      win2KextHeader;
} PROC_HEADER_T;
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:329-335]()

### Parameter Descriptor (OIF Format)

The OIF parameter descriptor provides information about a procedure parameter, including:

- Parameter attributes (in, out, return, base type, etc.)
- Stack offset
- Type information (either a base type or an offset to a complex type)

```cpp
typedef struct ParamDescriptor_oif_t
{
    PARAM_ATTRIBUTES       paramAttributes;
    unsigned short         stack_offset;
    OifParamType_U         paramType;
} ParamDescriptor_oif_t;
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:478-488]()

## Conclusion

The MIDL Format Parsing system in RpcView is a sophisticated component that interprets the binary format strings used by the Windows RPC runtime. By understanding these format strings, RpcView can decompile compiled RPC interfaces back into human-readable IDL definitions, providing valuable insights for developers and security researchers.

The system supports various RPC interface formats (OI, OIF, Win2kExt) and handles a wide range of data types, from simple base types to complex structures, arrays, and pointers. It also manages correlation relationships between parameters, allowing for accurate decompilation of complex interfaces.

---

# Page: IDL Generation

# IDL Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcDecompiler/IdlFunction.cpp](RpcDecompiler/IdlFunction.cpp)
- [RpcDecompiler/InternalRpcDecompTypeDefs.cpp](RpcDecompiler/InternalRpcDecompTypeDefs.cpp)
- [RpcDecompiler/InternalsRpcUtils.cpp](RpcDecompiler/InternalsRpcUtils.cpp)
- [RpcDecompiler/internalRpcDecompTypeDefs.h](RpcDecompiler/internalRpcDecompTypeDefs.h)

</details>



This document describes the IDL (Interface Definition Language) generation system within RpcView, explaining how the application converts binary RPC interface data into human-readable IDL definitions. For information about the format parsing that precedes this process, see [MIDL Format Parsing](#6.1).

## Overview

The IDL generation subsystem is responsible for converting the internal representation of RPC interfaces, procedures, and types into standard Microsoft Interface Definition Language (MIDL) code that could be compiled with a MIDL compiler. This enables users to understand and interact with RPC interfaces without access to the original source code.

```mermaid
flowchart TD
    subgraph "IDL Generation Process"
        A["RPC Interface Data"] --> B["Decode Procedure Headers"]
        B --> C["Decode Arguments/Parameters"]
        C --> D["Generate Type Definitions"]
        D --> E["Generate Function Declarations"]
        E --> F["Output Complete IDL"]
    end
    
    subgraph "Input Sources"
        G["MIDL_PROC_FORMAT_STRING"] --> A
        H["MIDL_TYPE_FORMAT_STRING"] --> A
        I["Procedure Name Table"] --> A
    end
    
    subgraph "Generated Artifacts"
        F --> J["Interface Definition"]
        F --> K["Procedure Declarations"]
        F --> L["Type Definitions"]
        F --> M["Handle Definitions"]
    end
```

Sources: [RpcDecompiler/IdlFunction.cpp:58-84](), [RpcDecompiler/internalRpcDecompTypeDefs.h:20-62]()

## Core Components

The IDL generation system is built around several key classes that work together to analyze and convert RPC interface data.

```mermaid
classDiagram
    class IdlFunction {
        +string m_strFunctionName
        +PROC_HEADER_T m_ProcHeader
        +list~IdlType~ m_listArg
        +decode(void* pCtx)
        +decodeProcHeader(void* pCtx)
        +decodeArguments(void* pCtx)
        +dump(ostream& o)
    }
    
    class IdlInterface {
        +string m_strInterfaceName
        +list~IdlFunction~ m_listFn
        +generateIDL()
    }
    
    class IdlType {
        +PARAM_ATTRIBUTES paramAttributes
        +bool isReturnArg()
        +bool isInParam()
        +bool isOutParam()
        +decode(void* pCtx)
        +dump(ostream& o)
    }
    
    class TypeToDefine {
        +RVA_T m_rva
        +FC_TYPE m_fcType
        +bool m_bHasRangeOnConf
    }
    
    IdlInterface "1" --> "*" IdlFunction : contains
    IdlFunction "1" --> "*" IdlType : contains
    IdlFunction --> TypeToDefine : uses
```

Sources: [RpcDecompiler/IdlFunction.cpp:10-16](), [RpcDecompiler/InternalRpcDecompTypeDefs.cpp:11-69]()

### Key Data Structures

The system relies on several critical data structures defined in the Windows RPC runtime that are analyzed and converted to IDL:

1. **Procedure Headers** - Contain function metadata including parameter count, calling conventions, and flags
2. **Parameter Descriptors** - Define each parameter's type, direction (in/out), and attributes
3. **Type Format Strings** - Describe complex data types like structures, unions, and arrays

```mermaid
classDiagram
    class PROC_HEADER_T {
        +OI_HEADER_T oiHeader
        +ExplicitHandle_t explicitHandle
        +OIF_HEADER_T oifheader
        +Win2kExt_Header_t win2KextHeader
    }
    
    class OIF_HEADER_T {
        +ushort constant_client_buffer_size
        +ushort constant_server_buffer_size
        +INTERPRETER_OPT_FLAGS interpreter_opt_flag
        +uchar number_of_param
    }
    
    class INTERPRETER_OPT_FLAGS {
        +uchar ServerMustSize : 1
        +uchar ClientMustSize : 1
        +uchar HasReturn : 1
        +uchar HasPipes : 1
        +uchar HasAsyncUuid : 1
        +uchar HasExtensions : 1
        +uchar HasAsyncHandle : 1
    }
    
    class ParamDescriptor_oif_t {
        +PARAM_ATTRIBUTES paramAttributes
        +ushort stack_offset
        +OifParamType_U paramType
    }
    
    class PARAM_ATTRIBUTES {
        +ushort MustSize : 1
        +ushort MustFree : 1
        +ushort IsPipe : 1
        +ushort IsIn : 1
        +ushort IsOut : 1
        +ushort IsReturn : 1
        +ushort IsBasetype : 1
        +ushort IsByValue : 1
        +ushort IsSimpleRef : 1
    }
    
    PROC_HEADER_T --> OIF_HEADER_T
    OIF_HEADER_T --> INTERPRETER_OPT_FLAGS
    PROC_HEADER_T --> ParamDescriptor_oif_t
    ParamDescriptor_oif_t --> PARAM_ATTRIBUTES
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:329-335](), [RpcDecompiler/internalRpcDecompTypeDefs.h:233-245](), [RpcDecompiler/internalRpcDecompTypeDefs.h:418-458]()

## Decoding Process

### Procedure Header Decoding

The first step in generating IDL is decoding the procedure header, which contains essential information about the function's signature and behavior.

```mermaid
flowchart TD
    A["decodeProcHeader"] --> B["Read OI Header"]
    B --> C{"Explicit Handle?"}
    C -->|Yes| D["Read Handle Description"]
    C -->|No| E["Proceed to OIF Header"]
    D --> E
    E --> F{"Has Extensions?"}
    F -->|Yes| G["Read Win2k Extensions"]
    F -->|No| H["Finish"]
    G --> H
```

Sources: [RpcDecompiler/IdlFunction.cpp:132-316]()

Key aspects of the procedure header include:
- Handle type (automatic, explicit, etc.)
- RPC flags
- Procedure number and stack size
- Parameter count and attributes
- Return value information

### Parameter Decoding

After decoding the procedure header, the system analyzes each parameter to determine its type, direction, and other attributes.

```mermaid
flowchart TD
    A["decodeArguments"] --> B["Initialize"]
    B --> C["Loop through parameters"]
    C --> D["Create IdlType for parameter"]
    D --> E["Decode parameter"]
    E --> F["Add to parameter list"]
    F --> G{"More parameters?"}
    G -->|Yes| C
    G -->|No| H["Finish"]
```

Sources: [RpcDecompiler/IdlFunction.cpp:320-366]()

The parameter decoding process handles:
- Basic types (integers, floats, etc.)
- Complex types (structures, unions, arrays)
- Pointers and references
- Direction attributes (in, out, in/out)
- Special attributes (size_is, length_is, etc.)

### IDL Generation

The final step converts the decoded information into properly formatted IDL code.

```mermaid
flowchart TD
    A["dump IDL"] --> B["Generate return type"]
    B --> C["Generate function name"]
    C --> D["Generate parameter list"]
    D --> E{"Has return value?"}
    E -->|Yes| F["Add return parameter"]
    E -->|No| G["Finish function declaration"]
    F --> G
```

Sources: [RpcDecompiler/IdlFunction.cpp:369-451]()

## Special Handling and Edge Cases

### Handle Types

The system supports different handle types used in RPC:

| Handle Type | Code | Description |
|-------------|------|-------------|
| FC_EXPLICIT_HANDLE | 0x00 | Handle is passed explicitly as a parameter |
| FC_BIND_PRIMITIVE | 0x32 | Primitive binding handle |
| FC_BIND_GENERIC | 0x31 | Generic binding handle |
| FC_BIND_CONTEXT | 0x30 | Context binding handle |
| FC_AUTO_HANDLE | 0x33 | Automatic binding handle |
| FC_CALLBACK_HANDLE | 0x34 | Callback binding handle |

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:105-110](), [RpcDecompiler/IdlFunction.cpp:198-248]()

### Type Format Strings

RPC uses format strings to describe data types. The system must interpret these to generate the correct IDL declarations.

| Type Category | Format Character Range | Example Types |
|---------------|------------------------|---------------|
| Simple Types | 0x01-0x0F | FC_BYTE, FC_SHORT, FC_LONG |
| Pointer Types | 0x11-0x14 | FC_RP, FC_UP, FC_FP, FC_OP |
| Structure Types | 0x15-0x1A | FC_STRUCT, FC_PSTRUCT, FC_BOGUS_STRUCT |
| Array Types | 0x1B-0x21 | FC_CARRAY, FC_CVARRAY, FC_SMFARRAY |
| String Types | 0x22-0x29 | FC_C_CSTRING, FC_WSTRING |
| Union Types | 0x2A-0x2B | FC_ENCAPSULATED_UNION, FC_NON_ENCAPSULATED_UNION |

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:537-649]()

### Conformance Descriptors

The system handles conformance descriptors that specify array sizes and other dynamic elements in RPC interfaces.

```mermaid
classDiagram
    class CorrelationDescriptorRobust_t {
        +uchar correlation_type
        +uchar correlation_operator
        +INT16 offset
        +NDR_CORRELATION_FLAGS robust_flags
    }
    
    class NDR_CORRELATION_FLAGS {
        +ushort Early : 1
        +ushort Split : 1
        +ushort IsIidIs : 1
        +ushort DontCheck : 1
        +ushort Ranged : 1
        +ushort Unused : 11
    }
    
    CorrelationDescriptorRobust_t --> NDR_CORRELATION_FLAGS
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:756-786](), [RpcDecompiler/internalRpcDecompTypeDefs.h:695-711]()

## Output Format

The IDL generation produces code in standard MIDL format, including:

1. Interface declaration with UUID and version
2. Type definitions for complex types
3. Function declarations with parameter attributes
4. Handle type declarations

Example output structure:

```
[
uuid(00000000-0000-0000-0000-000000000000),
version(1.0)
]
interface InterfaceName {

    typedef struct {
        // Structure members
    } StructName;
    
    // Function declarations
    void FunctionName(
        [in] TypeName param1,
        [out] TypeName* param2
    );
}
```

Sources: [RpcDecompiler/IdlFunction.cpp:369-451]()

## Formatting and Naming Conventions

The system follows specific conventions when generating IDL:

1. **Function Names**: If the function name is available in the procedure name table, it's used; otherwise, a generic name like "Proc0" is generated based on the procedure index
2. **Parameter Names**: Named based on their stack offset or using pattern-based naming
3. **Type Names**: Complex types receive generated names based on their structure and use
4. **Attributes**: Direction attributes ([in], [out], etc.) are placed before the parameter type

Sources: [RpcDecompiler/IdlFunction.cpp:87-128](), [RpcDecompiler/IdlFunction.cpp:369-451]()

## Integration with RpcView

The IDL generation system integrates with the main RpcView application through the decompilation widget, which displays the generated IDL.

```mermaid
flowchart LR
    A["RpcView GUI"] --> B["DecompilationWidget"]
    B --> C["RpcDecompiler"]
    C --> D["IdlInterface"]
    D --> E["IdlFunction"]
    E --> F["IdlType"]
    
    C -- "Generated IDL" --> B
    B -- "Display" --> A
```

Sources: [RpcDecompiler/IdlFunction.cpp:448-451]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [RpcView/CMakeLists.txt](RpcView/CMakeLists.txt)
- [appveyor.yml](appveyor.yml)

</details>



This document provides a detailed explanation of the build system used in RpcView, including the CMake configuration, continuous integration setup, and the processes for building and packaging the application for different Windows architectures.

## Overview

RpcView employs a CMake-based build system that supports building for both 32-bit (x86) and 64-bit (x64) Windows architectures. The build system includes configuration for Visual Studio projects and AppVeyor continuous integration.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        A["CMakeLists.txt"] --> B["RpcView CMakeLists.txt"]
        A --> C["RpcDecompiler CMakeLists.txt"]
        A --> D["RpcCore CMakeLists.txt"]
        E["appveyor.yml"] --> F["CI/CD Pipeline"]
    end
    
    subgraph "Build Process"
        F --> G["x64 Build"]
        F --> H["x86 Build"]
        
        G --> I["RpcView64.exe"]
        G --> J["x64 Libraries"]
        H --> K["RpcView32.exe"]
        H --> L["x86 Libraries"]
    end
    
    subgraph "Packaging"
        I --> M["windeployqt"]
        J --> M
        M --> N["RpcView64.7z"]
        
        K --> O["windeployqt"]
        L --> O
        O --> P["RpcView32.7z"]
    end
```

Sources: [CMakeLists.txt:1-39](), [appveyor.yml:1-59]()

## CMake Configuration

The main CMake configuration is defined in the root `CMakeLists.txt` file. It sets the project properties, compiler flags, and include directories, and organizes the build structure.

### Project Structure

The RpcView project consists of three main components, each with its own subdirectory and CMakeLists.txt file:

1. **RpcView** - The main application GUI
2. **RpcDecompiler** - The library for decompiling RPC interfaces
3. **RpcCore** - The core functionality for RPC analysis

```mermaid
graph TD
    A["CMakeLists.txt (Root)"] --> B["add_subdirectory(RpcView)"]
    A --> C["add_subdirectory(RpcDecompiler)"]
    A --> D["add_subdirectory(RpcCore)"]
    
    B --> E["RpcView/CMakeLists.txt"]
    C --> F["RpcDecompiler/CMakeLists.txt"]
    D --> G["RpcCore/CMakeLists.txt"]
    
    E --> H["RpcView.exe"]
    F --> I["RpcDecompiler.dll"]
    G --> J["RpcCore.dll"]
```

Sources: [CMakeLists.txt:36-39]()

### Version Configuration

The version information is defined in the root CMakeLists.txt file and is used to generate a header file with version constants.

| Version Component | Value |
|-------------------|-------|
| MAJOR             | 0     |
| MINOR             | 3     |
| RELEASE           | 1     |
| BUILD             | From AppVeyor build number or 0 |

The version information is configured into a header file `RpcViewVersion.h` that is included in the build.

Sources: [CMakeLists.txt:5-18]()

### Compiler and Linker Settings

The build system defines specific compiler and linker flags for both debug and release configurations:

#### Debug Configuration
```
CMAKE_CXX_FLAGS_DEBUG: /W4 /WX /MDd /EHsc /Zi
CMAKE_C_FLAGS_DEBUG:   /W4 /WX /MDd /EHsc /Zi
```

#### Release Configuration
```
CMAKE_CXX_FLAGS_RELEASE: /W4 /WX /O2 /Oi /Ot /Gy /MD /EHsc /MP
CMAKE_C_FLAGS_RELEASE:   /W4 /WX /O2 /Oi /Ot /Gy /MD /EHsc /MP
```

The linker flags are set to optimize the final executable:
```
CMAKE_EXE_LINKER_FLAGS: /INCREMENTAL:NO /OPT:REF /OPT:ICF
```

Sources: [CMakeLists.txt:27-33]()

### Output Paths

The build system defines standard paths for executables and libraries:

```
EXECUTABLE_OUTPUT_PATH: ${PROJECT_BINARY_DIR}/bin
LIBRARY_OUTPUT_PATH:    ${PROJECT_BINARY_DIR}/bin
```

Sources: [CMakeLists.txt:24-25]()

## RpcView Application Configuration

The RpcView main application has its own CMakeLists.txt file that defines the executable and its dependencies.

### Qt Integration

RpcView uses Qt for its GUI, and the CMake configuration includes the necessary settings to find and use Qt libraries:

```
set(CMAKE_INCLUDE_CURRENT_DIR ON)
set(CMAKE_AUTOMOC ON)
find_package(Qt5Widgets)
```

The application links against Qt5Widgets and Qt5WinExtras libraries.

Sources: [RpcView/CMakeLists.txt:7-14](), [RpcView/CMakeLists.txt:50]()

### RpcView Executable Components

The RpcView executable is composed of several source files organized into different categories:

```mermaid
graph TD
    subgraph "RpcView Executable"
        A["RpcView.exe"] --> B["GUI Components"]
        A --> C["Visitor Pattern Classes"]
        A --> D["Common Utilities"]
        A --> E["Core Management"]
    end
    
    subgraph "GUI Components"
        B --> F["MainWindow.cpp"]
        B --> G["DecompilationWidget.cpp"]
        B --> H["EndpointsWidget.cpp"]
        B --> I["InterfacesWidget.cpp"]
        B --> J["ProcessWidget.cpp"]
        B --> K["Other widgets..."]
    end
    
    subgraph "Visitor Pattern Classes"
        C --> L["ConfigurationVisitor.cpp"]
        C --> M["EndpointSelectedVisitor.cpp"]
        C --> N["ProcessSelectedVisitor.cpp"]
        C --> O["RefreshVisitor.cpp"]
        C --> P["Other visitors..."]
    end
    
    subgraph "Common Utilities"
        D --> Q["../RpcCommon/Misc.c"]
        D --> R["../RpcCommon/ntdll.c"]
        D --> S["Pdb.c"]
    end
    
    subgraph "Core Management"
        E --> T["RpcCoreManager.c"]
    end
```

Sources: [RpcView/CMakeLists.txt:16-44]()

## Continuous Integration with AppVeyor

RpcView uses AppVeyor for continuous integration. The configuration is defined in the `appveyor.yml` file.

### Build Configuration

AppVeyor is configured to build RpcView with Visual Studio 2019 but using the v140_xp toolset for Windows XP compatibility.

```mermaid
flowchart TD
    A["appveyor.yml"] --> B["Visual Studio 2019 Image"]
    B --> C["x64 Build"]
    B --> D["x86 Build"]
    
    C --> E["CMake Configure (x64)"] 
    E --> F["v140_xp Toolset"]
    F --> G["Release Build"]
    
    D --> H["CMake Configure (x86)"]
    H --> I["v140_xp Toolset"]
    I --> J["Release Build"]
```

Sources: [appveyor.yml:1-41]()

### Build Process

The AppVeyor build process consists of the following steps for each architecture:

1. Create a build directory
2. Set the Qt path
3. Configure CMake with the appropriate architecture and toolset
4. Build the project in release configuration
5. Package the output files

#### x64 Build Process

```
1. mkdir Build\x64
2. set CMAKE_PREFIX_PATH=C:\Qt\5.15.2\msvc2019_64
3. cmake ..\.. -A x64 -T"v140_xp"
4. cmake --build . --config release
```

#### x86 Build Process

```
1. mkdir Build\x86
2. set CMAKE_PREFIX_PATH=C:\Qt\5.15.2\msvc2019
3. cmake ..\.. -A win32 -T"v140_xp"
4. cmake --build . --config release
```

Sources: [appveyor.yml:3-41]()

### Packaging and Deployment

After building, the binaries are packaged into self-contained directories with all required dependencies:

```mermaid
flowchart TD
    subgraph "x64 Packaging"
        A["x64 Build Artifacts"] --> B["Create RpcView64 Directory"]
        B --> C["Copy .dll and .exe files"]
        C --> D["Run windeployqt"]
        D --> E["Create RpcView64.7z"]
    end
    
    subgraph "x86 Packaging"
        F["x86 Build Artifacts"] --> G["Create RpcView32 Directory"]
        G --> H["Copy .dll and .exe files"]
        H --> I["Run windeployqt"]
        I --> J["Create RpcView32.7z"]
    end
```

For x64:
```
1. mkdir RpcView64
2. copy *.dll RpcView64\
3. copy *.exe RpcView64\
4. C:\Qt\5.15.2\msvc2019_64\bin\windeployqt.exe --release RpcView64\
5. 7z a RpcView64.7z RpcView64
```

For x86:
```
1. mkdir RpcView32
2. copy *.exe RpcView32\
3. copy *.dll RpcView32\
4. C:\Qt\5.15.2\msvc2019\bin\windeployqt.exe --release RpcView32\
5. 7z a RpcView32.7z RpcView32
```

Sources: [appveyor.yml:17-54]()

### Build Artifacts

The AppVeyor configuration defines two artifacts that are uploaded after a successful build:

| Artifact Path | Name |
|---------------|------|
| Build\x64\bin\Release\RpcView64.7z | RpcView64 |
| Build\x86\bin\Release\RpcView32.7z | RpcView32 |

Sources: [appveyor.yml:55-59]()

## Building RpcView Locally

To build RpcView locally, follow these steps:

1. Install CMake (version 3.0.2 or later)
2. Install Qt (version 5.15.2 recommended)
3. Install Visual Studio (2019 recommended)
4. Clone the RpcView repository
5. Create build directories for each architecture
6. Configure and build the project

### Building for x64

```
mkdir Build\x64
cd Build\x64
set CMAKE_PREFIX_PATH=<path_to_qt>\msvc2019_64
cmake ..\.. -A x64 -T"v140_xp"
cmake --build . --config release
```

### Building for x86

```
mkdir Build\x86
cd Build\x86
set CMAKE_PREFIX_PATH=<path_to_qt>\msvc2019
cmake ..\.. -A win32 -T"v140_xp"
cmake --build . --config release
```

## Conclusion

The RpcView build system uses CMake to create a flexible and platform-independent configuration that can generate Visual Studio projects for both x86 and x64 architectures. The AppVeyor CI setup automates the build and packaging process, creating self-contained distributions for easy deployment.

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [RpcView/CMakeLists.txt](RpcView/CMakeLists.txt)

</details>



This document provides a comprehensive guide to the CMake build system used in the RpcView project. It covers the build configuration, project structure, compiler settings, and component organization for building RpcView. For information about the CI/CD pipeline that uses this configuration, see [CI/CD Pipeline](#7.2).

## Overview of CMake in RpcView

RpcView uses CMake as its build system to create a cross-platform build environment that generates native build files for Visual Studio. The build system is responsible for:

1. Configuring project settings and version information
2. Setting up compiler and linker flags
3. Organizing output directories
4. Managing dependencies between components
5. Integrating Qt for the GUI components

```mermaid
flowchart TD
    A["CMake Configuration"] --> B["Generate Build Files"]
    B --> C["Compile Core Libraries"]
    B --> D["Compile RpcDecompiler"]
    B --> E["Compile RpcView Application"]
    C --> F["x86 Libraries"]
    C --> G["x64 Libraries"]
    D --> H["Decompiler x86"]
    D --> I["Decompiler x64"]
    E & F & H --> J["RpcView32.7z"]
    E & G & I --> K["RpcView64.7z"]
```

Sources: [CMakeLists.txt:1-39]()

## Project Structure

The RpcView CMake configuration is organized hierarchically, with a root `CMakeLists.txt` file that includes three main subdirectories:

```mermaid
graph TD
    A["Root CMakeLists.txt"] --> B["RpcView/CMakeLists.txt"]
    A --> C["RpcDecompiler/CMakeLists.txt"]
    A --> D["RpcCore/CMakeLists.txt"]
    
    B --> E["RpcView Executable"]
    C --> F["RpcDecompiler Library"]
    D --> G["RpcCore Library"]
    
    E --> H["Qt Widgets Integration"]
    F --> I["IDL Decompilation"]
    G --> J["x86 Version"]
    G --> K["x64 Version"]
```

Sources: [CMakeLists.txt:37-39]()

## Version Configuration

The RpcView version is defined in the root CMakeLists.txt file with four components:

- Major version (0)
- Minor version (3)
- Release version (1)
- Build number (from AppVeyor or set to 0)

These version components are passed to the source code through a configured header file (`RpcViewVersion.h`).

```mermaid
flowchart LR
    A["CMakeLists.txt"] --> |"configure_file"| B["RpcViewVersion.h.in"]
    B --> C["RpcViewVersion.h"]
    C --> D["RpcView Application"]
```

Sources: [CMakeLists.txt:5-18]()

## Build Settings

### Output Paths

The build system configures specific output paths for executories and libraries:

```
${PROJECT_BINARY_DIR}/bin
```

This ensures that all binary outputs are placed in a consistent location, making it easier to package the application.

Sources: [CMakeLists.txt:24-25]()

### Compiler and Linker Flags

RpcView uses specific compiler flags for debug and release builds:

| Build Type | C/C++ Compiler Flags |
|------------|----------------------|
| Debug | `/W4 /WX /MDd /EHsc /Zi` |
| Release | `/W4 /WX /O2 /Oi /Ot /Gy /MD /EHsc /MP` |

These flags provide:
- High warning levels (`/W4`)
- Warnings as errors (`/WX`)
- Optimization settings for release builds (`/O2 /Oi /Ot /Gy`)
- Debug information in debug builds (`/Zi`)
- Multi-threaded compilation for release builds (`/MP`)

The linker flags disable incremental linking and enable reference and identical COMDAT folding optimizations:

```
/INCREMENTAL:NO /OPT:REF /OPT:ICF
```

Sources: [CMakeLists.txt:27-33]()

## Component Organization

The build system organizes RpcView into three main components:

```mermaid
graph TD
    subgraph "RpcView Project"
        A["RpcView (GUI Application)"]
        B["RpcDecompiler (Library)"]
        C["RpcCore (Library)"]
    end
    
    A --> |"uses"| B
    A --> |"uses"| C
    B --> |"uses"| C
    
    C --> D["Process Inspection"]
    C --> E["RPC Interface Analysis"]
    
    B --> F["Interface Decompilation"]
    
    A --> G["Qt GUI Components"]
    A --> H["Visitor Pattern Classes"]
    A --> I["RpcCoreManager"]
```

Sources: [CMakeLists.txt:37-39]()

## RpcView Application Build

The RpcView application is built as an executable with various source files organized into functional groups:

1. Core application files
2. Widget implementation files
3. Visitor pattern implementation files
4. Common utility files

```mermaid
classDiagram
    class "CMakeLists.txt" {
        <<configuration>>
        +find_package(Qt5Widgets)
        +add_executable(RpcView)
        +target_link_libraries()
    }
    
    class "RpcView Executable" {
        <<target>>
        +Widget Classes
        +Visitor Classes
        +Core Management
        +Main Application
    }
    
    class "Qt Dependencies" {
        <<external>>
        +Qt5Widgets
        +Qt5WinExtras
    }
    
    "CMakeLists.txt" --> "RpcView Executable" : defines
    "CMakeLists.txt" --> "Qt Dependencies" : requires
    "RpcView Executable" --> "Qt Dependencies" : links to
```

Sources: [RpcView/CMakeLists.txt:16-44]()

### Qt Integration

The RpcView application uses Qt for its GUI components. The CMake configuration:

1. Sets up automatic inclusion of build directories
2. Configures automatic MOC (Meta-Object Compiler) processing
3. Finds the Qt5Widgets package
4. Links against Qt5Widgets and Qt5WinExtras libraries

```mermaid
flowchart TD
    A["CMake Qt Configuration"] --> B["CMAKE_INCLUDE_CURRENT_DIR=ON"]
    A --> C["CMAKE_AUTOMOC=ON"]
    A --> D["find_package(Qt5Widgets)"]
    
    E["RpcView target"] --> F["target_link_libraries"]
    F --> G["Qt5::Widgets"]
    F --> H["Qt5WinExtras.lib"]
    
    B & C & D --> E
```

Sources: [RpcView/CMakeLists.txt:7-14](), [RpcView/CMakeLists.txt:50]()

## Compiler Warning Suppression

The RpcView application disables specific compiler warnings that are triggered by external headers:

- C4091: Warnings in ShlObj.h and Dbghelp.h
- C4127: Conditional expression is constant in Qt headers
- C4714: Other warnings

This is configured using the `set_target_properties` CMake command with the `COMPILE_FLAGS` property.

Sources: [RpcView/CMakeLists.txt:47-49]()

## Building RpcView

The complete build process involves these key steps:

```mermaid
flowchart TB
    A["Run CMake"] --> B["Generate Visual Studio Project Files"]
    B --> C["Compile RpcCore (x86 & x64)"]
    B --> D["Compile RpcDecompiler (x86 & x64)"]
    B --> E["Compile RpcView Application"]
    C & D & E --> F["Collect Binaries in /bin Directory"]
    F --> G["Package as RpcView32.7z and RpcView64.7z"]
    
    subgraph "CMake Configuration Files"
        H["Root CMakeLists.txt"]
        I["RpcView/CMakeLists.txt"]
        J["RpcDecompiler/CMakeLists.txt"]
        K["RpcCore/CMakeLists.txt"]
    end
    
    H & I & J & K --> A
```

Sources: [CMakeLists.txt:1-39](), [RpcView/CMakeLists.txt:1-50]()

## Conclusion

The CMake configuration for RpcView establishes a structured build system that organizes the project into logical components, manages dependencies, configures compiler settings, and integrates with Qt for the GUI. This build system enables consistent compilation across different environments and facilitates the packaging of the application for distribution.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/RpcCoreResource.rc](RpcCore/RpcCoreResource.rc)
- [RpcDecompiler/RpcDecompilerResource.rc](RpcDecompiler/RpcDecompilerResource.rc)
- [RpcView/RpcViewResource.rc](RpcView/RpcViewResource.rc)
- [RpcView/RpcViewVersion.h.in](RpcView/RpcViewVersion.h.in)
- [appveyor.yml](appveyor.yml)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for RpcView. It covers the AppVeyor CI configuration, build process, versioning system, and artifact generation for both x64 and x86 architectures. For information about the build system configuration, see [CMake Configuration](#7.1).

## Overview

RpcView uses AppVeyor CI service for automated builds. The CI pipeline automatically compiles the application for both 32-bit and 64-bit architectures, packages the builds with their dependencies, and makes them available as downloadable artifacts.

```mermaid
flowchart TD
    A["GitHub Repository"] --> B["AppVeyor CI"]
    B --> C["Build Configuration"]
    C --> D["Build Process"]
    D --> E["Building for x64"]
    D --> F["Building for x86"]
    E --> G["Packaging (7z)"]
    F --> G
    G --> H["Artifact Publication"]
    H --> I["RpcView64.7z"]
    H --> J["RpcView32.7z"]
```

Sources: [appveyor.yml:1-59]()

## AppVeyor Configuration

The CI pipeline is configured using the `appveyor.yml` file at the root of the repository. The configuration specifies:

- Version format: `0.3.0.{build}`
- Build environment: Visual Studio 2019
- Build script: A series of commands to build both x64 and x86 versions
- Artifacts: Compressed packages containing the built application

Sources: [appveyor.yml:1-4]()

## Build Process

The build process is divided into two main phases: 64-bit build and 32-bit build. Each follows similar steps but with architecture-specific configurations.

### 64-bit Build

```mermaid
flowchart LR
    A["Create Build Directory"] --> B["Configure CMake (x64)"]
    B --> C["Build with CMake"]
    C --> D["Create RpcView64 Directory"]
    D --> E["Copy Binaries"]
    E --> F["Deploy Qt Dependencies"]
    F --> G["Create RpcView64.7z"]
```

The 64-bit build process:

1. Creates a build directory at `Build\x64`
2. Sets up Qt environment for 64-bit (`C:\Qt\5.15.2\msvc2019_64`)
3. Configures CMake with x64 architecture and v140_xp toolset
4. Builds the project in Release configuration
5. Creates a deployment directory named `RpcView64`
6. Copies the built executables and DLLs to the deployment directory
7. Uses `windeployqt` to include necessary Qt dependencies
8. Creates a 7z archive of the deployment directory

Sources: [appveyor.yml:7-28]()

### 32-bit Build

```mermaid
flowchart LR
    A["Create Build Directory"] --> B["Configure CMake (x86)"]
    B --> C["Build with CMake"]
    C --> D["Create RpcView32 Directory"]
    D --> E["Copy Binaries"]
    E --> F["Deploy Qt Dependencies"]
    F --> G["Create RpcView32.7z"]
```

The 32-bit build process:

1. Creates a build directory at `Build\x86`
2. Sets up Qt environment for 32-bit (`C:\Qt\5.15.2\msvc2019`)
3. Configures CMake with Win32 architecture and v140_xp toolset
4. Builds the project in Release configuration
5. Creates a deployment directory named `RpcView32`
6. Copies the built executables and DLLs to the deployment directory
7. Uses `windeployqt` to include necessary Qt dependencies
8. Creates a 7z archive of the deployment directory

Sources: [appveyor.yml:31-54]()

## CMake Configuration

Both build processes use CMake for configuration, with specific toolset and architecture parameters:

| Architecture | CMake Command                        | Qt Path                          |
|--------------|--------------------------------------|----------------------------------|
| x64          | `cmake ..\.. -A x64 -T"v140_xp"`    | C:\Qt\5.15.2\msvc2019_64        |
| x86          | `cmake ..\.. -A win32 -T"v140_xp"`  | C:\Qt\5.15.2\msvc2019           |

The `v140_xp` toolset ensures compatibility with Windows XP, while the architecture parameter (`-A x64` or `-A win32`) specifies the target platform.

Sources: [appveyor.yml:13](), [appveyor.yml:39]()

## Versioning System

```mermaid
graph LR
    A["RpcViewVersion.h.in"] --> B["CMake"]
    B --> C["RpcViewVersion.h"]
    C --> D["Resource Files (.rc)"]
    D --> E["Binary Resources"]
    E --> F["Final Executable"]
```

RpcView uses a versioning system managed through CMake. The version information is defined in template files and incorporated into the build:

1. The version template (`RpcViewVersion.h.in`) contains placeholders for version components
2. CMake replaces these placeholders with actual version numbers during configuration
3. The generated header (`RpcViewVersion.h`) is included in resource files
4. Resource files (.rc) include this version information in the compiled binaries

The version format follows the pattern:
- Major.Minor.Release.Build (e.g., 0.3.0.{build})

Sources: [RpcView/RpcViewVersion.h.in:1-9](), [RpcView/RpcViewResource.rc:25-27](), [RpcCore/RpcCoreResource.rc:24-26](), [RpcDecompiler/RpcDecompilerResource.rc:24-26]()

## Artifacts

The CI pipeline produces two main artifacts:

1. **RpcView64.7z**: Contains the 64-bit version of the application with all dependencies
2. **RpcView32.7z**: Contains the 32-bit version of the application with all dependencies

These artifacts are:
- Created using 7-Zip compression
- Automatically uploaded to AppVeyor
- Available for download from the AppVeyor build page

Sources: [appveyor.yml:55-59]()

## Relationship to Build Components

The CI/CD pipeline interacts with all major components of the RpcView system:

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        A["AppVeyor"]
    end
    
    subgraph "Source Code"
        B["RpcView"]
        C["RpcCore"]
        D["RpcDecompiler"]
    end
    
    subgraph "Build Process"
        E["CMake"]
        F["Build x64"]
        G["Build x86"]
    end
    
    subgraph "Artifacts"
        H["RpcView64.7z"]
        I["RpcView32.7z"]
    end
    
    A -->|"Triggers"| E
    E -->|"Configures"| F
    E -->|"Configures"| G
    B -->|"Input"| E
    C -->|"Input"| E
    D -->|"Input"| E
    F -->|"Produces"| H
    G -->|"Produces"| I
```

Sources: [appveyor.yml:1-59]()

## Component Versioning

Each component of RpcView receives consistent version information during the build process:

| Component      | Version Resource File              | Version Information                        |
|----------------|-----------------------------------|--------------------------------------------|
| RpcView        | RpcViewResource.rc                | Product and file version                    |
| RpcCore        | RpcCoreResource.rc                | "RPC runtime analyzer module" version      |
| RpcDecompiler  | RpcDecompilerResource.rc          | "MS RPC decompilation module" version      |

Sources: [RpcView/RpcViewResource.rc:25-56](), [RpcCore/RpcCoreResource.rc:24-55](), [RpcDecompiler/RpcDecompilerResource.rc:24-55]()

---

# Page: Version Compatibility

# Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcCore/CMakeLists.txt](RpcCore/CMakeLists.txt)
- [RpcCore/RpcCore2_32bits/RpcInternals.h](RpcCore/RpcCore2_32bits/RpcInternals.h)
- [RpcCore/RpcCore2_64bits/RpcInternals.h](RpcCore/RpcCore2_64bits/RpcInternals.h)
- [RpcCore/RpcCore4_32bits/RpcInternals.h](RpcCore/RpcCore4_32bits/RpcInternals.h)
- [RpcCore/RpcCore4_64bits/RpcInternals.h](RpcCore/RpcCore4_64bits/RpcInternals.h)
- [RpcCore/RpcCoreResource.rc](RpcCore/RpcCoreResource.rc)
- [RpcDecompiler/RpcDecompilerResource.rc](RpcDecompiler/RpcDecompilerResource.rc)
- [RpcView/RpcViewResource.rc](RpcView/RpcViewResource.rc)
- [RpcView/RpcViewVersion.h.in](RpcView/RpcViewVersion.h.in)

</details>



## Purpose and Scope

This document details how RpcView achieves compatibility across different Windows versions and architectures. It explains the mechanisms used to detect, adapt to, and support various Windows runtime environments, ensuring proper interpretation of RPC structures regardless of the underlying system.

## Supported Windows Versions and Architecture Matrix

RpcView is designed to work with multiple Windows versions and both 32-bit and 64-bit architectures. The table below summarizes the supported combinations:

| Windows Version | 32-bit (x86) | 64-bit (x64) | WOW64 (32-bit on 64-bit) |
|-----------------|--------------|--------------|--------------------------|
| Windows 7 SP1   | ✓            | ✓            | ✓                        |
| Windows 10      | ✓            | ✓            | ✓                        |
| Windows 11      | ✓            | ✓            | ✓                        |

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:28-40](), [RpcCore/RpcCore2_64bits/RpcInternals.h:27-33](), [RpcCore/RpcCore4_32bits/RpcInternals.h:76-89](), [RpcCore/RpcCore4_64bits/RpcInternals.h:76-81]()

## Version Detection Architecture

RpcView employs a sophisticated version detection system to identify the specific Windows runtime it's analyzing and load the appropriate core module.

```mermaid
flowchart TB
    A["RpcView Application"] --> B["RpcCoreManager"]
    
    B -- "Windows Version\nDetection" --> C{"Runtime\nVersion Check"}
    
    C -- "Windows 7 SP1" --> D{"Architecture\nCheck"}
    C -- "Windows 10/11" --> E{"Architecture\nCheck"}
    
    D -- "32-bit" --> F["RpcCore2_32bits"]
    D -- "64-bit" --> G["RpcCore2_64bits"]
    
    E -- "32-bit" --> H["RpcCore4_32bits"]
    E -- "64-bit" --> I["RpcCore4_64bits"]
    
    F --> J["Load Appropriate\nStructure Definitions"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Access RPC\nStructures in Memory"]
```

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:8-28](), [RpcCore/RpcCore2_64bits/RpcInternals.h:7-27](), [RpcCore/RpcCore4_32bits/RpcInternals.h:7-77](), [RpcCore/RpcCore4_64bits/RpcInternals.h:7-77]()

## Runtime Version Detection Mechanism

At the core of RpcView's compatibility system is the `RPC_CORE_RUNTIME_VERSION` array, which defines the specific build numbers for each supported Windows version. These version numbers allow RpcView to precisely identify the exact runtime it's analyzing.

```mermaid
classDiagram
    class "RPC_CORE_RUNTIME_VERSION Array" {
        +RPC Version Map
        +Maps Windows builds to internal IDs
    }
    
    class "Windows 7 Versions" {
        +0x600011DB04001LL (6.1.7600.16385)
        +0x600011DB1446ALL (6.1.7601.17514)
        +0x600011DB1471DLL (6.1.7601.18205)
        +More specific builds...
    }
    
    class "Windows 10/11 Versions" {
        +0x6000324D70000LL (6.3.9431.0000)
        +0x6000325804000LL (6.3.9600.16384)
        +0xA000028004000LL (10.0.10240.16384)
        +0xA000055F00001LL (10.0.22000.1)
        +More specific builds...
    }
    
    "RPC_CORE_RUNTIME_VERSION Array" --> "Windows 7 Versions"
    "RPC_CORE_RUNTIME_VERSION Array" --> "Windows 10/11 Versions"
```

For Windows 10/11, RpcView has extensive version mappings that identify specific builds, from early Windows 10 releases like 10.0.10240.16384 to Windows 11 (10.0.22000.1) and beyond. Each version number represents a specific build where the internal RPC structures might have changed.

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:8-28](), [RpcCore/RpcCore4_32bits/RpcInternals.h:7-77]()

## Architecture Support

RpcView includes specific handling for different architecture scenarios:

### Native Architecture Support

Each RpcCore module is designed for a specific architecture:
- RpcCore2_32bits: Native 32-bit for Windows 7
- RpcCore2_64bits: Native 64-bit for Windows 7
- RpcCore4_32bits: Native 32-bit for Windows 10/11
- RpcCore4_64bits: Native 64-bit for Windows 10/11

### WOW64 Support

WOW64 (Windows 32-bit on Windows 64-bit) requires special handling due to pointer size and memory layout differences. RpcView includes specific adaptations for WOW64 environments:

```mermaid
flowchart LR
    subgraph "64-bit Windows"
        A["64-bit Process"] --> B["64-bit RpcCore\n(Standard Pointers)"]
        C["32-bit Process\n(WOW64)"] --> D["32-bit WOW64 RpcCore\n(Special __ptr32 Pointers)"]
    end
    
    subgraph "32-bit Windows"
        E["32-bit Process"] --> F["32-bit RpcCore\n(Standard Pointers)"]
    end
```

The key difference in WOW64 handling is in the pointer definitions:

```
// For WOW64 environments:
#define PTR_T *__ptr32  // Special pointer type for WOW64
#define ULONG_PTR_T ULONG  // 32-bit size on 64-bit system

// For native environments:
#define ULONG_PTR_T ULONG_PTR
#define PTR_T *
```

Sources: [RpcCore/RpcCore2_32bits/RpcInternals.h:31-40](), [RpcCore/RpcCore4_32bits/RpcInternals.h:80-89](), [RpcCore/RpcCore4_64bits/RpcInternals.h:79-83]()

## RPC Structure Adaptation

One of the most critical aspects of version compatibility is adapting to the different memory layouts of RPC structures across Windows versions and architectures.

### Structure Layout Differences

The core RPC structures (`RPC_SERVER_T`, `RPC_INTERFACE_T`, and `RPC_ADDRESS_T`) have different field offsets and sizes depending on the Windows version and architecture. For example:

```mermaid
classDiagram
    class "RPC_SERVER_T (Windows 7 64-bit)" {
        +MUTEX_T Mutex
        +ULONG __bIslistening
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +Fields specific to Win7 x64...
    }
    
    class "RPC_SERVER_T (Windows 10/11 64-bit)" {
        +MUTEX_T Mutex
        +ULONG __bIslistening
        +ULONG bIsListening
        +ULONG MinimumCallThreads
        +Additional fields for Win10/11...
    }
    
    class "RPC_SERVER_T (Windows 10/11 32-bit)" {
        +MUTEX_T MUTEX
        +BOOL _bIslistening
        +BOOL bIsListening
        +ULONG MinimumCallThreads
        +WOW64-specific layout...
    }
```

The exact structure definitions vary significantly between versions to account for changes in the Windows RPC runtime. These precise definitions allow RpcView to correctly interpret the memory layout of RPC structures regardless of the Windows version.

Sources: [RpcCore/RpcCore2_64bits/RpcInternals.h:42-74](), [RpcCore/RpcCore4_64bits/RpcInternals.h:87-122](), [RpcCore/RpcCore4_32bits/RpcInternals.h:94-124]()

## Module Selection and Loading

RpcView uses a dynamic module selection process at runtime to load the appropriate RpcCore module based on the detected Windows version and architecture:

```mermaid
sequenceDiagram
    participant RV as "RpcView"
    participant RM as "RpcCoreManager"
    participant WinAPI as "Windows API"
    participant RC as "RpcCore Module"
    
    RV->>RM: Initialize
    RM->>WinAPI: GetVersionEx()
    WinAPI-->>RM: Windows Version Info
    
    RM->>WinAPI: IsWow64Process()
    WinAPI-->>RM: Architecture Info
    
    RM->>RM: Select appropriate module
    RM->>WinAPI: LoadLibrary(RpcCore_X_YYbits.dll)
    WinAPI-->>RM: Module Handle
    
    RM->>RC: Initialize RpcCore
    RC->>RC: Set up internal structures
    RC->>RC: Load runtime version map
    RC-->>RM: Initialization result
    
    RM-->>RV: RpcCore ready
```

The build system (CMake) compiles the appropriate modules based on the target architecture:

```cmake
if(${CMAKE_GENERATOR} MATCHES "Win64" OR ${CMAKE_GENERATOR_PLATFORM} MATCHES "x64")
    AddRpcCore(${Dir})
else(${CMAKE_GENERATOR} MATCHES "Win64" OR ${CMAKE_GENERATOR_PLATFORM} MATCHES "x64")
    if(${Dir} MATCHES "32bits")
        AddRpcCore(${Dir})
    endif(${Dir} MATCHES "32bits")
endif(${CMAKE_GENERATOR} MATCHES "Win64" OR ${CMAKE_GENERATOR_PLATFORM} MATCHES "x64")
```

Sources: [RpcCore/CMakeLists.txt:26-32]()

## Adding Support for New Windows Versions

To support new Windows versions, the following steps are required:

1. Add new version identifiers to the `RPC_CORE_RUNTIME_VERSION` array
2. Update the structure definitions if the memory layout has changed
3. Test with the new Windows version to ensure compatibility

The version numbers in the `RPC_CORE_RUNTIME_VERSION` array use a specific format that encodes the Windows version and build number:

- For Windows 7: `0x600011DBxxxxxx`
- For Windows 10/11: `0xA0000xxxxxxxx`

Where the last six digits represent the build number.

Sources: [RpcCore/RpcCore4_64bits/RpcInternals.h:7-77](), [RpcCore/RpcCore2_64bits/RpcInternals.h:7-27]()

## Version Information in Build System

The RpcView application and its modules include version information embedded in the resources:

```
FILEVERSION    _RPCVIEW_VERSION_MAJOR_,_RPCVIEW_VERSION_MINOR_,_RPCVIEW_VERSION_RELEASE_,_RPCVIEW_VERSION_BUILD_
PRODUCTVERSION _RPCVIEW_VERSION_MAJOR_,_RPCVIEW_VERSION_MINOR_,_RPCVIEW_VERSION_RELEASE_,_RPCVIEW_VERSION_BUILD_
```

These version numbers are defined in `RpcViewVersion.h.in` and are configured through CMake:

```
#define _RPCVIEW_VERSION_MAJOR_     @RPCVIEW_VERSION_MAJOR@
#define _RPCVIEW_VERSION_MINOR_     @RPCVIEW_VERSION_MINOR@
#define _RPCVIEW_VERSION_RELEASE_   @RPCVIEW_VERSION_RELEASE@
#define _RPCVIEW_VERSION_BUILD_     @RPCVIEW_VERSION_BUILD@
```

Sources: [RpcView/RpcViewVersion.h.in:4-8](), [RpcView/RpcViewResource.rc:25-27](), [RpcCore/RpcCoreResource.rc:24-26](), [RpcDecompiler/RpcDecompilerResource.rc:24-26]()

## Conclusion

RpcView's version compatibility system is a key feature that allows it to accurately interpret RPC structures across different Windows versions and architectures. By maintaining specific modules for each supported combination and precisely mapping Windows build numbers to internal structure layouts, RpcView can provide accurate analysis of RPC interfaces regardless of the underlying system.
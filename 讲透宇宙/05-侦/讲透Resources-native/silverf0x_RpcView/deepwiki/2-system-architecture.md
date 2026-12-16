<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 2 System Architecture · fetched 2026-11-16 -->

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


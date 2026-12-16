<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 1 Overview · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 4 RpcCore · fetched 2026-11-16 -->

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


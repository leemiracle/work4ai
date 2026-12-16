<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 3 RPC Core Data Structures · fetched 2026-11-16 -->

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


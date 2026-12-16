<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 5 Process Analysis · fetched 2026-11-16 -->

# Process Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ApiReader.cpp](Scylla/ApiReader.cpp)
- [Scylla/ApiReader.h](Scylla/ApiReader.h)
- [Scylla/ProcessAccessHelp.cpp](Scylla/ProcessAccessHelp.cpp)
- [Scylla/ProcessAccessHelp.h](Scylla/ProcessAccessHelp.h)

</details>



Process analysis forms the foundation of Scylla's reverse engineering capabilities. This system is responsible for attaching to target processes, enumerating their loaded modules, resolving API addresses, and providing low-level memory access operations. The process analysis engine enables all higher-level functionality including IAT discovery, import reconstruction, and code analysis.

For information about IAT-specific analysis operations, see [IAT Discovery and Search](#6.1). For details on PE file parsing and manipulation, see [PE File Operations](#7).

## Core Architecture

The process analysis system consists of two primary components that work together to provide comprehensive process introspection capabilities:

### Process Analysis Components

```mermaid
graph TB
    subgraph "Process Analysis Engine"
        PAH["ProcessAccessHelp<br/>Memory & Process Access"]
        AR["ApiReader<br/>API Resolution & Module Parsing"]
    end
    
    subgraph "Data Structures"
        ML["moduleList<br/>vector&lt;ModuleInfo&gt;"]
        AL["apiList<br/>hash_multimap&lt;DWORD_PTR, ApiInfo*&gt;"]
        MTL["moduleThunkList<br/>map&lt;DWORD_PTR, ImportModuleThunk&gt;"]
    end
    
    subgraph "Target Process"
        TP["Target Process<br/>hProcess handle"]
        TM["Target Modules<br/>DLLs & Executables"]
        ET["Export Tables<br/>API Information"]
    end
    
    subgraph "External Dependencies"
        DIST["DiStorm<br/>Disassembly Engine"]
        NAPI["NativeWinApi<br/>Low-level APIs"]
    end
    
    PAH --> TP
    PAH --> TM
    PAH --> ML
    PAH --> DIST
    PAH --> NAPI
    
    AR --> PAH
    AR --> ET
    AR --> AL
    AR --> MTL
    
    TP --> TM
    TM --> ET
    
    style PAH fill:#e8f5e8
    style AR fill:#f3e5f5
    style ML fill:#fff3e0
    style AL fill:#fff3e0
```

**Sources:** [Scylla/ProcessAccessHelp.h:81-230](), [Scylla/ApiReader.h:11-75]()

The `ProcessAccessHelp` class provides the foundational layer for all process interaction, while `ApiReader` builds upon this foundation to extract and organize API information from loaded modules.

## Process Access Management

### Process Handle Operations

The system manages target process access through a centralized handle management system:

| Function | Purpose | Location |
|----------|---------|----------|
| `openProcessHandle` | Opens handle with comprehensive access rights | [ProcessAccessHelp.cpp:30-69]() |
| `NativeOpenProcess` | Native API process opening with error handling | [ProcessAccessHelp.cpp:71-94]() |
| `closeProcessHandle` | Cleanup and resource management | [ProcessAccessHelp.cpp:96-107]() |

The process handle is opened with extensive permissions (`PROCESS_CREATE_THREAD|PROCESS_VM_OPERATION|PROCESS_QUERY_INFORMATION|PROCESS_VM_READ|PROCESS_VM_WRITE|PROCESS_SUSPEND_RESUME|PROCESS_TERMINATE`) to support all analysis operations.

**Sources:** [Scylla/ProcessAccessHelp.cpp:30-107]()

### Memory Access Operations

ProcessAccessHelp provides robust memory reading capabilities with fault tolerance:

```mermaid
flowchart TD
    MR["readMemoryFromProcess()"] 
    MPR["readMemoryPartlyFromProcess()"]
    VQ["VirtualQueryEx()"]
    VP["VirtualProtectEx()"]
    RPM["ReadProcessMemory()"]
    
    MR --> RPM
    RPM -->|Fails| VP
    VP --> RPM
    
    MPR --> VQ
    VQ --> RPM
    VQ -->|No Access| ZM["ZeroMemory()"]
    
    subgraph "Memory Protection Handling"
        VP
        ZM
    end
    
    subgraph "Core Reading Functions"
        RPM
        VQ
    end
    
    style MR fill:#e8f5e8
    style MPR fill:#f3e5f5
```

**Sources:** [Scylla/ProcessAccessHelp.cpp:109-257]()

The `readMemoryPartlyFromProcess` function [ProcessAccessHelp.cpp:109-177]() handles cases where memory regions have different protection levels by using `VirtualQueryEx` to examine each memory region and zero-filling inaccessible areas.

## Module Discovery and Enumeration

### Module Information Structure

The `ModuleInfo` class encapsulates essential module metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `fullPath` | `WCHAR[MAX_PATH]` | Complete module file path |
| `modBaseAddr` | `DWORD_PTR` | Module base address in memory |
| `modBaseSize` | `DWORD` | Module size in memory |
| `isAlreadyParsed` | `bool` | Parsing state tracking |
| `priority` | `int` | Module priority for API resolution |
| `apiList` | `vector<ApiInfo*>` | Discovered APIs in module |

**Sources:** [Scylla/ProcessAccessHelp.h:21-66]()

### Module Enumeration Process

```mermaid
sequenceDiagram
    participant GI as "getProcessModules()"
    participant EPM as "EnumProcessModules()"
    participant GMF as "GetMappedFileNameW()"
    participant DNR as "DeviceNameResolver"
    participant ML as "moduleList"
    
    GI->>EPM: Get module handles
    EPM-->>GI: HMODULE array
    
    loop For each module
        GI->>GMF: Get mapped filename
        GMF-->>GI: Device path
        GI->>DNR: Resolve device name
        DNR-->>GI: Standard path
        GI->>ML: Add ModuleInfo
    end
```

**Sources:** [Scylla/ProcessAccessHelp.cpp:654-707]()

The enumeration process starts at index 1 to skip the main executable module, focusing on loaded DLLs. Each module's size is calculated using `getSizeOfImageProcess` which handles both native queries and manual memory region walking.

## API Resolution System

### API Discovery Architecture

The `ApiReader` class implements a sophisticated API resolution system that builds comprehensive lookup tables:

```mermaid
graph TB
    subgraph "API Reading Process"
        RAFML["readApisFromModuleList()"]
        PM["parseModule()"]
        PET["parseExportTable()"]
    end
    
    subgraph "Module Parsing Methods"
        PMWP["parseModuleWithProcess()"]
        PMWOP["parseModuleWithOwnProcess()"]
        PMWM["parseModuleWithMapping()"]
    end
    
    subgraph "API Storage"
        AL["apiList<br/>hash_multimap"]
        MINAPI["minApiAddress"]
        MAXAPI["maxApiAddress"]
    end
    
    subgraph "Export Table Parsing"
        AOF["AddressOfFunctions"]
        AON["AddressOfNames"] 
        AONO["AddressOfNameOrdinals"]
        FA["Forwarded APIs"]
    end
    
    RAFML --> PM
    PM --> PMWP
    PM --> PMWOP  
    PM --> PMWM
    
    PMWP --> PET
    PMWOP --> PET
    PMWM --> PET
    
    PET --> AOF
    PET --> AON
    PET --> AONO
    PET --> FA
    
    PET --> AL
    PET --> MINAPI
    PET --> MAXAPI
    
    style RAFML fill:#e8f5e8
    style AL fill:#fff3e0
```

**Sources:** [Scylla/ApiReader.cpp:18-49](), [Scylla/ApiReader.cpp:51-76]()

### Export Table Analysis

The export table parsing process extracts API information using multiple data arrays:

| Array | Purpose | Processing |
|-------|---------|------------|
| `AddressOfFunctions` | RVAs of exported functions | Maps ordinals to addresses |
| `AddressOfNames` | RVAs of function name strings | Provides name-to-ordinal mapping |
| `AddressOfNameOrdinals` | Ordinal indices | Links names to function addresses |

**Sources:** [Scylla/ApiReader.cpp:381-458]()

### API Priority System

Modules are assigned priority levels to resolve conflicts when multiple modules export the same API:

```mermaid
graph LR
    subgraph "Priority Levels"
        P2["Priority 2<br/>kernel32.dll"]
        P1["Priority 1<br/>Normal Modules"]
        P0["Priority 0<br/>ntdll.dll<br/>shlwapi.dll<br/>ShimEng.dll"]
        PN1["Priority -1<br/>kernelbase.dll"]
    end
    
    subgraph "API Resolution Logic"
        HA["High Priority + Name"]
        UA["Unicode/ANSI Name"]
        NU["No Underscore"]
        ANY["Any Available"]
    end
    
    P2 --> HA
    P1 --> HA
    P0 --> HA
    PN1 -.-> |"Excluded"| HA
    
    HA --> UA
    UA --> NU
    NU --> ANY
    
    style P2 fill:#e8f5e8
    style PN1 fill:#ffebee
```

**Sources:** [Scylla/ApiReader.cpp:640-673](), [Scylla/ApiReader.cpp:680-763]()

### Forwarded API Handling

The system handles API forwarding, including Windows 7+ API sets:

1. **Standard Forwarding**: APIs that redirect to other modules using `DLL.Function` format
2. **API Sets**: Special handling for `API-*` and `EXT-*` prefixed modules
3. **Circular Dependencies**: Detection and prevention of infinite parsing loops

**Sources:** [Scylla/ApiReader.cpp:114-233]()

## Memory Analysis Capabilities

### Disassembly Integration

ProcessAccessHelp integrates with the DiStorm disassembly engine for code analysis:

| Function | Purpose | Engine |
|----------|---------|--------|
| `disassembleMemory` | High-level instruction decoding | DiStorm `distorm_decode` |
| `decomposeMemory` | Low-level instruction decomposition | DiStorm `distorm_decompose` |
| `findPattern` | Binary pattern searching | Custom implementation |

**Sources:** [Scylla/ProcessAccessHelp.cpp:259-346]()

### File I/O Operations

The system provides comprehensive file operations for PE analysis:

```mermaid
graph TB
    subgraph "File Operations"
        FH["File Handle Management"]
        FM["File Mapping Operations"]
        RW["Read/Write Operations"]
    end
    
    subgraph "Mapping Types"
        CFMVR["createFileMappingViewRead()"]
        CFMVF["createFileMappingViewFull()"]
    end
    
    subgraph "I/O Functions"
        RMF["readMemoryFromFile()"]
        WMF["writeMemoryToFile()"]
        WMTF["writeMemoryToNewFile()"]
    end
    
    FH --> FM
    FH --> RW
    
    FM --> CFMVR
    FM --> CFMVF
    
    RW --> RMF
    RW --> WMF
    RW --> WMTF
    
    style FH fill:#e8f5e8
    style FM fill:#f3e5f5
    style RW fill:#fff3e0
```

**Sources:** [Scylla/ProcessAccessHelp.cpp:566-624](), [Scylla/ProcessAccessHelp.cpp:396-524]()

## Integration Points

The process analysis system serves as the foundation for other Scylla components:

- **IAT Search**: Uses API lookup tables and memory reading capabilities
- **Import Reconstruction**: Leverages module enumeration and API resolution
- **Plugin System**: Utilizes process access for DLL injection
- **PE Operations**: Employs file mapping and memory operations

The static nature of key data members (`hProcess`, `moduleList`, `apiList`) enables system-wide access to process analysis results while maintaining centralized state management.

**Sources:** [Scylla/ProcessAccessHelp.h:85-94](), [Scylla/ApiReader.h:14-19]()

---


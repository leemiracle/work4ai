<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/NtRays · page 3 NT System Call Analysis · fetched 2026-11-16 -->

# NT System Call Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nt_syscalls.cpp](nt_syscalls.cpp)
- [nt_syscalls.hpp](nt_syscalls.hpp)
- [nt_syscalls.inc](nt_syscalls.inc)

</details>



This document covers the NT system call analysis subsystem, which is responsible for identifying and mapping Windows kernel system calls to their corresponding API signatures and parameters. The subsystem combines static API definitions with runtime PE file analysis to provide accurate syscall-to-API mappings for the decompiler.

For information about how these mappings are used during microcode processing, see [Core Plugin Implementation](#2). For details about the code generation tooling that creates the static definitions, see [Code Generation and Tooling](#3.3).

## Core Data Structures

The NT system call analysis subsystem is built around three primary data structures that handle API identification and mapping.

### API Descriptor Structure

The `nt_api_descriptor` structure represents a complete Windows NT API definition with its signature information:

```mermaid
classDiagram
    class nt_api_descriptor {
        +const char* api_name
        +const char* return_type_name
        +vector~argument_descriptor~ arguments
        +arguments_to_string() string
        +to_string() string
    }
    
    class argument_descriptor {
        +const char* type_name
        +const char* name
    }
    
    nt_api_descriptor --> argument_descriptor : contains
```

**Sources:** [nt_syscalls.hpp:8-43]()

### API Identification System

The `nt_api_id_t` structure provides a unified way to reference both defined and undefined APIs:

```mermaid
graph TD
    A["nt_api_id_t"] --> B{"id <= nt_api_descriptors.size()"}
    B -->|Yes| C["get_descriptor()"]
    B -->|No| D{"id <= total_apis"}
    D -->|Yes| E["get_missing()"]
    D -->|No| F["nullptr"]
    
    C --> G["nt_api_descriptors[id-1]"]
    E --> H["nt_missing_apis[offset]"]
```

**Sources:** [nt_syscalls.hpp:45-58](), [nt_syscalls.cpp:8-20]()

### Syscall Mapping Structure

The `nt_syscall_map_t` structure manages the mapping between syscall IDs and API definitions for both regular NT syscalls and Win32k graphics syscalls:

| Field | Purpose | ID Range |
|-------|---------|----------|
| `nt` | Regular NT syscalls | 0x0000-0x0FFF |
| `win32k` | Win32k graphics syscalls | 0x1000-0x1FFF |

**Sources:** [nt_syscalls.hpp:60-122]()

## Static API Definitions

The system maintains a comprehensive database of Windows NT API definitions through statically generated data structures.

### Generated API Database

The static definitions are contained in `nt_syscalls.inc`, which provides:

- **2,217 APIs** parsed from j00ru syscall presets
- **926 APIs** parsed from Windows header files  
- **1,328 missing API definitions** (names only, no signatures)
- **37 APIs missing from presets** but present in headers

```mermaid
graph TB
    A["j00ru Presets<br/>2217 APIs"] --> D["nt_api_descriptors[]<br/>Complete Definitions"]
    B["Header Files<br/>926 APIs"] --> D
    C["Missing APIs<br/>1328 Names"] --> E["nt_missing_apis[]<br/>Name-only Entries"]
    
    D --> F["nt_api_id_t.get_descriptor()"]
    E --> G["nt_api_id_t.get_missing()"]
    
    F --> H["Full API Signature"]
    G --> I["API Name Only"]
```

**Sources:** [nt_syscalls.inc:1-7](), [nt_syscalls.hpp:126-128]()

## Runtime Syscall Extraction

The subsystem dynamically extracts syscall mappings from Windows PE files at runtime to handle version-specific differences.

### PE File Analysis Process

The `extract_syscall_ids()` function performs safe analysis of ntdll.dll and win32u.dll to build runtime syscall maps:

```mermaid
flowchart TD
    A["PE File Input"] --> B["image_view Constructor"]
    B --> C["Validate PE Structure"]
    C --> D{"Valid PE?"}
    D -->|No| E["Return Empty Map"]
    D -->|Yes| F["Locate Export Directory"]
    
    F --> G["Parse Export Table"]
    G --> H["Sort Exports by RVA"]
    H --> I{"Export Name Prefix"}
    I -->|"Zw"| J["NT Syscalls<br/>ID Base: 0x0000"]
    I -->|"Nt"| K["Win32k Syscalls<br/>ID Base: 0x1000"]
    
    J --> L["Map to API Definitions"]
    K --> L
    L --> M["Build nt_syscall_map_t"]
```

**Sources:** [nt_syscalls.cpp:122-201]()

### Safe PE Parsing Implementation

The `image_view` class provides bounds-checked access to PE file structures:

```mermaid
classDiagram
    class image_view {
        -vector~uint8_t~ buffer
        +data() win::image_x64_t*
        +contains_range(offset, size) bool
        +at~T~(offset) T*
        +check_pointer(ptr, size) bool
        +valid() bool
        +resolve_rva~T~(rva, size) T*
    }
    
    class export_analysis {
        +rvas uint32_t*
        +names uint32_t*
        +ordinals uint16_t*
        +sorted_exports map
    }
    
    image_view --> export_analysis : "analyzes"
```

The validation process ensures:
- Valid DOS and NT headers
- Correct magic numbers (`NT_HDR_MAGIC`, `OPT_HDR64_MAGIC`)
- Proper data directory bounds
- Section table integrity

**Sources:** [nt_syscalls.cpp:41-120]()

### Syscall ID Assignment Logic

The extraction process handles both standard NT syscalls and Win32k graphics syscalls with different ID assignment schemes:

| DLL Type | Prefix | ID Base | Detection Method |
|----------|--------|---------|------------------|
| ntdll.dll | "Zw" | 0x0000 | Default |
| win32u.dll | "Nt" | 0x1000 | Presence of `NtGdiGetPixel` |

**Sources:** [nt_syscalls.cpp:154-200]()

## System Integration

The NT system call analysis integrates with the broader plugin architecture through persistent storage and runtime API resolution.

### Data Serialization and Storage

The `nt_syscall_map_t` structure supports binary serialization for persistent storage:

```mermaid
sequenceDiagram
    participant P as "Plugin"
    participant S as "nt_syscall_map_t"
    participant N as "Netnode Storage"
    
    P->>S: serialize()
    S->>S: Pack header + vectors
    S->>P: Binary blob
    P->>N: Store blob
    
    Note over P,N: Later session
    
    N->>P: Retrieve blob
    P->>S: deserialize(blob)
    S->>S: Unpack header + vectors
    S->>P: Ready for use
```

The serialization format uses a compact binary layout:
- 2 bytes: NT syscall count
- 2 bytes: Win32k syscall count  
- Variable: NT syscall API IDs
- Variable: Win32k syscall API IDs

**Sources:** [nt_syscalls.hpp:85-121]()

### Integration with Plugin Architecture

The syscall analysis subsystem provides the foundation for the plugin's microcode transformation capabilities:

```mermaid
graph TB
    A["Static Definitions<br/>nt_syscalls.inc"] --> D["Runtime Maps<br/>nt_syscall_map_t"]
    B["PE File Analysis<br/>extract_syscall_ids()"] --> D
    C["Persistent Storage<br/>Netnode"] --> D
    
    D --> E["syscall_lifter<br/>Microcode Transform"]
    D --> F["User Interface<br/>Manual Override"]
    D --> G["syscall_optimizer<br/>ID Deduction"]
    
    E --> H["Enhanced Decompilation"]
    F --> H
    G --> H
```

**Sources:** [nt_syscalls.hpp:124](), [nt_syscalls.cpp:122]()

---


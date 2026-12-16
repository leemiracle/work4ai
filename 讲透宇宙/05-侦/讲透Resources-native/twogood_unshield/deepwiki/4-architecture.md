<!-- source: DeepWiki mcp.deepwiki.com · repo twogood/unshield · page 4 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/internal.h](lib/internal.h)

</details>



This document provides a technical overview of unshield's internal architecture and design decisions. It covers the core library structure, internal data representations, and the relationships between major subsystems.

For information about the public API interface, see [Public Interface](#3.1). For details about specific file format structures, see [File Format Support](#4.3). For build system architecture, see [Build System](#5.1).

## System Overview

The unshield project follows a layered architecture with clear separation between the user interface layer, core library functionality, and platform abstraction layers. The design emphasizes modularity and extensibility while maintaining compatibility across different InstallShield cabinet versions.

### Core Architecture Layers

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["unshield CLI<br/>src/unshield.c"]
        DEOBF["unshield-deobfuscate<br/>src/unshield-deobfuscate.c"]
    end
    
    subgraph "Public API Layer"
        PUBAPI["libunshield.h<br/>Public Interface"]
    end
    
    subgraph "Core Library Layer"
        CORE["libunshield.c<br/>Archive Management"]
        FILE["file.c<br/>File Extraction"]
        COMP["component.c<br/>Component Management"]
        GROUP["file_group.c<br/>File Group Management"]
        DIR["directory.c<br/>Directory Management"]
        HELPER["helper.c<br/>Utility Functions"]
        LOG["log.c<br/>Logging System"]
    end
    
    subgraph "Data Structure Layer"
        INTERNAL["internal.h<br/>Internal Structures"]
        CABFILE["cabfile.h<br/>Cabinet Format Definitions"]
    end
    
    subgraph "Platform Abstraction Layer"
        IOABS["I/O Abstraction<br/>UnshieldIoCallbacks"]
        CONFIG["unshield_config.h<br/>Build Configuration"]
    end
    
    CLI --> PUBAPI
    DEOBF --> PUBAPI
    PUBAPI --> CORE
    CORE --> FILE
    CORE --> COMP
    CORE --> GROUP
    CORE --> DIR
    CORE --> HELPER
    CORE --> LOG
    
    FILE --> INTERNAL
    COMP --> INTERNAL
    GROUP --> INTERNAL
    DIR --> INTERNAL
    HELPER --> INTERNAL
    
    INTERNAL --> CABFILE
    CORE --> IOABS
    HELPER --> IOABS
    
    CORE --> CONFIG
    FILE --> CONFIG
    HELPER --> CONFIG
```

Sources: [lib/internal.h:1-179](), [lib/libunshield.h](), [src/unshield.c](), [src/unshield-deobfuscate.c]()

## Core Library Design

The core library (`libunshield`) implements a handle-based design where client applications interact with InstallShield archives through opaque `Unshield` structures. This design provides encapsulation and allows for future extensibility without breaking API compatibility.

### Main Data Structures

The architecture centers around three primary internal data structures:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `Unshield` | Main archive handle | [lib/internal.h:51-57]() |
| `Header` | Cabinet file header data | [lib/internal.h:26-49]() |
| `StringBuffer` | String memory management | [lib/internal.h:18-24]() |

### Unshield Structure Design

```mermaid
graph TB
    subgraph "Unshield Structure"
        UNSHIELD["Unshield<br/>Main Handle"]
        HEADERLIST["header_list<br/>Header*"]
        FILEPATTERN["filename_pattern<br/>char*"]
        IOCALLBACKS["io_callbacks<br/>UnshieldIoCallbacks*"]
        IOUSERDATA["io_userdata<br/>void*"]
    end
    
    subgraph "Header Chain"
        HEADER1["Header<br/>index=0"]
        HEADER2["Header<br/>index=1"]
        HEADER3["Header<br/>index=n"]
    end
    
    subgraph "Header Contents"
        COMMON["CommonHeader<br/>common"]
        CABDESC["CabDescriptor<br/>cab"]
        FILETABLE["file_table<br/>uint32_t*"]
        FILEDESC["file_descriptors<br/>FileDescriptor**"]
        COMPONENTS["components<br/>UnshieldComponent**"]
        FILEGROUPS["file_groups<br/>UnshieldFileGroup**"]
        STRINGBUF["string_buffer<br/>StringBuffer*"]
    end
    
    UNSHIELD --> HEADERLIST
    UNSHIELD --> FILEPATTERN
    UNSHIELD --> IOCALLBACKS
    UNSHIELD --> IOUSERDATA
    
    HEADERLIST --> HEADER1
    HEADER1 --> HEADER2
    HEADER2 --> HEADER3
    
    HEADER1 --> COMMON
    HEADER1 --> CABDESC
    HEADER1 --> FILETABLE
    HEADER1 --> FILEDESC
    HEADER1 --> COMPONENTS
    HEADER1 --> FILEGROUPS
    HEADER1 --> STRINGBUF
```

Sources: [lib/internal.h:51-57](), [lib/internal.h:26-49]()

## I/O Abstraction Layer

The architecture employs a callback-based I/O abstraction system that allows the library to work with different I/O backends without modification. This design supports both standard file I/O and custom implementations for embedded systems or specialized environments.

### I/O Callback Implementation

The `UnshieldIoCallbacks` structure provides a complete file system abstraction through function pointers. Internal wrapper functions provide a consistent interface:

```mermaid
graph LR
    subgraph "Library Functions"
        LIBFOPEN["Library Code<br/>File Operations"]
        LIBFREAD["Library Code<br/>Read Operations"]
        LIBFSEEK["Library Code<br/>Seek Operations"]
    end
    
    subgraph "Wrapper Functions"
        WRAPFOPEN["unshield_fopen<br/>inline wrapper"]
        WRAPFREAD["unshield_fread<br/>inline wrapper"]
        WRAPFSEEK["unshield_fseek<br/>inline wrapper"]
        WRAPFTELL["unshield_ftell<br/>inline wrapper"]
        WRAPFWRITE["unshield_fwrite<br/>inline wrapper"]
        WRAPFCLOSE["unshield_fclose<br/>inline wrapper"]
    end
    
    subgraph "Callback Structure"
        IOCALLBACKS["io_callbacks<br/>UnshieldIoCallbacks*"]
        IOUSERDATA["io_userdata<br/>void*"]
    end
    
    subgraph "Backend Implementation"
        BACKEND["File System<br/>Backend"]
    end
    
    LIBFOPEN --> WRAPFOPEN
    LIBFREAD --> WRAPFREAD
    LIBFSEEK --> WRAPFSEEK
    
    WRAPFOPEN --> IOCALLBACKS
    WRAPFREAD --> IOCALLBACKS
    WRAPFSEEK --> IOCALLBACKS
    WRAPFTELL --> IOCALLBACKS
    WRAPFWRITE --> IOCALLBACKS
    WRAPFCLOSE --> IOCALLBACKS
    
    IOCALLBACKS --> BACKEND
    IOUSERDATA --> BACKEND
```

Sources: [lib/internal.h:90-133](), [lib/libunshield.h]()

## Memory Management Strategy

The architecture implements a defensive memory management strategy with several safety mechanisms:

### Memory Safety Macros

The system defines several macros for safe memory operations:

| Macro | Purpose | Definition |
|-------|---------|------------|
| `FREE(ptr)` | Safe pointer deallocation | [lib/internal.h:146]() |
| `STRDUP(str)` | Safe string duplication | [lib/internal.h:147]() |
| `NEW(type, count)` | Safe array allocation | [lib/internal.h:148]() |
| `NEW1(type)` | Safe single object allocation | [lib/internal.h:149]() |
| `FCLOSE(unshield, file)` | Safe file closure | [lib/internal.h:150]() |

### String Buffer Management

The `StringBuffer` structure implements a linked list for managing temporary string allocations, providing automatic cleanup when headers are destroyed:

```mermaid
graph LR
    subgraph "String Buffer Chain"
        STRINGBUF1["StringBuffer<br/>node 1"]
        STRINGBUF2["StringBuffer<br/>node 2"]
        STRINGBUF3["StringBuffer<br/>node 3"]
    end
    
    subgraph "String Data"
        STRING1["string<br/>char* data"]
        STRING2["string<br/>char* data"]
        STRING3["string<br/>char* data"]
    end
    
    STRINGBUF1 --> STRINGBUF2
    STRINGBUF2 --> STRINGBUF3
    STRINGBUF1 --> STRING1
    STRINGBUF2 --> STRING2
    STRINGBUF3 --> STRING3
```

Sources: [lib/internal.h:18-24]()

## Data Access Patterns

The architecture employs several patterns for safe data access from binary cabinet files:

### Unaligned Data Access

The system provides endian-safe functions for reading multi-byte values from potentially unaligned memory addresses:

| Function | Purpose | Size |
|----------|---------|------|
| `get_unaligned_le16` | Read 16-bit little-endian | [lib/internal.h:154-157]() |
| `get_unaligned_le32` | Read 32-bit little-endian | [lib/internal.h:159-162]() |
| `get_unaligned_le64` | Read 64-bit little-endian | [lib/internal.h:164-167]() |

### Header Data Access

The system provides helper functions for accessing string and binary data from header structures:

```mermaid
graph TB
    subgraph "Header Data Access"
        HEADER["Header Structure<br/>data + size"]
        GETSTRING["unshield_header_get_string<br/>offset → string"]
        GETBUFFER["unshield_header_get_buffer<br/>offset → bytes"]
        GETUTF8["unshield_get_utf8_string<br/>encoding conversion"]
    end
    
    subgraph "Data Sources"
        RAWDATA["Raw Binary Data<br/>uint8_t* data"]
        STRINGDATA["String Data<br/>Various encodings"]
        BINARYDATA["Binary Data<br/>Structured content"]
    end
    
    HEADER --> GETSTRING
    HEADER --> GETBUFFER
    HEADER --> GETUTF8
    
    GETSTRING --> STRINGDATA
    GETBUFFER --> BINARYDATA
    GETUTF8 --> STRINGDATA
    
    RAWDATA --> HEADER
```

Sources: [lib/internal.h:85-87](), [lib/helper.c]()

## Component Lifecycle Management

The architecture implements a structured approach to component lifecycle management with clear initialization, usage, and cleanup phases:

### Component Creation and Destruction

```mermaid
graph TB
    subgraph "Component Lifecycle"
        CREATE["Component Creation<br/>unshield_component_new"]
        USE["Component Usage<br/>Public API calls"]
        DESTROY["Component Destruction<br/>unshield_component_destroy"]
    end
    
    subgraph "File Group Lifecycle"
        FGCREATE["File Group Creation<br/>unshield_file_group_new"]
        FGUSE["File Group Usage<br/>Public API calls"]
        FGDESTROY["File Group Destruction<br/>unshield_file_group_destroy"]
    end
    
    subgraph "Header Lifecycle"
        HCREATE["Header Creation<br/>Archive opening"]
        HUSE["Header Usage<br/>Data access"]
        HDESTROY["Header Destruction<br/>Archive closing"]
    end
    
    CREATE --> USE
    USE --> DESTROY
    
    FGCREATE --> FGUSE
    FGUSE --> FGDESTROY
    
    HCREATE --> HUSE
    HUSE --> HDESTROY
    
    HCREATE --> CREATE
    HCREATE --> FGCREATE
    HDESTROY --> DESTROY
    HDESTROY --> FGDESTROY
```

Sources: [lib/internal.h:63-72](), [lib/component.c](), [lib/file_group.c]()

This architecture provides a robust foundation for processing InstallShield cabinet files while maintaining clean separation of concerns and supporting multiple platform environments through its abstraction layers.

---


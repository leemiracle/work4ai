<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/pyErr.cpp](api/python/src/pyErr.cpp)
- [api/rust/crates/lief/src/error.rs](api/rust/crates/lief/src/error.rs)
- [include/LIEF/BinaryStream/BinaryStream.hpp](include/LIEF/BinaryStream/BinaryStream.hpp)
- [include/LIEF/BinaryStream/FileStream.hpp](include/LIEF/BinaryStream/FileStream.hpp)
- [include/LIEF/BinaryStream/MemoryStream.hpp](include/LIEF/BinaryStream/MemoryStream.hpp)
- [include/LIEF/BinaryStream/SpanStream.hpp](include/LIEF/BinaryStream/SpanStream.hpp)
- [include/LIEF/BinaryStream/VectorStream.hpp](include/LIEF/BinaryStream/VectorStream.hpp)
- [include/LIEF/ELF/utils.hpp](include/LIEF/ELF/utils.hpp)
- [include/LIEF/MachO/utils.hpp](include/LIEF/MachO/utils.hpp)
- [include/LIEF/PE/signature/Signature.hpp](include/LIEF/PE/signature/Signature.hpp)
- [include/LIEF/PE/signature/x509.hpp](include/LIEF/PE/signature/x509.hpp)
- [include/LIEF/Visitor.hpp](include/LIEF/Visitor.hpp)
- [include/LIEF/errors.hpp](include/LIEF/errors.hpp)
- [include/LIEF/iterators.hpp](include/LIEF/iterators.hpp)
- [src/BinaryStream/CMakeLists.txt](src/BinaryStream/CMakeLists.txt)
- [src/BinaryStream/FileStream.cpp](src/BinaryStream/FileStream.cpp)
- [src/BinaryStream/MemoryStream.cpp](src/BinaryStream/MemoryStream.cpp)
- [src/BinaryStream/SpanStream.cpp](src/BinaryStream/SpanStream.cpp)
- [src/BinaryStream/VectorStream.cpp](src/BinaryStream/VectorStream.cpp)
- [src/ELF/DataHandler/Handler.cpp](src/ELF/DataHandler/Handler.cpp)
- [src/ELF/DataHandler/Handler.hpp](src/ELF/DataHandler/Handler.hpp)
- [src/ELF/utils.cpp](src/ELF/utils.cpp)
- [src/MachO/ThreadLocalVariables.cpp](src/MachO/ThreadLocalVariables.cpp)
- [src/MachO/utils.cpp](src/MachO/utils.cpp)
- [src/PE/signature/RsaInfo.cpp](src/PE/signature/RsaInfo.cpp)
- [src/PE/signature/Signature.cpp](src/PE/signature/Signature.cpp)
- [src/PE/signature/x509.cpp](src/PE/signature/x509.cpp)
- [src/Visitor.cpp](src/Visitor.cpp)
- [src/errors.cpp](src/errors.cpp)
- [src/visitors/hash.cpp](src/visitors/hash.cpp)

</details>



This document covers the fundamental architecture, design patterns, and core abstractions that form the foundation of LIEF. It explains the stream-based data processing system, universal parsing interface, and cross-format binary representation that enables LIEF's multi-format support.

For information about specific binary format implementations, see [ELF Format Support](#3), [PE Format Support](#4), and [Mach-O Format Support](#5). For details about language bindings and APIs, see [Language Bindings](#6).

## Stream-Based Data Processing

LIEF's core architecture is built around a stream-based approach to binary data processing. The `BinaryStream` class hierarchy provides a unified interface for reading binary data from various sources while maintaining type safety and error handling.

### BinaryStream Class Hierarchy

```mermaid
classDiagram
    class "BinaryStream" as BS {
        <<abstract>>
        +STREAM_TYPE type()
        +result~T~ read()
        +result~T~ peek()
        +ok_error_t read_data()
        +result~const void*~ read_at()
        +bool can_read()
        +size_t pos()
        +void setpos()
    }
    
    class "VectorStream" as VS {
        -std::vector~uint8_t~ binary_
        +from_file() VectorStream
        +content() vector~uint8_t~
        +slice() SpanStream
    }
    
    class "SpanStream" as SS {
        -span~const uint8_t~ data_
        +from_vector() SpanStream
        +slice() SpanStream
        +to_vector() VectorStream
    }
    
    class "FileStream" as FS {
        -std::ifstream ifs_
        +from_file() FileStream
        +content() vector~uint8_t~
    }
    
    class "MemoryStream" as MS {
        -uintptr_t baseaddr_
        -Binary* binary_
        +base_address() uintptr_t
    }
    
    class "DataHandlerStream" as DHS {
        -std::vector~uint8_t~& data_
        +read_at() result~const void*~
    }
    
    BS <|-- VS
    BS <|-- SS  
    BS <|-- FS
    BS <|-- MS
    BS <|-- DHS
```

Sources: [include/LIEF/BinaryStream/BinaryStream.hpp:35-52](), [include/LIEF/BinaryStream/VectorStream.hpp:29-52](), [include/LIEF/BinaryStream/SpanStream.hpp:32-111](), [src/ELF/DataHandler/Handler.cpp:32-54]()

### Stream Type Specialization

The architecture employs different stream implementations optimized for specific use cases, identified by the `STREAM_TYPE` enumeration [include/LIEF/BinaryStream/BinaryStream.hpp:39-48]().

| Stream Type | Purpose | Memory Management | Use Case |
|-------------|---------|-------------------|----------|
| `VectorStream` | File-based parsing | Owns data copy (`std::vector`) | Initial binary loading |
| `SpanStream` | Memory-efficient views | References existing data (`LIEF::span`) | Slicing and subviews |
| `FileStream` | Large file handling | Streaming reads (`std::ifstream`) | Memory-constrained parsing |
| `MemoryStream` | Process memory access | Direct memory access | Runtime binary analysis |
| `DataHandlerStream` | ELF modifications | References handler data | Binary reconstruction |

Sources: [src/BinaryStream/VectorStream.cpp:27-42](), [include/LIEF/BinaryStream/SpanStream.hpp:114-122](), [src/ELF/DataHandler/Handler.cpp:56-103]()

## Universal Parsing Architecture

LIEF implements a universal parsing interface that automatically detects binary formats and routes to appropriate format-specific parsers.

### Format Detection System

LIEF uses magic number detection to identify binary formats. For instance, Mach-O detection checks for fat magics (`MAGIC_FAT`, `CIGAM_FAT`) and architecture-specific magics (`MAGIC_64`, etc.) [src/MachO/utils.cpp:49-91](). It even identifies non-Mach-O files like Java `.class` files to avoid false positives [src/MachO/utils.cpp:57-76]().

```mermaid
flowchart TD
    Input["Binary Input<br/>(File, Vector, Span)"] --> MagicDetect["LIEF::MachO::is_macho()<br/>LIEF::ELF::is_elf()"]
    
    MagicDetect --> MachOCheck{"is_fat() or is_64()?"}
    MachOCheck -->|Fat| FatHandler["MachO::FatBinary"]
    MachOCheck -->|Thin| MachOParser["MachO::BinaryParser"]
    
    MagicDetect --> PECheck{"is_pe()?"}
    PECheck -->|Yes| PEParser["PE::Parser"]
    
    MachOParser --> MachOBinary["MachO::Binary"]
    PEParser --> PEBinary["PE::Binary"]
    
    MachOBinary --> AbstractBinary["LIEF::Binary"]
    PEBinary --> AbstractBinary
```

Sources: [src/MachO/utils.cpp:49-131](), [include/LIEF/BinaryStream/BinaryStream.hpp:35-48]()

## Visitor Pattern and Introspection

LIEF extensively uses the **Visitor Pattern** to allow for external algorithms to traverse binary structures without modifying the classes themselves. The `LIEF::Visitor` class [include/LIEF/Visitor.hpp:212-243]() defines `visit` methods for all major binary components across formats (ELF, PE, Mach-O, Android).

This pattern is the foundation for:
1. **JSON Serialization**: Converting binary structures to readable formats.
2. **Binary Hashing**: Computing hashes of specific segments or sections [src/visitors/hash.cpp]().
3. **Structural Comparisons**: Identifying differences between two binary files.

Sources: [include/LIEF/Visitor.hpp:27-245](), [src/visitors/hash.cpp:1-20]()

## Data Handler and Modification System

For formats like ELF, LIEF employs a `DataHandler::Handler` to manage binary modifications while preserving structural integrity. It tracks data "nodes" (sections, segments) and handles memory reallocations [src/ELF/DataHandler/Handler.cpp:105-157]().

### Memory Management Strategy

LIEF implements careful memory management to handle large binaries efficiently, including a safety limit of 6GB for certain operations [src/ELF/DataHandler/Handler.cpp:170-181]().

| Component | Strategy | Implementation |
|-----------|----------|----------------|
| `VectorStream` | Move semantics for buffer ownership | [src/BinaryStream/VectorStream.cpp:38-41]() |
| `Handler::reserve` | Capacity checks and resizing | [src/ELF/DataHandler/Handler.cpp:169-191]() |
| `Handler::make_hole` | Shifting data for injections | [src/ELF/DataHandler/Handler.cpp:159-166]() |

Sources: [src/ELF/DataHandler/Handler.cpp:159-191](), [include/LIEF/BinaryStream/VectorStream.hpp:58-61]()

## Logging and Error Handling

LIEF provides a robust logging system and a result-based error handling strategy using `tl::expected`.

### Error Propagation

LIEF avoids C++ exceptions. Instead, it uses `result<T>` (an alias for `tl::expected<T, error_code>`) and `ok_error_t` [include/LIEF/errors.hpp]().

| Type | Purpose | Usage Example |
|------|---------|---------------|
| `result<T>` | Returns a value or an error code | `read_uleb128()` [include/LIEF/BinaryStream/BinaryStream.hpp:71]() |
| `ok_error_t` | Returns success (`ok()`) or an error | `peek_data()` [include/LIEF/BinaryStream/BinaryStream.hpp:92-117]() |
| `lief_errors` | Enum defining error categories | `read_out_of_bound` [include/LIEF/BinaryStream/SpanStream.hpp:94]() |

Sources: [include/LIEF/BinaryStream/BinaryStream.hpp:71-92](), [include/LIEF/BinaryStream/SpanStream.hpp:92-103]()

## Subsystem Details

For detailed information on specific subsystems, see the following child pages:

- [Binary Parsing System](#2.1) — Universal parsing interface, format detection, and stream-based binary processing.
- [Binary Modification & Writing](#2.2) — In-memory binary representation, modification APIs, and reconstruction system.
- [Error Handling & Logging](#2.3) — LIEF's error handling strategy and the logging system built on spdlog.

---


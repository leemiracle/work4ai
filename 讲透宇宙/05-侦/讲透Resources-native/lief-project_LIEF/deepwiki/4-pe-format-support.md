<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 4 PE Format Support · fetched 2026-11-16 -->

# PE Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/PE/enums.cpp](api/python/src/PE/enums.cpp)
- [include/LIEF/Abstract/Binary.hpp](include/LIEF/Abstract/Binary.hpp)
- [include/LIEF/MachO/EnumToString.hpp](include/LIEF/MachO/EnumToString.hpp)
- [include/LIEF/MachO/enums.hpp](include/LIEF/MachO/enums.hpp)
- [include/LIEF/MachO/enums.inc](include/LIEF/MachO/enums.inc)
- [include/LIEF/PE/Binary.hpp](include/LIEF/PE/Binary.hpp)
- [include/LIEF/PE/Builder.hpp](include/LIEF/PE/Builder.hpp)
- [include/LIEF/PE/EnumToString.hpp](include/LIEF/PE/EnumToString.hpp)
- [include/LIEF/PE/Parser.hpp](include/LIEF/PE/Parser.hpp)
- [include/LIEF/PE/ResourcesManager.hpp](include/LIEF/PE/ResourcesManager.hpp)
- [include/LIEF/PE/enums.hpp](include/LIEF/PE/enums.hpp)
- [include/LIEF/PE/enums.inc](include/LIEF/PE/enums.inc)
- [include/LIEF/PE/hash.hpp](include/LIEF/PE/hash.hpp)
- [include/LIEF/PE/json.hpp](include/LIEF/PE/json.hpp)
- [include/LIEF/visibility.h](include/LIEF/visibility.h)
- [src/Abstract/Binary.cpp](src/Abstract/Binary.cpp)
- [src/MachO/EnumToString.cpp](src/MachO/EnumToString.cpp)
- [src/PE/Binary.cpp](src/PE/Binary.cpp)
- [src/PE/Builder.cpp](src/PE/Builder.cpp)
- [src/PE/Builder.tcc](src/PE/Builder.tcc)
- [src/PE/EnumToString.cpp](src/PE/EnumToString.cpp)
- [src/PE/Parser.cpp](src/PE/Parser.cpp)
- [src/PE/Parser.tcc](src/PE/Parser.tcc)
- [src/PE/ResourcesManager.cpp](src/PE/ResourcesManager.cpp)
- [src/PE/hash.cpp](src/PE/hash.cpp)
- [src/PE/json.cpp](src/PE/json.cpp)
- [src/PE/resources/ResourceIcon.cpp](src/PE/resources/ResourceIcon.cpp)
- [tests/pe/test_parser.py](tests/pe/test_parser.py)

</details>



This page documents LIEF's support for the Portable Executable (PE) file format used by Windows operating systems (`.exe`, `.dll`, `.sys` files). It covers how LIEF represents PE files internally, the parsing process, and methods for modifying and rebuilding PE binaries.

For general information about the LIEF library, see [Overview](#1). For other executable formats, see [ELF Format Support](#3) or [Mach-O Format Support](#5).

## PE Format Overview

The Portable Executable format is the native executable format for Windows operating systems. LIEF provides comprehensive capabilities to analyze and manipulate PE files including:

*   Parsing both 32-bit (PE32) and 64-bit (PE32+) binaries.
*   Accessing and modifying all PE components (headers, sections, imports, exports, etc.).
*   Editing resources (icons, version info, manifests).
*   Adding/removing sections, imports, and exports.
*   Rebuilding modified PE files using a dedicated `Builder`.

### PE Binary Structure

The following diagram illustrates the relationship between the physical structure of a PE file and the LIEF code entities that represent them.

```mermaid
graph TD
    subgraph "PE Binary Structure (Code Entity Space)"
        Binary["PE::Binary"]
        DosHeader["PE::DosHeader"]
        Header["PE::Header"]
        OptHeader["PE::OptionalHeader"]
        Section["PE::Section"]
        DataDir["PE::DataDirectory"]

        Binary --- DosHeader
        Binary --- Header
        Binary --- OptHeader
        Binary --- Section
        Binary --- DataDir

        DataDir -->|"Refers to"| Import["PE::Import"]
        DataDir -->|"Refers to"| Export["PE::Export"]
        DataDir -->|"Refers to"| ResourceNode["PE::ResourceNode"]
        DataDir -->|"Refers to"| Relocation["PE::Relocation"]
        DataDir -->|"Refers to"| TLS["PE::TLS"]
        DataDir -->|"Refers to"| Debug["PE::Debug"]
        DataDir -->|"Refers to"| LoadConfig["PE::LoadConfiguration"]
    end
```
Sources: [include/LIEF/PE/Binary.hpp:53-150](), [src/PE/Binary.cpp:69-175]()

## PE Types

LIEF supports both major PE variants, handled via template specialization (e.g., `details::PE32` and `details::PE64`) in the parser and builder.

| Type | Description | Magic Value | LIEF Constant |
| :--- | :--- | :--- | :--- |
| PE32 | 32-bit executable format | 0x10b | `PE_TYPE::PE32` |
| PE32+ | 64-bit executable format | 0x20b | `PE_TYPE::PE32_PLUS` |

Sources: [include/LIEF/PE/enums.hpp:22-25](), [src/PE/EnumToString.cpp:24-35]()

## Core Architecture

LIEF's PE support follows a three-stage lifecycle: **Parse**, **Modify**, and **Build**.

### PE Parsing and Building Flow

The `PE::Parser` consumes a `BinaryStream` to populate a `PE::Binary` object. Modifications are performed directly on this object, which is then passed to `PE::Builder` for reconstruction.

```mermaid
sequenceDiagram
    participant User
    participant Parser as "PE::Parser"
    participant Binary as "PE::Binary"
    participant Builder as "PE::Builder"

    User->>Parser: parse(filename, config)
    Parser->>Parser: init(ParserConfig)
    Parser->>Parser: get_type_from_stream()
    Parser->>Parser: parse<PE_T>()
    Note over Parser: parse_headers, parse_sections, parse_data_directories
    Parser->>Binary: Create Binary object
    Parser-->>User: Return unique_ptr<Binary>

    Note over User,Binary: User modifies Binary (e.g. add_section)

    User->>Binary: write(filename, config)
    Binary->>Builder: Create Builder(binary, config)
    Builder->>Builder: build()
    Note over Builder: build_resources, build_imports, build_relocations
    Builder->>Builder: write(filename)
    Builder-->>User: Return unique_ptr<Builder>
```
Sources: [src/PE/Parser.cpp:82-98](), [src/PE/Parser.tcc:47-99](), [src/PE/Binary.cpp:97-106](), [src/PE/Builder.cpp:69-177]()

## Subsystems and Child Pages

The PE format support is divided into three major functional areas. For deep technical details, refer to the respective child pages.

### 4.1 PE Binary Representation
Covers the core `PE::Binary` class, the RVA/VA translation logic, and the reconstruction pipeline. It details how `PE::Parser` handles DOS stubs, Rich Headers, and the Section table.
*   **Key Classes**: `PE::Binary`, `PE::Section`, `PE::DataDirectory`.
*   **For details, see [PE Binary Representation](#4.1)**.

### 4.2 PE Resources Management
Focuses on the complex tree structure of PE resources. It describes the `ResourcesManager` high-level API for handling icons, version strings, and manifests.
*   **Key Classes**: `PE::ResourcesManager`, `PE::ResourceDirectory`, `PE::ResourceData`.
*   **For details, see [PE Resources Management](#4.2)**.

### 4.3 PE Security & Authenticode
Details the security features of PE files, including digital signature verification and Authenticode validation. It covers PKCS #7 parsing and the computation of the `authentihash`.
*   **Key Classes**: `PE::Signature`, `PE::ContentInfo`, `PE::SignerInfo`.
*   **For details, see [PE Security & Authenticode](#4.3)**.

## Layout and Integrity Checking

LIEF includes a `LayoutChecker` utility to validate the structural integrity of a PE binary against Windows loader requirements. It verifies alignments, header sizes, and architecture-specific characteristics.

```cpp
// Example: Check if a binary is structurally valid
LIEF::PE::Binary* pe = ...;
LIEF::PE::LayoutChecker checker(*pe);
if (!checker.check()) {
    std::string error = checker.get_error();
}
```
Sources: [src/PE/layout_check.cpp:34-109](), [src/PE/layout_check.cpp:164-226]()

## Summary of Key Components

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Parser** | `PE::Parser` | Entry point for reading PE files from disk/memory. |
| **Binary** | `LIEF::PE::Binary` | Main container for all PE structures and metadata. |
| **Builder** | `LIEF::PE::Builder` | Reconstructs the binary into a valid PE file. |
| **Headers** | `LIEF::PE::DosHeader`, `LIEF::PE::Header`, `LIEF::PE::OptionalHeader` | Standard PE metadata structures. |
| **Data Dirs** | `LIEF::PE::DataDirectory` | 16 entries pointing to imports, exports, etc. |

Sources: [include/LIEF/PE/Binary.hpp:57-151](), [include/LIEF/PE/Parser.hpp:52-102](), [include/LIEF/PE/Builder.hpp:45-70]()

---


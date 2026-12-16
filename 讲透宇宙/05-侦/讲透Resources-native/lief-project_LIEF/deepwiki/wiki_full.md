# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/python/lief/ART.pyi](api/python/lief/ART.pyi)
- [api/python/lief/Android.pyi](api/python/lief/Android.pyi)
- [api/python/lief/DEX.pyi](api/python/lief/DEX.pyi)
- [api/python/lief/ELF.pyi](api/python/lief/ELF.pyi)
- [api/python/lief/MachO.pyi](api/python/lief/MachO.pyi)
- [api/python/lief/OAT.pyi](api/python/lief/OAT.pyi)
- [api/python/lief/PE/__init__.pyi](api/python/lief/PE/__init__.pyi)
- [api/python/lief/VDEX.pyi](api/python/lief/VDEX.pyi)
- [api/python/lief/__init__.pyi](api/python/lief/__init__.pyi)
- [api/python/src/ELF/objects/pyBinary.cpp](api/python/src/ELF/objects/pyBinary.cpp)
- [api/python/src/PE/objects/pyBinary.cpp](api/python/src/PE/objects/pyBinary.cpp)
- [api/python/src/pyErr.cpp](api/python/src/pyErr.cpp)
- [api/rust/crates/Cargo.lock](api/rust/crates/Cargo.lock)
- [api/rust/crates/Cargo.toml](api/rust/crates/Cargo.toml)
- [api/rust/crates/lief/src/error.rs](api/rust/crates/lief/src/error.rs)
- [api/rust/crates/lief/src/lib.rs](api/rust/crates/lief/src/lib.rs)
- [api/rust/examples/Cargo.lock](api/rust/examples/Cargo.lock)
- [doc/code/rust/Cargo.lock](doc/code/rust/Cargo.lock)
- [include/LIEF/errors.hpp](include/LIEF/errors.hpp)
- [src/errors.cpp](src/errors.cpp)
- [tools/Cargo.lock](tools/Cargo.lock)
- [tools/Cargo.toml](tools/Cargo.toml)

</details>



LIEF (Library to Instrument Executable Formats) is a comprehensive cross-platform library designed to parse, modify, and abstract executable binary formats including ELF, PE, Mach-O, and Android-specific formats. The library provides a unified C++17 implementation with C++11 public interfaces and offers idiomatic bindings for Python and Rust, enabling developers to analyze and manipulate binary files across different platforms and programming languages. [README.md:15-16]()

For information about building and compilation options, see [Installation & Building](#1.1). For details about specific language APIs, see [API Languages & Bindings](#1.2).

## System Architecture Overview

LIEF follows a layered architecture with a core C++ library at its foundation, format-specific parsers and builders, language bindings, and supporting infrastructure.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Core C++ Library"
        AbstractBinary["[LIEF::Binary]<br/>Abstract base class"]
        Parser["[LIEF::Parser]<br/>Universal parsing"]
        BinaryStream["[BinaryStream] hierarchy<br/>VectorStream, FileStream"]
        Errors["[lief_errors]<br/>Error handling"]
    end

    subgraph "Format-Specific Implementations"
        ELFBinary["[LIEF::ELF::Binary]"]
        PEBinary["[LIEF::PE::Binary]"]
        MachOBinary["[LIEF::MachO::Binary]"]
        ELFParser["[LIEF::ELF::Parser]"]
        PEParser["[LIEF::PE::Parser]"]
        MachOParser["[LIEF::MachO::Parser]"]
    end

    subgraph "Language Bindings"
        PyLIEF["pyLIEF nanobind module<br/>lief.parse()"]
        RustLIEF["lief crate<br/>lief::Binary::parse"]
        CAPI["C API<br/>elf_parse()"]
    end

    subgraph "Extended Features"
        DWARF["DWARF debug info<br/>LIEF::dwarf::DebugInfo"]
        PDB["PDB debug info<br/>LIEF::pdb::DebugInfo"]
        ObjC["Objective-C metadata<br/>LIEF::objc::Metadata"]
    end

    AbstractBinary --> ELFBinary
    AbstractBinary --> PEBinary
    AbstractBinary --> MachOBinary

    Parser --> ELFParser
    Parser --> PEParser
    Parser --> MachOParser

    ELFBinary --> PyLIEF
    PEBinary --> PyLIEF
    MachOBinary --> PyLIEF

    ELFBinary --> RustLIEF
    PEBinary --> RustLIEF
    MachOBinary --> RustLIEF

    ELFBinary --> CAPI

    ELFBinary --> DWARF
    PEBinary --> PDB
    MachOBinary --> ObjC

    Errors --> AbstractBinary
    Errors --> Parser
    Errors --> BinaryStream
```

Sources: [README.md:1-38](), [api/python/lief/__init__.pyi:171-308](), [include/LIEF/errors.hpp:24-45]()

## Core Library Components

The LIEF core library is structured around several key architectural patterns that enable cross-format binary manipulation.

### Binary Representation Hierarchy

```mermaid
graph TD
    Binary["[lief.Object]<br/>api/python/lief/__init__.pyi"]

    ELFBinary["[lief.ELF.Binary]<br/>api/python/lief/ELF.pyi"]
    PEBinary["[lief.PE.Binary]<br/>api/python/lief/PE/__init__.pyi"]
    MachOBinary["[lief.MachO.FatBinary]<br/>api/python/lief/MachO.pyi"]

    ELFSection["[lief.ELF.Section]"]
    ELFSegment["[lief.ELF.Segment]"]
    ELFSymbol["[lief.ELF.Symbol]"]

    PESection["[lief.PE.Section]"]
    PEImport["[lief.PE.Import]"]
    PEExport["[lief.PE.Export]"]

    MachOSection["[lief.MachO.Section]"]
    MachOSegment["[lief.MachO.SegmentCommand]"]
    MachOSymbol["[lief.MachO.Symbol]"]

    Binary --> ELFBinary
    Binary --> PEBinary
    Binary --> MachOBinary

    ELFBinary --> ELFSection
    ELFBinary --> ELFSegment
    ELFBinary --> ELFSymbol

    PEBinary --> PESection
    PEBinary --> PEImport
    PEBinary --> PEExport

    MachOBinary --> MachOSection
    MachOBinary --> MachOSegment
    MachOBinary --> MachOSymbol
```

Sources: [api/python/lief/ELF.pyi:452-477](), [api/python/lief/__init__.pyi:105-109](), [README.md:20-22](), [api/python/lief/PE/__init__.pyi:157-303]()

### Universal Parsing Interface

The library provides a unified entry point through `lief.parse` (Python) or `LIEF::Parser::parse` (C++) which automatically detects binary formats and delegates to appropriate format-specific parsers. [README.md:135-152]()

| Component | C++ Interface | Python Interface | Rust Interface |
|-----------|---------------|------------------|----------------|
| Universal Parser | `LIEF::Parser::parse()` | `lief.parse()` | `lief::Binary::parse()` |
| ELF Parser | `LIEF::ELF::Parser::parse()` | `lief.ELF.parse()` | `lief::elf::Binary::parse()` |
| PE Parser | `LIEF::PE::Parser::parse()` | `lief.PE.parse()` | `lief::pe::Binary::parse()` |
| Mach-O Parser | `LIEF::MachO::Parser::parse()` | `lief.MachO.parse()` | `lief::macho::Binary::parse()` |

Sources: [api/python/lief/ELF.pyi:426-426](), [api/python/lief/MachO.pyi:277-277](), [api/python/lief/PE/__init__.pyi:106-113]()

## Stream-Based Processing System

LIEF uses a stream-based architecture for binary data processing, enabling efficient handling of large files and memory buffers. The `BinaryStream` class provides the core interface for reading primitive types, strings, and LEB128 values. [api/python/lief/__init__.pyi:186-308]()

### Stream Hierarchy

```mermaid
graph TD
    BinaryStream["[lief.BinaryStream]<br/>api/python/lief/__init__.pyi"]

    VectorStream["VectorStream<br/>Memory-based processing"]
    FileStream["FileStream<br/>File-based processing"]
    SpanStream["SpanStream<br/>Buffer view processing"]

    ParserConfig["[lief.ELF.ParserConfig]<br/>[lief.PE.ParserConfig]<br/>[lief.MachO.ParserConfig]"]

    BinaryStream --> VectorStream
    BinaryStream --> FileStream
    BinaryStream --> SpanStream

    VectorStream --> ParserConfig
    FileStream --> ParserConfig
    SpanStream --> ParserConfig
```

Sources: [api/python/lief/ELF.pyi:380-417](), [api/python/lief/MachO.pyi:249-263](), [api/python/lief/__init__.pyi:186-308](), [api/python/lief/PE/__init__.pyi:80-103]()

## Format Support Matrix

LIEF provides comprehensive support for multiple binary formats with varying levels of parsing and modification capabilities. [README.md:18-24]()

| Format | Parser | Builder | Extended Features |
|--------|--------|---------|-------------------|
| ELF | `LIEF::ELF::Parser` | `LIEF::ELF::Builder` | DWARF, Symbol versioning |
| PE | `LIEF::PE::Parser` | `LIEF::PE::Builder` | Authenticode, PDB, Resources |
| Mach-O | `LIEF::MachO::Parser` | `LIEF::MachO::Builder` | Objective-C metadata, DSC |
| COFF | `LIEF::COFF::Parser` | Limited | Basic parsing |
| Android | `LIEF::DEX/OAT/VDEX/ART` | Limited | Android Runtime formats |

Sources: [README.md:20-32](), [api/python/lief/__init__.pyi:12-28]()

## Language Binding Architecture

LIEF's multi-language support is implemented through different binding strategies optimized for each target language. [README.md:23-24]()

### Binding Implementation Strategy

```mermaid
graph LR
    subgraph "C++ Core"
        CoreAPI["LIEF C++ API<br/>C++17 implementation"]
    end

    subgraph "Python Bindings"
        Nanobind["nanobind<br/>api/python/"]
        PyStubs["[Type stubs]<br/>api/python/lief/__init__.pyi"]
    end

    subgraph "Rust Bindings"
        RustFFI["lief-ffi<br/>autocxx-generated"]
        RustAPI["[lief crate]<br/>High-level interface"]
    end

    subgraph "C Bindings"
        CAPI["Limited C API<br/>LIEF/LIEF.h"]
    end

    CoreAPI --> Nanobind
    CoreAPI --> RustFFI
    CoreAPI --> CAPI

    Nanobind --> PyStubs
```

Sources: [api/rust/crates/Cargo.lock:236-238](), [README.md:23-24](), [api/python/src/PE/objects/pyBinary.cpp:36-38](), [api/python/src/ELF/objects/pyBinary.cpp:20-26]()

## Extended Features

LIEF Extended is an enhanced version providing support for debug information, Objective-C metadata, and advanced code analysis tools. For details, see [LIEF Extended Features](#1.3).

### Extended Feature Integration

```mermaid
graph TB
    subgraph "Debug Information"
        DWARF["[lief.dwarf] DWARF support"]
        PDB["[lief.pdb] PDB support"]
    end

    subgraph "Platform-Specific"
        ObjCMeta["[lief.objc] Objective-C Metadata"]
        DSCSupport["[lief.dsc] Dyld Shared Cache"]
    end

    subgraph "Code Analysis"
        Disassembler["[lief.assembly] Disassembler"]
        Assembler["[lief.assembly] Assembler"]
    end

    DWARF --> ObjCMeta
    PDB --> ObjCMeta
    ObjCMeta --> DSCSupport
    DSCSupport --> Disassembler
    Disassembler --> Assembler
```

Sources: [README.md:26-33](), [api/python/lief/__init__.pyi:22-27]()

## Development Infrastructure

LIEF maintains a comprehensive development infrastructure supporting cross-platform builds and automated testing.

### Build and CI/CD Pipeline

| Component | Technology | Description |
|-----------|------------|-------------|
| Build System | CMake | Core C++ build system |
| Python Build | nanobind | Python binding generation |
| Dependencies | mbedTLS, spdlog, json | Vendored or external third-party libs |
| Testing | pytest, Catch2 | C++ and Python testing frameworks |
| Distribution | S3, PyPI, Crates.io | Nightly and stable release channels |

Sources: [tools/Cargo.toml:1-9](), [tools/Cargo.lock:104-109](), [api/rust/crates/Cargo.lock:97-102]()

LIEF's architecture enables developers to work with binary formats through familiar APIs in their preferred programming language while maintaining high performance through its optimized C++ core. The library's modular design allows for selective feature inclusion and supports both basic binary manipulation and advanced analysis workflows.

---

# Page: Installation & Building

# Installation & Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [api/python/CMakeLists.txt](api/python/CMakeLists.txt)
- [api/python/backend/__init__.py](api/python/backend/__init__.py)
- [api/python/backend/dynamic_provider.py](api/python/backend/dynamic_provider.py)
- [api/python/backend/versioning.py](api/python/backend/versioning.py)
- [api/python/pyproject.toml](api/python/pyproject.toml)
- [api/python/ty.toml](api/python/ty.toml)
- [cmake/LIEF.pc.in](cmake/LIEF.pc.in)
- [cmake/LIEFCompilerDetection.cmake](cmake/LIEFCompilerDetection.cmake)
- [cmake/LIEFCompilerFlags.cmake](cmake/LIEFCompilerFlags.cmake)
- [cmake/LIEFConfig.cmake.in](cmake/LIEFConfig.cmake.in)
- [cmake/LIEFDependencies.cmake](cmake/LIEFDependencies.cmake)
- [cmake/LIEFGit.cmake](cmake/LIEFGit.cmake)
- [cmake/LIEFOptions.cmake](cmake/LIEFOptions.cmake)
- [cmake/LIEFRuntime.cmake](cmake/LIEFRuntime.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/cmake/add_subdirectory/CMakeLists.txt](examples/cmake/add_subdirectory/CMakeLists.txt)
- [examples/cmake/external_project/CMakeLists.txt](examples/cmake/external_project/CMakeLists.txt)
- [examples/cmake/external_project/HelloLIEF/CMakeLists.txt](examples/cmake/external_project/HelloLIEF/CMakeLists.txt)
- [examples/cmake/find_package/CMakeLists.txt](examples/cmake/find_package/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [include/LIEF/MachO/CodeSignature.hpp](include/LIEF/MachO/CodeSignature.hpp)
- [include/LIEF/MachO/DyldExportsTrie.hpp](include/LIEF/MachO/DyldExportsTrie.hpp)
- [include/LIEF/MachO/ExportInfo.hpp](include/LIEF/MachO/ExportInfo.hpp)
- [include/LIEF/config.h.in](include/LIEF/config.h.in)
- [include/LIEF/runtime/config.h.in](include/LIEF/runtime/config.h.in)
- [src/MachO/CodeSignature.cpp](src/MachO/CodeSignature.cpp)
- [src/MachO/CodeSignatureDir.cpp](src/MachO/CodeSignatureDir.cpp)
- [src/MachO/DataInCode.cpp](src/MachO/DataInCode.cpp)
- [src/MachO/DyldEnvironment.cpp](src/MachO/DyldEnvironment.cpp)
- [src/MachO/DyldExportsTrie.cpp](src/MachO/DyldExportsTrie.cpp)
- [src/MachO/FilesetCommand.cpp](src/MachO/FilesetCommand.cpp)
- [src/MachO/LinkerOptHint.cpp](src/MachO/LinkerOptHint.cpp)
- [src/MachO/SegmentSplitInfo.cpp](src/MachO/SegmentSplitInfo.cpp)
- [src/MachO/SubFramework.cpp](src/MachO/SubFramework.cpp)
- [src/PE/signature/SignatureParser.cpp](src/PE/signature/SignatureParser.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This document covers the comprehensive build system and installation process for LIEF (Library to Instrument Executable Formats). It details the CMake-based build configuration, dependency management, build options, and cross-platform compilation requirements.

For information about using the built library APIs, see [API Languages & Bindings](#1.2). For details about the development infrastructure and testing, see [Build System & Dependencies](#7.1).

## Build System Architecture

LIEF uses a sophisticated CMake-based build system that supports multiple language bindings, optional features, and cross-platform compilation. The build system is designed around a core C++ library with optional language bindings and configurable feature sets.

### Core Build Structure

```mermaid
graph TB
    subgraph "Primary Build Targets"
        LIB_LIEF["LIB_LIEF<br/>Core C++ Library<br/>src/Object.cpp"]
        pyLIEF["pyLIEF<br/>Python Extension<br/>api/python/src/pyLIEF.cpp"]
        lief_spdlog["lief_spdlog<br/>Logging Interface<br/>Internal/External"]
    end

    subgraph "Configuration System"
        CMakeLists["CMakeLists.txt<br/>Main Build Script"]
        LIEFOptions["cmake/LIEFOptions.cmake<br/>Feature Toggles"]
        LIEFDependencies["cmake/LIEFDependencies.cmake<br/>External Dependencies"]
        LIEFConfig["include/LIEF/config.h.in<br/>Compile-time Configuration"]
    end

    subgraph "External Dependencies"
        mbedtls["mbedtls 4.0.0<br/>ASN.1/Hash/X509"]
        nlohmann_json["nlohmann/json 3.12.0<br/>JSON Serialization"]
        spdlog["spdlog 1.17.0<br/>Logging Framework"]
        nanobind["nanobind 2.13.0.r26.g6eeef765<br/>Python Bindings"]
        expected["tl::expected 1.3.1<br/>Error Handling"]
    end

    CMakeLists --> LIB_LIEF
    CMakeLists --> pyLIEF
    LIEFOptions --> CMakeLists
    LIEFDependencies --> CMakeLists
    LIEFConfig --> LIB_LIEF

    LIEFDependencies --> mbedtls
    LIEFDependencies --> nlohmann_json
    LIEFDependencies --> spdlog
    LIEFDependencies --> expected

    LIB_LIEF --> lief_spdlog
    pyLIEF --> LIB_LIEF
    pyLIEF --> nanobind
```

Sources: [CMakeLists.txt:1-125](), [cmake/LIEFOptions.cmake:1-246](), [cmake/LIEFDependencies.cmake:1-138](), [api/python/CMakeLists.txt:20-21]()

## Dependency Management

LIEF implements a sophisticated dependency management system that supports both bundled and external versions of third-party libraries. This approach ensures reproducible builds while allowing system integrators to use their preferred dependency management via `find_package`.

### Dependency Resolution Strategy

```mermaid
graph TD
    subgraph "Dependency Categories"
        Core["Core Dependencies<br/>Always Required"]
        Optional["Optional Dependencies<br/>Feature-dependent"]
        Language["Language Bindings<br/>API-specific"]
    end

    subgraph "Resolution Methods"
        Bundled["Bundled Sources<br/>FetchContent_Declare / FetchContent_MakeAvailable"]
        External["External Packages<br/>find_package()"]
        System["System Libraries<br/>Native linking (bcrypt, ws2_32)"]
    end

    subgraph "Specific Dependencies"
        mbedtls_dep["mbedtls 4.0.0<br/>LIEF_OPT_MBEDTLS_EXTERNAL"]
        json_dep["nlohmann/json 3.12.0<br/>LIEF_OPT_NLOHMANN_JSON_EXTERNAL"]
        spdlog_dep["spdlog<br/>LIEF_EXTERNAL_SPDLOG"]
        expected_dep["tl::expected<br/>LIEF_OPT_EXTERNAL_EXPECTED"]
        nanobind_dep["nanobind 2.13.0.r26.g6eeef765<br/>LIEF_OPT_NANOBIND_EXTERNAL"]
    end

    Core --> mbedtls_dep
    Core --> spdlog_dep
    Core --> expected_dep

    Optional --> json_dep
    Language --> nanobind_dep

    Bundled --> mbedtls_dep
    Bundled --> json_dep
    Bundled --> nanobind_dep
    External --> spdlog_dep
    External --> expected_dep
    System --> bcrypt_lib[bcrypt]
    System --> ws2_32_lib[ws2_32]

    mbedtls_dep -- "Bundled if LIEF_OPT_MBEDTLS_EXTERNAL=OFF" --> Bundled
    mbedtls_dep -- "External if LIEF_OPT_MBEDTLS_EXTERNAL=ON" --> External
    json_dep -- "Bundled if LIEF_OPT_NLOHMANN_JSON_EXTERNAL=OFF" --> Bundled
    json_dep -- "External if LIEF_OPT_NLOHMANN_JSON_EXTERNAL=ON" --> External
    spdlog_dep -- "Bundled (always internal)" --> Bundled
    expected_dep -- "Bundled (always internal)" --> Bundled
    nanobind_dep -- "Bundled if LIEF_OPT_NANOBIND_EXTERNAL=OFF" --> Bundled
    nanobind_dep -- "External if LIEF_OPT_NANOBIND_EXTERNAL=ON" --> External
    bcrypt_lib -- "Windows only" --> System
    ws2_32_lib -- "Windows shared libs only" --> System
```

LIEF uses `FetchContent` to manage bundled third-party dependencies. For example, `mbedtls` is fetched from a local `third-party/` directory if `LIEF_OPT_MBEDTLS_EXTERNAL` is `OFF` [cmake/LIEFDependencies.cmake:30-40](). Similarly, `nlohmann/json` is handled [cmake/LIEFDependencies.cmake:8-17](). `nanobind` is also fetched and made available if `LIEF_EXTERNAL_NANOBIND` is `OFF` [api/python/CMakeLists.txt:16-28]().

If `LIEF_OPT_MBEDTLS_EXTERNAL` is `ON`, LIEF attempts to find an external `MbedTLS` package using `find_package(MbedTLS 4.0.0 REQUIRED)` [CMakeLists.txt:147]().

Windows-specific system libraries like `bcrypt` and `ws2_32` are linked directly [CMakeLists.txt:162-167]().

Sources: [cmake/LIEFDependencies.cmake:8-138](), [cmake/LIEFOptions.cmake:90-112](), [CMakeLists.txt:149-158](), [api/python/CMakeLists.txt:16-28](), [CMakeLists.txt:162-167]()

## Configuration Options

LIEF provides extensive configuration options via `LIEFOptions.cmake` to customize the build for specific use cases.

### Core Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `LIEF_TESTS` | OFF | Enable tests |
| `LIEF_PYTHON_API` | OFF | Enable Python Bindings |
| `LIEF_EXAMPLES` | ON | Build LIEF C++ examples |
| `LIEF_FORCE32` | OFF | Force build LIEF 32 bits version |
| `LIEF_USE_CCACHE` | ON | Use ccache to speed up compilation |
| `LIEF_EXTRA_WARNINGS` | OFF | Enable extra warning from the compiler |
| `LIEF_LOGGING` | ON | Enable logging |
| `LIEF_LOGGING_DEBUG` | ON | Enable debug logging |
| `LIEF_ENABLE_JSON` | ON | Enable JSON-related APIs |
| `LIEF_OPT_NLOHMANN_JSON_EXTERNAL` | OFF | Use `nlohmann/json` externally |
| `LIEF_FORCE_API_EXPORTS` | OFF | Force exports of API symbols |
| `LIEF_PRECOMPILED` | OFF | Use a pre-compiled version of LIEF |
| `LIEF_RUST_API` | OFF | Generate the C++ bridge for Rust's `cxx` |
| `LIEF_DISABLE_EXCEPTIONS` | ON | Disable C++ exceptions on the core library |
| `LIEF_SO_VERSION` | OFF | Embed versioning for LIEF shared library target |
| `LIEF_COMPILE_DOC_EXAMPLES` | OFF | Compile C++ examples in `doc/code/` |
| `LIEF_DISABLE_FROZEN` | OFF | Disable Frozen even if it is supported |
| `LIEF_RUNTIME` | OFF | Enable runtime features |
| `LIEF_OPT_EXTERNAL_EXPECTED` | OFF | Use an external `tl::expected` |
| `LIEF_OPT_UTFCPP_EXTERNAL` | OFF | Use an external `utf8cpp` |
| `LIEF_OPT_MBEDTLS_EXTERNAL` | OFF | Use an external `MbedTLS` |
| `LIEF_OPT_NANOBIND_EXTERNAL` | OFF | Use an external `nanobind` |
| `LIEF_OPT_FROZEN_EXTERNAL` | OFF | Use an external `Frozen` |
| `LIEF_EXTERNAL_SPDLOG` | OFF | Use a user-provided version of `spdlog` |
| `LIEF_INSTALL` | ON | Generate the install target |

Sources: [cmake/LIEFOptions.cmake:4-21](), [cmake/LIEFOptions.cmake:51-57](), [cmake/LIEFOptions.cmake:90-112](), [cmake/LIEFOptions.cmake:125-131]()

### Format Support Options

| Option | Default | Description | Dependencies |
|--------|---------|-------------|--------------|
| `LIEF_ELF` | ON | Build LIEF with ELF module | - |
| `LIEF_PE` | ON | Build LIEF with PE module | Requires `LIEF_COFF` |
| `LIEF_MACHO` | ON | Build LIEF with MachO module | - |
| `LIEF_COFF` | ON | Build LIEF with COFF module | Requires `LIEF_PE` |
| `LIEF_DEX` | ON | Build LIEF with DEX module | - |
| `LIEF_OAT` | ON | Build LIEF with OAT module | Requires `LIEF_ELF` and `LIEF_DEX` |
| `LIEF_VDEX` | ON | Build LIEF with VDEX module | Requires `LIEF_DEX` |
| `LIEF_ART` | ON | Build LIEF with ART module | - |

Note: `LIEF_COFF` and `LIEF_PE` are mutually dependent. If one is enabled, the other must also be enabled [cmake/LIEFOptions.cmake:39-44]().

Sources: [cmake/LIEFOptions.cmake:25-32](), [cmake/LIEFOptions.cmake:39-44](), [cmake/LIEFOptions.cmake:67-72]()

### Extended Features

LIEF Extended features provide advanced analysis capabilities and are toggled via the following flags:

| Option | Default | Description |
|--------|---------|-------------|
| `LIEF_DEBUG_INFO` | OFF | Build LIEF with DWARF/PDB support |
| `LIEF_OBJC` | OFF | Build LIEF with ObjC metadata support |
| `LIEF_DYLD_SHARED_CACHE` | OFF | Build LIEF with Dyld shared cache support |
| `LIEF_ASM` | OFF | Build LIEF with assembler/disassembler support |

Sources: [cmake/LIEFOptions.cmake:34-38]()

### Python Binding Specific Options

| Option | Default | Description | Dependencies |
|--------|---------|-------------|--------------|
| `LIEF_PYTHON_EDITABLE` | OFF | Make an editable build | `LIEF_PYTHON_API` |
| `LIEF_PY_LIEF_EXT_SHARED` | OFF | Use a 'SHARED' version of LIEF instead of a static one for Python bindings | `LIEF_PY_LIEF_EXT` |
| `LIEF_PYTHON_STATIC` | OFF | Internal usage for static Python bindings | `LIEF_PYTHON_API` |
| `LIEF_PYTHON_STABLE_ABI` | OFF | Compile LIEF Python bindings with the stable ABI | `LIEF_PYTHON_API` |
| `LIEF_PYTHON_FREE_THREADED` | OFF | Compile LIEF Python bindings with free-threading enabled | `LIEF_PYTHON_API` |

Sources: [cmake/LIEFOptions.cmake:51-65]()

## Build Process

### Prerequisites

- **CMake**: Version 3.24 or higher [CMakeLists.txt:1]()
- **C++ Compiler**: C++17 support required [api/python/CMakeLists.txt:72]()
- **Python**: 3.9+ for bindings [api/python/pyproject.toml:12]()
- **Git**: For version detection [CMakeLists.txt:22-23]()

### Compilation Workflow

#### Libraries only (SDK)
```console
$ git clone https://github.com/lief-project/LIEF.git
$ cd LIEF
$ mkdir build && cd build
$ cmake -DCMAKE_BUILD_TYPE=Release ..
$ cmake --build . --target LIB_LIEF --config Release
```
Sources: [CMakeLists.txt:111-112]()

#### Python Bindings
Python bindings use `nanobind` and can be configured via a TOML file.
```console
$ cd LIEF/api/python
$ pip install .
```
The `pyLIEF` module is built using `nanobind_add_module` [api/python/CMakeLists.txt:59-66]().

### Python Configuration (TOML)
The Python build backend uses `api/python/backend/config.py` to parse configuration from `config-default.toml` or a custom file specified by `PYLIEF_CONF`.

| Section | Key | Purpose |
|---------|-----|---------|
| `[lief.build]` | `type` | Build type (Release, Debug, etc.) |
| `[lief.formats]` | `elf`, `pe`, etc. | Toggle specific format support |
| `[lief.logging]` | `enabled`, `debug` | Configure logging level |

Sources: [api/python/backend/dynamic_provider.py:1-10](), [api/python/pyproject.toml:26-27]()

## Platform-Specific Considerations

### Windows (MSVC)
- **Runtime Library**: `CMAKE_MSVC_RUNTIME_LIBRARY` can be used to select the C++ runtime library.
- **Big Objects**: The `/bigobj` flag is automatically added for MSVC to handle large translation units [CMakeLists.txt:174]().
- **Parallelism**: Uses `/MP` for parallel compilation in MSVC IDE [cmake/LIEFCompilerFlags.cmake:103-113]().
- **Linker Flags**: `ws2_32` is linked for shared libraries [CMakeLists.txt:166]().

### Apple (macOS/iOS)
- **iOS**: Code signing is disabled by default for the library build by setting `CMAKE_XCODE_ATTRIBUTE_CODE_SIGNING_REQUIRED` and `CMAKE_XCODE_ATTRIBUTE_CODE_SIGNING_ALLOWED` to `NO` [CMakeLists.txt:81-85]().
- **macOS**: `MACOSX_RPATH` is enabled for Python modules, and `LINK_FLAGS` include `-undefined dynamic_lookup` [api/python/CMakeLists.txt:95-99]().

### Android
- Python modules link against `Python::Module` [api/python/CMakeLists.txt:123]().

## Installation and Packaging

LIEF supports installation via standard CMake `install()` commands.

```bash
cmake --install build --prefix /usr/local
```

### Components and Layout
- **Headers**: Installed to `include/LIEF` [CMakeLists.txt:510-514]()
- **Libraries**: Static (`LIEF.lib`/`libLIEF.a`) or Shared (`LIEF.dll`/`libLIEF.so`) [CMakeLists.txt:516-520]()
- **CMake Config**: Installed to `share/LIEF` or `lib/cmake/LIEF` for `find_package(LIEF)` support [CMakeLists.txt:522-526]()
- **Python Bindings**: Installed to `lib/python-${Python_VERSION}` if `LIEF_PYTHON_STATIC` is enabled [api/python/CMakeLists.txt:148-149]().

Sources: [CMakeLists.txt:502-546](), [api/python/CMakeLists.txt:148-149]()

## Sanitizer and Debugging Support

LIEF provides integrated support for LLVM sanitizers to aid development:

- `LIEF_ASAN`: Address sanitizer [cmake/LIEFOptions.cmake:75]()
- `LIEF_LSAN`: Leak sanitizer [cmake/LIEFOptions.cmake:76]()
- `LIEF_TSAN`: Thread sanitizer [cmake/LIEFOptions.cmake:77]()
- `LIEF_USAN`: Undefined behavior sanitizer [cmake/LIEFOptions.cmake:78]()

For debugging, setting `CMAKE_BUILD_TYPE=Debug` will enable appropriate compiler flags. For example, on GCC/Clang, `-Wall -Wextra -Wpedantic` are enabled [cmake/LIEFCompilerFlags.cmake:3-5]().
Python bindings can also link against sanitizers if enabled [api/python/CMakeLists.txt:135-140]().

Sources: [cmake/LIEFOptions.cmake:75-84](), [cmake/LIEFCompilerFlags.cmake:3-5](), [api/python/CMakeLists.txt:135-140]()

---

# Page: API Languages & Bindings

# API Languages & Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/python/lief/ART.pyi](api/python/lief/ART.pyi)
- [api/python/lief/Android.pyi](api/python/lief/Android.pyi)
- [api/python/lief/DEX.pyi](api/python/lief/DEX.pyi)
- [api/python/lief/ELF.pyi](api/python/lief/ELF.pyi)
- [api/python/lief/MachO.pyi](api/python/lief/MachO.pyi)
- [api/python/lief/OAT.pyi](api/python/lief/OAT.pyi)
- [api/python/lief/PE/__init__.pyi](api/python/lief/PE/__init__.pyi)
- [api/python/lief/VDEX.pyi](api/python/lief/VDEX.pyi)
- [api/python/lief/__init__.pyi](api/python/lief/__init__.pyi)
- [api/python/src/Abstract/pyBinary.cpp](api/python/src/Abstract/pyBinary.cpp)
- [api/python/src/ELF/objects/pyBinary.cpp](api/python/src/ELF/objects/pyBinary.cpp)
- [api/python/src/PE/objects/pyBinary.cpp](api/python/src/PE/objects/pyBinary.cpp)
- [api/python/src/PE/objects/resources/pyResourceNode.cpp](api/python/src/PE/objects/resources/pyResourceNode.cpp)
- [api/python/src/nanobind/extra/random_access_iterator.hpp](api/python/src/nanobind/extra/random_access_iterator.hpp)
- [api/python/src/pyIterator.hpp](api/python/src/pyIterator.hpp)
- [api/rust/crates/Cargo.lock](api/rust/crates/Cargo.lock)
- [api/rust/crates/Cargo.toml](api/rust/crates/Cargo.toml)
- [api/rust/crates/lief-ffi/src/elf/binary.rs](api/rust/crates/lief-ffi/src/elf/binary.rs)
- [api/rust/crates/lief-ffi/src/generic/binary.rs](api/rust/crates/lief-ffi/src/generic/binary.rs)
- [api/rust/crates/lief-ffi/src/macho/binary.rs](api/rust/crates/lief-ffi/src/macho/binary.rs)
- [api/rust/crates/lief-ffi/src/pe/binary.rs](api/rust/crates/lief-ffi/src/pe/binary.rs)
- [api/rust/crates/lief/src/elf/binary.rs](api/rust/crates/lief/src/elf/binary.rs)
- [api/rust/crates/lief/src/generic.rs](api/rust/crates/lief/src/generic.rs)
- [api/rust/crates/lief/src/lib.rs](api/rust/crates/lief/src/lib.rs)
- [api/rust/crates/lief/src/macho/binary.rs](api/rust/crates/lief/src/macho/binary.rs)
- [api/rust/crates/lief/src/pe/binary.rs](api/rust/crates/lief/src/pe/binary.rs)
- [api/rust/examples/Cargo.lock](api/rust/examples/Cargo.lock)
- [api/rust/include/LIEF/rust/Abstract/Binary.hpp](api/rust/include/LIEF/rust/Abstract/Binary.hpp)
- [api/rust/include/LIEF/rust/ELF/Binary.hpp](api/rust/include/LIEF/rust/ELF/Binary.hpp)
- [api/rust/include/LIEF/rust/MachO/Binary.hpp](api/rust/include/LIEF/rust/MachO/Binary.hpp)
- [api/rust/include/LIEF/rust/PE/Binary.hpp](api/rust/include/LIEF/rust/PE/Binary.hpp)
- [doc/code/rust/Cargo.lock](doc/code/rust/Cargo.lock)
- [doc/code/rust/src/elf.rs](doc/code/rust/src/elf.rs)
- [doc/code/rust/src/macho.rs](doc/code/rust/src/macho.rs)
- [tests/abstract/test_abstract.py](tests/abstract/test_abstract.py)
- [tools/Cargo.lock](tools/Cargo.lock)
- [tools/Cargo.toml](tools/Cargo.toml)

</details>



LIEF provides multi-language bindings that enable developers to interact with binary formats through their preferred programming language. The core C++ library serves as the foundation for Python, Rust, and C bindings, each offering different levels of functionality and integration approaches.

## Supported Language Bindings

LIEF supports four primary language interfaces with varying levels of functionality:

| Language | Implementation | Completeness | Build System |
|----------|---------------|--------------|--------------|
| **C++** | Native (C++17) | Full (Source of truth) | CMake |
| **Python** | `nanobind` | Full API coverage | `scikit-build-core` / `pip` |
| **Rust** | `cxx` + FFI | Growing API coverage | `cargo` workspace |
| **C** | Static Wrapper | Limited (ELF/PE/Mach-O) | CMake |

### Language Binding Architecture

The following diagram illustrates how language-specific entities map to the underlying C++ implementation.

```mermaid
graph TD
    subgraph "LIEF_Core_CPP" ["LIEF Core (C++17)"]
        LIEF_Parser_parse["LIEF::Parser::parse()"]
        LIEF_Binary["LIEF::Binary"]
        LIEF_ELF_Binary["LIEF::ELF::Binary"]
        LIEF_PE_Binary["LIEF::PE::Binary"]
    end
    
    subgraph "Python_Binding" ["Python Binding (nanobind)"]
        Py_lief_parse["lief.parse()"]
        Py_ELF_parse["lief.ELF.parse()"]
        Py_PE_parse["lief.PE.parse()"]
        Py_Binary["lief.Binary"]
    end
    
    subgraph "Rust_Binding" ["Rust Binding (cxx)"]
        Rust_Binary_parse["lief::Binary::parse()"]
        Rust_PE_Binary["lief::pe::Binary"]
        Rust_ELF_Binary["lief::elf::Binary"]
    end

    Py_lief_parse -- "calls" --> LIEF_Parser_parse
    Py_Binary -- "wraps" --> LIEF_Binary
    Rust_Binary_parse -- "FFI call" --> LIEF_Parser_parse
    Rust_PE_Binary -- "wraps" --> LIEF_PE_Binary
    Rust_ELF_Binary -- "wraps" --> LIEF_ELF_Binary
```

Sources: [api/python/lief/__init__.pyi:471-500](), [api/rust/crates/lief/src/generic.rs:1-50](), [api/python/src/PE/objects/pyBinary.cpp:50-57]()

## Python Bindings

LIEF's Python bindings are the most feature-complete after C++. They are implemented using `nanobind` [api/python/src/PE/objects/pyBinary.cpp:36-43]() and provide comprehensive type stubs (`.pyi` files) for modern IDE support.

### Module Structure
The Python API mirrors the C++ namespace structure through sub-modules:
* `lief.ELF`: [api/python/lief/ELF.pyi:1-458]()
* `lief.PE`: [api/python/lief/PE.pyi:1-304]()
* `lief.MachO`: [api/python/lief/MachO.pyi:1-362]()
* `lief.objc` / `lief.dwarf` / `lief.pdb`: [api/python/lief/__init__.pyi:24-28]()

### Key Capabilities
* **Universal Entry**: `lief.parse()` handles various inputs including `memoryview`, `bytes`, and file paths [api/python/lief/__init__.pyi:555-601]().
* **Error Handling**: Uses `lief.lief_errors` enum for consistent error reporting across the binding boundary [api/python/lief/__init__.pyi:139-170]().
* **JSON Serialization**: Direct export of binary objects to JSON via `lief.to_json()` [api/python/lief/__init__.pyi:184-184]().

Sources: [api/python/lief/__init__.pyi:1-30](), [api/python/src/ELF/objects/pyBinary.cpp:58-80]()

## Rust Bindings

Rust support is implemented via a multi-crate workspace. It leverages `cxx` for safe C++ interop rather than raw pointers where possible.

### Crate Hierarchy
* **`lief-ffi`**: Low-level C++ bindings using `cxx`. It defines the raw interface to C++ classes like `ELF_Binary` and `PE_Binary` [api/rust/crates/lief-ffi/src/lib.rs]().
* **`lief`**: Idiomatic Rust wrapper. It provides the `Binary` enum to wrap format-specific binaries [api/rust/crates/lief/src/generic.rs:25-45]().

### Data Flow: Rust to C++
The Rust API uses specialized C++ headers to bridge the two languages, providing iterators and span-based data access.

```mermaid
sequenceDiagram
    participant App as Rust Application
    participant RS as lief::Binary::parse
    participant FFI as lief_ffi::generic::parse
    participant Bridge as LIEF::rust::AbstractBinary (C++)
    participant Core as LIEF::Parser

    App->>RS: Binary::parse("my.exe")
    RS->>FFI: generic_parse("my.exe")
    FFI->>Bridge: AbstractBinary::parse("my.exe")
    Bridge->>Core: LIEF::Parser::parse("my.exe")
    Core-->>Bridge: std::unique_ptr<LIEF::Binary>
    Bridge-->>FFI: Opaque C++ Pointer
    FFI-->>RS: lief_ffi::Binary
    RS-->>App: lief::Binary::PE(pe_bin)
```

Sources: [api/rust/include/LIEF/rust/ELF/Binary.hpp:114-130](), [api/rust/crates/lief/src/generic.rs:48-65](), [api/rust/include/LIEF/rust/PE/Binary.hpp:1-50]()

## Cross-Language API Consistency

LIEF maintains a "mirrored" API design. Whether using C++, Python, or Rust, the method names and object hierarchies remain consistent.

| Feature | C++ Entity | Python Entity | Rust Entity |
|---------|------------|---------------|-------------|
| **Sections** | `Binary::sections()` | `binary.sections` | `pe.sections()` |
| **Parsing** | `LIEF::Parser::parse()` | `lief.parse()` | `lief::Binary::parse()` |
| **Headers** | `Binary::header()` | `binary.header` | `pe.header()` |
| **Relocations**| `Binary::relocations()`| `binary.relocations`| `pe.relocations()` |

### Format Specifics
* **ELF**: Access to dynamic symbols, segments, and notes is consistent across `lief.ELF.Binary` [api/python/lief/ELF.pyi:459-480]() and Rust's `ELF_Binary` wrapper [api/rust/include/LIEF/rust/ELF/Binary.hpp:144-233]().
* **PE**: Rich Header and Authenticode signatures are exposed via `lief.PE.Binary` [api/python/src/PE/objects/pyBinary.cpp:166-186]() and corresponding Rust FFI headers [api/rust/include/LIEF/rust/PE/Binary.hpp]().
* **Mach-O**: Fat binary support is abstracted; `lief.parse()` in Python returns a `FatBinary` for Mach-O [api/python/lief/MachO.pyi:272-272](), similar to the C++ `MachO::Parser` [README.md:191-197]().

Sources: [api/python/lief/__init__.pyi:289-350](), [api/rust/include/LIEF/rust/MachO/Binary.hpp:73-155](), [tests/abstract/test_abstract.py:7-48]()

---

# Page: LIEF Extended Features

# LIEF Extended Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/lief/dsc.pyi](api/python/lief/dsc.pyi)
- [api/python/lief/pdb/types.pyi](api/python/lief/pdb/types.pyi)
- [api/python/src/DWARF/editor/pyEnumType.cpp](api/python/src/DWARF/editor/pyEnumType.cpp)
- [api/python/src/DWARF/types/pyEnum.cpp](api/python/src/DWARF/types/pyEnum.cpp)
- [api/python/src/DyldSharedCache/pyDyldSharedCache.cpp](api/python/src/DyldSharedCache/pyDyldSharedCache.cpp)
- [api/python/src/PDB/types/pyMethod.cpp](api/python/src/PDB/types/pyMethod.cpp)
- [api/python/src/PDB/types/pySimple.cpp](api/python/src/PDB/types/pySimple.cpp)
- [api/python/src/asm/x86/pyInstruction.cpp](api/python/src/asm/x86/pyInstruction.cpp)
- [api/rust/crates/lief-ffi/src/asm/x86/instruction.rs](api/rust/crates/lief-ffi/src/asm/x86/instruction.rs)
- [api/rust/crates/lief/src/assembly/x86/instruction.rs](api/rust/crates/lief/src/assembly/x86/instruction.rs)
- [api/rust/crates/lief/tests/disassembler_test.rs](api/rust/crates/lief/tests/disassembler_test.rs)
- [api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp](api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp)
- [api/rust/include/LIEF/rust/DWARF/types/Enum.hpp](api/rust/include/LIEF/rust/DWARF/types/Enum.hpp)
- [api/rust/include/LIEF/rust/PDB/types/Method.hpp](api/rust/include/LIEF/rust/PDB/types/Method.hpp)
- [api/rust/include/LIEF/rust/PDB/types/Simple.hpp](api/rust/include/LIEF/rust/PDB/types/Simple.hpp)
- [api/rust/include/LIEF/rust/asm/Instruction.hpp](api/rust/include/LIEF/rust/asm/Instruction.hpp)
- [api/rust/include/LIEF/rust/asm/x86/Instruction.hpp](api/rust/include/LIEF/rust/asm/x86/Instruction.hpp)
- [doc/code/cpp/disassembler.cpp](doc/code/cpp/disassembler.cpp)
- [doc/code/python/disassembler.py](doc/code/python/disassembler.py)
- [doc/code/rust/src/disassembler.rs](doc/code/rust/src/disassembler.rs)
- [include/LIEF/DWARF/editor/EnumType.hpp](include/LIEF/DWARF/editor/EnumType.hpp)
- [include/LIEF/DWARF/types/Enum.hpp](include/LIEF/DWARF/types/Enum.hpp)
- [include/LIEF/DyldSharedCache/DyldSharedCache.hpp](include/LIEF/DyldSharedCache/DyldSharedCache.hpp)
- [include/LIEF/DyldSharedCache/Dylib.hpp](include/LIEF/DyldSharedCache/Dylib.hpp)
- [include/LIEF/DyldSharedCache/caching.hpp](include/LIEF/DyldSharedCache/caching.hpp)
- [include/LIEF/PDB/types/Method.hpp](include/LIEF/PDB/types/Method.hpp)
- [include/LIEF/PDB/types/Simple.hpp](include/LIEF/PDB/types/Simple.hpp)
- [include/LIEF/asm/Engine.hpp](include/LIEF/asm/Engine.hpp)
- [include/LIEF/asm/Instruction.hpp](include/LIEF/asm/Instruction.hpp)
- [include/LIEF/asm/x86/Instruction.hpp](include/LIEF/asm/x86/Instruction.hpp)
- [src/DWARF/dwarf.cpp](src/DWARF/dwarf.cpp)
- [src/PDB/pdb.cpp](src/PDB/pdb.cpp)
- [src/asm/asm.cpp](src/asm/asm.cpp)
- [src/dyld-shared-cache/dyldsc.cpp](src/dyld-shared-cache/dyldsc.cpp)
- [tests/assembly/test_x86.py](tests/assembly/test_x86.py)
- [tests/dex/test_dex.py](tests/dex/test_dex.py)
- [tests/dwarf/test_binaryninja.py](tests/dwarf/test_binaryninja.py)
- [tests/dwarf/test_types.py](tests/dwarf/test_types.py)
- [tests/elf/test_747.py](tests/elf/test_747.py)
- [tests/elf/test_760.py](tests/elf/test_760.py)

</details>



LIEF Extended is an enhanced, proprietary version of the LIEF library designed to provide deep inspection and modification capabilities for metadata and artifacts that fall outside the scope of the core open-source project [doc/sphinx/extended/intro.rst:9-15](). While the regular version focuses on the structural parsing of ELF, PE, and Mach-O formats, the Extended version adds support for debug information (DWARF/PDB), Apple-specific technologies (Dyld Shared Cache, Objective-C), and low-level code manipulation (Disassembler/Assembler) [doc/sphinx/extended/intro.rst:18-46]().

## Feature Comparison

The following table highlights the primary differences between the Regular and Extended versions of the library.

| Feature / Module | Regular Version | Extended Version | Implementation Note |
| :--- | :---: | :---: | :--- |
| **ELF / PE / Mach-O** | Yes | Yes | Core structural support [doc/sphinx/extended/intro.rst:21-26]() |
| **Android (DEX/OAT/ART)** | Yes | Yes | Mobile format support [doc/sphinx/extended/intro.rst:27-34]() |
| **DWARF Debug Info** | No | **Yes** | Based on LLVM [doc/sphinx/extended/intro.rst:37]() |
| **PDB Debug Info** | No | **Yes** | Based on LLVM [doc/sphinx/extended/intro.rst:35]() |
| **Objective-C Metadata** | No | **Yes** | Based on iCDump [doc/sphinx/extended/intro.rst:39]() |
| **Dyld Shared Cache** | No | **Yes** | Apple system cache support [doc/sphinx/extended/intro.rst:41]() |
| **Disassembler** | No | **Yes** | Multi-arch (x86, ARM, etc.) [doc/sphinx/extended/intro.rst:43]() |
| **Assembler** | No | **Yes** | Code generation via LLVM [doc/sphinx/extended/intro.rst:45]() |

Sources: [doc/sphinx/extended/intro.rst:18-46](), [include/LIEF/LIEF.hpp]()

## DWARF & PDB Debug Information

LIEF Extended provides a unified interface to access debug information across different platforms. This is primarily exposed through the `LIEF::DebugInfo` abstract class, which can be downcast to `LIEF::dwarf::DebugInfo` or `LIEF::pdb::DebugInfo` [src/DWARF/dwarf.cpp:18-19](), [src/PDB/pdb.cpp:19]().

### DWARF Implementation
The DWARF module allows for the navigation of `CompilationUnit` objects to find functions, variables, and complex types [src/DWARF/dwarf.cpp:17-25]().

*   **Data Flow**: When a binary is parsed, the `debug_info()` method returns a handler to the DWARF data [tests/dwarf/test_types.py:10-12]().
*   **Type System**: Supports complex types including `ClassLike`, `Pointer`, `Array`, `Structure`, and `Enum` [src/DWARF/dwarf.cpp:38-61]().
*   **Editor**: LIEF Extended includes a `DWARF::Editor` for modifying or adding DWARF entries [src/DWARF/dwarf.cpp:19]().

### PDB Implementation
The PDB module provides access to Program Database files, which store debug information for Windows executables.
*   **Data Flow**: The `DebugInfo::from_file` static method is used to parse a PDB file [src/PDB/pdb.cpp:111-114]().
*   **Type System**: Supports various PDB types such as `Simple`, `Array`, `BitField`, `ClassLike` (including `Class`, `Structure`, `Interface`, `Union`), `Enum`, `Function`, `Modifier`, and `Pointer` [src/PDB/pdb.cpp:25-35](), [api/python/lief/pdb/types.pyi:7-239]().
*   **Symbols**: Provides access to `PublicSymbol` objects [src/PDB/pdb.cpp:21]().

### Code Entity Space: DWARF Entities
The following diagram maps the logical DWARF structures to their C++ implementation classes in LIEF.

**DWARF Entities and LIEF Classes**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CU_NL["Compilation Unit"]
        FUNC_NL["Function"]
        VAR_NL["Variable"]
        TYPE_NL["Type"]
        EDITOR_NL["DWARF Editor"]
    end

    subgraph "Code Entity Space (LIEF::dwarf)"
        L_CU["LIEF::dwarf::CompilationUnit"]
        L_FUNC["LIEF::dwarf::Function"]
        L_VAR["LIEF::dwarf::Variable"]
        L_TYPE["LIEF::dwarf::Type"]
        L_EDITOR["LIEF::dwarf::Editor"]
        L_INST["LIEF::assembly::Instruction"]
    end

    CU_NL --> L_CU
    FUNC_NL --> L_FUNC
    VAR_NL --> L_VAR
    TYPE_NL --> L_TYPE
    EDITOR_NL --> L_EDITOR
    
    L_CU -- "compilation_units()" --> L_CU
    L_CU -- "find_function()" --> L_FUNC
    L_CU -- "find_variable()" --> L_VAR
    L_FUNC -- "instructions()" --> L_INST
    L_EDITOR -- "edit_type()" --> L_TYPE
    L_EDITOR -- "edit_function()" --> L_FUNC
    L_EDITOR -- "edit_variable()" --> L_VAR
```
Sources: [src/DWARF/dwarf.cpp:69-108](), [src/DWARF/dwarf.cpp:115-162](), [src/DWARF/dwarf.cpp:244-246](), [src/DWARF/dwarf.cpp:250-253](), [src/DWARF/dwarf.cpp:28-36]()

### Code Entity Space: PDB Entities
The following diagram maps the logical PDB structures to their C++ implementation classes in LIEF.

**PDB Entities and LIEF Classes**
```mermaid
graph TD
    subgraph "Natural Language Space"
        DI_NL["Debug Information"]
        CU_NL["Compilation Unit"]
        PS_NL["Public Symbol"]
        TYPE_NL["Type"]
        FUNC_NL["Function"]
    end

    subgraph "Code Entity Space (LIEF::pdb)"
        L_DI["LIEF::pdb::DebugInfo"]
        L_CU["LIEF::pdb::CompilationUnit"]
        L_PS["LIEF::pdb::PublicSymbol"]
        L_TYPE["LIEF::pdb::Type"]
        L_FUNC["LIEF::pdb::Function"]
    end

    DI_NL --> L_DI
    CU_NL --> L_CU
    PS_NL --> L_PS
    TYPE_NL --> L_TYPE
    FUNC_NL --> L_FUNC

    L_DI -- "compilation_units()" --> L_CU
    L_DI -- "public_symbols()" --> L_PS
    L_DI -- "types()" --> L_TYPE
    L_CU -- "functions()" --> L_FUNC
```
Sources: [src/PDB/pdb.cpp:74-83](), [src/PDB/pdb.cpp:132-133](), [src/PDB/pdb.cpp:151-154](), [src/PDB/pdb.cpp:216-217]()

## Dyld Shared Cache (DSC)

LIEF Extended provides specialized support for the Apple Dyld Shared Cache, which aggregates system libraries into a single large blob for performance [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:39-40]().

### Key Components
*   **`DyldSharedCache`**: The main entry point representing the cache file [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:40]().
*   **`Dylib`**: Represents an individual Mach-O library extracted or mapped within the cache [include/LIEF/DyldSharedCache/Dylib.hpp:20]().
*   **`MappingInfo`**: Describes how segments are mapped into memory [include/LIEF/DyldSharedCache/MappingInfo.hpp:20]().
*   **`SubCache`**: Represents a split sub-cache within a main shared cache [include/LIEF/DyldSharedCache/SubCache.hpp:20]().

### Functionality
The library supports various versions of the DSC, ranging from `DYLD_95_3` to `DYLD_1284_13` [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:45-58](). It allows searching for libraries by virtual address (`find_lib_from_va`) or path (`find_lib_from_path`) [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:150-156](). The `DyldSharedCache` class also provides methods to iterate over `Dylib` objects, `MappingInfo` objects, and `SubCache` objects [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:179-208]().

Sources: [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:40-208](), [api/python/src/DyldSharedCache/pyDyldSharedCache.cpp:21-169]()

## Disassembler and Assembler

The Extended version integrates LLVM-based disassembly and assembly engines into the LIEF `Binary` abstraction [src/asm/asm.cpp:131-176]().

### Disassembly Engine
Disassembly is "lazy"; instructions are only processed as the iterator is advanced [include/LIEF/asm/Instruction.hpp:41-42]().
*   **Entry Point**: `Binary::disassemble(address)` [src/asm/asm.cpp:131-140]().
*   **Architectures**: x86/x86-64, ARM, AArch64, RISC-V, MIPS, PowerPC, and eBPF [src/asm/asm.cpp:20-76]().
*   **Operand Inspection**: For x86 and AArch64, LIEF provides detailed operand analysis (Registers, Memory, Immediates) [doc/code/python/disassembler.py:47-79]().
*   **Instruction Properties**: `Instruction` objects expose properties like `is_call`, `is_branch`, `is_memory_access`, `is_return`, etc. [include/LIEF/asm/Instruction.hpp:110-169]().

### Assembly Engine
The `Binary::assemble` methods allow converting assembly strings or LLVM `MCInst` objects into raw bytes [src/asm/asm.cpp:154-172](). This enables dynamic code generation and patching.

### Code Entity Space: Assembly Mapping
Mapping of the generic assembly interface to architecture-specific implementations.

**Assembly Entities and LIEF Classes**
```mermaid
graph LR
    subgraph "LIEF::assembly"
        INST["LIEF::assembly::Instruction"]
        ENG["LIEF::assembly::Engine"]
        BIN["LIEF::Abstract::Binary"]
    end

    subgraph "Specific Implementations"
        X86_I["LIEF::assembly::x86::Instruction"]
        A64_I["LIEF::assembly::aarch64::Instruction"]
        RV_I["LIEF::assembly::riscv::Instruction"]
        X86_OP["LIEF::assembly::x86::Operand"]
        A64_OP["LIEF::assembly::aarch64::Operand"]
    end

    INST <|-- X86_I
    INST <|-- A64_I
    INST <|-- RV_I

    BIN -- "disassemble()" --> INST
    BIN -- "assemble()" --> ENG
    X86_I -- "operands()" --> X86_OP
    A64_I -- "operands()" --> A64_OP
```
Sources: [src/asm/asm.cpp:131-176](), [include/LIEF/asm/Instruction.hpp:38-84](), [api/python/src/asm/x86/pyInstruction.cpp:21-28](), [doc/code/python/disassembler.py:47-79]()

## Technical Implementation Details

### Binary Serialization
LIEF Extended utilizes `vector_iostream` for complex binary reconstruction, supporting ULEB128/SLEB128 encoding and fixup recording [include/LIEF/iostream.hpp:32-40]().

*   **Fixups**: The `record_fixup` and `apply_fixup` functions allow the library to track offsets that need to be patched once final addresses are known [include/LIEF/iostream.hpp:225-244]().
*   **Endianness**: Automatic endian swapping is handled via `swap_endian` templates within the stream writer [include/LIEF/iostream.hpp:104-110]().

### Versioning and Access
LIEF Extended uses an incremental build number (e.g., `0.16.0.2380`) to track internal changes that may not be reflected in the public LIEF `main` branch [doc/sphinx/extended/intro.rst:68-94](). Users can verify the extended status via the `__extended__` property in Python [doc/sphinx/extended/intro.rst:113-119]().

Sources: [include/LIEF/iostream.hpp:32-260](), [src/iostream.cpp:20-135](), [doc/sphinx/extended/intro.rst:65-119]()

---

# Page: Core Architecture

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

# Page: Binary Parsing System

# Binary Parsing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/rust/include/LIEF/rust/utils.hpp](api/rust/include/LIEF/rust/utils.hpp)
- [include/LIEF/ART/Parser.hpp](include/LIEF/ART/Parser.hpp)
- [include/LIEF/Abstract/Parser.hpp](include/LIEF/Abstract/Parser.hpp)
- [include/LIEF/Abstract/Section.hpp](include/LIEF/Abstract/Section.hpp)
- [include/LIEF/BinaryStream/BinaryStream.hpp](include/LIEF/BinaryStream/BinaryStream.hpp)
- [include/LIEF/BinaryStream/FileStream.hpp](include/LIEF/BinaryStream/FileStream.hpp)
- [include/LIEF/BinaryStream/MemoryStream.hpp](include/LIEF/BinaryStream/MemoryStream.hpp)
- [include/LIEF/BinaryStream/SpanStream.hpp](include/LIEF/BinaryStream/SpanStream.hpp)
- [include/LIEF/BinaryStream/VectorStream.hpp](include/LIEF/BinaryStream/VectorStream.hpp)
- [include/LIEF/DEX/Parser.hpp](include/LIEF/DEX/Parser.hpp)
- [include/LIEF/ELF/utils.hpp](include/LIEF/ELF/utils.hpp)
- [include/LIEF/MachO/utils.hpp](include/LIEF/MachO/utils.hpp)
- [include/LIEF/OAT/Parser.hpp](include/LIEF/OAT/Parser.hpp)
- [include/LIEF/VDEX/Parser.hpp](include/LIEF/VDEX/Parser.hpp)
- [include/LIEF/iostream.hpp](include/LIEF/iostream.hpp)
- [include/LIEF/utils.hpp](include/LIEF/utils.hpp)
- [src/ART/Parser.cpp](src/ART/Parser.cpp)
- [src/Abstract/Parser.cpp](src/Abstract/Parser.cpp)
- [src/Abstract/Section.cpp](src/Abstract/Section.cpp)
- [src/BinaryStream/BinaryStream.cpp](src/BinaryStream/BinaryStream.cpp)
- [src/BinaryStream/CMakeLists.txt](src/BinaryStream/CMakeLists.txt)
- [src/BinaryStream/FileStream.cpp](src/BinaryStream/FileStream.cpp)
- [src/BinaryStream/MemoryStream.cpp](src/BinaryStream/MemoryStream.cpp)
- [src/BinaryStream/SpanStream.cpp](src/BinaryStream/SpanStream.cpp)
- [src/BinaryStream/VectorStream.cpp](src/BinaryStream/VectorStream.cpp)
- [src/DEX/Parser.cpp](src/DEX/Parser.cpp)
- [src/DEX/hash.cpp](src/DEX/hash.cpp)
- [src/DEX/json.cpp](src/DEX/json.cpp)
- [src/ELF/DataHandler/Handler.cpp](src/ELF/DataHandler/Handler.cpp)
- [src/ELF/DataHandler/Handler.hpp](src/ELF/DataHandler/Handler.hpp)
- [src/ELF/utils.cpp](src/ELF/utils.cpp)
- [src/MachO/ThreadLocalVariables.cpp](src/MachO/ThreadLocalVariables.cpp)
- [src/MachO/utils.cpp](src/MachO/utils.cpp)
- [src/OAT/Parser.cpp](src/OAT/Parser.cpp)
- [src/OAT/Parser.tcc](src/OAT/Parser.tcc)
- [src/VDEX/Parser.cpp](src/VDEX/Parser.cpp)
- [src/iostream.cpp](src/iostream.cpp)
- [src/utils.cpp](src/utils.cpp)
- [tests/api/test_demangle.py](tests/api/test_demangle.py)
- [tests/unittests/test_binarystream.cpp](tests/unittests/test_binarystream.cpp)
- [tests/unittests/test_iostream.cpp](tests/unittests/test_iostream.cpp)

</details>



The Binary Parsing System provides LIEF's universal parsing interface and stream-based binary processing infrastructure. It handles format detection, data source abstraction, and the foundational mechanisms that enable all binary format parsers in LIEF to read and process binary data consistently.

The system centers around two key abstractions: a universal parsing entry point that automatically detects binary formats, and a `BinaryStream` hierarchy that provides uniform access to binary data from various sources (files, memory buffers, raw memory, etc.).

For information about modifying binaries after parsing, see [Binary Modification & Writing](2.2).

## Universal Parsing Interface

LIEF provides a universal parsing entry point through `LIEF::Parser::parse()` that automatically detects the binary format and delegates to the appropriate format-specific parser. This interface abstracts away format detection and provides a consistent API across all supported binary formats.

### Universal Parse Function

The universal parsing interface accepts multiple input types and automatically handles format detection:

```mermaid
flowchart TD
    liefparse["Parser::parse()"] --> detectinput["Input Type Detection"]
    detectinput --> filepath["std::string filename"] 
    detectinput --> vector["std::vector&lt;uint8_t&gt;"]
    detectinput --> stream["std::unique_ptr&lt;BinaryStream&gt;"]
    
    filepath --> formatdetect["Format Detection (is_elf, is_pe, etc)"]
    vector --> formatdetect
    stream --> formatdetect
    
    formatdetect --> elfmagic["ELF::is_elf()"]
    formatdetect --> pemagic["PE::is_pe()"]
    formatdetect --> machomagic["MachO::is_macho()"]
    formatdetect --> oatmagic["OAT::is_oat()"]
    
    elfmagic --> elfparser["ELF::Parser::parse()"]
    pemagic --> peparser["PE::Parser::parse()"]
    machomagic --> machoparser["MachO::Parser::parse()"]
    oatmagic --> oatparser["OAT::Parser::parse()"]
    
    elfparser --> binary["std::unique_ptr&lt;Binary&gt;"]
    peparser --> binary
    machoparser --> binary
    oatparser --> binary
```

Sources: `[src/Abstract/Parser.cpp:56-157]()`, `[include/LIEF/Abstract/Parser.hpp:33-45]()`

## BinaryStream Architecture

The `BinaryStream` hierarchy provides a uniform interface for reading binary data from different sources. All format-specific parsers use this abstraction to access binary data, enabling consistent behavior regardless of the data source.

### BinaryStream Class Hierarchy

```mermaid
classDiagram
    class BinaryStream {
        <<abstract>>
        +STREAM_TYPE type()
        +uint64_t size()
        +result~T~ read()
        +result~T~ peek()
        +result~string~ read_string()
        +ok_error_t read_data(vector~uint8_t~, size)
        +setpos(size_t pos)
        +increment_pos(size_t value)
        +bool can_read(offset, size)
        #virtual read_at(offset, size, va)*
        #virtual peek_in(dst, offset, size, va)
        #bool endian_swap_
        #size_t pos_
    }
    
    class VectorStream {
        -std::vector~uint8_t~ binary_
        -uint64_t size_
        +static from_file(filename)
        +move_content()
        +slice(offset, size)
        #read_at(offset, size, va)
    }
    
    class SpanStream {
        -span~const uint8_t~ data_
        +static from_vector(data)
        +static from_array(data)
        +slice(offset, size)
        +content()
        #read_at(offset, size, va)
    }
    
    class FileStream {
        -std::ifstream ifs_
        -uint64_t size_
        +static from_file(filename)
        +content()
        #read_at(offset, size, va)
        +peek_in(dst, offset, size, va)
    }
    
    class MemoryStream {
        -uintptr_t baseaddr_
        -uint64_t size_
        -Binary* binary_
        +base_address()
        +binary(Binary& bin)
        #read_at(offset, size, va)
    }
    
    BinaryStream <|-- VectorStream
    BinaryStream <|-- SpanStream  
    BinaryStream <|-- FileStream
    BinaryStream <|-- MemoryStream
```

Sources: `[include/LIEF/BinaryStream/BinaryStream.hpp:33-55]()`, `[include/LIEF/BinaryStream/VectorStream.hpp:29-94]()`, `[include/LIEF/BinaryStream/SpanStream.hpp:32-126]()`, `[include/LIEF/BinaryStream/FileStream.hpp:30-77]()`, `[include/LIEF/BinaryStream/MemoryStream.hpp:27-86]()`

### Stream Type Enumeration

The `BinaryStream` base class defines different stream types through the `STREAM_TYPE` enumeration:

| Stream Type | Purpose | Value |
|-------------|---------|---------|
| `VECTOR` | In-memory vector data | `[include/LIEF/BinaryStream/BinaryStream.hpp:41]()` |
| `MEMORY` | Memory-mapped data | `[include/LIEF/BinaryStream/BinaryStream.hpp:42]()` |
| `SPAN` | Non-owning view of data | `[include/LIEF/BinaryStream/BinaryStream.hpp:43]()` |
| `FILE` | File-based streaming | `[include/LIEF/BinaryStream/BinaryStream.hpp:44]()` |
| `DUMP` | Dumped memory data | `[include/LIEF/BinaryStream/BinaryStream.hpp:45]()` |
| `ELF_DATA_HANDLER` | ELF-specific data handling | `[include/LIEF/BinaryStream/BinaryStream.hpp:47]()` |

Sources: `[include/LIEF/BinaryStream/BinaryStream.hpp:39-48]()`

### Stream Capabilities and Usage

#### VectorStream
- **Purpose**: Owns binary data in memory as `std::vector<uint8_t>`.
- **Key Methods**: `from_file()` `[src/BinaryStream/VectorStream.cpp:27]()`, `move_content()` `[include/LIEF/BinaryStream/VectorStream.hpp:58]()`, `slice()` `[src/BinaryStream/VectorStream.cpp:44]()`.
- **Use Case**: Loading files into memory for manipulation where LIEF takes ownership of the buffer.

#### SpanStream  
- **Purpose**: Non-owning view over existing data using `LIEF::span`.
- **Key Methods**: `from_vector()` `[include/LIEF/BinaryStream/SpanStream.hpp:38]()`, `slice()` `[include/LIEF/BinaryStream/SpanStream.hpp:92]()`.
- **Use Case**: Lightweight access to subsets of binary data without copying.

#### FileStream
- **Purpose**: Streaming access to files via `std::ifstream`.
- **Key Methods**: `from_file()` `[include/LIEF/BinaryStream/FileStream.hpp:32]()`, `peek_in()` `[include/LIEF/BinaryStream/FileStream.hpp:58]()`.
- **Use Case**: Memory-efficient parsing where data is read from disk on demand.

#### MemoryStream
- **Purpose**: Access to raw memory addresses.
- **Key Methods**: `base_address()` `[include/LIEF/BinaryStream/MemoryStream.hpp:47]()`, `read_at()` `[src/BinaryStream/MemoryStream.cpp:28]()`.
- **Use Case**: Runtime binary analysis and process memory inspection. It supports virtual address translation if a `Binary` object is associated `[include/LIEF/BinaryStream/MemoryStream.hpp:63]()`.

Sources: `[src/BinaryStream/VectorStream.cpp:27-51]()`, `[include/LIEF/BinaryStream/SpanStream.hpp:92-103]()`, `[include/LIEF/BinaryStream/FileStream.hpp:58-68]()`, `[src/BinaryStream/MemoryStream.cpp:28-40]()`

## Stream-Based Data Access

### Core Reading Interface

The `BinaryStream` class provides templated methods for type-safe data reading with automatic endianness handling:

#### Reading Operations

| Method | Purpose | Behavior |
|--------|---------|----------|
| `read<T>()` | Read and advance position | Advances stream `pos_` by `sizeof(T)` |
| `peek<T>()` | Read without advancing | Preserves current stream `pos_` |
| `read_string()` | Read null-terminated string | Advances past string + null terminator `[src/BinaryStream/BinaryStream.cpp:148]()` |
| `read_uleb128()` | Read ULEB128 encoded value | Variable-length integer decoding `[src/BinaryStream/BinaryStream.cpp:70]()` |
| `read_sleb128()` | Read SLEB128 encoded value | Signed variable-length integer `[src/BinaryStream/BinaryStream.cpp:109]()` |
| `read_dwarf_encoded()` | Read DWARF encoded value | Decodes based on DWARF EH encoding `[src/BinaryStream/BinaryStream.cpp:28]()` |

Sources: `[include/LIEF/BinaryStream/BinaryStream.hpp:71-89]()`, `[src/BinaryStream/BinaryStream.cpp:28-155]()`

### Position Management

The stream system tracks the current offset internally via `pos_`. Users can manipulate this via `setpos()`, `increment_pos()`, and `decrement_pos()`:

- `setpos(size_t pos)`: Directly sets the stream pointer `[include/LIEF/BinaryStream/BinaryStream.hpp:182]()`.
- `increment_pos(size_t value)`: Moves the pointer forward `[include/LIEF/BinaryStream/BinaryStream.hpp:186]()`.
- `decrement_pos(size_t value)`: Moves the pointer backward with underflow protection `[include/LIEF/BinaryStream/BinaryStream.hpp:191]()`.

## ELF Data Handler Integration

The ELF format includes a specialized `DataHandler` system that integrates with the `BinaryStream` architecture. This system manages ELF binary data through a custom `DataHandlerStream`.

### DataHandlerStream Implementation

```mermaid
classDiagram
    class DataHandlerStream {
        -std::vector~uint8_t~& data_
        +DataHandlerStream(vector~uint8_t~& ref)
        +uint64_t size()
        +read_at(offset, size, va)
    }
    
    class Handler {
        -std::vector~uint8_t~ data_
        -std::vector~unique_ptr~Node~~ nodes_
        +from_stream(unique_ptr~BinaryStream~)
        +make_hole(offset, size)
        +reserve(offset, size)
    }
    
    BinaryStream <|-- DataHandlerStream
    Handler --> DataHandlerStream : creates
```

The `Handler::from_stream()` method converts different stream types into a unified representation for ELF manipulation:
- `VectorStream`: Moves content via `move_content()` `[src/ELF/DataHandler/Handler.cpp:60]()`.
- `SpanStream`: Copies content `[src/ELF/DataHandler/Handler.cpp:69]()`.
- `FileStream`: Copies content `[src/ELF/DataHandler/Handler.cpp:74]()`.
- `MemoryStream`: Copies from raw pointer `[src/ELF/DataHandler/Handler.cpp:84]()`.

Sources: `[src/ELF/DataHandler/Handler.cpp:32-90]()`, `[src/ELF/DataHandler/Handler.hpp:27-87]()`

## Format Detection and Dispatch

Format detection occurs through utility functions that check for magic numbers at the start of the stream.

### Format Dispatch Logic

The `Parser::parse` implementation follows a specific dispatch order:

1.  **OAT**: `OAT::is_oat()` `[src/Abstract/Parser.cpp:59]()`
2.  **ELF**: `ELF::is_elf()` `[src/Abstract/Parser.cpp:65]()`
3.  **PE**: `PE::is_pe()` `[src/Abstract/Parser.cpp:72]()`
4.  **Mach-O**: `MachO::is_macho()` `[src/Abstract/Parser.cpp:78]()`

For Mach-O, the system uses `is_macho` `[src/MachO/utils.cpp:49]()` which checks for various magic constants including `MAGIC_64`, `CIGAM_FAT`, and `NEURAL_MODEL` `[src/MachO/utils.cpp:84-90]()`.

Sources: `[src/Abstract/Parser.cpp:56-90]()`, `[src/MachO/utils.cpp:49-91]()`

## Performance and Safety

### Memory Limits
The system implements safety limits to prevent excessive memory allocation during stream operations or ELF data handling.
- `MemoryStream` default max size: 6 GB `[src/BinaryStream/MemoryStream.cpp:22]()`.
- `Handler::reserve` max memory: 6 GB `[src/ELF/DataHandler/Handler.cpp:170]()`.

### Bounds Checking
All `peek_data` and `read_data` operations perform explicit bounds checking against `this->size()` to prevent overflows and out-of-bounds reads `[include/LIEF/BinaryStream/BinaryStream.hpp:99-107]()`.

### Endianness Support
The system uses `endian_swap_` `[include/LIEF/BinaryStream/BinaryStream.hpp:520]()` and utility functions like `swap_endian` `[include/LIEF/BinaryStream/BinaryStream.hpp:238]()` to ensure correct parsing across different architectures.

Sources: `[src/BinaryStream/MemoryStream.cpp:22]()`, `[src/ELF/DataHandler/Handler.cpp:169-182]()`, `[include/LIEF/BinaryStream/BinaryStream.hpp:92-126]()`

---

# Page: Binary Modification & Writing

# Binary Modification & Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/Abstract/pyBinary.cpp](api/python/src/Abstract/pyBinary.cpp)
- [api/python/src/PE/objects/resources/pyResourceNode.cpp](api/python/src/PE/objects/resources/pyResourceNode.cpp)
- [api/python/src/nanobind/extra/random_access_iterator.hpp](api/python/src/nanobind/extra/random_access_iterator.hpp)
- [api/python/src/pyIterator.hpp](api/python/src/pyIterator.hpp)
- [api/rust/crates/lief-ffi/src/generic/binary.rs](api/rust/crates/lief-ffi/src/generic/binary.rs)
- [api/rust/crates/lief/src/generic.rs](api/rust/crates/lief/src/generic.rs)
- [api/rust/include/LIEF/rust/Abstract/Binary.hpp](api/rust/include/LIEF/rust/Abstract/Binary.hpp)
- [include/LIEF/Abstract/Section.hpp](include/LIEF/Abstract/Section.hpp)
- [include/LIEF/PE/signature/Signature.hpp](include/LIEF/PE/signature/Signature.hpp)
- [include/LIEF/PE/signature/x509.hpp](include/LIEF/PE/signature/x509.hpp)
- [include/LIEF/Visitor.hpp](include/LIEF/Visitor.hpp)
- [include/LIEF/iostream.hpp](include/LIEF/iostream.hpp)
- [include/LIEF/iterators.hpp](include/LIEF/iterators.hpp)
- [src/Abstract/Section.cpp](src/Abstract/Section.cpp)
- [src/Abstract/json_api.cpp](src/Abstract/json_api.cpp)
- [src/ELF/json_api.cpp](src/ELF/json_api.cpp)
- [src/PE/signature/RsaInfo.cpp](src/PE/signature/RsaInfo.cpp)
- [src/PE/signature/Signature.cpp](src/PE/signature/Signature.cpp)
- [src/PE/signature/x509.cpp](src/PE/signature/x509.cpp)
- [src/Visitor.cpp](src/Visitor.cpp)
- [src/iostream.cpp](src/iostream.cpp)
- [src/json_api.cpp](src/json_api.cpp)
- [src/visitors/hash.cpp](src/visitors/hash.cpp)
- [tests/abstract/test_abstract.py](tests/abstract/test_abstract.py)
- [tests/unittests/test_iostream.cpp](tests/unittests/test_iostream.cpp)

</details>



This page covers LIEF's core architecture for modifying parsed binary files in memory and writing them back to disk or memory buffers. It focuses on the universal modification interface, the `vector_iostream` writing mechanism, and the structural patterns (Visitor and JSON) used for binary manipulation and serialization.

## Overview

LIEF's modification system operates on the principle of maintaining an in-memory object representation of binary files. Once a binary is parsed into a format-specific class (e.g., `LIEF::ELF::Binary`), it can be modified through high-level APIs. These modifications are then committed to a new binary file or buffer through a reconstruction process called the **Builder**.

## In-Memory Binary Representation

The abstract `LIEF::Binary` class serves as the common interface for all supported formats. It provides high-level abstractions for sections, symbols, and entry points.

### Binary Object Hierarchy

The following diagram shows the relationship between the abstract base and format-specific implementations.

```mermaid
graph TB
    subgraph "Core Abstractions"
        Object["LIEF::Object"]
        AbstractBinary["LIEF::Binary<br/>(Abstract Base)"]
    end

    subgraph "Format Implementations"
        ELFBinary["LIEF::ELF::Binary"]
        PEBinary["LIEF::PE::Binary"] 
        MachOBinary["LIEF::MachO::Binary"]
        OATBinary["LIEF::OAT::Binary"]
    end
    
    Object --> AbstractBinary
    AbstractBinary --> ELFBinary
    AbstractBinary --> PEBinary
    AbstractBinary --> MachOBinary
    AbstractBinary --> OATBinary
    
    subgraph "Modification Components"
        Section["LIEF::Section"]
        Symbol["LIEF::Symbol"]
        Header["LIEF::Header"]
        Function["LIEF::Function"]
    end

    AbstractBinary --> Section
    AbstractBinary --> Symbol
    AbstractBinary --> Header
    AbstractBinary --> Function
```
Sources: [include/LIEF/Visitor.hpp:29-35](), [include/LIEF/Visitor.hpp:101-182](), [api/python/src/Abstract/pyBinary.cpp:76-81]()

### Abstract Modification APIs
LIEF provides several methods to query and modify the binary regardless of the underlying format:
*   **Content Patching**: `patch_address` allows raw byte manipulations at specific virtual addresses [api/python/src/Abstract/pyBinary.cpp:193-200]().
*   **Search Operations**: The `Section` class implements `search` and `search_all` for finding byte patterns, integers, or strings within binary data [src/Abstract/Section.cpp:34-86]().
*   **Entropy Calculation**: `Section::entropy()` provides a measure of data randomness, often used to detect packed or encrypted sections [src/Abstract/Section.cpp:112-130]().
*   **Virtual Address Translation**: `offset_to_virtual_address` translates file offsets to memory addresses [tests/abstract/test_abstract.py:81-87]().

Sources: [src/Abstract/Section.cpp:34-130](), [api/python/src/Abstract/pyBinary.cpp:193-200]()

## The Visitor Pattern

LIEF extensively uses the **Visitor Pattern** to implement operations that need to traverse the complex binary structure without modifying the classes themselves. This is the primary mechanism for serialization (JSON), hashing, and deep-inspection tasks like signature verification.

### Visitor Implementation

The `LIEF::Visitor` class defines virtual `visit` methods for every major component in the library, from high-level `Binary` objects to specific PE `Signature` attributes [include/LIEF/Visitor.hpp:212-245]().

```mermaid
graph LR
    Visitor["LIEF::Visitor"]
    
    subgraph "Visit Methods"
        vAbstract["visit(const Binary&)<br/>visit(const Section&)"]
        vELF["visit(const ELF::Binary&)<br/>visit(const ELF::Segment&)"]
        vPE["visit(const PE::Binary&)<br/>visit(const PE::Signature&)<br/>visit(const PE::x509&)"]
        vMachO["visit(const MachO::Binary&)<br/>visit(const MachO::LoadCommand&)"]
    end

    Visitor --> vAbstract
    Visitor --> vELF
    Visitor --> vPE
    Visitor --> vMachO

    Acceptor["LIEF::Object::accept(Visitor&)"]
    Acceptor -.-> Visitor
```
Sources: [include/LIEF/Visitor.hpp:212-245](), [src/Abstract/Section.cpp:133-135](), [src/PE/signature/x509.cpp:31-39]()

### JSON Serialization
One of the most common uses of the Visitor pattern in LIEF is the JSON API. It converts the in-memory binary representation into a JSON object.
*   **Implementation**: Each component's `accept` method calls the corresponding `visit` method on a JSON-specialized visitor, which then populates a `nlohmann::json` object [src/json_api.cpp:1-20]().
*   **Format Coverage**: Specialized JSON visitors exist for ELF, PE, and Mach-O structures [src/ELF/json_api.cpp:1-10](), [src/Abstract/json_api.cpp:1-15]().

## Stream-Based Writing System

The `vector_iostream` class is LIEF's internal engine for binary reconstruction. Unlike standard C++ streams, it is optimized for binary data manipulation, supporting endianness swaps and ULEB128/SLEB128 encoding.

### vector_iostream Capabilities

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Endianness** | `set_endian_swap(bool)` and template `write<T>` with `swap_endian` | [include/LIEF/iostream.hpp:110-131]() |
| **LEB128** | `write_uleb128` and `write_sleb128` | [src/iostream.cpp:78-114]() |
| **Alignment** | `align(size_t alignment, uint8_t fill)` | [src/iostream.cpp:167-177]() |
| **Fixups** | `record_fixup` and `apply_fixup` for deferred writes | [include/LIEF/iostream.hpp:240-265]() |
| **Relocations** | `reloc(uint64_t offset, T shift, RELOC_OP op)` | [include/LIEF/iostream.hpp:225-238]() |

### Data Flow: Object to Binary

The following diagram illustrates how `vector_iostream` (system name: `LIEF::vector_iostream`) bridges the gap between high-level objects and raw byte buffers.

```mermaid
graph TD
    Object["PE::Signature / ELF::Header"]
    WStream["LIEF::vector_iostream"]
    RawVec["std::vector&lt;uint8_t&gt; (raw_)"]

    Object -- "write(data)" --> WStream
    WStream -- "write_uleb128()" --> RawVec
    WStream -- "align()" --> RawVec
    WStream -- "apply_fixup()" --> RawVec
    
    Result["Final Reconstructed Binary"]
    RawVec --> Result
```
Sources: [include/LIEF/iostream.hpp:34-48](), [src/iostream.cpp:57-76](), [src/iostream.cpp:167-177]()

## Iterator System

LIEF uses a custom `ref_iterator` and `const_ref_iterator` system to provide access to internal collections (like sections or symbols) while maintaining encapsulation. These iterators are designed to work seamlessly with C++ range-based loops and are often wrapped for Python/Rust bindings.

*   **Ref Iterator**: Provides references to the underlying objects stored in containers, handling the boilerplate of pointer dereferencing [include/LIEF/iterators.hpp:47-62]().
*   **Language Bindings**: The `pybinary` class in Python exposes these as `it_sections`, `it_symbols`, and `it_relocations` [api/python/src/Abstract/pyBinary.cpp:83-85]().
*   **Rust FFI**: The `AbstractBinary` class in the Rust FFI uses `ContainerIterator` and `ForwardIterator` to expose LIEF collections to the Rust `lief` crate [api/rust/include/LIEF/rust/Abstract/Binary.hpp:31-66]().

Sources: [include/LIEF/iterators.hpp:47-62](), [api/python/src/Abstract/pyBinary.cpp:83-85](), [api/rust/include/LIEF/rust/Abstract/Binary.hpp:31-66]()

---

# Page: Error Handling & Logging

# Error Handling & Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/lief/logging.pyi](api/python/lief/logging.pyi)
- [api/python/src/PE/objects/pyDelayImportEntry.cpp](api/python/src/PE/objects/pyDelayImportEntry.cpp)
- [api/python/src/PE/objects/pyExportEntry.cpp](api/python/src/PE/objects/pyExportEntry.cpp)
- [api/python/src/PE/objects/pyImportEntry.cpp](api/python/src/PE/objects/pyImportEntry.cpp)
- [api/python/src/platforms/pyPlatform.cpp](api/python/src/platforms/pyPlatform.cpp)
- [api/python/src/pyErr.cpp](api/python/src/pyErr.cpp)
- [api/python/src/pyIOStream.cpp](api/python/src/pyIOStream.cpp)
- [api/python/src/pyLIEF.cpp](api/python/src/pyLIEF.cpp)
- [api/python/src/spdlog/sinks/python_sink.h](api/python/src/spdlog/sinks/python_sink.h)
- [api/rust/crates/lief/src/error.rs](api/rust/crates/lief/src/error.rs)
- [api/rust/include/LIEF/rust/PE/ImportEntry.hpp](api/rust/include/LIEF/rust/PE/ImportEntry.hpp)
- [include/LIEF/PE/ExportEntry.hpp](include/LIEF/PE/ExportEntry.hpp)
- [include/LIEF/PE/ImportEntry.hpp](include/LIEF/PE/ImportEntry.hpp)
- [include/LIEF/PE/RichHeader.hpp](include/LIEF/PE/RichHeader.hpp)
- [include/LIEF/errors.hpp](include/LIEF/errors.hpp)
- [include/LIEF/logging.hpp](include/LIEF/logging.hpp)
- [include/LIEF/platforms.hpp](include/LIEF/platforms.hpp)
- [src/MachO/Binary.tcc](src/MachO/Binary.tcc)
- [src/PE/ExportEntry.cpp](src/PE/ExportEntry.cpp)
- [src/PE/ImportEntry.cpp](src/PE/ImportEntry.cpp)
- [src/PE/RichHeader.cpp](src/PE/RichHeader.cpp)
- [src/errors.cpp](src/errors.cpp)
- [src/internal_utils.cpp](src/internal_utils.cpp)
- [src/internal_utils.hpp](src/internal_utils.hpp)
- [src/logging.cpp](src/logging.cpp)
- [src/logging.hpp](src/logging.hpp)
- [tests/api/test_logging.py](tests/api/test_logging.py)
- [tests/macho/test_dyld.py](tests/macho/test_dyld.py)
- [tests/pe/test_debug.py](tests/pe/test_debug.py)
- [tests/pe/test_forward_information.py](tests/pe/test_forward_information.py)
- [tests/pe/test_ordinals.py](tests/pe/test_ordinals.py)
- [tests/unittests/test_macho.cpp](tests/unittests/test_macho.cpp)

</details>



LIEF employs a robust error handling strategy based on modern C++ patterns to ensure reliability across its multi-language bindings. The core library avoids C++ exceptions, opting instead for value-based error reporting using `tl::expected`. Complementing this is a flexible logging system built on `spdlog` that supports platform-specific sinks and hierarchical log levels.

## Error Handling Strategy

LIEF utilizes a "result" pattern for functions that can fail. This approach forces the caller to acknowledge potential errors and provides a type-safe way to return either a valid object or an error code.

### The `result<T>` and `ok_error_t` Types

The primary mechanism for error reporting is the `LIEF::result<T>` template, which inherits from `tl::expected<T, lief_errors>` [include/LIEF/errors.hpp:79-85]().

*   **`result<T>`**: Used when a function returns a value of type `T`. It contains either the value or a `lief_errors` enum [include/LIEF/errors.hpp:79-85]().
*   **`ok_error_t`**: A specialized alias for `result<ok_t>`, used for functions that would traditionally return `void` but might fail [include/LIEF/errors.hpp:119-122]().
*   **`lief_errors`**: A centralized enum defining error codes such as `read_error`, `not_supported`, and `parsing_error` [include/LIEF/errors.hpp:24-50]().

### Error Propagation Flow

The following diagram illustrates how an error originates in the core C++ logic and propagates through the system.

**Error Propagation Architecture**
```mermaid
graph TD
    subgraph "Core C++ Space [LIEF::result]"
        A["Parser Logic"] -- "failure" --> B["make_error_code(lief_errors)"]
        B --> C["result[T] (Error State)"]
    end

    subgraph "Logic Flow [tl::expected]"
        C -- "has_value()" --> D{"Check Success"}
        D -- "False" --> E["get_error()"]
        D -- "True" --> F["value()"]
    end

    subgraph "Language Bindings [FFI Space]"
        E -- "nanobind (pyErr.cpp)" --> G["Python: lief.lief_errors Exception"]
        E -- "cxx (error.rs)" --> H["Rust: LiefError Enum"]
    end

    style C stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [include/LIEF/errors.hpp:55-122](), [api/python/src/pyErr.cpp:1-20](), [api/rust/crates/lief/src/error.rs:1-10]()

### Key Error Handling Functions

| Entity | Role | Location |
| :--- | :--- | :--- |
| `lief_errors` | Enum defining all library error codes. | [include/LIEF/errors.hpp:24-50]() |
| `make_error_code` | Wraps a `lief_errors` into a `tl::unexpected`. | [include/LIEF/errors.hpp:55-57]() |
| `get_error` | Extracts the error code from a `result<T>`. | [include/LIEF/errors.hpp:89-91]() |
| `ok()` | Returns a success signal for `ok_error_t`. | [include/LIEF/errors.hpp:103-105]() |

**Sources:** [include/LIEF/errors.hpp:24-122]()

---

## Logging System

LIEF's logging infrastructure is built on top of `spdlog`. It provides a global `Logger` singleton and several macros for internal use.

### Architecture and Sinks

The system detects the host platform at compile time and runtime to select the most appropriate output "sink" [src/logging.cpp:58-68]().

*   **Android**: Uses `spdlog::android_logger_mt` to pipe logs to `logcat` [src/logging.cpp:60-63]().
*   **iOS**: Redirects logs to a basic file sink [src/logging.cpp:64-65]().
*   **Desktop (Linux/Windows/macOS)**: Uses `spdlog::stderr_color_mt` for colored console output [src/logging.cpp:67]().
*   **Python**: A custom `python_base_sink` redirects `spdlog` messages to `PySys_WriteStderr`, ensuring LIEF logs appear in Python's standard error stream [api/python/src/spdlog/sinks/python_sink.h:18-57]().

**Logging Component Mapping**
```mermaid
classDiagram
    class Logger {
        +instance(name) Logger$
        +set_level(Level)
        +set_log_path(string)
        +sink() spdlog::logger
        -sink_ shared_ptr~spdlog_logger~
    }

    class Scoped {
        +Scoped(Level)
        +~Scoped()
    }

    class Sinks {
        <<interface>>
        stderr_color_mt
        android_logger_mt
        python_base_sink
    }

    Logger --> Sinks : "wraps via sink_"
    Scoped ..> Logger : "modifies via set_level"
    python_base_sink ..> PySys_WriteStderr : "calls"
```
**Sources:** [src/logging.hpp:64-155](), [src/logging.cpp:49-74](), [api/python/src/spdlog/sinks/python_sink.h:11-74]()

### Internal Macros

Developers working on the C++ codebase use the following macros for logging:

*   `LIEF_DEBUG(...)`, `LIEF_INFO(...)`, `LIEF_WARN(...)`, `LIEF_ERR(...)`: Standard logging macros that call the `Logger` instance [src/logging.hpp:30-34]().
*   `CHECK(X, ...)`: Logs an error if condition `X` is false [src/logging.hpp:36-41]().
*   `CHECK_FATAL(X, ...)`: Logs an error and calls `std::abort()` if condition `X` is true [src/logging.hpp:44-50]().

### Log Levels

LIEF uses a hierarchical logging level system defined in the `Level` enum [include/LIEF/logging.hpp:39-48](). Setting a level enables that level and all levels with higher severity.

| Level | Severity | Purpose |
| :--- | :--- | :--- |
| `Off` | 0 | Disable all logging. |
| `Trace` | 1 | Extremely verbose internal tracing. |
| `Debug` | 2 | Information useful for LIEF developers. |
| `Info` | 3 | General information about parsing steps. |
| `Warn` | 4 | (Default) Non-fatal issues or format inconsistencies. |
| `Err` | 5 | Fatal errors during parsing or building. |
| `Critical` | 6 | System-level failures. |

**Sources:** [include/LIEF/logging.hpp:39-48](), [src/logging.cpp:76-89]()

---

## Language Bindings Integration

### Python Logging

The Python API provides a `lief.logging` submodule that mirrors the C++ interface [api/python/lief/logging.pyi:1-56]().

When the Python module is initialized, it replaces the default LIEF sink with `python_stderr_sink_mt` via `init_python_sink()` [api/python/src/pyLIEF.cpp:108-111](). This allows Python users to capture LIEF logs using standard Python redirection or `pytest`'s `capsys` [tests/api/test_logging.py:22-28]().

### Scoped Logging

Both C++ and Python support "Scoped" logging, which changes the log level for the duration of a block [include/LIEF/logging.hpp:233-242]().

**Python Usage Example:**
```python
import lief
with lief.logging.level_scope(lief.logging.Level.Debug):
    # LIEF will output debug logs only within this block
    binary = lief.parse("my_file.elf")
```
**Sources:** [api/python/src/pyLIEF.cpp:144-175](), [tests/api/test_logging.py:31-40]()

### Platform Detection

LIEF uses a `current_platform()` constexpr function to handle platform-specific logging logic at compile time [src/logging.cpp:59-64](). This detects `PLAT_ANDROID`, `PLAT_LINUX`, `PLAT_WINDOWS`, `PLAT_IOS`, and `PLAT_OSX` [include/LIEF/platforms.hpp:26-33]().

**Sources:** [include/LIEF/platforms.hpp:26-52](), [src/logging.cpp:55-68]()

---

# Page: ELF Format Support

# ELF Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/ELF/enums.cpp](api/python/src/ELF/enums.cpp)
- [api/python/src/ELF/objects/pyBuilder.cpp](api/python/src/ELF/objects/pyBuilder.cpp)
- [include/LIEF/ELF/Binary.hpp](include/LIEF/ELF/Binary.hpp)
- [include/LIEF/ELF/Builder.hpp](include/LIEF/ELF/Builder.hpp)
- [include/LIEF/ELF/EnumToString.hpp](include/LIEF/ELF/EnumToString.hpp)
- [include/LIEF/ELF/Parser.hpp](include/LIEF/ELF/Parser.hpp)
- [include/LIEF/ELF/Relocation.hpp](include/LIEF/ELF/Relocation.hpp)
- [include/LIEF/ELF/enums.hpp](include/LIEF/ELF/enums.hpp)
- [include/LIEF/ELF/enums.inc](include/LIEF/ELF/enums.inc)
- [src/ELF/Binary.cpp](src/ELF/Binary.cpp)
- [src/ELF/Binary.tcc](src/ELF/Binary.tcc)
- [src/ELF/Builder.cpp](src/ELF/Builder.cpp)
- [src/ELF/Builder.tcc](src/ELF/Builder.tcc)
- [src/ELF/EnumToString.cpp](src/ELF/EnumToString.cpp)
- [src/ELF/ExeLayout.hpp](src/ELF/ExeLayout.hpp)
- [src/ELF/Parser.cpp](src/ELF/Parser.cpp)
- [src/ELF/Parser.tcc](src/ELF/Parser.tcc)
- [src/ELF/Relocation.cpp](src/ELF/Relocation.cpp)
- [tests/elf/test_builder.py](tests/elf/test_builder.py)
- [tests/elf/test_dynamic.py](tests/elf/test_dynamic.py)
- [tests/elf/test_parser.py](tests/elf/test_parser.py)

</details>



This document covers LIEF's comprehensive support for the ELF (Executable and Linkable Format) binary format, including parsing, in-memory representation, modification capabilities, and binary reconstruction. ELF support in LIEF handles executables, shared libraries, object files, and core dumps across multiple architectures.

For information about the universal binary parsing interface, see [Binary Parsing System](#2.1). For details about binary modification and reconstruction, see [Binary Modification & Writing](#2.2).

## ELF Architecture Overview

LIEF's ELF support is built around a layered architecture that separates parsing, in-memory representation, and binary reconstruction into distinct but coordinated components.

```mermaid
graph TB
    subgraph "ELF Input Processing"
        ElfFiles["ELF Files<br/>Executables, Libraries<br/>Object Files, Core Dumps"]
        ParserConfig["ParserConfig<br/>DYNSYM_COUNT options<br/>Parse control flags"]
        ParseFunc["lief::ELF::Parser::parse()"]
    end
    
    subgraph "Core ELF Representation"
        Binary["ELF::Binary<br/>Main container class<br/>Header, sections, segments"]
        Header["ELF::Header<br/>FILE_TYPE, CLASS<br/>Architecture metadata"]
        Sections["ELF::Section<br/>Code, data, symbols<br/>String tables"]
        Segments["ELF::Segment<br/>PT_LOAD, PT_DYNAMIC<br/>Memory layout"]
    end
    
    subgraph "ELF Components"
        Symbols["ELF::Symbol<br/>Dynamic symbols<br/>Static symbols"]
        Relocations["ELF::Relocation<br/>Dynamic, PLT/GOT<br/>Object relocations"]
        DynamicEntries["ELF::DynamicEntry<br/>DT_NEEDED, DT_RPATH<br/>Runtime linking info"]
        Notes["ELF::Note<br/>Build info, properties<br/>GNU extensions"]
    end
    
    subgraph "ELF Building System"
        Builder["ELF::Builder<br/>Binary reconstruction<br/>Layout management"]
        ExeLayout["ExeLayout<br/>Executable/library layout<br/>Dynamic symbol sorting"]
        ObjectLayout["ObjectFileLayout<br/>Object file layout<br/>Section relocations"]
        BuilderConfig["Builder::config_t<br/>Feature toggles<br/>Relocation strategy"]
    end
    
    ElfFiles --> ParseFunc
    ParserConfig --> ParseFunc
    ParseFunc --> Binary
    
    Binary --> Header
    Binary --> Sections
    Binary --> Segments
    Binary --> Symbols
    Binary --> Relocations
    Binary --> DynamicEntries
    Binary --> Notes
    
    Binary --> Builder
    BuilderConfig --> Builder
    Builder --> ExeLayout
    Builder --> ObjectLayout
    
    Builder --> ElfFiles
```

Sources: [src/ELF/Binary.cpp:77-80](), [include/LIEF/ELF/Binary.hpp:59-64](), [include/LIEF/ELF/Parser.hpp:70-93](), [include/LIEF/ELF/Builder.hpp:48-81]()

## ELF Binary Class Architecture

The `ELF::Binary` class serves as the central representation for all ELF file types, providing unified access to ELF structures while maintaining format-specific details. It inherits from the abstract `LIEF::Binary` base class.

```mermaid
graph LR
    subgraph "Binary Class Hierarchy"
        LiefBinary["LIEF::Binary<br/>Abstract base class"]
        ElfBinary["ELF::Binary<br/>ELF-specific implementation"]
    end
    
    subgraph "Core Data Members"
        Header_["header_<br/>ELF::Header<br/>File metadata"]
        Type_["type_<br/>Header::CLASS<br/>ELF32/ELF64"]
        Sections_["sections_<br/>vector&lt;unique_ptr&lt;Section&gt;&gt;<br/>Section table"]
        Segments_["segments_<br/>vector&lt;unique_ptr&lt;Segment&gt;&gt;<br/>Program header table"]
    end
    
    subgraph "Symbol Management"
        DynSymbols["dynamic_symbols_<br/>Dynamic symbol table<br/>.dynsym section"]
        SymtabSymbols["symtab_symbols_<br/>Static symbol table<br/>.symtab section"]
        SymbolVersioning["Symbol versioning<br/>SymbolVersion tables<br/>GNU extensions"]
    end
    
    subgraph "Dynamic Linking"
        DynamicEntries_["dynamic_entries_<br/>vector&lt;unique_ptr&lt;DynamicEntry&gt;&gt;<br/>PT_DYNAMIC content"]
        Relocations_["relocations_<br/>vector&lt;unique_ptr&lt;Relocation&gt;&gt;<br/>All relocation types"]
        Hashing["Hash tables<br/>GnuHash, SysvHash<br/>Symbol lookup optimization"]
    end
    
    LiefBinary --> ElfBinary
    ElfBinary --> Header_
    ElfBinary --> Type_
    ElfBinary --> Sections_
    ElfBinary --> Segments_
    ElfBinary --> DynSymbols
    ElfBinary --> SymtabSymbols
    ElfBinary --> SymbolVersioning
    ElfBinary --> DynamicEntries_
    ElfBinary --> Relocations_
    ElfBinary --> Hashing
```

Sources: [include/LIEF/ELF/Binary.hpp:59-181](), [src/ELF/Binary.cpp:77-130](), [src/ELF/Binary.cpp:154-173]()

## Parser Configuration and Processing

The ELF parser handles the complexity of 32-bit vs 64-bit formats and different endianness. It provides configurable strategies to handle symbol counting, which is critical for parsing malformed or "sectionless" binaries.

The `Parser` uses a template-based approach (`Parser.tcc`) to process `Elf32` and `Elf64` structures generically. It also includes logic to determine endianness by peeking at the `e_machine` field if the identity header is ambiguous.

| Configuration Option | Purpose |
|---------------------|---------|
| `parse_relocations` | Parse relocation entries |
| `parse_dyn_symbols` | Parse dynamic symbol table |
| `parse_symtab_symbols` | Parse static symbol table |
| `parse_symbol_versions` | Parse GNU symbol versioning |
| `parse_notes` | Parse note sections/segments |
| `count_mtd` | `DYNSYM_COUNT` strategy (HASH, SECTION, RELOCATIONS) |

Sources: [src/ELF/Parser.cpp:203-214](), [src/ELF/Parser.tcc:57-185](), [include/LIEF/ELF/Parser.hpp:135-158](), [tests/elf/test_parser.py:6-17]()

## ELF Building and Reconstruction

The `ELF::Builder` class takes an `ELF::Binary` object and reconstructs a valid file. This process is complex as it requires recalculating offsets, updating headers, and potentially relocating sections if their size has changed.

### Builder Configuration Matrix

| Component | Configuration Flag | Purpose |
|-----------|-------------------|---------|
| Hash Tables | `dt_hash`, `gnu_hash` | Rebuild DT_HASH and DT_GNU_HASH |
| Dynamic Section | `dynamic_section` | Rebuild PT_DYNAMIC segment |
| Symbol Tables | `symtab`, `static_symtab` | Rebuild symbol tables |
| Relocations | `rela`, `jmprel`, `relr` | Rebuild relocation sections |
| Special | `force_relocate` | Force relocation of all structures |

### Layout Management System

The builder delegates specific layout logic to specialized classes:
- **ExeLayout**: Handles executables and shared libraries, focusing on segment alignment and dynamic symbol sorting.
- **ObjectFileLayout**: Handles relocatable (`.o`) files where section order and section-relative relocations are primary.

```mermaid
graph TB
    subgraph "Builder Core"
        BuilderClass["ELF::Builder<br/>Template dispatch<br/>Layout coordination"]
        ConfigT["Builder::config_t<br/>Feature flags<br/>Build options"]
    end
    
    subgraph "Layout Types"
        ExeLayoutClass["ExeLayout<br/>Executables/libraries<br/>Dynamic symbol sorting"]
        ObjLayoutClass["ObjectFileLayout<br/>Object files<br/>Section-based layout"]
        BaseLayout["Layout<br/>Common functionality"]
    end
    
    BuilderClass --> ConfigT
    BuilderClass --> ExeLayoutClass
    BuilderClass --> ObjLayoutClass
    ExeLayoutClass --> BaseLayout
    ObjLayoutClass --> BaseLayout
```

Sources: [include/LIEF/ELF/Builder.hpp:55-81](), [src/ELF/Builder.tcc:62-130](), [src/ELF/Builder.tcc:135-160]()

## Architecture and File Type Support

LIEF supports a wide range of architectures (x86, ARM, MIPS, PowerPC, RISC-V, etc.) and handles the specific flags and relocations for each.

| File Type | Header Constant | Build Path |
|-----------|----------------|------------|
| Executables | `Header::FILE_TYPE::EXEC` | `build_exe_lib<ELF_T>()` |
| Shared Libraries | `Header::FILE_TYPE::DYN` | `build_exe_lib<ELF_T>()` |
| Object Files | `Header::FILE_TYPE::REL` | `build_relocatable<ELF_T>()` |
| Core Dumps | `Header::FILE_TYPE::CORE` | `build_exe_lib<ELF_T>()` |

Sources: [src/ELF/EnumToString.cpp:22-122](), [src/ELF/Builder.tcc:99-130](), [src/ELF/Binary.tcc:73-233]()

## Child Pages

For more detailed technical information, see the following child pages:

- [ELF Binary Representation](#3.1) — Detailed view of the `ELF::Binary` class, the three-stage lifecycle (parse/modify/build), and the difference between `ExeLayout` and `ObjectFileLayout`.
- [ELF Parser Implementation](#3.2) — Deep dive into `Parser.tcc`, symbol counting strategies, and how LIEF handles malformed binaries.
- [ELF Structures & Components](#3.3) — Technical details on Segments, Sections, Relocations, Symbol Versioning (VERNEED/VERDEF), and ELF Notes (including core dump analysis).

---

# Page: ELF Binary Representation

# ELF Binary Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/ELF/objects/pyBuilder.cpp](api/python/src/ELF/objects/pyBuilder.cpp)
- [api/python/src/ELF/objects/pySection.cpp](api/python/src/ELF/objects/pySection.cpp)
- [api/python/src/ELF/objects/pySegment.cpp](api/python/src/ELF/objects/pySegment.cpp)
- [include/LIEF/ELF/Binary.hpp](include/LIEF/ELF/Binary.hpp)
- [include/LIEF/ELF/Builder.hpp](include/LIEF/ELF/Builder.hpp)
- [include/LIEF/ELF/Section.hpp](include/LIEF/ELF/Section.hpp)
- [include/LIEF/ELF/Segment.hpp](include/LIEF/ELF/Segment.hpp)
- [src/ELF/Binary.cpp](src/ELF/Binary.cpp)
- [src/ELF/Binary.tcc](src/ELF/Binary.tcc)
- [src/ELF/Builder.cpp](src/ELF/Builder.cpp)
- [src/ELF/Builder.tcc](src/ELF/Builder.tcc)
- [src/ELF/ExeLayout.hpp](src/ELF/ExeLayout.hpp)
- [src/ELF/Section.cpp](src/ELF/Section.cpp)
- [src/ELF/Segment.cpp](src/ELF/Segment.cpp)
- [src/ELF/elf_utils.cpp](src/ELF/elf_utils.cpp)
- [src/ELF/layout_check.cpp](src/ELF/layout_check.cpp)
- [src/paging.cpp](src/paging.cpp)
- [src/paging.hpp](src/paging.hpp)
- [tests/elf/test_add_content.py](tests/elf/test_add_content.py)
- [tests/elf/test_add_section.py](tests/elf/test_add_section.py)
- [tests/elf/test_add_segment.py](tests/elf/test_add_segment.py)
- [tests/elf/test_android_packed_relocations.py](tests/elf/test_android_packed_relocations.py)
- [tests/elf/test_bin2lib.py](tests/elf/test_bin2lib.py)
- [tests/elf/test_bss.py](tests/elf/test_bss.py)
- [tests/elf/test_builder.py](tests/elf/test_builder.py)
- [tests/elf/test_change_interpreter.py](tests/elf/test_change_interpreter.py)
- [tests/elf/test_check_layout.py](tests/elf/test_check_layout.py)
- [tests/elf/test_dynamic.py](tests/elf/test_dynamic.py)
- [tests/elf/test_hash.py](tests/elf/test_hash.py)
- [tests/elf/test_replace_segment.py](tests/elf/test_replace_segment.py)
- [tests/elf/test_static.py](tests/elf/test_static.py)
- [tests/pe/test_delay_imports.py](tests/pe/test_delay_imports.py)
- [tests/vdex/test_vdex06.py](tests/vdex/test_vdex06.py)
- [tests/vdex/test_vdex10.py](tests/vdex/test_vdex10.py)

</details>



## Purpose and Scope

This document covers LIEF's in-memory representation of ELF (Executable and Linkable Format) binaries through the `ELF::Binary` class. This class provides a comprehensive abstraction for reading, analyzing, and modifying ELF binaries in memory, supporting both ELF32 and ELF64 formats across multiple architectures.

The ELF implementation follows a three-stage lifecycle:
1.  **Parse**: Transforming raw bytes into the `ELF::Binary` object graph using `ELF::Parser`.
2.  **Modify**: Using the `ELF::Binary` API to add, remove, or change structures (sections, symbols, dynamic entries).
3.  **Build**: Reconstructing a valid ELF file using `ELF::Builder`, which manages complex layout tasks like segment relocation and table regeneration.

## Core Binary Class Architecture

The `ELF::Binary` class serves as the central abstraction for ELF binaries in LIEF, inheriting from the abstract `LIEF::Binary` base class and providing ELF-specific functionality. It acts as a container for all ELF structures and manages the high-level logic for binary manipulation.

### Class Hierarchy and Key Relationships

The following diagram bridges the natural language concepts of an ELF file to the specific code entities in LIEF.

**LIEF ELF Entity Mapping**

```mermaid
graph TB
    LIEF_Binary["LIEF::Binary<br/>(Abstract Base)"]
    ELF_Binary["LIEF::ELF::Binary<br/>(src/ELF/Binary.cpp)"]
    
    subgraph "Core Components"
        Header["Header<br/>(LIEF::ELF::Header)"]
        Sections["sections_<br/>(std::vector<unique_ptr<Section>>)"]
        Segments["segments_<br/>(std::vector<unique_ptr<Segment>>)"]
        DynEntries["dynamic_entries_<br/>(std::vector<unique_ptr<DynamicEntry>>)"]
        Symbols["dynamic_symbols_<br/>symtab_symbols_"]
        Relocations["relocations_<br/>(std::vector<unique_ptr<Relocation>>)"]
        Notes["notes_<br/>(std::vector<unique_ptr<Note>>)"]
    end
    
    subgraph "Internal Management"
        DataHandler["DataHandler::Handler<br/>(ELF/DataHandler/Handler.hpp)"]
        SizingInfo["sizing_info_t<br/>(ELF/SizingInfo.hpp)"]
        Builder["ELF::Builder<br/>(src/ELF/Builder.cpp)"]
    end
    
    LIEF_Binary --> ELF_Binary
    ELF_Binary --> Header
    ELF_Binary --> Sections
    ELF_Binary --> Segments
    ELF_Binary --> DynEntries
    ELF_Binary --> Symbols
    ELF_Binary --> Relocations
    ELF_Binary --> Notes
    ELF_Binary --> DataHandler
    ELF_Binary --> SizingInfo
    ELF_Binary --> Builder
```

**Sources:** [include/LIEF/ELF/Binary.hpp:59-180](), [src/ELF/Binary.cpp:77-80]()

### Template-Based Format Support

To handle the differences between ELF32 and ELF64 while maintaining a clean API, LIEF uses a template-based architecture internally. The `ELF::Binary` class itself is not a template, but it utilizes template-specialized parsers and builders.

```mermaid
graph LR
    subgraph "Binary Representation"
        Binary["ELF::Binary<br/>(Format Agnostic)"]
        HeaderClass["Header::CLASS<br/>(ELF32/ELF64)"]
    end
    
    subgraph "Template Dispatch"
        ParserT["Parser::parse_binary<ELF_T>()<br/>(src/ELF/Parser.tcc)"]
        BuilderT["Builder::build<ELF_T>()<br/>(src/ELF/Builder.tcc)"]
    end
    
    subgraph "Concrete Types"
        ELF32["details::ELF32<br/>(32-bit Structures)"]
        ELF64["details::ELF64<br/>(64-bit Structures)"]
    end
    
    Binary --> HeaderClass
    HeaderClass --> ParserT
    HeaderClass --> BuilderT
    ParserT --> ELF32
    ParserT --> ELF64
    BuilderT --> ELF32
    BuilderT --> ELF64
```

**Sources:** [src/ELF/Builder.cpp:99-100](), [src/ELF/Builder.tcc:62-65]()

## In-Memory Data Structure Organization

The `ELF::Binary` class organizes ELF components into distinct containers. It heavily uses `std::unique_ptr` for ownership and provides specialized iterators for efficient access.

### Component Container Architecture

The binary object maintains several vectors that correspond to the standard ELF tables.

| Component | Container Name | Purpose |
| :--- | :--- | :--- |
| **Segments** | `segments_` | Physical layout and execution parameters (PT_LOAD, PT_DYNAMIC, etc.) |
| **Sections** | `sections_` | Logical organization for linking and debugging (.text, .data, etc.) |
| **Dynamic Entries** | `dynamic_entries_` | Key-value pairs in the PT_DYNAMIC segment (DT_NEEDED, DT_INIT, etc.) |
| **Symbols** | `dynamic_symbols_` / `symtab_symbols_` | Symbols for dynamic linking vs. static debug symbols |
| **Relocations** | `relocations_` | Instructions for patching addresses at load-time or link-time |
| **Notes** | `notes_` | Metadata sections (SHT_NOTE) or segments (PT_NOTE) |

**Sources:** [include/LIEF/ELF/Binary.hpp:69-165](), [src/ELF/Binary.cpp:89-98]()

### Iterator System Design

LIEF provides a "view" system using iterators to access these containers. For instance, `relocations()` returns an iterator over all relocations, while `pltgot_relocations()` provides a filtered view.

```mermaid
graph LR
    subgraph "Base Container"
        RelocVec["relocations_<br/>(Internal Vector)"]
    end
    
    subgraph "Filtered Iterators"
        DynRel["it_dynamic_relocations<br/>(Filter: !is_pltgot)"]
        PltRel["it_pltgot_relocations<br/>(Filter: is_pltgot)"]
        ObjRel["it_object_relocations<br/>(Filter: PURPOSE::OBJECT)"]
    end
    
    RelocVec --> DynRel
    RelocVec --> PltRel
    RelocVec --> ObjRel
```

**Sources:** [include/LIEF/ELF/Binary.hpp:124-148](), [src/ELF/Binary.cpp:487-514]()

## Component Management System

The `ELF::Binary` class provides methods to modify the binary. Adding or removing components often requires updating multiple internal tables to maintain consistency.

### Section and Segment Operations

When a section is removed, LIEF must update the section link indices of other sections and remove references from segments.

*   `remove(const Section& section, bool clear)`: Removes a section and updates the `Header::numberof_sections`. It also adjusts the `Header::section_name_table_idx` if necessary. [src/ELF/Binary.cpp:175-225]()
*   `add(const DynamicEntry& entry)`: Inserts a new dynamic entry, typically placing it before the `DT_NULL` terminator. [src/ELF/Binary.cpp:134-146]()
*   `add(const Note& note)`: Clones and appends a note to the internal collection. [src/ELF/Binary.cpp:149-152]()

### Data Management: The DataHandler

The `DataHandler::Handler` is a critical internal component that manages the raw byte content of the ELF file. It tracks which parts of the file are "owned" by sections or segments.

*   When a section is removed, the `DataHandler` is notified to remove the corresponding node: `datahandler_->remove(s->file_offset(), s->size(), DataHandler::Node::SECTION)`. [src/ELF/Binary.cpp:215-215]()

## The Reconstruction Pipeline (Builder)

Reconstructing an ELF file after modification is handled by the `ELF::Builder` class. This process is complex because adding data (like a new library dependency) may require shifting existing segments or creating new ones.

### ExeLayout vs. ObjectFileLayout

The builder uses a `Layout` object to determine the new offsets and virtual addresses.
*   `ExeLayout`: Used for executables and shared libraries (`ET_EXEC`, `ET_DYN`). It focuses on segment alignment and program headers. [src/ELF/ExeLayout.hpp:79-87]()
*   `ObjectFileLayout`: Used for relocatable files (`ET_REL`). It focuses on section headers and symbol tables. [src/ELF/Builder.cpp:53-56]()

### Builder Lifecycle

The `Builder::build()` function dispatches the process based on the file type.

**Builder Execution Flow**

```mermaid
graph TD
    Start["Builder::build<ELF_T>()<br/>(src/ELF/Builder.tcc:63)"]
    FileType{"Check File Type<br/>(Header::FILE_TYPE)"}
    
    subgraph "Executable/Library Path"
        ExeLib["build_exe_lib<ELF_T>()<br/>(src/ELF/Builder.tcc:135)"]
        SortSyms["sort_dynamic_symbols()"]
        RelocInterp["layout->relocate_interpreter()"]
        RelocNotes["layout->relocate_notes()"]
        RelocGnuHash["layout->relocate_gnu_hash()"]
    end
    
    subgraph "Relocatable Path"
        Relocatable["build_relocatable<ELF_T>()<br/>(src/ELF/Builder.tcc:116)"]
    end
    
    Start --> FileType
    FileType -- "DYN / EXEC / CORE" --> ExeLib
    FileType -- "REL" --> Relocatable
    
    ExeLib --> SortSyms
    SortSyms --> RelocInterp
    RelocInterp --> RelocNotes
    RelocNotes --> RelocGnuHash
```

**Sources:** [src/ELF/Builder.tcc:63-130](), [src/ELF/Builder.tcc:135-196]()

### Relocation Patching

When segments are shifted during the build process, LIEF must patch the relocation entries to reflect the new addresses. This is architecture-dependent and handled via template specializations.

*   `patch_relocations<ARCH::X86_64>(uint64_t from, uint64_t shift)`: Iterates through relocations and updates the address and addend for types like `X86_64_RELATIVE` or `X86_64_GLOB_DAT`. [src/ELF/Binary.tcc:213-245]()
*   `patch_relocations<ARCH::ARM>(uint64_t from, uint64_t shift)`: Handles ARM-specific types like `ARM_JUMP_SLOT`. [src/ELF/Binary.tcc:73-100]()

**Sources:** [src/ELF/Binary.tcc:73-245](), [src/ELF/Builder.tcc:141-159]()

## Integration and Testing

The ELF Binary representation is tested extensively to ensure that parsing and then rebuilding a binary (even with `force_relocate` enabled) results in a functional executable.

*   **Parser Testing**: Verifies that headers, sections, and symbols are correctly extracted.
*   **Builder Testing**: Validates that modifications like adding an interpreter or changing a `SONAME` result in a valid layout. [tests/elf/test_builder.py:147-171]()
*   **Issue Regression**: Specific tests for edge cases like corrupted identity bytes or specific relocation types (e.g., RISC-V).

**Sources:** [tests/elf/test_builder.py:78-86]()

---

# Page: ELF Parser Implementation

# ELF Parser Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/MachO/objects/pySection.cpp](api/python/src/MachO/objects/pySection.cpp)
- [api/python/src/MachO/objects/pySymbol.cpp](api/python/src/MachO/objects/pySymbol.cpp)
- [api/python/src/pyWriteStream.cpp](api/python/src/pyWriteStream.cpp)
- [include/LIEF/ELF/DynamicEntryArray.hpp](include/LIEF/ELF/DynamicEntryArray.hpp)
- [include/LIEF/ELF/DynamicEntryFlags.hpp](include/LIEF/ELF/DynamicEntryFlags.hpp)
- [include/LIEF/ELF/DynamicEntryLibrary.hpp](include/LIEF/ELF/DynamicEntryLibrary.hpp)
- [include/LIEF/ELF/DynamicEntryRpath.hpp](include/LIEF/ELF/DynamicEntryRpath.hpp)
- [include/LIEF/ELF/DynamicEntryRunPath.hpp](include/LIEF/ELF/DynamicEntryRunPath.hpp)
- [include/LIEF/ELF/DynamicSharedObject.hpp](include/LIEF/ELF/DynamicSharedObject.hpp)
- [include/LIEF/ELF/GnuHash.hpp](include/LIEF/ELF/GnuHash.hpp)
- [include/LIEF/ELF/Parser.hpp](include/LIEF/ELF/Parser.hpp)
- [include/LIEF/ELF/Symbol.hpp](include/LIEF/ELF/Symbol.hpp)
- [include/LIEF/MachO/Symbol.hpp](include/LIEF/MachO/Symbol.hpp)
- [src/ELF/DynamicEntryArray.cpp](src/ELF/DynamicEntryArray.cpp)
- [src/ELF/DynamicEntryLibrary.cpp](src/ELF/DynamicEntryLibrary.cpp)
- [src/ELF/DynamicEntryRpath.cpp](src/ELF/DynamicEntryRpath.cpp)
- [src/ELF/DynamicEntryRunPath.cpp](src/ELF/DynamicEntryRunPath.cpp)
- [src/ELF/DynamicSharedObject.cpp](src/ELF/DynamicSharedObject.cpp)
- [src/ELF/GnuHash.cpp](src/ELF/GnuHash.cpp)
- [src/ELF/Header.cpp](src/ELF/Header.cpp)
- [src/ELF/Parser.cpp](src/ELF/Parser.cpp)
- [src/ELF/Parser.tcc](src/ELF/Parser.tcc)
- [src/ELF/Symbol.cpp](src/ELF/Symbol.cpp)
- [src/MachO/Symbol.cpp](src/MachO/Symbol.cpp)
- [tests/elf/test_corrupted.py](tests/elf/test_corrupted.py)
- [tests/elf/test_issues.py](tests/elf/test_issues.py)
- [tests/elf/test_parser.py](tests/elf/test_parser.py)

</details>



This page documents the detailed implementation of LIEF's ELF parser, focusing on its template-based architecture, symbol counting strategies, and dynamic table processing. The parser transforms raw ELF binary data into structured in-memory representations through a carefully orchestrated process that handles various ELF formats and edge cases.

## Template-Based Parser Architecture

The ELF parser uses a template-based design to handle 32-bit and 64-bit ELF formats through a single codebase. The core parsing logic is implemented in template functions specialized for different ELF structures defined in `LIEF::ELF::details`.

### ELF Type Templates

The parser supports multiple ELF format variations through template specialization. The `Parser::parse_binary<ELF_T>()` function is the entry point for format-specific parsing.

| Template Type | Description | Architecture |
|---------------|-------------|--------------|
| `details::ELF32` | Standard 32-bit ELF | ARM, x86, etc. |
| `details::ELF64` | Standard 64-bit ELF | x86_64, AArch64, etc. |

```mermaid
flowchart TD
    StreamInput["`BinaryStream`"] --> DetectTarget["`determine_elf_target()`"]
    DetectTarget --> ClassCheck{"`Header::CLASS`"}
    
    ClassCheck -->|ELF32| ParseELF32["`parse_binary<details::ELF32>()`"]
    ClassCheck -->|ELF64| ParseELF64["`parse_binary<details::ELF64>()`"]
    
    ParseELF32 --> BinaryResult["`std::unique_ptr<Binary>`"]
    ParseELF64 --> BinaryResult["`std::unique_ptr<Binary>`"]
```

Sources:
- [src/ELF/Parser.cpp:216-304]()
- [src/ELF/Parser.tcc:57-185]()
- [include/LIEF/ELF/Parser.hpp:116-117]()

### Template Function Architecture

The parser implements its core functionality through template functions that operate on ELF type parameters (e.g., `Elf_Ehdr`, `Elf_Phdr`).

```mermaid
classDiagram
    class Parser {
        +parse_binary~ELF_T~() ok_error_t
        +parse_header~ELF_T~() ok_error_t
        +parse_sections~ELF_T~() ok_error_t
        +parse_segments~ELF_T~() ok_error_t
        +parse_dynamic_symbols~ELF_T~(offset) ok_error_t
        +parse_dyn_table~ELF_T~(segment) ok_error_t
        +process_dynamic_table~ELF_T~() ok_error_t
        +get_numberof_dynamic_symbols~ELF_T~(method) result~uint32_t~
    }
    
    class ELF_T {
        <<template>>
        +Elf_Ehdr : header type
        +Elf_Shdr : section header type
        +Elf_Phdr : program header type
        +Elf_Sym : symbol type
        +Elf_Dyn : dynamic entry type
    }
    
    Parser --> ELF_T : "uses structures from"
```

Sources:
- [src/ELF/Parser.tcc:57-185]()
- [include/LIEF/ELF/Parser.hpp:116-258]()

## Symbol Counting Strategies

Determining the number of dynamic symbols is critical for binaries that lack section headers (e.g., packed or stripped binaries). LIEF implements several strategies defined in `ParserConfig::DYNSYM_COUNT`.

### Counting Methods Overview

The parser provides multiple methods for counting dynamic symbols, which can be configured via `ParserConfig`.

```mermaid
flowchart TD
    CountRequest["`get_numberof_dynamic_symbols<ELF_T>(method)`"] --> MethodSwitch{"`DYNSYM_COUNT`"}
    
    MethodSwitch -->|HASH| HashMethod["`nb_dynsym_hash<ELF_T>()`"]
    MethodSwitch -->|SECTION| SectionMethod["`nb_dynsym_section<ELF_T>()`"]
    MethodSwitch -->|RELOCATIONS| RelocMethod["`nb_dynsym_relocations<ELF_T>()`"]
    
    HashMethod --> HashCheck{"`DT_HASH?`"}
    HashCheck -->|Yes| SysVHash["`nb_dynsym_sysv_hash<ELF_T>()`"]
    HashCheck -->|No| GnuHashCheck{"`DT_GNU_HASH?`"}
    GnuHashCheck -->|Yes| GnuHash["`nb_dynsym_gnu_hash<ELF_T>()`"]
```

Sources:
- [include/LIEF/ELF/Parser.hpp:135-157]()
- [src/ELF/Parser.tcc:109-136]()
- [tests/elf/test_parser.py:6-17]()

### Strategy Details

1.  **HASH**: Uses the `DT_HASH` (System V) or `DT_GNU_HASH` dynamic entries. System V hash tables explicitly store the number of symbols in the `nchain` field [src/ELF/GnuHash.cpp:138-143](). For GNU hash, the number of symbols is derived from the `symndx` and the largest bucket value [src/ELF/GnuHash.cpp:185-208]().
2.  **SECTION**: Calculates the count based on the `.dynsym` section's size divided by the symbol structure size.
3.  **RELOCATIONS**: Scans all dynamic relocations (`DT_REL`, `DT_RELA`, `DT_JMPREL`) to find the highest symbol index referenced.

Sources:
- [src/ELF/Parser.tcc:109-136]()
- [include/LIEF/ELF/Parser.hpp:141-157]()
- [src/ELF/GnuHash.cpp:138-143]()
- [src/ELF/GnuHash.cpp:185-208]()

## Dynamic Table Processing

The dynamic table (`PT_DYNAMIC`) is the heart of dynamic linking information. LIEF parses this table to discover libraries, symbol tables, and relocations.

### Dynamic Entry Parsing Flow

The function `process_dynamic_table<ELF_T>()` handles the dispatching of dynamic entries to their respective specialized parsers.

```mermaid
sequenceDiagram
    participant P as Parser
    participant B as Binary
    participant S as Stream

    P->>P: parse_dyn_table<ELF_T>(pt_dyn)
    P->>P: parse_dynamic_entries<ELF_T>(stream)
    P->>P: process_dynamic_table<ELF_T>()
    
    alt DT_STRTAB
        P->>B: Set dynamic string table offset
    end
    alt DT_SYMTAB
        P->>P: parse_dynamic_symbols<ELF_T>(offset)
    end
    alt DT_JMPREL
        P->>P: parse_pltgot_relocations<ELF_T, REL_T>(offset, size)
    end
```

Sources:
- [src/ELF/Parser.tcc:189-242]()
- [src/ELF/Parser.tcc:244-417]()
- [include/LIEF/ELF/Parser.hpp:160-203]()

### Specialized Dynamic Entries

LIEF maps specific `DT_TAG` values to specialized classes:
- `DT_NEEDED`: `DynamicEntryLibrary` [include/LIEF/ELF/DynamicEntryLibrary.hpp]()
- `DT_RPATH`: `DynamicEntryRpath` [include/LIEF/ELF/DynamicEntryRpath.hpp]()
- `DT_RUNPATH`: `DynamicEntryRunPath` [include/LIEF/ELF/DynamicEntryRunPath.hpp]()
- `DT_FLAGS`: `DynamicEntryFlags` [include/LIEF/ELF/DynamicEntryFlags.hpp]()
- `DT_AUXILIARY`: `DynamicEntryAuxiliary` [include/LIEF/ELF/DynamicEntryAuxiliary.hpp]()
- `DT_FILTER`: `DynamicEntryFilter` [include/LIEF/ELF/DynamicEntryFilter.hpp]()
- `DT_SONAME`: `DynamicSharedObject` [include/LIEF/ELF/DynamicSharedObject.hpp]()

Sources:
- [include/LIEF/ELF/DynamicEntryLibrary.hpp]()
- [include/LIEF/ELF/DynamicEntryRpath.hpp]()
- [include/LIEF/ELF/DynamicEntryRunPath.hpp]()
- [include/LIEF/ELF/DynamicEntryFlags.hpp]()
- [include/LIEF/ELF/DynamicEntryAuxiliary.hpp]()
- [include/LIEF/ELF/DynamicEntryFilter.hpp]()
- [include/LIEF/ELF/DynamicSharedObject.hpp]()

## Relocation Parsing

Relocations are parsed from multiple sources depending on the binary type (executable vs. object file).

-   **Dynamic Relocations**: Parsed using `DT_REL`/`DT_RELA` entries in the dynamic table [src/ELF/Parser.tcc:244-417]().
-   **PLT/GOT Relocations**: Parsed using `DT_JMPREL` and `DT_PLTRELSZ` [src/ELF/Parser.tcc:314-332]().
-   **Section Relocations**: In object files (`.o`), relocations are parsed from sections of type `SHT_REL` or `SHT_RELA` [src/ELF/Parser.tcc:169-175]().

Sources:
- [src/ELF/Parser.tcc:163-176]()
- [include/LIEF/ELF/Parser.hpp:181-191]()

## Binary Reconstruction (Builder)

The `Builder` class performs the inverse operation of the parser, taking a `Binary` object and generating a valid ELF file.

### Reconstruction Pipeline

The builder uses `ExeLayout` or `ObjectFileLayout` to determine where components should be placed in the new file.

```mermaid
flowchart TD
    Bin["`ELF::Binary`"] --> BuildCall["`Builder::build()`"]
    BuildCall --> LayoutInit["`ExeLayout / ObjectFileLayout`"]
    LayoutInit --> SortSyms["`sort_dynamic_symbols()`"]
    SortSyms --> BuildComp["`build_sections() / build_segments()`"]
    BuildComp --> BuildDynamic["`build_dynamic()`"]
    BuildDynamic --> Write["`Builder::write()`"]
```

Sources:
- [src/ELF/Builder.cpp:40-68]()
- [src/ELF/Builder.tcc:63-131]()
- [include/LIEF/ELF/Builder.hpp:108-151]()

### Dynamic Symbol Sorting

Before building, dynamic symbols must be sorted so that local symbols precede global ones, ensuring compatibility with standard ELF loaders. This is handled by `Builder::sort_dynamic_symbols()`.

Sources:
- [src/ELF/Builder.cpp:121-152]()
- [src/ELF/Builder.tcc:138-140]()

---

# Page: ELF Structures & Components

# ELF Structures & Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy-core.yaml](.clang-tidy-core.yaml)
- [.clangd](.clangd)
- [api/python/src/ELF/enums.cpp](api/python/src/ELF/enums.cpp)
- [api/python/src/ELF/objects/NoteDetails/core/pyCoreAuxv.cpp](api/python/src/ELF/objects/NoteDetails/core/pyCoreAuxv.cpp)
- [api/python/src/ELF/objects/NoteDetails/core/pyCoreFile.cpp](api/python/src/ELF/objects/NoteDetails/core/pyCoreFile.cpp)
- [api/python/src/ELF/objects/NoteDetails/core/pyCorePrStatus.cpp](api/python/src/ELF/objects/NoteDetails/core/pyCorePrStatus.cpp)
- [api/python/src/ELF/objects/NoteDetails/properties/CMakeLists.txt](api/python/src/ELF/objects/NoteDetails/properties/CMakeLists.txt)
- [api/python/src/ELF/objects/NoteDetails/properties/pyNeeded.cpp](api/python/src/ELF/objects/NoteDetails/properties/pyNeeded.cpp)
- [api/python/src/ELF/objects/NoteDetails/pyNoteGnuProperty.cpp](api/python/src/ELF/objects/NoteDetails/pyNoteGnuProperty.cpp)
- [api/python/src/ELF/objects/pyDynamicEntry.cpp](api/python/src/ELF/objects/pyDynamicEntry.cpp)
- [api/python/src/ELF/objects/pyNote.cpp](api/python/src/ELF/objects/pyNote.cpp)
- [api/python/src/ELF/objects/pySymbolVersion.cpp](api/python/src/ELF/objects/pySymbolVersion.cpp)
- [api/python/src/ELF/objects/pySymbolVersionDefinition.cpp](api/python/src/ELF/objects/pySymbolVersionDefinition.cpp)
- [api/python/src/ELF/objects/pySymbolVersionRequirement.cpp](api/python/src/ELF/objects/pySymbolVersionRequirement.cpp)
- [api/rust/include/LIEF/rust/ELF/DynamicEntryFlags.hpp](api/rust/include/LIEF/rust/ELF/DynamicEntryFlags.hpp)
- [api/rust/include/LIEF/rust/ELF/NoteGnuProperty.hpp](api/rust/include/LIEF/rust/ELF/NoteGnuProperty.hpp)
- [api/rust/include/LIEF/rust/ELF/SymbolVersion.hpp](api/rust/include/LIEF/rust/ELF/SymbolVersion.hpp)
- [api/rust/include/LIEF/rust/ELF/SymbolVersionRequirement.hpp](api/rust/include/LIEF/rust/ELF/SymbolVersionRequirement.hpp)
- [include/LIEF/ELF/DynamicEntry.hpp](include/LIEF/ELF/DynamicEntry.hpp)
- [include/LIEF/ELF/EnumToString.hpp](include/LIEF/ELF/EnumToString.hpp)
- [include/LIEF/ELF/Header.hpp](include/LIEF/ELF/Header.hpp)
- [include/LIEF/ELF/Note.hpp](include/LIEF/ELF/Note.hpp)
- [include/LIEF/ELF/NoteDetails.hpp](include/LIEF/ELF/NoteDetails.hpp)
- [include/LIEF/ELF/NoteDetails/NoteAbi.hpp](include/LIEF/ELF/NoteDetails/NoteAbi.hpp)
- [include/LIEF/ELF/NoteDetails/core/CoreAuxv.hpp](include/LIEF/ELF/NoteDetails/core/CoreAuxv.hpp)
- [include/LIEF/ELF/NoteDetails/core/CoreFile.hpp](include/LIEF/ELF/NoteDetails/core/CoreFile.hpp)
- [include/LIEF/ELF/NoteDetails/core/CorePrPsInfo.hpp](include/LIEF/ELF/NoteDetails/core/CorePrPsInfo.hpp)
- [include/LIEF/ELF/NoteDetails/core/CorePrStatus.hpp](include/LIEF/ELF/NoteDetails/core/CorePrStatus.hpp)
- [include/LIEF/ELF/NoteDetails/core/CoreSigInfo.hpp](include/LIEF/ELF/NoteDetails/core/CoreSigInfo.hpp)
- [include/LIEF/ELF/NoteDetails/properties/Needed.hpp](include/LIEF/ELF/NoteDetails/properties/Needed.hpp)
- [include/LIEF/ELF/Relocation.hpp](include/LIEF/ELF/Relocation.hpp)
- [include/LIEF/ELF/SymbolVersion.hpp](include/LIEF/ELF/SymbolVersion.hpp)
- [include/LIEF/ELF/SymbolVersionAuxRequirement.hpp](include/LIEF/ELF/SymbolVersionAuxRequirement.hpp)
- [include/LIEF/ELF/SymbolVersionDefinition.hpp](include/LIEF/ELF/SymbolVersionDefinition.hpp)
- [include/LIEF/ELF/SymbolVersionRequirement.hpp](include/LIEF/ELF/SymbolVersionRequirement.hpp)
- [include/LIEF/ELF/SysvHash.hpp](include/LIEF/ELF/SysvHash.hpp)
- [include/LIEF/ELF/enums.hpp](include/LIEF/ELF/enums.hpp)
- [include/LIEF/ELF/enums.inc](include/LIEF/ELF/enums.inc)
- [include/LIEF/MachO/Stub.hpp](include/LIEF/MachO/Stub.hpp)
- [include/LIEF/compiler_attributes.hpp](include/LIEF/compiler_attributes.hpp)
- [src/ELF/DynamicEntry.cpp](src/ELF/DynamicEntry.cpp)
- [src/ELF/EnumToString.cpp](src/ELF/EnumToString.cpp)
- [src/ELF/NoteDetails/AndroidIdent.cpp](src/ELF/NoteDetails/AndroidIdent.cpp)
- [src/ELF/NoteDetails/NoteAbi.cpp](src/ELF/NoteDetails/NoteAbi.cpp)
- [src/ELF/NoteDetails/NoteGnuProperty.cpp](src/ELF/NoteDetails/NoteGnuProperty.cpp)
- [src/ELF/NoteDetails/core/CoreAuxv.cpp](src/ELF/NoteDetails/core/CoreAuxv.cpp)
- [src/ELF/NoteDetails/core/CoreFile.cpp](src/ELF/NoteDetails/core/CoreFile.cpp)
- [src/ELF/NoteDetails/core/CorePrPsInfo.cpp](src/ELF/NoteDetails/core/CorePrPsInfo.cpp)
- [src/ELF/NoteDetails/core/CorePrStatus.cpp](src/ELF/NoteDetails/core/CorePrStatus.cpp)
- [src/ELF/NoteDetails/core/CoreSigInfo.cpp](src/ELF/NoteDetails/core/CoreSigInfo.cpp)
- [src/ELF/NoteDetails/properties/CMakeLists.txt](src/ELF/NoteDetails/properties/CMakeLists.txt)
- [src/ELF/NoteDetails/properties/Needed.cpp](src/ELF/NoteDetails/properties/Needed.cpp)
- [src/ELF/Relocation.cpp](src/ELF/Relocation.cpp)
- [src/ELF/SymbolVersion.cpp](src/ELF/SymbolVersion.cpp)
- [src/ELF/SymbolVersionRequirement.cpp](src/ELF/SymbolVersionRequirement.cpp)
- [tests/elf/test_symbol_versions.py](tests/elf/test_symbol_versions.py)

</details>



This document covers the fundamental structural components that comprise ELF (Executable and Linkable Format) files within the LIEF library. It details how LIEF represents and manages ELF segments, sections, symbols, relocations, dynamic entries, notes, and the associated enumeration system that provides type safety and architecture-specific handling.

For information about ELF binary representation and modification capabilities, see [ELF Binary Representation](#3.1). For details about the ELF parsing implementation, see [ELF Parser Implementation](#3.2).

## Component Architecture Overview

The ELF component architecture is centered around the `LIEF::ELF::Binary` class, which acts as a container for all structural elements. These elements are interconnected: segments often wrap sections, and relocations refer to symbols and sections.

```mermaid
graph TD
    Binary["LIEF::ELF::Binary"]
    Segments["LIEF::ELF::Segment"]
    Sections["LIEF::ELF::Section"]
    Symbols["LIEF::ELF::Symbol"]
    Relocations["LIEF::ELF::Relocation"]
    DynamicEntries["LIEF::ELF::DynamicEntry"]
    Notes["LIEF::ELF::Note"]
    
    Binary --> Segments
    Binary --> Sections
    Binary --> Symbols
    Binary --> Relocations
    Binary --> DynamicEntries
    Binary --> Notes
    
    Segments --> Sections
    Sections --> Symbols
    Relocations --> Symbols
    Relocations --> Sections
    
    subgraph "Type System"
        SegmentTYPE["Segment::TYPE"]
        SectionTYPE["Section::TYPE"]
        SectionFLAGS["Section::FLAGS"]
        SymbolTYPE["Symbol::TYPE"]
        SymbolBINDING["Symbol::BINDING"]
        RelocTYPE["Relocation::TYPE"]
        DynamicTAG["DynamicEntry::TAG"]
        NoteTYPE["Note::TYPE"]
        ARCH["ARCH enum"]
    end
    
    Segments --> SegmentTYPE
    Sections --> SectionTYPE
    Sections --> SectionFLAGS
    Symbols --> SymbolTYPE
    Symbols --> SymbolBINDING
    Relocations --> RelocTYPE
    Relocations --> ARCH
    DynamicEntries --> DynamicTAG
    Notes --> NoteTYPE
```

Sources: [include/LIEF/ELF/Segment.hpp:48-53](), [include/LIEF/ELF/Section.hpp:47-52](), [include/LIEF/ELF/Symbol.hpp:40-45](), [include/LIEF/ELF/Relocation.hpp:40-45](), [include/LIEF/ELF/DynamicEntry.hpp:49-50](), [include/LIEF/ELF/Note.hpp:51-52]()

## ELF Segments

The `ELF::Segment` class represents program header table entries that define how the ELF file should be loaded into memory. Segments contain one or more sections and specify memory layout, permissions, and alignment requirements.

### Segment Structure and Properties

LIEF's `Segment` class provides a high-level abstraction over both 32-bit (`Elf32_Phdr`) and 64-bit (`Elf64_Phdr`) program headers. It manages raw content through a `DataHandler` to ensure consistency during binary modifications.

```mermaid
graph LR
    SegmentClass["LIEF::ELF::Segment"]
    
    subgraph "Core Properties"
        Type["type()→TYPE"]
        Flags["flags()→FLAGS"]
        FileOffset["file_offset()→uint64_t"]
        VirtAddr["virtual_address()→uint64_t"]
        PhysAddr["physical_address()→uint64_t"]
        PhysSize["physical_size()→uint64_t"]
        VirtSize["virtual_size()→uint64_t"]
        Alignment["alignment()→uint64_t"]
    end
    
    subgraph "Content & Sections"
        Content["content()→span<const uint8_t>"]
        Sections["sections()→it_sections"]
        HasSection["has(const Section&)→bool"]
    end
    
    subgraph "TYPE Enumeration"
        LOAD["LOAD (1)"]
        DYNAMIC["DYNAMIC (2)"]
        INTERP["INTERP (3)"]
        NOTE["NOTE (4)"]
        PHDR["PHDR (6)"]
        TLS["TLS (7)"]
        GNU_STACK["GNU_STACK (0x6474e551)"]
        GNU_RELRO["GNU_RELRO (0x6474e552)"]
    end
    
    SegmentClass --> Type
    SegmentClass --> Flags
    SegmentClass --> Content
    Type --> LOAD
```

Sources: [include/LIEF/ELF/Segment.hpp:60-211](), [src/ELF/Segment.cpp:99-110](), [src/ELF/Segment.cpp:156-196]()

### Segment Types and Architecture-Specific Handling

The segment type system uses architecture-aware encoding to handle processor-specific segment types. LIEF uses bit-shifting (specifically `PT_BIT` and `PT_OS_BIT`) to differentiate between standard and vendor-specific types.

| Segment Type | Value | Description |
|--------------|-------|-------------|
| `TYPE::LOAD` | 1 | Loadable segment |
| `TYPE::DYNAMIC` | 2 | Dynamic linking information |
| `TYPE::INTERP` | 3 | Interpreter pathname |
| `TYPE::NOTE` | 4 | Auxiliary information |
| `TYPE::ARM_EXIDX` | 0x70000001 \| PT_ARM | ARM exception index table |
| `TYPE::MIPS_REGINFO` | 0x70000000 \| PT_MIPS | MIPS register usage information |

Sources: [include/LIEF/ELF/Segment.hpp:60-121](), [src/ELF/Segment.cpp:42-81]()

## ELF Sections

The `ELF::Section` class represents section header table entries (`Elf32_Shdr`/`Elf64_Shdr`). Sections organize the binary's content into logical units such as code (`.text`), data (`.data`), or metadata (`.dynsym`).

### Section Type System

Section types are resolved using `Section::type_from`, which accounts for architecture-specific ranges (`SHT_LOPROC` to `SHT_HIPROC`).

```mermaid
graph TD
    SectionClass["LIEF::ELF::Section"]
    
    subgraph "Standard Types"
        PROGBITS["SHT_PROGBITS (1)"]
        SYMTAB["SHT_SYMTAB (2)"]
        STRTAB["SHT_STRTAB (3)"]
        RELA["SHT_RELA (4)"]
        HASH["SHT_HASH (5)"]
        DYNAMIC["SHT_DYNAMIC (6)"]
        NOBITS["SHT_NOBITS (8)"]
        REL["SHT_REL (9)"]
        DYNSYM["SHT_DYNSYM (11)"]
    end
    
    subgraph "Architecture-Specific Types"
        ARM_EXIDX["ARM_EXIDX"]
        MIPS_REGINFO["MIPS_REGINFO"]
        X86_64_UNWIND["X86_64_UNWIND"]
        RISCV_ATTRIBUTES["RISCV_ATTRIBUTES"]
    end
    
    subgraph "GNU Extensions"
        GNU_HASH["SHT_GNU_HASH (0x6ffffff6)"]
        GNU_VERDEF["SHT_GNU_VERDEF (0x6ffffffd)"]
        GNU_VERNEED["SHT_GNU_VERNEED (0x6ffffffe)"]
    end
    
    SectionClass --> PROGBITS
    SectionClass --> ARM_EXIDX
```

Sources: [include/LIEF/ELF/Section.hpp:62-150](), [src/ELF/Section.cpp:61-88]()

### Section Flags and Content Management

Sections in LIEF can be resized or moved, and their content is managed via a `DataHandler` to maintain synchronization with the underlying binary stream.

*   **Flags**: Managed via `Section::FLAGS` bitmask, including standard (`ALLOC`, `WRITE`, `EXECINSTR`) and arch-specific flags (`ARM_PURECODE`, `X86_64_LARGE`).
*   **Resizing**: Calling `Section::size(uint64_t)` updates the `DataHandler::Node` associated with the section.

Sources: [src/ELF/Section.cpp:152-164](), [src/ELF/Section.cpp:180-209](), [src/ELF/Section.cpp:211-217]()

## ELF Symbols

The `ELF::Symbol` class provides an interface for symbol table entries. LIEF distinguishes between static symbols (`.symtab`) and dynamic symbols (`.dynsym`).

### Symbol Classification and Properties

Symbols are characterized by their Type, Binding, and Visibility. LIEF provides helper methods to determine if a symbol is imported or exported based on standard ELF rules.

```mermaid
graph TD
    SymbolClass["LIEF::ELF::Symbol"]
    
    subgraph "Symbol Types"
        NOTYPE["NOTYPE (0)"]
        OBJECT["OBJECT (1)"]
        FUNC["FUNC (2)"]
        SECTION["SECTION (3)"]
        TLS_TYPE["TLS (6)"]
        GNU_IFUNC["GNU_IFUNC (10)"]
    end
    
    subgraph "Symbol Bindings"
        LOCAL["LOCAL (0)"]
        GLOBAL["GLOBAL (1)"]
        WEAK["WEAK (2)"]
    end
    
    subgraph "Logic"
        IsExported["is_exported()→bool"]
        IsImported["is_imported()→bool"]
        Demangled["demangled_name()→string"]
    end
    
    SymbolClass --> FUNC
    SymbolClass --> GLOBAL
    SymbolClass --> IsExported
```

Sources: [include/LIEF/ELF/Symbol.hpp:40-95](), [src/ELF/Symbol.cpp:109-124](), [src/ELF/Symbol.cpp:136-163]()

### Symbol Versioning (VERDEF/VERNEED)

LIEF supports symbol versioning through the `SymbolVersion` class. Symbols can be associated with specific version requirements (`VERNEED`) or definitions (`VERDEF`), which are crucial for dynamic linking on Linux.

The `SymbolVersion` class encapsulates the version information for a symbol, including its auxiliary data (`SymbolVersionAuxiliary`). The `SymbolVersionDefinition` and `SymbolVersionRequirement` classes manage the lists of defined and required versions, respectively.

For example, `test_issue_749` demonstrates accessing the `SymbolVersionAuxiliary` name for a symbol [tests/elf/test_symbol_versions.py:20-27](). `test_issue_1014` verifies the parsing and writing of `symbols_version_definition` entries, including their auxiliary symbols [tests/elf/test_symbol_versions.py:29-65](). The `test_remove_all_version` function illustrates how to modify symbol versions to make them global and remove version requirements [tests/elf/test_symbol_versions.py:88-135]().

Sources: [src/ELF/Symbol.cpp:187-190](), [include/LIEF/ELF/SymbolVersion.hpp](), [include/LIEF/ELF/SymbolVersionDefinition.hpp](), [include/LIEF/ELF/SymbolVersionRequirement.hpp](), [include/LIEF/ELF/SymbolVersionAuxRequirement.hpp](), [tests/elf/test_symbol_versions.py:20-27](), [tests/elf/test_symbol_versions.py:29-65](), [tests/elf/test_symbol_versions.py:88-135]()

## ELF Relocations

The `ELF::Relocation` class handles the patching of code and data addresses. LIEF supports multiple relocation formats, including standard `REL`/`RELA`, `RELR` (relative relocations), and Android-specific packed relocations.

### Relocation Resolution

The `Relocation::resolve()` function provides a mechanism to calculate the final relocated value for a given base address, supporting various architectures and relocation types. It takes into account the symbol's value (`S`), the relocation's addend (`A`), the relocation's address (`P`), and the binary's base address (`B`). The size of the relocation (`RSZ`) is also considered when reading the value from the binary [src/ELF/Relocation.cpp:135-207]().

```mermaid
graph LR
    Reloc["Relocation::resolve(base_address)"]
    SymVal["Symbol Value (S)"]
    AddendVal["Addend (A)"]
    RelocAddr["Relocation Address (P)"]
    BaseAddr["Base Address (B)"]
    RelocSize["Relocation Size (RSZ)"]
    BinaryRead["binary_->get_int_from_virtual_address(P)"]
    
    Reloc --> SymVal
    Reloc --> AddendVal
    Reloc --> RelocAddr
    Reloc --> BaseAddr
    Reloc --> RelocSize
    RelocSize --> BinaryRead
    
    SymVal & AddendVal & RelocAddr & BaseAddr & BinaryRead --> Result["Resolved Value (uint64_t)"]
```

Sources: [src/ELF/Relocation.cpp:135-207](), [include/LIEF/ELF/Relocation.hpp:65-82]()

### Relocation Types

LIEF defines a comprehensive set of relocation types within the `Relocation::TYPE` enum, which are categorized by architecture (e.g., `R_X64`, `R_AARCH64`, `R_ARM`). The `Relocation::type_from` static method is used to convert a raw integer value and an architecture into the appropriate `Relocation::TYPE` enum value [include/LIEF/ELF/Relocation.hpp:158-158](), [src/ELF/Relocation.cpp:41-67]().

The `Relocation` class also distinguishes between `REL` and `RELA` encodings, indicating whether the addend is implicit or explicit [include/LIEF/ELF/Relocation.hpp:217-226]().

Sources: [include/LIEF/ELF/Relocation.hpp:98-156](), [include/LIEF/ELF/Relocation.hpp:158-158](), [src/ELF/Relocation.cpp:41-67](), [include/LIEF/ELF/Relocation.hpp:217-226]()

## ELF Dynamic Entries

The `ELF::DynamicEntry` class represents entries in the dynamic section (`.dynamic` or `PT_DYNAMIC` segment). These entries provide crucial information for the dynamic linker, such as needed libraries, symbol table addresses, and relocation information.

### Dynamic Entry Tags

Dynamic entries are identified by a `TAG` enum, which includes standard entries like `NEEDED`, `SYMTAB`, `STRTAB`, and `RELA`, as well as GNU and Android-specific extensions. The `DynamicEntry::from_value` and `DynamicEntry::to_value` methods handle the conversion between raw integer values and the `TAG` enum, accounting for architecture-specific discrepancies [include/LIEF/ELF/DynamicEntry.hpp:49-117](), [src/ELF/DynamicEntry.cpp:38-130]().

LIEF provides specialized `DynamicEntry` subclasses for common types, such as `DynamicEntryLibrary` for `NEEDED` entries, `DynamicSharedObject` for `SONAME`, and `DynamicEntryFlags` for `FLAGS` and `FLAGS_1` [src/ELF/DynamicEntry.cpp:133-157]().

```mermaid
graph TD
    DynamicEntryClass["LIEF::ELF::DynamicEntry"]
    
    subgraph "Core Properties"
        Tag["tag()→TAG"]
        Value["value()→uint64_t"]
    end
    
    subgraph "Specialized Entries"
        NeededLib["DynamicEntryLibrary (TAG::NEEDED)"]
        SharedObj["DynamicSharedObject (TAG::SONAME)"]
        RunPath["DynamicEntryRunPath (TAG::RUNPATH)"]
        FlagsEntry["DynamicEntryFlags (TAG::FLAGS, TAG::FLAGS_1)"]
        ArrayEntry["DynamicEntryArray (TAG::INIT_ARRAY, TAG::FINI_ARRAY)"]
    end
    
    DynamicEntryClass --> Tag
    DynamicEntryClass --> Value
    DynamicEntryClass --> NeededLib
    DynamicEntryClass --> SharedObj
    DynamicEntryClass --> RunPath
    DynamicEntryClass --> FlagsEntry
    DynamicEntryClass --> ArrayEntry
```

Sources: [include/LIEF/ELF/DynamicEntry.hpp:49-117](), [src/ELF/DynamicEntry.cpp:38-130](), [src/ELF/DynamicEntry.cpp:133-157](), [include/LIEF/ELF/DynamicEntryArray.hpp](), [include/LIEF/ELF/DynamicEntryAuxiliary.hpp](), [include/LIEF/ELF/DynamicEntryFilter.hpp](), [include/LIEF/ELF/DynamicEntryFlags.hpp](), [include/LIEF/ELF/DynamicEntryLibrary.hpp](), [include/LIEF/ELF/DynamicEntryRpath.hpp](), [include/LIEF/ELF/DynamicEntryRunPath.hpp](), [include/LIEF/ELF/DynamicSharedObject.hpp]()

## ELF Notes

Notes (`ELF::Note`) provide auxiliary information about the binary or the system state (in core dumps). LIEF parses standard notes like `NT_GNU_ABI_TAG` and core dump notes like `NT_PRSTATUS` or `NT_AUXV`.

The `Note` class allows creation of new notes using static `create` methods, specifying the name, type, description, and section name [include/LIEF/ELF/Note.hpp:161-174](). The `Note::TYPE` enum provides a LIEF-specific classification of note types, which can be converted from raw integer values using `Note::convert_type` [include/LIEF/ELF/Note.hpp:51-136](), [include/LIEF/ELF/Note.hpp:140-141]().

*   **Core Dumps**: LIEF can parse detailed structures from core files, such as `CorePrStatus` (process status) and `CoreAuxv` (auxiliary vector). These are represented by specialized `Note` subclasses like `CorePrPsInfo`, `CoreAuxv`, `CorePrStatus`, and `CoreSigInfo`.
*   **GNU Notes**: LIEF supports GNU-specific notes like `GNU_ABI_TAG`, `GNU_BUILD_ID`, and `GNU_PROPERTY_TYPE_0`.
*   **Android Notes**: Android-specific notes, such as `ANDROID_IDENT`, are also supported.

Sources: [src/ELF/Note.cpp](), [src/ELF/NoteDetails/core/CorePrStatus.cpp](), [src/ELF/NoteDetails/core/CoreAuxv.cpp](), [include/LIEF/ELF/Note.hpp:51-136](), [include/LIEF/ELF/Note.hpp:140-141](), [include/LIEF/ELF/Note.hpp:161-174](), [include/LIEF/ELF/NoteDetails/core/CoreAuxv.hpp](), [include/LIEF/ELF/NoteDetails/core/CorePrPsInfo.hpp](), [include/LIEF/ELF/NoteDetails/core/CorePrStatus.hpp](), [include/LIEF/ELF/NoteDetails/core/CoreSigInfo.hpp](), [include/LIEF/ELF/NoteDetails/NoteAbi.hpp]()

## Enumeration Management

LIEF uses a robust enumeration system to handle the hundreds of constants defined in the ELF specification. Architecture-specific constants are mapped to strings and unified types.

### String Conversion and Architecture Mapping

The `to_string` functions in `EnumToString.cpp` utilize `frozen::map` for efficient lookups of architecture, segment, and section types [src/ELF/EnumToString.cpp:22-122](). This allows for human-readable representations of enum values.

For example, `LIEF::ELF::to_string(ARCH e)` converts an `ARCH` enum value to its string representation [include/LIEF/ELF/EnumToString.hpp:23-23](), [src/ELF/EnumToString.cpp:22-120](). Similarly, `LIEF::ELF::to_string(DynamicEntry::TAG tag)` provides string representations for dynamic entry tags [src/ELF/DynamicEntry.cpp:183-300]().

```mermaid
graph TD
    EnumSystem["LIEF::ELF Enumeration System"]
    
    subgraph "Architecture Mapping"
        ARCH_ENUM["ARCH enum"]
        X86_64["X86_64 (70)"]
        AARCH64["AARCH64 (164)"]
        RISCV["RISCV (200)"]
    end
    
    subgraph "Type Dispatch"
        TypeFromReloc["Relocation::type_from"]
        TypeFromSeg["Segment::type_from"]
        TypeFromSect["Section::type_from"]
        TypeFromDynTag["DynamicEntry::from_value"]
        TypeFromNote["Note::convert_type"]
    end
    
    subgraph "String Conversion"
        ToStringARCH["to_string(ARCH)"]
        ToStringDynamicTag["to_string(DynamicEntry::TAG)"]
    end
    
    ARCH_ENUM --> TypeFromReloc
    ARCH_ENUM --> TypeFromSeg
    ARCH_ENUM --> TypeFromDynTag
    ARCH_ENUM --> TypeFromNote
    EnumSystem --> ARCH_ENUM
    EnumSystem --> ToStringARCH
    EnumSystem --> ToStringDynamicTag
```

Sources: [src/ELF/EnumToString.cpp:22-122](), [src/ELF/Relocation.cpp:37-77](), [src/ELF/Segment.cpp:42-81](), [src/ELF/Section.cpp:61-88](), [src/ELF/DynamicEntry.cpp:38-130](), [src/ELF/DynamicEntry.cpp:183-300](), [include/LIEF/ELF/EnumToString.hpp:23-23](), [include/LIEF/ELF/Note.hpp:140-141]()

---

# Page: PE Format Support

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

# Page: PE Binary Representation

# PE Binary Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/MachO/objects/pyFunctionStarts.cpp](api/python/src/MachO/objects/pyFunctionStarts.cpp)
- [api/python/src/MachO/objects/pySegmentCommand.cpp](api/python/src/MachO/objects/pySegmentCommand.cpp)
- [api/python/src/PE/objects/LoadConfigurations/pyLoadConfiguration.cpp](api/python/src/PE/objects/LoadConfigurations/pyLoadConfiguration.cpp)
- [api/python/src/PE/objects/pyDelayImportEntry.cpp](api/python/src/PE/objects/pyDelayImportEntry.cpp)
- [api/python/src/PE/objects/pyExport.cpp](api/python/src/PE/objects/pyExport.cpp)
- [api/python/src/PE/objects/pyExportEntry.cpp](api/python/src/PE/objects/pyExportEntry.cpp)
- [api/python/src/PE/objects/pyImport.cpp](api/python/src/PE/objects/pyImport.cpp)
- [api/python/src/PE/objects/pyImportEntry.cpp](api/python/src/PE/objects/pyImportEntry.cpp)
- [api/python/src/PE/objects/pyOptionalHeader.cpp](api/python/src/PE/objects/pyOptionalHeader.cpp)
- [api/python/src/PE/objects/pyTLS.cpp](api/python/src/PE/objects/pyTLS.cpp)
- [api/rust/include/LIEF/rust/PE/ImportEntry.hpp](api/rust/include/LIEF/rust/PE/ImportEntry.hpp)
- [api/rust/include/LIEF/rust/PE/LoadConfiguration/LoadConfiguration.hpp](api/rust/include/LIEF/rust/PE/LoadConfiguration/LoadConfiguration.hpp)
- [include/LIEF/Abstract/Binary.hpp](include/LIEF/Abstract/Binary.hpp)
- [include/LIEF/MachO/Section.hpp](include/LIEF/MachO/Section.hpp)
- [include/LIEF/MachO/SegmentCommand.hpp](include/LIEF/MachO/SegmentCommand.hpp)
- [include/LIEF/PE/Binary.hpp](include/LIEF/PE/Binary.hpp)
- [include/LIEF/PE/Builder.hpp](include/LIEF/PE/Builder.hpp)
- [include/LIEF/PE/DelayImport.hpp](include/LIEF/PE/DelayImport.hpp)
- [include/LIEF/PE/DelayImportEntry.hpp](include/LIEF/PE/DelayImportEntry.hpp)
- [include/LIEF/PE/DosHeader.hpp](include/LIEF/PE/DosHeader.hpp)
- [include/LIEF/PE/Export.hpp](include/LIEF/PE/Export.hpp)
- [include/LIEF/PE/ExportEntry.hpp](include/LIEF/PE/ExportEntry.hpp)
- [include/LIEF/PE/Header.hpp](include/LIEF/PE/Header.hpp)
- [include/LIEF/PE/Import.hpp](include/LIEF/PE/Import.hpp)
- [include/LIEF/PE/ImportEntry.hpp](include/LIEF/PE/ImportEntry.hpp)
- [include/LIEF/PE/LoadConfigurations/EnclaveConfiguration.hpp](include/LIEF/PE/LoadConfigurations/EnclaveConfiguration.hpp)
- [include/LIEF/PE/LoadConfigurations/LoadConfiguration.hpp](include/LIEF/PE/LoadConfigurations/LoadConfiguration.hpp)
- [include/LIEF/PE/OptionalHeader.hpp](include/LIEF/PE/OptionalHeader.hpp)
- [include/LIEF/PE/Parser.hpp](include/LIEF/PE/Parser.hpp)
- [include/LIEF/PE/Relocation.hpp](include/LIEF/PE/Relocation.hpp)
- [include/LIEF/PE/RichHeader.hpp](include/LIEF/PE/RichHeader.hpp)
- [include/LIEF/PE/Section.hpp](include/LIEF/PE/Section.hpp)
- [include/LIEF/PE/TLS.hpp](include/LIEF/PE/TLS.hpp)
- [include/LIEF/PE/debug/Repro.hpp](include/LIEF/PE/debug/Repro.hpp)
- [src/Abstract/Binary.cpp](src/Abstract/Binary.cpp)
- [src/COFF/AuxiliarySymbol.cpp](src/COFF/AuxiliarySymbol.cpp)
- [src/MachO/ChainedFixup.hpp](src/MachO/ChainedFixup.hpp)
- [src/MachO/Section.cpp](src/MachO/Section.cpp)
- [src/MachO/SegmentCommand.cpp](src/MachO/SegmentCommand.cpp)
- [src/PE/Binary.cpp](src/PE/Binary.cpp)
- [src/PE/Builder.cpp](src/PE/Builder.cpp)
- [src/PE/Builder.tcc](src/PE/Builder.tcc)
- [src/PE/DelayImport.cpp](src/PE/DelayImport.cpp)
- [src/PE/DosHeader.cpp](src/PE/DosHeader.cpp)
- [src/PE/Export.cpp](src/PE/Export.cpp)
- [src/PE/ExportEntry.cpp](src/PE/ExportEntry.cpp)
- [src/PE/Header.cpp](src/PE/Header.cpp)
- [src/PE/Import.cpp](src/PE/Import.cpp)
- [src/PE/ImportEntry.cpp](src/PE/ImportEntry.cpp)
- [src/PE/LoadConfigurations/CHPEMetadata/MetadataARM64.cpp](src/PE/LoadConfigurations/CHPEMetadata/MetadataARM64.cpp)
- [src/PE/LoadConfigurations/CHPEMetadata/MetadataX86.cpp](src/PE/LoadConfigurations/CHPEMetadata/MetadataX86.cpp)
- [src/PE/LoadConfigurations/DynamicRelocation/FunctionOverride.cpp](src/PE/LoadConfigurations/DynamicRelocation/FunctionOverride.cpp)
- [src/PE/LoadConfigurations/EnclaveConfiguration.cpp](src/PE/LoadConfigurations/EnclaveConfiguration.cpp)
- [src/PE/LoadConfigurations/EnclaveImport.cpp](src/PE/LoadConfigurations/EnclaveImport.cpp)
- [src/PE/LoadConfigurations/LoadConfiguration.cpp](src/PE/LoadConfigurations/LoadConfiguration.cpp)
- [src/PE/LoadConfigurations/VolatileMetadata.cpp](src/PE/LoadConfigurations/VolatileMetadata.cpp)
- [src/PE/OptionalHeader.cpp](src/PE/OptionalHeader.cpp)
- [src/PE/Parser.cpp](src/PE/Parser.cpp)
- [src/PE/Parser.tcc](src/PE/Parser.tcc)
- [src/PE/Relocation.cpp](src/PE/Relocation.cpp)
- [src/PE/RichHeader.cpp](src/PE/RichHeader.cpp)
- [src/PE/Section.cpp](src/PE/Section.cpp)
- [src/PE/Structures.hpp](src/PE/Structures.hpp)
- [src/PE/TLS.cpp](src/PE/TLS.cpp)
- [src/PE/debug/ExDllCharacteristics.cpp](src/PE/debug/ExDllCharacteristics.cpp)
- [src/PE/debug/Repro.cpp](src/PE/debug/Repro.cpp)
- [src/PE/structures.inc](src/PE/structures.inc)
- [src/internal_utils.cpp](src/internal_utils.cpp)
- [src/internal_utils.hpp](src/internal_utils.hpp)
- [tests/pe/test_forward_information.py](tests/pe/test_forward_information.py)
- [tests/pe/test_loadconfig.py](tests/pe/test_loadconfig.py)
- [tests/pe/test_ordinals.py](tests/pe/test_ordinals.py)
- [tests/pe/test_parser.py](tests/pe/test_parser.py)
- [tests/unittests/test_pe.cpp](tests/unittests/test_pe.cpp)

</details>



This document covers the core PE (Portable Executable) binary representation system in LIEF, focusing on the `PE::Binary` class, the `PE::Parser` architecture, and the stream-based processing mechanisms used to parse and represent PE files in memory.

For information about PE-specific structures and components (sections, imports, exports, etc.), see [PE Structures & Components](3.3). For PE resource management, see [PE Resources Management](4.2). For PE security features, see [PE Security & Authenticode](4.3).

## Architecture Overview

The PE binary representation system consists of three primary components working together: the `Parser` class for reading PE files, the `Binary` class for in-memory representation, and the stream-based processing infrastructure.

### Core Class Architecture

```mermaid
graph TB
    subgraph "Stream Infrastructure"
        BinaryStream["BinaryStream"]
        VectorStream["VectorStream"]
        SpanStream["SpanStream"]
    end
    
    subgraph "PE Parsing System"
        Parser["PE::Parser"]
        ParserConfig["ParserConfig"]
        PE_T["template PE_T<br/>(PE32/PE64)"]
    end
    
    subgraph "Binary Representation"
        Binary["PE::Binary"]
        DosHeader["DosHeader"]
        Header["Header"]
        OptionalHeader["OptionalHeader"]
        Section["Section"]
        DataDirectory["DataDirectory"]
    end
    
    subgraph "Abstract Base"
        AbstractBinary["LIEF::Binary"]
        AbstractParser["LIEF::Parser"]
    end
    
    Parser --> |"creates"| Binary
    Parser --> |"uses"| BinaryStream
    Parser --> |"configured by"| ParserConfig
    Parser --> |"extends"| AbstractParser
    Binary --> |"extends"| AbstractBinary
    Binary --> |"contains"| DosHeader
    Binary --> |"contains"| Header
    Binary --> |"contains"| OptionalHeader
    Binary --> |"contains"| Section
    Binary --> |"contains"| DataDirectory
    BinaryStream --> VectorStream
    BinaryStream --> SpanStream
    PE_T --> |"specializes"| Parser
```

Sources: [include/LIEF/PE/Parser.hpp:52-219](), [include/LIEF/PE/Binary.hpp:57-154](), [src/PE/Parser.cpp:61-98]()

### Parsing and Binary Creation Flow

```mermaid
graph TB
    subgraph "Input Sources"
        File["File Path"]
        Buffer["std::vector<uint8_t>"]
        Stream["BinaryStream"]
    end
    
    subgraph "Parser Entry Points"
        ParseFile["Parser::parse(filename)"]
        ParseBuffer["Parser::parse(data)"]
        ParseStream["Parser::parse(stream)"]
    end
    
    subgraph "Parser Initialization"
        Constructor["Parser constructor"]
        InitMethod["Parser::init()"]
        GetType["get_type_from_stream()"]
    end
    
    subgraph "Template Parsing"
        ParsePE32["parse<PE32>()"]
        ParsePE64["parse<PE64>()"]
    end
    
    subgraph "Parsing Phases"
        ParseHeaders["parse_headers()"]
        ParseSections["parse_sections()"]
        ParseDataDirs["parse_data_directories()"]
        ParseImports["parse_import_table()"]
        ParseResources["parse_resources()"]
    end
    
    subgraph "Output"
        BinaryResult["std::unique_ptr<PE::Binary>"]
    end
    
    File --> ParseFile
    Buffer --> ParseBuffer
    Stream --> ParseStream
    
    ParseFile --> Constructor
    ParseBuffer --> Constructor
    ParseStream --> Constructor
    
    Constructor --> InitMethod
    InitMethod --> GetType
    GetType --> ParsePE32
    GetType --> ParsePE64
    
    ParsePE32 --> ParseHeaders
    ParsePE64 --> ParseHeaders
    ParseHeaders --> ParseSections
    ParseSections --> ParseDataDirs
    ParseDataDirs --> ParseImports
    ParseImports --> ParseResources
    
    ParseResources --> BinaryResult
```

Sources: [src/PE/Parser.cpp:67-98](), [src/PE/Parser.tcc:46-99](), [include/LIEF/PE/Parser.hpp:91-117]()

## PE::Binary Class Structure

The `PE::Binary` class serves as the central representation of a PE file in memory, inheriting from `LIEF::Binary` and providing PE-specific functionality.

### Binary Class Organization

```mermaid
graph TB
    subgraph "PE::Binary Core"
        Binary["PE::Binary"]
        Type["type_: PE_TYPE"]
        OriginalSize["original_size_: uint64_t"]
    end
    
    subgraph "Headers"
        DosHeader["dos_header_: DosHeader"]
        Header["header_: Header"] 
        OptionalHeader["optional_header_: OptionalHeader"]
        DosStub["dos_stub_: std::vector<uint8_t>"]
        RichHeader["rich_header_: std::unique_ptr<RichHeader>"]
    end
    
    subgraph "Sections and Data"
        Sections["sections_: std::vector<std::unique_ptr<Section>>"]
        DataDirs["data_directories_: std::vector<std::unique_ptr<DataDirectory>>"]
        Overlay["overlay_: std::vector<uint8_t>"]
    end
    
    subgraph "PE Components"
        Imports["imports_: std::vector<std::unique_ptr<Import>>"]
        Exports["export_: std::unique_ptr<Export>"]
        Resources["resources_: std::unique_ptr<ResourceNode>"]
        Relocations["relocations_: std::vector<std::unique_ptr<Relocation>>"]
        TLS["tls_: std::unique_ptr<TLS>"]
        Debug["debug_: std::vector<std::unique_ptr<Debug>>"]
    end
    
    Binary --> Type
    Binary --> OriginalSize
    Binary --> DosHeader
    Binary --> Header
    Binary --> OptionalHeader
    Binary --> DosStub
    Binary --> RichHeader
    Binary --> Sections
    Binary --> DataDirs
    Binary --> Overlay
    Binary --> Imports
    Binary --> Exports
    Binary --> Resources
    Binary --> Relocations
    Binary --> TLS
    Binary --> Debug
```

Sources: [include/LIEF/PE/Binary.hpp:163-215](), [src/PE/Binary.cpp:70-71]()

### Binary Container Types and Iterators

The `PE::Binary` class defines several container types and corresponding iterators for accessing PE components:

| Container Type | Iterator Type | Purpose |
|---|---|---|
| `sections_t` | `it_sections` / `it_const_sections` | PE sections |
| `data_directories_t` | `it_data_directories` / `it_const_data_directories` | Data directories |
| `relocations_t` | `it_relocations` / `it_const_relocations` | Base relocations |
| `imports_t` | `it_imports` / `it_const_imports` | Import libraries |
| `delay_imports_t` | `it_delay_imports` / `it_const_delay_imports` | Delay-load imports |
| `debug_entries_t` | `it_debug_entries` / `it_const_debug_entries` | Debug information |
| `symbols_t` | `it_symbols` / `it_const_symbols` | COFF symbols |
| `signatures_t` | `it_signatures` / `it_const_signatures` | Authenticode signatures |

Sources: [include/LIEF/PE/Binary.hpp:63-152]()

## PE::Parser Architecture

The `PE::Parser` class implements a template-based parsing architecture that handles both PE32 and PE32+ formats through template specialization.

### Parser Class Structure

```mermaid
graph TB
    subgraph "Parser Core"
        Parser["PE::Parser"]
        Stream["stream_: std::unique_ptr<BinaryStream>"]
        Binary["binary_: std::unique_ptr<Binary>"]
        Config["config_: ParserConfig"]
        Type["type_: PE_TYPE"]
    end
    
    subgraph "Parser State"
        MemoCoffStr["memoize_coff_str_: std::map<uint32_t, size_t>"]
        MemoExceptionInfo["memoize_exception_info_: std::map<uint32_t, ExceptionInfo*>"]
        DynHdrRelocs["dyn_hdr_relocs_: std::map<uint32_t, relocation_t>"]
        UnresolvedChains["unresolved_chains_: std::vector<std::pair<ExceptionInfo*, uint32_t>>"]
    end
    
    subgraph "Template Methods"
        ParseTemplate["parse<PE_T>()"]
        ParseHeaders["parse_headers<PE_T>()"]
        ParseDataDirs["parse_data_directories<PE_T>()"]
        ParseImports["parse_import_table<PE_T>()"]
        ParseTLS["parse_tls<PE_T>()"]
    end
    
    Parser --> Stream
    Parser --> Binary
    Parser --> Config
    Parser --> Type
    Parser --> MemoCoffStr
    Parser --> MemoExceptionInfo
    Parser --> DynHdrRelocs
    Parser --> UnresolvedChains
    Parser --> ParseTemplate
    ParseTemplate --> ParseHeaders
    ParseTemplate --> ParseDataDirs
    ParseTemplate --> ParseImports
    ParseTemplate --> ParseTLS
```

Sources: [include/LIEF/PE/Parser.hpp:52-215](), [src/PE/Parser.cpp:61-98]()

### Template-Based Parsing Architecture

The parser uses template specialization to handle PE32 and PE64 formats through the `PE_T` template parameter:

```mermaid
graph TB
    subgraph "Template Specialization"
        PE_T["template<typename PE_T>"]
        PE32["details::PE32"]
        PE64["details::PE64"]
    end
    
    subgraph "Type-Specific Parsing"
        ParseMethod["parse<PE_T>()"]
        ParseHeaders["parse_headers<PE_T>()"]
        ParseDataDirs["parse_data_directories<PE_T>()"]
        ParseImports["parse_import_table<PE_T>()"]
        ParseDelayImports["parse_delay_imports<PE_T>()"]
        ParseTLS["parse_tls<PE_T>()"]
        ParseLoadConfig["parse_load_config<PE_T>()"]
    end
    
    subgraph "PE Structure Types"
        OptionalHeader["typename PE_T::pe_optional_header"]
        TLSStruct["typename PE_T::pe_tls"]
        UintType["typename PE_T::uint"]
    end
    
    PE_T --> PE32
    PE_T --> PE64
    PE_T --> ParseMethod
    ParseMethod --> ParseHeaders
    ParseMethod --> ParseDataDirs
    ParseMethod --> ParseImports
    ParseMethod --> ParseDelayImports
    ParseMethod --> ParseTLS
    ParseMethod --> ParseLoadConfig
    
    PE_T --> OptionalHeader
    PE_T --> TLSStruct
    PE_T --> UintType
```

Sources: [src/PE/Parser.tcc:46-99](), [src/PE/Parser.tcc:126-240](), [src/PE/Parser.tcc:242-318]()

## Stream-Based Processing

The PE parser utilizes LIEF's `BinaryStream` infrastructure for flexible binary data access, supporting both file-based and memory-based parsing.

### Stream Architecture

```mermaid
graph TB
    subgraph "Stream Hierarchy"
        BinaryStream["BinaryStream (abstract)"]
        VectorStream["VectorStream"]
        SpanStream["SpanStream"]
    end
    
    subgraph "Stream Operations"
        PeekOps["peek<T>(offset)"]
        ReadOps["read<T>()"]
        SetPos["setpos(offset)"]
    end
    
    subgraph "Parser Usage"
        StreamMember["Parser::stream_"]
        StreamFromRva["stream_from_rva()"]
        ParseData["parse_* methods"]
    end
    
    BinaryStream --> VectorStream
    BinaryStream --> SpanStream
    
    BinaryStream --> PeekOps
    BinaryStream --> ReadOps
    BinaryStream --> SetPos
    
    StreamMember --> BinaryStream
    StreamFromRva --> SpanStream
    ParseData --> StreamMember
    ParseData --> StreamFromRva
```

Sources: [src/PE/Parser.cpp:67-81](), [include/LIEF/PE/Parser.hpp:177-177](), [src/PE/Parser.cpp:201-288]()

## Address Translation and Section Management

LIEF provides robust mechanisms for translating between Virtual Addresses (VA), Relative Virtual Addresses (RVA), and file offsets.

### Translation Logic

The `PE::Binary` class implements translation logic based on section alignment and file alignment defined in the Optional Header.

| Function | Description |
|---|---|
| `rva_to_offset` | Converts an RVA to a file offset by finding the containing section. [src/PE/Binary.cpp:192-221]() |
| `va_to_offset` | Converts an absolute VA to an offset using `imagebase`. [include/LIEF/PE/Binary.hpp:175-178]() |
| `offset_to_rva` | Converts a file offset to an RVA. [src/PE/Binary.cpp:184-190]() |
| `offset_to_virtual_address` | Converts a file offset to an absolute VA. [src/PE/Binary.cpp:179-182]() |

Sources: [src/PE/Binary.cpp:179-221](), [include/LIEF/PE/Binary.hpp:161-181]()

### Section Management

Sections are represented by the `PE::Section` class. They contain metadata from the `pe_section` header and provide access to raw content.

```mermaid
graph LR
    subgraph "PE::Section Attributes"
        Name["name()"]
        VAddr["virtual_address()"]
        VSize["virtual_size()"]
        Offset["pointerto_raw_data()"]
        Size["sizeof_raw_data()"]
        Chars["characteristics()"]
    end
    
    subgraph "Content Access"
        Content["content()"]
        Padding["padding()"]
        Edit["edit()"]
    end
```

Sources: [include/LIEF/PE/Section.hpp:46-231](), [src/PE/Section.cpp:71-110]()

## Reconstruction Pipeline (Builder)

The `PE::Builder` class is responsible for taking a modified `PE::Binary` and reconstructing a valid PE file.

### Builder Execution Flow

```mermaid
graph TD
    Start["Builder::build()"] --> TLS["build_tls()"]
    TLS --> RSRC["build_resources()"]
    RSRC --> RELOC["build_relocations()"]
    RELOC --> IMP["build_imports()"]
    IMP --> EXP["build_exports()"]
    EXP --> CONF["build_load_config()"]
    CONF --> DEBUG["build_debug_info()"]
    DEBUG --> HEADERS["build(Headers)"]
    HEADERS --> SECTIONS["build(Sections)"]
    SECTIONS --> Finish["write(filename/ostream)"]
```

Sources: [src/PE/Builder.cpp:69-177](), [src/PE/Builder.tcc:34-97]()

### Builder Configuration

The reconstruction can be fine-tuned using `Builder::config_t`, allowing users to enable or disable the rebuilding of specific components like imports, relocations, or resources.

Sources: [src/PE/Builder.cpp:73-135](), [include/LIEF/PE/Builder.hpp:43-65]()

## Layout Verification

LIEF includes a `LayoutChecker` utility used internally to verify the consistency of the PE structure (e.g., header alignment, section bounds, and machine architecture compatibility).

| Check | Description |
|---|---|
| `check_dos_header` | Validates MZ magic and `e_lfanew` alignment/bounds. |
| `check_header` | Validates machine type and section counts. |
| `check_opt_header` | Validates alignment and DLL characteristics (NX, DynamicBase). |
| `check_sections` | Validates section ranges and overlaps. |

Sources: [src/PE/layout_check.cpp:34-260]()

---

# Page: PE Resources Management

# PE Resources Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/PE/objects/pyRelocationEntry.cpp](api/python/src/PE/objects/pyRelocationEntry.cpp)
- [include/LIEF/COFF/Symbol.hpp](include/LIEF/COFF/Symbol.hpp)
- [include/LIEF/PE/RelocationEntry.hpp](include/LIEF/PE/RelocationEntry.hpp)
- [include/LIEF/PE/ResourceData.hpp](include/LIEF/PE/ResourceData.hpp)
- [include/LIEF/PE/ResourceDirectory.hpp](include/LIEF/PE/ResourceDirectory.hpp)
- [include/LIEF/PE/ResourceNode.hpp](include/LIEF/PE/ResourceNode.hpp)
- [include/LIEF/PE/ResourcesManager.hpp](include/LIEF/PE/ResourcesManager.hpp)
- [include/LIEF/PE/exceptions_info/UnwindCodeX64.hpp](include/LIEF/PE/exceptions_info/UnwindCodeX64.hpp)
- [include/LIEF/PE/hash.hpp](include/LIEF/PE/hash.hpp)
- [include/LIEF/PE/json.hpp](include/LIEF/PE/json.hpp)
- [include/LIEF/PE/utils.hpp](include/LIEF/PE/utils.hpp)
- [src/PE/RelocationEntry.cpp](src/PE/RelocationEntry.cpp)
- [src/PE/ResourceData.cpp](src/PE/ResourceData.cpp)
- [src/PE/ResourceDirectory.cpp](src/PE/ResourceDirectory.cpp)
- [src/PE/ResourceNode.cpp](src/PE/ResourceNode.cpp)
- [src/PE/ResourcesManager.cpp](src/PE/ResourcesManager.cpp)
- [src/PE/hash.cpp](src/PE/hash.cpp)
- [src/PE/json.cpp](src/PE/json.cpp)
- [src/PE/layout_check.cpp](src/PE/layout_check.cpp)
- [src/PE/resources/ResourceIcon.cpp](src/PE/resources/ResourceIcon.cpp)
- [src/PE/utils.cpp](src/PE/utils.cpp)
- [src/PE/utils/ordinals_lookup_tables_std/libraries_table.hpp](src/PE/utils/ordinals_lookup_tables_std/libraries_table.hpp)
- [tests/pe/test_builder.py](tests/pe/test_builder.py)
- [tests/pe/test_pe.py](tests/pe/test_pe.py)
- [tests/pe/test_resources.py](tests/pe/test_resources.py)

</details>



This document covers the PE Resources Management system in LIEF, which provides a high-level API for manipulating Windows PE resource trees. The `ResourcesManager` class offers enhanced functionality for accessing and modifying specific resource types like manifests, icons, version information, dialogs, and string tables. For general PE binary representation and parsing, see [PE Binary Representation](). For PE security features, see [PE Security & Authenticode]().

## Architecture Overview

The PE Resources Management system sits atop the lower-level resource tree parsing to provide type-specific resource handling. The core of the system is the `ResourcesManager` which wraps a root `ResourceNode`.

Title: PE Resource Management Architecture
```mermaid
graph TB
    subgraph "PE Binary System"
        PEBinary["LIEF::PE::Binary"]
        ResourceTree["LIEF::PE::ResourceNode Tree"]
        ResourceDirectory["LIEF::PE::ResourceDirectory"]
        ResourceData["LIEF::PE::ResourceData"]
    end

    subgraph "Resources Manager Layer"
        ResourcesManager["LIEF::PE::ResourcesManager"]
        TypeEnum["ResourcesManager::TYPE Enumeration"]
        ManifestAPI["manifest()"]
        IconsAPI["icons()"]
        VersionAPI["version()"]
        DialogsAPI["dialogs()"]
        StringTableAPI["string_table()"]
        AcceleratorAPI["accelerator()"]
        HtmlAPI["html()"]
    end

    subgraph "Resource Type Handlers"
        ResourceIcon["LIEF::PE::ResourceIcon"]
        ResourceVersion["LIEF::PE::ResourceVersion"]
        ResourceDialog["LIEF::PE::ResourceDialog"]
        ResourceAccelerator["LIEF::PE::ResourceAccelerator"]
        StringEntry["ResourcesManager::string_entry_t"]
    end

    subgraph "Serialization Support"
        JsonVisitor["LIEF::PE::JsonVisitor"]
        HashSupport["LIEF::PE::Hash::visit()"]
        PrintTree["ResourcesManager::print_tree()"]
    end

    PEBinary -- "resources()" --> ResourceTree
    ResourceTree --> ResourceDirectory
    ResourceTree --> ResourceData
    PEBinary -- "resources_manager()" --> ResourcesManager

    ResourcesManager --> TypeEnum [include/LIEF/PE/ResourcesManager.hpp:43-65]()
    ResourcesManager --> ManifestAPI [src/PE/ResourcesManager.cpp:87-103]()
    ResourcesManager --> IconsAPI [src/PE/ResourcesManager.cpp:161-173]()
    ResourcesManager --> VersionAPI [src/PE/ResourcesManager.cpp:137-159]()
    ResourcesManager --> DialogsAPI [src/PE/ResourcesManager.cpp:417-427]()
    ResourcesManager --> StringTableAPI [src/PE/ResourcesManager.cpp:435-468]()
    ResourcesManager --> AcceleratorAPI [src/PE/ResourcesManager.cpp:476-490]()
    ResourcesManager --> HtmlAPI [src/PE/ResourcesManager.cpp:498-512]()

    ManifestAPI --> ResourceData [src/PE/ResourcesManager.cpp:94-101]()
    IconsAPI --> ResourceIcon [src/PE/ResourcesManager.cpp:162-162]()
    VersionAPI --> ResourceVersion [src/PE/ResourcesManager.cpp:153-155]()
    DialogsAPI --> ResourceDialog [src/PE/ResourcesManager.cpp:421-423]()
    StringTableAPI --> StringEntry [include/LIEF/PE/ResourcesManager.hpp:78-98]()
    AcceleratorAPI --> ResourceAccelerator [src/PE/ResourcesManager.cpp:476-490]()
    HtmlAPI --> ResourceData [src/PE/ResourcesManager.cpp:505-505]()

    ResourcesManager --> JsonVisitor [src/PE/json.cpp:193-200]()
    ResourcesManager --> HashSupport
```
Sources: [src/PE/ResourcesManager.cpp:38-160](), [include/LIEF/PE/ResourcesManager.hpp:37-224](), [src/PE/ResourceNode.cpp:37-205](), [src/PE/json.cpp:193-200]()

## Resource Type System

The `ResourcesManager` uses a strongly-typed enumeration to identify standard Windows resource types, mapping directly to the IDs found in the first level of the resource tree.

Title: Resource Type Mapping
```mermaid
graph LR
    subgraph "ResourcesManager::TYPE"
        CURSOR["CURSOR = 1"]
        BITMAP["BITMAP = 2"]
        ICON["ICON = 3"]
        MENU["MENU = 4"]
        DIALOG["DIALOG = 5"]
        STRING["STRING = 6"]
        ACCELERATOR["ACCELERATOR = 9"]
        GROUP_ICON["GROUP_ICON = 14"]
        VERSION["VERSION = 16"]
        MANIFEST["MANIFEST = 24"]
        HTML["HTML = 23"]
    end

    subgraph "Core Logic"
        GetNodeType["ResourcesManager::get_node_type(TYPE)"]
        GetTypes["ResourcesManager::get_types()"]
        HasType["ResourcesManager::has_type(TYPE)"]
    end

    ICON --> GetNodeType
    MANIFEST --> GetNodeType
    VERSION --> GetNodeType
    HTML --> GetNodeType
    ACCELERATOR --> GetNodeType
    STRING --> GetNodeType
    DIALOG --> GetNodeType

    GetNodeType --> GetTypes [src/PE/ResourcesManager.cpp:72-85]()
    GetTypes --> HasType [include/LIEF/PE/ResourcesManager.hpp:139-141]()
```
Sources: [include/LIEF/PE/ResourcesManager.hpp:43-65](), [src/PE/ResourcesManager.cpp:40-52](), [src/PE/ResourcesManager.cpp:58-70]()

## Core Resource Management Functions

### Manifest Handling
The manifest system provides access to application manifests embedded as `RT_MANIFEST` (ID 24) resources. It specifically targets the data node at the path `RT_MANIFEST -> ID 1 -> ID [Lang]`.

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `has_manifest()` | Check for manifest presence | Calls `get_node_type(TYPE::MANIFEST)` [include/LIEF/PE/ResourcesManager.hpp:144-146]() |
| `manifest()` | Get manifest content | Traverses `root->safe_get_at(0).safe_get_at(0)` [src/PE/ResourcesManager.cpp:87-103]() |
| `manifest(const std::string&)` | Set manifest content | Creates missing nodes (L1, L2, L3) if needed [src/PE/ResourcesManager.cpp:105-135]() |

Sources: [src/PE/ResourcesManager.cpp:87-135](), [include/LIEF/PE/ResourcesManager.hpp:143-154]()

### Icon Management
Icon management handles both `RT_ICON` (pixels) and `RT_GROUP_ICON` (metadata/directory) resources. A `ResourceIcon` is reconstructed by matching group entries to their corresponding data nodes. The `change_icon` method allows replacing an existing icon with a new one [include/LIEF/PE/ResourcesManager.hpp:174-174]().

Title: Icon Reconstruction Logic
```mermaid
graph TD
    subgraph "Resource Tree"
        GRP_ICON_DIR["RT_GROUP_ICON (L1)"]
        ICON_DIR["RT_ICON (L1)"]
    end

    subgraph "Internal Parsing"
        Header["details::pe_resource_icon_dir"]
        Entry["details::pe_resource_icon_group"]
        Pixels["ResourceData::content()"]
    end

    GRP_ICON_DIR --> Header [src/PE/ResourcesManager.cpp:191-198]()
    Header --> Entry [src/PE/ResourcesManager.cpp:211-216]()
    Entry -- "entry.ID" --> ICON_DIR [src/PE/ResourcesManager.cpp:232-242]()
    ICON_DIR --> Pixels [src/PE/ResourcesManager.cpp:258-258]()
    Pixels --> FinalIcon["LIEF::PE::ResourceIcon"]
```
Sources: [src/PE/ResourcesManager.cpp:161-415](), [src/PE/resources/ResourceIcon.cpp:31-50](), [include/LIEF/PE/ResourcesManager.hpp:174-174]()

### Version Information
Processes `RT_VERSION` resources. The manager iterates through children of the Version node and parses the `ResourceData` content into `ResourceVersion` objects, which contain `VS_FIXEDFILEINFO` and string/variable info blocks.

Sources: [src/PE/ResourcesManager.cpp:137-159](), [src/PE/resources/ResourceVersion.cpp:32-75]()

### Dialogs
The `ResourcesManager::dialogs()` method provides access to `RT_DIALOG` resources. It returns an iterator over `ResourceDialog` objects, which can be either `ResourceDialogRegular` or `ResourceDialogExtended` [include/LIEF/PE/ResourcesManager.hpp:67-68]().

Sources: [include/LIEF/PE/ResourcesManager.hpp:177-182](), [src/PE/ResourcesManager.cpp:417-427]()

### String Table
The `ResourcesManager::string_table()` method extracts strings from `RT_STRING` resources. These strings are organized into blocks of 16 strings, and each string has an associated ID. The `string_entry_t` struct represents an entry in this table [include/LIEF/PE/ResourcesManager.hpp:78-98]().

Sources: [include/LIEF/PE/ResourcesManager.hpp:185-190](), [src/PE/ResourcesManager.cpp:435-468]()

### Accelerators
The `ResourcesManager::accelerator()` method provides access to `RT_ACCELERATOR` resources. It returns an iterator over `ResourceAccelerator` objects [include/LIEF/PE/ResourcesManager.hpp:201-206]().

Sources: [include/LIEF/PE/ResourcesManager.hpp:201-206](), [src/PE/ResourcesManager.cpp:476-490]()

### HTML Resources
The `ResourcesManager::html()` method extracts HTML content from `RT_HTML` resources. It returns a vector of strings, where each string represents an HTML resource [include/LIEF/PE/ResourcesManager.hpp:193-198]().

Sources: [include/LIEF/PE/ResourcesManager.hpp:193-198](), [src/PE/ResourcesManager.cpp:498-512]()

## Resource Tree Implementation

The resource system is built on a tree of `ResourceNode` objects, which can be either `ResourceDirectory` or `ResourceData`.

| Class | Role | Key Attributes |
|-------|------|----------------|
| `ResourceNode` | Base class for tree entries | `id`, `name`, `depth` [include/LIEF/PE/ResourceNode.hpp:46-109]() |
| `ResourceDirectory` | Branch node (directory table) | `characteristics`, `time_date_stamp` [include/LIEF/PE/ResourceDirectory.hpp:33-96]() |
| `ResourceData` | Leaf node (actual data) | `content`, `code_page`, `offset` [include/LIEF/PE/ResourceData.hpp:33-88]() |

### Parsing Process
The `TreeParser` (internal to `ResourceNode.cpp`) recursively traverses the resource directory tables:
1.  Reads `pe_resource_directory_table` [src/PE/ResourceNode.cpp:54-57]().
2.  Iterates through `pe_resource_directory_entries` [src/PE/ResourceNode.cpp:104-109]().
3.  If entry is a directory (high bit of RVA set), recurses [src/PE/ResourceNode.cpp:176-202]().
4.  If entry is data, creates a `ResourceData` node [src/PE/ResourceNode.cpp:134-175]().

Sources: [src/PE/ResourceNode.cpp:37-205](), [include/LIEF/PE/ResourceNode.hpp:46-160]()

## JSON Serialization

The `ResourcesManager` and its associated resource types support serialization via `JsonVisitor`.

*   **Manifest**: Serialized as a string, with non-ASCII characters escaped using `escape_non_ascii` [src/PE/json.cpp:33-45]().
*   **Icons/Dialogs/Version/String Table/Accelerators/HTML**: Iterated and visited individually to build a structured JSON representation of the resource manager state [src/PE/json.cpp:522-587]().

Sources: [src/PE/json.cpp:154-166](), [src/PE/json.cpp:522-587]()

## Hash and Visitor Support

The system implements the Visitor pattern to allow external operations like hashing without modifying the resource classes.

*   `Hash::visit(const Binary&)` triggers processing of the resource tree if present [src/PE/hash.cpp:30-57]().
*   `ResourcesManager::accept` allows a visitor to process the high-level managed view of resources [include/LIEF/PE/ResourcesManager.hpp:211-211]()

Sources: [src/PE/hash.cpp:291-306](), [include/LIEF/PE/ResourcesManager.hpp:211-211]()

---

# Page: PE Security & Authenticode

# PE Security & Authenticode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [api/python/CMakeLists.txt](api/python/CMakeLists.txt)
- [api/python/examples/dwarf_editor.py](api/python/examples/dwarf_editor.py)
- [api/python/examples/runtime_linux.py](api/python/examples/runtime_linux.py)
- [api/python/src/Abstract/pySection.cpp](api/python/src/Abstract/pySection.cpp)
- [api/python/src/MachO/objects/pyRelocation.cpp](api/python/src/MachO/objects/pyRelocation.cpp)
- [api/python/src/PE/objects/pyDataDirectory.cpp](api/python/src/PE/objects/pyDataDirectory.cpp)
- [api/python/src/PE/objects/signature/pyContentInfo.cpp](api/python/src/PE/objects/signature/pyContentInfo.cpp)
- [api/python/src/PE/objects/signature/pySignature.cpp](api/python/src/PE/objects/signature/pySignature.cpp)
- [api/python/src/pyErr.hpp](api/python/src/pyErr.hpp)
- [api/python/src/pySafeString.hpp](api/python/src/pySafeString.hpp)
- [api/python/src/typing.hpp](api/python/src/typing.hpp)
- [api/python/src/typing/InputParser.hpp](api/python/src/typing/InputParser.hpp)
- [cmake/LIEFDependencies.cmake](cmake/LIEFDependencies.cmake)
- [cmake/LIEFOptions.cmake](cmake/LIEFOptions.cmake)
- [doc/code/python/coff.py](doc/code/python/coff.py)
- [doc/code/python/elf.py](doc/code/python/elf.py)
- [doc/code/python/macho.py](doc/code/python/macho.py)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [include/LIEF/ELF.hpp](include/LIEF/ELF.hpp)
- [include/LIEF/MachO/VersionMin.hpp](include/LIEF/MachO/VersionMin.hpp)
- [include/LIEF/PE.hpp](include/LIEF/PE.hpp)
- [include/LIEF/PE/DataDirectory.hpp](include/LIEF/PE/DataDirectory.hpp)
- [include/LIEF/PE/signature/Attribute.hpp](include/LIEF/PE/signature/Attribute.hpp)
- [include/LIEF/PE/signature/ContentInfo.hpp](include/LIEF/PE/signature/ContentInfo.hpp)
- [include/LIEF/PE/signature/GenericContent.hpp](include/LIEF/PE/signature/GenericContent.hpp)
- [include/LIEF/PE/signature/Signature.hpp](include/LIEF/PE/signature/Signature.hpp)
- [include/LIEF/PE/signature/SignatureParser.hpp](include/LIEF/PE/signature/SignatureParser.hpp)
- [include/LIEF/PE/signature/SignerInfo.hpp](include/LIEF/PE/signature/SignerInfo.hpp)
- [include/LIEF/PE/signature/SpcIndirectData.hpp](include/LIEF/PE/signature/SpcIndirectData.hpp)
- [include/LIEF/PE/signature/attributes/ContentType.hpp](include/LIEF/PE/signature/attributes/ContentType.hpp)
- [include/LIEF/PE/signature/attributes/GenericType.hpp](include/LIEF/PE/signature/attributes/GenericType.hpp)
- [include/LIEF/PE/signature/attributes/MsSpcNestedSignature.hpp](include/LIEF/PE/signature/attributes/MsSpcNestedSignature.hpp)
- [include/LIEF/PE/signature/attributes/MsSpcStatementType.hpp](include/LIEF/PE/signature/attributes/MsSpcStatementType.hpp)
- [include/LIEF/PE/signature/attributes/PKCS9AtSequenceNumber.hpp](include/LIEF/PE/signature/attributes/PKCS9AtSequenceNumber.hpp)
- [include/LIEF/PE/signature/attributes/PKCS9CounterSignature.hpp](include/LIEF/PE/signature/attributes/PKCS9CounterSignature.hpp)
- [include/LIEF/PE/signature/attributes/PKCS9MessageDigest.hpp](include/LIEF/PE/signature/attributes/PKCS9MessageDigest.hpp)
- [include/LIEF/PE/signature/attributes/PKCS9SigningTime.hpp](include/LIEF/PE/signature/attributes/PKCS9SigningTime.hpp)
- [include/LIEF/PE/signature/attributes/SpcSpOpusInfo.hpp](include/LIEF/PE/signature/attributes/SpcSpOpusInfo.hpp)
- [include/LIEF/PE/signature/x509.hpp](include/LIEF/PE/signature/x509.hpp)
- [include/LIEF/config.h.in](include/LIEF/config.h.in)
- [include/LIEF/iterators.hpp](include/LIEF/iterators.hpp)
- [prek.toml](prek.toml)
- [src/DEX/Header.cpp](src/DEX/Header.cpp)
- [src/PE/DataDirectory.cpp](src/PE/DataDirectory.cpp)
- [src/PE/signature/Attribute.cpp](src/PE/signature/Attribute.cpp)
- [src/PE/signature/ContentInfo.cpp](src/PE/signature/ContentInfo.cpp)
- [src/PE/signature/GenericContent.cpp](src/PE/signature/GenericContent.cpp)
- [src/PE/signature/RsaInfo.cpp](src/PE/signature/RsaInfo.cpp)
- [src/PE/signature/Signature.cpp](src/PE/signature/Signature.cpp)
- [src/PE/signature/SignatureParser.cpp](src/PE/signature/SignatureParser.cpp)
- [src/PE/signature/SpcIndirectData.cpp](src/PE/signature/SpcIndirectData.cpp)
- [src/PE/signature/attributes/PKCS9MessageDigest.cpp](src/PE/signature/attributes/PKCS9MessageDigest.cpp)
- [src/PE/signature/x509.cpp](src/PE/signature/x509.cpp)
- [src/messages.hpp](src/messages.hpp)
- [src/visitors/hash.cpp](src/visitors/hash.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/macho/test_dyld_chained.py](tests/macho/test_dyld_chained.py)
- [tests/pe/test_authenticode.py](tests/pe/test_authenticode.py)
- [tests/pe/test_imphash.py](tests/pe/test_imphash.py)

</details>



## Purpose and Scope

This document covers LIEF's comprehensive support for PE (Portable Executable) digital signatures and Microsoft Authenticode verification. The system provides functionality to parse, validate, and analyze cryptographic signatures embedded in Windows executables, including X.509 certificate chains, PKCS#7/CMS signature structures, and various Microsoft-specific extensions. LIEF's implementation allows for both high-level verification and deep inspection of the underlying ASN.1 structures.

For general PE format support, see [PE Format Support](#4). For PE resource management, see [PE Resources Management](#4.2).

## Architecture Overview

PE Authenticode support in LIEF is built around several interconnected components that handle signature parsing, certificate validation, and cryptographic verification. The core logic is implemented in C++ with extensive bindings for Python and other languages.

### Core System Architecture

The architecture bridges high-level PE binary concepts with low-level cryptographic primitives provided by mbedTLS and LIEF's own ASN.1/Stream processing.

```mermaid
graph TB
    subgraph "PE Binary Processing"
        PEBinary["LIEF::PE::Binary"]
        Signatures["signatures[]"]
        PEBinary --> Signatures
    end
    
    subgraph "Signature Structure"
        Signature["LIEF::PE::Signature"]
        ContentInfo["LIEF::PE::ContentInfo"]
        SpcIndirectData["LIEF::PE::SpcIndirectData"]
        Certificates["LIEF::PE::x509[]"]
        Signers["LIEF::PE::SignerInfo[]"]
        
        Signature --> ContentInfo
        Signature --> Certificates
        Signature --> Signers
        ContentInfo --> SpcIndirectData
    end
    
    subgraph "Certificate Management"
        X509["LIEF::PE::x509"]
        RSAInfo["LIEF::PE::RsaInfo"]
        VerificationFlags["LIEF::PE::x509::VERIFICATION_FLAGS"]
        
        X509 --> RSAInfo
        X509 --> VerificationFlags
    end
    
    subgraph "Cryptographic Support"
        Algorithms["LIEF::PE::ALGORITHMS"]
        ASN1Reader["LIEF::ASN1Reader"]
        MbedTLS["mbedtls_x509_crt"]
        
        Algorithms --> ASN1Reader
        X509 --> MbedTLS
    end
    
    Signatures --> Signature
    Certificates --> X509
    Signers --> X509
```

Sources: [include/LIEF/PE/signature/Signature.hpp:39-43](), [src/PE/signature/SignatureParser.cpp:109-122](), [src/PE/signature/x509.cpp:35-40]()

### Verification Process Flow

The verification process involves checking the integrity of the binary (Authentihash) and the validity of the cryptographic container.

```mermaid
graph TD
    PEFile["LIEF::PE::Binary"] --> ParseSignatures["SignatureParser::parse()"]
    ParseSignatures --> SignatureList["std::vector&lt;Signature&gt;"]
    
    SignatureList --> VerifySignature["Binary::verify_signature()"]
    VerifySignature --> ComputeAuthentihash["Binary::authentihash()"]
    VerifySignature --> SignatureCheck["Signature::check()"]
    
    SignatureCheck --> CertVerification["x509::verify()"]
    SignatureCheck --> AttributeValidation["SignerInfo::get_auth_attribute()"]
    
    ComputeAuthentihash --> HashComparison["Compare with ContentInfo::digest()"]
    
    HashComparison --> VerificationResult["VERIFICATION_FLAGS"]
    
    VerificationResult --> OK["VERIFICATION_FLAGS::OK"]
    VerificationResult --> BadDigest["VERIFICATION_FLAGS::BAD_DIGEST"]
    VerificationResult --> CertExpired["VERIFICATION_FLAGS::CERT_EXPIRED"]
```

Sources: [include/LIEF/PE/signature/Signature.hpp:160-180](), [src/PE/signature/Signature.cpp:73-100](), [src/PE/signature/SignatureParser.cpp:69-82]()

## Core Components

### PE Signature Structure

The `LIEF::PE::Signature` class is the main interface for the PKCS #7 signature scheme. It encapsulates the versioning, digest algorithms, and the content info which holds the actual file hash.

| Component | Type | Description |
|-----------|------|-------------|
| `version` | `uint32_t` | Usually 1 for Authenticode [include/LIEF/PE/signature/Signature.hpp:124-126]() |
| `digest_algorithm` | `ALGORITHMS` | Algorithm used to digest the file [include/LIEF/PE/signature/Signature.hpp:131-133]() |
| `content_info` | `ContentInfo` | Wraps the `SpcIndirectData` [include/LIEF/PE/signature/Signature.hpp:136-138]() |
| `certificates` | `it_crt` | Iterator over embedded x509 certificates [include/LIEF/PE/signature/Signature.hpp:141-147]() |
| `signers` | `it_signers_t` | Iterator over `SignerInfo` structures [include/LIEF/PE/signature/Signature.hpp:150-156]() |

Sources: [include/LIEF/PE/signature/Signature.hpp:39-188](), [src/PE/signature/Signature.cpp:39-44]()

### X.509 Certificate Handling

LIEF provides a wrapper around X.509 certificates, allowing for extraction of metadata and verification against CA bundles.

```mermaid
graph TB
    subgraph "LIEF::PE::x509"
        Version["version()"]
        SerialNumber["serial_number()"]
        Issuer["issuer()"]
        Subject["subject()"]
        Validity["valid_from() / valid_to()"]
    end
    
    subgraph "Cryptographic Data"
        KeyType["key_type()"]
        RSAInfo["rsa_info()"]
        Raw["raw()"]
    end
    
    subgraph "Verification"
        CheckSig["check_signature()"]
        VerifyCert["verify(const x509& ca)"]
        IsTrusted["is_trusted_by(const certificates_t& ca_list)"]
    end
    
    LIEF::PE::x509 --> KeyType
    LIEF::PE::x509 --> CheckSig
```

Sources: [include/LIEF/PE/signature/x509.hpp:43-165](), [src/PE/signature/x509.cpp:379-451]()

## Cryptographic Algorithms

### Supported Hash Algorithms

LIEF supports the standard algorithms used in Authenticode through the `LIEF::PE::ALGORITHMS` enum. These are mapped to internal hash functions and mbedTLS primitives.

| LIEF Algorithm | OID Mapping (Example) |
|----------------|-----------------------|
| `MD5` | `1.2.840.113549.2.5` |
| `SHA_1` | `1.3.14.3.2.26` |
| `SHA_256` | `2.16.840.1.101.3.4.2.1` |
| `SHA_512` | `2.16.840.1.101.3.4.2.3` |

Sources: [tests/pe/test_authenticode.py:23-33](), [src/PE/signature/OIDToString.cpp:66-73](), [include/LIEF/PE/signature/Signature.hpp:47-51]()

## Verification Logic

### Authentihash Computation

The `authentihash` is a specific hash of the PE file that excludes the checksum, the `IMAGE_DIRECTORY_ENTRY_SECURITY` entry in the Data Directory, and the signature itself. LIEF provides helper methods for these computations:

* `Binary::authentihash(ALGORITHMS algo)`: General computation.
* `Binary::authentihash_sha256()`: Shortcut for SHA-256.

Sources: [tests/pe/test_authenticode.py:23-33]()

### Signature Validation (`Signature::check`)

The `check()` function performs the following steps to validate a signature container:
1. Verifies that the `digest_algorithm` is consistent across `Signature`, `ContentInfo`, and `SignerInfo`.
2. Locates the signer's certificate in the embedded certificate list.
3. Validates the `encrypted_digest` (the actual signature) against the hash of the authenticated attributes (if present) or the `ContentInfo` digest.
4. Validates authenticated attributes like `PKCS9_MESSAGE_DIGEST`.
5. Checks the validity of the counter-signature (timestamp) if present.

Sources: [include/LIEF/PE/signature/Signature.hpp:160-180](), [src/PE/signature/Signature.cpp:73-154]()

## Attribute Hierarchy

Authenticode signatures rely heavily on PKCS #9 attributes. LIEF parses these into a class hierarchy.

### Attribute Classes

```mermaid
graph TD
    Attribute["LIEF::PE::Attribute"]
    ContentType["LIEF::PE::ContentType"]
    MsCounterSign["LIEF::PE::MsCounterSign"]
    PKCS9MessageDigest["LIEF::PE::PKCS9MessageDigest"]
    PKCS9SigningTime["LIEF::PE::PKCS9SigningTime"]
    SpcSpOpusInfo["LIEF::PE::SpcSpOpusInfo"]
    
    Attribute --> ContentType
    Attribute --> MsCounterSign
    Attribute --> PKCS9MessageDigest
    Attribute --> PKCS9SigningTime
    Attribute --> SpcSpOpusInfo
```

Sources: [src/PE/signature/SignatureParser.cpp:38-51](), [include/LIEF/PE/signature/Attribute.hpp:31-40]()

### Authenticated vs Unauthenticated Attributes

*   **Authenticated Attributes**: Included in the signature calculation. Examples: `ContentType`, `PKCS9MessageDigest`, `SpcSpOpusInfo`.
*   **Unauthenticated Attributes**: Appended after the signature. Primarily used for `MsCounterSign` (timestamps).

Sources: [tests/pe/test_authenticode.py:91-114](), [src/PE/signature/Signature.cpp:73-85]()

## API Usage Examples

### Verifying a PE Signature (Python)

```python
import lief

pe = lief.PE.parse("my_app.exe")
if pe.signatures:
    # High-level verification
    is_valid = pe.verify_signature()
    print(f"Signature valid: {is_valid == lief.PE.Signature.VERIFICATION_FLAGS.OK}")

    # Inspect first signature
    sig = pe.signatures[0]
    print(f"Digest Algorithm: {sig.digest_algorithm}")
    for cert in sig.certificates:
        print(f"Certificate: {cert.subject} (Serial: {cert.serial_number.hex()})")
```

Sources: [tests/pe/test_authenticode.py:163-168]()

### Working with Certificates

```python
# Parse a CA bundle to verify trust
ca_certs = lief.PE.x509.parse("cacert.pem")
signer_cert = pe.signatures[0].signers[0].cert

status = signer_cert.is_trusted_by(ca_certs)
if status == lief.PE.x509.VERIFICATION_FLAGS.OK:
    print("Signer is trusted by CA bundle")
```

Sources: [tests/pe/test_authenticode.py:113-114](), [include/LIEF/PE/signature/x509.hpp:165-166]()

---

# Page: Mach-O Format Support

# Mach-O Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/MachO/objects/pyBinary.cpp](api/python/src/MachO/objects/pyBinary.cpp)
- [api/python/src/MachO/objects/pyParserConfig.cpp](api/python/src/MachO/objects/pyParserConfig.cpp)
- [include/LIEF/COFF/Parser.hpp](include/LIEF/COFF/Parser.hpp)
- [include/LIEF/MachO/Binary.hpp](include/LIEF/MachO/Binary.hpp)
- [include/LIEF/MachO/BinaryParser.hpp](include/LIEF/MachO/BinaryParser.hpp)
- [include/LIEF/MachO/Builder.hpp](include/LIEF/MachO/Builder.hpp)
- [include/LIEF/MachO/DyldInfo.hpp](include/LIEF/MachO/DyldInfo.hpp)
- [include/LIEF/MachO/Parser.hpp](include/LIEF/MachO/Parser.hpp)
- [include/LIEF/MachO/ParserConfig.hpp](include/LIEF/MachO/ParserConfig.hpp)
- [include/LIEF/MachO/ThreadCommand.hpp](include/LIEF/MachO/ThreadCommand.hpp)
- [include/LIEF/endianness_support.hpp](include/LIEF/endianness_support.hpp)
- [src/COFF/Parser.cpp](src/COFF/Parser.cpp)
- [src/MachO/Binary.cpp](src/MachO/Binary.cpp)
- [src/MachO/BinaryParser.cpp](src/MachO/BinaryParser.cpp)
- [src/MachO/BinaryParser.tcc](src/MachO/BinaryParser.tcc)
- [src/MachO/Builder.cpp](src/MachO/Builder.cpp)
- [src/MachO/Builder.tcc](src/MachO/Builder.tcc)
- [src/MachO/CMakeLists.txt](src/MachO/CMakeLists.txt)
- [src/MachO/DyldInfo.cpp](src/MachO/DyldInfo.cpp)
- [src/MachO/Parser.cpp](src/MachO/Parser.cpp)
- [src/MachO/ParserConfig.cpp](src/MachO/ParserConfig.cpp)
- [src/MachO/Structures.hpp](src/MachO/Structures.hpp)
- [src/MachO/ThreadCommand.cpp](src/MachO/ThreadCommand.cpp)
- [src/MachO/dyld_opcodes.hpp](src/MachO/dyld_opcodes.hpp)
- [src/MachO/endianness_support.cpp](src/MachO/endianness_support.cpp)
- [src/MachO/layout_check.cpp](src/MachO/layout_check.cpp)
- [src/PE/LoadConfigurations/DynamicRelocation/DynamicFixupARM64X.cpp](src/PE/LoadConfigurations/DynamicRelocation/DynamicFixupARM64X.cpp)
- [tests/coff/test_coff_strings.py](tests/coff/test_coff_strings.py)
- [tests/macho/test_builder.py](tests/macho/test_builder.py)
- [tests/macho/test_generic.py](tests/macho/test_generic.py)
- [tests/macho/test_issues.py](tests/macho/test_issues.py)

</details>



LIEF provides comprehensive support for parsing, analyzing, and modifying Mach-O binaries—the native executable format for Apple operating systems including macOS, iOS, tvOS, and watchOS. The implementation centers around the `MachO::Binary` class and uses template-based parsing and building systems to handle both 32-bit and 64-bit architectures across single and fat (universal) binaries.

## Core Architecture

LIEF's Mach-O support is built around several key classes that handle different aspects of the format. The system is designed to handle the complexities of the Mach-O layout, including the load command table and the `__LINKEDIT` segment.

### Mach-O Binary Structure in LIEF
```mermaid
graph TD
    subgraph "Binary Class Structure [src/MachO/Binary.cpp]"
        Binary["MachO::Binary"]
        Header["Header [header_]"]
        Commands["commands_ [vector<unique_ptr<LoadCommand>>]"]
        Segments["segments_cache_ [vector<SegmentCommand*>]"]
        Sections["sections_cache_ [vector<Section*>]"]
        Symbols["symbols_ [vector<unique_ptr<Symbol>>]"]
        Libraries["libraries_cache_ [vector<DylibCommand*>]"]
        
        Binary --> Header
        Binary --> Commands
        Binary --> Segments
        Binary --> Sections
        Binary --> Symbols
        Binary --> Libraries
    end
```
Sources: [include/LIEF/MachO/Binary.hpp:117-212](), [src/MachO/Binary.cpp:82-83]()

### Key Classes and Responsibilities
```mermaid
classDiagram
    class "MachO::Binary" {
        +header_ : Header
        +commands_ : commands_t
        +segments_ : segments_cache_t
        +sections_ : sections_cache_t
        +symbols_ : symbols_t
        +write(filename) : void
        +patch_address() : void
        +add(LoadCommand) : LoadCommand*
        +remove(LoadCommand) : bool
    }
    
    class "BinaryParser" {
        +parse~MACHO_T~() : ok_error_t
        +parse_header~MACHO_T~() : ok_error_t
        +parse_load_commands~MACHO_T~() : ok_error_t
        +init_and_parse() : ok_error_t
    }
    
    class "Builder" {
        +build~T~() : ok_error_t
        +build_linkedit~T~() : ok_error_t
        +build_segments~T~() : ok_error_t
        +build_fat() : ok_error_t
    }
    
    class "SegmentCommand" {
        +sections_ : vector~unique_ptr~Section~~
        +content() : span~const uint8_t~
        +virtual_address() : uint64_t
        +file_offset() : uint64_t
    }
    
    BinaryParser --> Binary : creates
    Binary --> Builder : uses
    Binary *-- SegmentCommand : contains
```
Sources: [include/LIEF/MachO/Binary.hpp:102-212](), [include/LIEF/MachO/BinaryParser.hpp:112-143](), [include/LIEF/MachO/Builder.hpp:51-85](), [src/MachO/Binary.cpp:174-196]()

## Template-Based Processing System

LIEF uses a template-based architecture to handle both 32-bit and 64-bit Mach-O files efficiently. The system distinguishes between `details::MachO32` and `details::MachO64` types throughout the parsing and building pipeline, ensuring that word-size differences are handled at compile-time.

### Parser and Builder Pipeline
The `BinaryParser` initiates the process by detecting the magic number and dispatching to the appropriate template specialization. For details on the internal representation and the `fat_offset` handling, see [Mach-O Binary Representation](#5.1).

```mermaid
graph TD
    subgraph "Entry Points [src/MachO/Parser.cpp]"
        ParseFunc["MachO::Parser::parse()"]
        ParseMem["MachO::Parser::parse_from_memory()"]
    end
    
    subgraph "Internal Dispatch [src/MachO/BinaryParser.cpp]"
        BinaryParser["BinaryParser::init_and_parse()"]
        Is64{"is64_?"}
        M32["parse<details::MachO32>()"]
        M64["parse<details::MachO64>()"]
    end
    
    subgraph "Builder Output [src/MachO/Builder.cpp]"
        Builder["Builder::build()"]
        B32["build<details::MachO32>()"]
        B64["build<details::MachO64>()"]
        Raw["Raw Binary / FatBinary"]
    end
    
    ParseFunc --> BinaryParser
    ParseMem --> BinaryParser
    BinaryParser --> Is64
    Is64 -->|No| M32
    Is64 -->|Yes| M64
    
    M32 --> Builder
    M64 --> Builder
    Builder --> B32
    Builder --> B64
    B32 --> Raw
    B64 --> Raw
```
Sources: [src/MachO/BinaryParser.cpp:124-143](), [src/MachO/Builder.cpp:50-52](), [src/MachO/Parser.cpp:58-68](), [src/MachO/Parser.cpp:112-142]()

## Binary Container System

The `MachO::Binary` class uses several container types to organize different components. These are often backed by caches to provide $O(1)$ or $O(\log N)$ access to specific elements like segments or symbols.

| Container | Type | Purpose |
|-----------|------|---------|
| `commands_` | `vector<unique_ptr<LoadCommand>>` | Primary storage for all load commands in file order. |
| `segments_cache_` | `vector<SegmentCommand*>` | Cached pointers to segment commands for fast iteration. |
| `sections_cache_` | `vector<Section*>` | Cached pointers to all sections across all segments. |
| `symbols_` | `vector<unique_ptr<Symbol>>` | Owned collection of symbol table entries. |
| `libraries_cache_` | `vector<DylibCommand*>` | Cached pointers to external library dependencies. |
| `relocations_` | `set<Relocation*, KeyCmp>` | Global set of relocations found in sections and segments. |

Sources: [include/LIEF/MachO/Binary.hpp:117-202](), [src/MachO/Binary.cpp:77-83]()

## Binary Modification System

LIEF provides extensive methods for modifying Mach-O files. This includes patching content, adding/removing load commands, and extending sections. For a deep dive into how segments and load commands are managed during modification, see [Mach-O Load Commands & Segments](#5.2).

### Key Modification Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add(LoadCommand)` | Appends a new load command and ensures space in the header. | [src/MachO/Binary.cpp:928-981]() |
| `remove(LoadCommand)` | Removes a command and updates the header counts. | [src/MachO/Binary.cpp:1016-1064]() |
| `patch_address()` | Overwrites data at a specific virtual address. | [src/MachO/Binary.cpp:96-172]() |
| `shift(size_t)` | Low-level mechanism to shift binary content for extra space. | [src/MachO/Binary.cpp:846-926]() |
| `ensure_command_space()` | Checks if there is enough padding for new load commands. | [src/MachO/Binary.cpp:783-844]() |

Sources: [src/MachO/Binary.cpp:96-172](), [src/MachO/Binary.cpp:783-1064]()

## LINKEDIT and Dynamic Linking

The `__LINKEDIT` segment is a critical part of the Mach-O format, containing the export trie, binding info, and chained fixups. LIEF provides specialized parsers for these structures.

*   **Dyld Info**: Handles classic binding, rebasing, and export opcodes via `DyldInfo`.
*   **Chained Fixups**: Supports the modern `LC_DYLD_CHAINED_FIXUPS` format via `DyldChainedFixups`.
*   **Export Trie**: Parses the trie structure to extract exported symbols via `DyldExportsTrie`.

For details on these features, see [Mach-O Load Commands & Segments](#5.2).

### Parsing Flow for LinkEdit Data
```mermaid
sequenceDiagram
    participant BP as BinaryParser
    participant B as Binary
    participant LE as LinkEdit Segment
    
    BP->>BP: parse_dyldinfo_export()
    BP->>BP: parse_dyldinfo_binds<MACHO_T>()
    BP->>BP: parse_dyld_exports()
    Note over BP: Parsing LC_DYLD_CHAINED_FIXUPS
    BP->>BP: parse_chained_payload<MACHO_T>()
    BP->>B: get_segment("__LINKEDIT")
    B-->>LE: LinkEdit instance
    BP->>LE: Set dyld_ and chained_fixups_ pointers
```
Sources: [src/MachO/BinaryParser.tcc:124-166](), [src/MachO/BinaryParser.tcc:143-154]()

## Fat Binary Support

LIEF supports Apple's "Universal" or "Fat" binary format, which encapsulates multiple Mach-O architectures in a single file. The `MachO::Parser` handles the `fat_header` and `fat_arch` structures to extract individual `MachO::Binary` slices.

*   **Parsing**: `MachO::Parser::parse_fat()` iterates through architectures and invokes `BinaryParser::parse` for each slice using the calculated `offset` and `size`.
*   **Building**: `MachO::Builder::build_fat()` assembles multiple binaries back into a universal file, handling alignment and offsets.

Sources: [src/MachO/Parser.cpp:177-220](), [src/MachO/Builder.cpp:212-238]()

## Related Pages
- [Mach-O Binary Representation](#5.1) — Details on the `Binary` class, symbol management, and the `Builder` architecture.
- [Mach-O Load Commands & Segments](#5.2) — Details on segment memory layout, `DyldInfo`, and modern chained fixups.

---

# Page: Mach-O Binary Representation

# Mach-O Binary Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/MachO/objects/pyBinary.cpp](api/python/src/MachO/objects/pyBinary.cpp)
- [api/python/src/MachO/objects/pyFatBinary.cpp](api/python/src/MachO/objects/pyFatBinary.cpp)
- [api/rust/include/LIEF/rust/MachO/FatBinary.hpp](api/rust/include/LIEF/rust/MachO/FatBinary.hpp)
- [include/LIEF/MachO/Binary.hpp](include/LIEF/MachO/Binary.hpp)
- [include/LIEF/MachO/Builder.hpp](include/LIEF/MachO/Builder.hpp)
- [include/LIEF/MachO/DyldChainedFixupsCreator.hpp](include/LIEF/MachO/DyldChainedFixupsCreator.hpp)
- [include/LIEF/MachO/DyldInfo.hpp](include/LIEF/MachO/DyldInfo.hpp)
- [include/LIEF/MachO/FatBinary.hpp](include/LIEF/MachO/FatBinary.hpp)
- [include/LIEF/MachO/ThreadCommand.hpp](include/LIEF/MachO/ThreadCommand.hpp)
- [include/LIEF/MachO/hash.hpp](include/LIEF/MachO/hash.hpp)
- [include/LIEF/MachO/json.hpp](include/LIEF/MachO/json.hpp)
- [include/LIEF/endianness_support.hpp](include/LIEF/endianness_support.hpp)
- [src/MachO/Binary.cpp](src/MachO/Binary.cpp)
- [src/MachO/BinaryParser.tcc](src/MachO/BinaryParser.tcc)
- [src/MachO/Builder.cpp](src/MachO/Builder.cpp)
- [src/MachO/Builder.tcc](src/MachO/Builder.tcc)
- [src/MachO/CMakeLists.txt](src/MachO/CMakeLists.txt)
- [src/MachO/DyldChainedFixupsCreator.cpp](src/MachO/DyldChainedFixupsCreator.cpp)
- [src/MachO/DyldInfo.cpp](src/MachO/DyldInfo.cpp)
- [src/MachO/FatBinary.cpp](src/MachO/FatBinary.cpp)
- [src/MachO/Structures.hpp](src/MachO/Structures.hpp)
- [src/MachO/ThreadCommand.cpp](src/MachO/ThreadCommand.cpp)
- [src/MachO/TrieNode.cpp](src/MachO/TrieNode.cpp)
- [src/MachO/TrieNode.hpp](src/MachO/TrieNode.hpp)
- [src/MachO/dyld_opcodes.hpp](src/MachO/dyld_opcodes.hpp)
- [src/MachO/endianness_support.cpp](src/MachO/endianness_support.cpp)
- [src/MachO/exports_trie.cpp](src/MachO/exports_trie.cpp)
- [src/MachO/hash.cpp](src/MachO/hash.cpp)
- [src/MachO/json.cpp](src/MachO/json.cpp)
- [src/MachO/layout_check.cpp](src/MachO/layout_check.cpp)
- [tests/conftest.py](tests/conftest.py)
- [tests/macho/test_builder.py](tests/macho/test_builder.py)
- [tests/macho/test_exports_trie.py](tests/macho/test_exports_trie.py)
- [tests/macho/test_fat_builder.py](tests/macho/test_fat_builder.py)
- [tests/macho/test_generic.py](tests/macho/test_generic.py)
- [tests/macho/test_issues.py](tests/macho/test_issues.py)
- [tests/macho/test_neural.py](tests/macho/test_neural.py)
- [tests/macho/test_stubs.py](tests/macho/test_stubs.py)
- [tests/run_pytest.py](tests/run_pytest.py)

</details>



This document covers LIEF's in-memory representation of Mach-O binaries, including the core `Binary` class, parsing architecture via `BinaryParser`, and reconstruction system through `Builder`. This focuses on the structural representation and manipulation APIs rather than the detailed Mach-O format specifications.

For information about specific load commands and segment management, see [Mach-O Load Commands & Segments](#5.2). For the overall binary parsing system design, see [Binary Parsing System](#2.1).

---

## Core Architecture Overview

The Mach-O binary representation in LIEF follows a modular architecture comprising three main components:

- Parsing Layer: Abstracts and interprets raw binary data into structured in-memory objects.
- In-Memory Representation: Captures the Mach-O components (headers, commands, segments, sections, symbols) as C++ objects.
- Builder / Reconstructor: Serializes in-memory objects back into a valid Mach-O binary.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Input Sources"
        RawFile["Raw Mach-O File"]
        MemoryData["Memory Buffer"]
        VectorData["std::vector<uint8_t>"]
    end
    
    subgraph "Parsing Layer"
        BinaryParser["BinaryParser"]
        TemplateParser["Template engine<br/>(MachO32/MachO64)"]
        ParserConfig["ParserConfig"]
    end
    
    subgraph "In-Memory Representation"
        Binary["Binary"]
        Header["Header"]
        Commands["commands_t<br/>(LoadCommand)"]
        Segments["segments_cache_t<br/>(SegmentCommand*)"]
        Sections["sections_cache_t<br/>(Section*)"]
        Symbols["symbols_t<br/>(Symbol)"]
        Libraries["libraries_cache_t<br/>(DylibCommand*)"]
    end
    
    subgraph "Output Layer"
        Builder["Builder"]
        TemplateBuilder["Template engine<br/>(MachO32/MachO64)"]
        OutputFile["Reconstructed Mach-O File"]
    end
    
    RawFile --> BinaryParser
    MemoryData --> BinaryParser
    VectorData --> BinaryParser
    
    BinaryParser --> TemplateParser
    ParserConfig --> BinaryParser
    
    TemplateParser --> Binary
    Binary --> Header
    Binary --> Commands
    Binary --> Segments
    Binary --> Sections
    Binary --> Symbols
    Binary --> Libraries
    
    Binary --> Builder
    Builder --> TemplateBuilder
    TemplateBuilder --> OutputFile
```

**Sources:**  
[src/MachO/Binary.hpp:74-112](), [src/MachO/BinaryParser.tcc:98-215](), [src/MachO/Builder.hpp:38-53]()

---

## Binary Class Structure

The `Binary` class encapsulates a Mach-O binary's in-memory representation and is derived from the abstract `LIEF::Binary` base class. It aggregates Mach-O specific entities and provides utilities for binary manipulation.

### Primary Containers in `Binary`

| Container Name | Description | Element Type |
|----------------|-------------|--------------|
| `commands_t` | Stores all Mach-O load commands | `std::unique_ptr<LoadCommand>` |
| `symbols_t` | Symbol table container | `std::unique_ptr<Symbol>` |
| `segments_cache_t` | Cached pointers to segments | `SegmentCommand*` |
| `sections_cache_t` | Cached pointers to sections | `Section*` |
| `libraries_cache_t` | Cached library references | `DylibCommand*` |
| `relocations_t` | All relocations sorted by custom comparator | `std::set<Relocation*, KeyCmp>` |
| `fileset_binaries_t` | Mach-O Fileset binaries contained in this binary | `std::unique_ptr<Binary>` |

### Key Members of `Binary`

- `header_`: Holds the Mach-O header.
- `commands_`: Container holding all load commands.
- `segments_`, `sections_`: Cache of pointers to segments/sections.
- `symbols_`: Symbol table objects.
- `libraries_`: Dynamic library command references.
- `relocations_`: Collection of all relocations (references owned by sections/segments).
- `available_command_space_`: Tracks free space for load commands expansion.
- `fat_offset_`: Offset when inside a fat binary.
- `is64_`: Flag marking 64-bit Mach-O.

### Relation Diagram (Simplified Class-Data Overview)

```mermaid
graph TD
    LIEFBinary["LIEF::Binary<br/>(Abstract Base)"]
    MachOBinary["MachO::Binary"]
    
    subgraph "Core Data Members"
        Header["header_ : Header"]
        Commands["commands_ : commands_t"]
        Segments["segments_ : segments_cache_t"]
        Sections["sections_ : sections_cache_t"]
        Symbols["symbols_ : symbols_t"]
        Libraries["libraries_ : libraries_cache_t"]
        Relocations["relocations_ : relocations_t"]
        FilesetBinaries["filesets_ : fileset_binaries_t"]
        OffsetSegMap["offset_seg_ : std::map<uint64_t, SegmentCommand*>"]
        CommandSpace["available_command_space_ : uint32_t"]
        FatOffset["fat_offset_ : uint64_t"]
        Is64Flag["is64_ : bool"]
    end
    
    LIEFBinary --> MachOBinary
    MachOBinary --> Header
    MachOBinary --> Commands
    MachOBinary --> Segments
    MachOBinary --> Sections
    MachOBinary --> Symbols
    MachOBinary --> Libraries
    MachOBinary --> Relocations
    MachOBinary --> FilesetBinaries
    MachOBinary --> OffsetSegMap
    MachOBinary --> CommandSpace
    MachOBinary --> FatOffset
    MachOBinary --> Is64Flag
```

**Sources:**  
[include/LIEF/MachO/Binary.hpp:89-192](), [src/MachO/Binary.cpp:75-83]()

### Iterator Interfaces

The `Binary` class exposes iterators to traverse various collections:

```cpp
// Examples of iterator type aliases
using it_commands        = ref_iterator<commands_t&, LoadCommand*>;
using it_symbols         = ref_iterator<symbols_t&, Symbol*>;
using it_exported_symbols= filter_iterator<symbols_t&, Symbol*>;
using it_sections        = ref_iterator<sections_cache_t&>;
using it_segments        = ref_iterator<segments_cache_t&>;
using it_libraries       = ref_iterator<libraries_cache_t&>;
using it_relocations     = ref_iterator<relocations_t&, Relocation*>;
using it_fileset_binaries= ref_iterator<fileset_binaries_t&, Binary*>;
```

These iterators facilitate range-based loops and algorithm compatibility.

**Sources:**  
[include/LIEF/MachO/Binary.hpp:110-171]()

---

## BinaryParser Architecture

`BinaryParser` is the core class responsible for turning raw Mach-O data into the structured in-memory `Binary` representation. It uses C++ template specialization to support both 32-bit (`MachO32`) and 64-bit (`MachO64`) Mach-O formats efficiently.

### Template-driven Parsing Flow

```mermaid
graph TD
    subgraph "Entry Points"
        ParseFile["BinaryParser::parse(file)"]
        ParseVector["BinaryParser::parse(vector<uint8_t>)"]
        ParseStream["BinaryParser::parse(BinaryStream)"]
    end
    
    subgraph "Initialization and Dispatch"
        InitAndParse["init_and_parse()"]
        DetectArch["Detect Mach-O type & endianness"]
        TemplateDispatch["Dispatch to parse<MACHO_T>()"]
    end
    
    subgraph "Template Specializations"
        ParseHeader["parse_header<MACHO_T>()"]
        ParseLoadCmds["parse_load_commands<MACHO_T>()"]
        ProcessRelocs["parse_relocations<MACHO_T>()"]
        DyldInfoParse["parse_dyldinfo_*<MACHO_T>()"]
        ExportTrieParse["parse_dyld_exports()"]
        PostProcess["post_process<MACHO_T>()"]
        ChainedFixups["parse_chained_payload<MACHO_T>()"]
    end
    
    ParseFile --> InitAndParse
    ParseVector --> InitAndParse
    ParseStream --> InitAndParse
    
    InitAndParse --> DetectArch
    DetectArch --> TemplateDispatch
    
    TemplateDispatch --> ParseHeader
    TemplateDispatch --> ParseLoadCmds
    TemplateDispatch --> ProcessRelocs
    TemplateDispatch --> DyldInfoParse
    TemplateDispatch --> ExportTrieParse
    TemplateDispatch --> PostProcess
    TemplateDispatch --> ChainedFixups
```

### Parsing Pipeline Details

Parsing involves:

1. **Header Parsing**: Read the Mach-O header and determine 32/64-bit and endianness.  
2. **Load Commands**: Parse each load command, instantiate corresponding objects.  
3. **Symbol Post-processing**: Prepares symbols for downstream operations and fixes indexes.  
4. **Relocation Section Parsing**: Extract relocations for each section.  
5. **Dyld Information**: Parse the dyld rebasing, binding, and export info if present/configured.  
6. **Chained Fixups**: Handle more advanced pointers and fixup structures via the chained fixups command.  
7. **Overlay Parsing**: If configured and applicable, parse overlay data appended to Mach-O.

**Sources:**  
[src/MachO/BinaryParser.tcc:100-215](), [src/MachO/BinaryParser.cpp:39-127]()

---

## Symbol Management and Export Trie

Symbols are a crucial part of Mach-O binaries. `BinaryParser` manages a cached symbol lookup table to speed up repeated queries, particularly during export trie parsing.

- If a symbol found in the export trie is missing from the parsed symbol table, it is automatically generated with type `ORIGIN::DYLD_EXPORT`.
- This memoization aids in consistency and performance during the complex parsing of export trie structures.

**Sources:**  
[src/MachO/BinaryParser.cpp:157-210]()

---

## Builder System Architecture

The `Builder` class converts the in-memory `Binary` representation back into a well-formed Mach-O binary file. It supports building both single-architecture and fat binaries.

### Builder Template Flow

```mermaid
graph TD
    subgraph "Builder Entry Points"
        BuildSingle["Builder::build()"]
        BuildFat["Builder::build_fat()"]
        BuildRaw["build_raw()"]
    end
    
    subgraph "Template Dispatch"
        BuildCall["build<MachO32>() or build<MachO64>()"]
        BuildConfig["Configuration (config_t)"]
    end
    
    subgraph "Build Stages"
        BuildUUID["build_uuid()"]
        BuildLinkedit["build_linkedit<T>()"]
        BuildLoadCommands["build each LoadCommand"]
        BuildSegments["build_segments<T>()"]
        BuildHeader["build_header<T>()"]
    end
    
    subgraph "Command Builders"
        BuildDylib["build<T>(DylibCommand&)"]
        BuildLinker["build<T>(DylinkerCommand&)"]
        BuildRPath["build<T>(RPathCommand&)"]
        BuildVersion["build<T>(VersionMin&)"]
    end
    
    subgraph "Output"
        RawData["std::vector<uint8_t> (raw output buffer)"]
        FatHeader["build_fat_header()"]
    end
    
    BuildSingle --> BuildCall
    BuildFat --> FatHeader
    BuildFat --> BuildRaw
    
    BuildCall --> BuildConfig
    BuildCall --> BuildUUID
    BuildCall --> BuildLinkedit
    BuildCall --> BuildLoadCommands
    BuildCall --> BuildSegments
    BuildCall --> BuildHeader
    
    BuildLoadCommands --> BuildDylib
    BuildLoadCommands --> BuildLinker
    BuildLoadCommands --> BuildRPath
    BuildLoadCommands --> BuildVersion
    
    BuildHeader --> RawData
```

### __LINKEDIT Segment Rebuilding

The builder carefully reconstructs the `__LINKEDIT` segment, which stores crucial data such as symbol tables, dyld info, fixups, function starts, and more.

- It aggregates data in an order compatible with Apple's `dyld_order()`.
- It recalculates offsets, sizes, and adjusts command sizes accordingly.
- Supports building `DyldInfo`, `DyldChainedFixups`, export tries, function variants, and code signatures within this segment.

**Sources:**  
[src/MachO/Builder.tcc:120-180](), [src/MachO/Builder.cpp:50-209]()

---

## FatBinary Handling

LIEF handles multi-architecture Mach-O binaries (also called "fat" binaries) using the `FatBinary` class. It contains multiple `Binary` instances, each targeting a different architecture.

- The `Builder` builds fat binaries by serializing headers and each architecture's Mach-O slice.
- Each slice is aligned according to typical Mach-O alignment (power-of-two).
- The builder updates `fat_arch` structures with correct offsets and sizes for each contained binary.

**Sources:**  
[include/LIEF/MachO/FatBinary.hpp:33-172](), [src/MachO/Builder.cpp:210-240]()

---

## Memory Layout and Virtual Address Management

LIEF provides advanced methods for virtual address and file offset translation in the Mach-O binary.

### Address Translation APIs

| Method | Description | Return Type |
| --- | --- | --- |
| `virtual_address_to_offset(uint64_t VA)` | Convert virtual address to file offset within the Mach-O file | `result<uint64_t>` |
| `offset_to_virtual_address(uint64_t offset)` | Convert file offset back to a VA | `result<uint64_t>` |
| `segment_from_virtual_address(uint64_t VA)` | Retrieve the `SegmentCommand` containing the VA | `SegmentCommand*` or `nullptr` |
| `segment_from_offset(uint64_t offset)` | Retrieve the segment containing the file offset | `SegmentCommand*` or `nullptr` |
| `section_from_virtual_address(uint64_t VA)` | Retrieve the section containing the VA | `Section*` or `nullptr` |

These methods use cached maps and internal logic to efficiently find the relevant segment or section.

### Entrypoint Resolution

The Mach-O entrypoint is identified by inspecting the load commands:

- If an `LC_MAIN` (`MainCommand`) exists, its entrypoint field is used plus the image base.  
- Otherwise, it looks for a `LC_THREAD` or `LC_UNIXTHREAD` (`ThreadCommand`) and uses its PC if valid.  
- If neither exists, zero is returned and a warning logged.

**Key Code Snippet:**

```cpp
uint64_t Binary::entrypoint() const {
  if (const MainCommand* cmd = main_command()) {
    return imagebase() + cmd->entrypoint();
  }
  if (const ThreadCommand* cmd = thread_command()) {
    auto range = va_ranges();
    const uint64_t pc = cmd->pc();
    if (range.start <= pc && pc < range.end) {
      return pc;
    }
    return imagebase() + cmd->pc();
  }
  LIEF_WARN("Neither LC_MAIN nor LC_THREAD/LC_UNIXTHREAD found");
  return 0;
}
```

**Sources:**  
[src/MachO/Binary.cpp:175-215](), [src/MachO/Binary.cpp:389-446](), [include/LIEF/MachO/Binary.hpp:222-275]()

---

## Binary Modification Operations

### Patching Virtual Addresses

LIEF supports patching arbitrary bytes or integral values at runtime through:

- Locating the segment containing the target virtual address.
- Calculating the offset inside the segment.
- Writing the patch data, with bounds checking to prevent overflows.

This supports patching using raw bytes or integral types of size 1, 2, 4, or 8 bytes.

### Command Space Management and Shift Mechanism

When new load commands are added requiring more space, the binary checks if there is available command space in the header area. If insufficient, it performs a "shift" operation:

- Segments, sections, and offsets are adjusted by a shift amount.
- `__LINKEDIT` segment data and internal offsets are updated accordingly.
- This ensures enough room for newly added commands without corrupting existing file layout.

This complex shifting ensures memory layout remains consistent, accounting for virtual/physical addresses and file offsets.

**Sources:**  
[src/MachO/Binary.cpp:96-173](), [src/MachO/Builder.cpp:40-109]()

---

## Template Specialization System

To support the 32-bit and 64-bit Mach-O formats, LIEF employs a template abstraction pattern, enabling code reuse and type safety:

```cpp
namespace details {
  struct MachO32 {
    using header          = mach_header;
    using segment_command = segment_command;
    using section         = section;
    using uint            = uint32_t;
  };
  struct MachO64 {
    using header          = mach_header_64;
    using segment_command = segment_command_64;
    using section         = section_64;
    using uint            = uint64_t;
  };
}
```

This pattern is used across `BinaryParser` and `Builder` implementations.

**Sources:**  
[src/MachO/BinaryParser.tcc:210-225](), [src/MachO/Builder.tcc:190-210]()

---

# Summary Diagrams Bridging Concepts to Code Entities

### Overall Mach-O Pipeline and Main Classes

```mermaid
graph LR
  FileInput["Raw Mach-O Input"] -->|parse()| BinaryParser["BinaryParser"]
  BinaryParser -->|Template: parse<MachO32/MachO64>()| Binary["MachO::Binary"]
  Binary -->|contains| Header["Header"]
  Binary --> Commands["LoadCommands (commands_t)"]
  Binary --> Segments["Segments (SegmentCommand*)"]
  Binary --> Sections["Sections (Section*)"]
  Binary --> Symbols["Symbols (Symbol)"]
  Binary --> Libraries["DylibCommands (DylibCommand*)"]
  Binary --> Builder["Builder"]
  Builder -->|Template: build<MachO32/MachO64>()| RawOutput["Serialized Raw Mach-O"]
  Binary --> FatBinary["FatBinary (optional)"]
  FatBinary -->|contains| Binary
  Builder -->|build_fat()| FatBinaryOutput["Serialized Fat Binary"]
```

### Shift and __LINKEDIT Segment Rebuilding Workflow

```mermaid
graph TD
  AddLoadCommand["Add/Extend LoadCommand"] --> CheckSpace["Check available_command_space_"]
  CheckSpace --> Decision{"Space sufficient?"}
  Decision -->|Yes| UpdateCmdSizes["Update command sizes"]
  Decision -->|No| ShiftSegments["Perform shift() operation"]
  ShiftSegments --> UpdateOffsets["Update segment/section offsets and VAs"]
  UpdateOffsets --> UpdateLinkEdit["Adjust __LINKEDIT segment offsets"]
  UpdateCmdSizes --> BuildLinkedit["Builder::build_linkedit()"]
  BuildLinkedit --> FinalizeBuild["Build completed Mach-O"]
```

---

# References and Citations

- Mach-O Binary core definition and containers: [include/LIEF/MachO/Binary.hpp:60-200]()
- Binary class implementation details and patching: [src/MachO/Binary.cpp:80-173]()
- BinaryParser template parsing and architecture: [src/MachO/BinaryParser.tcc:90-215]()
- Builder class and linkedit segment building: [src/MachO/Builder.cpp:35-210](), [src/MachO/Builder.tcc:110-180]()
- FatBinary multi-architecture handling: [include/LIEF/MachO/FatBinary.hpp:30-172](), [src/MachO/Builder.cpp:210-240]()
- Dyld info and symbol export/trie parsing: [src/MachO/DyldInfo.cpp:40-80]()

---

This page documents the detailed internal implementation and system design of Mach-O binary handling in LIEF, allowing developers and engineers to understand how binaries are represented, parsed, manipulated, and rebuilt effectively.

---

# Page: Mach-O Load Commands & Segments

# Mach-O Load Commands & Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/Abstract/CMakeLists.txt](api/python/src/Abstract/CMakeLists.txt)
- [api/python/src/Abstract/init.cpp](api/python/src/Abstract/init.cpp)
- [api/python/src/Abstract/pyHeader.cpp](api/python/src/Abstract/pyHeader.cpp)
- [api/python/src/MachO/enums.cpp](api/python/src/MachO/enums.cpp)
- [api/python/src/MachO/objects/pyBuildVersion.cpp](api/python/src/MachO/objects/pyBuildVersion.cpp)
- [api/python/src/MachO/objects/pyChainedPointerAnalysis.cpp](api/python/src/MachO/objects/pyChainedPointerAnalysis.cpp)
- [api/python/src/MachO/objects/pyDylinker.cpp](api/python/src/MachO/objects/pyDylinker.cpp)
- [api/python/src/MachO/objects/pyDynamicSymbolCommand.cpp](api/python/src/MachO/objects/pyDynamicSymbolCommand.cpp)
- [api/python/src/MachO/objects/pyHeader.cpp](api/python/src/MachO/objects/pyHeader.cpp)
- [api/python/src/MachO/objects/pyLoadCommand.cpp](api/python/src/MachO/objects/pyLoadCommand.cpp)
- [api/python/src/MachO/objects/pyMainCommand.cpp](api/python/src/MachO/objects/pyMainCommand.cpp)
- [api/rust/include/LIEF/rust/MachO/DynamicSymbolCommand.hpp](api/rust/include/LIEF/rust/MachO/DynamicSymbolCommand.hpp)
- [include/LIEF/Abstract/Header.hpp](include/LIEF/Abstract/Header.hpp)
- [include/LIEF/MachO/BindingInfo.hpp](include/LIEF/MachO/BindingInfo.hpp)
- [include/LIEF/MachO/BuildToolVersion.hpp](include/LIEF/MachO/BuildToolVersion.hpp)
- [include/LIEF/MachO/BuildVersion.hpp](include/LIEF/MachO/BuildVersion.hpp)
- [include/LIEF/MachO/ChainedBindingInfo.hpp](include/LIEF/MachO/ChainedBindingInfo.hpp)
- [include/LIEF/MachO/ChainedPointerAnalysis.hpp](include/LIEF/MachO/ChainedPointerAnalysis.hpp)
- [include/LIEF/MachO/DataCodeEntry.hpp](include/LIEF/MachO/DataCodeEntry.hpp)
- [include/LIEF/MachO/DyldBindingInfo.hpp](include/LIEF/MachO/DyldBindingInfo.hpp)
- [include/LIEF/MachO/DyldChainedFormat.hpp](include/LIEF/MachO/DyldChainedFormat.hpp)
- [include/LIEF/MachO/DylibCommand.hpp](include/LIEF/MachO/DylibCommand.hpp)
- [include/LIEF/MachO/DylinkerCommand.hpp](include/LIEF/MachO/DylinkerCommand.hpp)
- [include/LIEF/MachO/DynamicSymbolCommand.hpp](include/LIEF/MachO/DynamicSymbolCommand.hpp)
- [include/LIEF/MachO/EncryptionInfo.hpp](include/LIEF/MachO/EncryptionInfo.hpp)
- [include/LIEF/MachO/Header.hpp](include/LIEF/MachO/Header.hpp)
- [include/LIEF/MachO/IndirectBindingInfo.hpp](include/LIEF/MachO/IndirectBindingInfo.hpp)
- [include/LIEF/MachO/LoadCommand.hpp](include/LIEF/MachO/LoadCommand.hpp)
- [include/LIEF/MachO/MainCommand.hpp](include/LIEF/MachO/MainCommand.hpp)
- [include/LIEF/MachO/Relocation.hpp](include/LIEF/MachO/Relocation.hpp)
- [include/LIEF/MachO/RelocationDyld.hpp](include/LIEF/MachO/RelocationDyld.hpp)
- [include/LIEF/MachO/RelocationFixup.hpp](include/LIEF/MachO/RelocationFixup.hpp)
- [include/LIEF/MachO/RelocationObject.hpp](include/LIEF/MachO/RelocationObject.hpp)
- [include/LIEF/MachO/Section.hpp](include/LIEF/MachO/Section.hpp)
- [include/LIEF/MachO/SegmentCommand.hpp](include/LIEF/MachO/SegmentCommand.hpp)
- [include/LIEF/MachO/SourceVersion.hpp](include/LIEF/MachO/SourceVersion.hpp)
- [include/LIEF/Object.hpp](include/LIEF/Object.hpp)
- [include/LIEF/PE/Section.hpp](include/LIEF/PE/Section.hpp)
- [src/Abstract/Header.cpp](src/Abstract/Header.cpp)
- [src/MachO/BindingInfo.cpp](src/MachO/BindingInfo.cpp)
- [src/MachO/BuildToolVersion.cpp](src/MachO/BuildToolVersion.cpp)
- [src/MachO/BuildVersion.cpp](src/MachO/BuildVersion.cpp)
- [src/MachO/ChainedBindingInfo.cpp](src/MachO/ChainedBindingInfo.cpp)
- [src/MachO/ChainedBindingInfoList.cpp](src/MachO/ChainedBindingInfoList.cpp)
- [src/MachO/ChainedBindingInfoList.hpp](src/MachO/ChainedBindingInfoList.hpp)
- [src/MachO/ChainedFixup.cpp](src/MachO/ChainedFixup.cpp)
- [src/MachO/ChainedFixup.hpp](src/MachO/ChainedFixup.hpp)
- [src/MachO/ChainedPointerAnalysis.cpp](src/MachO/ChainedPointerAnalysis.cpp)
- [src/MachO/DyldBindingInfo.cpp](src/MachO/DyldBindingInfo.cpp)
- [src/MachO/DyldChainedFixups.cpp](src/MachO/DyldChainedFixups.cpp)
- [src/MachO/DyldChainedFormat.cpp](src/MachO/DyldChainedFormat.cpp)
- [src/MachO/DylibCommand.cpp](src/MachO/DylibCommand.cpp)
- [src/MachO/DylinkerCommand.cpp](src/MachO/DylinkerCommand.cpp)
- [src/MachO/DynamicSymbolCommand.cpp](src/MachO/DynamicSymbolCommand.cpp)
- [src/MachO/FunctionStarts.cpp](src/MachO/FunctionStarts.cpp)
- [src/MachO/Header.cpp](src/MachO/Header.cpp)
- [src/MachO/LoadCommand.cpp](src/MachO/LoadCommand.cpp)
- [src/MachO/MainCommand.cpp](src/MachO/MainCommand.cpp)
- [src/MachO/Relocation.cpp](src/MachO/Relocation.cpp)
- [src/MachO/RelocationDyld.cpp](src/MachO/RelocationDyld.cpp)
- [src/MachO/RelocationFixup.cpp](src/MachO/RelocationFixup.cpp)
- [src/MachO/RelocationObject.cpp](src/MachO/RelocationObject.cpp)
- [src/MachO/Section.cpp](src/MachO/Section.cpp)
- [src/MachO/SegmentCommand.cpp](src/MachO/SegmentCommand.cpp)
- [src/MachO/SourceVersion.cpp](src/MachO/SourceVersion.cpp)
- [src/MachO/SymbolCommand.cpp](src/MachO/SymbolCommand.cpp)
- [src/MachO/UUIDCommand.cpp](src/MachO/UUIDCommand.cpp)
- [src/MachO/VersionMin.cpp](src/MachO/VersionMin.cpp)
- [src/PE/Section.cpp](src/PE/Section.cpp)
- [src/PE/Structures.hpp](src/PE/Structures.hpp)
- [src/PE/debug/ExDllCharacteristics.cpp](src/PE/debug/ExDllCharacteristics.cpp)
- [tests/macho/test_symbols.py](tests/macho/test_symbols.py)

</details>



This document covers the load command and segment architecture within LIEF's Mach-O format support. It details the hierarchical relationship between segments and sections, the management of memory layouts, and specialized load commands for binding, fixups, and versioning.

## Load Command Hierarchy

The Mach-O segment system is built on a hierarchical relationship between load commands, segments, and sections. The `SegmentCommand` class inherits from the base `LoadCommand` class and serves as a container for multiple `Section` objects.

### Class Relationship Diagram

```mermaid
graph TD
    subgraph "Core Hierarchy"
        LoadCommand["LIEF::MachO::LoadCommand<br/>(Abstract Base)"]
        SegmentCommand["LIEF::MachO::SegmentCommand<br/>TYPE::SEGMENT / SEGMENT_64"]
        Section["LIEF::MachO::Section<br/>(Contained within segment)"]
    end

    subgraph "Specialized Commands"
        DyldInfo["LIEF::MachO::DyldInfo<br/>TYPE::DYLD_INFO"]
        ChainedFixups["LIEF::MachO::DyldChainedFixups<br/>TYPE::DYLD_CHAINED_FIXUPS"]
        BuildVersion["LIEF::MachO::BuildVersion<br/>TYPE::BUILD_VERSION"]
        DynSymbol["LIEF::MachO::DynamicSymbolCommand<br/>TYPE::DYSYMTAB"]
    end
    
    LoadCommand --> SegmentCommand
    LoadCommand --> DyldInfo
    LoadCommand --> ChainedFixups
    LoadCommand --> BuildVersion
    LoadCommand --> DynSymbol

    SegmentCommand --> |"sections_t sections_"| Section
    Section --> |"SegmentCommand* segment_"| SegmentCommand
```

Sources: [include/LIEF/MachO/SegmentCommand.hpp:49-58](), [include/LIEF/MachO/Section.hpp:46-51](), [include/LIEF/MachO/DyldInfo.hpp:48-55](), [include/LIEF/MachO/DyldChainedFixups.hpp:36-41](), [include/LIEF/MachO/BuildVersion.hpp:38-42]()

## Segment Command Structure

The `SegmentCommand` class represents both 32-bit (`SEGMENT`) and 64-bit (`SEGMENT_64`) load commands. It manages memory layout through virtual and file-based addressing schemes.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `name_` | `std::string` | Segment name (e.g. `__TEXT`, `__DATA`) |
| `virtual_address_` | `uint64_t` | Absolute virtual base address |
| `virtual_size_` | `uint64_t` | Virtual memory size |
| `file_offset_` | `uint64_t` | File offset of segment data |
| `file_size_` | `uint64_t` | Size in binary file |
| `max_protection_` | `uint32_t` | Maximum VM protections |
| `init_protection_` | `uint32_t` | Initial VM protections |
| `flags_` | `uint32_t` | Segment-specific flags (e.g. `HIGHVM`, `NORELOC`) |

Sources: [include/LIEF/MachO/SegmentCommand.hpp:116-159](), [src/MachO/SegmentCommand.cpp:77-105]()

## Section Organization & Types

Sections are organized within segments. Each `Section` object contains a pointer back to its parent `SegmentCommand`. The purpose of a section is defined by its `TYPE` and `FLAGS`.

### Section Type Enumeration
The `Section::TYPE` determines how `dyld` treats the section data:

| Type | Value | Description |
|------|-------|-------------|
| `REGULAR` | `0x00` | Standard data or code section |
| `ZEROFILL` | `0x01` | Zero-filled on demand (e.g. `__bss`) |
| `CSTRING_LITERALS` | `0x02` | Literal C strings |
| `SYMBOL_STUBS` | `0x08` | Indirect symbol stubs |
| `LAZY_SYMBOL_POINTERS` | `0x07` | Pointers resolved on first access |
| `THREAD_LOCAL_VARIABLES` | `0x13` | Section with thread local variable structure data |

Sources: [include/LIEF/MachO/Section.hpp:67-118](), [src/MachO/Section.cpp:49-53]()

### Section Flags
The `Section::FLAGS` provide additional attributes for a section.

| Flag | Value | Description |
|---|---|---|
| `PURE_INSTRUCTIONS` | `0x80000000u` | Section contains only true machine instructions. |
| `NO_TOC` | `0x40000000u` | Section contains coalesced symbols that are not to be in a ranlib table of contents. |
| `STRIP_STATIC_SYMS` | `0x20000000u` | Okay to strip static symbols in this section in files with the MY_DYLDLINK flag. |
| `NO_DEAD_STRIP` | `0x10000000u` | No dead stripping. |
| `LIVE_SUPPORT` | `0x08000000u` | Blocks are live if they reference live blocks. |
| `SELF_MODIFYING_CODE` | `0x04000000u` | Used with i386 code stubs written on by dyld. |
| `DEBUG_INFO` | `0x02000000u` | A debug section. |
| `SOME_INSTRUCTIONS` | `0x00000400u` | Section contains some machine instructions. |
| `EXT_RELOC` | `0x00000200u` | Section has external relocation entries. |
| `LOC_RELOC` | `0x00000100u` | Section has local relocation entries. |

Sources: [include/LIEF/MachO/Section.hpp:120-143]()

## DyldInfo & Binding Information

The `DyldInfo` command manages the metadata required by the dynamic linker for rebasing, binding, and exporting symbols.

### Binding Operations
LIEF supports two primary binding mechanisms:
1. **DyldInfo Bytecode**: Handled via `DyldBindingInfo`. This uses a state-machine based opcode system (Rebase, Bind, Weak, Lazy).
2. **Chained Fixups**: Modern macOS/iOS mechanism handled via `ChainedBindingInfo`.

```mermaid
graph TD
    DyldInfo["LIEF::MachO::DyldInfo"]
    BindingInfo["LIEF::MachO::BindingInfo<br/>(Abstract Base)"]
    DyldBinding["LIEF::MachO::DyldBindingInfo"]
    ChainedBinding["LIEF::MachO::ChainedBindingInfo"]
    
    DyldInfo --> |"binding_info_"| DyldBinding
    BindingInfo <|-- DyldBinding
    BindingInfo <|-- ChainedBinding
```

Sources: [include/LIEF/MachO/DyldInfo.hpp:144-147](), [include/LIEF/MachO/DyldBindingInfo.hpp:34-43](), [include/LIEF/MachO/ChainedBindingInfo.hpp:48-53]()

### Rebase Opcodes
`DyldInfo` contains raw opcodes for rebasing. LIEF provides a helper `show_rebases_opcodes()` to decompile these into human-readable steps.

Sources: [src/MachO/DyldInfo.cpp:117-180]()

## Chained Fixups & Relocations

The `DyldChainedFixups` command represents the `LC_DYLD_CHAINED_FIXUPS` load command. It organizes fixups into a chain of pointers in the data segments.

### Fixup Components
- **Chained Fixups Creator**: `DyldChainedFixupsCreator` is used during the build process to generate the metadata.
- **RelocationFixup**: Represents a specific rebase/bind entry within a chain. It stores the `DYLD_CHAINED_PTR_FORMAT` and the `imagebase` to correctly calculate the target address. The `target()` method unpacks the target address based on the stored format and `imagebase`. The `target(uint64_t target)` method updates the fixup's target, handling relative offsets and packing it back into the correct format.

Sources: [include/LIEF/MachO/DyldChainedFixups.hpp:36-41](), [include/LIEF/MachO/RelocationFixup.hpp:34-39](), [src/MachO/RelocationFixup.cpp:111-153](), [src/MachO/RelocationFixup.cpp:156-198](), [src/MachO/RelocationFixup.cpp:200-242]()

### Pointer Formats
LIEF supports various `DYLD_CHAINED_PTR_FORMAT` types, including:
- `PTR_ARM64E`: Authenticated pointers on ARM64e.
- `PTR_64`: Standard 64-bit pointers.
- `PTR_32`: Standard 32-bit pointers.

Sources: [include/LIEF/MachO/DyldChainedFixups.hpp:36-41](), [include/LIEF/MachO/RelocationFixup.hpp:34-39](), [src/MachO/RelocationFixup.cpp:111-153]()

## Specialized Mach-O Structures

### BuildVersion
Represents `LC_BUILD_VERSION`, specifying the target platform and SDK version.
- **Platform**: `PLATFORMS` enum (macOS, iOS, tvOS, etc.).
- **Tools**: Contains a list of `BuildToolVersion` (e.g., `clang`, `ld`).

Sources: [include/LIEF/MachO/BuildVersion.hpp:38-55](), [src/MachO/BuildVersion.cpp:58-75]()

### DynamicSymbolCommand
Represents `LC_DYSYMTAB`. It manages the indices for local, defined external, and undefined external symbols, as well as the indirect symbol table.
The `DynamicSymbolCommand` provides access to various symbol-related information:
- `idx_local_symbol`: Index of the first local symbol.
- `nb_local_symbols`: Number of local symbols.
- `idx_external_define_symbol`: Index of the first external defined symbol.
- `nb_external_define_symbols`: Number of external defined symbols.
- `idx_undefined_symbol`: Index of the first undefined symbol.
- `nb_undefined_symbols`: Number of undefined symbols.
- `indirect_symbol_offset`: File offset to the indirect symbol table.
- `nb_indirect_symbols`: Number of indirect symbols.

The `indirect_symbols` method provides an iterator over the `Symbol` objects referenced by the indirect symbol table.

Sources: [include/LIEF/MachO/DynamicSymbolCommand.hpp:36-42](), [src/MachO/DynamicSymbolCommand.cpp:48-70](), [tests/macho/test_symbols.py:81-110]()

### DylibCommand
The `DylibCommand` represents load commands related to dynamic libraries, such as `LC_LOAD_DYLIB`, `LC_ID_DYLIB`, `LC_LOAD_WEAK_DYLIB`, etc. It stores the library's name, timestamp, current version, and compatibility version. Factory methods like `DylibCommand::load_dylib` and `DylibCommand::id_dylib` simplify the creation of these commands.

Sources: [include/LIEF/MachO/DylibCommand.hpp:30-31](), [src/MachO/DylibCommand.cpp:27-32](), [src/MachO/DylibCommand.cpp:67-118]()

## Content Management System

LIEF provides a unified interface to access segment and section content, automatically handling the translation between file offsets and virtual addresses.

### Data Flow for Content Access

```mermaid
graph TD
    User["User Code"]
    SectionContent["Section::content()"]
    SegContent["SegmentCommand::content()"]
    RawData["SegmentCommand::data_ (std::vector)"]

    User --> SectionContent
    SectionContent --> |"relative_offset = offset_ - seg_off"| SegContent
    SegContent --> RawData
```

### Modification Operations
- `SegmentCommand::content(content_t data)`: Replaces the entire segment buffer. [src/MachO/SegmentCommand.cpp:124-128]()
- `SegmentCommand::add_section(const Section& section)`: Appends a section and updates the segment's `file_size` and internal `data_` buffer. [src/MachO/SegmentCommand.cpp:135-165]()
- `Section::content(const content_t& data)`: Updates the content of a section. If the section is associated with a segment, it modifies the segment's underlying data buffer at the correct relative offset. [src/MachO/Section.cpp:191-215]()
- `Section::segment_name(const std::string& name)`: Sets the name of the segment associated with the section. [src/MachO/Section.cpp:235-240]()
- `SegmentCommand::remove_all_sections()`: Clears all sections within the segment and resets the section count. [src/MachO/SegmentCommand.cpp:131-133]()
- `SegmentCommand::content_resize(size_t size)`: Resizes the internal data buffer of the segment, padding with zeros if extended. [src/MachO/SegmentCommand.cpp:184-191]()
- `SegmentCommand::content_insert(size_t where, size_t size)`: Inserts `size` bytes at a specific `where` offset within the segment's content, filling with zeros. [src/MachO/SegmentCommand.cpp:194-208]()

Sources: [src/MachO/Section.cpp:142-165](), [src/MachO/SegmentCommand.cpp:124-128](), [src/MachO/SegmentCommand.cpp:135-165](), [src/MachO/Section.cpp:191-215](), [src/MachO/Section.cpp:235-240](), [src/MachO/SegmentCommand.cpp:131-133](), [src/MachO/SegmentCommand.cpp:184-191](), [src/MachO/SegmentCommand.cpp:194-208]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/python/lief/ART.pyi](api/python/lief/ART.pyi)
- [api/python/lief/Android.pyi](api/python/lief/Android.pyi)
- [api/python/lief/DEX.pyi](api/python/lief/DEX.pyi)
- [api/python/lief/ELF.pyi](api/python/lief/ELF.pyi)
- [api/python/lief/MachO.pyi](api/python/lief/MachO.pyi)
- [api/python/lief/OAT.pyi](api/python/lief/OAT.pyi)
- [api/python/lief/PE/__init__.pyi](api/python/lief/PE/__init__.pyi)
- [api/python/lief/VDEX.pyi](api/python/lief/VDEX.pyi)
- [api/python/lief/__init__.pyi](api/python/lief/__init__.pyi)
- [api/python/src/ELF/objects/pyBinary.cpp](api/python/src/ELF/objects/pyBinary.cpp)
- [api/python/src/PE/objects/pyBinary.cpp](api/python/src/PE/objects/pyBinary.cpp)
- [api/rust/crates/Cargo.lock](api/rust/crates/Cargo.lock)
- [api/rust/crates/Cargo.toml](api/rust/crates/Cargo.toml)
- [api/rust/crates/lief-ffi/src/elf/binary.rs](api/rust/crates/lief-ffi/src/elf/binary.rs)
- [api/rust/crates/lief-ffi/src/macho/binary.rs](api/rust/crates/lief-ffi/src/macho/binary.rs)
- [api/rust/crates/lief-ffi/src/pe/binary.rs](api/rust/crates/lief-ffi/src/pe/binary.rs)
- [api/rust/crates/lief/src/elf/binary.rs](api/rust/crates/lief/src/elf/binary.rs)
- [api/rust/crates/lief/src/lib.rs](api/rust/crates/lief/src/lib.rs)
- [api/rust/crates/lief/src/macho/binary.rs](api/rust/crates/lief/src/macho/binary.rs)
- [api/rust/crates/lief/src/pe/binary.rs](api/rust/crates/lief/src/pe/binary.rs)
- [api/rust/examples/Cargo.lock](api/rust/examples/Cargo.lock)
- [api/rust/include/LIEF/rust/ELF/Binary.hpp](api/rust/include/LIEF/rust/ELF/Binary.hpp)
- [api/rust/include/LIEF/rust/MachO/Binary.hpp](api/rust/include/LIEF/rust/MachO/Binary.hpp)
- [api/rust/include/LIEF/rust/PE/Binary.hpp](api/rust/include/LIEF/rust/PE/Binary.hpp)
- [doc/code/rust/Cargo.lock](doc/code/rust/Cargo.lock)
- [doc/code/rust/src/elf.rs](doc/code/rust/src/elf.rs)
- [doc/code/rust/src/macho.rs](doc/code/rust/src/macho.rs)
- [tools/Cargo.lock](tools/Cargo.lock)
- [tools/Cargo.toml](tools/Cargo.toml)

</details>



This document describes LIEF's multi-language API architecture and binding implementations. LIEF provides comprehensive language bindings that expose the C++ core library functionality to Python and Rust, with limited C API support. For information about the core C++ architecture, see [Core Architecture](#2).

## Overview

LIEF supports three primary language bindings with varying levels of functionality:

| Language | Coverage | Implementation Approach | Primary Use Cases |
|----------|----------|------------------------|-------------------|
| **Python** | Comprehensive | nanobind-generated bindings | Scripting, analysis, prototyping |
| **Rust** | Comprehensive | autocxx FFI + safe wrappers | Systems programming, performance-critical applications |
| **C** | Limited | Direct C interface | Legacy integration, embedded systems |

The Python and Rust bindings provide near-complete access to LIEF's functionality, while the C API offers basic parsing capabilities for specific use cases.

## Language Binding Architecture

```mermaid
graph TB
    subgraph "LIEF Core (C++)"
        LIEF_Binary["LIEF::Binary (C++)"]
        LIEF_ELF_Binary["LIEF::ELF::Binary (C++)"]
        LIEF_PE_Binary["LIEF::PE::Binary (C++)"]
        LIEF_MachO_Binary["LIEF::MachO::Binary (C++)"]
        LIEF_Binary --> LIEF_ELF_Binary
        LIEF_Binary --> LIEF_PE_Binary
        LIEF_Binary --> LIEF_MachO_Binary
    end
    
    subgraph "Python Ecosystem (nanobind)"
        py_lief_Binary["lief.Binary (Python)"]
        py_lief_ELF_Binary["lief.ELF.Binary (Python)"]
        py_lief_PE_Binary["lief.PE.Binary (Python)"]
        py_lief_MachO_Binary["lief.MachO.Binary (Python)"]
        py_lief_parse["lief.parse() (Python)"]
        py_lief_Binary --> py_lief_ELF_Binary
        py_lief_Binary --> py_lief_PE_Binary
        py_lief_Binary --> py_lief_MachO_Binary
        py_lief_parse -- "returns" --> py_lief_Binary
    end
    
    subgraph "Rust Ecosystem (autocxx/cxx)"
        rs_lief_Binary["lief::Binary (Rust Enum)"]
        rs_lief_elf_Binary["lief::elf::Binary (Rust)"]
        rs_lief_pe_Binary["lief::pe::Binary (Rust)"]
        rs_lief_macho_Binary["lief::macho::Binary (Rust)"]
        rs_lief_Binary_from["lief::Binary::from() (Rust)"]
        rs_lief_Binary -- "Enum variant" --> rs_lief_elf_Binary
        rs_lief_Binary -- "Enum variant" --> rs_lief_pe_Binary
        rs_lief_Binary -- "Enum variant" --> rs_lief_macho_Binary
        rs_lief_Binary_from -- "File/Path" --> rs_lief_Binary
    end
    
    LIEF_Binary -- "nanobind" --> py_lief_Binary
    LIEF_Binary -- "autocxx_ffi" --> rs_lief_Binary
```

Sources: [api/python/lief/__init__.pyi:37-60](), [api/rust/crates/lief/src/lib.rs:33-55](), [api/rust/crates/lief-ffi/Cargo.toml:10-11]()

## Python API Architecture

The Python bindings provide comprehensive access to LIEF functionality through a carefully designed API that mirrors the C++ structure while maintaining Python idioms. It uses `nanobind` for high-performance C++/Python interop.

### Core Components

```mermaid
graph LR
    subgraph "Python Entry Points"
        lief_parse["lief.parse()"]
        lief_ELF_parse["lief.ELF.parse()"]
        lief_PE_parse["lief.PE.parse()"]
        lief_MachO_parse["lief.MachO.parse()"]
    end
    
    subgraph "Abstract Layer"
        lief_Binary["lief.Binary"]
        lief_Section["lief.Section"]
        lief_Symbol["lief.Symbol"]
    end
    
    subgraph "Format-Specific APIs"
        lief_ELF_Binary["lief.ELF.Binary"]
        lief_PE_Binary["lief.PE.Binary"]
        lief_MachO_Binary["lief.MachO.Binary"]
    end
    
    lief_parse --> lief_Binary
    lief_Binary <|-- lief_ELF_Binary
    lief_Binary <|-- lief_PE_Binary
    lief_Binary <|-- lief_MachO_Binary
```

### Type System and Polymorphism

The Python API uses a dual-interface approach where each binary provides both abstract and concrete interfaces:

-   **Abstract Interface**: Common operations through `lief.Binary` base class [api/python/lief/__init__.pyi:116-120]().
-   **Concrete Interface**: Format-specific operations through `lief.ELF.Binary` [api/python/lief/ELF.pyi:459-459](), `lief.PE.Binary` [api/python/lief/PE/__init__.pyi:167-167](), `lief.MachO.Binary` [api/python/lief/MachO.pyi:1000-1000](), etc.
-   **Type Stubs**: Comprehensive `.pyi` files provide IDE completion and type checking for all modules including `lief.ELF` [api/python/lief/ELF.pyi:1-12](), `lief.MachO` [api/python/lief/MachO.pyi:1-11](), `lief.PE` [api/python/lief/PE/__init__.pyi:1-14](), `lief.OAT` [api/python/lief/OAT.pyi:1-11](), `lief.DEX` [api/python/lief/DEX.pyi:1-11](), `lief.VDEX` [api/python/lief/VDEX.pyi:1-11](), and `lief.ART` [api/python/lief/ART.pyi:1-11]().

For details, see [Python API](#6.1).

Sources: [api/python/lief/__init__.pyi:12-29](), [api/python/lief/ELF.pyi:459-459](), [api/python/lief/MachO.pyi:1000-1000](), [api/python/lief/PE/__init__.pyi:167-167](), [api/python/lief/OAT.pyi:1-11](), [api/python/lief/DEX.pyi:1-11](), [api/python/lief/VDEX.pyi:1-11](), [api/python/lief/ART.pyi:1-11]()

## Rust API Architecture

The Rust bindings use a two-layer approach: low-level FFI bindings generated by `autocxx`, and high-level safe Rust wrappers in the `lief` crate.

### FFI Generation Layer

The `lief-ffi` crate uses `autocxx` and `cxx` to generate bindings from LIEF's C++ headers [api/rust/crates/lief-ffi/Cargo.toml:10-11](). A specialized tool, `lief-ffigen`, is used to manage the generation process and optimize build times by hashing the `autocxx_ffi.rs` file [tools/Cargo.lock:241-247]().

### Safe Wrapper Implementation

The `lief` crate provides an idiomatic Rust interface. It exposes a `Binary` enum that encapsulates the different format-specific binary types [api/rust/crates/lief/src/lib.rs:33-55]().

```rust
// Simplified usage from api/rust/crates/lief/src/lib.rs:36-48
match lief::Binary::from(&mut file) {
    Some(lief::Binary::ELF(elf)) => { /* ... */ },
    Some(lief::Binary::PE(pe)) => { /* ... */ },
    Some(lief::Binary::MachO(macho)) => { /* ... */ },
    None => { /* error */ }
}
```

For details, see [Rust API](#6.2).

Sources: [api/rust/crates/lief/src/lib.rs:1-16](), [tools/Cargo.lock:241-247](), [api/rust/crates/lief/Cargo.toml:18-25]()

## C API Interface

The C API provides basic functionality for binary parsing and format detection, primarily for integration with legacy systems or environments where C++ or higher-level language bindings are not available. It is exposed as a set of flat C functions that wrap the underlying C++ logic.

Sources: [api/python/lief/__init__.pyi:600-601]() (Note: C API references in Python stubs imply extended version availability).

## Common Binding Patterns

### Universal Entry Point

All language bindings provide a consistent entry point through format-agnostic parsing:

| Language | Entry Point | Return Type |
|----------|-------------|-------------|
| Python | `lief.parse()` [api/python/lief/__init__.pyi:30-30]() | `lief.Binary` |
| Rust | `lief::Binary::from()` [api/rust/crates/lief/src/lib.rs:36-36]() | `Option<lief::Binary>` |

### Versioning and Metadata

LIEF maintains consistent versioning information across all bindings. This includes major, minor, and patch versions, as well as "Extended" version information for specialized builds [api/python/lief/__init__.pyi:37-60]().

-   **Python**: `lief.__version__`, `lief.extended_version_info()` [api/python/lief/__init__.pyi:63-63]().
-   **Rust**: `lief::version()`, `lief::is_extended()` [api/rust/crates/lief/src/lib.rs:138-163]().
-   **Build System**: Versioning is extracted from `CMakeLists.txt` or Git tags [README.md:122-123](), [api/python/backend/versioning.py:99-134]().

Sources: [api/python/lief/__init__.pyi:37-60](), [api/rust/crates/lief/src/lib.rs:124-163](), [api/python/backend/versioning.py:22-28]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/backend/config.py](api/python/backend/config.py)
- [api/python/backend/setup.py](api/python/backend/setup.py)
- [api/python/build-requirements.txt](api/python/build-requirements.txt)
- [api/python/examples/dex_reader.py](api/python/examples/dex_reader.py)
- [api/python/examples/elf_reader.py](api/python/examples/elf_reader.py)
- [api/python/examples/macho_reader.py](api/python/examples/macho_reader.py)
- [api/python/examples/oat_reader.py](api/python/examples/oat_reader.py)
- [api/python/examples/objc_dump.py](api/python/examples/objc_dump.py)
- [api/python/examples/pe_authenticode_reader.py](api/python/examples/pe_authenticode_reader.py)
- [api/python/examples/pe_reader.py](api/python/examples/pe_reader.py)
- [api/python/examples/runtime_osx.py](api/python/examples/runtime_osx.py)
- [api/python/examples/vdex_reader.py](api/python/examples/vdex_reader.py)
- [api/python/lief/ART.pyi](api/python/lief/ART.pyi)
- [api/python/lief/Android.pyi](api/python/lief/Android.pyi)
- [api/python/lief/DEX.pyi](api/python/lief/DEX.pyi)
- [api/python/lief/ELF.pyi](api/python/lief/ELF.pyi)
- [api/python/lief/MachO.pyi](api/python/lief/MachO.pyi)
- [api/python/lief/OAT.pyi](api/python/lief/OAT.pyi)
- [api/python/lief/PE/__init__.pyi](api/python/lief/PE/__init__.pyi)
- [api/python/lief/VDEX.pyi](api/python/lief/VDEX.pyi)
- [api/python/lief/__init__.pyi](api/python/lief/__init__.pyi)
- [api/python/lief/logging.pyi](api/python/lief/logging.pyi)
- [api/python/src/Abstract/pySection.cpp](api/python/src/Abstract/pySection.cpp)
- [api/python/src/ELF/objects/pyBinary.cpp](api/python/src/ELF/objects/pyBinary.cpp)
- [api/python/src/MachO/objects/pyLazyLoadDylibInfo.cpp](api/python/src/MachO/objects/pyLazyLoadDylibInfo.cpp)
- [api/python/src/MachO/objects/pyRelocation.cpp](api/python/src/MachO/objects/pyRelocation.cpp)
- [api/python/src/PE/objects/pyBinary.cpp](api/python/src/PE/objects/pyBinary.cpp)
- [api/python/src/PE/objects/signature/pySignature.cpp](api/python/src/PE/objects/signature/pySignature.cpp)
- [api/python/src/platforms/pyPlatform.cpp](api/python/src/platforms/pyPlatform.cpp)
- [api/python/src/pyErr.hpp](api/python/src/pyErr.hpp)
- [api/python/src/pyIOStream.cpp](api/python/src/pyIOStream.cpp)
- [api/python/src/pyLIEF.cpp](api/python/src/pyLIEF.cpp)
- [api/python/src/pySafeString.hpp](api/python/src/pySafeString.hpp)
- [api/python/src/spdlog/sinks/python_sink.h](api/python/src/spdlog/sinks/python_sink.h)
- [api/python/src/typing.hpp](api/python/src/typing.hpp)
- [api/python/src/typing/InputParser.hpp](api/python/src/typing/InputParser.hpp)
- [doc/code/python/logging.py](doc/code/python/logging.py)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/sphinx/conf.py](doc/sphinx/conf.py)
- [doc/sphinx/sphinx_lief_doc/config/html_config.py](doc/sphinx/sphinx_lief_doc/config/html_config.py)
- [doc/sphinx/sphinx_lief_doc/python_typing.py](doc/sphinx/sphinx_lief_doc/python_typing.py)
- [doc/sphinx/sphinx_lief_doc/rust_domain/rustdomain.py](doc/sphinx/sphinx_lief_doc/rust_domain/rustdomain.py)
- [include/LIEF/MachO/DyldChainedFixups.hpp](include/LIEF/MachO/DyldChainedFixups.hpp)
- [include/LIEF/logging.hpp](include/LIEF/logging.hpp)
- [include/LIEF/platforms.hpp](include/LIEF/platforms.hpp)
- [src/MachO/Binary.tcc](src/MachO/Binary.tcc)
- [src/logging.cpp](src/logging.cpp)
- [src/logging.hpp](src/logging.hpp)
- [tests/api/test_logging.py](tests/api/test_logging.py)
- [tests/macho/test_dyld.py](tests/macho/test_dyld.py)
- [tests/pe/test_debug.py](tests/pe/test_debug.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/unittests/test_macho.cpp](tests/unittests/test_macho.cpp)

</details>



The Python API provides comprehensive Python bindings for the LIEF C++ library, enabling parsing, analysis, and modification of executable binary formats. These bindings are implemented using **nanobind**, offering high performance and seamless integration with Python's type system through comprehensive type stubs (`.pyi` files).

## API Architecture Overview

The Python API is structured around a universal parsing interface with format-specific extensions. It leverages custom nanobind extensions to handle C++ abstractions like `LIEF::result` and `LIEF::span`.

### Universal Parsing Interface

The primary entry point for most users is the `lief.parse()` function, which performs format auto-detection and returns a format-specific `Binary` object.

```mermaid
graph TD
    subgraph "Natural Language Space"
        input["Input: File, Bytes, or Stream"]
        detect["Format Detection"]
        output["Parsed Binary Object"]
    end

    subgraph "Code Entity Space"
        lieb_parse["lief.parse()"]
        InputParser["LIEF::py::typing::InputParser"]
        BinaryStream["LIEF::BinaryStream"]
        ELF_Binary["lief.ELF.Binary"]
        PE_Binary["lief.PE.Binary"]
        MachO_Binary["lief.MachO.Binary"]
        OAT_Binary["lief.OAT.Binary"]
    end

    input --> InputParser
    InputParser --> lieb_parse
    lieb_parse --> BinaryStream
    BinaryStream --> detect
    detect --> ELF_Binary
    detect --> PE_Binary
    detect --> MachO_Binary
    detect --> OAT_Binary
    ELF_Binary --> output
    PE_Binary --> output
    MachO_Binary --> output
    OAT_Binary --> output
```

This interface supports various input types (`str`, `bytes`, file-like objects) thanks to the `InputParser` that normalizes these inputs into a unified `BinaryStream` for parsing.

Sources: [api/python/src/typing/InputParser.hpp:49-80](), [api/python/lief/__init__.pyi:471-474](), [api/python/lief/ELF.pyi:426](), [api/python/lief/MachO.pyi:277]()

### pyLIEF Module Structure

The Python module `lief` (often aliased as `pyLIEF`) is hierarchically organized with submodules that represent formats, auxiliary features, and tooling:

| Submodule          | Purpose                                                             |
|--------------------|---------------------------------------------------------------------|
| `lief.ELF`          | ELF (Executable and Linkable Format) support                      |
| `lief.PE`           | PE (Portable Executable) support                                   |
| `lief.MachO`        | Mach-O (macOS/iOS) support                                         |
| `lief.Android`      | Android-specific formats: DEX, OAT, VDEX, ART                      |
| `lief.dwarf`        | DWARF debugging info parsing                                       |
| `lief.pdb`          | PDB (Program Database) support                                     |
| `lief.assembly`     | Disassembler and assembler components                              |
| `lief.logging`      | Integration with LIEF's logging system based on spdlog            |
| `lief.runtime`      | Runtime-related utilities                                          |
| `lief.objc`         | Objective-C metadata extraction                                    |
| `lief.dsc`          | Dyld Shared Cache support                                          |

These submodules correspond closely to the native C++ library components, offering a consistent interface and enabling granular control.

Sources: [api/python/lief/__init__.pyi:12-28](), [api/python/src/CMakeLists.txt:27-57]()

## Core Implementation Details

### Nanobind Extensions and Customizations

The bindings heavily leverage **nanobind**, a modern lightweight C++ binding library similar to pybind11, but with improvements tailored for newer C++ standards. This yields efficient Python wrappers with minimal overhead.

Key customized nanobind extensions include:

- **`lief_result`**: It maps the C++ `LIEF::result<T>` type to a Python value or an error enum (`lief.lief_errors`), facilitating idiomatic Python error handling.

- **`memoryview` wrapper**: A helper around `PyMemoryView` that enables zero-copy access to C++ buffer data from Python, exposing data pointer and size.

- **`InputParser`** type caster: Accepts Python input types (`str`, `bytes`, `io.IOBase`, `os.PathLike`) and converts them down to a `LIEF::BinaryStream` transparently, bridging Python's IO abstractions with the LIEF parsing pipeline.

```cpp
// Memoryview from raw buffer example in C++ nano bindings
static memoryview from_memory(void *mem, ssize_t size, bool readonly = false) {
    PyObject *ptr = PyMemoryView_FromMemory(
        reinterpret_cast<char *>(mem), size, (readonly) ? PyBUF_READ : PyBUF_WRITE);
    if (!ptr) {
        throw std::bad_alloc();
    }
    return memoryview(reinterpret_cast<PyMemoryViewObject *>(ptr),
                      memoryview::from_pyobject{});
}
```

These nanobind enhancements improve usability and performance.

Sources: [api/python/src/nanobind/extra/memoryview.hpp:15-46](), [api/python/src/typing/InputParser.hpp:77-80](), [api/python/src/nanobind/extra/stl/lief_result.h:1-20]()

### Python IO Integration: `PyIOStream`

To support parsing from Python file-like objects (such as `io.BytesIO` or open file handles), LIEF provides the `PyIOStream` adapter:

- It wraps any Python object implementing the file API (`read()`, `readinto()`) within a C++ `LIEF::VectorStream` subclass.

- This enables the LIEF parsers to consume Python streams as if they were native C++ streams, encapsulated transparently.

```mermaid
graph LR
    subgraph "Python Land"
        py_io["io.IOBase Object"]
        py_read["read() / readinto()"]
    end

    subgraph "C++ Land (LIEF)"
        PyIOStream["LIEF::py::PyIOStream"]
        VectorStream["LIEF::VectorStream"]
        BinaryStream["LIEF::BinaryStream"]
    end

    py_io --> PyIOStream
    py_read -.-> PyIOStream
    PyIOStream --|> VectorStream
    VectorStream --|> BinaryStream
```

This seamless bridging allows the Python API to parse from streams, file paths, or byte buffers interchangeably.

Sources: [api/python/src/pyIOStream.cpp:28-68](), [api/python/src/pyIOStream.hpp:24-40]()

## Key Classes and Interfaces

### `lief.BinaryStream`

In the Python API, `lief.BinaryStream` exposes the internal stream abstraction used by LIEF. It provides functionality to read primitive types, variable-length encodings, DWARF data, and access raw bytes at arbitrary positions.

| Method           | Description                                                  |
|------------------|--------------------------------------------------------------|
| `read_u8()`      | Read an unsigned 8-bit integer                               |
| `read_i32()`     | Read a signed 32-bit integer                                 |
| `read_uleb128()` | Read an unsigned LEB128 encoded integer                      |
| `read_string()`  | Read a null-terminated or sized string                       |
| `peek_data()`    | Access raw bytes at a given offset without moving cursor    |
| `set_endian_swap()`| Toggle byte swapping for cross-endian parsing               |

These methods provide the necessary I/O primitives for binary format parsing and inspection.

Sources: [api/python/lief/__init__.pyi:171-307]()

### `lief.WriteStream`

This class wraps an in-memory writable buffer, analogous to the C++ `vector_iostream`. It supports writing primitive values, aligning data, and extracting the raw buffer as a memoryview.

Example usage in Python:

```python
stream = lief.WriteStream()
stream.write_u32(0x41424344)  # Write 4 bytes as unsigned int
stream.align(16)              # Align cursor to 16-byte boundary
raw_bytes = stream.raw        # Get raw content as memoryview
```

This utility is crucial for binary reconstruction and patching workflows.

Sources: [api/python/src/pyWriteStream.cpp:28-113]()

### Abstract `lief.Section` Interface

The `Section` class abstracts a section of a binary file and is common to ELF, PE, and Mach-O formats. It provides uniform accessors and mutators for section data and metadata.

Key properties / methods:

| Property / Method | Description                                                 |
|-------------------|--------------------------------------------------------------|
| `content`         | Get or set the raw bytes of the section                      |
| `entropy`         | Compute Shannon entropy of the section data                  |
| `search(pattern)` | Search for integer, string, or bytes pattern in the section |

The uniform interface abstracts format-specific details and provides convenient utilities for binary inspection and modification.

Sources: [api/python/src/Abstract/pySection.cpp:44-142]()

## Error Handling

The API maps LIEF’s internal error codes to the Python enum `lief.lief_errors`. Functions that can fail often return a union of the expected type and an error code.

Example:

```python
import lief

result = lief.parse("some/binary")
if isinstance(result, lief.lief_errors):
    print(f"Failed to parse file, error code: {result}")
else:
    print("Binary parsed successfully")
```

This error mapping provides idiomatic Python error handling while preserving detailed error conditions.

Sources: [api/python/lief/__init__.pyi:128-156]()

## Logging Integration

LIEF uses the spdlog logging library internally and exposes a Python API module under `lief.logging`. 

- The Python logging API wraps the C++ spdlog sinks, including a custom Python sink to route spdlog logs into Python log handlers.

- Logging levels include: `Off`, `Trace`, `Debug`, `Info`, `Warn`, `Err`, and `Critical`.

- The log module exposes scoped logging contexts, global enable/disable, and level setters.

Example usage:

```python
import lief.logging as log

log.set_level(log.Level.Debug)
log.debug("This is a debug message")
with log.level_scope(log.Level.Info):
    log.info("Scoped info message")
```

The logging setup is initialized in the binding with `spdlog::stderr_python_mt("LIEF")` ensuring logs print on standard error.

Sources: [api/python/src/pyLIEF.cpp:108-211](), [src/logging.cpp:38-254]()

## Build Backend for Python Bindings

The Python bindings are compiled using a sophisticated CMake backend:

- The main Python extension target is `pyLIEF`, which links against the core LIEF library and conditionally includes format-specific binding implementation files.
- Build options control format enablement (`LIEF_ELF_SUPPORT`, `LIEF_PE_SUPPORT`, `LIEF_MACHO_SUPPORT`, etc.).
- Dependencies include nanobind (potentially external), spdlog (for logging), and standard C++ libraries.
- Python packaging dependencies (e.g., pydantic, scikit-build-core, tomli) are managed via `build-requirements.txt` and integrated in the build scripting.
- CMake options propagate environment variables and configuration flags such as `LIEF_PYTHON_STABLE_ABI`, `LIEF_PYTHON_FREE_THREADED`, and custom compiler setups.

This build system ensures flexible, reproducible binding builds across platforms.

Sources: [api/python/src/CMakeLists.txt:5-57](), [api/python/backend/config.py:1-190]()

---

# Summary Diagram: From Natural Language Input to Python API Entities

```mermaid
flowchart LR
    subgraph "Natural Language"
        user_input["User Input: binary file path, bytes, or stream"]
    end
    subgraph "Python API"
        lief_parse["lief.parse()"]
        InputParser_obj["LIEF::py::typing::InputParser"]
        PyIOStream_obj["LIEF::py::PyIOStream"]
        BinaryStream_obj["LIEF::BinaryStream"]
    end
    subgraph "Format-specific Binaries"
        ELF_Bin["lief.ELF.Binary"]
        PE_Bin["lief.PE.Binary"]
        MachO_Bin["lief.MachO.Binary"]
        OAT_Bin["lief.OAT.Binary"]
    end

    user_input --> InputParser_obj
    InputParser_obj -->|wraps| PyIOStream_obj
    InputParser_obj --> lief_parse
    PyIOStream_obj --> BinaryStream_obj
    lief_parse --> BinaryStream_obj
    BinaryStream_obj --> ELF_Bin
    BinaryStream_obj --> PE_Bin
    BinaryStream_obj --> MachO_Bin
    BinaryStream_obj --> OAT_Bin
```

This diagram encapsulates how user inputs in Python flow through the binding layers to produce rich Python binary objects.

Sources: [api/python/src/typing/InputParser.hpp:49-80](), [api/python/src/pyIOStream.cpp:28-68](), [api/python/lief/__init__.pyi:471-474]()

# Detailed Python API Module Hierarchy

```mermaid
graph TD
    lief["lief (pyLIEF) Module"]
    ELF["lief.ELF — ELF format support"]
    PE["lief.PE — PE format support"]
    MachO["lief.MachO — Mach-O support"]
    Android["lief.Android — DEX/OAT/VDEX/ART support"]
    dwarf["lief.dwarf — DWARF debug info"]
    pdb["lief.pdb — PDB debug info"]
    objc["lief.objc — Objective-C metadata"]
    dsc["lief.dsc — Dyld Shared Cache"]
    asm["lief.assembly — assembler/disassembler"]
    logging["lief.logging — logging support"]
    runtime["lief.runtime — runtime utilities"]

    lief --> ELF
    lief --> PE
    lief --> MachO
    lief --> Android
    lief --> dwarf
    lief --> pdb
    lief --> objc
    lief --> dsc
    lief --> asm
    lief --> logging
    lief --> runtime
```

Each sub-module corresponds to specific format or functionality, exposing classes, enums, and functions as defined in `.pyi` stubs.

Sources: [api/python/lief/__init__.pyi:12-28](), [api/python/lief/ELF.pyi:1-17](), [api/python/lief/PE/__init__.pyi:1-10](), [api/python/lief/MachO.pyi:1-19]()

---

# References

- `api/python/src/pyLIEF.cpp`: Core binding module initialization and logger setup.
- `api/python/lief/__init__.pyi`: Comprehensive Python interface typings, enums, classes, and functions.
- `api/python/src/typing/InputParser.hpp`: Implementation of the `InputParser` type caster for input normalization.
- `api/python/src/pyIOStream.cpp`: Adapters for Python IO stream integration.
- `api/python/src/nanobind/extra/memoryview.hpp`: Custom memoryview support.
- `src/logging.cpp`, `api/python/src/pyLIEF.cpp`: Logging integration between C++ spdlog and Python bindings.
- `api/python/backend/config.py`: Build configuration and environment integration for Python bindings.

Sources: All above files as cited inline.

---

# Page: Rust API

# Rust API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/python/lief/COFF.pyi](api/python/lief/COFF.pyi)
- [api/python/src/COFF/objects/pyBinary.cpp](api/python/src/COFF/objects/pyBinary.cpp)
- [api/rust/crates/Cargo.lock](api/rust/crates/Cargo.lock)
- [api/rust/crates/Cargo.toml](api/rust/crates/Cargo.toml)
- [api/rust/crates/lief-ffi/src/coff/binary.rs](api/rust/crates/lief-ffi/src/coff/binary.rs)
- [api/rust/crates/lief-ffi/src/elf/binary.rs](api/rust/crates/lief-ffi/src/elf/binary.rs)
- [api/rust/crates/lief-ffi/src/macho/binary.rs](api/rust/crates/lief-ffi/src/macho/binary.rs)
- [api/rust/crates/lief-ffi/src/pe/binary.rs](api/rust/crates/lief-ffi/src/pe/binary.rs)
- [api/rust/crates/lief/src/coff/binary.rs](api/rust/crates/lief/src/coff/binary.rs)
- [api/rust/crates/lief/src/elf/binary.rs](api/rust/crates/lief/src/elf/binary.rs)
- [api/rust/crates/lief/src/lib.rs](api/rust/crates/lief/src/lib.rs)
- [api/rust/crates/lief/src/macho/binary.rs](api/rust/crates/lief/src/macho/binary.rs)
- [api/rust/crates/lief/src/pe/binary.rs](api/rust/crates/lief/src/pe/binary.rs)
- [api/rust/crates/lief/tests/assembler_test.rs](api/rust/crates/lief/tests/assembler_test.rs)
- [api/rust/crates/lief/tests/coff_tests.rs](api/rust/crates/lief/tests/coff_tests.rs)
- [api/rust/crates/lief/tests/dwarf_editor_tests.rs](api/rust/crates/lief/tests/dwarf_editor_tests.rs)
- [api/rust/crates/lief/tests/dwarf_tests.rs](api/rust/crates/lief/tests/dwarf_tests.rs)
- [api/rust/crates/lief/tests/dyld_shared_cache_test.rs](api/rust/crates/lief/tests/dyld_shared_cache_test.rs)
- [api/rust/crates/lief/tests/elf_notes_tests.rs](api/rust/crates/lief/tests/elf_notes_tests.rs)
- [api/rust/crates/lief/tests/elf_tests.rs](api/rust/crates/lief/tests/elf_tests.rs)
- [api/rust/crates/lief/tests/logging_test.rs](api/rust/crates/lief/tests/logging_test.rs)
- [api/rust/crates/lief/tests/macho_tests.rs](api/rust/crates/lief/tests/macho_tests.rs)
- [api/rust/crates/lief/tests/objc_tests.rs](api/rust/crates/lief/tests/objc_tests.rs)
- [api/rust/examples/Cargo.lock](api/rust/examples/Cargo.lock)
- [api/rust/include/LIEF/rust/COFF/Binary.hpp](api/rust/include/LIEF/rust/COFF/Binary.hpp)
- [api/rust/include/LIEF/rust/ELF/Binary.hpp](api/rust/include/LIEF/rust/ELF/Binary.hpp)
- [api/rust/include/LIEF/rust/MachO/Binary.hpp](api/rust/include/LIEF/rust/MachO/Binary.hpp)
- [api/rust/include/LIEF/rust/PE/Binary.hpp](api/rust/include/LIEF/rust/PE/Binary.hpp)
- [doc/code/rust/Cargo.lock](doc/code/rust/Cargo.lock)
- [doc/code/rust/src/elf.rs](doc/code/rust/src/elf.rs)
- [doc/code/rust/src/macho.rs](doc/code/rust/src/macho.rs)
- [include/LIEF/COFF/Binary.hpp](include/LIEF/COFF/Binary.hpp)
- [src/COFF/Binary.cpp](src/COFF/Binary.cpp)
- [tests/coff/test_coff_simple.py](tests/coff/test_coff_simple.py)
- [tools/Cargo.lock](tools/Cargo.lock)
- [tools/Cargo.toml](tools/Cargo.toml)
- [tools/common/Cargo.toml](tools/common/Cargo.toml)
- [tools/common/src/lib.rs](tools/common/src/lib.rs)
- [tools/common/src/version.rs](tools/common/src/version.rs)
- [tools/lief-patchelf/Cargo.toml](tools/lief-patchelf/Cargo.toml)
- [tools/lief-patchelf/README.md](tools/lief-patchelf/README.md)
- [tools/lief-patchelf/src/main.rs](tools/lief-patchelf/src/main.rs)

</details>



The LIEF Rust API provides type-safe, idiomatic Rust bindings for parsing, analyzing, and modifying binary executable formats. It supports ELF, PE, Mach-O, and others through a layered architecture bridging the C++ core library to Rust code. This page details the architecture, implementation, data flows, interface design, and usage patterns of these Rust bindings.

For the Python API, see [6.1 Python API]. For the C++ core design, see [2 Core Architecture].

---

## Architecture Overview

The Rust API architecture consists of multiple layers bridging the LIEF C++ library and idiomatic Rust user-facing APIs. It utilizes `cxx` and `autocxx` crates to generate safe FFI bindings.

### Layered Design

```mermaid
graph TB
    subgraph "Rust Application Layer"
        UserCode["User Rust code"]
        GenericAPI["Generic Binary Trait (`lief::generic::Binary`)"]
        FormatAPIs["Format-Specific APIs (`lief::elf::Binary`, `lief::pe::Binary`, `lief::macho::Binary`)"]
    end
    
    subgraph "High-Level Rust API (`lief` crate)"
        ElfBinary["`lief::elf::Binary`"]
        PeBinary["`lief::pe::Binary`"]
        MachOBinary["`lief::macho::Binary`"]
        CommonTraits["`lief::generic::Binary` trait"]
        IteratorMacros["`declare_iterator!` macros"]
    end
    
    subgraph "FFI Layer (`lief-ffi` crate)"
        FFIBindings["`autocxx`-generated bindings"]
        ElfFFI["`ffi::ELF_Binary`"]
        PeFFI["`ffi::PE_Binary`"]
        MachOFFI["`ffi::MachO_Binary`"]
        CxxBridge["`cxx::UniquePtr` wrappers"]
    end
    
    subgraph "C++ Bridge Layer"
        RustHeaders["`api/rust/include/*.hpp`"]
        ElfBridge["`ELF_Binary` C++ class"]
        PeBridge["`PE_Binary` C++ class"]
        MachOBridge["`MachO_Binary` C++ class"]
    end
    
    subgraph "LIEF Core (C++)"
        CoreELF["`LIEF::ELF::Binary`"]
        CorePE["`LIEF::PE::Binary`"]
        CoreMachO["`LIEF::MachO::Binary`"]
    end
    
    UserCode -->|uses| GenericAPI
    UserCode -->|uses| FormatAPIs
    
    GenericAPI -->|implemented_by| CommonTraits
    FormatAPIs -->|wraps| ElfBinary
    FormatAPIs -->|wraps| PeBinary  
    FormatAPIs -->|wraps| MachOBinary
    
    ElfBinary -->|wraps| ElfFFI
    PeBinary -->|wraps| PeFFI
    MachOBinary -->|wraps| MachOFFI
    
    CommonTraits -->|calls| CxxBridge
    IteratorMacros -->|generate| FFIBindings
    
    ElfFFI -->|bridge_to| ElfBridge
    PeFFI -->|bridge_to| PeBridge
    MachOFFI -->|bridge_to| MachOBridge
    CxxBridge -->|calls| RustHeaders
    
    ElfBridge -->|wraps| CoreELF
    PeBridge -->|wraps| CorePE
    MachOBridge -->|wraps| CoreMachO
```

This design cleanly separates concerns:

- The **LIEF Core (C++)** implements robust format parsers and builders.
- The **C++ Bridge Layer** adds lightweight C++ classes exposing stable ABI for the Rust FFI.
- The **FFI Layer** auto-generates Rust-compatible bindings for the bridge classes using `autocxx`.
- The **High-Level Rust API** wraps FFI pointers safely, providing idiomatic Rust types, traits, and iterators.
- The **Rust Application Layer** uses these high-level APIs.

Sources:  
[api/rust/cargo/lief/Cargo.toml:18-25](), [api/rust/cargo/lief-ffi/Cargo.toml:9-11](), [api/rust/cargo/lief/src/elf/binary.rs:54-56]()

---

## Build System and Precompilation

The Rust API build uses a multi-step process with precompiled assets to optimize build time.

### Build Process Flow

```mermaid
graph LR
    subgraph "Build Initiation"
        CargoInit["`cargo build`"]
        BuildScript["`lief-build` crate (build.rs script)"]
        PrecompiledCheck["Checks `LIEF_RUST_PRECOMPILED`"]
    end
    
    subgraph "Precompiled Asset Sources"
        GitHubReleases["GitHub Releases"]
        S3Bucket["S3 Nightly Builds"]
        LocalCache["Local Precompiled Directory"]
    end
    
    subgraph "Generated Files"
        AutocxxRS["`autocxx-autocxx_ffi-gen.rs` (Rust FFI bindings)"]
        LiefStatic["`libLIEF.a` (Core static lib)"]
        CxxStatic["`liblief-sys.a` (C++ bridge lib)"]
    end
    
    subgraph "FFI Code Generation"
        AutocxxBuild["`autocxx-build` proc-macro"]
        CppHeaders["C++ Bridge Headers"]
        FFIGen["`lief-ffigen` code generator"]
    end
    
    CargoInit --> BuildScript
    BuildScript --> PrecompiledCheck
    
    PrecompiledCheck -->|download| GitHubReleases
    PrecompiledCheck -->|download| S3Bucket
    PrecompiledCheck -->|use| LocalCache
    
    GitHubReleases --> AutocxxRS
    S3Bucket --> LiefStatic
    LocalCache --> CxxStatic
    
    FFIGen --> AutocxxBuild
    AutocxxBuild --> CppHeaders
    CppHeaders --> AutocxxRS
```

The build script decides whether to:

- Download precompiled static libraries and the generated FFI Rust binding files from GitHub, S3, or local cache.
- Or generate the FFI interfaces locally by running the `lief-ffigen` code generator and autobuild process with `autocxx`.

Sources:  
[api/rust/cargo/lief-build/src/lib.rs:177-205](), [doc/sphinx/api/rust/index.rst:49-72](), [doc/sphinx/api/rust/index.rst:117-129]()

### Configuration Options

The build and linking behavior is controlled by environment variables and features such as:

| Env/Feature               | Purpose                                            |
|--------------------------|---------------------------------------------------|
| `LIEF_RUST_PRECOMPILED`  | Enables use of precompiled assets if set          |
| `LIEF_RUST_S3_PREFIX`    | Custom prefix to download precompiled assets from S3|
| Target triple (`TARGET`)  | Determines platform-specific libraries to download|
| `cargo --offline`        | Will use local assets only, no network downloads  |

Build scripts link against the located static libs and expose linker hints to Rust.

Sources:  
[api/rust/cargo/lief-build/src/lib.rs:34-35](), [api/rust/cargo/lief-build/src/lib.rs:187-190](), [api/rust/cargo/lief-build/src/lib.rs:55-65]()

---

## FFI Layer (`lief-ffi` crate)

The `lief-ffi` crate offers the low-level Foreign Function Interface bridging Rust with C++.

### FFI Generation Pipeline

```mermaid
graph TB
    subgraph "C++ Bridge Headers"
        ELFHeader["`api/rust/include/LIEF/rust/ELF/Binary.hpp`"]
        PEHeader["`api/rust/include/LIEF/rust/PE/Binary.hpp`"]  
        MachOHeader["`api/rust/include/LIEF/rust/MachO/Binary.hpp`"]
        CommonHeader["`api/rust/include/LIEF/rust/Abstract/Binary.hpp`"]
    end
    
    subgraph "autocxx Configuration"
        FFIConfig["`api/rust/cargo/lief-ffi/Cargo.toml`"]
        IncludeSpec["`autocxx` dependency & include paths"]
        GenerateSpec["`lief-ffigen` code generation logic"]
    end
    
    subgraph "Generated FFI Bindings"
        FFIStructs["`ffi::ELF_Binary`, `ffi::PE_Binary`, etc."]
        FFIIterators["Generated iterator wrappers"]
        FFIMethods["C++ method wrapping"]
        CxxWrappers["`cxx::UniquePtr` wrappers"]
    end
    
    ELFHeader --> IncludeSpec
    PEHeader --> IncludeSpec  
    MachOHeader --> IncludeSpec
    CommonHeader --> IncludeSpec
    
    IncludeSpec --> GenerateSpec
    GenerateSpec --> FFIStructs
    GenerateSpec --> FFIIterators
    GenerateSpec --> FFIMethods
    FFIMethods --> CxxWrappers
```

The C++ bridge classes (e.g., `ELF_Binary`) wrap underlying LIEF components to expose ABI-stable APIs compatible with `autocxx`. This enables automated generation of Rust-safe bindings.

Sources:  
[api/rust/include/LIEF/rust/ELF/Binary.hpp:111-122](), [api/rust/cargo/lief-ffi/Cargo.toml:10-11](), [doc/sphinx/api/rust/index.rst:31-34]()

### Important FFI Components

| FFI Class         | Purpose                            | Bridge File                              |
|-------------------|----------------------------------|----------------------------------------|
| `ffi::ELF_Binary` | Wrapper for ELF binary interface | `api/rust/include/LIEF/rust/ELF/Binary.hpp` |
| `ffi::PE_Binary`  | Wrapper for PE binary interface  | `api/rust/include/LIEF/rust/PE/Binary.hpp`  |
| `ffi::MachO_Binary` | Wrapper for Mach-O binary interface | `api/rust/include/LIEF/rust/MachO/Binary.hpp` |
| `ffi::AbstractBinary` | Common binary abstraction       | `api/rust/include/LIEF/rust/Abstract/Binary.hpp` |

The FFI also includes generated iterator wrappers and parser configuration structures.

Sources:  
[api/rust/include/LIEF/rust/ELF/Binary.hpp:64-111](), [api/rust/include/LIEF/rust/ELF/Binary.hpp:111-123]()

---

## High-Level API Layer (`lief` crate)

The `lief` crate provides safe, idiomatic Rust wrappers over `lief-ffi`, exposing robust iterators, error handling, and type-safe enums.

### Generic and Specific Binary Interfaces

```mermaid
graph TB
    subgraph "Generic Interface"
        BinaryEnum["`lief::Binary` enum"]
        GenericTrait["`lief::generic::Binary` trait"]
        CommonMethods["Common Methods e.g. `entrypoint()`, `sections()`, `symbols()`"]
    end
    
    subgraph "Format Specific Implementations"
        ELFBinary["`lief::elf::Binary`"]
        PEBinary["`lief::pe::Binary`"]
        MachOBinary["`lief::macho::Binary`"]
        FatBinary["`lief::macho::FatBinary`"]
    end
    
    subgraph "Format-Specific Features"
        ELFFeatures["`dynamic_entries()`, `relocations()`, `symbol_versioning()`"]
        PEFeatures["`imports()`, `exports()`, `authenticode()`"]
        MachOFeatures["`commands()`, `load_commands()`, `binding_info()`"]
    end
    
    BinaryEnum -->|variant| ELFBinary
    BinaryEnum -->|variant| PEBinary
    BinaryEnum -->|variant| MachOBinary
    
    GenericTrait -->|implemented_for| ELFBinary
    GenericTrait -->|implemented_for| PEBinary
    GenericTrait -->|implemented_for| MachOBinary
    
    ELFBinary --> ELFFeatures
    PEBinary --> PEFeatures
    MachOBinary --> MachOFeatures
    
    CommonMethods --> GenericTrait
```

This trait-based polymorphism allows generic code to work seamlessly across formats while preserving access to format-specific features.

Sources:  
[api/rust/cargo/lief/src/lib.rs:36-55](), [api/rust/cargo/lief/src/elf/binary.rs:54-56](), [api/rust/cargo/lief/src/lib.rs:69-70]()

---

### ELF Binary API Details

The ELF binary type offers a comprehensive interface reflecting the complexity of the ELF format:

```mermaid
graph LR
    subgraph "ELF binary core"
        ELFBinaryStruct["`elf::Binary` struct"]
        FFIPtr["`cxx::UniquePtr<ffi::ELF_Binary>`"]
        FromFFITrait["`FromFFI` trait impl for ELF_Binary"]
    end
    
    subgraph "Parsing Support"
        ParseStatic["`Binary::parse(path)`"]
        ParseConfig["`Binary::parse_with_config(path, config)`"]
        ParserConfig["`elf::parser_config::Config`"]
    end
    
    subgraph "Binary Components"
        Header["`header() -> elf::Header`"]
        Sections["`sections() -> Sections` iterator"]
        Segments["`segments() -> Segments` iterator"]
        Symbols["`dynamic_symbols()`, `symtab_symbols()`"]
    end
    
    subgraph "Dynamic Features"
        DynamicEntries["`dynamic_entries()` iterator"]
        Relocations["`dynamic_relocations()`, `pltgot_relocations()` iterators"]
        SymbolVersioning["`symbols_version_requirement()`"]
        Notes["`notes()` iterator"]
    end
    
    ParseStatic --> ELFBinaryStruct
    ParseConfig --> ParserConfig
    ParserConfig --> ELFBinaryStruct
    
    ELFBinaryStruct --> FFIPtr
    FFIPtr --> FromFFITrait
    
    ELFBinaryStruct --> Header
    ELFBinaryStruct --> Sections
    ELFBinaryStruct --> Segments
    ELFBinaryStruct --> Symbols
    ELFBinaryStruct --> DynamicEntries
    ELFBinaryStruct --> Relocations
    ELFBinaryStruct --> SymbolVersioning
    ELFBinaryStruct --> Notes
```

Key methods include:

| Method                  | Description                                | Source |
|-------------------------|--------------------------------------------|--------|
| `parse`                 | Parse ELF binary from file path            | [api/rust/cargo/lief/src/elf/binary.rs:74-80]() |
| `parse_with_config`     | Parse ELF binary with options config       | [api/rust/cargo/lief/src/elf/binary.rs:132-142]() |
| `header`                | Get ELF header                             | [api/rust/cargo/lief/src/elf/binary.rs:93-95]() |
| `sections`              | Iterator over ELF sections                  | [api/rust/cargo/lief/src/elf/binary.rs:119-121]() |
| `add_dynamic_entry`     | Add a new dynamic entry                      | [api/rust/cargo/lief/src/elf/binary.rs:142-149]() |

Sources:  
[api/rust/cargo/lief/src/elf/binary.rs:54-160]()

---

### Iterator Pattern Implementation

LIEF uses the `declare_iterator!` macro to generate iterator wrappers for all binary elements. This macro abstracts lifetime and trait bounds managing C++ iterator wrappers.

```mermaid
graph TB
    subgraph "Iterator Macro System"
        DeclareIterator["`declare_iterator!` macro"]
        IteratorTraits["Iterator trait bounds for safe iteration"]
        LifetimeParams["Lifetime parameters"]
    end
    
    subgraph "Generated Iterator Types"
        Sections["`Sections<'a>`"]
        Segments["`Segments<'a>`"]
        DynamicEntries["`DynamicEntries<'a>`"]
        Symbols["`DynamicSymbols<'a>`"]
    end
    
    subgraph "FFI Iterator Bridges"
        FFISections["`ffi::ELF_Binary_it_sections`"]
        FFISegments["`ffi::ELF_Binary_it_segments`"]
        FFIDynamic["`ffi::ELF_Binary_it_dynamic_entries`"]
        FFISymbols["`ffi::ELF_Binary_it_dynamic_symbols`"]
    end
    
    DeclareIterator --> Sections
    DeclareIterator --> Segments
    DeclareIterator --> DynamicEntries
    DeclareIterator --> Symbols
    
    Sections --> FFISections
    Segments --> FFISegments
    DynamicEntries --> FFIDynamic
    Symbols --> FFISymbols
```

This consistent approach applies analogously across PE and Mach-O iterator types.

Sources:  
[api/rust/cargo/lief/src/elf/binary.rs:28](), [api/rust/include/LIEF/rust/ELF/Binary.hpp:124-132](), [api/rust/include/LIEF/rust/ELF/Binary.hpp:144-152]()

---

### Dynamic Entry Type System

The ELF dynamic entry system demonstrates Rust's handling of polymorphic C++ types via enums and traits.

| Entity                 | Role                                | Source                          |
|------------------------|-----------------------------------|--------------------------------|
| `Tag` enum             | Represents ELF dynamic tags (e.g., `NEEDED`, `SONAME`) | [api/rust/cargo/lief/src/elf/dynamic.rs:13-172]() |
| `DynamicEntry` trait   | Trait for all dynamic entry types  | [api/rust/cargo/lief/src/elf/dynamic.rs:23]()  |
| `Library`              | Specialized entry type for `DT_NEEDED` | [api/rust/cargo/lief/src/elf/dynamic.rs:10]()   |

This system ensures Rust type safety when interacting with C++ polymorphic hierarchies.

Sources:  
[api/rust/cargo/lief/src/elf/dynamic.rs:13-172](), [include/LIEF/ELF/DynamicEntry.hpp:36-47]()

---

## Usage Patterns

The Rust API supports both generic and format-specific usage with consistent memory safety and error handling.

### Generic Binary Analysis

```rust
fn main() {
    let path = std::env::args().last().unwrap();
    let mut file = std::fs::File::open(&path).expect("Cannot open file");

    match lief::Binary::from(&mut file) {
        Some(lief::Binary::ELF(elf)) => {
            // Work with ELF binary
        }
        Some(lief::Binary::PE(pe)) => {
            // Work with PE binary
        }
        Some(lief::Binary::MachO(macho)) => {
            // Work with Mach-O binary
        }
        None => {
            eprintln!("Failed to parse binary");
        }
    }
}
```

Sources:  
[api/rust/cargo/lief/src/lib.rs:33-55]()

### Format-Specific APIs

Each binary format exposes enriched APIs for format-specific features, e.g., ELF dynamic entries, PE imports, Mach-O load commands.

```rust
// ELF-specific example
if let Some(Binary::ELF(elf)) = Binary::parse("path/to/elf") {
    for entry in elf.dynamic_entries() {
        println!("{:?}", entry.tag());
    }
}

// Mach-O example
if let Some(Binary::MachO(macho)) = Binary::parse("path/to/macho") {
    for cmd in macho.commands() {
        println!("{:?}", cmd.kind());
    }
}
```

Sources:  
[api/rust/cargo/lief/src/elf/binary.rs:134-141](), [api/rust/cargo/lief/src/elf/binary.rs:151-154]()

---

# Summary

The Rust API in LIEF provides a powerful and type-safe interface to manipulate executable formats by bridging C++ core functionality through a well-designed FFI and idiomatic Rust wrappers. Utilizing Rust traits for a generic binary interface and macros for consistent iterator patterns, it enables flexible binary analysis with safety and ease of use.

Readers looking to extend or use this API should consult FFI bridge headers in `api/rust/include/LIEF/rust/`, the Rust crate source in `api/rust/crates/lief/src/`, and the build orchestration in `api/rust/cargo/lief-build`.

---

Sources:  
- [README.md:10-90]()  
- [api/rust/cargo/lief/Cargo.toml:18-25]()  
- [api/rust/cargo/lief-ffi/Cargo.toml:9-11]()  
- [api/rust/cargo/lief-build/src/lib.rs:34-65]()  
- [api/rust/cargo/lief-build/src/lib.rs:177-205]()  
- [api/rust/include/LIEF/rust/ELF/Binary.hpp:15-166]()  
- [api/rust/include/LIEF/rust/PE/Binary.hpp:15-165]()  
- [api/rust/include/LIEF/rust/MachO/Binary.hpp:16-180]()  
- [api/rust/cargo/lief/src/elf/binary.rs:20-160]()  
- [api/rust/cargo/lief/src/lib.rs:30-70]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/deploy.py](.github/deploy.py)
- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/linux-x86-64.yml](.github/workflows/linux-x86-64.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/windows-all.yml](.github/workflows/windows-all.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [api/python/CMakeLists.txt](api/python/CMakeLists.txt)
- [cmake/LIEFDependencies.cmake](cmake/LIEFDependencies.cmake)
- [cmake/LIEFOptions.cmake](cmake/LIEFOptions.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [include/LIEF/config.h.in](include/LIEF/config.h.in)
- [scripts/windows/package_sdk.py](scripts/windows/package_sdk.py)
- [scripts/windows/py-x64.toml](scripts/windows/py-x64.toml)
- [scripts/windows/py-x86.toml](scripts/windows/py-x86.toml)
- [scripts/windows/run_ctest.py](scripts/windows/run_ctest.py)
- [src/ELF/Note.cpp](src/ELF/Note.cpp)
- [src/PE/signature/SignatureParser.cpp](src/PE/signature/SignatureParser.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/api/test_python.py](tests/api/test_python.py)
- [tests/elf/test_core.py](tests/elf/test_core.py)
- [tests/elf/test_notes.py](tests/elf/test_notes.py)
- [tests/macho/test_library_injection.py](tests/macho/test_library_injection.py)
- [tests/pe/test_exports_mod.py](tests/pe/test_exports_mod.py)
- [tests/pe/test_imports_mod.py](tests/pe/test_imports_mod.py)
- [tests/pe/test_tls_mod.py](tests/pe/test_tls_mod.py)
- [tests/utils.py](tests/utils.py)

</details>



This document covers LIEF's development infrastructure, testing frameworks, and continuous integration/continuous deployment (CI/CD) pipeline. The development infrastructure ensures code quality, cross-platform compatibility, and automated testing across multiple architectures and operating systems.

For information about the CMake build system and dependency management, see [Build System & Dependencies](#7.1). For details about testing frameworks and quality assurance processes, see [Testing Infrastructure](#7.2). For information about the CI/CD pipeline implementation, see [CI/CD Pipeline](#7.3).

---

## CI/CD Pipeline Architecture

LIEF employs a comprehensive multi-platform CI/CD pipeline implemented with GitHub Actions. The pipeline covers Linux, macOS, Windows, Android platforms, and pull request validations, ensuring cross-platform compatibility and automated quality assurance.

### Platform Coverage Matrix

The following diagram maps the natural language CI/CD workflows to their corresponding code artifacts and tools:

```mermaid
graph TB
    subgraph "GitHub_Actions_Workflows_(Natural_Language_Space)"
        LinuxX64["linux-x86-64.yml<br/>manylinux_2_28_x86_64"]
        MacOS["osx.yml<br/>macos-14 (x64 + arm64)"]
        Windows["windows-all.yml<br/>windows-2022 (x64 + x86)"]
        Android["android.yml<br/>Android (arm + arm64)"]
        PR["pr.yml<br/>Pull Request Validation"]
    end
    
    subgraph "Code_Entities_(Code_Space)"
        SDK["SDK_Artifacts<br/>.tar.gz / .zip"]
        Wheels["Python_Wheels<br/>api/python"]
        TestRunner["tests/run_pytest.py"]
        Deployer[".github/deploy.py"]
    end
    
    LinuxX64 --> SDK
    LinuxX64 --> Wheels
    LinuxX64 --> TestRunner
    LinuxX64 --> Deployer
    
    MacOS --> SDK
    MacOS --> Wheels
    MacOS --> TestRunner
    
    Windows --> SDK
    Windows --> Wheels
    Windows --> TestRunner
    
    Android --> SDK
    
    PR --> TestRunner
```

This design allows artifact production (SDKs and Python wheels), testing execution, and deployment automation to operate coordinated across platforms.

### Workflow Trigger Strategy

The pipeline’s workflows are triggered based on events and branch/commit criteria:

| Workflow           | Trigger                    | Skip Condition                      |
|--------------------|----------------------------|-----------------------------------|
| linux-x86-64.yml   | Push to `main`             | Skip if commit message includes `[skip-test]` |
| windows-all.yml     | Push to `main`             | Skip if commit message includes `[skip-test]` |
| windows-quick.yml   | All branches except `main` | No skip condition                 |
| pr.yml              | Pull request, manual dispatch | No skip condition                |

This strategy helps reduce redundant test runs while protecting `main` with rigorous automated testing.

---

## Testing Infrastructure

LIEF's testing infrastructure integrates several frameworks and strategies to uphold robust quality assurance for all supported formats and platforms.

### Test Execution Pipeline

Testing relies on environment variables to manage sample locations and build artifacts, orchestrating Python and C++ tests through multiple tools:

```mermaid
graph LR
    subgraph "Test_Configuration_(Code_Space)"
        Samples["tests/dl_samples.py"]
        Reqs["tests/requirements.txt"]
        PyConf["PYLIEF_CONF (TOML)"]
    end
    
    subgraph "Test_Execution"
        PyTest["python tests/run_pytest.py"]
        CTest["ctest --test-dir"]
        ToolsCheck["python tests/run_tools_check.py"]
        Fuzz["python tests/elf/fuzzing.py"]
    end
    
    subgraph "Environment_Variables"
        SDIR["LIEF_SAMPLES_DIR"]
        BDIR["LIEF_BUILD_DIR"]
    end
    
    Samples --> SDIR
    SDIR --> PyTest
    SDIR --> Fuzz
    BDIR --> CTest
    BDIR --> ToolsCheck
    Reqs --> PyTest
    PyConf --> PyTest
```

- **Python Testing** is mainly executed through `tests/run_pytest.py`, benefitting from sample binaries downloaded via `tests/dl_samples.py`.
- **C++ Testing** runs through `ctest` with build directory specified by `LIEF_BUILD_DIR`.
- **Tools Check** scripts validate supporting utilities.
- **Fuzz Testing** targets critical components (notably ELF parser) using `tests/elf/fuzzing.py` and the Melkor fuzzer.

### Fuzzing Integration

Automated fuzzing is integrated using the Melkor ELF fuzzer:

- The CMake `tests/CMakeLists.txt` includes an `ExternalProject_Add` for Melkor setup, triggering `make` to build the fuzzer.
- The python fuzzing script runs in CI to validate ELF parser robustness, consuming seeds like `ls`, `openssl`, and `nm` binaries.

### Test Sample Management

Large binary samples are stored outside the repository and dynamically downloaded at test time:

- The `tests/dl_samples.py` script downloads and caches the test fuzzing samples in `LIEF_SAMPLES_DIR`.
- This avoids bloating the repository while maintaining reproducible test environments.

---

## Build Caching and Optimization

The CI/CD pipeline utilizes caching layers and compiler launchers to speed up build times:

- **Linux/macOS:** Use `ccache` controlled by `CCACHE_DIR` (example: `/home/pylief/.ccache`), cached persistently in GitHub workflows for enhanced incremental build speed.
- **Windows:** Use `sccache` with dedicated cache directories and a persistent background server controlled by workflow steps (`sccache --start-server` and `sccache --stop-server`).

These optimizations significantly reduce build latency during CI runs.

---

## Deployment System

LIEF deployment automates the upload and distribution of built artifacts (SDK tarballs, Python wheels) to S3-compatible object storage, enabling public availability.

### Deployment Architecture Overview

The deployment is orchestrated by the `.github/deploy.py` script managing uploads via the `S3Manager` class:

| Method           | Purpose                                   | Code Location                  |
|------------------|-------------------------------------------|-------------------------------|
| `push_wheel()`   | Upload Python `.whl` files                | `.github/deploy.py:100-107`   |
| `push_sdk()`     | Upload SDK `.zip` or `.tar.gz`            | `.github/deploy.py:109-116`   |
| `upload_wheels_sdk()` | Traverse directories and upload matching files | `.github/deploy.py:145-162`  |
| `generate_index()`| Generate HTML index listing of artifacts | `.github/deploy.py:169-177`   |

This deployment tool is invoked at the end of platform-specific workflows inside Docker containers prepared for deployment, e.g., `liefproject/deploy`.

The deployment system creates artifact indexes and keeps the storage organized under `/sdk` and `/lief` prefixes.

---

## Summary Diagram: Development & Testing Infrastructure

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      DevInfra["Development Infrastructure"]
      TestingFrameworks["Testing Frameworks"]
      CICD["CI/CD Pipeline"]
    end

    subgraph "Code_Entity_Space"
      CMakeLists["CMakeLists.txt (Build Configuration)"]
      ExternalDeps["cmake/LIEFDependencies.cmake (Third-party libs)"]
      PyBindingsCMake["api/python/CMakeLists.txt (Python Bindings)"]
      LinuxWorkflow[".github/workflows/linux-x86-64.yml"]
      MacOSWorkflow[".github/workflows/osx.yml"]
      WinWorkflow[".github/workflows/windows-all.yml"]
      TestsCMake["tests/CMakeLists.txt (Testing Setup)"]
      DeployPy[".github/deploy.py (Deployment Script)"]
      Fuzzing["Melkor Fuzzer (ExternalProject in tests/CMakeLists.txt)"]
      TestScripts["tests/run_pytest.py & tests/elf/fuzzing.py"]
    end

    DevInfra --> CMakeLists
    DevInfra --> ExternalDeps
    DevInfra --> PyBindingsCMake

    CICD --> LinuxWorkflow
    CICD --> MacOSWorkflow
    CICD --> WinWorkflow
    CICD --> DeployPy

    TestingFrameworks --> TestsCMake
    TestingFrameworks --> TestScripts
    TestingFrameworks --> Fuzzing

    LinuxWorkflow --> DeployPy
    MacOSWorkflow --> DeployPy
    WinWorkflow --> DeployPy
```

---

## References

- CMake build setup and dependencies: [CMakeLists.txt:1-180](), [cmake/LIEFDependencies.cmake:1-130](), [api/python/CMakeLists.txt:1-159]()
- GitHub Actions workflows: [.github/workflows/linux-x86-64.yml:1-179](), [.github/workflows/osx.yml:1-213](), [.github/workflows/windows-all.yml:1-191](), [.github/workflows/pr.yml:1-92]()
- Testing framework CMake and fuzzing integration: [tests/CMakeLists.txt:1-46]()
- Python testing utilities and sample management: [tests/utils.py:1-232]()
- Deployment Python script: [.github/deploy.py:1-180]()

---

For deep dives into the specific components described here, navigate to the child pages:

- [Build System & Dependencies](#7.1)
- [Testing Infrastructure](#7.2)
- [CI/CD Pipeline](#7.3)

---

# Page: Build System & Dependencies

# Build System & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [api/python/CMakeLists.txt](api/python/CMakeLists.txt)
- [api/python/backend/__init__.py](api/python/backend/__init__.py)
- [api/python/backend/dynamic_provider.py](api/python/backend/dynamic_provider.py)
- [api/python/backend/versioning.py](api/python/backend/versioning.py)
- [api/python/pyproject.toml](api/python/pyproject.toml)
- [api/python/ty.toml](api/python/ty.toml)
- [cmake/LIEF.pc.in](cmake/LIEF.pc.in)
- [cmake/LIEFCompilerDetection.cmake](cmake/LIEFCompilerDetection.cmake)
- [cmake/LIEFCompilerFlags.cmake](cmake/LIEFCompilerFlags.cmake)
- [cmake/LIEFConfig.cmake.in](cmake/LIEFConfig.cmake.in)
- [cmake/LIEFDependencies.cmake](cmake/LIEFDependencies.cmake)
- [cmake/LIEFGit.cmake](cmake/LIEFGit.cmake)
- [cmake/LIEFOptions.cmake](cmake/LIEFOptions.cmake)
- [cmake/LIEFRuntime.cmake](cmake/LIEFRuntime.cmake)
- [config/mbedtls/psa_config.h](config/mbedtls/psa_config.h)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [include/LIEF/MachO/CodeSignature.hpp](include/LIEF/MachO/CodeSignature.hpp)
- [include/LIEF/MachO/DyldExportsTrie.hpp](include/LIEF/MachO/DyldExportsTrie.hpp)
- [include/LIEF/MachO/ExportInfo.hpp](include/LIEF/MachO/ExportInfo.hpp)
- [include/LIEF/config.h.in](include/LIEF/config.h.in)
- [include/LIEF/range.hpp](include/LIEF/range.hpp)
- [include/LIEF/runtime/config.h.in](include/LIEF/runtime/config.h.in)
- [package/CMakeLists.txt](package/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ELF/CMakeLists.txt](src/ELF/CMakeLists.txt)
- [src/MachO/CodeSignature.cpp](src/MachO/CodeSignature.cpp)
- [src/MachO/CodeSignatureDir.cpp](src/MachO/CodeSignatureDir.cpp)
- [src/MachO/DataInCode.cpp](src/MachO/DataInCode.cpp)
- [src/MachO/DyldEnvironment.cpp](src/MachO/DyldEnvironment.cpp)
- [src/MachO/DyldExportsTrie.cpp](src/MachO/DyldExportsTrie.cpp)
- [src/MachO/FilesetCommand.cpp](src/MachO/FilesetCommand.cpp)
- [src/MachO/LinkerOptHint.cpp](src/MachO/LinkerOptHint.cpp)
- [src/MachO/SegmentSplitInfo.cpp](src/MachO/SegmentSplitInfo.cpp)
- [src/MachO/SubFramework.cpp](src/MachO/SubFramework.cpp)
- [src/PE/CMakeLists.txt](src/PE/CMakeLists.txt)
- [src/PE/signature/SignatureParser.cpp](src/PE/signature/SignatureParser.cpp)
- [src/mbedtls_init.cpp](src/mbedtls_init.cpp)
- [src/mbedtls_init.hpp](src/mbedtls_init.hpp)
- [src/mbedtls_wraps.h](src/mbedtls_wraps.h)
- [src/range.cpp](src/range.cpp)
- [src/threading_alt.cpp](src/threading_alt.cpp)
- [src/threading_alt.h](src/threading_alt.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This document covers LIEF's CMake-based build system, dependency management architecture, and cross-platform build configuration. The build system supports multiple target formats, language bindings, and deployment scenarios through a modular configuration approach.

For information about testing infrastructure and CI/CD pipeline configuration, see [Testing Infrastructure](#7.2) and [CI/CD Pipeline](#7.3).

## Build System Architecture

LIEF uses CMake as its primary build system with a minimum required version of 3.24 [CMakeLists.txt:1-2](). The build system is designed around a core library target (`LIB_LIEF`) [CMakeLists.txt:111-124]() with optional language binding targets and extensive configuration options.

### Core Build Structure

```mermaid
graph TB
    subgraph "Main CMake Configuration"
        MainCMake["CMakeLists.txt<br/>Project Setup & Core Target"]
        LIEFOptions["cmake/LIEFOptions.cmake<br/>Build Configuration Options & Feature Flags"]
        LIEFDeps["cmake/LIEFDependencies.cmake<br/>Third-party Dependency Management"]
        CompilerDetect["cmake/LIEFCompilerDetection.cmake<br/>Compiler Feature Detection"]
        CompilerFlags["cmake/LIEFCompilerFlags.cmake<br/>Compiler Flags & Warnings"]
        GitVersion["cmake/LIEFGit.cmake<br/>Git-based Version Extraction"]
        PackageConfig["package/CMakeLists.txt<br/>CPack Package Configuration"]
    end
    
    subgraph "Core Library Target"
        LibLIEF["LIB_LIEF<br/>Main static/shared library target"]
        SrcDir["src/ directory<br/>Platform & Format-specific source files"]
        IncludeDir["include/ directory<br/>Public headers"]
        ConfigHeaders["Generated config headers<br/>version.h, config.h"]
    end
    
    subgraph "Language Binding Targets"
        PyLIEF["pyLIEF<br/>Python nanobind extension module"]
        PythonCMake["api/python/CMakeLists.txt<br/>Python binding build integration"]
        RustFFI["Rust Bindings<br/>autocxx generated bindings (optional)"]
        CAPI["C API<br/>Limited bindings support"]
    end
    
    subgraph "Third-party Dependencies"
        MbedTLS["mbedTLS<br/>Cryptography & X.509 support"]
        Spdlog["spdlog<br/>Logging framework"]
        JsonLib["nlohmann/json<br/>JSON serialization support"]
        Frozen["frozen<br/>constexpr containers"]
        Expected["tl::expected<br/>Error handling library"]
        TcbSpan["tcb::span<br/>C++20 span backport"]
        Nanobind["nanobind<br/>Python binding helper"]
    end
    
    MainCMake --> LIEFOptions
    MainCMake --> LIEFDeps
    MainCMake --> CompilerDetect
    MainCMake --> CompilerFlags
    MainCMake --> GitVersion
    MainCMake --> PackageConfig
    
    MainCMake --> LibLIEF
    LibLIEF --> SrcDir
    LibLIEF --> IncludeDir
    LibLIEF --> ConfigHeaders
    
    LibLIEF --> MbedTLS
    LibLIEF --> Spdlog
    LibLIEF --> JsonLib
    LibLIEF --> Frozen
    LibLIEF --> Expected
    LibLIEF --> TcbSpan
    
    LibLIEF -.-> PyLIEF
    PythonCMake --> PyLIEF
    PyLIEF --> LibLIEF
    
    RustFFI -.-> LibLIEF
    CAPI -.-> LibLIEF
    
    LIEFDeps --> MbedTLS
    LIEFDeps --> Spdlog
    LIEFDeps --> JsonLib
    LIEFDeps --> Frozen
    LIEFDeps --> Expected
    LIEFDeps --> TcbSpan
    LIEFDeps --> Nanobind
```

The core library target called `LIB_LIEF` compiles the essential source files and exposes an API for format parsing and manipulation [CMakeLists.txt:111-125](). It supports both static and shared builds with relevant conditional compilation options for symbol exporting and linking [CMakeLists.txt:180-182]().

Third-party dependencies such as mbedTLS, spdlog, and nlohmann/json are integrated either internally or externally, based on build options [CMakeLists.txt:127-155](). Python bindings use `nanobind` and are built as a separate extension module (`pyLIEF`) possibly linking statically or dynamically to `LIB_LIEF` [api/python/CMakeLists.txt:59-115]().

**Sources:**  
[CMakeLists.txt:1-125]( ), [cmake/LIEFOptions.cmake:1-240]( ), [cmake/LIEFDependencies.cmake:1-140]( ), [api/python/CMakeLists.txt:10-159]( )

### CMake Target Configuration

LIEF configures its C++ targets with modern standards (e.g., C++17 internally, C++11 publicly) and visibility presets for symbol hiding, primarily to reduce symbol leak and improve compile-times [CMakeLists.txt:170-180](). MSVC-specific options include compiling with `/bigobj` to address large object files and disabling various warnings for smoother builds [cmake/LIEFCompilerFlags.cmake:31-117]().

The build system can utilize compiler cache tools (`ccache` or `sccache`) if enabled via `LIEF_USE_CCACHE` option [CMakeLists.txt:54-72](). Compiler warnings and errors are tuned differently for MSVC and Clang/GCC, promoting critical warnings to errors (e.g., missing return values) and suppressing known benign warnings [cmake/LIEFCompilerFlags.cmake:3-30,31-110]().

For example, the C++ flags on GCC/Clang include `-Wall -Wextra -Wpedantic -Werror=return-type`, while MSVC includes `/W4` and targeted warning disables for noise reduction [cmake/LIEFCompilerFlags.cmake:3-30,31-110]().

**Sources:**  
[CMakeLists.txt:54-72,160-180]( ), [cmake/LIEFCompilerFlags.cmake:1-117]( )

## Dependency Management System

LIEF manages third-party dependencies through a hybrid mechanism combining internal vendoring, `FetchContent` based downloads, and optional external package detection [cmake/LIEFDependencies.cmake:1-75]().

### Core Dependencies

| Dependency       | Version / Info               | Role                                  |
|------------------|-----------------------------|-------------------------------------|
| mbedTLS          | 4.0.0.r0.gec4044008d        | Cryptography, TLS, X.509 certificate parsing [cmake/LIEFDependencies.cmake:30-150]() |
| spdlog           | Vendor 1.15.3 version        | High-performance logging [cmake/LIEFDependencies.cmake:142]()  |
| nlohmann/json    | 3.12.0                      | JSON serialization support [cmake/LIEFDependencies.cmake:7-20]()  |
| frozen           | f6dbec6                    | constexpr container library for JSON [cmake/LIEFOptions.cmake:119-126]()            |
| tl::expected     | 1.3.1                       | error handling type implementation [cmake/LIEFOptions.cmake:102-110]()             |
| tcb::span        | b70b0ff                     | C++20 `span` backport for wider compiler support [cmake/LIEFOptions.cmake:115-117]() |
| nanobind         | 2.13.0.r26.g6eeef765         | Python binding generator [api/python/CMakeLists.txt:20-40]()                      |

LIEF can be instructed to use external versions of these libraries instead of building the bundled ones via options such as `LIEF_OPT_MBEDTLS_EXTERNAL` and `LIEF_OPT_NLOHMANN_JSON_EXTERNAL` [cmake/LIEFOptions.cmake:107-113]().

When building with the internal mbedTLS, LIEF explicitly compiles a pre-defined set of source files covering its cryptography stack and PSA crypto abstraction layers [cmake/LIEFDependencies.cmake:55-150](). These files are included as sources to `LIB_LIEF` [CMakeLists.txt:127-154]().

**Sources:**  
[cmake/LIEFDependencies.cmake:1-140]( ), [cmake/LIEFOptions.cmake:90-140]( ), [CMakeLists.txt:127-155]( ), [api/python/CMakeLists.txt:16-31]( )

### Dependency Download and Integration Flow

```mermaid
graph LR
    FetchContent["CMake FetchContent"] --> MbedTLS_Internal["mbedTLS (Internal)"]
    FetchContent --> Json_Internal["nlohmann/json (Internal)"]
    FetchContent --> Frozen_Internal["frozen (Internal)"]
    FetchContent --> Expected_Internal["tl::expected (Internal)"]
    FetchContent --> TcbSpan_Internal["tcb::span (Internal)"]
    FetchContent --> Nanobind_Internal["nanobind (Internal)"]

    MbedTLS_External["mbedTLS (FindPackage)"] --> LibLIEF
    Spdlog_External["spdlog (FindPackage)"] --> LibLIEF
    Json_External["nlohmann/json (FindPackage)"] --> LibLIEF
    Nanobind_External["nanobind (FindPackage)"] --> pyLIEF

    subgraph BuildTargets
    LibLIEF["LIB_LIEF"]
    pyLIEF["pyLIEF Python Module"]
    end

    MbedTLS_Internal --> LibLIEF
    Json_Internal --> LibLIEF
    Frozen_Internal --> LibLIEF
    Expected_Internal --> LibLIEF
    TcbSpan_Internal --> LibLIEF
    Nanobind_Internal --> pyLIEF
    LibLIEF --> pyLIEF
```

The dependency integration respects user flags to enable/disable external or internal provisioning, allowing control over build time or compliance needs.

**Sources:**  
[cmake/LIEFDependencies.cmake:1-140]( ), [CMakeLists.txt:127-154]( ), [api/python/CMakeLists.txt:16-40]( )

## Build Configuration Options

LIEF offers a comprehensive set of CMake options defined in `cmake/LIEFOptions.cmake` to enable or disable features, select format support, or adjust build behaviors. Below are key categories:

### Format Support Flags

| Option           | Default | Description                                     |
|------------------|---------|------------------------------------------------|
| `LIEF_ELF`       | ON      | Enable ELF format support [cmake/LIEFOptions.cmake:166-168]()  |
| `LIEF_PE`        | ON      | Enable PE format support [cmake/LIEFOptions.cmake:170-172]()   |
| `LIEF_MACHO`     | ON      | Enable Mach-O format support [cmake/LIEFOptions.cmake:174-176]()|
| `LIEF_COFF`      | ON      | Enable COFF format support, depends on PE [cmake/LIEFOptions.cmake:178-180]() |
| `LIEF_DEX`       | ON      | Enable DEX format support (Android) [cmake/LIEFOptions.cmake:186-188]() |
| `LIEF_OAT`       | ON      | Enable OAT support; depends on ELF and DEX [cmake/LIEFOptions.cmake:182-184]() |
| `LIEF_VDEX`      | ON      | Enable VDEX support [cmake/LIEFOptions.cmake:190-192]()         |
| `LIEF_ART`       | ON      | Enable ART support [cmake/LIEFOptions.cmake:194-196]()          |

### Extended Feature Flags

| Option                     | Default | Description                                       |
|----------------------------|---------|--------------------------------------------------|
| `LIEF_DEBUG_INFO`          | OFF     | DWARF / PDB debug info support                    |
| `LIEF_OBJC`                | OFF     | Objective-C metadata support                      |
| `LIEF_DYLD_SHARED_CACHE`   | OFF     | Dyld shared cache format support                  |
| `LIEF_ASM`                 | OFF     | Assembler / Disassembler features                  |

### Build and Toolchain Options

| Option                      | Default | Description                                                |
|-----------------------------|---------|------------------------------------------------------------|
| `LIEF_USE_CCACHE`           | ON      | Use ccache/sccache to speed up compilation                |
| `LIEF_DISABLE_EXCEPTIONS`   | ON      | Disable C++ exceptions on core library                     |
| `LIEF_ASAN`                 | OFF     | Enable Address Sanitizer support                           |
| `LIEF_LSAN`                 | OFF     | Enable Leak Sanitizer support                              |
| `LIEF_TSAN`                 | OFF     | Enable Thread Sanitizer support                            |
| `LIEF_USAN`                 | OFF     | Enable Undefined Behavior Sanitizer support                |
| `LIEF_PYTHON_API`           | OFF     | Enable Python bindings                                     |
| `LIEF_PRECOMPILED`          | OFF     | Use precompiled LIEF library for bindings                  |
| `LIEF_EXTERNAL_SPDLOG`      | OFF     | Use external spdlog rather than bundled                    |
| `LIEF_OPT_NLOHMANN_JSON_EXTERNAL` | OFF | Use external nlohmann/json rather than bundled             |

Format support options can interdepend (e.g., `LIEF_PE` requires `LIEF_COFF` and vice versa) to ensure consistent build states [cmake/LIEFOptions.cmake:39-45]().

**Sources:**  
[cmake/LIEFOptions.cmake:3-160]( )

## Platform-Specific Configuration

### Compiler Flags and Warnings

Compiler flags are set conditionally based on detected compiler and platform in `cmake/LIEFCompilerFlags.cmake`. Highlights include:

- GCC/Clang: Enables strict warnings (`-Wall`, `-Wextra`, `-Wpedantic`) and promotes missing return statements to errors (`-Werror=return-type`) [cmake/LIEFCompilerFlags.cmake:3-14]().

- MSVC: Adds `/bigobj` flag, enables `/W4` and selectively disables excessive warnings that are known false positives or not relevant [cmake/LIEFCompilerFlags.cmake:31-90]().

- Exception handling is disabled if `LIEF_DISABLE_EXCEPTIONS` is set (`-fno-exceptions` on GCC/Clang, `/EHsc-` on MSVC).

- Parallel compilation on MSVC IDE via `/MP` flag respecting user-configurable number of jobs [cmake/LIEFCompilerFlags.cmake:102-114]().

```mermaid
graph LR
    subgraph "MSVC Compiler"
        BigObj["/bigobj"]
        MP["/MP (Parallel Compilation)"]
        NoMinMax["-DNOMINMAX Macro"]
        WarningLevels["/W4, Suppressed benign warnings"]
        NoExceptions["/EHsc- if exceptions disabled"]
    end
    
    subgraph "GCC/Clang Compiler"
        WallWarn["-Wall -Wextra"]
        PedanticWarn["-Wpedantic"]
        ReturnError["-Werror=return-type"]
        NoExceptions["-fno-exceptions if disabled"]
    end
    
    MSVC --> BigObj
    MSVC --> MP
    MSVC --> NoMinMax
    MSVC --> WarningLevels
    MSVC --> NoExceptions
    
    GccClang --> WallWarn
    GccClang --> PedanticWarn
    GccClang --> ReturnError
    GccClang --> NoExceptions
```

**Sources:**  
[cmake/LIEFCompilerFlags.cmake:1-117](), [CMakeLists.txt:170-175]()

### Sanitizer Support

LIEF supports standard sanitizers by enabling libraries and flags via CMake options in `LIEFOptions.cmake`:

| Sanitizer           | CMake Option             |
|---------------------|--------------------------|
| AddressSanitizer    | `LIEF_ASAN`              |
| LeakSanitizer       | `LIEF_LSAN`              |
| ThreadSanitizer     | `LIEF_TSAN`              |
| UndefinedSanitizer  | `LIEF_USAN`              |

When selected, linker flags for corresponding sanitizer runtime libraries are added during build, ensuring instrumentation and detection during execution [cmake/LIEFOptions.cmake:75-80](), [api/python/CMakeLists.txt:135-141]().

**Sources:**  
[cmake/LIEFOptions.cmake:75-80](), [api/python/CMakeLists.txt:135-141]()

## Python Binding Integration

The Python API is provided through the `pyLIEF` module, implemented using `nanobind` with a dedicated CMake build configuration in `api/python/CMakeLists.txt` [api/python/CMakeLists.txt:1-159]().

The Python extension build depends on `LIB_LIEF` and integrates the `nanobind` dependency either externally or through vendored sources managed via `FetchContent`. The build sets various target properties suitable for cross-platform compliance:

- Position-independent code
- C++17 standard requirement
- Visibility presets hidden for symbols
- Platform-specific suffixes for shared library extensions (`.so`, `.pyd`, `.a`, etc.)

Multiple options control Python ABI stability, free-threading support, static or shared linking, and editable install builds [api/python/CMakeLists.txt:40-70]().

When AddressSanitizer or ThreadSanitizer is enabled, Python module targets link against appropriate compiler-supplied sanitizer runtimes [api/python/CMakeLists.txt:130-140]().

### Python Build Integration Flow

```mermaid
graph TB
    SetupPy["api/python/backend/setup.py<br/>scikit-build-core backend entry"] 
    ConfigPy["api/python/backend/config.py<br/>Build model & configuration"]
    PyCMake["api/python/CMakeLists.txt<br/>nanobind_add_module(pyLIEF)<br/>Link to LIB_LIEF"]

    SetupPy --> ConfigPy
    ConfigPy --> PyCMake
    PyCMake --> LIB_LIEF["LIB_LIEF core library"]
```

This modular Python backend design decouples Python binding build logic from C++ core, allowing flexible adjustment of ABI and threading parameters.

**Sources:**  
[api/python/CMakeLists.txt:15-40, 135-142](), [api/python/backend/setup.py:1-40]() (from project context)

## Configuration Header Generation

The build system generates C++ configuration headers using CMake's `configure_file` to embed build options and version information. Two primary generated files are:

- `include/LIEF/version.h`: Defines semantic version macros for LIEF [CMakeLists.txt:208-217]()
- `include/LIEF/config.h`: Defines boolean macros indicating enabled modules and features, such as PE/ELF support, JSON usage, logging support, frozen integration, and external dependency usage [include/LIEF/config.h.in:21-54]()

These headers are automatically updated during build configuration and included in source code for compile-time feature gating.

```mermaid
graph LR
    ConfigTemplate["include/LIEF/config.h.in"]
    VersionTemplate["include/LIEF/version.h.in"]

    CMakeConfig["CMakeLists.txt<br/>Variables e.g. LIEF_PE_SUPPORT, LIEF_ELF_SUPPORT"]
    ConfigH["Generated include/LIEF/config.h"]
    VersionH["Generated include/LIEF/version.h"]

    ConfigTemplate --> ConfigH
    VersionTemplate --> VersionH
    CMakeConfig --> ConfigH
    CMakeConfig --> VersionH
```

This system ensures single-source-of-truth for configuration flags accessible both in CMake and source code.

**Sources:**  
[CMakeLists.txt:208-217](), [include/LIEF/config.h.in:21-54]()

## Packaging with CPack

LIEF uses CPack for packaging artifacts in multiple formats, configured in `package/CMakeLists.txt`.

- Package name, vendor, description, and contact information are defined explicitly [package/CMakeLists.txt:1-6]().
- Versioning uses configured `LIEF_VERSION_MAJOR`, `LIEF_VERSION_MINOR`, and `LIEF_VERSION_PATCH` [package/CMakeLists.txt:9-12]().
- Package file names are built using system architecture and OS, e.g., `Linux-x86_64` or `iOS-arm64` variants [package/CMakeLists.txt:14-26]().
- Format of packages is `.zip` for Windows and `.tgz` for other platforms [package/CMakeLists.txt:34-38]().
  
CPack is included at the end to enable integration with `cmake --build` and install workflows [package/CMakeLists.txt:40]().

**Sources:**  
[package/CMakeLists.txt:1-40]()

---

This detailed summary covers the main components and mechanisms of LIEF's build system, including dependency handling, platform-specific configurations, Python binding integration, and packaging setup.

# References

- Main CMakeLists: [CMakeLists.txt:1-125,127-180,208-217]()
- Dependency configuration: [cmake/LIEFDependencies.cmake:1-140]()
- Build options: [cmake/LIEFOptions.cmake:1-160,90-140]()
- Compiler flags: [cmake/LIEFCompilerFlags.cmake:1-117]()
- Python bindings: [api/python/CMakeLists.txt:1-159]()
- Config headers: [include/LIEF/config.h.in:21-54]()
- Packaging: [package/CMakeLists.txt:1-40]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [api/python/examples/dwarf_editor.py](api/python/examples/dwarf_editor.py)
- [api/python/examples/runtime_linux.py](api/python/examples/runtime_linux.py)
- [api/python/src/MachO/objects/pySection.cpp](api/python/src/MachO/objects/pySection.cpp)
- [api/python/src/MachO/objects/pySymbol.cpp](api/python/src/MachO/objects/pySymbol.cpp)
- [api/python/src/pylief-pch.hpp](api/python/src/pylief-pch.hpp)
- [doc/code/python/coff.py](doc/code/python/coff.py)
- [doc/code/python/elf.py](doc/code/python/elf.py)
- [doc/code/python/macho.py](doc/code/python/macho.py)
- [include/LIEF/ELF/DynamicEntryFlags.hpp](include/LIEF/ELF/DynamicEntryFlags.hpp)
- [include/LIEF/ELF/Symbol.hpp](include/LIEF/ELF/Symbol.hpp)
- [include/LIEF/MachO/Symbol.hpp](include/LIEF/MachO/Symbol.hpp)
- [prek.toml](prek.toml)
- [profiling/CMakeLists.txt](profiling/CMakeLists.txt)
- [profiling/elf_profiler.cpp](profiling/elf_profiler.cpp)
- [profiling/macho_profiler.cpp](profiling/macho_profiler.cpp)
- [profiling/oat_profiler.cpp](profiling/oat_profiler.cpp)
- [profiling/pe_profiler.cpp](profiling/pe_profiler.cpp)
- [src/Abstract/json_internal.hpp](src/Abstract/json_internal.hpp)
- [src/ELF/Note.cpp](src/ELF/Note.cpp)
- [src/ELF/Symbol.cpp](src/ELF/Symbol.cpp)
- [src/MachO/Symbol.cpp](src/MachO/Symbol.cpp)
- [src/PE/json_internal.hpp](src/PE/json_internal.hpp)
- [src/lief-pch.hpp](src/lief-pch.hpp)
- [src/visitors/json.hpp](src/visitors/json.hpp)
- [tests/api/test_python.py](tests/api/test_python.py)
- [tests/elf/test_core.py](tests/elf/test_core.py)
- [tests/elf/test_issues.py](tests/elf/test_issues.py)
- [tests/elf/test_notes.py](tests/elf/test_notes.py)
- [tests/macho/test_dyld_chained.py](tests/macho/test_dyld_chained.py)
- [tests/macho/test_library_injection.py](tests/macho/test_library_injection.py)
- [tests/pe/test_authenticode.py](tests/pe/test_authenticode.py)
- [tests/pe/test_exports_mod.py](tests/pe/test_exports_mod.py)
- [tests/pe/test_imphash.py](tests/pe/test_imphash.py)
- [tests/pe/test_imports_mod.py](tests/pe/test_imports_mod.py)
- [tests/pe/test_tls_mod.py](tests/pe/test_tls_mod.py)
- [tests/unittests/CMakeLists.txt](tests/unittests/CMakeLists.txt)
- [tests/unittests/pch.hpp](tests/unittests/pch.hpp)
- [tests/unittests/test_iterators.cpp](tests/unittests/test_iterators.cpp)
- [tests/utils.py](tests/utils.py)
- [third-party/Catch2-3.12.0.zip](third-party/Catch2-3.12.0.zip)

</details>



This document covers LIEF's comprehensive testing infrastructure, including test frameworks, test utilities, CI triggers, fuzzing infrastructure, profiling tools, and quality assurance processes. The testing system embraces unit tests, integration tests, fuzzing capabilities, and continuous integration workflows across multiple platforms and language bindings.

For details on the underlying build system configuration, see [7.1 Build System & Dependencies]().  
For information about the automated CI/CD pipeline and deployment, see [7.3 CI/CD Pipeline]().

---

## Test Framework Architecture

LIEF's testing infrastructure is organized with CMake's CTest framework orchestrating the testing lifecycle, Python's `pytest` for high-level integration and functional tests, and Catch2 for native C++ unit tests.

```mermaid
graph TB
    subgraph "CMake Test Configuration"
        CMakeTestRoot["tests/CMakeLists.txt<br/>enable_testing()"]
        CheckLiefTarget["check-lief target<br/>CMAKE_CTEST_COMMAND"]
        CTestFramework["CTest Framework<br/>--parallel 1 --progress"]
    end
    
    subgraph "Test Suites"
        UnitTestSuite["tests/unittests/<br/>Catch2 C++ Tests"]
        PytestSuite["tests/pe/, tests/elf/, tests/macho/<br/>pytest Integration Tests"]
        ConflictTests["test_define_conflicts.cpp<br/>Header conflicts validation"]
    end
    
    subgraph "Fuzzing & Profiling"
        MelkorFuzzer["Melkor ELF Fuzzer<br/>ExternalProject_Add"]
        ProfilingTools["profiling/<br/>Format-specific profilers"]
    end
    
    subgraph "Utilities"
        PyUtils["tests/utils.py<br/>Platform & Sample helpers"]
        CppUtils["tests/unittests/utils.cpp<br/>C++ Test helpers"]
    end
    
    CMakeTestRoot --> CheckLiefTarget
    CMakeTestRoot --> UnitTestSuite
    CMakeTestRoot --> PytestSuite
    CMakeTestRoot --> ConflictTests
    
    CheckLiefTarget --> CTestFramework
    
    PytestSuite --> PyUtils
    UnitTestSuite --> CppUtils
    
    CMakeTestRoot --> MelkorFuzzer
    
    style CMakeTestRoot fill:#f9f9f9
    style CheckLiefTarget fill:#e8f4fd
    style MelkorFuzzer fill:#fff2e8
```

This structure allows easy addition and management of tests for different binary formats (ELF, PE, Mach-O, COFF), as well as supporting fuzz testing and profiling tools integrated into the CI system.

**Sources:** [tests/CMakeLists.txt:1-55](), [tests/unittests/CMakeLists.txt:1-37]()

---

## Python Testing Infrastructure (pytest)

Python testing serves as the backbone for integration and functional tests in LIEF, leveraging `pytest` for expressive and scalable test cases. Tests cover binary parsing, modification, serialization, and validation for all supported formats.

### Test Utilities and Helpers

The `tests/utils.py` module centralizes common testing utilities such as environment detection, sample file management, architecture/platform checks, and binary parsing helpers.

| Utility Function                    | Description                                                       | Location                      |
|-----------------------------------|-------------------------------------------------------------------|-------------------------------|
| `get_sample(filename)`             | Resolves absolute path of test binary samples via `LIEF_SAMPLES_DIR` env variable. | [tests/utils.py:20-83]()       |
| `parse_elf`, `parse_pe`, `parse_macho`, `parse_coff` | Parse binaries for ELF, PE, Mach-O, and COFF formats respectively. | [tests/utils.py:90-146]()      |
| Platform/Architecture checkers     | `is_linux()`, `is_windows()`, `is_osx()`, `is_x86_64()`, `is_aarch64()`, etc. | [tests/utils.py:160-203]()     |
| Execution helpers                 | `win_exec` to run and terminate Windows binaries during tests.    | [tests/utils.py:191-205]()     |
| Layout validation                 | `check_layout` to verify rebuilt binary layout correctness.       | [tests/utils.py:10-23]()       |

These utilities support writing concise and maintainable test code while handling cross-platform nuances.

---

### Example: PE Builder Validation with pytest

A typical testing pattern involves parsing a sample binary, modifying it (e.g., adding or modifying sections), writing changes, and then validating layout and functionality. For example, tests in `tests/pe/test_builder.py` demonstrate adding many sections to a PE binary, rebuilding, and verifying the output binary launches correctly on Windows:

- Parse original file.
- Call `add_section` repeatedly to add 20 sections.
- Write the modified binary and verify layout with the `check_layout` helper.
- On Windows x86_64, execute the binary to confirm successful launch.
  
This approach ensures that changes via LIEF's Builder system do not corrupt output files.

**Sources:** [tests/pe/test_builder.py:1-83](), [tests/utils.py:8-20]()

---

## C++ Unit Testing (Catch2)

For low-level and performance-critical components, LIEF contains extensive unit tests authored in C++ using the Catch2 framework, organized under `tests/unittests/`. These tests cover data structures, binary stream manipulation, hashing, and parser internals.

```mermaid
classDiagram
    class Catch2_Test_Runner {
        +main.cpp
        +unittests executable
    }
    class TestSuites {
        +test_binarystream.cpp
        +test_iterators.cpp
        +test_hash.cpp
        +test_pe.cpp
        +test_elf.cpp
    }
    Catch2_Test_Runner --> TestSuites : links & executes
    TestSuites ..> LIB_LIEF : validates
```

The test executable is configured through the `tests/unittests/CMakeLists.txt` file, which fetches Catch2 via `FetchContent` and links it against the LIEF library. All Catch2 tests are registered with CTest to integrate with the overall test suite.

**Sources:** [tests/unittests/CMakeLists.txt:1-42](), [tests/unittests/main.cpp:1-5]() (not included here, but implied)

---

## Fuzzing Infrastructure

LIEF integrates fuzz testing to catch bugs due to malformed or unexpected binary inputs. This is crucial given the complexity and security sensitivity of binary parsers.

### Melkor ELF Fuzzer

- **Integration:** Melkor, specialized for ELF, is included via CMake's `ExternalProject_Add` in the main test CMake configuration.
- **Automation:** The `tests/elf/fuzzing.py` Python script drives Melkor fuzzing runs, generating test ELF inputs, parsing them using `lief.parse()`, and detecting crashes or hangs.
- **Platform Target:** The Melkor fuzzing setup currently supports Linux x86-64 platforms.
  
This targeted fuzzing approach helps robustly test the ELF parsing subsystem against malicious or corrupted data.

### LLVMFuzzer (OSS-Fuzz) Integration

Although detailed source files aren't included here, LIEF is integrated with OSS-Fuzz, allowing continuous fuzzing with LLVMFuzzer on an external service, enhancing code robustness with automatic bug discovery over time.

**Sources:** [tests/CMakeLists.txt:12-33](), [tests/elf/fuzzing.py:1-80]() (not included fully but referenced)

---

## Profiling and Benchmarking Tools

Performance profiling is part of the testing infrastructure to ensure parsing and manipulation efficiency.

### Profiling Suite

- Source files: `elf_profiler.cpp`, `macho_profiler.cpp`, `pe_profiler.cpp`.
- Compilation flags disable compiler built-in allocators and keep frame pointers for accurate stack traces.
- Flags include: `-fno-builtin-malloc`, `-fno-omit-frame-pointer`, `-g`, `-gdwarf-5`, and `-O3`.
- The profilers are compiled as standalone executables and link against `LIB_LIEF`.

These profilers allow detailed performance analysis per binary format.

```cmake
set(PROFILING_FLAGS
    -fno-builtin-malloc -fno-builtin-calloc -fno-builtin-realloc
    -fno-builtin-free -fno-omit-frame-pointer -g -gdwarf-5 -O3)
```

### Benchmark Examples

Examples such as `examples/cpp/benchmark.cpp` provide benchmarks running various LIEF operations to measure performance across different binaries and formats, helping detect regressions early.

**Sources:** [profiling/CMakeLists.txt:1-30](), [examples/cpp/CMakeLists.txt]() (not fully shown)

---

## Quality Assurance Processes

### Header Conflict Detection

To avoid symbol and macro conflicts between LIEF headers and other dependencies, a dedicated test source `test_define_conflicts.cpp` is built and run to validate header hygiene.

### JSON Serialization Consistency

Serialization tests ensure that LIEF objects correctly serialize to JSON and retain expected structure and content. For instance, PE exports' forward information and signatures are validated via test cases like those in `tests/pe/test_forward_information.py`.

### Layout Validation

A key QA step involves the `check_layout` utility that validates the physical layout of rebuilt binaries, verifying no overlapping sections, unexpected alignment changes, or structural corruption occurred after modifications.

This is essential for verifying the "Builder" API which reconstitutes modified binaries.

---

## Summary Diagram: Testing Tools and Their Relations to Code Entities

```mermaid
graph TD
    subgraph "Testing Frameworks"
        Pytest["pytest<br/>in tests/pe/, tests/elf/, tests/macho/"]
        Catch2["Catch2<br/>in tests/unittests/"]
        CTest["CTest<br/>via tests/CMakeLists.txt"]
    end

    subgraph "Utilities"
        PyUtils["utils.py<br/>Platform & Samples"]
        CppUtils["utils.cpp<br/>C++ helpers"]
    end

    subgraph "Fuzzing"
        Melkor["Melkor ELF Fuzzer<br/>ExternalProject_Add"]
        FuzzScript["elf/fuzzing.py<br/>Conversion & fuzz loop"]
    end

    subgraph "Profiling"
        Profilers["Profiling code in profiling/"]
    end

    Pytest -->|Uses| PyUtils
    Catch2 -->|Uses| CppUtils
    CTest -->|Runs| Pytest & Catch2
    CTest -->|Runs| Melkor
    CTest -->|Runs| Profilers
    Melkor -->|Driven by| FuzzScript
```

---

## Summary Diagram: Mapping Testing Concepts to Code Entities

```mermaid
graph LR
    subgraph "Python Tests"
        parse_pe["parse_pe() in utils.py"]
        get_sample["get_sample() in utils.py"]
        test_authenticode["test_authenticode.py"]
    end

    subgraph "C++ Unit Tests"
        unittests_main["main.cpp in tests/unittests/"]
        test_binarystream["test_binarystream.cpp"]
        test_pe["test_pe.cpp"]
    end

    subgraph "Fuzzing Tools"
        melkor_fuzzer["Melkor ELF Fuzzer"]
        elf_fuzz_script["fuzzing.py"]
    end

    get_sample --> parse_pe
    parse_pe --> test_authenticode
    unittests_main --> test_binarystream
    unittests_main --> test_pe
    elf_fuzz_script --> melkor_fuzzer
```

---

# Conclusion

LIEF maintains a robust, multi-language, multi-tool testing infrastructure combining Python integration tests (`pytest`), native C++ unit tests (Catch2), fuzzing (Melkor ELF fuzzer, LLVMFuzzer), and performance profiling. The layered approach, augmented by utility helpers and CI integration, ensures that the library reliably parses, modifies, and writes complex binary formats across supported platforms while maintaining security and efficiency.

---

**Sources:**  
- [tests/CMakeLists.txt:1-55]()  
- [tests/unittests/CMakeLists.txt:1-42]()  
- [tests/utils.py:1-152]()  
- [tests/pe/test_builder.py:1-83]()  
- [tests/elf/fuzzing.py:1-80]()  
- [profiling/CMakeLists.txt:1-30]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/deploy.py](.github/deploy.py)
- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/linux-x86-64.yml](.github/workflows/linux-x86-64.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/windows-all.yml](.github/workflows/windows-all.yml)
- [api/python/backend/config.py](api/python/backend/config.py)
- [api/python/backend/setup.py](api/python/backend/setup.py)
- [api/python/build-requirements.txt](api/python/build-requirements.txt)
- [api/python/src/MachO/objects/pyLazyLoadDylibInfo.cpp](api/python/src/MachO/objects/pyLazyLoadDylibInfo.cpp)
- [api/rust/cmake-ffi/CMakeLists.txt](api/rust/cmake-ffi/CMakeLists.txt)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/sphinx/conf.py](doc/sphinx/conf.py)
- [doc/sphinx/sphinx_lief_doc/config/html_config.py](doc/sphinx/sphinx_lief_doc/config/html_config.py)
- [doc/sphinx/sphinx_lief_doc/python_typing.py](doc/sphinx/sphinx_lief_doc/python_typing.py)
- [doc/sphinx/sphinx_lief_doc/rust_domain/rustdomain.py](doc/sphinx/sphinx_lief_doc/rust_domain/rustdomain.py)
- [include/LIEF/MachO/DyldChainedFixups.hpp](include/LIEF/MachO/DyldChainedFixups.hpp)
- [scripts/docker/ci/linux/x86_64/py-musl.toml](scripts/docker/ci/linux/x86_64/py-musl.toml)
- [scripts/docker/ci/linux/x86_64/py-testing.toml](scripts/docker/ci/linux/x86_64/py-testing.toml)
- [scripts/docker/ci/linux/x86_64/py-wheel.toml](scripts/docker/ci/linux/x86_64/py-wheel.toml)
- [scripts/docker/ci/osx/python.toml](scripts/docker/ci/osx/python.toml)
- [scripts/docker/ci/windows/python.toml](scripts/docker/ci/windows/python.toml)
- [scripts/docker/config/pylinux-test-x64.toml](scripts/docker/config/pylinux-test-x64.toml)
- [scripts/docker/test-linux-x64](scripts/docker/test-linux-x64)
- [scripts/metrics/collectors/python-bindings-size](scripts/metrics/collectors/python-bindings-size)
- [scripts/metrics/convert/cpp_unittest_junit.py](scripts/metrics/convert/cpp_unittest_junit.py)
- [scripts/metrics/convert/heap-track-report](scripts/metrics/convert/heap-track-report)
- [scripts/metrics/convert/python_unittest_junit.py](scripts/metrics/convert/python_unittest_junit.py)
- [scripts/metrics/models/__init__.py](scripts/metrics/models/__init__.py)
- [scripts/metrics/models/cpp/__init__.py](scripts/metrics/models/cpp/__init__.py)
- [scripts/osx/osx-testing-x64.toml](scripts/osx/osx-testing-x64.toml)
- [scripts/windows/package_sdk.py](scripts/windows/package_sdk.py)
- [scripts/windows/py-x64-test.toml](scripts/windows/py-x64-test.toml)
- [scripts/windows/py-x64.toml](scripts/windows/py-x64.toml)
- [scripts/windows/py-x86-test.toml](scripts/windows/py-x86-test.toml)
- [scripts/windows/py-x86.toml](scripts/windows/py-x86.toml)
- [scripts/windows/run_ctest.py](scripts/windows/run_ctest.py)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This document describes LIEF's multi-platform continuous integration and continuous deployment (CI/CD) infrastructure. The pipeline automatically builds, tests, and deploys LIEF across multiple operating systems and architectures, generating both SDK packages and Python wheels for distribution.

For details about the build system configuration and dependency management, see [Build System & Dependencies](7.1). For information about testing frameworks and quality assurance, see [Testing Infrastructure](7.2).

---

## Pipeline Architecture Overview

LIEF's CI/CD pipeline uses GitHub Actions to orchestrate builds across multiple platforms and architectures. The architecture follows a modular multi-stage approach where each platform executes jobs for SDK building, testing, wheel generation, and deployment.

The system supports Linux, macOS, Windows, Android, and iOS platforms. The deployment uploads build artifacts (SDKs and wheels) to an S3-compatible bucket with an automatically generated HTML index for artifact browsing.

### System Flow Diagram

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main/master<br/> and release branches"]
        Tags["Git Tags"]
        PR["Pull Requests"]
    end
    
    subgraph "Platform Workflows"
        LinuxX64["linux-x86-64.yml<br/>SDK + Test + Wheels"]
        Windows["windows-all.yml<br/>SDK + Test + Wheels"]
        MacOS["osx.yml<br/>SDK + Test + Wheels"]
        Android["android.yml<br/>SDK Only"]
        PRTest["pr.yml<br/>Cross-platform Test"]
    end
    
    subgraph "Build Stages"
        SDKBuild["SDK Generation<br/>Static/Shared Libraries"]
        Testing["Test Execution<br/>pytest + ctest + fuzzing"]
        WheelGen["Python Wheel<br/>Generation"]
        ArtifactUpload["Artifact Upload<br/>Retentions 1-3 days"]
    end
    
    subgraph "Deployment"
        S3Deploy["S3 Deployment<br/>liefproject/deploy container"]
        IndexGen["Index Generation<br/>HTML listing"]
    end
    
    Push --> LinuxX64
    Push --> Windows
    Push --> MacOS
    Push --> Android
    
    Tags --> LinuxX64
    Tags --> Windows
    Tags --> MacOS
    
    PR --> PRTest
    
    LinuxX64 --> SDKBuild
    LinuxX64 --> Testing
    LinuxX64 --> WheelGen
    
    Windows --> SDKBuild
    Windows --> Testing  
    Windows --> WheelGen
    
    MacOS --> SDKBuild
    MacOS --> Testing
    MacOS --> WheelGen
    
    SDKBuild --> ArtifactUpload
    WheelGen --> ArtifactUpload
    ArtifactUpload --> S3Deploy
    S3Deploy --> IndexGen
```

Sources:  
[.github/workflows/linux-x86-64.yml:1-20]()  
[.github/workflows/osx.yml:1-15]()  
[.github/workflows/windows-all.yml:1-15]()  
[.github/workflows/pr.yml:1-10]()  
[.github/workflows/android.yml:1-10]()  

---

## Platform-Specific Workflow Architecture

Each platform workflow implements a standardized job structure optimized per environment and toolchain. These workflows leverage caching, containerized environments, and specialized build scripts.

Key platform workflows:

- **Linux x86-64**: Uses an Ubuntu runner with a manylinux container for SDK builds, testing, wheel packaging, and deployment.
- **Windows**: Runs on Windows Server 2022 with MSVC 2022 toolchain; builds SDKs for x86 and x64, runs tests (x64 only), and builds wheels for multiple Python versions.
- **macOS**: Runs on macOS 14 hosts; supports x64 and arm64 architectures, builds SDK, runs tests, and produces wheels.
- **Android**: Builds SDK only for ARM and ARM64 architectures inside Docker containers.
- **Pull Request Tests**: Trigger lightweight cross-platform tests on Linux, macOS, and Windows.

### Workflow Job Diagram per Platform

```mermaid
graph LR
    subgraph "Linux x86-64"
        L64SDK["linux-sdk<br/>manylinux_2_28_x86_64 container"]
        L64Test["testing<br/>pytest + ctest + fuzzing"]
        L64Wheels["pywheels<br/>Python 3.9-3.14 matrix"]
        L64Deploy["deploy"]
    end
    
    subgraph "Windows"
        WinSDK["build-sdk<br/>MSVC 2022 x86 + x64"]
        WinTest["tests<br/>x64 only"]
        WinWheels["wheels<br/>Python 3.9-3.14<br/>x86 + x64"]
        WinDeploy["deploy"]
    end
    
    subgraph "macOS"
        MacSDK["osx-sdk<br/>x64 + arm64"]
        MacTest["osx-testing<br/>Python 3.10"]
        MacWheels["wheels<br/>Python 3.9-3.14<br/>x64 + arm64"]
        MacDeploy["deploy"]
    end
    
    subgraph "Mobile Platforms"
        AndroidSDK["build-sdk<br/>arm + arm64"]
        MobileDeploy["deploy<br/>SDK only"]
    end
    
    L64SDK --> L64Test
    L64SDK --> L64Wheels
    L64Test --> L64Deploy
    L64Wheels --> L64Deploy
    
    WinSDK --> WinTest
    WinSDK --> WinWheels
    WinTest --> WinDeploy
    WinWheels --> WinDeploy
    
    MacSDK --> MacTest
    MacSDK --> MacWheels
    MacTest --> MacDeploy
    MacWheels --> MacDeploy
    
    AndroidSDK --> MobileDeploy
```

Each job caches compilation artifacts, uses platform-appropriate build tools, and ensures tests run in isolated and reproducible environments.

Sources:  
[.github/workflows/linux-x86-64.yml:9-175]()  
[.github/workflows/windows-all.yml:14-152]()  
[.github/workflows/osx.yml:13-191]()  
[.github/workflows/android.yml:10-51]()  

---

## Build Pipeline Stages

The pipeline includes the following key stages executed per platform:

### 1. SDK Building

- Produces static and shared libraries for LIEF along with compiled examples.
- Uses CMake with Ninja as the generator.
- On Linux, a specific docker image (`liefproject/manylinux_2_28_x86_64`) encapsulates the build environment.
- On Windows, `msvc-dev-cmd@v1` GitHub Action initializes MSVC env variables.
- On macOS, Homebrew installs required system packages (cmake, ninja, ccache).
- Build artifacts are packaged using CPack and uploaded as `.tar.gz` (Linux/macOS) or `.zip` (Windows).

Example from the Linux workflow illustrating build environment setup and static/shared builds:

```bash
# Build static SDK
cmake -S $GITHUB_WORKSPACE -B $BUILD_DIR_STATIC -GNinja \
      -DBUILD_SHARED_LIBS=off -DCMAKE_INSTALL_PREFIX=/install -DCMAKE_BUILD_TYPE=Release
cmake --build $BUILD_DIR_STATIC --target install

# Build shared SDK
cmake -S $GITHUB_WORKSPACE -B $BUILD_DIR_SHARED -GNinja \
      -DBUILD_SHARED_LIBS=on -DCMAKE_INSTALL_PREFIX=/install -DCMAKE_BUILD_TYPE=Release
cmake --build $BUILD_DIR_SHARED --target all
```

Sources:  
[.github/workflows/linux-x86-64.yml:46-73]()  
[.github/workflows/windows-all.yml:20-78]()  
[.github/workflows/osx.yml:38-48]()  

### 2. Testing

- Tests include Python unit tests (`pytest`) and C++ tests (`ctest`).
- Additional fuzzing tests run on ELF binaries using the Melkor fuzzer to detect robustness issues.
- Samples for tests are downloaded dynamically using `tests/dl_samples.py`.
- Virtual environments (`venv`) prepare isolated Python environments with required dependencies from `tests/requirements.txt`.
- Tests run with verbose output and fail on errors.

Linux testing step snippet highlighting fuzzing:

```bash
# Setup python venv and dependencies
python -m venv ${LIEF_VENV}
source ${LIEF_VENV}/bin/activate
python -m pip install -r tests/requirements.txt -r api/python/build-requirements.txt

# Download samples
python tests/dl_samples.py ${LIEF_SAMPLES_DIR}

# Run unit tests
python tests/run_pytest.py
ctest --output-on-failure --test-dir ${LIEF_BUILD_DIR}/

# Run fuzzing with Melkor (example for ls binary)
python tests/elf/fuzzing.py ${LIEF_BUILD_DIR}/tests/Melkor/src/MELKOR/melkor \
       --input-seed ${LIEF_SAMPLES_DIR}/ELF/ELF64_x86-64_binary_ls.bin -n 100
```

Sources:  
[.github/workflows/linux-x86-64.yml:119-174]()  
[.github/workflows/windows-all.yml:80-154]()  
[.github/workflows/osx.yml:70-130]()  

### 3. Python Wheel Generation

- Builds binary wheels for Python bindings across Python versions 3.9 through 3.14.
- Uses build matrices to test multiple Python versions and architectures.
- Relies on pre-built SDK artifacts downloaded during the workflow to ensure wheel linking correctness.
- Wheels are uploaded as artifacts with retention of 3 days.

Example from macOS wheels job for arch and Python version matrix:

```yaml
strategy:
  matrix:
    python-version: ['3.12', '3.13', '3.14']
    arch: ['x64', 'arm64']

steps:
  - name: Download LIEF install dir
  - name: Build Python wheel for matrix combination
  - name: Upload Python wheel artifacts
```

Sources:  
[.github/workflows/osx.yml:131-190]()  
[.github/workflows/windows-all.yml:166-213]()  

---

## Deployment System Architecture

Deployment uses a custom Python script within a Docker container that interfaces with a Scaleway-compatible S3 bucket.

### S3Manager Class

Located in the `.github/deploy.py` file, the `S3Manager` encapsulates interactions with the S3 storage:

- Initialized with directory prefix, bucket name, region, endpoint, and dry-run flag.
- Uses `boto3` resource sessions cached with LRU decorator.
- Methods:
  - `_s3_push`: Uploads a file to the bucket.
  - `push_wheel`: Uploads `.whl` files under the `lief/` prefix.
  - `push_sdk`: Uploads SDK packages under the `sdk/` prefix.
  - `push_content`: Uploads string content as an HTML file.
  - `process_sdk_wheels`: Recursively processes directory trees to upload wheels and SDK packages.
  - `generate_index`: Generates an HTML index file listing using Mako templates.

### GithubDeploy Class

Coordinates deployment logic for branches and release tags, utilizing `S3Manager` for S3 uploads and index generation.

### Deployment Job Diagram

```mermaid
graph TB
  subgraph "GithubDeploy Class [.github/deploy.py]"
    GD_Init["__init__(branches, main_branches, default_dir, s3_manager)"]
    GD_Config["from_config(config_file)"]
  end

  subgraph "S3Manager Class [.github/deploy.py]"
    S3_Init["__init__(dirname, bucket, region, endpoint)"]
    S3_Push["_s3_push(file, dst)"]
    Push_Wheel["push_wheel(file)"]
    Push_SDK["push_sdk(file)"]
    Gen_Index["generate_index(dirname, template)"]
  end

  subgraph "External"
    Boto3["boto3.Session"]
    Mako["Mako.Template"]
  end

  GD_Init --> S3_Init
  Push_Wheel --> S3_Push
  Push_SDK --> S3_Push
  S3_Push --> Boto3
  Gen_Index --> Mako
```

Sources:  
[.github/deploy.py:41-177]()  
[.github/deploy.py:179-220]()  

---

## Cache Strategy Implementation

Efficient caching reduces build times by reusing previously compiled objects and dependencies.

| Platform | Cache Tool | Implementation Detail |
|----------|------------|----------------------|
| Linux/macOS | `ccache` | Set via `CCACHE_DIR` environment variable. Cached using `actions/cache@v5`. Cache keys include timestamp for versioning. [.github/workflows/linux-x86-64.yml:15-45]() [.github/workflows/osx.yml:27-37]() |
| Windows | `sccache` | Uses `sccache` compiler cache with cache directory from repository variables. Server started and stopped per job. Cached with `actions/cache@v5`. [.github/workflows/windows-all.yml:48-60]() |

### Cache Entity Mapping Diagram

```mermaid
graph LR
    subgraph "GitHub Actions Workflow Files"
        Workflow_Linux["linux-x86-64.yml"]
        Workflow_Win["windows-all.yml"]
        Workflow_OSX["osx.yml"]
    end

    subgraph "Cache Providers"
        CCACHE["ccache (Linux/macOS)"]
        SCCACHE["sccache (Windows)"]
    end

    subgraph "GitHub Cache Action"
        CacheAction["actions/cache@v5"]
    end

    Workflow_Linux -- "uses" --> CacheAction
    Workflow_Win -- "uses" --> CacheAction
    Workflow_OSX -- "uses" --> CacheAction
    
    CacheAction -- "manages" --> CCACHE
    CacheAction -- "manages" --> SCCACHE
```

Sources:  
[.github/workflows/linux-x86-64.yml:35-45]()  
[.github/workflows/windows-all.yml:44-60]()  
[.github/workflows/osx.yml:27-37]()  

---

## Build Configuration Management

LIEF manages build configuration with TOML files containing platform- and build-specific options. These are loaded by build scripts and control compiler flags, ABI settings, and cross compilation.

- Configuration files contain keys exposed as environment variables in workflows via the `PYLIEF_CONF` variable.
- They specify:
  - Build type (Release, RelWithDebInfo)
  - Usage of stable Python ABI
  - Compilers and flags (e.g., clang, MSVC runtime selection)
  - Feature flags enabling/disabling formats or bindings
  - Cache usage and threading model for Python bindings

### Example configuration snippets for platforms:

| Config file                        | Platform         | Notable configuration settings                                |
|----------------------------------|------------------|---------------------------------------------------------------|
| `scripts/docker/ci/linux/x86_64/py-testing.toml` | Linux x86_64    | RelWithDebInfo, LIEF_TESTS=on, uses manylinux_2_31_x86_64       |
| `scripts/docker/ci/linux/x86_64/py-musl.toml`    | Linux musl      | musllinux_1_2_x86_64, stable-abi=true, uses clang compiler      |
| `scripts/docker/ci/windows/python.toml`          | Windows         | MSVC runtime=MultiThreaded, stable-abi=true, clang++ compiler   |

These configurations drive the CMake generation arguments and environment setups seen in the build workflows.

Sources:  
[scripts/docker/ci/linux/x86_64/py-testing.toml:1-41]()  
[scripts/docker/ci/linux/x86_64/py-musl.toml:1-44]()  
[scripts/docker/ci/windows/python.toml:1-46]()  

---

# Summary

LIEF's CI/CD pipeline leverages GitHub Actions to realize a robust multi-platform continuous build, test, and deployment framework. Platform-specific workflows build SDKs and Python wheels using containerized or native environments, install dependencies, execute extensive tests including fuzzing, and finally deploy artifacts to a versioned S3 bucket with indexed HTML listing.

Key features include:

- Cross-platform builds on Linux, Windows, macOS, Android, iOS.
- Tight integration with ccache/sccache caching to speed up builds.
- Automated fuzz testing to improve code robustness.
- Use of TOML-configured build profiles managed via `PYLIEF_CONF`.
- Centralized S3-based artifact hosting via a dedicated deploy container.

This system enables reliable delivery of LIEF binaries and Python bindings for a broad range of production and development targets.

---

Sources Summary:  
[.github/workflows/linux-x86-64.yml:1-175]()  
[.github/workflows/osx.yml:1-191]()  
[.github/workflows/windows-all.yml:1-213]()  
[.github/workflows/pr.yml:1-92]()  
[.github/workflows/android.yml:1-51]()  
[.github/deploy.py:1-220]()  
[scripts/docker/ci/linux/x86_64/py-testing.toml:1-41]()  
[scripts/docker/ci/linux/x86_64/py-musl.toml:1-44]()  
[scripts/docker/ci/windows/python.toml:1-46]()

---

# Page: Examples & Utilities

# Examples & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/examples/dex_reader.py](api/python/examples/dex_reader.py)
- [api/python/examples/elf_reader.py](api/python/examples/elf_reader.py)
- [api/python/examples/macho_reader.py](api/python/examples/macho_reader.py)
- [api/python/examples/oat_reader.py](api/python/examples/oat_reader.py)
- [api/python/examples/objc_dump.py](api/python/examples/objc_dump.py)
- [api/python/examples/pe_authenticode_reader.py](api/python/examples/pe_authenticode_reader.py)
- [api/python/examples/pe_reader.py](api/python/examples/pe_reader.py)
- [api/python/examples/runtime_osx.py](api/python/examples/runtime_osx.py)
- [api/python/examples/vdex_reader.py](api/python/examples/vdex_reader.py)
- [api/python/lief/logging.pyi](api/python/lief/logging.pyi)
- [api/python/src/platforms/pyPlatform.cpp](api/python/src/platforms/pyPlatform.cpp)
- [api/python/src/pyIOStream.cpp](api/python/src/pyIOStream.cpp)
- [api/python/src/pyLIEF.cpp](api/python/src/pyLIEF.cpp)
- [api/python/src/spdlog/sinks/python_sink.h](api/python/src/spdlog/sinks/python_sink.h)
- [doc/code/python/logging.py](doc/code/python/logging.py)
- [examples/cpp/art_reader.cpp](examples/cpp/art_reader.cpp)
- [examples/cpp/dex_reader.cpp](examples/cpp/dex_reader.cpp)
- [examples/cpp/elf_add_section.cpp](examples/cpp/elf_add_section.cpp)
- [examples/cpp/elf_reader.cpp](examples/cpp/elf_reader.cpp)
- [examples/cpp/elf_strip.cpp](examples/cpp/elf_strip.cpp)
- [examples/cpp/logging.cpp](examples/cpp/logging.cpp)
- [examples/cpp/macho_builder.cpp](examples/cpp/macho_builder.cpp)
- [examples/cpp/macho_reader.cpp](examples/cpp/macho_reader.cpp)
- [examples/cpp/oat_reader.cpp](examples/cpp/oat_reader.cpp)
- [examples/cpp/pe_builder.cpp](examples/cpp/pe_builder.cpp)
- [examples/cpp/pe_reader.cpp](examples/cpp/pe_reader.cpp)
- [examples/cpp/vdex_reader.cpp](examples/cpp/vdex_reader.cpp)
- [include/LIEF/logging.hpp](include/LIEF/logging.hpp)
- [include/LIEF/platforms.hpp](include/LIEF/platforms.hpp)
- [src/MachO/Binary.tcc](src/MachO/Binary.tcc)
- [src/logging.cpp](src/logging.cpp)
- [src/logging.hpp](src/logging.hpp)
- [tests/api/test_logging.py](tests/api/test_logging.py)
- [tests/macho/test_dyld.py](tests/macho/test_dyld.py)
- [tests/pe/test_debug.py](tests/pe/test_debug.py)
- [tests/unittests/test_macho.cpp](tests/unittests/test_macho.cpp)

</details>



This section provides a high-level overview of the practical examples, command-line tools, and utility functions available in LIEF. These resources demonstrate how to parse, inspect, and modify executable formats with LIEF’s APIs, and also highlight the library's support tools for logging and debugging. The examples and utilities span multiple supported binary formats including ELF, PE, and Mach-O, and showcase usage in different programming languages such as C, C++, Python, and Rust.

For comprehensive technical detail on each category, refer to the dedicated child pages:
- [Command-line Tools & Examples](#8.1)
- [Logging & Debugging](#8.2)

---

## Command-Line Tools and Example Scripts

LIEF offers a suite of command-line utilities and example programs which serve both as functional tools and learning resources. These tools parse and display detailed information from various binary formats, illustrating the use of LIEF's APIs in real-world scenarios.

They are implemented in multiple languages — Python, C, and C++ — reflecting LIEF's multi-language API bindings.

### Binary Readers Architecture

The command-line readers follow a common architectural pattern centered around LIEF’s format detection and parsing systems:

```mermaid
flowchart TD
    U["User / Developer"] --> CLI["CLI Tool Entry Point"]
    CLI --> Parser["LIEF::Parser::parse()"]
    Parser --> FormatDispatch{"Format Detection"}

    FormatDispatch -->|ELF| ElfReader["ELF Reader"]
    FormatDispatch -->|PE| PeReader["PE Reader"]
    FormatDispatch -->|Mach-O| MachOReader["Mach-O Reader"]
    FormatDispatch -->|Abstract| AbstractReader["Abstract Reader"]

    ElfReader --> ELF_API["LIEF::ELF::Binary"]
    PeReader --> PE_API["LIEF::PE::Binary"]
    MachOReader --> MACHO_API["LIEF::MachO::Binary"]
    AbstractReader --> LIEF_API["LIEF::Binary"]
```

This diagram shows the flow from invocation by a user to the appropriate binary parser and how each reader leverages specific API classes of the corresponding format. The abstract reader provides a unified interface independent of format.

Sources: [examples/python/abstract_reader.py:39-80](), [examples/c/ELF/Binary.cpp:62-73](), [examples/python/elf_reader.py:51-96]()

### Abstract Reader (`abstract_reader.py`)

- Uses the generic `lief.Binary` interface for cross-format symbol and section inspection.
- Prints header info (architecture, entry point, bitness), lists sections with entropy and size, and aggregates import/export symbols across all supported formats.

This example is valuable for users needing format-agnostic binary inspection.

### Format-Specific Readers

- **ELF reader:** Explores ELF headers, segments, dynamic entries, notes, symbols, and architecture-specific flags. Supports detailed features like symbol versioning and relocation info.
- **PE reader:** Inspects DOS/PE/Optional headers, sections, imports, exports, resources, TLS, and authenticode security attributes.
- **Mach-O reader:** Handles Mach-O headers, load commands, segments, symbols, and Apple-specific dyld-related information.

Each reader renders the binary structures as formatted tables, mimicking the output of standard tools like `readelf`, `dumpbin`, or `otool`.

Sources: [examples/python/elf_reader.py:50-129](), [examples/c/elf_reader.c:15-20](), [examples/python/pe_reader.py:50-129](), [examples/c/pe_reader.c:15-23](), [examples/python/macho_reader.py:69-130]()

### Language and Integration Examples

- **C/C++**: Examples like `elf_reader.cpp` and `pe_reader.cpp` demonstrate use of the C/C++ API, including binary parsing and data access patterns.
- **Python**: Python scripts leverage the nanobind bindings to utilize the entire LIEF API in an idiomatic Python style.
- **Rust**: The `lief-patchelf` Rust tool shows integration using the Rust bindings, enabling binary patching utilities in a modern language ecosystem.
- **CMake Integration**: Examples include CMake projects illustrating how to compile and link executables against LIEF libraries.

For detailed implementations and usage guidance, refer to the child page [Command-line Tools & Examples](#8.1).

---

## Logging and Debugging Utilities

LIEF incorporates a sophisticated logging subsystem and debugging utilities that provide insight into internal operations, enable controlled verbosity, and facilitate troubleshooting.

### Logging System Highlights

- Built on the widely-used [`spdlog`](https://github.com/gabime/spdlog) library, providing performant multi-threaded logging.
- Supports hierarchical log levels: `Off`, `Trace`, `Debug`, `Info`, `Warn`, `Err`, `Critical`.
- Defaults to warning level, printing only non-critical or severe issues unless configured otherwise.
- Adaptive sinks based on platform:
  - Android: Uses Android logcat sink.
  - iOS: Basic file logger.
  - Others: Stderr colored output.
- Dynamically adjustable logging path and level at runtime.
- Scoped logger contexts allowing temporary log level changes, useful for fine-grained debugging.
- Also provides logging support integrated into Python bindings with a special Python sink printing to standard error.

| Log Level | Intended Use Case                  | Typical Usage                  |
|-----------|----------------------------------|-------------------------------|
| Trace     | Detailed parsing and tracing logs| Development, in-depth debug   |
| Debug     | General debug messages            | Enable when debugging issues  |
| Info      | Informational messages            | High-level status reporting   |
| Warn      | Non-fatal recoverable conditions | Default warning messages      |
| Err       | Errors in parsing or modification| Errors needing attention      |
| Critical  | Severe errors causing abort      | Fatal conditions              |
| Off       | Disable logging                  | No logs                       |

```mermaid
flowchart TD
    User_API["User Calls LIEF API"]
    User_API --> LoggingSys["LIEF::logging::Logger"]
    LoggingSys --> spdlog["spdlog Logger & Sinks"]

    spdlog --> AndroidSink["Android Sink (Android only)"]
    spdlog --> FileSink["File Sink (iOS, Optional)"]
    spdlog --> StderrSink["Stderr Colored Sink (Others)"]

    PythonBindings["Python API"] --> PythonSink["Python Sink (spdlog)"]
```

Sources: [src/logging.cpp:16-254](), [src/logging.hpp:31-235](), [api/python/src/pyLIEF.cpp:100-211](), [api/python/src/spdlog/sinks/python_sink.h:1-74](), [tests/api/test_logging.py:1-40]()

### Debugging Utilities

- Error handling in examples is often wrapped with decorators like `exceptions_handler` to catch and report runtime exceptions gracefully without crashing.
- Logging macros (`LIEF_DEBUG`, `LIEF_ERR`, etc.) provide concise instrumentation for code tracing.
- The logging system can be reset, reconfigured, or scoped to different verbosity.
- Runtime platform detection enables optimal logging sink configuration per environment.

These utilities collectively enhance development workflows by allowing developers to monitor LIEF’s internal behavior and surface issues effectively.

For extensive coverage, see the child page [Logging & Debugging](#8.2).

---

## Summary

LIEF’s examples and utilities offer a practical, production-ready glimpse into the capabilities of the library. The command-line readers demonstrate real-world data extraction and inspection patterns tailored for each binary format while preserving cross-format abstraction. Meanwhile, the logging and debugging infrastructure provides foundational support to ensure reliability and developer productivity.

This layered approach—combining practical tools with foundational utilities—supports both end-users analyzing files and engineers integrating or extending LIEF’s core functionality.

---

# References and Sources

- Examples of abstract and format-specific readers: 
  - [examples/python/abstract_reader.py:30-80]()
  - [examples/python/elf_reader.py:50-130]()
  - [examples/python/pe_reader.py:48-130]()
  - [examples/python/macho_reader.py:60-130]()
  - [examples/c/elf_reader.c:15-20]()
  - [examples/c/pe_reader.c:15-23]()
- Logging system implementation and interface:
  - [src/logging.cpp:16-254]()
  - [src/logging.hpp:31-235]()
  - [include/LIEF/logging.hpp:31-230]()
- Python binding logging integrations:
  - [api/python/src/pyLIEF.cpp:90-211]()
  - [api/python/src/spdlog/sinks/python_sink.h:1-74]()
- Logging tests example:
  - [tests/api/test_logging.py:10-40]()
- Platform detection for sinks:
  - [include/LIEF/platforms.hpp:30-60]()

---

# Child Pages

- [Command-line Tools & Examples](#8.1) — Details on readers, tools, example programs, and integration guidelines.  
- [Logging & Debugging](#8.2) — Internal logging system, Python sink, debug tools, platform abstractions, and profiling infrastructure.

---

# Page: Command-line Tools & Examples

# Command-line Tools & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/examples/dex_reader.py](api/python/examples/dex_reader.py)
- [api/python/examples/elf_reader.py](api/python/examples/elf_reader.py)
- [api/python/examples/macho_reader.py](api/python/examples/macho_reader.py)
- [api/python/examples/oat_reader.py](api/python/examples/oat_reader.py)
- [api/python/examples/objc_dump.py](api/python/examples/objc_dump.py)
- [api/python/examples/pe_authenticode_reader.py](api/python/examples/pe_authenticode_reader.py)
- [api/python/examples/pe_reader.py](api/python/examples/pe_reader.py)
- [api/python/examples/runtime_osx.py](api/python/examples/runtime_osx.py)
- [api/python/examples/vdex_reader.py](api/python/examples/vdex_reader.py)
- [doc/code/python/logging.py](doc/code/python/logging.py)
- [examples/cmake/add_subdirectory/CMakeLists.txt](examples/cmake/add_subdirectory/CMakeLists.txt)
- [examples/cmake/external_project/CMakeLists.txt](examples/cmake/external_project/CMakeLists.txt)
- [examples/cmake/external_project/HelloLIEF/CMakeLists.txt](examples/cmake/external_project/HelloLIEF/CMakeLists.txt)
- [examples/cmake/find_package/CMakeLists.txt](examples/cmake/find_package/CMakeLists.txt)
- [examples/cpp/art_reader.cpp](examples/cpp/art_reader.cpp)
- [examples/cpp/dex_reader.cpp](examples/cpp/dex_reader.cpp)
- [examples/cpp/elf_add_section.cpp](examples/cpp/elf_add_section.cpp)
- [examples/cpp/elf_reader.cpp](examples/cpp/elf_reader.cpp)
- [examples/cpp/elf_strip.cpp](examples/cpp/elf_strip.cpp)
- [examples/cpp/logging.cpp](examples/cpp/logging.cpp)
- [examples/cpp/macho_builder.cpp](examples/cpp/macho_builder.cpp)
- [examples/cpp/macho_reader.cpp](examples/cpp/macho_reader.cpp)
- [examples/cpp/oat_reader.cpp](examples/cpp/oat_reader.cpp)
- [examples/cpp/pe_builder.cpp](examples/cpp/pe_builder.cpp)
- [examples/cpp/pe_reader.cpp](examples/cpp/pe_reader.cpp)
- [examples/cpp/vdex_reader.cpp](examples/cpp/vdex_reader.cpp)
- [tools/common/Cargo.toml](tools/common/Cargo.toml)
- [tools/common/src/lib.rs](tools/common/src/lib.rs)
- [tools/common/src/version.rs](tools/common/src/version.rs)
- [tools/lief-patchelf/Cargo.toml](tools/lief-patchelf/Cargo.toml)
- [tools/lief-patchelf/README.md](tools/lief-patchelf/README.md)
- [tools/lief-patchelf/src/main.rs](tools/lief-patchelf/src/main.rs)

</details>



This page documents the command-line tools and practical example programs included with LIEF, demonstrating how to read, analyze, and manipulate binary formats using the LIEF API. These tools serve both as functional utilities for binary inspection and as reference implementations illustrating best practices for utilizing LIEF's rich API in C++, Python, and Rust. Additionally, it covers integration examples with CMake to help incorporate LIEF into your projects.

These examples span ELF, PE, Mach-O formats and related analyses such as authenticode signature checking. The LIEF-patchelf Rust tool is included for ELF binary patching use cases.

---

## Overview and Purpose

LIEF provides practical standalone programs and scripts that parse and pretty-print detailed information about binaries in supported formats. These tools explore sections, headers, segments, symbols, relocations, resources, and security attributes, illustrating the available API capabilities.

The examples reflect the uniform design of LIEF’s parsing interface, coding conventions, and error handling approach. They serve both as utilities for reverse engineering/binary analysis workflows and as templates for building custom binary manipulation tools.

The selection of formats includes ELF (Linux/Unix), PE (Windows), Mach-O (macOS/iOS), and supported Android-specific formats (DEX, OAT, VDEX). These readers parse the binary with the appropriate format parser and output formatted tables to the console with key structural information, including low-level headers and higher-level constructs like dynamic libraries or symbol versioning.

---

## Command-line Tool Architecture

The tools adhere to a layered architecture designed for robustness, clarity, and structured output:

```mermaid
graph TB
    subgraph "Command-line Interface Layer"
        ArgParse["argparse.ArgumentParser<br/>Command-line options parsing"]
        MainFunc["main() function<br/>Entry point & orchestration"]
    end
    
    subgraph "Exception Handling Layer"
        ExHandler["exceptions_handler decorator<br/>Robust error handling"]
        TraceBk["traceback module<br/>Error reporting & debugging"]
    end
    
    subgraph "LIEF API Layer"
        LiefParse["lief.parse() or format-specific parse<br/>Binary parsing"]
        BinaryObj["Binary objects<br/>ELF.Binary, PE.Binary, MachO.Binary"]
        FormatAPI["Format-specific APIs<br/>Headers, sections, symbols, relocations"]
    end
    
    subgraph "Output Formatting Layer"
        PrintFuncs["print_* functions<br/>Formatted output of binary components"]
        TableFormat["Aligned tables & columns"]
        HexFormat["Hexadecimal & decimal formatting"]
    end
    
    subgraph "Logging and Debug"
        LiefLog["lief.logging<br/>Configurable verbosity"]
        DebugOpts["CLI debug options<br/>--debug, --trace, --info"]
    end
    
    ArgParse --> MainFunc
    MainFunc --> LiefParse
    LiefParse --> BinaryObj
    BinaryObj --> FormatAPI
    
    ExHandler --> PrintFuncs
    FormatAPI --> PrintFuncs
    PrintFuncs --> TableFormat
    PrintFuncs --> HexFormat
    
    MainFunc --> LiefLog
    DebugOpts --> LiefLog
    
    ExHandler --> TraceBk
```

Key features of this architecture:

- Command-line arguments are parsed with Python’s `argparse` module or Rust/C++ equivalents.
- Parsing commands invoke the appropriate LIEF parser for the file format.
- Binary objects expose API methods for headers, sections, symbols, relocations, and other format-specific entities.
- Printing functions format output in readable tables, with careful layout of hexadecimal values, strings, and enumerated types.
- A dedicated `exceptions_handler` decorator uniformly wraps output functions to catch and log exceptions, aiding debugging and robustness.
- Logging subsystem integrates with command-line verbosity flags to control trace/debug information.

### Exception Handling Pattern

The Python readers deploy an `exceptions_handler` decorator pattern that wraps key output functions. This pattern simplifies centralized error management without interrupting the program flow abruptly, printing stack traces for debugging.

| Component               | Purpose                              | Implementation                              |
|-------------------------|------------------------------------|--------------------------------------------|
| `exceptions_handler`     | Wrap analysis functions with error catching | Decorator defined in each example [api/python/examples/elf_reader.py:26-48]() and analogous in others |
| Optional callback        | Provide custom error action on exceptions | Decorator accepts `on_except_callback` parameter for customization |
| Traceback printing       | Display detailed stack trace on errors | Uses `traceback` module for error output |

---

## Format-Specific Binary Readers

LIEF includes comprehensive command-line readers for each major binary format. These readers parse the binary file and render detailed structural information.

---

### 1. ELF Reader

**Tool:** `elf_reader.py` (Python), `elf_reader.cpp` (C++)

**Capabilities:**

- Parses ELF header, program headers, section headers.
- Displays symbols from static and dynamic symbol tables.
- Lists dynamic entries, relocation tables.
- Shows GNU and SYSV hash tables, notes.
- Enumerates segments, segments' permissions, and sections.

**Key Classes/Functions:**

- `lief.ELF.parse(path)` loads the ELF binary into a `lief.ELF.Binary`.
- `Binary.header`, `Binary.sections`, `Binary.segments` provide access to main ELF layout.
- Iterables for `dynamic_entries()`, `symtab_symbols()`, `dynamic_symbols()` etc enumerate complex structures.
- Printing functions format output into aligned columns with hex/decimal values.

**Data Flow:**

```mermaid
graph LR
    ElfReader["elf_reader.py / elf_reader.cpp"] --> ELFParser["lief.ELF.parse() / Parser::parse()"]
    ELFParser --> BinaryObj["lief.ELF.Binary / LIEF::ELF::Binary"]
    BinaryObj --> Header["Binary.header()"]
    BinaryObj --> Sections["Binary.sections()"]
    BinaryObj --> Segments["Binary.segments()"]
    BinaryObj --> Dynamic["Binary.dynamic_entries()"]
    BinaryObj --> Symbols["Binary.symbols()"]
    Header --> Output["Formatted header output"]
    Sections --> Output
    Segments --> Output
    Dynamic --> Output
    Symbols --> Output
```

This reader example demonstrates usage of LIEF’s ELF API to extract and display a wide range of ELF-specific information.

Sources: [api/python/examples/elf_reader.py:50-187](), [examples/cpp/elf_reader.cpp:25-120]()

---

### 2. PE Reader

**Tool:** `pe_reader.py` (Python), `pe_reader.cpp` (C++)

**Capabilities:**

- Reads DOS header and NT headers.
- Displays sections, imports, exports.
- Shows TLS directories, debug info.
- Parses and reports Authenticode signature details.
- Extracts resource directory information.

**Core APIs:**

- `lief.PE.parse()` returns a `lief.PE.Binary`.
- Accessors include `dos_header`, `header`, `optional_header`, `sections`, `imports`, `exports`, `resources_manager`, `authenticode`.
- Strong coverage on security with `authenticode` parsing for certificate validation.

**Data Flow:**

```mermaid
graph LR
    PEReader["pe_reader.py / pe_reader.cpp"] --> PEParser["lief.PE.parse() / Parser::parse()"]
    PEParser --> BinaryObj["lief.PE.Binary"]
    BinaryObj --> DosHeader["Binary.dos_header"]
    BinaryObj --> Headers["Binary.header / Binary.optional_header"]
    BinaryObj --> Sections["Binary.sections"]
    BinaryObj --> Imports["Binary.imports"]
    BinaryObj --> Resources["ResourcesManager"]
    BinaryObj --> Authenticode["Authenticode Signature Checker"]
    DosHeader --> Output["Print DOS header table"]
    Headers --> Output["Print NT headers details"]
    Sections --> Output["Print section list"]
    Imports --> Output["Print import symbols"]
    Resources --> Output["Print resource tree"]
    Authenticode --> Output["Print signature info"]
```

The PE reader example highlights LIEF’s detailed PE analysis and security inspection capabilities.

Sources: [api/python/examples/pe_reader.py:50-130](), [examples/cpp/pe_reader.cpp:20-105]()

---

### 3. Mach-O Reader

**Tool:** `macho_reader.py` (Python), `macho_reader.cpp` (C++)

**Capabilities:**

- Parses Mach-O or Fat binaries.
- Displays header info: CPU type, file types, flags.
- Enumerates load commands and segments.
- Lists sections and symbols.
- Reports linked libraries.

**Key APIs:**

- `lief.MachO.parse()` returns a `lief.MachO.FatBinary` (for universal binaries) or a `lief.MachO.Binary`.
- `Binary.header`, `Binary.commands`, `Binary.sections`, `Binary.symbols`, `Binary.libraries` provide structured access.
- Format-specific concepts like load commands and symbols are iterated and detailed.

**Data Flow:**

```mermaid
graph LR
    MachOReader["macho_reader.py / macho_reader.cpp"] --> MachOParser["lief.MachO.parse() / Parser::parse()"]
    MachOParser --> FatBinary["lief.MachO.FatBinary"]
    FatBinary --> Binaries["FatBinary.binaries()"]
    Binaries --> BinaryObj["lief.MachO.Binary"]
    BinaryObj --> Header["Binary.header()"]
    BinaryObj --> Commands["Binary.commands()"]
    BinaryObj --> Sections["Binary.sections()"]
    BinaryObj --> Symbols["Binary.symbols()"]
    BinaryObj --> Libraries["Binary.libraries()"]
    Header --> Output["Print header info"]
    Commands --> Output["Print load commands"]
    Sections --> Output["Print sections"]
    Symbols --> Output["Print symbols"]
    Libraries --> Output["Print linked libraries"]
```

Sources: [api/python/examples/macho_reader.py:55-166](), [examples/cpp/macho_reader.cpp:23-63]()

---

### 4. Additional Format Readers (Android DEX/OAT/VDEX)

LIEF also includes example readers for Android runtime formats:

- `dex_reader.py` for DEX (Dalvik Executable).
- `oat_reader.py` for OAT (Android ahead-of-time compiled).
- `vdex_reader.py` for VDEX (Verifier DEX container).

Each provides header, classes, methods, and embedded file lists with similar patterns.

---

## LIEF-Patchelf Rust Tool

LIEF includes a standalone Rust command-line tool `lief-patchelf` for ELF binary patching, modernly re-implementing features of the classic *patchelf* utility but using LIEF's robust Rust bindings.

**Key Implementation:**

- Uses `clap` for command-line argument parsing and shell completions.
- Parses ELF binary with custom page size support and configuration.
- Supports patching features such as:
  - Updating SONAME, interpreter path, rpath/ld_library_path.
  - Manipulating needed libraries entries.
  - Updating OS ABI, execstack flags.
  - Renaming dynamic symbols.
  - Adding debug tags.
- Writes patched ELF to an output file with proper file permissions on Unix.

**Core Rust Structure:**

- `PatchContext` struct holds the parsed binary and CLI options.
- `process()` method orchestrates update operations based on user flags.
- Uses LIEF's `elf::Binary` API for all binary manipulations.
- Error handling uses `anyhow` for context propagation.

**Data Flow:**

```mermaid
graph TB
    CLI["Command-line Arguments (clap)"] --> PatchContext["PatchContext::new()"]
    PatchContext --> ELFBinary["lief::elf::Binary"]
    PatchContext --> Process["PatchContext::process()"]
    Process --> UpdateFuncs["Various update_*( ) methods"]
    UpdateFuncs --> ELFBinary
    Process --> WriteFile["elf.write(output_path)"]
    WriteFile --> FileSystem["Filesystem with Unix permissions"]
```

Source: [tools/lief-patchelf/src/main.rs:20-94](), [tools/lief-patchelf/src/main.rs:121-210]()

---

## C/C++ Example Programs

LIEF provides simple C++ example programs that illustrate typical binary reading procedures:

- **ELF Reader:** `elf_reader.cpp` demonstrates parsing an ELF binary and printing the headers, sections, segments, dynamic entries, symbols, and relocations. Loads binary with `LIEF::ELF::Parser::parse` and calls API methods for each structure.

- **PE Reader:** `pe_reader.cpp` parses PE binaries and prints DOS header, NT headers, sections, imports, exports, resources, and signature info similarly with `LIEF::PE::Parser`.

- **Mach-O Reader:** `macho_reader.cpp` works on Mach-O and fat binaries, iterating over each binary slice to print headers, load commands, symbols, and sections.

These examples show idiomatic C++ usage of LIEF, pointer management with `std::unique_ptr`, and output via standard stream operators.

Sources: [examples/cpp/elf_reader.cpp:25-120](), [examples/cpp/pe_reader.cpp:20-105](), [examples/cpp/macho_reader.cpp:23-63]()

---

## Python Example Programs

Python example scripts use the LIEF Python API and mirror the functionality of their C++ counterparts, plus some format-specific extensions:

- `elf_reader.py`: Parses an ELF binary and renders header, sections, segments, symbols, and dynamic entries with aligned console tables and rich formatting. Includes error handling decorator.

- `pe_reader.py`: Displays PE DOS and NT headers, imports, exports, TLS data, resources, and authenticode signature verification.

- `macho_reader.py`: Reads Mach-O binaries, prints load commands, symbols, linked libraries, and segments.

- Android readers (`dex_reader.py`, `oat_reader.py`, `vdex_reader.py`) provide format-specific inspections.

All Python examples demonstrate idiomatic Python usage of LIEF with structured output and logging integration.

Sources: [api/python/examples/elf_reader.py:50-187](), [api/python/examples/pe_reader.py:50-130](), [api/python/examples/macho_reader.py:55-166]()

---

## CMake Integration Examples

LIEF's build system and API can be integrated into projects using modern CMake techniques. The provided examples demonstrate:

### 1. Using `add_subdirectory()` to vendor LIEF as internal source

- The CMakeLists.txt attempts to add LIEF as a subdirectory if present locally.
- Otherwise, it uses FetchContent to download and build LIEF automatically.
- The example executable can then be linked against `LIEF::LIEF` target to access the API.

### 2. Using ExternalProject to fetch and build LIEF as an external dependency

- Defines ExternalProject with Git repository, version tag, and installation directory.
- User project depends on built LIEF and uses its exported CMake config.
- Supports portability and reproducibility in CI environments.

**Key Parts of CMakeLists.txt:**

```cmake
# Example: add_subdirectory integration
add_subdirectory("${vendorLIEF_submodule_dir}" EXCLUDE_FROM_ALL)
add_executable(HelloLIEF main.cpp)
target_link_libraries(HelloLIEF PUBLIC LIEF::LIEF)

# ExternalProject integration
ExternalProject_Add(LIEF
  PREFIX           "${LIEF_PREFIX}"
  GIT_REPOSITORY   "${LIEF_GIT_URL}"
  GIT_TAG          ${LIEF_VERSION}
  INSTALL_DIR      "${LIEF_INSTALL_DIR}"
  CMAKE_ARGS       ${LIEF_CMAKE_ARGS}
)
```

Data Flow:

```mermaid
graph LR
    UserProject["Your project CMakeLists.txt"] --> LIEFIntegration["LIEF integration"]
    LIEFIntegration -- "add_subdirectory or ExternalProject" --> LIEFBuild["Build LIEF"]
    LIEFBuild --> LIEFLib["LIEF::LIEF target"]
    UserProject --> Executable["Your executable target"]
    Executable -- "link to LIEF::LIEF" --> LIEFLib
```

Sources: [examples/cmake/add_subdirectory/CMakeLists.txt:1-73](), [examples/cmake/external_project/CMakeLists.txt:1-54]()

---

## Summary

LIEF ships a set of well-structured command-line and example applications illustrating how to:

- Parse ELF, PE, Mach-O, and Android formats to extract headers, sections, symbols, and other metadata.
- Handle authenticode signature checking on PE binaries.
- Patch ELF binaries with the Rust `lief-patchelf` utility.
- Integrate LIEF as a library dependency using modern CMake methods.
- Use the LIEF API in C++, Python, and Rust idioms.

These tools demonstrate the end-to-end data flow: from binary file input, parsing with format-specific LIEF parsers, accessing structured binary components with the API, formatting output for human-readable inspection, and optionally patching or rebuilding the binary.

---

# References

| Tool / Example           | Language | File / Lines                             |
|-------------------------|----------|----------------------------------------|
| LIEF-patchelf Rust tool | Rust     | `tools/lief-patchelf/src/main.rs:20-220` |
| ELF Reader              | Python   | `api/python/examples/elf_reader.py:50-187` |
| ELF Reader              | C++      | `examples/cpp/elf_reader.cpp:25-120`  |
| PE Reader               | Python   | `api/python/examples/pe_reader.py:50-130` |
| PE Reader               | C++      | `examples/cpp/pe_reader.cpp:20-105`   |
| Mach-O Reader           | Python   | `api/python/examples/macho_reader.py:55-166` |
| Mach-O Reader           | C++      | `examples/cpp/macho_reader.cpp:23-63` |
| CMake `add_subdirectory` example | CMake | `examples/cmake/add_subdirectory/CMakeLists.txt:1-74` |
| CMake ExternalProject example | CMake | `examples/cmake/external_project/CMakeLists.txt:1-55` |

---

**Sources:**  
[tools/lief-patchelf/src/main.rs:1-220](),  
[api/python/examples/elf_reader.py:26-187](),  
[examples/cpp/elf_reader.cpp:25-120](),  
[api/python/examples/pe_reader.py:15-130](),  
[examples/cpp/pe_reader.cpp:20-105](),  
[api/python/examples/macho_reader.py:20-166](),  
[examples/cpp/macho_reader.cpp:20-63](),  
[examples/cmake/add_subdirectory/CMakeLists.txt:1-73](),  
[examples/cmake/external_project/CMakeLists.txt:1-54]()

---

# Page: Logging & Debugging

# Logging & Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [api/python/lief/logging.pyi](api/python/lief/logging.pyi)
- [api/python/src/platforms/pyPlatform.cpp](api/python/src/platforms/pyPlatform.cpp)
- [api/python/src/pyIOStream.cpp](api/python/src/pyIOStream.cpp)
- [api/python/src/pyLIEF.cpp](api/python/src/pyLIEF.cpp)
- [api/python/src/spdlog/sinks/python_sink.h](api/python/src/spdlog/sinks/python_sink.h)
- [doc/doxygen/Doxyfile](doc/doxygen/Doxyfile)
- [doc/doxygen/doxygen_index.md](doc/doxygen/doxygen_index.md)
- [doc/sphinx/_static/architecture.png](doc/sphinx/_static/architecture.png)
- [include/LIEF/logging.hpp](include/LIEF/logging.hpp)
- [include/LIEF/platforms.hpp](include/LIEF/platforms.hpp)
- [profiling/CMakeLists.txt](profiling/CMakeLists.txt)
- [profiling/elf_profiler.cpp](profiling/elf_profiler.cpp)
- [profiling/macho_profiler.cpp](profiling/macho_profiler.cpp)
- [profiling/oat_profiler.cpp](profiling/oat_profiler.cpp)
- [profiling/pe_profiler.cpp](profiling/pe_profiler.cpp)
- [src/MachO/Binary.tcc](src/MachO/Binary.tcc)
- [src/logging.cpp](src/logging.cpp)
- [src/logging.hpp](src/logging.hpp)
- [tests/api/test_logging.py](tests/api/test_logging.py)
- [tests/macho/test_dyld.py](tests/macho/test_dyld.py)
- [tests/pe/test_debug.py](tests/pe/test_debug.py)
- [tests/unittests/test_iterators.cpp](tests/unittests/test_iterators.cpp)
- [tests/unittests/test_macho.cpp](tests/unittests/test_macho.cpp)

</details>



This document details the logging system and debugging utilities embedded in the LIEF project. It covers the log architecture built on the spdlog library, platform-sensitive sink management, Python binding sinks, debug macros, platform detection facilities, scoped logging contexts, and development support tools including profiling.

These tools provide structured, hierarchical, and multi-platform log outputs essential for robust binary parsing, instrumentation, and modification workflows.

## Core Logging Architecture

LIEF's logging system centers around the class `LIEF::logging::Logger`, implemented as a thread-safe singleton managing multiple named loggers. It internally leverages the `spdlog` library for efficient asynchronous logging.

### Logger Singleton and Registry System

- A static map `Logger::instances_t` stores (name → Logger instance) pairs.
- The default logger is named `"LIEF"`.
- Mutex locking serializes access during instance management.
- The underlying sinks depend on platform detection, enabling appropriate logging backends automatically.
- The spdlog's internal registry object tracks all logger sinks.

```mermaid
graph TB
    subgraph "Logger Management"
        reg["spdlog::details::registry"]
        inst_map["Logger::instances_t (std::unordered_map<std::string, std::unique_ptr<Logger>)"]
        default_inst["Logger::instance() DEFAULT_NAME=\"LIEF\""]
        named_inst["Logger::instance(name)"]
    end
    
    subgraph "Sink Construction and Configuration"
        default_logger_func["default_logger()"]
        android_sink["spdlog::android_logger_mt (Android)"]
        file_sink["spdlog::basic_logger_mt (File)"]
        stderr_sink["spdlog::stderr_color_mt (Others)"]
    end
    
    subgraph "Logger Configuration APIs"
        set_level["Logger::set_level(Level)"]
        set_path["Logger::set_log_path(std::string)"]
        set_logger["Logger::set_logger(spdlog::logger)"]
    end
    
    reg --> inst_map
    inst_map --> default_inst
    inst_map --> named_inst
    
    default_logger_func --> android_sink
    default_logger_func --> file_sink
    default_logger_func --> stderr_sink

    default_inst --> set_level
    default_inst --> set_path
    default_inst --> set_logger
```

Sources: [src/logging.cpp:38-74, 92-105](), [src/logging.hpp:64-155](), [src/logging.cpp:45-72]()

### Platform-Aware Sink Configuration

Logging sink choice adapts based on detected platform, using compile-time and runtime checks:

- On Android (`__ANDROID__`), logs use the logcat sink: `spdlog::android_logger_mt`.
- On iOS, logs to a basic truncated file sink `/tmp/lief.log`.
- On other platforms (Linux, Windows, macOS), colored stderr sinks are used via `spdlog::stderr_color_mt`.

The function `default_logger()` encapsulates this logic called during logger creation.

```mermaid
graph LR
    platform["LIEF::current_platform()"]
    android_check["PLAT_ANDROID (__ANDROID__)"]
    ios_check["PLAT_IOS (TARGET_OS_IPHONE)"]
    default_check["Other: PLAT_LINUX / PLAT_WINDOWS / PLAT_OSX"]
    
    sink_android["spdlog::android_logger_mt"]
    sink_file["spdlog::basic_logger_mt (File)"]
    sink_stderr["spdlog::stderr_color_mt"]
    
    platform --> android_check
    platform --> ios_check
    platform --> default_check
    
    android_check --> sink_android
    ios_check --> sink_file
    default_check --> sink_stderr
```

Sources: [src/logging.cpp:45-74](), [include/LIEF/platforms.hpp]()

## Logging Levels and Configuration

LIEF supports a hierarchical logging level enum `LIEF::logging::Level` allowing selective granularity. Higher severity levels automatically enable all more severe levels.

| Level        | Enum Value | Code Symbol                  | Description                            |
|--------------|------------|------------------------------|------------------------------------|
| Off          | 0          | `Level::Off`                 | Completely disables logging.         |
| Trace        | 1          | `Level::Trace`               | Very fine-grained tracing.           |
| Debug        | 2          | `Level::Debug`               | Debug information for development.   |
| Info         | 3          | `Level::Info`                | General operational info.             |
| Warn         | 4          | `Level::Warn`                | Warning of potential issues; default|
| Err          | 5          | `Level::Err`                 | Error conditions not fatal.          |
| Critical     | 6          | `Level::Critical`            | Fatal/system breaking errors.        |

Users can set global or named logger levels to filter verbosity. The logger flushes on messages at or above the current level for immediacy.

Sources: [include/LIEF/logging.hpp:31-48](), [src/logging.cpp:140-196]()

### Scoped Log Level Management

The class `LIEF::logging::Scoped` enables RAII-style setting and automatic restoring of log levels. This is particularly useful for sections of code requiring more verbosity temporarily (e.g., debugging parsing issues).

```cpp
{
  auto scope = logging::level_scope(Level::Debug);
  // logs within this block will have debug enabled
}
// upon scope destruction, level resets to previous value
```

This pattern is exposed to Python with RAII context managers, enabling idiomatic `with` statements controlling verbosity.

Sources: [include/LIEF/logging.hpp:232-254](), [api/python/src/pyLIEF.cpp:130-210]()

## Debugging Utilities and Macros

LIEF provides a set of macros to simplify internal debugging and error checking:

| Macro             | Description                                                              |
|-------------------|--------------------------------------------------------------------------|
| `LIEF_DEBUG(...)`  | Logs debug messages, active only if debug logging is enabled.            |
| `LIEF_INFO(...)`   | Logs informational messages.                                             |
| `LIEF_WARN(...)`   | Logs warnings.                                                           |
| `LIEF_ERR(...)`    | Logs errors.                                                             |
| `CHECK(cond, ...)` | Logs error if condition is false, continues execution.                   |
| `CHECK_FATAL(cond, ...)` | Logs error and aborts execution if condition is true.               |
| `LIEF_LOG_LOCATION()` | Logs the calling function name and line (conditional on debug flag).  |

The macros use the singleton logger instance and forward messages to spdlog sinks.

Sources: [src/logging.hpp:29-60](), [src/logging.hpp:168-181]()

## Python Logging Integration

LIEF's Python bindings (`pyLIEF`) integrate logging tightly with Python's runtime environment:

- A specialized `python_stderr_sink_mt` sink redirects spdlog messages to Python's `PySys_WriteStderr`.
- The sink implements message chunking (max 1000 bytes per chunk) to handle large log lines safely in Python's interpreter.
- Python exposes logging control APIs that mirror C++ functions: `disable()`, `enable()`, `set_level()`, `set_path()`, `log()`.
- The `logging.level_scope()` returns a scoped context object usable with Python's `with` statement that sets temporary log levels.

```mermaid
graph TB
    subgraph "Python Binding - pyLIEF (api/python/src/pyLIEF.cpp)"
        PyModule["lief.logging module"]
        LogEnum["Level Enum"]
        LogImpl["log_impl<LIEF::logging::Level>"]
    end
    
    subgraph "spdlog Python Sink (api/python/src/spdlog/sinks/python_sink.h)"
        PySink["python_base_sink"]
        Chunker["Message chunking (BUFFER_SIZE=1000)"]
        PySysWrite["PySys_WriteStderr or PySys_WriteStdout"]
    end
    
    PyModule --> LogImpl
    LogImpl --> PySink
    PySink --> Chunker
    Chunker --> PySysWrite
```

This facilitates consistent log flows and debugging information whether the user is developing in C++ or Python.

Sources: [api/python/src/pyLIEF.cpp:106-211](), [api/python/src/spdlog/sinks/python_sink.h:17-53](), [api/python/lief/logging.pyi]()

## Profiling Infrastructure

LIEF provides standalone profiling binaries to benchmark format parsers and internal processing. These profiler executables are located in the `profiling/` directory:

- `elf_profiler.cpp` — Profiles ELF parsing operations.
- `pe_profiler.cpp` — Profiles PE format handling.
- `macho_profiler.cpp` — Profiles Mach-O parsing tasks.

They use specialized compiler flags disabling built-in allocation optimizations and enable frame pointer generation for accurate profiling data.

The profilers can recursively scan directories or process single files for stress testing and performance measurement.

```mermaid
graph TD
    Profilers["Profiling executables"]
    ELFProfiler["elf_profiler.cpp"]
    PEProfiler["pe_profiler.cpp"]
    MachOProfiler["macho_profiler.cpp"]
    
    Profilers --> ELFProfiler
    Profilers --> PEProfiler
    Profilers --> MachOProfiler

    Flags["Compile Flags:"]
    Flags --> "-fno-builtin-malloc"
    Flags --> "-fno-omit-frame-pointer"
    Flags --> "-g -gdwarf-5"
    Flags --> "-O3"

    Profilers --- Flags
```

Sources: [profiling/CMakeLists.txt:1-30](), [profiling/elf_profiler.cpp](), [profiling/macho_profiler.cpp]()

## Extended Feature Support Detection

When usage of features requiring the **LIEF Extended** version (e.g., DWARF debug info handling) is attempted, the logging system warns users with a predefined message.

The function `LIEF::logging::needs_lief_extended()` checks at runtime if the extended version is available and emits a warning if it's not.

This informs developers and users of feature limitations based on build configuration.

Sources: [src/logging.hpp:183-189](), [api/python/src/pyLIEF.cpp:91-93]()

---

# Summary Tables

| Logging Components              | Code Symbol / File                          | Role                                                                                     |
|--------------------------------|--------------------------------------------|------------------------------------------------------------------------------------------|
| Logger Management               | `LIEF::logging::Logger`, `spdlog::registry` | Central control point for logger instances and output sinks.                             |
| Platform Detection              | `LIEF::current_platform()`, `PLAT_*` enums | Chooses platform-appropriate sinks for output.                                           |
| Logging Levels                 | `LIEF::logging::Level` enums                | Defines hierarchical log severity.                                                       |
| Scoped Logging Context         | `LIEF::logging::Scoped`                      | RAII helper for temporarily changing logging level inside code blocks.                   |
| Internal Debug Macros          | `LIEF_DEBUG`, `CHECK`, `CHECK_FATAL`        | Macros for zero-cost debug checks and error reporting.                                   |
| Python Integration             | `python_stderr_sink_mt`, `pyLIEF.cpp`       | Redirect logs into Python's runtime output, with context managers for log scopes.        |
| Profiling Tools                | `elf_profiler.cpp`, `macho_profiler.cpp`    | Standalone executables for profiling binary parsers and processors.                      |

---

This logging and debugging architecture is integral to LIEF, ensuring robust, scalable development and user experience across multiple platforms and language bindings.

Sources Summary:  
[src/logging.cpp](38-74,92-105)(), [src/logging.hpp](29-60,64-155,168-181)(), [include/LIEF/logging.hpp](31-48,232-254)(), [include/LIEF/platforms.hpp]()  
[api/python/src/pyLIEF.cpp](106-211)(), [api/python/src/spdlog/sinks/python_sink.h](17-53)(), [api/python/lief/logging.pyi]()  
[profiling/CMakeLists.txt](1-30)(), [profiling/elf_profiler.cpp](), [profiling/macho_profiler.cpp]()

---

# Page: Additional Format Support

# Additional Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/lief/COFF.pyi](api/python/lief/COFF.pyi)
- [api/python/src/COFF/objects/pyBinary.cpp](api/python/src/COFF/objects/pyBinary.cpp)
- [api/python/src/DWARF/editor/pyEnumType.cpp](api/python/src/DWARF/editor/pyEnumType.cpp)
- [api/python/src/DWARF/types/pyEnum.cpp](api/python/src/DWARF/types/pyEnum.cpp)
- [api/rust/crates/lief-ffi/src/coff/binary.rs](api/rust/crates/lief-ffi/src/coff/binary.rs)
- [api/rust/crates/lief/src/coff/binary.rs](api/rust/crates/lief/src/coff/binary.rs)
- [api/rust/crates/lief/tests/coff_tests.rs](api/rust/crates/lief/tests/coff_tests.rs)
- [api/rust/include/LIEF/rust/COFF/Binary.hpp](api/rust/include/LIEF/rust/COFF/Binary.hpp)
- [api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp](api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp)
- [api/rust/include/LIEF/rust/DWARF/types/Enum.hpp](api/rust/include/LIEF/rust/DWARF/types/Enum.hpp)
- [include/LIEF/ART/Parser.hpp](include/LIEF/ART/Parser.hpp)
- [include/LIEF/Abstract/Parser.hpp](include/LIEF/Abstract/Parser.hpp)
- [include/LIEF/COFF/Binary.hpp](include/LIEF/COFF/Binary.hpp)
- [include/LIEF/DEX/Parser.hpp](include/LIEF/DEX/Parser.hpp)
- [include/LIEF/DWARF/editor/EnumType.hpp](include/LIEF/DWARF/editor/EnumType.hpp)
- [include/LIEF/DWARF/types/Enum.hpp](include/LIEF/DWARF/types/Enum.hpp)
- [include/LIEF/OAT/Parser.hpp](include/LIEF/OAT/Parser.hpp)
- [include/LIEF/VDEX/Parser.hpp](include/LIEF/VDEX/Parser.hpp)
- [src/ART/Parser.cpp](src/ART/Parser.cpp)
- [src/Abstract/Parser.cpp](src/Abstract/Parser.cpp)
- [src/COFF/Binary.cpp](src/COFF/Binary.cpp)
- [src/DEX/Parser.cpp](src/DEX/Parser.cpp)
- [src/DEX/hash.cpp](src/DEX/hash.cpp)
- [src/DEX/json.cpp](src/DEX/json.cpp)
- [src/DWARF/dwarf.cpp](src/DWARF/dwarf.cpp)
- [src/OAT/Parser.cpp](src/OAT/Parser.cpp)
- [src/OAT/Parser.tcc](src/OAT/Parser.tcc)
- [src/VDEX/Parser.cpp](src/VDEX/Parser.cpp)
- [tests/coff/test_coff_simple.py](tests/coff/test_coff_simple.py)
- [tests/dex/test_dex.py](tests/dex/test_dex.py)
- [tests/dwarf/test_binaryninja.py](tests/dwarf/test_binaryninja.py)
- [tests/dwarf/test_types.py](tests/dwarf/test_types.py)
- [tests/elf/test_747.py](tests/elf/test_747.py)
- [tests/elf/test_760.py](tests/elf/test_760.py)

</details>



This page provides an overview of LIEF's support for binary formats beyond the primary ELF, PE, and Mach-O formats. This includes Windows object files (COFF), Android-specific runtime formats (DEX, OAT, VDEX, ART), and advanced debugging and metadata extraction features (DWARF, PDB, Dyld Shared Cache, Objective-C).

## High-Level Architecture Overview

LIEF extends its core parsing capabilities to handle specialized formats by leveraging its internal stream system and format-specific class hierarchies. While ELF, PE, and Mach-O are the primary targets, these additional formats allow LIEF to be used in mobile security (Android), compiler toolchain analysis (COFF/DWARF), and deep macOS/iOS system analysis. The `LIEF::Parser::parse` interface serves as the primary dispatcher for these formats [src/Abstract/Parser.cpp:55-89]().

### Format and Metadata Mapping
Title: Format to Code Entity Mapping
```mermaid
graph TD
    subgraph "Binary Formats"
        COFF["COFF Object File"]
        DEX["DEX (Dalvik Executable)"]
        OAT["OAT (Ahead-of-Time)"]
        VDEX["VDEX (Verified DEX)"]
        ART["ART (Android Runtime)"]
    end

    subgraph "LIEF Code Entities"
        L_COFF_BIN["LIEF::COFF::Binary"]
        L_DEX_FILE["LIEF::DEX::File"]
        L_OAT_BIN["LIEF::OAT::Binary"]
        L_VDEX_FILE["LIEF::VDEX::File"]
        L_DWARF_INFO["LIEF::dwarf::DebugInfo"]
    end

    subgraph "Metadata Systems"
        DWARF["DWARF Debug Info"]
        PDB["PDB (Program Database)"]
        OBJC["Objective-C Metadata"]
    end

    COFF --> L_COFF_BIN
    DEX --> L_DEX_FILE
    OAT --> L_OAT_BIN
    VDEX --> L_VDEX_FILE
    
    L_OAT_BIN -- "contains" --> L_DEX_FILE
    L_VDEX_FILE -- "contains" --> L_DEX_FILE
    L_OAT_BIN -- "links to" --> L_VDEX_FILE

    DWARF --> L_DWARF_INFO
    L_DWARF_INFO -- "extracts from" --> L_OAT_BIN
    L_COFF_BIN -- "contains" --> DWARF
```
Sources: [src/Abstract/Parser.cpp:57-61](), [src/OAT/Parser.cpp:128-161](), [src/OAT/Parser.tcc:106-108](), [src/COFF/Binary.cpp:16-20](), [src/DWARF/dwarf.cpp:15-25]()

---

## COFF & Android Formats

LIEF provides specialized support for the Android runtime ecosystem and Windows object files.

### Android Runtime (ART)
The Android support covers the entire execution pipeline:
*   **DEX**: The Dalvik Executable format used by the Android Runtime. LIEF can parse classes, methods, and even de-optimize bytecode.
*   **OAT**: The Ahead-of-Time compiled format. LIEF treats OAT as a specialized ELF file that contains embedded DEX files, often identified by `oatdata` and `oatexec` symbols [src/OAT/Parser.tcc:62-84]().
*   **VDEX**: Verified DEX files that accompany OAT files to speed up verification [src/OAT/Parser.cpp:65-76]().
*   **ART**: The Android Runtime image format used for pre-loaded boot images.

### COFF
LIEF supports the Common Object File Format (COFF) used primarily for Windows `.obj` files. This allows for the inspection of object files before they are linked into a final PE binary. LIEF handles both `RegularHeader` and `BigObjHeader` variants [api/rust/crates/lief/tests/coff_tests.rs:9-16]().

For details, see [COFF & Android Formats](#9.1).

Sources: [src/OAT/Parser.tcc:57-109](), [src/OAT/Parser.cpp:128-161](), [api/python/lief/COFF.pyi:11-54](), [src/COFF/Binary.cpp:44-56]()

---

## DWARF & PDB Debug Information

LIEF includes powerful engines for processing debugging information, which is essential for symbolication and type recovery.

### DWARF
The DWARF engine allows for deep inspection of compilation units, functions, variables, and complex types (structs, enums, unions). It also features a **DWARF Editor** for modifying or creating debug information [src/DWARF/dwarf.cpp:17-36](). The API supports traversing `CompilationUnit` objects to find functions and types [tests/dwarf/test_types.py:17-33]().

### PDB
For Windows binaries, LIEF provides support for parsing PDB files, enabling the extraction of symbols and type information that are stored externally from the PE binary.

### Debug Information Abstraction
Title: Debug Information Entity Relationship
```mermaid
graph LR
    subgraph "LIEF::dwarf Namespace"
        DI["DebugInfo"]
        CU["CompilationUnit"]
        FUNC["Function"]
        VAR["Variable"]
        TYPE["Type"]
    end

    DI -- "compilation_units()" --> CU
    CU -- "functions()" --> FUNC
    CU -- "variables()" --> VAR
    CU -- "types()" --> TYPE
    FUNC -- "type()" --> TYPE
    VAR -- "type()" --> TYPE
    TYPE -- "underlying_type()" --> TYPE
```
Sources: [src/DWARF/dwarf.cpp:67-97](), [tests/dwarf/test_types.py:17-45](), [src/DWARF/dwarf.cpp:115-150]()

For details, see [DWARF & PDB Debug Information](#9.2).

Sources: [src/DWARF/dwarf.cpp:113-161](), [tests/dwarf/test_types.py:12-85](), [api/python/src/DWARF/types/pyEnum.cpp:12-50]()

---

## Dyld Shared Cache & Objective-C

Specialized support for Apple's ecosystem allows for the analysis of system-level binaries and high-level language metadata.

### Dyld Shared Cache (DSC)
LIEF can parse the Dyld Shared Cache used by iOS and macOS. This includes the ability to list sub-libraries and extract specific Mach-O binaries from the cache for individual analysis.

### Objective-C Metadata
LIEF can extract Objective-C specific structures from Mach-O binaries, including class definitions, method signatures, and protocols. This is often integrated with LIEF's disassembly capabilities to provide a higher-level view of the code.

For details, see [Dyld Shared Cache & Objective-C](#9.3).

Sources: [api/rust/include/LIEF/rust/COFF/Binary.hpp:101-119](), [api/python/src/COFF/objects/pyBinary.cpp:138-172]()

---

## Summary of Additional Formats

| Format | Scope | Key Classes |
| :--- | :--- | :--- |
| **DEX** | Android Bytecode | `LIEF::DEX::File`, `LIEF::DEX::Class`, `LIEF::DEX::Method` |
| **OAT** | Android AOT | `LIEF::OAT::Binary`, `LIEF::OAT::Parser` |
| **VDEX** | Android Verification | `LIEF::VDEX::File`, `LIEF::VDEX::Parser` |
| **DWARF** | Debugging (Linux/macOS) | `LIEF::dwarf::DebugInfo`, `LIEF::dwarf::CompilationUnit`, `LIEF::dwarf::Editor` |
| **COFF** | Windows Objects | `LIEF::COFF::Binary`, `LIEF::COFF::Section`, `LIEF::COFF::Symbol` |

Sources: [include/LIEF/OAT/Parser.hpp:40-47](), [api/python/lief/COFF.pyi:55-126](), [src/DWARF/dwarf.cpp:17-25](), [src/Abstract/Parser.cpp:25-48]()

---

# Page: COFF & Android Formats

# COFF & Android Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/lief/COFF.pyi](api/python/lief/COFF.pyi)
- [api/python/src/COFF/objects/pyBinary.cpp](api/python/src/COFF/objects/pyBinary.cpp)
- [api/python/src/COFF/objects/pySection.cpp](api/python/src/COFF/objects/pySection.cpp)
- [api/python/src/MachO/objects/pyParserConfig.cpp](api/python/src/MachO/objects/pyParserConfig.cpp)
- [api/rust/crates/lief-ffi/src/coff/binary.rs](api/rust/crates/lief-ffi/src/coff/binary.rs)
- [api/rust/crates/lief/src/coff/binary.rs](api/rust/crates/lief/src/coff/binary.rs)
- [api/rust/crates/lief/tests/coff_tests.rs](api/rust/crates/lief/tests/coff_tests.rs)
- [api/rust/include/LIEF/rust/COFF/Binary.hpp](api/rust/include/LIEF/rust/COFF/Binary.hpp)
- [api/rust/include/LIEF/rust/COFF/Section.hpp](api/rust/include/LIEF/rust/COFF/Section.hpp)
- [include/LIEF/ART/Parser.hpp](include/LIEF/ART/Parser.hpp)
- [include/LIEF/Abstract/Parser.hpp](include/LIEF/Abstract/Parser.hpp)
- [include/LIEF/COFF/Binary.hpp](include/LIEF/COFF/Binary.hpp)
- [include/LIEF/COFF/Parser.hpp](include/LIEF/COFF/Parser.hpp)
- [include/LIEF/COFF/Section.hpp](include/LIEF/COFF/Section.hpp)
- [include/LIEF/DEX/Class.hpp](include/LIEF/DEX/Class.hpp)
- [include/LIEF/DEX/Field.hpp](include/LIEF/DEX/Field.hpp)
- [include/LIEF/DEX/Parser.hpp](include/LIEF/DEX/Parser.hpp)
- [include/LIEF/DEX/instructions.hpp](include/LIEF/DEX/instructions.hpp)
- [include/LIEF/DEX/utils.hpp](include/LIEF/DEX/utils.hpp)
- [include/LIEF/MachO/BinaryParser.hpp](include/LIEF/MachO/BinaryParser.hpp)
- [include/LIEF/MachO/Parser.hpp](include/LIEF/MachO/Parser.hpp)
- [include/LIEF/MachO/ParserConfig.hpp](include/LIEF/MachO/ParserConfig.hpp)
- [include/LIEF/OAT/Class.hpp](include/LIEF/OAT/Class.hpp)
- [include/LIEF/OAT/Parser.hpp](include/LIEF/OAT/Parser.hpp)
- [include/LIEF/VDEX/Parser.hpp](include/LIEF/VDEX/Parser.hpp)
- [src/ART/Parser.cpp](src/ART/Parser.cpp)
- [src/ART/utils.cpp](src/ART/utils.cpp)
- [src/Abstract/Parser.cpp](src/Abstract/Parser.cpp)
- [src/COFF/Binary.cpp](src/COFF/Binary.cpp)
- [src/COFF/Parser.cpp](src/COFF/Parser.cpp)
- [src/COFF/Section.cpp](src/COFF/Section.cpp)
- [src/DEX/Class.cpp](src/DEX/Class.cpp)
- [src/DEX/File.cpp](src/DEX/File.cpp)
- [src/DEX/Parser.cpp](src/DEX/Parser.cpp)
- [src/DEX/Parser.tcc](src/DEX/Parser.tcc)
- [src/DEX/Type.cpp](src/DEX/Type.cpp)
- [src/DEX/hash.cpp](src/DEX/hash.cpp)
- [src/DEX/instructions.cpp](src/DEX/instructions.cpp)
- [src/DEX/json.cpp](src/DEX/json.cpp)
- [src/DEX/utils.cpp](src/DEX/utils.cpp)
- [src/MachO/BinaryParser.cpp](src/MachO/BinaryParser.cpp)
- [src/MachO/Parser.cpp](src/MachO/Parser.cpp)
- [src/MachO/ParserConfig.cpp](src/MachO/ParserConfig.cpp)
- [src/OAT/Binary.cpp](src/OAT/Binary.cpp)
- [src/OAT/Parser.cpp](src/OAT/Parser.cpp)
- [src/OAT/Parser.tcc](src/OAT/Parser.tcc)
- [src/OAT/oat_124.tcc](src/OAT/oat_124.tcc)
- [src/OAT/oat_131.tcc](src/OAT/oat_131.tcc)
- [src/OAT/oat_64.tcc](src/OAT/oat_64.tcc)
- [src/OAT/oat_79.tcc](src/OAT/oat_79.tcc)
- [src/OAT/utils.cpp](src/OAT/utils.cpp)
- [src/PE/LoadConfigurations/DynamicRelocation/DynamicFixupARM64X.cpp](src/PE/LoadConfigurations/DynamicRelocation/DynamicFixupARM64X.cpp)
- [src/VDEX/File.cpp](src/VDEX/File.cpp)
- [src/VDEX/Header.tcc](src/VDEX/Header.tcc)
- [src/VDEX/Parser.cpp](src/VDEX/Parser.cpp)
- [src/VDEX/Parser.tcc](src/VDEX/Parser.tcc)
- [src/VDEX/utils.cpp](src/VDEX/utils.cpp)
- [tests/coff/test_coff_simple.py](tests/coff/test_coff_simple.py)
- [tests/coff/test_coff_strings.py](tests/coff/test_coff_strings.py)

</details>



This page covers LIEF's support for the **Common Object File Format (COFF)**, primarily used for Windows object files (`.obj`), and the suite of **Android Runtime** formats: **DEX** (Dalvik Executable), **OAT** (Ahead-of-Time), **VDEX**, and **ART**.

## 1. Android DEX (Dalvik Executable)

LIEF provides a comprehensive parser and object model for DEX files, which contain the compiled bytecode for Android applications. The implementation supports multiple DEX versions (e.g., 035, 037, 038, 039).

### 1.1 DEX Parsing Pipeline
The `LIEF::DEX::Parser` orchestrates the extraction of structural metadata and bytecode. It follows a multi-stage process to resolve cross-references between strings, types, and method prototypes.

| Stage | Function | Description |
| :--- | :--- | :--- |
| **Header** | `parse_header<DEX_T>()` | Validates magic numbers and extracts pool offsets. [src/DEX/Parser.tcc:57-67]() |
| **Map** | `parse_map<DEX_T>()` | Parses the `map_list` which defines the layout of the DEX file. [src/DEX/Parser.tcc:70-89]() |
| **Pools** | `parse_strings<DEX_T>()`, `parse_types<DEX_T>()` | Populates string and type tables used by other structures. [src/DEX/Parser.tcc:93-194]() |
| **Members** | `parse_fields<DEX_T>()`, `parse_methods<DEX_T>()` | Extracts field and method definitions. [src/DEX/Parser.tcc:197-236]() |
| **Resolution** | `resolve_inheritance()`, `resolve_external_methods()` | Links classes to parents and resolves external symbols. [src/DEX/Parser.tcc:48-51]() |

### 1.2 DEX Object Model
The `LIEF::DEX::File` class acts as the root container.

*   **`LIEF::DEX::Class`**: Represents a Java/Kotlin class. It includes access flags, parent class pointers, and lists of methods/fields. [include/LIEF/DEX/Class.hpp:36-134]()
*   **`LIEF::DEX::Method`**: Contains the Dalvik bytecode and `dex2dex` optimization info. [src/DEX/File.cpp:84-92]()
*   **`LIEF::DEX::Field`**: Represents class variables with associated `LIEF::DEX::Type`. [include/LIEF/DEX/Field.hpp:34-90]()

### 1.3 De-optimization (De-quicken)
Android's `dex2dex` compiler "quickens" bytecode by replacing standard opcodes (like `IGET`) with optimized versions (like `IGET_QUICK`) that use offsets instead of indices. LIEF can revert these optimizations via `File::raw(bool deoptimize)`.

**DEX De-optimization Flow:**
1.  Identify quickened opcodes (e.g., `OP_IGET_QUICK`, `OP_IPUT_QUICK`). [src/DEX/File.cpp:124-175]()
2.  Lookup original indices from `dex2dex_method_info_t`. [src/DEX/File.cpp:92-100]()
3.  Rewrite bytecode with standard Dalvik opcodes. [src/DEX/File.cpp:133-160]()

**Sources:** `src/DEX/Parser.tcc`, `src/DEX/File.cpp`, `include/LIEF/DEX/Class.hpp`, `include/LIEF/DEX/Field.hpp`, `src/DEX/instructions.cpp`.

---

## 2. Android OAT (Ahead-of-Time)

OAT is a specialized ELF file format used by the Android Runtime (ART) to store compiled native code alongside original DEX files.

### 2.1 OAT Structure & ELF Integration
An OAT file is essentially an ELF binary containing specific symbols: `oatdata`, `oatexec`, and `oatlastword`. LIEF detects OAT by looking for these symbols and the `oat` magic at the `oatdata` address.

**OAT Detection Logic:**
```mermaid
graph TD
    A["ELF::is_elf()"] -->|True| B["ELF::Parser::parse()"]
    B --> C["OAT::is_oat(ELF::Binary)"]
    C --> D{"Check Symbol 'oatdata'"}
    D -->|Found| E["Verify 'oat\n' Magic"]
    E -->|Match| F["Identify OAT Version"]
```
*Sources: [src/OAT/utils.cpp:29-57]()*

### 2.2 Version-Specific Parsing
LIEF uses C++ templates to handle different OAT versions (64, 79, 88, 124, 131), as the internal header structures and DEX positioning change across Android releases.

*   **OAT 64 (Android 6.0)**: DEX files are embedded directly after the OAT header. [src/OAT/oat_64.tcc:35-93]()
*   **OAT 79 (Android 7.0)**: Introduces `type_lookup_table` and changes to class offset management. [src/OAT/oat_79.tcc:35-96]()
*   **OAT 88+**: Supports Android 7.1.2 through 9.0. [src/OAT/utils.cpp:102-115]()

### 2.3 OAT Object Mapping
The `LIEF::OAT::Binary` class extends the `LIEF::ELF::Binary` concept.

| Code Entity | Description |
| :--- | :--- |
| `LIEF::OAT::DexFile` | Wrapper around an embedded or external `DEX::File`. [src/OAT/Parser.tcc:107]() |
| `LIEF::OAT::Class` | Mirrors `DEX::Class` but adds OAT-specific status and method bitmaps. [src/OAT/Parser.tcc:108]() |
| `LIEF::OAT::Method` | Links native code offsets in the ELF `oatexec` section to DEX methods. [src/OAT/Parser.tcc:58-99]() |

**Sources:** `src/OAT/Binary.cpp`, `src/OAT/Parser.tcc`, `src/OAT/utils.cpp`, `src/OAT/oat_64.tcc`, `src/OAT/oat_79.tcc`.

---

## 3. Android VDEX

VDEX files were introduced in Android 8.0 to store uncompressed DEX code separately from the native code in OAT files.

*   **Header**: Contains magic (`vdex`) and versioning info. [src/VDEX/utils.cpp:28-51]()
*   **DEX Extraction**: `LIEF::VDEX::Parser` extracts embedded DEX files by parsing the VDEX header and checksums. [src/VDEX/Parser.tcc:60-104]()
*   **Quickening Info**: VDEX files (specifically versions 6 and 10) contain "quickening" data used to de-optimize DEX bytecode. [src/VDEX/Parser.tcc:125-230]()

**Sources:** `src/VDEX/Parser.tcc`, `src/VDEX/utils.cpp`, `src/VDEX/File.cpp`.

---

## 4. Android ART (Image)

ART files are memory-mapped images of the heap, containing pre-instantiated objects and classes. LIEF supports ART detection and versioning.

*   **Detection**: LIEF checks for the `art\n` magic at the beginning of the file. [src/ART/utils.cpp:28-36]()
*   **Versioning**: Maps ART versions (e.g., 17, 29, 44) to Android releases. [src/ART/utils.cpp:82-97]()

**Sources:** `src/ART/utils.cpp`.

---

## 5. COFF Support

LIEF supports the **Common Object File Format (COFF)**, primarily used for Windows object files (`.obj`). LIEF provides a dedicated parser and binary model for these files, separate from the full PE format.

### 5.1 COFF Parser Implementation
The `LIEF::COFF::Parser` processes the file in a sequential manner, populating the `LIEF::COFF::Binary` object.

| Parsing Function | Responsibility |
| :--- | :--- |
| `parse_header()` | Parses the `RegularHeader` or `BigObjHeader`. [src/COFF/Parser.cpp:100-109]() |
| `parse_string_table()` | Extracts long names and strings referenced by sections/symbols. [src/COFF/Parser.cpp:82-85]() |
| `parse_symbols()` | Handles the COFF symbol table and its auxiliary symbols. [src/COFF/Parser.cpp:87-90]() |
| `parse_sections()` | Processes section headers and their associated relocations. [src/COFF/Parser.cpp:133-172]() |

### 5.2 Relocations & Symbols
COFF files rely heavily on relocations for the linking process. LIEF supports extended relocations when the relocation count exceeds `0xFFFF`. [src/COFF/Parser.cpp:187-207]()

**COFF Relocation Flow:**
```mermaid
graph LR
    subgraph "COFF Binary Structure"
        SEC["LIEF::COFF::Section"]
        REL["LIEF::COFF::Relocation"]
        SYM["LIEF::COFF::Symbol"]
        
        SEC -- "contains" --> REL
        REL -- "references" --> SYM
        SYM -- "belongs to" --> SEC
    end
```
*Sources: [src/COFF/Parser.cpp:222-228](), [src/COFF/Parser.cpp:153-159]()*

**Sources:** `src/COFF/Parser.cpp`, `include/LIEF/COFF/Binary.hpp`, `include/LIEF/COFF/Section.hpp`, `include/LIEF/COFF/Symbol.hpp`.

---

## 6. Format Relationships

The following diagram illustrates how LIEF bridges the "Natural Language Space" of Android system components to the "Code Entity Space" of the library.

### Android Runtime Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        APK["Android Package (APK)"]
        ART_RT["Android Runtime (ART)"]
        DEX_BC["Dalvik Bytecode"]
        NAT_CODE["Compiled Native Code"]
    end

    subgraph "Code Entity Space (LIEF)"
        L_DEX_FILE["LIEF::DEX::File"]
        L_OAT_BIN["LIEF::OAT::Binary"]
        L_VDEX_FILE["LIEF::VDEX::File"]
        L_ELF_BIN["LIEF::ELF::Binary"]
        
        L_OAT_BIN -- "Inherits From" --> L_ELF_BIN
        L_OAT_BIN -- "Contains/Links" --> L_DEX_FILE
        L_VDEX_FILE -- "Contains" --> L_DEX_FILE
        L_OAT_BIN -- "Optional Sync" --> L_VDEX_FILE
    end

    APK -.-> L_DEX_FILE
    ART_RT -.-> L_OAT_BIN
    DEX_BC -.-> L_DEX_FILE
    NAT_CODE -.-> L_ELF_BIN
```
*Sources: [src/OAT/Binary.cpp:38](), [src/OAT/Parser.tcc:58-109](), [src/VDEX/Parser.tcc:68-94]().*

---

# Page: DWARF & PDB Debug Information

# DWARF & PDB Debug Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/lief/dwarf/__init__.pyi](api/python/lief/dwarf/__init__.pyi)
- [api/python/lief/pdb/__init__.pyi](api/python/lief/pdb/__init__.pyi)
- [api/python/lief/pdb/types.pyi](api/python/lief/pdb/types.pyi)
- [api/python/src/DWARF/editor/pyEnumType.cpp](api/python/src/DWARF/editor/pyEnumType.cpp)
- [api/python/src/DWARF/pyCompilationUnit.cpp](api/python/src/DWARF/pyCompilationUnit.cpp)
- [api/python/src/DWARF/pyDebugInfo.cpp](api/python/src/DWARF/pyDebugInfo.cpp)
- [api/python/src/DWARF/pyFunction.cpp](api/python/src/DWARF/pyFunction.cpp)
- [api/python/src/DWARF/pyType.cpp](api/python/src/DWARF/pyType.cpp)
- [api/python/src/DWARF/pyVariable.cpp](api/python/src/DWARF/pyVariable.cpp)
- [api/python/src/DWARF/types/pyClassLike.cpp](api/python/src/DWARF/types/pyClassLike.cpp)
- [api/python/src/DWARF/types/pyEnum.cpp](api/python/src/DWARF/types/pyEnum.cpp)
- [api/python/src/PDB/pyCompilationUnit.cpp](api/python/src/PDB/pyCompilationUnit.cpp)
- [api/python/src/PDB/pyDebugInfo.cpp](api/python/src/PDB/pyDebugInfo.cpp)
- [api/python/src/PDB/pyFunction.cpp](api/python/src/PDB/pyFunction.cpp)
- [api/python/src/PDB/pyType.cpp](api/python/src/PDB/pyType.cpp)
- [api/python/src/PDB/types/pyMethod.cpp](api/python/src/PDB/types/pyMethod.cpp)
- [api/python/src/PDB/types/pySimple.cpp](api/python/src/PDB/types/pySimple.cpp)
- [api/python/src/pyDebugDeclOpt.cpp](api/python/src/pyDebugDeclOpt.cpp)
- [api/rust/crates/lief-ffi/src/debug_decl_opt.rs](api/rust/crates/lief-ffi/src/debug_decl_opt.rs)
- [api/rust/crates/lief/src/decl_opt.rs](api/rust/crates/lief/src/decl_opt.rs)
- [api/rust/include/LIEF/rust/DWARF/DebugInfo.hpp](api/rust/include/LIEF/rust/DWARF/DebugInfo.hpp)
- [api/rust/include/LIEF/rust/DWARF/Function.hpp](api/rust/include/LIEF/rust/DWARF/Function.hpp)
- [api/rust/include/LIEF/rust/DWARF/Variable.hpp](api/rust/include/LIEF/rust/DWARF/Variable.hpp)
- [api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp](api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp)
- [api/rust/include/LIEF/rust/DWARF/types/ClassLike.hpp](api/rust/include/LIEF/rust/DWARF/types/ClassLike.hpp)
- [api/rust/include/LIEF/rust/DWARF/types/Enum.hpp](api/rust/include/LIEF/rust/DWARF/types/Enum.hpp)
- [api/rust/include/LIEF/rust/DebugDeclOpt.hpp](api/rust/include/LIEF/rust/DebugDeclOpt.hpp)
- [api/rust/include/LIEF/rust/DyldSharedCache/DyldSharedCache.hpp](api/rust/include/LIEF/rust/DyldSharedCache/DyldSharedCache.hpp)
- [api/rust/include/LIEF/rust/PDB/DebugInfo.hpp](api/rust/include/LIEF/rust/PDB/DebugInfo.hpp)
- [api/rust/include/LIEF/rust/PDB/types/Method.hpp](api/rust/include/LIEF/rust/PDB/types/Method.hpp)
- [api/rust/include/LIEF/rust/PDB/types/Simple.hpp](api/rust/include/LIEF/rust/PDB/types/Simple.hpp)
- [api/rust/include/LIEF/rust/PE/signature/Signature.hpp](api/rust/include/LIEF/rust/PE/signature/Signature.hpp)
- [include/LIEF/DWARF/DebugInfo.hpp](include/LIEF/DWARF/DebugInfo.hpp)
- [include/LIEF/DWARF/Function.hpp](include/LIEF/DWARF/Function.hpp)
- [include/LIEF/DWARF/Type.hpp](include/LIEF/DWARF/Type.hpp)
- [include/LIEF/DWARF/Variable.hpp](include/LIEF/DWARF/Variable.hpp)
- [include/LIEF/DWARF/editor/EnumType.hpp](include/LIEF/DWARF/editor/EnumType.hpp)
- [include/LIEF/DWARF/types/ClassLike.hpp](include/LIEF/DWARF/types/ClassLike.hpp)
- [include/LIEF/DWARF/types/Enum.hpp](include/LIEF/DWARF/types/Enum.hpp)
- [include/LIEF/DWARF/types/Typedef.hpp](include/LIEF/DWARF/types/Typedef.hpp)
- [include/LIEF/DebugDeclOpt.hpp](include/LIEF/DebugDeclOpt.hpp)
- [include/LIEF/ELF/NoteDetails/NoteGnuProperty.hpp](include/LIEF/ELF/NoteDetails/NoteGnuProperty.hpp)
- [include/LIEF/PDB/DebugInfo.hpp](include/LIEF/PDB/DebugInfo.hpp)
- [include/LIEF/PDB/types/Method.hpp](include/LIEF/PDB/types/Method.hpp)
- [include/LIEF/PDB/types/Simple.hpp](include/LIEF/PDB/types/Simple.hpp)
- [src/DWARF/dwarf.cpp](src/DWARF/dwarf.cpp)
- [src/DebugDeclOpt.cpp](src/DebugDeclOpt.cpp)
- [src/PDB/pdb.cpp](src/PDB/pdb.cpp)
- [tests/dex/test_dex.py](tests/dex/test_dex.py)
- [tests/dwarf/test_binaryninja.py](tests/dwarf/test_binaryninja.py)
- [tests/dwarf/test_misc.py](tests/dwarf/test_misc.py)
- [tests/dwarf/test_to_decl.py](tests/dwarf/test_to_decl.py)
- [tests/dwarf/test_types.py](tests/dwarf/test_types.py)
- [tests/dwarf/test_vars.py](tests/dwarf/test_vars.py)
- [tests/elf/test_747.py](tests/elf/test_747.py)
- [tests/elf/test_760.py](tests/elf/test_760.py)
- [tests/pdb/test_pdb_to_decl.py](tests/pdb/test_pdb_to_decl.py)

</details>



This page describes LIEF's support for debug information formats, specifically **DWARF** (typically used in ELF and Mach-O) and **PDB** (Program Database, used in PE). LIEF provides a unified `DebugInfo` interface while allowing deep, format-specific inspection and modification of types, variables, and functions.

## Abstract Debug Information Interface

LIEF defines a high-level `DebugInfo` class that serves as a base for format-specific implementations. This abstraction allows tools to query basic debug information (like function address resolution) without needing to know the underlying format.

| Class | Purpose | Key Methods |
| :--- | :--- | :--- |
| `LIEF::DebugInfo` | Abstract base class for debug information. | `format()`, `find_function_address()` |
| `LIEF::dwarf::DebugInfo` | DWARF-specific implementation. | `compilation_units()`, `find_type()`, `find_variable()` |
| `LIEF::pdb::DebugInfo` | PDB-specific implementation. | `public_symbols()`, `types()`, `guid()`, `age()` |

**Sources:**
* [include/LIEF/PDB/DebugInfo.hpp:37-37]()
* [api/python/lief/dwarf/__init__.pyi:318-335]()

---

## DWARF Support

LIEF's DWARF module provides a comprehensive API for navigating the tree of Debugging Information Entries (DIEs). It supports parsing complex types, scoped variables, and function metadata.

### Data Flow and Architecture

The DWARF parser maps the raw `.debug_info`, `.debug_str`, and other sections into a structured hierarchy. The entry point is typically the `CompilationUnit`.

Title: DWARF Entity Hierarchy
```mermaid
graph TD
    subgraph "Natural Language Space"
        CU_NL["Compilation Unit"]
        FUNC_NL["Function"]
        VAR_NL["Variable"]
        TYPE_NL["Data Type"]
    end

    subgraph "Code Entity Space"
        DI["LIEF::dwarf::DebugInfo"]
        CU["LIEF::dwarf::CompilationUnit"]
        FUNC["LIEF::dwarf::Function"]
        VAR["LIEF::dwarf::Variable"]
        TY["LIEF::dwarf::Type"]
        SCOPE["LIEF::dwarf::Scope"]
    end

    DI -->|"compilation_units()"| CU
    CU -->|"functions()"| FUNC
    CU -->|"variables()"| VAR
    CU -->|"types()"| TY
    FUNC -->|"variables()"| VAR
    VAR -->|"type()"| TY
    VAR -->|"scope()"| SCOPE
    FUNC -->|"scope()"| SCOPE

    CU_NL -.-> CU
    FUNC_NL -.-> FUNC
    VAR_NL -.-> VAR
    TYPE_NL -.-> TY
```
**Sources:**
* [src/DWARF/dwarf.cpp:115-162]() (Variable implementation)
* [src/DWARF/dwarf.cpp:244-280]() (Function implementation)
* [api/python/lief/dwarf/__init__.pyi:230-314]() (CompilationUnit and DebugInfo definitions)

### Type System

LIEF models DWARF types through a class hierarchy under `LIEF::dwarf::types`. This includes support for:
* **Base Types**: Fundamental types like `int`, `char` [tests/dwarf/test_types.py:23-31]().
* **Constructed Types**: `Pointer`, `Array`, `Reference`, `Const`, `Volatile` [src/DWARF/dwarf.cpp:38-61]().
* **Composite Types**: `Structure`, `Class`, `Union` (represented via `ClassLike`) [include/LIEF/DWARF/types/ClassLike.hpp:1-30]().

#### Member and Bitfield Support
For `Structure` and `Class` types, LIEF can resolve member offsets and bitfield positions.
* `LIEF::dwarf::types::Member::offset()`: Byte offset within the parent [tests/dwarf/test_types.py:90-91]().
* `LIEF::dwarf::types::Member::bit_offset()`: Bit offset for bitfields [tests/dwarf/test_types.py:184-192]().

### DWARF Editor

The `LIEF::dwarf::Editor` allows for modifying DWARF information or creating new entries. This is particularly useful for binary instrumentation or adding debug info to stripped binaries.

* **CompilationUnit creation**: Add new CUs to the debug info [src/DWARF/dwarf.cpp:28-28]().
* **Type creation**: Define new `StructType`, `EnumType`, or `BaseType` via the editor [src/DWARF/dwarf.cpp:27-34]().

**Sources:**
* [src/DWARF/dwarf.cpp:19-36]()
* [api/python/lief/dwarf/__init__.pyi:336-340]()

---

## PDB Support (Windows)

PDB support in LIEF focuses on Windows Program Database files. It provides access to the Public Symbol stream, the DBI (Debug Information) stream, and the TPI (Type Information) stream.

### Key Components

| Class | Role |
| :--- | :--- |
| `LIEF::pdb::PublicSymbol` | Represents symbols in the public stream (e.g., exported functions, global variables) [api/python/lief/pdb/__init__.pyi:299-312](). |
| `LIEF::pdb::CompilationUnit` | Corresponds to a "Module" in PDB terminology, tracking source files and contributions [api/python/lief/pdb/__init__.pyi:314-333](). |
| `LIEF::pdb::Type` | Base for PDB types like `Class`, `Pointer`, `Enum`, `Union` [api/python/lief/pdb/__init__.pyi:233-269](). |

Title: PDB Metadata Resolution
```mermaid
graph LR
    subgraph "PDB File Structure"
        DBI["DBI Stream (Modules)"]
        TPI["TPI Stream (Types)"]
        PUB["Public Symbol Stream"]
    end

    subgraph "LIEF Code Entities"
        L_DI["LIEF::pdb::DebugInfo"]
        L_CU["LIEF::pdb::CompilationUnit"]
        L_TY["LIEF::pdb::Type"]
        L_PS["LIEF::pdb::PublicSymbol"]
    end

    L_DI -->|"compilation_units()"| L_CU
    L_DI -->|"types()"| L_TY
    L_DI -->|"public_symbols()"| L_PS

    DBI -.-> L_CU
    TPI -.-> L_TY
    PUB -.-> L_PS
```

### Build Metadata
PDB files often contain detailed build environment information. LIEF exposes this through `LIEF::pdb::BuildMetadata`, including:
* **Compiler versions**: Frontend and backend versions [api/python/lief/pdb/__init__.pyi:211-214]().
* **Language**: Source language (C, C++, Rust, etc.) [api/python/lief/pdb/__init__.pyi:12-59]().
* **Build Info**: Current working directory, command line, and source file path [api/python/lief/pdb/__init__.pyi:199-209]().

**Sources:**
* [src/PDB/pdb.cpp:74-114]()
* [api/python/lief/pdb/__init__.pyi:11-232]()
* [api/python/lief/pdb/types.pyi:7-127]()

---

## Usage Examples

### DWARF Type Declaration (Python)
LIEF can generate C-style declarations for DWARF types using `to_decl`.

```python
import lief
elf = lief.parse("my_binary")
dbg = elf.debug_info

# Find a specific structure
struct_type = dbg.find_type("tm")
print(struct_type.to_decl())
```
**Sources:**
* [tests/dwarf/test_types.py:71-85]()
* [api/python/lief/dwarf/__init__.pyi:121-121]()

### PDB Public Symbol Resolution (C++)
```cpp
auto pdb = LIEF::pdb::DebugInfo::from_file("symbols.pdb");
if (pdb) {
    auto sym = pdb->find_public_symbol("MyFunction");
    if (sym) {
        std::cout << "RVA: " << std::hex << sym->RVA() << std::endl;
    }
}
```
**Sources:**
* [src/PDB/pdb.cpp:106-114]()
* [api/python/lief/pdb/__init__.pyi:278-286]()

---

# Page: Dyld Shared Cache & Objective-C

# Dyld Shared Cache & Objective-C

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/lief/assembly/__init__.pyi](api/python/lief/assembly/__init__.pyi)
- [api/python/lief/assembly/aarch64/__init__.pyi](api/python/lief/assembly/aarch64/__init__.pyi)
- [api/python/lief/assembly/arm.pyi](api/python/lief/assembly/arm.pyi)
- [api/python/lief/assembly/ebpf/__init__.pyi](api/python/lief/assembly/ebpf/__init__.pyi)
- [api/python/lief/assembly/mips/__init__.pyi](api/python/lief/assembly/mips/__init__.pyi)
- [api/python/lief/assembly/powerpc/__init__.pyi](api/python/lief/assembly/powerpc/__init__.pyi)
- [api/python/lief/assembly/riscv/__init__.pyi](api/python/lief/assembly/riscv/__init__.pyi)
- [api/python/lief/assembly/x86/__init__.pyi](api/python/lief/assembly/x86/__init__.pyi)
- [api/python/lief/dsc.pyi](api/python/lief/dsc.pyi)
- [api/python/src/DyldSharedCache/pyDyldSharedCache.cpp](api/python/src/DyldSharedCache/pyDyldSharedCache.cpp)
- [api/python/src/asm/aarch64/pyInstruction.cpp](api/python/src/asm/aarch64/pyInstruction.cpp)
- [api/python/src/asm/arm/pyInstruction.cpp](api/python/src/asm/arm/pyInstruction.cpp)
- [api/python/src/asm/ebpf/pyInstruction.cpp](api/python/src/asm/ebpf/pyInstruction.cpp)
- [api/python/src/asm/pyInstruction.cpp](api/python/src/asm/pyInstruction.cpp)
- [api/python/src/asm/riscv/pyOpcode.cpp](api/python/src/asm/riscv/pyOpcode.cpp)
- [api/python/src/asm/x86/pyInstruction.cpp](api/python/src/asm/x86/pyInstruction.cpp)
- [api/python/src/asm/x86/pyOpcode.cpp](api/python/src/asm/x86/pyOpcode.cpp)
- [api/rust/crates/lief-ffi/src/asm/x86/instruction.rs](api/rust/crates/lief-ffi/src/asm/x86/instruction.rs)
- [api/rust/crates/lief/src/assembly/x86/instruction.rs](api/rust/crates/lief/src/assembly/x86/instruction.rs)
- [api/rust/crates/lief/src/assembly/x86/opcodes.rs](api/rust/crates/lief/src/assembly/x86/opcodes.rs)
- [api/rust/crates/lief/tests/disassembler_test.rs](api/rust/crates/lief/tests/disassembler_test.rs)
- [api/rust/include/LIEF/rust/asm/Instruction.hpp](api/rust/include/LIEF/rust/asm/Instruction.hpp)
- [api/rust/include/LIEF/rust/asm/x86/Instruction.hpp](api/rust/include/LIEF/rust/asm/x86/Instruction.hpp)
- [doc/code/cpp/disassembler.cpp](doc/code/cpp/disassembler.cpp)
- [doc/code/python/disassembler.py](doc/code/python/disassembler.py)
- [doc/code/rust/src/disassembler.rs](doc/code/rust/src/disassembler.rs)
- [include/LIEF/DyldSharedCache/DyldSharedCache.hpp](include/LIEF/DyldSharedCache/DyldSharedCache.hpp)
- [include/LIEF/DyldSharedCache/Dylib.hpp](include/LIEF/DyldSharedCache/Dylib.hpp)
- [include/LIEF/DyldSharedCache/caching.hpp](include/LIEF/DyldSharedCache/caching.hpp)
- [include/LIEF/asm/Engine.hpp](include/LIEF/asm/Engine.hpp)
- [include/LIEF/asm/Instruction.hpp](include/LIEF/asm/Instruction.hpp)
- [include/LIEF/asm/aarch64/opcodes.hpp](include/LIEF/asm/aarch64/opcodes.hpp)
- [include/LIEF/asm/arm/opcodes.hpp](include/LIEF/asm/arm/opcodes.hpp)
- [include/LIEF/asm/ebpf/opcodes.hpp](include/LIEF/asm/ebpf/opcodes.hpp)
- [include/LIEF/asm/mips/opcodes.hpp](include/LIEF/asm/mips/opcodes.hpp)
- [include/LIEF/asm/powerpc/opcodes.hpp](include/LIEF/asm/powerpc/opcodes.hpp)
- [include/LIEF/asm/riscv/opcodes.hpp](include/LIEF/asm/riscv/opcodes.hpp)
- [include/LIEF/asm/x86/Instruction.hpp](include/LIEF/asm/x86/Instruction.hpp)
- [include/LIEF/asm/x86/opcodes.hpp](include/LIEF/asm/x86/opcodes.hpp)
- [src/asm/asm.cpp](src/asm/asm.cpp)
- [src/dyld-shared-cache/dyldsc.cpp](src/dyld-shared-cache/dyldsc.cpp)
- [tests/assembly/test_arm.py](tests/assembly/test_arm.py)
- [tests/assembly/test_arm64.py](tests/assembly/test_arm64.py)
- [tests/assembly/test_bpf.py](tests/assembly/test_bpf.py)
- [tests/assembly/test_mips.py](tests/assembly/test_mips.py)
- [tests/assembly/test_riscv.py](tests/assembly/test_riscv.py)
- [tests/assembly/test_x86.py](tests/assembly/test_x86.py)
- [tests/dyld-shared-cache/test_dsc_misc.py](tests/dyld-shared-cache/test_dsc_misc.py)
- [tests/pdb/test_pdb_types.py](tests/pdb/test_pdb_types.py)

</details>



This section covers LIEF's extended capabilities for inspecting Apple's **Dyld Shared Cache (DSC)**, extracting **Objective-C metadata**, and utilizing the integrated **disassembler/assembler** engine. These features are part of the LIEF Extended set, providing deep introspection into macOS and iOS system binaries.

## Dyld Shared Cache (DSC)

The Dyld Shared Cache is a combined file containing most of the system frameworks and dynamic libraries (`.dylib`) used by Apple operating systems to improve load performance. LIEF provides a dedicated namespace `LIEF::dsc` to handle these complex structures.

### Architecture and Loading

LIEF supports multiple versions of the DSC format, tracking evolution across various `dyld` releases from `dyld-95.3` to `dyld-1284.13` [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:45-57](). The `DyldSharedCache` class serves as the primary entry point for parsing.

A cache can be loaded from a single file or from a set of split files (subcaches) which are common in modern iOS/macOS versions [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:117-121]().

**DSC Loading and Inspection Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Load iOS Cache'"]
        B["'Find UIKit'"]
        C["'Extract Mapping'"]
    end

    subgraph "Code Entity Space"
        A --> DSC_LOAD["DyldSharedCache::from_path()"]
        DSC_LOAD --> DSC_OBJ["class DyldSharedCache"]
        B --> FIND_LIB["DyldSharedCache::find_lib_from_name()"]
        FIND_LIB --> DYLIB_OBJ["class Dylib"]
        C --> MAP_INFO["DyldSharedCache::mapping_info()"]
        MAP_INFO --> MAP_OBJ["class MappingInfo"]
    end

    DSC_OBJ -- "contains" --> DYLIB_OBJ
    DSC_OBJ -- "defines" --> MAP_OBJ
```
Sources: [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:41-122](), [api/python/src/DyldSharedCache/pyDyldSharedCache.cpp:93-103]()

### Key Components

| Class | Description |
| :--- | :--- |
| `DyldSharedCache` | The main container representing the cache file(s) [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:41](). |
| `Dylib` | Represents an embedded dynamic library within the cache [include/LIEF/DyldSharedCache/Dylib.hpp:20](). |
| `MappingInfo` | Describes memory regions and permissions (Read/Write/Execute) for the cache [include/LIEF/DyldSharedCache/MappingInfo.hpp:21](). |
| `SubCache` | Represents additional files in a multi-file cache setup [include/LIEF/DyldSharedCache/SubCache.hpp:22](). |

### Platform and Architecture Support
LIEF identifies the target platform (e.g., `MACOS`, `IOS`, `VISIONOS`) and architecture (e.g., `ARM64E`, `X86_64H`) directly from the cache headers [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:65-100]().

Sources: [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:41-165](), [api/python/src/DyldSharedCache/pyDyldSharedCache.cpp:58-91]()

## Objective-C Metadata Extraction

LIEF Extended extracts Objective-C metadata from Mach-O binaries, allowing reverse engineers to reconstruct the class hierarchy, methods, and protocols.

### Data Flow for Metadata Extraction
Objective-C metadata is stored in specific sections of a Mach-O binary (e.g., `__objc_classlist`, `__objc_methname`). LIEF parses these structures to provide a high-level API.

1.  **Class Parsing**: Iterates through the class list to extract class names, superclasses, and metaclasses.
2.  **Method Inspection**: Resolves selectors and implementation pointers (IMPs).
3.  **Protocol & Category Mapping**: Links protocols and categories to their respective classes.

### Disassembler Integration
Objective-C analysis often requires disassembling method implementations. LIEF's `Binary::disassemble` API is used to analyze the code at the `method_t::imp` address.

Sources: [src/asm/asm.cpp:131-152](), [include/LIEF/DyldSharedCache/DyldSharedCache.hpp:210-213]()

## Disassembler & Assembler

LIEF Extended integrates a powerful disassembly and assembly engine based on LLVM, supporting architectures including x86, ARM, AArch64, RISC-V, PowerPC, eBPF, and MIPS [src/asm/asm.cpp:20-76]().

### Disassembly Engine
The disassembly process is **lazy**. Calling `disassemble()` returns a `lazy_iterator` that only processes instructions as they are accessed [include/LIEF/asm/Instruction.hpp:41-45]().

**Disassembler Component Interaction**

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["'Disassemble main'"]
        N2["'Check if Branch'"]
        N3["'Get Operands'"]
    end

    subgraph "Code Entity Space"
        N1 --> DIS_FUNC["Binary::disassemble(address)"]
        DIS_FUNC --> INST_IT["class Instruction::Iterator"]
        INST_IT --> INST_OBJ["class Instruction"]
        N2 --> IS_BR["Instruction::is_branch()"]
        N3 --> OPS["x86::Instruction::operands()"]
    end

    INST_OBJ -- "specializes into" --> X86_INST["x86::Instruction"]
    INST_OBJ -- "specializes into" --> A64_INST["aarch64::Instruction"]
```
Sources: [include/LIEF/asm/Instruction.hpp:39-173](), [src/asm/asm.cpp:209-225](), [api/python/src/asm/x86/pyInstruction.cpp:13-57]()

### Instruction Abstraction
The `LIEF::assembly::Instruction` class provides a generic interface for instruction properties:
*   **Attributes**: `mnemonic()`, `address()`, `size()`, and `raw()` bytes [include/LIEF/asm/Instruction.hpp:96-105]().
*   **Classification**: `is_call()`, `is_branch()`, `is_return()`, and `is_memory_access()` [include/LIEF/asm/Instruction.hpp:111-169]().
*   **Target Resolution**: `branch_target()` attempts to evaluate the destination address of branch instructions [include/LIEF/asm/Instruction.hpp:173]().

### Assembler
LIEF also allows assembling strings or `llvm::MCInst` objects back into raw machine code through the `Binary::assemble` interface [src/asm/asm.cpp:154-172]().

### Architecture Specifics: x86 Atomic Operations
For x86/x86-64, LIEF provides specific methods to handle atomic operations, such as checking for the `LOCK` prefix or creating a locked/unlocked version of an instruction [api/python/src/asm/x86/pyInstruction.cpp:32-55]().

Sources: [src/asm/asm.cpp:154-172](), [include/LIEF/asm/Instruction.hpp:39-226](), [api/python/src/asm/x86/pyInstruction.cpp:32-55]()

## Binary Reconstruction Utilities

When modifying Mach-O or PE binaries (often required after Objective-C or DSC extraction), LIEF uses internal stream objects to rebuild structures.

### `vector_iostream`
The `vector_iostream` class is a core utility used for serializing modified metadata back into binary form. It supports:
*   **Endianness Swapping**: Automatically handles cross-architecture builds.
*   **LEB128 Encoding**: Used extensively in DWARF and Mach-O binding info.
*   **Fixups and Relocations**: Records positions that need address adjustment after the final layout is determined.

Sources: [src/asm/asm.cpp:1-176](), [api/python/lief/assembly/__init__.pyi:19-106]()

---

# Page: IDE Plugins

# IDE Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/DWARF/editor/pyStructType.cpp](api/python/src/DWARF/editor/pyStructType.cpp)
- [api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp](api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp)
- [include/LIEF/DWARF/editor/StructType.hpp](include/LIEF/DWARF/editor/StructType.hpp)
- [plugins/binaryninja/.clang-tidy-core.yaml](plugins/binaryninja/.clang-tidy-core.yaml)
- [plugins/binaryninja/CMakeLists.txt](plugins/binaryninja/CMakeLists.txt)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/AnalyzerBase.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/AnalyzerBase.hpp)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/PE/analyzers/LoadConfiguration.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/PE/analyzers/LoadConfiguration.hpp)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/TypeBuilder.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/TypeBuilder.hpp)
- [plugins/binaryninja/analysis/src/AnalyzerBase.cpp](plugins/binaryninja/analysis/src/AnalyzerBase.cpp)
- [plugins/binaryninja/analysis/src/DSC/Analyzer.cpp](plugins/binaryninja/analysis/src/DSC/Analyzer.cpp)
- [plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp](plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidJNI.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/AndroidJNI.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp)
- [plugins/binaryninja/analysis/src/MachO/Analyzer.cpp](plugins/binaryninja/analysis/src/MachO/Analyzer.cpp)
- [plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp](plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp)
- [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp](plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp](plugins/binaryninja/dwarf-export/src/TypeEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/VarEngine.cpp](plugins/binaryninja/dwarf-export/src/VarEngine.cpp)
- [plugins/binaryninja/include/binaryninja/api_compat.hpp](plugins/binaryninja/include/binaryninja/api_compat.hpp)

</details>



LIEF provides integration plugins for industry-standard reverse engineering platforms, specifically **BinaryNinja** and **Ghidra**. These plugins bridge the gap between the static analysis performed by these tools and LIEF's binary manipulation and metadata extraction capabilities.

A primary feature of these plugins is the **DWARF Export** functionality, which leverages LIEF's DWARF Editor API to generate debug information from the analysis results of the IDE. This allows users to export types, functions, and variables discovered during manual or automated reversing into a format that can be consumed by debuggers or other binary analysis tools.

### Plugin Architecture Overview

The plugins are designed to map the internal data models of the IDEs (like BinaryNinja's `BinaryView` or Ghidra's `Program`) into LIEF's `DebugInfo` and `Binary` abstractions.

#### Code-to-System Mapping
The following diagram illustrates how IDE-specific entities are transformed into LIEF DWARF entities via the "Engine" pattern.

```mermaid
graph TD
    subgraph "IDE Space"
        BN_BV["BinaryNinja::BinaryView"]
        BN_FUNC["BinaryNinja::Function"]
        BN_TYPE["BinaryNinja::Type"]
        GH_PROG["ghidra.program.model.listing.Program"]
    end

    subgraph "LIEF Engine Layer"
        TE["dwarf_plugin::TypeEngine"]
        FE["dwarf_plugin::FunctionEngine"]
        VE["dwarf_plugin::VarEngine"]
    end

    subgraph "LIEF DWARF Space"
        DW_ED["LIEF::dwarf::Editor"]
        DW_CU["LIEF::dwarf::editor::CompilationUnit"]
        DW_T["LIEF::dwarf::editor::Type"]
        DW_F["LIEF::dwarf::editor::Function"]
    end

    BN_BV --> DW_ED
    BN_FUNC --> FE
    BN_TYPE --> TE
    GH_PROG --> DW_ED

    TE --> DW_T
    FE --> DW_F
    DW_ED --> DW_CU
    DW_CU --> DW_T
    DW_CU --> DW_F
```
**Sources:** [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:21-60](), [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp:24-52](), [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65-187]()

---

### BinaryNinja Plugin

The BinaryNinja plugin integrates LIEF directly into the `binaryninjaapi`. It features a sophisticated analysis engine and a DWARF exporter that translates BinaryNinja's High-Level IL (HLIL) and type system into DWARF attributes.

*   **Analysis Engine**: Includes specific analyzers for ELF, PE, Mach-O, COFF, and Dyld Shared Cache (DSC). For example, the ELF analyzer handles complex relocations like Android packed relocations [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp:44-188]() and relative relocations [plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp:39-57]().
*   **DWARF Export**: Uses `dwarf_plugin::FunctionEngine` to convert `bn::Function` objects into `LIEF::dwarf::editor::Function`. It handles address ranges, return types, and parameter locations, including register assignments [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-91]().
*   **Type Mapping**: The `dwarf_plugin::TypeEngine` maps BinaryNinja's type classes (e.g., `IntegerTypeClass`, `StructureTypeClass`, `EnumerationTypeClass`) to DWARF base types and structures [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:74-200]().
*   **Variable Tracking**: `dwarf_plugin::VarEngine` extracts data variables and maps them to DWARF global or static variables [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31-68]().

For details, see [BinaryNinja Plugin](#10.1).

**Sources:** [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-195](), [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65-187](), [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31-68](), [plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp:79-111]()

---

### Ghidra Plugin

The Ghidra plugin provides LIEF capabilities to the Java-based Ghidra environment. It utilizes a JNI (Java Native Interface) bridge to allow Ghidra scripts and extensions to call into the C++ LIEF library.

*   **JNI Bridge**: Java classes mirror the C++ LIEF classes, providing a native interface for DWARF creation and binary inspection.
*   **DWARF Export**: Similar to the BinaryNinja implementation, it allows exporting Ghidra's program analysis into a DWARF file, leveraging the `LIEF::dwarf::Editor` core.
*   **Analysis Integration**: Facilitates using LIEF's advanced format parsing (like Objective-C metadata or Dyld Shared Cache) within Ghidra's analysis pipeline.

For details, see [Ghidra Plugin](#10.2).

---

### Shared DWARF Editor Core

Both plugins rely on the `LIEF::dwarf::editor` components to perform the actual DWARF generation. This core component abstracts the complexities of the DWARF format.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Type Creation** | APIs for creating base types, structs, and enums | `LIEF::dwarf::editor::Type` [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65]() |
| **Function Definition** | APIs for defining subprograms and lexical blocks | `LIEF::dwarf::editor::Function` [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45]() |
| **Variable Definition** | APIs for defining stack and global variables | `LIEF::dwarf::editor::Variable` [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31]() |
| **Compilation Unit** | Represents a source file/unit in DWARF | `LIEF::dwarf::editor::CompilationUnit` [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:32]() |

#### DWARF Editor Integration Flow
This diagram shows the cross-language availability of the Editor API used by the plugins.

```mermaid
graph LR
    subgraph "C++ Core"
        CPP_ED["LIEF::dwarf::Editor"]
        CPP_CU["LIEF::dwarf::editor::CompilationUnit"]
    end

    subgraph "Python Binding"
        PY_ED["lief.dwarf.Editor"]
    end

    subgraph "Rust Binding"
        RS_ED["lief::dwarf::Editor"]
    end

    subgraph "Java (Ghidra) Binding"
        JV_ED["lief.dwarf.Editor"]
    end

    CPP_ED -- "nanobind" --> PY_ED
    CPP_ED -- "cxx/ffi" --> RS_ED
    CPP_ED -- "JNI" --> JV_ED
```
**Sources:** [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:21-60](), [plugins/binaryninja/CMakeLists.txt:39-46]()

---

# Page: BinaryNinja Plugin

# BinaryNinja Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/DWARF/editor/pyStructType.cpp](api/python/src/DWARF/editor/pyStructType.cpp)
- [api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp](api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp)
- [include/LIEF/DWARF/editor/StructType.hpp](include/LIEF/DWARF/editor/StructType.hpp)
- [plugins/binaryninja/.clang-tidy-core.yaml](plugins/binaryninja/.clang-tidy-core.yaml)
- [plugins/binaryninja/CMakeLists.txt](plugins/binaryninja/CMakeLists.txt)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/AnalyzerBase.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/AnalyzerBase.hpp)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/PE/analyzers/LoadConfiguration.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/PE/analyzers/LoadConfiguration.hpp)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/TypeBuilder.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/TypeBuilder.hpp)
- [plugins/binaryninja/analysis/src/AnalyzerBase.cpp](plugins/binaryninja/analysis/src/AnalyzerBase.cpp)
- [plugins/binaryninja/analysis/src/DSC/Analyzer.cpp](plugins/binaryninja/analysis/src/DSC/Analyzer.cpp)
- [plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp](plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidJNI.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/AndroidJNI.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp)
- [plugins/binaryninja/analysis/src/MachO/Analyzer.cpp](plugins/binaryninja/analysis/src/MachO/Analyzer.cpp)
- [plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp](plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp)
- [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp](plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp](plugins/binaryninja/dwarf-export/src/TypeEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/VarEngine.cpp](plugins/binaryninja/dwarf-export/src/VarEngine.cpp)
- [plugins/binaryninja/include/binaryninja/api_compat.hpp](plugins/binaryninja/include/binaryninja/api_compat.hpp)

</details>



The LIEF BinaryNinja plugin provides an integration layer that allows BinaryNinja to leverage LIEF's advanced parsing and modification capabilities. This includes specialized analysis for complex formats like the Dyld Shared Cache (DSC) and a robust DWARF export engine that converts BinaryNinja's internal analysis (types, functions, and variables) into DWARF debug information using LIEF's DWARF Editor.

## Architecture Overview

The plugin architecture is divided into two primary functional areas:
1.  **Analysis Engines**: Specialized parsers for ELF, PE, Mach-O, COFF, and DSC that augment BinaryNinja's native analysis.
2.  **DWARF Export Engine**: A suite of "Engines" that traverse the BinaryNinja `BinaryView` and map entities to LIEF DWARF objects.

### Data Flow: BinaryNinja to DWARF Export

The following diagram illustrates how BinaryNinja analysis data flows through the DWARF export components into LIEF's DWARF Editor.

**BinaryNinja to DWARF Export Mapping**
```mermaid
graph TD
    subgraph "BinaryNinja_Space"
        BV["bn::BinaryView"]
        BN_Func["bn::Function"]
        BN_Type["bn::Type"]
        BN_Var["bn::DataVariable"]
    end

    subgraph "Plugin_Export_Engines"
        FE["dwarf_plugin::FunctionEngine"]
        TE["dwarf_plugin::TypeEngine"]
        VE["dwarf_plugin::VarEngine"]
    end

    subgraph "LIEF_DWARF_Space"
        CU["LIEF::dwarf::editor::CompilationUnit"]
        DW_Func["LIEF::dwarf::editor::Function"]
        DW_Type["LIEF::dwarf::editor::Type"]
        DW_Var["LIEF::dwarf::editor::Variable"]
    end

    BV --> FE
    BV --> TE
    BV --> VE

    BN_Func -- "add_function()" --> FE
    BN_Type -- "add_type()" --> TE
    BN_Var -- "add_variable()" --> VE

    FE -- "create_function()" --> CU
    TE -- "create_base_type() / create_structure()" --> CU
    VE -- "create_variable()" --> CU

    CU --> DW_Func
    CU --> DW_Type
    CU --> DW_Var
```
**Sources:**
*   [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:21-60]()
*   [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp:24-52]()
*   [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-49]()
*   [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31-55]()

---

## DWARF Export Functionality

The DWARF export system is responsible for translating BinaryNinja's internal representation of a binary into DWARF debug structures. It is orchestrated by three main classes.

### TypeEngine
The `TypeEngine` maps BinaryNinja `Type` objects to LIEF DWARF `Type` objects. It maintains a `type_map_t` to ensure uniqueness based on the type's string representation `[plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:26-27]()`.

*   **Supported Classes**: It handles `VoidTypeClass`, `BoolTypeClass`, `IntegerTypeClass`, `FloatTypeClass`, `PointerTypeClass`, `StructureTypeClass`, and `EnumerationTypeClass` `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:74-192]()`.
*   **Structure Handling**: It distinguishes between `ClassStructureType`, `UnionStructureType`, and `StructStructureType` using `bn_struct->GetStructureType()` and maps them to `LIEF::dwarf::editor::StructType::TYPE` `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:146-164]()`.
*   **Bitfield Support**: Integration with BinaryNinja 5.2+ allows for bitfield offset and width mapping, checked via `BN_BITFIELD_SUPPORT` `[plugins/binaryninja/include/binaryninja/api_compat.hpp:9-14]()`.

### FunctionEngine
The `FunctionEngine` processes BinaryNinja `Function` objects to create DWARF subprograms.

*   **Address Ranges**: It supports both contiguous and non-contiguous function ranges using `func.GetAddressRanges()` `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:52-64]()`.
*   **Parameters & Registers**: It extracts function parameters and attempts to map their storage to DWARF register assignments using `api_compat::get_parameter_register` `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:77-91]()`.
*   **Lexical Blocks**: The engine iterates through `BasicBlocks` to create DWARF lexical blocks, including support for instruction-level comments mapped as nested blocks `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:112-152]()`.

### VarEngine
The `VarEngine` handles global and static data variables.
*   **Symbol Resolution**: It attempts to resolve variable names and visibility (external vs. local) by querying `bv_.GetSymbolByAddress(var.address)` `[plugins/binaryninja/dwarf-export/src/VarEngine.cpp:39-50]()`.
*   **Type Linking**: It relies on the `TypeEngine` to provide the DWARF type for each variable `[plugins/binaryninja/dwarf-export/src/VarEngine.cpp:55]()`.

**Sources:**
*   [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65-187]()
*   [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-108]()
*   [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31-68]()

---

## Analysis & Type Building

The plugin includes format-specific analyzers (ELF, PE, Mach-O, DSC) that interact with a `TypeBuilder` to inject structures into the BinaryNinja `BinaryView`.

### ELF Analysis Subsystem
The ELF analyzer provides logic for processing relocations and Android-specific packed relocations.

*   **Relocation Processing**: `Relocations::run` iterates through `elf_.relocations()` and applies them to the `BinaryView` using `apply_relocation` `[plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp:34-58]()`.
*   **Android Packed Relocations**: The `AndroidPackedRelocations` class implements parsing for `APS2` magic formats, defining LEB128 types in the `BinaryView` to represent the packed stream `[plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp:44-64]()`.
*   **Address Translation**: `AnalyzerBase::translate_addr` handles the mapping between the ELF file's image base and the `BinaryView` image base `[plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp:65-77]()`.

**ELF Relocation Data Flow**
```mermaid
graph LR
    subgraph "LIEF_ELF_Subsystem"
        R["LIEF::ELF::Relocation"]
        DE["LIEF::ELF::DynamicEntry"]
    end

    subgraph "ELF_Analyzers"
        REL["analyzers::Relocations"]
        PREL["analyzers::AndroidPackedRelocations"]
    end

    subgraph "BinaryNinja_API"
        BV_W["bv_.Write()"]
        BV_T["bv_.DefineDataVariable()"]
    end

    R --> REL
    DE -- "ANDROID_REL/RELA" --> PREL
    REL -- "apply_relocation()" --> BV_W
    PREL -- "define_type_at()" --> BV_T
```

**Sources:**
*   [plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp:34-58]()
*   [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp:44-188]()
*   [plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp:79-111]()

---

## Implementation Details

### API Compatibility Layer
The plugin uses a compatibility header `api_compat.hpp` to abstract differences between BinaryNinja API versions, specifically regarding `bn::Ref<bn::Type>` and `bn::Confidence` wrappers, and the shift to `ValueLocation` in version 5.4.

| Function | Purpose |
| :--- | :--- |
| `get_type()` | Unwraps `bn::Ref` or `bn::Confidence` to a raw `bn::Type` reference `[plugins/binaryninja/include/binaryninja/api_compat.hpp:34-40]()`. |
| `get_parameter_register()` | Extracts register storage from `FunctionParameter`, handling `BN_VALUE_LOCATION_SUPPORT` `[plugins/binaryninja/include/binaryninja/api_compat.hpp:50-71]()`. |

### Analyzer Base Operations
The `analysis_plugin::AnalyzerBase` provides helper methods to define data types at specific addresses within the `BinaryView`.

*   **Type Definition**: `define_type_at` allows defining a type with an optional symbol name, optionally forcing the undefinition of existing variables `[plugins/binaryninja/analysis/src/AnalyzerBase.cpp:27-47]()`.
*   **Array Definition**: `define_array_at` creates `Type::ArrayType` instances in the `BinaryView` `[plugins/binaryninja/analysis/src/AnalyzerBase.cpp:100-126]()`.

**Sources:**
*   [plugins/binaryninja/include/binaryninja/api_compat.hpp:31-74]()
*   [plugins/binaryninja/analysis/src/AnalyzerBase.cpp:27-142]()
*   [plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp:113-175]()

---

# Page: Ghidra Plugin

# Ghidra Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/DWARF/editor/pyEnumType.cpp](api/python/src/DWARF/editor/pyEnumType.cpp)
- [api/python/src/DWARF/editor/pyStructType.cpp](api/python/src/DWARF/editor/pyStructType.cpp)
- [api/python/src/DWARF/types/pyEnum.cpp](api/python/src/DWARF/types/pyEnum.cpp)
- [api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp](api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp)
- [api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp](api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp)
- [api/rust/include/LIEF/rust/DWARF/types/Enum.hpp](api/rust/include/LIEF/rust/DWARF/types/Enum.hpp)
- [include/LIEF/DWARF/editor/EnumType.hpp](include/LIEF/DWARF/editor/EnumType.hpp)
- [include/LIEF/DWARF/editor/StructType.hpp](include/LIEF/DWARF/editor/StructType.hpp)
- [include/LIEF/DWARF/types/Enum.hpp](include/LIEF/DWARF/types/Enum.hpp)
- [plugins/binaryninja/.clang-tidy-core.yaml](plugins/binaryninja/.clang-tidy-core.yaml)
- [plugins/binaryninja/CMakeLists.txt](plugins/binaryninja/CMakeLists.txt)
- [plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp](plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp)
- [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp](plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp](plugins/binaryninja/dwarf-export/src/TypeEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/VarEngine.cpp](plugins/binaryninja/dwarf-export/src/VarEngine.cpp)
- [plugins/binaryninja/include/binaryninja/api_compat.hpp](plugins/binaryninja/include/binaryninja/api_compat.hpp)
- [src/DWARF/dwarf.cpp](src/DWARF/dwarf.cpp)
- [tests/dex/test_dex.py](tests/dex/test_dex.py)
- [tests/dwarf/test_binaryninja.py](tests/dwarf/test_binaryninja.py)
- [tests/dwarf/test_types.py](tests/dwarf/test_types.py)
- [tests/elf/test_747.py](tests/elf/test_747.py)
- [tests/elf/test_760.py](tests/elf/test_760.py)

</details>



The LIEF Ghidra plugin provides a bridge between Ghidra's Java-based analysis environment and LIEF's C++ binary manipulation capabilities. Its primary role is to enable advanced binary export functionalities—specifically DWARF debug information generation—and to provide a scriptable interface for LIEF's object model within Ghidra.

## Architecture & JNI Bridge

The plugin follows a tiered architecture where Java classes mirror the C++ LIEF structure. Communication between the JVM and the LIEF native library is handled via a JNI (Java Native Interface) bridge.

### Data Flow and Interop
1.  **Java Layer**: Provides the user-facing API and Ghidra integration points.
2.  **JNI Layer**: Native C++ functions that unpack Java objects and call the corresponding LIEF C++ methods.
3.  **LIEF Core**: The underlying C++ engine performing the heavy lifting (e.g., DWARF editing, PE/ELF/Mach-O parsing).

The following diagram illustrates the relationship between the Ghidra environment and the LIEF native components:

**LIEF-Ghidra Bridge Architecture**
```mermaid
graph TD
    subgraph "Ghidra (Java Space)"
        A["Ghidra Script/UI"] --> B["lief.dwarf.Editor"]
        B --> C["lief.Base (Native Pointer)"]
        D["lief.ghidra.core.FSRLHelper"] --> E["lief.elf.Binary"]
    end

    subgraph "JNI Bridge (C++ Space)"
        F["Java_lief_dwarf_Editor_create"]
        G["Java_lief_dwarf_Editor_write"]
    end

    subgraph "LIEF Core (C++ Space)"
        H["LIEF::dwarf::Editor"]
        I["LIEF::dwarf::details::Editor"]
    end

    B -- "JNI Call" --> F
    F -- "Wraps" --> H
    H -- "Pimpl" --> I
    G -- "Invokes" --> H
```
Sources: `[src/DWARF/dwarf.cpp:88-88]()`, `[src/DWARF/dwarf.cpp:244-246]()` (Note: Java source pointers referenced in existing content remain conceptually valid for the plugin structure).

## DWARF Export System

The DWARF export system allows Ghidra users to take the results of manual or automated analysis (types, function signatures, variables) and embed them into a DWARF debug information file. This is facilitated by the `LIEF::dwarf::editor` namespace and its associated engines.

### Key Components
*   **`TypeEngine`**: Responsible for mapping Ghidra/BinaryNinja types to DWARF editor types. It handles `BaseType`, `PointerType`, `StructType`, and `EnumType` `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65-74]()`.
*   **`FunctionEngine`**: Manages the conversion of functions, including their address ranges, return types, and parameters `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-55]()`.
*   **`VarEngine`**: Handles data variables and their associated memory addresses and types `[plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31-35]()`.
*   **`CompilationUnit`**: Represents a source file context within the DWARF information. It serves as the container for created functions and types `[plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:32-35]()`.

### DWARF Generation Pipeline
The export process typically involves:
1.  Initializing a `CompilationUnit` via the `Editor` `[src/DWARF/dwarf.cpp:28-36]()`.
2.  Mapping analysis types to LIEF DWARF editor types using the `TypeEngine` `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:72-100]()`.
3.  Adding functions and their lexical blocks (representing basic blocks or instruction ranges) via the `FunctionEngine` `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:112-120]()`.
4.  Assigning locations (registers or stack offsets) to parameters and variables `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:84-91]()`, `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:100-105]()`.
5.  Writing the resulting DWARF data back into the binary or a separate file.

Sources: `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65-130]()`, `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-92]()`, `[src/DWARF/dwarf.cpp:17-36]()`

## Mirror and Iterator Patterns

To maintain parity between the Java/Python/Rust and C++ APIs, LIEF uses a **Mirror Pattern**. Every major LIEF C++ class has a corresponding representation in the target language.

### Memory Management
The native pointers are managed through opaque implementation classes (Pimpl pattern). For example, `LIEF::dwarf::Variable` holds a `std::unique_ptr<details::Variable> impl_` `[src/DWARF/dwarf.cpp:115-116]()`.

### Iterator Support
For collections, LIEF implements custom iterator classes that wrap internal pointers, such as `Variable::Iterator` `[src/DWARF/dwarf.cpp:164-180]()`. These iterators support standard increment/decrement operations and provide access to the underlying objects via `operator*` and `operator->` `[src/DWARF/dwarf.cpp:186-200]()`.

**Entity Mapping: Analysis Environment to LIEF C++**
| Analysis Entity | LIEF C++ Editor Entity | Role |
| :--- | :--- | :--- |
| `BinaryView / Program` | `LIEF::dwarf::editor::CompilationUnit` | Main DWARF container `[plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:57-57]()` |
| `Structure` | `LIEF::dwarf::editor::StructType` | DWARF Struct/Class representation `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:144-150]()` |
| `Function` | `LIEF::dwarf::editor::Function` | DWARF Function representation `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:49-50]()` |
| `DataVariable` | `LIEF::dwarf::editor::Variable` | DWARF Global/Static variable `[plugins/binaryninja/dwarf-export/src/VarEngine.cpp:52-54]()` |

Sources: `[src/DWARF/dwarf.cpp:73-92]()`, `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:133-164]()`, `[plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-50]()`

## Ghidra Script Integration

The plugin allows Ghidra scripts to leverage LIEF's extended features, such as DWARF editing, which are not natively available in Ghidra's core API.

### Type Resolution and Mapping
The plugin must bridge Ghidra's type system (e.g., `IntegerType`, `PointerType`) to DWARF tags. LIEF's `TypeEngine` handles this by mapping widths and sign properties to DWARF `BaseType` encodings like `SIGNED`, `UNSIGNED`, or `BOOLEAN` `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:82-101]()`.

### Handling Complex Structures
For nested types, the plugin recursively resolves child types. For instance, a `PointerType` triggers a call to `add_type` for the child type before creating the DWARF `pointer_to` relationship `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:122-130]()`. Similarly, `StructType` members are added by iterating through the analysis tool's structure definition and mapping offsets and types to `LIEF::dwarf::editor::StructMember` `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:183-186]()`.

Sources: `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:82-130]()`, `[plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:133-189]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [api/python/CMakeLists.txt](api/python/CMakeLists.txt)
- [api/python/src/DWARF/editor/pyEnumType.cpp](api/python/src/DWARF/editor/pyEnumType.cpp)
- [api/python/src/DWARF/types/pyEnum.cpp](api/python/src/DWARF/types/pyEnum.cpp)
- [api/python/src/ELF/objects/pyBuilder.cpp](api/python/src/ELF/objects/pyBuilder.cpp)
- [api/python/src/MachO/objects/pyBinary.cpp](api/python/src/MachO/objects/pyBinary.cpp)
- [api/python/src/pyErr.cpp](api/python/src/pyErr.cpp)
- [api/rust/crates/Cargo.lock](api/rust/crates/Cargo.lock)
- [api/rust/crates/Cargo.toml](api/rust/crates/Cargo.toml)
- [api/rust/crates/lief/src/error.rs](api/rust/crates/lief/src/error.rs)
- [api/rust/crates/lief/src/lib.rs](api/rust/crates/lief/src/lib.rs)
- [api/rust/examples/Cargo.lock](api/rust/examples/Cargo.lock)
- [api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp](api/rust/include/LIEF/rust/DWARF/editor/EnumType.hpp)
- [api/rust/include/LIEF/rust/DWARF/types/Enum.hpp](api/rust/include/LIEF/rust/DWARF/types/Enum.hpp)
- [cmake/LIEFDependencies.cmake](cmake/LIEFDependencies.cmake)
- [cmake/LIEFOptions.cmake](cmake/LIEFOptions.cmake)
- [doc/code/rust/Cargo.lock](doc/code/rust/Cargo.lock)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [include/LIEF/Abstract/Binary.hpp](include/LIEF/Abstract/Binary.hpp)
- [include/LIEF/DWARF/editor/EnumType.hpp](include/LIEF/DWARF/editor/EnumType.hpp)
- [include/LIEF/DWARF/types/Enum.hpp](include/LIEF/DWARF/types/Enum.hpp)
- [include/LIEF/ELF/Binary.hpp](include/LIEF/ELF/Binary.hpp)
- [include/LIEF/ELF/Builder.hpp](include/LIEF/ELF/Builder.hpp)
- [include/LIEF/ELF/Parser.hpp](include/LIEF/ELF/Parser.hpp)
- [include/LIEF/MachO/Binary.hpp](include/LIEF/MachO/Binary.hpp)
- [include/LIEF/MachO/DyldInfo.hpp](include/LIEF/MachO/DyldInfo.hpp)
- [include/LIEF/PE/Binary.hpp](include/LIEF/PE/Binary.hpp)
- [include/LIEF/PE/Builder.hpp](include/LIEF/PE/Builder.hpp)
- [include/LIEF/PE/Parser.hpp](include/LIEF/PE/Parser.hpp)
- [include/LIEF/config.h.in](include/LIEF/config.h.in)
- [include/LIEF/errors.hpp](include/LIEF/errors.hpp)
- [src/Abstract/Binary.cpp](src/Abstract/Binary.cpp)
- [src/DWARF/dwarf.cpp](src/DWARF/dwarf.cpp)
- [src/ELF/Binary.cpp](src/ELF/Binary.cpp)
- [src/ELF/Binary.tcc](src/ELF/Binary.tcc)
- [src/ELF/Builder.cpp](src/ELF/Builder.cpp)
- [src/ELF/Builder.tcc](src/ELF/Builder.tcc)
- [src/ELF/ExeLayout.hpp](src/ELF/ExeLayout.hpp)
- [src/ELF/Parser.cpp](src/ELF/Parser.cpp)
- [src/ELF/Parser.tcc](src/ELF/Parser.tcc)
- [src/MachO/Binary.cpp](src/MachO/Binary.cpp)
- [src/MachO/BinaryParser.tcc](src/MachO/BinaryParser.tcc)
- [src/MachO/CMakeLists.txt](src/MachO/CMakeLists.txt)
- [src/MachO/DyldInfo.cpp](src/MachO/DyldInfo.cpp)
- [src/MachO/dyld_opcodes.hpp](src/MachO/dyld_opcodes.hpp)
- [src/PE/Binary.cpp](src/PE/Binary.cpp)
- [src/PE/Builder.cpp](src/PE/Builder.cpp)
- [src/PE/Builder.tcc](src/PE/Builder.tcc)
- [src/PE/Parser.cpp](src/PE/Parser.cpp)
- [src/PE/Parser.tcc](src/PE/Parser.tcc)
- [src/PE/signature/SignatureParser.cpp](src/PE/signature/SignatureParser.cpp)
- [src/errors.cpp](src/errors.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/dex/test_dex.py](tests/dex/test_dex.py)
- [tests/dwarf/test_binaryninja.py](tests/dwarf/test_binaryninja.py)
- [tests/dwarf/test_types.py](tests/dwarf/test_types.py)
- [tests/elf/test_747.py](tests/elf/test_747.py)
- [tests/elf/test_760.py](tests/elf/test_760.py)
- [tests/elf/test_builder.py](tests/elf/test_builder.py)
- [tests/elf/test_dynamic.py](tests/elf/test_dynamic.py)
- [tests/elf/test_parser.py](tests/elf/test_parser.py)
- [tests/macho/test_generic.py](tests/macho/test_generic.py)
- [tests/macho/test_issues.py](tests/macho/test_issues.py)
- [tests/pe/test_parser.py](tests/pe/test_parser.py)
- [tools/Cargo.lock](tools/Cargo.lock)
- [tools/Cargo.toml](tools/Cargo.toml)

</details>



This glossary defines codebase-specific terms, domain concepts, and technical jargon used throughout the LIEF project. It serves as a reference for onboarding engineers to understand the mapping between binary format specifications and LIEF's internal implementation.

## Core Concepts

### Abstract Binary
LIEF provides a common interface to manipulate binaries regardless of their format (ELF, PE, Mach-O). This abstraction allows developers to write format-agnostic tools for tasks like listing sections or searching for symbols.
*   **Implementation**: `LIEF::Binary` is the base class for all format-specific binary classes [[include/LIEF/Abstract/Binary.hpp:59-60]]().
*   **Key Functions**: `get_abstract_sections()`, `get_abstract_symbols()`, `get_abstract_exported_functions()` [[src/ELF/Binary.cpp:89-108]](), [[src/MachO/Binary.cpp:85-93]]().

### BinaryStream
An abstraction layer for reading data from various sources (files, memory buffers, vectors) without worrying about the underlying storage.
*   **Classes**: `VectorStream`, `SpanStream`, `MemoryStream`, `DumpStream` [[src/PE/Parser.cpp:22-26]]().
*   **Usage**: Used by parsers to navigate binary structures using `read<T>()` and `peek<T>()` [[src/PE/Parser.cpp:83-88]](), [[src/MachO/BinaryParser.tcc:220-224]]().

### Builder
The component responsible for taking an in-memory `Binary` object (potentially modified) and reconstructing a valid binary file.
*   **ELF**: `LIEF::ELF::Builder` handles layouting, note relocation, and writing [[src/ELF/Builder.tcc:58-130]]().
*   **PE**: `LIEF::PE::Builder` manages section alignment, import/export table reconstruction, and data directory updates [[src/PE/Binary.cpp:88-91]]().
*   **Mach-O**: `LIEF::MachO::Builder` handles command layout and `__LINKEDIT` segment shifting [[include/LIEF/MachO/Binary.hpp:30]](), [[include/LIEF/MachO/Binary.hpp:98]]().

**Sources**: [[include/LIEF/Abstract/Binary.hpp:59-60]](), [[src/ELF/Binary.cpp:89-108]](), [[src/PE/Parser.cpp:22-26]](), [[src/ELF/Builder.tcc:58-130]](), [[src/PE/Binary.cpp:88-91]]().

---

## Domain-Specific Jargon

### RVA (Relative Virtual Address)
Common in PE binaries, an RVA is an offset relative to the base address where the image is loaded into memory.
*   **Code Pointer**: `LIEF::PE::Binary::rva_to_offset` converts an RVA to a file offset by iterating through sections [[src/PE/Binary.cpp:192-221]]().

### VA (Virtual Address)
The absolute address of an entity once the binary is loaded in memory. `VA = ImageBase + RVA`.
*   **Code Pointer**: `LIEF::PE::Binary::offset_to_virtual_address` [[src/PE/Binary.cpp:178-182]]().

### Load Command
Specific to Mach-O, these commands describe how the file should be mapped into memory and identify the location of various tables (symbols, fixups, etc.).
*   **Code Pointer**: `LIEF::MachO::LoadCommand` [[include/LIEF/MachO/Binary.hpp:32]]().
*   **Iteration**: `it_commands` provides access to these structures [[include/LIEF/MachO/Binary.hpp:120]]().

### Dynamic Table
A table in ELF (`.dynamic` section) or Mach-O that contains information for the dynamic linker (dependencies, relocation table pointers).
*   **Code Pointer**: `LIEF::ELF::Parser::parse_dyn_table` handles the `PT_DYNAMIC` segment [[src/ELF/Parser.tcc:189-202]]().

**Sources**: [[src/PE/Binary.cpp:178-221]](), [[include/LIEF/MachO/Binary.hpp:32-120]](), [[src/ELF/Parser.tcc:189-202]]().

---

## Architectural Mapping

The following diagrams illustrate the relationship between Natural Language concepts used in reverse engineering and the corresponding Code Entities in LIEF.

### Parsing Flow: From File to Object
This diagram maps the process of transforming a raw file into a structured `Binary` object.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Binary File on Disk"]
        FmtDet["Format Detection (ELF/PE/MachO)"]
        Struct["Internal Structures"]
    end

    subgraph "Code Entity Space"
        VStream["LIEF::VectorStream"]
        AbstractParser["LIEF::Parser::parse()"]
        SpecificParser["LIEF::PE::Parser::init() / LIEF::ELF::Parser::parse()"]
        BinaryObj["LIEF::Binary (Abstract Base)"]
        FormatBinary["LIEF::PE::Binary / LIEF::ELF::Binary / LIEF::MachO::Binary"]
    end

    Input --> VStream
    FmtDet --> AbstractParser
    VStream --> SpecificParser
    AbstractParser --> SpecificParser
    SpecificParser --> FormatBinary
    FormatBinary -- "Inherits" --> BinaryObj
```
**Sources**: [[src/PE/Parser.cpp:67-97]](), [[include/LIEF/Abstract/Binary.hpp:59-60]](), [[src/ELF/Binary.cpp:75-77]](), [[src/MachO/Binary.cpp:82-83]]().

### Modification & Reconstruction Flow
This diagram maps the "Parse-Modify-Build" lifecycle.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Mod["Change Symbol Name / Add Section"]
        Recon["Reconstruct Binary"]
        Output["New Executable"]
    end

    subgraph "Code Entity Space"
        BinaryAPI["LIEF::Binary::add_section() / LIEF::ELF::Binary::add()"]
        BuilderObj["LIEF::PE::Builder / LIEF::ELF::Builder"]
        BuildMethod["Builder::build()"]
        WriteMethod["Builder::write()"]
    end

    Mod --> BinaryAPI
    BinaryAPI --> BuilderObj
    Recon --> BuildMethod
    BuildMethod --> WriteMethod
    WriteMethod --> Output
```
**Sources**: [[src/PE/Binary.cpp:88-102]](), [[src/ELF/Builder.tcc:58-130]](), [[src/ELF/Binary.cpp:129-146]]().

---

## Terms & Abbreviations Table

| Term | Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **ASLR** | General | Address Space Layout Randomization. Affects how `slide` is used in address conversion. | [[src/PE/Binary.cpp:178-182]]() |
| **Chained Fixups** | Mach-O | A modern way to handle bindings/relocations in Apple binaries via `LC_DYLD_CHAINED_FIXUPS`. | [[src/MachO/BinaryParser.tcc:157-166]](), [[src/MachO/Binary.cpp:36]]() |
| **DataHandler** | ELF | Internal component managing raw data nodes during ELF modification. | [[src/ELF/Binary.cpp:51]](), [[src/ELF/Binary.cpp:214]]() |
| **GnuHash** | ELF | A GNU-specific hash table used for fast symbol lookup. | [[src/ELF/Binary.cpp:37]](), [[src/ELF/Parser.tcc:121-137]]() |
| **IAT** | PE | Import Address Table. Contains addresses of imported functions. | [[src/PE/Binary.cpp:35]]() |
| **Interpreter** | ELF | The path to the dynamic linker (e.g., `/lib64/ld-linux-x86-64.so.2`) found in `PT_INTERP`. | [[src/ELF/Builder.tcc:139-162]]() |
| **Rich Header** | PE | An undocumented header inserted by MSVC containing build tool telemetry, XORed with a key. | [[src/PE/Parser.cpp:121-198]]() |
| **TLS** | PE/ELF | Thread Local Storage. Data specific to each thread, managed via `DataDirectory` in PE. | [[src/PE/Binary.cpp:104-176]]() |
| **Nanobind** | Python | The library used to create Python bindings for LIEF. | [[api/python/CMakeLists.txt:16-32]]() |

**Sources**: [[src/PE/Parser.cpp:121-198]](), [[src/ELF/Parser.tcc:121-137]](), [[src/PE/Binary.cpp:104-176]](), [[src/ELF/Builder.tcc:139-162]](), [[api/python/CMakeLists.txt:59-66]]().
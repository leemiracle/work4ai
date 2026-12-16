<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 6 Language Bindings · fetched 2026-11-16 -->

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


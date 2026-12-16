<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 11 Glossary · fetched 2026-11-16 -->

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
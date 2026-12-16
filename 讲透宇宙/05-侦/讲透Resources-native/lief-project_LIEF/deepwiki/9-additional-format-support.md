<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 9 Additional Format Support · fetched 2026-11-16 -->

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


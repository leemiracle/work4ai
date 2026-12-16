<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 2 Binary Loading and Program Database · fetched 2026-11-16 -->

# Binary Loading and Program Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-cli/Console.cpp](src/boomerang-cli/Console.cpp)
- [src/boomerang-cli/Console.h](src/boomerang-cli/Console.h)
- [src/boomerang/db/Prog.cpp](src/boomerang/db/Prog.cpp)
- [src/boomerang/db/Prog.h](src/boomerang/db/Prog.h)
- [src/boomerang/db/binary/BinaryImage.cpp](src/boomerang/db/binary/BinaryImage.cpp)
- [src/boomerang/db/binary/BinaryImage.h](src/boomerang/db/binary/BinaryImage.h)
- [src/boomerang/db/binary/BinarySection.cpp](src/boomerang/db/binary/BinarySection.cpp)
- [src/boomerang/db/binary/BinarySection.h](src/boomerang/db/binary/BinarySection.h)
- [src/boomerang/passes/early/GlobalConstReplacePass.cpp](src/boomerang/passes/early/GlobalConstReplacePass.cpp)
- [src/boomerang/util/IntervalMap.h](src/boomerang/util/IntervalMap.h)
- [src/boomerang/util/IntervalSet.h](src/boomerang/util/IntervalSet.h)
- [tests/unit-tests/boomerang/db/ProgTest.cpp](tests/unit-tests/boomerang/db/ProgTest.cpp)
- [tests/unit-tests/boomerang/db/ProgTest.h](tests/unit-tests/boomerang/db/ProgTest.h)
- [tests/unit-tests/boomerang/db/binary/BinaryImageTest.cpp](tests/unit-tests/boomerang/db/binary/BinaryImageTest.cpp)
- [tests/unit-tests/boomerang/db/binary/BinarySectionTest.cpp](tests/unit-tests/boomerang/db/binary/BinarySectionTest.cpp)
- [tests/unit-tests/boomerang/db/binary/BinarySectionTest.h](tests/unit-tests/boomerang/db/binary/BinarySectionTest.h)

</details>



## Purpose and Scope

This page provides a high-level overview of how Boomerang converts an on-disk binary executable file into a structured, in-memory program database (`Prog`). The binary loading and database construction phase bridges raw file formats (such as ELF, PE, and Mach-O) with the intermediate representation and analysis engine. 

For detailed technical descriptions, implementation specifics, and contract definitions, refer to the child pages:
- Binary Loader Plugins ([Binary Loader Plugins](#2.1))
- Binary Image, Sections and Symbols ([Binary Image, Sections and Symbols](#2.2))
- Prog, Modules, Procedures and Globals ([Prog, Modules, Procedures and Globals](#2.3))
- Signatures and Symbol Providers ([Signatures and Symbol Providers](#2.4))

```mermaid
title "Binary Loading Pipeline to Code Entities"
graph TD
    File["Binary File on Disk"] -->|loaded by| Proj["Project"]
    Proj -->|invokes| Loader["IFileLoader Implementation"]
    Loader -->|supplies sections & symbols| Img["BinaryImage"]
    Img -->|populates| DB["Prog"]
    DB -->|creates root module| Mod["Module"]
    DB -->|discovers entry points| Proc["UserProc"]
```
Sources: `src/boomerang/core/Project.h`, `src/boomerang/db/Prog.cpp:53-62`, `src/boomerang/db/binary/BinaryImage.h`

---

## 2.1 Binary Loader Plugins

Binary file formats are handled via plugins implementing the `IFileLoader` contract. These loaders parse container formats—including ELF, PE/Win32, Mach-O, DOS EXE, DOS4GW, and ST20—extracting section layouts, relocation tables, and raw symbol information into a unified data structures.

For deep technical details on loader contracts, specific format quirks, and loader test suites, see [Binary Loader Plugins](#2.1).

Sources: `src/boomerang/db/Prog.cpp:16-21`, `tests/unit-tests/boomerang/db/ProgTest.cpp:38-54`

---

## 2.2 Binary Image, Sections and Symbols

Once a file is parsed, its raw bytes and sections are wrapped in `BinaryImage` and `BinarySection` objects. Boomerang utilizes interval-based maps (`IntervalMap` and `IntervalSet`) to track memory regions, attribute ranges, and defined data areas across sparse address spaces. The `BinarySymbolTable` maintains symbol mappings used during relocation and function discovery.

For details on section management, interval lookup maps, and debug information handling, see [Binary Image, Sections and Symbols](#2.2).

```mermaid
title "Binary Image and Section Architecture"
graph TD
    Image["BinaryImage"] -->|manages collection| SectList["SectionList"]
    SectList -->|contains| Section["BinarySection"]
    Section -->|tracks via interval map| Map["IntervalMap<Address, BinarySection>"]
    Section -->|tracks defined data| Set["IntervalSet<Address>"]
```
Sources: `src/boomerang/db/binary/BinaryImage.h`, `src/boomerang/util/IntervalMap.h`, `src/boomerang/util/IntervalSet.h`

---

## 2.3 Prog, Modules, Procedures and Globals

The `Prog` class serves as the central database and coordination hub for a decompilation project. It maintains the root module, module hierarchies, the global symbol set, and the central function repository. Functions are categorized into `UserProc` instances (fully decompiled code) and `LibProc` instances (external library stubs).

For details on the `Prog` database structure, module trees, procedure hierarchies, and global variable tracking, see [Prog, Modules, Procedures and Globals](#2.3).

```mermaid
title "Program Database Entity Hierarchy"
graph TD
    Prog["Prog"] -->|owns root| RootMod["Module"]
    RootMod -->|contains sub-modules| Mod["Module"]
    Mod -->|manages functions| Func["Function"]
    Func -->|concrete instance| UserProc["UserProc"]
    Func -->|stub instance| LibProc["LibProc"]
    Prog -->|references| Image["BinaryImage"]
    Prog -->|tracks globals| Global["GlobalSet"]
```
Sources: `src/boomerang/db/Prog.h:44-116`, `src/boomerang/db/Prog.cpp:53-62`

---

## 2.4 Signatures and Symbol Providers

Procedures and library functions require type signatures to describe parameters and return values. Boomerang implements a rich `Signature` hierarchy alongside architecture-specific subclasses. Library catalogues (`data/signatures/*.h`) provide pre-defined prototypes, while symbol provider plugins and the AnsiC parser import external type and symbol definitions.

For details on signature matching, parameter definitions, library catalogues, and the C symbol provider, see [Signatures and Symbol Providers](#2.4).

Sources: `src/boomerang/db/Prog.cpp:26-30`, `src/boomerang/db/signature/Signature.h`

---


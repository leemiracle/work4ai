<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Contributing.md](Contributing.md)
- [Readme.md](Readme.md)
- [cmake-scripts/boomerang-utils.cmake](cmake-scripts/boomerang-utils.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/boomerang-gui/Decompiler.cpp](src/boomerang-gui/Decompiler.cpp)
- [src/boomerang-plugins/symbol/c/parser/CMakeLists.txt](src/boomerang-plugins/symbol/c/parser/CMakeLists.txt)
- [src/boomerang/CMakeLists.txt](src/boomerang/CMakeLists.txt)
- [src/boomerang/core/Project.cpp](src/boomerang/core/Project.cpp)
- [src/boomerang/core/Project.h](src/boomerang/core/Project.h)
- [src/boomerang/frontend/CMakeLists.txt](src/boomerang/frontend/CMakeLists.txt)
- [src/boomerang/frontend/MachineInstruction.cpp](src/boomerang/frontend/MachineInstruction.cpp)
- [src/boomerang/frontend/MachineInstruction.h](src/boomerang/frontend/MachineInstruction.h)
- [src/boomerang/ssl/parser/CMakeLists.txt](src/boomerang/ssl/parser/CMakeLists.txt)
- [src/boomerang/ssl/parser/InsNameElem.cpp](src/boomerang/ssl/parser/InsNameElem.cpp)
- [src/boomerang/ssl/parser/InsNameElem.h](src/boomerang/ssl/parser/InsNameElem.h)
- [src/boomerang/ssl/parser/SSL2ParserDriver.cpp](src/boomerang/ssl/parser/SSL2ParserDriver.cpp)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the Boomerang decompiler codebase [Readme.md:1-3](). Boomerang is a general-purpose, open-source machine-code decompiler that translates binary executables into high-level C source code [Readme.md:3-8](). This document outlines the core decompilation pipeline, the repository structure, and introduces the primary subsystems. 

For deep technical details, refer to the child pages covering building and running [1.1], project lifecycle and configuration settings [1.2], and the modular plugin architecture [1.3].

Sources: [Readme.md:1-8]()

---

## What Boomerang Is

Boomerang is designed to take compiled binary executables across multiple machine architectures and file formats and reconstruct readable C source code [Readme.md:3-8](). The architecture is built around a core library (`boomerang`) that handles intermediate representation (IR), dataflow analysis, type recovery, and code generation, while isolating platform-specific logic into dynamically loaded plugins [src/boomerang/CMakeLists.txt:30-40](), [src/CMakeLists.txt:25-31]().

Currently, the decompiler supports:
- **Architectures**: Intel x86 (IA-32), PowerPC (PPC), and STMicroelectronics ST20 [Readme.md:5]().
- **File Formats**: ELF, PE (Win32), Mach-O, DOS MZ, and DOS/4GW [Readme.md:6]().
- **Output Languages**: C [Readme.md:7]().

Because Boomerang relies heavily on a plugin-based design for file loading, instruction decoding, type recovery, and code generation, its core engine remains decoupled from specific target architectures and binary formats. For details on how these plugins are structured and dynamically loaded, see [Plugin Architecture](#1.3).

Sources: [Readme.md:3-8](), [src/boomerang/CMakeLists.txt:30-40](), [src/CMakeLists.txt:25-31]()

---

## Overall Decompilation Pipeline

The decompilation process flows through a sequential pipeline managed primarily by the `Project` class [src/boomerang/core/Project.cpp:109-248]() and the `ProgDecompiler` engine [src/boomerang/core/Project.cpp:223-224](). The major stages are:
1. **Load**: Binary files are parsed by format-specific `IFileLoader` plugins to populate sections and symbols into a central `BinaryFile` and `Prog` database [src/boomerang/core/Project.cpp:109-141]().
2. **Decode**: Disassembly frontends (`IFrontEnd` / `DefaultFrontEnd`) discover entry points and traverse instructions [src/boomerang/core/Project.cpp:184-190]().
3. **Lift**: Machine instructions are translated into Register Transfer Language (RTL) statements forming low-level control flow graphs (`LowLevelCFG`) [src/boomerang/frontend/MachineInstruction.h:38-58]().
4. **Analyze**: The `ProgDecompiler` executes structural, dataflow, and SSA analyses (such as dominator trees and phi placement) on procedure representations (`UserProc`) [src/boomerang/core/Project.cpp:223-224]().
5. **Type**: Type recovery engines (`ITypeRecovery`) infer and propagate data types across expressions and assignments [src/boomerang/core/Project.cpp:77-88]().
6. **CodeGen**: Code generator plugins (`ICodeGenerator`) structure control flow and emit high-level C source code [src/boomerang/core/Project.cpp:230-248]().

Title: Pipeline Architecture and Code Mapping
```mermaid
graph TD
    BinaryFile["BinaryFile (Binary Data)"] -->|Loaded by IFileLoader| Load["Project::loadBinaryFile()"]
    Load -->|Creates Prog Database| Prog["Prog Database"]
    Prog -->|Disassembled by IFrontEnd| Decode["Project::decodeBinaryFile()"]
    Decode -->|Lifted to RTLs| IR["LowLevelCFG / IRFragments"]
    IR -->|Analyzed by ProgDecompiler| Analysis["ProgDecompiler::decompile()"]
    Analysis -->|Processed by ITypeRecovery| TypeRec["ITypeRecovery Engine"]
    TypeRec -->|Emitted by ICodeGenerator| CodeGen["Project::generateCode()"]
    
    subgraph "Code Entities"
        ProjectClass["Project (Project.cpp)"]
        DecompilerClass["ProgDecompiler (ProgDecompiler.h)"]
        CodeGenClass["ICodeGenerator (ICodeGenerator.h)"]
    end
    
    Load -.-> ProjectClass
    Analysis -.-> DecompilerClass
    CodeGen -.-> CodeGenClass
```

Sources: [src/boomerang/core/Project.cpp:77-248](), [src/boomerang/frontend/MachineInstruction.h:38-58]()

---

## Repository Layout

The codebase is organized hierarchically under the root directory, separating core engine components, parsers, user interfaces, tests, and plugins [CMakeLists.txt:56-60](), [src/CMakeLists.txt:10-31]().

- `src/boomerang/`: Core decompiler library containing subdirectories for `core/` [src/boomerang/core/Project.h](), `db/`, `decomp/`, `frontend/`, `passes/`, `ssl/`, `type/`, `util/`, and `visitor/` [src/boomerang/CMakeLists.txt:11-19]().
- `src/boomerang-cli/`: Command-line interface driver (`CommandlineDriver`) [src/CMakeLists.txt:18]().
- `src/boomerang-gui/`: Qt-based graphical user interface (`Decompiler` worker and `MainWindow`) [src/CMakeLists.txt:22](), [src/boomerang-gui/Decompiler.cpp:31-40]().
- `src/boomerang-plugins/`: Modular plugins categorized into `codegen/`, `decoder/`, `frontend/`, `loader/`, `symbol/`, and `type/` [src/CMakeLists.txt:26-31]().
- `cmake-scripts/`: Custom CMake build helper functions (e.g., `BOOMERANG_ADD_LOADER`, `BOOMERANG_ADD_CODEGEN`) [cmake-scripts/boomerang-utils.cmake:45-121]().

Title: Repository Structure and Code Entities
```mermaid
graph TD
    Root["Root Directory"] --> CMake["CMakeLists.txt"]
    Root --> Src["src/"]
    Src --> CoreLib["boomerang (Library)"]
    Src --> CLI["boomerang-cli"]
    Src --> GUI["boomerang-gui"]
    Src --> Plugins["boomerang-plugins/"]
    
    subgraph "Key Source Files"
        ProjFile["Project.cpp / Project.h"]
        GuiDecompiler["Decompiler.cpp"]
        UtilsCMake["boomerang-utils.cmake"]
    end
    
    CoreLib -.-> ProjFile
    GUI -.-> GuiDecompiler
    CMake -.-> UtilsCMake
```

Sources: [CMakeLists.txt:56-60](), [src/CMakeLists.txt:10-31](), [src/boomerang/core/Project.cpp:1-20](), [src/boomerang-gui/Decompiler.cpp:30-40](), [cmake-scripts/boomerang-utils.cmake:45-121]()

---

## Links to Child Pages

For more detailed information on specific subsystems, consult the following child pages:

- **[Getting Started: Building and Running](#1.1)** — Covers the CMake build configuration, external dependencies (Qt, Capstone, vcpkg), output directory layouts, packaging, and CI scripts [CMakeLists.txt:15-21](), [Readme.md:21-33]().
- **[Project Lifecycle and Settings](#1.2)** — Details the `Project` class driver [src/boomerang/core/Project.h:37-219](), `Settings`, `IWatcher` callback integration [src/boomerang/core/Project.h:127-175](), and startup plugin initialization.
- **[Plugin Architecture](#1.3)** — Explains the Interface Component (IFC) contracts (`IFileLoader`, `IDecoder`, `IFrontEnd`, `ICodeGenerator`, `ITypeRecovery`, `ISymbolProvider`) and dynamic loading via `PluginManager`.

Sources: [CMakeLists.txt:15-21](), [Readme.md:21-33](), [src/boomerang/core/Project.h:37-219]()

---


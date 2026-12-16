<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Idr.dpr](Idr.dpr)
- [Main.pas](Main.pas)
- [README.md](README.md)

</details>



Interactive Delphi Reconstructor (IDR) is a tool designed for reverse engineering Delphi applications. This project is a Pascal port of the original C++ codebase [https://github.com/crypto2011/IDR](). It provides a graphical user interface (GUI) for analyzing Delphi executables, extracting information, and decompiling code.

IDR's architecture is modular, consisting of a UI shell, various analysis engines, definition units, a knowledge base, and exporters. The application is built using Delphi 7.

For details on the application's startup process and project structure, see [Application Startup and Project Structure](#1.1). For information on building the project, see [Building with Delphi 7](#1.2).

## High-Level Architecture

IDR's architecture can be broadly categorized into several interconnected components:

*   **UI Shell**: The primary user interface, implemented using the VCL framework, provides interactive viewers and dialogs for displaying analysis results and user interaction.
*   **Analysis Engines**: These are the core components responsible for disassembling, decompiling, and extracting information from the target executable.
*   **Definition Units**: A set of units (`Def_*`) that define various data structures, flags, and constants used throughout the application, providing a common language for different modules.
*   **Knowledge Base**: A repository for signatures, type information, and other metadata that aids in the analysis process.
*   **Exporters**: Tools for generating various output formats, such as IDA Pro scripts, map files, and textual representations of the analysis.

The following diagram illustrates the high-level interaction between these components:

```mermaid
graph TD
    User["User (TFMain)"] --> UIManager["UI Manager (Main.pas)"]
    UIManager --> AnalysisEngine["Analysis Engine (Disasm.pas, Decompiler.pas, Heuristic.pas, Infos.pas, Resources.pas)"]
    UIManager --> KnowledgeBase["Knowledge Base (KnowledgeBase.pas)"]
    UIManager --> Exporters["Exporters (IDCGen.pas, MapGenerator)"]
    AnalysisEngine --> DefinitionUnits["Definition Units (Def_*.pas)"]
    KnowledgeBase --> DefinitionUnits
    AnalysisEngine --> DataModel["Core Data Model (Misc.pas, UFileDropper.pas)"]
    Exporters --> DataModel
    DataModel --> DefinitionUnits

    subgraph Core Application
        UIManager
        AnalysisEngine
        KnowledgeBase
        Exporters
        DefinitionUnits
        DataModel
    end
```
Sources: [Idr.dpr:1-64](), [Main.pas:1-216]()

### UI Shell

The user interface of IDR is built around the `TFMain` form, defined in `Main.pas`. This form acts as the main workstation, providing various panes and tabs for different views of the analyzed binary. It includes viewers for code, classes, types, strings, and forms, along with numerous menus and dialogs for user interaction.

For a detailed breakdown of the UI components, see [User Interface](#4).

Sources: [Main.pas:12-195]()

### Analysis Engines

The analysis engines are responsible for the heavy lifting of reverse engineering. This includes:
*   **Disassembly**: Converting machine code into assembly instructions.
*   **Decompilation**: Translating assembly code into a higher-level Pascal-like representation.
*   **Heuristic Pattern Matching**: Identifying common compiler idioms and structures.
*   **Binary Info Extraction**: Parsing PE resources, extracting unit/procedure/name metadata, and reconstructing forms.

These engines work together to build a comprehensive understanding of the target executable. For a deeper dive into the analysis pipeline, refer to [Analysis Engine](#2).

Sources: [Idr.dpr:34-40]()

### Definition Units

The `Def_*` units (e.g., `Def_main.pas`, `Def_info.pas`, `Def_know.pas`) provide a foundational layer of data structures and constants used across the entire application. These units define the internal representation of various elements encountered during analysis, such as type systems (`LKind`), analysis flags (`TCFlags`), VMT offsets, and Delphi version-specific information.

For more information on these shared definitions, see [Definition Units (Def_*)](#3.1).

Sources: [Idr.dpr:26-32]()

### Knowledge Base

The knowledge base, managed by `KnowledgeBase.pas`, stores signatures, type information, and other predefined knowledge that assists in identifying known library functions, data structures, and common patterns. This helps in making the decompilation and analysis more accurate and readable.

Details about the knowledge base and its usage can be found in [Knowledge Base](#2.5).

Sources: [Idr.dpr:40]()

### Exporters

IDR includes various exporters to generate output in different formats, facilitating integration with other reverse engineering tools or for documentation purposes. These include IDC scripts for IDA Pro, map files, and comment generators.

For a complete list and description of the export functionalities, refer to [Export Tools and Companion Utilities](#5).

Sources: [Idr.dpr:33]()

## Application Startup and Project Structure

The application's entry point is `Idr.dpr`. It initializes the VCL application, sets the application title to 'Interactive Delphi Reconstructor' [Idr.dpr:47](), and creates instances of various forms, with `TFMain` being the primary form [Idr.dpr:48](). The project also includes several resource files, such as `manifest.res` [Idr.dpr:3](), and sets PE flags like `IMAGE_FILE_LARGE_ADDRESS_AWARE` [Idr.dpr:4]().

For a detailed explanation of the startup sequence, form creation order, unit layering, and the overall file/unit layout, see [Application Startup and Project Structure](#1.1).

Sources: [Idr.dpr:1-64]()

## Building with Delphi 7

IDR is designed to be built using Delphi 7. The build process involves compiling the various Pascal units (`.pas` files) into compiled Delphi units (`.dcu` files) and then linking them into the final executable. The project configuration, including compiler and linker options, is typically defined in the `Idr.dof` file. The project also integrates EurekaLog for exception logging [Idr.dpr:7]().

For comprehensive instructions and details on the build configuration, including compiler/linker options, EurekaLog setup, and resource files, refer to [Building with Delphi 7](#1.2).

Sources: [README.md:4](), [Idr.dpr:7]()

---


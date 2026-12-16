<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 2 Decompilation Pipeline · fetched 2026-11-16 -->

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Expressions/Conversion.cs](src/Core/Expressions/Conversion.cs)
- [src/Core/Loading/ILoader.cs](src/Core/Loading/ILoader.cs)
- [src/Core/Program.cs](src/Core/Program.cs)
- [src/Core/Project.cs](src/Core/Project.cs)
- [src/Core/Serialization/ProjectLoader.cs](src/Core/Serialization/ProjectLoader.cs)
- [src/Core/Serialization/ProjectSaver.cs](src/Core/Serialization/ProjectSaver.cs)
- [src/Core/Serialization/Project_v3.cs](src/Core/Serialization/Project_v3.cs)
- [src/Core/Serialization/Project_v4.cs](src/Core/Serialization/Project_v4.cs)
- [src/Core/Serialization/Project_v5.cs](src/Core/Serialization/Project_v5.cs)
- [src/Core/UserData.cs](src/Core/UserData.cs)
- [src/Decompiler/Decompiler.cs](src/Decompiler/Decompiler.cs)
- [src/Decompiler/Loading/Loader.cs](src/Decompiler/Loading/Loader.cs)
- [src/Drivers/CmdLine/CmdLineDriver.cs](src/Drivers/CmdLine/CmdLineDriver.cs)
- [src/Environments/SysV/SysV.csproj](src/Environments/SysV/SysV.csproj)
- [src/Environments/Windows/Windows.csproj](src/Environments/Windows/Windows.csproj)
- [src/Gui/Forms/InitialPageInteractor.cs](src/Gui/Forms/InitialPageInteractor.cs)
- [src/Gui/Forms/MainFormInteractor.cs](src/Gui/Forms/MainFormInteractor.cs)
- [src/Gui/Gui.csproj](src/Gui/Gui.csproj)
- [src/Gui/decompiler-menus.xml](src/Gui/decompiler-menus.xml)
- [src/UnitTests/Core/ProgramTests.cs](src/UnitTests/Core/ProgramTests.cs)
- [src/UnitTests/Core/Serialization/ProjectLoaderTests.cs](src/UnitTests/Core/Serialization/ProjectLoaderTests.cs)
- [src/UnitTests/Core/Serialization/ProjectSerializerTests.cs](src/UnitTests/Core/Serialization/ProjectSerializerTests.cs)
- [src/UnitTests/Core/Serialization/SerializedProjectTests.cs](src/UnitTests/Core/Serialization/SerializedProjectTests.cs)
- [src/UnitTests/Mocks/MockFactory.cs](src/UnitTests/Mocks/MockFactory.cs)
- [src/tests/Core/SudSaveProject.exp](src/tests/Core/SudSaveProject.exp)
- [src/tests/Core/SudWrite.exp](src/tests/Core/SudWrite.exp)
- [subjects/Elf/AVR32/ls.reko/ls.h](subjects/Elf/AVR32/ls.reko/ls.h)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis)
- [subjects/Elf/x86-64/ls/ls.reko/ls.h](subjects/Elf/x86-64/ls/ls.reko/ls.h)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.c](subjects/Elf/x86-64/ls/ls.reko/ls_text.c)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.dis](subjects/Elf/x86-64/ls/ls.reko/ls_text.dis)
- [subjects/MZ-x86/BENCHFN.h](subjects/MZ-x86/BENCHFN.h)
- [subjects/MZ-x86/BENCHFN_0800.c](subjects/MZ-x86/BENCHFN_0800.c)
- [subjects/MZ-x86/BENCHFN_0800.dis](subjects/MZ-x86/BENCHFN_0800.dis)
- [subjects/regression.log](subjects/regression.log)
- [subjects/regressions/reko-90/PP.reko/PP.h](subjects/regressions/reko-90/PP.reko/PP.h)
- [subjects/regressions/reko-90/PP.reko/PP_0800.c](subjects/regressions/reko-90/PP.reko/PP_0800.c)
- [subjects/regressions/reko-90/PP.reko/PP_0800.dis](subjects/regressions/reko-90/PP.reko/PP_0800.dis)
- [subjects/regressions/reko-90/PP.reko/PP_1483.c](subjects/regressions/reko-90/PP.reko/PP_1483.c)
- [subjects/regressions/reko-90/PP.reko/PP_1483.dis](subjects/regressions/reko-90/PP.reko/PP_1483.dis)

</details>



The decompilation pipeline in Reko describes the end-to-end process that transforms a binary executable into a higher-level language representation. This process is driven by the `Decompiler` class [src/Decompiler/Decompiler.cs:47-47](), which orchestrates the transition from raw machine code to structured source code.

## Pipeline Overview

The decompilation process consists of several distinct phases, executed sequentially within the `Decompiler.Decompile` method [src/Decompiler/Decompiler.cs:132-154]().

```mermaid
flowchart TD
    subgraph "Decompiler.Decompile [src/Decompiler/Decompiler.cs:132-154]"
        A["ExtractResources"] --> B["ScanPrograms"]
        B --> C["AnalyzeDataFlow"]
        C --> D["ReconstructTypes"]
        D --> E["StructureProgram"]
        E --> F["WriteDecompilerProducts"]
    end
```
Sources: [src/Decompiler/Decompiler.cs:132-154]()

## Stages of the Decompilation Pipeline

### 1. Binary Loading
The first stage loads the binary file into memory. This is handled by the `Loader` class [src/Decompiler/Loading/Loader.cs:43-43](), which identifies the file format using `ImageLoader` plugins. The result is a `Program` object [src/Core/Program.cs:52-52]() or a `Project` [src/Core/Project.cs:28-28]() containing one or more programs.

For details, see [Binary Loading](#2.1).

```mermaid
flowchart LR
    subgraph "Loading Phase [src/Decompiler/Loading/Loader.cs]"
        Input["ImageLocation"] --> L["Loader.Load"]
        L --> PL["ProjectLoader.LoadProject"]
        PL --> P["Program/Project Object"]
    end
```
Sources: [src/Decompiler/Loading/Loader.cs:139-154](), [src/Core/Serialization/ProjectLoader.cs:157-171]()

### 2. Code Discovery and Scanning
Reko identifies code and data regions by following control flow. The `Scanner` class manages this discovery, starting from `EntryPoints` defined in the `Program` [src/Core/Program.cs:130-130](). It uses a recursive descent approach, creating `BlockWorkitem` objects to disassemble and rewrite instructions into RTL.

For details, see [Code Discovery and Scanning](#2.2).

Sources: [src/Decompiler/Decompiler.cs:137-137](), [src/Core/Program.cs:144-144]()

### 3. Data Flow Analysis
The `AnalyzeDataFlow` method [src/Decompiler/Decompiler.cs:160-187]() transforms the program into Static Single Assignment (SSA) form. This phase includes value propagation, condition code elimination, and call rewriting to determine procedure signatures.

For details, see [Data Flow Analysis](#2.3).

Sources: [src/Decompiler/Decompiler.cs:172-175]()

### 4. Type Analysis and Reconstruction
In the `ReconstructTypes` phase [src/Decompiler/Decompiler.cs:139-139](), Reko infers data types from instruction usage. It uses a `TypeStore` [src/Core/Program.cs:91-91]() and a unification-based type system to reconstruct primitives, pointers, and structures.

For details, see [Type Analysis and Reconstruction](#2.4).

Sources: [src/Decompiler/Decompiler.cs:139-139](), [src/Core/Program.cs:90-91]()

### 5. Program Structuring and Output
The final stages, `StructureProgram` and `WriteDecompilerProducts` [src/Decompiler/Decompiler.cs:140-141](), convert the analyzed intermediate representation (IR) into high-level constructs like loops and conditionals. The results are then written to the file system as `.c`, `.h`, or `.dis` files.

For details, see [Program Structuring and Output](#2.5).

Sources: [src/Decompiler/Decompiler.cs:140-141]()

## Detailed Component Interaction

The `Decompiler` acts as the central driver, coordinating various services and analysis components.

```mermaid
classDiagram
    class Decompiler {
        +Project Project
        +Decompile()
        +ScanPrograms()
        +AnalyzeDataFlow()
        +ReconstructTypes()
        +StructureProgram()
    }
    
    class Program {
        +IProcessorArchitecture Architecture
        +IPlatform Platform
        +ImageMap ImageMap
        +BTreeDictionary Procedures
    }
    
    class Loader {
        +Load(ImageLocation) ILoadedImage
    }

    class ProjectLoader {
        +LoadProject(Stream) Project
    }

    Decompiler o-- Project : contains
    Project "1" *-- "n" Program : contains
    Loader ..> ProjectLoader : uses
    Decompiler ..> Loader : uses for initialization
```
Sources: [src/Decompiler/Decompiler.cs:47-67](), [src/Core/Program.cs:52-95](), [src/Decompiler/Loading/Loader.cs:139-154]()

## Summary of Pipeline Data Transformations

The regression logs [subjects/regression.log]() provide a high-level view of these transformations as they occur in practice:

| Stage | Log Message | Key Code Entity |
|-------|-------------|-----------------|
| Scanning | "Finding procedure candidates" | `Scanner` |
| Rewriting | "Rewriting procedures" | `Rewriter` |
| DFA | "Building expressions" | `DataFlowAnalysis` |
| Typing | "Collecting data types" | `TypeStore` / `Unifier` |
| Structuring | "Rewriting procedures to high-level language" | `StructureAnalysis` |

Sources: [subjects/regression.log:1-7](), [subjects/regression.log:77-89]()

---


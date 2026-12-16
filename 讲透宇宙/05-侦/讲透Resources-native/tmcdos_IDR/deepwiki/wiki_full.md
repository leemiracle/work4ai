# Page: Overview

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

# Page: Application Startup and Project Structure

# Application Startup and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Idr.cfg](Idr.cfg)
- [Idr.dpr](Idr.dpr)
- [idr.manifest](idr.manifest)
- [manifest.rc](manifest.rc)

</details>



This page documents the application entrypoint, initialization sequence, unit layering, PE configuration, and build setup for IDR (Interactive Delphi Reconstructor), as defined in `Idr.dpr` and related project configuration files.

---

## 1. Program Entrypoint and PE Configuration

The main project file `Idr.dpr` serves as the primary entrypoint for the Delphi application [Idr.dpr:1-64](). 

Early in the file, the compiler directive `{$SetPEFlags $20}` sets the `IMAGE_FILE_LARGE_ADDRESS_AWARE` flag in the Portable Executable header [Idr.dpr:4](). This allows the 32-bit application to utilize up to 4 GB of virtual address space on 64-bit Windows platforms, which is critical when analyzing large binary files.

Additionally, the unit `ExceptionLog` is included as the very first item in the `uses` clause [Idr.dpr:6-7](), initializing the EurekaLog exception-handling framework before any VCL forms or UI components are instantiated.

```mermaid
graph TD
    A["Idr.dpr"] --> B["{$SetPEFlags $20}: IMAGE_FILE_LARGE_ADDRESS_AWARE"]
    A --> C["ExceptionLog: EurekaLog Hook"]
    A --> D["Forms.pas: Application Initialization"]
    
    subgraph "Sources"
    style A fill:none,stroke:none
    end
```

**Sources:** `[Idr.dpr:1-7]()`

---

## 2. Form Creation Order and Initialization Sequence

Following initialization, `Idr.dpr` instantiates the application's forms sequentially using `Application.CreateForm` [Idr.dpr:45-64](). The creation order defines the instantiation lifecycle of the primary user interface components and dialog windows.

### Form Instantiation Table

| Order | Class Name (`TF...`) | Variable Name | Source File | Role |
|-------|----------------------|---------------|-------------|------|
| 1 | `TFMain` | `FMain` | `Main.pas` [Idr.dpr:12]() | Primary workstation window, docking host, and menu controller |
| 2 | `TFExplorer` | `FExplorer` | `Explorer.pas` [Idr.dpr:13]() | Binary structure and module explorer tree |
| 3 | `TFTypeInfo` | `FTypeInfo` | `TypeInfos.pas` [Idr.dpr:10]() | RTTI and type inspection view |
| 4 | `TFStringInfo` | `FStringInfo` | `StringInfo.pas` [Idr.dpr:11]() | String table extraction view |
| 5–16 | Auxiliary Dialogs | Various | `InputDlg.pas`, `FindDlg.pas`, etc. [Idr.dpr:14-41]() | Input, search, prototype editing, KB viewing, and tools |

```mermaid
title "Startup and Form Creation Flow"
graph TD
    Start["Idr.dpr begin..end"] --> Init["Application.Initialize"]
    Init --> SetTitle["Application.Title = Interactive Delphi Reconstructor"]
    SetTitle --> CreateMain["Application.CreateForm(TFMain, FMain)"]
    CreateMain --> CreateExplorer["Application.CreateForm(TFExplorer, FExplorer)"]
    CreateExplorer --> CreateTypeInfo["Application.CreateForm(TFTypeInfo, FTypeInfo)"]
    CreateTypeInfo --> CreateStringInfo["Application.CreateForm(TFStringInfo, FStringInfo)"]
    CreateStringInfo --> CreateDialogs["Application.CreateForm(TFInputDlg, FInputDlg, ...)"]
    CreateDialogs --> Run["Application.Run"]

    subgraph "Sources"
    style Start fill:none,stroke:none
    end
```

**Sources:** `[Idr.dpr:45-64]()`

---

## 3. Unit Dependencies and Layering

The `uses` clause of `Idr.dpr` outlines the project's dependency structure, grouping units into VCL forms, core data definitions (`Def_*`), and low-level analysis engines [Idr.dpr:6-41]().

```mermaid
title "Unit Dependency and Layering Hierarchy"
graph TD
    subgraph "Entrypoint"
        IDR["Idr.dpr"]
    end

    subgraph "VCL Forms Layer"
        IDR --> FMain["Main.pas: TFMain"]
        IDR --> FExplorer["Explorer.pas: TFExplorer"]
        IDR --> FKBViewer["KBViewer.pas: TFKBViewer"]
    end

    subgraph "Core Definitions Layer"
        FMain --> DefMain["Def_main.pas"]
        FMain --> DefDisasm["Def_disasm.pas"]
        FExplorer --> DefDecomp["Def_decomp.pas"]
    end

    subgraph "Engine & Analysis Layer"
        DefMain --> DisasmEngine["Disasm.pas"]
        DefMain --> DecompEngine["Decompiler.pas"]
        DefMain --> InfosEngine["Infos.pas"]
        DefMain --> KBEngine["KnowledgeBase.pas"]
    end

    subgraph "Sources"
    style IDR fill:none,stroke:none
    end
```

**Sources:** `[Idr.dpr:6-41]()`

---

## 4. Compiler Options and Manifest Resources

Project build configuration and execution privileges are governed by `Idr.cfg`, `manifest.rc`, and `idr.manifest` [Idr.cfg:1-42, manifest.rc:1-3, idr.manifest:1-38]().

### Compiler Configuration (`Idr.cfg`)
* **Output Directories:** Compiled DCU files are redirected to the relative `.\DCU` directory (`-N".\DCU"`) [Idr.cfg:35]().
* **Memory Limits:** Explicit stack and heap allocation sizes are configured (`-$M16384,1048576`) [Idr.cfg:33]().
* **Conditional Defines:** Includes compilation flags for EurekaLog and CodeSite (`-DEUREKALOG;EUREKALOG_VER6;USE_CODESITE`) [Idr.cfg:38]().

### Win32 Manifest (`idr.manifest` & `manifest.rc`)
The application embeds a Windows XP/Vista/10 compatible manifest via resource compilation (`manifest.rc`) [manifest.rc:1-3](). Key features declared in the manifest include:
* **Common Controls 6.0:** Enables modern themed VCL controls (`Microsoft.Windows.Common-Controls`) [idr.manifest:8-17]().
* **OS Compatibility:** Declares support for Windows Vista through Windows 10 [idr.manifest:19-32]().
* **DPI Awareness:** Configures system/per-monitor DPI awareness (`dpiAware`) [idr.manifest:33-37]().

**Sources:** `[Idr.cfg:1-42]`, `[manifest.rc:1-3]`, `[idr.manifest:1-38]()`

---

# Page: Building with Delphi 7

# Building with Delphi 7

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Idr.cfg](Idr.cfg)
- [Idr.dof](Idr.dof)
- [Idr.res](Idr.res)
- [manifest.res](manifest.res)

</details>



## Purpose and Scope
This page details the build configuration, compiler and linker options, resource bundling, and third-party tooling integration required to compile the IDR (Interactive Delphi Reconstructor) codebase using Borland Delphi 7. It covers project option files (`Idr.dof`, `Idr.cfg`), embedded binary resources (`Idr.res`, `manifest.res`), compile-time directives, and the EurekaLog exception handling framework setup.

---

## 1. Compiler and Linker Options (`Idr.dof` and `Idr.cfg`)

The IDR project is configured via two primary configuration files: `Idr.dof` (Delphi Project Options) and `Idr.cfg` (Delphi Compiler Configuration). These files define compiler behavior, memory limits, code generation optimizations, and search paths.

### Key Compiler Directives
The compiler options enforce strict type checking and alignment settings suitable for low-level memory analysis and PE parsing:
* **Alignment (`A=8`)**: Quad-word data alignment is enabled [Idr.dof:4]().
* **Optimization (`O=0`)**: Optimizations are disabled to preserve accurate instruction flow and stack frame layouts for debugging and disassembly correlation [Idr.dof:18]().
* **Stack Frames (`W=1`)**: Standard stack frame generation is forced for all routines to assist call-stack and local variable reconstruction [Idr.dof:26]().
* **Conditionals**: Defined symbols include `EUREKALOG`, `EUREKALOG_VER6`, and `USE_CODESITE` [Idr.dof:99]().

### Linker and Directories Configuration
The project defines specific linker parameters and target output folders:
* **Map File (`MapFile=3`)**: Detailed segment and public symbols map file generation is enabled [Idr.dof:83]().
* **Image Base (`ImageBase=4194304`)**: The default PE load address is set to `$00400000` [Idr.dof:90]().
* **Stack Size**: Minimum stack size is set to 16 KB (`16384`) and maximum stack size to 1 MB (`1048576`) [Idr.dof:88-89]().
* **Unit Output Directory (`UnitOutputDir=.\DCU`)**: Compiled unit binaries (`.dcu`) are routed to the local `.\DCU` directory [Idr.dof:94](), matching the configuration in `Idr.cfg` [Idr.cfg:35]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    CompilerConfig["DelphiBuildProcess"] --> DofFile["Idr.dof"]
    CompilerConfig --> CfgFile["Idr.cfg"]
    
    DofFile --> Opts["Compiler/Linker Switches\nMapFile=3, ImageBase=$00400000"]
    CfgFile --> DCUPath["Unit Output Directory\n-N'.\\DCU'"]
    
    Opts --> Compilation["DCC32 Compiler Execution"]
    DCUPath --> Compilation
    
    style CompilerConfig fill:#fff,stroke:#333,stroke-width:2px
    style DofFile fill:#fff,stroke:#333,stroke-width:2px
    style CfgFile fill:#fff,stroke:#333,stroke-width:2px
    style Compilation fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [Idr.dof:1-107](), [Idr.cfg:1-41]()*

---

## 2. EurekaLog Exception Logging Integration

IDR integrates EurekaLog (version 6.105) for automated crash reporting and exception tracking. The behavior of the exception handling framework is fully parameterized within the `[Exception Log]` section of `Idr.dof`.

### Configuration Parameters
* **Activation (`Activate=1`)**: Enables exception trapping at runtime [Idr.dof:150]().
* **Freeze Timeout**: Configured to 60 seconds with freeze detection enabled [Idr.dof:154-155]().
* **Report Options**: Captures comprehensive system state during exceptions, including assembler and CPU sections (`soSaveAssemblerAndCPUSections=1`) [Idr.dof:219](), module states, OS build number [Idr.dof:257](), and process memory statistics.
* **Dialog Settings**: Configures automated error report sending dialogs and screenshot attachments (`sndShowSendDialog=1`, `sndSendScreenshot=1`) [Idr.dof:268,272]().

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]
    
    RuntimeError["ApplicationException"] --> EurekaLogEngine["EurekaLog v6105\nActivate=1"]
    EurekaLogEngine --> Snapshot["Capture System State\nAssembler/CPU/Modules"]
    Snapshot --> Dialog["ExceptionDialogType=3\nSend Report Dialog"]
    
    style RuntimeError fill:#fff,stroke:#333,stroke-width:2px
    style EurekaLogEngine fill:#fff,stroke:#333,stroke-width:2px
    style Snapshot fill:#fff,stroke:#333,stroke-width:2px
    style Dialog fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [Idr.dof:148-279]()*

---

## 3. Resource Management (`Idr.res` and `manifest.res`)

The final executable bundles two resource files containing application metadata, visual themes, and Windows compatibility declarations.

### `Idr.res` Structure
`Idr.res` holds binary icon assets (`MAINICON`) and the standard `VS_VERSION_INFO` block. The version information keys declare:
* **FileVersion / ProductVersion**: `1.2.0.34` / `1.0.0.0` [Idr.dof:118,135]()
* **Translation**: Neutral/Default language code page mapping (`Translation` block mapping to `040204E3`) [Idr.res:14]().

### `manifest.res` Configuration
The application manifest enforces modern Windows integration settings:
* **Common Controls v6.0**: Links against `Microsoft.Windows.Common-Controls` for thematic VCL control rendering [manifest.res:10-16]().
* **OS Compatibility**: Declares explicit compatibility flags for Windows Vista, Windows 7, Windows 8, Windows 8.1, and Windows 10 [manifest.res:20-31].
* **DPI Awareness**: Explicitly sets `dpiAware` to true for high-resolution scaling support [manifest.res:33-37].

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    
    ResFiles["ResourceCompilation"] --> IdrRes["Idr.res\nMAINICON, VS_VERSION_INFO"]
    ResFiles --> ManifestRes["manifest.res\nCOMCTL6.0, DPI Awareness"]
    
    IdrRes --> Linker["Delphi Linker Task"]
    ManifestRes --> Linker
    
    Linker --> FinalExe["Idr.exe Executable Binary"]
    
    style ResFiles fill:#fff,stroke:#333,stroke-width:2px
    style IdrRes fill:#fff,stroke:#333,stroke-width:2px
    style ManifestRes fill:#fff,stroke:#333,stroke-width:2px
    style Linker fill:#fff,stroke:#333,stroke-width:2px
    style FinalExe fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [Idr.res:1-14](), [manifest.res:1-38]()*

---

## 4. Build Output Structure

When compiling via the Delphi IDE or command-line compiler (`dcc32`), files are organized into designated directories to keep the source tree clean:

| Directory / File | Path / Target | Purpose |
| :--- | :--- | :--- |
| **Project Source** | `Idr.dpr` | Main project entrypoint and form initialization sequence |
| **Unit Output** | `.\DCU` | Destination for compiled `.dcu` object files [Idr.dof:94](), [Idr.cfg:35]() |
| **Project Options** | `Idr.dof` | Compiler switches, conditional symbols, and EurekaLog settings |
| **Compiler Config** | `Idr.cfg` | Command-line compiler arguments and search path rules |
| **Binary Resources** | `Idr.res`, `manifest.res` | Application icon, version block, and Windows manifest binding |

*Sources: [Idr.dof:94](), [Idr.cfg:35]()*, [Idr.res:1-14](), [manifest.res:1-38]()

---

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)
- [Disasm.pas](Disasm.pas)
- [Infos.pas](Infos.pas)

</details>



The Analysis Engine forms the core processing pipeline of IDR (Interactive Delphi Reconstructor). Its primary purpose is to ingest compiled PE binaries, perform instruction disassembly, extract metadata, RTTI, and resources, apply heuristic pattern matching against compiler idioms, leverage the knowledge base for known RTL/VCL signatures, and translate raw x86 machine code into structured, high-level Pascal constructs via the decompiler.

As this is a parent page, this document provides a high-level overview of the pipeline components. For detailed technical specifications, refer to the linked child sections.

```mermaid
graph TD
    Binary["PEBinaryStream"] --> Disassembler["Disasm.pas:TDIS"]
    Disassembler --> Pipeline["AnalysisPipeline"]
    Pipeline --> InfoExtraction["Infos.pas:InfoRec"]
    Pipeline --> Heuristics["HeuristicEngine"]
    InfoExtraction --> Decompiler["Decompiler.pas:TDecompiler"]
    Heuristics --> Decompiler
    Decompiler --> KB["KnowledgeBase.pas:TKnowledgeBase"]
    
    subgraph "Code Entity Space"
        Disassembler
        InfoExtraction
        Decompiler
        KB
    end
```
Sources: `[Decompiler.pas:1-168](), [Disasm.pas:1-175](), [Infos.pas:1-79]()`

---

## 2.1 Disassembler Layer

The disassembler layer serves as the low-level instruction decoding foundation for IDR. It wraps the external `dis.dll` engine using Delphi wrapper classes such as `TDIS` and helper structures defined in `Disasm.pas` and `Def_disasm` [Disasm.pas:1-175](). It handles opcode tables, register enumerations (`REGA`), operand types (`OPRNDT`), and instruction termination categories (`TRMTA`) [Disasm.pas:25-94]().

For detailed information on opcode tables, register mapping, `TDisInfo` structures, and operand formatting, see [Disassembler Layer](#2.1).

Sources: `[Disasm.pas:1-175]()`

---

## 2.2 Decompiler

The decompiler translates x86 instruction streams into readable, structured Pascal source code [Decompiler.pas:1-168](). Centered around the `TDecompiler` and `TDecompileEnv` classes, it simulates register contexts, FPU stacks, local variables, and high-level language patterns [Decompiler.pas:38-167]().

```mermaid
graph TD
    Env["Decompiler.pas:TDecompileEnv"] --> Context["TDecompileEnv.Regs/FStack"]
    Dec["Decompiler.pas:TDecompiler"] --> Env
    Dec --> Flow["ControlFlowAnalysis"]
    Dec --> Sim["Register&StackSimulation"]
    Flow --> BJL["BJLSeq/BJLlist"]
    Sim --> RTL["SimulateSysCall"]

    subgraph "Decompilation Engine"
        Env
        Context
        Dec
        Flow
        Sim
        BJL
        RTL
    end
```
Sources: `[Decompiler.pas:38-167]()`

### 2.2.1 Control Flow Reconstruction (BJL, Loops, Case, Try)
The decompiler reconstructs high-level control structures from raw jump and branch instructions using BJL (Branch/Jump/Loop) analysis [Decompiler.pas:66-70](). It detects `for`, `while`, `repeat` loops via `TLoopInfo` and `TForInfo` structures, reconstructs `case` statement jump tables, and parses structured exception handling blocks (`try/finally`, `try/except`) [Decompiler.pas:9-36, 120-122]().

Sources: `[Decompiler.pas:9-36, 66-70, 85-101, 120-122]()`

### 2.2.2 Register, Stack and RTL Call Simulation
During the analysis pass, the decompiler tracks the state of general-purpose registers and the floating-point stack (`FStack`) [Decompiler.pas:63-64](). It maps local variables via offsets from the base pointer (`BpBased`), simulates push/pop operations, and recognizes Delphi Run-Time Library (RTL) helper calls, translating them into standard Pascal operators and functions [Decompiler.pas:56-64, 133-167]().

Sources: `[Decompiler.pas:56-64, 133-167]()`

For full details on the translation pipeline, see [Decompiler](#2.2).

---

## 2.3 Heuristic Pattern Matching

IDR uses heuristic pattern matching to recognize common compiler-generated idioms that do not map directly to standard metadata [Decompiler.pas:117-122](). This includes identifying `try` frame prologues, inline `div`/`mod` optimizations for 64-bit integers, stack initialization loops, and Borland Package Library (BPL) export stubs [Decompiler.pas:117-122]().

For more information on idiom rules and matching algorithms, see [Heuristic Pattern Matching](#2.3).

Sources: `[Decompiler.pas:117-122]()`

---

## 2.4 Binary Info Extraction and Resources

Metadata extraction is managed by `Infos.pas`, which defines foundational records like `InfoRec`, `InfoProcInfo`, and `InfoVmtInfo` [Infos.pas:8-57](). These structures maintain procedure prototypes, argument lists, local variables, VMT method tables, and field offsets [Infos.pas:8-43](). Additionally, PE resource parsers reconstruct Delphi form files (`.dfm`) and component hierarchies [Infos.pas:1-79]().

For details on RTTI parsing and resource extraction, see [Binary Info Extraction and Resources](#2.4).

Sources: `[Infos.pas:1-79]()`

---

## 2.5 Knowledge Base

The Knowledge Base (`KnowledgeBase.pas`) provides signature databases and type definitions that allow IDR to automatically identify standard Delphi RTL/VCL functions, classes, and library calls [Infos.pas:5](). It supports fuzzy matching and predefined definitions (`Def_know`) to label unnamed library procedures and reconstruct standard class hierarchies [Infos.pas:5-51]().

For more information on signature storage and matching, see [Knowledge Base](#2.5).

Sources: `[Infos.pas:5-51]()`

---

## 2.6 Background Threads

To keep the user interface responsive during intensive binary analysis passes, IDR offloads work to background worker threads managed via `Threads.pas` and `Def_thread` definitions [Decompiler.pas:68-70](). These threads coordinate decompilation, heuristic scans, and database lookups while reporting real-time progress back to the VCL front end [Decompiler.pas:68-70]().

For details on thread synchronization and progress reporting, see [Background Threads](#2.6).

Sources: `[Decompiler.pas:68-70]()`

---

# Page: Disassembler Layer

# Disassembler Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_disasm.pas](Def_disasm.pas)
- [Disasm.pas](Disasm.pas)
- [EditFunctionDlg.dfm](EditFunctionDlg.dfm)
- [Heuristic.pas](Heuristic.pas)

</details>



The Disassembler Layer serves as the foundational binary translation subsystem in IDR (Interactive Delphi Reconstructor). Its primary purpose is to wrap Microsoft's disassembler library (`dis.dll`) via the `TDIS` class interface (`Disasm.pas`), parse x86 and multi-architecture instruction streams, maintain architectural register/opcode definition tables (`Def_disasm.pas`), populate normalized `TDisInfo` structures, and supply operand formatting primitives utilized by both the decompilation engine and heuristic pattern matchers.

---

## 1. `dis.dll` Integration and the `TDIS` Wrapper

The low-level instruction parsing relies on a binary wrapper around Microsoft's internal `dis.dll`. The `Disasm.pas` unit declares the target architecture enumeration `DisType`, block termination classifications `TRMTA`, general-purpose register identifiers `REGA`, and the C++ class interface `TDIS` which maps directly to the virtual method table of the underlying disassembler DLL `[Disasm.pas:8-175]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A["Disassembler DLL"] --> B["Architecture Mode"]
      B --> C["Register Set"]
      C --> D["Virtual Method Table Wrapper"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      dis_dll["dis.dll"] --> DisType["Disasm.pas:DisType"]
      DisType --> REGA["Disasm.pas:REGA"]
      REGA --> TDIS["Disasm.pas:TDIS"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Diagram 1: Bridging disassembler concepts to `Disasm.pas` code structures.*

Sources: `[Disasm.pas:8-175]()`

---

## 2. Instruction Representation and Tables

Normalized instruction metadata is captured within the `TDisInfo` record defined in `Def_disasm.pas`. This structure decouples the rest of IDR from the raw formatting quirks of `dis.dll`, storing instruction mnemonics, operands, branch states, scale-index-base (SIB) memory addressing components, and operand types `[Def_disasm.pas:81-107]()`.

### Register and Opcode Constants
Register lookups across 8-bit, 16-bit, 32-bit, and segment registers are statically defined as constant arrays such as `Reg8Tab`, `Reg16Tab`, `Reg32Tab`, `SegRegTab`, and `RegCombTab` `[Def_disasm.pas:49-76]`. Architectural instruction codes like `OP_ADD`, `OP_MOV`, and `OP_JMP` map numeric identifiers to operation handlers `[Def_disasm.pas:7-47]()`.

```xml
| Table Name       | Index Range | Description                             |
|------------------|-------------|-----------------------------------------|
| Reg8Tab          | 0..7        | 8-bit registers (`al`, `cl`, etc.)      |
| Reg16Tab         | 0..7        | 16-bit registers (`ax`, `cx`, etc.)     |
| Reg32Tab         | 0..7        | 32-bit registers (`eax`, `ecx`, etc.)   |
| SegRegTab        | 0..7        | Segment registers (`es`, `cs`, etc.)    |
| RepPrefixTab     | 0..3        | Instruction prefixes (`lock`, `rep`)    |
```

Sources: `[Def_disasm.pas:7-107]()`

---

## 3. Disassembler Data Flow and Heuristic Usage

When analysis passes run, instructions are fetched and disassembled into instances of `TDisInfo`. Heuristics modules (`Heuristic.pas`) inspect these parsed structures to determine control flow boundaries, loop structures, and stack initialization patterns without directly interacting with `dis.dll` primitives `[Heuristic.pas:49-95]()`, `[Heuristic.pas:168-189]()`.

```mermaid
graph TD
    RawBytes["Raw Binary Stream"] --> TDIS["Disasm.pas:TDIS"]
    TDIS --> DisassembleCall["frmDisasm.Disassemble"]
    DisassembleCall --> TDisInfo["Def_disasm.pas:TDisInfo"]
    TDisInfo --> HeuristicEval["Heuristic.pas:BranchGetPrevInstructionType"]
    TDisInfo --> StackEval["Heuristic.pas:IsInitStackViaLoop"]

    style RawBytes fill:none,stroke:none
    style TDIS fill:none,stroke:none
    style DisassembleCall fill:none,stroke:none
    style TDisInfo fill:none,stroke:none
    style HeuristicEval fill:none,stroke:none
    style StackEval fill:none,stroke:none
```
*Diagram 2: Data flow from raw executable bytes through `TDIS` disassembly to heuristic evaluation routines.*

Sources: `[Disasm.pas:170-175]`, `[Def_disasm.pas:81-107]`, `[Heuristic.pas:49-95]`, `[Heuristic.pas:168-189]()`

---

# Page: Decompiler

# Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)
- [Def_decomp.pas](Def_decomp.pas)
- [Def_know.pas](Def_know.pas)

</details>



The decompiler engine of IDR translates low-level x86 assembly instructions into readable, structured high-level Pascal source code. Operating on individual procedures, it analyzes control flow, tracks register and stack states, resolves local and global variables, and rebuilds high-level language constructs such as loops, conditionals, and exception handling blocks.

---

## Decompiler Architecture Overview

The translation pipeline is split across two primary classes defined in `Decompiler.pas`: `TDecompiler`, which handles instruction-by-instruction simulation and pass execution `[Decompiler.pas:103-167]()`, and `TDecompileEnv`, which manages the overall compilation environment, variable naming, body text generation, and basic block/jump (BJL) sequencing `[Decompiler.pas:49-101]()`.

```mermaid
graph TD
    sub:Engine["Analysis Pipeline"]
    sub:Classes["Code Entities"]
    
    sub:Engine --> sub:Classes
    
    sub:Classes --> TDecompiler["TDecompiler (Decompiler.pas:103)"]
    sub:Classes --> TDecompileEnv["TDecompileEnv (Decompiler.pas:49)"]
    sub:Classes --> TLoopInfo["TLoopInfo (Decompiler.pas:27)"]
    sub:Classes --> TItem["TItem (Def_decomp.pas:91)"]
    
    TDecompiler -->|"Simulates code"| TDecompileEnv
    TDecompiler -->|"Manages loops"| TLoopInfo
    TDecompiler -->|"Manipulates stack"| TItem
```

Sources: `[Decompiler.pas:27-167]()`, `[Def_decomp.pas:91-104]()`

---

## Control Flow Reconstruction

Reconstructing high-level control flow from raw x86 jumps and conditional branches is handled through Basic Block and Jump (BJL) analysis, loop detection algorithms, and specialized block parsers for `case` statements and `try/finally/except` exception structures. 

For full technical details on branch sequence analysis, pattern matching, loop identification, and exception block reconstruction, see [Control Flow Reconstruction (BJL, Loops, Case, Try)](#2.2.1).

Sources: `[Decompiler.pas:84-100]`, `[Decompiler.pas:119-122]()`

---

## Register, Stack and RTL Call Simulation

To properly type expressions and represent variables in Pascal, the decompiler simulates the x86 register state, memory offsets, and the FPU floating-point stack (`FStack`). It maps stack frames (`ebp`-based or stack pointer-based local variables/arguments) into typed items (`TItem`) and translates standard runtime library (RTL) helper calls into equivalent Pascal language constructs.

For detailed documentation on stack contexts, FPU tracking, local variable name allocation, and RTL call translation, see [Register, Stack and RTL Call Simulation](#2.2.2).

Sources: `[Decompiler.pas:49-65]`, `[Decompiler.pas:103-167]()`

---

# Page: Control Flow Reconstruction (BJL, Loops, Case, Try)

# Control Flow Reconstruction (BJL, Loops, Case, Try)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)

</details>



## Purpose and Scope
This section details the control flow reconstruction subsystem within the IDR (Interactive Delphi Reconstructor) decompiler engine. It covers the analysis of jump structures (`BJL` - Branch-Jump-Loop), loop detection, `case` statement reconstruction, and structured exception handling (`try/finally/except`) as implemented in `Decompiler.pas`.

---

## 1. BJL (Branch-Jump-Loop) Analysis Infrastructure

The decompiler transforms flat assembly instruction sequences into structured control flow blocks using an internal representation known as `BJL`. The core classes responsible for tracking loop boundaries, iteration variables, and control flow paths are defined in `Decompiler.pas`.

### Loop and Branch Metadata Classes
- `TForInfo`: Tracks `for` loop states, including whether a loop variable is present (`NoVar`), direction (`Down`), start/stop addresses, and variable/counter indices (`[Decompiler.pas:9-19]`).
- `TWhileInfo`: Tracks `while` loop conditions, specifically handling conditions like `while true` (`[Decompiler.pas:21-25]`).
- `TLoopInfo`: Encapsulates loop metadata (`Kind`: `'F'`, `'W'`, `'T'`, `'R'`), continue/break addresses, and inner loop constructs (`[Decompiler.pas:27-36]`).
- `TDecompileEnv`: Manages the environment context for decompilation, including lists of BJL sequences (`BJLseq`), BJL items (`BJLlist`), and recursive nesting parameters (`[Decompiler.pas:49-101]`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        LoopDetection["Loop Detection Logic"]
        BranchAnalysis["Branch Target Analysis"]
        SequenceBuilding["Control Flow Sequencing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TLoopInfo["Decompiler.pas:TLoopInfo"]
        TForInfo["Decompiler.pas:TForInfo"]
        TWhileInfo["Decompiler.pas:TWhileInfo"]
        TDecompileEnvBJL["Decompiler.pas:TDecompileEnv.BJLAnalyze"]
        GetBJLRange["Decompiler.pas:TDecompileEnv.GetBJLRange"]
        CreateSeq["Decompiler.pas:TDecompileEnv.CreateBJLSequence"]
    end

    LoopDetection --> TLoopInfo
    LoopDetection --> TForInfo
    LoopDetection --> TWhileInfo
    BranchAnalysis --> TDecompileEnvBJL
    BranchAnalysis --> GetBJLRange
    SequenceBuilding --> CreateSeq
```
*Figure 1: Mapping high-level control flow concepts to `Decompiler.pas` entities.*

Sources: `[Decompiler.pas:9-101]()`

---

## 2. Loop Detection and Reconstruction

Loop reconstruction relies on identifying backward jumps and matching them against structured loop signatures. `TDecompiler` provides methods to query loop characteristics and extract iteration parameters.

### Key Loop Reconstruction Methods
- `TDecompiler.GetLoopInfo(fromAdr:Integer):TLoopInfo`: Scans instructions starting at `fromAdr` to determine if they form a recognized loop structure (`[Decompiler.pas:136]`).
- `TDecompiler.GetCycleFrom`: Formats the initialization or starting expression of a detected loop (`[Decompiler.pas:130]`).
- `TDecompiler.GetCycleTo`: Formats the terminating condition or bound expression of a loop (`[Decompiler.pas:132]`).
- `TDecompiler.GetCycleIdx`: Extracts loop counter and limit index references using `TDisInfo` (`[Decompiler.pas:131]`).

Sources: `[Decompiler.pas:130-136]()`

---

## 3. Case / Switch Statement Reconstruction

Delphi compilers typically generate two types of `case` statement constructs: jump tables for dense ordinal ranges (enum/integer cases) and sequence-of-conditional jumps for sparse or non-ordinal cases. IDR handles these via dedicated enumeration and general case decompilation methods.

### Case Decompilation Methods
- `TDecompiler.DecompileCaseEnum(fromAdr:Integer; Q:Integer; loopInfo:TLoopInfo):Integer`: Reconstructs enumerated or indexed jump-table `case` blocks (`[Decompiler.pas:120]`).
- `TDecompiler.DecompileGeneralCase(fromAdr, markAdr:Integer; loopInfo:TLoopInfo; Q:Integer):Integer`: Reconstructs sparse or nested conditional `case` statements (`[Decompiler.pas:121]`).
- `TDecompiler.MarkCaseEnum(fromAdr:Integer)`: Pre-marks jump table targets for enumeration cases (`[Decompiler.pas:143]`).
- `TDecompiler.MarkGeneralCase(fromAdr:Integer)`: Pre-marks block targets for general conditional `case` statements (`[Decompiler.pas:144]`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DenseSwitch["Dense Enum Jump Table"]
        SparseSwitch["Sparse Conditional Case"]
        TryFinallyBlock["Try-Finally / Except Block"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MarkEnum["Decompiler.pas:TDecompiler.MarkCaseEnum"]
        DecEnum["Decompiler.pas:TDecompiler.DecompileCaseEnum"]
        MarkGen["Decompiler.pas:TDecompiler.MarkGeneralCase"]
        DecGen["Decompiler.pas:TDecompiler.DecompileGeneralCase"]
        DecTry["Decompiler.pas:TDecompiler.DecompileTry"]
    end

    DenseSwitch --> MarkEnum
    DenseSwitch --> DecEnum
    SparseSwitch --> MarkGen
    SparseSwitch --> DecGen
    TryFinallyBlock --> DecTry
```
*Figure 2: Mapping switch and exception constructs to `TDecompiler` methods.*

Sources: `[Decompiler.pas:120-121]`, `[Decompiler.pas:143-144]()`

---

## 4. Try / Finally / Except Exception Handling

Delphi's exception handling relies on compiler-generated try-frames registered in the procedure stack frame, pointing to cleanup and exception-handler addresses.

### Exception Handling Methods
- `TDecompiler.DecompileTry(fromAdr:Integer; flags:TDecomCset; loopInfo:TLoopInfo):Integer`: Analyzes try-frame registration blocks, parsing protected code ranges, `finally` cleanup blocks, and `except` filter/handler chains (`[Decompiler.pas:122]`).

Sources: `[Decompiler.pas:122]()`

---

# Page: Register, Stack and RTL Call Simulation

# Register, Stack and RTL Call Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)
- [Def_main.pas](Def_main.pas)

</details>



## Purpose and Scope
This document details the internal mechanisms used by IDR (`Decompiler.pas` and `Def_main.pas`) to track CPU register states, manage the evaluation stack, simulate the x87 Floating Point Unit (FPU) stack, generate local variable names, and translate low-level Delphi RTL helper calls and system routines into high-level Pascal constructs.

---

## 1. Register and Stack Contexts
The decompiler tracks CPU register states across basic blocks using the `Regs` structure (alias of `RegList`) embedded in `TDecompileEnv` [Decompiler.pas:49-70] and manipulated by `TDecompiler` [Decompiler.pas:103-167].

Each register is tracked via the `RINFO` record [Def_main.pas:205-214], which stores:
- `result`: Byte flag indicating state ($0$ = nothing, $1$ = type set, $2$ = type mismatch).
- `source`: Char indicating origin (`'L'` = local variable, `'A'` = argument, `'M'` = memory, `'I'` = immediate).
- `value`: Integer immediate or offset value.
- `_type`: AnsiString representing the data type.

Evaluation stack operations are performed using `Push`, `Pop`, `FGet`, `FSet`, and `FXch` methods defined on `TDecompiler` [Decompiler.pas:123-127, 145-146]. These manage expression trees and intermediate values represented as `PItem` pointers.

Diagram: Natural Language to Code Entity Space for Register and Stack Tracking
```mermaid
graph TD
    A["ConceptualRegisterState"] -->|MappedTo| B["TDecompileEnv.RegInfo"]
    B -->|TypeDefinition| C["Regs"]
    C -->|ArrayElement| D["RINFO"]
    E["EvaluationStack"] -->|ManagedBy| F["TDecompiler.Push"]
    E -->|ManagedBy| G["TDecompiler.Pop"]
    F -->|OperatesOn| H["PItem"]
    G -->|OperatesOn| H
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `Decompiler.pas:49-70`, `Decompiler.pas:103-167`, `Def_main.pas:205-214`

---

## 2. FPU Stack Simulation
Floating-point instructions operating on the x87 hardware stack (`ST(0)` through `ST(7)`) are simulated via a dedicated floating register stack (`FStack`) and top-of-stack pointer (`_TOP_`) housed within `TDecompileEnv` and `TDecompiler` [Decompiler.pas:64, 109].

The simulation logic processes x87 instruction opcodes through `SimulateFloatInstruction` [Decompiler.pas:152] and extracts floating-point items from memory or stack frames using `GetFloatItemFromStack` [Decompiler.pas:134].

```mermaid
graph TD
    X87["x87HardwareInstruction"] -->|ProcessedBy| SFI["TDecompiler.SimulateFloatInstruction"]
    SFI -->|Updates| FST["TDecompileEnv.FStack"]
    SFI -->|Modifies| TOP["TDecompiler._TOP_"]
    TOP -->|References| ITM["PItem"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `Decompiler.pas:64`, `Decompiler.pas:109`, `Decompiler.pas:134`, `Decompiler.pas:152`

---

## 3. Local Variable Naming
Local variables and temporary allocations within a procedure stack frame are identified and named dynamically using the `TNamer` class and `GetLvarName` function [Decompiler.pas:38-45, 76].

- `TNamer` maintains a `MaxIdx` counter and a `Names` string list to ensure uniqueness among generated identifiers [Decompiler.pas:38-45].
- `MakeName(template)` generates sequential variable identifiers based on provided templates [Decompiler.pas:44].
- `GetLvarName(Ofs, _Type)` resolves stack offsets relative to the base pointer (`ebp`) into readable local variable names (e.g., `Loc_4`, `Arg_0`) linked with their inferred Delphi types [Decompiler.pas:76].

Sources: `Decompiler.pas:38-45`, `Decompiler.pas:76`

---

## 4. Translation of RTL Helper Calls and System Constructs
Delphi compiler idioms and runtime library (RTL) helper functions (such as string concatenations, dynamic array initializers, typecasts, and `Format` calls) are intercepted during instruction simulation and converted into equivalent Pascal syntax.

- `SimulateSysCall(name, procAdr, instrLen)` identifies known RTL/system procedures by name or address [Decompiler.pas:165].
- `GetSysCallAlias(AName)` maps internal RTL mangled helper names to clean Pascal equivalents [Decompiler.pas:140].
- `SimulateFormatCall` handles `SysUtils.Format` and related string-formatting routines by reconstructing argument arrays from stack pushes [Decompiler.pas:153].
- `SimulateCall` dispatches standard procedure and method calls, updating the register and stack context accordingly [Decompiler.pas:151].

Diagram: Natural Language to Code Entity Space for RTL Call Translation
```mermaid
graph TD
    RTL["RawRTLCallInstruction"] -->|InterceptedBy| SSC["TDecompiler.SimulateSysCall"]
    SSC -->|ResolvedVia| GSA["TDecompiler.GetSysCallAlias"]
    SSC -->|HandlesFormat| SFC["TDecompiler.SimulateFormatCall"]
    SSC -->|Dispatches| SC["TDecompiler.SimulateCall"]
    SC -->|Outputs| PAS["PascalConstructOutput"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `Decompiler.pas:140`, `Decompiler.pas:151`, `Decompiler.pas:153`, `Decompiler.pas:165`

---

# Page: Heuristic Pattern Matching

# Heuristic Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_disasm.pas](Def_disasm.pas)
- [EditFunctionDlg.dfm](EditFunctionDlg.dfm)
- [Heuristic.pas](Heuristic.pas)

</details>



## Purpose and Scope

The heuristic pattern matching engine, housed primarily in `[Heuristic.pas:1-37]`, is responsible for identifying Delphi-specific compiler idioms, runtime library (RTL) code generation patterns, exception handling (try/finally/except) frames, 64-bit integer operations on 32-bit x86 architectures, inline division and modulo optimizations, stack initialization loops, and package export signatures for Delphi packages (`.bpl`). 

By inspecting instruction sequences via `[Def_disasm.pas:81-107]()` (`TDisInfo`), the heuristic layer reconstructs high-level control structures that standard disassemblers render as raw branching primitives.

Sources: `[Heuristic.pas:1-37]()`, `[Def_disasm.pas:81-107]()`

---

## 1. Delphi Package (BPL) Export Detection

Delphi packages (`.bpl` files) are specialized DLLs that contain a package export table and mandatory initialization/finalization routines. The heuristic function `IsBplByExport` validates whether a loaded binary file is a valid Delphi package by mapping its Portable Executable (PE) export directory and searching for expected exported symbols.

```mermaid
graph TD
    A["UserSelectedFile"] --> B["IsBplByExport(bpl)"]
    B --> C["LoadLibraryEx(..., LOAD_LIBRARY_AS_DATAFILE)"]
    C --> D["PImageNtHeaders"]
    D --> E["IMAGE_DIRECTORY_ENTRY_EXPORT"]
    E --> F["PImageExportDirectory"]
    F --> G["Iterate Exported Functions"]
    G --> H["CheckInitialize(curName = 'Initialize')"]
    G --> I["CheckFinalize(curName = 'Finalize')"]
    G --> J["CheckPackageTable(curName = '@GetPackageInfoTable')"]
    H --> K["Result := haveInitializeFunc and haveFinalizeFunc"]
    I --> K
    J --> K
```
*Figure 1: Natural Language Space to Code Entity Space mapping for BPL validation.*

### Implementation Details

`IsBplByExport` operates without executing the library code by mapping it as a datafile (`[Heuristic.pas:124-124]()`). It reads the PE header structures (`[Heuristic.pas:128-132]()`), walks the export ordinal and name tables (`[Heuristic.pas:134-136]()`), and checks for three essential Delphi package symbols:
* `Initialize` (`[Heuristic.pas:154-154]()`)
* `Finalize` (`[Heuristic.pas:155-155]()`)
* `@GetPackageInfoTable` (`[Heuristic.pas:156-157]()`)

Sources: `[Heuristic.pas:97-165]()`

---

## 2. Exception Handling Frame Recognition (Try/Finally/Except)

Delphi compiler versions emit specific exception registration stubs on the stack and register exception handler pointers via the FS segment or specialized helper calls (such as `@HandleFinally` and `@HandleException`).

```mermaid
graph TD
    A["Disassembled Instruction Stream"] --> B["IsTryBegin(fromAdr, endAdr)"]
    A --> C["IsTryBegin0(fromAdr, endAdr)"]
    A --> D["IsTryEndPush(fromAdr, endAdr)"]
    A --> E["IsTryEndJump(fromAdr, endAdr)"]
    B --> F["Identify Try-Finally Block Boundary"]
    C --> F
    D --> G["Detect Exception Frame Teardown / Cleanup"]
    E --> G
    F --> H["Decompiler Control Flow Integration"]
    G --> H
```
*Figure 2: Exception Handling Heuristics to Decompiler Flow mapping.*

### Key Matcher Functions

* `IsTryBegin` / `IsTryBegin0`: Detects the prologue sequences where a try-block frame is pushed onto the stack or registered with the runtime exception system (`[Heuristic.pas:22-23]()`).
* `IsTryEndPush` / `IsTryEndJump`: Identifies the epilogue and jump patterns associated with exiting or cleaning up a try frame (`[Heuristic.pas:24-25]()`).
* `BranchGetPrevInstructionType`: Evaluates preceding instructions near branch targets to differentiate between normal conditional jumps, loop breaks, and finally-block jumps (`[Heuristic.pas:49-95]()`).

Sources: `[Heuristic.pas:7-37]`, `[Heuristic.pas:49-95]()`

---

## 3. Int64 Arithmetic and Comparison Matchers

Because Delphi targets 32-bit x86 environments while supporting 64-bit integers (`Int64`), the compiler generates multi-instruction sequences to simulate 64-bit comparisons, shifts, and arithmetic. The heuristic engine contains specialized analyzers to fold these sequences back into unified logical operations.

### Comparison Processing Functions

| Function Name | Purpose | Code Reference |
| :--- | :--- | :--- |
| `ProcessInt64Equality` | Recognizes 64-bit equality test sequences | `[Heuristic.pas:26-26]()` |
| `ProcessInt64NotEquality` | Recognizes 64-bit inequality test sequences | `[Heuristic.pas:27-27]()` |
| `ProcessInt64Comparison` | General 64-bit relational comparison processor | `[Heuristic.pas:28-28]()` |
| `ProcessInt64ComparisonViaStack1` | Stack-mediated 64-bit comparison variant 1 | `[Heuristic.pas:29-29]()` |
| `ProcessInt64ComparisonViaStack2` | Stack-mediated 64-bit comparison variant 2 | `[Heuristic.pas:30-30]()` |
| `IsInt64Shl` / `IsInt64Shr` | Detects 64-bit left and right shift emulation | `[Heuristic.pas:36-37]()` |

These functions scan instruction windows starting at `fromAdr`, verifying register preservation rules across high and low doubleword components (e.g., `eax`/`edx` pairs) before updating `maxAdr` and returning the byte span consumed by the idiom.

Sources: `[Heuristic.pas:26-37]()`

---

## 4. Inline RTL Helpers and Stack Initialization

Delphi frequently inlines small mathematical operations or optimizes stack preparation loops depending on compiler optimization flags (`-O+`).

### Stack Initialization Loops

The function `IsInitStackViaLoop` detects loops designed to clear or initialize local stack frames or arrays (`[Heuristic.pas:9-9]`, `[Heuristic.pas:168-189]()`):

```pascal
Function IsInitStackViaLoop (fromAdr, toAdr:Integer):Integer;
```

It walks the instruction stream between `fromAdr` and `toAdr`, tracking `push` (`[Heuristic.pas:184-188]()`) and stack adjustment opcodes to determine the total stack footprint initialized by the loop construct.

### Inline Div/Mod Recognition

* `IsInlineDiv`: Recognizes compiler-generated magic multiplier sequences used to replace costly integer division (`idiv`) instructions with multiplication and bit shifting (`[Heuristic.pas:19-19]()`).
* `IsInlineMod`: Detects inline modulo arithmetic derived from division optimizations (`[Heuristic.pas:20-20]()`).

Sources: `[Heuristic.pas:9-20]`, `[Heuristic.pas:168-189]()`

---

# Page: Binary Info Extraction and Resources

# Binary Info Extraction and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_info.pas](Def_info.pas)
- [Def_res.pas](Def_res.pas)
- [Infos.pas](Infos.pas)
- [Resources.pas](Resources.pas)

</details>



## Purpose and Scope
This section details how IDR extracts and manages binary metadata, virtual method tables (VMTs), procedure frames, and user interface resources. It covers the structural models defined in `Infos.pas` and `Def_info.pas` for maintaining symbol information, as well as the PE resource parsing, DFM stream deserialization, and form reconstruction engines implemented in `Resources.pas` and `Def_res.pas`.

---

## 1. Metadata Extraction and `Infos.pas` Architecture

The `Infos.pas` unit serves as the core metadata repository for IDR. Every symbol, address, function, and class encountered during analysis is modeled using object hierarchies rooted around `InfoRec`.

### Core Metadata Classes
*   **`InfoRec`**: Represents a generic annotated address entry in the binary. It tracks the item's kind (`LKind`), name (`FName`), return type (`_type`), internal bytecode/PICODE representation, cross-references (`xrefs`), VMT details (`vmtInfo`), and procedure details (`procInfo`) [Infos.pas:45-78]().
*   **`InfoVmtInfo`**: Manages class-specific metadata associated with VMTs. This includes a list of implemented interfaces (`interfaces`), sorted class fields (`fields` managed via an `TObjectList` ordered by offset using `FieldsCmpFunction`), and registered methods (`methods` stored as `PMethodRec` pointers) [Infos.pas:8-18]().
*   **`InfoProcInfo`**: Manages procedure-specific execution attributes such as calling conventions (`call_kind`), analysis flags (`flags` of type `TProcFlagSet`), stack sizing (`stackSize`, `retBytes`), base pointer offset (`bpBase`), and lists of arguments (`args`) and local variables (`locals`) [Infos.pas:20-43]().

### Metadata to Code Entity Mapping

The following diagram illustrates how reverse-engineered binary concepts map directly to the underlying object structures in `Infos.pas` and `Def_info.pas`.

```mermaid
graph TD
    InfoRec["InfoRec [Infos.pas:45]"] -->|has vmtInfo| InfoVmtInfo["InfoVmtInfo [Infos.pas:8]"]
    InfoRec -->|has procInfo| InfoProcInfo["InfoProcInfo [Infos.pas:20]"]
    InfoVmtInfo -->|contains fields| FieldInfo["FieldInfo [Infos.pas:11]"]
    InfoVmtInfo -->|contains methods| PMethodRec["PMethodRec [Def_info.pas:46]"]
    InfoProcInfo -->|contains arguments| PArgInfo["PArgInfo"]
    InfoProcInfo -->|contains locals| PLocalInfo["PLocalInfo"]
    InfoRec -->|uses kind| LKind["LKind"]
    InfoProcInfo -->|uses flags| TProcFlagSet["TProcFlagSet [Def_info.pas:7]"]

    subclass["Class Metadata"]
    subclass --> InfoVmtInfo
    subclass --> FieldInfo
    subclass --> PMethodRec

    procclass["Procedure Metadata"]
    procclass --> InfoProcInfo
    procclass --> PArgInfo
    procclass --> PLocalInfo
    procclass --> TProcFlagSet
```
*Sources: [Infos.pas:8-78](), [Def_info.pas:7-61]()*

---

## 2. PE Resource Parsing and Form Reconstruction (`Resources.pas`)

IDR parses compiled Delphi form (.dfm) resources embedded within the PE binary. This allows users to inspect form layouts, component properties, and event handlers visually.

### Resource and Form Structures
*   **`TResourceInfo`**: Manages the collection of form resources discovered in the PE file. It provides methods to enumerate resources (`EnumResources`), query forms by class or name (`GetFormByClassName`, `GetFormIdx`), and maintain component alias tables (`InitAliases`) [Resources.pas:31-52]().
*   **`TDfm`**: Represents an individual form resource. It holds the raw memory stream (`MemStream`), form open state (`Open`), form flags (`Flags`), component lists (`Components`), event bindings (`Events`), and a reference to its parent form (`ParentDfm`) [Resources.pas:14-29]().
*   **`IdrDfmLoader`**: A specialized component loader that extends Delphi's streaming mechanism to handle missing component classes, broken method links, and custom property evaluation [Resources.pas:109-131](). It overrides reader error handlers and method-resolution hooks (`FindMethod`, `FindComponentClass`) to link UI events back to reconstructed disassembly addresses [Resources.pas:120-123]().
*   **`IdrDfmForm`**: A dynamic VCL form container (`TForm`) generated at runtime to mirror the target application's dialogs and windows [Resources.pas:73-107](). It supports interactive inspection, shortcut handling, and context menus to jump directly to event handlers in the disassembler view [Resources.pas:78-91]().

### DFM Loading and Component Resolution Pipeline

```mermaid
graph TD
    PE["PE Binary Resources"] -->|EnumResources| TResourceInfo["TResourceInfo [Resources.pas:31]"]
    TResourceInfo -->|Creates| TDfm["TDfm [Resources.pas:14]"]
    TDfm -->|MemStream| IdrDfmLoader["IdrDfmLoader [Resources.pas:109]"]
    IdrDfmLoader -->|FindComponentClass| RegClasses["RegClasses Array [Resources.pas:160]"]
    IdrDfmLoader -->|FindMethod| MethodAddr["Disassembled Method Address"]
    IdrDfmLoader -->|Builds| IdrDfmForm["IdrDfmForm [Resources.pas:73]"]
    IdrDfmForm -->|Displays| IdrDfmDefaultControl["IdrDfmDefaultControl [Resources.pas:133]"]
```
*Sources: [Resources.pas:14-52](), [Resources.pas:73-160]()*, 

---

## 3. Data Structures and Definitions (`Def_info.pas`, `Def_res.pas`)

Supporting structures govern low-level tracking of procedure attributes and component metadata.

### Procedure Flags and Method Records (`Def_info.pas`)
Procedures are characterized by `TProcFlag` bitsets that denote whether a function is a published member (`PF_PUBLISHED`), a class method (`PF_METHOD`), virtual (`PF_VIRTUAL`), dynamic (`PF_DYNAMIC`), or an event handler (`PF_EVENT`) [Def_info.pas:7-24](). The `MethodRec` structure captures abstract status, method type (`kind` as `'M'`, `'V'`, or `'D'`), ID/offset, call address, and name [Def_info.pas:46-52]().

### Component and Event Metadata (`Def_res.pas`)
The `Def_res.pas` unit defines lightweight records describing component properties and events:
*   **`ComponentInfo`**: Tracks whether a component is inherited (`Inherit`), has a glyph property (`HasGlyph`), along with its name, class name, and associated events list [Def_res.pas:33-40]().
*   **`EventInfo`**: Pairs an event property name (e.g., `OnClose`) with its resolved handler procedure name (`CloseBtnClick`) [Def_res.pas:27-30]().
*   **`RegClassInfo`**: Maps VCL persistent classes to their string identifiers for dynamic instantiation during DFM stream parsing [Def_res.pas:21-25]().

### Component and Event Entity Flow

```mermaid
graph TD
    DefRes["Def_res.pas Data Types"] --> CompInfo["ComponentInfo [Def_res.pas:33]"]
    DefRes --> EvInfo["EventInfo [Def_res.pas:27]"]
    DefRes --> RegClass["RegClassInfo [Def_res.pas:21]"]
    
    CompInfo -->|contains| EvInfo
    RegClass -->|registered in| ResourcesPas["Resources.pas (RegClasses)"]
    ResourcesPas -->|instantiates| IdrDfmForm["IdrDfmForm [Resources.pas:73]"]
```
*Sources: [Def_res.pas:21-41](), [Resources.pas:73-160]()*

---

# Page: Knowledge Base

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_decomp.pas](Def_decomp.pas)
- [Def_know.pas](Def_know.pas)
- [KBViewer.dfm](KBViewer.dfm)
- [KBViewer.pas](KBViewer.pas)
- [KnowledgeBase.pas](KnowledgeBase.pas)

</details>



## Purpose and Scope

The Knowledge Base subsystem provides external signature databases, structural definitions, and pattern matching routines for IDR (Interactive Delphi Reconstructor). Implemented primarily in `KnowledgeBase.pas` and supported by data schemas in `Def_know.pas`, this engine loads precompiled `.kb` files to identify Delphi runtime library (RTL), Visual Component Library (VCL), and third-party library functions, types, constants, variables, and resource strings. The companion UI form `KBViewer.pas` enables interactive exploration, side-by-side comparison, and fuzzy matching of reconstructed binary routines against known knowledge base entries.

---

## 1. Knowledge Base File Format and `MKnowledgeBase`

The core component responsible for parsing and interacting with knowledge base files is the `MKnowledgeBase` class. It manages memory-mapped or stream-based access to `.kb` archives, exposing lookup functions for modules, types, procedures, and constants.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|  "External KB Archive" ---> "Module & Procedure Signatures"     |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|  [KnowledgeBase.pas:8-92](MKnowledgeBase)                       |
|  ├── [KnowledgeBase.pas:103-134](CheckKBFile)                   |
|  ├── [KnowledgeBase.pas:136-175](Open)                          |
|  └── [Def_know.pas:114-123](TKBsection)                         |
+-----------------------------------------------------------------+
```

### File Header and Initialization

When `MKnowledgeBase.Open` is invoked, it validates the file signature and version using `CheckKBFile`. Supported formats include legacy `IDD Knowledge Base File` (v1) and modern `IDR Knowledge Base File` (v2) [KnowledgeBase.pas:103-134]().

```pascal
Function MKnowledgeBase.CheckKBFile:Boolean;
var
  isMSIL:Boolean;
  delphiVer:Integer;
  crc,kbVer:Integer;
  signature:String[24];
  description:Array[1..256] of Char;
...
```

Once verified, the parser reads the section offsets table from the end of the stream, populating offset arrays for modules, constants, types, variables, resource strings, and procedures [KnowledgeBase.pas:151-175]().

Sources: `[KnowledgeBase.pas:8-175](), [Def_know.pas:114-123]()`

---

## 2. Data Structures and Schema Definitions (`Def_know.pas`)

The `Def_know.pas` unit defines the record layouts and enumeration sets that mirror the serialized format of the knowledge base tables (`ModuleDataTable`, `ConstDataTable`, `TypeDataTable`, `VarDataTable`, `ResStrDataTable`, and `ProcDataTable`).

### Section Categorization

The knowledge base is partitioned into distinct logical sections represented by `TKBsection` and `TKBset`:

```pascal
  TKBsection = (
    KB_CONST_SECTION,   // 1
    KB_TYPE_SECTION,    // 2
    KB_VAR_SECTION,     // 4
    KB_RESSTR_SECTION,  // 8
    KB_PROC_SECTION     // 16
  );
  TKBset = set of TKBsection;
```

### Information Flags and Record Metadata

IDR uses `TInfoFlags` to track which parts of a class or procedure definition have been successfully extracted or validated:

```pascal
  TInfoFlags = (
    INFO_DUMP,     // 1
    INFO_ARGS,     // 2
    INFO_LOCALS,   // 4
    INFO_FIELDS,   // 8
    INFO_PROPS,    // 16
    INFO_METHODS,  // 32
    INFO_ABSNAME   // 64
  );
  TInfoFlagSet = set of TInfoFlags;
```

Additional structural types include `OffsetInfo` for array indexing, `FixupInfo` for relocation management within procedure dumps, and `FieldInfo`, `PropInfo`, `MethodInfo`, `ArgInfo`, and `LocalInfo` for detailed RTTI and symbol recovery [Def_know.pas:125-193]().

Sources: `[Def_know.pas:103-211]()`

---

## 3. Signature Query and Fuzzy Matching Engine

`MKnowledgeBase` implements robust lookup and matching routines to bridge raw binary sequences or imported symbols with structured type information.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|  "Find Procedure Signature" ---> "Fuzzy Code Match"             |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|  [KnowledgeBase.pas:23-52](MKnowledgeBase Query APIs)           |
|  ├── [KnowledgeBase.pas:37-39](GetProcIdx)                      |
|  ├── [KnowledgeBase.pas:43-44](GetProcInfo)                     |
|  └── [KnowledgeBase.pas:48](ScanCode)                           |
+-----------------------------------------------------------------+
```

### Key Lookup APIs

*   `GetModuleID(ModuleName: PAnsiChar): WORD` [KnowledgeBase.pas:24]() — Retrieves internal module identifier by name.
*   `GetProcIdx(ModuleID: Word; ProcName, code: PAnsiChar): Integer` [KnowledgeBase.pas:38-39]() — Resolves procedure indexes utilizing name and binary signature hashing.
*   `ScanCode(code: PAnsiChar; var CodeFlags: array of TCflagSet; CodeSz:Integer; pInfo: PMProcInfo): Integer` [KnowledgeBase.pas:48]() — Performs fuzzy or exact matching of compiled machine code against known procedure dumps in the knowledge base.
*   `GetProcInfo(...)` [KnowledgeBase.pas:43-44]() — Populates `MProcInfo` structures containing local variables, arguments, and relocation fixups.

Sources: `[KnowledgeBase.pas:23-52]()`

---

## 4. KB Viewer Interface (`KBViewer.pas`)

The `TFKBViewer` form provides a visual interface for inspecting knowledge base entries side-by-side with IDR's current disassembly workspace.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|  "KB Comparison Tool" ---> "Apply Matched Signature"            |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|  [KBViewer.pas:10-45](TFKBViewer)                               |
|  ├── [KBViewer.pas:63-200](ShowCode)                            |
|  └── [KBViewer.pas:212-228](btnOkClick)                         |
+-----------------------------------------------------------------+
```

### Visual Inspection and Code Synchronization

`TFKBViewer` maintains two primary listboxes: `lbIDR` (displaying workstation disassembly) and `lbKB` (displaying knowledge base disassembly with resolved fixups) [KBViewer.dfm:28-62]().

```pascal
Procedure TFKBViewer.ShowCode (adr:Integer; idx:Integer);
var
  outfixup:Boolean;
  n, m, wid, maxwid, row:Integer;
  firstProcIdx, lastProcIdx:Integer;
...
```

*   `ShowCode` renders instruction streams, parses fixup records (`pInfo.FixupNum`), and correlates jump targets and external calls [KBViewer.pas:63-200]().
*   `btnOkClick` applies the selected knowledge base procedure profile, argument names, and type definitions back into the active IDR project database [KBViewer.pas:212-228]().

Sources: `[KBViewer.pas:10-228](), [KBViewer.dfm:1-213]()`

---

# Page: Background Threads

# Background Threads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_thread.pas](Def_thread.pas)
- [Threads.pas](Threads.pas)

</details>



## Purpose and Scope

The background threads subsystem manages asynchronous binary analysis passes, heuristic extraction, and UI synchronization in IDR (Interactive Delphi Reconstructor). Implemented primarily in `Threads.pas` and supported by protocol definitions in `Def_thread.pas`, `TAnalyzeThread` offloads heavy analysis operations from the VCL main thread [Threads.pas:8-53](). It communicates progress and triggers UI updates safely using Windows messaging (`WM_UPDANALYSISSTATUS`) to prevent deadlocks and maintain a responsive user interface during complex binary parsing [Threads.pas:191-197]().

Sources: `Threads.pas:1-53`, `Def_thread.pas:1-28`

---

## Core Classes and Data Structures

The background analysis architecture relies on a specialized thread class and a set of shared operational constants and communication records.

### `TAnalyzeThread`
`TAnalyzeThread` inherits from Delphi's `TThread` class [Threads.pas:8]() and operates at a lower priority (`tpLower`) to ensure the interactive user interface remains responsive [Threads.pas:86]().

* **Fields**: 
  * `mainForm`: References the main workstation window instance (`TFMain`) [Threads.pas:10]().
  * `all`: Boolean flag determining whether a full analysis pipeline or a partial pass (e.g., refreshing class viewers) is executed [Threads.pas:50]().
  * `ReturnValue`: Stores the completion status or last executed analysis step index [Threads.pas:51]().
* **Constructor**: `Create(AForm: TFMain; AllValues: Boolean)` initializes the thread in a suspended state (`Create(True)`) and assigns the priority and form reference [Threads.pas:83-89]().

### Thread Operational Constants and Records (`Def_thread.pas`)
Communication between the background thread and `TFMain` is governed by definitions in `Def_thread.pas`:
* `LAST_ANALYZE_STEP`: Defined as `19`, marking the final sequential phase of binary analysis [Def_thread.pas:6]().
* `ThreadAnalysisOperation`: An enumeration defining UI update commands such as `taStartPrBar`, `taUpdatePrBar`, `taUpdateStBar`, `taUpdateUnits`, `taUpdateRTTIs`, `taUpdateVmtList`, `taUpdateStrings`, `taUpdateCode`, `taUpdateXrefs`, `taUpdateShortClassViewer`, `taUpdateClassViewer`, `taUpdateBeforeClassViewer`, and `taFinished` [Def_thread.pas:9-15]().
* `ThreadAnalysisData`: A record structure holding progress bar steps (`pbSteps`) and status text (`sbText`) passed via message parameters [Def_thread.pas:17-21]().

```
+-----------------------------------------------------------------+
|                        Def_thread.pas                           |
|  - LAST_ANALYZE_STEP = 19                                       |
|  - ThreadAnalysisOperation (taStartPrBar, taFinished, etc.)     |
|  - ThreadAnalysisData (pbSteps, sbText)                         |
+-----------------------------------------------------------------+
                                ^
                                | uses
+-----------------------------------------------------------------+
|                         Threads.pas                             |
|  - TAnalyzeThread = class(TThread)                              |
|    * mainForm: TFMain                                           |
|    * Execute()                                                  |
|    * StartProgress() / UpdateProgress() / StopProgress()        |
+-----------------------------------------------------------------+
```

Sources: `Threads.pas:8-53`, `Def_thread.pas:1-28`

---

## Analysis Execution Pipeline

The core logic of `TAnalyzeThread` resides in its overridden `Execute` method [Threads.pas:48](). When `all` is true, it executes a sequential 19-step analysis pipeline [Threads.pas:96-186](). If `all` is false, it skips directly to refreshing the class viewer [Threads.pas:188-190]().

### Step-by-Step Analysis Workflow

```mermaid
graph TD
    Start["TAnalyzeThread.Execute"] --> CheckAll{"all flag set?"}
    CheckAll -->|False| FillClasses["FillClassViewer / UpdateClassViewer"]
    CheckAll -->|True| Step1["1. StrapSysProcs & EP Update"]
    Step1 --> Step2["2. FindRTTIs & UpdateUnits (Delphi != 2)"]
    Step2 --> Step3["3. FindVMTs / FindVMTs2 & UpdateVmtList"]
    Step3 --> Step4["4. StrapVMTs"]
    Step4 --> Step5["5. ScanCode"]
    Step5 --> Step6["6. ScanVMTs & ShortClassViewer"]
    Step6 --> Step7["7. ScanConsts"]
    Step7 --> Step8["8. ScanGetSetStoredProcs"]
    Step8 --> Step9["9. FindStrings"]
    Step9 --> Step10["10. AnalyzeCode1 & Xrefs"]
    Step10 --> Step11["11. ScanCode1"]
    Step11 --> Step12["12. PropagateClassProps"]
    Step12 --> Step13["13. FindTypeFields"]
    Step13 --> Step14["14. FindPrototypes"]
    Step14 --> Step15["15. AnalyzeCode2 (true) & Strings"]
    Step15 --> Step16["16. AnalyzeDC"]
    Step16 --> Step17["17. AnalyzeCode2 (false)"]
    Step17 --> Step18["18. AnalyzeDC (Pass 2)"]
    Step18 --> Step19["19. AnalyzeCode2 (final) & BeforeClassViewer"]
    Step19 --> FillClasses
    FillClasses --> NotifyFinished["PostMessage(WM_UPDANALYSISSTATUS, taFinished)"]
```
Sources: `Threads.pas:93-197`

### Execution Pass Details
1. **System Procedures & Entry Point**: Calls `StrapSysProcs` and sets `CurProcAdr := EP`, updating the code view [Threads.pas:99-102]().
2. **RTTI Discovery**: If `DelphiVersion <> 2`, invokes `FindRTTIs` and updates unit information [Threads.pas:104-109]().
3. **VMT Scanning**: Branches based on Delphi version; calls `FindVMTs2` for Delphi 2 or `FindVMTs` for later versions, updating VMT lists, RTTIs, and code viewers [Threads.pas:111-116]().
4. **VMT Strapping**: Executes `StrapVMTs` to link virtual method tables [Threads.pas:118-120]().
5. **Code Scanning**: Runs `ScanCode` and `ScanVMTs`, populating initial class viewers [Threads.pas:122-130]().
6. **Constants & Properties**: Scans constants (`ScanConsts`) and getter/setter/stored property accessor procedures (`ScanGetSetStoredProcs`) [Threads.pas:132-137]().
7. **Strings and Deep Analysis**: Locates string constants (`FindStrings`), performs iterative code analysis passes (`AnalyzeCode1`, `ScanCode1`, `AnalyzeCode2`), propagates class properties (`PropagateClassProps`), and resolves type fields and prototypes (`FindTypeFields`, `FindPrototypes`) [Threads.pas:139-175]().
8. **Directives & Finalization**: Runs data/code analysis cleanup passes (`AnalyzeDC`) and finalizes with `UpdateBeforeClassViewer` [Threads.pas:168-185]().
9. **Completion**: Upon finishing or catching exceptions, it posts a completion message to the UI [Threads.pas:191-197]().

Sources: `Threads.pas:93-197`

---

## UI Synchronization and Progress Reporting

Because VCL controls are not thread-safe, `TAnalyzeThread` avoids direct modification of UI components. Instead, it uses Win32 messaging (`SendMessage` and `PostMessage`) targeted at `mainForm.Handle` [Threads.pas:195-220]().

### Progress Tracking Methods
* `StartProgress(pbMaxCount: Integer, sbText: AnsiString): Integer`: Calculates step sizes (scaling dynamically if `pbMaxCount > PB_MAX_STEPS`) and sends `taStartPrBar` with a allocated `ThreadAnalysisData` pointer via `SendMessage` [Threads.pas:199-223]().
* `UpdateProgress()`: Checks termination status and sends `taUpdatePrBar` to increment the progress bar [Threads.pas:225-228]().
* `StopProgress()`: Sends update signals and checks if the thread has received a termination request, raising an exception if terminated [Threads.pas:230-235]().

### Thread-to-UI Communication Flow

```mermaid
sequenceDiagram
    participant Thread as TAnalyzeThread (Threads.pas)
    participant WinAPI as Win32 Message Queue
    participant Form as TFMain (Main.pas)

    Thread->>WinAPI: SendMessage(WM_UPDANALYSISSTATUS, taStartPrBar, Ptr(Data))
    WinAPI->>Form: Dispatches message to TFMain window proc
    Form->>Form: Initializes progress bar & text
    
    loop Analysis Iteration
        Thread->>WinAPI: SendMessage(WM_UPDANALYSISSTATUS, taUpdatePrBar, 0)
        WinAPI->>Form: Updates progress indicator
    end

    Note over Thread,Form: Final completion must be asynchronous to prevent deadlocks
    Thread->>WinAPI: PostMessage(WM_UPDANALYSISSTATUS, taFinished, 0)
    WinAPI->>Form: Handles final cleanup & unlocks UI
```
Sources: `Threads.pas:191-235`

Sources: `Threads.pas:1-3836`, `Def_thread.pas:1-31`

---

# Page: Core Data Model and Utilities

# Core Data Model and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_main.pas](Def_main.pas)
- [Misc.pas](Misc.pas)

</details>



The core data model and utilities layer provides shared type definitions, analysis flags, foundational enumerations, and a robust library of global helper routines that underpin all analysis engines, decompilers, and the VCL user interface shell of IDR [Misc.pas:1-132](), [Def_main.pas:1-122](). 

---

## 3.1 Definition Units (`Def_*`)

The definition units establish the universal vocabulary and metadata structures used across the entire IDR codebase [Def_main.pas:1-221](). At the heart of this system is the `LKind` enumeration, which classifies every recognized Delphi data type—from primitive integers and strings to complex constructs like classes, dynamic arrays, variants, and interfaces [Def_main.pas:24-76](). Accompanying `LKind` is the `TCFlags` set, which flags code blocks, data boundaries, procedure prologues/epilogues, exception handling regions (`cfTry`, `cfFinally`, `cfExcept`), and control flow structures [Def_main.pas:78-112](). Additional structures define binary metadata, including export/import records, segment maps, VMT layouts, and unit headers (`UnitRec`) [Def_main.pas:130-180]().

For deep technical details, structural layouts, and version-specific tables, see [Definition Units (Def_*)](#3.1).

Title: Definition Units Entity Mapping
```mermaid
graph TD
    DefMain["Def_main.pas"] --> LKindEnum["LKind Type System"]
    DefMain --> TCFlagsSet["TCFlags Analysis Flags"]
    DefMain --> StructRecs["Structural Records"]
    
    LKindEnum --> IkTypes["ikInteger, ikClass, ikRecord, ikUString"]
    TCFlagsEnum --> CfFlags["cfCode, cfProcStart, cfTry, cfLoop"]
    StructRecs --> UnitRecStruct["UnitRec (Address Ranges & Names)"]
    StructRecs --> TypeRecStruct["TypeRec (Kind & Adr Bindings)"]
    StructRecs --> ExportStruct["ExportNameRec & ImportNameRec"]
```
*Sources: [Def_main.pas:1-180]()*

---

## 3.2 Misc Helper API

The miscellaneous helper API, centralized primarily within `Misc.pas`, exposes hundreds of global functions responsible for address translation, string formatting, record field resolution, register comparison, and instruction graph navigation [Misc.pas:11-114](). Functions such as `Adr2Pos` and `Pos2Adr` translate between raw file offsets and virtual memory addresses, while type-resolution utilities (`GetRecordField`, `GetTypeKind`, `GetClassField`) query type hierarchies and offset layouts [Misc.pas:15-17](), [Misc.pas:79](), [Misc.pas:112-114](). It also provides robust stack/register context helpers and instruction traversal routines (`GetNearestUpInstruction`, `GetNearestDownInstruction`) that aid both the decompiler and the disassembler layers [Misc.pas:51-57](), [Misc.pas:72-73]().

For detailed function signatures, argument parsing specifications, and navigation workflows, see [Misc Helper API](#3.2).

Title: Misc Helper API Entity Mapping
```mermaid
graph TD
    MiscPas["Misc.pas Utility API"] --> AddrTrans["Address Translation"]
    MiscPas --> TypeResolvers["Type & Field Resolution"]
    MiscPas --> InstNav["Instruction Navigation"]
    
    AddrTrans --> AdrFuncs["Adr2Pos and Pos2Adr"]
    TypeResolvers --> FieldFuncs["GetRecordField, GetClassField, GetTypeKind"]
    InstNav --> NavFuncs["GetNearestUpInstruction and GetNearestDownInstruction"]
```
*Sources: [Misc.pas:11-114]()*

---

## 3.3 Low-level Text and Scan Helpers

Low-level text parsing and file-handling utilities handle C-style string tokenization, formatting (`Scanf`/`Scanf_c`), and drag-and-drop file ingestion support (`UFileDropper`). These routines are frequently invoked during project workspace initialization, symbol importing, and KB signature parsing where fast, lightweight text manipulation is required without heavy VCL overhead.

For comprehensive parsing rules, helper implementation details, and drop-target integration, see [Low-level Text and Scan Helpers](#3.3).

*Sources: [Misc.pas:128-131]()*

---

# Page: Definition Units (Def_*)

# Definition Units (Def_*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Def_decomp.pas](Def_decomp.pas)
- [Def_info.pas](Def_info.pas)
- [Def_know.pas](Def_know.pas)
- [Def_main.pas](Def_main.pas)

</details>



## Purpose and Scope

The definition units (`Def_main.pas`, `Def_decomp.pas`, `Def_know.pas`, and `Def_info.pas`) establish IDR's core type system, analysis flag bitmasks, decompiler structures, knowledge base schemas, and procedural/class record layouts. These units act as the foundational contract shared across the disassembler, decompiler, analysis engine, and VCL user interface.

Sources: `[Def_main.pas:1-221]`, `[Def_decomp.pas:1-153]`, `[Def_know.pas:1-211]`, `[Def_info.pas:1-67]`

---

## 1. Type System (`LKind`)

The type system is anchored by the `LKind` enumeration defined in `Def_main.pas`. It maps raw Delphi RTTI type kinds and internal pseudotypes to a unified representation used throughout binary analysis and decompilation.

```
+-----------------------------------------------------------------------+
|                    LKind Type System (Def_main.pas)                   |
+-----------------------------------------------------------------------+
| Primitive & Basic: ikInteger, ikChar, ikEnumeration, ikFloat, ikInt64 |
| Strings & Variants: ikString, ikLString, ikWString, ikUString, ikVariant|
| Complex & OO: ikClass, ikInterface, ikRecord, ikArray, ikDynArray     |
| Internal / Pseudo: ikVMT, ikRefine, ikSwitch, ikCase, ikTry, ikLoc    |
+-----------------------------------------------------------------------+
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for `LKind` types.*

### Key Classifications
* **Primitive Types**: `ikInteger`, `ikChar`, `ikEnumeration`, `ikFloat`, `ikInt64` (`[Def_main.pas:26-29,41]()`).
* **String Types**: `ikString` (ShortString), `ikLString` (AnsiString), `ikWString` (WideString), `ikUString` (UnicodeString), `ikCString`, `ikWCString` (`[Def_main.pas:30-36,44,53-54]()`).
* **Object-Oriented Types**: `ikClass`, `ikInterface`, `ikMethod`, `ikClassRef`, `ikProcedure` (`[Def_main.pas:32-33,40,46-48]()`).
* **Internal Analysis Types**: `ikVMT`, `ikRefine`, `ikSwitch`, `ikCase`, `ikExceptHandler`, `ikDataLink` (`[Def_main.pas:57,59,67,70-73]()`).

Sources: `[Def_main.pas:24-76]`

---

## 2. Analysis Flags (`TCFlags`)

Binary analysis passes track state, structural boundaries, and instruction properties using the `TCFlags` bit set (`TCflagSet`), backed by `FlagArr` arrays (`[Def_main.pas:78-114]()`).

```
+-----------------------------------------------------------------------+
|                   TCFlags Analysis Bitmask (Def_main.pas)             |
+-----------------------------------------------------------------------+
| Instruction / Basic: cfCode, cfData, cfImport, cfCall, cfInstruction  |
| Analysis Passes:     cfPass0, cfPass1, cfPass2, cfPass                |
| Control Flow / Try:  cfTry, cfFinally, cfExcept, cfLoop, cfSwitch     |
| Structural VMT:      cfVTable, cfRTTI, cfProcStart, cfProcEnd         |
+-----------------------------------------------------------------------+
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for `TCFlags` pass tracking.*

### Major Flag Groups
* **Memory & Instruction Categories**: `cfCode`, `cfData`, `cfImport`, `cfCall`, `cfInstruction`, `cfExport` (`[Def_main.pas:80-83,101,111]()`).
* **Analysis Pass Markers**: `cfPass0` (initial analysis), `cfPass1` (secondary analysis), `cfPass2`, `cfPass` (`[Def_main.pas:88,91,100,102]()`).
* **Exception & Control Flow Blocks**: `cfTry`, `cfFinally`, `cfExcept`, `cfLoop`, `cfSwitch`, `cfETable` (`[Def_main.pas:90,92,104-107]()`).

Sources: `[Def_main.pas:78-114]`

---

## 3. Decompiler Data Structures (`Def_decomp.pas`)

`Def_decomp.pas` defines structures for control flow expression tracking, condition codes, precedence levels, and register context simulation during decompilation.

### Precedence and Operational Flags
* **Precedence Constants**: `PRECEDENCE_ATOM` (24), `PRECEDENCE_UNARY` (16), `PRECEDENCE_MULT` (15), `PRECEDENCE_ADD` (14), `PRECEDENCE_CMP` (9), `PRECEDENCE_NOT` (6) (`[Def_decomp.pas:35-41]()`).
* **Branch-Jump-Label (BJL) States**: `TBJLInfo` holds branch attributes (`state`, `bcnt`, `address`, `dExpr`, `iExpr`, `result`) (`[Def_decomp.pas:65-72]()`).
* **Register Context**: `DContext` saves general and floating-point register states (`gregs`, `fregs`, `fregsd`) across addresses (`[Def_decomp.pas:134-140]()`).

Sources: `[Def_decomp.pas:6-140]`

---

## 4. Knowledge Base and Metadata Structures (`Def_know.pas`)

`Def_know.pas` declares schemas for persistent knowledge base sections (Constants, Types, Variables, Resource Strings, Procedures) and object field/property/method records.

### Metadata Record Definitions
* **`FieldInfo`**: Class/record field metadata including `Scope` (private/protected/public/published), `Offset`, `_Case`, `Name`, `_Type`, and code reference lists (`xrefs`) (`[Def_know.pas:143-154]()`).
* **`PropInfo`**: Property definition tracking getter/setter names and storage rules (`[Def_know.pas:157-166]()`).
* **`ArgInfo` / `LocalInfo`**: Stack and register argument layouts, variable sizes, and type definitions (`[Def_know.pas:176-192]()`).
* **`XrefRec`**: Cross-reference tracking (`_type`, `adr`, `offset`) (`[Def_know.pas:194-199]()`).

Sources: `[Def_know.pas:100-211]`

---

## 5. Procedure and Method Records (`Def_info.pas`)

`Def_info.pas` houses low-level procedure flags (`TProcFlag`), method identification records (`MethodRec`), and pseudo-code instruction descriptors (`PICODE`).

```
+-----------------------------------------------------------------------+
|                    Procedure & Method Info (Def_info.pas)             |
+-----------------------------------------------------------------------+
| TProcFlag: PF_PUBLISHED, PF_METHOD, PF_BPBASED, PF_VIRTUAL, PF_DYNAMIC|
| MethodRec: _abstract, kind ('M','V','D'), id, address, name            |
| PICODE:    Op (OP_COMMENT, OP_CALL), Offset, Name                     |
+-----------------------------------------------------------------------+
```

### Key Structures
* **`TProcFlag`**: Procedure attribute bit flags including `PF_PUBLISHED`, `PF_METHOD`, `PF_BPBASED`, `PF_KBPROTO`, `PF_VIRTUAL`, `PF_DYNAMIC`, `PF_EMBED` (`[Def_info.pas:7-23]()`).
* **`MethodRec`**: Describes class methods, distinguishing virtual (`'V'`), dynamic (`'D'`), and standard methods (`'M'`) (`[Def_info.pas:46-52]()`).
* **`PICODE`**: Pseudo-instruction entry containing operation type (`Op`), field offset/address (`Offset`), and associated type name (`Name`) (`[Def_info.pas:57-61]()`).

Sources: `[Def_info.pas:1-67]`

---

# Page: Misc Helper API

# Misc Helper API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Misc.pas](Misc.pas)

</details>



## Purpose and Scope
The `Misc.pas` unit serves as the central utility library for IDR (Interactive Delphi Reconstructor). It bridges the gap between low-level binary analysis engines, memory structures, and the user interface. Its scope encompasses virtual address translation, bit-level analysis flag management, string tokenization and extraction, type/record field introspection, and instruction navigation helpers.

Sources: `[Misc.pas:1-132]()`

---

## Address and Position Translation
IDR frequently translates between virtual/image memory addresses (VAs used by the target executable) and internal linear buffer indices/positions (`_Pos`). The primary translation functions bridge these two domains.

*   `Adr2Pos(adr: Integer): Integer` — Converts a virtual memory address to an internal buffer index. `[Misc.pas:15-15]()`
*   `Pos2Adr(_Pos: Integer): Integer` — Converts an internal buffer index back into its corresponding virtual memory address. `[Misc.pas:17-17]()`
*   `IsValidCodeAdr(Adr: Integer): Boolean` — Validates whether a given address points to executable code within the loaded module. `[Misc.pas:91-91]()`
*   `IsValidImageAdr(Adr: Integer): Boolean` — Checks if an address falls within the valid memory bounds of the PE image. `[Misc.pas:93-93]()`

```mermaid
graph TD
    sub5["Natural_Language_Space"]
    sub6["Code_Entity_Space"]

    sub5 -- "VirtualAddress" --> A["Adr2Pos"]
    A -- "InternalBufferIndex" --> B["Pos2Adr"]
    sub5 -- "CodeValidation" --> C["IsValidCodeAdr"]
    sub5 -- "ImageValidation" --> D["IsValidImageAdr"]
    
    A --> E["Infos.pas"]
    B --> E
    C --> F["Def_disasm.pas"]
    D --> F

    sub6 --- A
    sub6 --- B
    sub6 --- C
    sub6 --- D
```
Sources: `[Misc.pas:15-17]`, `[Misc.pas:91-96]`, `[Misc.pas:130-131]()`

---

## Flag Management
Analysis flags track the state of instructions, procedures, and data blocks (such as whether an address has been visited, decompiled, or identified as a jump target). The `Misc.pas` unit exposes routines to query and modify `TCflagSet` bitmaps [Misc.pas:23-24](), [Misc.pas:102-104]().

*   `IsFlagSet(flag: TCflagSet; p: Integer): Boolean` — Determines if a specific analysis flag is set at position `p`. `[Misc.pas:102-102]()`
*   `SetFlag(flag: TCflagSet; p: Integer)` — Activates a flag at position `p`. `[Misc.pas:103-103]()`
*   `ClearFlag(flag: TCflagSet; p: Integer)` — Removes a flag from position `p`. `[Misc.pas:23-23]()`
*   `SetFlags(flag: TCflagSet; p, num: Integer)` — Batch-sets flags across a range of `num` items starting at `p`. `[Misc.pas:104-104]()`
*   `ClearFlags(flag: TCflagSet; p, num: Integer)` — Batch-clears flags across a range. `[Misc.pas:24-24]()`

Sources: `[Misc.pas:23-24]`, `[Misc.pas:102-104]()`

---

## String, Name, and Formatting Utilities
Delphi mangled names, type descriptors, and raw C/Pascal strings undergo normalization and tokenization via dedicated string helpers.

*   `FirstWord(const str: AnsiString; from: Integer; Last:Integer): Integer` — Locates the boundary of the first word. `[Misc.pas:12-12]()`
*   `StrTok(const str: AnsiString; Delim: TChars): AnsiString` — Tokenizes strings based on delimiter sets. `[Misc.pas:13-13]()`
*   `MakeString(p: PAnsiChar; L: Integer): AnsiString` — Constructs an `AnsiString` from a raw character pointer and length. `[Misc.pas:14-14]()`
*   `ExtractClassName(const AName: AnsiString): AnsiString` — Parses out the class identifier from a fully qualified method name. `[Misc.pas:27-27]()`
*   `ExtractProcName(const AName: AnsiString): AnsiString` — Extracts the procedure or method name without its class qualifier. `[Misc.pas:28-28]()`
*   `TransformString(str: PAnsiChar; len: Integer): AnsiString` — Sanitizes raw binary buffers into printable text representations. `[Misc.pas:108-108]()`
*   `TransformUString(codePage: Word; data: PWideChar; len: Integer): AnsiString` — Converts UTF-16 strings with specified code pages into standard IDR text strings. `[Misc.pas:109-109]()`

```mermaid
graph TD
    sub3["Natural_Language_Space"]
    sub4["Code_Entity_Space"]

    sub3 -- "MangledSymbol" --> A["ExtractClassName"]
    sub3 -- "MethodIdentifier" --> B["ExtractProcName"]
    sub3 -- "RawPAnsiChar" --> C["MakeString"]
    sub3 -- "WideCharBuffer" --> D["TransformUString"]

    A --> E["Misc.pas"]
    B --> E
    C --> E
    D --> E

    sub4 --- A
    sub4 --- B
    sub4 --- C
    sub4 --- D
```
Sources: `[Misc.pas:12-14]`, `[Misc.pas:27-30]`, `[Misc.pas:108-109]()`

---

## Type and Record Field Resolution
IDR queries RTTI and knowledge base definitions to resolve record structures, field offsets, array bounds, and class sizes.

*   `GetRecordSize(AName: AnsiString): Integer` — Returns the total byte size of a specified record type. `[Misc.pas:70-70]()`
*   `GetRecordField(ARecType: AnsiString; AOfs: Integer; Var name, _type: AnsiString): Integer` — Resolves field name and type at a given offset within a record. `[Misc.pas:113-113]()`
*   `GetClassField(const TypeName: AnsiString; Offset: Integer): FieldInfo` — Retrieves field metadata for a class instance at a specific offset. `[Misc.pas:112-112]()`
*   `GetTypeKind(AName: AnsiString; var size: Integer): LKind` — Identifies the `LKind` classification of a type along with its size. `[Misc.pas:79-79]()`
*   `GetArrayElementType(arrType: AnsiString): AnsiString` — Extracts the underlying element type name from an array type descriptor. `[Misc.pas:33-33]()`

```mermaid
graph TD
    sub1["Natural_Language_Space"]
    sub2["Code_Entity_Space"]

    sub1 -- "TypeNameAndOffset" --> A["GetRecordField"]
    sub1 -- "ClassTypeName" --> B["GetClassField"]
    sub1 -- "TypeClassification" --> C["GetTypeKind"]
    sub1 -- "ArrayTypeString" --> D["GetArrayElementType"]

    A --> E["KnowledgeBase.pas"]
    B --> E
    C --> F["Infos.pas"]
    D --> E

    sub2 --- A
    sub2 --- B
    sub2 --- C
    sub2 --- D
```
Sources: `[Misc.pas:33-36]`, `[Misc.pas:76-83]`, `[Misc.pas:112-114]()`

---

## Instruction Navigation and Code Analysis Helpers
During disassembly and decompilation, navigation helpers scan the instruction stream upstream or downstream relative to a given buffer position.

*   `GetNearestUpInstruction(fromPos: Integer): Integer` — Scans backward to locate the start of the preceding instruction. `[Misc.pas:55-55]()`
*   `GetNearestDownInstruction(fromPos: Integer): Integer` — Scans forward to the next valid instruction boundary. `[Misc.pas:51-51]()`
*   `GetNthUpInstruction(fromPos, N: Integer): Integer` — Navigates `N` instructions upward in the stream. `[Misc.pas:54-54]()`
*   `GetProcSize(fromAdr: Integer): Integer` — Calculates the total execution footprint size of a procedure starting at `fromAdr`. `[Misc.pas:65-65]()`

Sources: `[Misc.pas:50-59]`, `[Misc.pas:65-65]()`

---

# Page: Low-level Text and Scan Helpers

# Low-level Text and Scan Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scanf.pas](Scanf.pas)
- [Scanf_c.pas](Scanf_c.pas)
- [UFileDropper.pas](UFileDropper.pas)

</details>



The purpose of this page is to document the low-level text parsing, C-style formatting helpers, and shell drag-and-drop utility infrastructure located in the IDR codebase. These modules provide efficient string manipulation, numeric parsing (including custom assembly-accelerated hexadecimal, octal, and floating-point scanners), and window file-drop management.

---

## 1. C-Style Parsing and Formatting (`Scanf.pas`)

The `Scanf.pas` unit bridges C/C++ style formatted string parsing (`sscanf`, `fscanf`) and Delphi's type system, along with specialized routines for 64-bit integer conversions and thousand-separator-aware floating-point/currency conversions.

### Key Functions and Wrappers
* **`sscanf` / `fscanf`**: Provide near-compatibility with standard C `sscanf` and stream-based `fscanf` using pointer arrays [Scanf.pas:14-15](). They delegate execution to the core assembly implementation in `Scanf_c.pas`.
* **`StrDeFmt` / `DeFormat` / `DeFormatBuf`**: Formatted scan operations using `FormatBuf` syntax, utilizing local decimal and thousand separators [Scanf.pas:18-20]().
* **`int64ToStr` / `int64ToHex` / `int64ToOct`**: Handles decimal, hexadecimal, and octal conversions for `int64` (Comp) types [Scanf.pas:23-25](). Octal conversion is implemented using custom bit-shifting assembly routines [Scanf.pas:144-163]().
* **RTL Float/Currency Extensions**: `TextToFloatS`, `StrToCurrS`, `StrToFloatS`, and `StrToCurrF` handle locale-aware parsing supporting custom thousand separators and currency formats [Scanf.pas:28-33]().

```mermaid
graph TD
    A["Caller Input String / Stream"] -->|Calls| B["Scanf.pas: sscanf / fscanf / DeFormat"]
    B -->|Invokes Core Routine| C["Scanf_c.pas: Scanf_core / DeFormat_core"]
    C -->|Executes Low-level Scanners| D["Scanf_c.pas: Hex_scanner / Oct_scanner / Ext_scanner"]
    D -->|Returns Parsed Values| B
```
*Sources: [Scanf.pas:13-34](), [Scanf_c.pas:20-43]()*

---

## 2. Assembler-Level Scanners and Core Engines (`Scanf_c.pas`)

The `Scanf_c.pas` unit provides high-performance assembly implementations for token scanning, number conversion, and core state machines used by the parsing wrappers.

### Key Implementation Details
* **`Hex_scanner`**: An optimized register-level assembly scanner that processes hexadecimal input into a 64-bit accumulator (`EDI:ESI`), tracking potential overflows under range-checking compiler options (`$Q+`) [Scanf_c.pas:58-134]().
* **`Oct_scanner`**: Similar to `Hex_scanner`, it implements base-8 accumulation with shift operations (`SHLD`, `SHL`) and overflow detection [Scanf_c.pas:136-191]().
* **`Ext_scanner`**: Scans floating-point strings starting with digits or decimal points, interacting directly with the FPU stack and handling exponent shifts (`EShift`) [Scanf_c.pas:37-43]().
* **Core Drivers**: `Scanf_core`, `Scanf_stream`, and `DeFormat_core` coordinate input streams, format strings, and argument pointer bindings [Scanf_c.pas:20-30]().

```mermaid
graph TD
    A["Scanf_c.pas: Scanf_core"] -->|Evaluates Format Tokens| B["Scanf_c.pas: Hex_scanner"]
    A -->|Evaluates Format Tokens| C["Scanf_c.pas: Oct_scanner"]
    A -->|Evaluates Format Tokens| D["Scanf_c.pas: Ext_scanner"]
    B -->|Performs 64-bit Shift Accumulation| E["x86 Registers EDI:ESI"]
    C -->|Performs 64-bit Octal Accumulation| E
    D -->|Pushes Result to FPU| F["FPU Stack st(0)"]
```
*Sources: [Scanf_c.pas:20-43](), [Scanf_c.pas:58-191]()*

---

## 3. File Drop Support (`UFileDropper.pas`)

The `UFileDropper.pas` unit provides lightweight wrapper classes to manage shell drag-and-drop operations on application windows, facilitating file opening via drag-and-drop gestures.

### Classes and Roles
* **`TDragDropHelper`**: Manages window-level registration for drag-and-drop events. Its constructor enables drag acceptance via `DragAcceptFiles(wndHandle, True)` and cleans up by disabling it in the destructor [UFileDropper.pas:10-16](), [UFileDropper.pas:36-46]().
* **`TFileDropper`**: Wraps the shell `HDrop` structure passed during drop events. It provides properties and methods to query file counts (`FileCount`), individual filenames (`Files[Index]`), and the drop screen coordinate point (`DropPoint`) using WinAPI calls like `DragQueryFile` and `DragQueryPoint` [UFileDropper.pas:19-32](), [UFileDropper.pas:48-77]().

```mermaid
graph TD
    A["Windows Shell Drop Event"] -->|Sends HDrop Handle| B["UFileDropper.pas: TFileDropper.Create"]
    B -->|Queries File Count| C["UFileDropper.pas: GetFileCount"]
    B -->|Queries File Paths| D["UFileDropper.pas: GetFile"]
    B -->|Queries Drop Coordinates| E["UFileDropper.pas: GetPoint"]
    B -->|Releases HDrop Resource| F["UFileDropper.pas: TFileDropper.Destroy"]
    C -->|Calls ShellAPI| G["DragQueryFile"]
    D -->|Calls ShellAPI| G
    E -->|Calls ShellAPI| H["DragQueryPoint"]
    F -->|Calls ShellAPI| I["DragFinish"]
```
*Sources: [UFileDropper.pas:10-77]()*

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.dfm](Main.dfm)
- [Main.pas](Main.pas)

</details>



The user interface (UI) of Interactive Delphi Reconstructor (IDR) is built upon Borland Delphi's Visual Component Library (VCL). At its center is the main workstation form, `TFMain`, which coordinates binary analysis displays, hierarchical viewers, interactive editing dialogs, and auxiliary analysis tools. 

This page serves as a high-level parent overview of the IDR front-end architecture. For detailed breakdowns of specific UI subsystems, refer to the respective child pages:
- Main Form Layout and Menus: [Main Form Layout and Menus](#4.1)
- Viewers (Code, Classes, Types, Strings, Forms): [Viewers: Code, Classes, Types, Strings, Forms](#4.2)
- Editing Dialogs: [Editing Dialogs](#4.3)
- Auxiliary Dialogs and Tools UI: [Auxiliary Dialogs and Tools UI](#4.4)

```mermaid
graph TD
    UI[""TFMain Workstation Form (Main.pas)""] --> InfoPanes[""Information Panes (pcInfo)""]
    UI --> WorkArea[""Work Area Viewers (pcWorkArea)""]
    UI --> Menus[""Main & Context Menus (TMainMenu, TPopupMenu)""]
    
    InfoPanes --> Units[""vtUnit (VirtualStringTree)""]
    InfoPanes --> RTTI[""vtRTTI (VirtualStringTree)""]
    InfoPanes --> Procs[""vtProc (VirtualStringTree)""]

    WorkArea --> CodeV[""CodeViewer (tsCodeView)""]
    WorkArea --> ClassV[""ClassViewer (tsClassView)""]
    WorkArea --> StringV[""StringViewer (tsString)""]
    WorkArea --> FormV[""FormViewer (tsForms)""]
    WorkArea --> MapV[""MapViewer (tsMap)""]
```
Sources: `[Main.pas:12-195]`, `[Main.dfm:1-242]`

---

## 4.1 Main Form Layout and Menus

The primary workstation window (`TFMain`) is structured using resizable splitter panels, tabbed notebook controls (`TPageControl`), and high-performance virtual tree views (`TVirtualStringTree`). The layout divides the screen into navigation panes (`pcInfo`) on the left and active analysis workspaces (`pcWorkArea`) on the right. 

Main menu strips (`TMainMenu`) and context menus (`TPopupMenu`) provide access to project loading, disassembly navigation, search facilities, and exporter tools. The main form also maintains a Most Recently Used (MRU) project and executable history list for fast session restoration.

For full technical details on layout panes, keyboard shortcuts, and menu hierarchies, see [Main Form Layout and Menus](#4.1).

Sources: `[Main.pas:20-56]`, `[Main.dfm:1-242]`

---

## 4.2 Viewers: Code, Classes, Types, Strings, Forms

IDR provides specialized viewers tailored to Delphi binary structures:
- **CodeViewer**: Disassembly and decompilation listings rendered in `lbCode` with cross-reference panels (`lbCXrefs`, `lbSXrefs`, `lbNXrefs`) `[Main.pas:26, 58, 107, 145]`.
- **ClassViewer**: Hierarchical VMT and class browser rendered via `tvClassesFull` and `tvClassesShort` `[Main.pas:38, 60]`.
- **Type/RTTI & Name Viewers**: Fast tabular and tree displays (`vtRTTI`, `vtName`, `vtString`) backed by VirtualStringTree components `[Main.pas:179-181]`.
- **FormViewer**: Component tree and property inspection for Delphi form resources (`lbForms`) `[Main.pas:54]`.

For implementation specifics of each viewer, rendering hooks, and navigation behaviors, see [Viewers: Code, Classes, Types, Strings, Forms](#4.2).

Sources: `[Main.pas:26-61]`, `[Main.dfm:48-242]`

---

## 4.3 Editing Dialogs

Interactive modification of disassembled and reconstructed metadata is handled through dedicated modal forms and popup editors. Users can redefine function signatures, adjust return types and calling conventions, rename local variables, and modify record or class field layouts. These edits update the in-memory symbol tables and propagate changes across the decompiler and code viewers.

For details on prototype editors, field editors, and input forms, see [Editing Dialogs](#4.3).

Sources: `[Main.pas:83]`, `[Main.pas:100]`, `[Main.pas:184]`

---

## 4.4 Auxiliary Dialogs and Tools UI

Supplemental tools extend the capabilities of the core analysis engine. These include auxiliary UI dialogs such as the About box, Legend dialog for disassembly flags, Hex-to-Double floating-point converter, active process dumper, and the plugin manager interface.

For a complete breakdown of auxiliary forms, helper utilities, and plugin integration UI, see [Auxiliary Dialogs and Tools UI](#4.4).

Sources: `[Main.pas:109]`, `[Main.pas:133]`, `[Main.pas:146]`, `[Main.pas:169]`

---

```mermaid
graph TD
    User[""User Action / Event""] --> Main[""TFMain (Main.pas)""]
    Main --> CodeView[""CodeViewer (lbCode)""]
    Main --> ClassView[""ClassViewer (tvClassesFull)""]
    Main --> Dialogs[""Editing & Auxiliary Dialogs""]
    
    CodeView --> Disasm[""Disassembler Engine (Disasm.pas)""]
    ClassView --> Infos[""Metadata Engine (Infos.pas)""]
    Dialogs --> KB[""Knowledge Base (KnowledgeBase.pas)""]
```
Sources: `[Main.pas:12-195]`, `[Main.dfm:1-242]`

---

# Page: Main Form Layout and Menus

# 4.1. Main Form Layout and Menus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.dfm](Main.dfm)
- [Main.pas](Main.pas)

</details>



The `TFMain` form, defined in `Main.pas`, serves as the primary user interface for IDR. It provides a workstation-like environment with multiple panes, tabs, and menus for interacting with the loaded binary and its analysis results. This page details the layout of `TFMain`, its key visual components, and the main and popup menus available to the user.

## Main Form Layout

The `TFMain` form is structured around two main `TPageControl` components: `pcInfo` and `pcWorkArea`, separated by `TSplitter` components for resizing. A `TStatusBar` (`sb`) and `TProgressBar` (`pb`) are located at the bottom for displaying application status and progress.

### `pcInfo` Pane

The `pcInfo` `TPageControl` [Main.pas:20]() is located on the left side of the main form. It hosts several `TTabSheet` components, each providing a different view of the loaded binary's information. These tabs are primarily implemented using `TVirtualStringTree` components for efficient display of large datasets.

| Tab Sheet Name | Component Type | Purpose |
|---|---|---|
| `tsUnits` [Main.pas:21]() | `vtUnit: TVirtualStringTree` [Main.pas:178]() | Displays information about detected units. |
| `tsRTTIs` [Main.pas:22]() | `vtRTTI: TVirtualStringTree` [Main.pas:179]() | Shows Runtime Type Information (RTTI). |
| `tsNames` [Main.pas:123]() | `vtName: TVirtualStringTree` [Main.pas:180]() | Lists identified names (functions, variables, etc.). |
| `tsStrings` [Main.pas:39]() | `vtString: TVirtualStringTree` [Main.pas:181]() | Presents a list of strings found in the binary. |
| `tsMap` [Main.pas:187]() | `vtMap: TVirtualStringTree` [Main.pas:188]() | Displays a memory map of the loaded executable. |

**Diagram: `pcInfo` Pane Structure**
```mermaid
graph TD
    subgraph "TFMain (Main.pas)"
        pcInfo["pcInfo: TPageControl (Left Pane)"]
        pcInfo --> tsUnits["tsUnits: TTabSheet"]
        tsUnits --> vtUnit["vtUnit: TVirtualStringTree"]
        pcInfo --> tsRTTIs["tsRTTIs: TTabSheet"]
        tsRTTIs --> vtRTTI["vtRTTI: TVirtualStringTree"]
        pcInfo --> tsNames["tsNames: TTabSheet"]
        tsNames --> vtName["vtName: TVirtualStringTree"]
        pcInfo --> tsStrings["tsStrings: TTabSheet"]
        tsStrings --> vtString["vtString: TVirtualStringTree"]
        pcInfo --> tsMap["tsMap: TTabSheet"]
        tsMap --> vtMap["vtMap: TVirtualStringTree"]
    end
```
Sources: [Main.pas:12-188](), [Main.dfm:48-57]()

### `pcWorkArea` Pane

The `pcWorkArea` `TPageControl` [Main.pas:24]() occupies the central and right portion of the main form. It is the primary area for detailed analysis views.

| Tab Sheet Name | Component Type | Purpose |
|---|---|---|
| `tsCodeView` [Main.pas:25]() | `lbCode: TListBox` [Main.dfm:59]() | Displays disassembled code. Includes `CodePanel` [Main.dfm:88]() with navigation buttons (`bEP`, `bCodePrev`, `bCodeNext`, `bDecompile`) and a procedure name label (`lProcName`). Cross-references (`lbCXrefs`) are shown on the right. |
| `tsClassView` [Main.pas:37]() | `tvClassesFull: TTreeView` [Main.dfm:208]() | Shows a hierarchical view of classes and their members. Includes `rgViewerMode` [Main.dfm:238]() for display options. |
| `tsForms` [Main.pas:51]() | `lbForms: TListBox` [Main.dfm:53]() | Lists detected forms within the binary. |
| `tsItems` [Main.pas:73]() | `sgItems: TStringGrid` [Main.pas:74]() | Displays various items in a grid format. |
| `tsSourceCode` [Main.pas:140]() | `lbSourceCode: TListBox` [Main.pas:141]() | Presents decompiled source code. |

**Diagram: `pcWorkArea` Pane Structure**
```mermaid
graph TD
    subgraph "TFMain (Main.pas)"
        pcWorkArea["pcWorkArea: TPageControl (Work Area)"]
        pcWorkArea --> tsCodeView["tsCodeView: TTabSheet"]
        tsCodeView --> CodePanel["CodePanel: TPanel"]
        CodePanel --> bEP["bEP: TButton (Go to EP)"]
        CodePanel --> bCodePrev["bCodePrev: TButton (Prev Sub)"]
        CodePanel --> bCodeNext["bCodeNext: TButton (Next Sub)"]
        CodePanel --> bDecompile["bDecompile: TButton (Decompile)"]
        CodePanel --> lProcName["lProcName: TLabel"]
        CodePanel --> ShowCXrefs["ShowCXrefs: TPanel"]
        tsCodeView --> lbCode["lbCode: TListBox (Disassembly)"]
        tsCodeView --> lbCXrefs["lbCXrefs: TListBox (Cross-references)"]

        pcWorkArea --> tsClassView["tsClassView: TTabSheet"]
        tsClassView --> Panel1["Panel1: TPanel"]
        Panel1 --> rgViewerMode["rgViewerMode: TRadioGroup"]
        tsClassView --> tvClassesFull["tvClassesFull: TTreeView (Class Hierarchy)"]

        pcWorkArea --> tsForms["tsForms: TTabSheet"]
        tsForms --> lbForms["lbForms: TListBox"]

        pcWorkArea --> tsItems["tsItems: TTabSheet"]
        tsItems --> sgItems["sgItems: TStringGrid"]

        pcWorkArea --> tsSourceCode["tsSourceCode: TTabSheet"]
        tsSourceCode --> lbSourceCode["lbSourceCode: TListBox"]
    end
```
Sources: [Main.pas:24-182](), [Main.dfm:48-242]()

### Splitters

Two `TSplitter` components manage the resizing of the panes:
*   `SplitterH1` [Main.pas:31](): A horizontal splitter located at the bottom, separating the main work area from the status bar or other potential bottom panels. [Main.dfm:27-38]()
*   `SplitterV1` [Main.pas:32](): A vertical splitter separating the `pcInfo` pane from the `pcWorkArea` pane. [Main.dfm:39-47]()

Sources: [Main.pas:31-32](), [Main.dfm:27-47]()

## Main Menu

The `MainMenu` [Main.pas:18]() component provides access to various application functions.

**Diagram: Main Menu Structure**
```mermaid
graph TD
    MainMenu["MainMenu: TMainMenu"]
    MainMenu --> miFile["miFile: TMenuItem"]
    miFile --> miLoadFile["miLoadFile: TMenuItem"]
    miFile --> miOpenProject["miOpenProject: TMenuItem"]
    miFile --> miSaveProject["miSaveProject: TMenuItem"]
    miFile --> miSaveDelphiProject["miSaveDelphiProject: TMenuItem"]
    miFile --> N1["N1: TMenuItem (Separator)"]
    miFile --> miMRF["miMRF: TMenuItem (MRU Files)"]
    miMRF --> miExe1["miExe1: TMenuItem"]
    miMRF --> miExe2["miExe2: TMenuItem"]
    miMRF --> miExe3["miExe3: TMenuItem"]
    miMRF --> miExe4["miExe4: TMenuItem"]
    miMRF --> miExe5["miExe5: TMenuItem"]
    miMRF --> miExe6["miExe6: TMenuItem"]
    miMRF --> miExe7["miExe7: TMenuItem"]
    miMRF --> miExe8["miExe8: TMenuItem"]
    miMRF --> miIdp1["miIdp1: TMenuItem"]
    miMRF --> miIdp2["miIdp2: TMenuItem"]
    miMRF --> miIdp3["miIdp3: TMenuItem"]
    miMRF --> miIdp4["miIdp4: TMenuItem"]
    miMRF --> miIdp5["miIdp5: TMenuItem"]
    miMRF --> miIdp6["miIdp6: TMenuItem"]
    miMRF --> miIdp7["miIdp7: TMenuItem"]
    miMRF --> miIdp8["miIdp8: TMenuItem"]
    miFile --> miEmptyHistory["miEmptyHistory: TMenuItem"]
    miFile --> miExit["miExit: TMenuItem"]

    MainMenu --> miTools["miTools: TMenuItem"]
    miTools --> miAutodetectVersion["miAutodetectVersion: TMenuItem"]
    miTools --> miDelphi2["miDelphi2: TMenuItem"]
    miTools --> miDelphi3["miDelphi3: TMenuItem"]
    miTools --> miDelphi4["miDelphi4: TMenuItem"]
    miTools --> miDelphi5["miDelphi5: TMenuItem"]
    miTools --> miDelphi6["miDelphi6: TMenuItem"]
    miTools --> miDelphi7["miDelphi7: TMenuItem"]
    miTools --> miDelphi2005["miDelphi2005: TMenuItem"]
    miTools --> miDelphi2006["miDelphi2006: TMenuItem"]
    miTools --> miDelphi2007["miDelphi2007: TMenuItem"]
    miTools --> miDelphi2009["miDelphi2009: TMenuItem"]
    miTools --> miDelphi2010["miDelphi2010: TMenuItem"]
    miTools --> miDelphiXE1["miDelphiXE1: TMenuItem"]
    miTools --> miDelphiXE2["miDelphiXE2: TMenuItem"]
    miTools --> miDelphiXE3["miDelphiXE3: TMenuItem"]
    miTools --> miDelphiXE4["miDelphiXE4: TMenuItem"]
    miTools --> miKBTypeInfo["miKBTypeInfo: TMenuItem"]
    miTools --> miFuzzyScanKB["miFuzzyScanKB: TMenuItem"]
    miTools --> miClassTreeBuilder["miClassTreeBuilder: TMenuItem"]
    miTools --> miMapGenerator["miMapGenerator: TMenuItem"]
    miTools --> miCommentsGenerator["miCommentsGenerator: TMenuItem"]
    miTools --> miIDCGenerator["miIDCGenerator: TMenuItem"]
    miTools --> miUnitDumper["miUnitDumper: TMenuItem"]
    miTools --> miHex2Double["miHex2Double: TMenuItem"]
    miTools --> miPlugins["miPlugins: TMenuItem"]
    miTools --> mniShellintegration["mniShellintegration: TMenuItem"]

    MainMenu --> miTabs["miTabs: TMenuItem"]
    miTabs --> Units1["Units1: TMenuItem"]
    miTabs --> RTTI1["RTTI1: TMenuItem"]
    miTabs --> Forms1["Forms1: TMenuItem"]
    miTabs --> CodeViewer1["CodeViewer1: TMenuItem"]
    miTabs --> ClassViewer1["ClassViewer1: TMenuItem"]
    miTabs --> Strings1["Strings1: TMenuItem"]
    miTabs --> Names1["Names1: TMenuItem"]
    miTabs --> SourceCode1["SourceCode1: TMenuItem"]
    miTabs --> Map1["Map1: TMenuItem"]
    miTabs --> miViewAll["miViewAll: TMenuItem"]

    MainMenu --> Appearance2["Appearance2: TMenuItem"]
    Appearance2 --> Colorsall2["Colorsall2: TMenuItem"]
    Appearance2 --> Colorsthis2["Colorsthis2: TMenuItem"]
    Appearance2 --> Fontall2["Fontall2: TMenuItem"]
    Appearance2 --> Defaultcolumns2["Defaultcolumns2: TMenuItem"]
    Appearance2 --> Showhorizontalscroll2["Showhorizontalscroll2: TMenuItem"]
    Appearance2 --> Showbar2["Showbar2: TMenuItem"]

    MainMenu --> miHelp["miHelp: TMenuItem"]
    miHelp --> miAbout["miAbout: TMenuItem"]
    miHelp --> miLegend["miLegend: TMenuItem"]
```
Sources: [Main.pas:18-191]()

### File Menu (`miFile`)

The `miFile` menu [Main.pas:14]() handles file operations:
*   `miLoadFile`: Loads a new executable for analysis.
*   `miOpenProject`: Opens an existing IDR project file.
*   `miSaveProject`: Saves the current analysis state to an IDR project file.
*   `miSaveDelphiProject`: Saves the decompiled code as a Delphi project.
*   `miMRF`: Most Recently Used (MRU) list for executables (`miExe1` to `miExe8`) and project files (`miIdp1` to `miIdp8`).
*   `miEmptyHistory`: Clears the MRU list.
*   `miExit`: Exits the application. The `miExitClick` procedure [Main.pas:196]() handles the application shutdown.

The MRU list is managed by storing recent file paths in the Windows Registry. The `FormCreate` procedure [Main.pas:198]() loads the MRU list upon application startup, and `FormDestroy` [Main.pas:199]() saves it.

Sources: [Main.pas:14-15]()

### Tools Menu (`miTools`)

The `miTools` menu [Main.pas:19]() provides access to various analysis and generation tools:
*   **Delphi Version Selection**: A series of menu items (`miAutodetectVersion`, `miDelphi2` through `miDelphiXE4`) allow the user to manually specify or autodetect the Delphi version of the target binary. This is crucial for accurate RTTI and VMT reconstruction.
*   `miKBTypeInfo`: Manages knowledge base type information.
*   `miFuzzyScanKB`: Initiates a fuzzy scan of the knowledge base.
*   `miClassTreeBuilder`: Opens the class tree builder tool.
*   **Generators**:
    *   `miMapGenerator`: Generates a map file.
    *   `miCommentsGenerator`: Generates comments for the disassembled code.
    *   `miIDCGenerator`: Generates an IDA Pro IDC script.
    *   `miUnitDumper`: Dumps unit information.
*   `miHex2Double`: A utility for converting hexadecimal values to double-precision floating-point numbers.
*   `miPlugins`: Manages IDR plugins.
*   `mniShellintegration`: Configures shell integration options.

Sources: [Main.pas:19-191]()

### Tabs Menu (`miTabs`)

The `miTabs` menu [Main.pas:115]() allows toggling the visibility of the various tab sheets in `pcInfo` and `pcWorkArea`.
*   `Units1`, `RTTI1`, `Forms1`, `CodeViewer1`, `ClassViewer1`, `Strings1`, `Names1`, `SourceCode1`, `Map1`: Corresponds to the respective tab sheets.
*   `miViewAll`: Toggles visibility of all tabs.

Sources: [Main.pas:115-190]()

### Appearance Menu (`Appearance2`)

This menu [Main.pas:153]() provides options for customizing the UI appearance:
*   `Colorsall2`, `Colorsthis2`: Color settings.
*   `Fontall2`: Font settings, using `FontsDlg: TFontDialog` [Main.pas:152]().
*   `Defaultcolumns2`: Resets column settings to default.
*   `Showhorizontalscroll2`, `Showbar2`: Toggles visibility of scrollbars and status bar.

Sources: [Main.pas:153-159]()

### Help Menu (`miHelp`)

The `miHelp` menu [Main.pas:110]() provides access to help resources:
*   `miAbout`: Displays the "About" dialog.
*   `miLegend`: Shows a legend for UI elements.

Sources: [Main.pas:109-133]()

## Popup Menus

IDR utilizes several `TPopupMenu` components for context-sensitive actions.

### Code Viewer Popup Menu (`pmCode`)

The `pmCode` popup menu [Main.pas:27]() is associated with the `lbCode` `TListBox` in the `tsCodeView` tab.
*   `miGoTo`: Navigates to a specified address. The `miGoToClick` procedure [Main.pas:204]() handles this action.
*   `miExploreAdr`: Explores the address under the cursor. The `miExploreAdrClick` procedure [Main.pas:205]() handles this.
*   `miViewProto`: Views the prototype of the selected function. The `miViewProtoClick` procedure [Main.pas:207]() handles this.
*   `miCopyCode`: Copies the selected code to the clipboard. The `miCopyCodeClick` procedure [Main.pas:214]() handles this.
*   `miEditFunctionC`: Edits the selected function's properties.
*   `miEditFunctionI`: Edits function information.
*   `miCopyAddressCode`: Copies the address of the selected code.
*   `miSwitchSkipFlag`, `miSwitchFrameFlag`, `miSwitchFlag`, `cfTry1`: Options related to code analysis flags.
*   `miXRefs`: Displays cross-references.
*   `Copy1`, `CopyLines1`, `Copyalltoclipboard1`: Additional copy options.

Sources: [Main.pas:27-195]()

### Code Panel Popup Menu (`pmCodePanel`)

The `pmCodePanel` popup menu [Main.pas:113]() is associated with the `CodePanel` in the `tsCodeView` tab. It currently has no specific items defined in the provided `Main.pas` snippet, but it is available for future context-specific actions on the panel itself.

Sources: [Main.pas:113]()

### Units Popup Menu (`pmUnits`)

The `pmUnits` popup menu [Main.pas:41]() is associated with the `vtUnit` `TVirtualStringTree` in the `tsUnits` tab.
*   `miSearchUnit`: Searches for a unit. The `miSearchUnitClick` procedure [Main.pas:211]() handles this.
*   `miRenameUnit`: Renames a unit. The `miRenameUnitClick` procedure [Main.pas:215]() handles this.

Sources: [Main.pas:41-48]()

### RTTIs Popup Menu (`pmRTTIs`)

The `pmRTTIs` popup menu [Main.pas:43]() is associated with the `vtRTTI` `TVirtualStringTree` in the `tsRTTIs` tab.
*   `miSearchRTTI`: Searches for RTTI entries. The `miSearchRTTIClick` procedure [Main.pas:213]() handles this.

Sources: [Main.pas:43-45]()

### VMTs Popup Menu (`pmVMTs`)

The `pmVMTs` popup menu [Main.pas:44]() is associated with the `tvClassesFull` `TTreeView` in the `tsClassView` tab.
*   `miSearchVMT`: Searches for VMT entries. The `miSearchVMTClick` procedure [Main.pas:212]() handles this.
*   `miViewClass`: Views class details.
*   `miEditClass`: Edits class properties.
*   `miCtdPassword`: Related to CTD password (likely for encrypted forms/classes).

Sources: [Main.pas:44-112]()

### Unit Items Popup Menu (`pmUnitItems`)

The `pmUnitItems` popup menu [Main.pas:49]() is likely intended for items within a unit view, though its associated component is not explicitly shown in the provided DFM.
*   `miSearchItem`: Searches for an item within a unit.

Sources: [Main.pas:49-50]()

### Strings Popup Menu (`pmStrings`)

The `pmStrings` popup menu [Main.pas:101]() is associated with the `vtString` `TVirtualStringTree` in the `tsStrings` tab.
*   `miSearchString`: Searches for a string.
*   `miCopyStrings`: Copies selected strings.

Sources: [Main.pas:101-161]()

### Source Code Popup Menu (`pmSourceCode`)

The `pmSourceCode` popup menu [Main.pas:164]() is associated with the `lbSourceCode` `TListBox` in the `tsSourceCode` tab.
*   `miCopySource2Clipboard`: Copies the decompiled source code to the clipboard.

Sources: [Main.pas:164-165]()

### Names Popup Menu (`pmNames`)

The `pmNames` popup menu [Main.pas:183]() is associated with the `vtName` `TVirtualStringTree` in the `tsNames` tab.
*   `miSetLvartype`: Sets the type of a local variable.
*   `miCopytoClipboardNames`: Copies selected names to the clipboard.

Sources: [Main.pas:183-185]()

### Map Popup Menu (`pmMap`)

The `pmMap` popup menu [Main.pas:189]() is associated with the `vtMap` `TVirtualStringTree` in the `tsMap` tab.
*   `miHiewGenerator`: Generates a Hiew script.

Sources: [Main.pas:189-190]()

## Shortcuts

The `TFMain` form handles keyboard shortcuts through its `OnKeyDown` event handler [Main.dfm:22](). Specific shortcuts are often tied to menu items or buttons, such as `F6` for `CodeViewer` and `F7` for `ClassViewer` as indicated in the tab captions [Main.dfm:58](), [Main.dfm:206]().

Sources: [Main.dfm:22]()

## MRU List Implementation

The Most Recently Used (MRU) list for both executable files (`.exe`) and IDR project files (`.idp`) is implemented using `TMenuItem` components under the `miMRF` menu [Main.pas:63]().
*   `miExe1` to `miExe8` [Main.pas:64-78]() store the paths to recently opened executables.
*   `miIdp1` to `miIdp8` [Main.pas:68-82]() store the paths to recently opened IDR project files.

The MRU list is persisted across application sessions by storing the paths in the Windows Registry. The `Registry` unit [Main.pas:9]() is used for this purpose. The `FormCreate` procedure [Main.pas:198]() loads the MRU list from the registry when the application starts, and `FormDestroy` [Main.pas:199]() saves it when the application closes. The `miEmptyHistory` menu item [Main.pas:115]() allows users to clear this history.

Sources: [Main.pas:9](), [Main.pas:63-82](), [Main.pas:115](), [Main.pas:198-199]()

---

# Page: Viewers: Code, Classes, Types, Strings, Forms

# Viewers: Code, Classes, Types, Strings, Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Explorer.dfm](Explorer.dfm)
- [Explorer.pas](Explorer.pas)
- [StringInfo.dfm](StringInfo.dfm)
- [StringInfo.pas](StringInfo.pas)
- [TypeInfos.dfm](TypeInfos.dfm)
- [TypeInfos.pas](TypeInfos.pas)
- [UfrmFormTree.pas](UfrmFormTree.pas)

</details>



## Purpose and Scope

The interactive inspection subsystem of IDR provides specialized viewer forms designed to inspect disassembled code segments, raw data structures, RTTI/type information registries, string tables, and Delphi form (`.dfm`) component hierarchies. These viewers act as secondary workstation windows launched from the main form (`Main.pas`) to expose granular disassembly, KB-backed metadata, and UI layout trees.

Sources: `Explorer.pas:1-51`, `TypeInfos.pas:9-26`, `UfrmFormTree.pas:10-41`

---

## 1. Code & Data Explorer (`Explorer.pas`)

The `TFExplorer` class (`Explorer.pas`) provides a multi-tabbed analysis workstation (`pc1`) featuring Code, Data, String, and Text exploration views [Explorer.pas:12-21].

### Architecture and Tabs
- **Code Tab (`tsCode`)**: Hosts a `TListBox` (`lbCode`) rendering raw disassembly lines via `frmDisasm.Disassemble` [Explorer.pas:14-16, Explorer.pas:82]. Navigation updates the target address (`Adr`) and processes up to `maxBytes` [Explorer.pas:43, Explorer.pas:48].
- **Data Tab (`tsData`)**: Hosts a `TListBox` (`lbData`) and a radio group (`rgDataViewStyle`) supporting Hexadecimal dumping, Single (32-bit float), Double (64-bit float), Extended (80-bit float), Real, and Comp numeric casting [Explorer.pas:15, Explorer.pas:25, Explorer.pas:114-184].
- **String Tab (`tsString`)**: Hosts a `TMemo` (`lbString`) and `rgStringViewStyle` supporting multiple Delphi string representations (`PAnsiChar`, `PWideChar`, `ShortString`, `AnsiString`, `WideString`) [Explorer.pas:18, Explorer.pas:19, Explorer.pas:197-235].
- **Text Tab (`tsText`)**: Hosts a read-only text viewer (`lbText`) for general text inspection [Explorer.pas:20-21].

```mermaid
graph TD
    TFMain["Main.pas: TFMain"] -->|"Calls ShowCode/ShowData"| TFExplorer["Explorer.pas: TFExplorer"]
    TFExplorer -->|tsCode| lbCode["lbCode: TListBox"]
    TFExplorer -->|tsData| lbData["lbData: TListBox"]
    TFExplorer -->|tsString| lbString["lbString: TMemo"]
    TFExplorer -->|tsText| lbText["lbText: TListBox"]
    lbCode -->|"Disassembles via"| frmDisasm["Disasm.pas: frmDisasm.Disassemble"]

    sub:Sources["Sources: Explorer.pas:12-21, Explorer.pas:82"]
```
Sources: `Explorer.pas:12-21`, `Explorer.pas:82`

---

## 2. Type Info & RTTI Viewer (`TypeInfos.pas`)

The `TFTypeInfo` form (`TypeInfos.pas`) displays detailed RTTI and knowledge base (KB) metadata for Delphi classes, records, and types [TypeInfos.pas:10-26].

### Key Methods and Data Flow
- `ShowKbInfo(tInfo: MTypeInfo)`: Populates `memDescription` with module names, type sizing, declaration strings, and structured breakdowns of fields (`FieldInfo`), properties (`PropInfo`), and methods (`MethodInfo`) extracted from the knowledge base [TypeInfos.pas:23, TypeInfos.pas:37-163].
- `GetRTTI(adr: Integer)`: Parses raw PE/memory streams to reconstruct Delphi RTTI structures across multiple type kinds (`tkDynArray`, classes, interfaces, records), resolving VMT offsets, parent addresses, property attributes, and method signatures [TypeInfos.pas:24, TypeInfos.pas:215-231].

```mermaid
graph TD
    TFMain["Main.pas: TFMain"] -->|"ShowKbInfo / ShowRTTI"| TFTypeInfo["TypeInfos.pas: TFTypeInfo"]
    TFTypeInfo --> memDescription["memDescription: TMemo"]
    TFTypeInfo -->|"Queries KB"| KBase["KnowledgeBase.pas: KBase"]
    TFTypeInfo -->|"Parses RTTI Stream"| RTTIParser["TypeInfos.pas: GetRTTI"]

    sub:Sources["Sources: TypeInfos.pas:10-26, TypeInfos.pas:37-163, TypeInfos.pas:215-231"]
```
Sources: `TypeInfos.pas:10-26`, `TypeInfos.pas:37-163`, `TypeInfos.pas:215-231`

---

## 3. String Table & Info Viewer (`StringInfo.pas`)

The `TFStringInfo` form (`StringInfo.pas`) provides a lightweight modal dialog wrapping a read-only `TMemo` (`memStringInfo`) configured with a `Fixedsys` font [StringInfo.dfm:18-33, StringInfo.pas:10-17]. It handles escape-key dismissal (`VK_ESCAPE`) and presents string metadata and cross-references extracted from binary binary string tables [StringInfo.pas:26-29].

Sources: `StringInfo.pas:10-17`, `StringInfo.dfm:18-33`

---

## 4. Form Tree Viewer (`UfrmFormTree.pas`)

The `TIdrDfmFormTree` form (`UfrmFormTree.pas`) reconstructs and visualizes Delphi form (`.dfm`) component hierarchies and event bindings inside a tree view (`tvForm`) [UfrmFormTree.pas:10-11, UfrmFormTree.pas:62-136].

### Implementation Details
- `FormCreate`: Iterates through the owner form's component list (`frmOwner.Components`), resolves parent-child relationships (including handling un-named or external module parents), and populates `tvForm` nodes with component class names and property tags [UfrmFormTree.pas:62-127].
- `AddEventsToNode`: Queries `ResInfo.GetEventsList` to attach registered event handlers (e.g., `OnClick`, `OnCreate`) as child nodes under each component entry [UfrmFormTree.pas:49-60, UfrmFormTree.pas:81].
- `MakeNodeCaption`: Formats the tree node text using `curComp.Name` and `curComp.ClassName` (or `IdrDfmDefaultControl` original class names) [UfrmFormTree.pas:143-151].

```mermaid
graph TD
    TIdrDfmFormTree["UfrmFormTree.pas: TIdrDfmFormTree"] -->|"Reads Components"| TComponent["Classes.pas: TComponent"]
    TIdrDfmFormTree -->|"Queries Events"| ResInfo["Resources.pas: ResInfo.GetEventsList"]
    TIdrDfmFormTree -->|"Populates Tree"| tvForm["tvForm: TTreeView"]
    tvForm -->|"Node Caption"| MakeNode["UfrmFormTree.pas: MakeNodeCaption"]
    tvForm -->|"Event Binding"| AddEvents["UfrmFormTree.pas: AddEventsToNode"]

    sub:Sources["Sources: UfrmFormTree.pas:10-11, UfrmFormTree.pas:49-60, UfrmFormTree.pas:62-136"]
```
Sources: `UfrmFormTree.pas:10-11`, `UfrmFormTree.pas:49-60`, `UfrmFormTree.pas:62-136`

---

## 5. Viewer Subsystem Integration

The following diagram bridges the natural language concepts of IDR's viewing subsystems to their concrete Pascal class and unit implementations.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CodeExplorer["Code & Data Explorer"]
        TypeViewer["RTTI & Type Info Viewer"]
        StringViewer["String Table Info Viewer"]
        FormTree["Form DFM Component Hierarchy"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TFExplorer["Explorer.pas: TFExplorer"]
        TFTypeInfo["TypeInfos.pas: TFTypeInfo"]
        TFStringInfo["StringInfo.pas: TFStringInfo"]
        TIdrDfmFormTree["UfrmFormTree.pas: TIdrDfmFormTree"]
    end

    CodeExplorer --> TFExplorer
    TypeViewer --> TFTypeInfo
    StringViewer --> TFStringInfo
    FormTree --> TIdrDfmFormTree

    sub:Sources["Sources: Explorer.pas:12, TypeInfos.pas:10, StringInfo.pas:10, UfrmFormTree.pas:10"]
```
Sources: `Explorer.pas:12`, `TypeInfos.pas:10`, `StringInfo.pas:10`, `UfrmFormTree.pas:10`

---

# Page: Editing Dialogs

# Editing Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EditFieldsDlg.dfm](EditFieldsDlg.dfm)
- [EditFieldsDlg.pas](EditFieldsDlg.pas)
- [EditFunctionDlg.pas](EditFunctionDlg.pas)
- [FindDlg.dfm](FindDlg.dfm)
- [FindDlg.pas](FindDlg.pas)
- [InputDlg.dfm](InputDlg.dfm)
- [InputDlg.pas](InputDlg.pas)

</details>



## Purpose and Scope
This page details the interactive editing and input dialogs provided by the IDR user interface. These dialogs enable users to modify function prototypes, inspect and adjust local variables, edit class fields and VMT structures, input names, and perform find queries. The implementation spans several VCL form modules (`EditFunctionDlg.pas`, `EditFieldsDlg.pas`, `InputDlg.pas`, and `FindDlg.pas`).

---

## 1. Function Prototype Editor (`TFEditFunctionDlg`)

The function prototype editor (`TFEditFunctionDlg`) is a multi-tab dialog that permits deep inspection and modification of function metadata, argument lists, local stack variables, and function attributes.

### Implementation and Data Flow
`TFEditFunctionDlg` is initialized via `FormShow`, where it fetches the `InfoRec` corresponding to the target function address (`Adr`) and populates interface elements such as stack size, end address, and VMT candidates (`[EditFunctionDlg.pas:100-114]()`). 

The dialog features three primary tabs (`pc`):
- **Arguments (`tsArgs`)**: Displays function arguments in `lbArgs` (`[EditFunctionDlg.pas:17-18]()`).
- **Variables (`tsVars`)**: Displays local stack variables in `lbVars` (`[EditFunctionDlg.pas:19-20]`). Selecting a variable and clicking `bEdit` loads its properties into editable fields (`edtVarOfs`, `edtVarSize`, `edtVarName`, `edtVarType`) managed by `PLocalInfo` pointers (`[EditFunctionDlg.pas:176-184]()`).
- **Type (`tsType`)**: Manages function type definitions, calling conventions (`rgCallKind`), and function kinds (`rgFunctionKind`) (`[EditFunctionDlg.pas:29-35]()`).

```mermaid
graph TD
    A["TFEditFunctionDlg.FormShow"] --> B["GetInfoRec(Adr)"]
    B --> C["FillVMTCandidates"]
    B --> D["FillType"]
    B --> E["FillArgs"]
    B --> F["FillVars"]
    F --> G["PLocalInfo Binding"]
    G --> H["edtVarOfs / edtVarName / edtVarType"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    sub5 -.-> EditFunctionDlg.pas:100-184
```
**Sources:** `[EditFunctionDlg.pas:100-184]()`

---

## 2. Class Field Editor (`TFEditFieldsDlg`)

The class field editor (`TFEditFieldsDlg`) manages object-oriented field tables associated with Virtual Method Table (VMT) addresses. It supports adding, editing, and deleting fields (`TFieldOp`), as well as tracing cross-references (`FXrefs`).

### Operations and VMT Integration
The enumeration `TFieldOp` defines the current mutation mode: `FD_OP_EDIT`, `FD_OP_ADD`, or `FD_OP_DELETE` (`[EditFieldsDlg.pas:10]()`). 

When `FormShow` runs, it sets the form caption using `GetClsName(VmtAdr)` and calls `ShowFields` (`[EditFieldsDlg.pas:101-108]()`). `ShowFields` invokes `FMain.LoadFieldTable` to populate `fieldsList` with `FieldInfo` items (`[EditFieldsDlg.pas:81-88]`). Cross-references for selected fields are displayed in `lbFXrefs` and allow double-click navigation to code locations via `FMain.ShowCode` (`[EditFieldsDlg.pas:130-135]()`).

```mermaid
graph TD
    A["TFEditFieldsDlg.FormShow"] --> B["GetClsName(VmtAdr)"]
    B --> C["TFEditFieldsDlg.ShowFields"]
    C --> D["FMain.LoadFieldTable"]
    D --> E["fieldsList: TList"]
    E --> F["lbFields Items Population"]
    F --> G["lbFXrefs Xref Binding"]
    G --> H["lbFXrefsDblClick Navigates Code"]

    sub6["Sources"]
    style sub6 fill:none,stroke:none
    sub6 -.-> EditFieldsDlg.pas:73-136
```
**Sources:** `[EditFieldsDlg.pas:73-136]()`

---

## 3. Input and Find Dialogs

IDR provides lightweight modal dialogs for string input and text searching across analysis views.

### Input Dialog (`TFInputDlg`)
`TFInputDlg` provides a simple text input box (`edtName`) used throughout the application for renaming symbols, functions, and classes (`[InputDlg.pas:10-20]()`). When shown, it sets active control focus to `edtName` and selects all text (`[InputDlg.pas:29-37]()`).

### Find Dialog (`TFFindDlg`)
`TFFindDlg` provides a combobox (`cbText`) interface for query entry (`[FindDlg.pas:10-22]()`). Prior search queries are maintained in `cbText.Items`, and the dialog defaults the active control to the combobox with pre-selected text upon showing (`[FindDlg.pas:31-40]()`).

```mermaid
graph TD
    A["TFInputDlg.FormShow"] --> B["edtName.CanFocus"]
    B --> C["edtName.SelectAll"]
    
    D["TFFindDlg.FormShow"] --> E["cbText.Items Check"]
    E --> F["ActiveControl := cbText"]

    sub7["Sources"]
    style sub7 fill:none,stroke:none
    sub7 -.-> InputDlg.pas:29-37
    sub7 -.-> FindDlg.pas:31-40
```
**Sources:** `[InputDlg.pas:29-37]()`, `[FindDlg.pas:31-40]()`

---

# Page: Auxiliary Dialogs and Tools UI

# Auxiliary Dialogs and Tools UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AboutDlg.pas](AboutDlg.pas)
- [ActiveProcesses.pas](ActiveProcesses.pas)
- [Exit.pas](Exit.pas)
- [Hex2Double.pas](Hex2Double.pas)
- [Legend.pas](Legend.pas)
- [Plugins.dfm](Plugins.dfm)
- [Plugins.pas](Plugins.pas)

</details>



This leaf page details the implementation, architecture, and data flows of the auxiliary dialogs and standalone tools embedded within the IDR (Interactive Delphi Reconstructor) VCL user interface. These components provide ancillary utility functions ranging from version metadata display and color legends to active process dumping and plugin management.

---

## 1. About Dialog (`AboutDlg.pas`)

The About dialog presents IDR product version information, developer contact details, project web links, and donation links. It is encapsulated by the `TFAboutDlg` form class [`[AboutDlg.pas:10-42]()`].

### Key Implementation Details
* **Initialization**: The `FormCreate` event handler queries the global `IDRVersion` constant (defined in `Misc.pas`) to populate the version label (`lVer`) [`[AboutDlg.pas:53-56]()`].
* **Shell Integration**: Hyperlinks for email contact, the official project website, and the donation page invoke the Windows shell via `ShellExecute` with the `SHOW_OPENWINDOW` command [`[AboutDlg.pas:58-71]()`].

```pascal
procedure TFAboutDlg.lEmailClick(Sender : TObject);
begin
  ShellExecute(Handle,'open','mailto:crypto2011@gmail.com',Nil,Nil,SHOW_OPENWINDOW);
end;
```
*(See `[AboutDlg.pas:58-61]()`)*

| Component Name | Type | Role / Functionality |
| :--- | :--- | :--- |
| `TFAboutDlg` | `TForm` [`[AboutDlg.pas:10]()`] | Main container holding tab sheets for IDR info (`tsIDR`) and crypto info (`tsCrypto`). |
| `lVer` | `TLabel` [`[AboutDlg.pas:20]()`] | Displays the dynamic version string loaded at runtime. |
| `bDonate` | `TBitBtn` [`[AboutDlg.pas:30]()`] | Triggers the browser navigation to the donation URL. |

Sources: `[AboutDlg.pas:1-72]()`

---

## 2. Legend Dialog (`Legend.pas`)

The Legend dialog (`TFLegend`) provides a visual reference key for the color codes applied across IDR's code viewers and project trees to categorize Delphi unit types and initialization/finalization blocks [`[Legend.pas:1-34]()`].

### Color-Coding Initialization
In `FormCreate`, specific VCL font colors are assigned to visual indicator labels corresponding to analysis metadata categories [`[Legend.pas:48-54]()`]:
* **Standard Units**: Blue (`$C08000`) [`[Legend.pas:50]()`]
* **User Units**: Green (`$00B000`) [`[Legend.pas:51]()`]
* **Trivial Units**: Brown (`$0000B0`) [`[Legend.pas:52]()`]
* **Unknown/User Units**: Red (`$8080FF`) [`[Legend.pas:53]()`]

Key interactions include handling the `VK_ESCAPE` virtual key in `FormKeyDown` to dismiss the dialog [`[Legend.pas:43-46]()`].

Sources: `[Legend.pas:1-55]()`

---

## 3. Hex2Double Converter (`Hex2Double.pas`)

The `TFHex2DoubleDlg` form provides a utility to convert raw hexadecimal byte sequences into floating-point numbers (`Single`, `Double`, `Extended`, `Real`, `Comp`) and vice-versa [`[Hex2Double.pas:10-24]()`].

### Conversion Data Flow
1. **Input Parsing**: The input string from `edtValue` is parsed into a local binary buffer (`BinData: Array[0..15] of Byte`) using C-style scanning helpers (`sscanf`) when converting from hex to float [`[Hex2Double.pas:19,48-75]()`].
2. **Type Casting & Memory Copying**: `MoveMemory` transfers raw bytes between the internal `BinData` array and native Delphi floating-point types (`singleVal`, `doubleVal`, `extendedVal`, `realVal`, `compVal`) depending on the selected `rgDataViewStyle` radio group index [`[Hex2Double.pas:110-200]()`].

```pascal
Procedure TFHex2DoubleDlg.Str2Binary (Const AStr:AnsiString);
// Parses hex stream into raw bytes using sscanf
```
*(See `[Hex2Double.pas:48-75]()`)*

Sources: `[Hex2Double.pas:1-208]()`

---

## 4. Exit Dialog (`Exit.pas`)

The `TFExit` modal dialog prompts the user upon application closure to confirm termination and manage project state [`[Exit.pas:9-18]()`].

* **Controls**: Contains an OK button (`OKBtn`), Cancel button (`CancelBtn`), and a `cbDontSaveProject` checkbox (`TCheckBox`) to bypass persisting changes to the current IDP project file [`[Exit.pas:10-13]()`].
* **Modal Results**: Sets `ModalResult` to `mrOk` or `mrCancel` respectively [`[Exit.pas:24-32]()`].

Sources: `[Exit.pas:1-34]()`

---

## 5. Active Processes Process Dumper (`ActiveProcesses.pas`)

The `TFActiveProcesses` form inspects running operating system processes, enumerates their loaded modules, and provides process memory dumping capabilities for analysis [`[ActiveProcesses.pas:8-41]()`].

### OS Compatibility Layer
`TFActiveProcesses` dynamically loads API libraries depending on the Windows version (`IsWindows2000OrHigher`) [`[ActiveProcesses.pas:34-36, 66-89]()`]:
* **Windows NT/2000/XP+**: Loads `PSAPI.DLL` to acquire function pointers for `EnumProcesses`, `EnumProcessModules`, `GetModuleFileNameExA`, and `GetModuleInformation` [`[ActiveProcesses.pas:69-76]()`].
* **Legacy Windows 95/98/ME**: Loads `KERNEL32.DLL` to acquire Toolhelp32 snapshots (`CreateToolhelp32Snapshot`, `Process32First`, `Module32First`, etc.) [`[ActiveProcesses.pas:80-88]()`].

### Core Methods
* `ShowProcesses`: Dispatches to `ShowProcessesNT` or `ShowProcesses95` based on OS version checks [`[ActiveProcesses.pas:140-155]()`].
* `EnumSections`: Iterates through PE section headers (`PImageSectionHeader`) for a target process handle [`[ActiveProcesses.pas:39]()`].
* `DumpProcess`: Extracts memory regions from a target PID into a `TMemoryStream` [`[ActiveProcesses.pas:40]()`].

Sources: `[ActiveProcesses.pas:1-200]()`

---

## 6. Plugins Manager (`Plugins.pas`)

The `TFPlugins` form manages third-party plugin integration by scanning, registering, and invoking dynamic link libraries (`.dll`) located within the designated `PluginsPath` [`[Plugins.pas:13-29]()`].

### Plugin Interface Contract
Plugins loaded by IDR must export specific standard call functions:
* `_RegisterPlugIn`: `Procedure (var PlugName: AnsiString); Stdcall;` [`[Plugins.pas:10]()`]
* `_AboutPlugIn`: `Procedure; Stdcall;` [`[Plugins.pas:11]()`]

### Discovery and Loading Workflow
1. **Scanning**: `FormShow` changes the current working directory to `PluginsPath`, searches for `*.dll` files using `FindFirst` / `FindNext`, and calls `LoadLibrary` on each candidate [`[Plugins.pas:48-85]()`].
2. **Registration**: For each loaded module, `GetProcAddress` looks up `RegisterPlugIn`. If found, it retrieves plugin metadata and populates `cklbPluginsList` (`TCheckListBox`) [`[Plugins.pas:68-75]()`].
3. **Inspection**: Double-clicking a plugin item invokes `AboutPlugIn` from the corresponding DLL [`[Plugins.pas:97-117]()`].

```pascal
procedure TFPlugins.cklbPluginsListDblClick(Sender: TObject);
// Loads the selected DLL and triggers its AboutPlugIn export
```
*(See `[Plugins.pas:97-117]()`)*

Sources: `[Plugins.pas:1-142]()`

---

## 7. Architectural Diagrams

### Diagram 1: Natural Language Space to Code Entity Space — Auxiliary Dialogs Map

```mermaid
graph TD
    sub:NatLang["Natural Language Space: Auxiliary UI Components"]
    sub:Code["Code Entity Space: Delphi Units & Forms"]

    sub:NatLang -->|"About Dialog & Version Info"| TFAboutDlg["TFAboutDlg (AboutDlg.pas)"]
    sub:NatLang -->|"Legend Color Key"| TFLegend["TFLegend (Legend.pas)"]
    sub:NatLang -->|"Hex/Float Converter"| TFHex2DoubleDlg["TFHex2DoubleDlg (Hex2Double.pas)"]
    sub:NatLang -->|"Exit Confirmation"| TFExit["TFExit (Exit.pas)"]
    sub:NatLang -->|"Process Snapshot & Dumper"| TFActiveProcesses["TFActiveProcesses (ActiveProcesses.pas)"]
    sub:NatLang -->|"DLL Plugin Manager"| TFPlugins["TFPlugins (Plugins.pas)"]

    TFAboutDlg ==>|"Calls ShellExecute"| ShellApi["ShellAPI"]
    TFHex2DoubleDlg ==>|"Parses Hex Strings"| Scanf["Scanf.pas sscanf"]
    TFActiveProcesses ==>|"Loads PSAPI / Toolhelp32"| WinAPI["Windows PSAPI/Kernel32 APIs"]
    TFPlugins ==>|"Loads Dynamic Libraries"| LoadLib["LoadLibrary / GetProcAddress"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    classDef codeEntity fill:#FFFFFF,stroke:#000000,stroke-width:2px;
    class TFAboutDlg,TFLegend,TFHex2DoubleDlg,TFExit,TFActiveProcesses,TFPlugins codeEntity;
```

Sources: `[AboutDlg.pas:1-72](), [Legend.pas:1-55](), [Hex2Double.pas:1-208](), [Exit.pas:1-34](), [ActiveProcesses.pas:1-200](), [Plugins.pas:1-142]()`

---

### Diagram 2: Active Processes and Plugin Management Data Flow

```mermaid
graph TD
    StartProc["TFActiveProcesses.ShowProcesses"] --> CheckOS{"IsWindows2000OrHigher?"}
    CheckOS -->|"Yes"| NTProc["ShowProcessesNT (EnumProcesses / PSAPI.DLL)"]
    CheckOS -->|"No"| Win95Proc["ShowProcesses95 (CreateToolhelp32Snapshot)"]
    
    NTProc --> FillList["Populate lvProcesses TListView"]
    Win95Proc --> FillList

    StartPlug["TFPlugins.FormShow"] --> ScanDir["Search PluginsPath for *.dll"]
    ScanDir --> LoadDLL["LoadLibrary(sr.Name)"]
    LoadDLL --> GetReg["GetProcAddress('RegisterPlugIn')"]
    GetReg --> AddList["cklbPluginsList.Items.Add(Info)"]
    AddList --> FreeLib["FreeLibrary(hModule)"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    class StartProc,CheckOS,NTProc,Win95Proc,FillList,StartPlug,ScanDir,LoadDLL,GetReg,AddList,FreeLib default;
```

Sources: `[ActiveProcesses.pas:66-195](), [Plugins.pas:48-85]()`

---

# Page: Export Tools and Companion Utilities

# Export Tools and Companion Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDCGen.pas](IDCGen.pas)
- [idp2txt/Main.pas](idp2txt/Main.pas)

</details>



The purpose of this page is to provide a high-level overview of IDR's output generators and companion utilities. IDR provides mechanisms to export its internal reconstructed binary metadata into formats that can be consumed by external disassemblers and debuggers (such as IDA Pro), alongside standalone tools like `idp2txt` for converting IDP project state files into readable text representations.

For full technical details, consult the child pages:
- [IDC / Map / Comment Generators](#5.1)
- [idp2txt Utility](#5.2)

---

## 5.1 IDC / Map / Comment Generators

IDR includes capabilities to generate IDA Pro IDC scripts (`IDCGen.pas`), map files, and comments to preserve reconstruction efforts across disassembler environments. The `TIDCGen` class handles the sequential writing of IDC commands—such as defining bytes, words, dwords, arrays, short strings, C-strings, and complex RTTI structures—into output streams [IDCGen.pas:8-77](). It also supports splitting large IDC outputs into smaller part files based on a configurable byte threshold via `TSaveIDCDialog` [IDCGen.pas:79-82]().

For detailed information on script generation routines, split-size configuration, and map/comment exporters, see [IDC / Map / Comment Generators](#5.1).

### Export Generator Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IDA_IDC_Script_Exporter"]
        B["Map_File_Exporter"]
        C["Comment_Exporter"]
    end
    subgraph "CodeEntitySpace"
        D["IDCGen.pas:TIDCGen"]
        E["IDCGen.pas:TSaveIDCDialog"]
        F["IDCGen.pas:OutputProc"]
    end
    A --> D
    A --> E
    C --> F
```
Sources: `IDCGen.pas:8-82`

---

## 5.2 idp2txt Utility

The `idp2txt` companion utility is a standalone Delphi project designed to deserialize and inspect IDR project files (`.idp`) without running the main IDR graphical interface. Centered around `TForm1` in `idp2txt/Main.pas`, the utility provides progress bars and routines like `read_info` to parse stored types, names, RTTI elements, and cross-references, dumping them into textual logs [idp2txt/Main.pas:10-40,189-246]().

For deeper coverage of its form layout, entry point, and build configuration, see [idp2txt Utility](#5.2).

### Companion Utility Dataflow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U["ProjectFileReader"]
        V["TextDumper"]
    end
    subgraph "CodeEntitySpace"
        X["idp2txt/Main.pas:TForm1"]
        Y["idp2txt/Main.pas:read_info"]
        Z["idp2txt/Main.pas:MakeString"]
    end
    U --> X
    V --> Y
    Y --> Z
```
Sources: `idp2txt/Main.pas:10-40`, `idp2txt/Main.pas:189-246`

---

# Page: IDC / Map / Comment Generators

# IDC / Map / Comment Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDCGen.pas](IDCGen.pas)
- [IdcSplitSize.dfm](IdcSplitSize.dfm)
- [IdcSplitSize.pas](IdcSplitSize.pas)

</details>



## Purpose and Scope

The IDC, Map, and Comment Generators subsystem is responsible for exporting IDR's internal reconstruction state, type information, VMT layouts, RTTI records, and disassembled procedures into external formats compatible with third-party tools—most notably IDA Pro (`.idc` scripts), standard compiler map files, and standalone comment structures [IDCGen.pas:1-77](). 

This page details the implementation of `TIDCGen`, the file-splitting mechanism driven by `TFIdcSplitSize`, and the procedural routines used to serialize binary metadata into text-based reconstruction scripts.

Sources: `IDCGen.pas:1-77()`, `IdcSplitSize.pas:1-24()`

---

## The `TIDCGen` Class Architecture

The core generation engine is encapsulated within the `TIDCGen` class defined in `IDCGen.pas`. It maintains a file stream reference (`idcF`), state tracking for split files (`splitSize`, `CurrentPartNo`, `CurrentBytes`), and name tracking lists (`names`, `repeated`) [IDCGen.pas:8-17]().

### Initialization and Destruction
`TIDCGen.Create` initializes the file stream, string lists, and tracking variables, while `TIDCGen.Destroy` cleans up allocated resources [IDCGen.pas:91-106](). When an IDC file exceeds the configured size limit, `NewIDCPart` advances the part counter and resets byte tracking for the new stream segment [IDCGen.pas:108-113]().

```
+-----------------------------------------------------------------+
|                        Natural Language Space                   |
|  - IDC Script Generator Engine                                  |
|  - Split-Size Configuration Dialog                              |
|  - RTTI and VMT Structure Serializer                            |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
|                     Code Entity Space                           |
|  - TIDCGen (IDCGen.pas:8)                                       |
|  - TFIdcSplitSize (IdcSplitSize.pas:10)                         |
|  - TSaveIDCDialog (IDCGen.pas:79)                               |
|  - MakeByte / MakeWord / MakeDword / MakeCode (IDCGen.pas:22-32)|
|  - OutputRTTIClass / OutputVMT (IDCGen.pas:45,60)               |
+-----------------------------------------------------------------+
```

Sources: `IDCGen.pas:8-17()`, `IDCGen.pas:91-113()`, `IdcSplitSize.pas:10-23()`

---

## Primitive and Type Data Serialization

`TIDCGen` provides specific methods to emit IDA IDC commands for primitive data types, raw arrays, strings, and code structures. Each method computes the target address using `Pos2Adr(_pos)`, formats the corresponding IDC command string, writes it to the active file stream, and updates `CurrentBytes`.

| Method Signature | Description | Code Reference |
|------------------|-------------|----------------|
| `Function MakeByte(_pos:Integer):Integer` | Emits `MakeByte(0x%x);` | `[IDCGen.pas:126-134]()` |
| `Function MakeWord(_pos:Integer):Integer` | Emits `MakeWord(0x%x);` | `[IDCGen.pas:136-144]()` |
| `Function MakeDword(_pos:Integer):Integer` | Emict `MakeDword(0x%x);` | `[IDCGen.pas:146-154]()` |
| `Function MakeQword(_pos:Integer):Integer` | Emits `MakeQword(0x%x);` | `[IDCGen.pas:156-164]()` |
| `Function MakeArray(_pos:Integer; num:Integer):Integer` | Emits byte initialization followed by `MakeArray` | `[IDCGen.pas:166-176]()` |
| `Function MakeShortString(_pos:Integer):Integer` | Handles Pascal short strings (`ASCSTR_PASCAL`) | `[IDCGen.pas:178-196]()` |
| `Function MakeCString(_pos:Integer):Integer` | Handles null-terminated C strings (`ASCSTR_TERMCHR`) | `[IDCGen.pas:198-210]()` |

Sources: `IDCGen.pas:126-210()`

---

## RTTI, VMT, and Table Generators

Delphi's run-time type information (RTTI), virtual method tables (VMTs), and structural tables are fully traversed and exported via dedicated `OutputRTTI*` and table generation methods.

```mermaid
graph TD
    subgraph "IDCGen.pas"
        A["TIDCGen"] --> B["OutputRTTIHeader"]
        B --> C["OutputRTTIClass"]
        B --> D["OutputRTTIRecord"]
        B --> E["OutputRTTIEnumeration"]
        A --> F["OutputVMT"]
        F --> G["OutputVMTHeader"]
        A --> H["OutputMethodTable"]
        A --> I["OutputFieldTable"]
    end
```

*Figure 1: RTTI and VMT export workflow within `TIDCGen`.*

### RTTI and Method Table Output Routines
- **RTTI Dispatching:** `OutputRTTIHeader` evaluates the `LKind` and position to determine the specific RTTI structure serializer to invoke (e.g., classes, records, integers, arrays, interfaces) [IDCGen.pas:38-59]().
- **VMT Structure:** `OutputVMT` processes VMT entries using `InfoRec` metadata, writing header definitions via `OutputVMTHeader` [IDCGen.pas:60-61]().
- **Member Tables:** Auxiliary tables such as interface tables (`OutputIntfTable`), automatic reference tables (`OutputAutoTable`), initialization tables (`OutputInitTable`), and field tables (`OutputFieldTable`) convert raw binary layouts into structured IDA database definitions [IDCGen.pas:62-72]().

Sources: `IDCGen.pas:38-75()`

---

## File Splitting and the `TFIdcSplitSize` Dialog

When generating IDC scripts for large binaries, output files can grow beyond manageable text editor limits. IDR provides the `TFIdcSplitSize` dialog (`IdcSplitSize.pas`) to allow users to configure a maximum split size in megabytes [IdcSplitSize.pas:10-23]().

### Split Size Calculation Flow
1. The user opens the split size configuration dialog. The trackbar `tbSplitSize` position dynamically updates the form caption (e.g., `"Split size: 1 Mbyte"`) [IdcSplitSize.pas:46-54]().
2. Clicking `OKBtn` calculates `SplitSize` as a power-of-two offset in bytes: `SplitSize := (1 SHL (tbSplitSize.Position + 19))` [IdcSplitSize.pas:34-38]().
3. During generation, `TIDCGen` monitors `CurrentBytes` against `SplitSize` and triggers `NewIDCPart` to roll over into a new numbered file stream (`XXX_NN.idc`) [IDCGen.pas:15-17](), [IDCGen.pas:108-113]().

```mermaid
graph LR
    subgraph "IdcSplitSize.pas"
        A["TFIdcSplitSize"] --> B["tbSplitSize:TTrackBar"]
        B --> C["OKBtnClick"]
        C -->|"SplitSize = 1 SHL (Pos + 19)"| D["Global SplitSize Variable"]
    end
    subgraph "IDCGen.pas"
        D --> E["TIDCGen.Create"]
        E --> F{"CurrentBytes > SplitSize?"}
        F -->|Yes| G["NewIDCPart"]
        F -->|No| H["Continue Writing"]
    end
```

*Figure 2: Interaction between `TFIdcSplitSize` and `TIDCGen` chunking logic.*

Sources: `IdcSplitSize.pas:10-57()`, `IDCGen.pas:15-113()`

---

# Page: idp2txt Utility

# idp2txt Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idp2txt/Main.dfm](idp2txt/Main.dfm)
- [idp2txt/Main.pas](idp2txt/Main.pas)
- [idp2txt/idp2txt.cfg](idp2txt/idp2txt.cfg)
- [idp2txt/idp2txt.dof](idp2txt/idp2txt.dof)
- [idp2txt/idp2txt.dpr](idp2txt/idp2txt.dpr)
- [idp2txt/idp2txt.res](idp2txt/idp2txt.res)

</details>



The `idp2txt` utility is a standalone companion tool for IDR (Interactive Delphi Reconstructor) designed to convert binary IDR project files (`.idp`) into human-readable text representations (`.txt`), update project formats, and inspect internal metadata without needing to load the full IDR VCL workstation.

---

## 1. Program Entrypoint and Initialization

The application entrypoint is a compact Delphi project file (`idp2txt.dpr`) that handles VCL initialization and instantiates the main workstation form defined in `Main.pas`.

```pascal
program idp2txt;

uses
  Forms,
  Main in 'Main.pas' {Form1};

begin
  Application.Initialize;
  Application.CreateForm(TForm1, Form1);
  Application.Run;
end.
```

The execution flow begins by initializing the Delphi application framework and creating the primary user interface instance `Form1`.

### Architecture and Startup Flow

```mermaid
graph TD
    subgraph "Entrypoint Space"
      A["idp2txt.dpr"] -->|Calls| B["Application.Initialize"]
      B -->|Creates| C["TForm1 (Main.pas)"]
      C -->|Runs| D["Application.Run"]
    end
    subgraph "UI Component Space"
      C -->|Loads Form Definition| E["Main.dfm"]
    end
```
Sources: `idp2txt/idp2txt.dpr:1-13`, `idp2txt/Main.pas:10-40`, `idp2txt/Main.dfm:1-198`

---

## 2. User Interface and Form Layout (`TForm1`)

The user interface is defined statically in `Main.dfm` and managed by `TForm1` in `Main.pas`. The form provides file dialog hooks, text status displays, and progress bars tracking various binary analysis and export passes (Infos, BSS, Types, Forms, Units).

```pascal
TForm1 = class(TForm)
  panel2: TPanel;
  btnLoad: TButton;
  btnUpdate: TButton;
  dlgOpen1: TOpenDialog;
  dlgSave1: TSaveDialog;
  progInfos: TProgressBar;
  btnText: TButton;
  txt1: TEdit;
  panel3: TPanel;
  txtInfos: TLabel;
  panel4: TPanel;
  txtBSS: TLabel;
  progBSS: TProgressBar;
  panel5: TPanel;
  txtUnit: TLabel;
  progUnit: TProgressBar;
  panel6: TPanel;
  txtType: TLabel;
  progType: TProgressBar;
  panel7: TPanel;
  txtForm: TLabel;
  progForm: TProgressBar;
  procedure btnLoadClick(Sender: TObject);
  procedure btnTextClick(Sender: TObject);
  procedure btnUpdateClick(Sender: TObject);
end;
```

The interface components map directly to file processing tasks:
* `btnLoad`: Invokes `TOpenDialog` (`dlgOpen1`) to select an `.idp` project file [idp2txt/Main.pas:182-187]().
* `btnText`: Triggers export of project contents to a text file using `TSaveDialog` (`dlgSave1`).
* `btnUpdate`: Converts or saves newer project formats (e.g., IDP-3).
* Progress bars (`progInfos`, `progBSS`, `progUnit`, `progType`, `progForm`) provide visual feedback during batch serialization parsing.

Sources: `idp2txt/Main.pas:10-40`, `idp2txt/Main.dfm:1-198`

---

## 3. Core Data Types and Parsing Engine

To interpret binary project files, `Main.pas` replicates key data structures and type enumeration registries from the core IDR engine.

### The `LKind` Type System

The `LKind` enumeration defines all recognized language and metadata types, spanning basic scalar types up to complex Delphi language constructs, version-specific unicode strings, and exception handling blocks:

```pascal
LKind = (
  ikUnknown, ikInteger, ikChar, ikEnumeration, ikFloat,
  ikString, ikSet, ikClass, ikMethod, ikWChar,
  ikLString, ikWString, ikVariant, ikArray, ikRecord,
  ikInterface, ikInt64, ikDynArray, ikUString, ikClassRef,
  ikPointer, ikProcedure, ik16, ik17, ik18, ik19, ik1A,
  ik1B, ik1C, ik1D, ik1E, ik1F, ikCString, ikWCString,
  ikResString, ikVMT, ikGUID, ikRefine, ikConstructor,
  ikDestructor, ikProc, ikFunc, ikLoc, ikData, ikDataLink,
  ikExceptName, ikExceptHandler, ikExceptCase, ikSwitch,
  ikCase, ikFixup, ikThreadVar, ikTry
);
```

### Parsing Pipeline (`read_info`)

The `read_info` procedure parses individual info records from memory streams (`TMemoryStream`), extracting metadata items, type specifiers, Pcode blocks, and cross-reference (`XRef`) lists:

```mermaid
graph TD
    subgraph "Stream Parsing Pipeline"
      S1["TMemoryStream"] -->|Reads LKind| S2["read_info"]
      S2 -->|Extracts| S3["KB Index & Name"]
      S2 -->|Extracts| S4["Type Identifier"]
      S2 -->|Extracts| S5["Pcode Bytecode"]
      S2 -->|Extracts| S6["XRef Records"]
    end
```
Sources: `idp2txt/Main.pas:42-94`, `idp2txt/Main.pas:189-246`

---

## 4. Build Configuration and Project Environment

The utility is configured for compilation under Borland Delphi 7 via `idp2txt.cfg` and `idp2txt.dof`. 

### Compiler Options and Search Paths

* **Search Path**: Configured to include parent directories (`SearchPath=..`) to share core definitions with the main IDR codebase [idp2txt/idp2txt.dof:97]().
* **Memory Limits**: Minimum stack size set to 16 KB and maximum stack size set to 1 MB [idp2txt/idp2txt.cfg:33]().
* **Compiler Directives**: Strict type-checking and optimization flags are adjusted for stream parsing compatibility (e.g., stack frames enabled `-$W+`, complete boolean evaluation `-$B-`) [idp2txt/idp2txt.cfg:1-25]().

Sources: `idp2txt/idp2txt.cfg:1-44`, `idp2txt/idp2txt.dof:1-101`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)
- [Def_main.pas](Def_main.pas)
- [Disasm.pas](Disasm.pas)
- [Misc.pas](Misc.pas)

</details>



This page provides definitions for key terms and concepts used within the IDR (Interactive Delphi Reconstructor) codebase, along with relevant code pointers to aid understanding of their implementation and usage.

### BJL (Branch-Jump-Loop)
BJL refers to the analysis and reconstruction of control flow structures, specifically branches, jumps, and loops, within the decompilation process. The `TDecompileEnv` class contains methods dedicated to this analysis, such as `GetBJLRange`, `CreateBJLSequence`, `UpdateBJLList`, and `BJLAnalyze` [Decompiler.pas:84-88](). These methods are crucial for transforming low-level assembly jumps into high-level structured programming constructs like `if/else`, `for`, `while`, and `repeat` loops.

**Diagram: BJL Control Flow Reconstruction**
```mermaid
graph TD
    A[Start Decompilation] --> B{Instruction at current address?};
    B -- Yes --> C[Analyze Instruction];
    C --> D{Is it a Jump/Branch?};
    D -- Yes --> E[Identify Jump Target];
    E --> F[Determine Branch Type (Conditional/Unconditional)];
    F --> G[Call TDecompileEnv.GetBJLRange];
    G --> H[Call TDecompileEnv.CreateBJLSequence];
    H --> I[Call TDecompileEnv.UpdateBJLList];
    I --> J[Call TDecompileEnv.BJLAnalyze];
    J --> K{Pattern Matched?};
    K -- Yes --> L[Reconstruct High-Level Control Flow (e.g., IF, LOOP)];
    K -- No --> M[Handle as unstructured jump];
    L --> N[Continue Decompilation];
    M --> N;
    B -- No --> N;
    N --> O[End Decompilation];
```
Sources:
* [Decompiler.pas:84-88]()

### BPL (Borland Package Library)
BPL files are dynamically loadable packages used by Delphi applications, similar to DLLs. IDR can detect and analyze BPL exports as part of its heuristic pattern matching [Decompiler.pas:1-168]().

Sources:
* [Decompiler.pas:1-168]()

### cfSkip
`cfSkip` is a flag within the `TCFlags` enumeration [Def_main.pas:110]() used to mark instructions that should be skipped during certain analysis passes, particularly in the decompiler. This flag helps in optimizing the decompilation process by avoiding redundant analysis of already processed or irrelevant instructions.

Sources:
* [Def_main.pas:110]()

### DCU (Delphi Compiled Unit)
DCU files are compiled Delphi unit files. While IDR primarily works with compiled executables, understanding the structure of DCU files is fundamental to Delphi reverse engineering, as they contain compiled Pascal code and metadata. IDR's analysis engines implicitly deal with the concepts derived from DCU compilation, such as RTTI and VMTs.

Sources:
* [Def_main.pas:1-221]()

### DisType
`DisType` is an enumeration [Disasm.pas:8-22]() that defines the various processor architectures supported by the disassembler, such as `distX86` (Intel x86 32-bit mode), `distMips`, `distArm`, etc. This allows the disassembler to correctly interpret machine code for different CPU types.

Sources:
* [Disasm.pas:8-22]()

### EurekaLog
EurekaLog is a popular exception tracer and bug reporting tool for Delphi applications. Its presence in the build configuration (`Idr.dof`) suggests that IDR itself uses EurekaLog for error reporting and debugging during its development and operation.

Sources:
* [Decompiler.pas:1-168]()

### FStack
`FStack` refers to the floating-point register stack, specifically within the context of the decompiler's simulation of CPU state. The `TDecompileEnv` class has a `FStack` member [Decompiler.pas:61]() of type `Regs` to track the state of floating-point registers during decompilation. The `TDecompiler` class also has methods like `FPush`, `FPop`, `FGet`, `FSet`, and `FXch` [Decompiler.pas:123-127]() to manipulate this stack, and `SimulateFloatInstruction` [Decompiler.pas:152]() to handle floating-point operations.

**Diagram: Floating-Point Stack Simulation**
```mermaid
graph TD
    A[Decompiler] --> B[TDecompileEnv.FStack];
    B --> C[Regs (Floating-Point Registers)];
    C --> D[TDecompiler.FPush(item)];
    C --> E[TDecompiler.FPop(): PITEM];
    C --> F[TDecompiler.FGet(idx): PItem];
    C --> G[TDecompiler.FSet(idx, val)];
    C --> H[TDecompiler.FXch(idx1, idx2)];
    A --> I[SimulateFloatInstruction(curAdr)];
    I --> C;
```
Sources:
* [Decompiler.pas:61]()
* [Decompiler.pas:123-127]()
* [Decompiler.pas:152]()

### IDC (IDA Pro Script)
IDC refers to the scripting language used by IDA Pro, a widely used disassembler and debugger. IDR includes functionality to generate IDC scripts (`IDCGen.pas`) [Misc.pas:1-132](), allowing its analysis results to be imported and further processed within IDA Pro.

Sources:
* [Misc.pas:1-132]()

### IDP (IDR Project File)
IDP is the proprietary project file format used by IDR to save its analysis results, metadata, and user annotations. The `idp2txt` utility [Misc.pas:1-132]() is a standalone tool designed to convert these IDP project files into a human-readable text format.

Sources:
* [Misc.pas:1-132]()

### KB (Knowledge Base)
The Knowledge Base (`KnowledgeBase.pas`) is a central component of IDR that stores signatures, type definitions, and other recognized patterns. It's used for identifying known library functions, data structures, and compiler idioms. The `Def_know` unit [Misc.pas:5]() defines structures and constants related to the knowledge base.

Sources:
* [Misc.pas:5]()

### LKind
`LKind` is an enumeration [Def_main.pas:24-76]() defined in `Def_main.pas` that represents the various kinds of types recognized by IDR. This includes fundamental types like `ikInteger`, `ikChar`, `ikFloat`, and `ikString`, as well as Delphi-specific types such as `ikClass`, `ikMethod`, `ikLString`, `ikDynArray`, `ikVMT`, and `ikInterface`. It also includes internal IDR-specific classifications like `ikRefine` (for code that needs further analysis), `ikLoc` (local variable), `ikData`, and `ikFixup`. The `GetTypeKind` function [Misc.pas:79]() in `Misc.pas` can determine the `LKind` of a given type name.

**Table: Selected LKind Values and Descriptions**

| LKind Value | Description |
|---|---|
| `ikUnknown` | User-defined or unrecognized type |
| `ikInteger` | Integer type |
| `ikFloat` | Floating-point type |
| `ikString` | ShortString type |
| `ikClass` | Class type |
| `ikMethod` | Method type |
| `ikLString` | AnsiString type |
| `ikDynArray` | Dynamic array type |
| `ikUString` | UnicodeString type (Delphi 2009+) |
| `ikVMT` | Virtual Method Table |
| `ikProc` | Procedure |
| `ikFunc` | Function |
| `ikLoc` | Local variable |
| `ikData` | Data segment |
| `ikFixup` | Relocation/Fixup entry |

Sources:
* [Def_main.pas:24-76]()
* [Misc.pas:79]()

### MDisasm
`MDisasm` refers to the Microsoft Disassembler library (`dis.dll`) that IDR wraps to perform the actual instruction disassembly. The `Disasm.pas` unit [Disasm.pas:1-1154]() provides the interface and structures for interacting with this external library, including the `TDIS` class [Disasm.pas:170]() which represents the disassembler object.

Sources:
* [Disasm.pas:1-1154]()
* [Disasm.pas:170]()

### RTTI (Run-Time Type Information)
RTTI is a Delphi feature that allows an application to query the type of an object at runtime. IDR extracts RTTI information (`cfRTTI` flag [Def_main.pas:86]()) to reconstruct class hierarchies, method tables, and property information, which is crucial for accurate decompilation and understanding object-oriented Delphi applications. The `GetRTTIRecordSize` function [Misc.pas:80]() in `Misc.pas` is used to determine the size of an RTTI record.

Sources:
* [Def_main.pas:86]()
* [Misc.pas:80]()

### TCFlags
`TCFlags` is a set of flags [Def_main.pas:78-112]() used throughout IDR to mark properties of code addresses or instructions. These flags provide detailed information about the nature of the code or data at a specific address, guiding various analysis passes. Examples include `cfCode` (marks code), `cfData` (marks data), `cfCall` (marks a call instruction), `cfProcStart` (marks the beginning of a procedure), `cfRTTI` (marks RTTI data), `cfLoop` (marks a loop), and `cfSkip` (marks an instruction to be skipped). Functions like `SetFlag`, `ClearFlag`, and `IsFlagSet` [Misc.pas:102-103]() are used to manage these flags.

**Diagram: TCFlags Usage in Analysis**
```mermaid
graph TD
    A[Binary Analysis Engine] --> B{Instruction Address?};
    B -- Yes --> C[Read TCFlags for Address];
    C --> D{Is cfCode Set?};
    D -- Yes --> E[Perform Code Analysis];
    D -- No --> F{Is cfData Set?};
    F -- Yes --> G[Perform Data Analysis];
    F -- No --> H{Is cfRTTI Set?};
    H -- Yes --> I[Extract RTTI Information];
    H -- No --> J{Is cfSkip Set?};
    J -- Yes --> K[Skip Instruction];
    J -- No --> L[Default Handling];
    E --> M[Update Flags (e.g., cfCall, cfProcStart)];
    G --> M;
    I --> M;
    K --> M;
    L --> M;
    M --> N[Continue Analysis];
```
Sources:
* [Def_main.pas:78-112]()
* [Misc.pas:102-103]()

### TDisInfo
`TDisInfo` is a record structure [Decompiler.pas:110]() (likely defined in `Def_disasm.pas` but not shown in the provided snippet) that holds the detailed information about a disassembled instruction. It's populated by the disassembler (`MDisasm`) and used by the decompiler (`TDecompiler`) to interpret the instruction's opcode, operands, and other attributes. The `TDecompiler` class has a `DisaInfo` member of this type [Decompiler.pas:110]().

Sources:
* [Decompiler.pas:110]()

### TRMTA (Termination Type)
`TRMTA` is an enumeration [Disasm.pas:25-44]() that describes the architecture-dependent termination type of a basic block of instructions. It indicates how a block of code ends, such as `trmtaFallThrough` (execution continues to the next instruction), `trmtaJmpNear` (a near jump), `trmtaRet` (a return instruction), or `trmtaCallNear32` (a 32-bit near call). This information is crucial for control flow analysis.

Sources:
* [Disasm.pas:25-44]()

### VMT (Virtual Method Table)
VMTs are a core component of Delphi's object-oriented programming model, used to implement polymorphism. A VMT is a table of pointers to the virtual methods of a class. IDR identifies and analyzes VMTs (`cfVTable` flag [Def_main.pas:109]()) to reconstruct class hierarchies and method dispatch mechanisms. The `VmtListRec` record [Def_main.pas:190]() stores information about identified VMTs, including their address and name. The `GetStopAt` function [Misc.pas:75]() might be related to VMT analysis.

Sources:
* [Def_main.pas:109]()
* [Def_main.pas:190]()
* [Misc.pas:75]()

### XRef (Cross-Reference)
XRef refers to cross-references, which are links between different parts of the code or data. For example, a call instruction to a function creates a cross-reference from the call site to the function's entry point. IDR tracks XRefs to understand code relationships. The `AddFieldXref` procedure [Misc.pas:19]() is used to add cross-references for fields.

Sources:
* [Misc.pas:19]()
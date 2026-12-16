<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



## Purpose and Scope

The decomp-toolkit is a comprehensive utility designed to facilitate the decompilation of GameCube and Wii games. It provides a collection of tools for analyzing, splitting, and manipulating binary files common to these platforms, such as DOL executables and REL modules. The toolkit serves both as a command-line tool for developers and as a core component for decompilation project build systems.

Unlike other approaches that rely on multiple disparate tools, decomp-toolkit aims to provide all necessary functionality in a single portable binary, simplifying setup and integration into decompilation projects. For details on the specific commands available, see [Command Line Interface](#2.1).

Sources: [README.md:6-9](), [README.md:59-67]()

## Key Features and Capabilities

decomp-toolkit offers several critical capabilities for GameCube/Wii decompilation:

1. **Binary Analysis** - Automatically identifies function boundaries, performs relocation tracking, and analyzes code and data sections with high accuracy
2. **Object Splitting** - Splits original binaries into relocatable objects for use in the matching process
3. **Linker Script Generation** - Creates linker scripts compatible with original tools (Metrowerks CodeWarrior)
4. **Direct Object File Writing** - Writes ELF objects directly without requiring an external assembler
5. **Binary Format Conversion** - Supports conversion between DOL, ELF, and REL formats
6. **Archive Handling** - Works with various archive formats common to GameCube/Wii games

The tools are designed to be highly accurate and performant, focusing on automating tedious setup tasks and allowing developers to focus on matching code.

Sources: [README.md:98-131](), [Cargo.toml:1-13]()

## Core Concepts in Matching Decompilation

A matching decompilation project aims to rewrite a game's source code in a way that compiles back to the exact same binary as the original game. For GameCube and Wii titles, this typically involves using the same compiler as the original developers (Metrowerks CodeWarrior).

### Binary Split Process

```mermaid
flowchart LR
    subgraph "Original Game"
        OriginalBinary["Original DOL/REL"]
    end
    
    subgraph "Decompilation Process"
        OriginalBinary --> Split["dtk dol split"]
        Split --> RelocatableObjects["Relocatable Objects (.o)"]
        RelocatableObjects --> Linker["mwldeppc (Linker)"]
        
        SourceCode["Source Code (.c/.cpp)"] --> Compiler["mwcceppc (Compiler)"]
        Compiler --> DecompiledObjects["Decompiled Objects (.o)"]
        DecompiledObjects --> Linker
        
        Linker --> CompiledBinary["Compiled Binary"]
        
        CompiledBinary --> Comparison["Byte-for-byte comparison"]
        OriginalBinary --> Comparison
    end
    
    style OriginalBinary fill:#f9f9f9,stroke:#333
    style CompiledBinary fill:#f9f9f9,stroke:#333
```

The process involves:
1. Splitting the original binary into relocatable objects
2. Writing C/C++ code to reproduce specific objects
3. Compiling the new code with the same compiler
4. Linking with remaining objects from the original
5. Verifying the compiled binary matches the original

Sources: [README.md:71-90]()

## System Architecture

The decomp-toolkit is organized around a modular architecture with several key components:

```mermaid
graph TD
    CLI["Command Line Interface (dtk)"] --> CommandDispatcher["Command Dispatcher"]
    
    CommandDispatcher --> DOLCommands["DOL Commands"]
    CommandDispatcher --> ELFCommands["ELF Commands"]
    CommandDispatcher --> RELCommands["REL Commands"]
    CommandDispatcher --> VFSCommands["VFS Commands"]
    CommandDispatcher --> UtilityCommands["Utility Commands"]
    
    DOLCommands & ELFCommands & RELCommands --> ObjectProcessing["Object Processing"]
    
    ObjectProcessing --> ObjectDataStructures["Object Data Structures"]
    ObjectProcessing --> BinaryAnalysis["Binary Analysis"]
    
    BinaryAnalysis --> ControlFlowAnalysis["Control Flow Analysis"]
    BinaryAnalysis --> RelocationTracking["Relocation Tracking"]
    BinaryAnalysis --> FunctionAnalysis["Function Slicing"]
    
    ObjectDataStructures --> Sections["Sections"]
    ObjectDataStructures --> Symbols["Symbols"]
    ObjectDataStructures --> Relocations["Relocations"]
    
    VFSCommands --> VirtualFileSystem["Virtual File System"]
    VirtualFileSystem --> FileContainers["File Containers (Archives, Images)"]
    
    style CLI fill:#f9f9f9,stroke:#333
    style ObjectProcessing fill:#f9f9f9,stroke:#333
    style BinaryAnalysis fill:#f9f9f9,stroke:#333
```

The architecture centers around:
- A CLI interface that dispatches to specific command handlers
- Core object processing system for handling binary formats
- Binary analysis components for code and data analysis
- Virtual file system for accessing various container formats

Sources: [Cargo.toml:28-82]()

## Object Processing Pipeline

The core functionality revolves around an object processing pipeline that handles various binary formats:

```mermaid
flowchart TD
    InputBinaries["Input Binaries"] --> FormatDetection["Format Detection"]
    
    FormatDetection -- "DOL" --> ProcessDOL["DOL Processor"]
    FormatDetection -- "ELF" --> ProcessELF["ELF Processor"]
    FormatDetection -- "REL" --> ProcessREL["REL Processor"]
    
    ProcessDOL & ProcessELF & ProcessREL --> ObjInfo["ObjInfo\nUnified Object Representation"]
    
    ObjInfo --> BinaryAnalysis["Binary Analysis"]
    BinaryAnalysis -- "Updates" --> ObjInfo
    
    ObjInfo --> Splitting["Object Splitting"]
    Splitting --> SplitObjects["Split Objects"]
    
    ObjInfo --> CodeGeneration["Code Generation"]
    CodeGeneration --> AssemblyOutput["Assembly Output"]
    CodeGeneration --> LinkerScripts["Linker Scripts"]
    
    ObjInfo --> FormatConversion["Format Conversion"]
    FormatConversion --> OutputFormats["ELF/DOL/REL Output"]
    
    style ObjInfo fill:#f9f9f9,stroke:#333
    style BinaryAnalysis fill:#f9f9f9,stroke:#333
```

The pipeline:
1. Detects and processes input binary formats
2. Converts them to a unified internal representation
3. Performs binary analysis to understand code and data
4. Splits objects according to configuration
5. Generates output in required formats

Sources: [README.md:98-131]()

## Binary Analysis Capabilities

One of the key strengths of decomp-toolkit is its binary analysis system:

| Analysis Type | Purpose | Capabilities |
|---------------|---------|--------------|
| Function Boundary Analysis | Identify function start/end points | Distinguishes tail calls from control flow with high accuracy |
| Signature Analysis | Identify common functions | Uses database of known Metrowerks and SDK signatures |
| Relocation Analysis | Rebuild relocations | Analyzes control flow to accurately recreate relocation entries |
| Section Analysis | Identify code/data sections | Categorizes binary sections based on usage patterns |
| Object Analysis | Identify data types | Detects string literals, wide strings, and data structures |

The analysis is performed using a sophisticated system that builds on control flow analysis, relocation tracking, and function slicing:

```mermaid
graph TD
    ObjInfo["ObjInfo"] --> Analyzer["AnalyzerState"]
    
    Analyzer --> ControlFlow["Control Flow Analysis"]
    Analyzer --> RelocTracker["Relocation Tracking"]
    Analyzer --> FunctionSlices["Function Slicing"]
    
    ControlFlow --> FunctionDetection["Function Detection"]
    FunctionDetection --> BoundaryIdentification["Boundary Identification"]
    
    RelocTracker --> RelocationTable["Relocation Tables"]
    
    FunctionSlices --> BasicBlocks["Basic Blocks"]
    FunctionSlices --> BranchAnalysis["Branch Analysis"]
    FunctionSlices --> PrologueEpilogue["Prologue/Epilogue Detection"]
    
    Analyzer --> AnalysisPasses["Analysis Passes"]
    AnalysisPasses --> CtorsDtors["Constructors/Destructors"]
    AnalysisPasses --> ExceptionTables["Exception Tables"]
    
    style Analyzer fill:#f9f9f9,stroke:#333
    style ControlFlow fill:#f9f9f9,stroke:#333
    style RelocTracker fill:#f9f9f9,stroke:#333
```

Sources: [README.md:98-116]()

## Object Splitting System

The object splitting system is a core component that enables the matching process:

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> ProjectConfig["Project Configuration"]
    
    ProjectConfig --> SplitConfig["Split Configuration"]
    SplitConfig --> UpdateSplits["update_splits"]
    
    UpdateSplits --> SplitSpecialSections["Split Special Sections\n(ctors/dtors/extab)"]
    UpdateSplits --> CreateGapSplits["Create Gap Splits"]
    UpdateSplits --> ValidateSplits["Validate Splits"]
    UpdateSplits --> ResolveLinkOrder["Resolve Link Order"]
    
    UpdateSplits --> SplitObj["split_obj"]
    
    SplitObj --> CreateUnitObjs["Create Unit Objects"]
    CreateUnitObjs --> HandleSymbols["Handle Symbols"]
    CreateUnitObjs --> HandleRelocations["Handle Relocations"]
    
    SplitObj --> WriteObjects["Write Object Files"]
    SplitObj --> GenerateLdscript["Generate Linker Script"]
    SplitObj --> WriteAsm["Write Assembly (Optional)"]
    
    style ObjInfo fill:#f9f9f9,stroke:#333
    style SplitObj fill:#f9f9f9,stroke:#333
    style ResolveLinkOrder fill:#f9f9f9,stroke:#333
```

The splitting process:
1. Uses a project configuration to guide the splitting
2. Automatically handles special sections like constructors/destructors
3. Creates splits according to configuration and heuristics
4. Resolves dependencies using topological sort
5. Writes object files and generates a linker script

Sources: [README.md:117-130]()

## Command Interface

The toolkit provides a rich set of commands through its CLI interface:

```mermaid
graph LR
    CLI["dtk CLI"] --> FileCommands["File Format Commands"]
    CLI --> UtilityCommands["Utility Commands"]
    CLI --> ArchiveCommands["Archive Commands"]
    
    FileCommands --> DOL["dol commands\n(info/split/diff/apply/config)"]
    FileCommands --> ELF["elf commands\n(disasm/fixup/elf2dol)"]
    FileCommands --> REL["rel commands\n(info/merge)"]
    FileCommands --> RSO["rso commands\n(info/make)"]
    
    UtilityCommands --> Demangle["demangle"]
    UtilityCommands --> Map["map"]
    UtilityCommands --> Shasum["shasum"]
    UtilityCommands --> Compression["compression commands\n(yay0/yaz0/nlzss)"]
    
    ArchiveCommands --> VFS["vfs commands\n(ls/cp)"]
    ArchiveCommands --> Disc["disc commands\n(info/extract/convert/verify)"]
    ArchiveCommands --> Archive["archive commands\n(rarc/u8/wad)"]
    
    style CLI fill:#f9f9f9,stroke:#333
```

The commands are organized into logical groups that handle different aspects of the decompilation process:
- File format commands for manipulating DOL, ELF, REL, and RSO files
- Utility commands for common tasks like demangling symbols
- Archive commands for working with container formats

Sources: [README.md:132-596]()

## Usage in Decompilation Projects

The toolkit is designed to be integrated into decompilation project build systems. A typical workflow would be:

1. Initialize a project configuration with `dtk dol config`
2. Split the original binary with `dtk dol split`
3. Write C/C++ implementations for functions
4. Compile and link with original objects
5. Verify matches with original binary
6. Update symbol information with `dtk dol apply`

For ease of use, the [dtk-template](https://github.com/encounter/dtk-template) repository provides a ready-to-use project structure and build system that utilizes decomp-toolkit.

Sources: [README.md:8-12](), [README.md:255-260]()

## Integration with Other Tools

decomp-toolkit is designed to work alongside other common decompilation tools:

- [objdiff](https://github.com/encounter/objdiff) - For visual comparisons between decompiled and original code
- [decomp.me](https://decomp.me) - For collaborative function matching

The toolkit can also replace many of the functions typically provided by devkitPro and the GNU toolchain, eliminating dependencies and simplifying project setup.

Sources: [README.md:65-67]()

---


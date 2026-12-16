# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/mod.rs](src/cmd/mod.rs)
- [src/main.rs](src/main.rs)
- [src/obj/mod.rs](src/obj/mod.rs)

</details>



This document provides an overview of the core architecture of decomp-toolkit, a system designed to aid in the decompilation of GameCube/Wii executables. It explains the high-level structure of the system, its main components, and how they interact with each other.

For more detailed information about the Command Line Interface, see [Command Line Interface](#2.1). For details about the core data structures that represent object files, see [Object Data Model](#2.2).

## System Overview

The decomp-toolkit is organized around a command-line interface that dispatches various subcommands to handle different file formats and operations related to GameCube/Wii decompilation. At its core, the system processes object files of different formats (DOL, ELF, REL, RSO) using a unified object representation, and provides tools for analyzing, manipulating, and converting these files.

```mermaid
graph TD
    subgraph "Command Layer"
        CLI["CLI Entry Point"]
        CMD["Command Dispatcher"]
        SUB["Subcommands"]
    end
    
    subgraph "Core Processing"
        OBJ["Object Processing"]
        ANA["Binary Analysis"]
    end
    
    subgraph "File Format Support"
        DOL["DOL Processing"]
        ELF["ELF Processing"]
        REL["REL Processing"]
        RSO["RSO Processing"]
        VFS["Virtual File System"]
    end
    
    CLI --> CMD
    CMD --> SUB
    SUB --> DOL
    SUB --> ELF
    SUB --> REL
    SUB --> RSO
    SUB --> VFS
    
    DOL & ELF & REL & RSO --> OBJ
    OBJ <--> ANA
```

Sources: [src/main.rs:1-191](), [src/cmd/mod.rs:1-20]()

## Command Structure

The toolkit is structured as a command-line application with a top-level parser that handles global options and dispatches to specific subcommands. Each subcommand handles a specific type of operation or file format.

```mermaid
classDiagram
    class TopLevel {
        command: SubCommand
        chdir: Option~PathBuf~
        log_level: Option~LogLevel~
        version: bool
        no_color: bool
    }
    
    class SubCommand {
        <<enum>>
        Alf
        Ar
        Demangle
        Disc
        Dol
        Dwarf
        Elf
        Elf2Dol
        Map
        Nlzss
        Rarc
        Rel
        Rso
        Shasum
        U8
        Vfs
        Yay0
        Yaz0
        Wad
    }
    
    TopLevel --> SubCommand : contains
```

The entry point of the application parses command-line arguments, sets up logging, changes the working directory if requested, and then dispatches to the appropriate command handler based on the chosen subcommand.

Sources: [src/main.rs:67-110](), [src/main.rs:120-191]()

## Core Object Model

At the heart of the toolkit is the `ObjInfo` structure, which provides a unified representation of object files regardless of their original format. This model is used throughout the system for processing, analyzing, and transforming object files.

```mermaid
classDiagram
    class ObjInfo {
        kind: ObjKind
        architecture: ObjArchitecture
        name: String
        symbols: ObjSymbols
        sections: ObjSections
        entry: Option~u64~
        mw_comment: Option~MWComment~
        split_meta: Option~SplitMeta~
        sda2_base: Option~u32~
        sda_base: Option~u32~
        stack_address: Option~u32~
        stack_end: Option~u32~
        db_stack_addr: Option~u32~
        arena_lo: Option~u32~
        arena_hi: Option~u32~
        link_order: Vec~ObjUnit~
        blocked_relocation_sources: AddressRanges
        blocked_relocation_targets: AddressRanges
        known_functions: BTreeMap~SectionAddress, Option~u32~~
        module_id: u32
        unresolved_relocations: Vec~RelReloc~
        
        new()
        add_symbol()
        add_split()
        is_unit_autogenerated()
        code_size()
        data_size()
    }
    
    class ObjKind {
        <<enum>>
        Executable
        Relocatable
    }
    
    class ObjArchitecture {
        <<enum>>
        PowerPc
    }
    
    class ObjSymbols {
        add()
        get()
        get_mut()
        iter()
    }
    
    class ObjSections {
        new()
        get()
        get_mut()
        iter()
        all_splits()
    }
    
    class ObjUnit {
        name: String
        autogenerated: bool
        comment_version: Option~u8~
        order: Option~i32~
    }
    
    ObjInfo --> ObjKind : uses
    ObjInfo --> ObjArchitecture : uses
    ObjInfo --> ObjSymbols : contains
    ObjInfo --> ObjSections : contains
    ObjInfo --> "0..*" ObjUnit : contains
```

The `ObjInfo` structure contains:
- Basic information about the object file (kind, architecture, name)
- Sections and symbols data
- Linker-generated values (SDA bases, stack information, arena boundaries)
- Module information for relocatable modules
- Splits information for object decomposition

Sources: [src/obj/mod.rs:31-337]()

## Processing Pipeline

The toolkit implements a processing pipeline that handles various file formats and operations. Files are processed through a series of stages, from format detection to analysis, transformation, and output.

```mermaid
flowchart LR
    Input["Input Files"] --> Detection["Format Detection"]
    
    subgraph "Format-Specific Processing"
        DOL["DOL Processing"]
        ELF["ELF Processing"]
        REL["REL Processing"]
        RSO["RSO Processing"]
    end
    
    Detection --> DOL & ELF & REL & RSO
    
    subgraph "Core Processing"
        OBJ["ObjInfo Creation"]
        ANA["Binary Analysis"]
        SPL["Splitting"]
    end
    
    DOL & ELF & REL & RSO --> OBJ
    OBJ --> ANA
    ANA --> SPL
    
    subgraph "Output Generation"
        ASM["Assembly Generation"]
        LD["Linker Script Generation"]
        OUT["Output Format Conversion"]
    end
    
    SPL --> ASM & LD & OUT
```

The pipeline stages include:
1. Input file reading and format detection
2. Format-specific processing to extract file information
3. Creation of the unified `ObjInfo` representation
4. Binary analysis to identify functions, relocations, etc.
5. Object splitting for decomposition
6. Generation of output files (assembly, linker scripts, converted binaries)

Sources: [src/main.rs:166-186](), [src/obj/mod.rs:90-121]()

## Modules and Components

The toolkit is organized into several key modules:

| Module | Description |
|--------|-------------|
| `cmd` | Contains subcommand implementations for different file formats and operations |
| `obj` | Defines the core object representation used throughout the system |
| `analysis` | Implements binary analysis functionality, including control flow analysis |
| `util` | Provides utility functions and helpers |
| `vfs` | Implements a virtual file system for accessing various archive formats |

Each module is responsible for a specific aspect of the toolkit's functionality, with clear interfaces between them to maintain separation of concerns.

Sources: [src/main.rs:11-16](), [src/cmd/mod.rs:1-20]()

## Data Flow

The following diagram illustrates the data flow through the decomp-toolkit system, from input files to analysis results and output files:

```mermaid
graph TD
    subgraph "Input Sources"
        DOL_IN["DOL Files"]
        ELF_IN["ELF Files"]
        REL_IN["REL Files"]
        RSO_IN["RSO Files"]
    end
    
    subgraph "Core Processing"
        PARSE["File Parsing"]
        OBJ_CREATE["ObjInfo Creation"]
        ANALYZE["Binary Analysis"]
        TRANSFORM["Transformation"]
    end
    
    subgraph "Output Generation"
        SPLIT["Object Splitting"]
        ASM["Assembly Generation"]
        LD["Linker Script Generation"]
        FMT_CONV["Format Conversion"]
    end
    
    DOL_IN & ELF_IN & REL_IN & RSO_IN --> PARSE
    PARSE --> OBJ_CREATE
    OBJ_CREATE --> ANALYZE
    ANALYZE --> TRANSFORM
    TRANSFORM --> SPLIT
    SPLIT --> ASM & LD & FMT_CONV
```

This flow shows how data moves through the system:
1. Input files are parsed according to their format
2. The parsed data is used to create an `ObjInfo` instance
3. The `ObjInfo` is analyzed to extract additional information
4. The analyzed object can be transformed (e.g., split into multiple objects)
5. The transformed objects are used to generate output files

Sources: [src/obj/mod.rs:90-121](), [src/main.rs:166-186]()

## Error Handling

The toolkit uses the `anyhow` library for error handling, which provides a flexible and extensible error system. Commands return `Result<(), Error>` to indicate success or failure, and errors are propagated up the call stack to be handled by the main function.

Errors are logged with detailed context information to help diagnose issues, and the application returns appropriate exit codes to indicate success or failure to the calling process.

Sources: [src/main.rs:166-190](), [src/obj/mod.rs:142-164]()

## Extensibility

The architecture is designed to be extensible, allowing for the addition of new file formats, analysis techniques, and transformations. The command structure makes it easy to add new subcommands, and the unified object representation provides a consistent interface for different components to interact with object files.

The modular design ensures that new functionality can be added with minimal changes to existing code, and the clear separation of concerns makes it easier to understand and modify individual components.

Sources: [src/main.rs:88-110](), [src/cmd/mod.rs:1-20]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/mod.rs](src/cmd/mod.rs)
- [src/main.rs](src/main.rs)

</details>



This page documents the command-line interface (CLI) structure of decomp-toolkit, explaining the argument handling system and command dispatch mechanism. For details about specific commands and their functionality, see the individual command pages in sections [DOL Processing](#3), [REL and RSO Processing](#4), and others.

## Overview

The decomp-toolkit provides a unified command-line interface that follows a subcommand pattern, similar to Git or Docker. The interface processes global arguments applicable to all commands, and then dispatches to specific command handlers based on the subcommand provided.

```mermaid
flowchart TD
    USER["User"] -->|"Invokes"| CLI["decomp-toolkit CLI"]
    CLI -->|"Parses arguments"| ARGS["Global Arguments"]
    CLI -->|"Identifies"| SUBCMD["Subcommand"]
    ARGS --> LOGGING["Log Level Control"]
    ARGS --> WORKDIR["Working Directory"]
    ARGS --> COLOR["Color Output Control"]
    SUBCMD --> DISPATCH["Command Dispatcher"]
    DISPATCH -->|"Routes to"| COMMANDS["Command Implementations"]
    COMMANDS --> DOL["DOL Commands"]
    COMMANDS --> ELF["ELF Commands"]
    COMMANDS --> REL["REL Commands"]
    COMMANDS --> VFS["VFS Commands"]
    COMMANDS --> MISC["Utility Commands"]
```

Sources: [src/main.rs:67-110](). [src/main.rs:120-186]().

## Global Arguments

The CLI supports several global arguments that apply to all commands:

| Argument | Description | Default |
|----------|-------------|---------|
| `-C <dir>` | Changes the working directory before command execution | Current directory |
| `-L <level>` | Sets the minimum logging level (error, warn, info, debug, trace) | info |
| `-V` | Prints version information and exits | - |
| `--no-color` | Disables colored output (also affected by NO_COLOR environment variable) | Colors enabled if supported |

These global arguments are processed before any command-specific arguments and affect the overall behavior of the toolkit.

Sources: [src/main.rs:67-86](), [src/main.rs:120-157]()

## Command Structure

The toolkit follows a simple syntax pattern:

```
decomp-toolkit [global args] <command> [command args]
```

Commands are implemented in separate modules within the codebase, each with its own argument structure and implementation. The main program dispatches control to the appropriate module based on the subcommand specified.

```mermaid
graph TD
    MAIN["main()"]-->|"Parses arguments"| TOP["TopLevel Args"]
    TOP-->GLOB["Process Global Args"]
    TOP-->SUBCMD["Identify SubCommand"]
    GLOB-->|"Set log level"| LOG["Configure Logging"]
    GLOB-->|"If specified"| DIR["Change Working Directory"]
    GLOB-->|"Configure"| COLOR["Color Output"]
    SUBCMD-->|"Dispatch to"| CMD["Command Handlers"]
    CMD-->DOL["dol: DOL file processing"]
    CMD-->ELF["elf: ELF file processing"]
    CMD-->REL["rel: REL file processing"]
    CMD-->RSO["rso: RSO file processing"]
    CMD-->VFS["vfs: Virtual filesystem"]
    CMD-->UTILS["Utility commands"]
```

Sources: [src/main.rs:120-186](), [src/cmd/mod.rs:1-19]()

## Available Commands

The toolkit provides a wide range of commands organized by functionality:

### Binary Format Commands

- **dol**: Process GameCube/Wii DOL executable files
- **elf**: Process ELF object files
- **elf2dol**: Convert ELF files to DOL format
- **rel**: Process GameCube/Wii REL modules
- **rso**: Process Wii RSO modules

### Archive Commands

- **ar**: Manipulate archive files
- **rarc**: Process Nintendo RARC archives
- **u8**: Process Nintendo U8 archives
- **wad**: Process Wii WAD files

### Compression Commands

- **nlzss**: Handle NLZSS compression
- **yay0**: Handle Yay0 compression
- **yaz0**: Handle Yaz0 compression

### Debugging Commands

- **dwarf**: Process DWARF debug information
- **map**: Process map files

### Utility Commands

- **alf**: Process ALF files (Audio Library File)
- **demangle**: Demangle symbol names
- **disc**: Handle GameCube/Wii disc images
- **shasum**: Calculate SHA checksums
- **vfs**: Virtual file system operations

Each command has its own set of subcommands and arguments that you can explore by using the `--help` flag after the command name.

Sources: [src/main.rs:88-110](), [src/cmd/mod.rs:1-19]()

## Command Implementation Structure

Each command is implemented as a separate module in the codebase. All command modules follow a consistent pattern:

```mermaid
classDiagram
    class "Command Module" {
        Args struct
        run(args: Args) -> Result
        process_* functions
        utility functions
    }
    
    class "Args" {
        subcommand: SubCommand
        common_options: Various
    }
    
    class "SubCommand" {
        variant1(Args1)
        variant2(Args2)
        ...
    }
    
    "Command Module" --> "Args" : defines
    "Command Module" --> "SubCommand" : defines
```

This structure allows for a consistent interface while providing flexibility for each command to define its own argument structure and implementation details.

Sources: [src/main.rs:166-186](), [src/cmd/mod.rs:1-19]()

## Execution Flow

When you run the decomp-toolkit, the execution follows this flow:

1. Parse command-line arguments using the `argp` crate
2. Process global arguments:
   - Configure logging level
   - Change working directory if requested
   - Configure color output
3. Identify the subcommand
4. Dispatch to the appropriate command handler
5. Execute the command-specific logic
6. Handle any errors that occur during execution

```mermaid
sequenceDiagram
    participant User
    participant Main as main()
    participant Argp as argp_version::from_env()
    participant Logging as tracing_subscriber
    participant Command as cmd::*::run()
    
    User->>Main: invokes with arguments
    Main->>Argp: parse arguments
    Argp-->>Main: return TopLevel with SubCommand
    Main->>Logging: configure based on args
    
    alt has chdir argument
        Main->>Main: change working directory
    end
    
    Main->>Command: dispatch to appropriate handler
    Command-->>Main: return Result
    
    alt command failed
        Main->>User: print error and exit(1)
    else command succeeded
        Main->>User: exit(0)
    end
```

Sources: [src/main.rs:120-191]()

## Error Handling

The toolkit uses the `anyhow` crate for error handling. Commands return `Result` types that are processed by the main function. If a command fails, the error is displayed with debug information, and the program exits with a non-zero status code.

Sources: [src/main.rs:187-190]()

## Conclusion

The command-line interface of decomp-toolkit provides a unified entry point to a wide range of functionality for GameCube/Wii decompilation tasks. The consistent command structure makes it easy to learn and use, while the subcommand pattern allows for clear organization of different features.

For details about specific commands, refer to their respective documentation sections:
- [DOL Processing](#3)
- [REL and RSO Processing](#4)
- [ELF Processing](#5)
- [Virtual File System](#10.1)

---

# Page: Object Data Model

# Object Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/objects.rs](src/analysis/objects.rs)
- [src/obj/mod.rs](src/obj/mod.rs)
- [src/obj/symbols.rs](src/obj/symbols.rs)

</details>



## Purpose and Scope

The Object Data Model is the core set of data structures that represent various object files (ELF, DOL, REL) within decomp-toolkit. This document describes the main components of this model and how they relate to each other. The model provides a unified representation for different object file formats, enabling the toolkit to perform operations like analysis, manipulation, and transformation consistently regardless of the original format.

For information about how these data structures are used in binary analysis, see [Binary Analysis](#6). For details on how objects are split into relocatable units, see [DOL Splitting](#3.1).

## Core Components

The Object Data Model consists of several key components that work together to represent an object file's structure, symbols, sections, and related metadata.

```mermaid
graph TD
    subgraph "Object Data Model"
        ObjInfo["ObjInfo"] --> ObjKind["ObjKind"]
        ObjInfo --> ObjArchitecture["ObjArchitecture"]
        ObjInfo --> ObjSymbols["ObjSymbols"]
        ObjInfo --> ObjSections["ObjSections"]
        ObjInfo --> ObjSplits["ObjSplits"]
        
        ObjSymbols --> ObjSymbol["ObjSymbol"]
        ObjSymbol --> ObjSymbolKind["ObjSymbolKind"]
        ObjSymbol --> ObjSymbolFlags["ObjSymbolFlags"]
        ObjSymbol --> ObjDataKind["ObjDataKind"]
        
        ObjSections --> ObjSection["ObjSection"]
        ObjSection --> ObjSectionKind["ObjSectionKind"]
        
        ObjSplits --> ObjSplit["ObjSplit"]
    end
```

Sources: [src/obj/mod.rs:31-337](), [src/obj/symbols.rs:23-128]()

### ObjInfo

`ObjInfo` is the central data structure that represents an entire object file. It contains all the information about the object file, including its type, architecture, symbols, sections, and metadata required for processing.

```mermaid
classDiagram
    class ObjInfo {
        +ObjKind kind
        +ObjArchitecture architecture
        +String name
        +ObjSymbols symbols
        +ObjSections sections
        +Option~u64~ entry
        +Option~MWComment~ mw_comment
        +Option~SplitMeta~ split_meta
        +Option~u32~ sda2_base
        +Option~u32~ sda_base
        +Option~u32~ stack_address
        +Vec~ObjUnit~ link_order
        +BTreeMap~SectionAddress, Option~u32~~ known_functions
        +u32 module_id
        +Vec~RelReloc~ unresolved_relocations
        +new(kind, architecture, name, symbols, sections)
        +add_symbol(in_symbol, replace)
        +add_split(section_index, address, split)
        +is_unit_autogenerated(unit)
        +code_size()
        +data_size()
    }
```

Sources: [src/obj/mod.rs:56-337]()

The `ObjInfo` structure tracks:
- Basic information about the object file (kind, architecture, name)
- All symbols and sections in the object
- Entry point (for executables)
- Metadata and linker-generated values (SDA bases, stack addresses)
- Link order for translation units
- Known functions (from .ctors, .dtors, and extab)
- Module ID and unresolved relocations (for REL files)

### Object Types and Architectures

The Object Data Model defines enumerations for the types of objects and supported architectures.

```mermaid
classDiagram
    class ObjKind {
        <<enumeration>>
        Executable
        Relocatable
    }
    
    class ObjArchitecture {
        <<enumeration>>
        PowerPc
    }
    
    class ObjUnit {
        +String name
        +bool autogenerated
        +Option~u8~ comment_version
        +Option~i32~ order
    }
```

Sources: [src/obj/mod.rs:31-54]()

- `ObjKind` indicates whether the object is fully linked (`Executable`) or can be linked with other objects (`Relocatable`).
- `ObjArchitecture` specifies the target architecture (currently only PowerPC is supported).
- `ObjUnit` represents information about a translation unit, which is used in the object splitting process.

## Symbols

Symbols are named entities within an object file that represent functions, variables, or other addressable elements.

```mermaid
classDiagram
    class ObjSymbol {
        +String name
        +Option~String~ demangled_name
        +u64 address
        +Option~SectionIndex~ section
        +u64 size
        +bool size_known
        +ObjSymbolFlagSet flags
        +ObjSymbolKind kind
        +Option~u32~ align
        +ObjDataKind data_kind
        +Option~u32~ name_hash
        +Option~u32~ demangled_name_hash
        +referenced_by(reloc_kind)
    }
    
    class ObjSymbolKind {
        <<enumeration>>
        Unknown
        Function
        Object
        Section
    }
    
    class ObjDataKind {
        <<enumeration>>
        Unknown
        Byte
        Byte2
        Byte4
        Byte8
        Float
        Double
        String
        ShiftJIS
        String16
        StringTable
        ShiftJISTable
        String16Table
        Int
        Short
    }
    
    class ObjSymbolFlags {
        <<flagset>>
        Global
        Local
        Weak
        Common
        Hidden
        Exported
        RelocationIgnore
        NoWrite
        Stripped
        NoExport
        NoReloc
    }
    
    class ObjSymbolFlagSet {
        +FlagSet~ObjSymbolFlags~ flags
        +scope()
        +is_local()
        +is_global()
        +is_common()
        +is_weak()
        +is_hidden()
        +is_exported()
        +is_relocation_ignore()
        +is_no_write()
        +is_stripped()
        +is_no_export()
        +is_no_reloc()
        +set_scope(scope)
        +set_force_active(value)
        +keep_flags()
    }
```

Sources: [src/obj/symbols.rs:23-622](), [src/obj/symbols.rs:159-202]()

The symbols system includes:
- `ObjSymbol`: Individual symbol with name, address, size, and metadata
- `ObjSymbolKind`: Classification of symbols (function, object, etc.)
- `ObjDataKind`: Type of data a symbol represents (when applicable)
- `ObjSymbolFlags`: Various properties of symbols as a flagset

### Symbol Collection Management

The `ObjSymbols` class manages collections of symbols with efficient lookups by address, name, and section.

```mermaid
classDiagram
    class ObjSymbols {
        -ObjKind obj_kind
        -Vec~ObjSymbol~ symbols
        -BTreeMap~u32, Vec~SymbolIndex~~ symbols_by_address
        -HashMap~String, Vec~SymbolIndex~~ symbols_by_name
        -Vec~BTreeMap~u32, Vec~SymbolIndex~~~ symbols_by_section
        +new(obj_kind, symbols)
        +add(in_symbol, replace)
        +add_direct(in_symbol)
        +iter()
        +count()
        +at_section_address(section_idx, addr)
        +kind_at_section_address(section_idx, addr, kind)
        +iter_ordered()
        +iter_abs()
        +for_section_range(section_index, range)
        +indexes_for_range(range)
        +for_section(section_idx)
        +for_name(name)
        +by_name(name)
        +by_ref(sections, symbol_ref)
        +by_kind(kind)
        +replace(index, symbol)
        +for_relocation(target_addr, reloc_kind)
        +flags(idx)
    }
```

Sources: [src/obj/symbols.rs:207-582]()

The `ObjSymbols` class provides:
- Methods to add, find, and replace symbols
- Efficient lookups by address, name, and section
- Specialized queries for symbol references and relocations
- Management of symbol collections with integrity guarantees

## Object Detection and Analysis

The Object Data Model includes capabilities for detecting and analyzing object types in data sections.

```mermaid
flowchart TD
    Start["detect_objects() / detect_strings()"] --> Iterate["Iterate through sections"]
    Iterate --> SymbolCheck["Check each symbol in section"]
    SymbolCheck --> DataAnalysis["Analyze symbol data"]
    DataAnalysis --> TypeDetection["Detect data type (string, object, etc.)"]
    TypeDetection --> UpdateSymbol["Update symbol kind and metadata"]
    UpdateSymbol --> NextSymbol["Process next symbol"]
    NextSymbol -->|More symbols| SymbolCheck
    NextSymbol -->|Done| End["Return updated ObjInfo"]
```

Sources: [src/analysis/objects.rs:8-163]()

The object detection system:
1. Analyzes non-code sections to identify object types
2. Detects string data (including ASCII and UTF-16 strings)
3. Updates symbol information with detected types and sizes
4. Sets appropriate `ObjSymbolKind` and `ObjDataKind` values

### Data Type Detection

| Object Type | Detection Method | Applied ObjDataKind |
|-------------|------------------|---------------------|
| Basic Objects | Size analysis | Byte, Byte2, Byte4, Byte8, etc. |
| ASCII Strings | ASCII character check with null-termination | String |
| UTF-16 Strings | UTF-16 decoding with valid characters | String16 |
| String Tables | Symbol name pattern (@stringBase) | StringTable |

Sources: [src/analysis/objects.rs:66-163]()

## Symbol Relationships and Lookup

The Object Data Model provides efficient mechanisms for locating and relating symbols.

```mermaid
flowchart TD
    Query["Symbol Query"] --> ByName["by_name()"]
    Query --> ByRef["by_ref()"]
    Query --> BySection["for_section()"]
    Query --> ByAddress["at_section_address()"]
    Query --> ForReloc["for_relocation()"]
    
    ByRef --> ParseRef["Parse symbol reference (name!section:address)"]
    ParseRef --> NameLookup["Look up by name"]
    ParseRef --> SectionLookup["Look up by section name"]
    ParseRef --> AddressMatch["Match at specific address"]
    
    ForReloc --> AddressRange["Find symbols in address range"]
    AddressRange --> BestMatch["Select best match for relocation"]
    BestMatch --> RankSymbols["Rank symbols by kind and properties"]
```

Sources: [src/obj/symbols.rs:457-670]()

Key features include:
- Named symbol lookup with unique name enforcement
- Complex reference parsing for section/address qualified lookups
- Best-match algorithms for relocation targets
- Efficient section-based and address-based queries

## Relationship to Other Components

The Object Data Model is central to the decomp-toolkit architecture, serving as the foundation for many other components.

```mermaid
graph TD
    subgraph "Object Data Model"
        ObjInfo["ObjInfo"]
    end
    
    subgraph "Input Formats"
        DOL["DOL Processor"] --> ObjInfo
        ELF["ELF Processor"] --> ObjInfo
        REL["REL Processor"] --> ObjInfo
    end
    
    subgraph "Analysis"
        ObjInfo --> CFAnalysis["Control Flow Analysis"]
        ObjInfo --> RelocTracking["Relocation Tracking"]
        ObjInfo --> ObjectAnalysis["Object Detection"]
    end
    
    subgraph "Output"
        ObjInfo --> Split["Splitting Process"]
        ObjInfo --> CodeGen["Code Generation"]
        ObjInfo --> Conversion["Format Conversion"]
    end
```

Sources: [src/obj/mod.rs:26-29]()

The Object Data Model:
- Receives input from format-specific processors
- Provides information for binary analysis systems
- Supplies data for splitting and code generation
- Enables conversion between different object formats

## Summary

The Object Data Model provides a unified representation for various types of object files, allowing the decomp-toolkit to process them consistently. This model encompasses symbols, sections, relocations, and other metadata needed to analyze, transform, and manipulate object files for decompilation purposes.

The model is designed to handle the complexities of PowerPC executables and relocatable objects, with special support for GameCube/Wii-specific features like the SDA (Small Data Area), constructors/destructors tables, and relocations.

---

# Page: DOL Processing

# DOL Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/dol.rs](src/cmd/dol.rs)
- [src/obj/splits.rs](src/obj/splits.rs)
- [src/util/bin2c.rs](src/util/bin2c.rs)
- [src/util/split.rs](src/util/split.rs)

</details>



This page documents the DOL processing functionality within decomp-toolkit, focusing on the various commands and processes used to manipulate DOL (Dolphin Object Link) files for GameCube and Wii decompilation projects. For information about specific splitting processes, see [DOL Splitting](#3.1).

## Overview

DOL files are the primary executable file format used by the Nintendo GameCube and Wii consoles. The decomp-toolkit provides a comprehensive set of tools for analyzing, splitting, and manipulating these files to facilitate the decompilation process. DOL processing forms a core part of the decompilation workflow, allowing developers to convert monolithic executables into modular, relocatable objects that can be recompiled and linked back into a working program.

```mermaid
flowchart TD
    subgraph "DOL Processing"
        DOLFile["DOL File"] --> Process["process_dol()"]
        Process --> ObjInfo["ObjInfo Representation"]
        ObjInfo --> Commands["DOL Commands"]
        
        Commands --> Info["info"]
        Commands --> Split["split"]
        Commands --> Diff["diff"]
        Commands --> Apply["apply"]
        Commands --> Config["config"]
        
        Split --> SplitObj["split_obj()"]
        SplitObj --> RelocObjects["Relocatable Objects"]
        SplitObj --> Ldscript["Linker Script"]
        SplitObj --> Assembly["Assembly Files"]
        
        Info --> Display["Display Information"]
        Diff --> CompareSymbols["Compare Symbols"]
        Apply --> UpdateSymbols["Update Project Symbols"]
        Config --> GenerateConfig["Generate Configuration"]
    end
```

Sources: [src/cmd/dol.rs:65-81](), [src/util/dol.rs]()

## DOL File Structure

DOL files contain multiple code and data sections with fixed memory addresses. Understanding this structure is crucial for proper processing:

```mermaid
classDiagram
    class "DOL File" {
        +Header header
        +Text Sections textN
        +Data Sections dataN
        +BSS Section bss
        +Entry Point entry
    }
    
    class "Header" {
        +Text Offsets text_offs[7]
        +Data Offsets data_offs[11]
        +Text Addresses text_addr[7]
        +Data Addresses data_addr[11]
        +Text Sizes text_size[7]
        +Data Sizes data_size[11]
        +BSS Address bss_addr
        +BSS Size bss_size
        +Entry Point entry
    }
    
    "DOL File" *-- "Header"
```

Sources: [src/util/dol.rs]()

## DOL Commands

The toolkit provides five main commands for DOL processing:

### 1. Info Command

Displays detailed information about a DOL file, including sections, symbols, and function data.

```
dol info <dol_file> [-s <selfile>]
```

The info command loads the DOL file, performs signature analysis, detects functions through control flow analysis, and displays:
- Basic file information (name, entry point)
- Section details (name, address, size, file offset)
- Discovered symbols (section, address, size, name)
- Function information (discovered from exception tables)

If a selfile is provided, its symbol information will be applied to the DOL file before displaying the information.

Sources: [src/cmd/dol.rs:83-93](), [src/cmd/dol.rs:512-574]()

### 2. Split Command

Splits a DOL file into relocatable objects according to a configuration file.

```
dol split <config> <out_dir> [--no-update] [-j <jobs>]
```

This is the most complex command and performs several key operations:
1. Loads the configuration file
2. Analyzes the DOL file (and any associated modules)
3. Updates symbols and creates relocations
4. Splits the object into units based on configuration
5. Generates a linker script
6. Writes object files and assembly code
7. Extracts specified symbols to binary or header files

The `--no-update` flag skips updating splits and symbol files, which is useful for build systems. The `-j` option specifies the number of threads to use for parallel processing.

Sources: [src/cmd/dol.rs:95-111](), [src/cmd/dol.rs:575-1096]()

### 3. Diff Command

Compares symbols in a linked ELF file with the symbols in the project configuration.

```
dol diff <config> <elf_file>
```

This command is useful for identifying differences between an original DOL and a recompiled version, helping to ensure the decompilation matches the original.

Sources: [src/cmd/dol.rs:113-123]()

### 4. Apply Command

Applies updated symbols from a linked ELF to the project configuration.

```
dol apply <config> <elf_file> [--full]
```

This command updates the project's symbol information based on a newly linked ELF file, facilitating iterative improvement of the decompilation. The `--full` flag forces updating of anonymous local symbol names even if they are similar.

Sources: [src/cmd/dol.rs:125-138]()

### 5. Config Command

Generates a project configuration file from a DOL (and optionally REL files).

```
dol config <objects> -o <out_file>
```

This command creates an initial configuration file for a decompilation project based on the provided DOL and REL files.

Sources: [src/cmd/dol.rs:140-150]()

## DOL Processing Pipeline

The DOL processing pipeline follows several key steps:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant DOLCmd as "DOL Command"
    participant Processor as "DOL Processor"
    participant Analyzer as "Binary Analyzer"
    participant Splitter as "Object Splitter"
    participant Generator as "Output Generator"
    
    CLI->>DOLCmd: "Execute command"
    DOLCmd->>Processor: "process_dol()"
    Processor->>DOLCmd: "ObjInfo"
    
    alt Info Command
        DOLCmd->>Analyzer: "Detect functions"
        Analyzer->>DOLCmd: "Function info"
        DOLCmd->>CLI: "Display information"
    else Split Command
        DOLCmd->>Analyzer: "Analyze DOL"
        Analyzer->>DOLCmd: "Analysis result"
        DOLCmd->>Splitter: "update_splits()"
        Splitter->>DOLCmd: "Updated splits"
        DOLCmd->>Splitter: "split_obj()"
        Splitter->>DOLCmd: "Split objects"
        DOLCmd->>Generator: "Write ELF, assembly, etc."
        Generator->>CLI: "Output files"
    end
```

Sources: [src/cmd/dol.rs:417-425](), [src/util/dol.rs](), [src/util/split.rs:818-875]()

## Object Splitting Process

The object splitting process is a central feature of DOL processing:

```mermaid
flowchart TD
    ObjInfo["DOL as ObjInfo"] --> UpdateSplits["update_splits()"]
    
    UpdateSplits --> SplitCtors["Split .ctors/.dtors"]
    UpdateSplits --> SplitExtab["Split extab/extabindex"]
    UpdateSplits --> CreateGapSplits["Create gap splits"]
    UpdateSplits --> UpdateCommonSplits["Update common BSS"]
    UpdateSplits --> ValidateSplits["Validate splits"]
    UpdateSplits --> AddPaddingSymbols["Add padding symbols"]
    UpdateSplits --> ResolveLinkOrder["Resolve link order"]
    
    ResolveLinkOrder --> SplitObj["split_obj()"]
    
    SplitObj --> UnitCreation["Create unit objects"]
    UnitCreation --> HandleSymbols["Process symbols"]
    UnitCreation --> HandleRelocations["Process relocations"]
    
    SplitObj --> WriteObjects["Write ELF files"]
    SplitObj --> GenerateLdscript["Generate linker script"]
    SplitObj --> WriteAsm["Write assembly"]
```

Sources: [src/util/split.rs:818-875](), [src/util/split.rs:975-1118]()

### Splitting Sections

The toolkit employs several specialized strategies for splitting different section types:

1. **Constructor/Destructor Sections** (.ctors/.dtors): These sections contain function pointers that must be carefully split to preserve initialization/cleanup behavior.

2. **Exception Tables** (extab/extabindex): These sections contain exception handling data that must maintain alignment and correct references.

3. **Gap Handling**: The splitter creates new splits for gaps between existing splits, ensuring all code and data is properly allocated.

4. **Common BSS Handling**: Special handling for common BSS sections to maintain correct symbol visibility.

5. **Padding Symbols**: Creation of padding symbols to fill gaps between splits and symbols, ensuring proper linking.

Sources: [src/util/split.rs:23-117](), [src/util/split.rs:118-305](), [src/util/split.rs:308-456](), [src/util/split.rs:459-478](), [src/util/split.rs:545-731]()

## Symbol and Relocation Handling

A critical aspect of DOL processing is the correct handling of symbols and relocations:

| Process | Description |
|---------|-------------|
| Symbol Discovery | Identifies functions and data objects in the binary |
| Size Calculation | Determines symbol sizes based on adjacent symbols and control flow |
| Relocation Creation | Creates relocations for references between symbols |
| Symbol Extraction | Extracts specific symbols to binary or header files |
| Symbol Globalization | Promotes local symbols to global when needed for external references |

Sources: [src/cmd/dol.rs:586-673](), [src/cmd/dol.rs:674-811](), [src/util/bin2c.rs:52-118]()

### Binary and Header Extraction

The toolkit can extract symbols to binary files or C header files:

```mermaid
flowchart TD
    DOLSplit["DOL Split Command"] --> ExtractConfig["Extract Configuration"]
    ExtractConfig --> Binary["Binary Extraction"]
    ExtractConfig --> Header["Header Generation"]
    
    Binary --> BinaryFile[".bin File"]
    Header --> HeaderType{"Header Type"}
    
    HeaderType -->|"Symbol"| SymbolHeader["Full Symbol Definition"]
    HeaderType -->|"Raw"| RawHeader["Raw Byte Array"]
    HeaderType -->|"None"| NoHeader["No Header Output"]
    
    SymbolHeader & RawHeader --> HeaderFile[".h File"]
```

The extraction process can:
- Write binary data directly to a file
- Generate C header files with different formats:
  - Full symbol definitions with alignment attributes
  - Raw byte arrays
  - Skip header generation for custom processing

Sources: [src/cmd/dol.rs:1003-1063](), [src/util/bin2c.rs:52-118]()

## Configuration System

DOL processing is guided by a comprehensive configuration system:

```mermaid
classDiagram
    class ProjectConfig {
        +ModuleConfig base
        +Optional~String~ selfile
        +Optional~String~ selfile_hash
        +Optional~u8~ mw_comment_version
        +bool quick_analysis
        +Vector~ModuleConfig~ modules
        +bool detect_objects
        +bool detect_strings
        +bool write_asm
        +Optional~u32~ common_start
        +bool symbols_known
        +bool fill_gaps
        +bool export_all
        +Optional~String~ object_base
        +bool extract_objects
    }
    
    class ModuleConfig {
        +Optional~String~ name
        +String object
        +Optional~String~ hash
        +Optional~String~ splits
        +Optional~String~ symbols
        +Optional~String~ map
        +Vector~String~ force_active
        +Optional~String~ ldscript_template
        +Optional~Vector~String~~ links
        +Vector~ExtractConfig~ extract
        +Vector~BlockRelocationConfig~ block_relocations
        +Vector~AddRelocationConfig~ add_relocations
    }
    
    class ExtractConfig {
        +String symbol
        +Optional~String~ rename
        +Optional~String~ binary
        +Optional~String~ header
        +Optional~String~ header_type
        +Optional~String~ custom_type
        +Optional~Value~ custom_data
    }
    
    ProjectConfig *-- ModuleConfig
    ModuleConfig *-- ExtractConfig
```

The configuration defines:
- The DOL file and related modules to process
- Symbol and split file locations
- Analysis options
- Extraction settings
- Relocation overrides
- Output preferences

Sources: [src/cmd/dol.rs:198-367]()

## Integration with Binary Analysis

DOL processing makes extensive use of the toolkit's binary analysis capabilities to:

1. Detect functions and their boundaries
2. Identify object boundaries
3. Detect strings
4. Analyze control flow
5. Track relocations

These analysis capabilities are critical for accurate DOL splitting and symbol generation.

Sources: [src/cmd/dol.rs:22-31](), [src/cmd/dol.rs:866-879](), [src/cmd/dol.rs:909-924]()

## Common Use Cases

The DOL processing functionality supports several key decompilation workflows:

1. **Initial Project Setup**: Using `dol config` to generate an initial project configuration, followed by `dol split` to create the first set of object files.

2. **Iterative Refinement**: Using `dol diff` to identify differences between the original and recompiled code, and `dol apply` to update symbol information.

3. **Asset Extraction**: Using the extraction capabilities in `dol split` to extract binary data or generate header files for embedded assets.

4. **Analysis and Documentation**: Using `dol info` to explore the structure and content of a DOL file.

Sources: [src/cmd/dol.rs:65-150]()

## ObjSplit Structure

The ObjSplit structure is a fundamental component that defines how sections are divided:

```mermaid
classDiagram
    class ObjSplit {
        +String unit
        +u32 end
        +Optional~u32~ align
        +bool common
        +bool autogenerated
        +bool skip
        +Optional~String~ rename
    }
    
    class ObjSplits {
        +BTreeMap~u32, Vector~ObjSplit~~ splits
        +iter()
        +iter_mut()
        +for_address(u32)
        +for_range(Range)
        +for_unit(String)
        +push(u32, ObjSplit)
        +remove(u32)
    }
    
    ObjSplits o-- ObjSplit
```

Each ObjSplit defines:
- The translation unit it belongs to
- Its end address
- Alignment requirements
- Whether it's part of common BSS
- Whether it was automatically generated
- Whether to skip it during output
- An optional section name override

Sources: [src/obj/splits.rs:12-25](), [src/obj/splits.rs:51-116]()

---

# Page: DOL Splitting

# DOL Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/dol.rs](src/cmd/dol.rs)
- [src/obj/splits.rs](src/obj/splits.rs)
- [src/util/bin2c.rs](src/util/bin2c.rs)
- [src/util/split.rs](src/util/split.rs)

</details>



This document explains DOL splitting, a core feature of decomp-toolkit that allows splitting DOL executable files (used in GameCube/Wii games) into relocatable object files. This process is essential for decompilation projects where code needs to be incrementally replaced with functionally equivalent C/C++ code. For information about comparing and applying symbols to DOL files, see [DOL Diffing and Symbol Application](#3.2).

## Overview

DOL splitting transforms a monolithic executable into multiple object files that can be compiled and linked together to recreate the original binary. The process preserves all symbols, relocations, and section data while organizing them into logical units.

```mermaid
flowchart TD
    DOL["DOL Executable"] --> |"split"| Config["Project Configuration"]
    Config --> UpdateSplits["update_splits()"]
    UpdateSplits --> SplitCtorsDtors["Split Ctors/Dtors Tables"]
    UpdateSplits --> SplitExtabIndex["Split Exception Tables"]
    UpdateSplits --> CreateGapSplits["Create Gap Splits"]
    UpdateSplits --> UpdateCommon["Update Common BSS"]
    UpdateSplits --> Validate["Validate Splits"]
    UpdateSplits --> AddPadding["Add Padding Symbols"]
    UpdateSplits --> ResolveLinkOrder["Resolve Link Order"]
    
    ResolveLinkOrder --> SplitObj["split_obj()"]
    SplitObj --> |"For each unit"| Objects["Relocatable Objects (.o)"]
    SplitObj --> Linker["Linker Script (.lcf)"]
    SplitObj --> Asm["Assembly Files (.s)"]
    
    Objects --> |"link"| RebuiltDOL["Rebuilt DOL"]
```

Sources: [src/cmd/dol.rs:95-107](), [src/util/split.rs:818-875](), [src/util/split.rs:975-1319]()

## Command Usage

The DOL splitting command is invoked using:

```
decomp-toolkit dol split <config_file> <out_dir> [options]
```

Parameters:
- `config_file`: Path to the project configuration YAML file
- `out_dir`: Directory where output files will be created
- Options:
  - `--no-update`: Skip updating splits & symbol files (useful for build systems)
  - `-j <num>`: Number of threads to use for processing

Sources: [src/cmd/dol.rs:95-107]()

## Project Configuration

DOL splitting requires a project configuration file in YAML format that defines:

- Base configuration for the main DOL
- Section splits and their associated units
- Symbol information
- Optional module configurations for associated REL files

The configuration is represented by the `ProjectConfig` structure:

```mermaid
classDef default stroke:#333,stroke-width:1px;
classDef required fill:#eee,stroke:#333,stroke-width:1px;

graph TD
    ProjectConfig["ProjectConfig"] --> Base["ModuleConfig (base)"]
    ProjectConfig --> |"Optional"| SEL["selfile"]
    ProjectConfig --> |"Optional"| Modules["modules[]"]
    ProjectConfig --> |"Optional"| CommonStart["common_start"]
    ProjectConfig --> |"Optional"| FillGaps["fill_gaps (default: true)"]
    ProjectConfig --> |"Optional"| ExportAll["export_all (default: true)"]
    
    Base --> Object["object (path)"]
    Base --> |"Optional"| Name["name"]
    Base --> |"Optional"| Splits["splits (path)"]
    Base --> |"Optional"| Symbols["symbols (path)"]
    Base --> |"Optional"| Map["map (path)"]
    Base --> |"Optional"| ForceActive["force_active[]"]
    
    Modules --> ModuleConfig["ModuleConfig"]
    
    class Object required;
```

Sources: [src/cmd/dol.rs:198-265]()

## Splitting Process

The DOL splitting process consists of several key steps:

### 1. Loading and Analysis

First, the toolkit loads the DOL file and analyzes its structure:

```mermaid
flowchart TD
    DOL["DOL File"] --> LoadDOL["process_dol()"]
    LoadDOL --> ObjInfo["ObjInfo"]
    ObjInfo --> ApplySignatures["apply_signatures()"]
    ApplySignatures --> Analysis["Binary Analysis"]
    Analysis --> UpdatedObjInfo["Updated ObjInfo"]
```

Sources: [src/cmd/dol.rs:820-897]()

### 2. Updating Splits

The `update_splits` function orchestrates the splitting process:

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> UpdateSplits["update_splits()"]
    
    UpdateSplits --> SplitExtabIdx["split_extabindex()"]
    UpdateSplits --> SplitCtors["split_ctors_dtors()"]
    UpdateSplits --> SplitDtors["split_ctors_dtors()"]
    UpdateSplits --> TrimLinker["trim_linker_generated_symbols()"]
    UpdateSplits --> CreateGaps["create_gap_splits()"]
    UpdateSplits --> UpdateBSS["update_common_splits()"]
    UpdateSplits --> Validate["validate_splits()"]
    UpdateSplits --> AddPadding["add_padding_symbols()"]
    UpdateSplits --> ResolveOrder["resolve_link_order()"]
    
    ResolveOrder --> LinkOrder["link_order"]
```

Sources: [src/util/split.rs:818-875]()

#### Special Section Handling

The toolkit provides special handling for critical sections:

1. **Exception Tables**  
   Exception tables (`extabindex` and `extab` sections) are processed to ensure each function's exception information stays with the function.

2. **Constructor/Destructor Tables**  
   The `.ctors` and `.dtors` sections contain function pointers to initialization and cleanup functions. These pointers must be kept in the same translation unit as their target functions.

3. **Common BSS**  
   Common BSS variables are handled specially to account for alignment requirements.

Sources: [src/util/split.rs:23-305](), [src/util/split.rs:459-478]()

### 3. Creating Gap Splits

One important step is filling the gaps between manually defined splits:

```mermaid
flowchart TD
    Start["create_gap_splits()"] --> IterSections["Iterate Sections"]
    IterSections --> CheckGaps["Find Gaps Between Splits"]
    CheckGaps --> |"Gap Found"| CreateSplit["Create Auto Split"]
    CreateSplit --> CheckDuplicates["Check for Duplicate Symbols"]
    CheckDuplicates --> |"No Issues"| NameUnit["Name Unit (auto_XX_ADDRESS_section)"]
    NameUnit --> AddSplit["Add Split to Object"]
    CheckGaps --> |"No Gap"| IterSections
```

Sources: [src/util/split.rs:308-456]()

### 4. Adding Padding Symbols

To maintain the exact layout of the original DOL, padding symbols are added for gaps:

1. Gaps between splits receive `pad_XX_ADDRESS_section` symbols
2. Gaps between symbols get `gap_XX_ADDRESS_section` symbols

Sources: [src/util/split.rs:545-731]()

### 5. Resolving Link Order

The toolkit uses a topological sort to determine a valid order for the translation units:

```mermaid
flowchart TD
    Start["resolve_link_order()"] --> BuildGraph["Build Dependency Graph"]
    BuildGraph --> AddSectionDeps["Add Section-based Dependencies"]
    AddSectionDeps --> AddUserDeps["Add User-specified Dependencies"]
    AddUserDeps --> TopSort["Topological Sort"]
    TopSort --> |"Success"| LinkOrder["Ordered Translation Units"]
    TopSort --> |"Cycle Detected"| Error["Error: Cyclic Dependency"]
```

Sources: [src/util/split.rs:881-971]()

### 6. Actual Object Splitting

The `split_obj` function creates separate object files for each translation unit:

```mermaid
flowchart TD
    Start["split_obj()"] --> CreateObjects["Create Empty Objects"]
    CreateObjects --> ProcessSplits["Process Each Split"]
    ProcessSplits --> HandleSymbols["Handle Symbols"]
    ProcessSplits --> CollectRelocs["Collect Relocations"]
    HandleSymbols --> UpdateCommon["Handle Common Symbols"]
    CollectRelocs --> UpdateRelocs["Update Relocation Targets"]
    UpdateRelocs --> ObjectFiles["Object Files"]
```

Each object contains:
- Sections from the original DOL that belong to its unit
- Symbols contained within those sections
- Relocations that reference other symbols

Sources: [src/util/split.rs:975-1319]()

## Output Files

The DOL splitting process produces several types of output files:

| File Type | Purpose | Location |
|-----------|---------|----------|
| Object files (.o) | Relocatable objects for each translation unit | `out_dir/obj/` |
| Linker script (.lcf) | Instructions for the linker | `out_dir/ldscript.lcf` |
| Assembly files (.s) | Disassembled code (optional) | `out_dir/asm/` |
| Extracted binaries | Binary data from specified symbols | `out_dir/bin/` |
| Header files | C headers for extracted symbols | `out_dir/include/` |
| Configuration | JSON with info about generated files | `out_dir/config.json` |

The toolkit can also extract specific symbol data to binary files or C headers:

```mermaid
flowchart TD
    Symbol["Symbol (e.g., texture data)"] --> |"Extract"| Options
    Options --> Binary["Binary File (.bin)"]
    Options --> Header["C Header (.h)"]
    Options --> Custom["Custom Processing"]
    
    Header --> |"Format"| SymbolType["Symbol Type (default)"]
    Header --> |"Format"| RawType["Raw Data"]
```

Sources: [src/cmd/dol.rs:1013-1053](), [src/util/bin2c.rs:52-118]()

## Common Challenges and Solutions

### Alignment Issues

Proper alignment is critical for accurate DOL reconstruction:

- Each split must be properly aligned according to section requirements
- The toolkit automatically calculates appropriate alignment values
- Common issues include symbols with improper alignment or overlapping splits

Sources: [src/util/split.rs:1077-1101]()

### Duplicate Symbols

Duplicate symbols can occur when:
- Multiple splits contain symbols with the same name
- Symbols need to be renamed to avoid conflicts
- Local symbols referenced from other units need to be upgraded to global scope

The toolkit has mechanisms to detect and handle these cases.

Sources: [src/util/split.rs:365-401](), [src/util/split.rs:1214-1247]()

### Linker-Generated Symbols

Some symbols in the original DOL might be generated by the linker rather than being present in the source object files. The toolkit identifies and handles these specially.

Sources: [src/util/split.rs:787-810]()

## Integration with Build Systems

The split objects can be integrated into a build system where:

1. Original object files can be replaced with custom implementations
2. The linker script ensures everything is placed at the correct addresses
3. The resulting linked executable matches the original DOL

The `--no-update` flag allows the toolkit to be integrated into build systems without modifying configuration files.

Sources: [src/cmd/dol.rs:106-107]()

---

# Page: DOL Diffing and Symbol Application

# DOL Diffing and Symbol Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [src/cmd/dol.rs](src/cmd/dol.rs)
- [src/obj/relocations.rs](src/obj/relocations.rs)
- [src/util/bin2c.rs](src/util/bin2c.rs)
- [src/util/diff.rs](src/util/diff.rs)

</details>



This page documents the DOL diffing and symbol application functionality in decomp-toolkit. These features enable developers to compare DOL files with linked ELF files and to update project symbol definitions based on compiled ELFs. These capabilities are essential for maintaining accurate symbol information during the decompilation process of GameCube and Wii games.

For information about DOL splitting functionality, see [DOL Splitting](#3.1).

## Overview

The diffing and symbol application system provides two key functions:

1. **DOL Diffing**: Compares symbols in a linked ELF file against a DOL file to identify discrepancies
2. **Symbol Application**: Updates project symbol definitions from a successfully compiled ELF file

Together, these tools help ensure that the decompiled code accurately represents the original binary and maintains consistency as the project evolves.

```mermaid
graph TD
    subgraph "Input Files"
        ConfigFile["Project Config"]
        LinkedELF["Linked ELF"]
        OriginalDOL["Original DOL"]
    end

    subgraph "DOL Commands"
        DiffCmd["dol diff command"]
        ApplyCmd["dol apply command"]
    end

    subgraph "Outputs"
        DiffOutput["Diff Report"]
        UpdatedSymbols["Updated Symbols File"]
    end

    ConfigFile --> DiffCmd
    ConfigFile --> ApplyCmd
    LinkedELF --> DiffCmd
    LinkedELF --> ApplyCmd
    OriginalDOL --> DiffCmd

    DiffCmd --> DiffOutput
    ApplyCmd --> UpdatedSymbols
```

Sources: [src/cmd/dol.rs:113-139]()

## DOL Diffing

The DOL diffing system compares code in a newly linked ELF file against the original DOL to identify and visualize differences. This is particularly useful for verifying that recompiled code matches the original binary.

### Command Structure

The `dol diff` command requires two arguments:

1. A project configuration file that specifies the original DOL
2. A linked ELF file to compare against the DOL

```mermaid
flowchart TD
    subgraph "Diffing Process"
        A["Load Project Configuration"] --> B["Process DOL File"]
        B --> C["Process Linked ELF File"]
        C --> D["Match Function Symbols"]
        D --> E["Process Code with objdiff-core"]
        E --> F["Calculate Diff Ranges"]
        F --> G["Display Differences"]
    end
    
    subgraph "Key Functions"
        diff["diff()"]
        process_code["process_code()"]
        calc_diff_ranges["calc_diff_ranges()"]
        print_diff["print_diff()"]
    end
    
    A -.-> diff
    E -.-> process_code
    F -.-> calc_diff_ranges
    G -.-> print_diff
```

Sources: [src/cmd/dol.rs:113-123](), [src/util/diff.rs:26-47](), [src/util/diff.rs:52-107](), [src/util/diff.rs:109-168]()

### Diffing Process Details

1. **Load Configuration**: Parse the project configuration file to locate the original DOL
2. **Process Files**: Read and process both the DOL and ELF files
3. **Symbol Matching**: Match function symbols between the DOL and ELF
4. **Code Processing**: Process the function code using objdiff-core for both the DOL and ELF
5. **Diff Generation**: Calculate differences between the processed code
6. **Display**: Format and display the differences with syntax highlighting

The system uses objdiff-core to disassemble PowerPC instructions and generate accurate diffs that show differences at the instruction level rather than just raw bytes.

### Diff Display

The diff output highlights changes between the DOL and ELF:

- Changed instructions are displayed side-by-side
- Different types of changes are color-coded (replacements, insertions, deletions)
- Unchanged code regions can be collapsed for better readability
- Each instruction is shown with its mnemonic and operands

Sources: [src/util/diff.rs:109-168](), [src/util/diff.rs:185-257]()

## Symbol Application

The symbol application system updates project symbol definitions from a successfully compiled ELF file. This helps maintain accurate symbol information as the decompilation progresses.

### Command Structure

The `dol apply` command requires two arguments:

1. A project configuration file that contains symbol definitions
2. A linked ELF file with updated symbol information

```mermaid
flowchart TD
    subgraph "Symbol Application Process"
        A["Load Project Configuration"] --> B["Process Original DOL"]
        B --> C["Process Linked ELF"]
        C --> D["Match Symbols"]
        D --> E["Update Symbol Names"]
        E --> F["Write Updated Symbol File"]
    end
    
    subgraph "Data Structures"
        ProjectConfig["ProjectConfig"]
        ObjInfo["ObjInfo"]
        ObjSymbol["ObjSymbol"]
    end
    
    A -.-> ProjectConfig
    B -.-> ObjInfo
    E -.-> ObjSymbol
```

Sources: [src/cmd/dol.rs:126-138](), [src/cmd/dol.rs:198-265]()

### Symbol Application Features

1. **Automatic Symbol Updates**: Updates symbol names, addresses, and metadata
2. **Anonymous Symbol Handling**: Can optionally update anonymous local symbol names with the `--full` flag
3. **Symbol Preservation**: Maintains existing symbols while updating with new information
4. **Configuration Persistence**: Updates symbol files in the project configuration

### Symbol Matching Algorithm

The system matches symbols between the DOL and ELF based on several criteria:

1. Address matching: Symbols at the same address are considered the same
2. Name matching: Symbols with the same name are matched
3. Type matching: Function vs. data symbols are distinguished
4. Size considerations: Symbol sizes are preserved or updated as needed

When running with the `--full` flag, the tool will update all symbols including anonymous local symbols, which can be useful for a more thorough update but may change similarly named symbols.

Sources: [src/cmd/dol.rs:587-673]()

## Integration with Binary Analysis

Both diffing and symbol application leverage the toolkit's binary analysis capabilities:

```mermaid
graph TD
    subgraph "DOL Commands"
        DiffCmd["dol diff"]
        ApplyCmd["dol apply"]
    end
    
    subgraph "Analysis System"
        CFA["Control Flow Analysis"]
        Tracker["Relocation Tracking"]
        SignatureAnalysis["Signature Analysis"]
    end
    
    subgraph "Object Representation"
        ObjInfo["ObjInfo"]
        Symbols["Symbols"]
        Sections["Sections"]
        Relocations["Relocations"]
    end
    
    DiffCmd --> ObjInfo
    ApplyCmd --> ObjInfo
    
    ObjInfo --> CFA
    ObjInfo --> Tracker
    ObjInfo --> SignatureAnalysis
    
    CFA --> ObjInfo
    Tracker --> ObjInfo
    SignatureAnalysis --> ObjInfo
    
    ObjInfo --- Symbols
    ObjInfo --- Sections
    ObjInfo --- Relocations
```

Sources: [src/cmd/dol.rs:22-61]()

### Relocation Handling

Both systems work with relocations to understand code references:

1. **Relocation Types**: Support for various PowerPC relocation types (absolute, hi/ha/lo, rel24, etc.)
2. **Symbol References**: Relocations connect code references to symbols
3. **External Modules**: Handle relocations to symbols in external modules

The system updates and tracks relocations as part of the diffing and application process.

Sources: [src/obj/relocations.rs:14-184]()

## Data Extraction

As part of the symbol application process, the system can also extract binary data from symbols:

1. **Binary Extraction**: Raw binary data can be saved to files
2. **C Header Generation**: Can generate C headers with array definitions
3. **Symbol Information**: Preserves symbol attributes like alignment and type

This is particularly useful for extracting data resources that don't need manual decompilation.

Sources: [src/util/bin2c.rs:1-118](), [src/cmd/dol.rs:298-325]()

## Configuration System

The diffing and symbol application systems use a project configuration file that specifies:

| Configuration Field | Description |
|---------------------|-------------|
| `base` | Base module configuration with DOL path |
| `symbols` | Path to the symbols definition file |
| `selfile` | Optional path to selfile for additional symbols |
| `hash` | File hash for verification |
| `mw_comment_version` | Format version for Metrowerks comment sections |
| `extract` | Configuration for extracting binary data |
| `force_active` | Symbols to mark as active/exported |

Sources: [src/cmd/dol.rs:198-265](), [src/cmd/dol.rs:297-326]()

## Usage Examples

### Diffing a Compiled ELF Against the Original DOL

```
dtk dol diff config.yml build/game.elf
```

This command will:
1. Load the DOL file specified in config.yml
2. Compare it against build/game.elf
3. Display differences for all matched functions

### Applying Symbols from a Compiled ELF

```
dtk dol apply config.yml build/game.elf
```

This command will:
1. Load the DOL file and symbol definitions from config.yml
2. Extract updated symbol information from build/game.elf
3. Update the symbol definitions in the project
4. Write the updated symbols back to the symbols file

With the `--full` flag, it will also update anonymous local symbol names, which can be useful for a more thorough update but may change similarly named symbols:

```
dtk dol apply --full config.yml build/game.elf
```

Sources: [src/cmd/dol.rs:113-138]()

---

# Page: REL and RSO Processing

# REL and RSO Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/ldscript.lcf](assets/ldscript.lcf)
- [src/cmd/elf2dol.rs](src/cmd/elf2dol.rs)
- [src/cmd/rel.rs](src/cmd/rel.rs)
- [src/cmd/rso.rs](src/cmd/rso.rs)
- [src/util/dol.rs](src/util/dol.rs)
- [src/util/lcf.rs](src/util/lcf.rs)
- [src/util/rel.rs](src/util/rel.rs)
- [src/util/rso.rs](src/util/rso.rs)

</details>



This page documents the functionality for processing Relocatable (REL) and Relocatable Shared Object (RSO) files in the decomp-toolkit. These file formats are used in GameCube and Wii development for dynamically loadable code modules. The toolkit provides commands for inspecting, creating, and manipulating these module formats.

## Overview of REL and RSO Files

REL and RSO files are both relocatable module formats used in GameCube/Wii development, but with different structures and use cases.

```mermaid
graph TD
    subgraph "Module Types"
        DOL["DOL (Main Executable)"]
        REL["REL (Relocatable Module)"]
        RSO["RSO (Relocatable Shared Object)"]
    end
    
    DOL --> |"runtime loading"| REL
    REL --> |"relocations"| REL
    DOL --> |"runtime loading"| RSO
    RSO --> |"exported symbols"| RSO
    
    subgraph "Usage"
        Game["Game Application"] --> |"uses"| DOL
        Game --> |"dynamically loads"| REL
        Game --> |"dynamically loads"| RSO
    end
```

**REL files** are typically used for game-specific modules that are loaded at runtime. They contain relocations that need to be resolved against symbols in the main executable (DOL) or other REL modules.

**RSO files** are a more sophisticated module format that includes explicit export and import symbol tables, making them more suitable for reusable library code.

Sources: [src/util/rel.rs:38-43](), [src/util/rso.rs:37-40]()

## REL File Structure

A REL file consists of the following components:

```mermaid
graph TD
    RelFile["REL File"] --> RelHeader["RelHeader"]
    RelFile --> SectionTable["Section Table (RelSectionHeader[])"]
    RelFile --> SectionData["Section Data"]
    RelFile --> ImportTable["Import Table (RelImport[])"]
    RelFile --> RelocationTable["Relocation Tables"]
    
    RelHeader --> ModuleId["module_id: Unique module identifier"]
    RelHeader --> NumSections["num_sections: Number of sections"]
    RelHeader --> SectionInfoOffset["section_info_offset: Offset to section table"]
    RelHeader --> RelOffset["rel_offset: Offset to relocation table"]
    RelHeader --> ImpOffset["imp_offset: Offset to import table"]
    RelHeader --> SpecialFunctions[".init/_prolog/_epilog/_unresolved function info"]
    RelHeader --> VersionFields["Version-specific fields (align, bss_align, fix_size)"]
    
    SectionTable --> Section["Section entries"]
    Section --> SectionOffset["offset_and_flags: Offset to section data"]
    Section --> SectionSize["size: Size of section data"]
    
    ImportTable --> Import["Import entries"]
    Import --> ImportModuleId["module_id: ID of imported module"]
    Import --> ImportOffset["offset: Offset to relocations for this module"]
    
    RelocationTable --> Relocation["Relocation entries (RelRelocRaw)"]
    Relocation --> RelocOffset["offset: Offset within section"]
    Relocation --> RelocKind["kind: Relocation type"]
    Relocation --> RelocSection["section: Target section index"]
    Relocation --> RelocAddend["addend: Relocation addend"]
```

Key structures:
- **RelHeader**: Contains metadata about the module including its ID, version, section counts, and offsets to other structures
- **RelSectionHeader**: Describes a section including its offset, size, and whether it's executable
- **RelImport**: References another module and points to relocations for that module
- **RelReloc**: Represents a processed relocation with source and target information

Sources: [src/util/rel.rs:38-93](), [src/util/rel.rs:232-307](), [src/util/rel.rs:603-623]()

## RSO File Structure

An RSO file has a more complex structure with explicit symbol tables:

```mermaid
graph TD
    RsoFile["RSO File"] --> RsoHeader["RsoHeader"]
    RsoFile --> SectionTable["Section Table (RsoSectionHeader[])"]
    RsoFile --> SectionData["Section Data"]
    RsoFile --> ExportTable["Export Symbol Table (RsoSymbol[])"]
    RsoFile --> ImportTable["Import Symbol Table (RsoSymbol[])"]
    RsoFile --> ExportNameTable["Export Symbol Name Table"]
    RsoFile --> ImportNameTable["Import Symbol Name Table"]
    RsoFile --> InternalReloc["Internal Relocations (RsoRelocation[])"]
    RsoFile --> ExternalReloc["External Relocations (RsoRelocation[])"]
    
    RsoHeader --> NumSections["num_sections: Number of sections"]
    RsoHeader --> SectionInfoOffset["section_info_offset: Offset to section table"]
    RsoHeader --> NameOffset["name_offset: Offset to module name"]
    RsoHeader --> RelocationOffsets["Offsets to relocation tables"]
    RsoHeader --> SymbolTableOffsets["Offsets to symbol tables"]
    
    ExportTable --> ExportEntry["Export symbol entries"]
    ExportEntry --> SymNameOffset["name_offset: Offset in name table"]
    ExportEntry --> SymOffset["offset: Offset within section"]
    ExportEntry --> SymSectionIdx["section_index: Section index"]
    ExportEntry --> SymHash["hash: Symbol name hash"]
    
    ImportTable --> ImportEntry["Import symbol entries"]
    ImportEntry --> ImpNameOffset["name_offset: Offset in name table"]
    ImportEntry --> ImpRelocOffset["section_index: Offset to first relocation"]
    
    InternalReloc --> InternalRelocEntry["Internal relocation entry"]
    InternalRelocEntry --> RelocOffset["offset: Offset in file"]
    InternalRelocEntry --> RelocIdType["id_and_type: Section index & relocation type"]
    InternalRelocEntry --> RelocTargetOffset["target_offset: Target offset in section"]
    
    ExternalReloc --> ExternalRelocEntry["External relocation entry"]
    ExternalRelocEntry --> ExtRelocOffset["offset: Offset in file"]
    ExternalRelocEntry --> ExtRelocIdType["id_and_type: Symbol index & relocation type"]
```

The key difference between RSO and REL files is that RSOs have explicit export and import symbol tables, making them more suitable for reusable library code.

Sources: [src/util/rso.rs:46-248](), [src/util/rso.rs:300-357](), [src/util/rso.rs:378-397]()

## Commands for REL Processing

The toolkit provides the following commands for REL processing:

| Command | Description | Key Parameters |
|---------|-------------|----------------|
| `rel info` | Displays information about a REL file | REL file path, `-r` to show relocations |
| `rel make` | Creates REL files from ELF/PLF files | Input files, project config, module names, version |
| `rel merge` | Merges a DOL + REL(s) into an ELF | DOL file, REL file(s), output ELF path |

### REL Info Command

The `rel info` command parses a REL file and displays information about its structure, including:
- Module ID and version
- Section information (name, type, size, offset)
- Discovered symbols
- Relocations (if `-r` flag is specified)

### REL Make Command

The `rel make` command creates REL files from ELF/PLF files. The workflow is:

```mermaid
flowchart TD
    InputFiles["Input ELF/PLF Files"] --> LoadModules["Load Module Objects"]
    ConfigFile["Project Configuration"] --> |"optional"| LoadExistingRELs["Load Existing REL Headers"]
    LoadModules --> CreateSymbolMap["Create Symbol Map"]
    CreateSymbolMap --> ResolveRelocations["Resolve Relocations"]
    LoadExistingRELs --> |"if specified"| WriteRELs["Write REL Files"]
    ResolveRelocations --> WriteRELs
    WriteRELs --> OutputRELs["Output REL Files"]
    
    subgraph "Key Functions"
        LoadModules --> |"uses"| LoadObj["load_obj()"]
        ResolveRelocations --> |"uses"| ResolveFunc["resolve_relocations()"]
        WriteRELs --> |"uses"| WriteRelFunc["write_rel()"]
    end
```

This command handles all the complex work of resolving relocations between modules, preserving existing REL header information when available, and writing properly formatted REL files.

### REL Merge Command

The `rel merge` command combines a DOL file and one or more REL files into a single ELF file:

```mermaid
flowchart TD
    InputDOL["Input DOL File"] --> ProcessDOL["Process DOL"]
    InputRELs["Input REL Files"] --> ProcessRELs["Process RELs"]
    ProcessDOL --> MergeObjects["Merge Objects"]
    ProcessRELs --> MergeObjects
    MergeObjects --> ApplyRelocations["Apply Relocations"]
    ApplyRelocations --> AnalyzeCode["Analyze Code (detect functions)"]
    AnalyzeCode --> WriteELF["Write ELF"]
    WriteELF --> OutputELF["Output ELF File"]
```

This is particularly useful for analysis or debugging purposes, as it allows tools to work with a single combined executable.

Sources: [src/cmd/rel.rs:51-124](), [src/cmd/rel.rs:266-409](), [src/cmd/rel.rs:412-475](), [src/cmd/rel.rs:480-618]()

## Commands for RSO Processing

The toolkit provides the following commands for RSO processing:

| Command | Description | Key Parameters |
|---------|-------------|----------------|
| `rso info` | Displays information about an RSO file | RSO file path |
| `rso make` | Creates an RSO from an ELF file | Input ELF, output path, module name, export file |

### RSO Info Command

The `rso info` command parses an RSO file and displays basic information about the module.

### RSO Make Command

The `rso make` command creates an RSO file from an ELF file:

```mermaid
flowchart TD
    InputELF["Input ELF File"] --> LoadELF["Load ELF Object"]
    ExportFile["Export Symbol List"] --> |"optional"| ProcessSymbols["Process Symbols"]
    LoadELF --> ProcessSymbols
    ProcessSymbols --> ProcessSections["Process Sections"]
    ProcessSections --> WriteHeader["Write RSO Header"]
    WriteHeader --> WriteSections["Write Sections"]
    WriteSections --> WriteName["Write Module Name"]
    WriteName --> CollectSymbols["Collect Export/Import Symbols"]
    CollectSymbols --> CollectRelocations["Collect Relocations"]
    CollectRelocations --> ApplyRelocations["Apply Relocations"]
    ApplyRelocations --> WriteSymbolTables["Write Symbol Tables"]
    WriteSymbolTables --> WriteRelocationTables["Write Relocation Tables"]
    WriteRelocationTables --> FinalizeHeader["Finalize Header"]
    FinalizeHeader --> OutputRSO["Output RSO File"]
```

The process involves carefully handling symbol tables, relocations, and section data to create a properly formatted RSO file.

Sources: [src/cmd/rso.rs:25-73](), [src/cmd/rso.rs:76-84](), [src/cmd/rso.rs:130-517]()

## Relocations in REL and RSO Files

Both REL and RSO files use relocations to reference symbols in other modules. The toolkit supports various relocation types:

| Relocation Type | Description |
|-----------------|-------------|
| `R_PPC_ADDR32` | 32-bit absolute address |
| `R_PPC_ADDR16_LO` | Low 16 bits of an address |
| `R_PPC_ADDR16_HI` | High 16 bits of an address |
| `R_PPC_ADDR16_HA` | High 16 bits of an address, adjusted |
| `R_PPC_REL24` | 24-bit relative branch |
| `R_PPC_REL14` | 14-bit relative branch |
| `R_DOLPHIN_NOP` | Special relocation for skipping offsets |
| `R_DOLPHIN_SECTION` | Special relocation for changing sections |
| `R_DOLPHIN_END` | Special relocation marking the end of a list |

The REL format also uses special Dolphin-specific relocations like `R_DOLPHIN_NOP`, `R_DOLPHIN_SECTION`, and `R_DOLPHIN_END` to navigate the relocation tables.

```mermaid
flowchart TD
    RelocProcess["Relocation Processing"]
    
    subgraph "REL Relocations"
        RelRelocType["Relocation Type"] --> StandardRel["Standard ELF relocations"]
        RelRelocType --> DolphinRel["Dolphin-specific relocations"]
        
        StandardRel --> AddrRel["R_PPC_ADDR32, R_PPC_ADDR16_*"]
        StandardRel --> RelRel["R_PPC_REL24, R_PPC_REL14"]
        
        DolphinRel --> NopRel["R_DOLPHIN_NOP: Skip offset"]
        DolphinRel --> SectionRel["R_DOLPHIN_SECTION: Change section"]
        DolphinRel --> EndRel["R_DOLPHIN_END: End of list"]
    end
    
    subgraph "RSO Relocations"
        RsoRelocType["Relocation Type"]
        RsoRelocTarget["Relocation Target"]
        
        RsoRelocType --> InternalRso["Internal: Within the same module"]
        RsoRelocType --> ExternalRso["External: To another module"]
        
        RsoRelocTarget --> SectionRso["Section + Offset (for internal)"]
        RsoRelocTarget --> SymbolRso["Symbol (for external)"]
    end
    
    RelRelocType --> RelocProcess
    RsoRelocType --> RelocProcess
    RelocProcess --> ApplyReloc["Apply relocations to code/data"]
```

The toolkit provides functions for applying relocations during both REL creation and when merging REL files into an ELF.

Sources: [src/util/rel.rs:497-557](), [src/cmd/rel.rs:196-264](), [src/cmd/rel.rs:620-665]()

## Integration with Linker Scripts

When creating REL files, the toolkit can generate appropriate linker scripts. The `generate_ldscript_partial` function in `src/util/lcf.rs` handles this specifically for relocatable objects like REL and RSO.

The generated linker script ensures:
- All sections are properly aligned
- Special sections like `.data` include exception tables
- Required symbols are marked as "FORCEACTIVE" to prevent them from being optimized away
- Entry point sections (like `.init`) are present, even if empty

This helps ensure that the compiled modules will work correctly when loaded by the game.

Sources: [src/util/lcf.rs:60-98]()

## REL vs. RSO Comparison

| Feature | REL | RSO |
|---------|-----|-----|
| **Primary use** | Game-specific modules | Reusable library code |
| **Symbol handling** | Implicit (via relocations) | Explicit export/import tables |
| **Symbol lookup** | By offset/section | By name (with hash) |
| **Module interaction** | Via module IDs | Via symbol names |
| **Version support** | Multiple (1-3) | Single (1) |
| **Special relocations** | Dolphin-specific types | Standard ELF types |

Both formats serve the purpose of providing dynamically loadable code for GameCube/Wii applications, but with different approaches to symbol resolution and module interaction.

Sources: [src/util/rel.rs:38-93](), [src/util/rso.rs:46-158]()

## Process Flow Diagram

The following diagram shows how the toolkit processes REL and RSO files within the larger toolkit architecture:

```mermaid
flowchart TB
    CLICommands["CLI Commands"] --> RelCommands["rel commands"]
    CLICommands --> RsoCommands["rso commands"]
    
    RelCommands --> RelInfo["rel info"]
    RelCommands --> RelMake["rel make"]
    RelCommands --> RelMerge["rel merge"]
    
    RsoCommands --> RsoInfo["rso info"]
    RsoCommands --> RsoMake["rso make"]
    
    RelInfo --> ProcessREL["process_rel()"]
    RelMake --> LoadObj["load_obj()"]
    RelMake --> ResolveRelocations["resolve_relocations()"]
    RelMake --> WriteREL["write_rel()"]
    
    RelMerge --> ProcessDOL["process_dol()"]
    RelMerge --> ProcessREL
    RelMerge --> MergeObjects["merge objects"]
    RelMerge --> LinkRelocations["link_relocations()"]
    RelMerge --> WriteELF["write_elf()"]
    
    RsoInfo --> ProcessRSO["process_rso()"]
    RsoMake --> CreateRSO["create_rso()"]
    
    ProcessREL --> ObjInfo["ObjInfo representation"]
    ProcessRSO --> ObjInfo
    MergeObjects --> ObjInfo
    
    ObjInfo --> Analysis["Binary Analysis"]
    ObjInfo --> Signature["Signature Application"]
    
    subgraph "Core Object Model"
        ObjInfo
    end
```

This diagram shows how the REL and RSO processing components integrate with the rest of the toolkit, particularly how they all use the common `ObjInfo` representation.

Sources: [src/cmd/rel.rs:118-124](), [src/cmd/rso.rs:70-74](), [src/util/rel.rs:351-554](), [src/util/rso.rs:415-569]()

---

# Page: ELF Processing

# ELF Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/elf.rs](src/cmd/elf.rs)
- [src/cmd/elf2dol.rs](src/cmd/elf2dol.rs)
- [src/cmd/rso.rs](src/cmd/rso.rs)
- [src/util/elf.rs](src/util/elf.rs)

</details>



The ELF (Executable and Linkable Format) processing module in decomp-toolkit provides powerful capabilities for working with ELF files in GameCube/Wii decompilation projects. This component handles loading, analyzing, manipulating, and converting ELF files to and from the toolkit's internal object representation. For DOL file processing, see [DOL Processing](#3), and for REL file processing, see [REL and RSO Processing](#4).

## ELF Processing Pipeline

```mermaid
flowchart TD
    ELFFile["ELF File"] --> ProcessELF["process_elf()"]
    ProcessELF --> ObjInfo["ObjInfo"]
    
    ObjInfo --> WriteELF["write_elf()"]
    WriteELF --> OutputELF["Output ELF"]
    
    ObjInfo --> |"elf2dol"| ConvertToDOL["ELF to DOL Conversion"]
    ConvertToDOL --> OutputDOL["DOL File"]
    
    ObjInfo --> |"rso make"| ConvertToRSO["ELF to RSO Conversion"]
    ConvertToRSO --> OutputRSO["RSO File"]
    
    ObjInfo --> |"elf fixup"| FixupELF["Fix GNU Assembler Issues"]
    FixupELF --> FixedELF["Fixed ELF"]
    
    ObjInfo --> |"elf info"| AnalyzeELF["Extract ELF Information"]
    AnalyzeELF --> InfoOutput["Information Display"]
    
    ObjInfo --> |"elf disasm"| Disassemble["Disassemble to Assembly"]
    Disassemble --> Assembly["Assembly Files"]
    
    subgraph "Core Processing"
        ProcessELF
        ObjInfo
        WriteELF
    end
```

Sources: [src/util/elf.rs:50-350](), [src/cmd/elf.rs:113-131](), [src/cmd/elf2dol.rs:50-160](), [src/cmd/rso.rs:130-517]()

## ELF Command Structure

decomp-toolkit provides several commands for working with ELF files, accessed through the `elf` subcommand:

```mermaid
flowchart LR
    CLI["CLI Interface"] --> ELFCommand["elf command"]
    
    ELFCommand --> Config["config"]
    ELFCommand --> Disasm["disasm"]
    ELFCommand --> Fixup["fixup"]
    ELFCommand --> Signatures["sigs"]
    ELFCommand --> Info["info"]
    
    Config --> ["Generate configuration files from executable ELF"]
    Disasm --> ["Disassemble ELF to assembly"]
    Fixup --> ["Fix GNU assembler object files"]
    Signatures --> ["Build function signatures from ELF"]
    Info --> ["Display ELF file information"]
```

Sources: [src/cmd/elf.rs:35-111]()

## ELF to Internal Object Conversion

The core of ELF processing is the conversion between ELF files and the toolkit's internal object representation (`ObjInfo`). This is primarily handled by the `process_elf()` function.

### Processing Flow

```mermaid
flowchart TD
    ELFFile["ELF File"] --> ParseELF["Parse with object::File"]
    ParseELF --> ValidateELF["Validate Architecture/Endianness"]
    ValidateELF --> ProcessSections["Process Sections"]
    
    ProcessSections --> LoadCommentSection["Load .comment Section"]
    ProcessSections --> LoadSplitMetaSection["Load .note.split Section"]
    ProcessSections --> ProcessSymbols["Process Symbols"]
    
    ProcessSymbols --> BuildLinkOrder["Build Link Order"]
    BuildLinkOrder --> ProcessRelocations["Process Relocations"]
    
    ProcessRelocations --> CreateObjInfo["Create ObjInfo"]
```

Sources: [src/util/elf.rs:50-350]()

### Section Mapping

During ELF processing, each ELF section is mapped to an internal `ObjSection` based on its characteristics:

| ELF Section Kind | Internal Section Kind | Description |
|------------------|----------------------|-------------|
| `SectionKind::Text` | `ObjSectionKind::Code` | Executable code sections |
| `SectionKind::Data` | `ObjSectionKind::Data` | Writable data sections |
| `SectionKind::ReadOnlyData` | `ObjSectionKind::ReadOnlyData` | Read-only data sections |
| `SectionKind::UninitializedData` | `ObjSectionKind::Bss` | Uninitialized data sections |

Sources: [src/util/elf.rs:73-107]()

### Symbol Mapping

ELF symbols are mapped to internal `ObjSymbol` objects, preserving attributes such as name, address, size, and binding:

| ELF Symbol Kind | Internal Symbol Kind | Description |
|-----------------|----------------------|-------------|
| `SymbolKind::Text` | `ObjSymbolKind::Function` | Function symbols |
| `SymbolKind::Data` | `ObjSymbolKind::Object` | Data symbols |
| `SymbolKind::Section` | `ObjSymbolKind::Section` | Section symbols |
| `SymbolKind::Unknown / Label` | `ObjSymbolKind::Unknown` | Unknown symbol types |

Sources: [src/util/elf.rs:860-913]()

### Relocation Mapping

ELF relocations are converted to internal `ObjReloc` objects:

| ELF Relocation Type | Internal Relocation Kind | Description |
|---------------------|--------------------------|-------------|
| `R_PPC_ADDR32` | `ObjRelocKind::Absolute` | 32-bit absolute address |
| `R_PPC_ADDR16_LO` | `ObjRelocKind::PpcAddr16Lo` | Low 16 bits of absolute address |
| `R_PPC_ADDR16_HI` | `ObjRelocKind::PpcAddr16Hi` | High 16 bits of absolute address |
| `R_PPC_ADDR16_HA` | `ObjRelocKind::PpcAddr16Ha` | Adjusted high 16 bits of absolute address |
| `R_PPC_REL24` | `ObjRelocKind::PpcRel24` | 24-bit PC-relative offset |
| `R_PPC_REL14` | `ObjRelocKind::PpcRel14` | 14-bit PC-relative offset |
| `R_PPC_EMB_SDA21` | `ObjRelocKind::PpcEmbSda21` | Small data area relative offset |

Sources: [src/util/elf.rs:915-975]()

## Writing ELF Files

The `write_elf()` function converts the internal object representation back to an ELF file.

### Writing Flow

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> CreateWriter["Create ELF Writer"]
    CreateWriter --> ReserveSections["Reserve Sections"]
    ReserveSections --> GenerateComment[".comment Section"]
    ReserveSections --> GenerateSplitMeta[".note.split Section"]
    
    GenerateComment --> ProcessSymbols["Process Symbols"]
    GenerateSplitMeta --> ProcessSymbols
    
    ProcessSymbols --> WriteFileHeader["Write File Header"]
    WriteFileHeader --> WriteProgramHeaders["Write Program Headers"]
    WriteProgramHeaders --> WriteSectionData["Write Section Data"]
    
    WriteSectionData --> WriteRelocations["Write Relocations"]
    WriteRelocations --> WriteSymbols["Write Symbols"]
    WriteSymbols --> WriteStringTables["Write String Tables"]
    
    WriteStringTables --> WriteCommentData["Write .comment Data"]
    WriteCommentData --> WriteSplitMetaData["Write .note.split Data"]
    WriteSplitMetaData --> WriteSectionHeaders["Write Section Headers"]
```

Sources: [src/util/elf.rs:387-858]()

### Special Sections

The ELF writer can generate special Metrowerks-specific sections:

1. `.comment` - Contains Metrowerks compiler metadata, including:
   - Compiler version
   - Processor settings
   - Symbol attributes

2. `.note.split` - Contains split metadata for decompilation:
   - Generator information
   - Module information
   - Virtual addresses for symbols

Sources: [src/util/elf.rs:438-487](), [src/util/elf.rs:765-853]()

## ELF to DOL Conversion

The `elf2dol` command converts ELF files to DOL format (executable format used on GameCube/Wii).

### Conversion Process

```mermaid
flowchart TD
    ELFFile["ELF File"] --> OpenFile["Open File"]
    OpenFile --> CheckFormat["Check File Format"]
    
    CheckFormat -->|"ELF"| ParseELF["Parse ELF"]
    CheckFormat -->|"ALF"| ConvertALF["Convert ALF"]
    
    ParseELF --> ExtractTextSections["Extract Text Sections"]
    ParseELF --> ExtractDataSections["Extract Data Sections"]
    ParseELF --> ExtractBSSSections["Extract BSS Sections"]
    
    ExtractTextSections --> BuildDOLHeader["Build DOL Header"]
    ExtractDataSections --> BuildDOLHeader
    ExtractBSSSections --> BuildDOLHeader
    
    BuildDOLHeader --> WriteDOLFile["Write DOL File"]
    ConvertALF --> WriteDOLFile
```

Sources: [src/cmd/elf2dol.rs:50-160]()

### DOL Structure

A DOL file consists of:
- A header containing section information
- Up to 7 text (code) sections
- Up to 11 data sections
- BSS information (address and size)

The `elf2dol` command maps ELF sections to DOL sections based on their type (text, data, or BSS) and ensures the output DOL file has properly aligned sections.

Sources: [src/cmd/elf2dol.rs:36-46](), [src/cmd/elf2dol.rs:261-289]()

## ELF to RSO Conversion

The `rso make` command converts ELF files to RSO (Relocatable Shared Object) format, used for dynamic libraries on GameCube/Wii.

### Conversion Process

```mermaid
flowchart TD
    ELFFile["ELF File"] --> OpenFile["Open File"]
    OpenFile --> ParseELF["Parse ELF"]
    
    ParseELF --> BuildHeader["Build RSO Header"]
    BuildHeader --> WriteSectionInfo["Write Section Info Table"]
    WriteSectionInfo --> ProcessSections["Process Sections"]
    
    ProcessSections --> WriteModuleName["Write Module Name"]
    WriteModuleName --> ProcessSymbols["Process Symbols"]
    
    ProcessSymbols --> ExportTable["Generate Export Table"]
    ProcessSymbols --> ImportTable["Generate Import Table"]
    
    ExportTable --> ProcessRelocations["Process Relocations"]
    ImportTable --> ProcessRelocations
    
    ProcessRelocations --> WriteExportTable["Write Export Table"]
    WriteExportTable --> WriteImportTable["Write Import Table"]
    
    WriteImportTable --> WriteRelocations["Write Relocation Tables"]
    WriteRelocations --> FinalizeDOLFile["Finalize RSO File"]
```

Sources: [src/cmd/rso.rs:130-517]()

### RSO Structure

An RSO file contains:
- A header with module information
- Section information
- Export and import symbol tables
- Internal and external relocation tables
- Symbol name tables

The `rso make` command processes each section, symbol, and relocation from the input ELF file and organizes them into the RSO format.

Sources: [src/cmd/rso.rs:131-142](), [src/cmd/rso.rs:203-241]()

## ELF Fixup

The `elf fixup` command fixes issues with GNU assembler built object files to make them compatible with the toolkit's processing requirements.

### Fixup Process

```mermaid
flowchart TD
    InputELF["Input ELF"] --> ParseELF["Parse ELF"]
    ParseELF --> CreateNewELF["Create New ELF"]
    
    CreateNewELF --> WriteFileSymbol["Write File Symbol"]
    WriteFileSymbol --> WriteSectionSymbols["Write Section Symbols"]
    
    WriteSectionSymbols --> CopySections["Copy Sections"]
    CopySections --> CopySymbols["Copy and Fix Symbols"]
    
    CopySymbols --> ProcessRelocations["Process and Fix Relocations"]
    ProcessRelocations --> WriteOutput["Write Output ELF"]
```

Sources: [src/cmd/elf.rs:193-342]()

### Key Fixup Tasks

The fixup process performs several important tasks:

1. Ensures a proper file symbol exists (adding one with an "asm" suffix if not found)
2. Correctly manages section symbols
3. Fixes symbol references in relocations
4. Replaces section symbol references with direct symbol references where possible

Sources: [src/cmd/elf.rs:203-233](), [src/cmd/elf.rs:288-335]()

## ELF Information Display

The `elf info` command provides detailed information about an ELF file's structure and contents.

### Information Categories

The command displays:

1. **Basic Information**:
   - ELF type
   - Section count
   - Symbol count
   - Relocation count

2. **Section Information**:
   - Name
   - Type
   - Size
   - File offset
   - Index

3. **Symbol Information**:
   - Section
   - Address
   - Size
   - Name

4. **Metrowerks Metadata** (if available):
   - Compiler version
   - Processor settings
   - Symbol attributes

5. **Split Metadata** (if available):
   - Generator information
   - Module information
   - Virtual addresses

Sources: [src/cmd/elf.rs:425-566]()

## Integration with Object Model

The ELF processing functionality integrates with the toolkit's [Object Data Model](#2.2) to provide a unified representation of different executable and object formats. This integration allows for consistent processing regardless of the source format.

```mermaid
flowchart TD
    ELFFile["ELF File"] -->|"process_elf()"| ObjInfo["ObjInfo"]
    DOLFile["DOL File"] -->|"process_dol()"| ObjInfo
    RELFile["REL File"] -->|"process_rel()"| ObjInfo
    
    ObjInfo -->|"write_elf()"| OutputELF["Output ELF"]
    ObjInfo -->|"Binary Analysis"| EnhancedInfo["Enhanced ObjInfo"]
    ObjInfo -->|"split_obj()"| SplitObjects["Split Objects"]
```

Sources: [src/util/elf.rs:50-65](), [src/util/elf.rs:387-396]()

---

# Page: Binary Analysis

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/cfa.rs](src/analysis/cfa.rs)
- [src/analysis/pass.rs](src/analysis/pass.rs)
- [src/analysis/slices.rs](src/analysis/slices.rs)
- [src/analysis/tracker.rs](src/analysis/tracker.rs)

</details>



This document describes the Binary Analysis system within decomp-toolkit, which is responsible for analyzing GameCube/Wii executable files to discover and extract their structure. The Binary Analysis system powers many of the toolkit's key features, including function detection, relocation tracking, and data type inference. For information about specific applications of this analysis, see [Control Flow Analysis](#6.1) and [Relocation Tracking](#6.2).

## Overview

Binary Analysis in decomp-toolkit provides the core capabilities needed to understand the structure and behavior of compiled PowerPC code. It's responsible for:

- Discovering functions and their boundaries
- Tracking relocations for position-independent code
- Identifying data types and structures
- Detecting control flow constructs (branches, jumps, etc.)
- Finding special compiler-generated patterns

The analysis is primarily performed through static analysis and symbolic execution of PowerPC instructions, with specialized detection for GameCube/Wii code patterns.

**Architecture Overview Diagram**

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> AnalyzerState["AnalyzerState"]
    
    AnalyzerState --> |"coordinates"| AnalysisComponents["Analysis Components"]
    
    subgraph AnalysisComponents
        Tracker["Tracker (Relocations)"]
        FunctionSlices["FunctionSlices (Control Flow)"]
        Passes["Analysis Passes"]
    end
    
    AnalyzerState --> |"tracks"| Functions["Functions Map"]
    AnalyzerState --> |"tracks"| JumpTables["Jump Tables Map"]
    AnalyzerState --> |"tracks"| KnownSymbols["Known Symbols"]
    
    Tracker --> |"finds"| Relocations["Relocations"]
    Tracker --> |"identifies"| DataTypes["Data Types"]
    
    FunctionSlices --> |"analyzes"| BlockStructure["Basic Blocks"]
    FunctionSlices --> |"detects"| PrologueEpilogue["Prologues/Epilogues"]
    FunctionSlices --> |"identifies"| TailCalls["Tail Calls"]
    
    Passes --> |"runs"| SpecialDetectors["Special Pattern Detectors"]
    
    AnalyzerState --> |"applies to"| ObjInfo
```

Sources: [src/analysis/cfa.rs:120-241](), [src/analysis/tracker.rs:67-111](), [src/analysis/slices.rs:21-35](), [src/analysis/pass.rs:14-16]()

## Core Components

The Binary Analysis system consists of several tightly integrated components:

### AnalyzerState

The `AnalyzerState` is the central coordinator for binary analysis. It maintains the global state of the analysis, including:

- Map of discovered functions and their properties
- Jump table locations and sizes
- Known symbols discovered during analysis
- Information about sections

The analyzer state provides methods to detect functions, process individual functions, and apply the results of the analysis back to the object file.

```
struct AnalyzerState {
    sda_bases: Option<(u32, u32)>,         // Small data area bases (r2, r13)
    functions: Map<SectionAddress, FunctionInfo>,  // Discovered functions
    jump_tables: Map<SectionAddress, u32>,  // Jump tables (address, size)
    known_symbols: Map<SectionAddress, Vec<ObjSymbol>>,  // Discovered symbols
    known_sections: Map<SectionIndex, String>,  // Section names
}
```

Sources: [src/analysis/cfa.rs:97-127]()

### SectionAddress

`SectionAddress` is a fundamental data structure that represents an address within a specific section. It allows the toolkit to reason about addresses when the absolute location in memory may not be known (especially for relocatable objects).

```
struct SectionAddress {
    section: SectionIndex,  // Index of the section
    address: u32,           // Offset within the section
}
```

Sources: [src/analysis/cfa.rs:25-95]()

### Function Analysis and Tracking

**Function Discovery Process Diagram**

```mermaid
flowchart TD
    Start["Start Analysis"] --> DetectKnown["Detect Known Functions"]
    DetectKnown --> ProcessEntry["Process Entry Point"]
    ProcessEntry --> ProcessFunction["Process Function"]
    
    ProcessFunction --> |"per function"| Analyze["Analyze Control Flow"]
    Analyze --> DetectPrologueEpilogue["Detect Prologue/Epilogue"]
    DetectPrologueEpilogue --> FindBranches["Find Branches & Function Calls"]
    FindBranches --> |"discover new"| NewFunctions["New Functions"]
    NewFunctions --> |"queue"| ProcessFunction
    
    FindBranches --> |"find"| JumpTables["Jump Tables"]
    FindBranches --> CheckTailCall["Check Tail Calls"]
    
    ProcessFunction --> Finalize["Finalize Functions"]
    Finalize --> ApplyResults["Apply Results to ObjInfo"]
    
    subgraph "Function Processing"
        Analyze
        DetectPrologueEpilogue
        FindBranches
        CheckTailCall
        JumpTables
    end
```

Sources: [src/analysis/cfa.rs:242-521](), [src/analysis/slices.rs:426-504]()

## Relocation Tracking

Relocation tracking is a critical part of the binary analysis system. It identifies how code references other code and data, which is essential for correctly splitting objects and generating relocatable code.

### Tracker

The `Tracker` class analyzes code to find all relocations (references to code or data) in the binary. It supports different PowerPC relocation types:

- Ha/Hi/Lo pairs (for 32-bit addressing)
- Small data area references (SDA21)
- Relative branches (Rel14, Rel24)
- Absolute references

```
struct Tracker {
    processed_functions: Set<SectionAddress>,
    sda2_base: Option<u32>,  // r2 register value
    sda_base: Option<u32>,   // r13 register value
    relocations: Map<SectionAddress, Relocation>,
    data_types: Map<SectionAddress, DataKind>,
    // ... other tracking state
}
```

**Relocation Detection Process Diagram**

```mermaid
flowchart TD
    Start["Start Tracking"] --> ProcessCode["Process Code Sections"]
    ProcessCode --> |"for each function"| ProcessFunction["Process Function"]
    
    ProcessFunction --> |"symbolic execution"| TrackInstructions["Track Instructions"]
    TrackInstructions --> |"check"| LoadStores["Load/Store Instructions"]
    TrackInstructions --> |"check"| Branches["Branch Instructions"]
    TrackInstructions --> |"check"| AddiOri["Addi/Ori Instructions"]
    
    LoadStores --> |"detect"| DataRelocations["Data Relocations"]
    Branches --> |"detect"| CodeRelocations["Code Relocations"]
    AddiOri --> |"detect"| AddressPairs["Hi/Lo Address Pairs"]
    
    ProcessCode --> ProcessData["Process Data Sections"]
    ProcessData --> |"find valid addresses"| DataAddresses["Data Address References"]
    
    DataRelocations --> CollectRelocations["Collect Relocations"]
    CodeRelocations --> CollectRelocations
    AddressPairs --> CollectRelocations
    DataAddresses --> CollectRelocations
    
    CollectRelocations --> ApplyRelocations["Apply Relocations to ObjInfo"]
```

Sources: [src/analysis/tracker.rs:85-503]()

### Data Type Inference

The Tracker also infers data types based on the instructions that access memory:

```
enum DataKind {
    Unknown = -1,
    Word,    // 32-bit integer
    Half,    // 16-bit integer
    Byte,    // 8-bit integer
    Float,   // Single-precision float
    Double,  // Double-precision float
}
```

The toolkit determines data types by analyzing load/store instructions. For example, when seeing `lfs` (load floating-point single), it infers the targeted data is a float.

Sources: [src/analysis/tracker.rs:55-65](), [src/analysis/tracker.rs:825-877]()

## Function Analysis

Function analysis is performed by the `FunctionSlices` class, which analyzes the structure of a function to identify:

- Basic blocks and their boundaries
- Branches between blocks
- Function calls (references to other functions)
- Prologue and epilogue sequences
- Tail calls and jump tables

### Basic Block Structure

```
struct FunctionSlices {
    blocks: Map<SectionAddress, Option<SectionAddress>>,  // Start -> End of block
    branches: Map<SectionAddress, Vec<SectionAddress>>,   // Branch source -> targets
    function_references: Set<SectionAddress>,             // Called functions
    jump_table_references: Map<SectionAddress, u32>,      // Jump tables
    prologue: Option<SectionAddress>,                     // Function prologue
    epilogue: Option<SectionAddress>,                     // Function epilogue
    // ... other state
}
```

**Function Structure Analysis Diagram**

```mermaid
flowchart TD
    Function["Function Entry Point"] --> |"analyze"| DetectBlocks["Detect Basic Blocks"]
    DetectBlocks --> DetectPrologue["Detect Prologue"]
    DetectBlocks --> DetectEpilogue["Detect Epilogue"]
    DetectBlocks --> TrackBranches["Track Branches"]
    
    TrackBranches --> |"follow"| BranchTargets["Branch Targets"]
    BranchTargets --> |"new blocks"| DetectBlocks
    
    TrackBranches --> |"detect"| JumpTables["Jump Tables"]
    JumpTables --> |"entries"| BranchTargets
    
    TrackBranches --> |"detect"| FunctionCalls["Function Calls"]
    TrackBranches --> |"analyze"| PossibleTailCalls["Possible Tail Calls"]
    
    PossibleTailCalls --> |"analyze"| TailCallCheck["Tail Call Checks"]
    TailCallCheck --> |"is tail call"| RecordFunctionRef["Record Function Reference"]
    TailCallCheck --> |"not tail call"| DetectBlocks
    
    DetectBlocks --> ConnectBlocks["Connect Block Graph"]
    ConnectBlocks --> FinalizeFunction["Finalize Function"]
```

Sources: [src/analysis/slices.rs:21-35](), [src/analysis/slices.rs:426-504]()

### Prologue and Epilogue Detection

The analysis identifies function prologues and epilogues by looking for specific instruction patterns:

**Prologue Pattern**:
- `stwu r1, -X(r1)` (store and update stack pointer)
- `mflr r0` (move from link register)

**Epilogue Pattern**:
- `mtlr r0` (move to link register)
- `addi r1, r1, X` (restore stack pointer)

This identification helps determine function boundaries and properly split code into functions.

Sources: [src/analysis/slices.rs:80-101](), [src/analysis/slices.rs:133-159](), [src/analysis/slices.rs:160-193]()

### Tail Call Analysis

Tail call detection is a sophisticated part of the function analysis. A tail call occurs when a function ends by jumping to another function rather than returning to its caller. The analysis uses several heuristics to determine if a branch is a tail call:

- If the branch target is before the function start
- If the target is in a different section
- If there's zeroed padding before the target address
- If a prologue pattern is found at the target

Sources: [src/analysis/slices.rs:597-713]()

## Analysis Passes

The Binary Analysis system includes several specialized analysis passes that detect specific patterns in the code:

### FindTRKInterruptVectorTable

Locates the TRK (Target Resident Kernel) interrupt vector table by searching for its characteristic header:
`"Metrowerks Target Resident Kernel for PowerPC"`.

Sources: [src/analysis/pass.rs:18-61]()

### FindSaveRestSleds

Identifies compiler-generated "sleds" for saving and restoring registers:
- `__save_fpr` / `__restore_fpr` (floating-point registers)
- `__save_gpr` / `__restore_gpr` (general-purpose registers)
- `_savevr` / `_restorevr` (vector registers)

Sources: [src/analysis/pass.rs:63-116]()

### FindRelCtorsDtors

Locates constructors and destructors sections (`.ctors` and `.dtors`) in relocatable objects. These sections contain function pointers that are called during program initialization and termination.

Sources: [src/analysis/pass.rs:118-262]()

### FindRelRodataData

Identifies read-only data (`.rodata`) and normal data (`.data`) sections in relocatable objects.

Sources: [src/analysis/pass.rs:264-303]()

## Integration with Other Systems

The Binary Analysis system is tightly integrated with other parts of the decomp-toolkit:

**Integration Diagram**

```mermaid
graph TD
    CLI["Command Line Interface"] --> |"commands"| ObjectProcessing["Object Processing"]
    ObjectProcessing --> |"uses"| BinaryAnalysis["Binary Analysis"]
    
    BinaryAnalysis --> |"outputs"| AnalysisResults["Analysis Results"]
    
    AnalysisResults --> |"informs"| ObjSplitting["Object Splitting"]
    AnalysisResults --> |"enables"| CodeGeneration["Code Generation"]
    AnalysisResults --> |"powers"| Diffing["Binary Diffing"]
    
    subgraph "Binary Analysis Components"
        AnalyzerState["AnalyzerState"]
        Tracker["Tracker"]
        FunctionSlices["FunctionSlices"]
        AnalysisPasses["Analysis Passes"]
    end
    
    BinaryAnalysis --> |"contains"| AnalyzerState
    BinaryAnalysis --> |"contains"| Tracker
    BinaryAnalysis --> |"contains"| FunctionSlices
    BinaryAnalysis --> |"contains"| AnalysisPasses
```

Sources: [src/analysis/cfa.rs:120-241](), [src/analysis/tracker.rs:67-111](), [src/analysis/slices.rs:21-35]()

## Summary

The Binary Analysis system is a critical component of the decomp-toolkit that enables the extraction and understanding of compiled GameCube/Wii code. Through its components:

- `AnalyzerState`: Coordinates the overall analysis
- `Tracker`: Identifies relocations and data types
- `FunctionSlices`: Analyzes function structure and control flow
- Analysis passes: Detect special patterns in the code

The system provides the foundation for many of the toolkit's key features, including object splitting, code generation, and binary diffing.

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/cfa.rs](src/analysis/cfa.rs)
- [src/analysis/pass.rs](src/analysis/pass.rs)

</details>



This page documents the Control Flow Analysis (CFA) system in decomp-toolkit. CFA is a core analytical component that discovers functions, determines their boundaries, builds control flow graphs, and identifies key structures within PowerPC binaries. For information about how relocations are tracked during analysis, see [Relocation Tracking](#6.2).

## Purpose and Overview

Control Flow Analysis serves as a foundation for many of decomp-toolkit's features by:

1. Identifying function entry points and boundaries
2. Building representations of function control flow
3. Detecting jump tables and their targets
4. Finding gaps between functions where additional code might exist
5. Recognizing common function patterns and structures

The analysis results populate the object model with accurate function symbols and boundaries, essential for proper decompilation and code generation.

```mermaid
flowchart TD
    subgraph "Binary Analysis Framework"
        CFA["Control Flow Analysis"]
        RT["Relocation Tracking"]
        FA["Function Analysis"]
    end
    
    ObjInfo["ObjInfo"] --> CFA
    CFA --> AnalyzerState["AnalyzerState"]
    AnalyzerState --> Functions["Functions Map"]
    AnalyzerState --> JumpTables["Jump Tables"]
    AnalyzerState --> Symbols["Discovered Symbols"]
    AnalyzerState --> Results["Analysis Results"]
    Results --> ObjInfo
```

Sources: [src/analysis/cfa.rs:120-241](). [src/analysis/cfa.rs:243-299]()

## Core Data Structures

### SectionAddress

`SectionAddress` is a fundamental structure representing an address within a specific section of an object file. It combines a section index with an offset.

```mermaid
classDiagram
    class "SectionAddress" {
        +section: SectionIndex
        +address: u32
        +new(section, address)
        +offset(offset)
        +align_up(align)
        +align_down(align)
    }
```

This structure enables address operations within the context of a specific section, preserving section boundaries during analysis.

Sources: [src/analysis/cfa.rs:25-95]()

### FunctionInfo

`FunctionInfo` stores information about an analyzed function:

```mermaid
classDiagram
    class "FunctionInfo" {
        +analyzed: bool
        +end: Option~SectionAddress~
        +slices: Option~FunctionSlices~
        +is_analyzed()
        +is_function()
        +is_non_function()
        +is_unfinalized()
    }
```

A function can exist in several states:
- **Unanalyzed**: `analyzed=false`
- **Non-function**: `analyzed=true, end=None, slices=None` (analyzed but determined not to be a function)
- **Function**: `analyzed=true, end=Some(_), slices=Some(_)` (successfully analyzed)
- **Unfinalized**: `analyzed=true, end=None, slices=Some(_)` (analysis in progress)

Sources: [src/analysis/cfa.rs:97-118]()

### AnalyzerState

`AnalyzerState` is the central component that maintains analysis state:

```mermaid
classDiagram
    class "AnalyzerState" {
        +sda_bases: Option~(u32, u32)~
        +functions: BTreeMap~SectionAddress, FunctionInfo~
        +jump_tables: BTreeMap~SectionAddress, u32~
        +known_symbols: BTreeMap~SectionAddress, Vec~ObjSymbol~~
        +known_sections: BTreeMap~SectionIndex, String~
        +apply(obj)
        +detect_functions(obj)
        +process_function_at(obj, addr)
        +finalize_functions(obj, finalize)
        +detect_new_functions(obj)
    }
```

`AnalyzerState` manages:
- Small Data Area (SDA) bases for register-relative addressing
- A map of all identified functions and their information
- Jump tables discovered during analysis
- Symbols discovered during analysis
- Section names identified during analysis

Sources: [src/analysis/cfa.rs:120-241]()

## Function Detection Process

The function detection process follows a multi-stage approach:

```mermaid
flowchart TD
    A["Start Detection"] --> B["Initialize Known Functions"]
    B --> C["Process Known Functions"]
    C --> D["Process Entry Point"]
    D --> E["Detect Functions in Gaps"]
    E --> F["Process New Functions"]
    F --> G["Finalize Unresolved Functions"]
    G -- "New functions found" --> E
    G -- "Complete" --> H["Apply Results to ObjInfo"]
```

1. **Initialization**: The system begins by collecting known functions from:
   - Exception tables (extab)
   - Symbol tables
   - The beginning of code sections

2. **Initial Processing**: Each known function is analyzed to determine its structure and boundaries.

3. **Gap Detection**: The system looks for gaps between known functions that might contain additional functions.

4. **Finalization**: Functions that couldn't be fully analyzed in earlier passes are finalized, resolving ambiguities like tail calls.

Sources: [src/analysis/cfa.rs:243-299](), [src/analysis/cfa.rs:396-521]()

## Function Analysis Algorithm

When analyzing a function at a specific address, the system:

```mermaid
flowchart TD
    A["process_function_at"] --> B["Create FunctionSlices"]
    B --> C["Analyze Starting Block"]
    C --> D["Follow Control Flow"]
    D --> E{{"Can Finalize?"}}
    E -- "Yes" --> F["Finalize Function"]
    E -- "No" --> G["Mark as Unfinalized"]
    F --> H["Record Function References"]
    F --> I["Record Jump Tables"]
    F --> J["Update Function Info"]
```

1. Creates a `FunctionSlices` object to track the function's structure
2. Analyzes the first block of the function
3. Follows all control flow paths through the function
4. Identifies function references (calls) and jump tables
5. Determines the function's end address if possible
6. If the function can't be fully analyzed (e.g., due to ambiguous tail calls), it's marked as unfinalized for later passes

Sources: [src/analysis/cfa.rs:417-448](), [src/analysis/cfa.rs:450-461]()

## Tail Call Analysis

A critical aspect of function boundary detection is tail call analysis. A tail call is a function call immediately followed by a return - the compiler often optimizes this to jump directly to the target function.

The system uses several heuristics to identify tail calls:
1. Branch instructions at the end of a potential basic block
2. No further instructions following the branch in the control flow
3. The branch target is aligned and looks like a function entry

Without proper tail call detection, functions would incorrectly encompass all code they call at the end.

Sources: [src/analysis/cfa.rs:301-394]()

## Gap Analysis

Gap analysis identifies potential functions in spaces between known functions:

```mermaid
flowchart TD
    A["detect_new_functions"] --> B["Iterate Code Sections"]
    B --> C["Find Gaps Between Functions"]
    C --> D["Skip Alignment Bytes"]
    D --> E["Create Function Entry Points"]
    E --> F["Return Whether New Functions Were Found"]
```

The algorithm:
1. For each code section, iterates through known functions in address order
2. Identifies gaps between functions
3. Skips alignment bytes (e.g., nop instructions) at the beginning of gaps
4. Adds potential function entry points at the start of remaining gaps

This process helps ensure that all code in the binary is properly analyzed and categorized.

Sources: [src/analysis/cfa.rs:463-521]()

## Integration with Object Model

After analysis is complete, the results are applied to the `ObjInfo` object:

```mermaid
flowchart TD
    A["apply()"] --> B["Rename Known Sections"]
    B --> C["Add Function Symbols"]
    C --> D["Add Jump Table Symbols"]
    D --> E["Add Other Discovered Symbols"]
```

For each discovered function, the system:
1. Creates a symbol with the name pattern `fn_<address>` or `fn_<module_id>_<address>`
2. Sets the symbol's size based on the function's end address
3. Marks it as a function symbol

Jump tables are also added as symbols with the name pattern `jumptable_<address>`.

Sources: [src/analysis/cfa.rs:130-241]()

## Additional Analysis Passes

The Control Flow Analysis system includes additional analyses:

1. **SDA Base Location**: Finds Small Data Area bases by executing from the entry point and monitoring registers r2 and r13.

2. **BSS Memset Detection**: Identifies BSS section initialization by looking for memset-like patterns in the entry function.

These utilities enhance the overall analysis by providing context about how the program uses registers and memory.

Sources: [src/analysis/cfa.rs:524-634](), [src/analysis/pass.rs:1-304]()

## Analysis Passes

The system supports additional analysis passes for detecting specific code patterns:

1. **TRK Interrupt Vector Table**: Identifies the Metrowerks Target Resident Kernel interrupt vector table.

2. **Save/Restore Sleds**: Detects standard register save/restore sequences generated by the compiler.

3. **Constructors/Destructors**: Identifies sections containing function pointers to constructors and destructors.

4. **Read-only Data**: Identifies and labels rodata and data sections.

These passes help identify common structures in GameCube/Wii binaries that would be difficult to detect with general analysis.

Sources: [src/analysis/pass.rs:14-303]()

## Applications

Control Flow Analysis is fundamental to several key features of decomp-toolkit:

1. **Function Discovery**: Identifying all functions in the binary
2. **Accurate Splitting**: Determining where functions begin and end for proper object splitting
3. **Symbol Generation**: Creating meaningful symbols for functions and data
4. **Jump Table Recognition**: Identifying indirect branches and their targets
5. **Code vs Data Differentiation**: Distinguishing code from data embedded within code sections

By building an accurate model of the program's control flow, the system enables precise decompilation and reconstruction of the original source code structure.

---

# Page: Relocation Tracking

# Relocation Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [src/analysis/slices.rs](src/analysis/slices.rs)
- [src/analysis/tracker.rs](src/analysis/tracker.rs)
- [src/obj/relocations.rs](src/obj/relocations.rs)
- [src/util/diff.rs](src/util/diff.rs)

</details>



This page documents the relocation tracking system in decomp-toolkit, which is responsible for identifying and managing memory references within binary code. The system analyzes code and data to extract relocation information, which is essential for properly reconstructing and manipulating GameCube/Wii executables during decompilation.

For information about the control flow analysis that works alongside relocation tracking, see [Control Flow Analysis](#6.1).

## 1. Purpose and Overview

The relocation tracking system serves several critical functions in the decompilation process:

1. **Detecting memory references** - Identifies when code accesses data or branches to other code locations
2. **Categorizing relocation types** - Classifies references based on PowerPC addressing modes
3. **Resolving symbols** - Creates or updates symbols based on detected relocations
4. **Inferring data types** - Determines likely data types based on load/store operations
5. **Distinguishing section types** - Helps classify sections as data, rodata, sdata, or sbss

```mermaid
flowchart TD
    subgraph "Relocation Tracking System"
        Tracker["Tracker"]
        RelocationEnum["Relocation Types"]
        ProcessCode["Process Code"]
        ProcessData["Process Data"]
        ApplyRelocations["Apply Relocations"]
        
        Tracker -->|"Uses"| RelocationEnum
        Tracker -->|"Analyzes"| ProcessCode
        Tracker -->|"Analyzes"| ProcessData
        Tracker -->|"Generates"| ApplyRelocations
    end
    
    subgraph "Input"
        ObjInfo["ObjInfo"]
        Functions["Functions"]
        DataSections["Data Sections"]
    end
    
    subgraph "Output"
        Relocations["Relocations"]
        DataTypes["Data Types"]
        Symbols["Symbols"]
        SectionTypes["Section Types"]
    end
    
    ObjInfo --> Tracker
    Functions --> ProcessCode
    DataSections --> ProcessData
    
    ProcessCode --> Relocations
    ProcessData --> Relocations
    ProcessCode --> DataTypes
    ApplyRelocations --> Symbols
    ApplyRelocations --> SectionTypes
```

Sources: [src/analysis/tracker.rs:1-35](), [src/analysis/tracker.rs:104-127]()

## 2. Relocation Types

The system defines several relocation types specific to PowerPC architecture, each handling different addressing modes:

```mermaid
classDiagram
    class "Relocation" {
        <<enum>>
        +Ha(RelocationTarget)
        +Hi(RelocationTarget)
        +Lo(RelocationTarget)
        +Sda21(RelocationTarget)
        +Rel14(RelocationTarget)
        +Rel24(RelocationTarget)
        +Absolute(RelocationTarget)
        +kind_and_address() Option~(ObjRelocKind, SectionAddress)~
    }
    
    class "RelocationTarget" {
        <<enum>>
        +Address(SectionAddress)
        +External
    }
    
    class "ObjRelocKind" {
        <<enum>>
        +Absolute
        +PpcAddr16Hi
        +PpcAddr16Ha
        +PpcAddr16Lo
        +PpcRel24
        +PpcRel14
        +PpcEmbSda21
        +to_elf() (u64, u32)
    }
    
    Relocation --> "1" RelocationTarget : contains
    Relocation ..> ObjRelocKind : converts to
```

### 2.1 PowerPC Addressing Mode Patterns

| Relocation Type | Description | Common Instruction Pattern |
|-----------------|-------------|----------------------------|
| **Ha/Hi/Lo** | Used for 32-bit addressing via 16-bit halves | `lis r3, symbol@ha` <br> `addi r3, r3, symbol@l` |
| **Sda21** | Small data area addressing for r2/r13 | `lwz r3, symbol@sda21(r2)` |
| **Rel24** | 24-bit relative branch | `b function` |
| **Rel14** | 14-bit relative branch | `bc 4, cr1+eq, label` |
| **Absolute** | Direct 32-bit reference | Data section pointers |

Sources: [src/analysis/tracker.rs:26-36](), [src/obj/relocations.rs:14-23]()

## 3. The Tracker Class

The `Tracker` class is the central component of the relocation tracking system:

```mermaid
classDiagram
    class "Tracker" {
        -processed_functions: BTreeSet~SectionAddress~
        -sda2_base: Option~u32~
        -sda_base: Option~u32~
        +relocations: BTreeMap~SectionAddress, Relocation~
        -data_types: BTreeMap~SectionAddress, DataKind~
        -stack_address: Option~u32~
        -stack_end: Option~u32~
        -db_stack_addr: Option~u32~
        -arena_lo: Option~u32~
        -arena_hi: Option~u32~
        +known_relocations: BTreeSet~SectionAddress~
        -stores_to: BTreeSet~SectionAddress~
        -sda_to: BTreeSet~SectionAddress~
        -hal_to: BTreeSet~SectionAddress~
        +new(obj: &ObjInfo) Tracker
        +process(obj: &ObjInfo) Result~()~
        +process_function(obj: &ObjInfo, symbol: &ObjSymbol) Result~()~
        +apply(obj: &mut ObjInfo, replace: bool) Result~()~
    }
    
    class "DataKind" {
        <<enum>>
        Unknown
        Word
        Half
        Byte
        Float
        Double
    }
    
    Tracker --> "0..*" DataKind : tracks
```

Sources: [src/analysis/tracker.rs:67-83](), [src/analysis/tracker.rs:85-101]()

## 4. Relocation Detection Process

### 4.1 Initialization and Processing Flow

The relocation tracking process follows these main steps:

1. The `Tracker` is initialized with an `ObjInfo` object
2. The `process` method is called, which:
   - Processes code sections by analyzing functions
   - Processes data sections to find absolute relocations
   - Validates detected relocations
3. The `apply` method adds the detected relocations to the object file

```mermaid
sequenceDiagram
    participant Analyzer as "Analyzer"
    participant Tracker as "Tracker"
    participant Executor as "Executor"
    participant VM as "VM"
    participant ObjInfo as "ObjInfo"
    
    Analyzer->>Tracker: new(obj)
    Analyzer->>Tracker: process(obj)
    
    Tracker->>Tracker: process_code(obj)
    loop For each function
        Tracker->>Tracker: process_function(obj, symbol)
        Tracker->>Executor: new(obj)
        Tracker->>Executor: push(address, vm)
        loop Until no more instructions
            Executor->>VM: step()
            VM-->>Executor: result
            Executor->>Tracker: instruction_callback(data)
            Tracker->>Tracker: track relocations and types
        end
    end
    
    Tracker->>Tracker: process_data(obj, sections)
    Tracker->>Tracker: check_extab_relocations(obj)
    Tracker->>Tracker: reject_invalid_relocations(obj)
    
    Analyzer->>Tracker: apply(obj, replace)
    Tracker->>ObjInfo: update with relocations
```

Sources: [src/analysis/tracker.rs:113-127](), [src/analysis/tracker.rs:208-227]()

### 4.2 Function Analysis

For each function, the system runs an instruction-level analysis to detect different types of relocations:

1. The function is simulated using the virtual machine (VM)
2. Each instruction is analyzed for potential memory references
3. Different instruction patterns trigger different relocation types
4. Branches and jump tables are analyzed for code references

```mermaid
flowchart TD
    StartAnalysis["Start Function Analysis"] --> CreateExecutor["Create Executor"]
    CreateExecutor --> InitVM["Initialize VM"]
    InitVM --> RunExecutor["Run Executor"]
    
    RunExecutor --> |"For each instruction"| AnalyzeInstruction["Analyze Instruction"]
    
    AnalyzeInstruction --> CheckAddi["Check for addi pattern"]
    AnalyzeInstruction --> CheckOri["Check for ori pattern"]
    AnalyzeInstruction --> CheckLoadStore["Check for load/store"]
    AnalyzeInstruction --> CheckBranch["Check for branches"]
    AnalyzeInstruction --> CheckJumpTable["Check for jump tables"]
    
    CheckAddi --> |"If SDA pattern"| TrackSda21["Track Sda21 relocation"]
    CheckAddi --> |"If Hi/Lo pattern"| TrackHaLo["Track Ha/Lo relocations"]
    
    CheckOri --> |"If Hi/Lo pattern"| TrackHiLo["Track Hi/Lo relocations"]
    
    CheckLoadStore --> |"If SDA pattern"| TrackSdaLoad["Track Sda21 relocation"]
    CheckLoadStore --> |"If Hi/Lo pattern"| TrackHaLoLoad["Track Ha/Lo relocations"]
    
    CheckBranch --> |"Direct branch"| TrackRel24["Track Rel24 relocation"]
    CheckBranch --> |"Conditional branch"| TrackRel14["Track Rel14 relocation"]
    
    CheckJumpTable --> AnalyzeTable["Analyze jump table entries"]
    
    TrackSda21 & TrackHaLo & TrackHiLo & TrackSdaLoad & TrackHaLoLoad & TrackRel24 & TrackRel14 & AnalyzeTable --> UpdateRelocations["Update relocations map"]
```

Sources: [src/analysis/tracker.rs:505-548](), [src/analysis/tracker.rs:263-503]()

### 4.3 Data Section Analysis

For data sections, the system scans for potential absolute relocations:

1. Each 4-byte aligned word is checked
2. If the value could be a valid address pointing to a section, it's recorded as an absolute relocation

Sources: [src/analysis/tracker.rs:550-566]()

### 4.4 Special Case Handling

The system includes special handling for various cases:

1. **Exception Tables**: Validates relocations in exception handling tables by decoding the table data
2. **Invalid Relocations**: Rejects relocations that point to unaligned addresses
3. **Special Symbols**: Handles well-known symbols like stack pointers and small data area bases

Sources: [src/analysis/tracker.rs:131-206](), [src/analysis/tracker.rs:624-661]()

## 5. Data Type Inference

The relocation tracker also infers data types based on the load/store instructions that access memory:

| Instruction Type | Inferred Data Type |
|------------------|-------------------|
| `lbz`, `stb`     | Byte              |
| `lhz`, `sth`     | Half (16-bit)     |
| `lwz`, `stw`     | Word (32-bit)     |
| `lfs`, `stfs`    | Float             |
| `lfd`, `stfd`    | Double            |

This information is used to:
1. Apply appropriate alignment to symbols
2. Set the data type for symbols when generating assembly

Sources: [src/analysis/tracker.rs:55-65](), [src/analysis/tracker.rs:825-877]()

## 6. Section Type Classification

The relocation tracking system helps classify sections based on how they're accessed:

```mermaid
flowchart TD
    StartClassification["Start Section Classification"]
    
    StartClassification --> CheckSDA["Check if accessed via SDA"]
    CheckSDA -->|"Yes"| CheckStores["Check if has stores"]
    CheckSDA -->|"No"| CheckHAL["Check if accessed via Hi/Lo"]
    
    CheckStores -->|"Yes, and BSS"| SBSSSection["sbss section"]
    CheckStores -->|"Yes, not BSS"| SDataSection["sdata section"]
    CheckStores -->|"No, and BSS"| SBSS2Section["sbss2 section"]
    CheckStores -->|"No, not BSS"| SData2Section["sdata2 section (read-only)"]
    
    CheckHAL -->|"Yes, is BSS"| BSSSection["bss section"]
    CheckHAL -->|"Yes, has stores"| DataSection["data section"]
    CheckHAL -->|"Yes, no stores"| RodataSection["rodata section (read-only)"]
    CheckHAL -->|"No"| UnknownSection["unknown section"]
```

This classification is based on:
- Whether the section is accessed via SDA registers (r2/r13)
- Whether the section is accessed via Hi/Lo address patterns
- Whether the section has store operations (write access)
- Whether the section is BSS (uninitialized data)

Sources: [src/analysis/tracker.rs:662-708]()

## 7. Integration with Analysis Pipeline

The relocation tracking system is a core component of the binary analysis framework:

```mermaid
flowchart TD
    subgraph "Binary Analysis"
        ControlFlow["Control Flow Analysis"]
        RelocationTracking["Relocation Tracking"]
        FunctionSlices["Function Slicing"]
    end
    
    ObjInfo["ObjInfo"] --> RelocationTracking
    ObjInfo --> ControlFlow
    ObjInfo --> FunctionSlices
    
    RelocationTracking <--> ControlFlow
    RelocationTracking <--> FunctionSlices
    ControlFlow <--> FunctionSlices
    
    RelocationTracking --> UpdatedObjInfo["Updated ObjInfo"]
```

The relocation tracker:
1. Is initialized and run as part of the binary analysis process
2. Shares information with control flow analysis for branch targets
3. Works with function slicing to identify function boundaries
4. Contributes relocations and data type information to the updated ObjInfo

Sources: [src/analysis/tracker.rs:113-127](), [src/analysis/slices.rs:217-423]()

## 8. Practical Applications

The relocation tracking system enables several important capabilities in the toolkit:

1. **Split Object Generation**: Creates proper relocations for split objects
2. **Assembly Generation**: Generates accurate assembly with symbolic references
3. **Symbol Inference**: Creates meaningful symbols for addresses
4. **Section Inference**: Helps determine the correct section type for data
5. **Data Type Annotation**: Provides type information for improved readability

By tracking relocations accurately, the system helps ensure that decompiled code maintains the same memory access patterns as the original binary, which is crucial for producing accurate, recompilable decompilations.

Sources: [src/analysis/tracker.rs:662-822]()

---

# Page: Debug Information

# Debug Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/dwarf.rs](src/cmd/dwarf.rs)
- [src/util/dwarf.rs](src/util/dwarf.rs)
- [src/util/reader.rs](src/util/reader.rs)

</details>



This document details the Debug Information processing capabilities in decomp-toolkit, which handles DWARF 1.1 debug information present in GameCube/Wii compiled objects. The system focuses on parsing, analyzing, and displaying debug information to support the decompilation process.

## Overview of Debug Information Support

The Debug Information system in decomp-toolkit provides tools for extracting and interpreting DWARF 1.1 debugging data, which contains valuable information about variable types, function parameters, structures, and source code mappings. This information is critical for understanding the original source code structure during decompilation.

```mermaid
flowchart TD
    subgraph "Debug Information System"
        DWARF["DWARF Information"] --> Parser["DWARF Parser"]
        Parser --> DataModel["Debug Data Model"]
        DataModel --> Analysis["Type Analysis"]
        DataModel --> Output["Debug Output"]
    end

    subgraph "Command Line Interface"
        DWARFCommands["DWARF Commands"] --> Dump["dwarf dump"]
    end

    DWARFCommands --> Parser
    Output --> Dump
```

Sources: [src/cmd/dwarf.rs:1-67](), [src/util/dwarf.rs:1-60]()

## DWARF Data Model

The DWARF data model represents debugging information through a series of tags, attributes, and hierarchical relationships. The toolkit implements a comprehensive model of DWARF 1.1 specific to the format used in GameCube/Wii development.

### Tags and Attributes

Tags represent program entities like variables, types, and functions, while attributes provide information about these entities.

```mermaid
classDiagram
    class Tag {
        +key: u32
        +kind: TagKind
        +is_erased: bool
        +is_erased_root: bool
        +attributes: Vec<Attribute>
    }
    class Attribute {
        +kind: AttributeKind
        +value: AttributeValue
    }
    class AttributeValue {
        +Address(u32)
        +Reference(u32)
        +Data2(u16)
        +Data4(u32)
        +Data8(u64)
        +Block(Vec<u8>)
        +String(String)
    }
    class TagKind {
        +ArrayType
        +ClassType
        +CompileUnit
        +EnumerationType
        +Subroutine
        +Many more...
    }
    class AttributeKind {
        +Name
        +Location
        +HighPc
        +LowPc
        +Many more...
    }
    
    Tag "1" --> "*" Attribute
    Attribute --> "1" AttributeKind
    Attribute --> "1" AttributeValue
    Tag --> "1" TagKind
```

Sources: [src/util/dwarf.rs:18-336](), [src/util/dwarf.rs:338-372]()

### Type System

The debug information includes a rich type system that can represent fundamental types, pointers, arrays, structures, unions, enumerations, and function types.

```mermaid
classDiagram
    class Type {
        +kind: TypeKind
        +modifiers: Vec<Modifier>
        +size(): u32
    }
    class TypeKind {
        +Fundamental(FundType)
        +UserDefined(u32)
    }
    class FundType {
        +Char
        +Integer
        +Float
        +Many more...
    }
    class Modifier {
        +PointerTo
        +ReferenceTo
        +Const
        +Volatile
    }
    class UserDefinedType {
        +Array(ArrayType)
        +Structure(StructureType)
        +Enumeration(EnumerationType)
        +Union(UnionType)
        +Subroutine(SubroutineType)
        +PtrToMember(PtrToMemberType)
    }
    
    Type --> "1" TypeKind
    Type --> "*" Modifier
    TypeKind --> "0..1" FundType
    TypeKind --> "0..1" UserDefinedType
```

Sources: [src/util/dwarf.rs:58-88](), [src/util/dwarf.rs:164-178](), [src/util/dwarf.rs:820-988]()

## Debug Information Processing

The debug information processing pipeline extracts DWARF data from object files, parses it, and constructs a hierarchical representation that can be analyzed and displayed.

### Processing Pipeline

```mermaid
flowchart TD
    InputFile["Input File (.o/.a)"] --> ReadSection["Read .debug Section"]
    ReadSection --> ApplyRelocations["Apply Relocations"]
    ApplyRelocations --> ParseDWARF["Parse DWARF Data"]
    ParseDWARF --> BuildTags["Build Tag Hierarchy"]
    BuildTags --> ProcessTypes["Process Types"]
    ProcessTypes --> GenerateOutput["Generate Output"]
    
    subgraph "Key Functions"
        read_debug_section["read_debug_section()"]
        read_tags["read_tags()"]
        process_compile_unit["process_compile_unit()"]
        process_cu_tag["process_cu_tag()"]
        tag_type_string["tag_type_string()"]
    end
    
    ReadSection --> read_debug_section
    ParseDWARF --> read_tags
    BuildTags --> process_compile_unit
    ProcessTypes --> process_cu_tag
    GenerateOutput --> tag_type_string
```

Sources: [src/cmd/dwarf.rs:139-321](), [src/util/dwarf.rs:481-502](), [src/util/dwarf.rs:534-623]()

### Tag Hierarchy

DWARF debug information is organized in a hierarchical structure, with compile units containing types, variables, and functions.

```mermaid
flowchart TD
    CompileUnit["CompileUnit Tag"] --> Types["Type Tags"]
    CompileUnit --> Variables["Variable Tags"]
    CompileUnit --> Functions["Function Tags"]
    
    Types --> Structures["Structure/Class Types"]
    Types --> Enums["Enumeration Types"]
    Types --> Arrays["Array Types"]
    Types --> Typedefs["Typedef Tags"]
    
    Functions --> Parameters["Parameter Tags"]
    Functions --> LocalVars["Local Variable Tags"]
    Functions --> Blocks["Lexical Block Tags"]
```

Sources: [src/cmd/dwarf.rs:196-306](), [src/util/dwarf.rs:440-477]()

## Type Representation and Analysis

The system includes robust capabilities for representing and analyzing complex types from DWARF data.

### Type String Generation

One of the key features is converting DWARF type information into human-readable C/C++-like type strings.

```mermaid
flowchart TD
    Type["Type"] --> ApplyModifiers["Apply Modifiers"]
    Type --> TypeKindAnalysis["Analyze Type Kind"]
    
    TypeKindAnalysis --> Fundamental["Fundamental Type"]
    TypeKindAnalysis --> UserDefined["User-Defined Type"]
    
    UserDefined --> Array["Array Type"]
    UserDefined --> Structure["Structure Type"]
    UserDefined --> Enumeration["Enumeration Type"]
    UserDefined --> Union["Union Type"]
    UserDefined --> Subroutine["Subroutine Type"]
    
    Fundamental --> FundString["Generate Fundamental Type String"]
    Array --> ArrayString["Generate Array Type String"]
    Structure --> StructString["Generate Structure Type String"]
    Enumeration --> EnumString["Generate Enumeration Type String"]
    Union --> UnionString["Generate Union Type String"]
    Subroutine --> SubroutineString["Generate Subroutine Type String"]
    
    FundString --> Result["Result Type String"]
    ArrayString --> Result
    StructString --> Result
    EnumString --> Result
    UnionString --> Result
    SubroutineString --> Result
    
    ApplyModifiers --> Result
```

Sources: [src/util/dwarf.rs:992-1087](), [src/util/dwarf.rs:1112-1241]()

### Structure and Union Analysis

The system includes specialized analysis for complex types like structures and unions, including detection of anonymous unions and nested structures.

| Feature | Description |
|---------|-------------|
| Anonymous Union Detection | Identifies anonymous unions within structures by analyzing member offsets |
| Bit Field Support | Handles structure members with bit field specifications |
| Visibility Analysis | Tracks and applies C++ visibility (public, protected, private) |
| Member Grouping | Groups related members for better output organization |

Sources: [src/util/dwarf.rs:1519-1591](), [src/util/dwarf.rs:1627-1748]()

## Command Line Interface

The Debug Information system is accessible through the command-line interface, primarily via the `dwarf dump` command.

### The `dwarf dump` Command

```
decomp-toolkit dwarf dump [options] <input-file>
```

Options:
- `-o <output>` - Output file or directory
- `--no-color` - Disable color output
- `--include-erased` - Attempt to reconstruct erased tags

This command dumps the DWARF debug information from an object file or archive into a human-readable format, applying syntax highlighting for better readability (when color is enabled).

Sources: [src/cmd/dwarf.rs:30-62](), [src/cmd/dwarf.rs:70-137]()

### Output Format Example

The output includes information about compile units, types, variables, and functions in a structured format:

```
/*
    Compile unit: example.c
    Producer: MetroWerks CodeWarrior C/C++ v3.0
    Compile directory: C:\Project
    Language: C
    Code range: 0x80003100 -> 0x80003200
*/

struct Example {
    // total size: 0x10
    int field1; // offset 0x0, size 0x4
    float field2; // offset 0x4, size 0x4
    union { // inferred
        int unionField1; // offset 0x8, size 0x4
        float unionField2; // offset 0x8, size 0x4
    };
    char* name; // offset 0xC, size 0x4
};
```

Sources: [src/cmd/dwarf.rs:196-305]()

## Integration with Decompilation Process

Debug information provides valuable insights that enhance the decompilation process.

### Benefits for Decompilation

1. **Type Recovery** - Accurate type information assists in reconstructing variable, parameter, and return types
2. **Structure Layout** - Precise structure definitions with field offsets and sizes
3. **Function Signatures** - Complete function prototypes with parameter names and types
4. **Source Mapping** - Links between compiled code and original source files

### Limitations and Challenges

1. **Erased Information** - Debug information may be partially removed during linking
2. **DWARF Version** - Limited to DWARF 1.1 format used in GameCube/Wii development
3. **Optimization Effects** - Compiler optimizations can affect the accuracy of debug information

Sources: [src/cmd/dwarf.rs:58-62](), [src/util/dwarf.rs:357-361]()

## Technical Implementation Details

### Endianness Handling

The system carefully handles endianness differences, as GameCube/Wii uses big-endian byte order while modern systems often use little-endian.

```mermaid
flowchart TD
    Reader["Binary Reader"] --> EndianDetect["Endianness Detection"]
    EndianDetect --> BigEndian["Big Endian (GameCube/Wii)"]
    EndianDetect --> LittleEndian["Little Endian"]
    
    BigEndian --> FromBEBytes["from_be_bytes()"]
    LittleEndian --> FromLEBytes["from_le_bytes()"]
    
    FromBEBytes --> ParsedValue["Parsed Value"]
    FromLEBytes --> ParsedValue
```

Sources: [src/util/reader.rs:1-21](), [src/util/reader.rs:68-98]()

### Relocation Processing

Debug information often contains relocations that must be applied to correctly resolve addresses and references.

```mermaid
flowchart TD
    DebugSection["Debug Section"] --> ExtractRelocations["Extract Relocations"]
    ExtractRelocations --> RelocLoop["Process Each Relocation"]
    RelocLoop --> GetSymbol["Get Target Symbol"]
    GetSymbol --> CalculateAddress["Calculate Target Address"]
    CalculateAddress --> ApplyRelocation["Apply to Debug Data"]
```

Sources: [src/cmd/dwarf.rs:151-165]()

## Conclusion

The Debug Information system in decomp-toolkit provides a robust framework for extracting, analyzing, and utilizing DWARF debug data to support the decompilation process. By providing accurate type information and structural details, it significantly enhances the quality and accuracy of the resulting decompiled code.

---

# Page: Assembly Generation

# Assembly Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/asm.rs](src/util/asm.rs)
- [src/util/comment.rs](src/util/comment.rs)

</details>



The Assembly Generation system in decomp-toolkit converts binary object data into readable, annotated assembly code. This process is a critical component of the decompilation pipeline, allowing researchers to study the disassembled code and facilitate the matching process in decompilation projects.

This document focuses specifically on the conversion of processed object files to assembly language, not the binary analysis that precedes it (covered in [Binary Analysis](#6)) or object splitting (covered in [DOL Splitting](#3.1)).

## Assembly Generation Overview

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> WriteAsm["write_asm()"]
    WriteAsm --> HeaderGen["Generate Headers"]
    WriteAsm --> SymbolSetup["Setup Symbol Entries"]
    WriteAsm --> LabelGen["Generate Jump Labels"]
    
    HeaderGen --> MakeMacros["Include macros.inc"]
    HeaderGen --> SetFileName["Set Source File Name"]
    
    SymbolSetup --> ProcessSymbols["Process Symbol Information"]
    SymbolSetup --> BuildEntries["Build Symbol Start/End Entries"]
    SymbolSetup --> ProcessCommon["Process Common Symbols"]
    
    LabelGen --> ScanBranches["Scan Branch Instructions"]
    LabelGen --> CreateLabels["Create Local Labels"]
    LabelGen --> ProcessJumpTables["Process Jump Tables"]
    
    WriteAsm --> WriteSections["Write Sections"]
    
    WriteSections --> WriteCode["write_code_chunk()"]
    WriteSections --> WriteData["write_data_chunk()"]
    WriteSections --> WriteBSS["write_bss()"]
    
    WriteCode --> WriteIns["write_ins()"]
    WriteIns --> ProcessReloc["Process Relocations"]
    
    WriteData --> WriteStrings["Write Strings"]
    WriteData --> WriteTables["Write Data Tables"]
    WriteData --> WriteNumbers["Write Numeric Values"]
```

Sources: [src/util/asm.rs:32-236]()

## Main Entry Point and Process Flow

The assembly generation process starts with the `write_asm` function, which takes an `ObjInfo` structure (the toolkit's internal representation of object files) and produces assembly code.

The main steps in this process are:

1. Write assembly file header (including macro inclusion)
2. Process and organize symbols
3. Generate local labels for branch targets
4. Iterate through sections and write them in the appropriate format
5. Handle different section types (code, data, BSS) with specialized writers

### Flow Control

The assembly writer traverses the object file section by section, addressing each section's content appropriately based on its type. For each section, it:

1. Writes a section header with directives
2. Determines how to process the content based on section type
3. Writes symbols at their appropriate locations
4. Handles relocations as needed

Sources: [src/util/asm.rs:32-236]()

## Assembly Representation Components

### Symbol Entry Management

Before writing any assembly code, the system organizes symbols into a structured format for easier processing:

```mermaid
flowchart TD
    Symbols["Object Symbols"] --> Entries["Section Entries Map"]
    Entries --> StartEntries["Symbol Start Entries"]
    Entries --> EndEntries["Symbol End Entries"]
    Entries --> LabelEntries["Label Entries"]
    
    Relocations["Section Relocations"] --> RelocMap["Relocation Map"]
    
    Code["Code Sections"] --> BranchScan["Branch Scan"]
    BranchScan --> LocalLabels["Local Labels"]
    LocalLabels --> BranchTargets["Branch Targets"]
    
    JumpTables["Jump Tables"] --> TableLabels["Table Labels"]
    
    StartEntries & EndEntries & LabelEntries & BranchTargets & TableLabels --> AssemblyOutput["Assembly Output"]
```

Sources: [src/util/asm.rs:46-163]()

The system uses three types of symbol entries:
- **Start entries**: Mark the beginning of a symbol
- **End entries**: Mark the end of a symbol (for symbols with known size)
- **Label entries**: Mark branch targets and other reference points

### Section Header Generation

Each section in the assembly output begins with an appropriate section directive based on its type and attributes:

| Section Type | Assembly Directive Example | Attributes |
|--------------|----------------------------|------------|
| .text        | `.section .text, "ax"`     | Executable code |
| .data        | `.section .data, "wa"`     | Writable data |
| .rodata      | `.section .rodata, "a"`    | Read-only data |
| .bss         | `.section .bss, "wa", @nobits` | Uninitialized data |

The system also handles alignment requirements and adds virtual address information as comments.

Sources: [src/util/asm.rs:938-1002]()

### Code Generation

For code sections, the assembly generator:

1. Processes each instruction in the section
2. Converts raw instruction bytes to readable PowerPC assembly
3. Handles relocations within instructions
4. Generates comments showing address information
5. Uses simplified mnemonics for better readability

The output preserves the original binary instruction in a comment, followed by its disassembled representation:

```
/* 80003100 00000100  38 60 00 00 */	li r3, 0
```

Sources: [src/util/asm.rs:238-342]()

### Data Section Handling

Data sections require special handling based on the data type:

| Data Type | Handling Method |
|-----------|----------------|
| Strings | Escaped as `.string` or `.ascii` |
| Shift-JIS strings | Displayed as comments + byte array |
| UTF-16 strings | Escaped as `.string16` |
| Integers/Floats | Displayed in appropriate size (`.4byte`, `.float`, etc.) |
| Arrays | Written in chunks with appropriate directives |

Sources: [src/util/asm.rs:647-842]()

### Relocation Processing

Relocations (references to symbols) are carefully handled to ensure proper assembly and linking:

```mermaid
flowchart TD
    Relocation["Relocation"] --> RelType{Relocation Type}
    
    RelType -->|"PpcRel24/PpcRel14"| BranchRel["Branch Relocation"]
    BranchRel --> WriteBranch["Write Branch Instruction"]
    
    RelType -->|"Absolute"| AbsRel["Absolute Relocation"]
    AbsRel --> WriteAbs["Write .4byte Symbol"]
    
    RelType -->|"PpcAddr16Hi"| HiRel["High Relocation"]
    HiRel --> WriteHi["Write Symbol@h"]
    
    RelType -->|"PpcAddr16Ha"| HaRel["Adjusted High Relocation"]
    HaRel --> WriteHa["Write Symbol@ha"]
    
    RelType -->|"PpcAddr16Lo"| LoRel["Low Relocation"]
    LoRel --> WriteLo["Write Symbol@l"]
    
    RelType -->|"PpcEmbSda21"| SdaRel["Small Data Area Relocation"]
    SdaRel --> WriteSda["Write Symbol@sda21"]
```

Sources: [src/util/asm.rs:344-365](), [src/util/asm.rs:843-886]()

### Symbol Formatting and Output

Symbols are written with appropriate directives based on their type and visibility:

| Symbol Type | Directive Example |
|-------------|------------------|
| Function    | `.fn symbol_name, global` |
| Object      | `.obj symbol_name, global` |
| Local Label | `.L_80003100:` |
| End Symbol  | `.endfn symbol_name` |

Sources: [src/util/asm.rs:367-456]()

## Special Features

### Exception Table Handling

For sections containing exception information (extab), the assembly generator:

1. Decodes the exception table entry
2. Adds a detailed comment showing the exception information
3. Includes function names referenced in the exception table

This makes the otherwise opaque exception handling data more understandable.

Sources: [src/util/asm.rs:440-468]()

### String Encoding Support

The system supports multiple string encodings:

1. **ASCII/UTF-8 Strings**: Handled with `.string` or `.ascii` directives
2. **Shift-JIS Strings**: Shown as comments with the decoded text, plus raw byte array
3. **UTF-16 Strings**: Handled with `.string16` directive
4. **String Tables**: Collections of strings processed individually

Sources: [src/util/asm.rs:646-782]()

### MetroWerks Comment Section

The toolkit also handles MetroWerks comment sections, which contain compiler-specific information:

```mermaid
flowchart TD
    CommentSection["MW Comment Section"] --> Version["Compiler Version"]
    CommentSection --> Settings["Compiler Settings"]
    
    Settings --> FloatMode["Float Mode (Soft/Hard)"]
    Settings --> Processor["Target Processor"]
    Settings --> PoolData["Data Pooling"]
    Settings --> Flags["Compatibility Flags"]
    
    CommentSection --> SymbolComments["Symbol Comments"]
    SymbolComments --> Alignment["Symbol Alignment"]
    SymbolComments --> Visibility["Symbol Visibility"]
    
    CommentSection --> AssemblyOutput["Assembly Output"]
```

Sources: [src/util/comment.rs:15-289]()

## Complete Assembly Generation Pipeline

The following diagram illustrates the complete assembly generation process:

```mermaid
flowchart TD
    ObjInfo["ObjInfo Structure"] --> Preprocess["Preprocess Object Data"]
    Preprocess --> AnalyzeSymbols["Analyze Symbols"]
    Preprocess --> AnalyzeRelocations["Analyze Relocations"]
    Preprocess --> GenerateLabels["Generate Local Labels"]
    
    AnalyzeSymbols & AnalyzeRelocations & GenerateLabels --> Process["Process Sections"]
    
    Process --> ProcessText["Process .text Sections"]
    Process --> ProcessData["Process .data/.rodata Sections"]
    Process --> ProcessBSS["Process .bss Sections"]
    
    ProcessText --> DisassembleCode["Disassemble Code"]
    DisassembleCode --> WriteCode["Write Assembly Code"]
    
    ProcessData --> AnalyzeDataType["Analyze Data Type"]
    AnalyzeDataType --> |"String"| WriteString["Write String Directive"]
    AnalyzeDataType --> |"Numeric"| WriteNumeric["Write Numeric Directive"]
    AnalyzeDataType --> |"Other"| WriteBytes["Write Byte Directive"]
    
    ProcessBSS --> WriteBSS["Write .skip Directive"]
    
    WriteCode & WriteString & WriteNumeric & WriteBytes & WriteBSS --> AssemblyOutput["Assembly Output"]
```

Sources: [src/util/asm.rs:32-236](), [src/util/asm.rs:469-580](), [src/util/asm.rs:734-842](), [src/util/asm.rs:887-929]()

## Generated Assembly Format

The assembly code generated by decomp-toolkit follows GNU assembler syntax with GameCube/Wii-specific extensions. The output includes:

1. Macro inclusion for platform-specific operations
2. Proper section directives with attributes
3. Symbol visibility information
4. Detailed address comments
5. Demangled C++ names as comments
6. Decoded exception table information
7. Annotations for binary data types

This produces assembly code that can be:
- Read and analyzed by developers
- Reassembled to match the original binary
- Used in the decompilation process to verify matching

Sources: [src/util/asm.rs:32-45](), [src/util/asm.rs:367-429]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/config.rs](src/util/config.rs)
- [src/util/map.rs](src/util/map.rs)

</details>



The Configuration System in decomp-toolkit provides mechanisms for managing project configuration, symbols, object splits, and linker map information. This system enables users to define how objects are processed, split, and organized, which is central to the decompilation process. The system reads and writes configuration files that define symbols, splits, and other properties needed for accurate binary analysis and object processing.

## Overview

The Configuration System consists of three main components:

1. **Symbol Configuration** - Defines symbols, their addresses, types, and other attributes
2. **Split Configuration** - Controls how objects are divided into compilable units
3. **Map Processing** - Extracts information from linker map files to reconstruct object structures

```mermaid
flowchart TD
    subgraph "Configuration Files"
        SymbolsFile["Symbols File (symbols.txt)"]
        SplitsFile["Splits File (splits.txt)"]
        MapFile["Map File (.map)"]
    end

    subgraph "Object Data Model"
        ObjInfo["ObjInfo"]
        ObjSections["Sections"]
        ObjSymbols["Symbols"]
        ObjUnits["Units"]
        ObjSplits["Splits"]
    end

    SymbolsFile --> |"apply_symbols_file()"| ObjSymbols
    SplitsFile --> |"apply_splits_file()"| ObjSplits
    SplitsFile --> |"apply_splits_file()"| ObjSections
    SplitsFile --> |"apply_splits_file()"| ObjUnits
    MapFile --> |"apply_map_file()"| ObjInfo

    ObjSections --> ObjInfo
    ObjSymbols --> ObjInfo  
    ObjUnits --> ObjInfo
    ObjSplits --> ObjSections
```

*Configuration System Overview*

Sources: [src/util/config.rs:48-68](), [src/util/config.rs:629-638](), [src/util/map.rs:720-726]()

## Symbol Configuration

The symbol configuration system defines symbols in object files using a text-based format. Symbols represent functions, variables, and other identifiable elements in the binary.

### Symbol File Format

Symbol files use the following format:
```
symbol_name = [section:]address; // attributes
```

Where:
- `symbol_name` - Name of the symbol
- `section` - Optional section name (e.g., ".text", ".data")
- `address` - Memory address in hexadecimal
- `attributes` - Optional attributes defining the symbol's properties

Example attributes include:
- `type:function|object|label` - Symbol type
- `size:0xN` - Symbol size
- `scope:global|local|weak` - Symbol scope
- `align:N` - Alignment requirement
- `data:byte|float|double|string` - Data type
- `hash:0xN` - Symbol name hash
- `dhash:0xN` - Demangled name hash
- `hidden` - Hidden symbol
- `force_active` - Force symbol to be exported
- `noreloc` - No relocations for this symbol
- `stripped` - Symbol is stripped
- `noexport` - Do not export symbol

### Symbol Processing

```mermaid
flowchart TD
    SymbolsFile["Symbols File"] --> ReadFile["Read File"]
    ReadFile --> ParseLines["Parse Lines"]
    ParseLines --> |"For each line"| ParseSymbol["parse_symbol_line()"]
    
    ParseSymbol --> SymbolRegex["Match Symbol Regex"]
    SymbolRegex --> ExtractFields["Extract Name/Section/Address"]
    ExtractFields --> ProcessAttrs["Process Attributes"]
    
    ProcessAttrs --> CreateSymbol["Create ObjSymbol"]
    CreateSymbol --> AddToObj["Add to ObjInfo"]
    
    subgraph "Symbol Attributes"
        TypeAttr["type: function/object/label"]
        SizeAttr["size: byte count"]
        ScopeAttr["scope: global/local/weak"]
        AlignAttr["align: alignment value"]
        DataAttr["data: byte/float/etc."]
        FlagsAttr["Flags: hidden/noreloc/etc."]
    end
    
    ProcessAttrs --> TypeAttr & SizeAttr & ScopeAttr & AlignAttr & DataAttr & FlagsAttr
```

*Symbol File Processing*

Sources: [src/util/config.rs:48-68](), [src/util/config.rs:70-177]()

### Example Symbol File

```
main = .text:0x80003100; // type:function size:0x120 scope:global
str_hello = .rodata:0x80380500; // type:object size:0x10 data:string
gTimer = .data:0x803F1ABC; // type:object size:0x4 data:int
```

## Split Configuration

The split configuration system defines how object files are split into compilable units. This is essential for breaking down larger executables into manageable components.

### Split File Format

Split files consist of two main sections:

1. **Sections** - Defines the sections in the object file
2. **Units** - Defines compilation units and their section ranges

The format is as follows:

```
Sections:
    section_name type:section_type [align:N]

unit_name: [comment:N] [order:N]
    section_name start:0xADDR end:0xADDR [align:N] [common] [rename:new_name] [skip]
```

Where:
- `section_name` - Name of the section (e.g., ".text", ".data")
- `section_type` - Type of section (code, data, rodata, bss)
- `unit_name` - Name of the compilation unit
- `start` - Start address of this unit's section range
- `end` - End address of this unit's section range
- `common` - Indicates a common BSS section
- `rename` - Rename the section in this unit
- `skip` - Skip including this section in the unit

### Split Processing

```mermaid
flowchart TD
    SplitsFile["Splits File"] --> ReadFile["Read File"]
    ReadFile --> ParseLines["Parse Lines"]
    ParseLines --> |"For each line"| ParseLine["parse_split_line()"]
    
    ParseLine --> DecideType{"Line Type?"}
    DecideType --> |"SectionsStart"| SectionState["Enter Sections State"]
    DecideType --> |"Unit"| UnitState["Enter Unit State"]
    DecideType --> |"UnitSection"| ProcessSplit["Process Split Entry"]
    DecideType --> |"Section"| ProcessSection["Process Section Entry"]
    
    SectionState --> ParseLines
    UnitState --> |"Add to ObjUnit"| ObjUnits["ObjUnits"]
    ProcessSection --> |"Update section definition"| ObjSections["ObjSections"]
    ProcessSplit --> |"Add split to section"| ObjSections
    
    ObjUnits --> ObjInfo["ObjInfo"]
    ObjSections --> ObjInfo
```

*Split File Processing*

Sources: [src/util/config.rs:629-638](), [src/util/config.rs:640-738]()

### Example Split File

```
Sections:
    .text type:code align:4
    .data type:data align:8
    .rodata type:rodata align:8
    .bss type:bss align:8

main:
    .text start:0x80003100 end:0x80005200 align:4
    .data start:0x80380000 end:0x80380200
    .rodata start:0x803C0000 end:0x803C0100
    .bss start:0x803F0000 end:0x803F1000

player:
    .text start:0x80005200 end:0x80007800
    .data start:0x80380200 end:0x80380800
    .rodata start:0x803C0100 end:0x803C0300
    .bss start:0x803F1000 end:0x803F2000 common
```

## Map File Processing

Map files generated by linkers contain valuable information about the structure of a binary. The map file processing system extracts this information to recreate sections, symbols, and splits.

### Map File Structure

Map files typically contain:

1. **Link Map** - Shows dependencies between symbols and object files
2. **Section Layout** - Describes symbols within each section
3. **Memory Map** - Shows memory layout of the overall binary
4. **Linker Generated Symbols** - Shows symbols created by the linker

### Map File Processing

```mermaid
stateDiagram-v2
    [*] --> None
    None --> LinkMap: Link map start
    None --> SectionLayout: Section layout start
    None --> MemoryMap: Memory map start
    None --> LinkerSymbols: Linker symbols start
    
    LinkMap --> LinkMap: Process entry
    LinkMap --> SectionLayout: Section layout start
    LinkMap --> MemoryMap: Memory map start
    LinkMap --> LinkerSymbols: Linker symbols start
    
    SectionLayout --> SectionLayout: Process symbol
    SectionLayout --> SectionLayout: Section layout start (new section)
    SectionLayout --> MemoryMap: Memory map start
    SectionLayout --> LinkerSymbols: Linker symbols start
    
    MemoryMap --> MemoryMap: Process entry
    MemoryMap --> LinkerSymbols: Linker symbols start
    
    LinkerSymbols --> LinkerSymbols: Process entry
    
    LinkMap --> [*]: End of file
    SectionLayout --> [*]: End of file
    MemoryMap --> [*]: End of file
    LinkerSymbols --> [*]: End of file
```

*Map File Processing State Machine*

Sources: [src/util/map.rs:180-290](), [src/util/map.rs:692-715]()

The map file processing system uses a state machine to parse different sections of the map file. It extracts information about:

1. Symbols and their attributes
2. Section information (address, size, file offset)
3. Unit information (which object files contribute to which sections)
4. Special handling for common BSS sections

## Special Features

### Common BSS Handling

The configuration system includes special handling for "common BSS" sections, which are affected by a known inflation bug in the Metrowerks compiler. When the `mw_comment_version` is less than 11, the system will automatically correct the size of common BSS symbols.

```mermaid
flowchart TD
    MapInfo["MapInfo"] --> CheckCommonBSS{"Common BSS<br>and MW < 11?"}
    CheckCommonBSS --> |"Yes"| CorrectInflation["Correct Common BSS<br>Inflation"]
    CheckCommonBSS --> |"No"| SkipCorrection["Skip Correction"]
    
    CorrectInflation --> UnusedSymbols["Correct Addresses<br>for Unused Symbols"]
    UnusedSymbols --> InflatedSymbols["Correct Sizes<br>for Inflated Symbols"]
    
    InflatedSymbols --> UpdatedMapInfo["Updated MapInfo"]
    SkipCorrection --> UpdatedMapInfo
```

*Common BSS Inflation Correction*

Sources: [src/util/map.rs:452-535]()

### Symbol Recognition

The configuration system includes utilities for recognizing special types of symbols:

- Auto-generated symbols (e.g., `lbl_`, `fn_`, `jumptable_`)
- Auto-generated labels (`lbl_`)
- Jump tables (`jumptable_`)
- Symbols that should be skipped during certain operations

Sources: [src/util/config.rs:179-201]()

### Section Address References

The system provides a `SectionAddressRef` structure for referring to addresses within sections. This is useful for configuration files that need to reference specific memory locations.

Sources: [src/util/config.rs:831-904]()

## Configuration Writing

The system provides functions to write configuration back to files:

- `write_symbols_file` - Writes symbols to a file
- `write_splits_file` - Writes splits to a file

These functions include a mechanism to only update files when the content has changed, avoiding unnecessary rewrites:

```mermaid
flowchart TD
    WriteRequest["Write Request"] --> FileExists{"File Exists?"}
    
    FileExists --> |"Yes"| CheckMtime{"Modified Time<br>Changed?"}
    FileExists --> |"No"| WriteDirectly["Write Directly"]
    
    CheckMtime --> |"Yes"| SkipWrite["Skip (Modified Externally)"]
    CheckMtime --> |"No"| GenerateContent["Generate Content"]
    
    GenerateContent --> HashCompare{"Hash Changed?"}
    HashCompare --> |"Yes"| WriteToFile["Write to File"]
    HashCompare --> |"No"| SkipNoChanges["Skip (No Changes)"]
```

*Configuration Writing Logic*

Sources: [src/util/config.rs:203-241](), [src/util/config.rs:242-249](), [src/util/config.rs:419-427]()

## Integration with Other Systems

The Configuration System integrates with other decomp-toolkit systems:

- **Object Processing** - Configuration is applied to `ObjInfo` instances
- **Binary Analysis** - Symbol information helps guide analysis
- **Object Splitting** - Split configuration controls the splitting process

The system is central to the toolkit's functionality, providing the bridge between user-defined configuration and the internal object representation used for decompilation tasks.

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/ar.rs](src/cmd/ar.rs)
- [src/cmd/map.rs](src/cmd/map.rs)
- [src/cmd/shasum.rs](src/cmd/shasum.rs)
- [src/cmd/vfs.rs](src/cmd/vfs.rs)
- [src/obj/sections.rs](src/obj/sections.rs)
- [src/util/file.rs](src/util/file.rs)
- [src/util/mod.rs](src/util/mod.rs)

</details>



This page details the various utility components and helper functions that provide foundational support for the core functionality of the decomp-toolkit. These components encapsulate common operations such as file handling, checksums, archive processing, and data transformation that are used throughout the system.

For information about specific file system operations, see the [Virtual File System](#10.1) page which covers the VFS in greater detail.

## Overview of Utility Components

The decomp-toolkit includes a comprehensive set of utility components that handle common operations needed across the codebase. These utilities are organized into logical modules in the `src/util/` directory.

```mermaid
flowchart TD
    subgraph "Utility Components"
        CoreUtils["Core Utilities"] 
        FileUtils["File Utilities"]
        Checksums["Checksum & Verification"]
        CompressionUtils["Compression Utilities"]
        ArchiveUtils["Archive Processing"]
        MapUtils["Map Processing"]
        PathUtils["Path Utilities"]
    end

    CLI["Command Line Interface"] --> Commands["Commands"]
    Commands --> VFSCommands["VFS Commands"]
    Commands --> ShasumCommands["Shasum Commands"]
    Commands --> ArCommands["AR Commands"]
    Commands --> MapCommands["Map Commands"]
    
    VFSCommands --> FileUtils
    VFSCommands --> CompressionUtils
    ShasumCommands --> Checksums
    ShasumCommands --> FileUtils
    ArCommands --> ArchiveUtils
    ArCommands --> FileUtils
    MapCommands --> MapUtils
    
    CoreUtils --> CommonFunctions["Common Functions\narray_ref, align_up, etc."]
    FileUtils --> FileIO["File I/O Operations"]
    FileUtils --> FileProcessing["File Processing"]
    Checksums --> SHA1["SHA1 Hashing"]
    CompressionUtils --> YAZ0["YAZ0 Decompression"]
    CompressionUtils --> YAY0["YAY0 Decompression"]
    ArchiveUtils --> ArCreate["AR Create"]
    ArchiveUtils --> ArExtract["AR Extract"]
    MapUtils --> MapEntries["Map Entries"]
    MapUtils --> MapSymbols["Map Symbols"]
    PathUtils --> PathProcessing["Path Processing"]

    ObjSections["Object Sections"] --> FileUtils
    BinaryAnalysis["Binary Analysis"] --> CoreUtils
```

Sources: [src/util/mod.rs:1-115](), [src/util/file.rs:1-218](), [src/cmd/shasum.rs:1-152](), [src/cmd/ar.rs:1-160](), [src/cmd/vfs.rs:1-291](), [src/cmd/map.rs:1-198]()

## Core Utility Functions

The core utility module provides fundamental functions and macros that are used throughout the toolkit. These include alignment utilities, array reference helpers, and compile-time assertions.

```mermaid
classDiagram
    class CoreUtilities {
        +align_up(value, align) : u32
        +array_ref(slice, offset, size) : &[T; size]
        +array_ref_mut(slice, offset, size) : &mut [T; size]
        +static_assert(condition)
    }
    
    class Traits {
        +IntoCow~'a, B~
        +ToCow~'a, B~
    }
    
    class DataStructures {
        +Bytes~'a~
        +Borrowed(&'a [u8])
        +Owned(Box~[u8]~)
        +into_owned() : Box~[u8]~
    }
    
    CoreUtilities --> Traits : uses
    CoreUtilities --> DataStructures : uses
```

The core utilities include:

| Utility | Description |
|---------|-------------|
| `align_up` | Aligns a value to the specified alignment |
| `array_ref!` | Creates a fixed-size array reference from a slice |
| `array_ref_mut!` | Creates a fixed-size mutable array reference from a slice |
| `static_assert!` | Compile-time assertion |
| `IntoCow`/`ToCow` | Traits for converting to `Cow` types |
| `Bytes` | Container for borrowed or owned byte arrays |

Sources: [src/util/mod.rs:32-114]()

## File Utilities

The file utilities provide comprehensive functions for file operations, including reading, writing, checking, and transforming files.

```mermaid
flowchart TD
    FileUtilities["File Utilities"]
    
    FileUtilities --> IOFunctions["I/O Functions"]
    FileUtilities --> StringFunctions["String Reading"]
    FileUtilities --> ResponseFiles["Response File Processing"]
    FileUtilities --> Compression["Compression Utilities"]
    FileUtilities --> Hashing["Hash Functions"]
    
    IOFunctions --> bufWriter["buf_writer()"]
    IOFunctions --> bufCopy["buf_copy()"]
    IOFunctions --> bufCopyWithHash["buf_copy_with_hash()"]
    IOFunctions --> touchFile["touch()"]
    
    StringFunctions --> readString["read_string()"]
    StringFunctions --> readCString["read_c_string()"]
    
    ResponseFiles --> processRsp["process_rsp()"]
    ResponseFiles --> FileIterator["FileIterator"]
    
    Compression --> decompressIfNeeded["decompress_if_needed()"]
    
    Hashing --> verifyHash["verify_hash()"]
    Hashing --> checkHashStr["check_hash_str()"]
    
    FileIterator --> VirtualFS["Virtual File System"]
```

Key file utility functions:

| Function | Description |
|----------|-------------|
| `buf_writer` | Creates a buffered writer for a file |
| `read_string` | Reads a string with known size at a specified offset |
| `read_c_string` | Reads a zero-terminated string at a specified offset |
| `process_rsp` | Processes response files (starting with '@') and glob patterns |
| `FileReadInfo` | Stores file metadata for change detection |
| `FileIterator` | Iterates over files with response file expansion |
| `touch` | Updates file timestamp or creates empty file |
| `decompress_if_needed` | Decompresses YAZ0/YAY0 compressed data if necessary |
| `verify_hash` | Verifies SHA1 hash against expected value |
| `buf_copy` | Copies from buffered reader to writer efficiently |
| `buf_copy_with_hash` | Copies with simultaneous hash calculation |

Sources: [src/util/file.rs:1-218]()

## Checksum and Verification

The toolkit includes utilities for calculating and verifying checksums, primarily using SHA-1 hashing.

```mermaid
flowchart TD
    Checksums["Checksum Utilities"]
    
    Checksums --> ShasumCommand["shasum Command"]
    Checksums --> VerifyHash["verify_hash()"]
    Checksums --> CheckHashStr["check_hash_str()"]
    Checksums --> FileSHA1["file_sha1()"]
    
    ShasumCommand --> Check["Check Mode"]
    ShasumCommand --> Hash["Hash Mode"]
    
    Check --> VerifyFiles["Verify File Checksums"]
    Hash --> GenerateHashesForFiles["Generate Hashes for Files"]
    
    FileSHA1 --> SHA1Lib["SHA-1 Library"]
    VerifyHash --> SHA1Lib
```

The checksum utilities support:

- Calculating SHA-1 hashes for files and data
- Verifying checksums against expected values
- Generating hash files in a compatible format with standard tools
- Checking hash files against actual files

The `shasum` command provides a command-line interface for these operations, similar to standard Unix tools.

Sources: [src/cmd/shasum.rs:1-152](), [src/util/file.rs:158-177]()

## Archive Processing

The toolkit includes utilities for working with archive files, specifically the AR format used for static libraries.

```mermaid
flowchart TD
    ArCommand["ar Command"]
    
    ArCommand --> Create["create Subcommand"]
    ArCommand --> Extract["extract Subcommand"]
    
    Create --> ProcessInputFiles["Process Input Files"]
    Create --> BuildSymbolTable["Build Symbol Table"]
    Create --> WriteArchive["Write Archive"]
    
    Extract --> ProcessArchives["Process Archive Files"]
    Extract --> ExtractEntries["Extract Entries"]
    
    ProcessInputFiles --> ResponseFileProcessing["Response File Processing"]
    BuildSymbolTable --> ObjectParsing["Object File Parsing"]
    WriteArchive --> GnuArBuilder["GNU AR Builder"]
    
    ProcessArchives --> ResponseFileProcessing
    ExtractEntries --> ArArchive["AR Archive Reader"]
```

The archive processing utilities support:

- Creating static libraries (AR format) with symbol tables
- Extracting files from static libraries
- Processing multiple archives in a single operation
- Handling response files with lists of input files

The implementation uses the `ar` crate for low-level AR format operations.

Sources: [src/cmd/ar.rs:1-160]()

## Virtual File System Interface

While the full Virtual File System is detailed in [VFS](#10.1), the utility components provide helper functions for interacting with the VFS.

```mermaid
flowchart TD
    VFSCommand["vfs Command"]
    
    VFSCommand --> Ls["ls Subcommand"]
    VFSCommand --> Cp["cp Subcommand"]
    
    Ls --> LsDirectory["ls_directory()"]
    Ls --> FileInfo["file_info()"]
    
    Cp --> CpFile["cp_file()"]
    Cp --> CpRecursive["cp_recursive()"]
    
    LsDirectory --> FormatDetection["detect()"]
    FileInfo --> FormatDetection
    
    CpFile --> DecompressFile["decompress_file()"]
    CpFile --> FormatDetection
    
    CpRecursive --> CpFile
```

The VFS utility functions provide:

- Listing files in directories and containers
- Copying files from containers to the local filesystem
- Automatic decompression of compressed files
- Format detection and information display
- Recursive operations on directories

These utilities leverage the core VFS components while adding higher-level functionality for common operations.

Sources: [src/cmd/vfs.rs:1-291]()

## Map Processing

The toolkit includes utilities for processing CodeWarrior map files, which are used for extracting symbol information and generating project configuration.

```mermaid
flowchart TD
    MapCommand["map Command"]
    
    MapCommand --> Entries["entries Subcommand"]
    MapCommand --> Symbol["symbol Subcommand"]
    MapCommand --> Config["config Subcommand"]
    
    Entries --> ProcessMap["process_map()"]
    Symbol --> ProcessMap
    Config --> ProcessMap
    
    ProcessMap --> MapEntries["Map Entries"]
    
    Config --> CreateObj["create_obj()"]
    Config --> UpdateSplits["update_splits()"]
    Config --> WriteSymbolsFile["write_symbols_file()"]
    Config --> WriteSplitsFile["write_splits_file()"]
    
    CreateObj --> ObjInfo["ObjInfo"]
```

The map processing utilities support:

- Displaying entries for translation units
- Finding all references to a specific symbol
- Generating project configuration files (symbols.txt, splits.txt)
- Demangling symbol names for better readability

These utilities help bridge between compiled binaries and the source code they were derived from, aiding the decompilation process.

Sources: [src/cmd/map.rs:1-198]()

## Section Utilities

The toolkit includes utilities for working with object sections, which are fundamental to the binary analysis and decompilation process.

```mermaid
classDiagram
    class ObjSectionKind {
        +Code
        +Data
        +ReadOnlyData
        +Bss
    }
    
    class ObjSection {
        +name: String
        +kind: ObjSectionKind
        +address: u64
        +size: u64
        +data: Vec~u8~
        +align: u64
        +elf_index: SectionIndex
        +relocations: ObjRelocations
        +virtual_address: Option~u64~
        +file_offset: u64
        +section_known: bool
        +splits: ObjSplits
        +data_range(start, end) : Result~&[u8]~
        +symbol_data(symbol) : Result~&[u8]~
        +contains(addr) : bool
        +contains_range(range) : bool
        +rename(name) : Result~()~
    }
    
    class ObjSections {
        +new(obj_kind, sections) : Self
        +iter() : Iterator
        +iter_mut() : Iterator
        +len() : SectionIndex
        +is_empty() : bool
        +next_section_index() : SectionIndex
        +get(index) : Option~&ObjSection~
        +get_mut(index) : Option~&mut ObjSection~
        +get_elf_index(elf_index) : Option~(SectionIndex, &ObjSection)~
        +get_elf_index_mut(elf_index) : Option~(SectionIndex, &mut ObjSection)~
        +at_address(addr) : Result~(SectionIndex, &ObjSection)~
        +at_address_mut(addr) : Result~(SectionIndex, &mut ObjSection)~
        +with_range(range) : Result~(SectionIndex, &ObjSection)~
        +by_kind(kind) : Iterator
        +by_name(name) : Result~Option~(SectionIndex, &ObjSection)~~
        +push(section) : SectionIndex
        +all_splits() : Iterator
        +common_bss_start() : Option~SectionAddress~
    }
    
    ObjSections "1" o-- "many" ObjSection : contains
    ObjSection -- ObjSectionKind : has_kind
```

The section utilities provide:

- Data structures for representing sections in object files
- Functions for accessing section data by address or range
- Utilities for finding sections by name, kind, or address
- Support for section splitting and relocation

These utilities form a foundation for binary analysis and manipulation throughout the toolkit.

Sources: [src/obj/sections.rs:1-247]()

This page has covered the key utility components of the decomp-toolkit. These components provide essential support functions that are used by the higher-level features of the system.

---

# Page: Virtual File System

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/ar.rs](src/cmd/ar.rs)
- [src/cmd/vfs.rs](src/cmd/vfs.rs)
- [src/util/file.rs](src/util/file.rs)

</details>



The Virtual File System (VFS) component in decomp-toolkit provides a uniform interface for accessing files from various sources, including local files, archives, disc images, and compressed formats commonly found in GameCube/Wii games. It abstracts away the details of different file containers and compression formats, allowing other components to work with files regardless of their source or format.

For information about file utilities that work alongside the VFS, see [Utilities and Checksums](#10.2).

## Overview and Architecture

The Virtual File System is designed to provide transparent access to files located in various containers and formats. It consists of core interfaces that abstract file and directory operations, along with format detection and automatic decompression capabilities.

```mermaid
classDiagram
    class "VfsFile" {
        <<interface>>
        +map() -> Result<&[u8]>
        +metadata() -> Result<VfsMetadata>
        +read(buf: &mut [u8]) -> Result<usize>
        +seek(pos: SeekFrom) -> Result<u64>
    }
    
    class "Vfs" {
        <<interface>>
        +read_dir(path: &Path) -> Result<Vec<String>>
        +metadata(path: &Path) -> Result<VfsMetadata>
        +open(path: &Path) -> Result<Box<dyn VfsFile>>
    }
    
    class "VfsMetadata" {
        +len: u64
        +file_type: VfsFileType
        +mtime: Option<FileTime>
    }
    
    class "VfsFileType" {
        <<enumeration>>
        File
        Directory
    }
    
    class "FileFormat" {
        <<enumeration>>
        Unknown
        Compressed(CompressionType)
        Archive
        Disc
        Directory
    }
    
    class "OpenResult" {
        <<enumeration>>
        File(Box<dyn VfsFile>, Path)
        Directory(Box<dyn Vfs>, Path)
    }
    
    class "open_path()" {
        <<function>>
        +open_path(path: &Path, auto_decompress: bool) -> Result<OpenResult>
    }
    
    "open_path()" --> "OpenResult" : returns
    "OpenResult" --> "VfsFile" : contains
    "OpenResult" --> "Vfs" : contains
    "Vfs" --> "VfsFile" : creates
    "VfsFile" --> "VfsMetadata" : provides
    "VfsMetadata" --> "VfsFileType" : contains
```

**Diagram: VFS Core Interfaces and Components**

Sources: [src/cmd/vfs.rs:12-14](). These lines import the key VFS types and functions from the VFS module.

## File Formats and Detection

The VFS system can detect and work with various file formats, particularly those common in GameCube/Wii game files. It provides automatic format detection and, when requested, transparent decompression.

```mermaid
flowchart TD
    A["open_path()"] --> B{"File or Directory?"}
    B -->|"File"| C["detect()"]
    B -->|"Directory"| D["Return Directory VFS"]
    
    C --> E{"Detect Format"}
    E -->|"Compressed"| F["Is auto_decompress enabled?"]
    E -->|"Archive"| G["Open as Archive"]
    E -->|"Disc"| H["Open as Disc"]
    E -->|"Other"| I["Open as Regular File"]
    
    F -->|"Yes"| J["decompress_file()"]
    F -->|"No"| I
    
    J --> I
```

**Diagram: File Format Detection and Handling Flow**

Sources: [src/cmd/vfs.rs:82-107](), [src/cmd/vfs.rs:226-241](), [src/util/file.rs:147-156]()

The VFS supports these key file formats:

- **Compressed Files**: Automatically detects and handles Yaz0 and Yay0 compression formats commonly used in Nintendo games
- **Archive Files**: Handles archive formats like static libraries (AR format)
- **Disc Images**: Provides access to files within disc images
- **Regular Files and Directories**: Standard file system access

## Command Line Interface

The VFS component provides command line tools for interacting with files in various formats and containers:

### Listing Files (ls)

The `vfs ls` command lists files in a directory or container with detailed information:

```
vfs ls [OPTIONS] <PATH>

OPTIONS:
  -s    Short format (filenames only)
  -r    Recursively list files in directories
```

Sources: [src/cmd/vfs.rs:32-45](), [src/cmd/vfs.rs:109-147]()

### Copying Files (cp)

The `vfs cp` command copies files from containers to the local file system:

```
vfs cp [OPTIONS] <SOURCE>... <DESTINATION>

OPTIONS:
  --no-decompress    Do not decompress files when copying
  -q                 Quiet output
```

Sources: [src/cmd/vfs.rs:47-60](), [src/cmd/vfs.rs:197-224]()

## Core Implementation Details

### VFS Interfaces

The VFS system is built around two primary interfaces:

1. **VfsFile**: Represents a file within the VFS, providing methods for reading, seeking, and getting metadata.
2. **Vfs**: Represents a directory or container that can hold multiple files and directories.

File operations are abstracted through these interfaces, allowing uniform access regardless of the source.

Sources: [src/cmd/vfs.rs:12-14]()

### OpenResult and Path Resolution

When opening a path with the VFS, the result can be either a file or a directory, represented by the `OpenResult` enum:

```rust
enum OpenResult {
    File(Box<dyn VfsFile>, Path),
    Directory(Box<dyn Vfs>, Path),
}
```

The `open_path` function handles path resolution, determining whether the path points to a file or a directory, and returns the appropriate result.

Sources: [src/cmd/vfs.rs:111-126]()

### File Decompression

The VFS provides automatic decompression of supported formats:

```mermaid
flowchart TD
    A["decompress_if_needed()"] --> B{"Check Magic Number"}
    B -->|"YAZ0_MAGIC"| C["decompress_yaz0()"]
    B -->|"YAY0_MAGIC"| D["decompress_yay0()"]
    B -->|"Other"| E["Return Original Bytes"]
    
    C --> F["Return Decompressed Bytes"]
    D --> F
```

**Diagram: File Decompression Process**

Sources: [src/util/file.rs:147-156]()

## Integration with Other Components

The VFS component integrates with other parts of the decomp-toolkit, particularly:

1. **File Utilities**: Works with file checksumming and path handling utilities
2. **Archive Processing**: Supports the `ar` command for working with static libraries
3. **Object Processing**: Provides access to object files for analysis and manipulation

The VFS is a foundational component that enables many higher-level features of the toolkit by providing reliable access to various file formats.

Sources: [src/util/file.rs:19-22](), [src/cmd/ar.rs:12-18]()

## Usage Examples

### Reading a File from an Archive

The VFS makes it simple to access files within archives or containers:

```rust
// Open a file from any supported container
let result = open_path(&path, true)?;
if let OpenResult::File(file, path) = result {
    // Work with the file, regardless of its original container
    let data = file.map()?;
    // Process data...
}
```

### Working with Compressed Files

The VFS can automatically handle compression:

```rust
// Open a file with automatic decompression
let result = open_path(&path, true)?;
if let OpenResult::File(file, _) = result {
    // If the file was compressed, it's automatically decompressed
    let data = file.map()?;
    // Process decompressed data...
}
```

Sources: [src/cmd/vfs.rs:204-216]()

## Conclusion

The Virtual File System component provides a versatile abstraction layer for accessing files in various formats and containers. It simplifies working with the complex file formats found in GameCube/Wii games, enabling other components of the decomp-toolkit to focus on their specific tasks without worrying about the details of file access and format handling.

---

# Page: Utilities and Checksums

# Utilities and Checksums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/map.rs](src/cmd/map.rs)
- [src/cmd/shasum.rs](src/cmd/shasum.rs)
- [src/obj/sections.rs](src/obj/sections.rs)
- [src/util/mod.rs](src/util/mod.rs)

</details>



This document details the utility components and checksum verification capabilities provided by the decomp-toolkit. These utilities serve as foundational tools that support various operations throughout the toolkit, with a particular focus on file integrity verification through checksums.

## Core Utilities Overview

The decomp-toolkit provides a rich set of utility modules and functions that serve as building blocks for other system components. These utilities are organized in a modular structure to maintain code clarity and facilitate reuse.

```mermaid
graph TD
    util["Utility Module"] --> alignment["Memory Alignment"]
    util --> arrays["Array References"]
    util --> assertions["Static Assertions"]
    util --> dataOwnership["Data Ownership"]
    
    dataOwnership --> cow["Cow Wrappers"]
    dataOwnership --> bytes["Bytes Container"]
    
    util --> fileHandling["File Handling"]
    util --> checksums["Checksum Utilities"]
    
    checksums --> sha1["SHA1 Implementation"]
    checksums --> verification["File Verification"]
```

Sources: [src/util/mod.rs:1-115]()

### Memory Alignment and Array Handling

The toolkit provides several low-level utilities for memory management and array handling:

- `align_up`: Aligns a value to the specified alignment boundary
- `array_ref`: Creates a fixed-size array reference from a slice
- `array_ref_mut`: Creates a fixed-size mutable array reference from a slice
- `static_assert`: Provides compile-time assertions

These fundamental utilities are particularly useful when dealing with binary file formats that require specific alignment or fixed-size data structures.

```
// Example usage of align_up:
// align_up(0x1001, 0x10) => 0x1010
```

Sources: [src/util/mod.rs:32-65]()

### Data Ownership Utilities

The toolkit includes specialized data structures to handle ownership semantics:

- `IntoCow` and `ToCow` traits: Facilitate working with `Cow` (Clone-on-write) data
- `Bytes` enum: Provides a container for either borrowed or owned byte arrays

These utilities help manage memory efficiently when processing binary files, allowing operations to work with either borrowed data (zero-copy when possible) or owned data as needed.

Sources: [src/util/mod.rs:67-114]()

## SHA1 Checksum System

The SHA1 checksum functionality is one of the key utility features, allowing verification of file integrity throughout the decompilation process.

```mermaid
flowchart TD
    entry["Entry Points"] --> shaCmd["shasum Command"]
    entry --> api["Programmatic API"]
    
    shaCmd --> hashing["Compute Hash Mode"]
    shaCmd --> checking["Verify Hash Mode"]
    
    api --> fileSha1["file_sha1()"]
    api --> fileSha1Str["file_sha1_string()"]
    
    hashing --> hashFile["Hash File Contents"]
    checking --> checkHash["Check Against Expected"]
    
    hashFile --> fileSha1
    checkHash --> fileSha1
    
    fileSha1 --> sha1Core["SHA1 Digest Computation"]
    fileSha1Str --> fileSha1
    fileSha1Str --> hexEncode["Hex String Encoding"]
```

Sources: [src/cmd/shasum.rs:1-152]()

### Core Checksum Functions

The toolkit implements two primary functions for SHA1 checksumming:

1. `file_sha1`: Computes a SHA1 digest from a file or stream
2. `file_sha1_string`: Converts the SHA1 digest to a hexadecimal string

These functions efficiently process files in chunks to handle files of any size without excessive memory usage.

| Function | Purpose | Return Type |
|----------|---------|------------|
| `file_sha1` | Compute raw SHA1 digest | `sha1::digest::Output<Sha1>` |
| `file_sha1_string` | Compute SHA1 digest as hex string | `String` |

Sources: [src/cmd/shasum.rs:132-152]()

### The `shasum` Command

The toolkit provides a command-line interface for SHA1 checksumming via the `shasum` command, which supports two main modes of operation:

1. **Hash Computation Mode**: Calculates and outputs SHA1 checksums for specified files
2. **Verification Mode**: Checks files against expected SHA1 checksums

```
// Compute hashes:
// decomp-toolkit shasum file1.bin file2.bin

// Verify hashes:
// decomp-toolkit shasum -c checksums.txt
```

The command offers several options:

| Option | Description |
|--------|-------------|
| `-c, --check` | Check SHA sums against given list |
| `-o, --output` | Specify output file for hashes or verification success marker |
| `-q, --quiet` | Only print failures and summary statistics |

Sources: [src/cmd/shasum.rs:20-37](), [src/cmd/shasum.rs:41-66]()

### Checksum Verification Flow

When running in verification mode, the `shasum` command follows these steps:

1. Read each line from the checksum file
2. Parse the expected hash and filename
3. Compute the actual hash of the referenced file
4. Compare the expected and actual hashes
5. Report matches/mismatches and overall statistics

This verification process is critical for ensuring the integrity of binary files during decompilation activities.

Sources: [src/cmd/shasum.rs:68-117]()

## Other Utility Components

While checksums are a primary focus of this module, the toolkit provides several other utility components that work alongside checksums to support various operations.

### Map File Processing

The toolkit includes utilities for processing CodeWarrior map files through the `map` command, which can:

- Display all entries for a specific translation unit (`entries` subcommand)
- Show all references to a symbol (`symbol` subcommand)
- Generate project configuration files from a map (`config` subcommand)

These capabilities are particularly useful during the initial stages of a decompilation project when analyzing the structure of a binary.

Sources: [src/cmd/map.rs:19-197]()

### Section Utilities

The toolkit provides utilities for working with object file sections, including:

- Determining section types (code, data, read-only data, BSS)
- Extracting data ranges from sections
- Checking if addresses or ranges are contained within a section

Section utilities are fundamental for many toolkit operations, as they provide the base structure for analyzing and manipulating binary files.

Sources: [src/obj/sections.rs:15-247]()

## Conclusion

The utilities and checksum verification capabilities form a foundation upon which many of the toolkit's more complex features are built. By providing reliable tools for file verification, memory management, and binary analysis, these components enable the secure and efficient execution of decompilation tasks throughout the toolkit.

For information about other utility components such as the Virtual File System, see [Virtual File System](#10.1).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [src/obj/relocations.rs](src/obj/relocations.rs)
- [src/util/diff.rs](src/util/diff.rs)

</details>



This document details the build system and CI/CD (Continuous Integration/Continuous Deployment) pipeline for the decomp-toolkit. It covers the local development build process, automated builds via GitHub Actions, testing, and the release workflow.

## Local Development Build

The decomp-toolkit is a Rust project that uses Cargo as its build system. To build the project locally, you need a Rust toolchain installed.

### Prerequisites

- Rust toolchain (stable channel recommended)
- Git

### Basic Build Commands

```
# Check code without building binary
cargo check

# Build in debug mode
cargo build

# Build with optimizations
cargo build --release

# Run tests
cargo test

# Check code style
cargo fmt --check

# Run linter
cargo clippy
```

Sources: [.github/workflows/build.yml:32-34](), [.github/workflows/build.yml:50](), [.github/workflows/build.yml:83]()

## CI/CD Pipeline Architecture

The decomp-toolkit uses GitHub Actions for its CI/CD pipeline, which automates testing, building, and releasing the software across multiple platforms.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        PR["Pull Request"]
        Push["Push to Branch"]
        Tag["Push Tag"]
        Manual["Manual Trigger"]
    end

    subgraph "CI Jobs"
        Check["check - Code Quality"]
        Fmt["fmt - Code Formatting"]
        Deny["deny - Dependency Checks"]
        Test["test - Unit Tests"]
        Build["build - Multi-Platform Build"]
        Release["release - GitHub Release"]
    end

    PR --> Check
    PR --> Fmt
    PR --> Deny
    PR --> Test
    PR --> Build
    
    Push --> Check
    Push --> Fmt
    Push --> Deny
    Push --> Test
    Push --> Build
    
    Tag --> Check
    Tag --> Fmt
    Tag --> Deny
    Tag --> Test
    Tag --> Build
    Tag --> Release
    
    Manual --> Check
    Manual --> Fmt
    Manual --> Deny
    Manual --> Test
    Manual --> Build

    Build --> Release
```

Sources: [.github/workflows/build.yml:3-9](), [.github/workflows/build.yml:17-161](), [.github/workflows/build.yml:162-214]()

## Build Environments

The pipeline builds the binary (`dtk`) for multiple platforms and architectures, ensuring broad compatibility.

```mermaid
flowchart LR
    subgraph "Build Job"
        B["cargo build/zigbuild"]
    end

    subgraph "Operating Systems"
        L["Linux (musl)"]
        W["Windows"]
        M["macOS"]
    end

    subgraph "Architectures"
        X64["x86_64"]
        X86["i686"]
        ARM64["aarch64"]
    end

    B --> L
    B --> W
    B --> M

    L --> X64
    L --> X86
    L --> ARM64
    
    W --> X64
    W --> X86
    W --> ARM64
    
    M --> X64
    M --> ARM64
```

Sources: [.github/workflows/build.yml:89-123]()

## CI Job Descriptions

### Code Quality Checks

The CI pipeline includes several jobs to ensure code quality:

1. **Check Job**: Runs `cargo check` and `cargo clippy` to verify the code compiles and follows best practices.
2. **Format Job**: Uses `cargo fmt --check` on the nightly Rust toolchain to ensure consistent code formatting.
3. **Deny Job**: Employs `cargo-deny` to check for security advisories, banned dependencies, and proper licensing.

| Job | Purpose | Tool | Configuration |
|-----|---------|------|--------------|
| check | Code compilation and lint | cargo check, cargo clippy | Stable Rust toolchain |
| fmt | Code formatting | cargo fmt | Nightly Rust toolchain |
| deny | Dependency checks | cargo-deny | Advisories, bans, licenses, sources |

Sources: [.github/workflows/build.yml:17-66]()

### Testing

The `test` job runs unit tests across multiple platforms to ensure the toolkit functions correctly in different environments:

- Linux (Ubuntu)
- Windows
- macOS

Tests run using the release build profile for performance.

Sources: [.github/workflows/build.yml:68-84]()

### Multi-Platform Builds

The `build` job compiles the binary for different platform and architecture combinations:

| Platform | Architectures | Build Tool | Target |
|----------|--------------|------------|--------|
| Linux | x86_64, i686, aarch64 | cargo zigbuild | *-unknown-linux-musl |
| Windows | x86_64, i686, aarch64 | cargo build | *-pc-windows-msvc |
| macOS | x86_64, aarch64 | cargo build | *-apple-darwin |

The Linux builds use `cargo-zigbuild` and the musl target to create static binaries that can run on any Linux distribution without additional dependencies.

Sources: [.github/workflows/build.yml:85-160]()

## Build Configuration

The build process uses several environment variables to configure the build:

```
BUILD_PROFILE: release-lto  # Optimized build with Link Time Optimization
CARGO_TARGET_DIR: target    # Output directory for built artifacts
CARGO_INCREMENTAL: 0        # Disable incremental compilation
```

Sources: [.github/workflows/build.yml:11-14]()

## Release Process

```mermaid
flowchart TD
    Tag["Push Tag (v1.2.3)"]
    VersionCheck["Check Tag Matches Cargo.toml Version"]
    BuildJobs["Run All Build Jobs"]
    DownloadArtifacts["Download Build Artifacts"]
    RenameArtifacts["Rename Artifacts Consistently"]
    CreateRelease["Create GitHub Release"]
    
    Tag --> VersionCheck
    VersionCheck -->|"Version OK"| BuildJobs
    BuildJobs --> DownloadArtifacts
    DownloadArtifacts --> RenameArtifacts
    RenameArtifacts --> CreateRelease
```

The release process is triggered automatically when a new tag is pushed that matches the version in `Cargo.toml`:

1. The GitHub Actions workflow checks if the Git tag matches the version in `Cargo.toml` (e.g., tag `v1.2.3` should match version `1.2.3` in Cargo.toml).
2. All build jobs are executed to produce binaries for all supported platforms.
3. Artifacts are downloaded, renamed consistently, and attached to a new GitHub release.
4. A draft release is created with release notes automatically generated from commit messages.

Sources: [.github/workflows/build.yml:162-214]()

## Cross-Compilation

The build system uses two primary methods for cross-compilation:

1. **cargo-zigbuild**: For Linux targets, using the Zig compiler as a C/C++ toolchain for cross-compilation.
2. **Rust's built-in cross-compilation**: For Windows and macOS targets, using Rust's native cross-compilation capabilities.

This approach allows building for multiple platforms from a single CI runner, greatly simplifying the build infrastructure.

Sources: [.github/workflows/build.yml:134-141](), [.github/workflows/build.yml:150-152]()

## Build Artifacts

Each build job produces binary artifacts that are uploaded to GitHub:

1. For Linux: Statically linked executable files
2. For Windows: `.exe` files
3. For macOS: Universal binaries

When a release is created, these artifacts are renamed to a consistent format: `dtk-{platform}-{architecture}{extension}`

Examples:
- `dtk-linux-x86_64`
- `dtk-windows-x86_64.exe`
- `dtk-macos-arm64`

Sources: [.github/workflows/build.yml:153-160](), [.github/workflows/build.yml:186-209]()